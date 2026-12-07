"""Compile the real entry shim against minimal firmware, without devices/heap APIs."""
from pathlib import Path
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
EDK = ROOT / "EDK2/edk2_mod/edk2-edk2-stable201911"


class EarlyEntry(unittest.TestCase):
    def run_entry(self, mode, required=0, shim=False, options="debug"):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp); (p/"Library").mkdir(); (p/"Protocol").mkdir()
            (p/"Uefi.h").write_text('''#pragma once
#include <stddef.h>
typedef unsigned long EFI_STATUS;
typedef unsigned int UINT32;
typedef void *EFI_HANDLE;
typedef unsigned short CHAR16;
typedef unsigned long UINTN;
typedef unsigned char BOOLEAN;
typedef struct { UINT32 Data1; } EFI_GUID;
#define TRUE 1
#define FALSE 0
#define EFI_SUCCESS 0
#define VOID void
#define CONST const
#define STATIC static
#define EFIAPI
#define EFI_INVALID_PARAMETER 2
#define EFI_INCOMPATIBLE_VERSION 25
typedef struct OUT OUT;
struct OUT { EFI_STATUS (*OutputString)(OUT*,CHAR16*); };
typedef struct { void (*Exit)(EFI_HANDLE,EFI_STATUS,int,void*);
  EFI_STATUS (*HandleProtocol)(EFI_HANDLE,EFI_GUID*,void**); } BOOT;
typedef struct { struct { UINT32 Revision; } Hdr; OUT *ConOut; BOOT *BootServices; } EFI_SYSTEM_TABLE;
''')
            (p/"Library/UefiApplicationEntryPoint.h").write_text('''#include <Uefi.h>
extern const UINT32 _gUefiDriverRevision;
void ProcessLibraryConstructorList(EFI_HANDLE,EFI_SYSTEM_TABLE*);
void ProcessLibraryDestructorList(EFI_HANDLE,EFI_SYSTEM_TABLE*);
EFI_STATUS ProcessModuleEntryPointList(EFI_HANDLE,EFI_SYSTEM_TABLE*);
''')
            (p/"Protocol/LoadedImage.h").write_text('''#include <Uefi.h>
typedef struct { UINT32 LoadOptionsSize; void *LoadOptions; } EFI_LOADED_IMAGE_PROTOCOL;
extern EFI_GUID gEfiLoadedImageProtocolGuid;
''')
            (p/"Library/UefiBootServicesTableLib.h").write_text('''#include <Uefi.h>
extern EFI_HANDLE gImageHandle;
extern EFI_SYSTEM_TABLE *gST;
extern BOOT *gBS;
''')
            harness = '''#include <stdio.h>
#include <stdlib.h>
#include <Uefi.h>
const UINT32 _gUefiDriverRevision = REQUIRED;
#include <Protocol/LoadedImage.h>
#include <string.h>
EFI_HANDLE gImageHandle; EFI_SYSTEM_TABLE *gST; BOOT *gBS;
EFI_GUID gEfiLoadedImageProtocolGuid;
static CHAR16 opts[64]; static EFI_LOADED_IMAGE_PROTOCOL img;
static EFI_STATUS handle_protocol(EFI_HANDLE h,EFI_GUID*g,void**out) {
  (void)h; if(g!=&gEfiLoadedImageProtocolGuid) return 3; *out=&img; return 0; }
static int constructors,main_calls,destructors;
static EFI_STATUS output(OUT *o,CHAR16 *s) { (void)o; while(*s) putchar(*s++); return 0; }
void ProcessLibraryConstructorList(EFI_HANDLE h,EFI_SYSTEM_TABLE*t) { constructors++;gImageHandle=h;gST=t;gBS=t->BootServices; }
void ProcessLibraryDestructorList(EFI_HANDLE h,EFI_SYSTEM_TABLE*t) { (void)h;(void)t;destructors++; }
EFI_STATUS ProcessModuleEntryPointList(EFI_HANDLE h,EFI_SYSTEM_TABLE*t) { (void)h;(void)t;main_calls++;return 7; }
EFI_STATUS _ModuleEntryPoint(EFI_HANDLE,EFI_SYSTEM_TABLE*);
int main(int argc,char**argv) {
  int mode=argc>1?atoi(argv[1]):0; BOOT b={0,handle_protocol}; size_t i;
  const char *opt=argc>2?argv[2]:""; for(i=0;opt[i]&&i<63;i++) opts[i]=(CHAR16)opt[i];
  img.LoadOptions=opts; img.LoadOptionsSize=(UINT32)(i*sizeof(CHAR16)); OUT o={output}; EFI_SYSTEM_TABLE t={{0x1000a},&o,&b};
  EFI_STATUS result;
  if(mode==1)t.ConOut=NULL;
  if(mode==2)o.OutputString=NULL;
  if(mode==3)t.BootServices=NULL;
  result=_ModuleEntryPoint((void*)1,mode==4?NULL:&t);
  printf("result=%lu constructors=%d main=%d destructors=%d\\n",result,constructors,main_calls,destructors);
  return 0;
}
'''
            (p/"harness.c").write_text(harness)
            src=EDK/("MdeModulePkg/Library/BooPhanShimEntryPoint/EntryPoint.c" if shim else "MdeModulePkg/Library/BooPhanApplicationEntryPoint/EntryPoint.c")
            subprocess.run(["cc","-std=c99","-fshort-wchar",f"-DREQUIRED={required}","-I"+str(p),
                            str(p/"harness.c"),str(src),"-o",str(p/"entry")],check=True)
            return subprocess.check_output([str(p/"entry"),str(mode),options],text=True,timeout=3)

    def test_old_efi_without_createeventex_enters_and_returns(self):
        out=self.run_entry(0)
        self.assertLess(out.index("A00 image entry"),out.index("A10 constructors"))
        self.assertLess(out.index("A11 constructors done"),out.index("A20 module main"))
        self.assertIn("result=7 constructors=1 main=1 destructors=1",out)

    def test_normal_boot_prints_no_markers(self):
        for shim in (False, True):
            for options in ("", "env_param=1 isoefi=on mem:1:size:2"):
                with self.subTest(shim=shim, options=options):
                    out=self.run_entry(0,shim=shim,options=options)
                    self.assertNotIn("BP-",out)
                    self.assertIn("result=7 constructors=1 main=1 destructors=1",out)

    def test_debug_option_anywhere_enables_markers(self):
        out=self.run_entry(0,options="env_param=1 debug mem:1")
        self.assertIn("BP-ENTRY A00 image entry\n",out)
        self.assertNotIn("core test",out)

    def test_headless_firmware_and_missing_console_callback_continue(self):
        for mode in (1,2):
            with self.subTest(mode=mode):
                self.assertIn("result=7 constructors=1 main=1 destructors=1",self.run_entry(mode))

    def test_invalid_tables_or_incompatible_revision_never_run_constructors(self):
        for mode in (3,4):
            self.assertIn("result=2 constructors=0 main=0 destructors=0",self.run_entry(mode))
        self.assertIn("result=25 constructors=0 main=0 destructors=0",self.run_entry(0,0x20000))

    def test_shim_old_efi_entry_reaches_auto_route_without_eventex(self):
        out=self.run_entry(0,shim=True)
        self.assertIn("BP-SHIM A00 image entry",out)
        self.assertIn("result=7 constructors=1 main=1 destructors=1",out)
        for mode in (1,2):
            self.assertIn("result=7 constructors=1 main=1 destructors=1",self.run_entry(mode,shim=True))

    def test_shim_uses_old_efi_safe_entry_and_debug_library(self):
        dsc=(EDK/"MdeModulePkg/MdeModulePkg.dsc").read_text()
        block=dsc.split("MdeModulePkg/Application/VtoyShim/VtoyShim.inf {",1)[1].split("}",1)[0]
        self.assertIn("BooPhanShimEntryPoint/",block)
        self.assertIn("DebugLib|MdePkg/Library/BaseDebugLibNull/",block)

    def test_normal_only_avoids_stderr_debug_constructor(self):
        dsc=(EDK/"MdeModulePkg/MdeModulePkg.dsc").read_text()
        block=dsc.split("MdeModulePkg/Application/Ventoy/Ventoy.inf {",1)[1].split("}",1)[0]
        self.assertIn("DebugLib|MdePkg/Library/BaseDebugLibNull/",block)
        self.assertIn("BooPhanApplicationEntryPoint/",block)
        self.assertIn("DebugLib|MdePkg/Library/UefiDebugLibStdErr/",dsc)


if __name__ == "__main__":
    unittest.main()

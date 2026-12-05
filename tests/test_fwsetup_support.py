"""Malformed/absent firmware variables must not expose an unsafe setup action."""
import ctypes
from pathlib import Path
import subprocess
import tempfile
import unittest

ROOT=Path(__file__).resolve().parents[1]


class FirmwareSetupSupport(unittest.TestCase):
    def test_variable_size_flag_and_allocations(self):
        source=(ROOT/'GRUB2/MOD_SRC/grub-2.04/grub-core/commands/efi/efifwsetup.c').read_text()
        start=source.index('static grub_efi_boolean_t\nefifwsetup_is_supported (void)\n{')
        function=source[start:source.index('\nGRUB_MOD_INIT',start)]
        code=r'''
#include <stddef.h>
#include <stdint.h>
typedef uint64_t grub_efi_uint64_t;typedef size_t grub_size_t;
typedef int grub_efi_boolean_t;typedef struct {unsigned char b[16];} grub_efi_guid_t;
#define GRUB_EFI_GLOBAL_VARIABLE_GUID {{0}}
#define GRUB_EFI_OS_INDICATIONS_BOOT_TO_FW_UI 1
static uint64_t Value;static size_t Size;static int Present,Allocated;
static void *grub_efi_get_variable(const char *name,grub_efi_guid_t *guid,size_t *size) {
 (void)name;(void)guid;*size=Size;if(!Present)return NULL;Allocated++;return &Value;
}
static void grub_free(void *pointer){if(pointer)Allocated--;}
'''+function+r'''
int check(int present,int size,uint64_t value) {
 Present=present;Size=size;Value=value;Allocated=0;
 int supported=efifwsetup_is_supported();return supported+Allocated*16;
}
'''
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp);(p/'support.c').write_text(code)
            subprocess.run(['cc','-std=c99','-shared','-fPIC','-Wall','-Werror',str(p/'support.c'),'-o',str(p/'support.so')],check=True)
            lib=ctypes.CDLL(str(p/'support.so'));lib.check.argtypes=[ctypes.c_int,ctypes.c_int,ctypes.c_uint64]
            for present,size,value,wanted in [(0,0,0,0),(1,1,1,0),(1,16,1,0),(1,8,0,0),(1,8,1,1),(1,8,3,1),(1,8,2,0)]:
                for _ in range(20):self.assertEqual(lib.check(present,size,value),wanted)


if __name__=='__main__':unittest.main()

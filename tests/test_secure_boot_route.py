"""Run the real auto-route controller without firmware, disks, or security hooks."""
import ctypes
from pathlib import Path
import subprocess
import tempfile
import unittest

ROOT=Path(__file__).resolve().parents[1]


class SecureBootRoute(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp=tempfile.TemporaryDirectory();cls.addClassCleanup(cls.tmp.cleanup)
        p=Path(cls.tmp.name)
        header=ROOT/'EDK2/edk2_mod/edk2-edk2-stable201911/MdeModulePkg/Application/VtoyShim/BooPhanBootRoute.h'
        code=r'''
#include <stddef.h>
#include <stdint.h>
typedef uint64_t EFI_STATUS;typedef void *EFI_HANDLE;
typedef uint8_t UINT8;typedef size_t UINTN;typedef uint16_t CHAR16;
#define STATIC static
#define OUT
#define IN
#define NULLPTR ((void*)0)
#define EFI_SUCCESS 0
#define EFI_UNSUPPORTED 3
#define EFI_NOT_FOUND 14
#define EFI_COMPROMISED_DATA 33
#define EFI_ERROR(x) ((x)!=0)
#define REAL_GRUB_FILE L"grubx64_real.efi"
typedef struct {EFI_STATUS (*GetVariable)(const CHAR16*,void*,void*,UINTN*,void*);} RUNTIME;
typedef struct {RUNTIME *RuntimeServices;} EFI_SYSTEM_TABLE;
static EFI_SYSTEM_TABLE *gST;static int gEfiGlobalVariableGuid;
static EFI_STATUS read_status,child_status;static UINTN returned_size;
static UINT8 returned_value;static int direct_calls,secure_calls,read_calls;
static EFI_STATUS Read(const CHAR16 *name,void *guid,void *attrs,UINTN *size,void *value) {
 (void)name;(void)guid;(void)attrs;read_calls++;*size=returned_size;
 if(read_status==0 && returned_size==1)*(UINT8*)value=returned_value;
 return read_status;
}
static void BooPhanRouteLog(EFI_HANDLE h,const CHAR16 *m,EFI_STATUS s){(void)h;(void)m;(void)s;}
static EFI_STATUS ShimEfiMain(EFI_HANDLE h,EFI_SYSTEM_TABLE *t){(void)h;(void)t;secure_calls++;return child_status;}
static EFI_STATUS LaunchRealGrub(EFI_HANDLE h,const CHAR16 *p){(void)h;(void)p;direct_calls++;return child_status;}
'''+ '\n#include "'+str(header)+'"\n'+r'''
EFI_STATUS route(int status,int size,int value,int child,int missing) {
 RUNTIME rt={Read};EFI_SYSTEM_TABLE table={&rt};
 gST=&table;if(missing==1)gST=NULL;if(missing==2)table.RuntimeServices=NULL;if(missing==3)rt.GetVariable=NULL;
 read_status=status;returned_size=size;returned_value=value;child_status=child;
 direct_calls=secure_calls=read_calls=0;
 return BooPhanAutoBoot((void*)1,&table);
}
int direct_count(void){return direct_calls;}
int secure_count(void){return secure_calls;}
int read_count(void){return read_calls;}
'''
        (p/'route.c').write_text(code)
        subprocess.run(['cc','-std=c99','-fshort-wchar','-shared','-fPIC','-Wall','-Werror',str(p/'route.c'),'-o',str(p/'route.so')],check=True)
        cls.lib=ctypes.CDLL(str(p/'route.so'));cls.lib.route.restype=ctypes.c_uint64

    def route(self,status=0,size=1,value=0,child=0,missing=0):
        result=self.lib.route(status,size,value,child,missing)
        return result,self.lib.direct_count(),self.lib.secure_count()

    def test_absent_and_disabled_select_direct_before_trying_secure_chain(self):
        self.assertEqual(self.route(status=14),(0,1,0))
        self.assertEqual(self.route(value=0),(0,1,0))

    def test_enabled_uses_secure_route_and_never_downgrades_on_auth_failure(self):
        self.assertEqual(self.route(value=1),(0,0,1))
        self.assertEqual(self.route(value=1,child=26),(26,0,1))
        self.assertEqual(self.lib.read_count(),1)

    def test_unknown_malformed_and_missing_services_never_assume_off(self):
        self.assertEqual(self.route(status=7),(7,0,0))
        for size,value in [(0,0),(2,0),(1,2),(1,255)]:
            self.assertEqual(self.route(size=size,value=value),(33,0,0))
        for mode in (1,2,3):self.assertEqual(self.route(missing=mode),(3,0,0))

    def test_direct_load_error_does_not_launch_another_chain(self):
        self.assertEqual(self.route(child=1),(1,1,0))


if __name__=='__main__':unittest.main()

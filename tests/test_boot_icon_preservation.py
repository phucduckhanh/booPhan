"""Exercise the real Update icon preservation against regular in-memory FATs."""
import ctypes
from pathlib import Path
import struct
import subprocess
import tempfile
import unittest
from test_efi_partition_layout import function
from test_macos_audit import fixture

ROOT = Path(__file__).resolve().parents[1]


class BootIconPreservation(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory(); cls.addClassCleanup(cls.tmp.cleanup)
        p=Path(cls.tmp.name); fat=ROOT/"Ventoy2Disk/Ventoy2Disk/fat_io_lib"
        source=(ROOT/"Ventoy2Disk/Ventoy2Disk/PhyDrive.c").read_text()
        (p/"compat.h").write_text('''#include <string.h>
static inline int strcpy_s(char*d,size_t n,const char*s){if(strlen(s)>=n)return 1;strcpy(d,s);return 0;}
''')
        code='''#include <stdio.h>
#include <stdint.h>
#include <stdarg.h>
#include <stdlib.h>
#include <string.h>
#include "fat_filelib.h"
typedef unsigned char BYTE;
typedef uint64_t UINT64;
typedef uint32_t UINT32;
typedef void *HANDLE;
#define SIZE_1MB (1024*1024)
static BYTE *g_part_img_buf[32];
static HANDLE g_FatPhyDrive;
static UINT64 g_Part2StartSec;
void Log(const char*f,...) {va_list a;va_start(a,f);vfprintf(stderr,f,a);fputc(10,stderr);va_end(a);}
'''
        code+=function(source,"VentoyFatMemRead")+function(source,"VentoyFatMemWrite")
        code+='''
static int VentoyFatDiskRead(uint32 s,uint8*b,uint32 n){return VentoyFatMemRead(s,b,n);}
#include "BooPhanBootIcon.h"
int put(unsigned char*img,const unsigned char*data,int size){
 void*f;int n=-1;g_part_img_buf[0]=img;fl_init();if(fl_attach_media(VentoyFatMemRead,VentoyFatMemWrite))return -1;
 fl_remove("/.VolumeIcon.icns");f=fl_fopen("/.VolumeIcon.icns","wb");
 if(f){n=fl_fwrite(data,1,size,f);fl_fflush(f);fl_fclose(f);}fl_shutdown();return n;
}
int get(unsigned char*img,const char*name,unsigned char*out,int cap){
 void*f;int n=-1;g_part_img_buf[0]=img;fl_init();if(fl_attach_media(VentoyFatMemRead,VentoyFatMemWrite))return -1;
 f=fl_fopen(name,"rb");if(f){fl_fseek(f,0,SEEK_END);n=fl_ftell(f);fl_fseek(f,0,SEEK_SET);
 if(n<0||n>cap||fl_fread(out,1,n,f)!=n)n=-1;fl_fclose(f);}fl_shutdown();return n;
}
int capture(unsigned char*img,int disk){g_part_img_buf[0]=img;return BooPhanCaptureBootIcon((void*)1,0,disk);}
int restore(unsigned char*img){g_part_img_buf[0]=img;return BooPhanRestoreBootIcon();}
'''
        (p/"test.c").write_text(code)
        cls.libpath=p/"test.so"
        subprocess.run(["cc","-shared","-fPIC","-std=gnu99","-DFATFS_INC_FORMAT_SUPPORT=0",
                        "-include",str(p/"compat.h"),"-I"+str(fat),"-I"+str(fat.parent),str(p/"test.c")]+
                       [str(x) for x in fat.glob("*.c")]+["-o",str(cls.libpath)],check=True)
        cls.lib=ctypes.CDLL(str(cls.libpath))
        cls.lib.put.argtypes=[ctypes.c_void_p,ctypes.c_void_p,ctypes.c_int]
        cls.lib.get.argtypes=[ctypes.c_void_p,ctypes.c_char_p,ctypes.c_void_p,ctypes.c_int]
        cls.lib.capture.argtypes=[ctypes.c_void_p,ctypes.c_int]
        cls.lib.restore.argtypes=[ctypes.c_void_p]

    def image(self):
        whole,_=fixture();first=2048*512
        data=bytes(whole[first:]).ljust(32*1024**2,b"\0")
        return ctypes.create_string_buffer(data,len(data))

    def read(self,image,name):
        out=ctypes.create_string_buffer(3*1024**2)
        n=self.lib.get(image,name.encode(),out,len(out));self.assertGreater(n,0)
        return out.raw[:n]

    @staticmethod
    def icon(n):
        return b"icns"+struct.pack(">I",n)+b"x"*(n-8)

    def preserve(self,old_size,new_size,disk):
        old,new=self.image(),self.image();wanted=self.icon(old_size)
        self.assertEqual(self.lib.put(old,wanted,len(wanted)),len(wanted))
        default=self.icon(new_size);self.assertEqual(self.lib.put(new,default,len(default)),len(default))
        before=old.raw;efi=self.read(new,"/EFI/BOOT/BOOTX64.EFI")
        self.assertEqual(self.lib.capture(old,disk),1)
        self.assertEqual(old.raw,before,"Capture changed the old filesystem")
        self.assertEqual(self.lib.restore(new),0)
        self.assertEqual(self.read(new,"/.VolumeIcon.icns"),wanted)
        self.assertEqual(self.read(new,"/EFI/BOOT/BOOTX64.EFI"),efi)
        data=new.raw;reserved=struct.unpack_from("<H",data,14)[0];sectors=struct.unpack_from("<H",data,22)[0]
        self.assertEqual(data[reserved*512:(reserved+sectors)*512],data[(reserved+sectors)*512:(reserved+2*sectors)*512])

    def test_larger_approved_icon_preserved_without_touching_old_usb_or_efi(self):
        self.preserve(4096,128,101)

    def test_smaller_icon_replaces_without_stale_trailing_length(self):
        self.preserve(64,4096,102)

    def test_known_old_shared_icon_migrates_to_distinct_boot_default(self):
        old,new=self.image(),self.image()
        old_default=(ROOT/"ICON/VolumeRoot/.VolumeIcon.icns").read_bytes()
        boot_default=(ROOT/"ICON/BootVolumeRoot/.VolumeIcon.icns").read_bytes()
        self.assertNotEqual(old_default,boot_default)
        self.assertEqual(self.lib.put(old,old_default,len(old_default)),len(old_default))
        self.assertEqual(self.lib.put(new,boot_default,len(boot_default)),len(boot_default))
        self.assertEqual(self.lib.capture(old,104),0)
        self.assertEqual(self.lib.restore(new),0)
        self.assertEqual(self.read(new,"/.VolumeIcon.icns"),boot_default)

    def test_invalid_icon_is_not_preserved_over_fresh_default(self):
        old,new=self.image(),self.image();bad=b"not an icns";self.lib.put(old,bad,len(bad))
        wanted=self.icon(64);self.lib.put(new,wanted,len(wanted))
        self.assertEqual(self.lib.capture(old,103),0)
        self.assertEqual(self.lib.restore(new),0)
        self.assertEqual(self.read(new,"/.VolumeIcon.icns"),wanted)


if __name__ == "__main__":
    unittest.main()

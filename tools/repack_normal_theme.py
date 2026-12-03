"""Replace only the Normal test's boot-menu PNG in a regular payload ZIP.

Firmware is never recompiled or patched. Hash every EFI file before/after the
FAT library update; verify the archive and the new PNG. No devices are opened.
"""
import argparse
import ctypes
import hashlib
import json
import lzma
from pathlib import Path
import subprocess
import tempfile
import zipfile

ROOT=Path(__file__).resolve().parents[1]
LOGO='/grub/themes/boophan/booPhan-logo.png'
EFI=['/EFI/BOOT/'+n for n in ('BOOTX64.EFI','grubx64_real.efi','BOOTIA32.EFI','grubia32_real.efi','BOOTAA64.EFI')]
EFI += ['/ventoy/'+n+'_'+a+'.efi' for n in ('ventoy','iso9660','udf') for a in ('x64','ia32','aa64')]


def repack(source,target):
    if not source.is_file() or source.is_symlink() or target.is_symlink() or source.resolve()==target.resolve():
        raise ValueError('Use distinct regular input/output ZIP files')
    if target.exists() and not target.is_file():raise ValueError('Output must be a regular file')
    png=(ROOT/'INSTALL/grub/themes/boophan/booPhan-logo.png').read_bytes()
    if png[:8]!=b'\x89PNG\r\n\x1a\n' or int.from_bytes(png[16:20],'big')!=128 or int.from_bytes(png[20:24],'big')!=128:
        raise ValueError('Boot logo must be pre-sized to exactly 128 x 128 pixels')
    with zipfile.ZipFile(source) as z:
        names=[n for n in z.namelist() if n.endswith('/ventoy/ventoy.disk.img.xz')]
        if len(names)!=1 or z.testzip():raise ValueError('Invalid or ambiguous Windows payload')
        image_bytes=lzma.decompress(z.read(names[0]))
    if len(image_bytes)!=32*1024**2:raise ValueError('Expected existing 32 MiB FAT image')
    image=ctypes.create_string_buffer(image_bytes,len(image_bytes))
    fat=ROOT/'Ventoy2Disk/Ventoy2Disk/fat_io_lib'
    with tempfile.TemporaryDirectory() as temp:
        folder=Path(temp)
        (folder/'compat.h').write_text('#include <string.h>\nstatic inline int strcpy_s(char*d,size_t n,const char*s){if(strlen(s)>=n)return 1;strcpy(d,s);return 0;}\n')
        (folder/'bridge.c').write_text(r'''
#include <string.h>
#include "fat_filelib.h"
static unsigned char *image;
void Log(const char *f,...) {(void)f;}
static int rd(uint32 s,uint8*b,uint32 n){if(s>65536 || n>65536-s)return 0;memcpy(b,image+(unsigned long long)s*512,(size_t)n*512);return 1;}
static int wr(uint32 s,uint8*b,uint32 n){if(s>65536 || n>65536-s)return 0;memcpy(image+(unsigned long long)s*512,b,(size_t)n*512);return 1;}
int get(unsigned char*p,const char*name,unsigned char*out,int cap){
 void*f;int size=-1;image=p;fl_init();if(fl_attach_media(rd,wr))return -1;
 f=fl_fopen(name,"rb");if(f){fl_fseek(f,0,SEEK_END);size=(int)fl_ftell(f);fl_fseek(f,0,SEEK_SET);
 if(size<0 || size>cap || fl_fread(out,1,size,f)!=size)size=-1;fl_fclose(f);}fl_shutdown();return size;
}
int put(unsigned char*p,const char*name,const unsigned char*data,int size){
 void*f;int n=-1;image=p;fl_init();if(fl_attach_media(rd,wr))return -1;
 if(fl_remove(name)!=0){fl_shutdown();return -2;}
 f=fl_fopen(name,"wb");if(f){n=fl_fwrite(data,1,size,f);fl_fflush(f);fl_fclose(f);}fl_shutdown();return n;
}
''')
        library=folder/'bridge.so'
        subprocess.run(['cc','-shared','-fPIC','-std=gnu99','-DFATFS_INC_FORMAT_SUPPORT=0',
            '-include',str(folder/'compat.h'),'-I'+str(fat),str(folder/'bridge.c')]+
            [str(p) for p in fat.glob('*.c')]+['-o',str(library)],check=True)
        lib=ctypes.CDLL(str(library));lib.get.argtypes=[ctypes.c_void_p,ctypes.c_char_p,ctypes.c_void_p,ctypes.c_int]
        lib.put.argtypes=[ctypes.c_void_p,ctypes.c_char_p,ctypes.c_void_p,ctypes.c_int]
        def read(name):
            out=ctypes.create_string_buffer(8*1024**2);n=lib.get(image,name.encode(),out,len(out))
            if n<=0:raise ValueError('Missing/unreadable payload file '+name)
            return out.raw[:n]
        before={name:hashlib.sha256(read(name)).hexdigest() for name in EFI}
        old_logo=read(LOGO)
        written=lib.put(image,LOGO.encode(),png,len(png))
        actual=read(LOGO)
        if written!=len(png) or actual!=png:
            raise ValueError('Logo write/readback failed: written=%s expected=%s read=%s header=%s' % (written,len(png),len(actual),actual[:24].hex()))
        after={name:hashlib.sha256(read(name)).hexdigest() for name in EFI}
        if before!=after:raise ValueError('EFI bytes changed; refuse repack')
    target.parent.mkdir(parents=True,exist_ok=True)
    with zipfile.ZipFile(source) as z,zipfile.ZipFile(target,'w',zipfile.ZIP_DEFLATED) as out:
        for info in z.infolist():
            data=lzma.compress(image.raw,check=lzma.CHECK_CRC32) if info.filename==names[0] else z.read(info.filename)
            out.writestr(info,data)
    with zipfile.ZipFile(target) as z:
        if z.testzip():raise ValueError('Repacked archive CRC failure')
    proof={'base_zip_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),
           'new_logo_sha256':hashlib.sha256(png).hexdigest(),'old_logo_sha256':hashlib.sha256(old_logo).hexdigest(),
           'logo_pixels':[128,128],'efi_bytes_unchanged':True,'efi_sha256':after}
    target.with_suffix('.proof.json').write_text(json.dumps(proof,indent=2)+'\n')
    print('Repacked 128px boot logo; all',len(EFI),'EFI files unchanged')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('source',type=Path);p.add_argument('target',type=Path)
    a=p.parse_args();repack(a.source,a.target)

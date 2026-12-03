"""Replace only Normal's x64 EFI in the existing regular Windows payload ZIP."""
import argparse
import ctypes
import hashlib
import json
import lzma
from pathlib import Path
import struct
import subprocess
import tempfile
import zipfile

ROOT=Path(__file__).resolve().parents[1]
TARGET='/ventoy/ventoy_x64.efi'
OLD='84c6e926b26581c6221bb292100bfba7fc308421b0d0c1ac6e56448facf7eda0'
PROTECTED=['/EFI/BOOT/'+n for n in ('BOOTX64.EFI','BOOTIA32.EFI','BOOTAA64.EFI','grubx64_real.efi','grubia32_real.efi')]
PROTECTED += ['/ventoy/'+n+'_'+a+'.efi' for n in ('ventoy','iso9660','udf') for a in ('x64','ia32','aa64') if n+'_'+a!='ventoy_x64']
PROTECTED += ['/grub/grub.cfg','/grub/themes/boophan/theme.txt','/grub/themes/boophan/booPhan-logo.png','/.VolumeIcon.icns','/booPhan.ico','/booPhan.png','/autorun.inf']


def repack(source,efi,target):
    for p in (source,efi):
        if not p.is_file() or p.is_symlink():raise ValueError('Regular input files required')
    if target.is_symlink() or source.resolve()==target.resolve():raise ValueError('Distinct regular output required')
    replacement=efi.read_bytes();pe=struct.unpack_from('<I',replacement,60)[0]
    if replacement[:2]!=b'MZ' or replacement[pe:pe+4]!=b'PE\0\0' or struct.unpack_from('<H',replacement,pe+4)[0]!=0x8664 or struct.unpack_from('<H',replacement,pe+24+68)[0]!=10:
        raise ValueError('Expected x64 EFI application')
    if 'BP-ENTRY A00 image entry'.encode('utf-16-le') not in replacement:raise ValueError('Missing true entry marker')
    with zipfile.ZipFile(source) as z:
        names=[n for n in z.namelist() if n.endswith('/ventoy/ventoy.disk.img.xz')]
        if len(names)!=1 or z.testzip():raise ValueError('Invalid base payload')
        raw=lzma.decompress(z.read(names[0]))
    if len(raw)!=32*1024**2:raise ValueError('Expected existing 32 MiB image')
    memory=ctypes.create_string_buffer(raw,len(raw));fat=ROOT/'Ventoy2Disk/Ventoy2Disk/fat_io_lib'
    with tempfile.TemporaryDirectory() as tmp:
        p=Path(tmp)
        (p/'compat.h').write_text('#include <string.h>\nstatic inline int strcpy_s(char*d,size_t n,const char*s){if(strlen(s)>=n)return 1;strcpy(d,s);return 0;}\n')
        (p/'bridge.c').write_text(r'''
#include <string.h>
#include "fat_filelib.h"
static unsigned char *img;
void Log(const char*f,...) {(void)f;}
static int rd(uint32 s,uint8*b,uint32 n){if(s>65536||n>65536-s)return 0;memcpy(b,img+(unsigned long long)s*512,(size_t)n*512);return 1;}
static int wr(uint32 s,uint8*b,uint32 n){if(s>65536||n>65536-s)return 0;memcpy(img+(unsigned long long)s*512,b,(size_t)n*512);return 1;}
int get(unsigned char*p,const char*path,unsigned char*out,int cap){
 void*f;int n=-1;img=p;fl_init();if(fl_attach_media(rd,wr))return -1;
 f=fl_fopen(path,"rb");if(f){fl_fseek(f,0,SEEK_END);n=fl_ftell(f);fl_fseek(f,0,SEEK_SET);
 if(n<0||n>cap||fl_fread(out,1,n,f)!=n)n=-1;fl_fclose(f);}fl_shutdown();return n;
}
int put(unsigned char*p,const char*path,const unsigned char*data,int size){
 void*f;int n=-1;img=p;fl_init();if(fl_attach_media(rd,wr))return -1;
 if(fl_remove(path)!=0){fl_shutdown();return -2;}
 f=fl_fopen(path,"wb");if(f){n=fl_fwrite(data,1,size,f);fl_fflush(f);fl_fclose(f);}fl_shutdown();return n;
}
''')
        so=p/'bridge.so'
        subprocess.run(['cc','-shared','-fPIC','-std=gnu99','-DFATFS_INC_FORMAT_SUPPORT=0','-include',str(p/'compat.h'),'-I'+str(fat),str(p/'bridge.c')]+[str(x) for x in fat.glob('*.c')]+['-o',str(so)],check=True)
        lib=ctypes.CDLL(str(so));lib.get.argtypes=[ctypes.c_void_p,ctypes.c_char_p,ctypes.c_void_p,ctypes.c_int];lib.put.argtypes=lib.get.argtypes
        def read(name):
            buf=ctypes.create_string_buffer(8*1024**2);n=lib.get(memory,name.encode(),buf,len(buf))
            if n<=0:raise ValueError('Missing payload file '+name)
            return buf.raw[:n]
        old=read(TARGET)
        if hashlib.sha256(old).hexdigest()!=OLD:raise ValueError('Base EFI is not the tested Normal test 1 binary')
        before={n:hashlib.sha256(read(n)).hexdigest() for n in PROTECTED}
        if lib.put(memory,TARGET.encode(),replacement,len(replacement))!=len(replacement) or read(TARGET)!=replacement:raise ValueError('EFI replacement/readback failed')
        after={n:hashlib.sha256(read(n)).hexdigest() for n in PROTECTED}
        if before!=after:raise ValueError('A protected loader/theme/icon changed')
    target.parent.mkdir(parents=True,exist_ok=True)
    with zipfile.ZipFile(source) as z,zipfile.ZipFile(target,'w',zipfile.ZIP_DEFLATED) as out:
        for info in z.infolist():out.writestr(info,lzma.compress(memory.raw,check=lzma.CHECK_CRC32) if info.filename==names[0] else z.read(info.filename))
    with zipfile.ZipFile(target) as z:
        if z.testzip():raise ValueError('Output archive CRC failure')
    proof={'changed_file':TARGET,'old_efi_sha256':OLD,'new_efi_sha256':hashlib.sha256(replacement).hexdigest(),'base_zip_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'protected_files_unchanged':True,'protected_sha256':after}
    target.with_suffix('.proof.json').write_text(json.dumps(proof,indent=2)+'\n')
    print('Only Normal x64 EFI changed;',len(after),'protected files unchanged')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('source',type=Path);p.add_argument('efi',type=Path);p.add_argument('target',type=Path)
    a=p.parse_args();repack(a.source,a.efi,a.target)

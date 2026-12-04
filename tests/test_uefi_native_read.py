"""Exercise actual firmware read code against strict mocked EFI BlockIo."""
import ctypes
from pathlib import Path
import subprocess
import tempfile
import unittest

from test_efi_partition_layout import function

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / 'EDK2/edk2_mod/edk2-edk2-stable201911/MdeModulePkg/Application/Ventoy/VentoyProtocol.c'


class NativeReadTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp = tempfile.TemporaryDirectory()
        p = Path(cls.temp.name)
        code = r'''
#include <stdint.h>
#include <stdlib.h>
#include <string.h>
typedef void VOID;
typedef uint8_t UINT8;
typedef uint32_t UINT32;
typedef uint64_t UINT64;
typedef uintptr_t UINTN;
typedef uint64_t EFI_STATUS;
typedef uint64_t EFI_LBA;
#define IN
#define OUT
#define CONST const
#define STATIC static
#define EFIAPI
#define EFI_SUCCESS 0
#define EFI_INVALID_PARAMETER 2
#define EFI_UNSUPPORTED 3
#define EFI_BAD_BUFFER_SIZE 4
#define EFI_DEVICE_ERROR 7
#define EFI_OUT_OF_RESOURCES 9
#define EFI_NO_MEDIA 12
#define EFI_ERROR(x) ((x) != 0)
#define MAX(a,b) ((a) > (b) ? (a) : (b))
#define MIN(a,b) ((a) < (b) ? (a) : (b))
#define DivU64x32(a,b) ((a)/(b))
#define MultU64x32(a,b) ((a)*(UINT64)(b))
#define CopyMem memcpy
#define SetMem(p,n,c) memset(p,c,n)
static void mock_debug(const char *fmt, ...) { (void)fmt; }
#define debug(...) mock_debug(__VA_ARGS__)
typedef struct { UINT32 MediaId; UINT32 BlockSize; UINT32 IoAlign; UINT64 LastBlock; int MediaPresent; } MEDIA;
typedef struct BLOCK BLOCK;
struct BLOCK { MEDIA *Media; EFI_STATUS (*ReadBlocks)(BLOCK *, UINT32, EFI_LBA, UINTN, VOID *); };
typedef BLOCK EFI_BLOCK_IO_PROTOCOL;
static int read_count, bad_calls, fail_at, fail_alloc, outstanding;
static VOID *AllocatePool(UINTN n) { if (fail_alloc) { fail_alloc--; return NULL; } void *p=malloc(n); if(p) outstanding++; return p; }
static void FreePool(VOID *p) { if(p) { outstanding--; free(p); } }
static EFI_STATUS mock_read(BLOCK *io, UINT32 id, EFI_LBA lba, UINTN bytes, VOID *buf) {
    read_count++;
    if (id != 17 || bytes > 131072 || bytes % io->Media->BlockSize ||
        ((UINTN)buf & (MAX(io->Media->IoAlign, 1)-1))) { bad_calls++; return 2; }
    if (fail_at && read_count == fail_at) return EFI_DEVICE_ERROR;
    UINT64 offset=lba * io->Media->BlockSize;
    for(UINTN i=0; i<bytes; i++) ((UINT8 *)buf)[i]=(offset+i)%251;
    return EFI_SUCCESS;
}
'''
        source = SOURCE.read_text()
        code += function(source, 'ventoy_read_physical_bytes')
        code += "\n#define BOOLEAN int\n#define TRUE 1\n#define FALSE 0\n"
        code += (SOURCE.parent / 'BooPhanReadCache.h').read_text()
        code += r"""
int cache_case(int which, VOID *out) {
    MEDIA media={17,512,16384,4095,1}; BLOCK io={&media,mock_read};
    read_count=bad_calls=fail_at=fail_alloc=0;
    ventoy_read_cache_policy(which != 1);
    if(which==2) fail_at=1;
    if(which==3) fail_alloc=1;
    for(int i=0;i<32;i++) {
        EFI_STATUS s=ventoy_read_iso_bytes(&io,2048*i,2048,(UINT8*)out+2048*i);
        if(s) {ventoy_read_cache_free();return (int)s;}
    }
    if(which==4) {media.MediaId=18; if(ventoy_read_iso_bytes(&io,0,2048,out)==0)return 99;}
    if(which==5) {
        EFI_STATUS s=ventoy_read_iso_bytes(&io,2097152-2048,2048,out);
        if(s) return (int)s;
    }
    ventoy_read_cache_free();return 0;
}
"""
        code += r"""
#define TRUE 1
#define FALSE 0
#define VENTOY_ISO9660_SECTOR_OVERFLOW 0xFFFFFFFF
static struct { UINT32 disk_sector_size; UINT64 real_img_size_in_bytes; } mapped_chain;
static struct { EFI_BLOCK_IO_PROTOCOL *pRawBlockIo; } gBlockData;
typedef struct { UINT64 img_start_sector, img_end_sector, disk_start_sector; } ventoy_img_chunk;
typedef struct { UINT64 img_offset; UINT32 override_size; UINT8 override_data[512]; } ventoy_override_chunk;
typedef struct { UINT32 first_sector; } ventoy_iso9660_override;
static ventoy_img_chunk mapped_chunks[2], *g_chunk=mapped_chunks;
static ventoy_override_chunk overrides[1], *g_override_chunk=overrides;
static UINT32 g_img_chunk_num, g_override_chunk_num;
static int g_fixup_iso9660_secover_enable, g_fixup_iso9660_secover_start;
static UINT32 g_fixup_iso9660_secover_cur_secs;
static int g_blockio_start_record_bcd, g_blockio_bcd_read_done;
#define g_chain (&mapped_chain)
"""
        code += '#define ventoy_read_iso_bytes ventoy_read_physical_bytes\n'
        code += function(source, 'ventoy_read_iso_sector').replace('ventoy_read_iso_sector', 'mapped_iso_read')
        code += r"""
#undef g_chain
EFI_STATUS run_mapped(UINT32 block, UINT32 chain_sector, VOID *out, int gap, int fail) {
    MEDIA m={17,block,16384,2097152/block-1,1}; BLOCK io={&m,mock_read};
    mapped_chain.disk_sector_size=chain_sector; mapped_chain.real_img_size_in_bytes=8192;
    mapped_chunks[0]=(ventoy_img_chunk){0,1,4};
    mapped_chunks[1]=(ventoy_img_chunk){gap ? 3 : 2,3,33};
    g_img_chunk_num=2; g_override_chunk_num=0; gBlockData.pRawBlockIo=&io;
    read_count=bad_calls=0; fail_at=fail; fail_alloc=0;
    return mapped_iso_read(0,4,out);
}
"""

        code += r'''
EFI_STATUS run_native(UINT32 block, UINT32 align, UINT64 off, UINTN len, VOID *out, int fail, int alloc) {
    MEDIA m={17,block,align,block ? (2097152/block-1) : 0,1}; BLOCK io={&m,mock_read};
    read_count=bad_calls=0; fail_at=fail; fail_alloc=alloc;
    return ventoy_read_physical_bytes(&io,off,len,out);
}
int reads(void) { return read_count; }
int bad(void) { return bad_calls; }
int leaks(void) { return outstanding; }
typedef struct { UINT64 real_img_size_in_bytes, virt_img_size_in_bytes; } CHAIN;
typedef struct { UINT32 flag; UINT64 remap_lba; } ventoy_sector_flag;
typedef struct { UINT64 mem_sector_start,mem_sector_end,mem_sector_offset,remap_sector_start,remap_sector_end,org_sector_start; } ventoy_virt_chunk;
static CHAIN chain;
static CHAIN *g_chain=&chain;
static ventoy_sector_flag flags[512], *g_sector_flag=flags;
static UINT32 g_sector_flag_num=512;
static ventoy_virt_chunk node, *g_virt_chunk=&node;
static UINT32 g_virt_chunk_num;
static EFI_STATUS iso_result;
static UINT64 ventoy_fixup_iso9660_sector(UINT64 lba,UINT32 n) { return lba; }
static EFI_STATUS ventoy_read_iso_sector(UINT64 lba,UINTN n,VOID *out) {
    if(iso_result) return iso_result; memset(out,42,n*2048); return EFI_SUCCESS;
}
'''
        code += function(source, 'ventoy_block_io_read_real')
        code += r'''
EFI_STATUS run_virtual(int scenario, int error, VOID *out) {
    chain.real_img_size_in_bytes=2048; chain.virt_img_size_in_bytes=8192;
    memset(&node,0,sizeof(node)); iso_result=error ? EFI_DEVICE_ERROR : EFI_SUCCESS;
    g_virt_chunk_num=0;
    if(scenario==0) return ventoy_block_io_read_real(NULL,0,0,2048,out);
    if(scenario==1) return ventoy_block_io_read_real(NULL,0,0,4096,out);
    if(scenario==2) { node.remap_sector_start=2; node.remap_sector_end=3; node.org_sector_start=1; g_virt_chunk_num=1; return ventoy_block_io_read_real(NULL,0,2,2048,out); }
    return ventoy_block_io_read_real(NULL,0,1,2048,out);
}
'''
        (p / 'read.c').write_text(code)
        subprocess.run(['cc', '-shared', '-fPIC', '-std=c99', str(p / 'read.c'), '-o', str(p / 'read.so')], check=True)
        cls.lib = ctypes.CDLL(str(p / 'read.so'))
        cls.lib.cache_case.argtypes = [ctypes.c_int, ctypes.c_void_p]
        cls.lib.run_mapped.argtypes = [ctypes.c_uint32, ctypes.c_uint32, ctypes.c_void_p, ctypes.c_int, ctypes.c_int]
        cls.lib.run_mapped.restype = ctypes.c_uint64
        cls.lib.run_native.argtypes = [ctypes.c_uint32, ctypes.c_uint32, ctypes.c_uint64,
                                      ctypes.c_size_t, ctypes.c_void_p, ctypes.c_int, ctypes.c_int]
        cls.lib.run_native.restype = ctypes.c_uint64
        cls.lib.run_virtual.argtypes = [ctypes.c_int, ctypes.c_int, ctypes.c_void_p]
        cls.lib.run_virtual.restype = ctypes.c_uint64

    @classmethod
    def tearDownClass(cls):
        cls.temp.cleanup()

    def test_legacy_read_ahead_reduces_calls_without_changing_bytes(self):
        out=ctypes.create_string_buffer(65536)
        self.assertEqual(self.lib.cache_case(0,out),0)
        self.assertEqual(out.raw,bytes(i%251 for i in range(65536)))
        self.assertEqual(self.lib.reads(),1)
        self.assertEqual(self.lib.leaks(),0)
        self.assertEqual(self.lib.bad(),0)
        self.assertEqual(self.lib.cache_case(1,out),0)
        self.assertEqual(self.lib.reads(),32)
        self.assertEqual(self.lib.leaks(),0)

    def test_cache_fallback_allocation_failure_media_change_and_end_of_disk(self):
        for case in (2,3,4,5):
            with self.subTest(case=case):
                out=ctypes.create_string_buffer(65536)
                self.assertEqual(self.lib.cache_case(case,out),0)
                if case not in (4,5): self.assertEqual(out.raw,bytes(i%251 for i in range(65536)))
                self.assertEqual(self.lib.leaks(),0)

    def test_strict_firmware_alignment_native_sector_sizes_and_split_reads(self):
        for block in (512, 1024, 2048, 4096):
            for align in (0, 1, 4096, 16384):
                for offset, length, misalign in ((0,512,0),(2048,2048,1),(4099,17,3),(1536,300001,1)):
                    with self.subTest(block=block,align=align,offset=offset,length=length):
                        out = ctypes.create_string_buffer(length + 32)
                        ptr = ctypes.addressof(out) + misalign
                        result = self.lib.run_native(block,align,offset,length,ptr,0,0)
                        self.assertEqual(result,0)
                        self.assertEqual(ctypes.string_at(ptr,length),bytes((offset+i)%251 for i in range(length)))
                        self.assertEqual(self.lib.bad(),0)
                        self.assertEqual(self.lib.leaks(),0)
                        if length>131072: self.assertGreater(self.lib.reads(),1)

    def test_fragmented_iso_extents_native_geometry_and_incomplete_map(self):
        for block in (512, 4096):
            for chain_sector in (512, 4096):
                out = ctypes.create_string_buffer(8193)
                ptr = ctypes.addressof(out) + 1
                self.assertEqual(self.lib.run_mapped(block, chain_sector, ptr, 0, 0), 0)
                expected = b"".join(bytes((start * chain_sector + i) % 251 for i in range(4096)) for start in (4, 33))
                self.assertEqual(ctypes.string_at(ptr, 8192), expected)
                self.assertEqual(self.lib.bad(), 0)
                self.assertEqual(self.lib.leaks(), 0)
                self.assertEqual(self.lib.run_mapped(block, chain_sector, ptr, 1, 0), 7)
                self.assertEqual(self.lib.run_mapped(block, chain_sector, ptr, 0, 1), 7)

    def test_failure_is_returned_without_copying_invalid_scratch_data(self):
        out = ctypes.create_string_buffer(b'X'*4096)
        self.assertEqual(self.lib.run_native(4096,8192,17,2000,ctypes.addressof(out)+1,1,0),7)
        self.assertEqual(out.raw[1:2001],b'X'*2000)
        self.assertEqual(self.lib.leaks(),0)

    def test_invalid_media_bounds_alignment_and_allocation(self):
        out=ctypes.create_string_buffer(4096)
        for block,align,offset,length in ((0,1,0,1),(512,3,0,1),(4096,1,2097151,2)):
            self.assertNotEqual(self.lib.run_native(block,align,offset,length,out,0,0),0)
            self.assertEqual(self.lib.reads(),0)
        self.assertEqual(self.lib.run_native(4096,8192,17,2000,ctypes.addressof(out)+1,0,1),9)
        self.assertEqual(self.lib.leaks(),0)

    def test_iso_real_partial_and_virtual_remap_propagate_read_errors(self):
        for scenario in (0,1,2):
            out=ctypes.create_string_buffer(4096)
            self.assertEqual(self.lib.run_virtual(scenario,1,out),7)

    def test_unmapped_virtual_padding_is_zeroed(self):
        out=ctypes.create_string_buffer(b'X'*4096)
        self.assertEqual(self.lib.run_virtual(3,0,out),0)
        self.assertEqual(out.raw[:2048],bytes(2048))


if __name__ == '__main__':
    unittest.main()

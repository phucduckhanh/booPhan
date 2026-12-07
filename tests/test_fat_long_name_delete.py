"""Exercise the production FAT libraries on synthetic FAT16 images only."""

import ctypes
from pathlib import Path
import shlex
import os
import struct
import subprocess
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
SECTORS = 8192
FAT_SECTORS = 32
ROOT_SECTOR = 1 + 2 * FAT_SECTORS
DATA_SECTOR = ROOT_SECTOR + 32


def entry(name, cluster=0, size=0, attr=0x20):
    result = bytearray(32)
    result[:11] = name
    result[11] = attr
    struct.pack_into("<H", result, 26, cluster)
    struct.pack_into("<I", result, 28, size)
    return result


def long_entries(name, short):
    checksum = 0
    for value in short:
        checksum = (((checksum & 1) << 7) + (checksum >> 1) + value) & 255
    encoded = name.encode("utf-16le") + b"\0\0"
    chunks = [encoded[i:i + 26].ljust(26, b"\xff") for i in range(0, len(encoded), 26)]
    result = []
    for i in range(len(chunks) - 1, -1, -1):
        record = bytearray(32)
        record[0] = i + 1 + (0x40 if i == len(chunks) - 1 else 0)
        record[11] = 0x0F
        record[13] = checksum
        record[1:11], record[14:26], record[28:32] = chunks[i][:10], chunks[i][10:22], chunks[i][22:]
        result.append(record)
    return result


def image(subdirectory=False, first_slot=15):
    buf = bytearray(SECTORS * 512)
    buf[:11] = b"\xeb\x3c\x90MSDOS5.0"
    struct.pack_into("<H", buf, 11, 512)
    buf[13] = 1
    struct.pack_into("<H", buf, 14, 1)
    buf[16] = 2
    struct.pack_into("<HH", buf, 17, 512, SECTORS)
    buf[21] = 0xF8
    struct.pack_into("<H", buf, 22, FAT_SECTORS)
    buf[38] = 0x29
    buf[43:62] = b"TEST       FAT16   "
    buf[510:512] = b"\x55\xaa"
    target_cluster = 3 if subdirectory else 2
    fat = bytearray(FAT_SECTORS * 512)
    struct.pack_into("<HH", fat, 0, 0xFFF8, 0xFFFF)
    struct.pack_into("<H", fat, target_cluster * 2, 0xFFFF)
    if subdirectory:
        # Directory spans non-contiguous clusters, not just adjacent sectors.
        struct.pack_into("<H", fat, 4, 4)
        struct.pack_into("<H", fat, 8, 0xFFFF)
        buf[ROOT_SECTOR * 512:ROOT_SECTOR * 512 + 32] = entry(b"BOOT       ", 2, attr=0x10)
    for i in range(2):
        buf[(1 + i * FAT_SECTORS) * 512:(1 + (i + 1) * FAT_SECTORS) * 512] = fat
    buf[(DATA_SECTOR + target_cluster - 2) * 512:(DATA_SECTOR + target_cluster - 2) * 512 + 4] = b"test"

    records = [entry(("KEEP%04dTXT" % i).encode()) for i in range(first_slot)]
    records += long_entries("grubx64_real.efi", b"GRUBX6~1EFI")
    records.append(entry(b"GRUBX6~1EFI", target_cluster, 4))
    records += long_entries("keep-neighbor.efi", b"KEEPNE~1EFI")
    records.append(entry(b"KEEPNE~1EFI"))

    offsets = []
    for i, record in enumerate(records):
        sector = ROOT_SECTOR + i // 16
        if subdirectory:
            sector = DATA_SECTOR + (0 if i < 16 else 2)
        offset = sector * 512 + i % 16 * 32
        buf[offset:offset + 32] = record
        offsets.append(offset)
    return buf, offsets


class FatLongNameDeleteTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.temp.cleanup)
        build = Path(cls.temp.name)
        (build / "compat.h").write_text('''#include <string.h>
static inline int strcpy_s(char *d, size_t n, const char *s) {
    if (strlen(s) >= n) return 1;
    strcpy(d, s); return 0;
}
''')
        (build / "test.c").write_text('''
#include <stdio.h>
#include <string.h>
#include "fat_filelib.h"
static unsigned char *disk;
void Log(const char *fmt, ...) { (void)fmt; }
void ventoy_syslog_printf(const char *fmt, ...) { (void)fmt; }
static int read_sector(uint32 sector, uint8 *out, uint32 count) {
    if (sector >= 8192 || count > 8192 - sector) return 0;
    memcpy(out, disk + sector * 512, count * 512); return 1;
}
static int write_sector(uint32 sector, uint8 *in, uint32 count) {
    if (sector >= 8192 || count > 8192 - sector) return 0;
    memcpy(disk + sector * 512, in, count * 512); return 1;
}
int remove_file(unsigned char *image, const char *path) {
    int rc;
    disk = image; fl_init();
    if (fl_attach_media(read_sector, write_sector)) return -2;
    rc = fl_remove(path); fl_shutdown(); return rc;
}
''')
        cls.libraries = []
        for i, relative in enumerate(("Ventoy2Disk/Ventoy2Disk/fat_io_lib", "LinuxGUI/Ventoy2Disk/Lib/fat_io_lib", "vtoycli/fat_io_lib/release")):
            fat = ROOT / relative
            output = build / ("fat%d.so" % i)
            subprocess.run(shlex.split(os.environ.get("CC", "cc")) + [
                "-shared", "-fPIC", "-std=gnu99", "-DFATFS_INC_FORMAT_SUPPORT=0",
                "-include", str(build / "compat.h"), "-I" + str(fat), str(build / "test.c")
            ] + [str(p) for p in fat.glob("fat_*.c")] + ["-o", str(output)], check=True)
            lib = ctypes.CDLL(str(output))
            lib.remove_file.argtypes = [ctypes.c_void_p, ctypes.c_char_p]
            cls.libraries.append(lib)

    def test_removes_entire_long_name_without_changing_neighbor(self):
        for lib in self.libraries:
            for subdirectory in (False, True):
                for slot in (2, 14, 15):
                    with self.subTest(lib=lib._name, subdirectory=subdirectory, slot=slot):
                        before, offsets = image(subdirectory, slot)
                        buf = ctypes.create_string_buffer(bytes(before), len(before))
                        path = b"/BOOT/grubx64_real.efi" if subdirectory else b"/grubx64_real.efi"
                        self.assertEqual(lib.remove_file(buf, path), 0)
                        after = buf.raw
                        for i, at in enumerate(offsets):
                            expected = bytearray(before[at:at + 32])
                            if slot <= i <= slot + 2:
                                expected[0] = 0xE5
                            self.assertEqual(after[at:at + 32], expected)
                        first_fat = after[512:(1 + FAT_SECTORS) * 512]
                        second_fat = after[(1 + FAT_SECTORS) * 512:(1 + 2 * FAT_SECTORS) * 512]
                        self.assertEqual(first_fat, second_fat)
                        target_cluster = 3 if subdirectory else 2
                        self.assertEqual(struct.unpack_from("<H", first_fat, target_cluster * 2)[0], 0)
                        # No directory cluster was freed while removing the file.
                        if subdirectory:
                            self.assertEqual(struct.unpack_from("<H", after, 512 + 4)[0], 4)
                            self.assertEqual(struct.unpack_from("<H", after, 512 + 8)[0], 0xFFFF)


if __name__ == "__main__":
    unittest.main()

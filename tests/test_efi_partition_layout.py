"""Run the real partition routines without opening or writing a physical disk.

Only the relevant function bodies are compiled: the legacy translation units
also depend on Linux/Win32 device APIs unavailable on the other platform.
The real packed layout header and CRC implementation are used unchanged.
"""

import ctypes
import os
from pathlib import Path
import re
import shlex
import struct
import subprocess
import tempfile
import unittest
import uuid
import zlib


ROOT = Path(__file__).resolve().parents[1]
CORE = ROOT / "LinuxGUI/Ventoy2Disk/Core"
ESP = uuid.UUID("c12a7328-f81f-11d2-ba4b-00a0c93ec93b").bytes_le
BASIC = uuid.UUID("ebd0a0a2-b9e5-4433-87c0-68b6b72699c7").bytes_le
GPT_SIZE = 34 * 512
BOOT_ENTRY = 1024 + 128
ATTR = BOOT_ENTRY + 48


def function(source, name):
    match = re.search(r"^(?:(?:static|STATIC) )?(?:int|BOOL|EFI_STATUS(?: EFIAPI)?) "
                      + name + r"\s*\([^;]*?\)\s*\{", source, re.M)
    if not match:
        raise AssertionError("Cannot locate production function " + name)
    depth = 1
    end = match.end()
    while depth:
        depth += (source[end] == "{") - (source[end] == "}")
        end += 1
    return source[match.start():end]


def refresh_crc(buf):
    struct.pack_into("<I", buf, 512 + 88, zlib.crc32(buf[1024:]))
    struct.pack_into("<I", buf, 512 + 16, 0)
    struct.pack_into("<I", buf, 512 + 16, zlib.crc32(buf[512:512 + 92]))


class EfiPartitionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.temp.cleanup)
        build = Path(cls.temp.name)
        linux = (CORE / "ventoy_util.c").read_text()
        windows = (ROOT / "Ventoy2Disk/Ventoy2Disk/PhyDrive.c").read_text()
        functions = "\n".join(function(linux, name) for name in (
            "VentoyGetLocalBootImg", "VentoyFillProtectMBR", "ventoy_fill_gpt_partname",
            "ventoy_normalize_efi_part", "ventoy_fill_gpt"))
        c = '''
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <stdarg.h>
#ifdef strlcpy
#undef strlcpy
#endif
#include "ventoy_define.h"
uint8_t g_mbr_template[512];
void ventoy_gen_preudo_uuid(void *p) { memset(p, 0xA5, 16); }
void ventoy_syslog(int level, const char *fmt, ...) { (void)level; (void)fmt; }
typedef int BOOL;
typedef uint64_t UINT64;
typedef struct { int PhyDrive; } PHY_DRIVE_INFO;
#define TRUE 1
#define FALSE 0
#define Log(...) ((void)0)
int esp_calls, basic_calls, api_success;
uint64_t last_offset;
BOOL DISK_ChangeVtoyEFI2ESP(int drive, UINT64 offset) {
    esp_calls++; last_offset = offset; return drive == 7 && api_success;
}
BOOL DISK_ChangeVtoyEFI2Basic(int drive, UINT64 offset) {
    basic_calls++; last_offset = offset; return drive == 7 && api_success;
}
'''
        c += functions + "\n" + function(windows, "VentoyFinishEfiPartitionType")
        c += '''
int finish_type(int was_esp, int changed, int result, int api_result) {
    PHY_DRIVE_INFO drive = {7};
    esp_calls = basic_calls = 0; last_offset = 0; api_success = api_result;
    return VentoyFinishEfiPartitionType(&drive, 4096, was_esp, changed, result);
}
'''
        (build / "efi.c").write_text(c)
        libpath = build / "efi.so"
        subprocess.run(shlex.split(os.environ.get("CC", "cc")) + [
            "-std=gnu99", "-shared", "-fPIC", "-Wall", "-Wextra", "-Werror",
            "-I" + str(CORE), str(build / "efi.c"), str(CORE / "ventoy_crc32.c"),
            "-o", str(libpath)], check=True)
        cls.lib = ctypes.CDLL(str(libpath))
        cls.lib.ventoy_fill_gpt.argtypes = [ctypes.c_uint64, ctypes.c_uint64,
                                          ctypes.c_int, ctypes.c_void_p]
        cls.lib.ventoy_normalize_efi_part.argtypes = [ctypes.c_void_p]
        cls.lib.finish_type.argtypes = [ctypes.c_int] * 4

    def fresh_gpt(self, size=16 * 1024**3, reserve=0, align=1):
        buf = ctypes.create_string_buffer(GPT_SIZE)
        self.assertEqual(self.lib.ventoy_fill_gpt(size, reserve, align, buf), 0)
        return bytearray(buf.raw)

    def normalize(self, buf):
        mem = ctypes.create_string_buffer(bytes(buf), len(buf))
        result = self.lib.ventoy_normalize_efi_part(mem)
        return result, bytearray(mem.raw)

    def assert_crc(self, buf):
        header = bytearray(buf[512:512 + 92])
        crc = struct.unpack_from("<I", header, 16)[0]
        struct.pack_into("<I", header, 16, 0)
        self.assertEqual(crc, zlib.crc32(header))
        self.assertEqual(struct.unpack_from("<I", header, 88)[0], zlib.crc32(buf[1024:]))

    def test_new_gpt_keeps_data_and_creates_discoverable_esp(self):
        for size in (256 * 1024**2, 16 * 1024**3, 3 * 1024**4):
            for reserve in (0, 64 * 1024**2):
                for align in (0, 1):
                    with self.subTest(size=size, reserve=reserve, align=align):
                        buf = self.fresh_gpt(size, reserve, align)
                        self.assertEqual(buf[1024:1040], BASIC)
                        self.assertEqual(buf[BOOT_ENTRY:BOOT_ENTRY + 16], ESP)
                        start, end, attr = struct.unpack_from("<QQQ", buf, BOOT_ENTRY + 32)
                        data_start, data_end = struct.unpack_from("<QQ", buf, 1024 + 32)
                        self.assertEqual(data_start, 2048)
                        self.assertEqual(start, data_end + 1)
                        self.assertEqual(end - start + 1, 65536)
                        self.assertEqual(attr, 0x8000000000000000)
                        self.assertLess(end, size // 512 - 33 - reserve // 512)
                        if align:
                            self.assertEqual(start % 8, 0)
                        self.assert_crc(buf)

    def test_update_migrates_basic_type_even_when_attributes_already_match(self):
        before = self.fresh_gpt()
        before[BOOT_ENTRY:BOOT_ENTRY + 16] = BASIC
        refresh_crc(before)
        result, after = self.normalize(before)
        self.assertEqual(result, 1)
        self.assertEqual(after[BOOT_ENTRY:BOOT_ENTRY + 16], ESP)
        # Only boot type and GPT checksums may change in this migration.
        allowed = set(range(BOOT_ENTRY, BOOT_ENTRY + 16))
        allowed.update(range(528, 532))
        allowed.update(range(600, 604))
        self.assertTrue(all(a == b or i in allowed for i, (a, b) in enumerate(zip(before, after))))
        self.assert_crc(after)

    def test_update_clears_firmware_ignore_bit_without_moving_partitions(self):
        before = self.fresh_gpt()
        struct.pack_into("<Q", before, ATTR, 0x8000000000000002)
        refresh_crc(before)
        result, after = self.normalize(before)
        self.assertEqual(result, 1)
        self.assertEqual(struct.unpack_from("<Q", after, ATTR)[0], 0x8000000000000000)
        self.assertEqual(before[BOOT_ENTRY + 16:ATTR], after[BOOT_ENTRY + 16:ATTR])
        self.assertEqual(before[1024:BOOT_ENTRY], after[1024:BOOT_ENTRY])
        self.assert_crc(after)

    def test_update_is_idempotent(self):
        before = self.fresh_gpt()
        self.assertEqual(self.normalize(before), (0, before))

    def test_corrupt_header_or_table_is_rejected_without_changes(self):
        for offset in (528, BOOT_ENTRY + 24):
            before = self.fresh_gpt()
            before[offset] ^= 1
            self.assertEqual(self.normalize(before), (-1, before))

    def test_unexpected_boot_partition_size_is_rejected(self):
        before = self.fresh_gpt()
        start = struct.unpack_from("<Q", before, BOOT_ENTRY + 32)[0]
        struct.pack_into("<Q", before, BOOT_ENTRY + 40, start + 131072 - 1)
        refresh_crc(before)
        self.assertEqual(self.normalize(before), (-1, before))

    def test_windows_update_preserves_or_migrates_esp_and_restores_on_failure(self):
        # was ESP, temporarily changed type, update result, ESP calls, Basic calls
        cases = ((1, 0, 0, 0, 0), (1, 1, 0, 0, 0),
                 (0, 0, 0, 1, 0), (0, 1, 0, 0, 0),
                 (1, 0, 1, 0, 0), (1, 1, 1, 0, 0),
                 (0, 0, 1, 0, 0), (0, 1, 1, 0, 1))
        for was_esp, changed, result, esp, basic in cases:
            with self.subTest(was_esp=was_esp, changed=changed, result=result):
                self.assertEqual(self.lib.finish_type(was_esp, changed, result, 1), result)
                self.assertEqual(ctypes.c_int.in_dll(self.lib, "esp_calls").value, esp)
                self.assertEqual(ctypes.c_int.in_dll(self.lib, "basic_calls").value, basic)
                if esp or basic:
                    self.assertEqual(ctypes.c_uint64.in_dll(self.lib, "last_offset").value, 4096 * 512)

    def test_windows_type_change_failure_does_not_report_success(self):
        self.assertEqual(self.lib.finish_type(0, 0, 0, 0), 1)


if __name__ == "__main__":
    unittest.main()

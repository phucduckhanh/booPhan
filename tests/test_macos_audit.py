"""Run the shipped read-only audit against controlled GPT/FAT/EFI images."""
import hashlib
from pathlib import Path
import struct
import subprocess
import sys
import tempfile
import unittest
import uuid
import zlib

ROOT = Path(__file__).resolve().parents[1]


def fixture():
    sectors = 32768
    first, last = 2048, sectors - 34
    image = bytearray(sectors * 512)
    image[450] = 0xee
    struct.pack_into("<II", image, 454, 1, sectors - 1)
    image[510:512] = b"\x55\xaa"
    table = bytearray(16384)
    table[:16] = uuid.UUID("c12a7328-f81f-11d2-ba4b-00a0c93ec93b").bytes_le
    table[16:32] = uuid.UUID(int=2).bytes_le
    struct.pack_into("<QQQ", table, 32, first, last, 0)
    for lba, other, entries_lba in ((1, sectors-1, 2), (sectors-1, 1, sectors-33)):
        header = bytearray(512)
        header[:8] = b"EFI PART"
        struct.pack_into("<III", header, 8, 0x10000, 92, 0)
        struct.pack_into("<QQQQ", header, 24, lba, other, 34, sectors-34)
        header[56:72] = uuid.UUID(int=1).bytes_le
        struct.pack_into("<QIII", header, 72, entries_lba, 128, 128, zlib.crc32(table))
        struct.pack_into("<I", header, 16, zlib.crc32(header[:92]))
        image[lba*512:(lba+1)*512] = header
        image[entries_lba*512:entries_lba*512+len(table)] = table
    start = first * 512
    bpb = bytearray(512)
    bpb[:3] = b"\xeb\x3c\x90"
    struct.pack_into("<H", bpb, 11, 512)
    bpb[13] = 1
    struct.pack_into("<H", bpb, 14, 1)
    bpb[16] = 2
    struct.pack_into("<H", bpb, 17, 512)
    struct.pack_into("<H", bpb, 19, last-first+1)
    bpb[21] = 0xf8
    struct.pack_into("<H", bpb, 22, 120)
    bpb[510:512] = b"\x55\xaa"
    image[start:start+512] = bpb
    fat = bytearray(120*512)
    struct.pack_into("<7H", fat, 0, 0xfff8, 0xffff, 0xffff, 0xffff, 0xffff, 0xffff, 0xffff)
    for copy in range(2):
        pos = start+(1+copy*120)*512
        image[pos:pos+len(fat)] = fat
    root = start+241*512
    data = root+32*512
    def entry(name, attr, cluster, size=0):
        row = bytearray(32)
        row[:11] = name
        row[11] = attr
        struct.pack_into("<H", row, 26, cluster)
        struct.pack_into("<I", row, 28, size)
        return row
    image[root:root+32] = entry(b"EFI        ", 16, 2)
    image[data:data+32] = entry(b".          ", 16, 2)
    image[data+32:data+64] = entry(b"..         ", 16, 0)
    image[data+64:data+96] = entry(b"BOOT       ", 16, 3)
    image[data+512:data+544] = entry(b".          ", 16, 3)
    image[data+544:data+576] = entry(b"..         ", 16, 2)
    image[data+576:data+608] = entry(b"BOOTX64 EFI", 32, 4, 512)
    pe = bytearray(512)
    pe[:2] = b"MZ"
    struct.pack_into("<I", pe, 60, 128)
    pe[128:132] = b"PE\0\0"
    struct.pack_into("<H", pe, 132, 0x8664)
    struct.pack_into("<H", pe, 128+24+68, 10)
    image[data+1024:data+1536] = pe
    log = b"\xff\xfe" + "phase=EFI_started; ghi log\n".encode("utf-16-le")
    short = b"BOOPHA~1TXT"
    checksum = 0
    for value in short:
        checksum = (((checksum & 1) << 7) + (checksum >> 1) + value) & 255
    text = ("booPhan-BootLog.txt\0").encode("utf-16-le").ljust(52, b"\xff")
    for slot, ordinal in ((1, 0x42), (2, 1)):
        row = bytearray(32)
        row[0], row[11], row[13] = ordinal, 15, checksum
        part = text[13*2:26*2] if slot == 1 else text[:26]
        row[1:11], row[14:26], row[28:32] = part[:10], part[10:22], part[22:26]
        image[root+slot*32:root+(slot+1)*32] = row
    image[root+96:root+128] = entry(short, 32, 5, len(log))
    image[data+1536:data+1536+len(log)] = log
    image[data+608:data+640] = entry(b"REFIND  LOG", 32, 6, len(log))
    image[data+2048:data+2048+len(log)] = log
    return image, hashlib.sha256(pe).hexdigest()


class ReadOnlyAudit(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.temp.cleanup)
        folder = Path(cls.temp.name)
        fat = ROOT / "Ventoy2Disk/Ventoy2Disk/fat_io_lib"
        src = ROOT / "tools/macos-diagnostics"
        cls.binary = folder / "audit"
        libs = ["-lz"] if sys.platform == "darwin" else ["-lz", "-lcrypto"]
        subprocess.run(["cc", "-std=gnu99", "-Wno-deprecated-declarations", "-DFATFS_INC_WRITE_SUPPORT=0", "-DFATFS_INC_FORMAT_SUPPORT=0", "-include", str(src/"compat.h"), "-I"+str(fat), str(src/"audit.c")]+[str(p) for p in fat.glob("*.c")]+libs+["-o", str(cls.binary)], check=True)

    def run_image(self, image, size=None):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)/"input.img"
            path.write_bytes(image)
            path.chmod(0o444)
            args = [str(self.binary), str(path)] + ([str(size)] if size else [])
            output = subprocess.check_output(args, text=True)
            self.assertEqual(hashlib.sha256(path.read_bytes()).digest(), hashlib.sha256(image).digest())
            return output

    def test_valid_geometry_and_real_fat_file_hash_without_writes(self):
        image, digest = fixture()
        out = self.run_image(image)
        self.assertIn("gpt.backup_at_device_end=YES", out)
        self.assertIn("gpt.tables_match=YES", out)
        self.assertIn("fat.mirrors=MATCH", out)
        self.assertIn("sha256="+digest, out)
        self.assertIn("machine=0x8664 subsystem=10", out)

    def test_image_written_to_larger_usb_is_flagged(self):
        image, _ = fixture()
        out = self.run_image(image, 8*1024**3)
        self.assertIn("finding=GPT_BACKUP_NOT_AT_PHYSICAL_END", out)

    def test_corrupt_primary_and_backup_tables_are_detected(self):
        image, _ = fixture()
        image[1024+16] ^= 1
        self.assertIn("finding=GPT_TABLE_CRC_MISMATCH", self.run_image(image))
        image, _ = fixture()
        image[-33*512+16] ^= 1
        self.assertIn("finding=GPT_BACKUP_TABLE_MISMATCH", self.run_image(image))

    def test_unmounted_fat_utf16_logs_are_exported(self):
        image, _ = fixture()
        out = self.run_image(image)
        self.assertIn("LOG_FILE_BEGIN /booPhan-BootLog.txt", out)
        self.assertIn("LOG_FILE_BEGIN /EFI/BOOT/refind.log", out)
        self.assertEqual(out.count("phase=EFI_started; ghi log"), 2)

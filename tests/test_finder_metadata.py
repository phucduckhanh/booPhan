"""Check the single VFAT name fix without changing payload bytes or FATs."""
from pathlib import Path
import struct
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from fat_finder_metadata import normalize


class FinderMetadata(unittest.TestCase):
    def fixture(self):
        image = bytearray(32 * 1024 * 1024)
        image[510:512] = b"\x55\xaa"
        struct.pack_into("<H", image, 11, 512)
        image[13] = 1
        struct.pack_into("<H", image, 14, 1)
        image[16] = 2
        struct.pack_into("<H", image, 17, 16)
        struct.pack_into("<H", image, 22, 256)
        root = 513 * 512
        image[root:root + 11] = b"BOOPHAN    "
        image[root + 11] = 8
        row = bytearray(32)
        row[:11] = b"_~1        "
        row[11] = 32
        struct.pack_into("<H", row, 26, 2)
        struct.pack_into("<I", row, 28, 82)
        checksum = 0
        for b in row[:11]:
            checksum = (((checksum & 1) << 7) + (checksum >> 1) + b) & 255
        lfn = bytearray(32)
        lfn[0], lfn[11], lfn[13] = 0x41, 15, checksum
        text = "._\0".encode("utf-16-le").ljust(26, b"\xff")
        lfn[1:11], lfn[14:26], lfn[28:32] = text[:10], text[10:22], text[22:26]
        image[root + 32:root + 64], image[root + 64:root + 96] = lfn, row
        data = root + 512
        image[data:data + 8] = b"\0\5\x16\7\0\2\0\0"
        image[data + 58] = 4
        image[1024 * 1024:1024 * 1024 + 11] = b"EFI-payload"
        return bytes(image), root

    def test_only_lfn_changes_and_repeated_normalization_is_stable(self):
        before, root = self.fixture()
        after = normalize(before)
        self.assertEqual(before[:root + 32], after[:root + 32])
        self.assertEqual(before[root + 64:], after[root + 64:])
        row = after[root + 32:root + 64]
        self.assertEqual((row[1:11] + row[14:26] + row[28:32]).decode("utf-16-le").split("\0")[0], "._.")
        self.assertEqual(normalize(after), after)

    def test_wrong_checksum_or_metadata_is_rejected(self):
        before, root = self.fixture()
        for offset in (root + 32 + 13, root + 512):
            bad = bytearray(before)
            bad[offset] ^= 1
            with self.assertRaises(ValueError):
                normalize(bad)


if __name__ == "__main__":
    unittest.main()

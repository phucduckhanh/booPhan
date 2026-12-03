"""Exercise the production erase-word validator without Win32 UI or disks."""
import ctypes
import itertools
from pathlib import Path
import subprocess
import tempfile
import unittest
from test_efi_partition_layout import function

ROOT = Path(__file__).resolve().parents[1]


class EraseConfirmation(unittest.TestCase):
    def test_exact_word_accepts_all_case_variants_only(self):
        source = (ROOT / "Ventoy2Disk/Ventoy2Disk/YesDialog.c").read_text(encoding="utf-16")
        body = function(source, "VentoyConfirmYes")
        with tempfile.TemporaryDirectory() as tmp:
            c = Path(tmp) / "yes.c"
            lib = Path(tmp) / "yes.so"
            c.write_text("#include <stddef.h>\n#include <strings.h>\n#define _stricmp strcasecmp\n" + body)
            subprocess.run(["cc", "-shared", "-fPIC", "-Wall", "-Werror", str(c), "-o", str(lib)], check=True)
            check = ctypes.CDLL(str(lib)).VentoyConfirmYes
            check.argtypes = [ctypes.c_char_p]
            for letters in itertools.product(*[(c.lower(), c.upper()) for c in "yes"]):
                self.assertEqual(check("".join(letters).encode()), 1)
            for invalid in (None, b"", b"y", b"YES!", b" YES", b"yes ", b"ye", b"yes\nyes"):
                self.assertEqual(check(invalid), 0)


if __name__ == "__main__":
    unittest.main()

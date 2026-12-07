"""Compile the real EFI key drain against a stuck-success firmware mock."""
from pathlib import Path
import subprocess
import tempfile
import unittest
import re

ROOT = Path(__file__).resolve().parents[1]


class KeyboardDrain(unittest.TestCase):
    def test_repeating_key_never_causes_unbounded_drain(self):
        src = (ROOT / 'EDK2/edk2_mod/edk2-edk2-stable201911/MdeModulePkg/Application/Ventoy/Ventoy.c').read_text()
        code = '''
#include <stdint.h>
typedef void VOID;
typedef uintptr_t UINTN;
typedef int EFI_INPUT_KEY;
#define EFIAPI
#define FALSE 0
#define EFI_SUCCESS 0
static int reads, resets;
typedef struct INPUT INPUT;
struct INPUT { int (*Reset)(INPUT *, int); int (*ReadKeyStroke)(INPUT *, EFI_INPUT_KEY *); };
static int reset(INPUT *p, int v) { resets++; return 0; }
static int read_key(INPUT *p, EFI_INPUT_KEY *key) { reads++; return 0; }
static INPUT input = { reset, read_key };
static struct { INPUT *ConIn; } system_table = { &input }, *gST = &system_table;
'''
        code += re.search(r'VOID EFIAPI ventoy_clear_input\(VOID\)\n\{.*?\n\}', src, re.S).group(0)
        code += '\nint run(void) { ventoy_clear_input(); return reads; }\nint reset_count(void) { return resets; }\n'
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            (folder/'drain.c').write_text(code)
            lib = folder/'drain.so'
            subprocess.run(['cc','-shared','-fPIC',str(folder/'drain.c'),'-o',str(lib)], check=True)
            # Run in a child process with a timeout so the pre-fix code produces
            # a controlled test failure instead of hanging the test runner.
            result = subprocess.check_output(['python3','-c',
                'import ctypes,sys; x=ctypes.CDLL(sys.argv[1]); print(x.run(),x.reset_count())',str(lib)],
                text=True, timeout=3)
            self.assertEqual(result.strip(), '32 2')

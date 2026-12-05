"""Release builds keep one version source and hide BP-* traces unless debug is on."""
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]
VERSION = (ROOT / 'VERSION').read_text().strip()
GRUB = (ROOT / 'INSTALL/grub/grub.cfg').read_text()
APP = ROOT / 'EDK2/edk2_mod/edk2-edk2-stable201911/MdeModulePkg/Application/Ventoy'


class ReleaseHygiene(unittest.TestCase):
    def test_version_matches_everywhere(self):
        self.assertRegex(VERSION, r'^\d+\.\d+\.\d+$')
        self.assertIn(f'set VENTOY_VERSION="{VERSION}"', GRUB)
        nsi = (ROOT / 'Installer/Windows/booPhan.nsi').read_text()
        self.assertIn(f'!define VERSION "{VERSION}"', nsi)
        self.assertIn(f'## {VERSION} ', (ROOT / 'CHANGELOG.md').read_text())
        theme = (ROOT / 'INSTALL/grub/themes/boophan/theme.txt').read_text()
        self.assertIn(f'text = "booPhan {VERSION}"', theme)
        collector = (ROOT / 'tools/macos-diagnostics/Thu-log-booPhan.command').read_text()
        self.assertIn(f'booPhan-{VERSION}-readonly', collector)
        self.assertRegex((ROOT / 'BUILD_EDITION').read_text().strip(), r'^\d{8}-r\d+$')

    def test_no_hardcoded_version_or_test_flags_in_grub(self):
        self.assertNotIn('BOOPHAN_TEST_BUILD', GRUB)
        for line in GRUB.splitlines():
            if 'VENTOY_VERSION=' in line:
                continue
            self.assertNotRegex(line, re.escape(VERSION), line)

    def test_grub_traces_require_debug(self):
        for line in GRUB.splitlines():
            if 'echo "' in line and re.search(r"BP-GRUB 0[013]", line):
                self.assertIn('vtdebug_flag', line, line)
        self.assertRegex(GRUB, r'if \[ -n "\$\{vtdebug_flag\}" \]; then\n\s+set boophan_normal_trace=1')

    def test_efi_traces_require_debug(self):
        for name in ('Ventoy.c', 'VentoyProtocol.c'):
            src = (APP / name).read_text()
            self.assertNotRegex(src, r'(?<![_a-z])Print\(L"BP-EFI', name)
        ventoy = (APP / 'Ventoy.c').read_text()
        self.assertIn('if (gDebugPrint && gST != NULL', ventoy)
        main = ventoy[ventoy.index('EFI_STATUS EFIAPI VentoyEfiMain'):]
        self.assertLess(main.index('ventoy_detect_debug_early(ImageHandle);'), main.index('BP-EFI E01'))
        self.assertNotIn('Test build.', ventoy)


if __name__ == '__main__':
    unittest.main()

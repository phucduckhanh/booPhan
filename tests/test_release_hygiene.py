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


    def test_menu_has_no_upstream_corner_label_and_cli_clears_firmware_text(self):
        src = (ROOT / "GRUB2/MOD_SRC/grub-2.04/grub-core/ventoy/ventoy_cmd.c").read_text()
        body = src.split("int ventoy_fill_data(", 1)[1].split("\n}\n", 1)[0]
        self.assertRegex(body, r"(?s)#pragma GCC diagnostic pop\s*(/\*.*?\*/\s*)?len = 0;")
        cfg = (ROOT / "INSTALL/grub/grub.cfg").read_text()
        cli = cfg.split("function ventoy_cli_console {", 1)[1].split("\n}\n", 1)[0]
        self.assertIn("clear", cli)
        self.assertIn("vtdebug_flag", cli)

    def test_startup_manager_label_is_booPhan(self):
        boot = ROOT / "INSTALL/EFI/BOOT"
        self.assertEqual((boot / ".contentDetails").read_bytes(), b"booPhan")
        for name, scale in ((".disk_label", 1), (".disk_label_2x", 2)):
            data = (boot / name).read_bytes()
            width, height = int.from_bytes(data[1:3], "big"), int.from_bytes(data[3:5], "big")
            self.assertEqual(data[0], 1)
            self.assertEqual(height, 12 * scale)
            self.assertEqual(len(data), 5 + width * height)

    def test_full_build_signs_payload_before_caching_or_upload(self):
        ci = (ROOT / ".github/workflows/ci.yml").read_text()
        sign = ci.index("tools/sign_boot_payload.py")
        self.assertLess(ci.index("docker compose up"), sign)
        self.assertLess(sign, ci.index("Cache completed payload"))
        self.assertIn("secrets.BOOPHAN_SB_KEY", ci)

    def test_menu_uses_screen_aspect_by_default(self):
        cfg = (ROOT / "INSTALL/grub/grub.cfg").read_text()
        self.assertIn("vt_pick_screen_mode vtBestMode", cfg)
        src = (ROOT / "GRUB2/MOD_SRC/grub-2.04/grub-core/ventoy/ventoy_cmd.c").read_text()
        self.assertIn('{ "vt_pick_screen_mode", ventoy_cmd_pick_screen_mode,', src)

    def test_secure_boot_support_defaults_on_in_every_installer(self):
        win = (ROOT / 'Ventoy2Disk/Ventoy2Disk/WinDialog.c').read_bytes().decode('utf-16')
        self.assertIn('BOOL g_SecureBoot = TRUE;', win)
        self.assertIn('TEXT("SecureBoot"), 1,', win)
        new_disk = win[win.index('Not a booPhan disk'):][:600]
        self.assertIn('g_SecureBoot = TRUE;', new_disk)
        self.assertIn('ShowWindow(g_LocalIconSecureHwnd, SW_NORMAL);', new_disk)
        self.assertIn('MF_CHECKED)', new_disk)

        worker = (ROOT / 'INSTALL/tool/VentoyWorker.sh').read_text()
        self.assertIn('SECUREBOOT=""\n', worker)
        install = worker[worker.index('esp partition processing'):][:300]
        self.assertIn('SECUREBOOT="YES"', install)
        self.assertIn('if [ -z "$SECUREBOOT" ]; then', worker)  # update keeps the disk's setting

        gtk = (ROOT / 'LinuxGUI/Ventoy2Disk/GTK/ventoy_gtk.c').read_text()
        self.assertIn('gtk_check_menu_item_set_active(g_menu_item_secure_boot, 1);', gtk)

        qt = (ROOT / 'LinuxGUI/Ventoy2Disk/QT/ventoy2diskwindow.cpp').read_text()
        self.assertIn('if (!(ui->actionSecure_Boot_Support->isChecked()))', qt)

        web = (ROOT / 'LinuxGUI/WebUI/index.html').read_text()
        self.assertNotIn('secure_boot_check(0);', web)

if __name__ == '__main__':
    unittest.main()

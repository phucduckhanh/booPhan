"""Execute the real GRUB Windows menu with EFI failure/success boundaries."""
from pathlib import Path
import re
import subprocess
import unittest

ROOT = Path(__file__).resolve().parents[1]
CFG = (ROOT / 'INSTALL/grub/grub.cfg').read_text()


def grub_function(name):
    start = CFG.index('function ' + name + ' {')
    tail = CFG[start:]
    match = re.search(r'\nfunction ', tail)
    result = tail[:match.start()] if match else tail
    # GRUB's set assignment is Bash's plain assignment. All other commands here
    # use shell-compatible syntax, so failures exercise the shipped control flow.
    return re.sub(r'(?m)^(\s*)set ', r'\1', result).replace('(loop)/', '"(loop)"/')


class NormalHandoff(unittest.TestCase):
    def run_menu(self, mode='normal', chain_fail=0, load_fail=0):
        script = r'''
vt_chosen_name=Socola.ISO
chosen_path=/Socola.ISO
ventoy_compatible=YES
ventoy_fs_probe=udf
vtoy_path='(hd0,2)/ventoy'
VTOY_EFI_ARCH=x64
vtoy_display_mode=GUI
vt_windows_reset() { :; }
vt_check_mode() { [ "$1" = 4 ] && [ "$mode" = wimboot ]; }
vt_windows_collect_wim_patch() { :; }
vt_windows_count_wim_patch() { vt_wim_cnt=1; }
locate_wim() { :; }
ventoy_debug_pause() { :; }
ventoy_acpi_param() { :; }
ventoy_pause() { echo 'event=pause'; }
terminal_output() { echo "event=terminal:$1"; }
vt_windows_chain_data() {
    echo 'event=prepare'
    vtoy_chain_mem_addr=1234
    vtoy_chain_mem_size=4096
    return "$chain_fail"
}
vtoy_wimboot_func() { echo 'event=wimboot'; }
chainloader() { echo 'event=LoadImage'; return "$load_fail"; }
boot() { echo 'event=StartImage'; }
'''
        script += grub_function('ventoy_cli_console') + '\n'
        script += grub_function('uefi_windows_menu_func') + '\n'
        script += 'uefi_windows_menu_func "(hd0,1)" /Socola.ISO\n'
        return subprocess.check_output(['/bin/bash', '-c', script], text=True,
                                       env={'mode': mode, 'chain_fail': str(chain_fail), 'load_fail': str(load_fail)})

    def test_normal_releases_gfxterm_before_load_without_wimboot(self):
        out = self.run_menu()
        self.assertLess(out.index('event=terminal:console'), out.index('event=prepare'))
        self.assertLess(out.index('event=prepare'), out.index('event=LoadImage'))
        self.assertLess(out.index('event=LoadImage'), out.index('event=StartImage'))
        self.assertNotIn('event=wimboot', out)

    def test_failed_chain_does_not_boot_stale_chain_memory(self):
        out = self.run_menu(chain_fail=1)
        self.assertNotIn('event=LoadImage', out)
        self.assertNotIn('event=StartImage', out)

    def test_failed_loadimage_never_calls_startimage(self):
        out = self.run_menu(load_fail=1)
        self.assertIn('event=LoadImage', out)
        self.assertNotIn('event=StartImage', out)
        self.assertIn('boot cancelled', out)

    def test_returned_wimboot_does_not_fall_through_to_normal(self):
        out = self.run_menu(mode='wimboot')
        self.assertIn('event=wimboot', out)
        self.assertNotIn('event=LoadImage', out)
        self.assertNotIn('event=StartImage', out)

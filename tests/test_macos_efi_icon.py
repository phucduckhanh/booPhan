"""Mount a hidden booPhan EFI (FAT16) partition briefly, apply its own icon, unmount again."""
from pathlib import Path
import plistlib
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


def run(*args, **kw):
    return subprocess.run(list(args), check=True, capture_output=True, text=True, **kw).stdout


@unittest.skipUnless(sys.platform == 'darwin', 'Requires macOS DiskArbitration and msdos')
class MacHiddenEfiIcon(unittest.TestCase):
    def test_hidden_efi_gets_distinct_icon_and_stays_unmounted(self):
        with tempfile.TemporaryDirectory(prefix='boophan-efi-icon-') as tmp:
            work = Path(tmp)
            code = '#define main BooPhanOriginalMain\n#include "' + str(ROOT / 'tools/macos-diagnostics/icons.m') + '"\n#undef main\n'
            code += r'''
int main(int argc,const char **argv) {
    @autoreleasepool {
        if (argc!=2) return 2;
        DASessionRef s=DASessionCreate(kCFAllocatorDefault);
        DASessionScheduleWithRunLoop(s,CFRunLoopGetCurrent(),kCFRunLoopDefaultMode);
        DADiskRef data=DADiskCreateFromBSDName(kCFAllocatorDefault,s,argv[1]);
        if (!data) return 3;
        int r=ApplyHiddenEfi(s,data);
        printf("result=%d\n",r);
        return r==1?0:4;
    }
}
'''
            (work / 'fixture.m').write_text(code)
            run('clang', '-fobjc-arc', '-Wno-deprecated-declarations', str(work / 'fixture.m'),
                '-framework', 'AppKit', '-framework', 'DiskArbitration', '-o', str(work / 'fixture'))

            image = work / 'usb.dmg'
            run('hdiutil', 'create', '-size', '96m', '-layout', 'NONE', str(image))
            dev = run('hdiutil', 'attach', '-nomount', str(image)).split()[0]
            try:
                run('diskutil', 'partitionDisk', dev, 'GPT',
                    'ExFAT', 'DATA', '48M', 'MS-DOS FAT16', 'BOOPHAN', 'R')
                info = plistlib.loads(subprocess.run(['diskutil', 'list', '-plist', dev],
                                                     check=True, capture_output=True).stdout)
                parts = info['AllDisksAndPartitions'][0]['Partitions']
                data = next(p for p in parts if p.get('VolumeName') == 'DATA')['DeviceIdentifier']
                efi = next(p for p in parts if p.get('VolumeName') == 'BOOPHAN')['DeviceIdentifier']
                # The installer writes a mixed-case FAT label; macOS reports it as booPhan.
                run('diskutil', 'rename', efi, 'booPhan')
                mount = plistlib.loads(subprocess.run(['diskutil', 'info', '-plist', efi],
                                                      check=True, capture_output=True).stdout)['MountPoint']
                run('cp', str(ROOT / 'ICON/BootVolumeRoot/.VolumeIcon.icns'), mount + '/.VolumeIcon.icns')
                run('cp', str(ROOT / 'ICON/BootVolumeRoot/booPhan.ico'), mount + '/booPhan.ico')
                run('diskutil', 'unmount', efi)

                out = run(str(work / 'fixture'), data)
                print(out)
                self.assertIn('unmounted_again=YES', out)
                state = plistlib.loads(subprocess.run(['diskutil', 'info', '-plist', efi],
                                                      check=True, capture_output=True).stdout)
                self.assertFalse(state.get('MountPoint'), 'EFI must stay hidden after the icon step')

                run('diskutil', 'mount', efi)
                mount = plistlib.loads(subprocess.run(['diskutil', 'info', '-plist', efi],
                                                      check=True, capture_output=True).stdout)['MountPoint']
                finder = subprocess.run(['xattr', '-px', 'com.apple.FinderInfo', mount],
                                        capture_output=True, text=True)
                print('FinderInfo:', finder.stdout, finder.stderr)
                raw = bytes.fromhex(''.join(finder.stdout.split()))
                self.assertEqual(len(raw), 32)
                self.assertTrue(raw[8] & 4, 'kHasCustomIcon must persist after remount')
                icns = Path(mount, '.VolumeIcon.icns').read_bytes()
                self.assertNotEqual(icns, (ROOT / 'ICON/VolumeRoot/.VolumeIcon.icns').read_bytes(),
                                    'EFI keeps its own icon, different from the data volume')
                run('diskutil', 'unmount', efi)
            finally:
                subprocess.run(['hdiutil', 'detach', dev, '-force'], capture_output=True)


if __name__ == '__main__':
    unittest.main()

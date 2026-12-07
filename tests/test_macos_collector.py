"""Exercise the real collector with simulated diskutil responses, never devices."""
import json
from pathlib import Path
import shlex
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


@unittest.skipUnless(sys.platform == "darwin", "Uses native macOS plist readers")
class CollectorEnumeration(unittest.TestCase):
    def collect(self, info=None, text=None, broken_list=False, broken_info=False, filtered_empty=False, all_empty=False, usb_visible=False):
        with tempfile.TemporaryDirectory(prefix="boophan-collector-test-") as tmp:
            folder = Path(tmp)
            config = {
                "info": info if info is not None else {
                    "DeviceIdentifier": "disk4", "Whole": True, "Internal": False,
                    "BusProtocol": "USB", "VirtualOrPhysical": "Physical",
                    "MediaName": "Memorette UFD", "SerialNumber": "PRIVATE_SENTINEL",
                },
                "text": text if text is not None else (
                    "   Device Identifier: disk4\n   Whole: Yes\n"
                    "   Protocol: USB\n   Device Location: External\n"
                    "   Disk / Partition UUID: PRIVATE_SENTINEL\n"
                ),
                "broken_list": broken_list, "broken_info": broken_info, "filtered_empty": filtered_empty, "all_empty": all_empty,
            }
            (folder / "config.json").write_text(json.dumps(config))
            diskutil = folder / "diskutil-mock"
            diskutil.write_text("#!" + sys.executable + "\n" + '''
import json, plistlib, sys
from pathlib import Path
c=json.loads((Path(__file__).parent/'config.json').read_text())
a=sys.argv[1:]
if a[0]=='list':
    if '-plist' in a:
        if 'external' in a and c['broken_list']:
            print('unparseable plist');sys.exit(1)
        p={'AllDisksAndPartitions':[] if (c['all_empty'] or ('external' in a and c['filtered_empty'])) else [{'DeviceIdentifier':'disk4','Partitions':[]}]}
        sys.stdout.buffer.write(plistlib.dumps(p))
    else: print('' if (c['all_empty'] or ('external' in a and c['filtered_empty'])) else '/dev/disk4 (external, physical):')
elif a[0]=='info':
    if '-plist' in a:
        if c['broken_info']: print('unparseable info');sys.exit(1)
        sys.stdout.buffer.write(plistlib.dumps(c['info']))
    else: print(c['text'])
else: sys.exit(2)
''')
            diskutil.chmod(0o755)
            sudo = folder / "sudo-mock"
            sudo.write_text('#!/bin/bash\n[ "$1" = -v ] && exit 0\nexec "$@"\n')
            sudo.chmod(0o755)
            audit = folder / "booPhan-audit"
            audit.write_text('#!/bin/bash\nprintf "audited=%s\\n" "$1"\n')
            audit.chmod(0o755)
            noop = folder / "empty-command"
            noop.write_text("#!/bin/bash\nexit 0\n")
            noop.chmod(0o755)
            usb = folder / "ioreg-mock"
            usb.write_text("#!/bin/bash\n" + ("echo 'Memorette <class IOUSBHostDevice>'\n" if usb_visible else "exit 0\n"))
            usb.chmod(0o755)
            script = (ROOT / "tools/macos-diagnostics/Thu-log-booPhan.command").read_text()
            for original, replacement in {
                "/usr/sbin/diskutil": diskutil,
                "/usr/bin/sudo": sudo,
                "/usr/sbin/system_profiler": noop,
                "/usr/sbin/ioreg": usb,
                "/bin/sleep": noop,
            }.items():
                script = script.replace(original, shlex.quote(str(replacement)))
            command = folder / "Thu-log-booPhan.command"
            command.write_text(script)
            result = subprocess.run(["/bin/bash", str(command)], input="\n\n",
                                    text=True, capture_output=True, timeout=20)
            self.assertEqual(result.returncode, 0, result.stderr)
            reports = list((folder / "Reports").glob("Mac-*/TONG-KET.txt"))
            self.assertEqual(len(reports), 1)
            report = reports[0].parent
            self.assertTrue(report.with_suffix(".zip").exists())
            return {p.name: p.read_text() for p in report.glob("*.txt")}

    def test_usb_read_and_private_info_not_copied(self):
        report = self.collect()
        self.assertIn("audited=/dev/disk4", report["disk4-audit.txt"])
        self.assertIn("accepted=disk4", report["device-enumeration.txt"])
        self.assertNotIn("PRIVATE_SENTINEL", "\n".join(report.values()))

    def test_invalid_list_plist_uses_independent_external_list(self):
        report = self.collect(broken_list=True)
        self.assertIn("list.plist.valid=NO", report["device-enumeration.txt"])
        self.assertIn("audited=/dev/disk4", report["disk4-audit.txt"])

    def test_invalid_info_plist_uses_validated_text_fields(self):
        report = self.collect(broken_info=True)
        self.assertIn("audited=/dev/disk4", report["disk4-audit.txt"])

    def test_missing_fields_use_text_without_capturing_reader_errors(self):
        report = self.collect(info={"DeviceIdentifier": "disk4"})
        self.assertIn("audited=/dev/disk4", report["disk4-audit.txt"])
        self.assertNotIn("Could not extract", report["device-enumeration.txt"])

    def test_full_inventory_recovers_usb_omitted_from_filtered_list(self):
        report=self.collect(filtered_empty=True)
        self.assertIn("audited=/dev/disk4",report["disk4-audit.txt"])
        self.assertIn("accepted=disk4",report["device-enumeration.txt"])

    def test_wrong_device_identity_is_never_audited(self):
        report=self.collect(info={"DeviceIdentifier":"disk0","Whole":True,"Internal":False,"BusProtocol":"USB"})
        self.assertNotIn("disk4-audit.txt",report)
        self.assertIn("DEVICE_IDENTITY_NOT_CONFIRMED",report["device-enumeration.txt"])

    def test_usb_visible_but_no_block_disk_is_reported_without_guessing_unplugged(self):
        report=self.collect(filtered_empty=True,all_empty=True,usb_visible=True)
        self.assertNotIn("disk4-audit.txt",report)
        self.assertIn("USB_VISIBLE_NO_VERIFIED_BLOCK_DISK",report["TONG-KET.txt"])
        self.assertIn("enumeration.round=2",report["device-enumeration.txt"])

    def test_internal_virtual_non_usb_or_unverified_never_audited(self):
        for override, reason in [
            ({"Internal": True}, "NOT_CONFIRMED_EXTERNAL"),
            ({"Whole": False}, "NOT_CONFIRMED_WHOLE_DISK"),
            ({"BusProtocol": "PCI-Express"}, "NOT_CONFIRMED_USB"),
            ({"VirtualOrPhysical": "Virtual"}, "VIRTUAL_DEVICE"),
        ]:
            info = {"Whole": True, "Internal": False, "BusProtocol": "USB"}
            info.update(override)
            with self.subTest(override=override):
                report = self.collect(info=info)
                self.assertNotIn("disk4-audit.txt", report)
                self.assertIn("reason="+reason, report["device-enumeration.txt"])
                self.assertNotIn("USB chua cam", report["TONG-KET.txt"].split("Khong ket luan")[0])
        report = self.collect(info={}, text="Unable to get disk info")
        self.assertNotIn("disk4-audit.txt", report)
        self.assertIn("DEVICE_IDENTITY_NOT_CONFIRMED", report["device-enumeration.txt"])


if __name__ == "__main__":
    unittest.main()

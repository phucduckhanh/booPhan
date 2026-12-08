"""Run the real icon writer on an isolated NTFS virtual disk; never open a disk device."""
import ctypes
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
from test_efi_partition_layout import function

ROOT = Path(__file__).resolve().parents[1]


def verify():
    source = (ROOT / "Ventoy2Disk/Ventoy2Disk/PhyDrive.c").read_text()
    mask = ctypes.windll.kernel32.GetLogicalDrives()
    letter = next(chr(i + 65) for i in range(25, 3, -1) if not mask & (1 << i))
    with tempfile.TemporaryDirectory(prefix="boophan-icons-", ignore_cleanup_errors=True) as tmp:
        work = Path(tmp)
        vhd = work / "icons.vhd"
        shutil.copytree(ROOT / "ICON/VolumeRoot", work / "tool/VolumeRoot")
        code = r'''
#include <windows.h>
#include <shlobj.h>
#include <stdio.h>
#include <string.h>
#include <stdarg.h>
typedef struct { int PhyDrive; } PHY_DRIVE_INFO;
#define LASTERR GetLastError()
static char TestLetter;
static void Log(const char *fmt, ...) { va_list args; va_start(args,fmt); vfprintf(stderr,fmt,args); fputc(10,stderr); va_end(args); }
static int GetLettersBelongPhyDrive(int disk, char *out, size_t size) {
    (void)disk; (void)size; out[0]=TestLetter; out[1]=0; return 0;
}
static int GetPhyDriveByLogicalDrive(int letter, UINT64 *offset) {
    (void)letter; *offset=2048ULL*512; return 10000;
}
'''
        code += function(source, "BooPhanFinderMetadata")
        code += function(source, "BooPhanCopyVolumeIcons")
        code += '''
int main(int argc, char **argv) {
    PHY_DRIVE_INFO disk={10000};
    if(argc!=2) return 2;
    TestLetter=argv[1][0];
    return BooPhanCopyVolumeIcons(&disk);
}
'''
        (work / "icons.c").write_text(code)
        vswhere = Path(os.environ["ProgramFiles(x86)"]) / "Microsoft Visual Studio/Installer/vswhere.exe"
        vs = subprocess.check_output([str(vswhere), "-latest", "-property", "installationPath"], text=True).strip()
        (work / "compile.cmd").write_text(
            '@echo off\ncall "' + vs + '\\Common7\\Tools\\VsDevCmd.bat" -host_arch=x64 -arch=x86 >nul\n'
            'if errorlevel 1 exit /b 1\ncl /nologo /W4 /TC icons.c /Fe:icons.exe /link shell32.lib\n'
            'if errorlevel 1 exit /b 1\n', encoding="utf-8")
        subprocess.run(["cmd", "/c", "compile.cmd"], cwd=work, check=True)
        attach = work / "attach.txt"
        attach.write_text('create vdisk file="' + str(vhd) + '" maximum=64 type=expandable\nselect vdisk file="' + str(vhd) + '"\nattach vdisk\ncreate partition primary\nformat fs=ntfs quick label=booPhanIconTest\nassign letter=' + letter + '\nexit\n')
        subprocess.run(["diskpart", "/s", str(attach)], check=True)
        disk = Path(letter + ":\\")
        metadata = Path("\\\\?\\" + letter + ":\\._.")
        try:
            # Reproduce the user's case: a valid Unicode NTFS label with an old
            # UTF-8 autorun override that Explorer can decode as an ANSI label.
            set_label=ctypes.windll.kernel32.SetVolumeLabelW
            set_label.argtypes=[ctypes.c_wchar_p,ctypes.c_wchar_p]
            assert set_label(str(disk), '\u30d5\u30a1\u30f3')
            (disk/'autorun.inf').write_bytes(b'[autorun]\nlabel='+ '\u30d5\u30a1\u30f3'.encode('utf-8')+b'\n')
            # Leftovers from older installers must be removed (only when hidden+system).
            for stale in ("booPhan.png", "._."):
                Path("\\\\?\\" + letter + ":\\" + stale).write_bytes(b"old")
                ctypes.windll.kernel32.SetFileAttributesW("\\\\?\\" + letter + ":\\" + stale, 6)
            subprocess.run([str(work / "icons.exe"), letter], cwd=work, check=True)
            assert (disk/'autorun.inf').read_bytes().isascii()
            assert b'label=' not in (disk/'autorun.inf').read_bytes().lower()
            label=ctypes.create_unicode_buffer(260)
            get_info=ctypes.windll.kernel32.GetVolumeInformationW
            get_info.argtypes=[ctypes.c_wchar_p,ctypes.c_wchar_p,ctypes.c_uint32,ctypes.c_void_p,ctypes.c_void_p,ctypes.c_void_p,ctypes.c_void_p,ctypes.c_uint32]
            assert get_info(str(disk),label,260,None,None,None,None,0)
            assert label.value=='\u30d5\u30a1\u30f3'
            for name in ("booPhan.ico", ".VolumeIcon.icns", "autorun.inf"):
                assert (disk / name).read_bytes() == (ROOT / "ICON/VolumeRoot" / name).read_bytes(), name
                attr = ctypes.windll.kernel32.GetFileAttributesW(str(disk / name))
                assert attr != 0xffffffff and attr & 6 == 6, (name, attr)
            assert not metadata.exists(), "NTFS keeps the Finder flag in AFP_AfpInfo, not ._."
            assert not (disk / "booPhan.png").exists()
            for name in (".fseventsd", ".fseventsd\\no_log", ".metadata_never_index"):
                attr = ctypes.windll.kernel32.GetFileAttributesW(str(disk / name))
                assert attr != 0xffffffff and attr & 6 == 6, (name, attr)
            afp_path = Path(letter + ":\\:AFP_AfpInfo")
            afp = bytearray(afp_path.read_bytes())
            assert len(afp) == 64 and afp[24] & 4 and afp[60:] == b"\0\0\0\0"
            afp[28] = 0x77
            with afp_path.open("r+b") as stream:
                stream.write(afp)
            subprocess.run([str(work / "icons.exe"), letter], cwd=work, check=True)
            assert afp_path.read_bytes()[28] == 0x77
            print("Native Windows icon copy, stale-file cleanup, hidden macOS markers, 64-byte NTFS AFP_AfpInfo and metadata preservation verified on a temporary VHD")
        finally:
            if metadata.exists():
                ctypes.windll.kernel32.SetFileAttributesW(str(metadata), 0x80)
                metadata.unlink()
            detach = work / "detach.txt"
            detach.write_text('select vdisk file="' + str(vhd) + '"\ndetach vdisk\nexit\n')
            result = subprocess.run(["diskpart", "/s", str(detach)], capture_output=True, text=True)
            # Windows can already detach the temporary VHD after its last handle
            # closes. Accept that final state, but fail all other detach errors.
            if result.returncode and "already detached" not in result.stdout.lower():
                raise RuntimeError("Temporary VHD cleanup failed: " + result.stdout + result.stderr)


if __name__ == "__main__":
    verify()

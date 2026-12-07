"""Verify Windows direct-EFI conversion against a packaged FAT image in memory.

Usage: python3 tests/verify_packaged_boot.py ventoy.disk.img.xz --output direct.img
No physical device is opened. Requires a C compiler; no Python packages needed.
"""

import argparse
import ctypes
import hashlib
import lzma
import os
from pathlib import Path
import shlex
import struct
import subprocess
import tempfile

from test_efi_partition_layout import function


ROOT = Path(__file__).resolve().parents[1]


def verify(path, output):
    if not path.is_file():
        raise ValueError("Input must be a regular image file")
    image_bytes = lzma.decompress(path.read_bytes())
    if len(image_bytes) != 32 * 1024 * 1024:
        raise ValueError("Expected the existing 32 MiB boot image")
    image = ctypes.create_string_buffer(image_bytes, len(image_bytes))
    source = (ROOT / "Ventoy2Disk/Ventoy2Disk/PhyDrive.c").read_text()
    fat = ROOT / "Ventoy2Disk/Ventoy2Disk/fat_io_lib"
    with tempfile.TemporaryDirectory() as tmp:
        build = Path(tmp)
        (build / "compat.h").write_text('''#include <string.h>
static inline int strcpy_s(char *d, size_t n, const char *s) {
    if (strlen(s) >= n) return 1;
    strcpy(d,s); return 0;
}
''')
        code = '''
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "fat_filelib.h"
typedef unsigned char BYTE;
typedef int BOOL;
#define SIZE_1MB (1024*1024)
void Log(const char *fmt, ...) { (void)fmt; }
static BYTE *g_part_img_buf[32];
'''
        code += "\n".join(function(source, name) for name in (
            "VentoyFatMemRead", "VentoyFatMemWrite", "VentoyProcSecureBoot"))
        code += '''
int read_boot_file(unsigned char *image, const char *path, unsigned char *out, int capacity) {
    void *file; int size = -1;
    g_part_img_buf[0] = image;
    fl_init();
    if (fl_attach_media(VentoyFatMemRead, VentoyFatMemWrite)) return -1;
    file = fl_fopen(path, "rb");
    if (file) {
        fl_fseek(file, 0, SEEK_END); size = (int)fl_ftell(file); fl_fseek(file, 0, SEEK_SET);
        if (size <= 0 || size > capacity || fl_fread(out, 1, size, file) != size) size = -1;
        fl_fclose(file);
    }
    fl_shutdown(); return size;
}
int use_direct_efi(unsigned char *image) {
    g_part_img_buf[0] = image;
    return VentoyProcSecureBoot(0);
}
'''
        (build / "test.c").write_text(code)
        library = build / "boot.so"
        subprocess.run(shlex.split(os.environ.get("CC", "cc")) + [
            "-shared", "-fPIC", "-std=gnu99", "-DFATFS_INC_FORMAT_SUPPORT=0",
            "-include", str(build / "compat.h"), "-I" + str(fat), str(build / "test.c")
        ] + [str(p) for p in fat.glob("*.c")] + ["-o", str(library)], check=True)
        lib = ctypes.CDLL(str(library))
        lib.read_boot_file.argtypes = [ctypes.c_void_p, ctypes.c_char_p, ctypes.c_void_p, ctypes.c_int]
        lib.use_direct_efi.argtypes = [ctypes.c_void_p]

        def read(name):
            buffer = ctypes.create_string_buffer(8 * 1024 * 1024)
            size = lib.read_boot_file(image, name.encode(), buffer, len(buffer))
            if size <= 0:
                raise ValueError("Missing or unreadable EFI: " + name)
            return buffer.raw[:size]

        # Verify the actual packed boot-volume identity, not reference files.
        for name in ("booPhan.ico", "booPhan.png", ".VolumeIcon.icns", "autorun.inf"):
            if read("/"+name) != (ROOT/"ICON/BootVolumeRoot"/name).read_bytes():
                raise ValueError("Boot-volume asset mismatch: "+name)
        # Secure Boot Support ON: shim trusts fbx64.efi through the MOK the user enrolls
        # from ENROLL_THIS_KEY_IN_MOKMANAGER.cer, and fbx64.efi pins GRUB by SHA-256.
        cert = read("/ENROLL_THIS_KEY_IN_MOKMANAGER.cer")
        if cert == (ROOT/"INSTALL/tool/ENROLL_THIS_KEY_IN_MOKMANAGER.cer").read_bytes():
            raise ValueError("Boot image still carries the upstream Ventoy certificate")
        for name in ("/EFI/BOOT/fbx64.efi", "/EFI/BOOT/grubx64_real.efi", "/booPhan/ventoy_x64.efi"):
            if cert not in read(name):
                raise ValueError("Not signed with the packaged booPhan key: " + name)
        if hashlib.sha256(read("/EFI/BOOT/grubx64_real.efi")).digest() not in read("/EFI/BOOT/fbx64.efi"):
            raise ValueError("fbx64.efi does not pin the signed GRUB")
        with tempfile.NamedTemporaryFile(suffix=".img") as raw:
            raw.write(image_bytes); raw.flush()
            root = subprocess.run(["mdir", "-a", "-b", "-i", raw.name, "::/"], check=True,
                                  stdout=subprocess.PIPE, text=True).stdout.split()
        if not root or root[0] != "::/ENROLL_THIS_KEY_IN_MOKMANAGER.cer":
            raise ValueError("MOK certificate is not the first root entry: " + " ".join(root[:3]))
        print("Secure Boot signatures and MOK certificate verified")
        # Apple Startup Manager shows this label instead of "EFI Boot".
        for name in (".disk_label", ".disk_label_2x", ".contentDetails"):
            if read("/EFI/BOOT/"+name) != (ROOT/"INSTALL/EFI/BOOT"/name).read_bytes():
                raise ValueError("Startup Manager label mismatch: "+name)
        if read("/._.") != (ROOT/"ICON/BootVolumeRoot/FinderInfo.appledouble").read_bytes():
            raise ValueError("Missing root Finder custom-icon metadata")
        import sys
        sys.path.insert(0,str(ROOT/"tools"))
        from fat_finder_metadata import prepare
        if prepare(image.raw) != image.raw:
            raise ValueError("Support files are not hidden or Finder metadata was not normalized")
        config = read("/grub/grub.cfg")
        if b"BP-GRUB 02 chainloader" not in config or b"themes/boophan/theme.txt" not in config:
            raise ValueError("Packaged image lacks the Normal test config/theme")
        if read("/grub/themes/boophan/booPhan-logo.png") != (ROOT/"INSTALL/grub/themes/boophan/booPhan-logo.png").read_bytes():
            raise ValueError("Packaged booPhan logo differs from its source")
        read("/grub/themes/boophan/theme.txt")
        normal_efi = read("/booPhan/ventoy_x64.efi")
        if "BP-ENTRY A00 image entry".encode("utf-16-le") not in normal_efi:
            raise ValueError("Packaged Normal EFI lacks the new entry marker")
        version = (ROOT/'VERSION').read_text().strip()
        build_identity=read('/booPhan-Build.txt').decode('ascii')
        if 'booPhan '+version not in build_identity or 'Edition: '+(ROOT/'BUILD_EDITION').read_text().strip() not in build_identity:
            raise ValueError('USB build marker differs from the release identity')
        import re
        if not re.search(r'^Source: [0-9a-f]{40}$',build_identity,re.M):
            raise ValueError('USB build marker lacks full source identity')
        if ('boophan_version='+version).encode('utf-16-le') not in normal_efi:
            raise ValueError('Packaged EFI log identity differs from VERSION')
        if ('set VENTOY_VERSION="'+version+'"').encode() not in config:
            raise ValueError('Packaged GRUB identity differs from VERSION')
        if b'boophan_read_speed' not in read('/grub/debug.cfg'):
            raise ValueError('Packaged F5 read-speed test missing')
        for arch in ('x86_64-efi','i386-efi','i386-pc'):
            read('/grub/'+arch+'/testspeed.mod')
        if b'NOT exist' in config[config.index(b'function ventoy_ext_menu'):config.index(b'function ventoy_checksum')]:
            raise ValueError('F6 still exposes a missing-custom-menu error')
        read('/grub/boophan-menu.cfg')
        if 'BP-SHIM A00 image entry'.encode('utf-16-le') not in read('/EFI/BOOT/fbx64.efi'):
            raise ValueError('Secure Boot helper lacks the legacy-safe entry')
        print('EFI/GRUB version identity and F5 read-speed modules verified')
        print("Packaged Normal config, boot theme/logo and fresh EFI markers verified")
        for bits in (32, 64):
            helper = read("/booPhan/vtoyjump%d.exe" % bits)
            if b"/booPhan/imdisk/" not in helper or b"/booPhan/7z/" not in helper:
                raise ValueError("Packaged WinPE helper still uses old EFI paths")
            print("WinPE helper", bits, "new EFI paths verified", hashlib.sha256(helper).hexdigest())
        expected = {arch: read("/EFI/BOOT/grub%s_real.efi" % arch) for arch in ("x64", "ia32")}
        read("/EFI/BOOT/BOOTX64.EFI")
        if lib.use_direct_efi(image) != 0:
            raise ValueError("Direct EFI conversion failed")
        for arch, target in (("x64", "BOOTX64.EFI"), ("ia32", "BOOTIA32.EFI")):
            actual = read("/EFI/BOOT/" + target)
            if actual != expected[arch]:
                raise ValueError("EFI differs from GRUB source: " + target)
            print(target, len(actual), hashlib.sha256(actual).hexdigest())
        data = image.raw
        reserved = struct.unpack_from("<H", data, 14)[0]
        fat_sectors = struct.unpack_from("<H", data, 22)[0]
        first = data[reserved * 512:(reserved + fat_sectors) * 512]
        for copy in range(1, data[16]):
            begin = (reserved + copy * fat_sectors) * 512
            if data[begin:begin + len(first)] != first:
                raise ValueError("FAT16 mirror differs after direct EFI conversion")
        print("FAT16 mirrors match")
        if output:
            if output.exists() and not output.is_file():
                raise ValueError("Output must be a regular file")
            output.write_bytes(image.raw)
        print("Packaged EFI conversion verified in memory")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("image", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    verify(args.image, args.output)

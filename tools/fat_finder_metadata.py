"""Preserve the macOS root AppleDouble name on a regular FAT16 boot image.

Linux vfat removes a trailing dot when copying '._.'. Keep its valid SFN,
clusters and timestamps, and fix only the existing one-entry VFAT name.
Never accepts a device node. Can also normalize the boot image inside a ZIP.
"""
import argparse
import lzma
from pathlib import Path
import struct
import zipfile


def normalize(data):
    image = bytearray(data)
    if len(image) != 32 * 1024 * 1024 or image[510:512] != b"\x55\xaa":
        raise ValueError("Expected a regular 32 MiB FAT16 boot image")
    bps = struct.unpack_from("<H", image, 11)[0]
    reserved = struct.unpack_from("<H", image, 14)[0]
    fats = image[16]
    entries = struct.unpack_from("<H", image, 17)[0]
    fat_size = struct.unpack_from("<H", image, 22)[0]
    if bps != 512 or fats != 2 or not entries or not fat_size:
        raise ValueError("Unexpected FAT geometry")
    root = (reserved + fats * fat_size) * bps
    first_data = root + ((entries * 32 + bps - 1) // bps) * bps
    found = []
    for i in range(1, entries):
        pos = root + i * 32
        row = image[pos:pos + 32]
        if row[0] == 0:
            break
        if row[0] == 0xe5 or row[11] & 0x18 or row[11] == 0x0f:
            continue
        prev = image[pos - 32:pos]
        if prev[0] != 0x41 or prev[11] != 0x0f:
            continue
        name = bytes(prev[1:11] + prev[14:26] + prev[28:32]).decode("utf-16-le").split("\0")[0]
        if name not in ("._", "._."):
            continue
        if struct.unpack_from("<I", row, 28)[0] != 82:
            raise ValueError("Unexpected AppleDouble size")
        cluster = struct.unpack_from("<H", row, 26)[0]
        start = first_data + (cluster - 2) * image[13] * bps
        if cluster < 2 or image[start:start + 8] != b"\0\5\x16\7\0\2\0\0" or image[start + 58] & 4 == 0:
            raise ValueError("Unexpected AppleDouble contents")
        checksum = 0
        for value in row[:11]:
            checksum = (((checksum & 1) << 7) + (checksum >> 1) + value) & 255
        if prev[13] != checksum:
            raise ValueError("Invalid VFAT checksum")
        text = "._.\0".encode("utf-16-le").ljust(26, b"\xff")
        prev[1:11], prev[14:26], prev[28:32] = text[:10], text[10:22], text[22:26]
        image[pos - 32:pos] = prev
        found.append(pos)
    if len(found) != 1:
        raise ValueError("Expected exactly one root Finder metadata entry")
    return bytes(image)


def prepare(data):
    """Set only support-file attributes after normalizing root Finder metadata."""
    image = bytearray(normalize(data))
    bps = struct.unpack_from("<H", image, 11)[0]
    root = (struct.unpack_from("<H", image, 14)[0] + image[16] * struct.unpack_from("<H", image, 22)[0]) * bps
    entries = struct.unpack_from("<H", image, 17)[0]
    targets = {"autorun.inf", "boophan.ico", "boophan.png", ".volumeicon.icns", "._.", "boophan-build.txt"}
    long_parts = []
    for i in range(entries):
        pos = root+i*32; row = image[pos:pos+32]
        if row[0] == 0: break
        if row[0] == 0xe5: long_parts = []; continue
        if row[11] == 15:
            if row[0] & 64: long_parts = []
            long_parts.insert(0, bytes(row[1:11]+row[14:26]+row[28:32]))
            continue
        short = bytes(row[:8]).decode("ascii", errors="replace").rstrip()
        ext = bytes(row[8:11]).decode("ascii", errors="replace").rstrip()
        name = b"".join(long_parts).decode("utf-16-le").split("\0")[0] if long_parts else short+("."+ext if ext else "")
        long_parts = []
        if name.lower() in targets: image[pos+11] |= 6
    return bytes(image)


def bundle(path):
    temporary = path.with_suffix(".normalized.zip")
    count = 0
    with zipfile.ZipFile(path) as source, zipfile.ZipFile(temporary, "w", zipfile.ZIP_DEFLATED) as target:
        for entry in source.infolist():
            data = source.read(entry.filename)
            if entry.filename.endswith("/ventoy/ventoy.disk.img.xz"):
                data = lzma.compress(normalize(lzma.decompress(data)), check=lzma.CHECK_CRC32)
                count += 1
            target.writestr(entry, data)
    if count != 1:
        temporary.unlink()
        raise ValueError("Expected exactly one packaged EFI image")
    temporary.replace(path)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", type=Path)
    parser.add_argument("--bundle", action="store_true")
    parser.add_argument("--prepare", action="store_true")
    args = parser.parse_args()
    if not args.path.is_file():
        raise ValueError("Only regular files are accepted")
    if args.bundle:
        bundle(args.path)
    else:
        args.path.write_bytes((prepare if args.prepare else normalize)(args.path.read_bytes()))

"""Sign the EFI files inside a built booPhan payload with the booPhan Secure Boot key.

The CentOS 7 build container has no sbsign, so the payload is built unsigned and
signed here on the CI host (needs mtools, sbsigntool, xz, openssl).

Chain with Secure Boot Support ON:
  BOOTX64.EFI (Microsoft-signed shim) -> fbx64.efi (VtoyShim, must be trusted by a
  MOK the user enrolls once) -> grubx64_real.efi (checked by the SHA-256 that is
  embedded in fbx64.efi) -> booPhan EFI helpers.

Every file the upstream Ventoy pack signs is signed here, in the same order:
grubx64_real.efi is signed first, its new SHA-256 replaces the old one embedded in
fbx64.efi, then fbx64.efi is signed. The matching certificate is written to the
boot partition as ENROLL_THIS_KEY_IN_MOKMANAGER.cer.

Usage: sign_boot_payload.py PAYLOAD.zip KEY.pem CERT.pem
The key never leaves the temporary directory and is never printed.
"""
import hashlib
import lzma
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import zipfile

sys.path.insert(0, str(Path(__file__).resolve().parent))
from fat_finder_metadata import prepare  # noqa: E402

IMAGE_SUFFIX = "/ventoy/ventoy.disk.img.xz"
SIGNED = [
    "EFI/BOOT/fbia32.efi", "EFI/BOOT/fbaa64.efi",
    "EFI/BOOT/grubx64_real.efi", "EFI/BOOT/grubia32_real.efi",
    "booPhan/iso9660_x64.efi", "booPhan/iso9660_ia32.efi", "booPhan/iso9660_aa64.efi",
    "booPhan/udf_x64.efi", "booPhan/udf_ia32.efi", "booPhan/udf_aa64.efi",
    "booPhan/ventoy_x64.efi", "booPhan/ventoy_ia32.efi", "booPhan/ventoy_aa64.efi",
    "booPhan/vtoyutil_x64.efi", "booPhan/vtoyutil_ia32.efi", "booPhan/vtoyutil_aa64.efi",
    "booPhan/wimboot.i386.efi.xz", "booPhan/wimboot.x86_64.xz",
]
SHIM = "EFI/BOOT/fbx64.efi"
GRUB = "EFI/BOOT/grubx64_real.efi"
REQUIRED = [SHIM, GRUB, "EFI/BOOT/grubia32_real.efi", "booPhan/ventoy_x64.efi", "booPhan/ventoy_ia32.efi"]
CERT_ON_ESP = "ENROLL_THIS_KEY_IN_MOKMANAGER.cer"


def run(*cmd, **kw):
    return subprocess.run(cmd, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, **kw)


def exists(image, name):
    return subprocess.run(["mdir", "-b", "-i", image, "::/" + name],
                          stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).returncode == 0


def get(image, name, dest):
    run("mcopy", "-n", "-i", image, "::/" + name, str(dest))


def put(image, src, name):
    run("mcopy", "-o", "-i", image, str(src), "::/" + name)


def sign(path, key, cert):
    out = path.with_name(path.name + ".signed")
    run("sbsign", "--key", key, "--cert", cert, "--output", str(out), str(path))
    run("sbverify", "--cert", cert, str(out))
    out.replace(path)


def sign_file(image, name, work, key, cert):
    local = work / Path(name).name
    get(image, name, local)
    if name.endswith(".xz"):
        raw = local.with_suffix(".raw")
        raw.write_bytes(lzma.decompress(local.read_bytes()))
        sign(raw, key, cert)
        local.write_bytes(lzma.compress(raw.read_bytes(), check=lzma.CHECK_CRC32))
    else:
        sign(local, key, cert)
    put(image, local, name)
    return local


def sign_image(image, key, cert, work):
    for name in REQUIRED:
        if not exists(image, name):
            raise SystemExit("Missing in boot image: " + name)
    old_grub = work / "grub_unsigned.efi"
    get(image, GRUB, old_grub)
    shim = work / "fbx64.efi"
    get(image, SHIM, shim)
    data = shim.read_bytes()
    old_hash = hashlib.sha256(old_grub.read_bytes()).digest()
    if data.count(old_hash) != 1:
        raise SystemExit("fbx64.efi does not embed exactly one GRUB hash; was the payload already signed?")

    for name in SIGNED:
        if exists(image, name):  # like the upstream pack, absent architectures are skipped
            sign_file(image, name, work, key, cert)

    signed_grub = work / "grubx64_real.efi"
    shim.write_bytes(data.replace(old_hash, hashlib.sha256(signed_grub.read_bytes()).digest()))
    sign(shim, key, cert)
    put(image, shim, SHIM)

    der = work / CERT_ON_ESP
    run("openssl", "x509", "-in", cert, "-outform", "DER", "-out", str(der))
    put(image, der, CERT_ON_ESP)


def main(payload, key, cert):
    payload = Path(payload)
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)
        os.chmod(tmp, 0o700)
        temporary = payload.with_suffix(".signed.zip")
        count = 0
        with zipfile.ZipFile(payload) as source, zipfile.ZipFile(temporary, "w", zipfile.ZIP_DEFLATED) as target:
            for entry in source.infolist():
                data = source.read(entry.filename)
                if entry.filename.endswith(IMAGE_SUFFIX):
                    image = work / "esp.img"
                    image.write_bytes(lzma.decompress(data))
                    sign_image(str(image), key, cert, work)
                    data = lzma.compress(prepare(image.read_bytes()), check=lzma.CHECK_CRC32)
                    count += 1
                target.writestr(entry, data)
        if count != 1:
            temporary.unlink()
            raise SystemExit("Expected exactly one boot image in " + str(payload))
        temporary.replace(payload)
    print("Signed booPhan boot image in", payload.name)


if __name__ == "__main__":
    if len(sys.argv) != 4:
        raise SystemExit(__doc__)
    main(*sys.argv[1:])

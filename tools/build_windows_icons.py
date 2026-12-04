"""Build Windows ICO frames from the existing approved bitmap; retain PNG/ICNS."""
from pathlib import Path
import io
import struct
from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parents[1]
SIZES = (16, 24, 32, 48, 64, 128, 256)


def build():
    source = Image.open(ROOT / "ICON/VolumeRoot/booPhan.png").convert("RGBA")
    source = source.crop(source.getchannel("A").getbbox())
    frames = []
    for size in SIZES:
        canvas = Image.new("RGBA", (size, size))
        content = ImageOps.contain(source, (size, size), Image.Resampling.LANCZOS)
        canvas.alpha_composite(content, ((size-content.width)//2, (size-content.height)//2))
        stream = io.BytesIO(); canvas.save(stream, format="PNG")
        frames.append(stream.getvalue())
    offset = 6 + len(frames)*16
    header = bytearray(struct.pack("<HHH", 0, 1, len(frames)))
    for size, frame in zip(SIZES, frames):
        header += struct.pack("<BBBBHHII", size % 256, size % 256, 0, 0, 1, 32, len(frame), offset)
        offset += len(frame)
    data = bytes(header) + b"".join(frames)
    for name in ("ICON/VolumeRoot/booPhan.ico", "Ventoy2Disk/Ventoy2Disk/Res/booPhan.ico"):
        (ROOT / name).write_bytes(data)
    print("Built ICO frames:", SIZES, "; source PNG and Apple ICNS unchanged")


if __name__ == "__main__":
    build()

#!/usr/bin/env python3
"""Generate the booPhan GRUB theme bitmaps."""
import math
import sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter

SRC_LOGO = sys.argv[1]
OUT = sys.argv[2]

GOLD = (201, 161, 90)
W, H = 1024, 768


def save(im, name):
    im.save(f"{OUT}/{name}", optimize=True)


# ---------- background: quiet dark green-charcoal radial gradient ----------
def background():
    inner = (24, 36, 32)
    outer = (9, 13, 12)
    im = Image.new("RGB", (W, H))
    px = im.load()
    cx, cy = W * 0.5, H * 0.42
    maxd = math.hypot(W * 0.62, H * 0.75)
    for y in range(H):
        for x in range(W):
            t = min(1.0, math.hypot(x - cx, (y - cy) * 1.15) / maxd)
            t = t * t * (3 - 2 * t)
            # ordered dither to avoid banding
            d = ((x * 7 + y * 13) % 4 - 1.5) / 3.0
            px[x, y] = tuple(int(inner[i] + (outer[i] - inner[i]) * t + d) for i in range(3))
    save(im, "background.png")


# ---------- wordmark ----------
def wordmark():
    f = ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-SemiBold.otf", 34)
    s = 4  # supersample
    fb = ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-SemiBold.otf", 34 * s)
    a, b = "boo", "Phan"
    tmp = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    wa = tmp.textlength(a, font=fb)
    wb = tmp.textlength(b, font=fb)
    tw = int(wa + wb)
    cw, ch = 260 * s, 64 * s
    im = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    x0 = (cw - tw) // 2
    d.text((x0, 2 * s), a, font=fb, fill=(236, 238, 234, 255))
    d.text((x0 + wa, 2 * s), b, font=fb, fill=GOLD + (255,))
    # hairline under the word
    ly = 54 * s
    lw = 44 * s
    d.rounded_rectangle([(cw - lw) // 2, ly, (cw + lw) // 2, ly + 2 * s], radius=s, fill=GOLD + (200,))
    im = im.resize((cw // s, ch // s), Image.LANCZOS)
    save(im, "wordmark.png")


# ---------- logo (bottom right) ----------
def logo(size=72):
    src = Image.open(SRC_LOGO).convert("RGBA")
    a = src.getchannel("A").point(lambda v: 255 if v > 200 else 0)
    bbox = a.getbbox()
    # the ring is a circle: use a square around its centre
    cx = (bbox[0] + bbox[2]) / 2
    cy = (bbox[1] + bbox[3]) / 2
    r = max(bbox[2] - bbox[0], bbox[3] - bbox[1]) / 2
    sq = src.crop((int(cx - r), int(cy - r), int(cx + r), int(cy + r)))
    # cut stray edge pixels with a circular mask slightly larger than the ring
    n = sq.size[0]
    mask = Image.new("L", (n, n), 0)
    ImageDraw.Draw(mask).ellipse([n * 0.005, n * 0.005, n * 0.995, n * 0.995], fill=255)
    alpha = Image.composite(sq.getchannel("A"), Image.new("L", (n, n), 0), mask)
    sq.putalpha(alpha)
    out = sq.resize((size, size), Image.LANCZOS)
    save(out, "logo.png")


# ---------- selection bar (9-slice: w / c / e) ----------
def selection(h=32, pad=14, r=7):
    s = 4
    full_w = 200
    im = Image.new("RGBA", (full_w * s, h * s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, full_w * s - 1, h * s - 1], radius=r * s,
                        fill=GOLD + (40,), outline=GOLD + (140,), width=s)
    # accent bar on the left edge
    d.rounded_rectangle([3 * s, 8 * s, 6 * s - 1, (h - 8) * s - 1], radius=2 * s, fill=GOLD + (255,))
    im = im.resize((full_w, h), Image.LANCZOS)
    save(im.crop((0, 0, pad, h)), "select_w.png")
    save(im.crop((pad, 0, pad + 8, h)), "select_c.png")
    save(im.crop((full_w - pad, 0, full_w, h)), "select_e.png")


# ---------- scrollbar ----------
def scrollbar():
    save(Image.new("RGBA", (4, 4), GOLD + (150,)), "slider_c.png")
    for name, top in (("slider_n.png", True), ("slider_s.png", False)):
        im = Image.new("RGBA", (16, 8), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        d.rounded_rectangle([0, -8 if not top else 0, 15, 15 if top else 7], radius=8, fill=GOLD + (150,))
        save(im.resize((4, 2), Image.LANCZOS), name)


# ---------- terminal box (console, help, etc.) ----------
def terminal_box(b=10, r=8):
    s = 4
    n = 3 * b
    im = Image.new("RGBA", (n * s, n * s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, n * s - 1, n * s - 1], radius=r * s,
                        fill=(12, 18, 16, 235), outline=GOLD + (110,), width=s)
    im = im.resize((n, n), Image.LANCZOS)
    parts = {
        "nw": (0, 0), "n": (1, 0), "ne": (2, 0),
        "w": (0, 1), "c": (1, 1), "e": (2, 1),
        "sw": (0, 2), "s": (1, 2), "se": (2, 2),
    }
    for k, (i, j) in parts.items():
        save(im.crop((i * b, j * b, (i + 1) * b, (j + 1) * b)), f"terminal_box_{k}.png")


background()
wordmark()
logo()
selection()
scrollbar()
terminal_box()

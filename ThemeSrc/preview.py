#!/usr/bin/env python3
"""Approximate render of the booPhan GRUB theme (1-bit text like GRUB pf2)."""
import sys
from PIL import Image, ImageDraw, ImageFont

T = sys.argv[1]
OUT = sys.argv[2]
W, H = 1024, 768
D = "/usr/share/fonts/truetype/dejavu/"
f13 = ImageFont.truetype(D + "DejaVuSans.ttf", 13)
f15 = ImageFont.truetype(D + "DejaVuSans.ttf", 15)
b15 = ImageFont.truetype(D + "DejaVuSans-Bold.ttf", 15)


def hexc(s):
    s = s.lstrip("#")
    return tuple(int(s[i:i + 2], 16) for i in (0, 2, 4))


img = Image.open(f"{T}/background.png").convert("RGBA").resize((W, H))
dr = ImageDraw.Draw(img)
dr.fontmode = "1"


def paste(name, x, y):
    im = Image.open(f"{T}/{name}").convert("RGBA")
    img.alpha_composite(im, (int(x), int(y)))
    return im


def text(x, y_top, s, font, color, box_h=None):
    asc, desc = font.getmetrics()
    if box_h:
        y_top = y_top + (box_h - (asc + desc)) // 2
    dr.text((x, y_top), s, font=font, fill=hexc(color))


# wordmark
paste("wordmark.png", W / 2 - 130, int(H * 0.06))

# menu
items = [
    "Windows11_24H2_Vietnamese_x64.iso",
    "ubuntu-24.04.1-desktop-amd64.iso",
    "Win10_22H2_English_x64v1.iso",
    "Hiren's.BootCD.PE.x64.v1.0.5.iso",
    "debian-12.8.0-amd64-netinst.iso",
    "Fedora-Workstation-Live-x86_64-41-1.4.iso",
    "WinPE_Sergei_Strelec_x64.iso",
    "memtest86-usb.img",
]
mx, mw, my = int(W * 0.17), int(W * 0.66), int(H * 0.20)
ih, sp = 32, 4
sw = Image.open(f"{T}/select_w.png").convert("RGBA")
sc = Image.open(f"{T}/select_c.png").convert("RGBA")
se = Image.open(f"{T}/select_e.png").convert("RGBA")
pad = sw.size[0]
cw = mw - 4 - 6  # leave room for scrollbar
for i, name in enumerate(items):
    y = my + i * (ih + sp)
    if i == 0:
        img.alpha_composite(sw, (mx, y))
        img.alpha_composite(sc.resize((cw - 2 * pad, ih)), (mx + pad, y))
        img.alpha_composite(se, (mx + cw - pad, y))
        text(mx + pad, y, name, b15, "#ffffff", ih)
    else:
        text(mx + pad, y, name, f15, "#c9cfca", ih)

# timeout text (progress bar, centred)
t = "Boot in 5 seconds"
tw = dr.textlength(t, font=f13)
text(mx + (mw - tw) / 2, int(H * 0.82), t, f13, "#8f9a93")

# bottom-left
text(int(W * 0.04), H - 58, "L:Ngôn ngữ  F1:Trợ giúp  F2:Duyệt  F3:ListView  F4:Khởi động cục bộ  F5:Công cụ  F6:ExMenu", f13, "#8f9a93")
text(int(W * 0.04), H - 32, "booPhan 1.0.0 UEFI   t.me/phucduckhanh", f13, "#6f7a74")

# logo
paste("logo.png", W - 90, H - 90)

img.convert("RGB").save(OUT)

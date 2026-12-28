#!/usr/bin/env python3
"""Checks the store pictures: exact pixels, color mode, transparency, title-free screenshots are for the eye. Writes a sheet with every picture 200 px wide.
   tools/speed-store/check.py [sheet.png]"""
import os, sys
from PIL import Image
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../deliverables/store")
WANT = {"hero-cover": (3000, 900, "RGB"), "cover-landscape": (2560, 1440, "RGB"), "cover-square": (1440, 1440, "RGB"), "cover-portrait": (1008, 1440, "RGB"), "mini-landscape": (1080, 360, "RGB"),
        "logo": (9000, 1440, "RGBA"), "icon": (512, 512, "RGB"), "icon-spatial-background": (512, 512, "RGB"), "icon-spatial-foreground": (512, 512, "RGBA"), "trailer-cover": (2560, 1440, "RGB"),
        **{f"screenshot-{i}": (2560, 1440, "RGB") for i in range(1, 7)}}
bad, small = 0, []
for name, (w, h, mode) in WANT.items():
    p = os.path.join(D, name + ".png")
    if not os.path.exists(p): print("MISSING", name); bad += 1; continue
    a = Image.open(p); a.load(); note = ""
    ok = a.format == "PNG" and a.mode == mode and ((a.width <= w and a.height <= h) if name == "logo" else a.size == (w, h))
    if mode == "RGBA":
        box = a.getchannel("A").getbbox(); lo, hi = a.getchannel("A").getextrema(); note = f"alpha {lo}-{hi} box {box}"; ok = ok and lo == 0
        if name == "icon-spatial-foreground": ok = ok and box[0] >= 60 and box[1] >= 60 and box[2] <= 452 and box[3] <= 452
    if "icc_profile" in a.info: note += " has a color profile"
    bad += not ok; print("ok " if ok else "BAD", name, a.size, a.mode, f"{os.path.getsize(p) / 1e6:.1f} MB", note)
    t = a.convert("RGBA"); t.thumbnail((200, 200), Image.LANCZOS); small.append(t)
if len(sys.argv) > 1 and small:
    s = Image.new("RGB", (6 * 212 + 12, (len(small) + 5) // 6 * 212 + 12), (40, 42, 48))
    for i, t in enumerate(small): s.paste(t, (12 + i % 6 * 212, 12 + i // 6 * 212), t)
    s.save(sys.argv[1])
print("all right" if not bad else f"{bad} wrong"); sys.exit(bool(bad))

"""0.2.0 assets AUDIT B7: an original revive icon in the CUT & PASTE zine language, replacing the Population: One-style
"two packs and a bolt" glyph. A pink heart sticker with a torn paper edge, a safety pin through it, three gold spark ticks.
No text. Drawn at 4x and reduced to the old size (256 x 171 RGBA, transparent outside the sticker).
    python3 revive_icon.py OUT.png [--preview PREVIEW.png]
"""
import math
import random
import sys
from PIL import Image, ImageDraw

W, H, SS = 256, 171, 4
PINK, TONER, GOLD, PAPER, STEEL, STEEL_DARK = (255, 46, 147), (21, 19, 19), (255, 204, 46), (238, 230, 214), (226, 228, 232), (120, 124, 132)


def heart(cx, cy, s, n=220):
    pts = []
    for i in range(n):
        t = 2 * math.pi * i / n
        x = 16 * math.sin(t) ** 3
        y = 13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)
        pts.append((cx + x * s, cy - y * s))
    return pts


def torn(pts, cx, cy, grow, rng):
    out = []
    for i, (x, y) in enumerate(pts):
        dx, dy = x - cx, y - cy
        d = math.hypot(dx, dy) or 1.0
        g = grow + (rng.random() - .5) * grow * .9 + (grow * .35 if i % 9 == 0 else 0)
        out.append((x + dx / d * g, y + dy / d * g))
    return out


def draw(out_path, preview=None):
    rng = random.Random(7)
    img = Image.new('RGBA', (W * SS, H * SS), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    cx, cy, s = W * SS * .48, H * SS * .56, 3.9 * SS
    rot = math.radians(-6)

    def R(p):
        x, y = p[0] - cx, p[1] - cy
        return (cx + x * math.cos(rot) - y * math.sin(rot), cy + x * math.sin(rot) + y * math.cos(rot))

    base = heart(cx, cy, s)
    shadow = [(x + 3 * SS, y + 4 * SS) for x, y in torn(base, cx, cy, 6.5 * SS, random.Random(7))]
    d.polygon([R(p) for p in shadow], fill=(0, 0, 0, 150))
    d.polygon([R(p) for p in torn(base, cx, cy, 6.5 * SS, rng)], fill=PAPER + (255,))
    d.polygon([R(p) for p in base], fill=PINK + (255,))
    # halftone shading dots on the lower right lobe (printed look), kept inside the heart by a mask
    dots = Image.new('RGBA', img.size, (0, 0, 0, 0)); dd = ImageDraw.Draw(dots)
    for gy in range(int(cy - 10 * s), int(cy + 18 * s), 7 * SS):
        for gx in range(int(cx), int(cx + 18 * s), 7 * SS):
            r = max(0.0, (gx - cx) / (16 * s) + (gy - cy) / (18 * s) - .35) * 2.6 * SS
            if r > .6 * SS:
                q = R((gx, gy))
                dd.ellipse([q[0] - r, q[1] - r, q[0] + r, q[1] + r], fill=(196, 22, 112, 255))
    mask = Image.new('L', img.size, 0); ImageDraw.Draw(mask).polygon([R(p) for p in base], fill=255)
    img.paste(dots, (0, 0), Image.composite(dots.getchannel('A'), Image.new('L', img.size, 0), mask))
    d = ImageDraw.Draw(img)
    d.polygon([R(p) for p in base], outline=TONER + (255,), width=3 * SS)
    # stitched X marks (toner) on the upper left lobe, like a mended patch
    for (ox, oy) in ((-9.5, -4.0), (-5.5, -6.5)):
        a, b = R((cx + ox * s, cy + oy * s)), 2.2 * s
        d.line([a[0] - b, a[1] - b, a[0] + b, a[1] + b], fill=TONER + (255,), width=int(2.6 * SS))
        d.line([a[0] - b, a[1] + b, a[0] + b, a[1] - b], fill=TONER + (255,), width=int(2.6 * SS))
    # safety pin, closed, diagonal through the heart (pierces at two points)
    p0, p1 = R((cx - 15.5 * s, cy + 6.5 * s)), R((cx + 13.5 * s, cy - 9.0 * s))
    ang = math.atan2(p1[1] - p0[1], p1[0] - p0[0]); nx, ny = -math.sin(ang), math.cos(ang); gap = 2.6 * s
    a0, a1 = (p0[0] + nx * gap, p0[1] + ny * gap), (p1[0] + nx * gap, p1[1] + ny * gap)
    for (q0, q1, col, w) in ((p0, p1, TONER, 5.0), (a0, a1, TONER, 5.0), (p0, p1, STEEL, 2.8), (a0, a1, STEEL, 2.8)):
        d.line([q0, q1], fill=col + (255,), width=int(w * SS))
    # coil at the p0 end
    cr = gap * .75; cc = (p0[0] + nx * gap * .5 - math.cos(ang) * cr * .6, p0[1] + ny * gap * .5 - math.sin(ang) * cr * .6)
    d.ellipse([cc[0] - cr, cc[1] - cr, cc[0] + cr, cc[1] + cr], outline=TONER + (255,), width=int(5.0 * SS))
    d.ellipse([cc[0] - cr, cc[1] - cr, cc[0] + cr, cc[1] + cr], outline=STEEL + (255,), width=int(2.8 * SS))
    # clasp head at the p1 end
    hw, hl = gap * 1.25, 4.2 * s
    head = [(p1[0] - nx * gap * .35, p1[1] - ny * gap * .35), (a1[0] + nx * gap * .35, a1[1] + ny * gap * .35)]
    tip = [(q[0] + math.cos(ang) * hl, q[1] + math.sin(ang) * hl) for q in head]
    d.polygon([head[0], head[1], tip[1], tip[0]], fill=STEEL + (255,), outline=STEEL_DARK + (255,))
    # gold spark ticks (jump start), upper right, clear of the pin head
    sx, sy = cx + 14.5 * s, cy - 3.0 * s
    for k, (dx, dy) in enumerate(((1.0, -.15), (.75, .55), (.85, -.7))):
        q0 = R((sx + dx * 3.2 * s, sy + dy * 3.2 * s)); q1 = R((sx + dx * 6.6 * s, sy + dy * 6.6 * s))
        d.line([q0, q1], fill=TONER + (255,), width=int(5.6 * SS))
        d.line([q0, q1], fill=GOLD + (255,), width=int(3.4 * SS))
    out = img.resize((W, H), Image.LANCZOS)
    out.save(out_path)
    if preview:
        bg = Image.new('RGBA', (W, H), (14, 11, 20, 255)); bg.alpha_composite(out)
        big = bg.resize((W * 3, H * 3), Image.NEAREST)
        small = bg.resize((48, 32), Image.LANCZOS).resize((48 * 6, 32 * 6), Image.NEAREST)
        sheet = Image.new('RGBA', (W * 3 + 20 + small.width, H * 3), (14, 11, 20, 255))
        sheet.alpha_composite(big, (0, 0)); sheet.alpha_composite(small, (W * 3 + 20, 0))
        sheet.save(preview)


if __name__ == '__main__':
    out = sys.argv[1]
    prev = sys.argv[sys.argv.index('--preview') + 1] if '--preview' in sys.argv else None
    draw(out, prev)

"""Painted pictures for KNIGHT SHIFT. The castle is the one of level 7, HEAVY MEDIEVAL, so its stone, books, coins, banners, windows and the skins of its people come from
that level's own sheets (all drawn for this game); new here: the picture sheet of the track, the sheet of its cast, water, the night sky with its dawn. No words, no numbers."""
import glob
import hashlib
import inspect
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from star_jar_art import Sheet, _col, _lay, arc, bleed, spiky  # noqa: F401
from mapforge import noise as nz, texgen as tg

GAME = "/home/you/ashfall/speed"; PIT = GAME + "/Assets/StreamingAssets/PlayableR23/Pit/"; LEVEL = PIT + "Floors/heavy-medieval/"
INK, BONE, RED, GOLD, WINE, TEAL, LILAC, MOSS, PINK, NIGHT, EMBER, SLATE, STONE = ("#140f24", "#fff0cf", "#e2384a", "#ffc02e", "#7a1c48", "#1fa8a4", "#9a7ae0", "#4f9a4a", "#ff6ab0", "#241a48", "#ff8a2a", "#3c5a7c", "#b49ae0")
PM, SIZE, TWO = 100.0, 2048, 2 * math.pi


def rev(fn):
    """Changes when a picture's code or its source changes, so the texture cache cannot serve an old one."""
    h = hashlib.sha1(inspect.getsource(fn).encode())
    if fn in (pictures, cast):
        src = open(__file__).read(); h.update(src.split("# what the castle " + "is made of")[0].encode())
    if fn.__name__ in SURF:
        h.update(open(_file(fn.__name__), "rb").read())
    return h.hexdigest()[:10]


# ------------------------------------------------------------------------------------------------ the sheets of level 7
SURF = ("ashlar", "bark", "books", "cobble", "grille", "hoard", "leaves", "planks", "rock", "scales", "tin", "turf")


def _file(name):
    return sorted(glob.glob(LEVEL + "tx_pit8_%s_*_a.*[gG]" % name))[0]


def level(name, box=None, rows=0, cols=8):
    """A picture of the level's sheet: box = (x, y, w, h) in its cells."""
    im = Image.open(_file(name)).convert("RGBA")
    if box:
        k = im.size[0] / cols; x, y, w, h = box; im = im.crop((int(x * k) + 1, int(y * k) + 1, int((x + w) * k) - 1, int((y + h) * k) - 1))
    return im


def skin(name, px):
    d = PIT + ("Props/" if os.path.isdir(PIT + "Props/" + name) else "Foes/") + name; return Image.open(d + "/skin.png").convert("RGB").resize((px, px), Image.LANCZOS)


# the sheet of the cast: name, pixels, corner
CAST = {"ashley": (0, 0, 1024), "hoardrock": (1024, 0, 1024), "tolltroll": (0, 1024, 1024)}
CAST.update({n: (1024 + 341 * (i % 3), 1024 + 341 * (i // 3), 341) for i, n in enumerate(("elfesteem", "knight_a", "knight_c", "knight_d", "minecart", "catapult", "shortfuse", "spellingbee", "drumkit"))})


def cast(size=SIZE, rev=""):
    a = Image.new("RGB", (SIZE, SIZE))
    for n, (x, y, px) in CAST.items():
        a.paste(skin(n, px), (x, y))
    return tg.out(np.asarray(a.filter(ImageFilter.GaussianBlur(0.55)), float) / 255, None, 0.9)


def uv_box(name):
    """(u0, v0, scale) of a skin on its sheet, v up, times PM."""
    x, y, px = CAST[name]; return x / SIZE * PM, (1 - (y + px) / SIZE) * PM, px / SIZE * PM


# ------------------------------------------------------------------------------------------------ own pictures
def face(w, h, k):
    """Faces for things that have none: 0 a grim gate, 1 a mushroom with a new haircut, 2 a mountain."""
    s = Sheet(w, h); H = h / w
    for sg in (-1, 1):
        x, y = 0.5 + sg * 0.22, H * 0.36
        s.oval(x, y, 0.150, 0.125, INK); s.oval(x, y, 0.128, 0.104, BONE); s.oval(x - sg * 0.02, y + 0.015, 0.062, 0.070, (EMBER, TEAL, RED)[k]); s.oval(x - sg * 0.02, y + 0.015, 0.032, 0.040, INK); s.oval(x - 0.03, y - 0.03, 0.016, 0.016, BONE)
        s.poly([(x - 0.17, y - 0.16 + (0.0 if sg < 0 else 0.10)), (x + 0.17, y - 0.16 + (0.10 if sg < 0 else 0.0)), (x + 0.17, y - 0.02 + (0.06 if sg < 0 else -0.06)), (x - 0.17, y - 0.02 + (-0.06 if sg < 0 else 0.06))], (SLATE, PINK, LILAC)[k], INK, 0.020)
    s.poly(np.concatenate([arc(0.5, H * 0.66, 0.24, 0.13, 0, 180), [(0.26, H * 0.66)]]), WINE, INK, 0.026)
    for j in range(5):
        s.poly([(0.285 + j * 0.087, H * 0.66), (0.355 + j * 0.087, H * 0.66), (0.32 + j * 0.087, H * 0.66 + 0.055)], BONE, INK, 0.010)
    return s.done()


def rays(w, h):
    """The label of the round table: a sunburst, a crown, a ring of studs."""
    s = Sheet(w, h, ss=2); s.oval(0.5, 0.5, 0.495, 0.495, INK); s.oval(0.5, 0.5, 0.47, 0.47, RED)
    for j in range(16):
        a, b = TWO * j / 16, TWO * (j + 0.5) / 16; s.poly([(0.5, 0.5), (0.5 + 0.46 * math.cos(a), 0.5 + 0.46 * math.sin(a)), (0.5 + 0.46 * math.cos(b), 0.5 + 0.46 * math.sin(b))], GOLD)
    s.line(arc(0.5, 0.5, 0.465, 0.465, 0, 360, 80), INK, 0.014); s.oval(0.5, 0.5, 0.24, 0.24, WINE, INK, 0.030); [s.oval(0.5 + 0.39 * math.cos(q), 0.5 + 0.39 * math.sin(q), 0.028, 0.028, BONE, INK, 0.014) for q in np.arange(12) * TWO / 12]
    s.poly([(0.36, 0.60), (0.34, 0.40), (0.43, 0.49), (0.50, 0.36), (0.57, 0.49), (0.66, 0.40), (0.64, 0.60)], GOLD, INK, 0.020); [s.oval(x, y, 0.020, 0.020, BONE, INK, 0.010) for x, y in ((0.34, 0.39), (0.50, 0.35), (0.66, 0.39))]; return s.done()


def tent(w, h):
    """Canvas for tents: broad stripes, stitches, patches."""
    s = Sheet(w, h, "#ffffff"); H = h / w
    for j in range(4):
        s.box((j + 0.5) / 4, 0, 0.125, H, 0, "#8c8c9c"); s.line([((j + 0.5) / 4, 0), ((j + 0.5) / 4, H)], INK, 0.005); s.line([((j + 1.0) / 4, 0), ((j + 1.0) / 4, H)], INK, 0.005)
    r = np.random.default_rng(3)
    for j in range(5):
        x, y = r.uniform(0.1, 0.85), r.uniform(0.1, H - 0.2); s.poly([(x, y), (x + 0.10, y + 0.01), (x + 0.09, y + 0.10), (x - 0.01, y + 0.09)], "#c8c0d0", INK, 0.010)
    s.dots(0, H * 0.55, 1, H, "#5a5470", 0.03, 0.0, 0.40); return s.done()


def moth(w, h):
    """One wing of a lantern moth, hinge at the left."""
    s = Sheet(w, h); H = h / w
    s.poly([(0.02, H * 0.46), (0.30, H * 0.10), (0.72, H * 0.03), (0.97, H * 0.16), (0.86, H * 0.44), (0.60, H * 0.56), (0.80, H * 0.72), (0.70, H * 0.93), (0.42, H * 0.95), (0.16, H * 0.74)], "#ffe9a0", INK, 0.026); s.poly([(0.10, H * 0.45), (0.34, H * 0.18), (0.70, H * 0.12), (0.86, H * 0.20), (0.74, H * 0.40), (0.46, H * 0.50)], EMBER)
    s.oval(0.62, H * 0.28, 0.13, 0.12, INK); s.oval(0.62, H * 0.28, 0.095, 0.085, "#7ff0dc"); s.oval(0.62, H * 0.28, 0.045, 0.045, INK); s.oval(0.50, H * 0.76, 0.09, 0.08, INK); s.oval(0.50, H * 0.76, 0.060, 0.050, PINK); return s.done()


def flame(w, h):
    s = Sheet(w, h); H = h / w; o = lambda k, dy: [(0.5 + (x - 0.5) * k, H - (H - y * H) * k * dy) for x, y in ((0.20, 1.0), (0.06, 0.72), (0.18, 0.48), (0.26, 0.60), (0.34, 0.26), (0.44, 0.40), (0.54, 0.02), (0.66, 0.34), (0.76, 0.24), (0.80, 0.52), (0.94, 0.62), (0.84, 1.0))]  # noqa: E731
    s.poly(o(1.0, 1.0), RED, INK, 0.030); s.poly(o(0.74, 0.86), EMBER); s.poly(o(0.46, 0.72), "#ffe678"); return s.done()


def water(w, h):
    """Falling water: ink-blue strands, foam; repeats upward."""
    s = Sheet(w, h, "#1b7f9c"); H = h / w; r = np.random.default_rng(12)
    for j in range(46):
        x, y, L, c = r.uniform(0, 1), r.uniform(0, H), r.uniform(0.25, 0.9) * H, ("#2fc4cf", "#0f5a7c", "#9ff2ee", "#0c3f62")[j % 4]; q = 0.010 + 0.022 * r.random()
        for dy in (-H, 0):
            s.line([(x, y + dy), (x + 0.01, y + dy + L * 0.5), (x, y + dy + L)], c, q, q * 0.3)
    return s.done()


CELLS = [("cone", 340, 340), ("rose", 504, 504), ("lancet0", 166, 498), ("lancet1", 166, 498), ("lancet2", 166, 498), ("banner0", 170, 340), ("banner1", 170, 340), ("banner2", 170, 340), ("banner3", 170, 340),
         ("knobs", 512, 128), ("shield0", 128, 128), ("shield1", 128, 128), ("shield2", 128, 128), ("shield3", 128, 128), ("tapestry", 380, 190), ("lit0", 128, 128), ("lit1", 128, 128), ("lit2", 128, 128), ("drumhead", 250, 250), ("face0", 256, 222), ("face1", 220, 190),
         ("rays", 280, 280), ("tent", 256, 256), ("moth", 256, 256), ("flame", 160, 220), ("water", 256, 256), ("brew", 160, 160), ("wood", 760, 284), ("paint", 128, 128)]
FROM = {"cone": ("props", 6, 0, 2, 2), "rose": ("screen", 0, 0, 4, 4), "banner0": ("props", 0, 2, 1, 2), "banner1": ("props", 1, 2, 1, 2), "banner2": ("props", 2, 2, 1, 2), "banner3": ("props", 3, 2, 1, 2), "knobs": ("props", 4, 2, 4, 1), "shield0": ("props", 4, 3, 1, 1), "shield1": ("props", 5, 3, 1, 1), "shield2": ("props", 6, 3, 1, 1),
        "shield3": ("props", 7, 3, 1, 1), "tapestry": ("props", 0, 0, 4, 2), "keys": ("props", 6, 4, 2, 1), "lancet0": ("screen", 4, 0, 1, 3), "lancet1": ("screen", 5, 0, 1, 3), "lancet2": ("screen", 6, 0, 1, 3), "lit0": ("screen", 4, 3, 1, 1), "lit1": ("screen", 5, 3, 1, 1), "lit2": ("screen", 6, 3, 1, 1), "drumhead": ("props", 3, 5, 1, 1),
        "brew": ("screen", 0, 4, 2, 2), "wood": ("cut", 0, 2, 8, 3)}


def _pack():
    """Tallest first, each at the highest free place, 6 px between neighbors."""
    at, top = {}, np.full(SIZE, 3)
    for name, w, h in sorted(CELLS, key=lambda c: (-c[2], -c[1])):
        y, x = min((int(top[x:x + w + 6].max()), x) for x in range(3, SIZE - w - 2, 4))
        if y + h + 3 > SIZE:
            raise SystemExit("the picture sheet is full at %s (y %d)" % (name, y))
        at[name] = (x, y, w, h); top[x:x + w + 6] = y + h + 6
    return at


AT = _pack()


def cell(name, inset=1.5):
    """(u0, v0, u1, v1) of a picture, v up, times PM."""
    x, y, w, h = AT[name]; return ((x + inset) / SIZE * PM, (1 - (y + h - inset) / SIZE) * PM, (x + w - inset) / SIZE * PM, (1 - (y + inset) / SIZE) * PM)


def _disc(a):
    """Cuts a square picture round."""
    n = a.shape[0]; y, x = (np.mgrid[0:n, 0:n] + 0.5) / n - 0.5; a = a.copy(); a[..., 3] = np.clip((0.492 - np.hypot(x, y)) * n, 0, 1); return a


def _hide(a, w):
    """The banners of the level stand on paper: cut them out along their swallow tail."""
    n, m = a.shape[:2]; lum = a[..., :3].min(2); a = a.copy(); paper = lum > 0.90; out = np.zeros((n, m), bool)
    stack = [(n - 1, c) for c in range(m)]                                   # flood fill from the lower edge
    while stack:
        y, x = stack.pop()
        if 0 <= y < n and 0 <= x < m and paper[y, x] and not out[y, x]:
            out[y, x] = True; stack += [(y - 1, x), (y + 1, x), (y, x - 1), (y, x + 1)]
    a[out, 3] = 0; return a


def pictures(size=SIZE, rev=""):
    a = np.zeros((SIZE, SIZE, 4))
    for name, (x, y, w, h) in AT.items():
        if name in FROM:
            q = np.asarray(level(FROM[name][0], FROM[name][1:]).resize((w, h), Image.LANCZOS), float) / 255
            q = _disc(q) if name.startswith("shield") or name in ("rose", "drumhead", "cone") else _hide(q, w) if name.startswith("banner") else q
        elif name == "paint":
            q = np.dstack([np.tile(flat_paint(w // 2)["albedo"], (2, 2, 1)), np.ones((h, w))])
        else:
            f = globals()[name.rstrip("0123456789")]; q = f(w, h, int(name[-1])) if name[-1].isdigit() else f(w, h)
        a[y:y + h, x:x + w] = q
    a = bleed(a); a[..., :3] = np.round(a[..., :3] * 32) / 32; a[..., 3] = np.where(a[..., 3] < 0.05, 0, np.where(a[..., 3] > 0.95, 1, np.round(a[..., 3] * 15) / 15)); a[..., :3][a[..., 3] == 0] *= 1.0; return tg.out(np.clip(a[..., :3], 0, 1), None, 0.9, alpha=a[..., 3])      # 32 steps of each color are enough for a print, and half the file


# ------------------------------------------------------------------------------------------------
# what the castle is made of
def _surf(name, size):
    a = np.asarray(Image.open(_file(name)).convert("RGB").resize((size, size), Image.LANCZOS), float) / 255; return tg.out(a, None, 0.9)


def ashlar(size=512, rev=""):
    return _surf("ashlar", size)


def bark(size=512, rev=""):
    return _surf("bark", size)


def books(size=512, rev=""):
    return _surf("books", size)


def grille(size=256, rev=""):
    return _surf("grille", size)


def hoard(size=512, rev=""):
    return _surf("hoard", size)


def leaves(size=512, rev=""):
    return _surf("leaves", size)


def planks(size=512, rev=""):
    return _surf("planks", size)


def rock(size=512, rev=""):
    return _surf("rock", size)


def scales(size=512, rev=""):
    return _surf("scales", size)


def tin(size=512, rev=""):
    return _surf("tin", size)


def turf(size=512, rev=""):
    return _surf("turf", size)


def flat_paint(size=256, rev=""):
    n = tg.n01(size, 5, 5, 2); g = tg.n01(size, 40, 2, 3); return tg.out(np.ones((size, size, 3)) * (0.86 + 0.14 * n + 0.05 * (g - 0.5))[..., None], None, 0.9)


def river(size=512, rev=""):
    """Night water, 60 m a tile: flat ink blue, moon ladders, a few rings."""
    n = nz.tile_ridged(size, 5, 2, seed=211); m = tg.n01(size, 3, 4, 212, warp=0.8); a = np.ones((size, size, 3)) * _col("#0e4a63"); a = _lay(a, tg.smooth(0.50, 0.52, m), "#0b3a54"); a = _lay(a, 0.8 * tg.smooth(0.62, 0.64, m), "#17687c"); a = _lay(a, 0.95 * tg.smooth(0.885, 0.91, n), "#8ff0e4"); return tg.out(np.clip(a, 0, 1), None, 0.9)


# ------------------------------------------------------------------------------------------------ the sky
MOON, DAWN = (22.0, 31.0), 176.0


def sky(path, W=2048, H=1024):
    """Column 0 looks north, a quarter further is east. Night over the castle: petrol and teal in flat bands, northern lights like the strings of a harp, a moon that is a drum;
    in the south the day begins in pink and gold. Mountains with little castles all round."""
    az = (np.arange(W) + 0.5) / W * 360; el = 90 - (np.arange(H) + 0.5) / H * 180; A, E = np.meshgrid(az, el); a_, e_ = np.radians(A), np.radians(E); D = np.stack([np.sin(a_) * np.cos(e_), np.sin(e_), np.cos(a_) * np.cos(e_)], 2)
    off = np.abs((A - DAWN + 180) % 360 - 180); day = tg.smooth(118, 46, off + 0.55 * np.clip(E, 0, 90)); wob = 2.6 * np.sin(np.radians(A * 3 + 20)) + 1.7 * np.sin(np.radians(A * 5 + 70)) + 0.9 * np.sin(np.radians(A * 11)); el2 = E + wob * np.clip(E / 14, 0, 1)

    def bands(rows):
        C = np.ones((H, W, 3)) * _col(rows[0][1])
        for e0, c in rows[1:]:
            C = _lay(C, tg.smooth(e0 - 0.16, e0 + 0.16, el2), c)
        return C
    night = bands([(0, "#4fc4bd"), (3.5, "#37a9ae"), (8, "#25899a"), (14, "#1b6c87"), (22, "#155272"), (33, "#103c5e"), (47, "#0c2a4a"), (64, "#0a1e3a")]); dawn = bands([(0, "#ffe08a"), (2.6, "#ffc266"), (6.5, "#ff9a62"), (11.5, "#ff7384"), (18, "#ef5a9c"), (27, "#c04aa4"), (39, "#7e3c98"), (54, "#43307c"), (70, "#1d2456")])
    dots = np.sin(TWO * A / 1.1) * np.sin(TWO * E / 1.1); mask = tg.smooth(0.0, 0.10, day - 0.5 + 0.42 * dots); C = night * (1 - mask[..., None]) + dawn * mask[..., None]                                                                     # the two skies meet in a coarse print
    fan = ((A - DAWN) * np.cos(e_) / np.maximum(6.0, 6 + 0.0 * E)); ang = np.degrees(np.arctan2((A - DAWN + 180) % 360 - 180, E + 6)); C = _lay(C, 0.22 * tg.smooth(0.0, 0.10, np.sin(np.radians(ang * 12))) * tg.smooth(80, 30, off) * tg.smooth(1, 6, E) * tg.smooth(60, 25, E), "#fff0b8"); del fan
    k = 2; w2, h2 = W * k, H * k; per = w2 / 360; air = Image.new("RGBA", (w2, h2), (0, 0, 0, 0)); d = ImageDraw.Draw(air); c8 = lambda q, a=255: tuple(int(255 * v) for v in tg.rgb(q)[:3]) + (a,)  # noqa: E731
    px = lambda a, e: ((a % 360) / 360 * w2, (90 - e) / 180 * h2)            # noqa: E731
    r = np.random.default_rng(5)
    for i in range(420):                                                     # stars: small picks and sparks
        a, e = r.uniform(0, 360), math.degrees(math.asin(r.uniform(0.12, 0.98))); o = abs((a - DAWN + 180) % 360 - 180)
        if o + 0.4 * e < 88:
            continue
        x, y = px(a, e); s = r.choice([0.10, 0.14, 0.20, 0.34], p=[0.5, 0.3, 0.15, 0.05]) * per; sx = s / math.cos(math.radians(e)); c = ("#fff6d8", "#c8fff4", "#ffd9ec")[i % 3]
        d.polygon([(x, y - 1.8 * s), (x + 0.45 * sx, y - 0.45 * s), (x + 1.8 * sx, y), (x + 0.45 * sx, y + 0.45 * s), (x, y + 1.8 * s), (x - 0.45 * sx, y + 0.45 * s), (x - 1.8 * sx, y), (x - 0.45 * sx, y - 0.45 * s)], fill=c8(c))
    lights = Image.new("RGBA", (w2, h2), (0, 0, 0, 0)); dl = ImageDraw.Draw(lights)
    for a0, a1, e0, amp, n, c0, c1 in ((248, 352, 30, 6.5, 62, "#58ffc0", "#2fd0d8"), (290, 395, 47, 5.0, 48, "#8affa8", "#b07aff"), (52, 118, 34, 7.0, 44, "#5affd0", "#8a8aff")):      # northern lights: the strings of a harp, thick at the foot
        for i in range(n):
            u = i / (n - 1); a = a0 + (a1 - a0) * u; f = e0 + amp * math.sin(u * 7.0) + 2.5 * math.sin(u * 17); L = (15 + 9 * math.sin(u * 5 + 1)) * math.sin(math.pi * (0.06 + 0.88 * u)); wd = 0.42 + 0.30 * math.sin(i * 1.7) ** 2
            for j in range(14):
                v = j / 14; e = f + L * v; w_ = wd * (1 - v) + 0.06; q = w_ * per / math.cos(math.radians(min(e, 80))); x, y = px(a + 1.4 * math.sin(v * 2.2 + u * 9), e); y1 = px(a, e + L / 14 + 0.05)[1]; col = tg.rgb(c0)[:3] * (1 - v) + np.array(tg.rgb(c1)[:3]) * v if isinstance(tg.rgb(c0), np.ndarray) else [p * (1 - v) + z * v for p, z in zip(tg.rgb(c0)[:3], tg.rgb(c1)[:3])]
                for sh in (-w2, 0, w2):
                    dl.rectangle([x + sh - q, y1, x + sh + q, y], fill=tuple(int(255 * p) for p in col) + (int(225 * (1 - v) ** 1.2),))
    air.alpha_composite(lights); d = ImageDraw.Draw(air)
    ma, me = MOON; R = 9.2; sx = 1 / math.cos(math.radians(me)); x, y = px(ma, me); disc = lambda q, c, dx=0.0, dy=0.0, dr=air: ImageDraw.Draw(dr).ellipse([x + (dx - q * sx) * per, y + (dy - q) * per, x + (dx + q * sx) * per, y + (dy + q) * per], fill=c)  # noqa: E731
    for q, al in ((R * 1.85, 26), (R * 1.5, 34), (R * 1.22, 46)):
        g = Image.new("RGBA", (w2, h2), (0, 0, 0, 0)); disc(q, c8("#bffcec", al), dr=g); air.alpha_composite(g)
    disc(R + 0.35, c8(INK)); disc(R, c8("#fff3cc")); disc(R * 0.86, c8("#ffe9a8")); disc(R * 0.83, c8("#fff6da"))                                                                          # a moon like a drum: rim, lugs, a worn head
    d = ImageDraw.Draw(air)
    for q in np.arange(10) * TWO / 10:
        u, v = x + R * 0.93 * sx * per * math.cos(q), y + R * 0.93 * per * math.sin(q); s = 0.34 * per; d.ellipse([u - s * sx, v - s, u + s * sx, v + s], fill=c8("#b8924a"))
    for dx, dy, q in ((-3.2, -2.0, 1.7), (2.6, -3.4, 1.1), (3.4, 2.2, 1.9), (-1.6, 3.6, 1.3), (0.4, 0.2, 0.9)):
        disc(q, c8("#eed79a"), dx * sx, dy)
    rg = np.random.default_rng(11)
    for ca, ce, wd in ((345, 13, 40), (48, 16, 46), (92, 11, 52), (268, 12, 50), (222, 14, 40), (312, 20, 28), (130, 15, 44), (150, 8, 30), (200, 7, 34)):                        # long flat clouds
        o = abs((ca - DAWN + 180) % 360 - 180) < 70; cols = (("#ffd0a8", "#ff8fa0", "#c8508c") if o else ("#6fd8cf", "#2f94a2", "#1a5f7c"))
        for dx, dy, wk, c in ((0, 0.0, 1.0, cols[2]), (1.5, 0.55, 0.86, cols[1]), (3.0, 1.15, 0.66, cols[0])):
            n = 26; top = [(ca - wd * wk / 2 + dx + wd * wk * i / n, ce + dy + 0.9 + 1.5 * math.sin(math.pi * i / n) * (1 + 0.5 * math.sin(i * 1.9 + ca))) for i in range(n + 1)]; P = top + [(ca + wd * wk / 2 + dx, ce + dy + 0.4), (ca - wd * wk / 2 + dx, ce + dy + 0.4)]
            for sh in (-w2, 0, w2):
                d.polygon([(px(0, 0)[0] + a / 360 * w2 + sh, px(0, e)[1]) for a, e in P], fill=c8(c))
    del rg; f = np.asarray(air.resize((W, H), Image.LANCZOS), float) / 255; q = f[..., 3:4]; C = C * (1 - q) + f[..., :3] * q
    m = level("cut", (0, 0, 8, 2)); mw, mh = m.size; el0, el1 = -1.2, 9.0; y0, y1 = int((90 - el1) / 180 * H), int((90 - el0) / 180 * H); strip = np.asarray(m.resize((W // 2, y1 - y0), Image.LANCZOS), float) / 255; strip = np.concatenate([strip, strip[:, ::-1]], 1); del mw, mh       # the mountains of the level, blue at night, plum at dawn
    g = strip[..., :3].mean(2, keepdims=True); mk = mask[y0:y1, :, None]; tint = (_col("#0d3a58") + g * (_col("#3fa8b8") - _col("#0d3a58")) * 1.15) * (1 - mk) + (_col("#5a2a78") + g * (_col("#ff9ab0") - _col("#5a2a78")) * 1.05) * mk; warm = (strip[..., 0] > 0.9) & (strip[..., 2] < 0.6); tint[warm] = _col("#ffd070"); al = strip[..., 3:4]; C[y0:y1] = C[y0:y1] * (1 - al) + np.clip(tint, 0, 1) * al
    low = tg.smooth(-0.6, -1.4, E)[..., None]; C = C * (1 - low) + (_col("#0d3a58") * (1 - mask[..., None]) + _col("#5a2a78") * mask[..., None]) * low
    os.makedirs(os.path.dirname(path), exist_ok=True); Image.fromarray((np.round(np.clip(C, 0, 1) * 85) * 3).astype(np.uint8)).save(path, optimize=True); return path


if __name__ == "__main__":                                                  # python3 knight_shift_art.py <folder> [pics] [cast] [sky]: look at the sheets
    out = sys.argv[1]; os.makedirs(out, exist_ok=True); want = sys.argv[2:] or ["pics", "sky", "cast"]; im = lambda q, n: Image.fromarray((np.clip(q, 0, 1) * 255).astype(np.uint8)).save(os.path.join(out, n))  # noqa: E731
    if "sky" in want:
        sky(os.path.join(out, "sky.png"))
    if "pics" in want:
        a = pictures(); bg = np.array([0.45, 0.50, 0.55]); k = a["alpha"][..., None]; im(a["albedo"] * k + bg * (1 - k), "pictures.png")
    if "cast" in want:
        im(cast()["albedo"], "cast.png")
    im(np.concatenate([river()["albedo"]] * 2, 1), "river.png") if "stuff" in want else None

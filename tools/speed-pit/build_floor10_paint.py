"""build_floor10_paint - the print shop of floor 10: surfaces and pictures. Same brush as pitkit_paint: surfaces are white paper with black ink
(the room gives the color), pictures carry their colors, no letters, no digits. Names that begin with f shine by themselves (far away things)."""
import hashlib
import inspect
import math
import sys

import numpy as np

import pitkit_paint as pp
from pitkit_paint import BLACK, BONE, HOT, PAPER, Tile, frame, g, hand, heart, oval, pic, pics, quad, rev, smooth, sock, tg, R, ink  # noqa: F401

GRAB, WEAK, MINT, PINK, ORANGE, GOLD, VIOLET, SKYB, RED, NIGHT, PLUM = "#ffd21e", "#ff3d94", "#7dffd0", "#ff5fae", "#ff9a3a", "#ffc23a", "#a070ff", "#5ac8ff", "#ff4a5a", "#15122c", "#3a1f56"


# =============================================================================================== surfaces that repeat
def _grain(b, r, x0, x1, y0, y1, n, c=0.42, w=0.02, wild=0.06):
    """Long strokes along y that bend a little: the grain of a big board."""
    for _ in range(n):
        x = r.uniform(x0, x1); y = r.uniform(y0, y1); L = r.uniform(0.25, 0.7) * (y1 - y0); P = [(x + wild * (x1 - x0) * math.sin(3.1 * q + x), y + L * q) for q in np.linspace(0, 1, 6)]; b.stroke(P, [w * 0.3, w, w * 0.8, w * 0.3], g(c), 0.2)


def boards10(px):
    """Floorboards seen by somebody three centimeters tall: two boards of 7 m, deep joints, grain like dry river beds, a knot. 14 m."""
    b = Tile(14.0, px, g(0.86), 101); r = np.random.default_rng(101)
    for i in range(2):
        x = 7.0 * i; b.fill([(x + 0.16, -1), (x + 6.84, -1), (x + 6.84, 15), (x + 0.16, 15)], g((0.90, 0.80)[i]), 0); _grain(b, r, x + 0.5, x + 6.5, 0, 14, 26, 0.50, 0.10, 0.03); _grain(b, r, x + 0.5, x + 6.5, 0, 14, 12, 0.98, 0.07, 0.03)
        cx, cy = x + (4.6, 2.2)[i], (3.4, 9.8)[i]; [b.stroke(oval(cx, cy, q, q * 1.8, 0, 26, 0, 360), 0.07, g(0.40), 0.2) for q in (0.35, 0.65, 1.0)]; b.fill(oval(cx, cy, 0.2, 0.34), g(0.24), 0)
        b.stroke([(x, -1), (x + 0.03, 7), (x, 15)], 0.26, g(0.12), 0.1); b.stroke([(x + 0.30, -1), (x + 0.33, 7), (x + 0.30, 15)], 0.07, g(1.0), 0.2)
    f = b.wave(6); b.dotted(lambda x, y: np.clip(f(x, y) - 0.46, 0, 0.6), g(0.55), 90); return b


def fboards(px):
    """The same floor from far away. 28 m."""
    b = Tile(28.0, px, g(0.90), 102); r = np.random.default_rng(102)
    for i in range(4):
        x = 7.0 * i; b.fill([(x, -1), (x + 7, -1), (x + 7, 29), (x, 29)], g((0.98, 0.84, 0.92, 0.80)[i]), 0); _grain(b, r, x + 0.8, x + 6.2, 0, 28, 7, 0.66, 0.22, 0.05); b.stroke([(x, -1), (x, 29)], 0.50, g(0.36), 0); y = (6, 20, 13, 26)[i]; b.stroke([(x, y), (x + 7, y)], 0.42, g(0.36), 0)
    return b


def fwall(px):
    """Painted boards of the wall. 22 m."""
    b = Tile(22.0, px, g(0.96), 103); r = np.random.default_rng(103)
    for i in range(4):
        x = 5.5 * i; b.fill([(x, -1), (x + 5.5, -1), (x + 5.5, 23), (x, 23)], g((0.98, 0.92, 1.0, 0.90)[i]), 0); b.stroke([(x, -1), (x, 23)], 0.24, g(0.56), 0.1); _grain(b, r, x + 0.6, x + 4.9, 0, 22, 3, 0.80, 0.16)
    return b


def frug(px):
    b = Tile(12.0, px, g(0.70), 104); r = np.random.default_rng(104); [b.stroke([(x, y), (x + r.uniform(-0.5, 0.5), y + 0.9)], [0.30, 0.06], g(r.choice([0.45, 0.86, 1.0, 0.95])), 0.2) for x, y in r.uniform(0, 12, (170, 2))]; return b


def fgrille(px):
    """Cloth in front of a loudspeaker, light behind it. 4 m."""
    b = Tile(4.0, px, g(0.90), 105); n = 8; s = 4.0 / n
    for i in range(n):
        for j in range(n):
            x, y = i * s, j * s; b.fill(R(x + 0.05, y + 0.05, x + s - 0.05, y + s - 0.05), g(0.62 if (i + j) % 2 else 0.98), 0)
    return b


def fwin(px):
    """The street in the rain, seen through a window: 152 m wide, 86 m high at the foot of the sheet."""
    b = Tile(152.0, px, "#1c2f78", 106); r = np.random.default_rng(106); W, h = 152.0, 86.0
    b.fill(R(-1, 38, W + 1, h + 1), "#2a4aa6", 0); b.dots(lambda x, y: np.clip((y - 40) / 60, 0, 0.7), "#1c2f78", 2.2); b.disc(112, 70, 7.5, "#dff0ff", 0); b.disc(115, 72, 6.6, "#2a4aa6", 0)
    x = -4.0                                                                 # houses across the street, windows lit
    while x < W:
        w, t = r.uniform(17, 27), r.uniform(44, 68); c = ("#22306e", "#2b2a70", "#1f3a7a")[int(r.integers(0, 3))]; b.fill([(x, 16), (x, t), (x + w * 0.5, t + r.uniform(0, 9)), (x + w, t), (x + w, 16)], c, 0.5)
        for i in range(3):
            for j in range(4):
                if 22 + j * 9 < t - 6:
                    b.fill(R(x + 3 + i * w * 0.3, 22 + j * 9, x + 6.6 + i * w * 0.3, 27.4 + j * 9), ("#ffc45a", "#ff9a5a", "#3a4a9a", "#2c3c8a")[int(r.choice([0, 1, 2, 3], p=[0.34, 0.16, 0.25, 0.25]))], 0.35)
        x += w
    b.fill(R(-1, -1, W + 1, 17), "#24327c", 0); b.fill(R(-1, 14.5, W + 1, 17.5), "#4a5ab8", 0.4)
    for lx in (26, 92):                                                      # street lamps and what they do to the wet road
        b.stroke([(lx, 8), (lx, 50), (lx + 7, 54)], 1.5, "#141a44", 0); b.disc(lx + 8, 52, 3.4, "#fff0b8", 0); [b.disc(lx + 8, 52, q, "#ffb45a", 0) for q in ()]; b.fill([(lx + 3, 14), (lx + 13, 14), (lx + 17, -1), (lx - 1, -1)], "#c88a5a", 0); b.fill([(lx + 6, 14), (lx + 10, 14), (lx + 12, -1), (lx + 4, -1)], "#ffd890", 0)
    b.fill(smooth([(50, 8), (50, 15), (56, 17), (61, 23), (76, 23), (81, 17), (87, 15), (87, 8)], 5), "#e8476a", 0.8); b.fill([(60, 17), (63, 21.6), (68, 21.6), (68, 17)], "#8ad0ff", 0.4); b.fill([(70, 17), (70, 21.6), (75, 21.6), (78, 17)], "#8ad0ff", 0.4); [b.disc(q, 8, 3.4, "#10132e", 0) or b.disc(q, 8, 1.5, "#c8d0ff", 0) for q in (57, 80)]
    [b.stroke([(a, c), (a - 1.6, c - r.uniform(5, 11))], 0.55, ("#8ab8ff", "#bfe0ff")[i % 2], 0) for i, (a, c) in enumerate(zip(r.uniform(0, W, 90), r.uniform(4, 86, 90)))]; [b.disc(a, c, q, "#d8f0ff", 0.25) for a, c, q in zip(r.uniform(0, W, 40), r.uniform(4, 84, 40), r.uniform(0.6, 1.5, 40))]; return b


def rug10(px):
    """Shag: tufts as thick as an arm. 5 m."""
    b = Tile(5.0, px, g(0.55), 107); r = np.random.default_rng(107)
    for x, y in r.uniform(0, 5, (330, 2)):
        a = r.uniform(-0.9, 0.9); L = r.uniform(0.22, 0.42); d = np.array([math.sin(a), math.cos(a)]) * L; p = np.array([x, y]); b.stroke([p, p + d * 0.6 + [0.03, 0], p + d], [0.15, 0.12, 0.03], g(0.16), 0.1); b.stroke([p, p + d * 0.6 + [0.03, 0], p + d], [0.10, 0.08, 0.02], g(r.choice([0.66, 0.82, 0.95, 1.0])), 0.1)
    return b


def felt(px):
    """The painted top of a table: smooth, small scratches where balls have landed. 5 m."""
    b = Tile(5.0, px, g(0.92), 108); r = np.random.default_rng(108); f, h = b.wave(3), b.wave(12); b.dotted(lambda x, y: np.clip(f(x, y) - 0.48, 0, 0.5), g(0.74), 64); b.dotted(lambda x, y: np.clip(h(x, y) - 0.62, 0, 0.4), g(1.0), 64)
    [b.stroke([(x, y), (x + r.uniform(-0.5, 0.5), y + r.uniform(-0.5, 0.5))], [0.004, 0.022, 0.004], g(1.0), 0.2) for x, y in r.uniform(0, 5, (22, 2))]; [b.stroke(oval(x, y, 0.16, 0.16, 0, 16, a, a + 200), [0.004, 0.02, 0.004], g(0.6), 0.2) for x, y, a in zip(r.uniform(0, 5, 9), r.uniform(0, 5, 9), r.uniform(0, 360, 9))]; return b


def tolex(px):
    """The skin of an amplifier: pebbled vinyl. 2.5 m."""
    b = Tile(2.5, px, g(0.70), 109); r = np.random.default_rng(109)
    for i in range(12):
        for j in range(12):
            x, y = (i + 0.5 * (j % 2)) * 2.5 / 12, j * 2.5 / 12; q = smooth(quad(x + 0.018, y + 0.018, x + 0.19, y + 0.19, r, 0.022, 0.05), 3); b.fill(q, g(r.choice([0.80, 0.90, 0.97])), 0); r.random() < 0.6 and b.stroke([(x + 0.05, y + 0.15), (x + 0.11, y + 0.155)], 0.014, g(1.0), 0)
    return b


def cardb(px):
    """Cardboard: ribs that shine through, a dent, fibers. 5 m."""
    b = Tile(5.0, px, g(0.90), 110); r = np.random.default_rng(110); [b.stroke([(x, -0.2), (x + 0.01, 2.5), (x, 5.2)], 0.030, g(0.80), 0.1) for x in np.arange(0, 5, 0.25)]; f = b.wave(5); b.dotted(lambda x, y: np.clip(f(x, y) - 0.5, 0, 0.5), g(0.66), 60)
    [b.stroke([(x, y), (x + 0.10, y + 0.04), (x + 0.2, y - 0.03)], [0.004, 0.016, 0.004], g(0.50), 0.4) for x, y in r.uniform(0, 5, (30, 2))]; b.stroke([(0.6, 3.0), (1.7, 3.3), (2.6, 3.1), (3.4, 3.5)], [0.01, 0.045, 0.03, 0.01], g(0.40), 0.4); return b


def wood10(px):
    """A thick board, varnished. 5 m."""
    b = Tile(5.0, px, g(0.88), 111); r = np.random.default_rng(111); _grain(b, r, 0, 5, 0, 5, 30, 0.48, 0.045, 0.02); _grain(b, r, 0, 5, 0, 5, 14, 1.0, 0.035, 0.02); [b.stroke(oval(3.3, 1.6, q, q * 2.1, 4, 26, 0, 360), 0.035, g(0.40), 0.2) for q in (0.12, 0.26, 0.42)]; f = b.wave(4); b.dotted(lambda x, y: np.clip(f(x, y) - 0.5, 0, 0.5), g(0.62), 60); return b


def paper10(px):
    """Wallpaper: stripes, and between them a sprig that is a little like a clef. 5 m."""
    b = Tile(5.0, px, g(0.90), 112)
    for i in range(2):
        x = 2.5 * i; b.fill([(x + 0.18, -1), (x + 0.52, -1), (x + 0.52, 6), (x + 0.18, 6)], g(0.72), 0); [b.stroke([(x + q, -1), (x + q, 6)], 0.030, g(0.45), 0) for q in (0.18, 0.52)]
        for j in range(2):
            cx, cy = x + 1.5, 2.5 * j + 1.25 * (i % 2) + 0.55; b.stroke(smooth([(cx, cy - 0.45), (cx + 0.02, cy + 0.2), (cx + 0.26, cy + 0.62), (cx + 0.04, cy + 0.88), (cx - 0.24, cy + 0.6), (cx - 0.02, cy + 0.34)], 7, False), [0.03, 0.10, 0.06, 0.02], g(0.50), 0.1); [b.fill(smooth([(cx, cy + v), (cx + s * 0.22, cy + v + 0.20), (cx + s * 0.44, cy + v + 0.10), (cx + s * 0.20, cy + v - 0.04)], 4), g(0.62), 0.02) for s, v in ((-1, -0.30), (1, -0.18), (-1, 0.02))]; b.disc(cx, cy + 0.96, 0.07, g(1.0), 0.02)
    return b


def knit(px):
    b = Tile(1.25, px, g(0.40), 113); n = 8; s = 1.25 / n
    for i in range(n):
        for j in range(n):
            x, y = (i + 0.5) * s, j * s; [b.stroke([(x, y), (x + e * s * 0.40, y + s * 0.85)], [0.075, 0.065], g(0.92 if (i + j) % 3 else 1.0), 0) for e in (-1, 1)]
    return b


def plaster10(px):
    """A painted wall from very near: roller marks, a drip. 5 m."""
    b = Tile(5.0, px, g(0.93), 114); r = np.random.default_rng(114); f, h = b.wave(3), b.wave(8, 4); b.dotted(lambda x, y: np.clip(f(x, y) - 0.45, 0, 0.5), g(0.76), 60); b.dotted(lambda x, y: np.clip(h(x, y) - 0.60, 0, 0.5), g(1.0), 60); [b.stroke([(x, y), (x + 0.02, y - L)], [0.05, 0.03, 0.07], g(1.0), 0.1) for x, y, L in zip(r.uniform(0, 5, 7), r.uniform(0, 5, 7), r.uniform(0.3, 1.1, 7))]; [b.stroke([(x, -1), (x + 0.01, 6)], 0.022, g(0.72), 0.3) for x in (1.2, 3.7)]; return b


def wool10(px):
    """What is stuffed between two walls: soft tangled fibers. 2.5 m."""
    b = Tile(2.5, px, g(0.72), 115); r = np.random.default_rng(115)
    for x, y in r.uniform(0, 2.5, (110, 2)):
        a = r.uniform(0, 6.3); P = [np.array([x, y])]
        for _ in range(5):
            a += r.uniform(-1.1, 1.1); P.append(P[-1] + 0.13 * np.array([math.cos(a), math.sin(a)]))
        b.stroke(smooth(P, 4, False), [0.008, 0.045, 0.008], g(r.choice([0.45, 0.60, 0.90, 1.0])), 0.1)
    return b


SURFACES = {"boards10": (boards10, 14.0, 1024), "fboards": (fboards, 28.0, 512), "fwall": (fwall, 22.0, 256), "frug": (frug, 12.0, 256), "fgrille": (fgrille, 4.0, 128), "fwin": (fwin, 152.0, 1024), "rug10": (rug10, 5.0, 1024), "felt": (felt, 5.0, 512), "tolex": (tolex, 2.5, 512), "cardb": (cardb, 5.0, 512),
            "wood10": (wood10, 5.0, 512), "paper10": (paper10, 5.0, 512), "knit": (knit, 1.25, 256), "plaster10": (plaster10, 5.0, 512), "wool10": (wool10, 2.5, 512)}
GLOWS = ("fboards", "fwall", "frug", "fgrille", "fwin")


# =============================================================================================== pictures
import build_floor10_pics as p10  # noqa: E402

PROPS, SCREEN, CUT, DECALS = {}, p10.SCREEN, p10.CUT, p10.DECALS


def materials(k, surfaces):
    """Four picture sheets: props (lit), screen (shine), cut (backdrops, shine, cut out), decal (lit, cut out)."""
    me = sys.modules[__name__]; base = rev(ink, pp.st, _grain); all_ = dict(pp.SURFACES, **SURFACES); out = pp.out
    for n in surfaces:
        f, m, px = all_[n]; tg.GENERATORS["pit_" + n] = lambda size=px, seed=0, f=f, **_: out(f(size).array(0.0)); k.material(n, "pit_" + n, m, px, dict(rev=rev(f, Tile, quad) + base), **(dict(unshaded=True) if n in GLOWS else {}))
    tg.GENERATORS["pit_skin"] = lambda size=1024, seed=0, **_: out(k.frames.skin.paint()); k.material("trim", "pit_skin", 1.0, 1024, dict(rev=base)); k.material("cloth", "pit_skin", 1.0, 1024, dict(rev=base), cull="off", transparency="cutout", alpha_cutoff=0.5)
    fs = [f for n, f in inspect.getmembers(me, inspect.isfunction) if f.__module__ == __name__ and n not in ("materials", *[q[0].__name__ for q in SURFACES.values()])]; src = rev(ink, pics) + rev(pp) + rev(*fs) + hashlib.md5(open(p10.__file__, "rb").read()).hexdigest(); k.cells_ = {}; cut = dict(transparency="cutout", alpha_cutoff=0.5)
    for key, lay, px, kw in (("props", PROPS, 2048, {}), ("screen", SCREEN, 2048, dict(unshaded=True)), ("cut", CUT, 2048, dict(unshaded=True, cull="off", **cut)), ("decal", DECALS, 1024, cut)):
        if not lay:
            continue
        q = "pit10_" + key; f = pics.cutouts if key in ("decal", "cut") else pics.sheet; tg.GENERATORS[q] = lambda size=px, seed=0, f=f, lay=lay, **_: out(*f(lay, size)); k.material(key, q, 1.0, px, dict(rev=src, layout={a: list(c) if isinstance(c, tuple) else c for a, c in lay.items()}), **kw); c = pics.cells(lay, px)
        if key == "decal":
            k.decals = c
        else:
            k.cells_.update(c); k.sheet_of.update({n: key for n in c})
    if "decal" not in k.mat:
        k.material("decal", None)
    k.material("glow", None, unshaded=True, cull="off", transparency="cutout", alpha_cutoff=0.5); k.material("far", None, unshaded=True); k.material("fskin", "pit_skin", 1.0, 1024, dict(rev=base), unshaded=True); k.material("beam", None, unshaded=True, cull="off", transparency="blend"); k.material("dark", None, unshaded=True, tint=(0.05, 0.035, 0.07, 1)); k.unlit |= {"screen", "cut", "dark", "far", "fskin", *GLOWS}


if __name__ == "__main__":                                                   # look at the sheets: build_floor10_paint.py <folder> [props screen cut decal surf]
    from PIL import Image
    to = sys.argv[1]; big = lambda a: Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))                                                        # noqa: E731
    for key, lay, px, f in (("props", PROPS, 1536, pics.sheet), ("screen", SCREEN, 1536, pics.sheet), ("cut", CUT, 1536, pics.cutouts), ("decal", DECALS, 1024, pics.cutouts)):
        if lay and (len(sys.argv) < 3 or key in sys.argv[2:]):
            o = f(lay, px); a = o[0] if len(o) == 1 else o[0] * o[1][..., None] + np.array([0.25, 0.22, 0.45]) * (1 - o[1][..., None]); big(a).save("%s/%s.png" % (to, key))
    if len(sys.argv) < 3 or "surf" in sys.argv[2:]:
        S = [np.asarray(big(f(400).array(0.0))) for f, _, _ in SURFACES.values()]; S += [S[0] * 0] * (-len(S) % 4); Image.fromarray(np.concatenate([np.concatenate(S[i:i + 4], 1) for i in range(0, len(S), 4)], 0)).save(to + "/surf.png")

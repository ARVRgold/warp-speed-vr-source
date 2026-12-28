"""build_floor4_paint - the print shop of floor 4, ON AIR: roofs, house fronts, billboards, and the painted backdrops of the sky.
Same brush as pitkit_paint: surfaces are white paper with black ink (the room gives the color), pictures carry their colors, no letters, no digits."""
import inspect
import math
import sys

import numpy as np

import pitkit_paint as pp
from pitkit_paint import BLACK, BONE, HOT, PAPER, Tile, frame, g, hand, heart, oval, pic, pics, quad, rev, smooth, tg, R, ink  # noqa: F401

GRAB, WEAK, NIGHT, SEA, SODIUM, ICE, GOLD, TURQ = "#ffd21e", "#ff3a2a", "#17122e", "#1fb8b0", "#ff9a3a", "#9fd0ff", "#ffc23a", "#25c8d8"


# =============================================================================================== surfaces that repeat
def tar(px):
    """Tar paper: lanes 1.25 m wide that lap over each other, nails along the seam, a patch, a tear."""
    b = Tile(2.5, px, g(0.80), 61); r = np.random.default_rng(61)
    for i in range(2):
        x = 1.25 * i; b.fill(R(x + 0.02, -0.1, x + 1.25, 2.6), g((0.90, 0.80)[i]), 0); b.stroke([(x + 0.02 + 0.012 * math.sin(q * math.pi / 2.5), q * 0.25) for q in range(-1, 12)], 0.030, BLACK, 0.3); b.stroke([(x + 0.07, q * 0.25) for q in range(-1, 12)], 0.012, g(1.0), 0)
        [b.disc(x + 0.13, 0.155 + 0.3125 * q, 0.018, BLACK, 0) for q in range(8)]; [b.stroke([(x + u, v), (x + u + r.uniform(-0.03, 0.03), v + r.uniform(0.2, 0.5))], [0.004, 0.014, 0.004], g(0.55), 0.3) for u, v in zip(r.uniform(0.25, 1.15, 7), r.uniform(0, 2.4, 7))]
    b.fill(quad(1.55, 0.55, 2.20, 1.10, r, 0.02), g(0.96), 0.022); [b.disc(u, v, 0.018, BLACK, 0) for u in (1.62, 2.13) for v in (0.62, 1.03)]; b.fill(quad(0.42, 1.62, 0.86, 2.16, r, 0.03), g(0.70), 0.022); b.stroke([(0.46, 1.70), (0.70, 1.92), (0.82, 2.10)], 0.012, BLACK, 0.4)
    f = b.wave(6); b.dotted(lambda x, y: np.clip(f(x, y) - 0.52, 0, 0.6), g(0.52), 52); return b


def corru(px):
    """Corrugated sheet: waves 0.16 m wide, a lap every 1.25 m, rust that ran down."""
    b = Tile(1.25, px, g(0.86), 62); r = np.random.default_rng(62); n = 8; s = 1.25 / n
    for i in range(n):
        x = i * s; b.fill(R(x + s * 0.50, -0.1, x + s * 0.94, 1.4), g(0.60), 0); b.fill(R(x + s * 0.10, -0.1, x + s * 0.24, 1.4), g(1.0), 0); b.stroke([(x + s * 0.97, -0.1), (x + s * 0.97, 1.4)], 0.012, BLACK, 0.2)
    b.stroke([(-0.1, 0.02), (1.4, 0.02)], 0.030, BLACK, 0.2); [b.disc((i + 0.17) * s, 0.10, 0.016, BLACK, 0) for i in range(0, n, 2)]; [b.stroke([(u, 1.25), (u + 0.01, 1.25 - q)], [0.030, 0.006], g(0.42), 0.3) for u, q in zip(r.uniform(0.05, 1.2, 4), r.uniform(0.15, 0.5, 4))]; return b


def snow(px):
    """Trodden snow: soft waves, glitter."""
    b = Tile(2.5, px, g(0.98), 63); r = np.random.default_rng(63); f = b.wave(9); b.dotted(lambda x, y: np.clip(f(x, y) - 0.45, 0, 0.7), g(0.80), 44)
    for _ in range(9):
        x, y, q = r.uniform(0, 2.5), r.uniform(0, 2.5), r.uniform(0.18, 0.42); b.stroke([(x - q, y), (x - q * 0.4, y + 0.05), (x + q * 0.3, y + 0.055), (x + q, y)], [0.004, 0.026, 0.004], g(0.55), 0.3)
    [b.stroke([(x - 0.03, y), (x + 0.03, y)], 0.010, g(0.45), 0) or b.stroke([(x, y - 0.03), (x, y + 0.03)], 0.010, g(0.45), 0) for x, y in r.uniform(0, 2.5, (12, 2))]; return b


def deck(px):
    """A stage floor of wide boards, 2.5 m, with tape marks and bolts."""
    b = Tile(2.5, px, g(0.90), 64); r = np.random.default_rng(64)
    for i in range(4):
        y = i * 0.625; b.fill(R(-0.1, y, 2.6, y + 0.625), g((0.95, 0.86, 0.92, 0.82)[i]), 0); b.stroke([(-0.1, y), (2.6, y)], 0.020, BLACK, 0.2); u = (0.5, 1.7, 1.1, 2.2)[i]; b.stroke([(u, y), (u, y + 0.625)], 0.018, BLACK, 0); [b.disc(u + e * 0.07, y + v, 0.018, BLACK, 0) for e in (-1, 1) for v in (0.12, 0.50)]
        [b.stroke([(q, y + v), (q + 0.5, y + v + 0.02), (q + 0.9, y + v)], [0.004, 0.012, 0.004], g(0.62), 0.3) for q, v in zip(r.uniform(0, 2, 2), r.uniform(0.15, 0.5, 2))]
    return b


def city(px):
    """House fronts far below at night, 12 m: columns of windows, a stair full of light, a few people awake. Shines by itself."""
    b = Tile(12.0, px, "#191650", 71); r = np.random.default_rng(74); n, s = 5, 2.4
    for i in range(n):
        x = i * s; stair = i == 3; b.fill(R(x + 0.04, -1, x + s - 0.04, 13), ("#1d1a5a", "#17144a")[i % 2], 0)
        for j in range(n):
            y = j * s; u = r.random()
            if stair:
                b.fill(R(x + 0.75, y + 0.30, x + 1.65, y + 2.10), ("#ffb04a", "#e8843a")[j % 2], 0.10); b.stroke([(x + 0.75, y + 0.5), (x + 1.65, y + 1.9)], 0.10, BLACK, 0); continue
            c = "#ffd98a" if u < 0.17 else "#ff9a4a" if u < 0.26 else "#7fd0ff" if u < 0.32 else "#ff7ab8" if u < 0.35 else "#2a2570" if u < 0.70 else "#110f34"; [b.fill(R(x + v, y + 0.55, x + v + 0.80, y + 1.85), c, 0.09) for v in (0.32, 1.28)]
            if u < 0.26:
                b.fill(R(x + 0.32, y + 0.55, x + 1.12, y + 0.95), "#a8502a", 0)
            if u < 0.05:
                b.disc(x + 1.68, y + 1.25, 0.16, BLACK, 0); b.stroke([(x + 1.68, y + 1.1), (x + 1.68, y + 0.6)], 0.34, BLACK, 0)
    [b.stroke([(-1, v), (13, v)], 0.14, "#0c0a28", 0.1) for v in (0.0, 7.2)]; return b


SURFACES = {"tar": (tar, 2.5, 1024), "corru": (corru, 1.25, 512), "snow": (snow, 2.5, 512), "deck": (deck, 2.5, 512), "city": (city, 12.0, 512), "brick": (pp.brick, 2.5, 512), "tin": (pp.tin, 2.5, 512)}


# =============================================================================================== billboards, 4 x 2, shining
def rays(b, w, h, c, d, n=18, x=None, y=None):
    b.fill(R(-1, -1, w + 1, h + 1), c, 0); b.rays(w / 2 if x is None else x, h / 2 if y is None else y, n, 0.0, 9.0, d)


def worn(b, w, h, seed):
    """A corner that came loose, paper lanes, drips of the night."""
    r = np.random.default_rng(seed); [b.stroke([(x, -0.1), (x + 0.01, h + 0.1)], 0.012, "#00000a", 0.2) for x in (w / 4, w / 2, w * 3 / 4)]; q = r.uniform(0.28, 0.42); b.fill([(w - q, -0.1), (w + 0.1, q), (w + 0.1, -0.1)], "#8a7a90", 0); b.fill([(w - q, -0.02), (w + 0.02, q), (w - q * 0.75, q * 0.78)], PAPER, 0.03); frame(b, w, h, 0.05)


@pic("ad_shush")
def _ad_shush(b, w, h):
    """They want you quiet: a mouth with a zipper. Somebody opened it a little."""
    rays(b, w, h, "#ff7ab0", "#ff5a9a", 20); up = smooth([(0.45, 0.98), (1.10, 1.52), (1.70, 1.66), (2.0, 1.52), (2.3, 1.66), (2.90, 1.52), (3.55, 0.98), (2.9, 1.10), (2.0, 1.06), (1.1, 1.10)], 8); lo = smooth([(0.45, 0.98), (1.1, 0.92), (2.0, 0.84), (2.9, 0.92), (3.55, 0.98), (2.95, 0.46), (2.0, 0.22), (1.05, 0.46)], 8)
    b.fill(lo, "#e0203a", 0.06, shade=("#8a1030", 270, 0.6, 0.07)); b.fill(up, "#e8283f", 0.06, shade=("#a01434", 90, 0.4, 0.07)); b.fill(smooth([(1.3, 0.50), (2.0, 0.38), (2.6, 0.50), (2.0, 0.46)], 6), "#ff9aa8", 0)
    b.fill(smooth([(2.45, 1.00), (3.0, 1.12), (3.42, 0.98), (3.0, 0.82)], 6), "#2a0a1e", 0.04); [b.fill(R(2.62 + 0.17 * i, 0.98, 2.76 + 0.17 * i, 1.09), PAPER, 0.02) for i in range(4)]
    b.stroke([(0.50, 0.98), (1.5, 1.0), (2.5, 0.99)], 0.13, "#2c2742", 0); [b.fill(R(0.56 + 0.12 * i, 0.985 if i % 2 else 0.90, 0.64 + 0.12 * i, 1.075 if i % 2 else 0.995), "#ffd86a", 0.012) for i in range(16)]; b.fill([(2.42, 0.90), (2.64, 0.90), (2.64, 1.10), (2.42, 1.10)], GOLD, 0.035); b.limb([(2.60, 0.96), (2.86, 0.74), (3.02, 0.50)], [0.10, 0.13, 0.20], GOLD, 0.035); b.disc(3.03, 0.47, 0.045, BLACK, 0)
    [b.stroke(oval(3.48, 1.10, q, None, 0, 12, 10, 70), 0.055, PAPER, 0.1) for q in (0.18, 0.32)]; worn(b, w, h, 1)


@pic("ad_cat")
def _ad_cat(b, w, h):
    """The cat that hears nothing but music."""
    rays(b, w, h, "#ffcf3a", "#ffb62a", 22, 2.0, 0.7); c, d = "#3a3470", "#241f52"; b.fill(smooth([(1.02, -0.2), (0.98, 0.70), (1.30, 1.22), (2.0, 1.36), (2.70, 1.22), (3.02, 0.70), (2.98, -0.2)], 8), c, 0.06, shade=(d, 300, 0.6, 0.07)); [b.fill([(2 + s * 0.42, 1.24), (2 + s * 0.98, 1.72), (2 + s * 0.98, 0.98)], c, 0.06) or b.fill([(2 + s * 0.62, 1.26), (2 + s * 0.88, 1.50), (2 + s * 0.88, 1.12)], "#ff8ab0", 0.03) for s in (-1, 1)]
    b.stroke(oval(2.0, 0.92, 1.08, 0.80, 0, 40, 12, 168), 0.24, BLACK, 0); b.stroke(oval(2.0, 0.92, 1.08, 0.80, 0, 40, 12, 168), 0.15, "#ff4a6a", 0)
    for s in (-1, 1):
        b.disc(2 + s * 1.06, 0.80, 0.30, "#ff4a6a", 0.06, ry=0.42); b.disc(2 + s * 1.10, 0.80, 0.16, PAPER, 0.04, ry=0.26); b.stroke(oval(2 + s * 0.42, 0.80, 0.22, 0.15, 0, 16, 200, 340), 0.07, PAPER, 0.1); [b.stroke([(2 + s * 0.26, 0.42 + 0.05 * q), (2 + s * 0.82, 0.34 + 0.12 * q)], [0.03, 0.01], PAPER, 0.1) for q in range(3)]
    b.fill([(1.90, 0.60), (2.10, 0.60), (2.0, 0.50)], "#ff8ab0", 0.03); b.stroke([(1.78, 0.38), (1.88, 0.32), (2.0, 0.42), (2.12, 0.32), (2.22, 0.38)], 0.045, PAPER, 0.1)
    for x, y, q, k in ((0.42, 1.30, 0.13, "#ff4a6a"), (0.34, 0.46, 0.10, SEA), (3.50, 1.42, 0.12, SEA), (3.62, 0.62, 0.13, "#ff4a6a")):
        b.disc(x, y, q, k, 0.04, ry=q * 0.78, turn=20); b.stroke([(x + q * 0.9, y), (x + q * 0.9, y + q * 3.6), (x + q * 2.2, y + q * 2.8)], [0.06, 0.06, 0.03], BLACK, 0)
    worn(b, w, h, 2)


@pic("ad_shoe")
def _ad_shoe(b, w, h):
    """A shoe that does not need the street."""
    rays(b, w, h, "#38c4e8", "#25a8d8", 20, 0.4, 0.2); [b.fill(smooth([(x - 0.4, y), (x - 0.2, y + 0.16), (x, y + 0.12), (x + 0.2, y + 0.20), (x + 0.45, y)], 5), PAPER, 0.03) for x, y in ((0.55, 0.28), (3.40, 0.34), (3.0, 1.70))]
    P = lambda q, r=8: smooth([(2.05 + (x - 2.05) * math.cos(0.20) - (y - 0.9) * math.sin(0.20), 0.9 + (x - 2.05) * math.sin(0.20) + (y - 0.9) * math.cos(0.20)) for x, y in q], r)               # noqa: E731
    b.fill(P([(0.98, 0.52), (1.6, 0.50), (2.4, 0.50), (3.05, 0.52), (3.28, 0.66), (3.20, 0.80), (2.4, 0.80), (1.6, 0.80), (0.98, 0.80), (0.88, 0.66)]), PAPER, 0.06); b.fill(P([(1.02, 0.78), (1.00, 1.36), (1.22, 1.46), (1.62, 1.40), (1.98, 1.16), (2.60, 1.02), (3.02, 0.98), (3.22, 0.84), (3.16, 0.76), (2.6, 0.76), (2.0, 0.76), (1.5, 0.76)]), "#ff4a3a", 0.06, shade=("#b01a3a", 270, 0.5, 0.07)); b.fill(P([(2.70, 0.78), (2.74, 0.97), (3.00, 0.97), (3.20, 0.86), (3.18, 0.78), (2.95, 0.77)]), PAPER, 0.045)
    b.fill(P([(1.02, 0.80), (1.00, 1.30), (1.24, 1.36), (1.30, 0.80)]), "#ffcf3a", 0.045); [b.stroke(P([(1.62 + 0.19 * i, 1.20 - 0.075 * i), (1.80 + 0.19 * i, 1.32 - 0.085 * i)], 3)[:4], 0.07, PAPER, 0) for i in range(4)]
    for i, (a, l) in enumerate(((150, 1.10), (132, 1.00), (114, 0.82))):         # the wing
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); x, y = 1.42 + 0.05 * i, 0.98 + 0.03 * i; b.fill(smooth([(x, y), (x + l * 0.55 * c - 0.15 * s, y + l * 0.55 * s + 0.15 * c), (x + l * c, y + l * s), (x + l * 0.6 * c + 0.12 * s, y + l * 0.6 * s - 0.12 * c)], 7), PAPER, 0.05, shade=("#a8c8f0", a + 180, 0.5, 0.06))
    [b.stroke([(3.40, 0.98 + 0.2 * i), (3.80, 1.06 + 0.2 * i)], [0.06, 0.015], PAPER, 0.1) for i in range(3)]; worn(b, w, h, 3)


@pic("ad_grin")
def _ad_grin(b, w, h):
    """Teeth like a piano. One of them is out of tune."""
    rays(b, w, h, "#1fbfae", "#14a898", 24); m = smooth([(0.50, 1.40), (1.2, 1.24), (2.0, 1.20), (2.8, 1.24), (3.50, 1.40), (3.10, 0.62), (2.0, 0.26), (0.90, 0.62)], 9); b.fill(smooth([(0.36, 1.50), (1.2, 1.38), (2.0, 1.34), (2.8, 1.38), (3.64, 1.50), (3.22, 0.52), (2.0, 0.10), (0.78, 0.52)], 9), "#ff5a7a", 0.06, shade=("#c02a58", 270, 0.5, 0.07)); k = b.mask(m); b.fill(m, "#5a0f30", 0.05); old = b.clip; b.clip = k
    b.fill(smooth([(1.2, 0.30), (2.0, 0.64), (2.8, 0.30), (2.0, 0.05)], 7), "#ff8aa0", 0.04)
    for i in range(9):
        x = 0.62 + 0.31 * i; b.fill(R(x, 0.92 - 0.10 * math.sin(math.pi * i / 8), x + 0.30, 1.6), "#2a2542" if i == 6 else PAPER, 0.035)
    [b.fill(R(0.84 + 0.31 * i, 1.10, 1.02 + 0.31 * i, 1.7), "#1a1630", 0.02) for i in (0, 1, 3, 4, 7)]; b.clip = old; b.stroke(np.concatenate([m, m[:1]]), 0.06, BLACK, 0.2)
    for x, y, q in ((3.02, 1.62, 0.20), (0.86, 0.30, 0.15), (3.56, 0.50, 0.13)):
        b.fill([(x + (q if i % 2 == 0 else q * 0.30) * math.sin(i * math.pi / 4), y + (q if i % 2 == 0 else q * 0.30) * math.cos(i * math.pi / 4)) for i in range(8)], PAPER, 0.03)
    worn(b, w, h, 4)


@pic("ad_soda")
def _ad_soda(b, w, h):
    """The can that sings when you open it."""
    rays(b, w, h, "#7a3fe0", "#6a2fd0", 20, 2.0, 0.6); r = np.random.default_rng(5); [b.disc(x, y, q, "#b88aff", 0.025) for x, y, q in zip(r.uniform(0.2, 3.8, 22), r.uniform(0.15, 1.8, 22), r.uniform(0.03, 0.10, 22))]
    b.stroke(oval(2.0, 1.02, 0.84, 0.86, 0, 40, 12, 168), 0.20, BLACK, 0); b.stroke(oval(2.0, 1.02, 0.84, 0.86, 0, 40, 12, 168), 0.11, "#38e0f0", 0); b.fill([(1.45, 0.24), (1.50, 0.16), (2.50, 0.16), (2.55, 0.24), (2.55, 1.46), (2.42, 1.60), (1.58, 1.60), (1.45, 1.46)], "#ff4a8a", 0.06, shade=("#b01a68", 0, 0.45, 0.07)); b.fill(R(1.45, 0.52, 2.55, 1.18), "#ffe14a", 0.045); b.disc(2.0, 0.85, 0.25, "#ff4a8a", 0.045); b.fill([(1.93, 0.72), (1.93, 0.99), (2.16, 0.855)], PAPER, 0.03); b.fill(oval(2.0, 1.60, 0.44, 0.09), "#d8d2e8", 0.045); b.fill(R(1.56, 0.28, 1.64, 1.44), "#ffb0d0", 0)
    b.stroke([(2.12, 1.60), (2.22, 1.90), (2.52, 1.94)], 0.13, BLACK, 0); b.stroke([(2.12, 1.60), (2.22, 1.90), (2.52, 1.94)], 0.08, "#38e0f0", 0)
    for s in (-1, 1):
        b.fill(smooth([(2 + s * 0.60, 1.20), (2 + s * 0.86, 1.26), (2 + s * 0.98, 0.88), (2 + s * 0.86, 0.50), (2 + s * 0.60, 0.56)], 6), "#38e0f0", 0.05); [b.stroke(oval(2 + s * 1.05, 0.88, q, None, 0, 14, -45 if s > 0 else 135, 45 if s > 0 else 225), [0.03, 0.09, 0.03], PAPER, 0.1) for q in (0.28, 0.52, 0.76)]
    worn(b, w, h, 5)


@pic("ad_climb")
def _ad_climb(b, w, h):
    """Yellow means: hold on to me. Hand over hand, up."""
    rays(b, w, h, "#2a3aa0", "#23318c", 20, 2.0, 0.0); [b.fill(quad(x - 0.20, y - 0.07, x + 0.20, y + 0.07, b.R, 0.015), GRAB, 0.045) for x, y in ()]
    [b.fill(quad(x - 0.38, y - 0.08, x + 0.38, y + 0.08, b.R, 0.015), GRAB, 0.05) for x, y in ((0.62, 0.30), (1.12, 0.86), (0.66, 1.46), (3.34, 0.34), (2.86, 0.92), (3.34, 1.50))]; hand(b, 1.12, 0.74, 0.24, 0, 1, cuff="#ff4a6a"); hand(b, 0.66, 1.26, 0.24, 0, -1, cuff="#ff4a6a"); hand(b, 2.86, 0.80, 0.24, 0, -1, cuff="#38e0f0"); hand(b, 3.34, 1.32, 0.24, 0, 1, cuff="#38e0f0")
    for y in (0.22, 0.78):
        b.fill([(1.72, y), (2.0, y + 0.30), (2.28, y), (2.28, y + 0.34), (2.0, y + 0.66), (1.72, y + 0.34)], PAPER, 0.05)
    b.disc(2.0, 1.66, 0.17, GRAB, 0.045); [b.stroke([(2 + 0.22 * math.cos(a), 1.66 + 0.22 * math.sin(a)), (2 + 0.30 * math.cos(a), 1.66 + 0.30 * math.sin(a))], 0.04, GRAB, 0) for a in np.arange(8) * math.pi / 4]; worn(b, w, h, 6)


@pic("ad_pigeon")
def _ad_pigeon(b, w, h):
    """The oldest airline of the city."""
    rays(b, w, h, "#ff9a4a", "#ff8436", 22, 2.6, 0.6); c = "#8a9ad0"; b.fill(smooth([(0.70, 0.30), (1.10, 0.92), (1.80, 1.12), (2.34, 1.00), (2.46, 0.50), (1.90, 0.20), (1.2, 0.18)], 8), c, 0.06, shade=("#4a5aa0", 280, 0.5, 0.07)); b.fill(smooth([(0.76, 0.34), (0.18, 0.40), (0.14, 0.64), (0.98, 0.74)], 5), "#4a5aa0", 0.05)
    b.fill(smooth([(1.96, 0.94), (2.04, 1.44), (2.42, 1.74), (2.84, 1.54), (2.84, 1.16), (2.44, 0.70)], 8), "#4fb89a", 0.06, shade=("#6a4ac0", 270, 0.5, 0.06)); b.fill(smooth([(2.10, 1.40), (2.40, 1.78), (2.82, 1.60), (2.90, 1.24), (2.44, 1.24)], 7), "#8a4a2a", 0.05); b.fill([(2.86, 1.34), (3.24, 1.18), (2.84, 1.10)], GOLD, 0.045)
    b.stroke([(2.10, 1.36), (2.90, 1.40)], 0.09, BLACK, 0); b.disc(2.62, 1.38, 0.20, "#d8d2e8", 0.05); b.disc(2.62, 1.38, 0.13, "#38e0f0", 0.03); b.disc(2.66, 1.40, 0.05, BLACK, 0); b.fill([(2.02, 1.02), (2.60, 0.92), (2.50, 0.78), (1.98, 0.86)], WEAK, 0.045); b.fill(smooth([(2.00, 0.94), (1.50, 1.16), (0.96, 1.62), (1.30, 1.54), (1.10, 1.80), (1.66, 1.42), (2.02, 1.04)], 5), WEAK, 0.045)
    b.fill(smooth([(1.12, 0.60), (1.70, 0.90), (2.10, 0.74), (1.80, 0.42), (1.30, 0.36)], 7), "#6a7ac0", 0.05); [b.stroke([(3.36, 0.42 + 0.36 * i), (3.84, 0.42 + 0.36 * i)], [0.07, 0.02], PAPER, 0.1) for i in range(4)]; worn(b, w, h, 7)


@pic("ad_radio")
def _ad_radio(b, w, h):
    """The tower at the top of the town, and who listens."""
    rays(b, w, h, "#ff4a5a", "#e8344a", 26, 2.0, 1.36); b.fill([(-0.1, -0.1), (4.1, -0.1), (4.1, 0.42), (3.6, 0.52), (3.0, 0.40), (2.0, 0.56), (1.0, 0.40), (0.4, 0.54), (-0.1, 0.42)], "#1d1a5a", 0.05); [b.fill(R(x, 0.10, x + 0.12, 0.24), GOLD, 0.02) for x in np.arange(0.2, 3.9, 0.31)]
    [b.stroke([(2 - 0.44 + 0.0, 0.40), (2 - 0.07, 1.36)], 0.09, BLACK, 0), b.stroke([(2 + 0.44, 0.40), (2 + 0.07, 1.36)], 0.09, BLACK, 0)]; [b.stroke([(2 - s * (0.44 - 0.092 * i), 0.40 + 0.24 * i), (2 + s * (0.44 - 0.092 * (i + 1)), 0.40 + 0.24 * (i + 1))], 0.05, BLACK, 0) for i in range(4) for s in (-1, 1)]; b.disc(2.0, 1.42, 0.13, GRAB, 0.05)
    [b.stroke(oval(2.0, 1.42, q, None, 0, 18, a - 34, a + 34), [0.03, 0.10, 0.03], PAPER, 0.1) for q in (0.36, 0.66, 0.96, 1.26) for a in (0, 180)]; worn(b, w, h, 8)


# =============================================================================================== pictures in the light of the room
@pic("tank")
def _tank(b, w, h):
    """The side of an old water tank, once round it: staves, iron bands, rust, a patch. 4 x 2."""
    r = np.random.default_rng(31); n = 28; s = w / n
    for i in range(n):
        b.fill(R(i * s, -0.1, (i + 1) * s, h + 0.1), ("#c07848", "#ac6840", "#b87044", "#a05c38")[int(r.integers(0, 4))], 0); b.stroke([(i * s, -0.1), (i * s, h + 0.1)], 0.018, BLACK, 0.2); [b.stroke([(i * s + s * r.uniform(0.3, 0.7), y), (i * s + s * r.uniform(0.3, 0.7), y + r.uniform(0.15, 0.4))], [0.004, 0.012, 0.004], "#6a3424", 0.2) for y in r.uniform(0, 1.7, 2)]
    b.dots(lambda x, y: np.clip(0.75 - y / h * 1.1, 0, 0.8), "#6a3040", 0.06)
    for y in (0.16, 0.60, 1.04, 1.48, 1.86):
        b.fill(R(-0.1, y - 0.045, w + 0.1, y + 0.045), "#5a5670", 0.022); [b.disc(x, y, 0.018, "#c8c4e0", 0) for x in np.arange(0.1, w, 0.25)]
    for x, y in ((0.9, 1.0), (2.7, 0.56)):
        b.fill(quad(x, y - 0.17, x + 0.36, y + 0.17, r, 0.02), "#9ab0c8", 0.028); [b.disc(x + u, y + v, 0.018, BLACK, 0) for u in (0.05, 0.31) for v in (-0.11, 0.11)]
    b.stroke([(1.72, 1.02), (1.73, 0.6), (1.71, -0.1)], [0.03, 0.09, 0.14], "#4fb0d8", 0.2); b.disc(1.72, 1.04, 0.05, BLACK, 0)


@pic("loft")
def _loft(b, w, h):
    """A pigeon loft: six doors, and who looks out of them. 2 x 2."""
    b.fill(R(-1, -1, w + 1, h + 1), "#5aa07a", 0); [b.stroke([(-0.1, y), (2.1, y)], 0.014, "#2a5a48", 0.2) for y in np.arange(0.12, 2, 0.13)]
    for i in range(3):
        for j in range(2):
            x, y = 0.36 + 0.64 * i, 0.30 + 0.92 * j; b.fill([(x - 0.22, y), (x + 0.22, y), (x + 0.22, y + 0.42), (x, y + 0.60), (x - 0.22, y + 0.42)], "#1c1838", 0.04); b.fill(R(x - 0.27, y - 0.08, x + 0.27, y), "#d8a867", 0.028); q = (i * 2 + j) % 4
            if q != 1:                                                       # a pigeon, round and suspicious
                c = ("#9aa8d8", "", "#c8b0a0", "#7a8ac0")[q]; b.fill(smooth([(x - 0.17, y + 0.02), (x - 0.15, y + 0.24), (x - 0.03, y + 0.42), (x + 0.10, y + 0.38), (x + 0.16, y + 0.02)], 6), c, 0.028); s = (-1, 1)[(i + j) % 2]; b.disc(x + s * 0.03, y + 0.30, 0.050, "#ff9a3a", 0.014); b.disc(x + s * 0.04, y + 0.30, 0.020, BLACK, 0); b.fill([(x + s * 0.08, y + 0.28), (x + s * 0.20, y + 0.23), (x + s * 0.08, y + 0.20)], GOLD, 0.016)
    b.dots(lambda x, y: np.clip(0.5 - y, 0, 0.5), "#1f4a44", 0.06); frame(b, w, h, 0.05)


@pic("cone")
def _cone(b, w, h):
    """A loudspeaker, straight into its throat. 2 x 2."""
    b.fill(R(-1, -1, w + 1, h + 1), "#4a4478", 0); b.dots(lambda x, y: np.clip(0.8 - y * 0.6, 0, 0.7), "#2a2650", 0.06)
    for q, c in ((0.90, "#16122e"), (0.83, "#8a84c0"), (0.76, "#1c1838"), (0.70, "#5a548e"), (0.52, "#3a3568"), (0.30, "#1c1838"), (0.24, "#ff5fa8")):
        b.disc(1.0, 1.0, q, c, 0.02)
    b.fill(oval(0.90, 1.12, 0.09, 0.055, 30), "#ffd0e6", 0); [b.stroke(oval(1, 1, q, None, 0, 14, 100, 160), [0.01, 0.04, 0.01], "#c0b8f0", 0) for q in (0.60, 0.80)]; [b.disc(1 + 0.865 * math.cos(a), 1 + 0.865 * math.sin(a), 0.03, "#e0daf8", 0) for a in np.arange(8) * math.pi / 4 + 0.4]; [b.disc(x, y, 0.05, "#e0daf8", 0.02) for x in (0.10, 1.90) for y in (0.10, 1.90)]; frame(b, w, h, 0.035)


@pic("dish")
def _dish(b, w, h):
    """The inside of a big dish: panels, bolts, a stain of rain. 2 x 2, used round."""
    b.fill(R(-1, -1, w + 1, h + 1), "#e8eef8", 0); [b.disc(1, 1, q, c, 0.022) for q, c in ((0.98, "#dfe8f6"), (0.68, "#cddbf2"), (0.36, "#b8cbec"))]; [b.stroke([(1 + 0.12 * math.cos(a), 1 + 0.12 * math.sin(a)), (1 + math.cos(a), 1 + math.sin(a))], 0.018, BLACK, 0.1) for a in np.arange(12) * math.pi / 6]
    b.dots(lambda x, y: np.clip(1.0 - np.hypot(x - 1.5, y - 1.5) * 0.0 - (x + y) * 0.45, 0, 0.7), "#7f9ad0", 0.055); [b.disc(1 + q * math.cos(a), 1 + q * math.sin(a), 0.014, BLACK, 0) for q in (0.40, 0.72) for a in np.arange(24) * math.pi / 12 + 0.06]; b.disc(1, 1, 0.12, "#ff5a4a", 0.03)


@pic("snowfan")
def _snowfan(b, w, h):
    """The mouth of a snow cannon: a propeller behind bars, frost on its lips. 2 x 2."""
    b.fill(R(-1, -1, w + 1, h + 1), "#e8f4ff", 0); b.disc(1, 1, 0.94, "#ff7a2a", 0.05); b.disc(1, 1, 0.78, "#141230", 0.04)
    for a in np.arange(5) * 72:
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); b.fill([(1 + x * c - y * s, 1 + x * s + y * c) for x, y in smooth([(0.10, -0.06), (0.45, -0.16), (0.72, 0.02), (0.60, 0.20), (0.12, 0.08)], 5)], "#5a78c8", 0.025)
    [b.stroke(np.concatenate([oval(1, 1, q), oval(1, 1, q)[:1]]), 0.026, "#e8f4ff", 0) for q in (0.36, 0.58)]; b.disc(1, 1, 0.15, WEAK, 0.03); r = np.random.default_rng(4)
    [b.fill([(1 + 0.86 * math.cos(a - 0.08), 1 + 0.86 * math.sin(a - 0.08)), (1 + 0.86 * math.cos(a + 0.08), 1 + 0.86 * math.sin(a + 0.08)), (1 + 0.86 * math.cos(a), 1 + 0.86 * math.sin(a) - r.uniform(0.2, 0.42))], "#e8f8ff", 0.018) for a in np.radians(np.arange(20, 170, 13))]


@pic("meter")
def _meter(b, w, h, q=0):
    """A transmitter panel: needles, knobs, lamps. 2 x 1."""
    b.fill(R(-1, -1, w + 1, h + 1), ("#3f6a8a", "#7a4a8a")[q], 0); r = np.random.default_rng(8 + q)
    for i in range(3):
        x = 0.36 + 0.64 * i; b.fill(R(x - 0.26, 0.46, x + 0.26, 0.88), PAPER, 0.03); b.stroke(oval(x, 0.50, 0.20, 0.26, 0, 14, 30, 150), 0.02, BLACK, 0); a = r.uniform(0.7, 2.4); b.stroke([(x, 0.50), (x + 0.22 * math.cos(a), 0.50 + 0.28 * math.sin(a))], 0.022, WEAK, 0); b.fill([(x + 0.10, 0.68), (x + 0.22, 0.60), (x + 0.22, 0.72)], WEAK, 0)
    for i in range(7):
        x = 0.20 + 0.265 * i
        b.disc(x, 0.22, 0.085, ("#ffd21e", "#2c2742", "#2c2742", "#ff5a4a", "#2c2742", "#5af0b0", "#2c2742")[(i + 2 * q) % 7], 0.026); b.stroke([(x, 0.22), (x + 0.06 * math.cos(i * 1.7), 0.22 + 0.06 * math.sin(i * 1.7))], 0.02, PAPER, 0)
    frame(b, w, h, 0.03)


@pic("vent4")
def _vent4(b, w, h):
    """The cowl of a roof fan. 1 x 1."""
    b.fill(R(-1, -1, w + 1, h + 1), "#aab4d0", 0); [b.fill([(0.08, y), (0.92, y), (0.92, y + 0.06), (0.08, y + 0.10)], "#2c2a52", 0.012) for y in np.arange(0.10, 0.86, 0.135)]; [b.disc(x, y, 0.022, BLACK, 0) for x in (0.05, 0.95) for y in (0.05, 0.95)]; frame(b, w, h, 0.03)


@pic("coats")
def _coats(b, w, h):
    """What the coat check never gave back: coats, a tail, a tuba, a wing. 4 x 2."""
    b.fill(R(-1, -1, w + 1, h + 1), "#4a2f5a", 0); b.dots(lambda x, y: np.clip(0.9 - y / h, 0, 0.8), "#2a1838", 0.07); b.stroke([(-0.1, 1.74), (4.1, 1.74)], 0.09, BLACK, 0); b.stroke([(-0.1, 1.76), (4.1, 1.76)], 0.04, "#e6b02e", 0)
    for i, (c, d) in enumerate((("#ff5a4a", "#a81a3a"), ("#3fb0a0", "#1a6a70"), ("#ffc23a", "#c0701a"), ("#7a5ae0", "#4a2fa0"), ("#ff8ac0", "#c03a88"), ("#5a8ae0", "#2a4aa0"), ("#e8dcc8", "#a08a78"))):
        x = 0.30 + 0.565 * i; l = (1.25, 1.05, 1.35, 0.90, 1.20, 1.38, 1.0)[i]; b.stroke([(x, 1.76), (x, 1.62)], 0.03, "#e6b02e", 0); b.fill(smooth([(x - 0.06, 1.62), (x - 0.22, 1.50), (x - 0.25, 1.62 - l), (x, 1.58 - l), (x + 0.25, 1.62 - l), (x + 0.22, 1.50), (x + 0.06, 1.62)], 5), c, 0.035, shade=(d, 280, 0.6, 0.06)); b.stroke([(x, 1.58), (x + 0.01, 1.60 - l)], 0.022, BLACK, 0.1); [b.disc(x + 0.06, 1.42 - 0.2 * q, 0.022, PAPER, 0.01) for q in range(3)]; b.fill(quad(x - 0.17, 1.06, x - 0.04, 1.26, b.R, 0.01), PAPER, 0.018)
    [b.fill(smooth([(x - 0.20, 1.86), (x + 0.20, 1.86), (x + 0.12, 1.90), (x + 0.10, 2.04), (x - 0.10, 2.04), (x - 0.12, 1.90)], 4), c, 0.03) for x, c in ((0.6, "#ff5a4a"), (1.7, "#2c2742"), (2.9, "#3fb0a0"))]; frame(b, w, h, 0.05)


@pic("mural")
def _mural(b, w, h):
    """Paint on a roof wall: a tower blows its waves over the town. 4 x 2."""
    b.fill(R(-1, -1, w + 1, h + 1), "#2f3f9a", 0); [b.stroke(oval(2.9, 0.0, q, None, 0, 40, 0, 180), 0.17, c, 0.15) for q, c in ((2.75, "#4a5ac0"), (2.35, "#ff4a8a"), (1.95, "#ff9a3a"), (1.55, "#ffe14a"), (1.15, "#38d8c0"))]; b.fill([(2.55, -0.1), (2.84, 0.95), (2.96, 0.95), (3.25, -0.1)], PAPER, 0.05); [b.stroke([(2.60 + 0.075 * i, 0.24 * i), (3.13 - 0.075 * i, 0.24 * i + 0.22)], 0.04, BLACK, 0) for i in range(4)]; b.disc(2.9, 1.02, 0.12, WEAK, 0.04)
    for x, y, s in ((0.46, 1.36, 1), (0.95, 1.66, 0.8), (0.58, 0.62, 0.9), (3.62, 1.62, 0.8)):
        b.fill([(x - 0.30 * s, y + 0.15 * s), (x - 0.05 * s, y + 0.04 * s), (x + 0.10 * s, y + 0.22 * s), (x + 0.16 * s, y + 0.02 * s), (x + 0.30 * s, y - 0.02 * s), (x + 0.05 * s, y - 0.10 * s), (x - 0.22 * s, y - 0.06 * s)], PAPER, 0.03)
    b.dots(lambda x, y: np.clip(0.5 - y * 0.7, 0, 0.5), "#17205a", 0.07)


# =============================================================================================== painted backdrops, cut out, shining
def humps(seed, w, n, lo, hi, y, flat=0.75):
    """Discs along a line that repeats after w: x, y, r."""
    r = np.random.default_rng(seed); x = (np.arange(n) + r.uniform(-0.3, 0.3, n)) * w / n; q = r.uniform(lo, hi, n); return [(float(a), y + float(v), float(c)) for a, v, c in zip(x, r.uniform(-0.12, 0.12, n), q)]


def edge_of(D, w, sq=0.8, m=900):
    x = np.linspace(-0.1, w + 0.1, m); y = np.full(m, -9.0)
    for a, b_, r in D:
        for s in (-w, 0, w):
            u = np.abs(x - a - s); y = np.where(u < r, np.maximum(y, b_ + sq * np.sqrt(np.maximum(r * r - u * u, 0))), y)
    return x, y


@pic("bank")
def _bank(b, w, h, q=0):
    """A bank of clouds that goes on forever: 8 x 2. White at the top, violet below; the room tints it."""
    P = ((3, 13, 0.42, 0.72, 0.92), (5, 11, 0.34, 0.60, 0.62), (8, 10, 0.32, 0.55, 0.34)) if q == 0 else ((13, 9, 0.40, 0.66, 0.70), (15, 12, 0.28, 0.46, 0.44), (18, 11, 0.26, 0.42, 0.22)); C = (("#fffaf4", "#d8c4f0"), ("#fff2ea", "#c4aee8"), ("#f6e8f4", "#a48fd8"))
    for (seed, n, lo, hi, y), (c, d) in zip(P, C):
        D = humps(seed, w, n, lo, hi, y); x, e = edge_of(D, w); b.fill(np.concatenate([np.stack([x, e], 1), [(w + 0.1, -0.1), (-0.1, -0.1)]]), c, 0); b.stroke(np.stack([x, e], 1), 0.035, "#4a3a7a", 0.25); m = b.mask(np.concatenate([np.stack([x, e - 0.16], 1), [(w + 0.1, -0.1), (-0.1, -0.1)]])); old = b.clip; b.clip = m
        x2, e2 = edge_of([(a + 0.10, v - 0.20, r * 0.92) for a, v, r in D], w); b.fill(np.concatenate([np.stack([x2, e2], 1), [(w + 0.1, -0.1), (-0.1, -0.1)]]), d, 0); b.clip = old
        for a, v, r in D[::2]:
            [b.stroke(oval(a + s, v - 0.02, r * 0.62, r * 0.50, 0, 14, 50, 130), [0.008, 0.030, 0.008], "#8a74c0", 0) for s in (-w, 0, w)]
    b.fill([(-0.1, -0.1), (w + 0.1, -0.1), (w + 0.1, 0.10), (-0.1, 0.10)], "#8a74c4", 0)


@pic("skyline")
def _skyline(b, w, h):
    """The town at night from far away, 8 x 2, goes on forever: houses, tanks, stairs of light."""
    r = np.random.default_rng(21)
    for lay, (c, lo, hi, share) in enumerate((("#3a2f86", 1.05, 1.80, 0.20), ("#2a2470", 0.60, 1.35, 0.34), ("#1b1750", 0.25, 0.85, 0.42))):
        x = 0.0
        while x < w - 0.05:
            d = min(r.uniform(0.24, 0.52), w - x); d = w - x if w - x - d < 0.2 else d; t = r.uniform(lo, hi); u = r.random(); b.fill(R(x + 0.005, -0.1, x + d - 0.005, t), c, 0.018, ink="#0f0c34")
            if u < 0.18:
                b.stroke([(x + d / 2, t), (x + d / 2, t + 0.22)], 0.020, "#0f0c34", 0); b.disc(x + d / 2, min(t + 0.22, 1.94), 0.022, WEAK, 0)
            elif u < 0.34:
                [b.stroke([(x + d * e, t), (x + d * e, t + 0.07)], 0.016, "#0f0c34", 0) for e in (0.36, 0.64)]; b.fill([(x + d * 0.3, t + 0.05), (x + d * 0.7, t + 0.05), (x + d * 0.7, t + 0.14), (x + d * 0.5, t + 0.19), (x + d * 0.3, t + 0.14)], "#0f0c34", 0)
            elif u < 0.5:
                b.fill(R(x + d * 0.25, t, x + d * 0.75, t + 0.08), c, 0.018, ink="#0f0c34")
            nx, s = int(d / 0.075), d / max(int(d / 0.075), 1)
            for i in range(nx):
                for y in np.arange(0.06, t - 0.08, 0.10):
                    if r.random() < share * 0.8:
                        b.fill(R(x + i * s + s * 0.24, y, x + i * s + s * 0.76, y + 0.050), ("#ffd98a", "#ffb04a", "#ff8a4a", "#8fd8ff", "#ff7ab8")[int(r.choice(5, p=(0.42, 0.26, 0.16, 0.11, 0.05)))], 0)
            x += d


@pic("moon")
def _moon(b, w, h):
    """The moon pushed its sleeping mask up: too loud. 2 x 2."""
    b.disc(1, 0.96, 0.84, "#fff0b8", 0.05, shade=("#f0b050", 300, 0.55, 0.06)); [b.disc(x, y, q, "#f2cc7a", 0.022) for x, y, q in ((0.55, 0.62, 0.12), (1.52, 0.52, 0.09), (1.42, 0.82, 0.06), (0.42, 0.98, 0.07))]; b.eye(0.74, 1.02, 0.16, "#6a8af0", (0.4, -0.7), 0.30, lidc="#e8bc68"); b.stroke(oval(1.24, 1.02, 0.16, 0.10, 0, 14, 190, 350), 0.05, BLACK, 0.1); b.stroke([(0.86, 0.62), (1.02, 0.66), (1.20, 0.60)], 0.05, BLACK, 0.1)
    b.fill(smooth([(0.30, 1.42), (0.62, 1.52), (1.0, 1.44), (1.38, 1.52), (1.70, 1.40), (1.60, 1.24), (1.30, 1.22), (1.0, 1.32), (0.70, 1.22), (0.40, 1.26)], 6), "#7a4ae0", 0.045); [b.stroke(oval(1 + s * 0.36, 1.38, 0.17, 0.09, 0, 12, 200, 340), 0.03, "#d8c0ff", 0) for s in (-1, 1)]


@pic("sun")
def _sun(b, w, h):
    """The sun, half awake: rings of paper. 2 x 2."""
    b.fill([(1 + (0.98 if i % 2 == 0 else 0.80) * math.cos(i * math.pi / 24), 1 + (0.98 if i % 2 == 0 else 0.80) * math.sin(i * math.pi / 24)) for i in range(48)], "#ff9a4a", 0); [b.disc(1, 1, q, c, 0) for q, c in ((0.76, "#ffb84a"), (0.64, "#ffd45a"), (0.52, "#ffeb8a"), (0.40, "#fffbe0"))]


@pic("puff")
def _puff(b, w, h, q=0):
    """One small cloud, 2 x 1."""
    D = ((0.42, 0.40, 0.24), (0.80, 0.54, 0.32), (1.24, 0.48, 0.30), (1.60, 0.36, 0.20)) if q == 0 else ((0.40, 0.34, 0.20), (0.72, 0.40, 0.24), (1.10, 0.56, 0.34), (1.52, 0.42, 0.26)); x, e = edge_of(D, 50.0, 0.95); x = np.linspace(-0.1, 2.1, 300); y = np.full(300, 0.16)
    for a, v, r in D:
        u = np.abs(x - a); y = np.where(u < r, np.maximum(y, v + 0.95 * np.sqrt(np.maximum(r * r - u * u, 0))), y)
    i = np.flatnonzero(y > 0.17); a, z = i[0], i[-1]; P = np.concatenate([np.stack([x[a:z + 1], y[a:z + 1]], 1), smooth([(x[z], 0.20), (1.3, 0.10), (0.9, 0.16), (0.6, 0.09), (x[a], 0.20)], 6, False)]); b.fill(P, "#fffaf4", 0.035, ink="#4a3a7a"); m = b.mask(P); old = b.clip; b.clip = m; [b.disc(a_ + 0.05, v - 0.16, r * 0.94, "#d8c4f0", 0) for a_, v, r in D]; b.fill(R(-0.1, -0.1, 2.1, 0.2), "#b8a2e4", 0); b.clip = old; b.stroke(np.concatenate([P, P[:1]]), 0.035, "#4a3a7a", 0.2)


@pic("crowd")
def _crowd(b, w, h, q=0):
    """People on a roof, arms up, 2 x 1: dark shapes with the light behind them."""
    r = np.random.default_rng(40 + q)
    for row, (y, c, d) in enumerate(((0.42, "#b060c8", "#ffd0a0"), (0.28, "#7f42b4", "#ffa0c8"), (0.12, "#4f2f92", "#ff8ac0"))):
        for i in range(8):
            x = 0.14 + 0.246 * i + r.uniform(-0.04, 0.04) + 0.06 * (row % 2); t = y + r.uniform(-0.03, 0.05)
            for s in (-1, 1):
                if r.random() < 0.55:
                    a = r.uniform(0.05, 0.12); [b.stroke([(x + s * 0.06, t - 0.02), (x + s * (0.08 + a * 0.6), t + 0.16), (x + s * (0.05 + a), t + 0.34)], [0.07 + e, 0.06 + e, 0.05 + e], k, 0) for e, k in ((0.022, d), (0.0, c))]
            b.disc(x, t + 0.10, 0.075, d, 0); b.disc(x, t + 0.095, 0.064, c, 0); b.fill(smooth([(x - 0.13, -0.1), (x - 0.11, t), (x, t + 0.05), (x + 0.11, t), (x + 0.13, -0.1)], 5), c, 0); q = r.random(); q < 0.3 and b.fill(R(x - 0.07, t + 0.13, x + 0.07, t + 0.19), ("#ffd21e", "#38e0f0", "#ff5a7a")[int(q * 10)], 0)


@pic("birds")
def _birds(b, w, h):
    """Pigeons far away. 1 x 1."""
    [b.fill([(x - 0.13 * s, y + 0.09 * s), (x, y), (x + 0.13 * s, y + 0.10 * s), (x + 0.02 * s, y - 0.045 * s)], "#efe6ff", 0) for x, y, s in ((0.22, 0.72, 1), (0.46, 0.84, 0.8), (0.58, 0.60, 1.1), (0.82, 0.70, 0.9), (0.34, 0.40, 0.9), (0.72, 0.30, 0.8))]


@pic("balloon")
def _balloon(b, w, h):
    """A weather balloon with its little box. 1 x 1."""
    b.disc(0.5, 0.66, 0.27, "#fff0e0", 0.03, ry=0.29, shade=("#ff9ab8", 300, 0.5, 0.05)); b.fill([(0.45, 0.38), (0.55, 0.38), (0.5, 0.42)], "#ff9ab8", 0.02); b.stroke([(0.5, 0.38), (0.48, 0.26), (0.5, 0.18)], 0.018, BLACK, 0); b.fill(R(0.42, 0.06, 0.58, 0.18), WEAK, 0.024)


# =============================================================================================== decals
@pic("c_wet")
def _c_wet(b, w, h):
    """A puddle that shows the lights of the town, 2 x 1."""
    p = smooth([(0.10, 0.44), (0.40, 0.78), (0.90, 0.70), (1.40, 0.88), (1.86, 0.62), (1.72, 0.30), (1.20, 0.22), (0.80, 0.10), (0.34, 0.20)], 8); b.fill(p, "#2f3fa8", 0.02); m = b.mask(p); old = b.clip; b.clip = m; b.fill(smooth([(0.3, 0.5), (0.8, 0.62), (1.4, 0.74), (1.7, 0.56), (1.1, 0.42), (0.6, 0.34)], 6), "#5a78e0", 0); [b.stroke([(x, -0.1), (x + 0.03, 1.1)], t, c, 0.6) for x, t, c in ((0.62, 0.07, "#ffb04a"), (1.02, 0.04, "#ffd98a"), (1.46, 0.08, "#ff8a5a"))]; [b.stroke([(-0.1, y), (2.1, y + 0.02)], 0.035, "#2f3fa8", 0.3) for y in (0.32, 0.50, 0.66)]; b.clip = old


@pic("c_ring")
def _c_ring(b, w, h):
    """Stand here, look there: a yellow ring with an arrow, brushed on. 2 x 2."""
    b.stroke(oval(1, 1, 0.80, None, 0, 60, 108, 432), 0.13, GRAB, 0.25); b.fill([(1, 1.52), (1.34, 1.12), (1.13, 1.12), (1.13, 0.56), (0.87, 0.56), (0.87, 1.12), (0.66, 1.12)], GRAB, 0)


@pic("c_chev")
def _c_chev(b, w, h):
    """Arrows one behind the other: run. 2 x 1."""
    [b.fill([(x, 0.10), (x + 0.26, 0.10), (x + 0.56, 0.50), (x + 0.26, 0.90), (x, 0.90), (x + 0.30, 0.50)], GRAB, 0) for x in (0.10, 0.70, 1.30)]


@pic("c_bird")
def _c_bird(b, w, h):
    """What pigeons leave. 1 x 1."""
    r = np.random.default_rng(3); [b.disc(x, y, q, "#f4f0ff", 0) for x, y, q in zip(r.uniform(0.15, 0.85, 9), r.uniform(0.15, 0.85, 9), r.uniform(0.02, 0.075, 9))]; b.stroke([(0.4, 0.5), (0.46, 0.7)], 0.05, "#f4f0ff", 0.3)


@pic("c_ice")
def _c_ice(b, w, h):
    """Icicles, 2 x 1, hang from the upper edge."""
    r = np.random.default_rng(9); [b.fill([(x, 0.98), (x + 0.15, 0.98), (x + 0.085, 0.98 - q)], "#dff4ff", 0.022, ink="#4a6ab0") or b.stroke([(x + 0.05, 0.92), (x + 0.07, 0.98 - q * 0.6)], 0.02, "#ffffff", 0) for x, q in zip(np.arange(0.03, 1.85, 0.135), r.uniform(0.25, 0.86, 14))]


@pic("c_drift")
def _c_drift(b, w, h):
    """Snow blown against a foot, 2 x 1."""
    p = smooth([(0.04, 0.10), (0.30, 0.34), (0.70, 0.40), (1.10, 0.62), (1.55, 0.42), (1.96, 0.10), (1.2, 0.05), (0.6, 0.06)], 7); b.fill(p, "#f4fbff", 0.018, ink="#7a98d0"); m = b.mask(p); old = b.clip; b.clip = m; b.dots(lambda x, y: np.clip(0.45 - y, 0, 0.5), "#a8c4f0", 0.06); b.clip = old


SCREEN = {"ad_shush": (0, 0, 4, 2), "ad_cat": (4, 0, 4, 2), "ad_shoe": (0, 2, 4, 2), "ad_grin": (4, 2, 4, 2), "ad_soda": (0, 4, 4, 2), "ad_climb": (4, 4, 4, 2), "ad_pigeon": (0, 6, 4, 2), "ad_radio": (4, 6, 4, 2)}
PROPS = {"tank": (0, 0, 4, 2), "loft": (4, 0, 2, 2), "cone": (6, 0, 2, 2), "dish": (0, 2, 2, 2), "snowfan": (2, 2, 2, 2), "shelfstuff:0": (4, 2, 2, 1), "shelfstuff:1": (4, 3, 2, 1), "tourcase:0": (6, 2, 2, 1), "tourcase:1": (6, 3, 2, 1), "tourcase:2": "tourcase:0", "meter:0": (0, 4, 2, 1), "meter:1": (0, 5, 2, 1), **{"suitcase:%d" % i: (2 + i, 4, 1, 1) for i in range(3)}, **{"box:%d" % i: (2 + i, 5, 1, 1) for i in range(3)},
         "grille": (5, 4, 1, 1), "fan": (5, 5, 1, 1), "radio": (6, 4, 1, 1), "vent4": (6, 5, 1, 1), "canopy:0": (7, 4, 1, 1), "canopy:1": (7, 5, 1, 1), "canopy:2": "canopy:0", "coats": (0, 6, 4, 2), "mural": (4, 6, 4, 2)}
CUT = {"bank:0": (0, 0, 8, 2), "bank:1": (0, 2, 8, 2), "skyline": (0, 4, 8, 2), "moon": (0, 6, 2, 2), "sun": (2, 6, 2, 2), "puff:0": (4, 6, 2, 1), "puff:1": (4, 7, 2, 1), "crowd:0": (6, 6, 2, 1), "birds": (6, 7, 1, 1), "balloon": (7, 7, 1, 1)}
DECALS = {"g_crown": (0, 0, 2, 2), "g_mouth": (2, 0, 2, 2), "c_ring": (4, 0, 2, 2), "g_bolt": (6, 0, 1, 2), "g_hand": (7, 0, 1, 1), "g_note": (7, 1, 1, 1), "g_eyes": (0, 2, 2, 1), "g_arrow": (2, 2, 2, 1), "c_stripes": (4, 2, 2, 1), "c_chev": (6, 2, 2, 1), "c_wet": (0, 3, 2, 1), "c_ice": (2, 3, 2, 1), "c_drift": (4, 3, 2, 1), "c_bird": (6, 3, 1, 1), "tag": (7, 3, 1, 1), "drips:0": (0, 4, 2, 2), "splat:0": (2, 4, 1, 1), "splat:3": (3, 4, 1, 1), "c_oil": (2, 5, 1, 1), "c_eyes": (3, 5, 1, 1), "rows": 6}


def materials(k, surfaces):
    """surfaces: names from SURFACES or from pitkit_paint.SURFACES. Four picture sheets: props (lit), screen (billboards, shine), cut (backdrops, shine, cut out), decal (lit, cut out)."""
    me = sys.modules[__name__]; base = rev(ink, pp.st); all_ = dict(pp.SURFACES, **SURFACES); out = pp.out
    for n in surfaces:
        f, m, px = all_[n]; tg.GENERATORS["pit_" + n] = lambda size=px, seed=0, f=f, **_: out(f(size).array(0.0)); k.material(n, "pit_" + n, m, px, dict(rev=rev(f, Tile, quad) + base), **(dict(unshaded=True) if n == "city" else {}))
    tg.GENERATORS["pit_skin"] = lambda size=1024, seed=0, **_: out(k.frames.skin.paint()); k.material("trim", "pit_skin", 1.0, 1024, dict(rev=base)); k.material("cloth", "pit_skin", 1.0, 1024, dict(rev=base), cull="off", transparency="cutout", alpha_cutoff=0.5)
    src = rev(ink, pics) + rev(pp) + rev(*[f for n, f in inspect.getmembers(me, inspect.isfunction) if f.__module__ == __name__ and n not in ("materials", *SURFACES)]); k.cells_ = {}; cut = dict(transparency="cutout", alpha_cutoff=0.5)
    for key, lay, px, kw in (("props", PROPS, 2048, {}), ("screen", SCREEN, 2048, dict(unshaded=True)), ("cut", CUT, 2048, dict(unshaded=True, cull="off", **cut)), ("decal", DECALS, 1024, cut)):
        q = "pit4_" + key; f = pics.cutouts if key in ("decal", "cut") else pics.sheet; tg.GENERATORS[q] = lambda size=px, seed=0, f=f, lay=lay, **_: out(*f(lay, size)); k.material(key, q, 1.0, px, dict(rev=src, layout={a: list(c) if isinstance(c, tuple) else c for a, c in lay.items()}), **kw); c = pics.cells(lay, px)
        if key == "decal":
            k.decals = c
        else:
            k.cells_.update(c); k.sheet_of.update({n: key for n in c})
    k.material("glow", None, unshaded=True, cull="off", transparency="cutout", alpha_cutoff=0.5); k.material("beam", None, unshaded=True, cull="off", transparency="blend"); k.material("dark", None, unshaded=True, tint=(0.05, 0.035, 0.07, 1)); k.unlit |= {"city", "screen", "cut", "dark"}


if __name__ == "__main__":                                                   # look at the sheets: build_floor4_paint.py <folder>
    from PIL import Image
    to = sys.argv[1]; big = lambda a: Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))                                                        # noqa: E731
    for key, lay, px, f in (("props", PROPS, 1024, pics.sheet), ("screen", SCREEN, 1024, pics.sheet), ("cut", CUT, 1024, pics.cutouts), ("decal", DECALS, 1024, pics.cutouts)):
        if len(sys.argv) < 3 or key in sys.argv[2:]:
            o = f(lay, px); a = o[0] if len(o) == 1 else o[0] * o[1][..., None] + np.array([0.55, 0.45, 0.75]) * (1 - o[1][..., None]); big(a).save("%s/%s.png" % (to, key))
    if len(sys.argv) < 3 or "surf" in sys.argv[2:]:
        Image.fromarray(np.concatenate([np.asarray(big(f(512).array(0.0))) for f, _, _ in SURFACES.values()], 1)).save(to + "/surf.png")

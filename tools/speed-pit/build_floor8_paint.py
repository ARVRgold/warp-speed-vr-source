"""Floor 8, HEAVY MEDIEVAL: what the kingdom is painted with. Surfaces are nearly white (the room colors them); pictures carry their own colors.
Everything here is drawn by this file: castle stone, cobbles, coins, dragon scales, birch bark, books; banners without words, chord runes, a rose window like a record,
mountains, camps and forests as cut paper. Look at the sheets: build_floor8_paint.py <folder> [props screen cut decal surf]."""
import inspect
import math
import sys

import numpy as np

import build_floor5_paint as p5  # noqa: F401  (its pictures: cone, drumhead, crack, moss, drips)
import build_floor4_paint as p4  # noqa: F401
import pitkit_paint as pp
from build_floor5_paint import bg
from pitkit_paint import BLACK, BONE, Tile, g, oval, pic, pics, quad, rev, smooth, tg, R, ink

RED, GOLD, WINE, TEAL, LILAC, MOSS, PINK, NIGHT = "#d83048", "#f4b83c", "#7a1c48", "#1fa8a4", "#9a7ae0", "#4f9a4a", "#ff6ab0", "#241a48"
J = lambda *q: np.concatenate(q)                                             # noqa: E731


# =============================================================================================== surfaces, 2.5 m
def ashlar(px):
    """Castle stone: long blocks with a worn edge, a mason's mark here and there (a wave, a pick)."""
    b = Tile(2.5, px, g(0.16), 91); r = np.random.default_rng(91)
    for j in range(5):
        x = (0.0, 0.45, 0.20, 0.70, 0.35)[j]
        for i, w in enumerate((0.95, 0.65, 0.90)):
            y = j * 0.5; v = float(r.choice([0.80, 0.88, 0.95, 1.0])); q = quad(x + 0.016, y + 0.016, x + w - 0.016, y + 0.484, r, 0.012, 0.035); b.fill(q, g(v), 0, shade=(g(v * 0.70), -62, 0.42, 0.05)); b.stroke([(x + 0.07, y + 0.445), (x + w * 0.72, y + 0.45)], [0.022, 0.012], g(1.0), 0.3); b.stroke([(x + 0.045, y + 0.42), (x + 0.045, y + 0.16)], [0.018, 0.006], g(1.0), 0.3)
            if (i + 2 * j) % 5 == 1:
                b.stroke([(x + w * 0.62, y + 0.48), (x + w * 0.56, y + 0.34), (x + w * 0.64, y + 0.24), (x + w * 0.55, y + 0.10)], [0.022, 0.012, 0.004], g(0.16), 0.4)
            if (i + 3 * j) % 7 == 3:
                b.stroke([(x + w * 0.4 + 0.03 * t, y + 0.22 + 0.05 * math.sin(t * 1.4)) for t in range(9)], 0.016, g(0.48), 0.2)
            [b.disc(x + r.uniform(0.1, w - 0.1), y + r.uniform(0.08, 0.36), r.uniform(0.008, 0.018), g(0.55), 0) for _ in range(3)]; x += w
    return b


def cobble(px):
    """Round street stones laid in arcs."""
    b = Tile(2.5, px, g(0.56), 92); r = np.random.default_rng(92); n = 10
    for j in range(n):
        for i in range(n):
            x, y = (i + 0.5 * (j % 2)) * 0.25 + r.uniform(-0.012, 0.012), (j + 0.5) * 0.25 + 0.035 * math.sin(i * 2 * math.pi / 5); v = float(r.choice([0.72, 0.82, 0.90, 1.0], p=(0.2, 0.3, 0.3, 0.2))); q = oval(x, y, r.uniform(0.112, 0.122), r.uniform(0.104, 0.116), r.uniform(0, 90), 14) + r.uniform(-0.007, 0.007, (14, 2)); b.fill(q, g(v), 0, shade=(g(v * 0.68), -62, 0.42, 0.04)); b.stroke(oval(x, y, 0.076, 0.070, 0, 8, 80, 170), [0.004, 0.018, 0.004], g(1.0), 0.2)
    f = b.wave(6); b.dotted(lambda x, y: np.clip(f(x, y) * 1.4 - 0.85, 0, 0.5), g(0.45), 60); return b


def slabs(px):
    """Hall floor: big flags in four sizes, one of them split."""
    b = Tile(2.5, px, g(0.18), 93); r = np.random.default_rng(93)
    for k, (x, y, w, h) in enumerate(((0, 0, 1.25, 0.8), (1.25, 0, 1.25, 1.2), (0, 0.8, 0.6, 1.0), (0.6, 0.8, 0.65, 1.0), (1.25, 1.2, 0.75, 0.6), (2.0, 1.2, 0.5, 0.6), (0, 1.8, 0.9, 0.7), (0.9, 1.8, 1.0, 0.7), (1.9, 1.8, 0.6, 0.7))):
        v = (0.90, 0.98, 0.82, 0.94, 0.80, 1.0, 0.96, 0.86, 0.92)[k]; b.fill(quad(x + 0.014, y + 0.014, x + w - 0.014, y + h - 0.014, r, 0.008, 0.03), g(v), 0, shade=(g(v * 0.76), -50, 0.34, 0.05)); b.stroke([(x + 0.06, y + h - 0.05), (x + w * 0.6, y + h - 0.05)], [0.016, 0.006], g(1.0), 0.3)
    b.stroke([(1.32, 0.85), (1.66, 0.72), (1.86, 0.40), (2.10, 0.30), (2.2, 0.04)], [0.022, 0.018, 0.012, 0.005], g(0.2), 0.4); b.stroke([(1.66, 0.72), (1.72, 1.0)], [0.014, 0.004], g(0.2), 0.3); f = b.wave(9); b.dotted(lambda x, y: np.clip(f(x, y) * 1.4 - 0.9, 0, 0.45), g(0.6), 56); return b


def turf(px):
    """Meadow and moss: tufts, clover, a few stars of flowers."""
    b = Tile(2.5, px, g(0.78), 94); r = np.random.default_rng(94); f = b.wave(4); b.dotted(lambda x, y: np.clip(f(x, y) * 1.5 - 0.6, 0, 0.7), g(0.60), 48)
    for _ in range(95):
        x, y = r.uniform(0, 2.5, 2); s = r.uniform(0.06, 0.13); c = g(float(r.choice([0.45, 0.58, 0.95, 1.0]))); [b.stroke([(x, y), (x + s * d * 0.5, y + s * 0.7), (x + s * d, y + s)], [0.020, 0.014, 0.004], c, 0.2) for d in (-0.6, 0.0, 0.7)]
    for _ in range(9):
        x, y = r.uniform(0, 2.5, 2); [b.disc(x + 0.030 * math.cos(a), y + 0.030 * math.sin(a), 0.020, g(1.0), 0.005) for a in np.arange(5) * 1.2566]; b.disc(x, y, 0.014, g(0.5), 0)
    return b


def hoard(px):
    """Gold in heaps: coins on coins, picks, a ring, a red stone now and then."""
    b = Tile(2.5, px, g(0.60), 95); r = np.random.default_rng(95); pts = [(x + r.uniform(-0.05, 0.05), y + r.uniform(-0.05, 0.05)) for x in np.arange(0.07, 2.5, 0.156) for y in np.arange(0.07, 2.5, 0.156)]; r.shuffle(pts)
    for k, (x, y) in enumerate(pts):
        a, s, v = r.uniform(0, 180), r.uniform(0.09, 0.125), float(r.choice([0.84, 0.92, 1.0, 1.0])); e = r.uniform(0.62, 1.0)
        if k % 19 == 7:                                                      # a plectrum of gold
            t = math.radians(a); b.fill([(x + 1.35 * s * (u * math.cos(t) - w * math.sin(t)), y + 1.35 * s * (u * math.sin(t) + w * math.cos(t))) for u, w in smooth([(0, -0.95), (0.72, 0.35), (0.42, 0.72), (-0.42, 0.72), (-0.72, 0.35)], 5)], g(1.0), 0.014, shade=(g(0.72), -60, 0.45, 0.04)); continue
        b.fill(oval(x, y, s, s * e, a, 20), g(v), 0.012, shade=(g(v * 0.72), -60, 0.40, 0.035)); b.stroke(oval(x, y, s * 0.70, s * 0.70 * e, a, 18, 0, 360), 0.008, g(v * 0.55), 0.1)
        if k % 4 == 0:
            b.disc(x, y, s * 0.26, g(v * 0.6), 0)
        b.stroke(oval(x, y, s * 0.86, s * 0.86 * e, a, 8, 90, 160), [0.004, 0.016, 0.004], g(1.0), 0.1)
        if k % 47 == 11:
            c = ((1.0, 0.25, 0.35), (0.35, 0.95, 1.0), (0.75, 0.45, 1.0))[(k // 47) % 3]; b.fill([(x + 0.07 * math.cos(t), y + 0.07 * math.sin(t)) for t in np.arange(6) * math.pi / 3], c, 0.014); b.fill([(x + 0.035 * math.cos(t), y + 0.035 * math.sin(t)) for t in np.arange(6) * math.pi / 3], (1, 1, 1), 0)
    return b


def scales(px):
    """Scales or shingles, laid like roof tiles; each with a ridge."""
    b = Tile(2.5, px, g(0.3), 96); r = np.random.default_rng(96); w = 2.5 / 6
    for j in range(11):                                                      # from below, each row over the last; the first row closes the ring
        for i in range(6):
            t = 0.21 if j == 10 else 0.42; x, y = (i + 0.5 * (j % 2)) * w, (j % 10) * 0.25; v = float((0.74, 0.84, 0.92, 1.0)[(i * 7 + (j % 10) * 5 + i * j % 10) % 4]); b.fill([(x + 0.01, y + t), (x + 0.01, y + 0.16), (x + w * 0.22, y + 0.03), (x + w * 0.5, y - 0.03), (x + w * 0.78, y + 0.03), (x + w - 0.01, y + 0.16), (x + w - 0.01, y + t)], g(v), 0.018, shade=(g(v * 0.66), 90, 0.5, 0.045)); b.stroke([(x + w * 0.5, y + 0.20), (x + w * 0.5, y + 0.03)], [0.004, 0.020], g(v * 0.72), 0.1); b.stroke([(x + w * 0.16, y + 0.10), (x + w * 0.42, y + 0.015)], [0.004, 0.018], g(1.0), 0.1)
    return b


def bark(px):
    """Silver birch: paper skin, dark lips, an eye that is only a knot."""
    b = Tile(2.5, px, g(0.93), 97); r = np.random.default_rng(97); f = b.wave(4); b.dotted(lambda x, y: np.clip(f(x, y) * 1.4 - 0.75, 0, 0.6), g(0.72), 50)
    for _ in range(34):
        x, y, s = r.uniform(0, 2.5), r.uniform(0, 2.5), r.uniform(0.10, 0.40); b.stroke([(x, y), (x + s * 0.5, y + r.uniform(-0.03, 0.03)), (x + s, y)], [0.006, r.uniform(0.03, 0.07), 0.006], g(0.20), 0.4); b.stroke([(x + 0.02, y - 0.05), (x + s * 0.8, y - 0.05)], [0.004, 0.012, 0.004], g(0.66), 0.3)
    for x, y in ((0.6, 1.7), (1.9, 0.6)):
        b.fill(smooth([(x - 0.20, y), (x, y + 0.13), (x + 0.20, y), (x, y - 0.13)], 6), g(0.30), 0.02); b.fill(oval(x, y, 0.09, 0.07), g(0.62), 0.012); [b.stroke(oval(x, y + 0.04, 0.26 + 0.05 * q, 0.20 + 0.05 * q, 0, 10, 30, 150), [0.004, 0.018, 0.004], g(0.35), 0.2) for q in (0, 1)]
    return b


def leaves(px):
    """A crown of leaves from outside: bunches, light on the upper ones."""
    b = Tile(2.5, px, g(0.40), 98); r = np.random.default_rng(98)
    for v, n in ((0.52, 150), (0.70, 120), (0.86, 70), (1.0, 40)):
        for _ in range(n):
            x, y = r.uniform(0, 2.5, 2); a = r.uniform(-60, 240)
            for d in (-50, 0, 50):
                t = math.radians(a + d); e = 0.19; q = [(x + e * (u * math.cos(t) - w * math.sin(t)), y + e * (u * math.sin(t) + w * math.cos(t))) for u, w in ((0, 0), (0.42, 0.24), (1.0, 0.0), (0.42, -0.24))]; b.fill(q, g(v), 0.010)
    return b


def books(px):
    """Shelves full of books, all of them fat; some with a chain, one asleep."""
    b = Tile(2.5, px, (0.20, 0.13, 0.22), 99); r = np.random.default_rng(99); H = 0.625; cols = ((0.86, 0.30, 0.38), (0.98, 0.78, 0.36), (0.36, 0.72, 0.70), (0.58, 0.44, 0.90), (0.94, 0.55, 0.72), (0.48, 0.70, 0.40), (0.96, 0.90, 0.80), (0.92, 0.52, 0.30), (0.36, 0.46, 0.80))
    for j in range(4):
        x, y = 0.03 * j, j * H + 0.075; b.fill([(-0.1, j * H), (2.6, j * H), (2.6, y), (-0.1, y)], (0.66, 0.42, 0.34), 0.014)
        while x < 2.5 + 0.03 * j - 0.05:
            w = min(float(r.choice([0.07, 0.09, 0.12, 0.15])), 2.5 + 0.03 * j - x); h = r.uniform(0.34, 0.49); c = np.array(cols[int(r.integers(len(cols)))]); t = r.uniform(-0.012, 0.012)
            if r.random() < 0.10 and w > 0.08:                               # lying ones
                w = 0.34; [b.fill([(x + 0.01, y + 0.09 * q), (x + w - 0.02 * q, y + 0.09 * q), (x + w - 0.02 * q, y + 0.09 * q + 0.085), (x + 0.01, y + 0.09 * q + 0.085)], cols[(q * 3 + j) % 9], 0.012) for q in range(3)]; x += w; continue
            b.fill([(x + 0.004, y), (x + w - 0.004, y), (x + w - 0.004 + t, y + h), (x + 0.004 + t, y + h)], c, 0.012, shade=(c * 0.62, 0, 0.35, 0.035)); [b.stroke([(x + 0.012, y + h * q), (x + w - 0.012, y + h * q)], 0.014, np.clip(c * 1.35 + 0.1, 0, 1) if q < 0.5 else (0.98, 0.84, 0.50), 0) for q in (0.18, 0.78)]
            if w > 0.11:
                b.disc(x + w / 2, y + h * 0.5, 0.030, (0.98, 0.84, 0.50), 0.008)
            x += w
    return b


def grille(px):
    """The cloth of an amplifier: thick basket weave, 0.6 m."""
    n = 8; s = 0.625; b = Tile(s, px, g(0.30), 100); d = s / n
    for i in range(n):
        for j in range(n):
            x, y = i * d, j * d; v = 1.0 if (i + j) % 2 else 0.78; b.fill([(x + 0.004, y + 0.004), (x + d - 0.004, y + 0.004), (x + d - 0.004, y + d - 0.004), (x + 0.004, y + d - 0.004)], g(v), 0); [b.stroke([(x + d * (0.3 if (i + j) % 2 else 0.12), y + d * (0.12 if (i + j) % 2 else q)), (x + d * (0.3 if (i + j) % 2 else 0.88), y + d * (0.88 if (i + j) % 2 else q))], 0.006, g(0.55), 0) for q in (0.3,)]
    return b


# =============================================================================================== crests: the signs of the kingdom, never a word
def pickshape(x, y, r):
    return smooth([(x, y - 1.05 * r), (x + 0.66 * r, y + 0.10 * r), (x + 0.86 * r, y + 0.66 * r), (x + 0.42 * r, y + 0.92 * r), (x - 0.42 * r, y + 0.92 * r), (x - 0.86 * r, y + 0.66 * r), (x - 0.66 * r, y + 0.10 * r)], 6)


def crown(b, x, y, w, c=GOLD, line=0.03):
    b.fill([(x - w / 2, y), (x + w / 2, y), (x + w * 0.60, y + w * 0.52), (x + w * 0.26, y + w * 0.26), (x, y + w * 0.62), (x - w * 0.26, y + w * 0.26), (x - w * 0.60, y + w * 0.52)], c, line); [b.disc(x + u * w, y + v * w, w * 0.075, RED, line * 0.6) for u, v in ((-0.60, 0.56), (0, 0.68), (0.60, 0.56))]


def ax(b, x, y, L, turn, c=RED, line=0.03):
    """A guitar that is an ax: neck, a blade on each side of the body."""
    a = math.radians(turn); T = lambda q: [(x + L * (u * math.cos(a) - v * math.sin(a)), y + L * (u * math.sin(a) + v * math.cos(a))) for u, v in q]                                                                 # noqa: E731
    b.fill(T([(-0.045, -0.2), (0.045, -0.2), (0.040, 0.86), (-0.040, 0.86)]), "#e8a860", line * 0.8); b.fill(T([(-0.075, 0.84), (0.075, 0.84), (0.11, 1.05), (0.0, 1.0), (-0.11, 1.05)]), c, line); b.fill(T([(-0.05, 0.02), (-0.42, 0.24), (-0.48, -0.05), (-0.40, -0.36), (-0.12, -0.30), (0.12, -0.30), (0.40, -0.36), (0.48, -0.05), (0.42, 0.24), (0.05, 0.02)]), c, line)
    [b.fill(T([(s * 0.42, 0.24), (s * 0.60, 0.05), (s * 0.60, -0.22), (s * 0.40, -0.36), (s * 0.48, -0.05)]), "#e8f0ff", line * 0.8) for s in (-1, 1)]; b.fill(T([(-0.11, -0.10), (0.11, -0.10), (0.11, -0.16), (-0.11, -0.16)]), BLACK, 0); [b.stroke(T([(u, -0.13), (u * 0.8, 0.84)]), 0.010, BONE, 0) for u in (-0.02, 0.02)]


def dragon(b, x, y, s, c=MOSS, d=GOLD, line=0.03, flip=1, ink_=BLACK):
    """A dragon's head with a horn and a very good mood."""
    T = lambda q: [(x + s * flip * u, y + s * v) for u, v in q]               # noqa: E731
    b.fill(T([(0.10, 0.42), (-0.10, 0.95), (-0.34, 0.40)]), d, line, ink=ink_); b.fill(T([(-0.28, 0.34), (-0.62, 0.72), (-0.58, 0.18)]), d, line, ink=ink_); b.fill(T(J(smooth([(-0.75, -0.95), (-0.70, -0.20), (-0.45, 0.35), (0.0, 0.46), (0.40, 0.24), (0.86, 0.14), (0.98, -0.04), (0.92, -0.16)], 6, False), smooth([(0.55, -0.20), (0.30, -0.16), (0.12, -0.30)], 4, False), smooth([(0.40, -0.46), (0.72, -0.44), (0.62, -0.60), (0.20, -0.62), (-0.02, -0.60), (-0.10, -0.95)], 5, False))), c, line, ink=ink_)
    e = T([(0.10, 0.18)])[0]; b.disc(*e, 0.13 * s, BONE, line * 0.8, ink=ink_); b.disc(e[0] + 0.03 * s * flip, e[1], 0.055 * s, BLACK, 0); n = T([(0.82, 0.03)])[0]; b.disc(*n, 0.035 * s, BLACK, 0); [b.fill(T([(u, -0.17), (u + 0.12, -0.16), (u + 0.05, -0.30)]), BONE, line * 0.5, ink=ink_) for u in (0.62, 0.42)]


def bolt(b, x, y, s, c=GOLD, line=0.03):
    b.fill([(x + s * u, y + s * v) for u, v in ((0.10, 1.0), (-0.45, -0.10), (-0.06, -0.06), (-0.20, -1.0), (0.45, 0.22), (0.06, 0.14), (0.36, 1.0))], c, line)


@pic("banner")
def _banner(b, w, h, q=0):
    """A long banner, 1 x 2: crown over a pick, crossed axes, a dragon, a bolt. No words."""
    c, d, e = ((RED, WINE, GOLD), ("#f0a830", "#b8541c", WINE), ("#1c8f94", "#0f4a68", GOLD), ("#6a3ac0", "#3a1c80", "#ff9ad0"))[q % 4]; b.fill([(0.06, 1.98), (0.94, 1.98), (0.94, 0.30), (0.72, 0.42), (0.5, 0.04), (0.28, 0.42), (0.06, 0.30)], c, 0.03); b.fill([(0.12, 1.98), (0.22, 1.98), (0.22, 0.42), (0.12, 0.38)], e, 0); b.fill([(0.78, 1.98), (0.88, 1.98), (0.88, 0.38), (0.78, 0.42)], e, 0); [b.fill([(0.22, y), (0.5, y - 0.12), (0.78, y), (0.78, y + 0.06), (0.5, y - 0.06), (0.22, y + 0.06)], d, 0) for y in (0.62, 0.76, 1.72, 1.86)]
    if q % 4 == 0:
        b.fill(pickshape(0.5, 1.08, 0.26), BONE, 0.03); b.disc(0.5, 1.14, 0.09, RED, 0.02); crown(b, 0.5, 1.40, 0.30, e, 0.02)
    elif q % 4 == 1:
        ax(b, 0.5, 1.10, 0.46, 32, RED, 0.02); ax(b, 0.5, 1.10, 0.46, -32, TEAL, 0.02)
    elif q % 4 == 2:
        dragon(b, 0.48, 1.20, 0.30, "#ff9a4a", GOLD, 0.02)
    else:
        b.disc(0.5, 1.20, 0.25, NIGHT, 0.03); bolt(b, 0.5, 1.20, 0.30, GOLD, 0.02)


@pic("shield")
def _shield(b, w, h, q=0):
    """A round shield, 1 x 1."""
    c, d = ((RED, GOLD), (TEAL, BONE), ("#7a4ad0", PINK), (GOLD, WINE))[q % 4]; bg(b, "#6a5a88"); b.disc(0.5, 0.5, 0.48, "#c8c4dc", 0.03); b.disc(0.5, 0.5, 0.40, c, 0.02)
    if q % 4 == 0:
        [b.fill([(0.5, 0.5), (0.5 + 0.39 * math.cos(a), 0.5 + 0.39 * math.sin(a)), (0.5 + 0.39 * math.cos(a + 0.52), 0.5 + 0.39 * math.sin(a + 0.52))], d, 0) for a in np.arange(6) * math.pi / 3]
    elif q % 4 == 1:
        b.fill(pickshape(0.5, 0.49, 0.26), d, 0.02)
    elif q % 4 == 2:
        [b.stroke(oval(0.5, 0.5, r, None, 0, 30, 0, 360), 0.03, d, 0) for r in (0.18, 0.27, 0.36)]
    else:
        bolt(b, 0.5, 0.5, 0.36, d, 0.02)
    b.disc(0.5, 0.5, 0.09, "#e8e4f4", 0.02); [b.disc(0.5 + 0.44 * math.cos(a), 0.5 + 0.44 * math.sin(a), 0.022, BLACK, 0) for a in np.arange(8) * math.pi / 4]


@pic("knobs")
def _knobs(b, w, h):
    """The front panel of an amplifier: knobs like castle towers seen from above, a jewel lamp. 4 x 1. No words."""
    bg(b, "#e8b84a"); b.fill(R(0.05, 0.08, 3.95, 0.92), "#f4d078", 0.03); b.fill(R(0.10, 0.80, 3.90, 0.86), "#b87a2a", 0)
    for i in range(7):
        x = 0.42 + 0.44 * i; b.disc(x, 0.44, 0.19, "#2c2040", 0.025); b.fill([(x + (0.155 if j % 2 else 0.125) * math.cos(j * math.pi / 8), 0.44 + (0.155 if j % 2 else 0.125) * math.sin(j * math.pi / 8)) for j in range(16)], "#5a4a78", 0.012); a = 0.4 + 0.9 * math.sin(i * 2.1) + 1.2; b.stroke([(x, 0.44), (x + 0.15 * math.cos(a), 0.44 + 0.15 * math.sin(a))], 0.035, BONE, 0); [b.stroke([(x + 0.215 * math.cos(t), 0.44 + 0.215 * math.sin(t)), (x + 0.245 * math.cos(t), 0.44 + 0.245 * math.sin(t))], 0.014, BLACK, 0) for t in np.radians(np.arange(-40, 230, 27))]
    b.disc(3.62, 0.46, 0.17, "#8a5a1e", 0.02); b.fill([(3.62 + 0.13 * math.cos(t), 0.46 + 0.13 * math.sin(t)) for t in np.arange(8) * math.pi / 4], RED, 0.02); b.fill([(3.56, 0.50), (3.62, 0.56), (3.66, 0.50), (3.60, 0.46)], "#ffd0d0", 0)


@pic("platter")
def _platter(b, w, h):
    """A record from above, grooves with the light on them; on the label a crown and five knights' helmets."""
    bg(b, "#2a2050"); b.disc(1, 1, 0.99, "#3a2c68", 0.0); [b.stroke(oval(1, 1, r, None, 0, 70, 0, 360), 0.006 if i % 5 else 0.014, "#1c1438" if i % 2 else "#5a4a92", 0) for i, r in enumerate(np.linspace(0.42, 0.96, 34))]
    for a in (0.6, 0.6 + math.pi):
        b.lay(b.mask([(1, 1)] + [(1 + 0.95 * math.cos(a + t), 1 + 0.95 * math.sin(a + t)) for t in np.linspace(-0.16, 0.16, 8)]), "#6a58ac"); [b.stroke([(1 + r * math.cos(a + t), 1 + r * math.sin(a + t)) for t in np.linspace(-0.16, 0.16, 8)], 0.008, "#a894e0", 0) for r in np.linspace(0.44, 0.94, 14)]
    b.disc(1, 1, 0.38, GOLD, 0.02); b.disc(1, 1, 0.33, RED, 0.012); crown(b, 1, 1.10, 0.20, GOLD, 0.012); [b.disc(1 + 0.22 * math.cos(a), 0.98 + 0.22 * math.sin(a), 0.045, BONE, 0.010) for a in np.radians((200, 235, 270, 305, 340))]; b.disc(1, 1, 0.04, BLACK, 0)


@pic("tapestry")
def _tapestry(b, w, h):
    """The kingdom's proudest day, woven, 4 x 2: a knight plays an ax to a dragon who has brought a cushion."""
    b.fill(R(0.02, 0.10, 3.98, 1.98), WINE, 0.03); b.fill(R(0.12, 0.22, 3.88, 1.88), "#2a5a8a", 0.02); [b.fill([(x, 0.02), (x + 0.10, 0.02), (x + 0.08, 0.12), (x + 0.02, 0.12)], GOLD, 0) for x in np.arange(0.06, 3.9, 0.16)]; m = b.mask(R(0.13, 0.23, 3.87, 1.87)); old = b.clip; b.clip = m
    b.disc(2.0, 0.9, 0.95, "#f08a4a", 0); b.disc(2.0, 0.9, 0.75, "#f8b84a", 0); b.disc(2.0, 0.9, 0.52, "#fce08a", 0); b.fill(smooth([(-0.1, 0.0), (0.0, 0.62), (0.8, 0.72), (1.6, 0.50), (2.4, 0.56), (3.2, 0.74), (4.1, 0.60), (4.1, -0.2)], 6), "#4a8a4a", 0.02); [b.disc(x, y, 0.03, c, 0) for x, y, c in ((0.4, 0.42, PINK), (0.9, 0.34, BONE), (1.5, 0.32, GOLD), (2.5, 0.36, PINK), (3.1, 0.42, BONE), (3.6, 0.40, GOLD))]
    b.fill([(0.35, 0.60), (0.35, 1.30), (0.30, 1.30), (0.30, 1.46), (0.42, 1.46), (0.42, 1.38), (0.54, 1.38), (0.54, 1.46), (0.66, 1.46), (0.66, 1.38), (0.78, 1.38), (0.78, 1.46), (0.90, 1.46), (0.90, 1.30), (0.85, 1.30), (0.85, 0.60)], "#b89ae0", 0.02); b.disc(0.60, 1.06, 0.17, NIGHT, 0.02); b.disc(0.60, 1.06, 0.07, BONE, 0)
    dragon(b, 3.02, 1.06, 0.62, "#3a9a6a", GOLD, 0.03, -1); b.fill(smooth([(3.30, 0.20), (3.35, 0.60), (3.55, 0.90), (3.95, 0.90), (3.95, 0.10)], 5), "#3a9a6a", 0.03); b.fill(smooth([(2.35, 0.30), (2.6, 0.42), (3.3, 0.42), (3.5, 0.28), (3.3, 0.20), (2.6, 0.20)], 5), PINK, 0.02)
    x, y = 1.62, 0.46; [b.limb([(x + s * 0.09, y + 0.40), (x + s * 0.13, y + 0.20), (x + s * 0.12, y)], [0.13, 0.11, 0.10], "#c8d0e8", 0.02) for s in (-1, 1)]; b.fill(smooth([(x - 0.20, y + 0.82), (x + 0.20, y + 0.82), (x + 0.17, y + 0.36), (x - 0.17, y + 0.36)], 5), "#dfe6f8", 0.02); b.fill(smooth([(x - 0.15, y + 0.86), (x - 0.15, y + 1.12), (x, y + 1.24), (x + 0.15, y + 1.12), (x + 0.15, y + 0.86)], 5), "#dfe6f8", 0.02); b.fill(R(x - 0.10, y + 0.99, x + 0.12, y + 1.05), BLACK, 0); b.stroke(smooth([(x, y + 1.24), (x - 0.18, y + 1.38), (x - 0.34, y + 1.20)], 6, False), [0.09, 0.05, 0.02], RED, 0.1); ax(b, x + 0.05, y + 0.52, 0.52, -62, RED, 0.02); b.limb([(x + 0.18, y + 0.74), (x + 0.30, y + 0.58), (x + 0.12, y + 0.48)], [0.10, 0.08, 0.07], "#c8d0e8", 0.015)
    for i in range(3):
        b.stroke([(1.95 + 0.14 * i, 1.10 + 0.05 * i), (2.05 + 0.14 * i, 1.24 + 0.05 * i)], 0.03, WINE, 0); b.disc(1.94 + 0.14 * i, 1.09 + 0.05 * i, 0.035, WINE, 0)
    b.clip = old


@pic("sign")
def _sign(b, w, h, q=0):
    """Signs people understand without words, 1 x 1: a coin and an open hand; a dragon with a leash; a pick (mine)."""
    bg(b, "#8a5030"); b.fill(R(0.05, 0.05, 0.95, 0.95), (BONE, "#ffd060", "#7ad0b0")[q % 3], 0.03)
    if q % 3 == 0:
        pp.hand(b, 0.52, 0.26, 0.22, 0) if False else b.fill(smooth([(0.16, 0.36), (0.40, 0.42), (0.62, 0.34), (0.86, 0.46), (0.84, 0.34), (0.60, 0.16), (0.30, 0.14), (0.14, 0.20)], 5), MOSS, 0.025); [b.disc(x, y, 0.115, GOLD, 0.022) or b.stroke(oval(x, y, 0.07, None, 0, 14, 0, 360), 0.012, "#a8701c", 0) for x, y in ((0.36, 0.56), (0.62, 0.62), (0.48, 0.78))]
    elif q % 3 == 1:
        dragon(b, 0.44, 0.50, 0.36, "#8a4ac0", "#ff9a4a", 0.022); b.stroke(smooth([(0.20, 0.24), (0.10, 0.14), (0.40, 0.10), (0.86, 0.12)], 5, False), 0.03, RED, 0.1)
    else:
        b.stroke([(0.24, 0.16), (0.72, 0.72)], 0.07, "#7a4a2a", 0); b.stroke(smooth([(0.40, 0.88), (0.68, 0.72), (0.88, 0.40)], 6, False), [0.02, 0.10, 0.02], "#4a4a68", 0)


@pic("runestone")
def _runestone(b, w, h, q=0):
    """A chord carved in stone, 1 x 1, dark: the glow lies in the picture `rune`."""
    bg(b, "#6a5a90"); b.fill(quad(0.04, 0.04, 0.96, 0.96, np.random.default_rng(q), 0.03, 0.10), "#8a7ab8", 0.03, shade=("#5a4a88", -60, 0.4, 0.05)); chord(b, q, "#2c2050", "#2c2050")


CHORDS = (((0, 3), (1, 1), (2, 2), (4, 1)), ((1, 2), (2, 2), (3, 1)), ((0, 2), (1, 3), (5, 3)), ((3, 2), (4, 3), (5, 2)), ((1, 1), (3, 3), (4, 2)), ((0, 1), (2, 3), (3, 3), (5, 1)))


def chord(b, q, c, d, w=0.028):
    """Six strings, four frets, fingers: the runes of this land are grips."""
    X = np.linspace(0.20, 0.80, 6); Y = np.linspace(0.16, 0.78, 5); [b.stroke([(x, Y[0]), (x, Y[-1])], w, c, 0.15) for x in X]; [b.stroke([(X[0], y), (X[-1], y)], w * (2.2 if i == 4 else 1), c, 0.15) for i, y in enumerate(Y)]; [b.disc(X[s], (Y[4 - f] + Y[5 - f]) / 2, 0.075, d, 0) for s, f in CHORDS[q % 6]]; b.stroke(oval(X[q % 6], 0.875, 0.035, None, 0, 14, 0, 360), w * 0.8, c, 0)


@pic("crate")
def _crate(b, w, h):
    bg(b, "#b8743c"); [b.fill(R(0.04, y + 0.01, 0.96, y + 0.22), c, 0.016) for y, c in ((0.04, "#d08a4a"), (0.27, "#c07a3e"), (0.50, "#d8964e"), (0.73, "#c88244"))]; [b.fill(R(x, 0.02, x + 0.13, 0.98), "#a8622e", 0.02) for x in (0.03, 0.84)]; b.fill([(0.16, 0.10), (0.26, 0.04), (0.84, 0.88), (0.74, 0.95)], "#a8622e", 0.02); [b.disc(x, y, 0.018, BLACK, 0) for x in (0.095, 0.905) for y in (0.14, 0.38, 0.62, 0.86)]


@pic("lid")
def _lid(b, w, h):
    """The top of a barrel."""
    bg(b, "#5a4a70"); b.disc(0.5, 0.5, 0.48, "#8a80a8", 0.03); b.disc(0.5, 0.5, 0.41, "#c8803e", 0.02); [b.stroke([(x, 0.5 - math.sqrt(0.165 - (x - 0.5) ** 2)), (x, 0.5 + math.sqrt(0.165 - (x - 0.5) ** 2))], 0.016, BLACK, 0.1) for x in (0.24, 0.41, 0.58, 0.75)]; b.fill(pickshape(0.5, 0.5, 0.16), "#7a3a1c", 0)


@pic("drum8")
def _drum8(b, w, h):
    """The head of the war drum, 1 x 1: a crown, two sticks."""
    bg(b, WINE); b.disc(0.5, 0.5, 0.48, GOLD, 0.03); b.disc(0.5, 0.5, 0.41, "#f8e4c8", 0.02); b.disc(0.5, 0.5, 0.34, RED, 0.0); b.disc(0.5, 0.5, 0.30, "#f8e4c8", 0.0); [b.stroke([(0.5 - s * 0.20, 0.26), (0.5 + s * 0.14, 0.56)], 0.05, "#8a4a2a", 0) or b.disc(0.5 + s * 0.15, 0.58, 0.055, WINE, 0.012) for s in (-1, 1)]; crown(b, 0.5, 0.60, 0.17, GOLD, 0.016)


@pic("plan")
def _plan(b, w, h):
    """A builder's plan, 2 x 1: the castle, only louder."""
    bg(b, "#2a5aa0"); b.fill(R(0.04, 0.05, 1.96, 0.95), "#3468b4", 0.02, ink="#a8d0ff"); W = "#d8ecff"
    for x in (0.35, 1.45):
        b.stroke([(x, 0.15), (x, 0.80), (x + 0.30, 0.80), (x + 0.30, 0.15), (x, 0.15)], 0.016, W, 0.1); [b.stroke(oval(x + 0.15, y, 0.10, None, 0, 18, 0, 360), 0.014, W, 0) for y in (0.32, 0.60)]
    b.stroke([(0.65, 0.55), (0.75, 0.55), (0.75, 0.62), (0.85, 0.62), (0.85, 0.55), (0.95, 0.55), (0.95, 0.62), (1.05, 0.62), (1.05, 0.55), (1.15, 0.55), (1.15, 0.62), (1.25, 0.62), (1.25, 0.55), (1.45, 0.55)], 0.016, W, 0.1); b.stroke(oval(1.05, 0.15, 0.14, 0.24, 0, 16, 0, 180), 0.016, W, 0); [b.stroke([(x - 0.12, 0.90), (x + 0.12, 0.90)], 0.010, W, 0) for x in (0.5, 1.6)]; b.stroke(smooth([(1.20, 0.30), (1.32, 0.42), (1.26, 0.26), (1.38, 0.32)], 5, False), 0.02, "#ff8a7a", 0.1)


@pic("horns")
def _horns(b, w, h):
    """The front plate of a pipe chest of the organ: a face with a very round mouth, 1 x 2."""
    bg(b, "#c8a0e8"); b.fill(R(0.05, 0.05, 0.95, 1.95), "#d8b8f0", 0.03); b.fill(smooth([(0.14, 0.30), (0.5, 0.12), (0.86, 0.30), (0.80, 0.74), (0.20, 0.74)], 6), NIGHT, 0.04); [b.fill(smooth([(x - 0.13, 1.20), (x, 1.32), (x + 0.13, 1.20), (x, 1.12)], 6), NIGHT, 0.03) for x in (0.28, 0.72)]; b.fill([(0.44, 0.84), (0.56, 0.84), (0.5, 1.10)], "#a07ad0", 0.02); [b.stroke(smooth([(0.5 + s * 0.08, 1.42), (0.5 + s * 0.24, 1.54), (0.5 + s * 0.40, 1.44)], 5, False), 0.06, "#7a4ab0", 0.1) for s in (-1, 1)]


# =============================================================================================== light behind glass
@pic("rose")
def _rose(b, w, h):
    """The rose window of the round table, 4 x 4: a record of glass. Rings of petals, five knights' colors, the label a sun."""
    bg(b, "#140c30"); C = ("#ff4a5a", "#ffb83c", "#2fc8c0", "#8a5af0", "#ff7ac0"); c = 2.0
    def petal(a0, a1, r0, r1, col, line=0.035):                              # noqa: E306
        t = np.linspace(a0, a1, 9); b.fill(np.concatenate([np.stack([c + r1 * np.cos(t), c + r1 * np.sin(t)], 1), np.stack([c + r0 * np.cos(t[::-1]), c + r0 * np.sin(t[::-1])], 1)]), col, line, ink="#140c30")
    for i in range(40):
        a = i * math.pi / 20; petal(a, a + math.pi / 20, 1.76, 1.96, ("#3a4ae0", "#6a7aff", "#2a34b0", "#5a5af0")[i % 4], 0.03)
    for i in range(20):
        a = i * math.pi / 10; q = [(1.24, a), (1.50, a - 0.10 + 0.02), (1.72, a + 0.157), (1.50, a + 0.314 + 0.08), (1.24, a + 0.314)]; petal(a, a + math.pi / 10, 1.22, 1.74, "#2c1a70", 0.03); b.fill(smooth([(c + r * math.cos(t), c + r * math.sin(t)) for r, t in ((1.26, a + 0.157), (1.46, a + 0.045), (1.70, a + 0.157), (1.46, a + 0.269))], 6), C[i % 5], 0.03, ink="#140c30"); b.disc(c + 1.50 * math.cos(a + 0.157), c + 1.50 * math.sin(a + 0.157), 0.075, "#fff2c0", 0.018, ink="#140c30"); del q
    for i in range(10):
        a = i * math.pi / 5 + math.pi / 10; petal(a, a + math.pi / 5, 0.72, 1.20, "#ffd86a" if i % 2 else "#ff8a4a", 0.045); m = a + math.pi / 10; b.fill(smooth([(c + r * math.cos(t), c + r * math.sin(t)) for r, t in ((0.76, m), (0.98, m - 0.22), (1.16, m), (0.98, m + 0.22))], 6), C[(i * 2) % 5], 0.03, ink="#140c30"); b.disc(c + 0.98 * math.cos(m), c + 0.98 * math.sin(m), 0.09, "#fffbe0", 0.02, ink="#140c30")
    [b.disc(c, c, r, k, 0.035, ink="#140c30") for r, k in ((0.70, "#2fc8c0"), (0.56, "#ff4a5a"), (0.42, "#ffd86a"), (0.24, "#fffbe8"))]; [b.stroke([(c + 0.44 * math.cos(a), c + 0.44 * math.sin(a)), (c + 0.68 * math.cos(a), c + 0.68 * math.sin(a))], 0.03, "#140c30", 0) for a in np.arange(20) * math.pi / 10]; b.disc(c, c, 0.07, "#140c30", 0)


@pic("lancet")
def _lancet(b, w, h, q=0):
    """A tall window, 1 x 3: a player in glass (a bard with a lute, a knight on drums, a dragon who sings)."""
    I = "#140c30"; bg(b, I); m = b.mask(J([(0.08, 0.06), (0.92, 0.06), (0.92, 2.2)], smooth([(0.92, 2.2), (0.78, 2.62), (0.5, 2.94), (0.22, 2.62), (0.08, 2.2)], 6, False))); b.lay(m, ("#ff8a4a", "#4a5af0", "#c83a9a")[q % 3]); old = b.clip; b.clip = m; r = np.random.default_rng(q + 3)
    for i in range(7):                                                       # panes
        for j in range(3):
            b.fill(quad(0.08 + j * 0.28, 0.06 + i * 0.42, 0.36 + j * 0.28, 0.48 + i * 0.42, r, 0.03), (("#ffb84a", "#ff7a4a", "#ffd86a", "#f05a5a"), ("#3a4ae0", "#5a7aff", "#6a4ae0", "#2fa0e0"), ("#d84aa8", "#9a3ac0", "#ff7ac0", "#7a3ae0"))[q % 3][int(r.integers(4))], 0.022, ink=I)
    b.disc(0.5, 2.36, 0.24, "#fff2b0", 0.03, ink=I)
    if q % 3 == 0:
        b.fill(smooth([(0.24, 0.30), (0.30, 1.30), (0.5, 1.52), (0.70, 1.30), (0.76, 0.30)], 6), "#2fc8a0", 0.03, ink=I); b.disc(0.5, 1.74, 0.17, "#ffe0b0", 0.03, ink=I); b.fill([(0.30, 1.84), (0.72, 1.92), (0.60, 2.12), (0.36, 2.02)], "#d83048", 0.03, ink=I); b.fill(smooth([(0.28, 0.96), (0.52, 1.10), (0.64, 0.88), (0.42, 0.66), (0.22, 0.72)], 6), "#ffd86a", 0.03, ink=I); b.stroke([(0.52, 0.98), (0.88, 1.34)], 0.07, "#8a4a1c", 0)
    elif q % 3 == 1:
        b.fill(smooth([(0.26, 0.9), (0.30, 1.46), (0.70, 1.46), (0.74, 0.9)], 6), "#d8e4ff", 0.03, ink=I); b.fill(smooth([(0.32, 1.52), (0.32, 1.86), (0.5, 2.0), (0.68, 1.86), (0.68, 1.52)], 6), "#d8e4ff", 0.03, ink=I); b.fill(R(0.38, 1.68, 0.66, 1.75), I, 0); b.disc(0.5, 0.52, 0.34, "#ffd86a", 0.03, ink=I); b.disc(0.5, 0.52, 0.26, "#fffbe0", 0.02, ink=I); b.fill(pickshape(0.5, 0.5, 0.14), "#d83048", 0.0); [b.stroke([(0.5 + s * 0.22, 1.2), (0.5 + s * 0.38, 1.5), (0.5 + s * 0.12, 1.94 - 0.2 * (s > 0))], 0.05, "#ffb84a", 0) for s in (-1, 1)]
    else:
        dragon(b, 0.44, 1.42, 0.44, "#5af0a0", "#ffd86a", 0.03, ink_=I); b.fill(smooth([(0.10, 0.10), (0.12, 1.0), (0.40, 1.02), (0.62, 0.60), (0.60, 0.10)], 6), "#5af0a0", 0.03, ink=I); [b.disc(0.72, 0.4 + 0.24 * i, 0.06, "#ffd86a", 0.02, ink=I) for i in range(3)]
    b.clip = old


@pic("rune")
def _rune(b, w, h, q=0):
    """The same grip as in the stone, lit: turquoise (red ones are targets and come from the lead)."""
    bg(b, "#123a58"); chord(b, q, "#4af0e0", "#c8fff0", 0.035)


@pic("lit")
def _lit(b, w, h, q=0):
    """A window with somebody at home, 1 x 1: a player, a cat on an amplifier, a table."""
    c, d = (("#ffb04a", "#ffe08a"), ("#ff9a5a", "#ffd070"), ("#ffc860", "#fff0b0"))[q % 3]; bg(b, "#3a2440"); m = b.mask(J([(0.10, 0.06), (0.90, 0.06), (0.90, 0.55)], oval(0.5, 0.55, 0.40, 0.38, 0, 14, 0, 180), [(0.10, 0.55)])); b.lay(m, c); old = b.clip; b.clip = m; b.disc(0.5, 0.5, 0.34, d, 0); S = "#6a2c48"
    if q % 3 == 0:
        b.fill(smooth([(0.34, 0.0), (0.38, 0.40), (0.62, 0.40), (0.66, 0.0)], 5), S, 0); b.disc(0.5, 0.52, 0.11, S, 0); b.stroke([(0.34, 0.22), (0.80, 0.46)], 0.05, S, 0); b.fill([(0.40, 0.58), (0.50, 0.80), (0.62, 0.58)], S, 0)
    elif q % 3 == 1:
        b.fill(R(0.28, 0.0, 0.76, 0.30), S, 0); b.fill(smooth([(0.40, 0.30), (0.40, 0.50), (0.56, 0.54), (0.66, 0.30)], 5), S, 0); b.disc(0.42, 0.54, 0.075, S, 0); [b.fill([(x, 0.58), (x + 0.02, 0.68), (x + 0.05, 0.58)], S, 0) for x in (0.35, 0.44)]; b.stroke(smooth([(0.64, 0.32), (0.76, 0.40), (0.72, 0.54)], 5, False), 0.03, S, 0)
    else:
        b.fill(R(0.1, 0.0, 0.9, 0.16), S, 0); [b.fill([(x, 0.16), (x + 0.14, 0.16), (x + 0.11, 0.32), (x + 0.03, 0.32)], S, 0) for x in (0.22, 0.44, 0.66)]
    b.clip = old; b.stroke([(0.5, 0.06), (0.5, 0.92)], 0.035, "#3a2440", 0); b.stroke([(0.1, 0.5), (0.9, 0.5)], 0.035, "#3a2440", 0)


@pic("brew")
def _brew(b, w, h):
    """What is in the cauldron: lime, with bubbles and a floating spoon. 2 x 2."""
    bg(b, "#6ad03a"); [b.fill([(1 + r * (1 + 0.07 * math.sin(5 * t + n)) * math.cos(t), 1 + r * (1 + 0.07 * math.sin(5 * t + n)) * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 60, endpoint=False)], c, 0) for n, (r, c) in enumerate(((0.92, "#3aa02a"), (0.80, "#8ae04a"), (0.60, "#c8ff6a"), (0.44, "#5ac83a"), (0.26, "#e8ffa8")))]; [b.disc(x, y, r, "#d8ff8a", 0.03) or b.disc(x - r * 0.3, y + r * 0.3, r * 0.25, "#ffffff", 0) for x, y, r in ((0.55, 0.60, 0.16), (1.42, 0.66, 0.11), (1.30, 1.42, 0.19), (0.66, 1.36, 0.10), (1.02, 0.36, 0.07))]


# =============================================================================================== far away: cut paper
def ridge(w, n, lo, hi, seed, jag_=0.10):
    """A mountain line that repeats after w."""
    r = np.random.default_rng(seed); x = (np.arange(n) + r.uniform(-0.25, 0.25, n)) * w / n; x = np.sort(np.clip(x, 0.01, w - 0.01)); y = np.where(np.arange(n) % 2 == 0, r.uniform(0.5 * (lo + hi), hi, n), r.uniform(lo, 0.5 * (lo + hi), n)); X, Y = J(x - w, x, x + w), J(y, y, y); u = np.linspace(-0.1, w + 0.1, 260); v = np.interp(u, X, Y); f = sum(math.pow(0.55, k) * np.sin(2 * math.pi * (u / w * (7 * 2 ** k + k)) + 9.1 * k + seed) for k in range(3)); return u, np.maximum(v + jag_ * f * (v - lo * 0.5) / max(hi, 0.1), 0.02)


def tower(b, x, y, w, h, c, roof, lit, k=0, line=0.016, I=NIGHT):
    """A far tower that is a stack of amplifiers."""
    b.fill(R(x - w / 2, y, x + w / 2, y + h), c, line, ink=I)
    n = max(1, int(h / (w * 0.95)))
    for i in range(n):
        cy = y + (i + 0.5) * h / n; b.disc(x, cy, w * 0.30, I, 0); b.disc(x, cy, w * 0.13, lit, 0)
    if k % 3 == 0:
        b.fill([(x - w * 0.72, y + h), (x + w * 0.72, y + h), (x, y + h + w * 1.9)], roof, line, ink=I); b.stroke([(x, y + h + w * 1.8), (x, y + h + w * 2.5)], line, I, 0); b.fill([(x, y + h + w * 2.5), (x + w * 0.7, y + h + w * 2.3), (x, y + h + w * 2.05)], RED, 0)
    elif k % 3 == 1:
        [b.fill(R(x - w * 0.62 + i * w * 0.42, y + h, x - w * 0.62 + i * w * 0.42 + w * 0.26, y + h + w * 0.28), c, line, ink=I) for i in range(3)]; b.fill(R(x - w * 0.62, y + h - w * 0.12, x + w * 0.62, y + h + w * 0.05), c, line, ink=I)
    else:
        b.fill(smooth([(x - w * 0.70, y + h), (x - w * 0.5, y + h + w * 0.6), (x, y + h + w * 1.5), (x + w * 0.5, y + h + w * 0.6), (x + w * 0.70, y + h)], 5), roof, line, ink=I); b.disc(x, y + h + w * 1.55, w * 0.12, GOLD, 0)


@pic("mounts")
def _mounts(b, w, h):
    """The kingdom from far away, 8 x 2, goes on forever: three rows of mountains, castles too tall for their rocks."""
    for (n, lo, hi, sd, c, d), T in zip(((9, 0.70, 1.55, 3, "#d890d8", "#f0b8d8"), (7, 0.40, 1.10, 5, "#a868c8", "#c888d8"), (6, 0.16, 0.66, 8, "#6a3f9a", "#8a58b8")), (((1.2, 0.10, 0.34, 0), (5.9, 0.09, 0.30, 2)), ((3.1, 0.13, 0.42, 0), (3.32, 0.11, 0.62, 1), (3.52, 0.12, 0.34, 2), (6.9, 0.12, 0.44, 0)), ((4.8, 0.15, 0.40, 1), (5.02, 0.14, 0.70, 0), (0.7, 0.14, 0.36, 2)))):
        x, y = ridge(w, n, lo, hi, sd)
        for tx, tw, th, k in T:
            ty = float(np.interp(tx, x, y)) - 0.10; tower(b, tx, ty, tw, th + 0.10, d, "#e05a7a" if k == 0 else "#5a3a9a", "#ffe08a", k, 0.012, "#4a2a78")
        P = J(np.stack([x, y], 1), [(w + 0.1, -0.1), (-0.1, -0.1)]); b.fill(P, c, 0); m = b.mask(P); old = b.clip; b.clip = m; r = np.random.default_rng(sd)
        for i in range(2, len(x) - 14, 9):                                   # a lit side: slanting strokes under the edge
            if y[i + 7] < y[i]:
                b.fill([(x[i], y[i]), (x[i + 7], y[i + 7]), (x[i + 5] - 0.05, y[i + 7] - r.uniform(0.1, 0.3)), (x[i] - 0.02, y[i] - r.uniform(0.2, 0.5))], d, 0)
        b.clip = old; b.stroke(np.stack([x, y], 1), 0.020, "#4a2a78", 0.3)


@pic("camp")
def _camp(b, w, h):
    """The army before the wall, 8 x 1, goes on forever: tents, spears, flags, helmets, a goat."""
    r = np.random.default_rng(17); I = "#2a1440"
    for lay, (y, c, d) in enumerate(((0.34, "#c86a9a", "#e88aa0"), (0.18, "#9a4a90", "#c86088"), (0.0, "#5a2c70", "#8a4080"))):
        for i in range(11 - lay):
            x = (i + r.uniform(0.2, 0.8)) * (w - 0.5) / (11 - lay) + 0.2; s = 0.30 + 0.06 * lay; q = r.random()
            if q < 0.72:
                b.fill([(x - s * 0.62, y), (x + s * 0.62, y), (x + s * 0.40, y + s * 0.5), (x, y + s * 1.15), (x - s * 0.40, y + s * 0.5)], d if i % 2 else (BONE, "#f0c060", "#e05a6a")[lay], 0.012, ink=I); b.fill([(x - s * 0.13, y), (x + s * 0.13, y), (x, y + s * 0.75)], I, 0); b.stroke([(x, y + s * 1.1), (x, y + s * 1.6)], 0.012, I, 0); b.fill([(x, y + s * 1.6), (x + s * 0.4, y + s * 1.46), (x, y + s * 1.32)], (RED, GOLD, TEAL)[i % 3], 0)
            else:
                [b.stroke([(x + 0.07 * j, y), (x + 0.09 * j, y + s * (1.3 - 0.08 * j * j))], 0.018, I, 0) or b.fill([(x + 0.09 * j - 0.03, y + s * (1.3 - 0.08 * j * j)), (x + 0.09 * j + 0.03, y + s * (1.3 - 0.08 * j * j)), (x + 0.095 * j, y + s * (1.3 - 0.08 * j * j) + 0.09)], BONE, 0.008, ink=I) for j in range(-2, 3)]
        b.fill(J([(-0.1, -0.1)], [(x, y + 0.05 + (0.055 if k % 2 else 0.0)) for k, x in enumerate(np.linspace(-0.02, w + 0.02, 150 - 30 * lay))], [(w + 0.1, -0.1)]), c, 0)


@pic("wood")
def _wood(b, w, h):
    """Birches at night, 8 x 3, goes on forever: pale trunks, crowns, rows of lit windows, stairs round the trunks."""
    I = "#08222e"; x_, e_ = p4.edge_of(p4.humps(2, w, 22, 0.22, 0.42, 1.95), w); b.fill(J(np.stack([x_, e_], 1), [(w + 0.1, -0.1), (-0.1, -0.1)]), "#134a5c", 0)
    for lay, (n, c, d, tw, top, lf) in enumerate(((13, "#2f7f8c", "#1d5c70", 0.16, 2.35, "#1a5a68"), (9, "#6ab0b0", "#2f7a88", 0.25, 2.62, "#12454e"), (6, "#b8e0d8", "#5aa8a8", 0.40, 2.86, "#0c343c"))):
        r = np.random.default_rng(31 + lay); xs = [(i + 0.5 + r.uniform(-0.28, 0.28)) * w / n for i in range(n)]
        for i, x in enumerate(xs):
            t = tw * r.uniform(0.8, 1.2); x = min(max(x, t), w - t); b.fill([(x - t * 0.75, -0.1), (x - t * 0.45, 0.4), (x - t * 0.38, 3.1), (x + t * 0.38, 3.1), (x + t * 0.45, 0.4), (x + t * 0.75, -0.1)], c, 0.012, ink=I); b.fill([(x + t * 0.05, -0.1), (x + t * 0.12, 3.1), (x + t * 0.38, 3.1), (x + t * 0.45, 0.4), (x + t * 0.75, -0.1)], d, 0)
            for y in np.arange(0.2, 2.6, 0.24 + 0.05 * lay):
                u = x + r.uniform(-0.28, 0.16) * t; b.stroke([(u, y), (u + t * 0.24, y + 0.01)], [0.004, 0.05 * tw / 0.3, 0.004], I, 0.3)
            if (i + lay) % 2 == 0:
                for j in range(1 + (lay > 0)):
                    y = 0.55 + 0.85 * j + r.uniform(0, 0.5); b.fill(J([(x - t * 0.20, y), (x + t * 0.20, y)], oval(x, y + t * 0.34, t * 0.20, t * 0.20, 0, 8, 0, 180)), "#ffd27a", 0.012, ink=I); b.fill([(x - t * 0.8, y - 0.04), (x + t * 0.8, y - 0.04), (x + t * 0.7, y - 0.10), (x - t * 0.7, y - 0.10)], "#7a5a5a", 0.010, ink=I)
        for i in range(n * 3):
            x = r.uniform(0, w); y = 2.62 - 0.12 * lay + r.uniform(-0.12, 0.30); q = r.uniform(0.22, 0.42); [b.disc(x + s, y, q, lf, 0) for s in (-w, 0, w)]
    r = np.random.default_rng(5)
    for a in range(5):                                                       # strings of lanterns from trunk to trunk
        x0 = r.uniform(0, w - 2.2); y0 = r.uniform(0.7, 1.9); p = [(x0 + 2.2 * t, y0 - 0.5 * t * (1 - t) * 1.4 + 0.2 * t) for t in np.linspace(0, 1, 13)]; b.stroke(p, 0.010, I, 0); [b.disc(x, y - 0.03, 0.036, ("#ffe08a", "#ffb04a", "#ff8ab0")[j % 3], 0) for j, (x, y) in enumerate(p[1:-1])]


@pic("rockhome")
def _rockhome(b, w, h):
    """HOARD ROCK's mountain, 4 x 3: two horns of stone, a mouth of light, stairs, cables as thick as houses going in."""
    I = "#3a1c60"; q = J([(0.0, -0.1), (0.10, 0.30), (0.50, 0.72), (0.72, 1.10), (0.92, 1.30)], [(1.02, 1.80), (0.94, 2.30), (1.06, 2.90), (1.30, 2.20), (1.46, 2.06)], [(1.70, 2.22), (2.02, 2.16), (2.28, 2.26)], [(2.52, 2.06), (2.72, 2.24), (3.00, 2.94), (3.06, 2.28), (2.98, 1.80)], [(3.14, 1.24), (3.40, 0.86), (3.76, 0.36), (4.0, -0.1)]); b.fill(q, "#8a48b0", 0.03, ink=I); m = b.mask(q); old = b.clip; b.clip = m
    b.fill([(0.0, -0.1), (0.6, 0.8), (1.0, 1.4), (1.06, 2.9), (1.24, 1.9), (1.10, 1.0), (1.50, 0.3), (1.30, -0.1)], "#c070c8", 0); b.fill([(1.46, 2.06), (1.70, 2.22), (1.90, 1.8), (1.70, 1.3), (1.40, 1.6)], "#c070c8", 0); b.fill([(2.72, 2.24), (3.0, 2.94), (2.94, 2.2), (2.86, 1.7), (2.70, 1.9)], "#c070c8", 0); b.fill([(3.98, -0.1), (3.2, 1.2), (3.0, 1.8), (2.7, 1.0), (2.9, 0.4), (2.6, -0.1)], "#643290", 0); r = np.random.default_rng(4)
    for _ in range(16):
        x, y = r.uniform(0.6, 3.4), r.uniform(0.2, 1.8); b.stroke([(x, y), (x + 0.10, y - 0.16), (x + 0.04, y - 0.30)], [0.02, 0.012, 0.004], I, 0.3)
    b.clip = old; b.fill(smooth([(1.50, 0.40), (1.46, 0.86), (1.72, 1.14), (2.02, 1.20), (2.32, 1.12), (2.56, 0.84), (2.50, 0.40)], 6), "#ff7a3a", 0.03, ink=I); b.fill(smooth([(1.62, 0.40), (1.62, 0.80), (1.86, 0.98), (2.18, 0.98), (2.42, 0.78), (2.40, 0.40)], 6), "#ffd05a", 0); [b.fill([(x, 1.22 - 0.35 * abs(x - 2.0)), (x + 0.13, 1.22 - 0.35 * abs(x - 1.9)), (x + 0.07, 0.92 - 0.2 * abs(x - 2.0))], "#e8c8f0", 0.014, ink=I) for x in (1.60, 1.80, 2.06, 2.26)]
    [b.disc(x, 1.66, 0.12, "#ffd05a", 0.03, ink=I) or b.disc(x, 1.66, 0.05, I, 0) for x in (1.74, 2.30)]; [b.stroke(smooth(p, 6, False), 0.05, "#2a1440", 0.1) for p in (((0.2, 0.05), (0.9, 0.35), (1.3, 0.16), (1.75, 0.46)), ((3.8, 0.05), (3.2, 0.32), (2.8, 0.14), (2.3, 0.46)))]; [b.stroke([(1.9 - 0.06 * i, 0.40 - 0.06 * i), (2.14 + 0.06 * i, 0.40 - 0.06 * i)], 0.02, "#f0b8d8", 0) for i in range(7)]


@pic("moon")
def _moon(b, w, h):
    """The moon over the elves, 2 x 2: old, friendly, with a scratch like a record."""
    b.disc(1, 1, 0.95, "#fdf6d8", 0.0); b.disc(1, 1, 0.84, "#fffdf0", 0); [b.disc(x, y, q, "#e8dcb8", 0) for x, y, q in ((0.62, 1.26, 0.17), (1.34, 1.36, 0.10), (1.42, 0.72, 0.20), (0.86, 0.56, 0.11), (0.50, 0.80, 0.07))]; [b.stroke(oval(1, 1, r, None, 0, 18, a, a + 70), [0.004, 0.022, 0.004], "#d8c898", 0) for r, a in ((0.70, 20), (0.60, 200), (0.48, 110))]


@pic("sun")
def _sun8(b, w, h):
    """The sun of the kingdom, 2 x 2: a gold record with rays of paper."""
    b.fill([(1 + (0.98 if i % 2 == 0 else 0.80) * math.cos(i * math.pi / 22), 1 + (0.98 if i % 2 == 0 else 0.80) * math.sin(i * math.pi / 22)) for i in range(44)], "#ffb04a", 0); [b.disc(1, 1, q, c, 0) for q, c in ((0.78, "#ffc85a"), (0.66, "#ffdc7a"), (0.54, "#ffeeae"), (0.42, "#fffbe8"))]


@pic("flock")
def _flock(b, w, h):
    """Dragons on their way home, 2 x 1."""
    for x, y, s in ((0.40, 0.62, 0.34), (1.02, 0.34, 0.24), (1.52, 0.70, 0.28), (1.78, 0.24, 0.16)):
        b.fill([(x + s * u, y + s * v) for u, v in ((-1.0, 0.45), (-0.55, 0.30), (-0.20, 0.02), (0.0, 0.10), (0.24, 0.02), (0.55, 0.42), (1.05, 0.62), (0.72, 0.22), (0.62, -0.10), (0.36, -0.06), (0.16, -0.16), (0.42, -0.48), (0.06, -0.20), (-0.16, -0.14), (-0.34, -0.10), (-0.50, -0.14), (-0.66, 0.16))], "#5a2c80", 0)


@pic("bank8")
def _bank8(b, w, h):
    """Clouds like the ones on a record sleeve, 8 x 1, go on forever."""
    for (seed, n, lo, hi, y), c, d in zip(((3, 12, 0.22, 0.40, 0.42), (5, 10, 0.18, 0.32, 0.22)), ("#ffe0c8", "#f8b8c8"), ("#f0a0b8", "#c880c0")):
        D = p4.humps(seed, w, n, lo, hi, y); x, e = p4.edge_of(D, w); P = J(np.stack([x, e], 1), [(w + 0.1, -0.1), (-0.1, -0.1)]); b.fill(P, c, 0); m = b.mask(P); old = b.clip; b.clip = m; x2, e2 = p4.edge_of([(a + 0.08, v - 0.12, r * 0.92) for a, v, r in D], w); b.fill(J(np.stack([x2, e2], 1), [(w + 0.1, -0.1), (-0.1, -0.1)]), d, 0); b.clip = old; b.stroke(np.stack([x, e], 1), 0.018, "#6a3a8a", 0.25)


# =============================================================================================== on walls and floors
@pic("claw")
def _claw(b, w, h):
    """Four claws went by here, 1 x 1."""
    [b.fill(smooth([(0.14 + 0.18 * i, 0.94 - 0.05 * i), (0.22 + 0.19 * i, 0.60), (0.20 + 0.17 * i, 0.10 + 0.05 * i), (0.28 + 0.19 * i, 0.56), (0.24 + 0.18 * i, 0.92 - 0.05 * i)], 5), "#3a2050", 0) for i in range(4)]


@pic("coins")
def _coins(b, w, h):
    """A few coins nobody picked up, 2 x 1."""
    r = np.random.default_rng(6)
    for _ in range(17):
        x, y = np.clip(r.normal(1, 0.42), 0.12, 1.88), np.clip(r.normal(0.5, 0.20), 0.12, 0.88); b.disc(x, y, 0.085, GOLD, 0.016, ry=0.070); b.stroke(oval(x, y, 0.055, 0.044, 0, 12, 0, 360), 0.010, "#b8741c", 0)


@pic("crestfloor")
def _crestfloor(b, w, h):
    """A big sign laid into the floor, 2 x 2: a pick in a ring of strings."""
    b.disc(1, 1, 0.98, "#f0b84a", 0.03); b.disc(1, 1, 0.86, "#8a2050", 0.03); [b.stroke([(1 + 0.84 * math.cos(a), 1 + 0.84 * math.sin(a)), (1 + 0.50 * math.cos(a + 0.5), 1 + 0.50 * math.sin(a + 0.5))], 0.022, "#f0b84a", 0) for a in np.arange(18) * math.pi / 9]; b.disc(1, 1, 0.50, "#f0b84a", 0.03); b.fill(pickshape(1, 0.98, 0.36), "#8a2050", 0.02); crown(b, 1, 0.98, 0.26, "#f0b84a", 0.014)


# =============================================================================================== sheets and materials
SURFACES = {"rock": (p5.rock, 5.0, 1024), "ashlar": (ashlar, 2.5, 512), "cobble": (cobble, 2.5, 512), "slabs": (slabs, 2.5, 512), "turf": (turf, 2.5, 512), "hoard": (hoard, 2.5, 1024), "scales": (scales, 2.5, 512), "bark": (bark, 2.5, 512), "leaves": (leaves, 2.5, 512), "books": (books, 2.5, 512), "grille": (grille, 0.625, 256), "planks": (pp.planks, 2.5, 512), "tin": (pp.tin, 2.5, 512)}
PROPS = {"tapestry": (0, 0, 4, 2), "platter": (4, 0, 2, 2), "cone": (6, 0, 2, 2), "banner:0": (0, 2, 1, 2), "banner:1": (1, 2, 1, 2), "banner:2": (2, 2, 1, 2), "banner:3": (3, 2, 1, 2), "knobs": (4, 2, 4, 1), "shield:0": (4, 3, 1, 1), "shield:1": (5, 3, 1, 1), "shield:2": (6, 3, 1, 1), "shield:3": (7, 3, 1, 1),
         "horns": (0, 4, 1, 2), "sign:0": (1, 4, 1, 1), "sign:1": (2, 4, 1, 1), "sign:2": (3, 4, 1, 1), "crate": (1, 5, 1, 1), "lid": (2, 5, 1, 1), "drum8": (3, 5, 1, 1), "plan": (4, 4, 2, 1), "keys": (6, 4, 2, 1), "runestone:0": (4, 5, 1, 1), "runestone:1": (5, 5, 1, 1), "runestone:2": (6, 5, 1, 1), "runestone:3": (7, 5, 1, 1), "rows": 6}
SCREEN = {"rose": (0, 0, 4, 4), "lancet:0": (4, 0, 1, 3), "lancet:1": (5, 0, 1, 3), "lancet:2": (6, 0, 1, 3), "rune:0": (7, 0, 1, 1), "rune:1": (7, 1, 1, 1), "rune:2": (7, 2, 1, 1), "rune:3": (7, 3, 1, 1), "lit:0": (4, 3, 1, 1), "lit:1": (5, 3, 1, 1), "lit:2": (6, 3, 1, 1), "brew": (0, 4, 2, 2), "rows": 6}
CUT = {"mounts": (0, 0, 8, 2), "wood": (0, 2, 8, 3), "camp": (0, 5, 8, 1), "bank8": (0, 6, 8, 1), "rockhome": (0, 7, 4, 3), "moon": (4, 7, 2, 2), "sun": (6, 7, 2, 2), "flock": (4, 9, 2, 1), "rows": 10}
DECALS = {"moss": (0, 0, 2, 1), "crack": (2, 0, 2, 1), "drips:0": (4, 0, 2, 2), "claw": (6, 0, 1, 1), "crestfloor": (0, 1, 2, 2), "coins": (2, 1, 2, 1), "cobweb": (6, 1, 2, 2), "puddle": (2, 2, 2, 1), "rows": 3}
del DECALS["cobweb"], DECALS["puddle"]
SIZE = {"props": 2048, "screen": 1024, "cut": 2048, "decal": 1024}


def materials(k):
    me = sys.modules[__name__]; base = rev(ink, pp.st); out = pp.out
    for n, (f, m, px) in SURFACES.items():
        tg.GENERATORS["pit8_" + n] = lambda size=px, seed=0, f=f, **_: out(f(size).array(0.0)); k.material(n, "pit8_" + n, m, px, dict(rev=rev(f, Tile, quad) + base))
    tg.GENERATORS["pit_skin"] = lambda size=1024, seed=0, **_: out(k.frames.skin.paint()); k.material("trim", "pit_skin", 1.0, 1024, dict(rev=base)); k.material("cloth", "pit_skin", 1.0, 1024, dict(rev=base), cull="off", transparency="cutout", alpha_cutoff=0.5)
    src = rev(ink, pics) + rev(pp) + rev(*[f for n, f in inspect.getmembers(me, inspect.isfunction) if f.__module__ == __name__ and n not in ("materials", *SURFACES)]); k.cells_ = {}; cut = dict(transparency="cutout", alpha_cutoff=0.5)
    for key, lay, kw in (("props", PROPS, {}), ("screen", SCREEN, dict(unshaded=True)), ("cut", CUT, dict(unshaded=True, cull="off", **cut)), ("decal", DECALS, cut)):
        px = SIZE[key]; q = "pit8_" + key; f = pics.cutouts if key in ("decal", "cut") else pics.sheet; tg.GENERATORS[q] = lambda size=px, seed=0, f=f, lay=lay, **_: out(*f(lay, size)); k.material(key, q, 1.0, px, dict(rev=src, layout={a: list(c) if isinstance(c, tuple) else c for a, c in lay.items()}), **kw); c = pics.cells(lay, px)
        if key == "decal":
            k.decals = c
        else:
            k.cells_.update(c); k.sheet_of.update({n: key for n in c})
    k.material("glow", None, unshaded=True, cull="off", transparency="cutout", alpha_cutoff=0.5); k.material("beam", None, unshaded=True, cull="off", transparency="blend"); k.material("dark", None, unshaded=True, tint=(0.05, 0.035, 0.07, 1)); k.unlit |= {"screen", "cut", "dark"}


if __name__ == "__main__":
    from PIL import Image
    to = sys.argv[1]; big = lambda a: Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))                                                        # noqa: E731
    for key, lay, f in (("props", PROPS, pics.sheet), ("screen", SCREEN, pics.sheet), ("cut", CUT, pics.cutouts), ("decal", DECALS, pics.cutouts)):
        if len(sys.argv) < 3 or key in sys.argv[2:]:
            o = f(lay, 1408 if key != "decal" else 1024); a = o[0] if len(o) == 1 else o[0] * o[1][..., None] + np.array([0.55, 0.45, 0.75]) * (1 - o[1][..., None]); big(a).save("%s/%s.png" % (to, key))
    if len(sys.argv) < 3 or "surf" in sys.argv[2:]:
        S = [np.asarray(big(f(360).array(0.0))) for n, (f, _, _) in SURFACES.items() if n not in ("rock", "tin", "planks")]; S += [S[0] * 0] * (-len(S) % 5); Image.fromarray(np.concatenate([np.concatenate(S[i:i + 5], 1) for i in range(0, len(S), 5)], 0)).save(to + "/surf.png")

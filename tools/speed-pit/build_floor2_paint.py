"""build_floor2_paint - surfaces and pictures of DEATH BY CATERING. Same brush as pitkit_paint, all shapes our own, no words, no numbers.
A surface is white paper with black ink on a Tile in meters (the room gives the color); a picture is f(b, w, h[, q]) on a canvas of w x h cells, y up.
Look at the sheets: python3 build_floor2_paint.py <folder>"""
import inspect
import math
import sys

import numpy as np
from PIL import Image

import pitkit_paint as pp
from pitkit_paint import BLACK, BONE, HOT, NAVY, PAPER, R, SEA, Tile, curtain_back, frame, g, hand, oval, pic, pics, quad, rev, smooth, tg

TOM, GOLD, CREAM, COP, ICE, MINT, PLUM, LIME, SALMON, INK2 = "#e8452e", "#f2b632", "#fff2d8", "#d8743a", "#9fe4ff", "#a8f0d8", "#5a2a68", "#a8e03a", "#ff9a78", "#2a1f3e"


# =============================================================================================== surfaces that repeat
def gloss(px):
    """Glazed brick tiles, laid like in a station: a hard slip of light on every one."""
    b = Tile(2.5, px, BLACK, 101); r = np.random.default_rng(101); W, H = 2.5 / 6, 2.5 / 12
    for j in range(12):
        for i in range(6):
            x = i * W + (W / 2 if j % 2 else 0); y = j * H; v = float(r.choice([0.84, 0.91, 0.96], p=[0.2, 0.4, 0.4])); b.fill(quad(x + 0.007, y + 0.007, x + W - 0.007, y + H - 0.007, r, 0.002, 0.014), g(v), 0)
            b.fill([(x + 0.02, y + 0.016), (x + W - 0.02, y + 0.016), (x + W - 0.035, y + 0.040), (x + 0.035, y + 0.040)], g(v * 0.74), 0); b.fill([(x + 0.03, y + H - 0.035), (x + W * 0.62, y + H - 0.035), (x + W * 0.55, y + H - 0.058), (x + 0.03, y + H - 0.058)], g(1.0), 0)
            if r.random() < 0.3:
                b.fill([(x + W * 0.70, y + 0.05), (x + W * 0.78, y + 0.05), (x + W * 0.90, y + H - 0.03), (x + W * 0.82, y + H - 0.03)], g(1.0), 0)
            if r.random() < 0.06:
                b.stroke([(x + 0.04, y + 0.03), (x + 0.16, y + 0.10), (x + 0.20, y + 0.07), (x + 0.33, y + H - 0.02)], [0.010, 0.004], BLACK, 0.2)
    f = b.wave(6); b.dotted(lambda x, y: np.clip(f(x, y) * 1.3 - 0.86, 0, 0.45), g(0.62), 56); return b


def hexes(px):
    """Six-sided floor stones with a flower here and there."""
    b = Tile(2.5, px, BLACK, 103); r = np.random.default_rng(103); W, H = 2.5 / 12, 2.5 / 14; flower = {(3, 3), (9, 10)}
    for j in range(14):
        for i in range(12):
            x, y = (i + (0.5 if j % 2 else 0)) * W, (j + 0.5) * H; near = any(abs((i + 0.5 * (j % 2)) - (c + 0.5 * (d % 2))) <= 1.01 and abs(j - d) <= 1 and (abs(j - d) == 0 or abs((i + 0.5 * (j % 2)) - (c + 0.5 * (d % 2))) < 0.6) for c, d in flower); v = 0.98 if (i, j) in flower else 0.48 if near else float(r.choice([0.80, 0.87, 0.93]))
            q = [(x + W * 0.5 * a, y + H * c) for a, c in ((0, 0.655), (0.99, 0.325), (0.99, -0.325), (0, -0.655), (-0.99, -0.325), (-0.99, 0.325))]; c = np.array([x, y]); b.fill([c + (np.array(p) - c) * 0.93 for p in q], g(v), 0); b.stroke([(x - W * 0.30, y + H * 0.22), (x - W * 0.05, y + H * 0.40)], 0.012, g(1.0), 0)
    f = b.wave(12, 2); b.dotted(lambda x, y: np.clip(f(x, y) * 1.4 - 0.9, 0, 0.45), g(0.55), 40); return b


def steel(px):
    """Brushed steel: tall sheets, hair-fine lines, one long slanting gleam."""
    b = Tile(2.5, px, BLACK, 105); r = np.random.default_rng(105)
    for i in range(2):
        x = i * 1.25; o = 0.0 if i else 0.625
        for j in range(2):
            y = j * 1.25 + o; v = (0.86, 0.92)[(i + j) % 2]; b.fill(quad(x + 0.010, y + 0.010, x + 1.240, y + 1.240, r, 0.003, 0.05), g(v), 0)
            [b.stroke([(x + a, y + c), (x + a + L, y + c)], 0.005, g(v * k), 0.1) for a, c, L, k in zip(r.uniform(0.04, 0.6, 44), r.uniform(0.04, 1.2, 44), r.uniform(0.15, 0.6, 44), r.choice([0.80, 0.88, 1.12], 44))]
            for u, t in ((0.18, 0.16), (0.40, 0.045)) if (i + j) % 2 else ((0.55, 0.10), (0.70, 0.03)):
                b.fill([(x + u, y + 0.03), (x + u + t, y + 0.03), (x + u + t + 0.42, y + 1.22), (x + u + 0.42, y + 1.22)], g(1.0), 0)
            [b.disc(x + u, y + c, 0.017, g(0.62), 0.008) for u in (0.075, 1.175) for c in (0.075, 1.175)]
    f = b.wave(9); b.dotted(lambda x, y: np.clip(f(x, y) * 1.3 - 0.9, 0, 0.4), g(0.62), 50); return b


def hood(px):
    """The metal over a stove nobody ever cleaned: seams that weep fat, wipe marks, a print of a hand with too many arms."""
    b = Tile(2.5, px, BLACK, 107); r = np.random.default_rng(107)
    for j in range(2):
        for i in range(3):
            W = 2.5 / 3; x, y = i * W + (W / 2 if j else 0), j * 1.25; v = float(r.choice([0.80, 0.88, 0.94])); b.fill(quad(x + 0.010, y + 0.010, x + W - 0.010, y + 1.240, r, 0.004, 0.02), g(v), 0); b.stroke([(x + 0.05, y + 1.17), (x + W - 0.05, y + 1.17)], 0.018, g(v * 0.62), 0.2)
            [b.disc(x + u, y + 1.205, 0.014, g(1.0), 0.008) for u in np.linspace(0.08, W - 0.08, 5)]
            for u in r.uniform(0.08, W - 0.08, 4):                           # fat that runs down
                L = r.uniform(0.18, 0.75); t = r.uniform(0.022, 0.045); b.limb([(x + u, y + 1.16), (x + u + 0.004, y + 1.16 - L * 0.5), (x + u, y + 1.16 - L)], [t * 0.7, t * 0.5, t * 1.5], g(0.42), 0.0); b.stroke([(x + u - t * 0.25, y + 1.14 - L * 0.8), (x + u - t * 0.25, y + 1.14 - L * 0.98)], 0.009, g(1.0), 0)
            if (i + j) % 2:                                                  # somebody wiped once
                c = (x + W * 0.5, y + 0.40); [b.stroke(oval(c[0], c[1], q, q * 0.6, 20, 20, 160, 330), [0.004, 0.022, 0.004], g(1.0), 0.3) for q in (0.18, 0.23, 0.28)]
            [b.disc(x + a, y + c, s, g(0.5), 0) for a, c, s in zip(r.uniform(0.05, W - 0.05, 9), r.uniform(0.05, 0.9, 9), r.uniform(0.006, 0.016, 9))]
    f = b.wave(14); b.dotted(lambda x, y: np.clip(f(x, y) * 1.6 - 0.86, 0, 0.62), g(0.50), 56); return b


def frost(px):
    """Blocks of ice with ferns of frost growing out of the joints."""
    b = Tile(2.5, px, g(0.60), 109); r = np.random.default_rng(109); H = 2.5 / 4; W = 2.5 / 3
    for j in range(4):
        for i in range(3):
            x = i * W + (W / 2 if j % 2 else 0); y = j * H; v = float(r.choice([0.84, 0.90, 0.95])); p = np.array(quad(x + 0.012, y + 0.012, x + W - 0.012, y + H - 0.012, r, 0.012, 0.05)); b.fill(p, g(v), 0)
            b.fill([(x + 0.06, y + H - 0.05), (x + W * 0.45, y + H - 0.05), (x + W * 0.30, y + H - 0.10), (x + 0.06, y + H - 0.16)], g(1.0), 0); u = r.uniform(0.3, 0.6); b.fill([(x + u, y + 0.08), (x + u + 0.07, y + 0.08), (x + u + 0.20, y + 0.36), (x + u + 0.13, y + 0.36)], g(1.0), 0)
            if r.random() < 0.6:
                a = np.array([x + r.uniform(0.2, 0.6), y + r.uniform(0.15, 0.45)]); q = [a]; t = r.uniform(0, 6.3)
                for _ in range(4):
                    t += r.uniform(-0.8, 0.8); q.append(q[-1] + 0.075 * np.array([math.cos(t), math.sin(t)]))
                b.stroke(q, [0.012, 0.008, 0.003], g(0.25), 0.3); b.stroke([q[2], q[2] + 0.07 * np.array([math.cos(t + 1.2), math.sin(t + 1.2)])], [0.008, 0.003], g(0.25), 0.2)
    def fern(p, t, L, w):
        e = p + L * np.array([math.cos(t), math.sin(t)]); b.stroke([p, e], [w, w * 0.4], g(1.0), 0.1)
        if L > 0.07:
            for u in (0.25, 0.45, 0.65, 0.82):
                for s in (-1, 1):
                    fern(p + (e - p) * u, t + s * 0.9, L * 0.42 * (1.15 - u), w * 0.7)
    for x, y, t in ((0.02, 0.63, 0.7), (0.85, 1.26, -0.9), (1.7, 0.02, 1.9), (2.1, 1.9, 2.6), (1.25, 1.9, 0.5), (0.4, 1.9, -1.4)):
        fern(np.array([x, y]), t, r.uniform(0.34, 0.5), 0.022)
    f = b.wave(3, 2); b.dotted(lambda x, y: np.clip(f(x, y) * 1.5 - 0.95, 0, 0.5), g(0.66), 56); return b


def slatwood(px):
    """Upright wooden slats with dark gaps."""
    b = Tile(2.5, px, BLACK, 113); r = np.random.default_rng(113); n = 16; s = 2.5 / n
    for i in range(n):
        x = i * s; v = float(r.choice([0.74, 0.84, 0.93])); b.fill([(x + 0.022, -0.1), (x + s - 0.014, -0.1), (x + s - 0.014, 2.6), (x + 0.022, 2.6)], g(v), 0); b.fill([(x + 0.026, -0.1), (x + 0.044, -0.1), (x + 0.044, 2.6), (x + 0.026, 2.6)], g(1.0), 0); b.fill([(x + s - 0.034, -0.1), (x + s - 0.014, -0.1), (x + s - 0.014, 2.6), (x + s - 0.034, 2.6)], g(v * 0.62), 0)
        for _ in range(2):
            y0 = r.uniform(0, 2.4); b.stroke([(x + 0.085, y0), (x + 0.09, y0 + 0.3), (x + 0.08, y0 + 0.7)], [0.003, 0.010, 0.003], g(0.42), 0.2)
    for y in (0.40, 1.65):                                                   # a string holds them together
        b.stroke([(-0.1, y), (2.6, y)], 0.030, BLACK, 0.1); b.stroke([(-0.1, y + 0.004), (2.6, y + 0.004)], 0.012, g(0.9), 0.1)
    return b


def shoji(px):
    """Paper windows in a black lattice; in one pane somebody poked a hole and looks out."""
    b = Tile(2.5, px, BLACK, 127); r = np.random.default_rng(127); W, H = 2.5 / 8, 2.5 / 6
    for i in range(8):
        for j in range(6):
            x, y = i * W, j * H; e = 0.030 if i % 4 == 0 else 0.013; e1 = 0.030 if i % 4 == 3 else 0.013; b.fill(R(x + e, y + 0.013, x + W - e1, y + H - 0.013), g(0.97 if r.random() < 0.7 else 0.89), 0)
    for x0, y0, t in ((0.55, -0.1, 0.10), (0.80, -0.1, 0.02), (1.95, 0.75, -0.12)):          # bamboo behind the paper
        q = [(x0 + t * k * 0.4, y0 + 0.42 * k) for k in range(5)]; b.stroke(q, 0.035, g(0.80), 0.1)
        for k in range(1, 5):
            for s in (-1, 1):
                b.fill([q[k], (q[k][0] + s * 0.12, q[k][1] + 0.10), (q[k][0] + s * 0.27, q[k][1] + 0.05), (q[k][0] + s * 0.13, q[k][1] + 0.02)], g(0.80), 0)
    for i in range(8):                                                       # the lattice stays in front
        b.stroke([(i * W, -0.1), (i * W, 2.6)], 0.060 if i % 4 == 0 else 0.026, BLACK, 0.04)
    [b.stroke([(-0.1, j * H), (2.6, j * H)], 0.026 if j else 0.060, BLACK, 0.04) for j in range(6)]
    b.fill(pp.ink.jag(oval(1.72, 1.46, 0.062, 0.062, 0, 14), 0.02, 0.05, 3), BLACK, 0); b.disc(1.72, 1.46, 0.036, g(1.0), 0); b.disc(1.727, 1.458, 0.016, BLACK, 0); return b


def tatami(px):
    b = Tile(2.5, px, g(0.86), 131); r = np.random.default_rng(131)
    for x0, y0, x1, y1, up in ((0, 0, 1.25, 2.5, True), (1.25, 0, 2.5, 1.25, False), (1.25, 1.25, 2.5, 2.5, False)):
        b.fill(R(x0, y0, x1, y1), g(0.92 if up else 0.82), 0); n = 25 if up else 25
        for i in range(1, n):
            u = i / n
            if up:
                b.stroke([(x0 + 0.08, y0 + 2.5 * u), (x1 - 0.08, y0 + 2.5 * u)], 0.008, g(0.62), 0.3)
            else:
                b.stroke([(x0 + 1.25 * u, y0 + 0.08), (x0 + 1.25 * u, y1 - 0.08)], 0.008, g(0.58), 0.3)
        for q in ((R(x0, y0, x0 + 0.075, y1), R(x1 - 0.075, y0, x1, y1)) if up else (R(x0, y0, x1, y0 + 0.075), R(x0, y1 - 0.075, x1, y1))):
            b.fill(q, g(0.30), 0)
        for t in np.arange(0.0625, 2.5 if up else 1.25, 0.125):
            for e in (0.0375, 1.2125):
                b.disc(*((x0 + e, y0 + t) if up else (x0 + t, y0 + e)), 0.014, g(0.8), 0)
        b.stroke([(x0, y0), (x1, y0)], 0.014, BLACK, 0.1); b.stroke([(x0, y0), (x0, y1)], 0.014, BLACK, 0.1)
    for _ in range(5):
        x, y = r.uniform(0.2, 2.3, 2); b.stroke([(x, y), (x + 0.12, y + 0.03)], 0.012, g(0.45), 0.4)
    return b


def caustic(px):
    """The net of light that water throws on a ceiling."""
    b = Tile(2.5, px, g(0.58), 137); r = np.random.default_rng(137); P = r.uniform(0, 2.5, (26, 2)); y, x = np.mgrid[0:b.H, 0:b.W].astype(np.float32); x = (x + 0.5) / b.kx; y = 2.5 - (y + 0.5) / b.ky; k = 2 * math.pi / 2.5
    x, y = x + 0.06 * np.sin(k * (2 * y + 0.3)) + 0.03 * np.sin(k * 3 * x), y + 0.06 * np.sin(k * (2 * x + 0.1)); d = np.full((2,) + x.shape, 9.0, np.float32)
    for px_, py_ in P:
        u, v = np.abs(np.mod(x - px_ + 1.25, 2.5) - 1.25), np.abs(np.mod(y - py_ + 1.25, 2.5) - 1.25); q = np.hypot(u, v); far = np.minimum(d[1], np.maximum(q, d[0])); d[1] = np.where(q < d[0], d[0], far); d[0] = np.minimum(d[0], q)
    e = d[1] - d[0]
    for t, c in ((0.11, 0.72), (0.055, 0.88), (0.026, 1.0)):
        b.lay(Image.fromarray((np.clip((t - e) * b.kx * 0.7 + 0.5, 0, 1) * 255).astype(np.uint8)), g(c))
    return b


def panel(px):
    """Coffered wood with a gilt edge and a star in the middle."""
    b = Tile(2.5, px, BLACK, 139); r = np.random.default_rng(139)
    for i in range(2):
        for j in range(2):
            x, y = i * 1.25, j * 1.25; b.fill(R(x + 0.010, y + 0.010, x + 1.24, y + 1.24), g(0.78), 0); b.fill(R(x + 0.12, y + 0.12, x + 1.13, y + 1.13), g(1.0), 0.016); b.fill(R(x + 0.17, y + 0.17, x + 1.08, y + 1.08), g(0.60), 0.012); b.fill([(x + 0.17, y + 1.08), (x + 1.08, y + 1.08), (x + 0.99, y + 0.99), (x + 0.26, y + 0.99)], g(0.40), 0); b.fill(R(x + 0.26, y + 0.26, x + 0.99, y + 0.99), g(0.86), 0.010)
            c = np.array([x + 0.625, y + 0.625]); b.fill([c + (0.26 if k % 2 == 0 else 0.09) * np.array([math.sin(k * math.pi / 4), math.cos(k * math.pi / 4)]) for k in range(8)], g(1.0), 0.014); b.disc(*c, 0.045, g(0.55), 0.010)
            for _ in range(4):
                y0 = y + r.uniform(0.02, 0.10) + r.choice([0, 1.12]); b.stroke([(x + r.uniform(0.05, 0.4), y0), (x + r.uniform(0.6, 1.1), y0)], [0.003, 0.009, 0.003], g(0.5), 0.2)
    return b


def velvet(px):
    """Velvet wallpaper, half-drop: a fish that thinks it is a lily, forks for leaves."""
    b = Tile(2.5, px, g(0.72), 149); H = 1.25
    for i in range(10):
        b.fill(R(i * 0.25, -0.1, i * 0.25 + 0.125, 2.6), g(0.76), 0)
    def motif(x, y, k):
        T = lambda q, s=1: [(x + s * u * k, y + v * k) for u, v in q]; L, C = 0.012, g(1.0)                                                # noqa: E731
        for s in (-1, 1):
            b.stroke(smooth(T([(0.0, -0.50), (0.22, -0.40), (0.36, -0.16), (0.27, 0.02), (0.16, -0.06), (0.22, -0.16)], s), 8, False), [0.012, 0.034, 0.036, 0.020, 0.012], C, 0.05)
            b.stroke(smooth(T([(0.05, 0.36), (0.24, 0.44), (0.36, 0.34), (0.30, 0.22), (0.22, 0.29)], s), 8, False), [0.010, 0.026, 0.026, 0.012], C, 0.05)
            [b.limb(T([(0.30 + e * 0.045, -0.44), (0.33 + e * 0.06, -0.36), (0.33 + e * 0.05, -0.27)], s), [0.022 * k, 0.026 * k, 0.012 * k], C, 0) for e in (-1, 0, 1)]
        b.fill(smooth(T([(0, 0.52), (0.13, 0.28), (0.19, 0.04), (0.11, -0.20), (0.05, -0.30), (0.17, -0.46), (0, -0.40), (-0.17, -0.46), (-0.05, -0.30), (-0.11, -0.20), (-0.19, 0.04), (-0.13, 0.28)]), 6), C, L, g(0.38))
        for j in range(4):
            [b.stroke(oval(x + e * 0.075 * k, y + (-0.12 + 0.085 * j) * k, 0.045 * k, 0.045 * k, 0, 9, 200, 340), 0.012, g(0.45), 0.1) for e in ((-1, 0, 1) if j % 2 else (-0.5, 0.5))]
        [b.disc(x + e * 0.07 * k, y + 0.27 * k, 0.028 * k, g(0.40), 0) for e in (-1, 1)]; b.stroke(oval(x, y + 0.36 * k, 0.05 * k, 0.04 * k, 0, 9, 20, 160), 0.012, g(0.45), 0.1)
    for i in range(3):
        for j in range(2):
            motif((i + 0.5) * 2.5 / 3, (j + 0.5) * H, 1.0); motif(i * 2.5 / 3, j * H, 0.62)
    f = b.wave(21, 2); b.dotted(lambda x, y: np.clip(f(x, y) * 1.3 - 0.9, 0, 0.4), g(0.52), 56); return b


def marble(px):
    """A checkerboard of marble, polished: veins, and the light of the lamps in it."""
    b = Tile(2.5, px, BLACK, 151); r = np.random.default_rng(151); s = 0.625
    for i in range(4):
        for j in range(4):
            x, y = i * s, j * s; dark = (i + j) % 2; v = 0.56 if dark else 0.97; q = R(x + 0.006, y + 0.006, x + s - 0.006, y + s - 0.006); b.fill(q, g(v), 0)
            for _ in range(3):
                a = np.array([x + r.uniform(0.05, 0.3), y + r.uniform(0.05, s - 0.05)]); p = [a]; t = r.uniform(-0.9, 0.9)
                while p[-1][0] < x + s - 0.09 and y + 0.04 < p[-1][1] < y + s - 0.04 and len(p) < 7:
                    t += r.uniform(-0.6, 0.6); t = float(np.clip(t, -1.2, 1.2)); p.append(np.clip(p[-1] + 0.085 * np.array([math.cos(t), math.sin(t)]), [x + 0.02, y + 0.02], [x + s - 0.02, y + s - 0.02]))
                if len(p) > 2:
                    b.stroke(p, [0.012, 0.007, 0.003], g(0.68 if dark else 0.76), 0.4)
            b.fill([(x + 0.05, y + s - 0.04), (x + 0.24, y + s - 0.04), (x + 0.05, y + s - 0.23)], g(0.62 if dark else 1.0), 0); b.stroke([(x + 0.30, y + s - 0.05), (x + 0.06, y + s - 0.29)], 0.012, g(0.62 if dark else 1.0), 0)
    return b


def pad(px):
    """Quilted wall of a lift for the nervous. Somebody bit it."""
    b = Tile(1.25, px, g(0.88), 157); n = 4; s = 1.25 / n
    b.dots(lambda x, y: np.clip(0.75 - 1.6 * np.abs(np.mod((x + y) / s, 1) - 0.15), 0, 0.5) * 0.9, g(0.62), 1.25 / (28 * math.sqrt(2)), 45)
    for k in range(-n, 2 * n + 1):
        for a, c in (((k * s, 0), (k * s + 1.25, 1.25)), ((k * s, 1.25), (k * s + 1.25, 0))):
            super(Tile, b).stroke([a, c], 0.022, BLACK, 0.05); super(Tile, b).stroke([(a[0] + 0.022, a[1]), (c[0] + 0.022, c[1])], 0.012, g(1.0), 0.05)
    for i in range(2 * n + 1):
        for j in range(2 * n + 1):
            if (i + j) % 2 == 0:
                b.disc(i * s / 2, j * s / 2, 0.026, g(0.70), 0.011)
    return b


def cake(px):
    """Sponge, cream, sponge, jam: what the walls of the last kitchen are made of."""
    b = Tile(2.5, px, g(0.74), 163); r = np.random.default_rng(163); k = 2 * math.pi / 2.5; W = lambda y, a, f, p: [(x, y + a * math.sin(k * f * x + p)) for x in np.linspace(-0.1, 2.6, 70)]                                             # noqa: E731
    for x, y, s in zip(r.uniform(0, 2.5, 190), r.uniform(0, 2.5, 190), r.uniform(0.010, 0.034, 190)):
        b.fill(oval(x, y, s, s * 0.72, r.uniform(0, 180), 12), g(0.50), 0); b.stroke(oval(x, y, s, s * 0.72, 0, 8, 200, 330), 0.007, g(0.95), 0)
    for y, t, c, a, f in ((0.52, 0.16, 1.0, 0.022, 4), (1.18, 0.10, 0.40, 0.020, 5), (1.30, 0.10, 1.0, 0.022, 3), (2.02, 0.17, 1.0, 0.024, 5)):
        lo, hi = W(y, a, f, 0.4), W(y + t, a, f + 1, 1.7); b.fill(lo + hi[::-1], g(c), 0); b.stroke(lo, 0.016, BLACK, 0.3); b.stroke(hi, 0.016, BLACK, 0.3); b.stroke([(x, v - t * 0.28) for x, v in hi], [0.012, 0.002, 0.014, 0.002, 0.012], g(1.0 if c < 0.9 else 0.80), 0.3)
        if c > 0.9:                                                          # it runs over a little
            for x in r.uniform(0.1, 2.4, 5):
                L = r.uniform(0.06, 0.17); yy = y + a * math.sin(k * f * x + 0.4); b.fill([(x - 0.045, yy + 0.03), (x - 0.030, yy - L * 0.7), (x, yy - L), (x + 0.030, yy - L * 0.7), (x + 0.045, yy + 0.03)], g(1.0), 0); b.stroke([(x - 0.045, yy), (x - 0.030, yy - L * 0.7), (x, yy - L), (x + 0.030, yy - L * 0.7), (x + 0.045, yy)], 0.013, BLACK, 0.2)
    f = b.wave(5); b.dotted(lambda x, y: np.clip(f(x, y) * 1.4 - 0.9, 0, 0.45), g(0.55), 56); return b


SURF = dict(gloss=(gloss, 2.5, 1024), hex=(hexes, 2.5, 512), steel=(steel, 2.5, 1024), hood=(hood, 2.5, 1024), frost=(frost, 2.5, 1024), slatwood=(slatwood, 2.5, 512), shoji=(shoji, 2.5, 512), tatami=(tatami, 2.5, 512), caustic=(caustic, 2.5, 512),
            panel=(panel, 2.5, 512), velvet=(velvet, 2.5, 1024), marble=(marble, 2.5, 1024), pad=(pad, 1.25, 512), cake=(cake, 2.5, 1024), brick=(pp.brick, 2.5, 512), planks=(pp.planks, 2.5, 512))


# =============================================================================================== the people and things in the pictures
def at(x, y, r=1.0, turn=0.0, flip=1):
    c, s = math.cos(math.radians(turn)), math.sin(math.radians(turn)); return lambda q: [(x + r * (u * flip * c - v * s), y + r * (u * flip * s + v * c)) for u, v in q]


def toque(b, x, y, w, turn=0.0, c=BONE, line=0.035):
    """A cook's hat; (x, y) = middle of its band's lower edge."""
    T = at(x, y, w, turn); b.fill(smooth(T([(-0.42, 0.26), (-0.66, 0.50), (-0.56, 0.86), (-0.24, 0.90), (-0.02, 1.08), (0.26, 0.94), (0.58, 0.90), (0.68, 0.54), (0.42, 0.26)]), 6), c, line, shade=("#cbbfa8", -50, 0.4, 0.05) if line else None); b.fill(T([(-0.44, 0.0), (0.44, 0.0), (0.45, 0.32), (-0.45, 0.32)]), c, line); [b.stroke(T([(u, 0.40), (u * 1.2, 0.70)]), line * 0.7, BLACK, 0.1) for u in (-0.22, 0.05, 0.28)]


def octo(b, x, y, r, c=TOM, d="#a82a34", hat=True, line=0.04, look=(0, 0), mad=True):
    """The chef: a head like a boiled pudding, a mustache that is two more arms, no patience."""
    T = at(x, y, r); b.fill(smooth(T([(-0.62, -0.62), (-0.95, -0.12), (-0.90, 0.48), (-0.50, 0.92), (0, 1.02), (0.50, 0.92), (0.90, 0.48), (0.95, -0.12), (0.62, -0.62), (0, -0.78)]), 6), c, line, shade=(d, -60, 0.5, 0.05)); [b.disc(*T([p])[0], r * q, SALMON, line * 0.5) for p, q in (((0.55, 0.55), 0.09), ((0.70, 0.30), 0.06), ((-0.66, 0.52), 0.07))]
    for s in (-1, 1):
        b.eye(*T([(s * 0.36, 0.14)])[0], r * 0.27, iris=GOLD, look=(look[0], look[1]), line=line * 0.8, slit=True, turn=90)
        if mad:
            b.stroke(T([(s * 0.76, 0.56), (s * 0.12, 0.34)]), [line * 1.6, line * 3.4], BLACK, 0.1)
        b.fill(smooth(T([(0, -0.18), (s * 0.30, -0.12), (s * 0.62, -0.30), (s * 0.94, -0.18), (s * 1.02, 0.06), (s * 0.90, 0.02), (s * 0.80, -0.06), (s * 0.60, -0.10)] if False else [(0, -0.16), (s * 0.34, -0.14), (s * 0.70, -0.34), (s * 1.06, -0.10), (s * 0.98, 0.06), (s * 0.86, -0.12), (s * 0.66, -0.52), (s * 0.24, -0.42), (0, -0.30)]), 5), INK2, line * 0.6)
    b.stroke(oval(*T([(0, -0.74)])[0], r * 0.22, r * 0.14, 0, 12, 25, 155), line, BLACK, 0.1)
    if hat:
        toque(b, *T([(0.04, 0.84)])[0], r * 1.15, -6, line=line)


def arm(b, pts, w0, w1=None, c=TOM, line=0.035, cups=7, side=1, cup=SALMON):
    """An arm of the chef with its cups."""
    w1 = w0 * 0.3 if w1 is None else w1; b.limb(pts, [w0, (w0 + w1) / 2 * 1.05, w1], c, line); p = smooth(pts, 12, False); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; t = np.linspace(0.12, 0.94, cups) * s[-1]
    for q in t:
        a = np.array([np.interp(q, s, p[:, 0]), np.interp(q, s, p[:, 1])]); e = np.array([np.interp(q + 0.02, s, p[:, 0]), np.interp(q + 0.02, s, p[:, 1])]) - a; e = e / max(np.linalg.norm(e), 1e-6); w = w0 + (w1 - w0) * q / s[-1]; b.disc(*(a + side * np.array([-e[1], e[0]]) * w * 0.26), w * 0.17, cup, line * 0.4)


def burst(b, x, y, r, n, c, line=0.035, q=0.55, seed=0, turn=0.0):
    g_ = np.random.default_rng(seed); b.fill([(x + r * (1 if i % 2 == 0 else q) * g_.uniform(0.86, 1.1) * math.cos(math.pi * i / n + turn), y + r * (1 if i % 2 == 0 else q) * g_.uniform(0.86, 1.1) * math.sin(math.pi * i / n + turn)) for i in range(2 * n)], c, line)


def egg(b, x, y, r, turn=0.0, line=0.035, grin=True):
    T = at(x, y, r, turn); b.fill(smooth(T([(-1, 0.1), (-0.7, 0.62), (-0.1, 0.66), (0.35, 0.92), (0.95, 0.5), (0.86, -0.1), (1.0, -0.55), (0.3, -0.72), (-0.35, -0.95), (-0.72, -0.55)]), 6), PAPER, line); b.disc(*T([(0, 0)])[0], r * 0.48, "#ffb52a", line * 0.8)
    if grin:
        [b.disc(*T([(s * 0.17, 0.12)])[0], r * 0.07, BLACK, 0) for s in (-1, 1)]; b.stroke(oval(*T([(0, 0.0)])[0], r * 0.26, r * 0.22, turn, 12, 195, 345), line * 0.9, BLACK, 0.1)


def pan(b, x, y, r, turn=0.0, c="#4a4560", line=0.045):
    T = at(x, y, r, turn); b.fill(T([(0.85, -0.13), (2.35, -0.10), (2.40, 0.10), (0.85, 0.13)]), "#b8743a", line); b.disc(x, y, r, c, line); b.disc(x, y, r * 0.78, "#6a6488", line * 0.7); b.stroke(oval(x, y, r * 0.60, None, 0, 14, 110, 190), line, "#c8c0e8", 0.1)


def toast(b, x, y, r, turn=0.0, line=0.035, half=0, face=True):
    T = at(x, y, r, turn); q = [(-0.72, -0.85), (0.72, -0.85), (0.76, 0.15), (0.95, 0.45), (0.75, 0.80), (0.0, 0.90), (-0.75, 0.80), (-0.95, 0.45), (-0.76, 0.15)]
    if half:
        q = [(0.02, -0.85), (0.72, -0.85), (0.76, 0.15), (0.95, 0.45), (0.75, 0.80), (0.10, 0.90), (-0.06, 0.5), (0.10, 0.1), (-0.06, -0.4)] if half > 0 else [(-0.72, -0.85), (-0.10, -0.85), (-0.16, -0.4), (0.0, 0.1), (-0.16, 0.5), (0.0, 0.90), (-0.75, 0.80), (-0.95, 0.45), (-0.76, 0.15)]
    b.fill(T(q), "#c87a34", line); c = np.array(q).mean(0); b.fill(T([c + (np.array(p) - c) * 0.80 for p in q]), "#ffd88a", 0)
    if face and not half:
        [b.disc(*T([(s * 0.28, 0.20)])[0], r * 0.10, BLACK, 0) for s in (-1, 1)]; b.stroke(T([(-0.30, -0.28), (0.30, -0.28)]), line, BLACK, 0.2)


def fish(b, x, y, r, c, d, turn=0.0, flip=1, line=0.035, dead=False):
    T = at(x, y, r, turn, flip); b.fill(T([(-0.72, 0.0), (-1.18, 0.42), (-1.06, 0.0), (-1.18, -0.42)]), d, line); b.fill(smooth(T([(-0.85, 0.0), (-0.30, 0.44), (0.35, 0.46), (0.92, 0.02), (0.35, -0.42), (-0.30, -0.40)]), 6), c, line); b.fill(smooth(T([(-0.10, 0.42), (-0.20, 0.70), (0.30, 0.44)]), 5), d, line * 0.8); [b.stroke(oval(*T([(u, v)])[0], r * 0.13, None, turn, 8, 110 if flip > 0 else -70, 250 if flip > 0 else 70), line * 0.6, BLACK, 0.1) for u, v in ((0.10, 0.12), (0.10, -0.14), (-0.18, 0.0), (-0.44, 0.10), (-0.44, -0.10))]
    p = T([(0.52, 0.10)])[0]
    if dead:
        [b.stroke([(p[0] - 0.09 * r, p[1] - s * 0.09 * r), (p[0] + 0.09 * r, p[1] + s * 0.09 * r)], line, BLACK, 0.1) for s in (-1, 1)]
    else:
        b.disc(*p, 0.13 * r, PAPER, line * 0.7); b.disc(*p, 0.05 * r, BLACK, 0)
    b.stroke(oval(*T([(0.80, -0.14)])[0], r * 0.14, None, 0, 8, 30, 150), line * 0.8, BLACK, 0.1)


def note(b, x, y, r, c=BLACK, turn=0.0, line=0.0):
    T = at(x, y, r, turn); b.stroke(T([(0.28, -0.6), (0.28, 0.72)]), 0.13 * r, c, 0.05); b.fill(smooth(T([(0.24, 0.80), (0.80, 0.50), (0.74, 0.05), (0.60, 0.36), (0.24, 0.42)]), 5), c, line); b.fill(oval(*T([(0.02, -0.62)])[0], 0.34 * r, 0.25 * r, turn + 20), c, line)


def cloche(b, x, y, r, c="#c8d4e0", line=0.04):
    b.fill(np.concatenate([oval(x, y, r, r * 0.92, 0, 24, 0, 180), [(x - r, y)]]), c, line, shade=("#8a94b0", -40, 0.45, 0.05)); b.disc(x, y + r * 1.02, r * 0.13, c, line * 0.8); b.fill(R(x - r * 1.18, y - r * 0.14, x + r * 1.18, y), c, line); b.stroke(oval(x, y, r * 0.72, r * 0.66, 0, 12, 110, 165), line * 1.4, PAPER, 0.1)


# =============================================================================================== pictures: how to use the tools
@pic("poster_pan")
def _poster_pan(b, w, h):
    """Bat it back to where it came from."""
    curtain_back(b, w, h, "#3fc4b4", "#2aa598"); b.stroke(smooth([(0.42, 0.40), (0.95, 0.34), (1.36, 0.62), (1.50, 1.06)], 10, False), [0.30, 0.22, 0.02], "#c8fff0", 0.05); burst(b, 1.18, 1.18, 0.44, 11, "#fff0a0", 0.04, 0.6, 3); pan(b, 0.74, 0.86, 0.36, 232); hand(b, 0.30, 0.31, 0.17, -40, 1, cuff=TOM); egg(b, 1.42, 1.50, 0.27, 20)
    [b.stroke([(1.17 - 0.09 * i, 1.30 + 0.09 * i), (1.02 - 0.06 * i, 1.12 + 0.10 * i)], [0.05, 0.015], BLACK, 0.1) for i in range(3)]; [b.stroke([(x, y), (x + 0.13, y + 0.13)], [0.02, 0.05], BLACK, 0.1) for x, y in ((1.70, 1.66), (1.74, 1.52), (1.56, 1.76))]; frame(b, w, h, 0.06)


@pic("poster_cleaver")
def _poster_cleaver(b, w, h):
    """Throw it, it bites; squeeze, it flies home."""
    curtain_back(b, w, h, "#ff7a4a", "#f05a34")
    [b.disc(1.62, 1.30, q, c, 0.035) for q, c in ((0.34, PAPER), (0.23, TOM), (0.11, PAPER))]; T = at(1.24, 1.36, 0.42, 18); b.fill(T([(-0.62, -0.34), (0.62, -0.34), (0.72, 0.42), (-0.62, 0.42)]), "#dbe6f2", 0.045, shade=("#93a4c4", -60, 0.4, 0.05)); b.disc(*T([(-0.44, 0.24)])[0], 0.045, BLACK, 0); b.fill(T([(-0.62, 0.10), (-1.42, 0.14), (-1.46, 0.38), (-0.62, 0.36)]), "#8a4a34", 0.04); b.stroke(T([(-0.5, -0.24), (0.55, -0.24)]), 0.03, PAPER, 0.1)
    hand(b, 0.36, 0.40, 0.19, -30, 1, cuff=NAVY); p = smooth([(1.30, 0.98), (1.20, 0.58), (0.90, 0.40), (0.72, 0.42)], 10, False); b.stroke(p, 0.11, BLACK, 0.05); b.fill([(0.80, 0.64), (0.80, 0.20), (0.52, 0.42)], BLACK, 0); b.stroke(p, 0.045, PAPER, 0.0); b.fill([(0.77, 0.55), (0.77, 0.29), (0.61, 0.42)], PAPER, 0)
    q = smooth([(0.34, 0.72), (0.40, 1.16), (0.60, 1.44)], 10, False); [b.stroke(q[i:i + 5], 0.05, BLACK, 0.05) for i in range(0, len(q) - 4, 8)]; frame(b, w, h, 0.06)


@pic("poster_katana")
def _poster_katana(b, w, h):
    """One clean line, two half slices of toast."""
    curtain_back(b, w, h, "#5a5ad8", "#4a46bc"); b.disc(1.0, 1.10, 0.66, TOM, 0.05); toast(b, 0.62, 1.34, 0.42, 24, 0.045, -1); toast(b, 1.22, 0.92, 0.42, 6, 0.045, 1)
    b.fill([(0.36, 0.44), (0.45, 0.36), (1.62, 1.66), (1.74, 1.86), (1.55, 1.75)], "#e8f2ff", 0.045); b.stroke([(0.52, 0.52), (1.56, 1.70)], 0.022, "#8aa0d0", 0.05); b.fill(at(0.42, 0.42, 0.17, 48)([(-0.25, -0.9), (0.25, -0.9), (0.25, 0.9), (-0.25, 0.9)]), GOLD, 0.035); b.limb([(0.40, 0.40), (0.24, 0.22), (0.13, 0.10)], [0.11, 0.11, 0.11], NAVY, 0.035); hand(b, 0.27, 0.25, 0.15, 130, 1, cuff=HOT)
    burst(b, 1.60, 0.52, 0.20, 7, "#fff0a0", 0.03, 0.4, 2); [b.disc(x, y, 0.03, "#ffd88a", 0.015) for x, y in ((0.98, 1.44), (1.08, 0.62), (0.84, 0.86), (1.30, 1.46))]; frame(b, w, h, 0.06)


@pic("poster_hotsauce")
def _poster_hotsauce(b, w, h):
    """Squeeze: fire comes out."""
    curtain_back(b, w, h, "#ffd24a", "#f7b52e"); T = at(0.46, 0.72, 0.42, -62)
    b.fill(smooth([(0.78, 1.00), (1.20, 1.44), (1.70, 1.66), (1.90, 1.32), (1.78, 1.00), (1.60, 0.62), (1.20, 0.80)], 8), TOM, 0.045); b.fill(smooth([(0.84, 1.00), (1.20, 1.28), (1.56, 1.40), (1.62, 1.12), (1.36, 0.94)], 8), "#ff9a2a", 0); b.fill(smooth([(0.90, 1.00), (1.18, 1.16), (1.40, 1.18), (1.22, 1.00)], 8), "#fff0a0", 0)
    b.fill(smooth(T([(-0.46, -0.9), (0.46, -0.9), (0.42, 0.0), (0.30, 0.42), (0.16, 0.62), (-0.16, 0.62), (-0.30, 0.42), (-0.42, 0.0)]), 5), "#d8302a", 0.045); b.fill(T([(-0.18, 0.60), (0.18, 0.60), (0.08, 1.02), (-0.08, 1.02)]), "#4aa03a", 0.04); b.fill(T([(-0.45, -0.66), (0.45, -0.66), (0.43, -0.02), (-0.43, -0.02)]), PAPER, 0.03); c = T([(0, -0.34)])[0]; b.fill(pp.ink.jag(oval(*c, 0.075, 0.09), 0.05, 0.07, 2), TOM, 0.02); hand(b, 0.38, 0.46, 0.18, -70, 1, cuff=SEA)
    q = at(1.52, 0.42, 0.26); b.fill(q([(-0.42, 0.1), (0.42, 0.1), (0.0, -1.1)]), COP, 0.035); b.fill(smooth(q([(-0.62, 0.05), (-0.55, 0.62), (0.05, 0.92), (0.60, 0.55), (0.62, 0.05), (0.36, -0.14), (0.12, 0.06), (-0.22, -0.22), (-0.36, 0.02)]), 5), "#ffc0d8", 0.035); [b.disc(*q([(s * 0.22, 0.44)])[0], 0.028, BLACK, 0) for s in (-1, 1)]; b.disc(*q([(0, 0.16)])[0], 0.045, BLACK, 0, ry=0.06); frame(b, w, h, 0.06)


@pic("poster_pump12")
def _poster_pump12(b, w, h):
    """Wait for the eye. Then pull and push."""
    curtain_back(b, w, h, "#8ee07a", "#6cc85c"); T = at(0.92, 0.66, 1.0, 14)
    b.fill(T([(-0.80, -0.26), (-0.34, -0.10), (-0.34, 0.08), (-0.78, 0.02)]), "#8a4a34", 0.04); b.fill(T([(-0.36, -0.10), (0.04, -0.10), (0.04, 0.10), (-0.36, 0.10)]), "#4a4560", 0.04); b.fill(T([(0.02, 0.0), (0.86, 0.0), (0.86, 0.09), (0.02, 0.09)]), "#6a6488", 0.035); b.fill(T([(0.02, -0.10), (0.74, -0.10), (0.74, 0.0), (0.02, 0.0)]), "#4a4560", 0.03); b.fill(T([(0.22, -0.15), (0.60, -0.15), (0.60, 0.02), (0.22, 0.02)]), COP, 0.035); [b.stroke(T([(u, -0.13), (u, 0.0)]), 0.02, BLACK, 0) for u in (0.31, 0.41, 0.51)]
    hand(b, *T([(-0.32, -0.20)])[0], 0.15, 20, 1, cuff=NAVY); hand(b, *T([(0.40, -0.20)])[0], 0.15, 14, -1, cuff=NAVY); b.stroke(T([(0.20, -0.46), (0.62, -0.46)]), 0.05, BLACK, 0.05); [b.fill(T([(q, -0.46), (q - s * 0.11, -0.38), (q - s * 0.11, -0.54)]), BLACK, 0) for q, s in ((0.10, -1), (0.72, 1))]
    b.fill(oval(1.40, 1.36, 0.42, 0.13), "#4a6a78", 0.04); b.fill(oval(1.40, 1.36, 0.32, 0.08), BLACK, 0); arm(b, [(1.10, 1.36), (0.92, 1.60), (1.06, 1.80), (0.94, 1.88)], 0.12, 0.05, "#8a5ad8", 0.03, 4, 1, "#d0b0ff"); b.eye(1.44, 1.56, 0.22, iris=TOM, look=(-0.3, -0.5), line=0.04); burst(b, 0.30, 1.52, 0.17, 6, PAPER, 0.03, 0.45, 5); frame(b, w, h, 0.06)


# =============================================================================================== pictures: the chef's taste
@pic("chef")
def _chef(b, w, h):
    """The chef, painted by the chef."""
    b.fill(R(-1, -1, w + 1, h + 1), "#1f6a5c", 0); b.dots(lambda x, y: np.clip(np.hypot(x - 1, y - 1.1) * 0.95 - 0.35, 0, 0.8), "#123c40", 0.07)
    b.fill(smooth([(0.10, -0.2), (0.24, 0.42), (0.62, 0.66), (1.38, 0.66), (1.76, 0.42), (1.90, -0.2)], 6), PAPER, 0.05); b.stroke([(1.0, 0.0), (1.0, 0.55)], 0.03, BLACK, 0.1); [b.disc(1.0 + s * 0.12, y, 0.032, GOLD, 0.018) for s in (-1, 1) for y in (0.14, 0.32)]; [b.disc(x, y, 0.075, GOLD, 0.03) or b.fill([(x - 0.05, y + 0.05), (x + 0.05, y + 0.05), (x + 0.06, y + 0.20), (x - 0.06, y + 0.20)], c, 0.02) for x, y, c in ((0.46, 0.22, TOM), (0.66, 0.28, SEA), (0.34, 0.06, PLUM))]
    octo(b, 1.0, 0.98, 0.40, line=0.045, look=(0.4, -0.1)); arm(b, [(1.70, 0.20), (1.86, 0.62), (1.62, 0.92), (1.70, 1.20)], 0.17, 0.09, TOM, 0.035, 5, 1); T = at(1.70, 1.26, 0.30, 4); b.fill(T([(-0.07, -0.6), (0.07, -0.6), (0.09, 0.4), (-0.09, 0.4)]), "#e8eef8", 0.028); [b.fill(T([(u - 0.045, 0.38), (u + 0.045, 0.38), (u + 0.045, 1.1), (u - 0.045, 1.1)]), "#e8eef8", 0.022) for u in (-0.20, 0.0, 0.20)]; b.fill(T([(-0.26, 0.28), (0.26, 0.28), (0.26, 0.46), (-0.26, 0.46)]), "#e8eef8", 0.024)
    arm(b, [(0.28, 0.20), (0.10, 0.66), (0.36, 0.96), (0.28, 1.22)], 0.17, 0.09, TOM, 0.035, 5, -1); T = at(0.30, 1.42, 0.30, 24); b.fill(T([(-0.05, -0.2), (0.05, -0.2), (0.06, 0.75), (-0.06, 0.75)]), "#c98a4a", 0.022); b.fill(smooth(T([(-0.26, -0.62), (-0.18, -0.34), (-0.25, -0.12), (0, 0.0), (0.25, -0.12), (0.18, -0.34), (0.26, -0.62), (0, -0.78)]), 5), GOLD, 0.03); b.stroke(T([(-0.34, -0.10), (0.0, -0.34), (0.10, -0.22), (0.36, -0.60)]), 0.035, BLACK, 0.2)
    frame(b, w, h, 0.05); frame(b, w, h, 0.03)


@pic("wave")
def _wave(b, w, h):
    """A wave of soup with sushi riding on it. A frieze, 4 x 1."""
    b.fill(R(-1, -1, w + 1, h + 1), "#ffe2a8", 0); b.rays(3.1, 0.55, 18, 0.0, 9, "#ffd080", 1, 0.5); b.disc(3.1, 0.55, 0.26, TOM, 0.035)
    for k, (y, c, d) in enumerate(((0.46, "#5a7ae0", 0.0), (0.30, "#3f5ac8", 0.31), (0.12, "#2f3fa0", 0.12))):
        x = -0.3 + d; q = [(-0.5, -0.5), (-0.5, y)]
        while x < 4.6:                                                       # crests that curl over
            q += [(x, y - 0.03), (x + 0.20, y + 0.05), (x + 0.33, y + 0.22), (x + 0.50, y + 0.24), (x + 0.58, y + 0.12), (x + 0.50, y + 0.08), (x + 0.47, y + 0.13), (x + 0.42, y + 0.10), (x + 0.46, y - 0.01)]; x += 0.62
        b.fill(q + [(4.8, y), (4.8, -0.5)], c, 0.032); x = -0.3 + d
        while x < 4.6:
            b.stroke(smooth([(x + 0.18, y + 0.09), (x + 0.32, y + 0.24), (x + 0.50, y + 0.27), (x + 0.60, y + 0.13)], 6, False), [0.02, 0.055, 0.03], PAPER, 0.1); b.disc(x + 0.66, y + 0.19, 0.022, PAPER, 0.012); x += 0.62
        if k < 2:
            for x, t, c2 in (((0.95, 8, SALMON), (2.30, -8, "#ff6a5a")) if k == 0 else ((1.62, -6, GOLD),)):
                T = at(x, y + 0.30, 0.20, t); b.fill(smooth(T([(-0.9, -0.5), (0.9, -0.5), (0.95, 0.05), (-0.95, 0.05)]), 4), PAPER, 0.028); b.fill(smooth(T([(-1.05, 0.0), (1.05, 0.0), (0.9, 0.5), (-0.9, 0.5)]), 4), c2, 0.028); b.fill(T([(-0.18, -0.6), (0.18, -0.6), (0.18, 0.55), (-0.18, 0.55)]), INK2, 0.0); [b.disc(*T([(0.45 + e, 0.22)])[0], 0.020, BLACK, 0) for e in (0, 0.32)]
    frame(b, w, h, 0.045)


@pic("awful")
def _awful(b, w, h):
    """The worst painting of the house: an onion weeps at the sea."""
    b.fill(R(-1, -1, w + 1, h + 1), "#ff9a8a", 0); b.disc(1.62, 0.62, 0.20, "#ffe14a", 0.03); [b.disc(1.62 + e, 0.65, 0.022, BLACK, 0) for e in (-0.07, 0.07)]; b.stroke(oval(1.62, 0.55, 0.06, 0.05, 0, 9, 20, 160), 0.02, BLACK, 0.1); b.fill([(-0.1, -0.1), (-0.1, 0.44), (0.7, 0.38), (2.1, 0.50), (2.1, -0.1)], "#58b8a8", 0.03); [b.stroke([(x, y), (x + 0.10, y + 0.03), (x + 0.2, y)], 0.022, PAPER, 0.2) for x, y in ((0.2, 0.26), (1.2, 0.34), (1.6, 0.18), (1.35, 0.12))]
    b.fill(smooth([(0.74, 0.98), (0.70, 0.76), (0.42, 0.52), (0.48, 0.18), (0.78, 0.08), (1.06, 0.20), (1.10, 0.52), (0.84, 0.76), (0.86, 0.96)], 6), "#e0a0d8", 0.04); [b.stroke(smooth([(0.78, 0.76), (0.78 + s * 0.17, 0.46), (0.78 + s * 0.07, 0.12)], 6, False), 0.016, "#8a4a8a", 0.1) for s in (-1, 1)]; [b.eye(0.78 + s * 0.12, 0.46, 0.07, iris="#5aa9ff", look=(0, -0.6), lid=0.35, lidc="#c880c0", line=0.02) for s in (-1, 1)]; [b.fill(smooth([(0.78 + s * 0.14, 0.38), (0.78 + s * 0.20, 0.24), (0.78 + s * 0.14, 0.18), (0.78 + s * 0.09, 0.24)], 4), ICE, 0.018) for s in (-1, 1)]; b.stroke(oval(0.78, 0.24, 0.07, 0.05, 0, 9, 20, 160), 0.025, BLACK, 0.1)
    b.fill([(0.16, 0.60), (0.36, 0.72), (0.32, 0.60), (0.46, 0.64), (0.22, 0.52)], PAPER, 0.02); frame(b, w, h, 0.045, "#6a3a1a")


@pic("dish")
def _dish(b, w, h, q):
    """Portraits of dishes, as others hang portraits of uncles."""
    b.fill(R(-1, -1, w + 1, h + 1), ("#2f5f8a", "#7a2f5a", "#3f6a3a", "#8a3a2a")[q], 0); b.dots(lambda x, y: np.clip(1.0 - y / h * 1.5, 0, 0.7), "#1f1838", 0.055); b.fill(oval(0.5, 0.25, 0.40, 0.11), PAPER, 0.028); b.fill(oval(0.5, 0.265, 0.28, 0.065), "#d8d0e0", 0.014)
    if q == 0:                                                               # a fish with a crown
        fish(b, 0.52, 0.46, 0.30, "#7ad0e0", "#3f8fb0", -6, 1, 0.026); b.fill(at(0.60, 0.60, 0.14, -10)([(-0.8, 0), (-0.95, 0.9), (-0.4, 0.4), (0, 1.1), (0.4, 0.4), (0.95, 0.9), (0.8, 0)]), GOLD, 0.024)
    elif q == 1:                                                             # a pudding of rank
        b.fill(smooth([(0.24, 0.27), (0.31, 0.60), (0.50, 0.68), (0.69, 0.60), (0.76, 0.27), (0.50, 0.20)], 6), "#ffcf7a", 0.030); b.fill(smooth([(0.29, 0.52), (0.31, 0.62), (0.50, 0.70), (0.69, 0.62), (0.71, 0.52), (0.62, 0.46), (0.56, 0.54), (0.46, 0.44), (0.38, 0.54)], 5), "#8a3a1a", 0.024); b.disc(0.50, 0.76, 0.065, TOM, 0.022); b.stroke([(0.52, 0.81), (0.58, 0.90)], 0.016, BLACK, 0.1); [b.disc(0.50 + s * 0.09, 0.40, 0.022, BLACK, 0) for s in (-1, 1)]; b.disc(0.59, 0.40, 0.06, "#000000", 0) if False else b.stroke(oval(0.59, 0.40, 0.055), 0.014, BLACK, 0); b.stroke([(0.44, 0.32), (0.56, 0.33)], 0.02, BLACK, 0.1)
    elif q == 2:                                                             # a pie, and somebody is still in it
        [b.stroke(smooth([(0.5 + s * 0.07, 0.50), (0.5 + s * 0.08, 0.72), (0.5 + s * 0.16, 0.80)], 5, False), 0.028, "#ffb52a", 0.1) for s in (-1, 1)]; [b.stroke([(0.5 + s * 0.16, 0.80), (0.5 + s * 0.16 + u, 0.80 + v)], 0.022, "#ffb52a", 0.1) for s in (-1, 1) for u, v in ((0.07, 0.05), (0.0, 0.09), (-0.07, 0.05))]
        b.fill([(0.20, 0.44), (0.80, 0.44), (0.70, 0.22), (0.30, 0.22)], "#b8b0c8", 0.028); b.fill(smooth([(0.14, 0.44), (0.24, 0.56), (0.50, 0.62), (0.76, 0.56), (0.86, 0.44), (0.50, 0.38)], 5), "#e0a04a", 0.030); [b.stroke([(0.28 + 0.15 * i, 0.42), (0.34 + 0.13 * i, 0.55)], 0.018, "#8a4a1a", 0.1) for i in range(4)]
    else:                                                                    # a roast in evening dress
        b.fill(smooth([(0.20, 0.30), (0.20, 0.56), (0.44, 0.72), (0.72, 0.62), (0.80, 0.36), (0.50, 0.24)], 6), "#c8683a", 0.030, shade=("#8a3a24", -60, 0.5, 0.05)); b.limb([(0.74, 0.56), (0.86, 0.70)], [0.05, 0.04], PAPER, 0.022); b.disc(0.89, 0.73, 0.04, PAPER, 0.02); [b.fill([(0.46, 0.34), (0.46 + s * 0.13, 0.41), (0.46 + s * 0.13, 0.27)], INK2, 0.018) for s in (-1, 1)]; [b.disc(0.46 + s * 0.09, 0.53, 0.026, BLACK, 0) for s in (-1, 1)]; b.stroke(oval(0.55, 0.53, 0.06), 0.014, GOLD, 0); b.stroke([(0.38, 0.44), (0.46, 0.46), (0.54, 0.44)], 0.022, BLACK, 0.1)
    b.stroke([(0.10, 0.92), (0.10, 0.60)], 0.012, "#fff0c0", 0.2)


@pic("menu")
def _menu(b, w, h, q):
    """A menu for people who cannot read and people who should not ask. Chilies are the price."""
    b.fill(R(-1, -1, w + 1, h + 1), "#2a3a34" if q == 0 else "#f4dca8", 0); f, c = (PAPER, "#ffd86a") if q == 0 else (INK2, TOM); [b.stroke(p, 0.022, f, 0.1) for p in (R(0.09, 0.09, 0.91, 1.91) + [(0.09, 0.09)],)]
    if q == 0:
        toque(b, 0.5, 1.62, 0.20, 0, PAPER, 0.022)
    else:
        b.disc(0.5, 1.72, 0.11, TOM, 0.022); [b.disc(0.5 + s * 0.04, 1.73, 0.014, BLACK, 0) for s in (-1, 1)]; [b.stroke([(0.5 + 0.03 * i, 1.64), (0.5 + 0.075 * i, 1.55)], 0.018, TOM, 0.1) for i in (-2, -1, 0, 1, 2)]
    for i, y in enumerate((1.38, 1.06, 0.74, 0.40)):
        k = i + 4 * q; x = 0.32
        if k == 0: egg(b, x, y, 0.13, 10, 0.018)
        elif k == 1: fish(b, x, y, 0.14, "#7ad0e0", "#3f8fb0", 0, 1, 0.018, True)
        elif k == 2: cloche(b, x, y - 0.06, 0.12, "#c8d4e0", 0.018)
        elif k == 3: b.fill(smooth(at(x, y, 0.13)([(-1, -0.6), (-0.6, 0.5), (0.5, 0.7), (1.1, 0.0), (0.5, -0.8)]), 5), "#c8683a", 0.02); b.limb([(x + 0.10, y + 0.06), (x + 0.20, y + 0.14)], [0.03, 0.03], PAPER, 0.014)
        elif k == 4: [b.fill(smooth(at(x + e, y + d, 0.085)(q), 4), c_, 0.016) for e in (-0.10, 0.10) for d, q, c_ in ((0, [(-0.9, -0.7), (0.9, -0.7), (0.9, 0.3), (-0.9, 0.3)], PAPER), (0.03, [(-1, 0), (1, 0), (0.8, 0.8), (-0.8, 0.8)], SALMON))]
        elif k == 5: b.stroke(oval(x, y, 0.10, 0.10, 0, 20, 30, 300), [0.03, 0.07, 0.05], "#ff8a5a", 0.05); [b.stroke([(x - 0.08, y - 0.06), (x - 0.18, y - 0.10 + 0.04 * j)], 0.012, BLACK, 0.1) for j in range(3)]
        elif k == 6: b.fill(np.concatenate([oval(x, y + 0.02, 0.14, 0.13, 0, 14, 180, 360)]), "#3f5ac8", 0.02); [b.stroke([(x - 0.05 + 0.05 * j, y + 0.06), (x - 0.07 + 0.05 * j, y + 0.12), (x - 0.04 + 0.05 * j, y + 0.18)], 0.012, BLACK, 0.1) for j in range(3)]
        else: b.fill(at(x, y, 0.13)([(-0.9, -0.7), (0.9, -0.7), (0.0, 1.0)]), PAPER, 0.02); b.fill(at(x, y, 0.13)([(-0.35, -0.7), (0.35, -0.7), (0.35, -0.1), (-0.35, -0.1)]), INK2, 0)
        for j in range((3, 1, 4, 2, 2, 1, 3, 4)[k]):
            u = 0.56 + 0.085 * j; b.fill([(u, y + 0.05), (u + 0.035, y + 0.045), (u + 0.045, y - 0.02), (u + 0.02, y - 0.08), (u + 0.012, y - 0.02)], c, 0.010); b.stroke([(u + 0.018, y + 0.05), (u + 0.03, y + 0.085)], 0.012, "#6ac04a", 0)
    frame(b, w, h, 0.035)


# =============================================================================================== pictures: kitchen things
def knobs(b, y, xs, r=0.05, c=TOM):
    for i, x in enumerate(xs):
        b.disc(x, y, r, c, 0.018); a = 1.57 + (i * 1.7) % 2.4 - 1.0; b.stroke([(x, y), (x + r * 0.8 * math.cos(a), y + r * 0.8 * math.sin(a))], 0.016, PAPER, 0)


@pic("range")
def _range(b, w, h):
    """The front of a range, 2 x 1."""
    b.fill(R(-1, -1, w + 1, h + 1), "#a8b4c0", 0); b.fill(R(0, 0.80, w, 1.0), "#5a5a70", 0.03); knobs(b, 0.90, (0.16, 0.36, 0.56, 1.44, 1.64, 1.84)); b.fill(R(0.90, 0.85, 1.10, 0.95), "#ffb52a", 0.016)
    for x in (0.06, 1.05):
        b.fill(R(x, 0.08, x + 0.89, 0.74), "#c8d2dc", 0.028); b.fill(R(x + 0.12, 0.18, x + 0.77, 0.52), "#3a1a28", 0.028); b.fill([(x + 0.12, 0.18)] + [(x + 0.12 + 0.65 * i / 10, 0.24 + (0.14 if i % 2 else 0.04) * (1 + 0.3 * math.sin(i * 2.1))) for i in range(11)] + [(x + 0.77, 0.18)], "#ff8a2a", 0); b.fill([(x + 0.18, 0.18)] + [(x + 0.18 + 0.53 * i / 8, 0.21 + (0.07 if i % 2 else 0.01)) for i in range(9)] + [(x + 0.71, 0.18)], "#ffe07a", 0); b.stroke([(x + 0.14, 0.63), (x + 0.75, 0.63)], 0.055, BLACK, 0); b.stroke([(x + 0.15, 0.635), (x + 0.74, 0.635)], 0.024, "#e8eef4", 0); b.stroke([(x + 0.18, 0.46), (x + 0.26, 0.46)], 0.022, PAPER, 0)
    [b.limb([(x, 0.80), (x, 0.80 - L)], [0.022, 0.034], "#7a5a2a", 0.010) for x, L in ((0.30, 0.16), (0.72, 0.10), (1.36, 0.20), (1.72, 0.09))]; frame(b, w, h, 0.03)


@pic("oven")
def _oven(b, w, h):
    """The door of a bread oven: it grins."""
    b.fill(R(-1, -1, w + 1, h + 1), "#6a2f34", 0); b.fill(np.concatenate([oval(0.5, 0.48, 0.42, 0.42, 0, 20, 0, 180), [(0.08, 0.06), (0.92, 0.06)]]), "#4a4560", 0.035); b.fill(np.concatenate([oval(0.5, 0.48, 0.32, 0.32, 0, 20, 0, 180), [(0.18, 0.14), (0.82, 0.14)]]), "#ff7a24", 0.028); b.fill([(0.20, 0.15)] + [(0.20 + 0.60 * i / 10, 0.30 + (0.26 if i % 2 else 0.05) * (1 - abs(i - 5) / 9)) for i in range(11)] + [(0.80, 0.15)], "#ffd24a", 0); [b.fill(at(0.5 + s * 0.13, 0.58, 0.07)([(-1, -0.6), (1, -0.6), (0.6 * s + 0.0, 0.9)]), "#3a1420", 0) for s in (-1, 1)]; [b.stroke([(x, 0.14), (x, 0.40)], 0.026, "#3a1420", 0.05) for x in (0.30, 0.40, 0.50, 0.60, 0.70)]; b.stroke([(0.24, 0.40), (0.76, 0.40)], 0.026, "#3a1420", 0.05); [b.disc(x, y, 0.022, GOLD, 0.010) for x, y in ((0.13, 0.12), (0.87, 0.12), (0.13, 0.50), (0.87, 0.50), (0.5, 0.85))]


@pic("fridge")
def _fridge(b, w, h, q):
    """An honest upright fridge with somebody's magnets."""
    c, d = (("#d8f0f8", "#8ac0dc"), ("#f0d8e8", "#c89ac0"))[q]; b.fill(R(-1, -1, w + 1, h + 1), c, 0); b.dots(lambda x, y: np.clip(x / w * 0.9 - 0.35, 0, 0.6), d, 0.05); b.stroke([(0, 1.30), (1, 1.30)], 0.040, BLACK, 0.05); [b.fill(R(0.10, y0, 0.19, y1), "#8a94b0", 0.022) for y0, y1 in ((0.72, 1.20), (1.40, 1.72))]; b.fill([(0.02, 2.0)] + [(0.02 + 0.096 * i, 1.90 - (0.12 if i % 2 else 0.0) * (1 + 0.5 * math.sin(i * 3))) for i in range(11)] + [(0.98, 2.0)], PAPER, 0.016)
    if q == 0:
        fish(b, 0.56, 1.56, 0.17, SALMON, TOM, 12, 1, 0.020); b.fill(at(0.50, 1.02, 0.16, -8)(R(-0.9, -0.9, 0.9, 0.9)), PAPER, 0.018); octo(b, 0.50, 1.00, 0.09, line=0.016); b.disc(0.50, 1.17, 0.03, GOLD, 0.012); note(b, 0.72, 0.62, 0.12, PLUM, 10); b.fill(at(0.36, 0.42, 0.10)([(-1, -1), (1, -1), (0, 1)]), LIME, 0.018); b.disc(0.74, 0.34, 0.06, TOM, 0.018)
    else:
        b.fill(at(0.58, 1.58, 0.13, 6)(R(-1, -0.9, 1, 0.9)), "#ffe08a", 0.018); egg(b, 0.58, 1.58, 0.085, 0, 0.014); [b.disc(0.38 + 0.13 * i, 1.10 + 0.02 * (i % 2), 0.042, (TOM, GOLD, SEA, HOT)[i], 0.016) for i in range(4)]; b.fill(at(0.56, 0.72, 0.20, -5)(R(-0.9, -0.7, 0.9, 0.7)), PAPER, 0.018); note(b, 0.54, 0.71, 0.09, BLACK); b.stroke([(0.42, 0.60), (0.70, 0.84)], 0.03, TOM, 0.1); [b.stroke([(0.30 + 0.1 * i, 0.40), (0.35 + 0.1 * i, 0.20)], 0.014, BLACK, 0.2) for i in range(4)]
    b.stroke([(0.90, 0.12), (0.90, 1.16)], 0.020, PAPER, 0.2); frame(b, w, h, 0.03)


@pic("shelfstuff")
def _shelfstuff(b, w, h, q=0):
    """A bay of the kitchen's shelves: pots with cymbals for lids and a tuba for a funnel, or plates among which records hide."""
    if q == 0:
        b.fill(R(-1, -1, w + 1, h + 1), "#3a2f58", 0); b.dots(lambda x, y: np.clip(y / h * 0.9 - 0.2, 0, 0.6), "#1f1838", 0.06)
        for x, r_, H, c, lid in ((0.30, 0.22, 0.42, COP, 1), (0.86, 0.26, 0.56, "#a8b8c8", 1), (1.70, 0.22, 0.34, TOM, 1)):
            b.fill([(x - r_, 0.05), (x + r_, 0.05), (x + r_ * 1.04, 0.05 + H), (x - r_ * 1.04, 0.05 + H)], c, 0.032, shade=("#4a2a4a", 0, 0.35, 0.05)); [b.stroke(oval(x + s * r_ * 1.12, 0.05 + H * 0.70, 0.05), 0.022, BLACK, 0) for s in (-1, 1)]; b.fill(smooth([(x - r_ * 1.2, 0.06 + H), (x, 0.13 + H), (x + r_ * 1.2, 0.06 + H), (x, 0.03 + H)], 5), "#ffd24a", 0.024); b.disc(x, 0.13 + H, 0.032, "#ffd24a", 0.016); b.stroke([(x - r_ * 0.7, 0.14), (x - r_ * 0.7, H * 0.8)], 0.028, PAPER, 0.1)
        b.fill([(1.22, 0.06), (1.38, 0.06), (1.38, 0.40), (1.22, 0.40)], "#8fd0b8", 0.024); b.fill(smooth([(1.10, 0.90), (1.24, 0.64), (1.25, 0.38), (1.35, 0.38), (1.36, 0.64), (1.50, 0.90)], 5), "#ffc83a", 0.028); b.stroke(oval(1.42, 0.55, 0.07), 0.030, "#ffc83a", 0); b.fill(oval(1.30, 0.90, 0.21, 0.05), "#8a5a14", 0.024)
    else:
        b.fill(R(-1, -1, w + 1, h + 1), "#24505a", 0); x = 0.08; r = np.random.default_rng(3); i = 0
        while x < 1.86:                                                      # plates on edge
            c = (PAPER, "#bfe8e0", PAPER, "#ffd0b8")[i % 4]; H = 0.36 + 0.06 * (i % 3); rec = i in (4, 9, 14); b.fill(oval(x + 0.05, 0.06 + H, 0.055, H), INK2 if rec else c, 0.022); b.fill(oval(x + 0.055, 0.06 + H, 0.026, H * 0.35), HOT if rec else "#a8c0d0", 0.010); x += 0.115; i += 1
    b.fill(R(-1, -1, w + 1, 0.06), "#7a8498", 0.024)


@pic("jars")
def _jars(b, w, h):
    """Jars of the taste laboratory: what is kept in them once made music."""
    b.fill(R(-1, -1, w + 1, h + 1), "#d8f8ec", 0); b.dots(lambda x, y: np.clip(1 - y / h * 1.4, 0, 0.5), "#8fd8c4", 0.06)
    for i, c in enumerate(("#a8e84a", "#ff9ac8", "#ffd24a", "#7ad8ff")):
        x = 0.27 + 0.485 * i; b.fill(smooth([(x - 0.19, 0.12), (x - 0.20, 0.62), (x - 0.13, 0.74), (x + 0.13, 0.74), (x + 0.20, 0.62), (x + 0.19, 0.12), (x, 0.07)], 5), c, 0.030); b.fill(R(x - 0.14, 0.74, x + 0.14, 0.86), (TOM, SEA, PLUM, GOLD)[i], 0.026)
        if i == 0: [b.eye(x + a, y, 0.062, iris=SEA, look=(u, v), line=0.014) for a, y, u, v in ((-0.07, 0.24, 1, 0), (0.08, 0.36, -1, 0.5), (-0.05, 0.50, 0, 1))]
        elif i == 1: note(b, x - 0.02, 0.40, 0.24, INK2, -10)
        elif i == 2: b.fill(smooth([(x - 0.10, 0.60), (x - 0.03, 0.46), (x - 0.03, 0.22), (x + 0.05, 0.22), (x + 0.05, 0.46), (x + 0.12, 0.60)], 5), "#e08a1a", 0.020); [b.disc(x + 0.01, y, 0.016, BLACK, 0) for y in (0.28, 0.35, 0.42)]
        else: b.fill(smooth([(x - 0.09, 0.20), (x - 0.11, 0.36), (x, 0.44), (x + 0.11, 0.36), (x + 0.09, 0.20)], 5), PAPER, 0.018); [b.fill([(x - 0.08 + 0.05 * k, 0.40), (x - 0.04 + 0.05 * k, 0.40), (x - 0.04 + 0.05 * k, 0.58), (x - 0.08 + 0.05 * k, 0.58)], PAPER, 0.014) for k in range(4)]
        b.stroke([(x - 0.145, 0.22), (x - 0.145, 0.56)], 0.030, PAPER, 0.1); [b.disc(x + 0.12, y, 0.014, PAPER, 0) for y in (0.55, 0.62)]
    b.fill(R(-1, -1, w + 1, 0.07), "#7a94a8", 0.024); b.fill(R(-1, 0.95, w + 1, 2), "#7a94a8", 0.024)


@pic("icefish")
def _icefish(b, w, h, q):
    """What froze in there: a fish that saw it coming, a trumpet that did not."""
    b.fill(R(-1, -1, w + 1, h + 1), "#8adcf8", 0); b.fill([(0, 1), (0.42, 1), (0.10, 0.5), (0, 0.6)], "#d8f8ff", 0); b.fill([(1, 0), (0.55, 0), (0.9, 0.55), (1, 0.4)], "#5ab8e8", 0); b.fill([(0.62, 1), (0.72, 1), (0.40, 0), (0.30, 0)], "#c0f0ff", 0)
    if q == 0:
        fish(b, 0.52, 0.52, 0.34, "#ff9a5a", "#e8502e", 14, 1, 0.030)
    else:
        T = at(0.50, 0.52, 0.38, 28); b.fill(T([(-0.95, 0.10), (0.30, 0.08), (0.95, 0.46), (0.95, -0.40), (0.30, -0.04), (-0.95, -0.02)]), GOLD, 0.030); b.stroke(T([(-0.60, 0.04), (-0.60, -0.30), (0.10, -0.30), (0.10, 0.02)]), 0.075, BLACK, 0); b.stroke(T([(-0.60, 0.04), (-0.60, -0.30), (0.10, -0.30), (0.10, 0.02)]), 0.040, GOLD, 0); [b.fill(T([(u - 0.05, 0.06), (u + 0.05, 0.06), (u + 0.05, 0.34), (u - 0.05, 0.34)]), "#fff0b0", 0.018) for u in (-0.42, -0.24, -0.06)]
    [b.disc(x, y, s, "#e8fcff", 0.010) for x, y, s in ((0.18, 0.24, 0.035), (0.80, 0.82, 0.045), (0.24, 0.80, 0.03), (0.72, 0.16, 0.025))]; b.stroke([(0.10, 0.12), (0.26, 0.30), (0.22, 0.42)], [0.016, 0.004], PAPER, 0.2); b.stroke([(0.92, 0.66), (0.78, 0.60), (0.72, 0.70)], [0.016, 0.004], PAPER, 0.2)


@pic("target")
def _target(b, w, h):
    """End grain with painted rings and old wounds."""
    b.fill(R(-1, -1, w + 1, h + 1), "#5a3a34", 0); b.disc(0.5, 0.5, 0.47, "#e0b070", 0.04); [b.stroke(oval(0.5, 0.5, q), 0.010, "#a87a40", 0.3) for q in (0.42, 0.36, 0.25, 0.14)]; [b.stroke(oval(0.5, 0.5, q), 0.055, TOM, 0.25) for q in (0.38, 0.22)]; b.disc(0.5, 0.5, 0.075, TOM, 0); [b.stroke([(x, y), (x + u, y + v)], [0.006, 0.030, 0.006], BLACK, 0.1) for x, y, u, v in ((0.30, 0.60, 0.16, 0.05), (0.58, 0.40, 0.15, 0.09), (0.52, 0.66, 0.13, -0.04), (0.28, 0.32, 0.10, 0.10), (0.68, 0.62, 0.11, 0.08))]


@pic("clock")
def _clock(b, w, h):
    """The time clock: one hand, no numbers, it is always too late."""
    b.fill(R(-1, -1, w + 1, h + 1), "#3a5a68", 0); b.disc(0.5, 0.60, 0.34, PAPER, 0.045); [b.stroke([(0.5 + 0.25 * math.sin(a), 0.60 + 0.25 * math.cos(a)), (0.5 + 0.30 * math.sin(a), 0.60 + 0.30 * math.cos(a))], 0.022, BLACK, 0) for a in np.arange(12) * math.pi / 6]; b.fill([(0.5, 0.60)] + [(0.5 + 0.24 * math.sin(a), 0.60 + 0.24 * math.cos(a)) for a in np.linspace(0.1, 1.5, 9)], TOM, 0); b.stroke([(0.5, 0.60), (0.40, 0.82)], [0.045, 0.02], BLACK, 0); b.disc(0.5, 0.60, 0.04, BLACK, 0); [b.disc(0.5 + s * 0.10, 0.53, 0.016, BLACK, 0) for s in (-1, 1)]; b.stroke(oval(0.5, 0.42, 0.06, 0.04, 0, 9, 20, 160), 0.018, BLACK, 0); b.fill(R(0.24, 0.08, 0.76, 0.17), BLACK, 0.02); b.fill(R(0.40, 0.12, 0.62, 0.24), "#ffe08a", 0.016); frame(b, w, h, 0.035)


@pic("drain")
def _drain(b, w, h):
    """A round grating, light under it."""
    b.fill(R(-1, -1, w + 1, h + 1), "#c8ffb0", 0); b.disc(0.5, 0.5, 0.49, "#5a7a80", 0.035); b.disc(0.5, 0.5, 0.40, "#d8ff9a", 0.03); [b.fill(R(x - 0.026, 0.08, x + 0.026, 0.92), "#4a6470", 0.012) for x in (0.20, 0.32, 0.44, 0.56, 0.68, 0.80)]; b.fill(R(0.10, 0.46, 0.90, 0.54), "#4a6470", 0.012); [b.disc(0.5 + 0.445 * math.cos(a), 0.5 + 0.445 * math.sin(a), 0.020, "#a8c0c0", 0.008) for a in np.arange(8) * math.pi / 4 + 0.4]


@pic("box")
def _box(b, w, h, q):
    """Cartons of a kitchen: fish, tomatoes, eggs."""
    b.fill(R(-1, -1, w + 1, h + 1), ("#7ab8d8", "#e0a860", "#d8c8b0")[q], 0); b.dots(lambda x, y: np.clip(0.8 - y / h, 0, 0.5), ("#4a84b0", "#a86a34", "#a08a78")[q], 0.055)
    if q == 0:
        b.fill(R(-1, 0.76, w + 1, 0.86), PAPER, 0.018); fish(b, 0.52, 0.42, 0.30, PAPER, "#d0e8f8", 0, 1, 0.026, True)
    elif q == 1:
        [b.fill(R(-1, y, w + 1, y + 0.20), "#c88a48", 0.024) for y in (0.06, 0.40, 0.74)]; [b.disc(x, 0.33, 0.12, TOM, 0.022) or b.fill([(x, 0.42), (x - 0.06, 0.46), (x, 0.44), (x + 0.06, 0.47)], "#4aa03a", 0.014) for x in (0.18, 0.50, 0.82)]; b.fill(R(-1, 0.06, w + 1, 0.26), "#c88a48", 0.024)
    else:
        [b.disc(x, y, 0.105, PAPER, 0.022, ry=0.125) for x in (0.20, 0.50, 0.80) for y in (0.66, 0.36)]; [b.disc(0.50 + e, 0.70, 0.016, BLACK, 0) for e in (-0.035, 0.035)]; b.fill([(-1, 0), (2, 0), (2, 0.24), (0.95, 0.30), (0.80, 0.20), (0.65, 0.30), (0.50, 0.20), (0.35, 0.30), (0.20, 0.20), (0.05, 0.30), (-1, 0.24)], "#a89a88", 0.022)
    frame(b, w, h, 0.032)


@pic("ticket")
def _ticket(b, w, h):
    """Orders on a rail."""
    b.fill(R(-1, -1, w + 1, h + 1), "#4a5a68", 0)
    for i, (y, t) in enumerate(((0.10, -3), (0.22, 2), (0.06, 1))):
        T = at(0.19 + 0.31 * i, 0.5, 1.0, t); b.fill(T([(-0.13, y - 0.5), (0.13, y - 0.5), (0.13, 0.36), (-0.13, 0.36)]), (PAPER, "#ffe8a8", "#ffd0c8")[i], 0.018); c = T([(0, 0.16)])[0]; (egg(b, *c, 0.09, 0, 0.013) if i == 0 else fish(b, *c, 0.10, "#7ad0e0", "#3f8fb0", 0, 1, 0.012) if i == 1 else cloche(b, c[0], c[1] - 0.04, 0.08, "#c8d4e0", 0.012)); [b.stroke(T([(-0.09, v), (0.05 + 0.02 * (i + k) % 0.05, v)]), 0.014, BLACK, 0.4) for k, v in enumerate((-0.02, -0.08, -0.14))]
        if i == 1: b.fill(oval(*T([(0.04, -0.06)])[0], 0.05, 0.04), "#c8683a", 0)
    b.fill(R(-1, 0.80, w + 1, 0.92), "#b8c4d0", 0.024); b.stroke([(0.04, 0.88), (0.96, 0.88)], 0.018, PAPER, 0.1)


@pic("medal")
def _medal(b, w, h):
    """First prize, given by himself."""
    b.fill(R(-1, -1, w + 1, h + 1), "#4a1f3a", 0); [b.fill([(0.5 - s * 0.02, 0.62), (0.5 + s * 0.24, 1.1), (0.5 + s * 0.06, 1.1), (0.5 - s * 0.10, 0.66)], c, 0.024) for s, c in ((-1, SEA), (1, TOM))]; burst(b, 0.5, 0.40, 0.34, 14, GOLD, 0.028, 0.86, 1); b.disc(0.5, 0.40, 0.23, "#ffe08a", 0.022); octo(b, 0.5, 0.37, 0.115, line=0.016); frame(b, w, h, 0.03)


@pic("nomusic")
def _nomusic(b, w, h):
    """The one law of the house."""
    b.fill(R(-1, -1, w + 1, h + 1), PAPER, 0); note(b, 0.46, 0.50, 0.36, INK2, 0); b.stroke(oval(0.5, 0.5, 0.38, None, 0, 50, 0, 362), 0.085, TOM, 0.06); b.stroke([(0.24, 0.24), (0.76, 0.76)], 0.085, TOM, 0.06); frame(b, w, h, 0.045)


# =============================================================================================== cutouts
@pic("cook")
def _cook(b, w, h, q):
    """The shadow of a cook behind steam; the second one has more arms than a cook should have."""
    c = "#1f1428"; b.fill(smooth([(0.26, -0.2), (0.28, 0.30), (0.40, 0.42), (0.60, 0.42), (0.72, 0.30), (0.74, -0.2)], 5), c, 0); b.disc(0.5, 0.52, 0.13, c, 0); toque(b, 0.5, 0.60, 0.27, 6 if q else -5, c, 0.0)
    if q == 0:
        b.limb([(0.70, 0.28), (0.88, 0.42), (0.84, 0.62)], [0.10, 0.08, 0.06], c, 0); b.fill([(0.80, 0.62), (0.94, 0.62), (0.96, 0.94), (0.80, 0.90)], c, 0); b.limb([(0.30, 0.28), (0.12, 0.20), (0.06, 0.30)], [0.10, 0.08, 0.05], c, 0)
    else:
        for s, p in ((1, [(0.68, 0.30), (0.88, 0.44), (0.80, 0.62), (0.92, 0.80)]), (-1, [(0.32, 0.30), (0.10, 0.40), (0.20, 0.60), (0.08, 0.78)]), (1, [(0.70, 0.12), (0.92, 0.16), (0.96, 0.30)]), (-1, [(0.30, 0.12), (0.08, 0.10), (0.05, 0.24)])):
            b.limb(p, [0.10, 0.07, 0.03], c, 0)
    [b.disc(0.5 + s * 0.05, 0.53, 0.020, "#ffe07a", 0) for s in (-1, 1)]


@pic("boss")
def _boss(b, w, h):
    """His shadow, as the light throws it."""
    c = "#1f1428"; b.fill(smooth([(0.62, 0.60), (0.52, 0.96), (0.66, 1.30), (1.0, 1.42), (1.34, 1.30), (1.48, 0.96), (1.38, 0.60)], 6), c, 0); toque(b, 1.0, 1.28, 0.52, 0, c, 0.0)
    for s in (-1, 1):
        for p in ([(0.30, 0.70), (0.62, 0.86), (0.74, 1.24), (0.90, 1.30)], [(0.26, 0.60), (0.66, 0.52), (0.72, 0.84), (0.94, 0.80)], [(0.18, 0.60), (0.56, 0.20), (0.80, 0.34), (0.92, 0.22)], [(0.06, 0.60), (0.18, 0.20), (0.42, 0.10), (0.50, 0.02)]):
            b.limb([(1 + s * x, y) for x, y in p], [0.22, 0.13, 0.05], c, 0)
        b.fill([(1 + s * 0.08, 0.98), (1 + s * 0.30, 1.08), (1 + s * 0.28, 0.92)], "#ffe07a", 0)
    T = at(1.92, 1.42, 0.16, -20); b.fill(T([(-0.5, -0.4), (0.3, -0.4), (0.3, 1.2), (-0.5, 1.2)]), c, 0); T = at(0.09, 1.38, 0.14, 16); b.fill(T([(-0.12, -0.6), (0.12, -0.6), (0.12, 0.4), (-0.12, 0.4)]), c, 0); [b.fill(T([(u - 0.08, 0.3), (u + 0.08, 0.3), (u + 0.08, 1.4), (u - 0.08, 1.4)]), c, 0) for u in (-0.34, 0.0, 0.34)]; b.fill(T(R(-0.42, 0.2, 0.42, 0.5)), c, 0)


@pic("bamboo")
def _bamboo(b, w, h):
    c = "#1f1830"
    for x, t, n in ((0.30, 0.10, 5), (0.62, -0.06, 6)):
        q = [(x + t * k / n, 2.0 * k / n - 0.02) for k in range(n + 1)]
        for a, e in zip(q[:-1], q[1:]):
            b.fill([(a[0] - 0.045, a[1] + 0.012), (a[0] + 0.045, a[1] + 0.012), (e[0] + 0.045, e[1] - 0.012), (e[0] - 0.045, e[1] - 0.012)], c, 0)
        for k in range(1, n):
            for s, u, v in ((1, 0.30, 0.12), (-1, 0.26, 0.04), (1, 0.20, -0.10)):
                p = q[k]; b.fill([(p[0] + s * 0.03, p[1]), (p[0] + s * u * 0.5, p[1] + v * 0.5 + 0.045), (p[0] + s * u, p[1] + v), (p[0] + s * u * 0.5, p[1] + v * 0.5 - 0.025)], c, 0)


@pic("kelp")
def _kelp(b, w, h):
    for x, c, L, p in ((0.25, "#2f9a6a", 1.85, 0.0), (0.52, "#4ac07a", 1.45, 1.6), (0.76, "#1f7a68", 1.70, 3.0)):
        y = np.linspace(0, L, 16); u = x + 0.075 * np.sin(y * 4.4 + p); w_ = 0.055 * (1 - (y / L) ** 3 * 0.8) + 0.012; b.fill(np.concatenate([np.stack([u - w_, y], 1), np.stack([u + w_, y], 1)[::-1]]), c, 0.022); [b.fill([(u[i], y[i]), (u[i] + s * 0.16, y[i] + 0.10), (u[i] + s * 0.05, y[i] + 0.13)], c, 0.018) for i, s in zip(range(2, 15, 2), (1, -1) * 7)]


@pic("tfish")
def _tfish(b, w, h, q):
    if q == 0:
        fish(b, 0.54, 0.50, 0.38, "#ffb52a", "#e8502e", 0, 1, 0.034)
    else:                                                                    # one that listens to music under water
        fish(b, 0.54, 0.46, 0.38, "#d878c8", "#8a3a9a", 0, 1, 0.034); b.stroke(oval(0.52, 0.62, 0.13, 0.20, 0, 14, 0, 180), 0.040, INK2, 0); b.disc(0.40, 0.56, 0.075, "#ffe07a", 0.022); note(b, 0.18, 0.84, 0.10, PAPER)


@pic("bassmark")
def _bassmark(b, w, h):
    """The clean spot on a frozen wall where a bass guitar hung."""
    c = "#e8fbff"; b.fill([(0.44, 0.72), (0.56, 0.72), (0.55, 1.66), (0.45, 1.66)], c, 0.0); b.fill(smooth([(0.42, 1.64), (0.40, 1.92), (0.58, 1.96), (0.60, 1.64)], 5), c, 0); [b.fill(oval(0.5 + s * 0.13, y, 0.05, 0.03), c, 0) for s in (-1, 1) for y in (1.74, 1.86)]; b.fill(smooth([(0.50, 0.80), (0.30, 1.00), (0.22, 0.92), (0.32, 0.66), (0.24, 0.44), (0.20, 0.24), (0.46, 0.08), (0.76, 0.16), (0.82, 0.40), (0.70, 0.60), (0.80, 0.86), (0.72, 0.92)], 6), c, 0); [b.stroke([(x, y), (x + 0.004, y - L)], [0.030, 0.012], c, 0) for x, y, L in ((0.34, 0.16, 0.12), (0.60, 0.12, 0.11), (0.74, 0.24, 0.16))]; b.fill(smooth([(0.44, 0.64), (0.38, 0.40), (0.50, 0.24), (0.62, 0.40), (0.56, 0.64)], 5), "#4a8ad8", 0)


@pic("tentacle")
def _tentacle(b, w, h):
    """Sheet with one arm of the chef, reaching up."""
    arm(b, [(0.40, -0.10), (0.30, 0.50), (0.66, 0.95), (0.44, 1.45), (0.62, 1.78), (0.78, 1.66)], 0.36, 0.07, TOM, 0.04, 11, -1)


@pic("ghost")
def _ghost(b, w, h):
    """A drip on the frozen wall that has a face, faintly."""
    c = "#d8f4ff"; b.fill(smooth([(0.18, 0.62), (0.30, 0.92), (0.52, 0.97), (0.74, 0.88), (0.84, 0.60), (0.80, 0.30), (0.74, 0.06), (0.66, 0.30), (0.56, 0.02), (0.46, 0.28), (0.36, 0.10), (0.28, 0.32), (0.20, 0.22)], 6), c, 0); [b.disc(x, 0.62, 0.065, "#4a78c8", 0, ry=0.09) for x in (0.40, 0.62)]; b.disc(0.51, 0.40, 0.075, "#4a78c8", 0, ry=0.11)


@pic("fern")
def _fern(b, w, h):
    c = "#f0fcff"
    def f(p, t, L, w_):
        e = p + L * np.array([math.cos(t), math.sin(t)]); b.stroke([p, e], [w_, w_ * 0.4], c, 0.05)
        if L > 0.09:
            for u in (0.2, 0.4, 0.6, 0.8):
                for s in (-1, 1):
                    f(p + (e - p) * u, t + s * 0.95, L * 0.46 * (1.12 - u), w_ * 0.72)
    [f(np.array([0.03, 0.03]), t, L, 0.034) for t, L in ((0.78, 1.15), (0.12, 0.72), (1.45, 0.72))]


@pic("splat")
def _splat(b, w, h, q):
    c, d = ((TOM, "#ff8a6a"), (GOLD, "#fff0a0"))[q]; r = np.random.default_rng(7 + q); n = 13; a = np.arange(n) * 2 * math.pi / n; b.fill(smooth([(0.5 + v * math.cos(t), 0.52 + v * math.sin(t)) for t, v in zip(a, np.where(np.arange(n) % 2, 0.22, 0.40) * r.uniform(0.75, 1.15, n))], 6), c, 0.022); b.fill(oval(0.44, 0.58, 0.10, 0.05, 30), d, 0); [b.disc(x, y, s, c, 0.014) for x, y, s in ((0.10, 0.80, 0.04), (0.88, 0.86, 0.05), (0.90, 0.16, 0.035), (0.14, 0.18, 0.05))]; b.limb([(0.52, 0.30), (0.53, 0.10)], [0.06, 0.05], c, 0.016)


def run_over(b, w, c, d, seed, line, deep):
    r = np.random.default_rng(seed); q = [(-0.05, 1.05), (-0.05, 0.62)]; x = -0.02
    while x < w:
        v = r.uniform(0.10, 0.17); L = r.uniform(*deep); q += [(x + v * 0.25, L + 0.05), (x + v * 0.5, L), (x + v * 0.75, L + 0.05), (x + v, 0.60), (x + v * 1.25, 0.64)]; x += v * 1.25
    b.fill(smooth(q + [(w + 0.05, 1.05)], 4), c, line); b.stroke([(0.0, 0.86), (w, 0.86)], [0.045, 0.02, 0.05, 0.02, 0.04], d, 0.4)


@pic("icing")
def _icing(b, w, h):
    run_over(b, w, "#fff6ee", "#ffffff", 5, 0.026, (0.10, 0.48))


@pic("grease")
def _grease(b, w, h):
    run_over(b, w, "#8a5a24", "#d89a4a", 9, 0.022, (0.06, 0.50))


@pic("flame")
def _flame(b, w, h):
    b.fill(smooth([(0.5, 0.02), (0.20, 0.14), (0.16, 0.42), (0.30, 0.60), (0.34, 0.46), (0.48, 0.96), (0.60, 0.62), (0.70, 0.72), (0.84, 0.40), (0.78, 0.14)], 6), "#ff6a24", 0.028); b.fill(smooth([(0.5, 0.06), (0.32, 0.18), (0.34, 0.36), (0.48, 0.62), (0.62, 0.40), (0.68, 0.20)], 6), "#ffd24a", 0)


@pic("scratch")
def _scratch(b, w, h):
    [b.stroke([(0.16 + 0.17 * i, 0.94 - 0.05 * i), (0.22 + 0.17 * i, 0.5), (0.18 + 0.17 * i, 0.08 + 0.04 * i)], [0.01, 0.05, 0.008], "#2a1f2e", 0.3) for i in range(4)]


@pic("bite")
def _bite(b, w, h):
    """Out of the padding: a mouthful."""
    b.fill(pp.ink.jag(oval(0.5, 0.5, 0.36, 0.30, 10, 20), 0.07, 0.12, 4), "#f0e0b0", 0.03); b.fill(pp.ink.jag(oval(0.5, 0.48, 0.24, 0.18, 10, 16), 0.05, 0.10, 2), "#6a4a3a", 0.02)


@pic("step")
def _step(b, w, h):
    """The wet print of an arm with cups."""
    p = smooth([(0.14, 0.10), (0.36, 0.40), (0.62, 0.42), (0.80, 0.70), (0.72, 0.90)], 6, False); [b.disc(*p[i], 0.075 - 0.0018 * i, "#7ad8d0", 0.016) for i in range(0, len(p), 3)]


@pic("mouse")
def _mouse(b, w, h):
    """A mouse with ambitions."""
    b.stroke(smooth([(0.24, 0.20), (0.06, 0.24), (0.10, 0.44)], 6, False), 0.030, "#e08aa0", 0); b.fill(smooth([(0.20, 0.10), (0.18, 0.34), (0.40, 0.50), (0.66, 0.46), (0.88, 0.28), (0.80, 0.14), (0.50, 0.08)], 6), "#9a8ab8", 0.030); [b.disc(x, y, 0.09, "#e8b0c8", 0.024) for x, y in ((0.52, 0.52), (0.66, 0.50))]; toque(b, 0.60, 0.56, 0.22, -8, PAPER, 0.022); b.disc(0.72, 0.34, 0.026, BLACK, 0); b.disc(0.88, 0.26, 0.028, HOT, 0.012); [b.stroke([(0.80, 0.24), (0.96, 0.18 + 0.07 * i)], 0.008, BLACK, 0) for i in range(3)]


@pic("steam")
def _steam(b, w, h):
    for x, L in ((0.28, 0.80), (0.52, 0.95), (0.76, 0.70)):
        y = np.linspace(0.04, L, 14); b.stroke(np.stack([x + 0.06 * np.sin(y * 9 + x * 5), y], 1), [0.016, 0.075, 0.012], "#fff6ee", 0.1)


@pic("knife")
def _knife(b, w, h):
    """Somebody threw it and did not come back for it."""
    b.fill([(0.42, 0.04), (0.60, 0.16), (0.62, 0.56), (0.40, 0.56)], "#dbe6f2", 0.030); b.stroke([(0.47, 0.18), (0.47, 0.50)], 0.022, PAPER, 0); b.fill([(0.36, 0.55), (0.66, 0.55), (0.66, 0.62), (0.36, 0.62)], GOLD, 0.022); b.fill([(0.43, 0.62), (0.59, 0.62), (0.62, 0.95), (0.40, 0.95)], "#8a4a34", 0.030); [b.disc(0.51, y, 0.022, GOLD, 0.008) for y in (0.71, 0.85)]


PICS = {"poster_pan": (0, 0, 2, 2), "poster_cleaver": (2, 0, 2, 2), "poster_katana": (4, 0, 2, 2), "poster_hotsauce": (6, 0, 2, 2), "poster_pump12": (0, 2, 2, 2), "chef": (2, 2, 2, 2), "menu:0": (4, 2, 1, 2), "menu:1": (5, 2, 1, 2), "fridge:0": (6, 2, 1, 2), "fridge:1": (7, 2, 1, 2),
        "wave": (0, 4, 4, 1), "awful": (4, 4, 2, 1), "range": (6, 4, 2, 1), "shelfstuff:0": (0, 5, 2, 1), "shelfstuff:1": (2, 5, 2, 1), "jars": (4, 5, 2, 1), "dish:0": (6, 5, 1, 1), "dish:1": (7, 5, 1, 1), "dish:2": (0, 6, 1, 1), "dish:3": (1, 6, 1, 1), "oven": (2, 6, 1, 1), "icefish:0": (3, 6, 1, 1), "icefish:1": (4, 6, 1, 1),
        "target": (5, 6, 1, 1), "clock": (6, 6, 1, 1), "drain": (7, 6, 1, 1), "fan": (0, 7, 1, 1), "grille": (1, 7, 1, 1), **{"box:%d" % i: (2 + i, 7, 1, 1) for i in range(3)}, "ticket": (5, 7, 1, 1), "medal": (6, 7, 1, 1), "nomusic": (7, 7, 1, 1)}
CUTS = {"cook:0": (0, 0, 1, 1), "cook:1": (1, 0, 1, 1), "tfish:0": (0, 1, 1, 1), "tfish:1": (1, 1, 1, 1), "boss": (2, 0, 2, 2), "bamboo": (4, 0, 1, 2), "kelp": (5, 0, 1, 2), "bassmark": (6, 0, 1, 2), "tentacle": (7, 0, 1, 2), "ghost": (0, 2, 1, 1), "fern": (1, 2, 1, 1), "splat:0": (2, 2, 1, 1), "splat:1": (3, 2, 1, 1), "icing": (4, 2, 2, 1), "grease": (6, 2, 2, 1),
        "flame": (0, 3, 1, 1), "g_note": (1, 3, 1, 1), "scratch": (2, 3, 1, 1), "bite": (3, 3, 1, 1), "step": (4, 3, 1, 1), "mouse": (5, 3, 1, 1), "steam": (6, 3, 1, 1), "knife": (7, 3, 1, 1), "rows": 4}


def materials(k):
    """Everything this floor is painted with (as pitkit_paint.materials, but the sheets know when a picture of THIS file changes)."""
    out, base = pp.out, rev(pp.ink, pp.st); src = rev(pp.ink, pics) + rev(pp) + rev(sys.modules[__name__]); k.cells_ = {}
    for n, (f, m, px) in SURF.items():
        tg.GENERATORS["pit_f2_" + n] = lambda size=px, seed=0, f=f, **_: out(f(size).array(0.0)); k.material(n, "pit_f2_" + n, m, px, dict(rev=rev(f, Tile, quad) + base))
    tg.GENERATORS["pit_skin"] = lambda size=1024, seed=0, **_: out(k.frames.skin.paint()); k.material("trim", "pit_skin", 1.0, 1024, dict(rev=base)); k.material("cloth", "pit_skin", 1.0, 1024, dict(rev=base), cull="off", transparency="cutout", alpha_cutoff=0.5)
    for key, lay, px, kw in (("props", PICS, 2048, {}), ("decal", CUTS, 2048, dict(transparency="cutout", alpha_cutoff=0.5))):
        q = "pit_f2_" + key; f = pics.cutouts if key == "decal" else pics.sheet; tg.GENERATORS[q] = lambda size=px, seed=0, f=f, lay=lay, **_: out(*f(lay, size)); k.material(key, q, 1.0, px, dict(rev=src, layout={a: list(c) if isinstance(c, tuple) else c for a, c in lay.items()}), **kw); c = pics.cells(lay, px)
        if key == "decal":
            k.decals = c
        else:
            k.cells_.update(c); k.sheet_of.update({n: key for n in c})
    k.material("glow", None, unshaded=True, cull="off", transparency="cutout", alpha_cutoff=0.5); k.material("beam", None, unshaded=True, cull="off", transparency="blend"); k.material("dark", None, unshaded=True, tint=(0.05, 0.035, 0.07, 1))


if __name__ == "__main__":
    d = sys.argv[1]; which = sys.argv[2:]; S = lambda a, n: Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).save("%s/%s.png" % (d, n))                                                          # noqa: E731
    if not which or "props" in which:
        S(pics.sheet(PICS, 2048)[0], "props")
    if not which or "decal" in which:
        a, z = pics.cutouts(CUTS, 2048); S(a * z[..., None] + np.array([0.45, 0.62, 0.60]) * (1 - z[..., None]), "decal")
    for n in [q for q in SURF if not which or q in which]:
        S(SURF[n][0](SURF[n][2]).array(0.0), "s_" + n)

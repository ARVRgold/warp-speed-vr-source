"""build_floor3_paint - the print shop of floor 3, DEAD AIR: the surfaces of an office tower that hates noise, and its pictures.
Same brush as pitkit_paint: surfaces are white paper with black ink (the room gives the color), pictures carry their colors, no letters, no digits."""
import inspect
import math
import sys

import numpy as np

import pitkit_paint as pp
from pitkit_paint import BLACK, BONE, HOT, PAPER, Tile, frame, g, glove, hand, heart, oval, pic, pics, quad, rev, smooth, tg, R, ink  # noqa: F401

ACID, UV, NIGHT, COLD, WARM, CYAN, SKIN = "#b8f03a", "#7a4dff", "#17122e", "#9fd0ff", "#ffc46a", "#3fe0f0", "#f0b890"
g3 = g


# =============================================================================================== surfaces that repeat
def panel(px):
    """Polished panels 1.25 x 2.5 m: nothing on them but the shine."""
    b = Tile(2.5, px, BLACK, 41); r = np.random.default_rng(41)
    for i in range(2):
        x = i * 1.25; b.fill(quad(x + 0.010, 0.010, x + 1.240, 2.490, r, 0.003, 0.02), g((0.90, 0.95)[i]), 0); f = lambda u, v, t, h: [(x + u, v), (x + u + t, v), (x + u + t + h * 0.42, v + h), (x + u + h * 0.42, v + h)]                # noqa: E731,B023
        for u, v, t, h in (((0.10, 1.35, 0.10, 0.95), (0.27, 1.35, 0.03, 0.95)), ((0.42, 0.20, 0.14, 0.80), (0.63, 0.20, 0.03, 0.80)))[i]:
            b.fill(f(u, v, t, h), g(1.0), 0)
        [b.disc(x + u, v, 0.012, g(0.35), 0) for u in (0.05, 1.20) for v in (0.05, 2.45)]
    b.dotted(lambda x, y: np.clip(0.42 - y * 0.55, 0, 0.42), g(0.70), 60); return b


def ctile(px):
    """The tiles of a hung ceiling, 0.625 m: small holes, a slot, a stain where something dripped upward."""
    b = Tile(2.5, px, g(0.30), 43); r = np.random.default_rng(43); s = 0.625
    for i in range(4):
        for j in range(4):
            x, y = i * s, j * s; k = (i * 3 + j * 5) % 7; b.fill(quad(x + 0.014, y + 0.014, x + s - 0.014, y + s - 0.014, r, 0.002, 0.012), g(0.95 if (i + j) % 2 else 0.90), 0)
            if k == 3:                                                       # a vent
                [b.stroke([(x + 0.10, y + 0.14 + 0.085 * q), (x + s - 0.10, y + 0.14 + 0.085 * q)], 0.030, BLACK, 0.05) for q in range(5)]
            else:
                [b.disc(x + 0.075 + 0.0792 * u, y + 0.075 + 0.0792 * v, 0.0105 if (u + v) % 2 else 0.0075, g(0.45), 0) for u in range(7) for v in range(7)]
    f = b.wave(44, 2); b.dotted(lambda x, y: np.clip(f(x, y) * 1.5 - 1.05, 0, 0.45), g(0.66), 44); return b


def carpet(px):
    """Office carpet squares, laid by turns; somebody vacuumed it into perfect lanes."""
    b = Tile(2.5, px, g(0.72), 47); s = 0.625
    for i in range(4):
        for j in range(4):
            x, y = i * s, j * s; b.fill(R(x, y, x + s, y + s), g(0.86 if (i + j) % 2 else 0.74), 0)
            for q in range(8):
                u = (q + 0.5) * s / 8; p = [(x + u, y + 0.03), (x + u, y + s - 0.03)] if (i + j) % 2 else [(x + 0.03, y + u), (x + s - 0.03, y + u)]; b.stroke(p, 0.016, g(0.58), 0.6)
    for v in np.arange(0, 2.5, s):
        b.stroke([(v, -0.1), (v, 2.6)], 0.012, BLACK, 0.2); b.stroke([(-0.1, v), (2.6, v)], 0.012, BLACK, 0.2)
    return b


def foam(px):
    """Acoustic foam: squares of three ridges, turned by turns. Every ridge has a lit flank, a dark flank and black in the valley."""
    b = Tile(2.0, px, BLACK, 53); s = 0.5; n = 3; w = s / n
    for i in range(4):
        for j in range(4):
            x, y = i * s, j * s; up = (i + j) % 2
            for q in range(n):
                a, c, m = q * w + 0.012, (q + 1) * w - 0.012, (q + 0.42) * w; P = (lambda u, v: (x + u, y + v)) if up else (lambda u, v: (x + v, y + s - u))                                        # noqa: E731,B023
                b.fill([P(a, 0.008), P(m, 0.045), P(m, s - 0.045), P(a, s - 0.008)], g(1.0), 0); b.fill([P(m, 0.045), P(c, 0.008), P(c, s - 0.008), P(m, s - 0.045)], g(0.52), 0); b.fill([P(a, 0.008), P(c, 0.008), P(m, 0.045)], g(0.74), 0); b.fill([P(a, s - 0.008), P(c, s - 0.008), P(m, s - 0.045)], g(0.66), 0)
    return b


def server(px):
    """Racks 0.625 m wide: drawers, fans, handles, sockets with nothing in them."""
    b = Tile(2.5, px, BLACK, 59); r = np.random.default_rng(59)
    for i in range(4):
        x = i * 0.625; b.fill(R(x + 0.012, 0, x + 0.613, 2.5), g(0.62), 0); y = 0.03
        while y < 2.46:
            h = min(float(r.choice([0.075, 0.12, 0.165, 0.25])), 2.47 - y); h = 2.47 - y if 2.47 - y - h < 0.07 else h; k = int(r.integers(0, 5)); v = float(r.choice([0.72, 0.84, 0.95])); b.fill(quad(x + 0.045, y + 0.007, x + 0.580, y + h - 0.007, r, 0.002), g(v), 0.010); [b.disc(x + u, y + h / 2, 0.009, g(0.3), 0) for u in (0.030, 0.595)]
            if h > 0.2:                                                      # a fan that watches you
                for u in (0.17, 0.45):
                    b.disc(x + u, y + h / 2, 0.088, g(0.25), 0.012); [b.stroke([(x + u, y + h / 2), (x + u + 0.075 * math.cos(a), y + h / 2 + 0.075 * math.sin(a))], [0.03, 0.012], g(0.75), 0) for a in np.arange(5) * 1.2566 + i]; b.disc(x + u, y + h / 2, 0.022, g(0.9), 0.008)
            elif k <= 1:
                [b.stroke([(x + 0.09 + 0.032 * q, y + 0.024), (x + 0.09 + 0.032 * q, y + h - 0.024)], 0.012, BLACK, 0) for q in range(10)]; b.fill(R(x + 0.45, y + h * 0.3, x + 0.55, y + h * 0.7), g(0.3), 0)
            elif k == 2:
                [b.fill(R(x + 0.075 + 0.062 * q, y + h * 0.28, x + 0.118 + 0.062 * q, y + h * 0.72), g(0.18), 0) for q in range(8)]
            elif k == 3:
                b.stroke([(x + 0.09, y + h / 2), (x + 0.34, y + h / 2)], 0.026, g(0.45), 0); b.disc(x + 0.50, y + h / 2, 0.022, g(0.25), 0)
            else:
                b.stroke([(x + 0.07, y + h * 0.35), (x + 0.07, y + h * 0.7), (x + 0.18, y + h * 0.7), (x + 0.18, y + h * 0.35)], 0.014, BLACK, 0); b.stroke([(x + 0.26, y + h / 2), (x + 0.54, y + h / 2)], 0.012, g(0.5), 0)
            y += h
    return b


def glass(px):
    """Black glass: a pane 1.25 m wide, long reflections, one white star."""
    b = Tile(2.5, px, BLACK, 61); r = np.random.default_rng(61)
    for i in range(2):
        for j in range(2):
            x, y = i * 1.25, j * 1.25; b.fill(quad(x + 0.012, y + 0.012, x + 1.238, y + 1.238, r, 0.002), g(0.30), 0)
            for u, t, v in (((0.12, 0.16, 0.46), (0.34, 0.04, 0.60)), ((0.45, 0.24, 0.42), (0.76, 0.03, 0.66)))[(i + j) % 2]:
                b.fill([(x + u, y + 0.03), (x + u + t, y + 0.03), (x + u + t + 0.36, y + 1.22), (x + u + 0.36, y + 1.22)], g(v), 0)
    b.dotted(lambda x, y: 0.25 + 0 * x, g(0.22), 60); return b


def cog(b, x, y, r, n, v, turn=0.0, hub=0.32, holes=5, tooth=0.16, line=0.022):
    """A gear wheel."""
    a = []
    for i in range(n):
        t = 2 * math.pi * (i + turn) / n; w = 2 * math.pi / n; a += [(x + q * math.cos(t + u * w), y + q * math.sin(t + u * w)) for u, q in ((-0.32, r * (1 - tooth)), (-0.20, r), (0.20, r), (0.32, r * (1 - tooth)))]
    b.fill(a, v, line); [b.disc(x + r * 0.56 * math.cos(2 * math.pi * (i + turn) / holes), y + r * 0.56 * math.sin(2 * math.pi * (i + turn) / holes), r * 0.17, BLACK, 0) for i in range(holes)]; b.disc(x, y, r * hub, g(1.0), line); b.disc(x, y, r * hub * 0.4, BLACK, 0)


def gears(px):
    """The back of a clock: wheels in wheels."""
    b = Tile(2.5, px, g(0.34), 67); b.dotted(lambda x, y: 0.30 + 0 * x, g(0.16), 50)
    for x, y, r, n, v, t in ((0.55, 0.60, 0.62, 22, 0.72, 0), (1.62, 0.36, 0.44, 16, 0.86, 0.3), (2.25, 1.10, 0.50, 18, 0.78, 0.1), (1.28, 1.28, 0.56, 20, 0.92, 0.5), (0.34, 1.72, 0.48, 16, 0.84, 0.2), (1.95, 2.02, 0.46, 16, 0.70, 0.4), (1.10, 2.16, 0.32, 12, 0.96, 0.0), (0.95, 0.10, 0.22, 10, 1.0, 0.3), (1.72, 0.92, 0.20, 9, 1.0, 0.1), (0.62, 1.24, 0.16, 8, 1.0, 0.5)):
        cog(b, x, y, r, n, g(v), t)
    [b.stroke([(x, y), (x + 0.35, y + 0.10)], 0.05, BLACK, 0) or b.stroke([(x, y), (x + 0.35, y + 0.10)], 0.022, g(1.0), 0) for x, y in ((0.20, 1.10), (1.45, 1.75), (2.0, 0.55))]; return b


def books(px):
    """Law books: six boards of them, all the same size, one that fell asleep."""
    b = Tile(2.5, px, BLACK, 71); r = np.random.default_rng(71); H = 2.5 / 6
    for j in range(6):
        y = j * H; b.fill(R(-0.1, y, 2.6, y + 0.045), g(0.72), 0.012); x = 0.0
        while x < 2.5 - 1e-6:
            w = min(float(r.choice([0.055, 0.07, 0.085, 0.10])), 2.5 - x); w = 2.5 - x if 2.5 - x - w < 0.05 else w; h = float(r.choice([0.28, 0.30, 0.33])); v = float(r.choice([0.66, 0.78, 0.90, 1.0])); lean = 0.05 if r.random() < 0.05 else 0.0
            b.fill([(x + 0.005, y + 0.050), (x + w - 0.005, y + 0.050), (x + w - 0.005 + lean, y + 0.05 + h), (x + 0.005 + lean, y + 0.05 + h)], g(v), 0.007); [b.stroke([(x + 0.010 + lean * q / 0.3, y + 0.05 + q), (x + w - 0.010 + lean * q / 0.3, y + 0.05 + q)], 0.014, g(v * 0.55), 0) for q in (0.05, h - 0.06)]
            if r.random() < 0.4:
                b.disc(x + w / 2, y + 0.05 + h * 0.55, w * 0.24, g(0.3), 0)
            x += w
    return b


def pad(px):
    """Quilted wall of a quiet cell: cushions 0.625 m, a button where four meet."""
    b = Tile(1.25, px, g(0.94), 73); s = 0.625
    for i in range(2):
        for j in range(2):
            x, y = i * s, j * s; b.fill(smooth([(x + 0.05, y + 0.03), (x + s - 0.05, y + 0.03), (x + s - 0.03, y + 0.24), (x + 0.30, y + 0.10), (x + 0.03, y + 0.20)], 6), g(0.74), 0); b.fill(smooth([(x + 0.08, y + s - 0.12), (x + 0.30, y + s - 0.08), (x + 0.30, y + s - 0.13), (x + 0.12, y + s - 0.17)], 6), g(1.0), 0)
            for u, v in ((0, 0), (s, 0), (0, s), (s, s)):                    # folds that run into the buttons
                d = np.array([s / 2 - u, s / 2 - v]); d /= np.linalg.norm(d); e = np.array([-d[1], d[0]]); [b.stroke([np.array([x + u, y + v]) + d * 0.05, np.array([x + u, y + v]) + d * 0.17 + e * 0.035 * q], [0.016, 0.004], BLACK, 0.2) for q in (-1, 1)]
    for v in (0.0, s):
        b.stroke([(v, -0.1), (v + 0.006, 0.4), (v - 0.005, 0.9), (v, 1.35)], 0.022, BLACK, 0.4); b.stroke([(-0.1, v), (0.4, v + 0.006), (0.9, v - 0.005), (1.35, v)], 0.022, BLACK, 0.4)
    [b.disc(u, v, 0.036, g(0.55), 0.014) for u in (0.0, s) for v in (0.0, s)]; return b


def reel(b, x, y, r, v, turn=0.0, line=0.018):
    b.disc(x, y, r, g(v), line); [b.disc(x + r * 0.52 * math.cos(a + turn), y + r * 0.52 * math.sin(a + turn), r * 0.24, BLACK, 0) for a in np.arange(3) * 2.0944]; b.disc(x, y, r * 0.17, g(1.0), line * 0.7)


def tapes(px):
    """The archive of everything that was ever taken away: reels, cassettes, tins."""
    b = Tile(2.5, px, g(0.22), 79); r = np.random.default_rng(79); H = 0.5
    for j in range(5):
        y = j * H; b.fill(R(-0.1, y, 2.6, y + 0.05), g(0.85), 0.014); x = 0.02
        while x < 2.44:
            k = int(r.integers(0, 4)); w = (0.40, 0.30, 0.12, 0.30)[k]; w = min(w, 2.5 - x); v = float(r.choice([0.66, 0.80, 0.95]))
            if w < 0.11:
                break
            if k == 0 and w > 0.38:
                reel(b, x + 0.19, y + 0.24, 0.18, v, r.uniform(0, 2))
            elif k in (1, 3) and w > 0.28:                                   # cassettes in a pile
                for q in range(2 if k == 1 else 1):
                    u = y + 0.06 + q * 0.19; b.fill(R(x + 0.01, u, x + 0.28, u + 0.18), g(v), 0.014); b.fill(R(x + 0.05, u + 0.05, x + 0.24, u + 0.13), g(0.25), 0.008); [b.disc(x + e, u + 0.09, 0.028, g(1.0), 0.008) for e in (0.095, 0.195)]
            else:
                b.fill(R(x + 0.01, y + 0.06, x + min(w, 0.12) - 0.01, y + 0.42), g(v), 0.012); b.disc(x + 0.055, y + 0.15, 0.022, BLACK, 0)
            x += w + 0.015
    [b.fill(R(x, -0.1, x + 0.05, 2.6), g(0.95), 0.014) for x in (0.0, 1.25)]; return b


def waves(px):
    """A floor that is a sea: brush waves, a bubble, somebody's tie clip."""
    b = Tile(2.5, px, g(0.62), 83); r = np.random.default_rng(83); f = b.wave(84, 2); b.dotted(lambda x, y: np.clip(f(x, y) * 1.3 - 0.45, 0, 0.7), g(0.42), 40)
    for j in range(5):
        y = 0.25 + j * 0.5; x0 = (j % 2) * 0.3
        for i in range(3):
            x = x0 + i * 0.833; L = r.uniform(0.42, 0.62); q = [(x + L * t, y + 0.055 * math.sin(t * 6.283) + 0.03 * math.sin(i + j)) for t in np.linspace(0, 1, 9)]; b.stroke(q, [0.006, 0.034, 0.030, 0.006], BLACK, 0.2); b.stroke([(a + 0.02, c + 0.045) for a, c in q[1:7]], [0.004, 0.022, 0.004], g(1.0), 0.2)
    for _ in range(7):
        x, y = r.uniform(0, 2.5, 2); b.disc(x, y, r.uniform(0.02, 0.045), g(0.95), 0.010)
    return b


def grid(px):
    """A steel grating you walk on; under it, nothing you want to know."""
    b = Tile(1.25, px, "#0b0813", 87)
    for v in np.arange(0, 1.25, 0.125):
        b.stroke([(-0.1, v + 0.030), (1.35, v + 0.030)], 0.030, BLACK, 0); b.stroke([(-0.1, v + 0.030), (1.35, v + 0.030)], 0.020, g(0.62), 0)
    for v in np.arange(0, 1.25, 0.3125):
        b.stroke([(v + 0.05, -0.1), (v + 0.05, 1.35)], 0.060, BLACK, 0); b.stroke([(v + 0.05, -0.1), (v + 0.05, 1.35)], 0.042, g(0.95), 0)
    return b


def city(px):
    """House fronts at night, 24 m: most people sleep. Drawn in its colors, it shines by itself."""
    b = Tile(24.0, px, "#1a1540", 89); r = np.random.default_rng(89); n = 12; s = 2.0
    for j in range(n):
        for i in range(n):
            x, y = i * s, j * s; u = r.random(); c = "#ffd36a" if u < 0.20 else "#ff9a4a" if u < 0.27 else "#8fd8ff" if u < 0.33 else "#d06aff" if u < 0.37 else "#2b2360" if u < 0.72 else "#120e2c"; b.fill(R(x + 0.42, y + 0.35, x + 1.62, y + 1.60), c, 0.10)
            if u < 0.27:
                b.fill(R(x + 0.42, y + 0.35, x + 1.62, y + 0.72), "#a8562a", 0); b.stroke([(x + 1.02, y + 0.35), (x + 1.02, y + 1.60)], 0.08, BLACK, 0)
            if u < 0.05:                                                     # somebody dances alone
                b.disc(x + 0.80, y + 1.05, 0.14, BLACK, 0); b.stroke([(x + 0.80, y + 0.95), (x + 0.84, y + 0.40)], 0.24, BLACK, 0); b.stroke([(x + 0.80, y + 0.80), (x + 0.52, y + 1.20)], 0.09, BLACK, 0)
    [b.stroke([(-1, v), (25, v)], 0.10, BLACK, 0.1) for v in (0.0, 8.0, 16.0)]; return b


def coffer(px):
    """The ceiling of a court: deep wooden boxes, a rose in each."""
    b = Tile(2.5, px, g(0.42), 47); r = np.random.default_rng(47); s = 1.25
    for i in range(2):
        for j in range(2):
            x, y = i * s, j * s; a, c, e = 0.03, 0.17, 0.30; Q = lambda d: [(x + d, y + d), (x + s - d, y + d), (x + s - d, y + s - d), (x + d, y + s - d)]                              # noqa: E731,B023
            b.fill(Q(a), g(0.96), 0.022); [b.stroke([(x + a + 0.03, y + q), (x + c - 0.03, y + q + r.uniform(-0.02, 0.02))], 0.010, g(0.62), 0.3) for q in r.uniform(0.2, 1.1, 3)]; o, n = Q(c), Q(e)
            [b.fill([o[t], o[(t + 1) % 4], n[(t + 1) % 4], n[t]], g((0.80, 0.60, 0.42, 0.66)[t]), 0.016) for t in range(4)]; b.fill(n, g(0.74), 0.016); m = (x + s / 2, y + s / 2)
            [b.disc(m[0] + 0.13 * math.cos(t), m[1] + 0.13 * math.sin(t), 0.075, g(0.95), 0.014) for t in np.arange(6) * math.pi / 3]; b.disc(m[0], m[1], 0.075, g(0.62), 0.014); [b.disc(x + u, y + v, 0.030, g(0.55), 0.010) for u in (0.10, s - 0.10) for v in (0.10, s - 0.10)]
    return b


SURFACES = {"coffer": (coffer, 2.5, 512), "panel": (panel, 2.5, 1024), "ctile": (ctile, 2.5, 512), "carpet": (carpet, 2.5, 512), "foam": (foam, 2.0, 512), "server": (server, 2.5, 1024), "glass": (glass, 2.5, 512), "gears": (gears, 2.5, 1024), "books": (books, 2.5, 1024), "pad": (pad, 1.25, 512), "tapes": (tapes, 2.5, 1024), "waves": (waves, 2.5, 512), "grid": (grid, 1.25, 512), "city": (city, 24.0, 1024)}


# =============================================================================================== pictures
def rays(b, w, h, c, d, n=14):
    b.fill(R(-1, -1, w + 1, h + 1), c, 0); b.rays(w / 2, h * 0.45, n, 0.0, 9, d, 2, 0.5)


def hush(b, x, y, k, line=0.04, suit="#f1edf8", tie=ACID, arm=True, lapel="#cbc2e6"):
    """MISTER HUSH from the belt up: a thin suit, a microphone cover for a face, one finger where the mouth would be."""
    P = lambda q: [(x + u * k, y + v * k) for u, v in q]                                                                                                                                                            # noqa: E731
    b.fill(smooth(P([(-0.62, -1.0), (-0.60, -0.30), (-0.42, -0.02), (-0.12, 0.10), (0.12, 0.10), (0.42, -0.02), (0.60, -0.30), (0.62, -1.0)]), 6), suit, line); b.fill(P([(-0.13, 0.09), (0.13, 0.09), (0.0, -0.62)]), PAPER, line * 0.7); b.fill(P([(-0.05, 0.02), (0.05, 0.02), (0.07, -0.42), (0.0, -0.55), (-0.07, -0.42)]), tie, line * 0.6)
    [b.fill(P([(s * 0.13, 0.10), (s * 0.30, -0.08), (s * 0.20, -0.20), (s * 0.03, -0.62)]), lapel, line * 0.7) for s in (-1, 1)]; b.fill(P([(-0.09, 0.05), (0.09, 0.05), (0.09, 0.22), (-0.09, 0.22)]), "#8f88a8", line * 0.7)
    o = oval(x, y + 0.52 * k, 0.34 * k, 0.40 * k); b.fill(o, "#a9a2c2", line, shade=("#4a4468", -60, 0.75, 0.055 * k)); keep = b.clip; b.clip = b.mask(o)
    for q in np.arange(-0.4, 0.5, 0.11):
        b.stroke(P([(-0.45, 0.52 + q - 0.18), (0.45, 0.52 + q + 0.18)]), line * 0.28, "#2c2742", 0); b.stroke(P([(-0.45, 0.52 + q + 0.18), (0.45, 0.52 + q - 0.18)]), line * 0.28, "#2c2742", 0)
    b.clip = keep; b.stroke(np.concatenate([o, o[:1]]), line, BLACK, 0.2)
    if arm:
        b.limb(P([(0.55, -0.75), (0.62, -0.20), (0.30, 0.05)]), [0.24 * k, 0.22 * k, 0.18 * k], suit, line); b.fill(P([(0.18, -0.04), (0.40, 0.12), (0.33, 0.24), (0.10, 0.10)]), PAPER, line * 0.7); b.fill(smooth(P([(0.16, 0.10), (0.24, 0.26), (0.08, 0.36), (-0.06, 0.28), (-0.04, 0.12)]), 5), PAPER, line * 0.8); b.limb(P([(0.03, 0.24), (0.0, 0.42), (0.0, 0.62)]), [0.10 * k, 0.095 * k, 0.085 * k], PAPER, line * 0.8)


@pic("poster_records")
def _poster_records(b, w, h):
    """Pull one from the hip, throw it: it jumps from one to the next."""
    rays(b, w, h, "#c9f24e", "#a9dc2c"); rec(b, 0.50, 0.62, 0.36, HOT); hand(b, 0.78, 0.42, 0.17, 40, 1, cuff="#2c2742"); [b.stroke([(0.10, y), (0.24, y + 0.03)], 0.05, BLACK, 0.1) for y in (0.50, 0.66, 0.82)]
    q = [(0.86, 0.80), (1.70, 1.10), (1.02, 1.42), (1.74, 1.76)]
    for a, c in zip(q[:-1], q[1:]):
        b.stroke([a, c], 0.055, BLACK, 0.05)
    [b.disc(x, y, 0.17, "#2c2742", 0.03) or b.stroke([(x - 0.08, y - 0.06), (x + 0.08, y + 0.08)], 0.035, PAPER, 0) or b.stroke([(x + 0.08, y - 0.06), (x - 0.08, y + 0.08)], 0.035, PAPER, 0) for x, y in q[1:3]]; b.fill([(1.86, 1.86), (1.60, 1.80), (1.72, 1.62)], BLACK, 0); frame(b, w, h, 0.06)


def rec(b, x, y, r, c=HOT, line=0.03, ry=None):
    """A record."""
    ry = ry or r; b.disc(x, y, r, "#1b1628", line, ry=ry); [b.stroke(oval(x, y, r * q, ry * q, 0, 40, a, a + 70), line * 0.4, "#8f88a8", 0) for q in (0.88, 0.76, 0.64) for a in (20, 200)]; b.disc(x, y, r * 0.44, c, line * 0.8, ry=ry * 0.44); b.disc(x, y, r * 0.09, PAPER, line * 0.5, ry=ry * 0.09)


@pic("poster_theremin")
def _poster_theremin(b, w, h):
    """Hands apart: wide and weak. Hands close: thin and strong."""
    rays(b, w, h, "#6a3fe8", "#5a2fd0"); b.stroke([(0, 1.0), (2, 1.0)], 0.05, BLACK, 0.1)
    for y, d, n, t in ((1.48, 0.62, 3, 0.05), (0.52, 0.27, 1, 0.13)):
        for s in (-1, 1):
            hand(b, 1.0 + s * d, y - 0.12, 0.19, 0, s, c="#b8f03a", cuff=NIGHT)
        if n > 1:                                                            # wide: three weak bolts
            for i in range(n):
                p = [(1.0 - d + 0.12 + (2 * d - 0.24) * q / 6, y + 0.02 + 0.15 * i + (0.055 if q % 2 else -0.055) * (1 if 0 < q < 6 else 0)) for q in range(7)]; b.stroke(p, t + 0.05, BLACK, 0); b.stroke(p, t, "#aef2ff", 0)
        else:                                                                # close: one that hits
            p = [(1.0 - d + 0.08, y + 0.14), (1.0 - 0.04, y + 0.17), (1.0 + 0.03, y + 0.10), (1.0 + d - 0.08, y + 0.14)]; b.stroke(p, t + 0.07, BLACK, 0); b.stroke(p, t, "#ffffff", 0); [b.stroke([(1.0 + u, y + 0.34), (1.0 + u * 1.5, y + 0.44)], 0.035, "#ffffff", 0) for u in (-0.16, 0.0, 0.16)]
    frame(b, w, h, 0.06)


@pic("poster_micdrop")
def _poster_micdrop(b, w, h):
    """Round and round on its cable, then down."""
    rays(b, w, h, "#ff8a3a", "#f2702a"); b.stroke(oval(0.86, 1.22, 0.62, 0.30, 0, 40, 150, 470), 0.05, BLACK, 0.1); hand(b, 0.86, 1.02, 0.19, 0, 1, cuff=NIGHT); b.stroke([(0.90, 1.18), (1.20, 1.36), (1.46, 1.30)], 0.045, BLACK, 0.1)
    def mic(x, y, t, r):                                                     # noqa: E306
        c, s = math.cos(math.radians(t)), math.sin(math.radians(t)); P = lambda q: [(x + r * (u * c - v * s), y + r * (u * s + v * c)) for u, v in q]; b.fill(P([(-0.32, 0), (0.32, 0), (0.20, -1.9), (-0.20, -1.9)]), "#2c2742", 0.03); b.disc(x, y + 0 * r, r * 0.62, "#d8d2e8", 0.035); [b.stroke(P([(-0.5, q), (0.5, q)]), 0.014, BLACK, 0) for q in (-0.2, 0.05, 0.3)]                                              # noqa: E731
    mic(1.60, 1.34, 100, 0.16); mic(1.46, 0.46, 180, 0.17); b.fill([(1.38, 1.04), (1.54, 1.04), (1.54, 0.90), (1.64, 0.90), (1.46, 0.72), (1.28, 0.90), (1.38, 0.90)], BLACK, 0); [b.stroke(oval(1.46, 0.24, q, q * 0.28, 0, 40), 0.03, PAPER, 0) for q in (0.24, 0.36)]; [b.stroke([(1.46 + s * 0.30, 0.34), (1.46 + s * 0.44, 0.50)], 0.04, BLACK, 0.1) for s in (-1, 1)]; frame(b, w, h, 0.06)


def _gun(b, P, c, kind):
    if kind == 0:                                                            # a square one with a crossed grip
        b.fill(P([(-0.5, 0.0), (0.42, 0.0), (0.42, 0.24), (-0.5, 0.24)]), c, 0.04); b.fill(P([(0.42, 0.06), (0.62, 0.06), (0.62, 0.16), (0.42, 0.16)]), BLACK, 0.02); b.fill(P([(-0.12, 0.0), (0.06, 0.0), (0.0, -0.38), (-0.18, -0.38)]), "#2c2742", 0.03); b.fill(P([(0.22, 0.0), (0.36, 0.0), (0.36, -0.46), (0.22, -0.46)]), "#2c2742", 0.03); b.stroke(P([(-0.5, 0.18), (-0.82, 0.18), (-0.82, -0.06)]), 0.06, BLACK, 0)
    else:                                                                    # a smooth one with a long lid
        b.fill(smooth(P([(-0.6, -0.16), (-0.2, -0.26), (0.02, -0.10), (0.20, -0.26), (0.36, -0.08), (0.50, 0.02), (0.50, 0.20), (-0.6, 0.20)]), 5), c, 0.04); b.fill(P([(-0.52, 0.20), (0.34, 0.20), (0.34, 0.30), (-0.52, 0.30)]), "#aef2ff", 0.03); b.fill(P([(0.48, 0.06), (0.66, 0.06), (0.66, 0.15), (0.48, 0.15)]), BLACK, 0.02); b.disc(*P([(-0.05, 0.02)])[0], 0.05, BLACK, 0)


@pic("poster_gun")
def _poster_gun(b, w, h, q=0):
    """Two hands, a gun, a row of holes in a paper head."""
    c = ("#3fd0f0", "#ff5fb0")[q % 2]; rays(b, w, h, c, ("#28b4d8", "#ec3f98")[q % 2]); P = lambda p: [(0.74 + u * 0.82, 0.74 + v * 0.82) for u, v in p]; _gun(b, P, "#ffe14a" if q == 0 else PAPER, q % 2)                                     # noqa: E731
    hand(b, 0.70, 0.52, 0.15, 12, 1, cuff=NIGHT); hand(b, 0.99, 0.46, 0.15, 6, -1, cuff=NIGHT); [b.stroke([(1.34 + 0.13 * i, 0.83 + 0.10 * i), (1.42 + 0.13 * i, 0.89 + 0.10 * i)], 0.05, BLACK, 0) for i in range(3)]; b.disc(1.62, 1.56, 0.26, PAPER, 0.04); [b.disc(1.62 + x, 1.56 + y, 0.035, BLACK, 0) for x, y in ((-0.10, 0.04), (0.02, 0.10), (0.12, 0.0), (0.0, -0.10))]; b.fill([(1.50, 1.32), (1.74, 1.32), (1.90, 1.10), (1.34, 1.10)], PAPER, 0.04); frame(b, w, h, 0.06)


@pic("poster_katana")
def _poster_katana(b, w, h):
    """Wait for the tick, then cut the clock in half."""
    rays(b, w, h, "#ffc83a", "#f7ae22"); b.disc(1.28, 1.20, 0.50, PAPER, 0.05); [b.stroke([(1.28 + 0.40 * math.cos(a), 1.20 + 0.40 * math.sin(a)), (1.28 + 0.46 * math.cos(a), 1.20 + 0.46 * math.sin(a))], 0.035, BLACK, 0) for a in np.arange(12) * math.pi / 6]; b.stroke([(1.28, 1.20), (1.28, 1.52)], 0.05, BLACK, 0); b.stroke([(1.28, 1.20), (1.46, 1.10)], 0.05, BLACK, 0)
    b.fill([(0.72, 0.56), (1.88, 1.70), (1.94, 1.86), (0.62, 0.66)], "#e8f4ff", 0.035); b.stroke([(0.78, 0.66), (1.80, 1.66)], 0.02, "#8fb0d0", 0); b.fill([(0.24, 0.20), (0.34, 0.10), (0.72, 0.50), (0.62, 0.60)], "#2c2742", 0.03); b.fill([(0.54, 0.72), (0.78, 0.48), (0.84, 0.54), (0.60, 0.78)], HOT, 0.03); hand(b, 0.42, 0.30, 0.15, -45, 1, cuff=NIGHT); hand(b, 0.58, 0.46, 0.15, -45, 1, cuff=NIGHT); [b.stroke([(0.30 + q, 1.30 + q * 0.3), (0.52 + q, 1.62 + q * 0.3)], [0.05, 0.015], BLACK, 0.1) for q in (0.0, 0.16)]; frame(b, w, h, 0.06)


def dirt(b, w, h, seed, a="#5a3b4e", d="#39233c"):
    """The earth behind the windows of a house that stands on its head."""
    b.fill(R(-1, -1, w + 1, h + 1), a, 0); r = np.random.default_rng(seed)
    for i, (y0, c) in enumerate(((0.62, "#6e4a52"), (0.36, "#49304a"), (0.16, "#2f1d38"))):
        q = [(x, h * y0 + 0.07 * math.sin(x * 4.0 + i * 2 + seed) + 0.03 * math.sin(x * 11 + seed)) for x in np.linspace(-0.1, w + 0.1, 24)]; b.fill(q + [(w + 1, -1), (-1, -1)], c, 0.03)
    b.dots(lambda x, y: np.clip(0.55 - y / h * 0.5, 0, 0.6), d, 0.06)
    for _ in range(14):
        x, y = r.uniform(0.05, w - 0.05), r.uniform(0.05, h - 0.05); b.fill(oval(x, y, r.uniform(0.03, 0.09), r.uniform(0.02, 0.06), r.uniform(0, 90), 12), ("#8a6a70", "#a08078", "#231428")[int(r.integers(0, 3))], 0.018)


@pic("soil")
def _soil(b, w, h, q=0):
    """What the staff sees through the windows: 0 a buried drummer, 1 a mole with headphones, 2 worms at a party."""
    dirt(b, w, h, 5 + q)
    if q == 0:
        b.disc(1.0, 1.26, 0.30, BONE, 0.04); b.fill(R(0.86, 0.90, 1.14, 1.06), BONE, 0.035); [b.disc(1.0 + s * 0.12, 1.26, 0.085, BLACK, 0) for s in (-1, 1)]; b.fill([(1.0, 1.18), (0.96, 1.09), (1.04, 1.09)], BLACK, 0); [b.stroke([(0.90 + 0.05 * i, 0.92), (0.90 + 0.05 * i, 1.04)], 0.014, BLACK, 0) for i in range(5)]; b.stroke(oval(1.0, 1.28, 0.36, 0.38, 0, 24, 0, 180), 0.07, HOT, 0); [b.disc(1.0 + s * 0.35, 1.24, 0.10, HOT, 0.03) for s in (-1, 1)]
        [b.stroke([(0.62, 0.80 - 0.15 * i), (1.38, 0.80 - 0.15 * i)], 0.10, BLACK, 0.1) or b.stroke([(0.62, 0.80 - 0.15 * i), (1.38, 0.80 - 0.15 * i)], 0.055, BONE, 0.1) for i in range(4)]; b.stroke([(1.0, 0.92), (1.0, 0.2)], 0.12, BLACK, 0); b.stroke([(1.0, 0.92), (1.0, 0.2)], 0.075, BONE, 0); [b.stroke([(1.0 + s * 0.40, 0.76), (1.0 + s * 0.66, 0.50), (1.0 + s * 0.52, 1.02 if s > 0 else 0.30)], 0.06, BLACK, 0.1) or b.stroke([(1.0 + s * 0.40, 0.76), (1.0 + s * 0.66, 0.50), (1.0 + s * 0.52, 1.02 if s > 0 else 0.30)], 0.034, BONE, 0.1) for s in (-1, 1)]; b.stroke([(1.52, 1.02), (1.76, 1.40)], 0.05, WARM, 0)
    elif q == 1:
        b.fill(smooth([(0.30, 0.55), (0.55, 1.10), (1.10, 1.26), (1.60, 0.98), (1.72, 0.55), (1.40, 0.30), (0.60, 0.30)], 8), "#1c1428", 0.05); b.fill(smooth([(0.66, 0.42), (0.62, 0.86), (0.96, 1.08), (1.34, 0.86), (1.36, 0.42)], 7), "#6a5a78", 0.04); b.disc(1.0, 0.70, 0.13, "#ff9ab8", 0.03); [b.stroke([(1.0 + s * 0.16, 0.88), (1.0 + s * 0.26, 0.84)], 0.03, BLACK, 0) for s in (-1, 1)]; b.stroke(oval(1.0, 0.86, 0.36, 0.30, 0, 24, 10, 170), 0.06, ACID, 0); [b.disc(1.0 + s * 0.36, 0.84, 0.10, ACID, 0.03) for s in (-1, 1)]; [b.fill(smooth([(1.0 + s * 0.42, 0.30), (1.0 + s * 0.66, 0.36), (1.0 + s * 0.62, 0.56), (1.0 + s * 0.40, 0.50)], 5), "#ff9ab8", 0.03) for s in (-1, 1)]; b.fill([(0.76, 0.56), (0.92, 0.50), (1.08, 0.50), (1.24, 0.56), (1.0, 0.46)], PAPER, 0.02)
        [b.disc(x, y, 0.06, WARM, 0.02) or b.stroke([(x + 0.05, y), (x + 0.05, y + 0.22), (x + 0.14, y + 0.18)], 0.03, WARM, 0) for x, y in ((0.34, 1.42), (1.62, 1.50))]
    else:
        for i, (x, c, t) in enumerate(((0.42, HOT, 0.0), (0.98, ACID, 1.2), (1.52, CYAN, 2.4))):
            p = [(x + 0.13 * math.sin(4.2 * v + t), 0.25 + 1.0 * v) for v in np.linspace(0, 1, 9)]; b.limb(p, [0.20, 0.19, 0.17], c, 0.035); e = p[-1]; b.eye(e[0] - 0.05, e[1] + 0.02, 0.06, iris=BLACK, line=0.014); b.eye(e[0] + 0.07, e[1] + 0.02, 0.06, iris=BLACK, line=0.014); b.stroke([(e[0] - 0.05, e[1] - 0.10), (e[0] + 0.01, e[1] - 0.13), (e[0] + 0.07, e[1] - 0.09)], 0.02, BLACK, 0); b.fill([(e[0] - 0.10, e[1] + 0.10), (e[0] + 0.10, e[1] + 0.10), (e[0] + 0.0, e[1] + 0.34)], (WARM, PAPER, HOT)[i], 0.025)
    for x, l in ((0.15, 0.5), (0.72, 0.3), (1.86, 0.62), (1.30, 0.24)):      # roots: they grow down on the other side, so up here
        b.stroke(smooth([(x, h + 0.1), (x + 0.05, h - l * 0.5), (x - 0.03, h - l)], 6, False), [0.06, 0.03, 0.008], "#c9a07a", 0.2)
    b.fill([(1.45, 2.1), (1.62, 2.1), (1.10, -0.1), (0.93, -0.1)], "#8a6a80", 0) if False else None; frame(b, w, h, 0.05)


@pic("hush")
def _hush(b, w, h):
    """The head of the house, painted in oil, not in noise."""
    b.fill(R(-1, -1, w + 1, h + 1), "#3a2a78", 0); b.dots(lambda x, y: np.clip(np.hypot(x - 1.0, y - 1.2) * 0.75 - 0.2, 0, 0.8), "#17122e", 0.08); b.disc(1.0, 1.28, 0.66, ACID, 0.04); hush(b, 1.0, 0.72, 1.0, 0.045)
    [b.fill(q, "#e0b84a", 0.03) for q in (R(-0.1, -0.1, 2.1, 0.13), R(-0.1, 1.87, 2.1, 2.1), R(-0.1, -0.1, 0.13, 2.1), R(1.87, -0.1, 2.1, 2.1))]; frame(b, w, h, 0.03)


@pic("fish")
def _fish(b, w, h):
    """The tank: five sharks in ties at a table, a small fish signs. 4 x 2."""
    b.fill(R(-1, -1, w + 1, h + 1), "#1668b8", 0); b.dots(lambda x, y: np.clip(1.0 - y / h * 1.1, 0, 0.85), "#0a2f78", 0.08); [b.fill([(x, 2.1), (x + 0.28, 2.1), (x - 0.35, -0.1), (x - 0.95, -0.1)], "#2f8ad8", 0) for x in (0.9, 2.1, 3.3)]
    b.fill([(0.35, 0.50), (3.65, 0.50), (3.85, 0.30), (0.15, 0.30)], "#0a1f4a", 0.04)
    for x, s, k, c in ((0.62, 1, 0.8, HOT), (1.35, 1, 1.0, ACID), (2.75, -1, 1.0, WARM), (3.42, -1, 0.8, "#d06aff")):
        P = lambda q: [(x + s * u * k, 1.02 + v * k) for u, v in q]; b.fill(smooth(P([(0.42, 0.12), (0.10, 0.34), (-0.16, 0.30), (-0.30, 0.0), (-0.32, -0.62), (0.22, -0.62), (0.20, -0.10), (0.36, -0.02)]), 6), "#8fa6c8", 0.04, shade=("#4a5f90", -70, 0.5, 0.06)); b.fill(P([(0.0, 0.33), (-0.10, 0.60), (-0.22, 0.28)]), "#8fa6c8", 0.035); b.eye(*P([(0.18, 0.16)])[0], 0.045 * k, iris=BLACK, line=0.014)                              # noqa: E731,B023
        b.teeth(P([(0.40, 0.08), (0.24, 0.02), (0.16, 0.05)]), 4, 0.07 * k, PAPER, -s, 0.012); b.fill(P([(0.05, -0.14), (0.15, -0.14), (0.14, -0.52), (0.09, -0.60), (0.04, -0.52)]), c, 0.025)
    b.fill(smooth([(1.90, 0.78), (2.08, 0.88), (2.22, 0.78), (2.34, 0.88), (2.34, 0.68), (2.22, 0.76), (2.08, 0.66)], 4), WARM, 0.03); b.eye(1.98, 0.79, 0.03, line=0.010); b.fill(R(1.92, 0.50, 2.20, 0.56), PAPER, 0.015); [b.disc(x, y, r, "#bfe8ff", 0.018) for x, y, r in ((0.3, 1.6, 0.05), (0.42, 1.78, 0.03), (2.05, 1.5, 0.05), (2.12, 1.72, 0.035), (3.75, 1.66, 0.05), (1.62, 1.82, 0.03))]; frame(b, w, h, 0.045)


@pic("strip")
def _strip(b, w, h):
    """Four channels of a mixing desk, 2 x 2: knobs on top, faders below."""
    b.fill(R(-1, -1, w + 1, h + 1), "#2a2446", 0)
    for i in range(4):
        x = 0.25 + 0.5 * i; c = (HOT, ACID, CYAN, WARM)[i]; b.fill(R(x - 0.23, -0.1, x + 0.23, 2.1), ("#3a3260", "#332b56")[i % 2], 0.02)
        for j in range(4):
            y = 1.84 - 0.24 * j; b.disc(x, y, 0.085, (c, PAPER, "#8f88a8", PAPER)[j], 0.022); a = (i * 1.7 + j * 1.1) % 4.2 - 0.5; b.stroke([(x, y), (x + 0.07 * math.cos(a), y + 0.07 * math.sin(a))], 0.022, BLACK, 0)
        b.stroke([(x, 0.12), (x, 0.92)], 0.045, BLACK, 0); [b.stroke([(x + 0.09, 0.14 + 0.095 * q), (x + (0.18 if q % 4 == 0 else 0.14), 0.14 + 0.095 * q)], 0.012, "#a9a2c2", 0) for q in range(9)]; y = 0.24 + 0.16 * ((i * 3 + 1) % 4); b.fill(R(x - 0.10, y - 0.075, x + 0.10, y + 0.075), PAPER, 0.022); b.stroke([(x - 0.10, y), (x + 0.10, y)], 0.022, c, 0)
    frame(b, w, h, 0.02)


@pic("copier")
def _copier(b, w, h):
    """The honest side of a copier."""
    b.fill(R(-1, -1, 2, 2), "#e4e0f0", 0); b.fill(R(0.10, 0.62, 0.90, 0.90), "#2c2742", 0.03); [b.disc(0.20 + 0.10 * i, 0.76, 0.03, c, 0.01) for i, c in enumerate((ACID, HOT, CYAN))]; b.fill(R(0.55, 0.68, 0.84, 0.84), "#3fd0f0", 0.02); [b.fill(R(0.12, 0.10 + 0.24 * i, 0.88, 0.30 + 0.24 * i), "#c9c4dc", 0.025) or b.stroke([(0.38, 0.20 + 0.24 * i), (0.62, 0.20 + 0.24 * i)], 0.04, BLACK, 0) for i in range(2)]; frame(b, w, h, 0.045)


@pic("liftdoor")
def _liftdoor(b, w, h):
    """Two leaves, a slit, a round window with nothing behind it. 1 x 2."""
    b.fill(R(-1, -1, 2, 3), "#c9c6dc", 0); b.dots(lambda x, y: np.clip(0.7 - y / h, 0, 0.6), "#7a74a0", 0.07); b.stroke([(0.5, 0), (0.5, 2)], 0.035, BLACK, 0); [b.disc(0.5 + s * 0.24, 1.36, 0.12, "#17122e", 0.03) or b.stroke([(0.5 + s * 0.24 - 0.05, 1.33), (0.5 + s * 0.24 + 0.03, 1.43)], 0.022, "#9fd0ff", 0) for s in (-1, 1)]; [b.fill([(0.5 + s * 0.08, 0.30), (0.5 + s * 0.38, 0.30), (0.5 + s * 0.38, 0.90), (0.5 + s * 0.08, 0.90)], "#dedbec", 0.022) for s in (-1, 1)]; frame(b, w, h, 0.05)


@pic("trophy")
def _trophy(b, w, h, q=0):
    """A golden record behind glass, bought, not earned: a gag is tied over the hole."""
    b.fill(R(-1, -1, 2, 2), ("#2a1f5a", "#1f3a3a")[q % 2], 0); b.disc(0.5, 0.54, 0.34, "#ffc83a", 0.035); [b.stroke(oval(0.5, 0.54, r, None, 0, 40, a, a + 80), 0.014, "#a8741a", 0) for r in (0.30, 0.25, 0.20) for a in (30, 210)]; b.disc(0.5, 0.54, 0.13, (HOT, ACID)[q % 2], 0.025); b.disc(0.5, 0.54, 0.03, BLACK, 0)
    b.fill([(0.14, 0.50), (0.86, 0.62), (0.86, 0.50), (0.14, 0.38)], PAPER, 0.025) if q % 2 else (b.stroke([(0.38, 0.42), (0.62, 0.66)], 0.05, PAPER, 0), b.stroke([(0.62, 0.42), (0.38, 0.66)], 0.05, PAPER, 0)); b.fill(R(0.32, 0.07, 0.68, 0.15), "#e0b84a", 0.02); frame(b, w, h, 0.05, "#0c0a12")


@pic("scores")
def _scores(b, w, h):
    """Charts that only go down: the quieter, the better. 2 x 1."""
    b.fill(R(-1, -1, w + 1, h + 1), PAPER, 0); [b.stroke([(0.14, 0.14 + 0.17 * i), (1.88, 0.14 + 0.17 * i)], 0.010, "#b8b0d0", 0) for i in range(5)]; [b.fill(R(0.20 + 0.20 * i, 0.12, 0.33 + 0.20 * i, 0.12 + 0.70 * math.exp(-i * 0.36)), (HOT, "#ff7a3a", WARM, ACID, CYAN, UV, "#9fd0ff", "#c9c4dc")[i], 0.02) for i in range(8)]; b.stroke([(0.26, 0.90), (0.60, 0.66), (0.95, 0.42), (1.40, 0.24), (1.82, 0.17)], 0.035, BLACK, 0.1); frame(b, w, h, 0.045)


@pic("cassette")
def _cassette(b, w, h, q=0):
    """2 x 1."""
    c, d = ((ACID, "#7ab81a"), (HOT, "#b81f68"))[q % 2]; b.fill(R(-1, -1, w + 1, h + 1), "#2a2446", 0); b.fill(R(0.14, 0.24, 1.86, 0.90), c, 0.03); b.fill(R(0.14, 0.24, 1.86, 0.40), d, 0.02); b.fill(R(0.55, 0.44, 1.45, 0.72), "#17122e", 0.03); [b.disc(x, 0.58, 0.11, PAPER, 0.025) or b.disc(x, 0.58, 0.04, BLACK, 0) for x in (0.72, 1.28)]; [b.stroke([(0.30, y), (0.48, y)], 0.03, BLACK, 0.1) for y in (0.80,)]; b.fill([(0.45, -0.1), (1.55, -0.1), (1.42, 0.18), (0.58, 0.18)], "#4a4468", 0.025); frame(b, w, h, 0.035)


@pic("grille3")
def _grille3(b, w, h):
    """A clean vent."""
    b.fill(R(-1, -1, 2, 2), "#141022", 0); [b.fill([(0.08, 0.12 + 0.132 * i), (0.92, 0.12 + 0.132 * i), (0.92, 0.185 + 0.132 * i), (0.08, 0.185 + 0.132 * i)], "#e4e0f0", 0.014) for i in range(6)]; [b.fill(q, "#f2f0fa", 0.022) for q in (R(-0.1, -0.1, 0.09, 1.1), R(0.91, -0.1, 1.1, 1.1), R(-0.1, -0.1, 1.1, 0.09), R(-0.1, 0.91, 1.1, 1.1))]


# ---- pictures that shine by themselves (sheet "screen", unshaded)
@pic("logo")
def _logo(b, w, h):
    """The sign of the house: a mouth and a finger. 2 x 2."""
    b.fill(R(-1, -1, w + 1, h + 1), "#0d0a1c", 0); b.disc(1.0, 1.0, 0.90, ACID, 0); b.disc(1.0, 1.0, 0.80, "#0d0a1c", 0); b.fill(smooth([(0.36, 1.02), (0.70, 1.26), (1.0, 1.16), (1.30, 1.26), (1.64, 1.02), (1.30, 0.80), (1.0, 0.74), (0.70, 0.80)], 8), PAPER, 0); b.stroke([(0.40, 1.02), (0.72, 1.00), (1.0, 1.03), (1.28, 1.00), (1.60, 1.02)], 0.045, "#0d0a1c", 0)
    b.limb([(1.0, 0.16), (1.0, 0.70), (1.0, 1.42)], [0.36, 0.30, 0.25], ACID, 0.0); b.stroke(np.concatenate([oval(1.0, 1.42, 0.17, 0.17, 0, 20, 0, 180), [(0.82, 0.30)]]), 0.05, "#0d0a1c", 0); b.stroke([(1.17, 1.42), (1.18, 0.30)], 0.05, "#0d0a1c", 0); b.fill(oval(1.0, 1.42, 0.08, 0.10), "#0d0a1c", 0)


@pic("vu")
def _vu(b, w, h, q=0):
    """A needle that is afraid of the red. 2 x 1."""
    b.fill(R(-1, -1, w + 1, h + 1), "#ffcf7a", 0); b.dots(lambda x, y: np.clip(0.8 - y / h, 0, 0.7), "#f09a3a", 0.06); a = np.radians(np.linspace(150, 62, 20)); b.stroke([(1.0 + 0.80 * math.cos(t), 0.02 + 0.80 * math.sin(t)) for t in a], 0.035, BLACK, 0); a = np.radians(np.linspace(62, 30, 10)); b.stroke([(1.0 + 0.80 * math.cos(t), 0.02 + 0.80 * math.sin(t)) for t in a], 0.09, "#ff2f3f", 0)
    for i in range(11):
        t = math.radians(150 - 12 * i); b.stroke([(1.0 + 0.80 * math.cos(t), 0.02 + 0.80 * math.sin(t)), (1.0 + 0.90 * math.cos(t), 0.02 + 0.90 * math.sin(t))], 0.03 if i % 2 else 0.045, BLACK if i < 8 else "#c81f2f", 0)
    t = math.radians((118, 52, 88)[q % 3]); b.stroke([(1.0, 0.02), (1.0 + 0.86 * math.cos(t), 0.02 + 0.86 * math.sin(t))], [0.05, 0.02], BLACK, 0); b.disc(1.0, 0.02, 0.13, BLACK, 0); frame(b, w, h, 0.06, "#0d0a1c")


@pic("mon")
def _mon(b, w, h, q=0):
    """What the staff looks at all day."""
    c = ("#0f2a3a", "#1a1040", "#10301a", "#3a1030")[q % 4]; b.fill(R(-1, -1, 2, 2), c, 0)
    if q % 4 == 0:                                                           # a line with no pulse
        b.stroke([(0.08, 0.5), (0.92, 0.5)], 0.05, CYAN, 0); [b.stroke([(0.1, y), (0.9, y)], 0.008, "#2a5a70", 0) for y in (0.2, 0.35, 0.65, 0.8)]
    elif q % 4 == 1:                                                         # solitaire
        [b.fill(R(0.10 + 0.21 * i, 0.12, 0.26 + 0.21 * i, 0.40 + 0.12 * (i % 3)), (PAPER, "#ff9ab8", PAPER, "#d8ccff")[i], 0.02) or b.disc(0.18 + 0.21 * i, 0.26, 0.035, (HOT, BLACK, BLACK, HOT)[i], 0) for i in range(4)]; b.fill(R(0.10, 0.70, 0.26, 0.92), UV, 0.02)
    elif q % 4 == 2:                                                         # bars, almost asleep
        [b.fill(R(0.10 + 0.10 * i, 0.10, 0.17 + 0.10 * i, 0.16 + 0.05 * ((i * 5) % 4)), ACID, 0) for i in range(8)]
    else:                                                                    # a sleeping face
        b.disc(0.5, 0.5, 0.32, "#ffd36a", 0.03); [b.stroke(oval(0.5 + s * 0.13, 0.54, 0.07, 0.05, 0, 12, 180, 360), 0.03, BLACK, 0) for s in (-1, 1)]; b.stroke([(0.42, 0.36), (0.58, 0.36)], 0.03, BLACK, 0)
    frame(b, w, h, 0.07, "#0d0a1c")


@pic("dial")
def _dial(b, w, h):
    """The face of the great clock: strokes, no numbers, an eye in the middle. 2 x 2."""
    b.fill(R(-1, -1, 3, 3), "#5a3a18", 0); b.disc(1.0, 1.0, 0.97, "#ffe9b0", 0.05); b.disc(1.0, 1.0, 0.74, "#ffd98a", 0.02); [b.stroke([(1 + r0 * math.sin(a), 1 + r0 * math.cos(a)), (1 + 0.92 * math.sin(a), 1 + 0.92 * math.cos(a))], t, BLACK, 0) for i in range(60) for a in [i * math.pi / 30] for r0, t in [(0.76, 0.055) if i % 15 == 0 else (0.80, 0.032) if i % 5 == 0 else (0.88, 0.010)]]
    b.rays(1.0, 1.0, 12, 0.30, 0.70, "#e0a03a", 0, 0.45); b.eye(1.0, 1.0, 0.24, iris=UV, line=0.035)


@pic("moon")
def _moon(b, w, h):
    """The moon is a record tonight. 2 x 2."""
    b.fill(R(-1, -1, 3, 3), "#2a1a5a", 0); b.disc(1.0, 1.0, 0.96, "#ffe9b8", 0.0); b.dots(lambda x, y: np.clip((x - y) * 0.55 + 0.05, 0, 0.75) * (np.hypot(x - 1, y - 1) < 0.95), "#ffb86a", 0.07); [b.stroke(oval(1.0, 1.0, r, None, 0, 50, a, a + 100), 0.012, "#c98a4a", 0) for r in (0.84, 0.72, 0.60, 0.48) for a in (15, 195)]; b.disc(1.0, 1.0, 0.32, HOT, 0.03); b.disc(1.0, 1.0, 0.06, "#2a1a5a", 0.02); [b.stroke(oval(1 + s * 0.13, 1.06, 0.06, 0.05, 0, 12, 0, 180), 0.03, BLACK, 0) for s in (-1, 1)]; b.stroke(oval(1.0, 0.92, 0.14, 0.12, 0, 16, 200, 340), 0.035, BLACK, 0)


@pic("bigshow")
def _bigshow(b, w, h, q=0):
    """The screens of the stage: rings that travel, bolts that hit. 2 x 2."""
    c, d = ((HOT, "#ffe14a"), (CYAN, UV))[q % 2]; b.fill(R(-1, -1, 3, 3), "#160f38", 0); [b.disc(1.0, 1.0, r, c if i % 2 == 0 else "#160f38", 0) for i, r in enumerate((0.95, 0.82, 0.70, 0.57, 0.45))]
    b.fill([(1.16, 1.80), (0.62, 0.96), (0.94, 1.0), (0.80, 0.24), (1.42, 1.16), (1.06, 1.12), (1.40, 1.80)], d, 0.05); frame(b, w, h, 0.05, "#0d0a1c")


@pic("twins")
def _twins(b, w, h):
    """Through this glass you see the next court: a blue one who says stop, a red one who says no more. 4 x 2."""
    b.fill(R(-1, -1, 2.0, h + 1), "#1c4fd8", 0); b.fill(R(2.0, -1, w + 1, h + 1), "#d8203a", 0); b.dots(lambda x, y: np.clip(1.0 - y / h * 1.2, 0, 0.8), "#0d0a1c", 0.09)
    for i in range(9):
        b.fill(R(0.12 + 0.44 * i, 1.30, 0.44 + 0.44 * i, 2.1), ("#3f7af0", "#5a92ff")[i % 2] if i < 4 else ("#ff5a5a", "#f03f4f")[i % 2], 0.03)
    for x, s in ((1.0, 1), (3.0, -1)):
        P = lambda q: [(x + s * u, v) for u, v in q]; b.fill(smooth(P([(-0.62, -0.2), (-0.50, 0.70), (-0.20, 0.98), (0.20, 0.98), (0.50, 0.70), (0.62, -0.2)]), 6), "#0d0a1c", 0); b.fill(smooth(P([(-0.32, 0.92), (-0.38, 1.40), (-0.16, 1.66), (0.16, 1.66), (0.38, 1.40), (0.32, 0.92)]), 6), PAPER, 0.03); b.fill(oval(x, 1.28, 0.20, 0.24), "#0d0a1c", 0.02); [b.disc(x + e, 1.31, 0.045, "#aef2ff" if s > 0 else "#ffd36a", 0) for e in (-0.08, 0.08)]; [b.disc(x + e * 0.36, 1.10 - 0.13 * j, 0.09, PAPER, 0.02) for e in (-1, 1) for j in range(3)]                # noqa: E731,B023
        b.limb(P([(0.45, 0.62), (0.86, 0.72), (0.80, 1.20)]), [0.20, 0.17, 0.14], "#0d0a1c", 0); b.fill(P([(0.62, 1.18), (1.00, 1.18), (1.00, 1.42), (0.62, 1.42)]), "#c98a4a", 0.03)
    b.fill(R(1.96, -1, 2.04, 3), PAPER, 0); frame(b, w, h, 0.05, "#0d0a1c")


# ---- cutouts
@pic("g_shout")
def _g_shout(b, w, h):
    """Somebody was here with a spray can: the mouth of the house, open wide, singing. 2 x 2."""
    b.fill(smooth([(0.16, 1.20), (0.60, 1.72), (1.0, 1.52), (1.40, 1.72), (1.84, 1.20), (1.70, 0.50), (1.0, 0.16), (0.30, 0.50)], 8), HOT, 0.0); b.fill(smooth([(0.42, 1.14), (1.0, 1.28), (1.58, 1.14), (1.42, 0.62), (1.0, 0.42), (0.58, 0.62)], 8), "#14081c", 0.0); b.disc(1.0, 0.66, 0.30, HOT, 0, ry=0.15); b.fill([(0.62, 1.18), (0.80, 1.20), (0.78, 1.02), (0.64, 1.02)], PAPER, 0); b.fill([(0.84, 1.20), (1.14, 1.20), (1.12, 1.00), (0.86, 1.00)], PAPER, 0); [b.stroke([(x, y), (x + u, y + v)], [0.09, 0.03], ACID, 0.2) for x, y, u, v in ((0.22, 1.66, -0.14, 0.22), (1.0, 1.72, 0.0, 0.24), (1.78, 1.66, 0.14, 0.22))]; [b.stroke([(x, 0.30), (x, y)], [0.07, 0.03], HOT, 0.2) for x, y in ((0.70, 0.02), (1.24, 0.08))]


@pic("g_wave")
def _g_wave(b, w, h):
    """A sound wave that climbs, 2 x 1."""
    p = [(0.05, 0.5), (0.25, 0.5), (0.36, 0.72), (0.50, 0.26), (0.66, 0.84), (0.84, 0.14), (1.04, 0.94), (1.24, 0.08), (1.44, 0.90), (1.60, 0.30), (1.74, 0.62), (1.95, 0.5)]; b.stroke(p, 0.12, ACID, 0.25)


@pic("g_guitar")
def _g_guitar(b, w, h):
    """A guitar with legs, on the run. 1 x 2."""
    b.limb([(0.40, 0.50), (0.24, 0.30), (0.30, 0.06)], [0.10, 0.09, 0.10], ACID, 0); b.limb([(0.62, 0.50), (0.74, 0.30), (0.92, 0.22)], [0.10, 0.09, 0.10], ACID, 0); b.fill(smooth([(0.50, 0.40), (0.82, 0.46), (0.76, 0.74), (0.72, 0.92), (0.80, 1.14), (0.50, 1.10), (0.24, 1.18), (0.28, 0.92), (0.18, 0.66), (0.24, 0.44)], 6), ACID, 0); b.fill([(0.44, 1.05), (0.58, 1.05), (0.60, 1.66), (0.46, 1.66)], ACID, 0); b.fill([(0.38, 1.64), (0.66, 1.64), (0.74, 1.94), (0.34, 1.90)], ACID, 0); [b.disc(x, 0.86, 0.06, "#14081c", 0) for x in (0.40, 0.60)]; b.stroke([(0.36, 0.64), (0.50, 0.56), (0.66, 0.66)], 0.05, "#14081c", 0)


@pic("g_ear")
def _g_ear(b, w, h):
    b.stroke(smooth([(0.30, 0.30), (0.20, 0.62), (0.44, 0.90), (0.76, 0.76), (0.74, 0.50), (0.54, 0.38), (0.52, 0.16), (0.32, 0.10)], 8, False), 0.12, CYAN, 0.2); b.stroke(smooth([(0.36, 0.58), (0.50, 0.72), (0.60, 0.58), (0.44, 0.44)], 8, False), 0.08, CYAN, 0.2)


@pic("c_crack")
def _c_crack(b, w, h, q=0):
    """A crack with light behind it, 2 x 2 or 1 x 1."""
    r = np.random.default_rng(12 + q); c = (w / 2, h / 2)
    for i in range(7):
        a = i * 0.9 + r.uniform(-0.2, 0.2); p = [c]
        for _ in range(4):
            a += r.uniform(-0.5, 0.5); p.append((p[-1][0] + w * 0.12 * math.cos(a), p[-1][1] + h * 0.12 * math.sin(a)))
        b.stroke(p, [0.10, 0.06, 0.015], BLACK, 0.3)
    b.fill([(c[0] + w * 0.10 * s * math.cos(a), c[1] + h * 0.10 * s * math.sin(a)) for s, a in zip((1, 0.6, 1.1, 0.7, 1.0, 0.6, 1.1, 0.7), np.arange(8) * math.pi / 4)], BLACK, 0)


@pic("c_paper")
def _c_paper(b, w, h):
    """A sheet nobody signed."""
    b.fill([(0.16, 0.10), (0.80, 0.16), (0.84, 0.88), (0.22, 0.92)], PAPER, 0.035); [b.stroke([(0.28, y), (0.72 - 0.1 * (i % 2), y + 0.02)], 0.03, "#8f88a8", 0.2) for i, y in enumerate((0.74, 0.62, 0.50, 0.38))]; b.stroke([(0.46, 0.22), (0.56, 0.30), (0.62, 0.20), (0.72, 0.28)], 0.025, HOT, 0.2)


@pic("c_scuff")
def _c_scuff(b, w, h):
    """The ghost of a wheel, 2 x 1."""
    [b.stroke(smooth([(0.08, 0.3 + 0.2 * i), (0.7, 0.42 + 0.2 * i), (1.3, 0.36 + 0.2 * i), (1.92, 0.5 + 0.2 * i)], 8, False), [0.01, 0.05, 0.01], "#3a3458", 0.4) for i in range(2)]


@pic("c_burn")
def _c_burn(b, w, h):
    """Where something loud came through the floor: a black star with a pink edge. 2 x 2."""
    r = np.random.default_rng(8); a = np.linspace(0, 2 * math.pi, 27)[:-1]; o = [(1 + math.cos(t) * q, 1 + math.sin(t) * q) for t, q in zip(a, np.where(np.arange(26) % 2, 0.92, 0.60) * r.uniform(0.85, 1.02, 26))]; b.fill(o, HOT, 0); b.fill([(1 + (x - 1) * 0.84, 1 + (y - 1) * 0.84) for x, y in o], "#14081c", 0)


PROPS = {"poster_records": (0, 0, 2, 2), "poster_theremin": (2, 0, 2, 2), "poster_micdrop": (4, 0, 2, 2), "poster_katana": (6, 0, 2, 2), "poster_gun:0": (0, 2, 2, 2), "poster_gun:1": (2, 2, 2, 2), "hush": (4, 2, 2, 2), "strip": (6, 2, 2, 2), "soil:0": (0, 4, 2, 2), "soil:1": (2, 4, 2, 2), "soil:2": (4, 4, 2, 2),
         "liftdoor": (6, 4, 1, 2), "copier": (7, 4, 1, 1), "grille": (7, 5, 1, 1, "grille3"), "fish": (0, 6, 4, 2), "tourcase:0": (4, 6, 2, 1), "tourcase:1": (4, 7, 2, 1), "scores": (6, 6, 2, 1), "trophy:0": (6, 7, 1, 1), "trophy:1": (7, 7, 1, 1)}
SCREEN = {"twins": (2, 4, 4, 2), "logo": (0, 0, 2, 2), "dial": (2, 0, 2, 2), "moon": (4, 0, 2, 2), "bigshow:0": (6, 0, 2, 2), "bigshow:1": (0, 2, 2, 2), "vu:0": (2, 2, 2, 1), "vu:1": (2, 3, 2, 1), "vu:2": (4, 2, 2, 1), "cassette:0": (4, 3, 2, 1), "cassette:1": (6, 3, 2, 1), **{"mon:%d" % i: (6 + i % 2 if i < 2 else i - 2, 2 if i < 2 else 4, 1, 1) for i in range(4)}}
DECALS = {"g_shout": (0, 0, 2, 2), "g_crown": (2, 0, 2, 2), "c_burn": (4, 0, 2, 2), "g_guitar": (6, 0, 1, 2), "g_bolt": (7, 0, 1, 2), "g_wave": (0, 2, 2, 1), "g_eyes": (2, 2, 2, 1), "g_arrow": (4, 2, 2, 1), "c_scuff": (6, 2, 2, 1), "c_crack:0": (0, 3, 2, 2), "c_crack:1": (2, 3, 2, 2), "g_ear": (4, 3, 1, 1), "g_note": (5, 3, 1, 1), "g_hand": (6, 3, 1, 1), "c_paper": (7, 3, 1, 1), "drips:0": (4, 4, 2, 2), "splat:0": (6, 4, 1, 1), "splat:3": (7, 4, 1, 1), "shards": (0, 5, 2, 2)}


def materials(k, surfaces):
    """surfaces: names from SURFACES or from pitkit_paint.SURFACES. Three picture sheets: props (lit, 2048), screen (shines, 1024), decal (cutouts, 1024)."""
    me = sys.modules[__name__]; base = rev(ink, pp.st); all_ = dict(pp.SURFACES, **SURFACES); extra = rev(cog, reel); out = pp.out
    for n in surfaces:
        f, m, px = all_[n]; tg.GENERATORS["pit_" + n] = lambda size=px, seed=0, f=f, **_: out(f(size).array(0.0)); k.material(n, "pit_" + n, m, px, dict(rev=rev(f, Tile, quad) + base + (extra if n in ("gears", "tapes") else "")), **(dict(unshaded=True) if n == "city" else {}))
    tg.GENERATORS["pit_skin"] = lambda size=1024, seed=0, **_: out(k.frames.skin.paint()); k.material("trim", "pit_skin", 1.0, 1024, dict(rev=base)); k.material("cloth", "pit_skin", 1.0, 1024, dict(rev=base), cull="off", transparency="cutout", alpha_cutoff=0.5)
    src = rev(ink, pics) + rev(pp) + rev(*[f for n, f in inspect.getmembers(me, inspect.isfunction) if f.__module__ == __name__ and n != "materials"]); k.cells_ = {}
    for key, lay, px, kw in (("props", PROPS, 2048, {}), ("screen", SCREEN, 1024, dict(unshaded=True)), ("decal", DECALS, 1024, dict(transparency="cutout", alpha_cutoff=0.5))):
        q = "pit3_" + key; f = pics.cutouts if key == "decal" else pics.sheet; tg.GENERATORS[q] = lambda size=px, seed=0, f=f, lay=lay, **_: out(*f(lay, size)); k.material(key, q, 1.0, px, dict(rev=src, layout={a: list(c) for a, c in lay.items()}), **kw); c = pics.cells(lay, px)
        if key == "decal":
            k.decals = c
        else:
            k.cells_.update(c); k.sheet_of.update({n: key for n in c})
    k.material("glow", None, unshaded=True, cull="off", transparency="cutout", alpha_cutoff=0.5); k.material("beam", None, unshaded=True, cull="off", transparency="blend"); k.material("dark", None, unshaded=True, tint=(0.05, 0.035, 0.07, 1)); k.unlit |= {"city", "screen", "dark"}


if __name__ == "__main__":                                                   # a look at everything: python3 build_floor3_paint.py /tmp/x [names]
    from PIL import Image
    d = sys.argv[1]; only = sys.argv[2:]
    for n, (f, m, px) in SURFACES.items():
        if not only or n in only:
            a = (np.clip(f(px).array(0.0), 0, 1) * 255).astype(np.uint8); Image.fromarray(a).save("%s/s_%s.png" % (d, n))
    for n, lay, px in (("props", PROPS, 2048), ("screen", SCREEN, 1024), ("decal", DECALS, 1024)):
        if not only or n in only:
            q = pics.cutouts(lay, px) if n == "decal" else pics.sheet(lay, px); a = q[0] if n != "decal" else q[0] * q[1][..., None] + 0.55 * (1 - q[1][..., None]); Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).save("%s/p_%s.png" % (d, n))

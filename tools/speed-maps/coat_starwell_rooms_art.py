#!/usr/bin/env python3
"""STARWELL's roofed courts: the pictures. One page, 1024 x 1024: a mural per workshop in full color, and a sweater for a dado, icicles for a trim, curtains,
star charts, quilts and totems in white and gray that take the color of the court. Drawn here with the brushes of coat_ink.py; no letters.

  python3 coat_starwell_rooms_art.py <folder> [names]"""
import math
import os
import sys

import numpy as np
from PIL import Image

from coat_ink import Ink, oval, smooth
from coat_starwell_art import AMBER, BONE, GREEN, INK, LILAC, LIME, ORANGE, PINE, PLUM, SNOW, VIOLET

PINK, HOT = "#ff5fa8", "#d81f6a"; W1, W2, W3, W4 = "#ffffff", "#dcdcdc", "#a8a8a8", "#6f6a80"; PAD = 4


def star(b, x, y, r, color=SNOW, line=0.0, n=4, turn=0.0, pinch=0.32):
    a = np.arange(2 * n) * math.pi / n + math.radians(90 + turn); q = np.where(np.arange(2 * n) % 2, r * pinch, r); b.fill(np.stack([x + q * np.cos(a), y + q * np.sin(a)], 1), color, line, INK)


def sky(b, seed, n, colors=(SNOW, LILAC), lo=0.03, hi=0.12, keep=None):
    r = np.random.default_rng(seed)
    for i in range(n):
        x, y = r.uniform(0.2, b.w - 0.2), r.uniform(0.2, b.h - 0.2)
        if keep is None or keep(x, y):
            star(b, x, y, r.uniform(lo, hi), colors[i % len(colors)])


def sign(b, pts, r=0.05, w=0.025, color=SNOW, pairs=None):
    """A constellation: dots and the lines between them."""
    p = np.asarray(pts, float)
    for i, j in pairs or [(k, k + 1) for k in range(len(p) - 1)]:
        b.stroke([p[i], p[j]], w, color, 0)
    for x, y in p:
        b.disc(x, y, r, color, 0)


# ================================================================================================= murals, 9 x 4.5 m
def worm(b):
    """Green court: so that is who ate the moon."""
    b.rays(6.5, 2.6, 24, 1.5, 12, "#1cb465", 3, 0.44); b.dots(lambda X, Y: np.clip(0.9 - Y / 2.4, 0, 1) * 0.8, PINE, 0.13)
    sky(b, 4, 26, (SNOW, LIME), 0.05, 0.15, lambda x, y: math.hypot(x - 6.6, y - 2.6) > 2.3 and y > 2.6)
    b.disc(6.75, 2.45, 1.75, BONE, 0.11, shade=("#d9a86a", -40, 0.55, 0.13))                                                                                         # the moon
    for (x, y, r) in ((7.6, 3.2, 0.30), (7.35, 1.75, 0.38), (8.05, 2.35, 0.18), (6.75, 1.15, 0.20), (6.9, 3.75, 0.16)):
        b.disc(x, y, r, "#e2b981", 0.05); b.stroke(oval(x, y, r * 0.7, a0=200, a1=330), 0.04, INK, 0)
    for (x, y, r) in ((5.35, 3.55, 0.55), (5.15, 2.85, 0.62), (5.20, 2.10, 0.58), (5.60, 1.45, 0.42), (5.75, 3.95, 0.35)):                                                  # what is gone
        b.disc(x, y, r, GREEN, 0)
    for a0, a1, x, y, r in ((-75, 25, 5.35, 3.55, 0.55), (-50, 45, 5.15, 2.85, 0.62), (-55, 50, 5.20, 2.10, 0.58), (-25, 75, 5.60, 1.45, 0.42)):
        b.stroke(oval(x, y, r, a0=a0, a1=a1), 0.11, INK, 0.2)
    P = smooth([(-0.4, 0.85), (0.75, 0.75), (1.75, 1.35), (2.35, 2.30), (3.15, 2.75), (4.05, 2.70)], 9, False); n = 13; ix = np.linspace(0, len(P) - 1, n).astype(int)              # rings of the worm, tail first
    for k, i in enumerate(ix):
        r = 0.62 + 0.30 * k / n; b.disc(P[i][0], P[i][1], r, (LIME, "#d8ff8a")[k % 2], 0.09, shade=(GREEN, -80, 0.45, 0.10))
        if k % 2 == 0:
            q = P[i]; b.fill([(q[0] - 0.14, q[1] - r * 0.80), (q[0] + 0.16, q[1] - r * 0.80), (q[0] + 0.05, q[1] - r * 1.32)], ORANGE, 0.055)
    b.disc(4.15, 2.72, 1.05, LIME, 0.11, shade=(GREEN, -95, 0.45, 0.11)); m = smooth([(4.25, 3.18), (4.85, 3.30), (5.42, 3.05), (5.30, 2.35), (4.85, 1.98), (4.30, 2.15), (4.55, 2.65)], 9); b.fill(m, PLUM, 0.09); b.clip = b.mask(m); b.fill(smooth([(4.6, 2.05), (5.0, 2.35), (5.5, 2.3), (5.2, 1.8)]), PINK, 0.05); b.clip = None
    b.teeth([(4.30, 3.17), (4.85, 3.28), (5.40, 3.05)], 6, 0.30, SNOW, -1, 0.045, False, 2); b.teeth([(4.33, 2.13), (4.85, 1.99), (5.28, 2.33)], 5, 0.26, SNOW, 1, 0.045, False, 3)
    b.eye(3.82, 3.22, 0.40, ORANGE, (0.8, -0.1), 0.15, SNOW, lidc=GREEN); b.eye(4.55, 3.62, 0.31, ORANGE, (0.7, -0.4), 0.0, SNOW)
    for x0, y0, x1, y1 in ((3.55, 3.62, 3.15, 4.22), (4.45, 3.92, 4.40, 4.38)):
        b.stroke([(x0, y0), (x1, y1)], 0.09, INK, 0); b.disc(x1, y1, 0.13, ORANGE, 0.05)
    for (x, y, r, t) in ((5.75, 3.1, 0.13, 10), (5.95, 2.5, 0.10, 50), (5.62, 1.95, 0.12, 80), (5.30, 0.85, 0.16, 20), (5.95, 0.65, 0.10, 60), (4.75, 0.55, 0.12, 0)):                           # crumbs
        b.fill(oval(x, y, r, r * 0.8, t, n=6), BONE, 0.045)
    b.rough(INK, 0.10, 2)


def owl(b):
    """Orange court: the astronomer. One eye is a telescope."""
    b.rays(3.3, 2.4, 22, 1.4, 12, "#ff8c3a", 5, 0.46); b.dots(lambda X, Y: np.clip(1 - Y / 1.8, 0, 1) * 0.8, "#c43c08", 0.13)
    w = smooth([(5.6, 4.7), (5.9, 3.3), (6.9, 2.5), (8.0, 2.2), (9.4, 2.35), (9.4, 4.8)], 8); b.fill(w, PLUM, 0.10); b.clip = b.mask(w); sky(b, 8, 34, (SNOW, AMBER, LILAC), 0.04, 0.12); sign(b, [(6.6, 3.9), (7.1, 3.35), (7.75, 3.55), (8.3, 3.1), (8.65, 3.75), (7.95, 4.05), (7.1, 3.35)], 0.075, 0.035, LIME); b.clip = None              # a piece of night
    for s in (-1, 1):                                                        # wings
        q = [(3.3 + s * x, y) for x, y in ((0.95, 3.1), (1.75, 2.75), (2.05, 1.9), (1.75, 0.9), (1.45, 1.15), (1.30, 0.62), (1.02, 0.95), (0.8, 0.5))]; b.fill(np.concatenate([smooth(q[:4], 6, False), q[4:]]), "#3c2788", 0.09); [b.stroke([(3.3 + s * 1.25, 2.2 - 0.38 * k), (3.3 + s * 1.62, 1.95 - 0.36 * k)], [0.08, 0.03], INK, 0) for k in range(3)]
    b.fill(smooth([(2.35, 3.3), (2.6, 3.95), (3.3, 4.05), (4.0, 3.95), (4.25, 3.3), (4.35, 2.0), (3.95, 0.7), (3.3, 0.45), (2.65, 0.7), (2.25, 2.0)], 9), VIOLET, 0.10, INK, shade=(PLUM, -90, 0.5, 0.11))
    for s in (-1, 1):
        b.fill([(3.3 + s * 0.55, 3.88), (3.3 + s * 1.15, 4.42), (3.3 + s * 0.98, 3.50)], VIOLET, 0.09)
    for j in range(4):                                                       # belly of shingles
        for i in range(4 - (j % 2)):
            x, y = 3.3 + (i - (3 - j % 2) / 2) * 0.40, 1.85 - 0.33 * j; b.fill(np.concatenate([oval(x, y, 0.21, 0.27, a0=180, a1=360, n=12)]), (BONE, LILAC)[j % 2], 0.05)
    b.disc(2.78, 3.05, 0.62, BONE, 0.09); b.eye(2.78, 3.05, 0.46, AMBER, (0.7, 0.35), 0.0, SNOW); b.disc(3.85, 3.05, 0.60, BONE, 0.09)
    T = lambda q: [(3.95 + 0.94 * u - 0.34 * v, 3.10 + 0.34 * u + 0.94 * v) for u, v in q]                       # noqa: E731
    b.fill(T([(0, -0.30), (0.85, -0.34), (0.85, 0.34), (0, 0.30)]), AMBER, 0.08); b.fill(T([(0.85, -0.42), (1.75, -0.48), (1.75, 0.48), (0.85, 0.42)]), LIME, 0.08); b.fill(T([(1.75, -0.58), (2.05, -0.60), (2.05, 0.60), (1.75, 0.58)]), AMBER, 0.08); b.fill(T(oval(2.08, 0, 0.17, 0.58)), "#d9f6ff", 0.07); b.stroke(T([(2.05, 0.28), (2.12, 0.05)]), 0.07, W1, 0); b.clip = b.mask(T([(0.90, -0.36), (1.70, -0.40), (1.70, -0.05), (0.90, -0.02)])); b.dots(lambda X, Y: 0.6 + 0 * X, GREEN, 0.10); b.clip = None
    b.fill([(3.08, 2.88), (3.52, 2.88), (3.28, 2.28)], ORANGE, 0.075)
    for x in (2.85, 3.75):
        for k in (-1, 0, 1):
            b.fill(oval(x + 0.17 * k, 0.42, 0.10, 0.20), AMBER, 0.05)
    b.limb([(-0.3, 0.22), (2.4, 0.30), (4.8, 0.16), (6.1, 0.36)], [0.34, 0.30, 0.26, 0.10], "#7a4270", 0.08)
    sign(b, [(0.45, 3.9), (0.95, 3.45), (1.55, 3.75), (1.35, 4.2)], 0.075, 0.035, PLUM); star(b, 0.75, 2.35, 0.30, AMBER, 0.06, 5, 10, 0.45); star(b, 7.0, 1.25, 0.42, AMBER, 0.07, 5, -8, 0.45); star(b, 8.2, 0.95, 0.24, SNOW, 0.05, 5, 12, 0.45); star(b, 5.75, 1.35, 0.20, SNOW, 0.05, 5, 0, 0.45); b.rough(INK, 0.10, 4)


def cat(b):
    """Pink court: three eyes, and the comet is a ball of yarn."""
    b.rays(6.6, 2.0, 22, 1.2, 12, "#ff86bf", 6, 0.45); b.dots(lambda X, Y: np.clip(1 - Y / 1.7, 0, 1) * 0.8, HOT, 0.13); sky(b, 12, 20, (SNOW, AMBER), 0.06, 0.16, lambda x, y: y > 2.9 or x > 7.9)
    t = np.linspace(0, 1, 60); y = 1.05 + 0.55 * np.sin(t * 9) * (1 - 0.3 * t); x = 6.2 - 6.6 * t                                                                                       # its tail of wool
    for w, c in ((0.62, INK), (0.44, ORANGE)):
        b.stroke(np.stack([x + 0.2, y - 0.25], 1), w, c, 0.1)
    b.stroke(np.stack([x + 0.2, y - 0.20], 1), 0.09, AMBER, 0.3)
    b.disc(6.85, 1.45, 1.10, ORANGE, 0.11, shade=("#c43c08", -50, 0.5, 0.11))
    for a, k in ((25, 0.35), (25, 0.0), (25, -0.38), (-55, 0.40), (-55, 0.05), (-55, -0.35)):
        a = math.radians(a); d, n = np.array([math.cos(a), math.sin(a)]), np.array([-math.sin(a), math.cos(a)]); L = 0.98 * math.sqrt(max(0.05, 1 - (k * 1.1) ** 2)); b.stroke(smooth([np.array([6.85, 1.45]) + n * k * 1.1 - d * L, np.array([6.85, 1.45]) + n * (k * 1.1 + 0.16), np.array([6.85, 1.45]) + n * k * 1.1 + d * L], 8, False), [0.03, 0.075, 0.03], (AMBER if a > 0 else INK), 0.1)
    b.limb([(1.35, 1.0), (0.55, 1.45), (0.42, 2.5), (0.95, 3.35), (0.62, 4.0)], [0.36, 0.34, 0.32, 0.30, 0.22], PLUM, 0.09)
    b.fill(smooth([(1.1, 0.9), (1.3, 2.0), (2.3, 2.45), (3.6, 2.2), (4.5, 1.5), (4.3, 0.55), (2.6, 0.30), (1.4, 0.42)], 9), PLUM, 0.10, INK, shade=(VIOLET, 90, 0.5, 0.11))
    b.limb([(4.0, 1.35), (4.9, 1.05), (5.55, 1.55), (5.95, 2.12)], [0.62, 0.52, 0.44, 0.52], PLUM, 0.09); [b.stroke([(5.86 + 0.13 * k, 2.12 - 0.05 * k), (5.98 + 0.15 * k, 2.42 - 0.07 * k)], [0.07, 0.02], SNOW, 0) for k in (-1, 0, 1)]
    b.limb([(3.7, 0.95), (4.3, 0.55), (5.0, 0.42)], [0.55, 0.46, 0.44], PLUM, 0.09)
    b.fill([(2.55, 3.35), (2.45, 4.38), (3.25, 3.90)], PLUM, 0.10); b.fill([(4.35, 3.85), (5.10, 4.32), (5.02, 3.25)], PLUM, 0.10); b.fill([(2.70, 3.6), (2.66, 4.05), (3.02, 3.82)], PINK, 0.05); b.fill([(4.55, 3.78), (4.92, 4.02), (4.87, 3.5)], PINK, 0.05)
    b.fill(smooth([(2.45, 2.9), (2.65, 3.6), (3.35, 3.95), (4.25, 3.92), (4.95, 3.5), (5.10, 2.8), (4.6, 2.15), (3.75, 1.95), (2.9, 2.2)], 9), PLUM, 0.10, INK, shade=(VIOLET, 95, 0.45, 0.11))
    b.eye(3.18, 3.02, 0.37, LIME, (0.7, -0.4), 0.0, SNOW, True); b.eye(4.42, 3.00, 0.37, LIME, (0.7, -0.4), 0.0, SNOW, True); b.eye(3.82, 3.52, 0.28, AMBER, (0.6, -0.5), 0.0, SNOW, True)
    b.fill([(3.70, 2.68), (3.98, 2.68), (3.84, 2.50)], PINK, 0.05); m = smooth([(3.35, 2.45), (3.84, 2.42), (4.35, 2.47), (4.10, 2.20), (3.84, 2.13), (3.55, 2.20)], 8); b.fill(m, HOT, 0.06); b.teeth([(3.42, 2.45), (3.84, 2.42), (4.28, 2.46)], 5, [0.20, 0.10, 0.10, 0.10, 0.20], SNOW, -1, 0.03, True, 1)
    for s in (-1, 1):
        for k in range(3):
            b.stroke([(3.84 + s * 0.62, 2.62 - 0.08 * k), (3.84 + s * 1.62, 2.86 - 0.24 * k)], [0.05, 0.02], SNOW, 0)
    sign(b, [(7.2, 3.9), (7.7, 3.45), (8.35, 3.6), (8.55, 4.05)], 0.08, 0.035, SNOW); b.rough(INK, 0.10, 7)


def rat(b):
    """Yellow court: downhill, in boots."""
    b.rays(8.4, 4.1, 26, 0.9, 13, "#ffd05a", 8, 0.46); b.disc(8.4, 4.1, 0.72, ORANGE, 0.08); b.disc(8.4, 4.1, 0.48, AMBER, 0.05)
    b.fill([(-0.2, 1.9), (0.9, 3.0), (1.5, 2.45), (2.3, 3.35), (3.4, 2.1), (4.2, 2.6), (5.4, 1.5), (-0.2, 0.4)], VIOLET, 0.09); [b.fill(q, SNOW, 0.06) for q in ([(0.55, 2.65), (0.9, 3.0), (1.2, 2.72), (0.98, 2.6), (0.85, 2.74), (0.72, 2.55)], [(1.92, 2.95), (2.3, 3.35), (2.68, 2.92), (2.45, 2.75), (2.3, 2.92), (2.12, 2.72)])]
    s = smooth([(-0.4, 2.25), (1.6, 1.85), (3.9, 1.05), (6.4, 0.55), (9.4, 0.42)], 10, False); b.fill(np.concatenate([s, [[9.4, -1], [-0.4, -1]]]), SNOW, 0.10); b.dots(lambda X, Y: np.clip(0.9 - Y / np.interp(X, s[:, 0], s[:, 1]) * 0.9, 0, 1) * 0.8, LILAC, 0.12)
    for k in range(3):                                                       # spray
        b.fill(smooth([(1.0 + 0.55 * k, 1.75 - 0.10 * k), (0.55 + 0.5 * k, 2.25 + 0.05 * k), (0.95 + 0.5 * k, 2.15), (1.05 + 0.5 * k, 2.55 - 0.1 * k), (1.45 + 0.5 * k, 2.02 - 0.1 * k), (1.75 + 0.5 * k, 1.62 - 0.12 * k)], 6), SNOW, 0.07)
    b.limb([(2.55, 1.98), (4.6, 1.20), (6.9, 0.78), (7.6, 1.02)], [0.16, 0.16, 0.16, 0.14], LIME, 0.07); b.limb([(3.05, 2.30), (5.0, 1.55), (7.1, 1.15), (7.75, 1.42)], [0.16, 0.16, 0.16, 0.14], LIME, 0.07)
    b.limb([(3.55, 2.55), (2.6, 2.75), (2.05, 3.55), (1.15, 3.65), (0.45, 4.15)], [0.24, 0.20, 0.17, 0.13, 0.07], PINK, 0.07)
    b.limb([(4.05, 2.55), (4.75, 2.35), (4.85, 1.85)], [0.50, 0.46, 0.40], "#8f7fd8", 0.08); b.fill([(4.52, 1.98), (5.12, 1.98), (5.22, 1.68), (5.62, 1.50), (5.60, 1.28), (4.55, 1.42)], ORANGE, 0.08); b.limb([(3.75, 2.45), (4.25, 1.95), (4.15, 1.75)], [0.50, 0.44, 0.40], "#8f7fd8", 0.08); b.fill([(3.80, 1.92), (4.40, 1.90), (4.48, 1.60), (4.90, 1.42), (4.88, 1.20), (3.88, 1.46)], ORANGE, 0.08)
    b.fill(smooth([(3.3, 2.5), (3.45, 3.2), (4.3, 3.65), (5.15, 3.4), (5.15, 2.75), (4.6, 2.3), (3.8, 2.15)], 9), "#8f7fd8", 0.10, INK, shade=(VIOLET, -100, 0.5, 0.10))
    b.limb([(4.9, 3.05), (5.6, 2.75), (6.05, 2.95)], [0.30, 0.26, 0.26], "#8f7fd8", 0.08); b.stroke([(6.08, 3.12), (5.55, 1.85)], 0.11, INK, 0); b.disc(6.06, 3.02, 0.17, PINK, 0.06)
    for q in ([(4.75, 3.35), (4.0, 3.85), (3.1, 3.75), (2.4, 4.10)], [(4.75, 3.25), (3.9, 3.55), (3.2, 3.35), (2.55, 3.55)]):                                                                      # scarf in the wind
        b.limb(q, [0.26, 0.28, 0.28, 0.24], HOT, 0.075)
    b.fill(smooth([(4.95, 3.3), (5.05, 3.85), (5.65, 4.15), (6.35, 3.95), (7.15, 3.55), (7.28, 3.38), (6.6, 3.15), (5.6, 2.95)], 9), "#8f7fd8", 0.10, INK, shade=(VIOLET, -90, 0.45, 0.10))
    b.disc(5.02, 4.05, 0.36, "#8f7fd8", 0.08); b.disc(5.02, 4.05, 0.21, PINK, 0.05); b.fill(oval(6.02, 3.75, 0.42, 0.24, -14), INK, 0.05); b.fill(oval(6.05, 3.76, 0.33, 0.16, -14), LIME, 0); b.stroke([(5.62, 3.86), (5.1, 3.78)], 0.09, INK, 0); b.stroke([(5.95, 3.82), (6.12, 3.70)], 0.05, W1, 0)
    b.disc(7.24, 3.48, 0.13, PINK, 0.05); b.fill([(6.52, 3.18), (6.78, 3.24), (6.70, 2.92), (6.54, 2.90)], SNOW, 0.045); [b.stroke([(6.95, 3.42), (7.35 + 0.1 * k, 3.95 - 0.38 * k)], [0.04, 0.015], INK, 0) for k in (0, 1, 2)]
    for (x, y) in ((8.0, 2.4), (7.2, 2.0), (8.6, 1.6), (6.6, 4.2), (7.6, 2.95), (0.5, 3.6)):
        star(b, x, y, 0.16, SNOW, 0.05, 6, 0, 0.35)
    b.rough(INK, 0.10, 9)


# ================================================================================================= white and gray
def _go(b, fn):
    for dx in (-b.w, 0.0, b.w):
        fn(dx)


def knit(b):
    """The sweater of the wall: 8 m to a turn, 1 m high. Skulls, trees, bones, stitched."""
    n, m = 126, 16; g = np.zeros((m, n), int); g[0], g[1] = 3, 3; g[m - 1], g[m - 2] = 3, 0
    SK = ["..#####..", ".#######.", "##..#..##", "##..#..##", "####.####", ".#######.", "..#.#.#.."]; TR = ["...#...", "..###..", ".#####.", "..###..", ".#####.", "#######", "...#..."]; BO = ["##.....##", "#########", "##.....##"]
    for i in range(n):
        if i % 6 < 3:
            g[3 + (i % 6 != 1), i] = 2
        g[m - 4, i] = 2 if i % 4 < 2 else 0
    for k in range(6):
        x = k * 21 + 2
        for pic, dx, y, c in ((SK, 0, 5, 3), (TR, 12, 5, 2)):
            for j, row in enumerate(pic):
                for i, ch in enumerate(row):
                    if ch == "#":
                        g[m - 1 - (y + j) + 0 if False else 11 - j, (x + dx + i) % n] = c
    sx, sy = b.w / n, b.h / m; col = {0: W1, 1: W2, 2: W3, 3: INK}
    b.fill([(-1, -1), (99, -1), (99, 9), (-1, 9)], W1, 0)
    for j in range(m):
        for i in range(n):
            x, y = i * sx, j * sy
            if g[j, i]:
                b.fill([(x, y + sy * 0.35), (x + sx / 2, y - sy * 0.10), (x + sx, y + sy * 0.35), (x + sx, y + sy * 1.25), (x + sx / 2, y + sy * 0.80), (x, y + sy * 1.25)], col[g[j, i]], 0)
    del BO


def ice(b):
    """Icicles under the eaves, 8 m to a turn."""
    b.fill([(-1, -1), (99, -1), (99, 9), (-1, 9)], W1, 0); r = np.random.default_rng(4); n = 34; e = np.cumsum(r.uniform(0.6, 1.5, n)); e = np.concatenate([[0], e / e[-1]]) * b.w; L = r.uniform(0.10, 0.40, n); L[::4] = 0.42

    def one(dx):
        for i in range(n):
            a, c = e[i] + dx, e[i + 1] + dx; m = (a + c) / 2; b.fill([(a, 0.55), (a, 0.44), (m, 0.46 - L[i]), (c, 0.44), (c, 0.55)], INK, 0)
            if c - a > 0.2:
                b.fill([(a + 0.055, 0.55), (a + 0.055, 0.44), (m, 0.52 - L[i]), (c - 0.055, 0.44), (c - 0.055, 0.55)], W2, 0)
    _go(b, one); b.stroke([(-1, 0.49), (99, 0.49)], 0.05, INK, 0)


def curtain(b):
    """Half a roof bay, the aurora as stage cloth: from the eaves (below) to the ridge, 7 x 5.5 m. Goes on to both sides."""
    b.fill([(-1, -1), (9, -1), (9, 9), (-1, 9)], W4, 0); r = np.random.default_rng(3); n = 10; e = np.cumsum(r.uniform(0.7, 1.3, n)); e = np.concatenate([[0], e / e[-1]]) * b.w; hem = [r.uniform(1.0, 1.9) for _ in range(n)]

    def stars_(dx):
        q = np.random.default_rng(9)
        for i in range(22):
            star(b, q.uniform(0, b.w) + dx, q.uniform(0.15, 1.6), q.uniform(0.05, 0.13), W1)
    _go(b, stars_)

    def one(dx):
        for i in range(n):
            a, c = e[i] + dx, e[i + 1] + dx; h = hem[i]; m = (a + c) / 2; t = (W1, W2, W1, W3)[i % 4]; b.fill([(a, 9), (a, h), (m, h - 0.32), (c, h), (c, 9)], t, 0.085, INK); b.fill([(a, h + 0.42), (a, h), (m, h - 0.32), (c, h), (c, h + 0.42), (m, h + 0.10)], W1 if t != W1 else W3, 0.05, INK); b.stroke([(m, h + 0.5), (m + 0.05, h + 2.6)], [0.09, 0.02], INK, 0.2)
    _go(b, one); b.fill([(-1, 5.22), (9, 5.22), (9, 9), (-1, 9)], INK, 0)
    _go(b, lambda dx: [b.disc(dx + (i + 0.5) * b.w / 14, 5.34, 0.085, W1, 0) for i in range(14)] and None)


def chart(b):
    """A star chart for ceilings, 4 m, goes on to all sides."""
    b.fill([(-1, -1), (9, -1), (9, 9), (-1, 9)], W4, 0); s = b.w
    for dx in (-s, 0, s):
        for dy in (-s, 0, s):
            for r in (0.62, 1.15, 1.62):
                b.stroke(oval(2 + dx, 2 + dy, r, n=60), 0.03, W3, 0)
            star(b, 2 + dx, 2 + dy, 0.55, W1, 0.05, 8, 0, 0.45); b.disc(2 + dx, 2 + dy, 0.17, INK, 0)
            for q in ([(0.3, 0.5), (0.8, 0.9), (0.55, 1.5), (1.1, 1.35)], [(3.3, 0.35), (2.9, 0.75), (3.5, 1.1), (3.75, 1.7)], [(0.35, 3.0), (0.9, 3.45), (0.6, 3.75)], [(2.7, 3.35), (3.25, 3.1), (3.7, 3.55), (3.2, 3.8), (2.7, 3.35)]):
                sign(b, np.array(q) + [dx, dy], 0.075, 0.032, W1)
            q = np.random.default_rng(6)
            for i in range(26):
                star(b, q.uniform(0, s) + dx, q.uniform(0, s) + dy, q.uniform(0.04, 0.10), (W1, W2)[i % 2])


def quilt(b):
    """Padded wall, 3.2 m, goes on to all sides: snowflakes with an eye in the middle, and mittens' stitches."""
    b.fill([(-1, -1), (9, -1), (9, 9), (-1, 9)], W1, 0); s = b.w / 2
    for i in range(-1, 3):
        for j in range(-1, 3):
            x, y = (i + 0.5) * s, (j + 0.5) * s
            if (i + j) % 2:
                b.fill([(x - s / 2, y - s / 2), (x + s / 2, y - s / 2), (x + s / 2, y + s / 2), (x - s / 2, y + s / 2)], W2, 0)
                for a in range(6):
                    a = math.radians(60 * a + 30); d = np.array([math.cos(a), math.sin(a)]); q = np.array([-d[1], d[0]]); c = np.array([x, y]); b.stroke([c + d * 0.2, c + d * 0.60], 0.095, INK, 0); [b.stroke([c + d * 0.40, c + d * 0.56 + q * 0.15 * e], 0.06, INK, 0) for e in (-1, 1)]
                b.eye(x, y, 0.21, W3, (0.3, -0.3), 0.0, W1)
            else:
                for e in (0.60, 0.40, 0.20):
                    b.fill([(x - e, y), (x, y - e), (x + e, y), (x, y + e)], (W3 if e != 0.40 else W1), 0.045, INK)
    for k in range(-1, 3):
        b.stroke([(k * s, -1), (k * s, 9)], 0.05, INK, 0); b.stroke([(-1, k * s), (9, k * s)], 0.05, INK, 0)


def totem(b, seed):
    """A pillar of faces, 2.4 x 5.8 m."""
    b.fill([(-1, -1), (9, -1), (9, 9), (-1, 9)], W2, 0); cols = (W1, W3, W1) if seed else (W3, W1, W3); m = 1.2
    for k, (y, h) in enumerate(((0.35, 1.75), (2.10, 1.75), (3.85, 1.70))):
        c, kind = cols[k], (k + seed * 2) % 4; b.fill([(0.22, y + 0.05), (2.18, y + 0.05), (2.25, y + h * 0.5), (2.18, y + h - 0.05), (0.22, y + h - 0.05), (0.15, y + h * 0.5)], c, 0.09, INK); e = y + h * 0.66; o = W1 if c != W1 else W3
        if kind == 0:                                                        # wide awake
            [b.eye(m + s * 0.45, e, 0.33, W3, (-s * 0.5, -0.3), 0.0, W1) for s in (-1, 1)]; b.fill([(0.45, y + 0.52), (1.95, y + 0.52), (1.75, y + 0.18), (0.65, y + 0.18)], INK, 0); b.teeth([(0.50, y + 0.52), (1.90, y + 0.52)], 6, 0.17, W1, -1, 0.03, False, 1)
        elif kind == 1:                                                      # beak
            [b.eye(m + s * 0.58, e, 0.26, W3, (0, -0.5), 0.35, W1, lidc=INK) for s in (-1, 1)]; b.fill([(m - 0.40, e + 0.05), (m + 0.40, e + 0.05), (m + 0.12, y + 0.28), (m, y + 0.14), (m - 0.12, y + 0.28)], o, 0.075, INK); b.stroke([(m - 0.26, e - 0.35), (m, e - 0.48), (m + 0.26, e - 0.35)], 0.05, INK, 0)
        elif kind == 2:                                                      # one eye, tongue out
            b.eye(m, e, 0.42, W3, (0.4, -0.3), 0.0, W1); b.stroke([(0.5, y + 0.46), (m, y + 0.36), (1.9, y + 0.46)], 0.09, INK, 0); b.fill([(m + 0.10, y + 0.40), (m + 0.52, y + 0.43), (m + 0.46, y + 0.12), (m + 0.16, y + 0.12)], o, 0.06, INK)
        else:                                                                # sleeps, tusks
            [b.stroke(oval(m + s * 0.45, e + 0.08, 0.26, 0.16, a0=190, a1=350), 0.10, INK, 0) for s in (-1, 1)]; b.fill(oval(m, y + 0.62, 0.26, 0.17), INK, 0); [b.fill([(m + s * 0.30, y + 0.44), (m + s * 0.55, y + 0.44), (m + s * 0.45, y + 0.10)], W1, 0.055, INK) for s in (-1, 1)]
    b.fill([(-1, -1), (9, -1), (9, 0.30), (-1, 0.30)], INK, 0); b.fill([(-1, 5.62), (9, 5.62), (9, 9), (-1, 9)], INK, 0)


def edge(b):
    """The upright edge of an opening: cut ice, 0.4 x 2.9 m."""
    b.fill([(-1, -1), (2, -1), (2, 9), (-1, 9)], W1, 0); n = 7; s = b.h / n
    for i in range(-1, n + 1):
        b.fill([(0.28, i * s), (0.02, (i + 0.42) * s), (0.28, (i + 0.84) * s)], INK, 0)
    b.fill([(0.27, -1), (2, -1), (2, 9), (0.27, 9)], INK, 0)


ART = dict(worm=(9.0, 4.5, worm, GREEN), owl=(9.0, 4.5, owl, ORANGE), cat=(9.0, 4.5, cat, PINK), rat=(9.0, 4.5, rat, AMBER), chart=(4.0, 4.0, chart, W4), curtain=(7.0, 5.5, curtain, W4), totem0=(2.4, 5.8, lambda b: totem(b, 0), W2), totem1=(2.4, 5.8, lambda b: totem(b, 1), W2),
           quilt=(3.2, 3.2, quilt, W1), knit=(8.0, 1.0, knit, W1), ice=(8.0, 0.5, ice, W1), edge=(0.4, 2.9, edge, W1))
WRAP = {"chart": "xy", "curtain": "x", "quilt": "xy", "knit": "x", "ice": "x", "edge": "y"}
AT = dict(worm=(4, 4, 504, 252), owl=(516, 4, 504, 252), cat=(4, 264, 504, 252), rat=(516, 264, 504, 252), chart=(4, 524, 248, 248), curtain=(260, 524, 316, 248), totem0=(584, 524, 104, 248), totem1=(696, 524, 104, 248), quilt=(808, 524, 212, 212),
          knit=(4, 780, 1016, 128), ice=(4, 916, 1016, 64), edge=(808, 744, 212, 28))


def one(n):
    w, h, fn, back = ART[n]; x, y, W, H = AT[n]; up = n == "edge"; b = Ink(w, h, back, ss=2 if W > 300 else 3, seed=list(ART).index(n), size=(H, W) if up else (W, H)); b.line = 0.07; fn(b); a = np.float32(b.array(0.0 if n in WRAP else 0.03, len(n))); return n, np.rot90(a, -1).copy() if up else a


def page(size=1024, workers=5, **_):
    import multiprocessing as mp
    out = np.ones((1024, 1024, 3)) * np.array([0.07, 0.04, 0.19]); p = PAD
    with mp.get_context("fork").Pool(workers) as pool:
        for n, a in pool.imap_unordered(one, list(ART)):
            x, y, W, H = AT[n]; w = WRAP.get(n, ""); w = "x" if n == "edge" else w; a = np.pad(a, ((p, p), (0, 0), (0, 0)), "wrap" if "y" in w else "edge"); a = np.pad(a, ((0, 0), (p, p), (0, 0)), "wrap" if "x" in w else "edge"); out[y - p:y + H + p, x - p:x + W + p] = a
    return out


def uv(n, u, v):
    """u, v in 0..1, v up. The edge lies on its side on the page: its length runs along v here."""
    x, y, W, H = AT[n]; u, v = np.asarray(u, float), np.asarray(v, float); u, v = (v, 1 - u) if n == "edge" else (u, v); return np.stack([(x + u * W) / 1024, 1 - (y + (1 - v) * H) / 1024], -1)


if __name__ == "__main__":
    f = sys.argv[1]; os.makedirs(f, exist_ok=True)
    for n in sys.argv[2:]:
        a = one(n)[1]; Image.fromarray(np.uint8(np.clip(a, 0, 1) * 255)).resize((a.shape[1] * 2, a.shape[0] * 2), Image.LANCZOS).save(os.path.join(f, n + ".png"))
    if not sys.argv[2:]:
        Image.fromarray(np.uint8(np.clip(page(), 0, 1) * 255)).save(os.path.join(f, "star-rooms.png"))

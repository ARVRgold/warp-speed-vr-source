#!/usr/bin/env python3
"""RELAY's rooms: the pictures. One page, 1024 x 1024, that joins the four old murals on their page. A mural per room (in full color), and dados, trims,
door frames, floors, ceilings and wall papers in white and gray that take the hue of the room. All drawn here with the brushes of coat_ink.py; no letters.

  python3 coat_relay4_art.py <folder> [names]   writes the page (or single pictures) to look at"""
import math
import os
import sys

import numpy as np
from PIL import Image

from coat_ink import Ink, oval, smooth, tube
from coat_relay3_art import BONE, GOLD, INK, LILAC, PLUM, RED, VIOLET

DEEP, SEA, FOAM, ROSE, EMBER, TEAL, BLUE, NIGHT = "#1a1244", "#1f8f86", "#bff2dc", "#ff5fa0", "#f0761f", "#0f4f58", "#2f62d8", "#150c2c"
PAGE, X0 = (2048, 1024), 1024; PAD = 4; W1, W2, W3 = "#ffffff", "#d2d2d2", "#9c9c9c"


# ================================================================================================= small helpers
def bolt(b, x, y, L, ang, w, color=GOLD, line=0.05):
    """A lightning bolt from (x, y), L long, w wide."""
    t = np.array([(-0.10, 0.36), (0.22, 0.36), (0.08, 0.10), (0.26, 0.08), (-0.16, -0.38), (-0.04, -0.04), (-0.24, -0.02)]); o, e = np.array([0.06, 0.36]), np.array([-0.16, -0.38]); k = np.linalg.norm(e - o); d = (e - o) / k; q = np.array([-d[1], d[0]]); a, c = (t - o) @ d / k * L, (t - o) @ q / 0.40 * w; r = math.radians(ang); d, q = np.array([math.cos(r), math.sin(r)]), np.array([-math.sin(r), math.cos(r)]); p = a[:, None] * d + c[:, None] * q + [x, y]; b.fill(p, color, line, INK, wob=0.2); return p


def cuts(b, x0, x1, y0, y1, n, color, w=0.05, ang=0.0, seed=0, ln=(0.4, 1.2)):
    """Gouges of the knife: short strokes that swell and run out."""
    r = np.random.default_rng(seed); c, s = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    for _ in range(n):
        x, y, L = r.uniform(x0, x1), r.uniform(y0, y1), r.uniform(*ln); b.stroke([(x - c * L / 2, y - s * L / 2), (x + r.uniform(-0.03, 0.03), y + 0.02), (x + c * L / 2, y + s * L / 2)], w * r.uniform(0.6, 1.3), color, 0.3, taper=True)


def arcs(b, x, y, rs, a0, a1, color, w=0.06):
    for r in rs:
        b.stroke(oval(x, y, r, a0=a0, a1=a1, n=40), w, color, 0.3, taper=True)


def waves(b, y, amp, step, color, crest=BONE, seed=0, shade=None, foam=0.13):
    """One row of cut waves over the whole width: a solid body with grabbing crests."""
    r = np.random.default_rng(seed); x = -step; p = []
    while x < b.w + step:
        s = step * r.uniform(0.8, 1.2); h = amp * r.uniform(0.75, 1.15); p += [(x, y), (x + 0.45 * s, y + 0.35 * h), (x + 0.80 * s, y + h), (x + 0.92 * s, y + 0.55 * h), (x + 0.96 * s, y + 0.10 * h)]; x += s
    p = np.array(p); b.fill(np.concatenate([p, [[b.w + step, -1], [-step, -1]]]), color, 0.06, INK)
    if shade:
        for d in (0.20, 0.36):
            b.stroke(p - [0, d], 0.05, shade, 0.6)
    q = p.reshape(-1, 5, 2)
    for a in q:
        b.fill(np.concatenate([a[1:4], [a[3] - [0.05, foam * 1.9], a[2] - [0.10, foam * 1.7], a[1] - [0.0, foam * 0.6]]]), crest, 0.035, INK)


def bulb_(b, x, y, r, up=1):
    b.rays(x, y, 14, r * 1.25, r * 2.5, GOLD, 3, 0.42); b.fill([(x - r * 0.45, y + up * r * 0.8), (x + r * 0.45, y + up * r * 0.8), (x + r * 0.40, y + up * r * 1.7), (x - r * 0.40, y + up * r * 1.7)], W3, r * 0.14, INK); b.disc(x, y, r, "#fff2b0", r * 0.16); b.stroke([(x - r * 0.4, y - 0.05 * r), (x - r * 0.15, y + r * 0.3), (x + r * 0.1, y - 0.1 * r), (x + r * 0.35, y + r * 0.3)], r * 0.14, RED, 0)


def phones(b, x0, x1, y, r, over, color=GOLD, line=0.06):
    """Headphones: two cups and a band over whatever is between them."""
    b.stroke(smooth([(x0, y), ((x0 * 3 + x1) / 4, y + over * 0.8), ((x0 + x1) / 2, y + over), ((x0 + x1 * 3) / 4, y + over * 0.8), (x1, y)], 10, False), r * 0.55, INK, 0); b.stroke(smooth([(x0, y), ((x0 * 3 + x1) / 4, y + over * 0.8), ((x0 + x1) / 2, y + over), ((x0 + x1 * 3) / 4, y + over * 0.8), (x1, y)], 10, False), r * 0.26, color, 0)
    for x in (x0, x1):
        b.disc(x, y, r, color, line, ry=r * 1.25); b.disc(x, y, r * 0.5, INK, 0, ry=r * 0.7)


# ================================================================================================= the murals
def dial(b, x, y, r, iris, look, lid=0.0, lidc=VIOLET, rim=GOLD, slit=False, ticks=22, a0=-40, a1=220):
    b.disc(x, y, r * 1.38, INK, 0); b.disc(x, y, r * 1.30, rim, 0); b.dots(lambda X, Y: ((np.hypot(X - x, Y - y) < r * 1.30) & (Y - y < -0.2 * r)) * 0.45, "#a8541a" if rim == GOLD else INK, 0.09)
    for i in range(ticks + 1):
        a = math.radians(a0 + (a1 - a0) * i / ticks); L = 0.24 if i % 4 == 0 else 0.13; b.stroke([(x + r * 1.02 * math.cos(a), y + r * 1.02 * math.sin(a)), (x + r * (1.04 + L) * math.cos(a), y + r * (1.04 + L) * math.sin(a))], r * (0.075 if i % 4 == 0 else 0.045), INK, 0)
    b.eye(x, y, r, iris, look, lid, BONE, slit, lidc=lidc)
    for a, s in ((205, 0.8), (240, 1.0), (300, 0.9)):                        # blood in the white
        a = math.radians(a); b.stroke([(x + 0.95 * r * math.cos(a), y + 0.95 * r * math.sin(a)), (x + 0.76 * r * math.cos(a + 0.12), y + 0.76 * r * math.sin(a + 0.12)), (x + 0.66 * r * math.cos(a - 0.05), y + 0.66 * r * math.sin(a - 0.05))], [r * 0.05 * s, r * 0.015], RED, 0)


def gauges(b):
    """The wall that watches: 10 m round half the core, goes on at both ends. Dials are eyes, meters are mouths."""
    W, H = b.w, b.h; back = [(0.0, 2.9, "#5a2aa0"), (2.9, 5.5, "#35207a"), (5.5, 8.1, "#5a2aa0"), (8.1, W, "#35207a")]
    for x0, x1, c in back:                                                   # sheets of painted steel
        b.fill([(x0, 0), (x1, 0), (x1, H), (x0, H)], c, 0)
        b.dots(lambda X, Y: ((X > x0) & (X < x1)) * np.clip(1.0 - (Y - 0.6) / 3.2, 0, 1) * 0.55, "#1c0f48", 0.13)
    for x0, x1, c in back:
        b.stroke([(x0, 0), (x0, H)], 0.09, INK)
        for y in np.arange(0.35, H, 0.62):
            for x in (x0 + 0.17, x1 - 0.17):
                b.disc(x, y, 0.055, LILAC, 0.028)
    P = [(1.55, 3.45, 1.02, RED, (0.7, -0.3), 0.18, VIOLET, GOLD), (4.25, 3.75, 0.80, "#26b7a6", (-0.8, -0.2), 0.0, RED, BONE), (6.75, 3.25, 1.10, GOLD, (0.2, -0.75), 0.24, RED, GOLD), (9.05, 3.95, 0.70, ROSE, (-0.6, -0.5), 0.10, VIOLET, BONE),
         (3.10, 2.05, 0.46, GOLD, (0.4, 0.6), 0.30, RED, GOLD), (5.15, 2.20, 0.40, RED, (0.8, 0.1), 0.0, RED, BONE), (8.55, 2.15, 0.50, "#26b7a6", (-0.8, 0.3), 0.0, RED, GOLD), (2.95, 4.80, 0.30, "#26b7a6", (-0.5, -0.8), 0.0, RED, GOLD), (5.42, 4.78, 0.34, ROSE, (0.6, -0.6), 0.35, VIOLET, GOLD), (8.10, 4.85, 0.28, GOLD, (0.0, -0.9), 0.0, RED, BONE), (0.10, 4.78, 0.33, GOLD, (0.8, -0.5), 0.0, RED, BONE), (0.18, 2.10, 0.36, "#26b7a6", (0.7, 0.5), 0.2, RED, GOLD), (W + 0.10, 4.78, 0.33, GOLD, (0.8, -0.5), 0.0, RED, BONE), (W + 0.18, 2.10, 0.36, "#26b7a6", (0.7, 0.5), 0.2, RED, GOLD)]
    r = np.random.default_rng(5)                                             # veins: cables from every dial down to the trunk
    for i, (x, y, q, *_) in enumerate(P):
        for dx in (0, W) if x < 0.5 else (0, -W) if x > W - 1.2 else (0,):
            g = [(x + dx, y), (x + dx + r.uniform(-0.5, 0.5), y - q * 1.7), (x + dx + r.uniform(-0.4, 0.4), 1.35), (x + dx + r.uniform(-0.2, 0.2), 0.9)]; b.stroke(smooth(g, 10, False), 0.17, INK, 0.15); b.stroke(smooth(g, 10, False), 0.09, (RED, GOLD, LILAC)[i % 3], 0.15)
    for (x0, x1, y, h, n, c) in ((0.55, 2.55, 0.98, 0.72, 9, RED), (3.35, 5.05, 0.92, 0.60, 8, EMBER), (5.75, 7.85, 0.94, 0.78, 9, RED), (8.35, 9.85, 0.98, 0.58, 7, EMBER)):       # meters with teeth
        b.fill(oval((x0 + x1) / 2, y + h / 2, (x1 - x0) / 2, h / 2 + 0.05, n=40), NIGHT, 0.09); b.clip = b.mask(oval((x0 + x1) / 2, y + h / 2, (x1 - x0) / 2 - 0.02, h / 2 + 0.03, n=40)); b.fill(oval((x0 + x1) / 2 + 0.1, y + 0.02, (x1 - x0) * 0.27, h * 0.36), c, 0.04)
        b.teeth([(x0, y + h * 0.62), ((x0 + x1) / 2, y + h * 1.06), (x1, y + h * 0.62)], n, h * 0.40, BONE, -1, 0.035, False, 2); b.teeth([(x0, y + h * 0.42), ((x0 + x1) / 2, y - h * 0.06), (x1, y + h * 0.42)], n - 1, h * 0.34, BONE, 1, 0.035, False, 3); b.stroke([(x0 + 0.62 * (x1 - x0), y - 0.05), (x0 + 0.78 * (x1 - x0), y + h * 0.92)], [0.10, 0.03], GOLD, 0); b.clip = None
        b.stroke(oval((x0 + x1) / 2, y + h / 2, (x1 - x0) / 2, h / 2 + 0.05, n=41), 0.08, INK)
    for (x, y, q, iris, look, lid, lidc, rim) in P:
        dial(b, x, y, q, iris, look, lid, lidc, rim, slit=iris == "#26b7a6")
    b.fill([(-1, -1), (W + 1, -1), (W + 1, 0.50), (-1, 0.50)], NIGHT, 0); b.stroke([(-1, 0.52), (W + 1, 0.52)], 0.09, GOLD, 0.0); b.stroke([(-1, 0.42), (W + 1, 0.42)], 0.05, INK, 0)
    for i in range(20):
        x = (i + 0.5) * W / 20; b.disc(x, 0.24, 0.085, (RED, GOLD, "#26b7a6")[i % 3], 0.03)
    b.stroke([(-1, H - 0.08), (W + 1, H - 0.08)], 0.16, INK, 0)


def giant(b):
    """The dynamo in person: coils for cheeks, a crown of lightning, the storm in its mouth. 9.6 x 8 m."""
    W, H = b.w, b.h; b.rays(4.8, 4.0, 22, 2.0, 9, GOLD, 2, 0.46); b.lines = True; b.dots(lambda X, Y: np.clip(np.hypot(X - 4.8, Y - 4.0) / 5.2 - 0.55, 0, 1) * 1.3, "#a8321a", 0.15, 20); b.lines = False
    for i, (a, L) in enumerate(((160, 2.9), (138, 3.2), (115, 3.0), (90, 2.6), (65, 3.0), (42, 3.2), (20, 2.9))):
        bolt(b, 4.8 + 1.7 * math.cos(math.radians(a)), 4.2 + 1.9 * math.sin(math.radians(a)), L, a, 1.5, (BONE, "#ffe56a")[i % 2], 0.11)
    for s in (-1, 1):                                                        # insulators for ears
        for k in range(4):
            b.disc(4.8 + s * (2.75 + 0.42 * k), 3.7, 0.24, (BONE, RED)[k % 2], 0.08, ry=0.82 - 0.12 * k)
    f = smooth([(2.35, 4.6), (2.9, 6.1), (4.8, 6.7), (6.7, 6.1), (7.25, 4.6), (7.0, 2.6), (6.1, 1.2), (4.8, 0.75), (3.5, 1.2), (2.6, 2.6)], 12); b.fill(f, "#5a35c4", 0.15, INK, shade=("#25115e", -70, 0.55, 0.14))
    for s in (-1, 1):
        x = 4.8 + s * 1.62; b.disc(x, 2.95, 0.82, RED, 0.10)
        for q in (0.60, 0.38, 0.17):
            b.disc(x, 2.95, q, (GOLD, RED)[int(q * 10) % 2] if q > 0.2 else INK, 0.06)
        b.eye(4.8 + s * 1.12, 4.55, 0.78, GOLD, (-s * 0.55, -0.35), 0.0, BONE)
        b.fill([(4.8 + s * 0.12, 4.75), (4.8 + s * 0.42, 5.20), (4.8 + s * 2.20, 6.02), (4.8 + s * 2.32, 5.62), (4.8 + s * 1.35, 5.18), (4.8 + s * 0.85, 4.98)], INK, 0.05)
    b.fill([(4.8, 4.2), (5.18, 3.35), (4.8, 3.10), (4.42, 3.35)], LILAC, 0.09); m = smooth([(3.45, 2.35), (4.1, 2.75), (4.8, 2.62), (5.5, 2.75), (6.15, 2.35), (5.75, 1.55), (4.8, 1.18), (3.85, 1.55)], 10); b.fill(m, NIGHT, 0.12, INK); b.clip = b.mask(m); bolt(b, 3.95, 1.55, 1.7, 12, 0.7, GOLD, 0.06)
    b.teeth([(3.45, 2.38), (4.1, 2.78), (4.8, 2.65), (5.5, 2.78), (6.15, 2.38)], 9, [0.35, 0.55, 0.45, 0.55, 0.35], BONE, -1, 0.05); b.teeth([(3.75, 1.60), (4.8, 1.16), (5.85, 1.60)], 8, 0.36, BONE, 1, 0.05); b.clip = None; b.stroke(np.concatenate([m, m[:1]]), 0.12, INK)
    for (x, y) in ((0.45, 0.5), (9.15, 0.5), (0.45, 7.5), (9.15, 7.5)):
        b.disc(x, y, 0.20, BONE, 0.08); b.stroke([(x - 0.12, y - 0.12), (x + 0.12, y + 0.12)], 0.06, INK, 0)
    b.rough(INK, 0.16, 5)


def gull(b):
    """East bunker, red: a gull that shouts the weather. 7.6 x 2.6 m."""
    b.rays(3.9, 1.2, 26, 1.2, 9, "#b3231c", 4, 0.44); cuts(b, 0.3, 7.3, 0.1, 0.5, 9, INK, 0.05, 0, 2)
    for s in (-1, 1):                                                        # wings, torn feathers below
        T = lambda q: [(3.75 + s * x, y) for x, y in q]                      # noqa: E731
        up = [(0.30, 1.35), (0.95, 2.05), (1.85, 2.42), (2.75, 2.22), (3.62, 1.52)]; low = [(3.10, 1.62), (3.20, 1.18), (2.72, 1.48), (2.62, 0.92), (2.20, 1.36), (2.02, 0.78), (1.66, 1.24), (1.36, 0.70), (1.10, 1.10), (0.72, 0.62), (0.35, 0.95)]; b.fill(T(np.concatenate([smooth(up, 8, False), low])), BONE, 0.075, INK, shade=("#b9a8ee", -90, 0.45, 0.075))
        b.fill(T([(2.62, 2.27), (2.75, 2.22), (3.62, 1.52), (3.10, 1.62), (3.20, 1.18), (2.72, 1.48), (2.70, 1.75)]), INK, 0.03)
        for (x, y, L) in ((2.10, 1.50, 0.52), (1.60, 1.40, 0.50), (1.10, 1.30, 0.42), (2.45, 1.72, 0.42)):
            b.stroke(T([(x, y), (x + 0.10, y + L)]), [0.06, 0.02], INK, 0.2)
    b.fill(smooth([(3.05, 1.3), (3.4, 1.85), (4.1, 1.9), (4.45, 1.3), (4.25, 0.65), (3.75, 0.2), (3.25, 0.65)]), BONE, 0.08, INK, shade=("#b9a8ee", -110, 0.5, 0.075))
    b.fill(smooth([(3.55, 1.55), (3.60, 2.15), (4.05, 2.45), (4.62, 2.28), (4.78, 1.85), (4.45, 1.42), (3.95, 1.25)]), BONE, 0.08, INK); jaw = [(4.55, 1.68), (5.05, 1.35), (5.62, 0.72), (5.05, 0.78), (4.50, 1.18), (4.32, 1.42)]; b.fill([(4.45, 1.95), (5.45, 2.05), (5.05, 1.62), (5.10, 1.15), (4.4, 1.30)], NIGHT, 0.05)
    bolt(b, 4.62, 1.64, 1.65, -4, 0.62, GOLD, 0.05); b.fill(jaw, EMBER, 0.07); b.fill([(4.52, 1.85), (4.58, 2.22), (5.25, 2.42), (6.02, 2.30), (6.22, 1.90), (6.02, 2.02), (5.30, 2.02)], EMBER, 0.07); b.eye(4.22, 2.05, 0.21, RED, (0.8, 0.1)); b.stroke([(3.98, 2.28), (4.45, 2.20)], 0.08, INK, 0)
    arcs(b, 4.9, 1.55, (1.75, 2.05, 2.38), -30, 12, GOLD, 0.085); b.fill([(3.45, 0.42), (3.62, 0.42), (3.55, 0.05), (3.72, -0.05), (3.30, -0.05)], EMBER, 0.05); b.fill([(3.95, 0.42), (4.12, 0.42), (4.05, 0.05), (4.25, -0.05), (3.80, -0.05)], EMBER, 0.05); b.rough(INK, 0.07, 3)


def angler(b):
    """West bunker, green: the fish that brought its own lamp. 7.6 x 2.6 m."""
    b.lines = True; b.dots(lambda X, Y: np.clip(np.hypot((X - 1.55) / 1.3, Y - 1.55) / 2.4 - 0.25, 0, 1), TEAL, 0.10, 4); b.lines = False; b.rays(1.55, 1.52, 18, 0.45, 1.75, "#7fe0b8", 3, 0.4)
    b.fill([(6.35, 1.35), (7.35, 2.35), (7.10, 1.45), (7.45, 0.55), (6.35, 1.05)], RED, 0.08); [b.stroke([(6.5, 1.25), (7.1, y)], 0.04, INK, 0) for y in (1.9, 1.5, 1.1, 0.8)]
    b.fill([(4.2, 2.1), (4.7, 2.62), (5.0, 2.25), (5.35, 2.52), (5.55, 2.10), (5.95, 2.25), (6.0, 1.8)], RED, 0.07); B = smooth([(2.55, 1.75), (3.3, 2.28), (4.5, 2.42), (5.8, 1.9), (6.65, 1.25), (5.8, 0.55), (4.5, 0.12), (3.2, 0.15), (2.35, 0.45), (3.1, 1.0)], 10); b.fill(B, PLUM, 0.09, INK, shade=(VIOLET, 95, 0.55, 0.085))
    m = [(2.45, 1.75), (3.2, 1.62), (4.05, 1.18), (3.3, 0.52), (2.25, 0.42), (2.8, 1.05)]; b.fill(smooth(m, 8), NIGHT, 0.08); b.clip = b.mask(smooth(m, 8)); b.fill(smooth([(2.9, 0.7), (3.4, 0.95), (3.9, 1.1), (3.5, 0.6), (2.9, 0.45)]), ROSE, 0.05); b.clip = None
    b.teeth([(2.42, 1.76), (3.2, 1.64), (3.9, 1.24)], 7, [0.62, 0.7, 0.55, 0.3], BONE, -1, 0.045, True, 4); b.teeth([(2.22, 0.42), (3.0, 0.42), (3.8, 0.86)], 8, [0.72, 0.62, 0.42, 0.25], BONE, 1, 0.045, True, 6)
    b.eye(3.78, 1.88, 0.30, GOLD, (-0.8, -0.1), 0.18, lidc=RED); b.fill(smooth([(4.75, 1.0), (5.55, 1.25), (5.70, 0.62), (5.05, 0.55)]), RED, 0.07); [b.stroke([(4.9, 0.95), (5.5, y)], 0.035, INK, 0) for y in (1.05, 0.85, 0.7)]
    for (x, y) in ((4.7, 1.75), (5.2, 1.70), (5.7, 1.45), (4.4, 1.45), (5.0, 1.38)):
        b.stroke(oval(x, y, 0.14, a0=100, a1=260), 0.05, LILAC, 0)
    q = smooth([(3.25, 2.25), (2.75, 2.58), (2.05, 2.52), (1.62, 2.15)], 10, False); b.stroke(q, 0.13, INK, 0); b.stroke(q, 0.06, GOLD, 0); bulb_(b, 1.55, 1.52, 0.27)
    for (x, y, d) in ((0.55, 1.75, 1), (0.75, 1.05, 1), (1.35, 0.62, 1), (0.40, 0.45, 1)):       # they come for the light
        b.fill([(x - 0.30 * d, y + 0.13), (x - 0.30 * d, y - 0.13), (x - 0.12 * d, y)], GOLD, 0.045); b.fill(oval(x, y, 0.22, 0.12), GOLD, 0.045); b.disc(x + 0.10 * d, y + 0.03, 0.035, INK, 0)
    for (x, y, r) in ((6.8, 2.2, 0.09), (6.55, 2.38, 0.05), (2.0, 0.2, 0.08), (0.3, 2.3, 0.10), (0.55, 2.42, 0.05)):
        b.disc(x, y, r, FOAM, 0.03)
    b.rough(INK, 0.07, 8)


def serpent(b):
    """The battery, blue: the snake that is as long as the wave. 7.6 x 2.6 m."""
    b.rays(6.1, 1.7, 20, 0.8, 9, "#4f86f0", 5, 0.42); cuts(b, 0.3, 5.0, 2.0, 2.5, 8, INK, 0.055, 0, 5); waves(b, 0.62, 0.42, 1.25, "#2446a8", BONE, 3, "#3f6ae0")
    for i, (x, h, w) in enumerate(((0.75, 0.95, 0.30), (2.10, 1.75, 0.46), (3.95, 1.90, 0.56))):
        d = (0.35, 0.62, 0.70)[i]; q = [(x - d, 0.1), (x - d * 0.75, h * 0.72), (x, h), (x + d * 0.75, h * 0.72), (x + d, 0.1)]; b.limb(q, [w, w * 1.05, w * 1.1, w * 1.05, w], EMBER, 0.08); c = smooth(q, 14, False); n = np.gradient(c, axis=0); n = np.stack([-n[:, 1], n[:, 0]], 1) / np.linalg.norm(n, axis=1, keepdims=True); b.stroke(c - n * w * 0.28, w * 0.34, BONE, 0.0)
        for k in range(4, len(c) - 3, 3):
            b.stroke([c[k] - n[k] * w * 0.44, c[k] - n[k] * w * 0.12], 0.035, INK, 0)
        for k in range(5, len(c) - 4, 6):
            a = c[k] + n[k] * w * 0.46; t = np.array([n[k][1], -n[k][0]]); b.fill([a - t * 0.13, a + n[k] * 0.22, a + t * 0.13], RED, 0.045)
    q = [(4.95, 0.1), (4.92, 0.95), (5.20, 1.60), (5.75, 1.95)]; b.limb(q, [0.60, 0.64, 0.66, 0.62], EMBER, 0.08); c = smooth(q, 14, False); b.stroke(c + [0.17, -0.10], 0.20, BONE, 0.0); [b.stroke([c[k] + [0.09, -0.02], c[k] + [0.30, -0.13]], 0.035, INK, 0) for k in range(4, len(c) - 4, 4)]
    for (x, y, a) in ((4.66, 0.95, 175), (4.80, 1.45, 160), (5.10, 1.92, 135), (5.50, 2.22, 115)):
        a = math.radians(a); b.fill([(x + 0.13 * math.sin(a), y - 0.13 * math.cos(a)), (x + 0.30 * math.cos(a), y + 0.30 * math.sin(a)), (x - 0.13 * math.sin(a), y + 0.13 * math.cos(a))], RED, 0.05)
    b.fill([(5.9, 1.9), (7.35, 1.95), (7.10, 0.85), (6.0, 1.35)], NIGHT, 0); b.fill(smooth([(5.75, 1.45), (6.25, 1.32), (6.75, 1.02), (7.18, 0.68), (6.95, 0.62), (6.35, 0.80), (5.80, 1.05), (5.52, 1.40)], 8), EMBER, 0.08); q = smooth([(6.0, 1.45), (6.5, 1.40), (6.9, 1.45), (7.25, 1.25)], 10, False); b.stroke(q, 0.13, INK, 0); b.stroke(q, 0.075, ROSE, 0); b.fill([(7.18, 1.34), (7.48, 1.38), (7.30, 1.25), (7.45, 1.05), (7.15, 1.18)], ROSE, 0.03)
    b.fill(smooth([(5.42, 1.75), (5.60, 2.20), (6.10, 2.42), (6.70, 2.28), (7.28, 2.12), (7.42, 1.86), (7.10, 1.74), (6.50, 1.70), (6.00, 1.52)], 9), EMBER, 0.08, INK, shade=(RED, 100, 0.45, 0.08)); b.teeth([(7.30, 1.80), (6.55, 1.70), (6.05, 1.55)], 6, [0.42, 0.34, 0.26, 0.2], BONE, 1, 0.04, True, 2); b.teeth([(5.95, 1.38), (6.45, 1.20), (7.08, 0.74)], 6, [0.2, 0.26, 0.34], BONE, 1, 0.04, True, 3)
    b.eye(6.22, 2.08, 0.21, GOLD, (0.7, -0.2), 0.2, lidc=RED, slit=True); b.disc(7.20, 1.98, 0.045, INK, 0); phones(b, 5.72, 5.72, 1.98, 0.17, 0.0, GOLD, 0.05); waves(b, 0.22, 0.34, 0.95, "#17307e", BONE, 8, "#2f55c0"); b.rough(INK, 0.07, 6)


def bat(b):
    """The listening post, pink: it hears you think. 7.6 x 2.6 m."""
    for s in (-1, 1):
        arcs(b, 3.8 + s * 1.05, 1.75, (1.25, 1.65, 2.05, 2.45, 2.85), 40 if s > 0 else 100, 80 if s > 0 else 140, BONE, 0.07); T = lambda q: [(3.8 + s * x, y) for x, y in q]                                        # noqa: E731, B023
        w = np.concatenate([smooth([(0.35, 1.10), (1.10, 1.45), (1.95, 2.05), (2.35, 2.42)], 6, False), smooth([(2.35, 2.42), (2.95, 1.95), (3.45, 1.20), (3.66, 0.45)], 6, False)[1:], smooth([(3.66, 0.45), (3.20, 0.78), (2.75, 0.55)], 5, False)[1:], smooth([(2.75, 0.55), (2.35, 0.86), (1.80, 0.40)], 5, False)[1:], smooth([(1.80, 0.40), (1.45, 0.72), (0.95, 0.35)], 5, False)[1:], [(0.35, 0.55)]]); b.fill(T(w), PLUM, 0.08, INK, shade=(VIOLET, -90, 0.5, 0.085))
        for e in ((3.66, 0.45), (2.75, 0.55), (1.80, 0.40)):
            b.stroke(T([(2.32, 2.34), ((2.32 + e[0]) / 2 + 0.08, (2.34 + e[1]) / 2 + 0.05), e]), [0.075, 0.03], INK, 0.1)
        b.fill(T([(2.25, 2.35), (2.42, 2.60), (2.48, 2.30)]), BONE, 0.04)
        x = 3.8 + s * 0.78; b.disc(x, 1.86, 0.60, PLUM, 0.09, ry=0.70, turn=-s * 28)                                                                                                    # ears like dishes
        for q, c in ((0.46, ROSE), (0.34, BONE), (0.22, RED), (0.10, INK)):
            b.disc(x + s * 0.02, 1.86, q, c, 0.045, ry=q * 1.18, turn=-s * 28)
    b.fill(smooth([(3.25, 1.15), (3.42, 1.62), (3.8, 1.75), (4.18, 1.62), (4.35, 1.15), (4.2, 0.55), (3.8, 0.22), (3.4, 0.55)]), VIOLET, 0.08, INK, shade=(PLUM, -90, 0.55, 0.075))
    for s in (-1, 1):
        b.stroke(oval(3.8 + s * 0.24, 1.26, 0.15, 0.11, a0=195, a1=345), 0.06, INK, 0); [b.stroke([(3.8 + s * 0.24 + 0.14 * math.cos(a), 1.26 + 0.10 * math.sin(a)), (3.8 + s * 0.24 + 0.22 * math.cos(a), 1.26 + 0.18 * math.sin(a))], 0.03, INK, 0) for a in np.radians([215, 270, 325])]
    b.fill([(3.68, 1.10), (3.92, 1.10), (3.96, 0.98), (3.80, 0.92), (3.64, 0.98)], ROSE, 0.04); m = smooth([(3.45, 0.86), (3.8, 0.80), (4.15, 0.86), (4.0, 0.60), (3.8, 0.54), (3.6, 0.60)], 8); b.fill(m, NIGHT, 0.055); b.teeth([(3.52, 0.84), (3.8, 0.80), (4.08, 0.84)], 4, [0.16, 0.10, 0.10, 0.16], BONE, -1, 0.03, True, 1)
    for (x, y, r) in ((0.55, 2.25, 0.10), (7.05, 2.25, 0.10), (0.35, 1.70, 0.06), (7.25, 1.70, 0.06)):
        b.rays(x, y, 6, 0, r * 2.0, BONE, 1, 0.5)
    b.rough(INK, 0.07, 11)


# ================================================================================================= dados: 4 m, go on to both sides, white and gray under the hue
def _go(b, fn):
    for dx in (-b.w, 0.0, b.w):
        fn(dx)


def d_wave(b):
    """Foam that grabs along the wall."""
    b.fill([(-1, -1), (9, -1), (9, 2), (-1, 2)], W2, 0); n = 5; s = b.w / n

    def one(dx):
        for i in range(n):
            x = dx + i * s; b.fill(smooth([(x - 0.1, 0.30), (x + 0.35 * s, 0.42), (x + 0.72 * s, 0.86), (x + 1.02 * s, 0.80), (x + 0.98 * s, 0.56), (x + 0.86 * s, 0.62), (x + 0.84 * s, 0.42), (x + s, 0.30), (x + s, -0.2), (x - 0.1, -0.2)], 6), W1, 0.05, INK); b.stroke(smooth([(x + 0.30 * s, 0.24), (x + 0.56 * s, 0.40), (x + 0.68 * s, 0.62)], 6, False), [0.02, 0.06, 0.02], W3, 0); b.disc(x + 0.35 * s, 0.70, 0.05, W1, 0.028)
    _go(b, one); b.fill([(-1, -1), (9, -1), (9, 0.17), (-1, 0.17)], INK, 0); b.stroke([(-1, 0.955), (9, 0.955)], 0.09, INK, 0.0)


def d_teeth(b):
    """The windows bite: gums and teeth, 5.8 m a jaw."""
    b.fill([(-1, -1), (9, -1), (9, 2), (-1, 2)], W3, 0); b.dots(lambda X, Y: np.clip(1 - Y / 0.45, 0, 1) * 0.8, INK, 0.10); n = 8; s = b.w / n; r = np.random.default_rng(3); h = r.uniform(0.62, 0.92, n)

    def one(dx):
        for i in range(n):
            x = dx + i * s; b.fill([(x + 0.03, 0.24), (x + s - 0.03, 0.24), (x + s * 0.78, h[i] * 0.72), (x + s * 0.55, h[i]), (x + s * 0.24, h[i] * 0.70)], W1, 0.05, INK); b.stroke([(x + 0.30 * s, 0.34), (x + 0.40 * s, h[i] * 0.66)], [0.05, 0.02], W2, 0)
    _go(b, one); b.stroke([(-1, 0.22), (9, 0.22)], 0.10, INK, 0.2)


def d_bolt(b):
    """Lightning in a frieze, spool, lightning, spool."""
    b.fill([(-1, -1), (9, -1), (9, 2), (-1, 2)], W1, 0); n = 4; s = b.w / n

    def one(dx):
        for i in range(n):
            x = dx + i * s; b.fill([(x + 0.05, 0.62), (x + 0.42, 0.88), (x + 0.36, 0.64), (x + 0.66, 0.70), (x + 0.34, 0.24), (x + 0.38, 0.50), (x + 0.05, 0.40)], W3, 0.045, INK)
            for q, c in ((0.19, W2), (0.11, INK)):
                b.disc(x + 0.83, 0.56, q, c, 0.045)
    _go(b, one); b.fill([(-1, -1), (9, -1), (9, 0.17), (-1, 0.17)], INK, 0); b.stroke([(-1, 0.955), (9, 0.955)], 0.09, INK, 0.0)


def d_dials(b):
    """Desk fronts and generator plinths: small eyes, sliders, a grille that grins."""
    b.fill([(-1, -1), (9, -1), (9, 2), (-1, 2)], W3, 0)
    for i in range(4):
        x = i * 1.0; b.fill([(x + 0.04, 0.20), (x + 0.96, 0.20), (x + 0.96, 0.88), (x + 0.04, 0.88)], W2 if i % 2 else W1, 0.045, INK)
        if i % 2 == 0:
            b.eye(x + 0.32, 0.60, 0.19, "#8a8a8a", (0.6, -0.4), 0.2 if i else 0.0, W1, lidc=W3); b.eye(x + 0.72, 0.62, 0.14, "#8a8a8a", (-0.6, -0.4), 0.0, W1); [b.disc(x + 0.22 + 0.19 * k, 0.32, 0.045, INK, 0) for k in range(4)]
        else:
            b.fill(oval(x + 0.5, 0.40, 0.36, 0.14), INK, 0.03); b.teeth([(x + 0.18, 0.47), (x + 0.5, 0.52), (x + 0.82, 0.47)], 6, 0.12, W1, -1, 0.02, False, 1); [b.stroke([(x + 0.18 + 0.16 * k, 0.60), (x + 0.18 + 0.16 * k, 0.82)], 0.03, INK, 0) or b.fill([(x + 0.13 + 0.16 * k, y), (x + 0.23 + 0.16 * k, y), (x + 0.23 + 0.16 * k, y + 0.06), (x + 0.13 + 0.16 * k, y + 0.06)], W1, 0.02) for k, y in enumerate((0.64, 0.74, 0.66, 0.70, 0.62))]
    b.fill([(-1, -1), (9, -1), (9, 0.12), (-1, 0.12)], INK, 0); b.stroke([(-1, 0.96), (9, 0.96)], 0.08, INK, 0)


# ================================================================================================= trims: 4 m x 0.4 m; the jamb stands up: 0.5 m x 2.4 m
def t_rope(b):
    b.fill([(-1, -1), (9, -1), (9, 2), (-1, 2)], W3, 0); n = 13; s = b.w / n; _go(b, lambda dx: [b.fill(smooth([(dx + i * s - 0.02, 0.10), (dx + i * s + 0.20, 0.08), (dx + (i + 1) * s + 0.10, 0.30), (dx + (i + 1) * s - 0.10, 0.32)], 6), W1, 0.04, INK) for i in range(n)] and None); b.stroke([(-1, 0.03), (9, 0.03)], 0.06, INK, 0); b.stroke([(-1, 0.37), (9, 0.37)], 0.06, INK, 0)


def t_drip(b):
    """Black that runs down from the ceiling."""
    b.fill([(-1, -1), (9, -1), (9, 2), (-1, 2)], W1, 0); n = 16; s = b.w / n; r = np.random.default_rng(8); L = r.uniform(0.06, 0.30, n); L[::3] *= 0.4

    def one(dx):
        p = [(dx, 0.5)]
        for i in range(n):
            x = dx + i * s; p += [(x, 0.33), (x + s * 0.18, 0.32), (x + s * 0.24, 0.34 - L[i] * 0.8), (x + s * 0.42, 0.34 - L[i]), (x + s * 0.60, 0.34 - L[i] * 0.8), (x + s * 0.68, 0.32)]
        b.fill(p + [(dx + b.w, 0.33), (dx + b.w, 0.5)], INK, 0)
    _go(b, one)


def t_beads(b):
    b.fill([(-1, -1), (9, -1), (9, 2), (-1, 2)], INK, 0); n = 12; s = b.w / n; _go(b, lambda dx: [b.fill([(dx + i * s + 0.03, 0.20), (dx + (i + 0.5) * s, 0.35), (dx + (i + 1) * s - 0.03, 0.20), (dx + (i + 0.5) * s, 0.05)] if i % 2 else oval(dx + (i + 0.5) * s, 0.20, 0.11), (W1, W3)[i % 2], 0) for i in range(n)] and None)


def jamb(b):
    """A door frame cut with the knife: teeth to the outside, black to the opening (right)."""
    b.fill([(-1, -1), (2, -1), (2, 4), (-1, 4)], W1, 0); b.fill([(0.36, -1), (2, -1), (2, 4), (0.36, 4)], INK, 0); n = 8; s = b.h / n
    for i in range(-1, n + 1):
        b.fill([(0.38, i * s + 0.02), (0.38, (i + 1) * s - 0.02), (0.10, (i + 0.5) * s)], INK, 0)
    b.stroke([(0.03, -1), (0.03, 4)], 0.055, INK, 0)


# ================================================================================================= tiles, 2.5 m, go on to all sides
def swell(b):
    """Floor and hull: scales, waves, both. Low contrast: whoever stands on it must stand out."""
    b.fill([(-1, -1), (4, -1), (4, 4), (-1, 4)], "#c9c9c9", 0); s = b.w / 2; h = b.h / 4
    for j in range(5, -2, -1):
        for i in range(-1, 4):
            x, y = (i + 0.5 * (j % 2)) * s, j * h
            for q, c, l in ((s * 0.52, "#c9c9c9", 0.045), (s * 0.36, "#b4b4b4", 0.0), (s * 0.26, "#cfcfcf", 0.0), (s * 0.13, "#aaaaaa", 0.0)):
                b.disc(x, y, q, c, l, ink="#5a5668", wob=0.25)


def rain(b):
    """Wall paper: leaning rain, and a small bolt that got lost in it."""
    b.fill([(-1, -1), (4, -1), (4, 4), (-1, 4)], W1, 0); r = np.random.default_rng(12); k = 0.5
    for i in range(10):
        for j in range(2):
            x, y, L = (i + 0.5 * j) * b.w / 10, (j + r.uniform(0.0, 0.35)) * b.h / 2, r.uniform(0.5, 0.95)
            for dx in (-b.w, 0, b.w):
                for dy in (-b.h, 0, b.h):
                    b.stroke([(x + dx, y + dy), (x + dx + k * L / 2, y + dy + L / 2), (x + dx + k * L, y + dy + L)], [0.015, 0.075, 0.015], W3 if (i + j) % 3 else "#6e6a7c", 0)
    for (x, y) in ((0.62, 0.70), (1.87, 1.95)):
        b.fill(np.array([(-0.10, 0.36), (0.22, 0.36), (0.08, 0.10), (0.26, 0.08), (-0.16, -0.38), (-0.04, -0.04), (-0.24, -0.02)]) + [x, y], W2, 0.05, INK)


def check(b):
    """Boards for huts and hulls: a wavy check with an ink line."""
    b.fill([(-1, -1), (4, -1), (4, 4), (-1, 4)], "#cccccc", 0); n = 4; s = b.w / n; f = lambda t: 0.07 * np.sin(2 * math.pi * t / b.w * 2)                                       # noqa: E731
    for i in range(-1, n + 1):
        for j in range(-1, n + 1):
            if (i + j) % 2:
                t = np.linspace(0, 1, 9); e = [np.stack([i * s + t * s, j * s + f(i * s + t * s)], 1), np.stack([(i + 1) * s + f(j * s + t * s), j * s + t * s], 1), np.stack([(i + 1) * s - t * s, (j + 1) * s + f((i + 1) * s - t * s)], 1), np.stack([i * s + f((j + 1) * s - t * s), (j + 1) * s - t * s], 1)]; p = np.concatenate(e); b.fill(p, "#a4a4a4", 0.03, "#5a5668")


def sun(b):
    """A quarter of a ceiling: the lamp hangs in the lower left corner, the storm sits in the other. Laid four times, mirrored. 4 x 4 m."""
    b.fill([(-1, -1), (9, -1), (9, 9), (-1, 9)], W2, 0); b.rays(0, 0, 32, 0.5, 9, W1, 7, 0.5, 0.5); b.lines = True; b.dots(lambda X, Y: np.clip(np.hypot(X, Y) / 4.6 - 0.45, 0, 1), W3, 0.14, 45); b.lines = False
    for q, c, l in ((0.98, INK, 0), (0.88, W1, 0), (0.62, W3, 0.05), (0.40, INK, 0)):
        b.disc(0, 0, q, c, l)
    for i in range(9):
        a = math.radians(i * 11.25); b.stroke([(1.05 * math.cos(a), 1.05 * math.sin(a)), ((1.42 if i % 2 else 1.25) * math.cos(a), (1.42 if i % 2 else 1.25) * math.sin(a))], [0.08, 0.02], INK, 0)
    P = [(4.3, 1.5), (3.62, 1.62), (3.46, 2.18), (2.86, 2.28), (2.72, 2.86), (2.18, 2.96), (2.10, 3.52), (1.50, 3.66), (1.50, 4.3)]                                                      # cloud bellies in the corner
    c = [(4.4, 1.5)]
    for (x0, y0), (x1, y1) in zip(P[:-1], P[1:]):
        m = np.array([(x0 + x1) / 2, (y0 + y1) / 2]); d = np.array([x1 - x0, y1 - y0]); n = np.array([-d[1], d[0]]); n = n * (1 if n @ (np.array([0, 0]) - m) > 0 else -1); c += [(x0, y0), tuple(m + n * 0.34 - d * 0.22), tuple(m + n * 0.34 + d * 0.22)]
    c = np.array(c + [(1.5, 4.4), (4.5, 4.5)]); b.fill(c, W3, 0.09, INK); b.fill((c - [4.5, 4.5]) * 0.70 + [4.5, 4.5], "#6e6a7c", 0.06, INK); b.fill((c - [4.5, 4.5]) * 0.40 + [4.5, 4.5], INK, 0)


def dome(b):
    """One of twenty wedges of the round ceiling, as it lies: 4.76 m wide at the wall, 12 m from the core (below) to the wall. Same left and right."""
    b.fill([(-1, -1), (6, -1), (6, 13), (-1, 13)], W1, 0); m = b.w / 2; at = lambda r, k: (m + k * r * math.tan(math.radians(9)), r - 3.0)                                                 # noqa: E731
    b.lines = True; b.dots(lambda X, Y: np.clip(0.75 - np.abs(X - m) / ((Y + 3) * 0.158), 0, 1) * 0.55, W3, 0.24, 90); b.lines = False
    for s in (-1, 1):
        b.fill([at(3, s), at(16, s), at(16, s * 1.6), at(3, s * 1.6)], INK, 0); b.stroke([at(3, s * 0.96), at(16, s * 0.96)], [0.05, 0.17], INK, 0)
    b.fill([at(5.0, 0), at(6.6, 0.55), at(10.6, 0.0), at(6.6, -0.55)], W2, 0.12, INK); b.fill([at(5.0, 0), at(6.6, 0.55), at(10.6, 0.0)], W3, 0.0); b.stroke([at(5.0, 0), at(10.6, 0)], 0.09, INK, 0)                 # needles of a compass
    b.eye(m, 9.05, 0.92, "#8c8c8c", (0.0, -0.8), 0.16, W1, lidc=W3)
    for r0, r1 in ((3.0, 3.35), (14.4, 15.4)):
        b.fill([at(r0, -1.5), at(r1, -1.5), at(r1, 1.5), at(r0, 1.5)], INK, 0)
    for k in np.linspace(-0.9, 0.9, 7):
        b.stroke([at(14.5, k), at(13.9 if abs(k) > 0.05 else 13.4, k)], 0.13, INK, 0)
    b.stroke([at(12.55, -1.2), at(12.70, -0.6), at(12.55, 0), at(12.70, 0.6), at(12.55, 1.2)], 0.12, INK, 0)


def ribs(b):
    """In the whale: half a vault from the floor (left) to the spine (right), 5 m, and 2 m of its length with two ribs."""
    b.fill([(-1, -1), (7, -1), (7, 4), (-1, 4)], "#c4c4c4", 0)
    for y in np.arange(0.125, 2.0, 0.25):                                    # flesh between the ribs
        b.stroke(smooth([(0.2, y), (1.6, y + 0.05), (3.1, y - 0.04), (4.6, y)], 8, False), [0.03, 0.06, 0.03], "#8e8a98", 0.3)
    for y in (0.5, 1.5):
        c = smooth([(0.10, y), (1.2, y + 0.07), (2.6, y), (3.9, y - 0.05), (4.75, y)], 10, False); q = tube(c[::4], [0.16, 0.30, 0.36, 0.34, 0.42], 4); b.fill(q, W1, 0.065, INK); b.stroke(c[4:-4] - [0, 0.09], [0.02, 0.07, 0.02], W3, 0)
    for y in (0.0, 1.0, 2.0):
        b.fill(smooth([(4.55, y - 0.40), (4.42, y), (4.55, y + 0.40), (5.4, y + 0.40), (5.4, y - 0.40)], 6), W1, 0.07, INK); b.fill([(4.45, y + 0.10), (4.10, y), (4.45, y - 0.10)], W1, 0.05, INK)
    b.fill([(-1, -1), (0.14, -1), (0.14, 4), (-1, 4)], INK, 0)


# ================================================================================================= the page
S4 = 4.0
ART = dict(gauges=(10.053, 5.38, gauges, PLUM), giant=(9.6, 8.0, giant, EMBER), gull=(7.6, 2.6, gull, RED), angler=(7.6, 2.6, angler, SEA), serpent=(7.6, 2.6, serpent, BLUE), bat=(7.6, 2.6, bat, "#e0408c"),
           d_wave=(S4, 1.0, d_wave, W1), d_teeth=(S4, 1.0, d_teeth, W1), d_bolt=(S4, 1.0, d_bolt, W1), d_dials=(S4, 1.0, d_dials, W1), t_rope=(S4, 0.4, t_rope, W1), t_drip=(S4, 0.4, t_drip, W1), t_beads=(S4, 0.4, t_beads, W1), jamb=(0.5, 2.4, jamb, W1),
           swell=(2.5, 2.5, swell, W1), rain=(2.5, 2.5, rain, W1), check=(2.5, 2.5, check, W1), sun=(4.0, 4.0, sun, W1), dome=(4.752, 12.0, dome, W1), ribs=(5.0, 2.0, ribs, W1))
WRAP = {"gauges": "x", "d_wave": "x", "d_teeth": "x", "d_bolt": "x", "d_dials": "x", "t_rope": "x", "t_drip": "x", "t_beads": "x", "jamb": "y", "swell": "xy", "rain": "xy", "check": "xy", "ribs": "y"}
AT = dict(gauges=(4, 4, 632, 316), giant=(644, 4, 376, 316), gull=(4, 328, 504, 172), angler=(516, 328, 504, 172), serpent=(4, 508, 504, 172), bat=(516, 508, 504, 172), d_wave=(4, 688, 248, 64), d_teeth=(260, 688, 248, 64), d_bolt=(516, 688, 248, 64), d_dials=(772, 688, 248, 64),
          dome=(4, 760, 160, 260), sun=(172, 760, 260, 260), swell=(440, 760, 160, 160), rain=(608, 760, 160, 160), check=(776, 760, 160, 160), jamb=(948, 760, 36, 160), ribs=(440, 928, 240, 92), t_rope=(688, 928, 284, 26), t_drip=(688, 962, 284, 26), t_beads=(688, 994, 284, 26))


def one(n):
    w, h, fn, back = ART[n]; x, y, W, H = AT[n]; b = Ink(w, h, back, ss=3 if W < 300 else 2, seed=list(ART).index(n), size=(W, H)); b.line = 0.06; fn(b); return n, np.float32(b.array(0.0 if n in WRAP and n != "gauges" else 0.035, len(n)))


def page(workers=5):
    import multiprocessing as mp
    out = np.ones((1024, 1024, 3)) * 0.06; p = PAD
    with mp.get_context("fork").Pool(workers) as pool:
        for n, a in pool.imap_unordered(one, list(ART)):
            x, y, W, H = AT[n]; w = WRAP.get(n, ""); a = np.pad(a, ((p, p), (0, 0), (0, 0)), "wrap" if "y" in w else "edge"); a = np.pad(a, ((0, 0), (p, p), (0, 0)), "wrap" if "x" in w else "edge"); out[y - p:y + H + p, x - p:x + W + p] = a
    return out


def uv(n, u, v):
    """u, v in 0..1, v up, on the double page."""
    x, y, W, H = AT[n]; return np.stack([(X0 + x + np.asarray(u, float) * W) / PAGE[0], 1 - (y + (1 - np.asarray(v, float)) * H) / PAGE[1]], -1)


if __name__ == "__main__":
    f = sys.argv[1]; os.makedirs(f, exist_ok=True)
    for n in sys.argv[2:]:
        a = one(n)[1]; Image.fromarray(np.uint8(np.clip(a, 0, 1) * 255)).resize((a.shape[1] * 2, a.shape[0] * 2), Image.LANCZOS).save(os.path.join(f, n + ".png"))
    if not sys.argv[2:]:
        Image.fromarray(np.uint8(np.clip(page(), 0, 1) * 255)).save(os.path.join(f, "rooms.png"))

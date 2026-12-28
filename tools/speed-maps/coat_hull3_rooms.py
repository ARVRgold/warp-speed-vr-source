#!/usr/bin/env python3
"""THE HULL's third coat, inside: every room is one picture that runs over its walls and its ceiling, in two or three inks. Shapes only, cut into the plates by coat_hull3.tattoo; plus the drawn
plate texture that replaces the photographed rust. Walls are drawn as (x east, y up), cross walls as (z north, y up), ceilings and floors as (x, z)."""
import math
import os

import numpy as np

import coat_hull3_art as art
from coat_hull3_art import BLOOD, BLUE, BONE, FLAME, GOLD, INK, MINT, NAVY, NIGHT, ORANGE, PINK, PLUM, RED, arr, box, grow, oval

MOSS, FERN, VIOLET, GRAPE, DEEP, LAGOON, BRAIN = "#12463c", "#1f7a52", "#7a48d8", "#2a1650", "#0a2c46", "#12706e", "#e0508c"


def plate(size=512, seed=71, rev="", **_):
    """A riveted plate as a printmaker cuts it, 13 m a tile: flat paint, uneven black seams, a dotted shadow in one corner of each plate, a few runs of paint. Nothing photographed."""
    from coatkit_b import mf, nz                                             # noqa: F401
    from mapforge import texgen as tg
    X, Y = nz.grid(size); f = tg.n01(size, 26, 2, seed); w = tg.n01(size, 5, 3, seed + 1); ye = np.array([0.0, 0.17, 0.46, 0.66, 1.0]); r_ = np.clip(np.searchsorted(ye, Y, side="right") - 1, 0, 3); hy = ye[r_ + 1] - ye[r_]; v = (Y - ye[r_]) / hy
    n = np.array([1, 2, 1, 2])[r_]; q = X * n + np.array([0.10, 0.20, 0.72, 0.20])[r_]; iu = np.floor(q); u = q - iu; du, dv = np.minimum(u, 1 - u) / n, np.minimum(v, 1 - v) * hy; e = np.minimum(du, dv); tone = nz.rand01(iu % n, r_, seed=seed + 3)
    seam = tg.smooth(0.0052, 0.0032, e + 0.0040 * (w - 0.5)); inner = tg.smooth(0.0022, 0.0010, np.abs(e - 0.0165 + 0.002 * (f - 0.5))) * (w > 0.42); along = np.where(dv < du, X * 16, Y * 16); riv = tg.smooth(0.0050, 0.0034, np.hypot(e - 0.0105, (np.abs(along % 1 - 0.5)) / 16)) * (w <= 0.60)
    a, b = (X + Y) * 34, (X - Y) * 34; d = np.hypot(a % 1 - 0.5, b % 1 - 0.5); fade = np.clip(1.15 - (u * hy / n * n + v) * 1.5, 0, 1) * (tone > 0.35); dots = tg.smooth(0.06, 0.0, d - 0.42 * fade) * (fade > 0.12)
    c = np.floor(X * 38); run = (nz.rand01(c, r_, seed=seed + 9) > 0.86) * (np.abs(X * 38 % 1 - 0.5) < 0.30) * (v < 0.75 * nz.rand01(c, r_, seed=seed + 10))
    g = 0.80 + 0.07 * (tone - 0.5); g = g * (1 - 0.13 * dots) * (1 - 0.15 * run); g = g * (1 - 0.86 * seam) * (1 - 0.55 * inner) * (1 - 0.60 * riv); return tg.out(np.dstack([g, g * 0.985, g * 0.96]), 0.8 * riv - 0.6 * seam, 0.74, 0.0, 1 - 0.2 * seam)


def stroke(P, w0, w1=None):
    """A brush stroke along P, w0 wide at its start and w1 at its end, with a cut tip."""
    P = arr(P); w1 = w0 if w1 is None else w1; d = np.gradient(P, axis=0); d /= np.maximum(np.linalg.norm(d, axis=1), 1e-9)[:, None]; n = np.stack([-d[:, 1], d[:, 0]], 1); w = np.linspace(w0, w1, len(P))[:, None] / 2; return np.concatenate([P + n * w, (P - n * w)[::-1]])


def curl(P, k=3):
    """P drawn as one bent line (Catmull-Rom)."""
    P = arr(P); Q = np.concatenate([[2 * P[0] - P[1]], P, [2 * P[-1] - P[-2]]]); t = np.arange(k)[:, None] / k
    return np.concatenate([0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3) for a, b, c, d in zip(Q, Q[1:], Q[2:], Q[3:])] + [P[-1:]])


def burst(cx, cy, col, n, r=60.0, k=0.5, a0=0.0):
    return [(arr([(cx, cy), (cx + r * math.cos(a), cy + r * math.sin(a)), (cx + r * math.cos(b), cy + r * math.sin(b))]), col) for a, b in ((a0 + 2 * math.pi * i / n, a0 + 2 * math.pi * (i + k) / n) for i in range(n))]


def spark(x, y, r, col, n=5, k=0.42, a0=math.pi / 2):
    a = a0 + np.arange(2 * n) * math.pi / n; q = np.where(np.arange(2 * n) % 2, r * k, r); return [(np.stack([x + q * np.cos(a), y + q * np.sin(a)], 1), col)]


def both(shapes):
    return shapes + art.mirror(shapes, 0)


# ================================================================================================= one function per room: walls (x0, x1), cross walls (hole), ceiling (x0, x1)
def throat():
    wave = lambda y, w, a, u: arr([(p, y + a * math.sin(k * 1.35)) for k, p in enumerate(u)] + [(p, y + w + a * math.sin(k * 1.35 + 0.5)) for k, p in reversed(list(enumerate(u)))])  # noqa: E731
    walls = [(box(-152, -112, -7, 18), BLOOD)] + [(wave(y, 2.1, 0.8, np.arange(-153, -110, 4.6)), RED) for y in (2.4, 8.4, 14.0)]
    ceil = [(box(-152, -112, -24, 24), RED)] + [(arr([(x, -23), (x + 5.0, 0), (x, 23), (x + 1.8, 23), (x + 6.8, 0), (x + 1.8, -23)]), BLOOD) for x in np.arange(-152, -114, 6.0)]
    return walls, lambda h: [(box(-23, 23, -7, 18), BLOOD), (oval(h[0], h[1], h[2] + 3.6, h[3] + 3.0, 14), RED)], ceil, RED, None


def bat(x, y, k, col=RED, t=0.0):
    half = [(0, -1.0), (0.5, -0.35), (1.4, -1.0), (2.0, -0.2), (3.1, -0.75), (3.4, 1.1), (0.9, 0.45), (0.6, 1.2), (0.2, 0.7)]; H = arr(half + [(-a, b) for a, b in half[::-1]]) * k; c, s = math.cos(t), math.sin(t); H = H @ np.array([[c, s], [-s, c]]) + [x, y]; return [(H, col)]


def bats():
    """The staves run once round the room and over the ceiling; the notes on them are bats."""
    Y = (3.2, 5.6, 8.0, 10.4, 12.8); line = lambda a, b: [(box(a, b, y - 0.17, y + 0.17), BONE) for y in Y]  # noqa: E731
    walls = [(box(-118, -74, -7, 18), NIGHT)] + line(-118, -74)
    for x, y, k, t in ((-110.4, 6.8, 1.05, 0.2), (-104.6, 11.8, 0.9, -0.15), (-93.0, 9.2, 1.1, 0.1), (-87.0, 4.4, 0.95, -0.25), (-81.0, 11.4, 1.05, 0.2)):
        walls += bat(x, y, k, RED, t)
    cross = lambda h: [(box(-23, 23, -7, 18), NIGHT)] + [(arr([(q * 23, y - 0.17), (q * 23, y + 0.17), (h[0] + q * (h[2] + 1.6), y)]), BONE) for y in Y for q in (-1, 1)] + bat(-15.5, 10.4, 1.15, RED, 0.2) + bat(16.6, 7.0, 1.15, RED, -0.2)  # noqa: E731
    ceil = [(box(-118, -74, -24, 24), NIGHT)] + [(box(-118, -74, z - 0.2, z + 0.2), BONE) for z in (-13, -6.5, 0, 6.5, 13)]
    for x, z, k, t in ((-106, -9.5, 1.7, 0.4), (-97, 3.4, 1.9, -0.2), (-85, -3.6, 1.6, 0.3), (-88, 10.4, 1.7, -0.5)):
        ceil += bat(x, z, k, RED, t)
    return walls, cross, ceil, PLUM, None


def crest(u0, u1, y, step=5.8, h=2.2, over=0.0):
    """A waterline of cut waves, open below."""
    P = []
    for x in np.arange(u0, u1, step):
        P += [(x, y - h * 0.35 + over), (x + step * 0.45, y + h * 0.15 + over), (x + step * 0.78, y + h + over), (x + step * 0.90, y + h * 0.55 + over), (x + step * 0.70, y + h * 0.25 + over), (x + step * 0.86, y - h * 0.25 + over)]
    return arr(P + [(u1 + 6, y), (u1 + 6, -9), (u0, -9)])


def bath():
    walls = [(box(-82, -38, -7, 18), LAGOON), (crest(-84, -38, 6.0, over=0.7), BONE), (crest(-84, -38, 6.0), DEEP)]
    for x, y, r in ((-73, 0.4, 1.2), (-71, 3.0, 0.6), (-58, -1.6, 1.5), (-55.4, 1.6, 0.7), (-47.6, 0.6, 1.1)):
        walls += [(oval(x, y, r, r, 9), MINT), (oval(x + 0.1 * r, y - 0.1 * r, 0.74 * r, 0.74 * r, 9), DEEP)]
    cross = lambda h: [(box(-23, 23, -7, 18), LAGOON), (crest(-24, 23, 6.0, over=0.7), BONE), (crest(-24, 23, 6.0), DEEP)]  # noqa: E731
    ceil = [(box(-82, -38, -24, 24), LAGOON)]
    for x, z, r in ((-66, -7, 9.5), (-52, 9, 8.0)):
        ceil += [(oval(x, z, r * k, r * k, 12), c) for k, c in ((1.0, MINT), (0.82, LAGOON), (0.52, MINT), (0.32, LAGOON))]
    return walls, cross, ceil, DEEP, None


def watch():
    walls = [(box(-46, -2, -7, 18), NAVY), (oval(-13.6, 11.2, 3.9, 3.9, 16), BONE), (oval(-12.0, 12.0, 3.4, 3.4, 16), NAVY)]
    for x, y, r in ((-38.4, 12.6, 1.9), (-33.4, 7.4, 1.0), (-28.0, 13.8, 1.3), (-21.6, 9.0, 1.7), (-17.4, 14.6, 0.8), (-9.4, 4.6, 1.2), (-38.8, 3.4, 1.0), (-25.6, 2.6, 0.8)):
        walls += spark(x, y, r, GOLD)
    cross = lambda h: [(box(-23, 23, -7, 18), NAVY)] + burst(h[0], h[1], BLUE, 12, k=0.45) + spark(-17.0, 13.6, 1.7, GOLD) + spark(17.4, 12.6, 1.4, GOLD) + spark(-18.4, 2.8, 1.1, GOLD) + spark(18.0, 2.0, 1.6, GOLD)  # noqa: E731
    ceil = [(box(-46, -2, -24, 24), NAVY)] + burst(-24, 0, BLUE, 12, k=0.45, a0=0.12)
    for x, z, r in ((-38, -14, 2.0), (-38, 12, 1.5), (-10, -15, 1.6), (-10.4, 14, 2.1), (-24, 17, 1.4), (-24, -17.5, 1.4)):
        ceil += spark(x, z, r, GOLD)
    return walls, cross, ceil, BLUE, None


def loud():
    H = (5, 9, 13.5, 8, 11.5, 15.0, 10, 6.5, 12.5, 14.5, 9, 4.5, 7.5); bars = lambda u0, n, s: sum(([(box(u0 + s * i, u0 + s * i + s * 0.66, -7, H[i % 13] - 1.0), PINK), (box(u0 + s * i, u0 + s * i + s * 0.66, H[i % 13] - 0.4, H[i % 13] + 0.5), BONE)] for i in range(n)), [])  # noqa: E731
    bolt = lambda z, q: arr([(-7, z), (3, z + 4 * q), (1.6, z + 0.8 * q), (15, z + 4.8 * q), (13.4, z + 1.2 * q), (31, z + 3.6 * q), (15.6, z - 1.4 * q), (17.0, z + 2.0 * q), (4.0, z - 1.8 * q), (5.4, z + 1.6 * q)])  # noqa: E731
    return [(box(-10, 34, -7, 18), NIGHT)] + bars(-5.4, 12, 3.0), lambda h: [(box(-23, 23, -7, 18), NIGHT)] + [(oval(h[0], h[1], h[2] + a, h[3] + a, 18), c) for a, c in ((5.6, PINK), (3.2, NIGHT))], [(box(-10, 34, -24, 24), NIGHT), (bolt(14, 1), PINK), (bolt(-14, -1), PINK)], PINK, 0.55


def lick(u0, u1, step, hs, base=-7.0):
    P = [(u0, base)]
    for i, x in enumerate(np.arange(u0, u1, step)):
        h = hs[i % len(hs)]; P += [(x, base + 4.4 + 0.10 * h), (x + step * 0.30, base + h * 0.62), (x + step * 0.24 + 0.10 * h * (1 if i % 2 else -1), base + h), (x + step * 0.66, base + h * 0.55)]
    return arr(P + [(u1 + 2, base + 5), (u1 + 2, base)])


def furnace():
    f = lambda a, b: [(lick(a, b, 6.2, (17, 12, 20, 14, 18)), RED), (lick(a + 1.2, b, 6.2, (10.5, 7.5, 13, 8.5, 11)), ORANGE), (lick(a + 2.0, b, 6.2, (6.0, 5.0, 7.4, 5.4, 6.6)), FLAME)]  # noqa: E731
    ceil = [(box(26, 70, -24, 24), NIGHT)]; r = np.random.default_rng(12)
    for i in range(15):
        x, z, k = 33 + 2.2 * i + r.uniform(-0.8, 0.8), r.uniform(9, 19) * (1 if i % 2 else -1), r.uniform(0.7, 1.7); ceil.append((arr([(x - k, z), (x, z - 0.55 * k), (x + k, z), (x, z + 0.55 * k)]), ORANGE if i % 3 else RED))
    return [(box(26, 70, -7, 18), NIGHT)] + f(25, 70), lambda h: [(box(-23, 23, -7, 18), NIGHT)] + f(-24, 23), ceil, "#5a1712", None


def spider():
    """The engine room. The six gauges at (+-4.4, -1.4), (+-6.6, -2.2), (+-4.6, 1.2) are its eyes, the lock at (0, -4.6) is its mouth: what lies right behind the lock is plain black."""
    legs = [[(114.5, 13.6), (104, 16.2), (94, 14.0), (84, 8.2)], [(114.5, 6.0), (107, 10.6), (100, 9.4), (93, 6.4)], [(114.5, -1.2), (109.5, 1.8), (105.6, -1.6), (102, -6.2)]]; walls = [(box(62, 118, -7, 18), MOSS)]
    for (a, b, w) in (((68, 17.2), (92, -6), 0.22), ((84, 17.2), (68, 3), 0.22), ((80, 17.2), (66, 9), 0.22)):
        walls.append((stroke([a, b], w), BONE))
    walls += [(stroke(L, w, 0.35), INK) for L, w in zip(legs, (1.7, 1.5, 1.5))]
    a = np.arange(44) * 2 * math.pi / 44 + 0.07; r = np.where(np.arange(44) % 2, 1.0, 1.14); body = np.stack([8.4 * r * np.cos(a), -1.5 + 5.4 * r * np.sin(a)], 1)
    limb = both([(stroke(L, 1.8, w), INK) for L, w in (([(6, 1.6), (10.6, 8.6), (15.6, 14.2), (22.5, 13.6)], 1.7), ([(7.4, 0.4), (12.4, 4.6), (17, 5.6), (22.5, 6.0)], 1.5), ([(8, -2.6), (13, 0.8), (18, 0.6), (22.5, -1.2)], 1.5))])
    fang = both([(arr([(2.2, -2.9), (3.7, -2.7), (3.8, -4.3), (2.7, -5.7), (2.7, -4.3)]), BONE)])
    cross = lambda h: ([(box(-23, 23, -7, 18), MOSS)] + limb + [(body, INK)] + fang) if h[4] else ([(box(-23, 23, -7, 18), MOSS)] + [(stroke([(h[0] + (h[2] + 0.5) * math.cos(t), h[1] + (h[3] + 0.5) * math.sin(t)), (h[0] + 32 * math.cos(t), h[1] + 32 * math.sin(t))], 0.26), BONE) for t in np.arange(10) * math.pi / 5 + 0.2])  # noqa: E731
    ceil = [(box(62, 118, -24, 24), MOSS)]; T = [math.pi - 1.35 + 2.70 * i / 6 for i in range(7)]; ray = lambda t, R: (113.6 + R * math.cos(t), R * math.sin(t))  # noqa: E731
    ceil += [(stroke([ray(t, 1.0), ray(t, 60)], 0.26), BONE) for t in T]
    for R in (11, 23, 37):
        for t0, t1 in zip(T[:-1], T[1:]):
            ceil.append((stroke([ray(t0, R), ray((t0 + t1) / 2, R * 0.88), ray(t1, R)], 0.24), BONE))
    return walls, cross, ceil, FERN, None


def screw():
    """The steering flat: a burst that runs with the flight, from the hole to the propeller."""
    spike = lambda u0, u1, v, w: (arr([(u0, v - w), (u1, v), (u0, v + w)]), VIOLET)  # noqa: E731
    walls = [(box(110, 168, 0, 19), GRAPE)] + [spike(111, L, y, 1.15) for y, L in ((15.4, 158), (11.9, 142), (8.4, 162))]
    ceil = [(box(110, 168, -26, 26), GRAPE)] + [spike(111, L, z, 1.7) for z, L in ((-18, 150), (-12, 162), (-6, 146), (0, 163), (6, 146), (12, 162), (18, 150))]
    return walls, lambda h: [(box(-24, 24, 0, 19), GRAPE)] + burst(h[0], h[1], VIOLET, 14, k=0.42) + [(oval(h[0], h[1], h[2] + 1.3, h[3] + 1.2, 16), PINK)], ceil, VIOLET, 0.6


def wheel():
    """Its floor."""
    return [(box(110, 168, -26, 26), GRAPE)] + [(arr([(112, z - 1.9), (L, z), (112, z + 1.9)]), VIOLET) for z, L in ((-15.5, 150), (-9, 161), (9, 161), (15.5, 150))] + [(arr([(112, -4.6), (163, 0), (112, 4.6)]), INK), (arr([(112, -3.4), (158, 0), (112, 3.4)]), PINK)]


HOLDS = ((-150, -114, throat), (-114, -78, bats), (-78, -42, bath), (-42, -6, watch), (-6, 30, loud), (30, 66, furnace), (66, 114, spider))


# ================================================================================================= the tower
def brain():
    """The bridge's ceiling, x 78.4 to 107.6: what goes on under the scarf."""
    out = [(box(70, 115, -25, 25), BRAIN), (stroke([(77, 0.3), (82, -0.7), (87, 0.7), (92, -0.6), (97, 0.7), (102, -0.6), (109, 0.2)], 1.1), INK)]
    for P in ([(80, 3.4), (83, 6.4), (86.4, 3.8), (90, 6.8), (87, 9.6), (82.6, 9.0)], [(93, 3.2), (96, 6.2), (100, 3.6), (104.6, 5.4), (103, 9.0), (98, 9.6)], [(80, 12.4), (84.4, 14.8), (88.4, 12.4), (92, 15.4), (90, 18.0)], [(94, 10.4), (95.4, 14.0), (99.6, 12.8), (103, 15.6), (106, 12.6)], [(97, 18.2), (101, 17.6), (104, 18.6)]):
        out += [(stroke(curl(P, 2), 0.95, 0.5), INK), (stroke(curl(arr(P) * (1, -1) + (1.1, 0.5), 2), 0.95, 0.5), INK)]
    return out


def nerves():
    """The bridge's floor: dark, with six nerves that run out from the lock at (96, 0)."""
    out = [(box(70, 115, -25, 25), NIGHT)]
    for P in ([(1.8, 0.6), (4.4, 3.4), (6.6, 3.0), (11.4, 8.0)], [(1.6, -1.0), (4.6, -3.2), (6.2, -7.0), (11.4, -9.4)], [(0.2, 2.0), (-1.4, 6.6), (1.0, 11.0), (-0.8, 19.4)], [(-0.4, -2.0), (0.8, -6.2), (-2.0, -11.0), (-0.6, -14.8)], [(-1.8, 0.8), (-6.4, 4.4), (-10.0, 4.0), (-17.4, 10.6)], [(-1.8, -0.8), (-6.0, -4.6), (-10.4, -4.0), (-17.4, -11.0)]):
        out.append((stroke(arr(P) + (96, 0), 0.75, 0.22), BRAIN))
    return out + [(oval(96, 0, 2.7, 2.7, 12), BRAIN), (oval(96, 0, 2.2, 2.2, 12), INK)]


def drip(u0, u1):
    """The bridge's walls: dark, the pink runs down between the windows."""
    P = [(u0, 43), (u0, 41.0)]; L = (0.9, 0.2, 1.5, 0.3, 0.7, 0.2, 1.9, 0.3)
    for i, x in enumerate(np.arange(u0, u1, 1.8)):
        P += [(x + 0.5, 41.0 - L[i % 8]), (x + 1.1, 41.0 - L[i % 8]), (x + 1.8, 41.05)]
    return [(box(u0 - 2, u1 + 2, 35.9, 43), NIGHT), (arr(P + [(u1 + 2, 41.0), (u1 + 2, 43)]), BRAIN)]


def hairs(u0, u1):
    """The mess: the inside of the nose."""
    out = [(box(u0 - 2, u1 + 2, 29, 37), "#c02024")]; r = np.random.default_rng(7)
    for i, x in enumerate(np.arange(u0 + 0.6, u1, 2.3)):
        L = r.uniform(1.4, 3.6); b = r.uniform(0.4, 1.1) * (1 if i % 2 else -1); out.append((arr([(x - 0.42, 36.5), (x - 0.32 + b * 0.5, 36 - L * 0.55), (x + b, 35.8 - L), (x + 0.32 + b * 0.5, 36 - L * 0.5), (x + 0.42, 36.5)]), INK))
    return out


def roots():
    """Its ceiling: long black hairs that grow in from both sides and bend toward the light."""
    out = [(box(70, 115, -25, 25), BLOOD)]; r = np.random.default_rng(21)
    for q in (-1, 1):
        for i, x in enumerate(np.arange(80.5, 107, 4.4)):
            L, b = r.uniform(8.5, 15.5), r.uniform(1.2, 3.4) * (1 if i % 2 else -1); z = 19.9 * q; out.append((stroke(curl([(x, z), (x + 0.25 * b, z - 0.45 * L * q), (x + b, z - L * q)], 3), 1.05, 0.10), INK))
    return out


def hanky():
    """Its floor: a handkerchief."""
    out = [(box(70, 115, -25, 25), BONE)]
    for k, c in ((1.2, BLUE), (3.0, BONE)):
        out.append((box(78 + k, 108 - k, -20 + k, 20 - k), c))
    for i, x in enumerate(np.arange(86.0, 102, 5.0)):
        for z in np.arange(-12.0 + 3.5 * (i % 2), 14, 7.0):
            out.append((oval(x, z, 1.25, 1.25, 7), BLUE))
    return out


def ridges():
    """The arch's ceiling: his palate, and dark left and right of it."""
    return [(box(70, 115, -25, 25), NIGHT), (box(70, 115, -7.9, 7.9), RED)] + [(arr([(x, -7.9), (x + 2.6, 0), (x, 7.9), (x + 1.2, 7.9), (x + 3.8, 0), (x + 1.2, -7.9)]), BLOOD) for x in np.arange(76, 108, 4.2)]


# ================================================================================================= onto the plates
XY, ZY, XZ = (lambda P: P[:, [0, 1]]), (lambda P: P[:, [2, 1]]), (lambda P: P[:, [0, 2]])


def paint(S, tattoo, halves, mids, mf):
    G = S.G; tint = lambda key, g=1.0: (lambda c: S.ink(key, c, g)); tot = [0, 0]  # noqa: E731

    def face(key, sel, flat, shapes, gain=1.0, span=None):
        """Every plate of a material that sel picks gets the drawing; span: nothing outside x0..x1 is touched."""
        for it in S.items(key):
            c, n = mids(it.mesh); k = sel(c, n, it.mesh.P[it.mesh.I])
            if not k.any():
                continue
            m, rest = it.mesh.select(k), it.mesh.select(~k); keep = [rest] if rest.nt else []
            if span:
                a, m = halves(m, span[0]); m, b = halves(m, span[1]) if m is not None else (None, None); keep += [q for q in (a, b) if q is not None and q.nt]
            if m is None or not m.nt:
                continue
            a = m.nt; m, _, b = tattoo(m, np.ones(m.nt, bool), flat, shapes, tint(key, gain)); r = mf.concat(keep + [m]) if keep else m; r.tags = it.mesh.tags; S.swap(it, r); tot[0] += a; tot[1] += b
            if os.environ.get("COST") and b > 150:
                print("      %-6s %4d -> %5d at %s" % (key, a, b, np.round(c[k].mean(0), 1)))

    def flat_ink(key, sel, col, gain=1.0):
        for it in S.items(key):
            c, n = mids(it.mesh); k = sel(c, n, it.mesh.P[it.mesh.I])
            if k.any():
                r = it.mesh.select(k); L = r.C[:, :3].mean(1); r.C[:, :3] = np.float32(tint(key, gain)(col) * (0.6 + 0.4 * np.clip(L / max(float(np.median(L)), 1e-6), 0.5, 1.5))[:, None]); rest = it.mesh.select(~k); m = mf.concat([rest, r]) if rest.nt else r; m.tags = it.mesh.tags; S.swap(it, m)
    # the first one of the two bulkheads of a hold is the forward one
    holes = {t[0]: (t[1], t[2], t[3], t[4]) for t in G["TORN"]}; holes = {x: h for x, h in holes.items()}; aft = tuple(G["AFT"])
    for x0, x1, f in HOLDS:
        walls, cross, ceil, rib, dim = f(); g = {"throat": 0.62}.get(f.__name__, 1.0); a, b = x0 + 0.2, x1 - 0.2; low = lambda c: (c[:, 1] > -6.05) & (c[:, 1] < 17.5)  # noqa: E731
        near = lambda c: (c[:, 0] > a) & (c[:, 0] < b) & (np.abs(c[:, 2]) < 22.3) & low(c)  # noqa: E731
        flat_ink("inner", lambda c, n, T: near(c), rib, dim or 0.9 * g)                             # ribs, beams and bent plates first, the big faces after them
        t0 = tot[1]; over = lambda T: (T[:, :, 0].max(1) > x0 + 0.05) & (T[:, :, 0].min(1) < x1 - 0.05)  # noqa: E731
        for q in (-1, 1):
            face("inner", lambda c, n, T: (np.abs(c[:, 2] - 22 * q) < 0.12) & (n[:, 2] * q < -0.9) & low(c) & over(T), XY, walls, g, span=(x0, x1))
        face("inner", lambda c, n, T: (np.abs(c[:, 1] - 17.2) < 0.08) & (n[:, 1] < -0.9) & (np.abs(c[:, 2]) < 22.1) & over(T), XZ, ceil, g, span=(x0, x1))
        for x, sg in ((x0, 1), (x1, -1)):
            if x == -150.0:
                continue
            h = aft + (1,) if x == 114 else holes[float(x)] + (0,)
            face("inner", lambda c, n, T: (np.abs(c[:, 0] - x - 0.37 * sg) < 0.12) & (n[:, 0] * sg > 0.9) & (np.abs(c[:, 2]) < 22.1) & low(c), ZY, cross(h), g)
        print("    %-8s %5d triangles" % (f.__name__, tot[1] - t0))
    walls, cross, ceil, rib, dim = screw(); t0 = tot[1]; aftroom = lambda c: (c[:, 0] > 114.2) & (c[:, 0] < 164.3) & (c[:, 1] > 5.5) & (c[:, 1] < 17.4) & (np.abs(c[:, 2]) < 23.0)  # noqa: E731
    flat_ink("inner", lambda c, n, T: aftroom(c), rib, dim)
    for q in (-1, 1):
        face("inner", lambda c, n, T: aftroom(c) & (n[:, 2] * q < -0.9) & (np.ptp(T[:, :, 0], axis=1) > 2.0) & (np.ptp(T[:, :, 1], axis=1) > 1.0), XY, walls, span=(114.0, 165.0))
    face("inner", lambda c, n, T: (np.abs(c[:, 1] - 17.2) < 0.08) & (n[:, 1] < -0.9) & (c[:, 0] > 112) & (T[:, :, 0].max(1) > 114.1), XZ, ceil, span=(114.0, 165.0))
    for x, sg, h in ((114.4, 1, aft), (164.0, -1, tuple(G["TRANSOM"]))):
        face("inner", lambda c, n, T: (np.abs(c[:, 0] - x) < 0.12) & (n[:, 0] * sg > 0.9) & (np.abs(c[:, 2]) < 22.6) & (c[:, 1] > 2.5) & (c[:, 1] < 18), ZY, cross(h))
    face("deck", lambda c, n, T: (np.abs(c[:, 1] - 6.0) < 0.05) & (n[:, 1] > 0.9) & (c[:, 0] > 114) & (c[:, 0] < 164.1) & (np.abs(c[:, 2]) < 19.1), XZ, wheel(), 0.8)
    print("    %-8s %5d triangles" % ("screw", tot[1] - t0))
    t0 = tot[1]; tower = lambda c, y0, y1: (c[:, 0] > 78.1) & (c[:, 0] < 107.9) & (np.abs(c[:, 2]) < 19.9) & (c[:, 1] > y0) & (c[:, 1] < y1)  # noqa: E731
    for y0, y1, col in ((17.9, 29.7, NAVY), (29.7, 35.7, RED), (35.7, 41.9, NIGHT)):
        flat_ink("inner", lambda c, n, T: tower(c, y0, y1), col, 0.8)
    art_ = lambda u0, u1: hairs(u0, u1) + drip(u0, u1)  # noqa: E731                      # both rooms at once: some plates run through the floor between them
    for x, sg in ((78.4, 1), (107.6, -1)):
        face("inner", lambda c, n, T: tower(c, 30.0, 42.0) & (np.abs(c[:, 0] - x) < 0.1) & (n[:, 0] * sg > 0.9), ZY, art_(-20.0, 20.0), 0.7)
    for z, sg in ((-19.6, 1), (19.6, -1)):
        face("inner", lambda c, n, T: tower(c, 30.0, 42.0) & (np.abs(c[:, 2] - z) < 0.12) & (n[:, 2] * sg > 0.9), XY, art_(78.0, 108.0), 0.7)
    face("inner", lambda c, n, T: tower(c, 41.5, 41.7) & (n[:, 1] < -0.9), XZ, brain(), 0.6); face("inner", lambda c, n, T: tower(c, 35.5, 35.7) & (n[:, 1] < -0.9), XZ, roots(), 0.75); face("inner", lambda c, n, T: tower(c, 29.5, 29.7) & (n[:, 1] < -0.9), XZ, ridges())
    face("deck", lambda c, n, T: tower(c, 35.95, 36.05) & (n[:, 1] > 0.9), XZ, nerves(), 0.9); face("deck", lambda c, n, T: tower(c, 29.95, 30.05) & (n[:, 1] > 0.9), XZ, hanky(), 0.7)
    print("    %-8s %5d triangles" % ("tower", tot[1] - t0))
    # behind the first lock (-96, -4.6, 13.6): the three middle organ pipes and the box they stand on go dark
    flat_ink("iron", lambda c, n, T: (np.abs(c[:, 0] + 96) < 2.75) & (c[:, 2] > 14.95) & (c[:, 2] < 16.7) & (c[:, 1] > -4.65) & (c[:, 1] < 12.5), "#241c34"); flat_ink("iron", lambda c, n, T: (np.abs(c[:, 0] + 96) < 14.6) & (c[:, 2] > 14.4) & (c[:, 2] < 17.2) & (c[:, 1] > -6.05) & (c[:, 1] < -4.55), "#241c34")
    print("  rooms: %d -> %d triangles" % tuple(tot))

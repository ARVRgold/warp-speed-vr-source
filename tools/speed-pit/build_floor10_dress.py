"""build_floor10_dress - the small stories of floor 10, room by room, and the parts that move or go dark."""
import math

import numpy as np

import build_floor10_things as th
import build_floor9_parts as pt
import build_floor5_life as life
import build_floor10_home as hm
import build_floor10_toys as ty

from build_floor10_things import CREAM, FIVE, GOLD, GRAB, MINT, ORANGE, PINK, RED, SKYB, UP3, VIOLET, WEAK, fan  # noqa: F401
from pitkit import frame, mf, octa, rgb, rod, unit  # noqa: F401

NET = -20.0      # as in build_floor10.py


def fishes(k, x, y, z):
    """Small fish behind the glass of the small tank."""
    for i, (a, b, c) in enumerate(((-0.2, 0.05, "#ff8a2a"), (0.1, 0.14, "#ffe14a"), (0.24, -0.04, "#ff5fae"))):
        k.glow(fan([(x, y + b, z + a - 0.04), (x, y + b + 0.022, z + a), (x, y + b, z + a + 0.04), (x, y + b - 0.022, z + a)], (1, 0, 0)), c); k.glow(fan([(x, y + b, z + a + 0.035), (x, y + b + 0.022, z + a + 0.065), (x, y + b - 0.022, z + a + 0.065)], (1, 0, 0)), c)


def drumhead(k, u, y, v, r):
    """The sign of the band on the big drum."""
    ty.round_card(k, "kick10", (u, y, v), (0, 0, -1), 0.90 * r)


# =============================================================================================== 03: the ground that slides by, and the docks
def boards(k, tone):
    """60 x 80 m of garage floor; its pattern ends as it begins."""
    for a in np.arange(-30, 30, 7.5):
        for b in range(-40, 40, 16):
            P = np.array([(a, 0, b), (a + 7.5, 0, b), (a + 7.5, 0, b + 16), (a, 0, b + 16)], float); k.B("fboards", mf.Mesh(P, np.array([[0, 2, 1], [0, 3, 2]]), np.tile(UP3, (4, 1)), P[:, [2, 0]]), rgb(tone))


def strip(k, i, x, z, y):
    """60 m of floor under the cable car, one of three."""
    with k.here(x, z, 0, y):
        boards(k, "#cc6a3c"); p = ty.Moving(k, 56.0, 0.8); q = ty.Moving(k, 1.0, 1.0)
        if i == 0:                                                           # a desert of cheese: somebody left half of it
            with p.at(2.286 + 0.0, 0, 1.036 - 0.05), p.at(0, 0, 0):
                hm.pizza(p)
            for a, b, r in ((-15, 6, 2.6), (-7, -13, 2.4), (13, -9, 2.7), (17, 8, 2.4), (4, 16, 2.5), (-18, -8, 2.2)):
                q.P(mf.lathe([(r, 0), (r * 1.02, 0.5), (r * 0.86, 0.75), (0, 0.55)], 12).move(a, 2.9, b), "#e8443a"); q.P(mf.torus(r * 0.9, 0.22, 12, 4).move(a, 3.5, b), "#ff7a4a")
            for a, b in ((-3, 6), (9, 3), (-11, 0), (6, -18)):
                q.P(mf.torus(1.1, 0.5, 10, 5).move(a, 3.2, b), "#4a3a8a")
            q.P(rod((9, 2.8, -4), (10.5, 13.0, -4.5), 0.16), "#ffd8a0"); q.P(mf.sphere(1.2, 8, 6).move(10.2, 11.2, -4.4), "#6ad04a"); k.glow(fan([(10.35, 12.9, -4.5), (10.05, 10.9, -4.4), (14.2, 11.6, -5.4)], (0, 0, 1)), PINK)
            for a, b, c in ((-20, 18, 1.2), (20, -18, 1.0), (22, 16, 1.3)):
                q.P(mf.sphere(c, 7, 5).move(a, 2.8 + c * 0.5, b), "#ffd98a")
        elif i == 1:                                                         # who sleeps there must not wake up
            cat(k, q, 0.0, 13.0)
            q.P(mf.lathe([(4.6, 0), (5.4, 2.6), (5.0, 2.7), (4.4, 1.2), (0, 1.1)], 16).move(-19, 0, -14), "#4aa8ff"); q.P(mf.lathe([(4.6, 1.9), (0, 2.2)], 14).move(-19, 0, -14), "#fff4e8"); [q.P(mf.sphere(0.55, 6, 4).move(-12 + 2.4 * a, 0.4, -18 + 1.3 * b), "#e8a04a") for a, b in ((0, 0), (1, 1), (1.4, -0.6), (2.6, 0.4))]
        else:                                                                # shoes, as big as buses, and what fell out of pockets
            for a, b, e, r in ((0.10, 0.20, 70, 0.0), (-0.22, -0.20, 110, 0.0)):
                hm.shoe(p, a, 0.0, b, e, "#ff4a5a" if not r else "#4a8aff", GOLD)
            q.P(mf.tube(mf.catmull_rom(np.array([(-24, 2, 18), (-17, 2.2, 19), (-12, 2, 22), (-11, 1.8, 28)], float), 5), 2.2, 9), "#7dffd0"); q.P(mf.tube(np.array([(-26.4, 2, 17.8), (-24, 2, 18)]), 2.5, 9), "#fff0dc")
            for a, b, c in ((20, -20, GOLD), (23, -17, "#e88a4a"), (-24, -22, "#d8d8f0"), (17, 24, GOLD)):
                q.P(mf.cylinder(1.35, 0.24, 16).move(a, 0, b), c); q.P(mf.torus(1.08, 0.07, 14, 4).move(a, 0.25, b), "#fff0b0")
            for a, b, e, c in ((21, 4, 25, "#ffb42a"), (-22, 0, -30, "#5ac8ff")):
                with q.at(a, 0, b, e):
                    q.P(mf.box(5.6, 0.86, 3.6), c); q.glow(mf.box(4.6, 0.02, 2.0).move(0, 0.87, -0.3), "#fff0dc", 0.0); [q.P(mf.cylinder(0.42, 0.05, 10).move(s, 0.88, -0.1), "#3a2458") for s in (-1, 1)]
        q.P(mf.tube(mf.catmull_rom(np.array([(-30, 0.4, -31), (-14, 0.4, -29), (2, 0.4, -33), (16, 0.4, -29), (30, 0.4, -31)], float), 5), 0.42, 6), "#ff4a6a")


def cat(k, q, x, z):
    """Asleep on its cushion, 24 m from ear to tail."""
    O, C, D = "#ff9a4a", "#fff0dc", "#d8682a"
    T = lambda m, c: ty.toon(k, m, c)                                                                                                                   # noqa: E731
    with k.here(x, z, 0, 0):
        T(mf.lathe([(12.6, 0), (14.0, 1.0), (13.6, 2.4), (11.5, 2.9), (0, 2.2)], 22), "#5a6ae0"); T(mf.torus(13.7, 0.34, 24, 4).move(0, 1.4, 0), GOLD); A = np.radians(np.linspace(-60, 200, 13)); R = np.array([2.2, 3.6, 4.4, 4.8, 5.0, 5.0, 4.9, 4.7, 4.4, 4.0, 3.6, 3.2, 2.8]) * 0.86; P = np.stack([6.0 * np.sin(A), 2.4 + R * 0.80, 5.4 * np.cos(A)], 1)
        ring = []
        for i in range(len(P)):                                              # its body, a fat ring that does not close
            t = unit(P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]); u = unit(np.cross(UP3, t)); ring.append([P[i] + (u * math.cos(b) + UP3 * 0.86 * math.sin(b)) * R[i] for b in np.arange(10) * math.pi / 5])
        T(_loft(ring), O)
        for i in (3, 5, 7, 9):                                               # stripes
            t = unit(P[i + 1] - P[i - 1]); u = unit(np.cross(UP3, t)); T(mf.tube(np.array([P[i] + (u * math.cos(b) + UP3 * 0.86 * math.sin(b)) * R[i] * 1.01 for b in np.linspace(0.35, 2.8, 7)]), 0.42, 4), D)
        h = np.array([-5.4, 5.6, -6.6]); T(mf.sphere(4.3, 12, 9).scale(1.12, 0.92, 1.0).move(*h), O); [T(mf.lathe([(1.7, 0), (0.0, 3.0)], 5).rotate(z=-24 * s, x=-8).move(h[0] + s * 2.9, h[1] + 2.5, h[2] + 0.4), O) for s in (-1, 1)]; [T(mf.lathe([(1.0, 0), (0.0, 1.9)], 4).rotate(z=-24 * s, x=-14).move(h[0] + s * 2.8, h[1] + 3.0, h[2] - 0.4), "#ffb0c0") for s in (-1, 1)]
        k.quad(k.sheet_of["dog10"], h + np.array([0, 1.62, -4.02]), (0, 0.44, -1), 6.6, 3.3, (0, 1, 0.4), k.cells_["dog10"], np.ones(3) * 0.95); [T(mf.sphere(1.7, 8, 6).scale(1.0, 0.75, 1.5).move(h[0] + a, 2.9, h[2] - 3.4 + b), C) for a, b in ((-2.2, 0.0), (1.9, -0.3))]
        T(mf.tube(mf.catmull_rom(np.array([(6.6, 3.4, -3.4), (4.0, 3.2, -7.8), (-1.0, 3.2, -10.2), (-6.0, 3.3, -11.2), (-9.6, 3.5, -10.2)], float), 5), 1.25, 8), O); T(mf.sphere(1.5, 8, 6).move(-10.0, 3.6, -9.9), C)
        for a, b, r in ((0.2, 12.4, 0.5), (1.8, 14.2, 0.75), (4.0, 16.6, 1.05)):      # what it breathes: three rings
            k.glow(mf.torus(r, r * 0.22, 9, 4).rotate(x=70).move(h[0] + a, b, h[2] - 1.0), "#c8d8ff", 0.9)


def _loft(ring):
    """Rings of points as one closed skin."""
    n, m = len(ring), len(ring[0]); P = np.array(ring, float).reshape(-1, 3); I = [q for i in range(n - 1) for j in range(m) for a, b, c, d in [(i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j)] for q in ((a, b, c), (a, c, d))]
    for i, o in ((0, 1), (n - 1, 0)):
        P = np.concatenate([P, np.mean(ring[i], 0)[None]]); c = len(P) - 1; I += [((i * m + (j + 1) % m, i * m + j, c) if o else (i * m + j, i * m + (j + 1) % m, c)) for j in range(m)]
    I = np.array(I); T = P[I]; f = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); mid = np.array([np.mean(ring[min(int(i // (2 * m)), n - 1)], 0) for i in range(len(I))]); I = I[:, ::-1] if (f * (T.mean(1) - mid)).sum() < 0 else I; f = f if I is None else np.cross(P[I[:, 1]] - P[I[:, 0]], P[I[:, 2]] - P[I[:, 0]]); N = np.zeros_like(P); np.add.at(N, I.ravel(), np.repeat(f, 3, 0)); return mf.Mesh(P, I, N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9), P[:, [0, 2]] * 0.2)


def dock(k, a, b, y):
    """A landing: planks, two clothespins that hold the cable, a lamp."""
    with k.here(0, 0, 0, y):
        k.mass(a, -0.5, 97, b, 0.0, 103, ("wood10", "#a86a4a"), ("wood10", "#ffc07a"), solid=False, step=2.0, under=True); m = (a + b) / 2; e = 1 if m > -42 else -1
        for z in (96.5, 103.5):
            [k.P(mf.box(0.62, 21.4, 0.55).rotate(x=s * 1.4).move(m + e * 3.4, -14.0, z + s * 0.42), "#ffc890") for s in (-1, 1)]; k.T("steel", mf.torus(0.62, 0.13, 10, 5).rotate(z=90).move(m + e * 3.4, 3.6, z), ty.STEEL); k.P(mf.box(0.30, 13.6, 0.30).rotate(x=0).move(m - e * 3.0, -14.0, z), "#ffd8a0")
            th.bulbs(k, [(m + e * 3.4, 5.6, z), (m, 4.5, z), (m - e * 4.6, 5.2, z)], FIVE, r=0.20, n=6); k.P(mf.box(9.4, 0.14, 0.14).move(m, 1.0, z), "#ffd8a0"); [k.P(mf.box(0.14, 1.0, 0.14).move(m - 4.4 + 2.2 * i, 0, z), "#ffd8a0") for i in range(5)]
        k.P(mf.box(0.5, 0.5, 8.2).move(m + e * 3.4, 5.0, 100), "#ffc890")


def spotlight(k, x, y, z, i):
    """One of eight pools of light on the table."""
    c = ("#ffb45a", "#ff9a7a", "#ffd08a")[i % 3]
    with k.here(x, z, 0, y):
        pt.pool(k, 0, 0, 7.0, c, 0.5, 0.06); k.light_beam((0, 26, 0), (0, 0, 0), 1.2, 6.5, c, 0.20, 0.03)


def garland(k, i, cx, cz, y):
    with k.here(cx, cz, 0, y):
        a = -36 + 18 * i; th.bulbs(k, [(a, 26, 44), (a * 0.9, 15 + 1.5 * (i % 2), 14), (a * 0.9, 14 + 1.5 * (i % 2), -14), (a, 24, -46)], [FIVE[i]], r=0.55, n=18)
        pt.pool(k, (-32.0, -17.0, 0.0, 17.0, 32.0)[i], (-1.0, -10.0, -12.0, -10.0, -1.0)[i], 9.0, FIVE[i], 0.42, 0.075); pt.pool(k, a * 0.9, 18.0 - 3 * (i % 2), 11.0, FIVE[i], 0.34, 0.11)      # its color on the table


PAPER_ = "#fff0dc"


# =============================================================================================== 01b the floor in front of the amplifier
def d01(k, key):
    pass


def d01b(k, key):
    pt.pool(k, 1.0, 34, 15, "#ffb04a", 0.30, 0.03); [k.quad("decal", (1.9, 0.02, z), UP3, 6.0, 3.0, (1, 0, 0), k.decals["chalk10:0"]) for z in (23.0, 32.6, 43.4)]
    for q, x, z, w, e in (("chalk10:1", -4.8, 48.4, 1.9, 10), ("chalk10:2", 4.7, 49.0, 2.0, -12), ("chalk10:3", 7.4, 48.2, 1.8, 8), ("chalk10:2", -11.0, 19.4, 2.2, 30)):
        k.quad("decal", (x, 0.02, z), UP3, w, w, (0, 0, 1), k.decals[q], None, e)
    ty.jack(k, 16.6, 45.6, 205, color="#ff4a6a", cable=[(20.6, 0.5, 51.6), (26, 0.4, 55), (34, 0.4, 52), (46, 0.4, 60)]); ty.stick(k, (20.7, 0.42, 14), (20.5, 0.42, 37), solid=False); ty.stick(k, (22.8, 0.42, 20), (18.9 + 2.2, 1.2, 42), solid=False)
    th.tube(k, [(-21.2, 0.4, 8), (-20.7, 0.4, 20), (-22.0, 0.4, 32), (-20.8, 0.4, 44), (-22, 0.4, 58), (-30, 0.4, 70)], 0.38, "#3ae0d0", 7)
    ty.cassette(k, -15.4, 51.6, 172, tint="#c86aff", up=True); ty.battery(k, 17.8, 19.0, 12, color="#3ae08a"); ty.die(k, 15.9, 50.6, 24); ty.die(k, 17.4, 51.8, 60, color="#ff5fae", dot="#fff0dc", n=(6, 1, 4))
    [ty.match(k, x, z, h=h, color=c) for x, z, h, c in ((-5.2, 52.4, 3.2, "#ffc45a"), (5.2, 52.4, 3.2, "#ffc45a"), (18.4, 29.6, 3.0, "#ff8a5a"), (-17.6, 16.6, 3.0, "#ff8a5a"), (-18.6, 43.0, 3.4, "#ffb04a"))]
    for i, (x, z, r) in enumerate(((-15.6, 18.8, 0.62), (17.9, 24.4, 0.7), (18.6, 40.4, 0.55), (-18.4, 47.2, 0.7), (-9.0, 52.4, 0.55), (10.4, 52.2, 0.6))):
        ty.popcorn(k, x, z, r=r, seed=i)
    th.pick(k, 3.4, 20.6, 30, color=PINK); th.pick(k, -9.6, 21.8, 200, color="#5ac8ff"); th.pick(k, 9.0, 47.0, 110, color="#ffd21e"); th.screw(k, 15.6, 22.0, 70); ty.cap(k, -2.6, 25.6, color="#3ae08a"); ty.cap(k, 17.0, 34.4, color=PINK)


# =============================================================================================== 02 pedal town
def d02(k, key):
    x0, x1, z0, z1 = -22, 22, 54.5, 114.5
    P = ((12.5, 72.0, 0), (-12.5, 74.5, 1), (13.0, 98.0, 2), (0.5, 86.5, 3)); t = math.atan2(2.05, 7.6); lit = ("#ffd070", "#ff9ac8", "#8af0ff", "#ffe8a0")
    for x, z, i in P:
        with k.here(x, z):
            k.quad("decal", (0, 0.35 + 2.05 * 0.46, -5.5 + 7.6 * 0.46), (0, math.cos(t), -math.sin(t)), 5.6, 5.6, (0, math.sin(t), math.cos(t)), k.decals["ic10:%d" % i], None, 0.0, 0.03)
            ty.pane(k, (-1.9, 0, 5.52), (0, 0, 1), 1.05, 1.6, lit[i], arch=True, bar=False); [ty.pane(k, (a, 0.75, 5.52), (0, 0, 1), 0.72, 0.8, lit[(i + j) % 4]) for j, a in enumerate((-0.2, 1.2, 2.6))]
            for s in (-1, 1):
                ty.pane(k, (s * 4.0, 0.8, 4.4), (s, 0, 0), 0.8, 0.85, lit[(i + 1) % 4]); ty.pane(k, (s * 4.0, 0.0, 2.7), (s, 0, 0), 0.95, 1.45, lit[i], arch=True, bar=False); ty.pane(k, (s * 4.0, 0.55, 0.6), (s, 0, 0), 0.6, 0.6, lit[(i + 2) % 4]); k.lamp((s * 5.0, 1.4, 3.2), lit[i], 7.0, 6.0); pt.soft(k, s * 5.3, 3.2, 90, 3.0, 5.0, lit[i], 0.34, 0.04)
            th.knob(k, -2.9, 4.5, y=2.4, r=0.62, h=0.55, color="#2a1f4a", solid=False, turn=30 + 50 * i); [k.T("steel", mf.cylinder(0.20, 0.06, 8).move(a, 2.41, b), ty.STEEL) for a in (-3.7, 3.7) for b in (2.4, 5.2)]
            k.halo((0, 2.8, 3.7), 2.2, ("#ff8a2a", "#3ae08a", "#4aa8ff", "#c86aff")[i], 0.20)
    ty.scarf(k, [(0, 59.0), (0.4, 66), (-0.6, 73), (-3.2, 79), (-6.0, 85), (-6.4, 92), (-3.6, 97.6), (-1.6, 99.6)], 3.6, ("#ffb42a", "#fff0dc", "#ff7a3a", "#fff0dc"))      # the main street: a scarf
    J = lambda x, z, y, yaw, c: ty.jack(k, x, z, yaw, y, s=0.95, color=c)                                                                               # noqa: E731
    for i, (Q, n0, n1) in enumerate((                                        # cables: roads over the roofs
            ([(5.4, 1.1, 75.5), (2.4, 4.6, 76.6), (-1.0, 6.6, 77.4), (-4.4, 4.4, 78.0), (-5.6, 1.1, 78.2)], 90, 270), ([(-19.4, 1.1, 78.2), (-22.4, 4.0, 80), (-21, 6.8, 86), (-12, 7.2, 91), (-7.0, 4.0, 90.6), (-6.4, 1.1, 90.2)], 90, 90),
            ([(7.4, 1.1, 90.2), (8.6, 4.2, 91), (8.4, 6.4, 95), (6.6, 4.4, 100.4), (6.2, 1.1, 101.7)], 270, 90), ([(20.0, 1.1, 101.7), (23.4, 3.6, 103), (25.0, 4.6, 110), (27, 1.0, 122), (22, 0.6, 140)], 270, None), ([(19.4, 1.1, 75.7), (23.4, 4.0, 74), (26, 4.6, 66), (34, 0.8, 52), (52, 0.6, 40)], 270, None))):
        c = FIVE[i]; k.P(mf.tube(mf.catmull_rom(np.array(Q, float), 6), 0.27, 7), c); J(Q[0][0], Q[0][2], 1.1, n0, c); n1 is not None and J(Q[-1][0], Q[-1][2], 1.1, n1, c)
    for x, z, c in ((-8.6, 61.4, "#ffc45a"), (8.6, 61.4, "#ffc45a"), (6.4, 83.4, "#ff9a5a"), (-16.0, 92.4, "#ffd21e"), (-14.6, 107.4, "#ffd21e"), (19.6, 90.8, "#7ad8ff"), (17.0, 109.2, "#ffc45a"), (-20.4, 65.6, "#ff9a5a"), (-20.4, 72.2, "#ff9a5a")):
        ty.match(k, x, z, color=c, power=16.0)
    k.P(mf.tube(np.array([(-20.4, 2.75, 65.6), (-20.4, 2.45, 68.9), (-20.4, 2.75, 72.2)]), 0.035, 4), "#fff0dc"); [k.quad(k.sheet_of["sock10:%d" % (i % 3)], (-20.4, 1.98, 66.7 + 1.45 * i), (1, 0, 0), 1.15, 1.15, (0, 1, 0), k.cells_["sock10:%d" % (i % 3)]) for i in range(4)]
    for i in range(5):                                                       # the way out: arrows up the long pedal
        s = 0.12 + 0.19 * i; q = math.atan2(6.0, 16.0); ty.arrow(k, -1.5 - 16.0 * s, 100, 270, 1.5, y=6.0 * s + 0.05, pitch=-math.degrees(q))
    [k.glow(mf.box(16.8, 0.10, 0.12).rotate(z=-math.degrees(math.atan2(6.0, 16.0))).move(-9.5, 3.02, 100 + e * 3.42), "#ffd21e", 1.1) for e in (-1, 1)]; k.lamp((-8, 5.4, 100), "#ffd98a", 22.0, 13.0)
    with k.here(17.4, 111.4):                                                # a table for two
        k.P(mf.lathe([(0.55, 0), (0.42, 0.9)], 10), "#e8a860"); ty.cap(k, 0, 0, 0.9, 0.95, RED); ty.die(k, -1.6, 0.3, 20, s=0.75); ty.die(k, 1.5, -0.5, 50, s=0.75, color="#5ac8ff", dot="#fff0dc", n=(4, 6, 1)); k.block((0, 0.55, 0), (1.0, 1.1, 1.0), "wood table"); ty.marble(k, 0.2, 0.1, 1.15, 0.16, "#ffd070", 4.0, 5.0, False)
    g = np.random.default_rng(4); ok = lambda x, z: not (abs(x) < 4.5 and z < 58 or x < -15 and 94 < z < 106 or x > 16.4 and z > 108)                    # noqa: E731
    for i in range(64):
        s = i % 4; x, z = ((x0 + g.uniform(0.3, 1.5), g.uniform(z0, z1)), (x1 - g.uniform(0.3, 1.5), g.uniform(z0, z1)), (g.uniform(x0, x1), z1 - g.uniform(0.3, 1.6)), (g.uniform(x0, x1), z0 + g.uniform(0.2, 0.9)))[s]
        ok(x, z) and ty.tuft(k, x, z, 0, g.uniform(1.0, 2.0) if s < 3 else g.uniform(0.7, 1.1), ("#ff5aa8", "#ff7ac0", "#d83a90")[i % 3], i)
    k.far(key); [ty.tuft(k, x, z, 0.6, g.uniform(1.6, 3.0), ("#ff5aa8", "#e84a9a", "#c83a88")[i % 3], 100 + i, 4) for i, (x, z) in enumerate((s * g.uniform(23, 31), g.uniform(50, 118)) for s in (-1, 1) for _ in range(34)) if not (x < 0 and 92 < z < 108)]; [ty.tuft(k, g.uniform(-24, 24), g.uniform(115.5, 122), 0.6, g.uniform(1.6, 3.0), "#e84a9a", 200 + i, 4) for i in range(18)]; k.into(key)


# =============================================================================================== 03 the cable car: a fish tin
def d03(k, key):
    x0, x1 = -50.0, -35.0
    for s, z in ((1, 97.0), (-1, 103.0)):                                    # colored wool and lights along both rims
        th.bulbs(k, [(x0 + 0.6, 3.9, z), (x0 + 2.2, 3.5, z), (-42.5, 2.95, z), (x1 - 2.2, 3.5, z), (x1 - 0.6, 3.9, z)], FIVE, r=0.17, n=8); [k.T("steel", rod((x, 0.9, z), (x, 3.9, z), 0.06), ty.STEEL) for x in (x0 + 0.6, x1 - 0.6)]
        [k.quad(k.sheet_of["fish10"], (x, 0.48, z + s * 0.125), (0, 0, s), 1.05, 0.70, (0, 1, 0), k.cells_["fish10"]) for x in (-47.4, -42.5, -37.6)]
    ty.spool(k, -45.4, 102.05, color="#ff5fae"); ty.spool(k, -39.5, 97.95, color="#3ae0d0"); k.lamp((-42.5, 3.0, 100), "#ffd08a", 16.0, 9.0); k.lamp((-26, 3.2, 100), "#ffc070", 10.0, 8.0); k.lamp((-58.5, 3.2, 100), "#ffc070", 10.0, 8.0)
    for x in (-24.6, -60.6):                                                 # the landings: a bench of a match box, a lamp
        th.matchbox(k, x + (1.6 if x > -40 else -0.4), 102.5, 0, w=2.6, h=0.55, d=0.9, tint="#5a8aff") if x < -40 else None


# =============================================================================================== 04 the sea with a filter
def duck(k, x, y, z, yaw=0.0):
    """A rubber duck; to a mouse it is a ship."""
    T = lambda m, c: ty.toon(k, m, c)                                                                                                                   # noqa: E731
    with k.here(x, z, yaw, y):
        T(mf.sphere(2.6, 14, 9).scale(0.92, 0.70, 1.25).move(0, 1.0, 0), "#ffd21e"); T(mf.sphere(1.65, 12, 8).move(0, 3.6, 1.9), "#ffd83a"); T(mf.lathe([(1.0, 0), (0.0, 2.3)], 7).rotate(x=-58).scale(1.2, 1, 1).move(0, 1.7, -2.4), "#ffd21e"); [T(mf.sphere(1.25, 9, 6).scale(0.42, 0.75, 1.3).rotate(x=-14).move(s * 2.35, 1.5, -0.4), "#ffbe1a") for s in (-1, 1)]
        T(mf.sphere(0.8, 9, 6).scale(1.15, 0.42, 1.2).move(0, 3.3, 3.5), "#ff7a2a"); [k.glow(mf.disc(0.30, 10).rotate(x=90).rotate(y=s * 32).move(s * 0.86, 4.05, 3.36), "#2a1a4a") for s in (-1, 1)]; [k.glow(mf.disc(0.10, 6).rotate(x=90).rotate(y=s * 32).move(s * 0.84, 4.16, 3.44), "#ffffff") for s in (-1, 1)]


def d04(k, key):
    x0, z0, x1, z1 = -93.0, 80.0, -63.0, 120.0; D = -20.4
    for x in (x0 - 0.35, x1 + 0.35):
        [k.mass(x - 0.35, D, z - 0.35, x + 0.35, 5.6, z + 0.35, ("tin", "#2a4a9a"), solid=False, step=3.0) for z in (z0 - 0.35, z1 + 0.35)]; k.mass(x - 0.35, D - 0.6, z0, x + 0.35, D + 0.7, z1, ("tin", "#2a4a9a"), solid=False, step=3.0)
    [k.mass(x0, D - 0.6, z - 0.35, x1, D + 0.7, z + 0.35, ("tin", "#2a4a9a"), solid=False, step=3.0) for z in (z0 - 0.35, z1 + 0.35)]
    for a, b in (((x0 - 0.2, z0), (x0 - 0.2, z1)), ((x1 + 0.2, z1), (x1 + 0.2, z0)), ((x1, z0 - 0.2), (x0, z0 - 0.2)), ((x0, z1 + 0.2), (x1, z1 + 0.2))):
        ty.sheen(k, a, b, D + 1, 4.6)
    with k.here(-67.2, 115.6, 215, D):                                       # a castle for fish
        W, R = ("plaster10", "#ffb070"), "#c84a9a"
        for u, v, r, h in ((-2.2, 0, 1.9, 8.0), (2.6, 0.4, 1.6, 11.0), (0.4, 1.8, 1.4, 5.4)):
            th.wall(k, r, h, W, u, 0, v, seg=12, step=2.0, solid=False); k.P(mf.lathe([(r * 1.32, -0.2), (r * 1.25, 0.1), (0.0, r * 2.2)], 12).move(u, h, v), R); k.block((u, h / 2, v), (1.6 * r, h, 1.6 * r), "stone castle"); k.P(mf.torus(r * 1.02, 0.14, 12, 4).move(u, h * 0.62, v), "#ffe0b0"); [ty.pane(k, (u + r * 0.99 * math.sin(a), h * 0.72, v - r * 0.99 * math.cos(a)), (math.sin(a), 0, -math.cos(a)), 0.55, 0.95, "#ffe27a", arch=True, bar=False) for a in (-0.7, 0.35)]; k.glow(fan([(u, h + r * 2.2, v), (u, h + r * 2.2 + 1.3, v), (u - 1.4, h + r * 2.2 + 0.9, v)], (0, 0, 1)), GOLD)
        k.mass(-1.4, 0, -1.0, 2.0, 4.2, 0.6, W, ("plaster10", "#ffd0a0"), solid=True, name="stone castle", step=1.6); ty.pane(k, (0.3, 0.0, -1.03), (0, 0, -1), 1.7, 2.9, "#ffd05a", arch=True, bar=False); k.lamp((0.3, 2.0, -3.0), "#ffc060", 40.0, 12.0)
    with k.here(-89.4, 84.0, 40, D):                                         # the chest that opens by itself
        k.P(mf.box(4.2, 1.7, 2.6), "#b8642a"); [k.P(mf.box(0.36, 1.76, 2.66).move(a, 0, 0), GOLD) for a in (-1.5, 1.5)]; k.P(mf.box(4.2, 0.5, 2.6).rotate(x=-52).move(0, 1.9, -1.5), "#c8743a"); [k.P(mf.box(0.36, 0.56, 2.66).rotate(x=-52).move(a, 1.9, -1.5), GOLD) for a in (-1.5, 1.5)]; k.glow(mf.box(3.8, 0.1, 2.2).move(0, 1.66, 0), "#ffe27a", 1.2); [k.P(mf.cylinder(0.42, 0.10, 9).rotate(x=20 * (i % 3), z=17 * i).move(-1.4 + 0.55 * i, 1.8 + 0.1 * (i % 2), 0.3 * (i % 3) - 0.3), "#ffd84a") for i in range(6)]; k.lamp((0, 3.2, 0.6), "#ffd860", 60.0, 13.0); k.halo((0, 2.4, 0), 3.4, "#ffe27a", 0.30); k.block((0, 0.9, 0), (4.2, 1.8, 2.6), "wood chest"); life.bubbles(k, 0, 0, 2.2, 17.0, 16, 3, 0.22, 0.9)
    life.lamp(k, -71.4, D + 5.4, 85.0, "#ffb84a", 90.0, 15.0, 2.4); k.T("iron", mf.tube(np.array([(-69.6, D, 83.6), (-69.6, D + 6.0, 83.6), (-70.4, D + 7.0, 84.2), (-71.4, D + 6.4, 85.0)]), 0.18, 6), "#5a4a8a"); k.block((-69.6, D + 3, 83.6), (0.5, 6, 0.5), "metal lantern")
    life.lamp(k, -90.6, D + 5.0, 111.6, "#ff8a5a", 80.0, 14.0, 2.2); k.T("iron", rod((-91.8, D + 6.0, 112.2), (-90.6, D + 5.9, 111.6), 0.16), "#5a4a8a"); ty.marble(k, -76.0, 118.0, D, 0.8, "#ff7ac0", 50.0, 11.0); ty.marble(k, -91.6, 94.6, D, 0.7, "#7dffd0", 45.0, 11.0); ty.marble(k, -64.6, 92.2, D, 0.75, "#ffd070", 45.0, 11.0)
    C = ("#3ae08a", "#ff7ac0", "#7a6aff", "#2ac0a8", "#ffb42a")
    for i, (x, z, h) in enumerate(((-65, 82, 11), (-66.4, 88, 7), (-75, 81.4, 9), (-82, 82, 12), (-91.6, 88.6, 9), (-92, 99.6, 13), (-91.8, 105.6, 8), (-91.4, 117.6, 12), (-84.4, 118.6, 9), (-73.6, 118.8, 11), (-64.6, 109.4, 12), (-64.4, 103, 7), (-64.6, 97.4, 9))):
        ty.ribbon(k, x, z, D, h, C[i % 5], i)
    for i, (x, z, r) in enumerate(((-70.6, 98.6, 1.5), (-82.4, 108.4, 1.3), (-80.0, 87.0, 1.2), (-86.6, 96.4, 1.1))):
        k.P(mf.icosphere(r, 1).scale(1.1, 0.72, 0.95).rotate(y=50 * i).move(x, D + r * 0.45, z), ("#8a6ad8", "#5a8ae8", "#d86aa8", "#5ab0a8")[i]); k.block((x, D + r * 0.5, z), (1.6 * r, r, 1.4 * r), "stone pebble")
    for x, z, r in ((-71, 91, 2.4), (-84, 100, 2.8), (-77, 111, 2.2)):       # light falls in through the lid
        k.light_beam((x + 4, 4, z + 3), (x, D, z), r * 0.6, r * 1.5, "#d8fff0", 0.22, 0.04); pt.pool(k, x, z, r * 1.7, "#a8fff0", 0.30, D + 0.05)
    for x in (-84.0, -74.0):                                                 # the lamp of the tank, over the water
        k.P(mf.box(1.5, 0.7, 40.6).move(x, 8.4, 100), "#3a5ad0"); k.glow(mf.box(1.0, 0.2, 38.6).move(x, 8.2, 100), "#c0fff0", 0.98); [k.lamp((x, 6.4, z), "#c8fff0", 34.0, 15.0) for z in (88, 100, 112)]
    [k.P(mf.box(30.8, 0.8, 0.9).move(-78, 9.0, z), "#3a5ad0") for z in (84.0, 116.0)]
    duck(k, -84.6, -0.9, 95.6, 60)
    S = -0.6; P, I = [], []                                                  # the surface: a clear skin and bright strokes that say water
    m = mf.quad((x0, S, z0), (x0, S, z1), (x1, S, z1), (x1, S, z0)); m.C[:] = np.float32((*rgb("#4ae0e0"), 0.20)); k.beams.append(m); g = np.random.default_rng(9)
    for _ in range(90):
        x, z, l, b = g.uniform(x0 + 2, x1 - 2), g.uniform(z0 + 2, z1 - 2), g.uniform(0.8, 2.6), g.uniform(-0.35, 0.35); t = np.linspace(-1, 1, 5); u = np.stack([t * l + x, np.full(5, S + 0.03), z + b * (1 - t * t) + 0.12 * np.sin(t * 2)], 1); w = (0.075 * (1 - np.abs(t) ** 2.2))[:, None] * np.array([0, 0, 1.0])
        if (x < -72.5 or not 92.0 < z < 108.0) and not (z > 112.5 and -94 < x < -80):
            Q = np.concatenate([u - w, u + w]); m = mf.Mesh(Q, np.array([q for i in range(4) for q in ((i, i + 1, i + 6), (i, i + 6, i + 5))]), np.tile(UP3, (10, 1)), np.zeros((10, 2))); m.C[:, :3] = np.float32(rgb("#8af4f0")); k.B("glow", m)
    k.lamp((-66.5, 3.0, 100), "#ffc88a", 22.0, 10.0); k.lamp((-87, 3.0, 116.6), "#ffc88a", 18.0, 9.0); [k.lamp((x, -9.0, z), "#7ae8f0", 60.0, 18.0) for x, z in ((-72, 90), (-84, 92), (-84, 108), (-72, 110))]
    for i, (x, y, z) in enumerate(((-68, -3.4, 84.5), (-90, -7, 96), (-70, -13, 118), (-89.6, -4.4, 110))):
        with k.here(x, z, 40 * i, y, scale=4.2):
            fishes(k, 0, 0, 0)


# =============================================================================================== 05 the shelf
def d05(k, key):
    x0, z0, x1, z1 = -93.5, 120.5, -80.5, 200.5
    for i, z in enumerate(np.linspace(124, 197, 13)):                        # pencils as posts, wool as a rail
        th.pencil(k, (x1 - 0.32, 0.0, z), (x1 - 0.32, 3.4, z), 0.17, (GOLD, PINK, "#5ac8ff", "#3ae08a")[i % 4])
    for y, c in ((1.15, "#ff5fae"), (2.05, "#ffd21e")):
        k.P(mf.tube(np.array([(x1 - 0.32 + (0.16 if i % 2 else -0.16), y - (0.0 if i % 2 == 0 else 0.18), z) for i, z in enumerate(np.linspace(124, 197, 25))]), 0.075, 5), c)
    th.bulbs(k, [(x1 - 0.32, 3.3 - (0.0 if i % 2 == 0 else 0.7), z) for i, z in enumerate(np.linspace(124, 197, 25))], FIVE, r=0.17, n=34, halo=0.4)
    for i in range(6):                                                       # over each place its light, and what the wall tells between them
        z = 131.6 + 12.0 * i; k.light_beam((-91.6, 13.0, z), (-89.4, 1.9, z), 0.5, 3.4, "#ffe0a0", 0.26, 0.05); k.lamp((-88.2, 9.0, z), "#ffb890", 60.0, 13.0); k.T("brass", mf.lathe([(0.75, -0.9), (0.30, 0.0), (0.0, 0.05)], 9).move(-91.7, 13.6, z), GOLD); k.T("brass", rod((-93.4, 14.2, z), (-91.7, 13.7, z), 0.09), GOLD)
    for i, (z, y, q, w, h) in enumerate(((125.4, 6.0, "photo10:0", 3.2, 3.2), (137.6, 7.0, "post10:0", 3.4, 5.1), (149.6, 5.6, "photo10:1", 3.6, 3.6), (149.8, 10.4, "st10:0", 2.4, 2.4), (161.6, 7.2, "post10:3", 3.4, 5.1), (173.6, 5.8, "photo10:2", 3.6, 3.6), (173.8, 10.6, "st10:1", 2.4, 2.4), (185.6, 7.0, "post10:5", 3.4, 5.1), (196.8, 6.2, "photo10:0", 3.2, 3.2))):
        "st10" in q or k.T("wood", mf.box(0.16, h + 0.44, w + 0.44).move(-93.36, y - h / 2 - 0.22, z), ("#ffc23a", "#ff7a9a", "#7ad8ff")[i % 3]); k.quad(k.sheet_of[q], (-93.26, y, z), (1, 0, 0), w, h, (0, 1, 0), k.cells_[q], np.ones(3) * 0.95)
    k.P(mf.box(0.7, 0.9, 80.0).move(-93.3, 15.7, 160.5), "#ffe0b0"); k.P(mf.box(0.3, 1.6, 80.0).move(-93.38, 0.0, 160.5), "#ffe0b0")
    with k.here(-91.6, 123.0):                                               # books hold the first corner, a mug the last
        for i, (w, h, c) in enumerate(((0.7, 6.4, "#e8443a"), (0.55, 5.6, "#3a8ae8"), (0.8, 6.9, "#ffb42a"))):
            k.P(mf.box(w, h, 2.6).move(-1.4 + 0.85 * i, 0, -0.9), c); [k.P(mf.box(w * 1.02, 0.22, 2.64).move(-1.4 + 0.85 * i, h * q, -0.9), PAPER_) for q in (0.16, 0.82)]
        k.block((-0.55, 3.2, -0.9), (2.7, 6.4, 2.6), "wood books")


def box05(k, y):
    """What the shelf ends at: a big box of old records, seen from outside."""
    F = lambda w, h, d, x, y_, z, c: ty.toon(k, mf.box(w, h, d).move(x, y_, z), c, (0.8, 0.5, -0.35))                                                    # noqa: E731
    F(14.4, 24.0, 15.8, -73.2, y - 8.0, 208.1, "#f09a50"); F(15.4, 3.0, 16.8, -73.2, y + 13.4, 208.1, "#ffc070"); [F(14.5, 0.35, 16.0, -73.2, y + q, 208.1, "#a85a3a") for q in (-2.0, 12.9)]; [F(0.4, 24.0, 0.4, x, y - 8.0, z, "#a85a3a") for x in (-80.3, -66.1) for z in (200.4, 215.9)]
    k.quad("cut", (-65.94, y + 5.0, 208.1), (1, 0, 0), 12.0, 6.0, (0, 1, 0), k.cells_["st10:2"]); k.quad("cut", (-73.2, y + 6.0, 200.10), (0, 0, -1), 6.6, 6.6, (0, 1, 0), k.cells_["st10:1"])


# =============================================================================================== 06 under the sofa: a trap that somebody turned into a home
def d06(k, key):
    cx, cz = -87.0, 223.0; at = lambda q, r: (cx + r * math.sin(math.radians(q)), cz + r * math.cos(math.radians(q)))                                    # noqa: E731
    for i in range(16):
        a = 22.5 * i
        if i in (0, 8):
            continue
        with k.here(*at(a, 21.93), a + 180):                                 # +z looks into the room: evening light under the hem, and its fringe
            L = 4.36; P, C, I = [], [], []
            for v, c in ((0.0, "#fff0b0"), (0.7, "#ffcf6a"), (1.9, "#ff9a4a"), (3.3, "#e8508a"), (4.6, "#8a3a90")):
                P += [(-L, v, 0), (L, v, 0)]; C += [rgb(c)] * 2
            for j in range(4):
                b = 2 * j; I += [(b, b + 1, b + 3), (b, b + 3, b + 2)]
            m = mf.Mesh(np.array(P, float), np.array(I), np.tile([0, 0, 1.0], (10, 1)), np.zeros((10, 2))); m.C[:, :3] = np.float32(np.array(C)); k.B("glow", m); k.P(mf.box(2 * L + 0.1, 0.62, 0.34).move(0, 4.35, 0.16), "#ffb42a"); [k.P(mf.lathe([(0.0, -2.3 - 0.25 * ((i + j) % 2)), (0.46, -2.3 - 0.25 * ((i + j) % 2)), (0.36, -0.9), (0.42, -0.35), (0.16, 0.0)], 5).move(-3.8 + 1.27 * j, 4.4, 0.42), ("#ff7a3a", "#ffb42a", "#e84a8a")[(i + j) % 3]) for j in range(7)]
            k.P(mf.box(2 * L + 0.1, 0.30, 0.26).move(0, 9.6, 0.13), "#ff7a9a"); [k.P(mf.sphere(0.46, 7, 5).scale(1, 1, 0.5).move(x, 7.4 + (0.9 if j % 2 else 0), 0.1), GOLD) for j, x in enumerate((-2.2, 2.2))]
    for i, (q, r) in enumerate(((22, 9), (68, 14), (112, 8), (158, 13), (202, 9), (248, 14), (292, 8.5), (338, 14), (0, 0.1))):      # the springs of the sofa hang down
        t = np.linspace(0, 5.5, 45); R_ = 1.25 - 0.12 * np.sin(t / 5.5 * math.pi); x, z = at(q, r); y1 = 11.4 + 1.3 * (i % 3); k.T("steel", mf.tube(np.stack([x + R_ * np.sin(t * 2 * math.pi), 20.0 - (20.0 - y1) * t / 5.5, z + R_ * np.cos(t * 2 * math.pi)], 1), 0.16, 4), ("#d8e0ff", "#ffd0e8")[i % 2]); k.P(mf.cylinder(1.5, 0.3, 12).move(x, y1 - 0.3, z), ("#ff7a3a", "#ff5fae", "#ffb42a")[i % 3])
    for x in (-13, 0, 13):
        k.mass(cx + x - 0.9, 18.4, cz - 20.8, cx + x + 0.9, 19.9, cz + 20.8, ("wood10", "#c86a4a"), solid=False, step=4.0, under=True)
    with k.here(*at(90, 20.5), 270):                                         # what gave the room its name; it stands on its side now, with a picture of cheese that is a cheese
        k.P(mf.box(5.4, 9.0, 0.5).rotate(x=-5).move(0, 0, -0.5), "#ffc070"); k.T("steel", mf.tube(np.array([(-2.0, 4.4, 0.25), (-2.0, 8.0, -0.02), (2.0, 8.0, -0.02), (2.0, 4.4, 0.25)]), 0.16, 6), ty.STEEL); [k.T("steel", mf.torus(0.42, 0.13, 10, 4).rotate(z=90).move(x, 4.4, 0.35), ty.STEEL) for x in np.linspace(-1.9, 1.9, 8)]; k.block((0, 4.5, -0.4), (5.4, 9.0, 0.9), "wood trap")
        k.P(mf.prism([(-1.5, -0.2), (1.5, -0.2), (0.0, 1.3)], 1.1).rotate(x=-90).move(0, 1.5, 0.0), "#ffd84a"); k.lamp((0, 3.0, 2.0), "#ffd860", 30.0, 9.0); k.halo((0, 2.2, 0.9), 2.4, "#ffe27a", 0.3); pt.pool(k, 0, 1.8, 3.4, "#ffd860", 0.35)
    ty.yarn(k, *at(317, 20.6), r=1.35, color="#ff5fae", tail=[(*(lambda p: (p[0], 0.1, p[1]))(at(317, 18.6)),), (*(lambda p: (p[0], 0.1, p[1]))(at(311, 17.2)),), (*(lambda p: (p[0], 0.1, p[1]))(at(318, 15.8)),), (*(lambda p: (p[0], 0.1, p[1]))(at(327, 16.6)),)]); ty.battery(k, *at(40, 20.6), 130, color="#ff7a3a"); a, b = at(136, 20.7), at(150, 20.9); th.pencil(k, (a[0], 0.4, a[1]), (b[0], 0.4, b[1]), 0.40, "#ff5a7a", solid=True)
    ty.marble(k, *at(346, 20.4), r=0.7, color="#7dffd0", power=30.0, reach=9.0); ty.marble(k, *at(274, 20.6), r=0.8, color="#ff8ac8", power=30.0, reach=9.0); ty.popcorn(k, *at(284, 20.4), seed=2); ty.popcorn(k, *at(52, 20.2), r=0.5, seed=4, solid=False); ty.cap(k, *at(33, 18.0), color="#5ac8ff"); ty.cap(k, *at(205, 11.0), color="#ffd21e"); th.pick(k, *at(80, 11), 40, color="#7dffd0"); th.pick(k, *at(300, 12), 100, color=ORANGE); th.screw(k, *at(178, 9), 60)
    for q in (30, 150, 262):                                                 # sunset falls in low, all the way to the middle
        x, z = at(q, 20.5); u, v = at(q, 8.0); k.light_beam((x, 2.4, z), (u, 0.3, v), 1.5, 2.6, "#ffb060", 0.20, 0.0); pt.soft(k, *at(q, 13), q, 13.0, 5.4, "#ffb04a", 0.42, 0.03)


# =============================================================================================== 07 between two walls
def d07(k, key):
    x0, x1, z0, z1, H = -91.5, -82.5, 245.5, 261.5, 6.0; W = ("wood10", "#8a78c0")
    for x, s, Z in ((x0, 1, (247.0, 252.0, 256.5, 260.8)), (x1, -1, (246.9, 251.6, 257.0, 260.6))):
        for z in Z:                                                          # the posts of the house, with nails in them
            a, b = sorted((x, x + s * 0.26)); k.mass(a, 0, z - 0.26, b, H, z + 0.26, W, solid=False, step=1.6); k.T("steel", rod((x + s * 0.2, 3.4, z), (x + s * 0.62, 3.5, z), 0.05), ty.STEEL)
    for z in (248.2, 252.2, 256.4, 260.0):
        k.mass(x0, H - 0.42, z - 0.24, x1, H - 0.02, z + 0.24, W, solid=False, step=1.8, under=True)
    F = ((-91.2, 249.4), (-82.8, 248.9), (-91.2, 254.6), (-82.8, 254.2), (-91.2, 258.4))
    for i, (x, z) in enumerate(F):                                           # five colored lines hold the lamp at the end
        s = 1 if x < -87 else -1; y = 3.5 + 0.26 * i; w = x - s * 0.08; k.P(mf.tube(mf.catmull_rom(np.array([(w, 1.9, z), (w, y - 0.5, z + 0.1), (w, y, z + 0.6), (w, y - 0.12, (z + 260.6) / 2), (w, y, 260.7), (x - s * -0.3, y + 0.15, 261.25), (-87 - s * 1.2, 4.5, 261.32), (-87 - s * 0.5, 4.3, 261.34)], float), 4), 0.085, 5), FIVE[i])
        k.P(mf.tube(np.array([(w, 0.0, z - 0.2), (w, 0.85, z - 0.2)]), 0.085, 5), FIVE[i])
    for x, z, h in ((x0 + 0.02, 250.9, 1.5), (x0 + 0.02, 255.9, 1.1), (x1 - 0.02, 250.4, 1.2), (x1 - 0.02, 255.9, 1.6)):      # cracks: outside it is still evening
        s = 1 if x < -87 else -1; k.glow(mf.box(0.02, h, 0.07).move(x, 3.0, z), "#ffc070", 1.2); k.light_beam((x, 3.0 + h * 0.6, z), (x + s * 5.4, 0.1, z + 0.7), 0.25, 0.9, "#ffb060", 0.26, 0.02); k.lamp((x + s * 0.7, 3.2, z), "#ffa050", 5.0, 5.0); pt.pool(k, x + s * 5.2, z + 0.7, 1.0, "#ffb060", 0.30)
    k.far(key); k.far(key); k.into(key)
    with k.here(-83.35, 246.55, 215):                                        # somebody lives here: a bed of a match box, a candle, a picture
        k.P(mf.box(0.9, 0.28, 1.5), "#e8443a"); k.P(mf.box(0.8, 0.12, 1.36).move(0, 0.24, 0), "#fff0dc"); k.P(mf.box(0.84, 0.10, 0.9).move(0, 0.30, 0.24), "#5ac8ff"); k.P(mf.box(0.5, 0.12, 0.26).move(0, 0.34, -0.5), "#ffd0e8")
    k.P(mf.cylinder(0.12, 0.34, 8).move(-84.4, 0, 245.95), "#fff0dc"); k.glow(octa((-84.4, 0.46, 245.95), 0.05, 0.11), "#ffd070", 1.3); k.halo((-84.4, 0.46, 245.95), 0.9, "#ffc060", 0.5); k.lamp((-84.3, 0.8, 246.2), "#ffc060", 7.0, 5.0); k.quad(k.sheet_of["photo10:2"], (-83.6, 1.5, 245.54), (0, 0, 1), 0.7, 0.7, (0, 1, 0), k.cells_["photo10:2"])
    k.lamp((-87, 3.6, 260.4), "#7affb8", 14.0, 9.0); k.lamp((-87, 4.4, 252.6), "#6a7aff", 9.0, 8.0)


# =============================================================================================== 08 mountains that ring
def d08(k, key):
    with k.here(-87.0, 292.0):
        for a, b, c, d, q in ((-15.4, -28.2, 14.4, -27.4, "knit"), (-15.4, -10.0, 14.4, -9.2, "knit"), (-15.4, -27.4, -14.6, -10.0, "knit"), (13.6, -27.4, 14.4, -10.0, "knit"), (-14.6, -27.4, 13.6, -10.0, "rug10")):      # a rug under the kit
            look = (q, "#ffd21e" if q == "knit" else "#ff5aa8"); k.mass(a, 0, b, c, 0.04, d, look, look, solid=False, step=2.4)
        [k.quad("decal", (x, 0.075, z), UP3, 1.5, 1.5, (0, 0, 1), k.decals["paw10"], None, e) for x, z, e in ((-0.6, -25.6, -6), (0.9, -23.4, 4), (-0.4, -21.0, -12), (1.2, -18.6, 8), (0.2, -16.0, 0), (2.4, -13.4, 24))]
        ty.stick(k, (29.2, 0.44, -23), (28.9, 0.44, -1.0), r=0.44); ty.stick(k, (-29.4, 0.3, 4.6), (-28.6, 15.2, 16.4), r=0.44, solid=False); ty.stick(k, (-6.0, 0.44, 28.6), (15.6, 0.44, 28.9), r=0.44, tip="#ff9ac8")
        k.T("steel", mf.lathe([(2.3, 0), (2.4, 0.4), (2.4, 9.0), (1.0, 11.4), (0.95, 12.6), (0, 12.6)], 14).move(26.9, 0, 26.8), "#58e0c8"); k.P(mf.lathe([(1.15, 12.4), (1.15, 13.8), (0, 13.9)], 12).move(26.9, 0, 26.8), "#ff5fae"); k.quad(k.sheet_of["st10:0"], (25.2, 5.4, 25.1), (-1, 0, -1), 2.6, 2.6, (0, 1, 0), k.cells_["st10:0"]); k.block((26.9, 6.5, 26.8), (3.4, 13.0, 3.4), "metal bottle")
        k.quad(k.sheet_of["st10:2"], (-25.2, 3.6, -10.02), (0, 0, -1), 6.0, 3.0, (0, 1, 0), k.cells_["st10:2"], None, 4) if False else None; k.quad(k.sheet_of["st10:1"], (-20.36, 3.9, -5.6), (1, 0, 0), 3.4, 3.4, (0, 1, 0), k.cells_["st10:1"], None, -6); [k.T("steel", mf.box(0.5, 1.2, 0.9).move(-20.3, 5.6, z), ty.STEEL) for z in (-8.6, -2.8)]
        th.bulbs(k, [(-26.0, 19.0, 26), (-20, 17.6, 29), (-6, 21.6, 29.4), (10, 25.4, 29.4), (22, 29.0, 27), (29.4, 30.4, 22.8)], FIVE, r=0.42, n=22); [k.P(mf.cylinder(0.16, h, 6).move(x, y, z), "#ffd8a0") for x, y, z, h in ((-26.0, 0, 26, 19), (29.4, 26.5, 22.8, 4.0))]
        for x, y, z, c, p in ((9, 25.4, 15, "#ffd08a", 60.0), (-20.8, 18.6, 21.4, "#ffb0d0", 50.0), (18, 13.6, -5.5, "#ffd08a", 50.0), (-25, 10.4, -6, "#ffc070", 40.0), (27.6, 30, 17, "#ffe08a", 40.0), (0, 6, -20, "#ffb45a", 70.0), (-2, 7, 8, "#ff9ac0", 60.0)):
            k.lamp((x, y, z), c, p, 16.0)
        for x, z, c in ((-4.4, -27.6, "#ffc45a"), (4.4, -27.6, "#ffc45a"), (13.8, -26.6, "#ffb04a"), (-22.4, -26.4, "#ffb04a"), (27.8, 5.4, "#7ad8ff")):
            ty.match(k, x, z, color=c, power=18.0)
        [ty.arrow(k, x, z, q, 1.5, GRAB, y, p) for x, z, q, y, p in ((-25.5, -21.6, 0, 1.65, -25), (-25.5, -13.4, 0, 5.45, -25))]; ty.match(k, 26.0, 13.2, 26.5, color="#ffd21e", power=18.0); th.pick(k, -10, -6, 70, color=PINK, y=0.0); ty.popcorn(k, 23.6, -27.6, seed=3); ty.cap(k, -17.4, -13.4, color="#3ae08a")


# =============================================================================================== 09 on top of the amplifier: everybody
def d09(k, key):
    with k.here(-21.5, 297.0):
        th.disc(k, 9.4, ("knit", "#ffd21e"), 0, 0.04, 1.0, 26, r0=8.7, solid=False); th.disc(k, 8.7, ("rug10", "#ff5aa8"), 0, 0.04, 1.0, 26, solid=False); k.quad("decal", (0, 0.075, 1.0), UP3, 9.0, 9.0, (0, 0, -1), k.decals["stain10:2"])
        with k.here(-1.0, -14.9):                                            # a single that somebody forgot, a round floor to dance on
            th.disc(k, 5.2, ("far", "#1c1030"), 0, 0.05, 0, 30, r0=1.9, solid=False); th.disc(k, 1.9, ("far", "#ffd21e"), 0, 0.05, 0, 20, r0=0.5, solid=False); th.disc(k, 0.5, ("far", "#fff0dc"), 0, 0.05, 0, 10, solid=False)
            [k.P(mf.torus(q, 0.035, 32, 4).move(0, 0.06, 0), "#5a3a8a") for q in (2.5, 3.2, 3.9, 4.6)]
            for a_ in (35, 215):                                             # the light on its grooves
                A = np.radians((a_ - 13, a_ - 4, a_ + 4, a_ + 13)); g = mf.Mesh(np.array([(q * math.sin(t), 0.085, q * math.cos(t)) for t in A for q in (2.1, 5.0)]), np.array([t for i in (0, 2, 4) for t in ((i, i + 1, i + 3), (i, i + 3, i + 2))]), np.tile(UP3, (8, 1)), np.zeros((8, 2))); g.C[:] = np.float32([(*rgb("#d8a0ff"), c) for c in (0, 0, 0.38, 0.38, 0.38, 0.38, 0, 0)]); k.beams.append(k._in(g))
        W = mf.catmull_rom(np.array([(-9.6, 0.6, 19.6), (-9.0, 4.6, 19.6), (-5.5, 6.9, 19.6), (0, 7.3, 19.6), (5.5, 6.9, 19.6), (9.0, 4.6, 19.6), (9.6, 0.6, 19.6)], float), 5); k.P(mf.tube(W, 0.72, 9), "#ff8a3a"); [k.P(mf.tube(W[6:-6] + np.array([0, s * 0.02, s * 0.60]), 0.06, 4), "#fff0b0") for s in (-1, 1)]
        for s in (-1, 1):                                                    # the handle: an arch to walk under
            k.T("brass", mf.box(3.4, 1.5, 2.6, 0.2).move(s * 9.6, 0, 19.6), GOLD); k.block((s * 9.6, 1.4, 19.6), (3.4, 2.8, 2.6), "metal handle"); [k.T("steel", mf.cylinder(0.42, 0.16, 8).move(s * 9.6 + e * 1.15, 1.5, 19.6), ty.STEEL) for e in (-1, 1)]
        for q, x, z, w, h, e in (("st10:2", -23.5, 3.0, 11.0, 5.5, 14), ("st10:0", 25.0, -14.5, 6.0, 6.0, -20), ("st10:1", -15.5, -15.0, 5.2, 5.2, 24), ("post10:1", 21.0, 1.6, 5.4, 8.1, -28), ("photo10:1", -28.6, -14.6, 5.0, 5.0, -16), ("photo10:0", -29.0, 6.4, 5.4, 5.4, 78), ("st10:3", 7.4, -16.4, 5.4, 5.4, 12)):      # what sticks on a good amplifier
            k.quad(k.sheet_of[q], (x, 0.03, z), UP3, w, h, (0, 0, 1), k.cells_[q], np.ones(3) * 0.92, e)
        [k.P(mf.torus(0.86 - 0.05 * i, 0.15, 18, 6).move(9.9 + 0.05 * i, 0.15 + 0.27 * i, 8.78), c) for i, c in enumerate(("#3ae08a", "#2ab878"))]      # a coil of cable: guest 7 comes out of it
        g_ = ty.Giant(k, 56.0)
        with k.here(30.9, 21.0, 200):
            hm.mug(g_, 0, 0, 0, "#3ad0c0"); k.block((0, 2.6, 0), (3.6, 5.2, 3.6), "stone mug"); pt.steam(k, 0, 0, 4.4, 7.0, 1.8, "#ffe8ff", 0.34)
        Q = ((-33.6, -23.6), (-33.6, 4.0), (-33.8, 23.4), (-14, 24.0), (14, 24.0), (33.8, 16.0), (33.8, -4.0), (33.6, -23.6)); col = (GOLD, PINK, "#5ac8ff", "#3ae08a")
        for i, (x, z) in enumerate(Q):
            th.pencil(k, (x, 0.0, z), (x, 7.4, z), 0.34, col[i % 4]); k.P(mf.box(1.5, 0.55, 1.1).rotate(y=20 * i).move(x, 0, z), "#ff9ac8"); k.block((x, 1.2, z), (0.9, 2.4, 0.9), "wood pencil")
        for i, (a, b) in enumerate(zip(Q[:-1], Q[1:])):
            th.bulbs(k, [(a[0], 7.0, a[1]), ((a[0] + b[0]) / 2, 5.6, (a[1] + b[1]) / 2), (b[0], 7.0, b[1])], FIVE[i % 5:] + FIVE[:i % 5], r=0.30, n=8, halo=0.45)
        k.T("brass", mf.lathe([(1.25, 0), (1.25, 0.3), (0.95, 0.34)], 14).move(29.0, 0, -22.4), GOLD); k.glow(mf.sphere(0.95, 12, 8).move(29.0, 0.42, -22.4), "#ff4a4a", 1.2); k.halo((29.0, 0.8, -22.4), 3.0, "#ff4a4a", 0.40); k.lamp((29.0, 2.6, -22.0), "#ff5a4a", 26.0, 10.0); k.block((29.0, 0.6, -22.4), (1.9, 1.3, 1.9), "glass lamp")
        ty.jack(k, -28.4, -23.2, 0, 3.4, s=1.0, color="#ffb42a", pitch=90, solid=False, cable=[(-28.4, 8.6, -23.6), (-28.8, 7.6, -27.6), (-30, -2, -31), (-32, -22, -34)]); k.block((-28.4, 2.0, -23.2), (0.9, 4.0, 0.9), "rubber plug")
        for x, c, z in ((-11, "#ff5fae", -2), (11, "#5ac8ff", -2), (0, "#ffd070", 6)):      # stage light
            k.light_beam((x * 1.6, 17.0, z + 14), (x * 0.35, 0.05, 1.0), 0.5, 5.2, c, 0.30, 0.05); k.lamp((x * 0.8, 6.0, 3.0), c, 60.0, 15.0)
        [k.lamp((s * 19.0, 1.4, 10.6), "#ff8a3a", 40.0, 11.0) for s in (-1, 1)]; [pt.pool(k, s * 19.0, 10.6, 8.6, "#ff8a3a", 0.30, 0.07) for s in (-1, 1)]; [k.lamp((x, 5.0, -17), "#ffc070", 40.0, 14.0) for x in (-22, 0, 22)]


# =============================================================================================== 10, 11 the end of the table at the wall
def can(k, x, z, color, stripe, y=0.0, solid=True, pic="st10:2"):
    """A can, 7 m high; to a mouse it is a water tower."""
    k.P(mf.lathe([(1.45, 0), (1.85, 0.5), (1.85, 6.1), (1.5, 6.7), (1.55, 6.95), (1.4, 6.95), (1.35, 6.75), (0, 6.7)], 16).move(x, y, z), color); [k.P(mf.lathe([(1.87, q), (1.87, q + w)], 16).move(x, y, z), stripe) for q, w in ((1.0, 0.5), (4.9, 0.9))]; k.T("steel", mf.lathe([(1.52, 6.66), (1.60, 6.98), (1.38, 6.99)], 16).move(x, y, z), ty.STEEL); solid and k.block((x, y + 3.45, z), (2.9, 6.9, 2.9), "metal can")


def _table(k, cx, cz, loud):
    with k.here(cx, cz):
        for q, x, z, w, e in (("stain10:0", -23.0, 7.0, 9.0, 20), ("stain10:0", 27.5, 22.0, 8.0, 80), ("stain10:1", 11.0, -24.0, 9.0, 0), ("stain10:1", -30.0, 31.0, 10.0, 130), ("stain10:0", 30.0, -8.0, 7.0, 200)):      # a hundred evenings
            k.quad("decal", (x, 0.03, z), UP3, w, w, (0, 0, 1), k.decals[q], None, e)
        can(k, 43.0, 34.4, "#ff5a6a", "#fff0dc"); can(k, 42.9, 30.0, "#4a8aff", "#ffd21e"); ty.cassette(k, 43.0, -9.0, 92, tint="#ffb42a"); ty.cassette(k, 42.8, -9.6, 84, y=0.88, tint="#ff5fae"); ty.cassette(k, 42.7, -8.8, 98, y=1.76, tint="#3ae0d0"); ty.cassette(k, -44.75, -25.0, 90, tint="#c86aff", up=True); th.pencil(k, (-44.3, 0.45, -8.0), (-44.2, 0.45, 5.0), 0.45, GOLD, solid=True)
        for i, (x, z) in enumerate(((-43.4, -30), (-43.4, 12), (-43.4, 33), (43.4, -30), (43.4, -18), (43.4, 4), (43.4, 22), (-20, 43.4), (20, 43.4))):      # the street lamps of the mice along the edge
            ty.match(k, x, z, color=("#ffc45a", "#ff8ad0", "#7ad8ff")[i % 3], power=22.0)
        X, Z = (1, 0, 0), (0, 0, -1)
        for q, x, z, w, up, e in (("chalk10:0", -33.0, 23.0, 5.0, Z, 0), ("chalk10:1", -31.0, 28.5, 2.4, X, 14), ("chalk10:2", -33.0, 17.4, 3.0, X, -10), ("chalk10:0", -11.0, 27.0, 5.0, Z, -20), ("chalk10:3", 8.0, 9.0, 3.6, X, -14), ("chalk10:2", -9.0, 6.0, 4.0, X, 12), ("chalk10:1", 5.0, -9.0, 3.0, X, -8)) + (() if loud else (("chalk10:1", -16.0, -31.0, 2.6, X, 20), ("chalk10:2", 17.0, -33.0, 3.6, X, -20))):      # the plan, drawn on the table
            k.quad("decal", (x, 0.035, z), UP3, w, w * (0.5 if q == "chalk10:0" else 1.0), up, k.decals[q], None if not loud else np.ones(3) * 0.8, e)
        [k.quad("decal", (x, 0.035, z), UP3, 1.5, 1.5, X, k.decals["paw10"], None, e) for x, z, e in ((-28.0, 25.4, 6), (-25.4, 23.2, -2), (-22.6, 25.6, 6), (-19.8, 24.0, -4), (-17.2, 27.0, 8), (-14.4, 26.2, 0))]
        for s in (-1, 1):                                                    # the net across the table: the border
            k.T("steel", mf.cylinder(0.5, 9.4, 9).move(s * 45.6, -0.6, NET), "#5a6ae8"); k.P(mf.sphere(0.8, 8, 6).move(s * 45.6, 9.2, NET), GOLD)
        c = "#fff0dc" if not loud else "#8a9aff"; [k.glow(mf.box(0.09, 7.6, 0.03).move(x, 0.3, NET), c, 0.85) for x in np.arange(-43.9, 44, 2.2)]; [k.glow(mf.box(91, 0.09, 0.03).move(0, y, NET), c, 0.85) for y in (0.5, 2.0, 3.5, 5.0, 6.5)]; k.P(mf.box(91, 1.0, 0.24).move(0, 7.8, NET), "#fff4e4")
        for q, x, y, w, t in (("photo10:0", -39.4, 11.4, 6.4, -4), ("photo10:2", -39.0, 19.6, 6.4, 5), ("rule10", 39.2, 13.4, 9.0, 0), ("photo10:1", 39.0, 23.4, 6.0, 6)):
            k.quad(k.sheet_of[q], (x, y, 44.90), (0, 0, -1), w, w, (0, 1, 0), k.cells_[q], np.ones(3) * (0.95 if not loud else 0.62), t); k.P(mf.cylinder(0.32, 0.14, 8).rotate(x=-90).move(x, y + w * 0.44, 44.8), RED)


def d10(k, key):
    _table(k, 59.0, 277.0, False)
    with k.here(59.0, 277.0):
        g_ = ty.Giant(k, 56.0, 0.9)
        for x, z, e, c in ((34.6, -36.0, 118, "#ff4a5a"), (-35.0, -35.0, 236, "#4a8aff")):
            with k.here(x, z, e):
                hm.bat(g_, 0, 0.012, 0, 0, c); k.block((0, 0.33, 0), (6.2, 0.66, 6.2), "wood bat"); k.block((0, 0.3, -6.6), (1.4, 0.6, 5.2), "wood bat")
        th.ball(k, -38.6, 9.0, r=1.15); th.ball(k, 41.4, 16.0, r=1.15, color="#ffb42a"); th.ball(k, 27.0, -42.0, r=1.15)
        [k.lamp((x, 9.0, z), "#ffc070", 60.0, 18.0) for x, z in ((-34, 36), (34, 36), (0, -34), (-30, 0), (30, 0), (0, 4))]


def d11(k, key):
    _table(k, 59.0, 177.0, True)
    with k.here(59.0, 177.0):
        th.ball(k, -41.2, 30.0, r=1.15, color="#c8d8ff"); th.ball(k, 41.4, 28.0, r=1.15, color="#ffb42a"); [k.lamp((x, 8.0, z), c, 60.0, 20.0) for x, z, c in ((-30, 34, "#ff7ac0"), (30, 34, "#7a8aff"), (-34, -20, "#7a8aff"), (34, -20, "#c87aff"))]


# =============================================================================================== 11b the morning after, seen through the open door
def d11b(k, key):
    cx = 44.5; k.light_beam((cx + 1.2, 3.6, 89.6), (cx - 0.6, 0.1, 95.0), 1.8, 2.6, "#ffe0a0", 0.22, 0.02); pt.soft(k, cx - 0.4, 92.4, -20, 5.4, 6.4, "#ffd890", 0.42, 0.03); k.lamp((cx, 1.6, 90.4), "#ffd0a0", 14.0, 8.0); k.lamp((cx + 1.5, 2.6, 97.0), "#ffb8a0", 9.0, 7.0)
    k.far(key); q = ty.Moving(k, 1.0, 1.0); q.LIGHT, q.DIM, q.WARM = unit(np.array([0.45, 0.62, -0.75])), np.array([0.58, 0.50, 0.66]), np.array([0.62, 0.46, 0.24])
    # sky: a bowl
    A = np.linspace(0, 2 * math.pi, 25); V = ((-6, 70, "#ffd29a"), (5, 70, "#ffc890"), (14, 69, "#ffb0a8"), (28, 64, "#e8a8d8"), (46, 48, "#a0a8f0"), (62, 20, "#7a9cf0"), (66, 0.1, "#7a9cf0")); P = np.array([(cx + r * math.sin(a), y, 76 + r * math.cos(a)) for y, r, _ in V for a in A]); I = np.array([t for i in range(len(V) - 1) for j in range(24) for b in [i * 25 + j] for t in ((b, b + 1, b + 26), (b, b + 26, b + 25))]); m = mf.Mesh(P, I, np.tile(UP3, (len(P), 1)), np.zeros((len(P), 2))); m.C[:, :3] = np.float32(np.array([rgb(c) for _, _, c in V for _ in A])); k.B("glow", m)
    s_ = np.array([cx + 17.0, 17.0, 10.5]); n = unit(np.array([cx, 1.6, 90.0]) - s_); k.glow(mf.disc(3.6, 24).transform(frame(s_, n) @ np.array([[1, 0, 0, 0], [0, 0, -1, 0], [0, 1, 0, 0], [0, 0, 0, 1.0]])), "#fff2c0", 1.3); k.halo(s_ + n, 17.0, "#ffd890", 0.75, n); k.halo(s_ + n, 40.0, "#ffb080", 0.35, n)
    for x, y, z, w in ((14, 22, 20, 17), (36, 28, 12, 20), (80, 23, 26, 16), (100, 30, 60, 18), (-8, 26, 50, 18), (30, 34, 130, 22), (66, 30, 134, 18)):
        c = np.array([x, y, z], float); o = np.array([cx, y, 76.0]); r = np.interp(y + w / 4 + 1, [q[0] for q in V], [q[1] for q in V]); c = o + unit(c - o) * (math.sqrt(max(r * r - w * w / 4, 100.0)) - 3.0); n = unit((np.array([cx, 1.6, 84]) - c) * [1, 0, 1]); k.quad("cut", c, n, w, w / 2, (0, 1, 0), ty.inset(k, "cloud10", 0.02))      # inside the bowl with every corner
    # houses across the road, the road, grass
    for x, z, yaw, w in ((44.5, 38.0, 0, 60.0), (-6.0, 60.0, 62, 48.0), (95.0, 60.0, -62, 48.0)):
        a = math.radians(yaw); k.quad("cut", (x, w / 8 - 1.4, z), (math.sin(a), 0, math.cos(a)), w, w / 4, (0, 1, 0), ty.inset(k, "sun10", 0.006))
    G = lambda mat, x0, z0, x1, z1, y, c, uv=0.5: k.B(mat, mf.Mesh(np.array([(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)], float), np.array([[0, 2, 1], [0, 3, 2]]), np.tile(UP3, (4, 1)), np.array([(x0, z0), (x1, z0), (x1, z1), (x0, z1)], float) * uv), rgb(c))      # noqa: E731
    G("frug", -30, 10, 120, 56, -0.12, "#6ad06a"); G("far", -30, 56, 120, 57.4, -0.06, "#e8c8c8"); G("far", -30, 57.4, 120, 65.4, -0.12, "#7a6aa8"); G("far", -30, 65.4, 120, 67.2, -0.05, "#f0d0c8"); [G("far", x, 61.2, x + 2.2, 61.5, -0.10, "#ffe8a0") for x in np.arange(-10, 100, 5.0)]
    G("frug", -30, 67.2, 39.9, 140, -0.08, "#78d868"); G("frug", 49.1, 67.2, 120, 140, -0.08, "#78d868"); G("far", 39.9, 67.2, 49.1, 78.1, -0.05, "#e8b8b0"); [G("far", 39.9, z, 49.1, z + 0.07, -0.045, "#a87a98") for z in np.arange(68.4, 78.2, 1.6)]; G("far", 44.45, 67.2, 44.55, 78.1, -0.045, "#a87a98")
    for x, z, r in ((46.6, 73.4, 1.3), (42.2, 69.8, 1.0), (40.6, 60.4, 1.9), (52.0, 63.0, 1.5)):      # last night's rain
        k.glow(fan([(x + r * (1 + 0.15 * math.sin(3 * t)) * math.sin(t), -0.035 if z > 66 else -0.10, z + 0.6 * r * math.cos(t)) for t in np.arange(16) * math.pi / 8], UP3), "#c8c0f8", 0.95); k.glow(fan([(x + 0.3 * r + r * 0.45 * math.sin(t), -0.03 if z > 66 else -0.095, z + 0.25 * r * math.cos(t)) for t in np.arange(10) * math.pi / 5], UP3), "#ffe8d0", 1.0)
    # the front of the garage, its roof, the house beside it
    for x0, x1, y0, y1 in ((38.9, 41.1, 0, 3.4), (47.9, 50.1, 0, 3.4), (41.1, 47.9, 2.68, 3.4)):
        w = x1 - x0; [q.P(mf.box(w, 0.42, 0.10).move((x0 + x1) / 2, y, 89.72), ("#ffd8a0", "#ffcf90")[int(y / 0.425) % 2]) for y in np.arange(y0, y1 - 0.2, 0.425)]
    [q.P(mf.box(0.22, 2.75, 0.16).move(x, 0, 89.66), "#fff4e8") for x in (41.0, 48.0)]; q.P(mf.box(7.3, 0.24, 0.16).move(cx, 2.62, 89.66), "#fff4e8")
    q.P(mf.Mesh(np.array([(38.9, 3.4, 89.7), (50.1, 3.4, 89.7), (44.5, 6.2, 89.7)]), np.array([[0, 2, 1]]), np.tile([0, 0, -1.0], (3, 1)), np.zeros((3, 2))), "#ffd8a0"); k.glow(fan([(cx + 0.62 * math.sin(t), 4.6 + 0.62 * math.cos(t), 89.62) for t in np.arange(16) * math.pi / 8], (0, 0, -1)), "#fff4e8", 1.0); ty.round_card(k, "kick10", (cx, 4.6, 89.58), (0, 0, -1), 0.54)
    for s in (-1, 1):                                                        # two slopes of the roof
        P = np.array([(cx + s * 6.3, 3.05, 89.2), (cx + s * 6.3, 3.05, 100), (cx, 6.4, 100), (cx, 6.4, 89.2)]); P2 = P + np.array([s * 0.10, 0.22, 0]); q.P(mf.Mesh(np.concatenate([P2, P]), np.array([[0, 1, 2], [0, 2, 3], [4, 6, 5], [4, 7, 6], [0, 3, 7], [0, 7, 4]])[:, ::1 if s < 0 else -1], np.concatenate([np.tile(unit(np.array([s * 0.47, 0.88, 0])), (4, 1)), np.tile([0, -0.3, -1.0], (4, 1))]), np.zeros((8, 2))), "#e85a7a")
    q.P(mf.box(0.42, 0.26, 10.9).move(cx, 6.46, 94.6), "#ffd8e0"); q.P(mf.box(9.6, 5.2, 9.0).move(57.4, 0, 95.6), "#8ad8d0"); q.P(mf.box(10.4, 0.3, 9.8).move(57.4, 5.2, 95.6), "#fff4e8"); [q.P(mf.box(10.0 - 2.4 * i, 0.7, 9.4 - 1.6 * i).move(57.4, 5.5 + 0.7 * i, 95.6), ("#7a5ad0", "#6a4ac0")[i % 2]) for i in range(3)]
    for x in (55.0, 59.8):
        q.P(mf.box(1.7, 1.7, 0.10).move(x, 1.5, 91.06), "#fff4e8"); k.glow(mf.box(1.4, 1.4, 0.04).move(x, 1.65, 91.0), "#ffe08a", 1.05); q.P(mf.box(0.07, 1.4, 0.05).move(x, 1.65, 90.97), "#fff4e8"); q.P(mf.box(1.8, 0.3, 0.4).move(x, 1.2, 90.9), "#ff7a5a"); [q.P(mf.sphere(0.17, 6, 4).move(x - 0.7 + 0.35 * i, 1.6, 90.85), FIVE[i]) for i in range(5)]
    q.P(mf.box(1.2, 2.3, 0.12).move(57.4, 0.2, 91.04), "#ff5a7a"); q.P(mf.box(2.0, 0.2, 1.2).move(57.4, 0, 90.6), "#e8c8c8")
    for x, z, h, c in ((36.6, 82.0, 6.0, "#4ac87a"), (33.0, 73.0, 7.2, "#3ab888"), (61.5, 75.0, 7.6, "#4ac87a"), (68.0, 84.0, 6.4, "#ffa0b8"), (28.0, 88.0, 8.0, "#5ad07a")):      # trees
        q.P(mf.lathe([(0.30, 0), (0.18, h * 0.4), (0.12, h * 0.6)], 7).move(x, -0.1, z), "#8a4a5a"); [q.P(mf.sphere(h * (0.23 if i else 0.27), 9, 6).move(x + (h * 0.2 * math.sin(i * 1.6) if i else 0), h * (0.62 + 0.08 * (i % 3)), z + (h * 0.2 * math.cos(i * 1.6) if i else 0)), tuple(rgb(c) * (0.9 + 0.06 * i))) for i in range(5)]; k.B("far", mf.disc(h * 0.40, 14).move(x - 1.0, -0.06, z + 1.0), rgb("#3a9a58"))
    for i in range(9):                                                       # a hedge of flowers along the drive
        for s in (-1, 1):
            x, z = cx + s * 5.5, 68.6 + 1.9 * i
            if s < 0 or z < 76:
                q.P(mf.sphere(0.62, 7, 5).scale(1.0, 0.8, 1.2).move(x, 0.25, z), ("#3ab870", "#48c87a")[i % 2]); [q.P(mf.sphere(0.13, 5, 4).move(x - s * 0.4 + 0.2 * j, 0.62 + 0.1 * (j % 2), z - 0.4 + 0.4 * j), ("#ff5fae", "#ffd21e", "#fff4e8")[(i + j) % 3]) for j in range(3)]
    for x, z, y in ((41.0, 66.9, 0),):                                       # the letter box
        q.P(mf.box(0.12, 1.1, 0.12).move(x, 0, z), "#fff4e8"); q.P(mf.box(0.42, 0.36, 0.66).move(x, 1.1, z), "#4a8aff"); q.P(mf.box(0.05, 0.4, 0.05).move(x + 0.24, 1.3, z), RED)
    pt.car(k, "van", 52.4, 80.6, 188, "#ff8a2a", -0.05, solid=False, lamps=False, inside="#8ad8ff", stripe="#fff0b0")

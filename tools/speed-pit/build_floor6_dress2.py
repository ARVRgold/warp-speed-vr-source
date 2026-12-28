"""build_floor6_dress2 - SPACE BAR, rooms 07 to 11 (greenhouse, belt of rocks, dressing room, the hall twice) and the city that sinks below the cockpit."""
import math

import numpy as np

import build_floor6_space as space
import build_floor6_things as t
from build_floor5_sky import dirs, dome, plane
from build_floor6_things import AMBER, BROWN, CHROME, CREAM, GRAB, ORANGE, PINK, PLUM, RUST, TEAL, curve3, hose, tinted
from pitkit import frame, mf, octa, rgb, rod, unit, unit_rows  # noqa: F401
from build_floor6_dress import HOUSES, MINT, R, VIOLET, WARMLIT, WHITE, house

ring_ = lambda c, r, y, n=33, a0=0.0, a1=2 * math.pi: [(c[0] + r * math.sin(a), y, c[1] + r * math.cos(a)) for a in np.linspace(a0, a1, n)]                     # noqa: E731


# =============================================================================================== 07 the green room
def d07(k, key, f):
    G = R(7); top = lambda x: 6.5 + 3.5 * math.sqrt(max(0.0, 1 - ((x + 5.0) / 9.0) ** 2))                                                                       # noqa: E731
    for z in (187.2, 191.8, 196.4, 201.0, 205.6, 209.4):                     # ribs of the glasshouse
        A = np.linspace(0, math.pi, 11); P = [np.array([-5 - 8.85 * math.cos(a), 6.5 + 3.35 * math.sin(a), z]) for a in A]; [k.T("white", mf.beam(tuple(p), tuple(q), 0.26, 0.20, up=(0, 0, 1)), "#e8a050") for p, q in zip(P[:-1], P[1:])]; [k.T("white", mf.beam((x, 0, z), (x, 6.55, z), 0.24, 0.26), "#e8a050") for x in (-13.88, 3.88)]
    for x, z in ((-9.6, 190), (-0.4, 194.4), (-9.6, 198.8), (-0.4, 203.2), (-9.6, 207.4)):    # violet lamps for growing, on the ceiling
        y = top(x) - 0.55; k.T("black", mf.box(0.7, 0.12, 2.6).move(x, y, z), "#4a3a5a"); [k.glow(rod((x + e, y - 0.04, z - 1.2), (x + e, y - 0.04, z + 1.2), 0.06), "#ff8af0", 1.2) for e in (-0.2, 0.2)]; k.halo((x, y - 0.2, z), 1.9, "#e07aff", 0.26, (0, 1, 0)); k.lamp((x, y - 0.3, z), "#e08aff", 20.0, 11.0); k.light_beam((x, y - 0.1, z), (x, y - 5.0, z), 0.5, 1.7, "#d07aff", 0.10)
    for x, s in ((-13.0, 1), (3.0, -1)):                                     # beds along both sides, with everything that listens
        k.mass(x - 0.9, 0, 185.4, x + 0.9, 0.62, 208.9, ("panel", "#c86a30"), ("leaf", "#6ac84a"), name="wood bed", step=1.6); t.strip(k, (x + s * 0.94, 0.55, 185.6), (x + s * 0.94, 0.55, 208.7), "#8affc8", 0.018)
        for i in range(12):
            z = 186.2 + i * 1.95; h = G.uniform(0.9, 2.0); q = int(G.integers(0, 4)); x_ = x + G.uniform(-0.25, 0.25)
            if i % 2 == 0:
                t.lily(k, x_, z, h + 0.6, q, y=0.32, lean=(s * G.uniform(0.6, 1.1), G.uniform(-0.3, 0.3)), pot=False, glow=i % 4 == 0)
            else:                                                            # a tuft of long leaves
                for a in np.arange(7) * 0.9 + i:
                    d = np.array([math.cos(a) * 0.6 + s * 0.25, 0, math.sin(a) * 0.6]) * h * 0.62; b = np.array([x_, 0.6, z]); w = unit(np.cross(d, [0, 1.0, 0])) * 0.11; m1 = b + d * 0.5 + [0, h * 0.85, 0]; e = b + d * 1.25 + [0, h * 0.60, 0]; k.P(t.flat_([b, m1 + w, e, m1 - w], np.cross(e - b, w)), ("#3fae5a", "#2f8a6a", "#6ac04a")[int(a * 7) % 3])
    k.lamp((-11.4, 1.8, 189.4), "#7affb0", 7.0, 8.0); k.lamp((1.4, 1.8, 197.0), "#7affd8", 7.0, 8.0); k.lamp((-11.4, 1.8, 204.0), "#7affb0", 7.0, 8.0); k.lamp((-5, 2.4, 198), "#ffc890", 5.0, 9.0)
    for i in range(16):                                                      # vines that hang (or stand) from the ribs
        x, z = G.uniform(-12.5, 2.5), G.choice([187.2, 191.8, 196.4, 201.0, 205.6]); y = top(x) - 0.25; L = G.uniform(0.8, 2.0); P = curve3([(x, y, z), (x + 0.2, y - L * 0.4, z + 0.1), (x - 0.15, y - L * 0.75, z), (x + 0.1, y - L, z + 0.12)], 3); k.P(hose(P, [0.03, 0.015], 5, False), "#3a8a4a"); [k.P(t.flat_([p, p + [0.15 * e, -0.05, 0.08], p + [0.22 * e, -0.20, 0.02], p + [0.06 * e, -0.14, -0.04]], (0, 0.3, 1)), "#5ac85a") for p, e in zip(P[1:], (1, -1) * 8)]
    for i in range(10):                                                      # some prefer the ceiling: pots that hang head down, and shelves of cuttings on the walls
        x, z = (-11.2, 1.2)[i % 2], 188.6 + 2.2 * i; y = top(x) - 0.35
        with k.here(x, z, 0, y, roll=180.0):
            t.lily(k, 0, 0, G.uniform(1.0, 1.7), i, lean=((-0.6, 0.6)[i % 2], 0.3), glow=i % 3 == 0)
    for i, (x, s, z, y) in enumerate(((-13.9, 1, 192.0, 3.6), (3.9, -1, 192.4, 2.8), (-13.9, 1, 201.6, 2.6), (3.9, -1, 206.4, 3.6), (3.9, -1, 199.6, 4.6))):
        k.T("wood", mf.box(0.42, 0.06, 2.0).move(x + s * 0.21, y, z), "#e8a050")
        for j in range(5):
            u = z - 0.8 + 0.4 * j; hh = G.uniform(0.25, 0.6); t.lathe(k, [(0.07, 0.0), (0.12, 0.18), (0.0, 0.16)], (x + s * 0.22, y + 0.06, u), (ORANGE, CREAM, TEAL)[j % 3], 9); [k.P(t.flat_([(x + s * 0.22, y + 0.2, u), (x + s * (0.22 + 0.05 * e), y + 0.2 + hh * 0.7, u + 0.09 * e), (x + s * (0.30 + 0.1 * e), y + 0.2 + hh, u + 0.12 * e), (x + s * 0.24, y + 0.2 + hh * 0.5, u - 0.05 * e)], (s, 0, 0.2)), ("#5ac85a", "#3aa86a")[e > 0]) for e in (-1, 1)]
    for i in range(40):                                                      # fireflies that keep time
        p = (G.uniform(-12, 2), G.uniform(1.0, 7.0), G.uniform(186.5, 208)); c_ = ("#d8ff8a", "#ffe08a", "#8affd8")[i % 3]; k.glow(octa(p, 0.035), c_, 1.3); k.halo(p, 0.20, c_, 0.28)
    # the walk in the middle, a potting bench; handles
    for i in range(12):
        k.mass(-6.4, 0, 184.9 + 2 * i, -3.6, 0.05, 186.4 + 2 * i, ("panel", "#d89a58"), ("dance", "#f0c890"), name="wood step", step=1.4, solid=False)
    with k.here(-5.0, 203.6, 180):                                           # the gramophone is a toy since 0.5.1 (the game stands it there): its light, and a body
        k.halo((0.0, 1.5, 0.5), 1.5, "#ffc070", 0.24); k.lamp((0.0, 1.9, 1.2), "#ffc080", 9.0, 7.0); k.block((0, 0.48, 0), (1.05, 0.9, 0.75), "wood gramophone")
    k.T("brass", rod((-5.0, 8.62, 196.4), (-5.0, 9.72, 196.4), 0.03), "#ffc84a"); k.lamp((-12.4, 5.2, 195.4), "#ffe0a0", 6.0, 5.0)      # the mirror ball hangs here, the dart board there
    for x, y, z, d, n in ((-14, 3.4, 189.4, "z", 1), (4, 4.2, 194.1, "y", -1), (-14, 4.6, 198.7, "y", 1), (4, 3.4, 203.4, "z", -1), (-14, 3.6, 207.6, "z", 1), (4, 5.0, 188.9, "z", -1)):
        f.handle(k, (x, y, z), (0, 0, 1) if d == "z" else (0, 1, 0), (n, 0, 0), 1.6)
    closed_hatch(k, (-9.0, 4.3, 210.75), (0, 0, -1)); [f.handle(k, (-9.0 + e * 2.0, 4.3, 210.12), (0, 1, 0), (0, 0, -1), 1.4) for e in (-1, 1)]; k.lamp((-9, 4.4, 208.7), GRAB, 9.0, 7.0); t.port(k, (-3.0, 4.2, 184.12), (0, 0, 1), 1.72, ORANGE, 0, 0.14); k.lamp((-3.0, 5.6, 186.2), WARMLIT, 8.0, 7.0)
    [t.globe(k, p, 0.12, c, 2.2, 5.0, q, AMBER, 0.3) for p, q, c in (((-13.4, 2.6, 194.0), (-13.9, 2.6, 194.0), MINT), ((3.4, 2.6, 200.6), (3.9, 2.6, 200.6), MINT), ((-13.4, 2.6, 202.0), (-13.9, 2.6, 202.0), "#ff9ad0"))]; k.poster("nova:2", (1.0, 3.6, 184.16), (0, 0, 1), 1.7, 1.7, 3, None); k.poster("nova:1", (-1.4, 3.8, 210.08), (0, 0, -1), 2.0, 2.0, -2, None)


def closed_hatch(k, p, n, r=0.98):
    """A round lid with a wheel."""
    M = t.turn(np.asarray(p, float), n); k.T("white", mf.lathe([(r * 1.12, -0.02), (r * 1.06, 0.12), (r * 0.72, 0.20), (0.0, 0.22)], 28, cap_ends=False).transform(M), ORANGE); k.T("steel", mf.torus(0.40, 0.055, 20, 6).move(0, 0.42, 0).transform(M), GRAB); k.T("steel", mf.cylinder(0.08, 0.45, 8).transform(M), CHROME); [k.T("steel", rod(*[(M @ np.array([e * 0.38 * math.cos(b), 0.42, e * 0.38 * math.sin(b), 1]))[:3] for e in (-1, 1)], 0.035), GRAB) for b in (0.4, 1.45, 2.5)]


# =============================================================================================== 08 the ride through the belt
def d08(k, key, f):
    x, z = f.V8; y = -f.Y["08"]; M = k.M; space.heaven(k, (x, 20.0, z)); k.M = M; L = k.sun_dir
    with k.here(x, z, 0, y):                                                 # the van seen from its roof: hood, windows, a rack, lamps; under it nothing at all
        for i, c in enumerate((RUST, ORANGE, AMBER)):
            k.mass(-1.72, -0.75 - 0.34 * i, -3.62, 1.72, -0.41 - 0.34 * i, 3.22, ("panel", c), name="metal van", step=0.85, solid=False)
        k.mass(-1.72, -2.6, -3.62, 1.72, -1.43, 3.22, ("panel", "#fff0d2"), name="metal van", step=0.85, under=True, solid=False); k.T("white", mf.box(3.2, 0.9, 1.7).move(0, -2.5, 4.05), ORANGE); k.T("black", mf.box(3.1, 0.9, 0.08).rotate(x=-24).move(0, -1.35, 3.42), "#4a3a6a"); [k.glow(mf.sphere(0.24, 9, 6).move(e * 1.15, -1.95, 4.92), "#fff0b8", 1.3) or k.halo((e * 1.15, -1.95, 5.1), 1.3, "#ffe0a0", 0.3) for e in (-1, 1)]
        for e in (-1, 1):                                                    # the rail one leans on: yellow
            for z0, z1 in ((-3.3, 2.6),):
                k.P(rod((e * 1.58, 0.62, z0), (e * 1.58, 0.62, z1), 0.035), GRAB); [k.P(rod((e * 1.58, 0.0, zz), (e * 1.58, 0.62, zz), 0.028), "#e0a81a") for zz in np.linspace(z0, z1, 5)]
        k.P(rod((-1.58, 0.62, -3.3), (1.58, 0.62, -3.3), 0.035), GRAB); t.lathe(k, [(0.62, 0.0), (0.58, 0.05), (0.36, 0.06), (0.34, 0.02)], (0, 0, 1.6), GRAB, 24)
        t.stripes(k, [(-0.0, 0.0, -3.5), (-0.0, 0.0, 0.6)], (0, 1, 0), w=0.22, off=0.012); k.tourcase(0.9, 0.42, 0.6, 0, -1.05, 0, -2.7, 8, False); k.tourcase(0.8, 0.40, 0.55, 1, 1.05, 0, -2.6, -10, False); [k.round_card("vinyl6:%d" % i, (1.08, 0.415 + 0.012 * i, -2.6), (0, 1, 0), 0.24 - 0.02 * i, 16) for i in range(2)]
        k.T("steel", rod((-1.3, 0.0, 2.9), (-1.42, 2.4, 2.6), 0.02), CHROME); k.glow(mf.sphere(0.07, 7, 5).move(-1.42, 2.42, 2.6), "#ff5a3a", 1.3); [k.lamp((e * 1.4, 1.3, 0.2), WARMLIT, 1.6, 4.0) for e in (-1, 1)]
        t.lava(k, 1.2, 0, 2.6, 0.55, 0, 1.6, 3.5, False)
    G = R(9)
    for i in range(110):                                                     # the belt: a wide river of rocks across the sky ahead and past both sides
        a = G.uniform(-100, 100); d = G.uniform(95, 260); e = 8 + 13 * math.sin(math.radians(a * 1.1 + 20)) + G.normal() * 6; p = np.array([x, y, z]) + dirs(a, e) * d; r = d * G.uniform(0.004, 0.016) * (2.0 if i % 11 == 0 else 1); t.rock(k, p, r, i, ("#d8b898", "#b89aa0", "#e0c8a0", "#a88a80")[i % 4], L, sub=2 if r > 3.2 else 1) if r > 1.0 else k.B("glow", _far(octa(p, r, r * 1.4), L, ("#d8b898", "#b89aa0")[i % 2]))
    for a, e, d, s, q in ((-34, 13, 120, 5.0, 0), (22, 20, 135, 6.0, 1), (52, 6, 110, 5.0, 0), (-62, 22, 140, 6.5, 1), (4, 33, 170, 6.0, 0)):
        p = np.array([x, y, z]) + dirs(a, e) * d; junk(k, p, s, q, a, L)
    for i in range(40):                                                      # what already lies behind: the same river, thinner, and two lost cases
        a = 180 + G.uniform(-75, 75); d = G.uniform(80, 230); e = 4 + 10 * math.sin(math.radians(a * 1.3)) + G.normal() * 7; p = np.array([x, y, z]) + dirs(a, e) * d; r = d * G.uniform(0.005, 0.015) * (1.8 if i % 9 == 0 else 1); t.rock(k, p, r, 200 + i, ("#d8b898", "#b89aa0", "#e0c8a0", "#a88a80")[i % 4], L, sub=1) if r > 1.4 else k.B("glow", _far(octa(p, r, r * 1.4), L, ("#d8b898", "#b89aa0")[i % 2]))
    [junk(k, np.array([x, y, z]) + dirs(a, e) * d, s, q, a, L) for a, e, d, s, q in ((158, 10, 105, 5.0, 0), (204, 18, 120, 5.5, 1))]
    t.moon(k, np.array([x, y, z]) + dirs(38, 30) * 190, 17.0, seed=5, lit=L); t.moon(k, np.array([x, y, z]) + dirs(150, 16) * 200, 12.0, "#ff9a6a", "#c85a4a", 6, 18, L)


def _far(m, L, c):
    s = np.clip(np.asarray(m.N, float) @ L, 0, 1); m.C[:, :3] = np.float32(np.clip(rgb(c) * (0.18 + 0.95 * s)[:, None] + [0.03, 0.03, 0.09], 0, 1)); return m


def junk(k, p, s, q, a, L):
    """An old guitar or an amplifier, as big as a house, drifting with the rocks."""
    X = np.eye(4); f_ = unit(-dirs(a + 14, 8)); X[:3, 2] = f_; X[:3, 0] = unit(np.cross([0.5, 0.85, 0.1], f_)); X[:3, 1] = np.cross(f_, X[:3, 0]); X[:3, 3] = p; put = lambda m, c: k.B("glow", _far(m.transform(X), L, c))                                                                                              # noqa: E731
    if q == 0:
        A = np.arange(20) * math.pi / 10; body = [(s * (0.55 + 0.16 * math.cos(2 * b) + 0.06 * math.sin(b)) * math.cos(b), s * (0.72 + 0.10 * math.cos(2 * b)) * math.sin(b)) for b in A]
        for z0, c in ((0.16, "#ff7a3a"), (-0.16, "#8a3a2a")):
            m = t.flat_([(u, v, z0 * s) for u, v in body], (0, 0, 1 if z0 > 0 else -1), False); put(m, c)
        Q = [(u, v) for u, v in body]; [put(t.flat_([(a_[0], a_[1], 0.16 * s), (b_[0], b_[1], 0.16 * s), (b_[0], b_[1], -0.16 * s), (a_[0], a_[1], -0.16 * s)], (a_[0] + b_[0], a_[1] + b_[1], 0), False), "#c8502a") for a_, b_ in zip(Q, Q[1:] + Q[:1])]
        put(mf.box(0.20 * s, 2.1 * s, 0.12 * s).move(0, 0.55 * s, 0.12 * s), "#7a4a3a"); put(mf.box(0.42 * s, 0.55 * s, 0.14 * s).move(0, 2.6 * s, 0.10 * s), "#ff7a3a"); put(mf.box(0.5 * s, 0.10 * s, 0.10 * s).move(0, -0.42 * s, 0.17 * s), "#fff0d0"); put(mf.box(0.5 * s, 0.10 * s, 0.10 * s).move(0, 0.10 * s, 0.17 * s), "#fff0d0")
    else:
        put(mf.box(1.6 * s, 1.6 * s, 0.8 * s).move(0, -0.8 * s, 0), "#c8743c"); [put(mf.lathe([(0.34 * s, 0.0), (0.30 * s, 0.06 * s), (0.0, 0.02 * s)], 14, cap_ends=False).rotate(x=90).move(u * 0.38 * s, (v * 0.36 - 0.12) * s, 0.41 * s), c) for u in (-1, 1) for v, c in ((-1, "#fff0d0"), (1, "#fff0d0"))]; [put(mf.box(0.13 * s, 0.13 * s, 0.06 * s).move(u * 0.22 * s, 0.62 * s, 0.43 * s), "#ffd23a") for u in range(-3, 4)]


# =============================================================================================== 09 the dressing room
def mirror(k, m, r_=0.0):
    """A mirror with a dozen lamps, and all that lies under it."""
    yaw = m["yaw"]
    with k.here(m["x"], m["z"], yaw):
        w, h, y = 1.7, 1.5, 1.95; k.T("white", mf.box(w + 0.36, h + 0.36, 0.10).move(0, y - h / 2 - 0.18, -0.02), AMBER); g = t.flat_([(-w / 2, y - h / 2, 0.045), (w / 2, y - h / 2, 0.045), (w / 2, y + h / 2, 0.045), (-w / 2, y + h / 2, 0.045)], (0, 0, 1), False); k.glow(g, "#9a8ad8", 0.72)
        for u0, u1 in ((-0.55, -0.25), (-0.12, -0.02), (0.42, 0.62)):        # paper light across the glass
            k.glow(t.flat_([(u0 - 0.25, y - h / 2, 0.052), (u1 - 0.25, y - h / 2, 0.052), (u1 + 0.25, y + h / 2, 0.052), (u0 + 0.25, y + h / 2, 0.052)], (0, 0, 1), False), "#c8c0ff", 0.85)
        Q = [(-w / 2 - 0.09, y + v) for v in np.linspace(-h / 2, h / 2, 5)] + [(w / 2 + 0.09, y + v) for v in np.linspace(-h / 2, h / 2, 5)] + [(u, y + h / 2 + 0.09) for u in np.linspace(-w / 2 + 0.35, w / 2 - 0.35, 4)]
        for u, v in Q:
            k.glow(mf.sphere(0.062, 8, 5).move(u, v, 0.10), "#fff0c8", 1.3); k.halo((u, v, 0.14), 0.22, "#ffe0a0", 0.30)
        k.lamp((0, y, 0.7), "#ffe4b8", 9.0, 6.0); k.T("white", mf.box(2.0, 0.10, 0.62).move(0, 0.74, 0.31), CREAM); k.T("white", mf.box(1.84, 0.42, 0.52).move(0, 0.32, 0.27), PINK); [k.T("brass", mf.sphere(0.035, 7, 5).move(u, 0.53, 0.55), "#ffd060") for u in (-0.6, 0, 0.6)]; k.block((0, 0.45, 0.31), (2.0, 0.9, 0.62), "wood dresser")
        G = R(int(m["z"] * 3))
        for i in range(8):                                                   # pots, lipsticks, a wig
            u = -0.85 + 0.23 * i; c = (PINK, AMBER, TEAL, RUST, "#b07af0")[int(G.integers(0, 5))]; r = G.uniform(0.035, 0.07); hh = G.uniform(0.08, 0.24); k.T("white", mf.lathe([(r, 0.0), (r, hh * 0.7), (r * 0.5, hh), (0.0, hh)], 8, cap_ends=False).move(u, 0.84, 0.16 + 0.12 * (i % 3)), c)
        k.P(mf.sphere(0.13, 9, 6).move(0.74, 0.98, 0.28), "#fff0b0"); [k.P(rod((0.74, 1.02, 0.28), np.array([0.74, 1.02, 0.28]) + 0.26 * np.array([math.cos(a), math.sin(a), 0.1]), 0.032), (ORANGE, AMBER)[j % 2]) for j, a in enumerate(np.linspace(0.1, 3.0, 8))]
        t.tulip(k, 0, 1.05, h=0.52, r=0.27, tint=RUST)


def d09(k, key, f):
    G = R(19); [mirror(k, k.cur.marks["mirror%d" % (i + 1)]) for i in range(4)]
    done = []

    def hang(p, n, s, q, sp):                                                # portraits of herself, wherever there was still wall
        k.poster("nova:%d" % q, p, n, s, s, sp, None); done.append(p)
    busy = {-1: [(217.0, 1.35), (220.6, 1.35)], 1: [(215.4, 1.35), (219.0, 1.35)]}
    for e, xx, n in ((-1, -10.47, (1, 0, 0)), (1, -1.53, (-1, 0, 0))):
        got = []
        for i in range(260):
            s = float(G.choice([0.45, 0.6, 0.8, 1.05])); z, y = G.uniform(211.5, 226.6), G.uniform(0.95 + s / 2, 3.88 - s / 2)
            if any(abs(z - a) < b + s / 2 and (y - s / 2) < 2.95 for a, b in busy[e]) or any(max(abs(z - a), abs(y - b)) < (s + c) / 2 + 0.05 for a, b, c in got) or e < 0 and z > 223.0 and y < 2.4 or len(got) >= 26:
                continue
            got.append((z, y, s)); hang((xx, y, z), n, s, int(G.integers(0, 4)), G.uniform(-5, 5))
    for zz, n, gaps in ((211.03, (0, 0, 1), [(-8.0, 1.5)]), (226.97, (0, 0, -1), [(-5.0, 1.9)])):
        got = []
        for i in range(200):
            s = float(G.choice([0.5, 0.7, 0.95])); x, y = G.uniform(-10.1, -1.9), G.uniform(0.9 + s / 2, 3.85 - s / 2)
            if any(abs(x - a) < b + s / 2 and y - s / 2 < 2.9 for a, b in gaps) or any(max(abs(x - a), abs(y - b)) < (s + c) / 2 + 0.05 for a, b, c in got) or len(got) >= 14:
                continue
            got.append((x, y, s)); hang((x, y, zz), n, s, int(G.integers(0, 4)), G.uniform(-5, 5))
    closed_hatch(k, (-8.0, 1.32, 210.40), (0, 0, 1), 1.0); k.lamp((-8.0, 2.4, 212.4), WARMLIT, 6.0, 6.0)
    t.sputnik(k, (-6.0, 3.25, 218.4), 0.55, 12, "#ffe0b0", 12.0, 9.0, (-6.0, 4.0, 218.4)); [t.disc_lamp(k, (x, 4.0, z), (0, -1, 0), 0.26, c, 8.0, 7.5, PINK) for x, z, c in ((-6.0, 213.4, WARMLIT), (-6.0, 223.8, "#ffb0c8"))]
    with k.here(-9.4, 224.6, 135):                                           # the wind machine
        k.T("white", mf.lathe([(0.5, 0.0), (0.42, 0.06), (0.10, 0.14), (0.10, 0.55)], 14, cap_ends=False), CREAM); k.T("white", mf.torus(0.86, 0.09, 26, 7).rotate(x=90).move(0, 1.42, 0), ORANGE); [k.T("steel", mf.torus(q, 0.018, 22, 4).rotate(x=90).move(0, 1.42, 0.16), CHROME) for q in (0.3, 0.58)]; [k.T("steel", rod((0.86 * math.cos(a), 1.42 + 0.86 * math.sin(a), 0.10), (-0.86 * math.cos(a), 1.42 - 0.86 * math.sin(a), 0.10), 0.014), CHROME) for a in np.arange(5) * math.pi / 5]
        for a in np.arange(5) * 2 * math.pi / 5:
            d = np.array([math.cos(a), math.sin(a), 0]); s = np.array([-math.sin(a), math.cos(a), 0]); b = np.array([0, 1.42, 0]); k.T("white", t.flat_([b + d * 0.12, b + d * 0.40 + s * 0.20, b + d * 0.76 + s * 0.24, b + d * 0.76 - s * 0.05], (0, 0, 1)), CREAM)
        k.T("white", mf.sphere(0.17, 10, 6).move(0, 1.42, 0), RUST); k.block((0, 1.2, 0), (1.7, 2.3, 0.5), "metal fan")
    with k.here(-2.25, 222.4, 270):                                          # a rail of her other gowns
        [k.T("steel", rod((e * 1.25, 0, 0), (e * 1.25, 1.95, 0), 0.03), CHROME) for e in (-1, 1)]; [k.T("steel", rod((e * 1.25, 0.03, -0.3), (e * 1.25, 0.03, 0.3), 0.03), CHROME) for e in (-1, 1)]; k.T("steel", rod((-1.25, 1.95, 0), (1.25, 1.95, 0), 0.03), CHROME)
        for i, (c1, c2, L) in enumerate((("#8a4ad0", PINK, 1.55), ("#f0a030", RUST, 1.25), (TEAL, AMBER, 1.6), ("#f8e8d0", ORANGE, 1.35), ("#d8305a", "#5a1a6a", 1.6), ("#3a5ad0", TEAL, 1.2), (ORANGE, CREAM, 1.5))):
            x = -1.02 + 0.34 * i; q = [(0.30, 1.84 - L), (0.26, 1.90 - L), (0.17, 1.84 - 0.62 * L), (0.10, 1.84 - 0.42 * L), (0.15, 1.84 - 0.20 * L), (0.16, 1.70), (0.05, 1.84), (0.0, 1.86)]; k.T("velvet", mf.lathe(q, 12, cap_ends=False).scale(0.52, 1, 1).rotate(y=(-9, 6, 0, 11, -5, 8, -7)[i]).move(x, 0, 0), c1); k.T("velvet", mf.lathe([(r * 1.05 + 0.01, y) for r, y in q[:2]] + [(0.24, 1.98 - L)], 12, cap_ends=False).scale(0.54, 1, 1).move(x, 0, 0), c2); k.P(mf.lathe([(0.108, 1.82 - 0.42 * L), (0.112, 1.88 - 0.42 * L)], 10, cap_ends=False).scale(0.60, 1, 1).move(x, 0, 0), c2); k.P(rod((x, 1.84, 0), (x, 1.97, 0), 0.012), CHROME)
        k.block((0, 1.0, 0), (2.6, 2.0, 0.5), "cloth gowns", "player")
    for i, (x, z, c) in enumerate(((-7.6, 222.6, PLUM), (-3.6, 223.4, RUST))):    # two beds for two dogs, a bowl of bolts, a chewed boot
        k.T("velvet", mf.torus(0.78, 0.17, 22, 8).move(x, 0.17, z), c); k.T("velvet", mf.lathe([(0.72, 0.10), (0.5, 0.17), (0.0, 0.19)], 18, cap_ends=False).move(x, 0, z), AMBER); b_ = np.array([math.cos(0.6 + 1.3 * i), 0, math.sin(0.6 + 1.3 * i)]); s_ = np.array([-b_[2], 0, b_[0]]); m_ = np.array([x, 0.25, z]); k.T("white", hose([m_ - b_ * 0.24, m_ + b_ * 0.24], [0.045], 7), CREAM); [k.T("white", mf.sphere(0.075, 8, 6).move(*(m_ + b_ * 0.26 * e + s_ * 0.055 * g)), CREAM) for e in (-1, 1) for g in (-1, 1)]; k.T("steel", mf.lathe([(0.20, 0.0), (0.24, 0.10), (0.20, 0.10), (0.16, 0.04), (0.0, 0.04)], 12, cap_ends=False).move(x + 1.15, 0, z - 0.6), (AMBER, TEAL)[i]); [k.T("steel", octa((x + 1.15 + 0.07 * math.cos(a), 0.09, z - 0.6 + 0.07 * math.sin(a)), 0.035), CHROME) for a in np.arange(5) * 1.26]
    k.T("velvet", mf.lathe([(1.7, 0.0), (1.7, 0.03), (0.0, 0.035)], 24, cap_ends=False).move(-6.0, 0, 218.4), RUST); [k.P(t.flat_([(-6.0 + r * (1.0 if j % 2 == 0 else q) * math.sin(j * math.pi / n), h, 218.4 + r * (1.0 if j % 2 == 0 else q) * math.cos(j * math.pi / n)) for j in range(2 * n)], (0, 1, 0), False), c) for r, q, n, h, c in ((1.52, 0.70, 12, 0.040, AMBER), (1.02, 0.62, 8, 0.046, CREAM), (0.56, 0.55, 5, 0.052, PINK))]; t.lava(k, -9.9, 0, 212.3, 1.3, 1, 4.0, 5.0); t.lava(k, -2.0, 0, 213.5, 1.3, 0, 4.0, 5.0)
    for i in range(9):                                                       # flowers from herself, hats, a gown thrown over nothing
        a = i * 0.7; k.P(rod((-9.9 + 0.02 * i, 0.55, 218.8), (-9.9 + 0.30 * math.sin(a), 1.05 + 0.05 * (i % 3), 218.8 + 0.30 * math.cos(a)), 0.012), "#3a9a4a"); k.P(mf.sphere(0.075, 7, 5).move(-9.9 + 0.30 * math.sin(a), 1.08 + 0.05 * (i % 3), 218.8 + 0.30 * math.cos(a)), (PINK, "#fff0f0", RUST)[i % 3])
    for x, z, yaw, c1, c2 in ((-2.3, 224.7, 235, "#f0a030", RUST), (-9.9, 222.4, 70, "#d84a8a", "#8a4ad0")):    # gowns that wait for her: plasma, on dummies
        with k.here(x, z, yaw):
            t.lathe(k, [(0.62, 0.0), (0.50, 0.35), (0.30, 0.85), (0.16, 1.10), (0.22, 1.32), (0.20, 1.48), (0.06, 1.56), (0.06, 1.68)], (0, 0, 0), c1, 16, "velvet"); [k.P(t.flat_([(0.56 * math.sin(a), 0.12, 0.56 * math.cos(a)), (0.70 * math.sin(a + 0.16), 0.30, 0.70 * math.cos(a + 0.16)), (0.38 * math.sin(a), 0.72, 0.38 * math.cos(a)), (0.60 * math.sin(a - 0.16), 0.24, 0.60 * math.cos(a - 0.16))], (math.sin(a), 0.2, math.cos(a))), c2) for a in np.arange(8) * math.pi / 4]; k.T("brass", mf.sphere(0.075, 8, 6).move(0, 1.74, 0), "#ffd060"); [k.P(octa((0.20 * math.sin(a), 1.44, 0.20 * math.cos(a)), 0.035), TEAL) for a in np.arange(7) * 0.9]; k.block((0, 0.85, 0), (0.7, 1.7, 0.7), "cloth gown")
    with k.here(-2.45, 219.0 + 2.05, 270):                                   # hat boxes
        for i, (r, h, y) in enumerate(((0.34, 0.30, 0.0), (0.28, 0.26, 0.30), (0.22, 0.22, 0.56))):
            t.lathe(k, [(r, y), (r, y + h * 0.72), (r * 1.06, y + h * 0.72), (r * 1.06, y + h), (0.0, y + h)], (0, 0, 0), (AMBER, PINK, TEAL)[i], 16)
        k.block((0, 0.4, 0), (0.66, 0.8, 0.66), "wood box")
    with k.here(-4.75, 211.75, 0):                                           # a sofa in the shape of a mouth: one sits on the lower lip and leans on the upper one
        A = np.linspace(-1.0, 1.0, 17); f_ = np.abs(A); full = np.sqrt(np.clip(1 - f_ ** 2.4, 0, 1))
        low = [np.array([1.12 * a, 0.33 + 0.30 * q ** 2.6, 0.34 * (1 - q * q)]) for a, q in zip(A, f_)]; k.T("velvet", hose(low, list(0.05 + 0.29 * full), 12), "#e8304e")
        up = [np.array([1.12 * a, 0.63 + 0.34 * (1 - q ** 1.8) + 0.13 * math.exp(-((q - 0.30) / 0.17) ** 2) - 0.05 * math.exp(-(q / 0.12) ** 2), -0.12 - 0.12 * (1 - q * q)]) for a, q in zip(A, f_)]; k.T("velvet", hose(up, list(0.05 + 0.20 * full), 12), "#d02446")
        k.P(t.flat_([(-0.95, 0.60, 0.0), (0.95, 0.60, 0.0), (0.55, 0.90, -0.02), (-0.55, 0.90, -0.02)], (0, 0, 1)), "#5a1030"); [k.T("brass", mf.cylinder(0.04, 0.12, 8).move(e * 0.6, 0.05, z), "#ffc84a") for e in (-1, 1) for z in (-0.1, 0.4)]
        k.block((0, 0.32, 0.12), (2.1, 0.64, 0.85), "cloth sofa"); k.block((0, 0.62, -0.22), (1.7, 1.24, 0.36), "cloth sofa")
    t.lathe(k, [(0.14, 0.0), (0.20, 0.30), (0.13, 0.52), (0.17, 0.60)], (-9.9, 0, 218.8), TEAL, 12); [k.hat(x, y, z, c) for x, y, z, c in ((-2.0, 0.84, 220.2, "#8a4ad0"), (-10.0, 0.84, 215.9, RUST))]; t.port(k, (-5.0, 1.2, 227.0), (0, 0, -1), 1.72, AMBER, 0, 0.12)


# =============================================================================================== 10 and 11 the hall under glass
def record(k, c, r, y, cols=("#241a34", "#34264a"), label=(ORANGE, CREAM, RUST), split=False):
    """The stage is a record eighteen meters wide."""
    q = np.linspace(r, r * 0.34, 15)
    for i, (a, b) in enumerate(zip(q[:-1], q[1:])):
        t.ribbon(k, ring_(c, (a + b) / 2, y, 41), (0, 1, 0), a - b, cols[i % 2], 0.012)
    for a, b, col in ((0.34, 0.25, label[0]), (0.25, 0.17, label[1]), (0.17, 0.05, label[2]), (0.05, 0.0, label[1])):
        t.ribbon(k, ring_(c, r * (a + b) / 2, y, 33), (0, 1, 0), r * (a - b), col, 0.014)
    for a in (0.6, 0.6 + math.pi):                                           # the shine of the grooves
        P = [(c[0] + q_ * math.sin(a + e), y + 0.02, c[1] + q_ * math.cos(a + e)) for q_, e in ((r * 0.36, -0.03), (r * 0.98, -0.16), (r * 0.98, 0.16), (r * 0.36, 0.03))]; tinted(k, t.flat_(P, (0, 1, 0), False), rgb("#41335c"))


def hall(k, f, c, dead):
    H = lambda q: 6.0 * min(1.0, max(0.0, (q - 17.0) / 18.0)); G = R(31 + dead); rib, inner = (("#e08a3a", CREAM), ("#5a4a78", "#7a6a98"))[dead]          # noqa: E731
    A = np.radians(np.arange(16) * 22.5 + 11.25); gone = (lambda a, u: (round(math.degrees(a) / 22.5) % 16 in (12, 13) and u > 0.5) or (round(math.degrees(a) / 22.5) % 16 in (4, 14) and u > 1.0)) if dead else (lambda a, u: False)
    t.ribs(k, c, f.R10, 10.0, 44.0, 0, A, (0.0, 0.34, 0.66), 0.62, rib, inner, foot=5.6, gap=gone, steps=9)
    # the balcony of the wall: gold balustrade, red curtains between the ribs, a lamp under each
    for i in range(32):
        a0, a1 = 2 * math.pi * i / 32, 2 * math.pi * (i + 1) / 32; am = (a0 + a1) / 2; p0, p1 = [(c[0] + 37.0 * math.sin(a), 6.0, c[1] + 37.0 * math.cos(a)) for a in (a0, a1)]
        if abs((math.degrees(am) - 180 + 180) % 360 - 180) < 12 and not dead or dead and i % 4 == 1:
            continue
        k.curtain(p1, p0, 3.9, ("#a82a48", "#c8402e")[i % 2] if not dead else ("#4a2a5a", "#5a3468")[i % 2], 0.9, 0.16)
    for y, col in ((10.0, inner), (6.05, rib)):
        P = ring_(c, 36.6, y, 33); [k.T("white", mf.beam(a, b, 0.34, 0.30), col) for a, b in zip(P[:-1], P[1:])]
    t.crown(k, c, f.R10, 10.0, 44.0, 32, inner, 0.36, bulbs=None if dead else "#ffe0a0")
    # rows of plush on the slope, three ways through
    for j, q in enumerate((20.0, 22.4, 24.8, 27.2, 31.4, 33.6)):
        n = int(2 * math.pi * q / 1.06); way = [i for i in range(n) if min(abs((360.0 * (i + 0.5) / n - w + 180) % 360 - 180) for w in (0, 60, 120, 180, 240, 300)) < 4.4 * 24 / q]; lost = [i for i in range(n) if G.random() < 0.24] if dead else []; t.theater(k, c, q, H(q + 0.2) - 0.05, 0, 360, n, (("#c83a4a", "#b02f48")[j % 2], ("#5a3a78", "#4a3068")[j % 2])[dead], set(way) | set(lost), 0.84)
        for i in range(0, 48):
            a = 2 * math.pi * (i + 0.5) / 48
            if min(abs((math.degrees(a) - w + 180) % 360 - 180) for w in (0, 60, 120, 180, 240, 300)) > 4.4 * 24 / q:
                with k.here(c[0] + q * math.sin(a), c[1] + q * math.cos(a), math.degrees(a), H(q)):
                    k.block((0, 0.45, 0), (2 * math.pi * q / 48, 0.9, 0.5), "cloth seats")
    for w in range(0, 360, 60):                                              # the ways through: a runner with a line of light on each side
        a = math.radians(w); d, s = np.array([math.sin(a), 0, math.cos(a)]), np.array([math.cos(a), 0, -math.sin(a)]); P = [np.array([c[0], H(q) + 0.0, c[1]]) + d * q for q in (17.4, 21.8, 26.2, 30.6, 34.8)]; n = unit(np.array([0, 1.0, 0]) - d / 3.0); [t.ribbon(k, P[1:], n, 1.5, (AMBER, "#4a4a88")[dead], 0.03)]
        dead or [t.strip(k, P[1] + s * e * 0.85 + [0, 0.05, 0], P[-1] + s * e * 0.85 + [0, 0.05, 0], "#ffb84a", 0.03) for e in (-1, 1)]
    for i in range(12):                                                      # posts with globes to hold on to
        a = math.radians(15 + 30 * i); q = 29.3; p = np.array([c[0] + q * math.sin(a), H(q) - 0.2, c[1] + q * math.cos(a)]); n = -np.array([math.sin(a), 0, math.cos(a)]); k.T("white", mf.lathe([(0.26, 0.0), (0.16, 0.3), (0.10, 0.6), (0.10, 4.6)], 10, cap_ends=False).move(*p), inner); k.block((p[0], p[1] + 2.4, p[2]), (0.24, 4.8, 0.24), "metal post"); f.handle(k, p + n * 0.0 + [0, 3.1, 0], np.cross(n, [0, 1.0, 0]), n, 1.3); q_ = p + [0, 5.0, 0]
        if not dead:
            t.globe(k, q_, 0.42, WARMLIT, 34.0 if i % 2 == 0 else 0.0, 17.0, p + [0, 4.5, 0], ORANGE, 0.3)
        elif i in (1, 6, 9):
            t.globe(k, q_, 0.42, "#ff4a3a", 50.0, 18.0, p + [0, 4.5, 0], PLUM, 0.34)
        elif i % 3:
            k.P(mf.sphere(0.42, 12, 8).move(*q_), "#4a4668")
    # towers of loudspeakers in four corners of a round room
    for i, w in enumerate((45, 135, 225, 315)):
        a = math.radians(w); q = 35.0
        with k.here(c[0] + q * math.sin(a), c[1] + q * math.cos(a), w + 180, H(q) - 0.1, roll=(9.0 if i == 1 else -6.0 if i == 2 else 0) if dead else 0):
            k.T("leather", mf.box(4.2, 7.4, 1.7), (BROWN, "#3a2a50")[dead]); k.block((0, 3.7, 0), (4.2, 7.4, 1.7), "wood loudspeaker"); [k.T("white", mf.beam((-2.15, y, 0.87), (2.15, y, 0.87), 0.16, 0.12), inner) for y in (0.1, 3.0, 7.35)]; t.cone(k, (0, 1.55, 0.86), (0, 0, 1), 1.18, ("#ff9a50", "#7a6a98")[dead], rib, None if dead else "#ffd890"); [t.cone(k, (u, v, 0.86), (0, 0, 1), 0.82, ("#ffc070", "#8a7aa8")[dead], inner, None if dead else "#ffd890") for u in (-1.03, 1.03) for v in (4.15, 6.15)]


def d10(k, key, f):
    c = f.C10; M = k.M; space.heaven(k, (c[0], 6, c[1])); k.M = M; hall(k, f, c, 0); record(k, c, 8.96, 1.4); k.glow(mf.lathe([(9.06, 1.28), (9.06, 1.12)], 48, cap_ends=False).move(c[0], 0, c[1]), "#ffd070", 1.15); [k.T("white", mf.box(0.5, 1.02, 0.12).move(0, 0.05, 9.05).rotate(y=a).move(c[0], 0, c[1]), (ORANGE, AMBER)[int(a / 9) % 2]) for a in np.arange(0, 360, 9.0)]
    for i in range(24):                                                      # footlights in shells
        a = 2 * math.pi * i / 24; p = np.array([c[0] + 9.5 * math.sin(a), 0.16, c[1] + 9.5 * math.cos(a)]); k.glow(mf.sphere(0.17, 8, 5).move(*p), "#fff0c0", 1.25); k.halo(p, 0.6, "#ffd890", 0.26, (math.sin(a), 0, math.cos(a))); i % 4 == 0 and k.lamp(p + [0.6 * math.sin(a), 0.6, 0.6 * math.cos(a)], "#ffc080", 12.0, 9.0)
    for i, w in enumerate((33.75, 78.75, 146.25, 213.75, 281.25, 326.25)):   # stage lights on the ribs
        a = math.radians(w); p = (c[0] + 33.0 * math.sin(a), 21.5, c[1] + 33.0 * math.cos(a)); k.flood(p, (c[0], 1.4, c[1]), (WHITE, "#ffd8a8", "#d8b8ff")[i % 3], 480.0, 50.0, 15.0, 0.92, 0.7, 0.11)
    for w, col in ((90, "#ffe4c0"), (210, "#ffe4c0"), (330, "#b8b0ff")):
        k.lamp((c[0] + 24 * math.sin(math.radians(w)), 15.0, c[1] + 24 * math.cos(math.radians(w))), col, 230.0, 38.0)
    with k.here(c[0], c[1] - 37.4, 0, 6.0):                                   # the way in: a star over the door, bulbs round it
        t.port(k, (1.0, 1.2, 0), (0, 0, 1), 1.72, GRAB, 0, 0.16); [k.glow(mf.sphere(0.13, 7, 5).move(1.0 + 2.3 * math.sin(a), 1.2 + 2.3 * math.cos(a), 0.3), "#ffe0a0", 1.3) for a in np.arange(16) * math.pi / 8]; k.lamp((0.97, 2.0, 2.4), WARMLIT, 20.0, 11.0)
    star_sign(k, (c[0], 13.4, c[1] + 37.0), (0, -0.1, -1), 4.2); L = k.sun_dir
    t.moon(k, (c[0] - 60, 118, c[1] + 120), 12.0, seed=8, lit=L); t.moon(k, (c[0] + 130, 90, c[1] - 40), 8.0, "#8ad0c8", "#4a9a98", 5, 16, L); t.moon(k, (c[0] + 60, 60, c[1] + 160), 5.0, "#ff9a6a", "#c85a4a", 6, 14, L)


def star_sign(k, p, n, r):
    """Her sign over the hall: a crowned star of neon and bulbs. No letters: everybody knows."""
    M = frame(np.asarray(p, float), n, (0, 1, 0)); at = lambda u, v, d=0.0: (M @ np.array([u, v, d, 1.0]))[:3]                                                 # noqa: E731
    A = np.arange(24) * math.pi / 12 + math.pi / 2
    for s, d, col in ((1.0, 0.0, "#e85a28"), (0.80, 0.14, "#ffb03a"), (0.62, 0.28, "#ffe08a")):
        k.T("white", t.flat_([at(r * s * (1.0 if j % 2 == 0 else 0.62) * math.cos(a), r * s * (1.0 if j % 2 == 0 else 0.62) * math.sin(a), d) for j, a in enumerate(A)], M[:3, 2]), col)
    k.glow(t.flat_([at(r * 0.40 * math.cos(a), r * 0.40 * math.sin(a), 0.42) for a in A], M[:3, 2], False), "#fff0b8", 1.1); w = unit(M[:3, 2])
    for e in (-1, 1):
        k.glow(t.flat_([at(e * r * 0.15 + r * 0.055 * math.cos(a), r * 0.06 + r * 0.085 * math.sin(a), 0.47) for a in A[::2]], w, False), "#6a2048"); k.glow(t.flat_([at(e * r * 0.15 - r * 0.10, r * 0.13, 0.48), at(e * r * 0.15 + r * 0.10, r * 0.13, 0.48), at(e * r * 0.15 + r * 0.06, r * 0.20, 0.48), at(e * r * 0.15 - r * 0.06, r * 0.20, 0.48)], w, False), "#e85a8a")
    k.glow(t.flat_([at(r * 0.11 * math.cos(a), -r * 0.16 + r * 0.05 * math.sin(a), 0.47) for a in A[::2]], w, False), "#d8304a"); k.halo(at(0, 0, 1.0), r * 1.7, "#ffb050", 0.32, w); k.lamp(at(0, 0, 4.0), "#ffc070", 90.0, 24.0); [k.glow(mf.sphere(0.13, 7, 5).move(*at(r * 0.97 * math.cos(a), r * 0.97 * math.sin(a), 0.15)), "#fff0c0", 1.3) for a in A[::2]]


def d11(k, key, f):
    c = f.C11; M = k.M; space.heaven(k, (c[0], 6, c[1])); k.M = M; hall(k, f, c, 1); record(k, c, 8.96, 1.4, ("#1c1630", "#2a2244"), ("#8a5a78", "#a89ac0", "#6a3a5a")); G = R(8)
    P = [np.array([c[0] - 8.9, 1.43, c[1] - 1.2]), np.array([c[0] - 4.0, 1.43, c[1] + 0.8]), np.array([c[0] - 0.6, 1.43, c[1] - 0.5]), np.array([c[0] + 3.6, 1.43, c[1] + 1.6]), np.array([c[0] + 8.9, 1.43, c[1] + 0.4])]; t.ribbon(k, P, (0, 1, 0), 0.34, "#0c0818", 0.02); [t.ribbon(k, [P[i], P[i] + np.array(d)], (0, 1, 0), 0.16, "#0c0818", 0.021) for i, d in ((1, (1.6, 0, 4.4)), (3, (-1.2, 0, -5.0)), (2, (-2.0, 0, -4.4)))]
    glass = lambda w, u: np.array([c[0] + 37.0 * math.cos(u) * math.sin(math.radians(w)), 10 + 33.6 * math.sin(u), c[1] + 37.0 * math.cos(u) * math.cos(math.radians(w))])                               # noqa: E731
    for w, u, s in ((284, 0.62, 12.0), (330, 0.75, 9.0), (60, 0.5, 8.0), (200, 0.7, 9.0), (130, 0.9, 10.0)):   # where she went through the glass, white lines run over the sky
        p = glass(w, u); n = unit(np.array([c[0], 12.0, c[1]]) - p); b = unit(np.cross(n, [0, 1.0, 0.1])); v = np.cross(b, n)
        for i in range(9):
            a = i * 0.70 + G.uniform(-0.2, 0.2); L = s * G.uniform(0.35, 0.75); q0 = p + n * 0.5; q1 = q0 + (b * math.cos(a) + v * math.sin(a)) * L * 0.5; q2 = q1 + (b * math.cos(a + 0.35) + v * math.sin(a + 0.35)) * L * 0.5; [k.glow(rod(x, y, 0.035), "#c8d8ff", e) for x, y, e in ((q0, q1, 0.95), (q1, q2, 0.6))]
        L = [p + n * 0.5 + (b * math.cos(a) + v * math.sin(a)) * s * 0.17 * (1 + 0.2 * (j % 2)) for j, a in enumerate(np.arange(9) * 0.70)]; [k.glow(rod(x, y, 0.03), "#c8d8ff", 0.7) for x, y in zip(L, L[1:] + L[:1])]
    for i in range(34):                                                      # splinters of the dome, seats that came loose, all of it drifting very slowly in one's mind
        a, q, y = G.uniform(0, 6.28), G.uniform(11, 32), G.uniform(9, 30); p = np.array([c[0] + q * math.sin(a), y, c[1] + q * math.cos(a)]); n = unit(G.normal(size=3)); u = unit(np.cross(n, [0.2, 1, 0.1])); v = np.cross(n, u); s = G.uniform(0.3, 1.0); k.P(t.flat_([p + u * s, p + v * s * 0.6, p - u * s * 0.8 + v * 0.1, p - v * s * 0.5], n), ("#b8c8f0", "#8a9ad0")[i % 2])
    for i in range(12):
        a, q, y = i * 0.55 + 0.2, 15 + 14 * G.random(), G.uniform(9, 21)
        with k.here(c[0] + q * math.sin(a), c[1] + q * math.cos(a), G.uniform(0, 360), y, pitch=G.uniform(-60, 60), roll=G.uniform(-70, 70)):
            k.bx("velvet", 0.72, 0.42, 0.52, 0, 0, 0.05, "#6a4088"); k.bx("velvet", 0.72, 0.95, 0.16, 0, 0.1, -0.26, "#7a4a98")
    for w, u0, u1, d in ((281.25, 0.55, 0.95, (3, -9, 2)), (303.75, 0.5, 0.9, (-2, -12, -4)), (315, 0.7, 1.0, (4, -7, -2))):    # ribs that broke off
        a, b = glass(w, u0) + np.array(d), glass(w, u1) + np.array(d) * 1.4; k.T("white", mf.beam(tuple(a), tuple(b), 0.62, 0.62), "#5a4a78")
    star_sign_dead(k, (c[0] + 6.0, 9.6, c[1] + 33.0), 3.6)
    for w, col, pw in ((300, "#b4c4ff", 330.0), (120, "#9aa4ff", 190.0), (30, "#9aa4ff", 180.0), (210, "#b8acff", 180.0)):
        k.lamp((c[0] + 25 * math.sin(math.radians(w)), 17.0, c[1] + 25 * math.cos(math.radians(w))), col, pw, 40.0)
    k.lamp((c[0], 6.5, c[1]), "#c0c8ff", 40.0, 16.0); s = k.cur.marks["seat"]; S = s["x"], s["z"]
    k.T("steel", mf.lathe([(0.10, -4.6), (0.10, -0.55), (0.30, -0.45)], 10, cap_ends=False).move(S[0], 6.0, S[1]), CHROME); k.T("velvet", mf.lathe([(0.34, -0.50), (0.40, -0.42), (0.34, -0.34), (0.0, -0.32)], 16, cap_ends=False).move(S[0], 6.0, S[1]), AMBER); k.lamp((S[0], 8.4, S[1] - 1.6), "#ffd8a0", 14.0, 7.0); L = k.sun_dir
    t.moon(k, (c[0] - 60, 118, c[1] + 120), 12.0, seed=8, lit=L); t.moon(k, (c[0] + 130, 90, c[1] - 40), 8.0, "#8ad0c8", "#4a9a98", 5, 16, L); t.moon(k, (c[0] + 60, 60, c[1] + 160), 5.0, "#ff9a6a", "#c85a4a", 6, 14, L)


def star_sign_dead(k, p, r):
    """The same sign on the seats, its lamps out."""
    M = frame(np.asarray(p, float), (-0.25, 0.75, -0.6), (0.3, 1, 0.2)); at = lambda u, v, d=0.0: (M @ np.array([u, v, d, 1.0]))[:3]; A = np.arange(24) * math.pi / 12 + math.pi / 2                    # noqa: E731
    for s, d, col in ((1.0, 0.0, "#6a4a80"), (0.80, 0.14, "#8a6a98"), (0.62, 0.28, "#b8a0c0")):
        k.T("white", t.flat_([at(r * s * (1.0 if j % 2 == 0 else 0.62) * math.cos(a), r * s * (1.0 if j % 2 == 0 else 0.62) * math.sin(a), d) for j, a in enumerate(A)], M[:3, 2]), col)
    [k.P(rod(at(e * r * 0.15 - r * 0.06, r * 0.05 + b, 0.40), at(e * r * 0.15 + r * 0.06, r * 0.05 - b, 0.40), 0.07), "#4a2a58") for e in (-1, 1) for b in (-r * 0.06, r * 0.06)]


# =============================================================================================== the city that sinks
def dride(k, key, f):
    M = k.M; k.M = None; o = (0.0, 0.0, -3.75); dome(k, o, 150.0, [(-20, "#ffcf80"), (-3, "#ffb878"), (4, "#ff9a7a"), (12, "#e8809a"), (23, "#a870c0"), (38, "#5a58b8"), (58, "#2f3a90"), (90, "#1a2058")], n=36)
    G = R(21); plane(k, (0, -3.75), 6.0, 149.0, -30.0, ["#a8684a", "#b87858", "#c88a68", "#d89a78", "#e8ae88", "#f0c098"], n=36); spots = []; y0 = -30.0
    for i in range(700):                                                     # houses toward the west, lower where one could bump into them
        q, a = G.uniform(26, 138), math.radians(G.uniform(195, 345)); x, z = q * math.sin(a), -3.75 + q * math.cos(a); w, d = G.uniform(8, 14), G.uniform(8, 14)
        if len(spots) >= 62 or any(abs(x - u) < (w + e) / 2 + 1.5 and abs(z - v) < (d + g) / 2 + 1.5 for u, v, e, g in spots):
            continue
        spots.append((x, z, w, d)); h = G.uniform(9, 17) + 0.13 * q
        with k.here(0, 0, 0, y0):
            house(k, x, z, w, d, h, HOUSES[i % 7], ("#c8503a", "#8a4a6a", "#e07a3a", "#5a9a98")[i % 4], i, face=(1.0, 0.0))
    from build_floor4_sky import clump
    for i, (x, y, z, r) in enumerate(((-42, 24, -26, 8), (-55, 36, 22, 10), (-38, 52, 4, 9), (-70, 48, -40, 13), (-48, 70, -14, 10), (-66, 78, 30, 13), (-36, 88, -30, 8), (-52, 96, 8, 11), (-88, 66, 0, 14), (-90, 30, 52, 14), (-96, 26, -58, 15))):
        clump(k, x, y, z, r, ("#fff4ec", "#ffd8d0", "#e8a8c0"), i, 5)
    for i in range(46):                                                      # and on the outside of the sky, clouds: from above it is a small blue planet
        a, e = G.uniform(0, 360), G.uniform(8, 88); p = np.array(o) + dirs(a, e) * 151.5; n = dirs(a, e); u = unit(np.cross(n, [0.1, 1, 0.2])); v = np.cross(n, u); w = G.uniform(9, 24); b = np.arange(12) * math.pi / 6; k.glow(t.flat_([p + (u * math.cos(q) * w + v * math.sin(q) * w * 0.42) * (1 + 0.14 * math.sin(3 * q + i)) for q in b], n, False), ("#fff4ec", "#d8d8ff")[i % 3 == 0], 0.95)
    k.M = M

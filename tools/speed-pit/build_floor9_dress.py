"""build_floor9_dress - the small stories of BLOCK PARTY, room by room, and the five parties of the lift. Nothing solid here but what gives cover."""
import math

import numpy as np

import build_floor4_dress as d4
import build_floor9_parts as pt
import build_floor9_sky as night
from build_floor9_parts import CREAM, GOLD, GRAB, MINT, ORANGE, PINK, RED, SKYB, UP3, VIOLET, WEAK, fan  # noqa: F401
from pitkit import frame, mf, octa, rgb, rod, unit  # noqa: F401

FOLK = (("stand", PINK), ("dance", GRAB), ("robe", "#7a5ae0"), ("horn", "#e8443a"), ("dance", MINT), ("stand", ORANGE), ("robe", "#2fa8a8"), ("dance", "#ff7ab8"))


def person(k, i, x, z, yaw, y=0.0, h=1.7, both=True, kind=None):
    kd, a = FOLK[i % 8]; s, c = math.sin(math.radians(yaw)), math.cos(math.radians(yaw)); night.paper(k, kind or kd, (x, y, z), (s, 0, c), h, a, ("#3a3a9a", "#8a2a5a", "#e8dcc0", "#2a6a8a")[i % 4], night.SKIN[(i * 5) % 6], ("#3a1f3a", "#e8e0f0", "#c84a2a", "#2a3a7a")[(i * 3) % 4], bool(i % 2), both)


def feast(k, x, z, yaw, y=0.0, L=4.2, cloth="#e8443a", seed=0):
    """A long table in the street: cloth, plates, bottles, a cake that somebody has tried already."""
    g = np.random.default_rng(seed + 70)
    with k.here(x, z, yaw, y):
        k.mass(-L / 2, 0, -0.46, L / 2, 0.80, 0.46, ("tin", cloth), ("tin", "#fff4e0"), name="wood table"); n = max(4, int(L / 0.5))
        for s in (-1, 1):
            for i in range(n):                                               # the cloth ends in tongues
                a, b = -L / 2 + L * i / n, -L / 2 + L * (i + 1) / n; k.P(fan([(a, 0.81, s * 0.475), (b, 0.81, s * 0.475), (b, 0.58, s * 0.475), ((a + b) / 2, 0.48, s * 0.475), (a, 0.58, s * 0.475)], (0, 0, s)), (CREAM, GOLD)[i % 2])
        for i in range(int(L / 0.62)):
            u = -L / 2 + 0.4 + 0.62 * i; v = 0.24 * (1 if i % 2 else -1); k.P(mf.lathe([(0.10, 0), (0.17, 0.03)], 9, cap_ends=False).move(u, 0.80, v), "#ffffff"); k.P(mf.sphere(0.085, 6, 4).move(u, 0.86, v), (ORANGE, "#7ac85a", PINK, "#e8c03a")[int(g.integers(0, 4))]); k.P(mf.lathe([(0.05, 0), (0.05, 0.17), (0.02, 0.24), (0.02, 0.31)], 7).move(u + 0.28, 0.80, -v * 0.7), ("#2f9a78", "#e8443a", "#4a6ae0")[i % 3])
        for r, h, c in ((0.27, 0.0, PINK), (0.20, 0.15, CREAM), (0.13, 0.30, PINK)):
            k.P(mf.lathe([(r, 0), (r, 0.15), (0, 0.151)], 11).move(0.1, 0.80 + h, 0), c)
        k.glow(octa((0.1, 1.34, 0), 0.05), GRAB, 1.4)


def pool9(k, x, z, y=0.0, r=1.15, c="#ff5fae"):
    """A paddling pool on a roof, with its captain."""
    k.P(mf.torus(r, 0.17, 16, 6).move(x, y + 0.17, z), c); k.P(mf.torus(r - 0.02, 0.13, 16, 5).move(x, y + 0.40, z), CREAM); k.glow(mf.disc(r - 0.08, 16).move(x, y + 0.36, z), "#5ad8f0", 0.95); k.block((x, y + 0.24, z), (r * 1.7, 0.48, r * 1.7), "rubber pool")
    k.P(mf.sphere(0.20, 9, 6).scale(1.15, 0.75, 1.0).move(x + 0.25, y + 0.46, z - 0.1), GRAB); k.P(mf.sphere(0.12, 8, 6).move(x + 0.40, y + 0.66, z - 0.1), GRAB); k.P(mf.box(0.12, 0.04, 0.09).move(x + 0.54, y + 0.64, z - 0.1), ORANGE); k.P(mf.sphere(0.022, 5, 4).move(x + 0.48, y + 0.71, z - 0.18), "#1a1030")
    k.lamp((x, y + 0.9, z), "#7ae8ff", 5.0, 3.5)


def sofa9(k, x, z, yaw, y=0.0, c="#e86a3a"):
    """Somebody has carried a sofa up nine floors."""
    with k.here(x, z, yaw, y):
        k.mass(-1.05, 0, -0.42, 1.05, 0.44, 0.46, ("tin", c), ("tin", c), name="cloth sofa"); k.mass(-1.05, 0, -0.66, 1.05, 1.0, -0.42, ("tin", c), ("tin", c), name="cloth sofa"); [k.mass(min(s * 1.05, s * 1.28), 0, -0.6, max(s * 1.05, s * 1.28), 0.66, 0.46, ("tin", c), ("tin", "#fff0d0"), name="cloth sofa") for s in (-1, 1)]
        [k.P(mf.box(0.46, 0.40, 0.14).rotate(x=-14).move(q, 0.46, -0.30), t) for q, t in ((-0.65, GRAB), (0.6, "#3fb8b0"))]


def grill9(k, x, z, y=0.0, c="#e8443a"):
    k.P(mf.lathe([(0.10, 0), (0.34, 0.12), (0.38, 0.30)], 9, cap_ends=False).move(x, y + 0.7, z), c); k.glow(mf.disc(0.33, 9).move(x, y + 0.95, z), "#ff8a3a", 1.3); [k.T("iron", rod((x + 0.25 * math.sin(a), y, z + 0.25 * math.cos(a)), (x, y + 0.8, z), 0.02)) for a in (0, 2.1, 4.2)]
    [k.P(mf.cylinder(0.035, 0.24, 6).rotate(z=90).move(x + 0.12, y + 0.98, z - 0.12 + 0.12 * i), "#a8482a") for i in range(3)]; pt.steam(k, x, z, y + 1.0, 1.8, 0.4, "#ffd8c0", 0.3); k.lamp((x, y + 1.6, z), "#ff9a4a", 6, 5)


def crossing(k, x, z, yaw, L, w=2.6, y=0.012):
    """Stripes to walk on, L meters across the street."""
    n = max(1, int(round(L / 4.0)))
    with k.here(x, z, yaw):
        for i in range(n):
            k.decal(((i + 0.5) * L / n - L / 2, y, 0), (0, 1, 0), w, "c_zebra", (0, 0, 1), 0, (0.86, 0.82, 1.0), 0.0, L / n / w)


def dashes(k, a, b, step=5.0, y=0.012):
    a, b = np.array([a[0], y, a[1]], float), np.array([b[0], y, b[1]], float); L = np.linalg.norm(b - a); u = (b - a) / L
    for q in np.arange(1.2, L - 1, step):
        k.decal(a + u * (q + 1.0), (0, 1, 0), 2.0, "c_lane", u, 0, (0.88, 0.82, 1.0), 0.0, 0.22)


def d01(k, key):
    for x, z, yaw in ((-9.6, 8, 90), (-9.6, 24, 90), (-9.6, 38.5, 90), (9.6, 14.5, 270), (9.6, 26, 270), (9.6, 37.5, 270)):
        pt.lamp9(k, x, z, 0.14, yaw)
    for x, z, c in ((-3.1, 8, ORANGE), (3.1, 18, PINK), (-3.1, 19, MINT), (3.1, 32, ORANGE), (-3.1, 34, PINK), (3.1, 43, GOLD), (-3.1, 46, MINT), (1.6, 48, GOLD), (-8.2, 12, PINK), (8.3, 25, MINT)):
        pt.wet(k, x, z, 0, 6.0, 1.7, c)
    for i, (z, q, w, t, g) in enumerate(((5.6, 0, 7.0, "#c8344a", "#ffb86a"), (19.6, 3, 7.5, "#5a34b8", "#ffa04a"), (32.0, 6, 7.0, "#e8443a", "#ffe08a"), (44.2, 1, 7.0, "#1f9a9a", "#8af0e0"))):
        pt.shop(k, -11.86, z, 90, 0.14, w, q, i % 3, t, glow=g)
    for i, (z, q, w, t, g) in enumerate(((5.8, 4, 7.0, "#b01a68", "#ff9ad0"), (18.6, 2, 7.0, "#3f2290", "#d0b0ff"), (31.0, 7, 7.0, "#157040", "#b8ffb0"), (43.6, 5, 7.5, "#123f90", "#a8d0ff"))):
        pt.shop(k, 11.86, z, 270, 0.14, w, q, (i + 1) % 3, t, glow=g)
    k.T("black", mf.box(11.4, 5.9, 0.3).move(0, 16.8, 48.62)); k.card("bb_conga", (0, 19.7, 48.44), (0, 0, -1), 10.8, 5.4); [k.lamp((x, 23.0, 46.6), "#ffb06a", 22.0, 8.0) for x in (-3, 3)]
    pt.neon(k, "note", (0, 9.6, 49.2), (0, 0, -1), 4.6, PINK, 30, 16, r=0.10); pt.neon(k, "eye", (-10.6, 11.0, 13.5), (1, 0, 0), 4.6, MINT, 20, 13, r=0.09, color2=PINK); pt.neon(k, "cone", (10.7, 11.0, 24.0), (-1, 0, 0), 4.4, ORANGE, 20, 13, r=0.09, color2=PINK); pt.neon(k, "glass", (-10.4, 12.0, 39.0), (1, 0, 0), 4.2, PINK, 18, 13, r=0.09, color2=MINT); pt.neon(k, "hand", (10.4, 12.5, 42.0), (-1, 0, 0), 4.4, SKYB, 18, 13, r=0.09)
    for i, (a, b) in enumerate((((-11.0, 9.0, 9), (11.0, 8.4, 11)), ((-10.6, 10.4, 21), (10.8, 9.6, 19)), ((-10.8, 8.6, 33), (10.6, 9.4, 35)))):
        pt.laundry(k, a, b, 1.3, 1.25, i * 7 + 2, 13)
    k.truss((10.4, 0.2, 48.0), (10.4, 21.0, 48.0), 0.9, "steel", "#ffd23a"); k.truss((11.4, 21.0, 48.6), (-4.2, 22.4, 35.6), 0.8, "steel", "#ffd23a"); k.P(mf.box(1.6, 1.7, 1.6).move(10.2, 19.0, 47.6), "#e8443a"); k.glow(fan([(9.38, 19.4, 47.0), (9.38, 19.4, 48.2), (9.38, 20.3, 48.2), (9.38, 20.3, 47.0)], (-1, 0, 0)), "#ffe0a0"); k.T("iron", rod((0.0, 22.0, 39.6), (0.0, 4.3, 39.6), 0.05), "#3a2a5a"); k.P(mf.box(0.5, 0.6, 0.3).move(0, 4.2, 39.6), GRAB); k.halo((0, 3.75, 39.6), 1.6, GRAB, 0.35, (0, 0, -1)); k.lamp((0, 4.4, 38.4), "#ffe08a", 16, 8)
    # life since Tuesday
    pt.chair(k, -0.45, 28.4, 200, 2.88, PINK); pt.chair(k, 0.5, 31.0, 160, 2.88, "#3fb8b0"); pt.plant(k, 0.85, 26.2, 2.88, 1.0, seed=1); pt.plant(k, -0.9, 34.0, 2.88, 1.2, "#4a8ae0", 2); k.open_umbrella((-0.5, 4.75, 28.2), (0.1, 1, 0.1), 1.05, 0, 1.85); k.bulbs((-1.1, 4.4, 25.3), (1.1, 4.3, 35.0), 11, "#ffcf7a", 0.35, 1.4, 5.0, 3, (GOLD, PINK, MINT)); [k.T("wood", rod((x, 2.88, z), (x, 4.45, z), 0.035)) for x, z in ((-1.1, 25.3), (1.1, 35.0))]
    pt.plant(k, -6.0, 16.9, 0.95, 1.7, "#f4ead8", 5); pt.plant(k, 6.3, 7.0, 2.86, 1.2, seed=7); [pt.plant(k, -6.3 + q, 19.9 + 0.7 * i, 1.10, 1.0, ("#d8502e", "#4a8ae0", GOLD)[i % 3], i) for i, q in enumerate((-0.5, 0.4, -0.3))]; person(k, 1, 6.9, 11.5, 250, 2.86, 1.75); person(k, 3, 5.9, 12.6, 230, 2.86, 1.75); night.paper(k, "cat", (6.0, 1.48, 18.2), (-0.8, 0, -0.6), 0.75, "#2a1c4a", both=True); night.paper(k, "sit", (-6.3, 1.52, 34.0), (0.8, 0, -0.6), 1.35, MINT, "#8a2a5a", both=True); person(k, 6, -10.6, 14.6, 120, 0.14); person(k, 0, 10.7, 36.0, 240, 0.14); person(k, 5, 10.3, 36.9, 200, 0.14)
    k.P(mf.lathe([(0.10, 0), (0.34, 0.12), (0.38, 0.30)], 9, cap_ends=False).move(-7.6, 0.7, 25.0), "#e8443a"); k.glow(mf.disc(0.33, 9).move(-7.6, 0.95, 25.0), "#ff8a3a", 1.3); [k.T("iron", rod((-7.6 + 0.25 * math.sin(a), 0, 25 + 0.25 * math.cos(a)), (-7.6, 0.8, 25.0), 0.02)) for a in (0, 2.1, 4.2)]; pt.steam(k, -7.6, 25.0, 1.0, 1.8, 0.4, "#ffd8c0", 0.3); k.lamp((-7.6, 1.6, 25.0), "#ff9a4a", 5, 5)
    for x, z in ((3.1, 11.0), (-3.1, 29.5), (3.3, 36.0), (-3.0, 42.2)):
        k.decal((x, 0.012, z), (0, 1, 0), 1.1, "c_manhole", (0, 0, 1)); pt.steam(k, x, z, 0, 3.4, 0.8, "#ffd8f0", 0.26)
    crossing(k, 0, 25.4, 0, 17.6, 2.8, 0.010); crossing(k, 0, 45.2, 0, 17.6, 2.4, 0.010); [dashes(k, (x, 4), (x, 44)) for x in (-4.65, 4.65)]; [k.decal((x, 0.16, z), (0, 1, 0), 1.4, "c_drops", (0, 0, 1), 40 * i) for i, (x, z) in enumerate(((-10.6, 10.5), (10.6, 22.0), (-10.4, 41.0)))]
    for i, (x, z) in enumerate(((-1.7, 47.4), (1.7, 47.4), (-4.2, 6.2), (1.6, 5.2), (-1.6, 5.2))):
        pt.cone9(k, x, z)
    for x, z in ((-10.9, 27.0), (10.9, 10.4)):
        pt.bin9(k, x, z, 0.14)


def d02(k, key):
    for z, y, c in ((53.6, 3.2, MINT), (59.0, 5.6, "#ff9a5a"), (66.4, 6.4, "#ff7ab0"), (73.0, 10.4, MINT), (79.0, 9.0, "#ff9a5a"), (84.4, 13.8, "#ffd08a")):
        k.lamp((0, y, z), c, 17.0, 9.0)
    for i, (z, y) in enumerate(((56.4, 5.2), (59.2, 8.4), (61.6, 6.6), (64.8, 9.6), (68.0, 7.4), (69.6, 11.6), (74.6, 13.0), (77.6, 14.4), (80.2, 12.9))):
        pt.laundry(k, (-2.42, y + 0.2 * (i % 2), z), (2.42, y, z + 0.5 * (i % 3 - 1)), 0.35, 1.0, i * 5 + 1, 4)
    pt.sign(k, 0, (-2.30, 4.6, 54.6), (1, 0, 0), 1.7, "#ff9a5a", 6, 6); pt.sign(k, 5, (2.30, 6.6, 66.8), (-1, 0, 0), 1.8, "#8ab8ff", 6, 6); pt.sign(k, 7, (-2.30, 10.0, 77.0), (1, 0, 0), 1.7, "#a8ffb0", 6, 6)
    pt.neon(k, "fish", (2.36, 3.3, 57.4), (-1, 0, 0), 1.3, MINT, 8, 7, color2=PINK); pt.neon(k, "moon", (-2.36, 8.3, 63.4), (1, 0, 0), 1.6, GRAB, 8, 7, color2=PINK); pt.neon(k, "heart", (2.36, 10.4, 72.6), (-1, 0, 0), 1.3, PINK, 8, 7); pt.neon(k, "drum", (0, 15.2, 86.36), (0, 0, -1), 1.9, ORANGE, 12, 9, color2=MINT)
    for x, z, n, q in ((-2.46, 59.6, 1, 0), (2.46, 71.4, -1, 1), (-2.46, 80.4, 1, 2)):
        k.card("door9:%d" % q, (x, 1.12, z), (n, 0, 0), 1.1, 2.24); k.P(mf.box(1.0, 0.12, 1.5).move(x + n * 0.3, 0, z), "#8a78c8"); k.P(mf.box(0.7, 0.10, 1.6).move(x + n * 0.35, 2.45, z), "#e8443a"); k.glow(octa((x + n * 0.18, 2.32, z), 0.08, 0.10), "#ffe8b0", 1.2); k.lamp((x + n * 0.9, 2.2, z), "#ffc07a", 7.0, 6.0)
    k.card("shutter9", (2.46, 1.3, 60.0), (-1, 0, 0), 2.3, 2.3) if False else k.card("shutter9", (2.46, 1.35, 75.2), (-1, 0, 0), 2.4, 2.4)
    for x, y, z, yaw in ((2.2, 5.0, 59.6, 270), (-2.2, 6.0, 69.6, 90), (2.2, 8.9, 69.0, 270), (-2.2, 11.8, 73.6, 90), (-2.2, 3.4, 78.4, 90)):
        d4.ac(k, x, z, y, yaw, 1.0, 0.7, 0.55, "#c8b8f8", False)
    for x, z0, z1, y, c in ((-2.38, 50.6, 86.4, 3.05, "#d8683a"), (2.38, 50.6, 86.4, 2.75, "#3a9a9a")):
        k.pipe([(x, y, z0), (x, y, z1)], 0.09, c)
    k.decal((-2.47, 1.6, 67.2), (1, 0, 0), 1.7, "g_mouth"); k.decal((2.47, 1.7, 64.4), (-1, 0, 0), 1.6, "g_bolt", aspect=0.5); k.decal((2.47, 5.4, 63.6), (-1, 0, 0), 1.2, "g_eyes", aspect=2.0); k.card("notice9:1", (-2.45, 1.75, 55.4), (1, 0, 0), 0.75, 0.75); k.card("notice9:2", (2.45, 1.6, 79.4), (-1, 0, 0), 0.7, 0.7); k.card("notice9:0", (2.45, 1.7, 53.0), (-1, 0, 0), 0.7, 0.7)
    for x, z in ((0.2, 59.4), (-0.4, 69.8), (0.6, 79.6)):
        k.decal((x, 0.012, z), (0, 1, 0), 1.0, "c_manhole", (0, 0, 1)); pt.steam(k, x, z, 0, 4.2, 0.9, "#c8ffe8", 0.34)
    for z, c in ((54.4, MINT), (61.5, ORANGE), (66.5, PINK), (74.0, MINT), (83.0, GOLD)):
        pt.wet(k, -0.6, z, 0, 3.6, 0.9, c)
    k.bulbs((-2.3, 13.3, 81.4), (2.3, 13.1, 86.2), 9, "#ffcf7a", 0.4, 1.5, 5, 3, (GOLD, PINK, MINT)); pt.plant(k, -2.0, 85.8, 11.0, 1.1, seed=3); pt.plant(k, 2.05, 84.9, 11.0, 0.9, "#4a8ae0", 4); night.paper(k, "cat", (2.05, 3.7, 65.0), (-0.9, 0, -0.4), 0.6, "#2a1c4a", both=True)


def d03(k, key):
    for i, (name, x, z, y, n, c, c2) in enumerate((("eye", -8.6, 96.4, 0, (0.2, 0, 1), PINK, MINT), ("shoe", 7.8, 99.4, 0, (-0.2, 0, 1), ORANGE, None), ("bolt", 4.2, 111.3, 1.5, (0, 0, 1), GRAB, None), ("fish", 5.5, 136.7, 0, (0.1, 0, -1), MINT, PINK), ("glass", -20.5, 138.6, 2.5, (0, 0, -1), PINK, MINT), ("drum", -3.5, 153.7, 0, (0, 0, -1), ORANGE, PINK))):
        s = 2.5; yaw = math.degrees(math.atan2(n[0], n[2])); pt.neon(k, name, (x, y + 1.9, z), n, s, c, 16, 11, r=0.065, color2=c2, board="#2a2468")       # shields made of light: the same shape shines on both sides
        pt.neon(k, name, (x, y + 1.9, z), (-n[0], 0, -n[2]), s, c, 10, 10, r=0.065, color2=c2, halo=0.0, wall=0.2)
        with k.here(x, z, yaw, y):
            k.block((0, 1.75, 0), (s * 1.24, 3.5, 0.3), "metal sign"); [k.T("iron", mf.box(0.14, 0.5, 0.3).move(q, 0, 0)) for q in (-1.1, 1.1)]
    for x, z, y, yaw in ((-11.6, 89.0, 0, 45), (11.8, 102.6, 0, 300), (-9.0, 108.2, 1.5, 30), (-28.8, 114.8, 2.5, 120), (28.8, 92.2, -2, 300), (-13.2, 135.2, 2.5, 230), (10.8, 146.6, 0, 220), (28.6, 152.4, 3.5, 230), (-14.8, 159.0, 0, 90), (12.0, 158.5, 0, 300), (17.2, 132.2, 3.5, 40)):
        pt.lamp9(k, x, z, y, yaw, 3.6, power=24, reach=13)
    d4.ac(k, 10.6, 92.6, 0, 270); d4.ac(k, -27.8, 106.0, 2.5, 90); d4.ac(k, 27.4, 100.6, -2, 270); d4.ac(k, -5.4, 146.0, 0, 90); d4.ac(k, 27.6, 142.0, 3.5, 270); d4.ac(k, -13.4, 137.6, 2.5, 270); d4.cowl(k, -6.0, 102.2); d4.cowl(k, 17.4, 93.0, -2); d4.cowl(k, 9.0, 113.0, 1.5); d4.cowl(k, -26.6, 141.0, 2.5); d4.cowl(k, 10.4, 165.6)
    for x, z, y in ((-12.0, 102.8, 0), (28.6, 110.8, -2), (-26.8, 95.4, 2.5), (18.2, 152.6, 3.5), (-13.0, 165.0, 0)):
        d4.antenna(k, x, z, y, 4.2, 40)
    B = lambda a, b, n=12: k.bulbs(a, b, n, "#ffcf7a", 0.7, 1.8, 6.0, 3, (GOLD, PINK, MINT, GOLD))                                                      # noqa: E731
    B((-11.5, 4.0, 89.4), (11.8, 3.9, 92.0), 16); B((-9.0, 5.2, 108.2), (-14.9, 6.2, 104.4), 7); B((-13.4, 6.2, 135.4), (-27.4, 5.8, 149.0), 12); B((10.6, 3.8, 146.4), (-7.4, 4.0, 134.6), 14); B((-14.6, 3.8, 159.0), (-6.4, 5.4, 164.2), 7); B((11.8, 3.8, 158.4), (6.4, 5.4, 164.2), 6)
    for i, (a, b) in enumerate((((-12.8, 3.0, 101.0), (-15.2, 6.0, 104.0)), ((-8.8, 5.2, 118.0), (-15.2, 6.0, 112.0)), ((12.2, 3.6, 137.0), (16.2, 6.8, 134.4)), ((-12.2, 5.6, 147.6), (-8.0, 3.8, 147.2)))):
        pt.laundry(k, a, b, 0.4, 1.0, i + 3)
    for i, (x, z, y, yaw, w, c) in enumerate(((6.0, 92.6, 0, 0, 3.4, "#ffc46a"), (-5.4, 99.8, 0, 90, 3.0, "#ff9ab8"), (-24.0, 111.4, 2.5, 0, 3.4, "#ffc46a"), (22.2, 98.4, -2, 90, 3.2, "#8af0e0"), (-4.0, 118.6, 1.5, 0, 3.0, "#ff9ab8"), (-17.4, 137.4, 2.5, 90, 3.0, "#ffc46a"), (-2.4, 142.6, 0, 0, 3.2, "#ffd890"), (20.6, 150.2, 3.5, 0, 3.4, "#ff9ab8"), (22.0, 135.4, 3.5, 90, 3.0, "#ffc46a"), (6.2, 153.8, 0, 0, 0.1, "#ffc46a"), (-10.6, 160.6, 0, 90, 3.4, "#8af0e0"))):
        w > 1 and pt.skylight(k, x, z, y, yaw, w, 1.9, color=c, seed=i)
    for x, z, y, yaw in ((0, 100.2, 0, 0), (-8.2, 99.0, 0, 270), (10.2, 97.0, 0, 90), (0, 118.0, 1.5, 0), (-21.4, 113.6, 2.5, 0), (-21.4, 136.4, 2.5, 0), (-14.3, 147.8, 2.5, 0), (2.2, 145.8, 0, 0), (7.0, 142.0, 0, 90), (0, 158.6, 0, 0), (0, 161.2, 0, 0)):     # yellow arrows on the roofs: this way over
        t = math.radians(yaw); k.decal((x, y + 0.02, z), (0, 1, 0), 1.1, "c_chev", (math.cos(t), 0, -math.sin(t)), 0, (1, 1, 1), 0.0, 2.0)
    pt.roundel(k, -22.6, 103.0, 2.5, ((3.2, 3.5, CREAM), (2.4, 3.2, "#e8443a"), (0.0, 0.9, GRAB))); pt.roundel(k, 26.0, 104.2, -2.0, ((2.6, 2.9, CREAM), (1.7, 2.6, "#5a34b8"), (0.0, 0.8, MINT)))
    # the big signs of the far side: they show the way over the street
    for x, y, z, cell, w, yaw in ((-20, 2.5, 148.8, "bb_train", 9.0, 180), (23.5, 3.5, 153.2, "bb_hush", 9.0, 200)):
        with k.here(x, z, yaw, y):
            k.T("black", mf.box(w + 0.4, w / 2 + 0.4, 0.24).move(0, 2.6, -0.14)); k.card(cell, (0, 2.8 + w / 4, 0), (0, 0, 1), w, w / 2); [k.T("iron", mf.beam((q, 0, -0.35), (q, 2.8 + w / 2, -0.35), 0.18, 0.18), "#5a4ab0") for q in (-w * 0.4, w * 0.4)]; k.card(cell, (0, 2.8 + w / 4, -0.28), (0, 0, -1), w, w / 2, tint=(0.3, 0.25, 0.5)); [k.lamp((q, 3.0 + w / 2, 2.0), "#ffd0a0", 12, 7) for q in (-w * 0.25, w * 0.25)]
    pt.neon(k, "arrow", (0, 8.4, 163.9), (0, 0, -1), 0.1, GRAB, 0) if False else None; k.neon([(-1.6, 5.2, 163.92), (-1.6, 6.4, 163.92), (0, 7.4, 163.92), (1.6, 6.4, 163.92), (1.6, 5.2, 163.92)], MINT, 14, 10, (0, 0, -1), False, 0.06); pt.neon(k, "moon", (0, 7.8, 164.4), (0, 0, -1), 2.6, GRAB, 22, 13, r=0.07, color2=PINK); [k.card("plan9", (s * 3.9, 2.2, 164.36), (0, 0, -1), 3.0, 1.5) for s in (-1, 1)]; [k.lamp((s * 3.6, 3.4, 162.8), "#c8fff0", 14, 8) for s in (-1, 1)]
    for i, (x, z, y, yaw) in enumerate(((-9.4, 90.0, 0, 60), (-8.4, 90.6, 0, 200), (24.8, 94.0, -2, 230), (25.8, 94.6, -2, 250), (26.0, 137.0, 3.5, 250), (-15.0, 145.4, 2.5, 330))):
        person(k, i, x, z, yaw, y)
    for x, z, y, s in ((-3, 93.5, 0, 0), (6.5, 95, 0, 1), (-20, 101, 2.5, 2), (21, 99, -2, 3), (1.5, 143.5, 0, 4), (-22.5, 140, 2.5, 5), (21.5, 146, 3.5, 6), (3, 156, 0, 7), (-8, 162, 0, 8), (0, 116, 1.5, 9)):
        d4.puddle(k, x, z, y + 0.01, 1.1 + 0.12 * (s % 4), s)
    pool9(k, 3.9, 96.6, 0, 1.15); person(k, 2, 5.7, 95.9, 250, 0); person(k, 3, 2.6, 98.2, 150, 0); sofa9(k, 11.7, 93.4, 270, 0, "#e86a3a"); grill9(k, 10.7, 95.6, 0); person(k, 5, 9.9, 94.9, 120, 0)
    k.mass(-29.4, 2.5, 107.4, -28.0, 3.0, 112.6, ("planks", "#c87a4a"), ("tin", "#5a3a4a"), name="wood planter"); [pt.plant(k, -28.7 + 0.25 * (i % 2 * 2 - 1), 107.9 + 0.82 * i, 2.72, 0.95, ("#d8502e", GOLD, "#4a8ae0")[i % 3], 30 + i, ("#3aa870", "#7ac85a", "#e8443a")[i % 3]) for i in range(6)]; person(k, 6, -26.9, 110.4, 270, 2.5)
    for i, (x, z, w) in enumerate(((-22.4, 142.2, 10), (-20.6, 141.8, 0), (-18.8, 142.0, 350))):          # the cinema on the roof shows a train that is on its way
        pt.chair(k, x, z, w, 2.5, (PINK, "#3fb8b0", ORANGE)[i]); i != 1 and night.paper(k, "sit", (x, 2.94, z), (0.0, 0, 1), 1.3, (MINT, GRAB, PINK)[i], "#3a2a6a", night.SKIN[i + 1], both=True)
    feast(k, -4.6, 136.3, 0, 0, 3.6, "#7a4ac8", 1); [person(k, i, x, z, w, 0) for i, x, z, w in ((1, -6.0, 135.2, 20), (4, -3.4, 137.5, 190), (3, -2.2, 135.4, 330))]; sofa9(k, 28.7, 138.2, 270, 3.5, "#3fa8b8"); grill9(k, 28.3, 144.8, 3.5, "#ffc23a"); person(k, 0, 27.2, 144.2, 90, 3.5); person(k, 1, 27.0, 145.6, 110, 3.5)
    pt.chair(k, -10.2, 91.4, 40, 0, PINK); pt.chair(k, 26.4, 96.4, 240, -2, "#3fb8b0"); pt.plant(k, -11.8, 93.6, 0, 1.3, seed=8); pt.plant(k, 28.6, 98.0, -2, 1.4, GOLD, 9)


def d04(k, key):
    for i, (a, b) in enumerate(((168.0, 185.0), (186.2, 203.0), (204.2, 217.4))):
        for j, z in enumerate(np.arange(a + 1.2, b - 0.8, 2.15)):            # pictures over the windows
            for s in (-1, 1):
                q = ("sg:%d" % ((i * 3 + j + (s > 0) * 4) % 8), "bb_train", "ad_cat9")[(j + i) % 3] if (j + (s > 0)) % 2 == 0 else "sg:%d" % ((j * 5 + i) % 8); k.card(q, (s * 1.49, 2.31, z), (-s, -0.25, 0), 1.0, 0.44)
        for z in np.arange(a + 1.0, b - 0.6, 1.05):                          # straps to hold on to: every one swings a little differently
            for s in (-1, 1):
                t = 0.10 * math.sin(z * 3.1 + s); k.T("leather", rod((s * 1.12, 1.98, z), (s * 1.12 + t * 0.3, 1.74, z + t), 0.014)); k.glow(mf.torus(0.065, 0.014, 8, 3).rotate(x=90).move(s * 1.12 + t * 0.3, 1.68, z + t), GRAB, 0.95)
        for z in (a + 3.6, (a + b) / 2, b - 3.6):
            k.T("brass", mf.cylinder(0.028, 2.6, 6, False).move(0.86 * (1 if int(z) % 2 else -1), 0, z))
    for z, s, q in ((184.9, -1, 0), (184.9, 1, 1), (186.32, 1, 2), (202.9, -1, 2), (204.32, 1, 0), (220.8, -1, 1)):
        pass
    k.suitcase(0.75, 0.5, 0.26, 0, -0.85, 0.0, 175.2, 88); k.suitcase(0.65, 0.45, 0.26, 1, -0.86, 0.5, 175.25, 92); k.suitcase(0.7, 0.5, 0.26, 2, 0.88, 0.0, 192.2, 91); pt.plant(k, 0.98, 206.2, 0, 1.1, seed=11); k.suitcase(0.7, 0.5, 0.26, 1, 0.9, 0.0, 213.0, 86)
    for i, (s, z) in enumerate(((-1, 170.2), (1, 180.2), (-1, 199.5), (1, 216.2), (1, 195.8))):          # passengers made of paper: they never look up
        night.paper(k, "sit" if i != 2 else "cat", (s * 1.08, 0.53 if i != 2 else 0.53, z), (-s, 0, 0.15), 1.3 if i != 2 else 0.6, (PINK, "#4a6ae0", "#2a1c4a", ORANGE, "#7a3ac0")[i], "#3a2a6a", night.SKIN[i], ("#3a1f3a", "#e8e0f0", "#c84a2a", "#2a3a7a", "#e8e0f0")[i])
    for z in (184.2, 202.2):                                                  # the emergency brake: everybody wants to pull it
        k.P(mf.box(0.06, 0.42, 0.34).move(1.47, 1.02, z), "#e8443a"); k.T("brass", rod((1.42, 1.22, z), (1.36, 1.40, z), 0.025))
    for z, c in ((172, PINK), (182, MINT), (191, ORANGE), (200, SKYB), (209, PINK), (218, GOLD)):
        pt.soft(k, 0, z, 0, 3.4, 0.9, c, 0.16, 0.02)


def foam(k, x, z, r, n=6, seed=0, y=0.0):
    g = np.random.default_rng(seed)
    for i in range(n):
        a = g.uniform(0, 6.28); d = r * math.sqrt(g.uniform(0, 1)); q = g.uniform(0.16, 0.36); k.P(mf.sphere(q, 7, 5).move(x + d * math.sin(a), y + q * g.uniform(0.2, 0.9), z + d * math.cos(a)), ("#ffffff", "#e8f4ff", "#ffe8f4")[i % 3])


def d05(k, key):
    for i, (x, z, n) in enumerate(((-4.0, 223.0, 9), (4.0, 223.0, 8), (-3.9, 228.1, 8), (3.9, 227.6, 6), (-3.8, 231.8, 9), (3.8, 231.0, 7), (-3.9, 234.9, 10), (3.9, 235.1, 9), (0, 226.8, 5), (0.2, 231.9, 5))):
        foam(k, x, z, 0.55, n, i)
    k.card("sg:6", (0, 2.75, 235.94), (0, 0, -1), 1.6, 0.0001) if False else None
    pt.neon(k, "heart", (2.9, 2.1, 235.9), (0, 0, -1), 1.0, PINK, 5, 5); pt.neon(k, "moon", (-2.9, 2.1, 235.9), (0, 0, -1), 1.0, MINT, 5, 5); k.card("neonwall", (-4.42, 2.4, 231.75), (1, 0, 0), 0.0001, 0.0001) if False else None
    [k.card("notice9:%d" % q, (x, 1.9, 222.06), (0, 0, 1), 0.8, 0.8) for q, x in ((0, -2.4), (1, 2.4), (2, 3.5))]; k.card("sg:3", (-4.44, 1.9, 231.75), (1, 0, 0), 1.6, 0.8); k.card("sg:4", (4.44, 2.0, 234.8), (-1, 0, 0), 1.5, 0.75); k.card("ad_cat9", (4.44, 1.9, 223.1), (-1, 0, 0), 1.5, 0.75)
    pt.laundry(k, (-4.3, 3.05, 225.6), (4.3, 3.05, 226.6), 0.18, 0.75, 3, 9); pt.laundry(k, (4.3, 3.05, 231.4), (-4.3, 3.05, 232.2), 0.18, 0.75, 9, 9)
    k.mass(3.66, 0, 230.74, 4.5, 1.96, 231.56, ("tin", "#e8443a"), ("tin", "#ffe0a0"), name="metal machine"); k.card("shelfstuff:0", (3.64, 1.26, 231.15), (-1, 0, 0), 0.70, 1.0); k.glow(mf.box(0.02, 0.10, 0.70).move(3.65, 1.80, 231.15), "#fff0c8", 1.2); k.P(mf.box(0.03, 0.20, 0.50).move(3.65, 0.36, 231.15), "#2a1c4a")      # sells soap, chips and one sock
    k.mass(1.45, 0.12, 225.4, 2.35, 0.74, 226.0, ("tin", "#5ad8f0"), ("tin", "#2a5a8a"), name="metal cart", under=True); [k.P(mf.sphere(0.24, 7, 5).scale(1.1, 0.8, 1.0).move(1.65 + 0.21 * i, 0.80 + 0.07 * (i % 2), 225.62 + 0.16 * (i % 2)), (PINK, GOLD, "#ffffff", ORANGE)[i]) for i in range(4)]; [k.T("black", mf.sphere(0.06, 6, 4).move(x, 0.06, z)) for x in (1.55, 2.25) for z in (225.5, 225.9)]
    for i, z in enumerate((227.6, 228.6, 230.0, 231.2)):                     # folded piles on the island; the last one is a cat
        if i < 3:
            [k.P(mf.box(0.42, 0.09, 0.34).move(0.05 * (j % 2), 1.05 + 0.09 * j, z), (PINK, GOLD, MINT, "#5a8ae0", CREAM)[(i + j) % 5]) for j in range(3 + i % 2)]
        else:
            night.paper(k, "cat", (0, 1.05, z), (0, 0, -1), 0.5, "#2a1c4a", both=True)
    for y, r, c in ((0.5, 0.16, "#e8443a"), (1.2, 0.12, "#3fb8b0"), (1.9, 0.2, GOLD)):                     # pipes behind the wall
        k.pipe([(5.7, y, 227.75), (5.7, y, 230.25)], r, c)
    k.T("steel", mf.torus(0.34, 0.05, 12, 5).rotate(z=90).move(5.45, 1.25, 229.0), "#e8443a"); k.lamp((5.0, 2.2, 229.0), "#ff7a5a", 9, 5); pt.soft(k, -2.0, 229, 0, 9, 1.4, "#ffd8f0", 0.25, 0.02); pt.soft(k, 2.0, 229, 0, 9, 1.4, "#d8fff8", 0.25, 0.02)


def d06(k, key):
    for x, z, yaw in ((-22.6, 251.6, 45), (22.6, 251.6, 315), (-22.6, 277.4, 135), (22.6, 277.4, 225), (-8.6, 243, 90), (8.6, 286, 270), (-24.5, 243, 90), (24.5, 286, 270)):
        pt.lamp9(k, x, z, 0.14, yaw)
    for x, z, yaw, w, q, d, t, g in ((-20.0, 236.72, 0, 7.5, 1, 0, "#1f9a9a", "#8af0e0"), (-4.9, 236.72, 0, 6.0, 6, 1, "#ffffff", "#e8fff0"), (5.4, 236.72, 0, 6.0, 5, 2, "#5a8ae0", "#e8fff0"), (24.9, 236.72, 0, 5.6, 4, 0, "#b01a68", "#ff9ad0"), (-24.9, 292.28, 180, 5.6, 0, 1, "#c8344a", "#ffb86a"), (19.0, 292.28, 180, 8.0, 3, 2, "#e8443a", "#ffa04a"),
                                 (-27.8, 247.0, 90, 8.0, 2, 1, "#3f2290", "#d0b0ff"), (-27.8, 282.0, 90, 8.0, 7, 0, "#157040", "#b8ffb0"), (27.8, 247.0, 270, 8.0, 0, 2, "#e87a2a", "#ffd08a"), (27.8, 282.0, 270, 8.0, 5, 1, "#123f90", "#a8d0ff")):
        pt.shop(k, x, z, yaw, 0.14, w, q, d, t, glow=g, power=12)
    pt.neon(k, "shoe", (24.8, 12.0, 290.6), (0, 0, -1), 5.0, ORANGE, 26, 15, r=0.11, color2=PINK); pt.neon(k, "eye", (-26.4, 13.0, 246.5), (1, 0, 0), 5.5, PINK, 26, 15, r=0.11, color2=MINT); pt.neon(k, "glass", (26.4, 12.0, 247.0), (-1, 0, 0), 5.2, MINT, 26, 15, r=0.11, color2=PINK); pt.neon(k, "hand", (-26.4, 11.5, 282.0), (1, 0, 0), 5.0, GRAB, 26, 15, r=0.11); pt.neon(k, "drum", (0, 11.0, 291.6), (0, 0, -1), 6.0, ORANGE, 36, 18, r=0.12, color2=PINK); pt.neon(k, "heart", (-0.5, 9.0, 237.6), (0, 0, 1), 3.6, PINK, 22, 13, r=0.09)
    k.T("black", mf.box(10.4, 5.4, 0.3).move(18.8, 8.6, 291.2)) if False else None; k.T("black", mf.box(10.4, 5.4, 0.3).move(-18.0, 10.6, 238.3)); k.card("bb_hush", (-18.0, 13.3, 238.47), (0, 0, 1), 9.8, 4.9); [k.lamp((x, 16.5, 240.5), "#c8e8ff", 20, 8) for x in (-21, -15)]
    for x, z, yaw, L in ((0, 254.6, 0, 20), (0, 274.4, 0, 20), (-23.4, 264.5, 90, 13), (23.4, 264.5, 90, 13)):
        crossing(k, x, z, yaw, L, 2.8)
    dashes(k, (-21, 264.5), (-12, 264.5)); dashes(k, (12, 264.5), (21, 264.5)); [k.decal((x, 0.014, z), (0, 1, 0), 1.3, "c_manhole", (0, 0, 1)) for x, z in ((-11, 262), (10, 268), (3, 257))]
    for i, (x, z, r) in enumerate(((2.5, 261.0, 2.4), (-3.4, 267.2, 2.0), (6.6, 266.5, 1.5), (-7.4, 260.0, 1.6), (0.5, 270.6, 1.4))):   # strawberry jam
        n = 14; g = np.random.default_rng(i); t = np.arange(n) * 2 * math.pi / n; q = r * g.uniform(0.62, 1.05, n); k.P(fan([(x + a * math.sin(b), 0.02, z + a * math.cos(b)) for a, b in zip(q, t)], UP3), "#e8283a"); k.glow(fan([(x + r * 0.3 + 0.35 * a * math.sin(b) * 0.4, 0.028, z + r * 0.2 + 0.2 * a * math.cos(b)) for a, b in zip(q, t)], UP3), "#ff8a90")
    for x, z, yaw, c in ((-12, 258.5, 90, PINK), (12, 270.5, 90, MINT), (-8, 276, 0, ORANGE), (8, 252, 0, PINK), (17, 261, 90, ORANGE), (-18, 268, 90, MINT), (0, 285, 0, GOLD), (0, 244, 0, MINT), (4, 275.5, 0, GRAB), (-4, 253.6, 0, PINK)):
        pt.wet(k, x, z, yaw, 6.5, 2.0, c)
    for a, b in (((-26, 10.4, 254), (26, 10.8, 275)), ((-26, 10.6, 275), (26, 10.0, 254))):                  # wires over the crossing with lamps on them
        k.bulbs(a, b, 22, "#ffcf7a", 1.6, 3.0, 8.0, 4, (GOLD, PINK, MINT, GOLD))
    for i, (x, z, yaw) in enumerate(((-24.6, 253.0, 60), (-25.6, 252.2, 80), (25.2, 276.6, 260), (24.2, 280.0, 250), (-23.0, 285.8, 120), (-13.0, 289.6, 160), (14.6, 289.2, 200), (15.6, 289.8, 190), (-12.2, 240.0, 20))):
        person(k, i + 2, x, z, yaw, 0.14)
    feast(k, -5.4, 246.6, 14, 0.14, 4.8, "#e8443a", 2); [person(k, i, x, z, w, 0.14) for i, x, z, w in ((1, -7.6, 247.9, 160), (3, -3.6, 247.8, 200), (4, -6.4, 245.0, 10), (7, -4.0, 244.6, 350))]
    feast(k, 5.4, 286.6, 350, 0.14, 4.0, "#3f7ae0", 3); [person(k, i, x, z, w, 0.14) for i, x, z, w in ((6, 4.0, 288.0, 160), (1, 6.8, 287.9, 200))]
    for i, (u, v) in enumerate(((0, 0), (0, 1), (-0.5, 2), (0.5, 2), (0, 3), (-0.5, 4), (0.5, 4), (0, 5))):      # chalk on the sidewalk: hop, hop
        x, z, c = 3.4 + 0.86 * u, 241.2 + 0.86 * v, (PINK, GRAB, MINT, "#ffffff")[i % 4]; [k.P(fan([(x + a, 0.155, z + b), (x + a + w, 0.155, z + b), (x + a + w, 0.155, z + b + d), (x + a, 0.155, z + b + d)], UP3), c) for a, b, w, d in ((-0.4, -0.4, 0.8, 0.07), (-0.4, 0.33, 0.8, 0.07), (-0.4, -0.4, 0.07, 0.8), (0.33, -0.4, 0.07, 0.8))]
    person(k, 3, 6.6, 243.2, 215, 0.14, 1.75); k.P(mf.lathe([(0.16, 0), (0.20, 0.16), (0.36, 0.165)], 10, cap_ends=False).move(5.7, 0.14, 242.5), "#3a2a6a"); [k.P(mf.disc(0.05, 6).move(5.64 + 0.07 * i, 0.27, 242.46 + 0.05 * (i % 2)), GOLD) for i in range(3)]      # he has played the same tune since Tuesday, people pay him to stop
    for a, b, n in (((-26.0, 6.6, 238.6), (-8.6, 5.2, 243.0), 11), ((-8.6, 5.2, 243.0), (8.6, 4.9, 247.6), 12), ((8.6, 4.9, 247.6), (9.6, 6.8, 238.0), 7), ((8.6, 5.2, 286.0), (-9.8, 6.8, 291.2), 12), ((8.6, 5.2, 286.0), (24.5, 5.2, 286.0), 10)):      # lamps over the sidewalks: here the party begins
        k.bulbs(a, b, n, "#ffcf7a", 0.6, 2.4, 7.0, 3, (GOLD, PINK, MINT, ORANGE))
    with k.here(-7.6, 288.6, 165, 0.14):                                     # the photo machine: four feet, one picture
        k.mass(-0.95, 0, -0.55, 0.95, 2.15, 0.45, ("tin", "#ff5fae"), ("tin", "#ffe0a0"), name="metal booth"); k.P(mf.box(1.15, 1.35, 0.05).move(-0.28, 0.62, 0.48), "#5a2a9a"); [k.P(mf.box(0.16, 1.35, 0.03).move(-0.72 + 0.29 * i, 0.62, 0.52), "#7a4ac8") for i in range(4)]; k.T("black", mf.box(1.15, 0.60, 0.03).move(-0.28, 0.02, 0.46)); [k.P(mf.box(0.09, 0.56, 0.05).move(-0.68 + 0.26 * i, 0.03, 0.50), (PINK, PINK, "#4a6ae0", "#4a6ae0")[i]) for i in range(4)]; [k.P(mf.box(0.12, 0.08, 0.16).move(-0.68 + 0.26 * i, 0.02, 0.54), ("#e8443a", "#e8443a", "#2a1c4a", "#2a1c4a")[i]) for i in range(4)]
        [k.card("notice9:%d" % i, (0.62, 1.72 - 0.44 * i, 0.47), (0, 0, 1), 0.40, 0.40) for i in range(3)]; k.glow(mf.box(1.8, 0.16, 0.04).move(0, 2.02, 0.47), "#fff0c8", 1.25); k.lamp((0, 2.2, 1.3), "#ffd0e8", 9, 5)
    [pt.steam(k, x, z, 0.0, 3.2, 0.7, "#d8c8ff", 0.26) for x, z in ((-11, 262), (10, 268))]
    pt.roundel(k, 0, 264.5, 0, ((9.0, 9.5, GRAB), (10.1, 10.3, CREAM), (4.6, 5.0, "#ff5fae")), 40)
    for x, z, h, i in ((-24.6, 240.6, 5.6, 1), (-14.0, 246.8, 5.0, 2), (24.8, 243.2, 5.2, 3), (-25.6, 287.4, 5.4, 4), (11.6, 283.2, 5.2, 5), (24.6, 283.4, 5.8, 6), (8.6, 247.6, 4.8, 7)):
        pt.tree(k, x, z, 0.14, h, i, ("#2f9a78", "#58b060", "#2a8a9a")[i % 3])
    for kind, x, z, yaw, c, roll, y in (("sedan", 9.6, 260.4, 40, "#ffc23a", 0, 0), ("bubble", -9.8, 268.8, 300, "#e86aa8", 0, 0), ("sedan", 23.0, 258.6, 20, "#3fb8b0", 0, 0), ("wagon", -23.4, 270.6, 70, "#f08a3a", 0, 0)):      # they got stuck in it
        pt.car(k, kind, x, z, yaw, c, y, roll=roll); q = np.arange(12) * math.pi / 6; k.P(fan([(x + 2.4 * math.sin(a) * (1 + 0.2 * math.sin(3 * a)), 0.018, z + 2.0 * math.cos(a) * (1 + 0.2 * math.cos(2 * a))) for a in q], UP3), "#e8283a")
    for x, z, yaw in ((-10.6, 278.6, 180), (10.6, 250.4, 0)):                # masts with an arm over the street
        with k.here(x, z, yaw):
            k.T("iron", mf.lathe([(0.26, 0), (0.2, 0.5), (0.12, 0.8), (0.12, 7.6)], 8, cap_ends=False), "#3a3f8a"); k.T("iron", mf.beam((0, 7.4, 0), (0, 7.4, 7.0), 0.16, 0.16), "#3a3f8a"); k.block((0, 3.8, 0), (0.4, 7.6, 0.4), "metal mast")
            for j, zz in enumerate((3.4, 6.4)):
                k.P(mf.box(0.62, 1.6, 0.42).move(0, 5.7, zz), GRAB); [k.glow(mf.disc(0.19, 10).rotate(x=90).move(0, 7.0 - 0.48 * i, zz + 0.22), ("#ff3a4a", "#5a4020", "#1a5a3a")[i] if j == 0 else ("#5a2030", "#ffc23a", "#1a5a3a")[i], 1.2) for i in range(3)]
    for x, z in ((-3.2, 289.4), (3.2, 289.4), (-3.2, 239.8), (3.2, 239.8)):
        pt.cone9(k, x, z, 0.14 if z > 270 or z < 251 else 0)
    [pt.bin9(k, x, z, 0.14) for x, z in ((-22.0, 239.0), (22.6, 290.0))]


def d07(k, key):
    k.card("plan9", (-1.9, 1.7, 298.50), (0, 0, -1), 0.0001, 0.0001) if False else None
    for i in range(12):                                                      # the panel: many buttons, somebody pressed them all
        k.glow(mf.disc(0.035, 7).rotate(x=-90).move(-1.62 + 0.13 * (i % 3), 1.05 + 0.13 * (i // 3), 298.49), GRAB if i % 5 else WEAK, 1.1)
    k.P(mf.box(0.5, 0.72, 0.03).move(-1.49, 0.92, 298.50), "#a8602a"); k.card("sg:4", (1.9, 1.75, 298.50), (0, 0, -1), 0.9, 0.45); pt.plant(k, -2.1, 298.1, 0, 0.9, GOLD, 12); k.bulbs((-2.4, 2.95, 293.3), (2.4, 2.95, 298.3), 8, "#ffcf7a", 0.12, 1.0, 4.0, 3); k.bulbs((2.4, 2.95, 293.3), (-2.4, 2.95, 298.3), 8, "#ffcf7a", 0.12, 1.0, 4.0, 3)


def d08(k, key):
    for x in (15.5, 21.7):
        k.lamp((x, 2.1, 295.9), "#ffd08a", 16.0, 8.0); k.glow(mf.sphere(0.12, 7, 5).move(x, 2.28, 295.9), "#fff0c8", 1.3); k.halo((x, 2.28, 295.9), 0.8, "#ffb45a", 0.4)
    for x, z, c in ((14.5, 294.9, "#3fb8b0"), (17.6, 294.8, PINK)):          # buckets, sponges, a radio
        k.P(mf.lathe([(0.17, 0), (0.22, 0.36)], 9, cap_ends=False).move(x, 0, z), c); foam(k, x, z, 0.10, 4, int(x), 0.24)
    k.card("radio", (19.8, 0.28, 294.86), (0, 0, 1), 0.55, 0.42); k.P(mf.box(0.6, 0.48, 0.2).move(19.8, 0.03, 294.74), "#3a2a6a"); k.bulbs((14.2, 2.45, 294.55), (23.0, 2.45, 294.55), 10, "#ffcf7a", 0.22, 1.2, 5, 3, (GOLD, PINK, MINT)); pt.plant(k, 22.5, 294.9, 0, 0.8, seed=14)


def d09(k, key):
    for x, z, yaw in ((46.4, 287.0, 0), (62.6, 303.2, 270), (35.4, 303.0, 90), (44.0, 314.9, 180), (54.5, 314.9, 180)):
        pt.lamp9(k, x, z, 0, yaw, 4.6, "#ffa04a", 34, 15)
    for (x, z, yaw), c in zip(((38.2, 311.8, 135), (59.8, 311.8, 225), (59.8, 290.2, 315), (38.2, 288.6, 45)), (PINK, MINT, ORANGE, VIOLET)):
        s, t = math.sin(math.radians(yaw)), math.cos(math.radians(yaw)); k.lamp((x + s * 3.2, 4.0, z + t * 3.2), c, 34, 12); pt.pool(k, x + s * 3.6, z + t * 3.6, 2.8, c, 0.35)
        with k.here(x, z, yaw):
            k.neon([(-1.9, 0.75, 0.85), (-1.9, 7.45, 0.85), (1.9, 7.45, 0.85), (1.9, 0.75, 0.85)], c, 0, 0, (0, 0, 1), True, 0.05, 0.02)
    for a, b, h in (((44.5, 307.0), (40.2, 309.6), "#ff5fae"), ((54.5, 305.5), (57.6, 309.4), "#7dffd0"), ((55.5, 295.0), (58.0, 292.4), "#ff9a3a"), ((43.0, 296.4), (40.4, 291.0), "#a070ff")):
        P = [np.array([a[0] + (b[0] - a[0]) * t + 0.5 * math.sin(t * 9), 0.04, a[1] + (b[1] - a[1]) * t + 0.4 * math.cos(t * 7)]) for t in np.linspace(0, 1, 9)]; [k.P(mf.beam(tuple(p), tuple(q), 0.09, 0.05), h) for p, q in zip(P[:-1], P[1:])]
    with k.here(38.4, 300.0, 90):                                            # the mixing desk: forty sliders, all on full
        k.mass(-1.35, 0, -0.45, 1.35, 0.86, 0.45, ("tin", "#3a2a7a"), ("tin", "#5a4ac8"), name="metal desk"); k.P(mf.box(2.6, 0.16, 0.72).rotate(x=-10).move(0, 0.86, 0.0), "#2a1c4a")
        for i in range(12):
            for j in range(3):
                k.glow(mf.box(0.09, 0.05, 0.09).move(-1.16 + 0.21 * i, 1.03 - 0.035 * j, 0.22 - 0.2 * j), (PINK, GRAB, MINT, ORANGE)[(i + j) % 4], 1.15)
        k.lamp((0, 1.7, -0.3), "#ffb0d8", 7, 4)
    person(k, 4, 37.1, 299.6, 90, 0, 1.7); person(k, 2, 36.9, 300.7, 80, 0, 1.6)
    n = 20; [k.P(fan([(49 + r * math.sin(2 * math.pi * i / n), y, 301.2 + r * math.cos(2 * math.pi * i / n)) for i in range(n)], UP3), c) for r, y, c in ((2.3, 0.02, "#ffb86a"), (2.0, 0.03, "#7a4ac8"))]
    pt.roundel(k, 49, 301.2, 0, ((3.2, 3.5, "#ff5fae"), (5.0, 5.2, "#7dffd0"), (7.4, 7.6, "#ff9a3a")), 36); pt.skylight(k, 44.4, 291.0, 0, 0, 3.2, 1.8, color="#ff9ab8", seed=1); pt.skylight(k, 56.6, 303.4, 0, 90, 3.2, 1.8, color="#ffc46a", seed=2); pt.skylight(k, 41.6, 299.6, 0, 90, 3.0, 1.8, color="#8af0e0", seed=3)
    d4.ac(k, 62.4, 295.6, 0, 270); d4.ac(k, 35.2, 291.6 + 9.2, 0, 90); d4.cowl(k, 52.6, 287.4); d4.cowl(k, 62.6, 306.8); d4.antenna(k, 34.8, 315.0, 0, 5.0, 30); pt.tank9(k, 62.0, 299.2, 0, 1.4, 2.2, 3.2) if False else None
    B = lambda a, b: k.bulbs(a, b, 16, "#ffcf7a", 1.0, 2.2, 7.0, 3, (GOLD, PINK, MINT, GOLD)); B((39.0, 7.6, 311.0), (59.0, 7.6, 311.0)); B((39.0, 7.6, 289.6), (59.0, 7.6, 291.0)); B((39.0, 7.6, 311.0), (39.0, 7.6, 289.6)); B((59.0, 7.6, 311.0), (59.0, 7.6, 291.0))          # noqa: E731
    pt.neon(k, "note", (49.0, 4.6, 315.7), (0, 0, -1), 0.1, PINK, 0) if False else None
    for i, (x, z, yaw) in enumerate(((62.6, 293.4, 270), (62.8, 297.8, 270), (47.0, 314.6, 180), (62.8, 308.0, 260))):
        person(k, i + 1, x, z, yaw)
    for x, z, s in ((45, 298.4, 1), (52, 306.6, 2), (57.6, 299.2, 3), (41, 304.6, 4)):
        d4.puddle(k, x, z, 0.012, 1.2, s)


def square(k, key, C, lit):
    cx, cz = C; at = lambda q, r: (cx + r * math.sin(math.radians(q)), cz + r * math.cos(math.radians(q))); R = ((180, 0.0), (225, 0.0), (270, 2.0), (315, 4.0), (0, 5.0), (45, 4.0), (90, 2.0), (135, 0.0))      # noqa: E731
    P = [np.array([at(q + e, 40.5)[0], y + 5.2, at(q + e, 40.5)[1]]) for q, y in R for e in (-8, 8)]                                                       # lamps on wires all round
    for i in range(16):
        k.bulbs(P[i], P[(i + 1) % 16], 9 if i % 2 else 7, "#ffcf7a", 0.8, 3.0 if lit else 2.0, 8.0, 4, (GOLD, PINK, MINT, ORANGE))
    for i, (q, y) in enumerate([v for v in R if v[0]]):                      # people at the edges of the roofs
        for j in range(4 if lit else 2):
            e = (-9, 9, -5.5, 5.5)[j]; x, z = at(q + e, 37.5 + 1.2 * (j % 2)); person(k, i * 3 + j, x, z, (q + 180) % 360, y, 1.75)
    N = ("drum", "eye", "note", "hand", "heart", "bolt", "moon", "fish"); H = (PINK, MINT, ORANGE, GRAB, PINK, SKYB, GRAB, MINT)
    for i in range(1, 8):                                                    # neon on the towers round the square
        q = 9 + 18 * (2 * i + (i > 3)) + 0; x, z = at(q, 48.6); pt.neon(k, N[i], (x, 9.0 + 5 * (i % 3), z), (cx - x, 0, cz - z), 8.0, H[i], 60 if lit else 40, 24, r=0.17, color2=H[(i + 3) % 8])
    for q, y in ((225, 0.0), (135, 0.0), (315, 4.0), (45, 4.0)):             # tanks on the back of the roofs
        x, z = at(q - 6, 39.4); pt.tank9(k, x, z, y, 1.5, 2.3, 1.7, (1.1, 0.95, 0.9) if lit else (0.95, 0.9, 1.1))
    for i in range(14 if lit else 7):                                        # confetti
        x, z = at(i * 26, 24 if i % 2 else 9.5 + i); k.decal((x, -11.93, z), (0, 1, 0), 3.2, "c_drops", (0, 0, 1), 37 * i)
    for i in range(12):
        x, z = at(15 + 30 * i, 28); pt.wet(k, x, z, 15 + 30 * i, 11, 3.0, (PINK, ORANGE, MINT, GOLD)[i % 4], 0.45, -11.93, i)
    for q in (22.5, 112.5, 202.5, 292.5):                                     # parked drums in the street: he has pulled them out of the ground
        x, z = at(q, 23.5); k.P(mf.lathe([(1.5, 0), (2.0, 1.4), (1.7, 3.2)], 14, cap_ends=False).move(x, -12, z), ("#e8443a", "#3fb8b0", "#ffc23a", "#c84ac0")[int(q // 90)]); k.P(mf.disc(1.68, 14).move(x, -8.8, z), CREAM); k.T("brass", mf.torus(1.74, 0.08, 14, 4).move(x, -8.8, z)); k.block((x, -10.4, z), (3.2, 3.2, 3.2), "wood drum")
    z0 = cz - 45.0                                                           # the first roof: people have made themselves at home, the best seats in the city
    for i, (x, z, w) in enumerate(((-7.6, 5.0, 25), (-6.4, 4.2, 15), (-8.6, 6.2, 35), (8.8, 4.2, 330)) if not lit else ((-7.6, 4.4, 25), (-8.6, 5.6, 35), (8.8, 4.2, 330))):
        pt.chair(k, cx + x, z0 + z, w, 0, (PINK, "#3fb8b0", GRAB, ORANGE)[i % 4])
    pt.plant(k, cx - 10.2, z0 + 5.0, 0, 1.4, seed=21); pt.plant(k, cx + 10.2, z0 + 3.6, 0, 1.2, "#4a8ae0", 22); k.open_umbrella((cx - 7.4, 2.3, z0 + 4.6), (0.1, 1, 0.05), 1.3, 0, 2.3); night.paper(k, "sit", (cx - 6.4, 0.46, z0 + 4.2), (0.3, 0, 1), 1.35, MINT, "#3a2a6a", both=True); night.paper(k, "cat", (cx - 8.8, 0.95, z0 + 9.0), (0.6, 0, 1), 0.6, "#2a1c4a", both=True); person(k, 3, cx + 9.6, z0 + 5.4, 350, 0, 1.75); person(k, 0, cx - 10.0, z0 + 12.4, 20, 0, 1.75)
    for i in range(3):                                                       # snacks for a long evening
        k.P(mf.box(0.46, 0.34, 0.46).move(cx - 9.9, 0.34 * i, z0 + 7.0 - 0.05 * i), ("#e8443a", "#ffe0a0", "#e8443a")[i])
    k.P(mf.lathe([(0.20, 0), (0.30, 0.42)], 9, cap_ends=False).move(cx - 9.9, 1.02, z0 + 6.9), "#fff0e0"); [k.P(mf.sphere(0.08, 6, 4).move(cx - 9.9 + 0.16 * math.sin(2.4 * i), 1.46 + 0.05 * (i % 3), z0 + 6.9 + 0.16 * math.cos(2.4 * i)), "#fff0b0") for i in range(9)]
    for i, (q, y) in enumerate(R[1:]):
        x, z = at(q + 3.7, 40.2); q and pt.skylight_flat(k, x, z, y, q, 3.0, 1.8, color=("#ffc46a", "#ff9ab8", "#8af0e0")[i % 3], power=24)          # behind, flat: not where the ropes come down
    for s in (-1, 1):
        pt.skylight_flat(k, cx + s * 8.8, cz - 36.2, 0, 0, 3.2, 1.8, color=("#ffc46a", "#ff9ab8")[s > 0], power=24)
    k.decal((cx, 0.02, cz - 40.0), (0, 1, 0), 1.3, "c_chev", (1, 0, 0), 0, (1, 1, 1), 0.0, 2.0)
    if lit:
        for i in range(16):
            x, z = at(22.5 * i + 5, 27 + 6 * (i % 3)); y = 6 + 3.2 * (i % 5); k.glow(mf.sphere(0.7, 9, 6).scale(1, 1.2, 1).move(x, y, z), (PINK, GOLD, MINT, ORANGE, VIOLET)[i % 5], 0.95); k.glow(rod((x, y - 0.8, z), (x, y - 3.0, z), 0.02), CREAM)


def d10(k, key):
    square(k, key, (49.0, 361.5), False)


def d11(k, key):
    square(k, key, (49.0, 461.5), True)


# =============================================================================================== five parties, three to ten seconds each
def room(k, wall, floor, lamp, w=9.0, d=9.5, h=4.3, low=None):
    """A room behind the lift, seen from the door: floor, walls, ceiling. The door is at x = 2 in the south wall."""
    q = lambda P, n, c: k.glow(fan(P, n), c); a, c, b = -w / 2, d / 2, w / 2; e = rgb(wall)                                                              # noqa: E731
    q([(a, 0.01, -c), (b, 0.01, -c), (b, 0.01, c), (a, 0.01, c)], UP3, floor); q([(a, 0, c), (b, 0, c), (b, h, c), (a, h, c)], (0, 0, -1), e); q([(a, 0, -c), (a, 0, c), (a, h, c), (a, h, -c)], (1, 0, 0), e * 0.86); q([(b, 0, -c), (b, 0, c), (b, h, c), (b, h, -c)], (-1, 0, 0), e * 0.80); q([(a, h, -c), (b, h, -c), (b, h, c), (a, h, c)], (0, -1, 0), e * 0.62)
    for u, v in ((a, 1.1), (2.9, b)):
        for s, n in ((-c - 0.02, 1),):
            q([(u, 0, s), (v, 0, s), (v, h, s), (u, h, s)], (0, 0, n), e * 0.7); q([(u, 0, s - 0.02), (v, 0, s - 0.02), (v, h, s - 0.02), (u, h, s - 0.02)], (0, 0, -n), "#3a2050")
    q([(1.1, 2.4, -c - 0.02), (2.9, 2.4, -c - 0.02), (2.9, h, -c - 0.02), (1.1, h, -c - 0.02)], (0, 0, 1), e * 0.7); q([(1.1, 2.4, -c - 0.04), (2.9, 2.4, -c - 0.04), (2.9, h, -c - 0.04), (1.1, h, -c - 0.04)], (0, 0, -1), "#3a2050")
    low and [q([(a, 0.02, c - 0.02), (b, 0.02, c - 0.02), (b, 0.9, c - 0.02), (a, 0.9, c - 0.02)], (0, 0, -1), low), q([(a + 0.02, 0.02, -c), (a + 0.02, 0.02, c), (a + 0.02, 0.9, c), (a + 0.02, 0.9, -c)], (1, 0, 0), rgb(low) * 0.86)]
    for i in range(8):                                                       # wallpaper
        u = a + 0.56 + i * 1.12; q([(u, 0.92, c - 0.01), (u + 0.5, 0.92, c - 0.01), (u + 0.5, h, c - 0.01), (u, h, c - 0.01)], (0, 0, -1), np.clip(e * 1.16 + 0.03, 0, 1)); v = -c + 0.6 + i * 1.18; q([(a + 0.01, 0.92, v), (a + 0.01, 0.92, v + 0.5), (a + 0.01, h, v + 0.5), (a + 0.01, h, v)], (1, 0, 0), np.clip(e * 0.98, 0, 1)); q([(b - 0.01, 0.92, v), (b - 0.01, 0.92, v + 0.5), (b - 0.01, h, v + 0.5), (b - 0.01, h, v)], (-1, 0, 0), np.clip(e * 0.92, 0, 1))
    k.lamp((0, h - 0.5, 0), lamp, 34.0, 12.0)


def floor_(k, Q, c, y=0.02):
    """Flat pieces (x, z, width, depth) on the floor of a party."""
    [k.glow(fan([(x, y, z), (x + w, y, z), (x + w, y, z + d), (x, y, z + d)], UP3), c, 0.95) for x, z, w, d in Q]


def crowd_(k, rows, h=1.7, kind=None):
    for i, (x, z, yaw) in enumerate(rows):
        person(k, i, x, z, yaw, 0.0, h * (0.92 + 0.05 * (i % 4)), False, kind)


def p1(k):
    """The dance school for ghosts of old raincoats: mirror ball, squares of light."""
    room(k, "#c83a9a", "#3a1f7a", PINK); [k.glow(fan([(-4 + 1.6 * i, 0.02, -4 + 1.6 * j), (-2.5 + 1.6 * i, 0.02, -4 + 1.6 * j), (-2.5 + 1.6 * i, 0.02, -2.5 + 1.6 * j), (-4 + 1.6 * i, 0.02, -2.5 + 1.6 * j)], UP3), ("#ff5fae", "#ffd21e", "#7dffd0", "#7a5ae0")[(i * 3 + j) % 4], 0.85) for i in range(5) for j in range(5) if (i + j) % 2 == 0]
    k.glow(mf.sphere(0.42, 10, 7).move(0.5, 2.55, -0.6), "#f4f8ff"); k.halo((0.5, 2.55, -0.6), 1.5, "#ffffff", 0.35); k.glow(rod((0.5, 2.9, -0.6), (0.5, 3.3, -0.6), 0.02), "#2a1c4a"); [k.light_beam((0.5, 2.55, -0.6), (0.5 + 4 * math.sin(a), 0.4, -0.6 + 4 * math.cos(a)), 0.05, 0.5, (PINK, MINT, GRAB)[i % 3], 0.24, 0.0, 1) for i, a in enumerate(np.arange(6) * 1.05)]
    crowd_(k, [(-3.2, 2.2, 150), (-1.4, 1.0, 165), (0.4, 1.9, 185), (2.2, 1.4, 200), (-3.9, -0.4, 110), (-2.4, -1.4, 130), (3.8, -0.8, 250), (3.4, 2.6, 215), (-0.8, 3.4, 180), (1.4, 3.6, 190)], kind="robe"); k.card("neonwall", (-4.42, 1.75, -2.6), (1, 0, 0), 2.6, 1.3); pt.neon(k, "note", (-0.6, 1.9, 4.7), (0, 0, -1), 1.7, GRAB, 0, r=0.05); pt.neon(k, "shoe", (4.44, 1.9, -1.2), (-1, 0, 0), 1.4, MINT, 0, r=0.045)


def p2(k):
    """A birthday under water: the fish have hats, the guests hold their breath."""
    room(k, "#1f86b8", "#125a8a", "#8ae8ff", low="#d8b878")
    floor_(k, [(-4.4 + 1.1 * i, -4.7 + 1.18 * j, 1.1, 1.18) for i in range(8) for j in range(8) if (i + j) % 2], "#1a78a8"); floor_(k, [(-4.0 + 1.9 * i, -3.9 + 1.7 * j + 0.5 * (i % 2), 0.9, 0.16) for i in range(4) for j in range(4)], "#8ae8ff", 0.03)
    with k.here(0.9, -3.5, 0, 0.0, scale=1.25):
        g = np.random.default_rng(2)
        for i in range(9):                                                       # fish with party hats
            x, y, z = (-3.4 + 0.95 * i) % 6.4 - 3.8, 0.9 + 1.7 * ((i * 0.37) % 1), 3.9 - 0.5 * (i % 4); c = (ORANGE, PINK, GRAB, "#7dffd0", "#ff7a5a")[i % 5]; s = 0.34 + 0.12 * (i % 3); e = 1 if i % 2 else -1; Q = [(x + e * a * s, y + b * s, z) for a, b in ((-1, 0), (-0.4, 0.5), (0.4, 0.42), (0.75, 0.05), (1.25, 0.5), (1.25, -0.5), (0.75, -0.05), (0.4, -0.42), (-0.4, -0.5))]
            k.glow(fan(Q[:4] + Q[6:], (0, 0, -1)), c); k.glow(fan([Q[3], Q[4], Q[5], Q[6]], (0, 0, -1)), rgb(c) * 0.8); k.glow(mf.disc(0.07, 7).rotate(x=-90).move(x - e * 0.5 * s, y + 0.12 * s, z - 0.02), "#ffffff"); k.glow(mf.disc(0.035, 6).rotate(x=-90).move(x - e * 0.54 * s, y + 0.12 * s, z - 0.03), "#1a1030"); k.glow(fan([(x - 0.12, y + 0.44 * s, z - 0.01), (x + 0.12, y + 0.44 * s, z - 0.01), (x, y + 0.44 * s + 0.32, z - 0.01)], (0, 0, -1)), (GRAB, PINK)[i % 2])
        for i in range(16):
            k.glow(mf.disc(0.05 + 0.05 * g.random(), 8).rotate(x=-90).move(g.uniform(-4, 2.7), g.uniform(0.4, 3.1), g.uniform(2.0, 4.4)), "#c8f8ff")
        [night.paper(k, "plant", (x, 0, z), (0, 0, -1), h, "#e8a05a", both=False) for x, z, h in ((-4.0, 4.2, 2.0), (2.7, 4.3, 2.3), (-4.1, 0.4, 1.6), (2.7, 1.8, 1.5), (0.4, 4.5, 1.3))]; [k.card("win:4", (-4.27, 1.7, z), (1, 0, 0), 1.5, 1.5) for z in (-3.0, -0.8, 1.4)]; [k.light_beam((x, 3.3, 2), (x + 0.8, 0.0, 3), 0.2, 0.8, "#c8f8ff", 0.25, 0.0, 1) for x in (-3, -0.5, 2)]


def p3(k):
    """The cat turns nine for the last time. Everybody has come."""
    room(k, "#f0a040", "#b84a3a", "#ffd08a", low="#e8683a")
    floor_(k, [(-3.9, -3.9, 7.8, 7.4)], "#8a2a5a", 0.015); floor_(k, [(-3.6, -3.6, 7.2, 6.8)], "#e8683a", 0.025); floor_(k, [(-3.0, -3.0, 6.0, 5.6)], "#c8443a", 0.035); floor_(k, [(-2.7 + 1.2 * i, -2.6 + 1.1 * j, 0.42, 0.42) for i in range(5) for j in range(3)], GRAB, 0.045)
    with k.here(1.3, -3.9, 0, 0.0, scale=1.45):
        k.P(mf.box(5.4, 0.12, 1.1).move(-0.6, 0.8, 3.4), CREAM); [k.P(mf.box(0.1, 0.8, 0.1).move(x, 0, 3.4), "#7a3a2a") for x in (-3.1, 1.9)]; [k.P(mf.cylinder(r, 0.26, 14).move(-0.6, 0.92 + 0.26 * i, 3.4), c) for i, (r, c) in enumerate(((0.62, PINK), (0.46, CREAM), (0.30, PINK)))]
        for i in range(9):
            a = i * 0.7; x, z = -0.6 + 0.22 * math.sin(a), 3.4 + 0.22 * math.cos(a); k.glow(rod((x, 1.70, z), (x, 1.88, z), 0.014), CREAM); k.glow(octa((x, 1.93, z), 0.03, 0.05), "#ffd21e", 1.4)
        k.halo((-0.6, 1.9, 3.2), 0.9, "#ffb03a", 0.4, (0, 0, -1)); C = ("#2a1c4a", CREAM, "#e8683a", "#8a8ab8", "#5a2a3a")
        for i, (x, y, z, h, n) in enumerate(((-0.6, 0.0, 4.3, 2.6, (0, 0, -1)), (-2.6, 0.92, 3.5, 0.75, (0, 0, -1)), (1.3, 0.92, 3.5, 0.7, (0, 0, -1)), (-1.7, 0.92, 3.3, 0.6, (0, 0, -1)), (0.6, 0.92, 3.6, 0.65, (0, 0, -1)), (-4.0, 0, 1.6, 1.2, (1, 0, -0.4)), (-4.0, 0, -0.4, 1.0, (1, 0, 0)), (2.0, 0, 2.6, 1.3, (-1, 0, -0.4)), (2.05, 0, 3.6, 1.0, (-1, 0, 0)), (-3.9, 0, 3.6, 1.4, (0.7, 0, -0.7)))):
            night.paper(k, "cat", (x, y, z), n, h, C[i % 5]); n = unit(np.array(n, float)); u = np.cross(UP3, n); p = np.array([x, y, z]) + u * 0.03 * h + n * 0.05; k.glow(fan([p + u * -0.10 * h + UP3 * 0.65 * h, p + u * 0.10 * h + UP3 * 0.65 * h, p + UP3 * 0.95 * h], n), (GRAB, PINK, MINT)[i % 3])
        for i in range(8):
            x, y, z = -3.8 + 0.8 * i, 2.35 + 0.2 * (i % 2), 4.2 - (i % 3) * 0.4; k.glow(mf.sphere(0.24, 8, 6).scale(1, 1.2, 1).move(x, y, z), (PINK, MINT, "#ff5a4a", VIOLET)[i % 4]); k.glow(rod((x, y - 0.3, z), (x + 0.1, y - 1.0, z), 0.01), CREAM)


def p4(k):
    """Two refrigerators get married. The toaster is crying."""
    room(k, "#5ab888", "#d8f0b0", "#f0ffc0", low="#fff4e0")
    floor_(k, [(-4.5 + 1.0 * i, -4.75 + 1.0 * j, 1.0, 1.0) for i in range(9) for j in range(9) if (i + j) % 2], "#a8e0a0"); floor_(k, [(-0.65, -4.7, 2.2, 5.4)], "#e8443a", 0.03); floor_(k, [(-0.55, -4.7, 0.12, 5.4), (1.33, -4.7, 0.12, 5.4)], GRAB, 0.04)
    with k.here(1.3, -4.3, 0, 0.0, scale=1.4):
        [night.paper(k, "fridge", (x, 0.35, 3.7), (0, 0, -1), 2.2, c) for x, c in ((-1.25, CREAM), (0.05, "#2a1c4a"))]; k.glow(fan([(-1.75, 2.62, 3.66), (-0.75, 2.62, 3.66), (-0.95, 2.95, 3.66), (-1.25, 2.72, 3.66), (-1.55, 2.95, 3.66)], (0, 0, -1)), "#ffffff"); k.glow(fan([(-0.25, 2.56, 3.66), (0.35, 2.56, 3.66), (0.27, 2.98, 3.66), (-0.17, 2.98, 3.66)], (0, 0, -1)), "#e8443a"); k.P(mf.box(3.6, 0.35, 1.2).move(-0.6, 0, 3.9), "#ff9ac0")
        for i in range(15):                                                      # an arch of flowers
            a = math.pi * i / 14; k.glow(mf.sphere(0.20, 7, 5).move(-0.6 - 1.95 * math.cos(a), 0.5 + 2.5 * math.sin(a), 4.3), (PINK, CREAM, GRAB, "#ff7a5a")[i % 4])
        crowd_(k, [(-4.0, 2.6, 110), (-4.0, 1.4, 100), (-4.1, 0.2, 90), (2.05, 2.7, 250), (2.1, 1.7, 260), (-3.2, 3.6, 130), (-2.9, 4.6, 150), (2.0, 4.6, 210)]); k.P(mf.box(0.7, 0.5, 0.4).move(1.2, 0.55, 3.2), "#c8c8e8"); k.P(mf.box(0.7, 0.55, 0.5).move(1.2, 0, 3.2), "#ff9ac0"); [k.glow(fan([(1.2 + s * 0.16, 0.72, 2.97), (1.2 + s * 0.10, 0.60, 2.97), (1.2 + s * 0.22, 0.60, 2.97)], (0, 0, -1)), SKYB) for s in (-1, 1)]; [k.glow(mf.disc(0.05, 7).rotate(x=-90).move(1.2 + s * 0.16, 0.86, 2.98), "#1a1030") for s in (-1, 1)]; g = np.random.default_rng(4); [k.glow(fan([(x, 0.03, z), (x + 0.12, 0.03, z + 0.03), (x + 0.09, 0.03, z + 0.09)], UP3), (PINK, GRAB, "#ff7a5a")[i % 3]) for i, (x, z) in enumerate(g.uniform((-3.8, 0.6), (2.1, 5.0), (30, 2)))]; pt.neon(k, "heart", (-0.6, 2.0, 6.42), (0, 0, -1), 1.5, PINK, 0, r=0.05)


def p5(k):
    """The quiet party of DEAD AIR: everybody faces the wall, a metronome with a lock says when to breathe."""
    room(k, "#3a4a9a", "#2a2a6a", "#b0c0ff", low="#2a3478")
    floor_(k, [(-4.4, -4.6 + 0.9 * j, 8.8, 0.10) for j in range(11)], "#4a4a9a"); floor_(k, [(-4.4 + 1.1 * i, -4.6, 0.06, 9.2) for i in range(9)], "#4a4a9a", 0.03)
    with k.here(1.3, -3.7, 0, 0.0, scale=1.4):
        k.glow(fan([(-1.7, 0, 3.6), (0.5, 0, 3.6), (0.0, 2.9, 3.6), (-1.2, 2.9, 3.6)], (0, 0, -1)), "#8a5a3a"); k.glow(fan([(-1.35, 0.4, 3.57), (0.15, 0.4, 3.57), (-0.2, 2.6, 3.57), (-1.0, 2.6, 3.57)], (0, 0, -1)), "#2a1a3a"); k.glow(rod((-0.6, 0.5, 3.52), (-0.1, 2.5, 3.52), 0.03), CREAM); k.glow(mf.box(0.34, 0.3, 0.06).move(-0.28, 1.7, 3.50), "#ff5a7a"); k.glow(mf.box(0.5, 0.42, 0.08).move(-0.6, 0.55, 3.46), GOLD); k.glow(mf.torus(0.17, 0.045, 10, 4, 180).rotate(x=-90).move(-0.6, 0.97, 3.46), "#c8d0e8")
        for i, (x, z, yaw) in enumerate(((-3.9, 3.8, 0), (-2.9, 4.2, 0), (1.1, 4.2, 0), (2.0, 4.0, 0), (2.1, 2.8, 60), (-4.0, 2.2, 300), (-4.1, 0.6, 270), (2.1, 1.6, 90))):       # their backs
            s, c = math.sin(math.radians(yaw)), math.cos(math.radians(yaw)); night.paper(k, "robe", (x, 0, z), (-s, 0, -c), 1.7 + 0.06 * (i % 3), "#6a78c8", s="#4a58a8", hair="#4a58a8")
        k.card("bb_hush", (-4.08, 1.6, 1.6), (1, 0, 0), 2.8, 1.4); k.card("notice9:0", (2.23, 1.5, 3.4), (-1, 0, 0), 1.0, 1.0); night.paper(k, "horn", (1.6, 0, 1.7), (-0.8, 0, 0.5), 1.1, "#e8443a", "#3a2a6a", hair=PINK)


def _p(f):
    def g(k, x, z, y):
        with k.here(x, z, 0, y):
            f(k)
    return g


PARTIES = [_p(f) for f in (p1, p2, p3, p4, p5)]

"""build_floor7_dress - DEAD ON TOUR: what stands in the rooms 01 to 04, room by room; their lamps and their small stories. (05 to 07: _dress2; 08 to 11: _dress3.)"""
import math

import numpy as np

import pitkit as pk
from pitkit import frame, look_rotation, mf, octa, rgb, rod, smoothstep, unit  # noqa: F401
import build_floor7_sky as sky
import build_floor7_things as t7
from build_floor7_sky import painted, round_
from build_floor7_things import GLOW, GRAB, awning, bench, coffin, crowd, face, fence, flat3, hearse, hill, lantern, mound, open_grave, pumpkin, sofa, tomb, tree, tube_, van, win  # noqa: F401


def clear(k, x, z, r=0.9, but=()):
    """No mark near this place: a stone may stand here."""
    return all(math.hypot(m["x"] - x, m["z"] - z) > r for n, m in k.cur.marks.items() if m["y"] is None and n.rstrip("0123456789") not in but)


def field(k, x0, z0, x1, z1, f, look, step=3.0):
    """A piece of land outside a yard, lit like the yard, nobody walks there."""
    X, Z = np.linspace(x0, x1, max(2, int(round((x1 - x0) / step)) + 1)), np.linspace(z0, z1, max(2, int(round((z1 - z0) / step)) + 1)); G = np.array([(x, float(f(x, z)), z) for x in X for z in Z]); n = len(Z); I = [q for i in range(len(X) - 1) for j in range(n - 1) for a in [i * n + j] for q in ((a, a + 1, a + n + 1), (a, a + n + 1, a + n))]; m = mf.from_triangles(G, np.array(I), smooth=True); m.UV = np.float32(m.P[:, [0, 2]]); m = m if m.N[:, 1].mean() > 0 else m.flip(); k.skin(m, look)


def neon_shape(k, kind, x, y, s, color, dead="#4a4470", z=0.10, power=3.0):
    """Neon without a word; about half of its tubes gave up."""
    o = lambda cx, cy, rx, ry=None, a0=0, a1=360, n=10: [(cx + rx * math.cos(math.radians(a)), cy + (ry or rx) * math.sin(math.radians(a))) for a in np.linspace(a0, a1, n)]                                                                # noqa: E731
    S = {"bone": [[(-0.6, -0.1), (0.6, -0.1)], [(-0.6, 0.1), (0.6, 0.1)], o(-0.75, 0.18, 0.18, None, 20, 270), o(-0.75, -0.18, 0.18, None, 90, 340), o(0.75, 0.18, 0.18, None, 270, 520), o(0.75, -0.18, 0.18, None, 200, 450)],
         "hat": [[(-0.8, -0.3), (0.8, -0.3)], [(-0.45, -0.3), (-0.4, 0.5), (0.4, 0.5), (0.45, -0.3)], [(-0.43, -0.1), (0.43, -0.1)]], "note": [o(-0.35, -0.45, 0.2, 0.15), o(0.4, -0.35, 0.2, 0.15), [(-0.15, -0.42), (-0.15, 0.5), (0.6, 0.6), (0.6, -0.32)]],
         "eye": [o(0, 0, 0.8, 0.42, 0, 180), o(0, 0, 0.8, 0.42, 180, 360), o(0, 0, 0.24)], "scissors": [o(-0.35, -0.5, 0.2), o(0.35, -0.5, 0.2), [(-0.25, -0.33), (0.35, 0.7)], [(0.25, -0.33), (-0.35, 0.7)]],
         "foot": [o(0.0, -0.35, 0.42, 0.30, 180, 360), [(-0.42, -0.35), (-0.36, 0.7)], [(0.42, -0.35), (0.05, 0.05), (0.02, 0.7)], o(-0.05, -0.30, 0.16, 0.10, 200, 340, 6)], "mug": [[(-0.45, 0.4), (-0.35, -0.5), (0.35, -0.5), (0.45, 0.4), (-0.45, 0.4)], o(0.52, -0.05, 0.22, 0.25, -90, 90, 7), o(-0.15, 0.6, 0.1, 0.2, 200, 360, 6), o(0.15, 0.7, 0.1, 0.2, 20, 180, 6)],
         "coffin": [[(-0.25, -0.8), (0.25, -0.8), (0.45, 0.35), (0.25, 0.8), (-0.25, 0.8), (-0.45, 0.35), (-0.25, -0.8)], [(-0.16, 0.2), (0.16, 0.2)], o(0, 0.02, 0.15, 0.12, 200, 340, 6)], "worm": [[(-0.9 + 1.8 * u, 0.25 * math.sin(7 * u)) for u in np.linspace(0, 0.8, 14)], o(0.75, 0.05, 0.24), o(0.75, 0.12, 0.34, None, 0, 180)]}[kind]
    for i, line in enumerate(S):
        P = [(x + s * a, y + s * b, 0.0) for a, b in line]
        if i % 2 == 0:
            k.neon(P, color, power if i == 0 else 0, 6.0 if s < 2 else 16.0, (0, 0, 1), wall=z, r=0.028 * max(1.0, 1.15 * s))
        else:
            [k.T("iron", rod(np.array(a) + [0, 0, z], np.array(b) + [0, 0, z], 0.028 * max(1.0, 1.15 * s)), dead) for a, b in zip(P[:-1], P[1:])]


def shovel(k, x, y, z, s=1.0, blade="#98a6b4", handle="#b87a42", spin=0.0, seed=0):
    """Hangs on a wall (the wall is the plane z = 0)."""
    with k.here(x, z, 0, y, roll=spin, scale=s):
        k.T("wood", rod((0, -0.35, 0.06), (0, 0.62, 0.06), 0.026), handle); k.T("wood", mf.box(0.22, 0.05, 0.05).move(0, 0.62, 0.06), handle); k.T("wood", mf.box(0.05, 0.12, 0.04).move(0.09, 0.52, 0.06), handle); k.T("wood", mf.box(0.05, 0.12, 0.04).move(-0.09, 0.52, 0.06), handle)
        o = [[(-0.13, -0.34), (0.13, -0.34), (0.14, -0.62), (0.0, -0.78), (-0.14, -0.62)], [(-0.16, -0.36), (0.16, -0.36), (0.18, -0.70), (-0.18, -0.70)], [(-0.07, -0.34), (0.07, -0.34), (0.08, -0.80), (0.0, -0.88), (-0.08, -0.80)]][seed % 3]; k.T("steel", mf.extrude_xy(o, 0.03).move(0, 0, 0.06), blade); k.T("steel", mf.extrude_xy([(a * 0.7, b * 0.97 - 0.02) for a, b in o], 0.032).move(0, 0, 0.066), rgb(blade) * 1.25)


# =============================================================================================== 01
def hotel(k):
    """HOTEL INFERIOR as it stands over the graveyard: only its front, all of it south of the lobby."""
    W, R, D, z = "#8a5a9a", "#3f3f86", "#5a3a72", 55.5; far = k.far; box = lambda x, y, w, h, d, c: far(mf.box(w, h, d).move(x, y, z - d / 2), c)                       # noqa: E731
    box(0, 0, 25, 12.6, 0.3, W); [box(x, 0, 5.4, h, 1.3, W) for x, h in ((-10.6, 15.4), (10.6, 14.2))]; box(0.6, 0, 6.2, 17.6, 1.0, W); [box(0, y, 25.4, 0.34, 0.6, D) for y in (4.2, 8.4, 12.4)]; [box(x, h - 0.4, 6.0, 0.5, 1.7, D) for x, h in ((-10.6, 15.4), (10.6, 14.2), (0.6, 17.6))]
    for x, h, w, r, lean in ((-10.6, 15.6, 6.4, 7.2, -0.5), (10.6, 14.4, 6.4, 6.0, 0.4), (0.6, 17.8, 7.2, 8.6, 0.6)):       # hats of the towers
        P = [(x - w / 2, h, z - 1.6), (x + w / 2, h, z - 1.6), (x + w * 0.30 + lean * 0.3, h + r * 0.30, z - 1.0), (x + 0.12 + lean, h + r, z - 0.4), (x - 0.12 + lean, h + r, z - 0.4), (x - w * 0.30 + lean * 0.3, h + r * 0.30, z - 1.0)]; far(flat3([P[0], P[1], P[2], P[5]], (0, 0.5, -1)), R); far(flat3([P[5], P[2], P[3], P[4]], (0, 0.2, -1)), R); far(mf.box(0.10, 1.6, 0.1).move(x + lean, h + r - 0.1, z - 0.4), D)
        far(mf.box(1.5, 1.7, 0.7).move(x + lean * 0.15, h + r * 0.16, z - 1.7), W)
    far(flat3([(-12.6, 12.6, z - 0.35), (12.6, 12.6, z - 0.35), (11.2, 15.2, z), (-11.2, 15.2, z)], (0, 0.5, -1)), R); g = np.random.default_rng(8)
    with k.here(0, z, 180, 0):
        for x, y, s in [(q, y, 1.0) for y in (5.3, 9.4) for q in (-6.6, -4.4, 4.4, 6.6)] + [(q + e, y, 1.0) for q in (-10.6, 10.6) for e in (-1.2, 1.2) for y in (5.3, 9.4)] + [(q, 12.7, 1.2) for q in (-10.6, 10.6)] + [(-0.6 + e, y, 1.15) for e in (-1.6, 0, 1.6) for y in (5.3, 9.4)] + [(-0.6, 13.6, 2.0)]:
            zz = 1.32 if abs(abs(x) - 10.6) < 2 else 1.02 if abs(x + 0.6) < 2.8 else 0.32; k.card("win:%d" % int(g.integers(0, 8)), (x, y + 0.8 * s, zz), (0, 0, 1), 0.95 * s, 1.55 * s, off=0.03); far(mf.box(1.2 * s, 0.14, 0.2).move(x, y - 0.06, zz + 0.05), D); far(flat3([(x - 0.6 * s, y + 1.62 * s, zz + 0.06), (x + 0.6 * s, y + 1.62 * s, zz + 0.06), (x, y + 2.05 * s, zz + 0.06)], (0, 0, 1)), D)
    [k.halo((x, y, z - 1.8), 3.0, "#ffb45a", 0.16) for x, y in ((-10.6, 10), (0.6, 15), (10.6, 10))]


def d01(k):
    k.into("01"); f = lambda x, z: 0.30 + 0.055 * max(0, abs(x) - 11) ** 1.25 + 0.25 * math.sin(x * 0.31 + z * 0.23)                     # noqa: E731
    for q in ((-32, -14, -11, 55.4), (11, -14, 32, 55.4)):
        field(k, *q, f, ("grass", "#58b060"))
    field(k, -11, -14, 11, 0, lambda x, z: f(x, z) * 0.6, ("grass", "#58b060"), 3.7); [field(k, a, 46, b, 55.4, f, ("grass", "#58a85e"), 3.6) for a, b in ((-11, -3.9), (3.9, 11))]
    lane = [(float(road(z)), z) for z in np.arange(-1.0, 46.6, 1.9)]; P, I = [], []
    for i, (x, z) in enumerate(lane):                                        # the lane: warm gravel, a hand above the lawn
        w = 1.75 + 0.18 * math.sin(i * 2.1); P += [(x - w, k.gy(x - w, z) + 0.035, z), (x, k.gy(x, z) + 0.06, z), (x + w, k.gy(x + w, z) + 0.035, z)]
        if i:
            a = 3 * i; I += [q for j in (0, 1) for q in ((a - 3 + j, a + j, a + j + 1), (a - 3 + j, a + j + 1, a - 2 + j))]
    m = mf.from_triangles(np.array(P), np.array(I), smooth=True); m.UV = np.float32(m.P[:, [0, 2]]); k.skin(m if m.N[:, 1].mean() > 0 else m.flip(), ("cobble", "#e0a070"))
    # far away
    c = (0, 20); hill(k, c, 108, (7, 17), "#c8506a", seed=3, n=48); H = hill(k, c, 92, (3, 11), "#8f3f74", seed=7, n=48); p = np.array([0, 1, 20]) + 112 * np.array(sky.dirs(322, 6.0)); e = np.array([0, 1, 20.0]); k.glow(round_(p, e, 17), "#fff0b0", 1.1); k.glow(round_(p - unit(e - p) * 1.0, e, 23), "#ffcf70"); k.glow(round_(p - unit(e - p) * 2.0, e, 31), "#ffac5c")
    [t7.cloud(k, e, az, el, 100, w, col, rim, s) for az, el, w, col, rim, s in ((345, 17, 60, "#e8607a", "#ffc070", 1), (20, 24, 52, "#b04a92", "#ff8f7a", 2), (300, 25, 46, "#d85a80", "#ffd080", 3), (60, 15, 44, "#c04a86", "#ff9a70", 4), (150, 20, 60, "#7a3f92", "#c05a96", 5), (235, 18, 50, "#c8507a", "#ffb070", 6))]
    g = np.random.default_rng(11)
    for i in range(26):                                                      # stones and bare trees on the ridge
        az = i * 13.8 + g.uniform(-4, 4); x, z = 90 * math.sin(math.radians(az)), 20 + 90 * math.cos(math.radians(az)); y = H(az % 360) - 0.4; col = "#6a2f66"; w = g.uniform(0.9, 1.7); n = unit(np.array([-x, 0, 20 - z])); s = np.array([n[2], 0, -n[0]]); q = np.array([x, y - 0.6, z]); w *= 0.62; k.B("glow", painted([q - s * w, q + s * w, q + s * w + [0, 2.4 * w, 0], q + s * w * 0.6 + [0, 3.1 * w, 0], q - s * w * 0.6 + [0, 3.1 * w, 0], q - s * w + [0, 2.4 * w, 0]], [[0, 1, 2], [0, 2, 3], [0, 3, 4], [0, 4, 5]], np.tile(rgb(col), (6, 1)), np.tile(n, (6, 1))))
    hotel(k)
    # the hut's front (its door leads into 02)
    B = ("boards", "#c07a4a"); k.front((3.9, 46.02), (-3.9, 46.02), [(0, 2.75), (3.9, 4.5), (7.8, 2.75)], B, [[(3.9 - 1.7 + a, b) for a, b in pk.shape("rect", 2.0, 2.2)]])
    with k.here(0, 46.0, 180, 0):
        for e in (-1, 1):
            k.skin(flat3([(0, 4.62, 0.9), (e * 4.5, 2.60, 0.9), (e * 4.5, 2.60, -9.4), (0, 4.62, -9.4)], (e * 0.41, 0.91, 0)), ("shingle", "#7a5aa0")); k.T("wood", mf.beam((0, 4.55, 0.92), (e * 4.55, 2.52, 0.92), 0.10, 0.24), "#e8b070"); k.P(flat3([(0, 4.52, 0.9), (e * 4.5, 2.50, 0.9), (e * 4.5, 2.50, 0.0), (0, 4.52, 0.0)], (-e * 0.41, -0.91, 0)), "#7a4a3a")
        x = -1.7; [k.T("wood", mf.box(0.20, 2.35, 0.16).move(x + e * 1.12, 0, 0.09), "#e8b070") for e in (-1, 1)]; k.T("wood", mf.box(2.70, 0.24, 0.20).move(x, 2.24, 0.10), "#e8b070"); k.bell_lamp(x, 2.72, 0.55, 3.3, "#ffb84a", 16, 9, 0.26, 80); win(k, 1, 1.9, 1.05, 1.15, 1.05); [shovel(k, 1.9 + e * 0.05, 3.15, 0.04, 0.9, spin=e * 38) for e in (-1, 1)]; k.T("rust", mf.cylinder(0.16, 1.7, 7).move(2.4, 3.2, -1.2)); k.T("rust", mf.cone(0.30, 0.26, 7).move(2.4, 4.9, -1.2)); k.block((x, 2.6, 0.1), (2.7, 0.4, 0.3), "wood beam")
    pumpkin(k, 3.2, 45.2, 170, 0.30); pumpkin(k, 0.0, 45.3, 190, 0.24); pumpkin(k, 3.75, 44.7, 200, 0.20)
    # the van that gave up, the sign, DOUG's grave
    van(k, -1.1, 3.9, 12, 0.05); [k.fog(-1.1 + 0.3 * i, 6.5 + 0.2 * i, 0.5 + 0.25 * i, 0.4 + 0.2 * i, 1.3 + 0.55 * i, "#fff0e0", 0.30 - 0.06 * i, 9, i) for i in range(4)]
    with k.here(4.5, 13.6, 212, k.gy(4.5, 13.6), roll=-4):
        [k.T("wood", mf.box(0.18, 2.9, 0.18).move(e * 1.45, 0, 0), "#8a5a4a") for e in (-1, 1)]; k.T("wood", mf.box(3.7, 1.25, 0.12).move(0, 1.45, 0.08), "#8a5a4a"); k.card("banner", (0, 2.07, 0.15), (0, 0, 1), 3.5, 1.05); k.T("wood", mf.box(3.9, 0.12, 0.42).move(0, 2.72, 0.06), "#c8803a"); k.lamp((0, 2.0, 1.6), "#ffd090", 9, 6); [k.block((e * 1.45, 1.4, 0), (0.25, 2.8, 0.25), "wood post") for e in (-1, 1)]; pumpkin(k, -1.45, 0.02, 0, 0.24, 2.9); k.block((0, 2.0, 0.06), (3.7, 1.3, 0.2), "wood sign")
    open_grave(k, 8.4, 18.9, 25, 2.2, 1.1, "#ffb84a", 5); mound(k, 9.6, 20.6, 40, 2.0, 1.6, h=0.75); lantern(k, 9.9, 17.4, 235, 2.3, "#ffc060", 14, 8, 0.5, beam=False)
    with k.here(9.5, 20.4, 0, k.gy(9.5, 20.4) + 0.5, pitch=-14):
        k.T("wood", rod((0, 0, 0), (0, 1.0, 0), 0.03)); k.T("wood", mf.box(0.24, 0.05, 0.05).move(0, 1.0, 0))
    mound(k, -4.7, 16.2, 170, 1.9, 1.0); tomb(k, -4.95, 17.7, 170, 7, 7)
    for i, (x, z, yaw) in enumerate(sky.OPEN1):                              # the graves they come out of
        open_grave(k, x, z, yaw, power=4.0 if i < 5 else 2.5); s, c_ = math.sin(math.radians(yaw)), math.cos(math.radians(yaw)); tomb(k, x - s * 1.55, z - c_ * 1.55, yaw, (1, 3, 0, 4, 1, 6, 2, 5)[i], i, lean=(-7, 5, 9, -4, 6, -8, 3, -5)[i], tip=(-6, 4, 0, -5, 5, 8, 2, 0)[i])
    n = 0; rows = [(x, z) for z in np.arange(3.0, 45.0, 2.9) for x in (-9.6, -7.7, -5.6, 5.4, 7.5, 9.6)]
    for i, (x, z) in enumerate(rows):                                        # all the others
        x, z = x + g.uniform(-0.35, 0.35), z + g.uniform(-0.5, 0.5); yaw = (170 if x < 0 else 200) + g.uniform(-14, 14); s, c_ = math.sin(math.radians(yaw)), math.cos(math.radians(yaw))
        if g.random() < 0.80 and clear(k, x, z, 1.15) and clear(k, x + s * 1.2, z + c_ * 1.2, 0.8) and all(math.hypot(x - q[0], z - q[1]) > 2.5 for q in sky.OPEN1) and math.hypot(x - 8.8, z - 19.5) > 2.6 and math.hypot(x - 4.5, z - 13.6) > 2.4 and abs(x - road(z)) > 2.9:
            tomb(k, x, z, yaw, (0, 1, 0, 3, 2, 0, 5, 1, 7, 6, 4)[n % 11], n, g.uniform(0.85, 1.12), g.uniform(-9, 9), g.uniform(-6, 6)); (n % 3 == 0) and mound(k, x + s * 1.25, z + c_ * 1.25, yaw, 1.7, 0.85, h=0.2); n += 1
    for i in range(52):                                                      # and beyond the fence
        x = (12.5 + abs(g.normal()) * 6.5) * (-1 if i % 2 else 1); z = g.uniform(-3, 53); tomb(k, x, z, 180 + g.uniform(-25, 25), (0, 1, 2, 0, 7, 3)[i % 6], i, g.uniform(0.9, 1.4), g.uniform(-10, 10), 0, solid=False, y=f(x, z) - 0.05, plain=True)
    [fence(k, (e * 10.85, a), (e * 10.85, b), 1.35, skip=1) for e in (-1, 1) for a, b in ((0.2, 15.0), (15.0, 30.0), (30.0, 45.8))]; [fence(k, (e * 10.85, 45.9), (e * 4.4, 45.9), 1.35) for e in (-1, 1)]; [fence(k, (e * 10.85, 0.15), (e * 2.6, 0.15), 1.35) for e in (-1, 1)]
    for e in (-1, 1):                                                        # the gate posts behind the van
        k.pillar(e * 2.7, 0.3, 2.7, 0.34, ("cobble", "#c88a90"), cap=None, sides=4, y=0.05); pumpkin(k, e * 2.7, 0.3, 0, 0.32, 2.74)
    [tree(k, x, z, h, s, eyes=ey, solid=sl, y=None if sl else f(x, z)) for x, z, h, s, ey, sl in ((-9.3, 12.0, 7.2, 3, True, True), (9.4, 26.4, 7.6, 5, True, True), (-9.0, 43.2, 6.4, 8, False, True), (-15.0, 27.0, 9.5, 12, False, False), (15.5, 14.0, 9.0, 13, False, False), (-17.0, 47.0, 10.0, 14, False, False), (16.0, 44.0, 8.6, 15, False, False), (-14.0, 6.0, 8.0, 16, False, False), (18.0, 32.0, 10.0, 17, False, False))]
    [lantern(k, x, z, yaw, 3.5, "#ffb04a", 26, 12, 0.9) for x, z, yaw in ((-3.4, 13.0, 90), (4.3, 25.2, 270), (-2.7, 34.2, 90), (4.6, 42.0, 270))]; [pumpkin(k, x, z, yaw, r, k.gy(x, z)) for x, z, yaw, r in ((-3.0, 20.6, 160, 0.26), (3.6, 17.4, 200, 0.22), (-2.4, 28.4, 170, 0.24), (4.4, 35.4, 200, 0.28), (-2.2, 39.6, 170, 0.22))]; bench(k, -8.4, 21.4, 100)
    [k.fog(x, z, rx, rz, 0.42 + 0.03 * i, "#ffd8d0", 0.34, 14, i, yaw) for i, (x, z, rx, rz, yaw) in enumerate(((-7.0, 14.0, 4.2, 6.0, 0), (7.4, 23.0, 3.8, 7.0, 10), (-6.6, 29.5, 4.6, 6.5, -8), (6.6, 37.0, 4.2, 6.4, 0), (-7.0, 41.0, 4.0, 4.4, 0), (-17.0, 25.0, 7.0, 16.0, 0), (17.5, 26.0, 7.0, 16.0, 0)))]
    k.cable((-3.4, 3.7, 13.0), (4.3, 3.7, 25.2), 0.6, 0.012); k.bulbs((-2.7, 3.7, 34.2), (4.6, 3.7, 42.0), 9, "#ffcf7a", 0.7, 1.2, 5)


def road(z):
    return -0.6 + 2.2 * smoothstep(12, 42, np.asarray(z, float)) + 0.9 * np.sin(np.asarray(z, float) / 7.0) * smoothstep(4, 14, np.asarray(z, float)) * (1 - smoothstep(34, 44, np.asarray(z, float)))


# =============================================================================================== 02
def d02(k):
    k.into("02"); W = "#b87a42"
    with k.here(-3.0, 51.6, 90, 0):                                          # the desk (its front looks east)
        k.T("wood", mf.box(2.3, 0.09, 0.95).move(0, 0.96, 0), "#a05a3a"); [k.T("wood", mf.box(0.52, 0.96, 0.86).move(e * 0.86, 0, -0.02), "#8a4a34") for e in (-1, 1)]; [k.T("brass", mf.box(0.16, 0.04, 0.05).move(e * 0.86, y, 0.43)) for e in (-1, 1) for y in (0.26, 0.54, 0.80)]; k.block((0, 0.5, 0), (2.3, 1.02, 0.95), "wood desk")
        k.T("wood", mf.box(0.62, 0.20, 0.44, 0.03).move(0, 1.05, 0.05), "#d8302e"); k.T("brass", mf.box(0.64, 0.04, 0.46).move(0, 1.22, 0.05)); k.T("wood", mf.box(0.62, 0.42, 0.05).rotate(x=-18).move(0, 1.25, -0.20), "#d8302e"); k.T("brass", mf.cylinder(0.07, 0.40, 10).rotate(z=90).move(0.20, 1.31, 0.05)); k.T("brass", rod((0.31, 1.15, 0.10), (0.44, 1.15, 0.10), 0.02)); k.T("brass", rod((0.44, 1.15, 0.10), (0.44, 1.28, 0.10), 0.02)); k.glow(octa((0.44, 1.31, 0.10), 0.045), GRAB, 1.1)       # the music box: crank in yellow
        k.lamp((0, 1.7, 0.4), "#7affc8", 4.5, 4.5); k.halo((0, 1.42, 0.05), 0.55, "#7affc8", 0.30); [k.glow(mf.box(0.05, 0.05, 0.02).move(-0.2 + 0.1 * i, 1.12, 0.28), "#7affc8" if i % 2 else "#ffb84a", 1.1) for i in range(5)]
        k.boxed(0.34, 0.26, 0.22, "radio", -0.78, 1.05, 0.0, ry=14); [k.T("white", mf.cylinder(0.05, 0.11, 8).move(0.70 + 0.13 * i, 1.05, 0.22 - 0.1 * i), c) for i, c in enumerate(("#fff6e2", "#e0407a"))]; k.card("poster:2", (0.75, 1.95, -0.42), (0, 0, 1), 0.52, 1.02); k.card("poster:0", (-0.72, 2.0, -0.42), (0, 0, 1), 0.52, 1.02, spin=-4)
    with k.here(3.45, 51.8, 270, 0):                                         # the wall of shovels; the good one has its own place in the middle
        for i, x in enumerate((-2.55, -2.05, -1.55, -1.05, 1.05, 1.55, 2.05, 2.55)):
            shovel(k, x, 1.42 + 0.06 * (i % 2), 0.0, 0.92, ("#98a6b4", "#c0b0d8", "#d8a070", "#8ab8b0")[i % 4], ("#b87a42", "#8a4a34", "#d8a867")[i % 3], (-3, 4, 0, -5, 6, -2, 3, 0)[i], i); k.T("iron", mf.box(0.10, 0.05, 0.08).move(x, 1.98, 0.03))
        k.T("wood", mf.box(1.15, 1.75, 0.06).move(0, 0.62, 0.0), "#5a3a7a"); [k.glow(rod(a, b, 0.024), GRAB, 1.2) for a, b in (((-0.55, 0.66, 0.05), (-0.55, 2.32, 0.05)), ((0.55, 0.66, 0.05), (0.55, 2.32, 0.05)), ((-0.55, 2.32, 0.05), (0.55, 2.32, 0.05)), ((-0.55, 0.66, 0.05), (0.55, 0.66, 0.05)))]; k.lamp((0, 2.3, 0.8), "#ffe08a", 5, 4); k.halo((0, 1.5, 0.10), 1.0, "#ffd86a", 0.20)
    with k.here(-2.6, 47.55, 0, 0):                                          # his bed is what one would expect
        k.T("wood", mf.box(1.0, 0.36, 0.10).move(0, 0, 0.1), "#6a3a5a"); [k.T("wood", mf.box(0.12, 0.34, 0.12).move(a, 0, b), "#6a3a5a") for a in (-0.4, 0.4) for b in (-0.7, 0.9)]; coffin(k, 2.0, 0.95, 0.30, "#8a4ab0", lid=False, y=0.34); k.T("cloth", mf.box(0.60, 0.12, 1.55, 0.04).move(0, 0.60, 0.10), "#ff8a5a"); k.T("cloth", mf.box(0.46, 0.14, 0.30, 0.05).move(0, 0.66, -0.72), "#fff0d8"); k.block((0, 0.4, 0.0), (1.0, 0.8, 2.0), "wood bed")
    with k.here(2.75, 48.0, 270, 0):                                         # stove with a kettle
        k.T("iron", mf.cylinder(0.36, 0.85, 8).move(0, 0.12, 0), "#6a6488"); [k.T("iron", mf.box(0.08, 0.14, 0.08).move(a, 0, b)) for a in (-0.2, 0.2) for b in (-0.2, 0.2)]; k.glow(mf.box(0.30, 0.22, 0.02).move(0, 0.42, 0.36), "#ff8a2a", 1.2); [k.T("iron", mf.box(0.03, 0.24, 0.03).move(-0.1 + 0.1 * i, 0.41, 0.38)) for i in range(3)]; k.T("iron", mf.cylinder(0.10, 1.9, 7).move(0, 0.97, -0.10), "#6a6488"); k.T("rust", mf.sphere(0.16, 8, 5).move(0.10, 1.10, 0.10), "#2ab0a0"); k.block((0, 0.6, 0), (0.75, 1.2, 0.75), "metal stove"); k.lamp((0, 0.6, 0.8), "#ff8a3a", 4, 4); k.halo((0, 0.53, 0.42), 0.5, "#ff8a3a", 0.3)
    k.bell_lamp(0.4, 2.12, 50.4, 3.2, "#ffc060", 15, 8, 0.32, 82, "red"); k.lamp((0.6, 2.2, 53.4), "#ffb060", 6, 6); k.halo((0.4, 2.1, 50.4), 0.9, "#ffc060", 0.22)
    with k.here(-3.46, 53.4, 90, 0):                                         # the small window to the dusk
        k.glow(mf.box(1.0, 0.9, 0.02).move(0, 1.12, 0), "#ff9a6a", 0.95); k.glow(flat3([(-0.5, 1.12, 0.02), (0.5, 1.12, 0.02), (0.5, 1.30, 0.02), (0.1, 1.42, 0.02), (-0.2, 1.28, 0.02), (-0.5, 1.38, 0.02)], (0, 0, 1)), "#a0407a"); [k.T("wood", mf.box(*q[:3]).move(*q[3:]), W) for q in ((1.24, 0.12, 0.10, 0, 1.02, 0.03), (1.24, 0.12, 0.10, 0, 2.00, 0.03), (0.12, 1.0, 0.10, -0.56, 1.06, 0.03), (0.12, 1.0, 0.10, 0.56, 1.06, 0.03), (0.06, 0.9, 0.05, 0, 1.12, 0.03), (1.0, 0.06, 0.05, 0, 1.54, 0.03))]
        k.lamp((0, 1.6, 0.7), "#ff9a70", 3.5, 4)
    with k.here(2.6, 55.42, 180, 0):                                         # hat, coat, boots
        [k.T("wood", mf.box(1.3, 0.12, 0.06).move(0, 1.78, 0.03), "#8a4a34")]; k.T("cloth", mf.extrude_xy([(-0.26, 0.55), (0.26, 0.55), (0.20, 1.30), (0.30, 1.0), (0.38, 1.05), (0.20, 1.62), (-0.20, 1.62), (-0.38, 1.05), (-0.30, 1.0), (-0.20, 1.30)], 0.12).move(-0.2, 0.1, 0.12), "#3a7a6a"); k.T("leather", mf.cylinder(0.20, 0.05, 10).rotate(x=70).move(0.42, 1.78, 0.12)); k.T("leather", mf.cylinder(0.12, 0.18, 9).rotate(x=70).move(0.42, 1.79, 0.15))
    k.paint("cobweb", (-3.44, 2.35, 46.95), (1, 0, 0), 0.55); [k.T("wood", mf.beam((x, 2.62 if abs(x) > 1 else 3.12, 46.6), (x, 2.62 if abs(x) > 1 else 3.12, 55.4), 0.16, 0.18), "#6a3a34") for x in (-3.0, 0.0, 3.0)]; [k.T("wood", mf.box(2.2, 0.02, 1.5).move(0.2, 0.0, 52.2), "#a03a5a")]; k.T("wood", mf.box(1.8, 0.022, 1.1).move(0.2, 0.002, 52.2), "#ffb84a"); pumpkin(k, -0.6, 47.1, 20, 0.22)
    with k.here(-3.25, 49.55, 90, 0):                                        # a shelf with his friends' lost things
        [k.T("wood", mf.box(1.0, 0.05, 0.30).move(0, y, 0.0)) for y in (1.35, 1.85)]; [k.T("white", mf.sphere(0.11, 8, 5).move(-0.32 + 0.32 * i, 1.50, 0.02), ("#fff6e2", "#d8e8c0", "#f0d8e8")[i]) for i in range(3)]; [k.T("sea", mf.cylinder(0.07, 0.20, 7).move(-0.3 + 0.2 * i, 1.875, 0.02), c) for i, c in enumerate(("#2a9a8a", "#e0407a", "#ffc04a", "#8a4ac0"))]


# =============================================================================================== 03
def d03(k):
    k.into("03"); G, D, V = "#e8b84a", "#6a3a4a", "#a8305a"
    [k.spot("stair1", 9.0, 64.0, 0)]
    # the hill outside
    e = np.array([-6, 1.7, 70.0]); dn = sky.out3
    for i in range(34):
        g = np.random.default_rng(i + 40); x, z = -17.5 - 26 * g.random() ** 0.7, 70 + g.uniform(-1, 1) * 24; y = dn(x); s = g.uniform(0.9, 1.4)
        if all(math.hypot(x + 14.6, z - w) > 1.2 for w in sky.WIN3):
            o = [pk.shape("arch", 0.8, 1.1, n=6), [(-0.44, 0), (-0.44, 0.74), (-0.26, 1.08), (0, 1.22), (0.26, 1.08), (0.44, 0.74), (0.44, 0)]][i % 2]; k.far(mf.extrude_xy(o, 0.2).scale(s).rotate(y=90 + g.uniform(-20, 20), z=g.uniform(-8, 8)).move(x, y - 0.1, z), ("#b8b0e8", "#98a8e0", "#c8b0d8")[i % 3])
    for i, (x, z, h) in enumerate(((-20, 55.5, 7), (-27, 66.4, 8), (-22, 77.2, 8), (-34, 86, 8), (-41, 72.6, 7), (-18, 87, 7), (-44, 60, 7))):
        out = []; g = np.random.default_rng(i); y = dn(x); r = h * 0.045; q = [np.array([x, y - 0.2, z]), np.array([x + g.uniform(-0.4, 0.4), y + h * 0.3, z + g.uniform(-0.4, 0.4)]), np.array([x + g.uniform(-0.8, 0.8), y + h * 0.55, z + g.uniform(-0.8, 0.8)])]; k.far(tube_(q, r * 1.3, r * 0.6), "#4a3f8a")
        for j in range(5):
            a = j * 1.26 + i; b = q[1 + j % 2]; m = b + np.array([math.cos(a) * h * 0.2, h * 0.16, math.sin(a) * h * 0.2]); k.far(tube_([b, m, m + np.array([math.cos(a + 0.5) * h * 0.15, h * 0.18, math.sin(a + 0.5) * h * 0.15])], r * 0.5, r * 0.12, 4), "#4a3f8a"); k.far(tube_([m, m + np.array([math.cos(a - 0.8) * h * 0.14, h * 0.05, math.sin(a - 0.8) * h * 0.14])], r * 0.3, r * 0.08, 4), "#4a3f8a")
    for z in (58.5, 73.0, 84.0):                                             # three lamps on the way down
        x = -25.0 - (z == 73.0) * 9; y = float(dn(x)); k.far(mf.cylinder(0.08, 3.0, 6).move(x, y, z), "#3a3478"); k.glow(mf.sphere(0.28, 8, 5).move(x, y + 3.1, z), "#ffc870", 1.2); k.halo((x, y + 3.1, z), 1.6, "#ffb050", 0.4)
    p = e + 41 * np.array(sky.dirs(282, 22)); k.glow(round_(p, e, 2.6), "#ffe8c0"); [k.glow(round_(p - unit(e - p) * 0.3 * i, e, 2.6 + 0.9 * i), c) for i, c in ((1, "#9a94e0"), (2, "#7f80d8"))]; t7.stars(k, (-12, -4, 70), 43, 40, 26, 9); [k.fog(x, z, 4.4, 8, float(dn(x)) + 0.75, "#c8c8ff", 0.40, 12, i) for i, (x, z) in enumerate(((-19, 61), (-20, 78), (-26, 69), (-27, 56), (-27, 84)))]; k.far(mf.box(0.4, 0.95, 40).move(-17.6, -0.06, 70) if False else mf.box(0.2, 0.2, 40).move(-17.4, 0.0, 70), "#7a7ac0")
    # the windows: iron above, a yellow frame below
    for i, z in enumerate(sky.WIN3):
        with k.here(-12.0, z, 90, 0):
            [k.T("iron", mf.box(0.09, h, 0.10).move(x, 2.95, -0.05), "#4a3a78") for x, h in ((-0.70, 5.5), (0.0, 6.0), (0.70, 5.5))]; [k.T("iron", mf.box(2.8, 0.09, 0.10).move(0, y, -0.05), "#4a3a78") for y in (4.5, 6.1, 7.5)]
            for e_ in (-1, 1):                                               # wood left and right: what stays open is 1.6 by 1.6 (the yellow frame is a prop)
                k.T("wood", mf.box(0.60, 1.74, 0.16).move(e_ * 1.10, 1.0, -0.06), "#7a4a9a"); k.T("wood", mf.box(0.36, 1.30, 0.05).move(e_ * 1.12, 1.20, 0.04), "#9a62b8"); k.block((e_ * 1.12, 1.85, -0.05), (0.62, 1.75, 0.22), "wood panel")
            k.T("wood", mf.box(2.84, 0.24, 0.24).move(0, 2.70, -0.04), "#c8904a"); k.block((0, 2.82, -0.04), (2.84, 0.26, 0.24), "wood beam"); k.T("wood", mf.box(3.2, 0.14, 0.40).move(0, 0.84, 0.10), "#c8904a"); k.block((0, 0.49, 0.08), (3.2, 0.98, 0.36), "wood sill")
            [k.T("velvet", mf.extrude_xy([(e_ * 1.55, 8.9), (e_ * 2.30, 8.9), (e_ * 2.36, 0.5), (e_ * 1.90, 0.45), (e_ * 1.72, 3.6)], 0.16).move(0, 0, 0.16), V) for e_ in (-1, 1)]; [k.T("brass", mf.box(0.62, 0.14, 0.24).move(e_ * 2.0, 3.4, 0.18), G) for e_ in (-1, 1)]
    with k.here(-12, 70, 90, 0):
        k.T("brass", rod((-13.4, 9.05, 0.24), (13.4, 9.05, 0.24), 0.07), G)
    # stairs, gallery, desk
    k.steps((9.0, 0, 66.0), (9.0, 4.4, 77.0), 3.2, ("planks", "#b0603a"), "wood", closed=True, rails=False); [k.T("velvet", mf.box(1.7, 0.02, 0.62).move(9.0, 4.4 * (i + 1) / 18 + 0.012, 66.0 + 11.0 * (i + 0.5) / 18), V) for i in range(18)]
    k.mass(-11.98, 4.1, 81.5, 11.98, 4.4, 85.98, ("panel", "#8a4a5a"), ("carpet", "#9a4aa0"), ("coffer", "#e8b070"), step=1.5, under=True); k.mass(7.2, 4.1, 77.0, 11.98, 4.4, 81.5, ("panel", "#8a4a5a"), ("carpet", "#9a4aa0"), ("coffer", "#e8b070"), step=1.5, under=True)
    def balusters(a, b):
        a, b = np.array(a, float), np.array(b, float); L = np.linalg.norm(b - a); n = max(2, int(L / 0.62)); k.T("wood", mf.beam(tuple(a + [0, 1.05, 0]), tuple(b + [0, 1.05, 0]), 0.16, 0.13), "#c8803a"); [k.T("wood", mf.lathe([(0.05, 0), (0.09, 0.22), (0.04, 0.5), (0.08, 0.8), (0.05, 1.0)], 6, cap_ends=False).move(*(a + (b - a) * (i + 0.5) / n)), "#e8b070") for i in range(n)]
        c = (a + b) / 2; d = b - a; yaw = math.degrees(math.atan2(d[0], d[2]))
        with k.here(c[0], c[2], yaw, c[1], pitch=-math.degrees(math.atan2(d[1], math.hypot(d[0], d[2])))):
            k.block((0, 0.55, 0), (0.14, 1.1, L), "wood rail")
    balusters((-11.9, 4.4, 81.6), (7.2, 4.4, 81.6)); balusters((7.3, 4.4, 77.1), (7.3, 4.4, 81.6)); balusters((7.35, 0.1, 66.2), (7.35, 4.4, 77.0)); [(k.T("wood", mf.box(0.34, 1.35, 0.34).move(x, y, z), "#c8803a"), pumpkin(k, x, z, yaw, 0.24, y + 1.35)) for x, y, z, yaw in ((7.35, 0, 65.9, 200), (10.7, 0, 65.9, 200), (7.3, 4.4, 81.6, 200))]
    for x in (-9.0, -1.4, 2.6 - 0.2, 7.3):
        k.pillar(x, 81.7, 4.1, 0.24, ("panel", "#8a4a5a"), sides=8, cap="brass", base=0.34)
    with k.here(-5.6, 81.0, 180, 0):                                         # reception: a bell, a rack of keys, a skull that takes tips
        k.counter(5.2, 1.12, 0.80, ("panel", "#a05a4a"), ("planks", "#d8904a")); k.T("brass", mf.lathe([(0.15, 0), (0.14, 0.05), (0.02, 0.12)], 10).move(0, 1.15, 0.12), GRAB); k.T("brass", octa((0, 1.29, 0.12), 0.035), GRAB); k.T("white", mf.sphere(0.15, 9, 6).move(1.55, 1.28, 0.05)); [k.B("dark", mf.sphere(0.035, 6, 4).move(1.55 + e_ * 0.055, 1.31, 0.19)) for e_ in (-1, 1)]; k.T("black", mf.cylinder(0.19, 0.04, 10).move(1.55, 1.41, 0.05)); k.T("black", mf.cylinder(0.12, 0.20, 10).move(1.55, 1.42, 0.05)); k.bell_lamp(-1.7, 1.62, 0.1, 1.62, "#ffc060", 5, 5, 0.20, 85, "moss")
    with k.here(-5.6, 85.97, 180, 0):
        k.T("wood", mf.box(4.2, 2.0, 0.14).move(0, 1.35, 0.06), "#7a3a5a"); [(k.B("dark", mf.box(0.46, 0.42, 0.02).move(-1.65 + 0.55 * i, 1.48 + 0.60 * j, 0.14)), (i + j) % 3 and k.T("brass", mf.box(0.05, 0.20, 0.03).move(-1.65 + 0.55 * i, 1.52 + 0.60 * j, 0.17), G)) for i in range(7) for j in range(3)]
    with k.here(12.0 + 1.45, 60.0, 270, 0):                                  # the elevator, open
        [k.card("lift", (e_ * 0.98, 1.38, 1.32), (0, 0, 1), 0.42, 2.7) for e_ in (-1, 1)]; k.lamp((0, 2.5, 0.8), "#ffd890", 7, 5); k.glow(mf.box(1.2, 0.05, 0.5).move(0, 2.84, 0.7), "#fff0c0", 1.1)
    with k.here(12.0, 60.0, 270, 0):
        [k.T("brass", mf.box(0.24, 3.1, 0.22).move(e_ * 1.32, 0, 0.08), G) for e_ in (-1, 1)]; k.T("brass", mf.box(2.95, 0.30, 0.26).move(0, 2.95, 0.10), G); k.T("brass", mf.extrude_xy([(0.75 * math.cos(a), 0.60 * math.sin(a)) for a in np.linspace(0, math.pi, 13)], 0.16).move(0, 3.25, 0.10), G); k.glow(mf.extrude_xy([(0.55 * math.cos(a), 0.42 * math.sin(a)) for a in np.linspace(0, math.pi, 13)], 0.02).move(0, 3.32, 0.20), "#fff0c8", 1.0); k.T("black", rod((0, 3.34, 0.23), (-0.34, 3.62, 0.23), 0.025))
    # the big chandelier: ribs, candles
    c = np.array([0, 9.4, 70.0]); k.cable(c + [0, 0.8, 0], (0, 13.95, 70), 0, 0.05); k.T("brass", mf.lathe([(0.06, -0.9), (0.26, -0.4), (0.12, 0.1), (0.30, 0.6), (0.08, 0.9)], 10).move(*c), G)
    for i in range(10):
        a = i * math.pi / 5; q = lambda r, h: c + [r * math.cos(a), h, r * math.sin(a)]; k.T("white", tube_([q(0.2, 0.3), q(1.0, -0.55), q(1.9, -0.45), q(2.25, 0.05)], 0.07, 0.05), "#fff0d8"); k.T("brass", mf.cylinder(0.16, 0.05, 8).move(*q(2.25, 0.05)), G); k.T("white", mf.cylinder(0.06, 0.30, 6).move(*q(2.25, 0.10))); k.glow(octa(q(2.25, 0.52), 0.06, 0.13), "#ffd070", 1.3); (i % 2) or k.halo(q(2.25, 0.5), 0.55, "#ffc060", 0.35)
    k.halo(c, 3.6, "#ffb860", 0.22); k.lamp(c - [0, 0.9, 0], "#ffc070", 75, 21); [k.lamp((x, 6.0, z), "#ffb060", 24, 13) for x, z in ((-3, 61), (5, 62), (-2, 78))]
    [k.cage_lamp((x, 3.0, 81.42), (0, 0, -1), "#ffb860", 7, 8, 1.2) for x in (-10.4, -1.4 + 0.0, 5.0)]; k.lamp((5.0, 3.3, 83.6), "#ffc890", 12, 7); k.lamp((-5.6, 3.4, 83.8), "#ffb060", 9, 6); k.lamp((0, 7.0, 84), "#ffb860", 12, 9)
    # the house guests
    for cell, x, y, z, n, w, h in (("poster:0", 4.0, 3.2, 56.06, (0, 0, 1), 1.6, 3.0), ("poster:3", 7.6, 3.2, 56.06, (0, 0, 1), 1.6, 3.0), ("poster:1", -6.4, 3.2, 56.06, (0, 0, 1), 1.6, 3.0), ("hairdo", -2.0, 7.2, 85.94, (0, 0, -1), 2.2, 2.2), ("poster:2", 3.4, 7.2, 85.94, (0, 0, -1), 1.4, 2.6), ("poster:1", 11.94, 7.6, 72.0, (-1, 0, 0), 1.7, 3.2), ("poster:3", 11.94, 7.6, 66.0, (-1, 0, 0), 1.7, 3.2)):
        k.poster(cell, (x, y, z), n, w, h, (hash(cell) % 5 - 2) * 0.0 + (3 if x > 5 else -2), "brass")
    for x, z, yaw, c_ in ((-4.6, 63.4, 200, "#3a8a9a"), (1.4, 69.0, 250, "#c0406a"), (-4.8, 74.2, 330, "#c0406a"), (3.6, 75.4, 210, "#3a8a9a")):
        sofa(k, x, z, yaw, 2.1, c_)
    for x, z in ((-1.6, 66.4), (-1.8, 72.0)):                                # coffin tables
        with k.here(x, z, 35, 0):
            coffin(k, 1.7, 0.75, 0.44, "#a05a3a"); k.block((0, 0.26, 0), (0.7, 0.52, 1.6), "wood coffin"); k.T("sea", mf.cylinder(0.07, 0.20, 7).move(0.1, 0.52, 0.3)); [k.P(octa((0.1 + 0.07 * math.cos(a), 0.80, 0.3 + 0.07 * math.sin(a)), 0.06), "#ff7ab0") for a in (0, 2, 4)]
    k.cart(5.6, 0, 60.4, 30, tint="#e8b84a"); k.boxed(0.8, 0.55, 0.5, "suitcase:0", 5.6, 0.55, 60.4, ry=30); k.boxed(0.7, 0.45, 0.45, "suitcase:1", 5.6, 1.1, 60.4, ry=44); [k.paint("cobweb", p, n, 1.6, spin=s) for p, n, s in (((-11.95, 10.0, 57.0), (1, 0, 0), 0), ((11.0, 10.0, 56.05), (0, 0, 1), 0), ((-11.2, 3.4, 85.95), (0, 0, -1), 0))]
    [k.T("wood", mf.box(0.24, 0.05, 1.5).rotate(y=r).move(x, 0.03 + 0.05 * i, z), "#d8a867") for i, (x, z, r) in enumerate(((-8.2, 62.6, 20), (-8.0, 62.8, 34), (-8.4, 72.6, -20), (-8.2, 72.4, -8), (-8.1, 77.2, 40)))]


# =============================================================================================== 04
NEONS = ("bone", "hat", "mug", "note", "coffin", "eye", "foot", "worm")


def house(k, side, z0, z1, H, look, top="flat", shop=None, door=None, wins=(), neon=None, aw=None, trim="#e8c8a0", roof="#4a3f8a", holes=(), lit=6.0, seed=0, porch=False):
    """One house of the main street; side -1 west, 1 east. In front of it local +z, along it x."""
    w = z1 - z0; g = np.random.default_rng(seed + 100); x0 = side * 9.0
    with k.here(x0, (z0 + z1) / 2, 90 if side < 0 else 270, 0):
        peak = {"flat": [(0, H), (w, H)], "gable": [(0, H), (w / 2, H + w * 0.42), (w, H)], "step": [(0, H), (0, H + 0.8), (w * 0.22, H + 0.8), (w * 0.22, H + 1.7), (w * 0.38, H + 1.7), (w * 0.38, H + 2.5), (w * 0.62, H + 2.5), (w * 0.62, H + 1.7), (w * 0.78, H + 1.7), (w * 0.78, H + 0.8), (w, H + 0.8), (w, H)], "round": [(0, H)] + [(w / 2 - w * 0.36 * math.cos(a), H + 0.4 + w * 0.26 * math.sin(a)) for a in np.linspace(0, math.pi, 9)] + [(w, H)]}[top]
        k.front((-w / 2, 0), (w / 2, 0), peak, look, [[(a + w / 2, b) for a, b in h] for h in holes], uv=(seed * 1.7, 0)); [k.T("wood", mf.box(w + 0.02, 0.26, 0.30).move(0, y, 0.12), trim) for y in ((3.75, H - 0.1) if top != "gable" else (3.75,))]; [k.T("wood", mf.box(0.22, H, 0.14).move(e * (w / 2 - 0.12), 0, 0.05), trim) for e in (-1, 1)]
        if top == "gable":
            for e in (-1, 1):
                k.T("wood", mf.beam((e * (w / 2 + 0.25), H - 0.1, 0.22), (0, H + w * 0.42 + 0.12, 0.22), 0.26, 0.24), trim)
        elif top == "flat":
            k.skin(flat3([(-w / 2 + 0.1, H, 0.0), (w / 2 - 0.1, H, 0.0), (w / 2 - 0.7, H + 2.6, -1.5), (-w / 2 + 0.7, H + 2.6, -1.5)], (0, 0.5, 1)), ("shingle", roof))
            for e in (-1, 1):
                k.skin(flat3([(e * (w / 2 - 0.1), H, 0.0), (e * (w / 2 - 0.7), H + 2.6, -1.5), (e * (w / 2 - 0.7), H, -1.5)], (e, 0.2, 0.2)), ("shingle", roof))
        if g.random() < 0.7:
            cx = g.uniform(-w * 0.3, w * 0.3); k.T("rust", mf.box(0.7, 1.9, 0.6).move(cx, H + (1.6 if top == "flat" else 0.9), -1.2 if top == "flat" else -0.4), "#a0506a"); k.T("rust", mf.box(0.9, 0.18, 0.8).move(cx, H + (3.5 if top == "flat" else 2.8), -1.2 if top == "flat" else -0.4), "#c07080")
        if shop is not None:
            q, sx, sw = shop; k.card("shop:%d" % q, (sx, 1.98, 0), (0, 0, 1), sw, 2.7, off=0.05); [k.T("wood", mf.box(sw + 0.4, 0.20, 0.24).move(sx, y, 0.10), trim) for y in (0.42, 3.32)]; [k.T("wood", mf.box(0.18, 2.9, 0.22).move(sx + e * (sw / 2 + 0.10), 0.5, 0.10), trim) for e in (-1, 1)]; k.T("wood", mf.box(sw + 0.3, 0.42, 0.10).move(sx, 0.0, 0.05), rgb(look[1]) * 0.75); k.lamp((sx, 2.0, 1.5), ("#ff9a4a", "#5ae0c8", "#ffb84a", "#b88aff", "#8ae89a", "#ff8ac0", "#7ab8ff", "#ff8a5a")[q], lit, 7); k.light_beam((sx, 1.6, 0.1), (sx, 0.05, 2.6), sw * 0.40, sw * 0.52, ("#ff9a4a", "#5ae0c8", "#ffb84a", "#b88aff", "#8ae89a", "#ff8ac0", "#7ab8ff", "#ff8a5a")[q], 0.12)
            if aw:
                awning(k, sx, 3.62, sw + 0.5, aw)
        if door is not None:
            q, dx = door; k.card("door7:%d" % q, (dx, 1.25, 0), (0, 0, 1), 1.15, 2.4, off=0.06); [k.T("wood", mf.box(0.16, 2.5, 0.20).move(dx + e * 0.66, 0, 0.08), trim) for e in (-1, 1)]; k.T("wood", mf.box(1.6, 0.22, 0.34).move(dx, 2.48, 0.12), trim); k.T("tin", mf.box(1.5, 0.12, 0.5).move(dx, 0.14, 0.25), "#a8a0c8"); k.cage_lamp((dx, 2.92, 0.02), (0, 0, 1), "#ffb84a", 4, 5, 0.9)
        for x, y, q in wins:
            win(k, q, x, y, 1.15, 1.65)
        if neon:
            kind, nx, ny, s, col = neon; neon_shape(k, kind, nx, ny, s, col)
        if porch:                                                            # a roof to dance on
            pw, px = porch; k.T("wood", mf.box(pw, 0.14, 1.7).move(px, 2.72, 0.86), "#a05a5a"); k.T("wood", mf.box(pw + 0.1, 0.22, 0.10).move(px, 2.66, 1.70), trim); [k.T("wood", mf.box(0.14, 2.72, 0.14).move(px + e * (pw / 2 - 0.12), 0, 1.58), trim) for e in (-1, 1)]; k.block((px, 2.79, 0.86), (pw, 0.14, 1.7), "wood porch"); [k.block((px + e * (pw / 2 - 0.12), 1.36, 1.58), (0.18, 2.7, 0.18), "wood post") for e in (-1, 1)]; [k.glow(octa((px - pw / 2 + 0.2 + (pw - 0.4) * j / 6, 2.62, 1.78), 0.045), "#fff0b0", 1.3) for j in range(7)]


def d04(k):
    k.into("04"); T, O = "#e8c8a0", "#ffb84a"; P = lambda m, c: ("boards" if m == "b" else "plaster" if m == "p" else "shingle", c)                       # noqa: E731
    w3 = lambda ys, xs, q: [(x, y, (q + i * 3 + j * 5) % 8) for j, y in enumerate(ys) for i, x in enumerate(xs)]                       # noqa: E731
    H = [  # west, then east: z0, z1, height, look, roof, shop, door, windows, neon, awning, porch
        (-1, 86.5, 96.5, 7.6, P("p", "#7a5ab0"), "flat", (0, -1.6, 3.0), (0, 2.6), w3((4.9,), (-2.8, 0, 2.8), 1), ("coffin", 3.9, 2.6 + 1.5, 0.55, "#ff5fa8"), ("#8a4ac0", "#ffe0b0"), 0),
        (-1, 96.5, 106.0, 9.0, P("b", "#c0604a"), "step", (1, 1.4, 3.2), (1, -2.9), w3((4.6, 7.0), (-2.6, 0, 2.6), 3), None, ("#2a9a8a", "#fff0d8"), 0),
        (-1, 106.0, 114.0, 6.6, P("s", "#4a9a94"), "gable", (4, -1.0, 2.8), (2, 2.4), w3((4.5,), (-1.6, 1.6), 6) + [(0, 7.0, 2)], None, None, 0),
        (-1, 114.0, 124.0, 9.8, P("p", "#d08a4a"), "flat", (3, 1.8, 3.2), (0, -2.8), w3((4.6, 7.2), (-3.0, 0, 3.0), 2), ("note", -3.6, 3.95 + 0.9 - 0.9, 0.5, "#5affd8"), ("#e0407a", "#ffe0b0"), 0),
        (-1, 124.0, 131.0, 7.2, P("b", "#6a6ac0"), "round", None, (1, 0.0), w3((1.2,), (-2.2, 2.2), 4) + w3((4.7,), (-1.9, 0, 1.9), 0), None, None, (2.8, 0.0)),
        (-1, 131.0, 141.0, 8.4, P("s", "#b85a8a"), "gable", (5, -1.6, 3.2), (2, 2.6), w3((4.6, 6.9), (-2.4, 0, 2.4), 5), ("eye", 3.6, 4.0, 0.6, "#7dff8a"), ("#ff6a3a", "#fff0d8"), 0),
        (-1, 141.0, 152.0, 7.0, P("p", "#5a9a7a"), "step", (2, 2.4, 3.2), (0, -2.4), w3((4.6,), (-3.2, 0, 3.2), 7), ("mug", -4.4, 4.2, 0.55, "#ffb04a"), None, (2.6, -2.4)),
        (-1, 152.0, 162.0, 10.2, P("b", "#a06ac0"), "flat", (6, -1.8, 3.2), (1, 2.4), w3((4.6, 7.4), (-3.0, 0, 3.0), 1), None, ("#4a6ad0", "#fff0d8"), 0),
        (-1, 162.0, 176.5, 8.0, P("s", "#d0705a"), "gable", (7, 2.8, 3.4), (2, -1.2), w3((4.6, 6.9), (-4.4, -1.5, 1.5, 4.4), 3), ("bone", -4.4, 3.0, 0.8, "#ff5fa8"), ("#ffc04a", "#c0305a"), 0),
        (1, 86.5, 98.0, 9.4, P("b", "#4a8a9a"), "flat", (7, 1.6, 3.2), (2, -2.4), w3((4.6, 7.0), (-3.6, -1.2, 1.2, 3.6), 6), ("hat", -4.4, 2.8, 0.6, "#ffb04a"), ("#c0305a", "#ffe0b0"), 0),
        (1, 98.0, 107.0, 7.0, P("p", "#c87a9a"), "gable", (5, -1.4, 3.0), (0, 2.4), w3((4.6, 6.6), (-1.9, 1.9), 4), None, None, (2.6, 2.4)),
        (1, 107.0, 118.0, 8.8, P("s", "#8a7ac0"), "step", (0, 2.0, 3.2), (1, -2.2), w3((4.6, 6.9), (-3.4, 0, 3.4), 2), ("worm", -4.0, 4.0, 0.9, "#ff7ab8"), ("#2a9a8a", "#ffe0b0"), 0),
        (1, 118.0, 127.0, 7.4, P("b", "#e0a04a"), "round", (2, -1.2, 3.0), (2, 2.6), w3((4.7,), (-2.4, 0, 2.4), 5), None, None, 0),
        (1, 127.0, 137.0, 9.6, P("p", "#5a7ac8"), "flat", None, (0, 0.0), w3((1.2,), (-3.2, 3.2), 1) + w3((4.7, 7.2), (-3.0, 0, 3.0), 3), ("foot", 3.9, 2.9 + 1.0, 0.7, "#5affd8"), None, (3.0, 0.0)),
        (1, 137.0, 147.5, 7.8, P("s", "#7aa05a"), "gable", (1, 1.8, 3.2), (1, -2.4), w3((4.6, 6.9), (-2.4, 0, 2.4), 0), None, ("#8a4ac0", "#ffe0b0"), 0),
        (1, 147.5, 161.5, 8.6, P("b", "#c05a6a"), "step", (3, -3.0, 3.4), (2, 1.4), w3((4.6, 6.8), (-4.6, -1.6, 1.6, 4.6), 7), ("note", 4.8, 2.4, 0.8, "#c08aff"), ("#ffc04a", "#4a2a8a"), 0),
        (1, 161.5, 171.0, 7.4, P("p", "#ff8ac0"), "round", None, None, w3((4.7,), (-2.8, 0, 2.8), 2), None, None, 0),
        (1, 171.0, 176.5, 9.0, P("b", "#6a5ab0"), "flat", None, (1, 0.0), w3((4.6, 6.9), (-1.4, 1.4), 6), None, None, 0)]
    for i, (s, z0, z1, h, look, top, shop, door, wins, neon, aw, porch) in enumerate(H):
        hole = [[(0.25 + a, b) for a, b in pk.shape("rect", 2.2, 2.6)]] if (s, z0) == (1, 161.5) else []; house(k, s, z0, z1, h, look, top, shop, door, wins, neon, aw, T if i % 2 else "#f0d8b8", ("#4a3f8a", "#3a5a8a", "#6a3f7a")[i % 3], hole, seed=i)
    with k.here(9.0, 166.25, 270, 0):                                        # the salon's front: pink, scissors, a pole that turns
        x = 0.25; [k.T("wood", mf.box(0.22, 2.9, 0.26).move(x + e * 1.22, 0, 0.12), "#fff0f6") for e in (-1, 1)]; k.T("wood", mf.box(2.9, 0.34, 0.34).move(x, 2.75, 0.14), "#fff0f6"); neon_shape(k, "scissors", x, 3.72, 0.55, "#ff5fa8", power=8); k.card("hairdo", (-3.0, 1.8, 0), (0, 0, 1), 2.4, 2.4, off=0.06); k.card("bottles", (3.4, 1.8, 0), (0, 0, 1), 1.9, 2.4, off=0.06); [k.glow(mf.cylinder(0.13, 0.22, 9).move(-1.35, 1.35 + 0.22 * i, 0.26), ("#ff5fa8", "#fff6f0", "#5ae0c8")[i % 3], 1.0) for i in range(6)]; [k.T("steel", mf.sphere(0.17, 8, 5).move(-1.35, y, 0.26)) for y in (1.28, 2.75)]; k.lamp((x, 2.9, 1.4), "#ff7ac0", 18, 8); k.lamp((-3.0, 2.2, 1.2), "#ffb0d8", 6, 5)
    # both ends
    k.front((-12.4, 86.52), (12.4, 86.52), [(0, 14.4), (3.4, 14.4), (3.4, 17.0), (8.2, 17.0), (12.4, 20.5), (16.6, 17.0), (21.4, 17.0), (21.4, 14.4), (24.8, 14.4)], ("boards", "#8a5aa0"), [[(12.4 + 5.0 + a, b) for a, b in pk.shape("arch", 3.2, 3.4, rise=0.8)]])
    with k.here(0, 86.5, 0, 0):                                              # HOTEL INFERIOR from its back: warm door, balcony, lit rooms
        [k.T("wood", mf.box(18.0, 0.34, 0.36).move(0, y, 0.12), T) for y in (4.3, 8.6, 13.4)]; [win(k, (3 * i + j) % 8, -7.2 + 2.9 * i, 5.2 + 4.3 * j, 1.3, 2.0) for i in range(6) for j in range(2)]; [k.T("wood", mf.box(0.30, 3.8, 0.34).move(5.0 + e * 1.85, 0, 0.14), GRAB if False else "#ffd890") for e in (-1, 1)]; k.T("wood", mf.box(4.4, 0.36, 0.44).move(5.0, 3.72, 0.16), "#ffd890"); k.lamp((5.0, 3.0, 1.8), "#ffb860", 20, 9); [k.glow(octa((5.0 + 0.36 * i, 3.66, 0.42), 0.06), "#fff0b0", 1.3) for i in range(-5, 6)]; [win(k, q, x, 1.1, 1.3, 1.9) for q, x in ((1, -1.8), (6, -5.0))]
    for x in (-8.4, -3.0, 3.0, 8.4):                                         # the dead end: the old graveyard gate
        k.pillar(x, 176.9, 3.4, 0.42, ("cobble", "#9a8ac8"), sides=4, cap=None, base=0.5); k.T("tin", mf.box(1.0, 0.24, 1.0).move(x, 3.4, 176.9), "#c8b8e8"); pumpkin(k, x, 176.9, 180, 0.42, 3.64)
    [fence(k, (a, 176.9), (b, 176.9), 2.6, "#4a4488", gap=0.42, y=0.0) for a, b in ((-8.0, -3.4), (3.4, 8.0), (-2.6, 2.6))]; k.T("iron", tube_([(-2.7, 3.4, 176.9), (-1.4, 4.7, 176.9), (0, 5.2, 176.9), (1.4, 4.7, 176.9), (2.7, 3.4, 176.9)], 0.07, 0.07), "#4a4488")
    with k.here(0, 176.9, 180, 0):
        neon_shape(k, "worm", 0, 4.2, 1.1, "#ff7ab8", power=10)
    f = lambda x, z: -0.05 + max(0, z - 180) * 0.13 + 0.3 * math.sin(x * 0.4 + z * 0.3)                                                # noqa: E731
    low = lambda x, z: f(x, z) if x < 23.1 else -1.4                          # room 06 begins at x 24: no meadow above its ice                  # noqa: E731
    field(k, -30, 176.6, 23.0, 206, f, ("grass", "#5a8a8a"), 4.0); field(k, 23.0, 176.6, 23.8, 206, low, ("grass", "#5a8a8a"), 4.0); field(k, 23.8, 176.6, 30, 206, low, ("grass", "#5a8a8a"), 6.0); g = np.random.default_rng(21)
    for i in range(40):
        x, z = g.uniform(-22, 22), 179 + 24 * g.random(); tomb(k, x, z, 180 + g.uniform(-15, 15), (0, 1, 2, 7, 3)[i % 5], i, g.uniform(1.0, 1.5), g.uniform(-9, 9), solid=False, y=f(x, z) - 0.06, plain=True, tint="#a8c0e0")
    [tree(k, x, z, h, s, "#3a3a70", solid=False, y=f(x, z)) for x, z, h, s in ((-13, 184, 10, 31), (11, 187, 11, 32), (-5, 197, 9, 33), (20, 182, 9, 34))]; [open_grave(k, x, z, 180, power=5) for x, z in ((-1.5, 180.0), (3.6, 182.0), (-5.0, 183.0))]
    # sky: moon, stadium far away
    e = np.array([0, 1.7, 130.0]); c0 = (22, 145); hill(k, c0, 112, (9, 20), "#235a74", seed=5, n=48); hill(k, c0, 98, (4, 13), "#1c4662", seed=8, n=48); k.glow(round_(e + 104 * np.array(sky.dirs(6, 24)), e, 17.5), "#4a8aa0"); k.glow(round_(e + 105 * np.array(sky.dirs(6, 24)), e, 24), "#34718a"); t7.card_at(k, "moon", e, 6, 24, 102, 27, 27); t7.stars(k, e, 100, 90, 16, 5, (6, 24, 16)); [t7.cloud(k, e, az, el, 99 - i, w, "#2f6f88", "#5aa8b8", i) for i, (az, el, w) in enumerate(((348, 17, 40), (24, 20, 36), (330, 30, 34), (180, 24, 50), (90, 30, 44), (270, 26, 44)))]
    s = e + 96 * np.array(sky.dirs(17, 3.0)); u = np.array([s[2] - e[2], 0, -(s[0] - e[0])]) / 96; o = lambda q: [s + u * a + [0, b, 0] for a, b in q]                                                # noqa: E731
    k.glow(flat3(o([(-13, 0), (13, 0), (15, 7), (9, 9), (-9, 9), (-15, 7)]), e - s), "#5a4aa8"); k.glow(flat3(o([(-14.4, 6.4), (14.4, 6.4), (9, 8.8), (-9, 8.8)]), e - s) .move(*(unit(e - s) * 0.5)), "#ff8ac8"); [k.glow(flat3(o([(a - 0.4, 6), (a + 0.4, 6), (a + 0.4, 15), (a - 0.4, 15)]), e - s), "#4a3f98") for a in (-13, 13)]; [k.glow(flat3(o([(a - 2, 14), (a + 2, 14), (a + 2, 16.4), (a - 2, 16.4)]), e - s).move(*(unit(e - s) * 0.5)), "#fff0c0") for a in (-13, 13)]
    # the street
    [k.mass(-8.98 if s < 0 else 7.1, 0, z0, -7.1 if s < 0 else 8.98, 0.15, z1, ("boards", "#7a6a98"), ("planks", "#a89ac0"), step=2.0, name="wood walk") for s in (-1, 1) for z0, z1 in ((86.6 if s < 0 else 90.4, 176.4),)]
    # hearses, barrels and the piano are props of the show; a hearse has an unseen wall here
    [k.block((x, 1.0, z), (2.0, 2.0, 5.2), "metal hearse") for x, z in sky.HEARSES]
    for i, (x, z, yaw) in enumerate(((-7.0, 95.6, 90), (7.0, 100.6, 270), (-7.0, 113.2, 90), (7.0, 128.8, 270), (-7.0, 139.0, 90), (7.0, 148.6, 270), (-7.0, 159.6, 90), (7.0, 172.6, 270))):
        lantern(k, x, z, yaw, 4.8, "#ffa84a", 34, 14, 1.3)
    for i, (x, z, yaw) in enumerate(sky.COVER4):                             # things to duck behind, all of the street
        with k.here(x, z, yaw, 0):
            if i % 3 == 0:                                                   # a cart with hot bones
                k.T("wood", mf.box(1.9, 0.75, 0.95).move(0, 0.42, 0), "#e0407a"); k.T("wood", mf.box(2.0, 0.08, 1.05).move(0, 1.17, 0), "#ffe0b0"); [k.T("wood", mf.cylinder(0.42, 0.08, 10).rotate(x=90).move(e * 0.62, 0.42, 0.55), "#ffc04a") for e in (-1, 1)]; [k.T("wood", mf.box(0.07, 1.25, 0.07).move(e * 0.9, 1.2, 0), "#ffe0b0") for e in (-1, 1)]; [k.P(flat3([(0, 2.95, 0), (1.25 * math.cos(a), 2.42, 0.9 * math.sin(a)), (1.25 * math.cos(b), 2.42, 0.9 * math.sin(b))], (math.cos((a + b) / 2), 1.6, math.sin((a + b) / 2))), "#ff6a3a" if j % 2 else "#fff0d8") for j, (a, b) in enumerate((v, v + math.pi / 5) for v in np.arange(10) * math.pi / 5)]; [k.T("white", rod((-0.5 + 0.25 * j, 1.27, -0.15), (-0.4 + 0.25 * j, 1.27, 0.25), 0.05)) for j in range(5)]; k.block((0, 0.62, 0), (2.0, 1.24, 1.0), "wood cart"); k.lamp((0, 2.2, 0.2), "#ffb060", 7, 5); k.glow(octa((0, 2.36, 0), 0.08), "#ffe0a0", 1.3)
            elif i % 3 == 1:                                                 # coffins, delivered and not picked up
                for j, (a, h, r) in enumerate(((-0.42, 0.0, 88), (0.40, 0.0, 93), (0.0, 0.50, 84))):
                    with k.here(a * 0.0, a, r, h):
                        coffin(k, 2.0, 0.72, 0.42, ("#a05a3a", "#7a3ab0", "#2a8a80")[j])
                k.block((0, 0.5, 0), (2.0, 1.0, 1.4), "wood coffin")
            else:                                                            # a fountain that ran dry, with a guest
                k.T("tin", mf.lathe([(1.0, 0), (1.05, 0.2), (0.9, 0.3), (0.95, 0.8), (1.1, 0.92), (1.0, 0.95), (0.85, 0.7)], 10, smooth=False), "#a8a0d8"); k.T("tin", mf.lathe([(0.24, 0), (0.18, 0.9), (0.44, 1.15), (0.05, 1.25)], 8, smooth=False), "#a8a0d8"); pumpkin(k, 0, 0, 200, 0.26, 1.22); k.glow(mf.disc(0.86, 10).move(0, 0.62, 0), "#3aa8a0", 0.8); k.block((0, 0.5, 0), (1.9, 1.0, 1.9), "stone fountain")
    # the piano: ropes, a beam between two houses
    x, z = 0.6, 126.0; k.T("wood", mf.beam((-9.0, 13.0, z), (9.0, 13.0, z), 0.34, 0.40), "#8a5a4a"); [k.cable((x + a, 13.0, z), (x + a * 1.5, 10.9, z + b), 0, 0.03) for a, b in ((-0.5, -0.5), (0.5, -0.5), (-0.5, 0.6), (0.5, 0.6))]; k.T("steel", mf.cylinder(0.22, 0.14, 10).rotate(x=90).move(x, 12.72, z)); k.light_beam((x, 9.4, z), (x, 0.2, z), 0.9, 1.6, "#fff0b0", 0.16); k.lamp((x, 9.0, z), "#ffe0a0", 40, 12, (x, 0, z), 30)
    B = [((-9, 6.6, 101), (9, 7.2, 104)), ((-9, 7.4, 119), (9, 6.8, 116)), ((-9, 7.0, 137), (9, 7.6, 140)), ((-9, 7.6, 155), (9, 7.0, 152)), ((-9, 7.2, 168), (9, 7.4, 171))]
    for i, (a, b) in enumerate(B):
        k.bulbs(a, b, 13, sag=1.3, power=2.2, reach=6, every=4, hues=("#ffcf7a", "#ff8a5a", "#ffcf7a", "#7affc8"))
    for i, (z, sag) in enumerate(((110, 1.2), (146, 1.3))):                  # washing of the dead
        k.line((-9, 6.0, z), (9, 6.4, z + 1.5), ["tee"] if "tee" in k.cells_ else [], sag, 0.8, i) if "tee" in k.cells_ else None
    [k.fog(x, z, rx, rz, 0.42 + 0.02 * i, "#bfe8f0", 0.36, 14, i) for i, (x, z, rx, rz) in enumerate(((-3, 98, 5, 7), (4, 112, 5, 8), (-3, 126, 5, 8), (3.5, 141, 5, 8), (-3, 155, 5, 8), (2, 169, 6, 7), (0, 186, 14, 8)))]; [k.paint("puddle7", (x, 0.0, z), (0, 1, 0), 1.3, spin=s, up=(0, 0, 1)) for x, z, s in ((2.0, 94, 10), (-3.4, 119, 60), (3.6, 131, -30), (-1.0, 147, 20))]
    [k.paint("worm", (x, 1.9, z), n, 2.2) for x, z, n in ((-8.97, 124.6 + 0.4, (1, 0, 0)),)] if False else None; [bench(k, x, z, yaw, y=0.15) for x, z, yaw in ((-8.2, 122.6, 90), (8.2, 121.4, 270), (-8.2, 151.2, 90))]


def build(k):
    import build_floor7_dress2 as d2, build_floor7_dress3 as d3
    d01(k); d02(k); d03(k); d04(k); d2.build(k); d3.build(k)

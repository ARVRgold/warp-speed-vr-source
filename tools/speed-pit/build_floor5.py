#!/usr/bin/env python3
"""Floor 5 of THE PIT: DEEP CUTS. From a night pier down through a forest of tape, a drowned ship, a canyon and the trench into the belly of a fish: eleven rooms and a ride.
    /home/you/ashfall/campaign/speed/pit/floors/bake.sh build_floor5.py [--plan | --fast | --only=04 | --install]
The way leads north (z grows), from the surface (y = 0) down to -110. _sea: rock, water, checks. _paint: surfaces and pictures. _dress: things, lamps, stories.
This file: the shells and the marks."""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pitkit as pk  # noqa: E402
import build_floor5_sea as sea  # noqa: E402
from pitkit import flat, mf, ngon, plus, rect, rgb, smoothstep, unit  # noqa: E402,F401
from build_floor5_sea import curve, dunes  # noqa: E402
import build_floor5_paint as paint  # noqa: E402
import build_floor5_dress as dress  # noqa: E402

K = sea.Sea("deep-cuts", "DEEP CUTS", __file__); K.cover = "09-a"; K.tri_budget = 560000; K.room_tris = 13000
Y = {"01": -8.0, "02": -17.0, "03": -17.0, "04": -17.0, "05": -21.0, "06": -71.0, "07": -73.0, "08": -66.0, "09": -80.0, "10": -110.0, "11": -90.0, "ride": 0.0}
S = lambda a, b, x: smoothstep(a, b, np.asarray(x, float))                   # noqa: E731

# ---- 06: the canyon
Z6 = (177.8, 327.8); FALL = np.array([(177.8, 50), (190, 50), (196, 47.5), (215, 40), (235, 31), (250, 26), (270, 17), (290, 9), (304, 2.5), (314, 0), (327.8, 0)], float)
GATES = (216.0, 256.0, 292.0)


def mid6(z):
    return -14 + 7 * np.sin((np.asarray(z, float) - Z6[0]) / 150 * 2 * math.pi)


def half6(z):
    return 16.5 + 3.5 * np.sin((np.asarray(z, float) - Z6[0]) / 150 * 4 * math.pi + 1)


def fall(z):
    z = np.asarray(z, float); return sum(np.interp(z + d, FALL[:, 0], FALL[:, 1]) for d in (-3, -1, 1, 3)) / 4


def bed6(x, z):
    t = np.abs(x - mid6(z)) / half6(z); return fall(z) + 7.5 * np.clip((t - 0.42) / 0.58, 0, 1.2) ** 2 + dunes(0.5, 7, 3)(x, z)


def meet(f, *spots):
    """The ground comes level to its doors: spots of (x, z, height)."""
    def g(x, z):
        v = np.asarray(f(x, z), float)
        for a, b, h in spots:
            v = v + (h - v) * (1 - S(2.0, 5.0, np.hypot(np.asarray(x, float) - a, np.asarray(z, float) - b)))
        return v
    return curve(g)


def shore(z):
    """02: the sea bed goes down from the harbor to the forest."""
    return 9.0 * (1 - S(16.5, 36, z))


def bowl(x, z):
    d = np.hypot(np.asarray(x, float) - C10[0], np.asarray(z, float) - C10[1]); return 9.0 * np.clip((d - 24) / 18, 0, 1.2) ** 1.7 + dunes(0.8, 9, 8)(x, z)


C10, C11 = (-14.0, 511.24), (47.0, 419.0)
POOL = ((47.0, 421.0, 8.5, 9.5), (39.0, 409.0, 4.0, 3.2), (56.0, 410.0, 3.6, 3.0))      # 11: the green puddles


def puddles(x, z):
    d = np.min([np.hypot((np.asarray(x, float) - a) / p, (np.asarray(z, float) - b) / q) for a, b, p, q in POOL], 0); return -0.40 * (1 - S(0.86, 1.06, d)) + dunes(0.10, 5, 9)(x, z) * S(0.9, 1.3, d)


def plan(k):
    k.rock = {"02": (1.9, 7, 2), "06": (3.2, 9, 3), "07": (2.4, 6, 4), "09": (3.2, 10, 5), "10": (3.4, 10, 6), "11": (0.9, 5, 7)}; k.tall = {"01": 14.0}
    k.room("01", "PIER PRESSURE", rect(-11, -13, 11, 13), 14, y=Y["01"], ground=meet(dunes(0.30, 5, 1), (-4, 13, 0)), roof=flat(8.6), wall=("quay", "#6fa8a0"), floor=("sand", "#c8c08a"), ceil=None, light="#9fe0e0", amb=("#2a7a8a", 0.50), step=1.5, hero="a hole in the planks, and the sea below")
    k.room("02", "TAPE FOREST", rect(-14, 15.2, 10, 57.2), 16, y=Y["02"], ground=meet(lambda x, z: shore(z) + dunes(0.45, 6, 2)(x, z), (-4, 15.2, 9.0), (4, 57.2, 0)), roof=curve(lambda x, z: 15.2 + 0.7 * dunes(1, 5, 12)(x, z)), wall=("rock", "#8a9a5a"), floor=("sand", "#d8bc70"), ceil=("canopy", "#ffffff"), light="#e8e08a", amb=("#5a7a3a", 0.48), step=1.75, hero="cassette tape, fourteen meters high")
    k.room("03", "THE LONG CORRIDOR", [(1.5, 59.4), (6.5, 59.4), (6.5, 87.4), (9, 87.4), (9, 97.4), (-1, 97.4), (-1, 87.4), (1.5, 87.4)], 5, y=Y["03"], wall=("damask", "#5fa8a0"), floor=("damask", "#58a098"), ceil=("damask", "#58a098"), light="#ffb070", amb=("#2a6a7a", 0.46), step=1.25, hero="a ship on its side: the doors are holes")
    k.room("04", "BOILER ROOM", rect(-9, 99.4, 11, 123.4), 18, y=Y["04"], wall=[(1.5, "tin", "#5a6a5a"), (5.5, "tin", "#c8744c"), (11.0, "tin", "#d0a850"), (None, "tin", "#5aa898")], floor=("checker", "#b8a488"), ceil=("tin", "#8a9078"), light="#ff9a4a", amb=("#6a8068", 0.47), step=1.5, hero="the water comes up, you with it")
    k.room("05", "THE BALLROOM", rect(-27, 125.6, 15, 175.6), 24, y=Y["05"], ground=flat(0.0), wall=[(3.0, "coffer", "#e8c878"), (None, "damask", "#7a90e0")], floor=("coffer", "#f0d088"), ceil=("planks", "#f0b070"), light="#ffe0a0", amb=("#5a7ae0", 0.50), step=2.0, hero="a ballroom on its head")
    z = np.arange(Z6[0], Z6[1] + 0.1, 10.0); r = k.room("06", "THE DROP", [(float(mid6(q) + half6(q)), float(q)) for q in z] + [(float(mid6(q) - half6(q)), float(q)) for q in z[::-1]], 76, y=Y["06"], ground=meet(bed6, (-16, 177.8, 50), (-16, 327.8, 0)), roof=curve(lambda x, z: fall(z) + 24.5 + dunes(1.2, 9, 13)(x, z)), wall=("rock", "#5a9ab8"), floor=("sand", "#c8d0a8"), ceil=("rock", "#5aa8c8"), light="#a8f0f0", amb=("#2a8ab0", 0.50), step=2.4, hero="a canyon that falls fifty meters")
    q = np.linspace(Z6[0], Z6[1], 9); r.slices = [(float(np.min(mid6(np.linspace(a, b, 5)) - half6(np.linspace(a, b, 5)))), Y["06"] + float(fall(b)) - 0.8, a, float(np.max(mid6(np.linspace(a, b, 5)) + half6(np.linspace(a, b, 5)))), Y["06"] + float(fall(a)) + 25.5, b) for a, b in zip(q[:-1], q[1:])]
    k.room("07", "JELLY DISCO", rect(-28, 330.2, 0, 364.2), 14, y=Y["07"], ground=dunes(0.6, 6, 4), roof=curve(lambda x, z: 13.0 - 2.4 * np.abs(dunes(1.2, 7, 14)(x, z))), wall=("rock", "#8a6ac0"), floor=("sand", "#9a80c8"), ceil=("rock", "#6a50a8"), light="#d8a8ff", amb=("#5a3a9a", 0.46), step=1.8, hero="dark, but for the dancers")
    k.room("08", "HEAD OFFICE", rect(-28, 366.4, 0, 402.4), 9, y=Y["08"], ground=pk.bump(-9, 360, -6, 369.4, -4.0), wall=[(1.1, "tiles", "#c8d0dc"), (None, "tiles", "#4c5264")], floor=("tiles", "#a0a8b8"), ceil=("tin", "#5a6070"), light="#f4f8ff", amb=("#5a6a90", 0.46), step=1.75, hero="the agency at the bottom of the sea")
    k.room("09", "BIG WALTER", rect(-46, 403.4, 18, 467.4), 40, y=Y["09"], ground=meet(dunes(1.0, 11, 5), (-14, 467.4, 0)), roof=curve(lambda x, z: 38.5 + 1.0 * dunes(1, 9, 15)(x, z)), wall=("rock", "#4a80c8"), floor=("sand", "#dccfae"), ceil=("rock", "#4a88d8"), light="#c0e0ff", amb=("#2a60b8", 0.50), step=2.8, hero="somebody big, in chains")
    k.room("10", "THE TRENCH", ngon(*C10, 42, 24, 7.5), 46, y=Y["10"], ground=curve(bowl), roof=curve(lambda x, z: 44.5 + 1.2 * dunes(1, 9, 16)(x, z)), wall=("rock", "#8488b8"), floor=("sand", "#a89cc4"), ceil=("rock", "#6a6c9c"), light="#ffb070", amb=("#4a5cac", 0.50), step=3.0, hero="a light that asks you to come")
    k.room("11", "THE BELLY", ngon(*C11, 17, 20, 9, 19), 16, y=Y["11"], ground=curve(puddles), roof=curve(lambda x, z: 15.6 - 8.6 * np.clip(np.hypot((x - C11[0]) / 17, (z - C11[1]) / 19 * 0.55), 0, 1) ** 2.2), wall=("flesh", "#c86890"), floor=("flesh", "#d88a98"), ceil=("flesh", "#a04a88"), light="#ffb0b8", amb=("#7a3a8a", 0.46), step=1.6, hero="a night club that was swallowed")
    k.room("ride", "THE RIDE", rect(36, 180, 84, 344), 30, y=Y["ride"], light="#ffc890", amb=0.5, step=4.0)
    D = lambda a, b, x, z, kind, y=None, w=2.6, h=2.6, yaw=0: k.door(a, b, x, z, yaw, w, h, kind, y=y, look=("tin", "#7a7060"))                                       # noqa: E731
    D("01", "02", -4.0, 14.1, "door_gate", -8.0); D("02", "03", 4.0, 58.3, "door_hatch", -17.0); D("03", "04", 0.6, 98.4, "door_hatch", -17.0); D("04", "05", 3.0, 124.5, "door_hatch", -3.8); D("05", "06", -16.0, 176.7, "door_hatch", -21.0); D("06", "07", -16.0, 329.0, "door_gate", -71.0); D("07", "08", -7.5, 365.3, "door_hatch", -70.0); D("09", "10", -14.0, 468.5, "door_gate", -80.0)
    for x in (-23.0, -14.0, -5.0):                                           # the panorama: whoever stands in the office sees Walter in his sea
        k.pane("08", "09", x, 402.9, 0, 6.0, 3.5, 0.6, look=("tin", "#8a90b0"))
    for i in range(7):                                                       # the long wall of the ballroom, arches at the bottom
        k.pane("05", None, 15.3, 129.6 + 7 * i, 90, 4.4, 15.0, 3.4, form="cup", look=("coffer", "#e8c878"), block=True)
    k.pane("03", None, 9.3, 92.4, 90, 4.4, 2.8, 1.1, form="octo", look=("tin", "#c8a060"), block=True)
    k.breach("09", 18.0, WHALE[2], 90, 14.6, HOLE9, 2.6, 19, ("rock", "#4a80c8"), seed=11)      # 09: here Walter goes out, through the wall
    # 03: the holes of the morays: left and right as niches, above and below as shafts
    for i, (side, u, v) in enumerate(HOLES):
        if side in "LR":
            k.recess("03", 1.5 if side == "L" else 6.5, u, 90 if side == "L" else 270, 1.1, 1.1, 2.2, v - 0.55, form="round", look=("tin", "#6a4a38"), back=("tin", "#20161e"), solid=True)
        else:
            (k.pit if side == "F" else k.skylight)("03", ngon(v, u, 0.55, 12), 2.2, ("tin", "#6a4a38"), **(dict(bottom=("tin", "#20161e")) if side == "F" else dict(top=("tin", "#20161e"))))


HOLE9 = [(round(10.2 * r * math.cos(t), 3), round(7.5 + 7.2 * r * math.sin(t), 3)) for t, r in zip(np.linspace(0, 2 * math.pi, 23)[:-1], (1.0, 0.90, 1.02, 0.88, 1.0, 0.95, 1.0, 0.89, 1.03, 0.92, 1.0, 0.87, 0.99, 0.94, 1.02, 0.90, 1.0, 0.93, 1.02, 0.89, 1.0, 0.92))]      # as Walter is: 12.2 m from fin to fin, 6.3 m high, and rock breaks ragged
HOLES = (("R", 65.0, 2.6), ("L", 67.2, 2.0), ("F", 69.4, 4.6), ("C", 70.6, 3.2), ("L", 72.8, 3.2), ("R", 74.6, 1.6), ("C", 76.4, 4.8), ("F", 78.0, 3.1), ("R", 79.8, 3.2), ("L", 81.6, 2.4), ("F", 83.6, 5.0), ("C", 85.4, 4.0))      # side, z, height or x


# =============================================================================================== the rooms: what one stands on, and the marks
def deck(k, x0, z0, x1, z1, y, t=0.25, top=("planks", "#c89a68"), side=("tin", "#6a4a34"), name="wood deck", step=1.5):
    k.mass(x0, y - t, z0, x1, y, z1, side, top, ("planks", "#8a6a4a"), True, name, step, under=True)


def circle(name, k, n, c, r, y, turn=0.0, rz=None, alt=0.0):
    k.ring(name, n, c, r, y, turn, rz, alt)


def r01(k, key):
    y = 10.2
    for a in ((-11, -13, -1.5, 1.0), (1.5, -13, 11, 1.0), (-1.5, -13, 1.5, -6.0), (-1.5, -3.0, 1.5, 1.0)):
        deck(k, *a, y)
    k.spots("start", [(-1.8, y, -11.4, 0), (-0.6, y, -11.4, 0), (0.6, y, -11.4, 0), (1.8, y, -11.4, 0)]); k.spot("fins", 2.9, -8.6, 215, y); k.mark("hole", 0, -4.5, 0, y=y); k.spot("van", -7.2, -8.2, 50, y)
    k.airs("ring", [(0, 5.0, -1.2, 0), (4.6, 3.4, 4.2, 42), (0.6, 2.6, 8.8, 300)]); k.bed("oyster", [(-6.6, 5.4, 115)]); k.mark("exit", -4.0, 12.4, 0, y=1.3); k.mark("gate", -4.0, 14.1, 180, y=1.3, loose=True); k.bed("item", [(-4.6, 7.2), (6.6, -6.5), (-7.0, -5.0), (5.4, 9.2)]); k.bed("foe", [(-6, -2), (6, 0), (3, 7), (-2, 5), (8, 6), (-8, 0), (0, 10), (3, -7)]); circle("high", k, 8, (0, 5), 6.5, 4.6, 20, 5.5, 1.2); k.bed("jukebox", [(6.8, 3.0, 250)])


def r02(k, key):
    k.s.box_collider((-2, k.rooms["02"].y + 15.1, 36.2), (24, 3.0, 42), name="slab", layer="player")       # a hand below the canopy it ends: the picture stays crisp
    k.bed("start", [(-5.8, 17.6, 0), (-4.4, 17.6, 0), (-3.0, 17.6, 0), (-4.4, 19.2, 0)], up=1.0); k.mark("exit", 4.0, 56.4, 0, y=1.3); k.bed("gun", [(-2.2, 21.8, 190)]); k.bed("clearing", [(-3.0, 45.0, 180)]); k.bed("car", [(-3.4, 47.4, 205)])
    k.airs("puff", [(-7, 7.4, 30, 160), (3, 7.0, 31, 200), (-9, 5, 41, 130), (4.5, 6, 41, 220), (-3, 8.5, 48, 180), (-9, 4.5, 50, 140), (5, 4.5, 50, 210), (-2, 11.5, 42, 180)]); k.bed("item", [(-1.0, 20.4), (6.5, 38.0), (-10.5, 46.0), (6.8, 52.5)])
    k.bed("foe", [(-7, 32, 170), (3, 33, 190), (-8, 40, 160), (4, 43, 220), (-7, 51.5, 150), (0, 53, 190), (5, 48, 220), (-2, 38.5, 180)], up=4.5); k.airs("high", [(-9, 11, 34, 150), (5, 11, 34, 210), (-10, 9, 44, 110), (6, 9, 44, 250), (-7, 12, 52, 160), (3, 12, 52, 200), (-2, 13, 38, 180), (-2, 6, 54, 180)])


def r03(k, key):
    k.marks("start", [(3.0, 61.4, 0), (5.0, 61.4, 0), (3.0, 63.0, 0), (5.0, 63.0, 0)]); k.mark("exit", 0.6, 96.6, 0, y=1.3); k.airs("path", [(4, 2.5, z, 0) for z in (62, 68, 74, 80, 86)] + [(4, 2.5, 92, 0)])
    for i, (side, u, v) in enumerate(HOLES):
        nm = "hole%d" % (i + 1)
        if side in "LR":
            x, yaw = (1.5, 90) if side == "L" else (6.5, 270); q = 1 if side == "L" else -1; k.mark(nm, x + 0.06 * q, u, yaw, y=v); k.mark(nm + "b", x + q, u, yaw, y=v)
        else:
            y = 0.0 if side == "F" else 5.0; k.mark(nm, v, u, 180, y=y); k.mark(nm + "b", v, u, 180, y=y + (1 if side == "F" else -1))
    k.mark("window", 9.0, 92.4, 270, y=2.5); k.airs("outside", [(13.5, 2.5, 85.5, 0), (13.5, 2.5, 92.4, 270), (13.5, 2.5, 98.6, 180)]); k.mark("mirror", -0.6, 92.4, 90, y=2.4); k.marks("item", [(2.4, 90.0, 60), (7.2, 95.6, 220), (2.6, 74.0, 90), (5.4, 82.0, 270)])
    k.marks("foe", [(4, 72.2, 180), (4, 75.4, 180), (3, 80.4, 180), (5, 80.4, 180), (2, 91.6, 180), (6, 91.6, 180), (1, 93.6, 140), (7.4, 94.0, 220)]); k.airs("high", [(4, 3.4, 67, 180), (4, 1.8, 71.5, 180), (4, 3.2, 75.5, 180), (4, 1.8, 79, 180), (4, 3.2, 82.5, 180), (2, 3.4, 90, 180), (6, 3.4, 90, 180), (4, 2.5, 94.5, 180)])


A4, B4 = 5.5, 11.0                                                           # the balconies: L1 lies in the west and south, L2 in the east and north; never three storeys over one spot


def r04(k, key):
    t, side = ("checker", "#b89a78"), ("tin", "#8a5238"); G = lambda *a: k.mass(a[0], a[4] - 0.3, a[1], a[2], a[4], a[3], side, t, side, True, "metal balcony", 1.5, under=True)                  # noqa: E731
    G(-9, 99.4, -4.6, 123.4, A4); G(-4.6, 99.4, 4.2, 103.6, A4); G(6.6, 103.8, 11, 123.4, B4); G(-4.4, 119.2, 6.6, 123.4, B4)
    k.marks("start", [(-0.8, 101.4, 0), (0.6, 101.4, 0), (2.0, 101.4, 0), (0.6, 102.8, 0)]); k.mark("exit", 3.0, 122.4, 0, y=14.5); k.mark("funnel", 3.0, 123.3, 180, y=14.5); k.mark("funnel2", 3.0, 125.2, 180, y=14.5, loose=True); k.spot("up1", -5.4, 111.5, 90, A4); k.spot("up2", 7.4, 112.5, 270, B4); [k.spot("foe%d%d" % (n, i + 1), x, z, yaw, y) for n, y, rows in ((1, 0, ((-2.4, 118.4, 170), (4.4, 118.4, 190), (0.2, 114.2, 180), (2.6, 110.6, 180))), (2, A4, ((-6.8, 120.4, 170), (-6.8, 116.4, 170), (-6.8, 103.4, 20), (1.0, 101.4, 330))), (3, B4, ((8.8, 121.4, 200), (8.8, 117.0, 200), (4.4, 121.4, 180), (-1.8, 121.4, 160)))) for i, (x, z, yaw) in enumerate(rows)]; k.mark("wheel1", 1.0, 118.9, 180, y=1.2); k.mark("wheel2", -8.9, 112.0, 90, y=A4 + 1.2); k.mark("wheel3", 10.9, 113.0, 270, y=B4 + 1.2)
    k.spot("level1", 1.0, 111.5, 0, 0); k.spot("level2", -6.8, 111.5, 90, A4); k.spot("level3", 8.8, 112.5, 270, B4); k.spots("item", [(-3.4, 0, 101.2, 20), (9.4, 0, 121.4, 220), (-7.6, A4, 121.6, 160), (9.6, B4, 105.2, 320)])
    k.spots("foe", [(-3, 0, 116, 180), (5, 0, 116, 180), (5, 0, 106.5, 230), (-6.6, A4, 118, 170), (-6.8, A4, 104, 20), (1.6, A4, 101.6, 0), (8.8, B4, 119.5, 210), (0, B4, 121.2, 180)]); k.airs("high", [(1, 8, 111, 180), (-2, 7, 108, 30), (4, 7, 114, 220), (1, 13, 111, 180), (-2, 13, 106, 20), (4, 13.5, 116, 200), (-6, 13, 112, 90), (3, 15.5, 108, 0)])


def r05(k, key):
    c = (-6.0, 150.0); k.airs("start", [(2.0, 17.6, 128.0, 0), (4.0, 17.6, 128.0, 0), (2.0, 17.6, 129.8, 0), (4.0, 17.6, 129.8, 0)]); k.mark("exit", -16.0, 174.9, 0, y=1.3); k.airs("beam", [(-20.4, 2.0, 143.0, 90), (9.2, 2.0, 157.4, 270), (-20.6, 2.0, 159.6, 90), (7.8, 2.0, 140.6, 270)]); k.airs("hole", [(x, 0.72, 160.98, 180) for x in (-11.6, -9.2, -2.8, -0.4)]); k.mass(-13.0, 0, 161.0, 1.0, 1.4, 172.0, ("planks", "#8a5a3a"), ("planks", "#c88a5a"), name="wood stage", step=1.75); k.steps((-6.0, 0, 157.6), (-6.0, 1.4, 161.0), 4.0, ("carpet", "#c03048"), rails=False)
    k.spot("boss", -6.0, 166.6, 180, 1.4); k.spot("stage", -6.0, 163.0, 180, 1.4); circle("orbit", k, 8, c, 13.5, 8.0, 0, 16.0, 4.0); k.mark("fork", -20.0, 166.0, 140); k.marks("item", [(-22, 130, 45), (10, 134, 330), (-23, 152, 90), (9, 168, 230)]); k.marks("foe", [(-18, 146, 90), (8, 146, 270), (-14, 156, 120), (4, 156, 240), (-20, 136, 40), (10, 138, 320), (-6, 142, 0), (-6, 154, 180)])
    circle("high", k, 8, c, 15.5, 13.0, 22.5, 19.0, 5.0); k.airs("outside", [(24.0, 9.0, 122.0, 0), (26.0, 10.0, 150.6, 0), (24.0, 9.0, 179.0, 180)])


def along6(z, dx=0.0, up=7.0):
    """A place in the canyon: over its middle line, looking down the way."""
    a, b = float(mid6(z)), float(mid6(z + 1)); return float(mid6(z)) + dx, float(fall(z)) + up, float(z), math.degrees(math.atan2(b - a, 1.0)) % 360


def r06(k, key):
    k.bed("start", [(-17.4, 180.2, 0), (-16.0, 180.2, 0), (-14.6, 180.2, 0), (-16.0, 181.8, 0)], up=1.0); k.airs("path", [along6(z, 0, 6.2) for z in np.linspace(184, 322, 14)]); k.airs("side", [along6(z - 7.0, d, 6.2) for z, d in zip(GATES, (3.0, -3.0, 3.0))]); k.bed("scooter", [(-13.6, 187.0, 180)]); k.airs("ring", [along6(z, d, u) for z, d, u in ((196, 0, 7), (205, 3, 7.5), (211, 0, 6.5), (224, -4, 7), (234, 3, 9), (244, 5, 6), (251, 0, 6.5), (264, -5, 8), (275, 2, 6), (285, 1, 7), (301, -4, 7), (311, 0, 6))])
    k.airs("gate", [along6(z, 0, 6.2) for z in GATES]); k.airs("hunt", [(float(mid6(z) + s * (half6(z) - 5.0)), float(fall(z)) + u, z, 90 if s < 0 else 270) for z, s, u in ((200, -1, 9), (208, 1, 10), (232, -1, 10), (249, 1, 9), (268, -1, 9), (280, 1, 10))]); k.bed("land", [(-14.0, 320.0, 0)]); k.mark("exit", -16.0, 326.6, 0, y=1.3)
    k.bed("item", [(-9.6, 184.6), (float(mid6(237)) - 4, 237.0), (float(mid6(276)) + 4, 276.0), (-9.0, 318.0)]); k.bed("foe", [(-19, 188), (-8, 188), (float(mid6(226)), 226.0), (float(mid6(246)), 246.0), (float(mid6(266)), 266.0), (float(mid6(284)), 284.0), (-19, 316), (-10.5, 324)]); k.airs("high", [along6(z, d, u) for z, d, u in ((192, -5, 11), (192, 5, 11), (230, 0, 13), (240, -4, 13), (270, 0, 13), (282, 3, 13), (308, -4, 12), (318, 4, 12))])


def r07(k, key):
    k.bed("start", [(-17.4, 333.4, 0), (-16.0, 333.4, 0), (-14.6, 333.4, 0), (-16.0, 335.0, 0)], up=1.6); k.mark("exit", -7.5, 363.4, 0, y=4.3, loose=True); k.airs("path", [(-17.6, 3.6, 337.0, 20), (-17.6, 3.2, 342.6, 0), (-17.4, 3.0, 348.0, 0), (-12.6, 3.0, 353.6, 50), (-10.4, 3.6, 358.0, 30), (-7.5, 4.3, 361.6, 0)]); k.airs("hide", [(-24.6, 2.2, 350.6, 90), (-3.0, 2.2, 346.4, 270), (-24.4, 2.4, 340.0, 90)]); k.mark("middle", -14.0, 347.5, 0, y=5.5); k.mark("school", -14.0, 354.5, 180, y=6.0); k.airs("jelly", [(-20, 4.5, 338.5, 90), (-11, 5.5, 338.5, 270), (-6, 3.6, 341, 270), (-22.5, 6.5, 343, 90), (-15.5, 3.4, 342.5, 0), (-9.5, 7.5, 344.5, 270), (-19, 7.0, 348, 90), (-5.5, 5.2, 348.5, 270), (-23, 3.8, 350, 90), (-13, 8.0, 350.5, 0), (-18, 3.6, 354.5, 0), (-9, 4.0, 354, 180), (-22, 6.8, 357, 120), (-13, 5.0, 359, 180)])
    k.bed("item", [(-23.5, 336.5), (-4.6, 336.5), (-24, 358), (-14.5, 361)]); k.bed("foe", [(-20, 344), (-8, 344), (-22, 352), (-6, 352), (-14, 341), (-14, 356), (-18, 360), (-10, 360)]); circle("high", k, 8, (-14, 347.5), 8.0, 6.5, 22.5, 10.0, 1.8)


def r08(k, key):
    k.mark("pool", -7.5, 367.9, 0, y=0.0); k.marks("start", [(-10.4, 367.6, 0), (-10.4, 369.0, 0), (-9.2, 370.4, 0), (-7.5, 370.4, 0)]); [k.mark("window%d" % (i + 1), x, 402.3, 180, y=2.35) for i, x in enumerate((-23.0, -14.0, -5.0))]; k.mark("whale", *WHALE[::2], 90, y=WHALE[1] - 14.0); k.mark("gun", -5.0, 372.4, 200); k.mark("out", -14.0, 406.9, 180, y=2.35); k.airs("angler", [(-34.0, 2.6, 417.5, 90), (-14.0, 2.6, 419.0, 90), (6.0, 2.6, 417.5, 90)]); k.mark("bite", -14.0, 404.0, 180, y=2.35)
    k.airs("vent", [(-27.95, 2.2, 376.0, 90), (-0.05, 2.2, 380.0, 270), (-27.95, 2.2, 392.0, 90), (-0.05, 2.2, 394.0, 270)]); k.mark("desk", -14.0, 393.4, 180); k.mark("exit", -14.0, 400.6, 0); k.marks("item", [(-25.6, 369.4, 60), (-3.0, 374.0, 300), (-25.4, 399.6, 140), (-2.6, 399.6, 220)])
    k.marks("foe", [(-20, 384, 180), (-8, 384, 180), (-24, 380, 150), (-4, 386, 210), (-22, 397.5, 180), (-6, 397.5, 180), (-14, 387, 180), (-14, 377, 180)]); k.airs("high", [(-20, 6.5, 374, 45), (-8, 6.5, 376, 315), (-24, 6.5, 384, 90), (-4, 6.5, 384, 270), (-20, 6.5, 394, 135), (-8, 6.5, 394, 225), (-14, 6.5, 380, 0), (-14, 6.5, 398, 180)])


WHALE = (-14.0, 17.6, 438.0)                                                 # the middle of Walter, his nose to the east; his right side looks at the station


def r09(k, key):
    k.s.box_collider((-14, k.rooms["09"].y + 38.2, 435.4), (64, 3.0, 64), name="slab", layer="player")      # nobody rubs the nose on the roof
    x, y, z = WHALE; k.bed("start", [(-16, 406.4, 0), (-14.6, 406.4, 0), (-13.2, 406.4, 0), (-14.6, 408.0, 0)], up=14.2); k.mark("whale", x, z, 90, y=y); k.bed("lock", [(x - 12.5, z - 11.0), (x + 11.0, z - 12.0), (x - 12.0, z + 11.5), (x + 11.5, z + 11.0)], up=3.4, mid=(x, z)); k.mark("sock", x + 6.0, z, 0, y=y + 3.6); k.mark("eye", x + 8.0, z - 6.4, 0, y=y - 0.4); circle("orbit", k, 8, (x, z), 19.0, 13.0, 22.5, 19.0, 7.0); k.mark("exit", -14.0, 466.2, 0, y=1.3); k.bed("chain", [(x - 12.5, z - 11.0), (x + 11.0, z - 12.0), (x - 12.0, z + 11.5), (x + 11.5, z + 11.0)], up=0.9, mid=(x, z)); k.mark("sockpull", x + 6.0, z - 2.4, 0, y=y + 3.6)
    k.bed("item", [(-36, 416), (8, 416), (-36, 456), (8, 456)]); k.bed("foe", [(-30, 420), (2, 420), (-34, 438), (8, 438), (-30, 456), (2, 456), (-14, 418), (-14, 458)]); circle("high", k, 8, (x, z), 23.0, 16.0, 0, 21.0, 6.0)


def r10(k, key):
    c = C10; k.airs("start", [(-15.4, 31.8, 473.6, 0), (-14.0, 31.8, 473.6, 0), (-12.6, 31.8, 473.6, 0), (-14.0, 31.8, 475.2, 0)]); k.mark("boss", *c, 180, y=18.0); k.mark("mouth", c[0], c[1] - 6.5, 180, y=18.0); circle("orbit", k, 12, c, 26.0, 13.0, 0, None, 9.0); k.mark("lure", *c, 180, y=5.0); k.airs("edge", [(c[0] + 33 * math.sin(a), 20.0, c[1] + 33 * math.cos(a), math.degrees(a + math.pi) % 360) for a in (0, math.pi / 2, math.pi, 1.5 * math.pi)]); circle("mine", k, 8, c, 21.0, 11.0, 22.5, None, 9.0); k.bed("exit", [(c[0], c[1] + 26.0, 180)]); k.bed("item", [(-36, 498), (8, 498), (-34, 528), (6, 528)])
    k.bed("foe", [(c[0] + 18 * math.sin(math.radians(a)), c[1] + 18 * math.cos(math.radians(a))) for a in range(0, 360, 45)]); circle("high", k, 8, c, 30.0, 26.0, 11, None, 6.0)


SAFE = ((41.4, 412.0, 30, 0), (52.8, 414.4, 330, 1), (36.6, 424.4, 90, 2), (57.0, 430.0, 220, 1))      # 11: cases of the road crew, high enough for a soup of shock rings: x, z, yaw, which


def r11(k, key):
    x, z = C11; k.marks("start", [(x - 2.1, z - 16.0, 0), (x - 0.7, z - 16.2, 0), (x + 0.7, z - 16.2, 0), (x + 2.1, z - 16.0, 0)]); k.mark("heart", x, z + 14.6, 180, y=5.6); k.spots("safe", [(sx, 1.05, sz, sy) for sx, sz, sy, _ in SAFE]); k.mark("exit", x, z - 13.0, 180); k.mark("bar", x + 9.6, z + 3.0, 90); k.airs("vent", [(x - 14.2, 2.6, z - 5.0, 80), (x + 14.6, 2.6, z - 4.0, 280), (x - 13.6, 2.6, z + 8.0, 110), (x + 12.6, 2.8, z + 10.5, 240)])
    k.marks("item", [(x - 11.0, z - 12.0, 40), (x + 10.4, z - 12.4, 320), (x - 12.6, z + 2.0, 90), (x + 6.4, z + 12.4, 200)]); k.marks("foe", [(x - 7, z + 2, 160), (x + 7, z + 2, 200), (x - 4, z + 9, 180), (x + 4, z + 9, 180), (x - 7.5, z - 1.4, 100), (x + 11, z - 7, 300), (x, z + 5, 180), (x, z - 5, 180)]); circle("high", k, 8, (x, z), 8.0, 7.0, 22.5, 9.0, 1.5)


def rride(k, key):
    k.mark("ride1", 60, 190, 0, y=0.0); k.mark("ride2", 60, 306, 0, y=0.0); [k.mark("crowd%d" % (i + 1), 48 + 8.0 * i, 338.5, 180, y=2.2) for i in range(4)]; [k.mark("start%d" % (i + 1), 60, 187 + 2.0 * i, 0, y=2.6) for i in range(4)]; k.mark("exit", 60, 306, 0, y=2.6); k.mark("sea", 60, 262, 0, y=0.0); k.mark("sun", 60, 400, 180, y=16.0)
    k.s.box_collider((60, -2.4, 262), (60, 0.5, 180), name="slab", layer="player"); [k.s.box_collider((x, 12, 262), (0.5, 30, 180), name="wall", layer="player") for x in (32, 88)]; [k.s.box_collider((60, 12, z), (60, 30, 0.5), name="wall", layer="player") for z in (174, 348)]


ROOMS = {"01": r01, "02": r02, "03": r03, "04": r04, "05": r05, "06": r06, "07": r07, "08": r08, "09": r09, "10": r10, "11": r11, "ride": rride}


def views(k):
    V = """01-a 0 11.85 -11.6 -1 9.6 0 95|01-b 7 11.85 -1.5 -8 10.6 -10 95|01-c 0 5 -4 -2 2 10 95|01-d 6 3 10 -4 6 -5 95|02-a -4.4 10.2 18 -2 6 40 95|02-b 6 3 50 -6 6 36 95|02-c -3 9 38 -3 2 50 95|02-d -8 2 50 0 14 40 95|03-a 4 2.5 60.6 4 2.5 80 95|03-b 4 2.5 80 5 2.4 95 95|03-c 1 2.4 90 9 2.5 93 95|03-d 4 3 88.5 4 2.4 64 95
    04-a 0.6 1.65 100.6 2 6 116 100|04-b -6 7.15 121 8 6 106 95|04-c 9 12.65 105 -4 8 118 95|04-d 1 14 104 3 14.5 123 95|05-a 3 18 127 -8 6 160 95|05-b -20 3 134 10 9 160 95|05-c -4 5 146 -6 4 168 90|05-d 9 12 170 -10 14 140 95|05-menu -9 4.2 142 1.5 8.4 164 88|06-a -16 52 179 -14 48 210 95|06-b -5 43 224 -14 33 256 95|06-c -13 18 270 -12 12 294 95|06-d -14 6 306 -14 2 326 95
    07-a -16 4 332.4 -13 5 350 95|07-b -17 3 361 -12 5 342 95|07-c -14 6 347 -7.5 5 364 95|08-a -10.4 1.65 368.4 -14 2.4 396 95|08-b -14 1.65 397.8 -13 -3 420 95|08-c -25 1.65 398 -6 2 372 95|08-d -7.5 -1.2 368 -7.5 4 374 95|09-a -14.6 15.8 407 -14 14 438 95|09-b 8 4 420 -20 14 440 95|09-c -20 9 459 -13 14 406 95|09-d -14 3 436 -10 40 440 95|09-e -10 15 422 18 21 438 95|09-eh -10 15 422 18 21 438 95|09-fh 6 18 438 40 22 440 95|09-gh -14 15.8 407 18 21 438 95
    10-a -14 31.8 474 -14 16 511 95|10-b 4 7 498 -20 14 520 95|10-c -40 14 511 -14 18 511 90|11-a 47 1.65 402.6 47 5 430 95|11-b 36 1.65 421 58 3 416 95|11-c 53 1.65 430 40 3 406 95|11-d 47 1.65 419 47 14 424 95|ride-a 60 4.2 190 60 5 330 90|ride-b 60 3 300 55 6 340 80|ride-c 60 3 250 90 10 200 95"""
    if os.environ.get("DEEP_NEAR"):                                          # the eye of a swimmer right under every ceiling (only on request)
        V += "|02-n -2 14.0 38 -2 15.3 42 95|03-n 4 4.0 75 4 5 79 95|04-n 1 16.8 109 1 18 113 95|05-n -5 22.8 150 -5 24 154 95|06-n -13 52.2 238 -13 53.4 242 95|07-n -12 9.4 338 -12 11 342 95|09-n -14 36.4 420 -14 38.2 424 95|09-w -44 14 440 -20 10 420 95"
    for q in V.replace("\n", "|").split("|"):
        n, *v = q.split(); v = list(map(float, v)); k.view(n, n.rsplit("-", 1)[0], v[:3], v[3:6], v[6]); k.shots_[-1].update(dict(open=["hole"]) if n.endswith("h") else {}); k.shots_[-1].update({"04-a": dict(top=-99), "04-b": dict(top=-11.8), "04-c": dict(top=-6.3)}.get(n, {}))


def assemble(k):
    for w in k.panes:
        if w["block"]:
            k.into(w["a"]); r = k.cur; x, y, z = w["at"]
            with k.here(x, z, w["yaw"], y - r.y):
                k.block((0, w["h"] / 2, 0), (w["w"] + 0.1, w["h"] + 0.1, 0.12), "glass pane", "player")
    for key in k.order:
        k.into(key); ROOMS[key](k, key); k.into(key); getattr(dress, "d" + key)(k, key, sys.modules[__name__])


if __name__ == "__main__":
    paint.materials(K, ["rock", "sand", "quay", "carpet", "parquet", "coffer", "damask", "flesh", "canopy", "tin", "tiles", "planks", "checker"]); sea.teach(K, linked=[("08", "09"), ("09", "08")], nodoor=[("08", "09"), ("10", "11"), ("11", "ride")]); pk.run(K, plan, assemble, views)

#!/usr/bin/env python3
"""Floor 4 of THE PIT: ON AIR. Up the transmitter tower, from a wet night roof through the clouds into the sunrise: ten rooms without ceilings.
    /home/you/ashfall/campaign/speed/pit/floors/bake.sh build_floor4.py [--plan | --fast | --only=04 | --install]
The way comes from the west along the roofs (01 to 04), flies north to the tower (05), winds round it (06 to 09) and ends on its top (10).
_air: rooms without walls, a sky for every room, checks for islands. _paint: surfaces and pictures. _sky: what lies behind the rooms.
_dress: what stands on the roofs. This file: floors, walls, ledges and marks."""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pitkit as pk  # noqa: E402
import build_floor4_air as air  # noqa: E402
from pitkit import frame, mf, ngon, octa, rect, rgb, rod, unit  # noqa: E402,F401
import build_floor4_paint as paint  # noqa: E402
import build_floor4_sky as heaven  # noqa: E402
import build_floor4_dress as dress  # noqa: E402

GRAB, WEAK, RUST, NAVY, STEEL, SODIUM, ICE, PAPER = "#ffd21e", "#ff3a2a", "#b5532a", "#2a2f58", "#8e9ab8", "#ffa94a", "#9fc4ff", "#f4ead8"
K = air.Air("on-air", "ON AIR", __file__); K.cover = "01-p"; K.tri_budget = 500000; K.room_tris = 16500

Y = {"01": 0.0, "02": 7.5, "03": 9.0, "04": 13.0, "05": 15.4, "06": 20.4, "07": 23.4, "08": 68.4, "09": 69.9, "10": 95.9}      # where you come in
BOX = {"01": (-96, -185, -83, -150), "02": (-82.5, -166, -38.5, -152), "03": (-38, -172, -14, -148), "04": (-13.5, -172, 12.5, -142), "05": (-52, -141.5, 20, -31.5),
       "06": (20.5, -57, 42.5, -33), "07": (43, -55.5, 67, -31.5), "08": (30.5, -31, 64.5, 3), "09": (30.5, 3.5, 38.5, 23.5), "10": (-30, -30, 30, 30)}


def plan(k):
    A = k.air; night, cloud, dawn = ("#4a5cb0", 0.26), ("#8a78c0", 0.30), ("#c08ab0", 0.26)
    A("01", "COAT CHECK", BOX["01"], Y["01"], -0.4, 16, "#ffb45a", night, "three fat pipes across the way, and a hut that lost its lid")
    A("02", "BILLBOARD ALLEY", BOX["02"], Y["02"], -3.4, 14, "#ffb45a", night, "a street of pictures, and the street is missing in three places")
    A("03", "WATER TOWERS", BOX["03"], Y["03"], -0.4, 22, "#9fc4ff", night, "four old tanks with hats")
    A("04", "DISH FARM", BOX["04"], Y["04"], -0.4, 17, "#a8ffe0", night, "a field where the ears of the city grow")
    A("05", "THE LONG WAY", BOX["05"], Y["05"], -20, 22, "#ffa94a", night, "a hundred meters of nothing, and wings")
    A("06", "HAIL ROOM", BOX["06"], Y["06"], -0.4, 13, "#cfe6ff", cloud, "winter lives on this deck")
    A("07", "THE CHASE", BOX["07"], Y["07"], -8.0, 53, "#d8b8ff", cloud, "a stair round a mast, and quiet comes up from below")
    A("08", "CLOUD NINE", BOX["08"], Y["08"], -1.0, 25, "#ffc08a", dawn, "a dance floor on the clouds")
    A("09", "THE PLUG", BOX["09"], Y["09"], -0.6, 33, "#ffc08a", dawn, "the last mast")
    A("10", "THE HEADLINER", BOX["10"], Y["10"], -7.0, 38, "#ff9ad0", dawn, "the biggest stage of the world stands on a needle")
    k.skies()
    D = lambda a, b, x, z, yaw, up, kind, w=2.4, h=2.6: k.door(a, b, x, z, yaw, w, h, kind, y=Y[b])                                                       # noqa: E731,ARG005
    D("01", "02", -82.75, -154.5, 90, 0, "door_tin"); D("02", "03", -38.25, -159.0, 90, 0, "door_steel"); D("03", "04", -13.75, -167.5, 90, 0, "door_steel"); D("04", "05", 0.0, -141.75, 0, 0, "door_steel")
    D("05", "06", 20.25, -38.0, 90, 0, "door_steel"); D("06", "07", 42.75, -38.0, 90, 0, "door_steel"); D("07", "08", 55.0, -31.25, 0, 0, "door_chrome"); D("08", "09", 34.5, 3.25, 0, 0, "door_chrome"); D("09", "10", 30.25, 13.0, 270, 0, "door_chrome")


# =============================================================================================== pieces
def slab(k, x0, z0, x1, z1, y, t=0.35, top=("tar", "#7a80c0"), side=("tin", "#4a5088"), step=2.0, name="stone deck"):
    """A floor in the air: walk on it, see it from below."""
    k.mass(x0, y - t, z0, x1, y, z1, side, top, side, True, name, step, under=True)


def gates(k, key, tint="#5a6290"):
    """This room's half of its doors: a frame, a threshold, a piece of lattice fence on both sides so that everybody sees where the room ends."""
    r = k.rooms[key]
    for d in k.doors:
        if key not in (d["a"], d["b"]):
            continue
        yaw = d["yaw"] + (180 if key == d["a"] else 0); w, h = d["w"], d["h"]
        with k.here(d["at"][0], d["at"][2], yaw, d["at"][1] - r.y):
            k.mass(-w / 2 - 0.5, -0.35, 0.0, w / 2 + 0.5, 0, 0.45, ("tin", "#4a5078"), ("checker", "#a8a0e0"), ("tin", "#4a5088"), True, "metal threshold", 2.0, under=True)
            for s in (-1, 1):
                k.T("steel", mf.box(0.24, h + 0.3, 0.22).move(s * (w / 2 + 0.12), 0, 0.12), "#7a6ae0"); k.glow(mf.box(0.05, h, 0.02).move(s * (w / 2 + 0.12), 0, 0.24), "#7fe8f0", 1.2); k.block((s * (w / 2 + 0.14), h / 2, 0.12), (0.26, h, 0.24), "metal frame")
            k.T("steel", mf.box(w + 0.7, 0.30, 0.26).move(0, h, 0.12), "#7a6ae0"); k.glow(mf.box(w + 0.3, 0.05, 0.02).move(0, h + 0.12, 0.26), "#7fe8f0", 1.2); k.lamp((0, h - 0.3, 0.9), "#7fe8f0", 6.0, 6.0); k.block((0, h + 0.15, 0.12), (w + 0.7, 0.3, 0.26), "metal frame")


def hold(k, w, h, M, tint=GRAB):
    """A yellow hold: it shines a little, so that everybody finds it in the dark."""
    c = rgb(tint)
    for n, q in (((0, 0, 1), 1.0), ((0, 1, 0), 1.12), ((1, 0, 0), 0.74), ((-1, 0, 0), 0.74), ((0, -1, 0), 0.50)):
        n = np.array(n, float); k.glow(face(n, w, h, 0.15).transform(M), np.clip(c * q, 0, 1))


def face(n, w, h, d):
    """One side of a box w x h x d that stands on the origin."""
    u = np.array([1.0, 0, 0]) if abs(n[0]) < 0.5 else np.array([0, 0, 1.0]); v = np.cross(n, u); e = np.array([w / 2, h / 2, d / 2]); P = np.array([(n + a * u + b * v) * e + [0, h / 2, 0] for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]); I = np.array([[0, 1, 2], [0, 2, 3]]); I = I if np.cross(P[1] - P[0], P[2] - P[0]) @ n > 0 else I[:, ::-1]; return mf.Mesh(P, I, np.tile(n, (4, 1)), np.zeros((4, 2)))


def grips(k, a, b, y0, y1, n=(0, 0, -1), seed=0, every=0.42, tint=GRAB):
    """Yellow holds on a wall from a to b (x, z of its foot line), between two heights: something for every hand, never two in one row."""
    g = np.random.default_rng(seed); a, b, n = np.array([a[0], 0, a[1]], float), np.array([b[0], 0, b[1]], float), np.asarray(n, float); L = float(np.linalg.norm(b - a)); u = (b - a) / L; c = max(1, int(round(L / 0.62))); y = y0; row = 0
    while y < y1:
        for i in range(c):
            if (i + row) % 2 == 0 or c == 1:
                p = a + u * L * (i + 0.5 + g.uniform(-0.22, 0.22)) / c + [0, y + g.uniform(-0.07, 0.07), 0]; w, h = g.uniform(0.20, 0.30), g.uniform(0.08, 0.13)
                hold(k, w, h, frame(p + n * 0.075, n), tint); M = frame(p + n * 0.075 + [0, h / 2, 0], n); old = k.M; k.M = old @ M; k.block((0, 0, 0), (w, h, 0.16), "metal hold"); k.M = old
        y += every; row += 1


def tank(k, x, z, y, r=2.4, h=3.6, tint=(1, 1, 1), legs=0.0, name="metal tank"):
    """A water tank on legs; its lid is flat enough to stand on."""
    k.B("props", heaven.barrel(k, r, h, 18).move(x, y - h, z), tint); k.T("black", mf.disc(r, 18).flip().move(x, y - h, z)); k.T("rust", mf.cylinder(r + 0.18, 0.22, 18).move(x, y - 0.20, z), "#c08a6a")
    k.block((x, y - h / 2, z), (r * 1.72, h, r * 1.72), name); k.s.box_collider((x, k.rooms[k.cur.key].y + y - h / 2, z), (r * 1.72, h - 0.02, r * 1.72), rotation=pk.rot_y(45)[:3, :3], name=name)
    for s in (-1, 1):
        for t in (-1, 1):
            k.T("iron", mf.beam((x + s * r * 0.62, y - h, z + t * r * 0.62), (x + s * r * 0.8, legs, z + t * r * 0.8), 0.22, 0.22)); k.block((x + s * r * 0.72, (y - h + legs) / 2, z + t * r * 0.72), (0.3, y - h - legs, 0.3), "metal leg")


def lattice(k, x, z, y0, y1, w=1.6, bay=2.2, style="iron", tint=(1, 1, 1), solid=True, r=0.09, both=True):
    """A lattice mast: four legs, crosses on all sides."""
    c = [(x + a * w / 2, z + b * w / 2) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; n = max(1, int(round((y1 - y0) / bay))); h = (y1 - y0) / n
    [k.T(style, mf.beam((a, y0, b), (a, y1, b), r * 2.2, r * 2.2), tint) for a, b in c]
    for i in range(n):
        for q in range(4):
            (a, b), (e, f) = c[q], c[(q + 1) % 4]; k.T(style, rod((a, y0 + h * i, b), (e, y0 + h * (i + 1), f), r * 0.62), tint); both and k.T(style, rod((e, y0 + h * i, f), (a, y0 + h * (i + 1), b), r * 0.62), tint); k.T(style, rod((a, y0 + h * (i + 1), b), (e, y0 + h * (i + 1), f), r * 0.6), tint)
    if solid:
        k.block((x, (y0 + y1) / 2, z), (w, y1 - y0, w), "metal mast")


# =============================================================================================== the rooms
PIPES = (-179.4, -176.4, -173.4)                                            # level 0: fat steam pipes from wall to wall, .5 m high (the game's walkers climb .46): whoever wants to pass jumps
RANGE = (-161.45, (-93.75, -92.6, -91.45), 1.06)                             # three bottles on a board: z, x of each, height


def r01(k, key):
    x0, z0, x1, z1 = BOX[key]; slab(k, x0, z0, x1, -160, 0); k.mass(x0, -0.35, -160, x1, 2.5, z1, ("brick", "#b0607a"), ("tar", "#7a80c0"), solid=True, name="stone wall", step=2.0); k.mass(x0, 2.5, -156.5, x1, 7.5, z1, ("corru", "#6a6ac0"), ("tar", "#7a80c0"), solid=True, name="metal billboard", step=2.0)
    grips(k, (-90.3, -160), (-85.5, -160), 0.35, 2.45, seed=1); grips(k, (-93.0, -156.5), (-86.0, -156.5), 2.8, 7.45, seed=2)
    k.marks("start", [(-91.4, -182.2, 0), (-90.1, -182.2, 0), (-88.9, -182.2, 0), (-87.6, -182.2, 0)]); k.mark("gloves", -89.5, -163.2, 180); k.mark("climb1", -89.5, -161.0, 0); k.spot("top1", -89.5, -158.6, 0, 2.5); k.spot("climb2", -89.5, -157.5, 0, 2.5); k.spot("top2", -89.5, -155.2, 0, 7.5); k.spot("exit", -84.2, -154.5, 90, 7.5)
    for i, z in enumerate(PIPES):
        k.block((-89.5, 0.25, z), (12.5, 0.50, 0.46), "metal pipe"); k.spot("jump%d" % (i + 1), -89.5, z + 1.2, 0); k.mark("pipe%d" % (i + 1), -89.5, z, 0, y=0.5)
    k.spot("gun1", -91.6, -169.3, 0); [k.mark("bottle%d" % (i + 1), x, RANGE[0], 180, y=RANGE[2]) for i, x in enumerate(RANGE[1])]; k.spot("range1", -91.9, -170.4, 0); k.spot("axe1", -87.2, -166.0, 0); k.spot("crate1", -85.2, -164.0, 235)
    k.spots("item", [(-91.6, 0, -162.8, 120), (-86.6, 0, -162.0, 240), (-94, 2.5, -158.5, 90), (-94.6, 7.5, -151.5, 90)]); k.spots("foe", [(-92, 7.5, -152, 180), (-87, 7.5, -152, 180), (-94, 7.5, -154.5, 120), (-85.5, 7.5, -152, 220), (-93, 2.5, -159, 180), (-86, 2.5, -159, 180), (-92.6, 0, -165.4, 140), (-85, 0, -161.6, 220)])
    k.airs("high", [(-93, 13, -153, 180), (-89.5, 14, -152, 180), (-86, 13, -153, 180), (-93, 10, -162, 0), (-86, 10, -162, 0), (-89.5, 12, -165, 0)]); k.spots("perch", [(-94, 2.5, -158.5, 90), (-85, 2.5, -158.5, 270), (-95, 7.5, -155.5, 120), (-84.5, 7.5, -151.2, 220), (-90, 7.5, -151, 180), (-87, 7.5, -155.5, 0)])


PLAT = ((-82.5, -75.5, 0.0), (-72.5, -65.5, 0.4), (-61.5, -54.5, 0.8), (-49.5, -38.5, 1.5))


BACKS = (-162.4, -155.6)                                                     # where one throws oneself back: beside the lane in which the others arrive


def throw(k, x, z, y, h=2.4):
    """Two yellow posts an arm's length apart: take hold of both, pull, let go."""
    for s in (-1, 1):
        [k.glow(face(np.array(n, float), 0.16, h, 0.16).move(x, y, z + s * 0.62), np.clip(rgb(GRAB) * q, 0, 1)) for n, q in (((-1, 0, 0), 1.0), ((1, 0, 0), 1.0), ((0, 0, 1), 0.78), ((0, 0, -1), 0.78), ((0, 1, 0), 1.1))]; k.block((x, y + h / 2, z + s * 0.62), (0.16, h, 0.16), "metal grip")


def r02(k, key):
    for i, (a, b, y) in enumerate(PLAT):
        slab(k, a, -165, b, -153, y, 0.6, ("tar", ("#7a80c0", "#8a78b8", "#7a80c0", "#8478bc")[i]), ("brick", "#a0587a")); [k.T("iron", mf.beam((x, y - 0.6, z), (x, -9, z), 0.4, 0.4)) for x in (a + 0.8, b - 0.8) for z in (-164, -154)]
        if i < 3:
            c, _, y2 = PLAT[i + 1]; throw(k, b - 0.25, -159.0, y); [throw(k, c + 0.25, z, y2) for z in BACKS]; [k.spot("back%d" % (2 * i + j + 1), c + 1.2, z, 270, y2) for j, z in enumerate(BACKS)]; [(grips(k, (b, z - 1.0), (b, z + 1.0), y - 2.05, y - 0.12, (1, 0, 0), seed=40 + i), grips(k, (c, z - 1.0), (c, z + 1.0), y - 2.05, y2 - 0.12, (-1, 0, 0), seed=50 + i)) for z in BACKS]; slab(k, b - 0.1, -165, c + 0.1, -153, y - 2.4, 0.12, ("planks", "#e8584a"), ("tin", "#8a2a3a"), name="cloth awning"); k.spot("gap%d" % (i + 1), b - 1.2, -159, 90, y); k.spot("land%d" % (i + 1), c + 1.6, -159, 90, y2); k.spot("awning%d" % (i + 1), (b + c) / 2, -159, 90, y - 2.4)
    for z, xs in ((-165.6, (-76, -62, -48)), (-152.4, (-69, -55, -42))):
        [k.block((x, 5.0, z), (9.6, 5.1, 0.3), "metal billboard") for x in xs]
    k.marks("start", [(-81.3, -156.4, 90), (-81.3, -155.0, 90), (-81.3, -153.9, 90), (-80.0, -155.0, 90)]); k.spot("exit", -39.9, -159, 90, 1.5); k.spot("gate1", -40.2, -154.4, 240, 1.5); k.spot("gun1", -40.4, -161.3, 285, 1.5); k.spots("item", [(-79.5, 0, -163.4, 0), (-69, 0.4, -163.4, 0), (-58, 0.8, -154.4, 180), (-47.5, 1.5, -163.6, 0)])
    k.spots("foe", [(-41, 1.5, -156, 270), (-41.8, 1.5, -162.6, 270), (-44, 1.5, -154.5, 270), (-44, 1.5, -163.5, 270), (-46, 1.5, -157.5, 270), (-46, 1.5, -161, 270), (-57, 0.8, -163, 270), (-68, 0.4, -155, 270)]); k.airs("high", [(-44, 9, -159, 270), (-52, 10, -162, 270), (-52, 10, -156, 270), (-60, 11, -159, 270), (-68, 10, -156, 270), (-42, 11, -155, 270)])
    k.spots("perch", [(-76.4, 0, -164.2, 90), (-71.6, 0.4, -154, 90), (-66.4, 0.4, -164.2, 90), (-60.6, 0.8, -154, 90), (-55.4, 0.8, -164.2, 90), (-48.6, 1.5, -154, 90)])


TANKS = ((-32.5, -167.0, 6.0), (-20.0, -153.5, 8.5), (-32.0, -152.8, 11.5), (-24.5, -165.8, 14.5))


def r03(k, key):
    slab(k, *BOX[key][:2], *BOX[key][2:], 0.0, 0.5); [tank(k, x, z, y, tint=((1.0, 0.95, 0.95), (0.80, 0.95, 1.15), (1.1, 1.0, 0.75), (1.0, 0.85, 1.05))[i]) for i, (x, z, y) in enumerate(TANKS)]
    slab(k, -18.5, -172, -14, -164.0, 4.0); k.steps((-16.2, 0, -155.0), (-16.2, 4.0, -164.0), 2.2, ("checker", "#a8a8f0")); [k.T("iron", mf.beam((x, 0, z), (x, 3.65, z), 0.3, 0.3)) for x in (-18.2, -14.3) for z in (-171.7, -164.3)]
    k.marks("start", [(-36.6, -160.6, 90), (-36.6, -159.2, 90), (-36.6, -157.8, 90), (-35.4, -159.2, 90)]); k.spot("pack", -32.0, -159.4, 270); k.spot("tank", -32.5, -167.0, 0, 6.0); k.spot("exit", -15.2, -167.5, 90, 4.0); k.airs("ring", [(-28.2, 3.5, -159.4, 90)]); k.airs("balloon", [(-29, 3, -156.5, 200), (-22.4, 3, -161, 270), (-26.0, 6, -155, 200), (-20.5, 6, -162.5, 290), (-29.5, 10, -160.5, 90), (-22.5, 10, -158, 270)])
    k.spots("item", [(-36.8, 0, -170.5, 45), (-19, 0, -149.4, 200), (-26, 0, -149.4, 180), (-27.6, 0, -170.6, 0)]); k.spots("foe", [(-18.5, 0, -158, 270), (-20.5, 0, -160.5, 270), (-28, 0, -163, 270), (-26.5, 0, -152, 230), (-30, 0, -170.8, 0), (-22, 0, -170.8, 320), (-35.8, 0, -149.6, 140), (-15.4, 4, -170.4, 300)])
    k.airs("high", [(-26, 10, -159, 270), (-18, 12, -156, 270), (-30, 13, -168, 0), (-20, 16, -168, 300), (-34, 16, -152, 140), (-24, 18, -159, 270)]); k.spots("perch", [(x, y, z, 180) for x, z, y in TANKS] + [(-17.6, 4, -171, 300), (-15, 4, -165, 270)])


EARS = ((-11.6, -153.2, 5.0), (11.0, -157.0, 6.5), (0.0, -159.0, 7.5), (-4.6, -144.6, 7.0), (6.0, -144.6, 8.5), (-9.0, -170.0, 4.6))


def r04(k, key):
    slab(k, -13.5, -172, 12.5, -160, 0.0, 0.5, ("tar", "#7090b8")); k.mass(-13.5, -0.5, -160, 12.5, 1.2, -150, ("corru", "#4a88a0"), ("tar", "#78a0b8"), name="stone terrace", step=2.0, under=True); k.mass(-13.5, -0.5, -150, 12.5, 2.4, -142, ("corru", "#4a88a0"), ("tar", "#88b0c8"), name="stone terrace", step=2.0, under=True)
    for x in (-8.0, 7.0):
        k.steps((x, 0, -162.6), (x, 1.2, -160), 3.0, ("checker", "#a0b8f0"), rails=False); k.steps((x, 1.2, -152.6), (x, 2.4, -150), 3.0, ("checker", "#a0b8f0"), rails=False)
    k.marks("start", [(-12.0, -169.0, 60), (-12.0, -167.5, 60), (-12.0, -166.1, 60), (-10.7, -167.5, 60)]); k.spot("exit", 0, -143.4, 0, 2.4); k.spots("dish", [(-6, 1.2, -156, 200), (5, 1.2, -156, 180), (0, 1.2, -154.5, 180), (-9.5, 2.4, -146.4, 160), (9.5, 2.4, -146.4, 200), (0, 2.4, -147, 180), (8.5, 0, -165, 270), (2.0, 0, -163, 230)])
    k.spots("cover", [(-6.5, 0, -169.6, 30), (4.5, 0, -169.6, 0), (-11.0, 1.2, -157.4, 60), (10.8, 1.2, -153.6, 250)]); [dress.ac(k, x, z, y, a, 1.6, 1.15, 0.8) for x, y, z, a in ((-6.0, 0, -168.4, 20), (4.4, 0, -168.4, 0), (-10.0, 1.2, -156.6, 60), (9.6, 1.2, -154.0, 70))]
    k.spots("item", [(-4, 0, -171, 0), (11, 0, -171, 320), (-12.4, 1.2, -158.6, 90), (11.4, 2.4, -143.2, 220)]); k.spots("foe", [(-3, 1.2, -158, 180), (3, 1.2, -158, 180), (-8, 2.4, -148, 180), (8, 2.4, -148, 180), (0, 0, -163, 230), (11, 1.2, -153, 240), (-11.5, 2.4, -143.5, 160), (4, 2.4, -143.5, 180)])
    k.airs("high", [(0, 9, -155, 180), (-8, 10, -150, 160), (8, 10, -150, 200), (0, 12, -146, 180), (-10, 12, -158, 140), (10, 12, -160, 230)])
    for x, z, y in EARS:
        slab(k, x - 1.3, z - 1.3, x + 1.3, z + 1.3, y, 0.25, ("checker", "#c8c0a0")); f = 0 if z < -160 else 1.2 if z < -150 else 2.4; dress.bands(k, x, z, f, y - 0.25, 1.0, 1.6, 0.05, True)
    k.spots("perch", [(x, y, z, 180) for x, z, y in EARS])


ISLES = ((9.5, -101.0, -8.0, 8.0), (-13.0, -70.0, -3.0, 8.0))
RINGS = ((0, -1.5, -120.0, 0), (-2.5, -5.5, -107.7, 348), (-5, -1.0, -95.4, 352), (-4, -5.0, -83.1, 8), (0, 2.0, -70.8, 18), (4, -2.0, -58.5, 17), (7, 7.5, -46.2, 14))
RACE = ((12, 7.0, -58.0, 180), (12, 1.0, -84.0, 180), (3.8, -0.5, -123.8, 225), (-16, 4.0, -132.0, 270), (-44, 8.0, -104.0, 0), (-44, 2.0, -80.0, 0), (-35.8, 5.0, -46.2, 45), (-16, 9.0, -38.0, 90))      # one lap: two half circles of 28 m, 38 m of straight between them
LIFTS = ((12, -9.0, -71.0, 180), (-6, -10.0, -128.6, 250), (-44, -7.0, -92.0, 0), (-41.2, -7.0, -53.0, 20))                                                    # warm air under it
PYLONS = ((-16, -104.0), (-16, -66.0))                                       # the middles of the two bends
DRAFTS = ((-2.5, -12.0, -107.7, 0), (-4, -9.0, -83.1, 0), (4, -5.5, -58.5, 0), (6.4, -3.5, -50.4, 0))


def r05(k, key):
    slab(k, -4, -141.5, 4, -131, 0.0, 0.5, ("checker", "#e8b84a"), ("tin", "#e0a02a")); slab(k, 1, -43.5, 20, -31.5, 5.0, 0.5, ("tar", "#8a80c8")); k.rail((-3.95, 0, -141), (-3.95, 0, -134.5)); k.rail((3.95, 0, -141), (3.95, 0, -134.5))
    for x, z, y, w in ISLES:
        k.mass(x - w / 2, y - 7, z - w / 2, x + w / 2, y, z + w / 2, ("brick", "#d888a8"), ("tar", "#7a80c0"), name="stone roof", step=2.0, under=True)
    k.marks("start", [(-1.6, -139.8, 0), (0, -139.8, 0), (1.6, -139.8, 0), (0, -138.5, 0)]); k.mark("wings", 0, -135.6, 180); k.spot("edge", 0, -132.0, 0); k.spot("exit", 18.6, -38, 90, 5.0); k.spot("deck", 10.5, -38, 90, 5.0); k.spots("isle", [(x, y, z, 0) for x, z, y, w in ISLES]); k.airs("ring", RINGS); k.airs("updraft", DRAFTS)
    k.airs("race", RACE); k.airs("racelift", LIFTS); k.spots("grid", [(10.5, 5, -42.2, 180), (8.3, 5, -42.2, 180), (12.7, 5, -42.2, 180), (14.9, 5, -42.2, 180)]); k.airs("rival", [(12, 7.2, -48.0, 180)])
    k.spots("item", [(-2.6, 0, -137, 90), (2.6, 0, -137, 270), (3.0, 5, -33.2, 120), (18.6, 5, -42.4, 300)]); k.spots("foe", [(14, 5, -34, 210), (14, 5, -41, 300), (6, 5, -34, 160), (17, 5, -34, 230), (4, 5, -41, 60), (17, 5, -41, 300), (9.5, -8, -99, 270), (-13, -3, -68, 120)])
    k.airs("high", [(-12, 3, -80, 120), (12, 5, -76, 240), (-9, 8, -66, 130), (14, 7, -62, 250), (-6, 11, -52, 140), (15, 13, -52, 240)]); k.spots("perch", [(6.6, -8, -103.6, 0), (12.2, -8, -98.4, 0), (-15.6, -3, -72.6, 0), (-10.4, -3, -67.4, 0), (2, 5, -42.4, 45), (19, 5, -32.6, 220)])


def r06(k, key):
    x0, z0, x1, z1 = BOX[key]; slab(k, x0, z0, 36.0, z1, 0.0, 0.5, ("snow", "#e4ecff")); k.mass(36.0, -0.5, z0, x1, 3.0, z1, ("corru", "#6a88e0"), ("snow", "#e4ecff"), name="metal step", step=2.0, under=True); [k.mass(24.4, y0, a, 24.9, y1, b, ("brick", "#8a98e0"), ("snow", "#f4faff"), name="stone screen", step=2.0, under=y0 > 0) for a, b, y0, y1 in ((-46.0, -43.2, 0, 2.2), (-38.2, -35.6, 0, 2.2), (-43.2, -38.2, 0, 0.75), (-43.2, -38.2, 2.02, 2.2))]; k.block((24.65, 1.4, -40.7), (0.16, 1.3, 5.0), "glass window")
    k.marks("start", [(22.0, -39.4, 180), (22.0, -38.0, 180), (22.0, -36.7, 180), (22.9, -40.6, 180)]); k.mark("builder", 22.6, -44.0, 0); k.mark("hail", 34.6, -48.5, 270); k.mark("wall1", 26.6, -48.5, 90); k.spot("step", 37.6, -44.0, 90, 3.0); k.mark("ramp1", 33.0, -42.0, 90); k.mass(27.9, 0, -46.9, 32.1, 0.24, -43.1, ("tin", "#5a44a0"), ("checker", "#ff9ad0"), name="wood stage", step=1.5); k.mark("speaker", 30.0, -45.0, 270); k.spot("exit", 41.2, -38.0, 90, 3.0); k.spots("gate", [(30.0, 0, -55.8, 0), (21.8, 0, -51.0, 60), (30.0, 0, -34.3, 180), (38.4, 3, -50.0, 300)])
    k.spots("item", [(21.8, 0, -47.6, 45), (27.0, 0, -36.2, 160), (34.6, 0, -35.0, 220), (41.4, 3, -55.8, 300)]); k.spots("foe", [(34.4, 0, -53, 310), (34.4, 0, -38, 230), (32, 0, -35, 200), (32, 0, -55.4, 350), (24, 0, -55, 30), (38, 3, -53, 300), (38, 3, -41, 260), (40.6, 3, -47, 270)]); k.airs("high", [(38, 8, -51, 290), (38, 8, -39, 250), (30, 9, -36, 180), (30, 9, -55, 0), (24, 8, -54, 45), (34, 10, -45, 270)]); k.spots("perch", [(36.8, 3, -55.8, 300), (36.8, 3, -52.5, 290), (36.8, 3, -41.5, 260), (36.8, 3, -34.2, 230), (41.4, 3, -51, 280), (41.4, 3, -43, 270)])


UPS = [(55 + 10.2 * math.sin(math.radians(-55 - 55.42 * i)), -43.5 + 10.2 * math.cos(math.radians(-55 - 55.42 * i)), 3.75 * i, -55 - 55.42 * i) for i in range(13)]


NOOKS = ((55, -41.2, 7.0), (57.3, -43.5, 14.5), (55, -45.8, 22.0), (52.7, -43.5, 29.5), (55, -41.2, 37.0))


def r07(k, key):
    # platforms 0 (where you come in) to 12 (the way out), each 3.75 m above the last one, a flight between them
    for i, (x, z, y, a) in enumerate(UPS):
        w = 1.65
        if i == 0:
            slab(k, 43, -41.5, 50.4, -34.5, 0.0, 0.4, ("checker", "#c0a8f0")); continue
        slab(k, max(43.0, x - w), max(-55.5, z - w), min(67.0, x + w), min(-31.5, z + w), y, 0.4, ("checker", "#c0a8f0"), ("tin", "#8a70d0"))
    for (x0, z0, y0, a0), (x1, z1, y1, a1) in zip(UPS[:-1], UPS[1:]):
        p, q = np.array([x0, z0]), np.array([x1, z1]); d = (q - p) / np.linalg.norm(q - p); e = lambda c: 1.65 / max(abs(d))                        # noqa: E731
        s, t = p + d * (e(p) - 0.05), q - d * (e(q) - 0.05); k.steps((s[0], y0, s[1]), (t[0], y1, t[1]), 1.5, ("checker", "#c8b0f8"), rails=False)
    dress.bands(k, 55, -43.5, -8, 48, 2.0, 2.4, 0.09, True)
    for x, z, y in NOOKS:
        slab(k, x - 1.3, z - 1.3, x + 1.3, z + 1.3, y, 0.25, ("planks", "#e8b080"), ("tin", "#9a80d8"))
    k.marks("start", [(44.6, -39.4, 90), (44.6, -38.0, 90), (44.6, -36.7, 90), (45.9, -38.0, 90)]); k.spots("up", [(x, y, z, (a + 270) % 360) for x, z, y, a in UPS[1:]]); k.spot("goal", UPS[12][0], UPS[12][1] - 0.4, 0, 45.0); k.spot("exit", UPS[12][0], UPS[12][1] + 0.6, 0, 45.0)
    k.spots("item", [(48.6, 0, -35.4, 180), (UPS[4][0], UPS[4][2], UPS[4][1], 0), (UPS[7][0], UPS[7][2], UPS[7][1], 0), (55, 22.0, -45.9, 180)]); k.spots("foe", [(x, y, z, 0) for x, z, y, a in (UPS[2], UPS[4], UPS[6], UPS[8], UPS[9], UPS[10], UPS[11], UPS[3])]); k.airs("high", [(55, 12, -50, 0), (62, 20, -43, 270), (55, 26, -36, 180), (48, 33, -43, 90), (55, 40, -50, 0), (62, 47, -43, 270)]); k.spots("perch", [(x, y, z, 0) for x, z, y in NOOKS] + [(UPS[12][0] + 0.8, 45.0, UPS[12][1], 180)])


def disc(k, x, z, y, r, t, top, side, n=24, name="stone deck"):
    """A round floor: boxes to stand on, a smooth plate to look at."""
    p = [(x + r * math.sin(2 * math.pi * i / n), z + r * math.cos(2 * math.pi * i / n)) for i in range(n)]; u, I = pk.tessellate(p, (), [(1.0, 0.0, v) for v in np.arange(math.ceil((x - r) / 2) * 2, x + r, 2.0)] + [(0.0, 1.0, v) for v in np.arange(math.ceil((z - r) / 2) * 2, z + r, 2.0)]); b = k.cur.y; m = mf.Mesh(np.stack([u[:, 0], np.full(len(u), b + y), u[:, 1]], 1), I, np.tile([0, 1.0, 0], (len(u), 1)), u)
    T = m.P[m.I]; m.I = m.I if np.cross(T[0, 1] - T[0, 0], T[0, 2] - T[0, 0])[1] > 0 else m.I[:, ::-1]; k._skin(m, top, k.cur, collide=None); low = m.copy(); low.P = low.P - np.float32([0, t, 0]); low.N = -low.N; low.I = low.I[:, ::-1]; k._skin(low, side, k.cur); c = np.array([x, b + y, z]); ring = [np.array([a, b + y, c_]) for a, c_ in p]
    m = k._strip(ring, np.array([0, -1.0, 0]), t, True, c); T = m.P[m.I]; q = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); out = ((T.mean(1) - c) * q)[:, [0, 2]].sum(1) > 0; m.I = np.where(out[:, None], m.I, m.I[:, ::-1]); m.N = -m.N if (m.N[0] @ (m.P[0] - c)) < 0 else m.N; k._skin(m, side, k.cur, collide=None)
    s = 0.78                                                                 # strips of boxes fill the round
    for v in np.arange(-r + s / 2, r, s):
        h = math.sqrt(max(0.0, r * r - (abs(v) + s / 2) ** 2)) if abs(v) + s / 2 < r else 0
        if h > 0.4:
            k.block((x, y - t / 2, z + v), (2 * h, t, s + 0.004), name)


PILLOWS = ((35.0, -26.5, 3.5), (61.5, -25.0, 5.0), (61.8, -1.5, 6.5), (47.5, 1.0, 4.0), (33.0, -14, 7.0), (62.5, -14, 8.5))


def r08(k, key):
    disc(k, 47.5, -14, 0.0, 14.5, 0.8, ("deck", "#f0b8d0"), ("tin", "#a060b0")); slab(k, 53.0, -31, 57.0, -24.5, -0.02, 0.4, ("planks", "#f0b888"), ("tin", "#c080c8")); slab(k, 32.5, -8.0, 37.5, 3, -0.02, 0.4, ("planks", "#f0b888"), ("tin", "#c080c8")); k.steps((34.5, 0, -5.0), (34.5, 1.5, -1.6), 2.6, ("planks", "#f0b888")); slab(k, 32.0, -1.6, 37.0, 3, 1.5, 0.3, ("planks", "#f0b888"), ("tin", "#c080c8"))
    k.marks("start", [(53.8, -29.6, 345), (55.0, -29.6, 345), (56.2, -29.6, 345), (55.0, -28.3, 345)]); k.spot("exit", 34.5, 1.6, 0, 1.5); k.airs("boss", [(47.5, 6.0, -14, 160)]); k.marks("patch", [(43, -9, 0), (52, -9, 0), (52, -19, 0), (43, -19, 0)]); k.cur.marks["boss"] = k.cur.marks.pop("boss1"); k.airs("orbit", [(47.5 + 8 * math.sin(math.pi / 4 * i), 5.0 + 2.0 * (i % 2), -14 + 8 * math.cos(math.pi / 4 * i), (45 * i + 180) % 360) for i in range(8)])
    k.spots("item", [(58.5, 0, -18, 270), (38.0, 0, -20, 60), (57.0, 0, -6, 220), (40.5, 0, -4.4, 150)]); k.spots("foe", [(47.5, 0, -4, 180), (40, 0, -10, 120), (56, 0, -10, 240), (47.5, 0, -24, 0), (42, 0, -20, 60), (54, 0, -20, 300), (36, 0, -14, 90), (59.5, 0, -14, 270)])
    k.airs("high", [(38, 10, -5, 140), (57, 10, -5, 220), (38, 12, -24, 40), (57, 12, -24, 320), (47.5, 15, -2, 180), (47.5, 15, -27, 0)])
    for x, z, y in PILLOWS:
        slab(k, x - 1.8, z - 1.8, x + 1.8, z + 1.8, y, 0.3, ("snow", "#fff0ea"), ("tin", "#f0b0d0"))
    k.spots("perch", [(x, y, z, 0) for x, z, y in PILLOWS])


MAST9 = (34.5, 13.5)
LEDGES = ((2.05, 0.0), (0.0, 2.05), (-2.05, 0.0), (0.0, -2.05), (2.05, 0.0), (0.0, 2.05))      # east, north, west, south, east, north: a quarter turn round the mast each time; never three storeys over one spot


def r09(k, key):
    x0, z0, x1, z1 = BOX[key]; mx, mz = MAST9; h = 26.0 / 6; slab(k, x0, z0, x1, 10.4, 0.0, 0.4, ("planks", "#f0b888"), ("tin", "#c080c8")); slab(k, mx - 1.6, 10.4, mx + 1.6, mz - 0.9, 0.0, 0.4, ("planks", "#f0b888"), ("tin", "#c080c8")); k.block((mx, 15.75, mz), (1.8, 31.5, 1.8), "metal mast")
    for i, (a, b, n) in enumerate((((mx - 0.8, mz - 0.92), (mx + 0.8, mz - 0.92), (0, 0, -1)), ((mx + 0.92, mz - 0.8), (mx + 0.92, mz + 0.8), (1, 0, 0)), ((mx - 0.8, mz + 0.92), (mx + 0.8, mz + 0.92), (0, 0, 1)), ((mx - 0.92, mz - 0.8), (mx - 0.92, mz + 0.8), (-1, 0, 0)))):
        grips(k, a, b, 0.4, 25.6, n, seed=9 + i, every=0.46)
    for i, (a, b) in enumerate(LEDGES):
        if i < 5:
            slab(k, mx + a - 1.15, mz + b - 1.15, mx + a + 1.15, mz + b + 1.15, h * (i + 1), 0.25, ("planks", "#f0b888"), ("tin", "#c080c8"))
        k.spot("mast%d" % (i + 1), mx + a, mz + b + (0.4 if i == 5 else 0), (270, 180, 90, 0)[i % 4], h * (i + 1))
    slab(k, x0, mz + 0.9, x1, 21.0, 26.0, 0.3, ("planks", "#f0b888"), ("tin", "#c080c8")); slab(k, x0, 11.4, mx - 0.9, mz + 0.9, 26.0, 0.3, ("planks", "#f0b888"), ("tin", "#c080c8"))
    k.marks("start", [(32.9, 5.0, 0), (34.2, 5.0, 0), (35.4, 5.0, 0), (36.6, 5.0, 0)]); k.crate(0.9, 0.9, 0.9, 32.2, 0, 7.4, 12); k.mark("plug", 32.2, 7.4, 90, y=0.95); k.mark("socket", mx, mz + 1.05, 0, y=27.3); k.mark("sun", mx + 3.8, mz + 1.05 - 1.77, 295, y=27.3 + 0.75); k.spot("exit", 31.8, 13.0, 270, 26.0); k.spots("item", [(37.4, 0, 9.4, 200), (31.4, 0, 9.4, 160), (37.4, 26, 19.6, 230), (31.6, 26, 19.8, 150)])
    k.spots("foe", [(33, 26, 17, 180), (36, 26, 17, 180), (34.5, 26, 20, 180), (37.6, 26, 16, 270)]); k.airs("high", [(32, 8, 17, 180), (37, 12, 17, 180), (32, 16, 18, 180), (37, 20, 18, 180), (32, 30, 20, 180), (37, 30, 20, 180)]); k.spots("perch", [(mx + a * 1.15, h * (i + 1), mz + b * 1.15, 0) for i, (a, b) in enumerate(LEDGES)])


ROOFS = [(25.6 * math.sin(math.radians(a)), 25.6 * math.cos(math.radians(a)), a) for a in (0, 90, 130, 180, 226, 270, 314)]; ROOFS.pop(1)      # tops of tall houses that look out of the clouds
BOSS = (7.0, -8.0)
STACKS = ((18.2, -20, 3.5), (17.6, 85, 4.5), (17.6, 176, 5.5), (17.8, 212, 3.5), (17.6, 248, 5.0), (17.6, 294, 4.0))                                 # loudspeakers on the rim: distance, direction, height


KITYAW = 100.0                                                               # the drums look at the stage, whoever plays them sits behind and looks the same way


def KIT(p, at=(-6.0, 1.5)):
    """A place beside the drums: right of the drummer, before him."""
    a = math.radians(KITYAW); return at[0] + p[0] * math.cos(a) + p[1] * math.sin(a), at[1] - p[0] * math.sin(a) + p[1] * math.cos(a)


POSTERS = (((1.95, -2.3), -32), ((0.0, -3.0), 0), ((-1.95, -2.3), 32))       # THE PIT, THE CIRCUIT, RECORDS: a backdrop behind the drums, from left to right for whoever walks up to them


def r10(k, key):
    disc(k, 0, 0, 0.0, 20.0, 1.0, ("deck", "#c890c8"), ("tin", "#6a4aa8"), 32); slab(k, 13.0, 10.3, 30, 15.7, -0.02, 0.4, ("checker", "#d8a8c0")); k.block((0, 12, 0), (1.8, 24, 1.8), "metal mast"); P = [(r * math.sin(math.radians(a)), r * math.cos(math.radians(a)), y, a) for r, a, y in STACKS]
    for x, z, y, a in P:
        with k.here(x, z, a + 180):
            k.mass(-1.4, 0, -1.3, 1.4, y, 1.3, ("tin", "#5a44a0"), ("checker", "#e8b0d0"), name="wood speaker")
    for i, (x, z, a) in enumerate(ROOFS):
        with k.here(x, z, a + 180):                                          # local +z looks at the stage
            k.mass(-4.0, -7.4, -4.0, 4.0, -5.0, 4.0, ("brick", "#a8609a"), ("tar", "#a890d0"), name="stone roof", under=True, step=2.0); k.mass(-3.8, -5.0, -3.9, 3.8, -1.6, -1.6, ("brick", "#c070a8"), ("tar", "#a890d0"), name="stone house", step=2.0)
            k.spot("crowd%d" % (i + 1), 0, 1.4, 0, -5.0); [(k.mark("light%d" % (2 * i + j + 1), e * 1.8, -1.5, 0, y=-3.3), k.T("black", mf.box(2.0, 1.7, 0.1).move(e * 1.8, -4.15, -1.56))) for j, e in enumerate((-1, 1))]
    bx, bz = BOSS; yaw = math.degrees(math.atan2(16 - bx, 11.5 - bz)); at = lambda a, r: (bx + r * math.sin(math.radians(yaw + a)), bz + r * math.cos(math.radians(yaw + a)))                                # noqa: E731
    k.marks("start", [(17.4, 12.0, 215), (16.2, 13.2, 215), (15.0, 11.4, 215), (18.2, 13.6, 215)]); k.spot("exit", 27.0, 13.0, 90); k.spot("boss", bx, bz, yaw); k.airs("fuse", [(at(a, 6.5)[0], y, at(a, 6.5)[1], (yaw + a + 180) % 360) for a, y in ((90, 9.0), (270, 9.0), (150, 12.0), (210, 12.0))])
    k.mark("stage", *at(0, 4.0), yaw + 180, y=2.6); k.mark("fader", *at(0, 2.2), yaw, y=3.6); k.spot("kit", -6.0, 1.5, 100); k.spot("button", -6.0, 5.8, 130); k.spot("buttonstand", *KIT((1.75, -0.95)), KITYAW - 90); k.mark("buttontop", *KIT((1.75, -0.95)), KITYAW - 90, y=1.02); [k.spot("poster%d" % (i + 1), *KIT(p), KITYAW + a) for i, (p, a) in enumerate(POSTERS)]; k.spots("item", [(16.0, 0, 5.0, 250), (4.0, 0, 17.0, 190), (-13.0, 0, 9.0, 120), (-3.0, 0, -14.5, 30)])
    k.spots("foe", [(14 * math.sin(math.radians(a)), 0, 14 * math.cos(math.radians(a)), (a + 180) % 360) for a in (10, 100, 190, 230, 265, 300, 330, 350)]); k.airs("high", [(18 * math.sin(math.radians(a)), 11 + 3 * (i % 2), 18 * math.cos(math.radians(a)), (a + 180) % 360) for i, a in enumerate((0, 100, 160, 220, 270, 320))]); k.spots("perch", [(x, y, z, (a + 180) % 360) for x, z, y, a in P])


ROOMS = {"01": r01, "02": r02, "03": r03, "04": r04, "05": r05, "06": r06, "07": r07, "08": r08, "09": r09, "10": r10}
MORE = {"02": (PLAT,), "03": (TANKS,), "04": (EARS,), "05": (ISLES, DRAFTS, LIFTS, PYLONS), "07": (UPS, NOOKS), "08": (PILLOWS,), "09": (MAST9, LEDGES), "10": (STACKS, ROOFS)}


def views(k):
    V = """01-p -94.6 2.4 -180.4 -80 3.0 -160 90|01-a -89.5 1.2 -182.4 -89.3 1.6 -165 95|01-g -86 1.2 -175 -94 2.6 -160 95|03-d -35.8 1.2 -158.6 -32.5 6.2 -167 90|05-i 10.5 6.2 -36.6 9.6 6.6 -60 90|06-z 22 1.2 -39.4 30 1.5 -45 90|06-e 23.4 1.2 -48.2 30 1.7 -45 75|10-f -3.2 1.2 3.2 -8.6 0.9 1.2 90|01-d -91.7 1.2 -170.6 -91.5 1.5 -160 90|01-e -89.5 1.2 -166.4 -88 3.4 -156 95|01-f -86.4 1.2 -169.6 -92 1.2 -184 95|01-b -94.5 9.15 -151.5 -84 7.5 -157 95|01-c -84.6 1.2 -161.4 -95 1.4 -169 95|02-a -78.6 1.2 -159 -60 1.6 -159 90|02-d -70.6 1.6 -156.4 -84 1.6 -157.8 95|02-e -46.0 2.7 -157.4 -38.4 3.0 -159.8 80|02-b -47 3.15 -164 -40 4.0 -155 95|02-c -40.5 3.15 -160 -70 3 -158 90|03-a -36.5 1.65 -160 -22 7 -159 95|03-b -15.6 5.65 -170.6 -30 6 -155 95|03-c -24.5 16.1 -165 -10 14 -140 95
    04-a -12 1.65 -168 3 4.5 -152 95|04-b 0 4.05 -144.5 2 3 -165 95|04-c 11 2.85 -153 -8 5 -150 95|05-a 0 1.65 -132.5 0 6 -60 95|05-b 2.5 6.65 -42.4 0 0 -110 95|05-c -2 2 -90 6 6 -40 90|05-d 0 -3 -112 -4 -9 -88 95|05-e 10.5 6.2 -42.4 11 4 -84 95|05-f 12 2 -88 -4 0 -128 95|05-g -14 5 -131.6 -44 7 -104 95|05-h -36 6 -48 4 7 -38 95
    06-a 22 1.65 -51 38 3 -45 95|06-b 41 4.65 -55 24 1 -38 95|06-c 23 1.65 -36.5 24 3 -56 95|06-d 25.6 1.2 -47.4 31 1.2 -44.6 80|07-a 45 1.65 -38 57 9 -45 100|07-b 55 46.6 -34.5 53 32 -45 100|07-c 51 16.65 -52.5 62 22 -40 95|08-a 55 1.65 -29.5 45 4 -8 95|08-b 35 3.2 1 52 4 -20 95|08-c 40 1.65 -20 62 5 -26 95
    09-a 34.5 1.65 4.4 34.5 9 10 100|09-b 37 27.65 19.5 32 27 8 95|09-c 34.5 27.65 15.4 38.3 28.4 13.6 95|10-a 27 1.65 13 -8 7 -4 90|10-b -13 7.65 -20 5 1 5 95|10-c 0 1.65 13 12 6 -14 95|10-d -12 1.65 8 14 6 4 95|10-e -2.2 1.2 0.85 -8 1.2 1.85 95|02-x -46 3.15 -156 -30 8 -160 95|04-x 0 4.05 -146 -20 6 -160 95|05-x 14 6.65 -36 -10 0 -90 95|04-y -9.5 1.65 -166 -12.9 2.4 -171.3 70|06-y 23.6 1.65 -49 27.5 0.4 -53.5 80|08-y 46 1.65 -24 38 3 -30 80|09-y 34.5 27.65 19.6 34.5 30.6 13.5 80|08-x 47.5 1.65 -14 34 6 4 95|01-x -89.5 9.15 -152 -60 8 -158 95"""
    for q in V.replace("\n", "|").split("|"):
        n, *v = q.split(); v = list(map(float, v)); k.view(n, n[:2], v[:3], v[3:6], v[6])


def assemble(k):
    for key in k.real:
        k.into(key); ROOMS[key](k, key); k.into(key); gates(k, key); k.into(key); getattr(dress, "d" + key)(k, key, *MORE.get(key, ())); heaven.sky(k, key)


if __name__ == "__main__":
    paint.materials(K, ["brick", "tin", "checker", "planks", "tar", "corru", "snow", "deck", "city"]); air.teach(K); pk.run(K, plan, assemble, views)

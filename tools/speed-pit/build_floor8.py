#!/usr/bin/env python3
"""Floor 8 of THE PIT: HEAVY MEDIEVAL. A bridge and a castle at sunset, an elf town at night, a dwarf mine, a hall that is a record player, a wizard's tower,
a flight through canyons of organ pipes, and the mountain of the oldest dragon: eleven rooms.
    /home/you/ashfall/campaign/speed/pit/floors/bake.sh build_floor8.py [--plan | --fast | --only=04 | --install]
The way leads north (z grows). _kit: open rooms, skies, strips of the rides, checks. _paint: surfaces and pictures. _sky: what lies outside.
_art: things of the kingdom. _dress: rooms 01 to 11 with their lamps and stories. This file: the shells and the marks."""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pitkit as pk  # noqa: E402
import build_floor8_kit as real  # noqa: E402
from pitkit import flat, mf, ngon, rect, rgb, unit  # noqa: E402,F401
from build_floor8_kit import Air, curve, dunes  # noqa: E402
import build_floor8_paint as paint  # noqa: E402
import build_floor8_sky as sky  # noqa: E402
import build_floor8_dress as dress  # noqa: E402

K = real.Realm("heavy-medieval", "HEAVY MEDIEVAL", __file__); K.cover = "01-a"; K.tri_budget = 580000; K.room_tris = 13000
C4, C6, C10, C11 = (12.0, 141.154), (12.0, 242.016), (12.0, 416.872), (12.0, 500.652)
TREE, RING, WEST, EAST = (12.0, 139.5), 6.0, (-1.0, 146.0), (24.0, 148.0)      # 04: the great tree, its gallery, the two platforms
LADDERS, CATAPULTS = (70.0, 78.5, 87.0, 99.0, 107.5, 116.0), ((-10.5, 76.0), (-12.5, 94.0), (-10.0, 112.0))
S = lambda a, b, x: pk.smoothstep(a, b, np.asarray(x, float))                # noqa: E731


def polar(c, r, a):
    return c[0] + r * math.sin(math.radians(a)), c[1] + r * math.cos(math.radians(a))


def bed9(x, z):
    """09: gold in drifts on both sides, a hollow way between them that swings to and fro."""
    d = np.abs(np.asarray(x, float) - way9(z)); return 2.6 * S(2.6, 8.5, d) + dunes(0.35, 4, 9)(x, z) * S(1.8, 3.4, d)


def way9(z):
    z = np.asarray(z, float); return 12 + 3.0 * np.sin((z - 334.73) / 40 * 2 * math.pi + 3.6) + (z - 354.7) * 0.06


def bed10(x, z, c=C10, h=5.0):
    """10 and 11: a mound of gold in the middle, a flat ring to run on, drifts along the walls."""
    x, z = np.asarray(x, float), np.asarray(z, float); d = np.hypot(x - c[0], z - c[1]); south = S(7.0, 11.0, np.abs(x - c[0])) + (z > c[1]); return h * (1 - S(11, 20, d)) + 3.2 * S(35.5, 42, d) * np.clip(south, 0, 1) + dunes(0.22, 5, 10)(x, z) * S(36, 39, d) + dunes(0.35, 4, 11)(x, z) * (1 - S(15, 21, d))


def plan(k):
    k.rock = {"09": (1.5, 7, 9), "10": (3.4, 11, 10), "11": (3.4, 11, 10)}
    stone = ("ashlar", "#b8a0d8")
    k.airs_ = [Air((-95, -70, 95, 123.4), 278, 17, (1.95, 1.02, 0.56), (0.16, 0.26, 0.50), (0.82, 0.42, 0.62), (0.34, 0.18, 0.30)), Air((-60, 123.4, 125, 215), 215, 52, (0.16, 0.34, 0.52), (0.03, 0.10, 0.17), (0.06, 0.22, 0.26), (0.10, 0.22, 0.20)),
               Air((-130, 273.9, 270, 334.5), 262, 13, (1.40, 0.56, 0.80), (0.20, 0.22, 0.52), (0.72, 0.34, 0.62), (0.34, 0.20, 0.52)), Air((44, 334.6, 270, 400), 262, 13, (1.40, 0.56, 0.80), (0.20, 0.22, 0.52), (0.72, 0.34, 0.62), (0.34, 0.20, 0.52)), Air((-60, 458.7, 90, 560), 14, 25, (2.25, 1.45, 0.86), (0.52, 0.46, 0.66), (0.98, 0.62, 0.52), (0.40, 0.26, 0.40))]
    k.yard("01", "TROLL TOLL", rect(-8, 0, 16, 44), 24, low=-13.0, top=13.0, show=(2,), wall=stone, light="#ffb070", amb=("#3a5a90", 0.40), step=1.75, hero="a castle too tall for its rock, and a troll with a cash register")
    k.room("02", "CLOSED FOR REPAIRS", rect(1, 44.5, 9, 62.5), 4, wall=[(1.05, "ashlar", "#4a7ab8"), (None, "ashlar", "#58b0b8")], floor=("cobble", "#d8b0c0"), ceil=("planks", "#c87a4a"), light="#ffc070", amb=("#3a5a90", 0.50), step=1.25, hero="a gate house under dust sheets")
    k.yard("03", "STORM THE CASTLE", [(-17, 63), (3, 63), (17, 63), (17, 123), (3, 123), (-17, 123)], 26, low=-13.0, top=13.0, show=(1, 3), wall=stone, light="#ff9a60", amb=("#34508c", 0.42), step=1.75, hero="the whole siege from above")
    k.yard("04", "ELF CARE", ngon(*C4, 18, 16, 11.25), 30, y=-12.0, top=pk.along("z", [(123, 19.0), (131, 19.0), (150, 7.5), (160, 7.5)]), wall=("bark", "#8ac0b8"), light="#ffd890", amb=("#1a6a78", 0.42), step=1.75, hero="a town in the trees, by lantern light")
    k.yard("05", "MINER SCALE", rect(9, 159.3, 15, 219.3), 5, y=-12.0, light="#ff9a40", amb=("#1a5a48", 0.42), step=1.5, hero="a mine cart, and somebody behind it")
    k.room("06", "THE ROUND TABLE", ngon(*C6, 23, 12, 15), 24, y=-12.0, roof=pk.cone(*C6, 5, 24, 22, 20, 12, 15), wall=[(1.4, "ashlar", "#5a4aa8"), (None, "ashlar", "#4a68c8")], floor=("slabs", "#c04058"), ceil=("ashlar", "#3a4a9a"), light="#ffd0a0", amb=("#2a3a9a", 0.46), step=2.0, hero="a hall that is a record player")
    k.room("07", "SPELLING BEE", rect(7.5, 264.732, 16.5, 273.732), 16, y=-12.0, wall=[(4.6, "books", "#e8d0f0"), (5.0, "planks", "#9a5a3a"), (9.4, "books", "#d8b8e8"), (9.8, "planks", "#9a5a3a"), (None, "books", "#c8a0e0")], floor=("planks", "#b07850"), ceil=("planks", "#6a4a8a"), light="#d8ff90", amb=("#5a2a8a", 0.46), step=1.25, hero="a cauldron, and a shelf nobody should touch")
    k.yard("08", "DRAGON ALONG", rect(-18, 274.232, 42, 334.232), 28, y=-12.0, low=-16.0, light="#ff90c0", amb=("#2a3a8a", 0.42), step=2.5, hero="a canyon of organ pipes from the neck of a dragon")
    k.room("09", "NOT A SOUND", rect(2, 334.732, 22, 374.732), 16, y=-12.0, ground=curve(bed9), roof=curve(lambda x, z: 14.9 - 1.9 * np.clip(np.abs(np.asarray(x, float) - 12) / 10, 0, 1) ** 2 + 0.8 * dunes(1, 5, 19)(x, z)), wall=("rock", "#7a5ac8"), floor=("hoard", "#ffd060"), ceil=("rock", "#5a48b0"), light="#ffd880", amb=("#2a5a90", 0.44), step=1.6, hero="gold that rings, and somebody asleep")
    k.room("10", "HOARD ROCK", ngon(*C10, 42, 24, 7.5), 46, y=-18.0, ground=curve(bed10), roof=curve(lambda x, z: 45.0 - 17.0 * np.clip(np.hypot(np.asarray(x, float) - C10[0], np.asarray(z, float) - C10[1]) / 42, 0, 1) ** 2.4 + 1.2 * dunes(1, 9, 20)(x, z)), wall=("rock", "#c04488"), floor=("hoard", "#ffe070"), ceil=("rock", "#7a3a78"), light="#ffb860", amb=("#5a2a78", 0.46), step=3.0, hero="forty meters of dragon on a bed of amplifiers")
    k.tall["11"] = 46.0
    k.room("11", "ONE CHORD", ngon(*C11, 42, 24, 7.5), 46, y=-18.0, ground=curve(lambda x, z: bed10(x, z, C11, 1.2)), roof=curve(rim11), wall=("rock", "#c87a98"), floor=("hoard", "#ffd878"), ceil=None, light="#ffd8b0", amb=("#7a6ac0", 0.44), step=3.0, hero="the mountain opens")
    D = lambda a, b, x, z, kind, y, w=2.4, h=2.8, form="rect": k.door(a, b, x, z, 0, w, h, kind, y=y, form=form, look=("tin", "#7a6070"))                  # noqa: E731
    # openings have the measures of the props of the doors (F8, foes/CLIPS.md): oak and rune 2.6 x 3.2; the drawbridge 5 x 6, here at 0.64 of its size
    O = (2.6, 3.2); D("01", "02", 4.0, 44.25, "door_draw", -0.4, 3.2, 3.84); D("02", "03", 7.4, 62.75, "door_oak", 0.0, *O); D("03", "04", 12.0, 123.25, "door_oak", 0.0, *O); D("04", "05", 13.4, 159.055, "door_rune", -12.0, *O); D("05", "06", 13.4, 219.55, "door_rune", -12.0, *O); D("06", "07", 9.4, 264.482, "door_oak", -12.0, *O); D("07", "08", 14.6, 273.982, "door_oak", -12.0, *O); D("08", "09", 9.0, 334.482, "door_rune", -12.0, *O); D("09", "10", 15.0, 374.982, "door_rune", -12.0, *O)
    for z in (48.4, 53.4, 58.4):                                             # 02: arrow windows over the siege
        k.pane("02", None, 0.45, z, 270, 1.5, 1.7, 0.95, form="hex", look=("ashlar", "#f0b0c8"), block=True)
    k.pane("06", None, C6[0], 264.732, 0, 10.4, 10.4, 8.4, form="round", look=("ashlar", "#8a7ad8"), block=True)
    k.pane("09", None, 22.5, 351.0, 90, 8.0, 6.0, 5.2, form="ragged", look=("rock", "#6a58b8"), block=True)
    for q in range(2):                                                       # 02: murder holes: grates in the floor, a fire below
        k.pit("02", ngon((3.0, 5.6)[q], (50.6, 56.6)[q], 0.62, 10), 1.4, ("ashlar", "#5a3048"), ("cobble", "#ff8a4a"))
    for r in k.rooms.values():
        if not hasattr(r, "low"):
            X, Z = np.meshgrid(np.linspace(r.lo[0], r.hi[0], 25), np.linspace(r.lo[1], r.hi[1], 25)); r.low = round(float(min(r.ground(X, Z).min(), 0.0)), 2)
    k.sky_room("sA", ("01", "02", "03")); k.sky_room("sB", ("04",)); k.sky_room("sC", ("06",)); k.sky_room("sD", ("08", "07")); k.sky_room("sE", ("09",)); k.sky_room("sF", ("11",))
    for i in range(3):
        k.strip_room("t05%s" % "abc"[i], "05", 125.0 + 36 * i)
    for i in range(3):
        k.strip_room("t08%s" % "abc"[i], "08", (110.0, 190.0, -100.0)[i])


def rim11(x, z):
    """The torn edge of the mountain: high in the south and east, open to the north where the sun comes up."""
    x, z = np.asarray(x, float), np.asarray(z, float); a = np.degrees(np.arctan2(x - C11[0], z - C11[1])); return 17.0 + 7.0 * np.cos(np.radians(a - 190)) + 3.4 * np.sin(np.radians(a * 5 + 40)) + 2.2 * np.sin(np.radians(a * 11))


# =============================================================================================== the rooms: what one stands on, and the marks
ROCK, COB, STONE, SLAB, WOOD = ("rock", "#8a78b8"), ("cobble", "#f4bca8"), ("ashlar", "#b8a0d8"), ("slabs", "#d8b0b8"), ("planks", "#b87a4a")


def parapet(k, x0, z0, x1, z1, y=0.0, h=1.0, t=0.5, look=STONE, top=("slabs", "#e0c8d8"), fence=True, name="stone parapet"):
    """A chest-high wall along a line that runs north or east; players cannot get over it."""
    a, b = (min(x0, x1) - (t / 2 if x0 == x1 else 0), max(x0, x1) + (t / 2 if x0 == x1 else 0)), (min(z0, z1) - (t / 2 if z0 == z1 else 0), max(z0, z1) + (t / 2 if z0 == z1 else 0)); k.mass(a[0], y, b[0], a[1], y + h, b[1], look, top, solid=True, name=name, step=1.5); fence and k.fence(x0, z0, x1, z1, y, 14.0)


def circle(k, name, n, c, r, y, turn=0.0, rz=None, alt=0.0, out=False):
    k.ring(name, n, c, r, y, turn, rz, alt, out)


def r01(k):
    k.mass(-8, -13, 0, 16, 0, 12.5, ROCK, COB, name="stone road", step=1.75); k.mass(0, -1.1, 12.5, 8, 0, 33, STONE, COB, STONE, True, "stone bridge", 1.75, under=True); k.mass(-8, -13, 33, 16, 0, 40.4, ROCK, COB, name="stone court", step=1.75); k.mass(-8, -13, 40.4, 16, -0.4, 44, ROCK, ("slabs", "#4a90a8"), name="water moat", step=1.75, skip=("-z",))
    k.mass(-3.6, -1.0, 19.4, 0, 0, 25.4, STONE, COB, STONE, True, "stone bay", 1.5, under=True)          # the bay of the toll booth
    for a in ((-8, 12.25, 0, 12.25), (8, 12.25, 16, 12.25), (-8, 33.25, 0, 33.25), (8, 33.25, 16, 33.25), (0.25, 12.5, 0.25, 19.4), (0.25, 25.4, 0.25, 33), (7.75, 12.5, 7.75, 33), (-3.35, 19.4, -3.35, 25.4), (-3.6, 19.65, 0, 19.65), (-3.6, 25.15, 0, 25.15)):
        parapet(k, *a)
    k.fence(0.25, 19.2, 0.25, 19.75, 0.0, 14.0); k.fence(0.25, 25.05, 0.25, 25.6, 0.0, 14.0)            # no slot at the corners of the bay
    k.marks("start", [(2.4, 2.6, 0), (3.6, 2.6, 0), (4.8, 2.6, 0), (6.0, 2.6, 0)]); k.mark("exit", 4.0, 42.6, 0); k.mark("bow", 0.4, 7.4, 140); k.marks("straw", [(11.0, 10.2, 200), (-5.6, 9.6, 150), (12.6, 36.0, 200), (-4.6, 36.4, 160)], y=0.0, loose=True); k.mark("troll", 4.0, 24.0, 180); k.mark("booth", -2.2, 22.4, 90, y=0.0); k.mark("draw", 4.0, 44.0, 180, y=-0.4, loose=True); k.mark("chain1", 2.0, 43.7, 180, y=6.4); k.mark("chain2", 6.0, 43.7, 180, y=6.4)
    k.mark("ashley", 8.1, 28.6, 262, y=1.35); k.mark("ashley2", 6.7, 43.2, 190, y=15.4); k.mark("fire1", -0.9, 10.4, 180, y=1.25); k.mark("fire2", 0.0, 38.6, 180, y=1.25); k.mark("fire3", 8.0, 38.6, 180, y=1.25)
    k.marks("item", [(-6.2, 3.4, 60), (14.2, 3.4, 300), (-6.4, 38.6, 120), (14.4, 38.6, 240)]); k.marks("foe", [(1.8, 27.6, 180), (6.2, 27.6, 180), (4.0, 30.6, 180), (-5.6, 35.4, 170), (13.4, 35.2, 190), (1.6, 36.2, 180), (6.4, 36.2, 180), (4.0, 34.6, 180)])
    k.airs("high", [(-5.6, 13.1, 43.2, 170), (-1.0, 13.1, 43.2, 175), (9.0, 13.1, 43.2, 185), (13.6, 13.1, 43.2, 190), (-4.4, 5.0, 27.0, 130), (12.4, 5.0, 27.0, 230), (-4.4, 7.0, 16.0, 60), (12.4, 7.0, 16.0, 300)]); k.airs("outside", [(-30.0, 2.0, 24.0, 90), (4.0, 26.0, 70.0, 180), (40.0, 2.0, 24.0, 270)])


def r02(k):
    k.marks("start", [(3.0, 46.0, 0), (4.2, 46.0, 0), (5.4, 46.0, 0), (4.2, 47.2, 0)]); k.mark("exit", 7.4, 61.4, 0); k.mark("shield", 7.6, 50.4, 270, y=1.05); k.mark("bench", 8.0, 50.4, 270, y=0.0, loose=True); k.airs("window", [(1.0, 1.8, z, 90) for z in (48.4, 53.4, 58.4)]); k.airs("outside", [(-2.5, 1.6, z, 90) for z in (48.4, 53.4, 58.4)]); k.marks("hole", [(3.0, 50.6, 0), (5.6, 56.6, 0)], loose=True, y=0.0); k.airs("torch", [(8.8, 2.1, 47.4, 270), (1.2, 2.1, 58.8, 90)])
    k.marks("item", [(8.2, 46.0, 270), (1.8, 55.8, 90), (8.2, 58.8, 270), (2.2, 61.4, 140)]); k.marks("foe", [(4.4, 53.4, 180), (6.6, 53.8, 190), (3.3, 58.2, 170), (7.4, 57.2, 190), (4.0, 59.6, 180), (6.2, 60.6, 190), (2.2, 52.2, 150), (4.8, 61.4, 180)]); k.airs("high", [(3.0, 3.2, 51.0, 180), (7.0, 3.2, 51.0, 180), (3.0, 3.2, 54.0, 180), (7.0, 3.2, 54.0, 180), (3.0, 3.2, 57.0, 180), (7.0, 3.2, 57.0, 180), (3.0, 3.2, 60.0, 180), (6.6, 3.2, 60.0, 180)])


def r03(k):
    k.mass(3, -13, 63, 17, 0, 123, STONE, ("slabs", "#ffc4b4"), name="stone wall walk", step=1.75, skip=("+z", "-z", "+x")); k.block((-7, -13.25, 93), (20, 0.5, 60), "dirt field"); parapet(k, 3.3, 63, 3.3, 123, h=0.95, t=0.6); parapet(k, 16.75, 63, 16.75, 123, h=0.95, t=0.5)
    k.marks("start", [(6.6, 65.0, 0), (7.8, 65.0, 0), (6.6, 66.4, 0), (7.8, 66.4, 0)]); k.mark("exit", 12.0, 121.4, 0); k.airs("ladder", [(2.7, 1.0, z, 270) for z in LADDERS]); [k.mark("stone%d" % (i + 1), 5.2, z, 270, y=0.0) for i, z in enumerate(LADDERS)]; k.on("catapult", [(x, -13.0, z, 90) for x, z in CATAPULTS]); k.airs("fire", [(6.0, 1.25, z, 270) for z in (74.2, 93.0, 111.8)]); k.mark("ashley", 27.0, 93.0, 270, y=9.0); k.mark("drum", 14.6, 93.0, 270, y=0.0)
    k.on("land", [(-6.0, -13.0, z, 90) for z in LADDERS]); k.marks("item", [(15.0, 67.0, 300), (15.0, 84.0, 270), (15.0, 104.0, 270), (15.0, 117.5, 240)]); k.marks("foe", [(12.0, 75.0, 180), (12.0, 83.0, 180), (11.8, 91.0, 180), (13.0, 98.0, 180), (9.0, 103.0, 180), (12.0, 110.0, 180), (9.0, 117.0, 180), (14.0, 119.0, 200)]); k.marks("cover", [(10.7, 71.0, 270), (10.7, 80.6, 270), (10.7, 88.8, 270), (10.7, 97.2, 270), (10.7, 105.6, 270), (10.7, 115.0, 270)])
    k.airs("high", [(-6.0, 8.0, 70.0, 90), (-10.0, 11.0, 80.0, 90), (-6.0, 6.0, 90.0, 90), (-12.0, 12.0, 98.0, 90), (-6.0, 8.0, 106.0, 90), (-10.0, 11.0, 116.0, 90), (8.0, 14.0, 86.0, 270), (8.0, 14.0, 102.0, 270)]); k.airs("outside", [(-34.0, -12.0, 74.0, 90), (-40.0, -12.0, 88.0, 90), (-38.0, -12.0, 102.0, 90), (-34.0, -12.0, 116.0, 90), (-52.0, -10.0, 95.0, 90)])


def disk(k, c, r0, r1, y, top=WOOD, side=("planks", "#6a4a58"), n=12, t=0.32, name="wood deck", gaps=()):
    """A round deck (or a gallery round a trunk) of planks: walked on its top, seen from below."""
    a = np.arange(n + 1) * 2 * math.pi / n; rr = np.linspace(r0, r1, max(2, int((r1 - r0) / 1.4) + 1)); at = lambda q, v, h: (c[0] + q * np.sin(v), h + 0 * q, c[1] + q * np.cos(v))                     # noqa: E731
    k.grid(lambda q, v: at(q, v, y), rr, a, top, lambda m: np.tile([0, 1.0, 0], (len(m), 1)), uv=lambda q, v: (at(q, v, y)[0], at(q, v, y)[2]), smooth=False); k.grid(lambda q, v: at(q, v, y - t), rr, a, side, lambda m: np.tile([0, -1.0, 0], (len(m), 1)), uv=lambda q, v: (at(q, v, y)[0], at(q, v, y)[2]), smooth=False)
    k.grid(lambda v, h: at(np.full_like(v, r1), v, h), a, (y - t, y), side, lambda m: (m - [c[0], 0, c[1]]) * [1, 0, 1], uv=lambda v, h: (v * r1, h), smooth=False); w = 2 * r1 * math.tan(math.pi / n)
    for i in range(n):                                                       # wedges of the deck as boxes
        with k.here(c[0], c[1], math.degrees(a[i] + math.pi / n), 0.0):
            m = r0 * math.cos(math.pi / n); e = r1 * math.cos(math.pi / n); k.block((0, y - t / 2, (m + e) / 2), (w * math.cos(math.pi / n), t, e - m), name)
            if i not in gaps:
                k.block((0, y + 6, e), (w, 12.4, 0.1), "wall", "player")


def r04(k):
    c = C4; k.block((c[0], -0.25, c[1]), (36, 0.5, 36), "grass forest"); k.mass(6.5, 11.7, 123.9, 17.5, 12, 129.6, ("planks", "#6a4a58"), WOOD, ("planks", "#5a4a68"), True, "wood deck", 1.5, under=True); [k.fence(*q, 12, 12) for q in ((6.6, 123.9, 6.6, 129.6), (17.4, 123.9, 17.4, 129.6), (6.5, 129.5, 17.5, 129.5))]
    disk(k, TREE, 2.2, RING, 8.0, n=12, gaps=(10,)); disk(k, WEST, 0.0, 3.4, 8.0, n=10, gaps=(3,)); disk(k, EAST, 0.0, 3.6, 4.0, n=10); k.block((TREE[0], 15, TREE[1]), (4.2, 30, 4.2), "wood trunk")
    a, b = np.array([6.55, 142.0]), np.array([2.15, 145.1]); L = float(np.linalg.norm(b - a)); f = (b - a) / L; yaw = math.degrees(math.atan2(*f)); m = (a + b) / 2                    # the rope bridge between the gallery and the west deck
    with k.here(m[0], m[1], yaw, 0.0):
        k.mass(-1.0, 7.84, -L / 2 - 0.5, 1.0, 8.0, L / 2 + 0.5, ("planks", "#6a4a58"), WOOD, ("planks", "#5a4a68"), True, "wood bridge", 1.2, under=True); [k.block((s * 1.05, 14, 0), (0.1, 12, L + 0.6), "wall", "player") for s in (-1, 1)]
    k.spots("start", [(10.2, 12, 125.4, 0), (11.4, 12, 125.4, 0), (12.6, 12, 125.4, 0), (13.8, 12, 125.4, 0)]); k.mark("exit", 13.35, 157.2, 0); k.airs("hook", [(-1.0, 11.6, 144.4, 150), (22.6, 7.4, 147.2, 270), (17.2, 3.2, 155.8, 230)]); k.on("land", [(-0.6, 8, 144.4, 330), (21.8, 4, 147.6, 90), (16.0, 0, 154.8, 330)]); k.on("deck", [(8.4, 12, 128.4, 330), (0.2, 8, 147.6, 90), (23.0, 4, 150.2, 240)])
    P = PERCH; k.airs("perch", [(x, y, z, k.look_at(x, z, (12, 133))) for x, y, z in STAND]); k.airs("mirror", [(x + 0.9 * math.sin(math.radians(w + 90)), y + 1.0, z + 0.9 * math.cos(math.radians(w + 90)), (w + 270) % 360) for x, y, z in P for w in [k.look_at(x, z, (12, 133))]])
    k.spots("item", [(16.4, 12, 125.0, 300), (-3.0, 8, 147.4, 120), (25.8, 4, 148.8, 260), (4.0, 0, 151.0, 120)]); k.on("foe", [(16.2, 8, 138.0, 200), (12.4, 8, 144.4, 180), (8.0, 8, 137.4, 160), (-1.4, 8, 148.2, 150), (24.4, 4, 150.2, 230), (5.4, 0, 148.0, 40), (18.6, 0, 152.4, 330), (12.0, 0, 149.4, 0)]); circle(k, "high", 8, (12.0, 142.0), 9.5, 14.0, 22.5, None, 3.0); k.airs("fire", [(7.4, 13.25, 128.8, 0), (25.9, 5.25, 146.2, 250)])


PERCH = ((-3.4, 11.0, 137.0), (27.2, 13.0, 137.4), (26.4, 9.0, 142.6), (3.0, 14.5, 154.6))      # 04: balconies of the archers
STAND = ((-2.6, 11.0, 136.7), (26.6, 13.0, 137.2), (26.0, 9.0, 142.35), (3.3, 14.5, 154.2))      # and where they stand on them: before the trunk, not in it (0.5.3: the trunks stop arrows now)


def r05(k):
    k.block((12, -0.25, 189.3), (6, 0.5, 60), "stone mine"); k.marks("start", [(12.8, 161.0, 0), (14.0, 161.0, 0), (12.8, 162.4, 0), (14.0, 162.4, 0)], loose=True); k.mark("exit", 13.4, 217.8, 0); k.mark("cart1", 10.8, 174.0, 0, y=0.0); k.mark("cart2", 10.8, 204.0, 0, y=0.0); k.airs("seat", [(10.4, 0.95, 173.2, 0), (11.2, 0.95, 173.2, 0), (10.4, 0.95, 174.4, 0), (11.2, 0.95, 174.4, 0)]); k.mark("brake", 11.75, 174.4, 0, y=1.25)
    k.airs("behind", [(10.8, 0.0, 168.6, 0), (10.8, 0.0, 163.6, 0)]); k.airs("points", [(14.4, 2.2, 200.0, 180)]); k.marks("item", [(14.3, 164.2, 270), (14.3, 173.4, 270), (14.3, 210.0, 270), (14.3, 216.0, 240)], loose=True); k.marks("foe", [(13.2, 180, 180), (13.9, 184, 180), (13.2, 190, 180), (13.9, 195, 180), (13.2, 167.0, 0), (13.2, 169.6, 0), (13.4, 207.4, 180), (13.2, 213.0, 180)]); k.airs("high", [(10.6, 3.4, 182, 180), (13.4, 3.4, 186, 180), (10.6, 3.4, 192, 180), (13.4, 3.4, 197, 180), (10.6, 3.4, 206, 180), (13.4, 3.4, 212, 180), (10.6, 3.4, 168, 0), (13.4, 3.4, 164.5, 0)])


def strip_marks(k):
    """Marks of the ride strips, in the coordinates of the ride room."""
    def put(key, name, rows):
        r = k.rooms[key]
        for i, (x, y, z, yaw) in enumerate(rows):
            r.marks["%s%d" % (name, i + 1)] = dict(at=(x, r.y + y, z), yaw=float(yaw), x=x, z=z, y=y, up=None, loose=True)
    for q in ("t05a", "t05b", "t05c"):
        put(q, "points", [(14.4, 2.2, 198.0, 180)]); put(q, "nest", [(13.4, 0.0, 172.0, 180), (13.4, 0.0, 184.0, 180), (13.4, 0.0, 192.0, 180), (13.4, 0.0, 208.0, 180)]); put(q, "gate", [(10.8, 0.0, 214.0, 180)])
    for q in ("t08a", "t08b", "t08c"):
        put(q, "nest", [(12 + s * 12.6, y, z, 90 if s < 0 else 270) for s, y, z in ((-1, 1.0, 282.0), (1, 4.0, 290.0), (-1, 5.0, 300.0), (1, -1.0, 310.0), (-1, 3.0, 319.0), (1, 6.0, 329.0))]); put(q, "gate", [(12.0, 4.0, 306.0, 180)])


def r06(k):
    c = C6; k.marks("start", [(11.6, 222.6, 0), (12.8, 222.6, 0), (14.0, 222.6, 0), (12.8, 224.0, 0)]); k.mark("exit", 9.4, 262.8, 0); k.mark("boss", *c, 180); k.mark("table", *c, 180, y=0.0); k.mark("stage", c[0], c[1] - 9.0, 0); circle(k, "seat", 5, c, 3.3, 1.1, 36, out=True); circle(k, "knight", 5, c, 9.0, 0.0, 36, out=False); k.mark("needle", c[0] + 3.7, c[1], 270, y=1.35); k.mark("arm", c[0] + 14.0, c[1], 270, y=0.0); k.mark("window", c[0], 264.0, 180, y=13.6)
    circle(k, "orbit", 10, c, 12.5, 6.5, 0, None, 2.5); k.marks("cover", [(*polar(c, 15.6, a), (a + 180) % 360) for a in (30, 75, 135, 215, 285, 330)]); k.marks("item", [(*polar(c, 18.5, a), (a + 180) % 360) for a in (150, 210, 60, 300)]); k.marks("foe", [(*polar(c, 12.5, a), (a + 180) % 360) for a in (0, 45, 100, 140, 190, 235, 262, 318)]); circle(k, "high", 8, c, 16.5, 9.0, 22.5, None, 2.0); k.mark("axe", c[0], 257.6, 180); k.airs("outside", [(-6.0, 12.0, 276.0, 180), (12.0, 14.0, 276.0, 180), (30.0, 12.0, 276.0, 180)]); k.airs("torch", [(*[(q, 3.0, w) for q, w in [polar(c, 20.3, a)]][0], (a + 180) % 360) for a in (75, 285)])


def r07(k):
    k.marks("start", [(8.7, 266.2, 45), (9.9, 266.2, 45), (11.1, 266.2, 20), (9.4, 267.4, 45)]); k.mark("exit", 14.6, 272.5, 0); k.mark("cauldron", 11.2, 271.6, 200, y=0.0); k.airs("shelf", [(16.2, 1.15, 267.4, 270), (7.8, 1.15, 270.6, 90)]); k.airs("potion", [(16.1, 1.2 + 0.55 * (i % 3), 266.0 + 1.35 * (i // 3), 270) for i in range(9)]); k.mark("hive", 12.0, 269.2, 180, y=12.6); k.airs("bell", [(9.4, 9.0, 267.4, 0), (14.8, 10.4, 270.4, 0), (9.6, 11.4, 271.6, 0)])
    k.marks("item", [(15.4, 265.9, 300), (8.6, 272.6, 140), (15.4, 269.8, 270), (13.0, 272.9, 180)]); k.marks("foe", [(12.4, 268.4, 200), (14.6, 268.6, 230), (13.6, 270.6, 200), (9.0, 269.0, 150), (11.6, 267.8, 200), (15.2, 271.2, 220), (12.6, 266.4, 200), (9.0, 271.6, 160)]); k.airs("high", [(9.6, 4.4, 268.0, 120), (14.6, 4.4, 268.0, 240), (12.0, 5.6, 271.6, 180), (9.4, 6.8, 271.0, 140), (14.8, 6.8, 271.0, 220), (12.0, 7.6, 267.0, 0), (9.6, 8.6, 268.6, 120), (14.6, 8.6, 268.6, 240)])


def r08(k):
    k.mass(6, -0.4, 274.24, 21, 0, 283, STONE, SLAB, STONE, True, "stone balcony", 1.75, under=True); k.mass(2, -16, 324.5, 22, 0, 334.22, ("rock", "#7a68c8"), ("slabs", "#a898e0"), name="stone ledge", step=1.75); [k.fence(*q, 0, 14) for q in ((6.1, 274.3, 6.1, 283), (20.9, 274.3, 20.9, 283), (6, 282.9, 21, 282.9), (2.1, 324.5, 2.1, 334.2), (21.9, 324.5, 21.9, 334.2), (2, 324.6, 22, 324.6))]; k.mass(6, 0, 282.5, 10, 0.95, 283, STONE, ("slabs", "#e0c8d8"), name="stone parapet", step=1.5); k.mass(17, 0, 282.5, 21, 0.95, 283, STONE, ("slabs", "#e0c8d8"), name="stone parapet", step=1.5)
    k.marks("start", [(13.0, 276.0, 0), (14.2, 276.0, 0), (15.4, 276.0, 0), (14.2, 277.4, 0)]); k.mark("ashley1", 13.5, 287.6, 0, y=-2.6); k.mark("fly", 12.0, 298.0, 0, y=2.0); k.mark("ashley2", 12.0, 320.0, 0, y=-2.6); k.airs("seat", [(12.0, 4.4, 298.0 - 1.5 * i, 0) for i in range(4)]); k.airs("rein", [(11.6, 5.2, 298.9, 0), (12.4, 5.2, 298.9, 0)]); k.mark("exit", 9.0, 332.6, 0); k.mark("land", 12.0, 328.0, 0); k.mark("sun", -70.0, 300.0, 90, y=18.0)
    k.marks("item", [(7.6, 275.6, 45), (19.6, 275.6, 315), (4.0, 332.0, 120), (20.0, 332.0, 240)]); k.marks("foe", [(8.0, 279.0, 180), (11.0, 280.4, 180), (17.0, 280.4, 180), (19.4, 279.0, 180), (5.0, 327.0, 180), (9.0, 328.4, 180), (15.0, 328.4, 180), (19.0, 327.0, 180)]); k.airs("high", [(-4.0, 6.0, 316.0, 180), (28.0, 6.0, 316.0, 180), (4.0, 12.0, 320.0, 180), (20.0, 12.0, 320.0, 180), (-8.0, 2.0, 300.0, 90), (32.0, 2.0, 300.0, 270), (4.0, 8.0, 284.0, 0), (20.0, 8.0, 284.0, 0)])
    k.airs("orbit", [(12 + 14 * math.sin(math.radians(a)), 5 + 3 * (i % 2), 306 + 14 * math.cos(math.radians(a)), (a + 180) % 360) for i, a in enumerate(range(0, 360, 45))])


def r09(k):
    w = lambda z: float(way9(z)); k.block((12, -1.1, 354.7), (20, 0.8, 40), "stone cave"); k.on("start", [(w(336.5) + d, 0, 336.5 + e, 0) for d, e in ((-1.5, 0), (-0.3, 0), (0.9, 0), (-0.3, 1.2))]); k.mark("exit", 15.0, 373.0, 0); zs = (341.0, 346.0, 351.0, 357.6, 363.0, 368.0); k.on("rest", [(w(z), 0, z, 0) for z in zs]); k.on("tail", [(w(354.4) - 5.2, 0, 354.0, 90), (w(354.4), 0, 354.4, 90), (w(354.4) + 5.2, 0, 354.8, 90)]); k.on("chest", [(w(z) + s * 2.3, 0, z, 90 if s < 0 else 270) for z, s in ((343.4, 1), (348.6, -1), (360.4, -1), (365.6, 1))]); k.mark("head", 5.2, 371.0, 140, y=3.4)
    k.airs("path", [(w(z), 1.2, z, math.degrees(math.atan2(w(z + 1) - w(z - 1), 2)) % 360) for z in np.linspace(338, 372.5, 10)]); k.mark("window", 21.8, 351.0, 270, y=8.2); k.mark("eye", 27.0, 351.0, 270, y=8.2); k.airs("outside", [(34.0, 6.0, 338.0, 300), (36.0, 8.0, 351.0, 270), (34.0, 6.0, 364.0, 240)])
    k.on("item", [(w(339) + 1.7, 0, 339.6, 300), (w(349.6) - 1.7, 0, 350.6, 90), (w(361.6) + 1.7, 0, 361.8, 270), (w(370) - 1.7, 0, 370.2, 90)]); k.on("foe", [(w(z) + d, 0, z, 180) for z, d in ((344.6, 0.6), (347.6, -0.8), (350, 0.6), (359, 0.8), (361.4, -0.8), (365, -0.7), (367, 0.8), (370.6, 0.6))]); k.airs("high", [(w(z) + d, y, z, 180) for z, d, y in ((342, -3, 5), (342, 3, 5), (349, -3, 6), (349, 3, 6), (360, -3, 6), (360, 3, 6), (367, -3, 5), (367, 3, 5))])


def r10(k, c=C10, key="10"):
    if key == "10":                                                          # the balcony one comes in on, a wide stair down into the hall
        k.mass(4, -0.5, 375.0, 20, 6, 382.0, ("ashlar", "#8a5a98"), ("slabs", "#c89ab0"), name="stone balcony", step=1.75, skip=("-z",)); k.steps((12, 0.02, 393.0), (12, 6, 382.0), 8.0, ("slabs", "#c89ab0"), rails=False); [parapet(k, *q, y=6.0, look=("ashlar", "#8a5a98"), h=0.95) for q in ((4.25, 375.4, 4.25, 382.0), (19.75, 375.4, 19.75, 382.0), (4, 381.75, 8, 381.75), (16, 381.75, 20, 381.75))]; [k.fence(x, 382.0, x, 393.0, 0, 14) for x in (7.9, 16.1)]
        k.spots("start", [(10.2, 6, 377.6, 0), (11.4, 6, 377.6, 0), (12.6, 6, 377.6, 0), (13.8, 6, 377.6, 0)]); k.on("item", [(5.6, 6, 380.6, 40), (*[q for q in (polar(c, 30, 62)[0], 0, polar(c, 30, 62)[1])], 242), (polar(c, 30, 298)[0], 0, polar(c, 30, 298)[1], 118), (polar(c, 33, 10)[0], 0, polar(c, 33, 10)[1], 190)])
    z = c[1]; k.block((c[0], -1.1, z), (84, 0.8, 84), "stone hall"); [k.fence(*(np.array(p) + (p - np.array(c)) * 0.006), *(np.array(q) + (q - np.array(c)) * 0.006), -1.8, 8 if key == "10" else 50) for p, q in zip(k.cur.poly, k.cur.poly[1:] + k.cur.poly[:1])]; k.mark("boss", c[0], z, 180, y=5.0 if key == "10" else 1.2); k.on("cover", [(*[(x, 0, w) for x, w in [polar(c, 28.5, a)]][0], (a + 180) % 360) for a in (205, 158, 238, 122, 300, 60)])
    k.on("foe", [(*[(x, 0, w) for x, w in [polar(c, 26.0, a)]][0], (a + 180) % 360) for a in (0, 45, 90, 135, 172, 188, 225, 315)]); circle(k, "high", 8, c, 24.0, 20.0, 22.5, None, 4.0); circle(k, "orbit", 10, c, 30.0, 17.0, 0, None, 3.0)
    if key == "10":
        k.on("stage", [(c[0], 0, 395.4, 0)]); k.rooms[key].marks["stage"] = k.rooms[key].marks.pop("stage1"); k.airs("head", [(c[0], 7.0, z - 17.0, 180), (c[0] - 12.5, 6.0, z - 13.0, 215), (c[0] + 12.5, 6.0, z - 13.0, 145)]); k.airs("fuse", [(*[(x, 2.6, w) for x, w in [polar(c, 19.4, a)]][0], a) for a in (180, 236, 124, 290, 70, 0)]); k.airs("tail", [(*[(x, 1.0, w) for x, w in [polar(c, 25.0, a)]][0], (a + 90) % 360) for a in (100, 140, 180, 220, 260)]); k.mark("ashley", c[0] - 14.0, 392.0, 60, y=0.0); k.on("exit", [(c[0], 0, z + 31.0, 180)]); k.rooms[key].marks["exit"] = k.rooms[key].marks.pop("exit1"); k.mark("crack", c[0], z, 180, y=44.0); k.airs("bell", [(*[(x, 24.0, w) for x, w in [polar(c, 27.0, a)]][0], (a + 180) % 360) for a in (50, 140, 220, 310)])


def r11(k):
    c = C11; r10(k, c, "11");  k.on("start", [(c[0] + d, 0, c[1] - 24.0, 0) for d in (-1.8, -0.6, 0.6, 1.8)]); k.on("item", [(*[(x, 0, w) for x, w in [polar(c, 30, a)]][0], (a + 180) % 360) for a in (62, 298, 122, 238)]); k.mark("harp", c[0] - 15.0, c[1] - 1.6, 140, y=0.0); k.mark("string", c[0], c[1] - 14.0, 0, y=1.25); k.mark("bite", c[0], c[1] - 7.0, 180, y=4.0); k.mark("ashley", c[0] + 11.0, c[1] - 16.0, 250, y=0.0); k.mark("nose", c[0] + 6.4, c[1] - 17.6, 250, y=1.5); k.on("axe", [(c[0] + 3.4, 0, c[1] - 19.4, 0)]); k.rooms["11"].marks["axe"] = k.rooms["11"].marks.pop("axe1")
    k.on("exit", [(c[0], 0, c[1] + 30.0, 0)]); k.rooms["11"].marks["exit"] = k.rooms["11"].marks.pop("exit1"); k.on("crowd", [(*[(x, 0, w) for x, w in [polar(c, 25.0, a)]][0], (a + 180) % 360) for a in (232, 248, 264, 96, 112, 128)]); k.mark("sun", *polar(c, 120, 14), 194, y=60.0); k.on("stage", [(c[0], 0, c[1] - 18.0, 0)]); k.rooms["11"].marks["stage"] = k.rooms["11"].marks.pop("stage1")


ROOMS = {"01": r01, "02": r02, "03": r03, "04": r04, "05": r05, "06": r06, "07": r07, "08": r08, "09": r09, "10": r10, "11": r11}


def views(k):
    V = """01-a 4 1.5 2.4 5 5.5 44 95|01-b 4 1.5 31 5 7 44 95|01-c -5.5 1.5 36 6 -2 10 95|01-d 4 1.5 22 -40 0 60 95|02-a 4.2 1.5 45.6 5 1.5 60 95|02-b 4.6 1.5 53.4 -10 1.4 53.4 85|02-c 6.6 1.5 61 3 1.6 48 95|03-a 7.4 1.5 65 0 1 95 95|03-b 5.2 1.6 97.4 -16 -9 86 95|03-c 13 1.5 119 6 6 80 95|03-d 7 1.5 112 24 14 88 95
    04-a 12 13.5 125 11 10 142 95|04-b 0 9.5 147.4 18 7 143 95|04-c 23 5.5 150 6 8 138 95|04-d 6 1.5 146 14 6 158 95|05-a 13.0 1.5 161 12 1.7 185 95|05-b 10.8 1.6 174 12 2.0 200 95|05-c 11.6 1.6 206 12.4 1.8 220 95|06-a 12.8 1.5 222.6 12 9 262 95|06-b 27 1.5 252 4 6 236 95|06-c 12 1.5 259 12 7 220 95|06-d 12 1.5 236 12 20 250 95|07-a 9.4 1.5 266.2 14 2.6 273 100|07-b 14.6 1.5 272.4 9 2.4 266 100|07-c 12 1.5 268 12.2 15 270 95
    08-a 14 1.5 276 11 3 320 95|08-b 12 5 298 12 4 340 95|08-c 12 5 298 -20 4 306 95|08-d 12 1.5 328 11 6 280 95|09-a 9 1.5 336.6 12 2.4 360 95|09-b 11 1.5 348 24 7 352 95|09-c 13 1.5 366 11 2 344 95|10-a 12 7.5 377.6 12 11 420 95|10-b -14 1.5 404 20 12 424 95|10-c 34 1.5 440 0 16 410 95|10-d 12 1.5 395 12 40 424 95|11-a 12 1.5 476 12 9 520 95|11-b 36 1.5 512 0 8 490 95|11-c -10 1.5 484 24 14 520 95"""
    for q in V.replace("\n", "|").split("|"):
        n, *v = q.split(); v = list(map(float, v)); k.view(n, n.rsplit("-", 1)[0], v[:3], v[3:6], v[6])
    for q, (dx, r) in {"t05a": (0, "05"), "t05b": (0, "05"), "t05c": (0, "05")}.items():
        x = 12 + k.rooms[q].dx; k.view(q + "-a", q, (x - 1.2, 1.6, 162), (x, 1.9, 200), 95); k.view(q + "-b", q, (x - 1.2, 1.6, 180), (x + 5, 1.4, 190), 95)
    for q in ("t08a", "t08b", "t08c"):
        x = 12 + k.rooms[q].dx; k.view(q + "-a", q, (x, 5, 276), (x, 5, 330), 95); k.view(q + "-b", q, (x, 5, 296), (x + 24, 4, 312), 95)


def assemble(k):
    for w in k.panes:
        if w["block"]:
            k.into(w["a"]); r = k.cur; x, y, z = w["at"]
            with k.here(x, z, w["yaw"], y - r.y):
                k.block((0, w["h"] / 2, 0), (w["w"] + 0.1, w["h"] + 0.1, 0.12), "glass pane", "player")
    for key in k.real:
        k.into(key); ROOMS[key](k); k.into(key); getattr(dress, "d" + key)(k, sys.modules[__name__])
    strip_marks(k)
    for key in k.order:
        if getattr(k.rooms[key], "far", None):
            f = getattr(sky, key, None) or getattr(dress, key, None); k.far(key) if key in ("sA", "sB", "sC", "sD", "sE", "sF") else k.ride(key); f and f(k, sys.modules[__name__])


if __name__ == "__main__":
    paint.materials(K); real.teach(K, nodoor=[("10", "11")]); pk.run(K, plan, assemble, views)

#!/usr/bin/env python3
"""Floor 7 of THE PIT: DEAD ON TOUR. One night in a graveyard town full of fans, from orange dusk to sunrise: eleven rooms.
    /home/you/ashfall/campaign/speed/pit/floors/bake.sh build_floor7.py [--plan | --fast | --only=04 | --install]
The way leads north (z grows): graveyard, hut, hotel, main street, salon, mall, sewer; the van's drive (08) stands on its own in the west, the inside of
the ear (11) on its own in the east. _night: yards, light, checks. _paint: surfaces and pictures. _sky: what lies far away. _dress: things, lamps, stories.
This file: the shells and the marks."""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pitkit as pk  # noqa: E402
import build_floor7_night as night  # noqa: E402
from pitkit import along, flat, mf, ngon, plus, rect, rgb, smoothstep, unit, vault  # noqa: E402,F401
from build_floor7_night import bumps, curve  # noqa: E402
import build_floor7_paint as paint  # noqa: E402
import build_floor7_sky as sky  # noqa: E402
import build_floor7_dress as dress  # noqa: E402

K = night.Tour("dead-on-tour", "DEAD ON TOUR", __file__); K.cover = "04-a"; K.tri_budget = 560000; K.room_tris = 15000
S = lambda a, b, x: smoothstep(a, b, np.asarray(x, float))                   # noqa: E731
C10 = (44.0, 375.5); VAN = (-62.0, 260.0); ROAD = sky.ROAD8; N10 = 32


def road1(z):
    """01: the middle of the lane from the town sign to the hut."""
    return -0.6 + 2.2 * S(12, 42, z) + 0.9 * np.sin(np.asarray(z, float) / 7.0) * S(4, 14, z) * (1 - S(34, 44, z))


def lawn(x, z):
    d = np.abs(np.asarray(x, float) - road1(z)); return 0.34 * S(2.2, 4.6, d) + bumps(0.16, 5, 3)(x, z) * S(2.6, 5.0, d)


shell11 = sky.shell11


def plan(k):
    Y = k.yard; w = k.room
    Y("01", "OUT OF GAS", rect(-11, 0, 11, 46), 16, ground=curve(lawn), floor=("grass", "#62bc60"), light="#ffb070", amb=("#8a4a78", 0.42), step=1.25, hero="the hotel on the hill behind the last orange of the day")
    w("02", "GRAVE SHIFT RADIO", rect(-3.5, 46.5, 3.5, 55.5), 3.3, roof=pk.across("z", 0.0, [(-3.5, 2.6), (0, 3.3), (3.5, 2.6)]), wall=("boards", "#b8743c"), floor=("planks", "#3f7a80"), ceil=("boards", "#6a4a8a"), light="#ffb860", amb=("#5a4a70", 0.34), step=0.9, hero="a wall of shovels and a music box")
    w("03", "HOTEL INFERIOR", rect(-12, 56, 12, 86), 14, roof=pk.cove(rect(-12, 56, 12, 86), 11.0, 14.0, 3.0), wall=[(1.25, "panel", "#8a4a5a"), (None, "damask", "#e09a5a")], floor=("carpet", "#9a4aa0"), ceil=("coffer", "#e8b070"), light="#ffc890", amb=("#4a4a9a", 0.40), step=1.5, hero="five windows, eight meters high, and what comes up the hill behind them")
    Y("04", "DEAD END STREET", rect(-9, 86.5, 9, 176.5), 20, floor=("cobble", "#6a86a0"), light="#a8d8e8", amb=("#2a5a78", 0.46), step=1.8, hero="a main street under a big moon")
    w("05", "THE EMBALMING BAR", rect(9.5, 163.5, 23.5, 172.5), 3.4, wall=[(1.1, "tiles", "#ff6fae"), (None, "damask", "#8fe0c0")], floor=("checks", "#ffffff"), ceil=("tin", "#ff8cb8"), light="#ffb8d8", amb=("#4a8a80", 0.40), step=1.0, hero="a mirror that shows more than there is")
    w("06", "MALL AFTER LIFE", pk.ngon(44, 168, 1, 4) if False else [(24, 146), (28, 142), (60, 142), (64, 146), (64, 190), (60, 194), (28, 194), (24, 190)], 18, roof=pk.across("z", 44.0, [(-20, 12.5), (-13, 12.5), (0, 18.0), (13, 12.5), (20, 12.5)]), wall=[(0.6, "tin", "#ffd0a0"), (4.6, "tin", "#ff7a4a"), (5.4, "tin", "#fff0d8"), (None, "plaster", "#6a8ae0")], floor=("ice", "#c8f0ff"), ceil=None, light="#c8ecff", amb=("#4a5aa8", 0.42), step=2.0, hero="an ice rink under a glass roof, and the whole town at the shop windows")
    w("07", "UNDERTAKING", rect(41.5, 194.5, 46.5, 234.5), 4.0, roof=vault("z", 44.0, 2.5, 2.3, 4.0), wall=("sewer", "#9450e0"), floor=("sewer", "#5a8a4a"), ceil=("sewer", "#a45af0"), light="#c8a0ff", amb=("#6a35b0", 0.46), step=1.0, hero="forty meters of pipe with a light at its end")
    r = Y("08", "HEARSE, HEARSE", rect(VAN[0] - 1.3, VAN[1] - 3.1, VAN[0] + 1.3, VAN[1] + 1.1), 5.0, floor=("checker", "#e0703a"), light="#d0b8ff", amb=("#4a3a98", 0.46), step=0.9, hero="the whole valley in the windshield"); r.boxes = [(VAN[0] - 14, VAN[1] - 24, VAN[0] + 14, VAN[1] + 48)]
    Y("09", "GATE CRASH", rect(31, 300, 57, 334), 12, floor=("cobble", "#8a78b0"), light="#c8d8ff", amb=("#4a3a80", 0.44), step=1.7, hero="a queue of a thousand, and the moon on the stadium")
    Y("10", "ENCORE OF THE DEAD", ngon(*C10, 40, N10, 180.0 / N10), 40, ground=curve(bumps(0.10, 14, 9)), floor=("pitch", "#6ac04a"), light="#c0ffb0", amb=("#4a3a90", 0.44), step=3.0, hero="a stadium at midnight, and the biggest fan of all looks over its rim")
    Z = np.linspace(300, 340, 15); poly = [(137 - float(shell11(z)), float(z)) for z in Z] + [(137 + float(shell11(z)), float(z)) for z in Z[::-1]]
    w("11", "OUT OF MY HEAD", poly, 10, ground=along("z", [(300, 0), (314.0, 0), (320.4, 1.8), (340, 1.8)]), roof=curve(lambda x, z: np.maximum(2.6, (9.53 - 1.6 * np.exp(-((z - 319) / 5.0) ** 2)) * np.sqrt(np.clip(1.06 - ((x - 137) / (shell11(z) + 0.4)) ** 2, 0, 1)) ** 0.8)), wall=("flesh", "#f0a8cc"), floor=("flesh", "#ffe0dc"), ceil=("flesh", "#d898dc"), light="#ffe4c8", amb=("#8a78d8", 0.50), step=1.4, hero="the inside of an ear, and a stadium that wakes up in the sun")

    k.door("01", "02", 1.7, 46.25, 0, 2.0, 2.2, "door_tin", look=("boards", "#8a5234")); k.door("02", "03", -1.7, 55.75, 0, 2.0, 2.2, "door_tin", look=("boards", "#8a5234")); k.door("03", "04", 5.0, 86.25, 0, 3.2, 3.4, "door_hotel", look=("panel", "#7a3a34"), form="arch", rise=0.8)
    k.door("04", "05", 9.25, 166.0, 90, 2.2, 2.6, "door_tin", look=("tiles", "#ff6fae")); k.door("05", "06", 23.75, 170.0, 90, 2.4, 2.6, "door_shutter", look=("tin", "#ffb0cc")); k.door("06", "07", 44.0, 194.25, 0, 2.4, 2.7, "door_sewer", look=("sewer", "#7a5aa8"), form="arch", rise=0.8)
    k.door("09", "10", 44.0, 334.85, 0, 3.6, 4.0, "door_shutter", look=("tin", "#3a4a8a"), y=0.0)
    for i, z in enumerate(sky.WIN3):
        k.pane("03", -12.0, z, 270, 2.8, 8.1, 1.0, "arch", ("panel", "#8a4a3a"))
    k.pane("11", 137.0, 340.0, 0, 9.4, 6.4, 1.86, "round", ("flesh", "#ffb8a0"))
    for i, z in enumerate(sky.PIPES):                                       # 07: where they come out of the wall
        k.recess("07", 41.5 if i % 2 == 0 else 46.5, z, 90 if i % 2 == 0 else 270, 1.7, 2.1, 1.5, form="arch", rise=0.8, look=("sewer", "#5a3a88"), back=("dark", None))
    for x, z, yaw in sky.SHOPS:
        k.recess("06", x, z, yaw, 5.6, 3.3, 2.6, sill=0.35, look=("tin", "#ff9a4a"), back=("plaster", "#b04a8a"), floor=("tiles", "#ffb060"))
    k.recess("06", 44.0, 142.0, 0, 7.0, 3.6, 2.4, look=("tin", "#ff9a4a"), back=("plaster", "#4a2a6a"), floor=("tiles", "#ffb060"), solid=True)
    k.recess("03", 12.0, 60.0, 270, 2.4, 2.9, 1.7, look=("tin", "#e0a83a"), back=("damask", "#8a2a4a"), floor=("carpet", "#7a2a4a"))
    c = lambda q, n, *of, **kw: k.piece(q, n, *of, **kw)                     # noqa: E731
    [c("w%d" % (i + 1), "ROAD", "08") for i in range(4)]; c("wz", "STADIUM", "08"); [c("t%d" % (i + 1), "TOWER", "10") for i in range(4)]; c("st", "STAGE", "10")
    [c("p%d" % (i + 1), "CROWD AT THE PANE", "06") for i in range(10)]; [c("c%d" % (i + 1), "STAND", "10") for i in range(8)]; c("cs", "ASLEEP", "11"); c("ca", "AWAKE", "11")
    k.nodoor = {("07", "08"), ("08", "09"), ("10", "11")}; sky.light(k)


# =============================================================================================== marks
def marks(k):
    P, A, M, R = k.spots, k.airs, k.mark, k.ring
    # ---- 01
    k.into("01"); P("start", [(-2.0, 9.4, 10), (0.4, 10.0, 10), (-0.8, 11.6, 10), (1.6, 11.8, 10)]); k.spot("exit", 1.7, 44.6, 0); P("item", [(-3.4, 9.0, 20), (3.3, 12.6, 340), (4.9, 28.0), (-3.6, 37.0)])
    P("grave", sky.OPEN1); P("foe", [(-5.6, 20.6, 180), (5.4, 23.0, 200), (-7.4, 28.4, 170), (3.8, 31.6, 180), (-4.8, 34.4, 170), (7.6, 36.2, 200), (-8.6, 39.8, 150), (3.2, 40.6, 180)]); A("high", [(-8, 5, 16), (8, 6, 18), (-6, 7, 26), (6, 5, 27), (0, 8, 32), (-8, 5.5, 38), (8, 6.5, 40), (0, 6, 43)])
    k.spot("van1", -2.6, 6.6, 90, loose=True); k.spot("sign1", 4.5, 13.6, 212, loose=True); k.spot("doug1", 7.2, 17.4, 230); k.spot("hole1", 8.4, 18.9, 230, loose=True); k.spot("thumb1", -4.7, 16.2, 170); M("pick", -9.2, 4.2, 90, y=1.3)
    # ---- 02
    k.into("02"); P("start", [(1.4, 47.9, 330), (0.3, 48.3, 0), (2.3, 49.0, 330), (0.9, 49.6, 0)]); k.spot("exit", -1.7, 54.6, 0); P("item", [(-2.3, 49.2, 90), (2.2, 50.6, 270), (2.2, 53.6, 270), (-0.4, 51.4, 180)])
    P("foe", [(-1.7, 54.5, 180), (-0.6, 53.9, 180), (-2.3, 53.4, 170), (0.4, 53.2, 180), (1.4, 54.4, 200), (-1.0, 52.6, 180), (1.5, 52.4, 190), (0.4, 54.8, 180)]); A("high", [(-2, 2.0, 54.4), (2.2, 2.0, 54.4), (-2.4, 2.0, 52), (2.4, 2.1, 52), (0, 2.5, 54.4), (0, 2.5, 52), (-2.2, 2.0, 50), (2.2, 2.0, 50)])
    P("guard", [(-1.7, 54.7, 180), (1.7, 47.4, 0)]); M("radio1", -2.95, 51.6, 90, y=1.08); M("shovel1", 3.15, 51.8, 270, y=1.35); M("lampcord1", 0.4, 50.4, 0, y=2.0); M("window1", -3.45, 53.4, 90, y=1.5, loose=True)
    # ---- 03
    k.into("03"); P("start", [(-1.7, 57.6, 0), (-3.2, 57.9, 0), (0.0, 58.1, 0), (-1.6, 59.4, 0)]); k.spot("exit", 5.0, 84.6, 0); P("item", [(3.6, 60.6, 300), (-7.2, 82.8, 150), (-2.6, 83.4, 180), (4.4, 66.0, 270)])
    P("foe", [(-9.8, 60.5, 90), (-9.8, 65.25, 90), (-9.8, 70.0, 90), (-9.8, 74.75, 90), (-9.8, 79.5, 90), (9.6, 60.0, 270), (4.0, 81.0, 200), (0.0, 78.0, 200)]); A("high", [(-9, 6, 60), (-9, 7, 70), (-9, 6, 80), (0, 9, 62), (0, 9, 78), (9, 8, 60), (9, 8.5, 72), (4, 9, 70)])
    for i, z in enumerate(sky.WIN3):
        k.spot("boards%d" % (i + 1), -10.3, z, 270); M("frame%d" % (i + 1), -12.0, z, 90, y=1.0); k.spot("climb%d" % (i + 1), -11.0, z, 90, loose=True); M("outside%d" % (i + 1), -14.6, z, 90, y=float(sky.out3(-14.6)))
        M("outside%d" % (i + 6), -19.0 - i % 2, z + 1.5, 90, y=float(sky.out3(-19.0 - i % 2))); M("far%d" % (i + 1), -36.0, z + (i - 2) * 1.6, 90, y=float(sky.out3(-36.0)))
    k.spot("lift1", 11.1, 60.0, 270, y=0.6); P("bellhop", [(9.6, 58.4, 280), (9.6, 61.6, 280), (9.4, 64.4, 260)]); M("bell1", -5.6, 81.1, 180, y=1.16); k.spot("desk1", -5.6, 82.9, 180); M("chandelier1", 0, 70, 0, y=9.4); k.spots("stair", [(9.0, 64.0, 0)]); P("gallery", [(10.2, 84.0, 200), (0.0, 84.4, 180), (-9.0, 84.4, 160)], y=4.4); M("pick", 0.0, 85.6, 180, y=5.5)
    # ---- 04
    k.into("04"); P("start", [(-1.0, 89.4, 0), (1.2, 89.4, 0), (-2.8, 90.2, 0), (3.0, 90.2, 0)]); k.spot("exit", 7.7, 166.0, 90); P("item", [(-7.2, 92.0, 60), (6.8, 109.0, 270), (-7.0, 130.0, 90), (6.4, 150.6, 270)])
    P("horde", [(x, z, 180) for z in (173.6, 170.2, 166.8) for x in (-4.8, -1.6, 1.6, 4.8)]); P("foe", [(-6.8, 116.0, 150), (6.8, 119.0, 210), (-6.9, 137.4, 150), (6.9, 134.0, 210), (-7.0, 154.0, 160), (6.9, 157.4, 200), (-3.0, 162.0, 180), (3.0, 162.0, 180)]); A("high", [(-7, 7, 105), (7, 8, 112), (-7, 9, 122), (7, 7, 132), (-7, 8, 142), (7, 9, 150), (-4, 10, 160), (4, 10, 160)])
    P("way", [(0, 100, 180), (0, 114, 180), (0, 128, 180), (0, 142, 180), (0, 156, 180), (0, 168, 180)]); [(M("horn%d" % (i + 1), x, z - 2.0, 180, y=1.35), k.spot("hearse%d" % (i + 1), x, z, 180, loose=True)) for i, (x, z) in enumerate(sky.HEARSES)]
    P("barrel", sky.BARRELS); M("piano1", 0.6, 126.0, 180, y=9.6); k.spot("drop1", 0.6, 126.0, 180); [M("window%d" % (i + 1), x, z, 90 if x < 0 else 270, y=y, loose=True) for i, (x, y, z) in enumerate(sky.WINDOWS4)]; P("climb", [(x * 0.92, z, 90 if x < 0 else 270) for x, y, z in sky.WINDOWS4], y=0.0)
    P("tap", [(-8.15, 148.9, 120), (8.15, 132.0, 240), (-8.15, 127.5, 120), (8.15, 104.9, 240)], y=2.66); P("grave", [(x + 0.5 * (i % 2), z, 180) for i, z in enumerate((112.0, 128.4, 147.8, 162.0)) for x in (-7.9, -4.6, -1.4, 1.4, 4.6, 7.9)]); P("cover", [(x, z - 1.7, 0) for x, z, _ in sky.COVER4]); M("pick", -8.2, 170.6, 120, y=1.5)
    # ---- 05
    k.into("05"); P("start", [(10.7, 165.3, 90), (10.7, 166.9, 90), (12.1, 165.6, 90), (12.1, 167.2, 90)]); k.spot("exit", 22.3, 170.0, 90); P("item", [(10.4, 168.6, 90), (21.9, 164.6, 270), (15.0, 167.2, 90), (22.5, 167.4, 270)])
    P("foe", [(20.8, 166.0, 270), (20.8, 168.0, 270), (18.6, 165.8, 270), (18.6, 167.8, 270), (16.6, 165.8, 270), (16.6, 168.0, 270), (22.4, 168.8, 260), (14.4, 168.6, 90)]); A("high", [(20.5, 2.5, 165.4), (20.5, 2.5, 169.5), (17.5, 2.6, 165.4), (17.5, 2.6, 169.6), (14.5, 2.6, 165.4), (14.5, 2.6, 169.4), (12, 2.6, 165.4), (12, 2.6, 169.4)])
    P("split", [(20.4, 165.8, 270), (20.4, 169.2, 270)]); [M("dryer%d" % (i + 1), x, 164.25, 0, y=1.25) for i, x in enumerate(sky.DRYERS)]; [M("mirror%d" % (i + 1), x, 172.45, 180, y=1.05) for i, x in enumerate(sky.MIRRORS)]; [k.spot("chair%d" % (i + 1), x, 170.9, 0, loose=True) for i, x in enumerate(sky.MIRRORS)]; P("mirrored", [(20.4, 179.2, 270), (20.4, 175.8, 270), (16.0, 177.0, 180)], y=0.6); M("scissors1", 13.2, 172.2, 180, y=1.05)
    # ---- 06
    k.into("06"); P("start", [(25.4, 169.2, 90), (25.4, 171.0, 90), (26.8, 168.4, 90), (26.8, 171.8, 90)]); k.spot("exit", 44.0, 192.5, 0); P("item", [(26.0, 176.0, 90), (44.0, 146.4, 0), (61.6, 168.0, 270), (52.6, 190.6, 200)])
    k.spot("boss", 44, 170, 270); k.spot("stage", 44, 168, 270); R("orbit", 10, (44, 168), 12.0, None, 18, 15.6); P("cover", sky.behind(sky.COVER6, (44, 168), 1.75)); R("foe", 8, (44, 168), 15.4, None, 22.5, 20.0); R("high", 8, (44, 168), 11, 8.0, 0, 15, 2.5)
    for i, (x, z, yaw) in enumerate(sky.SHOPS):
        s, c = math.sin(math.radians(yaw)), math.cos(math.radians(yaw)); M("pane%d" % (i + 1), x, z, yaw, y=0.35); [M("shop%d" % (3 * i + j + 1), x - s * 0.75 + c * o, z - c * 0.75 - s * o, yaw, y=0.36, loose=True) for j, o in enumerate((-1.7, 0.0, 1.7))]
    k.spot("guitar1", 44.0, 187.4, 180, loose=True, y=2.4); R("slide", 6, (44, 168), 14.0, None, 0, 19.0); M("pick", 46.6, 141.0, 0, y=1.2, loose=True)
    # ---- 07
    k.into("07"); P("start", [(43.2, 196.0, 0), (44.8, 196.0, 0), (43.2, 197.6, 0), (44.8, 197.6, 0)]); k.spot("exit", 44.0, 232.0, 0); P("item", [(44.0, 200.4, 0), (42.9, 212.0, 0), (45.1, 222.0, 0), (43.0, 229.6, 0)]); P("foe", [(44.0 + (0.9 if i % 2 else -0.9), 205.0 + 3.4 * i, 180) for i in range(8)]); A("high", [(44.0 + (0.9 if i % 2 else -0.9), 2.6, 204.0 + 3.5 * i, 180) for i in range(8)])
    for i, z in enumerate(sky.PIPES):
        k.spot("climb%d" % (i + 1), 42.3 if i % 2 == 0 else 45.7, z, 90 if i % 2 == 0 else 270); k.spot("back%d" % (i + 1), 40.7 if i % 2 == 0 else 47.3, z, 90 if i % 2 == 0 else 270)
    M("ladder1", 44.0, 234.3, 180, y=1.4, loose=True); M("lid1", 44.0, 232.0, 180, y=3.6)
    # ---- 08
    k.into("08"); x, z = VAN; P("start", [(x - 0.5, z + 0.05, 0), (x + 0.6, z + 0.05, 0), (x - 0.55, z - 1.3, 0), (x + 0.45, z - 1.7, 0)]); k.spot("exit", x, z - 0.8, 0); M("van", x, z, 0, y=0.0, loose=True); M("wheel", x - 0.5, z + 0.62, 0, y=1.08, loose=True); M("wiper", x - 0.06, z + 0.66, 0, y=1.14, loose=True); k.spot("seat1", x - 0.5, z - 0.05, 0); M("gun1", x + 1.25, z - 1.1, 90, y=1.10, loose=True); k.spot("side1", x + 0.55, z - 1.1, 90)
    M("item1", x - 1.0, z - 1.9, 90, y=0.98, loose=True); M("item2", x + 0.95, z - 2.2, 270, y=0.98, loose=True); M("item3", x - 0.45, z - 2.65, 0, y=0.98, loose=True); M("item4", x + 0.45, z - 2.65, 0, y=0.98, loose=True)
    for i, (a, b, yw) in enumerate([(-6, 8, 0), (6, 8, 0), (-6, 20, 180), (6, 20, 180), (0, 26, 180), (-6, -8, 0), (6, -8, 0), (0, -14, 0)]):
        M("foe%d" % (i + 1), x + a, z + b, yw, y=0.0, loose=True); M("high%d" % (i + 1), x + a * 1.2, z + b, yw, y=4.0 + i % 3, loose=True)
    [M("lane%d" % (i + 1), x + a, z, 0, y=ROAD) for i, a in enumerate((-3.1, 0, 3.1))]; [M("rival%d" % (i + 1), x + a, z + b, 0, y=ROAD) for i, (a, b) in enumerate(((-3.1, 11), (3.1, 11), (-3.1, -14), (3.1, -14), (0, 34), (0, -30)))]; [M("hood%d" % (i + 1), x + a, z + 2.45, 180, y=0.92) for i, a in enumerate((-0.8, 0.0, 0.8))]; [M("blade%d" % (i + 1), x + a, z + 1.72, 180, y=1.12, loose=True) for i, a in enumerate((-0.55, 0.55))]; M("side2", x + 2.0, z - 1.1, 270, y=ROAD); M("far1", x, z + 170, 180, y=ROAD, loose=True); M("gone1", x, z - 60, 180, y=ROAD, loose=True)
    # ---- 09
    k.into("09"); P("start", [(43.0, 302.0, 0), (45.0, 302.0, 0), (42.6, 303.8, 0), (45.4, 303.8, 0)]); k.spot("exit", 44.0, 332.6, 0); P("item", [(37.4, 305.6, 40), (50.6, 309.6, 300), (37.6, 318.4, 90), (51.0, 322.4, 270)])
    P("foe", [(38.6, 314.0, 160), (49.4, 314.6, 200), (41.0, 320.4, 170), (47.2, 320.8, 190), (37.4, 325.2, 160), (50.8, 326.4, 200), (42.2, 326.2, 180), (46.0, 326.6, 180)]); A("high", [(33, 6, 306), (55, 7, 306), (33, 8, 316), (55, 6, 316), (34, 7, 326), (54, 8, 326), (40, 8.5, 330), (48, 8.5, 330)])
    P("queue", [(x, z - 6.6 * (x > 44 and z == 313.2), 90 if x < 44 else 270) for z in (304.4, 308.8, 313.2, 317.6, 322.0) for x in (32.6, 55.4)]); P("deadhead", [(35.0, 322.6, 160), (53.0, 317.0, 200), (39.6, 317.0, 170)]); k.spot("turnstile1", 44.0, 329.6, 180, loose=True); M("ticket1", 36.4, 327.7, 180, y=1.15); k.spot("bench1", 36.4, 326.4, 0); M("bell1", 53.2, 328.4, 200, y=3.5); P("grave", [(38.2, 316.0), (50.0, 312.0), (36.6, 321.4), (51.2, 320.6), (41.4, 325.0), (47.4, 326.8), (39.4, 311.4), (49.0, 324.2)]); M("hook1", 54.6, 312.0, 270, y=2.1); M("organ1", 56.0, 312.0, 270, y=1.0); P("cover", [(40.2, 307.6, 0), (47.8, 307.0, 0), (43.6, 313.0, 0), (39.8, 323.4, 0), (48.6, 318.0, 0), (45.4, 323.4, 0)]); M("pick", 56.3, 332.6, 250, y=1.4)
    # ---- 10
    k.into("10"); c = C10; P("start", [(42.6, 338.6, 0), (45.4, 338.6, 0), (41.2, 340.2, 0), (46.8, 340.2, 0)]); k.spot("exit", 44, 411.0, 0); P("item", [(20.0, 352.0), (68.0, 352.0), (14.0, 390.0), (74.0, 390.0)]); R("foe", 8, c, 27, None, 22.5); R("high", 8, c, 24, 12, 0, None, 4); k.spot("boss", 44, 386, 180); k.spot("stage", *c, 180); R("orbit", 10, c, 30, None, 18); P("cover", sky.behind(sky.COVER10, C10, 2.0))
    R("loop", 8, c, 20, None, 0); [M("ring%d" % (i + 1), c[0] + a, c[1] + b, 180, y=h) for i, (a, b, h) in enumerate(((-20, 6, 4.5), (-10, 13, 7), (0, 16, 8.5), (10, 13, 7), (20, 6, 4.5)))]; R("strike", 12, c, 35, None, 15); R("wave", 24, c, 48, 10.0, 0); [M("tower%d" % (i + 1), x, z, yaw, y=0.0) for i, (x, z, yaw) in enumerate(sky.TOWERS)]; M("stage1", 44.0, 419.0, 180, y=1.4, loose=True); M("ear1", *sky.EAR, y=sky.EAR3[1], loose=True); R("spit", 6, c, 14, None, 30); M("organ1", 68.6, 407.6, 218, y=1.4); [k.spot("grave%d" % (8 * j + i + 1), c[0] + q * math.sin(math.radians(45 * i + 15 * j)), c[1] + q * math.cos(math.radians(45 * i + 15 * j)), (45 * i + 15 * j + 180) % 360, loose=True) for j, q in enumerate((18.0, 24.0, 30.0)) for i in range(8)]
    # ---- 11
    k.into("11"); P("start", [(136.0, 302.2, 0), (138.0, 302.2, 0), (135.4, 303.8, 0), (138.6, 303.8, 0)]); k.spot("exit", 137.0, 337.4, 0, y=2.0); P("item", [(132.6, 305.6, 60), (141.4, 305.6, 300), (133.0, 328.0, 90), (141.0, 328.0, 270)], y=2.0)
    P("foe", [(134.0, 309.4, 180), (140.0, 309.4, 180), (135.6, 312.6, 180), (138.4, 312.6, 180), (134.4, 323.2, 180), (139.6, 323.2, 180), (133.4, 331.0, 180), (140.6, 331.0, 180)], y=2.0); A("high", [(134, 5, 306), (140, 5, 306), (133.8, 5.5, 312), (140.2, 5.5, 312), (134.6, 6, 324), (139.4, 6, 324), (134, 6, 332), (140, 6, 332)])
    M("tail1", 137.0, 310.0, 180, y=1.2); P("pull", [(136.2, 307.6, 0), (137.8, 307.6, 0)]); [M("way%d" % (i + 1), x, z, 180, y=y) for i, (x, y, z) in enumerate(((137.0, 1.2, 310), (137.4, 2.2, 316), (136.6, 3.4, 322), (137.4, 3.6, 328), (137.0, 3.4, 334), (137.0, 3.6, 341), (137.0, 6.0, 356)))]
    [M("bone%d" % (i + 1), x, 326.6, 180, y=3.1) for i, x in enumerate((134.9, 137.0, 139.1))]; P("strikebone", [(137.0, 325.0, 0)], y=2.0) if False else k.spot("bench1", 137.0, 325.0, 0, y=2.0); M("drum1", 137.0, 300.3, 0, y=3.4); k.spot("bones1", 137.0, 326.6, 180, y=2.0, loose=True); M("hole2", 137.0, 313.9, 180, y=1.1, loose=True); M("doug1", 146.0, 402.0, 200, y=sky.DEEP11, loose=True); M("hole1", 148.0, 404.0, 200, y=sky.DEEP11, loose=True); M("sun1", 137.0, 480.0, 180, y=14.0, loose=True); R("crowd", 8, (137, 405), 48, sky.DEEP11 + 10, 22.5); M("pick", 131.6, 334.6, 100, y=2.9)


ALSO = {"01": dict(van="van1", sign="sign1", hand1="thumb1"), "02": dict(door1="guard1", musicbox="radio1", shovel="shovel1", dance="item4"), "03": dict(boardpile1="item2", boardpile2="item4", bell="bell1", ring1="bellhop1", ring2="bellhop3"),
        "04": dict(pianofall1="drop1", **{"dancer%d" % i: "tap%d" % i for i in (1, 2, 3, 4)}, **{"lane%d" % i: "way%d" % i for i in range(1, 7)}), "05": dict(bride1="split1", bride2="split2"), "06": dict(rink="stage", rinkedge="slide1", gift="guitar1", **{"crowd%d" % (i + 1): "shop%d" % (3 * i + 2) for i in range(10)}),
        "07": {"chop%d" % (i + 1): "foe%d" % (i + 1) for i in range(6)}, "08": dict(seat="seat1", door="gun1", far="far1", gone="gone1"), "09": dict(turnstile="turnstile1", tollbell="bell1", organ="organ1", hook="hook1", ticket="ticket1", **{"pitcher%d" % i: "deadhead%d" % i for i in (1, 2, 3)}),
        "10": {**{"ringrow%d" % i: "ring%d" % i for i in range(1, 6)}, **{"seat%d" % i: "wave%d" % i for i in range(1, 25)}}, "11": dict(tail="hole2", bones="bones1", drum="drum1", out="hole1", grave="hole1")}


def also(k):
    """The names the behavior lane asked for: the same places once more."""
    for key, names in ALSO.items():
        q = k.rooms[key].marks
        for new, old in names.items():
            q[new] = dict(q[old], loose=True)


def assemble(k):
    marks(k); also(k); sky.build(k); dress.build(k)


def views(k):
    v = k.view
    v("01-a", "01", (-1.4, 1.7, 8.2), (1.4, 4.0, 40), 90); v("01-b", "01", (2.0, 1.7, 36), (-3, 2.2, 4), 90); v("01-c", "01", (-1, 1.5, 15), (8, 1.4, 20), 80)
    v("02-a", "02", (1.6, 1.6, 47.0), (-1.4, 1.3, 55), 95); v("02-b", "02", (-1.9, 1.6, 54.6), (2.4, 1.3, 48), 95)
    v("03-a", "03", (4.5, 1.7, 57.4), (-7, 4.6, 77), 95); v("03-b", "03", (4.0, 5.9, 84.4), (-8, 2.4, 64), 95); v("03-c", "03", (-4.6, 1.5, 70), (-12, 3.6, 70.6), 90)
    v("04-a", "04", (0.6, 1.7, 88.4), (-0.4, 4.6, 130), 90); v("04-b", "04", (-1.0, 1.7, 160), (0.5, 4.2, 110), 90); v("04-c", "04", (-3.4, 1.6, 118), (7, 3.4, 134), 90)
    v("05-a", "05", (10.4, 1.6, 164.8), (21, 1.3, 170.6), 95); v("05-b", "05", (22.4, 1.6, 168.6), (13, 1.3, 170), 95)
    v("06-a", "06", (25.6, 1.7, 168), (52, 4.0, 176), 95); v("06-b", "06", (56, 1.7, 187), (34, 5.0, 150), 95); v("06-c", "06", (42, 1.6, 178), (47, 12, 190), 90); v("06-e", "06", (30, 2.2, 176), (25, 0.0, 182), 90); v("06-d", "06", (50.6, 1.5, 186.6), (54.6, 2.4, 194), 85)
    v("07-a", "07", (44, 1.6, 195.6), (44, 1.5, 225), 85); v("07-b", "07", (44.6, 1.6, 226), (43.4, 1.7, 202), 85)
    x, z = VAN; v("08-a", "08", (x - 0.45, 1.42, z - 0.45), (x + 0.3, 1.15, z + 30), 95); v("08-b", "08", (x - 0.3, 1.45, z - 1.5), (x + 12, 1.1, z + 3), 95); v("08-c", "08", (x - 0.5, 1.5, z - 0.6), (x + 0.2, 1.1, z - 30), 90)
    v("09-a", "09", (43.4, 1.7, 301.2), (45, 7.0, 330), 95); v("09-b", "09", (46, 1.7, 329), (40, 2.6, 304), 95); v("09-c", "09", (42, 1.6, 318), (55, 2.6, 312), 90)
    v("10-a", "10", (43, 1.7, 337.4), (45, 11, 390), 95); v("10-b", "10", (62, 1.7, 398), (30, 9, 350), 95); v("10-c", "10", (44, 1.7, 372), (76, 13, 392), 95)
    v("11-a", "11", (136.4, 1.7, 301.6), (137.2, 3.6, 330), 90); v("11-b", "11", (136.4, 3.35, 337.6), (138, -8.0, 372), 95); v("11-c", "11", (138.6, 3.3, 331), (136, 3.2, 304), 90)


def make(k):
    plan(k); paint.materials(k, sky.LOOKS)


night.teach(K)
if __name__ == "__main__":
    pk.run(K, make, assemble, views)

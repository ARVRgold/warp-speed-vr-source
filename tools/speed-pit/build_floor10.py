#!/usr/bin/env python3
"""Floor 10 of THE PIT.
    /home/you/ashfall/campaign/speed/pit/floors/bake.sh build_floor10.py [--plan | --fast | --only=04 | --install]
_kit: open rooms, light, stand-ins, water. _paint: surfaces and pictures. _garage: the big place all rooms lie in. _things: what lies about.
_dress: small stories. This file: floors, ways and marks. x east, z north, y up; heights are measured from the level where you come in."""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_floor10_kit as home  # noqa: E402
import pitkit as pk  # noqa: E402
import pitkit_run as pr  # noqa: E402
import build_floor10_paint as paint  # noqa: E402
import build_floor10_garage as big  # noqa: E402
import build_floor10_things as th  # noqa: E402
import build_floor10_dress as dress  # noqa: E402
import build_floor10_home as hm  # noqa: E402
import build_floor9_parts as pt  # noqa: E402
from build_floor10_home import TABLE  # noqa: E402
from build_floor10_things import CREAM, FIVE, GOLD, GRAB, MINT, ORANGE, PINK, RED, SKYB, UP3, VIOLET, WEAK, fan  # noqa: E402,F401
from pitkit import frame, mf, octa, rect, rgb, rod, unit  # noqa: E402,F401

K = home.Home("home-sweet-home", "HOME SWEET HOME", __file__); K.cover = "menu"; K.tri_budget = 600000; K.room_tris = 9000
Y = {"01": 0.0, "01b": 0.0, "02": 0.0, "03": 6.0, "04": 6.0, "05": 6.0, "06": 1.0, "07": 1.0, "08": 1.0, "09": 27.5, "10": 27.5, "11": 27.5, "11b": 0.0}
BOX = {"01": (40, 14, 49, 23), "01b": (-20, 14, 20, 54), "02": (-22, 54.5, 22, 114.5), "03": (-62.5, 93, -22.5, 107), "04": (-93, 80, -63, 120), "05": (-93.5, 120.5, -80.5, 200.5), "06": (-109, 201, -65, 245), "07": (-91.5, 245.5, -82.5, 261.5), "08": (-117, 262, -57, 322),
       "09": (-56.5, 272, 13.5, 322), "10": (14, 232, 104, 322), "11": (14, 132, 104, 222), "11b": (40, 78, 49, 99)}
MID = {q: ((b[0] + b[2]) / 2, (b[1] + b[3]) / 2) for q, b in BOX.items()}
SPOT = {"01b": (0, 0, -70), "02": (0, 0.7, 30), "03": (-112, 22, -70), "04": (-226, 62, -112), "05": (-245.5, 62, 6), "08": (-87, 16, 222), "09": (-20, 42, 226), "10": (62, 42, 207), "11": (62, 42, 207)}      # where in the big place a room lies
NEAR = {"01b": 34, "02": 44, "03": 32, "04": 30, "05": 46, "08": 48, "09": 60, "10": 74, "11": 74}
WARM, BLUE = "#ffb058", "#3f74ff"


def sun(key, warm=1.0, blue=0.45, sky=("#7a5a8a", "#5a4a9a", "#5a3a4a"), p=(0.30, 0.26, 0.16), tilt=(0, 0, 0)):
    """Light of an open room: the bulb and the window as they stand from there."""
    c = np.array(SPOT[key], float); K.sun_of[key] = home.Light((big.BULB - c + np.array(tilt, float), WARM, warm), (big.WIN - c, BLUE, blue) if blue else None, sky, p)


def plan(k):
    A = k.air
    A("01", "PLUG IN", BOX["01"], 0, -0.4, 3.4, "#ffb45a", ("#6a5ac0", 0.30), "the band is home")
    A("01b", "PLUG IN", BOX["01b"], 0, -0.4, 22, "#ffb45a", ("#5a58b8", 0.30), "a radio as big as a church")
    A("02", "PEDAL TOWN", BOX["02"], 0, -0.4, 20, "#ffa0d0", ("#7a4ab0", 0.32), "four pedals, four worlds")
    A("03", "CABLE CAR", BOX["03"], 6, -0.8, 12, "#ffd06a", ("#7a5ac0", 0.34), "a cable over a cheese desert")
    A("04", "FISH TANK", BOX["04"], 6, -21.0, 7, "#7af0f0", ("#4a8ac0", 0.40), "a sea with a filter")
    A("05", "THE SHELF", BOX["05"], 6, -0.4, 16, "#ffd08a", ("#4a9aa8", 0.32), "what nine floors gave")
    k.hall("06", "MOUSE TRAP", pk.ngon(*MID["06"], 22 / math.cos(math.pi / 16), 16, 11.25), 20, 1, wall=("felt", "#7a3a8a"), floor=("boards10", "#c88a5a"), ceil=("felt", "#5a2f78"), light="#ffa04a", level=0.55, amb=("#7a4ab0", 0.30), step=2.2, hero="springs like towers")
    k.hall("07", "TEN O'CLOCK", rect(*BOX["07"]), 6, 1, wall=("wool10", "#3a5a9a"), floor=("wood10", "#6a5a9a"), ceil=("wood10", "#3a3a78"), light="#8affc0", level=0.22, amb=("#3a5aa8", 0.22), step=1.4, hero="only what shoots gives light")
    A("08", "DRUM KIT MOUNTAINS", BOX["08"], 1, -0.4, 48, "#ffb06a", ("#4a5ac0", 0.32), "mountains that ring")
    A("09", "EVERYBODY", BOX["09"], 27.5, -0.4, 30, "#ffc47a", ("#7a5ac8", 0.34), "everybody")
    A("10", "THE OFF SWITCH", BOX["10"], 27.5, -0.4, 50, "#ffc08a", ("#5a7ac0", 0.36), "a small friendly box")
    A("11", "LOUD", BOX["11"], 27.5, -0.4, 50, "#8ab0ff", ("#4a4ab0", 0.36), "five cables")
    A("11b", "LOUD", BOX["11b"], 0, -0.4, 4.6, "#ffd8a0", ("#c89ac8", 0.44), "home")
    k.nodoor |= {("01", "01b"), ("10", "11"), ("11", "11b")}; k.skies()
    D = lambda a, b, x, z, yaw, y, kind="door_tin", w=2.4, h=2.6: (k.door(a, b, x, z, yaw, w, h, kind, y=y))                                              # noqa: E731
    D("01b", "02", 0, 54.25, 0, 0); D("02", "03", -22.25, 100, 270, 6); D("03", "04", -62.75, 100, 270, 6); D("04", "05", -87, 120.25, 0, 6); D("05", "06", -87, 200.75, 0, 6); D("06", "07", -87, 245.25, 0, 1); D("07", "08", -87, 261.75, 0, 1); D("08", "09", -56.75, 310, 90, 27.5); D("09", "10", 13.75, 300, 90, 27.5)
    for q in k.real:
        k.part("s" + q, q)
    k.part("s01t", "01"); k.part("s11bt", "11b")
    for q in ("a", "b", "c", "d1", "d2"):
        k.part("s03" + q, "03")
    for q in (1, 2, 3):
        k.part("s10g%d" % q, "10", alt=True)
    for q in range(1, 9):
        k.part("s10l%d" % q, "10")
    for q in (1, 2):
        k.part("s11g%d" % q, "11", alt=True)
    for q in range(1, 6):
        k.part("s11l%d" % q, "11")
    for q in ("01", "01b", "02", "05", "07", "08", "09", "11", "11b") + (("06", "10") if k.pieces else ()):
        k.show_standins and k.part("s%sx" % q, q)
    k.strip = {"03": 60.0}; k.round = {}
    sun("01b", 1.0, 0.5, tilt=(60, -30, -60)); sun("02", 0.95, 0.4, tilt=(50, 0, -40)); sun("03", 1.0, 0.5, tilt=(0, 0, 0)); sun("04", 0.8, 0.3, ("#5ac0d0", "#3a9ab8", "#c85a90"), (0.34, 0.26, 0.16)); sun("05", 1.05, 0.5); sun("08", 1.0, 0.45); sun("09", 0.95, 0.6); sun("10", 1.0, 0.45); sun("11", 0.10, 0.65, ("#4a4a98", "#3a4ab0", "#2a3a68"), (0.34, 0.34, 0.2))
    k.sun_of["11b"] = home.Light((np.array([0.38, 0.42, -1.0]), "#ffb878", 1.15), None, ("#8ab0f0", "#ffc8b8", "#c89a88"), (0.42, 0.42, 0.26)); k.sun_of["01"] = home.DARK


# =============================================================================================== pieces
def slab(k, x0, z0, x1, z1, y, t=0.5, top=("boards10", "#d8925a"), side=("wood10", "#8a5a4a"), step=2.4, name="wood floor", under=False, solid=True):
    k.mass(x0, y - t, z0, x1, y, z1, side, top, side, solid, name, step, under=under)


def gates(k, key):
    """This room's half of its doors."""
    r = k.rooms[key]
    for d in k.doors:
        if d["id"] and key in (d["a"], d["b"]):
            out = key == d["a"]; ride = key == "03" and ("s03d1" if d["at"][0] > -42 else "s03d2")   # 0.5.5: the frame rides away with the dock it stands on
            if ride:
                k.far(ride)
            with k.here(d["at"][0], d["at"][2], d["yaw"] + (180 if out else 0), d["at"][1] - (0.0 if ride else r.y)):
                th.gate(k, d["w"], d["h"], out, dots={"01b": (3, 5), "02": (2, 4), "03": (6, 1), "04": (5, 2)}.get(key, (4, 3))); hasattr(r, "walls") or k.mass(-d["w"] / 2 - 0.9, -0.5, 0.0, d["w"] / 2 + 0.9, 0, 0.5, ("wood10", "#8a5a4a"), ("wood10", "#f0b070"), solid=True, name="wood threshold", step=2.0)
            if ride:
                k.into(key)


def view(k, key):
    x, z = MID[key]; b = BOX[key]; V = big.View(SPOT[key], (x, Y[key], z), NEAR[key]); V.eyes = (np.array([b[0] - 12, Y[key] - 22.0, b[1] - 12]), np.array([b[2] + 12, Y[key] + 40.0, b[3] + 12])); return V      # 12 m more: the eyes in the next room, by the open door


def hole(key, grow=0.0):
    """A room's box in the coordinates of the big place."""
    b = BOX[key]; c, m = SPOT[key], MID[key]; return (b[0] - m[0] + c[0] - grow, b[1] - m[1] + c[2] - grow, b[2] - m[0] + c[0] + grow, b[3] - m[1] + c[2] + grow)


def ring8(k, c, rad, y, alt=5.0, rz=None):
    k.ring("high", 8, c, rad, y, 12, rz=rz, alt=alt)


# =============================================================================================== 01 the garage at its true size (also 11b)
def small(k, key, cx, cz, day):
    """9 x 9 x 3.4 m, middle of its floor at (cx, cz). Everything a giant's eye saw stands here at the same place."""
    x0, x1, z0, z1 = cx - 4.5, cx + 4.5, cz - 4.5, cz + 4.5; H = 3.4; B = ("planks", "#e8a06a" if not day else "#ffc890"); T = ("planks", "#58c8bc"); V = ("planks", "#8a70d8")
    slab(k, x0, z0, x1, z1, 0, 0.3, ("planks", "#c8885a"), step=0.9)
    k.mass(x0 - 0.2, 0, z1, x1 + 0.2, H, z1 + 0.2, B, solid=True, name="wood wall", step=0.9); k.mass(x0 - 0.2, 0, z0, x0, H, z1, T, solid=True, name="wood wall", step=0.9)
    for a, b, c, d in ((z0, cz - 2.0, 0, H), (cz + 0.72, z1, 0, H), (cz - 2.0, cz + 0.72, 0, 0.93), (cz - 2.0, cz + 0.72, 2.46, H)):
        k.mass(x1, c, a, x1 + 0.2, d, b, V, solid=True, name="wood wall", step=0.9)
    k.mass(x0 - 0.2, H, z0 - 0.2, x1 + 0.2, H + 0.12, z1 + 0.2, ("planks", "#7a5a9a"), bottom=("planks", "#9a78b8"), solid=True, name="wood ceiling", step=0.9)
    for a, b in ((x0, cx - 3.4), (cx + 3.4, x1)):
        k.mass(a, 0, z0 - 0.2, b, H, z0, V, solid=True, name="wood wall", step=0.9)
    k.mass(cx - 3.4, 2.68, z0 - 0.2, cx + 3.4, H, z0, V, solid=True, name="wood wall", step=0.9, under=True)
    if not day:                                                              # the door is down
        k.mass(cx - 3.4, 0, z0 - 0.14, cx + 3.4, 2.7, z0 - 0.02, ("tin", "#4a68d0"), solid=True, name="metal door", step=1.3)
    else:                                                                    # it is up under the ceiling
        for i in range(5):
            k.mass(cx - 3.4, 2.92, z0 + 0.1 + i * 0.536, cx + 3.4, 2.98, z0 + 0.62 + i * 0.536, ("tin", ("#5a78e0", "#4a68d0")[i % 2]), solid=False, step=1.3, under=True)
    M = lambda x, z: (cx + x, cz + z)                                                                                                                   # noqa: E731
    k.mass(cx - 1.18, 0, cz - 0.607, cx + 1.18, 0.02, cz + 1.143, ("rug10", "#ff5aa8"), ("rug10", "#ff5aa8"), solid=False, step=0.8); P = hm.Near(k); P.M = P.M @ pk.translate(cx, 0, cz); mine = ("rug", "kit", "mike", "keys", "guitars", "trophies", "pedals" if day else "", "bike" if day else "", "carton" if day else "")
    with k.here():
        k.M = k.M if k.M is not None else np.eye(4); hm.room(P, lambda n: n not in mine, day, True)
    for w, h, d, x, z, n in ((0.27, 0.06, 3.4, -4.36, 0.1, "wood shelf"), (1.0, 0.6, 2.5, -3.95, 0.46, "cloth sofa"), (0.24, 0.9, 2.5, -4.37, 0.46, "cloth sofa"), (0.8, 1.2, 1.2, -4.04, -2.0, "wood tank"), (1.64, 0.76, 1.64, *TABLE, "wood table"), (1.46, 0.76, 0.96, big.AMP[0], big.AMP[2], "wood amp"), (1.2, 1.3, 1.1, 3.80, -3.45, "wood case"), (0.85, 1.4, 1.1, -3.86, -3.50, "wood case"), (0.45, 1.2, 0.45, 4.0, 3.35, "wood plant"), (0.3, 0.7, 1.4, 4.30, -0.8, "metal radiator")) + (() if day else ((0.8, 0.5, 0.7, 2.68, -3.80, "wood carton"), (1.7, 0.9, 0.3, -2.55, -4.2, "metal bicycle"))):
        k.block((*(lambda q: (q[0], h / 2 if n != "wood shelf" else 1.09, q[1]))(M(x, z)),), (w, h, d), n)
    k.airs("trophy", [(cx - 4.375, 1.109, cz + z, 90) for z in np.linspace(-1.286, 1.536, 9)]); x, z = M(1.107, 4.48); k.airs("switch", [(x, 0.911, z, 180)])
    # the window: the street in the rain, or the morning; light
    if day:                                                                  # the same window, the same street, eight hours later
        m = _pane(x1 + 0.19, 0.93, cz - 2.0, 2.72, 1.53); m.C[:, :3] = np.float32([rgb(c) for c in ("#ffd0a0", "#ffd0a0", "#90b0ff", "#90b0ff")]); k.B("glow", m); u0, v0, u1, v1 = k.cells_["sun10"]; k.quad("cut", (x1 + 0.12, 0.93 + 0.60, cz - 0.64), (-1, 0, 0), 2.72, 1.20, (0, 1, 0), (u0 + (u1 - u0) * 0.05, v0 + (v1 - v0) * 0.02, u0 + (u1 - u0) * 0.60, v1 - (v1 - v0) * 0.02)); k.quad("cut", (x1 + 0.13, 2.12, cz - 0.1), (-1, 0, 0), 0.9, 0.42, (0, 1, 0), (lambda c: (c[0], c[1], c[2], c[1] + (c[3] - c[1]) * 0.90))(k.cells_["cloud10"]))
    else:
        k.B("fwin", _pane(x1 + 0.12, 0.93, cz - 2.0, 2.72, 1.53), rgb("#ffffff"))
    k.block((x1 + 0.05, 1.7, cz - 0.64), (0.1, 1.6, 2.8), "glass window"); day or k.lamp((x1 - 0.5, 1.7, cz - 0.64), "#5a8aff", 6.0, 6.0)
    x, z = M(*hm.BULB[::2]); k.halo((x, 2.28, z), 0.55, "#ffc878", 0.5); k.lamp((x, 2.16, z), "#ffc070", 15.0 if not day else 7.0, 9.0); k.lamp((cx - 3.3, 0.95, cz - 2.0), "#5ae8f0", 2.4, 4.0); k.lamp((cx - 0.36, 0.5, cz + 3.2), "#ffb04a", 2.0, 3.0); k.halo((cx + 1.107, 1.036, cz + 4.44), 0.16, "#6affa0", 0.6)
    k.far("s%st" % key); P = hm.Near(k); P.M = P.M @ pk.translate(cx, 0, cz); hm.room(P, lambda n: n == "trophies"); k.into(key)


def _card(c, w, h):
    x, y, z = c; P = np.array([(x - w / 2, y - h / 2, z), (x + w / 2, y - h / 2, z), (x + w / 2, y + h / 2, z), (x - w / 2, y + h / 2, z)]); return P, np.array([[0, 2, 1], [0, 3, 2]]), np.tile([0, 0, -1.0], (4, 1)), np.array([(0, 0), (w * 6, 0), (w * 6, h * 6), (0, h * 6)])


def _pane(x, y, z, w, h):
    """The window picture is 152 m wide and 86 m high on its sheet."""
    P = np.array([(x, y, z), (x, y, z + w), (x, y + h, z + w), (x, y + h, z)], float); return mf.Mesh(P, np.array([[0, 1, 2], [0, 2, 3]]), np.tile([-1.0, 0, 0], (4, 1)), np.array([(152, 0), (0, 0), (0, 86), (152, 86)], float))


def r01(k, key):
    cx, cz = MID["01"]; small(k, key, cx, cz, False)
    with k.here(cx, cz):
        k.spots("start", [(-1.5, 0, -3.2, 0), (-0.5, 0, -3.5, 0), (0.5, 0, -3.5, 0), (1.5, 0, -3.2, 0)]); k.spot("exit", 0.0, -1.2, 0); k.spots("item", [(-2.2, 0, -3.6, 30), (1.9, 0, -2.7, 330), (2.9, 0, -2.2, 300), (-1.1, 0, -1.7, 20)])
        k.spots("foe", [(-0.9, 0, -0.4, 180), (0.9, 0, -0.5, 180), (1.7, 0, 1.7, 180), (2.6, 0, 0.6, 200), (-2.3, 0, 0.1, 160), (2.3, 0, -1.2, 230), (0.2, 0, 2.2, 180), (-1.4, 0, 1.9, 170)]); k.airs("high", [(3 * math.sin(a), 2.5, 3 * math.cos(a), (math.degrees(a) + 180) % 360) for a in np.arange(8) * math.pi / 4 + 0.2])
        k.mark("band1", -2.6, 3.95, 180, y=0.0, loose=True); k.mark("band2", -0.1, 2.75, 185, y=0.0, loose=True); k.mark("band3", 2.55, 2.55, 215, y=0.0, loose=True); k.mark("band4", 0.6, 1.9, 180, y=0.0, loose=True); k.mark("band5", 3.35, 0.2, 270, y=0.0, loose=True); k.mark("mike1", 0.15, 1.75, 180, y=0.0, loose=True); k.mark("walkie", 1.2, -1.3, 200, y=0.02, loose=True); k.airs("lamp", [(0.64, 2.28, 0.86, 0)]); k.airs("outside", [(6.5, 1.6, -0.6, 270)])
        k.stand("drumkit", -2.6, 0, 3.3, 180, 2.5, 1.9, 1.25, "#e84a5a", solid=False); k.block((-2.6, 0.55, 3.2), (1.9, 1.1, 0.8), "wood drumkit"); k.stand("playbass", -0.75, 0, 3.05, 170, 0.5, 1.3, 0.4, "#4aa8ff", solid=False); k.stand("playguitar", 2.55, 0, 2.55, 215, 0.5, 1.2, 0.4, "#ffb42a", solid=False); k.stand("playkeys", 3.35, 0, 0.2, 270, 1.3, 1.0, 0.5, "#c86aff"); k.stand("micstand", 0.15, 0, 1.75, 180, 0.4, 1.5, 0.4, "#c8c0f0", solid=False)


def r11b(k, key):
    cx, cz = 44.5, 94.5; small(k, key, cx, cz, True); x0, x1 = 40, 49; z0 = 90.0
    slab(k, x0, 78, x1, z0 - 0.2, -0.02, 0.4, ("tiles", "#e8b8a8"), ("tiles", "#a87a98"), 1.6, "stone drive")
    with k.here(cx, cz):
        k.spots("start", [(-1.5, 0, -3.2, 0), (-0.5, 0, -3.5, 0), (0.5, 0, -3.5, 0), (1.5, 0, -3.2, 0)]); k.spot("exit", 2.9, -2.6, 180); k.spots("item", [(-2.4, 0, -3.6, 30), (2.2, 0, -3.3, 330), (3.0, 0, -9.0, 330), (-3.0, 0, -9.0, 30)])
        k.spots("foe", [(-0.9, 0, -0.4, 180), (0.9, 0, -0.5, 180), (1.7, 0, 1.7, 180), (2.6, 0, 0.6, 200), (-2.3, 0, 0.1, 160), (2.3, 0, -1.2, 230), (0.2, 0, 2.2, 180), (-1.4, 0, -7.0, 0)]); k.airs("high", [(3 * math.sin(a), 2.4, 3 * math.cos(a), (math.degrees(a) + 180) % 360) for a in np.arange(8) * math.pi / 4 + 0.2])
        k.mark("drum1", -2.6, 3.85, 180, y=0.0, loose=True); k.mark("bass1", -0.9, 2.2, 180, y=0.0, loose=True); k.mark("guitar1", 2.2, 2.0, 200, y=0.0, loose=True); k.mark("keys1", 2.6, 0.0, 270, y=0.0, loose=True); k.mark("mike1", 0.35, 1.9, 180, y=0.0, loose=True); k.marks("pedal", [(-0.62, 0.12, 180), (0.0, 0.02, 180), (0.62, 0.12, 180)], y=0.0, loose=True)
        k.airs("lamp", [(0.64, 2.28, 0.86, 0)]); k.airs("greet", [(-3.6 + 0.9 * i, -0.02, -17.8 - 0.7 * (i % 2), 0) for i in range(9)]); k.airs("outside", [(6.5, 1.6, -0.6, 270), (0, 1.0, -22, 0), (-9, 1.0, -20, 30), (9, 1.0, -20, 330)]); k.spots("bench", [(-3.0, 0, 0.46, 90)])
        k.stand("drumkit", -2.6, 0, 3.0, 180, 2.5, 1.9, 1.25, "#e84a5a", solid=False); k.block((-2.6, 0.55, 2.9), (1.9, 1.1, 0.8), "wood drumkit"); k.stand("playbass", -0.75, 0, 2.75, 180, 0.5, 1.3, 0.4, "#4aa8ff", solid=False); k.stand("playguitar", 2.3, 0, 2.6, 210, 0.5, 1.2, 0.4, "#ffb42a"); k.stand("playkeys", 3.3, 0, 0.0, 270, 1.3, 1.0, 0.5, "#c86aff"); k.stand("micstand", 0.35, 0, 2.3, 180, 0.4, 1.5, 0.4, "#c8c0f0", solid=False)
        [k.stand("playpedal_" + q, x, 0.02, 0.62, 180, 0.24, 0.2, 0.34, c, solid=False) for q, x, c in (("a", -0.62, "#ff8a2a"), ("b", 0.0, "#4ad06a"), ("c", 0.62, "#a060ff"))]


# =============================================================================================== 01b between the pedals
def r01b(k, key):
    x0, z0, x1, z1 = BOX[key]; slab(k, x0, z0, x1, z1, 0, 0.6, step=2.0); C = MID[key]
    k.spots("start", [(-3, 0, 17.4, 0), (-1, 0, 16.6, 0), (1, 0, 16.6, 0), (3, 0, 17.4, 0)]); k.spot("exit", 0, 51.4, 0); k.spots("item", [(-6.5, 0, 24, 90), (12, 0, 20, 300), (15, 0, 38, 260), (-7, 0, 46, 120)])
    k.spots("foe", [(-4, 0, 40, 180), (4, 0, 41, 180), (10, 0, 44, 200), (-9, 0, 45.5, 160), (14, 0, 33, 240), (0, 0, 46, 180), (7, 0, 34, 190), (-8.0, 0, 41.5, 170)]); ring8(k, C, 15, 7)
    k.stand("walkie", -13.6, 0, 31, 8, 6.8, 4.2, 18.5, "#ffb42a", solid=False)
    with k.here(-13.6, 31, 8):                                               # its body and its aerial
        k.block((0, 2.0, 0.6), (6.6, 4.0, 13.2), "metal walkie"); k.block((-1.9, 1.95, -8.6), (0.8, 0.8, 5.6), "rubber aerial")
    k.mark("walkie1", -13.6, 31, 8, y=0.0, loose=True); k.mark("mouth1", -13.4, 32.4, 90, y=4.6, loose=True); k.airs("outside", [(-40, 8, 34, 90), (40, 8, 34, 270), (0, 14, 90, 180)])
    th.matchbox(k, 6.5, 27.5, 24); th.matchbox(k, -4.0, 35.5, -18, tint="#3a8ae8", stripe="#fff0d0"); th.coin(k, 12.5, 26, n=9, seed=3); th.matchbox(k, 11, 38.6, 80, tint="#3ab07a", stripe="#ff9ac8"); k.spots("cover", [(6.0, 0, 25.0, 0), (-4.4, 0, 33.0, 0), (12.5, 0, 24.4, 0), (8.6, 0, 38.6, 60)])


# =============================================================================================== 02 PEDAL TOWN
def pedal(k, x, z, yaw, w, d, y0, y1, color, flat_=3.4, name="metal pedal"):
    """A pedal: a hill with a smooth slope (front, -z) and a flat upper end, where its stomp switch is."""
    with k.here(x, z, yaw):
        a = d - flat_; k.slope((0, y0, -d / 2), (0, y1, -d / 2 + a), w, ("tin", color), ("tin", color), 0.5); k.mass(-w / 2, 0.0, d / 2 - flat_, w / 2, y1, d / 2, ("tin", color), solid=True, name=name, step=2.0)
        for s in (-1, 1):                                                    # its sides, a wedge
            P = np.array([(s * w / 2, 0, -d / 2), (s * w / 2, 0, -d / 2 + a), (s * w / 2, y1, -d / 2 + a), (s * w / 2, y0, -d / 2)], float); th.skin(k, th.patch([P[0], P[3], P[1], P[2]], 2, 2, [(0, 0), (0, y0), (a, 0), (a, y1)], n=(s, 0, 0)), ("tin", color))
        k.mass(-w / 2, 0, -d / 2 - 0.05, w / 2, y0, -d / 2 + 0.05, ("tin", color), solid=False, step=2.0)


def r02(k, key):
    x0, z0, x1, z1 = BOX[key]; slab(k, x0, z0, x1, z1, 0, 0.7, ("rug10", "#ff5aa8"), ("rug10", "#a83a88"), 2.4, "cloth rug"); C = MID[key]
    P = ((12.5, 72.0, 0, "#ff8a2a", "fuzz"), (-12.5, 74.5, 0, "#3ad08a", "wah"), (13.0, 98.0, 0, "#4a9aff", "echo"), (0.5, 86.5, 0, "#a060ff", "trem"))
    for i, (x, z, yaw, c, n) in enumerate(P):
        w, d = 8.0, 11.0; pedal(k, x, z, yaw, w, d, 0.35, 2.4, c); a = math.radians(yaw)
        with k.here(x, z, yaw, 2.4):
            k.stand("stomp_" + n, 0, 0, 3.7, 180, 1.7, 0.9, 1.7, "#f0e8ff", solid=False); k.mark("stomp%d" % (i + 1), 0, 3.7, 180, y=0.0, loose=True); k.stand("pedallamp", 2.9, 0, 4.7, 180, 1.1, 1.1, 1.1, "#ff5a4a"); k.mark("lamp%d" % (i + 1), 2.9, 4.7, 180, y=0.0, loose=True)
    # the way out: the long pedal one works with the whole foot
    k.slope((-2.5, 0.0, 104.5), (-17.6, 6.0, 104.5 - 4.5), 1, None) if False else None
    k.mass(-22, 0, 95.5, -17.5, 6.0, 104.5, ("tin", "#ffd8a0"), ("tin", "#ffe8c0"), solid=True, name="metal pedal", step=2.0); k.slope((-1.5, 0.0, 100), (-17.5, 6.0, 100), 7.0, ("tin", "#ffe0b0"), ("tin", "#e8a860"), 0.6)
    k.spots("start", [(-3, 0, 57.6, 0), (-1, 0, 56.8, 0), (1, 0, 56.8, 0), (3, 0, 57.6, 0)]); k.spot("exit", -19.6, 100, 270, 6.0); k.spots("item", [(-18, 0, 60, 45), (18.5, 0, 61, 315), (19.2, 0, 86, 270), (-6, 0, 111, 160)])
    k.spots("foe", [(0, 0, 77, 180), (-6, 0, 66, 170), (6, 0, 65, 190), (18.5, 0, 80, 230), (-18.5, 0, 82, 140), (6.5, 0, 106, 180), (-9, 0, 90, 180), (2, 0, 97, 190)]); ring8(k, C, 17, 9, rz=24); k.airs("outside", [(-60, 12, 84, 90), (60, 12, 84, 270), (0, 20, 160, 180)])
    for i, (x, z, c) in enumerate(((-4.5, 70.5, "#5a2f9a"), (6.2, 80.6, "#2a7a9a"), (-7.5, 82.0, "#e8443a"), (7.2, 91.6, "#5a2f9a"), (-5.0, 94.0, "#2a7a9a"), (3.4, 108.6, "#e8443a"))):
        th.knob(k, x, z, r=0.95, h=1.15, color=c, turn=40 * i); k.spot("cover%d" % (i + 1), x, z - 2.1, 0)


# =============================================================================================== 03 CABLE CAR
CAR = (-50.0, -35.0, 97.0, 103.0)                                            # the gondola: x0, x1, z0, z1


def r03(k, key):
    x0, x1, z0, z1 = CAR; b = BOX[key]; slab(k, x0, z0, x1, z1, 0, 0.35, ("tin", "#e8e0ff"), ("tin", "#ff5a6a"), 1.8, "metal tin", under=True)
    for z in (z0, z1):                                                       # the rim of the tin: chest high
        k.mass(x0, 0, z - 0.12, x1, 0.95, z + 0.12, ("tin", "#ff6a72"), ("tin", "#ffd8c8"), solid=True, name="metal rim", step=1.8)
    for a, c in ((x1, b[2]), (b[0], x0)):                                    # solid ground under both docks: their pictures are parts
        k.block(((a + c) / 2, -0.25, 100), (c - a, 0.5, 6.0), "wood dock")
    [k.fence((b[0], z), (b[2], z), -1, 12) for z in (96.7, 103.3)]
    k.spots("start", [(-24.2, 0, 99, 270), (-24.2, 0, 101, 270), (-26, 0, 99, 270), (-26, 0, 101, 270)]); k.spot("exit", -60.2, 100, 270); k.spots("item", [(-32, 0, 102.2, 200), (-48.8, 0, 98.2, 60), (-36.2, 0, 98.2, 300), (-54, 0, 102.2, 160)])
    k.spots("foe", [(-46, 0, 98.6, 90), (-47.5, 0, 101.4, 90), (-49, 0, 100, 90), (-44, 0, 101.6, 90), (-37, 0, 101.4, 270), (-36.4, 0, 99.4, 270), (-42, 0, 98.4, 90), (-40, 0, 101.8, 90)]); k.airs("high", [(-54 + 3.6 * i, 3.6 + 2.2 * (i % 2), 95 if i % 2 else 105, 0 if i % 2 else 180) for i in range(8)])
    k.spot("deck1", -42.5, 100, 270); k.mark("gatea", x1 + 0.2, 100, 270, y=0.0, loose=True); k.mark("gateb", x0 - 0.2, 100, 270, y=0.0, loose=True); k.spots("gate", [(x1 - 1.0, 0, 100, 90), (x0 + 1.0, 0, 100, 270)])
    k.line("cable", [(-24, 5.2, 100), (-61, 5.2, 100)], 6, 270); k.airs("hand", [(-44.0, 1.35, 100, 270), (-41.0, 1.35, 100, 270)]); k.airs("strip", [(-42.5, -14, 100, 270), (17.5, -14, 100, 270), (77.5, -14, 100, 270)]); k.airs("outside", [(-42, 3, 118, 180), (-42, 3, 82, 0), (-20, 10, 125, 220), (-65, 10, 75, 40)])
    k.airs("wave", [(-52, -2.0, 113, 180), (-42.5, -2.0, 113, 180), (-33, -2.0, 113, 180), (-52, -2.0, 87, 0), (-42.5, -2.0, 87, 0), (-33, -2.0, 87, 0)])
    # what it hangs on: the cable, two paper clips, a yellow bar one holds
    k.P(mf.tube(np.array([(b[0] - 3, 5.6, 100), (b[2] + 3, 5.6, 100)]), 0.42, 9), "#ffb42a")
    for x in (x0 + 2.2, x1 - 2.2):
        for s in (-1, 1):
            k.T("steel", mf.tube(np.array([(x, 0.9, 100 + s * 2.95), (x, 3.6, 100 + s * 1.2), (x, 5.2, 100 + s * 0.62), (x, 6.3, 100 + s * 0.30), (x, 6.42, 100)]), 0.10, 6), "#d8e0ff")
        k.T("steel", rod((x, 3.6, 98.8), (x, 3.6, 101.2), 0.09), "#d8e0ff")
    k.T("brass", rod((x0 + 2.2, 2.15, 100), (x1 - 2.2, 2.15, 100), 0.07), GRAB); [k.T("steel", rod((x, 2.15, 100), (x, 3.6, 100), 0.05), "#d8e0ff") for x in (x0 + 2.2, -42.5, x1 - 2.2)]


# =============================================================================================== 04 FISH TANK
SEA, DEEP = -0.6, -20.4                                                      # surface and gravel, from the room's level


def r04(k, key):
    x0, z0, x1, z1 = BOX[key]; k.mass(x0, DEEP - 0.6, z0, x1, DEEP, z1, ("cardb", "#d85a9a"), ("rug10", "#ff8ac0"), solid=True, name="stone gravel", step=2.4)
    P = ("tin", "#ff9ad0"); T = ("tin", "#ffd8ea")
    k.mass(x1 - 7.0, -1.3, 93, x1, 0, 107, P, T, P, True, "plastic filter", 2.0, under=True); k.slope((-77.2, -4.2, 100), (-70, 0, 100), 4.0, T, P, 0.4)
    k.mass(-92.6, -1.3, 113.6, -81.4, 0, z1, P, T, P, True, "plastic ledge", 2.0, under=True); k.slope((-87, -4.2, 106.6), (-87, 0, 113.6), 4.0, T, P, 0.4)
    k.spots("start", [(-64.6, 0, 98.4, 270), (-64.6, 0, 101.6, 270), (-66.4, 0, 98.8, 270), (-66.4, 0, 101.2, 270)]); k.spot("exit", -87, 117.4, 0); k.spots("item", [(-65, 0, 94.6, 300), (-65, 0, 105.6, 240), (-90.8, 0, 116.6, 160), (-83, 0, 116.6, 200)])
    B = [(-70, 86), (-78, 90), (-86, 86), (-88, 98), (-78, 104), (-72, 109), (-80, 114), (-88, 108)]; k.spots("foe", [(x, DEEP, z, (math.degrees(math.atan2(-78 - x, 100 - z))) % 360) for x, z in B]); k.airs("high", [(x, -9 - 3 * (i % 3), z, (math.degrees(math.atan2(-78 - x, 100 - z))) % 360) for i, (x, z) in enumerate([(-69, 90), (-80, 86), (-88, 92), (-89, 102), (-84, 110), (-73, 113), (-68, 106), (-78, 96)])])
    k.airs("surface", [(x, SEA, z, 0) for x, z in ((-72, 90), (-84, 88), (-88, 100), (-78, 112), (-70, 108), (-79, 99))]); k.airs("bottom", [(x, DEEP, z, 0) for x, z in ((-74, 88), (-84, 92), (-86, 104), (-76, 110), (-80, 98), (-68, 100))]); k.line("swim", [(-72, -6, 90), (-86, -8, 88), (-88, -12, 102), (-80, -15, 113), (-68, -10, 108), (-72, -5, 98)], 12)
    k.airs("over", [(-74, 3.4, 97, 90), (-73, 3.0, 107, 120), (-80, 3.4, 110, 300), (-87, 3.0, 105, 0)]); k.spots("raft", [(-66, 0, 100, 270), (-87, 0, 116, 0)]); k.airs("outside", [(-50, -8, 88, 270), (-50, -6, 112, 270), (-78, -8, 66, 0), (-108, -8, 100, 90)])


# =============================================================================================== 05 THE SHELF
TROPHY = [131.6 + 12.0 * i for i in range(6)]; SK = 0.85                     # their middles along z, and the size of their stands


def r05(k, key):
    x0, z0, x1, z1 = BOX[key]; slab(k, x0, z0, x1, z1, 0, 2.4, ("wood10", "#ffa870"), ("wood10", "#d8803a"), 2.4, "wood shelf", under=True); k.mass(x0 - 0.3, -6, z0, x0 + 0.06, 16, z1, ("paper10", "#3fc0b4"), solid=True, name="stone wall", step=2.6)
    for z, s in ((z0, 1), (z1, -1)):                                         # the two ends of the shelf: boards with a hole
        a, b = sorted((z, z + s * 0.36)); W = ("wood10", "#e88a4a"); [k.mass(q0, y0, a, q1, y1, b, W, solid=True, name="wood board", step=2.4) for q0, y0, q1, y1 in ((x0, -2.4, -88.2, 16), (-85.8, -2.4, x1, 16), (-88.2, 2.6, -85.8, 16), (-88.2, -2.4, -85.8, -0.02))]
    k.fence((x1 - 0.1, z0), (x1 - 0.1, z1), -1, 16)
    for i, z in enumerate(TROPHY):
        w = 9.0 * SK; h = 2.2 * SK; X = x0 + w / 2 + 0.25; k.stand("trophystand", X, 0, z, 90, w, h, w, ("#6a48b8", "#b84a78")[i % 2]); k.mark("trophy%d" % (i + 1), X - 0.9, z, 90, y=h, loose=True); k.spot("trigger%d" % (i + 1), X + w / 2 - 1.5, z, 90, h)
        k.slope((X - 2.3, 0.0, z - w / 2 - 4.25), (X - 2.3, h, z - w / 2), 2.4, ("wood10", "#ffe0a0"), ("wood10", "#e8b070"), 0.22)      # an ice cream stick leads up
    k.spots("start", [(-88.4, 0, 122.3, 0), (-86.6, 0, 122.6, 0), (-84.4, 0, 122.3, 0), (-82.6, 0, 122.8, 0)]); k.spot("exit", -87, 198.6, 0); k.spots("item", [(-81.8, 0, 137.6, 270), (-81.8, 0, 161.6, 270), (-81.8, 0, 185.6, 270), (-92, 0, 197.5, 150)])
    k.spots("foe", [(-83, 0, 136.5, 180), (-82.4, 0, 147.5, 180), (-83.6, 0, 154, 180), (-82.4, 0, 160.5, 180), (-83.4, 0, 171, 180), (-82.6, 0, 177.5, 180), (-83.4, 0, 184, 180), (-86, 0, 196.4, 180)]); k.airs("high", [(-81.8 - 1.6 * (i % 2), 6.5 + 2.6 * (i % 3), 131 + 8.6 * i, 180 if i > 3 else 270) for i in range(8)])
    k.airs("outside", [(-60, 4, 140, 270), (-60, 8, 180, 270), (-40, 14, 160, 270), (-62, -8, 160, 270)]); k.spots("cover", [(-82.2, 0, 139.8, 180), (-82.2, 0, 163.8, 180), (-82.2, 0, 187.8, 180)])
    th.matchbox(k, -82.3, 141.7, 0, w=3.0, d=1.6, h=1.05, tint="#ff5a8a"); th.matchbox(k, -82.3, 165.7, 0, w=3.0, d=1.6, h=1.05, tint="#5a8aff"); th.matchbox(k, -82.3, 189.7, 0, w=3.0, d=1.6, h=1.05, tint="#ffb42a", stripe="#ff5a5a")


# =============================================================================================== 06 MOUSE TRAP
def r06(k, key):
    cx, cz = MID[key]; at = lambda q, r: (cx + r * math.sin(math.radians(q)), cz + r * math.cos(math.radians(q)))                                        # noqa: E731
    S1, S2 = ("cardb", "#f0b878"), ("cardb", "#b87a4a"); k.mass(-91.2, 0, 201.05, -82.8, 5.0, 204.8, S2, S1, solid=True, name="wood ledge", step=2.0); k.slope((-102.4, 0, 210.6), (-91.0, 5.0, 203.1), 3.3, S1, S2, 0.4)
    k.spots("start", [(-88.4, 5, 202.0, 0), (-86.8, 5, 202.0, 0), (-88.4, 5, 203.6, 0), (-86.8, 5, 203.6, 0)]); k.spot("exit", cx, 241.6, 0); k.spots("item", [(*(lambda p: (p[0], 0, p[1]))(at(q, 18.6)), (q + 180) % 360) for q in (110, 70, 290, 330)])
    k.spots("foe", [(at(q, r)[0], 0, at(q, r)[1], (q + 180) % 360) for q, r in ((0, 14), (45, 14), (90, 14), (135, 14), (180, 13), (270, 14), (315, 14), (0, 6))]); ring8(k, (cx, cz), 16, 9, 4.0)
    k.show("vacuumtube", cx, 0, cz + 3, 200); k.mark("boss", cx, cz + 6, 180); k.mark("stage", cx, cz, 180); k.ring("orbit", 10, (cx, cz), 13, 4, 0); k.line("ride", [(at(q, 12.5)[0], 0, at(q, 12.5)[1]) for q in range(0, 360, 30)]); k.airs("eye", [(cx, 12, cz, 180)])
    for i, (q, w) in enumerate(((60, 0), (120, 1), (160, 2), (250, 0), (300, 1), (20, 2))):                      # cover round the edge, never two that close a way
        x, z = at(q, 18.2)
        w == 0 and th.matchbox(k, x, z, q, tint=("#3a8ae8", "#e8443a")[i % 2]); w == 1 and th.coin(k, x, z, r=1.1, h=0.2, n=6, seed=i); w == 2 and th.knob(k, x, z, r=1.0, h=1.15, color="#2a7a9a"); a, b = at(q, 20.8 if w else 20.9); k.spot("cover%d" % (i + 1), *at(q, 15.6), (q + 180) % 360); del a, b
    k.airs("outside", [(cx + 25, 1.2, cz, 270), (cx + 24, 1.2, cz + 8, 250)])
    for i in range(12):                                                      # the light of the lamp comes in under the edge, all the way round
        x, z = at(15 + 30 * i, 20.6); k.lamp((x, 2.0, z), "#ffa850" if i % 3 else "#ff7ab0", 60.0, 24.0)
    [k.lamp((*(lambda p: (p[0], 13.0, p[1]))(at(q, 9.0)),), "#b080ff", 60.0, 26.0) for q in (45, 165, 285)]


# =============================================================================================== 07 TEN O'CLOCK
def r07(k, key):
    cx, cz = MID[key]
    k.spots("start", [(-88.4, 0, 247.4, 0), (-86.9, 0, 247.0, 0), (-85.4, 0, 247.4, 0), (-86.9, 0, 248.8, 0)]); k.spot("exit", -87, 259.4, 0); k.spots("item", [(-90.4, 0, 247.4, 60), (-83.6, 0, 250.6, 300), (-90.4, 0, 256.6, 110), (-83.6, 0, 259.8, 230)])
    k.spots("foe", [(-89.4, 0, 253.8, 180), (-85, 0, 253.4, 180), (-87, 0, 255, 180), (-90, 0, 258.6, 150), (-83.8, 0, 258.4, 210), (-87, 0, 257.4, 180), (-89.6, 0, 250.6, 160), (-84.6, 0, 255.6, 200)]); k.airs("high", [(-90.2 if i % 2 else -83.8, 3.6 + 0.6 * (i % 3), 248.6 + 1.5 * i, 90 if i % 2 else 270) for i in range(8)])
    for i, (x, z, yaw) in enumerate(((-91.42, 249.4, 90), (-82.58, 248.9, 270), (-91.42, 254.6, 90), (-82.58, 254.2, 270), (-91.42, 258.4, 90))):
        k.stand("fusebox", x, 1.35, z, yaw, 1.9, 1.2, 0.5, "#ffd21e", mid=True, solid=False); k.mark("fuse%d" % (i + 1), x, z, yaw, y=1.35, loose=True)
    k.stand("greenlamp", -87, 4.3, 261.4, 180, 1.0, 1.0, 0.6, "#6affa0", mid=True, solid=False); k.mark("click1", -87, 261.4, 180, y=4.3, loose=True); k.airs("outside", [(-94, 2, 253, 90)]); th.matchbox(k, -88.9, 252.0, 6, w=2.6, d=1.4, tint="#b84a78"); th.matchbox(k, -84.9, 256.6, -8, w=2.6, d=1.4, tint="#3a8a9a")


# =============================================================================================== 08 DRUM KIT MOUNTAINS
def strap(k, a, b, w=4.4, c="#ff8a3a"):
    """A guitar strap as a road up the mountain."""
    k.slope(a, b, w, ("knit", c), ("knit", "#7a3a8a"), 0.35)


def r08(k, key):
    x0, z0, x1, z1 = BOX[key]; cx, cz = MID[key]; slab(k, x0, z0, x1, z1, 0, 0.8, ("boards10", "#6a78d8"), ("wood10", "#3a48b0"), 2.4, "wood riser"); U = lambda u, v: (cx + u, cz + v); SH, HEAD = ("tin", "#ff4a62"), ("felt", "#fff0dc")                                                 # noqa: E731
    with k.here(cx, cz):
        for a, y0, b, y1 in ((-8.2, -0.5, -1.2, 7.6), (1.2, -0.5, 8.2, 7.6), (-1.2, 2.6, 1.2, 7.6), (-1.2, -0.5, 1.2, -0.02)):      # the box one comes out of, with a hole for mice
            k.mass(a, y0, -30.0, b, y1, -29.6, ("cardb", "#f0b070"), solid=True, name="wood box", step=2.0)
        strap(k, (-25.5, 0, -25), (-25.5, 7, -10)); k.mass(-30, 0, -10, -20.4, 7, -1.5, ("tolex", "#ffb42a"), ("tolex", "#ffd070"), solid=True, name="wood case", step=2.2); strap(k, (-25.5, 7, -1.5), (-22.5, 14, 13.1), c="#3ad0b0")
        with k.here(-20.8, 21.4):
            th.drum(k, 8.4, 12.5, SH, HEAD, y=1.5, lugs=8, seg=22, under=True); full(k, 0, 1.6, 13.7, 0, 8.4); [k.T("steel", rod((8.8 * math.sin(a), 0, 8.8 * math.cos(a)), (8.8 * math.sin(a), 9, 8.8 * math.cos(a)), 0.3), "#d8e0ff") for a in (0.5, 2.6, 4.7)]
        strap(k, (-13.2, 14.0, 21.4), (3.2, 21.6, 18.0), c="#ffd21e"); bass_drum(k, 9.0, 15.0, 10.4, 15.0, SH, HEAD)
        k.mass(3.0, 20.9, 8.0, 15.4, 21.6, 23.6, ("wood10", "#c86a4a"), ("rug10", "#58c8ff"), solid=True, name="cloth blanket", step=2.2, under=True); strap(k, (15.4, 21.6, 18), (25.4, 26.5, 18), c="#ff5fae")
        k.mass(25.4, 25.7, 12.4, 30, 26.5, 23.6, ("tolex", "#8a5ad8"), ("tolex", "#a878f0"), solid=True, name="wood ledge", step=2.0, under=True)
        with k.here(18.0, -5.5):                                             # the snare on its stand
            th.drum(k, 6.6, 4.6, ("tin", "#ffd8b0"), HEAD, "#d8e0ff", y=4.4, lugs=8, seg=20, under=True); full(k, 0, 4.6, 8.7, 0, 6.6); k.T("steel", rod((0, 0.6, 0), (0, 4.6, 0), 0.45), "#d8e0ff"); [k.T("steel", rod((0, 2.2, 0), (4.6 * math.sin(a), 0, 4.6 * math.cos(a)), 0.28), "#d8e0ff") for a in (0.4, 2.5, 4.6)]; k.block((0, 2.2, 0), (1.2, 4.4, 1.2), "metal stand")
        k.slope((18.0, 0, -28.5), (18.0, 8.95, -11.9), 2.6, ("wood10", "#ffd8a0"), ("wood10", "#e8a860"), 0.7); [k.P(mf.icosphere(0.8, 1).scale((1, 1, 1.5)).move(18 + s * 0.6, 9.0, -11.4), "#fff0d0") for s in ()]
        CY = ((-3.5, 3.6, -13.0, 0), (7.6, 7.0, -8.0, 0), (24.4, 13.0, 3.0, 0), (-9.0, 10.4, -3.0, 0), (-9.0, 18.6, 7.4, 0), (17.5, 27.6, 6.6, 0))
        for i, (u, y, v, yaw) in enumerate(CY):
            k.stand("cymbal", u, y, v, yaw, 9.0, 0.5, 9.0, "#ffc23a", mid=True, solid=False); k.mark("cymbal%d" % (i + 1), u, v, yaw, y=y, loose=True); y > 1 and k.T("steel", rod((u, 0, v), (u, y - 0.3, v), 0.24), "#d8e0ff"); [k.T("steel", rod((u, min(3.0, y * 0.6), v), (u + 2.6 * math.sin(a), 0, v + 2.6 * math.cos(a)), 0.16), "#d8e0ff") for a in (0.3, 2.4, 4.5)]; k.block((u, y / 2 - 0.2, v), (0.6, y - 0.4, 0.6), "metal stand"); s_ = 4.3 * 0.7071; k.block((u, y - 0.12, v), (2 * s_, 0.24, 2 * s_), "metal cymbal")
        k.spots("start", [(-3, 0, -27.0, 0), (-1, 0, -27.6, 0), (1, 0, -27.6, 0), (3, 0, -27.0, 0)]); k.spot("exit", 27.6, 18, 90, 26.5); k.spots("item", [(-28, 0, 27, 135), (27, 0, -27, 315), (12.0, 21.6, 21.6, 200), (-26, 7, -5.8, 90)])
        k.spots("foe", [(0, 0, -6, 180), (-12, 0, -10, 150), (10, 0, -16, 200), (26, 0, -14, 250), (-10, 0, 12, 160), (22, 0, 14, 210), (9, 21.6, 13, 200), (-21, 14, 21, 160)]); ring8(k, (0, 0), 22, 14, 8.0)
        k.spots("climb", [(9.0, 0, 6.0, 0), (-20.8, 0, 11.4, 0), (18.0, 0, 3.0, 180), (27.6, 0, 9.0, 0)]); k.airs("wall", [(9.0, 10.4, 7.6, 180), (-20.8, 8, 13.0, 180), (30, 13, 9.0, 270), (0, 16, 30, 180)]); k.spots("top", [(9.0, 21.6, 14, 180), (-20.8, 14, 20, 180), (18.0, 9.0, -4, 180), (27.6, 26.5, 15, 270)])
        k.line("wing", [(-24, 12, -22), (-6, 18, -24), (14, 24, -18), (24, 30, -2), (20, 34, 14), (2, 36, 24), (-18, 32, 20), (-25, 26, 2)], 10); k.airs("outside", [(60, 14, 0, 270), (0, 20, -70, 0), (-50, 20, -40, 45)]); k.airs("orbit", [(20 * math.sin(a), 16, 20 * math.cos(a), (math.degrees(a) + 180) % 360) for a in np.arange(10) * math.pi / 5])
        th.matchbox(k, -8.0, -18.5, 12); th.matchbox(k, 8.0, -21.0, -20, tint="#3a8ae8"); th.coin(k, 0.5, -2.5, r=1.1, h=0.2, n=6); th.coin(k, -15, -2, r=1.1, h=0.2, n=6, seed=2); k.spots("cover", [(-8.0, 0, -21.4, 0), (8.0, 0, -23.8, 0), (0.5, 0, -4.8, 0), (-15, 0, -4.4, 0)])


def full(k, u, y0, y1, v, r):
    """A round thing is solid inside."""
    for q in (0, 30, 60):
        with k.here(u, v, q, y0):
            k.block((0, (y1 - y0) / 2, 0), (2 * r * 0.70, y1 - y0, 2 * r * 0.70), "wood drum")


def bass_drum(k, u, v, r, d, shell, head):
    """The bass drum lies on its side, its round face looks at whoever comes in."""
    A = np.radians(np.linspace(0, 360, 29)); Z = th.lines(-d / 2, d / 2, 2.5); P = [(u + r * math.sin(a), r + 0.3 + r * math.cos(a), v + z) for a in A for z in Z]; th.skin(k, th.patch(P, len(A), len(Z), [(a * r, z) for a in A for z in Z], out=(u, r, v)), shell)
    R = th.lines(0, r - 0.05, 2.4)
    for s in (-1, 1):
        P = [(u + q * math.sin(a), r + 0.3 + q * math.cos(a), v + s * (d / 2 + 0.02)) for a in A for q in R]; th.skin(k, th.patch(P, len(A), len(R), [(q * math.sin(a), q * math.cos(a)) for a in A for q in R], n=(0, 0, s)), head)
        k.T("wood", mf.lathe([(r + 0.02, -0.55), (r + 0.42, -0.55), (r + 0.42, 0.55), (r + 0.02, 0.55), (r + 0.02, -0.55)], 28).rotate(x=90).move(u, r + 0.3, v + s * (d / 2 - 0.35)), "#ffd21e")
        [k.T("steel", rod((u + e * r * 0.8, r * 0.5, v + s * d * 0.3), (u + e * (r + 2.2), 0, v + s * d * 0.42), 0.26), "#d8e0ff") for e in (-1, 1)]
    for a in (0.975, 0.91, 0.82, 0.70, 0.55, 0.38, 0.2):
        k.block((u, r + 0.3, v), (2 * r * math.sqrt(1 - a * a), 2 * r * a, d - 0.2), "wood drum")
    dress.drumhead(k, u, r + 0.3, v - d / 2 - 0.06, r)


# =============================================================================================== 09 EVERYBODY
def r09(k, key):
    x0, z0, x1, z1 = BOX[key]; cx, cz = MID[key]; slab(k, x0, z0, x1, z1, 0, 0.8, ("tolex", "#a070e8"), ("tolex", "#7a48b8"), 2.4, "wood amplifier")
    with k.here(cx, cz):
        for i in range(8):                                                   # the knobs along the front edge
            th.knob(k, -24.5 + 7 * i, -21.4, r=1.25, h=1.2, color="#3a1a4a", turn=-60 + 22 * i)
        for s in (-1, 1):                                                    # slots with glowing tubes under them
            for i in range(3):
                x = s * 19.0; z = 6 + 4.6 * i; k.mass(x - 6.5, 0, z - 1.3, x + 6.5, 0.06, z + 1.3, ("tin", "#3a1a4a"), ("tin", "#3a1a4a"), solid=False, step=2.2); [k.glow(mf.box(0.34, 0.03, 2.0).move(x - 5.6 + 1.02 * j, 0.06, z), "#ff9a3a", 1.1) for j in range(12)]
        k.spots("start", [(-31, 0, 10.8, 90), (-31, 0, 15.2, 90), (-29, 0, 11.8, 90), (-29, 0, 14.2, 90)]); k.spot("exit", 32, 3, 90); k.spots("item", [(-32, 0, -20.5, 45), (32, 0, -18, 315), (23.6, 0, 21.4, 225), (-24, 0, 22.4, 150)])
        k.spots("foe", [(0, 0, -16.5, 0), (-12, 0, -16, 20), (12, 0, -16, 340), (28, 0, -8, 290), (-28, 0, -8, 70), (28, 0, 14, 250), (-6, 0, -14, 0), (6, 0, -14, 0)]); ring8(k, (0, 0), 27, 9, 5.0, rz=19)
        k.spots("ally", [(14.0 * math.sin(math.radians(q)), 0, 1.0 + 11.0 * math.cos(math.radians(q)), q) for q in (160, 200, 120, 240, 80, 280, 45, 315, 0)]); [k.stand("ally%d" % (i + 1), 14.0 * math.sin(math.radians(q)), 0, 1.0 + 11.0 * math.cos(math.radians(q)), q, 1.2, 2.0, 1.2, FIVE[i % 5], solid=False) for i, q in enumerate((160, 200, 120, 240, 80, 280, 45, 315, 0))]
        k.line("waya", [(0, -6, -26.5), (0, 0, -23.6), (0, 0, -14)], 4); k.line("wayb", [(36.5, -6, -9), (33, 0, -9), (22, 0, -6)], 4); k.line("wayc", [(-36.5, -6, -9), (-33, 0, -9), (-22, 0, -6)], 4); k.line("wayd", [(16, 0, 23.6), (12, 0, 15)], 3); k.spots("crowd", [(-22 + 4.9 * i, 0, -17.8, 0) for i in range(10)])
        k.airs("outside", [(60, 14, -10, 270), (0, 10, -60, 0), (-40, 24, -50, 40)]); k.mark("stage1", 0, 1.0, 180); k.airs("orbit", [(24 * math.sin(a), 8, 17 * math.cos(a), (math.degrees(a) + 180) % 360) for a in np.arange(10) * math.pi / 5])
        for i, (x, z, q, c) in enumerate(((-9, -9.5, 8, "#3a8ae8"), (9, -9.5, -8, "#e8443a"), (-20.5, -1.5, 80, "#3ab07a"), (20.5, -1.5, 100, "#ff8a3a"))):
            th.matchbox(k, x, z, q, tint=c); k.spot("cover%d" % (i + 1), x * 0.86, z + 2.8 if i < 2 else z, 180 if i < 2 else (90 if x < 0 else 270))


# =============================================================================================== 10 THE OFF SWITCH, 11 LOUD
NET = -20.0      # the net across the table of 10 and 11: the border of the fight, 65 m from the wall


def table(k, key, loud):
    """The end of the table that stands at the wall: 90 wide, 65 deep up to the net (90 to its end), a wall with a small box, nothing one can get stuck behind."""
    F_ = lambda z: 12.5 + z * 0.72                                           # a ring round the middle of what lies before the net  # noqa: E731
    x0, z0, x1, z1 = BOX[key]; cx, cz = MID[key]; F = ("wood10", "#38c8b4") if not loud else ("wood10", "#5a86e8")
    slab(k, x0, z0, x1, z1, 0, 1.2, F, ("wood10", "#0f5a60"), 3.0, "wood table"); k.block((cx, 21, z1 + 0.15), (x1 - x0, 70, 0.5), "wood wall")
    with k.here(cx, cz):
        for a, b, c, d in ((-0.45, -45, 0.45, 45), (-45, -45, -44.0, 45), (44.0, -45, 45, 45)):                    # the white lines
            k.mass(a, 0, b, c, 0.02, d, ("felt", "#ffffff"), ("felt", "#fff4e8" if not loud else "#c8d8ff"), solid=False, step=3.0)
        k.spots("start", [(-40, 0, 20.5, 100), (-40, 0, 25.0, 100), (-37.6, 0, 21.6, 100), (-37.6, 0, 24.0, 100)] if not loud else [(-3, 0, -3, 0), (-1, 0, -4, 0), (1, 0, -4, 0), (3, 0, -3, 0)]); k.spot("exit", 0, 38 if not loud else -9, 0); k.unseen(-45, -1, NET - 0.15, 45, 60, NET + 0.15)
        k.spots("item", [(-41, 0, -15, 45), (41, 0, -14, 315), (41, 0, 40, 225), (-41, 0, 38, 135)]); k.spots("foe", [(30 * math.sin(math.radians(q)), 0, F_(32 * math.cos(math.radians(q))), (q + 180) % 360) for q in range(0, 360, 45)]); ring8(k, (0, 12.5), 36, 12, 8.0, rz=27)
        k.show("offopen" if loud else "offswitch", 0, 0 if loud else 9.3, 44.76, 180); k.mark("boss", 0, 44.9, 180, y=9.0, loose=True); k.spot("stage", 0, 41.0, 180); k.mark("boss2", 0, 44.9, 180, y=0.0, loose=True); k.airs("orbit", [(32 * math.sin(a), 10, F_(32 * math.cos(a)), (math.degrees(a) + 180) % 360) for a in np.arange(10) * math.pi / 5]); k.airs("socket", [(-8 + 4 * i, 2.2, 40.9, 180) for i in range(5)]); k.airs("hole", [(-26 + 13 * i, 2.2, 44.9, 180) for i in range(5)])
        k.airs("outside", [(-70, 16, -30, 60), (70, 16, -30, 300), (0, 16, -80, 0)]); k.line("handa", [(-11, 8, 37), (-24, 5, 20), (-34, 3, 2), (-22, 3, -13)], 6); k.line("handb", [(11, 8, 37), (24, 5, 20), (34, 3, 2), (22, 3, -13)], 6); k.line("handc", [(-34, 1.2, 14), (-12, 1.2, 0), (12, 1.2, 0), (34, 1.2, 14)], 6)
        k.spots("panel", [(33 * math.sin(math.radians(q)), 0, F_(32 * math.cos(math.radians(q))), (q + 180) % 360) for q in (30, 75, 120, 160, 200, 240, 285, 330)])
        for i, q in enumerate((60, 108, 145, 215, 252, 300)):                # cover on a wide ring, open to all sides
            x, z = 23 * math.sin(math.radians(q)), F_(24 * math.cos(math.radians(q))); th.matchbox(k, x, z, q, tint=("#e8443a", "#ffb42a", "#ff5fae")[i % 3], stripe=("#ffd21e", "#fff0d0")[i % 2]); a = 1 + 3.4 / 23; k.spot("cover%d" % (i + 1), x * a, 12.5 + (z - 12.5) * a - 0.8, (q + 180) % 360)
        Q = ((-35.0, -4.0), (-18.0, -13.0), (0.0, -15.0), (18.0, -13.0), (35.0, -4.0)); W = [math.degrees(math.atan2(-26 + 13 * i - x, 44.9 - z)) for i, (x, z) in enumerate(Q)]; k.spots("plug", [(x, 0, z, w % 360) for (x, z), w in zip(Q, W)])
        for i, ((x, z), w) in enumerate(zip(Q, W)):                          # five cables come over the edge, the inner three under the net
            d = np.array([math.sin(math.radians(w)), math.cos(math.radians(w))]); a, b = np.array([x, z]) - d * 0.7, np.array([x, z]) - d * 2.4; s = -1 if x < 0 else 1; E = [(s * q, y, z - 6 + g) for q, y, g in ((51, -13, 0), (46.2, -1.5, 0), (44, 0.45, 0), (40.4, 0.4, 0.6))] if abs(x) > 30 else [(x * 1.06 + g, y, -q) for q, y, g in ((51, -13, 0), (46.2, -1.5, 0), (44, 0.45, 0), (36, 0.4, 1.6), (26, 0.4, -1.4))]
            E = E + [(b[0], 0.4, b[1]), (a[0], 0.4, a[1])]; loud and (th.tube(k, E, 0.32, FIVE[i], 7), k.glow(mf.tube(mf.catmull_rom(np.array(E, float) + [0, 0.31, 0], 5), 0.06, 4), FIVE[i], 1.0)); loud and k.stand("cable_" + ("low", "echo", "hook", "power", "beat")[i], x, 0.4, z, w, 0.6, 0.6, 1.4, FIVE[i], mid=True, solid=False); loud and k.stand("jackhole", -26 + 13 * i, 2.2, 44.9, 180, 2.0, 2.0, 0.5, FIVE[i], mid=True, solid=False)


def r10(k, key):
    table(k, key, False)


def r11(k, key):
    table(k, key, True)


ROOMS = {"01": r01, "01b": r01b, "02": r02, "03": r03, "04": r04, "05": r05, "06": r06, "07": r07, "08": r08, "09": r09, "10": r10, "11": r11, "11b": r11b}


# =============================================================================================== what lies around
def skies(k):
    for key in ("01b", "02", "03", "04", "05", "08", "09"):
        V = view(k, key); k.far(key); h = hole(key, 0.02)
        if key == "01b":
            big.draw(k, V, hole=h)
        elif key == "02":
            big.draw(k, V, ("pedals", "rug")); big.apron(k, V, (-66, -34, 66, 98), h, 0.65, "frug", "#d83a90")
        elif key == "03":
            big.draw(k, V, ("pizza", "cables"))
        elif key == "04":
            big.draw(k, V, ("tank",), sink={"shelf": 0.3})
        elif key == "05":
            b = BOX["06"]; V.cut = (np.array([b[0], Y["06"] - 0.5, b[1]], float), np.array([b[2], Y["06"] + 20.5, b[3]], float)); big.draw(k, V, ("shelf", "trophies")); V.cut = None; dress.box05(k, Y[key])
        elif key == "08":
            big.draw(k, V, ("kit",), boost={"amp": 0.42}); k.mass(-95.2, -0.5 + Y[key], 243.0, -78.8, 7.6 + Y[key], 262.0, ("cardb", "#f0b070"), ("cardb", "#ffc890"), solid=False, step=4.0, skip=("+z",))
        else:
            big.draw(k, V, ("amp",))
    for part, key in (("s10", "10"), ("s11", "11")):                         # what the table stands beside, in every light the same
        k.far(part); x, z = MID[key]; [k.glow(mf.box(90.4, 1.2, 0.3).move(x, Y[key] - 1.3, BOX[key][1] - 0.2), "#0c4a54", 0.9)]
    for part, key, dim in (("s10g1", "10", (1, 1, 1)), ("s10g2", "10", (0.55, 0.52, 0.74)), ("s10g3", "10", (0.30, 0.26, 0.52)), ("s11g1", "11", (0.38, 0.32, 0.66)), ("s11g2", "11", (1.05, 1.05, 1.05))):
        k.far(part); V = view(k, key); big.draw(k, V, ("table", "switch", "cables", "things", "shoes", "board", "pizza") + (() if dim[0] >= 1 else ("bulb",)), dim=np.array(dim)); dim = np.array(dim); x, y = SPOT[key][0], SPOT[key][1] + 20.6
        if part == "s11g2":                                                  # all five are in: the table turns pink
            cx, cz = MID[key]; dress.pt.pool(k, cx, cz + 3, 41, "#ff5ac0", 0.62, Y[key] + 0.15)
        [V.put(k, "far", mf.box(2.0, 12.0, 0.7).move(x, y + 12.0 * i, big.H - 0.55), "#c8b8f0", 0.0, dim) for i in range(int((big.TOP - y) / 12) + 1)]; [V.put(k, "far", mf.box(2.9, 0.8, 1.1).move(x, y + 5 + 18.0 * i, big.H - 0.6), "#9a86d8", 0.0, dim) for i in range(int((big.TOP - y) / 18) + 1)]      # the line to the box, from the ceiling down


def parts(k):
    """Everything that moves, swaps or goes dark."""
    for i, q in enumerate("abc"):
        k.far("s03" + q); dress.strip(k, i, -42.5 + 60.0 * i, 100.0, Y["03"] - 14)
    for q, a, b in (("d1", CAR[1] + 0.2, -22.5), ("d2", -62.5, CAR[0] - 0.2)):
        k.far("s03" + q); dress.dock(k, a, b, Y["03"])
    for i in range(8):
        k.far("s10l%d" % (i + 1)); m = k.rooms["10"].marks["panel%d" % (i + 1)]; dress.spotlight(k, m["x"], Y["10"], m["z"], i)
    for i in range(5):
        k.far("s11l%d" % (i + 1)); dress.garland(k, i, *MID["11"], Y["11"])


def assemble(k):
    for key in k.real:
        k.into(key); ROOMS[key](k, key); k.into(key); gates(k, key); k.into(key); getattr(dress, "d" + key)(k, key)
    skies(k); parts(k)


def views(k):
    V = """01-a 44.5 1.55 15.2 44.3 1.0 23 95|01-b 47.8 1.6 21 41 0.9 16 95|01b-a 0 1.65 16.6 0 6 60 100|01b-b 16 1.65 46 -10 4 20 100|02-a 0 1.65 56.8 0 3 90 100|02-b -19.6 7.65 100 10 1 70 100|02-c 18 1.65 62 -8 3 100 95|03-a -25 1.65 99.4 -60 1.0 101 100|03-b -42.5 1.65 100.8 -44 -1 130 100|03-c -42.5 1.65 99.2 -36 -2 60 100
    04-a -65 1.65 100 -90 -3 98 100|04-b -70 -12 88 -86 -14 112 95|04-c -87 1.65 117 -76 -8 90 95|05-a -83.4 1.65 122 -84 3.5 160 100|05-b -82.4 1.65 170 -40 8 150 100|05-c -89 3.6 149 -84 4 190 100|06-a -87.6 6.65 202.2 -86 5 235 100|06-b -87 1.65 238 -92 5 206 100|07-a -87 1.65 247 -87 1.8 262 95|07-b -84 1.65 259.6 -90 1.6 246 95
    08-a -87 1.65 264.8 -84 11 310 100|08-b -78 23.3 306 -96 12 268 95|08-c -112.6 8.65 287 -78 12 306 95|08-d -62 1.65 270 -98 13 312 100|09-a -52 1.65 312.6 10 3 288 100|09-b 8 1.65 300 -50 6 270 95|09-c -21.5 1.65 298 20 9 262 100|10-a 21 1.65 299 62 9 324 100|10-b 59 1.65 268 59 11 322 100|10-c 59 1.65 306 40 7 240 100
    11-a 59 1.65 171 59 10 222 100|11-b 80 1.65 205 40 6 150 100|11b-a 44.5 1.6 91.4 44 1.1 99 95|11b-b 43.4 1.55 97.6 45 1.3 84 95|11b-c 44.5 1.65 80 44.6 1.4 97 80"""
    for q in V.replace("\n", "|").split("|"):
        n, *v = q.split(); v = list(map(float, v)); k.view(n, n.rsplit("-", 1)[0], v[:3], v[3:6], v[6])
    for q in k.shots_:                                                       # act two of the wall, the last chord
        q["name"] == "10-c" and q.update(alt=["s10g2"], without=["s10l2", "s10l5", "s10l7"]); q["name"] == "11-a" and q.update(without=["s11l4", "s11l5"]); q["name"] == "11-b" and q.update(alt=["s11g2"])
    for n, r, p, q, f in (("top-01b", "01b", (0, 21, 15), (0, 0, 38), 95), ("top-02", "02", (0, 19, 56), (0, 0, 90), 100), ("top-06", "06", (-80, 16.0, 206), (-88, 0, 226), 105), ("top-08", "08", (-87, 46, 264), (-87, 6, 298), 95), ("top-09", "09", (-21, 28, 274), (-21, 0, 300), 95), ("top-10", "10", (59, 44, 236), (59, 0, 284), 95), ("top-11", "11", (59, 42, 138), (59, 0, 182), 95), ("top-05", "05", (-81, 13, 122), (-88, 0, 160), 95)):
        k.view(n, r, p, q, f)
    for n, px, lx, lz in (("03-d", 4.0, 14.0, 109.0), ("03-e", 62.0, 80.0, 104.0), ("03-f", -36.0, -44.0, 78.0)):      # the ground on its way: who sleeps there, shoes, the box
        k.view(n, "03", (px, 1.65, 98.0), (lx, -12.0, lz), 90); k.shots_[-1].update(parts=["s03", "s03a", "s03b", "s03c"])
    for n, r, p, q in (("gate-1", "01b", (3.0, 1.65, 44.0), (-1.0, 3.0, 70)), ("gate-2", "02", (-12.0, 7.7, 102.0), (-30, 7.2, 99)), ("gate-3", "03", (-52.0, 1.65, 101.6), (-70, 1.5, 99)), ("gate-4", "04", (-84.0, 1.65, 112.5), (-88, 1.8, 130)), ("gate-5", "05", (-85.0, 1.65, 191.0), (-88, 1.5, 210)), ("gate-8", "08", (-64.0, 28.2, 308.2), (-48, 28.0, 311)), ("gate-9", "09", (3.0, 1.65, 302.4), (20, 1.5, 299)), ("back-2", "03", (-28.0, 1.65, 98.4), (-15, 1.0, 101)), ("back-4", "05", (-85.4, 1.65, 127.0), (-88, 1.0, 112)), ("back-8", "09", (-49.0, 1.65, 311.6), (-65, -1.0, 309)), ("back-9", "10", (22.0, 1.65, 298.0), (5, 1.5, 301))):      # a door has just opened: the next room and the far things of this one at the same time
        k.view(n, r, p, q, 95); k.shots_[-1].update(near=True)
    k.view("menu", "02", (3.0, 6.4, 57.5), (-3, 5.0, 92), 88); k.shots_[-1].update(width=1600, height=900, parts=["s02"])


if __name__ == "__main__":
    paint.materials(K, ["boards10", "fboards", "fwall", "frug", "fwin", "rug10", "felt", "tolex", "cardb", "wood10", "paper10", "knit", "plaster10", "wool10", "planks", "tin", "tiles", "checker"]); home.teach(K); pr.run(K, plan, assemble, views)

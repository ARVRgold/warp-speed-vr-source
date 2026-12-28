#!/usr/bin/env python3
"""Floor 9 of THE PIT: BLOCK PARTY. A giant city at night after the rain: eleven rooms from a jam that has stood since Tuesday to a gorilla who wants to join the band.
    /home/you/ashfall/campaign/speed/pit/floors/bake.sh build_floor9.py [--plan | --fast | --only=04 | --install]
_city: what the kit needs beyond itself (parts that move). _paint: surfaces and pictures. _parts: houses, cars, neon, lamps. _sky: skies and strips.
_dress: small stories. This file: floors, walls, ways and marks. x east, z north, y up; heights are measured from the level where you come in."""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_floor9_city as city  # noqa: E402
import pitkit as pk  # noqa: E402
import pitkit_run as pr  # noqa: E402
import build_floor4_dress as d4  # noqa: E402
import build_floor9_paint as paint  # noqa: E402
import build_floor9_parts as pt  # noqa: E402
import build_floor9_sky as night  # noqa: E402
import build_floor9_dress as dress  # noqa: E402
from build_floor9_parts import CREAM, GOLD, GRAB, MINT, ORANGE, PINK, RED, SKYB, UP3, VIOLET, WEAK, fan  # noqa: E402,F401
from pitkit import frame, mf, octa, rect, rgb, rod, unit  # noqa: E402,F401

K = city.City("block-party", "BLOCK PARTY", __file__); K.cover = "03-a"; K.tri_budget = 600000; K.room_tris = 9000
Y = {"01": 0.0, "02": 0.0, "03": 11.0, "04": 11.0, "05": 11.0, "06": 11.0, "07": 11.0, "08": 11.0, "09": 11.0, "10": 11.0, "11": 11.0}
BOX = {"01": (-12, 0, 12, 50), "02": (-2.5, 50.5, 2.5, 86.5), "03": (-30, 87, 30, 167), "04": (-1.6, 167.5, 1.6, 221.5), "05": (-4.5, 222, 4.5, 236), "06": (-28, 236.5, 28, 292.5), "07": (-6.5, 293, 3, 308.5), "08": (3.5, 293, 33.5, 308.5),
       "09": (34, 286, 64, 316), "10": (4, 316.5, 94, 406.5), "11": (4, 416.5, 94, 506.5)}
C10, C11 = (49.0, 361.5), (49.0, 461.5)
WET = ("asphalt", "#5a5cb4")


def plan(k):
    A = k.air; amb = lambda c, q: (c, q)                                                                                                                # noqa: E731
    A("01", "RUSH HOUR", BOX["01"], Y["01"], -0.4, 40, "#ffb45a", amb("#6a5ac0", 0.34), "a jam that has stood since Tuesday")
    A("02", "ALLEY GATOR", BOX["02"], Y["02"], -0.4, 18, "#7dffd0", amb("#4a8ab0", 0.34), "washing lines all the way up")
    A("03", "OVER THE TOP", BOX["03"], Y["03"], -9.0, 40, "#ff9ad0", amb("#6a5ac8", 0.38), "the whole city, and somebody drums on it")
    A("04", "EXPRESS YOURSELF", BOX["04"], Y["04"], -0.4, 2.8, "#d8fff0", amb("#8ac8c8", 0.34), "a train, and the city races by")
    k.hall("05", "LAUNDROMAT RUSH", rect(*BOX["05"]), 3.4, Y["05"], wall=[(1.3, "tiles", "#ff9ac8"), (3.4, "tiles", "#e8fff4")] if False else ("tiles", "#7ae8d0"), floor=("checker", "#ff8ac0"), ceil=("tin", "#48b0b0"), light="#ffe8f4", level=0.7, amb=("#a8f0e0", 0.30), step=1.0, hero="every machine is a drum")
    A("06", "TRAFFIC JAM", BOX["06"], Y["06"], -0.4, 30, "#ff8a7a", amb("#5a68c0", 0.36), "a crossing with a jar in the middle")
    A("07", "GOING UP", BOX["07"], Y["07"], -0.4, 4.6, "#ffd98a", amb("#a88ac0", 0.34), "five floors, five parties")
    A("08", "WINDOW SEAT", BOX["08"], Y["08"], -3.0, 12, "#ffc09a", amb("#8a78d0", 0.40), "hundreds of lit rooms go by")
    A("09", "SOUND CHECK", BOX["09"], Y["09"], -0.4, 18, "#ffa95a", amb("#6a50c0", 0.36), "four loudspeakers as big as houses")
    A("10", "KING CONGA", BOX["10"], Y["10"], -12.4, 60, "#ff9a5a", amb("#6a50c0", 0.38), "a square between towers, and he sits in it")
    A("11", "SIT IN", BOX["11"], Y["11"], -12.4, 60, "#ffd08a", amb("#c878b0", 0.46), "all lights on")
    k.nodoor.add(("10", "11")); k.skies()
    D = lambda a, b, x, z, yaw, kind, w=2.4, h=2.6: k.door(a, b, x, z, yaw, w, h, kind, y=Y[b])                                                        # noqa: E731
    D("01", "02", 0, 50.25, 0, "door_tin"); k.doors[-1]["y"] = 0
    D("02", "03", 0, 86.75, 0, "door_roof", 2.0, 2.6); D("03", "04", 0, 167.25, 0, "door_train", 2.0, 2.2); D("04", "05", 0, 221.75, 0, "door_train", 2.0, 2.2); D("05", "06", 0, 236.25, 0, "door_tin"); D("06", "07", 0, 292.75, 0, "door_elevator", 2.0, 2.6)
    D("07", "08", 3.25, 295.6, 90, "door_elevator", 2.0, 2.6); D("08", "09", 33.75, 295.6, 90, "door_roof", 2.0, 2.6); D("09", "10", 49, 316.25, 0, "door_roof", 2.0, 2.6)
    for q in k.real:
        k.part("s" + q, q)
    k.part("s01c", "01"); k.part("s03k", "03")
    for q in "abc":
        k.part("s04" + q, "04")
    k.part("s04e", "04"); k.part("s05w", "05"); k.part("s07e", "07"); k.part("s07f", "07"); k.round = {"10": C10, "11": C11}; k.part("s05t", "05"); k.strip = {"04": 60.0, "07": 16.0, "08": 60.0}
    for i in range(1, 13):
        k.part("s11l%d" % i, "11")
    for i in range(1, 6):
        k.part("s07p%d" % i, "07", alt=True)
    for q in ("a", "b", "c", "d1", "d2"):
        k.part("s08" + q, "08")
    k.recess("05", 4.5, 229.0, 270, 2.6, 2.7, 1.6, look=("brick", "#8a4a78"), back=("brick", "#6a3a78"))


# =============================================================================================== pieces
def slab(k, x0, z0, x1, z1, y, t=0.4, top=WET, side=("tin", "#4a4a98"), step=2.0, name="stone street", under=False):
    k.mass(x0, y - t, z0, x1, y, z1, side, top, side, True, name, step, under=under)


def wall(k, a, b, y0, y1, color, tilt=(0, 0), holes=(), seed=0, lit=0.55, wins=True, first=1.0, sills=3, solid=True, look="front", step=2.6, cornice="#f0d8ff", pitch=2.6, base=0.0):
    """A house front from a to b with door holes: (place along it, width, height, foot)."""
    a, b = np.array(a, float), np.array(b, float); L = float(np.linalg.norm(b - a)); u = (b - a) / L; at = lambda s: tuple(a + u * s); s0 = 0.0; H = y1 - y0; T = np.array(tilt, float)                                                           # noqa: E731
    lo = lambda y: T * (y - y0) / H                                                                                                                     # noqa: E731

    def piece(s, e, v0, v1):
        p, q = np.array(at(s)) + lo(v0), np.array(at(e)) + lo(v0); pt.face(k, p, q, v0, v1, (look, color), tuple(lo(v1) - lo(v0)), step, solid)
    for s, w, h, foot in sorted(holes):
        s - w / 2 > s0 + 0.05 and piece(s0, s - w / 2, y0, y1); foot > y0 + 0.05 and piece(s - w / 2, s + w / 2, y0, foot); piece(s - w / 2, s + w / 2, foot + h, y1); s0 = s + w / 2
    s0 < L - 0.05 and piece(s0, L, y0, y1)
    if wins:
        F = (np.array([a[0], y0, a[1]]), np.array([u[0], 0, u[1]]), np.array([T[0], H, T[1]]), unit(np.cross([u[0], 0, u[1]], [T[0], H, T[1]])), L, H); pt.windows(k, F, seed, lit, first=first, sills=sills, pitch=pitch, skip=lambda s, y: any(abs(s - h[0]) < h[1] / 2 + 1.0 and h[3] - 1.9 < y + y0 < h[3] + h[2] + 0.9 for h in holes) or y < base)
    if cornice:
        n = unit(np.cross([u[0], 0, u[1]], [0, 1.0, 0])); m = (a + b) / 2 + T
        with k.here(m[0] + n[0] * 0.1, m[1] + n[2] * 0.1, math.degrees(math.atan2(n[0], n[2])), y1 - 0.4):
            k.P(mf.box(L, 0.45, 0.4), cornice)


def gates(k, key, tint="#5a50c8", glow=MINT):
    """This room's half of its doors: threshold, frame, a line of light and a lamp: everybody sees where it goes on. Yellow on the way out."""
    r = k.rooms[key]
    if key == "05":
        return
    for d in k.doors:
        if key not in (d["a"], d["b"]):
            continue
        out = key == d["a"]; yaw = d["yaw"] + (180 if out else 0); w, h = d["w"], d["h"]; c = "#ffe07a" if out else glow; slim = key in ("04", "07")
        ride = key == "08" and ("s08d1" if d["at"][0] < 18 else "s08d2")     # 0.5.5: the frame rides away with the landing it stands on (its picture; solid it stays where it is)
        if ride:
            k.far(ride)
        with k.here(d["at"][0], d["at"][2], yaw, d["at"][1] - (0.0 if ride else r.y)):
            k.mass(-w / 2 - 0.3, -0.35, 0.0, w / 2 + 0.3, 0, 0.30, ("tin", "#4a4a90"), ("checker", "#a8a0e8"), ("tin", "#4a4a90"), True, "metal threshold", 2.0, under=True); q = 0.12 if slim else 0.24
            for s in (-1, 1):
                k.T("steel", mf.box(q, h + 0.2, 0.40).move(s * (w / 2 + q / 2), 0, 0.20), tint); k.glow(mf.box(0.05, h, 0.02).move(s * (w / 2 + q / 2), 0, 0.41), c, 1.2); k.block((s * (w / 2 + q / 2), h / 2, 0.20), (q, h, 0.40), "metal frame")
            k.T("steel", mf.box(w + 2 * q, 0.24, 0.40).move(0, h, 0.20), tint); k.glow(mf.box(w + q, 0.05, 0.02).move(0, h + 0.10, 0.41), c, 1.2); k.lamp((0, h - 0.2, 1.0), c, 9.0 if out else 5.0, 7.0); k.block((0, h + 0.12, 0.20), (w + 2 * q, 0.24, 0.40), "metal frame")
            if out and not slim:
                pt.neon(k, "down", (0, h + 1.0, 0.42), (0, 0, 1), 1.3, GRAB, 8.0, 8.0, r=0.045, wall=0.05)
        if ride:
            k.into(key)


def pave(k, x0, z0, x1, z1, y=0.0, h=0.14, color="#8a78c8"):
    k.mass(x0, y - 0.1, z0, x1, y + h, z1, ("tin", "#b0a0e8"), ("pave", color), solid=True, name="stone sidewalk", step=2.0)


def hook9(k, n, p, land=None, yaw=180.0, post=None, wall=None, line=None, c="#ff7a5a", home=None):
    """A place for a hook ring (the ring is a Prop of the script) and what it hangs from. p: its middle; land: (x, y, z, yaw) where the feet end up, without it one swings on.
    post: (x, z, foot) of a gallows; wall: (x, z) where an arm grows out of a wall; line: two ends of a cable. home: the mark one starts from ("any": from anywhere)."""
    x, y, z = p; top = y + 1.05; k.mark("hook%d" % n, x, z, yaw, y=y, loose=True); land and k.spot("land%d" % n, land[0], land[2], land[3], land[1])
    if home:
        k.hop[(k.cur.key, n)] = home
    if post or wall:
        q = (post or wall)[:2]; L = math.hypot(x - q[0], z - q[1]); u = ((x - q[0]) / L, (z - q[1]) / L); foot = post[2] if post else top - 0.8
        if post:
            k.P(mf.box(0.17, top - foot + 0.1, 0.17).move(q[0], foot, q[1]), c); k.P(mf.box(0.6, 0.08, 0.6).move(q[0], foot, q[1]), "#5a3a9a"); k.block((q[0], (foot + top) / 2, q[1]), (0.24, top - foot, 0.24), "metal post"); k.glow(octa((q[0], top + 0.35, q[1]), 0.13), GRAB, 1.3)
        else:
            k.P(mf.box(0.5, 1.2, 0.5).move(q[0], foot - 0.1, q[1]), "#5a3a9a")
        k.P(mf.beam((q[0], top, q[1]), (x + u[0] * 0.25, top, z + u[1] * 0.25), 0.15, 0.15), c); e = min(L * 0.6, 1.1); k.P(mf.beam((q[0], top - 0.75, q[1]), (q[0] + u[0] * e, top - 0.06, q[1] + u[1] * e), 0.09, 0.09), c)
    if line:
        [k.T("iron", rod(a, (x, top, z), 0.03), "#3a2a6a") for a in line]
    k.T("iron", rod((x, top, z), (x, y + 0.45, z), 0.03), "#e8e0ff"); k.halo((x, y, z), 1.3, GRAB, 0.22)


def fall(k, name, rows):
    k.spots(name, rows)


# =============================================================================================== 01 RUSH HOUR
ROW = (("wagon", 14.2, "#3fb8b0"), ("van", 20.2, "#ff8a4a"), ("bus", 30.2, "#e84a6a"), ("van", 40.0, "#7a6ae8"))      # the middle lane: one street of roofs


def r01(k, key):
    x0, z0, x1, z1 = BOX[key]; slab(k, x0, z0, x1, z1, 0.0); [pave(k, *q) for q in ((x0, z0, -9.3, z1), (9.3, z0, x1, z1))]
    for i, (a, b, h, c) in enumerate(((0, 13.5, 19, "#c85a8a"), (13.5, 26, 25, "#d8784a"), (26, 38.5, 17, "#7a5ac8"), (38.5, 50, 28, "#c04a6a"))):
        wall(k, (-12, b), (-12, a), 0, h, c, (2.4, 0), seed=i, base=4.0, first=4.6)
    for i, (a, b, h, c) in enumerate(((0, 11.5, 27, "#8a5ad0"), (11.5, 25, 18, "#d85a6a"), (25, 37, 23, "#c8783a"), (37, 50, 20, "#a84a98"))):
        wall(k, (12, a), (12, b), 0, h, c, (-2.4, 0), seed=10 + i, base=4.0, first=4.6)
    wall(k, (12, 50), (-12, 50), 0, 30, "#a84a80", (0, -2.0), [(12.0, 2.4, 2.6, 0.0)], seed=21, base=3.6, first=4.6)
    # the way over the roofs: ramp of a transporter, wagon, van, bus, van, stairs
    k.slope((0, 0.0, 6.2), (0, 1.5, 11.0), 1.9, ("checker", "#ffd98a"), ("tin", "#b8482e")); k.mass(-1.0, 1.15, 11.0, 1.0, 1.5, 12.05, ("tin", "#b8482e"), ("checker", "#ffd98a"), solid=True, name="metal ramp", under=True)
    for kind, z, c in ROW:
        pt.car(k, kind, 0, z, 0, c)
    k.slope((0, 1.52, 14.7), (0, 2.08, 17.9), 1.15, ("planks", "#ffc890"), ("planks", "#a8603a"), 0.10); k.slope((0, 2.08, 21.7), (0, 2.88, 25.3), 1.15, ("planks", "#ffc890"), ("planks", "#a8603a"), 0.10); k.slope((0, 2.08, 37.7), (0, 2.88, 34.9), 1.15, ("planks", "#ffc890"), ("planks", "#a8603a"), 0.10); pt.stairs(k, (0, 0, 46.0), (0, 2.08, 41.4), 1.7, ("checker", "#ffd98a"), rails=True)
    for kind, x, z, yaw, c in (("sedan", -6.4, 10.0, 3, "#ffc23a"), ("bubble", -6.0, 15.6, -5, "#f4ead8"), ("pickup", -6.3, 21.4, 2, "#4fb87a"), ("sedan", -6.0, 28.4, -3, "#ffc23a"), ("wagon", -6.3, 34.6, 4, "#c85ac0"), ("bubble", -6.1, 40.4, 8, "#e8443a"),
                               ("bus", 6.3, 8.6, 0, "#2fa8b8"), ("sedan", 6.0, 18.4, -4, "#e8443a"), ("bubble", 6.4, 23.8, 6, "#ffb0c8"), ("wagon", 6.1, 29.4, -2, "#f08a3a"), ("sedan", 6.3, 36.0, 3, "#ffc23a"), ("pickup", 6.0, 42.4, -5, "#5a7ae0")):
        pt.car(k, kind, x, z, yaw, c)
    k.spot("van", -6.2, 3.6, 0); k.marks("start", [(-3.2, 2.2, 10), (-2.2, 2.2, 10), (-3.2, 3.6, 10), (-2.2, 3.6, 10)]); k.spot("exit", 0, 48.6, 0)
    k.spots("item", [(0, 1.5, 13.2, 180), (0, 2.88, 30, 180), (-10.4, 0.14, 24.6, 90), (10.5, 0.14, 33.0, 270)]); k.spots("foe", [(0, 2.88, 27.0, 180), (0, 2.88, 33.5, 180), (3.1, 0, 25, 200), (-3.1, 0, 31, 170), (3.1, 0, 38, 200), (-3.1, 0, 44, 170), (0, 2.08, 39.5, 180), (3.2, 0, 14, 210)])
    k.airs("high", [(-7, 9, 24, 150), (7, 10, 30, 210), (0, 13, 36, 180), (-8, 14, 40, 160), (8, 8, 18, 230), (0, 10, 44, 180), (-6, 16, 32, 170), (6, 15, 42, 190)])
    k.line("taxi", [(-3.1, 0, 46), (-3.1, 0, 26), (-3.1, 0, 5)], 5); k.line("taxib", [(3.1, 0, 5), (3.1, 0, 26), (3.1, 0, 46)], 5); k.line("walk", [(-10.4, 0.2, 25.2), (-3.1, 0, 25.0), (3.1, 0, 25.6), (10.4, 0.2, 26.2)], 4); k.line("walkb", [(10.4, 0.2, 45.0), (3.1, 0, 45.6), (-3.1, 0, 45.2), (-10.4, 0.2, 44.6)], 4)
    k.spot("gift", 0, 39.6, 180, 2.08); k.spots("car", [(0, 1.5, 13.2, 0), (0, 2.08, 20.0, 0), (0, 2.88, 27.6, 0), (0, 2.88, 33.4, 0), (0, 2.08, 40.6, 0), (6.3, 2.86, 8.6, 0), (6.1, 1.5, 28.6, 0), (-6.3, 1.5, 33.8, 0), (-6.4, 1.45, 9.8, 0), (6.0, 1.45, 18.2, 0)], loose=True)
    k.mass(-12.0, 4.6, 43.9, -7.1, 4.9, 48.6, ("tin", "#ffc23a"), ("planks", "#ffd0a0"), ("tin", "#e8443a"), solid=True, name="wood canopy", under=True, step=1.8)      # the canopy of a grand hotel: the first landing of the first hook
    for z in (44.2, 48.3):
        k.P(mf.box(0.16, 4.5, 0.16).move(-7.35, 0.1, z), "#ffe0a0"); k.block((-7.35, 2.3, z), (0.24, 4.6, 0.24), "metal post")
    for z in np.arange(44.3, 48.5, 0.6):
        k.glow(octa((-7.04, 4.75, z), 0.09), "#fff0c0", 1.3)
    hook9(k, 1, (-9.2, 7.4, 46.2), (-9.2, 4.9, 46.2, 90), 90, wall=(-11.3, 46.2), home="gift"); hook9(k, 2, (0, 3.9, 47.3), (0, 0, 47.3, 0), 180, wall=(0, 49.55)); k.spots("perch", [(0, 2.88, 31.8, 180), (0, 2.08, 20.0, 180), (0, 1.5, 13.0, 0), (6.3, 2.86, 8.6, 200)]); k.spots("cover", [(-3.0, 0, 13.4, 0), (3.0, 0, 21.5, 0), (-3.0, 0, 36.5, 0), (3.0, 0, 41.0, 0)])


# =============================================================================================== 02 ALLEY GATOR
def r02(k, key):
    x0, z0, x1, z1 = BOX[key]; slab(k, x0, z0, x1, z1, 0.0, top=("asphalt", "#4a78a8")); I = ("checker", "#8ae0d0")
    wall(k, (-2.5, 68), (-2.5, z0), 0, 17, "#c0487a", seed=31, first=4.0, base=4, look="brick", pitch=3.0); wall(k, (-2.5, z1), (-2.5, 68), 0, 18, "#8a4ab0", seed=32, first=4.2, base=4, look="brick", pitch=3.0); wall(k, (2.5, z0), (2.5, 71), 0, 18, "#a84a9a", seed=33, first=4.4, base=4, look="brick", pitch=3.0); wall(k, (2.5, 71), (2.5, z1), 0, 17, "#c05a5a", seed=34, first=4.1, base=4, look="brick", pitch=3.0)
    wall(k, (-2.5, z0), (2.5, z0), 0, 17, "#b0507a", (0, 0), [(2.5, 2.4, 2.6, 0)], look="brick", seed=35, wins=False); wall(k, (2.5, z1), (-2.5, z1), 0, 20, "#b0507a", (0, 0), [(2.5, 2.0, 2.6, 11.0)], look="brick", seed=36, wins=False)
    pt.stairs(k, (1.6, 0, 56.0), (1.6, 3.7, 62.0), 1.5, I, rails=-1); slab(k, x0, 62.0, x1, 65.5, 3.7, 0.16, I, ("tin", "#2a8a90"), under=True, name="metal landing"); pt.stairs(k, (-1.6, 3.7, 65.5), (-1.6, 7.4, 71.5), 1.5, I, rails=1); slab(k, x0, 71.5, x1, 75.0, 7.4, 0.16, I, ("tin", "#2a8a90"), under=True, name="metal landing"); pt.stairs(k, (1.6, 7.4, 75.0), (1.6, 11.0, 81.0), 1.5, I, rails=-1); slab(k, x0, 81.0, x1, z1, 11.0, 0.2, I, ("tin", "#2a8a90"), under=True, name="metal landing")
    k.rail((-2.4, 3.7, 62.05), (-1.3, 3.7, 62.05)); k.rail((-0.75, 3.7, 65.45), (2.4, 3.7, 65.45)); k.rail((2.4, 7.4, 71.55), (1.3, 7.4, 71.55)); k.rail((0.75, 7.4, 74.95), (-2.4, 7.4, 74.95)); k.rail((-2.4, 11.0, 81.05), (0.75, 11.0, 81.05))
    k.marks("start", [(-1.3, 51.8, 0), (-0.3, 51.8, 0), (-1.3, 53.0, 0), (-0.3, 53.0, 0)]); k.spot("exit", 0, 85.4, 0, 11.0); k.spots("item", [(-1.7, 7.2, 57.4, 0), (1.6, 3.7, 64.6, 180), (-1.7, 7.4, 74.0, 0), (1.7, 11.0, 82.6, 270)])
    k.spots("foe", [(-1.2, 0, 61, 180), (-1.2, 0, 67, 180), (1.0, 0, 72, 180), (-1.0, 0, 78, 180), (0, 3.7, 64.2, 180), (0, 7.4, 73.4, 180), (0, 11, 82.4, 180), (1.2, 0, 83, 180)]); k.airs("high", [(-1.2, 5.2, 61, 180), (1.2, 7.5, 66, 180), (0, 9.5, 69, 180), (1.0, 11, 73, 180), (-1.2, 11.8, 77, 180), (0, 14, 82, 180), (1.0, 5.6, 57, 180), (-1.2, 14.5, 71, 180)])
    k.spots("lid", [(-1.75, 0, 57.2, 90), (-1.75, 0, 64.0, 90), (1.7, 0, 68.6, 270), (-1.75, 0, 75.6, 90), (1.7, 3.7, 62.9, 270), (-1.7, 7.4, 72.3, 90)]); 
    for z0_, z1_, y_, c_ in ((56.4, 59.6, 7.2, "#e8683a"), (76.5, 79.5, 14.2, "#e84a8a")):      # two bridges somebody has nailed from house to house
        slab(k, x0, z0_, x1, z1_, y_, 0.16, ("planks", "#ffc890"), ("tin", c_), under=True, name="wood bridge"); [k.P(mf.box(4.9, 0.30, 0.10).move(0, y_ - 0.26, z), c_) for z in (z0_ + 0.05, z1_ - 0.05)]
    k.rail((-2.4, 7.2, 56.5), (2.4, 7.2, 56.5), tint="#ffd0a0"); wall(k, (-13, 50.42), (13, 50.42), 15.0, 30.6, "#7a5ac8", seed=37, first=2.0, solid=False, step=5.2, lit=0.7, base=0.0)
    hook9(k, 1, (0, 6.2, 64.1), (0, 3.7, 63.8, 0), 180, wall=(2.45, 64.1), home="start1"); hook9(k, 2, (0, 9.8, 58.2), (0, 7.2, 58.2, 0), 0, wall=(-2.45, 58.2)); hook9(k, 3, (0, 9.9, 73.4), (0, 7.4, 73.2, 0), 180, wall=(2.45, 73.4)); hook9(k, 4, (0, 16.7, 78.1), (0, 14.2, 78.0, 0), 180, wall=(-2.45, 78.1)); hook9(k, 5, (0, 13.7, 84.2), (0, 11.0, 83.9, 0), 180, wall=(2.45, 84.2)); k.airs("outside", [(0, 16.5, 58, 180), (0, 17, 68, 180), (0, 17.5, 79, 180)]); k.marks("steam", [(0.2, 59.4, 0), (-0.4, 69.8, 0), (0.6, 79.6, 0)], loose=True)


# =============================================================================================== 03 OVER THE TOP
ROOFS3 = {"a": (-13, 87, 13, 104, 0.0, "#c85a8a"), "b": (-30, 94, -15, 116, 2.5, "#7a5ac8"), "c": (16, 91, 30, 112, -2.0, "#d8784a"), "d": (-9, 107.5, 10, 120, 1.5, "#b04a98"), "e": (-28, 134, -12, 150, 2.5, "#d85a6a"), "f": (-8, 134, 12, 148, 0.0, "#6a5ad0"), "g": (16, 131, 30, 154, 3.5, "#c04a78"), "h": (-16, 151, 13, 167, 0.0, "#c8783a")}


def roof9(k, x0, z0, x1, z1, y, color, foot=-15.0, faces="nsew", seed=0, top=("tar", "#8a7ad8"), lit=0.6):
    """A roof to walk on, and its house below."""
    k.mass(x0, y - 0.5, z0, x1, y, z1, ("tin", "#e8c8f0"), top, ("tin", "#5a4ab0"), solid=True, name="stone roof", step=2.0, under=True); pt.house(k, x0 + 0.15, z0 + 0.15, x1 - 0.15, z1 - 0.15, foot, y - 0.45, color, faces=faces, seed=seed, roof=None, lit=lit, sills=2, trim="#5a4ab0", first=1.6); k.block(((x0 + x1) / 2, (foot + y - 0.5) / 2, (z0 + z1) / 2), (x1 - x0 - 0.3, y - 0.5 - foot, z1 - z0 - 0.3), "stone house")


TOPS = (("tar", "#a080e8"), ("tar", "#48b0b8"), ("planks", "#f0905a"), ("tar", "#d870b0"), ("tar", "#6a88f0"), ("planks", "#e8a860"), ("tar", "#b868d0"), ("tar", "#50a8b0"))      # every roof its own color


def r03(k, key):
    for i, (q, (x0, z0, x1, z1, y, c)) in enumerate(ROOFS3.items()):
        roof9(k, x0, z0, x1, z1, y, c, seed=40 + i, top=TOPS[i])
    P = ("planks", "#ffc890"); S = ("planks", "#a8603a"); k.slope((0, 0, 103.0), (0, 1.5, 107.8), 2.2, P, S, 0.14, True); k.slope((-10.5, 0, 99), (-15.5, 2.5, 99), 2.2, P, S, 0.14, True); k.slope((16.4, -2.0, 97), (12.2, 0, 97), 2.2, P, S, 0.14, True)
    k.mass(-22.6, 2.3, 115.8, -20.2, 2.5, 134.2, ("tin", "#e84a6a"), ("checker", "#ffd98a"), solid=True, name="metal bridge", under=True, step=2.0); [k.rail((x, 2.5, 116.0), (x, 2.5, 134.0), tint="#ffd0a0") for x in (-22.55, -20.25)]
    k.slope((-6.6, 0, 141), (-12.4, 2.5, 141), 2.2, P, S, 0.14, True); k.slope((-14.3, 0, 155.4), (-14.3, 2.5, 149.6), 2.2, P, S, 0.14, True); k.mass(1.0, -0.2, 147.8, 3.4, 0.0, 151.2, S, P, solid=True, name="wood bridge", under=True); k.slope((9.0, 0, 142), (16.4, 3.5, 142), 2.2, P, S, 0.14, True)
    wall(k, (-13, 87.05), (13, 87.05), 0, 8.6, "#a84a80", (0, 0), [(13.0, 2.0, 2.6, 0)], seed=50, first=4.4, base=3.9, lit=0.8)
    k.mass(-1.9, 2.95, 87.06, 1.9, 3.15, 88.6, ("tin", "#ffd0a0"), ("tar", "#8a7ad8"), solid=True, name="metal roof", under=True)
    wall(k, (2.95, 86.4), (2.95, 50.6), -11, 5.6, "#8a4ab0", seed=51, first=2.0, solid=False, step=5.2, lit=0.6); wall(k, (-2.95, 50.6), (-2.95, 86.4), -11, 5.6, "#c0487a", seed=52, first=2.0, solid=False, step=5.2, lit=0.6)      # the alley from outside
    # the station of the night train: a hall with an arch and a clock that has given up
    for s in (-1, 1):
        k.mass(min(s * 1.25, s * 6.5), 0, 164.4, max(s * 1.25, s * 6.5), 5.2, 167.0, ("tin", "#2fa8a8"), ("tar", "#8a7ad8"), name="metal station")
    k.mass(-6.5, 5.2, 164.0, 6.5, 6.0, 167.0, ("tin", "#ffd0a0"), ("tar", "#8a7ad8"), name="metal station", under=True); k.mass(-1.25, 2.45, 164.4, 1.25, 5.2, 167.0, ("tin", "#2fa8a8"), None, name="metal station", under=True)
    for x, z, y, r, h, legs, c in ((-24.5, 99.5, 2.5, 2.4, 3.6, 2.8, (1, 0.9, 1.0)), (24.0, 106.5, -2.0, 2.2, 3.4, 3.2, (0.85, 1.0, 1.2)), (-25.6, 145.2, 2.5, 2.2, 3.4, 2.6, (1.1, 0.95, 0.8)), (24.5, 148.5, 3.5, 2.5, 3.8, 2.8, (0.95, 0.9, 1.15)), (8.0, 159.0, 0.0, 2.2, 3.4, 3.4, (1.0, 0.85, 0.95))):
        pt.tank9(k, x, z, y, r, h, legs, c)
    k.marks("start", [(-1.4, 90.8, 0), (-0.2, 90.8, 0), (-1.4, 92.0, 0), (-0.2, 92.0, 0)]); k.spot("exit", 0, 163.4, 0); k.spots("item", [(11.0, 0, 89.0, 300), (-28.0, 2.5, 114.0, 60), (28.0, 3.5, 133.0, 220), (-26.5, 2.5, 136.0, 40)])
    k.spots("foe", [(4, 1.5, 116, 180), (-6.4, 1.5, 115.6, 180), (22, -2, 95, 260), (-18, 2.5, 112, 120), (0, 0, 138, 180), (8, 0, 146, 200), (-18, 2.5, 146, 150), (-6, 0, 158, 170)]); k.airs("high", [(-20, 10, 104, 140), (20, 8, 102, 230), (0, 12, 112, 180), (-10, 11, 127, 170), (12, 12, 127, 190), (0, 13, 143, 180), (22, 13, 140, 210), (-20, 12, 142, 160)])
    pt.scaffold9(k, -5.6, 110.6, 1.5, 8.0); k.rail((-7.7, 8.0, 108.5), (-3.5, 8.0, 108.5), tint="#ffd0a0"); k.rail((-7.7, 8.0, 108.5), (-7.7, 8.0, 109.6), tint="#ffd0a0")      # the highest place: everybody wants to see the gorilla
    hook9(k, 1, (18.4, 3.2, 100.9), (18.1, 0.2, 101.0, 320), 270, post=(20.9, 101.8, -2.0), home="start1"); hook9(k, 2, (2.0, 6.4, 115.9), (2.2, 1.5, 115.7, 270), 120, post=(0.4, 117.9, 1.5)); hook9(k, 3, (-18.0, 7.4, 108.4), (-17.6, 2.5, 108.5, 60), 90, post=(-20.2, 109.4, 2.5)); hook9(k, 4, (-5.6, 10.8, 110.8), (-5.6, 8.0, 110.8, 90), 270, post=(-7.6, 112.6, 8.0))
    hook9(k, 5, (7.7, 6.3, 117.7), (7.4, 1.5, 117.4, 120), 240, post=(9.2, 119.2, 1.5));
    k.mass(16.05, -2.0, 99.0, 20.1, 0.2, 103.0, ("tin", "#ff8a6a"), ("planks", "#ffd0a0"), ("tin", "#e8443a"), solid=True, name="wood hotel", step=2.0)      # a hotel for pigeons: 24 rooms, all taken
    for s, n in (((18.075, 98.96), (0, 0, -1)), ((20.14, 101.0), (1, 0, 0))):
        for i in range(12):
            u = (i % 6 - 2.5) * 0.62; k.card("win:%d" % ((i * 5 + (n[0] > 0) * 7) % 24), (s[0] + (u if n[2] else 0), (-1.35, -0.5)[i // 6], s[1] + (0 if n[2] else u)), n, 0.46, 0.62); k.T("brass", mf.box(0.5, 0.04, 0.16) .move(s[0] + (u if n[2] else 0.06), (-1.72, -0.87)[i // 6], s[1] + (-0.06 if n[2] else u)), "#ffe0a0")
    hook9(k, 6, (19.8, 3.2, 109.4), (19.4, -2.0, 109.6, 0), 300, post=(21.6, 108.0, -2.0))
    k.T("iron", mf.box(0.12, 2.5, 0.12).move(-3.6, 8.0, 108.7), "#ff7a5a"); k.glow(mf.sphere(0.2, 8, 6).move(-3.6, 10.6, 108.7), "#fff0c0", 1.3); k.halo((-3.6, 10.6, 108.7), 1.3, "#ffb45a", 0.45); k.lamp((-4.2, 10.4, 109.3), "#ffb45a", 30.0, 10.0)
    MA, MB = (22.6, 111.4, -2.0), (17.4, 131.9, 3.5)
    for x, z, y in (MA, MB):                                                 # a cable over the street, and a ring in its middle
        k.P(mf.box(0.24, 11.4 - y, 0.24).move(x, y, z), "#ff7a5a"); k.block((x, (11.4 + y) / 2, z), (0.3, 11.4 - y, 0.3), "metal mast"); k.glow(octa((x, 11.7, z), 0.2), WEAK, 1.3)
    hook9(k, 7, (20.0, 9.0, 121.7), None, 180, line=((22.6, 11.2, 111.4), (17.4, 11.2, 131.9))); hook9(k, 8, (19.2, 8.4, 134.6), (19.0, 3.5, 134.4, 0), 180, post=(17.0, 136.2, 3.5), home="hook7"); hook9(k, 9, (10.5, 4.9, 154.3), (10.8, 0, 154.0, 300), 30, post=(11.9, 156.2, 0))
    k.spots("roof", [(3.0, 0, 98.0, 0), (-20.0, 2.5, 105.0, 90), (23.0, 3.5, 141.0, 270), (-5.0, 0, 159.0, 0)]); k.airs("sign", [(-8.6, 0, 96.4, 0), (7.8, 0, 99.4, 0), (5.5, 0, 136.7, 180), (-3.5, 0, 153.7, 180)]); k.spots("stand", [(-28, 2.5, 96, 120), (28, -2, 110, 240), (-8, 1.5, 119, 160), (10, 0, 135, 200), (25.6, 3.5, 152.6, 200), (-15, 0, 165.8, 160)])
    k.airs("rope", [(-14.2, 2.7, 104.0, 90), (15.2, -1.8, 107.0, 270), (-15.4, 2.7, 133.2, 180), (2.0, 0.2, 133.2, 180), (26.0, 3.7, 130.2, 180), (15.2, 3.7, 149.5, 270)]); k.spots("cover", [(-8.6, 0, 95.5, 0), (7.8, 0, 98.5, 0), (4.2, 1.5, 110.4, 0), (5.5, 0, 137.6, 0), (-20.5, 2.5, 139.5, 0), (-3.5, 0, 154.6, 0)]); k.spots("safe", [(0, 0, 100, 0), (-19, 2.5, 110, 0), (22, -2, 95, 300), (0, 1.5, 113.5, 0), (-16.5, 2.5, 143, 90), (0, 0, 144, 0), (20, 3.5, 136, 270), (0, 0, 156, 0)]); k.mark("king", 23, 203, 192, y=-12.0, loose=True); k.airs("outside", [(-45, 12, 128, 90), (45, 14, 128, 270), (20, 30, 190, 180)])


# =============================================================================================== 04 EXPRESS YOURSELF
def r04(k, key):
    x0, z0, x1, z1 = BOX[key]; F = ("checker", "#6ad8c8"); T_, CR = "#1f9a9a", "#ffe8c8"; slab(k, x0, z0, x1, z1, 0.0, 0.3, F, ("tin", "#146878"), 1.8, "metal floor", under=True)
    cars = ((z0, 185.0), (186.2, 203.0), (204.2, 217.4))
    for i, (a, b) in enumerate(cars):
        L = b - a; m = (a + b) / 2
        for s in (-1, 1):
            q0, q1 = sorted((s * 1.50, s * 1.60)); k.mass(q0, 0, a, q1, 0.92, b, ("tin", T_), ("tin", CR), solid=False, step=1.8); k.block((s * 1.56, 1.3, m), (0.12, 2.6, L), "metal wall"); k.mass(q0, 2.02, a, q1, 2.62, b, ("tin", CR), None, ("tin", CR), solid=False, step=1.8, under=True); n = int(L // 2.0); w = L / n
            for j in range(n + 1):
                k.P(mf.box(0.12, 1.12, 0.16).move(s * 1.54, 0.91, a + w * j), CR)
            k.T("brass", mf.beam((s * 1.12, 1.98, a + 0.4), (s * 1.12, 1.98, b - 0.4), 0.05, 0.05)); [k.T("brass", rod((s * 1.12, 1.98, z), (s * 1.12, 2.6, z), 0.02)) for z in np.arange(a + 1.4, b - 0.6, 3.0)]
        k.mass(x0, 2.60, a, x1, 2.75, b, ("tin", CR), None, ("tin", "#fff0d8"), solid=True, name="metal ceiling", step=1.8, under=True)
        for z in np.arange(a + 2.0, b - 1.0, 3.4):
            k.glow(mf.box(0.34, 0.05, 1.7).move(0, 2.54, z), "#fff4d8", 1.15); k.lamp((0, 2.3, z), ("#fff0d0", "#d8fff0", "#ffd8e8")[i], 4.2, 5.0)
        for z in (a + 0.06, b - 0.06):                                       # ends of the cars
            w_, h_ = (2.32, 2.24) if z < z0 + 1 else (1.2, 2.1)               # door_train is 1.2 x 2.1
            for s in (-1, 1):
                k.P(mf.box(1.52 - w_ / 2, 2.6, 0.12).move(s * (w_ / 2 + 1.52) / 2, 0, z), T_); k.block((s * (w_ / 2 + 1.52) / 2, 1.3, z), (1.52 - w_ / 2, 2.6, 0.12), "metal wall"); w_ < 2 and k.P(mf.box(0.05, h_, 0.16).move(s * (w_ / 2 + 0.025), 0, z), GRAB)
            k.P(mf.box(w_ + 0.04, 2.6 - h_, 0.12).move(0, h_, z), T_); w_ < 2 and k.block((0, (h_ + 2.6) / 2, z), (w_, 2.6 - h_, 0.12), "metal wall")
        i < 2 and [(k.P(mf.box(0.10, 2.6, 1.2).move(s * 1.2, 0, b + 0.6), "#3a2a6a"), k.block((s * 1.24, 1.3, b + 0.6), (0.16, 2.6, 1.24), "rubber wall")) for s in (-1, 1)]; i < 2 and (k.P(mf.box(2.5, 0.12, 1.2).move(0, 2.5, b + 0.6), "#3a2a6a"), k.block((0, 2.6, b + 0.6), (2.6, 0.2, 1.24), "rubber wall"))
    for s in (-1, 1):                                                        # the last platform: a roof on two posts, a rail, a lantern, and the city runs away from you
        k.rail((s * 1.5, 0, 217.5), (s * 1.5, 0, 221.3), tint="#ffd0a0"); k.T("brass", mf.box(0.09, 2.6, 0.09).move(s * 1.5, 0, 219.4)); k.glow(mf.sphere(0.13, 7, 5).move(s * 1.42, 2.1, 219.4), ("#ff4a5a", "#5affa0")[s > 0], 1.3); k.halo((s * 1.42, 2.1, 219.4), 0.9, ("#ff4a5a", "#5affa0")[s > 0], 0.4)
    k.mass(x0, 2.60, 217.4, x1, 2.75, 219.6, ("tin", CR), None, ("tin", "#fff0d8"), solid=True, name="metal ceiling", step=1.8, under=True); k.lamp((0, 2.2, 219.2), "#ffd8a0", 6.0, 6.0); k.mark("backdoor", 0, 217.34, 0, y=0.0, loose=True); k.mark("deck", 0, 219.3, 0); k.marks("car", [(0, 176.2, 0), (0, 194.6, 0), (0, 210.8, 0)], loose=True); k.airs("door", [(0, 0, z, 0) for z in (184.94, 186.26, 202.94, 204.26)])
    SEAT = [(-1, 170.6, 2.4), (1, 173.4, 2.4), (-1, 177.4, 2.4), (1, 180.6, 2.4), (1, 188.6, 2.4), (-1, 191.6, 2.4), (1, 195.2, 2.4), (-1, 199.0, 2.4), (-1, 206.6, 2.4), (1, 210.0, 2.4), (-1, 213.6, 2.4), (1, 215.8, 2.4)]
    for s, z, L in SEAT:
        with k.here(s * 1.5, z, -90 * s):
            k.P(mf.box(L, 0.10, 0.52).move(0, 0.42, 0.27), "#e8453a"); k.card("seat9", (0, 0.525, 0.27), (0, 1, 0), L, 0.5, up=(0, 0, -1)); k.P(mf.box(L, 0.42, 0.40).move(0, 0, 0.20), "#146878"); k.card("seat9", (0, 0.80, 0.075), (0, 0, 1), L, 0.46); k.block((0, 0.26, 0.27), (L, 0.52, 0.54), "cloth seat")
    k.marks("start", [(-0.5, 168.7, 0), (0.5, 168.7, 0), (-0.5, 169.8, 0), (0.5, 169.8, 0)]); k.spot("exit", 0, 220.4, 0); k.spots("item", [(0.9, 0, 178.4, 180), (-0.9, 0, 188.2, 180), (0.9, 0, 199.6, 180), (-0.9, 0, 218.2, 180)])
    k.spots("foe", [(0.5, 0, 177.6, 180), (0, 0, 183.6, 180), (-0.4, 0, 189.4, 180), (0.4, 0, 193.4, 180), (0, 0, 201.4, 180), (0, 0, 207.6, 180), (0.4, 0, 213.4, 180), (0, 0, 218.4, 180)]); k.airs("high", [(0, 1.9, z, 180) for z in (175, 182, 188, 194, 200, 207, 212, 218)])
    k.airs("outside", [(4.5, 1.6, 176, 270), (-4.5, 1.6, 194, 90), (4.5, 1.6, 212, 270)]); k.airs("strip", [(0, 0, 194.5, 0), (0, 0, 134.5, 0), (0, 0, 74.5, 0)]); k.marks("gap", [(0, 185.6, 0), (0, 203.6, 0)]); k.airs("lever", [(1.42, 1.25, 184.2, 270), (1.42, 1.25, 202.2, 270)])


# =============================================================================================== 05 LAUNDROMAT RUSH
WASH = [(-3.95, z, 90) for z in (224.6, 225.7, 226.8, 229.4, 230.5, 233.0)] + [(3.95, z, 270) for z in (224.2, 225.3, 226.4, 232.4, 233.5)]


def r05(k, key):
    for x, z, yaw in WASH:                                                   # the machines below are Props; the dryers above them stand still
        with k.here(x, z, yaw):
            k.block((0, 1.62, -0.06), (1.04, 0.98, 0.86), "metal washer"); k.boxed(1.02, 0.96, 0.84, "washer9:%d" % (int(z * 10) % 2), 0, 1.14, -0.08)
    k.spots("washer", [(x, 0, z, yaw) for x, z, yaw in WASH], loose=True)
    with k.here(0, 229.4, 90):
        k.counter(4.6, 1.05, 1.0, ("tin", "#ff8ab8"), ("tin", "#fff4e0"))
    k.marks("start", [(-0.6, 223.2, 0), (0.6, 223.2, 0), (-0.6, 224.3, 0), (0.6, 224.3, 0)]); k.mark("exit", 0, 234.9, 0); k.marks("item", [(-2.4, 223.4, 30), (2.6, 223.2, 330), (-2.8, 235.0, 150), (2.8, 235.0, 210)]); k.marks("foe", [(-2.0, 228.4, 180), (2.0, 228.0, 180), (-2.0, 231.4, 180), (2.1, 231.6, 180), (-1.6, 233.6, 180), (1.6, 233.6, 180), (0, 232.9, 180), (2.7, 229.8, 250)])
    k.airs("high", [(-2, 2.6, 226, 180), (2, 2.6, 226, 180), (0, 2.8, 229, 180), (-2, 2.6, 231, 180), (2, 2.6, 231, 180), (0, 2.7, 233, 180), (-2.6, 2.5, 234, 160), (2.6, 2.5, 234, 200)]); k.mark("hydra", 3.0, 229.0, 270); k.mark("hole", 4.5, 229.0, 270, y=0.0, loose=True); k.mark("tap", -4.18, 228.1, 90, y=1.2, loose=True); k.mark("outside1", 5.6, 229.0, 270, y=0.3, loose=True); k.airs("soap", [(0, 0.95, 229, 0)]); k.marks("jet", [(-2.2, 226.0, 90), (-2.2, 229.0, 90), (-2.2, 232.0, 90)])
    for z in (224.6, 229.0, 233.4):
        k.tube_lamp((-1.3, 3.28, z), (1.3, 3.28, z), ("#ffd8ec", "#fff4e0", "#d0fff4")[int((z - 224) // 4)], 6.0, 8.0)


# =============================================================================================== 06 TRAFFIC JAM
def r06(k, key):
    x0, z0, x1, z1 = BOX[key]; cz = 264.5; slab(k, x0, z0, x1, z1, 0.0, step=2.6)
    for q in ((x0, z0, 10.4, 250.9), (21.6, z0, x1, 250.9), (x0, 278.1, -21.6, z1), (-10.4, 278.1, x1, z1)):
        pave(k, *q, color="#8a6ae0")
    H = lambda a, b, y1, c, tilt, seed, holes=(): wall(k, a, b, 0, y1, c, tilt, holes, seed=seed, first=4.4, base=4.0)                                  # noqa: E731
    H((x0, z0 + 0.1), (-8, z0 + 0.1), 20, "#c84a6a", (0, 2.2), 60); H((-8, z0 + 0.1), (10.4, z0 + 0.1), 14, "#d8688a", (0, 1.6), 61, [(8.0, 2.4, 2.6, 0)]); H((21.6, z0 + 0.1), (x1, z0 + 0.1), 24, "#8a4ac0", (0, 2.4), 62)
    H((-21.6, z1 - 0.1), (x0, z1 - 0.1), 22, "#3a8a8a", (0, -2.2), 63); H((10.5, z1 - 0.1), (-10.4, z1 - 0.1), 29, "#4a6ac8", (0, -1.0), 64, [(10.5, 2.0, 2.6, 0)]); H((x1, z1 - 0.1), (10.5, z1 - 0.1), 18, "#c8583a", (0, -2.0), 65)
    H((x0, 257.4), (x0, 236.5), 23, "#7a4ac8", (2.2, 0), 66); H((x0, z1), (x0, 271.6), 18, "#d8683a", (2.0, 0), 67); H((x1, 236.5), (x1, 257.4), 19, "#3a9a7a", (-2.0, 0), 68); H((x1, 271.6), (x1, z1), 25, "#c0487a", (-2.4, 0), 69)
    wall(k, (4.9, 236.4), (4.9, 222.4), 0, 13, "#5a6ad0", seed=70, first=1.4, solid=False, step=5.2, lit=0.6)                                              # the laundromat from the street
    C = [(13.5, 276.0), (-13.5, 276.0), (-13.5, 253.0), (13.5, 253.0)]
    for i, (x, z) in enumerate(C):                                           # four islands with a planter each: cover, and the place of a traffic light
        k.mass(x - 1.7, 0, z - 1.0, x + 1.7, 1.05, z + 1.0, ("brick", "#e85a6a"), ("pave", "#4aa86a"), name="stone planter")
    for x, z, yaw in ((0, 249.5, 90), (0, 279.8, 90)):
        with k.here(x, z, yaw):
            k.mass(-0.5, 0, -1.9, 0.5, 1.05, 1.9, ("tin", "#ffc23a"), ("tin", "#ffe8a0"), name="metal bench")
    k.marks("start", [(-0.6, 238.2, 0), (0.6, 238.2, 0), (-0.6, 239.4, 0), (0.6, 239.4, 0)]); k.mark("exit", 0, 290.8, 0); k.marks("item", [(-25.6, 239.6, 45), (22.6, 240.2, 300), (-23.4, 290.4, 135), (25.4, 289.4, 225)]); k.mark("boss", 0, cz, 180); k.mark("jar", 0, cz, 180, y=0.0, loose=True); k.mark("stage", 0, 282.6, 180); k.mark("gift", 0, 285.6, 180)
    for i, (x, z, yaw, y_, t_, q_, p_) in enumerate(((24.2, 248.0, 315, 0.14, "#e8443a", 0, (-1.9, -1.6)), (-19.4, 247.0, 30, 0.14, "#1f9a9a", 6, (1.9, -1.6)), (-24.6, 281.6, 100, 0.14, "#e87a2a", 1, (1.9, -1.6)), (19.2, 284.2, 200, 0.14, "#7a4ac8", 3, (-1.9, -1.6)))):      # four stalls with a roof to stand on
        pt.stall9(k, x, z, yaw, y_, tint=t_, q=q_, goods=i % 2); a_ = math.radians(yaw); c_, s_ = math.cos(a_), math.sin(a_); hook9(k, i + 1, (x, y_ + 5.9, z), (x, y_ + 3.3, z, yaw), yaw, post=(x + p_[0] * c_ + p_[1] * s_, z - p_[0] * s_ + p_[1] * c_, y_ + 3.3), home="any")
    k.airs("lane", [(-44, 0, 261.2, 90), (44, 0, 267.8, 270), (-16, 0, 312, 180), (16, 0, 216, 0)])
    k.marks("foe", [(9, 281, 200), (-9, 281, 160), (18.6, 268, 260), (-18.6, 268, 100), (18.6, 258, 280), (-18.6, 258, 80), (7, 256, 200), (-7, 256, 160)]); k.ring("orbit", 10, (0, cz), 14.0, 4.5, alt=2.5); k.airs("high", [(-20, 9, 262, 90), (20, 10, 262, 270), (0, 12, 282, 180), (-16, 11, 280, 140), (16, 12, 280, 220), (-18, 8, 248, 40), (18, 9, 248, 320), (0, 14, 270, 180)])
    k.marks("cover", [(13.5, 277.8, 180), (-13.5, 277.8, 180), (-13.5, 251.2, 0), (13.5, 251.2, 0), (0, 248.2, 0), (0, 281.2, 180)]); L = [(-9.4, 274.0, 135), (9.4, 274.0, 225), (-9.4, 255.0, 45), (9.4, 255.0, 315)]; k.marks("light", L, loose=True)
    k.line("lanew", [(-44, 0, 261.2), (-28, 0, 261.2), (-14, 0, 261.8), (0, 0, cz), (14, 0, 261.8), (44, 0, 261.2)], None, None); k.line("lanee", [(44, 0, 267.8), (28, 0, 267.8), (14, 0, 267.2), (0, 0, cz), (-14, 0, 267.2), (-44, 0, 267.8)]); k.line("lanen", [(-16, 0, 312), (-16, 0, 290), (-13, 0, 277), (0, 0, cz), (11, 0, 254), (16, 0, 240), (16, 0, 216)]); k.line("lanes", [(16, 0, 216), (16, 0, 240), (13, 0, 252), (0, 0, cz), (-11, 0, 275), (-16, 0, 290), (-16, 0, 312)])
    k.airs("outside", [(-40, 6, 264.5, 90), (40, 6, 264.5, 270), (-16, 6, 306, 180)])


# =============================================================================================== 07 GOING UP
def r07(k, key):
    G = "#ffc23a"; slab(k, -2.5, 293, 3.0, 299.05, 0.0, 0.3, ("checker", "#ffd98a"), ("tin", "#a8602a"), 1.8, "metal lift", under=True); k.mass(-2.5, 3.05, 293, 2.5, 3.25, 298.5, ("tin", "#a8602a"), None, ("tin", "#ffe0a0"), solid=True, name="metal lift", under=True)
    k.block((-2.0, -0.15, 303.75), (9.0, 0.3, 9.5), "wood floor"); k.block((-2.5, 2.3, 296), (0.16, 4.6, 6.0), "glass wall"); [k.block((2.5, 2.3, z), (0.16, 4.6, w), "glass wall") for z, w in ((293.75, 1.7), (297.6, 2.0))]; [k.block((x, 2.3, 293.1), (1.5, 4.6, 0.16), "glass wall") for x in (-1.75, 1.75)]; [k.block((s * 1.75, 2.3, 298.6), (1.7, 4.6, 0.16), "metal wall") for s in (-1, 1)]; k.block((0, 3.5, 298.6), (1.8, 2.2, 0.16), "metal wall")
    for x, z in ((-2.45, 293.15), (2.45, 293.15), (-2.45, 298.45), (2.45, 298.45), (-0.97, 298.5), (0.97, 298.5), (2.45, 294.46), (2.45, 296.74), (-1.2, 293.12), (1.2, 293.12)):
        k.T("brass", mf.box(0.14, 3.1, 0.14).move(x, 0, z), G)
    for y in (0.12, 1.0, 2.9):
        k.T("brass", mf.beam((-2.45, y, 293.2), (-2.45, y, 298.4), 0.07, 0.07), G); k.T("brass", mf.beam((2.45, y, 296.74), (2.45, y, 298.4), 0.07, 0.07), G)
    [k.P(mf.box(1.50, 3.05, 0.08).move(s * 1.72, 0, 298.56), "#8a2a4a") for s in (-1, 1)]; k.P(mf.box(1.94, 0.65, 0.10).move(0, 2.40, 298.55), "#8a2a4a")
    k.glow(mf.cylinder(0.5, 0.05, 14).move(0, 2.98, 295.8), "#fff0c8", 1.15); k.lamp((0, 2.7, 295.8), "#ffe0a0", 12.0, 7.0)
    k.marks("start", [(-0.7, 294.3, 0), (0.7, 294.3, 0), (-0.7, 295.4, 0), (0.7, 295.4, 0)]); k.mark("exit", 1.9, 295.6, 90, loose=True); k.mark("door", 0, 298.6, 0, y=0.0, loose=True); k.spots("party", [(0, 0, 303.0, 180), (-2, 0, 304.4, 170), (1.2, 0, 305.2, 190), (-4, 0, 303.4, 130), (-0.6, 0, 306.8, 180), (-3.2, 0, 306.8, 160)]); k.mark("panel", -1.0, 298.44, 180, y=1.25, loose=True); k.spots("item", [(-5.6, 0, 300.2, 60), (1.6, 0, 300.4, 300), (-5.6, 0, 307.4, 130), (1.6, 0, 307.4, 220)])
    k.spots("foe", [(0, 0, 303.0, 180), (-2, 0, 304.4, 170), (1.2, 0, 305.2, 190), (-4, 0, 303.4, 130), (-0.6, 0, 306.8, 180), (-3.2, 0, 306.8, 160), (-5.2, 0, 305.4, 130), (1.6, 0, 302.2, 200)]); k.airs("high", [(-1, 2.6, 302, 180), (-3, 2.6, 304, 160), (1, 2.6, 304, 190), (-5, 2.5, 302, 130), (0, 2.6, 306, 180), (-3, 2.6, 307, 170), (-5, 2.6, 307, 140), (1.6, 2.6, 307, 200)])
    k.airs("outside", [(-6.0, 1.6, 296, 90), (8.0, 1.6, 297.4, 270), (0, 1.6, 287, 0)]); k.mark("eye", -6.0, 295.8, 90, y=1.7, loose=True); k.mark("strip", 0, 298.7, 0, y=0.0, loose=True); k.airs("stop", [(0, 3.2 * n, 298.6, 0) for n in (6, 14, 22, 31, 40)])


# =============================================================================================== 08 WINDOW SEAT
def r08(k, key):
    k.block((8.6, -0.15, 295.6), (10.2, 0.3, 5.2), "metal dock"); k.block((28.5, -0.15, 295.6), (10.0, 0.3, 5.2), "metal dock"); L, R_ = 13.9, 23.3; W = ("planks", "#ffd0a0")
    slab(k, L, 294.4, R_, 297.4, 0.0, 0.18, W, ("tin", "#e8443a"), 1.6, "wood deck", under=True); k.block((18.6, -0.15, 298.0), (9.8, 0.3, 0.5), "metal deck") if False else None
    k.rail((L, 0, 294.45), (R_, 0, 294.45), tint="#ffd0a0"); k.rail((L, 0, 297.35), (R_, 0, 297.35), 0.92, tint="#ffd0a0")
    for x in (L + 0.25, R_ - 0.25):                                          # the frames the ropes hang on
        for z in (294.5, 297.3):
            k.T("iron", mf.box(0.12, 2.5, 0.12).move(x, 0, z), "#e8443a")
        k.T("iron", mf.beam((x, 2.5, 294.5), (x, 2.5, 297.3), 0.14, 0.14), "#e8443a"); k.glow(rod((x, 2.6, 295.9), (x, 40, 295.9), 0.035), "#3a2a6a")
    for i, x in enumerate((15.4, 21.8)):
        k.T("steel", mf.cylinder(0.24, 0.5, 9).rotate(z=90).move(x + 0.25, 2.2, 297.0)); k.mark("rope%s" % "LR"[i], x, 296.9, 0, y=1.35, loose=True)
    k.spots("start", [(5.4, 0, 294.6, 90), (5.4, 0, 296.4, 90), (6.6, 0, 294.6, 90), (6.6, 0, 296.4, 90)]); k.spot("exit", 32.0, 295.6, 90); k.spots("item", [(4.6, 0, 297.4, 120), (11.2, 0, 297.2, 200), (25.2, 0, 297.2, 160), (31.4, 0, 297.4, 230)])
    k.spots("foe", [(25.6, 0, 294.6, 270), (26.8, 0, 296.4, 270), (28.4, 0, 294.6, 270), (29.6, 0, 296.6, 270), (11.6, 0, 294.4, 90), (10.2, 0, 296.6, 90), (8.6, 0, 294.4, 90), (30.8, 0, 294.6, 270)]); k.airs("high", [(8, 5.5, 299.2, 150), (12, 3.5, 299.2, 160), (16, 6.5, 299.2, 175), (21, 6.0, 299.2, 185), (25, 3.5, 299.2, 200), (29, 5.5, 299.2, 210), (14, 9, 299.2, 170), (23, 9, 299.2, 190)])
    k.spot("deck", 18.6, 295.9, 0); k.mark("front", 18.6, 300.0, 180, y=1.6, loose=True); k.airs("window", [(x, 1.6, 299.9, 180) for x in (11.2, 14.3, 17.4, 20.5, 23.6, 26.7)]); k.mark("gatea", 13.6, 295.9, 90, y=0.0, loose=True); k.mark("gateb", 23.6, 295.9, 90, y=0.0, loose=True); k.line("heli", [(-20, 12, 282), (4, 6, 286), (18.6, 4, 287.5), (34, 6, 286), (58, 14, 280), (30, 20, 262), (0, 18, 264)], None); k.airs("neighbor", [(6.0, 1.0, 298.6, 150), (31.0, 1.0, 298.6, 210)]); k.airs("strip", [(19, 10, 300, 180), (19, -50, 300, 180), (19, -110, 300, 180)]); k.airs("outside", [(18.6, 4, 286, 0), (4, 8, 286, 20), (34, 8, 286, 340)])


# =============================================================================================== 09 SOUND CHECK
SPK = ((38.2, 311.8, 135), (59.8, 311.8, 225), (59.8, 290.2, 315), (38.2, 288.6, 45))


def r09(k, key):
    x0, z0, x1, z1 = BOX[key]; roof9(k, x0, z0, x1, z1, 0.0, "#a84a98", -16, top=("tar", "#9a6ad0"), seed=90)
    for i, (x, z, yaw) in enumerate(SPK):
        with k.here(x, z, yaw):
            k.mass(-2.0, 0, -1.1, 2.0, 0.7, 1.4, ("planks", "#ff9a5a"), ("planks", "#ffc890"), name="wood stage"); k.block((0, 4.0, -0.1), (3.4, 6.6, 1.8), "wood speaker")
            with k.here(0, -0.1, 0, 0.7):
                d4.speaker(k, 3.4, 6.6, 1.8, 2, ("#5a34a8", "#8a2a78", "#2a5aa8", "#a83a4a")[i])
            k.mark("speaker%d" % (i + 1), 0, 1.5, 0, y=3.6, loose=True); k.mark("outlet%d" % (i + 1), 2.6, 1.0, 0, y=1.1, loose=True); k.T("steel", mf.box(0.8, 1.7, 0.3).move(2.6, 0, 0.8), "#7dffd0"); k.block((2.6, 0.85, 0.8), (0.8, 1.7, 0.3), "metal outlet")
    for i, (x, z, c, yaw) in enumerate(((44.5, 307.0, "#ff5fae", 315), (54.5, 305.5, "#3fc8a0", 45), (55.5, 295.0, "#ff9a3a", 135), (43.0, 296.4, "#8a5ae8", 225))):      # each plug lies on its own little altar
        with k.here(x, z, yaw):
            k.mass(-0.45, 0, -0.35, 0.45, 0.9, 0.35, ("tin", c), ("tin", "#ffe8c0"), name="metal stand"); k.glow(mf.box(1.0, 0.05, 0.80).move(0, 0.80, 0), GRAB, 1.1); k.mark("plug%d" % (i + 1), 0, 0, 0, y=0.9, loose=True)
    k.airs("rope", [(x + 1.9 * math.sin(math.radians(q)) + 0.9 * math.cos(math.radians(q)), 8.6, z + 1.9 * math.cos(math.radians(q)) - 0.9 * math.sin(math.radians(q)), q) for x, z, q in SPK])
    [k.mass(x - w / 2, 0, z - d / 2, x + w / 2, 1.1, z + d / 2, ("tin", c), ("tin", "#e8d8ff"), name="metal box") for x, z, w, d, c in ((45.0, 301.6, 2.4, 1.1, "#3fb8b0"), (53.4, 300.4, 1.1, 2.6, "#e8683a"), (49.0, 309.0, 2.6, 1.1, "#c84a9a"), (49.4, 292.6, 2.6, 1.1, "#5a6ae0"))]
    k.marks("start", [(36.6, 294.4, 90), (36.6, 295.6, 90), (36.6, 296.8, 90), (37.8, 295.6, 90)]); k.mark("exit", 49, 314.4, 0); k.marks("item", [(36.0, 304.0, 90), (62.4, 301.0, 270), (51.6, 287.6, 0), (56.0, 314.6, 200)]); k.marks("foe", [(49, 304.6, 220), (56, 301, 260), (49, 297, 270), (42, 304, 200), (58, 306, 230), (54, 310, 220), (44, 311, 180), (60, 296, 280)])
    k.airs("high", [(42, 8, 300, 180), (56, 9, 300, 240), (49, 11, 308, 200), (49, 10, 292, 0), (38, 10, 306, 140), (60, 10, 306, 230), (55, 12, 296, 280), (43, 12, 294, 60)]); k.marks("cover", [(45.0, 300.4, 0), (54.6, 300.4, 270), (49.0, 307.8, 180), (49.4, 293.8, 0), (41.4, 292.0, 45), (57.0, 309.4, 225)]); k.mark("drum", 49, 301.2, 180);  k.airs("outside", [(20, 12, 300, 90), (78, 12, 300, 270), (49, 24, 340, 180)])


# =============================================================================================== 10 KING CONGA, 11 SIT IN: one square, two evenings
RING = [(225, 0.0), (270, 2.0), (315, 4.0), (0, 5.0), (45, 4.0), (90, 2.0), (135, 0.0)]                # roofs round the square: direction, height (you come in from the south, height 0)
RR, RW, RD, ST = 35.5, 15.0, 12.0, -12.0


def square(k, key, C, lit):
    KZ = C[1] - (6.0 if lit else 0.0); cx, cz = C; x0, z0, x1, z1 = BOX[key]; top = ("tar", "#c87ab8" if lit else "#8a6ad0"); n = 40; a = np.arange(n) * 2 * math.pi / n; at = lambda q, r: (cx + r * math.sin(math.radians(q)), cz + r * math.cos(math.radians(q)))      # noqa: E731
    slab(k, x0, z0, x1, z1, ST, 0.4, ("asphalt", "#d08850" if lit else "#5a54b4"), step=3.6)
    for i, (r0, r1, c) in enumerate(((0, 7.0, "#ffb0a0" if lit else "#c85a7a"), (7.6, 9.4, "#ffe0a0" if lit else "#ff9a5a"), (12.0, 12.7, "#7dffd0"), (19.6, 20.3, "#ff5fae"))):          # the square is a big round drum skin, painted on the street
        P = lambda r: [(cx + r * math.sin(t), ST + 0.05, cz + r * math.cos(t)) for t in a]                                                             # noqa: E731,B023
        if r0 == 0:
            k.P(fan(P(r1), UP3), c)
        else:
            [k.P(fan([P(r0)[j], P(r1)[j], P(r1)[(j + 1) % n], P(r0)[(j + 1) % n]], UP3), c) for j in range(n)]
    roof9(k, cx - 11, z0, cx + 11, z0 + 13.5, 0.0, "#c85a8a", ST, "nsew", 100, ("tar", "#ffc060" if lit else "#a080e8"), 0.95 if lit else 0.6)
    for i, (q, y) in enumerate(RING):
        x, z = at(q, RR)
        with k.here(x, z, q + 180):
            roof9(k, -RW / 2, -RD / 2, RW / 2, RD / 2, y, ("#7a5ac8", "#d8784a", "#b04a98", "#d85a6a", "#6a5ad0", "#c8583a", "#a84a98")[i], ST, "nsew", 101 + i, (("tar", "#ffb890"), ("planks", "#ffd08a"), ("tar", "#ffb060"), ("tar", "#ffa890"), ("planks", "#ffb080"), ("tar", "#ffc8a0"), ("tar", "#ffc878"))[i] if lit else (("tar", "#48b0b8"), ("planks", "#f0905a"), ("tar", "#d870b0"), ("tar", "#6a88f0"), ("planks", "#e8a860"), ("tar", "#b868d0"), ("tar", "#50a8b0"))[i], 0.95 if lit else 0.6)
    # bridges between neighbors: everybody gets round on foot
    E = [((cx - 11, z0 + 6.5), 0.0, 180)] + [(at(q, RR), y, q) for q, y in RING] + [((cx + 11, z0 + 6.5), 0.0, 180)]
    for i in range(8):
        (p, y, q), (p2, y2, q2) = E[i], E[i + 1]; e = lambda p, q, s: np.array([p[0] + s * (RW / 2 - 0.5) * math.cos(math.radians(q)), p[1] - s * (RW / 2 - 0.5) * math.sin(math.radians(q))])                                                                                  # noqa: E731
        s = np.array(p) if i == 0 else e(p, q, 1); t = np.array(p2) if i == 7 else e(p2, q2, -1); s = s + ([0.6, 0] if i == 0 else [0, 0]); t = t + ([-0.6, 0] if i == 7 else [0, 0]); A_, B_ = ((s, y), (t, y2)) if y2 >= y else ((t, y2), (s, y)); flat = abs(y2 - y) < 0.05; k.slope((A_[0][0], A_[1] + 0.02, A_[0][1]), (B_[0][0], B_[1] + (0.03 if flat else 0.02), B_[0][1]), 2.4, ("planks", "#ffc890"), ("planks", "#a8603a"), 0.16, True)
    pt.stairs(k, (cx - 10.5, ST, z0 + 14.7), (cx + 9.5, 0.0, z0 + 14.7), 1.9, ("checker", "#ffd98a"), rails=-1); k.mass(cx + 9.5, -0.3, z0 + 13.4, cx + 11.0, 0.0, z0 + 15.7, ("tin", "#b8482e"), ("checker", "#ffd98a"), name="metal landing", under=True)
    for q in (45, 135, 225, 315):                                            # the square is round: nobody gets into its corners
        with k.here(*at(q, 51.0), q, 0.0):
            k.block((0, 24, 0), (60, 74, 2.0), "wall", "player")
    k.marks("start", [(cx - 4.2, z0 + 9.05, 0), (cx - 1.4, z0 + 9.85, 0), (cx + 1.4, z0 + 9.85, 0), (cx + 4.2, z0 + 9.05, 0)] if lit else [(cx - 0.6, z0 + 2.7, 0), (cx + 0.6, z0 + 2.7, 0), (cx - 0.6, z0 + 3.9, 0), (cx + 0.6, z0 + 3.9, 0)], up=1.2); k.spot("exit", *at(0, RR + 4.0), 0, 5.0); k.mark("boss", cx, KZ, 180, y=ST, loose=True); k.mark("king1", cx, KZ, 180, y=ST, loose=True); k.mark("stage", cx, KZ - 20.0, 0, y=ST, loose=True); k.ring("orbit", 10, C, 25.0, 10.0, 18, alt=5.0)
    R = [(180, 0.0)] + RING; k.spots("roof", [(*[at(q, RR)[0]], y, at(q, RR)[1], (q + 180) % 360) for q, y in R]); k.airs("street", [(at(q + 22.5, 12)[0], ST + 0.1, at(q + 22.5, 12)[1], (q + 22.5) % 360) for q, _ in R])
    loc = lambda q, t, r: (cx + r * math.sin(math.radians(q)) + t * math.cos(math.radians(q)), cz + r * math.cos(math.radians(q)) - t * math.sin(math.radians(q)))      # noqa: E731  (a place on the roof at q: t along its edge, clockwise; r from the middle)
    for i, (q, y) in enumerate(RING):                                        # from roof to roof, clockwise, and back to where you came in
        l, p = loc(q, -3.2, RR + 0.5), loc(q, -6.4, RR + 2.9); hook9(k, i + 1, (l[0], y + 2.75, l[1]), (l[0], y, l[1], (q + 90) % 360), (q + 270) % 360, post=(*p, y))
    hook9(k, 8, (cx + 5.0, 2.75, z0 + 5.4), (cx + 5.0, 0, z0 + 5.4, 270), 90, post=(cx + 7.4, z0 + 2.9, 0.0))
    for n, q, h_ in ((9, 225, "street1"), (10, 135, "street8")):              # two that pull you out of the street
        t = -4.6 if q == 225 else 4.6; l, p = loc(q, t, RR - 3.9), loc(q, t * 1.45, RR - 3.0); hook9(k, n, (l[0], 2.7, l[1]), (l[0], 0.0, l[1], q), (q + 180) % 360, post=(*p, 0.0), home="stage" if lit else h_)
    for s in (1, -1):                                                        # his drums: two houses, 24 m high over the street, exactly where his hands come down
        pt.conga(k, cx + 17 * s, KZ - 12, ST, 12.0, 5.2, *(("#e8683a", "#ffb04a") if lit else ("#c8344a", "#e86a3a")) if s > 0 else (("#d84a8a", "#ff8a6a") if lit else ("#8a3ac0", "#d84a9a")), seed=s + 1); k.mark("tower%d" % (1 if s > 0 else 2), cx + 17 * s, KZ - 12, 0, y=12.0, loose=True)
        k.lamp((cx + 17 * s, 14.5, KZ - 13.5), "#ffd8a0", 60.0, 12.0)
    k.mark("king2", cx, cz + 35.9, 0, y=5.0, loose=True); k.airs("rest", [(cx - 3.0, 0, z0 + 5.4, 0), (*[at(270, RR + 1)[0]], 2.0, at(270, RR + 1)[1], 90), (at(90, RR + 1)[0], 2.0, at(90, RR + 1)[1], 270)])
    if lit:                                                                  # he holds out his hand, and somebody has rolled out the carpet
        k.mark("palm", cx, KZ - 20.0, 0, y=-1.0, loose=True); k.airs("seat", [(cx + a, -1.0, KZ - 20.0 + b, 0) for a, b in ((-1.5, -0.9), (1.5, -0.9), (-1.5, 1.1), (1.5, 1.1))]); k.mark("button", cx, KZ - 18.0, 180, y=0.1, loose=True)
        k.slope((cx, 0.02, cz - 31.55), (cx, -0.9, cz - 28.3), 2.8, ("planks", "#ffc890"), ("planks", "#a8603a"), 0.16, True); k.P(fan([(cx - 0.95, 0.05, cz - 33.6), (cx + 0.95, 0.05, cz - 33.6), (cx + 0.95, 0.05, cz - 31.55), (cx - 0.95, 0.05, cz - 31.55)], UP3), "#e8344a"); k.P(fan([(cx - 0.95, 0.05, cz - 31.55), (cx + 0.95, 0.05, cz - 31.55), (cx + 0.95, -0.86, cz - 28.4), (cx - 0.95, -0.86, cz - 28.4)], unit(np.array([0, 3.25, 0.91]))), "#e8344a")
        for s in (-1, 1):
            [(k.T("brass", mf.cylinder(0.05, 1.0, 7).move(cx + s * 1.3, 0.0 if z < 1 else -0.9, cz - 33.4 + z)), k.glow(mf.sphere(0.09, 7, 5).move(cx + s * 1.3, 1.05 if z < 1 else 0.15, cz - 33.4 + z), GRAB, 1.2)) for z in (0.0, 4.9)]; k.T("leather", mf.beam((cx + s * 1.3, 0.92, cz - 33.4), (cx + s * 1.3, 0.02, cz - 28.5), 0.05, 0.05), "#e8344a")
        order = (0, 30, 330, 60, 300, 90, 270, 120, 240, 150, 210, 180); k.airs("light", [(at(q, 60)[0], 14.0, at(q, 60)[1], (q + 180) % 360) for q in order])
    k.spots("item", [(cx - 9.6, 0, z0 + 1.4, 40), (cx + 9.6, 0, z0 + 1.4, 320), (at(315, 39)[0], 4.0, at(315, 39)[1], 135), (at(45, 39)[0], 4.0, at(45, 39)[1], 225)]); FO = [(q, y, d) for q, y in RING for d in (-4.0,)] + [(0, 5.0, 4.0)]; k.spots("foe", [(at(q, RR)[0] + d * math.cos(math.radians(q)), y, at(q, RR)[1] - d * math.sin(math.radians(q)), (q + 180) % 360) for q, y, d in FO])
    k.ring("high", 8, C, 30.0, 14.0, 10, alt=6.0); k.spots("cover", [(at(q, RR - 1.4)[0], y, at(q, RR - 1.4)[1], q) for q, y in RING if q]); k.airs("outside", [(cx - 70, 20, cz, 90), (cx + 70, 20, cz, 270), (cx, 40, cz + 70, 180)]); lit and k.spots("tank", [(cx - 4.2, 0, z0 + 10.2, 0), (cx - 1.4, 0, z0 + 11.0, 0), (cx + 1.4, 0, z0 + 11.0, 0), (cx + 4.2, 0, z0 + 10.2, 0)]); k.spots("crowd", [(at(q, RR + 2)[0], y, at(q, RR + 2)[1], (q + 180) % 360) for q, y in RING]); k.airs("top", [(at(q, 48)[0], 12 + 4 * (i % 3), at(q, 48)[1], (q + 180) % 360) for i, q in enumerate(range(0, 360, 45))]); k.mark("up", cx - 10.9, z0 + 17.4, 90, y=ST, loose=True)
    for q, y in [v for v in RING if v[0]]:                                   # cover: something chest high on every roof, toward the middle
        x, z = at(q, RR - 3.0)
        with k.here(x, z, q, y):
            k.mass(-1.5, 0, -0.5, 1.5, 1.05, 0.5, ("tin", "#3fb8b0" if q % 90 else "#e8683a"), ("tin", "#e8d8ff"), name="metal box")
    for q, y in [v for v in R if v[0]]:                                      # lamps at the back edge of every roof but the one he climbs from
        x, z = at(q, RR + 5.0); pt.lamp9(k, x + 5.5 * math.cos(math.radians(q)), z - 5.5 * math.sin(math.radians(q)), y, q + 180, 4.2, "#ffb45a" if not lit else "#ffd08a", 30, 15)
    for i, q in enumerate(np.arange(0, 360, 30)):                            # spotlights in the street that light him from below
        x, z = at(q, 22.0); k.lamp((x, ST + 2.0, z), (ORANGE, PINK, "#ff7a4a")[i % 3], 40.0, 16.0); pt.pool(k, x, z, 3.4, (ORANGE, PINK, GOLD)[i % 3], 0.42, ST + 0.07); k.T("black", mf.box(0.9, 0.7, 0.9).move(x, ST, z)); k.glow(mf.box(0.7, 0.04, 0.7).move(x, ST + 0.7, z), CREAM, 1.3)


def r10(k, key):
    square(k, key, C10, False)


def r11(k, key):
    square(k, key, C11, True)


ROOMS = {"01": r01, "02": r02, "03": r03, "04": r04, "05": r05, "06": r06, "07": r07, "08": r08, "09": r09, "10": r10, "11": r11}


def parts(k):
    """Everything that moves, swaps or bursts."""
    k.far("s03k")
    with k.here(23, 203, 192, Y["03"] - 12):
        pt.ape(k, 60.0)
    for i, q in enumerate("abc"):
        k.far("s04" + q); night.train_strip(k, 164.5 - 60 * i, 41 + i, 60.0, Y["04"])
    k.far("s04e")                                                            # the station at the end of the line: comes into view when the train stops
    with k.here(0, 0, 0, Y["04"]):
        for s in (-1, 1):
            a, b = sorted((s * 1.0, s * 9.0)); wall(k, (b, 221.9), (a, 221.9), -8, 9.0, "#d8688a", seed=70 + s, solid=False, first=10.6); s > 0 and k.P(fan([(-1.0, 2.2, 221.9), (1.0, 2.2, 221.9), (1.0, 9.0, 221.9), (-1.0, 9.0, 221.9)], (0, 0, -1)), "#a84a78"); k.P(mf.box(6.0, 0.3, 7.0).move(s * 5.0, -0.5, 218.3), "#4a4ab0"); k.glow(mf.box(6.0, 0.06, 0.3).move(s * 5.0, -0.2, 214.9), GRAB)
    k.far("s07e")                                                            # the front of the house the lift starts from: sinks away with the street
    with k.here(0, 0, 0, Y["07"]):
        wall(k, (-30, 292.88), (30, 292.88), -0.4, 31, "#c860c0", (0, 0), [(30, 2.5, 3.1, -0.4)], seed=74, solid=False, first=1.4, sills=0)
    k.far("s07f")                                                            # the tower beside the lift: 16 m that repeat
    with k.here(0, 0, 0, Y["07"]):
        for a, b in ((-22, -2.62), (2.62, 3.2)):
            for i in range(4):
                w = b - a; k.B("blocks", mf.Mesh(np.array([(a, -24 + 16 * i, 298.70), (b, -24 + 16 * i, 298.70), (b, -8 + 16 * i, 298.70), (a, -8 + 16 * i, 298.70)], float), np.array([[0, 2, 1], [0, 3, 2]]), np.tile([0, 0, -1.0], (4, 1)), np.array([(0, 0), (w, 0), (w, 16), (0, 16)], float)), (1.1, 1.0, 1.05)); w > 2 and [k.glow(mf.box(w, 0.3, 0.5).move((a + b) / 2, -24 + 16 * i + 8 * j, 298.5), "#c070d0") for j in (0, 1)]; w > 2 and k.glow(octa((-3.4, -20 + 16 * i, 298.3), 0.16), GRAB, 1.4)
    k.far("s05t")                                                            # the tap everybody must turn
    with k.here(-4.5, 228.1, 90, Y["05"]):
        k.T("steel", rod((0, 0.0, 0.16), (0, 3.4, 0.16), 0.085), "#d8782a"); [k.T("brass", mf.cylinder(0.13, 0.10, 9).move(0, v, 0.16)) for v in (0.55, 1.55, 2.5)]; k.T("steel", rod((0, 1.2, 0.16), (0, 1.2, 0.36), 0.06), "#d8782a"); k.T("brass", mf.torus(0.30, 0.045, 16, 6).rotate(x=90).move(0, 1.2, 0.36), GRAB); k.glow(mf.sphere(0.075, 8, 6).move(0, 1.2, 0.38), GRAB, 1.2)
        [k.T("brass", rod((0, 1.2, 0.36), (0.28 * math.sin(a), 1.2 + 0.28 * math.cos(a), 0.36), 0.025), GRAB) for a in (0, math.pi / 2, math.pi, 4.712)]
        for i in range(4):                                                   # drops
            k.glow(mf.sphere(0.03, 5, 4).move(0.05 * (i % 2), 0.95 - 0.22 * i, 0.30), "#8ae8ff", 1.1)
    k.far("s05w"); y = Y["05"]
    with k.here(4.48, 229.0, 270, y):
        k.glow(mf.box(2.6, 2.7, 0.10).move(0, 0, -0.06), "#e8a04a", 0.92); k.glow(mf.box(2.6, 0.09, 0.03).move(0, 0.86, 0.0), "#a84a3a"); k.card("plan9", (0, 1.65, 0.0), (0, 0, 1), 1.8, 0.9)      # a wall that is only paint and plaster: it already has cracks
        for P in (((-1.3, 0.35), (-0.85, 0.62), (-0.62, 0.30), (-0.2, 0.52), (0.1, 0.12)), ((1.3, 0.55), (0.92, 0.42), (0.75, 0.74), (0.4, 0.40)), ((1.3, 2.2), (1.05, 2.35), (0.98, 2.7)), ((-1.3, 2.45), (-1.02, 2.38), (-1.08, 2.05))):
            [k.glow(rod((a[0], a[1], 0.005), (b[0], b[1], 0.005), 0.022), "#2a1030") for a, b in zip(P[:-1], P[1:])]
        for x, y_, r in ((-0.62, 0.30, 0.10), (0.75, 0.74, 0.08)):               # water comes through
            k.glow(fan([(x - r, y_, 0.02), (x + r, y_, 0.02), (x + r * 0.6, 0.0, 0.02), (x - r * 0.6, 0.0, 0.02)], (0, 0, 1)), "#6ad8ff", 1.0)
    for i in range(1, 6):
        k.far("s07p%d" % i); dress.PARTIES[i - 1](k, -2.0, 303.75, Y["07"])
    for i, q in enumerate("abc"):
        k.far("s08" + q); night.facade_strip(k, Y["08"] - 20 - 60 * i, 81 + i)
    for q, a, b in (("s08d1", 3.5, 13.7), ("s08d2", 23.5, 33.5)):
        k.far(q)
        with k.here(0, 0, 0, Y["08"]):
            k.mass(a, -0.3, 293.0, b, 0.0, 298.2, ("tin", "#5a4ab8"), ("checker", "#c8b0ff"), ("tin", "#5a4ab8"), solid=False, step=2.0, under=True); k.rail((a, 0, 298.1), (b, 0, 298.1), solid=False); k.rail((a, 0, 293.1), (b, 0, 293.1), solid=False)
            [k.T("iron", mf.beam((x, -0.3, 298.0), (x, -3.6, 299.8), 0.2, 0.2), "#5a4ab8") for x in (a + 1, b - 1)]; m = (a + b) / 2; k.P(mf.box(0.16, 3.4, 0.16).move(m, 0, 293.2), "#5a4ab8"); k.glow(mf.sphere(0.26, 8, 5).move(m, 3.5, 293.2), "#ffe8b8", 1.2); k.halo((m, 3.5, 293.2), 1.4, "#ffb45a", 0.4); k.lamp((m, 3.3, 293.9), "#ffb45a", 26, 12)


def assemble(k):
    for key in k.real:
        k.into(key); ROOMS[key](k, key); k.into(key); gates(k, key); k.into(key); getattr(dress, "d" + key)(k, key); night.sky(k, key)
    parts(k)
    if os.environ.get("L9_KING"):                                            # only to see how big he is; never for an install
        assert "--install" not in sys.argv
        for q, C, d in (("10", C10, 0.0), ("11", C11, 6.0)):
            k.far(q)
            with k.here(C[0], C[1] - d, 180, Y[q] + ST):
                pt.ape(k, 41.0)


def views(k):
    V = """01-a -2.6 1.65 2.6 0 5 30 95|01-b 0 4.5 26.5 1 3.5 50 95|01-c 0 4.5 34 -2 3 0 95|01-d -10.6 1.8 30 6 4 14 90|02-a -0.6 1.65 51.6 0 5 66 95|02-b 0 5.35 62.8 0 9 78 95|02-c 0 12.65 84.5 0 4 60 95|03-a -0.8 1.65 90.8 5 6 130 100|03-b -27 4.15 114 6 3 140 95|03-c 4 3.15 118.5 0 6 160 95|03-d 0 1.65 160 -6 6 110 95
    04-a 0 1.65 168.6 0.1 1.5 190 95|04-b -0.7 1.65 176 6 1.3 180 95|04-c 0 1.65 220 0 1.4 200 95|05-a 0 1.65 222.8 0.4 1.2 232 95|05-b -3 1.65 235 2 1.0 226 95|06-a 0 1.65 238.6 1 5 270 100|06-b -24 1.8 288 6 4 258 95|06-c 24 1.8 250 -10 5 274 95
    07-b 1.5 1.65 297.5 -6 1.2 292 95|08-a 5.4 1.65 295 20 2 300 95|08-b 18.6 1.65 294.9 18.7 2.4 302 95|08-c 18.6 1.65 296.8 24 3 270 95|09-a 35.4 1.65 295.6 56 4 306 95|09-b 60 1.65 300 40 4 306 95|09-c 49 1.65 304 52 3 330 95
    10-a 49 1.65 318.4 49 2 361 100|10-b 20 5.65 388 60 0 350 95|10-c 49 -10.35 336 60 6 380 95|10-d 24 1.65 338 74 5 372 95|11-a 49 1.65 418.4 49 3 461 100|11-b 78 5.65 486 40 2 450 95|11-c 49 0.75 435.5 49 6 480 100|04-d 0 1.65 216.4 0 0.8 170 95|04-e 0.5 1.65 217.8 -1.2 1.3 232 100|06-e -14.6 1.65 252.6 -20.4 1.5 245.4 90|06-f -23.6 1.65 239.6 -8 2.6 258 95|05-c 1.6 1.65 227.0 -4.5 1.2 228.4 95|03-e -5.6 9.65 109.2 8 1 150 100|06-d 0 1.65 264.5 24 3 248 95|01-e -4 1.65 38 -8 5 49 95|02-d 0 8.85 57.2 0 12 80 95|03-f 0.4 1.65 92.6 8 0.9 96 95|03-g -20.6 4.15 139.6 -20.2 4.6 149 95|06-e -10.4 1.8 243.2 -2 1.2 248.6 95|06-f -3.6 1.8 285.2 -8.4 1.2 289.6 95|11-d 49 1.65 426.6 49 -0.6 434 95|10-e 40 -10.35 346 26 0 332 95|09-d 35.8 1.65 302.6 40.4 0.9 298.0 95|05-d 0.6 1.65 228.4 4.4 1.1 231.6 95"""
    for q in V.replace("\n", "|").split("|"):
        n, *v = q.split(); v = list(map(float, v)); k.view(n, n[:2], v[:3], v[3:6], v[6])
    for n, r, p, q, f in (("menu", "01", (0.2, 4.9, 25.4), (0.6, 6.1, 50), 88),):      # for the menu: nobody in it who bites
        k.view(n, r, p, q, f); k.shots_[-1].update(width=1600, height=900, parts=["s" + r])
    for i in range(1, 6):
        k.view("07-p%d" % i, "07", (0.4, 1.65, 297.2), (-1.8, 1.5, 304), 95); k.shots_[-1]["parts"] = ["s07", "s07e", "s07f", "s07p%d" % i]
    k.view("07-a", "07", (0.6, 1.65, 293.9), (-0.8, 1.6, 303), 95); k.shots_[-1]["parts"] = ["s07", "s07e", "s07f", "s07p1"]


if __name__ == "__main__":
    paint.materials(K, ["brick", "tin", "checker", "planks", "tar", "tiles", "asphalt", "front", "pave", "blocks", "blocks2"]); city.teach(K); pr.run(K, plan, assemble, views) if hasattr(pr, "run") else pk.run(K, plan, assemble, views)

#!/usr/bin/env python3
"""Floor 6 of THE PIT: SPACE BAR. From a rocket yard along the outside of a ship into an orbital bar, a circus of rings, a greenhouse, a belt of rocks and the glass dome of a star: eleven rooms.
    /home/you/ashfall/campaign/speed/pit/floors/bake.sh build_floor6.py [--plan | --fast | --only=04 | --install]
The way leads north (z grows). _space: sun, far shell, open walls, checks. _paint: surfaces and pictures. _dress: things, lamps, stories. This file: the shells and the marks."""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pitkit as pk  # noqa: E402
import build_floor6_space as space  # noqa: E402
from pitkit import flat, mf, ngon, rect, rgb, smoothstep, unit  # noqa: E402,F401
from build_floor5_sea import curve  # noqa: E402
import build_floor6_paint as paint  # noqa: E402
import build_floor6_dress as dress  # noqa: E402
import build_floor6_dress2 as dress2  # noqa: E402

K = space.Space("space-bar", "SPACE BAR", __file__); K.cover = "04-a"; K.tri_budget = 560000; K.room_tris = 13000
if os.environ.get("SB_OUT"):                                                # a trial of its own beside the real one: only pictures, never installed
    K.evidence = os.environ["SB_OUT"]; K.stage = os.path.join(K.evidence, "build"); K.out = os.path.join(K.stage, "forge-space-bar"); K.previews = os.path.join(K.evidence, "previews"); os.makedirs(K.stage, exist_ok=True)
Y = {"01": 0.0, "01b": 0.0, "02": 0.0, "03": -12.0, "04": 0.0, "05": 0.0, "06": -4.0, "07": 1.0, "08": -20.0, "09": 0.0, "10": -6.0, "11": -6.0, "ride": -30.0}
S = lambda a, b, x: smoothstep(a, b, np.asarray(x, float))                   # noqa: E731
C6, R6 = (-3.0, 161.81), 22.0; C10, R10 = (-6.0, 265.32), 38.0; C11 = (C10[0], C10[1] + 80.0); V8 = (60.0, 150.0)
SHIP = (14.0, 0.0, 12.0)                                                     # 03: the body of the ship: middle line (x, y) and radius
space.SUNNY.update({"01": 1.0, "03": 1.25, "06": 0.85, "08": 1.25, "10": 0.55, "01b": 0.8, "04": 0.7})
EARLY = os.environ.get("GRAY") == "1"


def disc(c, r):
    """The end of the ship seen from outside: a round wall (height above and below the middle at x)."""
    return lambda x: np.minimum(np.sqrt(np.maximum(r * r - (np.asarray(x, float) - c) ** 2, 1.0)), 11.9)


FRONT, BACK = disc(2.0, 13.0), disc(-5.0, 15.0)


def half3(x, z):
    x, z = np.broadcast_arrays(np.asarray(x, float), np.asarray(z, float)); return np.where(z < 14.7, FRONT(x), np.where(z > 84.3, BACK(x), 12.0))


def dome(c, r, low, top):
    return curve(lambda x, z: low + (top - low) * np.sqrt(np.clip(1 - (np.hypot(np.asarray(x, float) - c[0], np.asarray(z, float) - c[1]) / (r * 1.004)) ** 2, 0, 1)))


def bowl(c, r0, r1, h):
    return curve(lambda x, z: h * np.clip((np.hypot(np.asarray(x, float) - c[0], np.asarray(z, float) - c[1]) - r0) / (r1 - r0), 0, 1))


def plan(k):
    k.void = {"08", "ride"}; k.tall = {"01": 18.0}
    k.air = {"01": lambda C, N: N[:, 1] < -0.5, "03": lambda C, N: ~(((C[:, 2] < 14.55) & (C[:, 0] > -10.9)) | ((C[:, 2] > 84.45) & (C[:, 0] > -19.5)))}
    k.glass = {"06": lambda C, N: (C[:, 0] < -6.3) & (C[:, 1] > Y["06"] + 2.4), "10": lambda C, N: (N[:, 1] < -0.02) & (np.hypot(C[:, 0] - C10[0], C[:, 2] - C10[1]) < 60) & (C[:, 1] > 4.2), "11": lambda C, N: (N[:, 1] < -0.02) & (C[:, 1] > 4.2)}
    k.room("01", "LAUNCH PARTY", rect(66, -40, 86, -16), 18, y=Y["01"], roof=flat(5.0), wall=[(1.1, "panel", "#d86a34"), (None, "planks", "#f0b878")], floor=("tin", "#d8b898"), ceil=("tin", "#ffffff"), light="#fff0d0", amb=("#8a6ac0", 0.50), step=1.5, hero="a rocket of loudspeakers")
    k.room("01b", "THE COCKPIT", rect(-4, -7, 4, -0.5), 3.2, y=0, wall=[(0.8, "panel", "#8a4a30"), (None, "panel", "#f4c088")], floor=("shag", "#b85a34"), ceil=("shag", "#f0d8b0"), light="#ffd8a0", amb=("#7a4a5a", 0.50), step=1.0, hero="the city sinks in the window")
    k.room("02", "AIR LOCK", rect(-3, 0, 3, 14), 5, y=0, wall=[(1.25, "panel", "#d86a34"), (3.75, "panel", "#fff0d8"), (None, "panel", "#e8904a")], floor=("checker", "#d0b8a0"), ceil=("shag", "#f0d8b0"), light="#ffd0a0", amb=("#6a4a7a", 0.48), step=1.0, hero="things begin to float")
    k.room("03", "THE HULL", [(-22, 14.5), (-10.9, 14.5), (8, 14.5), (8, 84.5), (-19.5, 84.5), (-22, 84.5)], 24, y=Y["03"], ground=pk.Surface(lambda x, z: 12.0 - half3(x, z), smooth=True), roof=pk.Surface(lambda x, z: 12.0 + half3(x, z), smooth=True), wall=("hull", "#f8dcb8"), floor=("tin", "#ffffff"), ceil=("tin", "#ffffff"), light="#ffffff", amb=("#5a5ab0", 0.56), step=1.75, hero="outside, over the planet")
    k.room("04", "SPACE BAR", rect(-20, 85, 6, 119), 9, y=0, wall=[(1.25, "panel", "#8a4a30"), (None, "loops", "#f8e8d0")], floor=("dance", "#c0a48c"), ceil=("shag", "#d89a68"), light="#ffcf90", amb=("#8a5a90", 0.48), step=1.6, hero="the longest counter in orbit")
    k.room("05", "UPS AND DOWNS", rect(-7, 119.5, 9, 139.5), 14, y=0, wall=[(1.25, "panel", "#8a4a30"), (12.5, "loops", "#f8c890"), (None, "panel", "#4a9a90")], floor=("shag", "#c8743c"), ceil=("shag", "#5ab0a4"), light="#ffd8a8", amb=("#5a4a8a", 0.48), step=1.5, hero="a yellow lever for up and down")
    k.room("06", "RING TOSS", ngon(*C6, R6, 24, 7.5), 26, y=Y["06"], roof=dome(C6, R6, 14.0, 26.0), wall=[(2.4, "panel", "#c8402e"), (None, "gown", "#fff0d8")], floor=("planks", "#d0b498"), ceil=("gown", "#f08a5a"), light="#ffe0b0", amb=("#4a3a8a", 0.50), step=2.0, hero="a circus, half of it glass")
    k.room("07", "THE GREEN ROOM", rect(-14, 184.12, 4, 210.12), 10, y=Y["07"], roof=pk.vault("z", -5.0, 9.0, 6.5, 10.0, 10), wall=("leaf", "#5aa870"), floor=("leaf", "#4a7a5a"), ceil=("leaf", "#4a8a8a"), light="#b0f0c0", amb=("#3a5a8a", 0.52), step=1.6, hero="balls of water in the dark")
    k.room("08", "ROCK TOUR", rect(V8[0] - 30, V8[1] - 30, V8[0] + 30, V8[1] + 30), 40, y=Y["08"], light="#ffffff", amb=("#2a3a7a", 0.44), step=6.0, hero="a turret on the van")
    k.room("09", "DRESSING ROOM", rect(-10.5, 211, -1.5, 227), 4, y=0, wall=[(0.9, "panel", "#a83a5a"), (None, "gown", "#f8a0b0")], floor=("shag", "#9a70c0"), ceil=("gown", "#fff0e0"), light="#ffe0c0", amb=("#8a3a6a", 0.50), step=1.1, hero="a hundred portraits of her")
    k.room("10", "SUPER NOVA", ngon(*C10, R10, 32, 5.625), 44, y=Y["10"], ground=bowl(C10, 17.0, 35.0, 6.0), roof=dome(C10, R10, 10.0, 44.0), wall=("panel", "#f0b878"), floor=("shag", "#6a4a90"), ceil=("tin", "#ffffff"), light="#ffd8a0", amb=("#6a58b0", 0.52), step=3.0, hero="a concert hall under glass")
    k.room("11", "WHITE DWARF", ngon(*C11, R10, 32, 5.625), 44, y=Y["11"], ground=bowl(C11, 17.0, 35.0, 6.0), roof=dome(C11, R10, 10.0, 44.0), wall=("panel", "#6a4a78"), floor=("shag", "#5a4a7a"), ceil=("tin", "#ffffff"), light="#a8b8ff", amb=("#6a6abc", 0.64), step=3.0, hero="the lamps are out")
    k.room("ride", "THE CITY", rect(-4.95, -6.4, -4.1, -1.1), 3, y=0, light="#ffe0b0", amb=0.5, step=1.0)
    D = lambda a, b, x, z, kind, y, w=2.6, h=2.6, yaw=0: k.door(a, b, x, z, yaw, w, h, kind, y=y, look=("panel", "#e8904a"))                                       # noqa: E731
    D("01b", "02", 1.4, -0.25, "door_airlock", 0.0); D("02", "03", -1.0, 14.25, "door_airlock", 0.0); D("03", "04", -7.0, 84.75, "door_airlock", 0.0); D("04", "05", 2.0, 119.25, "door_round", 0.0, 2.4, 2.4); D("05", "06", -3.0, 139.75, "door_round", 6.6, 2.4, 2.4); D("06", "07", -3.0, 183.87, "door_round", 4.0, 2.4, 2.4); D("09", "10", -5.0, 227.25, "door_round", 0.0, 2.4, 2.4)
    k.pane("01b", None, -4.25, -3.75, 270, 5.4, 1.75, 0.85, form="octo", look=("panel", "#e8904a"), block=True)
    for z in BAR_WINDOWS:
        k.pane("04", None, -20.25, z, 270, 5.6, 5.6, 1.9, form="round", look=("panel", "#e8904a"), block=True)
    k.recess("07", -9.0, 210.12, 180, 2.6, 2.6, 0.9, sill=3.0, form="octo", look=("panel", "#e8904a"), back=("panel", "#f0b070"))
    k.recess("09", -8.0, 211.0, 0, 2.2, 2.6, 0.7, look=("panel", "#e8904a"), back=("panel", "#f0b070"))


BAR_WINDOWS = (94.0, 102.0, 110.0); BAR = (-13.4, 90.0, 114.0)               # the counter: x, z from, z to


# =============================================================================================== the rooms: what one stands on or holds on to, and the marks
def handle(k, p, d, n, L=1.4, tint="#ffd21e", mark=None):
    """A yellow rail: 5 cm thick, 30 cm free behind it. p: its middle on the wall, d: along it, n: off the wall."""
    p, d, n = np.asarray(p, float), unit(np.asarray(d, float)), unit(np.asarray(n, float)); q = p + n * 0.34; a, b = q - d * L / 2, q + d * L / 2; k.P(mf.cylinder(0.028, L, 8).transform(stick(a, d)), tint)
    for e in (a + d * 0.08, b - d * 0.08):
        k.P(pk.rod(e - n * 0.36, e, 0.022), "#e0a81a"); k.P(mf.cylinder(0.07, 0.03, 8).transform(stick(e - n * 0.34, n)), "#6a4a3a")
    R = np.eye(4); R[:3, :3] = np.stack([np.cross(d, n), d, n], 1); old = k.M; R[:3, 3] = q; k.M = R if old is None else old @ R; k.block((0, 0, 0), (0.07, L, 0.07), "metal rail"); k.M = old
    if mark:
        yaw = math.degrees(math.atan2(-n[0], -n[2])) % 360 if abs(n[1]) < 0.9 else math.degrees(math.atan2(d[0], d[2])) % 360; k.mark(mark, *q[[0, 2]], yaw, y=float(q[1]))
    else:
        hold(k, a, b)


def hold(k, a, b):
    """Tells the game that a hand can close round this, from a to b (SpaceBarShow.Rails reads the pairs ka1 kb1, ka2 kb2 ...). With gravity the colliders hold, without it these do as well."""
    n = 1 + sum(q.startswith("ka") for q in k.cur.marks); k.mark("ka%d" % n, float(a[0]), float(a[2]), y=float(a[1]), loose=True); k.mark("kb%d" % n, float(b[0]), float(b[2]), y=float(b[1]), loose=True)


def bar(k, a, b, r=0.035, tint="#ffd21e", solid=True, seg=8, ends=True):
    """A yellow pole or pipe from a to b, thin enough for a hand all the way along."""
    a, b = np.asarray(a, float), np.asarray(b, float); d = unit(b - a); L = float(np.linalg.norm(b - a)); k.P(mf.cylinder(r, L, seg).transform(stick(a, d)), tint); ends and [k.P(mf.cylinder(r * 2.6, 0.05, 10).transform(stick(e, q)), "#e07a2a") for e, q in ((a, d), (b, -d))]
    if solid:
        R = np.eye(4); s = unit(np.cross(d, [0.31, 0.2, 0.93])); R[:3, :3] = np.stack([s, d, np.cross(s, d)], 1); R[:3, 3] = (a + b) / 2; old = k.M; k.M = R if old is None else old @ R; k.block((0, 0, 0), (2 * r + 0.02, L, 2 * r + 0.02), "metal rail"); k.M = old
    hold(k, a, b)


def stick(p, d):
    d = unit(np.asarray(d, float)); s = unit(np.cross(d, [0.31, 0.2, 0.93])); M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = s, d, np.cross(s, d), p; return M


def side(ang, z, out=0.0):
    """A place on the round body of the ship: ang 0 = its flank toward us, up is positive; and the way off it."""
    a = math.radians(ang); n = np.array([-math.cos(a), math.sin(a), 0.0]); return np.array([SHIP[0], SHIP[1] - Y["03"], 0.0]) + n * (SHIP[2] + out) + [0, 0, z], n


def r01(k, key):
    with k.here(32.0, 0.0):
        yard01(k)


def yard01(k):
    k.marks("start", [(41.4, -37.4, 0), (43.1, -37.4, 0), (44.9, -37.4, 0), (46.6, -37.4, 0)]); k.mark("rocket", 44.0, -24.5, 180, y=0.6); k.mark("van", 44.0, -24.5, 180, y=13.2, loose=True); k.mark("yard", 44.0, -33.5, 0); k.mark("exit", 49.6, -28.0, 0)
    k.marks("item", [(36.0, -37.0, 45), (52.0, -37.0, 315), (36.0, -19.0, 120), (52.2, -19.0, 240)]); k.marks("foe", [(38, -33, 90), (50, -33, 270), (37.5, -27, 90), (50.8, -24, 270), (38, -21, 120), (50, -20, 240), (41, -34.4, 60), (47, -34.4, 300)]); k.ring("high", 8, (44, -28), 7.5, 7.0, 20, 9.0, 1.5)
    k.mass(38.6, 0, -29.6, 49.4, 0.6, -19.4, ("tin", "#8a5038"), ("checker", "#d89a58"), name="metal pad", step=1.5)


def r01b(k, key):
    k.spots("seat", [(-1.35, 0, z, 270) for z in (-6.05, -4.55, -3.05, -1.55)]); k.airs("lever", [(-2.2, 1.12, z, 270) for z in (-5.30, -3.80, -2.30)]); k.mark("window", -4.0, -3.75, 270, y=1.75); k.mark("cockpit", 1.2, -3.75, 270); k.mark("start1", 2.4, -4.5, 0); k.mark("dock", 1.4, -1.3, 0); k.mark("city", -5.0, -3.75, 270, y=1.6, loose=True)
    k.mass(-3.95, 0, -6.6, -2.75, 0.82, -0.9, ("tin", "#8a4a30"), ("tin", "#f0b070"), name="metal dashboard", step=1.0)


def r02(k, key):
    k.marks("start", [(0.7, 1.4, 0), (2.0, 1.4, 0), (0.7, 2.7, 0), (2.0, 2.7, 0)]); k.mark("exit", -1.0, 13.3, 0, y=1.3); k.mark("hatch", -1.0, 13.8, 180, y=1.3); k.airs("float", [(-1.5, 1.6, 4.0, 0), (1.3, 2.4, 5.0, 40), (-0.3, 3.4, 6.2, 80), (1.8, 1.5, 7.4, 120), (-1.9, 2.8, 8.0, 160), (0.4, 1.9, 9.2, 200), (1.5, 3.5, 10.4, 240), (-1.6, 1.4, 11.2, 280)])
    k.mark("gun", 0.6, 6.0, 180, y=1.7); k.marks("item", [(-2.2, 1.6, 60), (2.2, 6.4, 270), (-2.2, 9.4, 90), (2.2, 12.6, 250)]); k.airs("foe", [(-1, 2.2, 5, 180), (1, 2.6, 6.5, 180), (-1, 3.0, 8, 180), (1, 2.2, 9.5, 180), (-1.4, 3.2, 10.5, 180), (1.4, 3.2, 11.6, 180), (0, 2.4, 12, 180), (0, 3.6, 7.2, 180)]); k.airs("high", [(-1.8, 4.2, 3, 0), (1.8, 4.2, 3, 0), (-1.8, 4.2, 7, 90), (1.8, 4.2, 7, 270), (-1.8, 4.2, 11, 180), (1.8, 4.2, 11, 180), (0, 4.3, 5, 0), (0, 4.3, 9, 180)])
    for i, (x, y, z) in enumerate(((-3, 1.5, 4.4), (3, 2.2, 6.2), (-3, 2.6, 8.0), (3, 1.5, 9.8), (-3, 1.9, 11.8), (3, 2.8, 12.2))):
        handle(k, (x, y, z), (0, 0, 1), (1 if x < 0 else -1, 0, 0), 1.4, mark="rail%d" % (i + 1))


def r03(k, key):
    P, I, UV = [], [], []; A = np.radians(np.linspace(-104, 104, 25)); Z = np.arange(14.5, 84.6, 1.75)
    for a in A:
        for z in Z:
            P.append((SHIP[0] - SHIP[2] * math.cos(a), 12.0 + SHIP[2] * math.sin(a), z)); UV.append((z, a * SHIP[2]))
    m = len(Z); I = np.array([t for i in range(len(A) - 1) for j in range(m - 1) for q in [i * m + j] for t in ((q, q + 1, q + m + 1), (q, q + m + 1, q + m))]); P = np.array(P); N = np.array([(-math.cos(a), math.sin(a), 0) for a in A for _ in Z]); T = P[I]; I = I if (np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]) * N[I[:, 0]]).sum() > 0 else I[:, ::-1]; k.pk_skin(mf.Mesh(P, I, N, np.array(UV)), ("hull", "#f8dcb8"), "mesh")
    k.airs("start", [(-1.7, 12.6, 16.4, 0), (-0.4, 12.6, 16.4, 0), (-1.7, 14.2, 16.4, 0), (-0.4, 14.2, 16.4, 0)]); k.mark("exit", -7.0, 83.5, 0, y=13.3); k.mark("hatch", -7.0, 84.4, 180, y=13.3); k.mark("gust", -4.0, 42.0, 225, y=13.0)
    for i, (ang, z, d) in enumerate(((4, 20, "z"), (10, 25, "z"), (-4, 30, "y"), (6, 35, "z"), (16, 40, "y"), (4, 45, "z"), (-8, 50, "z"), (2, 55, "y"), (14, 60, "z"), (4, 65, "z"), (-6, 70, "y"), (6, 75, "z"))):
        p, n = side(ang, z); handle(k, p, (0, 0, 1) if d == "z" else np.cross(n, [0, 0, 1.0]), n, 1.8, mark="rail%d" % (i + 1))
    handle(k, (-2.6, 14.6, 84.5), (1, 0, 0), (0, 0, -1), 1.8, mark="rail13"); handle(k, (-9.2, 13.4, 84.5), (0, 1, 0), (0, 0, -1), 1.8, mark="rail14")
    k.airs("comet", [(-19, 20, 34, 100), (-19, 6, 40, 80), (-18, 14, 48, 90), (-19, 21, 58, 120), (-19, 5, 62, 70), (-16, 12, 72, 120), (-12, 21, 30, 140), (-12, 4, 52, 45)]); k.airs("item", [(-1.0, 15.0, 22.5, 90), (-3.0, 8.0, 38, 90), (-1.0, 18.0, 58, 90), (-11.0, 11.0, 80.0, 20)])
    k.airs("foe", [(-8, 13, 32, 180), (-12, 16, 36, 160), (-6, 9, 44, 180), (-13, 12, 50, 140), (-7, 17, 56, 180), (-11, 8, 62, 150), (-6, 13, 68, 180), (-13, 15, 74, 160)]); k.airs("high", [(-10, 20, 28, 180), (-16, 17, 34, 150), (-6, 21, 42, 180), (-17, 19, 50, 130), (-8, 21, 60, 180), (-16, 20, 68, 150), (-10, 5, 46, 180), (-10, 5, 64, 180)]); k.airs("hold", [(-0.6, 12.4, z, 0) for z in (28, 40, 52, 64, 76)])


def r04(k, key):
    x, z0, z1 = BAR; k.marks("start", [(-8.4, 86.8, 0), (-7.0, 86.8, 0), (-5.6, 86.8, 0), (-7.0, 88.3, 0)]); k.mark("exit", 2.0, 118.2, 0); n = 8
    k.mass(x - 0.55, 0, z0, x + 0.55, 1.05, z1, ("panel", "#8a4a30"), ("dance", "#fff0d8"), name="wood counter", step=1.5); k.marks("bar", [(-15.6, z, 90) for z in (92, 97, 102, 107, 112)]); k.marks("stool", [(x + 1.35, z0 + 1.7 + i * (z1 - z0 - 3.4) / (n - 1), 270) for i in range(n)]); k.mark("slide1", x, z0 + 0.5, 0, y=1.12); k.mark("slide2", x, z1 - 0.5, 180, y=1.12); k.mark("jukebox", 4.6, 96.0, 270)
    k.marks("item", [(4.2, 87.6, 300), (-18.4, 87.6, 60), (4.2, 108.5, 270), (-9.5, 117.4, 180)]); k.marks("foe", [(-8, 97, 200), (-3, 99, 200), (-8, 106, 180), (-2, 107, 200), (-9, 113, 170), (-2.5, 114, 190), (2.6, 103, 240), (-4.5, 93.5, 200)]); k.ring("high", 8, (-4, 102), 6.5, 6.4, 22.5, 11.0, 0.8); k.airs("outside", [(-26.0, 5.0, z, 90) for z in BAR_WINDOWS]); k.marks("booth", [(1.7, 92.2, 90), (1.7, 101.0, 90), (1.7, 113.2, 90)])


def r05(k, key):
    k.marks("start", [(0.6, 121.2, 0), (2.0, 121.2, 0), (3.4, 121.2, 0), (2.0, 122.6, 0)]); k.mark("exit", -3.0, 138.6, 0, y=7.9); k.mark("hatch", -3.0, 139.4, 180, y=7.9); k.mark("lever", 1.0, 129.5, 180); k.mark("lever2", 1.0, 137.0, 180); k.mark("lever3", 1.0, 122.8, 0, y=13.98, loose=True); k.marks("moon", [(-4.6, 125.0, 120), (6.6, 125.6, 240), (-4.8, 131.0, 90), (6.8, 131.6, 270), (-3.4, 136.6, 150), (5.4, 136.6, 210)])
    k.airs("up", [(-5.0, 11.4, 123.6, 120), (7.0, 11.4, 123.6, 240), (-5.0, 11.8, 130.0, 90), (7.0, 11.8, 130.0, 270), (-1.0, 12.0, 126.6, 180), (3.4, 12.0, 134.0, 180)]); k.marks("item", [(-5.8, 121.0, 45), (7.8, 121.0, 315), (-5.8, 137.6, 135), (7.8, 138.0, 225)]); k.marks("foe", [(-3, 127, 150), (5, 127, 210), (-4, 133.4, 120), (5.6, 134, 240), (1, 134.6, 180), (-1, 137, 180), (3.4, 137, 200), (-5.4, 128.4, 90)]); k.ring("high", 8, (1, 129.5), 5.0, 8.0, 22.5, 6.6, 1.4)


def r06(k, key):
    c = C6; k.airs("start", [(-4.4, 11.4, 142.6, 0), (-3.0, 11.4, 142.6, 0), (-1.6, 11.4, 142.6, 0), (-3.0, 13.0, 142.6, 0)]); k.mark("exit", -3.0, 182.4, 0, y=9.3); k.mark("hatch", -3.0, 183.2, 180, y=9.3); k.mark("boss", c[0], c[1] + 3.0, 180, y=11.0); k.ring("orbit", 10, c, 14.5, 9.0, 0, None, 4.5); k.mark("echo", c[0], c[1], 180)
    k.ring("foe", 8, c, 12.0, 3.0, 22.5, None, 3.0); k.ring("high", 8, c, 11.0, 17.0, 0, None, 2.0); k.ring("item", 4, c, 15.0, 1.6, 45); k.ring("hold", 8, c, 19.0, 5.6, 22.5, None, 0.0)


def r07(k, key):
    k.airs("start", [(-4.4, 3.4, 186.4, 0), (-3.0, 3.4, 186.4, 0), (-1.6, 3.4, 186.4, 0), (-3.0, 5.0, 186.4, 0)]); k.mark("exit", -9.0, 209.0, 0, y=4.3); k.mark("hatch", -9.0, 209.9, 180, y=4.3); k.airs("ball", [(-9.0, 4.4, 191.0, 0), (-1.2, 6.2, 192.0, 0), (-5.4, 3.2, 195.0, 0), (-10.6, 6.8, 197.6, 0), (0.8, 3.6, 199.0, 0), (-6.2, 6.0, 201.4, 0), (-1.8, 4.6, 204.6, 0), (-10.4, 3.4, 205.0, 0)]); k.airs("mass", [(-5.0, 5.0, 198.0, 180), (-9.0, 5.4, 203.0, 160), (0.4, 5.4, 203.4, 200)]); k.airs("plant", [(-12.3, 0.62, 192.0, 100), (2.3, 0.62, 188.2, 290), (-12.3, 0.62, 199.8, 90), (2.3, 0.62, 195.9, 270), (-12.3, 0.62, 207.4, 75), (2.3, 0.62, 203.8, 262)])
    # 0.5.1, the toys: a gramophone that answers, a dart board, a mirror ball, bumpers, glasses, records to throw; and more to hold
    k.mark("gramophone", -5.0, 203.6, 180, y=0.05); k.mark("darts", -13.78, 195.4, 90, y=5.0, loose=True); k.mark("mirrorball", -5.0, 196.4, 180, y=8.2); k.airs("bumper", [(-9.8, 5.6, 193.2, 150), (0.2, 4.4, 195.4, 210), (-9.6, 3.2, 200.6, 140), (-0.2, 6.6, 201.8, 220)]); k.airs("glass", [(-4.9, 3.9, 188.8, 0), (-1.7, 4.5, 188.9, 0), (-6.9, 4.6, 196.0, 0), (-2.4, 3.2, 200.0, 0)])
    for x, z in ((-8.6, 197.2), (-1.4, 199.0)): bar(k, (x, 0.05, z), (x, 9.62, z), 0.045)
    for z in (191.8, 205.6): bar(k, (-13.7, 6.45, z), (3.7, 6.45, z), 0.045)
    k.airs("item", [(-11.0, 1.6, 186.6, 60), (1.6, 1.6, 194.0, 290), (-11.4, 1.6, 199.6, 80), (1.4, 1.6, 208.4, 220), (-3.6, 2.7, 188.3, 0)]); k.airs("foe", [(-8, 4, 194, 180), (-2, 4, 195.6, 180), (-10, 5, 200, 160), (0, 5, 201.4, 200), (-5, 3, 204, 180), (-8, 6, 207, 180), (-2, 6, 207.6, 180), (-5, 6.6, 192.6, 180)]); k.airs("high", [(-9, 7.6, 189, 90), (-1, 7.6, 189, 270), (-9, 7.8, 195, 90), (-1, 7.8, 195, 270), (-9, 7.8, 201, 90), (-1, 7.8, 201, 270), (-5, 8.4, 198, 180), (-5, 8.4, 206, 180)])


def r08(k, key):
    x, z = V8; y = -Y["08"]; k.mass(x - 1.7, y - 0.35, z - 3.6, x + 1.7, y, z + 3.2, ("tin", "#e87a30"), ("tin", "#fff0d2"), ("tin", "#8a4a30"), name="metal roof", step=0.85, under=True); k.mark("van", x, z, 0, y=y); k.mark("turret", x, z + 1.6, 0, y=y); k.spots("start", [(x + a, y, z + b, 0) for a, b in ((-0.8, -0.4), (0.8, -0.4), (-0.8, -2.0), (0.8, -2.0))]); k.mark("exit", x, z - 2.8, 0, up=y + 1.2)
    k.airs("rock", [(x + a, y + h, z + b, 180) for a, h, b in ((-9, 1, 27), (7, 3, 28), (0, -4, 28), (-16, 5, 26), (15, -2, 27), (-4, 8, 28), (11, 9, 27), (-21, -5, 26), (22, 4, 26), (4, 13, 28), (-12, 12, 27), (18, 12, 26))]); k.mark("behind", x, z - 26.0, 0, y=y + 2.0); k.airs("item", [(x + 1.1, y + 1.0, z - 1.2, 0), (x - 1.1, y + 1.0, z - 1.2, 0), (x + 6, y + 1, z + 6, 180), (x - 6, y + 1, z + 6, 180)])
    k.airs("foe", [(x + a, y + h, z + b, yaw) for a, h, b, yaw in ((-14, 3, 18, 140), (14, 3, 18, 220), (-20, 6, 8, 110), (20, 6, 8, 250), (-8, 6, 22, 160), (8, 6, 22, 200), (-16, 2, -12, 50), (16, 2, -12, 310))]); k.airs("high", [(x + a, y + h, z + b, yaw) for a, h, b, yaw in ((-10, 12, 16, 150), (10, 12, 16, 210), (-20, 12, 0, 90), (20, 12, 0, 270), (0, 14, 22, 180), (-12, 10, -16, 40), (12, 10, -16, 320), (0, 12, -22, 0))])


def r09(k, key):
    k.marks("start", [(-8.7, 212.6, 0), (-7.4, 212.6, 0), (-8.7, 214.0, 0), (-7.4, 214.0, 0)]); k.mark("exit", -5.0, 226.2, 0); k.mark("mirror1", -10.4, 217.0, 90, y=1.7); k.mark("mirror2", -10.4, 220.6, 90, y=1.7); k.mark("mirror3", -1.6, 215.4, 270, y=1.7); k.mark("mirror4", -1.6, 219.0, 270, y=1.7); k.mark("wind", -9.4, 224.6, 135); k.marks("rover", [(-7.6, 222.6, 160), (-3.6, 223.4, 200)])
    k.marks("item", [(-2.6, 212.4, 320), (-9.4, 215.2, 60), (-2.8, 217.2, 290), (-2.6, 225.6, 220)]); k.marks("foe", [(-6, 217, 180), (-4, 218.4, 190), (-7.4, 219.4, 170), (-5.4, 221.4, 180), (-3.4, 220.8, 200), (-7.8, 216.6, 150), (-4.4, 215.0, 200), (-6.2, 223.8, 180)]); k.airs("high", [(x, 3.2, z, 180) for z in (214, 217.5, 221, 224) for x in (-7.8, -4.2)])


def hall(k, c, boss):
    """10 and 11: the stage in the middle and the marks both halves of the fight share."""
    k.ring("orbit", 12, c, 22.0, 14.0, 0, None, 6.0); k.ring("foe", 8, c, 14.0, 2.0, 22.5, None, 3.0); k.ring("high", 8, c, 16.0, 26.0, 0, None, 5.0); k.ring("item", 4, c, 22.0, 3.4, 45); k.mark("boss", *c, 180, y=boss)


def r10(k, key):
    c = C10; k.airs("start", [(-6.6, 7.4, 230.2, 0), (-5.2, 7.4, 230.2, 0), (-3.8, 7.4, 230.2, 0), (-5.2, 9.0, 230.2, 0)]); k.mark("exit", c[0], c[1] - 30.0, 0, y=9.0); hall(k, c, 8.0); k.pk_disc(c, 9.0, 1.4, ("tin", "#3a2a4a"), ("panel", "#c85a30")); k.spot("stage", c[0], c[1], 180, 1.4); k.ring("moon", 8, c, 27.0, 10.0, 22.5, None, 9.0); k.ring("hold", 12, c, 29.0, 7.0, 15.0, None, 0.0)


def r11(k, key):
    c = C11; k.airs("start", [(-6.6, 7.4, 310.2, 0), (-5.2, 7.4, 310.2, 0), (-3.8, 7.4, 310.2, 0), (-5.2, 9.0, 310.2, 0)]); k.mark("exit", c[0], c[1] - 24.0, 0, y=9.0); hall(k, c, 5.0); k.pk_disc(c, 9.0, 1.4, ("tin", "#2a2244"), ("panel", "#5a4a78")); s = (c[0], c[1] - 4.0); k.mark("seat", *s, 0, y=6.0); k.airs("drum", [(s[0] + 1.5 * math.sin(math.radians(a)), 6.0 + h, s[1] + 1.5 * math.cos(math.radians(a)), (a + 180) % 360) for a, h in ((-90, 0.75), (-60, 0.95), (-30, 0.80), (0, 1.0), (30, 0.80), (60, 0.95), (90, 0.75))]); k.mark("orb", c[0], c[1] + 2.0, 180, y=7.0); k.mark("home", c[0] + 60.0 * math.sin(math.radians(300)), c[1] + 60.0 * math.cos(math.radians(300)), 120, y=6.0, loose=True); k.mark("stage", *c, 180, up=2.6)


def rride(k, key):
    k.mark("sink", -80.0, -3.75, 90, y=-30.0)


ROOMS = {"01": r01, "01b": r01b, "02": r02, "03": r03, "04": r04, "05": r05, "06": r06, "07": r07, "08": r08, "09": r09, "10": r10, "11": r11, "ride": rride}


def pk_disc(self, c, r, h, look, side=("tin", "#8a4a30"), n=32, y=0.0):
    """A round stage with rings of corners, so that light falls on it."""
    P, I = [(c[0], y + h, c[1])], []; Q = np.linspace(0, r, max(2, int(r / 1.5)) + 1)[1:]
    for q in Q:
        P += [(c[0] + q * math.sin(2 * math.pi * i / n), y + h, c[1] + q * math.cos(2 * math.pi * i / n)) for i in range(n)]
    I = [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)] + [t for j in range(len(Q) - 1) for i in range(n) for a, b in [(1 + j * n + i, 1 + j * n + (i + 1) % n)] for t in ((a, a + n, b + n), (a, b + n, b))]; P = np.array(P); self.pk_skin(mf.Mesh(P, np.array(I), np.tile([0, 1.0, 0], (len(P), 1)), P[:, [0, 2]]), look, "mesh"); a = np.arange(n + 1) * 2 * math.pi / n; L, H = np.stack([c[0] + r * np.sin(a), np.full(n + 1, y), c[1] + r * np.cos(a)], 1), np.stack([c[0] + r * np.sin(a), np.full(n + 1, y + h), c[1] + r * np.cos(a)], 1); P = np.concatenate([L, H]); N = np.tile(np.stack([np.sin(a), 0 * a, np.cos(a)], 1), (2, 1)); I = np.array([t for i in range(n) for t in ((i, i + 1, n + 2 + i), (i, n + 2 + i, n + 1 + i))]); T = P[I[0]]; I = I if np.cross(T[1] - T[0], T[2] - T[0]) @ N[0] > 0 else I[:, ::-1]; self.pk_skin(mf.Mesh(P, I, N, np.concatenate([np.stack([a * r, 0 * a], 1), np.stack([a * r, 0 * a + h], 1)])), side, "mesh")


space.Space.pk_disc = pk_disc


def views(k):
    V = """01-a 76 1.65 -38.6 76 6 -24 95|01-b 68 1.65 -36 82 4 -20 95|01-c 83 1.65 -20 70 4 -36 95|01b-a 0.6 1.45 -3.75 -4 1.6 -3.75 100|01b-b 3.4 1.65 -1.4 -4 1.2 -5 95|01b-c -1.2 1.25 -3.8 -20 -6 0 90|02-a 1.4 1.65 1.0 -0.6 2 14 100|02-b -1.4 2.4 13 0.6 2.2 0 100|03-a -1 13.4 15.4 -7 12 60 100|03-b -14 18 24 2 11 60 95|03-c -9 13 60 -40 6 80 95|03-d -10 14 76 -2 11 30 95|03-e -4 13 38 -12 -2 50 95
    04-a -5 1.65 86.4 -11 2.6 108 100|04-b 3.6 1.65 117 -14 2.2 96 100|04-c -9.6 1.65 104 -20 4 101 95|04-d -15.6 1.65 91 -8 2.6 112 95|05-a 2 1.65 120.6 0 6 137 100|05-b -5.6 1.65 137.8 5 6 122 100|05-c -3 9.9 137.4 2 3 124 95|06-a -3 12.6 142 -5 11 166 100|06-b 10 4 174 -14 10 152 100|06-c -12 6 150 4 14 176 100|06-d -3 12 160 -30 9 172 95|07-a -3 4.2 185.4 -6 4.4 206 100|07-b -11 3 207 0 5 188 100|07-c -5 3 197 -5 9 206 95
    08-a 60 21.6 147 60 22 175 95|08-b 62 21.7 149 30 20 160 95|08-c 60 21.8 151 58 21 120 95|09-a -8 1.65 212.4 -5 1.5 226 100|09-b -3 1.65 226 -8 1.6 213 100|09-c -4 1.6 217.5 -10.4 1.7 219 95|10-a -5.2 8 229.6 -6 12 265 100|10-b 16 12 285 -30 14 250 95|10-c -6 5 262 -34 16 282 95|10-d -30 10 250 0 8 275 95|11-a -5.2 8 309.6 -6 10 345 100|11-b -6 7.4 341 -6 8 352 95|11-c 14 14 330 -20 6 352 95|11-d -6 7.6 341 -40 16 361 95|04-menu 1.6 2.3 103.8 -20 3.7 101.2 80"""
    for q in V.replace("\n", "|").split("|"):
        n, *v = q.split(); v = list(map(float, v)); k.view(n, n.rsplit("-", 1)[0], v[:3], v[3:6], v[6])


def assemble(k):
    for w in k.panes:
        if w["block"]:
            k.into(w["a"]); r = k.cur; x, y, z = w["at"]
            with k.here(x, z, w["yaw"], y - r.y):
                k.block((0, w["h"] / 2, 0), (w["w"] + 0.1, w["h"] + 0.1, 0.12), "glass pane", "player")
    for key in k.order:
        k.into(key); ROOMS[key](k, key); k.into(key)
        if key == "ride" and os.environ.get("SB_FLOWN"):                     # a trial picture of the cockpit after the launch
            continue
        getattr(dress if hasattr(dress, "d" + key) else dress2, "d" + key)(k, key, sys.modules[__name__])


if __name__ == "__main__":
    paint.materials(K, ["tin", "planks", "checker", "panel", "loops", "shag", "hull", "dance", "leaf", "gown"]); space.teach(K, linked=[] if os.environ.get("SB_FLOWN") else [("01b", "ride")], nodoor=[("01", "01b"), ("07", "08"), ("08", "09"), ("10", "11"), ("11", "ride")]); pk.run(K, plan, assemble, views)

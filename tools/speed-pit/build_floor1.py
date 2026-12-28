#!/usr/bin/env python3
"""Floor 1 of THE PIT: LOST AND FOUND. Fourteen rooms from the trash chute to the hoard.
    /home/you/ashfall/campaign/speed/pit/floors/bake.sh build_floor1.py [--plan | --fast | --only=04 | --install]"""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pitkit as pk  # noqa: E402
import pitkit_paint as paint  # noqa: E402
from pitkit import Surface, across, along, bump, cone, cove, flat, mf, octa, plus, rect, rgb, rod, slant, switch, unit, vault  # noqa: E402,F401

K = pk.Pit("lost-and-found", "LOST AND FOUND", __file__)
K.cover = "06-a"
GOLD, SODIUM, MINT, DUSK, ICE, NEON, RUST, AMBER, BLUE, GREEN, PINK, DUST = "#ffe0a0", "#ffa63a", "#c8ffd8", "#8f8cff", "#a8e4ff", "#ff5fa8", "#ff7a3a", "#ffc45a", "#6fb4ff", "#d6ff8a", "#ff4fb0", "#f0c890"
Y4, Y8, Y14 = 0.6, -0.9, -2.9                                                # floor levels: up to the roost, down with the carts, down into the hoard


def cut(x0, z0, x1, z1, c, corners="abcd"):
    """A rectangle with cut corners: a = south west, b = south east, c = north east, d = north west."""
    q = c if isinstance(c, dict) else {n: c for n in corners}; f = lambda n: q.get(n, 0.0); a, b, e, d = f("a"), f("b"), f("c"), f("d"); p = [(x0, z0 + a), (x0 + a, z0), (x1 - b, z0), (x1, z0 + b), (x1, z1 - e), (x1 - e, z1), (x0 + d, z1), (x0, z1 - d)]; return [v for i, v in enumerate(p) if v != p[i - 1]]             # noqa: E731


# =============================================================================================== the plan
DRY_Z = (6.7, 9.5, 12.3, 15.1, 17.9, 20.7)
LOCKERS = ((27.5, 16.0, 90), (30.5, 14.0, 270), (27.5, 12.0, 90), (30.5, 9.5, 270), (33.5, 3.0, 0), (35.5, 6.0, 180), (38.0, 3.0, 0), (40.0, 6.0, 180))
ALCOVES = ((53.5, -9.5, 270), (47.5, -13.0, 90), (53.5, -17.5, 270), (47.5, -21.0, 90), (53.5, -26.0, 270), (53.5, -35.5, 270))
GATES = ((41.0, -30.0, 180), (31.5, -30.0, 180), (31.5, -54.0, 0), (41.0, -54.0, 0))


def plan(k):
    R = k.room
    R("01", "CHUTE", cut(-4, -4, 4, 4, 1.6), 9.0, roof=cone(0, 0, 1.1, 9.0, 4.0, 5.2, 8), ground=cone(0, -0.7, 0.7, 1.5, 3.2, 0.0, 10), wall=[(2.5, "cartons", "#d9a25a"), (None, "tin", "#b98a4a")], floor=("bags", "#b98e5e"), ceil=("tin", "#a87a40"), light=GOLD, level=0.7, amb=("#7a5a9a", 0.40), hero="you land on a hill of bags under the open chute")
    k.skylight("01", pk.ngon(0, 0, 0.95, 10, 18), 2.2, look=("tin", "#c9a060"), top=("glow", "#fff2cc"), energy=1.1)
    R("02", "DRYERS", rect(-1.5, 4.5, 1.5, 26.5), 3.0, roof=switch("z", 23.2, vault("z", 0, 1.5, 2.15, 3.0), flat(3.0)), wall=[(0.35, "tin", "#3f6a66"), (1.85, "tin", "#dfe8dc"), (None, "tiles", "#7fc4b4")], floor=("tiles", "#8fb8ae"), ceil=("tiles", "#9ad0c0"), light=MINT, level=0.6, amb=("#3f6f9a", 0.42), step=1.0, hero="a tunnel of dryers, a face in every drum")
    R("03", "CAP ALLEY", rect(2.0, 23.25, 22.0, 26.75), 3.5, roof=vault("x", 25, 1.75, 1.9, 3.5), ground=along("x", [(14.0, 0.0), (16.6, Y4)]), wall=("brick", "#d08a4a"), floor=("concrete", "#9a8468"), ceil=("brick", "#c07a40"), light=SODIUM, level=0.55, amb=("#5a3f8a", 0.42), step=1.0, hero="a brick sewer with a stage of rubbish at its end")
    R("04", "THE ROOST", cut(22.5, 18.5, 35.5, 31.5, 3.0), 8.0, y=Y4, roof=cone(29, 25, 1.0, 8.0, 6.5, 4.4, 8), wall=[(1.0, "planks", "#8a5a6a"), (None, "planks", "#7a6aa8")], floor=("planks", "#a8839a"), ceil=("planks", "#6a5a98"), light=DUSK, level=0.45, amb=("#5a58b8", 0.46), hero="a wooden tower full of sleeping umbrellas, one shaft of light")
    k.skylight("04", pk.ngon(29, 25, 0.85, 8, 22.5), 1.2, look=("planks", "#c9a060"), top=("glow", "#fff0c0"), energy=1.1)
    loc = [(27.5, 18.0), (27.5, 4.4), (28.9, 3.0), (43.0, 3.0), (43.0, 6.0), (31.9, 6.0), (30.5, 7.4), (30.5, 18.0)]
    R("05", "LOCKER ROW", loc, 3.0, y=Y4, roof=cove(loc, 2.62, 3.0, 0.55), wall=("lockers", "#7fa8b8"), floor=("tiles", "#6a8494"), ceil=("tin", "#56707e"), light=ICE, level=0.4, amb=("#3a6a98", 0.48), step=1.0, hero="a cold bend full of lockers, some of them empty")
    k.rooms["05"].boxes = [(27.5, 3.0, 30.5, 18.0), (30.5, 3.0, 43.0, 6.0)]
    R("06", "PAWN SHOP", cut(43.5, -2.5, 57.5, 11.5, dict(b=2.5, c=2.5)), 5.0, y=Y4, roof=flat(5.0), wall=[(1.25, "planks", "#8a4a5a"), (None, "tiles", "#d86a9a")], floor=("planks", "#b0705a"), ceil=("tin", "#5a4a8a"), light=NEON, level=0.65, amb=("#4a4fa8", 0.48), hero="a neon shop with a cage in the middle")
    R("07", "CART RUN", rect(47.5, -45.0, 53.5, -3.0), 4.0, y=Y4, roof=plus(across("z", 50.5, [(-3, 3.1), (-1.7, 4.0), (1.7, 4.0), (3, 3.1)]), along("z", [(-34, Y8 - Y4), (-8, 0)])), ground=along("z", [(-34, Y8 - Y4), (-8, 0)]), wall=[(1.2, "tin", "#c9702e"), (None, "brick", "#a8584a")], floor=("concrete", "#a08a80"), ceil=("tin", "#7a5a5a"), light=RUST, level=0.55, amb=("#4a4a98", 0.44), hero="a long slope with tracks of a thousand carts")
    saw = across("z", 34, [(-13, 6.4), (-4.6, 9.0), (-4.5, 6.4), (4.2, 9.0), (4.3, 6.4), (13, 9.0)])
    R("08", "SORTING HALL", rect(21.0, -54.0, 47.0, -30.0), 9.0, y=Y8, roof=saw, wall=[(1.0, "tin", "#3f6f64"), (4.2, "brick", "#e0a840"), (None, "tin", "#5f958c")], floor=("concrete", "#d0b880"), ceil=("tin", "#6fa098"), light=AMBER, level=0.7, amb=("#3f7f88", 0.52), step=1.6, hero="belts, chutes and a control desk under saw-tooth windows")
    R("09", "TOY GRAVE", cut(4.5, -46.0, 20.5, -30.0, 4.0), 6.0, y=Y8, roof=cone(12.5, -38, 2.0, 6.0, 8.0, 3.6, 8), ground=cone(12.5, -38, 4.2, -0.6, 5.6, 0.0, 12), wall=("cartons", "#7a5a9a"), floor=("concrete", "#9080b0"), ceil=("tin", "#5a4f80"), light="#b48cff", level=0.15, amb=("#6a55c8", 0.30), hero="a round grave of toys in the dark, a giant sits in it")
    R("10", "CABLE CRAWL", rect(-22.0, -37.5, 4.0, -33.5), 2.6, y=Y8, roof=across("x", -35.5, [(-2, 1.85), (-1.25, 2.6), (1.25, 2.6), (2, 1.85)]), ground=across("x", -35.5, [(-2, 0.45), (-1.45, 0.0), (1.45, 0.0), (2, 0.45)]), wall=("slats", "#5a7ad0"), floor=("checker", "#7f8fc0"), ceil=("tin", "#4f62a8"), light=BLUE, level=0.5, amb=("#3a4fc0", 0.46), step=1.0, hero="a six-sided duct full of live cables")
    R("11", "BAGGAGE HALL", cut(-50.5, -46.5, -22.5, -24.5, dict(a=3.0, d=3.0)), 7.0, y=Y8, roof=vault("x", -35.5, 11.0, 4.0, 7.0, 8), wall=[(1.2, "tin", "#d8dcc0"), (None, "tiles", "#a8c070")], floor=("tiles", "#c8c8a0"), ceil=("tin", "#8fa070"), light=GREEN, level=0.7, amb=("#5a62b0", 0.46), step=1.6, hero="a carousel that never stopped")
    R("12", "MOSH", rect(-39.0, -24.0, -34.0, 10.0), 4.0, y=Y8, roof=slant("z", -36.5, 2.5, 3.4, 4.4), wall=[(None, "planks", "#4a2f5e")], floor=("planks", "#8a5a8a"), ceil=("tin", "#3f2a50"), light=PINK, level=0.6, amb=("#6a2f9a", 0.48), hero="the wing of a stage with a crowd on both sides")
    R("13", "DUST ROOM", cut(-41.5, 10.5, -27.5, 28.5, dict(a=2.5, b=3.0)), 6.0, y=Y8, roof=across("z", -34.5, [(-7, 3.4), (-5.6, 5.0), (-4.2, 4.6), (-2.8, 5.8), (-1.4, 5.3), (0, 6.0), (1.4, 5.3), (2.8, 5.8), (4.2, 4.6), (5.6, 5.0), (7, 3.4)]), wall=("tin", "#c8a878"), floor=("concrete", "#c0a888"), ceil=("cartons", "#b89a78"), light=DUST, level=0.6, amb=("#8a6a78", 0.46), step=1.5, hero="the inside of a vacuum cleaner bag")
    R("14", "THE HOARD", cut(-46.5, 29.0, -14.5, 61.0, 7.0), 13.0, y=Y14, roof=cone(-30.5, 45, 3.0, 13.0, 16.0, 8.2, 8, 0), wall=[(3.75, "cartons", "#c98a50"), (7.5, "brick", "#a85a4a"), (None, "tin", "#7a5a68")], floor=("concrete", "#dcb488"), ceil=("tin", "#54488a"), light=SODIUM, level=0.65, amb=("#4a48b0", 0.44), step=2.0, hero="a cathedral of junk")
    D = k.door
    D("01", "02", 0.0, 4.25, 0); D("02", "03", 1.75, 24.95, 90, h=2.5); D("03", "04", 22.25, 25.0, 90, h=2.5); D("04", "05", 29.0, 18.25, 180, h=2.5); D("05", "06", 43.25, 4.5, 90, h=2.4); D("06", "07", 50.5, -2.75, 180, w=2.6, h=2.8); D("07", "08", 47.25, -41.5, 270, w=2.6, h=2.8); D("08", "09", 20.75, -39.6, 270); D("09", "10", 4.25, -35.5, 270, h=2.3); D("10", "11", -22.25, -35.5, 270, h=2.3)
    D("11", "12", -36.5, -24.25, 0, w=2.6, h=2.8); D("12", "13", -36.5, 10.25, 0, w=2.6, h=2.8); D("13", "14", -30.5, 28.75, 0, w=3.0, h=3.0)
    k.window("07", "08", 47.25, -32.4, 270, 3.2, 1.3, 1.0, bars=9); k.window("13", "14", -36.5, 28.75, 0, 3.6, 1.8, 1.0, form="octo", bars=0)
    for i, z in enumerate(DRY_Z):                                            # drums
        for s, n in ((-1, "L"), (1, "R")):
            k.recess("02", s * 1.5, z, -90 * s, 0.98, 0.98, 0.75, 0.62, form="round", n=16, look=("tin", "#8a97a0"), back=("tin", "#4a5560"))
    for i, (x, z, yaw) in enumerate(LOCKERS):
        k.recess("05", *k.snap("05", x, z, yaw), yaw, 0.5, 2.0, 0.5, look=("tin", "#3f5a68"), back=("tin", "#2f4654"))
    for x, z, yaw in ALCOVES:
        k.recess("07", x, z, yaw, 2.4, 2.5, 1.3, form="arch", rise=0.6, look=("brick", "#8a4a42"), back=("brick", "#8a4a42"), floor=("concrete", "#8a7a70"))
    for x, z, yaw in GATES:
        k.recess("08", x, z, yaw, 2.4, 2.5, 1.4, form="hex", look=("tin", "#c98a2e"), back=("slats", "#5a4a3a"), floor=("checker", "#8a8a70"))
    k.recess("11", -30.0, -46.5, 0, 2.2, 1.7, 1.2, 0.45, look=("tin", "#8a8a70"), back=("slats", "#3a3a3a")); k.recess("11", -43.0, -46.5, 0, 2.2, 1.7, 1.2, 0.45, look=("tin", "#8a8a70"), back=("slats", "#3a3a3a")); k.recess("11", -43.0, -24.5, 180, 2.2, 1.7, 1.2, 0.45, look=("tin", "#8a8a70"), back=("slats", "#3a3a3a")); k.recess("11", -29.0, -24.5, 180, 2.2, 1.7, 1.2, 0.45, look=("tin", "#8a8a70"), back=("slats", "#3a3a3a"))
    k.recess("14", -30.5, 61.0, 180, 4.0, 3.8, 3.4, look=("tin", "#c98a3a"), back=("slats", "#8a5a3a"), floor=("checker", "#c0a060"))
    k.nook("02", 0.0, 26.5, 180, "brolly", look=("tiles", "#e8b45a"), color="#fff0c8", w=2.3, h=2.45); k.nook("11", -50.5, -35.5, 90, "axe", look=("tin", "#e8703a"), color="#ffd0e4", w=3.0, h=3.2, depth=1.8); k.nook("13", -41.5, 24.0, 90, "shirtgun", look=("tin", "#3fa8a0"), color="#e8fff0", w=2.6, h=2.8)


# =============================================================================================== rooms
def lintel(k, x, z, yaw, w, h, y=0.0, color=SODIUM, style="iron", power=2.2, lamp=True):
    """A heavy frame round a doorway on this room's side, with a lamp over it. yaw looks into the room."""
    with k.here(x, z, yaw, y):
        k.bx(style, 0.20, h + 0.10, 0.16, -w / 2 - 0.12, 0, 0.05); k.bx(style, 0.20, h + 0.10, 0.16, w / 2 + 0.12, 0, 0.05); k.bx(style, w + 0.62, 0.24, 0.20, 0, h + 0.04, 0.06)
        if lamp:
            k.cage_lamp((0, h + 0.46, 0.02), (0, 0, 1), color, power, 6.0, 0.8)


def r01(k):
    k.into("01"); lintel(k, 0, 4.0, 180, 2.2, 2.6, color=SODIUM, power=2.6)
    k.lamp((0, 9.8, 0), "#fff0cc", 60.0, 14.0, (0, 0, 0), 30.0); k.lamp((0, 8.4, 0), "#ffe0a0", 5.0, 9.0); k.light_beam((0, 9.6, 0), (0, 1.6, -0.3), 0.8, 2.0, "#fff0c0", 0.20); k.bulbs((-3.9, 4.3, 1.4), (1.4, 4.5, -3.9), 9, sag=0.7, hues=("#ff5fa8", "#3ff0e0", "#ffd24a")); k.lamp((-2.7, 3.2, -1.2), "#ff3f9a", 7.0, 6.0); k.lamp((2.7, 3.0, 1.0), "#2fd8d0", 6.0, 6.0); k.lamp((0.8, 3.2, -3.0), "#8a5aff", 5.0, 5.5)
    for a in range(0, 360, 45):                                              # the rim of the chute and its bands
        k.T("iron", mf.box(0.78, 0.16, 0.10).move(0, 8.86, 0.98).rotate(y=a + 22.5))
    for x, z, yaw, w, h, seed in ((-3.3, 1.7, 62, 1.1, 1.1, 3), (3.35, 1.5, -66, 1.0, 2.0, 5), (-3.2, -2.4, 40, 1.3, 2.0, 9), (3.2, -2.5, -45, 1.2, 1.1, 4)):
        with k.here(x, z, yaw):
            k.cartons(w, h, 0.8, seed)
    for x, y, z, r, c, t in ((-1.7, 0.55, 0.6, 0.55, "#37314a", 0), (1.5, 0.75, 0.3, 0.50, "#3f4a3a", 1), (0.9, 1.1, -1.9, 0.62, "#4a3040", 2), (-1.3, 1.0, -1.7, 0.52, "#37314a", 3), (2.3, 0.05, 1.8, 0.46, "#2f3a4a", 4), (-2.5, 0.0, 0.1, 0.44, "#4a4030", 5), (0.2, 0.3, 1.9, 0.36, "#4a3040", 6)):
        k.bag(x, y - 0.12, z, r, c, 0.8, t)
    k.suitcase(0.8, 0.5, 0.25, 0, -0.85, 0.9, 0.75, 30, -50, 8); k.suitcase(0.7, 0.45, 0.22, 3, 1.95, 0.25, -0.9, -70, -30, 0); k.suitcase(0.9, 0.55, 0.26, 2, -2.1, 0.25, -0.9, 100, 20, 0); k.closed_umbrella((0.9, 0.7, 1.0), (0.5, 1, 0.3), "#ff3d94"); k.closed_umbrella((-0.9, 1.0, -0.2), (-0.7, 1, 0.1), "#1fa79a"); k.hat(1.0, 1.25, -0.6, "#d8402e")
    with k.here(0.55, 0.55, 150, 1.02, -12, 6):                              # the radio in the pile
        k.boxed(0.30, 0.52, 0.16, "radio"); k.T("black", rod((0.10, 0.5, 0), (0.10, 0.95, 0), 0.014)); k.glow(octa((0.10, 0.98, 0), 0.03), "#ff5a4a", 1.3); k.halo((0.10, 0.98, 0), 0.3, "#ff5a4a", 0.5)
    k.paint("g_crown", (-3.99, 4.1, 0.0), (1, 0, 0), 1.9); k.paint("g_arrow", (1.55, 3.45, 3.99), (0, 0, -1), 0.6, 0); k.paint("g_eyes", (3.99, 3.6, 0.2), (-1, 0, 0), 0.8); k.line((-3.7, 4.6, -1.6), (3.7, 4.9, -1.6), ["c_sock:0", "c_sock:1", "c_sock:2", "c_sock:3", "c_sock:1", "c_sock:2"], 0.5, 0.62, 2)
    k.pipe([(-2.9, 0, -3.3), (-2.9, 6.6, -3.3)], 0.13, "#b8492a"); k.pipe([(2.6, 0.0, 3.5), (2.6, 5.9, 3.5)], 0.10, "#6f8a2f"); k.vent((0, 4.4, -3.98), (0, 0, 1), 1.4, 1.4); k.poster("mama", (0, 2.95, -3.97), (0, 0, 1), 1.5, 1.5, 4)
    k.marks("start", [(0, -0.6, 0), (-0.9, -1.1, 10), (0.9, -1.0, 350), (0.0, -1.7, 0)], loose=True); k.marks("foe", [(-2.4, 2.5, 150), (2.3, 2.7, 210), (-3.3, -0.4, 90), (3.3, -0.4, 270), (0.0, 3.2, 180), (0.4, -3.4, 0)]); k.marks("item", [(-1.5, 2.9, 180), (1.5, 2.9, 180), (0.0, 1.9, 180)], loose=True); k.mark("exit", 0, 3.4, 0); k.mark("radio", 0.55, 0.55, 150, y=1.2)


def r02(k):
    k.into("02"); lintel(k, 0, 4.5, 0, 2.2, 2.6, lamp=False); lintel(k, 1.5, 24.95, 270, 2.2, 2.5, color=SODIUM, power=2.4)
    for i, z in enumerate(DRY_Z):
        for s, n in ((-1, "L"), (1, "R")):
            hot = (i * 2 + (s > 0)) % 3 == 0; c = ("#ff8a3a", "#ff4f8f", "#ffd24a")[(i + (s > 0)) % 3]
            with k.here(s * 1.5, z, -90 * s):                                # front plate: a ring, a panel with two eyes, feet
                k.inked(mf.torus(0.56, 0.055, 16, 5).rotate(x=90).move(0, 1.11, 0.03), rgb("#c9d2d6")); k.boxed(1.9, 0.30, 0.10, "amphead", 0, 1.88, 0.04, tint=(1.0, 1.0, 1.0) if i % 2 else (0.8, 1.0, 0.95)); k.bx("iron", 0.06, 1.55, 0.06, -1.36, 0.32, 0.02)
                k.lamp((0, 1.11, -0.35), c, 1.5 if hot else 0.5, 3.0); k.glow(mf.disc(0.10, 8).rotate(x=90).move(0.72, 0.62, 0.012), c if hot else "#6a3030", 1.2)
                if hot:
                    k.halo((0, 1.11, 0.05), 0.75, c, 0.22, (0, 0, 1)); k.light_beam((0, 1.11, -0.1), (0, 0.7, 1.7), 0.42, 0.7, c, 0.13)
            k.mark("dryer%s%d" % (n, i + 1), s * 1.56, z, -90 * s, y=0.62, loose=True)
    for z in (8.1, 13.7, 19.3):
        k.tube_lamp((0, 2.93, z - 0.6), (0, 2.93, z + 0.6), "#e0fff0", 4.2, 7.0)
    k.pipe([(-1.18, 2.42, 4.6), (-1.18, 2.42, 23.1)], 0.10, "#d8a24a", 2.8); k.pipe([(1.18, 2.42, 4.6), (1.18, 2.42, 23.1)], 0.10, "#3f8f86", 2.8)
    for z, c, a in ((7.0, "c_sock:1", 20), (11.0, "c_puddle", 0), (14.4, "c_sock:2", 200), (17.2, "c_oil", 0), (20.0, "c_sock:3", 80), (22.4, "c_puddle", 60)):
        k.paint(c, ((-0.5, 0.4)[int(z) % 2], 0.0, z), (0, 1, 0), 1.3 if "pud" in c else 0.42, a, up=(0, 0, 1), off=0.015)
    with k.here(-1.05, 25.9, 120):
        k.stand(6, 3)
    k.poster("bill:1", (-1.49, 1.75, 24.3), (1, 0, 0), 0.8, 0.8, 5); k.paint("g_hand", (-1.49, 1.6, 25.35), (1, 0, 0), 0.7)
    k.marks("start", [(-0.5, 5.4, 0), (0.5, 5.4, 0), (-0.5, 6.4, 0), (0.5, 6.4, 0)]); k.marks("foe", [(-0.6, 11.0, 180), (0.6, 13.6, 180), (-0.6, 16.4, 180), (0.6, 19.2, 180), (0.0, 22.4, 180)]); k.marks("item", [(0.0, 10.9, 0), (0.0, 16.5, 0), (-0.8, 23.8, 0)]); k.mark("exit", 0.6, 24.9, 90)


def r03(k):
    k.into("03"); lintel(k, 2.0, 24.95, 90, 2.2, 2.5, lamp=False); lintel(k, 22.0, 25.0, 270, 2.2, 2.5, Y4, color=DUSK, power=2.2)
    for x in (4.6, 9.4, 14.2, 19.0):                                         # ribs of the vault, a lamp at every second one
        for s in (-1, 1):
            k.mass(x - 0.22, 0, 25 + s * 1.75 - (0.24 if s > 0 else 0), x + 0.22, 1.95 + (Y4 if x > 16 else 0) * 0, 25 + s * 1.75 + (0.24 if s < 0 else 0), ("brick", "#a8643a"), solid=True, name="stone rib")
        a = np.linspace(0, math.pi, 9); q = [np.array([x, 1.9 + 1.52 * math.sin(t), 25 + 1.66 * math.cos(t)]) for t in a]; [k.T("rust", mf.beam(tuple(p0), tuple(p1), 0.30, 0.16)) for p0, p1 in zip(q[:-1], q[1:])]
    for x in (4.6, 9.4, 14.2, 19.0):
        k.bell_lamp(x + (0.0 if x < 15 else 0.0), 2.75, 25, 3.35, SODIUM, 9.0, 8.0, 0.27, 62, "moss", beam=2.0)
    for x, z, s in ((7.0, 24.0, 1), (11.8, 25.95, 2)):                       # cover, one on each side: the way between them stays open
        with k.here(x, z, 90):
            k.cartons(1.45, 1.1, 0.75, s)
    with k.here(17.6, 23.85, 0, Y4):
        k.heap(0, 0, 1.5, 0.75, 0.75, 4, "#a8845a", stuff=4, solid=True)
    with k.here(20.6, 26.2, 0, Y4):
        k.heap(0, 0, 1.3, 0.75, 0.9, 7, "#8a7a5a", stuff=4, solid=True)
    for x, y, z, r, c, t in ((3.0, 0, 26.3, 0.42, "#37314a", 0), (3.6, 0, 26.42, 0.32, "#4a4030", 1), (13.0, 0, 23.65, 0.40, "#37314a", 2), (15.4, 0.3, 26.35, 0.42, "#3f4a3a", 3)):
        k.bag(x, y - 0.03, z, r, c, 0.85, t)
    k.pipe([(2.1, 2.05, 23.42), (21.9, 2.05, 23.42)], 0.11, "#6f8a2f", 3.2); k.pipe([(2.1, 0.45, 26.6), (13.8, 0.45, 26.6)], 0.14, "#b8492a", 3.2)
    k.quad("props", (7.0, 1.25, 26.735), (0, 0, -1), 3.6, 1.8, uv=k.cells_["umbrellas"], off=0.02); k.paint("g_bolt", (11.9, 1.25, 23.27), (0, 0, 1), 1.5); k.paint("g_mouth", (17.2, 1.27, 26.73), (0, 0, -1), 1.1); k.poster("bill:0", (3.3, 1.45, 23.27), (0, 0, 1), 0.75, 0.75, -4); k.poster("bill:2", (16.8, 1.95, 23.27), (0, 0, 1), 0.75, 0.75, 6)
    for x, z, h, a in ((5.6, 25.4, 1.6, 0), (10.6, 24.6, 1.9, 70), (12.9, 25.3, 1.2, 160)):
        k.paint("c_puddle", (x, 0, z), (0, 1, 0), h, a, up=(0, 0, 1), off=0.015)
    k.paint("drips:0", (4.6, 2.6, 26.62), (0, 0, -1), 0.7, tint=(0.6, 0.8, 0.5)); k.paint("c_cobweb", (2.02, 2.55, 23.9), (1, 0, 0), 0.8)
    k.marks("start", [(2.9, 24.5, 90), (2.9, 25.5, 90), (3.8, 24.5, 90), (3.8, 25.5, 90)]); k.marks("foe", [(18.8, 25.2, 270), (17.4, 25.9, 270), (20.2, 24.6, 270), (15.2, 24.6, 270), (12.6, 24.8, 270), (9.6, 25.5, 270)]); k.marks("item", [(8.6, 24.2, 90), (13.2, 25.9, 90), (21.2, 25.0, 270)]); k.mark("exit", 21.3, 25.5, 90); k.marks("cover", [(6.2, 24.1, 90), (11.0, 25.9, 90)])


def windows_round(k, spots, color, r=0.7, power=3.0, reach=9.0, frame="wood"):
    """Round panes with a cross: (x, y, z, yaw off the wall)."""
    for x, y, z, yaw in spots:
        with k.here(x, z, yaw, y):
            k.glow(mf.disc(r, 14).rotate(x=90).move(0, 0, 0.03), color, 1.0); k.T(frame, mf.torus(r + 0.03, 0.07, 14, 4).rotate(x=90).move(0, 0, 0.04)); k.T(frame, rod((-r, 0, 0.06), (r, 0, 0.06), 0.04)); k.T(frame, rod((0, -r, 0.06), (0, r, 0.06), 0.04)); k.halo((0, 0, 0.1), r * 2.0, color, 0.22, (0, 0, 1)); k.lamp((0, 0, 0.7), color, power, reach)


def r04(k):
    k.into("04"); lintel(k, 22.5, 25.0, 90, 2.2, 2.5, lamp=False, style="wood"); lintel(k, 29.0, 18.5, 0, 2.2, 2.5, color=ICE, style="wood", power=1.6)
    k.lamp((29, 8.9, 25), "#fff0c0", 95.0, 12.0, (29, 0, 25), 17.0); k.lamp((29, 7.6, 25), "#ffe6b0", 3.0, 7.0); k.light_beam((29, 8.8, 25), (29, 0.1, 25), 0.75, 2.05, "#fff0c0", 0.24)
    windows_round(k, [(24.0, 3.0, 20.0, 45), (34.0, 3.0, 20.0, 315), (24.0, 3.0, 30.0, 135)], DUSK, 0.62, 3.4, 9.0)
    k.mass(25.5, 2.48, 29.2, 32.5, 2.70, 31.5, ("planks", "#6a4a6a"), ("planks", "#b08aa0"), under=True, name="wood gallery"); k.steps((31.75, 0, 25.7), (31.75, 2.70, 29.2), 1.2, ("planks", "#a8839a"), "wood", rails=True); k.rail((25.6, 2.70, 29.25), (31.1, 2.70, 29.25), style="wood"); [k.T("wood", mf.box(0.24, 2.48, 0.24).move(x, 0, 29.4)) for x in (25.8, 28.6)]
    for z in (22.0, 28.0):
        k.T("wood", mf.beam((22.7, 4.5, z), (35.3, 4.5, z), 0.26, 0.34))
    for x in (26.0, 32.0):
        k.T("wood", mf.beam((x, 4.85, 18.7), (x, 4.85, 31.3), 0.26, 0.34))
    for a, b in (((29, 7.4, 25), (23.4, 4.5, 25)), ((29, 7.4, 25), (34.6, 4.5, 25)), ((29, 7.4, 25), (29, 4.5, 19.4)), ((29, 7.4, 25), (29, 4.5, 30.6))):
        q = np.array(a) * 0.12 + np.array(b) * 0.88; k.T("wood", rod(q, np.array(b), 0.05))
    k.marks("high", [(24.6, 22.0, 60), (28.0, 22.0, 20), (31.0, 22.0, 330), (34.0, 22.0, 290), (24.6, 28.0, 120), (30.2, 28.0, 190), (33.6, 28.0, 240), (26.0, 25.0, 90), (32.0, 24.0, 270)], y=4.30); k.cur.marks["high8"]["y"] = k.cur.marks["high9"]["y"] = Y4 + 4.65
    for x, z, c, y in ((23.6, 22.0, "#d8402e", 4.3), (26.8, 22.0, "#1fa79a", 4.3), (29.6, 22.0, "#e2a21c", 4.3), (32.6, 22.0, "#7a5bd0", 4.3), (26.0, 20.4, "#ff3d94", 4.65), (32.0, 27.0, "#4a8fe0", 4.65), (26.0, 29.6, "#e2a21c", 4.65), (27.6, 28.0, "#b8492a", 4.3)):
        k.closed_umbrella((x, y, z), (0.05, -1, 0.04), c)
    for x, y, z, up, q in ((34.6, 5.3, 25.4, (-0.5, 1, 0.1), 0), (24.4, 0.55, 23.0, (0.3, 1, -0.6), 1), (33.9, 0.5, 28.6, (-0.7, 0.8, -0.4), 2), (28.2, 5.6, 20.4, (0, 1, 0.5), 2)):
        k.open_umbrella((x, y, z), up, 0.62, q)
    with k.here(34.0, 29.0, 225):
        k.cartons(1.6, 1.1, 0.8, 21)
    with k.here(24.2, 21.0, 45):
        k.heap(0, 0, 1.3, 0.9, 0.8, 11, "#7a6a8a", stuff=5)
    with k.here(26.6, 30.7, 0, 2.70):
        k.cartons(1.0, 1.1, 0.7, 5)
    with k.here(33.6, 20.4, 315):
        k.crate(1.1, 1.1, 0.9, tint=(0.8, 0.7, 1.0)); k.crate(0.7, 0.6, 0.6, 0.1, 1.1, 0, 20, (0.9, 0.7, 0.9), False)
    k.pick(26.0, 2.70 + 1.0, 31.15, 180); k.paint("g_eyes", (35.49, 2.4, 25.6), (-1, 0, 0), 1.0); k.poster("bill:2", (30.6, 1.6, 31.47), (0, 0, -1), 0.9, 0.9, 3); k.paint("c_cobweb", (25.52, 4.0, 18.52), (0, 0, 1), 0.9)
    k.marks("start", [(23.5, 24.5, 90), (23.5, 25.5, 90), (24.4, 24.4, 90), (24.4, 25.6, 90)]); k.marks("foe", [(33.9, 24.0, 270), (33.9, 26.2, 270), (27.2, 27.6, 160), (27.0, 20.2, 20), (31.6, 20.0, 340), (28.6, 30.4, 180)]); k.marks("item", [(29.0, 26.2, 180), (34.6, 22.4, 270), (24.0, 27.2, 90)]); k.mark("item4", 29.6, 30.6, 180, up=4.0); k.mark("exit", 29.0, 19.4, 180)
    k.mark("light", 29.0, 25.0, 0)                                          # the pool under the skylight


def r05(k):
    k.into("05"); lintel(k, 29.0, 18.0, 180, 2.2, 2.45, lamp=False); lintel(k, 43.0, 4.5, 270, 2.2, 2.4, lamp=False); r = k.cur
    for a, b, p in (((29, 2.92, 15.2), (29, 2.92, 13.8), 3.6), ((29, 2.92, 9.0), (29, 2.92, 7.6), 3.4), ((33.6, 2.92, 4.5), (35.0, 2.92, 4.5), 3.4), ((39.6, 2.92, 4.5), (41.0, 2.92, 4.5), 3.6)):
        k.tube_lamp(a, b, ICE, p, 6.5)
    k.tube_lamp((29.0, 2.92, 12.2), (29.0, 2.92, 10.9), "#33485a", 0.0001, 0.5, lamps=1)
    for i, (x, z, yaw) in enumerate(LOCKERS):
        x, z = k.snap("05", x, z, yaw); f = np.array([math.sin(math.radians(yaw)), math.cos(math.radians(yaw))]); k.mark("locker%d" % (i + 1), x - f[0] * 0.25, z - f[1] * 0.25, yaw, y=0.0, loose=True)
        with k.here(x, z, yaw):
            for s in (-1, 1):
                k.bx("iron", 0.05, 2.04, 0.05, s * 0.265, 0, 0.0)
            k.bx("iron", 0.58, 0.06, 0.05, 0, 2.0, 0.0)
    x, z = k.snap("05", *LOCKERS[7][:2], LOCKERS[7][2])
    with k.here(x, z, LOCKERS[7][2]):                                        # the honest one
        k.bx("steel", 0.48, 0.04, 0.46, 0, 0.95, -0.24); k.lamp((0, 1.75, -0.2), "#ffd88a", 1.6, 3.0); k.glow(octa((0, 1.92, -0.2), 0.05), "#ffd88a", 1.3); k.halo((0, 1.5, 0.0), 0.7, "#ffd88a", 0.30); k.bx("sea", 0.05, 1.96, 0.46, 0.27, 0.02, 0.24, (1, 1, 1)); k.closed_umbrella((-0.18, 0.05, -0.38), (0.1, 1, 0), "#d8402e")
    k.mark("item1", x, z + 0.24, 180, y=1.02, loose=True)
    with k.here(28.2, 3.7, 45):                                              # the shrine of odd socks looks up the corridor
        k.poster("shrine", (0, 1.55, 0.02), (0, 0, 1), 1.45, 1.45); k.bx("wood", 1.5, 0.62, 0.42, 0, 0, 0.24); k.block((0, 0.31, 0.24), (1.5, 0.62, 0.42), "wood altar"); [k.candle((u, 0.62, 0.30 + 0.05 * (i % 2)), 0.10 + 0.05 * (i % 3), "#ffb95a", 1.3 if i in (1, 4) else 0.0) for i, u in enumerate((-0.62, -0.42, -0.2, 0.22, 0.44, 0.62))]; k.lamp((0, 1.0, 0.9), "#ffb060", 3.0, 5.5)
    k.line((27.55, 2.45, 7.6), (30.45, 2.45, 7.6), ["c_sock:1", "c_sock:3", "c_sock:0", "c_sock:2"], 0.2, 0.42, 4); k.line((36.8, 2.4, 3.05), (36.8, 2.4, 5.95), ["c_glove:1", "c_sock:2", "c_glove:3", "c_sock:1"], 0.2, 0.42, 5)
    k.pipe([(27.9, 2.62, 17.9), (27.9, 2.62, 4.9), (29.4, 2.62, 3.4), (42.9, 2.62, 3.4)], 0.09, "#4a8fb0", 2.5)
    for x, z, h, a in ((28.6, 13.0, 1.5, 0), (29.6, 6.3, 1.7, 70), (37.2, 4.9, 1.6, 120)):
        k.paint("c_puddle", (x, 0, z), (0, 1, 0), h, a, up=(0, 0, 1), off=0.015)
    k.paint("g_hand", (30.49, 1.5, 16.4), (-1, 0, 0), 0.9); k.paint("skull", (33.0, 1.55, 5.99), (0, 0, -1), 0.7, -8); k.paint("c_cobweb", (27.52, 2.2, 17.4), (1, 0, 0), 0.8); k.paint("g_note", (41.8, 1.6, 3.01), (0, 0, 1), 0.7); k.suitcase(0.7, 0.45, 0.22, 1, 30.2, 0, 11.6, 95); k.bag(27.95, -0.02, 9.9, 0.36, "#3a4a5a")
    k.marks("start", [(28.5, 17.0, 180), (29.5, 17.0, 180), (28.5, 16.0, 180), (29.5, 16.0, 180)]); k.marks("foe", [(28.6, 10.6, 0), (29.3, 5.4, 0), (33.0, 4.6, 270), (36.6, 4.2, 270), (39.4, 4.9, 270)]); k.mark("item2", 28.4, 7.9, 0); k.mark("item3", 38.6, 5.3, 270); k.mark("exit", 42.1, 4.5, 90)


def r06(k):
    k.into("06"); lintel(k, 43.5, 4.5, 90, 2.2, 2.4, lamp=False, style="plum"); lintel(k, 50.5, -2.5, 0, 2.6, 2.8, color=RUST, style="plum", power=2.4)
    for x0, x1 in ((46.4, 51.4), (53.2, 57.4)):                              # the counter with its cage
        w = x1 - x0; c = (x0 + x1) / 2
        with k.here(c, 7.4, 180):
            k.counter(w, 1.1, 0.75, ("planks", "#c9683a"), ("planks", "#ffc45a"))
        k.bars((x0, 1.1, 7.6), (x1, 1.1, 7.6), 1.5, 0.2, "brass"); k.block((c, 1.85, 7.6), (w, 1.5, 0.08), "metal cage")
    k.bx("brass", 0.14, 2.6, 0.14, 51.4, 0, 7.6); k.bx("brass", 0.14, 2.6, 0.14, 53.2, 0, 7.6); k.bx("brass", 0.14, 2.6, 0.14, 46.4, 0, 7.6)
    for x, y, c in ((51.3, 4.12, "#ff3d94"), (52.3, 3.78, "#ffd24a"), (53.3, 4.12, "#3ff0e0")):                             # over the way in: the oldest sign of the trade is three balls, here it is three guitar picks (rings, until 0.5.4)
        a = np.linspace(0, 2 * math.pi, 19)[:-1]; r = 0.46 * (1 + 0.17 * np.cos(3 * (a + math.pi / 2))); k.neon([(x + q * math.cos(t), y + q * math.sin(t), 7.55) for t, q in zip(a, r)], c, 5.0, 8.0, (0, 0, -1), True, 0.04, 0.0)
        k.T("black", rod((x, 5, 7.6), (x, y + 0.40, 7.6), 0.02))
    for x, z, yaw, w, h, s in ((47.0, 11.2, 180, 2.4, 2.4, 0), (49.6, 11.2, 180, 2.4, 2.9, 1), (52.2, 11.2, 180, 2.4, 2.4, 0), (57.2, 4.0, 270, 2.4, 2.4, 1), (57.2, 1.4, 270, 2.2, 2.0, 0), (45.6, -2.2, 0, 2.6, 2.4, 1), (43.8, 9.6, 90, 2.2, 2.4, 0)):
        with k.here(x, z, yaw):
            k.rack(w, h, 0.5, s, style="plum")
    for x, z, yaw, c in ((47.4, 1.4, 0, "#3ff0e0"), (53.6, 2.4, 90, "#ff5fa8")):                                            # glass cases, lit from inside
        with k.here(x, z, yaw):
            k.bx("wood", 2.0, 0.62, 0.9, 0, 0, 0); k.bx("brass", 2.04, 0.06, 0.94, 0, 1.06, 0); [k.bx("brass", 0.06, 0.46, 0.06, sx * 0.98, 0.62, sz * 0.43) for sx in (-1, 1) for sz in (-1, 1)]; k.block((0, 0.55, 0), (2.0, 1.1, 0.9), "wood case"); k.lamp((0, 1.0, 0), c, 2.0, 4.5); k.glow(mf.box(1.8, 0.03, 0.05).move(0, 1.02, 0.36), c, 1.2); k.glow(mf.box(1.8, 0.03, 0.05).move(0, 1.02, -0.36), c, 1.2); [k.glass((0, 0.85, s * 0.46), (0, 0, s), 1.9, 0.42, c, 0.16) for s in (-1, 1)]
            k.hat(-0.6, 0.62, 0, "#e2a21c"); k.boxed(0.36, 0.26, 0.26, "radio", 0.05, 0.62, 0); k.bag(0.62, 0.60, 0, 0.17, "#ff3d94")
    k.quad("props", (57.49, 3.3, 5.0), (-1, 0, 0), 4.6, 2.3, uv=k.cells_["gloves"], off=0.02); k.poster("tv", (43.51, 1.9, 1.5), (1, 0, 0), 1.0, 1.0, 3); k.poster("bill:3", (43.51, 2.0, -0.6), (1, 0, 0), 0.9, 0.9, -5); k.paint("g_mouth", (43.51, 3.6, 7.4), (1, 0, 0), 1.7); k.poster("clock", (48.0, 3.7, 11.47), (0, 0, -1), 1.1, 1.1, 0)
    k.bell_lamp(49.0, 3.3, 4.2, 5.0, "#ffd0a0", 11.0, 9.0, 0.36, 66, "pink", 2.4); k.bell_lamp(54.6, 3.3, 4.6, 5.0, "#ffd0a0", 9.0, 9.0, 0.36, 66, "pink", 2.4); k.bell_lamp(49.4, 2.9, 9.6, 5.0, "#5fe8ff", 15.0, 9.0, 0.30, 74, "sea"); k.bell_lamp(55.0, 2.9, 9.4, 5.0, "#5fe8ff", 14.0, 9.0, 0.30, 74, "sea"); k.bulbs((43.6, 3.9, 11.0), (50.4, 4.4, 7.7), 9, sag=0.5, hues=("#ff5fa8", "#ffd24a", "#3ff0e0")); k.bulbs((53.2, 4.4, 7.7), (57.4, 4.0, -0.2), 9, sag=0.5, hues=("#ff5fa8", "#ffd24a", "#3ff0e0"))
    with k.here(50.2, 3.4, 0, 0.0):
        k.quad(k.sheet_of["rug"], (0, 0.012, 0), (0, 1, 0), 4.0, 4.0, up=(0, 0, 1), uv=k.cells_["rug"], tint=(0.9, 0.8, 0.9))
    with k.here(46.6, -0.4, 90):
        k.clothes_rack(2.0, 1.7, 3)
    k.tourcase(1.4, 0.9, 0.8, 1, 55.9, 0, -1.2, 45); k.suitcase(0.8, 0.5, 0.25, 3, 55.9, 0.98, -1.2, 30); k.stand(4, 9)if False else None
    k.marks("start", [(44.5, 4.0, 90), (44.5, 5.0, 90), (45.4, 4.0, 90), (45.4, 5.0, 90)]); k.marks("foe", [(52.3, 6.0, 200), (49.0, 9.4, 180), (55.2, 9.2, 200), (55.9, 6.0, 250), (52.2, -0.6, 330), (48.4, -1.0, 20), (46.4, 6.3, 120)]); k.marks("item", [(52.3, 9.6, 180), (55.6, 3.6, 270), (45.4, 1.9, 60)]); k.marks("high", [(49.6, 11.1, 180), (57.0, 4.0, 270), (45.6, -2.1, 0), (43.9, 9.6, 90)], y=2.5); k.cur.marks["high1"]["y"] = Y4 + 3.0; k.mark("counter", 52.3, 8.6, 180); k.mark("exit", 50.5, -1.5, 180)


def r07(k):
    k.into("07"); r = k.cur; g = lambda z: float(r.ground(50.5, z)); lintel(k, 50.5, -3.0, 180, 2.6, 2.8, lamp=False); lintel(k, 47.5, -41.5, 90, 2.6, 2.8, g(-41.5), color=AMBER, power=2.6)      # noqa: E731
    for x in (48.0, 53.0):                                                   # buffers that have seen a few carts
        k.boxed(0.8, 1.0, 0.35, "hazard", x, 0, -3.25); k.inked(mf.cylinder(0.16, 0.22, 8).rotate(x=-90).move(x, 0.62, -3.42), rgb("#d8402e")); k.block((x, 0.5, -3.35), (0.8, 1.0, 0.5), "metal buffer")
    for i, z in enumerate((-6.5, -15.2, -23.8, -31.4, -39.5)):
        k.bell_lamp(50.5, g(z) + 3.0, z, g(z) + 3.95, "#ff9a4a", 11.0, 8.5, 0.34, 60, "rust", 2.6)
    for i, (x, z, yaw) in enumerate(ALCOVES):
        f = math.sin(math.radians(yaw)); y = g(z); k.mark("alcove%d" % (i + 1), x - f * 0.55, z, yaw); k.cage_lamp((x + f * 0.03, y + 2.82, z), (f, 0, 0), "#7fd0ff", 1.8, 4.5, 0.8); k.paint("c_stripes", (x + f * 0.75, y, z), (0, 1, 0), 0.62, 90, up=(0, 0, 1), aspect=3.4, off=0.018)
    for x in (49.3, 51.7):                                                   # the tracks
        for a, b in ((-3.2, -8.0), (-8.0, -34.0), (-34.0, -44.6)):
            k.P(mf.beam((x, g(a) + 0.006, a), (x, g(b) + 0.006, b), 0.16, 0.02), "#4a3a3f")
    for z in (-11.2, -19.4, -28.6, -37.4):                                   # ribs
        for s in (-1, 1):
            k.T("rust", mf.box(0.22, 3.1, 0.34).move(50.5 + s * 2.89, g(z), z)); k.T("rust", mf.beam((50.5 + s * 2.95, g(z) + 3.02, z), (50.5 + s * 1.7, g(z) + 3.93, z), 0.34, 0.2))
        k.T("rust", mf.beam((48.8, g(z) + 3.93, z), (52.2, g(z) + 3.93, z), 0.34, 0.2))
    k.quad("props", (50.5, g(-45) + 1.95, -44.99), (0, 0, 1), 3.0, 3.0, uv=k.cells_["mama"], off=0.02); k.lamp((50.5, g(-45) + 3.3, -43.6), "#ffb0d0", 7.0, 6.0); k.cart(52.6, g(-43.4), -43.5, 200); k.cart(52.3, g(-42) + 0.45, -41.6, 60, 0, 95); k.cart(48.4, g(-32.4), -32.4, 5, 0, 0); k.cart(48.4, g(-33.0) + 0.02, -33.1, 5)
    k.block((52.5, g(-43) + 0.5, -43.4), (0.8, 1.0, 1.2), "metal cart"); k.block((48.4, g(-32.7) + 0.5, -32.8), (0.75, 1.0, 1.8), "metal cart")
    k.paint("g_arrow", (47.52, 1.7, -7.0), (1, 0, 0), 0.9); k.paint("g_crown", (53.48, g(-13.5) + 1.8, -13.3), (-1, 0, 0), 2.0); k.paint("g_bolt", (47.52, g(-17) + 1.7, -17.0), (1, 0, 0), 1.6); k.paint("g_eyes", (53.48, g(-30) + 1.9, -30.3), (-1, 0, 0), 1.0); k.poster("bill:0", (53.48, g(-21.6) + 1.7, -21.6), (-1, 0, 0), 0.9, 0.9, 6); k.poster("bill:3", (47.52, g(-25.0) + 1.7, -25.2), (1, 0, 0), 0.9, 0.9, -4)
    k.pipe([(47.75, 2.9, -3.1), (47.75, 2.9 + g(-8), -8), (47.75, 2.9 + g(-34), -34), (47.75, 2.9 + g(-44), -44.9)], 0.10, "#4f6a8a", 4.0)
    for x, z, h, a in ((50.0, -12.5, 1.8, 0), (51.2, -28.0, 2.0, 70), (49.6, -39.6, 1.8, 140)):
        k.paint("c_oil" if z == -28.0 else "c_puddle", (x, g(z) + 0.004, z), (0, 1, 0.0577 if -34 < z < -8 else 0), h, a, up=(0, 0, 1), off=0.018)
    k.marks("start", [(50.0, -4.2, 180), (51.0, -4.2, 180), (50.0, -5.2, 180), (51.0, -5.2, 180)]); k.marks("foe", [(49.6, -36.0, 0), (51.4, -37.0, 0), (49.4, -29.0, 0), (51.6, -22.0, 0), (49.2, -43.0, 20)]); k.marks("cart", [(50.0, -42.6, 0), (51.4, -39.0, 0)]); k.mark("wall", 50.5, -4.0, 0, loose=True); k.marks("item", [(49.0, -10.6, 180), (52.4, -20.2, 270), (52.0, -31.5, 270)]); k.mark("coatcheck", 48.9, -41.5, 90); k.mark("exit", 48.4, -41.5, 270)


def r08(k):
    k.into("08"); r = k.cur; lintel(k, 47.0, -41.5, 270, 2.6, 2.8, lamp=False); lintel(k, 21.0, -39.6, 90, 2.2, 2.6, color="#b48cff", power=1.8)
    k.mass(21.0, 2.98, -54.0, 25.6, 3.20, -30.0, ("tin", "#c98a2e"), ("checker", "#c8b070"), ("tin", "#6a6a48"), under=True, step=1.6, name="metal gallery"); k.steps((30.9, 0, -51.9), (25.6, 3.20, -51.9), 1.6, ("checker", "#c8b070"), "mustard"); k.steps((30.9, 0, -32.1), (25.6, 3.20, -32.1), 1.6, ("checker", "#c8b070"), "mustard"); k.rail((25.55, 3.20, -51.0), (25.55, 3.20, -33.0), style="mustard")
    for z in (-49.5, -44.6, -34.6):
        k.pillar(25.1, z, 2.98, 0.24, ("tin", "#c98a2e"), sides=6, cap=None)
    with k.here(24.3, -42.0, 90, 3.20):                                      # the desk, and the lamp over it
        k.bx("moss", 2.4, 0.86, 0.75, 0, 0, 0); k.quad("props", (0, 1.02, 0.03), (0, 0.86, -0.5), 2.3, 1.0, up=(0, 0.5, 0.86), uv=k.cells_["desk"], off=0.02); k.bx("moss", 2.4, 0.42, 0.12, 0, 0.84, 0.34); k.block((0, 0.62, 0), (2.4, 1.25, 0.8), "metal desk")
    k.bell_lamp(23.6, 6.0, -42.0, 7.0, "#fff0c0", 9.0, 7.0, 0.30, 50, "red", 2.6); k.mark("desk", 23.2, -42.0, 90, up=5.0); k.lamp((22.6, 3.4, -52.6), "#6fd0c8", 6.0, 8.0); k.lamp((22.6, 3.4, -31.4), "#6fd0c8", 4.0, 7.0)
    for y, z in ((7.7, -51.0), (7.7, -46.0), (7.7, -41.0), (7.7, -36.0), (7.7, -32.0)):                                    # saw-tooth panes
        for x in (29.38, 38.18):
            k.quad("glow", (x, y, z), (-1, 0, 0), 3.9 if z != -32.0 else 2.4, 1.9, tint=rgb("#ffe6a8") * 1.05); [k.T("black", mf.box(0.06, 1.9, 0.08).move(x - 0.02, y - 0.95, z + u)) for u in (-1.0, 0.0, 1.0)]
    for x in (28.4, 37.2):
        for z in (-49.0, -42.0, -35.0):
            k.lamp((x, 7.6, z), "#ffdf9a", 95.0, 16.0, (x - 3.6, 0, z), 40.0); k.lamp((x + 0.4, 7.7, z), "#ffe2a0", 9.0, 8.0, (x - 6, 8.6, z), 80.0)
    for z in (-50, -42, -34):
        k.lamp((44.0, 7.4, z), "#ffc878", 20.0, 13.0, (43.5, 0, z), 66.0)
    for x, z in ((37.2, -49.0), (37.2, -42.0), (28.4, -35.0)):
        k.light_beam((x + 0.6, 7.7, z), (x - 4.2, 0.6, z), 1.1, 2.1, "#ffe6a8", 0.27)
    k.belt([(43.2, 1.02, -36.4), (33.2, 1.02, -36.4)], 1.15, "red"); k.belt([(43.2, 1.02, -47.6), (33.2, 1.02, -47.6)], 1.15, "red"); k.belt([(46.9, 5.3, -42.0), (36.0, 5.3, -42.0), (29.6, 4.4, -42.0)], 1.2, "mustard", 0, solid=False)
    for x in (44.5, 40.5, 36.6, 32.0):
        for s in (-1, 1):
            k.T("black", rod((x, 5.1 if x > 34 else 4.6, -42 + s * 0.65), (x, 8.0 if x < 38 or x > 43 else 7.0, -42 + s * 0.65), 0.03))
    g = np.random.default_rng(8)
    for i, (x, y, z) in enumerate([(41.8, 1.03, -36.4), (39.6, 1.03, -36.3), (36.0, 1.03, -36.5), (34.4, 1.03, -36.4), (42.2, 1.03, -47.6), (38.6, 1.03, -47.5), (36.8, 1.03, -47.7), (34.0, 1.03, -47.6), (44.6, 5.31, -42), (42.0, 5.31, -42.1), (39.4, 5.31, -41.9), (37.0, 5.31, -42)]):
        if i % 3 == 1:
            k.suitcase(0.85, 0.52, 0.28, i, x, y, z, float(g.uniform(-30, 30)))
        else:
            v = float(g.uniform(0.45, 0.75)); k.boxed(v * 1.2, v, 0.7, "box:%d" % (i % 3), x, y, z, ry=float(g.uniform(-25, 25)))
    for x, z, yaw, w, h, s in ((38.6, -41.6, 0, 1.7, 2.0, 31), (32.2, -43.2, 90, 1.7, 2.0, 32), (44.9, -51.6, 45, 1.8, 2.0, 33), (45.0, -32.6, 135, 1.7, 1.1, 34)):
        with k.here(x, z, yaw):
            k.cartons(w, h, 1.1, s)
    k.tourcase(1.6, 0.95, 0.9, 0, 28.6, 0, -47.0, 20); k.tourcase(1.4, 0.85, 0.8, 2, 28.7, 1.03, -47.0, 30, False); k.tourcase(1.6, 0.95, 0.9, 1, 28.8, 0, -36.8, -15)
    for i, (x, z, yaw) in enumerate(GATES):
        f = math.cos(math.radians(yaw)); k.mark("gate%d" % (i + 1), x, z - f * 0.55, yaw, loose=True); k.cage_lamp((x, 2.95, z + f * 0.03), (0, 0, f), "#ff5a3a", 2.6, 6.0); k.paint("c_stripes", (x, 0, z + f * 0.55), (0, 1, 0), 0.7, 0, up=(0, 0, 1), aspect=3.6, off=0.016); k.lamp((x, 1.9, z - f * 0.8), "#ffb060", 1.4, 3.2)
    for z, s in ((-53.4, 0), (-51.2, 1), (-31.0, 0)):
        with k.here(21.35, z, 90, 3.20):
            k.rack(2.0 if z != -31.0 else 1.8, 2.0, 0.55, s, style="mustard")
    k.pick(21.5, 3.20 + 0.5, -49.7, 90); k.crate(0.8, 0.8, 0.8, 22.2, 3.2, -49.8, 10)
    k.quad("props", (34.4, 2.35, -30.01), (0, 0, -1), 3.4, 1.7, uv=k.cells_["umbrellas"], off=0.02) if False else None; k.paint("g_mouth", (36.3, 2.6, -30.01), (0, 0, -1), 2.6); k.paint("g_crown", (36.3, 2.6, -53.99), (0, 0, 1), 2.8); k.paint("g_eyes", (46.99, 2.6, -48.0), (-1, 0, 0), 1.4); k.poster("clock", (46.99, 4.1, -36.8), (-1, 0, 0), 1.3, 1.3); k.poster("fan", (46.98, 6.2, -50.6), (-1, 0, 0), 1.9, 1.9, 0); k.pipe([(46.6, 0, -53.6), (46.6, 6.6, -53.6)], 0.18, "#6f8a2f"); k.pipe([(46.7, 3.6, -53.5), (46.7, 3.6, -43.4)], 0.13, "#b8492a", 3.0)
    k.marks("start", [(45.8, -42.0, 270), (45.8, -41.0, 270), (44.8, -42.1, 270), (44.8, -40.9, 270)]); k.marks("foe", [(28.2, -40.0, 90), (28.2, -44.6, 90), (35.6, -33.4, 180), (36.0, -50.4, 0), (30.0, -49.4, 45), (43.6, -39.0, 200), (41.4, -44.6, 0), (33.6, -40.2, 90)]); k.mark("foe9", 23.4, -36.4, 90, up=5.0); k.mark("foe10", 23.4, -47.4, 90, up=5.0); k.marks("item", [(31.0, -34.6, 120), (31.6, -49.6, 60), (44.4, -45.0, 270)]); k.mark("item4", 22.6, -34.0, 90, up=5.0); k.marks("high", [(40.8, -42.0, 270), (33.0, -42.0, 270)], y=5.6); k.marks("cover", [(38.6, -43.2, 0), (32.2, -41.6, 90), (38.0, -35.2, 0), (38.0, -48.9, 0)]); k.mark("exit", 22.2, -39.6, 270)
    k.mark("beltA0", 42.8, -36.4, 270, up=2.0, loose=True); k.mark("beltA1", 33.6, -36.4, 270, up=2.0, loose=True); k.mark("beltB0", 42.8, -47.6, 270, up=2.0, loose=True); k.mark("beltB1", 33.6, -47.6, 270, up=2.0, loose=True)      # ends of the red belts, in running direction


def ball(k, x, y, z, r, colors, turn=0.0):
    """A toy ball in colored slices."""
    m = mf.sphere(r, 16, 8); c = m.P[m.I].mean(1); q = np.floor((np.degrees(np.arctan2(c[:, 0], c[:, 2])) % 360) / 45).astype(int) % len(colors)
    for i, col in enumerate(colors):
        k.P(m.select(q == i).rotate(x=24, y=turn).move(x, y, z), col)


def r09(k):
    k.into("09"); r = k.cur; lintel(k, 20.5, -39.6, 270, 2.2, 2.6, lamp=False); lintel(k, 4.5, -35.5, 90, 2.2, 2.3, color=BLUE, power=1.4)
    k.flood((12.5, 5.3, -34.6), (12.5, -0.6, -38.2), "#d8b8ff", 30.0, 10.0, 26, 0.95, 0.20, 0.26); k.lamp((12.5, 4.5, -38), "#7a5ae0", 2.4, 9.0)
    for x, z, yaw, s in ((14.6, -45.6, 0, 0), (10.4, -45.6, 0, 1), (4.95, -40.0, 90, 0)):
        with k.here(x, z, yaw):
            k.rack(2.6, 2.4, 0.55, s, style="plum")
    for x, z, rx, rz, h, s, yaw in ((6.9, -43.6, 1.9, 1.2, 1.5, 41, 45), (18.0, -43.5, 1.8, 1.2, 1.3, 42, -45), (18.2, -32.4, 1.7, 1.1, 1.4, 43, 225), (7.6, -31.9, 1.4, 0.9, 1.0, 44, 135)):
        with k.here(x, z, yaw):
            k.heap(0, 0, rx, rz, h, s, "#7a5a9a", stuff=8)
    for x, z, yaw, c, h, pic in ((16.4, -41.6, 20, "#ff5fa8", 1.1, "bill:1"), (8.2, -40.2, -15, "#ffd24a", 1.1, "bill:3"), (15.4, -33.2, 40, "#3fd0c0", 1.1, "bill:0"), (15.3, -33.3, 10, "#ffd24a", 0.7, "bill:2")):      # toy blocks as tall as a hip
        y = 1.1 if h < 1 else 0.0
        with k.here(x, z, yaw, y):
            k.boxed(h, h, h, pic, tint=(0.95, 0.9, 1.0)); k.block((0, h / 2, 0), (h, h, h), "wood toy block")
    with k.here(12.5, -31.0, 180):                                           # somebody jumped out of the box years ago and never went back in
        k.boxed(1.35, 1.2, 1.35, "bill:0", tint=(1.0, 0.85, 1.0)); k.block((0, 0.6, 0), (1.35, 1.2, 1.35), "wood toy box"); k.P(mf.box(1.35, 0.07, 1.30).rotate(x=-62).move(0, 1.80, -0.98), "#ff5fa8")
        a = np.linspace(0, 5 * 2 * math.pi, 41); path = [(0.30 * math.cos(t), 1.2 + 1.05 * t / a[-1], 0.30 * math.sin(t) + 0.16 * math.sin(math.pi * t / a[-1])) for t in a]; k.pipe(path, 0.045, "#c8d0e0", 0)
        ball(k, 0, 2.62, 0.05, 0.44, ("#ffd24a",)); k.paint("g_eyes", (0, 2.72, 0.47), (0, 0.10, 1), 0.62, off=0.03); k.paint("g_mouth", (0, 2.42, 0.45), (0, -0.25, 1), 0.42, off=0.03); k.P(mf.cone(0.24, 0.55, 10).move(0, 2.98, 0.02), "#3fd0c0"); ball(k, 0, 3.56, 0.02, 0.09, ("#ff5fa8",)); k.lamp((0, 3.3, 1.9), "#ffd890", 4.0, 5.0)
    for x, z, r, c in ((19.4, -35.5, 0.52, ("#ff5a3a", "#fff0d0")), (15.9, -31.4, 0.40, ("#3f8fff", "#ffd24a")), (5.6, -42.1, 0.46, ("#3fd0a0", "#ff5fa8")), (16.6, -44.9, 0.34, ("#ffd24a", "#8a5aff"))):
        ball(k, x, r, z, r, c, turn=x * 3); k.block((x, r, z), (r * 1.4, r * 2, r * 1.4), "rubber ball")
    for x, z in ((5.7, -33.2), (19.2, -42.2)):                               # rings on a stick, biggest first
        k.P(mf.cylinder(0.08, 1.35, 8).move(x, 0, z), "#e8d0a0"); [k.P(mf.torus(0.52 - 0.075 * i, 0.13, 14, 6).move(x + 0.02 * (i % 2), 0.13 + 0.235 * i, z), c) for i, c in enumerate(("#ff5a3a", "#ff9a3a", "#ffd24a", "#3fd0a0", "#3f8fff"))]; k.block((x, 0.65, z), (1.0, 1.3, 1.0), "wood toy rings")
    g = np.random.default_rng(9)
    for i in range(9):                                                       # somebody is awake
        a = math.radians(20 + i * 40 + float(g.uniform(-8, 8))); x, z = 12.5 + 7.0 * math.sin(a), -38 + 7.0 * math.cos(a); y = float(g.uniform(0.5, 2.6)); c = ("#ffe14a", "#8effb0", "#ff8ac0")[i % 3]; s = np.array([math.cos(a), 0, -math.sin(a)]); [k.glow(octa(np.array([x, y, z]) + s * e, 0.055, 0.075), c, 1.25) for e in (-0.11, 0.11)]
    for i in range(10):                                                      # paper stars under the roof
        a = i * 0.9; q = 2.4 + 0.42 * i; x, z = 12.5 + q * math.sin(a), -38 + q * math.cos(a); y = 4.6 - 0.12 * i; k.T("black", rod((x, y, z), (x, y + 1.5, z), 0.006)); k.glow(octa((x, y, z), 0.07, 0.10), "#ffe9a0", 1.1); k.halo((x, y, z), 0.42, "#ffd890", 0.28); k.lamp((x, y - 0.25, z), "#ffd890", 3.2, 5.0)
    k.paint("g_note", (12.5, 2.9, -45.99), (0, 0, 1), 1.0); k.paint("skull", (4.52, 2.2, -37.7), (1, 0, 0), 0.9)
    k.mark("bear", 12.5, -38.0, 90); k.marks("start", [(19.3, -40.1, 270), (19.3, -39.1, 270), (18.4, -40.2, 270), (18.4, -39.0, 270)]); k.marks("foe", [(9.4, -34.4, 120), (9.6, -42.0, 60), (14.4, -43.4, 0), (13.6, -32.6, 180), (6.6, -37.4, 90), (16.0, -36.0, 270)]); k.marks("item", [(17.6, -35.6, 270), (11.2, -33.0, 180), (6.6, -39.4, 90)]); k.marks("high", [(12.5, -34.2, 180), (15.6, -40.6, 300), (9.4, -40.6, 60)], y=3.6); k.mark("exit", 5.6, -35.5, 270)
    for i, (x, z, y) in enumerate(((17.6, -37.2, 1.9), (17.0, -40.4, 2.1), (12.6, -43.2, 1.7), (8.2, -41.8, 2.0), (7.4, -35.6, 1.8), (13.4, -33.8, 2.1))):
        k.mark("lamp%d" % (i + 1), x, z, 0, y=y)                             # popstars hang here


def r10(k):
    k.into("10"); r = k.cur; lintel(k, 4.0, -35.5, 270, 2.2, 2.3, lamp=False); lintel(k, -22.0, -35.5, 90, 2.2, 2.3, lamp=False)
    hexa = [(-1.9, 0.44), (-1.9, 1.84), (-1.2, 2.53), (1.2, 2.53), (1.9, 1.84), (1.9, 0.44)]
    for i, x in enumerate((1.6, -2.4, -6.4, -10.4, -14.4, -18.4)):
        [k.T("steel" if i % 2 else "mustard", mf.beam((x, a[1], -35.5 + a[0]), (x, b[1], -35.5 + b[0]), 0.24, 0.14)) for a, b in zip(hexa[:-1], hexa[1:])]
        if i % 2 == 0:
            k.tube_lamp((x - 1.4, 2.5, -35.5), (x - 2.6, 2.5, -35.5), "#9fd0ff", 4.4, 6.0)
        else:
            k.cage_lamp((x - 1.9, 1.5, -33.52), (0, 0, -1), "#ffd24a", 2.4, 5.0, 0.8)
    for s, ys, cs in ((-1, (0.75, 0.95, 1.15, 1.6), ("#ff3d94", "#2b2734", "#ffd24a", "#2b2734")), (1, (0.7, 1.35, 1.55, 1.75), ("#2b2734", "#3fd0c0", "#2b2734", "#d8402e"))):
        for y, c in zip(ys, cs):
            for x0 in np.arange(4.0, -22.0, -4.0):
                k.cable((x0, y, -35.5 + s * 1.92), (max(x0 - 4.0, -22.0), y, -35.5 + s * 1.92), 0.10, 0.034, c, 4)
    k.pipe([(4.0, 2.3, -34.2), (-22.0, 2.3, -34.2)], 0.09, "#c9702e", 4.0); k.pipe([(4.0, 2.28, -36.9), (-22.0, 2.28, -36.9)], 0.12, "#4f62a8", 4.0)
    for x, s in ((-4.4, -1), (-12.4, 1), (-20.2, -1), (0.0, 1)):
        k.vent((x, 1.15, -35.5 + s * 1.985), (0, 0, -s), 0.95, 0.95)
    for x, c, h in ((2.4, "c_puddle", 1.5), (-7.4, "c_puddle", 1.8), (-15.6, "c_puddle", 1.6), (-11.0, "c_oil", 1.2)):
        k.paint(c, (x, 0, -35.4), (0, 1, 0), h, x * 40, up=(0, 0, 1), off=0.015)
    k.paint("g_bolt", (-8.4, 1.15, -37.48), (0, 0, 1), 1.2, 60); k.paint("g_arrow", (-1.0, 1.2, -37.48), (0, 0, 1), 0.7, 180)
    k.marks("start", [(3.0, -36.0, 270), (3.0, -35.0, 270), (2.0, -36.0, 270), (2.0, -35.0, 270)]); k.marks("rat", [(-20.4, -36.4, 90), (-20.4, -34.6, 90), (1.2, -36.4, 270), (1.2, -34.6, 270)]); k.marks("foe", [(-13.0, -36.2, 90), (-13.0, -34.8, 90), (-17.0, -36.2, 90), (-17.0, -34.8, 90)]); k.marks("item", [(-6.0, -34.7, 270), (-10.4, -36.3, 270), (-18.6, -35.5, 270)]); k.mark("exit", -21.0, -35.5, 270)


def loop11(n=30, ax=9.2, az=6.8, e=2.6):
    t = np.arange(720) / 720 * 2 * math.pi; p = np.stack([-36.5 + ax * np.sign(np.cos(t)) * np.abs(np.cos(t)) ** (2 / e), -35.5 + az * np.sign(np.sin(t)) * np.abs(np.sin(t)) ** (2 / e)], 1); q = np.concatenate([p, p[:1]]); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; n = int(round(s[-1] / 2.0)) if n is None else n; u = np.arange(n) / n * s[-1]; return np.stack([np.interp(u, s, q[:, 0]), np.interp(u, s, q[:, 1])], 1)


def r11(k):
    k.into("11"); r = k.cur; lintel(k, -22.5, -35.5, 270, 2.2, 2.3, lamp=False); lintel(k, -36.5, -24.5, 180, 2.6, 2.8, color=PINK, power=3.0)
    k.carousel(loop11(48)); rail = loop11(None)
    for i, p in enumerate(rail):
        q = rail[(i + 1) % len(rail)] - p; k.mark("rail%d" % i, p[0], p[1], math.degrees(math.atan2(q[0], q[1])), y=0.42, loose=True)
    with k.here(-36.5, -35.5, 0):                                            # the island: a mountain of cases round a pillar
        k.pillar(0, 0, 7.0 - 0.1, 0.55, ("tin", "#e8703a"), sides=8, cap="mustard", base=0.75); k.mass(-3.6, 0, -1.6, 3.6, 0.35, 1.6, ("tin", "#c9a23a"), ("checker", "#d8d0a0"), name="stone island")
    for x, z, yaw, w, h, d, s in ((-38.6, -35.5, 90, 2.4, 2.0, 1.3, 51), (-34.4, -35.4, 90, 2.4, 2.4, 1.3, 52), (-36.5, -34.6, 0, 1.6, 1.1, 0.8, 53), (-36.5, -36.5, 0, 1.8, 1.5, 0.8, 54)):
        with k.here(x, z, yaw, 0.35):
            k.cartons(w, h, d, s, True, "suitcase")
    g = np.random.default_rng(11)
    for i in (2, 7, 11, 16, 21, 26):
        p = loop11(30)[i]; q = loop11(30)[(i + 1) % 30] - p; k.suitcase(0.8, 0.5, 0.28, i, p[0], 0.43, p[1], math.degrees(math.atan2(q[0], q[1])) + 90 + float(g.uniform(-20, 20))) if i in (2, 16) else None
    for i, (x, z, yaw) in enumerate(((-30.0, -46.5, 0), (-43.0, -46.5, 0), (-43.0, -24.5, 180), (-29.0, -24.5, 180))):
        f = math.cos(math.radians(yaw)); k.mark("hatch%d" % (i + 1), x, z - f * 0.5, yaw, y=0.45, loose=True)
        with k.here(x, z, yaw):
            k.bx("mustard", 0.18, 1.95, 0.14, -1.2, 0.35, 0.04); k.bx("mustard", 0.18, 1.95, 0.14, 1.2, 0.35, 0.04); k.bx("mustard", 2.58, 0.22, 0.18, 0, 2.18, 0.05); [k.bx("rubber", 0.30, 1.30, 0.02, -0.92 + 0.37 * j, 0.85, -0.10 - 0.03 * (j % 2), rx=(-4, 5, -7, 3, 6, -3)[j]) for j in range(6)]; k.slope((0, 0, 1.3), (0, 0.45, 0.0), 2.2, ("checker", "#c8c8a0"), ("tin", "#8a8a70"), 0.10); k.cage_lamp((0, 2.62, 0.02), (0, 0, 1), "#ff8a3a", 2.4, 5.5)
    for x, z in ((-44.0, -35.5), (-36.5, -29.6), (-36.5, -41.4), (-29.0, -35.5)):
        k.tube_lamp((x - 1.6, 5.6 if abs(z + 35.5) > 1 else 6.4, z), (x + 1.6, 5.6 if abs(z + 35.5) > 1 else 6.4, z), "#e8ffc0", 15.0, 12.0, lamps=2); [k.T("black", rod((x + s * 1.3, 5.6 if abs(z + 35.5) > 1 else 6.4, z), (x + s * 1.3, 6.95, z), 0.015)) for s in (-1, 1)]
    k.flood((-46.6, 6.0, -33.4), (-50.9, 1.2, -35.5), "#ffb0d8", 34.0, 12.0, 17, 0.95, 0.24, 0.24); k.flood((-46.6, 6.0, -37.6), (-50.9, 1.2, -35.5), "#ffe0a0", 30.0, 12.0, 17, 0.95, 0.24, 0.20)
    with k.here(-36.5, -46.45, 0, 3.55):                                     # the board of departures: colors only, everything late
        k.bx("black", 6.6, 1.7, 0.18, 0, 0, 0.09)
        for i in range(12):
            for j in range(4):
                k.quad("glow", (-2.95 + 0.535 * i, 0.27 + 0.39 * j, 0.19), (0, 0, 1), 0.48, 0.33, tint=rgb(("#ffd24a", "#ff5fa8", "#3a3048", "#3fd0c0", "#ff8a3a", "#3a3048")[(i * 5 + j * 7 + i * j) % 6]) * 0.95)
        k.lamp((0, 0.8, 1.6), "#ffc878", 5.0, 7.0)
    k.paint("g_eyes", (-50.49, 4.9, -35.5), (1, 0, 0), 1.3); k.paint("g_mouth", (-30.4, 2.6, -24.51), (0, 0, -1), 0.01) if False else None; k.paint("g_arrow", (-33.4, 2.0, -24.51), (0, 0, -1), 0.9, 0); k.poster("tourcase:0", (-22.51, 2.2, -40.8), (-1, 0, 0), 2.6, 1.3); k.poster("bill:1", (-22.51, 2.1, -31.0), (-1, 0, 0), 1.2, 1.2, 5); k.poster("fan", (-22.52, 4.9, -35.5), (-1, 0, 0), 1.7, 1.7)
    for x, z, yaw, s in ((-24.3, -44.6, -45, 55), (-24.2, -26.6, 225, 56)):
        with k.here(x, z, yaw):
            k.cartons(1.9, 2.0, 0.8, s, True, "suitcase")
    k.marks("start", [(-23.7, -36.0, 270), (-23.7, -35.0, 270), (-24.6, -36.1, 270), (-24.6, -34.9, 270)]); k.marks("foe", [(-30.0, -44.2, 0), (-43.0, -44.2, 0), (-43.0, -26.8, 180), (-29.0, -26.8, 180), (-48.4, -31.0, 90), (-48.4, -40.2, 90), (-32.2, -32.0, 270), (-40.8, -39.0, 90)]); k.marks("item", [(-26.6, -42.6, 0), (-36.5, -44.4, 0), (-47.6, -28.4, 120)]); k.marks("high", [(-36.5, -33.9, 0), (-38.6, -35.5, 270)], y=2.6); k.marks("cover", [(-40.2, -35.5, 270), (-32.9, -35.5, 90)]); k.mark("exit", -36.5, -25.6, 0)


def r12(k):
    k.into("12"); lintel(k, -36.5, -24.0, 0, 2.6, 2.8, lamp=False); lintel(k, -36.5, 10.0, 180, 2.6, 2.8, color=DUST, power=2.4)
    for s, x in ((1, -38.86), (-1, -34.14)):                                 # black cloth, gaps where things look out
        for z0, z1 in ((-23.4, -17.6), (-15.6, -9.4), (-5.0, 1.0), (3.2, 9.0)):
            a, b = ((x, 0, z0), (x, 0, z1)) if s < 0 else ((x, 0, z1), (x, 0, z0)); k.curtain(a, b, 3.35, "#a45ad8" if s > 0 else "#ee4488", 1.3, 0.09)
    for s, x in ((90, -38.62), (270, -34.38)):
        for i, z in enumerate((-16.6, -7.2, 2.1)):
            with k.here(x, z, s):
                k.boxed(1.25, 1.25, 0.5, "amp4", 0, 0, 0); k.boxed(1.25, 1.25, 0.5, "amp4", 0, 1.25, 0, tint=(0.9, 0.75, 1.0)) if i != 1 else k.boxed(1.25, 0.6, 0.5, "amphead", 0, 1.25, 0); k.block((0, 1.2, 0), (1.25, 2.4, 0.5), "wood amp"); k.lamp((0, 0.9, 0.8), "#ff5fd0", 1.2, 3.5)
    for z in (-20.5, -12.0, -2.0, 6.2):
        k.truss((-38.9, 3.05, z), (-34.1, 3.05, z), 0.30, "steel")
    F = ((-37.6, -20.5, -35.4, -16.0, "#ff4fb0"), (-35.4, -20.5, -37.6, -16.4, "#7a6aff"), (-37.6, -12.0, -35.6, -7.6, "#3fd0ff"), (-35.4, -12.0, -37.2, -8.0, "#ff4fb0"), (-37.6, -2.0, -35.6, -6.2, "#ffd24a"), (-35.4, -2.0, -37.4, -6.0, "#ff4fb0"), (-37.6, 6.2, -35.6, 1.6, "#7a6aff"), (-35.4, 6.2, -37.4, 2.0, "#ff4fb0"))
    for x, z, ax, az, c in F:
        k.flood((x, 2.72, z), (ax, 0, az), c, 15.0, 9.0, 30, 0.95, 0.17, 0.20)
    for x in (-38.3, -34.7):
        for z0 in (-23.0, -14.9, -5.4, 3.6):                                 # a line of light along the floor
            k.glow(mf.box(0.05, 0.03, 5.6 if z0 != -14.9 else 5.4).move(x, 0.005, z0 + 2.75), "#ff5fc0", 1.0)
    [k.lamp((-36.5 + s * 1.75, 0.35, z), "#ff4fa0" if s < 0 else "#8a5aff", 4.6, 4.5, (-36.5 + s * 2.6, 3.2, z), 75) for s in (-1, 1) for z in (-21.4, -16.2, -11.4, -6.4, -1.6, 2.8, 7.4)]; k.lamp((-36.5, 2.6, -7.0), "#ffd0f0", 6.0, 8.0, (-36.5, 0, -7.0), 50); k.paint("g_note", (-36.5, 0, -7.0), (0, 1, 0), 2.6, 0, up=(0, 0, 1), off=0.016); k.paint("g_crown", (-36.5, 0, -15.5), (0, 1, 0), 2.2, 0, up=(0, 0, 1), off=0.016); k.paint("splat:0", (-36.0, 0, 3.4), (0, 1, 0), 1.5, 30, up=(0, 0, 1), off=0.016); k.paint("g_hand", (-37.4, 0, -20.0), (0, 1, 0), 1.0, 20, up=(0, 0, 1), off=0.016)
    for z, c in ((-10.8, "#2b2734"), (0.4, "#ff3d94"), (7.6, "#2b2734")):
        k.cable((-38.8, 0.03, z), (-34.2, 0.03, z + 1.4), 0.0, 0.025, c, 1)
    k.bulbs((-38.8, 3.25, 9.8), (-38.8, 3.25, -23.8), 24, sag=0.12, hues=("#ff5fa8", "#ffd24a", "#3ff0e0"), every=8); k.pick(-38.55, 0.5, 3.0, 90)
    k.marks("start", [(-37.0, -22.8, 0), (-36.0, -22.8, 0), (-37.0, -21.8, 0), (-36.0, -21.8, 0)]); k.marks("crowd", [(x, z, y) for z in (-18.6, -13.6, -9.8, -3.6, 0.0, 5.0) for x, y in ((-37.95, 90), (-35.05, 270))]); k.marks("foe", [(-36.5, -7.0, 180), (-37.2, -11.0, 180), (-35.8, -3.0, 180), (-36.5, 4.0, 180), (-36.5, 7.6, 180)]); k.mark("bside", -36.5, -7.0, 180); k.marks("item", [(-36.5, -13.0, 0), (-37.4, -0.6, 0), (-35.6, 6.2, 0)]); k.mark("exit", -36.5, 8.9, 0)


def r13(k):
    k.into("13"); lintel(k, -36.5, 10.5, 0, 2.6, 2.8, lamp=False); lintel(k, -30.5, 28.5, 180, 3.0, 3.0, color=SODIUM, power=3.0)
    for x, z, rx, rz, h, s, yaw, st in ((-29.4, 16.6, 1.5, 2.6, 1.6, 61, 0, 6), (-40.2, 17.2, 1.2, 2.2, 1.1, 62, 0, 4), (-34.3, 27.2, 1.6, 1.0, 0.9, 63, 0, 3)):
        with k.here(x, z, yaw):
            k.heap(0, 0, rx, rz, h, s, ("#8fc8b8", "#d88a9a", "#e8c070")[s % 3], stuff=st)
    k.pipe([(-41.2, 0.7, 13.9), (-41.2, 3.0, 13.9)], 0.42, "#b8492a", 0.55, True, 10); q = [(-41.0, 3.1, 14.0), (-39.6, 3.9, 14.9), (-37.2, 4.3, 16.4), (-34.4, 4.5, 18.6), (-31.6, 4.2, 20.6), (-29.6, 3.4, 21.6), (-27.8, 2.4, 22.0)]                    # the hose over your head
    k.pipe(q, 0.42, "#b8492a", 0.55, False, 10); [k.T("black", rod((p[0], p[1] + 0.4, p[2]), (p[0], 5.6, p[2]), 0.02)) for p in q[1:5]]
    with k.here(-27.5, 24.4, 270):                                           # the fan that never cleaned anything
        k.round_card("fan", (0, 2.5, 0.10), (0, 0, 1), 1.55, 20); k.T("steel", mf.torus(1.55, 0.13, 20, 5).rotate(x=90).move(0, 2.5, 0.10)); k.lamp((0, 2.5, 1.2), "#ffe0b0", 6.0, 8.0)
    for x, z, ax, az in ((-31.9, 13.4, -33.4, 15.6), (-37.4, 20.6, -38.2, 22.0), (-31.6, 24.0, -32.6, 22.0)):
        k.flood((x, 5.0, z), (ax, 0, az), "#ffd8a0", 34.0, 11.0, 26, 0.96, 0.24, 0.22); k.T("black", rod((x, 5.0, z), (x, 6.0, z), 0.02))
    k.lamp((-34.5, 4.8, 19.5), "#ffcf98", 13.0, 12.0); k.lamp((-37.6, 3.6, 12.6), "#ff8ab0", 7.0, 7.0); k.lamp((-29.4, 3.4, 20.0), "#5fc8e8", 7.0, 7.0); k.lamp((-40.2, 3.2, 17.0), "#ffb060", 6.0, 6.0)
    for x, z, yaw, w, h, s in ((-36.2, 16.0, 0, 1.7, 1.1, 71), (-31.4, 19.2, 90, 1.7, 2.0, 72), (-37.6, 21.4, 70, 1.6, 1.1, 73)):
        with k.here(x, z, yaw):
            k.cartons(w, h, 0.9, s)
    for x, z, c in ((-40.9, 20.3, 0), (-28.2, 13.4, 2)):
        k.tourcase(1.4, 0.8, 0.8, c, x, 0, z, 90)
    k.paint("g_mouth", (-32.6, 2.2, 10.51), (0, 0, 1), 1.9); k.paint("splat:3", (-34.4, 0, 21.8), (0, 1, 0), 1.6, 20, up=(0, 0, 1), off=0.016); k.paint("g_eyes", (-41.49, 3.6, 20.4), (1, 0, 0), 1.1); k.paint("c_cobweb", (-41.48, 3.0, 27.9), (1, 0, 0), 1.0); k.line((-41.4, 3.6, 12.9), (-34.8, 4.2, 10.6), ["c_glove:0", "c_sock:3", "c_glove:2", "c_sock:1", "c_glove:3", "c_sock:0"], 0.4, 0.55, 8)
    k.mark("sucker", -34.5, 22.6, 180); k.marks("start", [(-37.0, 11.7, 0), (-36.0, 11.7, 0), (-37.0, 12.7, 0), (-36.0, 12.7, 0)]); k.marks("foe", [(-33.0, 20.8, 180), (-39.6, 14.6, 60), (-30.2, 21.6, 230), (-38.8, 26.4, 150), (-33.0, 25.2, 180), (-31.0, 13.6, 330)]); k.marks("item", [(-39.6, 21.9, 90), (-33.2, 14.2, 0), (-28.6, 26.6, 230)]); k.marks("high", [(-37.2, 16.4, 180), (-31.6, 20.6, 200)], y=3.7); k.marks("cover", [(-36.2, 17.1, 0), (-32.5, 19.2, 270)]); k.mark("exit", -30.5, 27.4, 0)
    for i, (x, z, yaw) in enumerate(((-41.5, 18.8, 90), (-27.5, 14.7, 270))):  # popstars drift in here
        a = math.radians(yaw); n = (math.sin(a), 0, math.cos(a)); k.vent((x, 2.75, z), n, 1.0, 0.9); k.mark("vent%d" % (i + 1), x + 0.5 * n[0], z, yaw, y=2.75)


def r14(k):
    k.into("14"); C = np.array([-30.5, 45.0]); at = lambda a, q: (C[0] + q * math.sin(math.radians(a)), C[1] + q * math.cos(math.radians(a)))                                                              # noqa: E731
    lintel(k, -30.5, 29.0, 0, 3.0, 3.0, 2.0, lamp=False)
    k.mass(-35.0, 0, 29.0, -26.0, 2.0, 33.0, ("tin", "#c9702e"), ("checker", "#c8a080"), step=1.6, name="metal landing"); k.steps((-39.2, 0, 31.4), (-35.0, 2.0, 31.4), 2.4, ("checker", "#c8a080"), "rust", rails=1); k.steps((-21.8, 0, 31.4), (-26.0, 2.0, 31.4), 2.4, ("checker", "#c8a080"), "rust", rails=-1); k.rail((-35.0, 2.0, 32.95), (-26.0, 2.0, 32.95), style="rust")
    HEAPS = ((60, 12.6, 3.4, 2.2, 3.2, 81), (100, 13.4, 3.0, 2.0, 2.6, 82), (128, 12.4, 3.2, 1.9, 2.8, 83), (232, 12.4, 3.2, 1.9, 2.9, 84), (262, 13.4, 3.2, 2.0, 2.7, 85), (300, 12.6, 3.4, 2.2, 3.4, 86), (27, 14.0, 2.6, 1.7, 2.2, 87), (333, 14.0, 2.6, 1.7, 2.3, 88))
    for a, q, rx, rz, h, s in HEAPS:
        x, z = at(a, q)
        with k.here(x, z, a + 180):
            k.heap(0, 0, rx, rz, h, s, ("#d8a05a", "#6fa8a8", "#c8708a")[s % 3], stuff=13)
    for i, a in enumerate((45, 135, 225, 315)):                              # four towers of dead amplifiers carry the roof
        x, z = at(a, 10.2)
        with k.here(x, z, a + 180):
            y = 0.0
            for j in range(7):
                w = (1.9, 1.7, 1.8, 1.6, 1.7, 1.5, 1.6)[j]; k.boxed(w, 1.35, 1.5, "amp4", 0, y, 0, tint=((1, 1, 1), (1.0, 0.8, 0.7), (0.8, 0.8, 1.0))[(i + j) % 3], ry=(3, -6, 8, -4, 6, -9, 4)[j]); y += 1.35
            k.block((0, y / 2, 0), (1.8, y, 1.5), "wood tower"); k.bx("rust", 0.5, 2.6, 0.5, 0, y, 0); k.cage_lamp((0, 2.9, 0.86), (0, 0, 1), "#ff8a3a", 4.0, 7.0, 1.2)
    for i, (a, q, w, h) in enumerate(((20, 7.4, 2.2, 2.0), (75, 7.9, 2.2, 1.1), (112, 7.4, 2.0, 2.0), (160, 7.9, 2.2, 1.1), (200, 7.9, 2.2, 1.1), (248, 7.4, 2.0, 2.0), (285, 7.9, 2.2, 1.1), (340, 7.4, 2.2, 2.0))):      # cover all round; the safe side is away from the middle
        x, z = at(a, q)
        with k.here(x, z, a):
            if i % 2:
                k.tourcase(w, h - 0.08, 1.0, i, 0, 0, 0)
            else:
                k.tourcase(w, h / 2 - 0.08, 1.0, i, 0, 0, 0, 0, False); k.tourcase(w * 0.92, h / 2 - 0.08, 0.95, i + 1, 0, h / 2, 0, 4, False); k.block((0, h / 2, 0), (w, h, 1.0), "wood cases")
        x, z = at(a, q + 1.15); k.mark("junk%d" % (i + 1), x, z, a + 180)
    x, z = at(0, 11.6); k.inked(mf.cylinder(2.7, 0.30, 24).move(x, 0, z), rgb("#6b3f86")); k.inked(mf.cylinder(2.5, 0.34, 24).move(x, 0, z), rgb("#ffb23a")); k.block((x, 0.17, z), (3.7, 0.34, 3.7), "wood stage"); k.block((x, 0.17, z), (5.0, 0.34, 1.9), "wood stage"); k.block((x, 0.17, z), (1.9, 0.34, 5.0), "wood stage"); k.mark("kit", x, z, 180, up=2.0)
    k.glow(mf.torus(2.72, 0.05, 24, 4).move(x, 0.24, z), "#ff5fa8", 1.1); [k.flood(at_(at(a, 9.0), 9.0), (x, 0.3, z), c, 34.0, 16.0, 17, 0.97, 0.30, 0.14) for a, c in ((-28, "#ff5fa8"), (28, "#6fb4ff"))]
    with k.here(-30.5, 61.0, 180):                                           # the mouth of the lift
        k.bx("mustard", 0.36, 4.1, 0.30, -2.2, 0, 0.08); k.bx("mustard", 0.36, 4.1, 0.30, 2.2, 0, 0.08); k.bx("mustard", 4.76, 0.5, 0.36, 0, 3.9, 0.10); [k.glow(octa((u, 4.15, 0.32), 0.09), c, 1.3) for u, c in ((-1.4, "#ff5a3a"), (-0.7, "#ffd24a"), (0, "#ffd24a"), (0.7, "#ffd24a"), (1.4, "#ff5a3a"))]; k.lamp((0, 3.3, -1.2), "#ffd890", 7.0, 7.0); k.lamp((0, 3.6, 1.0), "#ffc060", 3.0, 6.0); k.paint("c_stripes", (0, 0, 0.6), (0, 1, 0), 0.8, 0, up=(0, 0, 1), aspect=5.0, off=0.016)
    k.mark("lift", -30.5, 62.3, 180, loose=True)
    a = np.arange(16) * 2 * math.pi / 16; ring = [np.array([C[0] + 5.2 * math.cos(t), 8.6, C[1] + 5.2 * math.sin(t)]) for t in a]              # a crown of lamps and lost umbrellas
    [k.T("steel", mf.beam(tuple(p), tuple(q), 0.16, 0.16)) for p, q in zip(ring, ring[1:] + ring[:1])]
    for i, p in enumerate(ring):
        if i % 4 == 0:
            k.T("black", rod(p, (C[0], 12.8, C[1]), 0.03))
        if i % 2 == 0:
            k.glow(octa(p - [0, 0.28, 0], 0.13, 0.17), "#ffd890", 1.3); k.halo(p - [0, 0.28, 0], 0.9, "#ffc060", 0.30)
        else:
            k.open_umbrella(p - [0, 0.95, 0], (0.1, 1, 0.1), 0.85, i // 2, 0.6)
    for i in range(4):
        t = i * math.pi / 2 + 0.4; k.lamp((C[0] + 5.2 * math.cos(t), 8.0, C[1] + 5.2 * math.sin(t)), "#ffcf88", 19.0, 17.0)
    k.lamp((C[0], 12.0, C[1]), "#ffc880", 230.0, 17.0, (C[0], 0, C[1]), 34.0); k.light_beam((C[0], 12.4, C[1]), (C[0], 0.3, C[1]), 1.2, 5.6, "#ffcf90", 0.12)
    for a, c in ((90, "#ff4fb0"), (270, "#5a9aff"), (180, "#ffb060")):
        x, z = at(a, 14.6); k.lamp((x, 6.6, z), c, 16.0, 12.0)
    for a in (90, 270):
        x, z = at(a, 15.9); f = -np.sign(math.sin(math.radians(a))); k.quad("props", (x - f * 0.0, 5.9, z), (f, 0, 0), 4.4, 4.4, uv=k.cells_["mama"], off=0.12) if a == 90 else k.paint("g_crown", (x, 5.7, z), (f, 0, 0), 4.6, off=0.12)
    for a in (45, 135, 225, 315):
        x, z = at(a, 16.9); f = -np.array([math.sin(math.radians(a)), 0, math.cos(math.radians(a))]); k.paint(("g_mouth", "g_eyes", "g_mouth", "g_bolt")[a // 90], (x, 6.0, z), f, 2.8 if a != 135 else 1.8, off=0.45)
    k.marks("start", [(-31.0, 30.2, 0), (-30.0, 30.2, 0), (-32.0, 31.2, 0), (-29.0, 31.2, 0)], up=4.0); k.mark("boss", *C, 180); k.marks("foe", [(*at(a, q), a + 180) for a, q in ((40, 5.0), (140, 4.6), (220, 4.6), (320, 5.0), (90, 5.4), (270, 5.4), (0, 6.0), (90, 9.9), (270, 9.9))]); k.marks("item", [(*at(a, 10.6), a + 180) for a in (78, 180, 282)]); k.marks("high", [(*at(a, 10.2), a + 180) for a in (45, 135, 225, 315)], y=9.5); k.mark("exit", -30.5, 59.6, 0)


def at_(p, y):
    return (p[0], y, p[1])


ROOMS = [r01, r02, r03, r04, r05, r06, r07, r08, r09, r10, r11, r12, r13, r14]


def assemble(k):
    for f in ROOMS:
        f(k)


def views(k):
    V = """01-a 0.2 3.1 -0.9 -0.4 1.6 3.9 95|01-b -2.6 1.7 2.9 0.6 2.6 -2.5 95|01-c 0 1.8 3.6 0 5.0 -2 100|02-a 0 1.65 5.2 0 1.45 14 90|02-b 0.4 1.65 17.5 -0.4 1.4 26.5 90|02-c 0.9 1.65 11 -1.5 1.1 9.4 90
    03-a 2.6 1.65 25.2 16 1.5 24.9 90|03-b 19.6 2.25 25.2 6 1 25 90|03-c 9.2 1.65 24.4 6.2 1.3 26.7 90|04-a 23.2 1.65 25.2 32 2.6 25 95|04-b 33.8 1.65 21.5 26 2.8 29 95|04-c 27 4.4 30.3 30 1.0 20 95
    05-a 29 1.65 17.2 28.6 1.3 6 90|05-b 29.6 1.65 5.0 40 1.4 4.4 90|05-c 38.6 1.65 4.0 40.2 1.2 6.2 90|06-a 44.4 1.65 3.9 54 1.9 6.4 95|06-b 56.2 1.65 -0.6 48 1.8 8.5 95|06-c 50.2 1.65 9.6 50.5 1.5 0 95
    07-a 50.5 1.65 -3.9 50.3 0.4 -20 90|07-b 51.8 0.2 -43.6 49.6 1.4 -30 90|07-c 51.2 0.9 -26.2 46.6 0.6 -20 90|08-a 46 1.7 -41.6 30 2.6 -42 100|08-b 23.4 4.9 -34.2 38 1.2 -47 100|08-c 31.5 1.7 -52.4 41 2.6 -36 100
    09-a 19.8 1.65 -38.3 10 1.0 -38 95|09-b 8.0 1.65 -44.0 15 1.4 -33 95|10-a 3.2 1.6 -35.3 -10 1.1 -35.6 90|10-b -19.8 1.6 -35.9 -8 1.1 -35.3 90|11-a -23.4 1.65 -35.3 -40 1.7 -35.6 100|11-b -47.8 1.65 -27.2 -33 1.6 -40 100|11-c -45.0 1.65 -34.6 -50.5 1.6 -35.6 90
    12-a -36.5 1.65 -23.2 -36.4 1.5 -8 95|12-b -36.0 1.65 7.9 -36.7 1.4 -8 95|13-a -36.6 1.65 11.4 -33.6 1.9 23 100|13-b -29.0 1.65 26.4 -39 1.8 17 100|13-c -36.8 1.65 25.6 -36.4 1.8 30 90
    14-a -30.6 3.65 30.0 -30.5 3.0 50 100|14-b -41.6 1.65 41.0 -26 3.2 50 100|14-c -26.0 1.65 57.0 -33 4.4 38 100"""
    for q in V.replace("\n", "|").split("|"):
        n, *v = q.split(); v = list(map(float, v)); k.view(n, n[:2], v[:3], v[3:6], v[6])


if __name__ == "__main__":
    paint.materials(K); pk.run(K, plan, assemble, views)

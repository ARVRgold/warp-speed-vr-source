#!/usr/bin/env python3
"""HOT WAX (forge:hot-wax) - Warp Speed 0.3.0 combat map: the bootleg record pressing plant that never stopped.

    flock <track.lock> systemd-run --user --scope -p MemoryMax=6G -p MemorySwapMax=0 python3 tools/speed-maps/build_hot_wax.py [flags]
Flags: see roomkit.run(). x = east, z = north. The middle is the press hall, two floors high, with a catwalk all round it. Round it on
the ground floor every room is one step of making a record, clockwise from the north-west: echo chamber, cutting, plating, chemicals,
boiler, wax, grinder, rejects, labels, ink, sleeves, loading. The records on the conveyor hang through all of them, in that order, and
come back to the hall. The records and the heads of the presses move: they are not in the bake, SpeedPlant.cs draws them from
gameplay.json `plantMotion` (see plant_motion). Walls, checks, light and pictures live in roomkit.py; this file holds the plan, the art and the markers.
"""
import math
import sys

import numpy as np

import roomkit as rk
from roomkit import mf, nz, tg, rgb, unit, smoothstep, colored, beam, rod, octa, frame, rot_x, rot_y, rot_z, translate, look_rotation  # noqa: F401

K = rk.Kit("hot-wax", "HOT WAX", __file__, grid=(-25.0, -25.0, 20, 20))
s = K.s
PIT, WORKS, DECK = 0, 1, 2
Y = (-5.0, 0.0, 5.0)

# the light of every room; nobody on the same floor shares one
LIGHT = dict(cutting="#ffe6b8", plating="#86ff38", chem="#a64dff", boiler="#ff6a14", wax="#27dcd0", grinder="#ff2222", reject="#8fa4ff", label="#ffd11f", ink="#ff3aa0", sleeve="#3f7dff", loading="#f2f6ff", echo="#8affd0",
             listening="#ff2a3a", archive="#7fe0ff", canteen="#e4ff6a", hopper="#a98bff", lockers="#4dffa6", inspection="#ffffff", loft="#ff7ad0", office="#ffb45e",
             pump="#38ff7a", ash="#ff5a10", crypt="#7a5cff", vault="#ffcf4a")
HOT, LAMP = "#ff5a24", "#ffe2bc"                      # platens; the big lamps of the hall


# =============================================================================================== the plan
def plan(k):
    k.floor_names = {0: "BASEMENT STRIP", 1: "THE WORKS", 2: "MEZZANINE"}
    fac, tile, brk = (lambda *t: ("factory", t or None)), (lambda *t: ("tilewall", t or None)), (lambda *t: ("brick", t or None))
    plate, con = (lambda *t: ("plate", t or None)), (lambda *t: ("concrete", t or None)); tread, roof = (lambda *t: ("tread", t or None)), (lambda *t: ("roof", t or None))

    def sp(key, title, **kw):
        kw.setdefault("light", LIGHT.get(key, "#ffffff")); k.space(key, title, **kw)
    # the anchor: the press hall with its catwalk and the control booth
    sp("hall", "PRESS HALL", kind="anchor", node="hall", light=HOT, hero="eight presses that never stopped", wall=fac(1.0, 0.94, 0.86), floor=con(0.78, 0.72, 0.68), ceil=roof(0.62, 0.58, 0.58))
    sp("ring1", "CATWALK", kind="anchor", node="hall", light=LAMP, wall=fac(1.0, 0.94, 0.86), floor=tread(0.86, 0.80, 0.76), ceil=roof(0.62, 0.58, 0.58))
    sp("booth", "CONTROL BOOTH", kind="anchor", node="hall", light="#ffd08a", wall=plate(0.80, 0.72, 0.60), floor=tread(0.9, 0.8, 0.7), ceil=roof(0.7, 0.62, 0.55))
    # the works
    sp("echo", "ECHO CHAMBER", hero="one microphone and a wall of horns", wall=tile(0.90, 1.0, 0.96), floor=("tiles", (0.80, 0.92, 0.88)), ceil=("plaster", (0.86, 0.98, 0.94)))
    sp("cutting", "CUTTING ROOM", hero="the lathe under one lamp", wall=("foam", (1.45, 1.20, 1.02)), floor=("boards", (0.94, 0.76, 0.60)), ceil=("foam", (1.05, 0.92, 0.86)))
    sp("plating", "PLATING ROOM", hero="bubbling baths lit from below", wall=tile(0.86, 0.90, 0.80), floor=("wet", (1.24, 1.35, 1.16)), ceil=con(0.70, 0.72, 0.64))
    sp("chem", "CHEMICAL STORE", hero="the carboy with a hand in it", wall=plate(0.92, 0.88, 1.0), floor=("tiles", (0.66, 0.60, 0.76)), ceil=con(0.62, 0.58, 0.70))
    sp("hoses", "HOSE CORRIDOR", kind="hall", light="#d8ff9a", wall=brk(0.92, 0.88, 0.78), floor=con(0.66, 0.66, 0.58), ceil=con(0.56, 0.55, 0.50))
    sp("boiler", "BOILER ROOM", hero="the furnace you can crawl through", wall=brk(0.96, 0.84, 0.78), floor=con(0.70, 0.62, 0.58), ceil=con(0.56, 0.48, 0.44))
    sp("steam", "STEAM ALLEY", kind="hall", light="#ffc89a", wall=fac(0.92, 0.80, 0.72), floor=con(0.72, 0.66, 0.62), ceil=roof(0.72, 0.62, 0.56))
    sp("wax", "WAX STORE", hero="dunes of black pellets", wall=plate(0.80, 0.98, 0.98), floor=con(0.52, 0.60, 0.62), ceil=roof(0.56, 0.70, 0.72))
    sp("grinder", "THE GRINDER", hero="the shredder with teeth", wall=plate(1.0, 0.78, 0.74), floor=tread(0.70, 0.56, 0.54), ceil=roof(0.62, 0.46, 0.46))
    sp("reject", "REJECT ROOM", hero="a hill of broken vinyl", wall=brk(0.72, 0.76, 0.98), floor=con(0.60, 0.62, 0.74), ceil=con(0.54, 0.56, 0.70))
    sp("label", "LABEL PRINT SHOP", hero="the roller press", wall=("plaster", (1.02, 0.96, 0.80)), floor=("boards", (0.98, 0.82, 0.58)), ceil=("plaster", (0.98, 0.92, 0.78)))
    sp("ink", "INK STORE", hero="the drum that burst", wall=("plaster", (1.0, 0.92, 0.98)), floor=("tiles", (0.84, 0.76, 0.84)), ceil=con(0.72, 0.60, 0.68))
    sp("dock", "DRYING CORRIDOR", kind="hall", light="#ffe9c0", wall=fac(1.02, 0.96, 0.84), floor=("boards", (0.80, 0.68, 0.54)), ceil=roof(0.86, 0.78, 0.66))
    sp("sleeve", "SLEEVE STORE", hero="canyons of paper under a skylight", wall=fac(0.82, 0.90, 1.08), floor=("boards", (0.86, 0.90, 1.04)), ceil=roof(0.56, 0.66, 0.90))
    sp("loading", "LOADING BAY", hero="the van with its lights on", wall=fac(0.92, 0.94, 0.98), floor=con(0.80, 0.80, 0.82), ceil=roof(0.70, 0.72, 0.78))
    sp("clock", "CLOCK CORRIDOR", kind="hall", light="#ffd9a0", wall=fac(1.0, 0.90, 0.76), floor=("lino", (0.92, 0.84, 0.74)), ceil=("plaster", (0.86, 0.80, 0.70)))
    sp("lift", "FREIGHT LIFT", kind="nook", light="#ffb03d", wall=brk(0.78, 0.66, 0.58), floor=tread(0.9, 0.76, 0.56), ceil=con(0.5, 0.46, 0.42))
    # the mezzanine
    sp("listening", "LISTENING ROOM", hero="one perfect armchair and a wall of speakers", wall=("paper", (1.0, 0.72, 0.70)), floor=("boards", (0.86, 0.46, 0.40)), ceil=("plaster", (0.70, 0.42, 0.40)))
    sp("archive", "STAMPER ARCHIVE", hero="racks of shining stampers", wall=plate(0.92, 1.02, 1.06), floor=tread(0.72, 0.82, 0.88), ceil=con(0.62, 0.70, 0.76))
    sp("canteen", "CANTEEN", hero="the cook who serves hot wax", wall=tile(1.0, 1.0, 0.82), floor=("lino", (0.94, 0.98, 0.76)), ceil=("plaster", (0.92, 0.94, 0.74)))
    sp("hopper", "HOPPER LOFT", hero="the hopper and its chute", wall=plate(0.92, 0.84, 1.04), floor=("boards", (0.72, 0.62, 0.74)), ceil=roof(0.72, 0.64, 0.86))
    sp("lockers", "LOCKER ROOM", hero="the night shift, still on the hooks", wall=tile(0.80, 1.0, 0.90), floor=("tiles", (0.70, 0.90, 0.80)), ceil=("plaster", (0.80, 0.96, 0.88)))
    sp("inspection", "INSPECTION", hero="light tables and forty turntables", wall=tile(1.05, 1.06, 1.12), floor=("lino", (0.86, 0.88, 0.94)), ceil=("plaster", (0.94, 0.95, 0.98)))
    sp("loft", "DRYING LOFT", hero="a forest of hanging posters", wall=("plaster", (1.02, 0.84, 0.94)), floor=("boards", (0.92, 0.70, 0.72)), ceil=roof(0.88, 0.66, 0.76))
    sp("office", "THE OFFICE", hero="the boss behind the big window", wall=("paper", (0.78, 0.92, 0.72)), floor=("boards", (0.80, 0.70, 0.50)), ceil=("plaster", (0.92, 0.86, 0.72)))
    sp("landing", "LIFT LANDING", kind="hall", light="#ffd9a0", wall=fac(1.0, 0.90, 0.76), floor=tread(0.86, 0.78, 0.66), ceil=("plaster", (0.80, 0.74, 0.66)))
    # the basement strip
    sp("pump", "PUMP ROOM", hero="the flooded pump", wall=brk(0.72, 0.94, 0.72), floor=("wet", (0.84, 1.24, 0.89)), ceil=con(0.52, 0.66, 0.52))
    sp("ash", "ASH PIT", hero="the furnace seen from below", wall=brk(0.92, 0.66, 0.56), floor=con(0.58, 0.46, 0.42), ceil=con(0.46, 0.36, 0.32))
    sp("crypt", "RECORD CRYPT", hero="the coffin full of hits", wall=brk(0.66, 0.62, 0.94), floor=con(0.78, 0.74, 1.02), ceil=con(0.46, 0.44, 0.64))
    sp("vault", "MASTER VAULT", hero="the safe with the golden tape", wall=plate(1.06, 0.94, 0.70), floor=("lino", (1.0, 0.86, 0.58)), ceil=con(0.72, 0.62, 0.46))
    sp("pipes", "PIPE GALLERY", kind="hall", light="#ff9c5a", wall=brk(0.80, 0.70, 0.64), floor=("wet", (1.11, 1.03, 0.97)), ceil=con(0.52, 0.46, 0.44))
    k.skin = dict(rim=("concrete", (0.72, 0.66, 0.62)), fascia=("trim", (0.95, 0.78, 0.40), "steel"), reveal=("plaster", (0.72, 0.68, 0.64)))

    k.level(-5.0, ["#" * 20, "####UUUUU###########", "####UUUUU####SSSS###", "####UUUUU####SSSS###", "####UUUUU####SSSS###", "###ggggggggggggg####", "###ggggggggggggg####", "##VVVVVCCCCCCggg####", "##VVVVVCCCCCCggg####", "FFVVVVVCCCCCCggg####", "FFVVVVVCCCCCCggg####"] + ["#" * 20] * 9,
            dict(U="pump", S="ash", g="pipes", V="vault", C="crypt", F="lift"))
    k.level(0.0, ["CCCCPPPPPHHHHH######", "CCCCPPPPPHHHHHBBBBBB", "CCCCPPPPPHHHHHBBBBBB", "CCCCPPPPPhhhhhBBBBBB", "CCCCPPPPPhhhhhBBBBBB", "#EEEEEAAAAAAAAeeWWWW", "EEEEEEAAAAAAAAeeWWWW", "EEEEEEAAAAAAAAeeWWWW", "#EEEEEAAAAAAAAeeWWWW", "FFttttAAAAAAAAeeWWWW", "FFttttAAAAAAAAeeGGGG", "DDDDDDAAAAAAAAeeGGGG", "DDDDDDAAAAAAAAeeGGGG", "DDDDDDAAAAAAAAeeGGGG", "DDDDDDAAAAAAAAeeGGGG", "VVVVVssssssssssRRRRR", "VVVVVssssssssssRRRRR", "VVVVVIIIILLLLLLRRRRR", "VVVVVIIIILLLLLLRRRRR", "VVVVVIIIILLLLLLRRRRR"],
            dict(C="cutting", P="plating", H="chem", h="hoses", B="boiler", E="echo", A="hall", e="steam", W="wax", G="grinder", F="lift", t="clock", D="loading", V="sleeve", s="dock", I="ink", L="label", R="reject"))
    k.level(5.0, ["########NNNN########"] + ["###MMMMMNNNNTTTTT###"] * 4 + ["######ccccccccKKKKK#", "######cAAbbAAcKKKKK#", "######cAAbbAAcKKKKK#", "######cAAAAAAcKKKKK#", "FFttttcAAAAAAcKKKKK#", "FFttttcAAAAAAcQQQQ##", "##OOOOcAAAAAAcQQQQ##", "##OOOOcAAAAAAcQQQQ##", "##OOOOcAAAAAAcQQQQ##", "##OOOOccccccccQQQQ##"] + ["########JJJJJJXXXXX#"] * 4 + ["##############XXXXX#"],
            dict(N="listening", M="archive", T="canteen", c="ring1", A="hall", b="booth", K="hopper", Q="lockers", O="office", J="loft", X="inspection", F="lift", t="landing"))
    k.void(DECK, "hall", "lift"); k.void(WORKS, "lift")
    k.join(DECK, "ring1", "hall"); k.join(DECK, "ring1", "booth"); k.join(DECK, "booth", "hall")
    k.heavy_lines = {("x", v) for v in (-10.0, 10.0)} | {("z", v) for v in (-12.5, 12.5)}

    o = k.open
    # ---- the works: hall first
    o(WORKS, 0.0, -12.5, "arch", 4.6, 3.6, rise=1.2, name="main gate"); o(WORKS, -6.25, -12.5, "door", 2.2); o(WORKS, 8.75, -12.5, "door", 2.2)
    o(WORKS, -10.0, 3.75, "door", 2.2); o(WORKS, -10.0, 0.0, "door", 4.0, 2.8); o(WORKS, -10.0, -7.5, "arch", 4.4, 3.4, rise=0.9)
    o(WORKS, 10.0, -8.75, "door", 2.2); o(WORKS, 10.0, 0.0, "door", 4.0, 2.8); o(WORKS, 10.0, 8.75, "breach", 2.6, 3.0)
    o(WORKS, -7.5, 12.5, "arch", 4.4, 3.4, rise=0.9); o(WORKS, 3.75, 12.5, "door", 2.2); o(WORKS, 8.75, 12.5, "breach", 2.2, 2.9)
    # the ring, clockwise from the north-west
    o(WORKS, -18.75, 12.5, "door", 2.2); o(WORKS, -15.0, 16.25, "door", 2.2); o(WORKS, -2.5, 23.75, "door", 2.0); o(WORKS, -2.5, 16.25, "door", 2.2)
    o(WORKS, 1.25, 17.5, "door", 2.2); o(WORKS, 6.25, 17.5, "grille", 3.4, 1.5, 1.1); o(WORKS, 10.0, 21.25, "door", 2.0); o(WORKS, 10.0, 13.75, "door", 2.0)
    o(WORKS, 12.5, 12.5, "arch", 4.2, 3.4, rise=0.9); o(WORKS, 18.75, 12.5, "door", 2.1, 2.2, name="furnace crawl"); o(WORKS, 23.75, 12.5, "breach", 2.1, 2.7)
    o(WORKS, 15.0, 11.25, "door", 2.1); o(WORKS, 15.0, 5.0, "window", 4.0, 1.7, 1.0, name="over the stair well"); o(WORKS, 18.75, 0.0, "breach", 2.7, 3.0)
    o(WORKS, 15.0, -6.25, "door", 2.4); o(WORKS, 15.0, -11.25, "grille", 1.9, 1.6, 1.0); o(WORKS, 18.75, -12.5, "breach", 2.7, 3.0)
    o(WORKS, 11.25, -12.5, "door", 2.0); o(WORKS, 12.5, -16.25, "door", 2.2); o(WORKS, 12.5, -23.75, "breach", 2.0, 2.7)
    o(WORKS, 1.25, -17.5, "door", 2.2); o(WORKS, 6.25, -17.5, "window", 4.2, 1.7, 1.0); o(WORKS, 11.25, -17.5, "door", 2.0); o(WORKS, -2.5, -18.75, "door", 2.0); o(WORKS, -6.25, -17.5, "door", 2.2)
    o(WORKS, -12.5, -23.75, "breach", 2.0, 2.7); o(WORKS, -12.5, -13.75, "door", 2.1); o(WORKS, -21.25, -12.5, "door", 2.2); o(WORKS, -13.75, -12.5, "window", 1.9, 1.6, 1.0)
    o(WORKS, -13.75, -2.5, "door", 2.2); o(WORKS, -22.5, -2.5, "door", 3.8, 3.2, name="lift gate"); o(WORKS, -20.0, 0.0, "door", 3.8, 3.2, name="lift gate"); o(WORKS, -13.75, 2.5, "door", 2.2); o(WORKS, -21.25, 2.5, "grille", 1.8, 1.6, 1.0)
    # the conveyor's slots, above the doors: only records, looks and bullets go through (see fill: a body cannot, so nobody gets caught on the sill)
    for x, z in SLOTS:
        o(WORKS, x, z, "window", 2.4, 1.3, 3.05, walk=False, slot=True, name="conveyor slot")
    # ---- the mezzanine
    o(DECK, -3.75, 12.5, "door", 2.0); o(DECK, 3.75, 12.5, "door", 2.0); o(DECK, 0.0, 12.5, "window", 4.2, 2.0, 0.9); o(DECK, -6.25, 12.5, "door", 2.0); o(DECK, 8.75, 12.5, "door", 2.0)
    o(DECK, -5.0, 18.75, "door", 2.1); o(DECK, 5.0, 18.75, "breach", 2.2, 2.8); o(DECK, 13.75, 12.5, "door", 2.1)
    o(DECK, 10.0, 6.25, "door", 2.2); o(DECK, 13.75, 0.0, "breach", 2.4, 2.9); o(DECK, 10.0, -6.25, "door", 2.2); o(DECK, 11.25, -12.5, "door", 2.2)
    o(DECK, 10.0, -13.75, "door", 2.1); o(DECK, 0.0, -12.5, "arch", 4.4, 3.4, rise=1.0);
    o(DECK, -10.0, -3.75, "door", 2.1); o(DECK, -10.0, -8.75, "window", 4.4, 2.2, 0.9, name="the boss watches"); o(DECK, -13.75, -2.5, "door", 2.2); o(DECK, -10.0, 0.0, "door", 4.0, 3.0); o(DECK, -20.0, 0.0, "door", 3.8, 3.2, name="lift gate")
    # ---- the basement
    o(PIT, -11.25, 12.5, "door", 2.2); o(PIT, -5.0, 12.5, "arch", 3.6, 3.0, rise=0.8); o(PIT, 11.25, 12.5, "arch", 2.4, 3.0, rise=0.7); o(PIT, -11.25, 7.5, "door", 2.2); o(PIT, 0.0, 7.5, "arch", 4.2, 3.2, rise=0.9)
    o(PIT, -7.5, 3.75, "door", 2.2); o(PIT, 7.5, 1.25, "door", 2.4); o(PIT, 7.5, 5.0, "grille", 2.0, 1.6, 1.0); o(PIT, -20.0, 0.0, "door", 3.8, 3.2, name="lift gate")

    # holes: small ones stand on grid corners, the ramps through the big ones carry bots and people alike
    h = k.hole
    h(WORKS, 13.75, 2.5, 1.25, 5.0, "rect", walk=False, name="stair to the pipes"); h(WORKS, 0.0, 10.0, 0.95, kind="rect", name="the grate that fell in")
    h(WORKS, -10.0, 20.0, 1.1, seed=8, rough=0.10, name="plating drain"); h(WORKS, 15.0, 17.5, 1.05, seed=9, rough=0.10, name="ash hole")
    h(DECK, 5.0, -20.0, 2.5, kind="rect", name="paper hoist"); h(DECK, *CHUTE, "rect", walk=False, name="pellet chute"); h(DECK, *CREST, "rect", walk=False, name="where the hill comes up")
    h(DECK, -12.5, 17.5, 1.05, seed=12, rough=0.10); h(DECK, 2.5, 22.5, 1.1, seed=13, rough=0.12, name="the bass went through"); h(DECK, 12.5, 17.5, 1.05, seed=14, rough=0.12, name="the soup went through"); h(DECK, 17.5, -2.5, 1.05, seed=15, rough=0.10); h(DECK, -15.0, -7.5, 1.1, seed=16, rough=0.10, name="the safe went through")

    k.link("pipes", "steam", "stair", PIT, (13.75, 7.5), WORKS, (13.75, -2.6)); k.link("hall", "ring1", "stair", WORKS, (-6.25, 0.0), DECK, (-6.25, -10.2)); k.link("hall", "ring1", "stair", WORKS, (6.25, 0.0), DECK, (6.25, 10.2))
    k.link("wax", "hopper", "stair", WORKS, (18.75, 10.4), DECK, (18.75, 1.5)); k.link("reject", "inspection", "stair", WORKS, (13.4, -20.0), DECK, (21.0, -20.0)); k.link("lift", "landing", "pad", PIT, (-22.5, 0.0), DECK, (-19.0, 0.0)); k.link("loading", "office", "pad", WORKS, (-15.0, -7.5), DECK, (-15.0, -7.5))


SLOTS = [(-10.0, 7.5), (-17.5, 12.5), (-15.0, 20.0), (-2.5, 20.0), (10.0, 20.0), (22.5, 12.5), (22.5, 0.0), (22.5, -12.5), (12.5, -20.0), (-2.5, -20.0), (-12.5, -20.0), (-17.5, -12.5), (-17.5, -2.5), (-10.0, 0.0)]
CHUTE = (18.75, 5.0, 1.25, 2.5)                     # hole in the hopper loft's floor over the wax store: x, z, half sizes
CREST = (17.5, -20.0, 2.5, 2.5)                       # hole in the inspection floor where the vinyl hill comes up


# =============================================================================================== textures of this building
PAINT = rk.PAINT


@rk.texture("hw_factory", *PAINT)
def _t_factory(size=1024, seed=0, low="#35564b", band="#b8492c", high="#d2c3a2", brick="#8b4a36", wear=0.5, **_):
    """A factory wall, 5 m square: brick under many coats of gloss paint, green to the shoulder, a red line, cream above; it repeats per floor."""
    x, y = rk.meters(size, 5.0); n1, n2, n3 = tg.n01(size, 5, 5, seed + 1), tg.n01(size, 24, 4, seed + 2), tg.n01(size, 90, 3, seed + 3); j = np.floor(y * 12); u = x * 4 + 0.5 * (j % 2); i = np.floor(u); du, dv = np.abs(u - i - 0.5) / 4, np.abs(y * 12 - j - 0.5) / 12
    joint = np.maximum(tg.smooth(0.116, 0.123, du), tg.smooth(0.031, 0.038, dv)); v = np.random.default_rng(seed + 5).random((60, 20))[j.astype(int) % 60, i.astype(int) % 20]; h = 0.75 * (1 - joint) + 0.25 * n3
    edge = y + 0.010 * (n2 - 0.5); c = np.where((edge < 1.50)[..., None], rgb(low), rgb(high)); c = np.where((np.abs(edge - 1.56) < 0.06)[..., None], rgb(band), c) * (0.80 + 0.26 * n1 + 0.10 * (v - 0.5))[..., None]
    f = tg.n01(size, 7, 6, seed + 11, 0.55, 0.4) + 0.12 * n3 + 0.10 * tg.smooth(1.2, 0.0, y) + 0.06 * tg.smooth(0.25, 0.0, np.abs(y - 1.1)); lv = np.quantile(f, 1 - 0.16 * wear); bare = tg.smooth(lv, lv + 0.010, f); lip = tg.smooth(lv - 0.020, lv, f) * (1 - bare)
    raw = tg.mix(rgb(brick) * (0.60 + 0.62 * v)[..., None] * (0.8 + 0.4 * n3)[..., None], np.array([0.42, 0.38, 0.33]), joint); c = tg.mix(c, np.array([0.90, 0.86, 0.76]), lip * 0.55); c = tg.mix(c, raw, bare); c = c * (1 - 0.16 * joint * (1 - bare))[..., None]
    drip = tg.smooth(0.62, 0.90, np.repeat(tg.n01(size, 46, 3, seed + 12)[:1], size, 0) * (0.60 + 0.55 * tg.smooth(2.0, 4.5, y))); c = tg.mix(c, c * np.array([0.58, 0.46, 0.34]), np.clip(drip * n2 * 1.8, 0, 0.75)); c = c * (1 - 0.42 * tg.smooth(0.42, 0.0, y + 0.10 * n2) - 0.25 * tg.smooth(4.0, 4.6, y + 0.3 * n1))[..., None]
    return rk.painted(c, h * (1 - 0.4 * bare) - 0.5 * bare, 0.42)


@rk.texture("hw_foam", *PAINT)
def _t_foam(size=512, seed=0, color="#54525c", **_):
    """Foam wedges, 62.5 cm tiles that alternate up and across, 2.5 m square."""
    x, y = rk.meters(size, 2.5); t = 0.625; i, j = np.floor(x / t), np.floor(y / t); a, b = x / t - i, y / t - j; flat = (i + j) % 2 == 0; q = np.where(flat, b, a) * 4 % 1; tri = 1 - np.abs(q - 0.5) * 2; up = q > 0.5; n1, n3 = tg.n01(size, 4, 5, seed + 1), tg.n01(size, 120, 2, seed + 3)
    shade = np.where(flat, np.where(up, 1.25, 0.50), np.where(up, 0.72, 1.02)); c = rgb(color) * (shade * (0.45 + 0.75 * tri) * (0.80 + 0.30 * n1) * (0.88 + 0.24 * n3))[..., None]; gap = np.minimum(np.minimum(a, 1 - a), np.minimum(b, 1 - b)) * t; c = c * (0.35 + 0.65 * tg.smooth(0.0, 0.012, gap))[..., None]
    f = tg.n01(size, 9, 5, seed + 9); lv = np.quantile(f, 0.965); c = tg.mix(c, np.array([0.62, 0.50, 0.28]) * (0.7 + 0.5 * n3[..., None]), tg.smooth(lv, lv + 0.01, f)); return rk.painted(c, 0 * x, 0.0)


@rk.texture("hw_plate", *PAINT)
def _t_plate(size=512, seed=0, color="#b7babd", **_):
    """Riveted sheet steel under thin gray paint, 2.5 m square: two by three plates."""
    x, y = rk.meters(size, 2.5); w, t = 1.25, 2.5 / 3; j = np.floor(y / t); u = x / w + 0.5 * (j % 2); i = np.floor(u); a, b = (u - i) * w, y - j * t; e = np.minimum(np.minimum(a, w - a), np.minimum(b, t - b)); n1, n2, n3 = tg.n01(size, 4, 5, seed + 1), tg.n01(size, 26, 4, seed + 2), tg.n01(size, 90, 3, seed + 3); v = np.random.default_rng(seed + 4).random((3, 2))[j.astype(int) % 3, i.astype(int) % 2]
    st = 2.5 / 24; ra, rb = np.abs(a / st - np.floor(a / st) - 0.5) * st, np.abs(b / st - np.floor(b / st) - 0.5) * st; rivet = np.maximum(bumpy(np.hypot(ra, np.minimum(b, t - b) - 0.045), 0.017), bumpy(np.hypot(rb, np.minimum(a, w - a) - 0.045), 0.017)); seam = tg.smooth(0.010, 0.003, e)
    c = rgb(color) * (0.74 + 0.14 * v + 0.24 * n1)[..., None] * (0.94 + 0.12 * n3[..., None]); run = np.repeat(tg.n01(size, 60, 3, seed + 8)[:1], size, 0); rust = np.clip(tg.smooth(0.55, 0.85, run) * tg.smooth(0.30, 0.75, n2) * (0.3 + 0.9 * tg.smooth(0.0, 0.7, t - b)), 0, 1); c = tg.mix(c, np.array([0.40, 0.22, 0.12]) * (0.7 + 0.6 * n3[..., None]), rust * 0.75)
    ch = tg.smooth(0.70, 0.73, n2) * tg.smooth(0.4, 0.7, n1); c = tg.mix(c, np.array([0.30, 0.29, 0.29]), ch * 0.8); return rk.painted(c * (1 - 0.65 * seam)[..., None], rivet * 1.6 - seam * 1.2 - ch * 0.3, 0.5)


def bumpy(d, w):
    return np.sqrt(np.clip(1 - (d / w) ** 2, 0, 1))


@rk.texture("hw_tread", *PAINT)
def _t_tread(size=512, seed=0, color="#77736e", **_):
    """Tread plate, 1.25 m square: worn bright on the lozenges, oily between them."""
    x, y = rk.meters(size, 1.0); n = 20; i, j = np.floor(x * n), np.floor(y * n); a, b = x * n - i - 0.5, y * n - j - 0.5; sg = np.where((i + j) % 2 == 0, 1.0, -1.0); p, q = (a + sg * b) / 1.414, (a - sg * b) / 1.414; r = np.hypot(p / 0.52, q / 0.15); top = tg.smooth(1.0, 0.75, r); n1, n2, n3 = tg.n01(size, 4, 5, seed + 1), tg.n01(size, 18, 4, seed + 2), tg.n01(size, 100, 2, seed + 3)
    c = rgb(color) * (0.52 + 0.26 * n1 + 0.12 * n3)[..., None]; c = tg.mix(c, rgb(color) * 1.55, top * (0.35 + 0.65 * n1)); c = tg.mix(c, np.array([0.34, 0.20, 0.12]), tg.smooth(0.62, 0.85, n2) * 0.55 * (1 - top)); line = tg.smooth(0.006, 0.002, np.minimum(np.minimum(x, 1 - x), np.minimum(y, 1 - y))); return rk.painted(c * (1 - 0.6 * line)[..., None], top * 1.1, 0.42)


@rk.texture("hw_roof", *PAINT)
def _t_roof(size=512, seed=0, color="#b0aaa2", **_):
    """Corrugated sheet on purlins, 2.5 m square."""
    x, y = rk.meters(size, 2.5); w = np.sin(x * 2 * np.pi * 8); n1, n2, n3 = tg.n01(size, 4, 5, seed + 1), tg.n01(size, 16, 5, seed + 2), tg.n01(size, 90, 3, seed + 3); c = rgb(color) * (0.62 + 0.30 * n1 + 0.20 * w)[..., None] * (0.92 + 0.16 * n3[..., None]); run = np.repeat(tg.n01(size, 34, 3, seed + 6)[:1], size, 0); rust = tg.smooth(0.50, 0.80, 0.55 * run + 0.55 * n2); c = tg.mix(c, np.array([0.44, 0.24, 0.12]) * (0.7 + 0.6 * n3[..., None]), rust * 0.8)
    lap = np.abs((y / 1.25) % 1 - 0.5) * 1.25; c = c * (1 - 0.45 * tg.smooth(0.020, 0.008, lap))[..., None]; return rk.painted(c, w * 0.3, 0.3)


def _beads(size, n, seed):
    """Distance to the nearest of n x n jittered points, its number and the way to it; tiles."""
    g = np.random.default_rng(seed); jx, jy, val = g.uniform(0.15, 0.85, (n, n)), g.uniform(0.15, 0.85, (n, n)), g.random((n, n)); a = (np.arange(size) + 0.5) / size * n; X, Y_ = np.meshgrid(a, a); I, J = np.floor(X).astype(int), np.floor(Y_).astype(int); best = np.full((size, size), 9.0); who = np.zeros((size, size)); dx, dy = np.zeros((size, size)), np.zeros((size, size))
    for p in (-1, 0, 1):
        for q in (-1, 0, 1):
            i, j = (I + p) % n, (J + q) % n; u, v = X - (I + p + jx[j, i]), Y_ - (J + q + jy[j, i]); d = np.hypot(u, v); m = d < best; best = np.where(m, d, best); who = np.where(m, val[j, i], who); dx, dy = np.where(m, u, dx), np.where(m, v, dy)
    return best, who, dx, dy


@rk.texture("hw_pellets", _beads, *PAINT)
def _t_pellets(size=512, seed=0, color="#2a2c33", **_):
    """A heap of vinyl pellets: black beads with a wet glint, a few of another batch, 1.25 m square."""
    d, w, dx, dy = _beads(size, 40, seed + 1); c = rgb(color) * (0.55 + 0.75 * w)[..., None]; c = np.where((w > 0.965)[..., None], np.array([0.20, 0.55, 0.55]), c); c = np.where((w < 0.02)[..., None], np.array([0.62, 0.24, 0.16]), c); body = np.clip(1 - (d / 0.62) ** 2, 0, 1); glint = np.exp(-((dx + 0.16) ** 2 + (dy + 0.20) ** 2) / 0.012); c = c * (0.25 + 1.0 * body)[..., None] + glint[..., None] * np.array([0.42, 0.48, 0.52])
    return rk.painted(c * (0.8 + 0.4 * tg.n01(size, 4, 4, seed + 2))[..., None], 0 * d, 0.0)


@rk.texture("hw_heap", *PAINT)
def _t_heap(size=512, seed=0, **_):
    """Broken records from edge to edge: black shards with groove light, colored pressings, torn labels, 2.5 m square."""
    from PIL import Image, ImageDraw
    S = size * 2; im = Image.new("RGB", (S, S), (14, 14, 18)); d = ImageDraw.Draw(im); g = np.random.default_rng(seed + 3); hues = ["#1a1b22", "#20212a", "#15161c", "#262833", "#1c1e27", "#8f1f2b", "#2b4fb0", "#d9a21f", "#1e7f6d", "#b3388c", "#e6e0d0", "#6b3ab0", "#d8571e"]
    for q in range(620):
        x, y, r, a0, da = g.uniform(0, S), g.uniform(0, S), g.uniform(0.07, 0.17) * S * (1.1 - 0.4 * q / 620), g.uniform(0, 360), g.uniform(35, 120); c = rgb(hues[int(g.integers(5)) if g.random() < 0.86 else int(g.integers(5, 13))]); k = g.uniform(0.7, 1.25); lab = rgb(hues[int(g.integers(5, 13))]); cut = r * g.uniform(0.0, 0.35)
        for ox in (-S, 0, S):
            for oy in (-S, 0, S):
                X, Y_ = x + ox, y + oy
                if -r < X < S + r and -r < Y_ < S + r:
                    ink = lambda c_: tuple(int(255 * min(max(v, 0), 1)) for v in c_); box = lambda t: (X - t, Y_ - t, X + t, Y_ + t)       # noqa: E731
                    d.pieslice((X - r + 5, Y_ - r + 7, X + r + 5, Y_ + r + 7), a0, a0 + da, fill=(5, 5, 7)); d.pieslice(box(r), a0, a0 + da, fill=ink(c * k))
                    for t, f in ((0.90, 1.7), (0.78, 1.35), (0.66, 1.8), (0.55, 1.3)):
                        d.arc(box(r * t), a0 + 3, a0 + da - 3, fill=ink(c * k * f + 0.03), width=2)
                    d.pieslice(box(r), a0 + da * 0.42, a0 + da * 0.56, fill=ink(c * k * 1.9 + 0.09)); d.pieslice(box(r * 0.36), a0, a0 + da, fill=ink(lab))
                    if cut > 4:
                        d.ellipse(box(cut * 0.3), fill=(8, 8, 10))
    c = np.asarray(im.resize((size, size), Image.LANCZOS), float) / 255; return rk.painted(c * (0.85 + 0.35 * tg.n01(size, 5, 4, seed + 9))[..., None], c.mean(2), 0.35)


# ----------------------------------------------------------------------------------------------- pictures (no readable words anywhere)
@rk.picture("console")
def _p_console(b, r):
    b.fill("#4b5a52").rect(1.5, 4, 98.5, 96, "#5d6f64", "#26302b", 1.5, 3)
    for i in range(4):
        x = 9 + i * 13; b.rect(x - 5, 12, x + 5, 44, "#1b1d1c", "#c9b27a", 1.2, 2).rect(x - 4, 15, x + 4, 36, "#ffe7a8"); a = r.uniform(-0.8, 0.8); b.line([(x, 36), (x + 4.5 * math.sin(a), 36 - 17 * math.cos(a))], "#b52a1c", 1.4)
    for i in range(9):
        for j in range(2):
            c = ["#ff4a2a", "#ffc23a", "#6dff7a", "#f2ead0", "#2a2f2c"][int(r.integers(5))]; x, y = 60 + i * 4.4, 18 + j * 20; b.oval(x, y, 1.7, 6.4, "#1a1f1c").oval(x, y, 1.2, 4.8, c)
    for i in range(16):
        x = 7 + i * 5.7; b.rect(x - 0.6, 56, x + 0.6, 90, "#161a18"); y = r.uniform(60, 86); b.rect(x - 1.7, y - 4, x + 1.7, y + 4, "#d8d2c0" if i % 5 else "#d23a24", "#2a2a2a", 0.6)
    b.grime(0.35, 3)


@rk.picture("spines")
def _p_spines(b, r):
    b.fill("#14131a"); x = 1.0; ink = ["#c8452c", "#e0b03a", "#2f7f79", "#d9d0b8", "#3a4f9a", "#8c2f6a", "#1f2430", "#e07a3a", "#6a9a4a", "#b9c4cc"]
    while x < 98:
        w = r.uniform(0.55, 1.5); c = rgb(ink[int(r.integers(10))]) * r.uniform(0.65, 1.1); t = r.uniform(3, 14); b.rect(x, t, x + w, 98, c); b.rect(x, t + r.uniform(6, 30), x + w, t + r.uniform(32, 40), rgb(ink[int(r.integers(10))]) * 0.9) if r.random() < 0.5 else None; x += w + (0.12 if r.random() < 0.93 else r.uniform(1, 3))
    b.grime(0.3, 2)


COVERS = [("#e4572e", "#14131a", "#f3e3c3"), ("#1f3a8a", "#f2b632", "#0d0f1a"), ("#e8dcc0", "#c2243a", "#17151c"), ("#0f6b62", "#f4e7c5", "#e36a2c"), ("#7a1f5c", "#ffcf4a", "#17121c"), ("#15151b", "#e9e4d6", "#e23b2e"), ("#f1b51c", "#1b1a20", "#d4432b"), ("#b8d0d6", "#22314a", "#e0483a")]


def _cover(b, r, v):
    """Album covers: one bold cut-paper idea each."""
    p, a, c = COVERS[v]; b.fill(p)
    if v == 0:                                                               # a hand with an eye rises out of waves
        for i in range(5):
            b.poly([(0, 74 + i * 6)] + [(x, 74 + i * 6 + 3 * math.sin(x * 0.25 + i)) for x in range(0, 101, 4)] + [(100, 100), (0, 100)], a if i % 2 else c)
        b.poly([(38, 78), (36, 45), (30, 24), (36, 22), (42, 42), (43, 14), (49, 13), (50, 41), (55, 15), (61, 17), (58, 44), (67, 30), (72, 34), (62, 56), (61, 78)], a); b.oval(49, 58, 8, 5.5, c).oval(49, 58, 3.2, 3.6, a)
    elif v == 1:                                                             # a crescent that melts
        b.oval(50, 40, 30, 30, a).oval(60, 34, 25, 25, p); [b.rect(x - 2, 58, x + 2, 58 + h, a, None, 1, 2) for x, h in ((30, 22), (37, 34), (45, 16), (53, 28), (61, 12))]; [b.oval(x, y, 1.4, 1.4, a) for x, y in ((14, 14), (84, 20), (78, 60), (12, 70), (90, 86), (22, 40))]
    elif v == 2:                                                             # red record with a bite out of it
        b.oval(50, 50, 38, 38, a); [b.oval(50, 50, q, q, None, c, 0.7) for q in (33, 28, 23, 18)]; b.oval(50, 50, 12, 12, p).oval(50, 50, 2.4, 2.4, c); [b.oval(x, y, 8, 8, p) for x, y in ((84, 28), (76, 18), (88, 40))]
    elif v == 3:                                                             # lightning through a teacup
        b.poly([(24, 50), (76, 50), (70, 80), (30, 80)], a).oval(50, 50, 26, 6, a).oval(50, 50, 22, 4, c).oval(80, 60, 8, 8, None, a, 4); b.poly([(56, 2), (40, 28), (50, 28), (42, 50), (64, 22), (53, 22), (64, 2)], c)
    elif v == 4:                                                             # a cat made of night with two moons for eyes
        b.poly([(20, 100), (20, 44), (14, 14), (36, 30), (64, 30), (86, 14), (80, 44), (80, 100)], c); [b.oval(x, 52, 9, 9, a).oval(x + 3, 50, 7, 7, c) for x in (36, 64)]; b.poly([(46, 66), (54, 66), (50, 71)], a)
    elif v == 5:                                                             # sound rings from a small red mouth
        [b.oval(50, 50, q, q * 0.92, None, a, 1.6) for q in (46, 39, 32, 25, 18)]; b.oval(50, 50, 11, 6.5, c).rect(42, 49.2, 58, 50.8, p)
    elif v == 6:                                                             # three thin people carry a giant key
        [b.oval(x, 48, 4, 4.4, a).line([(x, 52), (x, 72)], a, 3).line([(x, 72), (x - 5, 92)], a, 2.4).line([(x, 72), (x + 5, 92)], a, 2.4).line([(x, 56), (x + 4, 38)], a, 2) for x in (28, 50, 72)]; b.rect(12, 30, 88, 36, c).oval(14, 33, 10, 10, c).oval(14, 33, 5, 5, p); [b.rect(x, 36, x + 4, 44, c) for x in (76, 84)]
    else:                                                                    # a house on the back of a fish
        b.poly([(10, 66), (34, 50), (70, 50), (84, 62), (96, 48), (96, 82), (84, 70), (68, 82), (32, 82)], a).oval(26, 64, 3, 3, p); b.rect(42, 28, 64, 51, c).poly([(38, 29), (53, 12), (68, 29)], a).rect(50, 38, 56, 51, p)
    b.grime(0.30, v + 2, 0.18)


for _v in range(8):
    rk.PICTURES["cover%d" % _v] = lambda b, r, v=_v: _cover(b, r, v)


@rk.picture("labels")
def _p_labels(b, r):
    """A printed sheet of record labels, four by four."""
    b.fill("#efe6cf"); ink = ["#d23a2a", "#e6a61e", "#1f7f78", "#28406f", "#7c2a68", "#17161c"]
    for i in range(4):
        for j in range(4):
            x, y = 12.5 + 25 * i, 12.5 + 25 * j; c = ink[(i * 3 + j) % 6]; b.oval(x, y, 11, 11, c); q = (i + j) % 3
            if q == 0:
                b.poly([(x - 11 * math.cos(t), y - 11 * math.sin(t)) for t in np.linspace(0, math.pi, 14)], "#efe6cf"); b.oval(x, y - 5, 2.4, 2.4, c)
            elif q == 1:
                [b.line([(x - 9, y + v), (x + 9, y + v)], "#efe6cf", 0.8) for v in (-4, 4, 6)]
            else:
                b.oval(x, y, 7.5, 7.5, "#efe6cf").oval(x, y, 5.5, 5.5, c)
            b.oval(x, y, 1.1, 1.1, "#1a1a1a")
    b.grime(0.25, 4, 0.1)


@rk.picture("breaker")
def _p_breaker(b, r):
    b.fill("#6d7a74").rect(4, 2, 96, 98, "#7e8c85", "#39423e", 2, 3)
    for j in range(7):
        for i in range(3):
            x, y = 24 + i * 26, 14 + j * 11; on = r.random() < 0.6; b.rect(x - 9, y - 4, x + 9, y + 4, "#22272a", "#a9b3ad", 0.8); b.rect(x - 7 if on else x, y - 2.8, x if on else x + 7, y + 2.8, "#e9e2cc" if on else "#c0392b")
    b.rect(40, 88, 60, 93, "#ffcf3a"); b.grime(0.4, 6)


@rk.picture("jars")
def _p_jars(b, r):
    b.fill("#100d18")
    for j in range(2):
        y = 48 + j * 48; b.rect(0, y, 100, y + 2.6, "#8d8a94")
        for i in range(10):
            x, w, h = 5 + i * 10 + r.uniform(-0.8, 0.8), r.uniform(3.0, 4.2), r.uniform(18, 36); c = rgb(["#b06bff", "#7a3cff", "#d8a2ff", "#5cd6c8", "#e6df6a"][int(r.integers(5))]); b.rect(x - w, y - h, x + w, y, c * 0.28, None, 1, 2).rect(x - w * 0.86, y - h * r.uniform(0.5, 0.85), x + w * 0.86, y - 1.4, c, None, 1, 2).rect(x - w * 0.6, y - h * 0.9, x - w * 0.36, y - 3, np.minimum(c * 1.5 + 0.2, 1)).rect(x - w * 0.6, y - h - 5, x + w * 0.6, y - h, "#3a3440")
    b.grime(0.2, 2)


@rk.picture("hazard")
def _p_hazard(b, r):
    b.fill("#e2a91c"); [b.poly([(x, 100), (x + 12.5, 100), (x + 25, 0), (x + 12.5, 0)], "#17161a") for x in range(-25, 101, 25)]; b.grime(0.75, 8, 0.1)


@rk.picture("timecards")
def _p_timecards(b, r):
    b.fill("#4a3526")
    for i in range(6):
        for j in range(8):
            x, y = 3 + i * 16, 4 + j * 12; b.rect(x, y + 4, x + 14, y + 11, "#2b1e16")
            if r.random() < 0.8:
                c = "#eadfc2" if r.random() < 0.85 else "#e07a5a"; b.rect(x + 1.4, y - r.uniform(0, 1.5), x + 12.6, y + 7, c); [b.line([(x + 3, y + 1.4 + q * 1.9), (x + 11, y + 1.4 + q * 1.9)], "#8a7a62", 0.4) for q in range(3)]
    b.grime(0.3, 3)


@rk.picture("reel")
def _p_reel(b, r):
    b.fill("#1a1a1f").oval(50, 50, 48, 48, "#c3c6c8").oval(50, 50, 45, 45, "#5a3626")
    for q in range(3):
        a = q * 2.0944 - 1.57; b.oval(50 + 27 * math.cos(a), 50 + 27 * math.sin(a), 13, 13, "#1a1a1f")
    b.oval(50, 50, 14, 14, "#c3c6c8").oval(50, 50, 4, 4, "#1a1a1f")


@rk.picture("cone")
def _p_cone(b, r):
    b.fill("#17161b").oval(50, 50, 47, 47, "#33323a").oval(50, 50, 42, 42, "#1d1c22")
    for q in range(38, 14, -4):
        b.oval(50, 50, q, q, tuple(rgb("#2a2932") * (1 + 0.5 * ((q // 4) % 2))))
    b.oval(50, 50, 14, 14, "#c9973f").oval(46, 46, 6, 6, "#f3d58a"); [b.oval(50 + 44.5 * math.cos(a), 50 + 44.5 * math.sin(a), 1.6, 1.6, "#a9a9ae") for a in np.arange(8) * 0.7854]


def _disc(b, r, v):
    """A clean record that fills its cell; four labels."""
    ink = ("#e03a26", "#f0b429", "#1f9c90", "#8b8fa0")[v]; b.fill("#101015").oval(50, 50, 49.5, 49.5, "#17171d"); [b.oval(50, 50, q, q, None, "#2b2b35" if q % 2 else "#0c0c10", 0.8) for q in range(20, 49, 3)]
    for a in (0.7, 3.84):                                                    # the shine that sits in the grooves
        for e, c in ((0.34, "#2a2a34"), (0.22, "#3c3c49"), (0.10, "#5a5a6b")):
            b.poly([(50, 50)] + [(50 + 48 * math.cos(a + t), 50 + 48 * math.sin(a + t)) for t in np.linspace(-e, e, 7)], c)
    b.oval(50, 50, 17, 17, ink); (b.oval(50, 50, 11, 11, None, "#f4ead2", 2.2) if v % 2 else b.poly([(33.5, 50)] + [(50 - 16.5 * math.cos(t), 50 - 16.5 * math.sin(t)) for t in np.linspace(0, math.pi, 12)], "#f4ead2")); b.oval(50, 50, 2.6, 2.6, "#0c0c10")


for _v in range(4):
    rk.PICTURES["disc%d" % _v] = lambda b, r, v=_v: _disc(b, r, v)


@rk.picture("stamper")
def _p_stamper(b, r):
    b.fill("#1d2226").oval(50, 50, 48, 48, "#dfe8ec")
    for i in range(48):
        a = i * math.pi / 24; k = 0.62 + 0.38 * abs(math.cos(a * 1.0 - 0.7)) ** 3; b.poly([(50, 50), (50 + 47 * math.cos(a), 50 + 47 * math.sin(a)), (50 + 47 * math.cos(a + 0.14), 50 + 47 * math.sin(a + 0.14))], np.array([0.86, 0.93, 0.97]) * k)
    [b.oval(50, 50, q, q, None, "#8ea2ac", 0.5) for q in range(20, 47, 4)]; b.oval(50, 50, 15, 15, "#b9c9d0").oval(50, 50, 3, 3, "#1d2226")


@rk.picture("carton")
def _p_carton(b, r):
    b.fill("#a97c4c").rect(0, 45, 100, 55, "#cdb183").rect(45, 0, 55, 45, "#b98d5a"); b.oval(25, 76, 11, 11, "#2a2019").oval(25, 76, 4, 4, "#a97c4c"); b.poly([(70, 90), (70, 72), (64, 72), (75, 62), (86, 72), (80, 72), (80, 90)], "#2a2019"); b.grime(0.45, 5)


@rk.picture("sack")
def _p_sack(b, r):
    b.fill("#cfc6b0"); [b.line([(x, 0), (x + r.uniform(-2, 2), 100)], "#b9af98", 0.6) for x in range(0, 100, 4)]; b.oval(50, 50, 24, 24, "#1f7f86").oval(50, 50, 9, 9, "#cfc6b0"); [b.oval(50 + 31 * math.cos(a), 50 + 31 * math.sin(a), 3, 3, "#1d1d22") for a in np.arange(10) * 0.6283]; b.grime(0.5, 9)


@rk.picture("barrelmark")
def _p_barrelmark(b, r):
    b.fill("#d9d2bd").rect(4, 4, 96, 96, "#d9d2bd", "#17161a", 5); b.oval(50, 42, 24, 22, "#17161a").rect(38, 58, 62, 74, "#17161a"); [b.oval(x, 42, 6.5, 7, "#d9d2bd") for x in (40, 60)]; [b.rect(x, 64, x + 2.4, 74, "#d9d2bd") for x in (43, 49, 55)]; b.line([(22, 90), (78, 80)], "#17161a", 5).line([(22, 80), (78, 90)], "#17161a", 5); b.grime(0.4, 3)


@rk.picture("turntable")
def _p_turntable(b, r):
    b.fill("#3b2a20").rect(3, 3, 97, 97, "#8b6a4a", "#1d1511", 2, 4).oval(42, 50, 37, 37, "#15151a"); [b.oval(42, 50, q, q, None, "#34343e", 0.6) for q in range(18, 36, 4)]; b.oval(42, 50, 12, 12, "#d23a2a").oval(42, 50, 2, 2, "#e8e2d0"); b.oval(86, 16, 6, 6, "#c9c9cc").line([(86, 16), (86, 62), (66, 72)], "#d8d8da", 3); [b.oval(86, y, 3, 3, "#1a1a1a") for y in (80, 90)]


# glowing pictures
@rk.picture("skylight")
def _p_skylight(b, r):
    b.shade(lambda u, v: 0 * u); b.fill("#25508f")
    b.shade(lambda u, v: 0.75 + 0.9 * np.exp(-((u - 0.62) ** 2 + (v - 0.36) ** 2) / 0.05) + 0.25 * nz.fbm2(u * 5, v * 5, 4, seed=3)); b.oval(62, 36, 9, 9, "#e9f3ff").oval(65, 34, 7.6, 7.6, "#8fb8ea")
    for i in range(1, 4):
        b.rect(i * 25 - 1.1, 0, i * 25 + 1.1, 100, "#0a0f1a").rect(0, i * 25 - 1.1, 100, i * 25 + 1.1, "#0a0f1a")
    b.poly([(77, 77), (99, 80), (90, 99), (80, 96)], "#081020"); [b.line([(x, y), (x + r.uniform(-9, 9), y + r.uniform(-9, 9))], "#5f8fc8", 0.5) for x, y in r.uniform(5, 95, (30, 2))]


@rk.picture("bath")
def _p_bath(b, r):
    b.fill("#4fd21e"); b.shade(lambda u, v: 0.70 + 0.55 * nz.fbm2(u * 6 + 3, v * 6, 4, seed=8)); [b.oval(x, y, q, q, "#8dff4a", "#eaffb0", 0.8).oval(x - q * 0.3, y - q * 0.35, q * 0.28, q * 0.28, "#f6ffd8") for x, y, q in zip(r.uniform(6, 94, 26), r.uniform(6, 94, 26), r.uniform(1.6, 6.5, 26))]


@rk.picture("embers")
def _p_embers(b, r):
    b.fill("#3a0c04"); [b.poly([(x + q * math.cos(a + e) * r.uniform(0.7, 1.1), y + q * math.sin(a + e)) for a in np.arange(6) * 1.047], ["#ff7a1a", "#ff4a0e", "#ffb43a", "#7a1a06", "#2a0a05", "#ff5c12"][int(r.integers(6))]) for x, y, q, e in zip(r.uniform(0, 100, 150), r.uniform(0, 100, 150), r.uniform(3, 8, 150), r.uniform(0, 6, 150))]


@rk.picture("scope")
def _p_scope(b, r):
    b.fill("#0c1a14").rect(3, 3, 97, 97, "#0f2a1e", "#5a6a60", 2, 6); [b.line([(x, 6), (x, 94)], "#1f4a36", 0.5).line([(6, x), (94, x)], "#1f4a36", 0.5) for x in range(15, 95, 14)]; pts = [(6 + i * 0.88, 50 - 30 * math.sin(i * 0.19) * math.exp(-((i - 50) / 34) ** 2) - 6 * math.sin(i * 0.9)) for i in range(101)]; b.line(pts, "#7dffb0", 2.4)


@rk.picture("vu")
def _p_vu(b, r):
    b.fill("#1a1614")
    for x in (25, 75):
        b.rect(x - 23, 8, x + 23, 92, "#ffdc8a", "#0e0c0a", 2, 4); [b.line([(x + 17 * math.sin(a), 80 - 58 * math.cos(a)), (x + 20 * math.sin(a), 80 - 68 * math.cos(a))], "#b52a1c" if a > 0.45 else "#2a2018", 1.6) for a in np.linspace(-0.9, 0.9, 11)]; a = r.uniform(-0.3, 0.8); b.line([(x, 84), (x + 19 * math.sin(a), 84 - 64 * math.cos(a))], "#1a1210", 2)


@rk.picture("lightbox")
def _p_lightbox(b, r):
    b.fill("#f4f7ff"); [b.oval(x, y, 21, 21, "#23252e").oval(x, y, 7, 7, c).oval(x, y, 1.4, 1.4, "#f4f7ff") for x, y, c in ((26, 27, "#d23a2a"), (74, 27, "#e6a61e"), (26, 74, "#1f7f78"))]; b.poly([(60, 60), (92, 66), (88, 90), (70, 94), (56, 80)], "#23252e")


@rk.picture("nightdock")
def _p_nightdock(b, r):
    b.fill("#0b1024").rect(0, 62, 100, 100, "#141726").oval(74, 22, 9, 9, "#dfe6ea"); [b.rect(x, 62 - h, x + 11, 62, "#161b31") for x, h in ((0, 30), (13, 18), (26, 40), (40, 24), (54, 34), (68, 16), (84, 28))]; [b.rect(x, y, x + 2.4, y + 3, "#ffc46a") for x, y in ((4, 38), (30, 28), (33, 40), (58, 34), (88, 42), (45, 46))]; b.poly([(20, 100), (44, 62), (52, 62), (66, 100)], "#1d2132")


# cut-out pictures for walls and floors
@rk.picture("drips")
def _p_drips(b, r):
    pts = [(2, 0)]
    for x in np.linspace(4, 96, 24):
        h = 14 + 10 * math.sin(x * 0.2) + r.uniform(0, 1) ** 3 * 80; pts += [(x - 1.8, 12), (x - 1.3, h), (x, h + 3), (x + 1.3, h), (x + 1.8, 12)]
    b.poly(pts + [(98, 0)], "#ffffff")


@rk.picture("vinylbits")
def _p_vinylbits(b, r):
    for _ in range(34):
        a, q = r.uniform(0, 6.28), 46 * math.sqrt(r.random()); x, y, s_, e = 50 + q * math.cos(a), 50 + q * math.sin(a), r.uniform(3, 11), r.uniform(0, 6.28); c = ["#17171d", "#20212a", "#17171d", "#1b1c24", "#8f1f2b", "#d9a21f", "#2b4fb0"][int(r.integers(7))]; w = r.uniform(0.5, 1.4); pie = [(x, y)] + [(x + s_ * math.cos(e + w * t), y + s_ * math.sin(e + w * t)) for t in np.linspace(0, 1, 7)]; b.poly(pie, c); b.line(pie[2:-1], "#4a4c58", 0.8)


@rk.picture("arrow")
def _p_arrow(b, r):
    b.poly([(50, 4), (88, 46), (64, 46), (64, 96), (36, 96), (36, 46), (12, 46)], "#ffffff")


# =============================================================================================== materials
PROPS = {"amp4": (0, 0, 2, 2), "labels": (2, 0, 2, 2), "rug": (4, 0, 2, 2), "console": (6, 0, 2, 1), "spines": (6, 1, 2, 1), "locker": (0, 2, 1, 2), "steeldoor": (1, 2, 1, 2), "breaker": (2, 2, 1, 2), "door": (3, 2, 1, 2), "jars": (4, 2, 2, 1), "bottles": (4, 3, 2, 1), "hazard": (6, 2, 2, 1), "books": (6, 3, 1, 1), "timecards": (7, 3, 1, 1),
         "cover0": (0, 4, 1, 1), "cover1": (1, 4, 1, 1), "cover2": (2, 4, 1, 1), "cover3": (3, 4, 1, 1), "cover4": (4, 4, 1, 1), "cover5": (5, 4, 1, 1), "cone": (6, 4, 1, 1), "reel": (7, 4, 1, 1),
         "disc2": (0, 5, 1, 1), "gold": (1, 5, 1, 1), "stamper": (2, 5, 1, 1), "clock": (3, 5, 1, 1), "gauges": (4, 5, 1, 1), "carton": (5, 5, 1, 1), "sack": (6, 5, 1, 1), "barrelmark": (7, 5, 1, 1),
         "eyeposter": (0, 6, 1, 1), "handposter": (1, 6, 1, 1), "bolt": (2, 6, 1, 1), "bones": (3, 6, 1, 1), "cat": (4, 6, 1, 1), "sea": (5, 6, 1, 1), "tv": (6, 6, 1, 1), "paper": (7, 6, 1, 1), "disc0": (0, 7, 1, 1), "disc1": (1, 7, 1, 1), "turntable": (2, 7, 1, 1), "amphead": (3, 7, 2, 1), "disc3": (5, 7, 1, 1), "cover6": (6, 7, 1, 1), "cover7": (7, 7, 1, 1)}
SCREEN = {"skylight": (0, 0, 4, 4), "bath": (4, 0, 2, 2), "fire": (6, 0, 2, 2), "static:0": (4, 2, 2, 2), "eyeshow": (6, 2, 2, 2), "scope": (0, 4, 2, 2), "vu:0": (2, 4, 2, 1), "vu:1": (2, 5, 2, 1), "lightbox": (4, 4, 2, 2), "nightdock": (6, 4, 2, 2), "embers": (0, 6, 2, 2), "moonshow": (2, 6, 2, 2), "heartshow": (4, 6, 2, 2), "bars": (6, 6, 2, 2)}
DECAL = {"crack:0": (0, 0, 2, 2), "crack:1": (2, 0, 2, 2), "soot": (4, 0, 2, 2), "damp": (6, 0, 2, 2), "lath:0": (0, 2, 2, 2), "lath:1": (2, 2, 2, 2), "drips:0": (4, 2, 2, 2), "vinylbits:0": (6, 2, 2, 2), "shards": (0, 4, 2, 2), "vinylbits:1": (2, 4, 2, 2), "splat:0": (4, 4, 1, 1), "splat:1": (5, 4, 1, 1), "splat:2": (4, 5, 1, 1), "boots": (5, 5, 1, 1), "arrow": (6, 4, 1, 1), "skull": (7, 4, 1, 1),
         "crown": (6, 5, 1, 1), "eyemark": (7, 5, 1, 1), "catmark": (0, 6, 1, 1), "tapex": (1, 6, 1, 1), "confetti": (2, 6, 2, 2), "drips:1": (4, 6, 2, 2), "ringbolt": (6, 6, 1, 1), "splat:3": (7, 6, 1, 1), "splat:4": (6, 7, 1, 1), "cards": (7, 7, 1, 1), "peel": (0, 7, 1, 1)}


def materials(k):
    m = k.material; k.tri_budget = 146000 - RUNTIME_TRIS; k.cover = "00-press-hall"
    m("factory", "hw_factory", 5.0, 1024, dict(seed=3)); m("tilewall", "rk_tilewall", 5.0, 1024, dict(tile="#dfe6da", band="#2b3a36", paint="#c9cbb8", seed=21)); m("paper", "rk_wall", 5.0, 1024, dict(motif="leaves", paper="#b9a488", ink="#7f6a52", low="#4a2c20", gold="#c79a4a", wear=0.35, seed=31))
    m("foam", "hw_foam", 2.5, 512, {}); m("plate", "hw_plate", 2.5, 512, {}); m("tread", "hw_tread", 1.25, 512, {}); m("roof", "hw_roof", 2.5, 512, {}); m("brick", "rk_brick", 2.5, 512, dict(seed=5)); m("plaster", "rk_plaster", 2.5, 512, dict(seed=4, lath=0.045)); m("concrete", "rk_concrete", 2.5, 512, dict(seed=6)); m("wet", "rk_concrete", 2.5, 512, dict(color="#5f625e", wet=1.0, seed=12))
    m("tiles", "rk_tiles", 2.5, 512, {}); m("boards", "rk_boards", 2.5, 512, dict(seed=2)); m("lino", "rk_checker", 2.5, 512, dict(seed=7)); m("pellets", "hw_pellets", 1.25, 512, {}); m("heap", "hw_heap", 2.5, 512, {}); k.rough["wet"] = 0.18; k.rough["tread"] = 0.5; k.rough["pellets"] = 0.45; k.rough["heap"] = 0.45
    m("trim", "rk_trim", 1.0, 1024, {}); k.bands = rk.trim_bands()
    m("props", "rk_atlas", 1.0, 1024, dict(layout={q: list(v) for q, v in PROPS.items()})); k.cells_ = rk.atlas_cells(PROPS)
    m("screen", "rk_atlas", 1.0, 512, dict(layout={q: list(v) for q, v in SCREEN.items()}, seed=2), unshaded=True); k.screens = rk.atlas_cells(SCREEN, 512); k.unlit.add("screen")
    m("decal", "rk_atlas", 1.0, 1024, dict(layout={q: list(v) for q, v in DECAL.items()}, alpha=True, back=[0.4, 0.36, 0.32], seed=4), transparency="cutout", alpha_cutoff=0.5); k.decals = rk.atlas_cells(DECAL)
    m("plain", None, tint=(1, 1, 1, 1)); # "cutout" keeps both sides: the game forces opaque chunks without collision to one side, whatever "cull" says (R26PlayableMap.FalseShapes)
    m("cloth", None, tint=(1, 1, 1, 1), cull="off", transparency="cutout", alpha_cutoff=0.5); m("glow", None, unshaded=True, cull="off", transparency="cutout", alpha_cutoff=0.5); k.plain_v = True; m("beam", None, unshaded=True, cull="off", transparency="blend")


def fill(k):
    """The solid parts of the drawing, closed for players without a gap (the kit's own masonry boxes leave 0.4 m behind every wall face)."""
    for L, y in enumerate(k.levels):
        left = {(i, j) for i in range(k.nx) for j in range(k.nz) if k.lookups[L][k.nz - 1 - j][i] == "#"}
        while left:
            i, j = min(left); w = d = 1
            while (i + w, j) in left:
                w += 1
            while all((i + q, j + d) in left for q in range(w)):
                d += 1
            left -= {(i + p, j + q) for p in range(w) for q in range(d)}; c = k.cell
            s.box_collider((k.gx + (i + w / 2) * c, y + 2.0, k.gz + (j + d / 2) * c), (w * c + 0.4, 4.96, d * c + 0.4), name="masonry fill", layer="player")
    for o in k.openings:
        if o.get("slot"):
            t = o["t"] + 0.02; s.box_collider((o["x"], k.levels[o["level"]] + o["sill"] + o["h"] / 2, o["z"]), (t, o["h"], o["w"]) if o["axis"] == "x" else (o["w"], o["h"], t), name="conveyor slot", layer="player")


# =============================================================================================== small tools
DONE, LOOT, CARE = set(), [], []


def lit(*keys):
    DONE.update(keys)


def goods(k, x, y, z):
    """A gun lies here: (x, z) in the current coordinates, y above the floor."""
    LOOT.append(tuple(float(v) for v in k._pt((x, y + (k.floor_y if k.M is None else 0.0), z))))


def care(k, x, z):
    CARE.append((float(x), float(k.floor_y), float(z)))


def bay(k, x, z, color, p=10.0, reach=10.0, y=3.45, top=4.45, r=0.30, tint=(1.5, 1.5, 1.5), half=80.0):
    """An enamel factory lamp."""
    k.pendant((x, y, z), top, color, p, reach, r, "white", tint, halo=0.7, half=half)


def pipe(k, pts, r=0.09, tint=(1.0, 0.72, 0.52), seg=6, name="steel"):
    k.T(name, mf.tube([tuple(p) for p in pts], r, seg, False), tint)


def cuff(k, p, axis, r, tint=(1.3, 1.1, 0.9)):
    """A flange round a pipe."""
    m = mf.cylinder(r, 0.09, 8); m = m.move(0, -0.045, 0).rotate(z=90) if axis == "x" else m.move(0, -0.045, 0).rotate(x=90) if axis == "z" else m.move(0, -0.045, 0); k.T("steel", m.move(*p), tint)


def handwheel(k, p, n, r=0.20, tint=(1.0, 0.16, 0.10)):
    M = frame(np.asarray(p, float), unit(np.asarray(n, float)), (0, 1, 0) if abs(n[1]) < 0.9 else (0, 0, 1)); put = lambda m: m.rotate(x=90).transform(M)       # noqa: E731
    k.T("white", put(mf.torus(r, 0.022, 10, 3)), tint); [k.T("white", put(rod((-r * math.cos(a), 0, -r * math.sin(a)), (r * math.cos(a), 0, r * math.sin(a)), 0.014)), tint) for a in (0.0, 1.57)]; k.T("steel", put(rod((0, -0.14, 0), (0, 0.03, 0), 0.022)))


def barrel(k, x, z, tint, y=0.0, lie=None, solid=True, open_=None):
    """Oil drum, 0.9 m high. lie: direction it rolled to. open_: color of what is in it."""
    m = mf.lathe([(0.30, 0.0), (0.30, 0.28), (0.325, 0.30), (0.30, 0.32), (0.30, 0.88)], 10); t = mf.disc(0.295, 10).move(0, 0.86 if open_ is None else 0.80, 0)
    mv = (lambda q: q.move(x, y, z)) if lie is None else (lambda q: q.move(0, -0.44, 0).rotate(x=90).rotate(y=lie).move(x, y + 0.31, z))
    k.T("white", mv(m), tint); k.P(mv(t), rgb(tint) * 0.55) if open_ is None else k.glow(mv(t), open_, 0.9)
    if solid:
        k.block((x, y + (0.44 if lie is None else 0.3), z), (0.56, 0.88, 0.56) if lie is None else (0.7, 0.6, 0.7), "metal drum")


def crate(k, w, h, d, x, z, ry=0.0, y=0.0, tint=(1, 1, 1), cell=None):
    with k.here(x, z, yaw=ry, y=y):
        if cell:
            k.boxed(w, h, d, cell, tint=tint)
        else:
            k.bx("ply", w, h, d, 0, 0, 0, tint); [k.bx("ply", w + 0.04, 0.09, d + 0.04, 0, v, 0, np.asarray(tint) * 0.75) for v in (0.03, h - 0.12)]
        k.block((0, h / 2, 0), (w, h, d), "wood crate")


def reams(k, x, z, w, d, h, seed, tones=((0.92, 0.88, 0.78), (0.86, 0.78, 0.60), (0.60, 0.72, 0.86), (0.90, 0.62, 0.56)), top="cover2"):
    """Sheets of card on a pallet, in blocks that slid a little."""
    g = np.random.default_rng(seed); y = 0.12; k.bx("ply", w + 0.1, 0.12, d + 0.1, x, 0, z, (0.8, 0.7, 0.6))
    while y < h - 0.05:
        q = min(g.uniform(0.22, 0.42), h - y); c = np.array(tones[int(g.integers(len(tones)))]) * g.uniform(0.82, 1.05); e = g.uniform(-0.05, 0.05, 2); k.T("cloth", mf.box(w * g.uniform(0.93, 1.0), q - 0.012, d * g.uniform(0.93, 1.0)).rotate(y=g.uniform(-3, 3)).move(x + e[0], y, z + e[1]), c); y += q
    k.quad("props", (x, y + 0.012, z), (0, 1, 0), min(w, d) * 0.8, min(w, d) * 0.8, (0.2, 0, 1), k.cells_[top]); k.block((x, h / 2, z), (w, h, d), "wood paper")


def rack(k, w, h, d, cells, tint=(1, 1, 1), both=True, rows=4, solid=True, back=None):
    """Steel shelving with pictures of goods between real boards."""
    for x in (-w / 2, w / 2):
        for z in (-d / 2, d / 2):
            k.T("steel", rod((x, 0, z), (x, h + 0.05, z), 0.04), np.asarray(tint) * 0.8)
    g = h / rows; n = max(1, int(round(w / (1.9 * g))))
    for q in range(rows + 1):
        k.bx("steel", w + 0.02, 0.045, d, 0, q * g if q else 0.06, 0, tint)
    for q in range(rows):
        for i in range(n):
            for sg in ((1, -1) if both else (1,)):
                k.card(cells[(q * n + i) % len(cells)], (-w / 2 + (i + 0.5) * w / n, q * g + 0.05 + (g - 0.06) / 2, sg * (d / 2 - 0.05)), (0, 0, sg), w / n, g - 0.05, off=0.0)
    if solid:
        k.block((0, h / 2, 0), (w, h, d), "metal shelf")


def disc3(k, c, n, r=0.42, cell="disc0", seg=10, tint=(1, 1, 1)):
    """A record you can see from both sides."""
    n, c = unit(np.asarray(n, float)), np.asarray(c, float); k.round_card(cell, c + n * 0.005, n, r, seg, tint); k.round_card(cell, c - n * 0.005, -n, r, seg, tint)


def hotdisc(k, c, n, r=0.42, heat=1.0, seg=10, halo=True):
    """A record straight from the press: yellow in the middle, red at the rim, black when it has cooled."""
    n, c = unit(np.asarray(n, float)), np.asarray(c, float); u = unit(np.cross(n, [0.13, 0.9, 0.31])); v = np.cross(n, u); a = np.arange(seg) * 2 * np.pi / seg; ring = lambda q: c + q * (np.cos(a)[:, None] * u + np.sin(a)[:, None] * v)       # noqa: E731
    P_ = np.concatenate([[c], ring(0.36 * r), ring(r)]); I_ = [(0, 1 + i, 1 + (i + 1) % seg) for i in range(seg)] + [t for i in range(seg) for t in ((1 + i, 1 + seg + i, 1 + seg + (i + 1) % seg), (1 + i, 1 + seg + (i + 1) % seg, 1 + (i + 1) % seg))]
    m = mf.Mesh(P_, np.array(I_), None, np.zeros((len(P_), 2))); h = heat; mid, rim = rgb("#ffd257") * h + rgb("#1a0c0c") * (1 - h), rgb("#ff4a12") * h + rgb("#120a0c") * (1 - h); m.C[:, :3] = np.concatenate([[mid], np.tile(mid * 0.5 + rim * 0.5, (seg, 1)), np.tile(rim, (seg, 1))]); k.B("glow", m)
    if halo and h > 0.3:
        k.halo(c, r * 2.0, "#ff6a1e", 0.30 * h, n)


def rings(k, x, z, bands, y=0.02, seg=24):
    """Flat painted rings on a floor: [(outer radius, color), ...] from the middle out."""
    r0 = 0.0; a = np.arange(seg + 1) * 2 * np.pi / seg
    for r1, c in bands:
        P_ = np.concatenate([np.stack([x + q * np.sin(a), 0 * a + y, z + q * np.cos(a)], 1) for q in (max(r0, 0.001), r1)]); n = seg + 1; m = mf.Mesh(P_, np.array([t for i in range(seg) for t in ((i, n + i, n + i + 1), (i, n + i + 1, i + 1))]), np.tile([0, 1.0, 0], (2 * n, 1)), P_[:, [0, 2]]); k.P(m, c); r0 = r1


def steam(k, p0, p1, r0=0.08, r1=0.55, a=0.20, color="#e8eef0"):
    k.light_beam(p0, p1, r0, r1, color, a, 0.0, 2)


def neon(k, path, color, r=0.022, closed=False, n=(0, 0, 1), a=0.45):
    """A bent glass tube: bright core and a soft skirt of light, in local coordinates."""
    pts = [np.asarray(p, float) for p in path]; pts = pts + pts[:1] if closed else pts; core = np.minimum(rgb(color) * 0.55 + 0.55, 1.0)
    for p, q in zip(pts[:-1], pts[1:]):
        k.glow(rod(p, q, r), core); d = unit(q - p); e = unit(np.cross(d, n)); w = r * 5.0
        for sg in (-1, 1):
            m = mf.Mesh(np.array([p, q, q + e * sg * w, p + e * sg * w]), np.array([(0, 1, 2), (0, 2, 3)]), None, np.zeros((4, 2))); m.C[:, :3] = rgb(color); m.C[:, 3] = [a, a, 0, 0]; k.beams.append(k._in(m))


def poster(k, cell, x, y, z, n, w=0.8, h=None, spin=None, tint=(1, 1, 1)):
    k.card(cell, (x, y, z), n, w, h or w * 1.05, off=0.016, spin=((x * 7 + z * 3) % 7) - 3 if spin is None else spin, tint=tint)


def heap(k, mat, height, x0, x1, z0, z1, step=0.62, tint=(1, 1, 1), name="gravel heap", keep=None):
    """A solid pile from a height function (meters above the floor, 0 and less is nothing)."""
    nx, nz = int(math.ceil((x1 - x0) / step)), int(math.ceil((z1 - z0) / step)); X, Z = np.meshgrid(np.linspace(x0, x1, nx + 1), np.linspace(z0, z1, nz + 1), indexing="ij"); H = height(X, Z); P_ = np.stack([X, np.maximum(H, -0.05), Z], 2).reshape(-1, 3); at = lambda i, j: i * (nz + 1) + j; I_ = []      # noqa: E731
    for i in range(nx):
        for j in range(nz):
            q = [at(i, j), at(i, j + 1), at(i + 1, j + 1), at(i + 1, j)]
            if P_[q, 1].max() > 0.0:
                I_ += [(q[0], q[1], q[2]), (q[0], q[2], q[3])] if abs(P_[q[0], 1] - P_[q[2], 1]) < abs(P_[q[1], 1] - P_[q[3], 1]) else [(q[0], q[1], q[3]), (q[1], q[2], q[3])]
    m = mf.Mesh(P_, np.array(I_), None, P_[:, [0, 2]]); m = m if m.N[:, 1].mean() > 0 else m.flip(); T = m.P[m.I]; n = np.abs(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])) * [1, 0.8, 1]; ax = n.argmax(1)
    ids, inv = np.unique(m.I + ax[:, None] * len(P_), return_inverse=True); v, a = ids % len(P_), ids // len(P_); UV = np.where((a == 0)[:, None], m.P[v][:, [2, 1]], np.where((a == 1)[:, None], m.P[v][:, [0, 2]], m.P[v][:, [0, 1]]))      # seen along its steepest axis, so nothing stretches
    m = mf.Mesh(m.P[v], inv.reshape(-1, 3), m.N[v], UV); m.C[:, :3] = rgb(tint); k.B(mat, m, None, "mesh"); return m


# =============================================================================================== openings and holes
STYLE = {PIT: ("black", (1.7, 1.45, 1.25)), WORKS: ("steel", (0.92, 0.80, 0.66)), DECK: ("wood", (1.05, 0.98, 0.92))}


def dress(k):
    """Frames, glazing, broken edges; the conveyor's slots get warning stripes."""
    for o in k.openings:
        L = o["level"]; k.on(L); st, tn = STYLE[L]
        if o.get("slot"):
            ax, t, y = o["axis"], o["t"] / 2, k.levels[L] + o["sill"]
            for sg in (-1, 1):
                n = (sg, 0, 0) if ax == "x" else (0, 0, sg); at = (lambda v: (o["x"] + sg * t, y + v, o["z"])) if ax == "x" else (lambda v: (o["x"], y + v, o["z"] + sg * t))    # noqa: E731
                k.card("hazard", at(-0.10), n, 2.6, 0.18, off=0.02); k.card("hazard", at(o["h"] + 0.05), n, 2.6, 0.10, off=0.02)
        elif o["kind"] == "arch":
            k.arch_trim(o, st, tn)
        elif o["kind"] == "breach":
            k.breach_dress(o, 6, decals=("crack:0", "crack:1", "soot") if L != DECK else ("lath:0", "lath:1", "crack:0"))
        elif o["kind"] == "door":
            k.frame(o, st, tn)
        else:
            k.frame(o, st, tn); k.panes(o, 4 if o["w"] > 3 else 2, 2 if o["kind"] == "window" else 1, "black", tint=(1.5, 1.3, 1.1))
    for h in k.holes:
        if h["kind"] == "ragged" and h["dress"]:
            k.on(h["level"]); k.hole_dress(h, rebar=h["level"] == WORKS); k.on(h["level"] - 1); k.rubble((h["x"], Y[h["level"] - 1], h["z"]), 6, 0.9, h["seed"], sizes=(0.10, 0.24), mat="concrete")
    for (x, z, rx, rz, L) in ((0.0, 10.0, 0.95, 0.95, WORKS), (5.0, -20.0, 2.5, 2.5, DECK)):      # iron lips round the square holes
        k.on(L); y = Y[L]
        for sg in (-1, 1):
            k.card("hazard", (x + sg * (rx + 0.14), y, z), (0, 1, 0), 2 * rz + 0.5, 0.24, up=(1, 0, 0), off=0.018); k.card("hazard", (x, y, z + sg * (rz + 0.14)), (0, 1, 0), 2 * rx, 0.24, up=(0, 0, 1), off=0.018)
    k.on(PIT); g = np.random.default_rng(4)                                     # the grate that fell in, bent, leaning at the wall
    with k.here(-1.9, 11.9, yaw=180, pitch=-14):
        for i in range(8):
            k.T("steel", rod((-0.9 + i * 0.257, 0, 0), (-0.9 + i * 0.257 + g.uniform(-0.08, 0.08), 1.85, g.uniform(-0.06, 0.06)), 0.022), (0.8, 0.6, 0.5))
        for v in (0.05, 0.9, 1.8):
            k.bx("steel", 1.9, 0.05, 0.05, 0, v, 0, (0.8, 0.6, 0.5))


# =============================================================================================== the press hall
PRESSES = [  # x, z, paint, gap of the mouth, brow angle (+ = angry), eye direction, what it does
    (-3.75, -8.75, (0.88, 0.30, 0.20), 0.62, 16, (0.5, -0.2), ""), (3.75, -8.75, (0.20, 0.52, 0.50), 0.16, -10, (-0.4, 0.3), "steam"), (-3.75, -3.75, (0.86, 0.62, 0.20), 0.30, -16, (0.2, -0.6), "tongue"), (3.75, -3.75, (0.88, 0.30, 0.20), 0.80, 6, (0.0, 0.2), ""),
    (-3.75, 3.75, (0.20, 0.52, 0.50), 0.14, 20, (0.7, 0.0), "steam"), (3.75, 3.75, (0.86, 0.62, 0.20), 0.42, -4, (-0.6, -0.3), "tongue"), (-3.75, 8.75, (0.88, 0.30, 0.20), 0.18, 0, None, "sleep"), (3.75, 8.75, (0.20, 0.52, 0.50), 0.70, 12, (-0.2, 0.5), "steam")]


def press(k, x, z, paint, gap, brow, eye, act):
    """A record press with a face: the platens are its jaws, two pressure gauges its eyes."""
    p = np.asarray(paint, float)                                                # the head (platen, teeth, ram, fire) moves: SpeedPlant.cs
    with k.here(x, z, yaw=90 if x < 0 else 270):
        k.bx("black", 2.36, 0.26, 2.12, 0, 0, 0, (1.5, 1.35, 1.3)); k.bx("white", 2.16, 0.66, 1.92, 0, 0.24, 0, p); k.bx("black", 2.28, 0.10, 2.04, 0, 0.88, 0, (1.7, 1.5, 1.4)); k.card("hazard", (0, 0.40, 0.96), (0, 0, 1), 2.12, 0.20)
        k.T("steel", mf.cylinder(0.84, 0.16, 14).move(0, 0.98, 0.06)); hotdisc(k, (0, 1.155, 0.06), (0, 1, 0), 0.60, 1.0, 12, False)
        for sx in (-0.95, 0.95):
            for sz in (-0.80, 0.74):
                k.T("steel", mf.cylinder(0.085, 1.95, 6, False).move(sx, 0.92, sz), (1.25, 1.2, 1.15))
        k.bx("white", 2.36, 0.96, 1.98, 0, 2.78, 0, p); k.bx("black", 2.52, 0.12, 2.14, 0, 3.72, 0, (1.7, 1.5, 1.4)); k.bx("black", 2.44, 0.10, 2.06, 0, 2.72, 0, (1.7, 1.5, 1.4))
        k.T("steel", mf.lathe([(0.40, 0.0), (0.40, 0.34), (0.30, 0.42), (0.30, 0.62)], 10).move(0, 3.84, 0)); k.T("brass", mf.torus(0.41, 0.045, 10, 3).move(0, 3.98, 0))
        for i in range(6):                                                      # the lower teeth; the upper ones come down between them
            tx = -0.78 + i * 0.26; tz = 0.06 + 0.86 * math.sqrt(max(0.0, 1 - (tx / 1.05) ** 2)); k.T("white", mf.box(0.13, 0.12 if gap > 0.2 else 0.07, 0.07).move(tx + 0.13, 1.12, tz - 0.02), (1.15, 1.1, 0.95))
        for e in (-1, 1):                                                       # eyes
            c = np.array([e * 0.54, 3.24, 1.00]); k.T("brass", mf.torus(0.31, 0.055, 12, 4).rotate(x=90).move(*c)); k.P(mf.disc(0.29, 12).rotate(x=90).move(*(c + [0, 0, 0.01])), p * 0.5) if eye is None else k.glow(mf.disc(0.29, 12).rotate(x=90).move(*(c + [0, 0, 0.01])), "#ffe3a0", 1.0)
            if eye is None:
                k.bx("black", 0.56, 0.06, 0.05, c[0], c[1] - 0.05, c[2] + 0.03, (1.4, 1.2, 1.1)); [k.T("black", rod(c + [v, -0.04, 0.04], c + [v * 1.35, -0.17, 0.07], 0.012)) for v in (-0.16, 0.0, 0.16)]
            else:
                q = c + [eye[0] * 0.12, eye[1] * 0.12, 0.022]; k.glow(mf.disc(0.150, 10).rotate(x=90).move(*q), "#e2571e", 1.0); k.glow(mf.disc(0.075, 8).rotate(x=90).move(*(q + [0, 0, 0.012])), "#0c0708", 1.0); k.bx("black", 0.70, 0.13, 0.12, c[0], c[1] + 0.27, c[2] + 0.05, (1.5, 1.2, 1.1), rz=e * brow)
            pipe(k, [(e * 1.05, 3.5, -0.62), (e * 1.42, 2.9, -0.55), (e * 1.40, 1.7, -0.50), (e * 1.10, 0.75, -0.62)], 0.06, (0.30, 0.10, 0.09) if e > 0 else (0.13, 0.13, 0.15), 5, "white")
        k.bx("steel", 0.34, 0.50, 0.16, 1.16, 1.85, 0.86, (0.8, 0.8, 0.8)); [k.glow(octa((1.09 + 0.14 * i, 2.22, 0.955), 0.030), c, 1.2) for i, c in enumerate(("#ff3a24", "#6dff7a"))]
        if act == "tongue":
            hotdisc(k, (0.0, 1.20, 0.98), (0, 1, 0.24), 0.40, 0.95, 12)
        if act == "sleep":
            for i in range(3):
                neon(k, [(0.9 + i * 0.34, 4.0 + i * 0.36, 0.9), (1.10 + i * 0.36, 4.0 + i * 0.36, 0.9), (0.9 + i * 0.34, 3.80 + i * 0.35, 0.9), (1.10 + i * 0.36, 3.80 + i * 0.35, 0.9)], "#7fd8ff", 0.014)
        k.block((0, 1.95, 0), (2.40, 3.90, 2.06), "metal press"); k.lamp((0, 1.16 + gap / 2, 1.45), HOT, 5.0 + 7.0 * gap, 6.8)


def corners(P_, r=0.75, n=4):
    """A closed polyline with round corners."""
    out = []; m = len(P_)
    for i in range(m):
        a, b, c = P_[i - 1], P_[i], P_[(i + 1) % m]; da, dc = unit(a - b), unit(c - b)
        if float(da @ dc) < -0.98:
            out.append(b); continue
        p, q = b + da * min(r, np.linalg.norm(a - b) * 0.45), b + dc * min(r, np.linalg.norm(c - b) * 0.45); out += [p * (1 - t) ** 2 + 2 * b * t * (1 - t) + q * t ** 2 for t in np.linspace(0, 1, n + 1)]
    return np.array(out)


RAIL = np.array([(-7.2, 4.25, 8.15), (-10.0, 4.25, 8.15), (-16.85, 4.25, 8.15), (-16.85, 4.25, 20.65), (21.85, 4.25, 20.65), (21.85, 4.25, -23.9), (13.9, 4.25, -23.9), (13.9, 4.25, -19.35), (-16.85, 4.25, -19.35), (-16.85, 4.25, 0.65), (-7.4, 4.25, 0.65), (6.25, 8.0, 0.65), (6.25, 8.0, -8.75), (-6.25, 8.0, -8.75), (-6.25, 4.25, 6.4), (-6.25, 4.25, 8.15)])


def conveyor(k):
    """The endless rail and what it hangs on. The records themselves travel: plant_motion() tells the game where and in what state."""
    k.on(None); at = 0.0; hang = 0.0
    for a, b in rail_pieces():
        L = float(np.linalg.norm(b - a)); d = (b - a) / L; m = max(1, int(L / 9.0))
        for q in range(m):
            k.T("black", mf.beam(tuple(a + (b - a) * q / m), tuple(a + (b - a) * (q + 1) / m), 0.07, 0.13), (1.8, 1.6, 1.4))
        while hang < at + L:
            p = a + d * (hang - at); top = 9.45 if max(a[1], b[1]) > 4.3 and abs(p[0]) < 7.45 else 4.45; k.T("steel", rod(p, (p[0], top, p[2]), 0.02), (0.9, 0.8, 0.7)); hang += 3.2
        at += L


# =============================================================================================== what moves (SpeedPlant.cs)
SPACING, DROP = 1.16, 0.57                          # meters between two records; a record's middle below the rail
BEATS = (0, 4, 5, 1, 2, 6, 7, 3)                    # which beat of the bar each press closes on: the blow zigzags down the hall and back
OPEN = lambda gap, act: 0.32 if act == "sleep" else 0.50 + 0.45 * gap                                                     # noqa: E731
RUNTIME_TRIS = 5516 + 8 * 190                       # drawn by the game instead of the bake (records, their hooks and halos; heads): kept out of the map's budget


def rail_pieces():
    P_ = corners(RAIL); n = len(P_); return [(P_[i], P_[(i + 1) % n]) for i in range(n) if np.linalg.norm(P_[(i + 1) % n] - P_[i]) > 0.02]


def plant_motion(k, bake=None):
    """gameplay.json `plantMotion`. Flat numbers only, because JsonUtility reads no lists of lists. Distances run along the rail from its first
    point, in meters. A record's looks depend on where it is, not on which one it is: it leaves the presses glowing, cools to black over
    `cool`, hangs as a bare metal stamper through the plating room, gets a label, and wears a sleeve until it comes back to the hall."""
    seg = rail_pieces(); Ls = np.array([np.linalg.norm(b - a) for a, b in seg]); S0 = np.concatenate([[0], np.cumsum(Ls)]); total = float(S0[-1]); count = int(total / SPACING)
    def at(t):
        i = min(int(np.searchsorted(S0, t % total, "right")) - 1, len(seg) - 1); a, b = seg[i]; return a + (b - a) * ((t % total) - S0[i]) / Ls[i]
    T_ = np.arange(0, total, 0.05); W = np.array([at(t) for t in T_]); x, y, z = W.T; late = T_ > total / 2
    first = lambda m: round(float(T_[np.flatnonzero(m)[0]]), 2)                                                          # noqa: E731
    hot = first(late & (y > 7.9) & (z < 0.2)); back = first(late & (y > 6.9)); dress_ = first(late & (z < -19.0) & (x < -12.6)); label_ = first(late & (z < -19.0) & (z > -19.6) & (x < 12.4)); metal = (T_ < total / 2) & (z > 20.0) & (x > -14.9) & (x < -2.6)
    out = dict(rail=[round(float(v), 3) for p in corners(RAIL) for v in p], records=count, radius=0.42, drop=DROP, beat=0.6, bar=8, hot=hot, cool=[4.0, 24.0], metal=[first(metal), round(float(T_[np.flatnonzero(metal)[-1]]), 2)], label=label_, sleeve=[dress_, back])
    out["covers"] = [round(float(v), 5) for q in range(8) for v in k.cells_["cover%d" % q]]; out["steel"], out["paint"] = [list(k.bands[q]) for q in ("steel", "white")]; out["presses"] = []
    for (px, pz, paint, gap, brow, eye, act), bt in zip(PRESSES, BEATS):
        out["presses"].append(dict(x=px, z=pz, yaw=90 if px < 0 else 270, floor=1.16, open=round(OPEN(gap, act), 3), shut=0.15 if act != "sleep" else 0.17, beat=bt, act=act, tint=[float(v) for v in paint]))
    if bake is None:
        return out
    # the light where the moving things are, baked like the rest of the map: one color per direction, as two hex digits (value / 200)
    def lit(P, N):
        P, N = np.asarray(P, float), np.asarray(N, float); return k.grade(k.gain[0] * bake.direct(P, N) + k.gain[1] * bake.gather(P, N, 64, 1) + k.floor_light)
    code = lambda E: "".join("%02x" % int(v) for v in np.clip(np.round(E * 200), 0, 255).reshape(-1))                    # noqa: E731
    n = int(round(total / 1.6)); side = np.array([(1, 0, 0), (-1, 0, 0), (0, 0, 1), (0, 0, -1)], float); C = np.array([at((i + 0.5) * total / n) for i in range(n)]) - [0, DROP, 0]
    out["light"] = code(lit(np.repeat(C, 4, 0), np.tile(side, (n, 1)))); axes = np.array([(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)], float)
    for row in out["presses"]:                                               # six faces of the head, three places on each, half open
        c = np.array([row["x"], row["floor"] + 0.55 * row["open"] + 0.20, row["z"]]); half = np.array([0.90, 0.24, 1.08]); P, N = [], []
        for a in axes:
            u = np.roll(np.abs(a), 1) if abs(a[1]) < 0.5 else np.array([0, 0, 1.0]); u = np.array([0, 0, 1.0]) if abs(a[0]) > 0.5 else np.array([1.0, 0, 0]) if abs(a[2]) > 0.5 else u
            for e in (-0.6, 0.0, 0.6):
                P.append(c + a * half + u * half * e); N.append(a)
        row["light"] = code(lit(P, N).reshape(6, 3, 3).mean(1))
    print("  plant: %d records on %.1f m, glowing from %.1f m, metal %s, labels from %.1f, sleeves %s; light at %d places" % (count, total, hot, out["metal"], label_, out["sleeve"], n)); return out


class LitPlant(rk.Bake):
    """The kit's light bake, asked once more for the light on the things that move."""
    def solve(self):
        super().solve(); MOTION["plantMotion"] = plant_motion(self.kit, self)


MOTION = dict(plantMotion=None); rk.Bake = LitPlant


def build_hall(k):
    lit("hall", "ring1", "booth"); k.on(None); R = k.balustrade
    for q in PRESSES:
        press(k, *q)
    k.on(WORKS)
    with k.here():
        rings(k, 0, 0, [(0.16, (0.75, 0.72, 0.66)), (0.80, (0.88, 0.24, 0.14)), (0.90, (0.92, 0.80, 0.55)), (1.35, (0.10, 0.10, 0.115)), (1.42, (0.24, 0.24, 0.27)), (1.80, (0.10, 0.10, 0.115)), (1.87, (0.24, 0.24, 0.27)), (2.35, (0.10, 0.10, 0.115))])
        for x in (-2.36, 2.36):
            for z in (-6.25, 6.25):
                k.card("hazard", (x, 0, z), (0, 1, 0), 7.3, 0.18, up=(1, 0, 0), off=0.018)
        for x, z, c, v in ((-8.9, -10.9, "vinylbits:0", 1.8), (8.8, 2.8, "vinylbits:1", 1.7), (0.6, -5.8, "vinylbits:0", 1.5), (-8.6, 9.7, "soot", 1.6)):
            k.decal((x, 0, z), (0, 1, 0), v, c, (0, 0, 1))
        with k.here(-9.42, -3.65, yaw=90):                                       # finished records by the gate
            k.bx("ply", 1.2, 0.62, 0.62, 0, 0, 0, (0.9, 0.8, 0.7)); k.card("spines", (0, 0.36, 0.31), (0, 0, 1), 1.1, 0.42); k.block((0, 0.31, 0), (1.2, 0.62, 0.62), "wood crate"); goods(k, 0, 0.70, 0)
        with k.here(-6.55, -6.2, yaw=0):                                         # fuse boards under the stair
            k.bx("steel", 2.9, 2.05, 0.34, 0, 0, 0, (0.75, 0.85, 0.8)); [k.card(("breaker", "gauges", "breaker")[i], (-0.95 + 0.95 * i, 1.05, sg * 0.17), (0, 0, sg), 0.86, 1.7 if i != 1 else 0.86) for i in range(3) for sg in (-1, 1)]; k.block((0, 1.02, 0), (2.9, 2.05, 0.34), "metal panel"); [k.glow(octa((-0.3 + 0.2 * i, 0.42, 0.19), 0.03), c, 1.2) for i, c in enumerate(("#ff3a24", "#ffcf3a", "#6dff7a", "#6dff7a"))]
        with k.here(9.4, 5.6, yaw=270):
            k.bx("steel", 1.7, 1.9, 0.5, 0, 0, 0, (0.75, 0.85, 0.8)); [k.card("breaker", (q, 0.98, 0.25), (0, 0, 1), 0.78, 1.70) for q in (-0.42, 0.42)]; k.block((0, 0.95, 0), (1.7, 1.9, 0.5), "metal panel"); k.halo((0.3, 0.9, 0.4), 0.8, "#8fd8ff", 0.16); [k.T("glow", rod((0, 0, 0), (0, 0.01, 0), 0.001)) for _ in ()]
        with k.here(9.3, -5.4, yaw=270):
            k.table(1.5, 0.7, 0.8, "steel"); disc3(k, (-0.35, 0.86, 0.02), (0, 1, 0.05), 0.24, "disc0"); [k.T("black", mf.cylinder(0.24, 0.10 + 0.05 * i, 10).move(0.35, 0.80, 0.0)) for i in (1,)]; goods(k, 0.0, 0.86, 0.1)
        for x, z, n in ((-9.9, -11.1, (1, 0, 0)), (9.9, 3.4, (-1, 0, 0))):
            poster(k, "bolt" if x < 0 else "eyeposter", x + 0.03 * n[0], 2.0, z, n, 1.1)
    care(k, 0.0, -11.3); care(k, 0.0, 6.9)
    # stairs' feet, trusses, lamps
    k.on(None)
    for z in (-10.0, -5.0, 5.2, 10.0):
        k.T("black", mf.beam((-9.9, 8.75, z), (9.9, 8.75, z), 0.16, 0.16), (1.8, 1.3, 1.1)); k.T("black", mf.beam((-9.9, 9.42, z), (9.9, 9.42, z), 0.14, 0.12), (1.8, 1.3, 1.1))
        for i in range(8):
            a = -9.9 + i * 2.475; k.T("black", rod((a, 8.75 if i % 2 else 9.42, z), (a + 2.475, 9.42 if i % 2 else 8.75, z), 0.055), (1.8, 1.3, 1.1))
    for x, z in ((-3.4, -5.4), (3.4, -5.4), (-3.6, 3.2), (3.6, 3.2)):
        bay(k, x, z, LAMP, 21.0, 13.5, 7.35, 9.45, 0.62, (0.55, 1.05, 0.95), 70.0); k.light_beam((x, 7.3, z), (x, 3.2, z), 0.45, 1.7, LAMP, 0.07)
    for x, z, n in ((-9.88, -8.0, (1, 0, 0)), (-9.88, 8.6, (1, 0, 0)), (9.88, -11.0, (-1, 0, 0)), (9.88, 3.7, (-1, 0, 0)), (-3.4, -12.38, (0, 0, 1)), (3.0, -12.38, (0, 0, 1))):
        k.sconce((x, 7.45, z), n, LAMP, 4.6, 6.5)
    for x, z, n in ((-9.88, -11.4, (1, 0, 0)), (9.88, 11.6, (-1, 0, 0)), (6.3, 12.38, (0, 0, -1)), (-9.88, 11.0, (1, 0, 0)), (9.88, -4.4, (-1, 0, 0))):
        k.sconce((x, 2.75, z), n, LAMP, 4.2, 6.5)
    # rails of the catwalk, with places to jump
    k.on(DECK); y = 5.0
    for a, b in (((-7.45, -9.9), (-7.45, -4.6)), ((-7.45, -2.4), (-7.45, 1.4)), ((-7.45, 4.0), (-7.45, 9.9)), ((7.45, -9.9), (7.45, -7.6)), ((7.45, -5.0), (7.45, -1.2)), ((7.45, 1.2), (7.45, 4.8)), ((-4.9, -9.95), (-1.5, -9.95)), ((1.5, -9.95), (7.4, -9.95)), ((-7.4, 9.95), (-2.6, 9.95)), ((2.6, 9.95), (4.9, 9.95))):
        R((a[0], y, a[1]), (b[0], y, b[1]), style="black", infill="bars", post=1.9, tint=(2.2, 1.1, 0.5))
    k.on(DECK)
    with k.here():
        for x, z, v, sp in ((-9.86, -5.9, 1.1, 0), (9.86, -9.9, 1.2, 0)):
            poster(k, "handposter" if x < 0 else "cover0", x, 1.75, z, (1 if x < 0 else -1, 0, 0), v)
        k.decal((-9.88, 1.9, 6.6), (1, 0, 0), 1.6, "crown", tint=rgb("#ff5a9a")); k.decal((9.88, 1.7, -1.8), (-1, 0, 0), 1.5, "catmark", tint=rgb("#58ffd0")); k.decal((-8.8, 0, -11.2), (0, 1, 0), 1.5, "vinylbits:1", (0, 0, 1))
        with k.here(-9.3, -9.6, yaw=90):
            crate(k, 0.9, 0.6, 0.7, 0, 0, 6); goods(k, 0, 0.68, 0)
    k.on(None)
    with k.here(0.35, -6.4, y=7.05):                                             # the first pressing: a record as big as a door, with a neon rim
        for sg in (-1, 1):
            k.round_card("disc0", (0, 0, 0.07 * sg), (0, 0, sg), 2.05, 28, (1.25, 1.2, 1.2)); a = np.arange(21) * 2 * np.pi / 20; neon(k, [(2.13 * math.cos(t), 2.13 * math.sin(t), 0.04 * sg) for t in a[:-1]], HOT, 0.030, True)
        k.T("black", mf.lathe([(2.06, -0.07), (2.10, 0.0), (2.06, 0.07)], 28, cap_ends=False).rotate(x=90), (1.4, 1.2, 1.2)); k.rods("steel", [((e * 1.2, 1.7, 0), (e * 1.2, 2.40, 0)) for e in (-1, 1)], 0.03); k.block((0, 0, 0), (3.9, 2.9, 0.2), "wood record"); k.lamp((0, 0.2, -1.4), HOT, 6.0, 6.0); k.lamp((0, 0.2, 1.4), HOT, 6.0, 6.0)
    booth(k); conveyor(k)


def booth(k):
    """The control booth on stilts: whoever runs the hall sees everything from here."""
    k.on(WORKS)
    with k.here():
        for x in (-2.32, 2.32):
            for z in (5.2, 9.72):
                k.bx("steel", 0.26, 4.5, 0.26, x, 0, z, (0.95, 0.62, 0.42), "box")
            k.rods("steel", [((x, 0.4, 5.2), (x, 4.2, 9.7)), ((x, 4.2, 5.2), (x, 0.4, 9.7))], 0.035, (0.95, 0.62, 0.42)) if x < 0 else None
        k.lamp((0, 3.9, 7.4), "#ffd08a", 6.0, 7.0)
        k.glow(mf.cylinder(0.16, 0.06, 8).move(0, 4.40, 7.4), "#ffe0a8", 1.1); k.halo((0, 4.3, 7.4), 0.7, "#ffd08a", 0.3)
    k.on(DECK); red = (0.86, 0.34, 0.20)
    with k.here():
        for x0, z0, x1, z1 in ((-2.42, 5.08, 2.42, 5.08), (-2.42, 5.08, -2.42, 9.9), (2.42, 5.08, 2.42, 9.9)):
            w, d = max(abs(x1 - x0), 0.09), max(abs(z1 - z0), 0.09); cx, cz = (x0 + x1) / 2, (z0 + z1) / 2; k.bx("white", w, 0.98, d, cx, 0, cz, red); k.bx("steel", w + 0.10, 0.07, d + 0.10, cx, 0.98, cz); k.block((cx, 0.52, cz), (w, 1.05, d), "metal booth")
            n = (0, 0, 1) if w > d else (1, 0, 0); k.glass((cx, 1.72, cz), n, max(w, d) - 0.2, 1.36, (0.75, 0.9, 0.85), 0.07)
            for t in (0.0, 0.333, 0.667):
                k.bx("steel", 0.08, 2.75, 0.08, x0 + (x1 - x0) * t, 0, z0 + (z1 - z0) * t, (0.95, 0.8, 0.7))
        k.bx("steel", 0.08, 2.75, 0.08, 2.42, 0, 5.08, (0.95, 0.8, 0.7)); k.bx("steel", 0.08, 2.75, 0.08, 2.42, 0, 9.9, (0.95, 0.8, 0.7)); k.bx("steel", 0.08, 2.75, 0.08, -2.42, 0, 9.9, (0.95, 0.8, 0.7))
        k.bx("white", 5.3, 0.14, 5.3, 0, 2.72, 7.5, red); k.bx("black", 5.44, 0.08, 5.44, 0, 2.86, 7.5, (1.6, 1.3, 1.1)); k.block((0, 2.8, 7.5), (5.3, 0.22, 5.3), "metal roof")
        with k.here(0, 5.62, yaw=0):                                             # the desk
            k.bx("black", 3.9, 0.74, 0.55, 0, 0, 0, (1.5, 1.4, 1.4)); m = k.fit(mf.box(3.9, 0.10, 0.80), "console"); k.B("props", m.rotate(x=16).move(0, 0.80, 0.03)); k.block((0, 0.45, 0.0), (3.9, 0.9, 0.7), "metal desk")
            for x, c, w in ((-1.45, "scope", 0.60), (-0.72, "vu:0", 0.74), (0.72, "vu:1", 0.74), (1.45, "eyeshow", 0.60)):
                k.bx("black", w + 0.08, w * (1 if c in ("scope", "eyeshow") else 0.5) + 0.08, 0.16, x, 0.98, -0.20, (1.5, 1.4, 1.4)); k.card(c, (x, 1.02 + (w if c in ("scope", "eyeshow") else w * 0.5) / 2, -0.115), (0, 0, 1), w, w if c in ("scope", "eyeshow") else w * 0.5, mat="screen")
        for z in (6.6, 8.8):
            k.glow(mf.box(1.5, 0.05, 0.12).move(0, 2.64, z), "#ffe2b0", 1.15); k.halo((0, 2.60, z), 0.9, "#ffd08a", 0.22, (0, 1, 0.2)); k.lamp((0, 2.45, z), "#ffd08a", 7.5, 7.5)
        with k.here(-1.85, 7.0, yaw=160):
            k.stool(0.50); k.bones("sit", "shades", ((-0.30, 0.90, 0.36), (0.32, 1.30, 0.20)), (15, 6), "#ff7a3a", coat=(0.16, 0.26, 0.42))
        goods(k, 0.0, 0.98, 5.75); neon(k, [(-2.6, 2.98, 4.80), (2.6, 2.98, 4.80)], "#ff5a24", 0.03)


# =============================================================================================== the works, room by room
def horn(k, c, d, L=0.9, r=0.42, tint=(1, 1, 1), seg=10):
    """A gramophone horn that opens along d."""
    m = mf.lathe([(0.03, 0.0), (0.06, 0.45 * L), (0.16, 0.74 * L), (r, L)], seg, cap_ends=False); M = frame(np.asarray(c, float), unit(np.asarray(d, float)), (0, 1, 0)) @ rot_x(90); k.B("cloth", m.transform(M), np.asarray((0.88, 0.62, 0.24)) * np.asarray(tint)); k.P(mf.disc(r * 0.62, seg).move(0, L * 0.80, 0).transform(M), (0.07, 0.05, 0.05)); k.T("brass", mf.torus(r, 0.022, seg, 3).move(0, L, 0).transform(M))


def echo(k):
    k.on(WORKS); lit("echo"); mint = LIGHT["echo"]; g = np.random.default_rng(3)
    with k.here():
        R_ = [(3.55, 5.0, 0.62), (1.95, 5.1, 0.55), (2.7, 6.25, 0.80), (1.2, 6.3, 0.46), (3.75, 6.6, 0.36), (1.55, 7.55, 0.66), (3.35, 7.7, 0.70), (2.45, 8.75, 0.52), (1.15, 8.8, 0.42), (3.6, 9.15, 0.50), (1.9, 9.8, 0.46), (3.0, 10.0, 0.36)]
        for i, (y, z, r) in enumerate(R_):                                      # a wall of horns, all turned to the microphone
            horn(k, (-24.7, y, z), np.array([-17.6, 1.75, 7.5]) - [-24.7, y, z], 0.55 + r * 0.9, r, (1, 1, 1) if i % 3 else (0.62, 1.05, 1.0))
        k.block((-24.45, 2.2, 7.5), (0.9, 4.4, 5.0), "metal horns")
        rings(k, -17.5, 7.5, [(1.0, (0.60, 0.16, 0.14)), (1.12, (0.92, 0.80, 0.52)), (1.7, (0.16, 0.34, 0.32)), (1.8, (0.92, 0.80, 0.52))])
        with k.here(-17.5, 7.5, yaw=270):                                        # the one microphone
            k.T("steel", mf.lathe([(0.34, 0.0), (0.30, 0.06), (0.05, 0.12)], 12)); k.T("steel", rod((0, 0.1, 0), (0, 1.45, 0), 0.03), (1.3, 1.3, 1.3)); k.T("steel", mf.torus(0.27, 0.025, 14, 4).rotate(x=90).move(0, 1.78, 0), (1.4, 1.3, 1.1)); k.T("steel", mf.sphere(0.5, 10, 6).scale(0.27, 0.40, 0.22).move(0, 1.78, 0), (1.5, 1.45, 1.4)); [k.T("brass", mf.torus(0.128, 0.012, 10, 3).move(0, 1.78 + v, 0)) for v in (-0.05, 0.05)]; [k.T("black", rod((0.27 * math.cos(a), 1.78 + 0.27 * math.sin(a), 0), (0.12 * math.cos(a), 1.78 + 0.16 * math.sin(a), 0), 0.008)) for a in (0.6, 2.54, 3.74, 5.68)]; k.glow(octa((0, 1.53, 0.12), 0.022), "#ff3a2a", 1.3)
        for x, z, yw in ((-13.75, 8.75, 20), (-21.25, 11.0, 100)):               # curved baffles
            with k.here(x, z, yaw=yw):
                m = mf.lathe([(1.2, 0.0), (1.2, 2.45)], 8, arc=110, cap_ends=False).move(0, 0, -0.75); m.UV = m.UV[:, ::-1] * [1.0, 1.6]; k.B("roof", m, (0.62, 1.25, 1.10)); [k.T("brass", mf.lathe([(1.225, v), (1.225, v + 0.09)], 8, arc=110, cap_ends=False).move(0, 0, -0.75)) for v in (0.30, 1.30, 2.05)]; m = mf.lathe([(1.17, 0.0), (1.17, 2.45)], 8, arc=110, cap_ends=False).move(0, 0, -0.75).flip(); k.B("roof", m, (0.42, 0.80, 0.72)); k.T("wood", mf.lathe([(1.24, 0.0), (1.24, 0.12)], 8, arc=110, cap_ends=False).move(0, 2.45, -0.75), (0.8, 0.8, 0.8)); k.block((0.25, 1.23, 0.0), (1.5, 2.45, 0.5), "wood baffle")
        with k.here(-10.6, 11.6, yaw=225):
            k.amp(1.1, 1.1, cell="amp4", head=True); goods(k, 0.0, 1.50, 0.0)
        k.lamp((-23.0, 0.9, 7.5), mint, 9.0, 8.0); k.lamp((-13.0, 3.6, 5.0), mint, 7.0, 8.5); k.pendant((-17.5, 3.35, 7.5), 4.45, "#ffe9c4", 10.0, 7.5, 0.24, "brass", half=42.0); k.light_beam((-17.5, 3.3, 7.5), (-17.5, 0.3, 7.5), 0.2, 1.25, "#ffe9c4", 0.16)
        k.sconce((-11.2, 2.7, 12.37), (0, 0, -1), mint, 5.0, 7.0); k.sconce((-18.0, 2.7, 2.63), (0, 0, 1), mint, 5.0, 7.0); poster(k, "cover5", -16.6, 1.9, 2.64, (0, 0, 1), 1.0); k.decal((-21.0, 2.6, 12.36), (0, 0, -1), 1.8, "damp")
    care(k, -21.3, 6.2)


def tape_machine(k, tint=(1, 1, 1), glowc="#ffcf7a"):
    k.bx("black", 0.86, 1.78, 0.58, 0, 0, 0, np.asarray(tint) * 1.6); k.bx("steel", 0.80, 0.86, 0.03, 0, 0.86, 0.29, (0.8, 0.8, 0.82)); [k.round_card("reel", (e * 0.20, 1.40, 0.33), (0, 0, 1), 0.185, 12) for e in (-1, 1)]; k.card("vu:0", (0, 1.02, 0.315), (0, 0, 1), 0.60, 0.22, mat="screen"); k.card("console", (0, 0.62, 0.30), (0, 0, 1), 0.78, 0.34); k.halo((0, 1.05, 0.5), 0.5, glowc, 0.16); k.block((0, 0.9, 0), (0.86, 1.8, 0.58), "metal machine")


def cutting(k):
    k.on(WORKS); lit("cutting"); c = LIGHT["cutting"]
    with k.here():
        with k.here(-21.25, 18.75, yaw=90):                                      # the lathe
            k.bx("wood", 2.6, 0.78, 1.25, 0, 0, 0, (0.75, 0.55, 0.45)); k.bx("steel", 2.7, 0.08, 1.35, 0, 0.78, 0, (0.9, 0.95, 0.9)); k.T("steel", mf.cylinder(0.56, 0.10, 18).move(-0.45, 0.86, 0.02), (1.3, 1.3, 1.3)); k.round_card("disc3", (-0.45, 0.97, 0.02), (0, 1, 0), 0.52, 18, (1.6, 1.6, 1.7)); k.T("steel", mf.beam((-1.2, 1.28, 0.02), (1.15, 1.28, 0.02), 0.09, 0.09)); [k.bx("steel", 0.14, 0.5, 0.2, x, 0.86, 0.02) for x in (-1.2, 1.15)]; k.bx("black", 0.30, 0.34, 0.34, -0.18, 1.08, 0.02, (1.6, 1.4, 1.3)); k.T("brass", mf.cone(0.05, 0.12, 6).rotate(x=180).move(-0.24, 1.09, 0.06)); k.T("steel", mf.tube([(-0.18, 1.42, 0.02), (-0.1, 1.9, -0.2), (0.6, 1.8, -0.5)], 0.035, 5, False)); k.bx("black", 0.62, 0.42, 0.30, 0.78, 0.86, -0.30, (1.5, 1.4, 1.4)); k.card("scope", (0.78, 1.08, -0.14), (0, 0, 1), 0.40, 0.34, mat="screen")
            k.block((0, 0.43, 0), (2.6, 0.86, 1.25), "wood lathe"); k.block((-0.1, 1.1, -0.1), (1.3, 0.5, 0.7), "metal lathe"); k.pendant((-0.40, 2.45, 0.05), 4.45, "#ffe0a0", 15.0, 8.5, 0.34, "brass", half=62.0); k.light_beam((-0.40, 2.4, 0.05), (-0.40, 1.0, 0.05), 0.26, 0.85, "#ffe0a0", 0.22); goods(k, 1.05, 0.94, 0.40)
            with k.here(-0.55, -1.12, yaw=0):
                k.stool(0.50); k.bones("sit", "shades", ((-0.18, 1.02, 0.52), (0.30, 1.05, 0.50)), (0, 26), "#ffd36a", coat=(0.78, 0.74, 0.66))
        for i in range(4):
            with k.here(-24.55, 14.2 + i * 1.02, yaw=90):
                tape_machine(k) if i in (1, 2) else k.amp(0.95, 1.15, cell="amp4")
        with k.here(-23.4, 24.4, yaw=180):
            k.bx("black", 2.5, 0.72, 0.8, 0, 0, 0, (1.5, 1.4, 1.4)); m = k.fit(mf.box(2.5, 0.10, 0.95), "console"); k.B("props", m.rotate(x=14).move(0, 0.78, 0)); k.block((0, 0.45, 0), (2.5, 0.9, 0.85), "metal desk"); k.card("vu:1", (0, 1.35, -0.38), (0, 0, 1), 1.3, 0.42, mat="screen"); goods(k, 0.2, 1.0, 0.1)
        for x, z, yw in ((-18.75, 21.25, 40), (-17.5, 17.0, 90)):                # foam screens
            with k.here(x, z, yaw=yw):
                m = mf.box(1.9, 2.2, 0.20).move(0, 0.10, 0); k.B("foam", m, (1.5, 1.35, 1.25)); k.bx("wood", 2.0, 0.10, 0.5, 0, 0, 0); k.block((0, 1.15, 0), (1.9, 2.3, 0.24), "cloth screen")
        with k.here(-16.0, 23.6, yaw=200):
            k.shelf(1.7, 2.2, 0.36, cell="spines"); 
        k.on(WORKS)
    with k.here():
        k.T("steel", mf.torus(0.13, 0.02, 8, 3).move(-18.75, 3.1, 12.80)); k.bulb((-18.75, 3.12, 12.82), "#ff2a1a", 2.4, 4.0, 0.09, 0.6, 0.4)
        k.lamp((-19.5, 3.4, 22.6), c, 12.0, 9.0); k.lamp((-17.3, 3.2, 15.0), c, 13.0, 9.0); k.lamp((-23.2, 3.2, 14.6), "#ffc27a", 9.0, 8.0); k.sconce((-15.15, 2.6, 22.2), (-1, 0, 0), "#ffb46a", 9.0, 7.5); k.sconce((-24.87, 2.9, 20.9), (1, 0, 0), "#ffb46a", 8.0, 7.0); k.sconce((-16.2, 2.6, 12.65), (0, 0, 1), "#ffb46a", 8.0, 7.0)
        k.quad("props", (-17.6, 0.02, 17.7), (0, 1, 0), 2.6, 2.6, (0.2, 0, 1), k.cells_["rug"])
    care(k, -16.6, 21.2)


def vat(k, w, l, h=1.02, stampers=3, seed=0):
    """A lead-lined bath, lit from below, with stampers on a dipping frame."""
    g = np.random.default_rng(seed); k.bx("white", w, 0.10, l, 0, 0, 0, (0.45, 0.50, 0.42))
    for x, z, a, b in ((-w / 2 + 0.05, 0, 0.10, l), (w / 2 - 0.05, 0, 0.10, l), (0, -l / 2 + 0.05, w - 0.2, 0.10), (0, l / 2 - 0.05, w - 0.2, 0.10)):
        k.bx("white", a, h, b, x, 0, z, (0.52, 0.66, 0.50))
    k.card("bath", (0, h - 0.10, 0), (0, 1, 0), w - 0.2, l - 0.2, up=(0, 0, 1), mat="screen"); [k.bx("steel", w + 0.08, 0.07, 0.12, 0, h * v, z, (0.8, 0.8, 0.7)) for v in (0.35,) for z in (-l / 2, l / 2)]
    for _ in range(9):
        q = g.uniform(0.04, 0.10); k.glow(octa((g.uniform(-0.36, 0.36) * w, h - 0.08 + q * 0.4, g.uniform(-0.38, 0.38) * l), q), "#c9ff7a", 1.0)
    for e in (-1, 1):
        k.T("steel", rod((0, 0.4, e * (l / 2 + 0.03)), (0, 2.35, e * (l / 2 + 0.03)), 0.045), (0.95, 0.8, 0.6))
    k.T("brass", rod((0, 2.33, -l / 2 - 0.1), (0, 2.33, l / 2 + 0.1), 0.05))
    for i in range(stampers):
        z = (i + 0.5) / stampers * (l - 0.5) - (l - 0.5) / 2; y = 1.26 + 0.22 * ((i * 7 + seed) % 3); k.T("steel", rod((0, 2.33, z), (0, y + 0.36, z), 0.012)); disc3(k, (0, y, z), (0.25, 0, 1), 0.36, "stamper", 12, (1.1, 1.15, 1.1)); [k.glow(octa((g.uniform(-0.2, 0.2), y - 0.36 - q * 0.08, z), 0.018), "#a6ff5a", 1.1) for q in range(2)]
    for e in (-1, 1):
        steam(k, (e * w * 0.2, h, e * l * 0.2), (e * w * 0.1, h + 1.9, e * l * 0.1), 0.35, 0.75, 0.13, "#b6ff7a")
    k.lamp((0, h + 0.45, 0), LIGHT["plating"], 9.0, 7.5); k.block((0, h / 2, 0), (w, h, l), "metal bath")


def plating(k):
    k.on(WORKS); lit("plating"); c = LIGHT["plating"]
    with k.here():
        with k.here(-6.25, 18.75, yaw=0):
            vat(k, 1.9, 3.3, 1.02, 4, 2)
        with k.here(-13.75, 23.7, yaw=90):
            vat(k, 1.7, 2.0, 1.0, 2, 3)
        with k.here(-8.6, 23.8, yaw=90):
            vat(k, 1.6, 3.4, 1.0, 3, 4)
        with k.here(-14.55, 20.6, yaw=90):                                       # rectifiers with big switches
            k.bx("steel", 2.0, 2.1, 0.7, 0, 0, 0, (0.72, 0.80, 0.70)); k.card("gauges", (-0.5, 1.45, 0.35), (0, 0, 1), 0.86, 0.86); k.card("breaker", (0.5, 1.1, 0.35), (0, 0, 1), 0.82, 1.6); k.block((0, 1.05, 0), (2.0, 2.1, 0.7), "metal panel"); pipe(k, [(-0.6, 2.1, 0), (-0.6, 3.0, 0.1), (0.2, 3.35, 0.4), (3.0, 3.35, 0.4)], 0.07, (1.0, 0.55, 0.30), name="brass")
        for i, (x, z, t) in enumerate(((-13.9, 13.2, (0.62, 0.86, 0.30)), (-13.2, 13.25, (0.92, 0.74, 0.20)), (-3.1, 13.4, (0.62, 0.86, 0.30)), (-3.2, 14.2, (0.35, 0.40, 0.42)))):
            barrel(k, x, z, t, open_="#9dff4a" if i == 1 else None)
        k.card("barrelmark", (-10.9, 2.0, 12.65), (0, 0, 1), 0.9, 0.9); k.card("barrelmark", (-2.64, 2.2, 20.6), (-1, 0, 0), 0.9, 0.9); goods(k, -13.9, 0.98, 13.2)
        for x, z in ((-12.2, 15.2), (-4.4, 14.8)):
            bay(k, x, z, "#eaffc2", 8.0, 8.5)
        for x in (-11.4, -4.2):
            pipe(k, [(x, 4.25, 13.0), (x, 4.25, 24.7)], 0.11, (0.75, 0.85, 0.60))
        k.decal((-10.0, 0, 16.4), (0, 1, 0), 1.7, "splat:0", (0, 0, 1), tint=rgb("#8dff3a")); k.decal((-4.0, 0, 21.6), (0, 1, 0), 1.3, "splat:2", (0, 0, 1), tint=rgb("#8dff3a")); k.decal((-8.0, 2.2, 24.86), (0, 0, -1), 2.4, "drips:0", tint=rgb("#79d63a")); k.decal((-14.87, 2.9, 14.4), (1, 0, 0), 1.7, "damp")
    care(k, -8.7, 14.6)


def chem(k):
    k.on(WORKS); lit("chem"); v = LIGHT["chem"]
    with k.here():
        with k.here(6.25, 21.25, yaw=215):                                       # the carboy
            k.bx("black", 1.7, 0.42, 1.7, 0, 0, 0, (1.7, 1.5, 1.8)); [k.bx("ply", 1.62, 0.12, 0.10, 0, 0.42 + 0.42 * q, sg * 0.80, (0.7, 0.55, 0.6)) for q in range(2) for sg in (-1, 1)]; [k.bx("ply", 0.10, 0.95, 0.10, sx * 0.78, 0.42, sz * 0.78, (0.7, 0.55, 0.6)) for sx in (-1, 1) for sz in (-1, 1)]
            pr = [(0.45, 0.0), (0.74, 0.22), (0.78, 0.85), (0.62, 1.25), (0.22, 1.55), (0.20, 1.85), (0.27, 1.92)]; m = mf.lathe(pr, 14, cap_ends=False).move(0, 0.44, 0); m.C[:, :3] = rgb("#caa2ff"); m.C[:, 3] = 0.16 + 0.10 * (m.P[:, 1] > 1.9); k.beams.append(k._in(m)); m = mf.lathe([(0.42, 0.03), (0.70, 0.24), (0.74, 0.84), (0.63, 1.12), (0.01, 1.13)], 14).move(0, 0.44, 0); h = np.clip((m.P[:, 1:2] - 0.44) / 1.1, 0, 1); m.C[:, :3] = rgb("#5a18c8") * (1 - h) + rgb("#c07aff") * h; k.B("glow", m); k.T("wood", mf.cylinder(0.20, 0.22, 9, True, 0.24).move(0, 2.30, 0), (1.3, 1.0, 0.8))
            n_ = np.array([0, 0, 1.0]); c0 = np.array([0.02, 1.02, 0.80]); ink = rgb("#f3e6c8")                                      # the hand that is in it presses against the glass
            for a, L_ in ((-62, 0.20), (-24, 0.30), (-6, 0.33), (12, 0.31), (30, 0.25)):
                d = np.array([math.sin(math.radians(a)), math.cos(math.radians(a)), 0]); p0 = c0 + d * 0.10; pr_ = lambda q: np.array([q[0], q[1], math.sqrt(max(0.80 ** 2 - q[0] ** 2, 0.1)) + 0.02])               # noqa: E731
                [k.glow(rod(pr_(p0 + d * L_ * t0), pr_(p0 + d * L_ * t1), 0.030 - 0.006 * i), ink, 0.95) for i, (t0, t1) in enumerate(((0.0, 0.48), (0.54, 0.80), (0.85, 1.05)))]
            k.glow(octa((0.02, 1.02, 0.79), 0.10, 0.10), ink, 0.9); k.glow(rod((0.02, 0.96, 0.78), (-0.03, 0.62, 0.74), 0.03), ink, 0.8); k.glow(rod((0.08, 0.96, 0.78), (0.05, 0.62, 0.74), 0.024), ink, 0.8)
            k.halo((0, 1.2, 0.2), 1.7, v, 0.30); k.lamp((0, 1.4, 1.5), v, 17.0, 9.5); k.lamp((0, 1.5, -1.5), v, 12.0, 8.5); k.block((0, 1.2, 0), (1.7, 2.4, 1.7), "glass carboy")
        for x, z, w in ((8.0, 24.45, 2.6), (-0.9, 18.35, 1.7)):
            with k.here(x, z, yaw=180 if z > 20 else 0):
                rack(k, w, 2.1, 0.55, ["jars"], (0.8, 0.75, 0.95), both=False, rows=3); [k.glow(rod((-w / 2 + 0.1, 2.02 - 0.7 * q, 0.24), (w / 2 - 0.1, 2.02 - 0.7 * q, 0.24), 0.012), "#c89aff", 1.0) for q in range(3)]
        with k.here(9.55, 18.6, yaw=270):
            rack(k, 1.5, 2.1, 0.55, ["jars"], (0.8, 0.75, 0.95), both=False, rows=3)
        for x, z, t, o_ in ((-1.9, 21.2, (0.45, 0.28, 0.70), None), (-1.85, 21.95, (0.85, 0.80, 0.30), "#7affd0"), (4.0, 24.4, (0.45, 0.28, 0.70), "#c07aff"), (-0.3, 24.4, (0.85, 0.80, 0.30), None)):
            barrel(k, x, z, t, open_=o_)
        goods(k, -1.9, 0.98, 21.2); k.card("barrelmark", (-2.36, 2.3, 21.5), (1, 0, 0), 0.9, 0.9); k.decal((3.7, 0, 19.2), (0, 1, 0), 1.5, "splat:1", (0, 0, 1), tint=rgb("#9a5aff")); k.decal((9.86, 2.2, 23.9), (-1, 0, 0), 1.6, "drips:1", tint=rgb("#7ad8c8"))
        k.lamp((0.2, 3.4, 20.8), "#c8a0ff", 9.0, 8.5); k.lamp((8.6, 3.2, 23.3), "#c8a0ff", 7.0, 7.0); [bay(k, x, z, "#e2ccff", 5.5, 7.5, r=0.22) for x, z in ((0.0, 20.0), (8.6, 22.6))]
        for i, (t, h) in enumerate((("#ff4ac0", 1.5), ("#4affd8", 1.05), ("#a64dff", 1.75), ("#ffe04a", 0.8), ("#4a9bff", 1.35))):
            x = 1.05 + i * 0.46                                                 # five glass columns, five things nobody should mix
            m = mf.cylinder(0.17, 2.2, 9).move(x, 1.05, 24.62); m.C[:, :3] = rgb("#dcc8ff"); m.C[:, 3] = 0.20; k.beams.append(k._in(m)); k.glow(mf.cylinder(0.135, h, 8).move(x, 1.10, 24.62), t, 0.85); k.T("brass", mf.cylinder(0.20, 0.10, 9).move(x, 0.96, 24.62)); k.T("brass", mf.cylinder(0.20, 0.10, 9).move(x, 3.22, 24.62)); k.halo((x, 1.1 + h / 2, 24.40), 0.55, t, 0.22, (0, 0, -1))
        k.T("wood", mf.box(2.6, 0.10, 0.36).move(1.97, 0.86, 24.68), (0.7, 0.55, 0.8)); pipe(k, [(1.05, 3.32, 24.62), (1.05, 3.62, 24.62), (2.89, 3.62, 24.62), (2.89, 3.32, 24.62)], 0.05, (1.0, 0.8, 1.2)); k.block((1.97, 2.0, 24.70), (2.6, 2.6, 0.36), "glass columns"); k.lamp((1.97, 2.0, 23.9), "#ffb0f0", 7.0, 5.5)
    care(k, 1.2, 19.6)


def hoses(k):
    k.on(WORKS); lit("hoses"); g = np.random.default_rng(5)
    with k.here():
        for i, (x, z, sg, t) in enumerate(((0.9, 12.68, 1, (0.92, 0.22, 0.14)), (-1.0, 17.32, -1, (0.90, 0.72, 0.18)), (4.0, 17.32, -1, (0.20, 0.52, 0.72)), (6.2, 12.68, 1, (0.25, 0.62, 0.36)))):
            n = (0, 0, sg); [k.T("white", mf.torus(q, 0.055, 14, 4).rotate(x=90).move(x, 1.75, z + sg * (0.12 + 0.03 * j)), np.asarray(t) * (1 - 0.12 * j)) for j, q in enumerate((0.62, 0.50, 0.38))]; k.T("steel", mf.cylinder(0.20, 0.30, 9).rotate(x=90 * sg).move(x, 1.75, z), (0.8, 0.8, 0.8)); pipe(k, [(x + 0.6, 1.7, z + sg * 0.14), (x + 0.7, 0.9, z + sg * 0.20), (x + 0.9, 0.08, z + sg * 0.55), (x + 1.7, 0.07, z + sg * 0.75)], 0.05, t, 5, "white")
        for z, r, t in ((13.1, 0.14, (0.9, 0.95, 0.6)), (13.5, 0.09, (1.0, 0.6, 0.45)), (16.95, 0.12, (0.6, 0.85, 0.8))):
            pipe(k, [(-2.4, 4.2, z), (9.9, 4.2, z)], r, t); [cuff(k, (x, 4.2, z), "x", r + 0.05) for x in (0.4, 5.6)]
        for x in (-0.6, 6.4):
            bay(k, x, 15.0, "#d8ff9a" if x > 0 else "#e6ffb8", 9.5, 9.0)
        with k.here(9.45, 16.7):
            k.T("white", mf.lathe([(0.02, 0.0), (0.36, 0.14), (0.36, 1.7), (0.02, 1.95)], 12), (0.85, 0.78, 0.30)); handwheel(k, (0, 2.05, 0), (0, 1, 0), 0.16); k.block((0, 0.95, 0), (0.7, 1.9, 0.7), "metal tank")
        with k.here(-1.9, 13.2, yaw=20):
            crate(k, 0.8, 0.7, 0.6, 0, 0); goods(k, 0, 0.78, 0)
        k.decal((2.6, 0, 15.6), (0, 1, 0), 2.0, "damp", (0, 0, 1)); steam(k, (5.6, 4.1, 13.2), (5.2, 2.0, 14.1), 0.05, 0.6, 0.22)


def boiler(k):
    k.on(WORKS); lit("boiler"); hot = LIGHT["boiler"]; g = np.random.default_rng(9)
    with k.here():
        # the furnace: its mouth is the way through
        for x in (17.18, 20.32):
            k.bx("black", 0.92, 2.30, 3.0, x, 0, 14.25, (1.75, 1.15, 0.95), "box")
        k.bx("black", 4.06, 1.36, 3.0, 18.75, 2.30, 14.25, (1.75, 1.15, 0.95), "box"); k.T("black", mf.cylinder(0.62, 0.9, 12).move(18.75, 3.62, 14.1), (1.6, 1.1, 0.95))
        for x in (17.66, 19.84):                                                # fire behind bars on both sides of the crawl
            sg = 1 if x < 18.75 else -1; k.card("fire", (x, 1.05, 13.55), (sg, 0, 0), 1.45, 1.7, mat="screen"); k.card("fire", (x, 1.05, 14.95), (sg, 0, 0), 1.45, 1.7, mat="screen"); [k.T("black", rod((x + sg * 0.05, 0.15, 12.95 + 0.4 * i), (x + sg * 0.05, 1.95, 12.95 + 0.4 * i), 0.03), (1.6, 1.0, 0.8)) for i in range(7)]
        k.card("embers", (18.75, 0.0, 14.2), (0, 1, 0), 2.0, 2.9, up=(0, 0, 1), mat="screen", off=0.02); [k.bx("black", 2.1, 0.04, 0.09, 18.75, 0.02, 12.95 + 0.5 * i, (1.5, 1.0, 0.8)) for i in range(6)]
        with k.here(18.75, 15.75):                                               # its face
            for e in (-1, 1):
                k.T("brass", mf.torus(0.42, 0.07, 14, 4).rotate(x=90).move(e * 0.92, 2.98, 0.03)); k.round_card("clock", (e * 0.92, 2.98, 0.02), (0, 0, 1), 0.40, 14, (1.5, 1.3, 1.0)); k.bx("black", 0.98, 0.16, 0.18, e * 0.92, 3.40, 0.08, (1.7, 1.0, 0.8), rz=e * 15)
            for i in range(7):
                k.T("white", mf.cone(0.14, 0.30, 5, False).rotate(x=180).move(-0.90 + i * 0.30, 2.33, 0.06), (1.2, 1.1, 0.95))
            k.bx("black", 2.5, 0.18, 0.22, 0, 2.30, 0.03, (1.5, 0.9, 0.7)); [k.bx("black", 0.20, 2.3, 0.22, e * 1.16, 0, 0.03, (1.5, 0.9, 0.7)) for e in (-1, 1)]
            k.halo((0, 1.2, 0.3), 1.8, "#ff6a1a", 0.34); k.lamp((0, 1.5, 1.4), hot, 17.0, 11.0); k.lamp((0, 1.4, -1.4), "#ff8a34", 6.0, 4.0); k.lamp((0, 1.5, -3.9), hot, 9.0, 6.5)
        with k.here(23.85, 18.9, yaw=270):                                       # the boiler on its cradle
            k.T("black", mf.cylinder(0.92, 4.2, 14).rotate(z=90).move(2.1, 1.35, 0), (1.9, 1.05, 0.80)); [k.T("brass", mf.torus(0.94, 0.05, 14, 3).rotate(z=90).move(x, 1.35, 0)) for x in (-1.4, 0.0, 1.4)]; [k.bx("black", 0.4, 0.55, 1.7, x, 0, 0, (1.4, 1.1, 1.0)) for x in (-1.3, 1.3)]; k.card("gauges", (0.0, 1.55, 0.93), (0, 0, 1), 0.8, 0.8); handwheel(k, (-1.0, 1.5, 1.02), (0, 0, 1), 0.24); pipe(k, [(1.0, 2.2, 0), (1.0, 3.0, 0.0), (0.6, 3.1, 0.2)], 0.12); k.block((0, 1.15, 0), (4.2, 2.3, 1.7), "metal boiler")
        m = lambda X, Z: 1.05 - 0.95 * np.hypot((X - 12.6) / 1.25, (Z - 17.4) / 0.95) + 0.10 * np.sin(X * 5 + Z * 3)                                                      # noqa: E731
        k.floor_y = 0.0; heap(k, "pellets", lambda X, Z: 0.95 - 0.80 * np.hypot((X - 16.2) / 1.1, (Z - 21.75) / 0.7) + 0.08 * np.sin(X * 6 + Z * 4), 14.6, 17.9, 20.4, 22.35, 0.42, (0.85, 0.62, 0.52), "stone coal"); del m
        with k.here(13.7, 21.7, yaw=120):                                        # the stoker leans on the shovel
            k.bones("stand", None, ((-0.10, 1.10, 0.34), (0.16, 0.86, 0.36)), (30, 8), "#ffb347", coat=(0.44, 0.16, 0.10)); k.T("wood", rod((0.10, 0.30, 0.36), (-0.08, 1.42, 0.34), 0.024)); k.bx("steel", 0.30, 0.36, 0.04, 0.12, 0.0, 0.36, (0.7, 0.6, 0.55))
        for x, z, r in ((10.6, 16.3, 0.16), (10.6, 17.0, 0.11), (10.6, 17.5, 0.16)):
            pipe(k, [(x, 0.0, z), (x, 4.4, z)], r, (1.1, 0.62, 0.42)); cuff(k, (x, 1.3 + z % 1, z), "y", r + 0.06)
        handwheel(k, (10.86, 1.6, 16.3), (1, 0, 0), 0.26); k.block((10.5, 2.2, 16.9), (0.5, 4.4, 1.6), "metal pipes")
        [barrel(k, 12.2 + 0.64 * (i % 2), 15.72 + 0.02 * i, t, y=0.90 * (i // 2), solid=False) for i, t in enumerate(((0.72, 0.26, 0.16), (0.36, 0.38, 0.40), (0.36, 0.38, 0.40), (0.90, 0.62, 0.20)))]; k.block((12.52, 0.9, 15.74), (1.24, 1.80, 0.60), "metal drums"); crate(k, 0.8, 0.7, 0.7, 11.0, 18.9, 8, tint=(0.8, 0.62, 0.5)); goods(k, 11.0, 0.78, 18.9)
        for x, z in ((12.8, 18.2), (17.6, 18.9)):
            bay(k, x, z, "#ffa860", 16.0, 10.0)
        k.decal((18.75, 0, 17.6), (0, 1, 0), 2.2, "soot", (0, 0, 1)); k.decal((14.6, 2.2, 22.36), (0, 0, -1), 2.2, "soot"); k.decal((24.86, 3.0, 15.0), (-1, 0, 0), 1.8, "soot")
    care(k, 13.4, 19.6)


def steam_alley(k):
    k.on(WORKS); lit("steam"); c = "#ffc89a"; k.balustrade((12.56, 0, -2.4), (12.56, 0, 7.4), style="black", infill="bars", post=2.0, tint=(2.2, 1.1, 0.5)); k.balustrade((12.6, 0, 7.45), (14.9, 0, 7.45), style="black", infill="bars", post=2.0, tint=(2.2, 1.1, 0.5))
    with k.here():
        for x, r, t in ((10.35, 0.15, (1.0, 0.66, 0.48)), (10.75, 0.10, (0.7, 0.8, 0.8)), (11.05, 0.07, (1.1, 0.42, 0.30))):
            pipe(k, [(x, 4.22, -12.3), (x, 4.22, 12.3)], r, t); [cuff(k, (x, 4.22, z), "z", r + 0.05) for z in (-6.5, 4.6)]
        for z in (-11.0, -3.4, 5.9):
            pipe(k, [(10.24, 4.2, z), (10.24, 0.0, z)], 0.11, (1.0, 0.66, 0.48)); handwheel(k, (10.45, 1.5, z), (1, 0, 0), 0.22, (1.0, 0.20, 0.12) if z != -3.4 else (0.95, 0.72, 0.15))
        for p, q in (((10.4, 1.8, -10.9), (11.7, 2.5, -10.4)), ((11.0, 4.1, 4.6), (11.6, 2.3, 4.2)), ((14.9, 2.6, -4.0), (13.7, 3.4, -3.6)), ((11.8, 0.0, 9.9), (11.8, 2.3, 10.0))):
            steam(k, p, q, 0.05, 0.55, 0.32)
        for x, z in ((11.4, -9.2), (13.4, -5.0), (11.3, 2.3), (13.0, 9.8)):
            bay(k, x, z, c if z < 0 else "#ffdcae", 8.5, 8.5)
        with k.here(11.35, -5.65):                                               # the feed tank
            k.T("white", mf.lathe([(0.02, 0.0), (0.92, 0.10), (0.92, 2.5), (0.6, 2.95), (0.02, 3.05)], 14), (0.80, 0.56, 0.34)); [k.T("black", mf.torus(0.93, 0.04, 14, 3).move(0, v, 0), (1.6, 1.2, 1.0)) for v in (0.55, 1.95)]; k.round_card("clock", (0, 1.5, -0.95), (0, 0, -1), 0.30, 12); k.round_card("clock", (0.82, 1.5, 0.48), (0.86, 0, 0.5), 0.26, 12); pipe(k, [(0, 3.0, 0), (0, 3.6, 0), (-0.3, 4.22, 0)], 0.13); k.block((0, 1.45, 0), (1.62, 2.9, 1.62), "metal tank")
        with k.here(14.45, -8.0, yaw=270):
            k.bx("white", 1.2, 1.95, 0.55, 0, 0, 0, (0.72, 0.30, 0.20)); k.card("gauges", (0, 1.35, 0.28), (0, 0, 1), 1.0, 1.0); k.block((0, 1.0, 0), (1.2, 1.95, 0.55), "metal panel")
        with k.here(13.75, 8.08, yaw=0):                                         # valves behind the stair well
            k.bx("steel", 2.0, 2.15, 0.60, 0, 0, 0, (0.95, 0.74, 0.58)); k.card("gauges", (-0.5, 1.45, 0.30), (0, 0, 1), 0.9, 0.9); k.card("breaker", (0.52, 1.1, 0.30), (0, 0, 1), 0.8, 1.6); k.card("barrelmark", (0, 1.3, -0.30), (0, 0, -1), 0.9, 0.9); k.block((0, 1.08, 0), (2.0, 2.15, 0.60), "metal panel"); [handwheel(k, (x, 0.55, 0.42), (0, 0, 1), 0.18) for x in (-0.75, -0.25)]
        with k.here(14.4, -3.6, yaw=250):
            crate(k, 0.8, 0.62, 0.7, 0, 0); goods(k, 0, 0.70, 0)
        k.decal((11.8, 0, 9.9), (0, 1, 0), 0.9, "ringbolt", (0, 0, 1), tint=0.4); k.decal((10.13, 2.4, -5.8), (1, 0, 0), 1.5, "damp"); k.decal((14.86, 2.4, 9.0), (-1, 0, 0), 1.4, "eyemark", tint=rgb("#ffb03d"))
    care(k, 13.0, -10.2)


def dune(X, Z):
    """The big heap in the wax store: a ridge that climbs through the chute into the hopper loft."""
    top = np.clip((10.7 - Z) / 8.0, -0.2, 1.0) * 5.0; off = np.maximum(np.maximum(17.35 - X, X - 20.15), 0.0); h = top - off * 1.9 + 0.05 * np.sin(X * 3.1 + Z * 1.7) * (off > 0.1); return np.where((off > 0.12) | (Z > 7.4), np.minimum(h, np.maximum(4.30 - 0.0 * X, 0)), h)


def wax(k):
    k.on(WORKS); lit("wax"); c = LIGHT["wax"]
    with k.here():
        heap(k, "pellets", dune, 15.2, 22.0, 2.55, 11.2, 0.62, (1.5, 1.7, 1.8))
        k.block((18.75, 2.2, 2.42), (6.4, 4.4, 0.16), "wood bin")               # the bin boards that hold it back
        for i in range(8):
            k.bx("ply", 6.5, 0.50, 0.10, 18.75, 0.02 + i * 0.55, 2.42, np.array((0.60, 0.74, 0.74)) * (0.8 + 0.25 * ((i * 5) % 3) / 2))
        [k.bx("steel", 0.18, 4.45, 0.20, x, 0, 2.36, (0.6, 0.7, 0.7)) for x in (15.6, 17.7, 19.8, 21.9)]; k.card("hazard", (18.75, 1.2, 2.30), (0, 0, -1), 6.3, 0.26)
        sacks(k, 24.1, 4.6, 3, (0.85, 1.05, 1.05)); sacks(k, 24.1, 5.95, 5, (0.85, 1.05, 1.05)); sacks(k, 15.95, 0.85, 2, (0.85, 1.05, 1.05)); goods(k, 24.1, 0.84, 4.5)
        with k.here(24.55, 9.0, yaw=270):
            k.bx("steel", 1.5, 2.0, 0.5, 0, 0, 0, (0.6, 0.85, 0.85)); k.card("gauges", (0, 1.35, 0.25), (0, 0, 1), 1.1, 1.1); k.block((0, 1.0, 0), (1.5, 2.0, 0.5), "metal panel")
        for x, z, p in ((16.3, 11.6, 14.0), (23.4, 10.4, 14.0), (23.4, 3.2, 15.0), (16.6, 1.2, 12.0)):
            bay(k, x, z, c, p, 9.0, tint=(0.5, 1.2, 1.2))
        k.lamp((18.75, 3.9, 9.0), "#b8fff6", 6.0, 6.0); k.decal((24.86, 2.8, 2.6), (-1, 0, 0), 1.8, "skull", tint=rgb("#27dcd0")); k.decal((21.6, 0, 11.4), (0, 1, 0), 1.6, "vinylbits:0", (0, 0, 1)); k.light_beam((18.75, 4.4, 5.0), (18.75, 2.6, 6.2), 1.0, 1.3, LIGHT["hopper"], 0.14)
    care(k, 23.7, 0.95)


def grinder(k):
    k.on(WORKS); lit("grinder"); c = LIGHT["grinder"]; g = np.random.default_rng(2)
    with k.here():
        with k.here(21.25, -6.25, yaw=270):                                      # it chews what falls off the rail
            k.bx("white", 3.5, 0.95, 2.9, 0, 0, 0, (0.80, 0.16, 0.12)); k.bx("black", 3.6, 0.12, 3.0, 0, 0.95, 0, (1.7, 1.3, 1.2)); k.card("hazard", (0, 0.16, 1.45), (0, 0, 1), 3.4, 0.24)
            for z, a0 in ((-0.52, 0.0), (0.52, 0.5)):                            # two drums with teeth
                k.T("steel", mf.cylinder(0.40, 2.9, 10).rotate(z=90).move(1.45, 1.38, z), (0.9, 0.75, 0.7))
                for i in range(9):
                    for q in range(5):
                        a = a0 + q * 1.2566 + i * 0.42; d = np.array([0, math.sin(a), math.cos(a)]); x = -1.28 + i * 0.32; p = np.array([x, 1.38, z]) + d * 0.38; sd = np.array([0, -d[2], d[1]]); m = mf.Mesh(np.array([p + [-0.10, 0, 0] - sd * 0.10, p + [0.10, 0, 0] - sd * 0.10, p + sd * 0.12, p + d * 0.27 + sd * 0.10]), np.array([(0, 3, 1), (1, 3, 2), (2, 3, 0)]), None, np.zeros((4, 2))); k.B("cloth", m, (0.86, 0.82, 0.78))
            for sg in (-1, 1):
                k.bx("white", 0.34, 1.35, 2.6, sg * 1.66, 1.0, 0, (0.80, 0.16, 0.12)); k.T("steel", mf.cylinder(0.34, 0.10, 12).rotate(z=90 * sg).move(sg * 1.93, 1.55, 0), (1, 0.8, 0.7)); k.bx("white", 3.0, 0.9, 0.14, 0, 1.52, sg * 1.38, (0.80, 0.16, 0.12), rx=sg * 24)
            k.card("embers", (0, 1.08, 0), (0, 1, 0), 2.9, 2.2, up=(0, 0, 1), mat="screen"); k.lamp((0, 1.75, 0), "#ff5a2a", 14.0, 6.0); k.halo((0, 1.7, 0), 1.3, "#ff3a1a", 0.35)
            for e in (-1, 1):                                                    # eyes on the hood
                k.T("steel", mf.torus(0.30, 0.06, 12, 3).rotate(x=90).move(e * 0.82, 2.22, 1.70)); k.glow(mf.disc(0.29, 12).rotate(x=90).move(e * 0.82, 2.22, 1.71), "#ffd24a", 1.15); k.glow(mf.box(0.09, 0.42, 0.01).move(e * 0.82, 2.01, 1.73), "#140504"); k.halo((e * 0.82, 2.22, 1.76), 0.8, "#ffb02a", 0.25); k.bx("black", 0.80, 0.14, 0.16, e * 0.82, 2.54, 1.68, (1.7, 0.9, 0.8), rz=e * 17)
            disc3(k, (-0.4, 2.0, 0.05), (0.5, 0.2, 1), 0.42, "disc0"); disc3(k, (0.6, 2.35, 0.1), (0.7, -0.4, 0.8), 0.42, "disc3"); disc3(k, (0.15, 2.75, -0.1), (0.2, 0.7, 0.5), 0.42, "disc1"); k.block((0, 1.05, 0), (3.6, 2.1, 2.9), "metal grinder")
        heap(k, "heap", lambda X, Z: 0.95 - 0.95 * np.hypot((X - 24.2) / 0.9, (Z + 10.6) / 1.5) + 0.07 * np.sin(5 * X + 4 * Z), 22.9, 24.9, -12.3, -8.4, 0.42, (1, 0.9, 0.9), "glass shards")
        with k.here(15.7, -1.4, yaw=90):
            k.bx("steel", 1.7, 0.85, 0.85, 0, 0, 0, (0.9, 0.6, 0.55)); k.B("heap", mf.box(1.6, 0.10, 0.76).move(0, 0.80, 0)); k.block((0, 0.45, 0), (1.7, 0.9, 0.85), "metal bin"); goods(k, 0, 0.98, 0)
        with k.here(15.75, -12.0, yaw=0):
            k.bx("steel", 1.0, 1.9, 0.5, 0, 0, 0, (0.8, 0.55, 0.5)); k.card("breaker", (0, 1.0, 0.25), (0, 0, 1), 0.86, 1.6); k.block((0, 0.95, 0), (1.0, 1.9, 0.5), "metal panel")
        for x, z in ((16.6, -4.6), (17.0, -10.0), (23.6, -2.2)):
            bay(k, x, z, c, 15.0, 9.5, tint=(1.4, 0.5, 0.4))
        k.lamp((23.8, 2.6, -10.8), "#ffb08a", 8.0, 6.5); k.decal((18.2, 0, -7.4), (0, 1, 0), 2.0, "vinylbits:0", (0, 0, 1)); k.decal((19.2, 0, -3.2), (0, 1, 0), 1.7, "vinylbits:1", (0, 0, 1)); k.decal((24.86, 2.4, -5.0), (-1, 0, 0), 2.0, "skull", tint=rgb("#ffcf3a")); k.decal((21.6, 2.6, -0.17), (0, 0, -1), 1.7, "crack:1")
    care(k, 16.4, -8.8)


def hill(X, Z):
    """Broken records from wall to wall: a slope you can climb into the inspection room."""
    top = np.clip((X - 13.3) / 6.6, -0.2, 1.0) * 5.0; off = np.maximum(np.maximum(-22.3 - Z, Z + 19.45), 0.0); back = np.maximum(X - 20.0, 0.0); h = top - off * 2.2 + (0.07 * np.sin(X * 4.1 + Z * 2.3) + 0.05 * np.sin(X * 1.3 - Z * 5.0)) * (np.maximum(off, 0.02 * top) > 0.05)
    return np.where((off > 0.70) | (back > 0.01) | (X < 14.9), np.minimum(h, 4.30), h) - np.where(back > 0.05, back * 2.4, 0.0)


def reject(k):
    k.on(WORKS); lit("reject"); c = LIGHT["reject"]; g = np.random.default_rng(6)
    with k.here():
        heap(k, "heap", hill, 13.0, 22.0, -24.6, -15.5, 0.62, (1.15, 1.15, 1.25), "glass vinyl")
        for _ in range(26):                                                     # whole ones that stick out of it
            x, z = g.uniform(14.2, 19.4), g.uniform(-22.8, -17.2); h = float(hill(np.array(x), np.array(z)))
            if h > 0.25 and not (-22.2 < z < -19.5):
                disc3(k, (x, h + 0.10, z), unit(g.normal(size=3) + [0, 0.2, 0]), g.uniform(0.28, 0.42), "disc%d" % g.integers(4), 9, (1.2, 1.2, 1.3))
        with k.here(24.35, -15.3, yaw=270):                                      # crates that wait for the hill
            for i in range(3):
                crate(k, 0.95, 0.70, 0.8, -1.0 + i, 0.0, (i * 7) % 11 - 5, tint=(0.75, 0.8, 1.0)); k.card("spines", (-1.0 + i, 0.36, 0.41), (0, 0, 1), 0.82, 0.46)
            crate(k, 0.95, 0.70, 0.8, -0.5, 0.0, 6, 0.71, (0.75, 0.8, 1.0)); k.card("spines", (-0.5, 1.07, 0.41), (0, 0, 1), 0.82, 0.46); goods(k, 0.75, 0.78, 0)
        with k.here(16.25, -13.35, yaw=0):                                       # the tester gave up long ago
            k.table(1.6, 0.65, 0.78, "steel", (0.8, 0.85, 1.0)); k.bx("wood", 0.5, 0.14, 0.45, -0.35, 0.78, 0); k.round_card("turntable", (-0.35, 0.94, 0), (0, 1, 0), 0.20); disc3(k, (0.35, 0.82, 0.02), (0, 1, 0.1), 0.22, "disc1")
        for x, z, p in ((14.2, -15.0, 14.0), (23.6, -18.6, 15.0), (20.2, -14.6, 14.0), (15.6, -23.9, 13.0)):
            bay(k, x, z, c, p, 9.5, tint=(0.7, 0.8, 1.6))
        k.lamp((17.5, 4.2, -20.0), "#dfe6ff", 6.0, 6.5); k.light_beam((17.5, 4.9, -20.6), (16.0, 1.6, -20.6), 1.6, 1.8, "#eef2ff", 0.15); k.decal((24.86, 2.7, -20.5), (-1, 0, 0), 2.3, "tapex"); k.decal((18.6, 2.6, -24.86), (0, 0, 1), 2.4, "drips:0", tint=rgb("#e8e4d8")); k.decal((20.6, 2.6, -12.65), (0, 0, -1), 1.8, "crack:0"); k.decal((14.9, 0, -14.2), (0, 1, 0), 1.7, "vinylbits:1", (0, 0, 1)); k.decal((23.6, 0, -23.6), (0, 1, 0), 1.7, "vinylbits:0", (0, 0, 1))
    care(k, 23.7, -21.4)


def web(k, pts, w, cell="labels", tint=(1, 1, 1), axis="z"):
    """A band of printed paper that runs over rollers."""
    P_ = [np.asarray(p, float) for p in pts]; e = np.array([0, 0, w / 2]) if axis == "z" else np.array([w / 2, 0, 0]); u0, v0, u1, v1 = k.cells_[cell]
    for a, b in zip(P_[:-1], P_[1:]):
        n = max(1, int(round(np.linalg.norm(b - a) / w)))
        for i in range(n):
            p, q = a + (b - a) * i / n, a + (b - a) * (i + 1) / n
            for fl in (0, 1):
                m = mf.Mesh(np.array([p - e, p + e, q + e, q - e]), np.array([(0, 1, 2), (0, 2, 3)]), None, np.array([(u0, v0), (u1, v0), (u1, v1), (u0, v1)])); k.B("props", m.flip() if fl else m, tint)


def label(k):
    k.on(WORKS); lit("label"); c = LIGHT["label"]
    with k.here():
        with k.here(8.75, -21.25, yaw=0):                                        # the roller press; its web runs up through the hoist
            for z in (-1.05, 1.05):
                k.bx("white", 2.7, 1.75, 0.18, 0, 0, z, (0.18, 0.40, 0.44)); k.T("brass", mf.torus(0.30, 0.04, 12, 3).rotate(x=90).move(0.55, 1.1, z * 1.11)); k.bx("black", 2.8, 0.14, 0.24, 0, 1.72, z, (1.6, 1.4, 1.3))
            for x, y, r, t in ((-0.75, 0.55, 0.36, (0.86, 0.22, 0.16)), (0.05, 0.62, 0.40, (1.2, 1.2, 1.2)), (0.85, 0.55, 0.36, (0.95, 0.70, 0.15)), (-0.35, 1.28, 0.34, (1.2, 1.2, 1.2)), (0.50, 1.32, 0.34, (0.16, 0.46, 0.46))):
                k.T("steel" if t[0] == 1.2 else "white", mf.cylinder(r, 1.92, 12).rotate(x=90).move(0, 0, -0.96).move(x, y, 0), t)
            web(k, [(1.25, 0.30, 0), (0.85, 0.94, 0), (0.05, 1.04, 0), (-0.35, 1.64, 0), (-1.15, 1.95, 0), (-2.3, 4.0, 0), (-3.3, 6.2, 0)], 1.5, tint=(1.1, 1.05, 0.95)); k.T("steel", mf.cylinder(0.10, 1.9, 8).rotate(x=90).move(0, 0, -0.95).move(-1.12, 1.86, 0))
            handwheel(k, (0.2, 1.1, 1.32), (0, 0, 1), 0.34, (0.95, 0.72, 0.15)); k.block((0, 0.92, 0), (2.7, 1.85, 2.2), "metal press"); k.lamp((0, 2.7, 1.2), "#fff0b0", 6.0, 6.0)
        for x, z, h in ((11.9, -20.9, 1.35), (11.95, -21.7, 1.0)):               # rolls of paper on end
            k.T("cloth", mf.cylinder(0.42, h, 12).move(x, 0, z), (1.0, 0.95, 0.82)); k.P(mf.disc(0.10, 8).move(x, h + 0.01, z), (0.15, 0.1, 0.08)); k.block((x, h / 2, z), (0.76, h, 0.76), "wood roll")
        with k.here(0.2, -24.35, yaw=0):                                         # the drawers with all the labels
            k.dresser(2.6, 1.02, 0.7, 4, (1.1, 1.0, 0.8), (1,)); k.card("labels", (-0.55, 1.05, 0.02), (0, 1, 0), 0.62, 0.62, up=(0, 0, -1), spin=8); k.card("labels", (0.45, 1.05, 0.04), (0, 1, 0), 0.58, 0.58, up=(0, 0, -1), spin=-14); goods(k, 1.05, 1.08, 0)
        with k.here(4.3, -24.5, yaw=0):
            rack(k, 2.4, 2.1, 0.5, ["labels", "cover2", "spines", "cover6", "labels"], (1.0, 0.9, 0.6), both=False, rows=3)
        with k.here(-1.55, -21.6, yaw=90):
            k.table(1.5, 0.8, 0.86, "wood", (1.2, 1.1, 0.8)); k.card("labels", (0.1, 0.875, 0), (0, 1, 0), 0.7, 0.7, up=(0, 0, 1), spin=5); k.table_lamp(0.86, "#ffe08a", 4.0, 5.5, x=-0.55)
        for i, (x, z, cell) in enumerate(((2.6, -17.66, "cover6"), (3.55, -17.66, "cover1"), (9.3, -17.66, "bolt"))):
            poster(k, cell, x, 2.1, z, (0, 0, -1), 0.86)
        for i in range(3):                                                      # sheets on a line
            x = 3.4 + i * 1.45; k.card("labels", (x, 3.42, -24.0), (0, 0, 1), 0.95, 0.95, spin=(-4, 5, -2)[i]); k.card("labels", (x, 3.42, -24.01), (0, 0, -1), 0.95, 0.95)
        for x, z, p in ((-0.4, -21.0, 9.0), (11.2, -19.0, 9.0), (6.0, -23.9, 8.0), (3.0, -18.6, 7.0)):
            bay(k, x, z, c if p > 7.5 else "#fff2c4", p, 9.0, tint=(1.5, 1.2, 0.5))
        k.decal((6.6, 0, -18.7), (0, 1, 0), 1.5, "splat:3", (0, 0, 1), tint=rgb("#d23a2a")); k.decal((12.36, 2.6, -21.4), (-1, 0, 0), 1.6, "drips:1", tint=rgb("#d9a21f"))
    care(k, 5.0, -20.0)


def ink(k):
    k.on(WORKS); lit("ink"); c = LIGHT["ink"]; hues = ("#ff2f8e", "#18b8d8", "#ffcf1f", "#ff2f8e", "#7a3cff")
    with k.here():
        with k.here(-8.75, -21.25):                                              # the drum that burst
            for i in range(10):
                if i in (1, 2):
                    continue
                a0, a1 = i * 0.6283, (i + 1) * 0.6283; bend = 0.10 + 0.30 * ((i * 7) % 5) / 4; P_ = np.array([(r * math.sin(a), y, r * math.cos(a)) for y, r in ((0.0, 0.62), (0.9, 0.64), (1.5 - 0.3 * (i % 2), 0.66 + bend)) for a in (a0, a1)]); m = mf.Mesh(P_, np.array([(0, 1, 3), (0, 3, 2), (2, 3, 5), (2, 5, 4)]), None, np.zeros((6, 2))); k.B("cloth", m, (0.20, 0.22, 0.26) if i % 2 else (0.26, 0.28, 0.33))
            a = np.arange(16) * 2 * np.pi / 16; g = np.random.default_rng(8)
            for i in range(9):                                                  # its ink stands in the air like a crown
                q = i * 0.698; d = np.array([math.sin(q), 0, math.cos(q)]); L_ = g.uniform(0.7, 1.15); k.B("cloth", mf.tube([tuple(d * 0.35 + [0, 0.8, 0]), tuple(d * (0.35 + 0.5 * L_) + [0, 1.6 + 0.4 * L_, 0]), tuple(d * (0.4 + 1.0 * L_) + [0, 1.75 + 0.2 * L_, 0])], 0.10 - 0.004 * i, 5, True), rgb("#ff2f8e") * g.uniform(0.85, 1.2)); k.P(octa(d * (0.5 + 1.15 * L_) + [0, 1.55 + 0.15 * L_, 0], 0.10, 0.14), rgb("#ff2f8e"))
            k.P(mf.disc(0.58, 12).move(0, 0.82, 0), rgb("#ff2f8e") * 0.9); k.block((0, 0.75, 0), (1.3, 1.5, 1.3), "metal drum"); k.lamp((0, 2.9, 0), "#ff8ac4", 10.0, 7.0)
        for x, z, v, cell, sp in ((-8.4, -19.6, 2.6, "splat:0", 20), (-10.6, -21.6, 2.3, "splat:2", 120), (-7.2, -22.9, 2.0, "splat:1", 200), (-5.2, -20.2, 1.6, "splat:3", 60)):
            k.decal((x, 0, z), (0, 1, 0), v, cell, (0, 0, 1), sp, rgb("#ff2f8e"))
        k.decal((-9.2, 2.5, -24.86), (0, 0, 1), 3.0, "splat:4", tint=rgb("#ff2f8e")); k.decal((-12.36, 2.6, -21.7), (1, 0, 0), 2.6, "splat:0", tint=rgb("#ff2f8e"), spin=30); k.decal((-8.8, 4.47, -21.0), (0, -1, 0), 2.6, "splat:2", (0, 0, 1), tint=rgb("#ff2f8e"))
        for i in range(5):                                                      # drums on a rack, each with its color
            x = -3.3 - i * 0.0; z = -24.4 + i * 0.72
        for j in range(2):
            for i in range(4):
                t = rgb(hues[(i + 2 * j) % 5]); k.T("white", mf.cylinder(0.30, 0.86, 10).rotate(x=90).rotate(y=0).move(-7.0 + i * 0.76, 0.42 + j * 0.92, -24.75), t); k.round_card("reel", (-7.0 + i * 0.76, 0.42 + j * 0.92, -23.86), (0, 0, 1), 0.24, 9, t * 1.2); k.T("brass", rod((-7.0 + i * 0.76, 0.28 + j * 0.92, -23.9), (-7.0 + i * 0.76, 0.22 + j * 0.92, -23.7), 0.03)); k.P(octa((-7.0 + i * 0.76, 0.14 + j * 0.92, -23.72), 0.03, 0.09), t)
            k.bx("steel", 3.2, 0.08, 0.8, -5.86, 0.06 + j * 0.92, -24.35, (0.7, 0.65, 0.7))
        [k.bx("steel", 0.08, 1.95, 0.8, x, 0, -24.35, (0.7, 0.65, 0.7)) for x in (-7.42, -4.30)]; k.block((-5.86, 1.0, -24.3), (3.2, 2.0, 1.0), "metal drums")
        with k.here(-12.13, -18.9, yaw=90):
            k.shelf(1.7, 2.1, 0.4, cell="bottles"); 
        with k.here(-3.1, -21.8, yaw=270):
            k.table(1.5, 0.75, 0.86, "steel"); [k.P(mf.cylinder(0.10, 0.20, 8).move(-0.55 + i * 0.28, 0.86, -0.12), rgb(hues[i])) for i in range(5)]; goods(k, 0.1, 0.92, 0.16)
        k.decal((-6.3, 0, -18.6), (0, 1, 0), 0.9, "boots", (0, 0, 1), 180, rgb("#ff6ab0") * 1.6); k.decal((-6.0, 0, -16.6), (0, 1, 0), 0.8, "boots", (0, 0, 1), 170, rgb("#ff6ab0") * 1.4)
        for x, z, q in ((-10.9, -23.9, "#ffd0e8"), (-4.4, -19.6, c), (-10.6, -18.8, c)):
            bay(k, x, z, q, 11.0, 9.0, tint=(1.5, 0.7, 1.0))
        k.lamp((-5.6, 2.6, -22.9), "#ffe0f0", 6.0, 5.5)
    care(k, -4.0, -20.4)


def sheets(k, x0, x1, y, z, n, seed, cells, size=0.72, axis="x"):
    """Prints that dry on a line."""
    g = np.random.default_rng(seed); at = (lambda u, v, w: np.array([u, v, z + w])) if axis == "x" else (lambda u, v, w: np.array([z + w, v, u])); k.T("black", rod(at(x0, y, 0), at(x1, y, 0), 0.012), (1.6, 1.5, 1.4)); nn = np.array([0, 0, 1.0]) if axis == "x" else np.array([1.0, 0, 0])
    for i in range(n):
        u = x0 + (i + 0.5) / n * (x1 - x0) + g.uniform(-0.12, 0.12); w = size * g.uniform(0.85, 1.15); t = g.uniform(-0.22, 0.22); m = unit(nn + [0, t, 0]); cell = cells[int(g.integers(len(cells)))]
        for sg in (-1, 1):
            k.card(cell, at(u, y - w * 0.53, 0), m * sg, w, w * 1.05, off=0.004)
        for e in (-0.3, 0.3):
            k.T("ply", rod(at(u + e * w, y + 0.03, 0), at(u + e * w, y - 0.07, 0), 0.013))


def dock(k):
    k.on(WORKS); lit("dock"); c = "#ffe9c0"
    with k.here():
        cells = ["cover%d" % i for i in range(8)] + ["labels", "bolt", "eyeposter"]
        sheets(k, -11.6, -3.4, 4.05, -14.1, 8, 3, cells, 0.78); sheets(k, 3.2, 11.8, 4.05, -14.1, 8, 4, cells, 0.78); sheets(k, -11.6, -7.6, 4.15, -16.2, 4, 5, cells, 0.78); sheets(k, 2.8, 10.2, 4.15, -16.2, 7, 6, cells, 0.78)
        with k.here(-3.0, -17.05, yaw=0):
            k.table(2.0, 0.62, 0.86, "wood"); k.card("cover4", (-0.5, 0.875, 0.0), (0, 1, 0), 0.5, 0.5, up=(0, 0, -1), spin=12); k.T("cloth", mf.cylinder(0.12, 0.30, 8).move(0.7, 0.86, 0), (0.9, 0.3, 0.2)); goods(k, 0.2, 0.92, 0)
        with k.here(5.0, -15.5, yaw=90):                                        # a trolley full of prints
            rack(k, 2.2, 2.05, 0.85, ["labels", "cover6", "cover2", "cover0", "cover7", "cover1"], (0.9, 0.82, 0.66), rows=4); [k.T("black", mf.cylinder(0.09, 0.05, 8).rotate(z=90).move(x, 0.09, z)) for x in (-1.0, 1.0) for z in (-0.4, 0.4)]
        with k.here(3.9, -12.95, yaw=180):
            k.bx("wood", 2.0, 0.10, 0.42, 0, 0.42, 0); [k.bx("steel", 0.08, 0.42, 0.38, x, 0, 0) for x in (-0.85, 0.85)]; k.block((0, 0.26, 0), (2.0, 0.52, 0.42), "wood bench")
        with k.here(-4.6, -12.98, yaw=180):
            crate(k, 1.0, 0.7, 0.55, 0, 0, 0, tint=(1, 0.9, 0.75)); k.card("cover7", (0, 0.72, 0), (0, 1, 0), 0.45, 0.45, up=(0, 0, 1), spin=15)
        for x in (-10.4, -4.9, 0.4, 6.2, 11.2):
            bay(k, x, -15.2, c, 8.5, 8.5, 3.55)
        k.decal((0, 0, -15.0), (0, 1, 0), 1.9, "arrow", (0, 0, 1), 0, rgb("#f3dfae")); k.decal((-9.4, 1.9, -17.36), (0, 0, 1), 1.4, "splat:1", tint=rgb("#18b8d8")); k.decal((9.0, 1.9, -17.36), (0, 0, 1), 1.3, "splat:3", tint=rgb("#ffcf1f")); poster(k, "cover3", 4.9, 1.9, -12.64, (0, 0, -1), 0.95); poster(k, "cover0", -6.2, 1.9, -12.64, (0, 0, -1), 0.95)
    care(k, 3.8, -15.0)


def sleeve(k):
    k.on(WORKS); lit("sleeve"); c = LIGHT["sleeve"]; tones = ((0.94, 0.92, 0.88), (0.80, 0.84, 0.92), (0.58, 0.68, 0.90), (0.92, 0.74, 0.60))
    with k.here():
        for i, (x, z, w, d, h) in enumerate(((-21.35, -16.4, 1.9, 2.1, 2.55), (-21.35, -21.35, 2.1, 1.8, 2.75), (-15.45, -16.05, 1.5, 1.9, 2.25), (-15.6, -21.6, 1.8, 1.7, 2.6))):
            reams(k, x, z, w, d, h, 20 + i, tones, "cover%d" % (i * 3 % 8))
        for x, z, w, d, h, i in ((-24.2, -18.9, 1.1, 1.6, 1.3, 1), (-18.9, -24.2, 1.6, 1.1, 0.95, 2), (-24.3, -14.4, 0.9, 1.4, 0.8, 3), (-23.9, -24.0, 1.4, 1.4, 1.9, 5)):
            reams(k, x, z, w, d, h, 30 + i, tones, "cover%d" % i)
        goods(k, -18.9, 1.06, -24.2)
        k.card("skylight", (-18.75, 4.47, -18.9), (0, -1, 0), 4.6, 4.6, up=(0, 0, 1), mat="screen"); [k.bx("steel", 4.9, 0.14, 0.16, -18.75, 4.34, -18.9 + e * 2.38, (0.6, 0.7, 0.9)) for e in (-1, 1)]; [k.bx("steel", 0.16, 0.14, 4.9, -18.75 + e * 2.38, 4.34, -18.9, (0.6, 0.7, 0.9)) for e in (-1, 1)]
        for x, z in ((-19.8, -20.0), (-17.7, -17.8), (-19.6, -17.4)):
            k.light_beam((x, 4.4, z), (x - 0.5, 0.2, z - 0.6), 0.75, 1.1, "#8fc0ff", 0.17)
        k.lamp((-18.75, 4.2, -18.9), "#5f9cff", 26.0, 13.0); k.lamp((-23.7, 3.0, -21.2), c, 10.0, 7.5); k.lamp((-13.6, 3.0, -14.6), c, 9.0, 7.0); k.lamp((-13.7, 2.8, -23.6), c, 9.0, 7.0); k.lamp((-23.4, 3.0, -14.2), c, 9.0, 7.0)
        for x, y, z, n, cell in ((-24.86, 2.4, -16.6, (1, 0, 0), "sea"), (-12.65, 1.9, -17.2, (-1, 0, 0), "cover4"), (-15.4, 2.3, -24.86, (0, 0, 1), "cover1")):
            poster(k, cell, x, y, z, n, 1.1)
        with k.here(-13.2, -19.4, yaw=270):                                      # a reading corner between the stacks
            k.sofa(1.3, (0.20, 0.26, 0.46), seats=1); k.bones("sit", "hair", ((-0.18, 0.92, 0.42), (0.18, 0.92, 0.42)), (0, 24), "#8fc0ff", y=0.02); k.card("cover4", (0, 0.98, 0.46), (0, 0.75, -0.65), 0.34, 0.34); k.card("cover4", (0, 0.97, 0.47), (0, -0.75, 0.65), 0.34, 0.34)
        k.sconce((-12.66, 2.3, -20.8), (-1, 0, 0), "#ffc07a", 4.5, 5.0)
    care(k, -18.75, -13.9)


def van(k):
    """A delivery van with its lights on; its nose is a face."""
    t = (0.90, 0.86, 0.74); r = (0.80, 0.22, 0.16)
    k.bx("white", 1.86, 1.42, 2.7, 0, 0.42, -0.85, t); k.bx("white", 1.89, 0.42, 2.73, 0, 0.43, -0.85, r); k.bx("white", 1.78, 0.64, 1.25, 0, 0.42, 1.12, r); k.bx("black", 1.94, 0.18, 0.20, 0, 0.36, 1.80, (1.7, 1.6, 1.6)); k.bx("black", 1.94, 0.18, 0.18, 0, 0.36, -2.25, (1.7, 1.6, 1.6))
    m = mf.Mesh(np.array([(-0.86, 1.06, 1.20), (0.86, 1.06, 1.20), (0.80, 1.74, 0.52), (-0.80, 1.74, 0.52)]), np.array([(0, 1, 2), (0, 2, 3)]), None, np.zeros((4, 2))); k.B("cloth", m, (0.10, 0.16, 0.20)); [k.bx("white", 0.08, 0.80, 0.10, e * 0.86, 1.02, 0.86, t, rx=-44) for e in (-1, 1)]
    for e in (-1, 1):
        k.T("steel", mf.torus(0.20, 0.035, 12, 3).rotate(x=90).move(e * 0.62, 0.80, 1.76)); k.glow(mf.disc(0.19, 12).rotate(x=90).move(e * 0.62, 0.80, 1.77), "#fff6d8", 1.25); k.halo((e * 0.62, 0.80, 1.95), 0.8, "#fff2cc", 0.45); k.light_beam((e * 0.62, 0.80, 1.80), (e * 0.95, 0.45, 7.2), 0.18, 1.15, "#fff2cc", 0.24)
        for z in (1.05, -1.45):
            k.T("black", mf.cylinder(0.36, 0.22, 12).rotate(z=90).move(e * 0.94 + 0.11, 0.36, z), (0.7, 0.7, 0.75)); k.T("steel", mf.cylinder(0.17, 0.24, 8).rotate(z=90).move(e * 0.94 + 0.12, 0.36, z))
        k.round_card("disc0", (e * 0.94, 1.30, -0.9), (e, 0, 0), 0.40, 14)
    [k.bx("steel", 0.07, 0.24, 0.05, -0.33 + i * 0.11, 0.62, 1.75) for i in range(7)]; k.lamp((0, 0.95, 2.6), "#fff2cc", 26.0, 13.0, (0, 0.7, 8.0), 34.0); k.lamp((0, 1.0, 2.4), "#fff2cc", 6.0, 6.0)
    k.block((0, 1.12, -0.85), (1.9, 1.5, 2.8), "metal van"); k.block((0, 0.72, 1.15), (1.86, 0.75, 1.3), "metal van")


def loading(k):
    k.on(WORKS); lit("loading"); c = LIGHT["loading"]
    with k.here():
        with k.here(-21.55, -7.5, yaw=90):
            van(k)
        for i in range(9):                                                      # the roller gate stands open by a hand: night outside
            k.bx("steel", 0.10, 0.40, 4.0, -24.82, 0.42 + i * 0.41, -7.5, (0.72, 0.78, 0.9) if i % 2 else (0.62, 0.68, 0.8))
        k.quad("plain", (-24.86, 0.21, -7.5), (1, 0, 0), 4.0, 0.42, tint=(0.02, 0.03, 0.06)); [k.bx("black", 0.16, 4.2, 0.20, -24.80, 0, z, (1.6, 1.5, 1.5)) for z in (-9.6, -5.4)]; k.card("hazard", (-24.72, 4.18, -7.5), (1, 0, 0), 4.2, 0.24)
        for x, z, n in ((-24.86, -11.2, (1, 0, 0)), (-24.86, -3.9, (1, 0, 0))):
            k.card("nightdock", (x, 2.7, z), n, 1.5, 1.3, mat="screen", off=0.02); [k.bx("steel", 0.08, 0.08, 1.7, x + 0.05, 2.02 + e * 1.32, z) for e in (0, 1)]; [k.bx("steel", 0.08, 1.4, 0.08, x + 0.05, 2.02, z + e * 0.79) for e in (-1, 0, 1)]
        for x, z, w, h, ry in ((-18.6, -12.0, 0.9, 0.62, 4), (-17.5, -12.0, 0.8, 0.55, -8), (-18.3, -11.9, 0.7, 0.5, 14)):
            y = 0.0 if w > 0.75 else 0.63
            with k.here(x, z, yaw=ry, y=y):
                k.boxed(w, h, 0.62, "carton"); k.block((0, h / 2, 0), (w, h, 0.62), "cardboard box")
        goods(k, -17.5, 0.62, -12.0)
        for x, z, h in ((-18.6, -3.05, 1.7), (-17.6, -3.05, 1.1), (-10.75, -11.7, 1.5)):
            for q in range(int(round(h / 0.56))):
                k.boxed(0.86, 0.54, 0.66, "carton", x, q * 0.55, z, (1, 0.95 - 0.05 * q, 0.9), ry=(q * 37 % 13) - 6)
            k.block((x, h / 2, z), (0.86, h, 0.7), "cardboard box")
        for i, (x, y, z, w, h, d, ry) in enumerate(((-13.2, 0.0, -8.65, 0.72, 0.66, 0.66, 3), (-12.5, 0.0, -8.6, 0.66, 0.62, 0.70, -6), (-12.85, 0.0, -7.95, 0.9, 0.7, 0.66, 8), (-12.9, 0.68, -8.5, 1.1, 0.66, 0.7, -4), (-12.8, 0.71, -7.9, 0.8, 0.6, 0.55, 12), (-12.85, 1.35, -8.3, 0.9, 0.70, 0.8, 9))):
            k.boxed(w, h, d, "carton", x, y, z, ry=ry)
        [k.boxed(0.8, 0.62, 0.7, "carton", -12.85 + 0.04 * i, i * 0.63, -7.25, (1, 0.96, 0.9), ry=i * 11 - 9) for i in range(3)]; k.block((-12.85, 1.0, -7.92), (1.25, 2.05, 2.05), "cardboard box")
        with k.here(-15.9, -3.1, yaw=180):                                       # a hand truck
            k.rods("steel", [((e * 0.22, 0.1, 0), (e * 0.22, 1.35, -0.25)) for e in (-1, 1)] + [((-0.22, 1.35, -0.25), (0.22, 1.35, -0.25))], 0.025, (1.0, 0.4, 0.3)); k.bx("steel", 0.5, 0.03, 0.3, 0, 0.04, 0.12)
        for x, z, p in ((-13.4, -10.2, 11.0), (-13.4, -4.6, 10.0), (-19.4, -10.8, 9.0), (-19.6, -4.2, 9.0)):
            bay(k, x, z, c, p, 10.0)
        k.decal((-12.6, 0, -7.5), (0, 1, 0), 2.0, "arrow", (1, 0, 0), 0, rgb("#ffcf3a")); [k.card("hazard", (-19.0, 0, z), (0, 1, 0), 4.6, 0.16, up=(0, 0, 1), off=0.018) for z in (-9.0, -6.0)]; k.decal((-16.4, 0, -10.6), (0, 1, 0), 1.6, "soot", (0, 0, 1)); poster(k, "cat", -12.0, 1.9, -2.64, (0, 0, -1), 0.95)
    care(k, -12.5, -4.9)


def clock(k):
    k.on(WORKS); lit("clock", "lift", "landing"); c = "#ffd9a0"
    with k.here():
        k.T("brass", mf.torus(0.86, 0.07, 20, 4).rotate(x=90).move(-17.2, 2.55, 2.30)); k.round_card("clock", (-17.2, 2.55, 2.32), (0, 0, -1), 0.84, 20, (1.3, 1.2, 1.0)); k.lamp((-17.2, 2.6, 1.2), "#ffe6b0", 4.0, 4.0)
        with k.here(-11.4, -2.12, yaw=0):
            k.bx("wood", 1.5, 1.45, 0.14, 0, 0.75, -0.18); k.card("timecards", (0, 1.48, -0.10), (0, 0, 1), 1.36, 1.30)
        with k.here(-16.0, -2.12, yaw=0):
            k.bx("wood", 0.42, 0.62, 0.26, 0, 1.1, -0.1, (0.9, 0.7, 0.6)); k.round_card("clock", (0, 1.52, 0.04), (0, 0, 1), 0.15, 10); k.bx("black", 0.20, 0.04, 0.03, 0, 1.22, 0.04)
        with k.here(-11.3, 2.05, yaw=180):
            k.bx("wood", 1.9, 0.08, 0.40, 0, 0.44, 0); [k.bx("steel", 0.07, 0.44, 0.34, x, 0, 0) for x in (-0.8, 0.8)]; k.block((0, 0.26, 0), (1.9, 0.52, 0.42), "wood bench"); goods(k, 0.3, 0.58, 0)
        for x in (-18.4, -11.9):
            bay(k, x, -0.9, c, 9.5, 8.5)
        k.decal((-15.0, 0, 0.2), (0, 1, 0), 1.7, "cards", (0, 0, 1)); poster(k, "handposter", -18.9, 1.8, -2.36, (0, 0, 1), 0.8)
    # the freight lift: only the light and the rails are left, and a pad that never stops
    k.on(None); s.box_collider((-22.5, 9.85, 0.0), (5.2, 0.6, 5.2), layer="player", name="lift roof")
    with k.here(-22.5, 0.0, y=0.0):
        for x, z in ((-2.3, -2.25), (-2.3, 2.25)):
            k.bx("steel", 0.16, 14.2, 0.16, x, -5.0, z, (0.95, 0.62, 0.40))
        for y in (-1.2, 3.8, 8.8):
            k.glow(mf.box(0.10, 0.10, 1.6).move(-2.32, y, 0), "#ffb03d", 1.15); k.halo((-2.2, y, 0), 0.9, "#ffb03d", 0.32, (1, 0, 0)); k.lamp((-1.7, y, 0), "#ffb03d", 9.0, 7.5)
        k.bx("wood", 3.6, 0.20, 3.6, 0, 8.9, 0, (0.8, 0.6, 0.5)); k.rods("black", [((sx * 0.5, 9.1, 0), (sx * 0.9, 9.45, 0)) for sx in (-1, 1)], 0.03); k.light_beam((0, -4.9, 0), (0, 3.0, 0), 0.9, 1.4, "#ffb03d", 0.18)
        for q in range(4):
            k.card("hazard", (-2.36, -3.0 + 0.0 * q + q * 2.6, 0), (1, 0, 0), 4.2, 0.20)
    k.on(DECK)
    with k.here():
        for x, z in ((-18.0, 1.1), (-12.2, -0.9)):
            bay(k, x, z, "#ffd9a0", 9.0, 8.5)
        with k.here(-12.1, -1.42, yaw=270):                                      # the lift's switchboard
            k.bx("steel", 1.65, 2.1, 0.44, 0, 0, 0, (0.95, 0.78, 0.55)); [k.card("breaker", (e * 0.41, 1.08, sg * 0.22), (0, 0, sg), 0.76, 1.7) for e in (-1, 1) for sg in (-1, 1)]; k.block((0, 1.05, 0), (1.65, 2.1, 0.46), "metal panel"); [k.glow(octa((-0.6 + 0.3 * i, 2.0, 0.24), 0.03), c, 1.2) for i, c in enumerate(("#ffb03d", "#ffb03d", "#ff3a24"))]
        with k.here(-16.6, 1.95, yaw=180):
            k.sofa(1.8, (0.50, 0.30, 0.14)); goods(k, 0.4, 0.62, 0.1)
        with k.here(-11.2, 2.0, yaw=200):
            k.palm(1.6, True, seed=4)
        k.card("breaker", (-19.0, 1.7, 2.36), (0, 0, -1), 0.7, 1.3); poster(k, "bones", -17.6, 1.95, -2.36, (0, 0, 1), 0.95); poster(k, "cat", -16.4, 1.95, -2.36, (0, 0, 1), 0.95); k.decal((-15.6, 0, 0.0), (0, 1, 0), 1.6, "arrow", (1, 0, 0), 0, rgb("#ffcf3a"))
    care(k, -14.8, 0.3)


# =============================================================================================== the mezzanine
def listening(k):
    k.on(DECK); lit("listening"); c = LIGHT["listening"]
    with k.here():
        for i, x in enumerate((-4.15, -2.95, -1.75, -0.55, 0.65, 1.85, 3.05, 4.2)):      # a wall of speakers
            for j in range(3 if i % 3 else 2):
                y = j * 1.16
                with k.here(x, 24.45, yaw=180, y=y):
                    k.bx("black", 1.16, 1.13, 0.80, 0, 0, 0, (1.3, 1.1, 1.1)); (k.card("amp4", (0, 0.565, 0.40), (0, 0, 1), 1.13, 1.10) if (i + j) % 2 else k.round_card("cone", (0, 0.565, 0.41), (0, 0, 1), 0.52, 14))
            if i % 3 == 0:
                with k.here(x, 24.5, yaw=180, y=2.32):
                    horn(k, (0, 0.55, -0.4), (0, 0, 1), 0.95, 0.52, (0.9, 0.6, 0.5), 10)
        k.block((0.0, 1.7, 24.45), (9.8, 3.4, 0.85), "wood speakers"); neon(k, [(-4.8, 3.62, 24.0), (4.8, 3.62, 24.0)], c, 0.03, n=(0, 0, 1))
        k.quad("props", (-1.25, 0.02, 18.9), (0, 1, 0), 3.4, 3.4, (0, 0, 1), k.cells_["rug"])
        with k.here(-1.25, 18.6):                                                # the armchair
            k.sofa(1.25, (0.62, 0.13, 0.12), seats=1); k.bx("leather", 1.02, 0.62, 0.20, 0, 0.74, -0.36, (0.62, 0.13, 0.12), rx=-10); [k.T("brass", octa((e * 0.5, 0.06, 0.36), 0.05)) for e in (-1, 1)]
            k.bones("sit", "crown", ((-0.52, 0.66, 0.22), (0.52, 0.66, 0.22)), (0, -6), "#ff5a4a", y=0.04)
        with k.here(0.0, 18.2):
            k.floor_lamp("#ffd9a8", 15.0, 7.0, 1.7)
        with k.here(-4.52, 15.75, yaw=90):
            k.bx("wood", 1.5, 0.62, 0.6, 0, 0, 0); k.round_card("turntable", (-0.3, 0.64, 0), (0, 1, 0), 0.26); k.block((0, 0.31, 0), (1.5, 0.62, 0.6), "wood cabinet"); goods(k, 0.4, 0.70, 0)
        for sg in (-1, 1):                                                       # the two bass cabinets, turned to the chair
            with k.here(4.02 * sg, 23.25, yaw=180 + 32 * sg):
                k.bx("black", 1.05, 2.30, 0.80, 0, 0, 0, (1.3, 1.1, 1.1)); [k.round_card("cone", (0, v, 0.41), (0, 0, 1), 0.46, 14) for v in (0.60, 1.68)]; k.block((0, 1.15, 0), (1.05, 2.30, 0.80), "wood speakers")
        for x, z, yw in ((-4.55, 21.8, 90), (4.55, 15.6, 270), (4.55, 21.3, 270)):
            with k.here(x, z, yaw=yw):
                k.shelf(1.9, 2.15, 0.42, cell="spines", tint=(1.0, 0.75, 0.7))
        k.drape((-2.45, 3.35, 12.78), (1, 0, 0), (0, 0, 1), 0.6, 3.2, (0.46, 0.07, 0.10)); k.drape((2.45, 3.35, 12.78), (1, 0, 0), (0, 0, 1), 0.6, 3.2, (0.46, 0.07, 0.10)); k.T("brass", rod((-2.9, 3.40, 12.78), (2.9, 3.40, 12.78), 0.025))
        k.chandelier((0.2, 3.3, 16.2), 4.45, 0.62, 5, "#ff9a7a", 9.0, 8.5); k.lamp((-3.0, 1.0, 22.6), c, 16.0, 8.0); k.lamp((3.0, 3.0, 22.4), c, 16.0, 8.0); k.lamp((3.6, 3.0, 13.8), c, 9.0, 7.0); k.lamp((-3.9, 3.2, 17.4), c, 9.0, 7.0); k.decal((2.9, 0, 20.2), (0, 1, 0), 1.6, "vinylbits:0", (0, 0, 1))
        k.picture_frame((-4.87, 2.5, 13.45), (1, 0, 0), 0.7, 0.7, "gold"); k.picture_frame((4.87, 2.6, 17.05), (-1, 0, 0), 0.8, 0.8, "cover5")
    care(k, -2.6, 20.9)


def archive(k):
    k.on(DECK); lit("archive"); c = LIGHT["archive"]

    def stand(x, z, yw, seed, w=2.0):
        with k.here(x, z, yaw=yw):
            m_ = int(round(w / 0.62))
            for e in (-1, 1):
                k.bx("steel", 0.10, 2.35, 0.62, e * w / 2, 0, 0, (0.60, 0.72, 0.80))
            for q in range(4):
                k.bx("steel", w, 0.06, 0.62, 0, 0.08 + q * 0.75, 0, (0.60, 0.72, 0.80))
            for q in range(3):
                for i in range(m_):
                    if (i + q * 2 + seed) % 8 == 7:
                        continue
                    disc3(k, ((i - (m_ - 1) / 2) * 0.62, 0.45 + q * 0.75, 0), (0.18 * ((i + q) % 3 - 1), 0, 1), 0.295, "stamper", 12, (1.15, 1.2, 1.25))
            k.block((0, 1.15, 0), (w + 0.05, 2.3, 0.62), "metal rack")
    with k.here():
        for x, z, yw, sd in ((-8.75, 20.6, 0, 1), (-8.40, 16.5, 0, 2), (-15.6, 20.7, 0, 3), (-15.8, 15.2, 90, 4), (-12.2, 21.7, 0, 5)):
            stand(x, z, yw, sd, 3.0 if sd == 2 else 2.0)
        with k.here(-11.4, 13.25, yaw=0):                                       # the archivist's table: one stamper under a lens
            k.table(1.7, 0.75, 0.86, "steel", (0.8, 0.95, 1.05)); disc3(k, (-0.35, 0.90, 0), (0, 1, 0.04), 0.30, "stamper", 14, (1.3, 1.35, 1.4)); k.T("steel", mf.tube([(0.35, 0.86, -0.2), (0.35, 1.45, -0.2), (-0.2, 1.55, 0)], 0.02, 5, False)); k.T("brass", mf.torus(0.16, 0.02, 12, 3).move(-0.32, 1.42, 0)); k.glass((-0.32, 1.42, 0), (0, 1, 0.01), 0.28, 0.28, (0.8, 0.95, 1.0), 0.25); goods(k, 0.45, 0.93, 0.05)
        for i in range(8):                                                      # masters on the wall, like shields
            x = -16.6 + i * 1.35
            if x < -6.4:
                k.round_card("stamper", (x, 2.75 + 0.35 * (i % 2), 22.36), (0, 0, -1), 0.46, 14, (1.1, 1.2, 1.3))
        for z in (18.4, 20.6):
            k.round_card("stamper", (-17.36, 2.2, z), (1, 0, 0), 0.75, 18, (1.1, 1.2, 1.3))
        for x, z, p in ((-15.2, 17.4, 14.0), (-10.4, 18.9, 14.0), (-6.4, 14.6, 13.0), (-13.4, 20.3, 11.0)):
            bay(k, x, z, c, p, 9.0, tint=(0.8, 1.2, 1.4))
        k.glow(mf.box(3.0, 0.05, 0.08).move(-9.6, 4.36, 13.6), "#dff6ff", 1.2); k.lamp((-9.6, 4.0, 13.8), "#dff6ff", 6.0, 7.0); k.decal((-14.0, 0, 16.4), (0, 1, 0), 1.6, "shards", (0, 0, 1)); poster(k, "eyeposter", -5.16, 1.9, 21.3, (-1, 0, 0), 0.95)
    care(k, -6.4, 18.4)


def canteen(k):
    k.on(DECK); lit("canteen"); c = LIGHT["canteen"]
    with k.here():
        k.bx("white", 7.6, 0.98, 0.85, 12.4, 0, 20.45, (0.62, 0.78, 0.30)); k.bx("steel", 7.8, 0.07, 1.0, 12.4, 0.98, 20.45); k.block((12.4, 0.52, 20.45), (7.7, 1.05, 0.95), "metal counter")
        for i, (x, col) in enumerate(((9.6, "#ff5a18"), (11.0, "#ff8a1e"), (13.9, "#ff5a18"))):       # pots of hot wax
            k.T("steel", mf.cylinder(0.34, 0.42, 12, False).move(x, 1.05, 20.45), (0.9, 0.9, 0.95)); k.glow(mf.disc(0.32, 12).move(x, 1.42, 20.45), col, 1.1); k.halo((x, 1.55, 20.45), 0.6, col, 0.32); k.lamp((x, 1.75, 20.45), col, 4.0, 4.0); steam(k, (x, 1.45, 20.45), (x + 0.1, 2.9, 20.5), 0.16, 0.5, 0.16, "#ffd2a0"); [k.glow(rod((x + e, 1.46, 20.12), (x + e, 1.28 - 0.1 * (e > 0), 20.09), 0.03), col, 1.0) for e in (-0.12, 0.10)]
        with k.here(12.4, 21.35, yaw=180):                                       # the cook
            k.bones("stand", "chef", ((-0.50, 1.55, 0.35), (0.22, 1.26, 0.55)), (10, 6), "#ffd23a", coat=(0.93, 0.93, 0.88)); k.T("steel", rod((0.22, 1.22, 0.56), (0.24, 1.60, 0.62), 0.016)); hotdisc(k, (-0.52, 1.72, 0.42), (0.1, 1, 0.25), 0.28, 0.9, 10, False)
        k.card("bottles", (12.6, 1.95, 22.36), (0, 0, -1), 3.6, 1.6); k.bx("wood", 3.8, 0.08, 0.3, 12.6, 1.05, 22.25); k.card("cover3", (9.6, 2.5, 22.36), (0, 0, -1), 1.1, 1.1); k.card("pizza" if "pizza" in PROPS else "cover6", (15.8, 2.5, 22.36), (0, 0, -1), 1.1, 1.1)
        for x, z, n in ((16.25, 16.0, 3), (8.2, 17.35, 3)):
            with k.here(x, z):
                k.round_table(0.55, 0.76, None, "steel", (0.9, 0.95, 0.8)); disc3(k, (0.05, 0.79, 0.02), (0, 1, 0.02), 0.30, "disc%d" % (n % 4)); goods(k, -0.1, 0.84, 0.1) if x > 10 else k.bottle(0.3, 0.76, 0.1, (0.9, 0.5, 0.1))
                for q in range(n):
                    a = q * 2.1 + x; 
                    with k.here(0.92 * math.sin(a), 0.92 * math.cos(a)):
                        k.stool(0.48, (0.86, 0.30, 0.14))
        with k.here(10.75, 15.3):                                                # a wall of glass bricks with a bench on each side
            k.bx("white", 3.7, 0.95, 0.26, 0, 0, 0, (0.62, 0.78, 0.30)); k.bx("steel", 3.8, 0.06, 0.34, 0, 0.95, 0); k.bx("steel", 3.8, 0.08, 0.30, 0, 2.12, 0)
            for i in range(9):
                for j in range(3):
                    q = 0.55 + 0.45 * (((i * 5 + j * 3) % 7) / 6); k.bx("steel", 0.39, 0.36, 0.16, -1.64 + i * 0.41, 1.02 + j * 0.37, 0, np.array((0.80, 1.15, 0.55)) * (0.75 + 0.6 * q))
            [k.card("cover%d" % (i + (0 if sg > 0 else 4)), (-1.2 + i * 0.8, 0.50, sg * 0.14), (0, 0, sg), 0.62, 0.62) for i in range(4) for sg in (-1, 1)]; k.block((0, 1.1, 0), (3.7, 2.2, 0.30), "glass bricks")
        with k.here(5.65, 15.2, yaw=90):                                         # the machine that sells the same record for ever
            k.bx("white", 1.25, 2.05, 0.75, 0, 0, 0, (0.85, 0.25, 0.18)); k.card("jars", (0, 1.38, 0.38), (0, 0, 1), 1.0, 0.95); k.card("heartshow", (0, 0.55, 0.38), (0, 0, 1), 0.5, 0.42, mat="screen"); neon(k, [(-0.56, 0.2, 0.40), (-0.56, 1.9, 0.40), (0.56, 1.9, 0.40), (0.56, 0.2, 0.40)], "#ff5a9a", 0.016); k.block((0, 1.02, 0), (1.25, 2.05, 0.75), "metal machine"); k.lamp((0, 1.4, 0.9), "#ff8ab0", 3.5, 4.5)
        for x, z, p in ((7.6, 14.4, 8.5), (14.4, 14.2, 8.5), (16.3, 18.6, 8.5), (10.6, 18.6, 8.5)):
            bay(k, x, z, c, p, 9.0, tint=(0.7, 1.2, 0.4))
        k.lamp((12.4, 3.8, 21.8), "#fff6c0", 6.0, 6.0); poster(k, "cover2", 17.36, 1.9, 17.6, (-1, 0, 0), 1.0); poster(k, "cover7", 17.36, 1.9, 14.3, (-1, 0, 0), 1.0); k.decal((11.0, 0, 15.2), (0, 1, 0), 1.7, "splat:0", (0, 0, 1), tint=rgb("#ff7a1a"))
    care(k, 7.0, 18.4)


def hopper(k):
    k.on(DECK); lit("hopper"); c = LIGHT["hopper"]
    with k.here():
        with k.here(18.75, 9.35):                                                # the hopper stands over the chute and spits
            for x in (-1.25, 1.25):
                for z in (-1.1, 1.1):
                    k.bx("steel", 0.18, 2.6, 0.18, x, 0, z, (0.75, 0.6, 0.95))
            m = mf.lathe([(0.42, 0.0), (1.75, 1.35), (1.75, 2.05)], 4, cap_ends=False, smooth=False).rotate(y=45).move(0, 1.75, 0); k.B("plate", m, (0.88, 0.72, 1.15)); m = mf.lathe([(1.70, 0.0), (1.70, 0.02)], 4, cap_ends=False).rotate(y=45); k.B("pellets", mf.plane(2.3, 2.3).move(0, 3.62, 0), (1.5, 1.5, 1.8)); k.bx("steel", 0.72, 0.30, 0.72, 0, 1.50, 0, (0.9, 0.8, 1.0)); handwheel(k, (0.55, 1.65, 0), (1, 0, 0), 0.22)
            k.B("pellets", mf.tube([(0, 1.5, 0), (0, 0.9, -0.35), (0, 0.35, -1.2)], 0.26, 7, False), (1.4, 1.4, 1.7)); [k.bx("steel", 2.7, 0.10, 0.14, 0, 2.55, z, (0.75, 0.6, 0.95)) for z in (-1.1, 1.1)]; k.block((0, 2.6, 0), (2.7, 2.2, 2.4), "metal hopper"); [k.block((x, 0.75, z), (0.24, 1.5, 0.24), "metal leg") for x in (-1.25, 1.25) for z in (-1.1, 1.1)]
            for e in (-1, 1):
                k.glow(mf.disc(0.17, 10).rotate(x=-90).move(e * 0.50, 3.45, -1.262), "#ffe08a", 1.1); k.glow(mf.disc(0.07, 8).rotate(x=-90).move(e * 0.46, 3.40, -1.275), "#120816"); k.bx("black", 0.5, 0.09, 0.08, e * 0.5, 3.66, -1.27, (1.5, 1.2, 1.4), rz=-e * 14)
            k.lamp((0, 1.2, -2.0), c, 8.0, 6.0)
        s_ = 2.42
        sacks(k, 11.92, 10.55, 8, (1.0, 0.9, 1.15)); sacks(k, 10.95, 1.5, 2, (1.0, 0.9, 1.15)); goods(k, 10.95, 0.60, 1.5)
        with k.here(12.45, 7.6, yaw=90):                                         # a bin of colored pellets
            k.bx("white", 1.65, 2.0, 0.62, 0, 0, 0, (0.55, 0.38, 0.78)); k.card("jars", (0, 1.25, 0.31), (0, 0, 1), 1.5, 1.0); k.card("jars", (0, 1.25, -0.31), (0, 0, -1), 1.5, 1.0); k.B("pellets", mf.box(1.5, 0.10, 0.5).move(0, 1.97, 0), (1.5, 1.4, 1.9)); k.block((0, 1.0, 0), (1.65, 2.05, 0.62), "metal bin")
        with k.here(16.95, 9.35, yaw=270):                                       # its switch box and ladder
            k.bx("steel", 0.9, 1.9, 0.34, 0, 0, 0, (0.8, 0.7, 1.0)); k.card("breaker", (0, 1.15, 0.17), (0, 0, 1), 0.7, 1.3); k.block((0, 0.95, 0), (1.6, 1.9, 0.6), "metal panel"); k.rods("steel", [((e * 0.24, 0, -0.3), (e * 0.24, 3.9, -0.3)) for e in (-1, 1)] + [((-0.24, 2.0 + 0.3 * i, -0.3), (0.24, 2.0 + 0.3 * i, -0.3)) for i in range(6)], 0.02)
        with k.here(21.6, 1.7, yaw=270):                                         # a bucket chain that lifts the pellets
            k.bx("white", 1.2, 4.2, 0.7, 0, 0, 0, (0.52, 0.34, 0.72)); [(k.bx("white", 0.66, 0.34, 0.26, 0, 0.45 + 0.8 * i, 0.47, (1.25, 0.86, 0.12), rx=-12), k.B("pellets", octa((0, 0.82 + 0.8 * i, 0.50), 0.26, 0.10), (1.6, 1.5, 1.9))) for i in range(5)]; [k.bx("black", 0.09, 4.2, 0.10, e * 0.42, 0, 0.38, (1.5, 1.2, 1.7)) for e in (-1, 1)]; k.block((0, 2.1, 0), (1.2, 4.2, 0.9), "metal elevator")
        with k.here(21.6, 5.4, yaw=270):
            k.bones("sit", "bell", ((-0.25, 0.80, 0.40), (0.30, 1.35, 0.25)), (20, 0), "#c9a2ff", coat=(0.30, 0.20, 0.50)); k.boxed(0.98, 0.42, 0.62, "sack", 0, 0.02, -0.05, (1.0, 0.9, 1.15)); k.block((0, 0.25, 0), (0.9, 0.5, 0.6), "cloth sacks")
        for x, z, p in ((13.6, 9.4, 11.0), (13.4, 3.8, 11.0), (21.2, 11.3, 9.0), (20.8, 3.0, 9.0), (16.2, 1.6, 9.0)):
            bay(k, x, z, c, p, 9.0, tint=(1.0, 0.7, 1.5))
        k.card("hazard", (18.75, 0, 7.72), (0, 1, 0), 2.9, 0.26, up=(0, 0, 1), off=0.018); [k.card("hazard", (x, 0, 5.0), (0, 1, 0), 5.4, 0.26, up=(1, 0, 0), off=0.018) for x in (17.3, 20.2)]; k.decal((15.4, 0, 6.0), (0, 1, 0), 1.7, "vinylbits:1", (0, 0, 1)); k.decal((22.36, 2.3, 9.2), (-1, 0, 0), 1.7, "ringbolt", tint=rgb("#e0c8ff"))
    care(k, 13.7, 6.3)


def lockers(k):
    k.on(DECK); lit("lockers"); c = LIGHT["lockers"]; g = np.random.default_rng(8)

    def row(x, z, yw, n, both=False, open_=()):
        with k.here(x, z, yaw=yw):
            w = 0.52 * n; k.bx("steel", w, 2.0, 0.52 if not both else 0.9, 0, 0.06, 0, (0.66, 0.92, 0.80)); k.bx("steel", w + 0.06, 0.06, 0.58 if not both else 0.96, 0, 2.06, 0, (0.5, 0.7, 0.6))
            for i in range(n):
                for sg in ((1, -1) if both else (1,)):
                    if i in open_ and sg == 1:
                        k.quad("plain", (-w / 2 + 0.26 + i * 0.52, 1.06, 0.274 if not both else 0.464), (0, 0, 1), 0.44, 1.86, tint=(0.03, 0.05, 0.05)); a = math.radians(68); k.quad("props", (-w / 2 + i * 0.52 + 0.25 * math.cos(a) + 0.02, 1.06, (0.26 if not both else 0.45) + 0.25 * math.sin(a)), (math.sin(a), 0, -math.cos(a)), 0.50, 1.9, uv=k.cells_["locker"], tint=(0.7, 1.0, 0.85)); k.quad("props", (-w / 2 + i * 0.52 + 0.25 * math.cos(a) + 0.01, 1.06, (0.26 if not both else 0.45) + 0.25 * math.sin(a)), (-math.sin(a), 0, math.cos(a)), 0.50, 1.9, uv=k.cells_["locker"], tint=(0.7, 1.0, 0.85))
                    else:
                        k.card("locker", (-w / 2 + 0.26 + i * 0.52, 1.06, sg * (0.26 if not both else 0.45)), (0, 0, sg), 0.50, 1.9, tint=np.array((0.78, 1.08, 0.94)) * g.uniform(0.85, 1.1))
            k.block((0, 1.05, 0), (w, 2.1, 0.55 if not both else 0.92), "metal locker")
    with k.here():
        row(13.5, -6.3, 0, 5, True, (1,)); row(19.6, -6.0, 270, 8, False, (2, 6)); row(11.9, -0.42, 180, 3, False, (0,)); row(14.75, -12.05, 0, 4, False, (3,))
        for i, z in enumerate((-10.6, -9.5, -8.4, -4.1, -3.0, -1.9)):           # the night shift: overalls with somebody still inside
            col = ((0.78, 0.42, 0.14), (0.20, 0.34, 0.52), (0.62, 0.62, 0.30))[i % 3]
            with k.here(10.62, z, yaw=90 + g.uniform(-14, 14), up=0.42):
                k.T("steel", rod((0, 1.72, -0.32), (0, 1.72, 0.02), 0.018)); k.P(mf.box(0.05, 0.12, 0.04).move(0, 1.60, 0), (0.3, 0.3, 0.3)); k.bones("stand", (None, "bell", "shades")[i % 3] if i % 2 == 0 else None, ((-0.34, 0.72, 0.06), (0.34, 0.76, 0.10)), (g.uniform(-25, 25), 24), "#4dffa6", coat=col) if i % 2 == 0 else (k.B("cloth", mf.lathe([(0.16, 0.95), (0.22, 1.2), (0.21, 1.42), (0.08, 1.54)], 8, cap_ends=False).scale(1, 1, 0.45), col), [k.B("cloth", mf.tube([(e * 0.10, 1.0, 0), (e * 0.12, 0.5, 0.03), (e * 0.12, 0.05, 0.0)], 0.085, 5, False), np.asarray(col) * 0.85) for e in (-1, 1)], [k.B("cloth", mf.tube([(e * 0.20, 1.44, 0), (e * 0.30, 1.1, 0.03), (e * 0.29, 0.74, 0.06)], 0.06, 5, False), np.asarray(col) * 0.95) for e in (-1, 1)])
        k.T("steel", rod((10.35, 2.16, -11.3), (10.35, 2.16, -7.6), 0.03)); k.T("steel", rod((10.35, 2.16, -4.9), (10.35, 2.16, -1.2), 0.03))
        with k.here(17.6, -8.6, yaw=90):
            k.bx("wood", 2.4, 0.08, 0.36, 0, 0.44, 0); [k.bx("steel", 0.07, 0.44, 0.32, x, 0, 0) for x in (-1.0, 1.0)]; k.block((0, 0.26, 0), (2.4, 0.52, 0.36), "wood bench"); goods(k, 0.4, 0.58, 0)
        for x, z, p in ((13.2, -9.6, 9.0), (13.2, -3.4, 9.0), (18.3, -5.2, 8.0), (18.3, -10.9, 8.0)):
            bay(k, x, z, c, p, 9.0, tint=(0.6, 1.4, 1.0))
        k.lamp((11.3, 3.2, -6.2), "#e8fff4", 6.0, 6.0); k.decal((15.2, 0, -5.2), (0, 1, 0), 1.6, "boots", (0, 0, 1)); k.decal((19.86, 2.9, -1.6), (-1, 0, 0), 1.5, "eyemark", tint=rgb("#4dffa6")); k.decal((16.2, 2.9, -0.16), (0, 0, -1), 1.6, "damp")
    care(k, 15.6, -9.4)


def inspection(k):
    k.on(DECK); lit("inspection"); c = LIGHT["inspection"]; g = np.random.default_rng(4)
    with k.here():
        k.bx("wood", 0.10, 3.5, 7.7, 22.30, 0.35, -19.2, (0.55, 0.50, 0.50))         # forty turntables, all of them turning
        for j in range(5):
            for i in range(8):
                z = -22.75 + i * 1.01; y = 0.78 + j * 0.68; k.card("turntable", (22.24, y, z), (-1, 0, 0), 0.90, 0.60, tint=np.ones(3) * g.uniform(0.85, 1.15)); (k.glow(octa((22.20, y - 0.20, z + 0.34), 0.022), ("#ff4a2a", "#6dff9a", "#ffd23a")[(i + j) % 3], 1.2) if (i + 2 * j) % 3 == 0 else None)
        for j in range(6):
            k.bx("steel", 0.20, 0.04, 7.8, 22.22, 0.44 + j * 0.68, -19.2)
        for x, z, yw, w in ((13.2, -24.35, 0, 2.6), (16.6, -24.35, 0, 2.6), (10.75, -20.6, 90, 2.6)):         # light tables
            with k.here(x, z, yaw=yw):
                k.bx("white", w, 0.84, 0.95, 0, 0, 0, (0.72, 0.76, 0.86)); k.bx("steel", w + 0.08, 0.05, 1.03, 0, 0.84, 0); [k.card("lightbox", (e * w / 4, 0.90, 0), (0, 1, 0), w / 2 - 0.08, 0.90, up=(0, 0, -1), mat="screen") for e in (-1, 1)]; k.block((0, 0.45, 0), (w, 0.9, 0.95), "glass table"); k.lamp((0, 1.35, 0.2), "#eaf0ff", 7.0, 6.5); k.halo((0, 1.0, 0), 1.0, "#eef4ff", 0.20, (0, 1, 0.3))
        goods(k, 13.8, 0.98, -24.3)
        with k.here(15.0, -23.55, yaw=180):
            k.stool(0.50); k.bones("sit", None, ((-0.25, 0.98, 0.42), (0.28, 1.18, 0.30)), (12, 22), "#9ad0ff", coat=(0.92, 0.94, 0.98))
        for x, z, n, cell in ((10.14, -16.6, (1, 0, 0), "stamper"), (10.14, -23.8, (1, 0, 0), "stamper")):
            k.round_card(cell, (x, 2.2, z), n, 0.62, 16)
        with k.here(13.95, -15.35, yaw=135):
            k.shelf(3.0, 2.2, 0.42, cell="spines", tint=(0.9, 0.92, 1.0)); k.quad("props", (0, 1.1, -0.215), (0, 0, -1), 2.9, 2.0, uv=k.cells_["spines"])
        for x, z, p in ((12.4, -15.0, 9.0), (12.2, -22.4, 8.0), (20.9, -16.4, 9.0), (18.4, -23.4, 8.0), (17.4, -14.2, 8.0)):
            bay(k, x, z, c, p, 9.5)
        for z in (-17.36, -22.64):
            k.card("hazard", (17.5, 0, z), (0, 1, 0), 5.3, 0.24, up=(0, 0, 1), off=0.018)
        k.card("hazard", (14.86, 0, -20.0), (0, 1, 0), 5.0, 0.24, up=(1, 0, 0), off=0.018); k.decal((13.4, 0, -18.2), (0, 1, 0), 1.6, "vinylbits:0", (0, 0, 1)); k.decal((14.0, 2.4, -24.86), (0, 0, 1), 1.6, "tapex")
    care(k, 12.9, -20.9)


def loft(k):
    k.on(DECK); lit("loft"); c = LIGHT["loft"]; cells = ["cover%d" % i for i in range(8)] + ["bolt", "eyeposter", "handposter"]
    with k.here():
        for z, x0, x1, n, sd, w in ((-14.4, -4.2, 4.4, 5, 1, 1.35), (-16.4, -4.6, 9.4, 8, 2, 1.45), (-18.6, -4.6, 1.8, 4, 3, 1.35), (-20.6, -4.4, 1.9, 4, 4, 1.45), (-21.9, -4.4, 2.0, 4, 5, 1.2), (-20.3, 7.9, 9.7, 1, 6, 1.4)):
            sheets(k, x0, x1, 3.72 - 0.10 * (sd % 3), z, n, 40 + sd, cells, w)
        web(k, [(5.0, -3.0, -19.6), (5.0, 1.0, -19.6), (5.0, 3.62, -19.6)], 1.5, "labels", axis="x"); web(k, [(5.0, 3.62, -19.6), (5.0, 3.62, -20.7), (5.0, 1.2, -20.7), (5.0, -0.4, -20.7)], 1.5, "labels", axis="x")
        k.T("steel", mf.cylinder(0.12, 2.2, 9).rotate(z=90).move(6.1, 3.52, -19.65)); k.T("steel", mf.cylinder(0.12, 2.2, 9).rotate(z=90).move(6.1, 3.52, -20.65)); [k.bx("steel", 0.14, 4.4, 0.14, x, 0, -17.25, (0.9, 0.6, 0.7), "box") for x in (2.25, 7.75)]; [k.T("steel", mf.beam((x, 4.3, -17.2), (x, 4.3, -22.4), 0.16, 0.16), (0.9, 0.6, 0.7)) for x in (2.25, 7.75)]
        for a, b in (((2.4, -17.36), (3.9, -17.36)), ((6.1, -17.36), (7.6, -17.36))):
            k.block(((a[0] + b[0]) / 2, 0.55, a[1]), (1.5, 1.1, 0.10), "metal rail"); [k.T("black", rod((a[0], v, a[1]), (b[0], v, b[1]), 0.03), (2.4, 1.0, 1.4)) for v in (0.55, 1.05)]; [k.T("black", rod((x, 0, a[1]), (x, 1.08, a[1]), 0.04), (2.4, 1.0, 1.4)) for x in (a[0], b[0])]
        with k.here(-0.25, -17.45):                                              # a poster too big for any wall, on an easel
            k.bx("ply", 2.7, 2.36, 0.10, 0, 0.16, 0, (0.9, 0.7, 0.75)); k.card("handposter", (0, 1.34, 0.055), (0, 0, 1), 2.5, 2.2); k.card("cover4", (0, 1.34, -0.055), (0, 0, -1), 2.5, 2.2); [k.T("wood", mf.beam((x, 0.0, e * 0.20), (x, 2.5, 0.0), 0.09, 0.09)) for x in (-1.15, 1.15) for e in (-1, 1)]; k.block((0, 1.25, 0), (2.7, 2.5, 0.2), "wood easel")
        with k.here(4.25, -16.65):                                               # the print cabinet
            rack(k, 2.6, 2.15, 0.55, ["labels", "cover3", "cover5", "labels", "cover1", "cover4", "cover7"], (1.0, 0.72, 0.82), rows=4)
        with k.here(9.3, -18.0, yaw=270):
            k.table(1.7, 0.8, 0.86, "wood", (1.1, 0.8, 0.9)); k.card("cover0", (-0.3, 0.875, 0), (0, 1, 0), 0.6, 0.6, up=(0, 0, 1), spin=10); goods(k, 0.45, 0.92, 0)
        with k.here(-3.4, -17.5, yaw=30):
            k.bx("ply", 0.9, 0.5, 0.7, 0, 0, 0, (1.0, 0.8, 0.85)); k.block((0, 0.25, 0), (0.9, 0.5, 0.7), "wood crate"); [k.P(mf.cylinder(0.09, 0.2, 8).move(-0.2 + 0.2 * i, 0.5, 0.05 * i), rgb(q)) for i, q in enumerate(("#ff2f8e", "#18b8d8", "#ffcf1f"))]
        for x, z, p in ((-3.0, -15.4, 9.5), (2.6, -15.4, 9.5), (8.4, -15.0, 9.5), (-1.6, -19.6, 10.0), (0.8, -21.3, 8.5), (8.9, -21.4, 9.0)):
            bay(k, x, z, c if x != 2.6 else "#ffe0ee", p, 8.5, 4.02, tint=(1.4, 0.7, 1.0), r=0.24)
        k.decal((-1.0, 0, -14.2), (0, 1, 0), 1.8, "confetti", (0, 0, 1)); k.decal((8.6, 0, -14.6), (0, 1, 0), 1.4, "splat:2", (0, 0, 1), tint=rgb("#18b8d8")); k.decal((-4.86, 2.0, -19.4), (1, 0, 0), 2.0, "lath:0")
    care(k, 8.8, -15.9)


def office(k):
    k.on(DECK); lit("office"); c = LIGHT["office"]; w = (0.95, 0.75, 0.62)
    with k.here():
        with k.here(-12.0, -8.75, yaw=270):                                      # the boss sits with the back to the hall and counts
            k.bx("wood", 2.1, 0.74, 0.95, 0, 0, 0.35, w); k.bx("wood", 2.3, 0.07, 1.1, 0, 0.74, 0.35, w); k.bx("leather", 1.9, 0.015, 0.8, 0, 0.81, 0.35, (0.16, 0.34, 0.24)); k.block((0, 0.40, 0.35), (2.2, 0.82, 1.0), "wood desk")
            k.bones("sit", "top", ((-0.36, 0.92, 0.42), (0.34, 1.18, 0.34)), (-8, 10), "#ff4a2a", coat=(0.52, 0.09, 0.10)); k.bx("leather", 0.72, 1.25, 0.16, 0, 0.36, -0.28, (0.34, 0.12, 0.10)); k.bx("leather", 0.70, 0.12, 0.62, 0, 0.38, 0.02, (0.34, 0.12, 0.10)); [k.T("brass", mf.cylinder(0.07, 0.03 + 0.03 * (i % 3), 8).move(-0.75 + 0.16 * i, 0.82, 0.55)) for i in range(4)]; k.table_lamp(0.82, "#8affa0", 4.0, 5.0, x=0.82, z=0.2); goods(k, 0.25, 0.90, 0.62)
        with k.here(-19.55, -7.0, yaw=90):                                       # cabinets with too many drawers
            [(k.bx("steel", 0.62, 1.5, 0.62, x, 0, 0, (0.72, 0.62, 0.48)), [k.bx("steel", 0.54, 0.40, 0.04 + (0.35 if (i, q) in ((1, 2), (2, 0)) else 0), x, 0.06 + q * 0.47, 0.32 + (0.17 if (i, q) in ((1, 2), (2, 0)) else 0), (0.86, 0.74, 0.58)) for q in range(3)]) for i, x in enumerate((-1.62, -0.97, -0.32, 0.33, 0.98, 1.63))]; k.block((0, 0.85, 0), (3.9, 1.7, 0.65), "metal cabinet"); [k.boxed(0.5, 0.34, 0.4, "carton", x, 1.5, 0, ry=x * 9) for x in (-1.5, 0.4, 1.2)]
        with k.here(-17.6, -11.9, yaw=0):
            k.sofa(2.0, (0.30, 0.16, 0.10)); 
        for i, (x, cell) in enumerate(((-19.0, "gold"), (-17.9, "cover2"), (-16.8, "disc3"), (-15.7, "cover6"))):
            k.picture_frame((x, 2.45 + 0.12 * (i % 2), -12.36), (0, 0, 1), 0.78, 0.78, cell, (-3, 2, -8, 3)[i])
        k.picture_frame((-19.87, 2.6, -9.6), (1, 0, 0), 1.25, 1.25, "bones"); k.picture_frame((-17.2, 2.4, -2.64), (0, 0, -1), 0.9, 0.9, "cat"); k.picture_frame((-11.6, 2.4, -2.64), (0, 0, -1), 0.8, 0.8, "gold", 4)
        k.chandelier((-14.6, 3.3, -8.9), 4.45, 0.8, 6, "#ffc27a", 13.0, 10.0); k.sconce((-19.87, 2.3, -4.1), (1, 0, 0), c, 6.0, 7.0); k.sconce((-14.0, 2.4, -12.36), (0, 0, 1), c, 6.0, 7.0); k.sconce((-10.14, 2.4, -5.6), (-1, 0, 0), c, 5.0, 6.5); k.sconce((-15.6, 2.4, -2.64), (0, 0, -1), c, 5.0, 6.5)
        k.decal((-12.8, 0, -4.6), (0, 1, 0), 1.6, "cards", (0, 0, 1)); k.decal((-17.8, 0, -8.6), (0, 1, 0), 1.7, "cards", (0, 0, 1), 60)
        with k.here(-10.6, -11.9, yaw=315):
            k.palm(1.7, True, seed=9)
    care(k, -17.6, -4.9)


# =============================================================================================== the basement strip
def pump(k):
    k.on(PIT); lit("pump"); c = LIGHT["pump"]; g = np.random.default_rng(7)
    with k.here():
        k.quad("wet", (-8.75, 0.10, 17.5), (0, 1, 0), 12.4, 9.9, (0, 0, 1), tint=(1.45, 2.80, 1.85)); [k.glow(mf.torus(r_ * (1 + 0.5 * q), 0.012, 16, 3).scale(1, 0.4, 1).move(x, 0.108, z), "#7dffae", 0.62 - 0.17 * q) for x, z, r_ in ((-10.0, 20.2, 0.42), (-10.5, 20.6, 0.24), (-6.6, 15.2, 0.36), (-12.7, 16.4, 0.30), (-3.9, 19.4, 0.34)) for q in range(3)]
        with k.here(-6.25, 18.75, yaw=270):                                      # the pump still turns, under water or not
            k.bx("white", 3.2, 0.5, 1.9, 0, 0, 0, (0.24, 0.46, 0.30)); k.T("white", mf.sphere(0.5, 12, 7).scale(1.7, 1.5, 1.5).move(-0.7, 1.15, 0), (0.30, 0.66, 0.40)); k.T("steel", mf.cylinder(0.30, 1.6, 10).move(-0.7, 1.7, 0), (0.9, 0.9, 0.8)); cuff(k, (-0.7, 2.1, 0), "y", 0.42); pipe(k, [(-0.7, 3.2, 0), (-0.7, 3.9, 0), (-0.7, 4.1, 0.6), (-0.7, 4.1, 3.4)], 0.22, (0.75, 0.95, 0.75), 8)
            k.T("white", mf.torus(0.98, 0.10, 20, 5).rotate(x=90).move(0.95, 1.45, 0.52), (0.86, 0.24, 0.16)); [k.T("white", rod((0.95, 1.45, 0.52), (0.95 + 0.95 * math.cos(a), 1.45 + 0.95 * math.sin(a), 0.52), 0.05), (0.86, 0.24, 0.16)) for a in np.arange(5) * 1.2566]; k.T("steel", mf.cylinder(0.12, 1.2, 8).rotate(x=90).move(0.95, 1.45, -0.55))
            k.T("brass", mf.torus(0.34, 0.05, 12, 3).rotate(x=90).move(-0.7, 1.35, 0.72)); k.round_card("clock", (-0.7, 1.35, 0.74), (0, 0, 1), 0.32, 12); k.block((0, 1.1, 0), (3.2, 2.2, 1.7), "metal pump"); k.lamp((0.2, 2.6, 1.6), "#d8ffe0", 7.0, 6.5)
        for x, z, a in ((-11.6, 14.9, 0.3), (-9.4, 21.6, 2.0), (-13.4, 18.4, 1.1), (-4.2, 14.8, 0.0)):   # records float
            k.round_card("disc%d" % (int(a * 10) % 4), (x, 0.12, z), (0, 1, 0), 0.40, 12)
        for z in (14.0, 20.8):
            pipe(k, [(-14.7, 0.9, z - 0.9), (-14.7, 0.9, z + 0.9)], 0.16, (0.7, 0.95, 0.7)); pipe(k, [(-14.7, 0.9, z), (-14.7, 4.4, z)], 0.16, (0.7, 0.95, 0.7)); handwheel(k, (-14.45, 1.9, z), (1, 0, 0), 0.30, (0.95, 0.75, 0.15))
        with k.here(-13.9, 16.4, yaw=90):
            crate(k, 1.1, 0.75, 0.8, 0, 0, 5, tint=(0.7, 0.85, 0.65)); goods(k, 0, 0.84, 0)
        k.light_beam((-10.0, 4.4, 20.0), (-10.0, 0.2, 20.0), 0.7, 1.0, LIGHT["plating"], 0.26); k.lamp((-10.0, 3.6, 20.0), LIGHT["plating"], 9.0, 7.0); [k.glow(rod((-10.0 + e, 4.4, 20.2 - e), (-10.0 + e, 2.2 - e, 20.2 - e), 0.012), "#a6ff5a", 0.9) for e in (-0.5, 0.2, 0.55)]
        for x, z, p in ((-12.6, 14.2, 15.0), (-4.6, 15.4, 15.0), (-4.4, 21.4, 14.0), (-13.0, 21.4, 14.0)):
            bay(k, x, z, c, p, 9.0, tint=(0.6, 1.3, 0.7))
        k.decal((-8.6, 2.2, 22.36), (0, 0, -1), 2.6, "damp"); k.decal((-2.64, 2.2, 14.6), (-1, 0, 0), 2.0, "damp")
    care(k, -8.75, 14.0)


def ash(k):
    k.on(PIT); lit("ash"); c = LIGHT["ash"]
    with k.here():
        heap(k, "concrete", lambda X, Z: 0.62 - 0.60 * np.hypot((X - 16.5) / 1.2, (Z - 14.0) / 1.0) + 0.05 * np.sin(6 * X + 5 * Z), 15.1, 17.4, 12.8, 15.3, 0.4, (0.80, 0.66, 0.62), "gravel ash")
        for i in range(9):                                                      # the grate of the furnace in the ceiling: fire above, bars below
            k.T("black", mf.beam((9.0 + i * 0.36, 4.28, 16.2), (9.0 + i * 0.36, 4.28, 19.4), 0.14, 0.16), (1.6, 0.9, 0.7))
        k.card("embers", (10.45, 4.44, 17.8), (0, -1, 0), 3.2, 3.2, up=(0, 0, 1), mat="screen"); [k.bx("black", 3.6, 0.22, 0.20, 10.45, 4.22, z, (1.6, 0.9, 0.7)) for z in (16.1, 19.5)]; [k.bx("black", 0.20, 0.22, 3.6, x, 4.22, 17.8, (1.6, 0.9, 0.7)) for x in (8.72, 12.18)]
        k.lamp((10.45, 3.7, 17.8), c, 24.0, 10.0); k.halo((10.45, 4.1, 17.8), 2.2, "#ff6a1a", 0.32, (0, 1, 0.1)); [k.light_beam((x, 4.2, z), (x + 0.1, 0.3, z), 0.35, 0.65, "#ff8a3a", 0.18) for x, z in ((9.7, 17.0), (11.2, 18.6), (10.4, 17.8))]
        g = np.random.default_rng(11); [k.glow(octa((g.uniform(8.9, 12.0), g.uniform(0.2, 3.9), g.uniform(16.4, 19.3)), g.uniform(0.012, 0.028)), "#ffb040", 1.3) for _ in range(26)]
        with k.here(9.0, 14.0, yaw=20):                                          # the ash cart
            m = mf.lathe([(0.55, 0.0), (0.85, 0.7)], 4, cap_ends=False, smooth=False).rotate(y=45).move(0, 0.35, 0); k.B("plate", m, (0.75, 0.50, 0.40)); k.B("concrete", mf.plane(1.05, 1.05).move(0, 0.95, 0), (0.8, 0.66, 0.62)); [k.T("black", mf.cylinder(0.24, 0.08, 10).rotate(z=90).move(e * 0.60 + 0.04, 0.24, z), (1.4, 1.1, 1.0)) for e in (-1, 1) for z in (-0.35, 0.35)]; k.bx("ply", 1.0, 0.05, 0.62, 0, 1.06, 0, (0.8, 0.6, 0.5)); k.block((0, 0.555, 0), (1.25, 1.11, 1.25), "metal cart"); goods(k, 0, 1.18, 0)
        [k.T("steel", mf.beam((x, 0.04, 13.0), (x + 0.6, 0.04, 19.6), 0.08, 0.08), (0.8, 0.6, 0.5)) for x in (12.6, 13.5)]; k.lamp((15.0, 3.0, 17.5), LIGHT["boiler"], 13.0, 8.0); bay(k, 14.2, 14.2, "#ffa04a", 14.0, 9.5); bay(k, 16.4, 18.9, "#ffa04a", 12.0, 8.5); k.decal((17.36, 2.0, 16.6), (-1, 0, 0), 2.4, "soot"); k.decal((9.4, 2.2, 19.86), (0, 0, -1), 2.4, "soot")
    care(k, 13.6, 16.0)


def pipes(k):
    k.on(PIT); lit("pipes"); c = "#ff9c5a"
    with k.here():
        for z, y, r, t in ((12.2, 3.9, 0.20, (1.1, 0.60, 0.42)), (12.25, 3.4, 0.13, (0.75, 0.90, 0.85)), (7.75, 4.05, 0.16, (0.95, 0.80, 0.45))):
            pipe(k, [(-17.3, y, z), (7.0, y, z)], r, t, 7); [cuff(k, (x, y, z), "x", r + 0.07) for x in (-14.0, -8.0, -2.2, 3.4)]
        for x, y, r, t in ((14.7, 3.9, 0.18, (1.1, 0.60, 0.42)), (14.75, 3.45, 0.11, (0.75, 0.90, 0.85))):
            pipe(k, [(x, y, 11.8), (x, y, 7.9)], r, t, 7)
        for x, z, n, q in ((-8.0, 12.25, (0, 0, -1), 0.30), (3.4, 12.25, (0, 0, -1), 0.30), (-14.0, 7.72, (0, 0, 1), 0.24)):
            pipe(k, [(x, 0.0, z), (x, 3.9, z)], 0.14, (1.1, 0.60, 0.42)); handwheel(k, (x, 1.5, z + n[2] * 0.26), n, q)
        with k.here(-15.9, 11.6, yaw=150):
            k.bones("sit", "bell", ((-0.30, 0.62, 0.30), (0.34, 0.70, 0.28)), (-10, 18), "#ff9c5a", coat=(0.28, 0.30, 0.22)); k.bx("ply", 0.6, 0.46, 0.5, 0, 0, -0.05, (0.8, 0.65, 0.55)); k.block((0, 0.4, 0), (0.6, 0.8, 0.6), "wood crate")
        crate(k, 0.9, 0.7, 0.7, 5.8, 12.0, 8, tint=(0.8, 0.65, 0.55)); goods(k, 5.8, 0.78, 12.0); barrel(k, 8.2, -1.8, (0.75, 0.30, 0.18)); barrel(k, 8.3, -1.1, (0.35, 0.40, 0.42)); goods(k, 8.2, 0.98, -1.8)
        for x, z, q in ((-14.6, 9.7, c), (-8.4, 9.9, c), (-3.6, 9.9, "#ffc08a"), (4.6, 9.9, c), (11.4, 9.7, c), (10.2, 3.6, c), (10.4, -0.6, "#ffc08a")):
            bay(k, x, z, q, 14.0, 9.0, 3.55, tint=(1.4, 0.8, 0.6))
        k.light_beam((0, 4.4, 10.0), (0, 0.2, 10.0), 0.65, 0.9, HOT, 0.28); k.lamp((0, 3.8, 10.0), HOT, 8.0, 6.5)
        for p, q in (((-8.1, 1.2, 12.1), (-7.4, 2.5, 11.0)), ((11.0, 0.1, 6.4), (11.1, 2.5, 6.6)), ((-17.2, 2.0, 8.4), (-16.0, 2.8, 8.9))):
            steam(k, p, q, 0.05, 0.6, 0.32)
        k.decal((-11.0, 0, 10.0), (0, 1, 0), 2.0, "damp", (0, 0, 1)); k.decal((9.0, 0, 8.6), (0, 1, 0), 2.0, "damp", (0, 0, 1)); poster(k, "handposter", -17.36, 1.8, 10.0, (1, 0, 0), 1.0)
    care(k, 8.8, 9.9)


def crypt(k):
    k.on(PIT); lit("crypt"); c = LIGHT["crypt"]; g = np.random.default_rng(3)
    with k.here():
        rings(k, 0.0, 2.5, [(2.3, (0.25, 0.20, 0.44)), (2.42, (0.72, 0.54, 0.98)), (2.75, (0.25, 0.20, 0.44)), (2.82, (0.62, 0.46, 0.86))])
        with k.here(-1.25, 1.25, yaw=0):                                         # a coffin full of hits
            O = [(-0.42, -1.25), (0.42, -1.25), (0.72, 0.45), (0.42, 1.25), (-0.42, 1.25), (-0.72, 0.45)]; k.B("concrete", mf.prism([(1.25 * a, 1.14 * b) for a, b in O], 0.34), (0.66, 0.62, 0.92)); n = len(O)
            for i in range(n):
                a, b = np.array(O[i]), np.array(O[(i + 1) % n]); k.T("wood", mf.beam((a[0], 0.62, a[1]), (b[0], 0.62, b[1]), 0.07, 0.58), (0.55, 0.40, 0.75))
            k.quad("plain", (0, 0.44, 0), (0, 1, 0), 1.1, 2.4, (0, 0, 1), tint=(0.35, 0.06, 0.16)); [disc3(k, (0.05 * (i % 3 - 1), 0.78 + 0.03 * (i % 2), -1.02 + i * 0.155), (0.08 * (i % 3 - 1), 0.30, 1), 0.33, "disc%d" % (i % 4), 9, (1.4, 1.3, 1.5)) for i in range(14)]; k.block((0, 0.48, 0), (1.5, 0.96, 2.7), "wood coffin"); k.lamp((0, 1.7, 0), "#d2b8ff", 9.0, 6.0); k.halo((0, 1.1, 0), 1.3, c, 0.30, (0, 1, 0.3))
        for i, (x, z, n) in enumerate(((-4.6, -2.23, 1), (-1.6, -2.23, 1), (1.6, -2.23, 1), (4.6, -2.23, 1))):       # niches with those who pressed them
            k.quad("plain", (x, 1.75, z), (0, 0, n), 1.5, 2.2, tint=(0.05, 0.04, 0.10)); k.T("steel", mf.torus(0.78, 0.10, 8, 4, arc=180).rotate(x=-90).rotate(z=90).move(x, 2.85, z + 0.03), (0.7, 0.62, 1.0)); a_ = np.linspace(0, math.pi, 9); k.B("plain", mf.prism([(0.76 * math.cos(q), -0.76 * math.sin(q)) for q in a_], 0.012).rotate(x=90).move(x, 2.85, z + 0.005), (0.05, 0.04, 0.10)); [k.bx("steel", 0.16, 2.2, 0.16, x + e * 0.78, 0.65, z + 0.03, (0.7, 0.62, 1.0)) for e in (-1, 1)]; k.bx("steel", 1.8, 0.14, 0.42, x, 0.55, z + 0.18, (0.7, 0.62, 1.0))
            if i % 3 == 0:
                with k.here(x, z + 0.20, up=0.26):
                    k.bones("sit", ("crown", None, None, "hair")[i], ((-0.30, 0.95, 0.30), (0.30, 0.95, 0.30)), (12 - 8 * i, 6), "#b48cff", y=0.0); disc3(k, (0, 1.02, 0.40), (0, 0.4, 1), 0.28, "disc%d" % i, 10, (1.3, 1.2, 1.4))
            else:
                k.round_card("disc%d" % i, (x, 1.75, z + 0.04), (0, 0, n), 0.55, 14, (1.5, 1.4, 1.7)); [k.candle((x + e * 0.5, 0.69, z + 0.22), 0.16 + 0.05 * (e > 0), "#c9a2ff") for e in (-1, 0, 1)]
        for x, z in ((-6.9, -1.8), (6.9, -1.8), (-6.9, 6.9), (6.9, 6.9)):
            k.T("steel", mf.lathe([(0.26, 0.0), (0.06, 0.12), (0.05, 1.25), (0.24, 1.40)], 7).move(x, 0, z), (0.7, 0.6, 1.0)); [k.candle((x + 0.12 * math.cos(a), 1.40, z + 0.12 * math.sin(a)), 0.14, "#c9a2ff") for a in (0, 2.1, 4.2)]; k.lamp((x * 0.94, 2.0, z * 0.94 + 0.2), c, 11.0, 7.0)
        with k.here(4.6, 4.9, yaw=200):
            k.bx("steel", 1.5, 0.8, 0.7, 0, 0, 0, (0.62, 0.56, 0.9)); k.card("spines", (0, 0.42, 0.352), (0, 0, 1), 1.4, 0.62); k.block((0, 0.4, 0), (1.5, 0.8, 0.7), "stone tomb"); goods(k, 0, 0.88, 0)
        for x, z, p in ((-4.4, 5.0, 16.0), (4.2, 2.4, 16.0)):
            bay(k, x, z, "#a98cff", p, 8.5, tint=(1.0, 0.8, 1.6))
        k.decal((2.2, 0, 5.6), (0, 1, 0), 1.7, "vinylbits:0", (0, 0, 1)); k.decal((7.36, 2.6, -1.2), (-1, 0, 0), 1.7, "crown", tint=rgb("#b48cff"))
    care(k, 3.6, -0.4)


def vault(k):
    k.on(PIT); lit("vault"); c = LIGHT["vault"]
    with k.here():
        with k.here(-13.75, 1.25, yaw=0):                                        # the golden tape on its altar
            k.T("steel", mf.lathe([(0.95, 0.0), (0.95, 0.16), (0.80, 0.18), (0.80, 0.34)], 12), (0.95, 0.85, 0.65)); k.bx("black", 1.0, 0.72, 1.0, 0, 0.34, 0, (1.6, 1.4, 1.2)); k.T("brass", mf.cylinder(0.62, 0.05, 12).move(0, 1.06, 0)); 
            for e in (-1, 1):                                                   # the reel stands up
                k.T("brass", mf.torus(0.56, 0.05, 18, 4).rotate(x=90).move(0, 1.78, e * 0.09)); [k.T("brass", mf.beam((0, 1.78, e * 0.09), (0.54 * math.cos(a), 1.78 + 0.54 * math.sin(a), e * 0.09), 0.15, 0.03)) for a in (1.57, 3.66, 5.76)]
            k.T("brass", mf.cylinder(0.40, 0.16, 14).rotate(x=90).move(0, 1.78, -0.08), (1.35, 1.15, 0.7)); k.halo((0, 1.78, 0.2), 1.25, c, 0.42); k.lamp((0, 2.6, 1.0), "#ffe08a", 13.0, 7.5); k.lamp((0, 2.4, -1.4), "#ffe08a", 6.0, 5.0); k.light_beam((0, 4.4, 0), (0, 1.1, 0), 0.25, 0.85, "#ffe6a0", 0.22); k.block((0, 0.55, 0), (1.5, 1.1, 1.5), "metal altar"); k.block((0, 1.75, 0), (1.1, 1.3, 0.3), "metal reel")
        with k.here(-16.9, 7.05, yaw=180):                                       # the round door, blown off and leaning
            with k.here(0.0, 0.15, pitch=-10):
                k.T("steel", mf.cylinder(1.45, 0.34, 20).rotate(x=90).move(0, 1.45, 0.0), (1.05, 0.95, 0.78)); k.T("brass", mf.torus(1.22, 0.06, 20, 4).rotate(x=90).move(0, 1.45, 0.36)); [k.T("steel", mf.cylinder(0.10, 0.30, 7).rotate(x=90, z=0).move(1.33 * math.cos(a), 1.45 + 1.33 * math.sin(a), 0.22), (1.3, 1.2, 1.0)) for a in np.arange(8) * 0.785]; handwheel(k, (0, 1.45, 0.50), (0, 0, 1), 0.46, (0.95, 0.75, 0.30)); [k.T("steel", rod((0.3 * math.cos(a), 1.45 + 0.3 * math.sin(a), 0.37), (1.15 * math.cos(a), 1.45 + 1.15 * math.sin(a), 0.37), 0.05), (1.3, 1.2, 1.0)) for a in np.arange(4) * 1.5708 + 0.785]
            k.block((0, 1.45, 0.15), (2.7, 2.9, 0.55), "metal door")
        for x, z, yw, w in ((-18.6, -2.05, 0, 2.2), (-10.6, -2.05, 0, 3.0), (-8.0, 0.4, 270, 2.4)):
            with k.here(x, z, yaw=yw):
                rack(k, w, 2.1, 0.55, ["spines", "books", "reel", "spines"], (1.05, 0.9, 0.6), both=False, rows=3)
        for x in (-14.9, -13.75, -12.6):
            k.picture_frame((x, 2.7, -2.36), (0, 0, 1), 0.82, 0.82, "gold", (int(x * 7) % 7) - 3)
        with k.here(-9.9, 5.6, yaw=250):
            k.bx("black", 1.1, 0.55, 0.7, 0, 0, 0, (1.5, 1.3, 1.1)); [k.bx("brass", 0.34, 0.09, 0.15, -0.33 + 0.33 * (i % 3), 0.55 + 0.09 * (i // 3), 0.08 * (i // 3) - 0.1 + 0.18 * ((i // 2) % 2)) for i in range(7)]; k.block((0, 0.35, 0), (1.1, 0.7, 0.7), "metal chest"); goods(k, 0, 0.90, 0)
        for x, z, p in ((-17.6, 2.4, 10.0), (-10.2, 2.9, 10.0), (-13.4, 5.8, 10.0)):
            bay(k, x, z, c, p, 9.0, tint=(1.5, 1.2, 0.6))
        k.decal((-15.6, 0, 5.2), (0, 1, 0), 1.8, "cards", (0, 0, 1)); k.decal((-15.0, 0, 5.8), (0, 1, 0), 2.2, "soot", (0, 0, 1), off=0.012)
    care(k, -16.9, 2.9)


ROOMS = [echo, cutting, plating, chem, hoses, boiler, steam_alley, wax, grinder, reject, label, ink, dock, sleeve, loading, clock, listening, archive, canteen, hopper, lockers, inspection, loft, office, pump, ash, pipes, crypt, vault]


def snap_to_walls(k):
    """Pictures, decals and lamps are placed roughly at a wall; this moves them onto its real face (walls are 0.25 or 0.5 m thick)."""
    def snap(p, n):
        p = np.asarray(p, float); R = np.eye(3) if k.M is None else k.M[:3, :3]; w = unit(R @ np.asarray(n, float)); a = 0 if abs(w[0]) > 0.98 else 2 if abs(w[2]) > 0.98 else None
        if a is None:
            return p
        c = k._pt(p); g = round(c[a] / k.cell) * k.cell
        if abs(c[a] - g) >= 0.20:
            return p
        L = max([0] + [i for i, y in enumerate(k.levels) if y <= c[1] + 0.3]); e = k.wall_at.get((L, "xz"[a // 2], int(round((g - (k.gx if a == 0 else k.gz)) / k.cell)), int(math.floor((c[2 - a] - (k.gz if a == 0 else k.gx)) / k.cell))))
        if e is None:
            return p
        d = np.zeros(3); d[a] = g + math.copysign(e[2] / 2, w[a]) - c[a]; return p + np.linalg.solve(R, d)
    q, r, c, f = k.quad, k.round_card, k.sconce, k.picture_frame
    def card(cell, center, normal, *a, **kw):
        p = snap(center, normal); r(cell, p if np.allclose(p, center) else p + unit(np.asarray(normal, float)) * 0.025, normal, *a, **kw)
    k.quad = lambda mat, center, normal, *a, **kw: q(mat, snap(center, normal), normal, *a, **kw); k.round_card = card
    k.sconce = lambda p, n, *a, **kw: c(snap(p, n), n, *a, **kw); k.picture_frame = lambda p, n, *a, **kw: f(snap(p, n), n, *a, **kw)


def sacks(k, x, z, n, tint=(1, 1, 1)):
    """Bags of pellets, crossed layer by layer: 1.3 x 1.0 m."""
    for j in range(n):
        for e in (-1, 1):
            k.boxed(0.98, 0.24, 0.62, "sack", x + (e * 0.325 if j % 2 == 0 else 0), 0.02 + j * 0.25, z + (0 if j % 2 == 0 else e * 0.32), np.asarray(tint) * (0.92 + 0.08 * ((j * 3 + e) % 3)), ry=(90 if j % 2 == 0 else 0) + (j * 5 + e * 3) % 7 - 3)
    k.block((x, n * 0.125, z), (1.26, n * 0.25, 1.05), "cloth sacks")


def assemble(k):
    fill(k); snap_to_walls(k)
    k.stair(13.75, 7.5, -5.0, 0.0, 10.0, 2.3, "-z", tread=("tread", (0.9, 0.8, 0.7)), side="steel", rail=-1, steps=16)
    k.stair(-6.25, 0.0, 0.0, 5.0, 10.0, 2.3, "-z", tread=("tread", (0.95, 0.85, 0.75)), side="black", steps=16); k.stair(6.25, 0.0, 0.0, 5.0, 10.0, 2.3, "+z", tread=("tread", (0.95, 0.85, 0.75)), side="black", steps=16)
    for f in [dress, build_hall] + ROOMS:
        n = k.count(); f(k); print("  %-14s %6d triangles" % (f.__name__, k.count() - n))
    for sp in k.spaces.values():
        if sp.kind in ("room", "nook", "hall", "anchor") and sp.key not in DONE:
            print("  no light yet:", sp.key)


# =============================================================================================== starts, guns, health
# teams: 1 cutting and echo, 2 rejects and grinder, 3 sleeves and loading, 4 boiler and chemicals


STARTS = {  # x, y, z, yaw. The starts of the first release (Dec 22), picked by k.pick_starts among the rooms; kept, so that looks can change and the game cannot
    0: "-22.5 0.05 8.75 125.5, 20 5.05 -23.75 315, 16.25 -4.95 18.75 218.7, 2.5 5.05 15 248.2, -5 0.05 -22.5 346, 23.75 0.05 -2.5 296.6, -18.75 5.05 -10 33.7, -6.25 -4.95 -1.25 346, -13.75 -4.95 21.25 164.1, 5 0.05 23.75 211, 1.25 5.05 -15 333.4, 21.25 5.05 7.5 225, 2.5 0.05 1.25 99.5, 13.75 -4.95 -1.25 291.8, -16.25 5.05 18.75 122, -23.75 0.05 -16.25 33.7, 12.5 0.05 -23.75 348.7, -8.75 0.05 16.25 270, 16.25 5.05 -7.5 341.6, -11.25 0.05 -5 153.4, 21.25 0.05 20 161.6, -21.25 0.05 23.75 140.2, -20 -4.95 0 49.4, 5 -4.95 10 68.2",
    1: "-23.75 0.05 18.75 141.3, -10 0.05 3.75 251.6, -22.5 0.05 6.25 31, -16.25 0.05 13.75 26.6, -16.25 0.05 22.5 168.7, -16.25 0.05 3.75 90, -21.25 0.05 23.75 140.2, -16.25 0.05 8.75 158.2",
    2: "18.75 0.05 -16.25 270, 23.75 0.05 -1.25 284, 15 0.05 -6.25 31, 13.75 0.05 -23.75 350.5, 23.75 0.05 -23.75 336, 21.25 0.05 -10 301, 12.5 0.05 -16.25 59, 17.5 0.05 -1.25 206.6",
    3: "-20 0.05 -10 39.8, -13.75 0.05 -23.75 7.1, -11.25 0.05 -5 153.4, -23.75 0.05 -22.5 96.3, -13.75 0.05 -15 288.4, -22.5 0.05 -3.75 106.7, -16.25 0.05 -3.75 209.7, -12.5 0.05 -10 45",
    4: "18.75 0.05 16.25 299.7, -1.25 0.05 23.75 158.2, 7.5 0.05 18.75 258.7, 5 0.05 23.75 211, 12.5 0.05 12.5 296.6, 1.25 0.05 17.5 329, 13.75 0.05 21.25 270, 18.75 0.05 21.25 270"}


def doorways(k):
    """The lesson of NO VACANCY: 1.6 m in front of every opening a body walks through stays empty, over the middle of its width."""
    bad = []; bvh = k.bvh
    for o in k.openings:
        if not o["walk"]:
            continue
        y = k.levels[o["level"]]; ax = o["axis"]; half = o["w"] / 2 - 0.35
        for u in np.linspace(-half, half, max(3, int(half / 0.35))):
            for h in (0.45, 1.1):
                p = np.array([o["x"], y + h, o["z"] + u]) if ax == "x" else np.array([o["x"] + u, y + h, o["z"]])
                for sg in (-1, 1):
                    d = np.array([sg, 0, 0.0]) if ax == "x" else np.array([0, 0, sg * 1.0]); t, tri, _, _ = bvh.intersect(p[None], d[None], o["t"] / 2 + 1.6)
                    if tri[0] >= 0:
                        bad.append("%s on floor %d at (%.2f, %.2f): something %.2f m behind it toward %s, %.1f m off its middle, height %.1f" % (o["kind"], o["level"], o["x"], o["z"], float(t[0]) - o["t"] / 2, "+-"[sg < 0] + ("x" if ax == "x" else "z"), u, h))
    print("doorways: %d remarks" % len(bad)); print("\n".join("   " + b for b in bad)); return bad


def gameplay(k):
    s.bounds(-26.5, -26.5, 26.5, 26.5); s.map_bounds = ((-50.0, -12.0, -50.0), (50.0, 24.0, 50.0)); s.kill_floor(-12.0); s.camera_far(300); s.warmup((-1.25, 0.05, -10.5), 0.0); bvh = k.bvh; doorways(k)
    k.jump_pad((-22.5, -5.0, 0.0), k.throw((-22.5, -4.0, 0.0), (-18.4, 6.0, 0.0), 7.2), "freight lift: basement to landing", 0.95); k.jump_pad((-15.0, 0.0, -7.5), (0.55, 11.6, 0.55), "loading bay to the office", 0.8)
    for t, rows in STARTS.items():
        for x, y, z, yaw in (map(float, r.split()) for r in rows.split(", ")):
            s.team_spawn(t, (x, y, z), yaw) if t else s.spawn((x, y, z), yaw)
    for p in LOOT:
        s.loot(p)
    seen = []
    for v in Y:                                                              # health: four on every floor, far from each other
        pts = [q for q in CARE if abs(q[1] - v) < 0.6]; got = pts[:1]
        while len(got) < min(4, len(pts)):
            got.append(max((q for q in pts if q not in got), key=lambda q: min(math.dist(q, w) for w in got)))
        seen += got
    for p in k.clear_points(seen, bvh):
        k.heal_pad((p[0], p[1] + 0.02, p[2]))
    m = k.mat["trim"]; g = k.mat["glow"]
    s.scoreboard((0.0, 7.55, -12.30), 0.0, 4.4, height=1.0, mat=m, trim=g); s.scoreboard((0.0, 8.75, 12.30), 180.0, 4.4, height=1.0, mat=m, trim=g); s.scoreboard((7.40, -2.0, 6.2), 270.0, 2.0, height=0.8, mat=m, trim=g)
    s.host_preset("HOT STAMPER", mode="respawn", teams=2, max_players=10, damage=2.75, time_limit=480, score_limit=40, respawn_delay=2.0, loadout="custom", start_items="m1014+1911+banana", items_off=["awp", "spr", "mg338", "smaw"], jetpack=False, vehicles=False, tanks=False, helicopters=False)


# =============================================================================================== pictures, sky
VIEWS = [("00-press-hall", WORKS, (0.9, -11.6), (-0.9, 4), 1.65, 3.4), ("01-hall-from-the-catwalk", DECK, (8.6, -11.2), (-3, 3), 1.65, -2.2), ("02-a-press", WORKS, (0.6, -6.2), (-3.75, -8.6), 1.65, 2.0), ("03-booth", DECK, (-8.8, 11.2), (1.5, 6.5), 1.65, 1.2), ("04-hall-looking-south", WORKS, (-1.6, 11.3), (1.4, -6), 1.65, 3.0), ("05-in-the-booth", DECK, (0.6, 9.4), (0.0, 0.0), 1.65, 0.2),
         ("10-echo", WORKS, (-11.2, 4.2), (-23.5, 8.0), 1.65, 2.2), ("11-cutting", WORKS, (-16.2, 13.6), (-22.5, 20.0), 1.65, 1.5), ("12-plating", WORKS, (-11.6, 14.0), (-5.0, 21.5), 1.65, 1.3), ("13-chem", WORKS, (0.3, 18.8), (6.6, 22.0), 1.65, 1.4), ("14-hoses", WORKS, (9.0, 15.8), (-2, 14.6), 1.65, 1.8), ("15-boiler", WORKS, (13.4, 20.9), (19.6, 14.6), 1.65, 1.8), ("16-steam-alley", WORKS, (11.3, -11.6), (12.0, 6), 1.65, 1.9), ("17-wax", WORKS, (22.9, 11.4), (17.6, 3.6), 1.65, 1.8), ("18-grinder", WORKS, (16.3, -10.9), (21.2, -5.4), 1.65, 1.5),
         ("20-reject", WORKS, (13.2, -14.0), (19.0, -20.6), 1.65, 2.0), ("21-label", WORKS, (2.0, -19.0), (9.4, -21.8), 1.65, 1.6), ("22-ink", WORKS, (-4.4, -18.8), (-9.4, -22.2), 1.65, 1.5), ("23-drying-corridor", WORKS, (-11.4, -15.6), (4, -14.8), 1.65, 2.2), ("24-sleeve", WORKS, (-18.6, -13.4), (-19.2, -22.5), 1.65, 2.1), ("25-loading", WORKS, (-11.8, -4.4), (-21.0, -7.8), 1.65, 1.2), ("26-clock", WORKS, (-10.8, -1.2), (-18.5, 1.2), 1.65, 2.1),
         ("30-listening", DECK, (3.4, 13.6), (-1.6, 21.5), 1.65, 1.4), ("31-archive", DECK, (-6.0, 13.7), (-12.8, 19.0), 1.65, 1.3), ("32-canteen", DECK, (7.0, 13.7), (12.8, 20.4), 1.65, 1.3), ("33-hopper", DECK, (14.4, 2.4), (18.9, 9.0), 1.65, 1.9), ("34-lockers", DECK, (14.0, -11.4), (11.6, -2.4), 1.65, 1.3), ("35-inspection", DECK, (12.0, -21.6), (22.0, -18.6), 1.65, 1.5), ("36-loft", DECK, (8.9, -13.6), (-1.5, -19.0), 1.65, 1.7), ("37-office", DECK, (-18.4, -4.2), (-12.0, -9.0), 1.65, 1.2), ("38-landing", DECK, (-11.0, 0.9), (-22.0, -0.4), 1.65, 1.2),
         ("40-pump", PIT, (-12.6, 21.4), (-6.0, 17.0), 1.65, 1.2), ("41-ash", PIT, (8.6, 18.9), (15.2, 14.6), 1.65, 1.8), ("42-pipes", PIT, (-15.4, 9.0), (4, 10.4), 1.65, 1.9), ("43-crypt", PIT, (2.9, 6.6), (-1.6, -1.0), 1.65, 1.2), ("44-vault", PIT, (-8.8, 6.7), (-14.6, 1.4), 1.65, 1.4)]


def shots(k):
    return [rk.shot(n, (p[0], Y[L] + h, p[1]), (q[0], Y[L] + v, q[1])) for n, L, p, q, h, v in VIEWS]


def set_sky(path):
    """Nobody sees it (the building has no hole to the outside); a dark sheet that only reflections may ask for."""
    from PIL import Image
    H, W = 256, 512; v = ((np.arange(H) + 0.5) / H)[:, None, None]; Image.fromarray((np.clip(np.array([0.10, 0.075, 0.06]) * (1 - v) + np.array([0.05, 0.035, 0.03]) * v, 0, 1) * np.ones((H, W, 3)) * 255).astype(np.uint8)).save(path, quality=90)


def environment(k):
    s.env.sky(mode="panorama", panorama=k.sky_file, sunGlow=0.0, energy=1.0, yaw=0.0, zenith=(0.10, 0.075, 0.06), horizon=(0.09, 0.065, 0.055), nadir=(0.05, 0.035, 0.03), clouds=0.0)
    s.env.sun(azimuth=200.0, elevation=55.0, color=(1.0, 0.86, 0.72), intensity=0.0, shadows=False, shadowStrength=0.0)
    s.env.ambient(sky=k.amb["sky"], equator=k.amb["equator"], ground=k.amb["ground"], intensity=1.0); s.env.fog(density=0.0, color=(0.12, 0.09, 0.08), enabled=False); s.env.reflections(0.6); s.env.data["reflections"]["probe"] = [0.0, 2.2, 0.0]; s.env.light_pool(max=6, distance=30)
    k.floor_light = np.array([0.17, 0.155, 0.15])


if __name__ == "__main__":
    materials(K); environment(K)
    rk.run(K, plan, assemble, gameplay, shots, set_sky, extra=MOTION)

#!/usr/bin/env python3
"""GRAVE SHIFT (forge:grave-shift) - Warp Speed 0.3.0 combat map: a closed night hospital that somebody keeps switching back on.

    flock <track.lock> systemd-run --user --scope -p MemoryMax=6G -p MemorySwapMax=0 python3 tools/speed-maps/build_grave_shift.py [flags]
Flags: see roomkit.run(). x = east, z = north. The middle is a round chapel, two floors high, under a dome of colored glass. Four short
corridors leave it like the arms of a pinwheel: SURGERY north (white tile, cold cyan), X-RAY east (dark green, violet), SERVICES south (brick,
sodium orange), WARD west (faded yellow, warm). Halls behind the arms join neighbors, so you can walk all the way round without the chapel. Under
the chapel lies the morgue. Walls, checks, light and pictures live in roomkit.py; this file holds the plan, the art and the markers.
"""
import math
import sys

import numpy as np

import roomkit as rk
from roomkit import mf, nz, tg, rgb, unit, smoothstep, colored, beam, rod, octa, frame, rot_x, rot_y, rot_z, translate, look_rotation  # noqa: F401

K = rk.Kit("grave-shift", "GRAVE SHIFT", __file__, grid=(-27.5, -27.5, 23, 23))
s = K.s
PIT, GROUND, UPPER = 0, 1, 2
Y = (-5.0, 0.0, 5.0)
CX = CZ = 1.25                                          # the middle of the chapel
RO = 7.8                                                # radius of the round opening in the gallery floor
FLAT, ARC = 3.75, 7.0                                   # the chapel wall: straight pieces |u| <= FLAT, joined by quarter circles of this radius

# the light of every room; nobody on the same floor shares one
LIGHT = dict(theater="#8ff4ff", scrub="#22d8c0", instruments="#4a90ff", xray="#9a5cff", darkroom="#ff2030", dentist="#ff62d8", laundry="#ffa03a", kitchen="#ffe23a", boiler="#ff5a14", ward="#ffd9a0", nurse="#b0ff6a", dayroom="#ff9a8a",
             gallery="#b8f0ff", recovery="#6affc0", lungs="#3f8cff", records="#8a6cff", limbs="#ff8ae0", pharmacy="#4cff5e", linen="#ffb050", children="#fff0a0", quiet="#ffffff", bath="#ff9c9c", morgue="#c0ffe8", flowers="#ff5aa8")
MOON, LAMP = "#9fc4ff", "#eaf6ff"                       # the sky behind the glass; the big operating lamp


# =============================================================================================== the plan
def round_field(x, z):
    """> 0 keeps the gallery floor: a true circle is missing from it."""
    return np.hypot(np.asarray(x) - CX, np.asarray(z) - CZ) - RO


STAIR_NE, STAIR_SW, CRYPT = (16.25, 14.25, 7.0), (-13.75, -11.75, 7.0), (1.25, 0.6, 7.5)       # x, z of the foot, run
LIFT = (-7.5, 6.25)
DUMB = (11.25, -16.25)                                  # the dumbwaiter
CHUTE = (-6.25, -22.5)                                  # the laundry chute


def plan(k):
    k.floor_names = {0: "MORGUE", 1: "GROUND FLOOR", 2: "UPPER FLOOR"}
    m = lambda n: (lambda *t: (n, t or None))                                                                                                              # noqa: E731
    tile, gloss, ward, chapel, brk, plas, con, pad = (m(n) for n in ("tilewall", "gloss", "ward", "chapel", "brick", "plaster", "concrete", "padded")); til, lino, brd, ac, ter = (m(n) for n in ("tiles", "lino", "boards", "acoustic", "terrazzo"))

    def sp(key, title, **kw):
        kw.setdefault("light", LIGHT.get(key, "#ffffff")); k.space(key, title, **kw)
    # the anchor
    sp("chapel", "THE CHAPEL", kind="anchor", node="hall", light=MOON, hero="the operating lamp over the altar", wall=None, floor=ter(0.86, 0.88, 0.96), ceil=plas(0.62, 0.66, 0.80))
    sp("ring1", "CHAPEL GALLERY", kind="anchor", node="hall", light=MOON, wall=None, floor=ter(0.92, 0.92, 0.98), ceil=None)
    sp("dome", "THE DOME", kind="anchor", node="hall", light=MOON, wall=None, floor=None, ceil=None)
    # SURGERY, north
    W, F, C = tile(1.0, 1.02, 1.04), til(0.86, 0.96, 0.98), ac(0.90, 0.98, 1.0)
    sp("theater", "OPERATING THEATER", hero="an electric guitar on the table, open", wall=W, floor=F, ceil=C)
    sp("scrub", "SCRUB ROOM", hero="a row of taps, all running", wall=tile(0.90, 1.0, 0.98), floor=til(0.78, 0.92, 0.90), ceil=C)
    sp("instruments", "INSTRUMENT STORE", hero="everything in its outline, one outline empty", wall=tile(0.86, 0.92, 1.04), floor=til(0.74, 0.82, 0.98), ceil=C)
    sp("n0", "SURGERY CORRIDOR", kind="hall", light="#c8f4ff", wall=tile(0.96, 1.0, 1.0), floor=ter(0.90, 0.98, 1.0), ceil=ac(0.82, 0.90, 0.92))
    sp("a0", "NORTH-EAST STAIR", kind="hall", light="#d8ecff", wall=tile(0.90, 0.94, 0.96), floor=ter(0.80, 0.88, 0.92), ceil=ac(0.76, 0.82, 0.86))
    sp("b0", "NORTH-WEST PASSAGE", kind="hall", light="#e4f0d8", wall=tile(0.94, 0.96, 0.90), floor=ter(0.90, 0.92, 0.86), ceil=ac(0.84, 0.86, 0.80))
    # X-RAY, east
    W, F, C = gloss(1.0, 1.0, 1.0), lino(0.86, 0.92, 0.92), ac(0.62, 0.72, 0.72)
    sp("xray", "X-RAY ROOM", hero="a wall of light boxes with odd films", wall=gloss(1.05, 1.0, 1.10), floor=F, ceil=ac(0.66, 0.64, 0.80))
    sp("darkroom", "DARKROOM", hero="prints on a line, all of the same chair", wall=gloss(0.94, 0.84, 0.84), floor=lino(0.72, 0.62, 0.62), ceil=ac(0.56, 0.48, 0.48))
    sp("dentist", "THE DENTIST", hero="the chair and a tooth as big as you", wall=gloss(1.16, 1.02, 1.14), floor=lino(0.94, 0.84, 0.94), ceil=ac(0.86, 0.72, 0.84))
    sp("e0", "X-RAY CORRIDOR", kind="hall", light="#c0b0ff", wall=W, floor=F, ceil=C)
    sp("d0", "SOUTH-EAST PASSAGE", kind="hall", light="#ffd8a0", wall=gloss(1.0, 0.96, 0.90), floor=lino(0.84, 0.84, 0.78), ceil=C)
    # SERVICES, south
    W, F, C = brk(1.0, 0.92, 0.86), con(0.80, 0.76, 0.72), con(0.66, 0.62, 0.58)
    sp("laundry", "LAUNDRY", hero="sheets on the line and one shadow", wall=brk(1.08, 1.0, 0.94), floor=til(0.94, 0.88, 0.78), ceil=C)
    sp("kitchen", "NIGHT KITCHEN", hero="the soup is still hot", wall=tile(1.04, 1.0, 0.82), floor=lino(0.98, 0.92, 0.74), ceil=plas(0.94, 0.90, 0.74))
    sp("boiler", "BOILER ROOM", hero="the boiler built like a church organ", wall=brk(0.96, 0.80, 0.72), floor=con(0.95, 0.82, 0.74), ceil=con(0.78, 0.46, 0.42))
    sp("s0", "SERVICE CORRIDOR", kind="hall", light="#ffc070", wall=W, floor=F, ceil=C)
    sp("c0", "SOUTH-WEST STAIR", kind="hall", light="#ffe0b0", wall=brk(0.96, 0.92, 0.84), floor=F, ceil=C)
    # WARD, west
    W, F, C = ward(1.0, 0.98, 0.92), lino(0.98, 0.92, 0.80), plas(0.92, 0.88, 0.78)
    sp("ward", "THE LONG WARD", hero="six beds, one of them with its lamp on", wall=W, floor=F, ceil=C)
    sp("nurse", "NURSE STATION", hero="every call light is on", wall=ward(0.92, 1.0, 0.94), floor=lino(0.84, 0.94, 0.82), ceil=plas(0.82, 0.90, 0.80))
    sp("dayroom", "DAY ROOM", hero="a piano and an audience of wheelchairs", wall=ward(1.0, 0.86, 0.82), floor=brd(0.98, 0.78, 0.66), ceil=plas(0.94, 0.80, 0.74))
    sp("w0", "WARD CORRIDOR", kind="hall", light="#ffe6b0", wall=W, floor=F, ceil=C)
    # upstairs
    W, C = tile(1.0, 1.04, 1.06), ac(0.84, 0.92, 0.96)
    sp("gallery", "GLASS GALLERY", hero="a row that watches, and one empty seat", wall=W, floor=brd(0.62, 0.70, 0.76), ceil=C)
    sp("recovery", "RECOVERY", hero="a forest of drip stands", wall=tile(0.92, 1.06, 0.98), floor=til(0.78, 0.98, 0.88), ceil=ac(0.80, 0.94, 0.88))
    sp("lungs", "IRON LUNGS", hero="three iron lungs, one is breathing", wall=tile(0.82, 0.90, 1.06), floor=til(0.66, 0.76, 0.98), ceil=ac(0.70, 0.78, 0.92))
    sp("n1", "UPPER SURGERY", kind="hall", light="#c8f4ff", wall=tile(0.96, 1.0, 1.0), floor=ter(0.90, 0.98, 1.0), ceil=C)
    sp("a1", "UPPER NORTH-EAST", kind="hall", light="#d8ecff", wall=tile(0.90, 0.94, 0.96), floor=ter(0.80, 0.88, 0.92), ceil=ac(0.76, 0.82, 0.86))
    sp("b1", "UPPER NORTH-WEST", kind="hall", light="#e4f0d8", wall=tile(0.94, 0.96, 0.90), floor=ter(0.90, 0.92, 0.86), ceil=ac(0.84, 0.86, 0.80))
    W, F, C = gloss(1.0, 1.0, 1.0), lino(0.86, 0.92, 0.92), ac(0.62, 0.72, 0.72)
    sp("records", "RECORDS", hero="shelves on wheels and an avalanche of paper", wall=gloss(0.96, 0.94, 1.12), floor=lino(0.78, 0.76, 0.92), ceil=ac(0.64, 0.60, 0.80))
    sp("limbs", "LIMB WORKSHOP", hero="wooden hands, all pointing one way", wall=gloss(1.16, 1.02, 1.10), floor=brd(0.92, 0.74, 0.76), ceil=ac(0.86, 0.74, 0.82))
    sp("e1", "UPPER X-RAY", kind="hall", light="#c0b0ff", wall=W, floor=F, ceil=C); sp("d1", "UPPER SOUTH-EAST", kind="hall", light="#ffd8a0", wall=gloss(1.0, 0.96, 0.90), floor=lino(0.84, 0.84, 0.78), ceil=C)
    W, F, C = brk(1.0, 0.92, 0.86), brd(0.78, 0.68, 0.58), con(0.66, 0.62, 0.58)
    sp("pharmacy", "PHARMACY CAGE", hero="a glowing jar behind wire", wall=brk(0.80, 0.98, 0.80), floor=til(0.72, 0.92, 0.72), ceil=con(0.58, 0.70, 0.56))
    sp("linen", "LINEN LOFT", hero="the chute that swallows sheets", wall=brk(1.02, 0.92, 0.80), floor=F, ceil=C)
    sp("s1", "UPPER SERVICES", kind="hall", light="#ffc070", wall=W, floor=F, ceil=C); sp("c1", "UPPER SOUTH-WEST", kind="hall", light="#ffe0b0", wall=brk(0.96, 0.92, 0.84), floor=F, ceil=C)
    W, F, C = ward(1.0, 0.98, 0.92), lino(0.98, 0.92, 0.80), plas(0.92, 0.88, 0.78)
    sp("children", "CHILDREN'S ROOM", hero="the painted moon", wall=ward(0.94, 0.98, 1.02), floor=brd(0.86, 0.80, 0.70), ceil=plas(0.70, 0.76, 0.96))
    sp("quiet", "THE QUIET ROOM", hero="one chair, and steps up the wall", wall=pad(1.0, 0.99, 0.96), floor=pad(0.86, 0.85, 0.82), ceil=pad(0.80, 0.80, 0.80))
    sp("bath", "BATH ROOM", hero="the tub is still warm", wall=tile(1.06, 0.90, 0.88), floor=til(0.98, 0.80, 0.78), ceil=plas(0.98, 0.82, 0.78))
    sp("w1", "UPPER WARD", kind="hall", light="#ffe6b0", wall=W, floor=F, ceil=C)
    # below
    sp("morgue", "THE MORGUE", hero="one drawer open, with a pillow", wall=tile(0.90, 1.0, 0.94), floor=ter(0.70, 0.80, 0.76), ceil=con(0.60, 0.68, 0.64))
    sp("crypt", "CRYPT STAIR", kind="nook", light="#a8c8ff", wall=chapel(0.62, 0.66, 0.80), floor=ter(0.62, 0.68, 0.78), ceil=con(0.46, 0.50, 0.60))
    sp("flowers", "FLOWER ROOM", hero="funeral flowers, all fresh", wall=plas(0.98, 0.82, 0.90), floor=ter(0.82, 0.70, 0.76), ceil=con(0.66, 0.52, 0.60))
    sp("lift", "MORTUARY LIFT", kind="nook", light="#d8f0e0", wall=tile(0.80, 0.86, 0.82), floor=con(0.80, 0.84, 0.82), ceil=con(0.60, 0.64, 0.62))
    k.skin = dict(rim=("concrete", (0.66, 0.66, 0.68)), fascia=("trim", (0.80, 0.84, 0.95), "white"), reveal=("plaster", (0.74, 0.74, 0.72)))

    k.level(-5.0, ["#" * 23] * 8 + ["#######llMMMMFFF#######", "#######llMMMMFFF#######", "#########MMMMFFF#######", "#########MMMMFFF#######"] + ["##########QQQ##########"] * 3 + ["#" * 23] * 8, dict(l="lift", M="morgue", F="flowers", Q="crypt"))
    k.level(0.0, ["#######TTTTTT##########"] * 3 + ["#######TTTTTT###aa#####", "#######SSSSnnIIIaa#####", "#####bbSSSSnnIIIaa#####", "#####bbSSSSnnIIIaa#####", "##YYYYY#AAAAAAA#ZZZ####", "##YYYYYAAAAAAAAAZZZ####", "##YYYYYAAAAAAAAAZZZXXXX", "VVVVwwwAAAAAAAAAZZZXXXX",
                  "VVVVwwwAAAAAAAAAeeeXXXX", "VVVVNNNAAAAAAAAAeeeXXXX", "VVVVNNNAAAAAAAAADDDXXXX", "VVVVNNNAAAAAAAAADDD####", "VVVVNNN#AAAAAAA#DDD####", "#####ccBBBssKKKKdd#####", "#####ccBBBssKKKKdd#####", "#####ccBBBssKKKK#######", "#####ccBBBssKKKK#######"] + ["#######LLLLLLL#########"] * 3,
            dict(T="theater", S="scrub", I="instruments", n="n0", a="a0", b="b0", A="chapel", Z="dentist", X="xray", D="darkroom", e="e0", d="d0", L="laundry", K="kitchen", B="boiler", s="s0", c="c0", V="ward", N="nurse", Y="dayroom", w="w0"))
    k.level(5.0, ["#######GGTTTT##########"] * 2 + ["#######GGTTTTJJJ#######", "#######GGGGGGJJJaa#####", "#######RRRRnnJJJaa#####", "#####bbRRRRnnJJJaa#####", "#####bbRRRRnnJJJaa#####", "####AAA#rrrrrrr#QQQ####", "HHHHAAArrrrrrrrrQQQ####", "HHHHAAArrrooorrrQQQ####", "HHHHwwwrrooooorrQQQ####",
                  "HHHHwwwrrooooorreeeCC##", "####UUUrrooooorreeeCC##", "####UUUrrrooorrrCCCCC##", "####UUUrrrrrrrrrCCCCC##", "####UUU#rrrrrrr#CCCCC##", "#####ccOOOssPPPPdd#####", "#####ccOOOssPPPPdd#####", "#####ccOOOssPPPP#######", "#####ccOOOss###########", "#######OOOOO###########", "#######OOOOO###########", "#" * 23],
            dict(G="gallery", T="theater", J="lungs", R="recovery", n="n1", a="a1", b="b1", r="ring1", o="dome", Q="limbs", C="records", e="e1", d="d1", P="pharmacy", O="linen", s="s1", c="c1", H="children", A="bath", U="quiet", w="w1"))
    k.void(UPPER, "theater", "dome"); k.join(UPPER, "ring1", "dome"); k.join(PIT, "morgue", "crypt"); k.open_top = ("chapel", "ring1", "dome")
    k.heavy_lines = {(a, v) for a in "xz" for v in (-10.0, 12.5)}

    o = k.open
    for L in (GROUND, UPPER):                                                # the four arms leave the chapel under wide arches
        o(L, 2.5, 12.5, "arch", 4.4, 3.6, rise=1.4, name="north arch"); o(L, 12.5, 0.0, "arch", 4.4, 3.6, rise=1.4, name="east arch"); o(L, 0.0, -10.0, "arch", 4.4, 3.6, rise=1.4, name="south arch"); o(L, -10.0, 2.5, "arch", 4.4, 3.6, rise=1.4, name="west arch")
    # ---- ground floor: chapel doors, then each arm
    o(GROUND, 6.25, 12.5, "door", 2.1); o(GROUND, 12.5, 6.25, "door", 2.1); o(GROUND, 6.25, -10.0, "door", 2.1); o(GROUND, -10.0, -3.75, "door", 2.1); o(GROUND, -3.75, -10.0, "breach", 2.2, 2.8); o(GROUND, -3.75, 12.5, "window", 2.1, 1.6, 1.0); o(GROUND, 12.5, -3.75, "window", 2.1, 1.6, 1.0)
    o(GROUND, 0.0, 16.25, "door", 2.2); o(GROUND, 5.0, 18.75, "door", 2.1); o(GROUND, 3.75, 20.0, "door", 2.2); o(GROUND, -6.25, 20.0, "door", 2.2); o(GROUND, 12.5, 16.25, "door", 2.1); o(GROUND, 15.0, 12.5, "arch", 4.4, 3.4, rise=1.0); o(GROUND, -10.0, 13.75, "door", 2.1); o(GROUND, -12.5, 12.5, "arch", 4.2, 3.4, rise=1.0); o(GROUND, 5.0, 15.0, "window", 3.4, 1.7, 1.0)
    o(GROUND, 16.25, 2.5, "door", 2.1); o(GROUND, 18.75, -2.5, "door", 2.1); o(GROUND, 20.0, -1.25, "door", 2.1); o(GROUND, 20.0, 3.75, "breach", 2.1, 2.8); o(GROUND, 20.0, -3.75, "door", 2.0); o(GROUND, 16.25, -10.0, "door", 2.1); o(GROUND, 12.5, -13.75, "door", 2.1); o(GROUND, 13.75, -2.5, "window", 2.0, 1.6, 1.0)
    o(GROUND, 2.5, -16.25, "door", 2.2); o(GROUND, -2.5, -13.75, "door", 2.2); o(GROUND, -1.25, -20.0, "door", 2.2); o(GROUND, 6.25, -20.0, "door", 2.1); o(GROUND, -6.25, -20.0, "breach", 2.4, 2.9); o(GROUND, -12.5, -10.0, "arch", 4.4, 3.4, rise=1.0); o(GROUND, -10.0, -16.25, "door", 2.1); o(GROUND, 2.5, -12.5, "window", 1.9, 1.6, 1.0)
    o(GROUND, -13.75, 5.0, "door", 2.2); o(GROUND, -16.25, 0.0, "door", 2.1); o(GROUND, -17.5, 2.5, "arch", 4.0, 3.4, rise=1.0); o(GROUND, -21.25, 5.0, "door", 2.2); o(GROUND, -17.5, -6.25, "door", 2.2); o(GROUND, -17.5, -2.5, "window", 3.4, 1.7, 1.0); o(GROUND, -12.5, 0.0, "window", 3.4, 1.7, 1.0)
    # ---- upstairs
    o(UPPER, -3.75, 12.5, "window", 2.1, 1.8, 0.9); o(UPPER, 6.25, 12.5, "door", 2.1); o(UPPER, 12.5, 6.25, "door", 2.1); o(UPPER, 12.5, -3.75, "door", 2.1); o(UPPER, 6.25, -10.0, "grille", 2.1, 1.7, 1.0); o(UPPER, -3.75, -10.0, "door", 2.1); o(UPPER, -10.0, -3.75, "door", 2.1)
    o(UPPER, 0.0, 13.75, "door", 2.1); o(UPPER, 5.0, 16.25, "door", 2.2); o(UPPER, 1.25, 20.0, "door", 2.1); o(UPPER, 5.0, 21.25, "door", 2.1); o(UPPER, -1.25, 22.5, "window", 6.8, 2.3, 0.9, name="gallery glass"); o(UPPER, 3.75, 22.5, "breach", 2.0, 2.6, 0.45, walk=True, name="broken glass"); o(UPPER, -5.0, 26.25, "window", 6.4, 2.3, 0.9, name="gallery glass"); o(UPPER, 5.0, 23.75, "window", 1.9, 1.7, 1.0)
    o(UPPER, -10.0, 16.25, "door", 2.1); o(UPPER, -13.75, 12.5, "door", 2.2); o(UPPER, 13.75, 12.5, "door", 2.1); o(UPPER, 12.5, 18.75, "door", 2.1); o(UPPER, 0.0, 17.5, "window", 3.4, 1.7, 1.0)
    o(UPPER, 13.75, 2.5, "door", 2.1); o(UPPER, 18.75, -2.5, "door", 2.1); o(UPPER, 20.0, 0.0, "grille", 3.4, 1.7, 1.0); o(UPPER, 13.75, -10.0, "door", 2.1); o(UPPER, 12.5, -13.75, "door", 2.1); o(UPPER, 17.5, 2.5, "window", 2.2, 1.7, 1.0)
    o(UPPER, 2.5, -13.75, "door", 2.1); o(UPPER, 2.5, -16.25, "grille", 1.9, 1.7, 1.0); o(UPPER, -2.5, -16.25, "door", 2.1); o(UPPER, -1.25, -20.0, "door", 2.1); o(UPPER, -10.0, -13.75, "door", 2.1); o(UPPER, -11.25, -10.0, "door", 2.1)
    o(UPPER, -11.25, 5.0, "door", 2.1); o(UPPER, -17.5, 8.75, "door", 2.1); o(UPPER, -17.5, 2.5, "arch", 4.2, 3.4, rise=1.2); o(UPPER, -13.75, 0.0, "door", 2.1)
    # ---- the morgue
    o(PIT, -5.0, 7.5, "arch", 4.2, 3.2, rise=0.9); o(PIT, 5.0, 8.75, "door", 2.1); o(PIT, 5.0, 3.75, "door", 2.1, 2.2, name="the drawers you can crawl through")

    h = k.hole
    h(UPPER, CX, CZ, RO, RO, "ragged", field=round_field, dress=False, name="the round opening")
    for L in (GROUND, UPPER):
        h(L, *LIFT, 0.95, kind="rect", name="mortuary lift")
    h(GROUND, CRYPT[0], -4.25, 1.25, 2.65, "rect", walk=False, name="stair to the morgue"); h(UPPER, STAIR_NE[0], 18.125, 1.25, 3.125, "rect", walk=False, name="north-east stair"); h(UPPER, STAIR_SW[0], -15.625, 1.25, 3.125, "rect", walk=False, name="south-west stair")
    h(GROUND, 7.5, 2.5, 1.05, seed=8, rough=0.10, name="over the flowers"); h(UPPER, 7.5, -7.5, 1.05, seed=9, rough=0.10); h(UPPER, -5.0, 10.0, 1.05, seed=11, rough=0.10)
    h(UPPER, -22.5, 2.5, 1.1, seed=12, rough=0.10, name="children to ward"); h(UPPER, 10.0, 15.0, 1.05, seed=13, rough=0.10, name="lungs to instruments"); h(UPPER, -5.0, 17.5, 1.05, seed=14, rough=0.10, name="recovery to scrub"); h(UPPER, 22.5, -2.5, 1.1, seed=15, rough=0.10, name="records to x-ray")
    h(UPPER, *DUMB, 0.9, kind="rect", name="dumbwaiter"); h(UPPER, *CHUTE, 1.0, kind="rect", name="laundry chute")

    k.link("morgue", "chapel", "stair", PIT, (1.25, 1.9), GROUND, (1.25, -8.2)); k.link("gallery", "theater", "drop", UPPER, (3.75, 21.6), GROUND, (3.75, 23.8)); k.link("a0", "a1", "stair", GROUND, (16.25, 13.5), UPPER, (16.25, 22.0)); k.link("c0", "c1", "stair", GROUND, (-13.75, -11.0), UPPER, (-13.75, -19.4)); k.link("lift", "ring1", "pad", PIT, LIFT, UPPER, (-8.75, 3.75)); k.link("kitchen", "pharmacy", "pad", GROUND, DUMB, UPPER, (8.75, -16.25))


# =============================================================================================== the round shell of the chapel
def wall_uv(k):
    """The chapel wall as one strip per side: s runs along it (|s| <= FLAT straight, then an eighth of a circle), and where it is."""
    half = FLAT + ARC * math.pi / 4

    def side(q):
        rot = [(1, 0, 0, 1), (0, 1, -1, 0), (-1, 0, 0, -1), (0, -1, 1, 0)][q]                         # north, east, south, west: (along x, out x, along z, out z)

        def at(u, w):
            """Offsets along the side and outward; w = 0 on the curve, 1 on the face of the kit's wall."""
            u = np.asarray(u, float); a = np.clip((np.abs(u) - FLAT) / ARC, 0, None); al = np.where(np.abs(u) <= FLAT, u, np.sign(u) * (FLAT + ARC * np.sin(a))); out = np.where(np.abs(u) <= FLAT, FLAT + ARC, FLAT + ARC * np.cos(a))
            return al, out + (11.0 - out) * np.asarray(w, float)
        ex, ez = [((1, 0), (0, 1)), ((0, 1), (1, 0)), ((1, 0), (0, -1)), ((0, 1), (-1, 0))][q]; del rot
        return at, np.array([ex[0], ex[1]], float), np.array([ez[0], ez[1]], float)
    return half, side


def round_shell(k):
    """The kit leaves the chapel's walls out; here is the real one: a rounded square of plaster stars, cut by the same openings."""
    half, side = wall_uv(k)
    for L in (GROUND, UPPER):
        y = Y[L]
        for q in range(4):
            at, al, out = side(q); mine = [o for o in k.openings if o["level"] == L and ((o["axis"] == "z" and abs(o["z"] - (12.5 if q == 0 else -10.0)) < 0.01 and q in (0, 2)) or (o["axis"] == "x" and abs(o["x"] - (12.5 if q == 1 else -10.0)) < 0.01 and q in (1, 3))) and -9 < (o["x"] if q in (0, 2) else o["z"]) - 1.25 < 9]
            fields, rects, dense, must, dv, mv = [], [], [], [], [], [0.0, 4.5]
            for o in mine:
                c = (o["x"] if q in (0, 2) else o["z"]) - 1.25
                if o["kind"] in ("door", "window", "grille"):
                    s0, s1 = (float(arc_of(c + e * o["w"] / 2)) for e in (-1, 1)); rects.append((s0, s1, o["sill"], o["sill"] + o["h"])); must += [s0, s1]; mv += [o["sill"], o["sill"] + o["h"]]
                else:
                    f = k.opening_field(o); pad = 0.4 if o["kind"] == "breach" else 0.05; fields.append(lambda u, v, f=f, at=at: f(at(u, 0)[0] + 1.25, v)); dense.append((float(arc_of(c - o["w"] / 2 - pad)), float(arc_of(c + o["w"] / 2 + pad)), 0.34)); dv.append((o["sill"], min(o["sill"] + o["h"] + pad, 4.5), 0.34))
            must += [-FLAT, FLAT]; us, vs = rk.lines(-half, half, 0.92, must, dense), rk.lines(0.0, 4.5, 1.5, mv, dv); f = None if not fields else (lambda u, v: np.min([g(u, v) for g in fields], axis=0))

            def M(u, v, w, at=at, al=al, out=out, y=y):
                a, d = at(u, -np.asarray(w) / 0.25); return np.stack([CX + a * al[0] + d * out[0], y + np.asarray(v), CZ + a * al[1] + d * out[1]], 1)
            fr, _, rim = rk.sheet(us, vs, M, f, rk.rect_mask(*rects), 0.25, rim_outer=False, step=1.6)
            for m in (fr, (fr.tags or {}).get("solid")):                     # normals of the true curve; the pattern closes where two sides meet
                if m is not None:
                    e = m.UV[:, 0]; w = np.clip((np.abs(e) - FLAT) / ARC, 0, None); m.N = np.float32(-(np.cos(w)[:, None] * np.array([out[0], 0, out[1]]) + (np.sign(e) * np.sin(w))[:, None] * np.array([al[0], 0, al[1]]))); m.UV = np.float32(np.stack([e * 10.0 / half / 2, m.UV[:, 1]], 1))
            it = k._shell(fr, ("chapel", (1.0, 1.0, 1.0)), None, None); k.shell.add(id(it))
            it = k._shell(rim, k.skin["reveal"], None, None); k.shell.add(id(it)) if it is not None else None
    n = 5                                                                    # players cannot be pushed through the curve: boxes behind it
    for cx in (-1, 1):
        for cz in (-1, 1):
            for i in range(n):
                a = (i + 0.5) / n * math.pi / 2; d = np.array([math.cos(a) * cx, 0, math.sin(a) * cz]); p = np.array([CX + cx * FLAT, 4.75, CZ + cz * FLAT]) + d * (ARC + 0.30)
                if min(abs(abs(p[0] - CX)), abs(abs(p[2] - CZ))) > 6.3:       # the doors sit in the first part of the curve
                    s.box_collider(tuple(p), (0.5, 9.5, 2.3), rotation=look_rotation(tuple(np.cross([0, 1.0, 0], d)), (0, 1, 0)), name="chapel wall")
    hollow(k)


def plates(k, L, ax, line, u0, u1, at, thick, name, du=0.25, dv=0.125, top=4.5):
    """Upright plates inside a wall, in the plane `at` of axis ax, between u0 and u1, cut out round the openings of the wall at `line`."""
    along = "x" if ax == "z" else "z"; n, m = int(round((u1 - u0) / du)), int(round(top / dv)); u, v = np.meshgrid(u0 + np.arange(n + 1) * du, np.arange(m + 1) * dv, indexing="ij"); F = [np.full(u.shape, 9.0)]
    for o in k.openings:
        if o["level"] == L and o["axis"] == ax and abs(o[ax] - line) < 0.01 and u0 - 3 < o[along] < u1 + 3:
            F.append(np.maximum(np.abs(u - o[along]) - o["w"] / 2, np.maximum(o["sill"] - v, v - o["sill"] - o["h"])) if o["kind"] in ("door", "window", "grille") else k.opening_field(o)(u, v))
    solid = np.min(F, axis=0) > 0.03; full = solid[1:, 1:] & solid[:-1, 1:] & solid[1:, :-1] & solid[:-1, :-1]; put = 0
    runs = []
    for i in range(n):                                                        # whole columns only, never one plate on top of another: a climbing bot would mount the edge between them
        e = np.flatnonzero(np.diff(np.concatenate([[0], full[i].astype(int), [0]]))); runs.append([(int(p), int(q)) for p, q in zip(e[::2], e[1::2])])
    i = 0
    while i < n:
        w = 1
        while i + w < n and runs[i + w] == runs[i]:
            w += 1
        for p, q in runs[i]:
            c, y, a, b = u0 + (i + w / 2) * du, Y[L] + (p + q) / 2 * dv, w * du - 0.02, (q - p) * dv - 0.02
            s.box_collider((c, y, at) if ax == "z" else (at, y, c), (a, b, thick) if ax == "z" else (thick, b, a), name=name); put += 1
        i += w
    return put


def hollow(k):
    """The heavy walls round the chapel are two thin faces with a hollow between them, and a floor slab runs through it: a bot that climbs the
    face finds that slab, steps into the wall and comes out on the roof; a player pushed hard into a corner could do the same. Thin plates stand
    in the hollow. Thin on purpose (0.2 to 0.26 m): a sweep that starts deep inside a thick box does not feel it."""
    a = b = c = 0; far = FLAT + ARC + 0.375                                   # the middle between the round face and the square one
    for L in (GROUND, UPPER):
        for ax in "xz":
            for sg, line in ((1, 12.5), (-1, -10.0)):
                a += plates(k, L, ax, line, CX - 11.25, CX + 11.25, CX + sg * far, 0.26, "chapel masonry")
                for e in (-1, 1):                                            # beside the doors the curve leaves the wall: one plate across
                    o = [o for o in k.openings if o["level"] == L and o["axis"] == ax and abs(o[ax] - line) < 0.01 and o["kind"] == "breach" and ((o["x"] if ax == "z" else o["z"]) - CX) * e > 0]
                    if not o:
                        p, q = CX + e * 6.42, CX + sg * 10.62; s.box_collider((p, Y[L] + 2.25, q) if ax == "z" else (q, Y[L] + 2.25, p), (0.22, 4.46, 0.62) if ax == "z" else (0.62, 4.46, 0.22), name="chapel masonry"); b += 1
        for ex in (-1, 1):                                                    # the four pockets outside the round corners: rows with gaps too narrow for a body
            for ez in (-1, 1):
                for d in np.arange(10.52, 6.6, -0.52):
                    r = max(6.75, FLAT + math.sqrt(max(ARC ** 2 - (d - FLAT) ** 2, 0)) + 0.14)
                    if 10.98 - r > 0.2:
                        s.box_collider((CX + ex * (r + 10.98) / 2, Y[L] + 2.25, CZ + ez * d), (10.98 - r, 4.46, 0.24), name="chapel masonry"); b += 1
    for w in k.walls:                                                         # the same walls where they go on past the chapel
        ka, kb, t = w["e"][:3]; round_ = {"chapel", "ring1", "dome"}
        if ka is not None and kb is not None and t > 0.4 and not round_ & {ka, kb}:
            c += plates(k, w["level"], w["ax"], w["pos"], w["u0"] - 0.0, w["u1"], w["pos"], 0.2, "heavy masonry")
    print("  hollow walls: %d plates behind the chapel's face, %d in its corners, %d in the walls beyond" % (a, b, c))


def arc_of(a):
    """Distance along the curve for an offset along the side."""
    a = np.asarray(a, float); return np.where(np.abs(a) <= FLAT, a, np.sign(a) * (FLAT + ARC * np.arcsin(np.clip((np.abs(a) - FLAT) / ARC, 0, 1))))


DOME = dict(r=7.3, y0=9.5, y1=10.3, top=13.2)            # opening in the ceiling over the gallery, end of its drum, crown


def dome_y(r):
    """Height of the glass at distance r from the axis: a shallow bowl."""
    R = DOME["r"] - 0.12; h = DOME["top"] - DOME["y1"]; S = (R * R + h * h) / (2 * h); return DOME["top"] - S + np.sqrt(np.maximum(S * S - np.asarray(r, float) ** 2, 0))


def dome_shell(k):
    """The ceiling round the gallery, a drum, the glass (one big picture) and the boxes that keep everybody in."""
    n = 32; a = np.linspace(0, 2 * np.pi, n + 1); q0, q1 = np.cos(a), np.sin(a); half, side = wall_uv(k)
    reach = np.array([min(12.75, float(edge_at(t)) + 0.15) for t in a]); P_, I_ = [], []
    for r in (np.full(n + 1, DOME["r"]), DOME["r"] * 0.5 + reach * 0.5, reach):
        P_ += [(CX + r[i] * q0[i], DOME["y0"], CZ + r[i] * q1[i]) for i in range(n + 1)]
    for j in range(2):
        for i in range(n):
            b = j * (n + 1) + i; I_ += [(b, b + 1, b + n + 2), (b, b + n + 2, b + n + 1)]
    P_ = np.array(P_); m = mf.Mesh(P_, np.array(I_), np.tile([0, -1.0, 0], (len(P_), 1)), P_[:, [0, 2]]); T = m.P[m.I]
    if np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])[:, 1].mean() > 0:
        m.I = m.I[:, ::-1].copy()
    it = k._shell(m, ("plaster", (0.60, 0.66, 0.86)), None, None); k.shell.add(id(it))
    dr = [(DOME["r"], DOME["y0"]), (DOME["r"], DOME["y1"]), (DOME["r"] - 0.12, DOME["y1"])]; P_ = np.concatenate([np.stack([CX + r * q0, np.full(n + 1, y), CZ + r * q1], 1) for r, y in dr]); I_ = [t for j in range(2) for i in range(n) for b in [j * (n + 1) + i] for t in ((b, b + 1, b + n + 2), (b, b + n + 2, b + n + 1))]
    m = mf.Mesh(P_, np.array(I_), None, np.concatenate([np.stack([a / (2 * np.pi) * 46.0, np.full(n + 1, j * 0.8)], 1) for j in range(3)])); c = np.array([CX, 9.9, CZ]); T = m.P[m.I]; nn = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); m.I[(nn * (c - T.mean(1))).sum(1) < 0] = m.I[(nn * (c - T.mean(1))).sum(1) < 0][:, ::-1]; m = mf.Mesh(m.P, m.I, None, m.UV)
    it = k._shell(m, ("chapel", (0.8, 0.8, 0.9)), None, None); k.shell.add(id(it))
    # the glass: the picture covers the whole disc once
    rs = np.linspace(0, DOME["r"] - 0.12, 8)[1:]; P_ = np.concatenate([[[CX, dome_y(0), CZ]]] + [np.stack([CX + r * q0[:-1], np.full(n, dome_y(r)), CZ + r * q1[:-1]], 1) for r in rs]); R = DOME["r"]; UV = np.stack([0.5 + (P_[:, 0] - CX) / (2 * R), 0.5 + (P_[:, 2] - CZ) / (2 * R)], 1); I_ = [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)]
    for j in range(len(rs) - 1):
        for i in range(n):
            b0, b1, c0, c1 = 1 + j * n + i, 1 + j * n + (i + 1) % n, 1 + (j + 1) * n + i, 1 + (j + 1) * n + (i + 1) % n; I_ += [(b0, c0, c1), (b0, c1, b1)]
    m = mf.Mesh(P_, np.array(I_), None, UV); T = m.P[m.I]; nn = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); bad = nn[:, 1] > 0; m.I[bad] = m.I[bad][:, ::-1]; m = mf.Mesh(m.P, m.I, np.tile([0, -1.0, 0], (len(P_), 1)), UV); k.B("glass", m, (1.12, 1.12, 1.12), "mesh")
    for i in range(4):                                                      # lids over the ceiling and round the bowl
        w = (23.6, 0.55, 8.4) if i < 2 else (8.4, 0.55, 23.6); d = (0, 0, (-1, 1)[i % 2] * 11.6) if i < 2 else ((-1, 1)[i % 2] * 11.6, 0, 0); s.box_collider((CX + d[0], 9.82, CZ + d[2]), w, name="chapel roof")
    for i in range(12):
        t = (i + 0.5) / 12 * 2 * math.pi; d = np.array([math.cos(t), 0, math.sin(t)]); s.box_collider(tuple(np.array([CX, 11.4, CZ]) + d * (DOME["r"] + 0.32)), (0.5, 4.4, 4.2), rotation=look_rotation(tuple(np.cross([0, 1.0, 0], d)), (0, 1, 0)), name="chapel drum")
    s.box_collider((CX, DOME["top"] + 0.35, CZ), (15.6, 0.5, 15.6), name="chapel crown")


def edge_at(t):
    """Distance from the axis to the chapel wall in direction t."""
    x, z = abs(math.cos(t)), abs(math.sin(t))
    for r in np.linspace(10.0, 13.2, 400):
        u, v = r * x, r * z
        if max(u, v) >= FLAT + ARC or (u > FLAT and v > FLAT and math.hypot(u - FLAT, v - FLAT) >= ARC):
            return r
    return 13.2


# =============================================================================================== the glass: one drawing, used three times
def glass_shapes():
    """The window in the dome, in a disc of radius 1: [(points, color, kind)], back to front. Abstract: a night sky, a moon, poppies, ribbons.
    The dome shows it as a picture; the floor and the corridors get the same shapes as patches of colored moonlight."""
    g = np.random.default_rng(11); out = []; pol = lambda r, a: (r * math.cos(a), r * math.sin(a))                                                          # noqa: E731
    blues = ["#1b2f86", "#23479e", "#1d6aa8", "#2b2a7c", "#1f8a9a", "#3a3a9e", "#164a7a"]
    for r0, r1, n in ((0.0, 0.24, 7), (0.24, 0.46, 12), (0.46, 0.68, 18), (0.68, 0.88, 24)):
        off = g.uniform(0, 1)
        for i in range(n):
            a0, a1 = (i + off) / n * 2 * math.pi, (i + 1 + off) / n * 2 * math.pi; t = np.linspace(a0, a1, 4); pts = [pol(r1, a) for a in t] + ([pol(r0, a) for a in t[::-1]] if r0 else [(0.0, 0.0)]); out.append((pts, rgb(blues[int(g.integers(len(blues)))]) * g.uniform(0.8, 1.25), "sky"))
    for i in range(36):                                                      # the rim: amber and teal
        a0, a1 = i / 36 * 2 * math.pi, (i + 1) / 36 * 2 * math.pi; out.append(([pol(0.88, a0), pol(1.0, a0), pol(1.0, a1), pol(0.88, a1)], rgb(["#e88a1e", "#0f8f86", "#f2c04a", "#a02a5a"][i % 4]) * g.uniform(0.85, 1.15), "rim"))
    for k, (hue, y0, amp, ph, w) in enumerate((("#2ad0c0", -0.40, 0.13, 0.4, 0.090), ("#7a4cff", -0.24, 0.15, 1.3, 0.075), ("#ff7a2a", -0.56, 0.10, 2.2, 0.080))):
        x = np.linspace(-0.86, 0.86, 13); f = lambda q: y0 + amp * math.sin(q * 4.2 + ph) + 0.10 * q                                                       # noqa: E731
        for a, b in zip(x[:-1], x[1:]):
            if max(math.hypot(a, f(a)), math.hypot(b, f(b))) < 0.86:
                out.append(([(a, f(a) - w), (b, f(b) - w), (b, f(b) + w), (a, f(a) + w)], rgb(hue) * g.uniform(0.75, 1.2), "ribbon"))
    m, q = np.array([0.20, 0.36]), np.array([0.34, 0.47]); R, S = 0.36, 0.30       # the moon: a crescent in nine pieces
    t0 = np.linspace(math.radians(92), math.radians(360), 10)
    for a, b in zip(t0[:-1], t0[1:]):
        inner = lambda t: tuple(q + S * np.array([math.cos(t), math.sin(t)])); outer = lambda t: tuple(m + R * np.array([math.cos(t), math.sin(t)])); u = lambda t: math.radians(100) + (t - math.radians(92)) * (math.radians(345) - math.radians(100)) / math.radians(268)      # noqa: E731
        out.append(([outer(a), outer((a + b) / 2), outer(b), inner(u(b)), inner(u((a + b) / 2)), inner(u(a))], rgb(["#fff2c0", "#ffe08a", "#fff8e0"][int(g.integers(3))]) * g.uniform(0.92, 1.05), "moon"))
    for (x, y, r, h) in ((-0.44, 0.20, 0.23, "#ff2a3c"), (-0.10, -0.62, 0.17, "#ff3a7a"), (0.56, -0.18, 0.21, "#ff2438"), (-0.62, -0.28, 0.13, "#ff6a2a"), (-0.16, 0.68, 0.13, "#ff4a9a"), (0.42, -0.62, 0.12, "#ff2a3c")):
        ph = g.uniform(0, 6.28)
        for i in range(5):                                                  # a poppy: five petals and a dark heart
            a = ph + i * 2 * math.pi / 5; e = [(0.12, 0.0), (0.55, -0.44), (0.95, -0.36), (1.06, 0.0), (0.95, 0.36), (0.55, 0.44)]; c, s_ = math.cos(a), math.sin(a); out.append(([(x + r * (u * c - v * s_), y + r * (u * s_ + v * c)) for u, v in e], rgb(h) * g.uniform(0.75, 1.15), "poppy"))
        out.append(([(x + r * 0.26 * math.cos(t), y + r * 0.26 * math.sin(t)) for t in np.arange(8) * math.pi / 4], rgb("#2a1040"), "heart"))
    for (x, y, r) in ((-0.20, 0.42, 0.055), (0.66, 0.30, 0.05), (-0.72, 0.46, 0.05), (0.06, 0.06, 0.06), (0.30, -0.36, 0.045), (-0.40, -0.08, 0.04)):
        out.append(([(x + r * (1 if i % 2 == 0 else 0.42) * math.cos(i * math.pi / 4 + 0.4), y + r * (1 if i % 2 == 0 else 0.42) * math.sin(i * math.pi / 4 + 0.4)) for i in range(8)], rgb("#fff0b0"), "star"))
    return out


PAINT = rk.PAINT


@rk.texture("gs_glass", glass_shapes, *PAINT)
def _t_glass(size=1024, seed=0, **_):
    """The dome from below: glowing glass between lead lines, brightest round the moon."""
    from PIL import Image, ImageDraw
    S = size * 2; im = Image.new("RGB", (S, S), (6, 6, 10)); d = ImageDraw.Draw(im); at = lambda p: ((0.5 + 0.5 * p[0]) * S, (0.5 - 0.5 * p[1]) * S); ink = lambda c: tuple(int(255 * min(max(float(v), 0), 1)) for v in c)       # noqa: E731
    for pts, c, kind in glass_shapes():
        q = [at(p) for p in pts]; d.polygon(q, fill=ink(np.asarray(c) * 0.94 + 0.02)); d.line(q + q[:2], fill=(5, 5, 8), width=13 if kind in ("sky", "rim") else 10, joint="curve")
    d.ellipse((4, 4, S - 4, S - 4), outline=(5, 5, 8), width=22); a = np.asarray(im.resize((size, size), Image.LANCZOS), float) / 255.0; u, v = np.meshgrid((np.arange(size) + 0.5) / size * 2 - 1, 1 - (np.arange(size) + 0.5) / size * 2); n1, n2 = tg.n01(size, 9, 5, 3), tg.n01(size, 60, 3, 4)
    k = (0.62 + 0.55 * np.exp(-((u - 0.2) ** 2 + (v - 0.36) ** 2) / 0.30) + 0.24 * (n1 - 0.5)) * (0.88 + 0.24 * n2); return tg.out(np.clip(a * k[..., None], 0, 1), 0 * u, 0 * u + 0.85)


# =============================================================================================== textures of this building
@rk.texture("gs_gloss", *PAINT)
def _t_gloss(size=1024, seed=0, low="#1c4a3c", line="#d8c89a", high="#58806f", rail="#8a5a34", wear=0.5, **_):
    """X-RAY: thick green gloss paint to the shoulder, a cream line, paler green above, a wooden rail where trolleys hit the wall. 5 m square."""
    x, y = rk.meters(size, 5.0); n1, n2, n3 = tg.n01(size, 5, 5, seed + 1), tg.n01(size, 24, 4, seed + 2), tg.n01(size, 90, 3, seed + 3); h = 0.10 * n3 + 0.12 * n2
    e = y + 0.006 * (n2 - 0.5); c = np.where((e < 1.62)[..., None], rgb(low), rgb(high)) * (0.80 + 0.30 * n1 + 0.10 * (n3 - 0.5))[..., None]; c = np.where((np.abs(e - 1.66) < 0.040)[..., None], rgb(line), c); c = np.where((np.abs(e - 1.76) < 0.012)[..., None], rgb(line) * 0.9, c)
    sheen = np.repeat(tg.n01(size, 7, 3, seed + 21)[size // 2:size // 2 + 1], size, 0); c = c * (1 + 0.42 * (tg.smooth(0.52, 0.80, sheen) * (y < 1.62) * tg.smooth(0.2, 1.2, y)))[..., None]                                # the lamp across the corridor, seen in the paint
    f = tg.n01(size, 9, 6, seed + 11, 0.55, 0.4) + 0.12 * n3 + 0.12 * tg.smooth(0.30, 0.0, np.abs(y - 0.85)); lv = np.quantile(f, 1 - 0.055 * wear); bare = tg.smooth(lv, lv + 0.010, f); lip = tg.smooth(lv - 0.014, lv, f) * (1 - bare); c = tg.mix(c, rgb(line) * 0.95, lip * 0.7); c = tg.mix(c, np.array([0.56, 0.52, 0.46]) * (0.7 + 0.5 * n2[..., None]), bare); h = h + 0.4 * lip - 0.5 * bare
    c = tg.mix(c, np.array([0.10, 0.12, 0.10]), np.clip(tg._cracks(size, seed + 6, 4, 0.004), 0, 1) * (y > 1.8) * 0.8); drip = tg.smooth(0.64, 0.92, np.repeat(tg.n01(size, 42, 3, seed + 12)[:1], size, 0) * (0.55 + 0.6 * tg.smooth(2.0, 4.4, y))) * n2 * (y > 1.8); c = tg.mix(c, c * np.array([0.62, 0.56, 0.42]), np.clip(drip * 1.6, 0, 0.7))
    g = np.repeat(tg.n01(size, 60, 3, seed + 31)[:1], size, 0) * 0.3 + n1 * 0.7; r = np.abs(y - 0.95) < 0.085; c = np.where(r[..., None], rgb(rail) * (0.60 + 0.55 * g)[..., None], c); h = np.where(r, 2.2 * rk.bumps(y - 0.95, 0.085), h); c = c * (1 - 0.40 * tg.smooth(0.12, 0.0, 0.865 - y) * (y < 0.865))[..., None]
    for u in (1.02, 3.60):                                                  # conduits with a switch box
        w = np.abs(x - u); q = (w < 0.022) & (y > 1.45); c = np.where(q[..., None], np.array([0.56, 0.58, 0.56]) * (0.45 + 0.75 * rk.bumps(x - u - 0.006, 0.024))[..., None], c); b = (w < 0.062) & (np.abs(y - 1.36) < 0.095); c = np.where(b[..., None], np.array([0.72, 0.68, 0.56]), c); c = np.where(((w < 0.016) & (np.abs(y - 1.36) < 0.030))[..., None], np.array([0.12, 0.11, 0.10]), c); h = np.where(b, 0.9, h); c = c * (1 - 0.35 * tg.smooth(0.05, 0.0, x - u - 0.022) * (x > u + 0.022) * (y > 1.45))[..., None]
    sk = y < 0.20; c = np.where(sk[..., None], rgb(low) * 0.55 * (0.8 + 0.5 * tg.smooth(0.0, 0.18, y))[..., None], c); h = np.where(sk, 1.2 * tg.smooth(0.20, 0.13, y), h); c = c * (1 - 0.30 * tg.smooth(0.5, 0.2, y + 0.2 * n1) - 0.28 * tg.smooth(4.0, 4.5, y + 0.2 * n1))[..., None]; return rk.painted(c, h, 0.45)


def _frieze(x, y, per=1.25):
    """What a hospital paints for its patients: poppy, moon, poppy seed head, sleeping eye. Returns masks over a band one meter... of unit height."""
    u = (x / per) % 1 * 4; k = np.floor(u).astype(int); a, b = (u - k - 0.5) * 2, (y - 0.5) * 2; r, th = np.hypot(a, b - 0.12), np.arctan2(b - 0.12, a)
    petal = tg.smooth(0.03, -0.03, r - 0.46 - 0.10 * np.cos(4 * th)); heart = tg.smooth(0.03, -0.03, r - 0.16); stem = tg.smooth(0.035, 0.0, np.abs(a - 0.10 * np.sin(b * 3))) * (b < -0.2)
    moon = tg.smooth(0.03, -0.03, np.hypot(a, b) - 0.60) * tg.smooth(-0.03, 0.03, np.hypot(a - 0.26, b - 0.14) - 0.48); star = tg.smooth(0.03, -0.03, np.hypot(a - 0.36, b - 0.18) * (1 + 0.45 * np.cos(4 * np.arctan2(b - 0.18, a - 0.36))) - 0.13)
    pod = np.maximum(tg.smooth(0.03, -0.03, np.hypot(a / 0.30, (b - 0.10) / 0.36) - 1), tg.smooth(0.03, -0.03, np.maximum(np.abs(a) - 0.28, np.abs(b - 0.50) - 0.07)))
    eye = tg.smooth(0.05, 0.0, np.abs(b + 0.10 + 0.32 * np.cos(np.clip(a / 0.62, -1, 1) * np.pi / 2)) - 0.02) * (np.abs(a) < 0.62)
    for q in (-0.44, -0.22, 0.0, 0.22, 0.44):
        eye = np.maximum(eye, tg.smooth(0.04, 0.0, np.abs(a - q - (b + 0.46) * -q * 0.7) - 0.012) * (np.abs(b + 0.10 + 0.32 * np.cos(q / 0.62 * np.pi / 2) + 0.12) < 0.13))
    is_ = lambda n: (k == n) * 1.0                                                                                                                           # noqa: E731
    return dict(red=is_(0) * petal, dark=np.maximum(is_(0) * heart, is_(3) * eye), green=np.maximum(is_(0) * stem, is_(2) * np.maximum(pod, stem)), gold=is_(1) * np.maximum(moon, star))


@rk.texture("gs_ward", _frieze, *PAINT)
def _t_ward(size=1024, seed=0, low="#b98f3c", high="#ecd9a0", cream="#f3e8c6", trim_="#8a5a2c", wear=0.5, **_):
    """WARD: mustard gloss to the hip, a painted frieze at eye height, faded yellow above with pale pinstripes, stains where water came. 5 m square."""
    x, y = rk.meters(size, 5.0); n1, n2, n3 = tg.n01(size, 5, 5, seed + 1), tg.n01(size, 24, 4, seed + 2), tg.n01(size, 90, 3, seed + 3); h = 0.12 * n2 + 0.08 * n3; pin = tg.smooth(0.020, 0.008, np.abs((x / 0.3125) % 1 - 0.5) * 0.3125)
    c = np.where((y < 1.18)[..., None], rgb(low), rgb(high)) * (0.82 + 0.28 * n1 + 0.08 * (n3 - 0.5))[..., None]; c = tg.mix(c, rgb(cream), pin * (y > 1.85) * 0.45); f = _frieze(x, (y - 1.27) / 0.50); band = (y > 1.27) & (y < 1.77); q = rgb(cream) * (0.84 + 0.22 * n1)[..., None]
    for k_, col in (("green", "#6f8a4a"), ("gold", "#dda32e"), ("red", "#c4442e"), ("dark", "#33211c")):
        q = tg.mix(q, rgb(col) * (0.85 + 0.25 * n2)[..., None], f[k_] * (0.82 + 0.18 * n3))
    c = np.where(band[..., None], q, c)
    for yy, w in ((1.22, 0.050), (1.81, 0.035)):
        m = np.abs(y - yy) < w; c = np.where(m[..., None], rgb(trim_) * (0.80 + 0.35 * n2)[..., None], c); h = np.where(m, 1.6 * rk.bumps(y - yy, w), h); c = c * (1 - 0.32 * tg.smooth(0.09, 0.0, yy - w - y) * (y < yy - w))[..., None]
    e = tg.n01(size, 6, 6, seed + 11, 0.55, 0.4) + 0.10 * n3; lv = np.quantile(e, 1 - 0.07 * wear); bare = tg.smooth(lv, lv + 0.010, e) * (np.abs(y - 1.5) > 0.3); lip = tg.smooth(lv - 0.018, lv, e) * (1 - bare); c = tg.mix(c, np.array([0.95, 0.90, 0.80]), lip * 0.6); c = tg.mix(c, np.array([0.60, 0.55, 0.47]) * (0.72 + 0.5 * n2[..., None]), bare); h = h + 0.5 * lip - 0.5 * bare
    s_ = tg.n01(size, 4, 5, seed + 17); ring = tg.smooth(0.030, 0.0, np.abs(s_ - 0.62)) + 0.5 * tg.smooth(0.62, 0.70, s_); c = tg.mix(c, c * np.array([0.78, 0.62, 0.40]), np.clip(ring * tg.smooth(2.2, 3.6, y) * 0.8, 0, 0.8)); drip = tg.smooth(0.62, 0.90, np.repeat(tg.n01(size, 44, 3, seed + 12)[:1], size, 0) * (0.55 + 0.6 * tg.smooth(2.4, 4.5, y))) * (y > 1.86); c = tg.mix(c, c * np.array([0.74, 0.60, 0.42]), np.clip(drip * n2 * 1.8, 0, 0.7))
    boards = tg.smooth(0.012, 0.004, np.abs((x / 0.15625) % 1 - 0.5) * 0.15625) * (y < 1.17) * (y > 0.24); c = c * (1 - 0.30 * boards)[..., None]; h = h - 0.6 * boards; sk = y < 0.24; c = np.where(sk[..., None], rgb(trim_) * 0.62 * (0.8 + 0.5 * tg.smooth(0.0, 0.2, y))[..., None], c); h = np.where(sk, 1.2 * tg.smooth(0.24, 0.16, y), h)
    return rk.painted(c * (1 - 0.26 * tg.smooth(0.5, 0.2, y + 0.2 * n1) - 0.24 * tg.smooth(4.0, 4.5, y + 0.2 * n1))[..., None], h, 0.45)


@rk.texture("gs_chapel", *PAINT)
def _t_chapel(size=1024, seed=0, night="#1c2a5c", deep="#131a40", gold="#d9a94a", stone="#9a9cb0", **_):
    """The chapel: pale stone to the hip, a painted row of pointed arches full of stars, gold lines, midnight blue above. 5 m square."""
    x, y = rk.meters(size, 5.0); n1, n2, n3 = tg.n01(size, 5, 5, seed + 1), tg.n01(size, 24, 4, seed + 2), tg.n01(size, 90, 3, seed + 3); w = 1.25; a = ((x / w) % 1 - 0.5) * w; h = 0.12 * n2
    c = rgb(night) * (0.80 + 0.40 * n1)[..., None] * (0.92 + 0.16 * n3)[..., None]; sp = 2.35; R = 0.86; off = R - 0.46; d = np.where(y < sp, np.abs(a) - 0.46, np.hypot(np.abs(a) + off, y - sp) - R); inn = (d < 0) & (y > 1.16)
    c = np.where(inn[..., None], (rgb(deep) * (1 - 0.75 * tg.smooth(1.1, 3.4, y))[..., None] + rgb("#3a5aa8") * (0.75 * tg.smooth(3.3, 1.2, y))[..., None]) * (0.85 + 0.30 * n1)[..., None], c)
    r = np.random.default_rng(seed + 7)
    for q in range(150):                                                    # stars of three sizes, gold leaf; they tile
        sx, sy, sr = r.uniform(0, 5), r.uniform(1.4, 4.35), [0.020, 0.030, 0.050][int(r.choice(3, p=[0.6, 0.3, 0.1]))]; dx = (x - sx + 2.5) % 5 - 2.5; m = np.abs(dx) < 0.12; b = (np.abs(y - sy) < 0.12) & m
        if b.any():
            u, v = dx[b], (y - sy)[b]; t = np.arctan2(v, u); k = tg.smooth(0.004, -0.004, np.hypot(u, v) * (1 - 0.55 * np.cos(4 * t)) / 1.55 - sr * 0.62) * (0.65 + 0.35 * n3[b]) * (0.9 if r.random() < 0.85 else 0.25); c[b] = tg.mix(c[b], rgb("#ffe2a0"), k)
    line = tg.smooth(0.020, 0.012, np.abs(d + 0.0)) * (y > 1.16) + tg.smooth(0.008, 0.003, np.abs(d - 0.045)) * (y > 1.16); h = h + line; flake = tg.smooth(0.30, 0.42, n2); c = tg.mix(c, rgb(gold) * (0.72 + 0.5 * n3)[..., None], np.clip(line, 0, 1) * flake)
    tre = tg.smooth(0.010, 0.002, np.abs(np.hypot(a - 0.0 * a, y - 3.62) * (1 + 0.16 * np.cos(3 * np.arctan2(y - 3.62, a))) - 0.0) - 0.0); del tre
    b_ = (np.abs(a) - 0.625); ros = tg.smooth(0.01, -0.01, np.hypot(b_, y - 3.40) * (1 + 0.22 * np.cos(6 * np.arctan2(y - 3.40, b_))) - 0.10); c = tg.mix(c, rgb(gold) * 0.85, ros * flake); c = tg.mix(c, rgb("#a8324a"), tg.smooth(0.01, -0.01, np.hypot(b_, y - 3.40) - 0.045))
    j = np.floor(y / 0.29); u = x / 0.625 + 0.5 * (j % 2); i = np.floor(u); joint = np.maximum(tg.smooth(0.306, 0.3115, np.abs(u - i - 0.5) * 0.625), tg.smooth(0.139, 0.1445, np.abs(y - (j + 0.5) * 0.29))); v = np.random.default_rng(seed + 9).random((6, 8))[np.clip(j, 0, 5).astype(int), i.astype(int) % 8]
    low = y < 1.10; c = np.where(low[..., None], rgb(stone) * (0.66 + 0.18 * v + 0.26 * n1)[..., None] * (0.92 + 0.16 * n3)[..., None] * (1 - 0.45 * joint)[..., None], c); h = np.where(low, 1 - joint, h)
    for yy, ww, col in ((1.13, 0.045, stone), (4.05, 0.022, gold), (4.42, 0.060, stone)):
        m = np.abs(y - yy) < ww; c = np.where(m[..., None], rgb(col) * (0.85 + 0.25 * n2)[..., None], c); h = np.where(m, 1.8 * rk.bumps(y - yy, ww), h); c = c * (1 - 0.35 * tg.smooth(0.10, 0.0, yy - ww - y) * (y < yy - ww))[..., None]
    zig = np.abs(((x / 0.3125) % 1) - 0.5) * 2; fr = (y > 4.10) & (y < 4.34); c = np.where(fr[..., None], np.where((zig > (y - 4.10) / 0.24)[..., None], rgb("#8a2a44"), rgb("#1f6a70")) * (0.8 + 0.35 * n2)[..., None], c)
    f = tg.n01(size, 7, 6, seed + 11, 0.55, 0.4); lv = np.quantile(f, 0.972); bare = tg.smooth(lv, lv + 0.008, f) * (y > 1.2); c = tg.mix(c, np.array([0.62, 0.60, 0.60]) * (0.7 + 0.5 * n2[..., None]), bare); drip = tg.smooth(0.64, 0.92, np.repeat(tg.n01(size, 42, 3, seed + 12)[:1], size, 0) * (0.55 + 0.6 * tg.smooth(2.0, 4.4, y))); c = tg.mix(c, c * 0.55, np.clip(drip * n2 * 1.4, 0, 0.6))
    return rk.painted(c * (1 - 0.30 * tg.smooth(0.35, 0.0, y + 0.1 * n1))[..., None], h - bare, 0.5)


@rk.texture("gs_acoustic", *PAINT)
def _t_acoustic(size=512, seed=0, color="#d2d2cc", **_):
    """A dropped ceiling: 62.5 cm tiles with worm holes in a metal grid, some stained by the pipes above. 2.5 m square."""
    x, y = rk.meters(size, 2.5); t = 0.625; i, j = np.floor(x / t), np.floor(y / t); a, b = x - i * t, y - j * t; e = np.minimum(np.minimum(a, t - a), np.minimum(b, t - b)); n1, n2, n3 = tg.n01(size, 4, 5, seed + 1), tg.n01(size, 30, 4, seed + 2), tg.n01(size, 110, 2, seed + 3); v = np.random.default_rng(seed + 4).random((4, 4))[j.astype(int) % 4, i.astype(int) % 4]
    c = rgb(color) * (0.76 + 0.16 * v + 0.16 * n1)[..., None]; worm = tg.smooth(0.62, 0.70, 0.55 * n3 + 0.45 * n2) * (e > 0.03); c = c * (1 - 0.42 * worm)[..., None]; bar = e < 0.014; c = np.where(bar[..., None], np.array([0.86, 0.87, 0.86]), c); c = c * (1 - 0.45 * tg.smooth(0.034, 0.014, e) * (e >= 0.014))[..., None]
    for (cx, cy, r) in ((0.55, 1.75, 0.34), (1.95, 0.70, 0.26)):
        d = np.hypot(x - cx, y - cy) + 0.16 * (n1 - 0.5); c = tg.mix(c, c * np.array([0.74, 0.58, 0.36]), (0.45 * tg.smooth(r, r - 0.05, d) + 0.55 * tg.smooth(0.022, 0.0, np.abs(d - r))) * (e > 0.014)); sag = 0
    return rk.painted(c, np.where(bar, 1.0, 0.0) - 0.3 * worm, 0.4)


@rk.texture("gs_padded", *PAINT)
def _t_padded(size=512, seed=0, color="#e4ded0", **_):
    """Quilted canvas: 62.5 cm cushions, buttons, stitches, thumb marks. 2.5 m square."""
    x, y = rk.meters(size, 2.5); t = 0.625; a, b = (x / t) % 1 - 0.5, (y / t) % 1 - 0.5; p, q = (a + b), (a - b); d = np.minimum(np.abs(np.abs(p) - 0.5), np.abs(np.abs(q) - 0.5)); n1, n2, n3 = tg.n01(size, 4, 5, seed + 1), tg.n01(size, 30, 4, seed + 2), tg.n01(size, 110, 2, seed + 3); puff = np.sqrt(np.clip(d * 2.4, 0, 1)); but = np.minimum(np.hypot(a, np.abs(b) - 0.5), np.hypot(np.abs(a) - 0.5, b))
    fold = 0.10 * np.sin(np.arctan2(b, a) * 14) * np.exp(-but * 14); c = rgb(color) * (0.42 + 0.60 * puff + fold)[..., None] * (0.84 + 0.24 * n1)[..., None] * (0.95 + 0.08 * n3)[..., None]; c = np.where((but < 0.035)[..., None], np.array([0.40, 0.34, 0.27]), c); st = tg.smooth(0.010, 0.004, np.abs(d - 0.030)) * (np.sin((p + q) * 150) > 0); c = c * (1 - 0.25 * st)[..., None]; stain = tg.smooth(0.60, 0.82, n2 * 0.5 + n1 * 0.5); c = tg.mix(c, c * np.array([0.82, 0.70, 0.52]), stain * 0.7); return rk.painted(c, puff * 1.4, 0.5)


@rk.texture("gs_terrazzo", *PAINT)
def _t_terrazzo(size=512, seed=0, color="#9ea4ae", **_):
    """Polished terrazzo with brass strips, 2.5 m square. The floor is wet with light: pale streaks are painted in, because the game has no mirrors."""
    from PIL import Image, ImageDraw
    S = size * 2; g = np.random.default_rng(seed + 3); im = Image.new("L", (S, S), 0); d = ImageDraw.Draw(im); tone = Image.new("RGB", (S, S)); dt = ImageDraw.Draw(tone); pal = [(232, 230, 222), (70, 78, 96), (180, 120, 96), (120, 136, 150), (210, 196, 160), (48, 50, 60)]
    for _q in range(5200):
        cx, cy, r, n = g.uniform(0, S), g.uniform(0, S), g.uniform(3, 10), int(g.integers(4, 7)); a0 = g.uniform(0, 6.28); col = pal[int(g.integers(6))]
        for ox in (-S, 0, S):
            for oy in (-S, 0, S):
                if -12 < cx + ox < S + 12 and -12 < cy + oy < S + 12:
                    p = [(cx + ox + r * g.uniform(0.7, 1.1) * math.cos(a0 + k * 6.28 / n), cy + oy + r * 0.8 * math.sin(a0 + k * 6.28 / n)) for k in range(n)]; d.polygon(p, fill=255); dt.polygon(p, fill=col)
    m = np.asarray(im.resize((size, size), Image.LANCZOS), float) / 255.0; t = np.asarray(tone.resize((size, size), Image.LANCZOS), float) / 255.0; x, y = rk.meters(size, 2.5); n1, n2 = tg.n01(size, 3, 5, seed + 1), tg.n01(size, 30, 4, seed + 2); c = tg.mix(np.broadcast_to(rgb(color), (size, size, 3)), t, m * 0.62) * (0.74 + 0.30 * n1)[..., None]
    lo = tg.n01(size, 5, 4, seed + 8); c = c + (tg.smooth(0.56, 0.78, lo) * 0.14)[..., None] * np.array([0.9, 1.0, 1.15]); e = np.minimum(np.abs((x / 1.25) % 1 - 0.5), np.abs((y / 1.25) % 1 - 0.5)) * 1.25; c = np.where((e < 0.008)[..., None], np.array([0.80, 0.62, 0.32]) * (0.8 + 0.4 * n2)[..., None], c); cr = np.clip(tg._cracks(size, seed + 6, 4, 0.006), 0, 1); return rk.painted(c * (1 - 0.5 * cr)[..., None], 0.2 * m, 0.10)


@rk.texture("gs_drawers", *PAINT)
def _t_drawers(size=512, seed=0, color="#a9b3b2", **_):
    """Cold steel doors, 83 cm square, with a latch and a card holder. 2.5 m square."""
    x, y = rk.meters(size, 2.5); t = 2.5 / 3; i, j = np.floor(x / t), np.floor(y / t); a, b = x - i * t, y - j * t; e = np.minimum(np.minimum(a, t - a), np.minimum(b, t - b)); n1, n2, n3 = tg.n01(size, 4, 5, seed + 1), tg.n01(size, 26, 4, seed + 2), tg.n01(size, 100, 2, seed + 3); v = np.random.default_rng(seed + 4).random((3, 3))[j.astype(int) % 3, i.astype(int) % 3]
    br = np.repeat(np.random.default_rng(5).random((size, 1)), size, 1); c = rgb(color) * (0.70 + 0.12 * v + 0.22 * n1 + 0.10 * (br - 0.5))[..., None]; h = tg.smooth(0.022, 0.050, e); gap = tg.smooth(0.020, 0.012, e); c = c * (1 - 0.80 * gap)[..., None]; c = c * (1 + 0.20 * tg.smooth(0.075, 0.055, e) * (e > 0.05))[..., None]
    la = (np.abs(a - t * 0.84) < 0.030) & (np.abs(b - t * 0.52) < 0.130); lb = (np.abs(a - t * 0.84) < 0.052) & (np.abs(b - t * 0.52) < 0.160); c = np.where(lb[..., None], np.array([0.46, 0.49, 0.50]), c); c = np.where(la[..., None], np.array([0.90, 0.92, 0.92]) * (0.55 + 0.55 * rk.bumps(a - t * 0.84, 0.032))[..., None], c); h = np.where(lb, 1.3, h); h = np.where(la, 2.2, h)
    ca = (np.abs(a - t * 0.42) < 0.110) & (np.abs(b - t * 0.76) < 0.052); cb = (np.abs(a - t * 0.42) < 0.128) & (np.abs(b - t * 0.76) < 0.070); c = np.where(cb[..., None], np.array([0.34, 0.36, 0.36]), c); c = np.where((ca & (v > 0.25))[..., None], np.array([0.92, 0.88, 0.76]), c); c = np.where((ca & (v > 0.25) & (np.abs((b / 0.034) % 1 - 0.5) < 0.10) & (np.abs(a - t * 0.42) < 0.085))[..., None], np.array([0.40, 0.36, 0.34]), c); hi = (np.abs(a - 0.055) < 0.018) & (np.abs(np.abs(b - t / 2) - t * 0.30) < 0.05); c = np.where(hi[..., None], np.array([0.38, 0.40, 0.41]), c)
    rust = tg.smooth(0.62, 0.86, n2) * tg.smooth(0.22, 0.02, b); c = tg.mix(c, np.array([0.48, 0.32, 0.20]), rust * 0.55); return rk.painted(c, h, 0.55)


# =============================================================================================== pictures
def _soft(b, base, glow, cx=0.5, cy=0.5, w=0.35):
    b.fill(base); g0, g1 = rgb(base), rgb(glow); b.shade(lambda u, v: 1 + (np.exp(-((u - cx) ** 2 + (v - cy) ** 2) / w ** 2)[..., None]) * (g1 / np.maximum(g0, 0.02) - 1)); return b


BONE, GRAY = "#eaf4ff", "#8fa6d8"


@rk.picture("film")
def _p_film(b, r, kind=[0]):
    """X-ray films with something wrong in every one of them."""
    n = kind[0] % 8; kind[0] += 1; _soft(b, "#0c1230", "#26357a", 0.5, 0.5, 0.42); B_, G_ = BONE, "#7f95d0"
    if n == 0:                                                              # a hand with six fingers
        b.poly([(32, 58), (70, 58), (64, 82), (38, 82)], G_); [b.line([(34 + i * 6.8, 60), (20 + i * 12, 30 - 10 * math.sin(i * 0.63))], B_, 5.4) for i in range(6)]; [b.oval(34 + i * 6.8 - (14 - i * 5.2) * q, 60 - (30 + 10 * math.sin(i * 0.63)) * q, 3.6, 3.0, "#ffffff") for i in range(6) for q in (0.0, 0.42, 0.74)]; b.line([(43, 82), (43, 98)], B_, 7).line([(57, 82), (57, 98)], B_, 7)
    elif n == 1:                                                            # a bird in a ribcage
        b.line([(50, 6), (50, 94)], G_, 7); [b.line([(50, 14 + i * 12), (22 - (i % 2), 20 + i * 12), (17, 32 + i * 11), (30, 40 + i * 10)], B_, 3.6).line([(50, 14 + i * 12), (78, 20 + i * 12), (83, 32 + i * 11), (70, 40 + i * 10)], B_, 3.6) for i in range(5)]; b.oval(52, 48, 13, 10, "#ffffff").oval(65, 38, 7, 6.4, "#ffffff").poly([(71, 36), (81, 39), (71, 42)], "#ffffff").poly([(42, 46), (22, 58), (44, 58)], "#ffffff").oval(67, 37, 1.6, 1.6, "#0c1230").line([(50, 57), (48, 67)], "#ffffff", 2).line([(55, 57), (56, 67)], "#ffffff", 2)
    elif n == 2:                                                            # a key in a skull
        b.oval(50, 40, 33, 32, G_).oval(50, 40, 29, 28, "#3c4f96").rect(34, 64, 66, 88, G_, round_=8); [b.rect(36 + i * 5.8, 74, 40.6 + i * 5.8, 84, "#ffffff", round_=1) for i in range(5)]; b.oval(37, 52, 8, 8, "#0c1230").oval(63, 52, 8, 8, "#0c1230").oval(38, 30, 9, 9, None, "#ffffff", 5).line([(46, 30), (74, 30)], "#ffffff", 5).line([(66, 30), (66, 40)], "#ffffff", 5).line([(73, 30), (73, 38)], "#ffffff", 5)
    elif n == 3:                                                            # a guitar where the spine should be
        b.line([(50, 4), (50, 56)], B_, 6); [b.rect(43, 6 + i * 8, 57, 10 + i * 8, "#ffffff", round_=2) for i in range(6)]; b.oval(50, 62, 15, 13, B_).oval(50, 80, 20, 16, B_).oval(50, 70, 6, 6, "#0c1230").line([(42, 86), (58, 86)], "#0c1230", 3); [b.line([(47 + i * 3, 8), (47 + i * 3, 85)], "#5a70b8", 0.8) for i in range(3)]; b.line([(50, 14), (14, 26), (10, 60)], G_, 6).line([(50, 14), (86, 26), (90, 60)], G_, 6)
    elif n == 4:                                                            # two legs, one with a fish in the knee
        for x in (30, 70):
            b.line([(x, 2), (x, 42)], B_, 9).line([(x, 60), (x, 98)], B_, 8).oval(x, 44, 10, 7, B_).oval(x, 58, 9, 6, B_)
        b.oval(70, 51, 17, 7.6, "#ffffff").poly([(56, 51), (42, 43), (44, 59)], "#ffffff").oval(79, 49, 1.8, 1.8, "#0c1230"); [b.line([(62 + i * 4, 45), (60 + i * 4, 57)], "#7f95d0", 1.0) for i in range(4)]
    elif n == 5:                                                            # teeth, and one of them is a little house
        for i in range(9):
            y = 38 - 10 * math.sin(i / 8 * math.pi); b.rect(8 + i * 9.6, y, 15.6 + i * 9.6, y + 18, B_, round_=3); b.poly([(9 + i * 9.6, y), (15 + i * 9.6, y), (12 + i * 9.6, y - 13)], G_); (b.rect(8 + i * 9.6, 72 - y + 20, 15.6 + i * 9.6, 92 - y + 16, B_, round_=3) if i != 5 else b.rect(55, 58, 66, 74, "#ffffff").poly([(52, 58), (60.5, 46), (69, 58)], "#ffffff").rect(59, 65, 62.5, 74, "#0c1230"))
    elif n == 6:                                                            # a moon in a belly
        b.poly([(14, 8), (86, 8), (74, 44), (84, 96), (16, 96), (26, 44)], "#2f4390").line([(50, 4), (50, 96)], G_, 6); b.oval(50, 56, 22, 22, "#ffffff").oval(60, 50, 18, 18, "#2f4390"); [b.oval(x, y, 1.8, 1.8, "#ffffff") for x, y in ((62, 46), (68, 58), (30, 30), (72, 28), (28, 76))]
    else:                                                                   # nobody: just a coat hanger
        b.line([(50, 40), (14, 66), (86, 66), (50, 40), (50, 32), (58, 26), (54, 16), (44, 20)], B_, 4.4); [b.line([(50, 70 + i * 6), (50 - 20 + i * 3, 74 + i * 6)], "#3c4f96", 3).line([(50, 70 + i * 6), (70 - i * 3, 74 + i * 6)], "#3c4f96", 3) for i in range(4)]
    b.rect(0, 0, 100, 3, "#05070f").rect(0, 97, 100, 100, "#05070f").rect(0, 0, 3, 100, "#05070f").rect(97, 0, 100, 100, "#05070f"); b.rect(80, 5, 94, 10, "#dfe8ff")


@rk.picture("calls")
def _p_calls(b, r):
    """The nurse call board: every lamp is lit."""
    b.fill("#1a1c1a").rect(2, 3, 98, 97, "#2c3230", round_=3)
    for j in range(4):
        for i in range(8):
            x, y = 9 + i * 11.7, 15 + j * 23.4; c = ["#ff5a3a", "#ffd24a", "#8aff6a", "#ff5a3a"][int(r.integers(4))]; b.oval(x, y, 4.6, 9.6, "#0c0e0d").oval(x, y, 4.0, 8.4, c).oval(x - 0.8, y - 2.0, 1.5, 3.2, "#fffbe6").rect(x - 4.4, y + 10.6, x + 4.4, y + 13.6, "#b9b39c")


@rk.picture("wave")
def _p_wave(b, r):
    """A monitor. The heart goes on, then draws a little house, then goes on."""
    b.fill("#04140e"); [b.line([(i * 10, 0), (i * 10, 100)], "#0b3324", 0.8).line([(0, i * 10), (100, i * 10)], "#0b3324", 0.8) for i in range(11)]
    p = [(0, 55), (10, 55), (13, 48), (16, 55), (19, 55), (21, 62), (25, 18), (29, 80), (32, 55), (42, 55), (42, 40), (39, 40), (50, 26), (61, 40), (58, 40), (58, 55), (70, 55), (72, 62), (76, 20), (80, 78), (83, 55), (100, 55)]; b.line(p, "#1c7a4c", 5.5).line(p, "#8affc0", 2.2)


@rk.picture("nightwin")
def _p_nightwin(b, r):
    """Night outside: a moon behind bare trees."""
    b.fill("#101a3c"); b.shade(lambda u, v: 0.7 + 1.5 * np.exp(-((u - 0.66) ** 2 + (v - 0.26) ** 2) / 0.10)); b.oval(66, 26, 15, 15, "#f4f0d8").oval(61, 22, 3, 3, "#dcd6b8").oval(70, 31, 4, 4, "#dcd6b8").oval(69, 20, 2, 2, "#dcd6b8")
    def branch(x, y, a, L, w):
        q = (x + L * math.cos(a), y - L * math.sin(a)); b.line([(x, y), q], "#070a18", w)
        if L > 5:
            for e in (-0.5, 0.38):
                branch(q[0], q[1], a + e + r.uniform(-0.15, 0.15), L * 0.70, w * 0.66)
    branch(22, 100, 1.45, 26, 5.0); branch(88, 104, 1.75, 20, 4.0); b.poly([(0, 88), (30, 82), (64, 87), (100, 80), (100, 100), (0, 100)], "#070a18")


@rk.picture("chairprint")
def _p_chairprint(b, r):
    """A photograph of a chair, in red safelight."""
    b.fill("#f0e2d8").rect(6, 5, 94, 86, "#6a5048"); b.poly([(6, 60), (94, 60), (94, 86), (6, 86)], "#a88a7c"); c = "#1c1210"; k = r.uniform(-8, 8); b.rect(40 + k, 24, 60 + k, 30, c).rect(40 + k, 36, 60 + k, 40, c).line([(41 + k, 22), (41 + k, 78)], c, 2.6).line([(59 + k, 22), (59 + k, 78)], c, 2.6).poly([(38 + k, 52), (60 + k, 52), (66 + k, 60), (34 + k, 60)], c).line([(35 + k, 60), (35 + k, 82)], c, 2.6).line([(65 + k, 60), (65 + k, 82)], c, 2.6); b.poly([(34 + k, 82), (66 + k, 82), (88, 86), (60, 86)], "#7a5a50")


@rk.picture("toolboard")
def _p_toolboard(b, r):
    """A peg board for instruments: every tool in its painted outline."""
    b.fill("#cfd8dc"); [b.oval(4 + i * 6.15, 4 + j * 6.15, 0.7, 0.7, "#7d8a90") for i in range(16) for j in range(16)]; O, S_, D_ = "#2a62b8", "#5a666c", "#8d999e"
    def tool(f, c):
        f(O, 3.6); f(c, 0.0)
    tool(lambda c, e: b.line([(12, 12), (24, 46)], c, 2.6 + e).line([(24, 12), (12, 46)], c, 2.6 + e).oval(11, 50, 4.6 + e / 2, 5.4 + e / 2, None, c, 2.4 + e / 2).oval(25, 50, 4.6 + e / 2, 5.4 + e / 2, None, c, 2.4 + e / 2), S_)
    tool(lambda c, e: b.line([(38, 10), (38, 34), (46, 34), (46, 10)], c, 2.6 + e).line([(42, 34), (42, 56)], c, 2.8 + e), D_)                     # tuning fork
    tool(lambda c, e: b.poly([(58 - e / 2, 12 - e / 2), (94 + e / 2, 12 - e / 2), (94 + e / 2, 22 + e / 2), (58 - e / 2, 26 + e / 2)], c).rect(56 - e / 2, 10 - e / 2, 64 + e / 2, 30 + e / 2, c, round_=2), S_)
    tool(lambda c, e: b.line([(60, 40), (92, 40)], c, 2.2 + e).oval(94, 40, 4 + e / 2, 3 + e / 2, c), D_)
    b.line([(60, 52), (76, 47), (92, 52), (90, 60), (76, 56), (62, 60), (60, 52)], O, 1.8)                                                       # this one is out
    tool(lambda c, e: b.line([(12, 66), (12, 94)], c, 3 + e).oval(12, 66, 4 + e / 2, 6 + e / 2, c), "#c9a24a")                                    # a spoon
    tool(lambda c, e: b.line([(24, 64), (24, 94)], c, 2.4 + e).line([(29, 64), (29, 94)], c, 2.4 + e), "#c98a4a")                                  # drum sticks
    tool(lambda c, e: b.line([(40, 66), (40, 94)], c, 3 + e).rect(34 - e / 2, 64 - e / 2, 50 + e / 2, 71 + e / 2, c, round_=2), S_)
    tool(lambda c, e: b.oval(66, 78, 9 + e / 2, 9 + e / 2, None, c, 2.6 + e / 2).line([(74, 84), (90, 93)], c, 3 + e), D_); b.grime(0.25, 3, 0.1)


@rk.picture("cabinet")
def _p_cabinet(b, r):
    """A glass door with jars behind it: buttons, eyes of dolls, a small moon."""
    b.fill("#dfe6e4").rect(5, 3, 95, 97, "#16211f")
    for j in range(4):
        y = 25 + j * 23.5; b.rect(5, y, 95, y + 1.8, "#a9bab6"); x = 9
        while x < 88:
            w, h = r.uniform(7, 13), r.uniform(9, 17); c = rgb(["#5ad0b8", "#e8b84a", "#d85a5a", "#8ab8e8", "#c8d8c0", "#b07ad8"][int(r.integers(6))]); b.rect(x, y - h, x + w, y, c * 0.45, round_=1.5).rect(x + 0.9, y - h * 0.72, x + w - 0.9, y - 0.8, c, round_=1).rect(x + w * 0.2, y - h - 2.4, x + w * 0.8, y - h, "#c8c0a8").line([(x + 1.8, y - h * 0.9), (x + 1.8, y - 2)], np.minimum(c * 1.4 + 0.2, 1), 0.9); k = r.random()
            if k < 0.22:
                b.oval(x + w / 2, y - h * 0.36, 2.6, 2.6, "#fbf8ee").oval(x + w / 2 + 0.4, y - h * 0.36, 1.1, 1.1, "#1a2a4a")
            elif k < 0.32:
                b.oval(x + w / 2, y - h * 0.36, 3, 3, "#fff2b8").oval(x + w / 2 + 1.2, y - h * 0.36 - 0.8, 2.4, 2.4, c)
            x += w + r.uniform(1, 3)
    b.poly([(12, 3), (28, 3), (8, 60), (5, 60), (5, 22)], "#2c3c39"); b.line([(30, 4), (10, 64)], "#3c4f4a", 1.4); b.rect(88, 46, 93, 58, "#8d9a96", round_=2); b.grime(0.25, 5, 0.12)


@rk.picture("folders")
def _p_folders(b, r):
    b.fill("#14131c")
    for j in range(3):
        y = 32 + j * 33; x = 1.0
        while x < 98:
            w, h = r.uniform(1.6, 4.2), r.uniform(23, 29); c = rgb(["#d8c08a", "#c9a86a", "#e4d6b0", "#a8b6c8", "#b06a5a", "#8a9a7a"][int(r.choice(6, p=[0.3, 0.24, 0.2, 0.1, 0.08, 0.08]))]) * r.uniform(0.75, 1.05); b.rect(x, y - h, x + w, y, c).rect(x, y - h, x + 0.5, y, c * 0.6)
            if r.random() < 0.6:
                b.rect(x + 0.5, y - h * r.uniform(0.6, 0.9), x + w - 0.3, y - h * 0.5, ["#f6f0dc", "#c2342a", "#2a7a8a"][int(r.integers(3))])
            x += w + (r.uniform(2, 6) if r.random() < 0.05 else 0.15)
        b.rect(0, y, 100, y + 1.4, "#8a8f9c")
    b.grime(0.3, 6, 0.1)


@rk.picture("swing")
def _p_swing(b, r):
    """A swing door with a round window and a steel plate where feet kick it."""
    b.fill("#cfdcd8").rect(3, 1.5, 97, 98.5, "#e2ebe6").rect(3, 1.5, 97, 3, "#ffffff").oval(50, 24, 25, 12.5, "#8f9c9a").oval(50, 24, 21, 10.5, "#16323c").poly([(36, 20), (50, 14.5), (56, 15), (38, 27)], "#4a7a88").rect(6, 78, 94, 97, "#a9b4b6"); [b.oval(x, y, 1.6, 0.8, "#6a7678") for x in (10, 50, 90) for y in (80, 95)]; b.rect(82, 44, 92, 62, "#b4bec0", round_=3).rect(84.6, 46, 89.4, 60, "#dfe6e6", round_=2); [b.line([(20 + i * 17 + r.uniform(-4, 4), 84 + r.uniform(-3, 3)), (32 + i * 17, 90 + r.uniform(-4, 4))], "#7d888a", 1.0) for i in range(4)]; b.grime(0.45, 7, 0.15)


@rk.picture("linen")
def _p_linen(b, r):
    """The side of a stack of folded sheets: soft edges, a dark line under every one, the fold at one end."""
    b.fill("#4a382c"); y = 0.0; cols = ("#f3ecdc", "#e9e2d2", "#f7f3ea", "#dfe6e6", "#efe0c0", "#b9cdd4", "#d98a6a")
    while y < 100:
        h = float(r.uniform(6.0, 10.5)); c = rgb(cols[int(r.choice(7, p=[0.24, 0.18, 0.2, 0.12, 0.10, 0.09, 0.07]))]) * r.uniform(0.9, 1.0); x0, x1 = r.uniform(0, 3.5), 100 - r.uniform(0, 3.5); y1 = min(y + h, 100)
        b.rect(x0, y, x1, y1, c * 0.90, round_=1.6).rect(x0 + 0.8, y + 0.15 * h, x1 - 0.8, y + 0.52 * h, c); n = int(r.integers(1, 3))
        for j in range(n):                                                   # the folded edges
            v = y + h * (j + 1) / (n + 1); b.line([(x0 + 1, v), (50, v + r.uniform(-0.3, 0.3)), (x1 - 1, v)], c * 0.72, 0.7)
        e = x0 if r.random() < 0.5 else x1; b.oval(e, (y + y1) / 2, 2.6, 0.36 * h, c * 1.02); b.rect(x0, y1 - 1.0, x1, y1, "#4a3828"); y = y1
    b.grime(0.16, 4, 0.05)


@rk.picture("crumple")
def _p_crumple(b, r):
    """A sheet that was thrown: sharp creases that start somewhere and run out, lit from one side, and a stitched hem round the edge."""
    b.fill("#fbf7f0"); g = np.random.default_rng(12); C = [(g.uniform(0, 1), g.uniform(0, 1), g.uniform(0, math.pi), g.uniform(0.22, 0.62), g.uniform(0.012, 0.040), g.uniform(-0.5, 0.5)) for _ in range(30)]

    def f(u, v):
        a, c = u + 0.045 * nz.fbm2(u * 3 + 3, v * 3, 3, seed=4), v + 0.045 * nz.fbm2(u * 3, v * 3 + 7, 3, seed=9); h = 0.030 * nz.fbm2(u * 2.2, v * 2.2, 3, seed=12); deep = 0 * u
        for x, y, t, L, w, bend in C:
            al = (a - x) * math.cos(t) + (c - y) * math.sin(t); ac = (c - y) * math.cos(t) - (a - x) * math.sin(t) + bend * al * al; q = np.clip(1 - (al / L) ** 2, 0, 1); h = h + w * 0.85 * np.exp(-np.abs(ac) / w) * q; deep = np.maximum(deep, np.exp(-((ac - 1.3 * w) / (0.7 * w)) ** 2) * q)
        gy, gx = np.gradient(h, 1.0 / h.shape[0]); e = np.minimum(np.minimum(u, 1 - u), np.minimum(v, 1 - v)); m = 0.84 + 0.30 * np.tanh(1.5 * (0.55 * gx + 0.85 * gy)) - 0.20 * deep
        m = m * (1 + 0.030 * np.sin(v * 420) * np.sin(u * 420)); m = np.where((e > 0.034) & (e < 0.046), m * 0.74, m); return np.clip(np.where(e < 0.034, m * 0.6 + 0.40, m), 0.34, 1.0)
    b.shade(f)


@rk.picture("eyechart")
def _p_eyechart(b, r):
    """An eye chart for people who cannot read: moons, hands, stars, smaller and smaller."""
    b.fill("#f2ecd8").rect(3, 3, 97, 97, None, "#b8a878", 1.2)
    def sign(n, x, y, q):
        if n == 0:
            b.oval(x, y, q, q, "#1c1a22").oval(x + q * 0.42, y - q * 0.2, q * 0.82, q * 0.82, "#f2ecd8")
        elif n == 1:
            b.poly([(x + q * (1 if i % 2 == 0 else 0.42) * math.sin(i * math.pi / 5), y - q * (1 if i % 2 == 0 else 0.42) * math.cos(i * math.pi / 5)) for i in range(10)], "#1c1a22")
        elif n == 2:
            b.oval(x, y + q * 0.35, q * 0.55, q * 0.6, "#1c1a22"); [b.line([(x + (i - 1.5) * q * 0.3, y + q * 0.2), (x + (i - 1.5) * q * 0.42, y - q * (0.85 if i in (1, 2) else 0.65))], "#1c1a22", q * 0.24) for i in range(4)]
        else:
            b.oval(x, y, q, q * 0.55, "#1c1a22").oval(x, y, q * 0.45, q * 0.45, "#f2ecd8").oval(x, y, q * 0.2, q * 0.2, "#1c1a22")
    y = 20
    for row, (n, q) in enumerate(((1, 13), (2, 9), (3, 6.4), (4, 4.6), (6, 3.2))):
        [sign((row * 2 + i * 3 + 0) % 4, 50 + (i - (n - 1) / 2) * q * 2.9, y, q) for i in range(n)]; y += q * 1.35 + (9 if row < 1 else 7)
    b.line([(10, 88), (90, 88)], "#c2342a", 1.4).line([(10, 92), (90, 92)], "#2a8a5a", 1.4); b.grime(0.3, 9, 0.1)


@rk.picture("toothposter")
def _p_toothposter(b, r):
    b.fill("#e86a9a").oval(50, 48, 42, 42, "#ffd0e0"); b.poly([(26, 28), (38, 22), (50, 27), (62, 22), (74, 28), (77, 46), (70, 60), (66, 80), (58, 82), (54, 62), (46, 62), (42, 82), (34, 80), (30, 60), (23, 46)], "#fffdf6"); b.oval(40, 44, 3, 4, "#2a1a24").oval(60, 44, 3, 4, "#2a1a24").line([(38, 54), (44, 58), (50, 59.4), (56, 58), (62, 54)], "#2a1a24", 2); [b.poly([(x, y - 5), (x + 1.4, y - 1.4), (x + 5, y), (x + 1.4, y + 1.4), (x, y + 5), (x - 1.4, y + 1.4), (x - 5, y), (x - 1.4, y - 1.4)], "#fff2a8") for x, y in ((16, 18), (84, 22), (14, 78), (86, 74))]; b.grime(0.3, 12, 0.12)


@rk.picture("poppyposter")
def _p_poppyposter(b, r):
    b.fill("#f0e2b8").rect(5, 4, 95, 96, "#1c3a4a"); b.oval(50, 30, 17, 17, "#f4e6b0").oval(57, 26, 14, 14, "#1c3a4a")
    for x, y, q in ((28, 62, 13), (54, 54, 16), (76, 66, 12)):
        b.line([(x, y), (x + 3, 96)], "#5a8a4a", 2.4); [b.oval(x + q * 0.5 * math.cos(a), y + q * 0.5 * math.sin(a), q * 0.62, q * 0.62, "#d8402e" if i % 2 else "#e85a3a") for i, a in enumerate(np.arange(5) * 1.257)]; b.oval(x, y, q * 0.34, q * 0.34, "#2a1420")
    b.grime(0.3, 13, 0.12)


@rk.picture("moonposter")
def _p_moonposter(b, r):
    b.fill("#dfe6d8").rect(5, 4, 95, 96, "#2a4a86").oval(50, 46, 34, 34, "#f6ecc0").oval(39, 42, 4, 1.4, "#3a2a20").oval(61, 42, 4, 1.4, "#3a2a20").line([(40, 58), (50, 61), (60, 58)], "#3a2a20", 1.8).rect(20, 74, 80, 92, "#c8524a").poly([(20, 74), (80, 74), (84, 82), (16, 82)], "#e87a6a"); [b.oval(x, y, 1.4, 1.4, "#fff8d8") for x, y in ((14, 14), (84, 18), (90, 50), (12, 60), (74, 10))]; b.grime(0.3, 15, 0.12)


@rk.picture("chart")
def _p_chart(b, r):
    """The clip board at the foot of a bed: a curve that ends well above the paper."""
    b.fill("#7a5230").rect(6, 8, 94, 97, "#f4eeda").rect(34, 2, 66, 11, "#a8acb0", round_=2); [b.line([(10, 22 + i * 9), (90, 22 + i * 9)], "#b8c8d8", 0.8) for i in range(8)]; [b.line([(18 + i * 12, 18), (18 + i * 12, 92)], "#d8dfe4", 0.7) for i in range(7)]; b.line([(12, 74), (22, 66), (30, 70), (40, 52), (48, 58), (58, 40), (66, 44), (76, 22), (84, 12)], "#c2342a", 2.2); b.grime(0.25, 17, 0.1)


@rk.picture("radiator")
def _p_radiator(b, r):
    b.fill("#6a6c62"); [b.rect(1.5 + i * 10, 2, 9.6 + i * 10, 98, "#d6d2c0", round_=3).rect(3.0 + i * 10, 6, 5.0 + i * 10, 94, "#f2efe0", round_=2).rect(7.6 + i * 10, 4, 9.4 + i * 10, 96, "#a09c8a", round_=2) for i in range(10)]; b.grime(0.45, 19, 0.1)


@rk.picture("drawerwood")
def _p_drawerwood(b, r):
    b.fill("#4a3a2c"); [b.rect(1.6 + i * 24.6, 1.6 + j * 24.6, 24.6 + i * 24.6, 24.6 + j * 24.6, tuple(rgb("#a87a4a") * r.uniform(0.8, 1.1)), round_=1.4).rect(7 + i * 24.6, 6 + j * 24.6, 19 + i * 24.6, 11.6 + j * 24.6, "#efe4c4").oval(13 + i * 24.6, 18 + j * 24.6, 2.4, 2.4, "#d8b45a") for i in range(4) for j in range(4)]; b.grime(0.35, 21, 0.1)


@rk.picture("vend")
def _p_vend(b, r):
    """The machine in the corridor that sells jars."""
    b.fill("#14161a").rect(2, 1, 98, 99, "#b8322e", round_=3).rect(7, 5, 70, 78, "#fff4d0")
    for j in range(5):
        y = 18 + j * 14; b.rect(7, y, 70, y + 1.2, "#8a8f96"); [b.rect(9 + i * 12.2, y - 9.5, 17.5 + i * 12.2, y, ["#58d08a", "#f2a62a", "#e84a6a", "#4aa8e8", "#b87ae8"][(i * 2 + j * 3) % 5], round_=2).rect(10.4 + i * 12.2, y - 11, 16 + i * 12.2, y - 9.5, "#f4f0e0") for i in range(5) if (i, j) != (3, 2)]
    b.rect(75, 12, 93, 40, "#2a2c32", round_=2); [b.oval(79.5 + (i % 3) * 5, 17 + (i // 3) * 6, 1.7, 1.7, "#ffd86a") for i in range(12)]; b.rect(78, 48, 90, 52, "#14161a").rect(10, 83, 68, 95, "#14161a", round_=2).rect(12, 84.5, 66, 88, "#3a3d44"); b.grime(0.2, 23, 0.1)


# cut-out pictures
@rk.picture("bouquet")
def _p_bouquet(b, r):
    """Flowers seen from the side, for crossed cards."""
    pal = [["#ff5a8a", "#ff9ab8", "#d82a5a"], ["#fff4e0", "#ffe08a", "#ffd0dc"], ["#e8342e", "#ff6a3a", "#ff3a5a"]][int(r.integers(3))]
    for i in range(16):
        x = 50 + r.uniform(-34, 34); b.line([(50 + (x - 50) * 0.2, 99), (50 + (x - 50) * 0.7, 66), (x, r.uniform(28, 60))], ["#2f5a34", "#3f7a44"][i % 2], 2.0)
    for i in range(14):
        a = r.uniform(0.3, 2.84); q = r.uniform(24, 44); x, y = 50 + q * math.cos(a), 74 - q * math.sin(a); b.poly([(x, y), (x + 9 * math.cos(a + 0.5), y - 9 * math.sin(a + 0.5)), (x + 15 * math.cos(a), y - 15 * math.sin(a)), (x + 9 * math.cos(a - 0.5), y - 9 * math.sin(a - 0.5))], ["#3f7a44", "#2f5a34", "#5a9a50"][i % 3])
    for i in range(17):
        a = r.uniform(0.1, 3.04); q = 40 * math.sqrt(r.random()); x, y, w = 50 + q * math.cos(a), 58 - q * math.sin(a) * 1.1, r.uniform(6.5, 11); c = pal[int(r.integers(3))]; [b.oval(x + w * 0.52 * math.cos(t), y + w * 0.52 * math.sin(t), w * 0.52, w * 0.52, tuple(rgb(c) * r.uniform(0.85, 1.05))) for t in np.arange(5) * 1.257]; b.oval(x, y, w * 0.30, w * 0.30, "#f2c83a" if i % 2 else "#3a1a2a")


@rk.picture("foot")
def _p_foot(b, r):
    """One bare foot, wet."""
    b.oval(50, 66, 15, 26, "#ffffff").oval(46, 40, 18, 17, "#ffffff"); [b.oval(x, y, q, q * 1.2, "#ffffff") for x, y, q in ((31, 17, 7.6), (43, 12, 5.4), (53, 13, 4.8), (62, 17, 4.4), (69, 24, 4.0))]


@rk.picture("palmprint")
def _p_palmprint(b, r):
    b.oval(50, 64, 20, 22, "#ffffff"); [b.line([(50 + (i - 1.5) * 9.5, 52), (50 + (i - 1.5) * 13, 20 + abs(i - 1.4) * 5)], "#ffffff", 8.4) for i in range(4)]; b.line([(66, 66), (84, 48)], "#ffffff", 8.4); [b.line([(34 + i * 10, 70), (34 + i * 10, 88 + 8 * (i % 2))], "#ffffff", 2.4) for i in range(4)]


@rk.picture("papers")
def _p_papers(b, r):
    for i in range(17):
        x, y, a = r.uniform(16, 84), r.uniform(16, 84), r.uniform(0, 3.14); c, s_ = math.cos(a), math.sin(a); q = lambda u, v: (x + u * c - v * s_, y + u * s_ + v * c); t = r.uniform(0.8, 1.0)                # noqa: E731
        b.poly([q(-7.4, -9.6), q(7.4, -9.6), q(7.4, 9.6), q(-7.4, 9.6)], (t, t * 0.97, t * 0.88)); [b.line([q(-5, -6 + k * 3.4), q(5 - 3 * (k % 2), -6 + k * 3.4)], "#8a90a0", 0.7) for k in range(4)]


@rk.picture("mesh")
def _p_mesh(b, r):
    """Chain wire for the pharmacy cage; holes are holes."""
    for i in range(-9, 10):
        a, e = max(0, i * 10), min(100, 100 + i * 10); b.line([(a, a - i * 10), (e, e - i * 10)], "#aab4b0", 1.7).line([(a, 100 - a + i * 10), (e, 100 - e + i * 10)], "#8a9490", 1.7)


@rk.picture("shadow")
def _p_shadow(b, r):
    """Somebody standing very still behind a sheet. There is nobody behind the sheet."""
    c = "#4a4038"; b.oval(50, 17, 10, 12, c).poly([(45, 26), (55, 26), (58, 32), (74, 37), (78, 62), (72, 63), (68, 46), (66, 99), (34, 99), (32, 46), (28, 63), (22, 62), (26, 37), (42, 32)], c)


PROPS = {"washer": (0, 0, 2, 2), "toolboard": (2, 0, 2, 2), "cabinet": (4, 0, 2, 2), "folders": (6, 0, 2, 2),
         "linen:0": (0, 2, 1, 2), "steeldoor": (1, 2, 1, 2), "linen:1": (2, 2, 1, 2), "vend": (3, 2, 1, 2), "bottles": (4, 2, 2, 1), "pianokeys": (4, 3, 2, 1), "rug": (6, 2, 2, 2),
         "eyechart": (0, 4, 1, 1), "toothposter": (1, 4, 1, 1), "poppyposter": (2, 4, 1, 1), "moonposter": (3, 4, 1, 1), "chart": (4, 4, 1, 1), "clock": (5, 4, 1, 1), "gauges": (6, 4, 1, 1), "radiator": (7, 4, 1, 1),
         "drawerwood": (0, 5, 1, 1), "stove": (1, 5, 1, 1), "oven": (2, 5, 1, 1), "phone": (3, 5, 1, 1), "crumple": (4, 5, 2, 2), "chairprint:0": (6, 5, 1, 1), "chairprint:1": (7, 5, 1, 1),
         "cat": (0, 6, 1, 1), "bones": (1, 6, 1, 1), "handposter": (2, 6, 1, 1), "sea": (3, 6, 1, 1), "tv": (6, 6, 1, 1), "paper": (7, 6, 1, 1), "books": (0, 7, 1, 1), "case": (1, 7, 1, 1), "eyeposter": (2, 7, 1, 1), "chairprint:2": (3, 7, 1, 1), "kick": (4, 7, 1, 1), "amphead": (5, 7, 2, 1), "chalk": (7, 7, 1, 1)}
FILMS = ["film:%d" % i for i in range(8)]
SCREEN = {**{f: ((i % 4) * 2, (i // 4) * 2, 2, 2) for i, f in enumerate(FILMS)}, "nightwin": (0, 4, 2, 4), "calls": (2, 4, 4, 2), "wave": (2, 6, 2, 2), "moonshow": (4, 6, 2, 2), "fire": (6, 4, 2, 2), "static:0": (6, 6, 2, 2)}
DECAL = {"crack:0": (0, 0, 2, 2), "damp": (2, 0, 2, 2), "lath:0": (4, 0, 2, 2), "shards": (6, 0, 2, 2), "bouquet:0": (0, 2, 2, 2), "bouquet:1": (2, 2, 2, 2), "bouquet:2": (4, 2, 2, 2), "papers": (6, 2, 2, 2), "mesh": (0, 4, 2, 2), "shadow": (2, 4, 2, 2), "soot": (4, 4, 2, 2), "lath:1": (6, 4, 2, 2),
         "foot": (0, 6, 1, 1), "palmprint": (1, 6, 1, 1), "splat:0": (2, 6, 1, 1), "splat:1": (3, 6, 1, 1), "eyemark": (4, 6, 1, 1), "crown": (5, 6, 1, 1), "catmark": (6, 6, 1, 1), "skull": (7, 6, 1, 1), "crack:1": (0, 7, 1, 1), "cards": (1, 7, 1, 1), "tapex": (2, 7, 1, 1), "splat:2": (3, 7, 1, 1)}


def materials(k):
    m = k.material; k.tri_budget = 146000; k.cover = "00-chapel"; k.plain_v = True
    m("tilewall", "rk_tilewall", 5.0, 1024, dict(tile="#e6eeec", band="#1f5a66", paint="#c6d6d4", seed=33)); m("gloss", "gs_gloss", 5.0, 1024, dict(seed=5)); m("ward", "gs_ward", 5.0, 1024, dict(seed=8)); m("chapel", "gs_chapel", 5.0, 1024, dict(seed=2)); m("glass", "gs_glass", 1.0, 1024, {}, unshaded=True); k.unlit.add("glass")
    m("brick", "rk_brick", 2.5, 512, dict(seed=9)); m("plaster", "rk_plaster", 2.5, 512, dict(seed=14, lath=0.03)); m("concrete", "rk_concrete", 2.5, 512, dict(seed=16)); m("tiles", "rk_tiles", 2.5, 512, dict(a="#dfe6e2", b="#2c5a62", seed=3)); m("lino", "rk_checker", 2.5, 512, dict(a="#cfd2bc", b="#3f5a4c", seed=17)); m("boards", "rk_boards", 2.5, 512, dict(seed=12))
    m("acoustic", "gs_acoustic", 2.5, 512, {}); m("padded", "gs_padded", 2.5, 512, {}); m("terrazzo", "gs_terrazzo", 2.5, 512, {}); m("drawers", "gs_drawers", 2.5, 512, {}); k.rough["terrazzo"] = 0.10; k.rough["tiles"] = 0.24; k.rough["lino"] = 0.17; k.rough["drawers"] = 0.40
    m("trim", "rk_trim", 1.0, 1024, dict(seed=2)); k.bands = rk.trim_bands()
    m("props", "rk_atlas", 1.0, 1024, dict(layout={q: list(v) for q, v in PROPS.items()}, seed=3)); k.cells_ = rk.atlas_cells(PROPS)
    m("screen", "rk_atlas", 1.0, 1024, dict(layout={q: list(v) for q, v in SCREEN.items()}, seed=5), unshaded=True); k.screens = rk.atlas_cells(SCREEN); k.unlit.add("screen")
    m("decal", "rk_atlas", 1.0, 1024, dict(layout={q: list(v) for q, v in DECAL.items()}, alpha=True, back=[0.5, 0.5, 0.5], seed=6), transparency="cutout", alpha_cutoff=0.5); k.decals = rk.atlas_cells(DECAL)
    m("plain", None, tint=(1, 1, 1, 1)); m("cloth", None, tint=(1, 1, 1, 1), cull="off", transparency="cutout", alpha_cutoff=0.5); m("glow", None, unshaded=True, cull="off", transparency="cutout", alpha_cutoff=0.5); m("beam", None, unshaded=True, cull="off", transparency="blend")


# =============================================================================================== small tools
DONE, LOOT, CARE = set(), [], []
HOLE = [(LIFT[0], LIFT[1], 0.95, 0.95, GROUND), (LIFT[0], LIFT[1], 0.95, 0.95, UPPER), (DUMB[0], DUMB[1], 0.9, 0.9, UPPER), (CHUTE[0], CHUTE[1], 1.0, 1.0, UPPER)]
WHITE, STEEL, CREAM = (1.0, 1.0, 0.98), (1.1, 1.15, 1.2), (1.0, 0.95, 0.82)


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
            left -= {(i + p, j + q) for p in range(w) for q in range(d)}; c = k.cell; x, z = k.gx + (i + w / 2) * c, k.gz + (j + d / 2) * c; e = 0.0 if w == d == 1 and abs(x - CX) < 11.2 and abs(z - CZ) < 11.2 else 0.4      # the corners of the chapel: the round wall runs right past them
            s.box_collider((x, y + 2.0, z), (w * c + e, 4.96, d * c + e), name="masonry fill")


def lit(*keys):
    DONE.update(keys)


def work(c, q):
    """The same lamp, q of the way to plain white: the room keeps its color, a gun on the table keeps its own."""
    c = rgb(c); w = c * (1 - q) + np.array([1.0, 0.97, 0.92]) * q; lum = np.array([0.30, 0.55, 0.15]); return w * (0.35 + 0.65 * (c @ lum) / (w @ lum))


def goods(k, x, y, z):
    """A gun lies here: (x, z) in the current coordinates, y above the floor."""
    LOOT.append(tuple(float(v) for v in k._pt((x, y + (k.floor_y if k.M is None else 0.0), z))))


def drumbox(k, c, r, h, name):
    """A round solid thing from four crossed boxes (an octagon)."""
    for a in (0, 45, 90, 135):
        with k.here(c[0], c[2], yaw=a, y=c[1] if k.M is not None else k.floor_y + c[1]):
            k.block((0, 0, 0), (2 * r * 0.98, h, 2 * r * 0.40), name)


def care(k, x, z):
    CARE.append((float(x), float(k.floor_y), float(z)))


def tube_lamp(k, x, z, yaw, color, p=9.0, reach=10.0, y=4.18, L=1.5, half=78.0, halo=1.0):
    """A strip light under the ceiling: tin tray, two glowing tubes, a soft skirt of light."""
    with k.here(x, z, yaw=yaw):
        k.bx("white", 0.34, 0.09, L + 0.10, 0, y + 0.06, 0, WHITE); core = np.minimum(rgb(color) * 0.5 + 0.6, 1.1); [k.glow(rod((e * 0.085, y + 0.02, -L / 2), (e * 0.085, y + 0.02, L / 2), 0.026), core) for e in (-1, 1)]; [k.T("black", rod((0, y + 0.14, e * L * 0.35), (0, 4.5, e * L * 0.35), 0.010)) for e in (-1, 1)]
        if halo:
            k.halo((0, y - 0.04, 0), halo, color, 0.18, (0, 0, 1))
        k.lamp((0, y - 0.10, 0), color, p, reach, (0, 0, 0), half); k.lamp((0, y - 0.22, 0), color, p * 0.10, reach * 0.8)


def globe(k, p, color, power=7.0, reach=9.0, r=0.17, top=4.5):
    """A milk glass ball on a brass rod: the lamps of the ward."""
    p = np.asarray(p, float); k.T("brass", rod((p[0], top, p[2]), p + [0, r, 0], 0.014)); k.T("brass", mf.cylinder(r * 0.5, 0.05, 8).move(p[0], p[1] + r * 0.82, p[2])); k.glow(mf.sphere(r, 9, 6).move(*p), np.minimum(rgb(color) * 0.75 + 0.30, 1.2)); k.halo(p, 0.85, color, 0.24); k.lamp(p - [0, 0.1, 0], color, power, reach)


def surgeon_lamp(k, p, r, color, top, power=0.0, reach=9.0, n=5, tilt=0.0, tint=WHITE, dead=()):
    """The round lamp over a table: a dish with glowing eyes. p: middle of the dish; it hangs from `top` above the floor."""
    p = np.asarray(p, float); k.T("white", mf.lathe([(r, 0.0), (r * 0.98, 0.16 * r + 0.06), (r * 0.55, 0.34 * r + 0.06), (0.06, 0.40 * r + 0.08)], 18, cap_ends=False).rotate(x=tilt).move(*p), tint); k.P(mf.disc(r * 0.97, 18).flip().rotate(x=tilt).move(p[0], p[1] + 0.03, p[2]), (0.30, 0.34, 0.38)); k.T("steel", rod(p + [0, 0.3 * r, 0], (p[0], top, p[2]), 0.05), STEEL)
    for i in range(n + 1):
        a = i * 2 * math.pi / n; q = np.array([0.62 * r * math.cos(a), -0.012, 0.62 * r * math.sin(a)]) if i < n else np.array([0, -0.012, 0]); w = r * (0.24 if i < n else 0.26); d = mf.disc(w, 10).flip().move(*q).rotate(x=tilt).move(*p); k.glow(d, (color if i not in dead else "#1a2026"), 1.1 if i not in dead else 1.0); k.T("steel", mf.torus(w, 0.018 + 0.02 * w, 10, 3).move(*q).rotate(x=tilt).move(*p), STEEL)
    k.halo(p - [0, 0.12, 0], r * 1.5, color, 0.20, (0, 1, 0.01))
    if power:
        k.lamp(p - [0, 0.25, 0], color, power, reach, p - [0, 3.0, 0], 62.0); k.lamp(p - [0, 0.4, 0], color, power * 0.10, reach * 0.8)


def cot(k, sheet_=(0.94, 0.95, 0.92), blanket=(0.60, 0.72, 0.80), l=2.0, w=0.92, solid=True, lump=False, tint=WHITE, rail=True, chart=True):
    """A hospital bed: iron ends, thin mattress, wheels. Head at -z."""
    for z, h in ((-l / 2, 1.08), (l / 2, 0.82)):
        for x in (-w / 2, w / 2):
            k.T("white", rod((x, 0.06, z), (x, h, z), 0.024), tint); k.T("black", mf.cylinder(0.055, 0.03, 7).rotate(z=90).move(x + 0.015, 0.055, z))
        k.T("white", rod((-w / 2, h, z), (w / 2, h, z), 0.026), tint); k.T("white", rod((-w / 2, h - 0.30, z), (w / 2, h - 0.30, z), 0.016), tint); [k.T("white", rod((x * w, 0.45, z), (x * w, h, z), 0.013), tint) for x in (-0.25, 0.0, 0.25)]
    k.bx("steel", w, 0.07, l, 0, 0.36, 0, STEEL); k.P(mf.box(w - 0.02, 0.15, l - 0.08).move(0, 0.43, 0), np.asarray(sheet_) * 0.92); k.pillow(0, 0.56, -l / 2 + 0.26, w=0.62, d=0.38)
    if blanket is not None:
        k.P(mf.box(w + 0.05, 0.07 if not lump else 0.10, l * 0.62).move(0, 0.55, l * 0.15), blanket); k.P(mf.box(w + 0.055, 0.075, 0.20).move(0, 0.553, -l * 0.16), sheet_); [k.P(mf.box(0.03, 0.24, l * 0.60).move(e * (w / 2 + 0.03), 0.36, l * 0.15), np.asarray(blanket) * 0.8) for e in (-1, 1)]
        if lump:
            k.P(mf.sphere(0.5, 10, 5).scale(0.56, 0.44, 1.35).move(0, 0.58, 0.18), blanket)
    if chart:
        k.card("chart", (0, 0.62, l / 2 + 0.03), (0, 0, 1), 0.26, 0.33)
    if solid:
        k.block((0, 0.35, 0), (w + 0.06, 0.70, l + 0.06), "metal bed")


def drip(k, x, z, color="#6affc0", h=1.9, bags=2, hang=None, y=0.0, power=0.0):
    """A drip stand; its bottles glow."""
    with k.here(x, z, y=y, yaw=(x * 97 + z * 41) % 360):
        [k.T("steel", rod((0, 0.10, 0), (0.24 * math.cos(a), 0.03, 0.24 * math.sin(a)), 0.012), STEEL) for a in (0.3, 2.4, 4.5)]; k.T("steel", rod((0, 0.08, 0), (0, h, 0), 0.014), STEEL)
        for i in range(bags):
            e = (-1, 1)[i] if bags > 1 else 1; k.T("steel", rod((0, h, 0), (e * 0.15, h - 0.04, 0), 0.010), STEEL); q = np.array([e * 0.15, h - 0.34, 0]); m = mf.lathe([(0.02, 0.0), (0.060, 0.05), (0.066, 0.22), (0.03, 0.27)], 7); m.C[:, :3] = np.where((m.P[:, 1] < 0.17)[:, None], rgb(color) * 1.05, rgb(color) * 0.35 + 0.25); k.B("glow", m.move(*q)); k.halo(q + [0, 0.12, 0], 0.30, color, 0.24); k.P(mf.tube([tuple(q), (q[0] * 0.8, q[1] - 0.45, 0.05), (0.05, 0.75, 0.10)], 0.007, 3, False), np.asarray(rgb(color)) * 0.6 + 0.3)
        if power:
            k.lamp((0, h - 0.2, 0), color, power, 4.5)


def wheelchair(k, seat=(0.16, 0.30, 0.34), fold=1.0, tint=STEEL):
    """Faces +z."""
    w = 0.52 * fold
    for e in (-1, 1):
        x = e * w / 2; k.T("black", mf.torus(0.30, 0.020, 14, 4).rotate(z=90).move(x + e * 0.05, 0.31, -0.10), (1.5, 1.5, 1.6)); [k.T("steel", rod((x + e * 0.05, 0.31 - 0.29 * math.sin(a), -0.10 - 0.29 * math.cos(a)), (x + e * 0.05, 0.31 + 0.29 * math.sin(a), -0.10 + 0.29 * math.cos(a)), 0.006), tint) for a in (0.2, 1.25, 2.3)]
        k.T("steel", rod((x, 0.48, -0.26), (x, 0.96, -0.34), 0.015), tint); k.T("steel", rod((x, 0.96, -0.34), (x, 0.96, -0.46), 0.017), tint); k.T("steel", rod((x, 0.70, -0.30), (x, 0.70, 0.20), 0.015), tint); k.T("steel", rod((x, 0.70, 0.20), (x, 0.14, 0.42), 0.013), tint); k.bx("steel", 0.15 * fold + 0.02, 0.02, 0.16, x - e * 0.09 * fold, 0.13, 0.46, tint); k.T("black", mf.torus(0.06, 0.018, 8, 3).rotate(z=90).move(x, 0.08, 0.28))
    k.bx("leather", w, 0.05, 0.44, 0, 0.46, -0.04, seat); k.bx("leather", w, 0.42, 0.04, 0, 0.52, -0.29, seat, rx=-9)


def trolley(k, w=0.75, d=0.45, h=0.86, solid=True, dress=1):
    """A steel instrument trolley on wheels."""
    for x in (-w / 2, w / 2):
        for z in (-d / 2, d / 2):
            k.T("steel", rod((x, 0.05, z), (x, h + 0.04, z), 0.014), STEEL)
    k.bx("steel", w, 0.03, d, 0, h, 0, STEEL); k.bx("steel", w, 0.03, d, 0, 0.30, 0, STEEL)
    if dress:
        k.P(mf.box(w * 0.7, 0.012, d * 0.8).move(-0.05, h + 0.03, 0), (0.62, 0.86, 0.80)); [k.T("steel", rod((-0.25 + 0.09 * i, h + 0.055, -0.12), (-0.22 + 0.09 * i, h + 0.055, 0.12 - 0.03 * (i % 3)), 0.010), (1.5, 1.6, 1.6)) for i in range(5)]; k.P(mf.lathe([(0.05, 0.0), (0.11, 0.06), (0.10, 0.06)], 8).move(w * 0.33, h + 0.03, 0), (0.86, 0.90, 0.92)); k.P(mf.box(0.30, 0.16, 0.24).move(0.1, 0.33, 0), (0.80, 0.84, 0.82))
    if solid:
        k.block((0, h / 2, 0), (w, h, d), "metal trolley")


def gurney(k, sheet_=(0.90, 0.94, 0.94), solid=True, lump=False):
    for x in (-0.28, 0.28):
        for z in (-0.72, 0.72):
            k.T("black", mf.torus(0.075, 0.022, 8, 3).rotate(z=90).move(x, 0.095, z)); k.T("steel", rod((x, 0.15, z), (x * 0.9, 0.74, -z * 0.55), 0.016), STEEL)
    k.bx("steel", 0.66, 0.05, 1.95, 0, 0.74, 0, STEEL); k.P(mf.box(0.62, 0.10, 1.88).move(0, 0.79, 0), sheet_); k.pillow(0, 0.86, -0.74, w=0.5, d=0.32); [k.T("steel", rod((e * 0.37, 1.02, -0.55), (e * 0.37, 1.02, 0.45), 0.014), STEEL) for e in (-1, 1)]; [k.T("steel", rod((e * 0.37, 0.76, z), (e * 0.37, 1.02, z), 0.011), STEEL) for e in (-1, 1) for z in (-0.55, 0.45)]; [k.P(mf.box(0.02, 0.34, 1.7).move(e * 0.33, 0.50, 0), np.asarray(sheet_) * 0.82) for e in (-1, 1)]
    if solid:
        k.block((0, 0.5, 0), (0.74, 1.0, 1.95), "metal gurney")


def cabinet(k, w=0.95, h=1.95, d=0.42, cell="cabinet", tint=WHITE, solid=True, glow=None):
    """A white tin cabinet with a glass front full of jars."""
    k.bx("white", w, h, d, 0, 0.10, 0, tint); k.card(cell, (0, 0.10 + h / 2, d / 2), (0, 0, 1), w - 0.05, h - 0.06, off=0.008); [k.T("steel", rod((x, 0, z), (x, 0.12, z), 0.02), STEEL) for x in (-w / 2 + 0.06, w / 2 - 0.06) for z in (-d / 2 + 0.06, d / 2 - 0.06)]
    if glow:
        k.lamp((0, h * 0.7, d / 2 + 0.35), glow, 2.2, 4.0)
    if solid:
        k.block((0, (h + 0.1) / 2, 0), (w, h + 0.1, d), "metal cabinet")


def figure(k, pose="stand", skin=(0.86, 0.84, 0.80), coat=None, mask=None, cap=None, hands=((-0.24, 1.05, 0.34), (0.24, 1.05, 0.34)), turn=0.0, tilt=0.0):
    """A shop-window dummy without a face, facing +z. Nobody lives in it."""
    sit = pose == "sit"; hip = 0.50 if sit else 0.92; c = np.asarray(skin); P_ = lambda m, t=c: k.P(m, t)                                                       # noqa: E731
    body = np.asarray(coat) if coat is not None else c
    P_(mf.lathe([(0.15, 0.0), (0.17, 0.05), (0.125, 0.24), (0.17, 0.44), (0.15, 0.52), (0.05, 0.57), (0.045, 0.66)], 9).scale(1.12, 1.0, 0.72).move(0, hip, 0), body); hd = mf.sphere(0.115, 9, 7).scale(0.86, 1.22, 1.0).rotate(x=tilt, y=turn).move(0, hip + 0.77, 0.02); P_(hd)
    if mask is not None:
        P_(mf.sphere(0.118, 9, 5).scale(0.90, 0.62, 1.0).rotate(x=tilt, y=turn).move(0, hip + 0.715, 0.035), mask)
    if cap is not None:
        P_(mf.sphere(0.124, 9, 5).scale(0.95, 0.80, 1.04).rotate(x=tilt, y=turn).move(0, hip + 0.845, 0.0), cap)
    if coat is not None and not sit:
        P_(mf.lathe([(0.25, 0.0), (0.20, 0.30), (0.165, 0.55)], 9, cap_ends=False).scale(1.1, 1, 0.8).move(0, hip - 0.50, 0), body * 0.92)
    for i, e in enumerate((-1, 1)):
        sh = np.array([e * 0.20, hip + 0.47, 0.0]); h = np.array(hands[i], float) + ([0, -0.42, 0] if sit else [0, 0, 0]); m = (sh + h) / 2 + np.array([e * 0.07, -0.10, -0.05]); P_(rod(sh, m, 0.048), body); P_(rod(m, h, 0.038), body); P_(mf.sphere(0.052, 6, 4).move(*h))
        q = np.array([e * 0.095, hip + 0.02, 0.0])
        if sit:
            kn = q + [0, 0.0, 0.42]; P_(rod(q, kn, 0.070), body * 0.95); P_(rod(kn, (kn[0], 0.05, kn[2] + 0.04), 0.050)); P_(mf.box(0.09, 0.07, 0.24).move(kn[0], 0, kn[2] + 0.10), (0.16, 0.16, 0.18))
        else:
            P_(rod(q, (q[0], 0.06, 0.0), 0.060)); P_(mf.box(0.09, 0.07, 0.25).move(q[0], 0, 0.06), (0.16, 0.16, 0.18))


def hand(k, L=0.42, tint=(0.80, 0.56, 0.36), point=True, strip="wood"):
    """A wooden hand on a wrist, palm down, pointing to +z; origin at the wrist."""
    put = (lambda m, q: k.P(m, np.asarray(q) * 0.62)) if strip is None else (lambda m, q: k.T(strip, m, q))      # None: rubber
    t = np.asarray(tint); u = L / 0.42; T_ = lambda a, b, q: put(rod(np.asarray(a) * u, np.asarray(b) * u, q * u), t * 1.5); put(mf.sphere(0.5, 8, 5).scale(0.17 * u, 0.075 * u, 0.20 * u).move(0, 0, 0.12 * u), t * 1.6); put(mf.cylinder(0.050 * u, 0.12 * u, 8).rotate(x=90).move(0, 0, -0.08 * u), t * 1.3); k.T("brass", mf.torus(0.052 * u, 0.010 * u, 8, 3).rotate(x=90).move(0, 0, -0.03 * u))      # noqa: E731
    for i in range(4):
        x = -0.060 + 0.040 * i
        if i == 0 or not point:
            T_((x, 0, 0.19), (x * 1.15, 0.01, 0.30), 0.019); T_((x * 1.15, 0.01, 0.31), (x * 1.2, 0.0, 0.42), 0.016)
        else:
            T_((x, 0, 0.19), (x, -0.01, 0.26), 0.020); T_((x, -0.02, 0.26), (x, -0.08, 0.24), 0.018); T_((x, -0.08, 0.24), (x, -0.08, 0.17), 0.016)
    T_((-0.07, -0.01, 0.07), (-0.13, -0.03, 0.17), 0.020); T_((-0.13, -0.03, 0.17), (-0.13, -0.03, 0.24), 0.017)


def steps(k, pts, tint=(0.30, 0.40, 0.46), size=0.27, n=(0, 1, 0), gap=0.46, wide=0.11, stop=None):
    """Bare footprints along a path; left and right."""
    n = np.asarray(n, float); pts = [np.asarray(p, float) for p in pts]; side = 1; rest = 0.0
    for a, b in zip(pts[:-1], pts[1:]):
        L = float(np.linalg.norm(b - a)); d = (b - a) / L; r = np.cross(n, d); q = rest
        while q < L:
            uv = k.decals["foot"]; uv = uv if side > 0 else (uv[2], uv[1], uv[0], uv[3]); k.quad("decal", a + d * q + r * side * wide, n, size * 0.92, size, tuple(d), uv, tint, off=0.016); side = -side; q += gap
        rest = q - L


def bunch(k, x, z, w=0.7, cell="bouquet:0", y=0.0, yaw=0.0, tint=1.0):
    """Flowers: three crossed cards, seen from both sides."""
    with k.here(x, z, y=y, yaw=yaw):
        for a in (0.0, 60.0, 120.0):
            n = np.array([math.sin(math.radians(a)), 0, math.cos(math.radians(a))]); k.quad("decal", (0, w / 2, 0), n, w, w, (0, 1, 0), k.decals[cell], np.ones(3) * tint); k.quad("decal", (0, w / 2, 0), -n, w, w, (0, 1, 0), k.decals[cell], np.ones(3) * tint)


def curtain(k, x, z, yaw, w, color, h=1.95, rail=2.15, folds=4, gather=0.0, shadow=False, up=True, solid=False):
    """A curtain on a steel rail, 2.15 m high; solid enough to hide behind, not to stop anything."""
    with k.here(x, z, yaw=yaw):
        k.T("steel", rod((-w / 2 - 0.05, rail, 0), (w / 2 + 0.05, rail, 0), 0.016), STEEL)
        if up:
            [k.T("steel", rod((e * w * 0.42, rail, 0), (e * w * 0.42, 4.5, 0), 0.008), STEEL) for e in (-1, 1)]
        k.drape((0, rail - 0.03, 0), (1, 0, 0), (0, 0, 1), w, h, color, folds, gather)
        if solid:
            k.block((0, rail - h / 2, 0), (w, h, 0.10), "cloth curtain")
        if shadow:
            k.quad("decal", (0, rail - 0.03 - h * 0.52, 0.075), (0, 0, 1), h * 0.86, h * 0.92, (0, 1, 0), k.decals["shadow"], np.asarray(rgb(color)) * 1.1); k.quad("decal", (0, rail - 0.03 - h * 0.52, -0.075), (0, 0, -1), h * 0.86, h * 0.92, (0, 1, 0), k.decals["shadow"], np.asarray(rgb(color)) * 1.1)


def pipe(k, pts, r=0.09, tint=(1.0, 0.72, 0.52), seg=6, name="steel"):
    k.T(name, mf.tube([tuple(p) for p in pts], r, seg, False), tint)


def handwheel(k, p, n, r=0.20, tint=(1.0, 0.16, 0.10)):
    M = frame(np.asarray(p, float), unit(np.asarray(n, float)), (0, 1, 0) if abs(n[1]) < 0.9 else (0, 0, 1)); put = lambda m: m.rotate(x=90).transform(M)       # noqa: E731
    k.T("white", put(mf.torus(r, 0.022, 10, 3)), tint); [k.T("white", put(rod((-r * math.cos(a), 0, -r * math.sin(a)), (r * math.cos(a), 0, r * math.sin(a)), 0.014)), tint) for a in (0.0, 1.57)]; k.T("steel", put(rod((0, -0.14, 0), (0, 0.03, 0), 0.022)))


def steam(k, p0, p1, r0=0.08, r1=0.55, a=0.20, color="#e8eef0"):
    k.light_beam(p0, p1, r0, r1, color, a, 0.0, 2)


def poster(k, cell, x, y, z, n, w=0.8, h=None, spin=None, tint=(1, 1, 1)):
    k.card(cell, (x, y, z), n, w, h or w, off=0.016, spin=((x * 7 + z * 3) % 7) - 3 if spin is None else spin, tint=tint)


def patch(k, center, yaw, w, d, color, a=0.20, soft=0.45, y=0.022):
    """A soft pool of colored light on the floor (drawn, so it also shows where the light's own vertices are far apart)."""
    n = 14; t = np.arange(n) * 2 * np.pi / n; c, s_ = math.cos(math.radians(yaw)), math.sin(math.radians(yaw)); ring = lambda q: np.stack([center[0] + q * (w / 2 * np.cos(t) * c + d / 2 * np.sin(t) * s_), 0 * t + y, center[1] + q * (-w / 2 * np.cos(t) * s_ + d / 2 * np.sin(t) * c)], 1)      # noqa: E731
    P_ = np.concatenate([[[center[0], y, center[1]]], ring(soft), ring(1.0)]); I_ = [(0, 1 + (q + 1) % n, 1 + q) for q in range(n)] + [v for q in range(n) for v in ((1 + q, 1 + (q + 1) % n, 1 + n + (q + 1) % n), (1 + q, 1 + n + (q + 1) % n, 1 + n + q))]
    m = mf.Mesh(P_ + [0, k.floor_y if k.M is None else 0.0, 0], np.array(I_), None, np.zeros((len(P_), 2))); m.C[:, :3] = rgb(color); m.C[:, 3] = np.concatenate([[a], np.full(n, a * 0.75), np.zeros(n)]); k.beams.append(k._in(m))


def into(cell, u, v):
    """0..1 both ways -> UV inside one picture of an atlas."""
    u0, v0, u1, v1 = cell; return np.stack([u0 + (u1 - u0) * np.clip(u, 0.01, 0.99), v0 + (v1 - v0) * np.clip(v, 0.01, 0.99)], 1)


def sheet(k, x, z, yaw, w, d, lay, color, seed, gather=0.5, n=10, m=5, puff=0.075, up=0.02):
    """A sheet thrown down. lay(x, z) -> the points it lies on; sharp folds run along d, drawn together at the -d end like cloth that was
    grabbed there; dark in the valleys, light on the backs, flat at the hem. Nothing collides with it."""
    g = np.random.default_rng(seed); U, V = np.meshgrid(np.linspace(-0.5, 0.5, n + 1), np.linspace(-0.5, 0.5, m + 1), indexing="ij"); I_, J_ = np.meshgrid(np.arange(n + 1), np.arange(m + 1), indexing="ij"); wide = 1 - gather * (0.5 - V) ** 1.3
    a = w * U * wide + 0.10 * w * np.sin(3.1 * V + g.uniform(0, 6.28)) + g.uniform(-0.015, 0.015, U.shape) * w; b_ = d * V + 0.10 * d * np.sin(4.0 * U + g.uniform(0, 6.28)) + g.uniform(-0.02, 0.02, U.shape) * d; c, s_ = math.cos(math.radians(yaw)), math.sin(math.radians(yaw)); P_ = np.stack(lay(x + a * c + b_ * s_, z - a * s_ + b_ * c), 2)
    back = (I_ % 2) * g.uniform(0.55, 1.15, U.shape); hem = np.where((J_ == 0) | (J_ == m), 0.55, 1.0) * np.where((I_ == 0) | (I_ == n), 0.15, 1.0); low = 0.35 + 0.65 * np.clip((P_[..., 1] - k.floor_y * (k.M is None)) / 0.30, 0, 1); P_[..., 1] += low * (up + puff * back * hem * (1.45 - 0.6 * wide)); C_ = rgb(color) * (0.70 + 0.44 * np.minimum(back, 1.0) + 0.05 * g.uniform(-1, 1, U.shape))[..., None]
    at = I_ * (m + 1) + J_; q = [at[:-1, :-1], at[:-1, 1:], at[1:, 1:], at[1:, :-1]]; T_ = np.concatenate([np.stack([q[0], q[1], q[2]], -1).reshape(-1, 3), np.stack([q[0], q[2], q[3]], -1).reshape(-1, 3)]); e = mf.Mesh(P_.reshape(-1, 3), T_, None, into(k.cells_["crumple"], (U + 0.5).ravel(), (V + 0.5).ravel())); e = e if e.N[:, 1].mean() > 0 else e.flip(); e.C[:, :3] = C_.reshape(-1, 3); k.B("props", e)


def rag(k, m, tint):
    """A bundle of cloth: the crumpled picture seen from above."""
    lo, hi = m.P.min(0), m.P.max(0); k.B("props", mf.Mesh(m.P, m.I, m.N, into(k.cells_["crumple"], 0.1 + 0.55 * (m.P[:, 0] - lo[0]) / (hi[0] - lo[0]), 0.2 + 0.55 * (m.P[:, 2] - lo[2]) / (hi[2] - lo[2]))), tint)


def heap(k, mat, height, x0, x1, z0, z1, step=0.62, tint=(1, 1, 1), name="gravel heap", keep=None, cell=None):
    """A solid pile from a height function (meters above the floor, 0 and less is nothing)."""
    nx, nz = int(math.ceil((x1 - x0) / step)), int(math.ceil((z1 - z0) / step)); X, Z = np.meshgrid(np.linspace(x0, x1, nx + 1), np.linspace(z0, z1, nz + 1), indexing="ij"); H = height(X, Z); P_ = np.stack([X, np.maximum(H, -0.05), Z], 2).reshape(-1, 3); at = lambda i, j: i * (nz + 1) + j; I_ = []      # noqa: E731
    for i in range(nx):
        for j in range(nz):
            q = [at(i, j), at(i, j + 1), at(i + 1, j + 1), at(i + 1, j)]
            if P_[q, 1].max() > 0.0:
                I_ += [(q[0], q[1], q[2]), (q[0], q[2], q[3])] if abs(P_[q[0], 1] - P_[q[2], 1]) < abs(P_[q[1], 1] - P_[q[3], 1]) else [(q[0], q[1], q[3]), (q[1], q[2], q[3])]
    m = mf.Mesh(P_, np.array(I_), None, P_[:, [0, 2]]); m = m if m.N[:, 1].mean() > 0 else m.flip(); T = m.P[m.I]; n = np.abs(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])) * [1, 0.8, 1]; ax = n.argmax(1)
    ids, inv = np.unique(m.I + ax[:, None] * len(P_), return_inverse=True); v, a = ids % len(P_), ids // len(P_); UV = np.where((a == 0)[:, None], m.P[v][:, [2, 1]], np.where((a == 1)[:, None], m.P[v][:, [0, 2]], m.P[v][:, [0, 1]]))      # seen along its steepest axis, so nothing stretches
    if cell is not None:                                                     # one picture of the atlas laid over the whole heap
        UV = into(k.cells_[cell], (m.P[v][:, 0] - x0) / (x1 - x0), (m.P[v][:, 2] - z0) / (z1 - z0)); mat = "props"
    m = mf.Mesh(m.P[v], inv.reshape(-1, 3), m.N[v], UV); m.C[:, :3] = rgb(tint); k.B(mat, m, None, "mesh"); return m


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
    q, r, c, f, w_ = k.quad, k.round_card, k.sconce, k.picture_frame, k.night_window; k.snap = snap; k.night_window = lambda p, n, *a, **kw: w_(snap(p, n), n, *a, **kw)

    def card(cell, center, normal, *a, **kw):
        p = snap(center, normal); r(cell, p if np.allclose(p, center) else p + unit(np.asarray(normal, float)) * 0.025, normal, *a, **kw)
    k.quad = lambda mat, center, normal, *a, **kw: q(mat, snap(center, normal), normal, *a, **kw); k.round_card = card
    k.sconce = lambda p, n, *a, **kw: c(snap(p, n), n, *a, **kw); k.picture_frame = lambda p, n, *a, **kw: f(snap(p, n), n, *a, **kw)


# =============================================================================================== openings and holes
WING = {**{q: "n" for q in ("theater", "scrub", "instruments", "n0", "a0", "b0", "gallery", "recovery", "lungs", "n1", "a1", "b1")}, **{q: "e" for q in ("xray", "darkroom", "dentist", "e0", "d0", "records", "limbs", "e1", "d1")}, **{q: "s" for q in ("laundry", "kitchen", "boiler", "s0", "c0", "pharmacy", "linen", "s1", "c1")},
        **{q: "w" for q in ("ward", "nurse", "dayroom", "w0", "children", "quiet", "bath", "w1")}, **{q: "c" for q in ("chapel", "ring1", "dome")}, **{q: "p" for q in ("morgue", "crypt", "flowers", "lift")}}
STYLE = dict(n=("steel", (1.15, 1.25, 1.30)), e=("white", (0.62, 0.70, 0.62)), s=("steel", (0.98, 0.78, 0.58)), w=("wood", (1.25, 1.05, 0.86)), c=("white", (0.78, 0.84, 1.02)), p=("steel", (0.90, 1.05, 1.0)))


def seams(k):
    """Two places where the kit's walls leave a slit to the sky: the height of a floor that is not there (stairs, the theater), which
    gets a string course, and the step from a thin inner wall to the thick outer wall, which gets a cable duct."""
    k.on(None); c = k.cell; n = [0, 0]
    for (L, ax, ii, jj), e in list(k.wall_at.items()):
        for sd in (-1, 1):
            i, j = (ii + (sd - 1) // 2, jj) if ax == "x" else (jj, ii + (sd - 1) // 2); key = k.at(L, i, j)
            if key is None or key in ("chapel", "ring1", "dome"):
                continue
            look = STYLE[WING[key]]; line = (k.gx if ax == "x" else k.gz) + ii * c; u0 = (k.gz if ax == "x" else k.gx) + jj * c; face = line + sd * e[2] / 2; y = k.levels[L]

            def bar(a, b, lo, hi, d):
                w = (d, hi - lo, b - a) if ax == "x" else (b - a, hi - lo, d); q = face + sd * (0.045 - d / 2); k.bx(look[0], *w, *((q, lo, (a + b) / 2) if ax == "x" else ((a + b) / 2, lo, q)), look[1])
            if L > 0:                                                        # no floor here: cover its thickness
                run = []
                for s in range(8):
                    u = u0 + c * (s + 0.5) / 8; q = (line + sd * 0.3, u) if ax == "x" else (u, line + sd * 0.3)
                    if (L, key) in k.voids or any(h["level"] == L and h["kind"] == "rect" and abs(q[0] - h["x"]) < h["rx"] and abs(q[1] - h["z"]) < h["rz"] for h in k.holes):
                        run.append(s)
                if run:
                    bar(u0 + c * run[0] / 8, u0 + c * (run[-1] + 1) / 8, y - k.slab - 0.07, y + 0.07, 0.07); n[0] += 1
            for to in (-1, 1):                                               # the wall behind ends here, the wall in front goes on
                i2, j2 = (i, j + to) if ax == "x" else (i + to, j); back = lambda a, b: k.at(L, a - sd, b) if ax == "x" else k.at(L, a, b - sd)                                                    # noqa: E731
                if back(i, j) is None and back(i2, j2) is not None and (k.at(L, i2, j2) == key or {k.at(L, i2, j2), key} == {"morgue", "crypt"}) and (L, ax, ii, jj + to) in k.wall_at:
                    u = u0 + (c if to > 0 else 0.0); a, b = sorted((u + 0.03 * to, u - 0.21 * to)); bar(a, b, y - (k.slab + 0.07 if L > 0 and (L, key) in k.voids else 0.0), y + k.clear, 0.22); n[1] += 1
    print("  seams: %d pieces of string course, %d ducts" % tuple(n))


# doors whose jamb stands behind the face of a thick wall that meets them from the north: a finger wide slit to the sky; which end
SLITS = {(GROUND, 3.75, 20.0): 1, (GROUND, -21.25, 5.0): -1, (UPPER, -13.75, 12.5): -1}


def dress(k):
    """Frames, glazing, broken edges."""
    seams(k)
    for o in k.openings:
        L = o["level"]; k.on(L); w = [WING.get(q, "c") for q in (o["a"], o["b"]) if q]; st, tn = STYLE["c" if "c" in w else w[0]]; big = o["w"] > 3
        if o["kind"] == "arch":
            k.arch_trim(o, st, tn)
        elif o["kind"] == "breach":
            if "glass" in o["name"]:                                        # the pane somebody left through
                x, y, z = o["x"], Y[L], o["z"]; g = np.random.default_rng(4)
                for i in range(15):
                    a = i / 15 * 2 * math.pi; q = np.array([x + 1.02 * math.cos(a), y + 1.78 + 1.32 * math.sin(a), z]); d = unit(np.array([x, y + 1.8, z]) - q); t = np.cross(d, [0, 0, 1.0]); L_ = g.uniform(0.12, 0.42); m = mf.Mesh(np.array([q - t * 0.16, q + t * 0.16, q + d * L_ + t * g.uniform(-0.08, 0.08)]), np.array([(0, 1, 2)]), None, np.zeros((3, 2))); m.C[:, :3] = rgb("#9fe0ee"); m.C[:, 3] = 0.42; k.beams.append(m)
                k.decal((x, y, z - 1.0), (0, 1, 0), 1.8, "shards", (0, 0, 1)); k.on(GROUND); k.decal((x, 0, z + 1.2), (0, 1, 0), 2.2, "shards", (0, 0, 1), 40)
            else:
                k.breach_dress(o, 5, decals=("crack:0", "crack:1", "soot") if "s" in w else ("lath:0", "lath:1", "crack:0"))
        elif o["kind"] == "door":
            k.frame(o, st, tn); e = SLITS.get((L, o["x"], o["z"]))
            if e:
                k.bx(st, 0.13, o["h"] + 0.02, 0.19, o["x"] + e * (o["w"] / 2 - 0.05), Y[L], o["z"] + 0.085, tn)
        else:
            k.frame(o, st, tn); k.panes(o, 4 if big else 2, 2 if o["kind"] == "window" else 1, "black" if o["kind"] == "grille" else st, tint=(1.5, 1.4, 1.3) if o["kind"] == "grille" else tn)
    for h in k.holes:
        if h["kind"] == "ragged" and h["dress"]:
            k.on(h["level"]); k.hole_dress(h, rebar=h["level"] == GROUND); k.on(h["level"] - 1); k.rubble((h["x"] + 0.5, Y[h["level"] - 1], h["z"] + 0.4), 5, 0.8, h["seed"], sizes=(0.08, 0.20), mat="concrete")
    for (x, z, rx, rz, L) in HOLE:                                             # steel lips round the square holes
        k.on(L); y = Y[L]
        for e in (-1, 1):
            k.bx("steel", 0.12, 0.035, 2 * rz + 0.24, x + e * (rx + 0.05), y, z, (1.2, 1.0, 0.5)); k.bx("steel", 2 * rx, 0.035, 0.12, x, y, z + e * (rz + 0.05), (1.2, 1.0, 0.5))


# =============================================================================================== stairs, chapel
def clip(poly, a, b, c):
    """The part of a polygon where a x + b y + c >= 0."""
    out = []
    for i, p in enumerate(poly):
        q = poly[(i + 1) % len(poly)]; u, v = a * p[0] + b * p[1] + c, a * q[0] + b * q[1] + c
        if u >= 0:
            out.append(p)
        if (u >= 0) != (v >= 0):
            t = u / (u - v); out.append((p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t))
    return out


def outside(polys, keep_out):
    """Cuts a convex shape (counterclockwise points) out of a list of polygons."""
    for i, p in enumerate(keep_out):
        pass
    done = []; rest = polys
    for i, p in enumerate(keep_out):
        q = keep_out[(i + 1) % len(keep_out)]; a, b = -(q[1] - p[1]), q[0] - p[0]; c = -(a * p[0] + b * p[1]); done += [w for w in (clip(r, -a, -b, -c) for r in rest) if len(w) > 2]; rest = [w for w in (clip(r, a, b, c) for r in rest) if len(w) > 2]
    return done


def ring_pts(x, z, r, n=10):
    return [(x + r * math.cos(i * 2 * math.pi / n), z + r * math.sin(i * 2 * math.pi / n)) for i in range(n)]


def moonlight(k, to, holes=(), inside=None, alpha=None, kinds=None, y=0.02):
    """The colored patches the glass throws on a floor. to(points) -> x, z; alpha(x, z) -> how strong."""
    P_, C_, I_ = [], [], []; base = dict(sky=0.30, rim=0.34, ribbon=0.36, moon=0.60, poppy=0.46, heart=0.30, star=0.55)
    for pts, col, kind in glass_shapes():
        if kinds and kind not in kinds:
            continue
        q = to(np.asarray(pts, float)); m = q.mean(0); q = m + (q - m) * (0.965 if kind != "sky" else 0.985); polys = [[tuple(v) for v in q]]
        if inside is not None:
            for h in inside:
                polys = [w for w in (clip(p, *h) for p in polys) if len(w) > 2]
        for h in holes:
            polys = outside(polys, h) if any(abs(p[0] - h[0][0]) < 9 for r in polys for p in r) else polys
        c = np.asarray(col, float); c = np.clip(c / max(c.max(), 1e-3) * (0.45 + 0.55 * c.max()) * 1.05, 0, 1)
        for p in polys:
            m = np.mean(p, 0); b = len(P_); n = len(p); P_ += [(m[0], y, m[1])] + [(v[0], y, v[1]) for v in p]; aa = [base[kind] * (1.0 if alpha is None else float(alpha(v[0], v[1]))) for v in [m] + p]; C_ += [(*c, v) for v in aa]; I_ += [(b, b + 1 + i, b + 1 + (i + 1) % n) for i in range(n)]
    P_, I_, C_ = np.array(P_), np.array(I_), np.array(C_); T = P_[I_]; bad = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])[:, 1] < 0; I_[bad] = I_[bad][:, ::-1]; keep = (C_[I_][:, :, 3].max(1) > 0.012) & (np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1) > 0.004); I_ = I_[keep]
    m = mf.Mesh(P_ + [0, k.floor_y if k.M is None else 0.0, 0], I_, None, np.zeros((len(P_), 2))); m.C[:] = np.float32(C_); k.beams.append(m); return m.nt


def stairs(k):
    k.on(None); t = ("terrazzo", (0.86, 0.90, 0.94)); k.stair(16.25, 14.25, 0.0, 5.0, 7.0, 2.3, "+z", tread=t, side="steel", steps=16); k.stair(-13.75, -11.75, 0.0, 5.0, 7.0, 2.3, "-z", tread=("boards", (0.86, 0.76, 0.64)), side="black", steps=16); k.stair(1.25, 0.6, -5.0, 0.0, 7.5, 2.3, "-z", tread=("terrazzo", (0.66, 0.72, 0.84)), side="black", steps=16)
    R = k.balustrade; k.on(UPPER)
    for a, b, st in (((14.94, 14.94), (14.94, 21.25), "steel"), ((15.03, 14.92), (17.4, 14.92), "steel"), ((-12.44, -12.44), (-12.44, -18.75), "black"), ((-14.9, -12.44), (-12.44, -12.44), "black")):
        R((a[0], 5.0, a[1]), (b[0], 5.0, b[1]), style=st, post=1.6)
    k.on(GROUND)
    for a, b in (((-0.06, -6.9), (-0.06, -1.54)), ((2.56, -6.9), (2.56, -1.54)), ((-0.06, -1.54), (2.56, -1.54))):
        R((a[0], 0.0, a[1]), (b[0], 0.0, b[1]), style="brass", post=1.4, infill="brass")


ISLE = (1.25, 1.15)                                      # the altar with the heap of pews
GAPS = (22.5, 112.5, 202.5, 292.5)                       # where the gallery rail is gone: jump


def build_chapel(k):
    lit("chapel", "ring1", "dome", "crypt"); k.on(GROUND)
    # twelve columns that carry the gallery
    for q in range(4):
        for a in (26.0, 45.0, 64.0):
            t = math.radians(a + 90 * q); r = 8.45; k.column(CX + r * math.cos(t), CZ + r * math.sin(t), 0.0, 4.5, 0.21, "white", 0.30, (0.74, 0.80, 1.0))
    # the rail of the gallery
    k.on(UPPER); n = 16
    for i in range(n):
        a0, a1 = (math.radians((i + e) * 360 / n + 0.0) for e in (0, 1)); mid = (i + 0.5) * 360 / n
        if any(abs((mid - g + 180) % 360 - 180) < 12 for g in GAPS):
            continue
        r = RO + 0.14; k.balustrade((CX + r * math.cos(a0), 5.0, CZ + r * math.sin(a0)), (CX + r * math.cos(a1), 5.0, CZ + r * math.sin(a1)), style="brass", post=1.6, infill="brass", tint=(0.95, 0.90, 0.85))
    build_isle(k)
    k.on(GROUND); fl = lambda p: np.stack([CX + 0.35 + 6.95 * p[:, 0], CZ - 0.2 + 6.95 * p[:, 1]], 1)                                                                # noqa: E731
    stair = [(-0.15, -7.0), (2.65, -7.0), (2.65, -1.45), (-0.15, -1.45)]; isle = ring_pts(*ISLE, 2.05, 12); lift = [(LIFT[0] - 1.1, LIFT[1] - 1.1), (LIFT[0] + 1.1, LIFT[1] - 1.1), (LIFT[0] + 1.1, LIFT[1] + 1.1), (LIFT[0] - 1.1, LIFT[1] + 1.1)]; pit = ring_pts(7.5, 2.5, 1.25, 10)
    n0 = moonlight(k, fl, (stair, isle, lift, pit), alpha=lambda x, z: 1.0 - 0.35 * smoothstep(5.0, 7.0, math.hypot(x - CX, z - CZ)))
    fade = lambda d: float(max(0.0, 1 - d / 8.2) ** 0.8)                                                                                                         # noqa: E731
    for L in (GROUND, UPPER):                                                # the light goes a little way down every corridor
        k.on(L); w = 2.0; kinds = ("moon", "poppy", "ribbon", "star", "sky")
        if L == UPPER:
            kinds = ("moon", "poppy", "ribbon", "star")
        lim = lambda c, ax: [(1, 0, -(c - w)), (-1, 0, c + w)] if ax == "x" else [(0, 1, -(c - w)), (0, -1, c + w)]                                              # noqa: E731
        moonlight(k, lambda p: np.stack([2.5 + 2.2 * p[:, 0], 15.2 + 4.6 * p[:, 1]], 1), (), lim(2.5, "x") + [(0, 1, -12.8)], lambda x, z: 0.8 * fade(z - 12.5), kinds); moonlight(k, lambda p: np.stack([-0.0 + 2.2 * p[:, 0], -12.7 - 4.6 * p[:, 1]], 1), (), lim(0.0, "x") + [(0, -1, -10.3)], lambda x, z: 0.8 * fade(-10 - z), kinds)
        moonlight(k, lambda p: np.stack([15.2 + 4.6 * p[:, 1], 0.0 + 2.2 * p[:, 0]], 1), (), lim(0.0, "z") + [(1, 0, -12.8)], lambda x, z: 0.8 * fade(x - 12.5), kinds); moonlight(k, lambda p: np.stack([-12.7 - 4.6 * p[:, 1], 2.5 + 2.2 * p[:, 0]], 1), (), lim(2.5, "z") + [(-1, 0, -10.3)], lambda x, z: 0.8 * fade(-10 - x), kinds)
    print("  colored light on the chapel floor: %d triangles" % n0)
    # light: the moon through the dome, spots of every color, one lamp in every bay below the gallery
    k.on(None); k.lamp((CX, 9.0, CZ), MOON, 70.0, 22.0, (CX, 0, CZ), 60.0); k.lamp((CX, 7.6, CZ), MOON, 9.0, 13.0)
    for i in range(8):                                                       # upstairs: eight small moons on the wall of the gallery
        a = math.radians(45 * i + 22.5); r = 9.0; k.lamp((CX + r * math.cos(a), 8.1, CZ + r * math.sin(a)), "#a8b8ff" if i % 2 else "#c8a8ff", 13.0, 8.5)
    for (x, z, c, p) in ((-4.6, 4.8, "#ff4a5a", 24.0), (6.6, 6.0, "#ffd070", 24.0), (6.0, -3.6, "#ff5a9a", 17.0), (-4.2, -3.8, "#3affd8", 26.0), (1.2, 7.4, "#a070ff", 30.0), (-5.6, 1.0, "#4a7aff", 26.0)):
        k.lamp((CX + (x - CX) * 0.75, 9.2, CZ + (z - CZ) * 0.75), c, p, 14.0, (x, 0, z), 17.0); k.light_beam((CX + (x - CX) * 0.62, 10.6, CZ + (z - CZ) * 0.62), (x, 0.2, z), 0.7, 1.35, c, 0.10, 0.03, 2)


def pew(k, l=1.9, tint=(0.95, 0.80, 0.70)):
    """A church bench, facing +z."""
    k.bx("wood", l, 0.05, 0.36, 0, 0.42, 0, tint); k.bx("wood", l, 0.48, 0.045, 0, 0.46, -0.20, tint, rx=-8); [k.bx("wood", 0.06, 0.94, 0.46, e * (l / 2), 0, -0.03, np.asarray(tint) * 1.1) for e in (-1, 1)]; k.bx("wood", l - 0.1, 0.12, 0.04, 0, 0.10, -0.12, tint)


def sheeted(k, h=2.15, w=0.52, tint=(0.86, 0.90, 1.0), seed=3, plinth=0.32):
    """A statue under a dust sheet: only the shape of a bowed head and shoulders, the hem in soft folds."""
    rng = np.random.default_rng(seed); ph = rng.uniform(0, 6.28, 3); n = 22; rows = [(0.0, 1.22, 0.16), (0.10, 1.10, 0.13), (0.30, 0.98, 0.09), (0.52, 0.86, 0.055), (0.70, 0.80, 0.03), (0.80, 0.74, 0.015), (0.845, 0.50, 0.0), (0.88, 0.36, 0.0), (0.93, 0.345, 0.0), (0.975, 0.24, 0.0), (1.0, 0.05, 0.0)]
    V = []
    for u, r, f in rows:
        for i in range(n):
            a = i * 2 * math.pi / n; q = w * (r + f * math.sin(7 * a + ph[0] + 1.2 * u) + 0.5 * f * math.sin(4 * a + ph[1])); bow = 0.16 * smoothstep(0.80, 0.95, u); V.append((q * math.sin(a), plinth + u * (h - plinth), q * math.cos(a) * (0.72 if u > 0.65 else 0.86) + bow))
    I = [t_ for j in range(len(rows) - 1) for i in range(n) for a, b, c, d in [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i)] for t_ in ((a, b, c), (a, c, d))]
    m = mf.Mesh(np.array(V, float), np.array(I), None, np.zeros((len(V), 2))); m.recompute_normals()
    k.P(m, tint, mat="cloth"); k.B("terrazzo", mf.box(2.0 * w, plinth, 2.0 * w), (0.72, 0.78, 0.95)); k.block((0, h / 2, 0), (1.7 * w, h, 1.5 * w), "stone statue")


def build_isle(k):
    """The altar: a heap of pews, a heart monitor that draws a little house, and the big lamp that looks at it."""
    x, z = ISLE; k.on(GROUND)
    with k.here(x, z):
        k.B("terrazzo", mf.cylinder(1.95, 0.18, 20), (0.80, 0.84, 1.0)); k.B("terrazzo", mf.cylinder(1.66, 0.18, 20).move(0, 0.18, 0), (0.92, 0.95, 1.05)); k.block((0, 0.09, 0), (2.76, 0.18, 2.76), "stone step"); k.block((0, 0.18, 0), (2.34, 0.36, 2.34), "stone step")
        k.bx("white", 0.90, 0.86, 2.2, 0, 0.36, 0, (0.80, 0.86, 1.0)); k.bx("white", 1.06, 0.10, 2.4, 0, 1.20, 0, (0.95, 1.0, 1.1))
        for e in (-1, 1):
            k.drape((e * 0.545, 1.31, 0), (0, 0, 1), (e, 0, 0), 1.3, 0.62, "#8a1f3c", 4, 0.05, 0.03)
        for a, yw, lean, up_ in ((8, 0, 20, 0.0), (52, 8, 24, 0.04), (98, -6, 21, 0.0), (140, 10, 25, 0.02), (187, -4, 20, 0.0), (228, 6, 23, 0.05), (272, 4, 21, 0.0), (318, -9, 24, 0.0)):      # pews on end, leaning on each other like firewood
            q = math.radians(a); r = 1.36
            with k.here(r * math.sin(q), r * math.cos(q), yaw=a + 180 + yw, y=0.30 + up_, pitch=lean - 90, roll=0.0):
                with k.here(0, 0, y=0.0, yaw=0):
                    m = k.M; k.M = m @ translate(0, -0.50, 0.95) @ rot_y(90); pew(k, 1.9, (1.0, 0.84, 0.72)); k.M = m
        for pz, yw, show, w, pw in ((-0.72, 268, "wave", 0.70, 3.0), (0.02, 92, "wave", 0.84, 4.0), (0.76, 274, "wave", 0.70, 3.0)):
            with k.here(0.0, pz, yaw=yw, y=1.30):
                k.tv(w, show, pw, "#6affb0", (0.72, 0.76, 0.8))
        for n_, (cx, cz) in enumerate(((-1.62, -0.75), (1.68, -0.55), (-1.58, 0.85), (1.60, 0.95), (0.3, -1.78), (-0.75, 1.62), (0.6, 1.72))):
            k.candle((cx, 0.18, cz), 0.16 + 0.07 * (n_ % 3), power=1.6 if n_ % 3 == 0 else 0.0)
        drumbox(k, (0, 1.05, 0), 1.62, 2.1, "wood pews"); goods(k, -1.84, 0.34, 0.0)
    k.on(None)
    with k.here(0.9, 1.2, y=0.0):                                            # the lamp: three dishes on bent arms, the biggest one 3.8 m wide
        surgeon_lamp(k, (0, 6.42, 0.0), 1.90, LAMP, 7.45, 46.0, 13.0, 6, 5.0, (0.86, 0.95, 1.0), dead=(2,)); k.T("steel", mf.tube([(0, 7.3, 0), (0.0, 8.2, 0.1), (0.5, 9.4, 0.4), (0.0, 13.0, -1.1)], 0.10, 8, False), STEEL); k.T("steel", mf.sphere(0.24, 9, 6).move(0.0, 8.2, 0.1), STEEL)
        k.T("steel", mf.tube([(0.0, 8.2, 0.1), (1.6, 8.6, -1.0), (2.1, 7.9, -2.8), (2.1, 7.0, -3.0)], 0.06, 6, False), STEEL); surgeon_lamp(k, (2.1, 6.44, -3.0), 1.22, "#ffe0a0", 6.95, 12.0, 11.0, 5, -4.0, (0.86, 0.95, 1.0)); k.T("steel", mf.tube([(0.0, 8.2, 0.1), (-1.9, 8.7, -2.6), (-3.0, 8.0, -4.8), (-3.1, 7.1, -5.0)], 0.06, 6, False), STEEL); surgeon_lamp(k, (-3.1, 6.42, -5.0), 0.98, "#c8e8ff", 7.0, 0.0, 9.0, 5, 5.0, (0.86, 0.95, 1.0), dead=(0, 1, 3, 4))
        for (dx, dz, r, c, dd) in ((5.2, 3.3, 1.05, "#ffe0a0", (1, 3, 4)), (-5.4, 0.2, 0.95, "#c8e8ff", (0, 1, 2, 4)), (-3.6, 3.9, 0.80, "#c8e8ff", (0, 1, 2, 3, 4)), (4.6, -4.0, 0.95, "#c8e8ff", (0, 2, 3, 4))):      # its smaller arms
            k.T("steel", mf.tube([(0.0, 8.2, 0.1), (0.5 * dx, 8.75, 0.5 * dz), (0.95 * dx, 8.1, 0.95 * dz), (dx, 7.1, dz)], 0.06, 6, False), STEEL); surgeon_lamp(k, (dx, 6.44, dz), r, c, 7.0, 0.0, 9.0, 5, 5.0, (0.86, 0.95, 1.0), dead=dd); drumbox(k, (dx, 6.62, dz), r, 0.34, "metal lamp")
        k.light_beam((0, 6.4, 0), (0, 0.4, 0), 1.3, 2.3, LAMP, 0.17, 0.02, 3); drumbox(k, (0, 6.62, 0), 1.88, 0.46, "metal lamp"); drumbox(k, (2.1, 6.62, -3.0), 1.22, 0.34, "metal lamp"); drumbox(k, (-3.1, 6.61, -5.0), 1.0, 0.34, "metal lamp")
    k.on(GROUND)                                                            # pews that still stand in their rows, along the wall
    for ax, az, yw in ((-7.7, -1.6, 90), (9.9, -4.2, 285), (-1.9, 9.6, 180), (9.2, 8.6, 225)):
        with k.here(ax, az, yaw=yw):
            pew(k, 2.0); k.block((0, 0.45, -0.05), (2.0, 0.9, 0.5), "wood pew")
    with k.here(-3.62, -7.5):                                               # a confession box: three doors, two curtains, one light on
        k.bx("wood", 2.5, 0.14, 1.0, 0, 0, 0, (0.95, 0.82, 0.74)); k.bx("wood", 2.6, 0.16, 1.1, 0, 2.30, 0, (0.95, 0.82, 0.74)); [k.bx("wood", 0.09, 2.2, 0.94, x, 0.12, 0, (1.0, 0.86, 0.78)) for x in (-1.2, -0.42, 0.42, 1.2)]; k.bx("wood", 2.4, 2.2, 0.06, 0, 0.12, 0, (0.55, 0.46, 0.42))
        for e in (-1, 1):
            k.drape((-0.81, 2.18, e * 0.42), (1, 0, 0), (0, 0, e), 0.72, 1.9, "#5a1830", 3); k.drape((0.81, 2.18, e * 0.42), (1, 0, 0), (0, 0, e), 0.72, 1.9, "#5a1830", 3); k.bx("wood", 0.76, 1.0, 0.05, 0, 0.14, e * 0.40, (1.1, 0.95, 0.85)); k.glow(mf.box(0.52, 0.62, 0.02).move(0, 1.36, e * 0.39), "#ffb85a", 0.95); [k.bx("wood", 0.035, 0.66, 0.05, -0.18 + 0.18 * i, 1.34, e * 0.41, (1.0, 0.86, 0.78)) for i in range(3)]; [k.bx("wood", 0.56, 0.035, 0.05, 0, 1.44 + 0.22 * i, e * 0.41, (1.0, 0.86, 0.78)) for i in range(2)]
            k.lamp((0, 1.7, e * 1.0), "#ffb85a", 5.0, 5.0); k.halo((0, 1.65, e * 0.55), 0.8, "#ffb85a", 0.22); m = mf.prism([(-1.0, 0.0), (1.0, 0.0), (0.0, 0.62)], 0.08).rotate(x=-90).move(0, 2.46, e * 0.45 - 0.04); k.T("wood", m, (0.95, 0.82, 0.74))
        k.block((0, 1.23, 0), (2.5, 2.46, 0.96), "wood box")
    for sx, sz, yw, w, c in ((6.0, 7.5, 0, 2.2, "#7ac0b8"), (5.35, -1.55, 70, 3.35, "#c87a92"), (-2.7, 4.7, 105, 2.3, "#7a94c8")):      # ward screens, wheeled in and left
        with k.here(sx, sz, yaw=yw):
            k.folding_screen(w, 2.05, c, 4 if w > 2 else 3)
    for sx, sz, yw, sd in ((-5.0, -3.8, 48, 3), (6.95, 5.0, 235, 8), (5.7, -4.95, 322, 5), (-7.5, 2.95, 96, 12)):         # four saints under dust sheets, turned to the altar
        with k.here(sx, sz, yaw=yw):
            sheeted(k, 2.30, 0.60, seed=sd)
    with k.here(5.02, 12.0, yaw=180):
        cabinet(k, 0.95, 2.0, 0.40, tint=(0.80, 0.86, 1.0), glow="#c8e8ff")
    k.on(UPPER)
    for ax, az, yw in ((10.2, 0.6, 270), (-2.2, -8.9, 0), (9.4, 9.0, 225)):
        with k.here(ax, az, yaw=yw):
            k.chair((1, 0.9, 0.8), (0.45, 0.14, 0.18)); k.block((0, 0.45, 0), (0.45, 0.9, 0.5), "wood chair")
    care(k, -5.4, -2.6); k.on(UPPER); care(k, 9.9, -1.6); care(k, -8.6, 9.0)
    k.on(PIT)                                                                # candles down the crypt stair
    for i, (cx, cz) in enumerate(((-1.9, -0.8), (-2.2, -2.2), (-1.7, -3.4), (4.4, -0.9), (4.6, -2.4), (3.9, -3.6), (-1.2, -5.2), (3.6, -5.4))):
        k.candle((cx, -5.0, cz), 0.16 + 0.09 * (i % 3), power=2.2 if i % 2 == 0 else 0.0)
    k.lamp((-1.4, -2.4, -2.6), "#a8c8ff", 7.0, 8.0); k.lamp((3.9, -2.4, -2.6), "#a8c8ff", 7.0, 8.0); care(k, -1.4, -4.4)
    with k.here(4.5, -6.2, yaw=300):
        pew(k, 1.6); k.block((0, 0.23, 0), (1.6, 0.46, 0.4), "wood pew"); goods(k, 0.0, 0.55, 0.05)


# =============================================================================================== rooms
def scissors(k, L=2.0, open_=16.0, tint=STEEL):
    """A pair of surgical scissors, points down, in the plane z = 0."""
    for e in (-1, 1):
        with k.here(0, 0, roll=e * open_):
            m = mf.prism([(-0.02 * L, 0.0), (0.045 * L, 0.02 * L), (0.02 * L, 0.52 * L), (0.0, 0.58 * L)], 0.030 * L).rotate(x=90).move(0, 0, 0.012 * L * e); k.T("steel", m, np.asarray(tint) * 1.25); k.T("steel", rod((0, 0, 0.012 * L * e), (-e * 0.05 * L, 0.36 * L, 0.012 * L * e), 0.018 * L), tint); k.T("steel", mf.torus(0.075 * L, 0.016 * L, 14, 4).rotate(x=90).move(-e * 0.05 * L, 0.43 * L, 0.012 * L * e), tint)
    k.T("brass", mf.cylinder(0.028 * L, 0.07 * L, 8).rotate(x=90).move(0, 0, -0.035 * L))


def theater(k):
    c = LIGHT["theater"]; lit("theater"); k.on(GROUND)
    with k.here(0.0, 26.3):                                                  # the patient
        k.T("steel", mf.lathe([(0.42, 0.0), (0.40, 0.08), (0.14, 0.14), (0.12, 0.72)], 10), STEEL); k.bx("steel", 0.74, 0.07, 2.05, 0, 0.74, 0, STEEL); k.P(mf.box(0.70, 0.09, 1.98).move(0, 0.81, 0), (0.24, 0.62, 0.58)); k.drape((0.36, 0.86, 0), (0, 0, 1), (1, 0, 0), 1.9, 0.42, "#2a8a80", 5, 0.0, 0.02); k.drape((-0.36, 0.86, 0), (0, 0, 1), (-1, 0, 0), 1.9, 0.42, "#2a8a80", 5, 0.0, 0.02)
        with k.here(0.02, -0.72, y=0.96, pitch=90):
            k.guitar((0.86, 0.10, 0.10), "bolt", 0.62, 1.25)
        k.glow(mf.box(0.16, 0.012, 0.20).move(0.0, 1.045, -0.42), "#ffb23a", 1.0); [k.P(mf.tube([(0.02 * i - 0.05, 1.04, -0.42), (0.10 + 0.05 * i, 1.16, -0.30 + 0.05 * i), (0.36, 0.95, -0.15 + 0.12 * i), (0.62, 0.40, 0.3)], 0.010, 3, False), q) for i, q in enumerate(((0.9, 0.2, 0.15), (0.95, 0.8, 0.2), (0.2, 0.5, 0.95)))]; k.block((0, 0.5, 0), (0.78, 1.0, 2.05), "metal table")
    surgeon_lamp(k, (0.0, 3.15, 26.2), 1.05, c, 9.45, 34.0, 12.0, 6, 9.0); k.light_beam((0, 3.05, 26.2), (0, 0.9, 26.2), 0.8, 1.35, c, 0.20, 0.02, 3); patch(k, (0, 26.3), 0, 6.4, 6.4, c, 0.20)
    gown, mk = (0.16, 0.56, 0.54), (0.80, 0.94, 0.92)
    for (x, z, yw, h, t) in ((0.95, 26.9, 250, ((-0.10, 1.12, 0.52), (0.16, 1.16, 0.50)), 10), (-0.95, 25.9, 82, ((-0.20, 1.14, 0.50), (0.12, 1.12, 0.52)), 16), (-0.35, 27.95, 168, ((-0.22, 1.35, 0.30), (0.22, 1.35, 0.30)), 6)):
        with k.here(x, z, yaw=yw):
            figure(k, "stand", (0.90, 0.88, 0.84), gown, mk, gown, h, 0, t); k.block((0, 0.9, 0), (0.45, 1.8, 0.40), "wood dummy")
    with k.here(2.75, 27.1, yaw=236):
        k.amp(1.15, 1.15, 0.45, "case", True); k.block((0, 0.7, 0), (1.15, 1.45, 0.45), "wood amp")
        with k.here(0, 0, y=1.47):
            k.tv(0.72, "wave", 5.0, "#6affb0", (0.75, 0.8, 0.85))
    with k.here(-2.1, 27.3, yaw=70):
        trolley(k); goods(k, 0, 0.98, 0)
    with k.here(1.9, 24.9, yaw=20):
        trolley(k, 0.6, 0.42)
    for x in (-3.9, -2.8):
        with k.here(x, 29.45, yaw=180):
            cabinet(k)
    with k.here(3.9, 29.4, yaw=180):
        cabinet(k, 1.2, 1.95, 0.5, "cabinet"); goods(k, 0, 2.15, 0)
    k.round_card("clock", (0, 6.2, 29.8), (0, 0, -1), 0.75, 18); k.T("brass", mf.torus(0.77, 0.05, 20, 4).rotate(x=90).move(0, 6.2, 29.68), (1.1, 1.1, 1.1))
    for i in range(3):                                                       # films of the patient
        k.bx("white", 1.14, 1.14, 0.08, -1.35 + 1.35 * i, 1.55, 29.70, WHITE); k.card(("film:3", "film:0", "film:6")[i], (-1.35 + 1.35 * i, 2.12, 29.65), (0, 0, -1), 1.02, 1.02, mat="screen", off=0.012)
    k.lamp((0, 2.2, 29.0), "#9ab8ff", 5.0, 5.0)
    with k.here(-8.9, 28.4, yaw=95):                                         # below the gallery: gas, a stretcher, an old gramophone for the nerves
        for i in range(4):
            col = ((0.16, 0.42, 0.80), (0.10, 0.10, 0.12), (0.84, 0.84, 0.80), (0.16, 0.42, 0.80))[i]; k.T("white", mf.lathe([(0.12, 0.0), (0.12, 1.15), (0.05, 1.32), (0.05, 1.40)], 9).move(-0.55 + 0.32 * i, 0, 0), np.asarray(col) * 1.1); k.T("brass", octa((-0.55 + 0.32 * i, 1.46, 0), 0.05))
        k.bx("steel", 1.4, 0.05, 0.05, 0, 0.85, 0.14, STEEL); k.block((0, 0.7, 0), (1.35, 1.4, 0.3), "metal gas")
    with k.here(-8.9, 25.6, yaw=0):
        gurney(k, (0.70, 0.90, 0.92))
    curtain(k, -7.35, 24.0, 0, 2.9, "#7ad0c8", 1.95, folds=6, solid=True); curtain(k, 2.55, 22.5, 0, 1.3, "#7ad0c8", 1.95, folds=4, solid=True)
    tube_lamp(k, -7.5, 26.2, 0, c, 8.0, 9.0); tube_lamp(k, -7.5, 22.2, 90, c, 6.0, 8.0); tube_lamp(k, 1.5, 21.2, 90, c, 6.0, 8.0)
    k.lamp((-2.6, 8.4, 25.0), c, 16.0, 13.0); k.lamp((2.8, 8.4, 28.0), c, 14.0, 13.0); k.decal((2.0, 0, 28.4), (0, 1, 0), 1.6, "shards", (0, 0, 1)); care(k, -7.4, 21.9)


def scrub(k):
    c = LIGHT["scrub"]; lit("scrub"); k.on(GROUND)
    with k.here(-2.5, 19.45):                                                # the trough
        k.bx("white", 4.3, 0.34, 0.62, 0, 0.62, 0.05, WHITE); k.P(mf.box(4.1, 0.02, 0.44).move(0, 0.955, 0.03), (0.10, 0.20, 0.22)); [k.bx("steel", 0.10, 0.62, 0.40, e * 1.9, 0, 0.1, STEEL) for e in (-1, 1)]; pipe(k, [(-2.2, 1.52, 0.33), (2.2, 1.52, 0.33)], 0.05, STEEL)
        for i in range(5):
            x = -1.68 + 0.84 * i; k.T("steel", mf.tube([(x, 1.52, 0.33), (x, 1.60, 0.12), (x, 1.56, -0.02), (x, 1.42, -0.04)], 0.028, 6, False), (1.4, 1.5, 1.5)); k.T("white", mf.torus(0.07, 0.015, 7, 3).move(x, 1.70, 0.30), ((1.0, 0.2, 0.15), (0.2, 0.4, 1.0))[i % 2])
            m = mf.lathe([(0.020, 0.97), (0.016, 1.42)], 6, cap_ends=False).move(x, 0, -0.04); m.C[:, :3] = rgb("#c8fff6"); m.C[:, 3] = 0.60; k.beams.append(k._in(m)); k.glow(mf.disc(0.10, 8).move(x, 0.97, -0.04), "#9ff5ea", 0.9); k.quad("plain", (x, 2.32, 0.40), (0, 0, -1), 0.62, 0.86, tint=(0.36, 0.60, 0.62), off=0.02); [k.bx("steel", 0.03, 0.92, 0.03, x + e * 0.33, 1.86, 0.40, STEEL) for e in (-1, 1)]
            steam(k, (x, 1.0, -0.05), (x + 0.1, 2.2, -0.35), 0.10, 0.45, 0.12, "#c8fff2")
        k.block((0, 0.5, 0.05), (4.3, 1.0, 0.62), "stone trough"); goods(k, 1.3, 1.06, -0.1)
    k.decal((-3.0, 0, 18.4), (0, 1, 0), 1.8, "damp", (0, 0, 1)); patch(k, (-2.5, 18.2), 0, 5.4, 2.6, "#8ff8ea", 0.24)
    for i in range(4):                                                       # gowns on their hooks, one of them still wet
        z = 16.0 + 0.95 * i; k.T("brass", octa((-9.72, 2.02, z), 0.045)); k.drape((-9.68, 1.98, z), (0, 0, 1), (1, 0, 0), 0.62, 1.45, ("#1fa08e", "#23b5a0", "#1a8a80", "#e6efe8")[i], 3, 0.12, 0.05)
    k.drape((-4.35, 2.95, 12.92), (1, 0, 0), (0, 0, 1), 1.15, 2.1, "#1fa08e", 3, 0.1); k.block((-4.35, 1.9, 12.92), (1.1, 2.1, 0.10), "cloth curtain")
    for i in range(7):                                                       # rubber gloves on pins: they wave
        with k.here(-7.05 + 0.38 * i, 12.72, y=2.25 + 0.16 * math.sin(i * 1.9), pitch=-78, yaw=0, roll=(-24, 10, 26, -8, 18, -28, 6)[i]):
            hand(k, 0.40, ((1.0, 0.42, 0.50), (0.95, 0.75, 0.25), (0.30, 0.80, 0.72))[i % 3], point=False, strip=None)
    with k.here(-6.3, 12.98):
        k.shelf(2.3, 1.75, 0.42, cell="cabinet", tint=(1.2, 1.4, 1.4)); goods(k, 0.4, 1.82, 0)
    tube_lamp(k, -2.6, 16.8, 90, c, 13.0, 10.0, L=2.2); tube_lamp(k, -7.6, 16.4, 0, c, 13.0, 10.0, L=2.2); k.lamp((-2.5, 1.8, 18.2), "#a8fff0", 5.0, 5.0); care(k, -7.6, 18.0)
    with k.here(-1.0, 13.3, yaw=20):
        k.T("steel", mf.lathe([(0.20, 0.0), (0.24, 0.55), (0.25, 0.58)], 10), STEEL); [k.P(mf.sphere(0.14, 6, 4).move(0.09 * math.cos(i * 2.1), 0.58, 0.09 * math.sin(i * 2.1)), ((0.12, 0.60, 0.55), (0.9, 0.95, 0.92))[i % 2]) for i in range(4)]; k.block((0, 0.35, 0), (0.45, 0.7, 0.45), "metal bin")


def instruments(k):
    c = LIGHT["instruments"]; lit("instruments"); k.on(GROUND)
    for i, x in enumerate((7.35, 9.45, 11.45)):                              # every tool in its outline
        k.bx("steel", 2.02, 2.42, 0.08, x, 0.96, 19.72, (0.75, 0.9, 1.2)); k.quad("props", (x, 2.17, 19.74), (0, 0, -1), 1.92, 2.30, uv=k.cells_["toolboard"], off=0.085, tint=(1, 1, 1) if i != 1 else (0.92, 0.96, 1.05))
    for i, (x, y) in enumerate(((7.1, 2.3), (9.8, 2.6), (11.3, 1.7))):       # some of them are real
        with k.here(x, 19.58, y=y, roll=(8, -14, 30)[i]):
            scissors(k, (0.9, 0.7, 0.8)[i], 13)
    with k.here(8.9, 16.9, y=3.10, yaw=24, roll=180):                        # and one pair is for something bigger
        scissors(k, 2.3, 20)
    [k.T("steel", rod((8.9 + e * 0.12, 3.3, 16.9), (8.9 + e * 0.5, 4.5, 16.9), 0.012)) for e in (-1, 1)]
    with k.here(8.9, 18.95):
        k.bx("steel", 3.0, 0.06, 0.80, 0, 0.88, 0, STEEL); k.bx("steel", 2.9, 0.04, 0.72, 0, 0.30, 0, STEEL); [k.T("steel", rod((x, 0, z), (x, 0.9, z), 0.025), STEEL) for x in (-1.42, 1.42) for z in (-0.34, 0.34)]; k.P(mf.box(2.5, 0.014, 0.6).move(0, 0.942, 0), (0.16, 0.32, 0.72)); [k.T("steel", rod((-1.1 + 0.17 * i, 0.965, -0.22), (-1.1 + 0.17 * i, 0.965, 0.10 + 0.05 * (i % 4)), 0.012), (1.6, 1.7, 1.9)) for i in range(13) if i != 8]
        [k.P(mf.box(0.62, 0.26, 0.42).move(x, 0.34, 0), q) for x, q in ((-0.9, (0.80, 0.86, 0.92)), (0.0, (0.20, 0.36, 0.66)), (0.85, (0.80, 0.86, 0.92)))]; k.block((0, 0.5, 0), (3.0, 1.0, 0.80), "metal table"); goods(k, 1.05, 1.02, 0)
    for x in (8.9, 10.0, 11.1):
        with k.here(x, 12.89):
            cabinet(k, 1.02, 1.95, 0.42, "cabinet", (0.80, 0.92, 1.2))
    with k.here(12.08, 18.85, yaw=270):
        cabinet(k, 0.9, 1.6, 0.42, "drawerwood", (0.8, 0.9, 1.1))
    w = work(c, 0.58); tube_lamp(k, 7.4, 17.4, 90, w, 16.0, 10.0, L=2.0); tube_lamp(k, 11.2, 17.4, 90, w, 16.0, 10.0, L=2.0); tube_lamp(k, 7.4, 13.9, 90, w, 11.0, 9.0); k.lamp((9.4, 2.8, 18.4), "#fff4e2", 9.0, 5.0); patch(k, (8.8, 16.0), 0, 6.0, 4.6, c, 0.16); care(k, 7.2, 15.8)


def surgery_halls(k):
    lit("n0", "a0", "b0"); k.on(GROUND); c = "#c8f4ff"
    tube_lamp(k, 2.5, 14.4, 0, c, 8.0, 9.0); tube_lamp(k, 2.5, 18.2, 0, c, 8.0, 9.0)
    with k.here(0.68, 18.72):
        gurney(k); goods(k, 0, 0.98, 0.2)
    k.quad("props", (4.86, 1.62, 13.2), (-1, 0, 0), 0.7, 0.7, uv=k.cells_["eyechart"], off=0.016); k.card("radiator", (4.86, 0.52, 16.6), (-1, 0, 0), 1.5, 0.75, off=0.06); poster(k, "poppyposter", 0.14, 1.75, 13.6, (1, 0, 0), 0.8)
    k.drape((4.80, 3.0, 14.3), (0, 0, 1), (-1, 0, 0), 1.3, 2.2, "#9adcd4", 4, 0.1); k.block((4.80, 1.9, 14.3), (0.10, 2.2, 1.25), "cloth curtain"); k.drape((4.80, 3.0, 15.85), (0, 0, 1), (-1, 0, 0), 1.2, 2.2, "#9adcd4", 4, 0.1); k.block((4.80, 1.9, 15.85), (0.10, 2.2, 1.15), "cloth curtain")
    # the stair
    globe(k, (13.8, 3.3, 14.0), "#d8ecff", 9.0, 9.0); globe(k, (13.8, 3.3, 19.6), "#d8ecff", 10.0, 9.0)
    k.night_window((13.75, 1.95, 22.36), (0, 0, -1), 1.1, 2.0, "nightwin", None, style="steel", tint=STEEL)
    with k.here(13.05, 20.6, yaw=100):
        wheelchair(k, fold=0.45)
    with k.here(13.1, 18.6):
        k.palm(1.5, True, (1, 1, 1), 3)
    # the footprints that stop
    b = "#e4f0d8"; k.pendant((-12.5, 3.05, 15.7), 4.5, b, 13.0, 8.0, 0.30, "white", WHITE, half=70); steps(k, [(-12.9, 0, 10.6), (-12.7, 0, 13.0), (-12.5, 0, 15.45)], (0.20, 0.40, 0.42)); steps(k, [(-10.4, 0, 13.6), (-11.5, 0, 13.9), (-12.2, 0, 14.8)], (0.20, 0.40, 0.42)); patch(k, (-12.5, 15.8), 0, 2.6, 2.6, b, 0.22)
    with k.here(-12.5, 16.85, yaw=180):
        k.chair((1.1, 1.1, 1.05), (0.16, 0.42, 0.40), "white", True)
    k.round_card("clock", (-14.82, 2.7, 14.6), (1, 0, 0), 0.38, 18); k.lamp((-12.5, 3.2, 13.4), b, 4.0, 6.0); k.card("radiator", (-14.86, 0.5, 14.8), (1, 0, 0), 1.6, 0.75, off=0.06)


def lightbox(k, cell, x, y, z, n, w=1.6, h=1.6, frame_=0.07):
    """A film on its glowing box."""
    n = np.asarray(n, float); s_ = np.cross([0, 1.0, 0], n); p = k.snap(np.array([x, y, z], float), n); R = np.eye(4); R[:3, :3] = look_rotation(tuple(n), (0, 1, 0)); R[:3, 3] = p; k.T("white", mf.box(w + 2 * frame_, h + 2 * frame_, 0.12).move(0, -h / 2 - frame_, 0.05).transform(R), (0.70, 0.76, 0.74)); k.quad("screen", p + n * 0.125, n, w, h, uv=k.screens[cell]); del s_


def moon_window(k, x, y, z, n, w=1.0, h=2.0, style="wood", tint=(1.2, 1.0, 0.8), power=4.0):
    """A window that is not there: a moon behind bare trees, real bars, and its light on the floor."""
    n = np.asarray(n, float); p = k.snap(np.array([x, y, z], float), n); k.quad("screen", p, n, w, h, uv=k.screens["nightwin"], off=0.03); R = np.eye(4); R[:3, :3] = look_rotation(tuple(n), (0, 1, 0)); R[:3, 3] = p
    for m in [mf.box(0.07, h + 0.1, 0.10).move(e * w / 2, -h / 2 - 0.05, 0.05) for e in (-1, 1)] + [mf.box(0.05, h, 0.08).move(0, -h / 2, 0.04)] + [mf.box(w + (0.24 if i == 0 else 0.10), 0.07 if i != 1 else 0.05, 0.16 if i == 0 else 0.09).move(0, v, 0.05) for i, v in enumerate((-h / 2 - 0.09, 0.10, h / 2))]:
        k.T(style, m.transform(R), tint)
    k.lamp(p + n * 0.75, "#8fb0ff", power, 4.8)


def xray(k):
    c = LIGHT["xray"]; lit("xray"); k.on(GROUND)
    order = [0, 1, 2, 3, 4, 5, 6, 7, 2, 1]
    for i in range(10):                                                      # the wall of films
        x, y = 21.6 + 1.78 * (i % 5), 1.32 + 1.78 * (i // 5); lightbox(k, FILMS[order[i]], x, y + 0.05, 7.34, (0, 0, -1), 1.62, 1.62, 0.06)
    for x in (22.4, 25.2, 28.0):
        k.lamp((x, 2.4, 6.3), "#8fa6ff", 8.0, 7.0)
    patch(k, (25.2, 5.9), 0, 9.0, 3.0, "#90a8ff", 0.26)
    with k.here(26.0, -0.9, yaw=90):                                         # the machine and who it looks at
        k.bx("steel", 0.9, 0.60, 2.3, 0, 0, 0, (0.70, 0.80, 0.78)); k.bx("black", 0.98, 0.10, 2.5, 0, 0.62, 0, (1.6, 1.6, 1.8)); k.block((0, 0.4, 0), (0.98, 0.8, 2.5), "metal table")
        with k.here(0, -0.85, y=0.80, pitch=90):
            k.bones("stand", hands=((-0.30, 0.80, 0.10), (0.16, 1.18, 0.20)), eyes="#b88aff", y=-0.0)
        k.T("steel", rod((-0.85, 0, -0.5), (-0.85, 3.2, -0.5), 0.09), STEEL); k.bx("steel", 0.5, 0.10, 0.6, -0.85, 0, -0.5, STEEL); k.T("steel", rod((-0.85, 2.55, -0.5), (0.05, 2.55, -0.35), 0.07), STEEL); k.T("white", mf.cylinder(0.30, 0.95, 12).rotate(z=90).move(0.47, 2.52, -0.3), (0.72, 0.84, 0.80)); k.T("brass", mf.torus(0.30, 0.03, 12, 3).rotate(z=90).move(0.36, 2.52, -0.3)); k.T("brass", mf.torus(0.30, 0.03, 12, 3).rotate(z=90).move(-0.36, 2.52, -0.3)); k.T("black", mf.lathe([(0.30, 0.0), (0.12, 0.50)], 10, cap_ends=False).move(0, 1.85, -0.3), (1.7, 1.7, 1.8)); k.glow(mf.disc(0.27, 10).flip().move(0, 1.88, -0.3), c, 1.2); k.light_beam((0, 1.85, -0.3), (0, 0.85, -0.3), 0.26, 0.55, "#b890ff", 0.42, 0.05, 3); k.lamp((0, 1.7, -0.3), c, 9.0, 6.0)
        k.P(mf.tube([(-0.4, 2.7, -0.3), (-0.9, 3.6, -0.9), (-1.0, 4.4, -1.4)], 0.045, 5, False), (0.10, 0.09, 0.14)); k.P(mf.tube([(0.4, 2.7, -0.3), (0.5, 3.7, -0.8), (-0.6, 4.4, -1.5)], 0.045, 5, False), (0.10, 0.09, 0.14))
    with k.here(23.1, 1.3, yaw=100):                                         # the lead screen
        for e in (-1, 1):
            with k.here(e * 0.55, 0.0, yaw=e * -16):
                k.bx("steel", 1.12, 2.10, 0.09, 0, 0.06, 0, (0.62, 0.66, 0.70)); k.glass((0, 1.62, 0.075), (0, 0, 1), 0.5, 0.34, "#c8b0ff", 0.4); k.P(mf.box(0.56, 0.40, 0.13).move(0, 1.42, 0), (0.16, 0.13, 0.24)); [k.T("black", mf.torus(0.06, 0.02, 7, 3).rotate(z=90).move(x, 0.07, 0)) for x in (-0.45, 0.45)]
        k.block((0, 1.08, 0), (2.25, 2.16, 0.16), "metal screen")
    for z in (-3.7, -2.45):
        with k.here(29.62, z, yaw=270):
            k.shelf(1.2, 2.2, 0.42, cell="folders", tint=(0.8, 0.8, 1.0))
    with k.here(26.8, -4.45):
        k.bx("steel", 2.4, 0.95, 0.60, 0, 0, 0, (0.66, 0.76, 0.74)); k.bx("steel", 2.4, 0.45, 0.16, 0, 0.95, -0.2, (0.66, 0.76, 0.74)); [k.card("gauges", (-0.75 + 0.5 * i, 1.18, -0.12), (0, 0, 1), 0.44, 0.42) for i in range(4)]; [k.glow(octa((-1.0 + 0.16 * i, 0.99, 0.18), 0.035), q, 1.2) for i, q in enumerate(("#ff3a5a", "#ffcf3a", "#6dff9a", "#6dff9a", "#b88aff", "#ff3a5a"))]; k.block((0, 0.55, 0), (2.4, 1.1, 0.6), "metal desk"); goods(k, 0.8, 1.20, 0.06)
    with k.here(29.4, 3.4, yaw=270):
        cabinet(k, 1.2, 1.95, 0.42, "cabinet", (0.8, 0.8, 1.0)); goods(k, 0.0, 2.15, 0.0)
    for x, z in ((23.6, -1.6), (27.4, 2.4), (28.0, -3.0)):
        tube_lamp(k, x, z, 0, c, 17.0, 10.0, L=1.8)
    care(k, 28.2, 4.6); poster(k, "handposter", 29.86, 2.1, 0.2, (-1, 0, 0), 1.0)


def darkroom(k):
    c = LIGHT["darkroom"]; lit("darkroom"); k.on(GROUND)
    for j, z in enumerate((-4.7, -6.1, -7.5)):                               # wet prints: always the same chair
        x1 = 17.2 if j == 0 else 19.75; k.T("black", rod((12.8, 2.72, z), (x1, 2.72, z), 0.007)); n = 5 if j == 0 else 9
        for i in range(n):
            x = 13.4 + i * 0.72 + 0.12 * math.sin(i * 2.3 + j); a = math.radians((i * 7 + j * 5) % 17 - 8); nn = np.array([math.sin(a), 0, math.cos(a)]); cell = "chairprint:%d" % ((i + j) % 3)
            for e in (-1, 1):
                k.card(cell, (x, 2.40, z), nn * e, 0.52, 0.58, off=0.006, tint=(1.25, 0.9, 0.9))
            k.bx("wood", 0.03, 0.09, 0.03, x, 2.66, z)
    for e in (-1, 1):                                                        # a black curtain keeps the light out
        k.drape((17.42 + e * 0.05, 2.45, -3.95), (0, 0, 1), (e, 0, 0), 2.1, 2.40, "#3a1418", 6, 0.0, 0.02)
    k.T("brass", rod((17.42, 2.47, -5.05), (17.42, 2.47, -2.7), 0.02)); k.block((17.42, 1.2, -3.95), (0.14, 2.4, 2.1), "cloth curtain"); k.drape((12.94, 2.85, -3.55), (0, 0, 1), (1, 0, 0), 1.7, 2.0, "#4a1020", 5, 0.05); k.block((12.94, 1.85, -3.55), (0.10, 2.0, 1.65), "cloth curtain")      # the window to the chapel is hung with cloth
    with k.here(12.98, -7.0, yaw=90):                                        # trays with red water
        k.table(4.6, 0.72, 0.84, "wood", (0.8, 0.6, 0.6))
        for i in range(4):
            x = -1.65 + 1.1 * i; k.bx("white", 0.86, 0.11, 0.54, x, 0.84, 0, (1.0, 0.86, 0.84)); k.glow(mf.box(0.78, 0.004, 0.46).move(x, 0.945, 0), ("#7a0f18", "#8a1620", "#601018", "#7a0f18")[i], 1.0); k.card("chairprint:%d" % (i % 3), (x, 0.952, 0.0), (0, 1, 0), 0.36, 0.36, (0.2, 0, -1), spin=14 * i, tint=(1.1, 0.7, 0.7)) if i != 2 else None
        goods(k, 0.55, 1.02, 0.14)
    with k.here(19.45, -7.6, yaw=270):                                       # enlarger
        k.table(1.7, 0.72, 0.84, "wood", (0.8, 0.6, 0.6)); k.bx("black", 0.5, 0.05, 0.5, 0, 0.84, 0, (1.6, 1.4, 1.4)); k.T("steel", rod((0, 0.86, -0.2), (0, 1.9, -0.2), 0.03), STEEL); k.T("black", mf.lathe([(0.05, 0.0), (0.14, 0.16), (0.14, 0.42), (0.06, 0.52)], 9).move(0, 1.42, 0.02), (1.7, 1.5, 1.5)); k.light_beam((0, 1.42, 0.02), (0, 0.90, 0.02), 0.04, 0.22, "#ff6a50", 0.55, 0.12, 3); k.bottle(0.55, 0.84, 0.1, (0.35, 0.16, 0.05)); k.bottle(0.68, 0.84, -0.05, (0.35, 0.16, 0.05)); goods(k, -0.55, 0.94, 0.05)
    with k.here(15.2, -6.7, yaw=20):                                         # the chair
        k.chair((0.75, 0.55, 0.5), (0.35, 0.08, 0.08), "wood", True)
    k.light_beam((15.2, 4.4, -6.7), (15.2, 0.1, -6.7), 0.15, 0.95, "#ff5040", 0.30, 0.06, 3); patch(k, (15.2, -6.7), 0, 2.8, 2.8, "#ff3a30", 0.34); k.lamp((15.2, 4.2, -6.7), c, 24.0, 7.0, (15.2, 0, -6.7), 26.0)
    for x, z in ((14.2, -8.9), (17.6, -8.6), (17.4, -4.0), (13.9, -4.0)):
        k.bx("black", 0.26, 0.16, 0.26, x, 4.10, z, (1.5, 1.3, 1.3)); k.T("black", rod((x, 4.2, z), (x, 4.5, z), 0.012)); k.glow(mf.sphere(0.10, 8, 5).move(x, 4.02, z), "#ff4a3a", 1.1); k.halo((x, 4.0, z), 0.9, c, 0.36); k.lamp((x, 3.8, z), c, 17.0, 9.0)
    with k.here(18.9, -9.55):
        k.shelf(1.7, 2.1, 0.40, cell="bottles", tint=(0.8, 0.6, 0.6))
    care(k, 17.6, -6.0)


def dentist(k):
    c = LIGHT["dentist"]; lit("dentist"); k.on(GROUND)
    with k.here(16.4, 7.4, yaw=215):                                         # the chair
        q = (0.20, 0.62, 0.62); k.T("white", mf.lathe([(0.42, 0.0), (0.38, 0.08), (0.13, 0.16), (0.13, 0.44)], 12), WHITE); k.bx("leather", 0.62, 0.16, 0.66, 0, 0.44, 0.0, q); k.bx("leather", 0.58, 0.92, 0.15, 0, 0.52, -0.52, q, rx=-34); k.bx("leather", 0.30, 0.24, 0.12, 0, 1.22, -0.98, q, rx=-30); k.bx("leather", 0.50, 0.12, 0.78, 0, 0.30, 0.62, q, rx=26); k.bx("steel", 0.46, 0.04, 0.30, 0, 0.10, 1.02, STEEL); [k.bx("white", 0.09, 0.07, 0.52, e * 0.38, 0.72, -0.12, WHITE) for e in (-1, 1)]
        k.T("white", rod((0.72, 0, -0.5), (0.72, 2.25, -0.5), 0.055), WHITE); k.T("steel", mf.tube([(0.72, 2.2, -0.5), (0.5, 2.45, -0.2), (0.05, 2.30, 0.10)], 0.028, 6, False), STEEL); surgeon_lamp(k, (0.02, 2.12, 0.12), 0.30, "#fff0f8", 2.3, 13.0, 6.0, 3, 16); k.bx("white", 0.55, 0.05, 0.34, 0.52, 1.02, 0.12, WHITE); [k.P(mf.tube([(0.62, 1.6, -0.45), (0.50 + 0.07 * i, 1.35, -0.1), (0.42 + 0.08 * i, 1.10, 0.10)], 0.010, 3, False), (0.15, 0.13, 0.16)) for i in range(4)]; k.T("white", mf.lathe([(0.04, 0.70), (0.17, 0.84), (0.18, 0.88), (0.14, 0.87)], 9).move(-0.62, 0, -0.1), WHITE); k.T("steel", rod((-0.62, 0, -0.1), (-0.62, 0.75, -0.1), 0.03), STEEL); k.block((0, 0.5, -0.05), (0.85, 1.0, 1.5), "metal chair")
    with k.here(19.0, 11.05, yaw=226):                                        # the tooth
        a = np.linspace(0, 2 * np.pi, 17)[:-1]; prof = [(0.0, 0.50), (0.46, 0.55), (0.74, 0.74), (0.86, 1.10), (0.82, 1.50), (0.66, 1.72)]; P_, I_ = [], []
        for r, y in prof:
            for t in a:
                w = 1 + 0.07 * math.cos(4 * t); P_.append((r * w * math.cos(t), y + (0.13 * math.cos(4 * t) if y > 1.6 else 0.0), 0.88 * r * w * math.sin(t)))
        b0 = len(P_); P_.append((0, 1.52, 0)); m = len(prof)
        for j in range(m - 1):
            for i in range(16):
                q = j * 16 + i, j * 16 + (i + 1) % 16, (j + 1) * 16 + (i + 1) % 16, (j + 1) * 16 + i; I_ += [(q[0], q[3], q[2]), (q[0], q[2], q[1])]
        I_ += [((m - 1) * 16 + i, b0, (m - 1) * 16 + (i + 1) % 16) for i in range(16)]; w = mf.Mesh(np.array(P_), np.array(I_), None, np.zeros((len(P_), 2))); k.P(w, (1.0, 0.97, 0.92))
        for ex, ez in ((-0.42, -0.36), (0.42, -0.36), (-0.42, 0.36), (0.42, 0.36)):
            k.P(mf.lathe([(0.05, 0.0), (0.17, 0.30), (0.27, 0.68)], 8, cap_ends=False).scale(1, 1, 0.9).move(ex, 0, ez), (0.98, 0.90, 0.78))
        k.P(mf.sphere(0.17, 9, 6).scale(1.1, 1.2, 0.45).move(0.30, 1.22, 0.62), (0.13, 0.09, 0.10)); k.glow(mf.box(0.09, 0.15, 0.02).move(0.30, 1.13, 0.705), "#ffd24a", 1.1); k.halo((0.30, 1.22, 0.76), 0.34, "#ffb040", 0.4)      # somebody lives in the hole
        k.block((0, 0.9, 0), (1.45, 1.8, 1.25), "stone tooth")
    k.lamp((17.7, 2.6, 9.8), "#fff0f8", 8.0, 5.0)
    with k.here(19.55, 6.55, y=0.0, roll=-9):                                # a brush for it
        k.bx("white", 0.09, 2.3, 0.15, 0, 0, 0, (0.95, 0.25, 0.45)); k.bx("white", 0.12, 0.72, 0.20, 0, 2.25, 0, (0.95, 0.25, 0.45)); [k.P(mf.box(0.24, 0.15, 0.15).move(-0.17, 2.30 + 0.17 * i, 0), ((0.95, 0.98, 1.0), (0.35, 0.80, 0.90))[i % 2]) for i in range(4)]
    k.block((19.5, 1.4, 6.55), (0.4, 2.8, 0.3), "wood brush")
    for x, z, yw in ((17.9, 2.84, 0), (17.75, 12.05, 180)):
        with k.here(x, z, yaw=yw):
            cabinet(k, 1.0, 1.95, 0.42, "cabinet" if yw == 0 else "drawerwood", (1.1, 0.86, 1.0))
    poster(k, "toothposter", 12.64, 2.1, 9.4, (1, 0, 0), 1.25); poster(k, "eyechart", 12.64, 1.9, 11.0, (1, 0, 0), 0.95); poster(k, "toothposter", 17.9, 2.7, 12.36, (0, 0, -1), 1.1) if False else None
    with k.here(13.18, 10.0, yaw=90):
        k.sofa(1.35, (0.75, 0.25, 0.45)); goods(k, 0, 0.62, 0.1)
    with k.here(17.7, 8.3, yaw=60):
        trolley(k, 0.75, 0.45); goods(k, 0, 0.98, 0)
    tube_lamp(k, 15.0, 9.6, 0, c, 15.0, 10.0, L=1.8); tube_lamp(k, 18.2, 5.2, 0, c, 15.0, 10.0, L=1.8); tube_lamp(k, 14.6, 5.0, 0, c, 10.0, 9.0); patch(k, (16.2, 7.2), 0, 5.0, 5.0, "#ffa8e8", 0.18); care(k, 14.3, 7.7)


def xray_halls(k):
    lit("e0", "d0"); k.on(GROUND); c = "#c0b0ff"
    for x in (14.4, 17.8):
        tube_lamp(k, x, 0.0, 90, c, 9.0, 9.0)
    k.bx("black", 0.34, 0.22, 0.12, 19.80, 3.05, -1.25, (1.5, 1.5, 1.5), ry=90); k.glow(mf.sphere(0.12, 8, 5).move(19.72, 3.36, -1.25), "#ff3a3a", 1.2); k.halo((19.6, 3.36, -1.25), 0.9, "#ff3040", 0.40, (1, 0, 0)); k.lamp((19.3, 3.3, -1.25), "#ff3a48", 7.0, 5.0)
    with k.here(18.85, 2.05, yaw=180):
        pew(k, 1.7, (0.7, 0.75, 0.7)); k.block((0, 0.23, 0), (1.7, 0.46, 0.4), "wood bench"); goods(k, 0.3, 0.55, 0.0)
    lightbox(k, "film:4", 16.3, 1.95, -2.36, (0, 0, 1), 1.1, 1.1, 0.05); k.lamp((16.3, 1.9, -1.6), "#90a8ff", 4.0, 4.0); poster(k, "bones", 14.0, 1.9, 2.36, (0, 0, -1), 0.9); k.card("radiator", (13.9, 0.5, 2.36), (0, 0, -1), 1.4, 0.75, off=0.06)
    d = "#ffd8a0"                                                            # the machine that sells jars
    with k.here(17.0, -12.75, yaw=270):
        k.bx("white", 1.10, 2.10, 0.70, 0, 0, 0, (0.85, 0.20, 0.18)); k.quad("props", (0, 1.05, 0.364), (0, 0, 1), 1.06, 2.06, uv=k.cells_["vend"], tint=(1.5, 1.45, 1.35)); k.halo((-0.1, 1.3, 0.6), 1.1, "#ffe6a0", 0.22); k.lamp((-0.1, 1.4, 0.75), "#ffe6a0", 11.0, 6.5); k.block((0, 1.05, 0), (1.10, 2.10, 0.70), "metal machine")
    globe(k, (15.0, 3.35, -12.5), d, 9.0, 9.0); poster(k, "sea", 13.9, 1.9, -14.86, (0, 0, 1), 1.0); care(k, 13.8, -11.6)
    with k.here(15.6, -14.4):
        k.bx("wood", 1.2, 0.45, 0.42, 0, 0, 0, (0.8, 0.9, 0.8)); k.block((0, 0.23, 0), (1.2, 0.46, 0.42), "wood box"); goods(k, 0, 0.55, 0)


def sheet_line(k, z, x0, x1, items, y=2.42):
    """Washing on a line along x: (middle, width, height, color, shadow?)."""
    k.T("black", rod((x0, y, z), (x1, y, z), 0.009)); [k.T("wood", rod((x, 0 if y < 3 else 0, z), (x, y + 0.06, z), 0.035)) for x in (x0, x1)]
    for (x, w, h, col, sh) in items:
        k.drape((x, y - 0.01, z), (1, 0, 0), (0, 0, 1), w, h, col, max(3, int(w / 0.42)), 0.0, 0.03); [k.bx("wood", 0.03, 0.09, 0.03, x + e * w * 0.42, y - 0.05, z) for e in (-1, 1)]
        if sh:
            for e in (-1, 1):
                k.quad("decal", (x, y - 1.05, z + e * 0.085), (0, 0, e), 1.85, 1.95, (0, 1, 0), k.decals["shadow"], np.array([1.5, 1.2, 0.9]))
            k.lamp((x, 1.6, z + 0.9), "#ffd9a0", 6.0, 4.0); k.lamp((x, 1.6, z - 0.9), "#ffd9a0", 6.0, 4.0)


def laundry(k):
    c = LIGHT["laundry"]; lit("laundry"); k.on(GROUND); W_ = "#f6efe0"
    sheet_line(k, -23.0, -2.6, 5.4, [(-1.5, 1.9, 1.85, W_, False), (1.6, 2.0, 1.95, "#fff6e4", True), (4.2, 1.7, 1.75, "#e8d8b8", False)]); sheet_line(k, -24.9, -3.4, 6.6, [(-2.2, 1.8, 1.8, "#ead9bc", False), (0.3, 1.8, 1.95, W_, False), (3.1, 2.1, 1.9, "#dfe8e4", False), (5.6, 1.2, 1.4, "#c8574a", False)])
    for i in range(7):                                                       # the washers
        with k.here(-3.4 + 1.42 * i, -26.95):
            k.bx("white", 1.22, 1.22, 0.80, 0, 0, 0, (1.0, 0.95, 0.86)); k.card("washer", (0, 0.61, 0.40), (0, 0, 1), 1.20, 1.20, off=0.008); k.block((0, 0.61, 0), (1.22, 1.22, 0.80), "metal washer")
            if i in (2, 5):
                k.glow(mf.disc(0.30, 12).rotate(x=90).move(0, 0.52, 0.425), ("#ffb03a", "#4ad8ff")[i == 5], 0.8); k.halo((0, 0.52, 0.5), 0.75, ("#ffb03a", "#4ad8ff")[i == 5], 0.36); k.lamp((0, 0.7, 1.0), ("#ffb03a", "#4ad8ff")[i == 5], 5.0, 4.0)
            if i in (1, 4):
                goods(k, 0, 1.32, 0)
    pipe(k, [(-4.0, 1.75, -27.2), (5.8, 1.75, -27.2), (5.8, 4.4, -27.2)], 0.06, (1.1, 0.9, 0.7)); g = np.random.default_rng(5)
    def pile(x, z):                                                          # what comes down the chute
        r = np.hypot((x + 6.25) / 1.55, (z + 23.6) / 1.55); return 1.05 * np.clip(1 - r ** 2, 0, 1) ** 0.8 - 0.02 + 0.10 * np.sin(x * 5 + z * 3) * (r < 0.85)
    heap(k, "plain", pile, -7.9, -4.6, -25.3, -21.9, 0.33, (0.52, 0.47, 0.40), "cloth heap", cell="crumple"); lie = lambda x, z: (x, np.maximum(pile(x, z), 0.0), z)      # noqa: E731
    wash = ("#f4ead6", "#efe6d4", "#cfdadc", "#f8f1e2", "#a83428", "#f0e4cc", "#2f8c84", "#f6eedc", "#d9c08a"); at = lambda a, r: (-6.25 + r * math.sin(math.radians(a)), -23.6 + r * math.cos(math.radians(a)))      # noqa: E731
    for i in range(9):                                                       # a skirt round the foot, a second one over it, both held at the top
        sheet(k, *at(i * 40 + 8, 1.17), i * 40 + 8 + g.uniform(-6, 6), 1.50, g.uniform(1.04, 1.14), lie, wash[i], 40 + i, gather=0.36, puff=0.040, up=0.018 + 0.040 * (i % 2))
    for i in range(7):
        sheet(k, *at(i * 51.4 + 30, 0.70), i * 51.4 + 30 + g.uniform(-14, 14), 1.34, g.uniform(1.05, 1.25), lie, wash[(i * 4 + 3) % 9], 50 + i, gather=0.50, puff=0.052, up=0.125 + 0.040 * (i % 2))
    for i, (a, r, yw, w, d, q) in enumerate(((20, 0.34, 70, 1.3, 1.0, "#f7efdf"), (150, 0.42, 200, 1.2, 1.0, "#dfe6e4"), (265, 0.38, 320, 1.0, 1.1, "#c8574a"), (90, 0.10, 130, 0.9, 0.8, "#fbf5e8"))):
        sheet(k, *at(a, r), yw, w, d, lie, q, 60 + i, gather=0.35, puff=0.070, up=0.215 + 0.035 * i)
    sheet(k, -7.75, -22.35, 305, 0.95, 1.25, lie, "#efe4cf", 71, gather=0.6, puff=0.06); sheet(k, -4.95, -24.95, 140, 0.8, 1.0, lie, "#9fb6be", 72, gather=0.55, puff=0.055)      # two that missed
    def rim(x, z):                                                           # over the edge of a cart and down its side
        X, Z = np.clip(x, -0.47, 0.47), np.clip(z, -0.58, 0.58); return X, 0.89 + 0.13 * np.clip(1 - (X / 0.47) ** 2, 0, 1) * np.clip(1 - (Z / 0.58) ** 2, 0, 1) - 1.0 * np.hypot(x - X, z - Z), Z
    for x, z, yw in ((-9.2, -21.2, 0), (-9.1, -26.2, 20), (7.0, -22.9, 0)):  # canvas carts
        with k.here(x, z, yaw=yw):
            k.P(mf.lathe([(0.52, 0.18), (0.64, 0.86)], 4, cap_ends=False, smooth=False).rotate(y=45).scale(0.95, 1, 1.2), (0.80, 0.72, 0.55), mat="cloth"); sheet(k, 0.16, -0.12, yw + 80, 1.15, 0.95, rim, "#f2e8d6", 80 + int(yw), gather=0.25, puff=0.035, up=0.01); sheet(k, -0.12, 0.22, yw + 10, 0.95, 1.0, rim, ("#b9c8ca", "#a83428")[yw > 0], 90 + int(yw), gather=0.3, puff=0.045, up=0.085); k.bx("steel", 0.74, 0.05, 0.96, 0, 0.13, 0, STEEL); k.block((0, 0.45, 0), (0.86, 0.9, 1.1), "cloth cart")
    for x, z in ((-7.6, -24.6), (-1.2, -22.0), (3.0, -25.9), (4.6, -22.0)):
        k.pendant((x, 3.45, z), 4.5, c, 15.0, 10.0, 0.32, "white", (1.4, 1.2, 0.9))
    care(k, -8.2, -24.0); care(k, 6.4, -25.4)


def kitchen(k):
    c = LIGHT["kitchen"]; lit("kitchen"); k.on(GROUND)
    with k.here(7.6, -15.0):                                                 # the soup
        k.T("black", mf.cylinder(0.80, 0.30, 14), (1.6, 1.5, 1.4)); m = mf.lathe([(0.82, 0.26), (0.72, 0.42)], 14, cap_ends=False); m.C[:, :3] = rgb("#ff8a2a"); k.B("glow", m); k.T("steel", mf.lathe([(0.55, 0.40), (0.86, 0.56), (0.92, 0.95), (0.92, 1.28), (0.98, 1.32), (0.90, 1.34), (0.86, 1.20)], 18, cap_ends=False), (1.35, 1.25, 1.0)); k.glow(mf.disc(0.88, 18).move(0, 1.22, 0), "#e8a428", 0.9); g = np.random.default_rng(3)
        [k.P(mf.sphere(q, 6, 4).scale(1, 0.6, 1).move(r * math.cos(a), 1.225, r * math.sin(a)), col) for a, r, q, col in ((0.4, 0.5, 0.10, (0.90, 0.35, 0.15)), (2.0, 0.6, 0.08, (0.30, 0.55, 0.20)), (3.5, 0.35, 0.09, (0.95, 0.90, 0.75)), (5.0, 0.62, 0.11, (0.90, 0.35, 0.15)), (4.2, 0.6, 0.07, (0.30, 0.55, 0.20)))]; k.P(mf.sphere(0.12, 9, 6).move(-0.15, 1.27, -0.42), (0.98, 0.97, 0.92)); k.P(mf.sphere(0.055, 7, 4).move(-0.15, 1.36, -0.46), (0.20, 0.45, 0.75))      # somebody's eye? an onion
        k.T("wood", rod((0.2, 1.1, 0.2), (0.75, 2.1, 0.55), 0.035)); [k.T("steel", mf.torus(0.12, 0.022, 8, 3).rotate(z=90).move(e * 0.99, 1.10, 0), STEEL) for e in (-1, 1)]; [steam(k, (0.4 * math.cos(a), 1.3, 0.4 * math.sin(a)), (0.75 * math.cos(a + 0.5), 3.9, 0.75 * math.sin(a + 0.5)), 0.30, 0.95, 0.24, "#fff2d0") for a in (0.0, 2.1, 4.2)]; k.lamp((0, 0.6, 1.3), "#ff8a2a", 5.0, 4.5); k.lamp((0, 0.6, -1.3), "#ff8a2a", 5.0, 4.5); k.block((0, 0.67, 0), (1.55, 1.34, 1.55), "metal kettle"); k.block((0, 0.67, 0), (1.95, 1.34, 0.85), "metal kettle"); k.block((0, 0.67, 0), (0.85, 1.34, 1.95), "metal kettle"); del g
    k.T("steel", mf.torus(1.15, 0.025, 20, 3).move(7.6, 3.30, -15.0), STEEL); [k.T("steel", rod((7.6 + 1.15 * math.cos(a), 3.3, -15.0 + 1.15 * math.sin(a)), (7.6 + 1.15 * math.cos(a), 4.5, -15.0 + 1.15 * math.sin(a)), 0.01)) for a in (0.5, 2.6, 4.7)]
    for i in range(9):                                                       # pans on a hoop above it
        a = i * 0.698; x, z = 7.6 + 1.15 * math.cos(a), -15.0 + 1.15 * math.sin(a); r = 0.13 + 0.05 * (i % 3); col = ((1.5, 0.75, 0.45), STEEL)[i % 2]; k.T("steel", rod((x, 3.28, z), (x, 2.95 - r, z), 0.013), col); k.T("steel", mf.lathe([(r, 0.0), (r * 1.05, 0.09)], 9).rotate(x=90, y=math.degrees(-a) + 90).move(x, 2.86 - r, z), col)
    with k.here(9.7, -18.75):                                                # a table for the night shift
        k.table(3.0, 0.95, 0.76, "wood", (1.1, 1.0, 0.8)); k.P(mf.box(3.02, 0.012, 0.97).move(0, 0.762, 0), (0.96, 0.93, 0.80)); [k.P(mf.box(0.30, 0.004, 0.97).move(-1.2 + 0.6 * i, 0.776, 0), (0.85, 0.35, 0.25)) for i in range(5)]
        for i in range(4):
            for e in (-1, 1):
                x = -1.12 + 0.75 * i; k.P(mf.lathe([(0.05, 0.0), (0.15, 0.025), (0.14, 0.028)], 9).move(x, 0.78, e * 0.29), (0.97, 0.97, 0.95)); k.P(mf.disc(0.075, 7).move(x, 0.802, e * 0.29), (0.90, 0.60, 0.20)) if (i, e) != (2, 1) else None
        for i in range(4):
            with k.here(-1.12 + 0.75 * i, 0.80, yaw=180 + (0, 6, -30, 4)[i]):
                k.chair((1.1, 1.0, 0.8), (0.75, 0.60, 0.20))
        [k.candle((x, 0.78, 0), 0.18, power=2.0) for x in (-0.75, 0.75)]; goods(k, 0.0, 0.88, 0.0)
    for i, cell in enumerate(("oven", "oven", "drawerwood")):                # stoves
        with k.here(8.75 + 1.12 * i, -10.68, yaw=180):
            k.bx("white", 1.08, 0.92, 0.72, 0, 0, 0, (1.0, 0.98, 0.86)); k.card(cell, (0, 0.46, 0.36), (0, 0, 1), 1.0, 0.86, off=0.008); k.quad("props", (0, 0.925, 0), (0, 1, 0), 1.0, 0.68, (0, 0, -1), k.cells_["stove"]) if i < 2 else None; k.block((0, 0.46, 0), (1.08, 0.92, 0.72), "metal stove")
            if i == 0:
                k.T("steel", mf.lathe([(0.17, 0.0), (0.19, 0.26), (0.19, 0.30)], 10).move(0.22, 0.93, 0), (1.5, 0.8, 0.5)); [k.glow(octa((0.22 + 0.15 * math.cos(a), 0.95, 0.15 * math.sin(a)), 0.03), "#4a9aff", 1.2) for a in (0.5, 1.8, 3.2, 4.6)]; steam(k, (0.22, 1.25, 0), (0.3, 2.6, 0.1), 0.12, 0.45, 0.2)
            if i == 2:
                goods(k, 0, 1.02, 0)
    with k.here(3.15, -18.9, yaw=90):                                        # the ice box: it is open, and it is snowing in there
        k.bx("white", 1.1, 1.95, 0.75, 0, 0, 0, (0.92, 1.0, 0.98)); k.glow(mf.box(0.90, 1.60, 0.01).move(0, 0.2, 0.378), "#bfe6ff", 0.9); [k.bx("steel", 0.9, 0.02, 0.02, 0, 0.6 + 0.4 * i, 0.39, STEEL) for i in range(3)]; [k.P(mf.sphere(0.09 + 0.02 * (i % 2), 6, 4).move(-0.3 + 0.2 * (i % 4), 0.70 + 0.4 * (i // 4), 0.36), ((0.9, 0.3, 0.2), (0.95, 0.8, 0.3), (0.3, 0.6, 0.3))[i % 3]) for i in range(8)]; k.halo((0, 1.0, 0.6), 1.0, "#a8dcff", 0.30); k.lamp((0, 1.2, 0.9), "#a8dcff", 7.0, 5.0); k.block((0, 0.98, 0), (1.1, 1.96, 0.78), "metal box")
    with k.here(10.0, -12.5):                                                # a rack of loaves
        [k.T("steel", rod((x, 0.05, z), (x, 1.95, z), 0.018), STEEL) for x in (-0.36, 0.36) for z in (-0.30, 0.30)]; [k.bx("steel", 0.74, 0.02, 0.62, 0, 0.25 + 0.33 * i, 0, STEEL) for i in range(6)]; k.P(mf.box(0.60, 1.6, 0.05).move(0, 0.26, 0), (0.62, 0.52, 0.30))
        [k.P(mf.sphere(0.5, 7, 4).scale(0.20, 0.17, 0.50).move(-0.22 + 0.22 * q, 0.32 + 0.33 * i, 0), np.array((0.88, 0.58, 0.28)) * (0.85 + 0.08 * ((i + q) % 3))) for i in range(5) for q in range(3) if (i * 3 + q) % 5 != 4]; k.block((0, 0.98, 0), (0.74, 1.96, 0.62), "metal rack")
    with k.here(3.35, -11.1, yaw=90):
        k.shelf(1.5, 2.0, 0.40, cell="cabinet", tint=(1.2, 1.1, 0.8))
    for x, z in ((5.2, -13.2), (10.2, -12.6), (5.2, -17.6), (9.8, -17.4)):
        k.pendant((x, 3.3, z), 4.5, c, 12.0, 9.5, 0.30, "white", (1.4, 1.35, 1.0))
    k.bx("steel", 0.10, 2.4, 0.10, 10.2, 0, -17.3, STEEL); k.bx("steel", 0.10, 2.4, 0.10, 12.3, 0, -17.3, STEEL); k.bx("steel", 2.2, 0.10, 0.12, 11.25, 2.36, -17.3, STEEL); care(k, 4.4, -14.2); k.round_card("clock", (12.32, 2.8, -11.6), (-1, 0, 0), 0.38, 18)


def boiler(k):
    c = LIGHT["boiler"]; lit("boiler"); k.on(GROUND); cop = (1.35, 0.78, 0.50)
    with k.here(-9.72, -12.45, yaw=90):                                      # the organ that heats the house
        k.bx("black", 3.7, 0.36, 1.35, 0, 0, 0.62, (1.7, 1.4, 1.3)); k.bx("steel", 3.5, 1.25, 1.10, 0, 0.36, 0.55, (1.05, 0.62, 0.44)); k.bx("brass", 3.64, 0.10, 1.22, 0, 1.58, 0.57, (1.1, 1.0, 0.8))
        for e in (-1, 1):                                                    # fire doors
            m = mf.lathe([(0.001, 0.0), (0.34, 0.0)], 12).rotate(x=90).move(e * 1.18, 0.92, 1.115); k.glow(m, "#ff7a1e", 1.1); k.T("brass", mf.torus(0.37, 0.05, 14, 4).rotate(x=90).move(e * 1.18, 0.92, 1.12), (1.2, 1.0, 0.7)); [k.T("black", rod((e * 1.18 + q, 0.60, 1.14), (e * 1.18 + q, 1.24, 1.14), 0.020), (1.5, 1.2, 1.1)) for q in (-0.18, 0.0, 0.18)]; k.halo((e * 1.18, 0.92, 1.25), 0.9, "#ff6a1e", 0.40); k.lamp((e * 1.18, 0.95, 1.7), "#ff6a1e", 15.0, 7.0); patch(k, (e * 1.18, 2.4), 0, 1.7, 2.6, "#ff6a1e", 0.34)
        k.bx("wood", 1.35, 0.16, 0.50, 0, 0.92, 1.28, (1.1, 0.8, 0.6)); k.quad("props", (0, 1.095, 1.30), (0, 1, 0), 1.24, 0.36, (0, 0, -1), k.cells_["pianokeys"]); k.quad("props", (0, 1.36, 1.10), (0, 0, 1), 1.24, 0.30, uv=k.cells_["gauges"]); [k.T("brass", mf.cylinder(0.035, 0.06, 7).rotate(x=90).move(-0.8 + 0.16 * i, 1.36, 1.14)) for i in (0, 1, 9, 10)]
        with k.here(0.0, 1.95):
            k.bx("wood", 1.0, 0.07, 0.34, 0, 0.46, 0, (1.1, 0.8, 0.6)); [k.bx("wood", 0.07, 0.46, 0.30, e * 0.42, 0, 0, (1.1, 0.8, 0.6)) for e in (-1, 1)]; k.block((0, 0.26, 0), (1.0, 0.52, 0.34), "wood bench")
        n = 13
        for i in range(n):                                                   # pipes: a wave of heights
            x = -1.68 + 3.36 * i / (n - 1); h = 1.35 + 1.30 * abs(math.cos(i / (n - 1) * math.pi)) ** 1.4; r = 0.070 + 0.045 * abs(math.cos(i / (n - 1) * math.pi)); k.T("steel", mf.lathe([(0.035, 0.0), (r, 0.24), (r, h), (r * 1.12, h + 0.04)], 9, cap_ends=False).move(x, 1.66, 0.45), cop); k.P(mf.box(r * 1.1, 0.09, 0.02).move(x, 1.96, 0.45 + r), (0.05, 0.03, 0.03)); k.P(mf.disc(r, 8).move(x, 1.66 + h, 0.45), (0.06, 0.03, 0.03))
            if i % 4 == 0:
                steam(k, (x, 1.70 + h, 0.45), (x + 0.1, 4.45, 0.7), 0.08, 0.36, 0.26, "#ffd0b0")
        k.block((0, 0.85, 0.60), (3.7, 1.7, 1.3), "metal boiler"); k.block((0, 2.6, 0.45), (3.6, 1.9, 0.35), "metal pipes"); goods(k, 0.2, 0.62, 1.95)
    for i, (y, z) in enumerate(((4.15, -10.6), (3.85, -10.95), (4.25, -19.4))):
        pipe(k, [(-9.8, y, z), (-2.7, y, z)], 0.11 - 0.02 * i, cop, 7)
    pipe(k, [(-3.1, 4.15, -11.2), (-3.1, 4.15, -17.5), (-3.1, 0.2, -17.5)], 0.09, cop, 7); handwheel(k, (-3.1, 1.45, -17.38), (0, 0, 1), 0.24)
    k.T("steel", mf.lathe([(0.55, 0.0), (0.62, 0.10), (0.62, 1.75), (0.42, 2.10), (0.10, 2.18)], 14).move(-3.45, 0, -18.9), (1.05, 0.66, 0.48)); [k.T("brass", mf.torus(0.63, 0.03, 14, 3).move(-3.45, y, -18.9)) for y in (0.45, 1.10, 1.70)]; pipe(k, [(-3.45, 2.1, -18.9), (-3.45, 4.2, -18.9), (-3.45, 4.25, -19.4)], 0.12, cop, 7); k.block((-3.45, 1.05, -18.9), (1.1, 2.1, 1.1), "metal tank"); k.round_card("gauges", (-3.62, 1.45, -18.28), (-0.25, 0, 1), 0.20, 12)
    def coal(x, z):
        r = np.hypot((x + 9.0) / 1.25, (z + 19.2) / 1.25); return 0.85 * np.clip(1 - r, 0, 1) - 0.02
    heap(k, "plain", coal, -9.85, -7.75, -19.85, -17.95, 0.35, (0.30, 0.27, 0.30), "gravel coal", cell="crumple"); k.rubble((-8.4, 0.0, -18.6), 10, 1.0, 4, sizes=(0.08, 0.2), mat="concrete", tint=(0.26, 0.23, 0.24))
    k.pendant((-5.6, 3.1, -16.6), 4.5, c, 17.0, 9.5, 0.32, "black", (1.6, 1.2, 1.0)); k.pendant((-5.2, 3.1, -12.6), 4.5, c, 17.0, 9.5, 0.32, "black", (1.6, 1.2, 1.0)); k.decal((-6.8, 0, -13.6), (0, 1, 0), 2.4, "soot", (0, 0, 1)); k.lamp((-6.4, 1.7, -15.4), "#ff9a5a", 11.0, 8.0); k.lamp((-5.0, 2.4, -18.2), "#ffb070", 9.0, 6.0); care(k, -5.6, -14.8)


def service_halls(k):
    lit("s0", "c0"); k.on(GROUND); c = "#ffc070"
    for z in (-12.0, -15.0, -18.2):
        k.pendant((0.0, 3.4, z), 4.5, c, 8.0, 8.5, 0.28, "white", (1.3, 1.1, 0.8), halo=0.7)
    [pipe(k, [(x, 4.22, -10.3), (x, 4.22, -19.7)], r, t, 6) for x, r, t in ((-2.05, 0.11, (1.2, 0.72, 0.5)), (-1.72, 0.07, (0.9, 1.0, 0.95)), (2.05, 0.09, (1.0, 0.9, 0.8)))]
    with k.here(-1.95, -17.0, yaw=90):                                       # supper, forgotten
        trolley(k, 1.0, 0.5, 0.86, dress=0); [k.P(mf.sphere(0.5, 9, 5).scale(0.34, 0.30, 0.34).move(-0.28 + 0.52 * i, 0.89, 0), (0.86, 0.88, 0.90)) for i in range(2)]; [k.P(mf.lathe([(0.14, 0.0), (0.17, 0.02)], 9).move(-0.28 + 0.52 * i, 0.33, 0), (0.95, 0.94, 0.9)) for i in range(2)]; goods(k, 0, 1.05, 0)
    k.decal((0.6, 0, -13.2), (0, 1, 0), 1.7, "damp", (0, 0, 1)); poster(k, "cat", -2.36, 1.9, -11.4, (1, 0, 0), 0.8); poster(k, "handposter", 2.36, 1.9, -18.8, (-1, 0, 0), 0.9)
    w = "#ffe0b0"; globe(k, (-11.3, 3.3, -13.0), w, 9.0, 9.0); globe(k, (-11.3, 3.3, -18.0), w, 9.0, 9.0)
    with k.here(-10.75, -19.2, yaw=300):                                     # the mop that nobody holds
        k.T("steel", mf.lathe([(0.17, 0.0), (0.22, 0.32), (0.235, 0.34)], 10), STEEL); k.P(mf.disc(0.20, 9).move(0, 0.28, 0), (0.22, 0.32, 0.34)); k.T("wood", rod((0.05, 0.1, 0.0), (0.16, 1.62, 0.10), 0.018)); [k.P(rod((0.05, 0.36, 0), (0.05 + 0.16 * math.cos(a), 0.12, 0.16 * math.sin(a)), 0.030), (0.86, 0.82, 0.70)) for a in np.arange(6) * 1.05]; k.block((0, 0.2, 0), (0.45, 0.4, 0.45), "metal bucket")
    k.card("steeldoor", (-10.14, 1.12, -12.2), (-1, 0, 0), 1.12, 2.24, off=0.03); care(k, -11.4, -14.6)


def ward(k):
    c = LIGHT["ward"]; lit("ward"); k.on(GROUND); col = ("#8ab0a0", "#c88a5a", "#8ab0a0", "#c86a5a")
    for i, z in enumerate((-7.7, -4.1, -0.5, 3.1)):
        with k.here(-26.25, z, yaw=90):
            cot(k, blanket=((0.44, 0.62, 0.66), (0.72, 0.34, 0.26), (0.44, 0.62, 0.66), (0.80, 0.62, 0.30))[i], lump=i == 1); goods(k, 0, 0.82, 0.3) if i == 2 else None
            with k.here(0.86, -0.72):
                k.nightstand((1.0, 0.9, 0.75)); k.block((0, 0.32, 0), (0.5, 0.64, 0.42), "wood stand")
                if i == 2:                                                   # the one that is switched on
                    k.table_lamp(0.64, "#ffcf6a", 13.0, 6.5)
                elif i != 1:
                    bunch(k, 0, 0, 0.42, "bouquet:%d" % (i % 3), y=0.64)
        if i < 3:
            moon_window(k, -27.36, 2.75, z + 1.75, (1, 0, 0)); k.light_beam((-27.1, 3.2, z + 1.75), (-24.2, 0.1, z + 1.55), 0.45, 0.75, "#9fbcff", 0.17, 0.03, 2)
    for i, x in enumerate((-19.35, -22.7)):
        with k.here(x, -8.75):
            cot(k, blanket=((0.80, 0.62, 0.30), (0.44, 0.62, 0.66))[i], lump=i == 0)
    for i, (x, z, yw, w, sh) in enumerate(((-25.9, -5.9, 0, 2.6, True), (-25.9, -2.3, 0, 2.6, False), (-25.9, 1.35, 0, 2.6, True), (-21.0, -8.6, 90, 2.4, False))):
        curtain(k, x, z, yw, w, ("#e8dcb8", "#cfd8b8", "#e8dcb8", "#d8b890")[i], shadow=sh, folds=5)
    with k.here(-22.4, -3.6):                                                # a stove in the middle of the night
        k.T("black", mf.lathe([(0.36, 0.0), (0.30, 0.16), (0.42, 0.36), (0.44, 0.90), (0.34, 1.12), (0.12, 1.20)], 12), (1.7, 1.5, 1.4)); k.T("black", rod((0, 1.15, 0), (0, 4.5, 0), 0.085), (1.7, 1.5, 1.4)); k.glow(mf.box(0.30, 0.22, 0.02).move(0, 0.52, 0.435), "#ff8a2a", 1.2); k.glow(mf.box(0.02, 0.22, 0.30).move(0.435, 0.52, 0), "#ff8a2a", 1.2); k.halo((0, 0.62, 0.55), 0.8, "#ff8a2a", 0.35); k.lamp((0.5, 0.7, 1.0), "#ff9a3a", 8.0, 5.0); k.lamp((1.0, 0.7, -0.6), "#ff9a3a", 6.0, 5.0); k.block((0, 0.6, 0), (0.86, 1.2, 0.86), "metal stove")
        [k.T("brass", mf.torus(0.45, 0.02, 12, 3).move(0, y, 0)) for y in (0.36, 0.90)]
    with k.here(-20.6, -1.0, yaw=250):
        wheelchair(k, (0.52, 0.22, 0.16)); k.block((0, 0.45, 0), (0.6, 0.9, 0.8), "metal chair")
    with k.here(-18.25, -4.0, yaw=270):
        k.dresser(1.6, 0.95, 0.5, 3, (1.1, 0.95, 0.75), (1,)); goods(k, 0, 1.05, 0)
    with k.here(-23.9, -1.8, yaw=20):
        k.stool(0.5, (0.7, 0.3, 0.2))
    for x, z in ((-20.6, -6.6), (-24.0, -6.4), (-20.6, 1.4), (-24.4, 3.6), (-20.4, -2.6)):
        globe(k, (x, 3.25, z), c, 9.0, 9.0, 0.19)
    care(k, -21.4, 2.6); care(k, -23.6, -5.6); poster(k, "moonposter", -17.64, 2.6, -8.4, (-1, 0, 0), 1.0)


def nurse(k):
    c = LIGHT["nurse"]; lit("nurse"); k.on(GROUND)
    k.bx("wood", 0.12, 2.10, 3.9, -10.24, 1.28, -7.35, (1.1, 1.0, 0.8)); k.card("calls", (-10.32, 2.33, -7.35), (-1, 0, 0), 3.7, 1.90, mat="screen", off=0.02); [k.lamp((-11.3, 2.3, z), q, 8.0, 6.0) for z, q in ((-6.3, "#ffb050"), (-8.4, "#a0ff70"))]; k.halo((-10.6, 2.3, -7.35), 2.0, "#ffd070", 0.16, (1, 0, 0)); patch(k, (-11.6, -7.3), 0, 3.0, 4.4, "#ffc060", 0.20)
    with k.here(-13.9, -4.3, yaw=0):                                         # the desk, a horseshoe
        for (x, z, w, d) in ((0, 0.95, 3.0, 0.62), (-1.22, 0.05, 0.56, 1.3), (1.22, 0.05, 0.56, 1.3)):
            k.bx("wood", w, 0.98, d, x, 0, z, (1.1, 1.05, 0.85)); k.bx("white", w + 0.10, 0.06, d + 0.10, x, 0.98, z, (0.62, 0.80, 0.55)); k.block((x, 0.52, z), (w + 0.05, 1.04, d + 0.05), "wood desk")
        k.table_lamp(1.04, "#f2ffd8", 11.0, 6.5, -0.9, 0.95); k.table_lamp(1.04, "#f2ffd8", 8.0, 6.0, 1.25, -0.3)
        with k.here(0.45, 0.95, y=1.04, yaw=170, pitch=-66):
            k.card("phone", (0, 0.12, 0.05), (0, 0, 1), 0.34, 0.34)
        k.P(mf.box(0.42, 0.05, 0.32).move(-0.2, 1.04, 0.92), (0.95, 0.93, 0.85)); k.P(mf.box(0.40, 0.04, 0.30).rotate(y=12).move(-0.2, 1.09, 0.92), (0.85, 0.35, 0.25)); goods(k, 1.2, 1.12, 0.35)
        with k.here(0.1, -0.15, yaw=200):
            k.chair((1, 0.9, 0.7), (0.30, 0.50, 0.25))
    k.drape((-17.28, 2.95, -1.5), (0, 0, 1), (1, 0, 0), 1.3, 2.1, "#c8d8a0", 4, 0.1); k.block((-17.28, 1.9, -1.5), (0.10, 2.1, 1.2), "cloth curtain")
    with k.here(-16.55, -9.45):
        cabinet(k, 1.3, 1.95, 0.45, "cabinet", (0.92, 1.1, 0.84)); goods(k, 0, 2.15, 0)
    k.drape((-13.7, 2.95, -0.24), (1, 0, 0), (0, 0, -1), 1.2, 2.1, "#c8d8a0", 3, 0.1); k.block((-13.7, 1.9, -0.24), (1.1, 2.1, 0.10), "cloth curtain"); k.picture_frame((-17.36, 2.0, -8.6), (1, 0, 0), 0.7, 0.7, "cat"); k.round_card("clock", (-14.6, 3, -0.18), (0, 0, -1), 0.43, 18)
    for x, z in ((-15.6, -7.3), (-12.0, -2.0), (-15.8, -2.2), (-12.6, -6.4)):
        globe(k, (x, 3.3, z), work(c, 0.72), 9.0, 8.5)
    care(k, -15.6, -7.0)


def dayroom(k):
    c = LIGHT["dayroom"]; lit("dayroom"); k.on(GROUND)
    with k.here(-21.75, 9.6, yaw=90):                                        # the piano plays to them
        w = (0.55, 0.30, 0.24); k.bx("wood", 1.75, 1.32, 0.42, 0, 0, -0.32, w); k.bx("wood", 1.85, 0.07, 0.50, 0, 1.32, -0.30, w); k.bx("wood", 1.75, 0.16, 0.42, 0, 0.60, 0.06, w); k.quad("props", (0, 0.775, 0.10), (0, 1, 0), 1.60, 0.26, (0, 0, -1), k.cells_["pianokeys"]); [k.bx("wood", 0.10, 0.60, 0.12, e * 0.80, 0, 0.18, w) for e in (-1, 1)]; k.quad("props", (0, 1.0, -0.105), (0, 0, 1), 0.7, 0.36, uv=k.cells_["paper"]); [k.candle((e * 0.62, 1.39, -0.25), 0.18, power=3.0) for e in (-1, 1)]; k.block((0, 0.7, -0.2), (1.8, 1.4, 0.75), "wood piano")
        with k.here(0.1, 0.78, yaw=170):
            k.stool(0.5, (0.55, 0.12, 0.16))
    k.rug(5.2, 3.6, "rug", (1.1, 0.95, 0.95), x=-17.6, z=9.0)
    for i, (x, z, yw) in enumerate(((-18.7, 7.3, 312), (-17.6, 8.3, 288), (-17.3, 9.6, 270), (-17.7, 10.9, 252), (-19.0, 11.5, 226))):
        with k.here(x, z, yaw=yw):
            wheelchair(k, ((0.62, 0.20, 0.20), (0.18, 0.34, 0.46), (0.62, 0.20, 0.20), (0.40, 0.34, 0.16), (0.18, 0.34, 0.46))[i]); k.block((0, 0.45, -0.05), (0.62, 0.9, 0.8), "metal chair")
            if i in (1, 3):
                k.P(mf.box(0.46, 0.05, 0.40).move(0, 0.52, 0.0), ((0.85, 0.75, 0.45), (0.70, 0.30, 0.30))[i == 3]); k.P(mf.box(0.46, 0.34, 0.04).move(0, 0.20, 0.22), ((0.80, 0.70, 0.40), (0.64, 0.26, 0.26))[i == 3])
            if i == 2:
                k.balloon((0.22, 1.75, -0.2), (0.95, 0.20, 0.25), 1.1)
    with k.here(-16.1, 7.35, yaw=308):
        k.folding_screen(1.45, 2.05, "#c88a78", 3)
    for x in (-20.6, -17.8):
        k.night_window((x, 2.25, 12.24), (0, 0, -1), 1.2, 2.3, "nightwin", "#a8504a", style="wood", tint=(1.2, 1.0, 0.85)); k.lamp((x, 2.4, 11.4), "#8fb0ff", 5.0, 5.0)
    with k.here(-10.85, 8.4, yaw=270):
        k.sofa(2.1, (0.62, 0.26, 0.26)); goods(k, 0.4, 0.62, 0.1)
    with k.here(-14.6, 9.4):
        k.round_table(0.55, 0.72, "#e8c8a8"); k.P(mf.box(0.36, 0.02, 0.36).rotate(y=20).move(0, 0.73, 0), (0.20, 0.14, 0.10)); goods(k, 0.1, 0.84, 0)
        [k.P(mf.cylinder(0.018, 0.05, 5).move(-0.10 + 0.07 * (i % 4), 0.75, -0.10 + 0.07 * (i // 4)), ((0.95, 0.9, 0.8), (0.4, 0.1, 0.1))[i % 2]) for i in range(9)]
        for a in (30, 210):
            with k.here(0.85 * math.sin(math.radians(a)), 0.85 * math.cos(math.radians(a)), yaw=a + 180):
                k.chair((1.1, 0.9, 0.8), (0.60, 0.25, 0.22))
    with k.here(-10.8, 6.0, yaw=270):
        k.tv(0.7, "moonshow", 6.0, "#a8c0ff", (1.1, 0.8, 0.7)); k.block((0, 0.3, 0), (0.75, 0.6, 0.55), "wood set")
    for x, z in ((-20.2, 7.4), (-16.6, 7.0), (-12.6, 9.6), (-16.8, 11.2)):
        globe(k, (x, 3.3, z), c, 11.0, 9.0, 0.19)
    care(k, -12.6, 10.6); poster(k, "sea", -16.2, 2.1, 5.14, (0, 0, 1), 1.1)


def ward_halls(k):
    lit("w0"); k.on(GROUND); c = "#ffe6b0"
    for x in (-15.9, -11.9):
        globe(k, (x, 3.3, 2.5), c, 9.5, 9.0)
    with k.here(-11.75, 4.66, yaw=180):
        k.dresser(1.5, 0.85, 0.34, 2, (1.1, 0.95, 0.75)); bunch(k, -0.4, 0, 0.55, "bouquet:0", y=0.88); goods(k, 0.35, 0.96, 0)
    k.picture_frame((-16.2, 2.0, 4.86), (0, 0, -1), 0.95, 0.95, "moonposter"); k.picture_frame((-14.75, 2.0, 0.14), (0, 0, 1), 0.7, 0.7, "poppyposter"); k.card("radiator", (-12.5, 0.48, 0.14), (0, 0, 1), 1.8, 0.75, off=0.06)


# ---- upstairs
def gallery(k):
    c = LIGHT["gallery"]; lit("gallery"); k.on(UPPER)
    k.bx("wood", 1.5, 0.34, 6.0, -8.95, 0, 26.4, (0.8, 0.85, 0.95)); k.block((-8.95, 0.17, 26.4), (1.5, 0.34, 6.0), "wood step"); n = 0
    skins = ((0.88, 0.85, 0.80), (0.55, 0.42, 0.34), (0.92, 0.88, 0.80), (0.72, 0.60, 0.50)); coats = ((0.14, 0.20, 0.30), (0.42, 0.14, 0.18), (0.20, 0.34, 0.32), (0.80, 0.80, 0.78), (0.14, 0.20, 0.30), (0.46, 0.36, 0.16), (0.20, 0.34, 0.32))
    for r, (x, y) in enumerate(((-6.9, 0.0), (-8.7, 0.34))):
        for i in range(4):
            z = 24.3 + 1.32 * i
            with k.here(x, z, y=y, yaw=90):
                q = (0.48, 0.12, 0.16); k.bx("leather", 0.60, 0.13, 0.50, 0, 0.38, 0.02, q); k.bx("leather", 0.60, 0.66, 0.12, 0, 0.46, -0.28, q, rx=-10); [k.bx("wood", 0.06, 0.64, 0.50, e * 0.36, 0, -0.02, (0.7, 0.7, 0.8)) for e in (-1, 1)]; k.block((0, 0.45, -0.1), (0.76, 0.9, 0.6), "cloth seat") if (r, i) != (0, 2) else k.block((0, 0.26, 0.0), (0.76, 0.52, 0.56), "cloth seat")
                if (r, i) == (0, 2):                                         # this one is waiting for you
                    k.light_beam((0, 4.1 - y, 0), (0, 0.45, 0), 0.12, 0.55, "#fff2c0", 0.40, 0.08, 3); k.lamp((0, 4.0 - y, 0), "#fff2c0", 26.0, 6.0, (0, 0, 0), 22.0); goods(k, 0, 0.64, 0.05); continue
                figure(k, "sit", skins[(i + r) % 4], coats[n % 7], None, None, ((-0.18, 1.02, 0.42), (0.18, 1.02, 0.42)) if n != 3 else ((-0.10, 1.40, 0.36), (0.10, 1.40, 0.36)), (0, 4, -6, 0)[i], 8); n += 1
    for x, z in ((-7.6, 28.2), (-7.4, 24.2), (-6.6, 21.4), (2.6, 21.25)):
        tube_lamp(k, x, z, 90 if x > 0 else 0, c, 12.0, 9.5, L=1.6)
    with k.here(-9.42, 21.4, yaw=90):
        k.bx("wood", 1.6, 0.90, 0.40, 0, 0, 0, (0.8, 0.85, 0.95)); k.T("brass", mf.lathe([(0.03, 0.0), (0.06, 0.12), (0.12, 0.30), (0.30, 0.46)], 12, cap_ends=False).rotate(x=62).move(0, 1.02, 0.0)); k.block((0, 0.45, 0), (1.6, 0.9, 0.4), "wood desk")
    for z in (22.75, 29.75):                                                 # the curtain is open tonight
        k.drape((-5.32, 4.15, z), (0, 0, 1), (-1, 0, 0), 0.9, 4.0, "#5a1626", 4, 0.25)
    k.lamp((-5.6, 2.2, 26.4), "#8ff4ff", 6.0, 6.0); care(k, -2.6, 21.2); poster(k, "eyeposter", -9.86, 2.2, 23.0, (1, 0, 0), 1.0); patch(k, (-6.0, 26.4), 0, 2.0, 6.0, "#8ff4ff", 0.22)


def recovery(k):
    c = LIGHT["recovery"]; lit("recovery"); k.on(UPPER); pal = ("#6affc0", "#ffe25a", "#ff8ac0", "#6affc0", "#7ac8ff", "#c8ff6a")
    pts = ((-8.9, 18.7), (-7.9, 19.4), (-7.4, 18.2), (-8.7, 13.4), (-7.7, 14.1), (-6.7, 13.3), (-2.9, 14.4), (-3.4, 19.3), (-1.0, 15.6), (-0.7, 19.4), (-2.6, 18.3), (-6.6, 15.4), (-9.4, 14.4), (-1.9, 13.2))
    for i, (x, z) in enumerate(pts):                                         # a forest of drip stands
        drip(k, x, z, pal[i % 6], 1.85 + 0.55 * ((i * 5) % 4) / 3, 2, power=(5.0 if i % 2 == 0 else 0.0)); patch(k, (x, z), 0, 1.7, 1.7, pal[i % 6], 0.16) if i % 2 == 0 else None
    for x, b in ((-8.95, (0.40, 0.78, 0.66)), (-1.35, (0.92, 0.80, 0.42))):
        with k.here(x, 18.72 if x < -5 else 17.0, yaw=180 if x < -5 else 180):
            pass
    with k.here(-4.4, 14.1, yaw=90):
        cot(k, blanket=(0.40, 0.78, 0.66)); goods(k, 0, 0.82, 0.3)
    with k.here(-8.6, 17.0 + 0.9, yaw=90):
        pass
    with k.here(-1.65, 18.85, yaw=180):
        cot(k, blanket=(0.92, 0.80, 0.42), lump=True)
    with k.here(-9.35, 18.9, yaw=135):
        k.chair((1.1, 1.1, 1.1), (0.2, 0.55, 0.45), "white"); k.block((0, 0.45, 0), (0.45, 0.9, 0.5), "wood chair")
    with k.here(-7.2, 19.55, yaw=180):
        cabinet(k, 1.1, 1.95, 0.42, "cabinet", (0.8, 1.1, 0.95)); goods(k, 0, 2.15, 0)
    moon_window(k, -4.6, 2.3, 19.86, (0, 0, -1), 1.1, 2.2, "steel", STEEL, 5.0)
    k.drape((-4.10, 3.05, 12.92), (1, 0, 0), (0, 0, 1), 1.75, 2.3, "#8ad8c0", 5, 0.1); k.block((-4.10, 1.9, 12.92), (1.7, 2.3, 0.10), "cloth curtain")
    for x, z in ((-7.6, 15.4), (-2.6, 16.4)):
        tube_lamp(k, x, z, 0, c, 13.0, 10.0, L=1.8)
    care(k, -8.6, 16.2)


def lungs(k):
    c = LIGHT["lungs"]; lit("lungs"); k.on(UPPER)
    for i, z in enumerate((23.95, 22.15, 20.45)):                            # the three machines
        live = i == 1
        with k.here(10.65, z, yaw=90):                                       # +z of the machine is east
            t = ((0.62, 0.74, 0.86), (0.36, 0.62, 0.92), (0.62, 0.74, 0.86))[i]; body = mf.lathe([(0.001, -1.02), (0.40, -1.02), (0.54, -0.92), (0.54, 0.80), (0.46, 0.92), (0.001, 0.92)], 14).rotate(x=90).move(0, 0.98, 0); k.T("white", body, t)
            for v in (-0.70, -0.05, 0.60):
                k.T("steel", mf.torus(0.555, 0.028, 16, 3).rotate(x=90).move(0, 0.98, v), STEEL)
            for e in (-1, 1):
                for v in (-0.38, 0.28):                                      # portholes: a light burns inside the one that breathes
                    n = np.array([e * math.cos(0.5), math.sin(0.5), 0]); p_ = np.array([0, 0.98, v]) + n * 0.545; M = frame(p_, n, (0, 0, 1)); k.B("glow" if live else "plain", mf.disc(0.135, 10).rotate(x=90).move(0, 0, 0.012).transform(M), rgb("#bfe4ff") if live else (0.05, 0.08, 0.12)); k.T("brass", mf.torus(0.15, 0.026, 12, 3).rotate(x=90).transform(M))
                k.T("steel", rod((e * 0.36, 0.0, -0.62), (e * 0.30, 0.52, -0.62), 0.030), STEEL); k.T("steel", rod((e * 0.36, 0.0, 0.62), (e * 0.30, 0.52, 0.62), 0.030), STEEL)
            k.bx("steel", 0.66, 0.05, 1.6, 0, 0.16, 0, STEEL)
            for q in range(4):                                               # bellows
                k.T("leather", mf.lathe([(0.30, 0.0), (0.38, 0.05), (0.30, 0.10)], 12, cap_ends=False).rotate(x=90).move(0, 0.98, 0.94 + 0.10 * q), (0.50, 0.18, 0.16))
            k.P(mf.disc(0.30, 12).rotate(x=90).move(0, 0.98, 1.34), (0.20, 0.08, 0.08)); k.P(mf.torus(0.19, 0.05, 12, 4).rotate(x=90).move(0, 1.02, -1.04), (0.14, 0.12, 0.14)); k.bx("steel", 0.44, 0.03, 0.44, 0, 0.84, -1.24, STEEL); k.pillow(0, 0.87, -1.24, w=0.42, d=0.40)
            k.quad("plain", (0, 1.62, -1.22), (0, -0.6, 0.6), 0.34, 0.26, tint=(0.55, 0.72, 0.86)); [k.T("steel", rod((e * 0.18, 1.3, -1.02), (e * 0.18, 1.72, -1.30), 0.010), STEEL) for e in (-1, 1)]; k.quad("props", (0, 1.62, 0.2), (0, 1, 0), 0.3, 0.3, uv=k.cells_["gauges"]) if False else None
            k.round_card("gauges", (0.0, 1.56, 0.1), (0, 1, -0.2), 0.16, 10); k.block((0, 0.80, -0.05), (1.08, 1.55, 1.9), "metal lung"); k.block((0, 0.80, 1.1), (0.7, 1.0, 0.5), "metal lung")
            if live:
                k.halo((0, 1.2, 0), 1.5, "#7ac0ff", 0.26, (1, 0, 0)); steam(k, (0, 1.05, -1.1), (0.0, 1.9, -2.0), 0.12, 0.50, 0.34, "#d8ecff"); k.lamp((0, 1.8, 0), "#7ac0ff", 14.0, 6.0); k.lamp((0.9, 1.0, 0), "#7ac0ff", 5.0, 4.0); k.lamp((-0.9, 1.0, 0), "#7ac0ff", 5.0, 4.0)
    with k.here(9.0, 12.98):
        cabinet(k, 1.1, 1.95, 0.42, "cabinet", (0.8, 0.9, 1.2)); goods(k, 0, 2.15, 0)
    with k.here(11.7, 13.4, yaw=315):
        k.sofa(1.5, (0.18, 0.28, 0.48)); goods(k, 0, 0.62, 0.1)
    with k.here(6.1, 18.75):
        pass
    with k.here(8.0, 24.55, yaw=180):
        k.bx("steel", 1.6, 1.0, 0.5, 0, 0, 0, (0.7, 0.85, 1.1)); [k.card("gauges", (-0.4 + 0.8 * e, 0.62, 0.25), (0, 0, 1), 0.62, 0.62) for e in (0, 1)]; k.block((0, 0.5, 0), (1.6, 1.0, 0.5), "metal desk"); goods(k, 0, 1.10, 0)
    for x, z in ((8.0, 22.6), (8.0, 18.2), (8.2, 14.4), (11.2, 16.6)):
        tube_lamp(k, x, z, 0, work(c, 0.76), 17.0, 10.0, L=1.8)
    drip(k, 5.75, 14.6, "#7ac8ff"); care(k, 7.0, 20.0); patch(k, (8.4, 22.1), 0, 3.6, 5.6, c, 0.22)


def upper_surgery_halls(k):
    lit("n1", "a1", "b1"); k.on(UPPER); c = "#c8f4ff"
    tube_lamp(k, 2.5, 14.6, 0, c, 8.0, 9.0); tube_lamp(k, 2.5, 18.2, 0, c, 8.0, 9.0)
    with k.here(4.15, 19.2, yaw=205):                                        # it came up here on its own
        wheelchair(k); k.block((0, 0.45, -0.05), (0.62, 0.9, 0.8), "metal chair")
    k.quad("props", (4.86, 1.7, 13.7), (-1, 0, 0), 0.8, 0.8, uv=k.cells_["moonposter"], off=0.016); poster(k, "handposter", 0.14, 1.75, 15.7, (1, 0, 0), 0.8) if False else None
    b = "#d8ecff"; globe(k, (13.9, 3.3, 14.2), b, 9.0, 9.0); globe(k, (13.9, 3.3, 20.0), b, 10.0, 9.0); k.night_window((15.4, 2.25, 22.36), (0, 0, -1), 1.2, 2.3, "nightwin", None, style="steel", tint=STEEL); k.lamp((15.4, 2.4, 21.6), "#8fb0ff", 5.0, 5.0)
    with k.here(12.98, 22.0):
        k.palm(1.6, True, (1, 1, 1), 7)
    poster(k, "sea", 12.64, 1.95, 15.6, (1, 0, 0), 1.0); care(k, 13.7, 16.6)
    d = "#e4f0d8"; globe(k, (-12.5, 3.3, 15.0), d, 11.0, 9.0)
    with k.here(-14.2, 16.55, yaw=90):                                       # mattresses nobody wants back
        for i in range(6):
            k.P(mf.box(0.92, 0.17, 1.5).rotate(y=(i * 37) % 9 - 4).move(0.03 * (i % 3), 0.18 * i, 0), ((0.86, 0.84, 0.74), (0.72, 0.80, 0.78), (0.88, 0.80, 0.66))[i % 3])
        k.block((0, 0.54, 0), (0.95, 1.08, 1.5), "cloth mattress"); goods(k, 0, 1.18, 0)


def records(k):
    c = LIGHT["records"]; lit("records"); k.on(UPPER)
    for i, x in enumerate((15.0, 17.5, 20.0, 22.5)):                         # shelves on rails, with ship's wheels
        z = -7.75
        with k.here(x, z):
            k.bx("steel", 0.62, 2.45, 3.4, 0, 0.10, 0, (0.62, 0.62, 0.82)); [k.card("folders", (e * 0.31, 1.30, -0.85 + 1.7 * q), (e, 0, 0), 1.66, 2.30, off=0.012, tint=(1.0, 0.98, 1.1)) for e in (-1, 1) for q in (0, 1)]; [k.bx("steel", 0.72, 0.05, 0.06, 0, v, 1.70, (0.8, 0.8, 1.0)) for v in (0.10, 2.52)]
            k.T("brass", mf.torus(0.34, 0.028, 16, 4).rotate(x=90).move(0, 1.30, 1.84), (1.2, 1.0, 0.8)); [k.T("brass", rod((-0.42 * math.cos(a), 1.30 - 0.42 * math.sin(a), 1.84), (0.42 * math.cos(a), 1.30 + 0.42 * math.sin(a), 1.84), 0.016), (1.2, 1.0, 0.8)) for a in (0.2, 1.25, 2.3)]; k.T("brass", mf.cylinder(0.07, 0.18, 8).rotate(x=90).move(0, 1.30, 1.70)); k.block((0, 1.28, 0), (0.62, 2.56, 3.4), "metal shelf")
        [k.bx("steel", 0.05, 0.02, 1.0, x + e * 1.0, 0, z + 1.2, STEEL) for e in ()]
    for v in (-8.9, -6.6):
        k.bx("steel", 11.6, 0.025, 0.09, 18.9, 0, v, (1.2, 1.2, 1.3))
    def drift(x, z):                                                         # the avalanche
        r = np.hypot((x - 24.3) / 2.1, (z - 1.7) / 2.6); return 1.55 * np.clip(1 - r, 0, 1) ** 0.85 - 0.02 + 0.07 * np.sin(x * 4 + z * 5) * (r < 0.9)
    heap(k, "plain", drift, 21.9, 24.86, -1.2, 2.36, 0.42, (0.66, 0.63, 0.66), "cloth paper", cell="crumple"); g = np.random.default_rng(8)
    for i in range(21):
        x, z = 22.25 + 2.3 * ((i * 0.618) % 1.0), -0.75 + 3.0 * (i + 0.5) / 21; y = float(drift(np.array(x), np.array(z))); e = 0.25; n = unit(np.array([float(drift(np.array(x - e), np.array(z)) - drift(np.array(x + e), np.array(z))), 2 * e, float(drift(np.array(x), np.array(z - e)) - drift(np.array(x), np.array(z + e)))])); k.decal((x, max(y, 0) + 0.06, z), n, 1.15, "papers", (0, 0, 1), float(g.uniform(0, 360)))
    for x, z, w in ((21.2, 0.6, 1.5), (22.6, -4.4, 1.6), (16.2, -4.2, 1.7), (13.8, -5.9, 1.5), (18.8, -6.9, 1.4)):
        k.decal((x, 0, z), (0, 1, 0), w, "papers", (0, 0, 1), x * 40)
    with k.here(24.4, 1.9, yaw=225, y=0.55, pitch=24):
        k.shelf(1.5, 2.0, 0.40, cell="folders", tint=(0.8, 0.8, 1.0), solid=False)
    with k.here(24.45, -4.6, yaw=270):
        k.dresser(1.7, 1.25, 0.6, 4, (0.8, 0.8, 1.0), (1, 2)); goods(k, 0, 1.36, 0)
    with k.here(13.2, -7.4, yaw=90):
        k.table(1.4, 0.7, 0.78, "wood", (0.8, 0.8, 0.9)); k.table_lamp(0.78, "#d0c0ff", 8.0, 6.0, -0.4, 0); goods(k, 0.25, 0.90, 0)
    for x, z in ((13.8, -5.0), (16.25, -7.6), (18.75, -7.6), (21.25, -7.6), (17.6, -3.9), (22.0, 1.0), (23.8, -7.6), (24.0, -3.4)):
        k.pendant((x, 3.35, z), 4.5, c, 17.0, 9.0, 0.28, "black", (1.5, 1.5, 1.9))
    care(k, 18.8, -5.1); care(k, 21.0, 1.6)


def limbs(k):
    c = LIGHT["limbs"]; lit("limbs"); k.on(UPPER)                            # everything points west, at the lamp in the chapel
    with k.here(17.35, 7.55, yaw=270):
        k.bx("wood", 1.3, 0.42, 1.3, 0, 0, 0, (0.9, 0.7, 0.7)); k.bx("brass", 1.36, 0.05, 1.36, 0, 0.42, 0); k.T("steel", rod((0, 0.45, -0.2), (0, 1.55, -0.2), 0.07), STEEL)
        with k.here(0, -0.75, y=1.62, roll=0, pitch=-6):
            hand(k, 2.25, (0.86, 0.58, 0.40))
        k.block((0, 0.21, 0), (1.3, 0.42, 1.3), "wood plinth"); k.block((0, 1.62, 0.0), (1.0, 0.55, 2.2), "wood hand")
    k.light_beam((17.3, 4.4, 7.5), (17.0, 0.4, 7.5), 0.25, 1.35, "#ffd0ee", 0.28, 0.04, 3); k.lamp((17.0, 4.2, 7.5), "#ffd8f0", 28.0, 8.0, (17.0, 0, 7.5), 34.0)
    with k.here(19.42, 5.4, yaw=270):                                        # the bench
        k.table(3.6, 0.80, 0.90, "wood", (0.95, 0.78, 0.72))
        for i in range(4):
            with k.here(-1.35 + 0.80 * i, -0.05, y=0.98, yaw=(4, -5, 2, 0)[i]):
                hand(k, 0.46, ((0.90, 0.62, 0.42), (0.55, 0.36, 0.26), (0.92, 0.70, 0.50), (0.90, 0.40, 0.55))[i], i != 2)
        goods(k, 1.45, 1.02, 0.1)
    for y in (1.35, 1.95):                                                   # shelves of them
        k.bx("wood", 3.6, 0.05, 0.40, 17.6, y - 0.10, 12.12, (0.95, 0.78, 0.72))
        for i in range(5):
            with k.here(16.25 + 0.68 * i, 12.10, y=y + 0.02, yaw=270):
                hand(k, 0.44, ((0.90, 0.62, 0.42), (0.60, 0.40, 0.28), (0.94, 0.74, 0.56))[(i * 2 + int(y * 10)) % 3], True)
    for i in range(6):                                                       # and some on strings
        x, z, y = 14.2 + 0.95 * i, 9.9 + 0.35 * math.sin(i * 2.2), 2.65 + 0.22 * math.cos(i * 1.7)
        with k.here(x, z, y=y, yaw=270 + (i * 13) % 11 - 5):
            hand(k, 0.44, ((0.94, 0.74, 0.56), (0.60, 0.40, 0.28), (0.90, 0.45, 0.60))[i % 3], True)
        k.T("black", rod((x, y, z), (x, 4.5, z), 0.006))
    for i in range(3):                                                       # legs in a rack
        with k.here(13.05, 9.0 + 0.45 * i):
            q = ((0.90, 0.62, 0.42), (0.60, 0.40, 0.28), (0.94, 0.74, 0.56))[i]; k.T("wood", mf.lathe([(0.055, 0.10), (0.075, 0.42), (0.060, 0.50), (0.10, 0.86), (0.11, 1.0)], 8), np.asarray(q) * 1.5); k.T("wood", mf.sphere(0.5, 7, 4).scale(0.28, 0.14, 0.12).move(0.07, 0.07, 0), np.asarray(q) * 1.5); k.T("brass", mf.torus(0.075, 0.012, 9, 3).move(0, 0.47, 0))
    k.bx("wood", 0.40, 0.06, 1.6, 12.98, 1.02, 9.45, (0.95, 0.78, 0.72)); k.block((13.0, 0.5, 9.45), (0.4, 1.0, 1.5), "wood rack"); poster(k, "handposter", 19.86, 2.2, 8.9, (-1, 0, 0), 1.3); poster(k, "handposter", 12.64, 2.4, 3.9, (1, 0, 0), 0.9)
    for x, z in ((14.8, 5.0), (18.2, 4.6), (14.8, 9.6), (18.0, 10.6)):
        k.pendant((x, 3.40, z), 4.5, c, 15.0, 9.5, 0.30, "white", (1.4, 1.1, 1.3))
    care(k, 14.4, 6.4); k.decal((16.0, 0, 5.4), (0, 1, 0), 1.4, "damp", (0, 0, 1), tint=1.4)


def upper_xray_halls(k):
    lit("e1", "d1"); k.on(UPPER); c = "#c0b0ff"
    for x in (14.4, 17.8):
        tube_lamp(k, x, 0.0, 90, c, 9.0, 9.0)
    with k.here(19.35, 1.9, yaw=250):
        wheelchair(k, (0.30, 0.20, 0.40), 0.5)
    lightbox(k, "film:1", 15.9, 1.95, -2.36, (0, 0, 1), 1.1, 1.1, 0.05); lightbox(k, "film:7", 14.4, 1.95, -2.36, (0, 0, 1), 1.1, 1.1, 0.05); k.lamp((15.1, 1.9, -1.6), "#90a8ff", 6.0, 4.5); poster(k, "eyeposter", 15.4, 1.9, 2.36, (0, 0, -1), 0.9)
    d = "#ffd8a0"; globe(k, (15.0, 3.35, -12.5), d, 10.0, 9.0)
    k.card("phone", (17.36, 1.55, -12.4), (-1, 0, 0), 0.62, 0.62, off=0.05); k.P(mf.tube([(17.26, 1.35, -12.6), (17.2, 0.8, -12.7), (17.22, 0.62, -12.66), (17.2, 0.45, -12.7)], 0.012, 4, False), (0.06, 0.06, 0.07)); k.P(rod((17.2, 0.45, -12.78), (17.2, 0.28, -12.62), 0.035), (0.06, 0.06, 0.07))      # off the hook
    with k.here(15.2, -14.45):
        k.sofa(1.7, (0.42, 0.34, 0.20)); goods(k, 0, 0.62, 0.1)
    care(k, 13.8, -11.4); poster(k, "bones", 17.36, 2.0, -14.2, (-1, 0, 0), 0.8)


def pharmacy(k):
    c = LIGHT["pharmacy"]; lit("pharmacy"); k.on(UPPER)
    with k.here(6.25, -16.05):                                               # the jar, and what lives in it
        w, d, h = 2.3, 2.1, 2.7
        for x in (-w / 2, w / 2):
            for z in (-d / 2, d / 2):
                k.T("steel", rod((x, 0, z), (x, h, z), 0.040), (0.7, 0.95, 0.75))
        for v in (0.06, 1.35, h):
            [k.T("steel", rod((-w / 2, v, z), (w / 2, v, z), 0.022), (0.7, 0.95, 0.75)) for z in (-d / 2, d / 2)]; [k.T("steel", rod((x, v, -d / 2), (x, v, d / 2), 0.022), (0.7, 0.95, 0.75)) for x in (-w / 2, w / 2)]
        for e in (-1, 1):
            for v in (0.70, 2.02):
                for q in (-0.5, 0.5):
                    for f in (-1, 1):
                        k.quad("decal", (q * w / 2, v, e * d / 2), (0, 0, f), w / 2, 1.30, uv=k.decals["mesh"]); k.quad("decal", (e * w / 2, v, q * d / 2), (f, 0, 0), d / 2, 1.30, uv=k.decals["mesh"])
        k.bx("wood", 0.9, 0.70, 0.9, 0, 0, 0, (0.7, 0.8, 0.6)); k.bx("brass", 0.98, 0.05, 0.98, 0, 0.70, 0); m = mf.lathe([(0.001, 0.0), (0.42, 0.0), (0.47, 0.08), (0.47, 0.92), (0.34, 1.10), (0.32, 1.16)], 16, cap_ends=False); m.C[:, :3] = rgb("#5aff70"); m.C[:, 3] = np.where(m.P[:, 1] < 0.95, 0.50, 0.22); k.beams.append(k._in(m.move(0, 0.76, 0))); k.T("brass", mf.lathe([(0.34, 0.0), (0.37, 0.03), (0.37, 0.12), (0.10, 0.20), (0.10, 0.28)], 14).move(0, 1.90, 0)); k.T("brass", mf.torus(0.47, 0.02, 16, 3).move(0, 0.80, 0))
        t = np.linspace(math.radians(70), math.radians(330), 9); A = [(0.27 * math.cos(a), 0.27 * math.sin(a)) for a in t]; B_ = [(0.10 + 0.20 * math.cos(a), 0.05 + 0.20 * math.sin(a)) for a in np.linspace(math.radians(62), math.radians(338), 9)][::-1]; k.glow(mf.prism([(-u, v) for u, v in A + B_], 0.12).rotate(x=90, z=14).move(0, 1.28, 0.06), "#f6ffc0", 1.15); [k.glow(octa(q, 0.028), "#eaffb0", 1.2) for q in ((0.22, 1.05, 0.1), (-0.25, 1.55, 0.0), (0.12, 1.62, -0.14), (-0.18, 0.98, -0.12), (0.28, 1.40, -0.1))]
        k.halo((0, 1.35, 0), 1.7, c, 0.42); k.lamp((0, 1.9, 1.35), c, 22.0, 9.0); k.lamp((0, 1.9, -1.0), c, 10.0, 6.0); k.lamp((1.4, 1.6, 0), c, 14.0, 7.0); k.lamp((-1.4, 1.6, 0), c, 12.0, 7.0); k.block((0, h / 2, 0), (w, h, d), "metal cage"); patch(k, (0, 0), 0, 5.0, 4.6, c, 0.26)
    for x, z, yw, w in ((9.6, -10.45, 180, 2.8), (3.6, -10.45, 180, 1.8), (9.0, -17.1, 0, 1.7)):
        with k.here(x, z, yaw=yw):
            k.shelf(w, 2.35, 0.42, cell="bottles", tint=(0.8, 1.15, 0.8))
    with k.here(11.9, -11.3, yaw=270):
        cabinet(k, 1.2, 1.5, 0.45, "drawerwood", (0.8, 1.0, 0.75)); goods(k, 0, 1.70, 0)
    with k.here(9.1, -13.35 + 1.0, yaw=0):
        k.table(1.7, 0.7, 0.90, "wood", (0.85, 1.0, 0.8)); k.T("brass", rod((0.35, 0.9, 0), (0.35, 1.35, 0), 0.015)); k.T("brass", rod((0.05, 1.33, 0), (0.65, 1.27, 0), 0.012)); [k.T("brass", mf.lathe([(0.02, 0.0), (0.11, 0.03)], 8, cap_ends=False).move(x, y, 0)) for x, y in ((0.07, 1.10), (0.63, 1.04))]; [k.bottle(-0.6 + 0.13 * i, 0.90, 0.1, col, 0.26) for i, col in enumerate(((0.2, 0.7, 0.3), (0.7, 0.5, 0.1), (0.2, 0.7, 0.3), (0.5, 0.2, 0.6)))]; goods(k, 0.0, 1.0, -0.15)
    for x, z in ((3.8, -12.4), (9.6, -15.2), (11.0, -12.6)):
        k.pendant((x, 3.35, z), 4.5, "#e6ffdc", 12.0, 9.0, 0.28, "white", (0.8, 1.3, 0.8))
    care(k, 8.9, -14.4)


def linen(k):
    c = LIGHT["linen"]; lit("linen"); k.on(UPPER); g = np.random.default_rng(6); W_ = ((0.97, 0.94, 0.86), (0.90, 0.92, 0.92), (0.95, 0.88, 0.74), (0.72, 0.82, 0.86), (0.86, 0.52, 0.42))
    def tower(x, z, h, w=0.9, d=0.7):                                        # folded sheets, up to the ceiling
        y = 0.10; k.bx("ply", w + 0.1, 0.10, d + 0.1, x, 0, z, (0.8, 0.7, 0.6)); raw = type(k).quad
        while y < h - 0.05:                                                  # a few bundles, each a little out of line, painted as folded sheets
            q = min(g.uniform(0.45, 0.85), h - y); q = q if h - y - q > 0.25 else h - y; e = g.uniform(-0.03, 0.03, 2); w1, d1 = w * g.uniform(0.94, 1.0), d * g.uniform(0.94, 1.0); tint = np.array((1.24, 1.26, 1.28)) * g.uniform(0.90, 1.0)
            with k.here(x + e[0], z + e[1], y=y, yaw=float(g.uniform(-4, 4))):
                for s, (n, a) in enumerate((((0, 0, 1), w1), ((1, 0, 0), d1), ((0, 0, -1), w1), ((-1, 0, 0), d1))):
                    c_ = k.cells_["linen:%d" % int(g.integers(2))]; v0 = g.uniform(0, 1 - q / 1.8); hv = c_[3] - c_[1]; raw(k, "props", np.asarray(n, float) * ((d1 if s % 2 == 0 else w1) / 2) + [0, q / 2, 0], n, a, q, (0, 1, 0), (c_[0], c_[1] + hv * v0, c_[2], c_[1] + hv * (v0 + q / 1.8)), tint)
                raw(k, "props", (0, q, 0), (0, 1, 0), w1, d1, (0, 0, 1), k.cells_["crumple"], tint)
            y += q
        k.block((x, y / 2, z), (w, y, d), "cloth sheets")
    for x, z, h in ((-9.62, -11.0, 3.3), (-9.62, -11.9, 2.4), (-9.62, -16.2, 3.8), (-9.62, -17.1, 2.9), (-9.62, -18.0, 3.5), (-7.5, -15.0, 1.2), (-7.5, -17.0, 3.9), (-7.5, -17.8, 2.2), (-2.88, -18.9, 3.4), (-7.5, -10.75, 1.1), (-9.62, -24.3, 3.6), (-3.5, -24.6, 2.8), (-2.5, -24.6, 3.9), (1.9, -24.6, 3.0), (0.9, -24.6, 1.1)):
        tower(x, z, h, *((0.46, 0.80) if x < -9 or x == -2.88 else (0.9, 0.50) if z < -24 else (0.9, 0.7)))
    goods(k, -7.5, 1.42, -15.0); goods(k, -7.5, 1.34, -10.75)
    with k.here(CHUTE[0], CHUTE[1]):                                         # the mouth of the chute
        for a, yw in ((0, 0), (0, 90), (0, 180), (0, 270)):
            with k.here(0, 0, yaw=yw):
                if yw != 90:
                    k.bx("steel", 2.4, 0.38, 0.06, 0, 0, 1.16, (1.25, 1.0, 0.7), rx=-14); k.T("brass", rod((-1.2, 0.40, 1.22), (1.2, 0.40, 1.22), 0.035))
        P_, I_ = [], []                                                      # a sheet on its way down
        for i in range(9):
            t = i / 8; zz, yy, w = (-2.3 + 2.0 * min(t / 0.6, 1.0) + 0.9 * max(0, (t - 0.6) / 0.4) ** 2 * 0.3, 0.06 + 0.42 * math.exp(-((t - 0.42) / 0.16) ** 2) - 3.2 * max(0, (t - 0.55) / 0.45) ** 1.4, 1.55 - 0.9 * t)
            for j in range(5):
                P_.append(((j / 4 - 0.5) * w, yy + 0.05 * math.sin(j * 2.2 + i), zz))
        for i in range(8):
            for j in range(4):
                b = i * 5 + j; I_ += [(b, b + 5, b + 6), (b, b + 6, b + 1)]
        m = mf.Mesh(np.array(P_), np.array(I_), None, np.zeros((len(P_), 2))); m.C[:, :3] = np.array((0.98, 0.95, 0.88)) * (0.8 + 0.2 * np.cos(np.arange(45) * 2.2)[:, None]); k.B("cloth", m)
        k.lamp((0, -0.9, 0), "#ffb050", 9.0, 5.0); k.halo((0, -0.6, 0), 1.0, "#ffb050", 0.4, (0, 1, 0.01)); k.light_beam((0, -1.0, 0), (0, 2.4, 0), 0.9, 0.7, "#ffc070", 0.20, 0.0, 3)
    for x, z in ((-7.8, -12.6), (-4.6, -17.6), (-7.9, -20.9), (-3.4, -22.0), (0.6, -22.4), (-4.4, -12.6)):
        k.pendant((x, 3.35, z), 4.5, c, 14.0, 9.5, 0.30, "white", (1.4, 1.2, 0.9))
    k.lamp((CHUTE[0], 2.6, CHUTE[1]), c, 8.0, 6.0); care(k, -4.3, -14.0); care(k, -1.0, -22.4)


def upper_service_halls(k):
    lit("s1", "c1"); k.on(UPPER); c = "#ffc070"
    for z in (-12.0, -15.0, -18.2):
        k.pendant((0.0, 3.4, z), 4.5, c, 8.0, 8.5, 0.28, "white", (1.3, 1.1, 0.8), halo=0.7)
    pipe(k, [(-2.05, 4.22, -10.3), (-2.05, 4.22, -19.7)], 0.10, (1.2, 0.72, 0.5), 6)
    with k.here(1.95, -18.9, yaw=270):
        k.shelf(1.5, 2.0, 0.40, cell="case", tint=(1.1, 1.0, 0.8))
    with k.here(-1.95, -13.2, yaw=90):
        trolley(k, 0.95, 0.5); goods(k, 0, 1.0, 0)
    k.quad("props", (2.36, 1.9, -11.6), (-1, 0, 0), 0.8, 0.8, uv=k.cells_["cat"], off=0.016)
    w = "#ffe0b0"; globe(k, (-11.3, 3.3, -12.6), w, 9.0, 9.0); globe(k, (-11.3, 3.3, -17.6), w, 9.0, 9.0); k.round_card("clock", (-14.82, 2.6, -11.2), (1, 0, 0), 0.43, 18); care(k, -11.2, -16.4)
    with k.here(-10.55, -19.3, yaw=300):
        k.chair((1.1, 1.0, 0.8), (0.55, 0.35, 0.20)); k.block((0, 0.45, 0), (0.45, 0.9, 0.5), "wood chair")


def children(k):
    c = LIGHT["children"]; lit("children"); k.on(UPPER); wall = -27.25
    def flat(pts, col, d, glow=False):                                       # painted on the west wall: (z, y) points
        P_ = np.array([(wall + d, y, z) for z, y in pts]); m0 = P_.mean(0); Q = np.concatenate([[m0], P_]); n = len(pts); m = mf.Mesh(Q, np.array([(0, 1 + i, 1 + (i + 1) % n) for i in range(n)]), None, np.zeros((n + 1, 2)))
        m = m if m.N[:, 0].mean() > 0 else m.flip(); (k.glow(m, col, 1.0) if glow else k.P(m, col))
    disc = lambda z, y, r, n=22, sq=1.0: [(z + r * math.cos(a), y + r * sq * math.sin(a)) for a in np.arange(n) * 2 * math.pi / n]                              # noqa: E731
    flat([(1.1, 0.95), (8.9, 0.95), (8.9, 4.40), (1.1, 4.40)], (0.12, 0.17, 0.42), 0.010); flat([(1.1, 0.95), (8.9, 0.95), (8.9, 1.45), (7.4, 1.75), (5.6, 1.40), (3.6, 1.80), (1.1, 1.35)], (0.16, 0.36, 0.34), 0.018)
    flat(disc(5.0, 2.85, 1.66, 30), (0.36, 0.38, 0.62), 0.024); flat(disc(5.0, 2.85, 1.42, 30), "#fff0b0", 0.032, True); flat(disc(4.45, 3.35, 0.24), "#f0d890", 0.038, True); flat(disc(5.75, 2.20, 0.30), "#f0d890", 0.038, True); flat(disc(5.65, 3.60, 0.17), "#f0d890", 0.038, True)
    for e in (-1, 1):                                                        # it sleeps
        q = [(5.0 + e * 0.50 + 0.26 * math.cos(a), 2.95 - 0.14 * math.sin(a)) for a in np.linspace(0, math.pi, 7)]; flat(q + [(z, y + 0.065) for z, y in q[::-1]], "#5a4030", 0.044, True); flat(disc(5.0 + e * 0.88, 2.58, 0.17), "#ffb0a0", 0.040, True)
    q = [(5.0 + 0.30 * math.cos(a), 2.46 - 0.17 * math.sin(a)) for a in np.linspace(0, math.pi, 7)]; flat(q + [(z, y + 0.06) for z, y in q[::-1]], "#5a4030", 0.044, True)
    for z, y, r in ((1.9, 3.7, 0.22), (2.6, 2.3, 0.15), (8.1, 3.6, 0.24), (7.6, 2.3, 0.14), (3.0, 4.0, 0.12), (7.2, 4.1, 0.12), (1.6, 2.7, 0.12), (8.5, 2.7, 0.13)):
        flat([(z + r * (1 if i % 2 == 0 else 0.42) * math.sin(i * math.pi / 5), y + r * (1 if i % 2 == 0 else 0.42) * math.cos(i * math.pi / 5)) for i in range(10)], "#ffe9a0", 0.030, True)
    k.lamp((-25.6, 2.8, 5.0), "#fff0b0", 22.0, 9.0); k.halo((-27.1, 2.85, 5.0), 2.6, "#fff0b0", 0.30, (1, 0, 0)); patch(k, (-25.6, 5.0), 0, 3.4, 5.6, "#fff0b0", 0.24)
    for i, x in enumerate((-25.9, -23.6, -21.3)):                            # three small beds
        with k.here(x, 8.95, yaw=180, scale=0.86):
            cot(k, blanket=((0.90, 0.42, 0.34), (0.30, 0.56, 0.74), (0.94, 0.76, 0.32))[i], lump=i == 1, chart=False)
            if i == 0:                                                       # somebody left a friend
                f = (0.62, 0.40, 0.24); k.P(mf.sphere(0.15, 7, 5).move(0, 0.80, -0.35), f); k.P(mf.sphere(0.115, 7, 5).move(0, 1.03, -0.35), f); [k.P(mf.sphere(0.05, 5, 4).move(e * 0.09, 1.13, -0.36), f) for e in (-1, 1)]; [k.P(mf.sphere(0.07, 5, 4).move(e * 0.13, 0.72, -0.20), f) for e in (-1, 1)]; k.P(mf.sphere(0.05, 5, 4).move(0, 1.0, -0.25), (0.86, 0.70, 0.50)); [k.P(octa((e * 0.042, 1.06, -0.245), 0.014), (0.05, 0.04, 0.04)) for e in (-1, 1)]
    with k.here(-24.6, 1.5, yaw=48):                                         # the rocking horse
        w = (0.92, 0.90, 0.84); r_ = (0.82, 0.20, 0.18)
        for e in (-1, 1):
            q = [(e * 0.20, 0.06 + 0.42 * (1 - math.cos(a)), 0.95 * math.sin(a)) for a in np.linspace(-0.85, 0.85, 8)]; k.T("wood", mf.tube(q, 0.035, 5, False), (1.5, 0.45, 0.40)); [k.P(rod((e * 0.13, 0.72, z), (e * 0.20, 0.16, z * 1.5), 0.042), w) for z in (-0.30, 0.30)]
        k.P(mf.sphere(0.5, 10, 6).scale(0.40, 0.42, 0.95).move(0, 0.84, 0), w); k.P(rod((0, 0.92, 0.36), (0, 1.32, 0.58), 0.115), w); k.P(mf.sphere(0.5, 8, 5).scale(0.20, 0.22, 0.42).rotate(x=28).move(0, 1.36, 0.70), w); [k.P(mf.cone(0.035, 0.12, 5).move(e * 0.06, 1.44, 0.56), w) for e in (-1, 1)]; [k.P(octa((e * 0.098, 1.40, 0.68), 0.022), (0.05, 0.04, 0.05)) for e in (-1, 1)]; k.P(mf.box(0.05, 0.52, 0.12).move(0, -0.26, 0).rotate(x=-28).move(0, 1.22, 0.42), (0.20, 0.12, 0.10)); k.P(mf.box(0.34, 0.07, 0.36).move(0, 1.02, -0.04), r_); k.P(rod((0, 0.90, -0.44), (0, 0.46, -0.66), 0.045), (0.20, 0.12, 0.10)); k.T("brass", rod((-0.16, 1.24, 0.52), (0.16, 1.24, 0.52), 0.016)); k.block((0, 0.65, 0), (0.50, 1.3, 1.3), "wood horse")
    for i, (x, z, s_, col) in enumerate(((-20.2, 1.4, 0.42, (0.86, 0.26, 0.22)), (-19.75, 1.15, 0.42, (0.22, 0.48, 0.72)), (-19.98, 1.28, 0.42, (0.92, 0.72, 0.24)), (-20.75, 0.9, 0.30, (0.26, 0.58, 0.42)))):
        y = 0.42 if i == 2 else 0.0; k.P(mf.box(s_, s_, s_).rotate(y=17 * i).move(x, y, z), col); k.quad("props", (x, y + s_ + 0.004, z), (0, 1, 0), s_ * 0.8, s_ * 0.8, (0.3, 0, 1), k.cells_[("moonposter", "cat", "sea", "eyeposter")[i]])
    k.block((-20.0, 0.42, 1.28), (0.8, 0.84, 0.62), "wood blocks"); goods(k, -20.0, 0.98, 1.28)
    for i in range(7):                                                       # a mobile of stars and moons
        a = i * 0.898; x, z, y = -22.6 + 0.95 * math.cos(a), 5.8 + 0.95 * math.sin(a), 3.05 - 0.28 * (i % 3); k.T("black", rod((x, y, z), (x, 3.86, z), 0.005)); m = mf.prism([(0.17 * (1 if j % 2 == 0 else 0.42) * math.sin(j * math.pi / 5), 0.17 * (1 if j % 2 == 0 else 0.42) * math.cos(j * math.pi / 5)) for j in range(9, -1, -1)], 0.03).rotate(x=90, y=40 * i).move(x, y - 0.1, z); k.glow(m, ("#ffe28a", "#ffd0d8", "#bfe0ff")[i % 3], 0.95)
    k.T("wood", mf.torus(0.95, 0.025, 18, 3).move(-22.6, 3.86, 5.8), (1.4, 1.2, 1.0)); [k.T("black", rod((-22.6 + 0.95 * math.cos(a), 3.86, 5.8 + 0.95 * math.sin(a)), (-22.6, 4.5, 5.8), 0.006)) for a in (0.0, 2.1, 4.2)]
    for x, z in ((-20.0, 5.0), (-24.2, 7.0), (-20.2, 8.2)):
        globe(k, (x, 3.3, z), c, 11.0, 9.0, 0.19)
    with k.here(-18.05, 5.5, yaw=270):
        k.dresser(1.5, 0.8, 0.45, 2, (1.2, 1.0, 0.8)); goods(k, 0, 0.92, 0)
    k.balloon((-21.0, 2.35, 9.2), (0.95, 0.30, 0.30), 1.6); care(k, -21.0, 6.6); k.rug(2.8, 2.8, "rug", (1.0, 1.0, 1.15), x=-22.6, z=5.9)


def quiet(k):
    lit("quiet"); k.on(UPPER); c = "#ffffff"
    for x, z, sx, sz in ((-17.3, -9.8, 1, 1), (-17.3, -0.2, 1, -1), (-10.25, -0.2, -1, -1)):      # round corners
        for a, r in ((22.5, 1.0), (67.5, 1.0)):
            q = math.radians(a); n = np.array([math.cos(q) * sx, 0, math.sin(q) * sz]); C_ = np.array([x + 1.15 * sx, 0, z + 1.15 * sz]) - n * 1.15; k.quad("padded", C_ + [0, 2.27, 0], n, 0.62, 4.34, tint=(1.0, 0.99, 0.96))
        k.block((x + 0.18 * sx, 2.25, z + 0.18 * sz), (0.55, 4.5, 0.55), "cloth padding")
    with k.here(-14.0, -5.0, yaw=40):
        k.chair((1.2, 1.2, 1.2), (0.86, 0.84, 0.80), "white", True)
    k.light_beam((-14.0, 4.5, -5.0), (-14.0, 0.1, -5.0), 0.35, 1.25, c, 0.26, 0.05, 3); k.lamp((-14.0, 4.2, -5.0), c, 34.0, 9.0, (-14.0, 0, -5.0), 38.0); patch(k, (-14.0, -5.0), 0, 3.8, 3.8, c, 0.18)
    ink = (0.10, 0.09, 0.12); steps(k, [(-13.5, 0, -4.6), (-14.8, 0, -3.2), (-17.2, 0, -3.0)], ink); steps(k, [(-17.36, 0.25, -3.0), (-17.36, 4.35, -3.4)], ink, n=(1, 0, 0)); steps(k, [(-17.2, 4.5, -3.4), (-14.0, 4.5, -5.0)], ink, n=(0, -1, 0))      # up the wall, over the ceiling, to the lamp
    k.glow(mf.disc(0.34, 14).flip().move(-14.0, 4.485, -5.0), c, 1.2)
    for x, z in ((-12.0, -2.2), (-12.0, -7.6), (-16.0, -7.4), (-16.0, -1.8)):
        k.bx("white", 0.72, 0.05, 0.72, x, 4.44, z, WHITE); k.quad("glow", (x, 4.435, z), (0, -1, 0), 0.60, 0.60, tint=(1.1, 1.1, 1.08)); k.lamp((x, 4.1, z), c, 8.0, 8.0)
    care(k, -12.4, -6.4); goods(k, -16.3, 0.12, -8.6); poster(k, "moonposter", -10.14, 1.9, -7.4, (-1, 0, 0), 0.7)


def bath(k):
    c = LIGHT["bath"]; lit("bath"); k.on(UPPER)
    with k.here(-12.0, 9.0):                                                 # the tub, on a step, with its curtain half drawn
        k.B("tiles", mf.cylinder(1.55, 0.20, 20), (1.0, 0.78, 0.76)); k.block((0, 0.10, 0), (2.2, 0.20, 2.2), "stone step"); k.T("white", mf.lathe([(0.60, 0.20), (0.74, 0.26), (0.92, 0.66), (0.98, 0.84), (0.95, 0.88), (0.88, 0.84), (0.80, 0.60)], 20, cap_ends=False), (1.15, 1.05, 1.0)); k.glow(mf.disc(0.84, 20).move(0, 0.72, 0), "#e07a80", 0.92); [k.P(mf.sphere(r, 7, 4).scale(1, 0.55, 1).move(x, 0.75, z), (1.0, 0.93, 0.93)) for x, z, r in ((0.4, 0.3, 0.17), (0.2, 0.5, 0.13), (0.55, 0.05, 0.12), (-0.5, -0.3, 0.15), (-0.3, -0.52, 0.12), (0.0, 0.62, 0.10))]
        k.P(mf.sphere(0.10, 8, 5).scale(1, 0.75, 1.25).move(-0.2, 0.80, 0.12), (1.0, 0.82, 0.16)); k.P(mf.sphere(0.062, 7, 5).move(-0.2, 0.92, 0.19), (1.0, 0.82, 0.16)); k.P(mf.cone(0.022, 0.05, 5).rotate(x=90).move(-0.2, 0.915, 0.25), (0.95, 0.42, 0.10)); [k.P(octa((-0.2 + e * 0.03, 0.94, 0.245), 0.010), (0.05, 0.04, 0.05)) for e in (-1, 1)]      # the duck
        k.T("brass", mf.tube([(0.98, 0.2, -0.1), (0.98, 1.10, -0.1), (0.80, 1.18, -0.06), (0.66, 1.08, -0.03)], 0.032, 6, False)); k.T("brass", mf.torus(1.18, 0.022, 24, 3).move(0, 2.70, 0)); [k.T("brass", rod((1.18 * math.cos(a), 2.7, 1.18 * math.sin(a)), (1.18 * math.cos(a), 4.5, 1.18 * math.sin(a)), 0.010)) for a in (0.6, 2.7, 4.8)]
        for i in range(5):
            a = math.radians(-32 + 27 * i); n = np.array([math.sin(a), 0, math.cos(a)]); k.drape(n * 1.18 + [0, 2.68, 0], (math.cos(a), 0, -math.sin(a)), n, 0.60, 2.25, "#f0b8b0", 2, 0.0, 0.04)
        [steam(k, (0.4 * math.cos(a), 0.8, 0.4 * math.sin(a)), (0.8 * math.cos(a + 0.6), 3.4, 0.8 * math.sin(a + 0.6)), 0.35, 0.95, 0.26, "#ffe4e0") for a in (0.3, 2.4, 4.5)]; k.block((0, 0.45, 0), (1.35, 0.9, 1.35), "metal tub"); k.block((0, 0.45, 0), (1.8, 0.9, 0.75), "metal tub"); k.block((0, 0.45, 0), (0.75, 0.9, 1.8), "metal tub"); k.lamp((0, 1.7, 0), "#ffb0a8", 9.0, 6.0)
    for x in (-16.4, -15.2, -14.0):
        with k.here(x, 5.46):
            k.sink((1.1, 1.0, 1.0), (0.66, 0.50, 0.52)); k.block((0, 0.45, 0.05), (0.5, 0.9, 0.45), "stone sink")
    steps(k, [(-12.9, 0.0, 7.6), (-13.9, 0, 6.6), (-13.4, 0, 5.9)], (0.72, 0.34, 0.34)); k.decal((-13.6, 0, 8.4), (0, 1, 0), 1.9, "damp", (0, 0, 1))
    with k.here(-16.9, 11.6, yaw=120):
        k.stool(0.5, (0.86, 0.80, 0.78)); goods(k, 0, 0.66, 0); k.block((0, 0.26, 0), (0.4, 0.54, 0.4), "wood stool")
    pipe(k, [(-17.1, 3.9, 5.4), (-17.1, 3.9, 12.1)], 0.07, (1.4, 0.9, 0.7)); pipe(k, [(-17.0, 3.6, 12.2), (-15.4, 3.6, 12.2)], 0.06, (1.4, 0.9, 0.7))
    for x, z in ((-15.6, 7.6), (-15.4, 10.8), (-11.8, 6.6)):
        globe(k, (x, 3.3, z), "#ffb4a8", 8.0, 9.0, 0.19)
    care(k, -15.6, 9.0); poster(k, "sea", -10.2, 2.6, 9.0, (-1, 0, 0), 1.2)


def upper_ward_halls(k):
    lit("w1"); k.on(UPPER); c = "#ffe6b0"
    for x in (-15.9, -11.9):
        globe(k, (x, 3.3, 2.5), c, 9.5, 9.0)
    with k.here(-15.2, 4.65, yaw=180):
        k.shelf(2.2, 1.25, 0.36, 3, "books", (1.2, 1.0, 0.8)); goods(k, 0, 1.36, 0)
    k.picture_frame((-11.4, 2.0, 0.14), (0, 0, 1), 0.95, 0.95, "sea"); k.picture_frame((-16.3, 2.0, 0.14), (0, 0, 1), 0.8, 0.8, "poppyposter"); k.card("radiator", (-11.4, 0.48, 0.14), (0, 0, 1), 1.6, 0.75, off=0.06); steps(k, [(-17.0, 0, 1.6), (-14.2, 0, 1.9), (-13.75, 0, 0.6)], (0.30, 0.24, 0.20))


# ---- below
def morgue(k):
    c = LIGHT["morgue"]; lit("morgue", "lift"); k.on(PIT); H = 2.5
    def bank(x0, x1, z, d, n, tint=(1, 1, 1)):                               # a wall of cold steel doors
        w = abs(x1 - x0); x = (x0 + x1) / 2
        with k.here(x, z, yaw={(0, -1): 180, (0, 1): 0, (1, 0): 90, (-1, 0): 270}[n]):
            k.quad("drawers", (0, 0.10 + H / 2, 0), (0, 0, 1), w, H, uv=(0, 0, w, H), tint=tint); k.bx("steel", w + 0.02, 0.12, d + 0.02, 0, H + 0.08, -d / 2, STEEL); k.bx("black", w, 0.10, d - 0.06, 0, 0, -d / 2, (1.5, 1.5, 1.5)); [k.bx("steel", 0.04, H + 0.1, d, e * (w / 2 + 0.01), 0.04, -d / 2, STEEL) for e in (-1, 1)]; k.block((0, H / 2 + 0.1, -d / 2), (w, H + 0.2, d), "metal drawers")
    bank(-4.6, 0.4, 9.42, 0.44, (0, -1)); bank(1.2, 3.3, 9.42, 0.44, (0, -1))
    k.lamp((-2.1, 2.9, 7.6), c, 9.0, 6.0)
    with k.here(-1.68, 9.42, yaw=180):                                       # the open one: a made bed and a reading lamp
        t = 0.8333; y0 = 0.10 + t; k.P(mf.box(t - 0.06, t - 0.06, 0.02).move(0, y0 + 0.03, 0.012), (0.03, 0.04, 0.05)); k.bx("steel", t - 0.10, 0.05, 1.95, 0, y0 + 0.10, 0.98, STEEL); [k.bx("steel", 0.03, 0.16, 1.95, e * (t / 2 - 0.05), y0 + 0.10, 0.98, STEEL) for e in (-1, 1)]; k.bx("steel", t - 0.04, t - 0.06, 0.05, 0, y0 + 0.03, 1.98, STEEL); k.P(mf.box(t - 0.16, 0.10, 1.80).move(0, y0 + 0.15, 0.98), (0.94, 0.95, 0.92)); k.pillow(0, y0 + 0.27, 0.42, w=0.56, d=0.36); k.P(mf.box(t - 0.12, 0.06, 1.15).move(0, y0 + 0.235, 1.28), (0.80, 0.30, 0.28)); [k.P(mf.box(t - 0.115, 0.062, 0.10).move(0, y0 + 0.236, 0.85 + 0.30 * i), (0.95, 0.80, 0.45)) for i in range(3)]
        k.table_lamp(y0 + 0.24, "#ffcf6a", 12.0, 6.0, -0.22, 0.22); k.block((0, y0 + 0.22, 1.0), (t, 0.40, 2.0), "metal drawer"); goods(k, 0.1, y0 + 0.52, 1.35)
        [k.bx("steel", 0.30, 0.03, 0.08, x, y0 + 0.30, 2.02, (1.5, 1.5, 1.5)) for x in (0,)]
    k.halo((-1.6, 1.55, 8.8), 0.9, "#ffcf6a", 0.30); patch(k, (-1.6, 7.6), 0, 2.4, 3.2, "#ffcf6a", 0.24)

    with k.here(4.42, 6.25, yaw=270):                                        # doors round the way through
        w = 1.9; k.quad("drawers", (0, 0.10 + H / 2, 0.0), (0, 0, 1), w, H, uv=(0, 0, w, H)); k.bx("steel", w + 0.02, 0.12, 0.44, 0, H + 0.08, -0.21, STEEL); [k.bx("steel", 0.04, H + 0.1, 0.42, e * (w / 2 + 0.01), 0.04, -0.21, STEEL) for e in (-1, 1)]; k.block((0, H / 2 + 0.1, -0.21), (w, H + 0.2, 0.42), "metal drawers")
    with k.here(-2.3, 4.2, yaw=90):                                          # the table
        k.T("steel", mf.lathe([(0.30, 0.0), (0.26, 0.08), (0.11, 0.16), (0.11, 0.80)], 10), STEEL); k.bx("steel", 0.86, 0.10, 2.1, 0, 0.78, 0, STEEL); [k.bx("steel", 0.05, 0.08, 2.1, e * 0.42, 0.86, 0, STEEL) for e in (-1, 1)]; k.P(mf.box(0.62, 0.05, 0.62).move(0, 0.89, -0.5), (0.62, 0.84, 0.76)); [k.P(mf.cylinder(0.13 - 0.02 * i, 0.05, 9).move(0, 0.94 + 0.05 * i, -0.5), ((0.95, 0.94, 0.90), (0.85, 0.35, 0.30))[i % 2]) for i in range(3)]; k.block((0, 0.45, 0), (0.86, 0.92, 2.1), "metal table"); goods(k, 0, 1.04, 0.35)
    surgeon_lamp(k, (-2.3, 2.75, 4.2), 0.62, c, 4.5, 26.0, 9.0, 5, 0.0); k.light_beam((-2.3, 2.7, 4.2), (-2.3, 0.9, 4.2), 0.5, 1.0, c, 0.24, 0.03, 3); patch(k, (-2.3, 4.2), 0, 4.4, 4.0, c, 0.22)
    with k.here(-4.55, 2.6, yaw=90):
        cabinet(k, 1.3, 1.95, 0.45, "cabinet", (0.86, 1.05, 0.98))
    for x, z in ((2.9, 6.6), (2.9, 2.6), (-2.6, 1.0)):
        tube_lamp(k, x, z, 0, c, 11.0, 9.0, L=1.6)
    k.decal((1.9, 0, 5.2), (0, 1, 0), 1.7, "damp", (0, 0, 1)); care(k, 2.4, 4.4); care(k, -3.6, 6.6)
    v = "#d8f0e0"; k.lamp((-7.5, 3.4, 6.25), v, 9.0, 8.0); tube_lamp(k, -7.5, 8.9, 90, v, 9.0, 8.0)      # the lift
    for x, z in ((-8.62, 5.13), (-6.38, 5.13), (-8.62, 7.37), (-6.38, 7.37)):
        k.T("steel", rod((x, 0, z), (x, 4.5, z), 0.045), (1.1, 0.95, 0.5))
    for y in (2.9, 4.3):
        [k.T("steel", rod((-8.62, y, z), (-6.38, y, z), 0.03), (1.1, 0.95, 0.5)) for z in (5.13, 7.37)]
    with k.here(-9.35, 8.8):
        gurney(k, (0.70, 0.86, 0.80), lump=True)
    k.card("steeldoor", (-7.4, 1.15, 9.86), (0, 0, -1), 1.15, 2.3, off=0.03)


def flowers(k):
    c = LIGHT["flowers"]; lit("flowers"); k.on(PIT); g = np.random.default_rng(3)
    def wreath(p, n, r, cols, m=16):
        M = frame(np.asarray(p, float), unit(np.asarray(n, float))); k.P(mf.torus(r, 0.13 * r + 0.03, 18, 5).rotate(x=90).transform(M), (0.10, 0.30, 0.14))
        for i in range(m):
            a = i * 2 * math.pi / m; q = np.array([r * math.cos(a), r * math.sin(a), 0.10 * r + 0.05]); w = 0.17 * r + 0.045; col = np.asarray(cols[i % len(cols)]); fl = mf.lathe([(0.001, 0.03), (w * 0.4, 0.05), (w, 0.0)], 6, cap_ends=False).rotate(x=90, z=i * 23).move(*q); fl.C[:, :3] = np.where((np.linalg.norm(fl.P[:, :2] - q[:2], axis=1) < w * 0.5)[:, None], np.array((1.0, 0.82, 0.25)), col); k.B("cloth", fl.transform(M))
    P1, P2, W_, R_, V_ = (1.0, 0.45, 0.66), (0.92, 0.18, 0.42), (1.0, 0.95, 0.90), (0.92, 0.14, 0.16), (0.62, 0.36, 0.92)
    wreath((12.20, 2.05, 5.0), (-1, 0, 0), 1.25, (P1, W_, P2, W_), 24); k.halo((12.0, 2.05, 5.0), 2.0, c, 0.22, (1, 0, 0)); k.lamp((10.6, 2.3, 5.0), "#fff0e8", 13.0, 6.0)
    for x, z, yw, cols, r in ((9.0, 9.35, 180, (W_, V_), 0.56), (11.0, 9.3, 190, (R_, W_), 0.60), (9.4, 0.65, 0, (V_, P1), 0.56), (11.4, 0.8, -15, (W_, P2), 0.58), (11.7, 8.0, 250, (P1, R_), 0.5)):
        with k.here(x, z, yaw=yw):                                           # wreaths on easels
            wreath((0, 1.32, 0.12), (0, 0.16, 1), r, cols, 12); [k.T("wood", rod((e * 0.46, 0, 0.16), (0, 1.95, -0.02), 0.022), (1.2, 1.0, 0.8)) for e in (-1, 1)]; k.T("wood", rod((0, 0, -0.42), (0, 1.9, -0.04), 0.022), (1.2, 1.0, 0.8)); k.P(mf.box(0.80, 0.13, 0.012).move(0, 0.78, 0.25), cols[0])
    spots = [(11.7, 2.4), (11.9, 3.1), (11.3, 2.9), (11.8, 6.7), (11.3, 7.0), (12.0, 7.3), (5.6, 5.9), (5.7, 6.7), (6.2, 6.3), (8.0, 9.4), (10.0, 9.5), (6.1, 0.6), (6.9, 0.55), (7.7, 0.6), (10.4, 0.6), (5.7, 1.4), (8.6, 5.4), (8.9, 6.1), (8.2, 6.0)]
    for i, (x, z) in enumerate(spots):                                       # buckets
        q = g.uniform(0.85, 1.15); k.T("steel", mf.lathe([(0.13, 0.0), (0.17, 0.34), (0.18, 0.36)], 9, cap_ends=False).move(x, 0, z), (0.95, 1.05, 1.1)); k.P(mf.disc(0.16, 8).move(x, 0.30, z), (0.05, 0.12, 0.09)); bunch(k, x, z, 0.78 * q, "bouquet:%d" % (i % 3), y=0.24, yaw=float(g.uniform(0, 60)))
    k.block((8.55, 0.3, 5.85), (0.9, 0.6, 0.9), "metal buckets"); k.block((11.7, 0.3, 2.75), (0.9, 0.6, 1.0), "metal buckets"); k.block((11.7, 0.3, 7.0), (0.9, 0.6, 0.9), "metal buckets")
    with k.here(8.7, 3.75, yaw=0):                                           # the binder's table
        k.table(2.2, 0.8, 0.84, "wood", (1.1, 0.9, 0.9)); [k.P(mf.box(0.5, 0.01, 0.36).rotate(y=20 * i).move(-0.7 + 0.7 * i, 0.85, 0), (P1, W_, V_)[i]) for i in range(3)]; bunch(k, -0.75, 0.0, 0.6, "bouquet:2", y=0.84); goods(k, 0.4, 0.96, 0)
    k.decal((8.6, 0, 7.6), (0, 1, 0), 1.5, "confetti" if "confetti" in k.decals else "shards", (0, 0, 1), tint=(1.0, 0.5, 0.6)); [k.decal((x, 0.0, z), (0, 1, 0), 0.7, "splat:%d" % (i % 3), (0, 0, 1), 40 * i, tint=(0.95, 0.35, 0.5)) for i, (x, z) in enumerate(((7.4, 7.9), (9.9, 7.2), (6.7, 4.8), (10.2, 2.0)))]
    for x, z in ((7.0, 7.4), (10.2, 7.4), (10.2, 2.2), (6.8, 4.6)):
        k.pendant((x, 3.3, z), 4.5, c, 10.0, 9.0, 0.28, "white", (1.4, 1.1, 1.25)); k.lamp((x, 1.7, z), "#ffd0e4", 2.6, 5.0)
    care(k, 9.8, 6.4)


ROOMS = [theater, scrub, instruments, surgery_halls, xray, darkroom, dentist, xray_halls, laundry, kitchen, boiler, service_halls, ward, nurse, dayroom, ward_halls,
         gallery, recovery, lungs, upper_surgery_halls, records, limbs, upper_xray_halls, pharmacy, linen, upper_service_halls, children, quiet, bath, upper_ward_halls, morgue, flowers]


LEVEL = {**{f: UPPER for f in (gallery, recovery, lungs, upper_surgery_halls, records, limbs, upper_xray_halls, pharmacy, linen, upper_service_halls, children, quiet, bath, upper_ward_halls)}, morgue: PIT, flowers: PIT}


def assemble(k):
    fill(k); snap_to_walls(k); round_shell(k); dome_shell(k); stairs(k)
    for f in [dress, build_chapel] + ROOMS:
        n = k.count()
        if f in LEVEL:                                                       # in these rooms every height counts from the floor of the room
            k.on(LEVEL[f])
            with k.here(0, 0):
                f(k)
        else:
            f(k)
        print("  %-14s %6d triangles" % (f.__name__, k.count() - n))
    for sp in k.spaces.values():
        if sp.kind in ("room", "nook", "hall", "anchor") and sp.key not in DONE:
            print("  no light yet:", sp.key)


# =============================================================================================== starts, guns, health
TEAMS = {1: ("scrub", "instruments", "theater"), 2: ("xray", "darkroom", "dentist"), 3: ("laundry", "kitchen", "boiler"), 4: ("ward", "nurse", "dayroom")}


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
    s.bounds(-29.0, -29.0, 31.0, 31.0); s.map_bounds = ((-50.0, -12.0, -50.0), (52.0, 26.0, 52.0)); s.kill_floor(-12.0); s.camera_far(300); s.warmup((3.0, 0.05, 10.0), 180.0); bvh = k.bvh; doorways(k)
    k.jump_pad((LIFT[0], -5.0, LIFT[1]), k.throw((LIFT[0], -4.0, LIFT[1]), (-8.75, 6.0, 3.4), 7.6), "mortuary lift: morgue to gallery", 0.8); k.jump_pad((DUMB[0], 0.0, DUMB[1]), k.throw((DUMB[0], 1.0, DUMB[1]), (8.6, 6.0, DUMB[1]), 7.6), "dumbwaiter: kitchen to pharmacy", 0.75)
    rooms = [q.key for q in k.spaces.values() if q.kind in ("room", "hall")]; free = k.pick_starts(rooms + ["chapel", "ring1"], 24, bvh, apart=5.0); print("  starts: %d for everyone, floors %s" % (len(free), [sum(p[1] == v for p in free) for v in Y]))
    for p in free:
        s.spawn((p[0], p[1] + 0.05, p[2]), p[3])
    done = []
    for t, keys in TEAMS.items():
        got = k.pick_starts(keys, 8, bvh, apart=1.7, hidden=False, avoid=done); done += got; print("  starts: team %d has %d in %s" % (t, len(got), ", ".join(keys)))
        for p in got:
            s.team_spawn(t, (p[0], p[1] + 0.05, p[2]), p[3])
    keep = [LOOT[0]]                                                         # 36 guns, as far from each other as they can be
    while len(keep) < min(36, len(LOOT)):
        keep.append(max((q for q in LOOT if q not in keep), key=lambda q: min(math.dist(q, w) for w in keep)))
    for p in keep:
        s.loot(p)
    seen = []
    for v in Y:                                                              # health: four on every floor, far from each other
        pts = [q for q in CARE if abs(q[1] - v) < 0.6]; got = pts[:1]
        while len(got) < min(4, len(pts)):
            got.append(max((q for q in pts if q not in got), key=lambda q: min(math.dist(q, w) for w in got)))
        seen += got
    for p in k.clear_points(seen, bvh):
        k.heal_pad((p[0], p[1] + 0.02, p[2]))
    print("  %d guns, %d health pads" % (len(keep), len(seen)))
    m = k.mat["plain"]; g = k.mat["glow"]                                      # the count, high on the two long walls of the gallery and in the morgue
    s.scoreboard((0.0, 9.03, -9.36), 0.0, 3.4, height=0.76, mat=m, trim=g); s.scoreboard((2.5, 9.03, 11.86), 180.0, 3.4, height=0.76, mat=m, trim=g)
    s.host_preset("NIGHT SHIFT", mode="respawn", teams=0, max_players=8, damage=2.75, time_limit=480, score_limit=25, respawn_delay=2.0, loadout="custom", start_items="mp5+1911+banana", items_off=["awp", "spr", "mg338", "smaw"], jetpack=False, vehicles=False, tanks=False, helicopters=False)


# =============================================================================================== pictures, sky
VIEWS = [("00-chapel", GROUND, (-3.3, -6.0), (2.0, 2.6), 1.65, 3.9), ("01-chapel-north", GROUND, (3.4, 10.4), (0.6, -2.0), 1.65, 3.2), ("02-gallery", UPPER, (-7.9, -5.6), (4.0, 3.4), 1.65, 1.2), ("03-dome", GROUND, (7.6, -4.0), (0.8, 2.0), 1.65, 8.6), ("04-from-the-corridor", GROUND, (2.8, 17.6), (1.6, 0.0), 1.65, 2.6), ("05-confession", GROUND, (1.0, -9.0), (-3.6, -7.0), 1.65, 1.5),
         ("10-theater", GROUND, (4.1, 22.8), (-1.4, 27.4), 1.65, 1.7), ("11-scrub", GROUND, (-1.2, 13.6), (-6.4, 19.6), 1.65, 1.6), ("12-instruments", GROUND, (6.4, 13.7), (9.8, 19.6), 1.65, 1.8), ("13-surgery-corridor", GROUND, (2.5, 13.2), (1.6, 19.8), 1.65, 1.4), ("14-ne-stair", GROUND, (13.6, 13.3), (15.6, 21.0), 1.65, 2.6), ("15-nw-passage", GROUND, (-12.0, 11.6), (-12.6, 17.0), 1.65, 1.2),
         ("20-xray", GROUND, (21.1, -2.2), (26.4, 6.6), 1.65, 1.8), ("21-darkroom", GROUND, (18.9, -8.9), (13.8, -5.2), 1.65, 1.7), ("22-dentist", GROUND, (13.7, 4.2), (18.0, 9.4), 1.65, 1.2), ("23-xray-corridor", GROUND, (13.0, 0.4), (19.8, -1.0), 1.65, 1.7), ("24-jar-machine", GROUND, (13.6, -11.2), (17.0, -13.0), 1.65, 1.2),
         ("30-laundry", GROUND, (-8.6, -21.0), (2.0, -25.6), 1.65, 1.1), ("31-kitchen", GROUND, (4.4, -11.6), (9.0, -17.4), 1.65, 1.2), ("32-boiler", GROUND, (-3.4, -15.2), (-9.4, -12.4), 1.65, 1.8), ("35-boiler-tank", GROUND, (-7.6, -11.0), (-5.4, -19.4), 1.65, 1.5), ("33-service-corridor", GROUND, (0.8, -19.4), (0.0, -8.0), 1.65, 1.8), ("34-sw-stair", GROUND, (-11.2, -10.6), (-12.8, -18.0), 1.65, 2.0),
         ("40-ward", GROUND, (-18.4, 2.4), (-26.2, -5.4), 1.65, 1.4), ("41-nurse", GROUND, (-16.6, -1.2), (-10.6, -7.4), 1.65, 1.7), ("42-dayroom", GROUND, (-15.4, 11.7), (-21.6, 8.2), 1.65, 1.2), ("43-ward-corridor", GROUND, (-10.8, 2.0), (-20.0, 2.8), 1.65, 1.6),
         ("50-glass-gallery", UPPER, (-5.9, 20.8), (-8.4, 27.6), 1.65, 1.1), ("51-theater-from-above", UPPER, (3.7, 21.9), (-0.4, 26.6), 1.65, -3.2), ("52-recovery", UPPER, (-0.8, 14.0), (-8.0, 17.6), 1.65, 1.5), ("53-lungs", UPPER, (6.6, 18.6), (11.0, 23.0), 1.65, 1.1), ("54-records", UPPER, (13.6, -4.2), (22.0, -7.6), 1.65, 1.3), ("55-paper", UPPER, (20.8, -3.2), (24.4, 1.8), 1.65, 0.8), ("56-limbs", UPPER, (13.8, 4.2), (18.2, 9.0), 1.65, 1.6),
         ("60-pharmacy", UPPER, (10.6, -11.8), (6.2, -16.0), 1.65, 1.3), ("61-linen", UPPER, (-2.9, -20.9), (-8.0, -21.6), 1.65, 0.8), ("62-linen-north", UPPER, (-3.8, -11.2), (-8.0, -17.6), 1.65, 1.4), ("63-children", UPPER, (-18.6, 3.4), (-27.0, 6.0), 1.65, 1.9), ("64-quiet", UPPER, (-11.0, -8.8), (-16.4, -3.0), 1.65, 1.8), ("65-bath", UPPER, (-16.6, 6.8), (-11.6, 9.6), 1.65, 1.2), ("66-upper-ward", UPPER, (-10.6, 3.2), (-18.0, 2.4), 1.65, 1.4),
         ("70-morgue", PIT, (3.6, 2.2), (-2.6, 8.4), 1.65, 1.1), ("71-crypt", PIT, (-1.4, 4.8), (2.4, -3.0), 1.65, 1.8), ("72-flowers", PIT, (6.2, 8.4), (11.8, 3.6), 1.65, 1.4), ("73-lift", PIT, (-5.8, 9.2), (-7.8, 6.0), 1.65, 1.9)]


def shots(k):
    return [rk.shot(n, (p[0], Y[L] + h, p[1]), (q[0], Y[L] + v, q[1])) for n, L, p, q, h, v in VIEWS]


def set_sky(path):
    """Nobody sees it (the building has no hole to the outside); a dark blue sheet that only reflections may ask for."""
    from PIL import Image
    H, W = 256, 512; v = ((np.arange(H) + 0.5) / H)[:, None, None]; Image.fromarray((np.clip(np.array([0.07, 0.09, 0.15]) * (1 - v) + np.array([0.03, 0.04, 0.06]) * v, 0, 1) * np.ones((H, W, 3)) * 255).astype(np.uint8)).save(path, quality=90)


def environment(k):
    s.env.sky(mode="panorama", panorama=k.sky_file, sunGlow=0.0, energy=1.0, yaw=0.0, zenith=(0.07, 0.09, 0.15), horizon=(0.06, 0.08, 0.13), nadir=(0.03, 0.04, 0.06), clouds=0.0)
    s.env.sun(azimuth=200.0, elevation=55.0, color=(0.72, 0.82, 1.0), intensity=0.0, shadows=False, shadowStrength=0.0)
    s.env.ambient(sky=k.amb["sky"], equator=k.amb["equator"], ground=k.amb["ground"], intensity=1.0); s.env.fog(density=0.0, color=(0.08, 0.10, 0.14), enabled=False); s.env.reflections(1.5); s.env.data["reflections"]["probe"] = [1.25, 2.2, -8.0]; s.env.light_pool(max=6, distance=30)
    k.floor_light = np.array([0.15, 0.16, 0.18])


if __name__ == "__main__":
    materials(K); environment(K)
    rk.run(K, plan, assemble, gameplay, shots, set_sky)

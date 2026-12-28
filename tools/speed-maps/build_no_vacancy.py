#!/usr/bin/env python3
"""NO VACANCY (forge:no-vacancy) - Warp Speed 0.3.0 combat map: the rock-and-roll hotel that never threw anybody out.

    flock <track.lock> systemd-run --user --scope -p MemoryMax=6G -p MemorySwapMax=0 python3 tools/speed-maps/build_no_vacancy.py [flags]
Flags: see roomkit.run(). x = east, z = north; the street and the big sign are in the south, the middle is the stair hall.
Everything about walls, checks, light and pictures lives in roomkit.py; this file holds the plan, the art and the markers.
"""
import math
import sys

import numpy as np

import roomkit as rk
from roomkit import mf, nz, tg, rgb, unit, smoothstep, colored, beam, rod, octa, frame, rot_x, rot_y, rot_z, translate, look_rotation  # noqa: F401

K = rk.Kit("no-vacancy", "NO VACANCY", __file__, grid=(-20.0, -15.0, 16, 14))
s = K.s
CLUB, LOBBY, SECOND, TOP = 0, 1, 2, 3
Y = (-5.0, 0.0, 5.0, 10.0)
LIFT = (3.75, 5.0)                                # the shaft stands on a cell border, so bots do not route through it

# light worlds
RED, TUNGSTEN, AMBER, GREEN, TEAL, PINK, VIOLET, STORM = "#ff2a1e", "#ffb45e", "#ffb347", "#35d07a", "#1fd8c4", "#ff3f98", "#9a4dff", "#cfe0ff"


# =============================================================================================== the plan
def plan(k):
    sp = k.space
    k.floor_names = {0: "BASEMENT CLUB", 1: "LOBBY", 2: "SECOND FLOOR", 3: "TOP FLOOR"}
    w0, w1, w2, w3 = ("wall0", None), ("wall1", None), ("wall2", None), ("wall3", None)
    c0, c1, c2, c3 = ("tin", (0.42, 0.30, 0.30)), ("tin", (1.0, 0.86, 0.62)), ("tin", (0.80, 0.92, 0.92)), ("tin", (0.74, 0.68, 0.92))
    # the anchor: one stair hall through all floors, with its galleries
    sp("hall", "STAIR HALL", kind="anchor", node="hall", light="#8fb4ff", hero="the fallen piano", wall=w1, floor=("lino", (0.62, 0.42, 0.40)), ceil=c1)
    sp("ring0", "DANCE FLOOR", kind="anchor", node="hall", light=RED, wall=w0, floor=("lino", (1.0, 0.74, 0.68)), ceil=("tin", (0.62, 0.44, 0.42)))
    sp("lobby", "LOBBY FLOOR", kind="anchor", node="hall", light=AMBER, wall=w1, floor=("lino", (1.0, 0.92, 0.80)), ceil=c1)
    sp("ring1", "LOBBY", kind="anchor", node="hall", light=AMBER, wall=w1, floor=("lino", (1.0, 0.92, 0.80)), ceil=c1)
    sp("stub", "PIANO BRIDGE", kind="anchor", node="hall", light=TEAL, wall=w2, floor=("carpet", None), ceil=c1)
    sp("ring2", "GALLERY", kind="anchor", node="hall", light=TEAL, wall=w2, floor=("carpet", None), ceil=c2)
    sp("arcade2", "ARCADES", kind="anchor", node="hall", light=TEAL, wall=w2, floor=("carpet", None), ceil=c2)
    sp("ring3", "TOP GALLERY", kind="anchor", node="hall", light=VIOLET, wall=w3, floor=("carpet", (1.02, 0.94, 0.98)), ceil=c3)
    # basement club
    sp("bar", "THE BAR", light="#ff7a2a", hero="bar made of flight cases", wall=w0, floor=("boards", (0.70, 0.50, 0.42)), ceil=c0)
    sp("toilets", "WORST TOILET IN ROCK", light="#b8ff5a", hero="throne on a drum riser", wall=("tilewall", (0.72, 0.86, 0.62)), floor=("tiles", (0.42, 0.44, 0.40)), ceil=c0)
    sp("stage", "THE STAGE", light="#ff2f6e", hero="wall of amplifiers", wall=("brick", (0.55, 0.42, 0.42)), floor=("boards", (0.82, 0.68, 0.66)), ceil=("tin", (0.34, 0.28, 0.32)))
    sp("kegs", "KEG CELLAR", light=TUNGSTEN, hero="pyramid of kegs", wall=("brick", None), floor=("concrete", (0.75, 0.68, 0.60)), ceil=("concrete", (0.62, 0.55, 0.50)))
    sp("boiler", "BOILER ROOM", light="#ff4a12", hero="the boiler with a face", wall=("brick", (0.80, 0.66, 0.60)), floor=("concrete", (0.62, 0.56, 0.54)), ceil=("concrete", (0.50, 0.44, 0.42)))
    sp("laundry", "LAUNDRY", light="#e8f4ff", hero="drummer in the dryer", wall=("tilewall", (0.92, 0.94, 0.98)), floor=("tiles", (0.62, 0.66, 0.74)), ceil=("tin", (0.66, 0.68, 0.74)))
    sp("wings", "STAGE DOOR", kind="hall", light="#c0401c", wall=("brick", (0.42, 0.36, 0.38)), floor=("concrete", (0.5, 0.46, 0.46)), ceil=("concrete", (0.4, 0.36, 0.36)))
    # lobby
    sp("reception", "RECEPTION", light="#ffd27a", hero="wall of keys nobody returned", wall=w1, floor=("carpet", (1.25, 0.72, 0.56)), ceil=c1)
    sp("luggage", "LUGGAGE ROOM", light="#d8a068", hero="mountain of suitcases", wall=("wall1", (0.78, 0.86, 0.78)), floor=("boards", (0.80, 0.66, 0.52)), ceil=c1)
    sp("phones", "PHONE BOOTHS", kind="nook", light="#7cff9e", wall=w1, floor=("lino", (1.0, 0.92, 0.80)), ceil=c1)
    sp("freezer", "WALK-IN FREEZER", light="#7ec8ff", hero="snowman in sunglasses", wall=("tilewall", (0.86, 0.98, 1.10)), floor=("tiles", (0.74, 0.88, 1.0)), ceil=("tin", (0.72, 0.86, 1.0)))
    sp("kitchen", "KITCHEN", light="#fff0c8", hero="tower of pancakes", wall=("tilewall", (1.05, 1.0, 0.88)), floor=("lino", (0.90, 0.90, 0.86)), ceil=("tin", (0.92, 0.90, 0.84)))
    sp("breakfast", "BREAKFAST ROOM", light="#ff9e3a", hero="food fight that never ended", wall=("wall1", (1.05, 0.92, 0.72)), floor=("boards", (1.05, 0.84, 0.62)), ceil=c1)
    sp("aquarium", "AQUARIUM BAR", light=GREEN, hero="the big aquarium", wall=("wall1", (0.58, 0.92, 0.74)), floor=("carpet", (0.62, 1.05, 0.78)), ceil=("tin", (0.46, 0.66, 0.54)))
    # second floor
    sp("tub", "TUB ROOM", light=TEAL, hero="bathtub that came through the ceiling", wall=w2, floor=("carpet", None), ceil=c2)
    sp("shower", "DRUM SHOWER", light="#d6fff2", hero="drum kit in the shower", wall=("tilewall", (0.84, 1.05, 1.0)), floor=("tiles", (0.70, 0.88, 0.86)), ceil=("tin", (0.88, 1.0, 0.98)))
    sp("black", "BLACK ROOM", light="#ffffff", hero="one white chair", wall=("plain", (0.035, 0.035, 0.042)), floor=("boards", (0.07, 0.07, 0.08)), ceil=("plain", (0.03, 0.03, 0.035)))
    sp("upside", "UPSIDE-DOWN ROOM", light="#ffe14a", hero="furniture on the ceiling", wall=("wall2", (1.12, 0.98, 0.58)), floor=("tin", (1.02, 0.94, 0.62)), ceil=("carpet", (1.2, 0.9, 0.5)))
    sp("fort", "MATTRESS FORT", light="#ffb48a", hero="castle of mattresses", wall=("wall2", (0.98, 0.80, 0.86)), floor=("carpet", (1.0, 0.74, 0.82)), ceil=c2)
    sp("camp", "CAMPSITE", light="#ff6a1e", hero="tent and campfire in a bedroom", wall=("wall2", (0.70, 0.98, 0.62)), floor=("carpet", (0.52, 0.92, 0.46)), ceil=c2)
    sp("pink", "HEART SUITE", light=PINK, hero="round heart bed", wall=("wall2", (1.14, 0.80, 0.96)), floor=("carpet", (1.40, 0.52, 0.86)), ceil=("tin", (1.05, 0.72, 0.88)))
    sp("amps", "AMP ROOM", light="#ff3524", hero="bed made of speaker cabinets", wall=("wall2", (0.62, 0.50, 0.58)), floor=("carpet", (0.52, 0.42, 0.52)), ceil=("tin", (0.5, 0.42, 0.46)))
    # top floor
    sp("bath", "BATH WITHOUT A TUB", light="#8fe8ff", hero="hole where the tub was", wall=("tilewall", (0.86, 0.78, 1.08)), floor=("tiles", (0.62, 0.56, 0.80)), ceil=c3)
    sp("lost", "LOST AND FOUND", light="#7f9cff", hero="hanging lost instruments", wall=w3, floor=("boards", (0.62, 0.56, 0.66)), ceil=c3)
    sp("party", "PENTHOUSE PARTY", light=VIOLET, hero="champagne tower and mirror ball", wall=("wall3", (1.15, 0.92, 1.10)), floor=("carpet", (1.0, 0.62, 1.25)), ceil=c3)
    sp("tank", "WATER TANK", light="#2f6bff", hero="burst rooftop tank", wall=("brick", (0.52, 0.56, 0.74)), floor=("concrete", (0.52, 0.56, 0.68)), ceil=("concrete", (0.42, 0.46, 0.58)))
    sp("ghost", "ROOM 13", light="#ffcf8a", hero="made bed nobody ever touched", wall=("wall3", (1.30, 1.16, 0.92)), floor=("carpet", (1.10, 0.92, 0.86)), ceil=("tin", (1.05, 0.98, 0.92)))
    sp("tv", "TELEVISION ROOM", light=STORM, hero="wall of televisions", wall=("wall3", (0.62, 0.62, 0.78)), floor=("carpet", (0.62, 0.60, 0.80)), ceil=("tin", (0.52, 0.52, 0.62)))
    sp("paper", "PEELING CORRIDOR", kind="hall", light="#c78aff", wall=("plaster", (0.86, 0.80, 0.94)), floor=("boards", (0.66, 0.58, 0.72)), ceil=c3)
    for key, name, wall in (("alley", "ALLEY", (0.62, 0.58, 0.66)), ("terrace", "TERRACE", (0.80, 0.66, 0.66)), ("balcony2", "BALCONY", (0.80, 0.66, 0.66)), ("balcony3", "TOP BALCONY", (0.80, 0.66, 0.66))):
        sp(key, name, kind="outside", light="#7fa0d8", wall=("brick", wall), floor=("wet", None) if key == "alley" else ("wet", (0.9, 0.85, 0.85)), ceil=("concrete", (0.42, 0.42, 0.5)))
    k.skin = dict(rim=("brick", (0.80, 0.70, 0.64)), fascia=("trim", (0.92, 0.84, 0.70), "white"), reveal=("plaster", (0.80, 0.74, 0.68))); k.open_top = ("hall",)

    k.level(-5.0, ["#####SSSSSKKKKK#", "###bbSSSSSKKKKK#", "###bbSSSSSKKKKK#", "TTTrrrrrrrrrrOOO", "TTTrrrrrrrrrrOOO", "TTTrrAAAAAArrOOO", "TTBrrAAAAAArrOOO", "BBBrrAAAAAArrOOO", "BBBrrAAAAAArrLLL", "BBBrrAAAAAArrLLL", "BBBrrrrrrrrrrLLL", "BBBrrrrrrrrrrLLL", "#yyyyyyyyyyyyyy#", "#yyyyyyyyyyyyyy#"],
            dict(S="stage", K="kegs", b="wings", T="toilets", r="ring0", O="boiler", A="ring0", B="bar", L="laundry", y="alley"))
    k.level(0.0, ["#######FFFKKKKK#", "#######FFFKKKKK#", "###ppppFFFKKKKK#", "GGGrrrrrrrrrrMMM", "GGGrrrrrrrrrrMMM", "GGGrrAAAAAArrMMM", "GGGrrAAAAAArrMMM", "CCCrrAAAAAArrMMM", "CCCrrAAAAAArrQQQ", "CCCrrAAAAAArrQQQ", "CCCrrrrrrrrrrQQQ", "CCCrrrrrrrrrrQQQ", "tttttttttttttttt", "tttttttttttttttt"],
            dict(F="freezer", K="kitchen", p="phones", G="luggage", r="ring1", A="lobby", M="breakfast", C="reception", Q="aquarium", t="terrace"))
    k.level(5.0, ["XXXUUUUFFFFFEEEE", "XXXUUUUFFFFFEEEE", "XXXUUUUFFFFFEEEE", "XXXrrrrrrrrrrPPP", "XXXrrrrrrrrrrPPP", "DDDwwAAgggAwwPPP", "DDDwwAAggAAwwPPP", "DDDwwAAggAAwwVVV", "BBBwwAAggAAwwVVV", "BBBwwAAggAAwwVVV", "BBBrrrrrrrrrrVVV", "BBBrrrrrrrrrrVVV", "zzzzzzzzzzzzzzzz", "................"],
            dict(X="black", U="upside", F="fort", E="camp", r="ring2", w="arcade2", A="hall", g="stub", P="pink", D="shower", V="amps", B="tub", z="balcony2"))
    k.level(10.0, ["###PPPPP#WWWWW##", "###PPPPPPWWWWW##", "###PPPPP#WWWWW##", "NNNrrrrrrrrrrHHH", "NNNrrrrrrrrrrHHH", "NNNrrrAAArAccHHH", "NNNrrAAAAAAccHHH", "NNNrrAAAAAAccTTT", "BBBrrAAAAAAccTTT", "BBBrrAAAAAAccTTT", "BBBrrrrrrrrrrTTT", "BBBrrrrrrrrrrTTT", "zzzzzzzzzzzzzzzz", "................"],
            dict(P="party", W="tank", N="lost", r="ring3", A="hall", c="paper", H="ghost", T="tv", B="bath", z="balcony3"))
    k.void(SECOND, "hall"); k.void(TOP, "hall")
    k.join(LOBBY, "ring1", "lobby"); k.join(SECOND, "ring2", "hall"); k.join(SECOND, "ring2", "arcade2"); k.join(SECOND, "stub", "hall"); k.join(SECOND, "stub", "ring2"); k.join(TOP, "ring3", "hall"); k.join(TOP, "ring3", "paper")
    k.join(CLUB, "stage", "ring0"); k.join(LOBBY, "phones", "ring1")
    k.heavy_lines = {("x", v) for v in (-12.5, -7.5, 7.5, 12.5)} | {("z", v) for v in (-10.0, 12.5)}

    o = k.open
    # basement
    o(CLUB, -12.5, -2.5, "arch", 4.4, 3.4); o(CLUB, -12.5, -8.75); o(CLUB, -18.75, 2.5, "breach", 2.1, 2.8); o(CLUB, -12.5, 8.75); o(CLUB, 5.0, 16.25, "breach", 2.8, 3.1)
    o(CLUB, -7.5, 16.25); o(CLUB, -8.75, 12.5); o(CLUB, 8.75, 12.5, "door", 2.4); o(CLUB, 16.25, 12.5, "breach", 2.15, 2.8)
    o(CLUB, 12.5, 6.25, "door", 2.2); o(CLUB, 12.5, 1.25, "grille", 1.9, 1.5, 1.1); o(CLUB, 16.25, 0.0, "breach", 2.6, 3.0); o(CLUB, 12.5, -6.25, "door", 2.2)
    o(CLUB, -16.25, -10.0); o(CLUB, 1.25, -10.0, "door", 2.2); o(CLUB, 13.75, -10.0)
    # lobby
    o(LOBBY, 0.0, -10.0, "arch", 4.6, 3.6, rise=1.4); o(LOBBY, -6.25, -10.0, "window", 2.0, 2.4, 0.5, walk=True); o(LOBBY, 6.25, -10.0, "window", 2.0, 2.4, 0.5, walk=True)
    o(LOBBY, -12.5, -2.5, "arch", 4.4, 3.4); o(LOBBY, -12.5, -8.75, "breach", 2.1, 2.7); o(LOBBY, -16.25, -10.0, "window", 2.0, 2.3, 0.5, walk=True); o(LOBBY, -18.75, 2.5)
    o(LOBBY, -12.5, 6.25); o(LOBBY, -2.5, 13.75); o(LOBBY, 1.25, 12.5, "breach", 2.4, 2.9); o(LOBBY, 5.0, 16.25); o(LOBBY, 8.75, 12.5, "door", 2.2)
    o(LOBBY, 13.75, 12.5, "window", 1.9, 1.5, 1.1); o(LOBBY, 16.25, 12.5, "breach", 2.15, 2.8); o(LOBBY, 12.5, 8.75, "arch", 2.2, 3.0); o(LOBBY, 12.5, 3.75, "arch", 2.2, 3.0)
    o(LOBBY, 15.0, 0.0, "window", 4.2, 2.5, 0.9); o(LOBBY, 18.75, 0.0); o(LOBBY, 12.5, -5.0, "arch", 4.4, 3.4); o(LOBBY, 16.25, -10.0, "window", 2.0, 2.3, 0.5, walk=True)
    # second floor
    o(SECOND, -12.5, -6.25); o(SECOND, -18.75, -10.0); o(SECOND, -14.375, -10.0, "window", 1.7, 1.8, 0.9); o(SECOND, -16.25, 0.0, "breach", 2.4, 2.9); o(SECOND, -12.5, 3.75); o(SECOND, -18.75, 7.5, "breach", 2.1, 2.8)
    o(SECOND, -12.5, 13.75, "breach", 2.1, 2.8); o(SECOND, -12.5, 8.75); o(SECOND, -6.25, 12.5); o(SECOND, -2.5, 18.75, "breach", 2.1, 2.8); o(SECOND, 3.75, 12.5, "arch", 2.2, 3.1); o(SECOND, 0.0, 12.5, "window", 1.9, 1.6, 1.0)
    o(SECOND, 10.0, 13.75); o(SECOND, 18.75, 12.5, "breach", 2.1, 2.8); o(SECOND, 11.25, 12.5); o(SECOND, 12.5, 6.25); o(SECOND, 16.25, 2.5, "breach", 2.6, 3.0); o(SECOND, 12.5, -1.25); o(SECOND, 13.75, -10.0); o(SECOND, 17.5, -10.0, "window", 1.9, 1.8, 0.9)
    o(SECOND, -6.25, -10.0); o(SECOND, 6.25, -10.0); o(SECOND, 0.0, -10.0, "window", 4.4, 2.6, 0.6)
    for z in (-2.5, 1.25, 6.25):
        for x in (-7.5, 7.5):
            o(SECOND, x, z, "arch", 2.9 if z != 6.25 else 1.9, 2.9, 0.95, walk=False, rise=1.2)
    # top floor
    o(TOP, -12.5, -6.25); o(TOP, -18.75, 0.0, "breach", 2.1, 2.8); o(TOP, -13.75, -10.0); o(TOP, -17.5, -10.0, "window", 1.9, 1.8, 0.9); o(TOP, -12.5, 3.75, "breach", 2.2, 2.9); o(TOP, -12.5, 11.25)
    o(TOP, -8.75, 12.5, "arch", 2.2, 3.2); o(TOP, -3.75, 12.5, "arch", 2.2, 3.2); o(TOP, 2.5, 16.25, "breach", 2.1, 2.6); o(TOP, 8.75, 12.5, "breach", 2.6, 3.1); o(TOP, 13.75, 12.5); o(TOP, 12.5, 6.25); o(TOP, 18.75, 2.5, "breach", 2.1, 2.8)
    o(TOP, 12.5, -1.25); o(TOP, 16.25, -10.0); o(TOP, 7.5, 1.25, "breach", 3.2, 3.2); o(TOP, -1.25, -10.0); o(TOP, 8.75, -10.0); o(TOP, 3.75, -10.0, "window", 2.0, 2.2, 0.8); o(TOP, -6.25, -10.0, "window", 2.0, 2.2, 0.8)

    # Holes for people sit on grid corners: the bots' route finder only tests cell centers, and its pilot is too fast to
    # drop through a 2 m hole, so bots go by the stairs, the lift and the big hall instead.
    h = k.hole
    h(LOBBY, 0.0, -0.6, 2.2, 3.0, seed=3, name="the piano's lid went through here"); h(LOBBY, -6.25, 1.875, 1.25, 3.125, "rect", walk=False, name="stair"); h(LOBBY, 9.375, -13.75, 3.125, 1.2, "rect", walk=False, name="alley stair")
    h(LOBBY, -17.5, 10.0, 1.05, seed=8, rough=0.10); h(LOBBY, 7.5, 17.5, 1.1, seed=9, rough=0.10); h(SECOND, -15.0, 5.0, 1.1, seed=12, rough=0.10); h(SECOND, 2.5, 17.5, 1.05, seed=13, rough=0.10); h(SECOND, 15.0, 15.0, 1.1, seed=14, rough=0.12)
    h(TOP, -17.5, -5.0, 1.25, 1.35, seed=16, rough=0.10); h(TOP, -15.0, 10.0, 1.05, seed=17, rough=0.10); h(TOP, -7.5, 15.0, 1.15, seed=18, rough=0.12); h(TOP, 7.5, 17.5, 1.05, seed=19, rough=0.10); h(TOP, 10.0, 0.0, 1.05, seed=20, rough=0.10)
    for L in (LOBBY, SECOND, TOP):
        h(L, 19.0, -9.0, 0.65, kind="rect", name="laundry chute"); h(L, LIFT[0], LIFT[1], 1.1, 1.1, "rect", name="lift shaft")
    h(SECOND, 10.0, -11.25, 0.85, kind="rect", name="fire ladder"); h(TOP, -10.0, -11.25, 0.85, kind="rect", name="fire ladder")
    h(SECOND, 0.0, 1.25, 2.6, 2.9, field=bridge_field, walk=False, dress=False, seed=15, name="the piano is stuck in this one")

    k.link("ring0", "lobby", "stair", CLUB, (-6.25, -5.0), LOBBY, (-6.25, 5.2)); k.link("lobby", "ring2", "stair", LOBBY, (6.25, 5.0), SECOND, (6.25, -5.2)); k.link("ring2", "ring3", "stair", SECOND, (-6.25, -5.0), TOP, (-6.25, 5.2)); k.link("alley", "terrace", "stair", CLUB, (2.4, -13.75), LOBBY, (12.6, -13.75)); k.link("kegs", "kitchen", "pad", CLUB, (7.5, 17.5), LOBBY, (7.5, 17.5))


def bridge_field(x, z):
    """What is left of the ceiling the piano fell into: two broken tongues of floor, one from each gallery."""
    x, z = np.asarray(x, float), np.asarray(z, float); n = nz.fbm2(x / 1.3 + 4.2, z / 1.3, 3, seed=41); d = np.abs(z - 1.25)
    along = d - 2.35 - 0.5 * n + 0.10 * x * np.sign(z - 1.25) * 0.4                                                # the broken front edge
    side = 2.5 - np.abs(x) + 0.10 - np.clip(5.6 - d, 0, 9) * 0.20 + 0.55 * nz.fbm2(z / 0.9 + 9, x / 3.0, 2, seed=43)      # narrower toward the tip
    return np.where((np.abs(x) > 2.5) | (z < -5.0) | (z > 7.5), 5.0, np.minimum(along, side))      # the galleries round the hall stay whole


# =============================================================================================== materials
PROPS = {"amp4": (0, 0, 2, 2), "amphead": (2, 0, 2, 1), "kick": (2, 1, 1, 1), "tv": (3, 1, 1, 1), "washer": (4, 0, 2, 2), "keys": (6, 0, 2, 2),
         "door": (0, 2, 1, 2), "door2": (1, 2, 1, 2), "steeldoor": (2, 2, 1, 2), "locker": (3, 2, 1, 2), "jukebox": (4, 2, 1, 2), "suit:0": (5, 2, 1, 1), "suit:3": (6, 2, 1, 1), "suit:1": (7, 2, 1, 1), "case": (5, 3, 1, 1), "case:2": (6, 3, 1, 1), "books": (7, 3, 1, 1),
         "rug": (0, 4, 2, 2), "harp": (2, 4, 2, 2), "bottles": (4, 4, 2, 1), "pianokeys": (6, 4, 2, 1), "liftdial": (4, 5, 2, 1), "bones": (6, 5, 1, 1), "cat": (7, 5, 1, 1),
         "sea": (0, 6, 1, 1), "bolt": (1, 6, 1, 1), "eyeposter": (2, 6, 1, 1), "handposter": (3, 6, 1, 1), "phone": (4, 6, 1, 1), "clock": (5, 6, 1, 1), "chalk": (6, 6, 1, 1), "gauges": (7, 6, 1, 1),
         "stove": (0, 7, 1, 1), "oven": (1, 7, 1, 1), "record": (2, 7, 1, 1), "gold": (3, 7, 1, 1), "pizza": (4, 7, 1, 1), "paper": (5, 7, 1, 1), "dart": (6, 7, 1, 1), "suit:4": (7, 7, 1, 1)}
SCREEN = {"rain:0": (0, 0, 2, 4), "rain:1": (2, 0, 2, 4), "rain:2": (4, 0, 2, 4), "static:0": (6, 0, 2, 2), "eyeshow": (6, 2, 2, 2), "bars": (0, 4, 2, 2), "moonshow": (2, 4, 2, 2), "heartshow": (4, 4, 2, 2), "cook": (6, 4, 2, 2), "fire": (0, 6, 2, 2), "static:1": (2, 6, 2, 2)}
DECAL = {"crack:0": (0, 0, 2, 2), "crack:1": (2, 0, 2, 2), "soot": (4, 0, 2, 2), "damp": (6, 0, 2, 2), "lath:0": (0, 2, 2, 2), "lath:1": (2, 2, 2, 2), "splat:0": (4, 2, 1, 1), "splat:1": (5, 2, 1, 1), "splat:2": (4, 3, 1, 1), "boots": (5, 3, 1, 1), "peel": (6, 2, 1, 2), "tapex": (7, 2, 1, 1), "cards": (7, 3, 1, 1),
         "shards": (0, 4, 2, 2), "confetti": (2, 4, 2, 2), "skull": (4, 4, 1, 1), "crown": (5, 4, 1, 1), "ringbolt": (6, 4, 1, 1), "eyemark": (7, 4, 1, 1), "catmark": (4, 5, 1, 1), "splat:3": (6, 5, 1, 1), "splat:4": (7, 5, 1, 1)}


def materials(k):
    m = k.material; k.tri_budget = 148500
    k.cover = "09-three-floors"; m("wall0", "rk_wall", 5.0, 1024, dict(motif="leaves", paper="#5c1f22", ink="#9a5a34", low="#2a1a1c", gold="#b07a34", wear=0.8, seed=40))
    m("wall1", "rk_wall", 5.0, 1024, dict(motif="damask", paper="#c29a55", ink="#7d5a2c", low="#5a3018", gold="#d2a04a", wear=0.45, seed=3))
    m("wall2", "rk_wall", 5.0, 1024, dict(motif="stripe", paper="#c2dcd2", ink="#5fa9a2", low="#d6cfbe", dado="paint", gold="#d8a86a", wear=0.55, seed=70))
    m("wall3", "rk_wall", 5.0, 1024, dict(motif="deco", paper="#8f84b4", ink="#c9a45a", low="#33263c", gold="#caa055", wear=0.7, seed=90))
    m("tilewall", "rk_tilewall", 5.0, 1024, {}); m("tiles", "rk_tiles", 2.5, 512, {}); m("brick", "rk_brick", 2.5, 512, {}); m("plaster", "rk_plaster", 2.5, 512, {}); m("tin", "rk_tin", 2.5, 512, {}); m("carpet", "rk_carpet", 2.5, 512, {})
    m("lino", "rk_checker", 2.5, 512, {}); m("boards", "rk_boards", 2.5, 512, {}); m("concrete", "rk_concrete", 2.5, 512, {}); m("wet", "rk_concrete", 2.5, 512, dict(color="#5a5c66", wet=1.0, seed=8)); k.rough["wet"] = 0.18; k.rough["lino"] = 0.55
    m("trim", "rk_trim", 1.0, 1024, {}); k.bands = rk.trim_bands()
    m("props", "rk_atlas", 1.0, 1024, dict(layout={q: list(v) for q, v in PROPS.items()})); k.cells_ = rk.atlas_cells(PROPS)
    m("screen", "rk_atlas", 1.0, 512, dict(layout={q: list(v) for q, v in SCREEN.items()}, seed=2), unshaded=True); k.screens = rk.atlas_cells(SCREEN, 512); k.unlit.add("screen")
    m("decal", "rk_atlas", 1.0, 1024, dict(layout={q: list(v) for q, v in DECAL.items()}, alpha=True, back=[0.4, 0.36, 0.32], seed=4), transparency="cutout", alpha_cutoff=0.5); k.decals = rk.atlas_cells(DECAL)
    m("street", "rk_atlas", 1.0, 512, dict(layout={"street:0": [0, 0, 4, 4], "street:1": [4, 0, 4, 4], "street:2": [0, 4, 4, 4], "street:3": [4, 4, 4, 4]}, seed=6), unshaded=True); k.unlit.add("street"); k.houses = rk.atlas_cells({"street:0": (0, 0, 4, 4), "street:1": (4, 0, 4, 4), "street:2": (0, 4, 4, 4), "street:3": (4, 4, 4, 4)}, 512)
    m("plain", None, tint=(1, 1, 1, 1)); m("cloth", None, tint=(1, 1, 1, 1), cull="off", transparency="cutout", alpha_cutoff=0.5); m("glow", None, unshaded=True, cull="off", transparency="cutout", alpha_cutoff=0.5); k.plain_v = True; m("beam", None, unshaded=True, cull="off", transparency="blend")


# =============================================================================================== putting it together
RINGS = [(-10, -7.5), (10, -7.5), (-10, 10), (10, 10), (0, -7.5), (0, 10)]
STYLE = {CLUB: ("black", (1.0, 0.9, 0.9)), LOBBY: ("wood", (1, 1, 1)), SECOND: ("white", (1, 1, 1)), TOP: ("wood", (0.72, 0.62, 0.86))}
DONE = set()                                      # rooms with their own lamps


def assemble(k):
    for f in [build_hall, piano, lift, roof, dress, street] + ROOMS:
        n = k.count(); f(k); print("  %-14s %6d triangles" % (f.__name__, k.count() - n))
    for sp in k.spaces.values():                                             # rooms nobody furnished yet get one lamp of their color
        if sp.kind in ("room", "nook", "hall") and sp.key not in DONE:
            x0, x1, z0, z1, y = k.rect(sp.key); k.lamp(((x0 + x1) / 2, y + 3.6, (z0 + z1) / 2), sp.light, 7.0, 13.0)


def dress(k):
    """Frames, leaves, glazing and broken edges for every opening and hole."""
    leaf = {CLUB: ("steeldoor", "door2"), LOBBY: ("door", "door"), SECOND: ("door", "door2"), TOP: ("door", "door")}; g = np.random.default_rng(5)
    for q, o in enumerate(k.openings):
        L = o["level"]; k.on(L); st, tn = STYLE[L]; out = "outside" in {k.spaces[v].kind for v in (o["a"], o["b"]) if v}
        if o["kind"] == "arch":
            k.arch_trim(o, st, tn)
        elif o["kind"] == "breach":
            k.breach_dress(o, 7, decals=("lath:0", "lath:1", "crack:0", "crack:1", "soot"))
        elif o["kind"] == "door":
            k.frame(o, st, tn)
            if out or "hall" in (k.spaces[o["a"]].kind, k.spaces[o["b"]].kind):
                continue
            side = 1 if k.spaces[o["a"]].kind == "anchor" else -1            # leaves swing into the room, never into the gallery
            for h in (-1, 1):
                if g.random() < 0.80:
                    k.door_leaf(o, leaf[L][int(g.integers(2))], float(g.uniform(82, 112)), side, h, tn if st != "black" else (0.8, 0.7, 0.7))
        else:
            k.frame(o, st, tn); wide = o["w"] > 3; k.panes(o, 4 if wide else 2, 2, "black" if out else st)
    for h in k.holes:
        if h["kind"] == "ragged" and h["dress"]:
            k.on(h["level"]); k.hole_dress(h)
            k.on(h["level"] - 1); k.rubble((h["x"], Y[h["level"] - 1], h["z"]), 7, 1.0, h["seed"], sizes=(0.10, 0.24), mat="plaster")


def build_hall(k):
    k.on(None); red = ("carpet", (1.7, 0.80, 0.72))
    for x, z, L, d, tn in ((-6.25, -5.0, CLUB, "+z", (1.7, 0.62, 0.55)), (6.25, 5.0, LOBBY, "-z", (1.75, 1.05, 0.75)), (-6.25, -5.0, SECOND, "+z", (1.0, 1.25, 1.35))):
        k.stair(x, z, Y[L], Y[L] + 5, 10.0, 2.3, d, tread=("carpet", tn))
    k.stair(2.5, -13.75, -5.0, 0.0, 10.0, 2.3, "+x", tread=("concrete", None), side="black"); R = k.balustrade
    # The bands took a good part of the rails with them: what is missing is a place to jump.
    for (x0, x1, z, L) in ((-5.0, -2.5, -5.0, SECOND), (2.5, 4.9, -5.0, SECOND), (-7.4, -5.6, 7.5, SECOND), (5.2, 7.4, 7.5, SECOND), (-7.4, -4.2, -5.0, TOP), (-1.6, 1.2, -5.0, TOP), (4.4, 7.4, -5.0, TOP), (-4.9, -2.6, 7.5, TOP), (5.1, 7.4, 7.5, TOP)):
        R((x0, Y[L], z), (x1, Y[L], z), style="wood", infill="brass", tint=STYLE[L][1])
        for x, sg in ((x0, -1), (x1, 1)):
            if abs(x) < 4.6:                                                 # torn ends of the hand rail
                k.T("wood", mf.beam((x, Y[L] + 1.0, z), (x + sg * 0.42, Y[L] + 0.82, z + 0.10), 0.09, 0.06), STYLE[L][1]); k.T("wood", mf.beam((x, Y[L] + 0.12, z), (x + sg * 0.30, Y[L] + 0.02, z - 0.08), 0.06, 0.05), STYLE[L][1])
    R((-7.5, 10, -4.9), (-7.5, 10, -1.0), tint=STYLE[TOP][1], infill="brass"); R((-7.5, 10, 1.6), (-7.5, 10, 4.9), tint=STYLE[TOP][1], infill="brass")
    R((-7.45, 0, 0.6), (-7.45, 0, 5.0), infill="brass"); R((-5.0, 0, -1.25), (-5.0, 0, 2.6), infill="brass"); R((-7.5, 0, -1.25), (-5.0, 0, -1.25), infill="brass")
    for L in (CLUB, LOBBY):
        for x in (-7.5, 7.5):
            for z in (-5.0, 7.5):
                k.column(x, z, Y[L], style="black" if L == CLUB else "wood")
        for z in (-5.0, 7.5):
            for x in (-2.5, 2.5):
                k.column(x, z, Y[L], r=0.2, base=0.3, style="black" if L == CLUB else "wood")
    for L, z, gap in ((LOBBY, -14.94, None), (SECOND, -12.44, None), (TOP, -12.44, None)):
        R((-20, Y[L], z), (20, Y[L], z), style="black", infill="bars", post=2.0)
    R((6.25, 0, -12.5), (12.5, 0, -12.5), style="black", infill=None); R((6.2, 0, -14.9), (6.2, 0, -12.5), style="black", infill=None)
    # what holds players in: the plane of the rain curtain, the ends of the balconies, the glass roof
    s.box_collider((0, 5.0, -15.35), (41, 21, 0.4), layer="player", name="rain curtain"); s.box_collider((0, 15.4, -12.6), (41, 0.6, 5.4), layer="player", name="rain curtain top")
    for x in (-20.2, 20.2):
        s.box_collider((x, 5.0, -12.6), (0.4, 21, 5.4), layer="player", name="balcony end")


OUTLINE = [(-1.5, -2.6), (1.5, -2.6), (1.5, -0.9), (1.42, -0.3), (1.15, 0.25), (0.75, 0.75), (0.45, 1.3), (0.28, 1.9), (-0.1, 2.35), (-0.65, 2.6), (-1.2, 2.5), (-1.5, 2.15)]


def piano(k):
    """An oversized concert grand, wedged between the lobby ceiling and the second floor. It is white, so it reads from every floor; its lid stands like a sail."""
    k.on(None); ink, edge = (0.88, 0.84, 0.76), (0.42, 0.27, 0.15)
    with k.here(0, 1.25, yaw=9, y=4.82, pitch=-11, roll=-5):
        k.P(mf.prism(OUTLINE, 0.62).move(0, -0.62, 0), ink); n = len(OUTLINE)
        for a, b in zip(OUTLINE, OUTLINE[1:] + OUTLINE[:1]):
            if a[1] == b[1] == -2.6:
                continue
            k.T("wood", mf.beam((a[0], 0.045, a[1]), (b[0], 0.045, b[1]), 0.10, 0.14), (0.62, 0.50, 0.46)); k.T("brass", mf.beam((a[0] * 1.012, -0.52, a[1] * 1.012), (b[0] * 1.012, -0.52, b[1] * 1.012), 0.02, 0.05))
        pts, tri = mf.prims.triangulate([(x * 0.965, z * 0.965) for x, z in OUTLINE]); pts = np.array(pts); u0, v0, u1, v1 = k.cells_["harp"]; m = mf.Mesh(np.stack([pts[:, 0], np.full(n, 0.012), pts[:, 1]], 1), np.array(tri), np.tile([0, 1.0, 0], (n, 1)), np.stack([u0 + (u1 - u0) * (pts[:, 0] + 1.5) / 3.0, v0 + (v1 - v0) * (pts[:, 1] + 2.6) / 5.2], 1)); t = m.P[m.I[0]]
        if np.cross(t[1] - t[0], t[2] - t[0])[1] < 0:
            m.I = m.I[:, ::-1].copy()
        k.B("props", m, (1.1, 1.0, 0.86))
        # what you see from the lobby: the sound board, its ribs and the heavy braces
        k.T("ply", mf.prism([(x * 0.93, z * 0.93) for x, z in OUTLINE], 0.03).move(0, -0.655, 0), (1.15, 0.86, 0.58), scale=0.6)
        for z, w in ((-2.0, 1.32), (-1.45, 1.32), (-0.9, 1.3), (-0.35, 1.2), (0.2, 1.0), (0.75, 0.62), (1.3, 0.36)):
            k.T("wood", mf.beam((-1.36, -0.70, z), (w, -0.70, z), 0.09, 0.09), (1.0, 0.72, 0.52))
        k.T("wood", mf.beam((-1.2, -0.75, 2.2), (1.05, -0.75, -2.3), 0.20, 0.16), (0.8, 0.58, 0.44)); k.T("wood", mf.beam((-0.2, -0.75, 2.0), (-0.9, -0.75, -2.3), 0.20, 0.16), (0.8, 0.58, 0.44))
        # keyboard, cheeks and fall board
        k.P(mf.box(3.0, 0.30, 0.62).move(0, -0.62, -2.86), ink); k.quad("props", (0, -0.27, -2.90), (0, 1, 0), 2.66, 0.42, (0, 0, 1), k.cells_["pianokeys"]); k.T("wood", mf.box(3.0, 0.07, 0.07).move(0, -0.34, -3.15), (0.62, 0.50, 0.46)); k.P(mf.box(2.9, 0.40, 0.05).rotate(x=-14).move(0, -0.28, -2.60), ink); k.quad("props", (0, -0.07, -2.70), (0, 0.24, -1), 0.44, 0.22, uv=k.cells_["eyeposter"], tint=(1.4, 1.1, 0.4))
        for e in (-1, 1):
            k.P(mf.box(0.17, 0.38, 0.62).move(e * 1.415, -0.62, -2.88), ink)
        # legs hanging into the lobby, one snapped off; the pedal lyre
        for x, z, h in ((1.15, -2.2, 1.15), (-1.15, -2.2, 0.34), (-0.6, 1.9, 1.15)):
            k.T("wood", mf.lathe([(0.075, -h), (0.10, -h * 0.86), (0.07, -h * 0.72), (0.12, -h * 0.35), (0.16, 0.0)], 8).move(x, -0.60, z), (0.50, 0.40, 0.40))
            if h > 1:
                k.T("brass", mf.torus(0.07, 0.035, 8, 4).rotate(z=90).move(x, -0.60 - h - 0.05, z))
        for x in (-0.12, 0.12):
            k.T("brass", rod((x, -0.6, -2.0), (x, -1.35, -2.05), 0.02))
        k.P(mf.box(0.42, 0.10, 0.20).move(0, -1.42, -2.05), ink); [k.T("brass", mf.box(0.05, 0.02, 0.20).move(x, -1.40, -2.22)) for x in (-0.12, 0, 0.12)]
        g = np.random.default_rng(12)                                        # strings that let go
        for _ in range(8):
            x, z = g.uniform(-1.0, 0.9), g.uniform(-1.9, 0.2); h, w = g.uniform(0.5, 1.2), g.uniform(0.15, 0.45); a = g.uniform(0, 6.28); path = [(x + w * math.sin(t * 4.2) * t * math.cos(a), h * math.sin(t * 1.9), z + w * math.sin(t * 4.2) * t * math.sin(a) + 0.2 * t) for t in np.linspace(0, 1, 9)]
            k.T("brass", mf.tube(path, 0.009, 3, False), (1.2, 1.1, 0.8))
        with k.here(-1.5, 0, y=0.10, roll=76):                               # the lid
            lid = mf.prism([(x + 1.5, z) for x, z in OUTLINE], 0.06); k.P(lid, (0.92, 0.88, 0.80)); [k.quad("props", (1.42, h_, -0.55), (0, n_, 0), 1.75, 1.75, (1, 0, 0), k.cells_["eyeposter"], tint=(1.15, 1.0, 0.72)) for h_, n_ in ((0.075, 1), (-0.012, -1))]; k.block((1.35, 0.03, -0.3), (2.7, 0.10, 4.5), "wood lid"); [k.T("wood", mf.beam((a[0] + 1.5, 0.03, a[1]), (b[0] + 1.5, 0.03, b[1]), 0.07, 0.10), (0.62, 0.50, 0.46)) for a, b in zip(OUTLINE, OUTLINE[1:])]
        k.T("brass", rod((1.35, 0.10, -0.5), (-0.95, 2.05, -0.4), 0.025)); k.block((0, -0.31, 0), (3.0, 0.62, 5.2), "wood piano"); k.block((0, -0.45, -2.86), (3.0, 0.34, 0.6), "wood keys")
    # planks that people laid to get on and off
    for (x, z0, y0, z1, y1, w) in ((0.45, -3.05, 5.03, -1.05, 4.36, 0.66), (-0.30, 3.15, 5.30, 5.10, 5.04, 0.62), (0.55, 3.15, 5.24, 4.95, 5.04, 0.45)):
        a, b = np.array([x, y0, z0]), np.array([x, y1, z1]); k.T("ply", mf.beam(tuple(a), tuple(b), w, 0.05), (0.92, 0.80, 0.66)); d = unit(b - a); s.box_collider(tuple((a + b) / 2), (w, 0.06, float(np.linalg.norm(b - a))), rotation=look_rotation(tuple(d), (0, 1, 0)), name="wood plank")
    h = [q for q in k.holes if q["name"].startswith("the piano is")][0]; k.on(SECOND); k.hole_dress(h, joist=0.62, seed=5); k.on(None)
    k.lamp((-0.6, 1.5, -2.6), "#ffb45e", 9.0, 6.5, (0, 4.3, 0.8), 52)          # somebody pointed a stage lamp at it
    k.on(LOBBY)
    with k.here(-0.75, -3.1, yaw=8):
        k.T("black", mf.lathe([(0.15, 0.0), (0.17, 0.26), (0.11, 0.34)], 9, cap_ends=False).rotate(x=-38).move(0, 0.14, 0), (1.3, 1.2, 1.2)); k.glow(mf.disc(0.155, 9).rotate(x=-38 + 0).move(0, 0.22, 0.02), "#ffc878", 1.2); k.halo((0, 0.34, 0.12), 0.5, "#ffb45e", 0.28)
    with k.here(1.9, -3.9, yaw=35, up=0.14, pitch=90):                       # the leg that broke off
        k.T("wood", mf.lathe([(0.075, -0.4), (0.10, -0.25), (0.07, -0.1), (0.12, 0.3), (0.15, 0.6)], 8), (0.50, 0.40, 0.40))
    k.on(None)


def lift(k):
    x, z = LIFT; k.on(None)
    for a in (-1, 1):
        for b in (-1, 1):
            k.T("black", mf.box(0.09, 21.0, 0.09).move(x + a * 1.17, -5, z + b * 1.17), (1.3, 1.1, 1.0), collide="box")
    for L in range(4):                                                       # brass lattice above head height on every floor
        y0, y1 = Y[L] + 2.75, Y[L] + 4.45
        for (p, q) in (((-1, -1), (1, -1)), ((1, -1), (1, 1)), ((1, 1), (-1, 1)), ((-1, 1), (-1, -1))):
            A, B = np.array([x + p[0] * 1.17, 0, z + p[1] * 1.17]), np.array([x + q[0] * 1.17, 0, z + q[1] * 1.17]); n = 3
            for i in range(n):
                a, b = A + (B - A) * i / n, A + (B - A) * (i + 1) / n; k.rods("brass", [(a + [0, y0, 0], b + [0, y1, 0]), (b + [0, y0, 0], a + [0, y1, 0])], 0.014)
            for y in (y0, y1):
                k.T("brass", mf.beam(tuple(A + [0, y, 0]), tuple(B + [0, y, 0]), 0.05, 0.09))
        if L in (LOBBY, SECOND, TOP):
            k.card("liftdial", (x, Y[L] + 3.60, z - 1.22), (0, 0, -1), 1.30, 0.62, off=0.03)
    with k.here(x, z, y=7.1, roll=3.5, yaw=2):                               # the car, stuck since the night of the piano
        k.T("wood", mf.box(2.16, 0.14, 2.16), (0.9, 0.7, 0.6)); k.T("brass", mf.box(2.2, 0.12, 2.2).move(0, 2.42, 0)); k.block((0, 0.07, 0), (2.2, 0.14, 2.2), "wood lift"); k.block((0, 2.48, 0), (2.2, 0.14, 2.2), "metal lift")
        for a in (-1, 1):
            for b in (-1, 1):
                k.T("brass", mf.box(0.07, 2.4, 0.07).move(a * 1.02, 0.1, b * 1.02))
            for i in range(6):
                t = -0.95 + i * 0.38; k.T("brass", rod((a * 1.03, 0.15, t), (a * 1.03, 2.4, t), 0.013)); k.T("brass", rod((t, 0.15, 1.03), (t, 2.4, 1.03), 0.013)) if a > 0 else None
            k.T("brass", mf.beam((a * 1.03, 1.0, -1.0), (a * 1.03, 1.0, 1.0), 0.05, 0.07))
        k.bulb((0, 2.22, 0), "#ffc46a", 5.0, 8.0, 0.07, 0.8)
        with k.here(0.25, 0.10, yaw=195, up=0.14):
            k.bones("stand", "bell", hands=((-0.16, 1.16, 0.26), (0.30, 0.72, 0.06)), look=(-14, 24), coat=(0.55, 0.07, 0.09))
        k.boxed(0.62, 0.42, 0.24, "suit:1", -0.62, 0.14, 0.30, ry=70); k.boxed(0.50, 0.34, 0.22, "suit:3", -0.58, 0.56, 0.26, ry=88)
    k.rods("steel", [((x - 0.1, 9.6, z), (x - 0.1, 16.1, z)), ((x + 0.1, 9.6, z), (x + 0.1, 16.1, z))], 0.022); k.T("black", mf.torus(0.42, 0.06, 14, 4).rotate(x=90).move(x, 15.9, z)); k.T("black", mf.box(2.5, 0.16, 0.20).move(x, 15.7, z))


def roof(k):
    """The smashed glass roof: rain, moonlight, and a chandelier that will come down one day."""
    k.on(None); x0, x1, z0, z1, e, r = -7.5, 7.5, -5.0, 7.5, 16.35, 18.3; zc = (z0 + z1) / 2; g = np.random.default_rng(8)
    s.box_collider((0, 16.4, 1.25), (16, 0.6, 13.5), name="glass roof"); s.box_collider((0, 17.32, 1.25), (16, 1.2, 13.5), layer="player", name="glass roof")
    for (x, z, w, d) in ((0, -5.15, 15.6, 0.3), (0, 7.65, 15.6, 0.3), (-7.65, 1.25, 0.3, 13), (7.65, 1.25, 0.3, 13)):      # the drum under the glass
        k.B("plaster", mf.box(w, 1.9, d).move(x, 14.45, z), (0.86, 0.78, 0.96), "box"); k.keep.append((0, 0, 0, 0))
    for (x, z, w, d) in ((0, -5.30, 16.1, 0.55), (0, 7.80, 16.1, 0.55), (-7.80, 1.25, 0.55, 13.6), (7.80, 1.25, 0.55, 13.6)):
        s.box_collider((x, 16.76, z), (w, 4.5, d), layer="player", name="roof drum")                      # too high to climb from either side
    for (a, b) in (((x0, z0), (x1, z0)), ((x1, z0), (x1, z1)), ((x1, z1), (x0, z1)), ((x0, z1), (x0, z0))):
        A, B = np.array([a[0], 0, a[1]]), np.array([b[0], 0, b[1]]); k.T("white", mf.beam(tuple(A + [0, 14.52, 0]), tuple(B + [0, 14.52, 0]), 0.16, 0.22), (1.0, 0.86, 0.60)); k.T("brass", mf.beam(tuple(A + [0, 16.2, 0]), tuple(B + [0, 16.2, 0]), 0.14, 0.16)); n = 13
        c = np.array([0, 0, 1.25]) - (A + B) / 2; c = unit(c)
        for i in range(n):                                                   # a row of show bulbs, half of them dead
            p = A + (B - A) * (i + 0.5) / n + c * 0.12 + [0, 14.72, 0]
            if g.random() < 0.62:
                k.glow(octa(p, 0.055), "#ffd48a", 1.2); k.halo(p, 0.24, "#ffb95a", 0.26, c)
            else:
                k.P(octa(p, 0.05), (0.22, 0.20, 0.18))
    n = 8
    for i in range(n + 1):
        x = x0 + (x1 - x0) * i / n; k.T("black", mf.beam((x, e, z0), (x, r, zc), 0.07, 0.12), (1.4, 1.5, 1.7)); k.T("black", mf.beam((x, e, z1), (x, r, zc), 0.07, 0.12), (1.4, 1.5, 1.7))
    k.T("black", mf.beam((x0, r, zc), (x1, r, zc), 0.12, 0.18), (1.4, 1.5, 1.7))
    for t in (0.36, 0.70):
        for zz in (z0, z1):
            k.T("black", mf.beam((x0, e + (r - e) * t, zz + (zc - zz) * t), (x1, e + (r - e) * t, zz + (zc - zz) * t), 0.06, 0.08), (1.4, 1.5, 1.7))
    ts = (0, 0.36, 0.70, 1.0)
    for i in range(n):
        for sg, zz in ((-1, z0), (1, z1)):
            for q in range(3):
                xm = x0 + (x1 - x0) * (i + 0.5) / n; t0, t1 = ts[q], ts[q + 1]; hole = math.hypot(xm - 0.6, (zz + (zc - zz) * (t0 + t1) / 2 - 1.0) * 0.9) < 3.3 or g.random() < 0.14
                p = lambda x, t: np.array([x, e + (r - e) * t + 0.03, zz + (zc - zz) * t])                       # noqa: E731
                a, b = x0 + (x1 - x0) * i / n, x0 + (x1 - x0) * (i + 1) / n
                if not hole:
                    m = mf.Mesh(np.array([p(a, t0), p(b, t0), p(b, t1), p(a, t1)]), np.array([(0, 1, 2), (0, 2, 3)]), None, np.zeros((4, 2))); m.C[:, :3] = np.array([0.30, 0.44, 0.72]) * g.uniform(0.7, 1.2); m.C[:, 3] = [0.20, 0.30, 0.42, 0.30]; k.beams.append(m)
                else:                                                        # shards left in the putty
                    for _ in range(2):
                        c = p(g.uniform(a, b), g.choice([t0, t1])); m = mf.Mesh(np.array([c + [-0.2, 0, 0], c + [0.2, 0, 0], c + [g.uniform(-.15, .15), (0.10 if c[1] < e + (r - e) * (t0 + t1) / 2 else -0.10), 0.42 * -sg * (1 if c[1] < e + (r - e) * (t0 + t1) / 2 else -1)]]), np.array([(0, 1, 2)]), None, np.zeros((3, 2))); m.C[:, :3] = (0.50, 0.66, 0.92); m.C[:, 3] = 0.45; k.beams.append(m)
    k.lamp((0.6, 17.4, 0.6), "#7ea8ff", 88.0, 34.0); k.light_beam((1.2, 17.8, 0.2), (0, 4.9, 1.25), 1.3, 2.8, "#8db4ff", 0.15, 0.02, 4)
    for i in range(64):                                                      # rain through the hole
        a, q = g.uniform(0, 6.28), 2.9 * math.sqrt(g.random()); x, z = 0.5 + q * math.cos(a), 0.9 + q * math.sin(a); y = g.uniform(5.6, 16.6); h = g.uniform(0.5, 1.3); w = 0.008; d = np.array([math.cos(a * 3), 0, math.sin(a * 3)]) * w
        m = mf.Mesh(np.array([(x, y, z) - d, (x, y, z) + d, (x, y + h, z)]), np.array([(0, 1, 2)]), None, np.zeros((3, 2))); m.C[:, :3] = (0.70, 0.84, 1.0); m.C[:, 3] = [0.42, 0.42, 0.0]; k.beams.append(m)
    with k.here(-2.9, -1.6, y=12.9, roll=13, pitch=-6):
        k.chandelier((0, 0, 0), 4.2, 1.35, 10, "#ffcf8a", 11.0, 13.0, missing=(1, 2, 6)); k.T("brass", mf.torus(0.8, 0.02, 14, 3).move(0, 0.55, 0))
        for i in range(8):
            a = i * math.pi / 4; k.T("brass", rod((0.8 * math.cos(a), 0.55, 0.8 * math.sin(a)), (0, 1.0, 0), 0.01)); k.P(octa((0.8 * math.cos(a), 0.42, 0.8 * math.sin(a)), 0.03, 0.09), (0.80, 0.90, 1.0))


# =============================================================================================== the street
MOON, EYE = "#ffd24a", "#ff4aa0"


def neon(k, path, color, r=0.06, closed=False, back=None):
    """A bent glass tube: bright core and a soft skirt of light."""
    pts = [np.asarray(p, float) for p in path]; pts = pts + pts[:1] if closed else pts; core = np.minimum(rgb(color) * 0.55 + 0.55, 1.0)
    for a, b in zip(pts[:-1], pts[1:]):
        k.glow(rod(a, b, r), core); d = unit(b - a); n = unit(np.cross(d, [0, 0, 1.0])); w = r * 4.2
        for sg in (-1, 1):
            m = mf.Mesh(np.array([a, b, b + n * sg * w, a + n * sg * w]), np.array([(0, 1, 2), (0, 2, 3)]), None, np.zeros((4, 2))); m.C[:, :3] = rgb(color); m.C[:, 3] = [0.55, 0.55, 0, 0]; k.beams.append(m)


def street(k):
    """What the balconies look at: wet asphalt far below, dark houses with a few lit windows, and one huge sign without a word."""
    k.on(None); zf = -36.0
    for i, (x, w, h, c) in enumerate(((-30, 15, 21, 0), (-15.5, 14, 25, 2), (-1, 15, 19, 1), (14, 15, 27, 3), (29, 15, 22, 0))):
        n = max(1, round(h / 12.5)); [k.quad("street", (x, -6 + h * (q + 0.5) / n, zf + (i % 2) * 1.2), (0, 0, 1), w, h / n, uv=k.houses["street:%d" % ((c + q) % 4)], tint=(0.9, 0.9, 1.0)) for q in range(n)]; k.T("black", mf.box(w + 0.3, 0.5, 0.8).move(x, -6 + h, zf + (i % 2) * 1.2 + 0.2), (0.7, 0.7, 0.9))
        for e in (-1, 1):
            k.P(mf.box(0.1, h, 1.4).move(x + e * (w / 2 - 0.06 - 0.02 * i), -6, zf + 0.6 + 0.03 * i), (0.05, 0.05, 0.08))
    for sg in (-1, 1):                                                       # the street runs away left and right
        k.quad("street", (sg * 37, 5, -25), (-sg, 0, 0), 24, 24, uv=k.houses["street:1"], tint=(0.6, 0.6, 0.75))
    for i in range(6):
        for j in range(2):
            m = mf.plane(12.5, 10.5, 1).move(-31.25 + i * 12.5, -6.0, -20.5 - j * 10.5); k.B("wet", m, (0.8, 0.8, 0.95))
    k.B("concrete", mf.box(74, 1.1, 0.4).move(0, -6.05, -15.6), (0.5, 0.5, 0.58))
    # the frame of the sign, on legs across the street
    zs = -21.0; steel = (1.0, 0.95, 1.1)
    for x in (-7.6, 7.6):
        k.T("black", mf.box(0.32, 23.4, 0.32).move(x, -6, zs), steel); k.T("black", mf.box(0.24, 21.0, 0.24).move(x, -6, zs - 2.4), steel)
        for q in range(9):
            y = -6 + q * 2.5; k.T("black", mf.beam((x, y, zs), (x, y + 2.5, zs - 2.4), 0.12, 0.12), steel)
    for y in (1.6, 17.0):
        k.T("black", mf.box(15.6, 0.34, 0.34).move(0, y, zs), steel)
    for q in range(6):
        x = -7.6 + q * 15.2 / 6; k.T("black", mf.beam((x, 1.7, zs - 0.1), (x + 15.2 / 6, 17.0, zs - 0.1), 0.11, 0.11), steel); k.T("black", mf.beam((x + 15.2 / 6, 1.7, zs - 0.1), (x, 17.0, zs - 0.1), 0.11, 0.11), steel)
    cx, cy, R_ = 0.0, 9.0, 6.4; z = zs + 0.28; a = np.linspace(math.radians(-218), math.radians(38), 25)            # a crescent on its back ...
    outer = [(cx + R_ * math.cos(t), cy + R_ * math.sin(t), z) for t in a]; tip0, tip1 = outer[0], outer[-1]; b = np.linspace(0, 1, 19); inner = []
    for t in b:
        x = tip1[0] + (tip0[0] - tip1[0]) * t; inner.append((x, tip0[1] - 6.6 * math.sin(math.pi * t) ** 0.75, z))
    neon(k, outer, MOON, 0.09); neon(k, inner, MOON, 0.09)
    p = np.array(outer); q_ = np.array([inner[int(round(i * 18 / 24))] for i in range(25)][::-1]); m = mf.Mesh(np.concatenate([p, q_]) - [0, 0, 0.16], np.array([t for i in range(24) for t in ((i, i + 1, i + 26), (i, i + 26, i + 25))]), None, np.zeros((50, 2))); k.B("cloth", m, (0.34, 0.24, 0.10))
    ey = cy + 1.9; ew, eh = 3.7, 1.75; up = [(cx - ew + 2 * ew * t, ey + eh * math.sin(math.pi * t), z) for t in np.linspace(0, 1, 15)]; lo = [(x, 2 * ey - y, zz) for x, y, zz in up]; neon(k, up, EYE, 0.085); neon(k, lo, EYE, 0.085)                                                                       # ... holding an open eye
    neon(k, [(cx + 1.25 * math.cos(t), ey + 1.25 * math.sin(t), z) for t in np.arange(16) * math.pi / 8], "#3ae0e8", 0.075, True); k.glow(mf.disc(0.52, 14).rotate(x=90).move(cx, ey, z), "#eaffff"); k.halo((cx, ey, z + 0.1), 2.4, "#3ae0e8", 0.35)
    for i in range(7):                                                       # lashes; two went dark
        t = math.radians(38 + i * 104 / 6); a_ = np.array([cx + 3.3 * math.cos(t) * 1.02, ey + 0.55 + 1.55 * math.sin(t), z]); b_ = a_ + np.array([math.cos(t), math.sin(t), 0]) * 1.05
        neon(k, [a_, b_], EYE, 0.07) if i not in (1, 4) else k.P(rod(a_, b_, 0.06), (0.25, 0.20, 0.24))
    k.lamp((-2.5, 7.0, -19.0), MOON, 60.0, 24.0); k.lamp((1.5, 11.0, -19.0), EYE, 62.0, 24.0); k.halo((0, 9, zs - 0.5), 13.0, "#ff8a7a", 0.10)
    g = np.random.default_rng(4)
    for i in range(110):                                                     # the rain curtain in front of the balconies
        x, y, z_ = g.uniform(-20, 20), g.uniform(-4, 14), g.uniform(-17.5, -15.4); h = g.uniform(0.7, 1.6); m = mf.Mesh(np.array([(x - 0.010, y, z_), (x + 0.010, y, z_), (x + 0.02, y + h, z_)]), np.array([(0, 1, 2)]), None, np.zeros((3, 2))); m.C[:, :3] = (0.78, 0.80, 1.0); m.C[:, 3] = [0.40, 0.40, 0.0]; k.beams.append(m)
    # the front of the hotel: balcony brackets, canopy over the entrance, bulbs
    for L in (SECOND, TOP):
        for x in np.arange(-18.75, 19, 5.0):
            k.T("black", mf.beam((x, Y[L] - 1.3, -10.3), (x, Y[L] - 0.52, -12.2), 0.12, 0.14)); k.T("black", mf.box(0.12, 0.14, 2.2).move(x, Y[L] - 0.64, -11.35))
    for x in (-3.6, 3.6):
        k.T("brass", rod((x, 0, -12.2), (x, 4.0, -12.2), 0.05)); k.T("brass", octa((x, 4.05, -12.2), 0.10))
    for i in range(9):
        x = -3.4 + i * 0.85; k.glow(octa((x, 3.96, -12.25), 0.05), "#ffd48a", 1.2); k.halo((x, 3.96, -12.27), 0.26, "#ffb95a", 0.30)
    k.B("cloth", mf.Mesh(np.array([(-3.7, 4.05, -12.3), (3.7, 4.05, -12.3), (3.7, 4.38, -10.3), (-3.7, 4.38, -10.3)]), np.array([(0, 1, 2), (0, 2, 3)]), None, np.zeros((4, 2))), (0.55, 0.10, 0.12)); k.quad("cloth", (0, 3.98, -12.31), (0, 0, -1), 7.4, 0.34, tint=(0.62, 0.12, 0.14))
    for x in (-6.25, 6.25, -16.25, 16.25):
        k.sconce((x + 1.6, 2.5, -10.26), (0, 0, -1), "#ffb75a", 2.0, 6.0)
    for L in (SECOND, TOP):
        for x in (-10.0, 3.0, 10.4):
            k.sconce((x, Y[L] + 2.4, -10.26), (0, 0, -1), "#ffb75a", 3.0, 8.0)
    for x in (-10, 0, 10):
        k.sconce((x + 3.0, -2.6, -10.26), (0, 0, -1), "#ff7a42", 6.0, 11.0); k.lamp((x - 3.5, -1.7, -13.2), "#ffb06a", 8.0, 12.0)


# =============================================================================================== the galleries round the hall
def posters(k, spots):
    for (x, z, n, y, w, cell) in spots:
        k.card(cell, (x, k.floor_y + y, z), n, w, w * 1.05, off=0.014, spin=((x * 7 + z * 3) % 7) - 3)


def booth(k, x, z, yaw, tint=(0.62, 0.10, 0.12), lamp=TUNGSTEN, power=2.6):
    """Two benches and a table against a wall (back at -z)."""
    with k.here(x, z, yaw):
        for e in (-1, 1):
            with k.here(e * 1.05, 0.10, yaw=-e * 90):
                k.bx("leather", 1.5, 0.42, 0.55, 0, 0, 0, tint); k.bx("leather", 1.5, 0.75, 0.16, 0, 0.40, -0.24, tint, rx=-5); k.bx("wood", 1.56, 0.06, 0.22, 0, 1.14, -0.28, (0.6, 0.5, 0.5)); k.block((0, 0.58, -0.10), (1.5, 1.16, 0.60), "cloth booth")
        k.bx("wood", 0.80, 0.05, 1.35, 0, 0.72, 0.05, (0.8, 0.7, 0.7)); k.T("steel", rod((0, 0, 0.1), (0, 0.72, 0.1), 0.05)); k.block((0, 0.37, 0.05), (0.8, 0.74, 1.35), "wood table"); k.table_lamp(0.77, lamp, power, 6.0, 0, -0.42)
        k.bottle(0.2, 0.77, 0.1, (0.50, 0.24, 0.06)); k.bottle(-0.15, 0.77, 0.35, (0.10, 0.36, 0.16)); k.bottle(0.05, 0.77, 0.5, (0.50, 0.24, 0.06), lie=40)


def pa_tower(k, x, z, yaw, n=2, w=1.25, horn=True):
    with k.here(x, z, yaw):
        for i in range(n):
            with k.here(0.02 * (-1) ** i, 0, yaw=3 * (-1) ** i, up=i * 1.18):
                k.amp(w, 1.16, 0.80, solid=False)
        if horn:
            with k.here(0, 0, yaw=-6, up=n * 1.18):
                k.boxed(w * 0.9, 0.55, 0.6, "case", 0, 0, 0)
        k.block((0, (n * 1.18 + (0.55 if horn else 0)) / 2, 0), (w, n * 1.18 + (0.55 if horn else 0), 0.8), "wood tower")


def ring_club(k):
    k.on(CLUB); cols = ["#c4182c", "#5a0c30", "#e0561c", "#2a0a24", "#8c1038", "#e08a2a"]; g = np.random.default_rng(3)
    for i in range(6):                                                       # the lit dance floor under the big hole
        for j in range(8):
            x, z = -3.75 + 1.25 * (i + 0.5), -6.25 + 1.25 * (j + 0.5); c = rgb(cols[int(g.integers(6))]); dead = g.random() < 0.18; k.quad("glow", (x, Y[0] + 0.014, z), (0, 1, 0), 1.17, 1.17, (0, 0, 1), tint=c * (0.12 if dead else 0.72))
    for (x, z) in ((-2.4, -4.4), (2.4, -4.4), (-2.4, 1.6), (2.4, 1.6)):
        k.lamp((x, Y[0] + 0.7, z), "#ff5a3a", 5.5, 8.5)
    for (a, b) in (((-3.85, -6.35), (3.85, -6.35)), ((3.85, -6.35), (3.85, 3.85)), ((3.85, 3.85), (-3.85, 3.85)), ((-3.85, 3.85), (-3.85, -6.35))):
        k.T("brass", mf.beam((a[0], Y[0] + 0.02, a[1]), (b[0], Y[0] + 0.02, b[1]), 0.16, 0.05))
    booth(k, -11.55, 3.2, 90); booth(k, 11.55, -2.6, 270, power=2.2); booth(k, 11.55, 9.7, 270); booth(k, -6.0, -9.05, 0); booth(k, 6.6, -9.05, 0, power=2.4)
    pa_tower(k, 6.35, 11.3, 188); pa_tower(k, -6.75, 11.35, 172); pa_tower(k, -11.2, -6.2, 60, 1); pa_tower(k, 0.4, 5.4, 25, 1, horn=False); trunks(k, -8.8, -0.8, 82, 1.9)
    for (x, z, q) in ((-9.6, 0.2, 0), (8.6, 3.2, 1), (3.9, 9.6, 1), (-3.4, 9.4, 0), (-3.2, -8.6, 1)):         # standing tables, chest high
        with k.here(x, z):
            k.round_table(0.38, 1.08, style="black", tint=(1.2, 1.0, 1.0)); k.candle((0.05, 1.08, 0), power=1.5, color="#ff9a4a"); k.bottle(-0.16, 1.08, 0.1, (0.10, 0.36, 0.16)); k.bottle(0.18, 1.08, 0.12, (0.50, 0.24, 0.06)) if q else None
    for (x, z) in ((-10.8, 0.4), (9.6, 3.9), (4.8, 10.2)):
        with k.here(x, z):
            k.stool()
    with k.here(1.6, 8.6, yaw=20):
        k.stool(); k.bottle(0.6, 0.0, 0.3, (0.10, 0.36, 0.16), lie=70)
    # red tubes run round the walls just under the ceiling and guide the eye to the doors
    for p in ([(-12.2, -10), (-12.2, 12.2)], [(12.2, -10), (12.2, 12.2)], [(-12.2, -9.7), (12.2, -9.7)]):
        neon(k, [(p[0][0], Y[0] + 3.86, p[0][1]), (p[1][0], Y[0] + 3.86, p[1][1])], "#ff2a1e", 0.03)
    for (x, z, c, w) in ((-10, -7.6, RED, 6.0), (10, -7.6, RED, 6.0), (-10, 7.4, RED, 6.0), (10, 6.6, RED, 5.5), (0, -8.3, "#ff7a3a", 5.5), (-1.0, 8.6, "#ff3a4a", 5.0), (-10, 0.0, "#ff7a3a", 4.0), (10, 0.4, "#ff7a3a", 4.0)):
        k.pendant((x, Y[0] + 3.35, z), Y[0] + 4.4, "#ff5a40" if c == RED else c, w * 2.8, 12.0, 0.30)
    posters(k, [(-12.36, -6.4, (1, 0, 0), 1.9, 0.75, "bolt"), (-12.36, 0.75, (1, 0, 0), 2.35, 0.8, "eyeposter"), (-12.36, 5.7, (1, 0, 0), 2.3, 0.8, "handposter"), (12.36, 4.2, (-1, 0, 0), 1.8, 0.8, "eyeposter"), (12.36, 8.0, (-1, 0, 0), 2.3, 0.8, "bolt"), (12.36, -8.7, (-1, 0, 0), 1.9, 0.8, "handposter"), (-10.4, -9.74, (0, 0, 1), 1.9, 0.9, "eyeposter"), (3.4, -9.74, (0, 0, 1), 1.9, 0.8, "bolt"), (10.6, -9.74, (0, 0, 1), 1.9, 0.9, "handposter"), (11.9, 12.24, (0, 0, -1), 2.0, 0.6, "eyeposter")])
    # the mirror ball came down with the piano and nobody moved it
    with k.here(-1.5, -1.4, up=0.72, yaw=20, pitch=14):
        m = mf.sphere(0.72, 12, 8).flat(); g = np.random.default_rng(1); q = np.repeat(g.random(m.nt // 1), 3)[: m.nv]; m.C[:, :3] = np.stack([0.30 + 0.75 * q ** 3, 0.26 + 0.50 * q ** 3, 0.34 + 0.52 * q ** 3], 1); k.B("glow", m); k.block((0, 0, 0), (1.05, 1.05, 1.05), "glass ball"); k.T("steel", rod((0, 0.7, 0), (0.1, 0.95, 0.1), 0.05))
    for i in range(26):                                                      # its spots, scattered over floor and walls
        a, r = g.uniform(0, 6.28), g.uniform(2.5, 9.5); k.quad("glow", (-1.5 + r * math.cos(a), Y[0] + 0.02, -1.4 + r * math.sin(a)), (0, 1, 0), 0.16, 0.22, (math.cos(a), 0, math.sin(a)), tint=(0.95, 0.42, 0.34))
    k.decal((-4.6, Y[0], -7.8), (0, 1, 0), 1.6, "shards", (0, 0, 1)); k.decal((3.0, Y[0], 6.2), (0, 1, 0), 1.8, "confetti", (0, 0, 1)); k.decal((9.0, Y[0], -4.6), (0, 1, 0), 0.9, "cards", (0, 0, 1)); k.decal((-9.0, Y[0], -4.0), (0, 1, 0), 0.8, "boots", (0, 0, 1), spin=40)


def ring_lobby(k):
    k.on(LOBBY)
    for x, z in ((-10, -7.4), (10, -7.4), (-10, 9.9), (10, 9.9)):
        k.chandelier((x, Y[1] + 3.0, z), Y[1] + 4.4, 0.55, 6, "#ffb055", 5.6, 11.0)
    k.chandelier((0, Y[1] + 3.15, -7.6), Y[1] + 4.4, 0.62, 8, "#ffb760", 4.6, 10.0); k.chandelier((0, Y[1] + 3.05, 10.0), Y[1] + 4.4, 0.55, 6, "#ffb055", 5.0, 10.0)
    for x, z, n in ((-12.2, 0.6, (1, 0, 0)), (12.2, 0.0, (-1, 0, 0)), (12.2, 6.25, (-1, 0, 0)), (-3.4, -9.74, (0, 0, 1)), (3.4, -9.74, (0, 0, 1)), (-12.2, 4.4, (1, 0, 0))):
        k.sconce((x, Y[1] + 2.35, z), n, "#ffaa48", 2.2, 5.5)
    # sofas with something to hide behind at two heights
    with k.here(-9.2, -5.0, yaw=155):
        k.sofa(1.9, (0.50, 0.13, 0.12)); k.pillow(-0.5, 0.5, 0.0, 20, 0.5, 0.36, (0.95, 0.72, 0.30))
    with k.here(-10.5, -4.3, yaw=100):
        k.round_table(0.42, 0.46); k.boxed(0.36, 0.02, 0.36, "pizza", 0, 0.47, 0, ry=20); k.bottle(0.25, 0.46, 0.2, (0.10, 0.36, 0.16))
    with k.here(9.6, 3.6, yaw=265):
        k.sofa(1.9, (0.16, 0.34, 0.24))
    with k.here(9.4, 0.2, yaw=300):
        k.sofa(1.05, (0.16, 0.34, 0.24), seats=1)
    for x, z in ((-11.6, 11.7), (11.7, -4.6), (-8.6, 12.0), (11.7, 11.7)):
        with k.here(x, z):
            k.palm(1.7, True, seed=int(x * 3 + z) % 50 + 60); k.block((0, 0.25, 0), (0.5, 0.5, 0.5), "metal pot")
    # the bell trolley: a brass bird cage on wheels, stacked with cases; tall cover at the foot of the stair
    for x, z, yw in ((2.0, 9.9, 70), (-10.2, 1.4, 5), (8.8, -9.0, 80)):
        trolley(k, x, z, yw)
    trunks(k, -9.6, -0.7, 54, 2.1); trunks(k, -9.7, 5.15, -52, 1.4)
    with k.here(8.75, 6.3, yaw=64):
        k.folding_screen(1.9, 2.05, (0.55, 0.20, 0.16))
    with k.here(-11.95, 7.95, yaw=90):                                       # the tall clock stopped at the moment the piano fell
        k.bx("wood", 0.62, 2.45, 0.40, 0, 0, 0, (0.8, 0.7, 0.6)); k.bx("wood", 0.76, 0.12, 0.52, 0, 2.42, 0); k.round_card("clock", (0, 2.02, 0.21), (0, 0, 1), 0.25); k.bx("black", 0.34, 1.10, 0.02, 0, 0.45, 0.20); k.T("brass", rod((0, 1.5, 0.23), (0.09, 0.75, 0.23), 0.012)); k.T("brass", octa((0.09, 0.72, 0.23), 0.07)); k.block((0, 1.2, 0), (0.62, 2.4, 0.42), "wood clock")
    # what came down with the piano
    k.rubble((0.4, Y[1], 2.9), 12, 1.4, 4, (0.16, 0.42), "plaster"); k.rubble((-2.6, Y[1], -2.6), 8, 1.0, 5, (0.14, 0.34), "plaster"); k.rubble((2.6, Y[1], -2.2), 8, 1.0, 6, (0.14, 0.34), "plaster")
    for x, z, yw, p in ((2.9, 0.6, 30, 12), (-3.0, 1.9, -50, 9)):            # two slabs of ceiling lean on each other: chest-high cover
        with k.here(x, z, yaw=yw, pitch=p, up=0.02):
            k.B("plaster", mf.box(1.7, 0.95, 0.24), (0.9, 0.82, 0.72)); k.block((0, 0.48, 0), (1.7, 0.95, 0.24), "stone slab"); k.rods("steel", [((-0.6, 0.9, 0), (-0.7, 1.22, 0.08)), ((0.1, 0.9, 0), (0.05, 1.12, -0.06)), ((0.6, 0.9, 0), (0.78, 1.16, 0.05))], 0.014)
    for (x, z, n, w, h, c) in ((-12.35, -5.9, (1, 0, 0), 0.9, 0.95, "bones"), (12.35, -8.2, (-1, 0, 0), 0.9, 0.95, "cat"), (12.35, 11.3, (-1, 0, 0), 0.85, 0.9, "sea"), (-9.6, -9.74, (0, 0, 1), 0.95, 1.0, "sea"), (9.6, -9.74, (0, 0, 1), 0.95, 1.0, "bones"), (11.4, 12.24, (0, 0, -1), 0.85, 0.9, "gold")):
        k.picture_frame((x, Y[1] + 2.35, z), n, w, h, c, spin=(x * 3 + z) % 5 - 2)
    k.rug(2.6, 3.6, x=0, z=-7.6); k.rug(2.2, 3.2, x=-10, z=-0.4 + 9.0, spin=90); k.rug(2.2, 3.2, x=10, z=7.2, spin=0)
    k.decal((4.6, Y[1], -6.6), (0, 1, 0), 0.9, "boots", (0, 0, 1), spin=200); k.decal((-1.8, Y[1], -5.2), (0, 1, 0), 1.6, "shards", (0, 0, 1)); k.decal((9.2, Y[1], 10.2), (0, 1, 0), 0.9, "cards", (0, 0, 1))
    # phone booths in the niche: one phone still off the hook
    for i in range(2):
        x = -11.4 + i * 1.36
        for e in (-1, 1):
            k.T("wood", mf.box(0.09, 2.6, 1.1).move(x + e * 0.62, 0, 14.15), (0.9, 0.72, 0.6)); s.box_collider((x + e * 0.62, 1.3, 14.15), (0.09, 2.6, 1.1), name="wood booth")
        k.T("wood", mf.box(1.34, 0.36, 1.12).move(x, 2.5, 14.15), (0.9, 0.72, 0.6)); k.card("phone", (x, 1.45, 14.72), (0, 0, -1), 0.44, 0.62); k.glow(mf.box(0.9, 0.16, 0.02).move(x, 2.60, 13.57), "#7cff9e", 1.0); k.bulb((x, 2.38, 14.2), "#7cff9e", 2.6, 6.0, 0.05, 0.4)
    k.rods("black", [((-10.2, 1.3, 14.6), (-10.12, 0.62, 14.45)), ((-10.12, 0.62, 14.45), (-10.0, 0.50, 14.4))], 0.014); DONE.add("phones")


def trunks(k, x, z, yaw, w=1.5):
    """Three trunks on top of each other, higher than a head: they cut the long views and give full cover."""
    with k.here(x, z, yaw):
        k.boxed(w, 0.92, 0.62, "case", 0, 0, 0); k.boxed(w * 0.92, 0.66, 0.58, "suit:1", 0.03, 0.93, 0, ry=4); k.boxed(w * 0.78, 0.60, 0.52, "suit:3", -0.05, 1.60, 0, ry=-7); k.block((0, 1.1, 0), (w, 2.2, 0.62), "wood trunk")


def trolley(k, x, z, yaw, load=True):
    with k.here(x, z, yaw):
        k.bx("wood", 1.25, 0.06, 0.66, 0, 0.20, 0, (0.8, 0.25, 0.22)); k.bx("brass", 1.31, 0.05, 0.72, 0, 0.15, 0)
        for a in (-0.56, 0.56):
            for b in (-0.27, 0.27):
                k.T("brass", rod((a, 0.2, b), (a, 1.55, b), 0.022)); k.T("brass", rod((a, 1.55, b), (a * 0.45, 1.88, b * 0.4), 0.022)); k.T("black", mf.torus(0.07, 0.03, 7, 3).rotate(z=90).move(a, 0.08, b))
        k.T("brass", rod((-0.25, 1.88, 0), (0.25, 1.88, 0), 0.03)); k.T("brass", octa((0, 1.98, 0), 0.07, 0.09))
        if load:
            k.boxed(0.95, 0.56, 0.42, "suit:0", 0, 0.26, 0, ry=3); k.boxed(0.80, 0.44, 0.40, "suit:1", 0.05, 0.83, 0, ry=-7); k.boxed(0.52, 0.34, 0.34, "suit:3", -0.1, 1.28, 0, ry=12)
        k.block((0, 0.8, 0), (1.2, 1.6, 0.6), "wood trolley")


def ring_second(k):
    k.on(SECOND); y = Y[2]
    for x, z, c, w in ((-10, -7.5, TEAL, 6.0), (10, -7.5, TEAL, 6.0), (-10, 10, TEAL, 6.0), (10, 10, TEAL, 6.0), (0, -7.5, "#7af0dc", 5.0), (-10, 1.25, "#7af0dc", 4.6), (10, 1.25, "#7af0dc", 4.6), (0, 10, "#7af0dc", 5.0)):
        k.pendant((x, y + 3.2, z), y + 4.4, c, w, 11.0, 0.28, "white", (0.75, 1.0, 0.96))
    for x, z, n in ((-12.2, 1.8, (1, 0, 0)), (12.2, 3.4, (-1, 0, 0)), (12.2, 9.0, (-1, 0, 0)), (-12.2, -8.4, (1, 0, 0)), (-3.4, -9.74, (0, 0, 1)), (3.4, -9.74, (0, 0, 1)), (12.2, -4.2, (-1, 0, 0)), (-4.6, 12.24, (0, 0, -1)), (6.4, 12.24, (0, 0, -1))):
        k.sconce((x, y + 2.3, z), n, PINK if z > 0 else "#ff7ab8", 2.0, 5.5, (1.0, 0.9, 0.85))
    for (x, z, n, c) in ((-12.35, -3.9, (1, 0, 0), "cat"), (12.35, -6.6, (-1, 0, 0), "gold"), (12.35, 1.2, (-1, 0, 0), "bones"), (-10.0, -9.74, (0, 0, 1), "sea"), (9.6, -9.74, (0, 0, 1), "cat"), (-9.0, 12.24, (0, 0, -1), "gold"), (8.4, 12.24, (0, 0, -1), "bolt")):
        k.picture_frame((x, y + 2.3, z), n, 0.8, 0.85, c, spin=(x * 5 + z) % 9 - 4)
    # breakfast nobody opened the door for: trolleys as waist-high cover, a sofa and a mattress as shields
    for x, z, yw in ((-8.7, -6.4, 20), (8.9, 4.4, 95), (-3.9, 9.2, 60), (4.6, -8.8, 15)):
        room_service(k, x, z, yw)
    with k.here(9.0, -4.4, yaw=290):
        k.sofa(1.9, (0.86, 0.30, 0.52))
    with k.here(-9.0, 7.0, yaw=60, roll=0):                                  # a mattress on its edge, left where somebody gave up
        k.bx("cloth", 1.9, 1.15, 0.26, 0, 0, 0, (0.95, 0.90, 0.92), rx=-7); k.block((0, 0.58, 0), (1.9, 1.15, 0.28), "cloth mattress")
    with k.here(-11.9, 5.6, yaw=90):
        k.dresser(1.2, 0.92, 0.46, 3, (1.0, 0.95, 0.9), open_=(1,)); k.table_lamp(0.95, "#ffc48a", 2.0, 5.5)
    with k.here(11.9, 8.35, yaw=270):
        k.dresser(1.1, 0.92, 0.46, 3, (1.0, 0.95, 0.9), open_=(2,)); k.tv(0.6, "heartshow", 1.6, PINK)
    with k.here(6.4, 11.75, yaw=180):
        k.sofa(1.2, (0.20, 0.52, 0.50), seats=1)
    for i, (x, z, yw) in enumerate(((-11.2, -1.6, 80), (10.9, 11.3, 230), (3.0, -6.2, 120))):
        with k.here(x, z, yaw=yw):
            k.chair((1, 0.95, 0.9), (0.20, 0.52, 0.50)) if i != 1 else k.tv(0.7, "static:0", 2.0)
    k.decal((-7.9, y, 9.6), (0, 1, 0), 1.6, "shards", (0, 0, 1)); k.decal((7.6, y, -7.6), (0, 1, 0), 0.8, "cards", (0, 0, 1)); k.decal((-9.8, y, -2.2), (0, 1, 0), 0.9, "boots", (0, 0, 1), spin=15)
    for (x, z, n, c, w, tn) in ((-12.36, 2.9 + 3.2, (1, 0, 0), "crown", 0.9, PINK), (12.36, -8.6, (-1, 0, 0), "splat:0", 1.4, TEAL), (-5.0 + 0.2, 12.36, (0, 0, -1), "catmark", 0.9, PINK), (-7.4, -9.86, (0, 0, 1), "splat:3", 1.3, PINK)):
        k.decal((x, y + 1.9, z), n, w, c, tint=rgb(tn))


def room_service(k, x, z, yaw):
    with k.here(x, z, yaw):
        for e in (0.22, 0.80):
            k.bx("steel", 1.0, 0.04, 0.58, 0, e, 0)
        for a in (-0.47, 0.47):
            for b in (-0.26, 0.26):
                k.T("steel", rod((a, 0.05, b), (a, 0.98, b), 0.018))
        P_ = [(-0.54, 0.845, 0.33), (0.54, 0.845, 0.33), (0.54, 0.40, 0.36), (0.18, 0.30, 0.37), (-0.2, 0.42, 0.36), (-0.54, 0.34, 0.37)]
        for sg in (-1, 1):
            m = mf.Mesh(np.array(P_) * [1, 1, sg], np.array([(0, 1, 2), (0, 2, 3), (0, 3, 4), (0, 4, 5)]), None, np.zeros((6, 2))); k.B("cloth", m, (0.92, 0.88, 0.80))
        k.quad("cloth", (0, 0.846, 0), (0, 1, 0), 1.08, 0.66, (0, 0, 1), tint=(0.95, 0.92, 0.84)); m = mf.lathe([(0.20, 0.0), (0.17, 0.10), (0.02, 0.17)], 10); k.T("steel", m.move(-0.20, 0.86, 0.02), (1.2, 1.2, 1.2)); k.T("steel", octa((-0.20, 1.05, 0.02), 0.028)); k.bottle(0.26, 0.85, 0.05, (0.10, 0.30, 0.14), 0.34); k.P(mf.cylinder(0.05, 0.10, 6, True, 0.06).move(0.10, 0.85, -0.14), (0.95, 0.75, 0.25)); k.block((0, 0.45, 0), (1.0, 0.9, 0.58), "metal trolley")


def ring_top(k):
    k.on(TOP); y = Y[3]
    for x, z, c, w in ((-10, -7.5, "#a884f0", 5.5), (10, -7.5, "#a884f0", 5.5), (-10, 10, "#a884f0", 5.5), (10, 10, "#a884f0", 5.5), (0, -7.5, "#ffb066", 4.6), (0, 10, "#c8b4ff", 5.0), (-10, 1.25, "#ffb066", 3.8)):
        g = np.random.default_rng(int(abs(x * 7 + z * 3)) + 1); h = y + g.uniform(2.9, 3.4); k.T("black", rod((x, y + 4.4, z), (x, h + 0.3, z), 0.010)); m = mf.sphere(0.34, 10, 7).scale(1, 0.92, 1); m.C[:, :3] = rgb(c) ** 1.5 * (0.62 + 0.42 * np.abs(np.sin(m.P[:, 1:2] * 22))); k.B("glow", m.move(x, h, z)); k.halo((x, h, z), 0.95, c, 0.13); k.lamp((x, h - 0.45, z), c, w, 11.0)      # paper lanterns
    g = np.random.default_rng(6)
    for i in range(20):                                                      # balloons that got away
        a = g.uniform(0, 6.28); x, z = g.choice([-1, 1]) * g.uniform(8.0, 12.0), g.uniform(-9.5, 12.0); x, z = (x, z) if g.random() < 0.55 else (g.uniform(-7, 7), g.choice([-1, 1]) * 9.2 + 0.8); k.balloon((x, y + g.uniform(3.7, 4.12), z), ["#ff3f98", "#ffd23a", "#36d0c0", "#8a5aff", "#f4efe2"][i % 5], g.uniform(0.6, 1.4))
    with k.here(-9.9, -3.6, yaw=50):
        k.folding_screen(2.1, 2.05, (0.42, 0.30, 0.62))
    with k.here(-8.7, -1.4, yaw=90):
        k.sofa(1.9, (0.36, 0.18, 0.52))
    with k.here(9.0, 8.6, yaw=205):
        k.sofa(1.9, (0.36, 0.18, 0.52)); k.bottle(-0.4, 0.56, 0.1, (0.10, 0.30, 0.14), lie=30)
    with k.here(3.0, -8.4, yaw=75):
        k.table(1.6, 0.8, 0.78, tint=STYLE[TOP][1]); [k.bottle(a, 0.78, b, c) for a, b, c in ((-0.5, 0.1, (0.10, 0.30, 0.14)), (-0.3, -0.2, (0.45, 0.20, 0.06)), (0.35, 0.12, (0.10, 0.30, 0.14)))]; k.boxed(0.42, 0.03, 0.42, "pizza", 0.05, 0.785, -0.05, ry=15)
    with k.here(-4.0, 9.4, yaw=195):
        k.amp(1.15, 1.15, 0.5, head=True)
    with k.here(-10.0, 2.85, yaw=124):
        k.wardrobe(1.7, 2.15, 0.6, tint=(0.85, 0.75, 0.95))
    with k.here(9.9, 3.75, yaw=52):
        k.wardrobe(1.5, 2.15, 0.6, tint=(0.70, 0.85, 0.95))
    with k.here(10.9, -4.2, yaw=300):
        k.boxed(1.2, 0.72, 0.62, "case", 0, 0, 0); k.boxed(1.0, 0.60, 0.56, "case:2", 0.04, 0.73, 0, ry=9); k.block((0, 0.66, 0), (1.2, 1.32, 0.62), "wood case")
    # buckets and a bathtub toy catch the rain from the broken roof
    for x, z in ((-8.4, 2.6), (3.6, 8.6), (6.2, -6.4), (-6.6, 8.4)):
        k.T("steel", mf.lathe([(0.13, 0.0), (0.17, 0.30), (0.18, 0.31)], 9).move(x, y, z)); k.P(mf.disc(0.155, 9).move(x, y + 0.24, z), (0.16, 0.24, 0.36))
    for (x, z, n, c, w, tn) in ((-12.36, -8.4, (1, 0, 0), "ringbolt", 1.0, VIOLET), (-12.36, 8.6, (1, 0, 0), "eyemark", 1.0, "#ffd24a"), (12.36, 10.8, (-1, 0, 0), "skull", 1.0, "#ff7ab8"), (12.36, -8.4, (-1, 0, 0), "crown", 1.0, "#ffd24a"), (5.4, 12.36, (0, 0, -1), "splat:4", 1.6, VIOLET)):
        k.decal((x, y + 1.9, z), n, w, c, tint=rgb(tn))
    for (x, z, n, c) in ((-12.35, 0.6, (1, 0, 0), "bones"), (-9.6, -9.74, (0, 0, 1), "gold"), (5.9, -9.74, (0, 0, 1), "cat"), (-6.2, 12.24, (0, 0, -1), "sea")):
        k.picture_frame((x, y + 2.35, z), n, 0.8, 0.85, c, spin=(x * 5 + z) % 11 - 5)
    k.decal((0, y, 10.6), (0, 1, 0), 2.4, "confetti", (0, 0, 1)); k.decal((-9.4, y, 8.2), (0, 1, 0), 2.2, "confetti", (0, 0, 1)); k.decal((9.0, y, -7.0), (0, 1, 0), 2.2, "confetti", (0, 0, 1)); k.decal((1.2, y, -6.6), (0, 1, 0), 1.7, "shards", (0, 0, 1))


# =============================================================================================== the rooms, floor by floor
LOOT, CARE = [], []                               # tops of tables where guns lie; places for health


def lit(*keys):
    DONE.update(keys)


def goods(k, x, y, z):
    """A gun lies here: (x, z) in the current coordinates, y above the floor."""
    LOOT.append(tuple(float(v) for v in k._pt((x, y + (k.floor_y if k.M is None else 0.0), z))))


# ----------------------------------------------------------------------------------------------- basement
def bar(k):
    k.on(CLUB); lit("bar"); y = Y[0]
    with k.here(-17.35, -3.2, yaw=90):                                       # the counter: flight cases under a plank (front = east)
        for i in range(6):
            k.boxed(1.16, 0.98, 0.70, ("case", "case:2")[i % 2], -2.95 + i * 1.18, 0, 0.02 * (-1) ** i, tint=(1.15, 1.0, 0.95))
        k.bx("wood", 7.4, 0.09, 0.92, 0, 0.98, 0.02, (1.0, 0.8, 0.7)); k.bx("brass", 7.4, 0.05, 0.05, 0, 0.26, 0.46); k.block((0, 0.54, 0), (7.2, 1.07, 0.8), "wood bar")
        for i, c in enumerate(("#ff7a2a", "#ff9a3a", "#ff7a2a")):
            k.pendant((-2.4 + i * 2.4, 2.35, 0.1), 4.4, c, 5.0, 8.5, 0.24, "brass")
        for i in range(5):
            with k.here(-2.8 + i * 1.4, 0.95):
                k.stool(0.80, (0.62, 0.14, 0.10))
        [k.bottle(a, 1.07, b, c) for a, b, c in ((-3.1, 0.2, (0.10, 0.36, 0.16)), (-0.9, 0.1, (0.50, 0.24, 0.06)), (0.5, 0.25, (0.10, 0.36, 0.16)), (2.9, 0.0, (0.55, 0.50, 0.42)))]; k.candle((1.3, 1.07, 0.1))
        with k.here(-0.6, -0.95, yaw=6):                                     # the barman has polished the same glass since the night of the piano
            k.bones("stand", None, hands=((-0.10, 1.22, 0.30), (0.12, 1.30, 0.32)), look=(-8, 10), coat=(0.08, 0.08, 0.10)); k.P(mf.cylinder(0.035, 0.11, 6, True, 0.045).move(0.0, 1.24, 0.36), (0.75, 0.86, 0.92)); k.P(octa((0, 1.40, 0.06), 0.05, 0.03), (0.75, 0.10, 0.14))
        goods(k, -1.9, 1.15, 0.05); goods(k, 2.1, 1.15, 0.05)
    with k.here(-19.70, -3.2, yaw=90):                                       # back bar, lit from below
        k.bx("wood", 7.4, 0.95, 0.42, 0, 0, 0.22, (0.8, 0.6, 0.5)); k.block((0, 0.5, 0.22), (7.4, 1.0, 0.44), "wood shelf")
        for i in range(3):
            u0, v0, u1, v1 = k.cells_["bottles"]; k.quad("glow", (-2.45 + i * 2.45, 1.86, 0.05), (0, 0, 1), 2.36, 1.60, tint=(0.55, 0.22, 0.07)); k.card("bottles", (-2.45 + i * 2.45, 1.80, 0.12), (0, 0, 1), 2.34, 1.56, tint=(1.5, 1.35, 1.2)); k.lamp((-2.45 + i * 2.45, 1.7, 0.75), "#ff9a4a", 1.8, 4.5)
        for e in (-3.7, -1.22, 1.22, 3.7):
            k.bx("wood", 0.12, 3.0, 0.20, e, 0, 0.10, (0.8, 0.6, 0.5))
        k.bx("wood", 7.6, 0.22, 0.34, 0, 2.95, 0.12, (0.8, 0.6, 0.5)); neon(k, [(-3.6, 3.30, 0.1), (3.6, 3.30, 0.1)], "#ff7a2a", 0.03)
    with k.here(-13.75, 4.62, yaw=180):                                      # the juke box in the corner still knows one song
        k.bx("wood", 0.98, 1.62, 0.55, 0, 0, 0, (0.7, 0.4, 0.35)); k.card("jukebox", (0, 0.90, 0.28), (0, 0, 1), 1.0, 1.78, tint=(1.5, 1.4, 1.3)); k.block((0, 0.8, 0), (1.0, 1.7, 0.6), "wood jukebox"); k.lamp((0, 1.1, 0.95), "#ffb04a", 4.5, 7.0)
    with k.here(-14.2, -6.3, yaw=25):
        k.round_table(0.45, 1.05, style="black"); k.candle((0, 1.05, 0.05), power=1.2)
    with k.here(-14.4, 0.6, yaw=-20):
        k.boxed(1.3, 0.80, 0.70, "case", 0, 0, 0); k.boxed(0.9, 0.62, 0.62, "case:2", 0.1, 0.81, 0, ry=14); k.block((0, 0.70, 0), (1.3, 1.42, 0.7), "wood case")
    k.round_card("dart", (-13.4, y + 1.85, -9.72), (0, 0, 1), 0.34); k.lamp((-13.4, y + 2.6, -8.9), "#ff9a4a", 1.6, 4.5)
    k.picture_frame((-18.6, y + 2.3, -9.74), (0, 0, 1), 0.9, 0.95, "gold"); k.decal((-14.6, y, -3.0), (0, 1, 0), 1.2, "shards", (0, 0, 1)); k.decal((-19.72 + 1.6, y + 2.6, 2.36), (0, 0, -1), 1.3, "splat:1", tint=(0.9, 0.35, 0.10)); CARE.append((-19.0, y, 1.7))


def toilets(k):
    k.on(CLUB); lit("toilets"); y = Y[0]; g = np.random.default_rng(2)
    with k.here(-18.55, 6.85, yaw=90):                                       # the throne, on a drum riser, under its own spotlight
        k.bx("ply", 2.5, 0.34, 2.0, 0, 0, 0, (0.5, 0.42, 0.40)); k.bx("brass", 2.56, 0.05, 2.06, 0, 0.32, 0); k.block((0, 0.18, 0), (2.5, 0.36, 2.0), "wood riser"); k.rug(1.7, 1.5, tint=(1.1, 0.9, 0.9), y=0.385)
        with k.here(0, -0.18, up=0.38):
            k.toilet((1.05, 0.80, 0.30), seat="brass"); k.block((0, 0.45, 0), (0.55, 0.9, 0.7), "ceramic throne")
            k.bones("sit", "crown", hands=((-0.30, 0.98, 0.52), (0.30, 0.98, 0.52)), look=(0, 22)); k.quad("props", (0, 0.98, 0.56), (0, 0.25, -1), 0.62, 0.44, uv=k.cells_["paper"], tint=(1.2, 1.2, 1.1)); k.quad("props", (0, 0.98, 0.57), (0, -0.25, 1), 0.62, 0.44, uv=k.cells_["paper"], tint=(1.2, 1.2, 1.1))
        for e in (-1, 1):
            k.T("brass", rod((e * 1.05, 0.38, 0.80), (e * 1.05, 1.25, 0.80), 0.03)); k.T("brass", octa((e * 1.05, 1.30, 0.80), 0.06))
        k.T("cloth", rod((-1.05, 1.18, 0.80), (0, 0.98, 0.82), 0.035), (1.0, 0.2, 0.2)); k.T("cloth", rod((0, 0.98, 0.82), (1.05, 1.18, 0.80), 0.035), (1.0, 0.2, 0.2))
        k.lamp((0, 3.9, 0.7), "#d8ff8a", 13.0, 6.5, (0, 0.6, 0), 34); k.light_beam((0, 4.3, 0.7), (0, 0.3, 0.1), 0.16, 0.95, "#d8ff8a", 0.16)
    for i, x in enumerate((-19.0, -15.0, -13.6)):                            # stalls along the north wall; the middle ones are gone
        with k.here(x, 11.72, yaw=180):
            k.toilet((0.80, 0.85, 0.70), lid=i != 1)
    for x, w in ((-19.88, 0), (-18.2, 1), (-15.8, 1), (-14.3, 1), (-12.7, 0)):
        if w:
            k.bx("white", 0.05, 1.95, 1.45, x, y + 0.18, 11.62, (0.62, 0.72, 0.50)); s.box_collider((x, y + 1.1, 11.62), (0.08, 2.1, 1.45), name="metal stall")
            k.decal((x + 0.03, y + 1.45, 11.6), (1, 0, 0), 0.7, ("skull", "crown", "catmark", "eyemark")[int(abs(x)) % 4], tint=(0.10, 0.10, 0.12)); k.decal((x - 0.03, y + 1.3, 11.5), (-1, 0, 0), 0.6, ("ringbolt", "skull", "crown", "catmark")[int(abs(x)) % 4], tint=(0.75, 0.10, 0.20))
    with k.here(-14.95, 10.9, yaw=140):
        k.bx("white", 1.15, 1.95, 0.05, 0, 0.18, 0, (0.62, 0.72, 0.50), rz=9)
    for z in (4.4 + 1.4, 6.9):                                               # basins on the east wall under a cracked mirror
        with k.here(-12.98, z, yaw=270):
            k.sink((0.85, 0.90, 0.78), mirror=(0.34, 0.46, 0.40)); k.decal((0.05, 1.65, -0.19), (0, 0, 1), 0.7, "crack:0", tint=1.6)
    for (x, z, n, yy, w, c, t) in ((-19.72, 4.2, (1, 0, 0), 1.7, 1.0, "skull", "#ff3a4a"), (-19.72, 10.6, (1, 0, 0), 2.2, 0.8, "ringbolt", "#1c1a20"), (-12.78, 10.5, (-1, 0, 0), 1.8, 0.9, "catmark", "#1c1a20"), (-15.13, 3.6, (-1, 0, 0), 1.7, 0.9, "eyemark", "#ff3a4a"), (-16.6, 2.62, (0, 0, 1), 1.8, 0.8, "crown", "#1c1a20"), (-14.0, 5.12, (0, 0, 1), 1.7, 0.8, "skull", "#ff3a4a"), (-17.0, 12.22, (0, 0, -1), 3.0, 1.1, "splat:2", "#b8ff5a")):
        k.decal((x, y + yy, z), n, w, c, tint=rgb(t))
    k.pendant((-14.6, y + 3.0, 8.4), y + 4.4, "#b8ff5a", 6.0, 9.0, 0.24, "white"); k.pendant((-17.4, y + 3.1, 3.7), y + 4.4, "#b8ff5a", 4.0, 7.5, 0.24, "white"); k.pendant((-18.6, y + 3.0, 10.4), y + 4.4, "#b8ff5a", 3.6, 7.0, 0.24, "white")
    for i in range(11):                                                      # toilet paper, everywhere
        x, z = g.uniform(-19.2, -13.3), g.uniform(3.0, 11.0); k.P(mf.cylinder(0.055, 0.10, 7).rotate(x=90 * (i % 2), y=i * 40).move(x, y + 0.055 * (i % 2), z), (0.92, 0.92, 0.88))
    m = [(-15.2, 0.03, 8.0), (-15.9, 0.03, 7.3), (-15.6, 0.03, 6.4), (-16.6, 0.03, 5.5), (-16.2, 0.03, 4.5)]
    for a, b in zip(m[:-1], m[1:]):
        k.P(mf.beam((a[0], y + a[1], a[2]), (b[0], y + b[1], b[2]), 0.11, 0.012), (0.92, 0.92, 0.88))
    k.decal((-15.6, y, 9.6), (0, 1, 0), 1.7, "damp", (0, 0, 1), tint=0.5)
    with k.here(-15.75, 7.55, yaw=15):
        k.boxed(0.9, 0.85, 0.6, "case"); k.block((0, 0.43, 0), (0.9, 0.86, 0.6), "wood case"); goods(k, 0, 0.93, 0)


def stage(k):
    k.on(CLUB); lit("stage"); y = Y[0]; g = np.random.default_rng(4)
    for i in range(9):                                                       # the wall of amplifiers
        n = (2, 3, 3, 2, 3, 3, 2, 3, 2)[i]
        with k.here(-6.1 + i * 1.24, 19.30, yaw=180 + g.uniform(-3, 3)):
            for q in range(n):
                with k.here(g.uniform(-0.03, 0.03), 0, up=q * 1.12):
                    k.amp(1.16, 1.11, 0.62, head=q == n - 1 and n < 3, solid=False)
            k.block((0, n * 0.56, 0), (1.2, n * 1.12, 0.66), "wood amplifier")
    with k.here(-1.2, 17.35, yaw=180):
        k.bx("ply", 2.7, 0.30, 2.1, 0, 0, -0.30, (0.42, 0.34, 0.34)); k.bx("steel", 2.74, 0.04, 2.14, 0, 0.28, -0.30); k.block((0, 0.16, -0.3), (2.7, 0.32, 2.1), "wood riser")
        with k.here(0, 0.1, up=0.33):
            k.drum_kit((0.80, 0.14, 0.30))
    with k.here(0.9, 14.35, yaw=188):                                        # the singer holds the last note
        k.bones("stand", "hair", hands=((-0.42, 1.24, 0.10), (0.16, 0.98, 0.24)), look=(0, -20), coat=(0.12, 0.10, 0.14))
        with k.here(0.36, 0.20, up=0.72, roll=64, pitch=-6):
            k.guitar((1.1, 0.24, 0.20), "bolt")
        with k.here(-0.02, 0.52):
            k.mic(1.52, False)
    for x, yw in ((-4.9, 168), (3.6, 195)):
        with k.here(x, 14.5, yaw=yw):
            k.mic(1.5)
    for x in (-6.2, -3.7, 2.6, 4.2):                                         # wedge monitors along the lip of the stage: knee-high cover
        with k.here(x, 12.98, yaw=0):
            m = mf.wedge(0.95, 0.46, 0.60); k.T("black", m); k.quad("props", (0, 0.24, -0.01), (0, 0.80, 0.60), 0.86, 0.60, (0, 0.6, -0.8), k.cells_["amp4"]); k.block((0, 0.22, 0), (0.95, 0.44, 0.6), "wood monitor")
    k.bx("brass", 12.4, 0.10, 0.10, -1.25, y, 12.55)
    for i in range(12):
        x = -6.9 + i * 1.03; k.glow(octa((x, y + 0.14, 12.60), 0.05), "#ff5a8a", 1.2)
    for x, z, c, tx in ((-5.0, 13.4, "#ff2f6e", -3.5), (-1.2, 13.2, "#ffd0a0", -0.6), (2.6, 13.4, "#ff2f6e", 1.5), (-6.4, 16.6, "#ff2f6e", -5.0), (4.0, 16.4, "#ff2f6e", 3.4)):
        p = np.array([x, y + 3.95, z]); q = np.array([tx, y + 0.8, z + (2.6 if z < 14 else -1.6)]); d = unit(q - p); m = mf.lathe([(0.07, 0.0), (0.11, 0.08), (0.12, 0.34)], 8); M = np.eye(4); M[:3, :3] = look_rotation(tuple(d), (0, 1, 0)); M[:3, 3] = p; k.T("black", m.rotate(x=90).transform(M), (1.4, 1.4, 1.5)); k.glow(mf.disc(0.11, 8).rotate(x=90).move(0, 0, 0.33).transform(M), c, 1.2); k.lamp(p + d * 0.45, c, 19.0, 10.0, q, 46); k.light_beam(p + d * 0.36, p + d * 3.6, 0.11, 0.85, c, 0.20)
    k.rods("steel", [((-7.2, y + 4.12, 13.3), (4.8, y + 4.12, 13.3)), ((-7.2, y + 3.90, 13.3), (4.8, y + 3.90, 13.3))], 0.03)
    k.lamp((-1.2, y + 2.6, 15.4), "#ff5a88", 11.0, 11.0)
    with k.here(2.9, 17.0, yaw=150):
        k.boxed(1.3, 1.1, 0.75, "case"); k.block((0, 0.55, 0), (1.3, 1.1, 0.75), "wood case"); goods(k, 0, 1.18, 0)
    with k.here(-5.3, 16.4, yaw=200, pitch=-14, up=0.05):
        k.guitar((0.24, 0.62, 0.72), "round")
    pts = [(-4.9, 14.6), (-4.0, 15.6), (-4.6, 16.8), (-3.4, 17.9), (-2.6, 19.0)]
    for a, b in zip(pts[:-1], pts[1:]):
        k.T("black", rod((a[0], y + 0.03, a[1]), (b[0], y + 0.03, b[1]), 0.018))
    for e in (-7.30, 4.80):
        k.drape((e, y + 4.35, 13.4), (0, 0, 1), (1 if e < 0 else -1, 0, 0), 1.7, 4.2, (0.50, 0.05, 0.09), 6)


def kegs(k):
    k.on(CLUB); lit("kegs"); y = Y[0]
    for r, n in enumerate((5, 4, 3, 2)):                                     # the pyramid
        for i in range(n):
            for d in range(2):
                x = 14.55 + (i - (n - 1) / 2) * 0.48; k.keg(x, y + 0.22 + r * 0.405 - 0.3, 18.55 + d * 0.64, rx=90, tint=(1.0, 0.86, 0.66) if (i + r + d) % 3 else (1.15, 0.62, 0.42), seg=8)
    s.box_collider((14.55, y + 0.42, 18.9), (2.4, 0.84, 1.3), name="metal kegs"); s.box_collider((14.55, y + 1.1, 18.9), (1.5, 0.8, 1.3), name="metal kegs")
    for x, z, t in ((9.6, 19.2, 0), (10.3, 19.3, 1), (9.9, 18.6, 0), (5.7, 14.0, 1), (5.75, 13.3, 0), (16.9, 14.6, 0), (16.8, 15.3, 1)):
        k.keg(x, y, z, tint=(1.0, 0.86, 0.66) if t else (0.95, 0.95, 1.0), seg=8); s.box_collider((x, y + 0.3, z), (0.4, 0.6, 0.4), name="metal keg")
    for x, z, t in ((9.75, 19.0, 0), (16.85, 14.95, 1)):
        k.keg(x, y + 0.60, z, tint=(1.15, 0.62, 0.42), seg=8)
    with k.here(11.6, 15.2, yaw=35):                                         # crates as cover in the middle, chest high and head high
        k.bx("ply", 1.3, 1.05, 0.9, 0, 0, 0, (0.95, 0.85, 0.7)); k.bx("ply", 0.95, 0.85, 0.8, -0.1, 1.06, 0, (0.8, 0.7, 0.6), ry=12); k.block((0, 0.95, 0), (1.3, 1.9, 0.9), "wood crate"); [k.bx("ply", 1.36, 0.10, 0.96, 0, yy, 0, (0.7, 0.6, 0.5)) for yy in (0.05, 0.86)]
    with k.here(8.0, 14.6, yaw=-15):
        k.bx("ply", 1.4, 0.90, 0.8, 0, 0, 0, (0.95, 0.85, 0.7)); [k.bx("ply", 1.46, 0.09, 0.86, 0, yy, 0, (0.7, 0.6, 0.5)) for yy in (0.05, 0.72)]; k.block((0, 0.45, 0), (1.4, 0.9, 0.8), "wood crate"); goods(k, 0, 0.98, 0)
    with k.here(17.15, 17.0, yaw=270):                                       # wine rack
        k.shelf(2.2, 2.2, 0.42, cell="bottles", tint=(0.75, 0.70, 0.66))
    with k.here(6.35, 19.35, yaw=180):                                       # the tap that never quite closes
        k.T("wood", mf.cylinder(0.62, 1.30, 12).rotate(x=90).move(0, 0.95, -0.65), (0.8, 0.62, 0.5)); [k.T("black", mf.torus(0.63, 0.03, 12, 3).rotate(x=90).move(0, 0.95, q)) for q in (-0.55, 0.0, 0.5)]; k.bx("ply", 1.3, 0.34, 0.9, 0, 0, 0, (0.7, 0.6, 0.5)); k.T("brass", rod((0, 0.55, 0.62), (0, 0.50, 0.86), 0.035)); k.block((0, 0.8, 0), (1.3, 1.6, 1.3), "wood barrel"); k.P(mf.disc(0.45, 10).move(0, 0.015, 1.0), (0.50, 0.26, 0.08))
    k.pendant((11.2, y + 3.2, 16.6), y + 4.4, TUNGSTEN, 14.0, 11.0, 0.3, "black"); k.pendant((15.6, y + 3.2, 16.0), y + 4.4, TUNGSTEN, 11.0, 10.0, 0.26, "black"); k.pendant((7.0, y + 3.2, 14.4), y + 4.4, TUNGSTEN, 11.0, 10.0, 0.26, "black")
    k.decal((8.8, y, 18.6), (0, 1, 0), 2.2, "damp", (0, 0, 1), tint=0.45); k.decal((14.0, y + 2.9, 19.72), (0, 0, -1), 2.0, "damp", tint=0.55); k.decal((17.22, y + 2.0, 13.4), (-1, 0, 0), 0.9, "eyemark", tint=rgb(TUNGSTEN))
    CARE.append((10.9, y, 13.3))


def boiler(k):
    k.on(CLUB); lit("boiler"); y = Y[0]; hot = "#ff5a14"
    with k.here(18.0, 6.3, yaw=270):                                         # the boiler: gauges for eyes, a fire for a mouth, pipes for arms
        k.T("black", mf.cylinder(1.35, 2.5, 18).rotate(x=90).move(0, 1.62, -1.25), (1.5, 0.95, 0.80)); k.T("black", mf.lathe([(1.35, 0.0), (1.15, 0.22), (0.7, 0.36), (0.01, 0.40)], 18).rotate(x=90).move(0, 1.62, 1.25), (1.7, 1.05, 0.85))
        for z in (-0.9, 0.0, 0.95):
            k.T("brass", mf.torus(1.37, 0.05, 18, 3).rotate(x=90).move(0, 1.62, z))
        for i in range(12):
            a = i * math.pi / 6; k.T("steel", octa((1.24 * math.cos(a), 1.62 + 1.24 * math.sin(a), 1.44), 0.05))
        for e in (-1, 1):
            k.T("brass", mf.cylinder(0.30, 0.16, 12).rotate(x=90).move(e * 0.48, 2.05, 1.50)); k.round_card("clock", (e * 0.48, 2.05, 1.675), (0, 0, 1), 0.25, 12, (1.5, 1.35, 1.0)); k.bx("black", 0.62, 0.09, 0.10, e * 0.48, 2.42, 1.52, (1.6, 1.0, 0.8), rz=e * 16)
            pts = [(e * 1.2, 2.1, 0.3), (e * 2.1, 2.5, 0.5), (e * 2.6, 3.4, 0.4), (e * 2.5, 4.4, 0.1)]; k.T("steel", mf.tube(pts, 0.17, 7, False), (1.0, 0.7, 0.5)); k.T("brass", mf.torus(0.20, 0.05, 8, 3).rotate(z=70 * e).move(e * 2.1, 2.5, 0.5))
        k.card("fire", (0, 1.18, 1.62), (0, 0, 1), 1.10, 0.46, mat="screen"); k.T("black", mf.box(1.34, 0.12, 0.16).move(0, 0.84, 1.58), (1.5, 1.0, 0.8)); k.T("black", mf.box(1.34, 0.12, 0.16).move(0, 1.40, 1.58), (1.5, 1.0, 0.8))
        for i in range(7):                                                   # the grate is a grin
            k.T("black", mf.box(0.06, 0.50, 0.08).move(-0.54 + i * 0.18, 0.92, 1.66), (1.5, 1.0, 0.8))
        k.T("steel", mf.cylinder(0.30, 1.7, 10, False).move(0, 2.85, -0.4), (1.0, 0.7, 0.5)); [k.bx("black", 0.3, 0.6, 1.8, e * 0.8, 0, 0, (1.2, 0.9, 0.8)) for e in (-1, 1)]; k.block((0, 1.45, 0), (2.5, 2.9, 2.9), "metal boiler")
        k.lamp((0, 1.15, 2.2), "#ff7a24", 14.0, 9.5); k.halo((0, 1.15, 1.75), 1.2, "#ff6a1a", 0.35)
    g = np.random.default_rng(9)
    for i in range(34):                                                      # coal
        a, r = g.uniform(0, 6.28), 0.95 * g.random() ** 0.6; k.P(octa((18.6 + r * math.cos(a), y + 0.55 * (1 - r) + 0.08, 10.6 + r * math.sin(a)), g.uniform(0.10, 0.20)), np.array((0.10, 0.09, 0.10)) * g.uniform(0.7, 1.8))
    k.P(mf.cone(1.0, 0.62, 9, False).move(18.6, y, 10.6), (0.07, 0.06, 0.07)); s.box_collider((18.6, y + 0.3, 10.6), (1.3, 0.6, 1.3), name="stone coal")
    with k.here(17.2, 10.4, yaw=60, roll=62, up=0.3):
        k.T("wood", rod((0, 0, 0), (0, 1.2, 0), 0.02)); k.T("steel", mf.box(0.28, 0.34, 0.03).move(0, -0.3, 0))
    for z, r in ((1.6, 0.10), (2.0, 0.16), (10.0, 0.12), (10.5, 0.09)):      # pipes under the ceiling
        k.T("steel", mf.beam((12.75, y + 4.1, z), (19.75, y + 4.1, z), 2 * r, 2 * r), (1.0, 0.62, 0.45))
    for x in (13.1, 13.5):
        k.T("steel", mf.beam((x, y + 0.0, 11.9), (x, y + 4.2, 11.9), 0.2, 0.2), (1.0, 0.62, 0.45)); k.T("brass", mf.torus(0.17, 0.03, 9, 3).rotate(x=90).move(x, y + 1.4 + (x - 13.1), 11.72), (1.3, 0.4, 0.3))
    with k.here(13.7, 9.9, yaw=250):
        k.bx("steel", 1.3, 1.55, 0.55, 0, 0, 0, (0.8, 0.75, 0.72)); k.card("gauges", (0, 0.90, 0.28), (0, 0, 1), 1.24, 1.24); k.block((0, 0.8, 0), (1.3, 1.6, 0.55), "metal panel")
    with k.here(15.0, 2.3, yaw=10):
        k.bx("ply", 1.5, 0.95, 0.85, 0, 0, 0, (0.8, 0.66, 0.55)); k.block((0, 0.48, 0), (1.5, 0.95, 0.85), "wood crate"); goods(k, 0, 1.03, 0)
    with k.here(14.4, 7.9, yaw=290):
        k.boxed(0.95, 0.7, 0.6, "suit:0"); k.boxed(0.8, 0.6, 0.5, "suit:3", 0.0, 0.71, 0, ry=10); k.block((0, 0.65, 0), (0.95, 1.3, 0.6), "cloth cases")
    k.pendant((14.8, y + 3.1, 3.2), y + 4.4, "#ff8a42", 9.0, 10.0, 0.26, "black"); k.pendant((14.6, y + 3.1, 10.6), y + 4.4, "#ff8a42", 8.5, 9.5, 0.26, "black"); k.decal((19.72, y + 2.6, 3.0), (-1, 0, 0), 2.4, "soot", tint=1.2); k.decal((19.72, y + 2.8, 9.2), (-1, 0, 0), 2.2, "soot", tint=1.2)


def laundry(k):
    k.on(CLUB); lit("laundry"); y = Y[0]; g = np.random.default_rng(11)
    with k.here(19.05, -4.6, yaw=270):                                       # the drummer took a nap in the big dryer
        k.bx("white", 2.5, 2.5, 1.2, 0, 0, -0.05, (0.90, 0.95, 1.0)); k.bx("steel", 2.5, 0.30, 1.24, 0, 2.2, -0.05); k.T("steel", mf.torus(0.92, 0.10, 20, 4).rotate(x=90).move(0, 1.20, 0.58)); k.P(mf.disc(0.90, 18).rotate(x=90).move(0, 1.20, 0.562), (0.05, 0.07, 0.10)); k.block((0, 1.25, -0.05), (2.5, 2.5, 1.2), "metal dryer")
        [k.bulb((-0.9 + 0.24 * i, 2.34, 0.60), c, 0, 1, 0.045, 0.16, lamp=False) for i, c in enumerate(("#ff4a3a", "#ffc23a", "#4ae08a"))]
        with k.here(0.10, 0.45, yaw=70, up=0.24, pitch=-12, scale=0.92):
            k.bones("sit", "hair", hands=((-0.40, 1.02, 0.52), (0.36, 1.10, 0.50)), look=(-50, 0), feet=((-0.16, 0.30, 0.52), (0.14, 0.34, 0.56))); k.T("wood", rod((-0.40, 0.98, 0.50), (-0.52, 1.36, 0.62), 0.012)); k.T("wood", rod((0.36, 1.06, 0.48), (0.30, 1.44, 0.66), 0.012))
        k.glass((0.98, 1.2, 1.30), (1, 0, 0.1), 1.6, 1.6, (0.6, 0.8, 1.0), 0.16); k.T("steel", mf.torus(0.86, 0.07, 18, 3).rotate(x=90).rotate(y=96).move(0.98, 1.20, 1.42)); k.lamp((0, 1.3, 1.5), "#cfe8ff", 6.0, 6.5)
    for i in range(5):
        with k.here(13.05 + 0.02 * i, -4.0 + i * 0.86, yaw=90 + g.uniform(-3, 3)):
            if i != 2:
                k.bx("white", 0.82, 0.96, 0.66, 0, 0, 0, (0.92, 0.96, 1.0)); k.card("washer", (0, 0.48, 0.33), (0, 0, 1), 0.80, 0.94)
            else:
                with k.here(0.1, 0.25, roll=0, pitch=16):                    # this one walked
                    k.bx("white", 0.82, 0.96, 0.66, 0, 0, 0, (0.92, 0.96, 1.0)); k.card("washer", (0, 0.48, 0.33), (0, 0, 1), 0.80, 0.94)
    s.box_collider((13.1, y + 0.48, -2.3), (0.75, 0.96, 4.3), name="metal washers")
    for i in range(26):                                                      # foam from the one that walked
        a, r = g.uniform(0, 6.28), 1.0 * math.sqrt(g.random()); q = g.uniform(0.12, 0.28) * (1.15 - 0.5 * r); k.P(octa((14.1 + r * math.cos(a), y + 0.05 + 0.18 * (1 - r), -2.2 + 1.3 * r * math.sin(a)), q, q * 0.8), np.array((0.86, 0.93, 1.0)) * g.uniform(0.85, 1.1))
    with k.here(15.9, -6.6, yaw=100):                                        # folding table
        k.table(2.2, 0.95, 0.92, "steel", (0.9, 0.95, 1.0)); [k.bx("cloth", 0.55, 0.10, 0.42, -0.7, 0.93 + 0.105 * i, 0.0, c) for i, c in enumerate(((1.0, 0.9, 0.9), (0.7, 0.9, 1.0), (1.0, 0.95, 0.7), (0.9, 0.7, 0.8)))]; goods(k, 0.45, 1.0, 0)
    for z, cs in ((-1.25, ((0.88, 0.92, 1.0), (1.0, 0.72, 0.78), (0.72, 0.90, 0.96))), (-8.6, ((1.0, 0.92, 0.70), (0.88, 0.92, 1.0)))):      # sheets on a line: you see feet, not faces
        k.T("white", rod((14.4, y + 2.75, z), (19.8, y + 2.75, z), 0.010))
        for i, c in enumerate(cs):
            if z > -5 or i < 2:
                k.drape((15.3 + i * 1.55 + (0.0 if z > -5 else 0.4), y + 2.75, z), (1, 0, 0), (0, 0, 1), 1.35, 1.75, c, 4, ragged_=0.03)
    for i in range(24):                                                      # everything that ever went down the chute
        a, r = g.uniform(0, 6.28), 0.80 * math.sqrt(g.random()); c = [(0.80, 0.26, 0.30), (0.26, 0.46, 0.70), (0.90, 0.86, 0.78), (0.86, 0.66, 0.24), (0.36, 0.60, 0.46)][i % 5]; m = mf.box(0.55, 0.13, 0.40).rotate(x=g.uniform(-30, 30), y=g.uniform(0, 180), z=g.uniform(-30, 30)); k.T("cloth", m.move(18.9 + r * math.cos(a), y + 0.08 + 0.34 * (1 - r), -8.8 + r * math.sin(a)), c)

    for x, z, w in ((16.0, -3.4, 7.0), (15.6, -8.0, 5.5)):                   # tubes of cold light
        k.bx("steel", 2.2, 0.06, 0.22, x, y + 4.10, z); neon(k, [(x - 1.0, y + 4.02, z), (x + 1.0, y + 4.02, z)], "#e8f4ff", 0.035); k.lamp((x, y + 3.7, z), "#e8f4ff", w, 10.0)
    k.decal((16.9, y, -4.6), (0, 1, 0), 2.0, "damp", (0, 0, 1), tint=(0.5, 0.6, 0.75)); CARE.append((14.2, y, -8.6))


def wings(k):
    k.on(CLUB); lit("wings"); y = Y[0]
    with k.here(-11.95, 14.6, yaw=90):                                       # make-up mirror with bulbs
        k.table(1.9, 0.6, 0.80, "black"); k.quad("plain", (0, 1.55, -0.20), (0, 0, 1), 1.5, 1.1, tint=(0.36, 0.30, 0.32))
        for i in range(12):
            a = i / 12; p = [(-0.82 + 1.64 * a * 4, 2.16), (0.82, 2.16 - 1.2 * (a * 4 - 1)), (0.82 - 1.64 * (a * 4 - 2), 0.96), (-0.82, 0.96 + 1.2 * (a * 4 - 3))][int(a * 4)]; k.bulb((p[0], p[1], -0.17), "#ffcf9a", 0, 1, 0.045, 0.16, 0.34, lamp=False) if i not in (3, 8) else None
        k.lamp((0, 1.6, 0.5), "#ffb07a", 9.0, 8.5); goods(k, 0.3, 0.88, 0.05)
    with k.here(-11.6, 13.15, yaw=8):
        k.boxed(1.2, 0.75, 0.6, "case"); k.boxed(1.0, 0.62, 0.55, "case:2", 0.05, 0.76, 0, ry=8); k.block((0, 0.7, 0), (1.2, 1.4, 0.6), "wood case")
    k.bulb((-9.6, y + 3.3, 16.9), "#ff7a3a", 10.0, 9.5, 0.08, 0.7); k.decal((-10.6, y + 1.9, 17.22), (0, 0, -1), 1.0, "skull", tint=rgb("#ff5a3a")); k.decal((-9.2, y + 1.7, 17.22), (0, 0, -1), 0.8, "crown", tint=rgb("#ffd24a"))
    m = [mf.torus(0.42 - 0.03 * i, 0.022, 14, 3).move(-11.4, y + 0.03 + 0.035 * i, 16.7) for i in range(4)]; [k.T("black", q) for q in m]


def alley(k):
    k.on(CLUB); y = Y[0]
    for x, t, op in ((-13.2, (0.45, 0.85, 0.60), 1), (-10.6, (0.45, 0.62, 0.85), 0)):
        with k.here(x, -11.0, yaw=180):
            k.bx("steel", 2.0, 1.15, 1.0, 0, 0.12, 0, t); k.bx("steel", 2.06, 0.07, 1.06, 0, 1.27, 0, np.array(t) * 0.8, rx=0) if not op else k.bx("steel", 2.06, 1.0, 0.06, 0, 1.25, -0.55, np.array(t) * 0.8, rx=12); k.block((0, 0.65, 0), (2.0, 1.3, 1.0), "metal dumpster")
    with k.here(-12.9, -11.05, up=1.12):                                     # a cat with a better address than you
        cat(k, 170)
    for x, z in ((16.6, -10.7), (17.3, -10.9), (6.0, -10.8), (-1.6, -10.7)):
        k.T("steel", mf.cylinder(0.26, 0.72, 9, True, 0.30).move(x, y, z), (0.8, 0.85, 0.9)); s.box_collider((x, y + 0.36, z), (0.5, 0.72, 0.5), name="metal bin")
    with k.here(-4.5, -13.4, yaw=95):
        k.boxed(1.5, 0.85, 0.8, "case"); k.boxed(1.2, 0.7, 0.7, "case:2", 0.1, 0.86, 0, ry=-9); k.block((0, 0.78, 0), (1.5, 1.56, 0.8), "wood case")
    with k.here(-16.3, -13.8, yaw=20):
        k.sofa(1.9, (0.26, 0.40, 0.42)); goods(k, 0, 0.62, 0.1)
    for x, z, r in ((-7.4, -12.6, 1.0), (8.4, -11.6, 0.9), (14.5, -13.0, 1.1)):
        k.P(mf.disc(r, 12).scale(1.5, 1, 0.7).move(x, y + 0.008, z), (0.10, 0.09, 0.14), mat="wet")
    for (x, c, w, t) in ((-6.6, "splat:3", 1.8, MOON), (4.4, "eyemark", 1.4, EYE), (9.0, "skull", 1.4, "#e8e0d0"), (-3.8, "catmark", 1.2, "#3ae0e8")):
        k.decal((x, y + 1.9, -10.26), (0, 0, -1), w, c, tint=rgb(t))


def cat(k, yaw, tint=(0.05, 0.05, 0.065)):
    with k.here(0, 0, yaw):
        k.P(mf.sphere(0.5, 8, 6).scale(0.24, 0.34, 0.28).move(0, 0.17, 0), tint); k.P(mf.sphere(0.5, 8, 6).scale(0.20, 0.18, 0.18).move(0, 0.41, 0.07), tint); k.T("black", rod((0, 0.05, -0.10), (0.20, 0.04, -0.26), 0.022), (0.3, 0.3, 0.4))
        for e in (-1, 1):
            k.P(mf.Mesh(np.array([(e * 0.09, 0.46, 0.06), (e * 0.02, 0.48, 0.06), (e * 0.075, 0.57, 0.05), (e * 0.055, 0.47, 0.0)]), np.array([(0, 1, 2), (1, 0, 2), (0, 2, 3), (2, 1, 3)]), None, np.zeros((4, 2))), tint); k.glow(octa((e * 0.045, 0.42, 0.158), 0.016), "#ffe23a", 1.2)


# ----------------------------------------------------------------------------------------------- lobby
def reception(k):
    k.on(LOBBY); lit("reception"); y = Y[1]
    with k.here(-19.74, -3.6, yaw=90):                                       # every key anybody ever forgot to give back
        for i in range(3):
            k.card("keys", (-2.0 + i * 2.0, 1.95, 0.06), (0, 0, 1), 1.96, 2.1, tint=(1.35, 1.2, 1.05)); k.lamp((-2.0 + i * 2.0, 2.9, 0.9), "#ffd27a", 2.6, 5.0, (-2.0 + i * 2.0, 1.6, 0.0), 70)
        for e in (-3.05, -1.0, 1.0, 3.05):
            k.bx("wood", 0.12, 3.15, 0.16, e, 0, 0.08)
        k.bx("wood", 6.3, 0.20, 0.30, 0, 3.08, 0.12); k.bx("wood", 6.3, 0.90, 0.30, 0, 0, 0.14); k.block((0, 0.45, 0.15), (6.3, 0.9, 0.3), "wood shelf"); k.round_card("clock", (0, 3.62, 0.06), (0, 0, 1), 0.36)
    with k.here(-17.55, -3.6, yaw=90):                                       # the desk
        k.bx("wood", 5.6, 1.06, 0.62, 0, 0, 0, (0.95, 0.8, 0.7)); k.bx("wood", 5.8, 0.08, 0.86, 0, 1.06, 0, (1.15, 1.0, 0.85)); k.bx("brass", 5.7, 0.06, 0.04, 0, 0.18, 0.33); k.block((0, 0.57, 0), (5.7, 1.14, 0.8), "wood desk")
        for i in range(7):
            k.bx("wood", 0.62, 0.70, 0.04, -2.34 + i * 0.78, 0.26, 0.31, (1.25, 1.05, 0.9)); k.T("brass", octa((-2.34 + i * 0.78, 0.61, 0.345), 0.05))
        for x in (-2.3, 2.3):
            k.table_lamp(1.14, "#5fe08a", 2.4, 5.5, x, 0.0)
        k.T("brass", mf.lathe([(0.085, 0.0), (0.08, 0.05), (0.01, 0.075)], 9).move(0.5, 1.15, 0.18)); k.T("brass", octa((0.5, 1.24, 0.18), 0.014)); k.bx("cloth", 0.52, 0.05, 0.36, -0.4, 1.14, 0.08, (1.1, 1.05, 0.95), ry=8); goods(k, 1.45, 1.22, 0.0); goods(k, -1.4, 1.22, 0.0)
        with k.here(0.05, -0.75):                                            # "you can check out any time" ...
            k.bones("stand", "bell", hands=((-0.38, 1.20, 0.48), (0.46, 1.20, 0.58)), look=(6, 6), coat=(0.58, 0.08, 0.10))
    with k.here(-15.9, 1.85, yaw=180):
        k.sofa(1.9, (0.16, 0.36, 0.26))
    with k.here(-13.35, 1.3, yaw=250):
        k.palm(1.8, True, seed=7); k.block((0, 0.25, 0), (0.5, 0.5, 0.5), "metal pot")
    with k.here(-14.7, -5.9, yaw=15):
        trolley(k, 0, 0, 0)
    with k.here(-15.2, 0.5, yaw=0):
        k.round_table(0.5, 0.52); k.boxed(0.5, 0.05, 0.4, "paper", 0, 0.52, 0, ry=15)
    with k.here(-13.15, -6.2, yaw=270):
        k.boxed(0.9, 0.95, 0.75, "locker", 0, 0, 0, (0.7, 0.9, 0.75)); k.block((0, 0.48, 0), (0.9, 0.95, 0.75), "metal safe")
    k.chandelier((-15.2, y + 3.1, -3.4), y + 4.4, 0.75, 8, "#ffd27a", 11.0, 12.0); k.rug(3.0, 5.4, x=-15.2, z=-3.2, tint=(1.15, 1.05, 1.0))
    for z, c in ((-6.6, "bones"), (0.9, "cat")):
        k.picture_frame((-12.79, y + 2.35, z), (-1, 0, 0), 0.95, 1.05, c); k.lamp((-13.5, y + 3.2, z), "#ffd27a", 1.8, 4.0)
    k.picture_frame((-14.4, y + 2.3, 2.34), (0, 0, -1), 1.2, 1.15, "sea"); k.decal((-14.6, y, -7.8), (0, 1, 0), 0.9, "boots", (0, 0, 1), spin=75); CARE.append((-19.1, y, 1.3))


def luggage(k):
    k.on(LOBBY); lit("luggage"); y = Y[1]; g = np.random.default_rng(21); cells = ("suit:0", "suit:1", "suit:3", "suit:4")
    for r, (n, rad) in enumerate(((11, 1.35), (9, 1.0), (6, 0.66), (3, 0.36), (1, 0.05))):      # the mountain
        for i in range(n):
            a = i * 2 * math.pi / n + r * 0.7; w, h, d = g.uniform(0.75, 1.05), 0.52, g.uniform(0.34, 0.50); k.boxed(w, h, d, cells[int(g.integers(4))], -14.3 + rad * math.cos(a), y + r * 0.50, 10.55 + rad * math.sin(a), ry=math.degrees(-a) + 90 + g.uniform(-25, 25), rz=g.uniform(-6, 6))
    for r, w in enumerate((3.0, 2.2, 1.4)):
        s.box_collider((-14.3, y + 0.42 + r * 0.8, 10.55), (w, 0.86, w), rotation=rot_y(30)[:3, :3], name="cloth luggage")
    with k.here(-14.3, 10.55, yaw=205, y=y + 2.02):                          # still waiting for a taxi
        k.bones("sit", "top", hands=((-0.25, 0.62, 0.44), (0.52, 1.30, 0.20)), look=(10, 8), coat=(0.10, 0.12, 0.20))
    for z, h in ((5.5, 0), (7.9, 0)):
        with k.here(-19.55, z, yaw=90):                                      # racks
            for yy in (0.25, 1.05, 1.85):
                k.bx("wood", 2.2, 0.06, 0.62, 0, yy, 0.10, (0.8, 0.7, 0.6))
                for i in range(3):
                    if g.random() < 0.85:
                        k.boxed(g.uniform(0.5, 0.66), g.uniform(0.38, 0.62), 0.42, cells[int(g.integers(4))], -0.72 + i * 0.72, yy + 0.06, 0.10, ry=g.uniform(-8, 8))
            for x in (-1.1, 1.1):
                k.bx("wood", 0.08, 2.6, 0.62, x, 0, 0.10, (0.8, 0.7, 0.6))
            k.block((0, 1.2, 0.1), (2.3, 2.4, 0.62), "wood rack")
    trolley(k, -15.3, 7.0, 70)
    trunks(k, -17.1, 9.75, 50, 1.4)
    with k.here(-14.2, 4.2, yaw=280):
        k.boxed(1.35, 0.85, 0.75, "suit:0"); k.bx("wood", 1.4, 0.08, 0.80, 0, 0.84, 0); k.block((0, 0.46, 0), (1.35, 0.92, 0.75), "wood trunk"); goods(k, 0, 1.0, 0)
    with k.here(-18.9, 11.6, yaw=150):
        k.boxed(1.0, 0.7, 0.6, "suit:1"); k.boxed(0.85, 0.5, 0.5, "suit:4", 0, 0.71, 0, ry=14); k.block((0, 0.6, 0), (1.0, 1.2, 0.6), "cloth cases")
    with k.here(-13.3, 7.95, yaw=265, roll=-10):                             # a guitar case for something much bigger than a guitar
        k.T("black", mf.box(0.75, 1.75, 0.35), (1.4, 1.2, 1.2)); k.T("black", mf.box(0.45, 0.95, 0.30).move(0, 1.70, 0), (1.4, 1.2, 1.2))
    k.pendant((-15.2, y + 3.0, 8.0), y + 4.4, "#ffc078", 10.5, 10.5, 0.28, "brass"); k.pendant((-17.6, y + 3.0, 4.6), y + 4.4, "#ffc078", 8.0, 9.5, 0.26, "brass"); k.pendant((-18.6, y + 3.0, 10.2), y + 4.4, "#ffc078", 6.5, 9.0, 0.26, "brass"); k.decal((-16.2, y + 2.6, 12.22), (0, 0, -1), 1.3, "eyemark", tint=(0.95, 0.80, 0.50))


def freezer(k):
    k.on(LOBBY); lit("freezer"); y = Y[1]; g = np.random.default_rng(31); snow = np.array((0.88, 0.95, 1.05)); ice = "#7ec8ff"
    with k.here(-0.75, 18.35, yaw=165):                                      # the snowman does not know that it is summer
        for r, h, t in ((0.62, 0.48, 1.0), (0.45, 1.30, 0.98), (0.31, 1.92, 0.98)):
            k.P(mf.sphere(r, 12, 8).move(0, h, 0), snow * t)
        for e in (-1, 1):
            k.P(mf.box(0.22, 0.13, 0.03).move(e * 0.13, 1.92, 0.29), (0.03, 0.03, 0.05)); k.T("wood", rod((e * 0.40, 1.42, 0), (e * 0.92, 1.70, 0.18), 0.022)); k.T("wood", rod((e * 0.78, 1.62, 0.13), (e * 0.90, 1.88, 0.05), 0.014))
        k.P(mf.box(0.48, 0.03, 0.03).move(0, 2.01, 0.29), (0.03, 0.03, 0.05)); k.P(mf.cone(0.05, 0.34, 6).rotate(x=84).move(0, 1.86, 0.28), (0.95, 0.42, 0.08)); [k.P(octa((0, 1.12 + 0.17 * i, 0.44 - 0.02 * i), 0.04), (0.05, 0.05, 0.07)) for i in range(3)]
        k.P(mf.torus(0.30, 0.075, 12, 5).scale(1, 1.2, 1).move(0, 1.66, 0), (0.85, 0.16, 0.30)); k.P(mf.box(0.16, 0.62, 0.05).move(0.20, 1.02, 0.40), (0.85, 0.16, 0.30)); k.P(mf.box(0.08, 0.12, 0.08).move(-0.95, 1.74, 0.20), (0.9, 0.5, 0.7)); k.block((0, 0.95, 0), (1.0, 1.9, 1.0), "snow man")
    for x, z, w, l in ((-0.75, 18.4, 1.5, 1.2), (4.2, 12.9 + 0.6, 0.9, 0.9), (3.9, 19.3, 1.3, 0.8), (-2.1, 17.4, 0.6, 1.4)):       # drifts
        k.P(mf.sphere(0.5, 10, 5).scale(2 * w, 0.34, 2 * l).move(x, y, z), snow * 0.96)
    for i, (x, z, yw, kind) in enumerate(((-1.85, 16.4, 88, "g"), (4.35, 14.7, 275, "b"), (1.0, 19.3, 180, "g"))):               # band equipment, chilled
        with k.here(x, z, yaw=yw):
            for q, (c, n) in enumerate((((0, 0.95, 0.38), (0, 0, 1)), ((0, 0.95, -0.38), (0, 0, -1)), ((0.60, 0.95, 0), (1, 0, 0)), ((-0.60, 0.95, 0), (-1, 0, 0)))):
                k.glass(c, n, 1.2 if q < 2 else 0.76, 1.9, (0.56, 0.82, 1.0), 0.30)
            for a in (-1, 1):
                for b in (-1, 1):
                    k.P(rod((a * 0.60, 0, b * 0.38), (a * 0.60, 1.9, b * 0.38), 0.018), (0.75, 0.90, 1.05))
            k.P(mf.box(1.18, 0.05, 0.74).move(0, 1.88, 0), (0.62, 0.84, 1.0)); k.block((0, 0.95, 0), (1.2, 1.9, 0.76), "glass ice"); k.lamp((0, 1.0, 0.9), ice, 2.2, 4.0)
            if kind == "g":
                with k.here(0, 0, up=0.30, roll=14):
                    k.guitar((1.1, 0.25, 0.18) if i == 0 else (0.95, 0.80, 0.25), "bolt" if i == 0 else "round", k=1.25)
            else:
                k.bones("stand", "party", hands=((-0.45, 1.45, 0.10), (0.42, 1.55, 0.10)), look=(0, -8), eyes="#bfeaff")
    for i in range(30):                                                      # icicles
        x, z = g.uniform(-2.2, 4.7), g.uniform(12.9, 19.7); L = g.uniform(0.25, 0.85)
        if math.hypot(x - 2.5, z - 17.5) > 1.2:
            k.P(mf.Mesh(np.array([(x - 0.05, y + 4.4, z - 0.03), (x + 0.05, y + 4.4, z - 0.03), (x, y + 4.4, z + 0.06), (x, y + 4.4 - L, z)]), np.array([(0, 3, 1), (1, 3, 2), (2, 3, 0)]), None, np.zeros((4, 2))), (0.72, 0.90, 1.08), mat="cloth")
    with k.here(1.5, 16.0 - 0.4, yaw=8):
        for e in range(2):
            k.bx("steel", 1.5, 0.05, 0.62, 0, 0.42 + 0.46 * e, 0, (0.8, 0.92, 1.05))
        [k.T("steel", rod((a, 0, b), (a, 0.92, b), 0.022)) for a in (-0.72, 0.72) for b in (-0.28, 0.28)]; k.boxed(0.5, 0.30, 0.4, "pizza", -0.4, 0.47, 0); k.boxed(0.5, 0.36, 0.4, "pizza", 0.3, 0.47, 0, ry=8); k.block((0, 0.47, 0), (1.5, 0.95, 0.62), "metal shelf"); goods(k, 0, 1.0, 0)
    for x, z in ((0.0, 14.2), (3.2, 16.4)):
        k.bulb((x, y + 3.9, z), ice, 7.5, 9.5, 0.09, 0.8, 0.30); k.T("black", mf.torus(0.13, 0.02, 8, 3).move(x, y + 3.95, z))
    k.decal((1.3, y, 13.6), (0, 1, 0), 0.9, "boots", (0, 0, 1), spin=170, tint=(0.75, 0.95, 1.2)); CARE.append((-1.9, y, 12.95))


def kitchen(k):
    k.on(LOBBY); lit("kitchen"); y = Y[1]; g = np.random.default_rng(41); st = (0.95, 0.97, 1.0)
    with k.here(12.1, 16.2, yaw=0):                                          # the island and the tower of pancakes
        k.bx("steel", 3.4, 0.86, 1.15, 0, 0, 0, (0.72, 0.74, 0.76)); k.bx("steel", 3.6, 0.07, 1.35, 0, 0.86, 0, st); k.block((0, 0.46, 0), (3.5, 0.93, 1.25), "metal counter")
        [k.bx("steel", 0.78, 0.62, 0.03, -1.2 + 0.8 * i, 0.12, e * 0.585, (1.1, 1.1, 1.15)) for i in range(4) for e in (-1, 1)]; x = z = 0.0
        for i in range(21):
            r = 0.50 + 0.05 * math.sin(i * 2.1); x += g.uniform(-0.035, 0.040); z += g.uniform(-0.03, 0.03); k.P(mf.lathe([(r * 0.93, 0.0), (r, 0.035), (r, 0.06), (r * 0.93, 0.095)], 12).move(-0.55 + x, 0.94 + i * 0.098, z), (0.92, 0.66, 0.34) if i % 2 else (0.80, 0.50, 0.22))
        top = 0.94 + 21 * 0.098; k.P(mf.disc(0.49, 12).move(-0.55 + x, top, z), (0.62, 0.34, 0.12)); k.P(mf.box(0.24, 0.10, 0.24).rotate(y=20).move(-0.55 + x, top + 0.01, z), (1.0, 0.92, 0.50)); k.P(mf.cylinder(0.56, 0.02, 14).move(-0.55, 0.93, 0), (0.92, 0.92, 0.90)); k.block((-0.55, 1.9, 0), (0.85, 2.0, 0.85), "cloth pancakes")
        for a, L in ((0.4, 1.0), (2.2, 1.5), (3.6, 0.7), (5.2, 1.3)):       # syrup
            q = np.array([-0.55 + x + 0.50 * math.cos(a), top, z + 0.50 * math.sin(a)]); k.P(mf.beam(tuple(q), tuple(q - [0.02, L, 0]), 0.085, 0.03), (0.55, 0.24, 0.05)); k.P(octa(q - [0.02, L, 0], 0.06, 0.09), (0.55, 0.24, 0.05))
        goods(k, 0.95, 1.0, 0.05); k.P(mf.cylinder(0.10, 0.05, 8).move(1.45, 0.93, -0.3), (0.95, 0.90, 0.80))
    with k.here(9.55, 18.0, yaw=62):                                         # the cook adds one more
        k.bones("stand", "chef", hands=((-0.24, 1.08, 0.30), (0.44, 1.30, 0.34)), look=(18, -14), coat=(0.90, 0.90, 0.88)); k.T("black", mf.cylinder(0.17, 0.035, 10).move(0.58, 1.34, 0.62)); k.T("black", rod((0.44, 1.31, 0.34), (0.54, 1.36, 0.50), 0.018)); k.P(mf.cylinder(0.15, 0.03, 10).rotate(x=28, z=14).move(0.62, 1.95, 0.62), (0.88, 0.62, 0.30))
    for i in range(4):                                                       # stoves, one still burning something
        with k.here(9.9 + i * 1.02, 19.35, yaw=180):
            k.bx("steel", 1.0, 0.90, 0.72, 0, 0, 0, (0.75, 0.77, 0.80)); k.card("oven", (0, 0.45, 0.36), (0, 0, 1), 0.98, 0.88); k.quad("props", (0, 0.908, 0), (0, 1, 0), 0.96, 0.70, (0, 0, 1), k.cells_["stove"])
            if i in (0, 2):
                k.T("steel", mf.lathe([(0.17, 0.0), (0.18, 0.24), (0.19, 0.25)], 10).move(-0.2, 0.92, 0.1), (0.8, 0.8, 0.85)); k.P(mf.disc(0.165, 9).move(-0.2, 1.12, 0.1), (0.75, 0.24, 0.10) if i else (0.85, 0.70, 0.30))
            if i == 1:
                k.card("fire", (0.2, 1.12, 0), (0, 0, 1), 0.34, 0.42, mat="screen"); k.card("fire", (0.2, 1.12, 0), (1, 0, 0), 0.34, 0.42, mat="screen"); k.lamp((0.2, 1.3, 0.2), "#ff8a2a", 2.4, 5.0)
    s.box_collider((11.43, y + 0.46, 19.35), (4.1, 0.92, 0.74), name="metal stove"); k.T("steel", mf.box(4.2, 0.55, 0.95).move(11.43, y + 2.45, 19.3), (0.8, 0.82, 0.86)); k.T("steel", mf.box(1.0, 1.45, 0.5).move(11.43, y + 2.95, 19.5), (0.8, 0.82, 0.86))
    for i in range(9):                                                       # pots on a rail over the island
        x = 10.9 + i * 0.30; h = g.uniform(0.28, 0.5); k.T("steel", rod((x, y + 3.10, 16.2), (x, y + 3.10 - h, 16.2), 0.010)); r = g.uniform(0.09, 0.15); k.T(("steel", "brass", "black")[i % 3], mf.lathe([(r * 0.9, -0.14), (r, 0.0)], 8).move(x, y + 3.10 - h, 16.2 + g.uniform(-0.05, 0.05)), (1.0, 0.75, 0.6) if i % 3 == 1 else st) if x > 12.0 else None
    k.T("steel", rod((10.8, y + 3.10, 16.2), (13.5, y + 3.10, 16.2), 0.022)); [k.T("steel", rod((x, y + 3.10, 16.2), (x, y + 4.4, 16.2), 0.014)) for x in (10.9, 13.4)]
    with k.here(16.95, 18.4, yaw=270):                                       # two tall fridges, one open
        k.boxed(1.0, 2.1, 0.8, "steeldoor", -0.55, 0, 0); k.boxed(1.0, 2.1, 0.8, "steeldoor", 0.50, 0, 0); k.block((0, 1.05, 0), (2.1, 2.1, 0.8), "metal fridge")
    with k.here(16.6, 15.6, yaw=275):
        for i in range(3):
            k.boxed(0.9, 0.42, 0.62, "case:2", 0.03 * (-1) ** i, 0.43 * i, 0, tint=(1.6, 1.3, 1.0), ry=5 * (-1) ** i)
        k.block((0, 0.65, 0), (0.95, 1.3, 0.65), "wood crates")
    with k.here(6.1, 14.0, yaw=90):                                          # sinks full since spring
        k.bx("steel", 2.2, 0.88, 0.68, 0, 0, 0, (0.78, 0.8, 0.84)); k.bx("white", 0.8, 0.06, 0.5, -0.5, 0.86, 0, (0.4, 0.45, 0.5)); k.T("steel", rod((-0.5, 0.88, -0.25), (-0.5, 1.25, -0.2), 0.02)); k.T("steel", rod((-0.5, 1.25, -0.2), (-0.5, 1.20, 0.05), 0.02)); k.block((0, 0.45, 0), (2.2, 0.9, 0.7), "metal sink")
        for i in range(9):
            k.P(mf.cylinder(0.15, 0.018, 9).move(0.55 + 0.02 * (-1) ** i, 0.90 + 0.034 * i, 0.02 * (i % 3)), (0.92, 0.92, 0.88) if i % 3 else (0.55, 0.75, 0.85))
    k.card("chalk", (11.3, y + 2.1, 12.76), (0, 0, 1), 1.3, 1.3); k.lamp((11.3, y + 2.9, 13.7), "#fff0c8", 2.4, 5.0)
    for x, z, w in ((9.4, 15.0, 6.5), (13.6, 16.4, 6.5), (15.8, 14.2, 4.5)):
        k.pendant((x, y + 3.35, z), y + 4.4, "#fff0c8", w, 9.5, 0.28, "white")
    for i in range(6):                                                       # the ones that did not make it
        x, z = g.uniform(10.2, 14.5), g.choice([14.8, 17.6]) + g.uniform(-0.3, 0.3); k.P(mf.cylinder(0.24, 0.03, 9).move(x, y + 0.01, z), (0.86, 0.60, 0.28))
    k.decal((9.2, y, 17.0), (0, 1, 0), 0.9, "boots", (0, 0, 1), spin=120); k.decal((8.0, y + 2.3, 19.72), (0, 0, -1), 1.4, "damp", tint=0.8); CARE.append((14.9, y, 13.0))


def breakfast(k):
    k.on(LOBBY); lit("breakfast"); y = Y[1]; g = np.random.default_rng(51)
    with k.here(17.35, 6.5, yaw=0):                                          # the long table; the war started over the last egg
        k.bx("wood", 1.25, 0.07, 5.4, 0, 0.72, 0); [k.bx("wood", 0.12, 0.72, 0.12, a * 0.5, 0, b * 2.5) for a in (-1, 1) for b in (-1, 0, 1)]
        for sg in (-1, 1):                                                   # cloth
            n = 12; zz = np.linspace(-2.7, 2.7, n); P_ = np.concatenate([np.stack([np.full(n, sg * 0.645), np.full(n, 0.80), zz], 1), np.stack([sg * (0.67 + 0.04 * (np.arange(n) % 2)), 0.42 + 0.06 * np.sin(zz * 5), zz], 1)]); m = mf.Mesh(P_, np.array([t for i in range(n - 1) for t in ((i, i + 1, i + n), (i + 1, i + n + 1, i + n))]), np.tile([sg, 0, 0], (2 * n, 1)), np.zeros((2 * n, 2))); m.C[:, :3] = np.array((0.95, 0.88, 0.72)) * (0.75 + 0.25 * (np.arange(2 * n) % 2))[:, None]; k.B("cloth", m)
        k.quad("cloth", (0, 0.802, 0), (0, 1, 0), 1.29, 5.42, (0, 0, 1), tint=(0.98, 0.92, 0.76)); k.block((0, 0.4, 0), (1.25, 0.8, 5.4), "wood table")
        for i in range(8):
            x, z = (-1) ** i * 0.36, -2.3 + i * 0.66; k.P(mf.cylinder(0.14, 0.02, 9).move(x, 0.81, z), (0.95, 0.95, 0.92)); k.P(mf.disc(0.09, 7).move(x, 0.836, z), (1.0, 0.98, 0.92)); k.P(octa((x, 0.845, z), 0.036, 0.022), (1.0, 0.70, 0.12))
        k.P(mf.sphere(0.5, 10, 6).scale(0.5, 0.34, 0.5).move(0.05, 0.95, 0.9), (0.80, 0.20, 0.30)); [k.P(octa((0.05 + 0.2 * math.cos(a), 1.12, 0.9 + 0.2 * math.sin(a)), 0.05), (1.0, 0.95, 0.88)) for a in range(6)]; [k.candle((0, 0.81, z), 0.24, power=1.6, color="#ffa84a") for z in (-1.7, 0.1, 2.0)]; goods(k, 0.0, 0.90, -0.8)
    pie = lambda p: (k.P(mf.cylinder(0.13, 0.05, 9, True, 0.16).move(*p), (0.78, 0.50, 0.22)), k.P(octa(np.asarray(p) + [0, 0.08, 0], 0.13, 0.06), (1.0, 0.96, 0.90)))                         # noqa: E731
    for (x, z, yw, hat, hd, lk) in ((16.05, 5.2, 90, "party", ((-0.30, 1.30, -0.10), (0.30, 1.05, 0.40)), (-10, 0)), (18.65, 6.1, 270, "top", ((-0.36, 1.10, 0.36), (0.34, 1.42, 0.05)), (12, -6)), (16.05, 7.9, 90, "chef", ((-0.24, 1.22, 0.36), (0.24, 1.22, 0.36)), (0, 0)), (18.65, 8.6, 270, None, ((-0.42, 1.25, 0.20), (0.42, 1.25, 0.20)), (0, -28))):
        with k.here(x, z, yaw=yw):
            k.chair((0.9, 0.7, 0.6), (0.72, 0.34, 0.12)); k.bones("sit", hat, hands=hd, look=lk, coat=None if hat is None else (0.25, 0.30, 0.42) if hat == "top" else None)
    pie((16.05 - 0.10, y + 1.36, 5.2 + 0.30)); pie((17.0, y + 1.95, 5.65)); pie((18.65 + 0.02, y + 1.48, 6.1 - 0.34)); pie((17.6, y + 2.2, 7.4)); pie((16.4, y + 1.7, 8.3))
    m = octa((18.52, y + 1.21, 8.60), 0.17, 0.15); k.P(m, (1.0, 0.95, 0.88)); k.P(octa((18.42, y + 1.18, 8.62), 0.09, 0.08), (0.80, 0.24, 0.34))      # a direct hit
    for i in range(14):                                                      # sausages, frozen in flight for ever
        q = np.array([g.uniform(15.9, 18.8), y + g.uniform(1.5, 2.6), g.uniform(4.0, 9.2)]); d = unit(g.normal(size=3)) * 0.07; k.P(rod(q - d, q + d, 0.024), ((0.70, 0.26, 0.14), (0.95, 0.78, 0.30))[i % 2])
    for (x, z, n, yy, w, c, t) in ((19.72, 5.0, (-1, 0, 0), 2.0, 1.4, "splat:0", "#ffd23a"), (19.72, 7.2, (-1, 0, 0), 2.6, 1.2, "splat:1", "#c23a2a"), (19.72, 9.3, (-1, 0, 0), 1.8, 1.5, "splat:2", "#fff2dc"), (19.72, 3.0, (-1, 0, 0), 2.4, 1.0, "splat:3", "#fff2dc"), (12.78, 6.2, (1, 0, 0), 2.1, 1.3, "splat:4", "#ffd23a"), (12.78, 11.3, (1, 0, 0), 2.2, 1.2, "splat:1", "#fff2dc")):
        k.decal((x, y + yy, z), n, w, c, tint=rgb(t))
    for x, z, t in ((14.2, 1.7, (0.86, 0.36, 0.18)), (14.3, 11.0, (0.86, 0.36, 0.18)), (18.7, 11.2, (0.95, 0.88, 0.72))):
        with k.here(x, z):
            k.round_table(0.52, 0.76, t); goods(k, 0, 0.84, 0) if x < 14.25 else k.candle((0, 0.77, 0), color="#ffa84a", power=1.4)
    for x, z, yw in ((13.35, 1.6, 90), (15.1, 1.9, 262), (14.4, 11.9, 180), (18.2, 3.0, 40)):
        with k.here(x, z, yaw=yw):
            k.chair((0.9, 0.7, 0.6), (0.72, 0.34, 0.12))
    with k.here(15.3, 9.7, yaw=70, up=0.10, pitch=0):                        # a table on its side is a wall
        k.T("wood", mf.cylinder(0.62, 0.06, 14).rotate(x=84).move(0, 0.55, 0)); k.T("wood", rod((0, 0.55, -0.05), (0, 0.48, -0.72), 0.045)); k.block((0, 0.55, 0), (1.15, 1.2, 0.12), "wood table")
    k.chandelier((16.8, y + 3.2, 6.6), y + 4.4, 0.7, 8, "#ffa64a", 11.0, 11.0); k.night_window((19.74, y + 2.2, 11.3), (-1, 0, 0), 1.2, 1.7, "rain:1", (0.75, 0.32, 0.12)); k.sconce((12.78, y + 2.3, 6.9), (1, 0, 0), "#ff9e3a", 2.0, 6.0); k.sconce((19.72, y + 2.6, 1.6), (-1, 0, 0), "#ff9e3a", 2.4, 6.5); CARE.append((19.0, y, 1.2))


def aquarium(k):
    k.on(LOBBY); lit("aquarium"); y = Y[1]; g = np.random.default_rng(61); W, H, D = 4.3, 2.55, 1.0; zc = -0.42
    with k.here(15.0, zc):                                                   # the tank stands in the hole between bar and breakfast room and glows in both
        k.bx("wood", W + 0.2, 0.86, D + 0.1, 0, 0, 0, (0.55, 0.62, 0.5)); k.bx("brass", W + 0.3, 0.10, D + 0.2, 0, 0.84, 0); k.bx("wood", W + 0.2, 0.30, D + 0.1, 0, 0.92 + H, 0, (0.55, 0.62, 0.5)); k.bx("brass", W + 0.3, 0.08, D + 0.2, 0, 0.90 + H, 0); k.block((0, 1.9, 0), (W, 3.8, D), "glass aquarium")
        for e in (-1, 1):
            for b in (-1, 1):
                k.bx("brass", 0.09, H, 0.09, e * W / 2, 0.92, b * D / 2)
            k.glass((0, 0.92 + H / 2, e * D / 2), (0, 0, e), W, H, (0.20, 0.95, 0.62), 0.20); k.glass((e * W / 2, 0.92 + H / 2, 0), (e, 0, 0), D, H, (0.20, 0.95, 0.62), 0.30)
        for q in range(3):                                                   # light sinks through the water in layers
            m = mf.Mesh(np.array([(-W / 2, 0.95, 0.24 * (q - 1)), (W / 2, 0.95, 0.24 * (q - 1)), (W / 2, 0.92 + H, 0.24 * (q - 1)), (-W / 2, 0.92 + H, 0.24 * (q - 1))]), np.array([(0, 1, 2), (0, 2, 3)]), None, np.zeros((4, 2))); m.C[:, :3] = [(0.02, 0.30, 0.30), (0.02, 0.30, 0.30), (0.40, 1.0, 0.70), (0.40, 1.0, 0.70)]; m.C[:, 3] = [0.34, 0.34, 0.22, 0.22]; k.beams.append(k._in(m))
        k.P(mf.box(W - 0.05, 0.10, D - 0.05).move(0, 0.93, 0), (0.86, 0.74, 0.46), mat="glow")
        for i in range(13):                                                  # weed
            x, z = g.uniform(-2.0, 2.0), g.uniform(-0.36, 0.36); h = g.uniform(0.5, 1.7); w = 0.055; pts = [(x + 0.10 * math.sin(q * 1.7 + i), 1.0 + h * q / 4, z) for q in range(5)]; P_ = np.array([p for (a, b, c) in pts for p in ((a - w, b, c), (a + w, b, c))]); m = mf.Mesh(P_, np.array([t for q in range(4) for t in ((2 * q, 2 * q + 1, 2 * q + 2), (2 * q + 1, 2 * q + 3, 2 * q + 2))]), None, np.zeros((10, 2))); m.C[:, :3] = np.array((0.10, 0.62, 0.22)) * np.repeat(np.linspace(0.4, 1.3, 5), 2)[:, None]; k.B("glow", m)
        cols = ("#ff8a1e", "#ffe23a", "#ff4a7a", "#5ad8ff", "#ffffff")
        for i in range(17):                                                  # fish: a kite and a tail each
            x, h, z, d, q = g.uniform(-1.9, 1.9), g.uniform(1.35, 3.2), g.uniform(-0.4, 0.4), g.choice([-1, 1]), g.uniform(0.10, 0.22); m = mf.Mesh(np.array([(x + d * q, h, z), (x, h + q * 0.55, z), (x - d * q * 0.8, h, z), (x, h - q * 0.50, z), (x - d * q * 1.5, h + q * 0.45, z), (x - d * q * 1.5, h - q * 0.45, z)]), np.array([(0, 1, 2), (0, 2, 3), (2, 4, 5)]), None, np.zeros((6, 2))); m.C[:, :3] = rgb(cols[i % 5]) * np.array([1.0, 0.8, 0.7, 0.6, 1.0, 0.9])[:, None]; k.B("glow", m); k.glow(octa((x + d * q * 0.55, h + q * 0.12, z), 0.014), "#101018")
        with k.here(1.25, 0.05, yaw=200, up=1.0, scale=0.78):                # the guest who asked for a room with a sea view
            k.bones("sit", "shades", hands=((-0.34, 0.80, 0.42), (0.46, 1.30, 0.20)), look=(0, -6), eyes=None); k.boxed(0.72, 0.42, 0.42, "suit:4", 0, 0.02, 0)
        for i in range(22):
            k.glow(octa((1.25 + 0.10 * math.sin(i * 1.3) + (0 if i < 13 else -2.6), 2.0 + (i % 13) * 0.11, 0.1 * math.cos(i)), 0.018 + 0.012 * (i % 3)), "#c8ffe8", 0.9)
        k.P(mf.cylinder(0.22, 0.55, 8, False).move(-1.45, 1.0, 0.1), (0.62, 0.60, 0.70), mat="glow"); k.P(mf.cone(0.27, 0.34, 8).move(-1.45, 1.55, 0.1), (0.85, 0.30, 0.44), mat="glow"); k.P(mf.box(0.10, 0.20, 0.03).move(-1.45, 1.02, -0.12), (0.06, 0.08, 0.10), mat="glow")
        k.lamp((-1.2, 2.3, -1.5), "#3affa0", 9.0, 9.0); k.lamp((1.2, 2.3, -1.5), "#3affa0", 9.0, 9.0); k.lamp((0, 2.2, 1.6), "#3affa0", 9.0, 8.0)
    with k.here(15.0, -2.75, yaw=180):                                       # the bar in front of it
        k.bx("wood", 4.6, 1.02, 0.55, 0, 0, 0, (0.55, 0.66, 0.52)); k.bx("wood", 4.8, 0.08, 0.80, 0, 1.02, 0.02, (0.9, 0.95, 0.8)); k.bx("brass", 4.6, 0.05, 0.05, 0, 0.22, 0.42); k.block((0, 0.55, 0), (4.7, 1.1, 0.7), "wood bar"); [k.bx("leather", 0.86, 0.72, 0.05, -1.8 + 0.9 * i, 0.20, 0.29, (0.18, 0.55, 0.36)) for i in range(5)]
        for i in range(4):
            with k.here(-1.7 + i * 1.12, 0.92):
                k.stool(0.78, (0.16, 0.55, 0.34))
        [k.bottle(a, 1.10, b, c) for a, b, c in ((-1.9, -0.1, (0.10, 0.50, 0.26)), (-1.7, 0.05, (0.60, 0.50, 0.20)), (1.9, 0.0, (0.10, 0.50, 0.26)))]; k.table_lamp(1.10, "#ffcf7a", 2.0, 5.0, 2.15, 0.0); goods(k, 0.7, 1.18, 0.0); goods(k, -0.9, 1.18, 0.0)
    booth(k, 18.4, -4.6, 270, (0.10, 0.36, 0.24), "#ffcf7a", 2.4)
    with k.here(13.5, -8.8, yaw=30):
        k.palm(1.9, False, seed=12); k.block((0, 0.25, 0), (0.5, 0.5, 0.5), "metal pot")
    with k.here(15.6, -7.2, yaw=20):
        k.round_table(0.5, 0.76, (0.14, 0.42, 0.28)); k.candle((0, 0.77, 0), color="#ffc27a", power=1.6)
    for a in (60, 200):
        with k.here(15.6 + 0.85 * math.sin(math.radians(a)), -7.2 + 0.85 * math.cos(math.radians(a)), yaw=a + 180):
            k.chair((0.8, 0.8, 0.7), (0.16, 0.50, 0.32))
    k.pendant((14.4, y + 3.1, -5.4), y + 4.4, "#ffd49a", 4.4, 8.5, 0.28, "brass"); k.pendant((18.3, y + 3.1, -7.4), y + 4.4, "#ffd49a", 3.0, 7.5, 0.26, "brass"); k.picture_frame((19.72, y + 2.35, -2.0), (-1, 0, 0), 1.0, 1.05, "sea"); k.night_window((19.74, y + 2.2, -4.7), (-1, 0, 0), 1.5, 1.8, "rain:2", (0.10, 0.34, 0.22)); CARE.append((13.2, y, -1.6))


def terrace(k):
    k.on(LOBBY); y = Y[1]
    for x, yw in ((-9.6, 0), (9.2, 0)):
        with k.here(x, -10.9, yaw=180):
            k.bx("wood", 1.9, 0.08, 0.5, 0, 0.44, 0); k.bx("wood", 1.9, 0.42, 0.06, 0, 0.56, -0.24, rx=-10); [k.bx("black", 0.08, 0.46, 0.5, e * 0.8, 0, 0) for e in (-1, 1)]; k.block((0, 0.45, 0), (1.9, 0.9, 0.55), "wood bench")
    for x, z in ((-3.4, -13.6), (3.4, -13.6), (-13.0, -13.9), (16.9, -13.9)):
        with k.here(x, z):
            k.B("concrete", mf.box(1.5, 0.85, 0.6), (0.62, 0.58, 0.62)); k.block((0, 0.43, 0), (1.5, 0.86, 0.6), "stone planter"); g = np.random.default_rng(int(x * 10) % 97)
            for i in range(9):
                a = np.array([g.uniform(-0.65, 0.65), 0.84, g.uniform(-0.2, 0.2)]); d = np.array([g.uniform(-0.3, 0.3), g.uniform(0.35, 0.75), g.uniform(-0.25, 0.25)]); m = mf.Mesh(np.array([a - [0.07, 0, 0], a + [0.07, 0, 0], a + d]), np.array([(0, 1, 2)]), None, np.zeros((3, 2))); k.B("cloth", m, np.array((0.20, 0.34, 0.20)) * g.uniform(0.6, 1.4))
    trolley(k, -6.0, -12.6, 100); cat_spot = (16.9, -13.9)
    with k.here(cat_spot[0] + 0.5, cat_spot[1], up=0.85):
        cat(k, 330)
    for x, z, r in ((-1.2, -12.4, 0.8), (13.4, -11.4, 0.9), (-16.6, -12.8, 1.0)):
        k.P(mf.disc(r, 12).scale(1.5, 1, 0.7).move(x, y + 0.008, z), (0.10, 0.09, 0.14), mat="wet")


# ----------------------------------------------------------------------------------------------- second floor
def tub(k):
    k.on(SECOND); lit("tub"); y = Y[2]; g = np.random.default_rng(71)
    with k.here(-17.45, -5.0, yaw=8):                                        # it came through the ceiling with the water still in it
        for sg in (-1, 1):                                                   # the bed gave way in the middle
            with k.here(0, 0, up=0.10, pitch=0):
                m = mf.box(2.0, 0.26, 1.15).move(0, 0, 0.58).rotate(x=-13).rotate(y=0 if sg > 0 else 180).move(0, 0.06, 0); k.T("cloth", m, (0.98, 0.92, 0.95)); m = mf.box(2.12, 0.14, 1.15).move(0, 0, 0.58).rotate(x=-13).rotate(y=0 if sg > 0 else 180).move(0, -0.08, 0); k.T("wood", m)
        k.bx("wood", 2.3, 1.45, 0.10, 0, 0, -1.22); k.bx("wood", 2.4, 0.10, 0.16, 0, 1.42, -1.22); k.bx("wood", 2.15, 0.62, 0.09, 0, 0, 1.20); k.pillow(-0.55, 0.62, -0.95, 10, rz=10); k.pillow(0.6, 0.66, -0.9, -14, rz=-12); k.block((0, 0.25, 0), (2.1, 0.5, 2.4), "cloth bed"); k.block((0, 0.72, -1.22), (2.3, 1.45, 0.12), "wood bed")
        with k.here(0.05, 0.05, yaw=14, up=0.20, roll=7, pitch=4):
            k.bathtub((1.05, 1.02, 0.98), water=(0.25, 0.62, 0.68), l=1.05); k.block((0, 0.38, 0), (0.80, 0.55, 1.7), "ceramic tub")
            with k.here(0, -0.42, up=0.10, scale=0.95):
                k.bones("sit", None, hands=((-0.52, 0.86, 0.22), (0.52, 0.86, 0.22)), look=(0, -14)); k.P(mf.sphere(0.5, 9, 5).scale(0.30, 0.18, 0.30).move(0, 1.27, 0.0), (1.0, 0.45, 0.66))
            k.P(mf.sphere(0.5, 9, 6).scale(0.27, 0.20, 0.34).move(0.02, 0.57, 0.42), (1.0, 0.80, 0.10)); k.P(mf.sphere(0.5, 8, 6).scale(0.19, 0.19, 0.19).move(0.02, 0.72, 0.53), (1.0, 0.82, 0.12)); k.P(mf.cone(0.05, 0.10, 6).rotate(x=90).move(0.02, 0.71, 0.61), (1.0, 0.42, 0.06)); [k.P(octa((0.02 + e * 0.055, 0.755, 0.60), 0.017), (0.03, 0.03, 0.04)) for e in (-1, 1)]
        for i in range(16):
            a = g.uniform(0, 6.28); r = g.uniform(0.9, 1.7); k.B("tiles", mf.box(0.16, 0.03, 0.16).rotate(x=g.uniform(-30, 30), y=g.uniform(0, 90)).move(r * math.cos(a), 0.02, r * math.sin(a)), (0.8, 0.72, 1.0))
    k.T("steel", mf.tube([(-18.3, y + 4.4, -5.6), (-18.25, y + 3.9, -5.55), (-18.0, y + 3.55, -5.4)], 0.05, 6, False)); k.lamp((-17.4, y + 4.9, -5.0), "#9ae8ff", 11.0, 8.0, (-17.4, y, -5.0), 60); k.light_beam((-17.5, y + 5.2, -5.0), (-17.45, y + 0.6, -5.0), 0.9, 1.2, "#9ae8ff", 0.13)
    for i in range(12):
        a, q = g.uniform(0, 6.28), g.uniform(0.2, 1.0); x, z = -17.5 + q * math.cos(a), -5 + q * math.sin(a); h = g.uniform(0.3, 0.7); yy = y + g.uniform(1.0, 4.2); m = mf.Mesh(np.array([(x - 0.009, yy, z), (x + 0.009, yy, z), (x, yy + h, z)]), np.array([(0, 1, 2)]), None, np.zeros((3, 2))); m.C[:, :3] = (0.7, 0.95, 1.0); m.C[:, 3] = [0.5, 0.5, 0]; k.beams.append(m)
    with k.here(-13.3, -2.4, yaw=270):
        k.wardrobe(1.4, 2.2, 0.62, "door2", (1, 1, 1))
    with k.here(-13.35, -8.9, yaw=315):
        k.sofa(1.05, (0.16, 0.50, 0.48), seats=1)
    with k.here(-14.3, -4.6, yaw=100):
        k.dresser(1.4, 0.9, 0.5, 3, (1.0, 1.0, 0.95), open_=(0, 2)); goods(k, 0.2, 0.98, 0); k.table_lamp(0.93, "#ffd0a0", 2.0, 5.5, -0.5, 0)
    with k.here(-19.4, -1.6, yaw=90):
        k.nightstand((1, 1, 1), "#7af0e0", 2.6, 6.0)
    k.night_window((-19.74, y + 2.15, -8.2), (1, 0, 0), 1.5, 2.0, "rain:0", (0.12, 0.40, 0.40), 2.0, "white"); k.pendant((-15.0, y + 3.2, -6.8), y + 4.4, TEAL, 5.5, 9.0, 0.26, "white"); k.pendant((-16.4, y + 3.2, -1.8), y + 4.4, TEAL, 4.0, 8.0, 0.26, "white")
    k.decal((-15.9, y, -5.8), (0, 1, 0), 2.2, "damp", (0, 0, 1), tint=(0.45, 0.62, 0.66)); k.picture_frame((-12.79, y + 2.3, -4.4), (-1, 0, 0), 0.85, 0.9, "handposter"); CARE.append((-13.4, y, -0.8))


def shower(k):
    k.on(SECOND); lit("shower"); y = Y[2]; g = np.random.default_rng(81)
    with k.here(-18.35, 3.95, yaw=90):                                       # soundproof enough, said the drummer
        k.B("tiles", mf.box(2.6, 0.16, 2.6).move(0, 0, 0), (0.9, 1.0, 1.0)); k.block((0, 0.08, 0), (2.6, 0.18, 2.6), "tile shower")
        with k.here(0, 0.35, up=0.16):
            k.drum_kit((0.14, 0.58, 0.56))
        for e in (-1, 1):
            k.glass((e * 1.28, 1.15, -0.1), (e, 0, 0), 2.2, 2.0, (0.62, 0.95, 0.95), 0.13); k.T("steel", rod((e * 1.28, 0.16, 1.0), (e * 1.28, 2.2, 1.0), 0.025)); k.T("steel", rod((e * 1.28, 2.2, -1.25), (e * 1.28, 2.2, 1.0), 0.025)); s.box_collider(tuple(k._pt((e * 1.28, 1.15, -0.1))), (2.2, 2.1, 0.06), name="glass shower")
        k.T("steel", rod((0, 2.9, -1.28), (0, 3.1, -0.45), 0.03)); k.T("steel", mf.cylinder(0.26, 0.05, 12).move(0, 3.03, -0.32)); k.T("steel", rod((-0.3, 1.2, -1.27), (-0.3, 2.9, -1.27), 0.02))
        for i in range(34):
            a, q = g.uniform(0, 6.28), g.uniform(0, 0.5); x, z, h, yy = q * math.cos(a) * (1.3), -0.30 + q * math.sin(a) * 1.3, g.uniform(0.35, 0.8), g.uniform(0.3, 2.5); m = mf.Mesh(np.array([(x - 0.007, yy, z), (x + 0.007, yy, z), (x * 0.8, yy + h, z)]), np.array([(0, 1, 2)]), None, np.zeros((3, 2))); m.C[:, :3] = (0.75, 0.98, 1.0); m.C[:, 3] = [0.5, 0.5, 0.05]; k.beams.append(k._in(m))
        k.lamp((0, 2.8, 0.9), "#d6fff2", 8.0, 6.5)
        for i in range(20):
            k.P(octa((g.uniform(-1.1, 1.1), 0.20, g.uniform(0.9, 1.25)), g.uniform(0.08, 0.18), 0.09), np.array((0.88, 0.98, 1.0)) * g.uniform(0.9, 1.1))
    for i, z in enumerate((1.0, 2.2)):
        with k.here(-12.98, z, yaw=270):
            k.sink((1, 1, 1), mirror=(0.44, 0.60, 0.58))
            if i:
                k.decal((0.05, 1.62, -0.19), (0, 0, 1), 0.72, "crack:1", tint=1.6)
    with k.here(-13.05, 6.6, yaw=270):
        k.toilet((1, 1, 1)); k.block((0, 0.4, 0), (0.45, 0.8, 0.7), "ceramic toilet")
    with k.here(-13.5, 2.2, yaw=250):
        k.boxed(1.3, 0.85, 0.7, "case"); k.block((0, 0.43, 0), (1.3, 0.86, 0.7), "wood case"); goods(k, 0.0, 0.93, 0)
    with k.here(-16.2, 6.3, yaw=-25):                                        # stacked drums: head-high cover
        k.drum(0.42, 0.62, (0.14, 0.58, 0.56), seg=14); k.drum(0.36, 0.55, (0.90, 0.85, 0.75), 0.03, 0.63, 0, seg=14); k.drum(0.26, 0.40, (0.85, 0.25, 0.45), -0.03, 1.19, 0, seg=12); k.block((0, 0.8, 0), (0.78, 1.6, 0.78), "wood drums")
    for x, z, w in ((-15.0, 3.0, 6.5), (-14.4, 6.2, 4.5), (-18.2, 1.0, 3.5)):
        k.P(mf.sphere(0.17, 9, 6).move(x, y + 4.05, z), rgb("#d6fff2") * 1.1, mat="glow"); k.T("brass", mf.cylinder(0.10, 0.12, 8).move(x, y + 4.24, z)); k.halo((x, y + 4.05, z), 0.6, "#d6fff2", 0.26); k.lamp((x, y + 3.75, z), "#d6fff2", w, 8.5)
    for (x, z, n, yy, w, c) in ((-12.78, 5.35, (-1, 0, 0), 2.3, 0.9, "catmark"), (-14.0, 0.14, (0, 0, 1), 2.1, 0.9, "ringbolt"), (-13.4, 7.36, (0, 0, -1), 2.0, 0.9, "crown")):
        k.decal((x, y + yy, z), n, w, c, tint=rgb("#ff3f98"))
    k.decal((-17.0, y, 3.9), (0, 1, 0), 2.0, "damp", (0, 0, 1), tint=(0.5, 0.75, 0.72)); CARE.append((-19.2, y, 1.2))


def black(k):
    k.on(SECOND); lit("black"); y = Y[2]; ink = (0.055, 0.055, 0.065)
    with k.here(-16.6, 14.6, yaw=150):                                       # nobody knows who left it, nobody has sat on it
        k.P(mf.disc(1.35, 24).move(0, 0.010, 0), (0.50, 0.50, 0.52)); k.P(mf.ring(1.42, 1.35, 24).move(0, 0.012, 0), (0.9, 0.9, 0.92)); w = (1.1, 1.1, 1.12)
        for x in (-0.2, 0.2):
            k.P(mf.box(0.05, 0.45, 0.05).move(x, 0.0, 0.2), w); k.P(mf.box(0.05, 1.05, 0.05).move(x, 0.0, -0.2), w)
        k.P(mf.box(0.48, 0.05, 0.46).move(0, 0.44, 0), w); [k.P(mf.box(0.40, 0.09, 0.03).move(0, yy, -0.2), w) for yy in (0.62, 0.79, 0.95)]; k.block((0, 0.5, 0), (0.48, 1.0, 0.46), "wood chair"); k.balloon((0.35, 2.3, -0.15), (0.95, 0.10, 0.12), 1.25, 0.19)
        k.lamp((0, 4.0, 0.2), "#ffffff", 30.0, 8.0, (0, 0, 0), 27); k.light_beam((0, 4.35, 0.2), (0, 0.02, 0.0), 0.18, 1.3, "#ffffff", 0.18, 0.02, 4); k.T("black", mf.cylinder(0.20, 0.35, 10).move(0, 4.05, 0.2)); k.glow(mf.disc(0.17, 10).flip().move(0, 4.04, 0.2), "#ffffff")
    for x, z, w, h, d, yw in ((-14.3, 11.6, 1.5, 1.05, 0.7, 12), (-18.4, 17.4, 0.8, 2.3, 0.8, 30), (-14.2, 17.6, 1.6, 1.15, 0.7, -35), (-18.3, 11.6, 0.9, 2.1, 0.9, 5)):       # black blocks with one chalk edge, so nobody runs into them
        with k.here(x, z, yaw=yw):
            k.P(mf.box(w, h, d), (0.085, 0.085, 0.10)); k.block((0, h / 2, 0), (w, h, d), "wood block")
            for a in (-1, 1):
                k.P(rod((-w / 2, h, a * d / 2), (w / 2, h, a * d / 2), 0.012), (0.80, 0.80, 0.84)); k.P(rod((a * w / 2, h, -d / 2), (a * w / 2, h, d / 2), 0.012), (0.80, 0.80, 0.84)); [k.P(rod((a * w / 2, 0, b * d / 2), (a * w / 2, h, b * d / 2), 0.010), (0.55, 0.55, 0.60)) for b in (-1, 1)]
            goods(k, 0, h + 0.08, 0) if h < 1.1 else None
    g = np.random.default_rng(91)
    for (x, z, n, yy, w) in ((-19.72, 13.2, (1, 0, 0), 2.1, 1.1), (-19.72, 16.2, (1, 0, 0), 2.9, 0.7), (-19.72, 9.8, (1, 0, 0), 1.6, 0.6), (-17.0, 19.72, (0, 0, -1), 2.3, 1.3), (-14.6, 19.72, (0, 0, -1), 3.0, 0.6), (-18.8, 19.72, (0, 0, -1), 1.5, 0.7), (-12.78, 17.4, (-1, 0, 0), 2.4, 0.9)):       # the paint watches back
        k.decal((x, y + yy, z), n, w, "eyemark", tint=(0.30, 0.30, 0.34), spin=g.uniform(-12, 12))
    for x, z in ((-12.80, 11.2), (-12.80, 15.6)):
        k.lamp((x - 0.5, y + 3.2, z), "#dfe6ff", 3.0, 6.0); k.glow(octa((x - 0.05, y + 3.2, z), 0.05), "#eef2ff"); k.halo((x - 0.08, y + 3.2, z), 0.42, "#dfe6ff", 0.25)
    k.lamp((-16.2, y + 3.6, 10.2), "#dfe6ff", 3.0, 8.0); k.lamp((-16.4, y + 3.6, 18.4), "#dfe6ff", 2.6, 7.0); CARE.append((-19.0, y, 18.8))


def upside(k):
    k.on(SECOND); lit("upside"); y = Y[2]; c = "#ffe69a"
    with k.here(-10.2, 17.3, y=y + 4.38, roll=180, yaw=20):                   # everything that belongs on the floor is on the ceiling
        k.bed(1.7, 2.1, (0.86, 0.36, 0.14), solid=False); k.rug(3.2, 2.4, y=0.015, z=0.4)
    with k.here(-4.4, 14.6, y=y + 4.38, roll=180, yaw=0):
        k.table(1.3, 0.8, solid=False); k.table_lamp(0.76, "#ffe08a", 3.0, 7.0, 0.3, 0.0); k.bottle(-0.3, 0.76, 0.1, (0.10, 0.36, 0.16)); k.boxed(0.4, 0.03, 0.4, "pizza", -0.05, 0.765, -0.15)
        with k.here(-0.15, 0.85, yaw=180):
            k.chair((1, 0.9, 0.7), (0.72, 0.42, 0.10)); k.bones("sit", "top", hands=((-0.28, 0.94, 0.46), (0.28, 0.94, 0.46)), look=(0, 16)); k.quad("props", (0, 0.95, 0.50), (0, 0.25, -1), 0.60, 0.42, uv=k.cells_["paper"], tint=(1.2, 1.2, 1.1)); k.quad("props", (0, 0.95, 0.51), (0, -0.25, 1), 0.60, 0.42, uv=k.cells_["paper"], tint=(1.2, 1.2, 1.1))
    with k.here(-11.8, 14.2, y=y + 4.38, roll=180, yaw=90):
        k.tv(0.75, "cook", 2.0, "#ffc86a")
    with k.here(-4.6, 18.6, y=y + 4.38, roll=180, yaw=230):
        k.sofa(1.7, (0.80, 0.52, 0.12), solid=False)
    with k.here(-7.7, 18.9, y=y + 4.38, roll=180, yaw=180):
        k.floor_lamp("#ffe08a", 4.5, 8.0)
    with k.here(-10.2, 14.9, yaw=10):                                        # and the lights grow out of the floor
        for r, h in ((0.62, 0.95),):
            k.T("brass", mf.lathe([(0.22, 0.0), (0.06, 0.10), (0.10, 0.30), (0.04, 0.55), (0.12, 0.72), (0.03, 0.95)], 9)); k.T("brass", mf.torus(r, 0.03, 18, 3).move(0, 0.62, 0))
            for i in range(8):
                a = i * math.pi / 4; q = np.array([r * math.cos(a), 0.62, r * math.sin(a)]); k.T("brass", rod((0, 0.72, 0), q, 0.016)); k.glow(octa(q + [0, 0.14, 0], 0.035, 0.07), "#ffe08a", 1.3); k.halo(q + [0, 0.14, 0], 0.26, "#ffd84a", 0.32); k.P(octa(q + [0, -0.12, 0], 0.03, 0.07), (1.0, 0.95, 0.75))
        k.lamp((0, 1.25, 0), c, 9.0, 9.0); k.block((0, 0.4, 0), (1.0, 0.85, 1.0), "metal lamp")
    with k.here(-5.4, 16.6, yaw=35):                                         # the ceiling fan lies where it always was
        k.T("brass", mf.cylinder(0.20, 0.30, 10)); k.T("brass", rod((0, 0, 0), (0, 0.62, 0), 0.03)); [k.T("wood", mf.box(0.24, 0.03, 1.05).rotate(x=0, z=9).move(0, 0.62, 0.72).rotate(y=a)) for a in (0, 90, 180, 270)]; k.T("brass", mf.cylinder(0.14, 0.12, 9).move(0, 0.56, 0)); k.block((0, 0.35, 0), (0.6, 0.7, 0.6), "wood fan")
    with k.here(-8.4, 18.7, yaw=170):
        k.boxed(1.3, 1.05, 0.65, "suit:3"); k.block((0, 0.53, 0), (1.3, 1.05, 0.65), "wood trunk"); goods(k, 0, 1.13, 0)
    with k.here(-3.5, 13.4, yaw=-60):
        k.boxed(0.9, 0.62, 0.6, "suit:4"); k.boxed(0.75, 0.5, 0.5, "suit:1", 0.02, 0.63, 0, ry=12); k.block((0, 0.56, 0), (0.9, 1.12, 0.6), "wood trunk")
    for (x, z, n, cell) in ((-9.0, 12.76, (0, 0, 1), "bones"), (-3.6, 12.76, (0, 0, 1), "cat"), (-6.6, 19.74, (0, 0, -1), "sea"), (-12.24, 17.0, (1, 0, 0), "gold")):
        k.picture_frame((x, y + 2.3, z), n, 0.9, 0.95, cell, spin=180)
    k.lamp((-7.4, y + 1.2, 16.6), c, 6.0, 9.0); k.lamp((-4.6, y + 0.7, 14.6), c, 3.5, 7.0); CARE.append((-11.6, y, 18.9))


def fort(k):
    k.on(SECOND); lit("fort"); y = Y[2]; warm = "#ffb48a"; cs = [(1.0, 0.94, 0.96), (0.95, 0.86, 0.74), (0.86, 0.92, 1.0), (1.0, 0.80, 0.82)]

    def matt(x, z, yw, up=0.0, w=1.9, h=1.05, i=0, lean=0.0, solid=True):
        with k.here(x, z, yaw=yw, up=up, pitch=lean):
            k.bx("cloth", w, h, 0.26, 0, 0, 0, cs[i % 4]); [k.T("leather", octa((a * w * 0.28, b * h, e * 0.13), 0.022), (0.7, 0.4, 0.4)) for a in (-1, 0, 1) for b in (0.32, 0.68) for e in (-1, 1)]
            if solid:
                k.block((0, h / 2, 0), (w, h, 0.28), "cloth mattress")
    for i, (x, z, yw, up) in enumerate(((5.55, 14.85, 0, 0), (8.75, 14.85, 0, 0), (4.75, 15.9, 90, 0), (4.75, 17.85, 92, 0), (9.55, 15.9, 90, 0), (9.55, 17.85, 88, 0), (5.70, 18.95, 2, 0), (7.9, 18.95, 0, 0), (4.75, 16.9, 90, 1.06), (9.55, 16.9, 90, 1.06), (6.8, 18.97, 0, 1.06))):       # curtain walls and an upper course
        matt(x, z, yw, up, i=i)
    for x, z in ((4.75, 14.85), (9.55, 14.85), (4.75, 18.95), (9.55, 18.95)):       # four towers of cushions with flags
        with k.here(x, z):
            for q in range(5):
                k.bx("cloth", 0.72, 0.40, 0.72, 0, q * 0.41, 0, cs[(q + int(x)) % 4], ry=q * 7 - 12)
            k.block((0, 1.03, 0), (0.7, 2.06, 0.7), "cloth tower"); k.T("wood", rod((0, 2.0, 0), (0, 3.25, 0), 0.02)); k.B("cloth", mf.Mesh(np.array([(0, 3.22, 0), (0, 2.80, 0), (0.62, 3.00, 0.10)]), np.array([(0, 1, 2)]), None, np.zeros((3, 2))), ((0.95, 0.25, 0.30), (0.98, 0.78, 0.22))[int(x > 5)])
    for i in range(7):                                                       # pillows for battlements
        k.pillow(4.98 + i * 0.72, y + 1.05, 14.85, 0, 0.5, 0.30, cs[i % 4]) if i not in (2, 3, 4) else None
    k.drape((7.15, y + 2.15, 14.72), (1, 0, 0), (0, 0, -1), 1.35, 1.0, (0.92, 0.36, 0.40), 4); k.T("wood", rod((4.75, y + 2.18, 14.85), (9.55, y + 2.18, 14.85), 0.03)); k.bulb((7.15, y + 1.75, 17.0), "#ffc88a", 7.0, 7.5, 0.08, 0.7)
    with k.here(6.2, 18.1, yaw=170):                                         # its king fell asleep on guard
        k.bones("sit", "crown", hands=((-0.30, 0.62, 0.42), (0.40, 0.90, 0.30)), look=(24, 26)); k.bx("cloth", 0.7, 0.42, 0.6, 0, 0, -0.05, cs[3]); k.T("wood", rod((0.42, 0.0, 0.34), (0.42, 1.9, 0.30), 0.02)); k.pillow(0.42, 1.80, 0.30, 0, 0.36, 0.20, cs[1])
    goods(k, 8.4, 0.35, 17.9); goods(k, 0.2, 0.86, 14.9)
    with k.here(0.2, 14.9, yaw=8):
        k.dresser(1.5, 0.78, 0.6, 2, (1, 1, 1), open_=(1,))
    matt(-0.9, 16.8, 65, 0, 1.9, 1.05, 2, -8); matt(2.9, 14.5, -28, 0, 1.7, 1.05, 1, 6)
    for x, z, a in ((0.6, 18.9, 20), (3.4, 19.2, 80), (-1.6, 14.0, 140), (3.6, 16.2, 10), (-1.8, 19.2, 50)):
        k.pillow(x, y, z, a, tint=cs[int(a) % 4])
    g = np.random.default_rng(14)
    for i in range(26):                                                      # feathers in the air
        p = np.array([g.uniform(-2, 9.6), y + g.uniform(0.1, 3.6), g.uniform(13, 19.6)]); d = unit(g.normal(size=3)) * 0.07; e = unit(np.cross(d, [0.3, 1, 0.2])) * 0.018; k.B("cloth", mf.Mesh(np.array([p - d, p + e, p + d, p - e]), np.array([(0, 1, 2), (0, 2, 3)]), None, np.zeros((4, 2))), (1.0, 0.98, 0.95))
    k.pendant((0.6, y + 3.2, 16.6), y + 4.4, warm, 6.0, 9.5, 0.28, "white"); k.pendant((6.9, y + 3.5, 13.4), y + 4.4, warm, 4.0, 8.0, 0.24, "white"); k.night_window((-0.4, y + 2.2, 19.74), (0, 0, -1), 1.7, 2.0, "rain:1", (0.62, 0.28, 0.32), 2.0, "white"); k.night_window((3.5, y + 2.2, 19.74), (0, 0, -1), 1.7, 2.0, "rain:2", (0.62, 0.28, 0.32), 2.0, "white"); k.decal((-1.2, y + 2.2, 12.64), (0, 0, 1), 0.9, "catmark", tint=rgb("#ff6a7a")); CARE.append((9.3, y, 13.3))


def camp(k):
    k.on(SECOND); lit("camp"); y = Y[2]; g = np.random.default_rng(101)
    with k.here(17.7, 17.5, yaw=225):                                        # the tent
        w, h, l = 1.35, 1.95, 2.6; cl = np.array((0.95, 0.42, 0.12))
        for sg in (-1, 1):
            m = mf.Mesh(np.array([(0, h, l / 2), (0, h, -l / 2), (sg * w, 0, -l / 2), (sg * w, 0, l / 2), (sg * w * 0.5, h * 0.46, l / 2), (sg * w * 0.5, h * 0.46, -l / 2)]), np.array([(0, 1, 5), (0, 5, 4), (4, 5, 2), (4, 2, 3)]), None, np.zeros((6, 2))); m.C[:, :3] = cl * np.array([0.8, 0.7, 0.9, 1.0, 1.35, 1.2])[:, None]; k.B("cloth", m); f = mf.Mesh(np.array([(0, h, l / 2), (sg * w, 0, l / 2), (sg * w * 0.62, 0, l / 2 + 0.32)]), np.array([(0, 1, 2)]), None, np.zeros((3, 2))); k.B("cloth", f, cl * 0.8); k.T("wood", rod((sg * 0.04, 0, l / 2 + 0.02), (-sg * 0.05, h + 0.12, l / 2 + 0.02), 0.022))
            k.block((sg * w * 0.62, 0.55, 0), (0.12, 1.3, l), "cloth tent")
        k.B("cloth", mf.Mesh(np.array([(0, h, -l / 2), (-w, 0, -l / 2), (w, 0, -l / 2)]), np.array([(0, 1, 2)]), None, np.zeros((3, 2))), cl * 0.8); k.bulb((0, 1.35, -0.2), "#ffa04a", 6.0, 6.0, 0.07, 0.6); k.bx("leather", 0.7, 0.16, 1.8, -0.3, 0, -0.2, (0.24, 0.42, 0.62)); goods(k, 0.45, 0.10, -0.3)
    with k.here(13.0, 17.4):                                                 # the fire, in a sink: they were not completely irresponsible
        k.T("white", mf.lathe([(0.30, 0.0), (0.52, 0.10), (0.58, 0.26), (0.50, 0.26), (0.42, 0.12)], 12)); [k.T("wood", mf.beam((0.34 * math.cos(a), 0.14, 0.34 * math.sin(a)), (-0.10 * math.cos(a), 0.52, -0.10 * math.sin(a)), 0.08, 0.08), (0.7, 0.45, 0.35)) for a in np.arange(5) * 1.257]
        for i in range(7):                                                   # flames as crossed tongues
            a = i * 0.9; r = 0.10 + 0.07 * (i % 3); h = 0.95 - 0.10 * i; p = np.array([r * math.cos(a), 0.20, r * math.sin(a)]); d = np.array([math.cos(a * 1.7), 0, math.sin(a * 1.7)]) * 0.13; m = mf.Mesh(np.array([p - d, p + d, p + d * 0.9 + [0, h * 0.4, 0], p + [0.03, h, 0.02], p - d * 0.9 + [0, h * 0.36, 0]]), np.array([(0, 1, 2), (0, 2, 4), (4, 2, 3)]), None, np.zeros((5, 2))); m.C[:, :3] = [(1.0, 0.86, 0.40), (1.0, 0.86, 0.40), (1.0, 0.50, 0.10), (0.92, 0.18, 0.04), (1.0, 0.50, 0.10)]; k.B("glow", m)
        k.halo((0, 0.6, 0), 1.3, "#ff7a1e", 0.34); k.lamp((0, 0.95, 0), "#ff8a2e", 13.0, 9.5); k.block((0, 0.2, 0), (0.9, 0.4, 0.9), "ceramic sink")
    for x, z, yw in ((11.6, 18.4, 30), (13.4, 19.1, 100)):
        with k.here(x, z, yaw=yw):
            k.T("wood", mf.cylinder(0.22, 1.5, 9).rotate(z=90).move(0.75, 0.22, 0), (0.9, 0.75, 0.6)); k.block((0, 0.22, 0), (1.5, 0.44, 0.42), "wood log")
    with k.here(13.35, 18.98, yaw=196, up=-0.03):                            # marshmallow duty
        k.bones("sit", "party", hands=((-0.34, 0.86, 0.44), (0.18, 0.92, 0.52)), look=(-6, 10)); k.T("wood", rod((0.18, 0.92, 0.50), (0.06, 1.02, 1.28), 0.010)); k.P(mf.cylinder(0.045, 0.08, 7).rotate(x=80).move(0.06, 1.04, 1.30), (1.0, 0.94, 0.88))
    for x, z, s_ in ((10.8, 16.3, 1.0), (19.2, 14.6, 1.1), (19.1, 19.2, 0.9), (15.4, 19.4, 0.85), (10.7, 19.3, 0.8)):       # hat stands with ambitions
        with k.here(x, z, scale=s_):
            k.T("wood", rod((0, 0, 0), (0, 2.4, 0), 0.045)); k.T("wood", mf.cylinder(0.24, 0.05, 8))
            for q, (r, h) in enumerate(((0.72, 0.75), (0.56, 1.35), (0.38, 1.92))):
                m = mf.lathe([(r, 0.0), (0.05, 0.72)], 9); m.C[:, :3] = np.array((0.16, 0.42, 0.17)) * np.where(m.P[:, 1:2] < 0.1, 0.75, 1.35); k.B("cloth", m.rotate(y=q * 20).move(0, h, 0))
            k.block((0, 1.1, 0), (0.5, 2.2, 0.5), "wood tree")
    for i in range(34):                                                      # a sky of their own
        x, z = g.uniform(10.5, 19.6), g.uniform(12.9, 19.6)
        if math.hypot(x - 15, z - 15) > 0.1:
            k.glow(octa((x, y + 4.36, z), 0.030), "#fff2c0", 1.2)
    k.glow(mf.disc(0.34, 14).flip().move(12.2, y + 4.37, 15.2), "#fff0b0", 1.0); k.P(mf.disc(0.30, 14).flip().move(12.34, y + 4.36, 15.28), (0.16, 0.24, 0.20))
    with k.here(12.6, 14.3, yaw=60):
        k.boxed(1.15, 0.60, 0.6, "case", tint=(0.8, 1.1, 0.7)); k.block((0, 0.30, 0), (1.15, 0.6, 0.6), "wood cooler"); goods(k, 0, 0.68, 0)
    with k.here(15.2, 13.45, yaw=94, up=0.0):                                # a canoe, obviously
        m = mf.lathe([(0.02, -1.7), (0.26, -1.1), (0.40, 0.0), (0.26, 1.1), (0.02, 1.7)], 10, 180).rotate(x=90).scale(1, 1.1, 1); k.T("wood", m.rotate(z=90).move(0, 0.45, 0), (1.1, 0.5, 0.35)); k.block((0, 0.35, 0), (0.7, 0.7, 3.0), "wood canoe")
    k.sconce((19.72, y + 2.4, 16.9), (-1, 0, 0), "#ff8a3a", 3.0, 7.0); k.lamp((17.0, y + 3.4, 14.4), "#ff8a3a", 3.6, 8.0); k.lamp((11.4, y + 3.4, 14.0), "#ff8a3a", 3.0, 7.0); k.night_window((17.2, y + 2.2, 19.74), (0, 0, -1), 1.6, 2.0, "rain:0", (0.30, 0.40, 0.20), 1.8, "white"); CARE.append((19.2, y, 16.0))


def heart(t, r):
    return r * 0.0625 * 16 * math.sin(t) ** 3, r * 0.0625 * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t))


def pink(k):
    k.on(SECOND); lit("pink"); y = Y[2]; P0 = np.array((1.0, 0.30, 0.56)); ts = np.linspace(0, 2 * math.pi, 25)[:-1]
    with k.here(17.3, 7.7, yaw=270):                                         # the bed that sold a thousand postcards
        with k.here(0, 0.1, yaw=180):
            m = mf.prism([heart(t, 1.70) for t in ts], 0.42); k.T("leather", m, P0 * 0.72); m = mf.prism([heart(t, 1.56) for t in ts], 0.26).move(0, 0.42, 0); k.P(m, P0 * 1.05); m = mf.prism([heart(t, 0.9) for t in ts], 0.05).move(0, 0.68, 0); k.P(m, (1.0, 0.72, 0.84))
        for x in (-0.75, 0, 0.75):
            with k.here(x, -1.05, yaw=180 + x * 20, up=0.70, pitch=62):
                k.P(mf.prism([heart(t, 0.36) for t in ts[::2]], 0.14), (1.0, 0.86, 0.92) if x else (0.95, 0.10, 0.30))
        k.block((0, 0.34, 0), (2.7, 0.68, 2.5), "cloth bed")
        with k.here(0, -1.95, up=1.55, pitch=90):                            # head board: a heart of bulbs
            k.T("leather", mf.prism([(a, -b) for a, b in (heart(t, 1.25) for t in ts)], 0.14), P0 * 0.8)
        for i, t in enumerate(ts):
            a, b = heart(t, 1.36); (k.bulb((a, 1.55 + b, -1.80), "#ffd0e0", 0, 1, 0.05, 0.20, 0.34, lamp=False) if i % 7 != 3 else k.P(octa((a, 1.55 + b, -1.80), 0.05), (0.4, 0.3, 0.34)))
        k.lamp((0, 2.1, -1.0), "#ff86bc", 7.0, 8.0)
        for e in (-1, 1):
            k.drape((e * 1.9, 4.3, -1.95), (1, 0, 0), (0, 0, 1), 1.1, 4.1, (0.86, 0.16, 0.42), 5)
    with k.here(13.3, 9.6, yaw=90):                                          # vanity
        k.dresser(1.5, 0.80, 0.55, 2, (1.4, 0.8, 1.0)); k.quad("plain", (0, 1.62, -0.22), (0, 0, 1), 1.0, 1.15, tint=(0.70, 0.42, 0.54)); [k.bulb((e * 0.60, 1.18 + 0.29 * i, -0.18), "#ffd8e6", 0, 1, 0.045, 0.16, 0.34, lamp=False) for e in (-1, 1) for i in range(4)]; k.lamp((0, 1.7, 0.4), "#ffb0d0", 3.0, 5.5); goods(k, 0.3, 0.88, 0.05)
    with k.here(15.0, 5.0, yaw=200):                                         # a rug that is happy to see you
        fur = (1.0, 0.52, 0.72); k.P(mf.sphere(0.5, 12, 5).scale(1.5, 0.12, 1.9).move(0, 0.03, 0), fur); [k.P(mf.sphere(0.5, 8, 4).scale(0.5, 0.10, 0.9).rotate(y=a * 40).move(a * 0.85, 0.03, b * 0.85), fur) for a in (-1, 1) for b in (-1, 1)]; k.P(mf.sphere(0.5, 10, 7).scale(0.62, 0.46, 0.55).move(0, 0.22, 1.10), fur); [k.P(mf.sphere(0.5, 7, 5).scale(0.24, 0.24, 0.12).move(e * 0.24, 0.44, 1.05), (1.0, 0.72, 0.84)) for e in (-1, 1)]; k.P(mf.sphere(0.5, 8, 5).scale(0.28, 0.2, 0.2).move(0, 0.18, 1.36), (1.0, 0.84, 0.90)); [k.P(octa((e * 0.13, 0.32, 1.34), 0.035), (0.05, 0.03, 0.05)) for e in (-1, 1)]; k.P(octa((0, 0.24, 1.46), 0.04, 0.03), (0.25, 0.05, 0.12))
    with k.here(16.0, 11.5, yaw=180):
        k.sofa(1.7, (0.96, 0.34, 0.56))
    with k.here(14.4, 11.6, yaw=170):
        room_service(k, 0, 0, 0)
    with k.here(19.35, 4.4, yaw=270):
        k.nightstand((1.5, 0.9, 1.1), "#ff8ac0", 2.6, 6.0)
    with k.here(14.7, 8.35, yaw=70):                                         # folding screen, taller than you
        for i in range(3):
            with k.here(-0.72 + i * 0.72, 0.08 * (-1) ** i, yaw=16 * (-1) ** i):
                k.bx("leather", 0.72, 1.85, 0.04, 0, 0.06, 0, P0 * 0.9); k.bx("brass", 0.76, 0.05, 0.06, 0, 1.90, 0)
        k.block((0, 0.98, 0), (2.1, 1.95, 0.2), "cloth screen")
    k.pendant((14.8, y + 3.1, 8.6), y + 4.4, "#ffb4d2", 5.0, 9.0, 0.30, "brass"); k.pendant((17.0, y + 3.1, 4.2), y + 4.4, "#ffb4d2", 3.6, 7.5, 0.26, "brass"); k.picture_frame((13.4, y + 2.4, 12.24), (0, 0, -1), 0.9, 0.95, "cat"); k.decal((15.6, y, 9.6), (0, 1, 0), 1.6, "confetti", (0, 0, 1)); CARE.append((13.2, y, 4.0))


def amps(k):
    k.on(SECOND); lit("amps"); y = Y[2]; g = np.random.default_rng(111); red = "#ff3524"
    with k.here(17.4, -3.2, yaw=270):                                        # sleep is vibration
        for i in range(2):
            for j in range(2):
                with k.here(-0.62 + i * 1.24, 0.35 + j * 1.20, pitch=-90, up=0.62):
                    with k.here(0, 0.0, y=-0.6, scale=1.0):
                        k.amp(1.20, 1.18, 0.62, solid=False)
        k.bx("cloth", 2.35, 0.20, 2.15, 0, 0.64, 0.95, (0.95, 0.88, 0.90)); k.bx("leather", 2.42, 0.09, 1.45, 0, 0.82, 1.32, (0.50, 0.10, 0.10)); k.block((0, 0.42, 0.95), (2.45, 0.86, 2.4), "wood bed")
        for i in range(3):
            with k.here(-1.24 + i * 1.24, -0.62):
                k.amp(1.2, 1.16, 0.55, head=i == 1, solid=False)
                if i != 1:
                    with k.here(0, 0, up=1.17):
                        k.amp(1.2, 1.16, 0.55, solid=False)
        k.block((0, 1.1, -0.62), (3.7, 2.2, 0.6), "wood amplifier")
        with k.here(0.35, 1.45, up=0.94, pitch=-90, yaw=0):                  # quiet, somebody is asleep
            with k.here(0, 0.0, y=-0.9):
                k.bones("stand", "hair", hands=((-0.20, 1.16, 0.20), (0.18, 1.10, 0.20)), look=(20, 0), feet=((-0.12, 0.05, 0.02), (0.12, 0.05, 0.02)))
        k.pillow(0.35, 0.86, 0.12, 0, 0.8, 0.5)
    for i, (x, z, yw, n) in enumerate(((19.3, 0.9, 262, 2), (13.0, -4.3, 95, 1), (14.4, 1.75, 178, 1), (12.98, -6.9, 88, 2))):
        with k.here(x, z, yaw=yw):
            for q in range(n):
                with k.here(0.03 * q, 0, up=q * 1.17):
                    k.amp(1.15, 1.15, 0.5, head=q == n - 1, solid=False)
            k.block((0, n * 0.58 + 0.15, 0), (1.15, n * 1.17 + 0.3, 0.5), "wood amplifier")
    with k.here(14.9, -6.9, yaw=30):
        k.boxed(1.4, 0.85, 0.7, "case"); k.block((0, 0.43, 0), (1.4, 0.86, 0.7), "wood case"); goods(k, 0, 0.93, 0)
    for x, z, yw, t, b in ((15.4, 1.9, 170, (0.95, 0.75, 0.18), "round"), (13.0, -6.35, 90, (0.20, 0.50, 0.90), "bolt"), (18.2, 1.5, 200, (0.9, 0.9, 0.88), "round")):       # guitars lean where they were dropped
        with k.here(x, z, yaw=yw, pitch=-13, up=0.04):
            k.guitar(t, b)
    for q in range(4):                                                       # cables, everywhere, always
        p = np.array([g.uniform(13.4, 18.8), y + 0.03, g.uniform(-9, -6)]); path = [tuple(p)]
        for i in range(9):
            p = p + [g.uniform(-0.7, 0.7), 0, g.uniform(0.2, 1.0)]; p[0] = np.clip(p[0], 13.0, 19.5); path.append(tuple(p))
        [k.T("black", rod(a, b, 0.016), (1.0, 0.9, 0.9) if q % 2 else (2.4, 0.7, 0.6)) for a, b in zip(path[:-1], path[1:])]
    k.pendant((15.0, y + 3.0, -1.2), y + 4.4, red, 15.0, 11.5, 0.28, "black"); k.pendant((16.6, y + 3.0, -7.0), y + 4.4, red, 13.0, 11.0, 0.28, "black"); k.lamp((18.6, y + 2.4, -2.6), "#ff9a6a", 6.0, 9.0); neon(k, [(19.72, y + 3.7, -8.5), (19.72, y + 3.7, 2.0)], red, 0.03)
    posters(k, [(12.78, 0.9, (1, 0, 0), 2.2, 0.8, "bolt"), (19.72, -6.4, (-1, 0, 0), 2.2, 0.9, "eyeposter"), (15.6, -9.74, (0, 0, 1), 2.4, 0.8, "handposter")]); k.decal((16.0, y, -5.4), (0, 1, 0), 1.0, "cards", (0, 0, 1)); CARE.append((13.2, y, -9.0 + 0.2))


def balconies(k):
    for L, t in ((SECOND, (0.20, 0.52, 0.50)), (TOP, (0.46, 0.26, 0.62))):
        k.on(L); y = Y[L]
        for x, z in ((-16.4, -11.6), (1.4, -11.6)):
            with k.here(x + (4.6 if L == TOP and x < 0 else 2.4 if L == TOP else 0), z):
                k.round_table(0.34, 0.74, style="black"); k.candle((0, 0.74, 0), color="#ffb95a", power=1.6); goods(k, 0, 0.82, 0) if x > 0 else None
                with k.here(0.75, 0.05, yaw=265):
                    k.chair((0.5, 0.45, 0.5), t, "black")
        with k.here(15.6 if L == SECOND else -4.6, -10.75, yaw=180):
            k.T("black", mf.box(1.4, 0.75, 0.5)); k.block((0, 0.4, 0), (1.4, 0.8, 0.5), "metal box"); g = np.random.default_rng(L)
            for i in range(9):
                a = np.array([g.uniform(-0.6, 0.6), 0.74, g.uniform(-0.15, 0.15)]); d = np.array([g.uniform(-0.3, 0.3), g.uniform(0.3, 0.65), g.uniform(-0.2, 0.2)]); k.B("cloth", mf.Mesh(np.array([a - [0.07, 0, 0], a + [0.07, 0, 0], a + d]), np.array([(0, 1, 2)]), None, np.zeros((3, 2))), np.array((0.20, 0.34, 0.20)) * g.uniform(0.6, 1.4))
        with k.here(-6.0 if L == SECOND else 13.2, -12.0, yaw=160, pitch=18, up=0.12):       # it did not make it over the rail
            k.tv(0.7, None); k.decal((-0.07, 0.31, 0.265), (0, 0, 1), 0.42, "crack:0", tint=2.2)
        for x in (-9.95, 10.05):                                             # the fire ladders
            if (x < 0) == (L == TOP):
                xx = x; [k.T("black", rod((xx + e * 0.24, Y[L] - 5, -10.55), (xx + e * 0.24, Y[L] + 1.1, -10.55), 0.03)) for e in (-1, 1)]; [k.T("black", rod((xx - 0.24, Y[L] - 4.7 + 0.42 * i, -10.55), (xx + 0.24, Y[L] - 4.7 + 0.42 * i, -10.55), 0.02)) for i in range(13)]


# ----------------------------------------------------------------------------------------------- top floor
def bath(k):
    k.on(TOP); lit("bath"); y = Y[3]; g = np.random.default_rng(121); c = "#8fe8ff"
    for i in range(26):                                                      # half a curtain still goes round the hole
        a = math.radians(i * 13.8); q = np.array([-17.5 + 1.62 * math.cos(a), 0, -5.0 + 1.72 * math.sin(a)]); b = math.radians((i + 1) * 13.8); q2 = np.array([-17.5 + 1.62 * math.cos(b), 0, -5.0 + 1.72 * math.sin(b)]); k.T("brass", rod(q + [0, y + 2.45, 0], q2 + [0, y + 2.45, 0], 0.022))
    for a in (100, 128, 156, 184, 212, 240):
        q = np.array([-17.5 + 1.62 * math.cos(math.radians(a)), y + 2.44, -5.0 + 1.72 * math.sin(math.radians(a))]); t = np.array([-math.sin(math.radians(a)), 0, math.cos(math.radians(a))]); k.drape(q, t, (math.cos(math.radians(a)), 0, math.sin(math.radians(a))), 0.80, 2.1, (0.72, 0.92, 1.0) if a % 56 else (1.0, 0.62, 0.78), 3)
    for x, z, h in ((-18.9, -6.2, 1.1), (-18.95, -5.9, 0.8)):                # pipes that miss their tub
        k.T("brass", mf.tube([(x, y, z), (x, y + h * 0.7, z), (x + 0.15, y + h, z + 0.05), (x + 0.45, y + h * 0.98, z + 0.12)], 0.045, 6, False), (1.0, 0.8, 0.7))
        path = [(x + 0.45 + 0.75 * t, y + h * 0.98 - 1.6 * t * t * (1.1 + h) , z + 0.12 + 0.4 * t) for t in np.linspace(0, 1.1, 7)]
        for a, b in zip(path[:-1], path[1:]):
            m = mf.beam(a, b, 0.07, 0.05); m.C[:, :3] = (0.62, 0.92, 1.0); m.C[:, 3] = 0.5; k.beams.append(m)
    k.lamp((-17.6, y + 3.6, -5.0), c, 9.0, 9.0); k.halo((-17.6, y + 3.9, -5.0), 0.7, c, 0.28); k.glow(octa((-17.6, y + 4.0, -5.0), 0.10), c)
    for i, z in enumerate((-8.4, -7.0)):
        with k.here(-19.55, z, yaw=90):
            k.sink((1, 0.98, 1.05), mirror=(0.42, 0.52, 0.66)); k.sconce((0, 2.25, -0.20), (0, 0, 1), c, 1.8, 4.5)
    with k.here(-13.2, -3.8, yaw=270):
        k.toilet((1.0, 0.98, 1.05)); k.block((0, 0.4, 0), (0.45, 0.8, 0.7), "ceramic toilet")
    with k.here(-15.1, -8.6, yaw=8):                                        # towels, folded by somebody with hope
        k.bx("white", 1.4, 0.85, 0.7, 0, 0, 0, (0.86, 0.80, 1.05)); k.block((0, 0.43, 0), (1.4, 0.86, 0.7), "wood cupboard"); [k.bx("cloth", 0.42, 0.09, 0.34, -0.42, 0.85 + 0.092 * i, 0, ((0.7, 0.9, 1.0), (1.0, 0.7, 0.85))[i % 2]) for i in range(5)]; goods(k, 0.3, 0.93, 0)
    with k.here(-13.35, -0.75, yaw=235):
        k.wardrobe(1.2, 2.1, 0.55, "locker", (0.8, 0.8, 1.05))
    with k.here(-16.0, -1.4, yaw=-10):
        k.bx("white", 1.7, 1.15, 0.22, 0, 0, 0, (0.86, 0.80, 1.05)); k.block((0, 0.58, 0), (1.7, 1.15, 0.24), "stone wall"); k.decal((0.3, 0.6, 0.11), (0, 0, 1), 0.9, "crack:1", tint=0.8)
    for i in range(9):                                                       # ducks in a row, walking to the edge
        q = np.array([-14.6 - 0.30 * i, y, -5.2 - 0.06 * math.sin(i)]) if i < 6 else np.array([-16.35, y, -4.2 + 0.42 * (i - 6)]); s_ = 0.9 if i else 1.6
        k.P(mf.sphere(0.5, 6, 3).scale(0.15 * s_, 0.10 * s_, 0.12 * s_).move(*(q + [0, 0.05 * s_, 0])), (1.0, 0.82, 0.10)); k.P(mf.sphere(0.5, 5, 3).scale(0.085 * s_, 0.085 * s_, 0.085 * s_).move(*(q + [-0.05 * s_, 0.125 * s_, 0])), (1.0, 0.84, 0.14)); k.P(octa(q + [-0.105 * s_, 0.12 * s_, 0], 0.026 * s_, 0.014 * s_), (1.0, 0.42, 0.06))
    k.pendant((-14.8, y + 3.2, -5.2), y + 4.4, c, 5.0, 8.5, 0.26, "white"); k.decal((-15.6, y, -4.0), (0, 1, 0), 2.0, "damp", (0, 0, 1), tint=(0.42, 0.50, 0.66)); k.decal((-15.0, y + 2.1, -0.14), (0, 0, -1), 0.9, "eyemark", tint=rgb("#ff7ab8")); CARE.append((-19.2, y, -1.2))


def lost(k):
    k.on(TOP); lit("lost"); y = Y[3]; g = np.random.default_rng(131); c = "#7f9cff"; cols = [(0.90, 0.22, 0.18), (0.22, 0.52, 0.88), (0.95, 0.78, 0.22), (0.30, 0.68, 0.46), (0.88, 0.88, 0.84), (0.78, 0.30, 0.62)]
    spots = [(-18.6, 1.8), (-17.0, 2.6), (-15.2, 1.6), (-13.8, 2.8), (-18.8, 4.2), (-16.6, 5.0), (-14.6, 5.6), (-18.0, 6.9), (-16.2, 7.6), (-13.7, 7.9), (-18.9, 9.0), (-13.5, 9.9), (-17.4, 11.7), (-15.6, 12.0)]
    for i, (x, z) in enumerate(spots):                                       # instruments nobody dares to claim, on ropes at different heights
        h = g.uniform(2.35, 2.95); yw = g.uniform(0, 360); rl = 180 + g.uniform(-14, 14); kind = i % 5
        k.T("white", rod((x, y + 4.4, z), (x, y + h + 0.05, z), 0.010), (0.9, 0.8, 0.6)); k.quad("cloth", (x + 0.05, y + h + 0.28, z + 0.02), (math.sin(i), 0, math.cos(i)), 0.13, 0.20, tint=(0.95, 0.86, 0.62))
        with k.here(x, z, yaw=yw, y=y + h, roll=rl if kind in (0, 1, 3) else 0):
            if kind in (0, 3):
                with k.here(0, 0, up=-1.05 * 0 - 1.12, y=0):
                    k.guitar(cols[i % 6], "round" if i % 2 else "bolt", 0.62)
            elif kind == 1:
                with k.here(0, 0, y=-1.25):
                    k.guitar(cols[i % 6], "round", 0.80, 1.05, bass=True)
            elif kind == 2:                                                  # trumpet
                k.T("brass", mf.lathe([(0.19, 0.0), (0.09, 0.08), (0.035, 0.24), (0.022, 0.95)], 10).move(0, -1.0, 0)); k.T("brass", mf.torus(0.12, 0.022, 10, 4).rotate(x=90).scale(1, 1.8, 1).move(0.09, -0.42, 0)); [k.T("brass", rod((0.0, -0.40 + 0.07 * q, 0.02), (0, -0.40 + 0.07 * q, 0.14), 0.014)) for q in range(3)]
            else:
                k.drum(0.28, 0.24, cols[(i + 2) % 6], 0, -0.28, 0, rx=12)
    with k.here(-18.0, 3.4, yaw=60):                                         # a tuba with its own chair
        k.chair((0.8, 0.7, 0.9), (0.24, 0.28, 0.62)); k.T("brass", mf.lathe([(0.36, 0.0), (0.26, -0.10), (0.12, -0.45), (0.09, -0.80)], 12).rotate(z=-10).move(0.05, 1.62, 0.05)); k.T("brass", mf.torus(0.24, 0.075, 14, 6).rotate(x=90).scale(1, 1.35, 1).move(0, 0.80, 0.10)); k.T("brass", mf.torus(0.13, 0.04, 10, 5).rotate(x=90).move(0.02, 0.80, 0.20)); k.block((0, 0.7, 0.05), (0.6, 1.4, 0.55), "metal tuba")
    for x, z, yw, sh in ((-19.75, 8.2, 90, 1), (-14.8, 0.35, 0, 0)):
        with k.here(x, z, yaw=yw):
            for yy in (0.30, 1.05, 1.80):
                k.bx("wood", 2.2, 0.05, 0.55, 0, yy, 0.28, (0.62, 0.55, 0.72))
                for i in range(3):
                    if g.random() < 0.8:
                        k.boxed(g.uniform(0.45, 0.65), g.uniform(0.3, 0.55), 0.40, ("suit:0", "suit:1", "suit:3", "case")[int(g.integers(4))], -0.72 + 0.72 * i, yy + 0.05, 0.28, ry=g.uniform(-9, 9), tint=(0.9, 0.9, 1.1))
            for a in (-1.1, 1.1):
                k.bx("wood", 0.07, 2.4, 0.55, a, 0, 0.28, (0.62, 0.55, 0.72))
            k.block((0, 1.15, 0.28), (2.2, 2.3, 0.55), "wood rack")
    with k.here(-16.0, 4.2, yaw=12):                                         # the counter
        k.bx("wood", 2.6, 0.98, 0.62, 0, 0, 0, (0.66, 0.58, 0.78)); k.bx("wood", 2.76, 0.07, 0.80, 0, 0.98, 0, (0.85, 0.75, 1.0)); k.block((0, 0.52, 0), (2.7, 1.05, 0.75), "wood counter"); k.table_lamp(1.05, "#9fb4ff", 2.6, 6.0, -1.05, 0); goods(k, 0.4, 1.13, 0); k.T("brass", mf.lathe([(0.08, 0.0), (0.075, 0.05), (0.01, 0.07)], 9).move(-0.5, 1.05, 0.15))
    with k.here(-13.5, 6.6, yaw=258):
        k.boxed(1.3, 0.85, 0.7, "case", tint=(0.9, 0.9, 1.2)); k.boxed(1.0, 0.65, 0.6, "case:2", -0.08, 0.86, 0, ry=11, tint=(0.9, 0.9, 1.2)); k.block((0, 0.75, 0), (1.3, 1.5, 0.7), "wood case")
    with k.here(-18.9, 11.7, yaw=140):
        k.T("brass", mf.lathe([(0.20, 0.0), (0.24, 0.62), (0.26, 0.64)], 9), (0.8, 0.8, 1.0)); [k.T("black", rod((0.05 * math.cos(a), 0.2, 0.05 * math.sin(a)), (0.22 * math.cos(a), 1.15, 0.22 * math.sin(a)), 0.02), ((2.6, 0.8, 0.8), (0.8, 1.2, 2.6), (2.0, 1.8, 0.8))[i % 3]) for i, a in enumerate(np.arange(5) * 1.25)]
    for x, z, w in ((-16.2, 2.6, 10.0), (-17.6, 7.6, 9.5), (-14.6, 10.9, 8.5)):
        k.pendant((x, y + 3.55, z), y + 4.4, c, w, 9.0, 0.24, "brass", (0.8, 0.9, 1.2))
    k.night_window((-19.74, y + 2.2, 5.4), (1, 0, 0), 1.5, 2.0, "rain:2", (0.24, 0.24, 0.52), 2.4); k.night_window((-15.2, y + 2.2, 12.24), (0, 0, -1), 1.4, 1.9, "rain:1", (0.24, 0.24, 0.52), 2.0); CARE.append((-19.1, y, 0.9 + 0.3))


def party(k):
    k.on(TOP); lit("party"); y = Y[3]; g = np.random.default_rng(141); v = "#c08cff"
    with k.here(-4.4, 16.9, yaw=0):                                          # the tower of glasses: one more and it goes
        k.round_table(0.95, 0.80, (0.92, 0.88, 0.98)); gl = (0.98, 0.86, 0.50); hh = 0.215
        for r, n in enumerate((4, 3, 2, 1)):
            for i in range(n):
                for j in range(n):
                    x, z, yy = (i - (n - 1) / 2) * 0.235, (j - (n - 1) / 2) * 0.235, 0.81 + r * hh
                    if r > 0 or i in (0, n - 1) or j in (0, n - 1):
                        k.P(mf.lathe([(0.014, 0.0), (0.012, 0.09), (0.105, 0.20)], 5).move(x, yy, z), np.array(gl) * g.uniform(0.8, 1.2), mat="cloth"); k.glow(mf.disc(0.085, 5).move(x, yy + 0.175, z), "#ffd66a", 0.95)
        k.lamp((0, 2.2, 0.8), "#ffd28a", 5.0, 6.0); k.halo((0, 1.55, 0), 0.85, "#ffd28a", 0.22)
    bx, bz = -5.0, 15.0
    m = mf.sphere(0.62, 13, 8).flat(); q = np.repeat(g.random(m.nt), 3)[: m.nv]; m.C[:, :3] = np.stack([0.34 + 0.70 * q ** 3, 0.30 + 0.62 * q ** 3, 0.48 + 0.60 * q ** 3], 1); k.B("glow", m.move(bx, y + 3.30, bz)); k.T("steel", rod((bx, y + 3.9, bz), (bx, y + 4.4, bz), 0.02)); k.halo((bx, y + 3.3, bz), 1.5, "#d0b0ff", 0.20); k.lamp((bx, y + 2.4, bz), v, 9.0, 11.0)
    for i in range(54):                                                      # its light walks over everything
        a, e = g.uniform(0, 6.28), g.uniform(-1.0, 0.35); d = np.array([math.cos(a) * math.cos(e), math.sin(e), math.sin(a) * math.cos(e)]); o = np.array([bx, 3.30, bz]); ts = [((-12.25 if d[0] < 0 else -0.14) - o[0]) / d[0] if abs(d[0]) > 1e-3 else 99, ((19.74 if d[2] > 0 else 12.77) - o[2]) / d[2] if abs(d[2]) > 1e-3 else 99, (0.018 - 3.30) / d[1] if d[1] < -1e-3 else 99]; q = int(np.argmin(ts)); p = o + d * ts[q]
        if 0.0 < p[1] < 4.3 and math.hypot(p[0] + 7.5, p[2] - 15.0) > 1.4 and not (q == 1 and d[2] < 0 and (abs(p[0] + 8.75) < 1.4 or abs(p[0] + 3.75) < 1.4) and p[1] < 3.4):
            n = [(1 if d[0] < 0 else -1, 0, 0), (0, 0, -1 if d[2] > 0 else 1), (0, 1, 0)][q]; k.quad("glow", (p[0], y + p[1], p[2]), n, 0.13, 0.17, (0, 1, 0) if q < 2 else (0, 0, 1), tint=((0.95, 0.80, 1.0), (0.78, 0.55, 1.0), (1.0, 0.62, 0.86))[i % 3], spin=g.uniform(-20, 20))
    for i, x in enumerate((-10.6, -6.8, -3.0)):                              # the good view
        k.night_window((x, y + 2.15, 19.74), (0, 0, -1), 2.6, 2.7, "rain:%d" % i, (0.40, 0.16, 0.56) if i != 1 else None, 2.6, "brass")
    with k.here(-10.4, 17.7, yaw=140):                                       # the last record of the evening, again
        k.boxed(1.7, 0.95, 0.72, "case"); k.bx("black", 1.8, 0.07, 0.82, 0, 0.95, 0, (1.4, 1.2, 1.6)); [k.quad("props", (e * 0.52, 1.03, 0), (0, 1, 0), 0.56, 0.56, (0, 0, 1), k.cells_["record"]) for e in (-1, 1)]; k.bx("steel", 0.36, 0.05, 0.5, 0, 1.02, 0, (0.5, 0.5, 0.6)); [k.glow(octa((-0.1 + 0.1 * i, 1.085, 0.14), 0.02), ("#ff4a7a", "#ffd23a", "#4ae0c0")[i]) for i in range(3)]; k.block((0, 0.5, 0), (1.75, 1.02, 0.8), "wood turntable")
        with k.here(0.05, -0.62):
            k.bones("stand", "shades", hands=((-0.46, 1.08, 0.50), (0.24, 1.92, 0.10)), look=(8, -4), coat=(0.62, 0.20, 0.80))
    for x, z, yw in ((-11.9, 15.4, 100), (-0.75, 19.2, 200)):
        with k.here(x, z, yaw=yw):
            k.amp(1.05, 1.15, 0.5, head=x > 0)
    with k.here(-1.4, 13.9, yaw=250):
        k.sofa(1.9, (0.56, 0.20, 0.66)); k.bones("sit", "party", hands=((-0.45, 0.80, 0.30), (0.50, 1.40, 0.26)), look=(20, -10)); k.P(mf.lathe([(0.014, 0.0), (0.012, 0.09), (0.08, 0.18)], 6).move(0.50, 1.40, 0.30), (0.98, 0.86, 0.50), mat="cloth")
    with k.here(-10.7, 13.5, yaw=60):
        k.round_table(0.5, 0.76, (0.60, 0.30, 0.78)); goods(k, 0, 0.84, 0); k.bottle(0.3, 0.77, 0.1, (0.10, 0.30, 0.14), 0.34)
    with k.here(-2.6, 18.9, yaw=195):
        k.boxed(1.3, 1.05, 0.7, "case:2"); k.block((0, 0.53, 0), (1.3, 1.05, 0.7), "wood case"); goods(k, 0, 1.13, 0); k.T("steel", mf.lathe([(0.12, 0.0), (0.16, 0.26), (0.17, 0.27)], 9).move(0.42, 1.05, 0)); k.bottle(0.42, 1.20, 0, (0.10, 0.30, 0.14), 0.34)
    for i in range(16):
        x, z = g.uniform(-12, -0.4), g.uniform(12.9, 19.4); k.balloon((x, y + 4.08 - 0.15 * g.random(), z), ["#ff3f98", "#ffd23a", "#36d0c0", "#8a5aff", "#f4efe2"][i % 5], g.uniform(0.6, 1.5)) if math.hypot(x - bx, z - bz) > 1.2 else None
    for x, z in ((-9.6, 16.0), (-3.0, 15.0), (-6.4, 13.4)):
        k.decal((x, y, z), (0, 1, 0), 2.3, "confetti", (0, 0, 1), spin=x * 30)
    k.lamp((-10.4, y + 3.4, 15.6), "#ff6ad0", 4.0, 8.0); k.lamp((-1.6, y + 3.4, 16.2), "#8a5aff", 5.0, 8.0); k.lamp((1.2, y + 3.0, 16.2), v, 3.0, 6.0); CARE.append((-12.0 + 0.4, y, 19.2))


def tank(k):
    k.on(TOP); lit("tank"); y = Y[3]; g = np.random.default_rng(151); blue = "#3f7cff"; W_ = np.array((0.30, 0.55, 1.0))
    with k.here(11.7, 17.4, yaw=232):                                        # the roof tank: it held for ninety years
        R_, H = 1.62, 2.9; n = 22
        for i in range(n):
            a = i * 2 * math.pi / n; d = np.array([math.sin(a), 0, math.cos(a)]); t = np.array([d[2], 0, -d[0]]); near = min(a, 2 * math.pi - a)
            if near < 0.30:
                continue
            bent = 0.55 * max(0, 0.75 - near) / 0.45; p0 = d * R_ + [0, 0.55, 0]; p1 = d * (R_ + bent * 0.9) + t * (0.5 if a < math.pi else -0.5) * bent + [0, 0.55 + H - bent * 0.6, 0]; m = mf.box(0.47, float(np.linalg.norm(p1 - p0)), 0.07); M = np.eye(4); u = unit(p1 - p0); f = unit(d - u * (d @ u)); M[:3, 1] = u; M[:3, 2] = f; M[:3, 0] = np.cross(u, f); M[:3, 3] = p0; k.T("wood", m.transform(M), np.array((0.72, 0.70, 0.86)) * g.uniform(0.8, 1.2))
        for h in (0.80, 1.75, 2.75):
            pts = [(R_ * 1.03 * math.sin(a), h + 0.0, R_ * 1.03 * math.cos(a)) for a in np.linspace(0.42, 2 * math.pi - 0.42, 18)]; [k.T("black", mf.beam(a, b, 0.03, 0.09), (1.8, 1.4, 1.3)) for a, b in zip(pts[:-1], pts[1:])]
        k.T("wood", mf.cone(R_ * 1.12, 0.62, 16, True).move(0, 0.55 + H, 0), (0.55, 0.52, 0.70)); k.T("wood", mf.cylinder(R_, 0.10, 16).move(0, 0.47, 0), (0.6, 0.58, 0.72)); [k.T("wood", mf.box(0.22, 0.48, 0.22).move(1.1 * math.cos(a), 0, 1.1 * math.sin(a)), (0.6, 0.58, 0.72)) for a in np.arange(6) * 1.047]
        P_, I_, C_ = [], [], []                                              # the flood: a tongue of water out of the gap and over the floor
        prof = [(0.4, 1.95, 0.42), (1.35, 1.80, 0.50), (1.95, 1.35, 0.62), (2.35, 0.62, 0.80), (2.65, 0.12, 1.10), (3.3, 0.04, 1.55), (4.3, 0.03, 1.75)]
        for i, (z, h, w) in enumerate(prof):
            for j, e in enumerate((-1, -0.5, 0, 0.5, 1)):
                P_.append((e * w, h + (0.10 * (1 - abs(e)) if i < 4 else 0.0), z + 0.25 * (1 - abs(e)))); C_.append((*(W_ * (0.85 + 0.55 * ((i * 3 + j * 5) % 4) / 4)), [0.62, 0.70, 0.74, 0.66, 0.55, 0.40, 0.0][i] * (0.6 if abs(e) == 1 else 1)))
        for i in range(len(prof) - 1):
            for j in range(4):
                b = i * 5 + j; I_ += [(b, b + 1, b + 6), (b, b + 6, b + 5)]
        m = mf.Mesh(np.array(P_), np.array(I_), None, np.zeros((len(P_), 2))); m.C[:] = np.float32(np.array(C_)); k.beams.append(k._in(m)); k.P(mf.disc(R_ * 0.96, 16).move(0, 1.85, 0), (0.14, 0.30, 0.62), mat="glow")
        for i in range(16):
            k.P(octa((g.uniform(-1.1, 1.1), g.uniform(0.05, 0.5), g.uniform(2.2, 3.0)), g.uniform(0.03, 0.09)), (0.70, 0.85, 1.1), mat="glow")
        k.lamp((0, 1.6, 2.7), blue, 11.0, 9.0); k.lamp((0, 3.0, 0), "#6aa0ff", 4.0, 5.0); k.block((0, 1.9, 0), (2.5, 3.0, 2.5), "wood tank"); k.block((0, 1.9, 0), (3.0, 3.0, 1.6), "wood tank")
        with k.here(0.35, 3.55, yaw=30, up=0.06, pitch=-58):                 # the only guest who came for the swimming
            k.P(mf.torus(0.40, 0.12, 12, 5).rotate(x=20).move(0, 0.60, 0), (1.0, 0.36, 0.42)); k.bones("sit", "shades", hands=((-0.5, 0.75, 0.05), (0.5, 0.75, 0.05)), look=(0, 20), y=0.05)
    for z, r, h in ((13.6, 0.16, 4.0), (14.1, 0.10, 3.7), (19.3, 0.14, 3.9)):
        k.T("steel", mf.beam((2.75, y + h, z), (14.8, y + h, z), 2 * r, 2 * r), (0.7, 0.8, 1.1))
    for x, z in ((3.0, 19.2), (14.6, 19.3), (14.6, 14.6)):
        k.T("steel", mf.box(0.24, 4.35, 0.24).move(x, y, z), (0.7, 0.8, 1.1)); k.T("brass", mf.torus(0.18, 0.035, 9, 3).rotate(x=90).move(x, y + 1.3, z - 0.2), (1.2, 0.5, 0.5))
    with k.here(4.3, 13.7, yaw=15):
        k.bx("steel", 1.35, 0.95, 0.75, 0, 0, 0, (0.6, 0.68, 0.9)); k.card("gauges", (0, 0.48, 0.38), (0, 0, 1), 0.9, 0.85, tint=(0.9, 1.0, 1.3)); k.block((0, 0.48, 0), (1.35, 0.95, 0.75), "metal pump"); goods(k, 0, 1.03, 0)
    with k.here(5.0, 18.9, yaw=-12):
        k.bx("ply", 1.5, 1.15, 0.8, 0, 0, 0, (0.62, 0.62, 0.82)); [k.bx("ply", 1.56, 0.09, 0.86, 0, yy, 0, (0.5, 0.5, 0.7)) for yy in (0.06, 0.95)]; k.block((0, 0.58, 0), (1.5, 1.15, 0.8), "wood crate"); k.bx("ply", 0.9, 0.7, 0.7, 0.1, 1.16, 0, (0.55, 0.55, 0.76), ry=14)
    with k.here(6.6, 14.2, yaw=70):
        k.T("steel", mf.cylinder(0.55, 1.25, 12).rotate(z=90).move(0.62, 0.62, 0), (0.6, 0.7, 1.0)); k.block((0, 0.6, 0), (1.3, 1.2, 1.0), "metal boiler")
    for (x, z, r) in ((9.0, 15.0, 1.6), (5.6, 16.6, 1.1)):
        k.P(mf.disc(r, 14).scale(1.4, 1, 0.8).move(x, y + 0.012, z), (0.10, 0.16, 0.34), mat="wet")
    k.pendant((4.6, y + 3.0, 16.0), y + 4.4, "#7aa4ff", 10.0, 10.5, 0.26, "black"); k.pendant((13.4, y + 3.0, 14.6), y + 4.4, "#7aa4ff", 9.0, 10.0, 0.26, "black"); k.decal((3.0, y + 2.4, 18.0), (1, 0, 0), 2.0, "damp", tint=(0.4, 0.5, 0.7)); k.decal((9.4, y + 2.6, 19.72), (0, 0, -1), 2.4, "damp", tint=(0.4, 0.5, 0.7)); k.decal((6.0, y + 2.0, 12.64), (0, 0, 1), 1.0, "skull", tint=rgb("#8ab0ff")); CARE.append((3.4, y, 19.0 - 0.4))


def ghost(k):
    k.on(TOP); lit("ghost"); y = Y[3]; warm = "#ffcf8a"
    with k.here(17.6, 8.2, yaw=270):                                         # every other room was wrecked. Nobody touched this one.
        k.bed(1.9, 2.2, (0.94, 0.90, 0.80), head=1.65); k.rug(3.4, 3.2, z=0.6, tint=(1.1, 1.0, 0.9)); k.pillow(0, 0.70, -0.60, 0, 0.42, 0.30, (0.78, 0.22, 0.24), rx=-20)
        for e in (-1, 1):
            with k.here(e * 1.45, -0.95):
                k.nightstand((1.1, 1.0, 0.9), None); k.candle((0, 0.64, 0), 0.20, "#ffbf6a", 2.6); k.candle((0.12, 0.64, 0.06), 0.12, "#ffbf6a")
        k.picture_frame((0, 2.75, -1.95 + 0.0), (0, 0, 1), 1.0, 1.05, "bones"); k.lamp((0, 3.4, -0.9), warm, 3.0, 4.5, (0, 2.6, -1.95), 60)
    with k.here(14.0, 10.6, yaw=140):                                        # and somebody keeps it that way
        a = np.linspace(0, 2 * math.pi, 19)[:-1]; rows = [(0.0, 1.86), (0.13, 1.82), (0.20, 1.70), (0.22, 1.52), (0.30, 1.30), (0.36, 0.95), (0.46, 0.55)]; P_ = [(0, 1.88, 0)]; C_ = [(1.0, 1.0, 1.05)]
        for r, h in rows[1:]:
            for i, t in enumerate(a):
                w = r * (1 + 0.16 * math.sin(3 * t) * (h < 1.4) + 0.10 * (i % 2) * (h < 1.4)); P_.append((w * math.sin(t), h + (0.10 * math.sin(4 * t) if h < 0.6 else 0), w * math.cos(t) * 0.9)); C_.append(np.array((0.86, 0.92, 1.06)) * (1.10 if i % 2 else 0.84))
        n = len(a); I_ = [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)] + [t for q in range(len(rows) - 2) for i in range(n) for t in ((1 + q * n + i, 1 + (q + 1) * n + i, 1 + (q + 1) * n + (i + 1) % n), (1 + q * n + i, 1 + (q + 1) * n + (i + 1) % n, 1 + q * n + (i + 1) % n))]
        m = mf.Mesh(np.array(P_), np.array(I_), None, np.zeros((len(P_), 2))); m.C[:, :3] = np.array(C_); k.B("cloth", m); [k.P(octa((e * 0.075, 1.66, 0.185), 0.040, 0.055), (0.03, 0.03, 0.06)) for e in (-1, 1)]; k.P(octa((0, 1.53, 0.205), 0.03, 0.04), (0.03, 0.03, 0.06))
        for e in (-1, 1):
            k.B("cloth", mf.lathe([(0.10, 0.0), (0.06, 0.34), (0.01, 0.42)], 6).rotate(x=74, y=e * 24).move(e * 0.24, 1.22, 0.10), (0.92, 0.98, 1.10))
        k.T("wood", rod((0.40, 1.24, 0.46), (0.52, 1.72, 0.62), 0.014)); [k.P(octa((0.52 + 0.05 * math.cos(q), 1.78, 0.62 + 0.05 * math.sin(q)), 0.07, 0.10), (0.92, 0.55, 0.20)) for q in range(4)]; k.lamp((0, 1.3, 0.8), "#cfe0ff", 3.0, 5.0); k.halo((0, 1.2, 0), 1.2, "#cfe0ff", 0.14)
    with k.here(13.35, 4.2, yaw=90):
        k.dresser(1.5, 0.92, 0.52, 3, (1.15, 1.0, 0.9)); k.quad("plain", (0, 1.75, -0.22), (0, 0, 1), 0.9, 1.2, tint=(0.52, 0.48, 0.44)); [k.bx("brass", 0.06, 1.28, 0.05, e * 0.48, 1.11, -0.21) for e in (-1, 1)]; k.bx("brass", 1.02, 0.07, 0.05, 0, 2.36, -0.21); goods(k, 0, 1.0, 0.05); k.candle((-0.58, 0.92, 0.08), 0.18, "#ffbf6a", 1.8)
    with k.here(19.35, 11.75, yaw=225):
        k.wardrobe(1.3, 2.2, 0.6, "door", (1.1, 1.0, 0.9))
    with k.here(15.6, 11.55, yaw=180):
        k.sofa(1.7, (0.58, 0.18, 0.20))
    with k.here(19.62, 5.35, yaw=270):
        k.shelf(1.5, 2.1, 0.34, cell="books", tint=(1.1, 1.0, 0.9))
    with k.here(15.3, 5.1, yaw=20):
        k.round_table(0.5, 0.76, (0.94, 0.90, 0.80)); k.candle((0, 0.77, 0), 0.22, "#ffbf6a", 2.4); [k.P(mf.cylinder(0.13, 0.02, 9).move(e * 0.28, 0.77, 0), (0.95, 0.95, 0.92)) for e in (-1, 1)]
    for a in (110, 290):
        with k.here(15.3 + 0.82 * math.sin(math.radians(a)), 5.1 + 0.82 * math.cos(math.radians(a)), yaw=a + 180):
            k.chair((1.1, 1.0, 0.9), (0.58, 0.18, 0.20))
    k.chandelier((16.0, y + 3.2, 7.4), y + 4.4, 0.6, 6, warm, 8.0, 10.0); k.sconce((12.78, y + 2.3, 8.6), (1, 0, 0), warm, 2.4, 6.0); k.picture_frame((12.79, y + 2.35, 10.9), (1, 0, 0), 0.85, 0.9, "cat"); CARE.append((13.2, y, 7.9))


def tv(k):
    k.on(TOP); lit("tv"); y = Y[3]; g = np.random.default_rng(161); shows = ("static:0", "eyeshow", "static:1", "moonshow", "static:0", "bars", "eyeshow", "static:1", "heartshow", "cook"); q = 0
    for r, (n, w) in enumerate(((8, 0.95), (9, 0.84), (8, 0.92), (6, 0.80))):       # everything is on, nothing is on
        h0 = [0.0, 0.80, 1.51, 2.28][r]
        for i in range(n):
            z = -8.0 + (i + 0.5 + 0.12 * (r % 2)) * (7.7 / n)
            with k.here(19.42 - 0.03 * r, z, yaw=270 + g.uniform(-7, 7), up=h0):
                k.tv(w * g.uniform(0.92, 1.0), shows[q % 10] if g.random() < 0.88 else None, 0, antenna=r == 3 or g.random() < 0.15, depth=0.55); q += 1
        s.box_collider((19.45, y + h0 + 0.39, -4.1), (0.65, 0.78, 7.8), name="glass televisions")
    for z, c, w in ((-6.2, STORM, 6.5), (-3.2, "#b8a8ff", 6.5), (-0.4, STORM, 6.5)):
        k.lamp((18.3, y + 1.6, z), c, w, 9.5)
    with k.here(15.4, -3.2, yaw=88):                                         # the armchair has the shape of its owner
        k.sofa(1.15, (0.36, 0.34, 0.52), seats=1); k.bones("sit", None, hands=((-0.44, 0.76, 0.34), (0.42, 0.92, 0.50)), look=(0, -4), eyes="#dfe8ff"); k.T("black", mf.box(0.06, 0.03, 0.18).move(0.42, 0.95, 0.56), (1.6, 1.6, 1.9)); k.boxed(0.42, 0.04, 0.42, "pizza", 0.9, 0.02, 0.4, ry=20)
        for i in range(6):
            k.bottle(-0.95 + 0.12 * (i % 3), 0, 0.2 + 0.15 * (i // 3), (0.40, 0.22, 0.08))
    for i, (x, z, yw, n) in enumerate(((13.3, -7.9, 60, 3), (13.1, 0.9, 110, 2), (16.4, 1.6, 190, 2))):       # more of them, waiting for a place in the wall
        with k.here(x, z, yaw=yw):
            for r in range(n):
                with k.here(0.04 * (-1) ** r, 0, yaw=8 * (-1) ** r, up=0.80 * r):
                    k.tv(0.98 - 0.08 * r, shows[(i * 3 + r) % 10] if (i + r) % 3 else None, 1.6 if r == 0 else 0, antenna=r == n - 1)
            k.block((0, 0.40 * n, 0), (0.95, 0.80 * n, 0.68), "glass televisions")
    with k.here(15.2, -7.3, yaw=-15):
        k.dresser(1.4, 0.88, 0.6, 2, (0.62, 0.60, 0.80)); goods(k, 0, 0.96, 0)
    for z in np.linspace(-6.4, 0.2, 7):                                      # one socket for all of them
        p = np.array([18.9, y + 0.03, z]); e = np.array([16.6, y + 0.03, -5.9]); m = (p + e) / 2 + [g.uniform(-0.3, 0.3), 0, g.uniform(-0.5, 0.5)]; k.T("black", rod(p, m, 0.015), (1.4, 1.4, 1.8)); k.T("black", rod(m, e, 0.015), (1.4, 1.4, 1.8))
    k.bx("white", 0.16, 0.09, 0.42, 16.6, y, -5.9); k.pendant((14.6, y + 3.1, -5.2), y + 4.4, "#c8d4ff", 3.6, 8.0, 0.24, "white", (0.8, 0.85, 1.1)); k.pendant((14.8, y + 3.1, -0.2), y + 4.4, "#c8d4ff", 3.6, 8.0, 0.24, "white", (0.8, 0.85, 1.1)); k.decal((12.78, y + 2.2, -4.4), (1, 0, 0), 1.0, "eyemark", tint=(0.75, 0.82, 1.0)); CARE.append((13.3, y, -9.0))


def paper(k):
    k.on(TOP); lit("paper"); y = Y[3]; g = np.random.default_rng(171); base = np.array((0.80, 0.70, 0.96)); ink = np.array((0.62, 0.42, 0.72))

    def peel(p, n, w, h, out, seed):
        """A strip of wallpaper that lets go at the top and rolls over on itself."""
        p, n = np.asarray(p, float), np.asarray(n, float); s_ = np.cross([0, 1.0, 0], n); P_, C_, I_ = [], [], []; rows = 7; cols = 5
        for j in range(rows):
            t = j / (rows - 1); bend = max(0.0, (0.75 - t)) / 0.75; off = out * bend ** 1.6; drop = h * (1 - t) if bend < 0.45 else h * (1 - t) - 0.9 * h * (bend - 0.45) ** 1.5
            for i in range(cols):
                e = i / (cols - 1) - 0.5; P_.append(p + s_ * e * w * (1 - 0.12 * bend * math.sin(seed)) + n * (0.03 + off + 0.05 * bend * math.sin(i * 1.9 + seed)) + [0, drop, 0]); back = bend > 0.45; C_.append((base if i % 2 == 0 else ink) * (0.65 + 0.55 * t) if not back else np.array((0.92, 0.86, 0.80)) * (0.75 + 0.25 * bend))
        for j in range(rows - 1):
            for i in range(cols - 1):
                b = j * cols + i; I_ += [(b, b + 1, b + cols + 1), (b, b + cols + 1, b + cols)]
        m = mf.Mesh(np.array(P_), np.array(I_), None, np.zeros((len(P_), 2))); m.C[:, :3] = np.array(C_); k.B("cloth", m)
    for i, (z, w, h, o) in enumerate(((-4.2, 0.9, 3.9, 0.9), (-2.9, 0.8, 3.2, 0.6), (4.0, 1.0, 4.0, 0.8), (5.2, 0.8, 3.4, 1.0), (6.5, 0.9, 3.8, 0.6))):
        peel((7.64, y, z), (1, 0, 0), w, h, o, i)
    for i, (z, w, h, o) in enumerate(((-3.6, 0.9, 3.8, 0.7), (0.4, 0.8, 3.6, 0.9), (1.5, 0.9, 4.0, 0.6), (2.7, 0.8, 3.3, 0.8), (4.3, 0.9, 3.9, 0.9))):
        peel((12.36, y, z), (-1, 0, 0), w, h, o, i + 9)
    for x, z, a in ((9.0, 4.6, 10), (11.1, 2.6, -15), (9.1, -2.6, 20), (11.0, -3.2, 5), (9.6, 6.4, -30), (10.9, 5.0, 12)):       # and from the ceiling, above your head
        k.drape((x, y + 4.38, z), (math.cos(math.radians(a)), 0, math.sin(math.radians(a))), (math.sin(math.radians(a)), 0, -math.cos(math.radians(a))), 0.85, g.uniform(1.3, 1.75), base * g.uniform(0.75, 1.0), 2, ragged_=0.25)
    for (x, z, n, yy, w) in ((12.36, -2.2, (-1, 0, 0), 2.0, 0.9), (7.64, 5.9, (1, 0, 0), 2.1, 1.0), (12.36, 3.5, (-1, 0, 0), 1.7, 0.7), (7.64, -3.6, (1, 0, 0), 2.2, 0.8)):       # what was under it
        k.decal((x, y + yy, z), n, w, "eyemark", tint=(0.30, 0.10, 0.36))
    for z in (-3.0, 3.2):
        k.pendant((10.0, y + 3.25, z), y + 4.4, "#c78aff", 5.5, 8.5, 0.24, "brass")
    with k.here(8.3, 6.6, yaw=100):
        k.dresser(1.1, 0.85, 0.45, 2, (0.8, 0.7, 0.95), open_=(1,)); goods(k, 0, 0.93, 0)
    with k.here(11.8, -4.0, yaw=265):
        k.boxed(1.1, 1.1, 0.5, "case", tint=(0.9, 0.8, 1.1)); k.block((0, 0.55, 0), (1.1, 1.1, 0.5), "wood case")


ROOMS = [ring_club, ring_lobby, ring_second, ring_top, bar, toilets, stage, kegs, boiler, laundry, wings, alley, reception, luggage, freezer, kitchen, breakfast, aquarium, terrace, tub, shower, black, upside, fort, camp, pink, amps, balconies, bath, lost, party, tank, ghost, tv, paper]


# =============================================================================================== markers
TEAMS = {1: ("reception", "luggage"), 2: ("pink", "amps"), 3: ("boiler", "laundry"), 4: ("lost", "bath")}      # each team owns a corner of its own floor


def gameplay(k):
    s.bounds(-21.5, -16.5, 21.5, 21.5); s.map_bounds = ((-45.0, -12.0, -40.0), (45.0, 24.0, 45.0)); s.kill_floor(-12.0); s.camera_far(400)
    s.warmup((-1.25, 0.05, -7.5), 0.0); bvh = k.bvh
    k.jump_pad((LIFT[0], -5.0, LIFT[1]), (0, 14.35, 0), "lift shaft: club to second floor", 0.8)
    k.jump_pad((7.5, -5.0, 17.5), (0.55, 11.9, -0.75), "burst keg: cellar to kitchen", 0.8)
    rooms = [q.key for q in k.spaces.values() if q.kind in ("room", "hall")]; free = k.pick_starts(rooms + ["ring0", "ring1", "ring2", "ring3"], 24, bvh, apart=5.0); print("  starts: %d for everyone, floors %s" % (len(free), [sum(p[1] == v for p in free) for v in Y]))
    for p in free:
        s.spawn((p[0], p[1] + 0.05, p[2]), p[3])
    done = []
    for t, keys in TEAMS.items():
        got = k.pick_starts(keys, 8, bvh, apart=1.7, hidden=False, avoid=done); done += got; print("  starts: team %d has %d in %s" % (t, len(got), ", ".join(keys)))
        for p in got:
            s.team_spawn(t, (p[0], p[1] + 0.05, p[2]), p[3])
    for p in LOOT:
        s.loot(p)
    seen = []                                                                # health: three or four on every floor, far from each other
    for v in Y:
        pts = [q for q in CARE if abs(q[1] - v) < 0.6]; got = pts[:1]
        while len(got) < min(3, len(pts)):
            got.append(max((q for q in pts if q not in got), key=lambda q: min(math.dist(q, w) for w in got)))
        seen += got
    for p in k.clear_points(seen, bvh):
        k.heal_pad((p[0], p[1] + 0.02, p[2]))
    m = k.mat["trim"]; g = k.mat["glow"]
    s.scoreboard((0.0, 15.35, 7.32), 180.0, 5.6, height=1.15, mat=m, trim=g); s.scoreboard((0.0, 15.35, -4.82), 0.0, 5.6, height=1.15, mat=m, trim=g); s.scoreboard((12.18, -1.75, -3.9), 270.0, 2.5, height=1.0, mat=m, trim=g)
    s.host_preset("ROOM SERVICE", mode="respawn", teams=2, max_players=10, damage=2.75, time_limit=480, score_limit=40, respawn_delay=2.0, loadout="custom", start_items="m1014+1911+banana", items_off=["awp", "spr", "mg338", "smaw"], jetpack=False, vehicles=False, tanks=False, helicopters=False)


VIEWS = [("00-lobby-entrance", LOBBY, (0, -9.4), (0, 4), 1.65, 3.4), ("01-hall-from-the-top", TOP, (-9.0, -7.2), (2, 4), 1.65, -4.5), ("02-club", CLUB, (-9.6, -8.6), (3, 4), 1.65, 1.9), ("03-second-gallery", SECOND, (-10.4, -8.8), (4, 3), 1.65, 1.2), ("04-lobby-back", LOBBY, (9.6, 11.2), (-3.5, -2), 1.65, 2.4), ("05-club-stage", CLUB, (4.6, 6.4), (-2.2, 17), 1.65, 1.5), ("06-top-gallery", TOP, (10.6, 11.6), (-6, 0), 1.65, 0.6), ("07-piano-from-above", SECOND, (-5.6, 9.2), (0.8, 0), 1.65, 0.0), ("08-club-looking-up", CLUB, (-3.0, -8.0), (0.5, 2), 1.65, 8.0),
         ("09-three-floors", SECOND, (-4.6, 6.6), (1.5, -1.5), 1.75, -0.2),
         ("10-bar", CLUB, (-13.3, -0.6), (-18.5, -6.0), 1.65, 1.2), ("11-toilets", CLUB, (-13.4, 5.8), (-18.5, 9.8), 1.65, 1.0), ("12-stage", CLUB, (-6.8, 13.4), (1.0, 18.5), 1.65, 1.4), ("13-kegs", CLUB, (6.2, 15.4), (15.5, 17.8), 1.65, 0.9), ("14-boiler", CLUB, (13.5, 1.6), (17.8, 8.5), 1.65, 1.3), ("15-laundry", CLUB, (13.5, -1.2), (18.4, -6.8), 1.65, 1.2), ("16-stage-door", CLUB, (-8.3, 13.2), (-11.6, 16.6), 1.65, 1.4), ("17-alley", CLUB, (-15.5, -12.3), (5.0, -12.6), 1.65, 2.6),
         ("20-reception", LOBBY, (-13.6, -0.2), (-18.6, -5.6), 1.65, 1.4), ("21-luggage", LOBBY, (-18.7, 3.6), (-15.0, 10.4), 1.65, 1.3), ("22-freezer", LOBBY, (4.1, 13.3), (-1.0, 18.5), 1.65, 1.2), ("23-kitchen", LOBBY, (6.2, 15.2), (14.0, 17.0), 1.65, 1.3), ("24-breakfast", LOBBY, (13.4, 1.2), (18.0, 9.5), 1.65, 1.2), ("25-aquarium", LOBBY, (13.3, -7.3), (17.6, -1.4), 1.65, 1.5), ("26-phones", LOBBY, (-6.4, 11.4), (-11.0, 14.4), 1.65, 1.5), ("27-terrace", LOBBY, (-9.0, -11.4), (4.0, -30.0), 1.65, 5.0),
         ("30-tub", SECOND, (-13.5, -3.6), (-18.4, -5.4), 1.65, 1.2), ("31-shower", SECOND, (-13.4, 1.0), (-18.2, 5.6), 1.65, 1.2), ("32-black", SECOND, (-13.6, 10.4), (-17.5, 15.5), 1.65, 1.2), ("33-upside", SECOND, (-11.6, 13.4), (-5.0, 18.0), 1.65, 2.4), ("34-fort", SECOND, (-1.4, 13.6), (7.5, 17.6), 1.65, 1.2), ("35-camp", SECOND, (11.2, 18.9), (17.0, 14.4), 1.65, 1.2), ("36-pink", SECOND, (13.5, 11.4), (18.5, 6.0), 1.65, 1.2), ("37-amps", SECOND, (15.6, 1.6), (17.2, -6.0), 1.65, 1.2), ("38-balcony", SECOND, (-15.5, -11.2), (10.0, -12.4), 1.65, 1.6),
         ("40-bath", TOP, (-13.4, -8.9), (-18.4, -4.4), 1.65, 0.8), ("41-lost", TOP, (-13.4, 1.2), (-17.8, 8.0), 1.65, 1.8), ("42-party", TOP, (-11.4, 13.4), (-3.6, 18.0), 1.65, 1.6), ("43-tank", TOP, (7.2, 13.2), (10.6, 16.6), 1.65, 1.3), ("44-room-13", TOP, (19.3, 3.3), (14.8, 9.6), 1.65, 1.2), ("45-televisions", TOP, (13.6, -5.6), (19.4, -2.0), 1.65, 1.5), ("46-paper", TOP, (10.0, -4.4), (10.0, 6.0), 1.65, 1.8)]


def shots(k):
    return [rk.shot(n, (p[0], Y[L] + h, p[1]), (q[0], Y[L] + v, q[1])) for n, L, p, q, h, v in VIEWS]


def set_sky(path):
    """Rain clouds with the moon behind them; the clouds are thin around it, so the hole in the roof always has something to show."""
    from PIL import Image
    W, H = 1024, 512; el = (0.5 - (np.arange(H) + 0.5) / H)[:, None] * np.ones((1, W)) * math.pi; az = ((np.arange(W) + 0.5) / W * 2 * math.pi)[None, :] * np.ones((H, 1))
    d = np.stack([np.cos(el) * np.sin(az), np.sin(el), np.cos(el) * np.cos(az)], 2); up = np.maximum(d[..., 1], 0.0); q = d[..., [0, 2]] / (up + 0.22)[..., None]; g = np.random.default_rng(77)
    lat = [g.random((64, 64)) for _ in range(6)]

    def noise(p, n):
        i = np.floor(p).astype(int); f = p - i; f = f * f * (3 - 2 * f); a = lat[n]; at = lambda u, v: a[(i[..., 0] + u) % 64, (i[..., 1] + v) % 64]
        return (at(0, 0) * (1 - f[..., 0]) + at(1, 0) * f[..., 0]) * (1 - f[..., 1]) + (at(0, 1) * (1 - f[..., 0]) + at(1, 1) * f[..., 0]) * f[..., 1]

    warp = np.stack([noise(q * 1.3 + 9, 0), noise(q * 1.3 + 31, 1)], 2) - 0.5; c = sum(noise((q + 0.7 * warp) * 1.6 * 2 ** o + 7 * o, o) * 0.5 ** (o + 1) for o in range(6)); c = np.clip((c - 0.34) / 0.34, 0, 1); c = c * c * (3 - 2 * c)
    m = np.array(unit((0.30, 0.86, 0.42))); a = np.arccos(np.clip(d @ m, -1, 1)); near, wide = np.exp(-(a / 0.16) ** 2), np.exp(-a / 0.50); thin = 1 - 0.75 * near; dens = c * thin
    night, cloud, silver = np.array([0.030, 0.040, 0.085]), np.array([0.085, 0.105, 0.175]), np.array([0.62, 0.74, 0.98])
    img = night * (1 - dens[..., None]) + (cloud * (0.55 + 0.75 * c[..., None]) + silver * (0.55 * wide * (1 - 0.45 * c))[..., None]) * dens[..., None] + silver * (0.30 * near + 0.10 * wide)[..., None]
    edge = np.clip(1 - np.abs(a - 0.055) / 0.004, 0, 1); disc = np.clip((0.055 - a) / 0.004, 0, 1); face = 0.86 + 0.14 * noise(q * 40, 2); img = img * (1 - disc[..., None] * (1 - 0.35 * dens[..., None])) + np.array([0.96, 0.95, 0.86]) * (disc * face * (1 - 0.35 * dens))[..., None]
    glow = np.exp(-np.abs(el) * 7)[..., None]; img = img + glow * np.array([0.13, 0.09, 0.15]); low = np.clip(-el / 0.05 + 0.5, 0, 1)[..., None]; img = img * (1 - low) + np.array([0.05, 0.05, 0.09]) * low
    Image.fromarray((np.clip(img + g.uniform(-0.004, 0.004, img.shape), 0, 1) * 255).astype(np.uint8)).save(path, quality=95)


def environment(k):
    s.env.sky(mode="panorama", panorama=k.sky_file, sunGlow=0.0, energy=1.0, yaw=0.0, zenith=(0.05, 0.06, 0.12), horizon=(0.12, 0.14, 0.24), nadir=(0.05, 0.05, 0.09), clouds=0.0)
    s.env.sun(azimuth=200.0, elevation=55.0, color=(0.8, 0.88, 1.0), intensity=0.0, shadows=False, shadowStrength=0.0)
    s.env.ambient(sky=k.amb["sky"], equator=k.amb["equator"], ground=k.amb["ground"], intensity=1.0); s.env.fog(density=0.0, color=(0.1, 0.11, 0.16), enabled=False); s.env.reflections(0.6); s.env.data["reflections"]["probe"] = [0.0, 2.2, -7.0]; s.env.light_pool(max=6, distance=30)
    k.sky_radiance = lambda d: np.array([0.30, 0.40, 0.66]) * np.clip(0.35 + 0.65 * d[:, 1:2], 0.0, 1.0)


if __name__ == "__main__":
    materials(K); environment(K)
    rk.run(K, plan, assemble, gameplay, shots, set_sky)

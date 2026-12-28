#!/usr/bin/env python3
"""THE GREEN ROOM (forge:green-room) - Warp Speed 0.4.0 arena: what is behind every stage in the world, stacked.

    tools/speed-maps/coat_run.sh python3 tools/speed-maps/build_green_room.py [flags]      flags: see roomkit.run(); --plan needs no lock
x = east, y = up, z = north. A doll house of dressing rooms (north) stands opposite the crew's side (south); between them the open well.
In the well a plywood moon rises and sets on the match clock: lid of the trapdoor (west, y 0), bridge of the top floor (middle, y 15),
bridge of the second floor (east, y 5). The game moves it (SpeedMoon.cs, block "moonMotion" in gameplay.json); the map only leaves its way free.
Walls, checks, light and pictures: roomkit.py. Inked things: speed-pit/pitkit_props.py. Pictures and surfaces: green_room_art.py."""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "speed-pit"))
import roomkit as rk  # noqa: E402
from roomkit import mf, rgb, unit, rod, octa, colored  # noqa: E402,F401
from pitkit_props import Things  # noqa: E402
import green_room_art as art  # noqa: E402
import green_room_giants as giants
import green_room_rooms as front  # noqa: E402

V040 = os.path.expanduser("~/ashfall/campaign/speed/v040/arena")


class House(Things, rk.Kit):
    """roomkit's building with THE PIT's inked things in it."""
    def __init__(self, *a, **kw):
        super().__init__(*a, **kw); self.frames = art.paint.Frames(); self.sheet_of = {}; self.plain_v = True; self.cur = None

    def T(self, name, mesh, tint=(1, 1, 1), collide=None, scale=1.0):
        c = rgb(tint) if isinstance(tint, str) else rgb(art.STUFF[name][0]) * np.asarray(tint, float); self.inked(mesh, c, art.STUFF[name][1], collide)

    def P(self, mesh, tint, collide=None, mat="plain"):
        self.inked(mesh, rgb(tint), "plain", collide) if mat in ("trim", "plain") else self.B(mat, mesh, tint, collide)

    def inked(self, mesh, color, style="plain", collide=None):
        if mesh is None or mesh.nt == 0:
            return
        R, k = np.eye(3), 1.0
        if self.M is not None:
            k = float(np.linalg.norm(self.M[:3, 0])); R = self.M[:3, :3] / k
        flat = False
        if mesh.nt == 12 and mesh.nv == 24 and len((mesh.tags or {}).get("obbs") or ()) == 1:
            h = np.sort(np.asarray(mesh.tags["obbs"][0][2], float) * 2 * k); flat = h[1] < 0.085
        if flat:
            mesh = rk.slim(mesh, 0.19); mesh.UV = np.float32(self.frames.skin.uv(("flat",), np.full(mesh.nv, 0.5), np.full(mesh.nv, 0.5)))
        else:
            mesh = self.frames.skinned(mesh, style, R, k)
        mesh.C[:, :3] = np.float32(np.asarray(color) * 1.16); self.bins.setdefault(("trim", collide, self.group), []).append(self._in(mesh))

    def _skin(self, mesh, look, r, collide=None, solid=None):
        """A big piece with a room surface (blocks, ramps, pillars)."""
        if look[1] is not None:
            colored(mesh, rgb(look[1]))
        self.bins.setdefault((look[0], None, self.group), []).append(mesh)


K = House("green-room", "THE GREEN ROOM", __file__, creator="WARP SPEED", evidence=V040, grid=(-17.5, -12.5, 14, 11))
s = K.s
PIT, STAGE, SECOND, THIRD, TOP = 0, 1, 2, 3, 4
Y = (-5.0, 0.0, 5.0, 10.0, 15.0)

# the moon: where its deck stands (x, y of the deck; z is always 0). roomkit never sees it, MOON_BOX is what stays free
MOON = dict(west=(-7.5, 0.0), top=(0.0, 15.0), east=(7.5, 5.0), half=3.55, thick=2.15, below=2.45, above=1.75, ride=11.0, rest=29.0, turn_west=(3.2, 12.2), turn_east=(6.4, 12.2))
HOLE = (-7.5, 0.0, 3.95, 2.75)                                              # the trapdoor in the stage: middle, half sizes


# =============================================================================================== the plan
def plan(k):
    sp = k.space; k.floor_names = {0: "THE PIT", 1: "THE STAGE", 2: "SECOND FLOOR", 3: "THIRD FLOOR", 4: "TOP FLOOR"}; L = art.LOOK
    room = lambda key, title, hero, **kw: sp(key, title, hero=hero, light=L[key][0], wall=L[key][1], floor=L[key][2], ceil=L[key][3], **kw)     # noqa: E731
    # the anchor: the well through all five floors, with the boards the moon docks at
    room("well", "THE WELL", "the moon", kind="anchor", node="hall")
    room("orch", "ORCHESTRA PIT", "the moon", kind="anchor", node="hall")
    room("stage", "THE STAGE", "the moon", kind="anchor", node="hall")
    room("rail", "COSTUME STAIRS", "", kind="hall"); room("shaft", "FREIGHT SHAFT", "", kind="hall"); room("crawl", "THE CRAWL", "", kind="hall")
    room("traps", "TRAP ROOM", "springs of forty trapdoors"); room("boiler", "BOILER", "a boiler that sings bass"); room("graves", "INSTRUMENT GRAVE", "tubas growing out of the floor"); room("prompt", "PROMPTER", "the giant ear")
    room("mail", "FAN MAIL", "an avalanche of letters"); room("green", "THE GREEN ROOM", "the sofa with teeth"); room("hair", "HAIR", "a wig as big as a car")
    room("food", "CATERING", "a cake that looks back"); room("rain", "RAIN MACHINE", "the cloud on a crank")
    room("robes", "WARDROBE", "coats that stand by themselves"); room("mirror", "MIRROR HALL", "a hundred bulbs"); room("faces", "FACES", "a wall of spare faces"); room("props", "PROP STORE", "a shark with a price tag")
    room("walk", "RAIN CATWALK", "", kind="nook", node="rain")
    room("diva", "THE DIVA", "a bathtub of roses"); room("quick", "QUICK CHANGE", "a curtain that spins"); room("under", "UNDERSTUDY", "a bed under a spotlight"); room("paintshop", "PAINT SHOP", "the burst barrel"); room("thunder", "THUNDER ROOM", "the thunder sheet")
    room("star", "THE STAR", "a star that fell through the roof"); room("pulleys", "PULLEYS", "sandbags with faces"); room("planets", "SPARE PLANETS", "Saturn, half price"); room("pigeons", "PIGEON LOFT", "the pigeon that runs the place")
    k.skin = dict(rim=("planks", "#c98a4a"), fascia=("fascia", "#ffffff"), reveal=("planks", "#e8c890")); k.open_top = ()

    #                 r0                r1                r2                r3                r4                r5                r6                r7                r8                r9                r10
    k.level(Y[0], ["##############", "TTTTTTTKKKKKKK", "TTTTTTTKKKKKKK", "TTTTTTTKKKKKKK", "wwooooooooooee", "wwooooooooooee", "wwooooooooooee", "wwooooooooooee", "GGGGGGGGBBBBBB", "GGGGGGGGBBBBBB", "##############"],
            dict(T="traps", K="boiler", w="rail", e="shaft", o="orch", G="graves", B="prompt"))
    k.level(Y[1], ["####GGGGGG####", "FFFFGGGGGGHHHH", "FFFFGGGGGGHHHH", "FFFFGGGGGGHHHH", "wwssssssssssee", "wwssssssssssee", "wwssssssssssee", "wwssssssssssee", "CCCCCCCRRRRRRR", "CCCCCCCRRRRRRR", "CCCCCCCRRRRRRR"],
            dict(F="mail", G="green", H="hair", w="rail", e="shaft", s="stage", C="food", R="rain"))
    k.level(Y[2], ["##cccccccccc##", "DDDDMMMMMMAAAA", "DDDDMMMMMMAAAA", "DDDDMMMMMMAAAA", "wwooooooooooee", "wwooooooooooee", "wwooooooooooee", "wwooooooooooee", "PPPPPPPrrrrrrr", "PPPPPPPRRRRRrr", "PPPPPPPRRRRRrr"],
            dict(c="crawl", D="robes", M="mirror", A="faces", w="rail", e="shaft", o="well", P="props", R="rain", r="walk"))
    k.level(Y[3], ["#####QQQQ#####", "VVVVVQQQQUUUUU", "VVVVVQQQQUUUUU", "VVVVVQQQQUUUUU", "wwooooooooooee", "wwooooooooooee", "wwooooooooooee", "wwooooooooooee", "NNNNNNTTTTTTTT", "NNNNNNTTTTTTTT", "######TTTTTTTT"],
            dict(V="diva", Q="quick", U="under", w="rail", e="shaft", o="well", N="paintshop", T="thunder"))
    k.level(Y[4], ["##############", "SSSSSSYYYYYYYY", "SSSSSSYYYYYYYY", "SSSSSSYYYYYYYY", "wwooooooooooee", "wwooooooooooee", "wwooooooooooee", "wwooooooooooee", "LLLLLLLLOOOOOO", "LLLLLLLLOOOOOO", "##############"],
            dict(S="star", Y="pulleys", w="rail", e="shaft", o="well", L="planets", O="pigeons"))
    for lv in (SECOND, THIRD, TOP):
        k.void(lv, "well")
    k.void(SECOND, "rain"); k.join(SECOND, "rain", "walk")
    k.heavy_lines = {("z", -5.0), ("z", 5.0), ("x", -12.5), ("x", 12.5)}
    openings(k); holes(k)


def openings(k):
    o = k.open
    # ---- fronts to the well: every room is a little theater of its own
    o(PIT, -6.25, 5.0, "arch", 4.2, 3.6, rise=1.6); o(PIT, 6.25, 5.0, "arch", 4.2, 3.6, rise=1.6); o(PIT, -6.25, -5.0, "arch", 4.2, 3.4, rise=1.2); o(PIT, 8.75, -5.0, "arch", 3.4, 3.6, rise=1.6)
    o(STAGE, -10.0, 5.0, "arch", 4.2, 3.6, rise=1.2); o(STAGE, 0.0, 5.0, "arch", 9.0, 4.0, rise=2.4); o(STAGE, 10.0, 5.0, "arch", 4.2, 3.6, rise=1.4)
    o(STAGE, -7.5, -5.0, "arch", 6.2, 3.8, rise=1.8); o(STAGE, 6.25, -5.0, "arch", 6.4, 4.0, rise=1.0)
    o(SECOND, -10.0, 5.0, "arch", 4.2, 3.6, rise=1.4); o(SECOND, -1.25, 5.0, "arch", 5.8, 3.9, rise=2.0); o(SECOND, 6.25, 5.0, "door", 2.1, 3.0); o(SECOND, 8.75, 5.0, "door", 2.1, 3.0)
    o(SECOND, -8.75, -5.0, "arch", 5.4, 3.7, rise=1.6); o(SECOND, 7.5, -5.0, "arch", 4.6, 3.8, rise=1.4)
    o(THIRD, -8.75, 5.0, "arch", 5.4, 3.8, rise=2.2); o(THIRD, 0.0, 5.0, "arch", 7.0, 4.0, rise=1.4); o(THIRD, 8.75, 5.0, "arch", 5.4, 3.8, rise=2.2)
    o(THIRD, -7.5, -5.0, "arch", 6.2, 3.7, rise=1.2); o(THIRD, 7.5, -5.0, "arch", 6.4, 3.9, rise=1.8)
    o(TOP, -8.75, 5.0, "arch", 5.4, 3.8, rise=2.6); o(TOP, 0.0 + 1.25, 5.0, "door", 2.1, 3.2); o(TOP, 8.75, 5.0, "arch", 5.4, 3.6, rise=1.4)
    o(TOP, -7.5, -5.0, "arch", 5.4, 3.6, rise=1.8); o(TOP, -1.25, -5.0, "door", 2.1, 3.2); o(TOP, 7.5, -5.0, "arch", 5.4, 3.6, rise=1.8)
    # ---- the two towers: to the rooms (staggered, so nobody looks from the north wall to the south wall) and to the well
    for lv in range(5):
        o(lv, -13.75, 5.0, "door", 2.1, 2.9); o(lv, -16.25, -5.0, "door", 2.0, 2.9); o(lv, 13.75, 5.0, "door", 2.1, 2.9); o(lv, 13.75, -5.0, "door", 2.1, 2.9)
        o(lv, -12.5, -3.75 if lv != STAGE else 3.75, "arch", 2.1, 3.2, rise=0.9); 
        if lv < SECOND:
            o(lv, 12.5, 3.75 if lv != STAGE else -3.75, "arch", 2.1, 3.2, rise=0.9)
        o(lv, -12.5, 1.25 if lv != STAGE else -1.25, "window", 2.0, 1.7, 1.1); o(lv, 12.5, -1.25 if lv != STAGE else 1.25, "window", 2.0, 1.7, 1.1)
    # ---- from room to room
    o(PIT, 0.0, 6.25); o(PIT, 0.0, 11.25, "breach", 2.1, 2.8); o(PIT, 2.5, -8.75)
    o(STAGE, -7.5, 11.25); o(STAGE, -7.5, 6.25, "window", 1.6, 1.4, 1.1); o(STAGE, 7.5, 8.75, "breach", 2.2, 2.9); o(STAGE, 0.0, -8.75, "arch", 2.1, 3.2)
    o(SECOND, -7.5, 8.75); o(SECOND, 7.5, 11.25); o(SECOND, 0.0, -6.25); o(SECOND, -11.25, 12.5, "breach", 2.1, 2.7); o(SECOND, 1.25, 12.5); o(SECOND, 11.25, 12.5); o(SECOND, -3.75, 12.5, "window", 1.7, 1.2, 1.2)
    o(THIRD, -5.0, 11.25); o(THIRD, 5.0, 8.75, "breach", 2.2, 2.9); o(THIRD, -2.5, -8.75, "breach", 2.1, 2.9)
    o(TOP, -2.5, 8.75, "breach", 2.4, 3.0); o(TOP, 2.5, -6.25)


def holes(k):
    h = k.hole
    h(STAGE, HOLE[0], HOLE[1], HOLE[2], HOLE[3], "rect", name="where the moon sets")
    h(STAGE, 7.5, 0.0, 2.5, 2.5, "rect", walk=True, name="the orchestra's way out")
    for lv in range(1, 5):                                                   # the costume stairs: one flight above the other
        h(lv, -16.25, 0.0, 1.25, 3.75, "rect", walk=False, dress=False, name="stair")
    h(STAGE, 16.25, -3.3, 1.2, 1.65, "rect", walk=False, dress=False, name="shaft"); h(SECOND, 16.25, -3.3, 1.2, 1.65, "rect", walk=False, dress=False, name="shaft")
    h(THIRD, 16.25, 3.3, 1.2, 1.65, "rect", walk=False, dress=False, name="shaft"); h(TOP, 16.25, 3.3, 1.2, 1.65, "rect", walk=False, dress=False, name="shaft")
    # trapdoors: on grid corners, so bots walk past them
    h(SECOND, -5.0, 10.0, 1.05, seed=8, rough=0.10); h(SECOND, -10.0, -10.0, 1.05, kind="rect", name="trapdoor"); h(THIRD, 0.0, 10.0, 1.1, kind="rect", name="trapdoor"); h(THIRD, 12.5, 10.0, 1.05, seed=9, rough=0.10)
    h(THIRD, -5.0, -7.5, 1.05, seed=12, rough=0.10); h(TOP, -7.5, 10.0, 1.1, seed=13, rough=0.12); h(TOP, 10.0, 7.5, 1.05, kind="rect", name="trapdoor"); h(TOP, 10.0, -7.5, 1.05, seed=14, rough=0.10); h(STAGE, 12.5, 7.5, 1.05, kind="rect", name="trapdoor")
    for lv in range(4):
        k.link("rail", "rail", "stair", lv, (-16.25, -3.75), lv + 1, (-16.25, 3.75))
    k.link("shaft", "shaft", "pad", PIT, (16.25, -3.75), SECOND, (16.25, -0.6)); k.link("shaft", "shaft", "pad", SECOND, (16.25, 3.75), TOP, (16.25, 0.6)); k.link("stage", "quick", "pad", STAGE, (3.75, -1.25), THIRD, (3.75, 7.0))


# =============================================================================================== putting it together
def assemble(k):
    k.on(None)
    for lv in range(4):
        k.stair(-16.25, -3.75, Y[lv], Y[lv + 1], 7.5, 2.2, "+z", tread=("planks", "#e8a24a"), side="plum", rail=False)
    docks(k); legs(k); things(k)
    n = k.count(); front.dress(k); print("  rooms' light, walls and fronts: %d triangles" % (k.count() - n))
    n = k.count(); giants.ceilings(k); giants.life(k, front); giants.arms(k, Y); print("  ceilings, life at eye height, the long arm: %d triangles" % (k.count() - n))
    for a in sys.argv:                                                       # --moon=top|west|east: pictures with the moon in them (never installed)
        if a.startswith("--moon="):
            x, y = MOON[a[7:]]; k.on(None)
            with k.here(x, 0.0, 0.0, y):
                art.moon(k, MOON); [k.glow(octa(p, 0.075, 0.075), "#ffe6a0", 1.4) for p in art.bulbs_of_moon(MOON)]
                k.lamp((0, 2.4, 0), "#ffe08a", 14.0, 9.0); k.lamp((0, -3.2, 3.2), "#ffd05a", 8.0, 8.0); k.lamp((0, -1.0, 4.4), "#ffd05a", 9.0, 7.0); k.lamp((0, -1.0, -4.4), "#ffd05a", 9.0, 7.0)


DOCKS = ((TOP, MOON["top"][0]), (SECOND, MOON["east"][0]))


def docks(k):
    """Boards that reach out to the moon from both sides, where it stops at the second and at the top floor."""
    for lv, x in DOCKS:
        k.on(lv)
        for sg in (-1, 1):
            z0, z1 = sorted((sg * 5.25, sg * (MOON["thick"] + 0.25)))
            with k.here(0, 0):                                               # y from the floor, not from the stage
                k.mass(x - 1.6, -0.30, z0, x + 1.6, 0.0, z1, ("planks", "#d8823a"), ("planks", "#ffd05a"), ("planks", "#a85a3a"), True, "wood dock", under=True)


LEGS = ((-5.0, 1), (5.0, 1), (-2.5, -1), (2.5, -1))                            # what a theater calls legs: x, side


def legs(k):
    """Four giant plywood legs in striped stockings: they stop every slanting look through the well. On the stage one walks under the boots' arches."""
    k.on(None)
    for x, sg in LEGS:
        z0, z1 = sorted((sg * 5.24, sg * (MOON["thick"] + 0.30))); y0 = 3.05
        k.mass(x - 0.09, y0, z0, x + 0.09, 19.6, z1, ("planks", "#4a3a7a"), solid=True, name="wood leg", step=1.6, under=True)
    front.legs_art(k, LEGS, MOON["thick"])


# =============================================================================================== what stands in the rooms: x, z, width, height, depth, yaw
def F(L, kind, x, z, w, h, d, yaw=0):
    return dict(L=L, kind=kind, x=x, z=z, w=w, h=h, d=d, yaw=yaw)


THINGS = [
    # the pit
    F(PIT, "jack", -9.4, 9.3, 2.0, 4.3, 2.0), F(PIT, "springs", -5.0, 10.6, 0.9, 2.2, 2.0), F(PIT, "crates", -15.4, 9.9, 1.4, 1.2, 1.4), F(PIT, "crates", -2.5, 8.0, 1.5, 1.2, 1.0),
    F(PIT, "boiler", 10.6, 9.7, 4.6, 3.3, 2.4, 180), F(PIT, "coal", 5.0, 10.2, 1.0, 2.1, 2.0), F(PIT, "barrel", 2.4, 8.7, 1.2, 1.2, 1.2), F(PIT, "coal", 15.7, 11.5, 1.6, 1.2, 0.9), F(PIT, "coal", 15.0, 7.6, 0.8, 2.1, 1.5),
    F(PIT, "tubas", -10.0, -8.0, 1.6, 2.1, 1.3), F(PIT, "tubas", -2.5, -8.0, 1.6, 2.1, 1.3), F(PIT, "tubas", -13.4, -8.9, 1.2, 1.2, 1.0), F(PIT, "cello", -6.4, -8.3, 2.4, 4.1, 0.9),
    F(PIT, "ear", 6.2, -8.0, 1.1, 3.5, 2.6), F(PIT, "booth", 12.4, -8.7, 1.5, 1.2, 1.1),
    F(PIT, "stands", 2.9, -1.7, 0.5, 2.1, 1.7), F(PIT, "stands", -9.6, -2.6, 0.5, 2.1, 1.7), F(PIT, "springs", -8.5, 7.1, 0.7, 2.2, 1.7), F(PIT, "piano", 0.0, 0.0, 2.6, 1.15, 1.9, 0), F(PIT, "timpani", -4.0, -2.4, 1.3, 1.1, 1.3), F(PIT, "harp", 4.9, 2.6, 0.8, 2.1, 1.3), F(PIT, "timpani", 5.4, -3.2, 1.3, 1.1, 1.3), F(PIT, "stands", -10.0, 2.5, 0.5, 2.1, 1.5), F(PIT, "stands", 10.0, -0.3, 0.5, 2.1, 1.5),
    # the stage
    F(STAGE, "sun", 0.0, 0.0, 0.35, 2.4, 2.7), F(STAGE, "box", -2.5, -2.9, 1.0, 2.1, 1.1), F(STAGE, "box", 3.1, 2.1, 0.8, 2.1, 1.7), F(STAGE, "box", -3.0, 4.0, 0.7, 2.1, 1.3),
    F(STAGE, "mail", -15.8, 10.9, 2.9, 1.7, 2.4), F(STAGE, "pigeonholes", -15.7, 7.4, 0.6, 2.1, 1.6), F(STAGE, "postbox", -12.0, 9.4, 1.9, 3.6, 1.9), F(STAGE, "mailbags", -8.25, 8.75, 1.0, 1.1, 1.3),
    F(STAGE, "bigsofa", 0.0, 11.2, 5.2, 2.95, 2.4), F(STAGE, "fridge", -3.1, 7.7, 1.2, 2.2, 0.9), F(STAGE, "football", 4.3, 9.0, 1.5, 1.05, 0.9), F(STAGE, "vending", 6.6, 13.0, 0.9, 2.2, 1.6),
    F(STAGE, "bigwig", 13.9, 10.0, 4.2, 4.2, 2.6), F(STAGE, "dryers", 10.4, 9.6, 0.7, 2.1, 1.8), F(STAGE, "counter", 15.6, 7.0, 1.6, 1.1, 0.7),
    F(STAGE, "cake", -10.0, -9.8, 2.9, 3.4, 2.9), F(STAGE, "buffet", -4.4, -8.7, 2.6, 1.1, 0.9), F(STAGE, "buffet", -14.2, -8.6, 2.2, 1.1, 0.9), F(STAGE, "urn", -2.2, -11.2, 1.3, 2.1, 0.9), F(STAGE, "urn", -15.4, -11.4, 1.4, 2.1, 0.8),
    F(STAGE, "tank", 6.3, -9.7, 3.0, 3.1, 3.0), F(STAGE, "pump", 2.6, -8.4, 1.0, 2.1, 1.3), F(STAGE, "pump", 11.0, -8.6, 1.4, 1.2, 1.0), F(STAGE, "pipes", 14.9, -10.2, 0.9, 2.3, 2.2),
    # the second floor
    F(SECOND, "coats", -15.0, 9.8, 0.8, 2.1, 2.6), F(SECOND, "tentcoat", -11.7, 9.0, 4.2, 4.4, 1.4), F(SECOND, "trunk", -9.0, 11.4, 1.2, 1.0, 0.8),
    F(SECOND, "mirrors", -1.2, 9.0, 2.4, 2.4, 0.5), F(SECOND, "gianttable", 2.8, 9.3, 4.3, 4.3, 2.0), F(SECOND, "lipstick", -2.6, 11.3, 0.9, 2.8, 0.9), F(SECOND, "vanity", -5.3, 7.4, 0.7, 1.1, 1.5), F(SECOND, "vanity", 4.1, 11.9, 1.6, 1.1, 0.7),
    F(SECOND, "heads", 16.2, 7.9, 0.7, 2.2, 1.8), F(SECOND, "maskgate", 12.2, 9.1, 3.8, 4.25, 1.0), F(SECOND, "vanity", 15.2, 10.6, 1.6, 1.1, 0.9), F(SECOND, "heads", 9.5, 12.0, 1.2, 2.2, 0.6),
    F(SECOND, "shelf", -10.3, -6.9, 0.6, 2.2, 1.5), F(SECOND, "pipes", 10.8, -6.95, 0.6, 2.1, 1.0), F(SECOND, "shark", -5.4, -10.1, 5.0, 2.9, 1.9, 8), F(SECOND, "shelf", -12.9, -8.4, 0.7, 2.2, 2.2), F(SECOND, "crates", -7.6, -7.9, 1.4, 1.2, 1.1), F(SECOND, "shelf", -14.9, -11.9, 2.4, 2.2, 0.6), F(SECOND, "crates", -1.6, -8.8, 0.9, 2.1, 1.2),
    F(SECOND, "pipes", 3.7, -6.0, 0.9, 1.2, 0.9), F(SECOND, "pipes", 15.0, -10.6, 1.0, 2.2, 1.4),
    # the third floor
    F(THIRD, "tub", -14.7, 11.3, 2.6, 1.3, 1.5), F(THIRD, "shoe", -11.3, 8.9, 5.4, 3.85, 1.4), F(THIRD, "screen", -6.8, 8.3, 0.4, 2.1, 2.0), F(THIRD, "flowers", -6.2, 6.6, 0.9, 1.2, 0.9), F(THIRD, "wardrobe", -16.6, 7.6, 1.1, 2.2, 1.6),
    F(THIRD, "booth3", 0.3, 12.9, 2.9, 4.0, 2.9), F(THIRD, "trunk", 3.2, 12.6, 1.4, 1.1, 0.9), F(THIRD, "screen", -2.9, 8.9, 0.4, 2.1, 2.0), F(THIRD, "trunk", -3.6, 6.9, 0.9, 1.1, 1.3), F(THIRD, "screen", 2.5, 7.4, 2.0, 2.1, 0.4),
    F(THIRD, "bunks", 9.2, 10.2, 3.0, 4.2, 1.4), F(THIRD, "screen", 9.8, 7.9, 2.0, 2.1, 0.4), F(THIRD, "wardrobe", 15.4, 11.6, 1.8, 2.2, 0.9), F(THIRD, "crates", 15.0, 7.4, 1.2, 1.1, 1.0),
    F(THIRD, "barrels", -15.9, -8.9, 1.4, 2.2, 1.2), F(THIRD, "tube", -10.2, -8.0, 2.3, 4.1, 1.2), F(THIRD, "ladder", -13.4, -8.8, 1.2, 1.2, 1.0), F(THIRD, "easel", -7.6, -9.4, 1.6, 1.2, 0.8),
    F(THIRD, "stormcage", 5.6, -8.9, 3.4, 3.8, 2.7), F(THIRD, "wind", 12.6, -10.4, 2.2, 2.2, 1.6), F(THIRD, "crates", 1.2, -7.4, 1.0, 1.2, 1.4), F(THIRD, "drumset", 7.6, -11.2, 2.0, 1.2, 1.4), F(THIRD, "crates", 15.4, -7.4, 1.0, 2.1, 0.9),
    # the top floor
    F(TOP, "fallen", -13.2, 9.2, 3.9, 3.6, 2.4, 25), F(TOP, "mirrors", -9.6, 8.0, 2.2, 2.2, 0.5), F(TOP, "trunk", -5.0, 11.4, 1.3, 1.1, 0.9), F(TOP, "wardrobe", -4.6, 7.2, 0.9, 2.2, 1.4),
    F(TOP, "sandbags", 2.7, 7.7, 0.9, 2.2, 1.8), F(TOP, "bigwheel", 5.6, 9.3, 1.3, 4.1, 3.6), F(TOP, "winch", 0.3, 11.0, 2.0, 1.2, 1.2), F(TOP, "sandbags", 12.6, 10.2, 1.9, 1.2, 1.1), F(TOP, "winch", 15.2, 7.6, 1.2, 2.1, 0.8),
    F(TOP, "saturn", -10.6, -7.9, 2.6, 3.5, 2.5), F(TOP, "globes", -3.4, -8.6, 1.4, 1.2, 1.0), F(TOP, "globes", -7.0, -7.1, 0.8, 2.2, 1.6), F(TOP, "globes", -15.9, -8.9, 1.2, 1.2, 1.0),
    F(TOP, "coop", 6.0, -8.4, 1.0, 2.2, 1.6), F(TOP, "coop", 16.4, -8.7, 1.0, 1.2, 1.7), F(TOP, "boss", 13.0, -8.1, 2.4, 4.1, 2.3),
    # freight nobody signed for
    F(PIT, "beast", 16.1, 1.8, 1.9, 2.6, 1.9), F(STAGE, "beast", 16.1, 1.8, 1.9, 2.6, 1.9), F(THIRD, "beast", 16.1, -1.5, 1.9, 2.6, 1.9)]


def things(k):
    """Everything big enough to hide behind. art.DRAW[kind] draws it inside its box; until then it is a block in the room's own color."""
    for f in THINGS:
        k.on(f["L"]); sp = k.spaces[k.who(f["L"], f["x"], f["z"])]
        with k.here(f["x"], f["z"], f["yaw"]):
            draw = art.DRAW.get(f["kind"])
            if draw:
                draw(k, f)
            else:
                k.T("wood", mf.box(f["w"], f["h"], f["d"]), sp.light)
            for c, z in (getattr(draw, "solid", None) or (lambda f: [((0, f["h"] / 2, 0), (f["w"], f["h"], f["d"]))]))(f):
                k.block(c, z, art.SOUND.get(f["kind"], "wood") + " " + f["kind"])


# health: x, z per floor; guns lie on everything one can lean on (goods()) and on the boards where the moon docks
CARE = {PIT: ((-13.8, 6.6), (15.6, -6.8), (0.4, -4.0)), STAGE: ((-9.0, 11.4), (16.2, -6.6), (6.2, 6.4)), SECOND: ((-12.6, 11.4), (16.0, 6.6), (-2.2, -11.4)), THIRD: ((15.6, 9.4), (16.2, -11.2), (-16.4, -6.4)), TOP: ((-16.2, 6.4), (9.0, 11.6), (16.2, -6.4))}
MOTION = dict(moonMotion=dict(west=MOON["west"], top=MOON["top"], east=MOON["east"], half=MOON["half"], thick=MOON["thick"], below=MOON["below"], above=MOON["above"], ride=MOON["ride"], rest=MOON["rest"], turnWest=MOON["turn_west"], turnEast=MOON["turn_east"]))


def goods(k):
    """Where guns lie: the top of every low thing, off its middle where a picture's hero stands (GOODS_OFF)."""
    out = [(f["x"], Y[f["L"]] + f["h"] + 0.06, f["z"]) for f in THINGS if 0.85 <= f["h"] <= 1.32 and f["kind"] not in NO_GUNS]
    out += [(x, Y[lv] + 0.06, sg * 3.6) for lv, x in DOCKS for sg in (-1, 1)] + [(0.0, 0.06, -3.9), (0.0, 0.06, 3.9), (-2.4, -4.94, 0.1), (5.0, 5.06, -7.3), (9.0, 0.06, 7.8), (-13.4, 10.06, 7.2)]
    # The game draws every gun within 40 m, seen or not, and this tower is no longer than that: with 45 places the view up the well cost half as much
    # again as the worst of HOT WAX (36 places). So the places closest to another one go, the cramped ones first; every room keeps its last.
    where = lambda p: (k.who(level(p), p[0], p[2]), level(p)); level = lambda p: max(i for i in range(5) if Y[i] <= p[1] + 0.1)     # noqa: E731
    far = lambda p, q: math.hypot(p[0] - q[0], p[2] - q[2]) + 1.6 * abs(p[1] - q[1])                                                  # noqa: E731
    tight = lambda p: any(math.dist(p, q) < 0.6 for q in CRAMPED)                                                                     # noqa: E731
    while len(out) > GUN_PLACES:
        free = [p for p in out if sum(where(q) == where(p) for q in out) > 1]
        if not free:
            break
        out.remove(min(free, key=lambda p: min(far(p, q) for q in out if q is not p) - 6.0 * tight(p)))
    print("  gun places: %d, floors %s, rooms %s" % (len(out), [sum(level(p) == i for p in out) for i in range(5)], " ".join(sorted("%s/%d" % where(p) for p in out)))); return out


GUN_PLACES = 30; CRAMPED = ((4.1, 6.2, 11.9), (-6.2, 11.3, 6.6), (-7.6, 11.3, -9.4), (7.6, 11.3, -11.2), (16.4, 16.3, -8.7))      # (from mapforge's check)


NO_GUNS = {"sofa", "tub"}


def doorways(k):
    """The lesson of NO VACANCY: 1.5 m in front of every opening a body walks through stays empty over the middle of its width."""
    bad = []; bvh = k.bvh
    for o in k.openings:
        if not o["walk"]:
            continue
        y = k.levels[o["level"]]; ax = o["axis"]; half = min(o["w"] / 2 - 0.35, 1.2)
        for u in np.linspace(-half, half, max(3, int(half / 0.35))):
            for h in (0.45, 1.1):
                p = np.array([o["x"], y + h, o["z"] + u]) if ax == "x" else np.array([o["x"] + u, y + h, o["z"]])
                for sg in (-1, 1):
                    d = np.array([sg, 0, 0.0]) if ax == "x" else np.array([0, 0, sg * 1.0]); t, tri, _, _ = bvh.intersect(p[None], d[None], o["t"] / 2 + 1.5)
                    if tri[0] >= 0:
                        bad.append("%s on floor %d at (%.2f, %.2f): something %.2f m behind it toward %s, %.1f m off its middle, height %.1f" % (o["kind"], o["level"], o["x"], o["z"], float(t[0]) - o["t"] / 2, "+-"[sg < 0] + ("x" if ax == "x" else "z"), u, h))
    print("doorways: %d remarks" % len(bad)); print("\n".join("   " + b for b in bad)); return bad


# =============================================================================================== markers
TEAMS = {1: ("traps", "mail"), 2: ("pigeons", "thunder"), 3: ("star", "diva"), 4: ("prompt", "graves")}


def blocked(p, m=0.5):
    """Would a body that starts here stand in one of the things?"""
    for f in THINGS:
        a = math.radians(f["yaw"]); dx, dz = p[0] - f["x"], p[2] - f["z"]; u, v = dx * math.cos(a) - dz * math.sin(a), dx * math.sin(a) + dz * math.cos(a)
        if abs(Y[f["L"]] - p[1]) < 1 and abs(u) < f["w"] / 2 + m and abs(v) < f["d"] / 2 + m:
            return True
    return False


def gameplay(k):
    s.bounds(-18.5, -13.5, 18.5, 16.0); s.map_bounds = ((-45.0, -12.0, -40.0), (45.0, 30.0, 45.0)); s.kill_floor(-12.0); s.camera_far(300)
    s.warmup((1.25, 0.05, -2.6), 0.0); bvh = k.bvh; doorways(k)
    k.jump_pad((16.25, -5.0, -4.05), (0, 15.1, 1.35), "freight shaft: pit to second floor", 0.75)
    k.jump_pad((16.25, 5.0, 4.05), (0, 15.1, -1.35), "freight shaft: second floor to top floor", 0.75)
    k.jump_pad((3.75, 0.0, -1.25), tuple(k.throw((3.75, 1.0, -1.25), (3.75, 10.0, 7.4), 13.2)), "star trap: stage to third floor", 0.95)
    rooms = [q.key for q in k.spaces.values() if q.kind == "room"]; free = [p for p in k.pick_starts(rooms, 28, bvh, apart=5.0) if not blocked(p)][:24]; print("  starts: %d for everyone, floors %s" % (len(free), [sum(p[1] == v for p in free) for v in Y]))
    for p in free:
        s.spawn((p[0], p[1] + 0.05, p[2]), p[3])
    done = []
    for t, keys in TEAMS.items():
        got = k.pick_starts(keys, 8, bvh, apart=1.7, hidden=False, avoid=done); done += got; print("  starts: team %d has %d in %s" % (t, len(got), ", ".join(keys)))
        for p in got:
            s.team_spawn(t, (p[0], p[1] + 0.05, p[2]), p[3])
    for p in goods(k):
        s.loot(p)
    for p in k.clear_points([(x, Y[lv], z) for lv, rows in CARE.items() for x, z in rows], bvh):
        k.heal_pad((p[0], p[1] + 0.02, p[2]))
    m = k.mat["trim"]; g = k.mat["glow"]
    s.scoreboard((12.22, 7.4, 2.4), 270.0, 3.6, height=1.0, mat=m, trim=g); s.scoreboard((12.22, 17.4, 2.4), 270.0, 3.6, height=1.0, mat=m, trim=g); s.scoreboard((-12.22, 7.4, 3.6), 90.0, 2.3, height=0.9, mat=m, trim=g)
    s.host_preset("CURTAIN CALL", mode="respawn", teams=0, max_players=8, damage=2.75, time_limit=480, score_limit=30, respawn_delay=2.0, loadout="custom", start_items="m1014+1911+banana", items_off=["awp", "spr", "mg338", "smaw"], jetpack=False, vehicles=False, tanks=False, helicopters=False)


def shots(k):
    return [rk.shot(n, (p[0], Y[L] + h, p[1]), (q[0], Y[L] + v, q[1])) for n, L, p, q, h, v in VIEWS]


VIEWS = [("00-well-from-stage", STAGE, (11.6, -3.8), (-6, 3.0), 1.65, 5.0), ("01-stage-west", STAGE, (10.6, 3.9), (-8, -3), 1.65, 1.4), ("02-well-from-top", TOP, (-9.4, 5.9), (6, -3), 1.65, -5.0), ("03-pit", PIT, (-11.2, -3.6), (6, 2.0), 1.65, 1.6), ("04-from-the-dock", SECOND, (7.5, 4.6), (-6, -5.0), 1.65, 3.0),
         ("09-moon-face", THIRD, (0.0, 7.5), (0.0, 0.0), 1.65, 4.2),
         ("10-green", STAGE, (4.6, 6.0), (-1.2, 12.0), 1.65, 1.0), ("11-mail", STAGE, (-9.7, 5.9), (-16, 12.4), 1.65, 1.2), ("12-hair", STAGE, (9.6, 6.0), (14.4, 10.6), 1.65, 1.6), ("13-food", STAGE, (-4.6, -6.0), (-11.2, -10.6), 1.65, 1.4), ("14-rain", STAGE, (1.6, -6.2), (7.2, -10.6), 1.65, 2.2),
         ("20-mirror", SECOND, (-1.2, 5.9), (3.6, 10.2), 1.65, 2.0), ("21-robes", SECOND, (-8.2, 6.2), (-16, 11.4), 1.65, 1.2), ("22-faces", SECOND, (8.3, 6.2), (16, 11.0), 1.65, 1.4), ("23-props", SECOND, (-0.8, -6.2), (-12, -11.0), 1.65, 1.0), ("24-catwalk", SECOND, (15.2, -6.0), (3.0, -10.0), 1.65, 0.4), ("25-crawl", SECOND, (12.0, 13.4), (-6, 13.8), 1.65, 1.4),
         ("30-diva", THIRD, (-7.6, 5.8), (-14, 11.6), 1.65, 1.2), ("31-quick", THIRD, (-1.4, 5.7), (0.9, 12.9), 1.65, 1.6), ("32-under", THIRD, (5.8, 6.2), (15, 11.4), 1.65, 1.2), ("33-paint", THIRD, (-5.4, -5.9), (-11.2, -8.6), 1.65, 1.6), ("34-thunder", THIRD, (11.6, -6.1), (4.2, -9.4), 1.65, 1.7),
         ("40-star", TOP, (-9.2, 5.9), (-14.0, 10.2), 1.65, 1.8), ("41-pulleys", TOP, (9.2, 11.6), (4.6, 8.2), 1.65, 1.9), ("42-planets", TOP, (-5.2, -5.9), (-11.6, -8.4), 1.65, 1.7), ("43-pigeons", TOP, (9.6, -5.9), (13.8, -8.8), 1.65, 1.8),
         ("50-traps", PIT, (-4.8, 6.2), (-10.6, 10.2), 1.65, 1.9), ("51-boiler", PIT, (5.4, 6.2), (11.8, 10.6), 1.65, 1.7), ("52-graves", PIT, (-2.2, -5.9), (-7.8, -8.8), 1.65, 1.8), ("53-prompt", PIT, (10.8, -5.9), (5.0, -8.6), 1.65, 1.7), ("60-stairs", SECOND, (-13.6, 4.2), (-16.4, -3.0), 1.65, 1.4), ("61-shaft", STAGE, (13.3, -3.2), (16.8, 3.0), 1.65, 1.4)]


def set_sky(path):
    from PIL import Image
    Image.fromarray(np.uint8(np.tile(np.array([18, 14, 38]), (256, 512, 1)))).save(path, quality=92)


def environment(k):
    s.env.sky(mode="panorama", panorama=k.sky_file, sunGlow=0.0, energy=1.0, yaw=0.0, zenith=(0.05, 0.05, 0.12), horizon=(0.08, 0.06, 0.16), nadir=(0.04, 0.03, 0.08), clouds=0.0)
    s.env.sun(azimuth=200.0, elevation=55.0, color=(0.8, 0.88, 1.0), intensity=0.0, shadows=False, shadowStrength=0.0)
    s.env.ambient(sky=k.amb["sky"], equator=k.amb["equator"], ground=k.amb["ground"], intensity=1.0); s.env.fog(density=0.0, color=(0.1, 0.08, 0.16), enabled=False); s.env.reflections(0.5); s.env.data["reflections"]["probe"] = [0.0, 2.2, 0.0]; s.env.light_pool(max=6, distance=30)


if __name__ == "__main__":
    art.materials(K); environment(K)
    if "--sight" in sys.argv:
        import green_room_checks as gc
        gc.sight(K, plan, assemble, sys.modules[__name__])
    else:
        MOTION["moonMotion"]["parts"] = art.moon_parts(K, MOON)
        rk.run(K, plan, assemble, gameplay, shots, set_sky, extra=MOTION)

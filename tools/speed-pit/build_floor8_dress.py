"""Floor 8, HEAVY MEDIEVAL: rooms 01 to 11, their light, their one big idea and their small stories. Coordinates: x and z of the world, y from the room's floor."""
import math

import numpy as np

import build_floor5_life as life
import build_floor8_art as art
from build_floor8_art import BONE, FIRE, GOLD, IRON, LILAC, MOSS, NIGHT, PINK, RED, TEAL, WINE, WOOD, amp, armor, banner, barrel, bell, birch, boxy, crate, crown_, crownthing, crystals, firebowl, flame, goblet, heap, lights, merlons, mushroom, pennon, pipe, polar, roof, round_wall, torch, wallamp
from build_floor8_art import mf
from pitkit import octa, rgb, rod, unit  # noqa: F401

sin, cos, pi = math.sin, math.cos, math.pi
SOUTH, NORTH, EAST, WEST = (0, 0, -1), (0, 0, 1), (1, 0, 0), (-1, 0, 0)
LIL, LILT, SLAB = ("ashlar", "#c0a0e0"), ("slabs", "#e8c8e0"), ("slabs", "#d8b0b8")


def straw(k, m, tint="#f4cc6a"):
    """Bundles of straw: bristles stand out of a ball."""
    k.T("white", m, tint)


def strawball(k, p, r, seed=0, tint="#f4cc6a"):
    q = np.random.default_rng(seed); k.T("white", mf.sphere(r, 12, 8).move(*p), tint)
    for _ in range(int(16 * r / 0.4)):
        d = q.normal(size=3); d /= np.linalg.norm(d); a = np.array(p) + d * r * 0.9; k.P(rod(tuple(a), tuple(a + d * 0.22 * r + q.normal(size=3) * 0.12 * r), 0.022), "#d89a34")


# =============================================================================================== 01 TROLL TOLL: a castle too tall for its rock
def d01(k, m):
    # the gate house is an amplifier: cloth and cones left and right, knobs across the top, a crest above the bridge
    boxy(k, (4, 12.75, 43.2), (24.6, 0.55, 1.7), LILT, 0, SLAB); [boxy(k, (x, 12.15, 43.4), (0.5, 0.75, 1.2), LIL) for x in np.arange(-7.4, 16, 2.07)]; [boxy(k, (x, 13.6, 42.6), (1.5, 1.2, 0.5), LIL, 0, LILT) for x in (-7.3, -3.3, 1.4, 4.0, 6.6, 11.3, 15.3)]
    for x, c in ((-4.75, "#ff6a5a"), (12.75, "#ff6a5a")):
        P = np.array([(x - 2.5, 1.6, 43.9), (x + 2.5, 1.6, 43.9), (x + 2.5, 11.3, 43.9), (x - 2.5, 11.3, 43.9)]); U = np.linspace(0, 1, 5); k.grid(lambda u, v, x=x: (x - 2.5 + 5 * u, 1.6 + 9.7 * v, 43.9 + 0 * u), U, np.linspace(0, 1, 7), ("grille", c), lambda q: np.tile([0, 0, -1.0], (len(q), 1)), uv=lambda u, v: (u * 1.8, v * 3.4), smooth=False); del P
        [k.P(mf.box(0.26, 10.0, 0.30).move(x + s * 2.6, 6.45, 43.85), GOLD) for s in (-1, 1)]; [k.P(mf.box(5.4, 0.26, 0.30).move(x, y, 43.85), GOLD) for y in (1.5, 11.4)]; [k.T("white", mf.sphere(0.30, 9, 6).move(x + s * 2.6, y, 43.8), GOLD) for s in (-1, 1) for y in (1.5, 11.4)]
        wallamp(k, (x, 8.75, 43.8), SOUTH, 2.05); wallamp(k, (x, 4.05, 43.8), SOUTH, 2.05)
    k.card("knobs", (4, 11.1, 43.72), SOUTH, 6.6, 1.65); k.P(mf.box(7.0, 1.95, 0.2).move(4, 11.1, 43.86), "#8a5a1e")
    k.P(mf.cylinder(1.62, 0.3, 26).transform(np.array([[1, 0, 0, 4], [0, 0, 1, 8.35], [0, 1, 0, 43.8], [0, 0, 0, 1.0]])), GOLD); k.round_card("shield:0", (4, 8.35, 43.62), SOUTH, 1.5, 26); [banner(k, (x, 9.9, 43.86), SOUTH, 5.0, q) for x, q in ((0.35, 0), (7.65, 2))]
    for x in (1.25, 6.75):                                                   # the frame of the gate: two stacks and a beam of knobs
        [amp(k, x, 43.35, 180, -0.4 + 2.2 * i, 1.55, 2.15, 1.1, ("#c83a50", "#7a3a9a")[i], 1, i == 1, cloth="#ffd890") for i in range(2)]
    boxy(k, (4, 4.55, 43.35), (7.2, 0.75, 1.3), LIL, 0, LILT); [k.P(mf.sphere(0.34, 10, 7).move(x, 6.4, 43.8), IRON) or k.P(mf.torus(0.34, 0.09, 14, 6).transform(np.array([[1, 0, 0, x], [0, 0, 1, 6.4], [0, 1, 0, 43.55], [0, 0, 0, 1.0]])), GOLD) for x in (2.0, 6.0)]
    [torch(k, (x, 3.4, 43.0), SOUTH, 1.3, 26, 13) for x in (-1.5, 9.5)]; k.lamp((4, 2.6, 41.6), "#ffc070", 14, 9)
    for x, h, c in ((-9.6, 17.5, TEAL), (17.6, 21.0, RED)):                   # corner towers
        round_wall(k, x, 45.4, -13, h, 3.3, LIL, 14); round_wall(k, x, 45.4, h - 1.6, h, 3.75, LILT, 14); roof(k, x, 45.4, h, 3.7, 9.0, ("scales", c), 14, GOLD); [k.card("lit:%d" % (i % 3), (x + (0.6 if i % 2 else -0.7), 1.6 + 5.2 * i, 45.4 - 3.32), SOUTH, 1.3, 1.6) for i in range(3)]
    # the bridge: four stacks with fire on them, two poles
    for i, (x, z) in enumerate(((-0.35, 11.9), (8.35, 11.9), (-0.35, 33.6), (8.35, 33.6))):
        boxy(k, (x, 1.5, z), (1.25, 3.0, 1.25), LIL, 0, LILT, True, "stone post"); wallamp(k, (x, 2.0, z - 0.64), SOUTH, 0.46, n=16); boxy(k, (x, 3.1, z), (1.5, 0.24, 1.5), LILT); firebowl(k, x, z, 3.75, 3.2, 1.15, 22 if i < 2 else 14, 12, False, 0.9) if False else (k.P(mf.lathe([(0.2, 3.2), (0.5, 3.45), (0.62, 3.75), (0.5, 3.75)], 10).move(x, 0, z), "#7a6aa8"), flame(k, (x, 3.6, z), 1.15, power=18, reach=11))
    for x, q in ((-3.1, 1), (11.1, 3)):
        k.P(mf.cylinder(0.09, 8.4, 8).move(x, 4.2, 12.25), "#8a5a3a"); k.P(octa((x, 8.6, 12.25), 0.2), GOLD); banner(k, (x, 8.0, 12.10), SOUTH, 4.4, q, both=True); k.block((x, 2, 12.25), (0.24, 4, 0.24), "wood pole")
    firebowl(k, 0.0, 38.6, 1.25, power=26, reach=14); firebowl(k, 8.0, 38.6, 1.25, power=26, reach=14); firebowl(k, -0.9, 10.4, 1.25, power=16, reach=10)
    # the snowman of straw holds out THE BOW
    x, z = -0.35, 8.25; strawball(k, (x, 0.48, z), 0.56, 1); strawball(k, (x, 1.20, z), 0.42, 2); strawball(k, (x, 1.78, z), 0.31, 3); k.P(mf.cylinder(0.30, 0.10, 12).move(x, 2.03, z), "#6a4a8a"); k.P(mf.cylinder(0.20, 0.34, 12, True, 0.24).move(x, 2.24, z), "#7a58a8"); f = unit(np.array([sin(math.radians(140)), 0, cos(math.radians(140))])); s = np.array([f[2], 0, -f[0]]); c = np.array([x, 0, z]); k.P(mf.cylinder(0.05, 0.42, 8, True, 0.005).transform(np.array([[1, 0, 0, 0], [0, 0, 1, 0], [0, 1, 0, 0], [0, 0, 0, 1.0]])).transform(life.frame(tuple(c + f * 0.5 + [0, 1.78, 0]), tuple(f))) if False else rod(tuple(c + f * 0.28 + [0, 1.78, 0]), tuple(c + f * 0.62 + [0, 1.72, 0]), 0.05), "#ff8a3a")
    [k.P(mf.sphere(0.045, 7, 5).move(*(c + f * 0.29 + s * u * 0.12 + [0, 1.87, 0])), NIGHT) for u in (-1, 1)]; [k.P(mf.sphere(0.05, 7, 5).move(*(c + f * 0.42 + [0, y, 0])), RED) for y in (1.05, 1.25)]; k.P(rod(tuple(c + s * 0.30 + [0, 1.32, 0]), tuple(c + f * 0.78 + s * 0.30 + [0, 1.32, 0]), 0.05), "#8a5a3a"); k.P(rod(tuple(c - s * 0.30 + [0, 1.32, 0]), tuple(c - s * 0.95 + [0, 1.75, 0]), 0.05), "#8a5a3a"); k.block((x, 0.95, z), (0.9, 1.9, 0.9), "straw snowman")
    for i, (x, z, w) in enumerate(((11.0, 10.2, 200), (-5.6, 9.6, 150), (12.6, 36.0, 200), (-4.6, 36.4, 160))):       # straw men with a shield for a belly
        with k.here(x, z, w, 0.0):
            k.P(mf.cylinder(0.06, 2.0, 7).move(0, 1.0, 0), "#8a5a3a"); k.P(rod((-0.75, 1.42, 0), (0.75, 1.42, 0), 0.05), "#8a5a3a"); strawball(k, (0, 1.12, 0), 0.40, i + 5); strawball(k, (0, 1.80, 0), 0.24, i + 9); [strawball(k, (q * 0.78, 1.42, 0), 0.13, i + 20) for q in (-1, 1)]; k.round_card("shield:%d" % (i % 4), (0, 1.14, 0.42), (0, 0, 1), 0.36, 18); k.P(mf.cylinder(0.27, 0.42, 9, False, 0.02).move(0, 2.12, 0), ("#c83a50", "#1fa8a4", "#7a4ad0", "#f0a030")[i]); k.block((0, 1.0, 0), (0.8, 2.0, 0.6), "straw man")
    # the toll booth in its bay, and what people had to leave there
    with k.here(-2.2, 22.4, 90, 0.0):
        k.P(mf.box(2.3, 1.05, 1.1).move(0, 0.525, -0.1), "#c83a50"); k.P(mf.box(2.5, 0.10, 1.35).move(0, 1.10, 0), "#f0c070"); [k.P(mf.box(0.13, 1.5, 0.13).move(s * 1.05, 1.85, q), "#f0c070") for s in (-1, 1) for q in (-0.55, 0.42)]; k.P(mf.box(2.1, 1.45, 0.06).move(0, 1.85, -0.58), "#8a2c58"); k.card("sign:0", (0, 0.56, 0.47), (0, 0, 1), 0.86, 0.86); [k.P(mf.box(0.40, 0.72, 0.05).move(u, 0.52, 0.455), ("#ffe0b0", "#c83a50")[i % 2]) for i, u in enumerate((-0.92, 0.92))]
        k.T("white", mf.lathe([(0.12, 1.15), (0.16, 1.22), (0.15, 1.45), (0.10, 1.50), (0.12, 1.55)], 10).move(-0.7, 0, 0.3), "#8ad8e8"); k.P(mf.cylinder(0.13, 0.13, 9).move(-0.7, 1.24, 0.3), GOLD); bell(k, (0.7, 2.45, 0.42), 0.32, rope=0.2); k.block((0, 1.3, -0.05), (2.5, 2.6, 1.3), "wood booth"); k.block((0, 6.6, -0.05), (2.5, 8.0, 1.3), "wall", "player")          # nobody hides on its counter
        for i in range(8):                                                   # a striped roof
            a0, a1 = [math.radians(45 * j + 22.5) for j in (i, i + 1)]; p0, p1 = [(1.85 * sin(a), 2.55, 1.35 * cos(a)) for a in (a0, a1)]; k.P(art.fan_([p0, p1, (0, 3.75, 0)]), ("#ffe8c0", "#d83048")[i % 2])
        k.P(octa((0, 3.85, 0), 0.16), GOLD)
    armor(k, -2.6, 24.45, 110, 0, 0.95, "#c0c0ea", TEAL); art.axguitar(k, -2.75, 20.35, 0.02, 1.7, 100, -10, 0, PINK); goblet(k, -1.5, 20.3, 0, 0.75, solid=True); crownthing(k, -1.6, 24.7, 0, 0.36)
    # a cart that could not pay
    with k.here(13.2, 6.6, 235, 0.0):
        k.P(mf.box(1.7, 0.12, 2.8).move(0, 0.85, 0), WOOD); [k.P(mf.box(0.08, 0.45, 2.8).move(s * 0.85, 1.1, 0), "#d89a58") for s in (-1, 1)]; [k.P(mf.torus(0.55, 0.07, 18, 6).transform(np.array([[0, 1, 0, s * 0.98], [1, 0, 0, 0.58], [0, 0, 1, 0.3], [0, 0, 0, 1.0]])), "#7a3a5a") or [k.P(rod((s * 0.98, 0.58, 0.3), (s * 0.98, 0.58 + 0.52 * sin(a), 0.3 + 0.52 * cos(a)), 0.03), "#d89a58") for a in np.arange(6) * pi / 3] for s in (-1, 1)]; [k.P(rod((s * 0.5, 0.85, 1.4), (s * 0.4, 0.15, 2.6), 0.05), WOOD) for s in (-1, 1)]; k.block((0, 0.7, 0), (2.0, 1.4, 2.8), "wood cart"); [barrel(k, x, z, 0.92, 0.85, c, False) for x, z, c in ((-0.35, -0.8, "#c8803e"), (0.42, -0.35, "#1fa8a4"), (-0.35, 0.35, "#c83a50"))]
    [barrel(k, x, z, 0, 1.05, c) for x, z, c in ((-6.9, 6.4, "#c83a50"), (-6.2, 7.3, "#c8803e"), (14.8, 37.0, "#c8803e"))]; crate(k, -7.0, 37.0, 0, 1.0, 12); crate(k, -6.9, 37.0, 1.0, 0.7, 40); [amp(k, x, 40.6, y, 0, 1.6, 1.5, 0.9, c, 2) for x, y, c in ((-5.6, 160, "#1f8a94"), (13.4, 200, "#c83a50"))]


# =============================================================================================== 02 CLOSED FOR REPAIRS: a gate house under dust sheets
def d02(k, m):
    [boxy(k, (5, 3.86, z), (8, 0.28, 0.34), ("planks", "#a8663e")) for z in np.arange(46.4, 62, 3.0)]; [boxy(k, (x, 3.62, 53.5), (0.24, 0.24, 18), ("planks", "#a8663e")) for x in (2.6, 7.4)]
    for z, w in ((48.4, 0.9), (53.4, 1.0), (58.4, 0.9)):                       # evening comes in through the arrow windows
        k.light_beam((0.6, 2.3, z), (6.4, 0.1, z + 0.9), 0.62, 1.05, "#ff7ab0", 0.24 * w, 0.02); k.lamp((1.7, 2.0, z), "#ff70a8", 11, 6.5)
    for x, y, z in ((5.0, 3.0, 47.2), (6.2, 3.0, 54.6), (4.0, 3.0, 60.6)):
        k.P(rod((x, 3.75, z), (x, y + 0.42, z), 0.02), NIGHT); k.P(mf.cylinder(0.20, 0.07, 8, True, 0.05).move(x, y + 0.38, z), GOLD); k.glow(mf.cylinder(0.13, 0.34, 8, True, 0.16).move(x, y + 0.17, z), "#ffd070", 1.2); k.P(mf.cylinder(0.18, 0.05, 8).move(x, y - 0.02, z), GOLD); k.halo((x, y + 0.15, z), 0.75, "#ffb84a", 0.4, (0, 0, -1)); k.lamp((x, y - 0.1, z), "#ffb85a", 15, 9)
    for x, z in ((3.0, 50.6), (5.6, 56.6)):                                  # murder holes: grates over the fires of the siege
        k.block((x, -0.05, z), (1.16, 0.10, 1.16), "metal grate"); k.P(mf.torus(0.66, 0.08, 20, 6).move(x, 0.03, z), IRON); [k.P(mf.box(0.05, 0.05, 1.2).move(x + u, 0.02, z), IRON) for u in (-0.36, -0.12, 0.12, 0.36)]; k.glow(mf.cylinder(0.5, 0.4, 8, False, 0.05).move(x, -1.1, z), FIRE, 1.0); k.halo((x, 0.12, z), 1.0, "#ff8a3a", 0.35, (0, 1, 0)); k.lamp((x, 0.7, z), "#ff7a30", 7, 4.5)
    # scaffold along the east wall, a builder's plan, buckets, a wall half painted pink
    k.card("plan", (8.93, 2.45, 50.4), WEST, 2.0, 1.0); [k.P(rod((x, 0, z), (x, 3.7, z), 0.05), "#e8a860") for x in (7.35, 8.8) for z in (52.8, 55.0, 57.2)]; [k.P(rod((7.35, y, 52.6), (7.35, y, 57.4), 0.04), "#e8a860") for y in (1.0, 2.05)]; boxy(k, (8.08, 2.10, 55.0), (1.65, 0.10, 4.8), ("planks", "#d89a58")); k.block((8.08, 2.1, 55.0), (1.65, 0.12, 4.8), "wood scaffold"); [k.P(rod((7.35, 0.1, 52.8 + 2.2 * i), (7.35, 2.0, 55.0 + 2.2 * i), 0.03), "#e8a860") for i in range(2)]
    [k.T("white", mf.cylinder(0.17, 0.30, 12, True, 0.20).move(x, y + 0.15, z), c) or k.P(mf.cylinder(0.18, 0.02, 12).move(x, y + 0.29, z), d) for x, y, z, c, d in ((8.1, 2.16, 53.6, "#c8c0e0", PINK), (8.5, 2.16, 56.2, "#c8c0e0", TEAL), (7.9, 0, 58.0, "#c8c0e0", PINK))]; q = [(52.0, 0.4), (52.1, 2.9), (53.4, 3.3), (54.4, 2.7), (55.6, 3.2), (56.4, 2.5), (57.4, 2.9), (57.5, 1.2), (56.6, 0.9), (55.2, 1.3), (53.8, 0.6)]; k.P(art.fan_([(8.965, y, z) for z, y in q]), PINK)
    # the bench with THE SHIELD
    k.P(mf.box(0.95, 0.10, 2.3).move(8.2, 0.93, 50.4), "#d89a58"); [k.P(mf.box(0.12, 0.9, 0.12).move(x, 0.45, z), "#a8663e") for x in (7.85, 8.6) for z in (49.45, 51.35)]; k.block((8.2, 0.5, 50.4), (0.95, 0.98, 2.3), "wood bench"); k.P(mf.box(0.25, 0.22, 0.5).move(8.4, 1.09, 49.6), IRON); k.halo((7.6, 1.2, 50.4), 0.75, "#ffe080", 0.35, (-1, 0, 0)); k.lamp((7.0, 2.2, 50.4), "#ffe0a0", 9, 5)
    # what stands under the sheets: guess
    art.ghost(k, 8.35, 47.7, 2.1, 0.58, 1, "#ffc0d8"); art.ghost(k, 1.75, 46.2, 1.5, 0.55, 2, "#f0a8d0"); art.ghost(k, 8.3, 60.0, 1.35, 0.60, 4, "#f0a8d0"); [k.P(mf.cylinder(0.05, 0.6, 6, True, 0.01).move(8.35 + s * 0.16, 2.2, 47.7), GOLD) for s in (-1, 1)]; armor(k, 1.6, 56.85, 90, 0, 1.0, "#b8b8e8", RED)
    k.card("tapestry", (3.9, 2.35, 62.42), SOUTH, 4.0, 2.0); k.P(rod((1.7, 3.42, 62.36), (6.0, 3.42, 62.36), 0.05), GOLD); banner(k, (1.06, 3.5, 50.9), EAST, 2.3, 3); banner(k, (1.06, 3.5, 60.4), EAST, 2.3, 0); [wallamp(k, (x, 2.4, 44.58), NORTH, 0.62, n=18) for x in (7.3,)]; torch(k, (8.96, 1.9, 47.4), WEST, 0.9, 15, 8); torch(k, (1.04, 1.9, 58.8), EAST, 0.9, 15, 8)


# =============================================================================================== 03 STORM THE CASTLE: the whole siege from above
def d03(k, m):
    # teeth on both walls; open where the ladders come and where one shoots
    keep = lambda z: min(abs(z - q) for q in m.LADDERS) > 1.75 and min(abs(z - q) for q in (74.2, 93.0, 111.8)) > 1.2                                              # noqa: E731
    [boxy(k, (3.25, 1.45, z), (0.62, 1.0, 1.25), LIL, 0, LILT, True) for z in (64.2, 67.0, 73.0, 81.2, 84.0, 90.2, 95.6, 102.4, 110.2, 113.0, 118.8, 121.6) if keep(z) or True]; [boxy(k, (16.8, 1.5, z), (0.55, 1.1, 1.3), ("ashlar", "#d8a0c0"), 0, LILT) for z in np.arange(64.4, 123, 3.05)]
    [firebowl(k, 6.0, z, 1.25, power=26, reach=14, s=1.1) for z in (74.2, 93.0, 111.8)]
    # hard cover down the middle: cabinets, barrels, crates
    amp(k, 9.4, 71.0, 270, 0, 1.9, 1.1, 0.8, "#c83a50", 2); [barrel(k, 9.4, 80.6 + s * 0.48, 0, 1.08, c) for s, c in ((-1, "#c8803e"), (1, "#1fa8a4"))]; amp(k, 9.4, 88.8, 270, 0, 1.9, 1.1, 0.8, "#1f8a94", 2); [crate(k, 9.4, 97.2 + s * 0.55, 0, 1.05, 4 * s) for s in (-1, 1)]
    for i, z in enumerate((105.6, 115.0)):
        amp(k, 9.4, z, 270, 0, 1.9, 1.1, 0.8, ("#7a4ad0", "#c83a50")[i], 2)
    # flags on tall poles, east side; the drum that beats time for the siege
    for i, z in enumerate((68.0, 79.0, 90.0, 104.0, 115.0)):
        k.P(mf.cylinder(0.11, 9.0, 8).move(15.9, 4.5, z), "#8a5a3a"); k.P(octa((15.9, 9.2, z), 0.24), GOLD); banner(k, (15.75, 8.6, z), WEST, 5.0, i, both=True); k.block((15.9, 2, z), (0.26, 4, 0.26), "wood pole")
    d = k.cur.marks.get("drum") or k.cur.marks.get("drum1"); x, z = (d["x"], d["z"]) if d else (14.2, 97.0)
    with k.here(x, z, 270, 0.0):
        k.T("white", mf.cylinder(1.35, 1.1, 24, False).transform(np.array([[1, 0, 0, 0], [0, 0, 1, 1.75], [0, 1, 0, 0], [0, 0, 0, 1.0]])), "#c83a50"); [k.round_card("drum8", (0, 1.75, s * 0.57), (0, 0, s), 1.34, 24) for s in (-1, 1)]; [k.P(mf.torus(1.38, 0.07, 26, 6).transform(np.array([[1, 0, 0, 0], [0, 0, 1, 1.75], [0, 1, 0, s * 0.52], [0, 0, 0, 1.0]])), GOLD) for s in (-1, 1)]; [k.P(rod((1.36 * cos(a), 1.75 + 1.36 * sin(a), -0.5), (1.36 * cos(a + 0.26), 1.75 + 1.36 * sin(a + 0.26), 0.5), 0.025), BONE) for a in np.arange(12) * pi / 6]; [k.P(mf.beam((s * 1.45, 0, -0.75), (s * 0.95, 1.05, 0), 0.16), WOOD) or k.P(mf.beam((s * 1.45, 0, 0.75), (s * 0.95, 1.05, 0), 0.16), WOOD) for s in (-1, 1)]; k.block((0, 1.5, 0), (2.8, 3.0, 1.2), "wood drum")
    # both gate houses of the wall: cones as big as doors
    for z, n, s in ((63.0, NORTH, 1), (123.0, SOUTH, -1)):
        xs = ((4.9, 7.4), (15.0, 7.4)) if s < 0 else ((5.0, 7.6), (12.4, 7.6)); [wallamp(k, (x, y, z + 0.1 * s), n, 1.8) for x, y in xs]; k.card("knobs", (10, 11.2, z + 0.12 * s), n, 6.0, 1.5); banner(k, (10.2 if s < 0 else 15.4, 10.0, z + 0.1 * s), n, 4.6, 0 if s < 0 else 1) if s > 0 else k.round_card("shield:1", (10, 7.4, z - 0.12), n, 1.5, 24); boxy(k, (10, 12.8, z + 0.5 * s), (14.6, 0.5, 1.2), LILT, 0, SLAB); [boxy(k, (x, 13.6, z + 0.9 * s), (1.3, 1.1, 0.45), LIL, 0, LILT) for x in np.arange(3.9, 17, 2.42)]
        [torch(k, (x, 3.1, z + 0.08 * s), n, 1.25, 22, 12) for x in ((9.8, 14.2) if s < 0 else (5.4, 9.6))]
    for x, z, h, c in ((0.1, 120.2, 13.5, RED), (20.0, 120.2, 14.5, TEAL), (-14.0, 120.4, 13.0, TEAL), (31.5, 120.4, 15.0, RED), (18.4, 61.2, 17.0, RED), (-2.2, 62.0, 17.0, TEAL)):
        round_wall(k, x, z, -13, h, 2.5, LIL, 12); round_wall(k, x, z, h - 1.4, h, 2.9, LILT, 12); roof(k, x, z, h, 2.9, 7.5, ("scales", c), 12, GOLD)
    # the north front: as wide as the wood behind it, so that no treetop looks over it
    for x0, x1, h in ((-13.0, 3.1, 16.4), (16.9, 34.0, 16.4)):
        boxy(k, ((x0 + x1) / 2, h / 2 - 6.5, 122.5), (x1 - x0, h + 13.0, 1.16), LIL, 0, LILT); merlons(k, np.array([x0, 122.1]), np.array([x1, 122.1]), h, int((x1 - x0) / 1.9), LIL, 1.0, 1.0, 0.7); [k.card("lit:%d" % (int(abs(x) + y) % 3), (x, y, 121.9), SOUTH, 1.3, 1.6) for x in np.arange(x0 + 2.6, x1 - 1, 3.6) for y in (4.0, 10.2)]
    boxy(k, (10.0, 14.9, 122.6), (14.3, 4.6, 0.98), ("ashlar", "#d8a8e8"), 0, LILT); merlons(k, np.array([3.0, 122.3]), np.array([17.0, 122.3]), 17.2, 8, LIL, 1.0, 1.0, 0.6); [k.card("lit:%d" % (i % 3), (x, 15.3, 122.08), SOUTH, 1.5, 1.9) for i, x in enumerate((5.2, 8.4, 11.6, 14.8))]
    # the field below: a road of mud, holes where fur balls fell, fires
    q = np.random.default_rng(3); h = lambda x, z: 0.10 + 0.22 * np.sin(x * 0.7 + 1) * np.cos(z * 0.45) + 0.12 * np.sin(z * 1.1 + x * 0.3)                                                  # noqa: E731
    k.grid(lambda x, z: (x, -13 + 0 * x + np.clip(h(x, z), 0.0, 0.3) * 0.5, z), np.linspace(-17.4, 3.0, 10), np.linspace(62.6, 123.4, 22), ("turf", "#f09a5a"), lambda c: np.tile([0, 1.0, 0], (len(c), 1)), uv=lambda x, z: (x * 0.6, z * 0.6)); del q
    for x, z, s in ((-4.5, 82.5, 1.5), (-8.6, 86.0, 1.1), (-5.0, 103.5, 1.7), (-14.0, 70.0, 1.2), (-3.4, 68.0, 1.0), (-13.5, 104.0, 1.4)):
        k.P(mf.lathe([(s * 1.25, -12.92), (s * 0.95, -12.62), (s * 0.55, -12.85), (0.02, -12.88)], 12).move(x, 0, z), "#a85a4a")
    for x, z in ((-7.2, 74.0), (-3.6, 92.0), (-8.0, 118.6)):
        flame(k, (x, -12.95, z), 1.6, power=30, reach=12, n=4, n_=(0.8, 0.5, 0))
    for x, z, c in ((-15.4, 82.0, 0), (-15.8, 101.0, 2), (-15.0, 119.0, 1), (-15.4, 65.5, 3)):
        k.P(mf.cylinder(0.12, 6.5, 7).move(x, -9.8, z), "#7a4a3a"); banner(k, (x + 0.1, -7.0, z), EAST, 3.6, c, both=True)


# =============================================================================================== 04 ELF CARE: a town in the trees, by lantern light
def trunk(k, x, z, r):
    """0.5.3: a birch stops arrows and bullets, all the way up. They flew through, and archers saw through them."""
    k.block((x, 13.45, z), (r * 1.75, 27.1, r * 1.75), "wood birch")


def d04(k, m):
    T, W, E = m.TREE, m.WEST, m.EAST; BARK = "#d8f0e4"; W2 = ("planks", "#c87a4a")
    # the great birch: trunk, roots, arms, crown
    art.lathe_wall(k, T[0], T[1], [(4.6, -0.1), (3.2, 1.6), (2.45, 5.0), (2.15, 9.0), (2.05, 16.0), (2.3, 21.0), (3.2, 25.0)], ("bark", BARK), 16); [life.smoothed(k, [(T[0] + 2.4 * sin(a), 2.0, T[1] + 2.4 * cos(a)), (T[0] + 5.0 * sin(a + 0.1), 0.6, T[1] + 5.0 * cos(a + 0.1)), (T[0] + 7.4 * sin(a - 0.1), -0.2, T[1] + 7.4 * cos(a - 0.1))], [0.9, 0.55, 0.15], "#bcdcd0", 7) for a in np.arange(5) * 1.2566 + 0.5]
    for i, a in enumerate(np.arange(6) * pi / 3 + 0.3):
        p = [(T[0] + 1.6 * sin(a), 19.5, T[1] + 1.6 * cos(a)), (T[0] + 6 * sin(a), 23.0, T[1] + 6 * cos(a)), (T[0] + 11.5 * sin(a + 0.15), 24.5 + (i % 2) * 1.5, T[1] + 11.5 * cos(a + 0.15))]; life.smoothed(k, p, [1.0, 0.6, 0.25], "#a8ccd8", 7); inner(k, p, [1.0, 0.75, 0.35]); crown_(k, p[2][0], p[2][2], p[2][1] + 1.6, 5.4, ("#6af0c0", "#a0f8a8", "#60d8e8")[i % 3], i, n=11); crown_(k, T[0] + 6.5 * sin(a + 0.5), T[1] + 6.5 * cos(a + 0.5), 27.4, 4.6, ("#90f8b8", "#6af0c0")[i % 2], i + 9, n=10)
    # round windows and a door in the trunk, a roof over the gallery's door; a stair that winds up out of sight
    for y, a, s, q in ((10.0, 180, 1.2, 0), (14.4, 200, 1.0, 1), (15.8, 120, 0.9, 2), (4.6, 262, 1.1, 1), (13.2, 265, 1.0, 0), (17.8, 160, 0.9, 1)):
        r = math.radians(a); n = np.array([sin(r), 0, cos(r)]); k.card("lit:%d" % q, tuple(np.array([T[0], y, T[1]]) + n * 2.33), tuple(n), 1.25 * s, 1.25 * s); k.P(mf.beam(tuple(np.array([T[0], y - 0.68 * s, T[1]]) + n * 2.4 + [n[2] * 0.75 * s, 0, -n[0] * 0.75 * s]), tuple(np.array([T[0], y - 0.68 * s, T[1]]) + n * 2.4 - [n[2] * 0.75 * s, 0, -n[0] * 0.75 * s]), 0.3, 0.1), WOOD); k.halo(tuple(np.array([T[0], y, T[1]]) + n * 2.6), 1.3 * s, "#ffc060", 0.25, tuple(n))
    [boxy(k, (T[0] + 2.75 * sin(a), 8.0 + 0.42 * i + 2.9, T[1] + 2.75 * cos(a)), (0.45, 0.12, 1.2), W2, math.degrees(a)) for i, a in enumerate(np.arange(20) * 0.36 + 3.4)]
    for (x, z), r, y, n in ((T, m.RING, 8.0, 12), (W, 3.4, 8.0, 10), (E, 3.6, 4.0, 10)):       # rails of rope round the decks, and what carries them
        for i in range(n):
            a = 2 * pi * i / n; p = np.array([x + (r - 0.12) * sin(a), y, z + (r - 0.12) * cos(a)]); k.P(mf.cylinder(0.07, 1.0, 6).move(p[0], y + 0.5, p[2]), "#f0c890"); b = 2 * pi * (i + 1) / n; e = np.array([x + (r - 0.12) * sin(b), y, z + (r - 0.12) * cos(b)])
            mid = math.degrees((a + b) / 2) % 360; gap = {(12, 8.0): lambda q: abs((q - 302 + 180) % 360 - 180) < 16, (10, 8.0): lambda q: abs((q - 126 + 180) % 360 - 180) < 19}.get((n, y), lambda q: False)
            gap(mid) or k.P(mf.tube([tuple(p + [0, 0.92, 0]), tuple((p + e) / 2 + [0, 0.72, 0]), tuple(e + [0, 0.92, 0])], 0.03, 5, False), GOLD)
        [k.P(mf.beam((x + (0.6 if r < 4 else 2.2) * sin(a), y - 2.6, z + (0.6 if r < 4 else 2.2) * cos(a)), (x + r * 0.9 * sin(a), y - 0.35, z + r * 0.9 * cos(a)), 0.22), WOOD) for a in np.arange(5) * 1.2566 + 0.3]
    birch(k, W[0], W[1], -0.1, 7.7, 0.75, BARK, 9, True); birch(k, E[0], E[1], -0.1, 3.7, 0.8, BARK, 9, True)
    a, b = np.array([6.55, 8.0, 142.0]), np.array([2.15, 8.0, 145.1]); f = (b - a) / np.linalg.norm(b - a); s = np.array([f[2], 0, -f[0]])           # ropes of the bridge
    [k.P(mf.tube([tuple(a + s * u + [0, 1.0, 0]), tuple((a + b) / 2 + s * u + [0, 0.62, 0]), tuple(b + s * u + [0, 1.0, 0])], 0.04, 5, False), GOLD) for u in (-1, 1)]; [k.P(rod(tuple(a + (b - a) * t + s * u), tuple(a + (b - a) * t + s * u + [0, 1.0 - 1.4 * t * (1 - t), 0]), 0.02), "#f0c890") for u in (-1, 1) for t in (0.0, 0.25, 0.5, 0.75, 1.0)]
    # birches all round, houses with round roofs on their trunks; the four archers live there
    for i, (x, z, r, y, w, cap) in enumerate(((-3.9, 137.4, 0.95, 11.0, 100, PINK), (28.0, 137.0, 1.05, 13.0, 260, TEAL), (28.2, 143.6, 0.95, 9.0, 240, "#ff9a4a"), (1.6, 156.0, 1.05, 14.5, 25, LILAC))):
        birch(k, x, z, -0.1, 27, r, BARK, 10); trunk(k, x, z, r); crown_(k, x, z, 27.5, 4.2, ("#90f8b8", "#6af0c0")[i % 2], 30 + i, n=10); px, py, pz = m.PERCH[i]; round_wall(k, px, pz, py - 0.28, py - 0.02, 1.35, W2, 10, 2); k.grid(lambda a, q, px=px, py=py, pz=pz: (px + q * np.sin(a), py - 0.02 + 0 * a, pz + q * np.cos(a)), np.linspace(0, 2 * pi, 11), (0, 1.35), W2, lambda c: np.tile([0, 1.0, 0], (len(c), 1)), smooth=False); k.grid(lambda a, q, px=px, py=py, pz=pz: (px + q * np.sin(a), py - 0.28 + 0 * a, pz + q * np.cos(a)), np.linspace(0, 2 * pi, 11), (0, 1.35), W2, lambda c: np.tile([0, -1.0, 0], (len(c), 1)), smooth=False); k.block((px, py - 0.15, pz), (2.3, 0.28, 2.3), "wood perch"); [k.P(rod((x, py - 2.4, z), (px + s * 0.8, py - 0.3, pz), 0.09), WOOD) for s in (-1, 1)]
        g = unit(np.array([12 - px, 0, 133 - pz])); c = np.array([x, 0, z]) + g * (r + 0.05); k.card("lit:%d" % (i % 3), tuple(c + [0, py + 1.05, 0]), tuple(g), 1.5, 1.7); art.lathe_wall(k, x, z, [(r + 1.5, py + 2.5), (r + 1.2, py + 3.1), (r * 0.9, py + 4.0)], ("scales", cap), 12); k.P(mf.cylinder(r + 1.46, 0.10, 12).move(x, py + 2.56, z), "#7a4a3a"); k.halo(tuple(c + g * 0.4 + [0, py + 1.1, 0]), 1.5, "#ffc060", 0.3, tuple(g)); k.lamp(tuple(np.array([px, py + 1.9, pz]) + g * 0.8), "#ffc060", 15, 9); [k.P(mf.cylinder(0.05, 0.9, 6).move(px + 1.25 * sin(t), py + 0.43, pz + 1.25 * cos(t)), "#f0c890") for t in math.atan2(g[0], g[2]) + np.array([-1.2, -0.4, 0.4, 1.2])]
    for i, (x, z, r) in enumerate(((-5.0, 150.6, 0.8), (3.2, 128.0, 0.85), (21.6, 128.2, 0.8), (29.0, 151.2, 0.85), (20.6, 157.8, 0.75), (-4.6, 131.8, 0.7))):
        birch(k, x, z, -0.1, 27, r, BARK, 8); trunk(k, x, z, r); crown_(k, x, z, 26.8 - i % 2, 4.0, ("#60d8e8", "#90f8b8", "#6af0c0")[i % 3], 50 + i, n=9)
    # lanterns: strings from trunk to trunk, big ones on the decks
    for a, b, n in (((6.7, 15.4, 124.0), (T[0] - 1, 14.5, T[1] - 2), 9), ((17.3, 15.4, 124.0), (T[0] + 1, 14.5, T[1] - 2), 9), ((-3.9, 13.2, 137.4), (T[0] - 2, 12.5, T[1]), 11), ((28.0, 15.2, 137.0), (T[0] + 2, 13.0, T[1]), 12), ((E[0], 8.2, E[1]), (T[0] + 2, 8.8, T[1] + 1), 9), ((1.6, 14, 156.0), (T[0] - 1, 11.0, T[1] + 2), 13), ((20.6, 7.5, 157.8), (4.0, 6.5, 156.5), 12), ((28.2, 11.8, 143.6), (20.6, 9.5, 157.8), 11)):
        lights(k, a, b, n, 1.3, r=0.13, lamps=1, power=13, reach=9)
    for x, y, z in ((7.4, 12, 128.8), (16.8, 12, 128.8), (-3.6, 8, 144.2), (25.9, 4, 146.2), (8.6, 8, 143.6)):
        k.P(mf.cylinder(0.06, 1.0, 6).move(x, y + 0.5, z), "#f0c890"); k.glow(mf.cylinder(0.20, 0.44, 8, True, 0.26).move(x, y + 1.24, z), "#ffd070", 1.2); k.P(mf.cylinder(0.32, 0.22, 8, True, 0.04).move(x, y + 1.57, z), TEAL); k.halo((x, y + 1.25, z), 1.1, "#ffb84a", 0.35); k.lamp((x, y + 1.3, z), "#ffc060", 24, 12)
    for (x, y, z), (px, pz) in (((-1.0, 11.6, 144.4), (-1.0, 144.4)), ((22.6, 7.4, 147.2), (22.6, 147.2)), ((17.2, 3.2, 155.8), (17.2, 155.8))):       # the rings for the rope arrow
        F = life.frame((x, y, z), tuple(unit(np.array([12 - x, 2, 132 - z], float)))); k.P(mf.torus(0.62, 0.10, 20, 7).transform(np.array([[1, 0, 0, 0], [0, 0, 1, 0], [0, 1, 0, 0], [0, 0, 0, 1.0]])).transform(F), IRON); k.glow(mf.torus(0.46, 0.05, 20, 6).transform(np.array([[1, 0, 0, 0], [0, 0, 1, 0], [0, 1, 0, 0], [0, 0, 0, 1.0]])).transform(F), "#ff4a4a", 1.3); k.halo((x, y, z), 1.2, "#ff5a4a", 0.35)
        k.P(mf.cylinder(0.11, y + 0.9 - (8 if y > 11 else 4 if y > 7 else 0), 7).move(px, (y + 0.9 + (8 if y > 11 else 4 if y > 7 else 0)) / 2, pz + 0.75), "#c87a4a"); k.P(rod((px, y + 0.75, pz + 0.8), (px, y + 0.62, pz), 0.07), "#c87a4a")
    # the forest floor: moss, mushrooms with light under their hats, the mine gate of the dwarves in its rock
    k.grid(lambda q, a: (12 + q * np.sin(a), 0.02 + 0.35 * np.clip((q - 13) / 5, 0, 1) ** 2 * np.clip((np.abs((a + pi) % (2 * pi) - pi) - 0.3) / 0.3, 0, 1), 141.154 + q * np.cos(a)), np.linspace(0, 18.3, 8), np.linspace(0, 2 * pi, 25), ("turf", "#4ab890"), lambda c: np.tile([0, 1.0, 0], (len(c), 1)), uv=lambda q, a: (q * np.sin(a) * 0.7, q * np.cos(a) * 0.7))
    for i, (x, z, s, c, g) in enumerate(((-1.6, 138.6, 2.6, PINK, "#ff80c8"), (3.6, 135.2, 1.5, "#ff9a4a", None), (24.8, 139.6, 3.1, LILAC, "#c090ff"), (22.0, 135.6, 1.6, PINK, None), (5.2, 153.2, 1.4, TEAL, "#60f0e0"), (23.6, 154.2, 2.2, "#ff9a4a", "#ffb060"), (2.2, 149.6, 1.9, LILAC, None), (26.6, 153.0, 1.5, PINK, None))):
        mushroom(k, x, z, s, 0, c, glow=g, seed=i)
    for s in (-1, 1):
        [boxy(k, (13.35 + s * u, h / 2, z), (w, h, d), ("rock", "#7a68b0"), yaw) for u, h, z, w, d, yaw in ((2.95, 4.6, 157.9, 2.4, 2.0, 0), (5.2, 6.2, 157.2, 2.8, 2.6, -9 * s), (7.8, 3.8, 157.2, 3.0, 2.4, 14 * s))]
    round_door(k, 13.4, 158.77, 11.0, 15.8, 4.3, ("rock", "#6a5aa0")); k.hollow((10.0, 3.3, 156.62), (16.7, 7.4, 159.0)); boxy(k, (13.35, 5.4, 157.85), (5.6, 3.2, 1.9), ("rock", "#7a68b0")); [boxy(k, (13.35 + s * 1.72, 1.75, 156.72), (0.42, 3.5, 0.42), W2, 3 * s) for s in (-1, 1)]; boxy(k, (13.35, 3.55, 156.67), (4.4, 0.45, 0.5), W2); k.card("sign:2", (13.35, 4.35, 156.62), SOUTH, 1.25, 1.25); [k.glow(mf.cylinder(0.13, 0.30, 7, True, 0.18).move(13.35 + s * 1.72, 2.6, 156.28), "#ff9a3a", 1.2) or k.halo((13.35 + s * 1.72, 2.6, 156.12), 0.8, "#ff9a3a", 0.4, SOUTH) or k.lamp((13.35 + s * 1.6, 2.6, 156.2), "#ff9a3a", 13, 8) for s in (-1, 1)]; crystals(k, 8.7, 156.6, 0, 1.0, 2); crystals(k, 19.4, 157.0, 0, 0.8, 5)
    [k.lamp((T[0] + 11 * sin(a), 18.0, T[1] + 11 * cos(a)), ("#60f0c8", "#80c8ff", "#d890ff")[i % 3], 260, 22, aim=(0.2 * sin(a), 1, 0.2 * cos(a)), half=80) for i, a in enumerate(np.arange(6) * pi / 3 + 0.5)]
    # behind one: the back of the castle, by moonlight, with ivy on it
    import build_floor8_sky as sky8
    WL, wz = ("ashlar", "#9aa8f0"), 123.58
    with sky8.north_of(k, wz - 0.03):
        sky8.wood(k, k.cur.y)
        for q_ in (((-18.0, -0.3), (10.7, 12.0)), ((13.3, -0.3), (42.0, 12.0)), ((10.7, -0.3), (13.3, 12.0)), ((-18.0, 12.0), (10.7, 15.2)), ((13.3, 12.0), (42.0, 15.2)), ((-18.0, 15.2), (42.0, 29.0))):
            a, b = q_; k.grid(lambda u, v, a=a, b=b: (a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * v, wz + 0 * u), np.linspace(0, 1, max(2, int((b[0] - a[0]) / 3.0) + 1)), np.linspace(0, 1, max(2, int((b[1] - a[1]) / 3.0) + 1)), WL, lambda c: np.tile([0, 0, 1.0], (len(c), 1)), uv=lambda u, v, a=a, b=b: (a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * v), smooth=False)
        merlons(k, np.array([-18.0, 123.95]), np.array([42.0, 123.95]), 29.0, 30, WL, 1.0, 1.1, 0.7); boxy(k, (12.0, 28.4, 123.95), (60.0, 0.5, 0.7), ("ashlar", "#c0c8ff"))
        for x, cap in ((2.6, TEAL), (21.6, LILAC)):
            round_wall(k, x, 123.7, -0.3, 23.0, 2.0, WL, 12); round_wall(k, x, 123.7, 22.0, 23.0, 2.35, ("ashlar", "#c0c8ff"), 12, 2); roof(k, x, 123.7, 23.0, 2.35, 5.6, ("scales", cap), 12, GOLD); [k.card("lit:%d" % (i % 3), (x, 5.0 + 5.6 * i, 125.74), NORTH, 1.2, 1.5) or k.halo((x, 5.0 + 5.6 * i, 125.95), 1.4, "#ffc060", 0.3, NORTH) for i in range(4)]
        for x, y in ((-5.6, 7.5), (-5.6, 15.5), (-2.0, 20.5), (6.6, 20.6), (17.4, 20.6), (26.2, 8.0), (26.2, 16.0), (29.8, 21.0), (6.8, 5.2), (17.0, 5.2)):
            k.card("lit:%d" % (int(x * 3 + y) % 3), (x, y, wz + 0.03), NORTH, 1.3, 1.6); k.halo((x, y, wz + 0.3), 1.4, "#ffc060", 0.26, NORTH)
        for i, (x, y, r) in enumerate(((-3.4, 2.0, 2.2), (-2.4, 5.6, 1.5), (0.2, 9.0, 1.2), (24.2, 2.2, 2.4), (24.6, 6.6, 1.6), (18.9, 17.6, 1.2), (5.6, 17.8, 1.3), (5.2, 14.6, 0.9), (30.4, 4.0, 2.0), (30.8, 12.0, 1.4), (-6.8, 11.6, 1.5), (9.0, 26.6, 1.7), (15.4, 27.0, 1.5), (12.4, 6.0, 1.7), (10.2, 2.4, 2.0))):
            crown_(k, x, wz + 0.25, y, r, ("#6af0c0", "#90f8b8", "#60d8e8")[i % 3], 120 + i, squash=0.8, n=8)
    [banner(k, (x, 25.4, wz + 0.04), NORTH, 5.6, q_) for x, q_ in ((9.0, 1), (15.0, 3))]; [k.lamp((x, y, 130.5), c_, p_, 24, aim=(0.1 * (12 - x), -0.1, -1), half=70) for x, y, c_, p_ in ((4.0, 21.0, "#a0b8ff", 420), (20.0, 21.0, "#a0b8ff", 420), (2.0, 5.0, "#50c0b0", 200), (22.0, 5.0, "#50c0b0", 200))]
    # a little roof over the door one comes through
    boxy(k, (12, 15.42, 124.1), (3.7, 0.24, 0.9), W2); k.P(mf.cylinder(2.27, 0.10, 12).move(12, 15.60, 126.0), "#7a4a3a"); art.lathe_wall(k, 12, 126.0, [(2.3, 15.55), (1.7, 16.5), (0.3, 17.3), (0.02, 17.35)], ("scales", TEAL), 12); [k.P(mf.cylinder(0.10, 3.4, 8).move(12 + s * 1.62, 13.72, 124.4), "#f0c890") or crown_(k, 12 + s * 3.0, 124.2, 13.0, 1.0, "#90f8b8", 90 + s, n=8) for s in (-1, 1)]; k.lamp((12, 14.9, 125.0), "#ffc060", 18, 9)
    # a bath tub with a view: somebody left in a hurry
    x, z = 24.1, 145.6; k.T("white", mf.lathe([(0.75, 4.0), (0.86, 4.35), (0.88, 4.85), (0.78, 4.85), (0.76, 4.6)], 16).move(x, 0, z), "#c87a4a"); [k.P(mf.torus(0.87, 0.03, 18, 5).move(x, y, z), GOLD) for y in (4.25, 4.7)]; k.glow(mf.cylinder(0.76, 0.02, 16).move(x, 4.68, z), "#8af0e0", 1.0); [k.P(mf.sphere(r, 8, 6).move(x + u, 4.72, z + v), "#ffffff") for u, v, r in ((-0.3, 0.2, 0.22), (0.1, 0.4, 0.18), (0.35, -0.1, 0.2), (-0.1, -0.35, 0.16))]; k.block((x, 4.42, z), (1.6, 0.85, 1.6), "wood tub")


# =============================================================================================== 05 MINER SCALE: a tunnel on rails; one track on the left, a walkway on the right
TRACK = 10.8
ARCH = np.array([(9.0, 0.0), (8.75, 1.5), (9.05, 3.2), (10.3, 4.55), (12.0, 5.0), (13.7, 4.55), (14.95, 3.2), (15.25, 1.5), (15.0, 0.0)])


def wash(k, p, r, color, a, n):
    """A flat glow on a wall (k.halo crosses two cards: a large one would reach through the wall into the next room)."""
    p = np.asarray(p, float); n = unit(np.asarray(n, float)); u = unit(np.cross(n, [0.13, 1.0, 0.07])); v = np.cross(n, u); t = np.arange(12) * pi / 6; ring = lambda q: p + q * (np.cos(t)[:, None] * u + np.sin(t)[:, None] * v)                # noqa: E731
    P = np.concatenate([[p], ring(0.45 * r), ring(r)]); I = [(0, 1 + q, 1 + (q + 1) % 12) for q in range(12)] + [x for q in range(12) for x in ((1 + q, 13 + q, 13 + (q + 1) % 12), (1 + q, 13 + (q + 1) % 12, 1 + (q + 1) % 12))]; m = mf.Mesh(P, np.array(I), None, np.zeros((len(P), 2))); m.C[:, :3] = rgb(color); m.C[:, 3] = 0; m.C[0, 3] = a; m.C[1:13, 3] = a * 0.34; k.beams.append(k._in(m))


def inner(k, P, r):
    """Nobody looks from inside a thick branch or a rib."""
    P = np.asarray(P, float); r = np.broadcast_to(np.asarray(r, float), (len(P),))
    for a, b, ra, rb in zip(P[:-1], P[1:], r[:-1], r[1:]):
        for t in np.linspace(0, 1, 9):
            p, q = a + (b - a) * t, ra + (rb - ra) * t; q = q * 1.02 + np.linalg.norm(b - a) / 24; k.hollow(tuple(p - q), tuple(p + q))


def tunnel(k, m, seed=0, open_=None, mid=None):
    """Sixty meters of mine, the same at both ends. open_: (z0, z1): here the east wall is missing."""
    Z = np.arange(159.3, 219.31, 2.0); q = np.random.default_rng(seed); n = len(ARCH); B = q.uniform(-0.30, 0.42, (len(Z), n)); B[:, (0, -1)] *= 0.3; B[(0, -1), :] = 0.0; B[(1, -2), :] *= 0.4; c = np.array([12.0, 2.2]); D = ARCH - c; D = D / np.linalg.norm(D, axis=1)[:, None]; GREEN = ("rock", "#38b090")
    X = np.stack([ARCH[None, :, 0] + D[None, :, 0] * B, np.maximum(ARCH[None, :, 1] + D[None, :, 1] * B, 0.0), np.repeat(Z[:, None], n, 1)], -1); P = X.reshape(-1, 3); I = [t for i in range(len(Z) - 1) for j in range(n - 1) if not (open_ and open_[0] <= (Z[i] + Z[i + 1]) / 2 <= open_[1] and j >= 5) for s in [i * n + j] for t in ((s, s + n, s + n + 1), (s, s + n + 1, s + 1))]; s_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(ARCH, axis=0), axis=1))]
    w = np.clip((np.repeat(Z, n) - 162.0) / 12.0, 0, 1) * np.clip((216.6 - np.repeat(Z, n)) / 12.0, 0, 1); w = (w * w * (3 - 2 * w))[:, None]; col = rgb(GREEN[1]) * (1 - w) + rgb(mid or GREEN[1]) * w      # both ends green, the middle of every piece its own rock
    k.skin(P, I, ("rock", "#ffffff"), lambda v: (np.array([12.0, 2.2, 0]) - v) * [1, 1, 0], np.stack([np.repeat(Z, n), np.tile(s_, len(Z))], 1), C=col); k.grid(lambda z, x: (x, 0 * x, z), Z, (8.9, 12.0, 15.1), ("cobble", "#c898b0"), lambda v: np.tile([0, 1.0, 0], (len(v), 1)))
    [k.P(mf.box(0.09, 0.13, 60.0).move(TRACK + s * 0.6, 0.12, 189.3), "#c8c0e8") for s in (-1, 1)]; [k.P(mf.box(1.75, 0.09, 0.26).move(TRACK, 0.045, z), "#a8622e") for z in np.arange(159.9, 219.2, 1.25)]; ore(k, X, seed)


def ore(k, X, seed):
    """Copper pipes with wheels, and nuggets of copper and ember in the rock."""
    for x, y, r, c in ((10.02, 3.62, 0.13, "#f0884a"), (9.74, 3.28, 0.07, "#40c0a8")):
        k.P(mf.cylinder(r, 60.0, 8, False).transform(np.array([[1, 0, 0, x], [0, 0, 1, y], [0, 1, 0, 189.3], [0, 0, 0, 1.0]])), c); [k.P(mf.cylinder(r * 1.5, 0.12, 9).transform(np.array([[1, 0, 0, x], [0, 0, 1, y], [0, 1, 0, z], [0, 0, 0, 1.0]])), GOLD) for z in np.arange(161.8, 218, 6.0)]
    for z in (176.0, 206.0):
        k.P(mf.torus(0.30, 0.045, 16, 5).transform(np.array([[0, 1, 0, 10.36], [1, 0, 0, 3.42], [0, 0, 1, z], [0, 0, 0, 1.0]])), RED); [k.P(rod((10.36, 3.42 - 0.28 * sin(a), z - 0.28 * cos(a)), (10.36, 3.42 + 0.28 * sin(a), z + 0.28 * cos(a)), 0.02), RED) for a in (0.4, 1.97)]; k.P(rod((10.02, 3.6, z), (10.36, 3.42, z), 0.04), IRON)
    q = np.random.default_rng(seed + 70); c = np.array([12.0, 2.2, 0])
    for i in range(2, len(X) - 2):
        for j in ((1, 2)[i % 2], (7, 6)[(i // 2) % 2]):
            p = X[i][j]
            if j > 4 and abs(p[2] - 189.3) < 15.2 and seed == 12 or q.random() < 0.25:
                continue
            u = unit((c - p) * [1, 1, 0]); hot = q.random() < 0.45
            for e in range(4):
                w = p + u * 0.04 + np.array([0, q.uniform(-0.3, 0.35), q.uniform(-0.45, 0.45)]); (k.glow if hot else k.P)(octa(tuple(w), q.uniform(0.05, 0.12)), "#ffa040" if hot else "#ffb060")
            if hot:
                k.halo(tuple(p + u * 0.35), 0.75, "#ff8a3a", 0.34, tuple(u))


def frame_(k, z, lamp=None, tint="#d8804a", w=0.30, power=34):
    """A timber set, and a lantern on it."""
    for x, s in ((9.35, 1), (14.65, -1)):
        boxy(k, (x, 2.0, z), (w, 4.0, w), ("planks", tint)); k.P(mf.beam((x, 3.1, z), (x + s * 0.95, 4.05, z), 0.17), "#a8622e")
    boxy(k, (12, 4.12, z), (6.0, 0.34, w + 0.06), ("planks", tint)); [k.P(mf.box(0.36, 0.12, 0.40).move(x, 3.85, z), IRON) for x in (9.35, 14.65)]
    if lamp:
        x = 12.9; k.P(rod((x, 4.0, z), (x, 3.62, z), 0.02), NIGHT); k.P(mf.cylinder(0.17, 0.08, 7, True, 0.05).move(x, 3.60, z), GOLD); k.glow(mf.cylinder(0.12, 0.28, 7, True, 0.14).move(x, 3.42, z), lamp, 1.2); k.halo((x, 3.42, z - 0.1), 0.95, lamp, 0.42, SOUTH); k.lamp((x, 2.9, z), "#ff8a3a", power, 10.5)


def curtain(k, z, n):
    """The leather curtain the cart goes through: at both ends of the station."""
    for i in range(6):
        x = 9.55 + 0.45 * i; k.P(art.fan_([(x - 0.26, 3.95, z + n * 0.03 * (i % 2)), (x + 0.26, 3.95, z + n * 0.03 * (i % 2)), (x + 0.24, 0.12 + 0.05 * (i % 3), z + n * (0.05 + 0.03 * (i % 2))), (x - 0.24, 0.10, z + n * (0.05 + 0.03 * (i % 2)))]), ("#c83a50", "#a82848")[i % 2])
    k.P(mf.box(3.0, 0.22, 0.24).move(10.68, 4.0, z + n * 0.1), GOLD); [k.P(mf.box(0.2, 4.0, 0.24).move(x, 2.0, z + n * 0.1), "#c87a4a") for x in (9.22, 12.06)]


def round_door(k, x, z, x0, x1, top, look, w=1.29, h=3.18):
    """The wall round a door that a wide cave mouth leads to, seen from the south."""
    for a, b, c, d in ((x0, 0.0, x - w, top), (x + w, 0.0, x1, top), (x - w, h, x + w, top)):
        k.skin([(a, b, z), (c, b, z), (c, d, z), (a, d, z)], [(0, 1, 2), (0, 2, 3)], look, lambda q: np.tile([0, 0, -1.0], (len(q), 1)))


def d05(k, m):
    tunnel(k, m, 1); F = "#ff9a3a"; [frame_(k, z, F if i % 2 == 0 else None) for i, z in enumerate(np.arange(163.2, 217, 5.9))]
    for z, n, x in ((159.302, 1, 13.4), (219.298, -1, 13.4)):                 # both end walls: a curtain for the cart, a door for people
        w = 1.28; nn = (0, 0, n); L = ("rock", "#38b090"); V = [((8.6, 0), (9.2, 0), (9.2, 5.3), (8.6, 5.3)), ((9.2, 3.95), (12.1, 3.95), (12.1, 5.3), (9.2, 5.3)), ((12.1, 3.15), (15.5, 3.15), (15.5, 5.3), (12.1, 5.3)), ((x + w, 0), (15.5, 0), (15.5, 3.15), (x + w, 3.15)), ((12.0, 0), (x - w, 0), (x - w, 3.15), (12.0, 3.15))]
        for q in V:
            if q[1][0] - q[0][0] > 0.02:
                k.skin([(a, b, z) for a, b in q], [(0, 1, 2), (0, 2, 3)], L, lambda c, nn=nn: np.tile(np.array(nn, float), (len(c), 1)))
        k.skin([(9.15, 0, z), (12.12, 0, z), (12.12, 4.0, z), (9.15, 4.0, z)], [(0, 1, 2), (0, 2, 3)], ("rock", "#5a2050"), lambda c, nn=nn: np.tile(np.array(nn, float), (len(c), 1)))      # dark behind the leather
        k.grid(lambda u, v: (u, 0.004 + 0 * u, v), (12.04, 13.4, 14.76), sorted((z - 0.27 * n, z + 0.06 * n)), ("cobble", "#c898b0"), lambda c: np.tile([0, 1.0, 0], (len(c), 1)))          # the doorstep
        curtain(k, z + 0.05 * n, n); torch(k, (12.3, 3.55, z), nn, 0.9, 13, 8); k.block((10.55, 2, z - 0.1 * n), (3.3, 4, 0.1), "wall", "player")
    k.card("sign:2", (13.35, 3.72, 159.4), NORTH, 0.9, 0.9); k.card("sign:2", (13.4, 3.5, 219.2), SOUTH, 0.9, 0.9)
    # station things: helmets on hooks, a drill, a crate with a lunch, ore cars that wait
    [k.T("white", mf.sphere(0.17, 10, 6).scale(1, 0.8, 1).move(14.75, 1.95 - 0.1 * (i % 2), 165.0 + 0.55 * i), c) or k.glow(octa((14.60, 2.0 - 0.1 * (i % 2), 165.0 + 0.55 * i), 0.05), "#fff0a0", 1.2) for i, c in enumerate((RED, GOLD, TEAL, PINK))]; crate(k, 14.45, 168.4, 0, 0.8, 8); barrel(k, 14.5, 171.0, 0, 0.95, "#c83a50"); barrel(k, 14.5, 212.0, 0, 0.95, TEAL); crate(k, 14.45, 208.6, 0, 0.8, -6); amp(k, 14.5, 206.2, 270, 0, 1.1, 1.0, 0.6, "#c83a50", 1); [banner(k, (14.78, 3.35, z), WEST, 1.8, q) for z, q in ((214.6, 1), (176.4, 1))]
    crystals(k, 9.15, 181.0, 0.1, 0.8, 1, "#5af0c0", up=(0.7, 1, 0)); crystals(k, 14.95, 187.0, 0.9, 0.7, 2, "#ff7ac0", up=(-1, 0.5, 0)); crystals(k, 9.2, 196.5, 0.3, 0.7, 3, "#5af0c0", up=(0.7, 1, 0)); wallamp(k, (9.02, 2.0, 190.4), (1, 0.05, 0), 0.62, n=16)
    # the switch: a red lamp to shoot
    k.P(mf.cylinder(0.06, 2.0, 7).move(14.4, 1.0, 200.0), IRON); k.P(mf.cylinder(0.24, 0.12, 14).transform(np.array([[1, 0, 0, 14.4], [0, 0, 1, 2.2], [0, 1, 0, 200.08], [0, 0, 0, 1.0]])), IRON); k.glow(mf.sphere(0.17, 10, 6).move(14.4, 2.2, 200.0), "#ff4a4a", 1.3); k.halo((14.4, 2.2, 199.8), 0.7, "#ff5a4a", 0.4, SOUTH)


def switch(k, z=198.0, x=14.4):
    k.P(mf.cylinder(0.06, 2.0, 7).move(x, 1.0, z), IRON); k.P(mf.cylinder(0.24, 0.12, 14).transform(np.array([[1, 0, 0, x], [0, 0, 1, 2.2], [0, 1, 0, z + 0.08], [0, 0, 0, 1.0]])), IRON); k.glow(mf.sphere(0.17, 10, 6).move(x, 2.2, z), "#ff4a4a", 1.3); k.halo((x, 2.2, z - 0.2), 0.7, "#ff5a4a", 0.4, SOUTH)


def t05a(k, m):
    """Crystals: a piece of night sky under the ground."""
    tunnel(k, m, 11, mid="#4a78e8"); [frame_(k, z, "#ffb050" if i % 3 == 0 else None) for i, z in enumerate((162.4, 170.0, 178.0, 201.0, 208.6, 216.2))]; C = ("#5af0c0", "#6ac8ff", "#ff7ac8", "#c890ff", "#b8ff6a"); q = np.random.default_rng(4)
    for i, z in enumerate((166, 173.5, 181, 184, 187, 190, 193, 196.4, 204.8, 212.4)):
        west = i % 2 == 0; crystals(k, 9.05 if west else 15.0, z, q.uniform(0.1, 1.1), q.uniform(0.75, 1.35), i, C[i % 5], 5, True, (0.8 if west else -0.8, q.uniform(0.5, 1.2), 0), 9)
    for i, z in enumerate((182.5, 188.5, 194.0)):
        crystals(k, 12.4 + 0.8 * sin(i * 2), z, 4.7, 0.8, 20 + i, C[(i + 2) % 5], 4, True, (0.1, -1, 0.1), 8)
    switch(k)


def t05b(k, m):
    """The forge: the east wall is gone, and one looks into the cave in which the amplifiers of the realm were cast."""
    tunnel(k, m, 12, (174.0, 204.0), "#e0683a"); [frame_(k, z, "#ffb050" if i % 2 == 0 else None) for i, z in enumerate((162.4, 168.4, 173.6, 204.8, 210.6, 216.2))]; [boxy(k, (12, 4.75, z), (6.4, 0.3, 0.34), ("planks", "#c87a4a")) for z in (181.5, 189.3, 197.0)]; [boxy(k, (14.85, 2.4, z), (0.34, 4.8, 0.34), ("planks", "#c87a4a")) for z in (181.5, 189.3, 197.0)]
    [k.P(rod((14.85, 1.0, a), (14.85, 1.0, b), 0.05), GOLD) for a, b in ((173.6, 204.8),)]
    k.grid(lambda z, a: (15.0 + 22.0 * np.sin(a) * np.sqrt(np.clip(1 - ((z - 189.3) / 16.2) ** 2, 0, 1)) ** 0.5, 2.0 - 15.5 * np.cos(a), z), np.linspace(173.1, 205.5, 11), np.linspace(0.0, pi, 9), ("rock", "#8a58d0"), lambda c: np.array([20.0, 0, 189.3]) - c, smooth=False)
    k.glow(mf.box(0.02, 0.02, 0.02).move(30, -9, 189), "#ff7a2a", 1.0); L = np.array([(16, 174), (21, 176), (25, 182), (22, 188), (26, 195), (22, 203), (16, 205)], float); k.glow(up_poly([(x - 2.6, -9.0, z) for x, z in L] + [(x + 2.8, -9.0, z) for x, z in L[::-1]]), "#ff8a2a", 1.0); k.glow(up_poly([(x - 1.2, -8.9, z) for x, z in L] + [(x + 1.3, -8.9, z) for x, z in L[::-1]]), "#ffe06a", 1.0); [k.lamp((x, -5.0, z), "#ff7a2a", 220, 26) for x, z in ((21, 180), (23, 197))]; k.lamp((23, 7, 189), "#ffb060", 240, 26); [k.lamp((13.3, 3.7, z), "#ff9a50", 34, 9) for z in (178.0, 185.5, 193.0, 200.5)]; [k.glow(mf.cylinder(0.12, 0.28, 7, True, 0.14).move(12.9, 4.25, z), "#ffb050", 1.2) or k.halo((12.9, 4.25, z - 0.1), 0.95, "#ffb050", 0.42, SOUTH) for z in (181.5, 189.3, 197.0)]
    amp(k, 31.5, 189.3, 270, -9.0, 9.0, 13.0, 4.0, "#8a3a5a", 3, True, False, "#ff8a4a"); k.halo((29.0, -2.0, 189.3), 6.0, "#ff8a3a", 0.35, WEST)
    for z, c in ((179.5, "#c87a4a"), (199.0, "#c87a4a")):                    # casting ladles on chains
        life.chain(k, (22.0, 11.5, z), (22.0, 3.4, z), 0.34, 0.0, IRON, 0.22) if False else k.P(rod((22.0, 12.0, z), (22.0, 3.2, z), 0.10), IRON); k.T("white", mf.lathe([(0.4, 0.0), (1.3, 0.4), (1.6, 1.6), (1.75, 2.4), (1.5, 2.4)], 14).move(22.0, 0.6, z), c); k.glow(mf.cylinder(1.5, 0.05, 14).move(22.0, 2.8, z), "#ffd05a", 1.1); k.halo((21.0, 3.2, z), 2.2, "#ffb04a", 0.4, WEST)
    k.P(mf.box(6.0, 0.4, 1.4).move(20.0, -1.0, 189.3), "#c87a4a"); k.P(mf.box(2.2, 3.4, 2.2).move(23.2, 2.6, 189.3), "#7a6aa8"); k.P(mf.cylinder(0.35, 9, 8).move(23.2, 8.6, 189.3), IRON); k.round_card("cone", (22.05, 2.6, 189.3), WEST, 0.95, 18); switch(k)


def up_poly(P):
    P = np.asarray(P, float); n = len(P) // 2; I = [t for i in range(n - 1) for t in ((i, i + 1, 2 * n - 2 - i), (i, 2 * n - 2 - i, 2 * n - 1 - i))]; return mf.Mesh(P, np.array(I), np.tile([0, 1.0, 0], (len(P), 1)), np.zeros((len(P), 2)))


def t05c(k, m):
    """The seam of loudspeakers: here they grow in the rock."""
    tunnel(k, m, 13, mid="#c860c0"); [frame_(k, z, "#ffb050" if i % 2 == 0 else None) for i, z in enumerate((162.4, 170.6, 179.0, 187.4, 195.8, 204.2, 212.6))]; q = np.random.default_rng(6)
    for i in range(20):
        z = 164.5 + 2.75 * i; west = i % 2 == 0; y = q.uniform(1.0, 2.6); r = q.uniform(0.42, 0.95); wallamp(k, (8.93 if west else 15.07, y, z), (1 if west else -1, 0.08 * (i % 3), 0), r, ((1, 1, 1), (1.2, 0.8, 0.7), (0.8, 1.1, 1.1))[i % 3], ("#e8a050", "#c87a4a", TEAL)[i % 3], 16)
    for i, z in enumerate((174.6, 191.4, 208.2)):
        amp(k, 14.35, z, 262 + 6 * i, -0.12, 1.4, 1.3, 0.9, ("#c83a50", "#1f8a94", "#7a4ad0")[i], 1, True, False, roll=8 - 7 * i); k.P(rod((13.6, 0.0, z + 1.3), (13.9, 1.1, z + 1.5), 0.04), "#d89a58"); k.P(mf.tube([(13.6, 1.0, z + 1.2), (13.88, 1.14, z + 1.5), (14.1, 1.0, z + 1.8)], 0.05, 5), "#c8c0e8")
    for a, b in ((165, 186), (190, 213)):                                    # cables as thick as an arm
        k.P(mf.tube([(9.2, 3.5 - 0.35 * sin((z - a) * 1.1) ** 2, z) for z in np.arange(a, b, 1.6)], 0.09, 6), NIGHT)
    switch(k)


# =============================================================================================== 06 THE ROUND TABLE: a hall that is a record player
def d06(k, m):
    c = m.C6; P0 = lambda r, a, y=0.0: (*[polar(c, r, a)[0]], y, polar(c, r, a)[1])                                                                            # noqa: E731
    # the light: a rose window like a record; its colors fall on the table
    k.round_card("rose", (c[0], 13.6, 264.44), SOUTH, 5.24, 40); k.P(mf.torus(5.3, 0.26, 44, 7).transform(np.array([[1, 0, 0, c[0]], [0, 0, 1, 13.6], [0, 1, 0, 264.45], [0, 0, 0, 1.0]])), GOLD)
    for i in range(20):                                                      # a wreath of small round panes, and the colors on the floor
        a = i * pi / 10; p = (c[0] + 6.05 * cos(a), 13.6 + 6.05 * sin(a), 264.36); col = ("#ff5a6a", "#ffc04a", "#40d8d0", "#9a6aff", "#ff80c8")[i % 5]; k.P(mf.cylinder(0.62, 0.16, 12).transform(np.array([[1, 0, 0, p[0]], [0, 0, 1, p[1]], [0, 1, 0, p[2]], [0, 0, 0, 1.0]])), GOLD); k.glow(mf.cylinder(0.46, 0.04, 12).transform(np.array([[1, 0, 0, p[0]], [0, 0, 1, p[1]], [0, 1, 0, p[2] - 0.10], [0, 0, 0, 1.0]])), col, 1.15)
    wash(k, (c[0], 13.6, 263.9), 9.0, "#ff90c0", 0.34, SOUTH); wash(k, (c[0], 13.6, 263.6), 5.0, "#ffe0a0", 0.40, SOUTH)
    for r0, r1, n in ((0.10, 0.34, 10), (0.40, 0.70, 20), (0.76, 1.0, 20)):
        for i in range(n):
            t = np.linspace(i, i + 0.84, 4) * 2 * pi / n; P = np.concatenate([np.stack([c[0] + 5.6 * r * np.cos(t), np.full(4, 0.075), 253.4 + 6.4 * r * np.sin(t)], 1) for r in (r0, r1)]); I = np.array([q_ for u in range(3) for q_ in ((u, u + 1, 5 + u), (u, 5 + u, 4 + u))]); me = mf.Mesh(P, I, np.tile([0, 1.0, 0], (8, 1)), np.zeros((8, 2))); T = P[I]; me = mf.Mesh(P, np.where((np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])[:, 1] < 0)[:, None], I[:, ::-1], I), np.tile([0, 1.0, 0], (8, 1)), np.zeros((8, 2))); me.C[:, :3] = np.float32(rgb(("#ff4a6a", "#ffb03a", "#30d0c8", "#8a5aff", "#ff70c0")[i % 5])); me.C[:, 3] = 0.42; k.B("beam", me)
    for dx, col, tx, a in ((-2.6, "#ff6a8a", 6.5, 0.15), (0.0, "#ffd070", 12.0, 0.20), (2.6, "#50e0d8", 17.5, 0.15)):
        k.light_beam((c[0] + dx, 13.0, 262.4), (tx, 0.2, c[1] - 2.0), 2.4, 3.6, col, a, 0.015); k.lamp((c[0] + dx * 2, 9.0, 256.0), col, 60, 22, aim=(tx - c[0] - dx * 2, -9.0, c[1] - 258.0), half=38)
    # twelve pillars with crowns of gold, ribs that meet in the middle, ten windows with players in them
    for i in range(12):
        a = 15 + 30 * i; x, z = polar(c, 21.7, a); round_wall(k, x, z, 0, 16.2, 0.85, ("ashlar", "#a898f0"), 10, 6); art.lathe_wall(k, x, z, [(1.35, 0.0), (1.35, 0.7), (0.9, 1.1)], ("ashlar", "#c0b0ff"), 10); k.T("white", mf.lathe([(0.86, 15.6), (1.15, 16.2), (1.45, 16.9), (1.45, 17.3), (0.9, 17.3)], 12).move(x, 0, z), GOLD); k.block((x, 2.5, z), (1.9, 5, 1.9), "stone pillar")
        p = [P0(21.6, a, 17.2), P0(17.0, a, 20.3), P0(10.0, a, 22.4), P0(5.2, a, 23.0)]; k.P(mf.tube(p, 0.30, 6, False), GOLD); inner(k, p, 0.30)
    for i in range(12):
        a = 30 * i; n = (-sin(math.radians(a)), 0, -cos(math.radians(a)))
        if i in (0,):
            continue
        x, y, z = P0(22.12, a, 12.0)
        if i != 6:
            k.card("lancet:%d" % (i % 3), (x, 11.6, z), n, 2.7, 8.1); s = np.array([n[2], 0, -n[0]]); [k.P(mf.box(0.24, 8.4, 0.3).transform(life.frame(tuple(np.array([x, 11.6, z]) + s * u * 1.46), n)), GOLD) for u in (-1, 1)]; k.P(mf.box(3.3, 0.35, 0.8).transform(life.frame((x, 7.4, z), n)), "#c0b0ff"); col = ("#ffa050", "#6a8aff", "#ff70c8")[i % 3]; k.halo((x + n[0] * 0.5, 11.6, z + n[2] * 0.5), 4.6, col, 0.22, n); k.lamp(P0(18.5, a, 9.0), col, 46, 15)
        else:
            k.round_card("shield:0", (x, 9.0, z), n, 2.0, 26); [banner(k, (x + s * 3.6, 12.0, z), n, 7.0, 0 if s < 0 else 2) for s in (-1, 1)]
        if i in (2, 4, 8, 10):
            banner(k, (x + n[0] * 0.1, 6.9, z + n[2] * 0.1), n, 5.2, i // 2)
        if i in (3, 9):
            k.card("tapestry", (x + n[0] * 0.1, 4.7, z + n[2] * 0.1), n, 7.6, 3.8)
    # the plate: rings of light that show the speed, a groove of gold, the foot of the tone arm
    ring = lambda r0, r1, y, col, mat=None, a0=0, a1=2 * pi, n=48: (k.glow if mat else k.P)(annulus(c, r0, r1, y, a0, a1, n), col)                                  # noqa: E731
    ring(4.35, 7.4, 0.03, "#5a2a6a"); ring(4.35, 4.6, 0.05, GOLD); ring(7.3, 7.6, 0.05, GOLD); ring(10.6, 10.75, 0.04, GOLD); ring(18.2, 18.45, 0.04, GOLD)
    for j, (r, n) in enumerate(((5.1, 36), (5.95, 44), (6.8, 52))):
        [k.glow(annulus(c, r - 0.20, r + 0.20, 0.06, a, a + 2 * pi / n * 0.42, 2), ("#ffd070", "#ff9a6a", "#ff70a8")[j], 1.0) for a in np.arange(n) * 2 * pi / n]
    ax_, az = c[0] + 14.0, c[1]; k.T("white", mf.lathe([(1.7, 0), (1.7, 0.5), (1.25, 0.75), (0.75, 1.0), (0.65, 2.3), (0.9, 2.6), (0.4, 2.8)], 18).move(ax_, 0, az), "#d8c8ff"); [k.P(mf.torus(r, 0.08, 20, 6).move(ax_, y, az), GOLD) for r, y in ((1.7, 0.5), (0.76, 1.05), (0.9, 2.6))]; k.block((ax_, 1.3, az), (2.4, 2.6, 2.4), "metal foot")
    # a wheel of candles as wide as the table
    [k.hollow((P0(4.4, a)[0] - 0.62, 16.1, P0(4.4, a)[2] - 0.62), (P0(4.4, a)[0] + 0.62, 16.75, P0(4.4, a)[2] + 0.62)) for a in range(0, 360, 12)]
    y = 16.4; k.P(mf.torus(4.4, 0.20, 36, 7).move(c[0], y, c[1]), "#c87a4a"); k.P(mf.torus(4.4, 0.08, 36, 5).move(c[0], y + 0.24, c[1]), GOLD); [k.P(rod((c[0], y, c[1]), P0(4.4, a, y), 0.10), "#c87a4a") for a in np.arange(6) * 60]; [k.P(rod(P0(4.4, a, y), (c[0], 23.0, c[1]), 0.05), IRON) for a in np.arange(3) * 120]; k.round_card("shield:3", (c[0], y - 0.3, c[1]), (0, -1, 0), 1.3, 20)
    for a in np.arange(12) * 30 + 15:
        x, _, z = P0(4.4, a); k.P(mf.cylinder(0.16, 0.7, 8).move(x, y + 0.6, z), BONE); k.glow(mf.cylinder(0.17, 0.6, 6, False, 0.01).move(x, y + 1.25, z), "#ffd060", 1.2)
    k.halo((c[0], y + 1.0, c[1]), 6.0, "#ffb84a", 0.22, SOUTH); k.lamp((c[0], y - 2.0, c[1]), "#ffd090", 190, 34)
    # cover: cabinets and benches the last feast left behind; the stone for THE AXE OF AXES
    for i, a in enumerate((30, 75, 135, 215, 285, 330)):
        x, _, z = P0(14.3, a); w = (a + 180) % 360
        if i % 2 == 0:
            amp(k, x, z, w, 0, 2.3, 1.12, 0.9, ("#c83a50", "#1f8a94", "#7a4ad0")[i // 2], 2)
        else:
            with k.here(x, z, w, 0.0):
                k.P(mf.box(2.6, 1.05, 0.16).move(0, 0.55, 0), "#c87a4a"); [k.P(mf.box(2.5, 0.06, 0.04).move(0, y, 0.10), "#7a3a2a") for y in (0.38, 0.72)]; [k.P(mf.box(0.14, 0.14, 0.8).move(u, v, -0.45), "#a8622e") for u in (-1.1, 1.1) for v in (0.2, 0.92)]; k.block((0, 0.55, -0.2), (2.6, 1.1, 0.7), "wood bench"); goblet(k, 1.6, -0.5, 0.0, 0.7, roll=0)
    d = k.cur.marks.get("axe"); x, z = (d["x"], d["z"]) if d else (12.0, 257.0); art.lathe_wall(k, x, z, [(2.6, 0), (2.6, 0.24)], ("slabs", "#e8c8e0"), 20); k.P(annulus((x, z), 0, 2.58, 0.245), "#c86a90"); k.block((x, 0.12, z), (3.7, 0.24, 3.7), "stone step"); k.P(mf.torus(2.6, 0.07, 28, 5).move(x, 0.24, z), GOLD); k.halo((x, 1.3, z - 0.2), 1.8, "#ffe080", 0.30, SOUTH); k.lamp((x, 3.4, z - 1.2), "#ffe0a0", 22, 7)
    [torch(k, (P0(20.6, a)[0], 3.4, P0(20.6, a)[2]), (-sin(math.radians(a)), 0, -cos(math.radians(a))), 1.6, 34, 13) for a in (165, 195, 15, 345, 75, 285, 105, 255)]
    for i, a in enumerate((91, 113, 247, 269)):
        x, _, z = P0(19.4, a); feast(k, x, z, (a + 180) % 360, i)
    for a in (142, 218):                                                     # towers of cabinets left and right of the door
        x, _, z = P0(19.6, a); [amp(k, x, z, (a + 180) % 360 + 3 * i, 2.35 * i, 3.0 - 0.3 * i, 2.3, 1.8 - 0.2 * i, ("#c83a50", "#7a4ad0", "#1f8a94")[i], 2 - (i == 2), solid=i == 0) for i in range(3)]


def feast(k, x, z, yaw, seed):
    """A table of the last feast: cloth, goblets, candles, something under a lid."""
    with k.here(x, z, yaw, 0.0):
        q = np.random.default_rng(seed); cl = (TEAL, "#ff8ab8", "#ffb050", TEAL)[seed % 4]; k.P(mf.box(4.5, 0.10, 1.15).move(0, 0.92, 0), "#c87a4a"); k.P(mf.box(4.2, 0.03, 0.62).move(0, 0.985, 0), cl); [k.P(mf.box(0.62, 0.42, 0.03).move(u, 0.78, 0.585), cl) for u in (-1.6, 0, 1.6)]; [k.P(art.fan_([(u - 0.31, 0.57, 0.60), (u + 0.31, 0.57, 0.60), (u, 0.36, 0.60)]), cl) for u in (-1.6, 0, 1.6)]
        [k.P(mf.box(0.16, 0.88, 0.9).move(u, 0.44, 0), "#8a4a5a") for u in (-1.85, 1.85)]; k.P(mf.box(3.9, 0.10, 0.36).move(0, 0.48, 1.05), "#d89a58"); [k.P(mf.box(0.10, 0.44, 0.30).move(u, 0.22, 1.05), "#8a4a5a") for u in (-1.6, 1.6)]
        for u in (-1.75, -0.75, 0.85, 1.85):
            goblet(k, 0, 0, 0, 0.0001) if False else k.T("white", mf.lathe([(0.09, 1.0), (0.03, 1.05), (0.03, 1.16), (0.11, 1.24), (0.12, 1.38), (0.10, 1.38), (0.02, 1.22)], 9).move(u, 0, q.uniform(-0.3, 0.3)), GOLD)
        k.P(mf.sphere(0.36, 14, 7).scale(1.2, 0.85, 1).move(0.05, 1.03, 0), "#d8c8ff"); k.P(mf.sphere(0.07, 8, 6).move(0.05, 1.37, 0), GOLD); k.P(mf.cylinder(0.55, 0.03, 18).move(0.05, 1.01, 0), GOLD)
        for u in (-1.25, 1.35):
            k.P(rod((u, 1.0, 0), (u, 1.42, 0), 0.03), GOLD); k.P(rod((u - 0.22, 1.34, 0), (u + 0.22, 1.34, 0), 0.025), GOLD); [k.P(mf.cylinder(0.035, 0.2, 6).move(u + v, 1.46, 0), BONE) or k.glow(mf.cylinder(0.045, 0.16, 5, False, 0.004).move(u + v, 1.64, 0), "#ffd060", 1.2) for v in (-0.22, 0, 0.22)]; k.halo((u, 1.62, 0.1), 0.7, "#ffb84a", 0.35, (0, 0, 1)); k.lamp((u, 1.75, 0.2), "#ffb860", 9, 6)
        k.block((0, 0.5, 0), (4.5, 1.0, 1.15), "wood table"); k.block((0, 0.26, 1.05), (3.9, 0.52, 0.36), "wood bench")


def annulus(c, r0, r1, y, a0=0.0, a1=2 * pi, n=32):
    A = np.linspace(a0, a1, n + 1); P = np.concatenate([np.stack([c[0] + r * np.sin(A), np.full(n + 1, y), c[1] + r * np.cos(A)], 1) for r in (r0, r1)]); I = np.array([t for i in range(n) for t in ((i, n + 1 + i, n + 2 + i), (i, n + 2 + i, i + 1))]); T = P[I]; bad = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])[:, 1] < 0; I = np.where(bad[:, None], I[:, ::-1], I); return mf.Mesh(P, I, np.tile([0, 1.0, 0], (len(P), 1)), np.zeros((len(P), 2)))


# =============================================================================================== 07 SPELLING BEE: a tower of books, a pot of lime light
def d07(k, m):
    x0, x1, z0, z1 = 7.5, 16.5, 264.732, 273.732; W2 = ("planks", "#d8905a"); c = (12.0, 269.23)
    # shelves that climb the walls: a stair of planks winds up through the books, a candle on every fourth
    path = [(x1 - 0.55, z, WEST) for z in np.arange(266.2, 273, 1.05)] + [(x, z1 - 0.55, SOUTH) for x in np.arange(15.4, 8, -1.05)] + [(x0 + 0.55, z, EAST) for z in np.arange(272.6, 265, -1.05)] + [(x, z0 + 0.55, NORTH) for x in np.arange(8.6, 16, 1.05)]
    for i in range(34):
        x, z, n = path[i % len(path)]; y = 4.3 + 0.30 * i; w = 0 if abs(n[2]) else 90; boxy(k, (x, y, z), (0.98, 0.12, 1.1), W2, w)
        if i % 4 == 1:
            k.P(mf.cylinder(0.07, 0.30, 8).move(x + n[0] * 0.3, y + 0.21, z + n[2] * 0.3), BONE); k.glow(mf.cylinder(0.06, 0.22, 6, False, 0.01).move(x + n[0] * 0.3, y + 0.47, z + n[2] * 0.3), "#ffd060", 1.2); k.halo((x + n[0] * 0.35, y + 0.45, z + n[2] * 0.35), 0.6, "#ffb84a", 0.35, n)
            if i % 8 == 1:
                k.lamp((x + n[0] * 0.7, y + 0.8, z + n[2] * 0.7), "#ffb060", 9, 6)
    # the cauldron: lime light from below
    x, z = 11.2, 271.6; k.T("white", mf.lathe([(0.35, 0.22), (0.80, 0.40), (0.98, 0.78), (0.90, 1.08), (1.02, 1.20), (0.86, 1.20), (0.80, 1.05)], 18).move(x, 0, z), "#5a4a80"); k.round_card("brew", (x, 1.08, z), (0, 1, 0), 0.84, 20); [k.P(mf.cylinder(0.08, 0.35, 7).move(x + 0.6 * sin(a), 0.17, z + 0.6 * cos(a)), IRON) for a in np.arange(3) * 2.094]; [k.P(octa((x + 1.0 * sin(a), 0.80, z + 1.0 * cos(a)), 0.09), GOLD) for a in np.arange(8) * pi / 4]; k.block((x, 0.6, z), (1.7, 1.2, 1.7), "metal cauldron"); k.halo((x, 1.5, z), 1.7, "#b8ff5a", 0.40, SOUTH); k.lamp((x, 1.9, z - 0.1), "#b0ff50", 34, 8.5); k.glow(mf.cylinder(0.45, 0.25, 7, False, 0.1).move(x, 0.10, z), "#ff8a3a", 1.0)
    q = np.random.default_rng(3); [k.glow(mf.sphere(r, 8, 6).move(x + q.uniform(-0.6, 0.6), y, z + q.uniform(-0.6, 0.3)), ("#d8ff8a", "#a8ff5a")[i % 2], 1.0) for i, (r, y) in enumerate(((0.14, 1.25), (0.09, 1.6), (0.12, 2.1), (0.06, 2.5), (0.08, 3.1), (0.05, 3.8)))]; k.P(rod((x + 0.5, 0.9, z - 0.3), (x + 1.15, 2.1, z - 0.55), 0.045), "#c87a4a")
    # shelves for potions
    for x, n, zz in ((16.2, WEST, 267.4), (7.8, EAST, 270.6)):
        [k.P(mf.box(0.62, 0.08, 4.1).move(x, y, zz), "#d8905a") for y in ((1.12, 1.67, 2.22) if x > 12 else (1.12, 1.75))]; [k.P(mf.box(0.62, 1.35, 0.08).move(x, 1.72, zz + s * 2.05), "#a8622e") for s in (-1, 1)]; k.block((x, 1.12, zz), (0.62, 0.08, 4.1), "wood shelf"); k.P(mf.box(0.05, 1.3, 4.1).move(x - n[0] * 0.30, 1.72, zz), "#5a2a6a")
    for i, (y, z, col) in enumerate(((1.16, 269.2, PINK), (1.16, 269.9, "#6ac8ff"), (1.16, 270.7, "#a8ff5a"), (1.16, 271.5, "#ffb04a"), (1.79, 269.4, "#c890ff"), (1.79, 270.3, "#a8ff5a"), (1.79, 271.2, PINK), (1.79, 271.9, "#6ac8ff"))):     # empty, dusty, only to look at
        k.T("white", mf.lathe([(0.10, 0), (0.14, 0.10), (0.05, 0.24), (0.05, 0.34), (0.07, 0.36)], 9).move(7.85, y, z), col)
    # the hive of the bees under the roof, honey and light
    x, z = 12.0, 269.2; k.hollow((x - 1.45, 10.4, z - 1.45), (x + 1.45, 14.7, z + 1.45)); k.T("white", mf.lathe([(0.25, 10.9), (0.95, 11.2), (1.35, 11.9), (1.45, 12.6), (1.25, 13.4), (0.75, 14.1), (0.15, 14.6)], 16).move(x, 0, z), "#f4b03c"); [k.P(mf.torus(r, 0.11, 20, 6).move(x, y, z), "#d8862a") for r, y in ((1.12, 11.5), (1.42, 12.2), (1.42, 12.9), (1.08, 13.6))]; k.glow(mf.sphere(0.42, 12, 8).move(x, 10.95, z), "#ffe070", 1.1); k.halo((x, 11.2, z), 2.4, "#ffd050", 0.38, (0, -1, 0)); k.lamp((x, 9.9, z), "#ffc850", 46, 11); k.P(rod((x, 14.5, z), (x, 16.0, z), 0.12), "#a8622e"); [k.glow(mf.cylinder(0.05, h, 6, False, 0.10).move(x + u, 10.9 - h / 2, z + v), "#ffb83a", 1.0) for u, v, h in ((0.4, 0.2, 0.9), (-0.3, 0.4, 0.6), (0.1, -0.5, 1.2))]
    d = k.cur.marks; [bell(k, (d["bell%d" % i]["x"], d["bell%d" % i]["y"] - k.cur.y + 0.55, d["bell%d" % i]["z"]), 0.62, (GOLD, PINK, TEAL)[i - 1], 3.0) for i in (1, 2, 3) if "bell%d" % i in d]
    # a book that reads itself, a round window with the moon in it, a lectern
    with k.here(9.0, 266.0, 45, 2.6, 0, 0):
        [k.P(mf.box(0.72, 0.09, 0.95).transform(np.array([[cos(s * 0.3), -sin(s * 0.3), 0, s * 0.36], [sin(s * 0.3), cos(s * 0.3), 0, 0.08], [0, 0, 1, 0], [0, 0, 0, 1.0]])), BONE) for s in (-1, 1)]; k.P(mf.box(1.5, 0.05, 1.05).move(0, -0.04, 0), "#7a3ac0"); [k.halo((0, 0.2, 0.6), 1.0, "#c890ff", 0.3, NORTH)]
    k.round_card("moon", (7.56, 8.6, 268.0), EAST, 0.95, 24, mat="cut") if False else k.card("lit:0", (7.56, 7.4, 268.2), EAST, 1.7, 1.9); banner(k, (16.44, 6.9, 271.0), WEST, 2.6, 3); k.card("runestone:0", (12.6, 3.35, 273.66), SOUTH, 1.0, 1.0); k.card("rune:0", (12.6, 3.35, 273.62), SOUTH, 0.8, 0.8); k.halo((12.6, 3.35, 273.5), 0.9, "#50f0e0", 0.3, SOUTH); k.lamp((9.0, 3.4, 266.6), "#c070ff", 15, 7); k.lamp((14.8, 3.0, 266.4), "#ff80d0", 9, 6)
    k.P(mf.cylinder(0.05, 1.05, 8).move(15.6, 0.52, 272.2) if False else mf.cylinder(0.34, 0.9, 12, True, 0.02).move(8.3, 2.2, 272.9), "#5a3ad0"); k.P(mf.cylinder(0.56, 0.05, 16).move(8.3, 1.77, 272.9), "#5a3ad0"); k.P(mf.cylinder(0.10, 1.75, 8).move(8.3, 0.87, 272.9), "#a8622e"); [k.P(octa((8.3 + 0.24 * sin(a), 2.1 + 0.12 * i, 272.9 - 0.24), 0.06), GOLD) for i, a in enumerate((-0.4, 0.4, 0.0))]


# =============================================================================================== 08 DRAGON ALONG: a canyon of organ pipes
PIPES = ("#f07ac8", "#b070f0", "#7a78f4", "#ff9080", "#f4b850", "#48c0d8")


def rank(k, side, z0, z1, seed, low=-34.0, lit=True, x0=14.5, hi=(6, 24)):
    """One wall of the canyon: three rows of pipes, the front one with mouths, faces and lamps."""
    q = np.random.default_rng(seed); z = z0
    while z < z1 - 0.4:
        r = float(q.choice([0.8, 1.1, 1.5, 2.0])); r = min(r, (z1 - z) / 2); z += r; x = 12 + side * (x0 + r + q.uniform(0, 0.8)); top = q.uniform(*hi) * (0.8 + 0.2 * r); c = PIPES[int(q.integers(6))]; pipe(k, x, z, low, top, r, c, q.uniform(-5, 4), 10 if r > 1 else 8, toward=(12, z)); z += r + 0.08
    for row, (dx, k0, k1, dim) in enumerate(((4.8, 14, 30, 0.80), (9.5, 24, 44, 0.62))):
        z = z0
        while z < z1 - 0.8:
            r = float(q.choice([1.6, 2.2, 2.9])) + row * 0.5; r = min(r, (z1 - z) / 2); z += r; pipe(k, 12 + side * (x0 + dx + r), z, low + 4, q.uniform(k0, k1), r, PIPES[int(q.integers(6))], None, 8, dim); z += r


def t08a(k, m):
    """The choir: chests with faces that sing, pipes above them."""
    [rank(k, s, 274.3, 334.2, 21 + s) for s in (-1, 1)]
    for i, (s, z) in enumerate(((-1, 284), (1, 291), (-1, 302), (1, 309), (-1, 320), (1, 326))):
        x = 12 + s * 13.9; k.P(mf.box(2.0, 7.2, 4.2).move(x + s * 0.4, 0.4, z), "#b888e8"); k.card("horns", (x - s * 0.64, 0.4, z), (-s, 0, 0), 3.4, 6.8); k.P(mf.box(2.6, 0.5, 4.8).move(x + s * 0.4, 4.2, z), GOLD); boxy(k, (x + s * 0.2, -3.5, z), (3.0, 0.7, 5.0), SLAB); k.halo((x - s * 0.9, -0.9, z), 2.2, "#ff8ac8", 0.25, (-s, 0, 0)); k.lamp((x - s * 2.6, 0.5, z), "#ff90c8", 40, 11)


def t08b(k, m):
    """Bridges to fly under, lanterns on them; a village lives on the pipes."""
    [rank(k, s, 274.3, 334.2, 31 + s) for s in (-1, 1)]
    for i, (z, y) in enumerate(((288, 12.5), (306, 14.0), (324, 12.8))):
        T = np.linspace(-1, 1, 9); U = lambda t, y=y: y + 2.6 * (1 - t * t)                                                                                      # noqa: E731
        k.grid(lambda t, u: (12 + 16.0 * t, U(t) + 0 * u, z + u), T, (-1.1, 1.1), SLAB, lambda c: np.tile([0, 1.0, 0], (len(c), 1)), smooth=False); k.grid(lambda t, u: (12 + 16.0 * t, U(t) - 0.6 - 1.4 * t ** 4 + 0 * u, z + u), T, (-1.1, 1.1), LIL, lambda c: np.tile([0, -1.0, 0], (len(c), 1)), smooth=False)
        for s in (-1, 1):
            k.grid(lambda t, v, s=s: (12 + 16.0 * t, U(t) + 0.9 - v * (1.5 + 1.4 * t ** 4), z + s * 1.1 + 0 * t), T, (0, 1), LIL, lambda c, s=s: np.tile([0, 0, float(s)], (len(c), 1)), smooth=False)
        for t in (-0.75, -0.25, 0.25, 0.75):
            x, yy = 12 + 16 * t, U(t) - 0.6; k.P(rod((x, yy, z), (x, yy - 1.0, z), 0.04), NIGHT); k.glow(mf.cylinder(0.26, 0.55, 8, True, 0.34).move(x, yy - 1.3, z), "#ffd070", 1.2); k.halo((x, yy - 1.3, z - 0.2), 1.3, "#ffb84a", 0.35, SOUTH)
        k.lamp((12, y + 0.4, z), "#ffc070", 46, 14); banner(k, (12, U(0) + 0.3, z - 1.16), SOUTH, 5.0, i)
    for i, (s, z, y) in enumerate(((-1, 280, 2), (1, 297, 4), (-1, 299, -3), (1, 315, 0), (-1, 331, 3))):
        x = 12 + s * 14.6; round_wall(k, x, z, y, y + 3.4, 1.7, LILT, 9, 2); roof(k, x, z, y + 3.4, 1.7, 3.6, ("scales", (RED, TEAL, "#ff9a4a")[i % 3]), 9, None, 0.4); k.card("lit:%d" % (i % 3), (x - s * 1.72, y + 1.8, z), (-s, 0, 0), 1.3, 1.5); art.lathe_wall(k, x, z, [(0.3, y - 2.4), (1.8, y)], LIL, 9); k.halo((x - s * 2.0, y + 1.8, z), 1.5, "#ffc060", 0.3, (-s, 0, 0))


def t08c(k, m):
    """Bells as big as houses, and falls of light."""
    [rank(k, s, 274.3, 334.2, 41 + s) for s in (-1, 1)]
    for i, (s, z, y, r) in enumerate(((-1, 286, 11.5, 4.2), (1, 303, 13.0, 5.0), (-1, 321, 12.0, 4.6))):
        x = 12 + s * 11.2; k.P(mf.beam((12 + s * 22, y + 0.6, z), (x - s * 2.0, y + 0.6, z), 0.8), "#a8622e"); bell(k, (x, y, z), r, (GOLD, "#ff9ad0", "#80e0d8")[i], 0.6); k.lamp((x - s * 4, y - 3, z), "#ffd080", 60, 13)
    for s, z in ((1, 281), (-1, 303), (1, 326)):                             # falls: threads of light between the pipes
        x = 12 + s * 14.0; [k.glow(art.fan_([(x + 0.02 * j, 16 - j, z + 0.55 * j - 1.1), (x + 0.02 * j, 16 - j, z + 0.55 * j - 0.75), (x - s * 0.4, -34, z + 0.7 * j - 1.2), (x - s * 0.4, -34, z + 0.7 * j - 1.7)]), ("#8ae8ff", "#d8fbff", "#6ac8f0", "#b0f4ff", "#8ae8ff")[j], 0.95) for j in range(5)]; k.lamp((x - s * 2.5, 2, z), "#80e0ff", 36, 11)


def d08(k, m):
    rank(k, -1, 284.5, 322.5, 51, x0=15.5); rank(k, 1, 284.5, 322.5, 53, x0=15.5)
    # behind the balcony: the tower one comes out of
    L8, zz = ("ashlar", "#e0b0f0"), 274.22
    for q_ in (((3.0, -34), (24.5, -34), (24.5, 0), (3.0, 0)), ((3.0, 0), (13.3, 0), (13.3, 3.2), (3.0, 3.2)), ((15.9, 0), (24.5, 0), (24.5, 3.2), (15.9, 3.2)), ((3.0, 3.2), (24.5, 3.2), (24.5, 17), (3.0, 17))):
        a, b = q_[0], q_[2]; k.grid(lambda u, v, a=a, b=b: (a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * v, zz + 0 * u), np.linspace(0, 1, max(2, int((b[0] - a[0]) / 2.6) + 1)), np.linspace(0, 1, max(2, int((b[1] - a[1]) / 2.8) + 1)), L8, lambda c: np.tile([0, 0, 1.0], (len(c), 1)), uv=lambda u, v, a=a, b=b: (a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * v), smooth=False)
    boxy(k, (13.75, 17.2, 274.0), (22.5, 0.6, 1.6), LILT); [boxy(k, (x, 18.1, 274.5), (1.6, 1.3, 0.5), L8, 0, LILT) for x in np.arange(6.6, 22, 2.86)]
    for x, h, c in ((3.0, 20.0, TEAL), (24.6, 24.0, RED)):
        round_wall(k, x, 273.6, -34, h, 3.1, L8, 14); round_wall(k, x, 273.6, h - 1.4, h, 3.5, LILT, 14, 2); roof(k, x, 273.6, h, 3.5, 8.6, ("scales", c), 14, GOLD); [k.card("lit:%d" % (i % 3), (x + (1.0 if x < 10 else -1.0), 2.2 + 5.6 * i, 273.6 + 2.98), NORTH, 1.3, 1.6) for i in range(3)]
    for s in (-1, 1):
        x = 14.6 + s * 1.85; boxy(k, (x, 1.7, 274.45), (0.7, 3.4, 0.5), LILT); torch(k, (x + s * 1.3, 2.7, 274.25), NORTH, 1.3, 26, 12)
    boxy(k, (14.6, 3.65, 274.5), (5.0, 0.6, 0.6), LILT); k.card("sign:1", (14.6, 5.0, 274.3), NORTH, 1.7, 1.7); [wallamp(k, (x, 9.6, 274.24), NORTH, 1.7) for x in (9.6, 19.6)]; [banner(k, (x, 13.6 if q == 9 else 8.2, 274.25), NORTH, 5.2, q) for x, q in ((7.2, 3), (21.4, 2))]; k.round_card("shield:2", (14.6, 9.9, 274.36), NORTH, 1.9, 24)
    [firebowl(k, x, 281.6, 1.3, power=22, reach=12) for x in (11.0, 20.0)]; k.P(mf.cylinder(0.07, 1.1, 8).move(16.6, 0.55, 281.2), GOLD); [k.P(rod((16.6, 1.0, 281.2), (16.6 + s * 0.4, 1.25, 281.2), 0.04), "#c83a50") for s in (-1, 1)]
    # ahead: HOARD ROCK's mouth, a gate in the mountain
    round_door(k, 9.0, 334.2, 3.6, 14.4, 5.0, ("rock", "#a83a78"))
    q = np.random.default_rng(9); RK = ("rock", "#7a6ae0"); RF = ("rock", "#ff8aa0")
    U = np.linspace(-1, 1, 15); V = np.linspace(0, 1, 8); J_ = q.uniform(-1.2, 1.2, (15, 8)); hole = lambda x, y: abs(x - 9.0) < 1.6 and y < 3.3                                                       # noqa: E731
    X = np.array([[(12 + 34 * u, -30 + 62 * v * (1 - 0.35 * abs(u) ** 2) + 0.4 * J_[i, j], 334.0 - 6.0 * abs(u) ** 1.5 - 2.2 * sin(pi * v) * abs(u) - abs(J_[i, j]) * (1.5 if abs(12 + 34 * u - 9) > 11.5 else 0)) for j, v in enumerate(V)] for i, u in enumerate(U)]); P = X.reshape(-1, 3); w = (P[:, 0] > -4) & (P[:, 0] < 28) & (P[:, 1] < 20); P[w, 2] = np.minimum(P[w, 2], 334.3); I = []           # room 09 begins at z 334.73: nothing of the mountain may stand in it
    for i in range(14):
        for j in range(7):
            s = i * 8 + j; I += [(s, s + 8, s + 9), (s, s + 9, s + 1)]
    for i in range(14):
        for j in range(7):
            q_ = P[[i * 8 + j, i * 8 + j + 1, i * 8 + j + 8, i * 8 + j + 9]]; k.hollow((q_[:, 0].min(), q_[:, 1].min() - 0.1, q_[:, 2].min()), (q_[:, 0].max(), q_[:, 1].max() + 0.1, 334.6 if q_[:, 0].max() > 0 and q_[:, 0].min() < 24 and q_[:, 1].min() < 6 else 341.0))
    T = P[np.array(I)]; lo, hi = T.min(1), T.max(1); near = (lo[:, 0] < 21) & (hi[:, 0] > -1) & (lo[:, 1] < 9) & (hi[:, 1] > -1); k.skin(P, np.array(I)[~near], RK, lambda c: np.array([12, 0, 300.0]) - c)
    [boxy(k, (x, y, 333.5), (w, h, 1.0), RF, a) for x, y, w, h, a in ((-1.5, 5.5, 14.0, 16, 3), (18.6, 5.5, 14.0, 16, -3))]; boxy(k, (9.0, 9.2, 333.7), (9.0, 11.6, 1.2), RF)
    k.glow(mf.torus(3.5, 0.10, 30, 5).transform(np.array([[1, 0, 0, 9.0], [0, 0, 1, 1.6], [0, 1, 0, 334.3], [0, 0, 0, 1.0]])), "#ffb04a", 1.1) if False else None
    for x, h in ((4.9, 3.4), (6.5, 2.3), (7.8, 1.8), (9.0, 1.5), (10.2, 1.8), (11.5, 2.3), (13.1, 3.4)):  # teeth over the gate, two eyes, nostrils that glow
        k.P(mf.cylinder(0.72, h, 7, True, 0.02).rotate(180, 0, 0).move(x, 6.9 - h / 2, 332.7), BONE)
    for s in (-1, 1):
        k.glow(mf.sphere(1.7, 16, 10).scale(1, 0.62, 0.35).move(9 + s * 3.9, 11.0, 332.95), "#ffe04a", 1.15); k.P(mf.sphere(0.62, 10, 7).scale(0.5, 1.5, 0.4).move(9 + s * 3.7, 11.0, 332.4), NIGHT); wash(k, (9 + s * 3.9, 11.0, 332.2), 4.0, "#ffb04a", 0.42, SOUTH); boxy(k, (9 + s * 4.1, 12.5, 332.5), (4.4, 0.9, 1.4), RK, 0, roll=-14 * s) if False else k.P(mf.beam((9 + s * 1.7, 11.5, 332.5), (9 + s * 6.3, 13.4, 332.5), 0.85), "#6a4ad0"); k.glow(mf.sphere(0.42, 10, 6).scale(1, 0.7, 0.4).move(9 + s * 1.3, 8.4, 333.0), "#ff5a3a", 1.1); wash(k, (9 + s * 1.3, 8.4, 332.6), 1.3, "#ff6a3a", 0.4, SOUTH); firebowl(k, 9 + s * 4.0, 332.0, 1.3, power=26, reach=13); k.P(mf.tube([(9 + s * 6.0, 13.5, 335.2), (9 + s * 8.0, 17.5, 334.6), (9 + s * 7.4, 22.0, 334.0), (9 + s * 5.4, 25.0, 333.4)], 0.9, 8), BONE) if False else life.smoothed(k, [(9 + s * 5.0, 14.0, 332.8), (9 + s * 9.4, 17.5, 331.4), (9 + s * 10.4, 23.0, 330.6), (9 + s * 7.6, 28.5, 330.0)], [1.7, 1.35, 0.8, 0.08], BONE, 8)
    q = np.random.default_rng(12)
    for x, y in ((-8.0, 14.0), (-8.6, 9.6), (-8.2, 5.0), (-7.8, 0.4), (-4.6, 14.6), (0.4, 15.6), (17.6, 15.4), (22.4, 14.6), (25.4, 13.4), (26.0, 8.8), (25.6, 4.0), (25.0, -0.4)):      # the face grows out of the rock
        w = q.uniform(4.4, 6.0); t = q.uniform(0.3, 1.2); h = w * q.uniform(0.7, 1.0); z = 333.3 - 0.2 * q.random(); V = np.array([(x + u * w / 2 * cos(t) - v * h / 2 * sin(t), y + u * w / 2 * sin(t) + v * h / 2 * cos(t), z + d) for d in (-0.55, 0.55) for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))]); k.skin(V, [t_ for f in ((0, 1, 2, 3), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)) for t_ in ((f[0], f[1], f[2]), (f[0], f[2], f[3]))], RK, lambda c, x=x, y=y, z=z: c - [x, y, z]); k.hollow(tuple(V.min(0)), tuple(V.max(0)))
    k.lamp((9, 4.5, 331.0), "#ffb050", 60, 15); [k.lamp((x, y, 316.0), c, p, 46, aim=(12 - 0.6 * (x - 12) - x, 3.0, 18.0), half=62) for x, y, c, p in ((-1.0, 0.0, "#ff60a0", 2200), (25.0, 12.0, "#ff9a50", 2600), (12.0, 20.0, "#a070ff", 700))]
    for i, x in enumerate(np.arange(3.2, 21.6, 2.1)):                        # the lower jaw: the ledge has teeth of its own, and a beard of icicles
        h = (1.7, 1.0, 1.3, 0.9)[i % 4]; k.P(mf.cylinder(0.42, h, 7, True, 0.02).move(x, -1.55 + h / 2, 324.15), BONE); k.P(mf.cylinder(0.52, 0.35, 8).move(x, -1.7, 324.2), "#ff7a9a")
    boxy(k, (12, -1.9, 324.3), (20.6, 0.5, 0.7), ("rock", "#c890ff")); [k.P(mf.cylinder(r, h, 7, False, 0.03).rotate(180, 0, 0).move(x, -16 - h / 2, z), "#7a4ad8") for x, z, r, h in ((5, 327, 1.7, 7), (9.4, 329, 2.2, 11), (14, 327, 2.0, 9), (18.6, 329, 1.9, 6.5), (11.6, 326, 1.1, 5))]
    for x, q_ in ((6.0, 0), (18.0, 2)):
        banner(k, (x, -2.6, 324.42), SOUTH, 8.5, q_)
    k.round_card("shield:0", (12.0, -7.0, 324.42), SOUTH, 2.6, 26)


def merlonat(k, cx, cz, r, a, y, size=(1.6, 1.3, 0.6), look=LIL):
    x, z = polar((cx, cz), r, a); boxy(k, (x, y, z), size, look, a, LILT)


def scaled(k, pts, radii, look, seg=10, spikes=0, spike="#f4b83c", size=0.9, belly=None):
    """A long round body in scales (a tail), with a comb of spikes on its back."""
    c = np.array(life.curve3(pts, 5), float); n = len(c); r = np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(radii)), radii); d = np.gradient(c, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]; side = np.cross([0, 1.0, 0], d); side /= np.linalg.norm(side, axis=1)[:, None]; up = np.cross(d, side); A = np.linspace(0, 2 * pi, seg + 1); s_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]
    X = c[:, None] + r[:, None, None] * (np.cos(A)[None, :, None] * up[:, None] + np.sin(A)[None, :, None] * side[:, None]); P = X.reshape(-1, 3); m = seg + 1; I = np.array([t for i in range(n - 1) for j in range(seg) for q in [i * m + j] for t in ((q, q + m, q + m + 1), (q, q + m + 1, q + 1))]); mid = np.repeat(c, m, 0); T = P[I]; f = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); bad = (f * (T.mean(1) - mid[I].mean(1))).sum(1) < 0; I = np.where(bad[:, None], I[:, ::-1], I)
    C = np.clip(0.80 + 0.30 * np.repeat(np.cos(A)[None], n, 0).reshape(-1), 0.5, 1.1)[:, None]; k.skin(P, I, look, None, np.stack([np.tile(A / (2 * pi) * 5.0, n), np.repeat(-s_, m)], 1), smooth=True, C=C)
    for i in range(n - 1):
        k.hollow(tuple(np.minimum(c[i], c[i + 1]) - max(r[i], r[i + 1])), tuple(np.maximum(c[i], c[i + 1]) + max(r[i], r[i + 1])))
    for t in np.linspace(0.04, 0.96, spikes) if spikes else ():
        i = min(int(t * (n - 1)), n - 1); p = c[i] + up[i] * r[i] * 0.86; h = size * (r[i] / max(r)) ** 0.6; k.P(mf.cylinder(0.34 * h, 1.3 * h, 5, True, 0.02).move(0, 0.55 * h, 0).transform(np.vstack([np.column_stack([side[i], up[i], d[i], p]), [0, 0, 0, 1.0]])), spike)


def icicle(k, x, y, z, r, h, look):
    """A stone that hangs from the roof."""
    art.lathe_wall(k, x, z, [(0.05, y - h), (r * 0.45, y - h * 0.55), (r * 0.8, y - h * 0.2), (r * 1.5, y + 0.6)], look, 7)


# =============================================================================================== 09 NOT A SOUND: gold that rings, and somebody asleep
def d09(k, m):
    w = lambda z: float(m.way9(z)); G = lambda x, z: float(k.gy(x, z)); STONE = ("rock", "#7a68d8")
    Z = np.linspace(335.0, 373.6, 34); D = np.gradient(m.way9(Z), Z); nx, nz = 1 / np.hypot(1, D), -D / np.hypot(1, D)
    for a, b, y, c in ((-0.98, 0.98, 0.035, GOLD), (-0.84, 0.84, 0.050, "#c02850"), (-0.10, 0.10, 0.060, "#7a1c48")):     # the quiet way: a carpet
        P = np.concatenate([np.stack([m.way9(Z) + q * nx, np.full(len(Z), y), Z + q * nz], 1) for q in (a, b)]); n = len(Z); I = np.array([t for i in range(n - 1) for t in ((i, n + i, n + i + 1), (i, n + i + 1, i + 1))]); T = P[I]; bad = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])[:, 1] < 0; k.P(mf.Mesh(P, np.where(bad[:, None], I[:, ::-1], I), np.tile([0, 1.0, 0], (len(P), 1)), np.zeros((len(P), 2))), c)
    for z in (341.0, 346.0, 351.0, 357.6, 363.0, 368.0):                     # where one waits for the next snore
        x = w(z); [k.P(annulus((x, z), a, b, y, n=24), c) for a, b, y, c in ((0, 1.35, 0.065, GOLD), (0, 1.22, 0.075, "#1f8a98"), (0.55, 0.72, 0.085, "#8af0e0"))]
    # the tail: out of the gold, over the way, into the gold again
    x = w(354.4); scaled(k, [(1.2, 1.0, 346.5), (3.6, 1.7, 350.0), (x - 4.4, 3.2, 352.8), (x - 1.6, 5.1, 354.2), (x + 1.4, 5.1, 354.6), (x + 4.6, 3.1, 355.8), (18.6, 1.5, 359.5), (20.6, 1.4, 365.0), (18.4, 1.9, 369.6)], [1.75, 1.7, 1.6, 1.45, 1.35, 1.2, 0.95, 0.65, 0.12], ("scales", "#5ac878"), 12, 15, GOLD, 1.0)
    # moonlight from the hole, warm candles against it
    k.light_beam((21.6, 8.4, 351.0), (w(352) + 0.4, 0.1, 351.6), 2.3, 3.2, "#7ae8f0", 0.24, 0.02); k.lamp((20.6, 8.2, 351.0), "#70e8f4", 150, 22, aim=(w(352) - 20.6, -8.2, 0.6), half=42); k.lamp((19.5, 6.8, 351.0), "#60d8f0", 34, 11)
    q = np.random.default_rng(5)
    for i, (z, s, d) in enumerate(((338.6, -1, 3.6), (344.0, 1, 3.7), (348.4, -1, 3.8), (360.4, 1, 3.9), (365.6, -1, 3.7), (371.2, 1, 3.2))):
        x = w(z) + s * d; y = G(x, z)
        for j in range(5):
            u, v, h = q.uniform(-0.5, 0.5), q.uniform(-0.5, 0.5), q.uniform(0.4, 1.1); k.P(mf.cylinder(0.10, h, 8).move(x + u, y + h / 2 - 0.05, z + v), BONE); k.glow(mf.cylinder(0.075, 0.28, 6, False, 0.01).move(x + u, y + h + 0.10, z + v), "#ffd060", 1.2)
        k.halo((x, y + 1.0, z), 1.6, "#ffb84a", 0.40, (-s, 0, 0)); k.lamp((x - s * 0.5, y + 1.7, z), "#ffb050", 32, 11)
    # the hoard: everything he has, he has twice, once on each side
    for s in (-1, 1):
        for z, d, f in ((340.4, 7.0, "crown"), (346.8, 6.6, "amp"), (361.8, 6.6, "goblet"), (367.6, 6.4, "ax"), (372.6, 5.4, "amp")):
            x = float(np.clip(w(z) + s * d, 3.6, 20.4)); y = G(x, z)
            if f == "crown":
                crownthing(k, x, z, y - 0.15, 1.35, yaw=20 * s, pitch=14, roll=-12 * s)
            elif f == "amp":
                amp(k, x, z, 180 + 62 * s if s > 0 else 118, y - 0.5, 2.3, 2.4, 1.3, ("#c83a50", "#7a4ad0")[int(z) % 2], 1, True, False, roll=9 * s)
            elif f == "goblet":
                goblet(k, x, z, y - 0.3, 2.3, roll=-14 * s, pitch=6)
            else:
                art.axguitar(k, x, z, y - 0.6, 4.6, 180 + 50 * s, -14, 10 * s, (RED, TEAL)[s > 0])
    for x, z, r, h in ((5, 339, 0.7, 3.0), (19, 342, 0.8, 3.6), (8, 347, 0.5, 2.0), (4.5, 357, 0.9, 4.2), (16, 348, 0.45, 1.7), (17.5, 361, 0.7, 3.0), (8.0, 364, 0.6, 2.6), (19.5, 369, 0.8, 3.4), (5.0, 370, 0.7, 3.0), (12.5, 359, 0.5, 1.9)):
        icicle(k, x, 14.6 - 1.9 * (abs(x - 12) / 10) ** 2, z, r, h, STONE)
    crystals(k, 3.0, 355.5, G(3.0, 355.5), 1.1, 3, "#7ae8f0", up=(0.5, 1, 0)); crystals(k, 21.0, 345.2, G(21.0, 345.2), 1.0, 4, "#7ae8f0", up=(-0.5, 1, 0)); crystals(k, 3.0, 343.0, G(3.0, 343.0), 0.9, 6, "#c890ff", up=(0.5, 1, 0))
    # at the door somebody took off his iron shoes, and hung up a picture: a finger on the lips
    x, z = 14.8, 336.0; k.P(mf.box(1.5, 0.45, 0.5).move(x, 0.42, z), "#a8622e"); [k.P(mf.box(0.15, 0.13, 0.42).move(x - 0.45 + 0.24 * i, 0.72, z - 0.02), "#c8c8f0") or k.P(mf.cylinder(0.08, 0.30, 8).move(x - 0.45 + 0.24 * i, 0.88, z + 0.12), "#c8c8f0") for i in range(4)]; k.block((x, 0.4, z), (1.5, 0.8, 0.5), "wood bench")
    [torch(k, (x, 2.6, 335.0), NORTH, 1.1, 18, 9) for x in (7.2, 10.8)]; [torch(k, (x, 2.6, 374.5), SOUTH, 1.1, 20, 10) for x in (13.2, 16.8)]


# =============================================================================================== 10 HOARD ROCK: forty meters of dragon on a bed of amplifiers
def hall(k, m, c, ruin=False):
    """The mountain hall. ruin: as it looks when the last chord has opened it."""
    import build_floor8_sky as sky8
    P0 = lambda r, a: polar(c, r, a); G = lambda r, a: float(k.gy(*polar(c, r, a))); RK = ("rock", "#b85a88" if not ruin else "#d890b0"); q = np.random.default_rng(8)
    # towers of cabinets along the walls, always two of a kind, left and right
    for i, (a, w, h, cl, rf) in enumerate(((36, 6.0, 24, "#e8586a", None), (62, 5.0, 16, "#f0b040", None), (92, 6.6, 29, "#9a6ae0", None), (124, 5.0, 18, "#28a8a4", None), (150, 5.6, 23, "#e8586a", None))):
        for s in (1, -1):
            x, z = P0(38.6, s * a); f = (c[0] - x, 0, c[1] - z); hh = h * ((0.30, 0.62, 0.45, 0.25, 0.7)[(i + (s > 0)) % 5] if ruin else 1.0); sky8.stack(k, x, z, -0.6, hh, w, None, "#c890d8" if not ruin else "#f0c0d8", None, None, facing=f, cloth=cl); k.block((x, 5, z), (w * 0.8, 10, w * 0.8), "stone tower")
    # galleries with lit windows, as small as a hand from here: that is how large the hall is
    for y, r, A in ((10.5, 40.2, ((18, 30), (44, 55), (69, 84), (100, 117), (131, 143))), (21.0, 38.2, ((14, 28), (45, 80), (104, 142))), (30.0, 34.6, ((20, 60), (84, 128)))):
        if ruin and y > 11:
            continue
        for a0, a1 in A:
            for s in (1, -1):
                n = max(2, int((a1 - a0) / 7)); T = np.radians(np.linspace(a0, a1, n + 1)) * s
                k.grid(lambda t, u, y=y, r=r: (c[0] + (r - 1.5 * u) * np.sin(t), y + 0 * u, c[1] + (r - 1.5 * u) * np.cos(t)), T, (0, 1), ("slabs", "#e8b0c8"), lambda v: np.tile([0, 1.0, 0], (len(v), 1)), smooth=False); k.grid(lambda t, u, y=y, r=r: (c[0] + (r - 1.5 + 1.5 * u * u) * np.sin(t), y - 1.3 * u, c[1] + (r - 1.5 + 1.5 * u * u) * np.cos(t)), T, (0, 0.5, 1), ("ashlar", "#a86a98"), lambda v: ([c[0], -30, c[1]] - v), smooth=False)
                for j in range(n):
                    t = float(T[j] + T[j + 1]) / 2; p = (c[0] + (r + 0.0) * sin(t), y + 1.0, c[1] + (r + 0.0) * cos(t)); nn = (-sin(t), 0, -cos(t)); k.card("lit:%d" % ((j + int(y)) % 3), p, nn, 1.3, 1.6); k.halo((p[0] + nn[0] * 0.3, p[1], p[2] + nn[2] * 0.3), 1.3, "#ffb84a", 0.30, nn)
                    e = (c[0] + (r - 1.45) * sin(t), y + 0.5, c[1] + (r - 1.45) * cos(t)); k.P(mf.box(0.10, 1.0, 0.10).move(*e), GOLD)
    # the bed: cabinets that stick out of the gold
    for i, a in enumerate((30, 95, 150, 210, 265, 325)):
        x, z = P0(17.2 if not ruin else 21.5, a); y = float(k.gy(x, z)); amp(k, x, z, a, y - 0.9, 3.6, 3.0, 2.2, ("#c83a50", "#7a4ad0", "#1f8a94")[i % 3], 2, True, False, pitch=-16 if not ruin else 24, roll=(8, -10, 5, -7, 9, -4)[i] * (2 if ruin else 1))
    # his treasures: everything twice
    for s in (1, -1):
        x, z = P0(33.5, s * 48); crownthing(k, x, z, k.gy(x, z) - 0.3, 2.6, yaw=30 * s, pitch=-8, roll=(9 if not ruin or s > 0 else 80) * s); k.block((x, 1.4, z), (4.6, 2.8, 4.6), "metal crown")
        x, z = P0(33.0, s * 76); goblet(k, x, z, k.gy(x, z) - 0.4, 5.6, roll=(6 if not ruin or s < 0 else 62) * s); k.block((x, 2, z), (3.0, 4.0, 3.0), "metal goblet")
        x, z = P0(35.4, s * 108); art.axguitar(k, x, z, k.gy(x, z) - 1.4, 15.0, (s * 108 + 180) % 360, -15, (5 if not ruin or s > 0 else -24) * s, RED if s > 0 else TEAL); k.block((x, 3, z), (3, 6, 3), "wood guitar")
        x, z = P0(33.0, s * 137); y = k.gy(x, z) - 0.2; k.T("white", mf.lathe([(1.0, 0), (1.9, 0.5), (2.6, 2.2), (2.8, 3.4), (2.5, 3.4), (2.2, 2.2)], 18).move(x, y, z), "#40b8b0" if s > 0 else "#ff8ab8"); k.P(mf.torus(0.9, 0.24, 14, 6).transform(np.array([[1, 0, 0, x + 3.0 * cos(math.radians(s * 137))], [0, 0, 1, y + 2.0], [0, 1, 0, z - 3.0 * sin(math.radians(s * 137))], [0, 0, 0, 1.0]])), GOLD); k.glow(mf.cylinder(2.45, 0.05, 18).move(x, y + 3.1, z), "#c87a3a", 0.8); k.block((x, 1.6, z), (4.2, 3.2, 4.2), "metal cup")      # two cups of tea, still warm
        for j, (r, a, h) in enumerate(((36.5, 20, 2.6), (37.2, 52, 2.0), (37.0, 84, 2.4), (37.4, 116, 2.0), (36.4, 160, 1.8))):
            x, z = P0(r, s * a); heap(k, x, z, 5.2, h, k.gy(x, z) - 0.6, 10 * j + (s > 0), ("hoard", "#ffd060"))
    # hard cover, chest high: a stone with coins on it, or a cabinet
    for i, a in enumerate((205, 155, 105, 255, 40, 320)):
        x, z = P0(27.1, a); y = float(k.gy(x, z)); w = (a + 180) % 360
        if i % 2 == 0:
            boxy(k, (x, y + 0.56, z), (3.0, 1.14, 1.0), ("ashlar", "#c890d0"), w, SLAB, True, "stone cover"); k.P(mf.box(3.1, 0.09, 1.1).transform(life.frame((x, y + 1.13, z), (sin(math.radians(w)), 0, cos(math.radians(w))))), GOLD)
        else:
            amp(k, x, z, w, y - 0.02, 2.9, 1.15, 1.0, ("#c83a50", "#1f8a94", "#7a4ad0")[i // 2], 2)
    for a, s, cl in ((8, 2.4, "#60e8e0"), (352, 2.0, "#c890ff"), (70, 1.8, "#60e8e0"), (290, 1.8, "#60e8e0"), (118, 2.2, "#c890ff"), (242, 2.2, "#c890ff"), (165, 1.6, "#60e8e0"), (195, 1.6, "#60e8e0")):
        x, z = P0(39.0, a); crystals(k, x, z, k.gy(x, z) - 0.3, s, int(a), cl, 5, True, (c[0] - x, 36, c[1] - z), 26)
    return q, RK


def d10(k, m):
    c = m.C10; q, RK = hall(k, m, c); P0 = lambda r, a: polar(c, r, a)                                                                                             # noqa: E731
    # light: a shaft from the crack in the roof, embers of gold from below
    d = k.cur.marks.get("crack"); cx, cz = (d["x"], d["z"]) if d else (c[0] + 7, c[1] + 6); top = 43.0; H = [(cx + r * sin(a), top, cz + r * cos(a)) for a, r in zip(np.arange(9) * 2 * pi / 9, (4.6, 2.6, 5.4, 3.0, 4.4, 2.4, 5.6, 3.2, 3.9))]; k.glow(art.fan_(H), "#d8fbff", 1.2); k.halo((cx, top - 0.5, cz), 11, "#a0f0ff", 0.4, (0, -1, 0)); k.light_beam((cx, top, cz), (c[0] - 1, 5.0, c[1] - 1), 3.6, 9.5, "#a8f0f8", 0.20, 0.03); k.light_beam((cx, top, cz), (c[0] - 3, 5.0, c[1] - 3), 1.6, 4.0, "#e8ffff", 0.16, 0.02)
    k.lamp((cx, top - 2, cz), "#a0ecff", 1500, 60, aim=(c[0] - cx - 1, -36, c[1] - cz - 1), half=24); k.lamp((c[0], 17, c[1]), "#ffd880", 640, 50); [k.lamp((*[P0(30, a)[0]], 9.0, P0(30, a)[1]), "#ffb868", 190, 28) for a in (50, 130, 230, 310)]; [k.lamp((P0(26, a)[0], 27.0, P0(26, a)[1]), "#d870e0", 260, 30) for a in (0, 90, 180, 270)]
    for i in range(16):
        r, a = q.uniform(13, 37), 22.5 * i + q.uniform(-8, 8); x, z = P0(r, a)
        if math.hypot(x - cx, z - cz) > 8:
            icicle(k, x, 45.0 - 17.0 * (r / 42) ** 2.4, z, q.uniform(1.2, 2.4), q.uniform(4.5, 10.0), RK)
    for i in (1, 2, 3, 4):
        d = k.cur.marks.get("bell%d" % i)
        if d:
            bell(k, (d["x"], d["y"] - k.cur.y + 1.9, d["z"]), 3.0, (GOLD, "#ff9ad0", "#80e0d8", GOLD)[i - 1], 41.0 - 17.0 * (math.hypot(d["x"] - c[0], d["z"] - c[1]) / 42) ** 2.4 - d["y"] + k.cur.y)
    # the balcony one comes in on; a carpet down the stair
    [firebowl(k, x, 381.0, 1.35 + 6 - 6, y=6.0, s=1.25, power=60, reach=18) for x in (6.6, 17.4)]; [banner(k, (x, 13.6, 375.35), NORTH, 6.0, i) for x, i in ((5.6, 0), (18.4, 0))]; [torch(k, (x, 8.9, 375.2), NORTH, 1.5, 34, 13) for x in (9.2, 14.8)]
    k.P(mf.box(2.6, 0.02, 6.2).move(12, 6.02, 378.8), "#c02850"); k.P(mf.box(2.9, 0.015, 6.2).move(12, 6.01, 378.8), GOLD); [k.P(annulus((12, 395.4), a, b, y, n=28), col) for a, b, y, col in ((0, 2.0, 0.30, GOLD), (0, 1.8, 0.31, "#c02850"), (0.7, 0.95, 0.32, GOLD))]
    [firebowl(k, x, 393.6, 1.5, s=1.4, power=70, reach=18) for x in (6.6, 17.4)]


# =============================================================================================== 11 ONE CHORD: the mountain opens
def d11(k, m):
    c = m.C11; q, RK = hall(k, m, c, True); P0 = lambda r, a: polar(c, r, a)                                                                                       # noqa: E731
    # pieces of the roof lie about, big ones by the wall
    for i, (r, a, s) in enumerate(((33, 12, 3.4), (36, 22, 4.6), (31, 344, 2.8), (36.5, 334, 5.0), (35, 60, 3.0), (35.5, 300, 3.4), (36, 94, 3.8), (36.4, 268, 4.0), (34.5, 172, 3.0), (35, 190, 3.6), (36.5, 208, 4.4), (36, 146, 3.4))):
        x, z = P0(r, a); y = float(k.gy(x, z)); n = q.uniform(0.7, 1.15, 8); boxy(k, (x, y + s * 0.30, z), (s * 1.3 * n[0], s * 0.9 * n[1], s * n[2]), RK, q.uniform(0, 90), None, True, "stone piece"); k.block((x, y + 4.0, z), (s * 1.5, 8.0, s * 1.5), "wall", "player"); boxy(k, (x + s * 0.8, y + s * 0.16, z - s * 0.5), (s * 0.6, s * 0.5, s * 0.55), RK, q.uniform(0, 90))
    # the wall of sound: he stacked it up so that nobody could have it; now it looks at the morning
    for i, a in enumerate((-30, -18, 18, 30)):
        x, z = P0(33.0, a); y = float(k.gy(x, z)); w = (a + 180) % 360; [amp(k, x, z, w + 2 * j, y + 4.0 * j - 0.2, 5.2 - 0.3 * j, 3.95, 2.6, ("#c83a50", "#7a4ad0", "#1f8a94")[(i + j) % 3], 2, True, j == 0) for j in range(2 if abs(a) > 20 else 3)]
        k.P(mf.tube([(x, y + 0.5, z), *[(c[0] + (x - c[0]) * t + 2.0 * sin(7 * t + i), 0.14 + 0.10 * abs(sin(9 * t)), c[1] + (z - c[1]) * t) for t in (0.8, 0.6, 0.42, 0.3)]], 0.13, 6), NIGHT)
    # the stone of the great harp, and rays of the first sun
    d = k.cur.marks["harp"]; x, z = d["x"], d["z"]; [k.P(annulus((x, z), a, b, k.gy(x, z) + y, n=30), col) for a, b, y, col in ((0, 4.2, 0.20, GOLD), (0, 3.9, 0.22, "#c86a90"), (2.0, 2.3, 0.24, GOLD))]
    for a, r, col, al in ((28, 6.0, "#fff0b0", 0.16), (12, 4.0, "#ffd0a8", 0.12), (46, 4.4, "#ffd0c0", 0.12)):
        p, e = P0(40, a), P0(7, a + 180); k.light_beam((p[0], 27.0, p[1]), (e[0], 1.0, e[1]), r * 0.7, r * 1.3, col, al, 0.02)
    for a in (232, 248, 264, 96, 112, 128):                                  # benches for all who came to listen
        x, z = P0(27.4, a); y = float(k.gy(x, z)); boxy(k, (x, y + 0.28, z), (3.4, 0.5, 0.8), ("planks", "#d8905a"), (a + 90 + 90) % 360, None, True, "wood bench")
    [firebowl(k, *P0(23.0, a), 1.3, y=float(k.gy(*P0(23.0, a))), power=30, reach=13) for a in (164, 196)]



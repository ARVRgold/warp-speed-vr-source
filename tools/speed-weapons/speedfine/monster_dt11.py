"""COCKATRICE (dt11): half rooster, half dragon, all temper. The head shouts out of the stock with its hackles up, the breath runs down the wrist
and along the fore end, and whatever stood there has turned to stone: a fox with a drumstick, and the eggs nobody wanted. Crimson, teal, gold, bone."""
import numpy as np
from .monster_kit import path, ellipse, horn, ribbon, star, resample, normals
from .monster_paint import rule
from .monster_shared_B import ramp, glow, lid, dot, feather

ID, LABEL = 'cockatrice', 'COCKATRICE'
INK, GROUND = '#0d0610', '#5a0a24'
CRI, CRI_D, CRI_L, TEA, TEA_D, TEA_L, GOLD, GOLD_D, BONE, BONE_D, STONE, STONE_D = '#ee1d45', '#8a0a34', '#ff9aa0', '#0fc4b4', '#066a78', '#b0fff0', '#ffc02b', '#d4620f', '#fff0d2', '#c9956a', '#b9b4c8', '#5d5876'
PPM = 10
CH = ['dt11-chambers#%d' % i for i in range(6)]

QUIET = [rule('dark', z=(150, 700), y=(28.5, 80)), rule('dark', z=(376, 700)), rule('black', z=(96, 700), y=(41.5, 80)), rule('rubber', z=(-210, -186.5)), rule('grip', z=(-42, 2), y=(-62, -25)), rule('black', z=(30, 84), y=(-30, -2.6)),
         rule(GOLD, z=(47, 60), y=(-24, -2), x=(0, 4)), rule('black', z=(362, 377)), rule('black', z=(18, 80), y=(28, 46), x=(0, 7)), rule('bright', slot=CH), rule('brass', slot=CH[1::3])]
WEAR = [((0, 20, -190), 36, .9), ((0, -76, -188), 36, 1.0), ((0, 0, 360), 30, .8), ((14, 40, 98), 24, .8), ((0, 26, -110), 40, .4)]


def fan(cv, c, r0, r1, a0, a1, n, w, cols, seed, bend=5):
    """Hackles: a ring of feathers from the far ones to the near ones."""
    rng = np.random.default_rng(seed)
    for i in range(n):
        a = np.radians(a0 + (a1 - a0) * (i + .5) / n + rng.normal(0, 2)); d = np.array([np.cos(a), np.sin(a)]); f, t, h = cols[i % len(cols)]; L = r1 * (1 + .16 * (rng.random() - .5)); feather(cv, np.asarray(c) + d * r0, np.asarray(c) + d * L, w * rng.uniform(.9, 1.12), f, t, 1.5, bend * (1 if d[1] > 0 else -1), hi=h, notch=(.45, .68))


def plume(cv, seed):
    R = cv.mask(np.vstack([path([(-46, -110), (-40, -34), (-30, 0), (-40, 24), (-52, 70)]), [(-230, 70), (-230, -110)]]), world=True); cv.put(R, GROUND); cv.screen(R, glow((-90, -10), 40, .1, 130, .85), INK, 2.8); c = (-104, -14); T, C, G = (TEA, TEA_D, TEA_L), (CRI, CRI_D, None), (GOLD, GOLD_D, None)
    fan(cv, c, 20, 128, 128, 252, 13, 21, (T, (TEA_D, INK, None)), seed); fan(cv, c, 18, 98, 118, 262, 12, 20, (C, T), seed + 1); fan(cv, c, 14, 70, 106, 272, 11, 18, (G, C, T), seed + 2); fan(cv, c, 8, 45, 96, 284, 10, 14, (T, G), seed + 3)


def head(cv, c, s, deg, seed):
    with cv.at(c, s, deg):
        # comb: five hot blades, over the top of the stock
        for x, y, tx, ty, w in ((-22, 14, -44, 27, 14), (-14, 19, -30, 45, 16), (-3, 22, -10, 55, 17), (9, 21, 9, 52, 16), (19, 16, 25, 41, 13)): cv.shape(horn((x, y - 7), (tx, ty), w + 3, 3, power=.55), CRI, 2.2, tone=CRI_D, R=7, hi=CRI_L, smooth=False)
        # head
        H = cv.shape([(-26, 12), (-14, 23), (4, 26), (20, 20), (29, 8), (27, -8), (14, -20), (-4, -24), (-22, -16), (-30, -2)], CRI, 2.6, tone=CRI_D, R=18, depth=.5, feather=6)
        with cv.inside(H): [cv.put(cv.mask(ellipse(q, r))) for q, r in (((-16, -10), 1.5), ((-11, -14), 1.3), ((-19, -4), 1.2), ((-6, -17), 1.4), ((-20, 4), 1.2))]
        cv.shape(ellipse((-19, -7), 6, 8, 20), BONE, 1.8, tone=TEA, R=6, smooth=False)
        # mouth: gape, tongue, then the two halves of the beak with a saw edge
        cv.shape([(8, -4, 1), (30, 0), (56, 8, 1), (48, -14), (34, -32, 1), (18, -24), (6, -14)], '#4d0520', 1.6)
        t = path([(14, -13), (30, -14), (44, -9), (58, -16)]); cv.shape(ribbon(t, [4.6, 4, 3, 2]), TEA, 1.6, tone=TEA_D, R=4, smooth=False); [cv.shape(horn((56, -14.5), (70, -14.5 + k), 4, sg), TEA, 1.3, tone=TEA_D, smooth=False) for k, sg in ((4, 1), (-12, -1))]
        U = cv.shape([(10, 14, 1), (26, 17), (46, 14), (62, 3), (65, -12, 1), (57, -4), (52, -1, 1), (47, -5, 1), (44, 0), (39, -5, 1), (35, -1), (30, -6, 1), (26, -2), (20, -6, 1), (14, -3), (8, 2)], GOLD, 2.4, tone=GOLD_D, R=9, hi='#fff2a8'); cv.put(cv.mask(ellipse((33, 9), 3.4, 1.7, -14)))
        L = cv.shape([(6, -11, 1), (13, -14), (17, -10, 1), (22, -18), (27, -14, 1), (31, -22), (36, -19, 1), (42, -27, 1), (30, -33), (17, -28), (7, -20)], GOLD, 2.2, tone=GOLD_D, R=7)
        # wattles
        for x, y, w, h, d in ((6, -31, 8, 13, -10), (19, -36, 8.5, 14, 6)): W = cv.shape(ellipse((x, y), w, h, d), CRI, 2.2, tone=CRI_D, R=8, hi=CRI_L, smooth=False)
        # eye: a gold lamp in a teal mask
        cv.shape([(-8, 2), (-7, 14), (4, 20), (17, 16), (23, 6), (14, -3), (2, -5)], TEA, 2.0, tone=TEA_D, R=7); E = cv.shape(ellipse((7, 7), 10.5, 9.5), '#fff27a', 2.2, tone=GOLD, R=8, smooth=False)
        with cv.inside(E): cv.rays((8, 7), 4, 12, 16, 2.6, GOLD_D, seed=seed); cv.shape([(8.5, 16, 1), (11.5, 7), (8.5, -2, 1), (5.5, 7)], INK, .6); dot(cv, (3.4, 11), 2.2, color='#ffffff')
        cv.shape([(-13, 15, 1), (0, 20), (14, 14), (27, 5, 1), (24, 13), (13, 22), (0, 26), (-10, 23)], CRI, 2.2, tone=CRI_D, R=5, hi=CRI_L)


def breath(cv, seed):
    """Teal fire down the wrist, over the action and along the fore end."""
    R = cv.rect(-48, 420, -30, 80); cv.put(R, TEA_D); cv.screen(R, ramp(-40, .0, 330, .75), INK, 2.8); rng = np.random.default_rng(seed)
    for lay, (col, tone, h, w) in enumerate(((TEA, TEA_D, 30, 9), (TEA_L, TEA, 17, 5.5))):
        for k in range(15 if lay == 0 else 12):
            z = -46 + k * (30 if lay == 0 else 29) + rng.uniform(-5, 5); y = np.interp(z, [-48, 45, 100, 420], [6, 18, 18, 13]) + rng.uniform(-9, 9); L = rng.uniform(56, 84) * (1 if lay == 0 else .72); f = w * rng.uniform(.8, 1.25) * np.interp(z, [-48, 60, 420], [.9, 1.5, .8]); p = path([(z, y), (z + L * .35, y + rng.uniform(-6, 6)), (z + L * .7, y + rng.uniform(-9, 9)), (z + L, y + rng.uniform(-10, 10))]); cv.shape(ribbon(p, [1, f, f * .8, .2]), col, 1.7 if lay == 0 else 0, tone=tone, R=f, smooth=False)
    cv.speed(110, 380, -2, 30, 5, 1.0, seed=seed)


def crack(cv, pts, w=1.1): cv.brush(pts, w, taper=(.05, .4), smooth=False)


def plinth(cv, z0, z1): cv.shape([(z0, -2, 1), (z1, -2, 1), (z1 - 2, 3.4, 1), (z0 + 2, 3.4, 1)], STONE, 1.5, tone=STONE_D, R=3)


def fox(cv, c, s):
    """Caught red handed, for good."""
    with cv.at(c, s):
        T = cv.shape([(-22, 2), (-36, 6), (-52, 14), (-66, 12, 1), (-56, 3), (-40, -5), (-24, -5)], STONE, 1.9, tone=STONE_D, R=6)
        for pts in ([(-18, -3), (-26, -11), (-36, -11)], [(-12, -4), (-14, -12), (-23, -15)], [(16, -3), (26, -8), (36, -5)], [(11, -5), (18, -13), (28, -14)]): cv.shape(ribbon(path(pts), [4.2, 3.2, 2.4]), STONE, 1.6, tone=STONE_D, R=3, smooth=False)
        B = cv.shape([(-26, 0), (-16, 8), (4, 8), (18, 8), (24, 2), (14, -7), (-6, -8), (-22, -7)], STONE, 2.1, tone=STONE_D, R=8)
        H = cv.shape([(14, 10), (18, 19), (22, 27, 1), (28, 20), (35, 26, 1), (36, 17), (46, 10), (54, 7, 1), (44, 3), (28, 0), (17, 3)], STONE, 2.1, tone=STONE_D, R=7, hi='#ffffff'); cv.shape(ellipse((35, 14), 4.2), '#ffffff', 1.4, smooth=False); dot(cv, (36.4, 14), 1.5); dot(cv, (54, 7.4), 2.2)
        cv.shape(ribbon(path([(56, 3), (76, 8)]), 2.4), BONE, 1.6, tone=BONE_D, R=2, smooth=False); [cv.shape(ellipse(q, 3.2), BONE, 1.4, smooth=False) for q in ((78, 11), (79, 6))]; cv.shape([(42, 4), (50, 11), (60, 10), (66, 5), (61, -3), (50, -6), (43, -1)], GOLD, 2.0, tone=GOLD_D, R=7, hi='#fff2a8'); cv.shape([(30, 3), (44, 7), (54, 6), (45, 2)], STONE, 1.4, tone=STONE_D, R=3)
        crack(cv, [(-8, 9), (-5, 4), (-9, 0), (-6, -5)]); crack(cv, [(10, 8), (13, 3), (10, -1)]); crack(cv, [(-46, 11), (-42, 6), (-45, 2)])


def eggs(cv, c, s, seed):
    with cv.at(c, s):
        for x, d, k in ((-24, -9, .92), (24, 8, .95), (0, 0, 1.12)):
            with cv.at((x, 0), k, d):
                E = cv.shape([(0, 17), (10, 9), (12.5, -2), (7, -11), (0, -13), (-7, -11), (-12.5, -2), (-10, 9)], BONE if x == 0 else STONE, 2.0, tone=BONE_D if x == 0 else STONE_D, R=10, hi='#ffffff')
                if x: crack(cv, [(-9, 7), (-3, 3), (-1, 8), (5, 3), (10, 6)], 1.2); crack(cv, [(-1, 4), (1, -4)])
                else:
                    with cv.inside(E): cv.shape([(-14, 5, 1), (-8, 0, 1), (-4, 6, 1), (1, 0, 1), (6, 6, 1), (14, 1, 1), (14, -7, 1), (7, -4, 1), (2, -9, 1), (-3, -4, 1), (-8, -9, 1), (-14, -4, 1)], INK, 0); [(cv.shape(ellipse((q, -1.6), 3.6), GOLD, .8, smooth=False), dot(cv, (q + .8, -1.6), .9, 2.6)) for q in (-4.4, 4.4)]


def foot(cv, c, s, deg, seed):
    """One scaled claw closed round the action, spur and all."""
    with cv.at(c, s, deg):
        for a, L, b in ((38, 40, 5), (4, 46, 5), (-34, 40, -5)):
            r = np.radians(a); d = np.array([np.cos(r), np.sin(r)]); q = d * 6; e = d * L; cv.claw(e - d * 3, e + d * 15 + (3, -5), 9, b, tone=BONE_D, line=1.6); T = cv.shape(ribbon(path([tuple(q), tuple(d * L * .55 + (0, 3)), tuple(e)]), [7.5, 7, 6]), GOLD, 2.0, tone=GOLD_D, R=6, smooth=False)
            with cv.inside(T): [cv.brush([d * k + np.array([-d[1], d[0]]) * 9, d * (k + 2.4), d * k - np.array([-d[1], d[0]]) * 9], 1.1, taper=(0, 0)) for k in np.arange(12, L, 6.5)]
        S = cv.shape(ribbon(path([(10, 0), (-16, -2), (-46, -4)]), [10, 9, 10]), GOLD, 2.2, tone=GOLD_D, R=9, smooth=False)
        with cv.inside(S): [cv.brush([(k, 12), (k + 3, -2), (k, -14)], 1.2, taper=(0, 0)) for k in np.arange(-44, 6, 7.5)]
        cv.claw((-20, -8), (-31, -27), 11, -4, tone=BONE_D, line=1.6)


def scene(cv, seed, what):
    breath(cv, seed); plume(cv, seed); cv.put(cv.rect(-190, -186.4, -110, 60), GOLD)
    F = cv.rect(141, 363, -30, 28.4); cv.brush([(150, 28.4), (363, 28.4)], 1.4, taper=(0, 0), smooth=False); cv.put(cv.rect(355, 363, -30, 40), CRI); cv.brush([(355, -30), (355, 40)], 1.4, taper=(0, 0), smooth=False)
    if what == 'fox': plinth(cv, 178, 292); fox(cv, (226, 13), .78); eggs(cv, (326, 11), .56, seed)
    else: plinth(cv, 246, 344); eggs(cv, (206, 12.5), .80, seed); fox(cv, (290, 13), .66)
    cv.put(cv.rect(-41, 6, -26, -21.5), GOLD); cv.brush([(-41, -21.5), (6, -21.5)], 1.3, taper=(0, 0), smooth=False)
    foot(cv, (92, 21), .72, -4, seed); head(cv, (-92, -11), .98, 5, seed)


def right(cv): scene(cv, 3, 'fox')


def left(cv): scene(cv, 8, 'eggs')

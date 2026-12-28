"""TWO IMPS (uzis): both guns wear the same coat, so each gun carries both brothers: the red one on its right side, the blue one on its left.
In the player's two hands one red and one blue imp face each other. Red has the fork, blue has the match. Their fires meet along the top.
Down in the magazine sits the third one."""
import numpy as np
from .monster_kit import path, shaggy, ellipse, horn, ribbon, star, resample, normals
from .monster_paint import rule
from .monster_shared_B import ramp, glow, lid, dot

ID, LABEL = 'twoimps', 'TWO IMPS'
INK, GROUND = '#0b0713', '#1b0d2b'
BONE, BONE_D, YEL, ORA, GUM, WOOD, WOOD_D, STEEL, STEEL_D = '#fff0d2', '#c9956a', '#ffdf2e', '#ff8412', '#4d0520', '#e8b46a', '#a5622a', '#dfe3ee', '#767a98'
RED = dict(skin='#ff2436', dark='#98062f', light='#ff9d94', fire='#ffb31a', core='#fff07a', back='#7a0a1e', deep='#e04a08', seed=3)
BLUE = dict(skin='#2b6bff', dark='#10248f', light='#a9ccff', fire='#22d3f5', core='#d4fcff', back='#0f1f6b', deep='#0a74c9', seed=8)

QUIET = [rule('black', y=(100.4, 140)), rule('black', z=(300, 338), y=(78, 140)), rule('dark', z=(334.5, 500)), rule('black', z=(-174, -154.5)), rule('steel', z=(-200, -171.5)), rule('brass', z=(-200, -160), y=(-20, 5.5)), rule('black', z=(-95, 292), y=(-75, 24.6)), rule('grip', z=(-75, 30), y=(-170, -5.2)),
         rule('dark', z=(94, 158), y=(50.5, 82), x=('s', 8, 21.6)), rule('dark', z=(134, 202), y=(61, 73), x=('s', -21.6, -6)), rule('bright', z=(174, 204), x=('s', -60, -23.5), y=(50, 85)), rule('art', slot=1), rule(YEL, z=(48, 66), y=(-38, -1), x=(0, 5))]
WEAR = [((0, 98, -120), 50, .7), ((0, 28, 320), 50, .8), ((0, -240, -8), 50, 1.0), ((22, 60, 125), 40, .5)]


def fire(cv, k):
    s = k['seed']; R = cv.rect(-240, 380, 0, 170); cv.put(R, k['back']); cv.screen(R, ramp(30, .0, 110, .7, 'v'), INK, 2.8)
    cv.flames(-200, 372, 48, 74, k['deep'], INK, 2.0, 11, s, .35); cv.flames(-190, 372, 36, 62, k['fire'], k['deep'], 2.2, 12, s + 1, .30, core=k['core'])
    for z in np.arange(-150, 330, 37.0): q = (z + cv.rng.uniform(-9, 9), 88 + cv.rng.uniform(-6, 30)); cv.shape([(q[0], q[1] + 9, 1), (q[0] + 4.5, q[1]), (q[0], q[1] - 5), (q[0] - 4.5, q[1])], k['fire'], 1.4, tone=k['deep'], R=4)     # sparks, over the top too
    cv.put(cv.rect(-240, 380, 116.8, 170), k['core'])


def tail(cv, k):
    p = path([(-60, 34), (-112, 32), (-142, 46), (-138, 72), (-120, 80)]); cv.brush(p, 7.0, taper=(0, .1)); cv.brush(p, 4.8, k['skin'], taper=(0, .1)); cv.shape([(-124, 72, 1), (-126, 90), (-104, 90, 1), (-109, 70), (-117, 78)], k['skin'], 2.0, tone=k['dark'], R=6)


def wing(cv, k):
    W = cv.shape([(-28, 58, 1), (4, 84), (44, 116, 1), (56, 92), (72, 84, 1), (62, 72), (68, 58, 1), (48, 60), (34, 48, 1), (10, 52)], k['dark'], 2.4, tone=INK, R=12)
    with cv.inside(W): cv.brush([(-28, 58), (10, 78), (72, 84)], 1.8, taper=(0, .4)); cv.brush([(-28, 58), (12, 66), (68, 58)], 1.8, taper=(0, .4))
    cv.brush([(-28, 60), (4, 86), (44, 117)], 4.2, taper=(.1, .3)); cv.brush([(-28, 60), (4, 86), (44, 117)], 2.4, k['skin'], taper=(.1, .3))


def fork(cv, k):
    s = ribbon(path([(-30, 38), (120, 46), (236, 51)]), 5.2); S = cv.shape(s, WOOD, 2.4, tone=WOOD_D, R=5, smooth=False, drop=(INK, 1, -4))
    with cv.inside(S): [cv.brush([(z, 44 + z * .035 + 4), (z + 26, 45 + z * .035 - 2)], .8, WOOD_D, taper=(.2, .5)) for z in (10, 78, 150, 196)]
    for z in (196, 204, 212): cv.brush([(z, 41), (z + 2, 59)], 2.0, taper=(0, 0)); cv.brush([(z, 42), (z + 2, 58)], .8, BONE, taper=(0, 0))
    out = [(230, 51)]
    for sg in (-1, 1): b = path([(232, 51), (246, 51 + sg * 4), (254, 51 + sg * 19), (274, 51 + sg * 21)]); cv.shape(ribbon(b, [5, 6, 6.4, 5.6]), STEEL, 2.2, tone=STEEL_D, R=5, smooth=False); cv.shape([(268, 51 + sg * 28, 1), (316, 51 + sg * 21, 1), (270, 51 + sg * 12, 1), (276, 51 + sg * 20)], STEEL, 2.2, tone=STEEL_D, R=5, hi='#ffffff')
    cv.shape(ribbon(path([(232, 51), (272, 51)]), [6, 5]), STEEL, 2.2, tone=STEEL_D, R=5, smooth=False); cv.shape([(266, 60, 1), (330, 51, 1), (266, 42, 1), (274, 51)], STEEL, 2.2, tone=STEEL_D, R=6, hi='#ffffff')


def match(cv, k):
    S = cv.shape(ribbon(path([(-30, 38), (120, 46), (262, 51)]), 6.4), WOOD, 2.4, tone=WOOD_D, R=6, smooth=False, drop=(INK, 1, -4))
    with cv.inside(S): cv.put(cv.rect(214, 270, 20, 90), INK); [cv.brush([(z, 46), (z + 30, 49)], .9, WOOD_D, taper=(.2, .5)) for z in (0, 60, 120, 172)]
    cv.shape([(236, 34), (228, 52), (236, 74), (262, 84), (290, 74), (302, 84, 1), (308, 66), (336, 56, 1), (308, 46), (314, 30, 1), (292, 36), (262, 26)], ORA, 2.6, tone='#d62a0a', R=16); cv.shape([(244, 42), (240, 52), (248, 66), (268, 70), (292, 60), (312, 55, 1), (292, 46), (268, 36)], YEL, 1.8, tone=ORA, R=10); cv.shape(ellipse((262, 52), 15, 10.5, 2), '#ff2436', 2.4, tone='#98062f', R=9, hi='#ffffff', smooth=False)


def arm(cv, k, a, b, c, flip=1):
    p = path([a, b, c]); A = cv.shape(ribbon(p, [12, 10.5, 9]), k['skin'], 2.4, tone=k['dark'], R=10, smooth=False)
    with cv.at(c, 1.0, 3):
        for i, x in enumerate((-10.5, -3.5, 3.5, 10.5)): cv.claw((x, -8), (x + 1.5, -21), 5.4, 1, tone=BONE_D, line=1.2); cv.shape(ellipse((x, 0), 4.7, 11.5, -4), k['skin'], 1.9, tone=k['dark'], R=5, hi=k['light'], smooth=False)
        cv.shape(ellipse((-14, 9), 5, 8.5, 48), k['skin'], 1.9, tone=k['dark'], R=5, smooth=False)


def face(cv, k, c, s, deg, wink):
    D, S, L = k['dark'], k['skin'], k['light']
    with cv.at(c, s, deg):
        for sg in (-1, 1):                                                    # horns: ringed bone, swept out
            h = path([(sg * 14, 24), (sg * 24, 44), (sg * 44, 54), (sg * 62, 50)]); w = np.interp(np.linspace(0, 1, len(h)), [0, .5, 1], [10.5, 8.5, .4]); H = cv.shape(ribbon(h, w), BONE, 2.3, tone=BONE_D, R=8, smooth=False)
            with cv.inside(H): n = normals(h); [cv.brush([h[i] - n[i] * 12, h[i] + (1.5, 1), h[i] + n[i] * 12], 1.3, taper=(.1, .1)) for i in range(8, len(h) - 14, 8)]
            cv.shape([(sg * 34, 14, 1), (sg * 56, 27), (sg * 80, 29, 1), (sg * 68, 9), (sg * 50, -8), (sg * 34, -8, 1)], S, 2.3, tone=D, R=9); E = cv.shape([(sg * 40, 10, 1), (sg * 56, 19), (sg * 70, 22, 1), (sg * 60, 8), (sg * 46, -2)], D, 1.4, tone=INK, R=6)
        F = cv.shape([(0, 33), (-22, 31), (-38, 18), (-42, 0), (-36, -20), (-20, -36), (0, -43, 1), (20, -36), (36, -20), (42, 0), (38, 18), (22, 31)], S, 2.7, tone=D, R=22, depth=.55, feather=7, drop=(INK, 2, -5))
        # tuft
        cv.shape([(-10, 28, 1), (-13, 44, 1), (-4, 38), (0, 52, 1), (5, 38), (13, 45, 1), (10, 28, 1), (0, 31)], INK, 1.2, R=5)
        # grin from ear to ear
        m = path([(-36, -3, 1), (-20, -11), (0, -13), (20, -11), (36, -3, 1), (31, -19), (16, -30), (0, -33), (-16, -30), (-31, -19)], True); cv.brush(np.vstack([m, m[:2]]), 2.3, taper=(0, 0), smooth=False); Q = cv.put(cv.mask(m), GUM)
        with cv.inside(Q):
            for i, x in enumerate(np.arange(-31.5, 33, 7.0)): t = abs(x) / 36; y = -3 - 9.5 * (1 - t * t); cv.shape([(x - 3.6, y + 6, 1), (x + 3.6, y + 6, 1), (x + 3.2, y - 6, 1), (x, y - 9 - 2 * (i % 2), 1), (x - 3.2, y - 6, 1)], YEL if i == 6 else BONE, 1.0, tone=ORA if i == 6 else BONE_D, R=3)
            for i, x in enumerate(np.arange(-24, 27, 6.8)): t = abs(x) / 30; y = -33 + 13 * t * t; cv.shape([(x - 3.4, y - 5, 1), (x + 3.4, y - 5, 1), (x + 2.8, y + 5, 1), (x, y + 8, 1), (x - 2.8, y + 5, 1)], BONE, 1.0, tone=BONE_D, R=3)
        if wink: T = cv.shape([(2, -17), (22, -18), (27, -34), (18, -49), (6, -44), (3, -30)], '#ff5fa0', 2.0, tone='#a8124f', R=9, hi='#ffd0e4'); cv.brush([(12, -20), (15, -31), (15, -41)], 1.4, taper=(.1, .5))
        cv.brush([(-40, 3), (-35, -3), (-37, -9)], 1.8, taper=(.3, .3)); cv.brush([(40, 3), (35, -3), (37, -9)], 1.8, taper=(.3, .3))
        cv.shape([(-6, 5), (0, 9), (7, 5), (11, -3), (5, -7), (0, -4), (-5, -7), (-11, -3)], S, 1.9, tone=D, R=6, hi=L); [cv.put(cv.mask(ellipse((sg * 5, -3.8), 2.1, 1.4))) for sg in (-1, 1)]
        # eyes under one hard brow
        for sg in (-1, 1):
            if wink and sg > 0: cv.brush([(9, 8), (19, 13), (31, 9)], 2.8, taper=(.15, .15)); cv.brush([(12, 5), (20, 7), (28, 5)], 1.3); [cv.brush([(x, y), (x + 5, y + d)], 1.4, taper=(.1, .5)) for x, y, d in ((32, 9, 3), (31, 7, -1))]; continue
            E = lid(cv, [(sg * 7, 5, 1), (sg * 12, 15), (sg * 24, 21), (sg * 34, 18, 1), (sg * 30, 6), (sg * 18, 2)], YEL, ORA, 2.4)
            with cv.inside(E): cv.shape([(sg * 18, 20, 1), (sg * 21.5, 11), (sg * 18, 1, 1), (sg * 14.5, 11)], INK, .4); dot(cv, (sg * 18 - 3.5, 15.5), 2.2, color='#ffffff')
        cv.shape([(0, 9, 1), (10, 17), (24, 24), (38, 21, 1), (30, 31), (14, 30), (0, 20, 1), (-14, 30), (-30, 31), (-38, 21, 1), (-24, 24), (-10, 17)], S, 2.3, tone=D, R=5, hi=L); cv.brush([(-3, 24), (0, 14)], 1.5); cv.brush([(4, 24), (1.5, 15)], 1.3)
        cv.shape([(-6, -40, 1), (0, -36), (6, -40, 1), (3, -52), (-3, -60, 1), (-3, -50)], INK, 1.0, R=4)


def cellar(cv, k):
    """Magazine: the third one."""
    M = cv.rect(-50, 40, -260, -160); cv.put(M, INK); cv.screen(M, ramp(-172, .0, -226, .55, 'v'), k['skin'], 2.8)
    with cv.inside(M):
        for sg in (-1, 1): cv.shape(horn((-8 + sg * 9, -183), (-8 + sg * 15, -166), 7.5, -sg * 2, power=.6), BONE, 1.4, tone=BONE_D, R=4, smooth=False); E = lid(cv, [(-8 + sg * 3, -196, 1), (-8 + sg * 9, -189), (-8 + sg * 17, -187, 1), (-8 + sg * 14, -198)], YEL, ORA, 1.6); dot(cv, (-8 + sg * 9.5, -193.5), 1.4, 4.4)
        for i, x in enumerate(np.arange(-24, 9, 5.4)): y = -211 + .022 * (x + 8) ** 2; cv.shape([(x - 2.8, y + 3, 1), (x + 2.8, y + 3, 1), (x, y - 6, 1)], BONE, .9)
        for sg in (-1, 1): [cv.shape(ellipse((-8 + sg * 13 + x, -226), 2.9, 6), k['skin'], 1.4, tone=k['dark'], R=3, hi=k['light'], smooth=False) for x in (-5.8, 0, 5.8)]
    cv.put(cv.rect(-50, 40, -260, -233.5), k['fire']); cv.brush([(-50, -233), (40, -233)], 1.4, taper=(0, 0), smooth=False)


def scene(cv, k, wink):
    fire(cv, k); wing(cv, k); tail(cv, k); (match if wink else fork)(cv, k); arm(cv, k, (-52, 30), (-4, 22), (34, 40)); arm(cv, k, (-34, 36), (30, 24), (84, 44)); face(cv, k, (-66, 58), .92, 4 if wink else -4, wink); cellar(cv, k)


def right(cv): scene(cv, RED, False)


def left(cv): scene(cv, BLUE, True)

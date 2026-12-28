"""LUCKY DEVIL (1911): a cobalt devil in profile over slide and frame, its bone horn sweeping back along the whole slide; dice on the black grips.
Cobalt, bone, hot red, yellow eye. Snake eyes on the right grip, the lucky throw on the left; on the left the devil looks back at you. Pips only, no numbers."""
import numpy as np
from .monster_kit import path, ellipse, ribbon, resample, horn
from .monster_paint import rule
from .monster_shared_A import eye, grin, flame, BONE, BONE_D

ID, LABEL = 'luckydevil', 'LUCKY DEVIL'
INK, GROUND = '#0a0a18', '#17206e'
COB, COB_D, COB_L, NAVY, RED, RED_D, RED_L, YEL, YEL_D, BLK = '#2f6cff', '#14238c', '#8fc0ff', '#17206e', '#ff2438', '#8c0520', '#ff8a86', '#ffe02e', '#ff8a12', '#17161e'

QUIET = [rule('black', y=(86.2, 115)), rule('grip', y=(-215, -14.5), z=(-65, 124), x=(0, 22.4)), rule('black', z=(112, 252), y=(-80, -11)), rule(RED, z=(148, 178), y=(-62, -12), x=(0, 7)), rule('dark', z=(-40, -9), y=(-6, 20)), rule('dark', z=(30, 197), y=(-14, 17), x=('s', -33, -22.6)),
         rule('bright', z=(101, 158), y=(44, 71), x=('s', 14, 24)), rule('dark', z=(405, 425), y=(26, 64), x=(0, 14)), rule(RED, slot='1911#2', y=(-222, -208))]
FLAT = [rule('art', z=(244, 398), y=(-22, 1)), rule('art', z=(-40, 135), y=(-14, 19))]          # raised panels with noisy curvature
WEAR = [((0, 76, 404), 26, .9), ((0, 78, 0), 24, .8), ((0, -14, 398), 24, .9), ((0, 76, 200), 24, .6), ((0, -205, 40), 40, .7)]


def die(cv, c, s, deg, face, side, top):
    """A red die in the corner view: three faces with pips (places in -1..1)."""
    with cv.at(c, s, deg):
        h = lambda a: np.array([np.cos(np.radians(a)), np.sin(np.radians(a))]) * 27                                # noqa: E731
        O = np.zeros(2); A, B, C, D, E, F = h(90), h(30), h(-30), h(-90), h(-150), h(150); cv.brush(np.array([A, B, C, D, E, F, A, B]), 4.0, taper=(0, 0), smooth=False)
        for q, u, v, col, pips in (((F, O, D, E), O - F, E - F, RED, face), ((O, B, C, D), B - O, D - O, '#b80a26', side), ((A, B, O, F), B - A, F - A, RED_L, top)):
            cv.put(cv.mask(np.array(q)), col); m = np.mean(q, 0)
            for a, b in pips: t = np.linspace(0, 2 * np.pi, 24); cv.put(cv.mask(np.stack([m + u * (.30 * a + .115 * np.cos(k)) + v * (.30 * b + .115 * np.sin(k)) for k in t])), BONE)
        for q in (B, D, F): cv.brush([O, q], 1.7, taper=(0, 0), smooth=False)


ONE, TWO, SIX, FIVE, THREE = [(0, 0)], [(-1, -1), (1, 1)], [(-1, -1), (-1, 0), (-1, 1), (1, -1), (1, 0), (1, 1)], [(-1, -1), (1, 1), (-1, 1), (1, -1), (0, 0)], [(-1, -1), (0, 0), (1, 1)]


def bighorn(cv):
    p = resample(path([(286, 70), (252, 62), (210, 44), (160, 31), (108, 31), (58, 42), (18, 62), (-10, 96)]), 1.0); t = np.linspace(0, 1, len(p)); w = np.interp(t, [0, .12, .45, .8, 1], [21, 20, 13, 7, 1.0]); H = cv.shape(ribbon(p, w), BONE, 4.2, tone=BONE_D, R=15, smooth=False, hi='#ffffff', drop=(INK, 0, -3))
    n = np.gradient(p, axis=0); n = np.stack([-n[:, 1], n[:, 0]], 1) / np.linalg.norm(n, axis=1)[:, None]
    with cv.inside(H):
        for q in np.linspace(.07, .80, 12): i = int(q * len(p)); cv.brush([p[i] + n[i] * w[i], p[min(i + 7, len(p) - 1)], p[i] - n[i] * w[i] * 1.05], 2.0 - q * .6, taper=(.35, .05))


def devil(cv, look, lids):
    M = cv.all(); cv.put(M, NAVY); cv.screen(cv.rect(-60, 440, -40, 130), lambda u, v: np.interp(u, [-10, 200, 280, 300], [.10, .55, .45, 0]) + 0 * v, COB, 3.2); cv.rays((330, 30), 90, 420, 26, 1.6, COB, a0=140, a1=222, seed=5)
    # tail along the frame, spade at the rear
    p = resample(path([(262, -4), (214, 4), (176, 11), (146, 5), (124, 6)]), 1); cv.shape(ribbon(p, np.linspace(5.5, 3.2, len(p))), RED, 3.0, tone=RED_D, smooth=False); cv.shape([(126, 6), (134, 17, 1), (116, 16), (98, 6, 1), (116, -4), (134, -6, 1)], RED, 3.0, tone=RED_D, R=7)
    # ear behind, then the head
    cv.shape([(262, 40), (238, 27), (212, 2, 1), (240, 4), (268, 8)], COB, 3.6, tone=COB_D, R=10); cv.shape([(262, 30), (242, 21), (226, 9, 1), (246, 12)], RED, 1.8, tone=RED_D, R=6)
    F = cv.shape([(262, 110), (332, 110), (352, 84), (356, 66), (346, 58), (372, 54), (396, 40), (408, 20), (404, 7, 1), (391, 16), (372, 18), (372, 8), (376, -4), (392, -10), (398, -24), (372, -42), (290, -44), (256, -20), (250, 20), (254, 70)], COB, 4.4, tone=COB_D, R=32, depth=.52, feather=8, drop=(INK, 4, -2))
    with cv.inside(F):
        cv.brush([(352, 26), (366, 21), (382, 26)], 2.6, taper=(.3, .3)); cv.shape(ellipse((388, 25), 5.5, 3, 30), INK, 0, smooth=False); cv.brush([(362, 47), (384, 40), (396, 28)], 2.6, COB_L, taper=(.4, .5))
        cv.brush([(268, 24), (262, 10), (270, -4)], 2.4, taper=(.3, .3)); cv.brush([(296, 26), (318, 21), (338, 24)], 1.8, taper=(.3, .5))
    grin(cv, [(272, 15), (302, 7), (340, 5), (376, 9)], [(272, 15), (290, -9), (330, -15), (376, -5)], 7, fill=BONE, tone=BONE_D, line=2.3, heavy=1.7)
    eye(cv, (318, 46), 26, 17.5, -6, ball=YEL, shade=YEL_D, iris=RED, iris_d=RED_D, r=.66, look=look, pupil='slit', line=4.0, lid=COB, lid_y=lids); cv.shape([(286, 74, 1), (312, 74), (338, 63), (358, 50, 1), (346, 70), (318, 86)], RED, 2.8, tone=RED_D, R=5)
    # goatee curls up in front
    cv.shape([(366, -10), (384, -13), (396, -8), (406, 6, 1), (412, -14), (400, -30), (374, -34), (356, -22)], RED, 3.0, tone=RED_D, R=8); bighorn(cv)


def grips(cv, dice):
    cv.put(cv.mask(np.array([(-70, -212), (100, -212), (128, -14), (108, -10), (92, 0), (50, 5), (24, -8), (2, -15), (-34, -100)], float)), BLK)
    for d in dice: die(cv, *d)


def right(cv): devil(cv, (6, -1), (1.0, .15)); grips(cv, [((52, -66), 1.16, 8, ONE, THREE, TWO), ((16, -136), 1.16, -12, ONE, FIVE, THREE)])


def left(cv): devil(cv, (-7, -3), (.62, .50)); grips(cv, [((52, -66), 1.16, -10, SIX, FIVE, THREE), ((16, -136), 1.16, 12, SIX, ONE, TWO)])

"""GATOR (m1014): one long swamp gator, jaw hinge on the stock, snout along the receiver, and the rubber duck it is after on the fore-end.
Acid green, ink, bone, duck yellow."""
import numpy as np
from .monster_kit import path, ellipse, ribbon
from .monster_paint import rule
from .monster_shared_A import eye, jaws, BONE, BONE_D

ID, LABEL = 'gator', 'GATOR'
INK, GROUND = '#0a100c', '#8be314'
GRN, GRN_D, GRN_L, PALE, YEL, ORA, RED, GUM, SWP, SWP_D = '#86e010', '#1f7018', '#d8ff6a', '#e6f59a', '#ffd21a', '#ff7a12', '#f0305a', '#4a0820', '#0d5a56', '#062b30'

QUIET = [rule('rubber', z=(-460, -427)), rule('grip', z=(-106, -4), y=(-115, 6)), rule('black', z=(-8, 78), y=(-12, 22)), rule('black', z=(-80, 232), y=(15, 34)), rule(YEL, z=(8, 24), y=(-4, 22), x=(0, 5)), rule('black', y=(96, 105), z=(35, 225), x=(0, 14)), rule('dark', z=(233, 800), slot='m1014#0'),
         rule('dark', z=(233, 800), y=(72.5, 130)), rule('dark', z=(484, 800)), rule('bright', slot='m1014-bolt#0'), rule(YEL, slot='m1014-bolt#0', x=('s', 34, 80))]
WEAR = [((0, 82, -425), 60, .8), ((0, -96, -420), 50, 1.0), ((0, 95, -70), 30, .7), ((0, 5, 360), 60, .7), ((0, 72, 480), 40, .8)]


def hide(cv, seed):
    M = cv.rect(-490, 236, -140, 150); cv.put(M, GRN); cv.scales(cv.rect(-490, -236, -140, 150), 34, None, None, 2.2, seed=seed)
    cv.screen(M, lambda u, v: np.clip((np.interp(u, [-430, -240, -60], [10, 20, 40]) - v) / 110, 0, .75), GRN_D, 3.2); cv.screen(M, lambda u, v: np.clip((v - 66) / 60, 0, .5) + 0 * u, GRN_D, 3.2)
    for z, h in ((-405, 26), (-362, 30), (-318, 32), (-274, 30)): cv.shape([(z - 24, 104), (z - 14, 84), (z + 2, 84 - h, 1), (z + 13, 82), (z + 22, 104)], GRN_D, 2.4, tone=INK, R=10)


def head(cv, look):
    lip = [(-232, -34), (-196, -6), (-130, 33), (-70, 60), (0, 55), (60, 62), (120, 57), (180, 63), (246, 60)]; jaw = [(-232, -34), (-170, -22), (-104, 4), (-60, 24), (0, 33), (100, 36), (246, 38)]
    # lower jaw and throat, pale
    J = cv.shape([(-262, -52), (-232, -34)] + [(z, y + 1) for z, y in jaw[1:]] + [(246, 0), (-60, -30), (-140, -60), (-220, -96)], PALE, 3.0, tone=GRN, R=30, depth=.55, feather=9)
    with cv.inside(J):
        for i, z in enumerate((-214, -186, -158, -130, -102)): cv.brush([(z, -34 + i * 9), (z + 10, -58 + i * 9), (z + 4, -84 + i * 9)], 1.8, taper=(.2, .6))
    up = [(.29, 17, 15), (.38, 28, 21), (.47, 18, 15), (.56, 29, 21), (.65, 18, 15), (.74, 27, 20), (.83, 17, 15), (.92, 28, 20)]; lo = [(.34, 12, 12), (.44, 17, 14), (.54, 13, 12), (.64, 17, 14), (.73, 13, 12), (.82, 17, 14), (.90, 12, 11)]
    H = cv.shape([(-262, 116)] + [(-250, 40), (-246, -10)] + lip + [(262, 70), (262, 130)], GRN, 3.4, tone=GRN_D, R=34, depth=.5, heavy=.5, feather=9)
    with cv.inside(H):
        cv.scales(cv.mask(path([(-262, 116), (-250, 30), (-238, -16), (-214, 0), (-226, 60), (-214, 120)], True)), 17, None, None, 1.5)
        for z in (6, 34, 62, 90): cv.stripe((z, 96), (z + 8, 78), 3.4, 2)
        cv.brush([(-128, 48), (-66, 74), (0, 70), (58, 76), (120, 71)], 2.0, taper=(.3, .5))
        cv.shape([(188, 100), (190, 86), (204, 76), (224, 78), (234, 92), (232, 108)], GRN, 2.4, tone=GRN_D, R=8); cv.put(cv.mask(ellipse((213, 86), 9, 4.6, 16)))
    jaws(cv, lip, jaw, up, lo, gum=GUM, line=1.8, tongue=lambda c: c.shape([(-170, -14), (-90, 26), (0, 42), (110, 45), (200, 42), (246, 30), (0, 10)], RED, 1.8, tone='#8a0c34', R=10))
    # the eye stands up out of the skull
    cv.shape([(-240, 118), (-240, 60), (-226, 26), (-190, 10), (-152, 20), (-134, 46), (-132, 80), (-126, 118)], GRN, 3.0, tone=GRN_D, R=18, depth=.5); eye(cv, (-186, 52), 41, 32, 6, ball=YEL, shade=ORA, iris='#ffef8a', iris_d=ORA, r=.8, look=look, pupil='slit', line=3.6, lid=GRN, lid_y=(.86, .30), low=GRN, low_y=(-.8, -.62))


def duck(cv, c, s, flip):
    R = cv.rect(232, 500, -40, 130); cv.put(R, SWP); cv.screen(R, lambda u, v: np.clip((v - 30) / 60, 0, .8) + 0 * u, SWP_D, 3.0)
    with cv.at(c, s, 0, flip):
        cv.shape([(-52, 26, 1), (-46, 6), (-34, -14), (0, -22), (34, -14), (44, 4), (30, 14), (4, 10), (-20, 12), (-38, 18)], YEL, 3.0, tone=ORA, R=18, depth=.55, hi='#fff6c0'); cv.shape([(-26, 6), (-6, 9), (14, 2), (6, -9), (-14, -11), (-34, -2, 1)], YEL, 2.2, tone=ORA, R=8)
        cv.shape([(44, 24, 1), (58, 27), (70, 22), (62, 16), (46, 14)], ORA, 2.2, tone='#a83208', R=5); cv.shape(ellipse((28, 24), 21, 19), YEL, 3.0, tone=ORA, R=13, hi='#fff6c0', smooth=False)
        cv.put(cv.mask(ellipse((36, 28), 6.4, 7.4))); cv.put(cv.mask(ellipse((36, 28), 5, 6)), '#ffffff'); cv.put(cv.mask(ellipse((33.6, 28), 2.4))); cv.brush([(27, 39), (36, 40), (43, 37)], 1.6)
        for a, b in (((8, 44), (2, 52)), ((-2, 38), (-10, 44))): cv.brush([a, b], 1.8, BONE, taper=(.1, .3))
    W = cv.shape([(226, 16), (250, 22), (276, 14), (304, 22), (332, 14), (360, 22), (388, 14), (416, 22), (444, 14), (472, 22), (506, 14), (506, -50, 1), (226, -50, 1)], '#12a08c', 2.6, hi=None)
    with cv.inside(W): cv.screen(W, lambda u, v: np.clip((14 - v) / 40, 0, .8) + 0 * u, SWP, 2.8); [cv.brush([(z, 8 - k), (z + 14, 12 - k), (z + 30, 7 - k)], 1.4, BONE, taper=(.4, .4)) for z, k in ((262, 0), (318, 2), (372, 0), (430, 3), (290, 12), (400, 12))]


def right(cv): hide(cv, 3); duck(cv, (350, 34), 1.0, False); head(cv, (7, -1))


def left(cv): hide(cv, 6); duck(cv, (372, 34), 1.0, True); head(cv, (9, -4))

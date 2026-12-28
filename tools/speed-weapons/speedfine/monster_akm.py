"""SUNSTROKE (akm): the desert sun in dark glasses, grinning, cropped wide over the receiver; its mane of fire runs over stock and handguard.
The magazine is the thermometer it broke. On the left one lens is out and the eye behind it is awake. Yellow, crimson, ink, bone."""
import numpy as np
from .monster_kit import path, ellipse, ribbon, resample, normals
from .monster_paint import rule
from .monster_shared_A import eye, grin, flame, BONE, BONE_D

ID, LABEL = 'sunstroke', 'SUNSTROKE'
INK, GROUND = '#120a12', '#c4121c'
YEL, ORA, RED, RED_D = '#ffc60f', '#ff6d0a', '#d3141c', '#5c0714'

QUIET = [rule('grip', z=(-80, 2), y=(-130, 7)), rule('black', z=(0, 118), y=(-40, 7.5)), rule(YEL, z=(36, 52), y=(-30, 5), x=(0, 5)), rule('rubber', z=(-370, -349)), rule('black', y=(97, 120)), rule('dark', z=(446, 480), y=(20, 95)), rule('dark', z=(478, 800)),
         rule('art', slot=1), rule('bright', slot=2), rule(YEL, slot=2, x=('s', 32, 60))]
WEAR = [((0, 50, -350), 60, .9), ((0, -55, -345), 50, 1.0), ((0, 30, 440), 40, .8), ((0, -190, 230), 50, 1.0), ((0, 95, -60), 40, .7)]


def fire(cv):
    A = cv.rect(-420, 520, -120, 150); cv.screen(A, lambda u, v: np.clip(np.abs(u - 20) / 460 - .2, 0, .55) + 0 * v, RED_D, 3.4)
    back = [((-20, 70), (-520, 62), 84, 1), ((-20, 20), (-420, -40), 74, 0), ((-20, 8), (-250, -20), 44, 1), ((-20, 44), (-262, 14), 50, 0)]
    front = [((40, 88), (452, 86), 44, 1), ((40, 22), (452, 26), 54, 0), ((40, 62), (400, 58), 46, 1), ((40, 95), (262, 84), 34, 0), ((40, 6), (300, 12), 34, 1), ((40, 40), (300, 42), 46, 0)]
    for i, (a, b, w, k) in enumerate(back + front): flame(cv, a, b, w, YEL if k else ORA, ORA if k else RED, 2.3, wave=.07 if abs(b[0]) > 300 else .1, ph=i * 1.9, depth=.55)


def face(cv, c, broken):
    with cv.at(c):
        F = cv.shape(ellipse((0, 0), 88, 70), YEL, 3.2, tone=ORA, R=46, depth=.6, feather=12, smooth=False)
        with cv.inside(F):
            for s in (-1, 1): cv.brush([(s * 72, 4), (s * 63, -14), (s * 66, -30)], 2.4, taper=(.3, .5)); cv.stripe((s * 82, -2), (s * 72, -10), 2.2, 1)
            for x, h in ((-10, 9), (0, 12), (10, 9)): cv.stripe((x, 44), (x * .8, 44 - h), 2.4, 0)
        grin(cv, [(-60, -3), (-34, -13), (0, -16), (34, -13), (60, -3)], [(-60, -3), (-48, -27), (-22, -38), (0, -40), (22, -38), (48, -27), (60, -3)], 7, line=2.2)
        cv.brush([(-66, 2), (-59, -4), (-57, -12)], 2.4, taper=(.3, .3)); cv.brush([(66, 2), (59, -4), (57, -12)], 2.4, taper=(.3, .3))
        cv.brush([(-86, 25), (-60, 27), (0, 21), (60, 27), (86, 25)], 3.6, taper=(0, 0))
        for s in (-1, 1):
            L = [(s * 7, 25, 1), (s * 38, 31), (s * 68, 34, 1), (s * 65, 12), (s * 50, -1), (s * 26, -3), (s * 11, 7)]; P = path(L, True)
            if broken and s > 0:
                with cv.inside(cv.shape(L, '#3a0610', 3.0, hi=None)): eye(cv, (s * 36, 14), 27, 17, 0, iris=RED, iris_d=RED_D, r=.66, line=2.0, veins=10)
                for a, b, d in (((66, 33), (50, 26), (62, 18)), ((8, 24), (22, 22), (12, 10)), ((26, -3), (34, 5), (44, -2))): cv.shape([a + (1,), b + (1,), d + (1,)], '#1a1420', 1.4, hi=None)
            else:
                M = cv.shape(L, '#140f1a', 3.0, hi=None)
                with cv.inside(M):
                    cv.screen(M, lambda u, v: np.clip((c[1] + 8 - v) / 22, 0, .75) + 0 * u, RED, 2.6)
                    for x, w in ((s * 36 - 12, 9), (s * 36 + 4, 4)): cv.put(cv.mask(np.array([(x, -10), (x + w, -10), (x + w + 24, 44), (x + 24, 44)], float)), BONE)
                cv.brush(np.vstack([P, P[:2]]), 2.4, taper=(0, 0), smooth=False)


def thermometer(cv):
    M = cv.rect(90, 290, -240, 12); cv.put(M, YEL); cv.screen(M, lambda u, v: np.clip((np.interp(-v, [0, 80, 160, 190], [150, 168, 200, 216]) - u) / 40, 0, .85), ORA, 2.8)
    ax = resample(path([(157, 20), (157, 0), (164, -40), (176, -80), (191, -120), (208, -160)]), 1.0); n = normals(ax)
    with cv.inside(M):
        cv.shape(ellipse((213, -170), 25), BONE, 2.8, tone=BONE_D, R=14, smooth=False); cv.shape(ribbon(ax, 13), BONE, 2.6, tone=BONE_D, R=9, smooth=False); cv.put(cv.mask(ellipse((213, -170), 21)), BONE)
        cv.shape(ellipse((213, -170), 17), RED, 1.6, tone=RED_D, R=12, hi='#ff9a8a', smooth=False); cv.put(cv.mask(ribbon(ax[24:], 5.2)), RED); cv.put(cv.mask(ellipse((213, -170), 13)), RED); cv.put(cv.mask(ellipse((207, -164), 4)), '#ffffff')
        for i, k in enumerate(range(34, len(ax) - 24, 13)): cv.brush([ax[k] - n[k] * 13, ax[k] - n[k] * (3 if i % 3 == 0 else 7)], 1.3, taper=(0, .1), smooth=False)


def scene(cv, broken): fire(cv); thermometer(cv); face(cv, (20, 52), broken)


def right(cv): scene(cv, False)


def left(cv): scene(cv, True)

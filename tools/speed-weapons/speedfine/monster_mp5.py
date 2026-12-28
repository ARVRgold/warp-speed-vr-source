"""BLOODMOON (mp5): a vampire bat bursts out of a blood red sky, wings over stock and handguard, a fat pale moon on the butt.
Blood red, night blue, moon bone, yellow eyes. The joke: a tiny bat at the bottom of the magazine catches the drips with its mouth."""
import numpy as np
from .monster_kit import path, ellipse, ribbon, resample, shaggy
from .monster_paint import rule
from .monster_shared_A import eye, slime, BONE, BONE_D

ID, LABEL = 'bloodmoon', 'BLOODMOON'
INK, GROUND = '#0b0714', '#d80f24'
RED, RED_D, RED_L, BLU, BLU_D, BLU_L, NIGHT, MOON, MOON_D, YEL, YEL_D, PNK = '#e3142a', '#7c0620', '#ff6a5c', '#3a48d8', '#161a66', '#8f9bff', '#12123f', '#ffeec2', '#e0a868', '#ffe02e', '#ff7a12', '#ff5a7a'

QUIET = [rule('grip', z=(-125, 46), y=(-215, -50.5)), rule('black', z=(18, 158), y=(-120, -50.5)), rule(YEL, z=(52, 76), y=(-102, -50.5), x=(0, 6)), rule(YEL, z=(158, 182), y=(-80, -48), x=(0, 9)), rule('black', z=(-85, -8), y=(88.5, 130)), rule('black', z=(56, 170), y=(79, 110)),
         rule('black', z=(503, 570), y=(20, 130)), rule('dark', z=(476, 640), y=(20, 69.5)), rule('dark', z=(560, 640)), *[rule(BONE, z=(-364 + 23 * i, -356 + 23 * i), y=(88.6 + .62 * i, 100), x=(0, 4)) for i in range(9)], rule('bright', slot=6), rule(YEL, slot=6, x=('s', -70, -33)), rule('rubber', z=(-460, -437))]
FLAT = [rule('art', z=(285, 465), y=(0, 74))]           # the wrap is a loose layer: its curvature is noise
WEAR = [((0, 92, -420), 50, .8), ((0, -78, -430), 50, .9), ((0, 92, 200), 40, .7), ((0, -65, 222), 30, .9), ((0, 8, 470), 34, .8), ((0, -280, 300), 50, .8)]


def bat(cv, c, s, deg=0):
    """A small bat silhouette."""
    with cv.at(c, s, deg):
        P = [(0, 5), (3, 9, 1), (5, 5), (12, 7), (22, 13, 1), (34, 6), (40, -5, 1), (31, -3), (26, -9, 1), (18, -4), (12, -10, 1), (6, -7), (0, -13, 1)]; P = P + [(-p[0],) + tuple(p[1:]) for p in P[-2:0:-1]]; P[0] = (0, 5); cv.put(cv.mask(path(P, True)))
        for z in (-2.6, 2.6): cv.put(cv.mask(ellipse((z, 1.5), 1.5, 1.2, 20)), YEL)


def wing(cv, top, low, wrist, tips):
    W = cv.shape(top + low, BLU, 4.0, tone=BLU_D, R=34, depth=.5, feather=8)
    with cv.inside(W):
        for q in tips:
            a, b = np.array(wrist, float), np.array(q, float); m = (a + b) / 2 + np.array([0, 7]); cv.brush([a, m, b], [5.2, 3.8, 2.4], taper=(0, .1)); cv.brush([a, m, b], [3.0, 1.8, .7], BLU_L, taper=(0, .2))
    return W


def sky(cv, seed):
    M = cv.all(); cv.put(M, RED); cv.screen(cv.rect(-480, 660, -110, 130), lambda u, v: np.clip((40 - v) / 130, 0, .7) + 0 * u, RED_D, 3.2)
    D = cv.shape(ellipse((-334, 8), 84, 84), MOON, 4.2, tone=MOON_D, R=50, depth=.52, smooth=False, drop=(RED_L, -10, 0))
    with cv.inside(D):
        for c, r in (((-372, 36), 15), ((-352, -30), 20), ((-300, 52), 12), ((-398, -14), 9), ((-318, 10), 7)): cv.shape(ellipse(c, r, r * .85), MOON_D, 0, smooth=False); cv.brush([(c[0] - r, c[1] + r * .2), (c[0] - r * .4, c[1] + r * .85), (c[0] + r * .6, c[1] + r * .75)], 2.0, taper=(.3, .4))


def face(cv, look, lids, snarl):
    # ears first
    for s in (-1, 1):
        e = lambda *q: [(62 + s * p[0],) + tuple(p[1:]) for p in q]                        # noqa: E731
        cv.shape(e((18, 60), (44, 92), (84, 104, 1), (96, 70), (90, 34), (66, 14)), BLU, 4.0, tone=BLU_D, R=16); cv.shape(e((40, 60), (56, 82), (78, 91, 1), (83, 66), (76, 40), (58, 30)), PNK, 2.4, tone=RED_D, R=14)
        for k in (0, 1): cv.brush(e((56 + k * 10, 38 + k * 6), (62 + k * 9, 56 + k * 4), (72 + k * 3, 78 - k * 6)), 1.6, taper=(.2, .6))
    H = cv.shape(shaggy([(62, 82), (100, 78), (128, 52), (134, 14), (124, -22), (100, -48), (62, -58), (24, -48), (0, -22), (-10, 14), (-4, 52), (24, 78)], 11, 12, .3, 5, where=lambda u, v, a, b: float(np.clip(.25 + abs(a), 0, 1))), BLU, 4.2, tone=BLU_D, R=40, depth=.55, smooth=False, feather=8)
    # mouth
    U = [(0, 2), (24, -8), (46, -5), (62, -10), (78, -5), (100, -8), (124, 2)]; L = [(0, 2), (12, -26), (36, -43), (62, -47), (88, -43), (112, -26), (124, 2)]; M = cv.shape(U + L[-2:0:-1], '#3d0418', 4.2, smooth=True)
    with cv.inside(M): cv.shape([(28, -34), (48, -26), (62, -29), (76, -26), (96, -34), (90, -60), (34, -60)], PNK, 2.0, tone=RED, R=9)
    q = resample(path(U), .5)
    for z, h, w in ((8, 9, 9), (22, 30, 17), (38, 11, 10), (50, 9, 9), (62, 8, 8), (74, 9, 9), (86, 11, 10), (102, 30, 17), (116, 9, 9)): y = np.interp(z, q[:, 0], q[:, 1]); cv.tooth((z, y + 3), (z + (62 - z) * .05, y - h), w, fill=BONE, tone=BONE_D, line=1.8)
    for z, h in ((36, 10), (49, 8), (75, 8), (88, 10)): cv.tooth((z, -47 + abs(z - 62) * .12), (z, -46 + abs(z - 62) * .12 + h), 9, fill=BONE, tone=BONE_D, line=1.5)
    # leaf nose
    cv.shape([(62, 42, 1), (70, 26), (80, 14), (76, 2), (62, -1), (48, 2), (44, 14), (54, 26)], PNK, 3.0, tone=RED_D, R=9); [cv.put(cv.mask(ellipse((62 + s * 8, 8), 4.4, 3, s * 30, 30))) for s in (-1, 1)]; cv.brush([(62, 34), (62, 16)], 1.8, taper=(.3, .5))
    for i, s in enumerate((-1, 1)): eye(cv, (62 + s * 36, 38), 26, 23, -s * 14, ball=YEL, shade=YEL_D, iris=RED, iris_d=RED_D, r=.46, look=(look[0], look[1]), line=4.0, lid=BLU, lid_y=lids[i])


def side(cv, seed, look, lids):
    sky(cv, seed)
    wing(cv, [(40, 60), (-40, 84), (-128, 112), (-200, 106), (-262, 84, 1)], [(-222, 60), (-228, 26, 1), (-192, 38), (-170, -6, 1), (-134, 18), (-108, -30, 1), (-60, -4), (-30, -40)], (-122, 86), [(-262, 82), (-228, 28), (-170, -4), (-108, -28)])
    wing(cv, [(90, 60), (170, 84), (250, 112), (400, 112), (500, 88, 1)], [(452, 56), (462, 14, 1), (410, 34), (374, -6, 1), (326, 26), (282, -10, 1), (240, 22), (196, -18, 1), (150, -4), (120, -40)], (252, 84), [(500, 86), (462, 16), (374, -4), (282, -8), (196, -16)])
    face(cv, look, lids, 0)


def mag(cv, seed, drop):
    M = cv.rect(176, 380, -320, -4); cv.put(M, NIGHT); cv.screen(M, .38, BLU_D, 3.0)
    f = lambda z: -86 - (np.asarray(z) - 200) * .25                                          # noqa: E731
    cv.shape(slime(170, 300, f, [(206, 34, 15), (229, 92, 18), (252, 50, 14)], 40), RED, 3.6, tone=RED_D, R=11, depth=.5, hi='#ff9a86')
    D = cv.shape([(262, -196, 1), (268, -210), (262, -220), (253, -216), (254, -206)], RED, 2.6, tone=RED_D, R=6, hi='#ff9a86')
    with cv.at((300, -254), 1.0, 26):
        for s in (-1, 1): cv.shape([(s * 10, 2), (s * 24, 14), (s * 38, 12, 1), (s * 34, -4), (s * 24, -6, 1), (s * 12, -12)], BLU, 2.4, tone=BLU_D, R=6); cv.shape([(s * 4, 10), (s * 13, 25, 1), (s * 15, 8)], BLU, 2.2, tone=BLU_D, R=4)
        cv.shape(ellipse((0, 0), 16, 15), BLU, 2.8, tone=BLU_D, R=9, smooth=False)
        for s in (-1, 1): eye(cv, (s * 7, 0), 5.6, 5.6, ball=YEL, iris=INK, iris_d=INK, r=.34, look=(-1, 2), line=1.5)
        cv.shape(ellipse((-1, 11), 7, 5), '#3d0418', 1.8, smooth=False); [cv.tooth((z, 7), (z, 12), 3.2, line=.8) for z in (-4.5, 2.5)]


def right(cv): side(cv, 1, (3, -4), ((.75, .1), (.1, .75))); mag(cv, 1, 0); [bat(cv, *q) for q in (((-392, 48), .62, 12), ((-296, -26), .5, -10), ((-364, 2), .42, 6))]


def left(cv): side(cv, 4, (0, -5), ((.35, -.1), (.1, .75))); mag(cv, 2, 0); [bat(cv, *q) for q in (((-350, 22), .95, -8), ((-398, -30), .4, 14))]

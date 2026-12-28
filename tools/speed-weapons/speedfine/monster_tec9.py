"""SLOBBER (tec9): lime slime has run over the whole pistol and grown a face; the mouth is the magazine well and the tongue is the magazine.
Lime, hot pink, ink, bone."""
import numpy as np
from .monster_kit import path, ellipse, ribbon
from .monster_paint import rule
from .monster_shared_A import eye, slime, bubbles, BONE, BONE_D

ID, LABEL = 'slobber', 'SLOBBER'
INK, GROUND = '#0b0d10', '#15131d'
LIM, LIM_D, LIM_L, PIN, PIN_D, PIN_L, GUM = '#a6f20d', '#2f8a14', '#eaffa0', '#ff3d8f', '#a80f4c', '#ffb3cf', '#3a0424'

QUIET = [rule('grip', z=(-30, 104), y=(-160, -10)), rule('black', z=(88, 171), y=(-62, -11)), rule('black', y=(88, 120)), rule('dark', z=(403, 440)), rule('black', z=(163, 255), y=(-68, -59.5)), rule('art', slot=1), rule(PIN, slot=2, x=('s', -60, -28))]
WEAR = [((0, 80, -27), 40, .7), ((0, -250, 208), 40, 1.0), ((0, 40, 400), 40, .9), ((0, -60, 210), 40, .5)]


def coat(cv, drips_low, drips_front, seed):
    # the barrel shroud: a long run of slime out to the muzzle
    F = cv.shape(slime(240, 412, 47, drips_front, 130), LIM, 2.6, tone=LIM_D, R=18, depth=.5, hi=LIM_L)
    B = cv.shape(slime(-60, 268, 14, drips_low, 130), LIM, 2.8, tone=LIM_D, R=26, depth=.5)
    with cv.inside(B): cv.screen(B, lambda u, v: np.clip((26 - v) / 70, 0, .4) + 0 * u, LIM_D, 2.8); bubbles(cv, (-10, 92, 26, 80), 7, (3, 8), LIM_L, 1.8, seed)
    return B


def mouth(cv, sway):
    """Open wide over the magazine well."""
    o = [(170, 10), (188, 24), (210, 28), (234, 24), (250, 10), (262, -20), (262, -330), (156, -330), (158, -20)]; M = cv.shape(o, GUM, 4.2, hi=None, heavy=.6)
    with cv.inside(M):
        cv.screen(M, lambda u, v: np.clip((v + 30) / 60, 0, .7) + 0 * u, INK, 2.8)
        tongue(cv, sway)
        for x, w, h in ((178, 15, 15), (195, 17, 20), (213, 16, 14), (230, 17, 21), (245, 13, 13)): cv.shape([(x - w / 2, 34, 1), (x + w / 2, 34, 1), (x + w * .42, 20 - h * .7), (x, 19 - h), (x - w * .42, 20 - h * .7)], BONE, 1.9, tone=BONE_D, R=6)


def tongue(cv, sway):
    ax = path([(209, 4), (209 + sway, -50), (208 - sway * .6, -120), (208 + sway * .4, -190), (208, -262)]); T = cv.shape(ribbon(ax, [22, 30, 34, 34, 34]), PIN, 3.0, tone=PIN_D, R=20, depth=.55, smooth=False, feather=6)
    with cv.inside(T):
        cv.brush([(209, -8), (209 + sway * .8, -60), (208 - sway * .5, -130), (208, -236)], [3.4, 3.0, 2.6, 1.2], taper=(.1, .4))
        for i, y in enumerate(np.arange(-52, -236, -17.0)):
            for s in (-1, 1): cv.shape(ellipse((208 + s * (13 + 3 * (i % 2)), y + 4 * s), 4.6, 3.6), PIN_L, 1.3, R=3, smooth=False)


def face(cv, big, small):
    eye(cv, *big, iris=PIN, iris_d=PIN_D, r=.56, line=3.4, lid=LIM, lid_y=(.62, .30), veins=9, seed=2); eye(cv, *small, iris=PIN, iris_d=PIN_D, r=.52, line=3.2, lid=LIM, lid_y=(.2, .62), seed=3)


def scene(cv, seed, dl, df, big, small, sway): coat(cv, dl, df, seed); mouth(cv, sway); face(cv, big, small)


def right(cv): scene(cv, 3, [(-6, 20, 17), (26, 30, 20), (62, 18, 15), (98, 36, 22), (140, 22, 18)], [(286, 26, 17), (318, 40, 24), (352, 18, 16), (384, 34, 20)], ((142, 56), 37, 31), ((222, 60), 24, 21), 5)


def left(cv): scene(cv, 5, [(4, 28, 20), (44, 20, 16), (80, 34, 21), (128, 18, 16), (150, 26, 17)], [(292, 40, 23), (330, 20, 16), (362, 36, 22), (394, 22, 15)], ((160, 52), 37, 31), ((234, 47), 20, 18), -5)

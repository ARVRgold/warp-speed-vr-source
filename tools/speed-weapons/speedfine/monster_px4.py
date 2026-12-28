"""TOADSTOOL (px4): the slide is the cap of a fly agaric, red with cream warts; one wart is an eye, and the whole frame is its grin.
Red, cream, ink, poison green in the eyes."""
import numpy as np
from .monster_kit import path, ellipse
from .monster_paint import rule
from .monster_shared_A import eye, grin

ID, LABEL = 'toadstool', 'TOADSTOOL'
INK, GROUND = '#10090d', '#e3132b'
RED, RED_D, CRE, CRE_D, GRN, GRN_D, GILL, GILL_L = '#ea1430', '#8d0724', '#fff1d0', '#d9a06a', '#b4ea12', '#3f8a10', '#5c0620', '#a8203c'

QUIET = [rule('black', y=(72.6, 100)), rule('grip', y=(-145, -14.5), z=(0, 146)), rule('black', z=(143, 290), y=(-80, -13.5)), rule(CRE, z=(180, 202), y=(-50, -14), x=(0, 6)), rule('bright', z=(281, 300), x=(0, 14)), rule(RED, slot=1), rule(CRE, z=(8, 30), y=(18, 50), x=(0, 7)), rule('bright', slot=0, z=(112, 164), y=(46, 70))]
WEAR = [((0, 72, 280), 26, .9), ((0, -145, 80), 60, .9), ((0, 0, 278), 24, .8), ((0, 40, 34), 22, .7)]


def wart(cv, c, a, b, deg, seed):
    rng = np.random.default_rng(seed); t = np.linspace(0, 2 * np.pi, 9, endpoint=False); r = 1 + rng.normal(0, .07, 9)
    with cv.at(c, 1.0, deg): cv.shape(np.stack([a * r * np.cos(t), b * r * np.sin(t)], 1), CRE, 2.2, tone=CRE_D, R=8, depth=.55, drop=(RED_D, 1.6, -2.4))


def cap(cv, warts):
    M = cv.rect(-40, 340, 8, 130); cv.put(M, RED); cv.screen(M, lambda u, v: np.clip((46 - v) / 40, 0, .6) + np.clip((70 - u) / 160, 0, .35), RED_D, 2.6)
    for i, (c, a, b, d) in enumerate(warts): wart(cv, c, a, b, d, i + 3)
    # brim: gills under the cap
    p = [(-40, 25), (30, 21), (90, 25), (150, 20), (210, 25), (260, 21), (340, 25)]; G = cv.shape(p + [(340, -30, 1), (-40, -30, 1)], GILL, 3.0, hi=None)
    with cv.inside(G):
        for z in np.arange(-20, 330, 9.5): cv.brush([(z, 30), (z + (z - 150) * .03, -24)], 1.5, GILL_L, taper=(0, .2), smooth=False)
        cv.screen(G, lambda u, v: np.clip((v - 8) / 16, 0, .7) + 0 * u, None, 2.4)


def scene(cv, warts, eyes):
    cap(cv, warts); grin(cv, [(26, 14), (90, 10), (160, 9), (230, 12), (276, 19)], [(26, 14), (48, -7), (100, -12), (180, -12.5), (240, -10), (276, 19)], 13, fill=CRE, tone=CRE_D, line=2.0, heavy=1.7)
    for c, a, b, k in eyes: eye(cv, c, a, b, ball=CRE, shade=CRE_D, iris=GRN, iris_d=GRN_D, line=3.2, **k)


def right(cv): scene(cv, [((74, 50), 17, 13, 10), ((258, 54), 11, 12, 0), ((264, 90), 15, 10, 0), ((52, 82), 10, 9, 0), ((168, 32), 7, 5.5, 0), ((112, 36), 8, 6, 0), ((44, 34), 6, 5, 0)], [((208, 48), 31, 25, dict(r=.62, look=(3, -1), pupil='slit', lid=RED, lid_y=(.72, .32), veins=0))])


def left(cv): scene(cv, [((88, 82), 14, 10, 0), ((134, 46), 14, 12, 0), ((96, 36), 8, 6, 0), ((130, 90), 12, 9, 0), ((62, 46), 9, 8, 0), ((262, 42), 9, 9, 0), ((264, 90), 15, 10, 0), ((172, 88), 10, 8, 0), ((46, 32), 5, 5, 0)], [((222, 48), 24, 22, dict(r=.62, look=(2, -2), pupil='slit', lid=RED, lid_y=(.5, .2))), ((176, 48), 17, 17, dict(r=.6, look=(2, -1), pupil='slit', lid=RED, lid_y=(.1, .5)))])

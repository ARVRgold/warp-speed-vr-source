"""STORM CROW (spr): a crow's head on the receiver, its violet beak the whole handguard, lightning in the gap; flight feathers on the stock.
The joke is a stolen ring: on the magazine right, worn on the beak left. Teal, violet, pale lightning yellow, ink."""
import numpy as np
from .monster_kit import path, ellipse, resample, shaggy
from .monster_paint import rule
from .monster_shared_A import eye, feather, bolt, plume, gem

ID, LABEL = 'stormcrow', 'STORM CROW'
INK, GROUND = '#0a0818', '#251760'
TEAL, TEAL_D, TEAL_L, VIO, VIO_D, VIO_L, YEL, YEL_D, NIGHT, PINK, PINK_D = '#12c2b4', '#075866', '#7ff5dc', '#8a46ff', '#38128e', '#c9a2ff', '#fff27a', '#ffb81a', '#251760', '#ff3d8a', '#8e0f56'

QUIET = [rule('rubber', z=(-260, -209.5)), rule('dark', z=(-71, -46), y=(26, 64)), rule('grip', z=(-62, 22), y=(-110, -17.2)), rule('black', y=(62.4, 80)), rule('black', z=(16, 66), y=(-54, -17.4)), rule(YEL_D, z=(30, 46), y=(-46, -17), x=(0, 5)),
         rule('dark', z=(470, 527)), rule('black', z=(436, 610), y=(-10, 4.6)), rule('black', z=(474, 612), y=(-10, 20)), rule('bright', slot=6), rule('black', slot=6, y=(57, 80)), rule('bright', z=(526, 536)), rule('black', z=(684, 700))]
WEAR = [((0, 60, -205), 45, .8), ((0, -55, -205), 45, .9), ((0, -45, 150), 26, .9), ((0, 5, 470), 34, .9), ((0, 30, 690), 30, .7), ((0, -144, 120), 40, .7)]


def ring(cv, c, s, deg):
    with cv.at(c, s, deg):
        cv.put(cv.mask(ellipse((0, 0), 26, 26))); M = cv.put(cv.mask(ellipse((0, 0), 23.4, 23.4)), YEL_D); cv.screen(M, lambda u, v: .3 + 0 * u, '#c25a08', 2.4); cv.brush([(-19, 8), (-20, -6), (-10, -18)], 2.6, YEL, taper=(.3, .3)); cv.put(cv.mask(ellipse((0, 0), 16.4, 16.4))); cv.put(cv.mask(ellipse((0, 0), 14.2, 14.2)), NIGHT)
        cv.shape([(-13, 22, 1), (-20, 36, 1), (-11, 45, 1), (11, 45, 1), (20, 36, 1), (13, 22, 1), (0, 14, 1)], PINK, 2.6, tone=PINK_D, R=9, smooth=False)
        cv.put(cv.mask(np.array([(-15, 37), (-9, 42.5), (0, 42.5), (-4, 36)], float)), '#ffd0e4'); cv.brush([(-19, 36), (19, 36)], 1.4, taper=(0, 0), smooth=False); [cv.brush([(a, 36), (0, 15)], 1.2, taper=(0, .3), smooth=False) for a in (-7, 7)]


def beak(cv, gap):
    # a pale storm flash behind it, then lower mandible, then the upper one with its hook
    F = cv.rect(140, 500, -30, 110); cv.put(F, YEL); cv.screen(F, lambda u, v: np.clip((430 - u) / 260, .0, .85) + 0 * v, YEL_D, 3.0); cv.rays((330, 34), 60, 260, 16, 4.5, YEL_D, a0=-70, a1=80, seed=4)
    cv.shape([(110, 40), (150, 34), (300, 26), (420, 24 - gap, 1), (400, 14 - gap), (110, -24)], INK, 0)
    cv.shape([(120, 12), (150, 16), (240, 17 - gap * .7), (330, 17 - gap), (408, 21 - gap, 1), (380, 3 - gap * .5), (320, -12), (200, -26), (120, -26)], VIO, 3.6, tone=VIO_D, R=16, depth=.5)
    U = cv.shape([(112, 96), (112, 34), (140, 22, 1), (220, 27), (320, 26), (396, 25), (420, 18), (433, -3, 1), (446, 18), (442, 36), (416, 53), (362, 66), (290, 76), (200, 92)], VIO, 4.2, tone=VIO_D, R=24, depth=.45, feather=7)
    with cv.inside(U):
        cv.brush([(190, 63), (290, 57), (370, 49), (420, 36)], [3.6, 4.2, 2.6], VIO_L, taper=(.4, .5)); cv.shape(ellipse((200, 46), 15, 5.4, 6), INK, 0, smooth=False); cv.brush([(184, 53), (202, 56), (222, 52)], 1.8, taper=(.3, .4))
        for z in (262, 288, 314): cv.stripe((z, 40), (z + 14, 31), 2.2, 2)
    return U


def crow(cv, gap, look, lids):
    M = cv.rect(-80, 175, -56, 130); cv.put(M, TEAL); cv.screen(M, lambda u, v: np.clip((22 - v) / 70, 0, .8) + np.clip((-10 - u) / 60, 0, .4), TEAL_D, 2.8)
    beak(cv, gap)
    # body feathers, back to front
    rows = [(-36, 58, 62, 27), (-30, 34, 62, 26), (-12, 8, 62, 26), (26, 62, 62, 27), (28, 38, 62, 26), (24, 12, 62, 26), (40, -8, 60, 26), (84, -22, 52, 28), (112, -26, 50, 28), (140, -24, 46, 26), (62, 14, 60, 28), (92, -4, 52, 28), (124, -8, 46, 26)]
    for i, (z, y, L, w) in enumerate(rows): a = np.radians(188 + 26 * np.clip((40 - y) / 50, 0, 1) + np.clip((z - 40) / 100, 0, 1) * 50); plume(cv, (z + 14, y + 4), (z + 14 + L * np.cos(a), y + 4 + L * np.sin(a)), w, (TEAL, VIO, TEAL)[i % 3], (TEAL_D, VIO_D, TEAL_D)[i % 3], bend=3, line=2.4)
    # head: a clean teal mask with a shaggy nape
    H = cv.shape(shaggy([(66, 100), (66, 50), (72, 14), (92, -6), (124, -8), (148, 6), (160, 24), (156, 44), (170, 66), (176, 100)], 12, 13, -.6, 4, where=lambda u, v, a, b: float(np.clip((96 - u) / 24, 0, 1))), TEAL, 3.0, tone=TEAL_D, R=26, depth=.5, smooth=False)
    eye(cv, (118, 33), 27, 24, -4, ball=YEL, shade=YEL_D, iris=PINK, iris_d=PINK_D, r=.56, look=look, line=4.2, lid=TEAL, lid_y=lids)
    for y, L in ((-2, 16), (3, 12)): cv.brush([(146, y + 10), (146 + L, y + 12)], 1.8, taper=(0, .8))


def wing(cv, seed):
    M = cv.rect(-270, -60, -90, 100); cv.put(M, NIGHT); cv.screen(M, .4, VIO_D, 3.0)
    for i, (b, w, y0) in enumerate((((-222, -92), 40, 26), ((-240, -56), 42, 32), ((-262, -22), 44, 38), ((-276, 12), 44, 44), ((-280, 44), 44, 50), ((-262, 76), 40, 58))): feather(cv, (-54, y0), b, w, (TEAL, VIO)[i % 2], (TEAL_D, VIO_D)[i % 2], bend=(-9, -8, -5, -3, 0, 2)[i], line=2.8, nick=((.62, .8) if i % 2 else (.7,)) if i < 4 else ())
    for i, y in enumerate((34, 44, 54, 66)): feather(cv, (-40, y), (-118, y - 12 + i * 5), 24, (TEAL, TEAL)[i % 2], TEAL_D, line=2.0, shaft=False)


def silencer(cv, pts):
    M = cv.rect(526, 720, -5, 100); cv.put(M, NIGHT); cv.screen(M, lambda u, v: np.clip((u - 560) / 150, 0, .7) + 0 * v, VIO, 3.2); bolt(cv, pts, 24, YEL, YEL_D, 2.6)


def right(cv):
    wing(cv, 1); crow(cv, 13, (4, -1), (.8, .25)); silencer(cv, [(512, 50), (566, 56), (556, 40), (622, 50), (612, 34), (700, 42)])
    bolt(cv, [(168, 18), (226, 24), (218, 12), (290, 22), (282, 9), (352, 20), (346, 8), (440, 16)], 11, YEL, YEL_D, 1.6)
    M = cv.rect(50, 180, -170, -54.6); cv.put(M, NIGHT); cv.screen(M, .35, VIO_D, 3.0);
    ring(cv, (112, -110), .92, 14)


def left(cv):
    wing(cv, 2); crow(cv, 4, (4, 2), (.35, .75)); silencer(cv, [(512, 40), (572, 34), (562, 50), (628, 38), (618, 56), (700, 46)])
    cv.shape([(300, -30), (290, 4), (288, 36), (300, 90), (326, 90), (314, 36), (316, 4), (326, -30)], YEL_D, 3.6, tone='#c25a08', R=9, hi=YEL); gem(cv, (302, 34), 24, PINK, PINK_D, '#ffc0dc', 3.4)
    M = cv.rect(50, 180, -170, -54.6); cv.put(M, NIGHT); cv.screen(M, .35, VIO_D, 3.0); bolt(cv, [(86, -48), (112, -82), (92, -88), (124, -118), (108, -122), (136, -156)], 26, YEL, YEL_D, 2.6)

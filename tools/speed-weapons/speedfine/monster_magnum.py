"""SNAKE OIL (magnum): a fat rattler, its open jaws at the muzzle, its body wound through the frame; the cylinder is the rattle.
Emerald and gold, bone, a red forked tongue. The joke: the bottle of snake oil on the left, and the snake that drank it."""
import numpy as np
from .monster_kit import path, ellipse, ribbon, resample
from .monster_paint import rule
from .monster_shared_A import eye, jaws, bubbles, BONE, BONE_D

ID, LABEL = 'snakeoil', 'SNAKE OIL'
INK, GROUND = '#07120e', '#0a3d30'
EME, EME_D, EME_L, GOLD, GOLD_D, GOLD_L, DARK, RED, RED_D, GUM, PALE = '#0fb866', '#055238', '#7ff0a8', '#ffc42e', '#c2660a', '#ffef9a', '#0a3d30', '#ff2440', '#8c0520', '#4a0618', '#ffe9a8'

QUIET = [rule('black', y=(86.4, 105), z=(340, 380)), rule('black', z=(20, 36), y=(84, 105)), rule('dark', z=(-10, 34), y=(56, 102), x=(0, 4.6)), rule('grip', z=(-40, 53), y=(-100, -6.5), x=(0, 14.2)), rule('grip', z=(-40, 1), y=(-100, 22), x=(0, 14.2)), rule('#1b1c1f', z=(54, 140), y=(-50, -5.2)), rule(RED, z=(98, 118), y=(-30, -5), x=(0, 4)),
         rule('dark', z=(136, 154), y=(-16, -4)), rule('steel', z=(388, 396), x=(0, 9), y=(56, 80))]
WEAR = [((0, 84, 385), 24, .9), ((0, 88, 45), 24, .8), ((0, 34, 170), 24, .8), ((0, -4, 150), 26, .9), ((0, 46, 384), 20, .8)]


def body(cv, pts, w, k=26, line=3.4):
    """The snake: emerald tube, gold diamonds with ink edges down its middle, pale belly on its lower side."""
    p = resample(path(pts), 1.0); ww = np.interp(np.linspace(0, 1, len(p)), np.linspace(0, 1, len(w)), w); B = cv.shape(ribbon(p, ww), EME, line, tone=EME_D, R=float(max(w)), depth=.5, smooth=False, drop=(INK, 0, -3)); d = np.gradient(p, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]; n = np.stack([-d[:, 1], d[:, 0]], 1)
    with cv.inside(B):
        for i in range(k // 2, len(p), k):
            q, a, b = p[i], d[i] * k * .47, n[i] * ww[i] * .66; D = lambda f: np.array([q + a * f, q + b * f, q - a * f, q - b * f])                             # noqa: E731
            cv.put(cv.mask(D(1.0))); cv.put(cv.mask(D(.74)), GOLD); cv.screen(cv.mask(D(.74)), lambda u, v: np.clip((q[1] + 6 - v) / 22, 0, .7) + 0 * u, GOLD_D, 2.2); cv.put(cv.mask(D(.26)))
            for s in (-1, 1): e = p[min(i + k // 2, len(p) - 1)] + n[min(i + k // 2, len(p) - 1)] * s * ww[i] * .92; cv.put(cv.mask(ellipse(e, 3.6)), GOLD_L)
    return B


def head(cv, look, lids):
    lip = [(286, 47), (300, 60), (326, 66), (356, 67), (410, 65)]; jaw = [(286, 47), (304, 47), (330, 50), (360, 52), (410, 55)]
    J = cv.shape([(262, 48), (286, 47)] + jaw[1:] + [(410, 24), (340, 24), (270, 14)], PALE, 3.0, tone=GOLD_D, R=12)
    with cv.inside(J): [cv.brush([(z, 52), (z + 5, 40), (z + 2, 26)], 1.7, taper=(.2, .3)) for z in np.arange(286, 400, 14)]
    H = cv.shape([(226, 110), (222, 74), (228, 40), (250, 25), (274, 31), (286, 47, 1), (300, 60), (326, 66), (356, 67), (410, 65), (410, 110)], EME, 4.0, tone=EME_D, R=20, depth=.5, feather=6)
    with cv.inside(H):
        cv.shape([(228, 36), (250, 26), (272, 34), (290, 54), (276, 52), (254, 42)], PALE, 1.8, tone=GOLD_D, R=6); cv.shape([(300, 90), (330, 80), (366, 79), (410, 76), (410, 110), (300, 110)], GOLD, 2.0, tone=GOLD_D, R=8); cv.put(cv.mask(ellipse((376, 72.5), 5, 2.8, 20)))
    jaws(cv, lip, jaw, [(.55, 9, 8), (.86, 9, 8)], [(.40, 7, 7), (.90, 9, 7)], gum=GUM, line=1.9, tongue=lambda c: (c.brush([(300, 52), (330, 58), (352, 58)], 3.6, RED, taper=(0, 0)), c.brush([(350, 58), (368, 62), (384, 60)], 2.0, RED, taper=(0, .4)), c.brush([(350, 58), (368, 55), (384, 57)], 2.0, RED, taper=(0, .4))))
    cv.tooth((334, 69), (330, 45), 11, bend=-2, fill=BONE, tone=BONE_D, line=1.8); cv.tooth((366, 69), (362, 47), 10, bend=-2, fill=BONE, tone=BONE_D, line=1.8)
    eye(cv, (262, 64), 23, 18, -8, ball=GOLD, shade=GOLD_D, iris=RED, iris_d=RED_D, r=.66, look=look, pupil='slit', line=3.8, lid=EME, lid_y=lids)


def rattle(cv):
    """The cylinder: five fat rings of a rattle, bone and gold."""
    M = cv.rect(79, 139, 8, 80); cv.put(M, BONE); z = [78, 91, 104, 117, 130, 142]
    for i in range(5):
        S = cv.shape([(z[i], 0), (z[i], 90), (z[i + 1] - 3, 92), (z[i + 1], 60), (z[i + 1] + 1, 45), (z[i + 1], 30), (z[i + 1] - 3, -2)], (GOLD, BONE)[i % 2], 3.0, tone=(GOLD_D, BONE_D)[i % 2], R=8, depth=.55)
        with cv.inside(S): cv.brush([(z[i] + 6, 22), (z[i] + 8, 46), (z[i] + 6, 70)], 1.6, taper=(.4, .4))


def bottle(cv):
    """A squat bottle of snake oil, half empty."""
    with cv.at((40, 40), 1.0, 0, True):
        cv.shape([(-6, 30, 1), (-7, 39, 1), (7, 39, 1), (6, 30, 1)], GOLD_D, 2.4); G = cv.shape([(-6.5, 30, 1), (-6.5, 18), (-17, 9), (-18, -26), (-14, -31), (14, -31), (18, -26), (17, 9), (6.5, 18), (6.5, 30, 1)], '#d8f8e0', 3.2, tone='#7ac8a0', R=8)
        with cv.inside(G): cv.shape([(-30, 0), (-10, 3), (10, -2), (30, 1), (30, -50, 1), (-30, -50, 1)], RED, 2.0, tone=RED_D, R=10); bubbles(cv, (-10, 10, -22, -6), 4, (2, 3.4), RED_L, 1.0, seed=2); cv.brush([(-12, 6), (-13, -8), (-12, -22)], 2.0, '#ffffff', taper=(.2, .5))


RED_L = '#ff9a9a'


def side(cv, look, lids, bot):
    M = cv.all(); cv.put(M, DARK); cv.scales(cv.rect(-20, 420, -20, 110), 11, None, EME_D, 1.1, seed=4)
    if bot: H = cv.put(cv.rect(-20, 78, -20, 110), DARK); cv.screen(H, lambda u, v: np.clip(1.05 - np.hypot(u - 40, v - 36) / 48, 0, .9), GOLD, 3.0); body(cv, [(250, 58), (205, 57), (165, 58), (130, 84), (80, 92), (30, 92)], (24, 24, 22, 14, 10, 6)); body(cv, [(180, 20), (150, 24), (120, 4), (84, 2), (56, -4)], (8, 14, 13, 12, 9)); bottle(cv)
    else: body(cv, [(172, 24), (150, 26), (120, 4), (84, 4), (52, 16), (34, 44), (44, 74), (90, 90), (140, 88)], (6, 14, 14, 15, 18, 19, 16, 13, 10)); body(cv, [(250, 58), (205, 57), (165, 60), (138, 88)], (24, 24, 22, 14))
    head(cv, look, lids); rattle(cv)
    # black grip panels, with an eye in the medallion
    cv.put(cv.mask(np.array([(-50, -115), (-50, -20), (-12, 3), (0, 4), (14, -4), (30, -6.5), (58, -6.5), (58, -115)], float)), '#17181a'); eye(cv, (6, -32), 9.4, 12.4, -8, ball=GOLD, shade=GOLD_D, iris=GOLD_L, iris_d=GOLD, r=.62, pupil='slit', line=2.2)


def right(cv): side(cv, (5, -1), (.95, .30), False)


def left(cv): side(cv, (5, -4), (.25, .60), True)

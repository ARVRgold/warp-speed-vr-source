"""HORNET (mp9): the hornet flies backward at you: head at the rear of the receiver, striped abdomen toward the muzzle, and the silencer is its stinger.
Hazard yellow, ink, crimson eye, pale wings. The stock bar is a feeler that fades to ink; honeycomb on the magazine with someone at home."""
import numpy as np
from .monster_kit import path, ellipse, ribbon, resample, shaggy, horn
from .monster_paint import rule
from .monster_shared_A import eye, grin, jaws, slime, BONE, BONE_D

ID, LABEL = 'hornet', 'HORNET'
INK, GROUND = '#0f0b10', '#ffc60a'
YEL, YEL_D, YEL_L, CRI, CRI_D, CRI_L, WNG, WNG_D, AMB, AMB_D, BLK = '#ffc90f', '#e07400', '#fff08a', '#f0143c', '#74041e', '#ff8a96', '#d9f3f0', '#5fa8b4', '#ff9a12', '#a84a04', '#1a141c'

QUIET = [rule('rubber', z=(-420, -350)), rule('black', z=(-420, -350)), rule('black', y=(-120, 7.4)), rule('black', y=(78.6, 90)), rule('black', z=(-117, -96.5)), rule(CRI, z=(82, 98), y=(-22, 4), x=(0, 5)), rule(CRI, z=(54, 70), y=(-3, 7), x=(10, 30)), rule('art', slot=1),
         rule('bright', slot=2), rule(CRI, slot=2, x=('s', -70, -33)), rule('dark', z=(413, 430), slot=3), rule('dark', z=(255, 268), slot=3)]
WEAR = [((0, 78, -60), 34, .8), ((0, 40, 238), 28, .8), ((0, 60, 262), 26, .8), ((0, -220, 38), 40, .9), ((0, 50, -340), 40, .7), ((0, 45, 405), 34, .7)]


def band(cv, z, w, bulge, seed):
    """One ink ring of the abdomen, wavy on its front edge."""
    y = np.linspace(-20, 118, 40); q = ((y - 44) / 60) ** 2; rng = np.random.default_rng(seed); a = z - bulge * q; b = a + w + 4.5 * np.sin(y / 60 * 2 * np.pi + rng.uniform(0, 6)) + 2 * np.sin(y / 17 + rng.uniform(0, 6)); cv.put(cv.mask(np.vstack([np.stack([a, y], 1), np.stack([b, y], 1)[::-1]])))


def abdomen(cv):
    M = cv.rect(60, 270, -20, 120); cv.put(M, YEL); cv.screen(M, lambda u, v: np.clip((40 - v) / 44, 0, .85) + np.clip((v - 66) / 60, 0, .4) + 0 * u, YEL_D, 2.8)
    for i, (z, w) in enumerate(((100, 19), (138, 19), (175, 18), (210, 17), (242, 24))): band(cv, z, w, 13, i)
    # stinger on the silencer
    M = cv.rect(255, 460, -10, 100); cv.put(M, BLK); cv.rays((250, 45), 40, 210, 11, 1.7, CRI, a0=-24, a1=24, seed=2); cv.shape(horn((250, 45), (408, 44), 56, 0, power=.62), BONE, 3.8, tone=AMB, R=17, depth=.5, smooth=False, hi='#ffffff', feather=6)
    cv.shape([(262, 74, 1), (286, 66), (292, 45), (286, 24), (262, 16, 1), (240, 16, 1), (240, 74, 1)], YEL, 3.4, tone=YEL_D, R=12)
    cv.shape([(398, 40, 1), (405, 27), (399, 19), (391, 22), (391, 30)], CRI, 2.4, tone=CRI_D, R=6, hi=CRI_L)


def wing(cv, c, L, w, deg, seed):
    with cv.at(c, 1.0, deg):
        P = [(0, -4), (L * .3, -w * .34), (L * .7, -w * .5), (L * .96, -w * .22), (L, w * .16), (L * .8, w * .46), (L * .4, w * .42), (0, 5)]; W = cv.shape(P, WNG, 3.4, tone=WNG_D, R=14, depth=.42)
        with cv.inside(W):
            for a, b, d in ((.0, .0, 0), (.02, .24, 0), (-.02, -.26, 0)): cv.brush([(0, a * w), (L * .5, b * w * 1.1), (L, b * w * 1.7)], 1.9, taper=(0, .3))
            for x in (.34, .52, .7, .84): cv.brush([(L * x, -w * .5), (L * (x + .05), 0), (L * x, w * .5)], 1.4, taper=(.1, .1))


def compound(cv, c, a, b, deg, brow):
    with cv.at(c, 1.0, deg):
        M = cv.shape([(-a, -b * .2), (-a * .7, b * .8), (0, b), (a * .75, b * .75), (a, 0), (a * .6, -b * .9), (0, -b), (-a * .7, -b * .85)], CRI, 4.4, tone=CRI_D, R=b * .9, depth=.55)
        with cv.inside(M):
            p = 7.4; h = np.radians(np.arange(6) * 60 + 30)
            for i in range(-7, 8):
                for j in range(-7, 8):
                    x, y = (i + .5 * (j % 2)) * p, j * p * .866; q = np.stack([x + p * .43 * np.cos(h), y + p * .43 * np.sin(h)], 1); d = np.hypot(x / a, y / b)
                    if d < 1.15: cv.put(cv.mask(q), CRI_L if (x + a * .25) ** 2 + (y - b * .30) ** 2 < 95 else ('#ff3a58' if (x + a * .2) ** 2 + (y - b * .2) ** 2 < 420 else CRI if d < .8 else CRI_D))
            cv.put(cv.mask(ellipse((-a * .36, b * .42), a * .20, b * .15, 24)), '#ffffff')
        if brow: cv.shape([(-a * 1.25, b * .30, 1), (-a * .4, b * .70), (a * 1.2, b * 1.30, 1), (a * 1.1, b * 1.8), (-a * .6, b * 1.5), (-a * 1.4, b * .9)], YEL, 3.8, tone=YEL_D, R=8)


def head(cv, mad):
    # furry collar, then the head
    cv.shape(shaggy([(18, 104), (74, 100), (92, 60), (92, 30), (76, -6), (18, -10)], 13, 10, .2, 3, where=lambda u, v, a, b: float(np.clip(a, 0, 1))), BLK, 3.0, smooth=False); C = cv.shape(shaggy([(14, 104), (52, 100), (62, 60), (62, 30), (52, -6), (14, -10)], 12, 9, .2, 8, where=lambda u, v, a, b: float(np.clip(a, 0, 1))), YEL, 2.6, tone=YEL_D, R=20, smooth=False)
    with cv.inside(C): cv.fur(C, 0, 13, 1.0, 9, None, 2, .7)
    H = cv.shape([(-134, 40), (-118, 78), (-84, 100), (-20, 106), (24, 96), (36, 60), (34, 24), (18, -6), (-40, -16), (-104, -8), (-130, 12)], YEL, 4.0, tone=YEL_D, R=30, depth=.5, feather=7)
    with cv.inside(H): cv.shape([(-2, 110), (6, 78), (20, 52), (40, 40), (60, 100)], BLK, 0); [cv.put(cv.mask(ellipse(q, r))) for q, r in (((16, 34), 3.4), ((22, 22), 2.4), ((8, 26), 2.0))]
    compound(cv, (-28, 50), 33, 23, -8, mad)
    if mad: grin(cv, [(-102, 27), (-70, 20), (-30, 19), (12, 22)], [(-102, 27), (-86, 13), (-50, 8.5), (-14, 10), (12, 22)], 7, fill=BONE, tone=BONE_D, line=2.1, heavy=1.6)
    else:
        jaws(cv, [(-102, 30), (-70, 23), (-30, 21), (14, 27)], [(-102, 30), (-88, 9), (-50, 3), (-10, 6), (14, 27)], [(.16, 10, 9), (.32, 13, 11), (.5, 10, 9), (.68, 13, 11), (.84, 10, 9)], [], gum='#4a0416', line=1.8, tongue=lambda c: c.shape([(-74, 0), (-60, 12), (-38, 13), (-18, 0)], CRI, 1.8, tone=CRI_D, R=6))
    cv.brush([(-60, 92), (-80, 78), (-92, 62)], 3.0, taper=(.1, .5))


def feeler(cv):
    M = cv.rect(-450, -112, -20, 80); cv.put(M, YEL); cv.screen(M, lambda u, v: np.clip((42 - v) / 18, 0, .8) + 0 * u, YEL_D, 2.6)
    cv.screen(M, lambda u, v: np.clip((-150 - u) / 190, 0, 1.0) + 0 * v, None, 4.0)


def comb(cv, seed, home):
    M = cv.rect(-20, 100, -260, -100); cv.put(M, AMB); cv.screen(M, .3, AMB_D, 2.6); h = np.radians(np.arange(6) * 60 + 30); r = 15.0
    for j in range(6):
        for i in range(-1, 4):
            c = np.array([10 + (i + .5 * (j % 2)) * r * 1.86, -122 - j * r * 1.62]); q = np.stack([c[0] + r * .92 * np.cos(h), c[1] + r * .92 * np.sin(h)], 1); full = (i * 7 + j * 5 + seed) % 3; cv.put(cv.mask(np.stack([c[0] + r * 1.02 * np.cos(h), c[1] + r * 1.02 * np.sin(h)], 1))); cv.shape(q, YEL if full else BLK, 0, tone=YEL_D if full else None, R=6, smooth=False)
            if full: cv.brush([(c[0] - 6, c[1] + 4), (c[0] - 1, c[1] + 8)], 1.6, YEL_L, taper=(.2, .3))
    eye(cv, home, 15, 13, ball=BONE, iris=CRI, iris_d=CRI_D, r=.5, look=(-2, 1), line=3.0, lid=YEL, lid_y=(.1, .5))
    cv.shape(slime(-30, 110, -104, [(24, 34, 15), (50, 18, 12)], -60), YEL, 3.0, tone=YEL_D, R=8, hi=YEL_L)


def side(cv, mad, seed, home): feeler(cv); abdomen(cv); wing(cv, (58, 62), 176, 46, 9, seed); head(cv, mad); comb(cv, seed, home)


def right(cv): side(cv, True, 1, (38, -170.6))


def left(cv): side(cv, False, 2, (38, -170.6))

"""DUST DEVIL (lever): a whirlwind with horns and a bad temper fills the receiver; his tail winds away along the stock and somebody has tried to tie him
down with a lasso. What he has picked up so far flies along the forend: a cow on one side, a cactus on the other. Sand, purple, bone."""
import numpy as np
from .monster_kit import path, ellipse, horn, ribbon, resample, normals, shaggy
from .monster_paint import rule
from .monster_shared_C import ramp, glow, dot, panel, both, line, outline, eye, along, grin

ID, LABEL = 'dustdevil', 'DUST DEVIL'
INK, GROUND = '#12081f', '#5a24b0'
SND, SND_D, SND_L, PUR, PUR_D, PUR_L, BONE, BONE_D, GRN, GRN_D, HOT = '#ffc95c', '#d47a2a', '#fff0bf', '#5a24b0', '#2b0f66', '#a678ff', '#fff2dc', '#d9a05c', '#35b56a', '#0c6a44', '#ff3d7a'

QUIET = [rule('black', slot=1, z=(146.5, 645)), rule(SND, slot=1, z=(264, 281), y=(2, 48), x=(13.2, 30)), rule(SND, slot=1, z=(400, 423), y=(2, 48), x=(12.8, 30)), rule(SND, slot=1, z=(161, 167), y=(36, 64)), rule(SND, slot=1, z=(562, 569), y=(36, 64)), rule('rubber', slot=1, z=(-346, -334.5)),
         rule('black', slot=1, z=(-334.5, -244), y=(-107, 41)), rule('brass', slot=1, z=(-294, -256), y=(-43, 12)), rule('black', slot=1, z=(-225, -190), y=(-80, -44)), rule('black', slot=1, z=(-100, -42.6), y=(15, 42)), rule('black', slot=1, z=(-50, 100), y=(-35, -.8)), rule(SND, slot=1, z=(-2, 18), y=(-30, -.8)),
         rule(BONE, slot=2), rule(PUR_L, slot=2, y=(-104, -90)), rule(PUR, slot=3), rule(SND, slot=3, z=(594, 620)), rule('dark', slot=4), rule(SND, slot=4, z=(-40, -13)), rule('black', slot=5), rule('grip', slot=5, z=(-16, 58), y=(-112, -84))]
WEAR = [((0, 70, 140), 40, .5), ((0, 0, -40), 30, .4), ((0, 45, -330), 28, .5), ((0, -105, -320), 40, .7)]


def lens(cv, c, w, h, deg=0, k=0.0, fill=SND, tone=SND_D, line_=3.0):
    """One turn of the whirlwind: a flat leaf with torn, pointed ends."""
    with cv.at(c, 1.0, deg):
        M = cv.shape([(-w, h * .55 + k, 1), (-w * .62, h * .92), (0, h), (w * .62, h * .92), (w, h * .55 - k, 1), (w * .70, -h * .55), (0, -h), (-w * .70, -h * .55)], fill, line_, tone=tone, R=h * 1.1, depth=.62)
        with cv.inside(M): cv.brush([(-w * .78, h * .50), (-w * .35, h * .18), (w * .20, h * .10)], [.8, h * .20, .8], SND_L, taper=(.3, .6), smooth=False)
    return M


def gust(cv, p, w, color, r=0, s=1):
    """A stroke of wind; r = radius of the curl at its end (s = side)."""
    q = path(p)
    if r: d = q[-1] - q[-4]; d /= np.linalg.norm(d); n = np.array([-d[1], d[0]]) * s; t = np.linspace(0, 1, 60); a = 2 * np.pi * 1.25 * t; R = r * (1 - .72 * t); c = q[-1] + n * r; q = np.vstack([q, c + (-n * np.cos(a)[:, None] + d * np.sin(a)[:, None]) * R[:, None]])
    cv.brush(q, w, color, taper=(.35, .25), smooth=False)


def ground(cv, seed):
    M = panel(cv, -360, 460, -125, 160, PUR); cv.screen(cv.rect(-42, 146, -5, 160), glow((52, 38), 40, .0, 110, .9, .7), PUR_D, 2.8); cv.screen(cv.rect(146, 460, -10, 160), ramp(2, .85, 34, .0, 'v'), PUR_D, 2.8); cv.screen(cv.rect(-360, -42, -125, 160), ramp(-60, .7, 40, .10, 'v'), PUR_D, 2.8)
    # wind over the back: what the shooter sees
    p = [(-332, 55), (-290, 57.5), (-230, 57), (-164, 53)]; cv.brush(p, 7.5, taper=(.4, .5)); cv.brush(p, 5.0, SND, taper=(.4, .5))
    rng = np.random.default_rng(seed)
    for z0, z1 in ((-124, -46), (-10, 140), (150, 200), (240, 400)):
        for i, v in enumerate(np.arange(54 if z0 < -40 or z0 > 140 else 78, 96, 9.0)): a = z0 + (z1 - z0) * .3 * rng.random(); b = z1 - (z1 - z0) * .3 * rng.random(); cv.brush([(a, v), ((a + b) / 2, v + 2.5), (b, v)], [1.0, 3.4, .8], PUR_L if i % 2 == 0 else SND, taper=(.3, .6), smooth=False)


def tail(cv, seed):
    """The funnel, lying down along the stock, thinner with every turn."""
    for i, t in enumerate(np.linspace(1, 0, 24)):
        z = -316 + 316 * (1 - t); y = np.interp(z, [-316, -200, -150, -100, -50, 0], [28, 28, 22, 15, 15, 14]); w = np.interp(z, [-316, -230, -140, -80, -30, 5], [9, 19, 23, 21, 24, 27]); h = np.interp(z, [-316, -160, 0], [5.0, 7.0, 9.0]); f, d = (PUR_L, PUR) if i % 3 == 2 else (SND, SND_D)
        lens(cv, (z, y + 2.0 * np.sin(z / 14 + seed)), w, h, 62, 0, f, d, 2.4)
    # the props of the stock: bands of the same wind
    B = cv.rect(-336, -150, -125, 9)
    with cv.inside(B):
        for i, z in enumerate(np.arange(-336, -140, 27.0)): yy = np.interp(z, [-320, -158], [-88, -12]); lens(cv, (z, yy), 20, 5.5, 64, 0, line_=2.0)
        for y in (-22, 0): lens(cv, (-318, y), 20, 5.5, -20, 0, line_=2.0)


def devil(cv, seed, right_side):
    c = np.array([59.0, 0.0])
    with cv.at(c, 1.0, 0):
        # the turns from the foot up; the horns grow out from under his hat brim of wind
        T = ((-28, 5, 40, 9, 6), (-12, 15, 54, 10, 3), (-3, 27, 60, 11, -2), (0, 40, 62, 12, 2), (0, 54, 58, 13, -1), (0, 68, 44, 10, 0))
        for i, (cx, y, w, h, d) in enumerate(T):
            if i == 3:
                for g in both(cv): cv.shape(horn((42, 40), (79, 61), 23, -12, power=.62), BONE, 3.2, tone=BONE_D, R=8, smooth=False, hi='#ffffff'); cv.brush([(68, 40), (70, 46), (66, 51)], 1.8, taper=(.2, .3))
            lens(cv, (cx, y), w, h, d, 2.5, line_=3.2)
        # face
        for g in both(cv): cv.put(cv.mask(path([(3, 36, 1), (12, 50), (30, 60), (45, 59), (50, 48), (40, 33), (16, 30)], True)))
        eye(cv, (-26, 44), 20, 13.5, -14, ball='#fff7c8', shade=SND, iris=HOT, iris_d='#8a0f5a', r=.60, look=(6, -2), pupil='pin', line=2.6, lid=PUR_D, lid_y=(.95, .10), seed=seed); eye(cv, (26, 44), 20, 13.5, 14, ball='#fff7c8', shade=SND, iris=HOT, iris_d='#8a0f5a', r=.60, look=(-6, -2), pupil='pin', line=2.6, lid=PUR_D, lid_y=(.10, .95), seed=seed + 1)
        grin(cv, [(-44, 27), (-22, 22.5), (0, 21), (22, 22.5), (44, 27)], [(-44, 25), (-26, 9), (0, 4), (26, 9), (44, 25)], 7, line=2.6, heavy=1.6)
        for g in both(cv): cv.brush([(40, 31), (47, 28), (50, 21)], 3.0, taper=(.2, .3))
    # gusts leaving him
    for p, w, col, r, s in (([(150, 8), (134, 14), (118, 12)], 3.4, PUR_L, 0, 1), ([(104, 6), (122, 5), (132, 8)], 3.4, SND, 6, 1)): gust(cv, p, w, col, r, s)


def cow(cv):
    """Upside down and not enjoying it."""
    with cv.at((338, 20), .95, 5):
        cv.brush([(-38, -2), (-48, 6), (-52, -4), (-46, -9)], 3.0, taper=(0, .1)); cv.shape(ellipse((-46, -10), 4, 3), INK, .8, smooth=False)
        for x, d in ((-26, -6), (-15, 5), (13, -5), (24, 7)): cv.shape([(x - 4.5, 4, 1), (x + 4.5, 4, 1), (x + d + 3.6, 19, 1), (x + d - 3.6, 19, 1)], BONE, 2.2, tone=BONE_D, R=3); cv.shape([(x + d - 4.2, 16, 1), (x + d + 4.2, 16, 1), (x + d + 4.0, 21.5, 1), (x + d - 4.0, 21.5, 1)], INK, 1.0)
        cv.shape([(-10, 9), (-7, 17), (0, 18.5), (7, 17), (10, 9)], '#ffa0b8', 2.0, tone=HOT, R=4); [cv.shape(ellipse((x, 19), 1.7, 3.2), '#ffa0b8', 1.4, smooth=False) for x in (-4.5, 0.5, 5)]
        B = cv.shape([(-38, 0), (-34, 10), (-14, 12.5), (12, 12), (32, 9), (36, -2), (28, -13), (0, -14.5), (-28, -13)], BONE, 3.0, tone=BONE_D, R=8)
        with cv.inside(B): [cv.put(cv.mask(path(q, True))) for q in ([(-40, 4), (-30, 14), (-20, 8), (-24, -2), (-34, -6)], [(-10, -20), (-12, -6), (0, -2), (10, -7), (8, -20)], [(14, 16), (12, 6), (22, 2), (30, 8), (28, 18)])]
        for g in (1, -1): cv.shape(ellipse((40, -7 + g * 11), 3.6, 7, g * 20), BONE, 1.8, tone=BONE_D, R=3, smooth=False)
        H = cv.shape([(28, -7), (32, 4), (44, 6), (58, 2), (62, -7), (58, -16), (44, -20), (32, -18)], BONE, 2.8, tone=BONE_D, R=6)
        with cv.inside(H): cv.put(cv.mask(ellipse((36, 2), 8, 6))); 
        cv.shape([(54, 1), (62, 0), (66, -7), (62, -14), (54, -15), (51, -7)], '#ffa0b8', 2.2, tone=HOT, R=4); [dot(cv, (60, y), 1.3, 1.9) for y in (-3, -11)]
        for y in (-1.0, -12.5): cv.shape(ellipse((44, y), 5.6, 5.2), '#ffffff', 1.8, smooth=False); dot(cv, (45.5, y), 1.8)


def cactus(cv):
    """Holding on to nothing at all; the hat has already left."""
    with cv.at((338, 24), 1.0, 0):
        for p, w in (([(-6, 4), (-10, 13), (-24, 14)], 5.2), ([(4, -4), (8, -13), (-8, -14)], 5.2)): cv.shape(ribbon(path(p), np.interp(np.linspace(0, 1, len(path(p))), [0, .8, 1], [w, w, w * .55])), GRN, 2.6, tone=GRN_D, R=5, smooth=False)
        p = path([(-50, -3), (-20, 1), (14, 1), (34, 3)]); B = cv.shape(ribbon(p, np.interp(np.linspace(0, 1, len(p)), [0, .06, .2, .8, .95, 1], [5, 8, 10.5, 11.5, 8.5, 3])), GRN, 3.0, tone=GRN_D, R=10, smooth=False)
        with cv.inside(B):
            for o in (-5, 0, 5): cv.brush(p[4:70] + (0, o), 1.2, GRN_D, taper=(.1, .6), smooth=False)
        for q, d in (((-34, 11), 110), ((-14, -11), -70), ((-40, -14), -110), ((22, 14), 80), ((30, -9), -60), ((-26, 19), 100), ((0, -18), -80)): a = np.radians(d); cv.brush([q, np.array(q) + np.array([np.cos(a), np.sin(a)]) * 5], 1.6, BONE, taper=(0, .8), smooth=False)
        for y in (7, -3.5): cv.shape(ellipse((20, y), 5.6, 5.0), '#ffffff', 2.0, smooth=False); dot(cv, (22, y), 1.9)
        cv.shape(ellipse((30, 2), 3.0, 4.6), HOT, 2.0, smooth=False)
    # boots at the far end, hat in front
    with cv.at((286, 20), 1.0, 0): cv.shape([(4, 8, 1), (-4, 8), (-7, 14, 1), (-13, 14, 1), (-13, -2), (-9, -6), (4, -5, 1)], SND, 2.4, tone=SND_D, R=4)
    with cv.at((386, 25), 1.0, -68): cv.shape([(-15, -3, 1), (-8, -6), (8, -6), (15, -3, 1), (8, 0), (-8, 0)], SND, 2.4, tone=SND_D, R=4); cv.shape([(-8, -2, 1), (-7, 10), (-2, 9), (3, 11), (7, 9), (8, -2, 1)], SND, 2.4, tone=SND_D, R=5); cv.stripe((-8, 0), (8, 0), 2.6, 0, HOT)


def star(cv, c, deg):
    """The sheriff came to have a word with him. This is what is left of the sheriff's authority."""
    with cv.at(c, 1.0, deg):
        a = np.radians(90 + 36 * np.arange(10)); r = np.where(np.arange(10) % 2, 7.2, 15.0); P = np.stack([r * np.cos(a), r * np.sin(a)], 1)
        for q in P[::2]: cv.shape(ellipse(q, 3.3), BONE, 2.4, smooth=False)
        cv.shape(path([(x, y, 1) for x, y in P], True), BONE, 2.6, tone=BONE_D, R=5, smooth=False)
        for q in P[::2]: cv.put(cv.mask(ellipse(q, 2.6)), BONE)
        cv.shape(ellipse((0, 0), 4.4), HOT, 1.6, smooth=False)


def scene(cv, seed, right_side):
    ground(cv, seed); tail(cv, seed); devil(cv, seed, right_side)
    F = cv.rect(146.5, 460, -10, 160)
    with cv.inside(F):
        for p, w, col, r, s in (([(150, 36), (200, 42), (262, 38)], 4.4, SND, 0, 1), ([(214, 12), (250, 9), (276, 12)], 4.0, PUR_L, 0, 1), ([(240, 24), (262, 28), (282, 25)], 3.6, SND, 0, 1), ([(282, 41), (320, 45), (352, 42)], 3.4, PUR_L, 0, 1), ([(352, 6), (378, 8), (394, 12)], 3.4, PUR_L, 0, 1)): gust(cv, p, w, col, r, s)
        star(cv, (175, 22), 14 if right_side else -22); (cow if right_side else cactus)(cv)


def right(cv): scene(cv, 3, True)


def left(cv): scene(cv, 8, False)

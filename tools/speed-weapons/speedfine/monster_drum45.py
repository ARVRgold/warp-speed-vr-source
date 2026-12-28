"""SHARK BAIT (drum45): the receiver is the shark, its jaws hang open over the drum, and the drum is a life ring with a bite taken out. In the
hole: a rubber duck that has seen everything (left side: all that is left of the diver, his mask). Navy, red, white."""
import numpy as np
from .monster_kit import path, ellipse, horn, ribbon, resample
from .monster_paint import rule
from .monster_shared_C import ramp, glow, dot, panel, line, outline, eye, along, jaws, drop

ID, LABEL = 'sharkbait', 'SHARK BAIT'
INK, GROUND = '#070b18', '#1b3f96'
NAV, NAV_D, NAV_L, SKY, RED, RED_D, RED_L, WHT, WHT_D, YEL, YEL_D, MOUTH = '#2456c0', '#0e2262', '#7fb0ff', '#bfe0ff', '#f5202e', '#93082a', '#ff8d80', '#fff6e6', '#9db4d8', '#ffd21c', '#ef8a0c', '#5c0418'

QUIET = [rule('black', slot=0, z=(300, 400)), rule('black', slot=0, y=(84.2, 110), x=(0, 8)), rule('black', slot=0, y=(88, 110)), rule('black', slot=0, z=(-62, 118), y=(-60, 7.4)), rule(RED, slot=0, z=(50, 62), y=(-38, -8), x=(0, 6)), rule('grip', slot=1), rule('black', slot=0, y=(-140, -88)), rule('rubber', slot=0, z=(-275, -255)),
         rule(RED, slot=2, z=(-300, -266)), rule('bright', slot=2, z=(-60, 100)), rule('bright', slot=4), rule(RED, slot=4, x=('s', -60, -26)), rule('black', slot=0, z=(250, 300), y=(8, 22.5)), rule('black', slot=0, z=(-70, -64.5))]
WEAR = [((0, 84, 195), 40, .7), ((0, 80, -262), 40, .8), ((0, -50, -262), 40, .8), ((0, 24, 296), 35, .7), ((0, -138, 157), 50, .8)]


def poles(cv):
    """The stock: harbor poles, red and white."""
    M = panel(cv, -300, -64, -80, 120, WHT, WHT_D, ramp(20, .55, 70, .0, 'v'))
    with cv.inside(M):
        for z in np.arange(-330, -40, 38.0): Q = cv.put(cv.mask(np.array([(z, -90), (z + 19, -90), (z + 49, 130), (z + 30, 130)])), RED); cv.screen(Q, .28, RED_D, 2.6); [cv.brush([(z + k, -90), (z + 30 + k, 130)], 1.5, taper=(0, 0), smooth=False) for k in (0, 19)]


def shark(cv, seed, right_side):
    body = panel(cv, -68, 330, -10.5, 150, NAV); cv.screen(body, ramp(58, .0, 16, .75, 'v'), NAV_D, 2.8)
    with cv.inside(body):
        # the back for the shooter: pale spots and old scars
        rng = np.random.default_rng(seed)
        for z in np.arange(-56, 300, 21): cv.shape(ellipse((z + rng.uniform(-4, 4), 96 + 9 * (int(z) % 2) + rng.uniform(-3, 3)), rng.uniform(3, 6)), NAV_L, 1.3, tone=NAV, R=4, smooth=False)
        # belly
        lo = path([(-80, 24), (-40, 26), (0, 20), (40, 28), (90, 38), (160, 42), (240, 47), (300, 47), (340, 47)]); B = cv.put(cv.mask(np.vstack([lo, [(340, -40), (-80, -40)]])), WHT); cv.screen(B, ramp(30, .0, 4, .75, 'v'), WHT_D, 2.6); cv.brush(lo, 2.6, taper=(0, 0), smooth=False); cv.brush(lo[:120] + (0, 5), 1.0, NAV_L, taper=(.2, .5), smooth=False)
        # the nose: a blunt cone that hangs over the mouth, black water in front of it and under it
        N = path([(200, 100, 1), (206, 82), (236, 72), (268, 65), (289, 55), (295, 46), (286, 39), (262, 35), (238, 33, 1), (222, 4), (214, -20, 1), (340, -20, 1), (340, 110, 1)], True); W = cv.put(cv.mask(N), NAV_D); cv.screen(W, ramp(20, .85, 66, .35, 'v'), INK, 2.8); outline(cv, N, 3.0)
        cv.brush([(204, 76), (232, 66), (262, 59)], [1.2, 3.4, 1.2], NAV_L, taper=(.3, .4))
        with cv.inside(W): [(cv.shape(ellipse(q, r), SKY, 1.5, smooth=False), dot(cv, (q[0] - r * .3, q[1] + r * .3), r * .3, None, 0, '#ffffff')) for q, r in (((252, 27), 3.4), ((268, 29), 2.2), ((286, 30), 4.2), ((292, 62), 2.6), ((274, 72), 2.0))]
        for k, (z, h) in enumerate(((-52, 60), (-38, 64), (-24, 64), (-10, 60))): G = cv.shape([(z + 6, 16, 1), (z - 3, 34), (z - 2, 56), (z + 8, h + 14, 1), (z + 7, 54), (z + 6, 36)], RED_D if k % 2 else RED, 2.4, tone=MOUTH, R=5)
    # the mouth
    lip = [(16, 41, 1), (46, 35), (92, 39), (136, 42), (180, 43), (214, 40), (237, 32, 1)]; jaw = [(16, 41, 1), (28, 24), (56, 11), (100, 4), (150, 2), (192, 5), (216, 10, 1)]

    def tongue(c): c.shape([(48, 0), (74, 21), (116, 24), (152, 18), (172, 4), (110, -14)], RED, 2.4, tone=RED_D, R=11, hi=RED_L)
    up = [(.09, 9, 9), (.17, 14, 13), (.27, 20, 18), (.385, 24, 22), (.51, 26, 24), (.64, 26, 24), (.765, 23, 21), (.875, 18, 16), (.96, 12, 11)]; lo = [(.27, 10, 11), (.38, 14, 15), (.50, 16, 17), (.63, 17, 17), (.76, 17, 17), (.88, 16, 15), (.97, 13, 12)]
    jaws(cv, lip, jaw, up, lo, MOUTH, WHT, WHT_D, 2.0, 2.0, tongue, 2.4); L = resample(path(lip), 1.0); q = along(L, .64); cv.tooth(q + (0, 2.5), q + (2, -26), 24, fill=YEL, tone=YEL_D, line=2.0)
    cv.brush(np.array(L) + (0, 2.5), [1.6, 3.2, 3.0, 2.0], taper=(.1, .1), smooth=False); cv.brush([(10, 50), (6, 40), (12, 26)], 2.8, taper=(.3, .4)); cv.brush([(2, 46), (-1, 38), (4, 28)], 1.8, taper=(.3, .4))
    cv.brush([(258, 48), (268, 53), (276, 49)], 2.6, taper=(.2, .5)); cv.brush([(262, 45), (270, 47)], 1.4, taper=(.2, .5))
    # eye: small, flat and stupid
    cv.shape(ellipse((57, 63), 20, 16.5, -6), NAV_D, 1.6, smooth=False); eye(cv, (58, 62), 15.5, 13.5, -8, ball=WHT, shade=WHT_D, iris=YEL, iris_d=YEL_D, r=.60, look=(4, -2), pupil='pin', line=2.6, lid=NAV, lid_y=(.72, .10), veins=8, vein=RED, seed=seed)
    cv.shape([(34, 74), (46, 82), (66, 78), (84, 62, 1), (66, 68), (48, 72)], NAV, 2.4, tone=NAV_D, R=6, hi=NAV_L)
    # hook through the lip, the line runs back over the head
    if right_side: H = [(104, 52), (96, 45), (97, 33), (105, 29), (111, 35)]
    else: H = [(252, 60), (244, 50), (245, 38), (253, 34), (260, 40)]
    cv.brush(H, 3.6, taper=(0, 0)); cv.brush(H, 1.7, YEL, taper=(0, .2)); cv.brush([H[0], (H[0][0] + 2, 74), (H[0][0] - 20, 92), (H[0][0] - 90, 112)], 1.2, WHT, taper=(0, 0)); dot(cv, H[0], 3.4); dot(cv, H[0], 1.6, None, 0, YEL)


def duck(cv, c, s):
    with cv.at(c, s, -7):
        cv.shape([(-27, 2, 1), (-20, -13), (0, -18), (18, -13), (22, 1), (12, 7), (-8, 6), (-18, 4)], YEL, 2.4, tone=YEL_D, R=10, depth=.6); cv.shape([(-12, 0), (0, 3), (9, -4), (0, -11), (-10, -8)], YEL, 1.7, tone=YEL_D, R=5)
        cv.shape(ellipse((8, 13), 13.5, 12.5), YEL, 2.4, tone=YEL_D, R=10, smooth=False); cv.shape([(17, 12, 1), (31, 13), (32, 7), (19, 5, 1)], RED, 1.8, tone=RED_D, R=4); cv.brush([(18, 9), (31, 10)], 1.1, taper=(.1, .1))
        for x, r in ((4, 5.4), (14, 4.8)): cv.shape(ellipse((x, 17), r), '#ffffff', 1.7, smooth=False); dot(cv, (x + .8, 18), 1.7)


def mask(cv, c, s):
    """What is left of the diver."""
    with cv.at(c, s, 14):
        cv.brush([(22, 22), (27, 6), (24, -12), (10, -17), (4, -13)], 5.4, taper=(0, 0)); cv.brush([(22, 22), (27, 6), (24, -12), (10, -17), (4, -13)], 3.2, RED, taper=(0, 0)); cv.shape([(-22, 8), (-16, 16), (14, 16), (20, 8), (17, -7), (6, -10), (-1, -3), (-8, -10), (-19, -7)], RED, 2.4, tone=RED_D, R=5); cv.shape([(-17, 7), (-13, 11), (11, 11), (15, 7), (12, -3), (5, -5), (-1, 3), (-8, -5), (-14, -3)], SKY, 1.7, tone=NAV_L, R=6)
        cv.brush([(-10, 8), (-13, 0)], 1.6, '#ffffff', taper=(.1, .3)); cv.brush([(4, 8), (0, 2)], 1.6, '#ffffff', taper=(.1, .3))


def ring(cv, seed, right_side):
    c = np.array([157.0, -74.0]); W = cv.put(cv.mask(ellipse(c, 95)), NAV_D); cv.screen(W, glow(c, 10, .75, 60, .0), NAV, 2.8); O, I = ellipse(c, 58, None, 0, 160), ellipse(c, 27, None, 0, 100)
    b = c + ((-34, 44) if right_side else (36, 42)); bite = cv.union(*[cv.mask(ellipse(b + q, r)) for q, r in (((0, 0), 20), ((-18, 4), 12), ((18, 4), 12), ((-9, -15), 11), ((8, -16), 11), ((22, -9) if right_side else (-22, -9), 9))])
    with cv.outside(bite):
        cv.put(cv.mask(ellipse(c, 61, None, 0, 160)))
        with cv.outside(cv.mask(I)):
            R = cv.shape(O, WHT, 0, tone=WHT_D, R=16, depth=.65, smooth=False)
            for k in range(4):
                a = np.radians(np.linspace(-24, 24, 18) + 90 * k + (4 if right_side else 40)); P = np.vstack([c + 64 * np.stack([np.cos(a), np.sin(a)], 1), (c + 22 * np.stack([np.cos(a), np.sin(a)], 1))[::-1]])
                with cv.inside(R): Q = cv.shape(P, RED, 2.4, smooth=False); cv.screen(Q, glow(c + (-10, 14), 28, .0, 62, .85), RED_D, 2.6)
            with cv.inside(R): cv.brush(c + 49 * np.stack([np.cos(np.radians(np.arange(100, 172, 4))), np.sin(np.radians(np.arange(100, 172, 4)))], 1), [1, 3, 1], '#ffffff', taper=(.3, .3), smooth=False)
        cv.brush(np.vstack([I, I[:2]]), 2.8, taper=(0, 0), smooth=False)
    # torn edge of the bite
    with cv.inside(cv.mask(ellipse(c, 60, None, 0, 160))):
        with cv.outside(cv.mask(ellipse(c, 26))):
            for q, r in (((0, 0), 20), ((-18, 4), 12), ((18, 4), 12), ((-9, -15), 11), ((8, -16), 11), ((22, -9) if right_side else (-22, -9), 9)):
                e = ellipse(b + q, r + 1.2, None, 0, 60)
                with cv.outside(bite): cv.brush(np.vstack([e, e[:2]]), 2.6, taper=(0, 0), smooth=False)
    with cv.inside(bite):
        for q, r in (((-6, 6), 4), ((6, -2), 2.8), ((-1, -13), 2.2), ((15, 7), 3)): cv.shape(ellipse(b + q, r), SKY, 1.4, smooth=False); dot(cv, b + q + (-r * .3, r * .3), r * .3, None, 0, '#ffffff')
    if right_side: duck(cv, c + (-1, 1), .98)
    else: mask(cv, c + (-1, -1), 1.02)
    outline(cv, ellipse(c, 60.6, None, 0, 160), 2.0)


def scene(cv, seed, right_side): poles(cv); ring(cv, seed, right_side); shark(cv, seed, right_side); cv.put(cv.rect(128, 184, -10.5, 6.5), RED)


def right(cv): scene(cv, 3, True)


def left(cv): scene(cv, 8, False)

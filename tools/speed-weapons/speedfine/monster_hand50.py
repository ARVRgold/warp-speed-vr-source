"""RHINO (hand50): a charge through the roadworks. The head fills the front of the slide and the frame, the horn points where the gun points and has a
traffic cone on it (left side: a car tire). A small bird holds on to his back. The grip is his leg. Rhino gray, road yellow, cone orange, ink, bone."""
import numpy as np
from .monster_kit import path, ellipse, horn, ribbon, resample, normals
from .monster_paint import rule
from .monster_shared_C import ramp, glow, dot, panel, line, outline, eye, along

ID, LABEL = 'rhino', 'RHINO'
INK, GROUND = '#0c0d14', '#8794ad'
GRY, GRY_D, GRY_L, YEL, YEL_D, YEL_L, ORA, ORA_D, BONE, BONE_D, PNK = '#8f9db8', '#46506e', '#dfe8f6', '#ffd21c', '#f08a0a', '#fff08a', '#ff5a1c', '#b3260a', '#fff0d2', '#dba05c', '#ff9f93'

QUIET = [rule('black', slot=2, y=(113.5, 130)), rule('dark', slot=0, z=(521, 540)), rule('black', slot=0, z=(-40, -6), y=(22, 80)), rule('black', slot=0, z=(118, 312), y=(-100, -14)), rule(ORA, slot=0, z=(148, 180), y=(-68, -26), x=(0, 6)), rule('bright', slot=2, z=(104, 167), y=(63, 98), x=('s', 15, 40)), rule('dark', slot=3, y=(-260, -227.5))]
WEAR = [((0, 112, 510), 40, .8), ((0, -20, 512), 35, .9), ((0, -205, 80), 45, .9), ((0, 112, 0), 40, .6), ((0, 0, -55), 40, .7)]


def hide(cv, seed):
    """Armor plates of the back, big soft folds."""
    M = panel(cv, -110, 188, -45, 170, GRY, GRY_D, ramp(-10, .75, 70, .0, 'v')); cv.screen(M, ramp(110, .0, 215, .65), GRY_D, 2.8)
    with cv.inside(M):
        for z, w, k in ((-14, 3.0, 10), (100, 3.6, 16), (168, 4.2, 20)):
            p = path([(z - 26, -60), (z + k * .4, -8), (z + k, 40), (z + k * .3, 84), (z - 24, 122), (z - 34, 150)]); cv.put(cv.mask(ribbon(p - (w * 2.1, 0), w * 1.1)), GRY_D); cv.brush(p, [w * .7, w, w, w * .6], taper=(0, 0)); cv.brush(p + (w * 1.7, 0), [1.0, 2.2, 1.0], GRY_L, taper=(.3, .3))
        rng = np.random.default_rng(seed)
        for _ in range(64): q = (rng.uniform(-60, 175), rng.uniform(-24, 122)); a = rng.uniform(1.3, 3.0); cv.shape(ellipse(q, a * 1.3, a), GRY_L, 1.0, tone=GRY, R=2, smooth=False)


def road(cv, seed):
    """Front ground: hot yellow with the lines of the charge."""
    M = panel(cv, 200, 580, -60, 170, YEL, YEL_D, ramp(-20, .7, 60, .0, 'v'))
    cv.speed(300, 560, -20, 34, 6, 2.4, INK, seed=seed, taper=(.05, .8)); cv.speed(420, 560, 40, 108, 4, 1.8, YEL_D, seed=seed + 1, taper=(.05, .8))


def hazard(cv):
    """The spine of the slide: a stripe of road tape for the shooter."""
    M = panel(cv, -20, 540, 123.5, 175, YEL); cv.brush([(-20, 123.5), (540, 123.5)], 1.5, taper=(0, 0), smooth=False)
    with cv.inside(M):
        for z in np.arange(-20, 560, 34.0): cv.put(cv.mask(np.array([(z, 120), (z + 17, 120), (z - 9, 160), (z - 26, 160)])))


def cone(cv, c, s, deg):
    with cv.at(c, s, deg):
        cv.shape([(-27, -30, 1), (27, -30, 1), (27, -22, 1), (-27, -22, 1)], ORA, 2.4, tone=ORA_D, R=5); B = cv.shape([(-20, -22, 1), (20, -22, 1), (5, 34), (0, 37), (-5, 34)], ORA, 2.6, tone=ORA_D, R=12, depth=.6)
        with cv.inside(B):
            for y0, y1 in ((-12, -1), (11, 20)): Q = cv.put(cv.mask(np.array([(-30, y0), (0, y0 - 3), (30, y0), (30, y1), (0, y1 - 3), (-30, y1)])), BONE); cv.screen(Q, ramp(c[0], 0, c[0] + 20 * s, .8), BONE_D, 2.4); [cv.brush([(-30, y), (0, y - 3), (30, y)], 1.4, taper=(0, 0)) for y in (y0, y1)]


def tire(cv, c, s, deg):
    with cv.at(c, s, deg):
        cv.shape(ellipse((-6, 0), 20, 36), '#2a2d3a', 2.6, tone=INK, R=14, smooth=False); T = cv.shape(ellipse((3, 0), 20, 36), '#3b3f50', 2.6, tone=INK, R=12, rim=GRY_L, rimw=2, smooth=False); cv.shape(ellipse((3, 0), 13.5, 27), BONE, 2.0, tone=BONE_D, R=8, smooth=False); cv.shape(ellipse((3, 0), 10, 22), INK, 1.4, smooth=False)
        for a in np.arange(100, 262, 14): q = np.radians(a); cv.brush([(-6 + 19.6 * np.cos(q), 35.5 * np.sin(q)), (-6 + 14.8 * np.cos(q), 29 * np.sin(q))], 1.7, taper=(0, .3), smooth=False)


def big_horn(cv, base, ctrl, tip, w, rings, tone=BONE_D):
    t = np.linspace(0, 1, 44)[:, None]; a, b, c = [np.asarray(q, float) for q in (base, ctrl, tip)]; m = (1 - t) ** 2 * a + 2 * t * (1 - t) * b + t * t * c; n = normals(m); h = (w / 2 * (1 - t) ** .72); H = cv.shape(np.vstack([m + n * h, (m - n * h)[::-1]]), BONE, 2.8, tone=tone, R=w * .42, depth=.6, smooth=False, hi='#ffffff')
    with cv.inside(H):
        for i in range(rings): k = int(3 + i * 4.2); cv.brush([m[k] + n[k] * h[k] * 1.0, m[k + 1], m[k] - n[k] * h[k] * (.1 if i % 2 else -.35)], 1.5 - .05 * i, taper=(0, .7))
    return H


def head(cv, right_side):
    # far ear, neck shadow
    cv.shape([(214, 92, 1), (204, 116), (186, 132), (180, 116), (190, 94, 1)], GRY_D, 2.4, tone=INK, R=8)
    out = [(120, 180, 1), (190, 180, 1), (200, 138), (222, 110), (250, 100), (282, 84), (312, 74), (344, 72), (376, 66), (400, 58), (420, 40), (425, 18), (414, 3), (392, -4), (372, -14), (344, -22), (300, -27), (262, -38), (200, -52), (140, -60, 1)]
    H = cv.shape(out, GRY, 3.6, tone=GRY_D, R=36, depth=.55, feather=9, drop=(INK, 4, -4))
    with cv.inside(H):
        for p, w in (([(196, 118), (206, 84), (198, 44), (172, 6), (160, -40)], 3.6), ([(262, -40), (250, -8), (256, 14)], 2.6), ([(292, 4), (276, -8), (262, -8)], 2.0), ([(332, 60), (322, 44), (306, 38)], 1.8), ([(346, 52), (338, 38), (326, 32)], 1.6)): cv.brush(p, w, taper=(.1, .55))
        cv.brush([(204, 104), (214, 78), (206, 44)], [1, 2.6, 1], GRY_L, taper=(.3, .3))
    # mouth: gritted, a row of flat teeth
    m = path([(424, 13, 1), (398, 14), (362, 9), (322, 17), (300, 28, 1), (322, 4), (352, -7), (384, -5), (412, 0, 1)], True); outline(cv, m, 2.8); G = cv.put(cv.mask(m), BONE)
    with cv.inside(G):
        cv.screen(G, .22, BONE_D, 2.4); cv.brush([(300, 24), (334, 6), (372, 2), (424, 6)], 1.7, taper=(.1, 0))
        for z in (326, 341, 356, 371, 386, 401): cv.brush([(z, 24), (z + 2, 4), (z - 1, -14)], 1.5, taper=(0, 0))
    cv.brush([(310, 38), (296, 32), (290, 18)], 2.4, taper=(.3, .5))
    # nostril with steam
    N = cv.shape([(398, 34), (408, 40), (418, 33), (413, 24), (402, 24)], INK, 1.6, R=5); cv.brush([(396, 22), (408, 18), (419, 23)], 1.8, taper=(.3, .4))
    # near ear laid back by the wind
    cv.shape([(232, 88, 1), (222, 110), (196, 116), (164, 108, 1), (186, 94), (206, 84)], GRY, 2.8, tone=GRY_D, R=9, depth=.55); cv.shape([(222, 94), (212, 106), (186, 107), (202, 96)], PNK, 1.5, tone=ORA_D, R=5)
    # eye
    eye(cv, (268, 62), 20, 17.5, -8, iris=YEL, iris_d=YEL_D, r=.62, look=(6, -3), pupil='pin', line=3.0, lid=GRY_D, lid_y=(.70, .12), low=GRY_D, low_y=(-.85, -.75), veins=8, seed=3)
    cv.shape([(238, 74), (246, 88), (270, 86), (296, 66), (299, 56, 1), (276, 70), (254, 78)], GRY, 2.6, tone=GRY_D, R=7, hi=GRY_L); [cv.brush(p, 1.8, taper=(.2, .6)) for p in ([(244, 40), (264, 36), (288, 44)], [(250, 32), (266, 29), (280, 33)])]
    # horns: the short one, then the long one with what it caught
    big_horn(cv, (322, 64), (330, 88), (350, 108), 32, 3)
    base, ctrl, tip = (368, 60), (446, 54), (514, 107); H = big_horn(cv, base, ctrl, tip, 54, 6)
    C = cv.shape([(346, 88), (362, 97), (376, 92), (382, 76), (384, 58), (392, 40), (390, 28), (374, 26), (356, 36), (344, 56)], GRY, 2.8, tone=GRY_D, R=10, depth=.6, hi=GRY_L)
    with cv.inside(C): cv.brush([(356, 86), (366, 66), (372, 40)], 1.8, taper=(.2, .4)); cv.brush([(348, 72), (354, 58), (360, 44)], 1.5, taper=(.2, .5))
    if right_side: cone(cv, (463, 72), .98, -13); gap = 482
    else: tire(cv, (456, 70), 1.0, -16); gap = 459
    with cv.inside(cv.mask(np.array([(gap, 40), (560, 40), (560, 170), (gap + (8 if right_side else -6), 170)], float), world=True)): big_horn(cv, base, ctrl, tip, 54, 6)


def bird(cv, c, s, deg):
    """The tick bird, white knuckled, in flying goggles, feathers blown back."""
    with cv.at(c, s, deg):
        for a, b, w in (((-14, 4), (-48, 12), 13), ((-15, -3), (-53, -1), 13), ((-12, -9), (-43, -14), 11)): cv.shape(horn(a, b, w, 1.5), ORA, 2.0, tone=ORA_D, R=5, smooth=False)
        for x in (-4, 8): cv.brush([(x, -14), (x + 1, -27), (x + 8, -28)], 2.4, taper=(0, 0)); cv.brush([(x, -14), (x + 1, -26.5), (x + 7, -27.5)], 1.2, YEL, taper=(0, 0))
        cv.shape([(-21, -2), (-15, 13), (-4, 22), (12, 23), (22, 13), (20, -2), (12, -15), (-4, -19), (-17, -13)], BONE, 2.8, tone=BONE_D, R=12, depth=.55, feather=4)
        W = cv.shape([(4, -1, 1), (-6, 2), (-22, -2), (-36, -10, 1), (-24, -12), (-26, -17, 1), (-12, -14), (0, -9)], ORA, 2.0, tone=ORA_D, R=6)
        cv.shape([(20, 7, 1), (45, 1, 1), (20, -6, 1), (17, 0)], YEL, 2.0, tone=YEL_D, R=4); cv.shape([(18, -7, 1), (34, -11, 1), (13, -13, 1)], YEL, 1.7, tone=YEL_D, R=3)
        cv.brush([(-19, 6), (-6, 11), (8, 12)], 3.6, taper=(0, 0)); cv.brush([(-19, 6), (-6, 11), (8, 12)], 1.7, GRY_D, taper=(0, 0))
        for x, r in ((1, 9.4), (17, 8.2)): cv.shape(ellipse((x, 10), r), YEL, 2.2, tone=YEL_D, R=5, smooth=False); cv.shape(ellipse((x, 10), r * .68), '#ffffff', 1.3, smooth=False); dot(cv, (x + 1.8, 8.6), 2.2)
        for a, b in (((2, 21), (-14, 34)), ((-4, 19), (-22, 27))): cv.shape(horn(a, b, 7, -1), BONE, 1.7, tone=BONE_D, R=3, smooth=False)


def leg(cv, seed):
    L = [(-110, -240, 1), (-110, -24, 1), (-62, -26), (-30, -10), (0, 8), (44, 16), (88, 10), (116, -14), (124, -40), (150, -60, 1), (150, -240, 1)]; M = cv.shape(L, GRY_D, 3.4); cv.screen(M, ramp(-190, .7, -40, .15, 'v'), INK, 2.8); cv.brush([(-20, -10), (20, 5), (62, 6), (96, -8)], [1, 2.4, 1], GRY_L, taper=(.3, .4)); ax = lambda y: 52 + (y + 10) * .33                                                        # noqa: E731
    with cv.inside(M):
        for i, y in enumerate((-34, -62, -92, -120, -148, -174)): z = ax(y); cv.brush([(z - 66, y + 12), (z - 20, y - 5 - 3 * (i % 2)), (z + 24, y - 4), (z + 62, y + 13)], [1.2, 2.8, 2.6, 1.2], taper=(.2, .35)); cv.brush([(z - 34, y - 8), (z - 4, y - 14), (z + 20, y - 11)], [1, 1.7, 1], GRY, taper=(.3, .4))
    F = panel(cv, -80, 100, -226, -211, GRY)
    for z in (-34, 7, 48): cv.shape([(z - 17, -240, 1), (z - 17, -208), (z - 8, -190), (z + 8, -190), (z + 17, -208), (z + 17, -240, 1)], BONE, 2.8, tone=BONE_D, R=11, hi='#ffffff')


def scene(cv, seed, right_side):
    road(cv, seed); hide(cv, seed); hazard(cv); head(cv, right_side); leg(cv, seed)
    if right_side: bird(cv, (50, 74), 1.08, 6)
    else: bird(cv, (122, 70), 1.12, 6)


def right(cv): scene(cv, 3, True)


def left(cv): scene(cv, 8, False)

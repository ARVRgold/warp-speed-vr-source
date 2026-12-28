"""CHUPACABRA (matadors): the gun is its head. Red eye in the big medallion, barrels for a snout, the fore end hangs open as the lower jaw,
quills over the top. The goat sucker uses a straw; on the left side the goat has turned it round. Olive, hot red, bone, ink."""
import numpy as np
from .monster_kit import path, shaggy, ellipse, horn, ribbon, star, resample, normals
from .monster_paint import rule
from .monster_shared_B import ramp, glow, lid, dot

ID, LABEL, PPM = 'chupacabra', 'CHUPACABRA', 10
INK, GROUND = '#0d0f08', '#2a3509'
OLV, OLV_D, OLV_L, RED, RED_D, RED_L, GUM, DEEP, BONE, BONE_D, YEL = '#a3b51f', '#3f4f0b', '#e3ee78', '#ff2b1c', '#8f0716', '#ff9c78', '#e01f3c', '#3b0312', '#fff2d2', '#c9964e', '#ffd22e'

QUIET = [rule('black', z=(341, 400)), rule('black', z=(24, 400), y=(85.8, 100), x=(0, 4.6)), rule('steel', z=(-42, 6), y=(92.6, 130)), rule('steel', z=(-42, -28.5), y=(86.5, 93)), rule('grip', z=(-150, -18), y=(-111, 8)), rule(RED, y=(-130, -111)), rule('black', z=(2, 94), y=(-46, 11.6)), rule(RED, z=(33, 69.5), y=(-27, 9.5))]
WEAR = [((0, -117, -110), 60, .9), ((0, 14, 60), 60, .5), ((0, 60, 262), 40, .5)]


def skin(cv, seed):
    R = cv.rect(-160, 400, -10, 160); cv.put(R, OLV); cv.screen(R, lambda u, v: np.clip((v - 66) / 26, 0, .85) + np.clip((26 - v) / 34, 0, .5) + 0 * u, OLV_D, 2.6)
    for q, a, b, d in (((40, 72), 6, 4.5, 10), ((66, 80), 4.2, 3.2, 0), ((94, 74), 6.6, 4.6, -10), ((132, 79), 4.4, 3.2, 0), ((158, 72), 6, 4.2, 12), ((196, 78), 5, 3.6, 0), ((228, 72), 6, 4.2, -8), ((262, 78), 4.4, 3.2, 0)): cv.shape(ellipse(q, a, b, d), OLV_D, 1.4, tone=INK, R=3, smooth=False)


def quills(cv, seed):
    """Rooted on the shoulder of the barrels, laid back over the top to the rib."""
    rng = np.random.default_rng(seed)
    for z in np.arange(338, 36, -17.0): q = np.array([z, 80 + rng.uniform(-1.5, 1.5)]); cv.shape(horn(q, q + (-44 + rng.uniform(-6, 6), 37 + rng.uniform(-4, 4)), 11.5, 5, power=.7), RED, 1.8, tone=RED_D, R=5, hi=RED_L, smooth=False); cv.shape(ellipse(q + (1, -1), 6.4, 4.2, 40), OLV, 1.6, tone=OLV_D, R=4, smooth=False)
    for z, y in ((26, 92), (10, 96), (-6, 98), (-22, 98)): q = np.array([z, y]); cv.shape(horn(q, q + (-34, 34), 12, 5, power=.7), RED, 1.8, tone=RED_D, R=5, hi=RED_L, smooth=False)


def neck(cv, seed):
    """Back of the skull: a torn ear and the ruff that runs out into the black grip."""
    N = cv.mask(shaggy([(-24, 100), (-24, 8), (-60, 14), (-100, 16), (-130, 40), (-90, 100)], 9, 7, .2, seed), world=True); cv.put(cv.rect(-160, -20, -20, 18), INK)
    with cv.inside(cv.rect(-160, -18, 6, 140)):
        for i, (z, y) in enumerate(((-92, 34), (-76, 50), (-58, 66), (-40, 82), (-84, 20), (-66, 30))): cv.shape(horn((z + 10, y + 2), (z - 34, y - 10 - 3 * (i % 2)), 13, 4, power=.7), RED, 1.8, tone=RED_D, R=5, hi=RED_L, smooth=False)
        cv.shape([(-18, 74, 1), (-40, 66), (-66, 44), (-88, 14, 1), (-70, 18), (-64, 12, 1), (-56, 20), (-36, 24), (-18, 30, 1)], OLV, 2.4, tone=OLV_D, R=12, feather=4); cv.shape([(-26, 60, 1), (-46, 50), (-72, 24, 1), (-50, 30), (-28, 38, 1)], RED_D, 1.6, tone=INK, R=9)
        [cv.brush([(-28, y), (-44, y - 7), (-58, y - 17)], 1.4, taper=(.1, .5)) for y in (54, 47)]


def goat(cv, sip):
    """In the medallion on the fore end."""
    B, D = BONE, BONE_D
    with cv.at((172, 35), 1.12, 3 if sip else -4):
        cv.shape([(-9, -4, 1), (-11, -26, 1), (11, -26, 1), (9, -4, 1)], B, 1.6, tone=D, R=6)                             # neck
        for sg in (-1, 1):
            h = path([(sg * 4, 10), (sg * 8, 19), (sg * 15, 20), (sg * 17, 13)]); cv.shape(ribbon(h, np.interp(np.linspace(0, 1, len(h)), [0, .5, 1], [3.8, 3.2, .6])), '#7d8a94', 1.4, tone=INK, R=3, smooth=False); n = normals(h); [cv.brush([h[i] - n[i] * 3.4, h[i] + n[i] * 3.4], .9, taper=(0, 0), smooth=False) for i in (8, 14, 20)]
            cv.shape([(sg * 7, 8, 1), (sg * 14, 8), (sg * 21, 1, 1), (sg * 14, 0), (sg * 8, 2, 1)], B, 1.5, tone=D, R=4); cv.brush([(sg * 10, 5), (sg * 17, 2.6)], 1.3, GUM, taper=(.1, .4))
        cv.shape([(0, 14), (-7, 12), (-10, 5), (-8, -4), (-6, -12), (0, -15), (6, -12), (8, -4), (10, 5), (7, 12)], B, 1.8, tone=D, R=8); cv.shape([(-3.6, 12, 1), (-2, 17, 1), (0, 14), (3, 18, 1), (3.6, 12, 1), (0, 9)], INK, .6)
        cv.shape([(-3.4, -14, 1), (0, -13), (3.4, -14, 1), (1.4, -21), (-1, -25, 1), (-1.4, -20)], '#7d8a94', 1.2, tone=INK, R=3)
        cv.shape([(-4.4, -5.4), (0, -4), (4.4, -5.4), (2.6, -8.6), (0, -9.4), (-2.6, -8.6)], '#ff8f9e', 1.2, tone=GUM, R=3)
        if sip: [cv.brush([(sg * 1.8, 2), (sg * 5, 4.8), (sg * 8.4, 2.4)], 1.7, taper=(.1, .1)) for sg in (-1, 1)]; [cv.shape(ellipse((sg * 7, -2.4), 2.4, 1.7), '#ff8f9e', 0, smooth=False) for sg in (-1, 1)]
        else:
            for sg in (-1, 1): E = lid(cv, [(sg * 2.3, 1.6, 1), (sg * 3.4, 5.4), (sg * 8.2, 6.2, 1), (sg * 8.4, 1.6), (sg * 5.0, -.4)], YEL, None, 1.0); dot(cv, (sg * 5.3, 2.8), 2.2, 1.1); cv.brush([(sg * 2.2, 5.0), (sg * 5.4, 8.0), (sg * 10, 9.0)], 1.5, taper=(.1, .3))
            cv.brush([(-3.4, -12), (0, -11), (3.6, -12.4)], 1.2, taper=(.1, .1))


def straw(cv, pts, k=2.9):
    p = resample(path(pts), .6); n = normals(p); S = cv.shape(ribbon(p, np.full(len(p), k)), BONE, 1.7, smooth=False)
    with cv.inside(S): [cv.brush([p[i] - n[i] * 4 - (1.4, 0), p[min(i + 5, len(p) - 1)] + n[i] * 4], 1.9, RED, taper=(0, 0), smooth=False) for i in range(3, len(p) - 6, 12)]


def plaster(cv, c, deg, s=1.0):
    with cv.at(c, s, deg): cv.shape([(-8, -3), (8, -3), (9, 0), (8, 3), (-8, 3), (-9, 0)], '#ffc58f', 1.4, tone='#c97a44', R=3); cv.shape([(-2.8, -3, 1), (2.8, -3, 1), (2.8, 3, 1), (-2.8, 3, 1)], BONE, .9)


def jaws(cv, sip, seed):
    top_ = [(52, 45), (66, 56), (96, 62), (150, 60), (210, 62), (262, 62), (300, 66), (345, 64)]; low = [(52, 45), (70, 38), (100, 31), (128, 20), (172, 15), (212, 19), (244, 34), (264, 50)]; a, b = path(top_), path(low)
    C = cv.put(cv.mask(np.vstack([a, [(352, 40), (268, 40)], b[::-1]]), world=True), DEEP); cv.screen(C, glow((172, 34), 20, .75, 70, .0), RED_D, 2.6)
    # the tongue lies behind the goat
    with cv.inside(C): cv.shape([(84, 34, 1), (120, 38), (160, 30), (212, 32), (242, 44), (236, 30), (206, 16), (160, 6), (110, 14)], GUM, 2.0, tone=RED_D, R=12, hi='#ff8f9e')
    with cv.inside(cv.union(C, cv.rect(120, 230, 8, 60))): goat(cv, sip)
    # lower teeth first, then lip
    q = resample(b, 1.0); n = len(q); rng = np.random.default_rng(seed)
    for i in range(16, n - 6, 13):
        c = q[i]; far = abs(c[0] - 172) > 20; L = (17 if far else 8) + rng.uniform(-2, 2); cv.tooth((c[0], c[1] - 3), (c[0] + 2, c[1] + L), 8.4, 1.5, fill=BONE, tone=BONE_D, line=1.5)
    cv.tooth((246, 30), (252, 57), 11, -2, fill=BONE, tone=BONE_D, line=1.7)
    J = np.vstack([b, [(278, 44), (268, 24), (236, 0), (90, -8), (40, 8), (38, 30)]]); M = cv.mask(J, world=True)
    with cv.inside(M): cv.put(M, OLV); cv.screen(M, lambda u, v: np.clip((np.interp(u, [52, 100, 128, 172, 212, 244, 264], [45, 31, 20, 15, 19, 34, 50]) - v) / 34, 0, .8), OLV_D, 2.6)
    cv.brush(b, 4.6, taper=(.05, .05)); cv.brush(b + (0, .4), 2.4, GUM, taper=(.05, .05))
    for z, y, r in ((92, 22, 3.4), (77, 20, 2.4), (112, 15, 2.6), (228, 17, 2.6)): cv.shape(ellipse((z, y), r, r * .8), OLV_D, 1.2, smooth=False)
    # upper teeth: small ones up front in a snarl, long ones over the jaw
    q = resample(a, 1.0); n = len(q)
    for i in range(18, n - 8, 12):
        c = q[i]; z = c[0]
        if 156 < z < 188: L = 11
        elif z < 262: L = 20 + 6 * ((i // 12) % 2)
        else: L = 13
        cv.tooth((z, c[1] + 2), (z - 1.5, c[1] - L), 8.8, -1.5, fill=BONE, tone=BONE_D, line=1.5)
    cv.tooth((232, 64), (226, 25), 13, -3, fill=BONE, tone=BONE_D, line=1.8); cv.tooth((132, 63), (128, 26), 12, -3, fill=BONE, tone=BONE_D, line=1.8)
    cv.brush(a, 6.4, taper=(.05, .02)); cv.brush(a + (0, .2), 3.8, GUM, taper=(.05, .02)); cv.brush(a + (0, 1.2), 1.1, '#ff8f9e', taper=(.1, .1))
    # wrinkles pulled up along the snout
    for z in (112, 126, 180, 206, 276, 290, 304): cv.brush([(z, 67), (z + 5, 71), (z + 4, 76)], 1.6, taper=(.05, .6))
    cv.brush([(44, 34), (47, 46), (56, 56)], 2.4, taper=(.4, .3)); cv.brush([(38, 38), (41, 48), (48, 58)], 1.6, taper=(.4, .4))
    # nostril
    cv.shape([(306, 74, 1), (314, 80), (328, 81), (336, 74), (330, 69.5), (318, 71)], OLV, 1.8, tone=OLV_D, R=5, hi=OLV_L); cv.shape([(312, 74), (322, 77.5), (331, 74.6), (322, 72.4)], INK, .5)


def eye(cv, sip):
    """In the big medallion."""
    c = (-2, 50); cv.shape(ellipse(c, 24.5, 30.5), OLV_D, 2.4, tone=INK, R=9, smooth=False); E = cv.shape(ellipse(c, 19, 25), RED, 2.6, smooth=False)
    cv.screen(E, glow(c, 9, .0, 24, .95), RED_D, 2.2); G = cv.put(cv.mask(ellipse(c, 11.5 if sip else 13.5, 15 if sip else 18)), YEL); cv.screen(G, glow(c, 4, .0, 17, .75), RED, 2.0)
    if sip: cv.put(cv.mask(ellipse((2, 48), 4.4, 5.6))); cv.put(cv.mask(ellipse((-.4, 51), 1.7)), '#ffffff')
    else: cv.shape([(1, 67, 1), (6.4, 50), (1, 33, 1), (-4.4, 50)], INK, .4)
    cv.shape(ellipse((-9.5, 61), 4.4, 3.2, 35), '#ffffff', 0, smooth=False); cv.put(cv.mask(ellipse((-12.5, 53), 1.7)), '#ffffff')
    with cv.inside(cv.mask(ellipse(c, 24.5, 30.5))):
        if not sip: cv.shape([(-34, 84), (24, 84), (28, 52, 1), (2, 58), (-28, 67, 1)], OLV, 2.4, tone=OLV_D, R=7, hi=OLV_L); cv.shape([(-30, 26, 1), (-4, 30), (24, 34, 1), (24, 10), (-30, 10)], OLV, 2.0, tone=OLV_D, R=6)
        else: cv.shape([(-30, 23, 1), (-4, 28), (24, 26, 1), (24, 10), (-30, 10)], OLV, 2.0, tone=OLV_D, R=6)
    if sip: cv.shape([(-32, 80), (-14, 92), (6, 93), (22, 84), (20, 78, 1), (4, 85), (-12, 84), (-28, 74, 1)], OLV, 2.2, tone=OLV_D, R=5, hi=OLV_L); cv.shape([(34, 62, 1), (29.5, 52), (34, 47), (38.5, 52)], '#d6f6ff', 1.6, tone='#4fb3d6', R=4)      # sweat
    else: cv.shape([(-36, 78, 1), (-14, 84), (10, 74), (34, 58, 1), (30, 68), (12, 86), (-12, 96), (-34, 92)], OLV, 2.4, tone=OLV_D, R=7, hi=OLV_L)
    cv.shape(ellipse((45, 33), 7.6, 5.8), OLV_D, 1.5, tone=INK, R=3, smooth=False); cv.shape(ellipse((26, 21), 3.6, 2.8), OLV_D, 1.3, smooth=False)


def scene(cv, sip, seed):
    skin(cv, seed); quills(cv, seed); neck(cv, seed); jaws(cv, sip, seed); eye(cv, sip)
    if sip: straw(cv, [(171, 25), (156, 40), (140, 50), (122, 66), (98, 74)]); plaster(cv, (88, 76), 24, .95); cv.shape([(104, 70, 1), (100.5, 63), (104, 59.5), (107.5, 63)], RED, 1.3, tone=RED_D, R=3)
    else: straw(cv, [(92, 60), (112, 50), (130, 44), (146, 26), (164, 17)]); plaster(cv, (177, 15.5), -18, .8)


def right(cv): scene(cv, False, 3)


def left(cv): scene(cv, True, 8)

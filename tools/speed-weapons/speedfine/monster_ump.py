"""BRUISER (ump): a boxing gorilla. The roaring face fills the back of the slab receiver, one arm runs forward and the orange glove lands in a
bone burst just behind the muzzle (a straight on the right, an uppercut on the left). Hand wraps on the stock, knocked out teeth on the
magazine. Violet, orange, ink and bone."""
import numpy as np
from .monster_kit import path, shaggy, ellipse, horn, ribbon, star
from .monster_paint import rule

ID, LABEL = 'bruiser', 'BRUISER'
INK, GROUND = '#0b0812', '#1f1038'
VIO, VIO_D, VIO_L, SKIN, SKIN_D, SKIN_L, ORA, ORA_D, ORA_L, BONE, BONE_D, GUM, YEL = '#7b2ff2', '#35108a', '#b98cff', '#c4a2ff', '#6a35c9', '#f1e6ff', '#ff7410', '#b52a08', '#ffd49a', '#fff0d2', '#c9956a', '#3a0626', '#ffd92e'

QUIET = [rule('black', y=(112.5, 124), x=(0, 16), z=(-10, 364)), rule('black', y=(111.5, 160), z=(-62, -5)), rule('black', y=(111.5, 160), z=(362, 412)), rule('dark', z=(411.5, 480)), rule('rubber', z=(-470, -440.5)),
         rule('grip', z=(-112, 12), y=(-160, -11)), rule('black', z=(-2, 160), y=(-66, -7)), rule('black', z=(290, 400), y=(-8, 4.4)), rule('black', z=(155, 236), y=(-64, -52)), rule(ORA, z=(34, 58), y=(-48, -7.5), x=(0, 6)), rule('black', z=(-120, -106), y=(16, 104), x=(23.5, 40)),
         rule('art', slot=1), rule('bright', slot=2), rule(ORA, slot=2, x=('s', -90, -50)), rule('brass', slot=4)]
WEAR = [((0, 104, -440), 50, .8), ((0, -45, -430), 50, 1.0), ((0, -320, 240), 50, 1.0), ((0, 8, 405), 40, .9), ((0, -30, 200), 60, .7), ((24, 100, 400), 40, .6)]


def ring(cv, seed):
    """The night behind: violet halftone, and the burst where the glove lands."""
    R = cv.rect(-130, 440, -10, 140); cv.screen(R, lambda u, v: np.clip(.15 + (v - 40) / 160 + 0 * u, 0, .6), VIO_D, 3.2)


def burst(cv, c, seed, r0=74, r1=112):
    B = cv.shape(star(c, r0, r1, 17, seed, 8, .3, .95), BONE, 2.6, smooth=False); cv.screen(B, lambda u, v: np.clip((np.hypot(u - c[0], v - c[1]) - 52) / 60, 0, .75), ORA, 2.8)
    with cv.inside(B): cv.rays(c, 58, 125, 30, 1.9, seed=seed + 1)


def pelt(cv, seed):
    """Fur over the stock; the back of the receiver is darker, so the head and the arm stand out."""
    R = cv.rect(-470, -100, -80, 150); cv.put(R, VIO); cv.screen(R, lambda u, v: np.clip((np.interp(u, [-440, -300, -120, 40], [0, 24, 50, 40]) - v) / 90 + .16, 0, .85), VIO_D, 2.8)
    f = lambda u, v: 186 + 9 * np.sin(u / 37.0 + v / 23.0); cv.fur(R, f, 26, 1.7, 14, seed=seed, density=1.0, curl=.14); cv.fur(R, f, 18, 1.0, 21, VIO_L, seed=seed + 1, curl=.14)                                                     # noqa: E731
    D = cv.rect(-101, 58, -20, 150); cv.put(D, VIO_D); cv.screen(D, lambda u, v: np.clip((40 - v) / 90, 0, .6) + 0 * u, INK, 2.8); cv.fur(D, f, 26, 1.7, 14, seed=seed + 2, curl=.14); cv.fur(D, f, 20, 1.1, 17, VIO, seed=seed + 3, curl=.14)


def wraps(cv):
    """Hand wraps: bone cloth wound round the grip of the stock, an orange band at the foot."""
    M = cv.rect(-304, -156, 78, 150); cv.put(M, BONE); cv.screen(M, lambda u, v: np.clip((96 - v) / 26, 0, .7) + 0 * u, BONE_D, 2.4)
    with cv.inside(M):
        for i, z in enumerate(np.arange(-318, -140, 17.5)): cv.brush([(z, 76), (z + 9, 98), (z + 14, 128), (z + 16, 150)], 1.7, taper=(0, 0)); cv.brush([(z + 6, 82), (z + 11, 92)], .8, taper=(.1, .7)); cv.brush([(z + 11, 84), (z + 15, 96)], .8, taper=(.1, .7))
    for z in (-304, -156): cv.brush([(z, 70), (z, 155)], 2.2, taper=(0, 0), smooth=False)
    F = cv.rect(-442, -414, -80, 150); cv.put(F, ORA); cv.screen(F, lambda u, v: np.clip((30 - v) / 90, 0, .75) + 0 * u, ORA_D, 2.6); cv.brush([(-414, -80), (-414, 150)], 2.2, taper=(0, 0), smooth=False); cv.stitches([(-420, -70), (-420, 120)], 7, 5, .9, BONE)
    # tape on the lower strut
    p = path([(-268, 6), (-212, 22)]); T = cv.shape(ribbon(p, 24), BONE, 2.0, tone=BONE_D, R=16, smooth=False)
    with cv.inside(T):
        for z in (-256, -240, -224): cv.brush([(z - 8, -20), (z + 8, 46)], 1.5, taper=(0, 0), smooth=False)


def face(cv, c, s, deg=0, seed=4):
    with cv.at(c, s, deg):
        # shoulders and crest of fur
        out = [(-60, -14), (-64, 10), (-56, 34), (-38, 54), (-8, 66), (22, 60), (46, 42), (60, 18), (60, -10), (52, -38), (34, -58), (4, -68), (-28, -60), (-50, -40)]
        P = shaggy([tuple(cv.world(q)) for q in out], 13 * s, 10 * s, .45, seed); cv.T.append((np.eye(2), np.zeros(2), 1.0)); H = cv.shape(P, VIO, 2.6, tone=VIO_D, R=26 * s, depth=.6, smooth=False, feather=8, drop=(INK, 3.5, -4)); cv.T.pop()
        with cv.inside(H):
            for a, b, w, k in (((-20, 62), (-14, 36), 3.2, 1), ((-4, 66), (-2, 34), 3.6, 0), ((14, 62), (10, 36), 3.2, -1), ((-40, 50), (-30, 34), 3, 1), ((34, 50), (28, 34), 3, -1), ((-62, -20), (-42, -18), 3.2, 2), ((-54, -40), (-38, -32), 3, 2), ((60, -20), (43, -18), 3.2, -2), ((52, -42), (38, -33), 3, -2)): cv.stripe(a, b, w, k)
        # ears
        for x, d in ((-55, 8), (55, -8)): cv.shape(ellipse((x, 10), 9.5, 13, d), SKIN, 1.9, tone=SKIN_D, R=7, smooth=False); cv.shape(ellipse((x + (1.5 if x < 0 else -1.5), 9), 4.6, 7.5, d), SKIN_D, 1.0, R=4, smooth=False)
        # bare face
        F = cv.shape([(-40, 12), (-37, 26), (-20, 33), (0, 28), (20, 33), (37, 26), (40, 12), (37, -4), (43, -22), (40, -42), (24, -57), (0, -61), (-24, -57), (-40, -42), (-43, -22), (-37, -4)], SKIN, 2.2, tone=SKIN_D, R=17, depth=.5, feather=6)
        # mouth
        m = path([(-36, -17, 1), (-22, -25), (0, -22), (22, -25), (36, -17, 1), (36, -34), (24, -52), (0, -57), (-24, -52), (-36, -34)], True); cv.brush(np.vstack([m, m[:2]]), 2.2, taper=(0, 0), smooth=False); Q = cv.put(cv.mask(m), GUM)
        with cv.inside(Q):
            cv.shape([(-24, -50), (-12, -37), (0, -40), (12, -37), (24, -50), (14, -66), (-14, -66)], ORA, 1.5, tone=ORA_D, R=10); cv.brush([(0, -40), (1, -50), (0, -58)], 1.2, taper=(.1, .6))
            cv.put(cv.mask(path([(-40, -14, 1), (-24, -28), (0, -25), (24, -28), (40, -14, 1), (30, -6), (-30, -6)], True)), SKIN_D)
            for x, w in ((-12.4, 8), (-4.2, 8.4), (4.2, 8.4), (12.4, 8)): cv.shape([(x - w * .5, -22, 1), (x + w * .5, -22, 1), (x + w * .44, -32), (x, -33.4), (x - w * .44, -32)], BONE, 1.0, tone=BONE_D, R=4)
            for x, w in ((-10, 6.6), (-3.3, 6.6), (3.4, 6.6), (10, 6.6)): cv.shape([(x - w * .5, -60, 1), (x + w * .5, -60, 1), (x + w * .44, -50.6), (x, -49.4), (x - w * .44, -50.6)], BONE, 1.0, tone=BONE_D, R=4)
            for x, L in ((-31, 10), (31, 10)): cv.tooth((x, -19), (x, -19 - L), 7.5, line=1.0, tone=BONE_D)
        cv.tooth((-22, -21), (-20, -47), 12, 1.5, line=1.5, tone=BONE_D); cv.tooth((22, -21), (20, -47), 12, -1.5, fill=YEL, tone=ORA, line=1.5); cv.tooth((-19, -57), (-23, -36), 10, -1, line=1.3, tone=BONE_D); cv.tooth((19, -57), (23, -36), 10, 1, line=1.3, tone=BONE_D)
        # muzzle: upper lip, wide nose
        for sg in (-1, 1): cv.brush([(sg * 38, -13), (sg * 24, -20.5), (sg * 8, -18), (0, -17)], 2.0, taper=(.2, .2)); cv.brush([(sg * 21, -4), (sg * 31, -9), (sg * 36, -18)], 1.7, taper=(.3, .5)); cv.brush([(sg * 24, 0), (sg * 34, -4), (sg * 39, -11)], 1.2, taper=(.3, .5))
        N = cv.shape([(-21, -9), (-17, 0), (-8, 4), (0, 2.5), (8, 4), (17, 0), (21, -9), (14, -16.5), (5, -13.5), (0, -15.5), (-5, -13.5), (-14, -16.5)], SKIN_D, 2.0, tone=VIO_D, R=8, hi=SKIN_L)
        for sg in (-1, 1): cv.put(cv.mask(ellipse((sg * 10, -8.6), 5.6, 3.9, -sg * 14)))
        # eyes: small, lit, under one heavy brow
        for sg in (-1, 1):
            e = path([(sg * 8, 6.5, 1), (sg * 16, 5), (sg * 27, 9), (sg * 31, 16, 1), (sg * 20, 17), (sg * 11, 13)], True); cv.brush(np.vstack([e, e[:2]]), 2.4, taper=(0, 0), smooth=False); E = cv.put(cv.mask(e), YEL)
            with cv.inside(E): cv.screen(E, .3, ORA, 1.8); cv.put(cv.mask(ellipse((sg * 18.5 + 1.5, 10.6), 4.2))); cv.put(cv.mask(ellipse((sg * 18.5 - .2, 12.4), 1.6)), '#ffffff')
            cv.brush([(sg * 10, 1.5), (sg * 20, 0), (sg * 31, 6)], 1.4)
        cv.shape([(-43, 17), (-40, 29), (-26, 32), (-10, 24), (0, 19), (10, 24), (26, 32), (40, 29), (43, 17), (32, 19), (18, 14.5), (6, 9), (0, 7), (-6, 9), (-18, 14.5), (-32, 19)], SKIN, 2.4, tone=SKIN_D, R=8, hi=SKIN_L, depth=.55)
        for a, b, k in (((-5, 22), (-3, 11), 1), ((5, 22), (3, 11), -1)): cv.stripe(a, b, 1.9, k)
        # plaster over the brow, swelling under one eye
        with cv.at((25, 30), 1.0, -24): cv.shape([(-17, -5.5), (-13, -7), (13, -7), (17, -5.5), (17, 5.5), (13, 7), (-13, 7), (-17, 5.5)], BONE, 1.7, tone=BONE_D, R=6); cv.shape([(-6, -6.4, 1), (6, -6.4, 1), (6, 6.4, 1), (-6, 6.4, 1)], '#ffd9a8', .9)
        with cv.at((25, 30), 1.0, -24):
            for x, y in ((-12, 2.5), (-12, -2.5), (12, 2.5), (12, -2.5)): cv.put(cv.mask(ellipse((x, y), .95)))


def arm(cv, a, b, w0, w1, seed, wrist=None):
    p = path([a, ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 - 7), b]); A = cv.shape(shaggy(ribbon(p, [w0, (w0 + w1) / 2 + 2, w1]), 7, 10, -.5, seed), VIO, 2.4, tone=VIO_D, R=22, depth=.6, smooth=False, feather=8)
    f = lambda u, v: 184 + 7 * np.sin(u / 29.0 + v / 15.0); mid = lambda u: np.interp(u, p[:, 0], p[:, 1])                                       # noqa: E731
    with cv.inside(A): cv.screen(A, lambda u, v: np.clip(.46 - np.abs(v - mid(u) - 11) / 24, 0, .5), VIO_L, 2.6); cv.fur(A, f, 22, 1.5, 16, seed=seed, curl=.12); cv.fur(A, f, 15, .9, 26, VIO_L, seed=seed + 1, curl=.12)


def punch(cv, c, s, deg=0):
    """The glove from the side, knuckles to +u."""
    with cv.at(c, s, deg):
        K = cv.shape([(-84, -27, 1), (-46, -30, 1), (-42, 0), (-46, 31, 1), (-84, 27, 1), (-80, 0)], BONE, 2.2, tone=BONE_D, R=18, depth=.5)
        with cv.inside(K):
            cv.put(cv.mask(np.array([(-74, -40), (-66, -40), (-63, 0), (-66, 40), (-74, 40), (-71, 0)], float)), ORA); cv.brush([(-74, -40), (-71, 0), (-74, 40)], 1.1, taper=(0, 0)); cv.brush([(-66, -40), (-63, 0), (-66, 40)], 1.1, taper=(0, 0))
        M = cv.shape([(-48, -26), (-24, -38), (10, -46), (40, -40), (57, -20), (60, 6), (50, 32), (24, 46), (-8, 44), (-34, 36), (-49, 26), (-44, 0)], ORA, 2.8, tone=ORA_D, R=34, depth=.62, hi=ORA_L, feather=13)
        with cv.inside(M):
            cv.brush([(20, 44), (31, 26), (33, 2), (26, -20), (12, -34)], 1.9, taper=(.05, .5)); cv.brush([(-40, -14), (-22, -22), (2, -26)], 1.5, taper=(.1, .7)); cv.brush([(38, 38), (47, 18), (48, -4)], [3.0, 3.6, 1.8], ORA_L, taper=(.3, .6))
            for y, k in ((14, 3), (-4, 3)): cv.stripe((-46, y), (-22, y + 2), 1.9, k)
        T = cv.shape([(-36, 26), (-22, 40), (0, 48), (22, 43), (34, 30), (30, 17), (12, 13), (-8, 15), (-24, 12)], ORA, 2.6, tone=ORA_D, R=14, depth=.5, hi=ORA_L, feather=6); cv.stitches([(-20, 20), (-2, 23), (14, 21)], 6, 5, .9, BONE)


def teeth(cv, seed):
    """Magazine: what the last one lost."""
    M = cv.rect(140, 300, -345, -58); cv.put(M, ORA); rng = np.random.default_rng(seed); ax = lambda y: 200 + (-y - 60) * .158                                           # noqa: E731
    cv.screen(M, lambda u, v: np.clip((ax(v) + 4 - u) / 34, 0, .75), ORA_D, 2.8)
    with cv.inside(M):
        for i, y in enumerate((-86, -124, -160, -198, -234, -270)):
            x = ax(y) + (-9, 9, -6, 10, -10, 5)[i]; d = (20, -35, 160, 35, -20, 200)[i]; k = (1.0, .84, 1.06, .9, 1.0, .82)[i]
            for o in (-7, 0, 7): cv.brush([(x + o - 3, y + 15), (x + o - 6, y + 32 - abs(o))], 1.3, taper=(.1, .8))
            with cv.at((x, y), k, d): cv.shape([(-9, 8), (-4, 11), (0, 8.6), (4, 11), (9, 8), (9, -1), (6.5, -14, 1), (2.6, -4), (0, -3), (-2.6, -4), (-6.5, -14, 1), (-9, -1)], BONE, 1.7, tone=BONE_D, R=7, hi='#ffffff')
    cv.put(cv.rect(140, 300, -345, -311), VIO)


def scene(cv, seed, up):
    ring(cv, seed); pelt(cv, seed); c = (322, 58); burst(cv, c, seed); cv.speed(120, 262, 88, 108, 4, 2.2, BONE, seed=seed, taper=(.8, .1)); cv.speed(120, 262, 8, 22, 3, 2.0, BONE, seed=seed + 2, taper=(.8, .1))
    B = cv.rect(-20, 240, -70, 8); cv.put(B, VIO_D); cv.screen(B, lambda u, v: np.clip(-v / 90, .1, .7) + 0 * u, INK, 2.8); cv.fur(B, 205, 24, 1.6, 14, seed=seed, curl=.14); cv.fur(B, 205, 18, 1.1, 16, VIO, seed=seed + 1, curl=.14)
    arm(cv, (40, 40), (246, 50 if up else 56), 34, 25, seed); punch(cv, (331, 59) if up else (330, 57), .95, 13 if up else 4); wraps(cv); teeth(cv, seed)
    cv.put(cv.rect(-122, -99, -20, 150), ORA); cv.brush([(-99, -20), (-99, 150)], 2.0, taper=(0, 0), smooth=False); face(cv, (12, 59), .98, -4)


def right(cv): scene(cv, 3, False)


def left(cv): scene(cv, 8, True)

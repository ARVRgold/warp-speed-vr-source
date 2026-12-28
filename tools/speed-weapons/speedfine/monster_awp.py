"""COLD SNAP (awp): a yeti in pink earmuffs who licked the rifle. The head fills the stock, the tongue is stretched along the whole chassis and
frozen fast to the fore end, and one furry fist on the magazine is trying to pull it loose. Ice blue, white fur, hot pink and ink."""
import numpy as np
from .monster_kit import path, shaggy, ellipse, horn, ribbon, star, resample, normals
from .monster_paint import rule
from .monster_shared_B import ramp, glow, lid, dot, puff

ID, LABEL = 'coldsnap', 'COLD SNAP'
INK, GROUND = '#07101f', '#1fa6ee'
ICE, ICE_D, ICE_L, SNOW, SNOW_D, SKIN, SKIN_D, PINK, PINK_D, PINK_L, BONE, BONE_D, GUM = '#38bdf8', '#0b57b8', '#c4f3ff', '#f7fdff', '#6cc0f5', '#5f8dff', '#2a35a8', '#ff3f96', '#a80f5c', '#ffb3d6', '#fff0d2', '#c9956a', '#52062f'

QUIET = [rule('black', slot=1), rule('dark', z=(240, 1100), y=(36, 80), x=(0, 17)), rule('dark', z=(-46, 250), y=(33.8, 80)), rule('black', z=(-42, 240), y=(63.5, 74)), rule('rubber', z=(-400, -364.5)), rule('black', z=(-344, -252), y=(62.6, 90)), rule('grip', z=(-80, -2), y=(-120, -31)), rule('dark', z=(480, 1100)),
         rule('black', z=(-22, 62), y=(-60, -7)), rule(PINK, z=(4, 18), y=(-36, -8), x=(0, 5)), rule('art', slot=2), rule('bright', slot=3), rule(PINK, slot=3, x=('s', 50, 100)), rule('brass', slot='awp-chamber#0')]
WEAR = [((0, 60, -364), 50, .9), ((0, -94, -360), 50, 1.0), ((0, -62, 105), 50, .8), ((0, 12, 470), 40, .9), ((0, 28, -160), 60, .4)]


def flake(cv, c, r, w=1.2, deg=0, color=SNOW):
    for k in range(6):
        a = np.radians(deg + 60 * k); d = np.array([np.cos(a), np.sin(a)]); n = np.array([-d[1], d[0]]); c = np.asarray(c, float); cv.brush([c, c + d * r], w, color, taper=(0, .1), smooth=False)
        for t in (.5, .78): cv.brush([c + d * r * t, c + d * r * (t + .24) + n * r * .24], w * .8, color, taper=(0, .2), smooth=False); cv.brush([c + d * r * t, c + d * r * (t + .24) - n * r * .24], w * .8, color, taper=(0, .2), smooth=False)


def cold(cv, seed):
    A = cv.rect(-420, 520, -140, 130); cv.put(A, ICE); cv.screen(A, lambda u, v: np.clip((16 - v) / 60 + .10, 0, .8) + 0 * u, ICE_D, 3.0); rng = np.random.default_rng(seed)
    for z, y, r in ((-176, -14, 9), (-120, -9, 7), (32, -2, 6), (188, 2, 6), (224, -2, 5), (276, 27, 5), (416, 8, 11), (452, 18, 7), (446, -1, 5)): flake(cv, (z, y), r, .9 if r < 8 else 1.2, rng.uniform(0, 60))
    P = cv.rect(-420, -196, -140, 130); cv.put(P, PINK); cv.screen(P, glow((-285, -14), 60, .05, 130, .8), PINK_D, 2.8)
    with cv.inside(P): cv.rays((-285, -14), 60, 200, 26, 1.9, seed=seed)
    cv.brush([(-196, -60), (-199, 0), (-195, 60)], 2.0, taper=(0, 0))


def snowcap(cv, seed):
    """Snow lies on everything that looks up, and drips off in icicles."""
    rng = np.random.default_rng(seed); top = [(-200, 80, 1)]; z = -200; pts = []
    while z < 480: w = rng.uniform(16, 34); pts += [(z, 27 + rng.uniform(-1, 1)), (z + w * .5, 22 - rng.uniform(0, 5))]; z += w
    S = cv.shape(top + pts + [(482, 26), (482, 80, 1)], SNOW, 2.0, tone=SNOW_D, R=7, depth=.45)
    for i in range(18): z = rng.uniform(170, 462); L = rng.uniform(6, 13); cv.shape(horn((z, -10), (z + 1, -10 + L + 3), 5.5, 0, power=.6), ICE_L, 1.2, tone=ICE, R=3, smooth=False)                                 # rime along the lower edge


def tracks(cv, off):
    """Along the top somebody big walked off through the snow: left foot on the left side, right foot on the right."""
    for z in np.arange(-176 + off, 470, 58.0):
        if -52 < z < 262: continue
        with cv.at((z, 42.5), .40, 4): cv.shape([(-26, -10), (-8, -13), (12, -15), (18, 0), (12, 15), (-8, 13), (-26, 10), (-32, 0)], ICE, 3.0, tone=ICE_D, R=10); [cv.shape(ellipse((x, y), a, 6.0, d), ICE, 2.6, tone=ICE_D, R=5, smooth=False) for x, y, a, d in ((28, -13, 8, -16), (34, 0, 9.5, 0), (28, 13, 8, 16))]


def tongue(cv, seed):
    p = resample(path([(-306, -57), (-282, -56), (-240, -46), (-196, -20), (-140, 0), (-70, 8), (0, 10), (70, 14), (140, 12), (215, 13), (285, 11), (350, 9), (378, 9)]), 1.0); n = len(p); s = np.linspace(0, 1, n); w = np.interp(s, [0, .02, .05, .10, .22, .5, .8, .93, 1], [2, 9, 15, 18, 13, 9.5, 8.0, 10.5, 13.5])
    # the frozen patch it is stuck to
    cv.shape(star((372, 9), 24, 38, 13, seed, 5, .35, .72), SNOW, 2.0, tone=SNOW_D, R=12, smooth=False); T = cv.shape(np.vstack([ribbon(p, w)[:n], np.array([p[-1] + (11 * np.cos(a), 13.5 * np.sin(a)) for a in np.linspace(1.45, -1.45, 14)]), ribbon(p, w)[n:]]), PINK, 2.5, tone=PINK_D, R=13, depth=.55, smooth=False, drop=(ICE_D, 1, -5))
    with cv.inside(T):
        cv.brush(p + np.stack([0 * w, w * .52], 1), [3.0, 2.4, 1.6, 1.4, 2.6], PINK_L, taper=(.05, .1), smooth=False); cv.brush(p, [2.0, 1.6, 1.1, 1.0, 1.6], taper=(0, .06), smooth=False); rng = np.random.default_rng(seed)
        for i in range(50, n - 10, 13): k = rng.uniform(-.72, -.25); q = p[i] + (rng.uniform(-3, 3), w[i] * k); dot(cv, q, 1.1, color=PINK_D)
        for i in (150, 172, 205, 330, 352, 470, 492): cv.brush([p[i] + (-3, w[i]), p[i] + (1, w[i] * .3)], 1.3, taper=(0, .7)); cv.brush([p[i] + (3, -w[i]), p[i] + (0, -w[i] * .3)], 1.3, taper=(0, .7))     # stretch marks
    for q, r in (((362, 15), 4), ((380, 4), 3), ((370, 1), 2.4), ((386, 13), 2.4)): cv.shape(ellipse(q, r), ICE_L, 1.1, tone=ICE, R=r, hi='#ffffff', smooth=False)
    for z, L in ((-150, 15), (-104, 11), (40, 12), (196, 13), (244, 10), (318, 14)): i = int(np.argmin(np.abs(p[:, 0] - z))); cv.shape(horn(p[i] - (0, w[i] - 2), p[i] - (-1, w[i] + L), 6, 0, power=.6), ICE_L, 1.4, tone=ICE, R=3, hi='#ffffff', smooth=False)          # frozen drool


def fist(cv, seed):
    """Magazine and well: the forearm, and the hand that pulls."""
    A = cv.rect(48, 164, -80, 2); cv.put(A, SNOW); cv.screen(A, lambda u, v: np.clip((u - 96) / 90 + (-30 - v) / 90, 0, .75), SNOW_D, 2.8); f = lambda u, v: 268 + 10 * np.sin(u / 13.0); cv.fur(A, f, 17, 1.5, 11, seed=seed, curl=.14); cv.fur(A, f, 12, .9, 13, ICE_D, seed=seed + 1, curl=.14)             # noqa: E731
    cv.put(cv.rect(40, 170, -80, -56), PINK); cv.brush([(40, -56), (170, -56)], 1.6, taper=(0, 0), smooth=False)
    M = cv.shape(shaggy([(64, -20), (62, -6), (72, 4), (106, 7), (140, 4), (150, -6), (148, -20), (106, -26)], 8, 9, .2, seed), SNOW, 2.2, tone=SNOW_D, R=12, smooth=False, feather=5)
    for i, (x, d) in enumerate(((76, 8), (96, 3), (116, -2), (136, -7))):
        with cv.at((x, 13), 1.0, d): F = cv.shape([(-9.5, -13), (-10.5, 4), (-7, 14), (0, 16.5), (7, 14), (10.5, 4), (9.5, -13), (0, -16)], SKIN, 2.2, tone=SKIN_D, R=9, hi=ICE_L); cv.shape([(-5.5, 4), (-5, 11), (0, 13), (5, 11), (5.5, 4), (0, 2)], '#0f1a4d', 1.2, R=4, hi='#ffffff'); cv.brush([(-7, -5), (0, -3.5), (7, -5)], 1.2)


def muff(cv, c, r, seed): puff(cv, c, r, PINK, PINK_D, 11, 2.4, seed, 1.0); [cv.brush([(c[0] + r * .5 * np.cos(a), c[1] + r * .5 * np.sin(a)), (c[0] + r * .82 * np.cos(a + .25), c[1] + r * .82 * np.sin(a + .25))], 1.4, PINK_L if a > .6 and a < 3 else None, taper=(.2, .6)) for a in np.arange(0, 6.2, .52)]


def head(cv, c, s, deg, seed):
    with cv.at(c, s, deg):
        cv.brush([(-58, 8), (-50, 50), (-24, 70), (0, 75), (24, 70), (50, 50), (58, 8)], 6.4, taper=(0, 0)); cv.brush([(-58, 8), (-50, 50), (-24, 70), (0, 75), (24, 70), (50, 50), (58, 8)], 4.2, PINK, taper=(0, 0))
        out = [(-52, -20), (-58, 6), (-52, 34), (-34, 56), (-8, 66), (20, 62), (42, 46), (55, 22), (57, -6), (52, -34), (36, -60), (10, -74), (-20, -72), (-42, -54)]; P = shaggy([tuple(cv.world(q)) for q in out], 15 * s, 10 * s, .4, seed); cv.T.append((np.eye(2), np.zeros(2), 1.0)); H = cv.shape(P, SNOW, 2.8, tone=SNOW_D, R=28 * s, depth=.55, smooth=False, feather=9, drop=(INK, 3, -5)); cv.T.pop()
        with cv.inside(H):
            for a, b, w, k in (((-14, 62), (-10, 40), 2.6, 1), ((4, 64), (4, 42), 2.8, 0), ((22, 58), (18, 40), 2.6, -1), ((-34, 50), (-26, 36), 2.4, 1), ((-54, 8), (-42, 8), 2.4, 1), ((-54, -18), (-41, -14), 2.4, 2), ((54, 2), (43, 4), 2.4, -1), ((52, -24), (41, -20), 2.4, -2), ((-34, -58), (-28, -46), 2.4, 1), ((24, -66), (22, -54), 2.4, 1)): cv.stripe(a, b, w, k)
        muff(cv, (-57, 4), 17, seed); muff(cv, (57, 4), 17, seed + 1)
        F = cv.shape([(-36, 14), (-32, 32), (-16, 38), (0, 33), (16, 38), (32, 32), (36, 14), (35, -8), (38, -30), (28, -52), (0, -62), (-28, -52), (-38, -30), (-35, -8)], SKIN, 2.4, tone=SKIN_D, R=17, depth=.5, feather=5)
        # mouth, wide open round the tongue
        m = path([(-31, -14, 1), (-14, -19), (0, -17), (16, -19), (33, -13, 1), (35, -34), (22, -53), (0, -57), (-22, -53), (-33, -34)], True); cv.brush(np.vstack([m, m[:2]]), 2.4, taper=(0, 0), smooth=False); Q = cv.put(cv.mask(m), GUM)
        with cv.inside(Q):
            for x, w in ((-17, 9), (-8, 9.5), (2, 9.5), (12, 9.5), (22, 9)): cv.shape([(x - w * .5, -13, 1), (x + w * .5, -13, 1), (x + w * .44, -26), (x, -28), (x - w * .44, -26)], BONE, 1.2, tone=BONE_D, R=4)
            cv.shape([(-30, -46), (-10, -40), (14, -42), (34, -38), (40, -70), (-30, -70)], PINK, 1.6, tone=PINK_D, R=10)
        cv.tooth((-26, -47), (-30, -20), 11, 2, line=1.6, tone=BONE_D)
        # nose with an icicle, brows, eyes on stalks of panic
        N = cv.shape([(-15, -2), (-10, 8), (0, 10), (10, 8), (15, -2), (7, -8), (0, -6), (-7, -8)], '#0f1a4d', 2.0, R=8, hi=ICE_L); cv.shape(horn((6, -7), (8, -26), 7, 0, power=.55), ICE_L, 1.6, tone=ICE, R=3, hi='#ffffff', smooth=False)
        for x, y, a, b, px in ((-17, 20, 12.5, 14.5, 2), (17, 20, 14.5, 16.5, 3)):
            E = cv.shape(ellipse((x, y), a, b, 0), '#ffffff', 2.4, tone=ICE_L, R=9, smooth=False); dot(cv, (x + px, y - 5), 3.8, 4.4); dot(cv, (x + px - 1.4, y - 3.2), 1.3, color='#ffffff')
            with cv.inside(E): [cv.brush([(x + a * np.cos(g), y + b * np.sin(g)), (x + a * .55 * np.cos(g + .2), y + b * .55 * np.sin(g + .2))], .8, PINK, taper=(0, .7)) for g in (.4, 2.6, 3.5, 5.6)]
        cv.shape([(-36, 36, 1), (-28, 44), (-10, 48), (-2, 42, 1), (-12, 39), (-26, 34)], SNOW, 2.0, tone=SNOW_D, R=4); cv.shape([(38, 38, 1), (30, 48), (12, 53), (2, 45, 1), (14, 43), (28, 37)], SNOW, 2.0, tone=SNOW_D, R=4)
        for q, L in (((-32, 6), 10), ((35, 3), 12)): cv.shape([(q[0], q[1] + L * .7, 1), (q[0] + 4.4, q[1] - 2), (q[0], q[1] - 6.5), (q[0] - 4.4, q[1] - 2)], ICE_L, 1.6, tone=ICE, R=4, hi='#ffffff')


def scene(cv, seed, off): cold(cv, seed); snowcap(cv, seed); tracks(cv, off); head(cv, (-291, -11), 1.07, -4, seed); tongue(cv, seed); lips(cv, (-291, -11), 1.07, -4); fist(cv, seed)


def lips(cv, c, s, deg):
    """The lower lip and one tusk go back over the root of the tongue."""
    with cv.at(c, s, deg): cv.tooth((30, -48), (35, -21), 11, -2, line=1.6, tone=BONE_D)


def right(cv): scene(cv, 3, 0)


def left(cv): scene(cv, 8, 29)

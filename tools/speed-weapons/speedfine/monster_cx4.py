"""ALLEY CAT (cx4): the whole gun is one leaping punk cat. Head on the receiver, a clawed arm reaching for the muzzle, striped back
along the stock, tail wound down the lower strut, dinner on the magazine. Hot pink, mint, ink and bone."""
import numpy as np
from .monster_kit import path, shaggy, ellipse, horn, ribbon, star
from .monster_paint import rule

ID, LABEL = 'alleycat', 'ALLEY CAT'
INK, GROUND = '#0b0810', '#2b0f3f'
PINK, PINK_D, PINK_L, MINT, MINT_D, BONE, BONE_D, YEL = '#ff2a7f', '#a30d58', '#ff9cc6', '#4fe8bd', '#0f8f86', '#fff0d2', '#e58fb0', '#ffe14a'

QUIET = [rule('black', z=(-40, 265), y=(87.5, 100), x=(0, 15)), rule(MINT, z=(92, 206), y=(88.5, 100), x=(0, 15)), rule('black', y=(97, 150)), rule('black', z=(-6, 26), y=(88, 150)), rule('black', z=(440, 480), y=(88, 150)),
         rule('dark', z=(474, 700)), rule('rubber', z=(-480, -451)), rule('grip', z=(-90, 45), y=(-155, 11)), rule('black', z=(38, 170), y=(-60, 10)), rule('black', z=(335, 455), y=(0, 12)), rule('black', z=(380, 460), x=(21.5, 40)),
         rule('bright', z=(-300, -130), y=(44, 62), x=(18.1, 30)), rule('art', slot=1), rule(MINT, z=(55, 80), y=(-40, 2), x=(0, 6)), rule('dark', slot=2), rule('bright', slot=3), rule(MINT, slot=3, x=('s', -70, -22))]
WEAR = [((0, -262, -40), 30, 1.0), ((0, 66, -455), 60, .8), ((0, -80, -455), 60, .9), ((0, 12, 420), 60, .9), ((0, -118, -250), 90, .7), ((0, 87, 474), 40, 1.0)]


def head(cv, c, s, deg=0, mouth=1.0):
    with cv.at(c, s, deg):
        # mohawk: mint blades swept back
        for i, (x, y, L, a) in enumerate([(26, 33, 34, 62), (17, 36, 44, 74), (6, 38, 50, 86), (-6, 38, 52, 98), (-18, 37, 48, 111), (-30, 33, 40, 124), (-40, 27, 30, 138)]):
            r = np.radians(a); tip = (x + L * np.cos(r), y + L * np.sin(r)); cv.shape(horn((x, y - 6), tip, 19, -4, power=.62), MINT, 1.7, tone=MINT_D, R=7, smooth=False)
        # ears, laid flat in anger; one is torn
        for pts, inner in (([(-16, 36, 1), (-40, 50), (-56, 54, 1), (-59, 43, 1), (-66, 55, 1), (-88, 55, 1), (-70, 30), (-52, 6, 1)], [(-32, 34, 1), (-48, 41), (-57, 39, 1), (-64, 45), (-76, 49, 1), (-64, 30), (-50, 16, 1)]),
                           ([(16, 36, 1), (40, 56), (84, 62, 1), (68, 32), (50, 6, 1)], [(30, 35, 1), (46, 48), (72, 55, 1), (62, 32), (49, 16, 1)])):
            cv.shape(pts, PINK, 2.0, tone=PINK_D, R=10); m = cv.shape(inner, PINK_D, 1.0); cv.feather(cv.world(path(inner, True)), m, 11 * s, side=(0, -1))
        for q, r in (((-79, 47), 4.6), ((-72, 42), 4.2)): cv.put(cv.mask(ellipse(q, r + 1.4))); cv.put(cv.mask(ellipse(q, r)), MINT); cv.put(cv.mask(ellipse(q, r - 2.0)), PINK_D)
        # skull and cheeks
        fur = lambda u, v, a, b: np.clip((abs((u - c[0]) / s) - 34) / 14, 0, 1) * np.clip((22 - (v - c[1]) / s) / 14, 0, 1)      # noqa: E731
        out = [(0, 39), (-22, 38), (-42, 29), (-54, 13), (-60, -4), (-60, -20), (-48, -35), (-30, -48), (-12, -57), (8, -60), (26, -56), (42, -44), (54, -28), (60, -10), (57, 8), (46, 26), (24, 37)]
        A, b, sc = cv.T[-1]; P = shaggy([tuple(cv.world(q)) for q in out], tuft=13 * s, pitch=9.5 * s, lean=.35, seed=4, where=fur); cv.T.append((np.eye(2), np.zeros(2), 1.0)); M = cv.shape(P, PINK, 2.4, tone=PINK_D, R=24 * s, depth=.62, smooth=False, feather=9); cv.T.pop()
        with cv.inside(M):
            for a, b, w, k in (((0, 40), (2, 18), 3.4, 0), ((-13, 39), (-8, 23), 2.8, 1), ((13, 39), (10, 22), 2.8, -1), ((-62, 2), (-40, -2), 3.0, 2), ((-62, -13), (-42, -12), 3.0, 1), ((64, 4), (50, -2), 3.0, -2), ((64, -12), (50, -14), 2.6, -1)): cv.stripe(a, b, w, k)
        # mouth
        mo = path([(-47, -9, 1), (-38, -20), (-18, -21), (5, -17), (24, -21), (42, -20), (52, -7, 1), (48, -26), (36, -44), (20, -53), (4, -55), (-14, -52), (-32, -41), (-44, -25)], True); cv.brush(np.vstack([mo, mo[:2]]), 2.0, taper=(0, 0), smooth=False); T = cv.put(cv.mask(mo), '#3d0524')
        with cv.inside(T):
            cv.shape([(-30, -46), (-12, -33), (4, -36), (20, -33), (36, -46), (20, -64), (-14, -64)], PINK, 1.4, tone=PINK_D, R=12); cv.brush([(4, -36), (5, -46), (3, -56)], 1.3, taper=(.1, .6))
            cv.put(cv.mask(path([(-50, -4, 1), (-38, -24), (-18, -26), (5, -22), (24, -26), (42, -24), (54, -4, 1), (40, 0), (-40, 0)], True)), PINK_D)
            for x, y, L, w, k in ((-39, -19, 9, 6.5, 0), (-31, -21, 11, 7.5, 0), (-9, -19, 8, 6, 0), (-3, -18, 7, 5.5, 0), (3, -17, 7, 5.5, 0), (9, -17, 7, 5.5, 0), (15, -18, 8, 6, 0), (36, -20, 11, 7.5, 0), (43, -17, 9, 6.5, 0)): cv.tooth((x, y), (x + k, y - L), w, line=.9)
            for x, y, L, w in ((-28, -47, 9, 7), (-8, -56, 8, 6), (-1, -57, 7, 6), (7, -57, 7, 6), (14, -56, 8, 6), (34, -46, 9, 7)): cv.tooth((x, y), (x, y + L), w, line=.9)
        cv.tooth((-20, -18), (-16, -43), 12.5, 1.5, line=1.4); cv.tooth((26, -18), (23, -43), 12.5, -1.5, line=1.4); cv.tooth((-18, -54), (-20, -33), 9.5, -1, line=1.2); cv.tooth((23, -54), (26, -33), 9.5, 1, line=1.2)
        # muzzle pads, nose, snarl
        cv.shape([(4, -8), (-8, -5), (-26, -6), (-39, -12), (-41, -19), (-31, -23), (-16, -24), (-2, -20), (4, -15)], BONE, 1.7, tone=BONE_D, R=8, depth=.45); cv.shape([(5, -8), (18, -5), (34, -6), (46, -11), (47, -18), (37, -23), (22, -24), (10, -20), (5, -15)], BONE, 1.7, tone=BONE_D, R=8, depth=.45)
        for x, y in ((-30, -13), (-24, -17), (-19, -12), (-13, -17), (18, -17), (24, -12), (29, -17), (35, -13)): cv.put(cv.mask(ellipse((x, y), 1.35)))
        cv.shape([(-9, 1), (4, 4), (18, 1), (15, -7), (5, -13), (-5, -7)], '#4a0a2e', 1.7, hi=None, R=5); cv.put(cv.mask(ellipse((0, -.6), 4.2, 1.7, 14)), PINK_L)
        for a, b, k, w in (((-14, 4), (-22, -3), 2, 1.3), ((-9, 9), (-17, 4), 2, 1.2), ((22, 3), (31, -3), -2, 1.3), ((18, 9), (25, 4), -2, 1.2), ((0, 11), (3, 6), 0, 1.1), ((8, 11), (6, 6), 0, 1.1)): cv.stripe(a, b, w, k)
        # the good eye
        eye = path([(8, 4, 1), (17, 14), (33, 22), (49, 24, 1), (45, 10), (33, 2), (20, 0)], True); cv.brush(np.vstack([eye, eye[:2]]), 2.2, taper=(0, 0), smooth=False); E = cv.put(cv.mask(eye), YEL)
        with cv.inside(E): cv.screen(E, lambda u, v: np.clip((v - c[1] - 11 * s) / (15 * s), 0, .8), '#ff9a1f', 2.0); cv.put(cv.mask(ellipse((30, 11), 4.0, 12.5, -12))); cv.put(cv.mask(ellipse((25.5, 14.5), 2.2, 2.8)), '#ffffff')
        cv.brush([(2, 2), (14, 15), (32, 26), (55, 31)], [2.4, 4.6, 5.0, 2.6], taper=(.15, .4)); cv.brush([(14, -2), (28, -3), (42, 4)], 1.2)
        # the patch
        for a in ([(-37, 16), (-48, 24), (-58, 26)], [(-8, 17), (10, 30), (26, 40)]): cv.brush(a, 3.6, taper=(0, 0), wob=.02); cv.brush(a, 1.0, MINT, taper=(0, 0), wob=.05)
        cv.shape([(-40, 19), (-22, 22), (-5, 14), (-6, 1), (-18, -8), (-32, -6), (-41, 5)], '#17111f', 1.6, rim=MINT, rimw=2.6, R=9); cv.stitches([(-36, 15.5), (-22, 18), (-9, 11.5)], 5.2, 3.6, .75, BONE)
        for q, r in (((-23, 5), 6.0),): cv.shape(ellipse(q, r), BONE, 1.0, tone='#8a7d9a', R=6, smooth=False)
        cv.stripe((-46, 33), (-30, 25), 2.2, 1)
        # whiskers
        for pts in ([(-36, -14), (-58, -10), (-86, 2)], [(-36, -18), (-60, -20), (-90, -18)], [(-33, -21), (-55, -30), (-78, -38)], [(42, -14), (62, -10), (84, 0)], [(42, -18), (64, -20), (88, -20)]): cv.brush(pts, 1.7, taper=(.05, .9), wob=.04); cv.brush(pts, .8, BONE, taper=(.05, .9), wob=.04)
    return M


def paw(cv, c, s, deg=0, spread=1.0):
    """A cat's hand seen from above, claws out, pointing to +u."""
    with cv.at(c, s, deg):
        for i, (y, a, L) in enumerate(((-25, -30, 25), (-9, -10, 33), (9, 8, 34), (25, 27, 27))):
            r = np.radians(a * spread); d = np.array([np.cos(r), np.sin(r)]); q = np.array([20, y * .8]) + d * 16; cv.claw(q + d * 8, q + d * (12 + L) + np.array([0, -7]), 12, 4.5, tone='#e2a56a', line=1.6)
        cv.shape([(-34, -20), (-10, -27), (14, -27), (24, -12), (26, 0), (24, 13), (14, 27), (-10, 27), (-34, 20)], PINK, 2.0, tone=PINK_D, R=16)
        for i, (y, a) in enumerate(((-25, -30), (25, 27), (-9, -10), (9, 8))):
            r = np.radians(a * spread); d = np.array([np.cos(r), np.sin(r)]); q = np.array([20, y * .8]) + d * 9; cv.shape(ellipse(q, 15, 10.5, a * spread), PINK, 1.9, tone=PINK_D, hi=PINK_L, R=9, smooth=False)
        for y in (-13, 0, 13): cv.stripe((-6, y), (12, y * .9), 1.7, 0)
        for x in (-28, -18): cv.stripe((x, 26), (x + 5, 9), 3.0, 1); cv.stripe((x + 3, -26), (x + 7, -11), 2.8, -1)


def body(cv, seed):
    """Back, haunch and tail: pink fur from the collar to the butt pad."""
    top = [(-470, 92), (-420, 92), (-330, 92), (-250, 94), (-160, 100), (-60, 112), (20, 114), (78, 114)]; bot = [(84, 2), (20, 6), (-50, 6), (-110, 14), (-180, 10), (-260, -6), (-330, -22), (-372, -42), (-384, -70), (-360, -100), (-470, -100)]
    M = cv.shape(shaggy(top + bot, tuft=6, pitch=9, lean=-.5, seed=seed, where=lambda u, v, a, b: 1.0 if -340 < u < 60 and v < 40 else 0), PINK, 2.0, smooth=False)
    with cv.inside(M):
        cv.screen(M, lambda u, v: np.clip((np.interp(u, [-460, -340, -200, -60, 100], [-30, 12, 34, 42, 42]) - v) / 42 + .18, 0, .9), PINK_D); z = -350; k = 0; rng = np.random.default_rng(seed)
        while z < 60:                                                        # tiger stripes over the back, shorter ones up from the belly
            t = np.interp(z, [-350, -150, -60, 60], [76, 84, 100, 104]); L = (46 if k % 2 == 0 else 32) * np.interp(z, [-350, -200, -60], [.8, .85, 1.25]); w = 5.6 if k % 2 == 0 else 4.2; cv.brush([(z + 12, t + 14), (z + 5, t - L * .35), (z - 7 + rng.normal(0, 3), t - L)], [w * .9, w, w * .5], taper=(0, .7), wob=.25, tip=.02)
            if k % 2: b = np.interp(z, [-350, -180, -60, 60], [-26, 6, 10, 4]); cv.brush([(z + 9, b - 4), (z + 5, b + 12), (z - 4, b + 26)], 3.4, taper=(0, .8), wob=.25, tip=.02)
            z += 21 + 5 * rng.random(); k += 1
    # haunch with a clawed hind foot along the foot of the butt
    H = cv.shape([(-466, 50), (-430, 66), (-396, 54), (-376, 20), (-378, -14), (-392, -44), (-420, -62), (-470, -66)], PINK, 2.4, tone=PINK_D, R=34, depth=.6, rim=MINT, feather=13)
    with cv.inside(H):
        for i, (a, b, w) in enumerate((((-470, 40), (-430, 28), 5.5), ((-470, 20), (-418, 10), 6), ((-470, 0), (-414, -8), 6), ((-470, -22), (-420, -28), 5.5), ((-470, -44), (-432, -46), 4.5))): cv.stripe(a, b, w, 5)
    cv.shape([(-474, -44), (-446, -40), (-424, -46), (-410, -60), (-414, -80), (-440, -92), (-474, -96)], PINK, 2.2, tone=PINK_D, R=16)
    for y, x in ((-47, -412), (-60, -404), (-73, -408)): cv.claw((x, y), (x + 23, y - 6), 9, 3, line=1.4, tone='#e2a56a'); cv.shape(ellipse((x - 5, y), 9.5, 7.2, -10), PINK, 1.7, tone=PINK_D, hi=PINK_L, R=7, smooth=False)
    # tail down the lower strut
    p = path([(-392, -74), (-352, -96), (-300, -110), (-230, -119), (-160, -128), (-100, -135), (-40, -138)]); T = cv.shape(shaggy(ribbon(p, [34, 34, 34, 34, 34, 34, 30]), 5, 8, -.4, seed + 1), PINK, 2.0, tone=PINK_D, R=16, smooth=False)
    with cv.inside(T):
        for i in range(12): z = -350 + i * 21; y = np.interp(z, p[:, 0], p[:, 1]); cv.brush([(z + 9, y + 36), (z - 2, y), (z + 8, y - 36)], [4.2, 5.6, 4.2], taper=(0, 0), wob=.3)
        cv.put(cv.rect(-110, -30, -160, -110), MINT); cv.screen(cv.rect(-112, -30, -160, -110), .4, MINT_D)


def collar(cv, z, y0=2, y1=112):
    p = path([(z + 10, y0 - 6), (z - 4, (y0 + y1) / 2), (z + 6, y1 + 6)]); cv.shape(ribbon(p, 9.5), '#17111f', 1.8, rim=MINT, R=8, smooth=False)
    for i in np.arange(.12, .95, .155): q = p[int(i * (len(p) - 1))]; cv.shape(ellipse(q, 6.0), '#8d86a0', 1.0, smooth=False); cv.claw(q + (5, 0), q + (-19, 3), 10.5, 0, tone='#8a7d9a', line=1.3)


def night(cv, seed):
    """Behind the arm a violet night; behind the head a mint burst, so the pink face stands on a light ground."""
    R = cv.rect(60, 490, 0, 124); cv.screen(R, lambda u, v: np.clip((u - 230) / 420 + (60 - v) / 260, 0, .6) * np.ones_like(v + u), PINK_D, 3.2)
    cv.speed(215, 440, 70, 118, 6, 2.0, MINT, seed=seed, taper=(.75, .1)); cv.speed(215, 440, 14, 26, 2, 1.7, MINT, seed=seed + 5, taper=(.75, .1))
    B = cv.shape(star((150, 54), 98, 132, 19, 5, 8, .25, .95), MINT, 2.2, smooth=False); cv.screen(B, lambda u, v: np.clip((np.hypot(u - 146, v - 52) - 58) / 46, 0, .8), MINT_D, 2.8)
    with cv.inside(B): cv.rays((146, 52), 60, 130, 26, 1.7, seed=seed + 2)


def arm(cv, seed, c=(352, 48)):
    p = path([(176, 2), (215, 11), (258, 27), (300, 41), (c[0] - 20, c[1])]); A = cv.shape(shaggy(ribbon(p, [26, 26, 24, 22, 21]), 5.5, 10, .5, seed), PINK, 2.2, tone=PINK_D, R=24, depth=.6, smooth=False, feather=8, drop=(MINT_D, 3, -4))
    with cv.inside(A):
        for i in range(4): z = 218 + i * 26; y = np.interp(z, p[:, 0], p[:, 1]); cv.brush([(z + 6, y + 32), (z + 1, y + 15), (z - 1, y + 1)], [5.2, 4.8, 3], taper=(0, .7), wob=.25, tip=.02); cv.brush([(z + 20, y - 34), (z + 13, y - 20), (z + 11, y - 9)], 3.6, taper=(0, .7), wob=.25, tip=.02)
    paw(cv, c, 1.0, 3)


def dinner(cv):
    """Magazine: a picked fish, nose down, on mint."""
    M = cv.rect(-90, 20, -275, -148); cv.put(M, MINT); cv.screen(M, lambda u, v: np.clip((-u - 20) / 60, 0, .6) + 0 * v, MINT_D)
    ax = lambda t: np.array([-22 - 24 * t, -158 - 84 * t])                                               # noqa: E731
    for i, t in enumerate(np.linspace(.17, .66, 7)):
        q = ax(t); w = 13.5 - 1.2 * i
        for s in (1, -1): cv.brush([q, q + (s * w * .6, 1.5 - s * 1.5), q + (s * w, 7 - s * 3)], [2.9, 2.5, 2.0], taper=(0, .3)); cv.brush([q, q + (s * w * .6, 1.5 - s * 1.5), q + (s * w, 7 - s * 3)], [1.6, 1.4, 1.0], BONE, taper=(0, .4))
    cv.brush([ax(.06), ax(.75)], 2.9, taper=(0, 0)); cv.brush([ax(.05), ax(.76)], 1.5, BONE, taper=(0, 0))
    cv.shape([tuple(ax(.07)) + (1,), (-36, -148, 1), (-22, -153), (-6, -146, 1)], BONE, 1.4, tone=BONE_D); cv.shape([tuple(ax(.70) + (12, 3)) + (1,), tuple(ax(.70) + (-12, -3)) + (1,), tuple(ax(.88) + (-10, -1)), tuple(ax(1.02)) + (1,), tuple(ax(.88) + (11, 3))], BONE, 1.7, tone=BONE_D, R=9)
    q = ax(.83); cv.put(cv.mask(ellipse(q + (3, 1), 4.0))); cv.put(cv.mask(ellipse(q + (3, 1), 1.5)), PINK); cv.put(cv.rect(-90, 20, -290, -252), PINK); cv.brush([(-80, -249), (0, -256)], 1.4, taper=(0, 0))


def scene(cv, seed):
    night(cv, seed); body(cv, 3); arm(cv, seed); dinner(cv); collar(cv, 70); head(cv, (148, 56.5), .87, -3)


def right(cv): scene(cv, 3)


def left(cv): scene(cv, 8)

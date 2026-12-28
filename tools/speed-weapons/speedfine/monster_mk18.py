"""ROADKILL (mk18): a run-over hound that got up again and is after the car. Jaws along the handguard with the tongue whipping out into
the headlights, neck and ruff on the receiver, one tire track over the whole back, ribs, a bare tail bone. Orange, ink, bone, headlight yellow."""
import numpy as np
from .monster_kit import path, shaggy, ellipse, horn, ribbon, star
from .monster_paint import rule

ID, LABEL = 'roadkill', 'ROADKILL'
INK, GROUND = '#0c0910', '#221a2b'
ORA, ORA_D, ORA_L, YEL, YEL_D, RED, GUM, BONE, BONE_D = '#ff5f0f', '#b3230a', '#ffc27a', '#ffd21f', '#ff8a12', '#f0204a', '#4d0716', '#fff0d2', '#dc8f55'

QUIET = [rule('black', y=(80.5, 100), x=(0, 15)), rule('dark', z=(556, 800)), rule('black', z=(480, 552), y=(-20, 11)), rule('rubber', z=(-420, -371.5)), rule('dark', z=(-120, -61), x=(0, 25), y=(18, 80)),
         rule('grip', z=(-105, 12), y=(-160, -19)), rule('black', z=(12, 114), y=(-80, -19.5)), rule(YEL, z=(52, 78), y=(-60, -19), x=(0, 6)), rule('black', z=(105, 230), y=(-72, -57)), rule('dark', z=(104, 199), y=(37, 64), x=('s', 15, 40)),
         rule('art', slot=6), rule(YEL, slot=7), rule('bright', slot=7, x=('s', -10, 60)), rule(BONE, z=(-360, -140), y=(70.1, 90), x=(0, 9)), rule('bright', z=(-276, -254), y=(-60, -10), x=(19.4, 60))]
WEAR = [((0, 50, -372), 60, .8), ((0, -90, -365), 40, 1.0), ((0, -210, 190), 50, .9), ((0, 12, 540), 50, .8), ((0, 66, -128), 30, .8)]


def glare(cv, seed):
    """Headlights ahead of the hound."""
    R = cv.rect(380, 600, -30, 124); cv.put(R, YEL); cv.screen(R, lambda u, v: np.clip((520 - u) / 150, 0, .75) + 0 * v, YEL_D, 3.0)
    with cv.inside(R): cv.rays((585, 40), 26, 190, 40, 2.3, seed=seed, jitter=.6)


def body(cv, seed):
    M = cv.shape(shaggy([(-420, 104), (-300, 104), (-150, 110), (0, 118), (150, 118), (250, 110), (240, 0), (214, -4), (170, -8), (130, -18), (108, -26), (40, -30), (-40, -26), (-90, -6), (-120, 14), (-170, 18), (-230, 4), (-300, 6), (-344, 8), (-346, -30), (-340, -60), (-350, -110), (-420, -110)], 6, 9, -.5, seed, where=lambda u, v, a, b: 1.0 if -160 < u < 200 and v < 20 else 0), ORA, 2.0, smooth=False)
    with cv.inside(M):
        cv.screen(M, lambda u, v: np.clip((np.interp(u, [-380, -200, -100, 60, 200], [20, 34, 36, 14, -6]) - v) / 46 + .12, 0, .9), ORA_D)
        # the car went over it lengthwise
        T = cv.rect(-420, 190, 25.5, 71.5); cv.screen(T, .36, ORA_D, 2.4); cv.tread([(-420, 48.5), (-200, 48.5), (0, 48.5), (190, 48.5)], 45, None, 12.5, seed=seed)
        for y in (24, 73):                                                    # flattened fur along both edges of the track
            for z in np.arange(-370, 190, 9.5): r = cv.rng.normal(0, 1.4); s = 1 if y > 50 else -1; cv.brush([(z + 7, y), (z + 1, y + s * (3 + r)), (z - 6, y + s * (7 + r))], 1.5, taper=(0, .8), tip=.02)
    return M


def ribs(cv):
    """The lower receiver: a hole in the flank."""
    h = path([(-62, 14, 1), (-48, 21), (-30, 17, 1), (-18, 23), (6, 19, 1), (30, 23), (52, 18, 1), (76, 22), (104, 17, 1), (98, 4), (108, -8, 1), (84, -14), (60, -11, 1), (36, -16), (10, -13, 1), (-14, -17), (-36, -10, 1), (-48, -4), (-54, 4, 1)], True)
    H = cv.shape(h, GUM, 2.0, tone=INK, depth=.5, R=14, smooth=False)
    with cv.inside(H):
        for i, z in enumerate(np.arange(-34, 104, 23.0)): cv.rib([(z + 10, 30), (z + 3, 14), (z - 1, 0), (z + 5, -20)], 5.0, BONE, BONE_D)


def tail(cv):
    """The lower strut of the stock: nothing left but bone."""
    R = cv.mask(np.array([(-168, 26), (-340, -58), (-344, -120), (-300, -100), (-130, 0)], float), world=True); cv.put(R, '#7a1509'); cv.screen(R, .35, INK, 2.8); cv.vertebrae([(-170, 14), (-230, -15), (-290, -47), (-346, -77)], [16, 16, 15, 14], 7, BONE, BONE_D)


def road(cv):
    """Magazine: the road it was found on."""
    M = cv.rect(90, 270, -240, -64); cv.put(M, '#2a2433'); rng = np.random.default_rng(5); cv.screen(M, lambda u, v: np.clip((160 - u) / 90, 0, .7) + 0 * v, INK, 2.6)
    ax = lambda t, o=0: (173 + 32 * max(t, 0) ** 1.6 + o, -60 - 150 * t)                                      # noqa: E731
    with cv.inside(M):
        cv.tread([ax(t, -31) for t in np.linspace(-.1, 1.1, 6)], 30, INK, 10, seed=4); cv.tread([ax(t, 33) for t in np.linspace(-.1, 1.1, 6)], 30, INK, 10, seed=6)
        for _ in range(26): q = (rng.uniform(110, 250), rng.uniform(-205, -66)); cv.put(cv.mask(ellipse(q, rng.uniform(.6, 1.3))), '#8d8299')
    with cv.inside(M):
        for o in (-6.5, 6.5): cv.brush([ax(t, o) for t in np.linspace(-.1, 1.05, 6)], 3.6, YEL, taper=(0, 0), wob=.05)
    cv.put(cv.rect(80, 270, -240, -201), ORA); cv.brush([(100, -200), (260, -200)], 1.3, taper=(0, 0))


def leg(cv, seed):
    """Foreleg over the magazine well, reaching for the road."""
    R = cv.rect(104, 236, -72, 6); cv.put(R, GROUND); cv.speed(120, 240, -58, -8, 6, 1.5, YEL_D, seed=seed, taper=(.7, .1))
    cv.shape(shaggy(ribbon(path([(96, 6), (116, -10), (136, -26), (156, -34)]), [26, 18, 13, 13]), 6, 9, .5, seed), ORA, 2.2, tone=ORA_D, R=20, smooth=False, feather=7); cv.paw((166, -35), .74, 3, ORA, ORA_D, ORA_L, BONE, BONE_D, claws=.72, line=2.5)


def head(cv, seed=2):
    lip = [(232, 28, 1), (250, 39), (276, 36), (304, 43), (334, 40), (366, 47), (400, 44), (430, 51), (452, 50, 1)]; jaw = [(420, 32), (396, 28), (356, 25), (312, 23), (270, 20), (238, 16, 1)]
    # mouth, tongue
    cv.put(cv.mask(path([(222, 24)] + [p[:2] for p in lip] + [(446, 40)] + jaw, True)), GUM)
    T = path([(258, 25), (320, 33), (390, 37), (438, 34), (476, 20), (508, 18), (532, 34), (549, 58)]); TT = cv.shape(ribbon(T, [13, 11, 10, 11, 13, 12, 9, 4]), RED, 2.2, tone='#8c0c2c', R=11, smooth=False, hi='#ff9aa8', depth=.55); cv.brush(T[60:-40], 1.5, taper=(.2, .5))
    for q, r in (((506, 45), 4.2), ((484, 42), 2.8), ((541, 24), 3.4), ((522, 7), 3.0)): cv.shape(ellipse(q, r, r * .8, 25), '#fff7e6', 1.2, R=3, smooth=False)
    # lower jaw
    J = cv.shape([(216, 12, 1)] + jaw[::-1] + [(434, 32), (444, 24), (440, 8), (404, -6), (340, -14), (280, -22), (230, -26), (200, -12)], ORA, 2.3, tone=ORA_D, R=16, depth=.6, feather=6); cv.brush([(424, 27), (398, 23), (356, 20), (300, 18), (262, 15)], 1.2, taper=(.2, .5))
    for z, y, L, w in ((284, 21, 8, 9), (302, 22, 11, 11), (322, 24, 13, 12), (343, 25, 13, 12), (364, 26, 11, 10), (383, 27, 9, 9), (434, 31, 8, 6), (427, 31, 8, 6)): cv.tooth((z, y - 3), (z - 2, y + L), w, line=1.2, tone=BONE_D)
    cv.tooth((409, 24), (416, 53), 13, -2.5, line=1.5, tone=BONE_D)
    # skull, neck and ruff
    fur = lambda u, v, a, b: 1.0 if u < 212 else 0                                                   # noqa: E731
    out = np.vstack([path([p for p in lip]), path([(452, 50), (460, 60), (456, 74), (440, 83), (410, 80), (372, 73), (336, 71), (308, 77), (284, 90), (240, 106), (180, 112), (130, 106), (112, 84), (104, 60), (108, 36), (112, 18), (124, 2), (146, -8), (172, -9), (196, -10), (214, -6), (224, 8), (232, 28)])])
    M = cv.shape(shaggy([tuple(p) for p in out[::6]], 15, 12, .4, seed, where=fur), ORA, 2.6, tone=ORA_D, R=24, depth=.55, smooth=False, feather=8)
    with cv.inside(M):
        cv.fur(cv.mask(path([(118, 60), (150, 34), (212, 34), (232, 60), (222, 70), (150, 66)], True)), lambda u, v: 176 + (v - 40) * .5, 11, 1.0, 9, ORA_D, seed=seed); cv.fur(cv.mask(path([(116, 30), (200, 34), (196, 10), (130, 4)], True)), lambda u, v: 186 + (30 - v) * 1.4, 11, 1.0, 9, ORA_D, seed=seed + 1)
        for a, b, w, k in (((106, 32), (158, 28), 4.6, 3), ((112, 10), (164, 13), 4.6, -3), ((102, 58), (150, 48), 4.4, 3), ((160, 35), (206, 36), 3.4, 2), ((166, 4), (202, 10), 3.2, -2), ((204, 58), (226, 52), 2.8, 1)): cv.stripe(a, b, w, k)
        # snarl
        for z, h, w in ((300, 24, 2.6), (314, 20, 2.4), (328, 16, 2.2), (344, 13, 2.0), (361, 12, 1.8)): cv.brush([(z - 6, 50 + (z - 300) * .06), (z + 5, 57), (z + 4, 50 + h + 2)], w, taper=(.5, .4), tip=.02)
        cv.brush([(246, 44), (274, 43), (304, 50), (334, 47), (366, 54), (400, 51), (428, 57)], 1.3, taper=(.3, .4))
        for z, y in ((394, 58), (406, 64), (409, 56), (421, 61), (384, 64)): cv.put(cv.mask(ellipse((z, y), 1.5)))
    # nose
    cv.shape([(432, 72), (442, 81), (459, 79), (468, 67), (462, 56), (449, 53), (438, 60)], '#241a2c', 2.0, R=9, hi='#b7a9c9'); cv.stripe((451, 59), (463, 62), 2.0, 2)
    # upper teeth
    for z, y, L, w in ((262, 38, 9, 9), (280, 37, 12, 11), (300, 42, 16, 13), (323, 42, 18, 14), (347, 43, 17, 13), (369, 47, 14, 11), (388, 46, 12, 10), (447, 51, 10, 7), (438, 52, 10, 7)): cv.tooth((z, y + 2), (z + 2, y - L), w, line=1.2, tone=BONE_D)
    cv.tooth((424, 52), (418, 18), 15, 3, line=1.6, tone=BONE_D)
    # torn cheek: molars and jawbone in the open
    c = path([(196, 8, 1), (204, 22), (214, 32, 1), (222, 30), (236, 37, 1), (246, 26), (262, 20, 1), (248, 10), (240, 0, 1), (226, 4), (210, -4, 1), (206, 4)], True); H = cv.shape(c, GUM, 2.0, smooth=False)
    with cv.inside(H):
        cv.shape([(192, 14), (214, 24), (240, 34), (262, 36), (262, 44), (200, 44)], BONE, 1.4, tone=BONE_D, R=8); cv.shape([(196, 2), (220, 6), (262, 12), (262, -12), (200, -12)], BONE, 1.4, tone=BONE_D, R=8)
        for z, y in ((216, 25), (227, 29), (239, 32)): cv.tooth((z, y + 2), (z + 1, y - 11), 11, line=1.1, tone=BONE_D)
        for z, y in ((221, 5), (233, 8), (245, 10)): cv.tooth((z, y - 2), (z - 1, y + 10), 10, line=1.1, tone=BONE_D)
    cv.stitches([(198, 12), (184, 4), (172, -8)], 7, 9, 1.2, BONE)
    # ear, laid back and bitten
    E = cv.shape([(216, 78, 1), (190, 90), (152, 93), (118, 87), (80, 74, 1), (102, 72), (112, 66, 1), (122, 71), (130, 63, 1), (170, 63.5), (208, 65, 1)], ORA, 2.3, tone=ORA_D, R=12, feather=6); cv.shape([(202, 74, 1), (180, 82), (152, 83), (118, 77, 1), (146, 71), (176, 69)], GUM, 1.3)
    # eye: a headlight under a heavy brow
    with cv.at((258, 55.5), 1.06):
        e = path([(-23, -7, 1), (-15, 7), (0, 13), (24, 8, 1), (18, -4), (0, -11)], True); cv.brush(np.vstack([e, e[:2]]), 2.6, taper=(0, 0), smooth=False); Q = cv.put(cv.mask(e), YEL)
        with cv.inside(Q): cv.screen(Q, lambda u, v: np.clip((v - 55) / 14, 0, .8) + 0 * u, YEL_D, 2.0); cv.put(cv.mask(ellipse((4, 0), 6.4))); cv.put(cv.mask(ellipse((4, 0), 4.5)), RED); cv.put(cv.mask(ellipse((4, 0), 2.0))); cv.put(cv.mask(ellipse((-1, 4.5), 2.6)), '#ffffff')
        cv.brush([(-32, -10), (-23, 10), (0, 19), (33, 12)], [2.4, 5.0, 6.0, 2.6], taper=(.2, .35)); cv.brush([(-18, -14), (0, -17), (18, -12)], 1.5); cv.brush([(-24, 24), (0, 30), (28, 23)], 1.6)


def scene(cv, seed): glare(cv, seed); body(cv, seed); leg(cv, seed); road(cv); ribs(cv); tail(cv); head(cv)


def right(cv): scene(cv, 3)


def left(cv): scene(cv, 7)

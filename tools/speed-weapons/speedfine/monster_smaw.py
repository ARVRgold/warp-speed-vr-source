"""KRAKEN (smaw): the launcher is the beast. The open jaws at the muzzle are its beak, a lamp of an eye sits on each side, and its arms
stream back over the tube: one is crushing a galleon (left side: it has a diver by the hose), the last one still holds the captain's hat.
Sea green, hot orange, ink water and bone."""
import numpy as np
from .monster_kit import path, ellipse, horn, ribbon, star, resample, normals
from .monster_paint import rule
from .monster_shared_B import ramp, glow, lid, dot, rivets

ID, LABEL = 'kraken', 'KRAKEN'
INK, GROUND = '#04111a', '#0a4a63'
SEA, SEA_D, SEA_L, DEEP, ORA, ORA_D, ORA_L, BONE, BONE_D, YEL, RED, WOOD, WOOD_D = '#12c79a', '#04706e', '#a5ffd6', '#062a42', '#ff6a1f', '#b52a12', '#ffc28a', '#fff0d2', '#c9956a', '#ffd52e', '#ff3b3b', '#b5652a', '#5e2a14'
TEETH, GUMS, THROAT, CHAIN = list(range(13, 28)), [9, 10], [11, 12], list(range(28, 80))

QUIET = [rule(ORA, z=(-60, -26), face='back'), rule('black', y=(102.5, 200), z=(298, 408), x=('s', -60, -4)), rule('black', z=(316, 352), y=(96, 104), x=('s', -40, -4)), rule('grip', z=(505, 556), y=(-140, -37.5)), rule('black', z=(552, 606), y=(-80, -37.5)), rule(ORA, z=(566, 584), y=(-62, -40), x=(0, 5)),
         rule('dark', z=(610, 650), x=('s', 60, 90), y=(8, 32)), rule('#ffe9bd', isl=TEETH), rule('#c21a3c', isl=GUMS), rule('#3a0626', isl=THROAT), rule('brass', isl=CHAIN)]
WEAR = [((0, 45, -30), 80, .9), ((60, 20, 480), 60, .5), ((0, -40, 290), 50, .8), ((0, -126, 530), 40, 1.0)]


def sea(cv, seed):
    A = cv.rect(-80, 700, -90, 210); cv.screen(A, lambda u, v: np.clip(.10 + np.abs(v - 60) / 120, 0, .85) + 0 * u, DEEP, 3.0); rng = np.random.default_rng(seed)
    for k, y in enumerate((8, 34, 62, 92, 116)): cv.brush([(z, y + 5 * np.sin(z / 46.0 + k * 1.7)) for z in np.arange(-60, 700, 24)], [1.6, 2.6, 1.6], DEEP, taper=(0, 0))
    for _ in range(34): q = (rng.uniform(-30, 670), rng.uniform(-10, 125)); r = rng.uniform(1.8, 5.5); cv.shape(ellipse(q, r), '#1f8fa6', 1.1, R=r, hi='#ffffff', smooth=False)
    # brass bands: the rear bell, the collar, the neck
    for z0, z1 in ((-60, -27), (39.5, 61), (329.5, 353), (667.5, 693)): R = cv.rect(z0, z1, -90, 210); cv.put(R, ORA); cv.screen(R, lambda u, v: np.clip((60 - v) / 100 + .1, 0, .8) + 0 * u, ORA_D, 2.6); [cv.brush([(z, -80), (z, 200)], 1.8, taper=(0, 0), smooth=False) for z in (z0, z1)]
    for z in (50, 341, 680): rivets(cv, [(z, y) for y in np.arange(-34, 140, 17)], 3.0, YEL, ORA_D, 1.2)


def arm(cv, pts, w, seed, side=1, fill=SEA, tone=SEA_D, spot=True, suck=True):
    """One arm: a fat band with a seam of suckers along one edge, spots on its back and an inked underside."""
    p = resample(path(pts), 1.0); n = len(p); ww = np.interp(np.linspace(0, 1, n), np.linspace(0, 1, np.size(w)), np.ravel(w)); nn = normals(p) * side; M = cv.shape(ribbon(p, ww), fill, 2.5, tone=tone, R=float(np.max(ww)) * .9, depth=.55, smooth=False, drop=(INK, 2, -6), rim=SEA_L if fill == SEA else None, rimw=2.0)
    with cv.inside(M):
        if suck:
            m = p + nn * (ww * .52)[:, None]; B = cv.put(cv.mask(ribbon(m, ww * .62)), ORA_L); cv.screen(B, .3, ORA, 2.4); cv.brush(p - nn * (ww * .10)[:, None], np.maximum(.7, ww[::max(1, n // 12)] * .075), taper=(0, .3), smooth=False); s = 5.0
            while s < n - 3:
                i = int(s); r = ww[i] * .40
                if r < 1.0: break
                q = p[i] + nn[i] * ww[i] * .50; cv.shape(ellipse(q, r), ORA, max(.8, r * .20), tone=ORA_D, R=r, smooth=False); dot(cv, q, r * .42); dot(cv, q + (-r * .45, r * .5), r * .16, color='#ffffff'); s += max(3.4, r * 2.35)
        if spot:
            rng = np.random.default_rng(seed); s = 10.0
            while s < n * .9: i = int(s); r = ww[i] * rng.uniform(.10, .24); q = p[i] - nn[i] * ww[i] * rng.uniform(.38, .75); cv.put(cv.mask(ellipse(q, r * 1.3, r)), SEA_D if fill == SEA else INK); s += ww[i] * rng.uniform(.5, 1.0) + 2
    return p, ww


def galleon(cv, c, s, deg):
    with cv.at(c, s, deg):
        for x, h, w in ((-26, 60, 24), (6, 72, 30), (36, 52, 22)):
            cv.shape(ribbon(path([(x, 8), (x, h + 8)]), 2.4), WOOD, 1.6, tone=WOOD_D, R=2, smooth=False)
            for y0, y1, k in ((14, 38, 1.0), (40, h, .78)): S = cv.shape([(x - w * .5 * k, y0, 1), (x - w * .36 * k, (y0 + y1) / 2), (x - w * .5 * k, y1, 1), (x, y1 + 2), (x + w * .5 * k, y1, 1), (x + w * .72 * k, (y0 + y1) / 2), (x + w * .5 * k, y0, 1), (x, y0 + 3)], BONE, 1.9, tone=BONE_D, R=8)
            cv.shape([(x, h + 6, 1), (x + 15, h + 11), (x + 24, h + 7, 1), (x + 14, h + 3), (x, h + 13, 1)], RED, 1.4)
        for q in ((0, 58), (12, 60)): dot(cv, q, 2.6, 3.4)                          # the sail's worried face
        dot(cv, (6, 49), 2.2, 3.2); H = cv.shape([(-52, 24, 1), (-46, 9), (0, 5), (40, 8), (58, 20, 1), (50, -6), (30, -17), (-28, -17), (-46, -6)], WOOD, 2.6, tone=WOOD_D, R=13, feather=5)
        with cv.inside(H): cv.brush([(-50, 6), (0, -1), (54, 5)], 1.5, YEL, taper=(0, 0)); cv.brush([(-46, -8), (0, -12), (50, -8)], 1.2, taper=(0, 0)); [cv.shape(ellipse((x, -6), 3.0), INK, 1.4, smooth=False) for x in (-30, -14, 2, 18, 34)]
        cv.shape(ribbon(path([(52, 16), (78, 30)]), [2.4, 1.2]), WOOD, 1.4, tone=WOOD_D, R=2, smooth=False); cv.brush([(-8, 5), (-3, -4), (-9, -10), (-4, -18)], 2.2, taper=(.1, .4))


def diver(cv, c, s, deg):
    with cv.at(c, s, deg):
        cv.brush([(0, 34), (-16, 54), (-52, 60), (-86, 82)], 5.0, taper=(0, 0)); cv.brush([(0, 34), (-16, 54), (-52, 60), (-86, 82)], 3.0, RED, taper=(0, 0))
        for sg in (-1, 1): cv.shape(ribbon(path([(sg * 18, -26), (sg * 38, -20), (sg * 47, 2 + sg * 4)]), [9, 8, 7]), YEL, 2.0, tone=ORA, R=8, smooth=False); cv.shape(ellipse((sg * 48, 8 + sg * 4), 8.5, 7), BONE, 1.8, tone=BONE_D, R=6, smooth=False)
        cv.shape([(-24, -20), (0, -14), (24, -20), (28, -56), (-28, -56)], YEL, 2.4, tone=ORA, R=14); cv.shape(ellipse((0, -18), 27, 9), ORA, 2.0, tone=ORA_D, R=8, smooth=False); rivets(cv, [(-17, -19), (-6, -22), (6, -22), (17, -19)], 2.0, YEL, ORA_D, .9)
        cv.shape(ellipse((0, 8), 30, 29), ORA, 2.6, tone=ORA_D, R=24, hi='#ffffff', smooth=False)
        for sg in (-1, 1): cv.shape(ellipse((sg * 29, 9), 6, 10), YEL, 1.7, tone=ORA_D, R=5, smooth=False)
        W = cv.shape(ellipse((0, 7), 20), INK, 2.4, rim=YEL, rimw=4, R=14, smooth=False); W = cv.shape(ellipse((0, 7), 16), BONE, 1.6, tone=BONE_D, R=12, smooth=False)
        with cv.inside(W): [(cv.shape(ellipse((x, 11), 5.4, 6.4), '#ffffff', 1.3, smooth=False), dot(cv, (x + 1.8, 12.5), 2.0)) for x in (-6, 6.4)]; cv.shape(ellipse((0, -2), 4.4, 5.4), '#5a0f1c', 1.2, smooth=False); cv.brush([(-13, 21), (-3, 18.5)], 1.4); cv.brush([(13, 21), (3, 18.5)], 1.4)
        for q, r in (((18, 46), 4), ((26, 58), 6), ((16, 70), 3)): cv.shape(ellipse(q, r), '#bff4ff', 1.3, R=r, hi='#ffffff', smooth=False)


def hat(cv, c, s, deg):
    with cv.at(c, s, deg): cv.shape([(-34, -3, 1), (-24, 16), (-6, 22), (0, 28, 1), (8, 22), (26, 15), (34, -3, 1), (14, 3), (0, 1), (-14, 3)], RED, 2.4, tone='#8f1030', R=12, rim=YEL, rimw=2.6); cv.brush([(-32, -2), (-14, 5), (0, 3), (14, 5), (32, -2)], 1.8, YEL, taper=(.05, .05)); cv.shape(ellipse((0, 13), 5.2, 4.8), BONE, 1.2, smooth=False); [dot(cv, (x, 13.4), 1.3) for x in (-2, 2)]


def head(cv, seed):
    H = cv.rect(690, 900, -120, 230); cv.put(H, SEA); cv.screen(H, lambda u, v: np.clip((62 - v) / 90 + .12 - (u - 700) / 900, 0, .85), SEA_D, 3.0); rng = np.random.default_rng(seed)
    with cv.inside(H):
        for _ in range(46):                                                   # mottled skin
            q = np.array([rng.uniform(696, 860), rng.uniform(-60, 175)])
            if np.hypot(q[0] - 772, (q[1] - 78) * 1.05) < 44: continue
            r = rng.uniform(3, 8.5); cv.shape(ellipse(q, r * 1.25, r, 25), SEA_D, 1.0, rim=SEA_L if q[1] > 60 else None, rimw=1.2, R=r, smooth=False)
        pass
    for k, y in enumerate(np.arange(-78, 175, 19)):                             # the mantle's frilled edge over the collar
        cv.shape([(700, y - 9.5, 1), (686, y - 9), (678, y), (686, y + 9), (700, y + 9.5, 1)], SEA, 2.2, tone=SEA_D, R=9)
    cv.put(cv.rect(697, 706, -100, 200), SEA); cv.screen(cv.rect(693, 706, -100, 200), .3, SEA_D, 3.0)
    with cv.inside(H):
        for a, b, k in (((700, 20), (760, 2), 5), ((704, 2), (752, -14), 4), ((716, -16), (764, -28), 3)): cv.stripe(a, b, 3.6, k)
        # lips drawn back from the beak
        L = path([(846, 134), (826, 100), (806, 62), (800, 46), (808, 24), (828, -10), (842, -34)]); [cv.stripe((x - 26, y), (x - 9, y + d), 2.4, 1) for x, y, d in ((826, 100, 3), (812, 80, 2), (800, 46, 0), (806, 26, -2), (820, 4, -3))]
        # the eye
        c = np.array([771, 79.0]); cv.shape(ellipse(c, 43, 38, 12), SEA_D, 2.8, tone=DEEP, R=16, smooth=False)
        E = cv.shape(ellipse(c, 33, 30, 10), YEL, 3.0, tone=ORA, R=22, depth=.62, smooth=False)
        with cv.inside(E): cv.rays(c, 13, 34, 26, 2.4, ORA, seed=seed); cv.shape([(c[0] - 27, c[1] + 1, 1), (c[0] - 13, c[1] + 8), (c[0], c[1] + 5), (c[0] + 13, c[1] + 9), (c[0] + 27, c[1] + 3, 1), (c[0] + 13, c[1] - 7), (c[0], c[1] - 4), (c[0] - 13, c[1] - 8)], INK, 1.0); dot(cv, c + (-12, 15), 7, 5, 25, '#ffffff'); dot(cv, c + (14, -13), 3, color='#fff3a6')
        cv.shape([(724, 92, 1), (738, 112), (764, 124), (796, 116), (818, 92, 1), (796, 101), (768, 101), (744, 97)], SEA, 2.8, tone=SEA_D, R=11, hi=SEA_L, feather=5); cv.brush([(738, 50), (764, 38), (796, 44)], 2.4); cv.brush([(744, 42), (766, 31), (788, 34)], 1.6)
        for q, r in (((742, 106), 3.4), ((758, 113), 4.2), ((777, 114), 4), ((794, 108), 3.2)): cv.shape(ellipse(q, r), ORA, 1.2, tone=ORA_D, R=r, hi='#ffffff', smooth=False)


def scene(cv, seed, what):
    sea(cv, seed)
    arm(cv, [(720, 104), (600, 116), (520, 96), (420, 112), (330, 118), (240, 100), (150, 116), (70, 104), (10, 118), (-40, 104)], [22, 19, 17, 16, 15, 13, 11, 9, 6, 1], seed + 2, 1)
    arm(cv, [(720, -4), (640, -12), (560, 0), (470, -16), (380, -8), (300, -18), (230, -4), (170, 4), (110, -12), (40, -4), (-10, -14)], [24, 21, 18, 17, 17, 16, 14, 11, 8, 5, 1], seed + 3, -1)
    # the great arm comes in from the head, goes under its prize, up behind it and once round in front
    main = lambda: arm(cv, [(730, 52), (660, 58), (600, 78), (530, 74), (470, 48), (400, 42), (345, 56), (300, 48), (256, 18), (206, 4), (150, 12), (118, 40), (128, 72), (160, 70), (196, 44), (238, 36), (270, 52), (262, 74), (244, 68)], [31, 28, 25, 23, 21, 19, 18, 17, 16, 15, 14, 13, 12, 11, 10, 8.5, 6.5, 4, 1], seed, 1)                                          # noqa: E731
    main()
    if what == 'ship': galleon(cv, (196, 38), .92, 7)
    else: diver(cv, (198, 66), .90, 8)
    with cv.inside(cv.mask(np.array([(141, 100), (150, 56), (186, 28), (238, 22), (284, 34), (282, 92), (250, 92), (240, 60), (200, 64), (170, 92)], float), world=True)): main()
    if what == 'ship': hat(cv, (6, 52), .74, 14)
    head(cv, seed)
    # box, front foot, rear pad
    for z0, z1, y0, y1 in ((464, 604, -60, -3.8), (234, 354, -60, -3.8)): R = cv.rect(z0, z1, y0, y1); cv.put(R, ORA); cv.screen(R, ramp(-5, .05, -42, .75, 'v'), ORA_D, 2.6)
    for z0, z1 in ((464, 604), (234, 354)): [(cv.shape(ellipse((z, -20), 8.5), ORA_L, 2.0, tone=ORA, R=7, smooth=False), dot(cv, (z, -20), 3.4)) for z in np.arange(z0 + 22, z1 - 8, 23.5)]


def right(cv): scene(cv, 3, 'ship')


def left(cv): scene(cv, 8, 'diver')

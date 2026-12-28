"""MOTHERSHIP (s85): a saucer over the pasture. It hangs in the stock with its big-brained pilot under glass and takes a cow in a lime beam
(on the left side: a camper van). Its crew stares out of the receiver's portholes, the milk is already on the magazine. Purple, lime, ink, bone and pink."""
import numpy as np
from .monster_kit import path, ellipse, horn, ribbon, star
from .monster_paint import rule
from .monster_shared_B import ramp, glow, lid, dot, rivets, puff

ID, LABEL = 'mothership', 'MOTHERSHIP'
INK, GROUND = '#0b0616', '#3d0f86'
PUR, PUR_D, PUR_L, NIGHT, LIM, LIM_D, LIM_L, BONE, BONE_D, PINK, PINK_D, STEEL, STEEL_D = '#8a1fe0', '#4a0c93', '#d79bff', '#1a0a3a', '#b4ff2b', '#3fa31a', '#edffb0', '#fff0d2', '#c9956a', '#ff5fa8', '#a81463', '#c7b9e6', '#5e3fa6'

QUIET = [rule('dark', z=(304, 900), y=(28, 80), x=(0, 18)), rule('dark', z=(306, 330), y=(33, 80)), rule('rubber', z=(-440, -411.5)), rule('black', z=(-30, 90), y=(-60, -9.5), x=(0, 9)), rule(LIM, z=(8, 22), y=(-40, -11), x=(0, 5)), rule('black', z=(60, 92), y=(62.5, 80), x=(0, 14)),
         rule('dark', z=(78, 290), y=(40, 57), x=('s', 4, 17.5)), rule('grip', z=(-190, -96), y=(-110, -72)), rule('#b7a2ea', slot=14), rule(LIM, slot=15), rule('dark', slot=13)]
WEAR = [((0, 40, -412), 50, .9), ((0, -120, -412), 50, 1.0), ((0, 14, 505), 50, .9), ((0, -60, -110), 40, .8), ((0, 40, -430), 40, .6)]


def night(cv, seed):
    A = cv.rect(-470, 560, -170, 110); cv.put(A, PUR); cv.screen(A, lambda u, v: np.clip((np.interp(u, [-430, -200, 0, 500], [-6, 6, 6, 14]) - v) / 80 + .22, 0, .85), PUR_D, 3.0); rng = np.random.default_rng(seed)
    for _ in range(90): q = (rng.uniform(-420, 520), rng.uniform(-60, 66)); r = rng.choice([1.6, 2.2, 4.2], p=[.5, .35, .15]); cv.put(cv.mask(star(q, r * .36, r * 1.5, 4, int(rng.integers(999)), 45 * rng.integers(2), .1)), BONE if rng.random() < .75 else LIM)


def comet(cv, seed):
    """Over the comb and the wrist, where the shooter looks: a pink comet and its tail."""
    p = path([(-10, 27), (-70, 32), (-140, 37), (-215, 48)]); T = cv.shape(ribbon(p, [9, 8, 5, .5]), PINK, 1.8, tone=PINK_D, R=8, smooth=False)
    with cv.inside(T): cv.brush(p + (0, 2.5), [3.4, 2.2, .6], '#ffd0e6', taper=(0, .4)); cv.brush(p - (0, 3.5), [1.2, 1.4, .5], taper=(0, .5))
    cv.shape(star((-6, 27), 9, 19, 9, seed, 0, .3), LIM, 2.0, tone=LIM_D, R=7, smooth=False); cv.shape(ellipse((-6, 27), 7), BONE, 1.5, tone=LIM, R=6, smooth=False)


def hills(cv, seed):
    """Pasture along the lower edge of the stock."""
    H = cv.shape([(-480, -62), (-420, -70), (-360, -82), (-300, -80), (-250, -68), (-205, -46), (-160, -36), (-120, -38), (-84, -58), (-60, -74), (-60, -170), (-480, -170)], NIGHT, 2.4, tone=INK, R=30, rim=LIM, rimw=2.4)
    with cv.inside(H):
        for z, y in ((-196, -58), (-170, -50), (-142, -47), (-114, -52)): cv.shape(horn((z, y - 10), (z + 2, y + 9), 11, 0, power=.5), '#2f1266', 1.4, rim=LIM, rimw=1.4, R=5, smooth=False)
        for z0, z1, y0, y1 in ((-424, -362, -76, -88), (-246, -206, -66, -54)):                    # picket fence
            f = lambda z, z0=z0, z1=z1, y0=y0, y1=y1: y0 + (y1 - y0) * (z - z0) / (z1 - z0)                       # noqa: E731
            cv.brush([(z0, f(z0) - 6), (z1, f(z1) - 6)], 2.6, taper=(0, 0), smooth=False); cv.brush([(z0, f(z0) - 6), (z1, f(z1) - 6)], 1.5, BONE_D, taper=(0, 0), smooth=False)
            for z in np.arange(z0 + 5, z1, 10.5): y = f(z); cv.shape([(z - 3.4, y - 16, 1), (z - 3.4, y + 3, 1), (z, y + 8, 1), (z + 3.4, y + 3, 1), (z + 3.4, y - 16, 1)], BONE, 1.1, tone=BONE_D, R=3)


def beam(cv, c, tilt, seed):
    x, y = c; B = cv.shape([(x - 27, y - 20, 1), (x + 27, y - 20, 1), (x + 72 + tilt, y - 124, 1), (x + 10 + tilt, y - 136), (x - 62 + tilt, y - 124, 1)], LIM, 0, smooth=True)
    with cv.inside(B):
        cv.screen(B, lambda u, v: np.clip(.05 + np.abs(u - x - tilt * (y - v) / 124) / (28 + (y - v) * .45) * .62, 0, .8), LIM_D, 2.8)
        for k in range(6): cv.brush(path([(x - 80, y - 34 - k * 17), (x, y - 41 - k * 17), (x + 90, y - 34 - k * 17)]), 1.7, LIM_L, taper=(.2, .2))
    cv.brush([(x - 27, y - 20), (x - 62 + tilt, y - 124)], 1.7, taper=(0, .1), smooth=False); cv.brush([(x + 27, y - 20), (x + 72 + tilt, y - 124)], 1.7, taper=(0, .1), smooth=False)


def pilot(cv, c, s, deg=0):
    """All brain and three eyes, very pleased with itself."""
    with cv.at(c, s, deg):
        G = cv.shape([(-47, -2, 1), (-46, 20), (-34, 42), (0, 54), (34, 42), (46, 20), (47, -2, 1)], '#5a19b8', 2.4, tone=NIGHT, R=26, rim=LIM_L, rimw=2.4)
        with cv.inside(G):
            for sg in (-1, 1): cv.shape([(sg * 15, -6), (sg * 30, -8), (sg * 33, 6), (sg * 20, 8)], LIM, 1.8, tone=LIM_D, R=8)
            B = cv.shape([(-25, 12), (-34, 24), (-27, 38), (-13, 46), (0, 44), (13, 46), (27, 38), (34, 24), (25, 12), (0, 16)], PINK, 2.2, tone=PINK_D, R=14)
            with cv.inside(B):
                cv.brush([(0, 48), (1, 36), (-1, 26), (0, 14)], 1.7, taper=(0, .1))
                for sg in (-1, 1): cv.brush([(sg * 31, 26), (sg * 22, 24), (sg * 20, 31), (sg * 12, 30), (sg * 9, 37)], 1.4, taper=(.1, .3)); cv.brush([(sg * 26, 38), (sg * 18, 39), (sg * 12, 44)], 1.3, taper=(.1, .4)); cv.brush([(sg * 28, 17), (sg * 15, 20), (sg * 6, 26)], 1.3, taper=(.1, .4))
            F = cv.shape([(-27, 17), (-13, 21), (0, 19), (13, 21), (27, 17), (25, 4), (13, -7), (0, -10), (-13, -7), (-25, 4)], LIM, 2.2, tone=LIM_D, R=13, hi=LIM_L)
            for x, y, a, b, d in ((-14.5, 9.5, 8.2, 6.2, -22), (14.5, 9.5, 8.2, 6.2, 22), (0, 13.6, 5.2, 4.3, 0)): cv.shape(ellipse((x, y), a, b, d), INK, 1.0, smooth=False); dot(cv, (x - a * .32, y + b * .36), a * .30, b * .32, d, '#ffffff'); dot(cv, (x + a * .35, y - b * .4), a * .15, b * .15, d, LIM)
            cv.brush([(-11, -.5), (-4, -4.5), (4, -4.5), (11, -.5)], 1.5, taper=(.15, .15)); [cv.brush([(x, -1.8), (x + .3, -5.8)], .9, taper=(0, 0)) for x in (-6, -2, 2, 6)]
        cv.brush([(-39, 16), (-33, 32), (-20, 43)], [2.8, 3.6, 1.8], '#ffffff', taper=(.3, .3)); cv.brush([(37, 26), (31, 35)], 2.0, '#ffffff', taper=(.4, .4))


def saucer(cv, c, s, deg, seed):
    with cv.at(c, s, deg):
        cv.shape([(-30, -14, 1), (30, -14, 1), (25, -25), (0, -29), (-25, -25)], STEEL, 2.0, tone=STEEL_D, R=10); pilot(cv, (0, 23), 1.06)
        M = cv.shape([(-116, -3, 1), (-86, 9), (-48, 17), (0, 20), (48, 17), (86, 9), (116, -3, 1), (90, -13), (48, -20), (0, -22), (-48, -20), (-90, -13)], STEEL, 2.8, tone=STEEL_D, R=16, depth=.62, feather=5, hi='#ffffff')
        with cv.inside(M):
            cv.put(cv.mask(np.vstack([path([(-120, -1), (-50, -4), (0, -5), (50, -4), (120, -1)]), path([(120, -26), (0, -34), (-120, -26)])])), PUR_D); cv.screen(cv.mask(np.vstack([path([(-120, -1), (-50, -4), (0, -5), (50, -4), (120, -1)]), path([(120, -26), (0, -34), (-120, -26)])])), .35, NIGHT, 2.4); cv.brush([(-120, -1), (-50, -4), (0, -5), (50, -4), (120, -1)], 1.7, taper=(0, 0))
            for x, w in ((-66, 1.4), (-33, 1.4), (33, 1.4), (66, 1.4)): cv.brush([(x * .8, 20), (x, 7), (x * 1.08, -4)], w, taper=(0, .2))
        for i, x in enumerate((-90, -64, -34, 0, 34, 64, 90)): y = -12.6 + abs(x) * .045; cv.shape(ellipse((x, y), 7.2 - abs(x) * .024, 5.4 - abs(x) * .014), (LIM, PINK)[i % 2], 1.7, tone=(LIM_D, PINK_D)[i % 2], R=5, hi='#ffffff', smooth=False)
        cv.shape(ribbon(path([(-49, 13), (-25, 19), (0, 21), (25, 19), (49, 13)]), 3.6), LIM, 1.6, tone=LIM_D, R=3, smooth=False)
        cv.brush([(-40, 52), (-54, 62)], 1.8, taper=(0, 0)); cv.shape(ellipse((-56, 65), 4.4), PINK, 1.5, R=3, hi='#ffffff', smooth=False)


def cow(cv, c, s, deg):
    with cv.at(c, s, deg):
        cv.brush([(-34, 8), (-44, 18), (-41, 28), (-49, 34)], 2.0, taper=(0, 0)); cv.shape(ellipse((-49, 35), 4.4, 3.2, 40), INK, 0, smooth=False)
        for pts in ([(-24, -10), (-34, -22), (-29, -34)], [(-14, -13), (-17, -26), (-9, -35)], [(14, -13), (12, -27), (21, -35)], [(24, -10), (33, -20), (42, -28)]): cv.shape(ribbon(path(pts), [6.5, 5, 4.4]), BONE, 1.8, tone=BONE_D, R=5, smooth=False); q = np.array(pts[-1]); cv.shape(ellipse(q, 5.4, 4), INK, .6, smooth=False)
        cv.shape(ellipse((-3, -16), 9.5, 7.5), PINK, 1.6, tone=PINK_D, R=6, smooth=False); [cv.shape(ellipse((x, -23), 1.9, 3), PINK, 1.0, smooth=False) for x in (-7, -1)]
        B = cv.shape([(-36, 4), (-32, 16), (-12, 19), (14, 17), (30, 14), (34, 2), (28, -13), (6, -17), (-20, -16), (-34, -9)], BONE, 2.4, tone=BONE_D, R=15)
        with cv.inside(B):
            for q in ([(-34, 18), (-18, 20), (-12, 9), (-22, 0), (-36, 4)], [(2, 20), (16, 19), (18, 8), (8, 3), (0, 9)], [(-12, -6), (-2, -4), (0, -14), (-12, -18), (-18, -12)], [(22, -2), (34, 2), (34, -14), (24, -14)]): cv.put(cv.mask(path(q, True)))
        H = cv.shape([(27, 14), (31, 27), (41, 30), (50, 25), (57, 12), (56, 3), (47, 0), (37, 4)], BONE, 2.2, tone=BONE_D, R=10); cv.shape([(47, 13), (58, 14), (63, 7), (59, -2), (48, -2), (43, 4)], PINK, 1.8, tone=PINK_D, R=7); dot(cv, (58, 8), 1.4, 2.0); dot(cv, (52, 9), 1.4, 2.0); cv.shape(ellipse((53, .5), 4.2, 2.8, -10), INK, .4, smooth=False)
        cv.shape([(30, 24), (20, 31), (16, 25), (25, 18)], INK, 1.4, R=4); cv.shape([(46, 28), (55, 35), (60, 30), (51, 23)], BONE, 1.4, tone=BONE_D, R=4)
        for a, b in (((35, 29), (32, 39)), ((43, 29), (46, 39))): cv.shape(horn(a, b, 6, 1.5), BONE, 1.3, tone=BONE_D, smooth=False)
        for x, r in ((38, 5.4), (47, 5.4)): cv.shape(ellipse((x, 19), r), '#ffffff', 1.4, smooth=False); dot(cv, (x + (.8 if x < 40 else -.8), 18.6), 1.8)


def van(cv, c, s, deg):
    """The people who came to watch."""
    with cv.at(c, s, deg):
        B = cv.shape([(-44, -14, 1), (-46, 12), (-38, 28), (0, 31), (34, 28), (42, 12), (52, 5), (52, -14, 1)], PINK, 2.4, tone=PINK_D, R=14)
        with cv.inside(B): W = cv.rect(-1000, 1000, -400, 400); cv.shape([(-60, -18, 1), (-60, 2, 1), (60, -3, 1), (60, -18, 1)], BONE, 1.6, tone=BONE_D, R=7); cv.shape([(33, 24, 1), (40, 9, 1), (24, 9, 1), (24, 24, 1)], LIM_L, 1.6, tone=LIM_D, R=6)
        for x in (-28, 0):                                                    # curtains, and two wide awake faces
            G = cv.shape([(x - 11, 8, 1), (x + 11, 8, 1), (x + 11, 24, 1), (x - 11, 24, 1)], NIGHT, 1.7)
            with cv.inside(G): cv.shape(ellipse((x, 9), 7, 9), BONE, 1.3, tone=BONE_D, R=5, smooth=False); [cv.shape(ellipse((x + k, 12), 3), '#ffffff', .9, smooth=False) for k in (-3, 3.4)]; [dot(cv, (x + k, 12.6), 1.1) for k in (-3, 3.4)]; dot(cv, (x, 5), 2.0, 2.4); cv.shape([(x - 12, 26, 1), (x - 5, 24), (x - 9, 8, 1), (x - 12, 6, 1)], LIM, 1.1); cv.shape([(x + 12, 26, 1), (x + 5, 24), (x + 9, 8, 1), (x + 12, 6, 1)], LIM, 1.1)
        for x in (-25, 32): cv.shape(ellipse((x, -15), 11), INK, 1.2, smooth=False); cv.shape(ellipse((x, -15), 5.4), STEEL, 1.4, tone=STEEL_D, R=5, smooth=False)
        cv.brush([(-34, 30), (28, 30)], 1.8, taper=(0, 0)); [cv.shape([(x, 31, 1), (x + 16, 31, 1), (x + 15, 39), (x + 1, 39)], (LIM, BONE)[i], 1.6, tone=(LIM_D, BONE_D)[i], R=4) for i, x in enumerate((-24, -2))]


def receiver(cv, seed):
    """Portholes: the crew."""
    R = cv.rect(52, 306, 11, 86); cv.put(R, STEEL); cv.screen(R, ramp(18, .72, 62, .08, 'v'), STEEL_D, 2.6)
    with cv.inside(R):
        cv.put(cv.rect(52, 306, 11, 18.5), LIM); cv.brush([(52, 18.5), (306, 18.5)], 1.6, taper=(0, 0), smooth=False)
        for i, z in enumerate((86, 122, 158, 194, 230, 266)):
            c = (z, 36); cv.shape(ellipse(c, 15.5), PUR, 2.0, tone=PUR_D, R=6, hi=PUR_L, smooth=False); G = cv.shape(ellipse(c, 11), NIGHT, 1.6, smooth=False); k = (i * 5 + seed) % 4
            with cv.inside(G):
                H = cv.shape([(z - 11, 22), (z - 12, 36), (z - 5, 44), (z + 5, 44), (z + 12, 36), (z + 11, 22)], (LIM, PINK, LIM, BONE)[k], 1.4, tone=(LIM_D, PINK_D, LIM_D, BONE_D)[k], R=9)
                if k == 0: [(cv.shape(ellipse((z + q, 36.5), 4.2, 5.2, q * 5), '#ffffff', 1.1, smooth=False), dot(cv, (z + q + 1, 36), 1.8)) for q in (-4.6, 4.6)]; cv.brush([(z - 4, 28.5), (z, 27.5), (z + 4, 28.5)], 1.0)
                elif k == 1: cv.shape(ellipse((z, 36), 7, 5.6), '#ffffff', 1.2, smooth=False); dot(cv, (z + 1.5, 36), 3.0); dot(cv, (z + .4, 37.6), 1.1, color='#ffffff'); cv.brush([(z - 8, 41), (z + 8, 44)], 1.6)
                elif k == 2: [dot(cv, (z + q, 36), 4.2, 2.6, -q * 5) for q in (-5, 5)]; [dot(cv, (z + q - 1, 36.8), 1.1, .8, 0, '#ffffff') for q in (-5, 5)]; cv.brush([(z - 3, 29), (z + 3, 29)], 1.0)
                else: [(cv.shape(ellipse((z + q, 36), 3.6), '#ffffff', 1.0, smooth=False), dot(cv, (z + q, 36.6), 1.4)) for q in (-6.4, 0, 6.4)]; dot(cv, (z, 28), 2.4, 3)
            cv.brush([(z - 7.5, 39), (z - 3.5, 44)], 1.3, '#ffffff', taper=(.3, .3))
        cv.put(cv.rect(52, 306, 61.5, 100), PUR_D); cv.screen(cv.rect(52, 306, 61.5, 100), .3, NIGHT, 2.6); cv.put(cv.rect(52, 306, 66, 71), LIM); cv.brush([(52, 61.5), (306, 61.5)], 1.6, taper=(0, 0), smooth=False)
        rivets(cv, [(z, y) for z in (68, 104, 140, 176, 212, 248, 284) for y in (24, 57)], 1.9, STEEL, STEEL_D, .9)


def fleet(cv, seed):
    """Fore end and wrist: the rest of them, on their way."""
    for z, y, s, d in ((350, 13, .22, 6), (418, 18, .27, 6), (482, 13, .18, 6), (-6, 8, .17, 5)):
        cv.speed(z - 74, z - 12, y - 6, y + 5, 3, 1.4, LIM, seed=seed + int(z) + 50, taper=(.8, .1))
        with cv.at((z, y), s, d): cv.shape([(-44, 8, 1), (-34, 34), (0, 46), (34, 34), (44, 8, 1)], PINK, 5, tone=PINK_D, R=18, hi='#ffffff'); cv.shape([(-98, 0, 1), (-40, 16), (40, 16), (98, 0, 1), (40, -20), (-40, -20)], STEEL, 6, tone=STEEL_D, R=14); [cv.shape(ellipse((x, -4), 8.5), LIM, 4, smooth=False) for x in (-52, 0, 52)]
    P = cv.shape(ellipse((-100, -14), 21), LIM, 2.2, tone=LIM_D, R=19, smooth=False)
    with cv.inside(P): [cv.brush(path([(-130, y - 4), (-100, y), (-72, y + 5)]), w, LIM_D, taper=(.1, .1)) for y, w in ((-20, 3), (-8, 2), (-29, 2))]
    r = path([(-136, -24), (-104, -23), (-66, -5), (-64, 0)]); cv.brush(r, 4.2, taper=(.3, .3)); cv.brush(r, 2.6, PINK, taper=(.3, .3))


def bottle(cv, seed):
    """Magazine: what they were after."""
    R = cv.rect(84, 176, -44, -9.5); cv.put(R, LIM); cv.screen(R, ramp(-10, .05, -42, .7, 'v'), LIM_D, 2.6)
    with cv.inside(R):
        with cv.at((126, -22.5), .62, 0):
            cv.shape([(-34, -12, 1), (12, -12, 1), (20, -6), (30, -5, 1), (30, 5, 1), (20, 6), (12, 12, 1), (-34, 12, 1)], BONE, 2.6, tone=BONE_D, R=9); cv.shape([(30, -7, 1), (38, -7, 1), (38, 7, 1), (30, 7, 1)], PINK, 2.2, tone=PINK_D, R=4)
            with cv.at((-12, 0), .42, 0): cv.shape([(-18, 6), (0, 14), (18, 6), (12, -12), (0, -17), (-12, -12)], INK, 1); [dot(cv, (x, 3), 4, color=BONE) for x in (-7, 7)]
    cv.put(cv.rect(80, 180, -60, -35.5), PUR)


def scene(cv, seed, what):
    night(cv, seed); comet(cv, seed); hills(cv, seed); c = (-300, -20); beam(cv, c, -8, seed); (cow if what == 'cow' else van)(cv, (-304, -76) if what == 'cow' else (-312, -74), .62, 18 if what == 'cow' else -13); saucer(cv, c, .92, 4, seed); fleet(cv, seed); receiver(cv, seed); bottle(cv, seed)


def right(cv): scene(cv, 3, 'cow')


def left(cv): scene(cv, 8, 'van')

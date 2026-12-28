"""MANTIS (rfb): the bride. Head over the grip, one green scythe swung through a coral burst on the handguard, a wing with a false eye over
the stock. On the magazine the groom, in his best tie, without his head. Emerald, coral, ink and bone."""
import numpy as np
from .monster_kit import path, ellipse, horn, ribbon, star, normals
from .monster_paint import rule
from .monster_shared_B import ramp, glow, lid, dot, heart, spines

ID, LABEL = 'mantis', 'MANTIS'
INK, GROUND = '#07100d', '#0d3a2e'
GRN, GRN_D, GRN_L, LIME, COR, COR_D, COR_L, BONE, BONE_D, YEL = '#16c65f', '#066b45', '#a9f58a', '#d3f24a', '#ff5147', '#a8143a', '#ffb49a', '#fff0d2', '#e08a6a', '#ffd63a'

QUIET = [rule('black', z=(-44, 364), y=(86.6, 120), x=(0, 17)), rule('dark', z=(366, 700)), rule('rubber', z=(-500, -469.5)), rule('grip', z=(-82, 16), y=(-170, -8.5)), rule('black', z=(4, 128), y=(-80, -10.5)),
         rule(COR, z=(26, 50), y=(-50, -12), x=(0, 6)), rule('dark', z=(-13, 123), y=(46.5, 65.5), x=('s', 4, 26)), rule('art', slot=1), rule('bright', slot=2), rule(COR, slot=2, x=('s', 48, 90)), rule(COR, z=(-156, -132), y=(-34, -18), x=(0, 9))]
WEAR = [((0, 0, -470), 70, .9), ((0, -176, -218), 60, 1.0), ((0, -8, 360), 60, .8), ((0, -40, -230), 60, .6), ((27, 84, -100), 60, .4)]


def ridge(cv):
    """The top of the receiver: her back, seen by the shooter."""
    R = cv.rect(-300, 124, 82.5, 130); cv.put(R, GRN); cv.screen(R, ramp(84, .5, 100, .05, 'v'), GRN_D, 2.8)
    with cv.inside(R):
        for i, z in enumerate(np.arange(-290, 130, 27.0)): cv.shape([(z, 124, 1), (z + 17, 124, 1), (z + 7, 96), (z - 4, 82, 1), (z - 9, 82, 1)], COR if i % 2 else LIME, 1.6, tone=COR_D if i % 2 else GRN, R=8)
    cv.brush([(-300, 82.5), (124, 82.5)], 1.8, taper=(0, 0), smooth=False)


def night(cv, seed):
    R = cv.rect(-520, 124, -200, 130); cv.screen(R, ramp(20, .75, 90, .0, 'v'), INK, 3.0)
    B = cv.rect(122, 420, -30, 130); cv.put(B, COR); cv.screen(B, glow((262, 36), 60, .0, 170, .85), COR_D, 3.0)
    with cv.inside(B): cv.rays((268, 30), 62, 220, 34, 1.7, seed=seed, jitter=.6)


def hind(cv, seed):
    """Abdomen under the wing and the folded hind leg over the magazine well."""
    A = cv.shape(ribbon(path([(-150, 16), (-230, 0), (-320, -14), (-420, -26), (-520, -20)]), [16, 30, 42, 42, 34]), GRN, 2.4, tone=GRN_D, R=34, depth=.62, smooth=False)
    with cv.inside(A):
        for i, z in enumerate(np.arange(-480, -170, 33.0)):
            y = np.interp(z, [-520, -420, -320, -230, -150], [-20, -26, -14, 0, 16]); p = path([(z + 12, y + 52), (z - 5, y + 4), (z + 12, y - 52)]); cv.put(cv.mask(np.vstack([p, (p + (9, 0))[::-1]])), COR); cv.brush(p, 1.7, taper=(0, 0)); cv.brush(p + (9, 0), 1.0, taper=(0, 0))
    W = cv.rect(-294, -148, -46, 14); cv.put(W, GROUND); cv.screen(W, ramp(-44, .75, 14, .15, 'v'), INK, 2.8)
    cv.shape(ribbon(path([(-140, 18), (-190, -4), (-262, -24)]), [15, 13, 7]), GRN, 2.2, tone=GRN_D, R=12, smooth=False, feather=5); cv.shape(ribbon(path([(-272, -28), (-240, -8), (-206, -40), (-196, -60)]), [5, 7, 6, 5]), GRN, 2.0, tone=GRN_D, R=6, smooth=False)
    spines(cv, path([(-268, -20), (-240, -1), (-212, -24)]), 1, 8, 6, 9, BONE, BONE_D, .3, seed=2); cv.shape(ellipse((-268, -27), 8), COR, 1.8, tone=COR_D, R=7, smooth=False)


def wing(cv, seed):
    out = path([(-118, 52, 1), (-150, 78), (-215, 113), (-240, 120, 1), (-530, 120, 1), (-530, 40), (-500, -6), (-452, -30), (-392, -30), (-320, -6), (-240, 14), (-170, 24)], True); W = cv.shape(out, LIME, 2.8, tone=GRN, R=60, depth=.62, drop=(INK, 2, -5))
    with cv.inside(W):
        cv.screen(W, ramp(-200, .55, -330, .0), GRN, 2.8)
        ends = [(-540, 112), (-540, 84), (-540, 54), (-530, 20), (-500, -12), (-450, -38), (-380, -40), (-310, -20), (-240, 0)]
        for i, e in enumerate(ends): cv.brush([(-122, 50), ((-122 + e[0]) / 2, 50 + (e[1] - 50) * .33 + 9), e], [2.4, 1.6, 1.3], taper=(0, 0))
        rng = np.random.default_rng(seed)
        for i in range(len(ends) - 1):                                         # cross veins between the long ones
            f = lambda e, t: np.array([(1 - t) ** 2 * -122 + 2 * t * (1 - t) * (-122 + e[0]) / 2 + t * t * e[0], (1 - t) ** 2 * 50 + 2 * t * (1 - t) * (50 + (e[1] - 50) * .33 + 9) + t * t * e[1]])                       # noqa: E731
            for t in np.arange(.34 + .05 * (i % 2), 1, .105): a, b = f(ends[i], t), f(ends[i + 1], t + rng.uniform(-.03, .05)); cv.brush([a, (a + b) / 2 + (-3, 0), b], .8, taper=(.1, .1))
        # over the top: a dark hem with a row of spots, one from each wing
        T = cv.shape([(-580, 93, 1), (-262, 93, 1), (-238, 114, 1), (-238, 150, 1), (-580, 150, 1)], GRN_D, 2.6, tone=INK, R=9)       # flat top: v 87 to the seam at 114
        with cv.inside(T):
            for z in range(-532, -268, 29): cv.shape(ellipse((z, 102.6), 9.6, 5.8), COR, 1.8, tone=COR_D, R=4, smooth=False); cv.shape(ellipse((z + 1, 103), 4.2, 2.5), YEL, 0, smooth=False)
            cv.put(cv.rect(-580, -238, 111.6, 150))
    # the false eye
    c = np.array([-392, 40]); cv.shape(ellipse(c, 45, 41, 8), COR, 2.6, tone=COR_D, R=26, smooth=False); cv.shape(ellipse(c + (2, 0), 33, 30, 8), YEL, 2.0, tone=COR, R=20, smooth=False); cv.shape(ellipse(c + (3, 0), 22, 20, 8), INK, 1.2, rim=GRN, rimw=3, R=14, smooth=False); dot(cv, c + (-5, 9), 6, 4.2, 30, '#ffffff'); dot(cv, c + (12, -8), 2.6, None, 0, GRN_L)


def neck(cv, seed):
    p = path([(-262, 60), (-200, 55), (-140, 42), (-96, 36)]); spines(cv, p + (0, 16), 1, 9, 8, 15, BONE, BONE_D, -.5, seed=seed); N = cv.shape(ribbon(p, [3, 17, 21, 17]), GRN, 2.5, tone=GRN_D, R=20, depth=.6, smooth=False, feather=7, drop=(INK, 2, -5))
    with cv.inside(N):
        for z in (-236, -214, -192, -170, -148): y = np.interp(z, p[:, 0], p[:, 1]); cv.stripe((z, y + 22), (z - 6, y + 2), 2.4, 2)
        cv.brush(p + (0, 9), [1.0, 2.6, 2.6], GRN_L, taper=(.2, .3))


_nn = normals


def scythe(cv, a, b, tip, hook, w, fill, tone, seed, line=2.4, thorn=1.0):
    """A raptorial leg: thick spiked femur a -> b, then the blade b -> tip bent over `hook`."""
    f = path([a, ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 + 9), b]); spines(cv, f - (0, w * .8), -1, [15 * thorn, 21 * thorn, 15 * thorn], 11 * thorn, 15 * thorn, BONE, BONE_D, .25, 1.5, seed, .2, .93); F = cv.shape(ribbon(f, [w * .72, w * 1.06, w * .9, w * .55]), fill, line, tone=tone, R=w, depth=.6, smooth=False, feather=6, drop=(INK, 2, -4))
    with cv.inside(F): cv.brush(f + (0, w * .45), [1.0, 2.6, 1.2], GRN_L, taper=(.3, .4)); [cv.stripe(f[int(k * len(f))] - (3, w * 1.05), f[int(k * len(f))] + (1, -w * .1), 2.3, 2) for k in (.25, .42, .59, .76)]
    t = path([b, hook, tip]); n = len(t); wd = np.interp(np.linspace(0, 1, n), [0, .12, .45, .8, 1], [w * .5, w * .78, w * .72, w * .38, .2]); spines(cv, t + _nn(t) * -wd[:, None] * .8, -1, [11 * thorn, 14 * thorn, 8 * thorn], 9 * thorn, 11.5 * thorn, BONE, BONE_D, .4, 1.4, seed + 1, .12, .8); T = cv.shape(ribbon(t, wd), fill, line, tone=tone, R=w * .5, depth=.55, smooth=False)
    with cv.inside(T): R = cv.mask(ellipse(tip, w * 2.2, w * 2.4)); cv.put(R, BONE); cv.screen(R, ramp(tip[1], .1, tip[1] + 2.4 * w, .7, 'v'), YEL, 2.2)
    cv.shape(ellipse(b, w * .62), COR, line * .8, tone=COR_D, R=w * .5, hi=COR_L, smooth=False)


def head(cv, c, s, deg=0):
    with cv.at(c, s, deg):
        for pts in ([(-7, 34), (-22, 58), (-64, 72), (-120, 60), (-168, 62)], [(9, 34), (26, 60), (74, 68), (118, 52), (150, 52)]): cv.brush(pts, [2.6, 2.4, 1.6, 1.2], taper=(0, .6)); cv.brush(pts, [1.3, 1.2, .6], COR, taper=(.02, .7))
        # mandibles and palps under the face
        for sg in (-1, 1): cv.shape([(sg * 6, -30, 1), (sg * 20, -28), (sg * 25, -40), (sg * 17, -53), (sg * 2, -58, 1), (sg * 9, -49), (sg * 6, -46, 1), (sg * 11, -42), (sg * 5, -38, 1)], COR, 1.8, tone=COR_D, R=7); cv.shape(ribbon(path([(sg * 16, -26), (sg * 31, -34), (sg * 33, -47), (sg * 27, -57)]), [4, 4, 3.4, 2.6]), GRN, 1.4, tone=GRN_D, R=4, smooth=False); dot(cv, (sg * 27, -57), 3.2)
        # the wedge of the face
        F = cv.shape([(-30, 30, 1), (-14, 37), (0, 34), (14, 37), (30, 30, 1), (33, 10), (24, -10), (15, -30), (7, -39), (0, -41), (-7, -39), (-15, -30), (-24, -10), (-33, 10)], GRN, 2.6, tone=GRN_D, R=20, depth=.58, feather=7, hi=GRN_L)
        with cv.inside(F):
            cv.shape([(-11, -20, 1), (0, -16), (11, -20, 1), (8, -34), (0, -39), (-8, -34)], LIME, 1.5, tone=GRN, R=8); cv.brush([(-15, -14), (0, -10), (15, -14)], 1.5); cv.brush([(-9, -6), (0, -3), (9, -6)], 1.0)
            for a, b, w, k in (((-3, 6), (-15, -8), 2.0, -1), ((3, 6), (15, -8), 2.0, 1), ((0, 34), (0, 22), 2.4, 0)): cv.stripe(a, b, w, k)
        for x, y, r in ((-7, 14, 3.6), (7, 14, 3.6), (0, 22, 4.0)): cv.shape(ellipse((x, y), r), YEL, 1.3, tone=COR, R=3, smooth=False)
        # the eyes
        for sg in (-1, 1):
            e = ellipse((sg * 43, 19), 21, 31, -sg * 24); E = cv.shape(e, COR, 2.8, tone=COR_D, R=20, depth=.62, smooth=False)
            with cv.inside(E):
                for k in (-14, -5, 4, 13): cv.brush([(sg * (43 + k) - 12 * sg, 52), (sg * (43 + k) - sg * 3, 20), (sg * (43 + k) - sg * 6, -12)], .75, COR_D, taper=(.1, .1))
                cv.shape(ellipse((sg * 37, 14), 6.5, 11, -sg * 18), INK, .8, smooth=False); dot(cv, (sg * 35.5 - 2, 20), 2.6, 3.6, 0, '#ffffff'); cv.brush([(sg * 43 - 15, 33), (sg * 43 - 9, 41), (sg * 43 + 2, 44)], 2.4, '#ffffff', taper=(.3, .5))
            # brow plate: angry
            cv.shape([(sg * 12, 22, 1), (sg * 26, 38), (sg * 42, 53), (sg * 62, 56, 1), (sg * 50, 44), (sg * 34, 27), (sg * 17, 12, 1)], GRN, 2.0, tone=GRN_D, R=5, hi=GRN_L)


def groom(cv, seed):
    """Magazine: he said yes."""
    M = cv.rect(-300, -140, -200, -41); cv.put(M, COR); cv.screen(M, ramp(-60, 0, -178, .75, 'v'), COR_D, 2.8); c = (-218, -116)
    with cv.inside(M):
        cv.rays((-218, -74), 26, 120, 22, 1.8, BONE, seed=seed)
        with cv.at(c, .98):
            for sg in (-1, 1):                                                # arms up in surprise
                f = path([(sg * 14, 8), (sg * 30, 2), (sg * 35, 26)]); cv.shape(ribbon(f, [5, 6, 5]), GRN, 1.7, tone=GRN_D, R=5, smooth=False); t = path([(sg * 35, 26), (sg * 27, 38), (sg * 18, 26)]); spines(cv, t, sg, 5, 4, 6, BONE, BONE_D, .2, .9, 3, .2, .9); cv.shape(ribbon(t, [3.6, 3.4, .4]), GRN, 1.5, tone=GRN_D, R=3, smooth=False)
            B = cv.shape([(-18, 18), (0, 24), (18, 18), (22, -4), (17, -30), (24, -66), (-24, -66), (-17, -30), (-22, -4)], '#17202a', 2.2, R=16, rim='#5d8fa0', rimw=2.6)
            with cv.inside(B): cv.shape([(-10, 24, 1), (10, 24, 1), (0, -28, 1)], BONE, 1.4, tone=BONE_D, R=8); [dot(cv, (0, y), 1.8) for y in (2, -9)]; cv.brush([(-10, 24), (-8, 4), (0, -28)], 1.8, taper=(0, 0)); cv.brush([(10, 24), (8, 4), (0, -28)], 1.8, taper=(0, 0)); cv.brush([(0, -28), (0, -66)], 1.2, '#5d8fa0', taper=(0, 0))
            cv.shape([(-8, 20, 1), (-7, 34, 1), (-4, 30), (-1, 35, 1), (2, 30), (5, 36, 1), (8, 32, 1), (8, 20, 1)], GRN, 1.8, tone=GRN_D, R=6); cv.brush([(-6, 33), (-3, 30.5), (0, 33), (3, 30.5), (6, 34)], 1.6, COR_D, taper=(0, 0))
            for sg in (-1, 1): cv.shape([(0, 20, 1), (sg * 16, 28, 1), (sg * 18, 20), (sg * 16, 11, 1)], YEL, 1.7, tone=COR, R=6)
            cv.shape(ellipse((0, 19.5), 4.2), YEL, 1.5, smooth=False)
        heart(cv, (-217, -66), .95, BONE, COR_L, 1.6, -8); heart(cv, (-238, -58), .55, BONE, COR_L, 1.2, 14); heart(cv, (-198, -55), .55, BONE, COR_L, 1.2, -18)
    cv.put(cv.rect(-300, -140, -200, -171.5), GRN)


def scene(cv, seed):
    night(cv, seed); ridge(cv); hind(cv, seed); groom(cv, seed); scythe(cv, (-50, -16), (196, 3), (296, -34), (276, 22), 12, GRN_D, '#043526', seed + 4, 2.0, .7); wing(cv, seed); neck(cv, seed); scythe(cv, (-40, 4), (190, 47), (347, -4), (336, 84), 21, GRN, GRN_D, seed); head(cv, (-66, 36), .97, -5)


def right(cv): scene(cv, 3)


def left(cv): scene(cv, 8)

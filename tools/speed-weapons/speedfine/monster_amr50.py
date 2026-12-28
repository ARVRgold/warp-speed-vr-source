"""LEVIATHAN (amr50): a sea serpent as long as the gun. The jaws gape along the handguard and a tugboat steams out over the tongue; behind the eye a
fan fin, scales and golden belly plates run back into the stock. On the magazine a diver who has just turned round. Deep blue, gold, red tongue."""
import numpy as np
from .monster_kit import path, ellipse, horn, ribbon, resample, normals
from .monster_paint import rule
from .monster_shared_C import ramp, glow, dot, panel, line, outline, eye, along, jaws

ID, LABEL = 'leviathan', 'LEVIATHAN'
INK, GROUND = '#050a1c', '#0a2370'
BLU, BLU_D, BLU_L, SKY, GLD, GLD_D, GLD_L, RED, RED_D, RED_L, BONE, BONE_D, MOUTH = '#0f58d6', '#081f6e', '#58b4ff', '#c6ecff', '#ffbf1a', '#d8680a', '#fff0a0', '#ff3b30', '#96082c', '#ff9a86', '#fff2d8', '#d9a05c', '#4a0620'

QUIET = [rule('black', slot=1, z=(570, 882)), rule('black', slot=1, z=(-75, 575), y=(102.5, 180)), rule('black', slot=1, z=(-70, 200), y=(-70, 14)), rule('dark', slot=1, z=(1031, 1080)), rule('dark', slot=1, z=(200, 260), y=(40, 100)), rule(GLD, slot=1, z=(300, 575), y=(-10, 36)), rule(GLD, slot=1, z=(40, 62), y=(-46, -14), x=(0, 6)), rule(GLD, slot=1, z=(-318, -100), y=(-80, 70), x=(0, 14)),
         rule('rubber', slot=2, z=(-370, -315)), rule('grip', slot=2, z=(-60, 40), y=(-140, 14)), rule('bright', slot=4), rule(GLD, slot=4, x=('s', -90, -50))]
WEAR = [((0, 116, -300), 50, .7), ((0, 125, 285), 45, .7), ((0, 100, 575), 45, .8), ((0, 20, 1025), 40, .7), ((0, -100, 137), 30, .9)]


def spikes(cv, z0, z1, y, h, pitch, lean, seed=0):
    """A row of golden back spines, ink between them."""
    for i, z in enumerate(np.arange(z0, z1, pitch)): cv.shape([(z, y - 5, 1), (z + pitch * .22, y + h * .5), (z + pitch * .5 + lean, y + h, 1), (z + pitch * .80, y + h * .4), (z + pitch * 1.04, y - 5, 1)], GLD, 2.0, tone=GLD_D, R=pitch * .3, hi=GLD_L)


def coat(cv, seed):
    """Scales over everything behind the head, golden plates below."""
    M = cv.rect(-360, 292, 4, 170); cv.put(M, BLU); pal = [np.array([int(c[i:i + 2], 16) for i in (1, 3, 5)]) for c in (BLU, '#0c49bd', '#1f74ea')]
    f = lambda u, v, r: np.where((r > .82)[:, None], pal[2], np.where((r < .3)[:, None], pal[1], pal[0]))                                                 # noqa: E731
    cv.scales(M, 27, f, BLU_D, 1.7, BLU_L, seed=seed); cv.screen(M, ramp(64, .0, 18, .8, 'v'), BLU_D, 3.2)
    # belly plates
    p = path([(-130, 40), (-60, 34), (20, 36), (110, 42), (200, 40), (270, 30)]); B = cv.put(cv.mask(np.vstack([p, [(270, -10), (-130, -10)]])), GLD); cv.screen(B, ramp(34, .05, 12, .8, 'v'), GLD_D, 3.0); cv.brush(p, 3.2, taper=(0, 0), smooth=False)
    with cv.inside(B): [cv.brush([(z, 46), (z - 9, 28), (z - 7, 6)], 2.4, taper=(0, .1)) for z in np.arange(-120, 270, 23.0)]
    # the beam of the stock: spines along the top edge for the shooter
    S = cv.put(cv.rect(-360, -114, 122, 170), GLD); cv.screen(S, .18, GLD_D, 3.0); line(cv, [(-360, 122), (-114, 122)], 2.6)
    for z in np.arange(-350, -110, 27): line(cv, [(z, 122), (z + 9, 150)], 2.2)
    T = cv.put(cv.rect(-20, 300, 133.5, 180), GLD); cv.screen(T, .18, GLD_D, 3.0); line(cv, [(-20, 133.5), (300, 133.5)], 2.4)
    for z in np.arange(-10, 290, 30): cv.shape([(z, 133, 1), (z + 22, 133, 1), (z + 5, 152, 1)], BLU, 2.0, tone=BLU_D, R=6)


def fin(cv, root, tips, seed):
    """The webbed fan behind the eye."""
    root = np.asarray(root, float); P = [tuple(root) + (1,)]
    for i, t in enumerate(tips):
        P.append(tuple(t) + (1,))
        if i < len(tips) - 1: m = (np.asarray(t, float) + tips[i + 1]) / 2; P.append(tuple(m + (root - m) * .24))
    W = cv.shape(P, GLD, 3.4, tone=GLD_D, R=30, depth=.45, drop=(INK, -4, -5))
    with cv.inside(W):
        cv.screen(W, glow(root, 20, .9, 95, .0), RED, 3.0)
        for t in tips: cv.brush([root, (root + np.asarray(t)) / 2 + (0, 3), t], [3.0, 2.4, 1.4], taper=(0, .2))
    for t in tips: d = (np.asarray(t, float) - root) / np.linalg.norm(np.asarray(t, float) - root); cv.shape(horn(np.asarray(t) - d * 12, np.asarray(t) + d * 9, 8, 0), BONE, 1.7, tone=BONE_D, R=4, smooth=False)


def boat(cv, c, s, deg):
    """The tug: full steam, out."""
    with cv.at(c, s, deg):
        for x, y, r in ((-46, 33, 7.5), (-33, 32, 8.5), (-20, 29, 6.5)): cv.shape(ellipse((x, y), r * 1.15, r * .85), SKY, 2.2, tone=BLU_L, R=r * .7, smooth=False)
        cv.shape([(-12, 6, 1), (-10, 25, 1), (1, 25, 1), (1, 6, 1)], RED, 2.2, tone=RED_D, R=4); cv.brush([(-11, 19), (1, 19)], 2.6, BONE, taper=(0, 0))
        cv.shape([(1, 5, 1), (1, 20, 1), (22, 20, 1), (22, 5, 1)], GLD, 2.3, tone=GLD_D, R=5); cv.brush([(-1, 21), (25, 21)], 2.4, taper=(0, 0)); W = cv.shape([(4.5, 8, 1), (4.5, 16.5, 1), (19, 16.5, 1), (19, 8, 1)], '#ffffff', 1.4, smooth=False); dot(cv, (9, 12.6), 2.0); dot(cv, (15.5, 12.6), 2.0)
        cv.shape([(-30, 8, 1), (36, 11, 1), (31, -3), (23, -13, 1), (-21, -13, 1), (-28, -3)], BONE, 2.8, tone=BONE_D, R=9); cv.brush([(-28, 2), (33, 4)], 2.2, RED, taper=(0, 0)); cv.shape(ellipse((-14, -5), 4), GLD, 1.4, smooth=False); cv.shape(ellipse((2, -5), 4), GLD, 1.4, smooth=False)


def head(cv, seed, right_side):
    # inside of the mouth, front of the handguard
    N = panel(cv, 286, 610, -20, 150, BLU_D, INK, ramp(300, .15, 560, .75))
    top = [(30, 150, 1), (300, 150, 1), (306, 126), (360, 116), (430, 122), (500, 124), (548, 112), (570, 92), (564, 78), (536, 74), (486, 80), (430, 84), (370, 82), (310, 74), (274, 58), (252, 36, 1), (225, 20), (150, 10), (70, 20), (28, 50)]
    # lower jaw first, tongue, boat, then the upper jaw
    J = cv.shape([(180, 34), (252, 36, 1), (300, 45), (372, 48), (440, 44), (500, 46), (534, 60, 1), (548, 44), (530, 20), (440, 4), (340, 2), (250, -4), (190, 4)], BLU, 3.4, tone=BLU_D, R=20, depth=.6)
    m = np.vstack([path([(252, 36, 1), (274, 58), (310, 74), (370, 82), (430, 84), (486, 80), (536, 74)]), path([(534, 60), (500, 46), (440, 44), (372, 48), (300, 45), (252, 36)])]); M = cv.put(cv.mask(m), MOUTH)
    with cv.inside(cv.union(M, J)):
        T = cv.shape([(258, 36), (300, 60), (340, 64), (376, 53), (410, 52), (440, 62), (470, 66), (500, 56), (520, 40), (440, 26), (320, 26)], RED, 2.6, tone=RED_D, R=11, hi=RED_L); cv.brush([(276, 44), (330, 56), (376, 45), (430, 52), (480, 56)], 1.9, RED_D, taper=(.2, .4))
    lo = path([(252, 36), (300, 45), (372, 48), (440, 44), (500, 46), (534, 60)])
    with cv.inside(cv.union(M, J, cv.rect(500, 600, 20, 100))):
        for t, h, w in ((.94, 24, 17), (.84, 16, 15), (.20, 14, 13), (.32, 13, 12)): q = along(lo, t); cv.tooth(q + (0, -4), q + (3, h), w, fill=GLD if t == .84 else BONE, tone=GLD_D if t == .84 else BONE_D, line=2.0)
    H = cv.shape(top, BLU, 4.0, tone=BLU_D, R=34, depth=.5, feather=8)
    with cv.inside(H):
        cv.put(cv.mask(ribbon(path([(262, 44), (284, 60), (314, 71), (370, 79), (430, 81), (486, 77), (540, 71)]), [2, 6, 7, 7, 6, 5])), GLD); cv.brush(path([(266, 56), (290, 69), (316, 78), (370, 87), (430, 89), (486, 84), (548, 80)]), 1.8, taper=(.1, .1))
        for z in (322, 352, 384, 416): cv.brush([(z, 108), (z + 11, 99), (z + 4, 92)], 2.2, taper=(.2, .5))
        for q, r in (((150, 28), 7), ((178, 24), 5), ((128, 34), 5), ((204, 28), 4), ((268, 100), 6), ((262, 84), 4), ((280, 88), 3.4)): cv.shape(ellipse(q, r), BLU_L, 1.6, tone=BLU, R=4, smooth=False)
        cv.screen(H, glow((500, 118), 10, .6, 60, 0), BLU_L, 3.0)
    up = path([(252, 36), (274, 58), (310, 74), (370, 82), (430, 84), (486, 80), (536, 74)])
    for t, h, w in ((.16, 13, 12), (.27, 18, 15), (.385, 23, 18), (.52, 17, 15), (.80, 20, 17), (.90, 27, 20), (.975, 17, 14)): q = along(up, t); cv.tooth(q + (0, 4), q + (-3, -h), w, fill=BONE, tone=BONE_D, line=2.1)
    cv.shape(ellipse((541, 89), 6.5, 4, -20), INK, 1.2, smooth=False); cv.brush([(524, 90), (534, 98), (550, 97)], 2.4, taper=(.3, .4)); boat(cv, (438, 60), 1.0, 7); [cv.brush([(a, 42), (a + 11, 49), (a + 24, 42)], 2.6, SKY, taper=(.2, .3)) for a in (402, 425, 449)]
    # eye under a golden brow
    cv.shape(ellipse((92, 78), 38, 32, -6), BLU_D, 1.8, smooth=False); eye(cv, (94, 76), 31, 26, -6, ball=GLD_L, shade=GLD, iris=RED, iris_d=RED_D, r=.68, look=(7, -2), pupil='slit', line=3.6, lid=BLU, lid_y=(.86, .16), low=BLU_D, low_y=(-.88, -.80), seed=seed)
    cv.shape([(44, 90), (52, 112), (90, 112), (124, 98), (142, 78, 1), (112, 90), (76, 98)], GLD, 3.4, tone=GLD_D, R=10, hi=GLD_L, depth=.6)
    # barbel on the chin
    cv.brush([(238, 24), (262, 10), (290, 14)], 3.4, taper=(.1, .5))


def diver(cv, c, s):
    """Riveted brass helmet, a walrus mustache, and the look of a man who hears something behind him."""
    with cv.at(c, s):
        cv.brush([(26, 14), (40, 22), (44, 40), (38, 60)], 5.4, taper=(0, 0)); cv.brush([(26, 14), (40, 22), (44, 40), (38, 60)], 2.8, RED, taper=(0, 0))
        cv.shape([(-44, -44, 1), (-36, -27), (-22, -22), (22, -22), (36, -27), (44, -44, 1)], GLD_D, 2.6, tone=INK, R=9); [cv.shape(ellipse((x, -29.5), 2.8), GLD_L, 1.2, smooth=False) for x in (-26, -9, 9, 26)]
        cv.shape(ellipse((0, 3), 31, 28), GLD, 3.2, tone=GLD_D, R=20, hi=GLD_L, depth=.6, smooth=False); cv.shape([(-8, 31, 1), (-6, 26), (6, 26), (8, 31, 1), (5, 35), (-5, 35)], GLD_D, 2.0, tone=INK, R=3)
        cv.shape(ellipse((0, 0), 24.5, 19.5), GLD_L, 2.4, tone=GLD, R=4, smooth=False); [dot(cv, (22 * np.cos(a), 17.2 * np.sin(a)), 1.5) for a in np.linspace(0, 2 * np.pi, 12, endpoint=False)]
        W = cv.shape(ellipse((0, 0), 19, 14.5), '#8fd0c0', 2.4, tone='#2c7f86', R=9, smooth=False)
        with cv.inside(W):
            for x, r in ((-9.5, 5.4), (8.5, 6.4)): cv.shape(ellipse((x, 4), r, r * 1.05), '#ffffff', 1.7, smooth=False); dot(cv, (x - 2.2, 4.4), 1.9)
            cv.brush([(-16, 11.5), (-9, 12.5), (-4, 9)], 1.9, taper=(.2, .2)); cv.brush([(3, 10.5), (9, 14), (16, 12)], 1.9, taper=(.2, .2))
            cv.shape([(0, -1), (-7, -1.5), (-16, -7), (-19, -14, 1), (-10, -12), (0, -8.5), (10, -12), (19, -14, 1), (16, -7), (7, -1.5)], BONE, 2.0, tone=BONE_D, R=4); cv.shape(ellipse((0, 0), 4.4, 3.6), RED_L, 1.7, tone=RED, R=3, smooth=False)
        cv.brush([(-15, 9), (-18, 1)], 1.8, '#ffffff', taper=(.2, .4))


def magazine(cv, seed, right_side):
    M = panel(cv, 70, 205, -130, -20, BLU, BLU_D, ramp(-50, .05, -98, .8, 'v'))
    with cv.inside(M):
        diver(cv, (134, -64), .98)
        for q, r in (((174, -38), 5), ((179, -54), 3), ((169, -76), 3.6), ((96, -40), 3.6), ((93, -56), 2.4)): cv.shape(ellipse(q, r), SKY, 1.6, smooth=False); dot(cv, (q[0] - r * .3, q[1] + r * .3), r * .32, None, 0, '#ffffff')


def rosette(cv):
    """The pendant under the stock: a gold coin from the last ship."""
    M = panel(cv, -260, -170, -60, 74, GLD, GLD_D, glow((-214, 34), 6, .0, 34, .7)); c = (-210, 30)
    outline(cv, ellipse(c, 20), 2.0); cv.shape([(c[0] + x, c[1] + y) for x, y in ((-10, 4), (-8, 12), (0, 15), (8, 12), (10, 4), (6, -3), (5, -9), (-5, -9), (-6, -3))], BONE, 2.0, tone=BONE_D, R=6)
    for x in (-4, 4): dot(cv, (c[0] + x, c[1] + 4), 2.6, 3.0)
    for x in (-2, 2): line(cv, [(c[0] + x, c[1] - 9), (c[0] + x, c[1] - 5)], 1.0)


def tail(cv):
    """The muzzle brake: the sea closes over the end of the barrel."""
    M = panel(cv, 870, 1050, -20, 150, GLD, GLD_D, ramp(74, .0, 20, .55, 'v'))
    for y, col, d, o in ((56, BLU_L, BLU, 0), (36, BLU, BLU_D, 26)):
        P = [(820, -30, 1), (820, y, 1)]
        for z in np.arange(820 + o, 1050, 52.0): P += [(z + 20, y + 4), (z + 44, y + 21, 1), (z + 42, y + 7), (z + 52, y)]
        cv.shape(P + [(1100, y, 1), (1100, -30, 1)], col, 3.0, tone=d, R=12, depth=.5); [cv.brush([(z + 14, y - 5), (z + 28, y), (z + 38, y + 9)], 2.0, SKY, taper=(.4, .4)) for z in np.arange(820 + o, 1050, 52.0)]


def scene(cv, seed, right_side):
    coat(cv, seed); fin(cv, (62, 66), [(24, 122), (-30, 118), (-82, 100), (-108, 70), (-96, 40), (-50, 22)], seed); head(cv, seed, right_side); magazine(cv, seed, right_side); rosette(cv); tail(cv)


def right(cv): scene(cv, 3, True)


def left(cv): scene(cv, 8, False)

"""GECKO (vec): the big one over the magazine licks his own eye, because he has no eyelids and no manners. A sticky foot walks along the barrel, the tail
is the stock, and the magazine is the tail he dropped (it comes off, he does not mind), with a plaster on it. Turquoise, orange, hot pink tongue."""
import numpy as np
from .monster_kit import path, ellipse, horn, ribbon, resample, normals
from .monster_paint import rule
from .monster_shared_C import ramp, glow, dot, panel, line, outline, eye, along, drop

ID, LABEL = 'gecko', 'GECKO'
INK, GROUND = '#07141a', '#0c5a63'
TUR, TUR_D, TUR_L, ORA, ORA_D, ORA_L, PNK, PNK_D, PNK_L, BONE, BONE_D, YEL = '#14cdbb', '#066673', '#a6fbe6', '#ff7d12', '#c03a08', '#ffc478', '#ff3f86', '#a30d58', '#ffb0cf', '#fff0d2', '#dba05c', '#ffd92e'

QUIET = [rule('black', slot=0, y=(96, 130)), rule('dark', slot=0, z=(263, 300)), rule('black', slot=0, z=(-84, -66)), rule('black', slot=0, z=(-60, 66), y=(-60, 15.5)), rule('black', slot=0, z=(60, 134), y=(-60, -38)), rule(ORA, slot=0, z=(38, 52), y=(-37, -9), x=(0, 6)), rule('black', slot=0, z=(195, 240), y=(18, 27.5)),
         rule('grip', slot=2), rule('black', slot=0, y=(-140, -73)), rule('bright', slot=4), rule(ORA, slot=4, x=('s', -60, -29))]
WEAR = [((0, 96, 172), 40, .7), ((0, 68, -260), 40, .8), ((0, -45, -260), 40, .8), ((0, -160, 106), 40, .9), ((0, -38, 70), 35, .6)]


def spot(cv, c, r, seed=0):
    rng = np.random.default_rng(seed); t = np.linspace(0, 2 * np.pi, 9)[:-1]; q = r * rng.uniform(.82, 1.2, 8); cv.shape(np.stack([c[0] + q * np.cos(t), c[1] + q * np.sin(t)], 1), ORA, max(1.4, r * .16), tone=ORA_D, R=r * .8, hi=ORA_L if r > 6 else None)


def rings(cv, z0, z1, y0, y1, pitch, slant, seed=0):
    """The tail: turquoise with orange rings, each with an ink edge on the shadow side."""
    M = panel(cv, z0, z1, y0, y1, TUR, TUR_D, .25)
    with cv.inside(M):
        for z in np.arange(z0 - abs(slant), z1 + abs(slant), pitch): Q = cv.put(cv.mask(np.array([(z, y0), (z + pitch * .46, y0), (z + pitch * .46 + slant, y1), (z + slant, y1)])), ORA); cv.screen(Q, .22, ORA_D, 2.6); cv.brush([(z, y0), (z + slant, y1)], 1.5, taper=(0, 0), smooth=False); cv.brush([(z + pitch * .46, y0), (z + pitch * .46 + slant, y1)], 2.4, taper=(0, 0), smooth=False)


def fly(cv, c, s, deg):
    with cv.at(c, s, deg):
        for a, b in (((-6, -6), (-14, -15)), ((0, -8), (-2, -18)), ((6, -6), (11, -15))): cv.brush([a, (b[0], (a[1] + b[1]) / 2), b], 1.7, taper=(0, .3))
        for d in (0, 22):
            with cv.at((-2, 6), 1.0, d): cv.shape([(0, 0, 1), (-9, 7), (-24, 12), (-31, 6), (-22, 0), (-8, -3)], '#e8fffb', 1.8, tone=TUR_L, R=5); cv.brush([(-3, 1), (-24, 7)], .9, TUR_D, taper=(.1, .4))
        cv.shape(ellipse((-6, -1), 13, 8.5, 8), '#2a2350', 2.0, R=6, rim='#8f7dff', rimw=2, smooth=False); cv.brush([(-10, 7), (-12, -8)], 1.5, '#8f7dff', taper=(.1, .1)); cv.brush([(-4, 7.5), (-5, -9)], 1.5, '#8f7dff', taper=(.1, .1))
        cv.shape(ellipse((9, 1), 8, 7.5), '#2a2350', 1.8, smooth=False)
        for x, y in ((8, 5), (14, 3)): cv.shape(ellipse((x, y), 5.2), PNK, 1.6, tone=PNK_D, R=4, smooth=False); dot(cv, (x - 1.4, y + 1.6), 1.5, None, 0, '#ffffff')


def foot(cv):
    """The sticky foot on the barrel."""
    M = panel(cv, 176, 300, 0, 100, TUR_D, INK, ramp(30, .6, 62, .1, 'v'))
    with cv.inside(M):
        cv.shape(ribbon(path([(160, 34), (186, 40), (204, 45)]), [13, 11, 10]), TUR, 2.6, tone=TUR_D, R=10, smooth=False)
        for a, b in (((204, 50), (232, 63)), ((206, 47), (246, 51)), ((206, 43), (243, 37)), ((202, 40), (226, 27))):
            cv.shape(ribbon(path([a, ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 + 1), b]), [5, 3.8, 4.2]), TUR, 2.0, tone=TUR_D, R=4, smooth=False)
            P = cv.shape(ellipse(b, 8.6, 7.2, np.degrees(np.arctan2(b[1] - a[1], b[0] - a[0]))), ORA, 2.2, tone=ORA_D, R=6, smooth=False)
            d = (np.asarray(b) - a) / np.linalg.norm(np.asarray(b) - a); n = np.array([-d[1], d[0]])
            with cv.inside(P): [cv.brush([np.asarray(b) + d * k + n * 6, np.asarray(b) + d * (k + 1.6), np.asarray(b) + d * k - n * 6], .9, taper=(.1, .1)) for k in (-3.4, .2, 3.8)]
        cv.shape(ellipse((202, 45), 11, 10), TUR, 2.4, tone=TUR_D, R=8, smooth=False); spot(cv, (200, 46), 4, 2)


def body(cv, seed):
    M = panel(cv, -100, 184, -50, 150, TUR, TUR_D, ramp(20, .65, 74, .0, 'v'))
    with cv.inside(M):
        for i, (z, y, r) in enumerate(((-50, 82, 6), (-30, 34, 9), (-53, 26, 5), (-28, 84, 4), (156, 78, 8), (128, 86, 5), (172, 62, 4))): spot(cv, (z, y), r, seed + i)
        # the back, for the shooter: an orange saddle with bumps
        S = cv.put(cv.rect(-100, 184, 107, 150), ORA); cv.screen(S, .15, ORA_D, 2.8); cv.brush([(-100, 107), (184, 107)], 2.4, taper=(0, 0), smooth=False)
        for i, z in enumerate(np.arange(-52, 180, 24)): cv.shape(ellipse((z, 107), 7, 7), TUR, 2.0, tone=TUR_D, R=5, smooth=False)


def head(cv, right_side):
    # lower jaw
    J = cv.shape([(-10, 22), (34, 12), (90, 6), (150, 6), (180, 14, 1), (190, -6), (160, -34), (130, -60), (60, -60), (20, -20)], TUR, 3.0, tone=TUR_D, R=24, depth=.6)
    with cv.inside(J):
        B = cv.shape([(56, -64), (62, -22), (96, -10), (140, -12), (190, -2, 1), (190, -70, 1)], BONE, 2.2, tone=BONE_D, R=20, depth=.5)
        with cv.inside(B): [cv.brush(p, 1.5, taper=(.2, .4)) for p in ([(74, -24), (100, -18), (134, -20)], [(80, -32), (104, -28), (128, -30)])]
    # upper head
    H = cv.shape([(-10, 24, 1), (-20, 56), (-14, 90), (18, 108), (56, 96), (92, 84), (134, 70), (166, 52), (180, 33), (178, 16, 1), (150, 9), (110, 5), (70, 8), (30, 16)], TUR, 3.4, tone=TUR_D, R=26, depth=.5, feather=5, drop=(TUR_D, -5, -3))
    with cv.inside(H):
        for q, r in (((92, 66), 8), ((74, 80), 5), ((104, 42), 4.5), ((84, 44), 3.2), ((172, 34), 3.2)): spot(cv, q, r, int(q[0]))
        cv.put(cv.mask(ribbon(path([(44, 20), (72, 13), (110, 10), (150, 14), (180, 21)]), [1, 3, 3, 2])), TUR_L)
    # the smile, turned up at the corner
    cv.brush([(180, 16), (150, 9), (110, 5), (72, 8), (36, 17), (8, 24), (-6, 36)], [2.0, 3.6, 3.6, 3.2, 2.4], taper=(.05, .2)); cv.brush([(-14, 32), (-6, 38), (3, 37)], 2.6, taper=(.3, .3))
    cv.shape(ellipse((164, 42), 4.4, 3.0, -30), INK, .5, smooth=False)
    # the eye: a slit with a wavy edge
    c = np.array([19.0, 63.0]); cv.shape(ellipse(c, 34, 31.5), ORA, 3.2, tone=ORA_D, R=12, depth=.6, smooth=False, hi=ORA_L); e = ellipse(c, 26.5, 25); outline(cv, e, 2.4); E = cv.put(cv.mask(e), YEL); cv.screen(E, glow(c, 8, .0, 27, .75), ORA, 2.4)
    with cv.inside(E): cv.rays(c, 17, 30, 26, 1.5, ORA_D, seed=3)
    q = c + (-1, 0); y = np.linspace(-22, 22, 70); w = (1 - (np.abs(y) / 22) ** 2.4) * (6.0 + 2.5 * np.cos(y * .85)); cv.put(cv.mask(np.vstack([np.stack([q[0] + w, q[1] + y], 1), np.stack([q[0] - w, q[1] + y], 1)[::-1]]))); dot(cv, c + (-10, 11), 6.2, 5, 30, '#ffffff'); dot(cv, c + (-13, -6), 2.4, None, 0, '#ffffff')
    # the tongue: out of the mouth, down over the chin and up to the eyeball
    p = path([(130, 7), (128, -10), (112, -25), (90, -24), (75, -8), (66, 14), (55, 34), (37, 50)]); wd = np.interp(np.linspace(0, 1, len(p)), [0, .3, .7, .88, 1], [9, 10.5, 10.5, 13, 12]); d = p[-1] - p[-4]; d = d / np.linalg.norm(d); n = np.array([-d[1], d[0]]); a = np.linspace(1, -1, 25)[:, None]; cap = p[-1] + n * a * wd[-1] + d * np.sqrt(np.maximum(0, 1 - a * a)) * 12; rb = ribbon(p, wd); k = len(p); P = np.vstack([rb[:k], cap[1:-1], rb[k:]]); cv.put(cv.mask(P + (3, -4)), INK); T = cv.shape(P, PNK, 3.0, tone=PNK_D, R=11, depth=.55, smooth=False)
    with cv.inside(T): cv.brush(p, 1.8, PNK_D, taper=(.05, .2), smooth=False); cv.brush(p - normals(p) * 5.5, [1, 2.4, 2.4, 1.2], PNK_L, taper=(.1, .2), smooth=False)
    cv.brush([(114, 9), (130, 5.5), (147, 9)], 3.6, taper=(.2, .2))
    for o, s, g in (((29, 25), .72, -40), ((38, 6), .6, -80), ((14, 33), .55, -15)):
        with cv.at(c + o, 1.0, g): drop(cv, (0, 0), s, '#e8fffb', TUR_L, 1.8)


def dropped_tail(cv, seed):
    """Magazine and its end: what he left behind."""
    M = panel(cv, 80, 134, -150, -42, TUR, TUR_D, ramp(94, .75, 116, .0))
    with cv.inside(M):
        for y in (-52, -78, -104, -130): Q = cv.shape(np.vstack([path([(80, y + 5), (106, y - 3), (134, y + 5)]), path([(80, y - 7), (106, y - 16), (134, y - 7)])[::-1]]), ORA, 2.0, tone=ORA_D, R=8, smooth=False)
    E = panel(cv, 70, 140, -190, -145.2, ORA, ORA_D, glow((103, -140), 8, .05, 30, .8)); c = np.array([106.0, -146.0]); t = np.linspace(0, 1, 90); a = np.pi * 5 * t; r = 26 * (1 - t) + 1
    with cv.inside(E): cv.brush(c + np.stack([r * np.cos(-a), r * np.sin(-a)], 1), [2.6, 2.4, 1.6], taper=(0, 0), smooth=False)
    # the plaster
    with cv.at((106, -91), 1.0, 24):
        cv.shape([(-24, -7.5), (-19, -9.5), (19, -9.5), (24, -7.5), (24, 7.5), (19, 9.5), (-19, 9.5), (-24, 7.5)], BONE, 2.2, tone=BONE_D, R=6); cv.shape([(-7, -8.4, 1), (7, -8.4, 1), (7, 8.4, 1), (-7, 8.4, 1)], '#ffd9a8', 1.1)
        for x in (-13.5, 13.5): dot(cv, (x, 3.4), 1.3); dot(cv, (x, -3.4), 1.3)


def scene(cv, seed, right_side):
    rings(cv, -300, -62, -80, 120, 40, 26, seed); P = panel(cv, -266, -254.5, -80, 120, ORA); body(cv, seed); foot(cv); head(cv, right_side); dropped_tail(cv, seed)
    if right_side: fly(cv, (-36, 59), .80, 12)
    else: fly(cv, (-38, 62), .76, 16); fly(cv, (146, 36), .66, -8)


def right(cv): scene(cv, 3, True)


def left(cv): scene(cv, 8, False)

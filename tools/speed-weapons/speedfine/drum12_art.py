"""MOSHPIT receiver illustration: a crowd-surfer carried over a pit of raised hands in front of a red spotlight. A two-color linocut in
bone and oxblood on black speaker vinyl. Drawn by code in receiver (z, y) mm."""
from functools import lru_cache
import numpy as np
from . import common as C  # noqa: F401
from .illus import Illus, curve

INK, BONE, BONE_D, RED, RED_D, RED_L = '#0a0909', '#e6d5aa', '#b1976a', '#9c1917', '#4e0a0e', '#c23024'


def _rot(p, a): c, s = np.cos(a), np.sin(a); p = np.asarray(p, float); return np.stack([p[..., 0] * c - p[..., 1] * s, p[..., 0] * s + p[..., 1] * c], -1)


def limb(cv, pts, w, fill, ink=.85, n=36, rel=.12):
    p = curve(pts, n) if len(pts) > 2 else np.linspace(pts[0], pts[1], n); w = np.asarray(w, float); cv.stroke(p, w + ink, INK, .05); cv.stroke(p, w, fill, rel); return p


def hand(cv, base, tip, kind, s=1.0, fill=BONE, cuff=True, bend=0.0):
    """A raised forearm and hand; tip is the wrist."""
    base, tip = np.asarray(base, float), np.asarray(tip, float); d = tip - base; L = np.linalg.norm(d); a = np.arctan2(-d[0], d[1]); m = (base + tip) / 2 + _rot((bend, 0), a)
    T = lambda p: _rot(np.asarray(p, float) * s, a) + tip  # noqa: E731
    limb(cv, [base, m, tip], np.array([3.3, 3.5, 2.7, 2.0]) * s, fill, .8)
    if kind == 'open': F = [((-2.0, 4.6), (-4.4, 9.8)), ((-.8, 5.6), (-1.4, 11.8)), ((.8, 5.6), (1.7, 11.6)), ((2.1, 4.8), (4.5, 9.6)), ((2.2, 2.2), (6.2, 4.6))]
    elif kind == 'horns': F = [((-2.3, 5.0), (-3.3, 11.6)), ((2.3, 5.0), (3.4, 11.0))]
    else: F = []
    palm = curve([(-2.1, 0), (-3.1, 3.0), (-2.9, 6.2), (0, 7.2 if kind != 'open' else 6.4), (2.9, 6.2), (3.1, 3.0), (2.1, 0)], 40, closed=True)
    for q in F: cv.stroke(T(np.linspace(q[0], q[1], 14)), np.array([1.25, 1.2, 1.0]) * s + .75, INK, .05)
    cv.outline(T(palm), .8, INK, .05); cv.poly(T(palm), fill, .15)
    for q in F: cv.stroke(T(np.linspace(q[0], q[1], 14)), np.array([1.25, 1.2, 1.0]) * s, fill, .15)
    if kind != 'open':                                                                                       # knuckles, folded fingers and a thumb across them
        ks = (-1.55, 0, 1.55) if kind == 'fist' else (-.95, .75)
        for k in ks: cv.stroke(T([(k, 6.6), (k * .95, 3.7)]), .26 * s, INK)
        th = curve([(-3.0, 2.0), (-1.0, 3.3), (1.9, 3.0)], 16); cv.stroke(T(th), 1.35 * s, INK, .1); cv.stroke(T(th), .92 * s, fill, .22)
    else: cv.stroke(T(curve([(-1.7, 3.6), (.2, 2.7), (1.9, 3.8)], 12)), .22 * s, INK)
    if cuff:                                                                                                 # a studded wristband
        cv.stroke(T([(-2.2, -2.6), (2.2, -2.6)]), 1.7 * s, INK, .25)
        for k in (-1.7, 0, 1.7): cv.disc(T((k, -2.6)), .62 * s, BONE if fill != BONE else RED_L, .4)
    else:
        for k in (.25, .45): q = base + d * (1 - k); cv.stroke(np.array([q + _rot((-1.6 * s, 0), a), q + _rot((.4 * s, .7), a)]), .2, INK)


def head(cv, c, s, hair):
    """The back of a head in the pit: black, bone rim light, hair in red or bone."""
    T = lambda p: np.asarray(p, float) * s + c  # noqa: E731
    sh = curve([(-10.5, -9), (-8.0, -4.6), (-3.0, -3.2), (3.0, -3.2), (8.0, -4.6), (10.5, -9)], 40)
    if hair == 'hawk':
        for k in range(7): a = np.radians(148 - k * 19.5); q = np.array([np.cos(a), np.sin(a)]); cv.poly(T([q * 3.4 + (-q[1] * 1.7, q[0] * 1.7), q * (10.0 - .5 * abs(k - 3)), q * 3.4 + (q[1] * 1.7, -q[0] * 1.7)]), RED_L, .2)
    if hair == 'spikes':
        for k in range(9): a = np.radians(200 - k * 27.5); q = np.array([np.cos(a), np.sin(a)]); cv.poly(T([q * 3.6 + (-q[1] * 1.6, q[0] * 1.6), q * 8.2, q * 3.6 + (q[1] * 1.6, -q[0] * 1.6)]), BONE, .2)
    if hair == 'long': cv.poly(T(curve([(-5.9, 1.0), (-4.4, 5.6), (0, 6.6), (4.4, 5.6), (5.9, 1.0), (6.9, -6.4), (3.2, -5.4), (0, -6.8), (-3.2, -5.4), (-6.9, -6.4)], 70, closed=True)), BONE_D, .2)
    cv.disc(T((0, 1.0)), 5.4 * s, BONE if hair != 'long' else BONE_D, .15, ry=5.9 * s); cv.disc(T((0, .8)), 4.85 * s, INK, .2, ry=5.35 * s)
    body = np.vstack([sh, [(10.5, -30), (-10.5, -30)]]); cv.outline(T(body), .55, BONE, .1); cv.poly(T(body), INK, .15); cv.poly(T([(-2.4, -1), (2.4, -1), (2.7, -5), (-2.7, -5)]), INK, .2)
    if hair == 'long':
        for k in (-3.6, -1.3, 1.2, 3.5): cv.stroke(T(curve([(k * .6, 5.6), (k, 1.0), (k * 1.35, -5.0)], 20)), np.array([.25, .75, .25]) * s, BONE_D, .3)


def boot(cv, ankle, ang, s):
    T = lambda p: _rot(np.asarray(p, float) * s, np.radians(ang)) + ankle  # noqa: E731
    up = curve([(-3.6, 5.6), (3.4, 5.6), (3.6, .4), (6.8, -2.2), (11.2, -3.6), (12.4, -6.6), (-4.0, -6.6), (-4.4, 0)], 70, closed=True); cv.outline(T(up), 1.0, BONE, .1); cv.poly(T(up), INK, .3)
    sole = T([(-4.9, -6.4), (13.0, -6.4), (12.6, -9.0), (4.2, -9.0), (3.2, -8.0), (.8, -8.0), (.4, -9.6), (-4.9, -9.6)]); cv.outline(sole, .35, INK, .1); cv.poly(sole, BONE, .3)
    for k in np.arange(-3.6, 12, 1.9): cv.stroke(T([(k, -6.9), (k, -9.6)]), .28 * s, INK, .1)
    for k in range(4): cv.stroke(T([(1.0 + k * .9, 4.2 - k * 2.0), (3.6 + k * 1.4, 3.4 - k * 1.9)]), .3 * s, RED_L, .4)
    cv.stroke(T(curve([(-3.4, 2.4), (.6, 1.6), (3.2, 2.6)], 14)), .25 * s, BONE_D, .35)


def surfer(cv, c):
    T = lambda p: np.asarray(p, float) + c  # noqa: E731
    limb(cv, T([(4, 2), (14, 9), (23, 4.0)]), [4.6, 4.4, 3.6, 3.0], RED, .9, 40); limb(cv, T([(23, 4.0), (29, 6.5), (35.5, 13.0)]), [3.0, 3.3, 2.5], RED, .9)      # far leg, kicking up
    boot(cv, T((37.5, 16.0)), 38, .88)
    limb(cv, T([(3, -1.5), (15, 1.4), (26, -2.6)]), [5.0, 4.6, 3.6], RED_L, .9, 40); limb(cv, T([(26, -2.6), (34, -4.6), (42, -2.8)]), [3.4, 3.4, 2.5], RED_L, .9)      # near leg
    for p in ((13.6, 2.6), (24.6, -1.4)): cv.stroke(T(np.array([(-1.8, -1.2), (1.7, 1.2)]) + p), .3, INK); cv.stroke(T(np.array([(-1.6, 1.0), (1.8, -.8)]) + p), .3, INK)      # torn knees
    boot(cv, T((45.0, -1.6)), 12, .92)
    hand(cv, T((-11.5, 4.0)), T((-9.0, 18.5)), 'horns', .92, BONE, True, 1.5)
    tor = curve([(6.5, 5.6), (-2, 7.0), (-11, 6.6), (-17.5, 3.4), (-17.0, -2.6), (-10, -5.0), (-1.5, -5.4), (6.0, -4.4)], 80, closed=True); cv.outline(T(tor), .9, BONE, .1); cv.poly(T(tor), INK, .3)
    for k in range(5): x = -12.6 + k * 3.5; cv.stroke(T(curve([(x, 5.2 - .1 * k), (x + 1.2, .4), (x + .2, -4.0)], 18)), np.array([.18, .5, .18]), BONE_D, .4)      # shirt stripes, no print
    for k in range(5): cv.disc(T((5.3 + .1 * k, 4.4 - k * 2.2)), .6, BONE, .5)                      # studded belt
    limb(cv, T([(-14, -1.0), (-23, -5.0), (-31, -.5)]), [2.9, 2.6, 2.0], BONE, .8); hand(cv, T((-28.5, -2.4)), T((-34.5, 3.0)), 'open', .8, BONE, False)
    # head thrown back, mouth open, a red mohawk streaming down
    hc = np.array((-22.5, 4.6))
    for k in range(9): a = np.radians(118 + k * 15.5); q = np.array([np.cos(a), np.sin(a)]); w = np.array([-q[1], q[0]]); L = 10.4 + 1.5 * np.sin(k * 1.9); cv.poly(T([hc + q * 4.0 + w * 1.7, hc + q * L + w * .5, hc + q * 4.0 - w * 1.7]), RED_L, .2)
    limb(cv, T([(-15.5, 2.6), hc + (1, -1)]), [2.6, 2.8], BONE, .8)                              # a face in profile, turned up to the lights, yelling
    f = np.vstack([curve([(5.2, .6), (5.4, 3.4), (3.5, 5.6)], 14), [(1.7, 3.2), (.9, 5.9)], curve([(.9, 5.9), (.2, 6.3), (-.5, 8.3), (-1.7, 5.5)], 14), curve([(-1.7, 5.5), (-3.9, 4.9), (-5.6, 1.8), (-5.0, -2.6), (-1.4, -4.9), (3.0, -3.8), (5.2, .6)], 40)]) + hc
    cv.outline(T(f), .8, INK, .1); cv.poly(T(f), BONE, .25); cv.poly(T(np.array([(3.3, 5.9), (1.5, 2.6), (1.1, 6.2)]) + hc), INK, .05)
    cv.stroke(T(np.array([(-3.3, 3.6), (-1.7, 3.1)]) + hc), .4, INK, .1); cv.stroke(T(np.array([(-3.9, 2.6), (-1.6, 1.9)]) + hc), .28, INK, .1); cv.stroke(T(curve([(-.6, -1.6), (.9, -.4), (1.3, -2.0), (.2, -2.7)], 16) + hc), .3, INK, .1)


@lru_cache(1)
def crowd_art():
    cv = Illus(-66.0, 4.0, 160.0, 86.0, ppm=14); c0 = np.array((14.0, 50.0)); R = 34.5
    for k in range(40):                                                                       # the light breaks up into dots at its edge
        for j in range(4): a = (k + .5 * (j % 2)) * np.pi / 20; cv.disc(c0 + (R + 1.6 + 3.6 * j) * np.array([np.cos(a), np.sin(a)]), 1.75 - .42 * j, RED, .06)
    cv.disc(c0, R, RED, .08)
    for k in range(18): a = k * np.pi / 9 + .1; w = np.pi / 36; f = lambda r, q: c0 + r * np.array([np.cos(q), np.sin(q)]); cv.poly([f(2, a), f(R, a - w), f(R, a + w)], RED_D, .08)  # noqa: E731
    for b, t, kd, s in (((-52, 0), (-50, 46), 'fist', 1.0), ((-33, 0), (-36, 33), 'open', .95), ((-14, 0), (-17, 33), 'open', .95), ((8, 0), (4, 35.5), 'open', .95), ((28, 0), (26, 33.0), 'open', .95), ((49, 0), (47, 32), 'open', .95), ((66, 0), (70, 39), 'open', 1.0), ((85, 0), (83, 52), 'horns', 1.0)): hand(cv, b, t, kd, s, RED_L, False)
    surfer(cv, np.array((16.0, 52.0)))
    for b, t, kd, s in (((-60, 0), (-60, 29), 'open', 1.0), ((-41, 0), (-45, 24), 'fist', 1.0), ((-6, 0), (-6, 31.5), 'open', 1.0), ((18, 0), (16, 33.0), 'open', 1.0), ((38, 0), (37, 32.0), 'open', 1.0), ((58, 0), (57, 30.5), 'open', 1.0), ((76, 0), (77, 27), 'fist', 1.0)): hand(cv, b, t, kd, s, BONE, kd != 'open' or s == 1.0 and b[0] in (18, -60))
    for c, s, h in (((-52, 10.5), 1.0, 'spikes'), ((-26, 13.0), 1.08, 'hawk'), ((5, 11.5), 1.0, 'long'), ((28, 13.0), 1.05, 'plain'), ((49, 11.0), 1.0, 'hawk'), ((68, 12.5), 1.02, 'spikes'), ((88, 10.5), 1.0, 'long')): head(cv, np.array(c, float), s, h)
    return cv


if __name__ == '__main__':
    import sys
    crowd_art().preview('#1a1a1b', .75).save(sys.argv[1] + '/art-crowd.png')

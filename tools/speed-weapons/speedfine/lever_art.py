"""HANGMAN receiver plate: the headsman's hood on oxblood enamel in a ring of rope, a crow on the rope at each side, engraved and
filled in black. Drawn by code in plate (z, y) mm; bare canvas is bare brass."""
from functools import lru_cache
import numpy as np
from . import common as C  # noqa: F401
from .illus import Illus, curve, spiral

INK, SLATE, SLATE_L, RED, RED_D, BONE, EYE = '#08080a', '#23262e', '#5b6472', '#8e1513', '#4c080b', '#efe2bf', '#d8a430'
C0 = np.array([52.0, 34.0]); R1, R0 = 25.6, 21.0


def hood(cv):
    c = C0; th = np.linspace(0, 2 * np.pi, 97)
    cv.disc(c, R1 + .9, INK, -.1); cv.disc(c, R0 + .3, INK, -.25); cv.disc(c, R0 - .7, RED, -.2)
    for k in range(16):                                                                      # rays behind the hood
        a = th[0] + k * np.pi / 8; w = np.pi / 32; f = lambda r, q: c + r * np.array([np.cos(q), np.sin(q)])  # noqa: E731
        cv.poly([f(3, a), f(R0 - .7, a - w), f(R0 - .7, a), f(R0 - .7, a + w)], RED_D, -.2)
    for k in range(26):                                                                      # rope ring: brass strands between ink lines
        a = k * 2 * np.pi / 26; q = np.linspace(-.17, .17, 9); r = R0 + 2.55 + 1.75 * np.sin(q / .17 * np.pi / 2)
        cv.stroke(np.stack([c[0] + r * np.cos(a + q), c[1] + r * np.sin(a + q)], 1), np.array([.55, 1.15, 1.25, 1.15, .55]), None)
    body = np.vstack([curve([(-18.2, -9.6), (-14.0, -6.4), (-9.6, -4.2), (-9.4, 0.5), (-10.4, 6.0), (-8.8, 12.6), (-4.4, 16.6), (0, 17.6), (4.4, 16.6), (8.8, 12.6), (10.4, 6.0), (9.4, 0.5), (9.6, -4.2), (14.0, -6.4), (18.2, -9.6)], 120),
                      c * 0 + np.stack([(R0 - .7) * np.cos(q := np.linspace(np.radians(-27.5), np.radians(-152.5), 40)), (R0 - .7) * np.sin(q)], 1)]) + c
    cv.outline(body, .45, BONE, .1); cv.poly(body, INK, .35)
    T = lambda p: np.asarray(p, float) + c  # noqa: E731
    for sg in (1, -1):                                                                       # folds and rim light
        for p, w, col in ((((8.6, 11.8), (9.3, 6), (8.3, .8), (8.6, -3.2)), (.2, .55, .5, .2), SLATE_L), (((5.6, -4.6), (7.6, -9.0), (12.4, -13.0)), (.2, .6, .2), SLATE_L), (((2.6, -5.0), (3.4, -11), (5.2, -18.6)), (.2, .6, .2), SLATE), (((9.4, -5.4), (12.4, -8.0), (16.2, -10.6)), (.2, .5, .2), SLATE_L), (((3.2, 14.6), (5.8, 12.4), (7.2, 9.0)), (.15, .4, .15), SLATE)):
            q = np.array(p) * (sg, 1); cv.stroke(T(curve(q, 30)), np.array(w), col if sg < 0 or col == SLATE else SLATE, .45)
        eye = curve(np.array([(1.7, 4.5), (4.2, 6.1), (7.3, 6.0), (6.5, 4.1), (3.8, 3.4)]) * (sg, 1), 40, closed=True); cv.poly(T(eye), BONE, .15)
    for k in range(6): y = -1.4 - k * 1.55 if k < 2 else -1.4 - k * 1.55; cv.stroke(T([(-.95, y + .5), (.95, y - .5)]), .28, BONE, .5)      # stitched seam
    cv.stroke(T([(0, 1.4), (0, -10.4)]), .22, SLATE_L, .45)


def crow(cv, at, flip, s=1.0):
    """A hunched crow on the rope, facing +u (flip: -u), black enamel with brass quill lines."""
    T = lambda p: np.asarray(p, float) * (-s if flip else s, s) + at  # noqa: E731
    for k in range(4): cv.stroke(T([(-7.0, 6.0 - k * .5), (-20.5 + k * 1.3, -1.6 - k * 1.35)]), np.array([1.3, 1.5]) * s, INK, .2)                       # tail
    body = curve([(8.0, 17.6), (10.4, 15.2), (9.6, 11.2), (8.4, 6.4), (4.4, 2.6), (-2.0, 1.8), (-8.4, 4.4), (-9.0, 8.0), (-3.6, 11.6), (1.0, 14.8), (4.2, 17.6)], 90, closed=True); cv.poly(T(body), INK, .3)
    head = curve([(3.6, 17.4), (5.6, 20.6), (9.0, 21.0), (11.4, 19.0), (11.0, 16.0), (8.0, 14.0), (4.6, 14.6)], 60, closed=True); cv.poly(T(head), INK, .35)
    cv.poly(T(np.vstack([curve([(10.4, 20.4), (14.4, 19.8), (18.8, 15.6)], 24), curve([(18.8, 15.6), (14.6, 16.6), (10.2, 16.4)], 24)])), INK, .4); cv.stroke(T(curve([(11.6, 18.0), (14.4, 17.8), (17.4, 16.3)], 20)), .22 * s, None)
    cv.disc(T((9.0, 18.6)), 1.15 * s, None); cv.disc(T((9.1, 18.6)), .62 * s, INK)
    for k, (a, b) in enumerate((((4.6, 13.2), (-15.4, .8)), ((4.4, 11.6), (-13.6, -.6)), ((3.6, 9.6), (-10.6, -1.4)), ((2.6, 7.6), (-7.0, -1.4)))):         # wing: long primaries, then brass quills
        q = curve([a, ((a[0] + b[0]) / 2 + .6, (a[1] + b[1]) / 2 + 1.2), b], 30); cv.stroke(T(q), np.array([1.5, 1.9, 1.7, .6]) * s, INK, .45)
        cv.stroke(T(q[4:-2] + (0, -1.15)), .2 * s, None)
    for r in range(3):
        for k in range(4 - r): p = np.array([2.6 - k * 3.1 - r * 1.3, 12.4 - k * 1.55 - r * 2.0]); cv.stroke(T(curve([p + (1.2, -.8), p + (-.4, -1.5), p + (-1.5, -.6)], 14)), .2 * s, None)
    for p in ((8.8, 13.0), (7.6, 10.0), (6.2, 7.4)): cv.stroke(T(curve([np.add(p, (-1.0, .6)), np.add(p, (.0, -.5)), np.add(p, (1.0, .2))], 12)), .18 * s, None)
    for x in (.6, 3.6): cv.stroke(T([(x, 3.2), (x + .5, -.4)]), .55 * s, INK, .2); cv.stroke(T(curve([(x - 1.0, -1.9), (x + .5, -.3), (x + 2.2, -1.7)], 12)), .4 * s, INK, .3)


def rope_line(cv, p, w=1.7):
    """An engraved rope along p: ink edge, bare brass strands."""
    p = curve(p); cv.stroke(p, w + .45, INK, -.15); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; t = np.gradient(p, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]
    for q in np.arange(1.2, s[-1] - .6, 2.6): i = int(np.searchsorted(s, q)); d, n = t[i], np.array([-t[i][1], t[i][0]]); cv.stroke(np.array([p[i] - n * (w - .35) - d * 1.0, p[i] + n * (w - .35) + d * 1.0]), .72, None)


@lru_cache(1)
def plate_art():
    cv = Illus(-32.0, 4.0, 168.0, 60.0, ppm=16)
    rim = np.array([(-27.6, 8.4), (131.6, 8.4), (131.6, 59.6), (-5.4, 59.6), (-27.6, 38.2)]); cv.outline(rim, .55, INK, -.2)
    inner = np.array([(-25.6, 10.4), (129.6, 10.4), (129.6, 57.6), (-4.6, 57.6), (-25.6, 37.4)]); cv.outline(inner, .22, INK, -.15)
    for c, sg in (((-.5, 22.0), 1), ((104.0, 22.0), -1)):
        x0, x1 = (-21.0, 27.0) if sg > 0 else (125.0, 77.0)
        w = np.array([.2, .55, .7, .55, .7, .55, .2]); m = lambda p: np.array([x1 + (np.asarray(p, float)[..., 0]) * sg, np.asarray(p, float)[..., 1]]).T  # noqa: E731
        run = np.vstack([spiral((-23.5, 50.8), .5, 4.4, 200, 1.35, 46), [(-14.0, 48.6), (-9.6, 53.4)], spiral((-5.0, 50.2), 4.2, .5, 150, -1.3, 46)]) if sg > 0 else np.vstack([spiral((-39.0, 49.6), .5, 5.2, 200, 1.35, 46), [(-27.0, 47.0), (-17.0, 53.6)], spiral((-8.6, 50.4), 4.6, .5, 150, -1.3, 46)])
        cv.stroke(m(curve(run, 160)), w, INK, -.15)                                          # a graver's S scroll with leaves
        for q, d in (((-15.5, 48.7), (-13.0, 44.6)), ((-12.2, 50.6), (-14.8, 55.4))) if sg > 0 else (((-27.5, 47.2), (-25.0, 42.6)), ((-22.0, 50.4), (-25.4, 55.4)), ((-17.6, 53.2), (-14.2, 48.6))): cv.stroke(m(np.linspace(q, d, 14)), np.array([.3, .95, .8, .1]), INK, -.15)
        rope_line(cv, [(x0 - 3.4 * sg, 21.0), (c[0] + 4 * sg, 19.4), (x1 + 1.5 * sg, 21.6)])
        crow(cv, np.array(c), sg < 0, 1.03)
    hood(cv); return cv


if __name__ == '__main__':
    import sys
    plate_art().preview('#b8954e', .8).save(sys.argv[1] + '/art-plate.png')

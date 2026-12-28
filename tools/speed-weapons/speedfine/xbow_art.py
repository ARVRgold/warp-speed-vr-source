"""NIGHTJAR illustration for the stock beam: a nightjar hawking moths across a full moon. Drawn by code in model (z, y) mm, the bird
flying toward the muzzle."""
from functools import lru_cache
import numpy as np
from . import common as C  # noqa: F401
from .illus import Illus, curve, turn

INK, UMBER, RUST, BUFF, PALE, MOON, MOON_D, AMBER = '#0a0a0e', '#33221a', '#9c5128', '#d0a064', '#efe3c4', '#e9d9a6', '#c9b27a', '#e08a2a'
M0, MR = (-212.0, 45.0), 19.4


def fe(cv, root, tip, w, bars, white=None, n=22):
    """A drawn flight feather: ink edge, umber vane, buff bars, an optional white patch."""
    root, tip = np.asarray(root, float), np.asarray(tip, float); d = tip - root; L = np.linalg.norm(d); d /= L; nrm = np.array([-d[1], d[0]])
    t = np.linspace(0, 1, n); wd = w * np.interp(t, [0, .25, .7, .92, 1], [.5, .95, 1, .7, .12]); p = root + np.outer(t * L, d)
    cv.stroke(p, wd + .32, INK); cv.stroke(p, wd, UMBER, .1)
    for b in bars:
        i = int(b * (n - 1)); q = p[i]; ww = wd[i] * .82; cv.stroke(np.array([q - nrm * ww - d * .7, q, q + nrm * ww - d * .7]), .42, BUFF if b < .85 else PALE, .12)
    if white: a, b = (int(k * (n - 1)) for k in white); cv.stroke(p[a:b + 1], wd[a:b + 1] * .9, PALE, .15)


def bird(cv, c, s, ang):
    """Back view, wings spread; +u is forward before turning."""
    T = lambda q: turn(np.asarray(q, float) * s, ang) + c  # noqa: E731
    for k in range(5):                                                                     # tail, barred, white corners
        a = np.radians(180 + (k - 2) * 7.5); fe(cv, T([-7, (k - 2) * 1.1]), T([-7 + 21 * np.cos(a), (k - 2) * 1.1 + 21 * np.sin(a)]), 1.75 * s, (.3, .5, .7), (.84, 1) if k in (0, 4) else None)
    for sg in (1, -1):
        root = curve([(5, 3.0 * sg), (9, 10 * sg), (6.5, 19 * sg), (0, 27 * sg)], 40); tips = curve([(-9, 5 * sg), (-10.5, 12 * sg), (-13, 21 * sg), (-19, 31 * sg), (-23.5, 37.5 * sg)], 40)
        for k in range(12):
            i = int(3 + k * 36 / 11.5); i = min(i, 39); fe(cv, T(root[i]), T(tips[i]), (1.75 - .03 * k) * s, (.35, .52, .69), (.56, .74) if k >= 8 else None)
        for k in range(10):                                                                  # coverts: buff scallops
            i = int(2 + k * 3.7); r, t = root[i], tips[i]; q = r + (t - r) * .30; cv.stroke(np.array([T(r), T(q)]), np.array([1.5, 1.9]) * s, INK); cv.stroke(np.array([T(r), T(r + (t - r) * .27)]), np.array([1.2, 1.55]) * s, RUST if k % 2 else BUFF, .15); cv.disc(T(r + (t - r) * .2), .55 * s, INK, .1)
        cv.stroke(T(root), np.array([1.6, 1.7, 1.3, .5]) * s + .3, INK); cv.stroke(T(root), np.array([1.4, 1.5, 1.1, .3]) * s, RUST, .2)
    body = curve([(14, 0), (11, 3.3), (4, 4.4), (-5, 3.2), (-10, 0), (-5, -3.2), (4, -4.4), (11, -3.3)], 60, closed=True); cv.outline(T(body), .4, INK); cv.poly(T(body), UMBER, .25)
    for k in range(6): q = -7 + k * 3.1; cv.stroke(np.array([T([q, 2.0 - .2 * k]), T([q + 1.6, 0]), T([q, -2.0 + .2 * k])]), .38, BUFF if k % 2 else RUST, .3)
    for sg in (1, -1): cv.disc(T([12.0, 2.5 * sg]), 1.15 * s, INK, .3); cv.disc(T([12.1, 2.7 * sg]), .72 * s, AMBER, .35); cv.stroke(np.array([T([15.3, .6 * sg]), T([10.6, 4.0 * sg])]), .35, PALE, .3)
    cv.poly(T([(14.0, 1.6), (17.6, 0), (14.0, -1.6)]), INK, .3)


def moth(cv, c, s, ang, col=PALE):
    T = lambda q: turn(np.asarray(q, float) * s, ang) + c  # noqa: E731
    for sg in (1, -1):
        up = curve([(0.6, .2 * sg), (2.0, 3.2 * sg), (.8, 4.6 * sg), (-1.0, 3.0 * sg), (-.4, .4 * sg)], 30, closed=True); lo = curve([(-.3, .3 * sg), (-1.2, 2.8 * sg), (-3.0, 2.6 * sg), (-2.4, .6 * sg)], 24, closed=True)
        for q, cc in ((lo, BUFF), (up, col)): cv.outline(T(q), .3, INK); cv.poly(T(q), cc, .12)
        cv.disc(T([.4, 2.8 * sg]), .55 * s, RUST, .15); cv.stroke(np.array([T([1.3, .2 * sg]), T([2.9, 1.2 * sg])]), .16 * s + .08, col)
    cv.stroke(np.array([T([1.4, 0]), T([-2.2, 0])]), np.array([.55, .35]) * s, INK, .2)


@lru_cache(1)
def stock_art():
    cv = Illus(-300.0, 8.0, 320.0, 72.0, ppm=14)
    cv.disc(M0, MR + .8, INK); cv.disc(M0, MR, MOON, .15); cv.poly(np.vstack([np.array(M0) + MR * np.stack([np.cos(a := np.linspace(-1.9, 1.0, 40)), np.sin(a)], 1), (np.array(M0) + [-3.6, 2.2] + MR * np.stack([np.cos(a), np.sin(a)], 1))[::-1]]), MOON_D, .15)
    for x, y, r in ((-226, 55, 2.6), (-205, 57, 1.9), (-222, 33, 3.0), (-203, 36, 2.2), (-229, 43, 1.6)): cv.disc((x, y), r, MOON_D, .08); cv.disc((x + .5, y - .4), r * .72, '#d8c48c', .08)
    bird(cv, (-213.0, 45.0), .74, 12.0)
    for x, y, s, a in ((-176, 55, 1.05, 35), (-160, 39, .85, 5), (-141, 50, .72, 50), (-122, 38, .6, 20), (-262, 57, .8, 60), (-268, 33, .65, -10), (-96, 26, .55, 40), (-68, 16, .5, 10)): moth(cv, (x, y), s, a)
    rng = np.random.default_rng(5)
    for _ in range(26): x = rng.uniform(-286, -84); y = np.interp(x, [-286, -130, -84], [rng.uniform(27, 65), rng.uniform(28, 63), rng.uniform(14, 40)]); cv.disc((x, y), rng.uniform(.28, .55), PALE) if np.hypot(x - M0[0], y - M0[1]) > MR + 3 else None
    return cv


if __name__ == '__main__':
    import sys
    stock_art().preview('#14161d', .5).save(sys.argv[1] + '/art-stock.png')

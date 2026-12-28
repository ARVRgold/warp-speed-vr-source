"""coat_quarry3: the third coat of QUARRY LIGHT (demo-arena). Printed, not photographed.

The pit is a record: sixteen paths of light run to the hub under the mirror ball, between them a disco floor of ink-edged tiles that goes from hot
pink through violet and blue to sea green. Round it a printed gravel, then four terraces full of a painted crowd, bright enough that the edge of the
map reads as a shape. The crates are creatures with loudspeakers for eyes, cut from paper. Nothing here has a collider."""
import math


import numpy as np

import coat_ink_o as ink
import coat_print as cp
import coatkit as ck
from coatkit import mf, rgb, smooth, unit

INK, PINK, CREAM, TEAL, GOLD, MINT, CORAL, VIOLET, PLUM, BLUE, WHITE = "#15102a", "#ff2f7c", "#fff0d2", "#18b5a8", "#ffc21f", "#8ff0cc", "#ff7048", "#7a3fd6", "#4a1c6a", "#3b5bf0", "#fffaf0"
BALL = np.array([5.0, 31.0, -5.0])


# ================================================================================================= printed pages
def p_floor():
    """Four by four tiles of 2.5 m. White paper: the zone gives the color."""
    c = cp.Wrap(10, 10, "#1a1236", 102.4, 2, 5, size=(1024, 1024)); r = np.random.default_rng(3)
    for i in range(4):
        for j in range(4):
            x, y = 2.5 * i, 2.5 * j; g = 0.045; a, b = x + g, x + 2.5 - g; e, f = y + g, y + 2.5 - g; k = 0.16; q = [(a + k, e), (b - k, e), (b - k * .3, e + k * .3), (b, e + k), (b, f - k), (b - k * .3, f - k * .3), (b - k, f), (a + k, f), (a + k * .3, f - k * .3), (a, f - k), (a, e + k), (a + k * .3, e + k * .3)]
            odd = (i + j) % 2; base = "#e2dcf2" if odd else "#ffffff"; m = c.mask(q); c.lay(m, base); c.clip = m
            c.dots(lambda X, Y, x=x, y=y: np.clip(((X - x) - (Y - y)) / 2.5 - 0.42, 0, 1) * 0.9, "#c3b9e2" if odd else "#dcd4ee", 0.115, 32)
            c.stroke([(a + 0.13, f - 0.34), (a + 0.13, f - 0.13), (a + 0.34, f - 0.13)], 0.05, "#ffffff" if odd else "#efe9fb", 0.3)
            if (i, j) in ((1, 2), (3, 0)):                                                    # a tile somebody danced too hard on
                p = np.array([a, e + 0.7 + 0.6 * r.random()]); d = [p]
                for s_ in range(6):
                    p = p + [r.uniform(0.18, 0.42), r.uniform(-0.28, 0.30)]; d.append(p)
                c.stroke(d, [0.05, 0.012], "#1a1236", 0.4); c.stroke([d[3], d[3] + [0.1, 0.45]], [0.03, 0.008], "#1a1236", 0.4)
            c.clip = None
    return c.array(0.018, 1)


def heart(x, y, s):
    t = np.linspace(0, 2 * math.pi, 40, endpoint=False); return np.stack([x + s * 16 * np.sin(t) ** 3 / 16, y + s * (13 * np.cos(t) - 5 * np.cos(2 * t) - 2 * np.cos(3 * t) - np.cos(4 * t)) / 16], 1)


def star(x, y, r, n=5, k=0.45, turn=90.0):
    return [(x + (r if i % 2 == 0 else r * k) * math.cos(math.radians(turn) + math.pi * i / n), y + (r if i % 2 == 0 else r * k) * math.sin(math.radians(turn) + math.pi * i / n)) for i in range(2 * n)]


def bolt(x, y, s):
    return [(x + u * s, y + v * s) for u, v in ((-0.10, 0.5), (0.32, 0.5), (0.10, 0.10), (0.36, 0.10), (-0.22, -0.55), (-0.02, -0.08), (-0.30, -0.08))]


ICONS = 12


def p_lit():
    """What glows: a path of light (left quarter, runs on for ever) and twelve lit tiles."""
    K = "#1a1236"; c = cp.Wrap(10, 10, K, 102.4, 2, 9, size=(1024, 1024)); c.wrap = "y"; c.lay(c.mask([(0.07, 0), (2.43, 0), (2.43, 10), (0.07, 10)]), "#ffffff"); c.lay(c.mask([(0.27, 0), (2.23, 0), (2.23, 10), (0.27, 10)]), "#e9e2ea"); c.wrap = "xy"; c.clip = c.mask([(0.27, -1), (2.23, -1), (2.23, 11), (0.27, 11)])
    for k in range(4):
        y = 2.5 * k + 0.5; c.lay(c.mask([(0.27, y), (1.25, y + 0.95), (2.23, y), (2.23, y + 0.75), (1.25, y + 1.70), (0.27, y + 0.75)]), "#ffffff"); c.lay(c.mask([(0.27, y - 0.10), (1.25, y + 0.85), (2.23, y - 0.10), (2.23, y), (1.25, y + 0.95), (0.27, y)]), "#a98fb4")
    c.clip = None; c.wrap = ""; back = [PINK, GOLD, MINT, "#ff6a3c", "#b45cff", "#36d6e6", GOLD, PINK, MINT, "#b45cff", "#ff6a3c", "#36d6e6"]
    for n in range(ICONS):
        x, y = 2.5 * (1 + n % 3), 2.5 * (n // 3); X, Y = x + 1.25, y + 1.25; c.clip = c.mask([(x + .05, y + .05), (x + 2.45, y + .05), (x + 2.45, y + 2.45), (x + .05, y + 2.45)]); b = back[n]; c.lay(c.clip, tuple(1 - (1 - rgb(b)) * 0.38)); q = c.clip; c.clip = c.mask([(x + .19, y + .19), (x + 2.31, y + .19), (x + 2.31, y + 2.31), (x + .19, y + 2.31)]); c.lay(c.clip, b); W = WHITE
        c.rays(X, Y, 12, 0.2, 2.2, tuple(1 - (1 - rgb(b)) * 0.72), n, 0.5); L = 0.07
        if n == 0:                                                                           # skull
            c.fill(ink.smooth([(X - .62, Y + .25), (X - .4, Y + .72), (X, Y + .82), (X + .4, Y + .72), (X + .62, Y + .25), (X + .42, Y - .22), (X + .34, Y - .62), (X - .34, Y - .62), (X - .42, Y - .22)]), W, L, K); [c.disc(X + s * .27, Y + .16, .19, K, 0) for s in (-1, 1)]; c.lay(c.mask([(X, Y - .02), (X + .1, Y - .22), (X - .1, Y - .22)]), K); [c.stroke([(X + s, Y - .60), (X + s, Y - .36)], .045, K) for s in (-.16, 0, .16)]
        elif n == 1:
            c.fill(heart(X, Y, .78), PINK, L, K); c.stroke([(X - .5, Y + .32), (X - .34, Y + .5)], .10, W); c.stroke([(X + .1, Y + .55), (X - .1, Y + .15), (X + .14, Y - .05), (X - .06, Y - .5)], .05, K)
        elif n == 2:
            c.fill(bolt(X, Y, 1.55), VIOLET, L, K)
        elif n == 3:                                                                         # eye
            c.fill(ink.smooth([(X - .95, Y), (X - .45, Y + .5), (X, Y + .6), (X + .45, Y + .5), (X + .95, Y), (X + .45, Y - .5), (X, Y - .6), (X - .45, Y - .5)]), W, L, K); c.disc(X, Y, .42, TEAL, L); c.disc(X, Y, .2, K, 0); c.disc(X + .13, Y + .15, .08, W, 0)
        elif n == 4:
            c.fill(star(X, Y - .05, .95), GOLD, L, K); [c.disc(X + s * .17, Y + .05, .07, K, 0) for s in (-1, 1)]; c.stroke([(X - .2, Y - .2), (X, Y - .3), (X + .2, Y - .2)], .05, K)
        elif n == 5:                                                                         # lips
            c.fill(ink.smooth([(X - .95, Y + .02), (X - .3, Y + .5), (X, Y + .36), (X + .3, Y + .5), (X + .95, Y + .02), (X + .35, Y - .52), (X - .35, Y - .52)]), PINK, L, K); c.fill(ink.smooth([(X - .62, Y + .03), (X, Y + .16), (X + .62, Y + .03), (X, Y - .22)]), K, 0); c.teeth([(X - .4, Y + .10), (X + .4, Y + .10)], 4, .16, W, -1, .02, True, 1)
        elif n == 6:                                                                         # record
            c.disc(X, Y, .92, K, 0); [c.stroke(ink.oval(X, Y, r), .025, "#5b4a86") for r in (.78, .66, .54)]; c.disc(X, Y, .36, PINK, 0); c.disc(X, Y, .08, W, 0)
        elif n == 7:                                                                         # ghost
            c.fill(ink.smooth([(X - .55, Y - .7), (X - .55, Y + .3), (X, Y + .85), (X + .55, Y + .3), (X + .55, Y - .7), (X + .28, Y - .45), (X, Y - .75), (X - .28, Y - .45)]), W, L, K); [c.disc(X + s * .2, Y + .28, .11, K, 0, ry=.17) for s in (-1, 1)]; c.disc(X, Y - .06, .12, K, 0, ry=.16)
        elif n == 8:                                                                         # bat
            c.fill([(X, Y + .1), (X + .14, Y + .42), (X + .2, Y + .2), (X + .95, Y + .5), (X + .82, Y - .12), (X + .55, Y + .0), (X + .38, Y - .3), (X, Y - .5), (X - .38, Y - .3), (X - .55, Y), (X - .82, Y - .12), (X - .95, Y + .5), (X - .2, Y + .2), (X - .14, Y + .42)], PLUM, L, K); [c.disc(X + s * .1, Y + .05, .06, GOLD, 0) for s in (-1, 1)]
        elif n == 9:                                                                         # crossed bones
            for s in (-1, 1):
                for w, cc in ((.30, K), (.19, W)):
                    c.stroke([(X - .55, Y - .55 * s), (X + .55, Y + .55 * s)], w, cc, 0); [c.disc(X + e * .62 + f * .11, Y + e * s * .62 - f * s * .11, .17 + (w - .19) * .5, cc, 0) for e in (-1, 1) for f in (-1, 1)]
        elif n == 10:                                                                        # smile
            c.disc(X, Y, .88, GOLD, L); [c.disc(X + s * .3, Y + .24, .11, K, 0, ry=.2) for s in (-1, 1)]; c.fill(ink.smooth([(X - .55, Y - .08), (X, Y - .2), (X + .55, Y - .08), (X, Y - .66)]), K, 0); c.teeth([(X - .4, Y - .14), (X + .4, Y - .14)], 5, .17, W, -1, .02, True, 2)
        else:                                                                                # rings
            [c.disc(X, Y, r, cc, 0) for r, cc in ((.95, K), (.86, W), (.66, PINK), (.46, W), (.26, K))]
        c.clip = None
    return c.array(0.012, 2)


def p_gravel():
    """Pebbles in three flat tones, ink between them, 5 m."""
    N = 512; r = np.random.default_rng(4); g = 10; s = 5.0 / g; cells = [(i, j) for i in range(g) for j in range(g)]; p = np.array([(i + 0.5 + r.uniform(-.34, .34) + 0.25 * (j % 2), j + 0.5 + r.uniform(-.34, .34)) for i, j in cells]) * s % 5.0; tone = r.integers(0, 3, len(p)); big = r.uniform(0.0, 0.09, len(p)); y, x = (np.mgrid[0:N, 0:N] + 0.5) / N * 5.0
    d1, d2, who = np.full((N, N), 9.0), np.full((N, N), 9.0), np.zeros((N, N), int)
    for k, (a, b) in enumerate(p):
        dx, dy = np.abs(x - a), np.abs(y - b); d = np.hypot(np.minimum(dx, 5 - dx), np.minimum(dy, 5 - dy)) - big[k]; near = d < d1; d2 = np.where(near, d1, np.minimum(d2, d)); who = np.where(near, k, who); d1 = np.where(near, d, d1)
    pal = np.array([rgb("#2fa3a4"), rgb("#4cc0b4"), rgb("#2388a0")]); c = pal[tone[who]]; q = p[who]; hx = (x - q[..., 0] + 2.5) % 5 - 2.5; hy = (y - q[..., 1] + 2.5) % 5 - 2.5; lit = np.clip((-(hx + hy) - 0.10) * 60, 0, 1) * (np.hypot(hx, hy) > 0.085) * (d2 - d1 > 0.10) * (np.hypot(hx, hy) < 0.19); c = c + (lit * 0.09)[..., None]
    e = np.clip((d2 - d1 - 0.035) * 42, 0, 1)[..., None]; return np.clip(rgb("#1c2c52") * (1 - e) + c * e, 0, 1)


def crowd_one(c, kind, x, y, s, col, r, shade):
    """One of the dead who came for the music. Feet at y, about 3 m times s."""
    K = "#123048"; L = 0.17; e = lambda q: [(x + a * s, y + b * s) for a, b in q]; dot = lambda a, b, u, cc=K, v=None: c.disc(x + a * s, y + b * s, u * s, cc, 0, ry=None if v is None else v * s)  # noqa: E731
    arm = lambda q, w=0.34: c.limb(e(q), [w * s, w * s * .8], col, L, ink=K)  # noqa: E731
    if kind == 0:                                                                            # ghost
        c.fill(ink.smooth(e([(-.95, -.6), (-.9, 1.6), (0, 2.75), (.9, 1.6), (.95, -.6)])), col, L, K, shade=(shade, -40, .45, .16)); arm([(-.8, 1.1), (-1.25, 1.6), (-1.3, 2.3)]); arm([(.8, 1.1), (1.25, 1.6), (1.3, 2.3)]); dot(-.33, 1.75, .17, K, .27); dot(.33, 1.75, .17, K, .27); dot(0, 1.12, .2, K, .3)
    elif kind == 1:                                                                          # skeleton
        for a in ([(-.5, 1.1), (-1.15, 1.35), (-1.0, 2.35)], [(.5, 1.1), (1.15, 1.35), (1.0, 2.35)]):
            c.stroke(e(a), .36 * s, K, .1); c.stroke(e(a), .2 * s, col, .1); dot(a[-1][0], a[-1][1] + .1, .26, K); dot(a[-1][0], a[-1][1] + .1, .18, col)
        c.fill(ink.smooth(e([(-.62, -.6), (-.72, 1.0), (0, 1.35), (.72, 1.0), (.62, -.6)])), K, 0); [c.stroke(e([(-.48, .1 + k), (0, .0 + k), (.48, .1 + k)]), .12 * s, col, .15) for k in (.0, .3, .6, .9)]
        c.fill(ink.smooth(e([(-.62, 2.1), (-.4, 2.65), (.0, 2.78), (.4, 2.65), (.62, 2.1), (.38, 1.75), (.3, 1.4), (-.3, 1.4), (-.38, 1.75)])), col, L, K); dot(-.25, 2.1, .18); dot(.25, 2.1, .18); [c.stroke(e([(k, 1.45), (k, 1.62)]), .05 * s, K) for k in (-.14, 0, .14)]
    elif kind == 2:                                                                          # cat
        c.fill(e([(-.85, -.6), (-.95, 1.5), (-.95, 2.7), (-.45, 2.2), (.45, 2.2), (.95, 2.7), (.95, 1.5), (.85, -.6)]), col, L, K, shade=(shade, -40, .45, .16)); [dot(k, 1.65, .24, GOLD) for k in (-.4, .4)]; [dot(k, 1.65, .08, K, .2) for k in (-.4, .4)]; c.fill(e([(-.6, 1.12), (.6, 1.12), (.42, .72), (-.42, .72)]), K, 0); c.teeth(e([(-.55, 1.12), (.55, 1.12)]), 5, .26 * s, CREAM, -1, .03, True, 3)
    elif kind == 3:                                                                          # a hand out of the ground, horns up
        c.limb(e([(0, -.6), (0, 1.2)]), [.85 * s, .95 * s], col, L, ink=K); c.limb(e([(-.36, 1.2), (-.45, 2.7)]), [.34 * s, .28 * s], col, L, ink=K); c.limb(e([(.38, 1.2), (.5, 2.55)]), [.32 * s, .26 * s], col, L, ink=K); c.fill(ink.smooth(e([(-.2, 1.1), (-.2, 1.85), (.22, 1.85), (.24, 1.1)])), col, L, K); c.limb(e([(.45, .8), (.1, 1.25), (-.3, 1.2)]), [.34 * s, .26 * s], col, L, ink=K); c.disc(x, y + .35 * s, .22 * s, CREAM, .06); dot(0, .35, .09)
    elif kind == 4:                                                                          # cyclops with a mohawk
        c.fill(e([(-.3, 2.3), (-.45, 3.0), (-.12, 2.7), (0, 3.2), (.14, 2.7), (.45, 3.0), (.3, 2.3)]), PINK, L, K); c.fill(ink.smooth(e([(-1.0, -.6), (-1.0, 1.5), (0, 2.55), (1.0, 1.5), (1.0, -.6)])), col, L, K, shade=(shade, -40, .45, .16)); c.disc(x, y + 1.6 * s, .5 * s, CREAM, .09); dot(.08, 1.6, .2); c.fill(e([(-.55, .8), (.55, .8), (.4, .45), (-.4, .45)]), K, 0); c.teeth(e([(-.5, .47), (.5, .47)]), 4, .22 * s, CREAM, 1, .03, True, 1)
    else:                                                                                    # two eyes in a hood
        c.fill(ink.smooth(e([(-1.0, -.6), (-.85, 1.3), (-.25, 2.6), (.1, 2.85), (.8, 1.5), (1.0, -.6)])), col, L, K, shade=(shade, -40, .45, .16)); c.fill(ink.smooth(e([(-.5, 1.0), (-.4, 1.75), (0, 2.1), (.45, 1.75), (.52, 1.0), (0, .75)])), K, 0); dot(-.17, 1.45, .13, MINT); dot(.2, 1.45, .13, MINT)


def p_crowd():
    """One terrace of the pit: 32 m long, 8 m up the slope. The dark line at its foot is the contour line of the quarry."""
    c = cp.Wrap(32, 8, "#4cbcb2", 64, 2, 21, size=(2048, 512)); c.wrap = "x"; r = np.random.default_rng(12); K = "#123048"; X = np.linspace(0, 32, 129); wave = lambda a, b, y0: [(x, y0 + a * math.sin(2 * math.pi * x / 32 * b[0] + b[2]) + a * .6 * math.sin(2 * math.pi * x / 32 * b[1] + 2)) for x in X]  # noqa: E731
    c.dots(lambda x, y: np.clip((y - 4.6) / 3.2, 0, 1) * 0.75, "#8be6cf", 0.26, 30); back = "#2f94a0"
    for x in np.arange(0, 32, 2.0):                                                          # the rows behind: only shapes
        x = x + r.uniform(-.3, .3); y = 4.3 + r.uniform(-.3, .5); s = r.uniform(1.0, 1.3); k = r.integers(4); c.fill(ink.smooth([(x - .8 * s, 0), (x - .8 * s, y + .7 * s), (x, y + 1.7 * s), (x + .8 * s, y + .7 * s), (x + .8 * s, 0)]), back, 0)
        if k < 2:
            c.stroke([(x + .7 * s, y), (x + 1.0 * s, y + 1.5 * s), (x + .9 * s, y + 2.3 * s)], .3 * s, back, .1)
        if k == 2:
            c.lay(c.mask([(x - .8 * s, y + .6 * s), (x - .85 * s, y + 2.1 * s), (x - .1 * s, y + 1.4 * s)], [(x + .8 * s, y + .6 * s), (x + .85 * s, y + 2.1 * s), (x + .1 * s, y + 1.4 * s)]), back)
        [c.disc(x + e * .28 * s, y + .9 * s, .10 * s, "#a8f5dd", 0) for e in (-1, 1)]
    pal = [("#e9fff4", "#8bd8c8"), ("#7fdcc8", "#4cb6ae"), ("#5fd0d0", "#36a0ac"), ("#fff0d2", "#d9c8a8"), ("#9fe9c6", "#5fbfa8")]; order = [0, 1, 4, 3, 2, 1, 5, 0, 4]
    for n, kind in enumerate(order):
        x = (n + 0.5) * 32 / len(order) + r.uniform(-.25, .25); a, b = pal[3 if kind == 1 else (n * 2 + 1) % 5 if kind != 0 else 0]; crowd_one(c, kind, x, 1.1 + r.uniform(-.1, .4), r.uniform(1.62, 1.86), rgb(a), r, b)
    lo = wave(.13, (2, 5, 0), .72); c.lay(c.mask(lo + [(32, 0), (0, 0)]), K); c.lay(c.mask(wave(.08, (3, 7, 1), .28) + [(32, 0), (0, 0)]), "#2f94a0"); hi = wave(.10, (2, 5, 1), 7.55); c.lay(c.mask(hi + [(32, 8), (0, 8)]), "#d8fff0"); c.stroke(hi, .10, K, .3); return c.array(0.03, 3)


def p_peaks():
    """The mountains behind the rim as a map prints them: height lines."""
    c = cp.Wrap(40, 40, "#6a45b4", 12.8, 3, 8, size=(512, 512)); X = np.linspace(-2, 42, 177); r = np.random.default_rng(6); tones = ["#6a45b4", "#7a54c4", "#5a3aa2", "#8a63d2"]
    f = lambda k, x: 5.0 * k + 1.1 * math.sin(2 * math.pi * x / 40 + k * 1.9) + .8 * math.sin(2 * math.pi * x / 40 * 2 + k * 2.7) + .45 * math.sin(2 * math.pi * x / 40 * 5 + k)  # noqa: E731
    g = lambda k, x: f(k % 8, x) + 40 * (k // 8)  # noqa: E731
    c.wrap = "x"
    for k in range(-2, 9):
        c.lay(c.mask([(x, g(k, x)) for x in X] + [(x, g(k + 1, x) + .05) for x in X[::-1]]), tones[k % 4])
    for k in range(-1, 9):
        c.stroke([(x, g(k, x)) for x in X[::2]], .55 if k % 4 == 0 else .3, "#2c1a5c", .3)
    return c.array(0.02, 4)


def p_water():
    """Hot pink, in flat waves."""
    c = cp.Wrap(8, 8, "#ff3f8a", 64, 2, 3, size=(512, 512)); r = np.random.default_rng(2)
    for k in range(8):
        y = k + .3; x0 = r.uniform(0, 8); w = r.uniform(2.6, 4.6); q = [(x0 + t * w, y + .16 * math.sin(t * w * 2.6 + k)) for t in np.linspace(0, 1, 24)]; c.stroke(q, .34, "#ff86b4" if k % 2 else "#d91f72", .3, True); c.stroke([(a, b - .24) for a, b in q], .07, INK, .3, True); x0 += 4.4; w *= .6; q = [(x0 + t * w, y + .4 + .14 * math.sin(t * w * 2.6)) for t in np.linspace(0, 1, 18)]; c.stroke(q, .12, "#ffd0e0", .3, True)
    return c.array(0.0)


def pages():
    code = open(__file__).read(); cut = lambda a, b: code[code.index("def " + a):code.index("def " + b)]  # noqa: E731
    return dict(floor=cp.page("disco_tile", p_floor, (1024, 1024), 1.0, cut("p_floor", "heart")), lit=cp.page("lit_tile", p_lit, (1024, 1024), 1.0, cut("heart", "p_gravel"), unshaded=True), gravel=cp.page("print_gravel", p_gravel, (512, 512), 5.0, cut("p_gravel", "crowd_one")), crowd=cp.page("crowd_rock", p_crowd, (2048, 512), 1.0, cut("crowd_one", "p_peaks")),
                peaks=cp.page("peak_rock", p_peaks, (512, 512), 1.0, cut("p_peaks", "p_water")), water=cp.page("creek_print_water", p_water, (512, 512), 8.0, cut("p_water", "pages")),
                toon=cp.page("toon_ramp", lambda: cp.ramp([[(0, "#7a6fa6"), (.40, "#b7acd4"), (.62, "#ffffff")], [(0, "#0c5a6e"), (.40, "#128a8c"), (.66, "#35c2a4"), (.90, "#ff7fae")], [(0, "#a01460"), (.36, "#e0307e"), (.62, "#ff6aa4"), (.84, "#ffc2a0")], [(0, "#4a3a94"), (.36, "#6d5cc4"), (.60, "#9a8cec"), (.84, "#ffb0c4")]], 256, 64), (256, 64), 1.0, "t4"))


# ================================================================================================= the ground
ZONES = [(12.5, "#ff4f9c"), (30.0, "#c65ae0"), (47.5, "#6f74f2"), (60.0, "#35b3dc"), (999.0, "#30c4b0")]


def ground(s, t, H, M, seed=3):
    """The visible ground: hub, tiles, light paths, gravel, terraces, peaks. One mesh cut into pieces, so nothing lies on anything."""
    r = np.random.default_rng(seed); g, _ = ck.terrain_meshes(t, 0.05, 1.7, lambda X, Z: smooth(100, 76, np.hypot(X, Z)), 95.0, None); T = g.P[g.I].astype(float); A = g.N[g.I].astype(float); print("  ground before the cuts: %d triangles" % len(T)); cx, cz = BALL[0], BALL[2]; n16 = 16; step = 2.5; half = math.radians(180 / n16); W2 = 1.25
    flat_r = 83.0; creek = np.array([(-200, -34), (-70, -24), (0, -28), (70, -20), (200, -30)], float); cr = mf.catmull_rom([(x, 0, z) for x, z in creek], 40)[:, [0, 2]]
    away = lambda x, z: np.min(np.hypot(np.asarray(x, float)[..., None] - cr[:, 0], np.asarray(z, float)[..., None] - cr[:, 1]), -1)  # noqa: E731
    low = lambda T: (np.hypot(T[..., 0], T[..., 2]).min(1) < 88) & (T[..., 1].min(1) < 3)  # noqa: E731
    for k in range(n16 // 2):                                                                # seams
        a = 2 * math.pi * k / n16; T, A, _ = cp.cross_line(T, A, (math.cos(a), -math.sin(a)), math.cos(a) * cx - math.sin(a) * cz, low(T))
    phi = lambda c: np.arctan2(c[:, 0] - cx, c[:, 2] - cz) % (2 * math.pi)  # noqa: E731
    sector = np.where(low(T), (phi(T.mean(1)) / (2 * half)).astype(int) % n16, -1); parts = [(T[sector < 0], A[sector < 0])]; tags = [np.zeros((int((sector < 0).sum()), 3), int)]; lit_n = 0; order = r.permutation(ICONS)
    for k in range(n16):
        q = sector == k; T1, A1 = T[q], A[q]; a = (k + 0.5) * 2 * half; d, e = np.array([math.sin(a), math.cos(a)]), np.array([math.cos(a), -math.sin(a)]); c0 = np.array([cx, cz]); ch, sh = math.cos(half), math.sin(half); lines = {}
        rr = lambda T: (T[..., 0] - cx) * d[0] + (T[..., 2] - cz) * d[1]; uu = lambda T: (T[..., 0] - cx) * e[0] + (T[..., 2] - cz) * e[1]  # noqa: E731
        ni, nj = 8, 38; lab = np.zeros((2 * ni, nj), int); U = (np.arange(-ni, ni) + 0.5) * step; J = (np.arange(nj) + 0.5) * step
        for i in range(2 * ni):                                                              # what every tile is: 0 gravel, 1.. zone, 100.. lit
            for j in range(nj):
                p = c0 + d * J[j] + e * U[i]; w = step / 2; m = c0 + np.array([d * (J[j] + v * w) + e * (U[i] + u * w) for u in (-1, 1) for v in (-1, 1)]); cr_ = away(m[:, 0], m[:, 1]).min(); R = np.hypot(m[:, 0], m[:, 1]).max(); hs = H(m[:, 0], m[:, 1])
                if J[j] < 12.5 or cr_ < 11.0 or R > flat_r or np.ptp(hs) > 1.1 or hs.max() > 1.9:
                    continue
                if (cr_ < 13.5 or R > flat_r - 3.0) and r.random() < 0.42:
                    continue
                z = next(n for n, (e_, _c) in enumerate(ZONES) if J[j] + r.normal(0, 1.1) < e_); lab[i, j] = max(1, z)
                full = J[j] - w - (abs(U[i]) + w) / math.tan(half) > (W2 + 0.05) / sh        # whole tiles between the paths only
                if full and r.random() < (0.03 if J[j] < 34 else 0.095):
                    lab[i, j] = 100 + order[lit_n % ICONS]; lit_n += 1
        plen = J[r.integers(26, 30)] + w                                                      # where this path starts
        for sg in (-1, 1):                                                                    # the paths' edges
            nn = sg * e * ch - d * sh; T1, A1, _ = cp.cross_line(T1, A1, nn, float(nn @ c0) - W2, (rr(T1).max(1) > 12) & (rr(T1).min(1) < plen))
        for i in range(2 * ni + 1):
            L = lab[i - 1] if i > 0 else np.zeros(nj, int); R_ = lab[i] if i < 2 * ni else np.zeros(nj, int); diff = L != R_; u0 = (i - ni) * step
            if diff.any():
                a0, a1 = rr(T1).min(1), rr(T1).max(1); hit = np.zeros(len(T1), bool)
                for j in np.flatnonzero(diff):
                    hit |= (a1 > j * step + 1e-3) & (a0 < (j + 1) * step - 1e-3)
                T1, A1, _ = cp.cross_line(T1, A1, e, float(e @ c0) + u0, hit)
        for j in range(4, nj + 1):
            L = lab[:, j - 1]; R_ = lab[:, j] if j < nj else np.zeros(2 * ni, int); diff = L != R_
            if diff.any():
                b0, b1 = uu(T1).min(1), uu(T1).max(1); hit = np.zeros(len(T1), bool)
                for i in np.flatnonzero(diff):
                    hit |= (b1 > (i - ni) * step + 1e-3) & (b0 < (i - ni + 1) * step - 1e-3)
                T1, A1, _ = cp.cross_line(T1, A1, d, float(d @ c0) + j * step, hit)
        for h_ in (3.2, 3.45, 5.6, 8.9, 9.15, 12.2, 12.5):                                    # the label of the record
            T1, A1, _ = cp.cross_line(T1, A1, d, float(d @ c0) + h_, rr(T1).min(1) < 13)
        c = T1.mean(1)[:, None]; R_, U_ = rr(c)[:, 0], uu(c)[:, 0]; i = np.clip((U_ / step).astype(int) + 0, -99, 99); i = np.clip(np.floor(U_ / step).astype(int) + ni, 0, 2 * ni - 1); j = np.clip(np.floor(R_ / step).astype(int), 0, nj - 1); g_ = lab[i, j]; seam = R_ * sh - np.abs(U_) * ch < W2; near = lab[np.clip(i, 0, 2 * ni - 1), j] > 0
        g_ = np.where(seam & near & (R_ > 12.5) & (R_ < plen), 50 + (k + (U_ > 0)) % n16 % 4, g_); g_ = np.where(R_ < 12.5, 200 + np.searchsorted([3.2, 3.45, 5.6, 8.9, 9.15, 12.2], R_), g_); parts.append((T1, A1)); tags.append(np.stack([g_, np.full(len(T1), k + 1), i * 64 + j], 1))
    T, A = np.concatenate([p for p, _ in parts]), np.concatenate([p for _, p in parts]); G = np.concatenate(tags)
    out = (np.hypot(T[..., 0], T[..., 2]).max(1) > 72); FOOT = 1.15                           # terraces: cut at the height of every bench
    for y in (FOOT, 5.5, 11.0, 16.5, 22.0):
        out = (np.hypot(T[..., 0], T[..., 2]).max(1) > 72) & (np.hypot(T[..., 0], T[..., 2]).min(1) < 150); T, A, src = cp.cross_line(T, A, (0.0, 1.0, 0.0), y, out); G = G[src]
    B = np.concatenate([A, np.repeat(G[:, None].astype(float), 3, 1)], 2); T, B = cp.seal(T, B); A, G = B[..., :3], np.round(B[:, 0, 3:]).astype(int); print("  ground after the cuts: %d triangles, %d lit tiles" % (len(T), lit_n))
    c = T.mean(1); rad = np.hypot(c[:, 0], c[:, 2]); wall = (G[:, 0] == 0) & (rad > 73) & (c[:, 1] > FOOT) & (rad < 126); hill = (rad >= 126) & (c[:, 1] > FOOT) | (rad > 150); tag, k = G[:, 0], G[:, 1]; res = {}
    a = (k - 0.5) * 2 * half; d, e = np.stack([np.sin(a), np.cos(a)], 1), np.stack([np.cos(a), -np.sin(a)], 1); X, Z = T[..., 0] - cx, T[..., 2] - cz; R_ = X * d[:, :1] + Z * d[:, 1:]; U_ = X * e[:, :1] + Z * e[:, 1:]; one = lambda q, c_: np.broadcast_to(rgb(c_), (int(q.sum()), 3, 3))  # noqa: E731
    for z in range(1, 10):
        q = tag == z
        if q.any():
            res.setdefault("floor", []).append(cp.soup(T[q], A[q], np.stack([U_[q] / 10, R_[q] / 10], -1), one(q, ZONES[z][1])))
    for z in range(4):                                                                        # paths of light, arrows to the ball
        q = tag == 50 + z
        if q.any():
            side = np.sign(U_[q].mean(1))[:, None]; dist = (R_[q] * math.sin(half) - np.abs(U_[q]) * math.cos(half)); along = R_[q] * math.cos(half) + np.abs(U_[q]) * math.sin(half); u = np.clip(1.25 + side * dist, 0.0, 2.5) / 10; res.setdefault("lit", []).append(cp.soup(T[q], A[q], np.stack([u, -along / 10], -1), one(q, ("#ffd24a", "#ff7fb0", "#8ff0cc", "#ffe9c4")[z])))
    q = (tag >= 100) & (tag < 200)
    if q.any():
        n = tag[q] - 100; i = G[q, 2] // 64; j = G[q, 2] % 64; u = 1 - (U_[q] / step + 8 - i[:, None]); v = 1 - (R_[q] / step - j[:, None]); res.setdefault("lit", []).append(cp.soup(T[q], A[q], np.stack([(1 + (n % 3)[:, None] + np.clip(u, .004, .996)) / 4, ((n // 3)[:, None] + np.clip(v, .004, .996)) / 4], -1), one(q, "#f6f2f6")))
    for z, col in enumerate((GOLD, INK, PINK, CREAM, INK, "#7a3fd6", INK)):
        q = tag == 200 + z
        if q.any():
            res.setdefault("paint", []).append(cp.soup(T[q], A[q], np.zeros((int(q.sum()), 3, 2)), one(q, col)))
    q = (tag == 0) & ~wall & ~hill; res["gravel"] = [cp.soup(T[q], A[q], T[q][..., [0, 2]], one(q, "#ffffff"))]
    th = lambda T: np.arctan2(T[..., 0], T[..., 2])  # noqa: E731
    un = lambda q: (lambda w: w + 2 * math.pi * (w < w.max(1, keepdims=True) - math.pi))(th(T[q])) / (2 * math.pi)  # noqa: E731
    for n, (y0, y1, col) in enumerate(((FOOT, 5.5, "#bccaf0"), (5.5, 11.0, "#d2e2f6"), (11.0, 16.5, "#e8f4fa"), (16.5, 22.0, "#ffffff"), (22.0, 99.0, "#e2fff4"))):
        q = wall & (c[:, 1] >= y0) & (c[:, 1] < y1)
        if q.any():
            v = (T[q][..., 1] - y0) / (y1 - y0) if n < 4 else 0.985 + 0 * T[q][..., 1]; res.setdefault("crowd", []).append(cp.soup(T[q], A[q], np.stack([un(q) * 18 + .37 * n, np.clip(v, .004, .996)], -1), one(q, col)))
    q = hill; res["peaks"] = [cp.soup(T[q], A[q], np.stack([un(q) * 22, T[q][..., 1] / 40], -1), one(q, "#ffffff"))]
    for key, ms in res.items():
        if key != "paint":
            s.add(mf.concat(ms), M[key], collide=None, shadows=False); print("    %-8s %6d" % (key, sum(m.nt for m in ms)))
    return res.get("paint", [])

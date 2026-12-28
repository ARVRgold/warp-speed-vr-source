"""RELAY's last coat outdoors, the printed pages: THE ANTENNA CHART. Everything is drawn here with coat_ink's brushes; nothing is a photograph.

  rings    12 m outward x 12 m around: one signal round a mast (straight, sine, saw, heartbeat), nearly white, the zone gives the color.
           Left and right edge are one straight line, so that the number of repeats may change there and nobody sees it.
  road     12 m along x 6 m across: a ribbon cable that carries three signals
  strata   20 x 10 m of cliff: every layer ends in another wave
  brick, conc, iron, roof    small flat skins for the hall, the bunkers, the masts, the sheds

    python3 coat_relay5_art.py <outdir> [names]"""
import math

import numpy as np

import coat_ink_o as ink
import coat_print as cp

K = "#140b22"
WHITE, WARM, DEEP = "#ffffff", (1.0, 0.74, 0.60), (0.86, 0.44, 0.52)               # what the zone's color is multiplied with: itself, one step warmer, one step deeper. Never gray: gray turns gold into mud
oval, smooth = ink.oval, ink.smooth
RING, ROAD, STRATA = 12.0, (12.0, 6.0), (20.0, 10.0)


def bolt(x, y, s, turn=0.0):
    a = math.radians(turn); return [(x + s * (u * math.cos(a) - v * math.sin(a)), y + s * (u * math.sin(a) + v * math.cos(a))) for u, v in ((-.10, .5), (.32, .5), (.10, .10), (.36, .10), (-.22, -.55), (-.02, -.08), (-.30, -.08))]


def wave(kind, y, amp, n):
    """x offset of a signal at y in 0..1 around, n periods."""
    p = (np.asarray(y, float) * n) % 1
    if kind == "sine":
        return amp * np.sin(2 * math.pi * p)
    if kind == "saw":
        return amp * (np.where(p < .86, p / .86, (1 - p) / .14) * 2 - 1)
    if kind == "square":
        return amp * np.clip(np.sin(2 * math.pi * p) * 14, -1, 1)
    if kind == "tri":
        return amp * (4 * np.abs(p - .5) - 1)
    q = np.interp(p, [0, .30, .36, .42, .47, .53, .59, .65, .71, 1], [0, 0, .28, 0, -.40, 1.0, -.62, 0, .18, 0]); return amp * q                              # a heart


def valve(c, x, y, s, col, back, turn=0.0):
    """A radio tube: glass dome, plate, pins."""
    a = math.radians(turn); T = lambda q: [(x + s * (u * math.cos(a) - v * math.sin(a)), y + s * (u * math.sin(a) + v * math.cos(a))) for u, v in q]      # noqa: E731
    c.fill(T([(-.30, -.32), (-.30, .28)] + [(.30 * math.cos(t), .28 + .24 * math.sin(t)) for t in np.linspace(math.pi, 0, 12)] + [(.30, -.32)]), col, 0); c.fill(T([(-.36, -.52), (.36, -.52), (.36, -.38), (-.36, -.38)]), col, 0)
    [c.stroke(T([(u, -.50), (u, -.74)]), .08 * s, col, 0) for u in (-.2, 0, .2)]; c.fill(T([(-.14, -.16), (.14, -.16), (.14, .20), (-.14, .20)]), back, 0); c.stroke(T([(-.08, -.10), (.08, .02), (-.08, .10), (.06, .16)]), .045 * s, col, 0)


def spiral(c, x, y, s, col, turn=0.0, w=.13):
    t = np.linspace(.4, 4.6 * math.pi, 60); r = s * .5 * t / t[-1]; c.stroke(list(zip(x + r * np.cos(t + turn), y + r * np.sin(t + turn))), [.5 * w * s, w * s], col, .1)


# ================================================================================================= the ground
def p_rings():
    L = RING; c = cp.Wrap(L, L, WHITE, 85.34, 2, 11, size=(1024, 1024)); ys = np.linspace(0, L, 385); t = ys / L; e = {}
    for name, kind, x, amp, n in (("b1", "sine", 3.05, .62, 4), ("b2", "saw", 6.10, .66, 5), ("b3", "heart", 9.25, 1.25, 2)):
        e[name] = x + wave(kind, t, amp, n)
    band = lambda a, b, col: c.lay(c.mask(list(zip(a, ys)) + list(zip(b[::-1], ys[::-1]))), col)                                                          # noqa: E731
    z = np.zeros_like(ys); band(e["b1"], e["b2"], WARM); band(e["b3"], z + L, DEEP)
    c.dots(lambda X, Y: np.clip(.62 - (X % L) / 2.6, 0, .55), WARM, .22, 32)                                                                              # the paper grows darker toward each line
    c.dots(lambda X, Y: np.where((X % L > 3.6) & (X % L < 6.6), np.clip(1 - np.abs(X % L - np.interp(Y % L, ys, e["b2"])) / 1.7, 0, 1) * .55 * (X % L < np.interp(Y % L, ys, e["b2"])), 0), DEEP, .22, 32)
    c.dots(lambda X, Y: np.where(X % L > 9, np.clip((X % L - 9.9) / 2.4, 0, .5), 0), WARM, .22, 32)
    for k in range(5):                                                                          # what the station sends: a row of signs
        y = (k + .5) * L / 5; x = 7.72
        if k == 0:
            c.fill(bolt(x, y, 1.15, -90), DEEP, 0)
        elif k == 1:
            valve(c, x, y, .95, DEEP, WHITE, -90)
        elif k == 2:
            spiral(c, x, y, 1.25, DEEP)
        elif k == 3:
            c.fill([(x + .62 * math.sin(q), y + .62 * math.cos(q) * (.62 if math.cos(q) > 0 else .62)) for q in np.linspace(0, 2 * math.pi, 24)], DEEP, 0); c.disc(x, y, .27, WHITE, 0); c.disc(x, y, .13, DEEP, 0)
        else:
            [c.stroke([(x - .45 + .05 * j + .28 * j * 1 + .30 * math.cos(q) * (1 + .6 * j) - .28 * j, y + .34 * (1 + .9 * j) * math.sin(q)) for q in np.linspace(-1.05, 1.05, 12)], .13, DEEP, .1) for j in (0, 1, 2)]
    for name, w in (("b1", .27), ("b2", .27), ("b3", .25)):                                     # ink under a pale lip, like the clouds overhead
        c.stroke(list(zip(e[name] - .26, ys)), .13, WHITE, .1); c.stroke(list(zip(e[name], ys)), w, K, .22)
    c.stroke([(.26, 0), (.26, L)], .13, WHITE, 0); c.stroke([(0, 0), (0, L)], .34, K, 0)
    r = np.random.default_rng(4)
    for _ in range(26):                                                                         # nicks of the knife, all one way
        x, y = r.uniform(.6, 11.4), r.uniform(0, L); c.stroke([(x, y), (x + .02, y + r.uniform(.2, .5))], .05, DEEP, .2, True)
    return c.array(.012, 3)


def p_road():
    w, h = ROAD; BASE, UPP, HI = "#2c1d6b", "#3d2a8c", "#5a43b4"; c = cp.Wrap(w, h, BASE, 85.34, 2, 4, size=(1024, 512)); c.wrap = "x"; xs = np.linspace(0, w, 385); t = xs / w; m = h / 2
    c.lay(c.mask([(0, m - 1.0), (w, m - 1.0), (w, m + .9), (0, m + .9)]), BASE); c.dots(lambda X, Y: np.clip((np.abs(Y - m) - .7) / 2.4, 0, .6), UPP, .20, 32)
    for y, kind, amp, n, col, lit, wd in ((m - 1.45, "sine", .34, 4, "#ff4f8b", "#ffb0c8", .27), (m - .52, "square", .21, 6, "#23c9c0", "#b4fff0", .17), (m + 1.40, "saw", .36, 5, "#ffc531", "#fff0b0", .27)):
        q = y + wave(kind, t, amp, n); c.stroke(list(zip(xs, q)), wd + .20, K, .08); c.stroke(list(zip(xs, q)), wd, col, .06); c.stroke(list(zip(xs, q + wd * .22)), wd * .20, lit, .3)
    for x in (1.1, 4.6, 8.3, 10.9):
        c.stroke([(x, m + .45), (x + .8, m + .45)], .07, HI, .3, True)
    c.stroke([(0, m - 2.05), (w, m - 2.05)], .10, HI, .1); c.stroke([(0, m + 2.05), (w, m + 2.05)], .10, HI, .1)
    for s in (-1, 1):
        y = m + s * 2.46; c.lay(c.mask([(0, m + s * 2.20), (w, m + s * 2.20), (w, m + s * 3.0), (0, m + s * 3.0)]), K); del y
    return c.array(.012, 5)


# ================================================================================================= the cliff
def p_strata():
    """Shell, layer on layer; the sea reads it like a tape."""
    w, h = STRATA; c = cp.Wrap(w, h, "#17757a", 51.2, 2, 8, size=(1024, 512)); xs = np.linspace(0, w, 513); t = xs / w
    L = [(0.0, "sine", .26, 3, "#12555f", "#0c3f4c"), (2.1, "saw", .30, 7, "#1f9a92", "#157a7a"), (4.5, "heart", .95, 3, "#ff7a55", "#d9503f"), (5.75, "sine", .22, 8, "#0f4a5a", "#0b3646"), (8.0, "tri", .28, 9, "#35b8a4", "#1f9a92")]
    n = len(L); E = [y + wave(k, t, a, m) + .10 * np.sin(2 * math.pi * (2 * t + i * .3)) for i, (y, k, a, m, _, _) in enumerate(L)]
    for i in range(n):
        lo, hi = E[i], E[(i + 1) % n] + (h if i == n - 1 else 0); c.lay(c.mask(list(zip(xs, lo)) + list(zip(xs[::-1], hi[::-1]))), L[i][4])
    for i in range(n):                                                                          # shade under every edge
        hi = E[(i + 1) % n] + (h if i == n - 1 else 0); thick = (L[(i + 1) % n][0] + (h if i == n - 1 else 0)) - L[i][0]
        f = lambda X, Y, hi=hi, thick=thick: np.where((np.interp(X % w, xs, hi) - (Y + (h if False else 0)) > 0) & (np.interp(X % w, xs, hi) - Y < thick * .62), np.clip(.75 - (np.interp(X % w, xs, hi) - Y) / (thick * .62) * .75, 0, .6), 0)                                     # noqa: E731
        c.dots(f, L[i][5], .26, 32)
        if i == n - 1:
            c.dots(lambda X, Y: f(X, Y + h), L[i][5], .26, 32)
    for i in range(n):
        c.stroke(list(zip(xs, E[i] - .20)), .11, ("#7fe0cc", "#7fe0cc", "#ffd9a0", "#7fe0cc", "#c8fff0")[i], .3); c.stroke(list(zip(xs, E[i])), .21, K, .3)
    r = np.random.default_rng(9)
    for _ in range(18):                                                                         # cracks hang from the lines
        i = int(r.integers(0, n)); x = r.uniform(0, w); y = float(np.interp(x, xs, E[i])); s = r.uniform(.4, 1.1); c.stroke([(x, y), (x + .12 * s, y - .5 * s), (x - .06 * s, y - .6 * s), (x + .08 * s, y - 1.0 * s)], [.13, .03], K, .1)
    for x, i, s in ((3.4, 1, .95), (12.8, 3, .85), (17.6, 1, .75), (8.2, 4, .60)):                # fossils
        y = float(np.interp(x, xs, E[i])) + (1.15 if i != 4 else .95); c.disc(x, y, s * .60, L[i][5], 0); spiral(c, x, y, s, K, .4 * x, .11)
    return c.array(.012, 6)


# ================================================================================================= small skins
def p_brick():
    s = 4.5; c = cp.Wrap(s, s, K, 113.8, 2, 3, size=(512, 512)); r = np.random.default_rng(2); rows, cols = 10, 5; bh, bw = s / rows, s / cols; P = ["#ef6a3a", "#f27d42", "#e2543a", "#ef6a3a", "#ff9650"]
    for j in range(rows):
        for i in range(cols):
            x = (i + .5 * (j % 2)) * bw; q = r.uniform(-.012, .012, 8); col = P[int(r.integers(0, len(P)))] if r.random() > .07 else ("#5b3aa8", "#ffd36a")[int(r.random() > .5)]; c.lay(c.mask([(x + .030 + q[0], j * bh + .030 + q[1]), (x + bw - .030 + q[2], j * bh + .030 + q[3]), (x + bw - .030 + q[4], (j + 1) * bh - .030 + q[5]), (x + .030 + q[6], (j + 1) * bh - .030 + q[7])]), col)
            c.stroke([(x + .09, (j + 1) * bh - .085), (x + bw * r.uniform(.35, .8), (j + 1) * bh - .085)], .035, "#ffc08a", .3)
    c.dots(lambda X, Y: np.clip(.42 - ((Y / bh) % 1) * .9, 0, .5), "#b93a35", .075, 32); return c.array(.012, 4)


def p_conc():
    s = 6.0; c = cp.Wrap(s, s, "#e9def6", 85.3, 2, 7, size=(512, 512)); c.lay(c.mask([(0, 0), (s / 2, 0), (s / 2, s / 2), (0, s / 2)]), "#d9caf0"); c.lay(c.mask([(s / 2, s / 2), (s, s / 2), (s, s), (s / 2, s)]), "#d9caf0")
    c.dots(lambda X, Y: np.clip(.50 - ((Y / 3) % 1) * 1.0, 0, .5), "#b09ad8", .16, 32)
    for k in (0, 1):
        c.stroke([(0, 3 * k), (s, 3 * k)], .085, K, .15); c.stroke([(3 * k, 0), (3 * k, s)], .085, K, .15)
    for i in range(2):
        for j in range(2):
            for a, b in ((.35, .35), (2.65, .35), (.35, 2.65), (2.65, 2.65)):
                c.disc(3 * i + a, 3 * j + b, .075, K, 0)
    c.stroke([(1.0, 3), (1.35, 2.3), (1.1, 2.15), (1.6, 1.3)], [.10, .02], K, .1); c.stroke([(4.9, 6), (4.6, 5.2), (4.85, 5.05), (4.5, 4.4)], [.10, .02], K, .1); return c.array(.012, 5)


def p_iron():
    s = 3.0; c = cp.Wrap(s, s, "#ffffff", 85.3, 2, 7, size=(256, 256)); c.dots(lambda X, Y: np.clip(.46 - ((X / 1.5) % 1) * 1.1, 0, .42), "#d9bcd2", .19, 32); return c.array(.01, 5)


def p_roof():
    s = 5.0; c = cp.Wrap(s, s, "#ffffff", 51.2, 2, 7, size=(256, 256))
    for k in range(10):
        c.lay(c.mask([(k * .5 + .27, 0), (k * .5 + .5, 0), (k * .5 + .5, s), (k * .5 + .27, s)]), "#cfb0d4"); c.stroke([(k * .5 + .27, 0), (k * .5 + .27, s)], .05, K, .1)
    return c.array(.01, 5)


PAGES = dict(rings=(p_rings, (1024, 1024)), road=(p_road, (1024, 512)), strata=(p_strata, (1024, 512)), brick=(p_brick, (512, 512)), conc=(p_conc, (512, 512)), iron=(p_iron, (256, 256)), roof=(p_roof, (256, 256)))


def generator(name):
    """For the builder's texture table."""
    from coatkit import tg
    return lambda size=0, seed=0, rev="", **_: tg.out(np.asarray(PAGES[name][0](), float), None, 0.9)


if __name__ == "__main__":
    import os
    import sys
    from PIL import Image
    os.makedirs(sys.argv[1], exist_ok=True)
    for n in sys.argv[2:] or PAGES:
        a = PAGES[n][0](); Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)).save(os.path.join(sys.argv[1], n + ".png")); print(n, a.shape, a.mean((0, 1)).round(2))

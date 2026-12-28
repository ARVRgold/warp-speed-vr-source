"""LAST BERTH's third coat, the printed pages. Everything is drawn here with coat_ink's brushes; nothing is a photograph.

  sand     12 m of beach cut in lino, nearly white (the zone gives the color): waves, bones, shells, a bottle
  road     9 m across, 4.5 m along: black tar with hot cracks and a chain printed down the middle
  plates   9.6 m of ship's side, nearly white: plates, rivets, welds, patches
  corr     4.8 m of corrugated sheet, nearly white
  conc     6 m of poured blocks, nearly white
  wood     4 m of deck planks
  sea      flat waves and what swims in them
  fence    30 x 7.5 m: the long wall is an aquarium nobody should open
  strips   four endless borders, 4 : 1 (teeth, suckers, fins, fishbones)
  faces    four heads, 1 : 1
  pools    four puddles; each one holds something

    python3 coat_berth3_pages.py <outdir> [names]"""
import math

import numpy as np

import coat_ink_o as ink
import coat_print as cp

K = "#140b22"
CREAM, BONE = "#fff3d8", "#ffe9c4"
RED, CORAL, GOLD, TEAL, DEEP, CYAN, INDIGO, PLUM, PINK, LIME = "#f0382e", "#ff6a4a", "#ffc23a", "#1fa39c", "#0f4a5c", "#58f0dc", "#4a3fc0", "#5a2470", "#ff7fae", "#c9f22c"
oval, smooth = ink.oval, ink.smooth


def star(x, y, r, n=5, k=0.45, turn=90.0):
    return [(x + (r if i % 2 == 0 else r * k) * math.cos(math.radians(turn) + math.pi * i / n), y + (r if i % 2 == 0 else r * k) * math.sin(math.radians(turn) + math.pi * i / n)) for i in range(2 * n)]


def fishbone(c, x, y, s, turn, col, back):
    """What the gulls left."""
    a = math.radians(turn); T = lambda q: [(x + s * (u * math.cos(a) - v * math.sin(a)), y + s * (u * math.sin(a) + v * math.cos(a))) for u, v in q]  # noqa: E731
    c.stroke(T([(-.75, 0), (.85, 0)]), .10 * s, col, .1)
    for k in range(6):
        u = -.38 + .20 * k; z = .40 - .045 * k; c.stroke(T([(u + .10, -z), (u, 0), (u + .10, z)]), .07 * s, col, .1)
    c.fill(T([(-1.28, .02), (-1.02, .30), (-.70, .34), (-.60, 0), (-.70, -.34), (-1.02, -.30)]), col, 0); c.fill(T([(.80, 0), (1.25, .40), (1.10, 0), (1.25, -.40)]), col, 0); c.fill(T(oval(-.92, .10, .09, n=14)), back, 0); c.stroke(T([(-1.22, -.08), (-1.0, -.12)]), .04 * s, back, 0)


def shell(c, x, y, s, turn, col, back):
    a = math.radians(turn); T = lambda q: [(x + s * (u * math.cos(a) - v * math.sin(a)), y + s * (u * math.sin(a) + v * math.cos(a))) for u, v in q]  # noqa: E731
    c.fill(T([(-.16, -.42), (.16, -.42), (.12, -.26)] + [(.55 * math.cos(b), -.08 + .52 * math.sin(b)) for b in np.radians(np.linspace(-20, 200, 22))] + [(-.12, -.26)]), col, 0)
    for b in np.radians((35, 62, 90, 118, 145)):
        c.stroke(T([(.05 * math.cos(b), -.22), (.46 * math.cos(b), -.08 + .44 * math.sin(b))]), .055 * s, back, 0)


# ================================================================================================= ground
def p_sand():
    """Waves that swell and die, all one way; the line is a darker print of the same color."""
    L = 12.0; W0, D1, D2 = "#fbf7fa", "#cfa6b4", "#7c5470"; c = cp.Wrap(L, L, W0, 85.34, 2, 5, size=(1024, 1024)); r = np.random.default_rng(3); two = 2 * math.pi / L; x = np.linspace(0, L, 97)
    for k in range(8):                                                                          # broad, then the knife line under it
        y = k * L / 8 + .42 * np.sin(two * x + k * .9) + .18 * np.sin(two * 3 * x + k * 2.1) + .07 * np.sin(two * 7 * x + k); w = .34 + .26 * np.sin(two * (1 + k % 2) * x + k * 1.7); q = list(zip(x, y + w * .5)) + list(zip(x[::-1], (y - w * .5)[::-1])); c.lay(c.mask(q), D1)
        c.stroke(list(zip(x, y - w * .5)), [.05 + .055 * (1 + math.sin(two * 2 * v + k * 2.3)) for v in x], D2, .25); c.stroke(list(zip(x, y + w * .5 + .16)), [.02 + .03 * (1 + math.sin(two * 3 * v + k)) for v in x], "#ffffff", .3)
    c.dots(lambda X, Y: np.clip(.55 - np.abs(((Y * 8 / L - .33 * np.sin(two * X)) % 1) - .80) * 5, 0, .5), D1, .20, 32)
    for x0, y0, s, a in ((3.1, 2.4, .80, 24), (9.3, 8.1, .66, 196)):
        c.disc(x0, y0, 1.18 * s, W0, 0, ry=.62 * s, turn=a); fishbone(c, x0, y0, s, a, D2, W0)
    for x0, y0, s, a in ((6.7, 5.0, .62, 20), (1.2, 7.4, .50, -35), (10.9, 3.6, .54, 60)):
        shell(c, x0, y0, s, a, D2, W0)
    for x0, y0, s, a in ((7.9, 1.0, .40, 10), (4.6, 10.4, .46, 40)):
        c.fill(star(x0, y0, s, 5, .42, a), D2, 0); [c.disc(x0 + .16 * math.cos(b), y0 + .16 * math.sin(b), .035, W0, 0) for b in np.radians(np.arange(5) * 72 + a)]
    q = lambda P, x0=5.3, y0=7.7, a=math.radians(-28): [(x0 + u * math.cos(a) - v * math.sin(a), y0 + u * math.sin(a) + v * math.cos(a)) for u, v in P]  # noqa: E731
    c.fill(q([(-.75, -.24), (.35, -.24), (.55, -.09), (.92, -.09), (.92, .09), (.55, .09), (.35, .24), (-.75, .24)]), D2, 0); c.fill(q([(-.62, -.14), (.24, -.14), (.24, .14), (-.62, .14)]), W0, 0); c.stroke(q([(-.5, -.02), (-.25, .06), (0, -.05), (.14, .03)]), .05, D2, 0)
    for k in range(7):                                                                          # something small walked home sideways
        x0, y0 = 8.4 + .42 * k, 10.9 - .20 * k; [c.stroke([(x0, y0 + s * .16), (x0 + .12, y0 + s * .30)], .06, D2, .2) for s in (-1, 1)]
    return c.array(.012, 3)


ROAD = (9.0, 4.5)                                                                               # across, along


def p_road():
    w, L = ROAD; c = cp.Wrap(w, L, K, 113.8, 2, 4, size=(1024, 512)); c.wrap = "y"; r = np.random.default_rng(6); ys = np.linspace(0, L, 41); two = 2 * math.pi / L; rag = lambda a, s: a + .07 * np.sin(two * 2 * ys + s) + .05 * np.sin(two * 5 * ys + 2 * s)  # noqa: E731
    band = lambda a, s: list(zip(rag(a, s), ys)) + list(zip((w - rag(a, s + 2))[::-1], ys[::-1]))  # noqa: E731
    c.lay(c.mask(band(.18, 0)), CORAL); c.lay(c.mask(band(.36, 1)), K); m = c.mask(band(.46, 1)); c.lay(m, "#ff5a46"); c.clip = m
    n = (7, 4); S = np.array([((i + .5 + r.uniform(-.32, .32)) * w / n[0], (j + .5 + r.uniform(-.32, .32)) * L / n[1]) for i in range(n[0]) for j in range(n[1])]); O = np.concatenate([S + [0, b * L] for b in (-1, 0, 1)])
    for k, p in enumerate(S):                                                                   # plates of tar; what shows between them is hot
        q = [(p[0] - 4, p[1] - 4), (p[0] + 4, p[1] - 4), (p[0] + 4, p[1] + 4), (p[0] - 4, p[1] + 4)]
        for o in O:
            d = o - p; l = np.hypot(*d)
            if 1e-6 < l < 6:
                q = clipped(q, d[0], d[1], d @ ((o + p) / 2) - .048 * l)
        q = np.array(q); mid = q.mean(0); e = []
        for a, b, d in zip(np.roll(q, 1, 0), q, np.roll(q, -1, 0)):
            la, ld = max(np.linalg.norm(a - b), 1e-6), max(np.linalg.norm(d - b), 1e-6); e += [b + (a - b) * min(.16 / la, .4), b + (d - b) * min(.16 / ld, .4)]
        col = ("#33204a", "#3d2757", "#2b1a40", "#46305f")[k % 4]; c.fill(e, col, .05, K); e = np.array(e); inner = mid + (e - mid) * .80; c.stroke([inner[i % len(inner)] for i in range(len(inner) // 2)], [.03, .07, .02], "#6d4f92", .3)
        if k % 5 == 0:
            f = c.clip; c.clip = c.mask(mid + (e - mid) * .93); c.dots(lambda X, Y, mid=mid: np.clip(.6 - np.hypot(X - mid[0] - .3, ((Y - mid[1] + L / 2) % L) - L / 2 + .2) * .8, 0, .5), "#5a3f7c", .15, 32); c.clip = f
    for k in range(3):                                                                          # the anchor chain, one link flat, one on its edge
        y = .75 + 1.5 * k; o1, o2 = smooth([(w / 2 - .40, y - .36), (w / 2, y - .60), (w / 2 + .40, y - .36), (w / 2 + .40, y + .36), (w / 2, y + .60), (w / 2 - .40, y + .36)], 6), smooth([(w / 2 - .19, y - .24), (w / 2, y - .36), (w / 2 + .19, y - .24), (w / 2 + .19, y + .24), (w / 2, y + .36), (w / 2 - .19, y + .24)], 6)
        c.fill(o1, K, .10, K); c.fill(o1, BONE, 0); c.stroke([(w / 2 + .30, y - .32), (w / 2 + .31, y + .30)], .07, "#d99a8c", .3); c.fill(o2, "#33204a", .06, K); c.disc(w / 2, y, .035, K, 0)
    for k in range(3):
        y = 1.5 * k; c.fill([(w / 2 - .10, y - .42), (w / 2 + .10, y - .42), (w / 2 + .10, y + .42), (w / 2 - .10, y + .42)], BONE, .07, K)
    c.clip = None; return c.array(.012, 4)


def clipped(poly, a, b, c):
    """The part of a convex polygon where a x + b y <= c."""
    out = []
    for p, q in zip(poly, list(poly[1:]) + [poly[0]]):
        dp, dq = a * p[0] + b * p[1] - c, a * q[0] + b * q[1] - c
        if dp <= 0:
            out.append(p)
        if dp * dq < 0:
            t = dp / (dp - dq); out.append((p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t))
    return out


# ================================================================================================= skins, nearly white: the vertex color prints them
def p_plates():
    """A ship's side: big sheets, no two seams in a row, so it can never be taken for bricks."""
    L = 12.8; m0 = 3.2; c = cp.Wrap(L, L, K, 80.0, 2, 8, size=(1024, 1024)); r = np.random.default_rng(5); dark = "#a98fb4"; mid = "#d3c5da"; e = .05
    S = dict(A=(3, 0, 2, 1, "#ffffff"), B=(2, 0, 1, 2, "#ece4ee"), C=(1, 0, 1, 1, "#d8cbdc"), D=(0, 1, 1, 2, "#f7f2f6"), E=(1, 1, 1, 1, "#ffffff"), F=(3, 1, 1, 2, "#d8cbdc"), G=(1, 2, 2, 1, "#f7f2f6"), H=(0, 3, 2, 1, "#ece4ee"), I=(2, 3, 2, 1, "#ffffff"))
    for n, (i, j, w, h, tone) in S.items():
        x, y, W, H = i * m0, j * m0, w * m0, h * m0; m = c.mask([(x + e, y + e), (x + W - e, y + e), (x + W - e, y + H - e), (x + e, y + H - e)]); c.lay(m, tone); c.clip = m
        if n in "ADGI":                                                                         # shade that runs out in dots
            c.dots(lambda X, Y, y=y, H=H: np.clip(.74 - ((Y - y) % L) / 2.3, 0, .7), dark, .20, 32)
        if n in "CH":
            [c.stroke([(x + t, y - .1), (x + t + 1.8, y + H + .1)], .17, "#c7b5cd" if n == "C" else mid, .2) for t in np.arange(-1.8, W, .62)]
        if n in "AHFE":                                                                         # rust ran down here
            for t in r.uniform(.4, W - .4, 3 if w < 2 else 4):
                z = r.uniform(1.0, 2.3); c.fill([(x + t - .15, y + H), (x + t + .15, y + H), (x + t + .09, y + H - z * .7), (x + t, y + H - z), (x + t - .09, y + H - z * .7)], dark, 0)
        c.clip = None
        for t in np.arange(.36, W - .2, .62):
            [c.disc(x + t, y + b, .062, K, 0) for b in (.22, H - .22)]
        for t in np.arange(.98, H - .7, .62):
            [c.disc(x + b, y + t, .062, K, 0) for b in (.22, W - .22)]
    def patch(u, v, a, w, h, col):                                                              # sewn on with a welding torch
        T = lambda P: [(u + p * math.cos(a) - q_ * math.sin(a), v + p * math.sin(a) + q_ * math.cos(a)) for p, q_ in P]  # noqa: E731
        c.fill(T([(-w, -h), (w, -h), (w, h), (-w, h)]), col, .085, K); [c.stroke(T([(t - .07, s * h - .17), (t + .07, s * h + .17)]), .075, K, .1) for t in np.linspace(-w + .22, w - .22, 6) for s in (-1, 1)]; [c.stroke(T([(s * w - .17, t), (s * w + .17, t + .06)]), .075, K, .1) for s in (-1, 1) for t in np.linspace(-h + .22, h - .22, 3)]
    patch(1.6, 6.5, .10, 1.02, .82, "#cdbcd2"); patch(5.6, 8.1, -.12, 1.15, .70, "#ffffff"); patch(11.0, 11.2, .07, .95, .72, "#d8cbdc")
    u, v = 8.0, 3.0; c.stroke([(u, v + 1.5), (u, v - 1.3)], .24, dark, 0); c.stroke([(u - .78, v + .85), (u + .78, v + .85)], .22, dark, 0); c.stroke(oval(u, v - .05, 1.15, 1.25, 0, 26, 200, 340), .24, dark, 0); c.disc(u, v + 1.8, .32, dark, 0); c.disc(u, v + 1.8, .14, "#ece4ee", 0)  # the anchor
    u, v = 4.8, 4.9; c.disc(u, v, .80, dark, 0); c.fill([(u - .46, v - .5), (u + .46, v - .5), (u + .40, v - 1.05), (u - .40, v - 1.05)], dark, 0); [c.disc(u + s * .31, v + .08, .22, "#ffffff", 0) for s in (-1, 1)]; [c.stroke([(u + t, v - 1.08), (u + t, v - .66)], .08, "#ffffff", 0) for t in (-.2, 0, .2)]  # the welder was here
    u, v = 11.2, 6.6; c.disc(u, v, .98, "#ffffff", .10); c.disc(u, v, .66, K, 0); [c.fill([(u + s * .28 - .20, v), (u + s * .28, v + .16), (u + s * .28 + .20, v), (u + s * .28, v - .14)], "#ffffff", 0) for s in (-1, 1)]; [c.disc(u + s * .28, v, .07, K, 0) for s in (-1, 1)]; [c.disc(u + .82 * math.cos(t), v + .82 * math.sin(t), .06, K, 0) for t in np.arange(8) * math.pi / 4]  # somebody looks out
    return c.array(.012, 5)


def p_corr():
    L = 4.8; c = cp.Wrap(L, L, "#ffffff", 106.7, 2, 9, size=(512, 512)); r = np.random.default_rng(3)
    for i in range(12):
        x = i * .4; c.lay(c.mask([(x, 0), (x + .16, 0), (x + .16, L), (x, L)]), "#cbb8d2"); c.stroke([(x, y) for y in np.linspace(0, L, 13)], [r.uniform(.035, .075) for _ in range(12)] + [.05], K, .2)
        if i % 3 == 1:
            z = r.uniform(.8, 2.0); y = 2.4 * (i % 2) + 2.36; c.fill([(x + .20, y), (x + .36, y), (x + .33, y - z * .8), (x + .28, y - z), (x + .23, y - z * .8)], "#a98fb4", 0)
    for y in (0, 2.4):
        c.lay(c.mask([(0, y - .035), (L, y - .035), (L, y + .035), (0, y + .035)]), K); [c.disc(.28 + .4 * i, y + .16, .05, K, 0) for i in range(0, 12, 2)]
    return c.array(.012, 6)


def p_conc():
    L = 6.0; c = cp.Wrap(L, L, K, 85.3, 2, 9, size=(512, 512)); r = np.random.default_rng(8); two = 2 * math.pi / L
    for j in range(3):
        for i in range(2):
            x, y = 3 * i + 1.5 * (j % 2), 2 * j; q = smooth([(x + .06, y + .16), (x + .16, y + .06), (x + 1.5, y + .045 + .03 * (i - .5)), (x + 2.84, y + .06), (x + 2.94, y + .16), (x + 2.955, y + 1.0), (x + 2.94, y + 1.84), (x + 2.84, y + 1.94), (x + 1.5, y + 1.955), (x + .16, y + 1.94), (x + .06, y + 1.84), (x + .045, y + 1.0)], 5); m = c.mask(q); c.lay(m, ("#ffffff", "#eee6f2", "#f8f4f9", "#e0d5e6", "#ffffff", "#f1eaf4")[2 * j + i]); c.clip = m
            c.dots(lambda X, Y, y=y: np.clip(.62 - ((Y - y) % L) * .62, 0, .6), "#bfaccb", .16, 32)
            if (i + j) % 2 == 0:                                                                # a crack that thought better of it
                p = [(x + r.uniform(.6, 1.6), y + 2)]; [p.append((p[-1][0] + r.uniform(-.1, .34), p[-1][1] - r.uniform(.22, .40))) for _ in range(4)]; c.stroke(p, [.085, .06, .012], K, .3); c.stroke([p[2], (p[2][0] - .36, p[2][1] - .16)], [.05, .01], K, .3)
            for _ in range(4):
                c.disc(x + r.uniform(.3, 2.7), y + r.uniform(.3, 1.7), r.uniform(.035, .08), "#a98fb4", 0)
            c.clip = None
    return c.array(.012, 7)


def p_wood():
    L = 4.0; c = cp.Wrap(L, L, K, 128, 2, 6, size=(512, 512)); r = np.random.default_rng(6); n = 7; ys = np.linspace(0, L, 33); two = 2 * math.pi / L
    for k in range(n):
        x0, x1 = k * L / n + .022, (k + 1) * L / n - .022; q = [(x0, 0), (x1, 0), (x1, L), (x0, L)]; col, dk = (("#f0924e", "#c4602f"), ("#ffab66", "#d8743c"), ("#e27a40", "#b04f2a"), ("#f7a05a", "#cc6a34"))[k % 4]; m = c.mask(q); c.lay(m, col); c.clip = m
        for g in range(4):
            u, y0, ln = r.uniform(x0 + .05, x1 - .05), r.uniform(0, L), r.uniform(.6, 1.7); c.stroke([(u + .03 * math.sin(two * t + g), t) for t in np.linspace(y0, y0 + ln, 8)], [.010, .045, .010], dk, .3)
        c.stroke([(x0 + .06, t) for t in ys], .045, "#ffd09a", .6); y = r.uniform(0, L); c.lay(c.mask([(x0 - .1, y - .025), (x1 + .1, y - .025), (x1 + .1, y + .025), (x0 - .1, y + .025)]), K); [c.disc((x0 + x1) / 2 + s * .14, y + t, .032, K, 0) for s in (-1, 1) for t in (-.12, .12)]; c.clip = None
    c.disc(1.42, 1.15, .15, K, 0, ry=.21); c.disc(1.42, 1.15, .10, "#ffd09a", 0, ry=.15); c.disc(1.42, 1.15, .045, K, 0, ry=.09)
    return c.array(.012, 8)


def p_sea():
    c = cp.Wrap(10, 10, "#10788a", 51.2, 2, 3, size=(512, 512)); r = np.random.default_rng(5)
    for k in range(9):
        y = k * 10 / 9 + .3; x0 = r.uniform(0, 10); w = r.uniform(3.4, 6.0); q = [(x0 + t * w, y + .20 * math.sin(t * w * 2.2 + k)) for t in np.linspace(0, 1, 28)]; c.stroke(q, .42, "#19a3a6" if k % 2 else "#0c5a72", .2, True); c.stroke([(a, b - .24) for a, b in q], .09, K, .3, True)
    for k in range(5):
        x, y = r.uniform(0, 10, 2); c.stroke([(x, y), (x + .35, y + .10), (x + .8, y)], [.03, .09, .03], CYAN, .1)
    for x, y, f in ((2.6, 6.4, 1), (7.8, 2.0, -1)):                                              # fins
        c.fill(smooth([(x - .75 * f, y), (x + .10 * f, y + .95), (x + .16 * f, y + .35), (x + .55 * f, y)], 6), K, 0); c.stroke([(x - 1.1 * f, y - .06), (x + 1.0 * f, y - .06)], [.02, .12, .02], CYAN, .2)
    return c.array(0.0)


# ================================================================================================= the long wall
def p_fence():
    """30 m of aquarium glass. Everybody in it is looking at you."""
    w, h = 30.0, 7.5; c = cp.Wrap(w, h, "#0f5464", 68.27, 2, 5, size=(2048, 512)); c.wrap = "x"; c.line = .15; r = np.random.default_rng(12); x = np.linspace(0, w, 121); two = 2 * math.pi / w; L = .16
    c.dots(lambda X, Y: np.clip(.95 - Y / 4.6, 0, .85), "#0a3444", .42, 32)
    for k in range(7):                                                                          # light that comes down from the top
        u = k * w / 7 + 1.0; c.lay(c.mask([(u, h), (u + 1.5, h), (u - .3, 0), (u - 2.8, 0)]), "#177184")
    for k in range(9):                                                                          # weed
        u = k * w / 9 + r.uniform(-.8, .8); z = r.uniform(1.2, 2.6); c.stroke([(u + .28 * math.sin(t * 5 + k), t * z) for t in np.linspace(0, 1, 9)], [.42, .34, .08], K, .2); c.stroke([(u + .28 * math.sin(t * 5 + k), t * z) for t in np.linspace(0, .94, 9)], [.22, .16, .03], "#1fa36c", .2)
    # a big fish with a small opinion
    X, Y = 4.4, 3.6; c.fill([(X + 2.5, Y), (X + 4.3, Y + 1.5), (X + 3.8, Y), (X + 4.3, Y - 1.5)], RED, L, K); c.fill(smooth([(X - 3.1, Y - .5), (X - 2.3, Y + 1.5), (X, Y + 2.3), (X + 2.0, Y + 1.2), (X + 2.9, Y), (X + 2.0, Y - 1.3), (X, Y - 2.2), (X - 2.2, Y - 1.7)]), RED, L, K, shade=("#a51c3c", -70, .55, .22))
    c.fill([(X - .4, Y + 2.1), (X + .5, Y + 3.3), (X + 1.7, Y + 1.5)], RED, L, K); c.fill(smooth([(X - 3.0, Y - .35), (X - 1.6, Y - .1), (X - .3, Y - .55), (X - 1.5, Y - 1.65), (X - 2.4, Y - 1.45)]), K, 0); c.teeth([(X - 2.9, Y - .35), (X - 1.6, Y - .12), (X - .5, Y - .5)], 6, .52, CREAM, -1, .07, True, 3); c.teeth([(X - .6, Y - .75), (X - 1.6, Y - 1.55), (X - 2.6, Y - 1.35)], 5, .48, CREAM, -1, .07, True, 5); c.eye(X - 1.35, Y + .75, .58, GOLD, (-.4, -.2), .25, CREAM, lidc="#a51c3c")
    # a diver who stayed
    X, Y = 11.9, 3.4; c.disc(X, Y, 2.35, GOLD, L, shade=("#e07a2c", -50, .5, .22)); c.fill([(X - 1.9, Y - 2.3), (X + 1.9, Y - 2.3), (X + 2.5, -.3), (X - 2.5, -.3)], GOLD, L, K); [c.disc(X + t, Y - 2.75, .17, K, 0) for t in (-1.5, -.75, 0, .75, 1.5)]
    c.disc(X, Y + .1, 1.62, K, 0); c.disc(X, Y + .1, 1.42, "#0a3444", 0); c.fill(smooth([(X - .95, Y + .35), (X - .7, Y + 1.1), (X, Y + 1.32), (X + .7, Y + 1.1), (X + .95, Y + .35), (X + .62, Y - .22), (X + .55, Y - .85), (X - .55, Y - .85), (X - .62, Y - .22)]), CREAM, .11, K); [c.disc(X + s * .40, Y + .38, .27, K, 0) for s in (-1, 1)]; [c.disc(X + s * .40, Y + .38, .09, CYAN, 0) for s in (-1, 1)]; c.fill([(X, Y + .10), (X - .13, Y - .15), (X + .13, Y - .15)], K, 0); [c.stroke([(X + t, Y - .80), (X + t, Y - .42)], .07, K, 0) for t in (-.28, 0, .28)]; [c.disc(X + s * 2.45, Y + .2, .52, RED, .12) for s in (-1, 1)]
    # the eye of something that does not fit in here
    X, Y = 18.6, 3.7; c.fill(smooth([(X - 3.0, Y), (X - 1.6, Y + 2.0), (X, Y + 2.7), (X + 1.6, Y + 2.0), (X + 3.0, Y), (X + 1.6, Y - 2.0), (X, Y - 2.6), (X - 1.6, Y - 2.0)]), "#7a3fd0", L, K, shade=("#4f2596", -60, .55, .22)); c.disc(X, Y, 1.75, CREAM, .14); c.disc(X, Y, 1.28, GOLD, .10); c.rays(X, Y, 16, .5, 1.2, "#ff8a2c", 3, .5); c.fill(smooth([(X - .95, Y), (X - .5, Y + .38), (X, Y + .22), (X + .5, Y + .38), (X + .95, Y), (X + .5, Y - .38), (X, Y - .22), (X - .5, Y - .38)]), K, 0); c.disc(X + .55, Y + .75, .22, "#ffffff", 0)
    for s in (-1, 1):
        [c.disc(X + s * (1.95 + .32 * k), Y + t, .19 - .03 * k, PINK, .06) for k, t in ((0, 1.05), (1, .55), (0, -1.05), (1, -.55))]
    # two arms and a hat
    X = 25.6; Y = 2.7
    for s, col in ((-1, CORAL), (1, CORAL)):
        P = [(X + s * 1.1, -.4), (X + s * 2.4, 1.3), (X + s * 2.0, 3.2), (X + s * 2.9, 4.9), (X + s * 2.2, 6.1), (X + s * 1.5, 5.4), (X + s * 1.9, 4.9)]; q = c.limb(smooth(P, 8, False), [.85, .72, .55, .42, .30, .20, .10], col, L)
        S = smooth(P, 8, False); [c.disc(S[i][0] - s * (.30 - .004 * i), S[i][1], max(.07, .20 - .003 * i), CREAM, .05) for i in range(5, 36, 4)]
    c.fill(smooth([(X - 1.5, Y - .9), (X - 1.6, Y + .8), (X - 1.0, Y + 2.1), (X, Y + 2.5), (X + 1.0, Y + 2.1), (X + 1.6, Y + .8), (X + 1.5, Y - .9), (X, Y - 1.5)]), CORAL, L, K, shade=("#c23a52", -60, .5, .22)); [c.eye(X + s * .62, Y + .55, .46, LIME, (-.3 * s, .1), .30, CREAM, lidc="#c23a52") for s in (-1, 1)]; c.stroke([(X - .55, Y - .45), (X, Y - .66), (X + .55, Y - .45)], .14, K, .2)
    c.fill([(X - 1.5, Y + 2.05), (X + 1.5, Y + 2.05), (X + 1.5, Y + 2.42), (X - 1.5, Y + 2.42)], K, 0); c.fill([(X - .95, Y + 2.4), (X + .95, Y + 2.4), (X + 1.05, Y + 3.9), (X - 1.05, Y + 3.9)], K, 0); c.fill([(X - .96, Y + 2.55), (X + .96, Y + 2.55), (X + .99, Y + 2.95), (X - .99, Y + 2.95)], RED, 0)
    for k in range(22):                                                                         # bubbles
        u, v = r.uniform(0, w), r.uniform(.6, 6.8); z = r.uniform(.09, .24); c.disc(u, v, z, "#58c8c8", .06) if min(abs(u - q_) for q_ in (4.4, 11.9, 18.6, 25.6)) > 2.6 else None
    c.lay(c.mask([(0, h - .42), (w, h - .42), (w, h), (0, h)]), K); [c.disc(.6 + 1.2 * k, h - .21, .10, BONE, 0) for k in range(25)]; c.lay(c.mask([(0, 0), (w, 0), (w, .22), (0, .22)]), K)
    return c.array(.012, 9)


# ================================================================================================= borders, 4 : 1
def _strip(back, seed):
    c = cp.Wrap(4, 1, back, 256, 2, seed, size=(1024, 256)); c.wrap = "x"; c.line = .035; return c


def s_teeth():
    """The sea wall has gums."""
    c = _strip("#d8283c", 1); c.dots(lambda X, Y: np.clip((Y - .55) * 1.6, 0, .6), "#a5163a", .10); c.lay(c.mask([(0, .10), (4, .10), (4, .62), (0, .62)]), K); r = np.random.default_rng(3)
    for k in range(8):
        x = .5 * k; w = .5; h = (.42, .50, .38, .47, .52, .40, .49, .44)[k]; q = [(x + .02, .80), (x + w * .5, .86), (x + w - .02, .80), (x + w - .04, .80 - h * .7), (x + w * .62, .80 - h), (x + w * .36, .80 - h * .96), (x + .04, .80 - h * .7)]; c.fill(smooth(q, 5), GOLD if k == 4 else CREAM, .035, K, shade=("#e8b8a8", -100, .4, .055)); c.stroke([(x + .12, .70), (x + .12, .80 - h * .55)], .025, "#ffffff", 0)
        q = [(x + .27, .06), (x + .73, .06), (x + .70, .16 + .10 * (k % 2)), (x + .56, .24 + .12 * (k % 2)), (x + .40, .22 + .12 * (k % 2)), (x + .30, .14 + .10 * (k % 2))]; c.fill(smooth(q, 5), CREAM, .035, K)
        if k == 6:
            c.stroke([(x + .30, .78), (x + .22, .62), (x + .32, .52), (x + .24, .40)], .022, K, .2)
    c.lay(c.mask([(0, 0), (4, 0), (4, .07), (0, .07)]), "#d8283c"); c.lay(c.mask([(0, .94), (4, .94), (4, 1), (0, 1)]), K); return c


def s_arm():
    """An arm that goes on and on."""
    c = _strip(K, 2); x = np.linspace(0, 4, 81); two = math.pi / 2; t, b = .90 + .035 * np.sin(two * 3 * x), .10 + .035 * np.sin(two * 2 * x + 1); c.lay(c.mask(list(zip(x, b)) + list(zip(x[::-1], t[::-1]))), TEAL); m = c.mask(list(zip(x, np.full(81, .56) + .03 * np.sin(two * 5 * x))) + list(zip(x[::-1], t[::-1]))); c.lay(m, "#14707e")
    for k in range(32):
        u = k * .125; c.fill([(u, .57), (u + .05, .57), (u + .015, .40 + .05 * (k % 3))], "#14707e", 0)
    for k in range(8):
        u = .25 + .5 * k; z = .195 if k % 2 else .165; c.disc(u, .33, z, CREAM, .035); c.disc(u, .33, z * .60, RED if k == 5 else CORAL, .028); c.disc(u, .33, z * .24, K, 0)
    for k in range(10):
        c.disc(.2 + .4 * k, .76 + .04 * (k % 2), .045 + .02 * (k % 3), "#58d8c8", 0)
    return c


def s_fins():
    c = _strip("#ff8a4a", 3); c.rays(2, .2, 26, .1, 4.2, "#ffb35c", 2, .5)
    for k in range(4):
        x = .55 + k; z = (.56, .44, .62, .40)[k]; c.fill(smooth([(x - .34, .26), (x - .06, .26 + z * .75), (x + .14, .26 + z), (x + .10, .26 + z * .45), (x + .30, .26)], 6), INDIGO, .035, K, shade=("#2c2288", -20, .5, .06))
        if k == 2:
            c.stroke([(x - .02, .66), (x + .06, .60)], .03, CREAM, 0); c.stroke([(x + .05, .68), (x, .58)], .03, CREAM, 0)
    for j, (col, y) in enumerate((("#19a3a6", .34), ("#10788a", .20))):
        xs = np.linspace(0, 4, 81); w = y + .055 * np.sin(math.pi / 2 * (6 + j) * xs + j * 2); c.lay(c.mask(list(zip(xs, w)) + [(4, -.1), (0, -.1)]), col); c.stroke(list(zip(xs, w)), .04, K, .2)
    c.lay(c.mask([(0, .95), (4, .95), (4, 1), (0, 1)]), K); c.lay(c.mask([(0, 0), (4, 0), (4, .04), (0, .04)]), K); return c


def s_bones():
    c = _strip(INDIGO, 4); c.dots(lambda X, Y: np.clip(.55 - Y, 0, .5), "#2f2690", .10)
    fishbone(c, .98, .52, .62, 0, CREAM, INDIGO); fishbone(c, 2.98, .50, .56, 180, GOLD, INDIGO)
    for x in (2.0, 3.98):
        c.disc(x, .54, .17, CREAM, .03); c.fill([(x - .10, .44), (x + .10, .44), (x + .08, .26), (x - .08, .26)], CREAM, .025, K); [c.disc(x + s * .065, .55, .045, K, 0) for s in (-1, 1)]; [c.stroke([(x + t, .28), (x + t, .38)], .02, K, 0) for t in (-.035, .035)]
    c.lay(c.mask([(0, .94), (4, .94), (4, 1), (0, 1)]), K); c.lay(c.mask([(0, 0), (4, 0), (4, .06), (0, .06)]), K); return c


STRIPS = [s_teeth, s_arm, s_fins, s_bones]


def p_strips():
    return np.concatenate([f().array(.012, 20 + k) for k, f in enumerate(STRIPS)][::-1], 0)


# ================================================================================================= heads, one unit square each
def _head(c, back, ray, seed):
    c.lay(c.mask([(0, 0), (1, 0), (1, 1), (0, 1)]), K); m = c.mask([(.04, .04), (.96, .04), (.96, .96), (.04, .96)]); c.lay(m, back); c.clip = m; c.rays(.5, .48, 14, .1, 1.0, ray, seed, .5)


def h_crab(c):
    _head(c, INDIGO, "#5d52d8", 1); L = .026
    for s in (-1, 1):
        c.stroke([(.5 + s * .26, .40), (.5 + s * .40, .52), (.5 + s * .37, .66)], .085, K, 0); c.stroke([(.5 + s * .26, .40), (.5 + s * .40, .52), (.5 + s * .37, .66)], .045, RED, 0)
        c.fill(smooth([(.5 + s * .37, .62), (.5 + s * .47, .74), (.5 + s * .41, .90), (.5 + s * .37, .80), (.5 + s * .29, .90), (.5 + s * .24, .74)]), RED, L, K); [c.stroke([(.5 + s * .24, .30 - .06 * j), (.5 + s * .42, .26 - .08 * j)], .035, K, 0) for j in range(3)]
        c.stroke([(.5 + s * .12, .52), (.5 + s * .13, .70)], .035, K, 0); c.disc(.5 + s * .13, .73, .078, CREAM, .02); c.disc(.5 + s * .115, .73, .032, K, 0)
    c.fill(smooth([(.16, .40), (.24, .56), (.5, .61), (.76, .56), (.84, .40), (.70, .22), (.5, .16), (.30, .22)]), RED, L, K, shade=("#a51c3c", -70, .55, .05)); c.fill(smooth([(.32, .41), (.5, .37), (.68, .41), (.58, .27), (.5, .25), (.42, .27)]), K, 0); c.teeth([(.35, .398), (.5, .365), (.65, .398)], 6, .055, CREAM, -1, .008, True, 2)


def h_gull(c):
    """The gull with one eye and no manners."""
    _head(c, CORAL, "#ff8f62", 2); L = .026
    for k in range(4):
        x = .40 + .07 * k; c.fill([(x - .05, .76), (x + .01, .95 - .02 * k), (x + .06, .76)], (LIME, PINK, LIME, PINK)[k], .018, K)
    c.fill(smooth([(.18, .04), (.20, .42), (.26, .70), (.46, .81), (.66, .74), (.74, .52), (.70, .30), (.76, .04)]), CREAM, L, K, shade=("#d9c3cc", -140, .4, .05)); c.fill([(.60, .58), (.95, .52), (.90, .43), (.60, .42)], GOLD, L, K); c.fill([(.60, .43), (.86, .41), (.80, .33), (.60, .34)], "#ff9a2c", L, K); c.fill([(.88, .455), (.95, .52), (.95, .40)], RED, .014, K)
    c.disc(.46, .60, .105, K, 0); c.stroke([(.22, .74), (.70, .50)], .03, K, 0); c.stroke([(.40, .60), (.52, .60)], .018, CREAM, 0); c.disc(.66, .61, .055, CREAM, .018); c.disc(.675, .61, .022, K, 0); c.stroke([(.60, .69), (.73, .65)], .03, K, 0); [c.stroke([(.30, .30 - .07 * j), (.40, .27 - .07 * j), (.50, .30 - .07 * j)], .018, K, .1) for j in range(3)]


def h_puffer(c):
    _head(c, TEAL, "#36c2b6", 3); L = .026
    c.fill(ink.jag(oval(.5, .47, .325), .10, .115, 3, .5), GOLD, L, K); c.disc(.5, .47, .30, GOLD, 0); c.dots(lambda X, Y: np.where(np.hypot(X - .5, Y - .47) < .29, np.clip(.75 - Y * 1.3, 0, .6), 0), "#ff8a2c", .05)
    for s in (-1, 1):
        c.disc(.5 + s * .165, .60, .115, CREAM, .022); c.disc(.5 + s * .135, .59, .048, K, 0); c.stroke([(.5 + s * .06, .735), (.5 + s * .27, .70)], .034, K, 0); c.disc(.5 + s * .24, .42, .04, PINK, 0)
    c.fill(smooth([(.38, .36), (.5, .42), (.62, .36), (.5, .27)]), PINK, L, K); c.disc(.5, .345, .040, K, 0); [c.disc(x, y, z, "#bff5ea", .012) for x, y, z in ((.80, .84, .035), (.87, .74, .022), (.76, .91, .018))]


def h_skull(c):
    """The captain. He went down with it, and then he came back up."""
    _head(c, "#7a3fd0", "#9560e8", 4); L = .026
    c.stroke([(.12, .14), (.88, .38)], .085, K, 0); c.stroke([(.12, .14), (.88, .38)], .045, BONE, 0); c.stroke([(.88, .14), (.12, .38)], .085, K, 0); c.stroke([(.88, .14), (.12, .38)], .045, BONE, 0)
    c.fill(smooth([(.18, .52), (.25, .72), (.5, .80), (.75, .72), (.82, .52), (.70, .36), (.66, .17), (.34, .17), (.30, .36)]), CREAM, L, K, shade=("#d9c0c8", -40, .4, .05)); c.disc(.365, .50, .105, K, 0); c.disc(.635, .50, .105, K, 0); c.disc(.365, .50, .040, CYAN, 0); c.disc(.635, .50, .040, CYAN, 0); c.fill([(.5, .42), (.455, .34), (.545, .34)], K, 0); c.stroke([(.35, .265), (.65, .265)], .02, K); [c.stroke([(x, .19), (x, .335)], .02, K) for x in (.42, .5, .58)]
    c.fill(smooth([(.10, .66), (.26, .74), (.5, .70), (.74, .74), (.90, .66), (.80, .84), (.62, .82), (.5, .93), (.38, .82), (.20, .84)], 6), K, 0); c.disc(.5, .81, .05, GOLD, 0); c.stroke([(.17, .70), (.32, .755), (.5, .725), (.68, .755), (.83, .70)], .018, GOLD, 0)


HEADS = [h_crab, h_gull, h_puffer, h_skull]


def p_faces():
    out = []
    for k, f in enumerate(HEADS):
        c = ink.Ink(1, 1, K, 512, 2, 3 + k, size=(512, 512)); c.line = .026; f(c); c.clip = None; out.append(c.array(.014, 4 + k))
    return np.concatenate([np.concatenate(out[:2], 1), np.concatenate(out[2:], 1)], 0)


# ================================================================================================= puddles
def p_pools():
    """Seen flat from a rider's height: big shapes only. The rim of every cell is the edge of the water."""
    out = []
    for k in range(4):
        c = ink.Ink(2, 2, ("#c41f4a", "#1a1238", "#0f6a7c", "#c41f4a")[k], 128, 2, k + 1, size=(256, 256)); c.line = .05
        if k in (0, 3):                                                                         # the red sky, upside down
            c.rays(1, 2.4 if k else -.4, 18, .2, 3.4, "#ff5a46", 2, .5)
            if k == 0:                                                                          # the eclipse has teeth
                c.fill([(1 + (.74 if j % 2 else .53) * math.cos(j * math.pi / 11), 1 + (.74 if j % 2 else .53) * math.sin(j * math.pi / 11)) for j in range(22)], GOLD, .05, K); c.disc(1, 1, .47, K, 0)
                [c.fill([(1 + s * .10, 1.10), (1 + s * .34, 1.24), (1 + s * .30, 1.02)], GOLD, 0) for s in (-1, 1)]; c.fill([(.72, .90), (1.28, .90), (1.18, .72), (1.10, .82), (1.0, .68), (.90, .82), (.82, .72)], BONE, 0)
            else:                                                                               # a bat goes over
                half = [(0, 1.16), (.07, 1.20), (.13, 1.38), (.20, 1.14), (.42, 1.22), (.62, 1.44), (.86, 1.10), (.80, .84), (.62, .98), (.46, .78), (.30, .96), (.14, .80), (0, .66)]
                c.fill([(1 + x, y) for x, y in half] + [(1 - x, y) for x, y in half[::-1]], K, 0); [c.disc(1 + s * .075, 1.10, .035, GOLD, 0) for s in (-1, 1)]
        elif k == 1:                                                                            # somebody is home
            for s in (-1, 1):
                c.fill(smooth([(1 + s * .16, 1.0), (1 + s * .42, 1.24), (1 + s * .70, 1.0), (1 + s * .42, .80)]), GOLD, .04, K); c.disc(1 + s * .42, 1.02, .07, K, 0, ry=.19)
            c.stroke([(.35, .50), (.7, .42), (1.3, .42), (1.65, .50)], [.02, .07, .02], CYAN, .1)
        else:
            c.fill(smooth([(.62, .80), (1.02, 1.48), (1.10, 1.12), (1.34, .80)], 6), K, 0); [c.stroke(oval(1, .80, z, z * .36), .055, CYAN, .1) for z in (.55, .80)]
        c.stroke([(.30, 1.52), (.55, 1.70), (.85, 1.78)], [.03, .11, .03], "#ffffff", .1); c.stroke([(1.62, .42), (1.72, .56)], [.03, .08, .03], "#ffffff", .1); out.append(c.array(0.0))
    return np.concatenate([np.concatenate(out[:2], 1), np.concatenate(out[2:], 1)], 0)


def small(fn, size):
    """The same picture with fewer pixels; its left and right edges still meet."""
    def go():
        from PIL import Image
        a = fn(); H, W = a.shape[:2]; n = W // 8; b = np.concatenate([a[:, -n:], a, a[:, :n]], 1); w, h = size; im = Image.fromarray((np.clip(b, 0, 1) * 255 + .5).astype(np.uint8)).resize((w + w // 4, h), Image.LANCZOS); return np.asarray(im, float)[:, w // 8:w // 8 + w] / 255.0
    return go


PAGES = dict(sand=(p_sand, (1024, 1024)), road=(p_road, (1024, 512)), plates=(p_plates, (1024, 1024)), corr=(p_corr, (512, 512)), conc=(p_conc, (512, 512)), wood=(p_wood, (512, 512)), sea=(p_sea, (512, 512)), fence=(p_fence, (2048, 512)), strips=(p_strips, (1024, 1024)), faces=(p_faces, (1024, 1024)), pools=(p_pools, (512, 512)))

if __name__ == "__main__":
    import os
    import sys
    import time
    from multiprocessing import get_context
    from PIL import Image

    def one(k):
        t = time.time(); a = PAGES[k][0](); Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)).save(os.path.join(sys.argv[1], k + ".png")); return "%s %s %.1f s" % (k, a.shape, time.time() - t)
    with get_context("fork").Pool(4) as p:
        for q in p.imap_unordered(one, [k for k in PAGES if len(sys.argv) < 3 or k in sys.argv[2:]], 1):
            print(q)

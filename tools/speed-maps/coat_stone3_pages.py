"""STONEWOOD's third coat, the printed pages. Everything is drawn here with coat_ink's brushes; nothing is a photograph.

  quilt    a patchwork meadow: scraps sewn together, 12 m repeat, nearly white (the zone gives the color)
  strata   four bands of the cut hills
  road     the marigold path with its ink edge, and who walked there last
  faces    eight heads, 1 : 1, four to a column: one alone is a crate, a stack is a totem
  boards   four broad pictures, 2 : 1
  strips   four endless borders, 4 : 1
  bark, rings, leaves, brook"""
import math

import numpy as np

import coat_ink_o as ink
import coat_print as cp
from coatkit import rgb

K = "#170f2c"
CREAM, BONE = "#fff3d8", "#ffe9c4"
MARI, CORAL, ROSE, PLUM, VIOLET, TEAL, LIME, SKY, RED = "#ffb02e", "#ff6a4a", "#ff7fae", "#8a2f86", "#7c5cf0", "#22b8a6", "#c9f22c", "#5fc4ff", "#e8323f"
MOSS = "#3ccfab"
oval, smooth = ink.oval, ink.smooth


def star(x, y, r, n=5, k=0.45, turn=90.0):
    return [(x + (r if i % 2 == 0 else r * k) * math.cos(math.radians(turn) + math.pi * i / n), y + (r if i % 2 == 0 else r * k) * math.sin(math.radians(turn) + math.pi * i / n)) for i in range(2 * n)]


def clipped(poly, a, b, c):
    """The part of a convex polygon where a x + b y <= c."""
    out = []
    for p, q in zip(poly, poly[1:] + poly[:1]):
        dp, dq = a * p[0] + b * p[1] - c, a * q[0] + b * q[1] - c
        if dp <= 0:
            out.append(p)
        if dp * dq < 0:
            t = dp / (dp - dq); out.append((p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t))
    return out


# ================================================================================================= ground
def p_quilt():
    L = 12.0; c = cp.Wrap(L, L, K, 85.34, 2, 5, size=(1024, 1024)); r = np.random.default_rng(11); n = 4; S = np.array([((i + 0.5 + r.uniform(-0.34, 0.34)) * L / n, (j + 0.5 + r.uniform(-0.34, 0.34)) * L / n) for i in range(n) for j in range(n)]); W = np.concatenate([S + [a * L, b * L] for a in (-1, 0, 1) for b in (-1, 0, 1)])
    tone = ["#ffffff", "#e2efe9", "#f4fbf7", "#cfe3dc", "#ffffff", "#eaf5f0"]; seams = []
    for k, p in enumerate(S):
        q = [(p[0] - 6, p[1] - 6), (p[0] + 6, p[1] - 6), (p[0] + 6, p[1] + 6), (p[0] - 6, p[1] + 6)]; full = q
        for o in W:
            d = o - p; l = np.hypot(*d)
            if 1e-6 < l < 9:
                m = (o + p) / 2; q = clipped(q, d[0], d[1], d @ m - 0.055 * l); full = clipped(full, d[0], d[1], d @ m)
        seams += [(a, b) for a, b in zip(full, full[1:] + full[:1])]; e = []                      # corners of a scrap are cut round
        for a, b, d in zip(q[-1:] + q[:-1], q, q[1:] + q[:1]):
            a, b, d = map(np.asarray, (a, b, d)); la, ld = np.linalg.norm(a - b), np.linalg.norm(d - b); t = 0.26; e += [b + (a - b) * min(t / la, .4), b + (a - b) * min(t * .3 / la, .2) + (d - b) * min(t * .3 / ld, .2), b + (d - b) * min(t / ld, .4)]
        base = tone[k % 6]; m = c.mask(e); c.lay(m, base); c.clip = m; dark = tuple(rgb(base) * [0.80, 0.86, 0.90]); kind = (0, 1, 0, 2, 0, 3, 0, 4, 0, 1, 5, 0, 2, 0, 3, 0)[k]; x, y = p
        if kind == 1:
            c.dots(lambda X, Y: 0.34 + 0 * X, dark, 0.34, 32)
        elif kind == 2:
            for j in np.arange(-3.5, 3.5, 0.52):
                c.stroke([(x - 3 + j, y - 3), (x + 3 + j, y + 3)], 0.15, dark, 0.15)
        elif kind == 3:
            for j in np.arange(-3.2, 3.2, 0.8):
                c.stroke([(x + j, y - 3), (x + j, y + 3)], 0.20, dark, 0.1); c.stroke([(x - 3, y + j), (x + 3, y + j)], 0.20, dark, 0.1); c.stroke([(x + j + .26, y - 3), (x + j + .26, y + 3)], 0.035, K, 0.3)
        elif kind == 4:
            for j in range(9):
                c.fill(star(x + r.uniform(-1.6, 1.6), y + r.uniform(-1.6, 1.6), 0.2, 4, 0.36, r.uniform(0, 90)), dark, 0)
        elif kind == 5:                                                                        # one scrap was a shirt once
            c.fill(smooth([(x - .55, y + .2), (x - .35, y + .62), (x, y + .72), (x + .35, y + .62), (x + .55, y + .2), (x + .36, y - .2), (x + .28, y - .55), (x - .28, y - .55), (x - .36, y - .2)]), "#ffffff", 0.06, K); [c.disc(x + s * .23, y + .14, .16, K, 0) for s in (-1, 1)]; [c.stroke([(x + s, y - .54), (x + s, y - .32)], .04, K) for s in (-.13, 0, .13)]
        else:
            c.dots(lambda X, Y, x=x, y=y: np.clip(((X - x) * .8 - (Y - y) * .6 + (12 * (np.abs(X - x) > 6) * -np.sign(X - x)) * .8 - (12 * (np.abs(Y - y) > 6) * -np.sign(Y - y)) * .6) / 2.4 - 0.10, 0, 0.8), dark, 0.15, 32)
        c.clip = None
    for a, b in seams:                                                                          # the thread
        a, b = np.asarray(a), np.asarray(b); d = b - a; l = np.hypot(*d)
        if l < 0.7 or not (0 <= (a + b)[0] / 2 < L and 0 <= (a + b)[1] / 2 < L):
            continue
        d /= l; nn = np.array([-d[1], d[0]])
        if (d[0], d[1]) < (0, 0):                                                              # every seam comes twice, once from each side
            continue
        for t in np.arange(0.42, l - 0.3, 0.55):
            o = a + d * t; w = 0.20 * (1 + r.uniform(-.2, .2)); s = d * r.uniform(-.05, .05); c.stroke([o - nn * w - s, o + nn * w + s], 0.085, K, 0.1); c.stroke([o - nn * w * .92 - s, o + nn * w * .92 + s], 0.045, "#ffffff", 0.1)
    return c.array(0.014, 1)


STRATA = 13.0                                                                                   # meters along the hill


def p_strata():
    """v runs up four bands of 3.4 m. Each: an ink line at the foot, dots, flat color, gouges, a pale lip."""
    c = cp.Wrap(STRATA, STRATA, K, 78.77, 2, 7, size=(1024, 1024)); r = np.random.default_rng(12); H = STRATA / 4; xs = np.linspace(0, STRATA, 105); two = 2 * math.pi / STRATA
    wave = lambda s: sum(np.sin(two * f * xs + s * 7.1 + f * f) / f for f in (2, 3, 5, 8)) * 0.055 * H  # noqa: E731
    edge = [k * H + wave(k % 4) for k in range(5)]; cols = [("#ff6f9f", "#e04a8c", "#ffa9c4"), ("#e64a86", "#b9307f", "#ff86ab"), ("#ff8a6a", "#ee5f62", "#ffc09a"), ("#b13c96", "#842a86", "#e070b4")]
    for k, (base, dark, lite) in enumerate(cols):
        lo, hi = edge[k], edge[k + 1]; q = list(zip(xs, lo)) + list(zip(xs[::-1], hi[::-1])); m = c.mask(q); c.lay(m, base); c.clip = m
        c.dots(lambda X, Y, lo=lo: np.clip(0.85 - (Y - np.interp(X % STRATA, xs, lo)) / (0.52 * H), 0, 0.85), dark, 0.23, 32)
        for g in range(26):                                                                    # gouges hang from the lip
            x = (g + r.uniform(-.3, .3)) * STRATA / 26; y1 = np.interp(x % STRATA, xs, hi) - 0.16 * H; ln = H * r.uniform(0.14, 0.42)
            if r.random() < 0.7:
                c.stroke([(x, y1), (x + r.uniform(-.1, .1), y1 - ln * .5), (x + r.uniform(-.22, .22), y1 - ln)], [0.17, 0.13, 0.02], lite, 0.25)
        c.lay(c.mask(list(zip(xs, hi - 0.15 * H + 0.02 * H * np.sin(two * 9 * xs + k))) + list(zip(xs[::-1], hi[::-1]))), lite); c.clip = None
        c.lay(c.mask(list(zip(xs, lo - 0.018 * H)) + list(zip(xs[::-1], (lo + 0.024 * H + 0.008 * H * np.sin(two * 11 * xs + k))[::-1]))), K)
    return c.array(0.014, 2)


ROAD = (5.6, 11.2)                                                                              # across, along


def p_road():
    w, L = ROAD; c = cp.Wrap(w, L, K, 91.4, 2, 3, size=(512, 1024)); c.wrap = "y"; r = np.random.default_rng(4); ys = np.linspace(0, L, 57); two = 2 * math.pi / L; g = lambda s, a: a + 0.05 * np.sin(two * 3 * ys + s) + 0.035 * np.sin(two * 7 * ys + 2 * s)  # noqa: E731
    band = lambda a, s: list(zip(g(s, a), ys)) + list(zip((w - g(s + 2, a))[::-1], ys[::-1]))  # noqa: E731
    c.lay(c.mask(band(0.20, 0)), CREAM); c.lay(c.mask(band(0.42, 1)), K); m = c.mask(band(0.50, 1)); c.lay(m, MARI); c.clip = m
    c.dots(lambda X, Y: np.clip((X - w * .62) / (w * .42), 0, .8), "#f08a1c", 0.17, 32)
    for k in range(9):                                                                          # cracks and leaves
        x, y = r.uniform(.9, w - .9), r.uniform(0, L); a = r.uniform(0, 6.28); d = np.array([math.cos(a), math.sin(a)]); c.stroke([(x, y), tuple(np.array([x, y]) + d * .3 + [.08, 0]), tuple(np.array([x, y]) + d * .62)], [.05, .035, .01], "#c96a12", .3)

    def shoe(x, y, s):
        c.fill(smooth([(x - .17, y + .10), (x - .20, y + .44), (x + .02 * s, y + .66), (x + .20, y + .44), (x + .16, y + .10)]), K, 0); c.fill([(x - .15, y - .22), (x + .14, y - .22), (x + .14, y + .02), (x - .15, y + .02)], K, 0); [c.stroke([(x - .13, y + t), (x + .13, y + t)], .035, MARI, 0) for t in (.2, .31, .42)]

    def foot(x, y, s):                                                                          # the other one had no skin on
        for j in range(4):
            u = x + (j - 1.5) * .105; c.stroke([(x + (j - 1.5) * .05, y - .02), (u, y + .36)], .05, K, 0); c.stroke([(u, y + .40), (u + (j - 1.5) * .02, y + .56)], .055, K, 0)
        c.disc(x, y - .12, .10, K, 0)
    for k in range(7):
        s = 1 if k % 2 else -1; shoe(1.85 + .26 * s, 1.6 * k + .5, s); foot(3.75 + .22 * s, 1.6 * k + 1.2, s)
    c.clip = None; return c.array(0.014, 3)


# ================================================================================================= heads, one unit square each
def _head(c, y, back, ray):
    """Frame of one square: ink border, paper, rays."""
    c.lay(c.mask([(0, y), (1, y), (1, y + 1), (0, y + 1)]), K); q = [(.045, y + .035), (.955, y + .035), (.955, y + .965), (.045, y + .965)]; m = c.mask(q); c.lay(m, back); c.clip = m; c.rays(.5, y + .48, 14, .1, 1.0, ray, int(y) + 3, .5)


def h_pumpkin(c, y):
    _head(c, y, "#4b2fa8", "#5f3fd0"); L = .026
    for x, w, col in ((-.27, .19, "#f0701c"), (.27, .19, "#f0701c"), (-.14, .22, "#ff8a26"), (.14, .22, "#ff8a26"), (0, .20, "#ffa53a")):
        c.disc(.5 + x, y + .43, w, col, L, ry=.33)
    c.fill([(.44, y + .72), (.40, y + .90), (.50, y + .88), (.56, y + .72)], LIME, L)
    for s in (-1, 1):
        c.fill([(.5 + s * .07, y + .50), (.5 + s * .33, y + .66), (.5 + s * .30, y + .46)], K, 0); c.fill([(.5 + s * .13, y + .515), (.5 + s * .29, y + .615), (.5 + s * .27, y + .49)], "#fff07a", 0)
    c.fill([(.5, y + .46), (.46, y + .39), (.54, y + .39)], K, 0); q = [(.13, y + .36), (.27, y + .30), (.5, y + .27), (.73, y + .30), (.87, y + .36), (.76, y + .16), (.5, y + .10), (.24, y + .16)]; c.fill(q, K, 0); c.fill([(.17, y + .335), (.27, y + .275), (.5, y + .245), (.73, y + .275), (.83, y + .335), (.74, y + .175), (.5, y + .12), (.26, y + .175)], "#fff07a", 0)
    for x in (.27, .42, .58, .73):
        c.fill([(x - .055, y + .31), (x + .055, y + .31), (x, y + .20)], K, 0)
    for x in (.35, .5, .65):
        c.fill([(x - .05, y + .10), (x + .05, y + .10), (x, y + .205)], K, 0)


def h_skull(c, y):
    _head(c, y, TEAL, "#3ad0bc"); L = .028
    for s in (-1, 1):                                                                           # a mohawk's worth of bones behind
        c.stroke([(.5 - s * .36, y + .14), (.5 + s * .36, y + .30)], .085, K, 0); c.stroke([(.5 - s * .36, y + .14), (.5 + s * .36, y + .30)], .045, BONE, 0)
    for k in range(5):
        x = .5 + (k - 2) * .085; h = .92 - .03 * abs(k - 2); c.fill([(x - .06, y + .70), (x, y + h), (x + .06, y + .70)], ROSE, L * .8)
    c.fill(smooth([(.17, y + .52), (.24, y + .74), (.5, y + .82), (.76, y + .74), (.83, y + .52), (.72, y + .36), (.68, y + .17), (.32, y + .17), (.28, y + .36)]), CREAM, L, shade=("#d9c0c8", -40, .4, .05))
    c.disc(.36, y + .52, .115, K, 0); c.disc(.64, y + .52, .115, K, 0); c.disc(.36, y + .52, .045, LIME, 0); c.fill(star(.64, y + .52, .075, 4, .4), RED, 0); c.fill([(.5, y + .43), (.455, y + .35), (.545, y + .35)], K, 0)
    c.stroke([(.33, y + .275), (.67, y + .275)], .02, K); [c.stroke([(x, y + .19), (x, y + .345)], .02, K) for x in (.38, .46, .54, .62)]


def h_owl(c, y):
    _head(c, y, ROSE, "#ff9ec2"); L = .026
    c.fill(smooth([(.16, y + .10), (.12, y + .50), (.14, y + .90), (.32, y + .80), (.5, y + .77), (.68, y + .80), (.86, y + .90), (.88, y + .50), (.84, y + .10)], 6), "#6a3fd8", L)
    for i in range(3):                                                                          # feathers
        for j in range(4 - i % 2):
            x = .5 + (j - 1.5 + .5 * (i % 2)) * .15; Y = y + .30 - i * .085; c.fill(smooth([(x - .075, Y + .03), (x, Y + .045), (x + .075, Y + .03), (x, Y - .07)]), (LIME, MARI, CREAM)[i], .016)
    for s in (-1, 1):
        c.disc(.5 + s * .185, y + .575, .185, CREAM, L); c.disc(.5 + s * .185, y + .575, .125, MARI, .018); c.disc(.5 + s * .175, y + .575, .062, K, 0); c.disc(.5 + s * .175 + .025, y + .60, .02, "#ffffff", 0)
    c.fill([(.10, y + .78), (.44, y + .63), (.5, y + .68), (.56, y + .63), (.90, y + .78), (.56, y + .73), (.5, y + .76), (.44, y + .73)], K, 0); c.fill([(.43, y + .50), (.57, y + .50), (.5, y + .36)], MARI, L)


def h_cat(c, y):
    _head(c, y, MARI, "#ffc65a"); L = .026
    c.fill([(.14, y + .55), (.12, y + .93), (.36, y + .77), (.5, y + .79), (.64, y + .77), (.88, y + .93), (.86, y + .55)], K, 0); c.fill(smooth([(.10, y + .46), (.18, y + .72), (.5, y + .80), (.82, y + .72), (.90, y + .46), (.74, y + .18), (.5, y + .11), (.26, y + .18)]), K, 0)
    [c.fill([(.5 + s * .33, y + .70), (.5 + s * .335, y + .85), (.5 + s * .20, y + .755)], ROSE, 0) for s in (-1, 1)]
    for s, col in ((-1, LIME), (1, "#ffe45a")):
        c.fill(smooth([(.5 + s * .07, y + .50), (.5 + s * .20, y + .64), (.5 + s * .34, y + .60), (.5 + s * .24, y + .46)]), col, 0); c.disc(.5 + s * .205, y + .55, .022, K, 0, ry=.075)
        [c.stroke([(.5 + s * .16, y + .36 - .03 * j), (.5 + s * .44, y + .40 - .075 * j)], [.014, .006], CREAM, 0) for j in range(3)]
    c.fill([(.45, y + .425), (.55, y + .425), (.5, y + .37)], ROSE, 0); c.fill(smooth([(.28, y + .33), (.5, y + .30), (.72, y + .33), (.60, y + .19), (.5, y + .165), (.40, y + .19)]), RED, .014, CREAM); c.teeth([(.33, y + .322), (.5, y + .303), (.67, y + .322)], 6, .055, CREAM, -1, .008, True, 2)


def h_eye(c, y):
    _head(c, y, CORAL, "#ff8a62"); L = .028; r = np.random.default_rng(3)
    for k in range(11):                                                                         # a plant with one eye
        a = math.radians(-20 + 22 * k); c.fill([(.5 + .30 * math.cos(a - .20), y + .47 + .30 * math.sin(a - .20)), (.5 + .47 * math.cos(a), y + .47 + .47 * math.sin(a)), (.5 + .30 * math.cos(a + .20), y + .47 + .30 * math.sin(a + .20))], LIME if k % 2 else MOSS, L * .8)
    c.disc(.5, y + .47, .33, CREAM, L); c.disc(.5, y + .47, .215, VIOLET, .022); c.rays(.5, y + .47, 16, .10, .205, SKY, 2, .45); c.disc(.5, y + .47, .105, K, 0); c.disc(.565, y + .54, .042, "#ffffff", 0)
    for a in (150, 165, 200, 215, -20, -35, 15):
        q = [(.5 + q_ * math.cos(math.radians(a + d)), y + .47 + q_ * math.sin(math.radians(a + d))) for q_, d in ((.32, 0), (.285, 5), (.25, -3), (.225, 3))]; c.stroke(q, [.016, .006], RED, 0)


def h_ghost(c, y):
    _head(c, y, SKY, "#86d4ff"); L = .028
    c.fill(smooth([(.16, y + .06), (.20, y + .56), (.34, y + .84), (.5, y + .90), (.66, y + .84), (.80, y + .56), (.84, y + .06), (.74, y + .15), (.66, y + .06), (.58, y + .15), (.5, y + .06), (.42, y + .15), (.34, y + .06), (.26, y + .15)], 5), CREAM, L, shade=("#c3b4f0", -30, .4, .05))
    c.disc(.385, y + .60, .065, K, 0, ry=.095); c.disc(.615, y + .60, .065, K, 0, ry=.095); [c.disc(x + .02, y + .64, .018, "#ffffff", 0) for x in (.385, .615)]; c.disc(.5, y + .37, .10, K, 0, ry=.12); c.disc(.5, y + .305, .055, RED, 0, ry=.04); [c.disc(x, y + .47, .05, ROSE, 0, ry=.03) for x in (.29, .71)]


def h_frog(c, y):
    _head(c, y, "#8a2f86", "#a53fa0"); L = .028
    for s in (-1, 1):
        c.disc(.5 + s * .24, y + .72, .155, LIME, L)
    c.fill(smooth([(.07, y + .40), (.18, y + .66), (.5, y + .70), (.82, y + .66), (.93, y + .40), (.78, y + .13), (.5, y + .08), (.22, y + .13)]), LIME, L, shade=("#7fb512", -60, .5, .055))
    for s in (-1, 1):
        c.disc(.5 + s * .24, y + .735, .105, CREAM, .020); c.disc(.5 + s * .24, y + .735, .026, K, 0, ry=.08)
        c.disc(.5 + s * .06, y + .555, .014, K, 0)
    c.stroke([(.13, y + .43), (.25, y + .35), (.5, y + .315), (.75, y + .35), (.87, y + .43)], .04, K, .1); c.fill(smooth([(.40, y + .325), (.60, y + .325), (.64, y + .16), (.55, y + .08), (.46, y + .13)]), CORAL, L * .8); c.stroke([(.52, y + .30), (.55, y + .16)], .012, K, 0); c.fill(star(.55, y + .135, .035, 5), MARI, 0)


def h_moon(c, y):
    _head(c, y, "#251a63", "#33258a"); L = .028; r = np.random.default_rng(8)
    for k in range(9):
        c.fill(star(r.uniform(.08, .92), y + r.uniform(.08, .92), .035, 4, .3), CREAM, 0)
    c.disc(.5, y + .48, .37, MARI, L); [c.disc(.5 + a, y + .48 + b, q, "#f08a1c", 0) for a, b, q in ((-.2, .2, .06), (.22, .12, .05), (.05, .28, .035), (.24, -.12, .06))]; c.dots(lambda X, Y: np.where(np.hypot(X - .5, Y - y - .48) < .355, np.clip((X - .5) * 1.6 + .1, 0, .7), 0), "#f08a1c", .05)
    for s in (-1, 1):                                                                           # sound asleep, snoring
        c.stroke([(.5 + s * .26, y + .53), (.5 + s * .17, y + .475), (.5 + s * .07, y + .52)], .032, K, .1)
    c.fill(smooth([(.47, y + .50), (.53, y + .50), (.60, y + .385), (.5, y + .35), (.42, y + .385)]), "#ffc65a", .018); c.disc(.5, y + .245, .075, K, 0, ry=.06); c.disc(.5, y + .225, .04, RED, 0, ry=.03); c.stroke([(.26, y + .33), (.31, y + .30)], .02, CORAL, 0); c.stroke([(.69, y + .30), (.74, y + .33)], .02, CORAL, 0)


HEADS = [h_pumpkin, h_skull, h_cat, h_owl, h_eye, h_ghost, h_frog, h_moon]


def p_faces():
    """Two columns of four."""
    out = []
    for col in (0, 1):
        c = ink.Ink(1, 4, K, 512, 2, 3 + col, size=(512, 2048)); c.line = .026
        for j in range(4):
            c.clip = None; HEADS[col * 4 + j](c, j)
        c.clip = None; out.append(c.array(0.018, 4 + col))
    return np.concatenate(out, 1)


# ================================================================================================= broad pictures, 2 : 1
def _board(back, ray, seed, at=(1.0, .48)):
    c = ink.Ink(2, 1, K, 512, 2, seed, size=(1024, 512)); c.line = .026; m = c.mask([(.035, .035), (1.965, .035), (1.965, .965), (.035, .965)]); c.lay(m, back); c.clip = m; c.rays(at[0], at[1], 22, .1, 1.5, ray, seed, .5); return c


def b_box():
    """A boom box that watches."""
    c = _board("#251a63", "#33258a", 5); L = .028; c.fill([(.40, .80), (.40, .93), (1.60, .93), (1.60, .80), (1.50, .80), (1.50, .87), (.50, .87), (.50, .80)], MARI, L * .8); c.fill(smooth([(.10, .10), (.10, .78), (1.90, .78), (1.90, .10)], 3), CORAL, L); c.lay(c.mask([(.14, .66), (1.86, .66), (1.86, .745), (.14, .745)]), "#ff9470")
    for x, ir in ((.48, LIME), (1.52, SKY)):
        c.disc(x, .40, .275, K, 0); c.disc(x, .40, .235, CREAM, .02); c.disc(x, .40, .15, ir, .02); c.disc(x + (.03 if x < 1 else -.03), .40, .075, K, 0); c.disc(x + .05, .46, .03, "#ffffff", 0)
        [c.disc(x + .255 * math.cos(a), .40 + .255 * math.sin(a), .012, CREAM, 0) for a in np.arange(8) * math.pi / 4]
    c.fill([(.79, .30), (1.21, .30), (1.21, .52), (.79, .52)], K, 0); [c.disc(1 + s * .11, .42, .055, CREAM, 0) for s in (-1, 1)]; [c.fill(star(1 + s * .11, .42, .032, 6, .5), K, 0) for s in (-1, 1)]
    c.fill([(.79, .13), (1.21, .13), (1.21, .25), (.79, .25)], CREAM, .02); [c.lay(c.mask([(.83 + .09 * k, .13), (.865 + .09 * k, .13), (.865 + .09 * k, .25), (.83 + .09 * k, .25)]), K) for k in range(4)]; [c.disc(.84 + .08 * k, .60, .022, (LIME, MARI, CREAM, ROSE, SKY)[k], .012) for k in range(5)]
    c.clip = None; return c


def b_bat():
    c = _board(MARI, "#ffc65a", 6, (1, .5)); L = .028; c.disc(1, .52, .42, "#ff7a2c", L)
    for s in (-1, 1):
        X = lambda q: [(1 + s * x, y) for x, y in q]  # noqa: E731
        c.fill(X([(.10, .56), (.26, .86), (.36, .78), (.90, .88), (.80, .62), (.86, .40), (.70, .46), (.62, .24), (.47, .40), (.34, .16), (.20, .32)]), "#5b33c4", L); [c.stroke(X([(.34, .77), p]), [.022, .012], K, 0) for p in ((.68, .47), (.46, .41), (.22, .34))]; c.dots(lambda X_, Y: np.where((X_ - 1) * s > .14, np.clip(.75 - Y * 1.3, 0, .6), 0), "#5b33c4", .05)
    c.fill(smooth([(.86, .30), (.82, .56), (.90, .70), (1.10, .70), (1.18, .56), (1.14, .30), (1, .14)]), "#7c4fe6", L); [c.fill([(1 + s * .16, .62), (1 + s * .20, .90), (1 + s * .03, .69)], "#7c4fe6", L) for s in (-1, 1)]
    for s in (-1, 1):
        c.disc(1 + s * .085, .56, .075, CREAM, .018); c.disc(1 + s * .070, .55, .032, K, 0)
    c.fill(smooth([(.88, .42), (1, .39), (1.12, .42), (1.05, .27), (.95, .27)]), K, 0); c.teeth([(.91, .412), (1, .393), (1.09, .412)], 4, .085, CREAM, -1, .006, True, 1); c.clip = None; return c


def b_grin():
    c = _board(MOSS, "#5fe0c0", 7, (1, .4)); L = .03; lip = smooth([(.10, .62), (.50, .82), (1.0, .72), (1.50, .82), (1.90, .62), (1.62, .22), (1.0, .10), (.38, .22)]); c.fill(lip, RED, L); m = smooth([(.24, .60), (.55, .69), (1.0, .61), (1.45, .69), (1.76, .60), (1.52, .30), (1.0, .20), (.48, .30)]); c.fill(m, K, .01); q = c.clip; from PIL import ImageChops
    c.clip = ImageChops.multiply(q, c.mask(m)); c.disc(1.05, .20, .34, ROSE, .02, ry=.17); c.stroke([(1.05, .34), (1.07, .16)], .018, K, 0)
    xs = [.26, .40, .56, .74, .93, 1.12, 1.30, 1.47, 1.62, 1.75]
    for k, (a, b) in enumerate(zip(xs[:-1], xs[1:])):
        t = .665 - .05 * math.cos((a + b - 2) * 2.6); d = (.17, .23, .15, .22, .25, .15, .23, .17, .15)[k]
        c.fill([(a + .008, t + .06), (b - .008, t + .06), (b - .012, t - d * .8), (b - .04, t - d), (a + .04, t - d), (a + .012, t - d * .8)], MARI if k == 6 else CREAM, .016)
        if k % 3 != 1:
            c.fill([(a + .03, .18), (b - .02, .18), ((a + b) / 2, .37 + .03 * (k % 2))], CREAM, .016)
    c.clip = q; c.stroke([(.32, .735), (.55, .775), (.72, .755)], [.03, .012], "#ff9aa8", 0); c.fill(star(1.62, .52, .06, 4, .28), "#ffffff", 0); c.clip = None; return c


def b_records():
    """A crate of records, seen from the front."""
    c = _board("#8a2f86", "#a53fa0", 8, (1, .8)); L = .024; r = np.random.default_rng(5); cols = [CORAL, TEAL, MARI, VIOLET, ROSE, LIME, SKY, RED, CREAM]
    for k in range(9):
        x = .20 + .20 * k; h = r.uniform(.60, .74); tilt = r.uniform(-.04, .04); w = .33
        if k % 2:
            c.disc(x + tilt, h + .02, .165, K, 0); [c.disc(x + tilt, h + .02, q, "#3a2f5c", 0) or c.disc(x + tilt, h + .02, q - .009, K, 0) for q in (.14, .11)]; c.disc(x + tilt, h + .02, .055, cols[(k * 4) % 9], 0)
        c.fill([(x - w / 2, .10), (x + w / 2, .10), (x + w / 2 + tilt, h), (x - w / 2 + tilt, h)], cols[k], L); q = (x + tilt * .6, h - .18)
        if k % 3 == 0:
            c.fill(star(*q, .085, 5), K, 0)
        elif k % 3 == 1:
            c.disc(*q, .075, CREAM, .016); c.disc(*q, .032, K, 0)
        else:
            [c.stroke([(x - .12 + tilt, h - .08 - .06 * j), (x + .12 + tilt, h - .08 - .06 * j)], .022, K, 0) for j in range(3)]
    c.fill([(.06, .06), (1.94, .06), (1.94, .36), (.06, .36)], "#f08a3c", L); c.stroke([(.08, .21), (1.92, .21)], .018, K); [c.disc(x, y, .016, K, 0) for x in (.13, 1.87) for y in (.13, .29)]; c.fill(oval(1, .21, .17, .055), K, 0); [c.stroke([(a, .335), (a + r.uniform(.1, .3), .33)], .01, "#c45f1c", 0) for a in (.3, .7, 1.3, 1.55)]
    c.clip = None; return c


BOARDS = [b_box, b_bat, b_grin, b_records]


def p_boards():
    return np.concatenate([f().array(0.018, 10 + k) for k, f in enumerate(BOARDS)][::-1], 0)


# ================================================================================================= borders, 4 : 1
def _strip(back, seed):
    c = cp.Wrap(4, 1, back, 256, 2, seed, size=(1024, 256)); c.wrap = "x"; c.line = .035; return c


def s_teeth():
    c = _strip(RED, 1); c.lay(c.mask([(0, .13), (4, .13), (4, .80), (0, .80)]), K); r = np.random.default_rng(3)
    for k in range(10):
        x = .4 * k; w = .4; h = r.uniform(.30, .44); c.fill([(x + .02, .84), (x + w - .02, .84), (x + w - .05, .80 - h * .8), (x + w / 2, .80 - h), (x + .05, .80 - h * .8)] if k % 3 else [(x + .02, .84), (x + w - .02, .84), (x + w / 2, .80 - h * 1.25)], MARI if k == 6 else CREAM, .03)
        c.fill([(x + .22, .10), (x + .58, .10), (x + .40, .30 + .10 * (k % 2))], CREAM, .03)
    c.lay(c.mask([(0, .86), (4, .86), (4, .90), (0, .90)]), "#ff8a8a"); return c


def s_eyes():
    c = _strip("#4b2fa8", 2); c.dots(lambda X, Y: np.clip(.7 - Y, 0, .6), "#2f1d7a", .10)
    for k, (col, look, lid) in enumerate(((LIME, .5, .0), (ROSE, -.4, .38), (MARI, .2, .0), (SKY, -.6, .22), (CORAL, .6, .0))):
        x = .4 + .8 * k; c.disc(x, .5, .34, CREAM, .04); c.disc(x + look * .15, .5, .19, col, .03); c.disc(x + look * .19, .5, .09, K, 0); c.disc(x + look * .19 + .05, .56, .035, "#ffffff", 0)
        if lid:
            m = c.mask(oval(x, .5, .34)); c.clip = m; c.fill([(x - .5, .84 - lid), (x + .5, .84 - lid - .06), (x + .5, 1.0), (x - .5, 1.0)], "#ff7fae", .04); c.clip = None; c.stroke(np.r_[oval(x, .5, .34), oval(x, .5, .34)[:1]], .04, K, .1)
    c.lay(c.mask([(0, .93), (4, .93), (4, 1), (0, 1)]), K); c.lay(c.mask([(0, 0), (4, 0), (4, .06), (0, .06)]), K); return c


def s_keys():
    c = _strip(K, 3); n = 14; w = 4 / n
    for k in range(n):
        c.lay(c.mask([(k * w + .015, .08), ((k + 1) * w - .015, .08), ((k + 1) * w - .015, .92), (k * w + .015, .92)]), (CREAM, "#ffe0ea", CREAM, "#fff8ea")[k % 4] if k != 9 else ROSE); c.lay(c.mask([(k * w + .015, .08), ((k + 1) * w - .015, .08), ((k + 1) * w - .015, .15), (k * w + .015, .15)]), "#d8b8c8")
        if k % 7 not in (2, 6):
            c.lay(c.mask([((k + 1) * w - .085, .40), ((k + 1) * w + .085, .40), ((k + 1) * w + .085, .94), ((k + 1) * w - .085, .94)]), K); c.lay(c.mask([((k + 1) * w - .055, .46), ((k + 1) * w - .02, .46), ((k + 1) * w - .02, .90), ((k + 1) * w - .055, .90)]), "#4a3a86")
    return c


def s_flames():
    c = _strip("#5b33c4", 4); c.dots(lambda X, Y: np.clip(Y * .8 - .25, 0, .6), "#7c5cf0", .10)
    for h, col, off, ln in ((.92, RED, 0, .04), (.66, "#ff8a26", .2, .03), (.42, "#ffe45a", .4, .025)):
        for k in range(5):
            x = .8 * k + off; c.fill(smooth([(x - .44, -.10), (x - .34, h * .42), (x - .10, h * .55), (x + .06, h), (x + .16, h * .62), (x + .36, h * .50), (x + .44, -.10)], 6), col, ln)
        c.lay(c.mask([(0, -.1), (4, -.1), (4, h * .16), (0, h * .16)]), col)
    c.lay(c.mask([(0, 0), (4, 0), (4, .05), (0, .05)]), K); c.lay(c.mask([(0, .95), (4, .95), (4, 1), (0, 1)]), K); return c


STRIPS = [s_teeth, s_eyes, s_keys, s_flames]


def p_strips():
    return np.concatenate([f().array(0.014, 20 + k) for k, f in enumerate(STRIPS)][::-1], 0)


# ================================================================================================= wood, leaves, water
def p_bark():
    """Split planks round a trunk: 6.5 m round, ink in the cracks, a pale cut beside every crack."""
    S = 6.5; c = cp.Wrap(S, S, "#f08a48", 157.5, 1, 6, size=(1024, 1024)); r = np.random.default_rng(6); n = 9; ys = np.linspace(0, S, 53); two = 2 * math.pi / S; line = []
    for k in range(n + 1):
        j = k % n; x = (k + r.uniform(-.0, .0)) * S / n + .16 * np.sin(two * ys + j * 2.4) + .07 * np.sin(two * 3 * ys + j * 1.3) + .15 * math.sin(j * 9.1); line.append(x)
    for k in range(n):
        q = list(zip(line[k], ys)) + list(zip(line[k + 1][::-1], ys[::-1])); col = ("#f08a48", "#ffa362", "#e6743c", "#f7964f")[k % 4 if k < 8 else 1]; c.lay(c.mask(q), col); c.clip = c.mask(q)
        for g in range(5):                                                                     # grain
            y0, t = r.uniform(0, S), r.uniform(.25, .8); L = r.uniform(.7, 2.0); yy = np.linspace(y0, y0 + L, 9); xx = np.interp(yy % S, ys, line[k]) * (1 - t) + np.interp(yy % S, ys, line[k + 1]) * t; c.stroke(list(zip(xx, yy)), [.012, .055, .012], "#b8482c", .3)
        c.stroke(list(zip((line[k] + .15), ys)), .075, "#ffd29a", .7); c.stroke(list(zip((line[k + 1] - .10), ys)), .16, "#c4502f", .5); c.clip = None
    for k in range(n):
        w = [r.uniform(.05, .15) for _ in range(12)]; c.stroke(list(zip(line[k], ys)), w + w[:1], K, .25)
    for x, y, s in ((1.9, 1.7, .34), (4.9, 4.6, .28)):                                           # knots that look back
        c.fill(oval(x, y, s, s * 1.35), K, 0); c.fill(oval(x, y, s * .74, s * 1.05), "#ffd29a", .05, K); c.fill(oval(x, y, s * .36, s * .62), K, 0); c.disc(x + .06, y + .12, .05, CREAM, 0)
    return c.array(0.014, 5)[::2]


def p_rings():
    c = ink.Ink(1, 1, K, 512, 2, 7, size=(512, 512)); r = np.random.default_rng(12); ph = r.uniform(0, 6.28, 4); t = np.linspace(0, 2 * math.pi, 90, endpoint=False)
    for k, R in enumerate(np.linspace(.76, .03, 15)):
        q = R * (1 + .045 * np.sin(2 * t + ph[0]) + .03 * np.sin(3 * t + ph[1] + k * .1) + .016 * np.sin(7 * t + ph[2])); c.lay(c.mask(list(zip(.5 + q * np.cos(t), .5 + q * np.sin(t)))), (K, "#ffc27a", "#ff8a4a", "#ffe0a8", K, "#ff9e58", "#ffd08c")[k % 7])
    c.fill([(.5, .5), (.60, .57), (.64, .54), (.80, .70), (.86, .69), (1.02, .86), (1.02, .78), (.88, .62), (.81, .62), (.66, .46), (.61, .48)], LIME, .014); return c.array(0.014, 6)


def p_leaves():
    """Comic-book foliage: rows of scallops."""
    c = cp.Wrap(4, 4, "#ffffff", 128, 2, 8, size=(512, 512)); r = np.random.default_rng(4); c.dots(lambda X, Y: .16 + 0 * X, "#dccbd2", .17, 32)
    for j in range(5):
        for i in range(4):
            x, y = i + .5 * (j % 2) + r.uniform(-.06, .06), .8 * j + r.uniform(-.05, .05); a = np.radians(np.linspace(200, 340, 12)); R = .46; c.stroke(list(zip(x + R * np.cos(a), y + .30 + R * np.sin(a))), [.015, .085, .10, .03], K, .15)
            c.stroke([(x - .05, y + .16), (x - .05, y + .01)], [.05, .01], K, 0) if (i + j) % 3 == 0 else None
    return c.array(0.012, 7)


def p_brook():
    """Flat waves, and something that swims in them."""
    c = cp.Wrap(8, 8, "#3f7ff5", 64, 2, 3, size=(512, 512)); r = np.random.default_rng(2)
    for k in range(8):
        y = k + .3; x0 = r.uniform(0, 8); w = r.uniform(2.6, 4.6); q = [(x0 + t * w, y + .16 * math.sin(t * w * 2.6 + k)) for t in np.linspace(0, 1, 24)]; c.stroke(q, .34, "#6fb0ff" if k % 2 else "#2a56d0", .2, True); c.stroke([(a, b - .2) for a, b in q], .07, K, .3, True)
    for x, y, f in ((2.0, 5.2, 1), (6.2, 1.6, -1)):
        c.fill(smooth([(x - .5 * f, y), (x - .1 * f, y + .24), (x + .45 * f, y), (x - .1 * f, y - .24)]), CREAM, .06, K); c.fill([(x + .4 * f, y), (x + .78 * f, y + .24), (x + .78 * f, y - .24)], CREAM, .06, K); c.disc(x - .2 * f, y + .05, .055, K, 0)
    return c.array(0.0)


PAGES = dict(brook=(p_brook, (512, 512)), quilt=(p_quilt, (1024, 1024)), strata=(p_strata, (1024, 1024)), road=(p_road, (512, 1024)), faces=(p_faces, (1024, 2048)), boards=(p_boards, (1024, 2048)), strips=(p_strips, (1024, 1024)), bark=(p_bark, (1024, 512)), rings=(p_rings, (512, 512)), leaves=(p_leaves, (512, 512)))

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

"""CLOUDWEIR's third coat, WASH DAY: the printed pages. A village in the clouds on a bright, uneasy morning. Everything is drawn here with
coat_ink's brushes; nothing is a photograph.

  curls    the floor of cloud you walk on: overlapping lumps with curls, 12 m repeat, nearly white (the zone gives the color)
  kites    the decks: a floor laid of kites, 12 m, nearly white
  wind     the paths: a strip of wind between two lines of bunting
  banks    four rows of piled cloud for the hills, 26 m, nearly white (the height gives the color)
  storms   two families of sleeping thunderheads for the rock shelves, 12 x 6 m each
  birds    four fat birds for the boulders
  faces    eight heads, 1 : 1         boards   eight broad pictures, 2 : 1
  strips   five endless borders, 4 : 1    tall     four endless columns, 1 : 4
  plumes   feathers as shingles, 4 m, nearly white          puddle   rain rings"""
import math

import numpy as np
from PIL import ImageChops

import coat_ink_o as ink
import coat_print as cp
from coatkit import rgb

K = "#17143c"
CREAM, LEMON, SUN, APRICOT = "#fff6dc", "#ffe156", "#ffc22e", "#ffa85c"
CORAL, ROSE, RED = "#ff6f5e", "#ffa3b0", "#e23a4e"
MINT, TEAL, SKY, BLUE, INDIGO, LILAC = "#86ead0", "#18ad9c", "#6ccaff", "#3f68ee", "#2c2f9e", "#b7a9ff"
oval, smooth = ink.oval, ink.smooth


# ================================================================================================= the vocabulary
def star(x, y, r, n=5, k=0.45, turn=90.0):
    return [(x + (r if i % 2 == 0 else r * k) * math.cos(math.radians(turn) + math.pi * i / n), y + (r if i % 2 == 0 else r * k) * math.sin(math.radians(turn) + math.pi * i / n)) for i in range(2 * n)]


def zap(x, y, s, flip=1, turn=0.0):
    a, b = math.cos(math.radians(turn)), math.sin(math.radians(turn))
    return [(x + (flip * u * a - v * b) * s, y + (flip * u * b + v * a) * s) for u, v in ((-0.10, 0.5), (0.32, 0.5), (0.10, 0.10), (0.36, 0.10), (-0.22, -0.55), (-0.02, -0.08), (-0.30, -0.08))]


def puff(c, L, col, w, shade=None, inkc=K):
    """A cloud: circles that run into one another, one ink line round them all. shade: (color, tone(x, y), step)."""
    if w > 0:
        c.lay(c.mask(*[oval(x, y, r + w, n=48) for x, y, r in L]), inkc)
    m = c.mask(*[oval(x, y, r, n=48) for x, y, r in L]); c.lay(m, col)
    if shade is not None:
        c.lay(ImageChops.multiply(m, c.screen(shade[1], shade[2])), shade[0])
    return m


def inside(c, m, fn):
    """fn() may paint only where m is."""
    keep = c.clip; c.clip = m if keep is None else ImageChops.multiply(m, keep); fn(); c.clip = keep


def asleep(c, x, y, r, w, lash=3, col=K, happy=False):
    """One shut eye."""
    a = np.radians(np.linspace(200, 340, 14)); s = -1 if happy else 1; c.stroke(np.stack([x + r * np.cos(a), y + s * (r * .75 * np.sin(a) + .35 * r)], 1), w, col, .08)
    for k in range(lash):
        b = math.radians(225 + 90 * k / max(lash - 1, 1)); p = np.array([x + r * math.cos(b), y + s * (r * .75 * math.sin(b) + .35 * r)]); c.stroke([p, p + np.array([math.cos(b), s * math.sin(b)]) * r * .42], [w * .8, w * .4], col, 0)


def awake(c, x, y, r, look=(0, 0), w=None, ball=CREAM, iris=None, brow=0.0, side=1, lid=0.0, lidc=None):
    """One open eye. brow: how worried (the inner end goes up)."""
    w = r * .20 if w is None else w; c.disc(x, y, r, ball, w); u, v = x + look[0] * r * .42, y + look[1] * r * .42
    if iris:
        c.disc(u, v, r * .52, iris, w * .5)
    c.disc(u, v, r * (.30 if iris else .34), K, 0); c.disc(u + r * .12, v + r * .14, r * .10, "#ffffff", 0)
    if lid > 0:
        m = c.mask(oval(x, y, r)); inside(c, m, lambda: c.fill([(x - 1.2 * r, y + r * (1 - 2 * lid)), (x + 1.2 * r, y + r * (1 - 2 * lid)), (x + 1.2 * r, y + 1.5 * r), (x - 1.2 * r, y + 1.5 * r)], lidc or ROSE, w * .8)); q = oval(x, y, r); c.stroke(np.r_[q, q[:1]], w, K, .1)
    if brow:
        c.stroke([(x - side * r * 1.05, y + r * (1.55 + .75 * brow)), (x + side * r * .95, y + r * (1.55 - .35 * brow))], [w * 1.5, w * 1.1], K, .1)


def bird(c, x, y, s, col, wing, flip=1, look=(.5, -.2), tuft=CORAL, beak=SUN, legs=True, boots=CORAL, w=.03, belly=None, open_=False, brow=.8):
    """A fat bird that expects the worst. (x, y): where the feet stand; s: how high it is."""
    X = lambda q: [(x + flip * a * s, y + b * s) for a, b in q]  # noqa: E731
    if legs:
        for a in (-.10, .10):
            c.stroke(X([(a, .24), (a, .06)]), w * .9, K, 0); c.fill(X([(a - .06, .0), (a + .11, .0), (a + .11, .05), (a + .04, .09), (a + .04, .15), (a - .06, .15)]), boots, w * .6)
    for k in range(4):                                                                           # a mohawk, badly combed
        a = -.13 + .085 * k; c.fill(X([(a - .05, .86 - .012 * k), (a - .075 + .02 * k, 1.06 + .035 * (k % 2)), (a + .06, .90)]), tuft, w * .8)
    c.fill(X([(-.34, .38), (-.62, .58), (-.58, .44), (-.66, .40), (-.56, .33), (-.34, .26)]), wing, w)
    c.fill(smooth(X([(-.36, .34), (-.36, .60), (-.24, .86), (.02, .95), (.27, .84), (.37, .58), (.33, .32), (.14, .18), (-.16, .18)])), col, w)
    m = c.mask(smooth(X([(-.36, .34), (-.36, .60), (-.24, .86), (.02, .95), (.27, .84), (.37, .58), (.33, .32), (.14, .18), (-.16, .18)])))
    if belly:
        inside(c, m, lambda: c.fill(X([tuple(q) for q in oval(.12, .26, .26, .20)]), belly, w * .7))
    c.fill(smooth(X([(-.30, .56), (-.06, .54), (.0, .40), (-.12, .27), (-.36, .24), (-.42, .32)])), wing, w)
    [c.stroke(X([(-.30 + .09 * k, .30), (-.24 + .09 * k, .40)]), w * .7, K, 0) for k in range(3)]
    for a, r in ((.02, .125), (.25, .105)):
        awake(c, x + flip * a * s, y + .67 * s, r * s, (look[0] * flip, look[1]), w * .7, brow=brow, side=flip * (1 if a < .1 else -1))
    if open_:
        c.fill(X([(.10, .55), (.30, .60), (.48, .50), (.30, .50)]), beak, w * .8); c.fill(X([(.12, .50), (.42, .44), (.30, .38), (.14, .42)]), beak, w * .8)
    else:
        c.fill(X([(.09, .55), (.24, .59), (.44, .48), (.22, .42), (.10, .45)]), beak, w * .8); c.stroke(X([(.12, .49), (.40, .485)]), w * .6, K, 0)


def snore(c, x, y, r, w, n=3, dx=1.0, dy=1.0):
    """Bubbles of sleep."""
    for k in range(n):
        q = r * (1 + .55 * k); c.disc(x + dx * r * (1.9 * k + .35 * k * k), y + dy * r * (1.7 * k), q, "#ffffff", w); c.stroke(oval(x + dx * r * (1.9 * k + .35 * k * k), y + dy * r * (1.7 * k), q * .6, n=8, a0=100, a1=170), w * .7, SKY, 0)


# ================================================================================================= ground, decks, paths
def p_curls():
    """You look down on cloud: lump over lump, a curl in every second one."""
    L = 12.0; c = cp.Wrap(L, L, "#ffffff", 85.33, 2, 5, size=(1024, 1024)); c.wrap = "x"; r = np.random.default_rng(23); S = []; dark = "#cfe2e2"
    for j in range(5):
        for i in range(4):
            S.append(((i + .5 * (j % 2) + r.uniform(-.13, .13)) * 3.0, (j + r.uniform(-.12, .12)) * 2.4, r.uniform(1.62, 2.02), len(S)))
    for x, y, R, k in sorted([(x, y + d * L, R, k) for x, y, R, k in S for d in (-1, 0, 1)], key=lambda q: -q[1]):
        if y < -3 or y > L + 3:
            continue
        m = c.mask(oval(x, y, R, R * .92)); c.lay(m, ("#ffffff", "#eaf6f4", "#ffffff", "#f4fbfa", "#dfeeed")[(k * 7) % 5])

        def fill(x=x, y=y, R=R, k=k):
            kind = k % 5
            if kind in (0, 3):                                                                   # the curl
                t = np.linspace(0, 1, 46); a = np.radians(35 + 520 * t); q = R * (.66 * (1 - t) ** .85 + .05); c.stroke(np.stack([x + .10 * R + q * np.cos(a), y + .30 * R + q * .86 * np.sin(a)], 1), [.10, .13, .10, .05], K, .2)
            elif kind == 1:                                                                      # an echo of the edge
                for f, w in ((.80, .085), (.62, .06)):
                    c.stroke(np.stack([x + R * f * np.cos(np.radians(np.linspace(38, 142, 20))), y + R * .92 * f * np.sin(np.radians(np.linspace(38, 142, 20)))], 1), [.02, w, .02], K, .2)
            elif kind == 2:
                c.dots(lambda X, Y: np.clip(1.15 - np.hypot((X - x + 6) % 12 - 6, Y - y - R * .9) / (R * 1.0), 0, .55), dark, .22, 32)
            elif k == 9:                                                                         # one of them is asleep
                [asleep(c, x + s * .46, y + .62, .27, .075, 3) for s in (-1, 1)]; c.disc(x, y + .16, .13, K, 0, ry=.10); [c.disc(x + s * .82, y + .36, .15, "#ffd0cf", 0, ry=.10) for s in (-1, 1)]
            elif k == 14:                                                                        # a small feather came down here
                q = [(x - .62, y + .20), (x + .02, y + .62), (x + .58, y + .92)]; c.limb(q, [.10, .42, .06], "#ffffff", .055); c.stroke(q, .045, K, 0)
        inside(c, m, fill); a = np.radians(np.linspace(-28, 208, 60)); c.stroke(np.stack([x + R * np.cos(a), y + R * .92 * np.sin(a)], 1), [.03, .12, .17, .19, .15, .11, .03], K, .22)
    return c.array(0.010, 1)


KW, KU, KD = 3.0, 1.45, 2.55                                                                    # a kite: width, above and below the crossing


def p_kites():
    """Every piece of the floor is a kite: point up, point down. Four of them have an opinion."""
    L = 12.0; c = cp.Wrap(L, L, "#ffffff", 85.33, 2, 4, size=(1024, 1024)); H = KU + KD; r = np.random.default_rng(5); n = 0; a, b, d = "#ffffff", "#e6e8f0", "#cfd3e4"; lines = []
    for j in range(3):
        for i in range(4):
            for up in (1, -1):
                x, y = (i + (.5 if up < 0 else 0)) * KW, j * H + (KU if up < 0 else 0); P = lambda u, v, x=x, y=y, up=up: (x + u, y + up * v)  # noqa: E731
                T, B, R_, L_ = P(0, KU), P(0, -KD), P(KW / 2, 0), P(-KW / 2, 0); O = P(0, 0); m = c.mask([T, R_, B, L_]); k = n; n += 1; tone = [(a, b), (b, a), (a, a), (b, b)][(i + 2 * j + (up < 0)) % 4] if k not in (3, 10, 16, 21) else ("#ffffff", "#ffffff"); tone = {2: ("#ff9d86", "#ff8a78"), 13: ("#ff8a78", "#ff9d86"), 19: ("#ff9d86", "#ff8a78")}.get(k, tone)   # coral stays coral on a floor of any warm color
                c.lay(c.mask([T, R_, O]), tone[0]); c.lay(c.mask([R_, B, O]), tone[1]); c.lay(c.mask([B, L_, O]), tone[0]); c.lay(c.mask([L_, T, O]), tone[1])

                def fill(k=k, x=x, y=y, up=up, P=P):
                    if k in (3, 16):                                                             # it saw the ground
                        for s in (-1, 1):
                            awake(c, *P(s * .42, .12), .27, (0, -.7 * up), .055, brow=.8 * up, side=-s)
                        c.stroke([P(-.30, -.72), P(-.12, -.58), P(.08, -.70), P(.28, -.56)], .075, K, .1)
                    elif k == 10:
                        [asleep(c, *P(s * .42, .10), .25, .065, 3, happy=up < 0) for s in (-1, 1)]; c.disc(*P(0, -.52), .13, K, 0)
                    elif k == 21:
                        c.fill(smooth([P(-.72, -.02), P(0, .52), P(.72, -.02), P(0, -.50)]), "#ffffff", .07); c.disc(*P(0, 0), .30, K, 0); c.disc(*P(.10, .10), .08, "#ffffff", 0)
                    elif k in (2, 13, 19):
                        [c.stroke([P(-1.5, q - 1.1), P(1.5, q + 1.1)], .20, "#ffd9c4", .1) for q in ((-1.6, -.8, 0, .8) if k == 13 else (-.9,))]
                    elif k % 6 == 1:
                        c.dots(lambda X, Y: .30 + 0 * X, d, .28, 32)
                    elif k % 6 == 4:
                        [c.stroke([P(-2 + q, -2.6), P(-2 + q, 1.6)], .10, d, .1) for q in np.arange(0, 4, .42)]
                    if k not in (3, 10, 16, 21):
                        c.stroke([T, B], .055, d if k % 3 else K, .15); c.stroke([L_, R_], .055, d if k % 3 else K, .15)
                    q = np.linspace(0, 1, 6); [c.stroke([P(s * .10, -KD + .55 + .16 * z), P(s * .34, -KD + .64 + .16 * z - .10)], .04, K, 0) for s in (-1, 1) for z in (0,)] if k % 4 == 0 else q
                inside(c, m, fill); lines += [(T, R_), (R_, B), (B, L_), (L_, T)]
    for p, q in lines:
        c.stroke([p, q], .105, K, .22)
    return c.array(0.010, 2)


WIND = (5.6, 11.2)                                                                              # across, along


def p_wind():
    w, L = WIND; c = cp.Wrap(w, L, LEMON, 91.4, 2, 3, size=(512, 1024)); c.wrap = "y"; r = np.random.default_rng(8); two = 2 * math.pi / L
    c.dots(lambda X, Y: np.clip((X - w * .58) / (w * .5), 0, .5), "#ffcf3e", .19, 32); ys = np.linspace(0, L, 57)
    for x0, y0, ln, s, cu in ((1.75, .5, 4.2, 1, 1), (3.55, 2.3, 4.8, -1, 1), (2.45, 5.9, 4.6, 1, -1), (3.95, 8.0, 3.6, -1, -1)):   # the wind itself: long strokes that end in a curl
        t = np.linspace(0, 1, 24); q = np.stack([x0 + .16 * np.sin(5 * t + x0), y0 + ln * t], 1); e = q[-1]; a = np.radians(np.linspace(0, 400, 30)); R = .46 * (1 - np.linspace(0, .74, 30)); q2 = np.stack([e[0] + s * .46 - s * R * np.cos(a), e[1] + R * np.sin(a)], 1); q = np.concatenate([q, q2[1:]])
        c.stroke(q, [.06, .24, .30, .28, .24, .14], K, .12); c.stroke(q[1:-1], [.02, .12, .17, .16, .13, .05], "#ffffff" if cu > 0 else CORAL, .12)
    for x, y, t in ((2.9, .9, 20), (1.55, 7.2, -30), (4.05, 6.4, 65)):                            # feathers going the same way
        d = np.array([math.sin(math.radians(t)), math.cos(math.radians(t))]); p = np.array([x, y]); c.limb([p - d * .40, p + d * .05, p + d * .42], [.05, .27, .04], CREAM, .045); c.stroke([p - d * .52, p + d * .34], .035, K, 0)
    for s in (0, 1):                                                                             # a line of bunting on either side
        X = lambda v, s=s: w - v if s else v  # noqa: E731
        c.lay(c.mask([(X(0), 0), (X(.42), 0), (X(.42), L), (X(0), L)]), K); n = 14
        for k in range(n):
            y0, y1 = L * k / n + .05, L * (k + 1) / n - .05; c.fill([(X(.36), y0), (X(.36), y1), (X(1.02), (y0 + y1) / 2)], (CORAL, CREAM, BLUE, CREAM, TEAL, CREAM, CORAL)[(k + 3 * s) % 7], .065)
        c.lay(c.mask([(X(.17), 0), (X(.34), 0), (X(.34), L), (X(.17), L)]), CREAM)
        for y in np.arange(0, L, .4):
            c.stroke([(X(.17), y), (X(.34), y + .16)], .035, K, 0)
    return c.array(0.010, 3)


BANK = 26.0


def p_banks():
    """Four rows of cloud piled up, seen from the side; the lowest stands in front. Some of the lumps are asleep."""
    c = cp.Wrap(BANK, BANK, "#ffffff", 29.54, 2, 7, size=(768, 768)); c.wrap = "x"; r = np.random.default_rng(31); H = BANK / 4; rows = []
    for j in range(4):
        n = (6, 7, 6, 7)[j]; x = 0.0; L = []
        for i in range(n):
            R = r.uniform(2.1, 3.3); L.append(((i + r.uniform(-.12, .12)) * BANK / n + (j % 2) * 1.9, r.uniform(-1.2, .9), R))
        rows.append(L)
    for v in range(7, -4, -1):
        j = v % 4; y0 = v * H; L = [(x, y0 + 1.2 + d, R) for x, d, R in rows[j]]; body = L + [(x + BANK / 14, y0 - 1.4, 3.2) for x, _, _ in L]; tone = ("#ffffff", "#e9eefb", "#ffffff", "#f3f5ff")[j]; m = puff(c, body, tone, .24, ("#c2cdf0", lambda X, Y, y0=y0: np.clip(.62 - (Y - y0 + 1.9) / 4.6, 0, .62), .52))

        def fill(L=L, j=j):
            for i, (x, y, R) in enumerate(L):
                k = (i * 3 + j) % 7; a = np.radians(np.linspace(50, 150, 16)); c.stroke(np.stack([x + R * .80 * np.cos(a), y + R * .80 * np.sin(a)], 1), [.03, .15, .03], K, .2) if k in (1, 4, 5) else None
                if k == 0:
                    [asleep(c, x + s * .78, y + .75, .50, .17, 3) for s in (-1, 1)]; c.disc(x, y - .22, .22, K, 0, ry=.17); [c.disc(x + s * 1.42, y + .10, .32, "#ffc2c4", 0, ry=.22) for s in (-1, 1)]
                elif k == 3:                                                                     # and one is not
                    [awake(c, x + s * .72, y + .70, .46, (.6, -.3), .13, brow=.8, side=-s) for s in (-1, 1)]; c.stroke([(x - .4, y - .35), (x, y - .20), (x + .4, y - .38)], .13, K, .1)
        inside(c, m, fill)
    return c.array(0.008, 4)


STORM = (12.0, 6.0)


def _storm(kind):
    """Thunder, off duty. x repeats after 12 m; the foot of the rock is y = 0, its crest y = 6."""
    w, h = STORM; c = cp.Wrap(w, h, ("#3f57d8", "#6a55d2")[kind], 85.33, 2, 11 + kind, size=(1024, 512)); c.wrap = "x"; r = np.random.default_rng(40 + kind); deep, mid, lite, top = (("#3044b4", "#5d7bf2", "#8ea6ff", "#fff0e0"), ("#4c3aa8", "#8a74ee", "#b3a0ff", "#ffe6da"))[kind]
    c.dots(lambda X, Y: np.clip(.72 - Y / 2.6, 0, .72), deep, .26, 32)
    back = [(x + 1.0, 4.9 + .35 * math.sin(3 * x), 1.35) for x in np.arange(0, w, 2.0)]; puff(c, back + [(x, 5.9, 1.2) for x in np.arange(0, w, 1.5)], top, .13, (ROSE, lambda X, Y: np.clip(.75 - (Y - 3.9) / 1.7, 0, .6), .24))
    for k, x in enumerate((1.5, 4.5, 7.5, 10.5)):                                               # bolts are kept under the blanket
        c.fill(zap(x + 1.55, 1.25, 1.35, 1 if k % 2 else -1, (12, -14)[k % 2]), LEMON, .085)
    A = [(1.0, 2.6, 1.15), (2.3, 3.4, 1.45), (3.9, 3.3, 1.30), (5.0, 2.5, 1.05), (2.4, 2.3, 1.4), (3.7, 2.2, 1.3)]; B = [(7.0, 2.5, 1.10), (8.2, 3.3, 1.35), (9.7, 3.5, 1.45), (11.0, 2.7, 1.15), (8.4, 2.2, 1.3), (9.8, 2.2, 1.35)]
    for n, (L, col) in enumerate(((A, mid), (B, lite if kind else mid))):
        x, y = (3.05, 2.65) if n == 0 else (9.0, 2.65); m = puff(c, L, col, .13, (lite if col == mid else "#d8ccff", lambda X, Y: np.clip((Y - 3.0) / 1.8, 0, .55), .24))

        def fill(x=x, y=y, n=n):
            for a, b, R in L[:4]:
                q = np.radians(np.linspace(60, 150, 14)); c.stroke(np.stack([a + R * .78 * np.cos(q), b + R * .78 * np.sin(q)], 1), [.02, .085, .02], K, .2)
            [c.disc(x + s * 1.18, y - .30, .27, CORAL if kind else ROSE, 0, ry=.18) for s in (-1, 1)]
        inside(c, m, fill)
        if n == 0 or kind == 1:
            [asleep(c, x + s * .62, y + .18, .40, .115, 3) for s in (-1, 1)]; c.disc(x, y - .42, .17, K, 0, ry=.14); snore(c, x + .55, y - .72, .13, .05, 3, 1, -.35) if kind == 0 else None
            if kind == 1 and n == 0:                                                             # it dribbles
                c.fill(smooth([(x + .10, y - .50), (x + .24, y - .95), (x + .10, y - 1.12), (x - .02, y - .95)]), SKY, .05)
        else:                                                                                    # somebody woke this one
            awake(c, x - .62, y + .18, .42, (.6, -.3), .10, LEMON, brow=0, lid=.36, lidc=mid); asleep(c, x + .62, y + .18, .40, .115, 3); c.stroke([(x - .5, y - .52), (x - .15, y - .42), (x + .2, y - .56), (x + .5, y - .44)], .11, K, .1)
    c.lay(c.mask([(0, 0), (w, 0), (w, .16), (0, .16)]), K); c.lay(c.mask([(0, 5.80), (w, 5.80), (w, 6), (0, 6)]), top); return c


def p_storms():
    return np.concatenate([_storm(1).array(0.010, 6), _storm(0).array(0.010, 5)], 0)


def _rockbird(k):
    """Half of a boulder: 2 wide, 1 high; the same picture again on its other side. Wings fold where the two halves meet."""
    c = cp.Wrap(2, 1, "#ffffff", 256, 2, 30 + k, size=(512, 256)); c.wrap = "x"; body, wing, cap, bill = ((SKY, BLUE, CREAM, SUN), (CORAL, "#c93f52", "#ffc9b0", LEMON), ("#ffd94a", "#f0962e", CREAM, CORAL), (LILAC, "#7a62dc", "#e6deff", SUN))[k]; w = .030
    c.lay(c.mask([(0, 0), (2, 0), (2, 1), (0, 1)]), body); c.dots(lambda X, Y: np.clip(.45 - Y, 0, .45), wing, .075, 32); c.fill([(0, .80), (2, .80), (2, 1.2), (0, 1.2)], cap, 0); c.stroke([(x, .80 + .035 * math.sin(x * 9.42)) for x in np.linspace(0, 2, 60)], w, K, .1)
    c.fill(smooth([(.62, -.1), (.66, .26), (1, .36), (1.34, .26), (1.38, -.1)]), cap, w)
    for s in (-1, 1):
        q = [(1 + s * (1.02), .58), (1 + s * .62, .62), (1 + s * .56, .34), (1 + s * .72, .12), (1 + s * 1.02, .05)]; c.fill(q, wing, w); [c.stroke([(1 + s * (.66 + .10 * j), .16 + .02 * j), (1 + s * (.70 + .10 * j), .34)], w * .8, K, 0) for j in range(3)]
    if k == 3:                                                                                   # this one has given up and sleeps
        [asleep(c, 1 + s * .17, .60, .115, .030, 3) for s in (-1, 1)]
    else:
        [awake(c, 1 + s * .165, .61, .135, ((.5, -.3), (-.6, -.1), (0, -.7))[k], .030, brow=.9, side=-s) for s in (-1, 1)]
    c.fill([(.88, .47), (1.0, .53), (1.12, .47), (1.0, .32)], bill, w * .9); c.stroke([(.90, .455), (1.0, .425), (1.10, .455)], w * .7, K, 0); [c.stroke([(1 + a, .16), (1 + a + .05, .11), (1 + a + .10, .16)], w * .7, K, 0) for a in (-.26, -.05, .16)]
    return c


def p_birds():
    a = [_rockbird(k).array(0.012, 10 + k) for k in range(4)]; return np.concatenate([np.concatenate([a[0], a[1]], 1), np.concatenate([a[2], a[3]], 1)], 0)


# ================================================================================================= heads, one unit square each
def _head(back, ray, seed, at=(.5, .48)):
    c = ink.Ink(1, 1, K, 448, 2, seed, size=(448, 448)); c.line = .026; m = c.mask([(.040, .040), (.960, .040), (.960, .960), (.040, .960)]); c.lay(m, back); c.clip = m; c.rays(at[0], at[1], 14, .1, 1.0, ray, seed, .5); return c


def h_crow():
    c = _head(LEMON, "#ffea86", 1); bird(c, .47, .07, .80, BLUE, INDIGO, 1, (.4, -.5), CORAL, SUN, True, CORAL, .026, SKY); return c


def h_sun():
    """It has been up all night."""
    c = _head(SKY, "#8fd8ff", 2); L = .026
    for k in range(12):
        a = math.radians(30 * k + 8); q = .455 if k % 2 else .40; c.fill([(.5 + .27 * math.cos(a - .17), .49 + .27 * math.sin(a - .17)), (.5 + q * math.cos(a), .49 + q * math.sin(a)), (.5 + .27 * math.cos(a + .17), .49 + .27 * math.sin(a + .17))], CORAL if k % 2 else APRICOT, L * .8)
    c.disc(.5, .49, .30, SUN, L); c.dots(lambda X, Y: np.where(np.hypot(X - .5, Y - .49) < .285, np.clip(.75 - (Y - .2) * 2.2, 0, .7), 0), "#ff8f3e", .045)
    for s in (-1, 1):
        awake(c, .5 + s * .115, .555, .082, (-.4 * s, -.5), .018, brow=1.0, side=-s); [c.stroke(np.stack([.5 + s * .115 + .085 * np.cos(np.radians(np.linspace(215, 325, 9))), .548 - .028 * j + .085 * np.sin(np.radians(np.linspace(215, 325, 9)))], 1), .015, K, 0) for j in (1, 2)]
    c.stroke([(.36, .36), (.42, .385), (.47, .35), (.53, .385), (.58, .35), (.64, .375)], .026, K, .1); c.fill(smooth([(.735, .72), (.775, .64), (.74, .59), (.70, .64)]), "#ffffff", .016); return c


def h_nap():
    """Thunder in a nightcap."""
    c = _head(INDIGO, "#3a3fb8", 3); L = .024
    [c.fill(star(x, y, .035, 4, .3), CREAM, 0) for x, y in ((.12, .82), (.86, .60), (.18, .58), (.90, .14), (.70, .90))]
    c.fill(zap(.32, .19, .24, -1, -8), LEMON, L * .8); c.fill(zap(.70, .17, .22, 1, 10), LEMON, L * .8); m = puff(c, [(.24, .42, .13), (.40, .52, .19), (.60, .53, .19), (.77, .42, .13), (.42, .38, .15), (.60, .38, .15)], LILAC, L, ("#8a7aec", lambda X, Y: np.clip(.8 - (Y - .22) * 2.6, 0, .7), .045)); del m
    c.fill(smooth([(.26, .66), (.40, .86), (.62, .90), (.86, .72), (.80, .68), (.66, .76), (.72, .62), (.50, .60)]), CORAL, L); [c.stroke([(.40 + .12 * j, .62), (.44 + .12 * j, .84 - .02 * j)], .030, CREAM, 0) for j in range(3)]; c.stroke([(.25, .655), (.50, .605), (.735, .625)], .062, K, 0); c.stroke([(.25, .655), (.50, .605), (.735, .625)], .038, CREAM, 0); c.disc(.86, .69, .055, CREAM, L * .8)
    [asleep(c, .5 + s * .125, .455, .072, .022, 3) for s in (-1, 1)]; c.disc(.5, .335, .033, K, 0); [c.disc(.5 + s * .215, .37, .040, ROSE, 0, ry=.026) for s in (-1, 1)]; return c


def h_window():
    """Somebody is at home and would rather not be."""
    c = _head(CORAL, "#ff8573", 4); L = .024; c.lay(c.mask([(.26, .24), (.74, .24), (.74, .80), (.26, .80)]), K); c.fill([(.22, .20), (.78, .20), (.78, .84), (.22, .84)], CREAM, L); c.lay(c.mask([(.28, .26), (.72, .26), (.72, .78), (.28, .78)]), K)
    for s in (-1, 1):
        q = [(.5 + s * .28, .22), (.5 + s * .47, .17), (.5 + s * .47, .87), (.5 + s * .28, .82)]; c.fill(q, TEAL, L); [c.stroke([(.5 + s * .31, .30 + .085 * j), (.5 + s * .44, .285 + .09 * j)], .020, K, 0) for j in range(6)]
        awake(c, .5 + s * .092, .545, .076, (-.6, -.2), .016, LEMON, brow=0)
    c.stroke([(.40, .695), (.455, .665)], .022, LEMON, 0); c.stroke([(.60, .695), (.545, .665)], .022, LEMON, 0); c.fill([(.17, .115), (.83, .115), (.83, .20), (.17, .20)], SUN, L)
    for x, col in ((.27, ROSE), (.44, LEMON), (.60, CREAM), (.75, ROSE)):                          # flowers with toothache
        c.stroke([(x, .20), (x + .01, .30)], .020, K, 0); c.fill(star(x + .01, .325, .060, 6, .55), col, .015); c.disc(x + .01, .325, .017, K, 0)
    return c


def h_brolly():
    """An umbrella that hangs head down all day."""
    c = _head(MINT, "#a6f2dd", 5); L = .026; c.stroke([(.5, .30), (.5, .885), (.545, .935), (.60, .90)], .055, K, 0); c.stroke([(.5, .30), (.5, .885), (.545, .935), (.60, .90)], .024, SUN, 0)
    q = [(.5, .14), (.24, .22), (.07, .46), (.09, .74), (.19, .60), (.29, .74), (.395, .60), (.5, .74), (.605, .60), (.71, .74), (.81, .60), (.91, .74), (.93, .46), (.76, .22)]; c.fill(q, INDIGO, L)
    for u in (-.21, 0, .21):
        c.stroke([(.5, .15), (.5 + u * 1.25, .42), (.5 + u, .735)], [.022, .014], K, 0)
    inside(c, c.mask(q), lambda: c.dots(lambda X, Y: np.where(Y < .56, np.clip((.52 - Y) * 1.5, 0, .5), 0), BLUE, .042))
    [c.fill([(.5 + s * .06, .43), (.5 + s * .235, .335), (.5 + s * .20, .49)], LEMON, .016) for s in (-1, 1)]; [c.disc(.5 + s * .165, .415, .020, K, 0) for s in (-1, 1)]; c.fill([(.38, .285), (.62, .285), (.56, .225), (.44, .225)], K, 0); [c.fill([(x - .022, .286), (x + .022, .286), (x, .235)], CREAM, 0) for x in (.42, .5, .58)]; c.fill([(.47, .15), (.53, .15), (.5, .07)], CORAL, .018); return c


def h_koi():
    """A windsock with teeth."""
    c = _head(BLUE, "#5a80f6", 6); L = .026
    for k in range(4):
        c.stroke([(.03, .20 + .19 * k), (.30, .23 + .19 * k), (.58, .18 + .19 * k), (.97, .22 + .19 * k)], .020, SKY, .2)
    q = smooth([(.10, .52), (.20, .74), (.46, .82), (.70, .70), (.80, .52), (.70, .34), (.46, .22), (.20, .30)]); c.fill([(.70, .52), (.95, .80), (.90, .52), (.95, .20)], CORAL, L); c.fill(q, CORAL, L); m = c.mask(q)

    def body():
        for j in range(4):
            x = .52 + .085 * j; c.stroke(np.stack([x + .075 * np.cos(np.radians(np.linspace(-85, 85, 12))), .52 + .30 * np.sin(np.radians(np.linspace(-85, 85, 12)))], 1), .024, K, 0)
        c.fill([(.05, .52), (.30, .60), (.42, .50), (.28, .36), (.05, .34)], K, 0)
        for k in range(4):
            x = .13 + .065 * k; c.fill([(x - .032, .575 + .012 * k), (x + .032, .592 + .010 * k), (x + .002, .505)], CREAM, 0); c.fill([(x - .028, .33 + .012 * k), (x + .036, .34 + .014 * k), (x + .010, .425)], CREAM, 0)
    inside(c, m, body); c.stroke(np.r_[q, q[:1]], L, K, .1); awake(c, .36, .685, .082, (.2, -.6), .018, brow=.8, side=1); c.fill([(.44, .83), (.62, .95), (.66, .74)], LEMON, L * .8); return c


def h_teacup():
    """A storm in one."""
    c = _head(APRICOT, "#ffbd80", 7); L = .026; c.fill(zap(.30, .76, .26, -1, 14), LEMON, L * .8); c.fill(zap(.74, .77, .24, 1, -14), LEMON, L * .8); puff(c, [(.30, .55, .11), (.42, .65, .14), (.58, .67, .15), (.71, .56, .11), (.50, .55, .14)], INDIGO, L, (BLUE, lambda X, Y: np.clip((Y - .52) * 2.2, 0, .6), .042))
    for s in (-1, 1):
        c.fill([(.5 + s * .045, .585), (.5 + s * .165, .645), (.5 + s * .145, .555)], LEMON, 0)
    c.disc(.80, .33, .115, K, 0); c.disc(.80, .33, .092, CREAM, 0); c.disc(.80, .33, .058, K, 0); c.disc(.80, .33, .036, APRICOT, 0); c.fill(smooth([(.17, .50), (.20, .28), (.33, .15), (.67, .15), (.80, .28), (.83, .50)], 6), CREAM, L); c.fill([(.17, .46), (.83, .46), (.835, .515), (.165, .515)], CORAL, L * .8)
    c.stroke([(.27, .32), (.33, .28), (.40, .33), (.47, .28), (.54, .33), (.61, .28), (.68, .33), (.73, .29)], .032, BLUE, 0); c.fill(smooth([(.12, .11), (.5, .075), (.88, .11), (.70, .155), (.30, .155)]), CORAL, L); return c


def h_rooster():
    """The weathercock has been round too often."""
    c = _head(ROSE, "#ffbcc6", 8); L = .026; c.fill(smooth([(.20, .04), (.24, .34), (.32, .52), (.68, .52), (.78, .34), (.82, .04)]), CREAM, L); [c.fill([(.28 + .11 * j, .04), (.33 + .11 * j, .22 + .03 * (j % 2)), (.40 + .11 * j, .04)], APRICOT, .016) for j in range(4)]
    for k, (a, h) in enumerate(((.24, .80), (.36, .93), (.50, .96), (.64, .93), (.75, .80))):
        c.fill([(a - .055, .66), (a - .02, h), (a + .075, .66)], RED, L * .8)
    c.fill(smooth([(.24, .52), (.26, .72), (.5, .80), (.74, .72), (.76, .52), (.64, .40), (.36, .40)]), CREAM, L)
    for s in (-1, 1):                                                                            # dizzy
        c.disc(.5 + s * .125, .615, .098, "#ffffff", .020); t = np.linspace(0, 1, 40); a = 14 * t + (s > 0) * 3; c.stroke(np.stack([.5 + s * .125 + .078 * (1 - t) * np.cos(a), .615 + .078 * (1 - t) * np.sin(a)], 1), .016, K, 0)
    c.fill([(.38, .50), (.5, .545), (.62, .50), (.5, .37)], SUN, L * .8); c.stroke([(.40, .485), (.5, .455), (.60, .485)], .016, K, 0); [c.fill(smooth([(.5 + s * .035, .40), (.5 + s * .085, .33), (.5 + s * .045, .27), (.5 + s * .005, .33)]), RED, .018) for s in (-1, 1)]; return c


HEADS = [h_crow, h_nap, h_window, h_koi, h_sun, h_brolly, h_teacup, h_rooster]


def p_faces():
    """Two columns of four, the first at the bottom left, upward."""
    a = [f().array(0.012, 20 + k) for k, f in enumerate(HEADS)]; return np.concatenate([np.concatenate(a[q:q + 4][::-1], 0) for q in (0, 4)], 1)


# ================================================================================================= broad pictures, 2 : 1. OUT: the outline of the ones that are also cut out and laid on the floor
BW, BH = 672, 336


def _board(back, ray, seed, at=(1.0, .48)):
    c = ink.Ink(2, 1, K, 336, 2, seed, size=(BW, BH)); c.line = .024; m = c.mask([(.030, .030), (1.970, .030), (1.970, .970), (.030, .970)]); c.lay(m, back); c.clip = m; c.rays(at[0], at[1], 22, .1, 1.5, ray, seed, .5); return c


NAP = [(.30, .36, .17), (.50, .54, .21), (.78, .64, .24), (1.10, .66, .25), (1.40, .56, .22), (1.66, .38, .18), (.55, .32, .20), (.85, .32, .22), (1.15, .32, .22), (1.45, .32, .20)]


def union_outline(L, grow=0.0, n=220):
    """The outline of a cloud, seen from its middle."""
    cx, cy = np.mean([x for x, _, _ in L]), .40; out = []
    for a in np.linspace(0, 2 * math.pi, n, endpoint=False):
        d = np.array([math.cos(a), math.sin(a)]); best = 0.0
        for x, y, r in L:
            o = np.array([cx - x, cy - y]); b = o @ d; q = b * b - o @ o + (r + grow) ** 2
            if q > 0:
                best = max(best, -b + math.sqrt(q))
        out.append((cx + d[0] * best, cy + d[1] * best))
    return out


def b_nap():
    c = _board(INDIGO, "#3b41bd", 1); L = .026; [c.fill(star(x, y, .035, 4, .3), CREAM, 0) for x, y in ((.12, .82), (.24, .62), (1.88, .70), (1.74, .88), (.10, .20), (1.92, .22))]; puff(c, NAP, LILAC, L, ("#8d7eee", lambda X, Y: np.clip(.85 - (Y - .14) * 2.0, 0, .75), .050))
    for x, y, r in NAP[1:5]:
        q = np.radians(np.linspace(65, 145, 12)); c.stroke(np.stack([x + r * .78 * np.cos(q), y + r * .78 * np.sin(q)], 1), [.004, .020, .004], K, 0)
    [asleep(c, 1 + s * .20, .47, .115, .032, 3) for s in (-1, 1)]; c.disc(1, .315, .050, K, 0, ry=.042); [c.disc(1 + s * .37, .36, .075, ROSE, 0, ry=.048) for s in (-1, 1)]; [c.fill(zap(x, .215, .20, f, t), LEMON, .018) for x, f, t in ((.46, -1, -20), (1.52, 1, 20))]; snore(c, 1.10, .245, .030, .012, 3, 1.3, -.5); return c


SOCK = [(.10, .50), (.16, .76), (.40, .84), (.90, .74), (1.40, .66), (1.62, .74), (1.90, .86), (1.80, .54), (1.92, .22), (1.62, .36), (1.40, .38), (.90, .24), (.40, .14), (.16, .24)]


def b_sock():
    """A windsock that bites."""
    c = _board(SKY, "#8ad6ff", 2, (.1, .5)); L = .026; q = smooth(SOCK); c.fill(q, CREAM, L); m = c.mask(q)

    def body():
        for k in range(5):
            x = .78 + .28 * k; c.fill([(x, -.1), (x + .14, -.1), (x + .14, 1.1), (x, 1.1)], CORAL, .018)
        c.dots(lambda X, Y: np.clip(.42 - Y, 0, .4) * 1.4 * (X > .5), "#b8425c", .045); c.fill(smooth([(.0, .50), (.05, .70), (.34, .66), (.56, .50), (.34, .30), (.05, .26)]), K, 0)
        for k in range(6):
            x = .13 + .068 * k; t = .67 - .014 * k * (k > 2); c.fill([(x - .034, t + .02), (x + .034, t + .015), (x, t - .125)], CREAM, .010); b = .315 + .014 * k * (k > 2); c.fill([(x - .034, b - .03), (x + .034, b - .02), (x, b + .105)], CREAM, .010)
    inside(c, m, body); c.stroke(np.r_[q, q[:1]], L, K, .1); awake(c, .545, .665, .090, (-.5, -.4), .020, LEMON, brow=0); c.stroke([(.44, .775), (.66, .735)], .036, K, 0); return c


CROW = [(.16, .46), (.36, .60), (.42, .78), (.62, .90), (.86, .92), (1.06, .84), (1.18, .74), (1.42, .86), (1.80, .84), (1.66, .70), (1.86, .62), (1.62, .54), (1.76, .40), (1.46, .40), (1.20, .24), (.90, .13), (.60, .15), (.42, .28), (.40, .40)]


def b_crow():
    """Fell off the line. Does not want to talk about it."""
    c = _board(LEMON, "#ffec8c", 3, (.8, .5)); L = .026; q = smooth(CROW); c.fill(q, BLUE, L); m = c.mask(q)

    def body():
        c.dots(lambda X, Y: np.clip(.62 - Y * 1.3, 0, .55), INDIGO, .048); c.fill(smooth([(.92, .60), (1.20, .72), (1.52, .66), (1.44, .54), (1.58, .46), (1.30, .42), (1.02, .36)]), INDIGO, L); [c.stroke([(1.12 + .12 * j, .46 + .01 * j), (1.24 + .12 * j, .56 + .01 * j)], .018, SKY, 0) for j in range(3)]
        c.fill(smooth([(.60, .15), (.66, .32), (.92, .34), (1.16, .24), (.9, .05)]), SKY, L)
    inside(c, m, body); c.stroke(np.r_[q, q[:1]], L, K, .1); c.fill([(.42, .57), (.10, .50), (.15, .44), (.42, .38)], SUN, L); c.stroke([(.13, .475), (.40, .475)], .018, K, 0)
    for x, y, r in ((.56, .62, .115), (.80, .64, .105)):                                          # crosses would be too sad: one eye spins, the other looks for the line
        c.disc(x, y, r, "#ffffff", .020)
    t = np.linspace(0, 1, 40); c.stroke(np.stack([.56 + .092 * (1 - t) * np.cos(13 * t), .62 + .092 * (1 - t) * np.sin(13 * t)], 1), .016, K, 0); c.disc(.80, .70, .036, K, 0); c.stroke([(.45, .80), (.63, .765)], .030, K, 0); c.stroke([(.91, .80), (.74, .775)], .030, K, 0); return c


def b_wash():
    """Washing day at number thirteen."""
    c = _board(MINT, "#a8f3df", 4, (1, 1.2)); L = .022; X = np.linspace(0, 2, 40); f = lambda x: .865 - .07 * math.sin(math.pi * x / 2)  # noqa: E731
    puff(c, [(x, .02, .13 + .05 * ((k * 3) % 4) / 3) for k, x in enumerate(np.arange(0, 2.1, .21))], CREAM, L); c.stroke([(x, f(x)) for x in X], .018, K, 0)

    def peg(x):
        c.fill([(x - .014, f(x) - .045), (x + .014, f(x) - .045), (x + .014, f(x) + .045), (x - .014, f(x) + .045)], SUN, .010)
    y = f(.24); c.fill([(.10, y), (.38, y), (.46, y - .15), (.39, y - .19), (.36, y - .13), (.36, y - .46), (.12, y - .46), (.12, y - .13), (.09, y - .19), (.02, y - .15)], INDIGO, L); c.stroke([(.24, y - .08), (.24, y - .42)], .020, CREAM, 0)   # a shirt with somebody's ribs
    [c.stroke(np.stack([.24 + s * np.linspace(.01, .085, 6), y - .13 - .075 * j - .035 * np.linspace(0, 1, 6) ** 2], 1), .018, CREAM, 0) for s in (-1, 1) for j in range(4)]; peg(.14); peg(.34)
    for k, (x, col) in enumerate(((.55, CORAL), (.72, BLUE))):                                     # odd socks
        y = f(x); q = [(x - .05, y), (x + .05, y), (x + .055, y - .24), (x + .17, y - .33), (x + .16, y - .42), (x + .02, y - .41), (x - .055, y - .30)]; c.fill(q, CREAM, L); m = c.mask(q); inside(c, m, lambda x=x, y=y, col=col: [c.lay(c.mask([(x - .2, y - .07 - .11 * j), (x + .3, y - .07 - .11 * j), (x + .3, y - .13 - .11 * j), (x - .2, y - .13 - .11 * j)]), col) for j in range(4)]); c.stroke(q + q[:1], L, K, .1); peg(x)
    y = f(1.09); q = [(.93, y), (1.25, y), (1.30, y - .48), (1.235, y - .43), (1.17, y - .50), (1.09, y - .43), (1.01, y - .50), (.945, y - .43), (.88, y - .48)]; c.fill(q, "#ffffff", L); [c.disc(1.09 + s * .075, y - .18, .042, K, 0, ry=.060) for s in (-1, 1)]; c.disc(1.09, y - .32, .030, K, 0, ry=.045); peg(.97); peg(1.21)
    y = f(1.52); q = [(1.38, y), (1.66, y), (1.70, y - .22), (1.575, y - .235), (1.52, y - .15), (1.465, y - .235), (1.34, y - .22)]; c.fill(q, LEMON, L); [c.fill(star(a, y - b, .036, 5), CORAL, 0) for a, b in ((1.44, .07), (1.60, .08), (1.41, .17), (1.63, .175))]; peg(1.42); peg(1.62)
    y = f(1.86); c.fill([(1.78, y), (1.95, y), (1.95, y - .40), (1.865, y - .33), (1.78, y - .40)], CORAL, L); c.fill(zap(1.862, y - .17, .20), LEMON, .012); peg(1.86); return c


def b_street():
    """The village looks out of its windows."""
    c = _board(SKY, "#8ad6ff", 5, (1, .1)); L = .022; r = np.random.default_rng(3)
    for k, (x, w, h, col, roof) in enumerate(((.02, .42, .52, CORAL, INDIGO), (.42, .34, .66, LEMON, CORAL), (.75, .46, .50, CREAM, TEAL), (1.20, .36, .70, ROSE, INDIGO), (1.55, .43, .54, MINT, CORAL))):
        c.fill([(x, -.1), (x + w, -.1), (x + w, h), (x, h)], col, L); c.fill([(x - .045, h), (x + w + .045, h), (x + w * .5 + .06 * (-1) ** k, h + .25)], roof, L); [c.stroke([(x + w * t, h + .03), (x + w * t + .035, h + .075)], .014, CREAM, 0) for t in (.25, .45, .65)]
        for j in range(2 if h > .6 else 1):                                                       # two windows are two eyes
            for s in (-1, 1):
                u, v = x + w * (.5 + s * .24), h - .15 - .24 * j; c.fill([(u - .058, v - .07), (u + .058, v - .07), (u + .058, v + .055), (u, v + .085), (u - .058, v + .055)], K if (j + k) % 3 else INDIGO, L * .7); c.disc(u + .012, v - .002, .036, LEMON if j == 0 else CREAM, 0); c.disc(u + (.020, -.004, .024)[k % 3], v - .010, .017, K, 0)
        d = x + w * .5; c.fill(smooth([(d - .075, -.1), (d - .075, .16), (d, .235), (d + .075, .16), (d + .075, -.1)], 5), K, 0); [c.fill([(d - .06 + .04 * q, .178 + .018 * (1 - abs(q - 1.5))), (d - .02 + .04 * q, .178 + .018 * (1 - abs(q - 1.5))), (d - .04 + .04 * q, .115)], CREAM, 0) for q in range(4)]
    return c


def b_tub():
    """Even thunder has a bath on Saturday."""
    c = _board(LILAC, "#c9beff", 6, (1, .6)); L = .024; [c.lay(c.mask([(x, .03), (x + .12, .03), (x + .12, .15), (x, .15)]), CORAL if k % 2 else CREAM) for k, x in enumerate(np.arange(.03, 1.97, .12))]; c.stroke([(0, .155), (2, .155)], .020, K, 0)
    c.fill(zap(.42, .80, .26, -1, 16), LEMON, .018); c.fill(zap(1.42, .82, .25, 1, -16), LEMON, .018); puff(c, [(.62, .58, .13), (.80, .70, .17), (1.02, .72, .18), (1.22, .60, .14), (.92, .56, .17)], INDIGO, L, (BLUE, lambda X, Y: np.clip((Y - .55) * 2.0, 0, .6), .045))
    [awake(c, .92 + s * .105, .655, .068, (.7, -.5), .016, LEMON, brow=0) for s in (-1, 1)]; c.stroke([(.86, .545), (.92, .562), (.98, .54)], .022, CREAM, 0)
    c.fill([(1.62, .50), (1.62, .80), (1.52, .86), (1.40, .82), (1.40, .74), (1.46, .74), (1.48, .79), (1.55, .78), (1.55, .50)], SUN, L * .8); c.fill(smooth([(.28, .52), (.32, .32), (.46, .22), (1.50, .22), (1.64, .32), (1.68, .52)], 6), CREAM, L, shade=("#e4c9c6", -90, .45, .05)); c.fill(smooth([(.20, .50), (.24, .575), (1.72, .575), (1.76, .50), (1.0, .475)], 6), CREAM, L)
    [c.fill(smooth([(x - .05, .24), (x - .08, .12), (x + s * .05, .075), (x + .07, .12), (x + .05, .24)]), SUN, L * .8) for x, s in ((.52, -1), (1.44, 1))]; puff(c, [(.52, .60, .055), (.62, .64, .06), (1.28, .61, .06), (1.40, .60, .05), (.74, .585, .04), (1.16, .59, .045)], "#ffffff", .014)
    c.fill(smooth([(1.70, .20), (1.74, .30), (1.86, .30), (1.90, .21), (1.80, .165)]), LEMON, L * .8); c.disc(1.74, .335, .055, LEMON, L * .8); c.disc(1.725, .345, .012, K, 0); c.fill([(1.69, .335), (1.63, .32), (1.69, .30)], CORAL, .012); return c


def b_dial():
    """The barometer does not like what it reads."""
    c = _board(CORAL, "#ff8573", 7, (1, .5)); L = .024
    for s in (-1, 1):
        puff(c, [(1 + s * .66, .66, .10), (1 + s * .78, .72, .12), (1 + s * .90, .64, .09), (1 + s * .78, .62, .10)], CREAM, L); c.fill(zap(1 + s * .74, .32, .34, s, -8 * s), LEMON, .020); [c.fill(smooth([(1 + s * (.60 + .28 * j), .45 - .1 * j), (1 + s * (.63 + .28 * j), .37 - .1 * j), (1 + s * (.60 + .28 * j), .335 - .1 * j), (1 + s * (.57 + .28 * j), .37 - .1 * j)]), SKY, .014) for j in (0, 1)]
    c.disc(1, .5, .46, SUN, L); c.disc(1, .5, .375, CREAM, .022)
    for k in range(25):
        a = math.radians(210 - 10 * k); r0 = .325 if k % 4 else .295; c.stroke([(1 + r0 * math.cos(a), .5 + r0 * math.sin(a)), (1 + .355 * math.cos(a), .5 + .355 * math.sin(a))], .012 if k % 4 else .022, K if k < 17 else RED, 0)
    [awake(c, 1 + s * .125, .56, .078, (-.2 * s, -.2), .018, brow=-.8, side=-s) for s in (-1, 1)]; c.fill([(.83, .39), (1.17, .39), (1.14, .265), (.86, .265)], K, 0)
    for q in range(6):
        x = .845 + .053 * q; c.lay(c.mask([(x, .335), (x + .043, .335), (x + .043, .378), (x, .378)]), CREAM); c.lay(c.mask([(x + .003, .28), (x + .040, .28), (x + .040, .322), (x + .003, .322)]), CREAM)
    c.fill([(.985, .505), (.80, .80), (1.02, .53)], RED, .016); c.disc(1, .515, .032, K, 0); return c


def b_gale():
    """The north wind, blowing."""
    c = _board(BLUE, "#527af4", 8, (.4, .5)); L = .026
    for k in range(6):
        t = np.linspace(0, 1, 26); y0 = .10 + .16 * k; q = np.stack([.86 + 1.2 * t, .42 + (y0 - .42) * (.25 + 1.0 * t) + .035 * np.sin(8 * t + k)], 1); c.stroke(q, [.03, .085, .06], K, .1); c.stroke(q, [.012, .050, .030], (CREAM, MINT, LEMON)[k % 3], .1)
    [c.fill([(x - .07, y - .02), (x - .08 + .02 * k, y + .22), (x + .08, y - .01)], CORAL, L * .8) for k, (x, y) in enumerate(((.20, .72), (.33, .80), (.47, .82), (.60, .77)))]
    c.fill(smooth([(.10, .54), (.16, .78), (.42, .88), (.68, .78), (.80, .58), (.84, .44), (.76, .26), (.56, .12), (.28, .12), (.12, .30)]), CREAM, L, shade=("#e2bfc6", -70, .42, .050)); c.disc(.34, .60, .098, K, 0, ry=.115); c.disc(.60, .61, .088, K, 0, ry=.105); c.disc(.365, .59, .034, LEMON, 0); c.disc(.62, .60, .032, LEMON, 0)
    c.stroke([(.22, .735), (.42, .755)], .034, K, 0); c.stroke([(.73, .725), (.55, .755)], .034, K, 0); c.fill([(.49, .50), (.455, .42), (.53, .42)], K, 0); c.disc(.775, .37, .085, K, 0); c.disc(.785, .37, .050, CORAL, 0); c.disc(.30, .32, .080, CORAL, .018); c.stroke(oval(.30, .32, .045, n=10, a0=20, a1=300), .012, K, 0); return c


BOARDS = [b_nap, b_sock, b_crow, b_wash, b_street, b_tub, b_dial, b_gale]


def outline(k):
    """Outlines for the floor, in the units of a board (2 : 1), with their ink."""
    return [tuple(q) for q in (union_outline(NAP, .024) if k == 0 else cp.grow([tuple(p) for p in smooth((SOCK, CROW)[k - 1], 5)], .012))]


def p_boards():
    """Two columns, four rows; number 0 top left, 1 top right, like the old mural atlas."""
    a = [f().array(0.012, 40 + k) for k, f in enumerate(BOARDS)]; return np.concatenate([np.concatenate(a[2 * j:2 * j + 2], 1) for j in range(4)], 0)


# ================================================================================================= borders, 4 : 1
SW = 896


def _strip(back, seed):
    c = cp.Wrap(4, 1, back, 224, 2, seed, size=(SW, SW // 4)); c.wrap = "x"; c.line = .035; return c


def _rails(c, col=K, a=.055):
    c.lay(c.mask([(0, 0), (4, 0), (4, a), (0, a)]), col); c.lay(c.mask([(0, 1 - a), (4, 1 - a), (4, 1), (0, 1)]), col)


def s_awning():
    """The edge of every deck: an awning."""
    c = _strip(INDIGO, 1); n = 8
    for k in range(n):
        x = 4 / n * k; w = 4 / n; c.fill([(x, .90), (x + w, .90), (x + w, .42)] + [tuple(q) for q in oval(x + w / 2, .42, w / 2, .30, n=16, a0=0, a1=-180)] + [(x, .42)], (CORAL, CREAM)[k % 2], .045)
        c.dots(lambda X, Y, x=x, w=w: np.where((X % 4 > x) & (X % 4 < x + w) & (Y < .62) & (Y > .15 + .5 * np.abs((X % 4 - x) / w - .5)), np.clip(.70 - Y, 0, .4), 0), ("#c33c52", "#ffc9a8")[k % 2], .075)
    c.lay(c.mask([(0, .86), (4, .86), (4, 1), (0, 1)]), K); c.lay(c.mask([(0, .895), (4, .895), (4, .965), (0, .965)]), LEMON); return c


def s_wash():
    """Socks and other secrets."""
    c = _strip(SKY, 2); c.dots(lambda X, Y: np.clip(.55 - Y, 0, .45), "#46a8f0", .10); L = .032; f = lambda x: .82 - .05 * math.cos(math.pi * x)  # noqa: E731
    c.stroke([(x, f(x)) for x in np.linspace(0, 4, 80)], .030, K, 0)
    for k, x in enumerate((.30, 1.02, 1.62, 2.32, 3.02, 3.62)):
        y = f(x)
        if k in (0, 3):                                                                          # a sock with teeth, a sock without
            col = (CORAL, INDIGO)[k > 0]; q = [(x - .11, y), (x + .11, y), (x + .12, y - .34), (x + .38, y - .48), (x + .36, y - .66), (x + .02, y - .64), (x - .13, y - .46)]; c.fill(q, CREAM, L); inside(c, c.mask(q), lambda x=x, y=y, col=col: [c.lay(c.mask([(x - .3, y - .10 - .20 * j), (x + .5, y - .10 - .20 * j), (x + .5, y - .20 - .20 * j), (x - .3, y - .20 - .20 * j)]), col) for j in range(4)]); c.stroke(q + q[:1], L, K, .1); awake(c, x + .02, y - .36, .075, (.6, 0), .020)
        elif k == 1:                                                                             # a sheet nobody is under
            q = [(x - .20, y), (x + .20, y), (x + .26, y - .64), (x + .14, y - .56), (x + .02, y - .67), (x - .12, y - .56), (x - .26, y - .64)]; c.fill(q, "#ffffff", L); [c.disc(x + s * .085, y - .25, .048, K, 0, ry=.075) for s in (-1, 1)]; c.disc(x, y - .43, .040, K, 0, ry=.055)
        elif k == 2:
            c.fill([(x - .22, y), (x + .22, y), (x + .27, y - .32), (x + .08, y - .35), (x, y - .22), (x - .08, y - .35), (x - .27, y - .32)], LEMON, L); [c.disc(x + a, y - b, .034, CORAL, 0) for a, b in ((-.13, .11), (.02, .08), (.15, .13), (-.18, .24), (.18, .25))]
        elif k == 4:                                                                             # a bat, washed too hot
            c.fill([(x, y - .06), (x + .07, y + .02), (x + .10, y - .10), (x + .32, y - .02), (x + .30, y - .30), (x + .20, y - .22), (x + .12, y - .36), (x, y - .48), (x - .12, y - .36), (x - .20, y - .22), (x - .30, y - .30), (x - .32, y - .02), (x - .10, y - .10), (x - .07, y + .02)], INDIGO, L); [c.disc(x + s * .045, y - .17, .024, LEMON, 0) for s in (-1, 1)]
        else:
            c.fill([(x - .13, y), (x + .13, y), (x + .13, y - .58), (x, y - .46), (x - .13, y - .58)], CORAL, L); c.fill(zap(x, y - .22, .28), LEMON, .020)
        [c.fill([(x + a - .022, y - .06), (x + a + .022, y - .06), (x + a + .022, y + .07), (x + a - .022, y + .07)], SUN, .016) for a in ((-.08, .08) if k != 1 else (-.14, .14))]
    _rails(c); return c


def s_crows():
    """Nobody on this wire has slept."""
    c = _strip(LEMON, 3); c.dots(lambda X, Y: np.clip(.60 - Y, 0, .5), "#ffc43a", .10); c.stroke([(0, .13), (4, .13)], .032, K, 0)
    for k, x in enumerate((.38, 1.16, 1.96, 2.78, 3.58)):
        bird(c, x, .125, (.72, .64, .74, .66, .70)[k], (BLUE, CORAL, CREAM, INDIGO, TEAL)[k], (INDIGO, "#c93f52", APRICOT, BLUE, "#0f7f86")[k], 1 if k % 2 else -1, ((.6, -.3), (-.6, 0), (0, -.7), (.7, .2), (-.3, -.6))[k], (CORAL, LEMON, BLUE, MINT, ROSE)[k], SUN if k != 1 else CREAM, True, (CORAL, BLUE, INDIGO, SUN, CORAL)[k], .026)
    _rails(c); return c


def s_rain():
    """Drops that would rather have stayed up there."""
    c = _strip("#a796ff", 4); c.dots(lambda X, Y: np.clip(Y - .45, 0, .5), "#8570ee", .10); puff(c, [(x, 1.02, .15 + .04 * (k % 3)) for k, x in enumerate(np.arange(0, 4, .27))], CREAM, .032); r = np.random.default_rng(6)
    for k in range(9):
        x = .22 + .444 * k; y = .40 + .06 * (-1) ** k; s = .85 if k % 2 else 1.0
        if k % 4 == 3:
            c.fill(zap(x, y, .50, 1 if k % 8 == 3 else -1), LEMON, .030); continue
        c.fill(smooth([(x, y + .33 * s), (x + .085 * s, y + .10 * s), (x + .155 * s, y - .06 * s), (x + .10 * s, y - .20 * s), (x, y - .235 * s), (x - .10 * s, y - .20 * s), (x - .155 * s, y - .06 * s), (x - .085 * s, y + .10 * s)]), (SKY, MINT, CREAM)[k % 3], .030)
        [awake(c, x + e * .062 * s, y - .02 * s, .048 * s, (0, -.8), .013, brow=.8, side=-e) for e in (-1, 1)]; c.disc(x, y - .135 * s, .028 * s, K, 0, ry=.036 * s)
    _rails(c); return c


def s_gust():
    """The calm one: curls of wind."""
    c = _strip(CORAL, 5); c.dots(lambda X, Y: np.clip(.62 - Y, 0, .5), "#e2505a", .10)
    for k in range(4):
        x = k * 1.0; t = np.linspace(0, 1, 40); a = np.radians(200 - 560 * t); R = .27 * (1 - .80 * t); q = np.stack([x + .62 + R * np.cos(a), .55 + R * np.sin(a)], 1); lead = np.stack([np.linspace(x - .30, q[0, 0], 14), .22 + (q[0, 1] - .22) * np.linspace(0, 1, 14) ** 2], 1); q = np.concatenate([lead, q[1:]]); c.stroke(q, [.10, .17, .17, .13, .08], K, .05); c.stroke(q, [.04, .095, .095, .065, .025], CREAM if k % 2 == 0 else LEMON, .05)
    _rails(c); return c


STRIPS = [s_awning, s_wash, s_crows, s_rain, s_gust]


def p_strips():
    """Number 0 at the bottom."""
    return np.concatenate([f().array(0.010, 60 + k) for k, f in enumerate(STRIPS)][::-1], 0)


# ================================================================================================= columns, 1 : 4
def _col(back, seed):
    c = cp.Wrap(1, 4, back, 224, 2, seed, size=(224, 896)); c.wrap = "y"; c.line = .035; return c


def _edges(c, col=K, a=.045):
    [c.lay(c.mask([(x, 0), (x + a, 0), (x + a, 4), (x, 4)]), col) for x in (0, 1 - a)]


def t_tower():
    """Four birds on one another's heads; the lowest wants to go home."""
    c = _col(SKY, 1); c.dots(lambda X, Y: np.clip(X - .45, 0, .5), "#45a6ee", .10)
    for k in range(3, -1, -1):
        bird(c, .47, k + .02, .93, (CORAL, LEMON, BLUE, CREAM)[k], ("#c93f52", APRICOT, INDIGO, ROSE)[k], (1, -1, 1, -1)[k], ((.5, -.7), (-.6, -.2), (.6, .3), (0, -.8))[k], (BLUE, CORAL, MINT, INDIGO)[k], SUN if k != 1 else CORAL, True, (INDIGO, CORAL, SUN, BLUE)[k], .034)
    _edges(c); return c


def t_sock():
    """Striped stocking of a very long bird."""
    c = _col(CREAM, 2)
    for k in range(-2, 8):
        y = k * 1.0; c.fill([(-.1, y), (1.1, y + .55), (1.1, y + 1.05), (-.1, y + .50)], CORAL, .040)
    c.dots(lambda X, Y: np.clip(X - .50, 0, .45), "#b8405c", .10); _edges(c); return c


def t_tail():
    """The tail of a kite, all bows."""
    c = _col("#3fd3bb", 3); c.dots(lambda X, Y: np.clip(.55 - X, 0, .45), "#22b3a4", .10); ys = np.linspace(0, 4, 81); c.stroke(np.stack([.5 + .13 * np.sin(ys * math.pi / 1.0), ys], 1), .045, K, 0)
    for k in range(5):
        y = .4 + .8 * k; x = .5 + .13 * math.sin(y * math.pi); s = .36 if k % 2 else .40; t = math.radians(14 * (-1) ** k); T = lambda q: [(x + a * math.cos(t) - b * math.sin(t), y + a * math.sin(t) + b * math.cos(t)) for a, b in q]  # noqa: E731
        col = (LEMON, CORAL, CREAM, SKY, ROSE)[k]; [c.fill(T([(0, .03), (e * s, .20), (e * s, -.20), (0, -.03)]), col, .036) for e in (-1, 1)]; [c.stroke(T([(e * .08, 0), (e * s * .75, .02)]), .024, K, 0) for e in (-1, 1)]; c.disc(x, y, .085, CORAL if col != CORAL else LEMON, .034)
    _edges(c); return c


def t_bolt():
    """Lightning in storage, with its keepers."""
    c = _col(ROSE, 4); c.dots(lambda X, Y: np.clip(X - .35, 0, .5), "#ff7f8e", .10)
    for k in range(2):
        y = 2.0 * k; q = [(.34, y + 1.42), (.68, y + 1.42), (.56, y + .98), (.78, y + .98), (.34, y + .20), (.46, y + .76), (.24, y + .76)]; c.fill(q, LEMON, .038); L = [(.26, y + 1.70, .15), (.44, y + 1.80, .17), (.62, y + 1.78, .16), (.76, y + 1.68, .13), (.50, y + 1.66, .17)]; puff(c, L, (BLUE, CREAM)[k], .036)
        if k:
            [awake(c, .5 + s * .115, y + 1.72, .075, (-.6, -.2), .020, brow=.8, side=-s) for s in (-1, 1)]
        else:
            [asleep(c, .5 + s * .12, y + 1.71, .070, .024, 2) for s in (-1, 1)]
        c.disc(.5, y + 1.595, .030, K, 0)
    _edges(c); return c


TALL = [t_tower, t_sock, t_tail, t_bolt]


def p_tall():
    return np.concatenate([f().array(0.010, 80 + k) for k, f in enumerate(TALL)], 1)


# ================================================================================================= feathers, water
def p_plumes():
    """Roofs and odd shapes: feathers for shingles."""
    c = cp.Wrap(4, 4, "#ffffff", 128, 2, 8, size=(512, 512)); r = np.random.default_rng(4); rows = []
    for j in range(6):
        for i in range(5):
            rows.append(((i + .5 * (j % 2)) * .8, j * 4 / 6, len(rows)))
    for x, y, k in sorted([(x, y + d * 4, k) for x, y, k in rows for d in (-1, 0, 1)], key=lambda q: q[1], reverse=False):
        if -1.5 < y < 5.5:
            continue_ = [(x - .40, y + 1.0), (x - .40, y + .26), (x - .24, y + .05), (x, y - .06), (x + .24, y + .05), (x + .40, y + .26), (x + .40, y + 1.0)]; tone = ("#ffffff", "#e4e8f4", "#f3f5fb", "#ffffff", "#d5dcee")[(k * 7) % 5]; keep = c.wrap; c.wrap = "x"; c.fill(smooth(continue_, 5), tone, .050); c.stroke([(x, y + .42), (x, y + .10)], [.045, .015], K, 0); [c.stroke([(x, y + .20 + .11 * q), (x + s * .15, y + .13 + .11 * q)], .022, "#9aa6c8", 0) for s in (-1, 1) for q in range(2)]; c.wrap = keep
    return c.array(0.008, 7)


def p_puddle():
    c = cp.Wrap(8, 8, "#3aa4f2", 32, 2, 3, size=(256, 256))
    for x, y, R in ((1.8, 2.0, 1.4), (5.8, 1.4, .9), (4.4, 5.4, 1.6), (7.4, 6.6, .8), (1.2, 6.2, .8)):
        for k, col in enumerate(("#7fd0ff", CREAM, "#7fd0ff")):
            q = oval(x, y, R * (1 - .32 * k), R * (1 - .32 * k)); c.stroke(np.r_[q, q[:1]], .22 - .05 * k, K if k == 1 else col, .2); c.stroke(np.r_[q, q[:1]], .11, col, .2) if k == 1 else None
    return c.array(0.0)


PAGES = dict(curls=(p_curls, (1024, 1024)), kites=(p_kites, (1024, 1024)), wind=(p_wind, (512, 1024)), banks=(p_banks, (768, 768)), storms=(p_storms, (1024, 1024)), birds=(p_birds, (1024, 512)), faces=(p_faces, (896, 1792)), boards=(p_boards, (2 * BW, 4 * BH)),
             strips=(p_strips, (SW, SW // 4 * 5)), tall=(p_tall, (896, 896)), plumes=(p_plumes, (512, 512)), puddle=(p_puddle, (256, 256)))

if __name__ == "__main__":
    import os
    import sys
    import time
    from multiprocessing import get_context
    from PIL import Image

    def one(k):
        t = time.time(); a = PAGES[k][0](); assert a.shape[:2] == PAGES[k][1][::-1], (k, a.shape); Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)).save(os.path.join(sys.argv[1], k + ".png")); return "%s %s %.1f s" % (k, a.shape, time.time() - t)
    with get_context("fork").Pool(4) as p:
        for q in p.imap_unordered(one, [k for k in PAGES if len(sys.argv) < 3 or k in sys.argv[2:]], 1):
            print(q, flush=True)

"""THE HULL's last coat outdoors, the printed pages: THE BEAST UNDER THE KEEL. Everything is drawn here with coat_ink's brushes; nothing is a photograph.

  scales   12 x 12 m of dock floor: the bottom of a drained sea is a skin, and here and there something is written on a scale (a bone, a hook, an eye)
  planks   12 m along x 6 m across: the quays, the shed, every crate; some knots look back
  crew     one sheet for the beast and its crew: an arm with suckers (repeats along x), dirty water (repeats along x), six containers with faces
  flags    20 x 20 m: the yards are laid with the flags of the ships that were broken here
  roof     sheets of iron whose lower edge bites
  conc     harbor stone with barnacles
  deck, iron    flat plates for the ship and the cranes

    python3 coat_hull5_art.py <outdir> [names]"""
import math

import numpy as np

import coat_ink_o as ink
import coat_print as cp

K = "#0d0a1c"
BONE, GOLD, RED, PINK, MAG, WINE, TEAL, MINT, ORANGE = "#f8ecca", "#ffbe33", "#e8372c", "#ff5aa2", "#c4228c", "#7c1268", "#159a8d", "#62dcb4", "#ff7a2a"
oval, smooth = ink.oval, ink.smooth
ARM, WATER, CELL = (7.60, 12.0), (6.84, 7.60), (6.0, 2.28)                          # bands of the crew sheet in its own meters (12 x 12)


def turned(q, x, y, s, a):
    a = math.radians(a); return [(x + s * (u * math.cos(a) - v * math.sin(a)), y + s * (u * math.sin(a) + v * math.cos(a))) for u, v in q]


# ================================================================================================= the dock floor
def bonefish(c, x, y, s, col, a=0.0):
    T = lambda q: turned(q, x, y, s, a)                                                                                                                   # noqa: E731
    c.stroke(T([(-.62, 0), (.40, 0)]), .085 * s, col, .1); c.fill(T([(-.95, .30), (-.55, .03), (-.55, -.03), (-.95, -.30), (-.78, 0)]), col, 0); c.fill(T([(.36, .30), (.70, .22), (.98, .02), (.72, -.20), (.36, -.26)]), col, 0)
    for u, h in ((-.36, .22), (-.14, .30), (.08, .32), (.26, .28)):
        c.stroke(T([(u - .10, h), (u, 0), (u - .10, -h)]), .065 * s, col, .1)


def hook(c, x, y, s, col, a=0.0):
    T = lambda q: turned(q, x, y, s, a)                                                                                                                   # noqa: E731
    c.stroke(T([(.10, .80), (.10, -.20)] + [(-.16 + .26 * math.cos(t), -.20 + .30 * math.sin(t)) for t in np.linspace(0, -math.pi * .95, 9)]), .11 * s, col, .1); c.fill(T([(-.42, -.20), (-.52, .14), (-.24, -.02)]), col, 0); c.disc(*T([(.10, .86)])[0], .13 * s, col, 0)


def star(x, y, s, a=90, n=5, k=.45):
    return [(x + s * (1 if i % 2 == 0 else k) * math.cos(math.radians(a) + math.pi * i / n), y + s * (1 if i % 2 == 0 else k) * math.sin(math.radians(a) + math.pi * i / n)) for i in range(2 * n)]


def p_scales():
    L = 12.0; c = cp.Wrap(L, L, K, 85.34, 2, 5, size=(1024, 1024)); c.wrap = "x"; R = 1.66; TONE = ["#3d30ad", "#31278f", "#4a3cc4", "#2a2180", "#3d30ad", "#1f6f9a", "#31278f", "#4a3cc4"]; r0 = np.random.default_rng(12); pick = r0.permutation(np.repeat(np.arange(8), 4)).reshape(8, 4)
    signs = {(1, 0): "fish", (2, 2): "eye", (4, 1): "hook", (5, 3): "star", (6, 0): "fish2", (7, 2): "bubbles", (3, 3): "skull", (0, 2): "bubbles", (4, 3): "bubbles"}
    for k in range(10, -3, -1):                                                                 # a lower row lies over the one above it, all the way round
        for i in range(4):
            j = k % 8; x, y = 3.0 * i + 1.5 * (j % 2), 1.5 * k; col = TONE[pick[j, i]]; keep = c.clip; m = c.mask(oval(x, y, R, n=60)); c.lay(m, col); c.clip = m; dark = tuple(np.clip(np.array(cp.rgb(col)) * [.62, .60, .72], 0, 1)); lip = tuple(np.clip(np.array(cp.rgb(col)) * 1.35 + [.10, .10, .13], 0, 1))
            c.dots(lambda X, Y: np.where(np.abs((X - x + L / 2) % L - L / 2) < 1.8, np.clip(1.15 - (Y - y + .1) / .95, 0, .7), 0), dark, .20, 32)
            c.stroke([(x + (R - .27) * math.cos(a), y + (R - .27) * math.sin(a)) for a in np.linspace(math.radians(38), math.radians(142), 30)], [.05, .16, .05], lip, .15); c.clip = keep; c.stroke([(x + R * math.cos(a), y + R * math.sin(a)) for a in np.linspace(-.1, math.pi + .1, 50)], .135, K, .3); s = signs.get((j, i)); cy = y + .78
            if s in ("fish", "fish2"):
                bonefish(c, x, cy, .78, BONE, -8 if s == "fish" else 14)
            elif s == "eye":
                c.eye(x, cy, .52, "#ff5aa2", (.4, -.2), 0.0, BONE, True, 0, 0, K, .09)
            elif s == "hook":
                hook(c, x, cy - .12, .62, "#ff7a2a", -20)
            elif s == "star":
                c.fill(star(x, cy, .56), "#ffbe33", .08)
            elif s == "skull":
                c.fill(smooth([(x - .46, cy + .10), (x - .30, cy + .50), (x + .30, cy + .50), (x + .46, cy + .10), (x + .26, cy - .16), (x + .24, cy - .42), (x - .24, cy - .42), (x - .26, cy - .16)], 5), BONE, .07); [c.disc(x + q * .19, cy + .10, .13, K, 0) for q in (-1, 1)]; c.fill([(x - .06, cy - .14), (x + .06, cy - .14), (x, cy + .0)], K, 0); [c.stroke([(x + q, cy - .42), (x + q, cy - .24)], .045, K, 0) for q in (-.12, 0, .12)]
            elif s == "bubbles":
                for u, v, q in ((-.34, -.10, .22), (.12, .22, .15), (.36, -.16, .11)):
                    c.disc(x + u, cy + v, q, lip, 0); c.disc(x + u - q * .1, cy + v - q * .1, q * .66, col, 0)
    return c.array(.012, 3)


# ================================================================================================= boards
def p_planks():
    w, h = 12.0, 6.0; c = cp.Wrap(w, h, K, 85.34, 2, 9, size=(1024, 512)); r = np.random.default_rng(21); P = ["#ffb63c", "#f59b2e", "#ffc65a", "#ee8a2c", "#ffb63c", "#f7a636"]; D, H = "#cf6a1e", "#ffe19a"
    cutsx = [(1.2, 7.6), (4.3, 10.2), (0.2, 6.3), (3.1, 8.9), (5.4, 11.4), (2.2, 8.0)]; look = {(0, 0): 4.0, (2, 1): 9.4, (4, 0): 8.6, (3, 1): 11.2, (5, 0): 5.6, (1, 1): .9}
    for j in range(6):
        a, b = cutsx[j]
        for n, (x0, x1) in enumerate(((a, b), (b, a + w))):
            y0, y1 = j + .045, j + .955; col = P[(j * 2 + n * 3) % 6]; m = c.mask([(x0 + .05, y0 + r.uniform(0, .03)), (x1 - .05, y0 + r.uniform(0, .03)), (x1 - .05 - r.uniform(0, .05), y1), (x0 + .05 + r.uniform(0, .05), y1)]); keep = c.clip; c.lay(m, col); c.clip = m
            c.dots(lambda X, Y: np.where((Y > y0) & (Y < y1), np.clip(.62 - (Y - y0) * 1.5, 0, .6), 0), D, .13, 32); c.stroke([(x0 + .2, y1 - .10), (x0 + (x1 - x0) * r.uniform(.4, .9), y1 - .10)], .055, H, .3)
            for _ in range(4):
                u = r.uniform(x0 + .3, x1 - 1.6); v = r.uniform(y0 + .2, y1 - .25); l = r.uniform(.7, 1.9); c.stroke([(u, v), (u + l * .5, v + r.uniform(-.05, .05)), (u + l, v)], .045, D, .2, True)
            e = look.get((j, n)); v = (y0 + y1) / 2 - .02
            if e is not None:                                                                   # a knot that is awake, the grain runs round it
                for q in (.40, .52):
                    c.stroke([(e - q * 2.3, v), (e - q * 1.2, v + q * .62), (e, v + q * .80), (e + q * 1.2, v + q * .62), (e + q * 2.3, v)], .04, D, .1, True); c.stroke([(e - q * 2.3, v), (e - q * 1.2, v - q * .62), (e, v - q * .80), (e + q * 1.2, v - q * .62), (e + q * 2.3, v)], .04, D, .1, True)
                if (j + n) % 2 == 0:
                    c.fill([(e - .44, v), (e - .18, v + .23), (e + .18, v + .23), (e + .44, v), (e + .18, v - .23), (e - .18, v - .23)], BONE, .065); c.disc(e + .05, v, .17, "#159a8d", 0); c.disc(e + .05, v, .075, K, 0)
                else:
                    c.disc(e, v, .17, D, .06, ry=.13); c.disc(e, v, .06, K, 0)
            c.clip = keep
            for u in (x0 + .22, x1 - .22):
                for v in (y0 + .2, y1 - .2):
                    c.disc(u, v, .055, K, 0)
    for x, y in ((2.2, 1.0), (9.9, 4.0)):                                                       # two gaps where somebody lives
        c.fill([(x - .62, y), (x - .3, y + .17), (x + .3, y + .17), (x + .62, y), (x + .3, y - .17), (x - .3, y - .17)], K, 0); [c.disc(x + q, y, .10, "#ffe14a", 0) for q in (-.2, .2)]; [c.disc(x + q + .02, y, .042, K, 0) for q in (-.2, .2)]
    return c.array(.012, 4)


# ================================================================================================= the beast and its crew
def body(c, x, y, col, dark):
    """The long side of a container, ribs in the second ink."""
    w, h = CELL; c.lay(c.mask([(x, y), (x + w, y), (x + w, y + h), (x, y + h)]), col)
    for k in range(8):
        u = x + w * (k + .5) / 8; c.lay(c.mask([(u - .16, y), (u + .16, y), (u + .16, y + h), (u - .16, y + h)]), dark)


def rim(c, x, y):
    w, h = CELL; [c.lay(c.mask(q), K) for q in ([(x, y), (x + w, y), (x + w, y + .09), (x, y + .09)], [(x, y + h - .09), (x + w, y + h - .09), (x + w, y + h), (x, y + h)], [(x, y), (x + .09, y), (x + .09, y + h), (x, y + h)], [(x + w - .09, y), (x + w, y), (x + w, y + h), (x + w - .09, y + h)])]


def f_grin(c, x, y):
    body(c, x, y, "#2f86f0", "#2068cc"); q = [(x + .35, y + 1.30), (x + 1.2, y + 1.10), (x + 3.0, y + 1.02), (x + 4.8, y + 1.10), (x + 5.65, y + 1.30), (x + 5.1, y + .55), (x + 4.0, y + .24), (x + 2.0, y + .24), (x + .9, y + .55)]; c.fill(q, "#8a1238", .09)
    c.teeth([(x + .55, y + 1.25), (x + 1.2, y + 1.10), (x + 3.0, y + 1.02), (x + 4.8, y + 1.10), (x + 5.45, y + 1.25)], 10, .46, BONE, -1, .05, True, 2); c.teeth([(x + .95, y + .53), (x + 2.0, y + .25), (x + 4.0, y + .25), (x + 5.05, y + .53)], 8, .34, BONE, 1, .05, True, 3)
    for u, s in ((1.55, 1), (4.45, -1)):
        c.eye(x + u, y + 1.66, .36, GOLD, (s * .5, -.4), .0, BONE, True, 0, 0, K, .07); c.fill([(x + u - .52, y + 1.86 + s * .16), (x + u + .52, y + 1.86 - s * .16), (x + u + .46, y + 2.10 - s * .10), (x + u - .46, y + 2.10 + s * .10)], K, 0)
    [c.stroke([(x + 2.75 + .22 * k, y + 1.52), (x + 2.82 + .22 * k, y + 1.70)], .07, K, .1) for k in range(3)]; rim(c, x, y)


def f_guest(c, x, y):
    body(c, x, y, "#ffc22e", "#ef9d1c"); hole = [(x + 1.15, y + 1.05), (x + 1.55, y + 1.55), (x + 1.95, y + 1.50), (x + 2.35, y + 1.98), (x + 2.95, y + 1.82), (x + 3.55, y + 2.02), (x + 3.95, y + 1.58), (x + 4.60, y + 1.52), (x + 4.62, y + 1.02), (x + 4.95, y + .72), (x + 4.10, y + .52), (x + 3.60, y + .22), (x + 2.95, y + .42), (x + 2.30, y + .24), (x + 1.90, y + .58), (x + 1.30, y + .66)]
    c.fill(hole, K, 0); c.fill([(x + 3 + (u - x - 3) * .93, y + 1.1 + (v - y - 1.1) * .86) for u, v in hole], "#3a1457", 0); c.eye(x + 3.0, y + 1.12, .68, "#58e0b0", (.1, 0), .0, BONE, True, 0, 0, K, .10)
    for s in (-1, 1):
        p = [(x + 3 + s * 1.15, y + .85), (x + 3 + s * 1.9, y + .55), (x + 3 + s * 2.45, y + .95), (x + 3 + s * 2.35, y + 1.55), (x + 3 + s * 1.95, y + 1.62), (x + 3 + s * 1.92, y + 1.30)]; c.limb(p, [.50, .46, .36, .26, .18, .10], PINK, .075, shade=(MAG, -90, .5, .10))
        for u, v, q in ((1.72, .70, .085), (2.12, .72, .075), (2.36, 1.02, .06), (2.36, 1.32, .05)):
            c.disc(x + 3 + s * u, y + v + .05, q, BONE, 0)
    rim(c, x, y)


def f_sardines(c, x, y):
    body(c, x, y, "#ef3b30", "#c22328"); c.fill([(x + .42, y + .30), (x + 5.58, y + .30), (x + 5.58, y + 1.62), (x + .42, y + 1.62)], "#1c4a66", .08); cols = ["#8fd6e6", "#c9e8d8", "#7cc2de", "#c9e8d8", "#8fd6e6"]
    for k in range(5):
        u = x + .93 + 1.035 * k; c.fill(smooth([(u - .44, y + .34), (u - .46, y + 1.05), (u - .24, y + 1.50), (u + .10, y + 1.56), (u + .40, y + 1.20), (u + .46, y + .34)], 6), cols[k], .07); c.dots(lambda X, Y: np.where((np.abs(X - u) < .42) & (Y > y + .34) & (Y < y + .95), .35 * np.clip((y + .95 - Y) / .5, 0, 1), 0), "#3f7fa8", .11, 32)
        if k in (1, 4):
            [c.stroke([(u - .16, y + 1.10 + s * .13), (u + .10, y + 1.10 - s * .13)], .07, K, .1) for s in (-1, 1)]
        else:
            c.eye(u - .02, y + 1.12, .20, GOLD, (0, .5 if k == 2 else -.3), 0, "#ffffff", False, 0, 0, K, .05)
        c.stroke([(u - .30, y + .74 - .06 * (k % 2)), (u, y + .66 + .10 * (k % 2)), (u + .28, y + .74 - .06 * (k % 2))], .07, K, .1)
    c.fill([(x + .30, y + 1.64), (x + 5.70, y + 1.64), (x + 5.70, y + 2.04), (x + .30, y + 2.04)], "#ffd45a", .08); [c.stroke([(x + .5, y + 1.76 + q), (x + 5.5, y + 1.76 + q)], .05, "#d98a1c", .1) for q in (0, .15)]
    for u in (.30, 5.70):                                                                       # the lid is rolled up
        c.disc(x + u, y + 1.84, .20, "#ffd45a", .07); c.disc(x + u, y + 1.84, .08, K, 0)
    rim(c, x, y)


def f_skull(c, x, y):
    c.lay(c.mask([(x, y), (x + 6, y), (x + 6, y + 2.28), (x, y + 2.28)]), "#251447"); keep = c.clip; c.clip = c.mask([(x, y), (x + 6, y), (x + 6, y + 2.28), (x, y + 2.28)]); c.rays(x + 3, y + 1.1, 22, .4, 4.6, "#ff4f8f", 4, .5); cx, cy = x + 3, y + 1.18
    for s in (-1, 1):
        c.stroke([(cx - s * 2.1, cy - .72), (cx + s * 2.1, cy + .72)], .40, K, 0); c.stroke([(cx - s * 2.1, cy - .72), (cx + s * 2.1, cy + .72)], .24, BONE, 0)
        for e in (-1, 1):
            for v in (-.17, .17):
                c.disc(cx + e * s * 2.18 - v * .5, cy + e * .74 + v * .95 * (1 if s * e > 0 else -1), .20, BONE, .07)
        c.stroke([(cx - s * 2.0, cy - .686), (cx + s * 2.0, cy + .686)], .235, BONE, 0)
    c.fill(smooth([(cx - .95, cy + .10), (cx - .72, cy + .82), (cx, cy + 1.0), (cx + .72, cy + .82), (cx + .95, cy + .10), (cx + .56, cy - .32), (cx + .50, cy - .86), (cx - .50, cy - .86), (cx - .56, cy - .32)], 6), BONE, .09, shade=("#e0b98a", -70, .4, .10)); [c.disc(cx + s * .40, cy + .12, .27, K, 0, ry=.31) for s in (-1, 1)]; c.disc(cx + .43, cy + .10, .09, "#ff4f8f", 0); c.disc(cx - .37, cy + .10, .09, "#ff4f8f", 0); c.fill([(cx - .12, cy - .34), (cx + .12, cy - .34), (cx, cy - .08)], K, 0)
    [c.stroke([(cx + u, cy - .84), (cx + u, cy - .52)], .06, K, 0) for u in (-.30, -.10, .10, .30)]; c.stroke([(cx - .46, cy - .53), (cx + .46, cy - .53)], .055, K, .1); c.clip = keep; rim(c, x, y)


def f_jail(c, x, y):
    body(c, x, y, "#58d8ae", "#33b592"); c.fill([(x + .55, y + .50), (x + 5.45, y + .50), (x + 5.45, y + 1.80), (x + .55, y + 1.80)], "#1a1038", .10)
    for u, v, q, i in ((1.25, 1.15, .27, GOLD), (1.92, 1.22, .22, GOLD), (3.10, .98, .20, PINK), (3.58, 1.02, .24, PINK), (4.55, 1.30, .30, ORANGE)):
        c.eye(x + u, y + v, q, i, (.3, -.2), 0, BONE, q > .25, 0, 0, K, .05)
    [c.stroke([(x + 4.20, y + .74), (x + 4.35, y + .62), (x + 4.5, y + .74), (x + 4.65, y + .62), (x + 4.8, y + .74), (x + 4.95, y + .62)], .09, BONE, .1)]
    for k in range(6):
        u = x + .55 + 4.9 * (k + .5) / 6 + .03; bent = .16 if k == 2 else -.16 if k == 3 else 0; q = [(u, y + .46), (u + bent, y + .95), (u + bent, y + 1.35), (u, y + 1.84)]; c.stroke(q, .21, K, 0); c.stroke(q, .11, "#ffe9b0", 0)
    for u in (2.42, 3.62):                                                                      # hands round the bars it bent
        for k in range(3):
            c.fill(smooth([(x + u - .18, y + .74 + .15 * k), (x + u + .18, y + .74 + .15 * k), (x + u + .18, y + .88 + .15 * k), (x + u - .18, y + .88 + .15 * k)], 3), PINK, .045)
    rim(c, x, y)


def f_puffer(c, x, y):
    body(c, x, y, "#7a4be0", "#5f34bf"); cx, cy = x + 2.75, y + 1.10; n = 22
    c.fill([(cx + 1.45 * (1.0 if i % 2 else 1.24) * math.cos(a), cy + .80 * (1.0 if i % 2 else 1.28) * math.sin(a)) for i, a in enumerate(np.linspace(0, 2 * math.pi, 2 * n, endpoint=False))], ORANGE, .08); c.fill([(cx + 1.35, cy + .10), (cx + 2.35, cy + .72), (cx + 2.05, cy), (cx + 2.35, cy - .72), (cx + 1.35, cy - .10)], "#ffbe33", .08)
    c.dots(lambda X, Y: np.where(((X - cx) / 1.4) ** 2 + ((Y - cy) / .76) ** 2 < 1, np.clip(.55 - (Y - cy + .5) * .9, 0, .55), 0), "#d9431f", .11, 32); c.fill(smooth([(cx - .95, cy - .30), (cx, cy - .16), (cx + .95, cy - .30), (cx + .5, cy - .66), (cx - .5, cy - .66)], 5), "#ffe6b0", 0)
    for s, q in ((-1, .40), (1, .34)):
        c.eye(cx - .15 + s * .55, cy + .34, q, "#58e0b0", (-.2 * s, -.1), 0, BONE, False, 0, 0, K, .07)
    c.fill(smooth([(cx - .55, cy - .16), (cx - .15, cy - .02), (cx + .28, cy - .16), (cx - .12, cy - .42)], 5), "#ff4f8f", .07); c.stroke([(cx - .42, cy - .19), (cx + .16, cy - .19)], .07, K, .1)
    for u, v, q in ((.62, 1.75, .17), (.95, 1.35, .10), (.48, 1.05, .12)):
        c.disc(x + u, y + v, q, BONE, .05); c.disc(x + u, y + v, q * .5, "#7a4be0", 0)
    rim(c, x, y)


FACES = (f_grin, f_guest, f_sardines, f_skull, f_jail, f_puffer); COATS = ("#2f86f0", "#ffc22e", "#ef3b30", "#5a2f9a", "#58d8ae", "#7a4be0")


def p_crew():
    w = 12.0; c = cp.Wrap(w, w, K, 85.34, 2, 7, size=(1024, 1024)); c.wrap = "x"; a, b = ARM; h = b - a; xs = np.linspace(0, w, 385); t = xs / w; band = lambda lo, hi, col: c.lay(c.mask(list(zip(xs, lo)) + list(zip(xs[::-1], hi[::-1]))), col)                            # noqa: E731
    one = np.ones_like(xs); band(a * one, b * one, PINK); belly = a + h * .60 + .10 * np.sin(2 * math.pi * 4 * t); band(a * one, belly, "#ffb3cf"); c.dots(lambda X, Y: np.where(Y > a + h * .6, np.clip((Y - a - h * .62) / (h * .34), 0, .72), 0), MAG, .22, 32); c.dots(lambda X, Y: np.where((Y > a) & (Y < a + h * .5), np.clip((a + h * .30 - Y) / (h * .3), 0, .5), 0), PINK, .18, 32)
    for k in range(6):                                                                          # spots on its back
        x = 1.0 + 2 * k; c.fill(smooth([(x - .55, b - .52), (x - .10, b - .95 - .2 * (k % 2)), (x + .45, b - .62), (x + .30, b - .30), (x - .3, b - .28)], 5), WINE, 0); c.disc(x + .95, b - .62 - .15 * (k % 2), .15, WINE, 0)
    c.stroke(list(zip(xs, belly)), .10, K, .3); c.stroke(list(zip(xs, belly + .13)), .07, "#ff9cc8", .3)
    for k in range(8):                                                                          # suckers, a big row and a small one
        x = .75 + 1.5 * k; y = a + 1.62; c.disc(x, y, .60, BONE, .11); c.disc(x, y - .02, .37, MAG, 0); c.disc(x, y - .04, .20, K, 0); c.disc(x - .25, y + .28, .08, "#ffffff", 0); x += .75; y = a + .72; c.disc(x, y, .36, BONE, .09); c.disc(x, y - .02, .20, MAG, 0); c.disc(x, y - .03, .10, K, 0)
    band(b * one - .20, b * one + .2, K); band(a * one - .1, a * one + .20, K); lo, hi = WATER                                                                                 # ink on both sides of the arm
    band(lo * one, hi * one - .02, "#0f6d78"); h = hi - lo; e = hi - .20 + .09 * np.abs(np.sin(math.pi * 6 * t)); band(lo * one, e, "#179a96"); c.stroke(list(zip(xs, e)), .07, "#bff5dc", .4)
    for k in range(7):
        x = .4 + 1.72 * k; c.stroke([(x, lo + .28 + .12 * (k % 2)), (x + .5, lo + .36 + .12 * (k % 2)), (x + 1.0, lo + .28 + .12 * (k % 2))], .055, "#8fe8cc", .3, True)
    band(lo * one, lo * one + .05, "#179a96")
    for k, f in enumerate(FACES):
        x, y = 6.0 * (k % 2), CELL[1] * (k // 2); c.wrap = ""; c.clip = c.mask([(x, y), (x + 6, y), (x + 6, y + CELL[1]), (x, y + CELL[1])]); f(c, x, y); c.clip = None
    return c.array(.012, 5)


# ================================================================================================= small skins: nearly white, the vertex colors say what they are
def p_roof():
    s = 5.0; c = cp.Wrap(s, s, "#ffffff", 102.4, 2, 7, size=(512, 512)); SH = "#c9b4e2"
    for j in range(2):
        y0 = 2.5 * j
        for k in range(10):
            x = .5 * k; c.lay(c.mask([(x + .28, y0), (x + .5, y0), (x + .5, y0 + 2.5), (x + .28, y0 + 2.5)]), SH); c.stroke([(x + .28, y0), (x + .28, y0 + 2.5)], .035, K, .2)
        for k in range(4):
            u = 1.25 * k + .625 * j; c.stroke([(u, y0), (u, y0 + 2.5)], .055, K, .2)
    c.dots(lambda X, Y: np.clip(((Y % 2.5) - 1.45) / 1.0, 0, .62), "#8d78c0", .13, 32)          # the shadow under the sheet above
    for j in range(2):
        y0 = 2.5 * j; n = 10; z = [(s * i / (2 * n), y0 + (-.17 if i % 2 else .13)) for i in range(2 * n + 1)]; c.lay(c.mask(z + [(s, y0 + .32), (0, y0 + .32)]), "#ffffff"); c.stroke(z, .085, K, .2); c.stroke([(x, y + .12) for x, y in z], .035, SH, .2); [c.disc(.25 + .5 * k, y0 + .40, .05, K, 0) for k in range(10)]
    return c.array(.012, 5)


def p_conc():
    s = 8.0; c = cp.Wrap(s, s, K, 64, 2, 7, size=(512, 512)); r = np.random.default_rng(8); T = ["#ffffff", "#e3dcf2", "#f4f0fb", "#d3c9ea"]; rows = [(0.0, 1.15), (1.15, 2.2), (2.2, 3.4), (3.4, 4.4), (4.4, 5.65), (5.65, 6.7), (6.7, 8.0)]
    for j, (y0, y1) in enumerate(rows):
        x = r.uniform(0, 2); end = x + s
        while x < end - .1:
            l = r.uniform(1.4, 2.7); l = end - x if end - x - l < 1.1 else l; q = r.uniform(-.03, .03, 8); g = .045; col = T[int(r.integers(4))]; p = [(x + g + q[0], y0 + g + q[1] + .05), (x + .16, y0 + g), (x + l - g + q[2], y0 + g + q[3]), (x + l - g + q[4], y1 - g + q[5]), (x + g + q[6], y1 - g + q[7])]; m = c.mask(p); c.lay(m, col); keep = c.clip; c.clip = m; c.dots(lambda X, Y: np.where((Y > y0) & (Y < y1), np.clip(.50 - (Y - y0) / (y1 - y0) * 1.1, 0, .5), 0), "#a99bd0", .17, 32); c.clip = keep; c.stroke([(x + .2, y1 - .15), (x + l * r.uniform(.4, .8), y1 - .15)], .05, "#ffffff", .3); x += l
    for x, y in ((1.3, 1.2), (5.0, 3.45), (7.1, 5.6), (3.0, 6.6), (6.2, .1)):                    # barnacles sit on the joints
        for _ in range(6):
            u, v, q = x + r.uniform(-.55, .55), y + r.uniform(-.28, .28), r.uniform(.10, .22); c.disc(u, v, q, "#ffffff", .05); c.disc(u, v, q * .42, K, 0); [c.stroke([(u + q * .5 * math.cos(a), v + q * .5 * math.sin(a)), (u + q * .9 * math.cos(a), v + q * .9 * math.sin(a))], .03, "#8d7fbe", 0) for a in np.linspace(0, 6.28, 6)[:-1]]
    for x, y in ((3.9, 5.6), (.7, 7.8), (6.6, 2.9)):
        c.stroke([(x, y), (x + .16, y - .45), (x - .06, y - .6), (x + .14, y - 1.15)], [.11, .02], K, .1)
    return c.array(.012, 5)


def p_deck():
    s = 6.0; c = cp.Wrap(s, s, "#ffffff", 85.34, 2, 7, size=(512, 512)); P = [(0, 0, 3, 3), (0, 3, 3, 3), (3, 1.5, 3, 3), (3, 4.5, 3, 3)]; SH = "#cfc6de"
    for n, (x, y, w, h) in enumerate(P):
        if n % 2 == 0:                                                                          # the tread, printed
            for i in range(8):
                for j in range(8):
                    u, v = x + .42 + .31 * i, y + .42 + .31 * j; d = .075 if (i + j) % 2 else -.075; c.stroke([(u - .075, v - d), (u + .075, v + d)], .045, SH, 0)
        else:
            c.dots(lambda X, Y: np.where((X % s >= x) & (X % s < x + w) & ((Y - y) % s < h), np.clip(.56 - (((X - x) % s) + ((Y - y) % s)) / 6.0, 0, .56), 0), SH, .17, 32)
        q = [(x, y), (x + w, y), (x + w, y + h), (x, y + h), (x, y)]; c.stroke(q, .075, K, .2); c.stroke([(x + .17, y + h - .17), (x + w * .7, y + h - .17)], .035, SH, .3)
        for u in np.linspace(.22, 2.78, 6):
            for a, b in ((x + u, y + .16), (x + .16, y + u)):
                c.disc(a, b, .045, "#6d6388", 0)
    return c.array(.01, 5)


def p_iron():
    s = 3.0; c = cp.Wrap(s, s, "#ffffff", 85.3, 2, 7, size=(256, 256)); c.dots(lambda X, Y: np.clip(.50 - ((X / 1.5) % 1) * 1.1, 0, .44), "#cdbad8", .17, 32); c.stroke([(0, 0), (s, 0)], .05, K, .1); c.stroke([(0, 0), (0, s)], .05, K, .1)
    for k in range(6):
        c.disc(.25 + .5 * k, .14, .04, "#5a4f78", 0)
    return c.array(.01, 5)


# ================================================================================================= the yards
def p_flags():
    """20 x 20 m: the yard is laid with the flags of every ship that was broken here. Big calm fields, two close inks each; a few show who flew them."""
    L, U, n = 20.0, 2.5, 8; c = cp.Wrap(L, L, K, 51.2, 2, 31, size=(1024, 1024)); r = np.random.default_rng(44); own = -np.ones((n, n), int); F = []
    for w, h in [(2, 2)] * 8 + [(3, 2)] * 2 + [(2, 1)] * 5 + [(1, 2)] * 4 + [(1, 1)] * 64:       # laid like a drunk tiler would
        for _ in range(60):
            i, j = r.integers(0, n, 2); at = [((i + a) % n, (j + b) % n) for a in range(w) for b in range(h)]
            if all(own[a, b] < 0 for a, b in at):
                for a, b in at:
                    own[a, b] = len(F)
                F.append((int(i), int(j), w, h)); break
    for i, j in np.argwhere(own < 0):
        own[i, j] = len(F); F.append((int(i), int(j), 1, 1))
    INK = [("#b02550", "#8c1845"), ("#0f857e", "#0b6867"), ("#6431a0", "#4e2482"), ("#cf5520", "#aa3d18"), ("#cc8f28", "#b0701b"), ("#29499c", "#20387c")]; used = {}; big = 0
    for f, (i, j, w, h) in enumerate(F):
        near = {used.get(int(own[(i + a) % n, (j + b) % n])) for a in range(-1, w + 1) for b in range(-1, h + 1)}; free = [q for q in range(6) if q not in near] or list(range(6)); q = int(r.choice(free)); used[f] = q; A, B = INK[q]; x0, y0, x1, y1 = i * U + .09, j * U + .09, (i + w) * U - .09, (j + h) * U - .09; e = lambda: r.uniform(-.05, .05)      # noqa: E731
        m = c.mask([(x0 + e(), y0 + e()), (x1 + e(), y0 + e()), (x1 + e(), y1 + e()), (x0 + e(), y1 + e())]); c.lay(m, A); keep = c.clip; c.clip = m; W, H = x1 - x0, y1 - y0; X, Y = (x0 + x1) / 2, (y0 + y1) / 2; s = min(W, H); kind = (f * 5 + 1) % 7 if s > 3 else (0, 5, 2, 3, 1, 5, 4)[f % 7]
        if kind == 0:
            [c.fill([(x0 + W * k / 5, y0), (x0 + W * (k + 1) / 5, y0), (x0 + W * (k + 1) / 5, y1), (x0 + W * k / 5, y1)], B, 0) for k in (1, 3)]
        elif kind == 1:
            a, b = max(2, round(W / 1.2)), max(2, round(H / 1.2)); [c.fill([(x0 + W * u / a, y0 + H * v / b), (x0 + W * (u + 1) / a, y0 + H * v / b), (x0 + W * (u + 1) / a, y0 + H * (v + 1) / b), (x0 + W * u / a, y0 + H * (v + 1) / b)], B, 0) for u in range(a) for v in range(b) if (u + v) % 2]
        elif kind == 2:
            c.fill([(x0, y0), (x1, y1), (x1, y0)], B, 0)
        elif kind == 3:
            c.disc(X, Y, s * .34, B, 0)
        elif kind == 4:
            z = np.linspace(x0, x1, max(3, 2 * round(W / 1.3) + 1)); c.fill([(x0, y0 - .2)] + [(u, Y - H * .16 if k % 2 else Y + H * .14) for k, u in enumerate(z)] + [(x1, y0 - .2)], B, 0)
        elif kind == 5:
            c.dots(lambda P, Q: np.where((((P - x0) % L) < W) & (((Q - y0) % L) < H), np.clip(.72 - ((Q - y0) % L) / H * .85, 0, .62), 0), B, .34, 32)
        else:
            c.fill([(X - s * .12, y0), (X + s * .12, y0), (X + s * .12, y1), (X - s * .12, y1)], B, 0); c.fill([(x0, Y - s * .12), (x1, Y - s * .12), (x1, Y + s * .12), (x0, Y + s * .12)], B, 0)
        big += w * h >= 4; k = {1: 0, 4: 2, 6: 4, 9: 1}.get(big) if w * h >= 4 else None
        if k is not None:                                                                       # four of the big ones carry a sign
            z = s * .24
            if k == 0:
                [c.stroke([(X - z * 1.35, Y - g * z * .95), (X + z * 1.35, Y + g * z * .95)], z * .26, BONE, .05) for g in (-1, 1)]; [c.disc(X + a * z * 1.38, Y + b * z * .95 + d, z * .20, BONE, 0) for a in (-1, 1) for b in (-1, 1) for d in (-z * .14, z * .14)]
                q = smooth([(X - z * .95, Y + z * .25), (X - z * .6, Y + z * 1.02), (X + z * .6, Y + z * 1.02), (X + z * .95, Y + z * .25), (X + z * .5, Y - z * .30), (X + z * .46, Y - z * .85), (X - z * .46, Y - z * .85), (X - z * .5, Y - z * .30)], 5); c.fill(q, BONE, .12); [c.disc(X + g * z * .38, Y + z * .22, z * .25, K, 0) for g in (-1, 1)]; [c.stroke([(X + g * z, Y - z * .85), (X + g * z, Y - z * .5)], .09, K, 0) for g in (-.22, 0, .22)]
            elif k == 1:
                bonefish(c, X, Y, z * 1.45, BONE, 20)
            elif k == 2:
                c.eye(X, Y, z * 1.05, GOLD, (.3, -.3), .0, BONE, True, 0, 0, K, .13)
            elif k == 3:
                hook(c, X, Y, z * 1.35, BONE, -15)
            else:
                c.fill([(X - z * 1.5, Y + z * .45), (X - z * .7, Y + z * .1), (X, Y), (X + z * .7, Y + z * .1), (X + z * 1.5, Y + z * .45), (X + z * .9, Y - z * .55), (X, Y - z * .85), (X - z * .9, Y - z * .55)], K, 0); c.teeth([(X - z * 1.3, Y + z * .34), (X - z * .7, Y + z * .1), (X, Y), (X + z * .7, Y + z * .1), (X + z * 1.3, Y + z * .34)], 7, z * .62, BONE, -1, .06, True, 4)
        hi = tuple(np.clip(np.array(cp.rgb(A)) * 1.22 + .05, 0, 1)); c.stroke([(x0 + .20, y1 - .20), (x0 + W * r.uniform(.45, .85), y1 - .20)], .09, hi, .3); c.clip = keep
    return c.array(.012, 6)


PAGES = dict(scales=(p_scales, (1024, 1024)), planks=(p_planks, (1024, 512)), crew=(p_crew, (1024, 1024)), roof=(p_roof, (512, 512)), conc=(p_conc, (512, 512)), deck=(p_deck, (512, 512)), iron=(p_iron, (256, 256)), flags=(p_flags, (1024, 1024)))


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

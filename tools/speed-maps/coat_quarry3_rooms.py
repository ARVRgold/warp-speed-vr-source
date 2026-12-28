"""coat_quarry3_rooms: the two rooms inside the pump house of QUARRY LIGHT get the print of the outside.

  ground floor   gold paper with eyes and bolts, a pink stage curtain as dado, a wall-long squeezebox beast whose mouth is the window, a spider's web
                 over plum rays on the ceiling with the lamp as the spider's lunch
  upper floor    teal paper with ghosts, a chain of paper dolls as dado, a bat ten meters wide, the ceiling is one eye and its pupil is the lamp

The page hangs under the eight murals in the same texture, so the rooms cost no draw call. Shown only: every collider stays the old one."""
import math

import numpy as np

import coat_ink_o as ink
import coat_print as cp
import coat_quarry3_walls as w3
from coat_ink_o import oval, smooth
from coatkit import mf, rgb

INK, PINK, CREAM, TEAL, GOLD, MINT, CORAL, VIOLET, PLUM, BLUE, WHITE, SKY = "#15102a", "#ff2f7c", "#fff0d2", "#18b5a8", "#ffc21f", "#8ff0cc", "#ff7048", "#8d4fe6", "#4a1c6a", "#3f62ee", "#fffaf0", "#4fd0ec"
W_, D_, HT = 14.0, 10.0, 3.6                                                                  # the room, as build_demo_arena builds it
SIDES = dict(n=((0, 0, -1), (1, 0, 0), W_), s=((0, 0, 1), (-1, 0, 0), W_), e=((-1, 0, 0), (0, 0, -1), D_), w=((1, 0, 0), (0, 0, 1), D_))   # facing, the viewer's right, length
# openings: side, middle along x or z, width, bottom, top
OPEN = [[("s", -3, 1.6, 0, 2.2), ("w", -1, 1.4, 0, 2.2), ("n", 4, 2.2, 1.0, 2.3), ("n", -3, 2.2, 1.0, 2.3), ("s", 3, 2.6, 1.0, 2.3), ("e", 2, 1.8, 1.0, 2.3)],
        [("e", -2, 1.4, 0, 2.2), ("n", 4, 2.2, 1.0, 2.3), ("n", -3, 2.2, 1.0, 2.3), ("s", 3, 2.6, 1.0, 2.3), ("e", 2, 1.8, 1.0, 2.3)]]
LOUD = ("e", "w")
HOLE = (-1.6, 3.2)                                                                            # the stairwell: x below, z above
SLABS = [(-1.4, 7.0, -5.0, 5.0), (-7.0, -1.6, -5.0, 3.2)]                                     # x0, x1, z0, z1 of the upper floor
LAMP = [(2.8, 0.0), (0.0, 0.0)]
FRAME = [(MINT, "#2f9c8c"), (PINK, "#c2145c")]


# ================================================================================================= the page: one row of 2048 x 276 below the murals, about as fine as they are
PW, PH, PAD = 2048, 276, 8
CELL = [(0, 1000), (1006, 500), (1522, 240), (1786, 240)]                                     # first pixel and width: the beast, half a bat (the other half is its mirror), two papers
REP = 2.5


def m_beast(c):
    """Ten meters of squeezebox. The window (1.8 x 1.3 m, middle at 3.0, 1.65) is its mouth."""
    X, Y = 3.0, 1.65; c.lay(c.mask([(0, 0), (10, 0), (10, 3.6), (0, 3.6)]), PINK); c.rays(X, Y, 26, 1, 12, "#ff5c98", 4, .5); c.dots(lambda x, y: np.clip((1.0 - y) / 1.3, 0, 1), "#c2145c", .13, 30)
    c.lay(c.mask([(0, 0), (10, 0), (10, .26), (0, .26)]), PLUM); c.stroke([(-.1, .27), (10.1, .27)], .07, INK, .2)
    n = 11; xs = np.linspace(5.0, 8.95, n + 1); hi = lambda t: 2.72 + .22 * math.sin(3.4 * t) - .55 * t; lo = lambda t: .52 + .10 * math.sin(4.0 * t + 1) + .35 * t  # noqa: E731
    c.limb([(8.8, 1.45), (9.35, 1.35), (9.72, 1.9), (9.45, 2.6), (9.75, 3.0)], [.62, .42, .28, .20, .14], TEAL, .085); c.fill([(9.75 + (.34 if i % 2 == 0 else .15) * math.cos(math.pi / 2 + math.pi * i / 5), 3.02 + (.34 if i % 2 == 0 else .15) * math.sin(math.pi / 2 + math.pi * i / 5)) for i in range(10)], GOLD, .06)
    for x, k in ((5.5, 1), (7.0, -1), (8.3, 1)):                                              # boots
        c.fill(smooth([(x - .20, 1.0), (x + .20, 1.0), (x + .20, .42), (x + .62, .30), (x + .66, .10), (x - .24, .10)], 5), GOLD if k > 0 else CREAM, .075); c.stroke([(x - .22, .17), (x + .62, .17)], .05, INK, 0)
    for k in range(n):                                                                       # the bellows
        a, b = xs[k], xs[k + 1]; t0, t1 = k / n, (k + 1) / n; m = (a + b) / 2; e = .17; col = (VIOLET, SKY)[k % 2]
        c.fill([(a, lo(t0)), (m, lo((t0 + t1) / 2) - e), (b, lo(t1)), (b, hi(t1)), (m, hi((t0 + t1) / 2) + e), (a, hi(t0))], col, .07); c.lay(c.mask([(m, lo((t0 + t1) / 2) - e + .05), (b - .03, lo(t1) + .03), (b - .03, hi(t1) - .03), (m, hi((t0 + t1) / 2) + e - .05)]), "#6a35b8" if col == VIOLET else "#2fa4c8"); c.stroke([(m, lo((t0 + t1) / 2) - e), (m, hi((t0 + t1) / 2) + e)], .035, INK, .2)
    c.fill([(4.72, .42), (5.12, .38), (5.12, 2.98), (4.72, 3.02)], CREAM, .08)                 # keys behind the ear
    for k in range(7):
        y = .55 + .345 * k; c.stroke([(4.76, y), (5.08, y)], .03, INK, 0); k % 7 in (2, 6) or c.lay(c.mask([(4.72, y + .24), (4.95, y + .24), (4.95, y + .44), (4.72, y + .44)]), INK)
    head = smooth([(1.15, 2.55), (1.55, 3.12), (2.35, 3.05), (3.0, 3.20), (3.75, 3.05), (4.5, 3.10), (4.85, 2.5), (4.90, 1.4), (4.6, .55), (3.8, .22), (2.2, .22), (1.35, .55), (1.05, 1.4)], 8); c.fill(head, TEAL, .11, shade=("#0c7480", -70, .42, .10))
    for x, y, r in ((1.42, 1.9, .12), (1.36, 1.55, .08), (4.62, 1.75, .11), (4.58, 1.4, .07), (1.55, .8, .09), (4.4, .8, .10)):
        c.disc(x, y, r, "#6fe0cc", .03)
    c.fill(smooth([(1.72, 2.42), (2.4, 2.62), (3.0, 2.56), (3.6, 2.62), (4.28, 2.42), (4.36, 1.6), (4.2, .86), (3.6, .58), (2.4, .58), (1.8, .86), (1.64, 1.6)], 8), CORAL, .10); c.fill([(1.86, .86), (4.14, .86), (4.14, 2.44), (1.86, 2.44)], INK, 0)
    for k in range(7):                                                                       # teeth stand round the hole
        x = 1.93 + .357 * k; c.fill([(x - .165, 2.60), (x + .165, 2.60), (x, 2.30)], GOLD if k == 4 else WHITE, .045); c.fill([(x - .165, .70), (x + .165, .70), (x, 1.00)], WHITE if k != 1 else GOLD, .045)
    for s, r, look in ((-1, .43, (.4, -.7)), (1, .36, (-.5, -.6))):
        c.eye(3.0 + s * .62, 2.98, r, GOLD, look, .30 if s > 0 else .16, lidc="#0f8f92", lash=3, line=.075)
    c.fill(smooth([(1.25, 2.9), (.72, 3.32), (.5, 2.9), (.95, 2.5)], 6), VIOLET, .08); c.fill(smooth([(4.72, 2.95), (5.25, 3.4), (5.5, 3.0), (5.0, 2.55)], 6), VIOLET, .08)
    for x, y, s, col in ((.42, 1.75, .85, GOLD), (6.3, 3.05, .55, GOLD), (8.2, 2.95, .7, MINT), (.5, .75, .5, MINT)):
        c.fill([(x + a * s, y + b * s) for a, b in ((-.10, .5), (.32, .5), (.10, .10), (.36, .10), (-.22, -.55), (-.02, -.08), (-.30, -.08))], col, .06)


def m_bat(c):
    """A bat that fills the wall, with headphones."""
    X = 5.0; c.lay(c.mask([(0, 0), (10, 0), (10, 3.6), (0, 3.6)]), "#3b2f9e"); c.rays(X, 1.9, 30, 1, 12, "#4a3cb8", 6, .5); c.disc(X, 1.95, 1.72, GOLD, .09, shade=("#ff9d1f", -70, .5, .10)); c.dots(lambda x, y: np.clip((1.1 - y) / 1.4, 0, 1), "#2a1f78", .13, 30)
    c.lay(c.mask([(0, 0), (10, 0), (10, .26), (0, .26)]), PLUM); c.stroke([(-.1, .27), (10.1, .27)], .07, INK, .2)
    r = np.random.default_rng(4)
    for x, y, s in ((.55, .75, .15), (1.2, 3.25, .13), (8.9, 3.25, .15), (9.5, .75, .13), (3.1, 3.3, .10), (6.95, 3.32, .10), (2.6, .62, .10), (7.45, .60, .11)):
        c.fill([(x + (s if i % 2 == 0 else s * .4) * math.cos(math.pi / 2 + math.pi * i / 4), y + (s if i % 2 == 0 else s * .4) * math.sin(math.pi / 2 + math.pi * i / 4)) for i in range(8)], CREAM, .03)
    for s in (-1, 1):
        T = lambda q: [(X + s * a, b) for a, b in q]  # noqa: E731
        rim = [(.45, 1.9), (1.0, 2.55), (1.75, 2.75), (2.55, 3.28), (3.6, 3.12), (4.72, 2.35)]; hem = [(4.72, 2.35), (4.45, 1.75), (4.25, 1.15), (3.8, 1.42), (3.45, 1.30), (3.15, .72), (2.75, 1.10), (2.35, 1.02), (1.95, .52), (1.55, .98), (1.0, 1.0), (.45, 1.1)]
        up = [tuple(p) for p in smooth(rim, 6, False)]; lo = []
        for a, b, m in ((hem[0], hem[2], hem[1]), (hem[2], hem[5], (3.62, 1.52)), (hem[5], hem[8], (2.52, 1.28)), (hem[8], hem[11], (1.25, 1.22))):
            t = np.linspace(0, 1, 9)[:, None]; lo += [tuple(p) for p in (np.array(a) * (1 - t) ** 2 + 2 * t * (1 - t) * np.array(m) + np.array(b) * t ** 2)]
        wing = T(up + lo); c.fill(wing, PINK if s < 0 else PINK, .11, shade=("#b8125a", -90, .5, .10)); keep = c.clip; c.clip = c.mask(wing); c.disc(X + s * 2.62, 2.05, .56, CREAM, .07); c.disc(X + s * 2.62, 2.05, .37, TEAL, .05); c.disc(X + s * 2.62, 2.05, .19, INK, 0); c.disc(X + s * 2.62 + .13, 2.18, .07, WHITE, 0); c.clip = keep
        for q in ([(2.55, 3.2), (3.55, 2.5), (4.25, 1.2)], [(2.55, 3.2), (3.10, 2.1), (3.15, .78)], [(2.55, 3.2), (2.05, 2.0), (1.95, .58)]):
            c.stroke([tuple(p) for p in smooth(T(q), 8, False)], [.12, .05], INK, .2)
        c.stroke(T(up), [.13, .17, .10], INK, .2); c.fill(T([(2.44, 3.22), (2.66, 3.22), (2.52, 3.56)]), CREAM, .045)
        c.fill(T([(.30, 2.62), (.95, 3.50), (1.02, 2.25)]), VIOLET, .10); c.fill(T([(.50, 2.70), (.86, 3.18), (.88, 2.42)]), CORAL, .04)
        c.fill(T(smooth([(.16, .62), (.44, .62), (.48, .40), (.36, .33), (.28, .42), (.18, .33), (.08, .42)], 4)), CREAM, .055)
    c.fill(smooth([(X - .62, 1.5), (X - .5, .72), (X, .55), (X + .5, .72), (X + .62, 1.5), (X, 1.8)], 7), VIOLET, .10); c.fill(smooth([(X - .34, 1.25), (X - .26, .84), (X, .74), (X + .26, .84), (X + .34, 1.25)], 6), CREAM, .05)
    c.fill(oval(X, 2.12, 1.02, .90, n=50), VIOLET, .11, shade=("#5a2aa8", -70, .42, .09)); q = smooth([(X - 1.02, 2.15), (X - .82, 2.92), (X, 3.22), (X + .82, 2.92), (X + 1.02, 2.15)], 8, False); c.stroke(q, .27, INK, .1); c.stroke(q, .13, MINT, .1)
    for s in (-1, 1):
        c.fill(oval(X + s * 1.06, 2.08, .24, .42), MINT, .085); c.stroke([(X + s * 1.10, 1.86), (X + s * 1.10, 2.30)], .05, INK)
    c.eye(X - .42, 2.36, .40, GOLD, (.5, -.35), .22, lidc="#a56cf5", line=.075); c.eye(X + .42, 2.36, .33, GOLD, (-.7, .1), .36, lidc="#a56cf5", line=.075); c.fill([(X - .11, 2.08), (X + .11, 2.08), (X, 1.94)], INK, 0)
    mo = smooth([(X - .62, 1.86), (X, 1.78), (X + .62, 1.86), (X + .40, 1.46), (X, 1.36), (X - .40, 1.46)], 7); c.fill(mo, INK, .05); c.fill(smooth([(X - .24, 1.46), (X, 1.58), (X + .24, 1.46), (X, 1.38)], 6), CORAL, 0); [c.fill([(X + a - .10, 1.83), (X + a + .10, 1.83), (X + a, 1.56)], WHITE, .035) for a in (-.33, .33)]; [c.fill([(X + a - .06, 1.80), (X + a + .06, 1.80), (X + a, 1.70)], WHITE, .025) for a in (-.12, .06)]


def p_ground(c):
    """Gold paper, a curtain below, bunting above. Repeats every 2.5 m."""
    L = c.w; c.lay(c.mask([(0, 0), (L, 0), (L, 3.6), (0, 3.6)]), "#ffb92a"); c.dots(lambda x, y: np.clip((y - 1.5) / 2.2, 0, 1) * .8, "#ff9d2c", L / 20, 0); c.lay(c.mask([(0, 3.35), (L, 3.35), (L, 3.6), (0, 3.6)]), PLUM)
    for r in range(3):
        for k in range(3):
            x = L * (k + .25 + .5 * (r % 2)) / 3; y = 1.46 + .52 * r
            if (k + r) % 2 == 0:
                look = ((.6, 0), (-.6, .2), (0, -.7), (.4, .6), (-.5, -.5))[(k + 2 * r) % 5]; q = smooth([(x - .27, y), (x - .13, y + .15), (x, y + .18), (x + .13, y + .15), (x + .27, y), (x + .13, y - .15), (x, y - .18), (x - .13, y - .15)], 5); c.fill(q, CREAM, .04); c.disc(x + look[0] * .09, y + look[1] * .05, .105, (TEAL, PINK, VIOLET)[(k + r) % 3], .03); c.disc(x + look[0] * .09, y + look[1] * .05, .045, INK, 0); [c.stroke([(x + a, y + .21 - abs(a) * .28), (x + a * 1.5, y + .31 - abs(a) * .28)], .035, INK, 0) for a in (-.14, 0, .14)]
            else:
                c.fill([(x + a * .46, y + b * .46) for a, b in ((-.10, .5), (.32, .5), (.10, .10), (.36, .10), (-.22, -.55), (-.02, -.08), (-.30, -.08))], CORAL, .04)
    n = 4; w = L / n                                                                          # the curtain
    c.lay(c.mask([(0, 0), (L, 0), (L, 1.0), (0, 1.0)]), PLUM)
    for k in range(n):
        a = k * w; c.lay(c.mask([(a, .22), (a + w / 2, .12), (a + w, .22), (a + w, 1.0), (a, 1.0)]), PINK); c.lay(c.mask([(a + w * .60, .17), (a + w, .22), (a + w, 1.0), (a + w * .74, 1.0)]), "#c8165f"); c.lay(c.mask([(a + w * .16, .24), (a + w * .30, .20), (a + w * .24, .98), (a + w * .18, .98)]), "#ff7bab"); c.stroke([(a, .20), (a + w / 2, .10), (a + w, .20)], .055, INK, .1); c.stroke([(a, .2), (a + .02, .6), (a, 1.0)], .04, INK, .1)
        for j in range(5):
            u = (j + .5) / 5; y = .20 - .20 * min(u, 1 - u); c.stroke([(a + u * w, y - .03), (a + u * w, y - .10)], .045, GOLD, 0)
    c.lay(c.mask([(0, .96), (L, .96), (L, 1.10), (0, 1.10)]), INK); c.lay(c.mask([(0, .995), (L, .995), (L, 1.065), (0, 1.065)]), GOLD); [c.disc(L * (k + .5) / 8, 1.03, .022, INK, 0) for k in range(8)]; c.lay(c.mask([(0, 0), (L, 0), (L, .035), (0, .035)]), INK)
    n = 6; w = L / n; c.stroke([(-.1, 3.33), (L + .1, 3.33)], .05, INK, 0)
    for k in range(n):
        c.fill([(k * w + .02, 3.33), ((k + 1) * w - .02, 3.33), ((k + .5) * w, 2.98)], (PINK, TEAL, CREAM)[k % 3], .04)


def p_upper(c):
    """Teal paper, a chain of paper dolls below, slime above."""
    L = c.w; c.lay(c.mask([(0, 0), (L, 0), (L, 3.6), (0, 3.6)]), "#1fb0a8"); n = 5; w = L / n
    for k in range(-5, n + 1):
        c.lay(c.mask([(k * w, 1.0), (k * w + w * .5, 1.0), (k * w + w * .5 + 1.5, 3.6), (k * w + 1.5, 3.6)]), "#35c4b6")
    for r in range(3):
        for k in range(2):
            x = L * (k + .25 + .5 * (r % 2)) / 2; y = 1.50 + .60 * r
            if (k + r) % 3 == 0:
                c.fill([(x + (.24 if i % 2 == 0 else .10) * math.cos(math.pi / 2 + math.pi * i / 5), y + (.24 if i % 2 == 0 else .10) * math.sin(math.pi / 2 + math.pi * i / 5)) for i in range(10)], GOLD, .04)
            else:
                f = 1 if (k + r) % 2 else -1; c.fill(smooth([(x - .20, y - .26), (x - .19, y + .08), (x, y + .29), (x + .19, y + .08), (x + .20 + .06 * f, y - .26), (x + .10, y - .17), (x, y - .27), (x - .10, y - .17)], 5), WHITE, .042); [c.disc(x + e * .07 + .02 * f, y + .08, .035, INK, 0, ry=.05) for e in (-1, 1)]; c.disc(x + .02 * f, y - .04, .045, INK if k % 2 else PINK, 0, ry=.055)
    c.lay(c.mask([(0, 0), (L, 0), (L, 1.0), (0, 1.0)]), PLUM); [c.lay(c.mask([(L * (k + .1) / 8, 0), (L * (k + .6) / 8, 0), (L * (k + .5) / 8, .96), (L * (k + .2) / 8, .96)]), "#5b2580") for k in range(8)]; n = 4; w = L / n
    for k in range(n):                                                                       # dolls that hold hands: cat, ghost, cyclops, devil
        x = (k + .5) * w; kind = k % 4; col = (PINK, CORAL, GOLD, SKY)[kind]; c.stroke([(x - w / 2 - .02, .55), (x - w * .30, .47), (x, .50), (x + w * .30, .47), (x + w / 2 + .02, .55)], .155, INK, 0); c.stroke([(x - w / 2 - .02, .55), (x - w * .30, .47), (x, .50), (x + w * .30, .47), (x + w / 2 + .02, .55)], .085, col, 0)
        for e in (-1, 1):
            if kind == 0:
                c.fill([(x + e * .04, .84), (x + e * .20, .78), (x + e * .17, .95)], col, .035)
            if kind == 3:
                c.fill([(x + e * .06, .86), (x + e * .16, .82), (x + e * .20, .96)], CREAM, .03)
        c.fill([(x - .10, .52), (x + .10, .52), (x + .21, .10), (x + .06, .10), (x, .22), (x - .06, .10), (x - .21, .10)], col, .04); c.disc(x, .72, .185, col, .04)
        if kind == 2:
            c.disc(x, .73, .10, WHITE, .025); c.disc(x + .02, .73, .045, INK, 0)
        else:
            [c.disc(x + e * .075, .745, .036, INK, 0) for e in (-1, 1)]
        c.stroke([(x - .07, .64), (x, .61), (x + .07, .64)], .028, INK, 0); c.lay(c.mask([(x - .03, .625), (x + .02, .625), (x - .005, .585)]), WHITE)
    c.lay(c.mask([(0, .97), (L, .97), (L, 1.11), (0, 1.11)]), INK); c.lay(c.mask([(0, 1.005), (L, 1.005), (L, 1.075), (0, 1.075)]), GOLD); c.lay(c.mask([(0, 0), (L, 0), (L, .04), (0, .04)]), INK)
    r = np.random.default_rng(6); n = 5; w = L / n; low = [(k * w + w * .5 * j, 3.42 - (.02 if j == 0 else .16 + .30 * r.random())) for k in range(n) for j in (0, 1)]; a = np.linspace(0, 1, 97); xs = np.array([p[0] for p in low] + [L]); ys = np.array([p[1] for p in low] + [low[0][1]]); u = a * L; i = np.clip(np.searchsorted(xs, u, side="right") - 1, 0, len(xs) - 2); t = (u - xs[i]) / (xs[i + 1] - xs[i]); y = ys[i] + (ys[i + 1] - ys[i]) * (3 * t ** 2 - 2 * t ** 3); line = list(zip(u, y))  # noqa: E702
    c.lay(c.mask([(0, 3.7)] + line + [(L, 3.7)]), "#8fe03c"); c.stroke(line, .06, INK, .1); [c.disc(p[0] - .03, p[1] + .10, .03, "#e4ff9c", 0) for p in low[1::2]]


def one(k):
    if k < 2:
        c = ink.Ink(10.0, 3.6, PINK, 100, 4, 60 + k, size=(1000, PH)); c.line = .08; (m_beast, m_bat)[k](c); return c.array(.022, k)[:, :CELL[k][1]]
    c = cp.Wrap(REP, 3.6, GOLD, 100, 4, 70 + k, size=(CELL[k][1], PH)); c.wrap = "x"; c.line = .05; (p_ground, p_upper)[k - 2](c); return c.array(.018, k)


def p_rooms():
    from multiprocessing import get_context
    with get_context("fork").Pool(4) as p:
        a = p.map(one, range(4))
    out = np.zeros((PH, PW, 3))
    for (x, w), q, wrap in zip(CELL, a, (0, 0, 1, 1)):
        if wrap:
            out[:, x - PAD:x + w + PAD] = np.concatenate([q[:, -PAD:], q, q[:, :PAD]], 1)
        else:
            out[:, x:x + w] = q; out[:, x + w:x + w + 6] = q[:, -1:] if w == 1000 else q[:, :-7:-1]                    # the bat goes on as its own mirror
    return out


FULL = 2048 + PH


def material():
    """The murals of the outside on top, the rooms below: 2048 x 2324."""
    code = open(w3.__file__).read(); mine = open(__file__).read(); return cp.page("mural_print", lambda: np.concatenate([w3.p_murals(), p_rooms()], 0), (2048, FULL), 1.0, code[:code.index("def material")] + mine[:mine.index("def material")], mat="coat_mural_metal")


def room_uv(cell, u, v):
    """cell 0: the beast, 1: the bat, 2, 3: the papers; u, v in 0..1, v up."""
    i = 1.5 / PH; v = i + np.asarray(v, float) * (1 - 2 * i); u = np.asarray(u, float); x0, w = CELL[cell]; u = u * 2 if cell == 1 else u; x = x0 + (u * w if cell > 1 else 1 + u * (w - 1) if cell == 1 else 1 + u * (w - 2))
    return np.stack([x / PW, 1 - (2048 + PH * (1 - v)) / FULL], -1)


# ================================================================================================= the rooms
def clip(poly, x0, x1, y0, y1):
    """A convex shape cut to a rectangle."""
    p = [tuple(q) for q in poly]
    for ax, lim, sg in ((0, x0, 1), (0, x1, -1), (1, y0, 1), (1, y1, -1)):
        out = []
        for a, b in zip(p, p[1:] + p[:1]):
            da, db = sg * (a[ax] - lim), sg * (b[ax] - lim)
            if da >= 0:
                out.append(a)
            if (da > 0) != (db > 0) and abs(da - db) > 1e-9:
                t = da / (da - db); out.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))
        p = [q for k, q in enumerate(out) if k == 0 or math.dist(q, out[k - 1]) > 1e-4]
        if len(p) < 3:
            return []
    return p


class Rooms(object):
    def __init__(self, T, ph, house, slabs, stairs):
        self.T, self.ph, self.house, self.slabs, self.stairs, self.cut, self.walls, self.floor, self.lit = T, ph, house, slabs, stairs, [], [], [], []

    def P(self, x, y, z):
        return np.array(self.ph.point((x, y, z)))

    def V(self, d):
        return self.ph.M[:3, :3] @ np.asarray(d, float)

    def build(self):
        self.old(); [self.paper(f, sd) for f in (0, 1) for sd in "nsew"]; [self.frame(f, *o) for f in (0, 1) for o in OPEN[f]]; self.tiles(); self.web(); self.eye()
        for m in self.T.coat.parts["mural"]:                                                 # the old murals move up into the taller texture
            m.UV[:, 1] = 1 - (1 - m.UV[:, 1]) * 2048 / FULL
        self.T.coat.parts["mural"] += self.walls; print("    rooms: walls %d, cut paper %d, floors %d + %d triangles" % tuple(sum(m.nt for m in q) for q in (self.walls, self.cut, self.floor, self.lit)))

    # ---- what the old rooms were made of
    def old(self):
        import coat_quarry3_set as st
        T = self.T; Mi = np.linalg.inv(self.ph.M); add = lambda m: T.coat.parts.setdefault("paint", []).append(m)  # noqa: E731
        for f, it in enumerate(self.house):
            m = st.take(it); N = m.face_normals() @ Mi[:3, :3].T; c = m.P[m.I].mean(1) @ Mi[:3, :3].T + Mi[:3, 3]; y0 = f * HT; ax, az = np.abs(c[:, 0]), np.abs(c[:, 2]); flat = np.abs(N[:, 1]) < .1; inner = flat & (((np.abs(ax - W_ / 2) < .02) & (N[:, 0] * c[:, 0] < 0) & (np.abs(N[:, 0]) > .9)) | ((np.abs(az - D_ / 2) < .02) & (N[:, 2] * c[:, 2] < 0) & (np.abs(N[:, 2]) > .9)))
            tri = m.P[m.I]; area = np.linalg.norm(np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]), axis=1) / 2; want = 2 * (W_ + .6 + D_) * HT - sum(o[2] * (o[4] - o[3]) for o in OPEN[f]); assert abs(area[inner].sum() - want) < .2, ("the walls are not where they should be", f, area[inner].sum(), want)
            under = N[:, 1] > .5; under &= (ax < W_ / 2) & (az < D_ / 2) & (c[:, 1] < y0 + .02); a, b = [np.float32(rgb(q)) for q in FRAME[f]]; rim = (ax > W_ / 2 - .01) | (az > D_ / 2 - .01)

            def paint(n_, q_, keep=~(inner | under), N=N, c=c, rim=rim, a=a, b=b):
                n_, q_, r_ = N[keep], c[keep], rim[keep]; hole = r_ & (((np.abs(n_[:, 1]) > .5) & (q_[:, 1] > y0 + .3) & (q_[:, 1] < y0 + 2.5)) | (np.abs(n_[:, 1]) < .1)); return np.where(hole[:, None], np.where(n_[:, 1:2] < -.5, b, a), rgb(PLUM))
            add(cp.paint_by(m.select(~(inner | under)), paint))
        for it in self.slabs:
            add(cp.paint_by(st.take(it), lambda N, _c: np.where(np.abs(N[:, 1:2]) > .5, rgb(INK), rgb(INK))))
        m = st.take(self.stairs); y = lambda q: ((q[:, 1] - self.ph.M[1, 3]) / .2).astype(int) % 2  # noqa: E731
        N = m.face_normals(); keep = (N @ self.V([0, 0, -1]) < .9) & (N @ self.V([1, 0, 0]) < .9)
        add(cp.paint_by(m.select(keep), lambda N, q: np.where(N[:, 1:2] > .5, rgb(CREAM), np.where((np.abs(N @ self.V([1, 0, 0])) > .5)[:, None], np.where(y(q)[:, None] == 0, rgb(PINK), rgb(INK)), rgb(VIOLET)))))
        q = (m.P[m.I[~keep]].reshape(-1, 3) - self.ph.M[:3, 3]) @ self.ph.M[:3, :3]; x0, x1, z0 = q[:, 0].min(), q[:, 0].max(), q[:, 2].min(); lv = np.unique(np.round(q[:, 1], 3)); lv = lv[lv > .01]; n = len(lv); w = (x1 - x0) / n   # the side of the stairs: a crocodile that waits
        u = cp.Cut(self.P(x0, 0, z0), self.V([0, 0, -1])); side = [(0, 0), (x1 - x0, 0)] + [p for k in range(n - 1, -1, -1) for p in ((w * (k + 1), lv[k]), (w * k, lv[k]))]; u.flat(side, TEAL, 0); a, b = np.array([.35, -.02]), np.array([x1 - x0, lv[-1] - .62]); d = (b - a) / np.linalg.norm(b - a); o = np.array([d[1], -d[0]]); u.flat([a, b, b + o * .34, a + d * .5 + o * .34], CORAL, .006); u.stroke([a, b], .10, INK, .012); u.stroke([a + d * .5 + o * .34, b + o * .34], .08, INK, .012); T_ = np.linalg.norm(b - a); k = 11
        for i in range(k):
            s0, s1 = .30 + (T_ - .30) * i / k, .30 + (T_ - .30) * (i + 1) / k; u.flat([a + d * s0, a + d * s1, a + d * (s0 + s1) / 2 + o * .26], GOLD if i == 4 else WHITE, .018)
        u.z = .006
        for r, col in ((.52, INK), (.45, CREAM), (.27, GOLD), (.13, INK)):
            u.flat(cp.oval(4.12 - (.45 - r if r < .45 else 0) * .4, 1.15 + (.45 - r if r < .45 else 0) * .4, r, n=14 if r > .3 else 9), col, u.z); u.z += .006
        u.flat([(3.50, 1.42), (4.66, 1.72), (4.62, 1.36), (3.56, 1.10)][::-1], "#0c7480", u.z)
        for x, yy, r in ((3.2, .35, .13), (2.5, .32, .10), (4.75, .42, .12)):
            u.flat(cp.oval(x, yy, r, n=7), "#6fe0cc", .006)
        u.stroke([(0, .03), (x1 - x0, .03)], .06, INK, .012); self.cut.append(u.mesh()); h = lv[-1] - .25
        u = cp.Cut(self.P(x1, h / 2, (q[:, 2].min() + q[:, 2].max()) / 2), self.V([1, 0, 0])); st.face(u, float(np.ptp(q[:, 2])), h, CORAL, GOLD, 1); self.cut.append(u.mesh()); u = cp.Cut(self.P(x1, h + .125, (q[:, 2].min() + q[:, 2].max()) / 2), self.V([1, 0, 0])); u.rect(0, 0, float(np.ptp(q[:, 2])), .25, INK, 0); self.cut.append(u.mesh())

    # ---- walls
    def paper(self, f, sd):
        face, right, L = SIDES[sd]; ax = 0 if sd in "ns" else 2; sg = right[ax]; loud = sd == LOUD[f]; holes = [(sg * mid + L / 2 - w / 2, sg * mid + L / 2 + w / 2, a, b) for s_, mid, w, a, b in OPEN[f] if s_ == sd]; rep = (1, 2)[f] if loud else round(L / REP); step = L / rep
        us = np.unique(np.round([0, L] + [k * step for k in range(1, rep)] + [q for h in holes for q in h[:2]], 5)); vs = np.unique([0, HT] + [q for h in holes for q in h[2:]]); Q, U = [], []
        base = np.array(face, float) * -(W_ / 2 if ax == 2 else D_ / 2) - np.array(right, float) * L / 2
        for a, b in zip(us[:-1], us[1:]):
            for c, d in zip(vs[:-1], vs[1:]):
                if any(h[0] < (a + b) / 2 < h[1] and h[2] < (c + d) / 2 < h[3] for h in holes):
                    continue
                k = math.floor((a + b) / 2 / step); Q.append([base + np.array(right, float) * u + [0, f * HT + v, 0] for u, v in ((a, c), (b, c), (b, d), (a, d))]); g = [(u - k * step) / step for u in (a, b, b, a)]; g = [(1 - q if k else q) / 2 for q in g] if loud and f else g; U.append(room_uv(f if loud else 2 + f, g, [v / HT for v in (c, c, d, d)]))
        self.walls.append(self.quads(Q, U, self.V(face)))

    def quads(self, Q, U, n, col=None):
        """Quads in the room's meters -> a mesh in the world that faces n."""
        k = len(Q); V = np.array([self.P(*p) for q in Q for p in q]); I = (np.arange(k)[:, None, None] * 4 + np.array([[0, 1, 2], [0, 2, 3]])).reshape(-1, 3); fn = np.cross(V[I[:, 1]] - V[I[:, 0]], V[I[:, 2]] - V[I[:, 0]]); I = np.where((fn @ n < 0)[:, None], I[:, ::-1], I); m = mf.Mesh(V, I, np.tile(n, (4 * k, 1)), np.concatenate(U))
        if col is not None:
            m.C[:, :3] = np.float32(np.repeat(np.array([rgb(c) for c in col]), 4, 0))
        return m

    def frame(self, f, sd, mid, w, a, b):
        """Ink, color, ink round an opening; teeth or lashes on top of a window."""
        face, right, L = SIDES[sd]; ax = 0 if sd in "ns" else 2; p = np.array(face, float) * -(W_ / 2 if ax == 2 else D_ / 2); p[ax] = mid; u = cp.Cut(self.P(p[0], f * HT + a, p[2]), self.V(face)); u.INK = INK; loud = sd == LOUD[f]; door = a == 0; h = b - a; hw = w / 2

        def ring(i, o, col, z):
            y0 = 0 if door else -i; y1 = 0 if door else -o; q = lambda *p: u.flat(p, col, z)  # noqa: E731
            q((-hw - o, y1), (-hw - i, y0), (-hw - i, h + i), (-hw - o, h + o)); q((hw + i, y0), (hw + o, y1), (hw + o, h + o), (hw + i, h + i)); q((-hw - i, h + i), (hw + i, h + i), (hw + o, h + o), (-hw - o, h + o)); door or q((-hw - o, -o), (hw + o, -o), (hw + i, -i), (-hw - i, -i))
        if loud:
            ring(0, .05, INK, .006); self.cut.append(u.mesh()); return
        ring(0, .21, INK, .006); ring(.045, .165, FRAME[f][0], .012); n = 0 if door else max(5, int(w / .30))
        for k in range(n):
            x = -hw + (k + .5) * w / n; t = (x / hw) * .5; y = h + .19
            if f == 0:
                u.flat([(x - .125, y), (x + .125, y), (x, y + .26)], INK, .006); u.flat([(x - .07, y + .015), (x + .07, y + .015), (x, y + .17)], GOLD if k == 1 else WHITE, .012)
            else:
                u.flat([(x - .05, y), (x + .05, y), (x + t * .30, y + .30)], INK, .006)
        if door:                                                                              # a face over the door
            y = h + .50; u.z = .006; u.disc(0, y, .30, (PINK, CORAL)[f], .04, ry=.24, n=12); u.flat([(-.16, y - .10), (.16, y - .10), (0, y - .17)], INK, .024)
            for e in (-1, 1):
                u.flat(cp.oval(e * .11, y + .05, .075, n=7), WHITE, .024); u.flat(cp.oval(e * .11 + .02, y + .035, .035, n=5), INK, .030); u.flat([(e * .16, y + .20), (e * .28, y + .12), (e * .32, y + .36)], INK, .012)
        self.cut.append(u.mesh())

    # ---- floors: the page of the arena outside, six by four tiles
    def tiles(self):
        sx, sz = W_ / 6, D_ / 4; glow = {(0, 1, 1): 0, (0, 4, 2): 6, (0, 3, 0): 3, (1, 4, 1): 7, (1, 1, 2): 8, (1, 5, 3): 10}
        for f, y, cols, rects in ((0, .04, ("#8a6cf0", "#5f48cc"), [(-7, 7, -5, 5)]), (1, HT + .02, ("#ff8a5e", "#ffb56a"), SLABS)):
            Q, U, C, Q2, U2 = [], [], [], [], []
            for i in range(6):
                for j in range(4):
                    x0, x1, z0, z1 = -7 + i * sx, -7 + (i + 1) * sx, -5 + j * sz, -5 + (j + 1) * sz; n = glow.get((f, i, j))
                    for a, b, c, d in rects:
                        a, b, c, d = max(a, x0), min(b, x1), max(c, z0), min(d, z1)
                        if b - a < 1e-3 or d - c < 1e-3:
                            continue
                        q = [(a, y, c), (b, y, c), (b, y, d), (a, y, d)]; s, t = lambda x: (x - x0) / sx, lambda z: (z - z0) / sz  # noqa: E731
                        if n is None:
                            Q.append(q); U.append([((i + s(p[0])) / 4, (j + t(p[2])) / 4) for p in q]); C.append(cols[(i + j) % 2])
                        else:
                            Q2.append(q); U2.append([((1 + n % 3 + s(p[0])) / 4, (n // 3 + t(p[2])) / 4) for p in q])
            up = np.array([0, 1.0, 0]); self.floor.append(self.quads(Q, U, up, C)); self.lit.append(self.quads(Q2, U2, up, ["#d8d0dc"] * len(Q2)))

    # ---- ceilings
    def sky(self, y, rects):
        """A canvas under a ceiling. Local x runs against the room's x."""
        u = cp.Cut(self.P(0, y, 0), (0, -1.0, 0), self.V([0, 0, 1])); R = [(-b, -a, c, d) for a, b, c, d in rects]

        def put(poly, col, z):
            for r in R:
                q = clip(poly, *r); len(q) >= 3 and u.flat(q, col, z)

        def line(pts, w, col, z):
            p = np.asarray(pts, float); d = np.gradient(p, axis=0); d /= np.linalg.norm(d, axis=1, keepdims=True); k = np.stack([-d[:, 1], d[:, 0]], 1) * np.broadcast_to(np.asarray(w, float), (len(p),))[:, None] / 2; A, B = p + k, p - k; [put([A[i], A[i + 1], B[i + 1], B[i]], col, z) for i in range(len(p) - 1)]
        return u, put, line

    def lamp(self, u, x, y, z, r, col):
        """A round lamp: ink, cream, ink, light."""
        for k, c in ((1.55, INK), (1.38, CREAM), (1.12, INK)):
            u.flat(cp.oval(x, y, r * k, n=18), c, z); z += .006
        g = cp.Cut(u.o, u.M[:, 2], u.M[:, 1]); g.flat(cp.oval(x, y, r, n=18), col, z); self.T.coat.parts.setdefault("glow", []).append(g.mesh())

    def web(self):
        u, put, line = self.sky(HT - .25, SLABS); X, Y = -LAMP[0][0], LAMP[0][1]; R = 13.0; pol = lambda r, a: (X + r * math.cos(a), Y + r * math.sin(a)); n = 14; rn = np.random.default_rng(2)  # noqa: E731
        for r in SLABS:
            put([(-r[1], r[2]), (-r[0], r[2]), (-r[0], r[3]), (-r[1], r[3])], "#4a1c6a", .004)
        t = [2 * math.pi * (k + .18 * rn.uniform(-1, 1)) / n for k in range(n)]; t.append(t[0] + 2 * math.pi)
        for k in range(0, n, 2):
            put([(X, Y), pol(R, t[k]), pol(R, t[k + 1])], "#67298c", .010)
        for k in range(n):
            line([pol(.8, t[k]), pol(R, t[k])], [.05, .09], MINT, .016)
            for r in (1.75, 2.85, 4.1, 5.6, 7.4, 9.4):
                m = (t[k] + t[k + 1]) / 2; line([pol(r, t[k]), pol(r * .90, m), pol(r, t[k + 1])], .055, MINT, .016)
        for r, a, s, col in ((3.4, 2.05, .36, GOLD), (3.3, 4.3, .30, PINK), (4.9, .55, .34, CORAL), (6.6, 6.05, .38, GOLD), (7.9, 5.45, .32, PINK), (3.5, 5.85, .27, SKY)):   # eyes that got caught
            for e in (-1, 1):
                x, y = pol(r, a); x += e * s * 1.12; d = math.atan2(Y - y, X - x); u.flat(cp.oval(x, y, s * 1.16, n=11), INK, .022); u.flat(cp.oval(x, y, s, n=11), CREAM, .028); u.flat(cp.oval(x + s * .30 * math.cos(d), y + s * .30 * math.sin(d), s * .60, n=9), col, .034); u.flat(cp.oval(x + s * .42 * math.cos(d), y + s * .42 * math.sin(d), s * .30, n=7), INK, .040)
        for e in (-1, 1):                                                                     # the spider holds the lamp
            for k, a in enumerate((-.95, -.35, .30, .90)):
                q = [(X + e * .55 * math.cos(a), Y + .55 * math.sin(a)), (X + e * 1.35 * math.cos(a * 1.1), Y + 1.35 * math.sin(a * 1.1) + .25), (X + e * 1.75 * math.cos(a * 1.25), Y + 1.75 * math.sin(a * 1.25) - .12)]; u.stroke(q, [.17, .12, .05], INK, .024)
        self.lamp(u, X, Y, .030, .52, "#ffe9a8"); self.cut.append(u.mesh())

    def eye(self):
        u, put, line = self.sky(2 * HT, [(-7, 7, -5, 5)]); X, Y = 0.0, 0.0; n = 18; put([(-7, -5), (7, -5), (7, 5), (-7, 5)], "#33288c", .004); pol = lambda r, a: (X + r * math.cos(a), Y + r * math.sin(a))  # noqa: E731
        for k in range(n):
            put([(X, Y), pol(12, 2 * math.pi * k / n), pol(12, 2 * math.pi * (k + .5) / n)], "#4a3cc0", .010)
        al = [tuple(q) for q in smooth([(-6.0, 0), (-3.6, 2.35), (0, 3.2), (3.6, 2.35), (6.0, 0), (3.6, -2.2), (0, -2.9), (-3.6, -2.2)], 4)]
        for k in range(9):                                                                    # lashes
            a = math.radians(22 + 136 * k / 8); b = (5.1 * math.cos(a), 2.6 * math.sin(a)); d = (.28 * math.sin(a), -.28 * math.cos(a)); put([(b[0] - d[0], b[1] - d[1]), (b[0] + d[0], b[1] + d[1]), (6.9 * math.cos(a), 4.6 * math.sin(a))], INK, .016)
        u.flat(cp.grow(al, .15), INK, .016); u.flat(al, "#f2dcc0", .022)
        for x, y, d in ((-5.3, .1, .1), (-4.5, .9, -.25), (-4.4, -.8, .3), (5.3, .1, math.pi - .1), (4.5, .9, math.pi + .25), (4.4, -.8, math.pi - .3)):
            u.stroke([(x, y), (x + .7 * math.cos(d + .4), y + .7 * math.sin(d + .4)), (x + 1.3 * math.cos(d - .1), y + 1.3 * math.sin(d - .1)), (x + 1.8 * math.cos(d + .3), y + 1.8 * math.sin(d + .3))], [.13, .10, .07, .03], PINK, .028)
        for r, col in ((2.62, INK), (2.45, PINK), (1.95, CORAL), (1.42, GOLD)):
            u.flat(cp.oval(X, Y, r, n=26), col, .028 + (2.62 - r) * .012)
        for a, b, col in ((1.62, 1.50, INK), (1.62, 9, PINK)):                                # the upper lid
            q = clip(al, -9, 9, a, 9) if b == 9 else clip(cp.grow(al, .02), -9, 9, b, a); u.flat(q, col, .050)
        for k in range(12):
            a = 2 * math.pi * k / 12; b = .07; u.flat([pol(1.0, a - b), pol(2.38, a), pol(1.0, a + b)], INK, .046)
        self.lamp(u, X, Y, .056, .62, "#fff3c8"); self.cut.append(u.mesh())

    # ---- after the shade is baked: paper stays as it was printed
    def finish(self, s, M):
        for it in s.items:
            if s.mats[it.mat].name == "coat_mural_metal" and it.visible:
                k = it.mesh.UV[:, 1] < PH / FULL - 1e-4; it.mesh.C[k, :3] = 1.0; print("    rooms: %d corners without shade" % k.sum())
        s.add(mf.concat(self.cut), self.T.coat.mat["paint"], collide=None, shadows=False, hung=True)
        for key, ms in (("floor", self.floor), ("lit", self.lit)):
            s.add(mf.concat(ms), M[key], collide=None, shadows=False)

    def lights(self, s):
        """Two soft lamps below their drawings. The paper is lit from everywhere already; these only warm the middle of the room."""
        for f, col in ((0, "#ffd49a"), (1, "#ffe0ee")):
            s.light(self.ph.point((LAMP[f][0], f * HT + 2.35, LAMP[f][1])), col, intensity=.30, range=8)

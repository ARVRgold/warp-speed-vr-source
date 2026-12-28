"""coat_quarry3_walls: eight murals for the broken walls and the pump house of QUARRY LIGHT. Every wall has one square hole; every picture is built round
it. The canvas is 11.7 x 5.85 m, the hole always lies at HOLE, about 1.2 m wide: a pupil, a cavity in a tooth, the eye of a palm, a singing mouth."""
import math

import numpy as np

import coat_ink_o as ink
import coat_print as cp
from coat_ink_o import oval, smooth

INK, PINK, CREAM, TEAL, GOLD, MINT, CORAL, VIOLET, PLUM, BLUE, WHITE, SKY = "#15102a", "#ff2f7c", "#fff0d2", "#18b5a8", "#ffc21f", "#8ff0cc", "#ff7048", "#8d4fe6", "#4a1c6a", "#3f62ee", "#fffaf0", "#4fd0ec"
W, H = 11.7, 5.85
HOLE = (5.85, 2.0)
X0, Y0 = HOLE


def m_eye(c):
    c.lay(c.mask([(0, 0), (W, 0), (W, H), (0, H)]), PINK); c.dots(lambda x, y: np.clip((y - 2.6) / 4, 0, 1), "#ff86b2", .26, 30); c.dots(lambda x, y: np.clip((1.4 - y) / 3, 0, 1), "#c2145c", .22, 30)
    for k in range(9):                                                                       # lashes
        a = math.radians(28 + 124 * k / 8); x, y = X0 + 5.2 * math.cos(a), Y0 + 2.45 * math.sin(a); c.fill([(x - .30, y - .3), (X0 + 6.6 * math.cos(a), Y0 + 3.9 * math.sin(a)), (x + .30, y - .3)], INK, 0)
    al = smooth([(.25, 1.9), (2.0, 3.5), (4.2, 4.45), (5.85, 4.6), (7.5, 4.45), (9.7, 3.5), (11.45, 1.9), (9.6, .72), (7.6, .16), (5.85, .02), (4.1, .16), (2.1, .72)], 8); c.fill(al, CREAM, .20, shade=("#f3c9b8", 80, .35, .17)); keep = c.clip; c.clip = c.mask(al)
    c.dots(lambda x, y: np.clip((np.abs(x - X0) - 2.9) / 3.2, 0, 1) * .8, "#ff9db8", .26, 30)
    for k, (x, y, d) in enumerate(((.5, 1.9, 0), (1.1, 2.6, .35), (1.2, 1.2, -.35), (2.2, 3.3, .1), (11.2, 1.9, math.pi), (10.6, 2.6, 2.8), (10.5, 1.2, 3.5), (9.5, 3.3, 3.0))):
        q = [(x, y)]
        for j in range(4):
            q.append((q[-1][0] + .62 * math.cos(d + .5 * (-1) ** j), q[-1][1] + .36 * math.sin(d + .5 * (-1) ** j)))
        c.stroke(q, [.24, .07], INK, .3); c.stroke(q, [.15, .04], PINK, .3); f = q[2]; c.stroke([f, (f[0] + .35 * math.cos(d), f[1] + .42)], [.10, .03], PINK, .3)
    c.disc(X0, Y0, 2.62, INK, 0); pal = [TEAL, MINT, SKY, "#0f8f92", WHITE, PINK, TEAL, MINT]; r_ = np.random.default_rng(5)
    for i, (a, b) in enumerate(((1.10, 1.55), (1.60, 2.02), (2.07, 2.48))):                   # an iris of mirror tiles
        n = (12, 18, 24)[i]
        for j in range(n):
            t0, t1 = (j + .03 + .5 * (i % 2)) / n * 2 * math.pi, (j + .94 + .5 * (i % 2)) / n * 2 * math.pi; t = np.linspace(t0, t1, 5); c.lay(c.mask([(X0 + b * math.cos(u), Y0 + b * math.sin(u)) for u in t] + [(X0 + a * math.cos(u), Y0 + a * math.sin(u)) for u in t[::-1]]), pal[r_.integers(8)])
    c.disc(X0, Y0, 1.08, INK, 0); c.disc(X0 + 1.15, Y0 + 1.25, .42, WHITE, 0); c.disc(X0 - 1.5, Y0 - .9, .2, WHITE, 0); c.clip = keep; c.stroke(np.concatenate([al, al[:1]]), .20, INK, .3)


def m_tooth(c):
    c.lay(c.mask([(0, 0), (W, 0), (W, H), (0, H)]), GOLD); c.rays(X0, 2.4, 26, 1, 12, "#ffdb6e", 3, .5); lip = smooth([(.15, 3.3), (1.8, 4.75), (4.4, 5.35), (5.85, 5.05), (7.3, 5.35), (9.9, 4.75), (11.55, 3.3), (10.2, .95), (8.0, -.25), (5.85, -.5), (3.7, -.25), (1.5, .95)], 8); c.fill(lip, PINK, .20, shade=("#c2145c", -90, .4, .18)); c.stroke([(2.2, 4.42), (3.4, 4.86), (4.4, 4.95)], .16, "#ff9cc0", .3, True)
    mo = smooth([(1.1, 3.2), (2.6, 4.1), (5.85, 4.45), (9.1, 4.1), (10.6, 3.2), (9.4, 1.25), (7.7, .3), (5.85, .1), (4.0, .3), (2.3, 1.25)], 8); c.fill(mo, "#2a1046", .14); keep = c.clip; c.clip = c.mask(mo); c.fill(smooth([(2.8, .2), (3.6, 1.0), (4.6, .9), (7.1, .9), (8.1, 1.0), (8.9, .2), (5.85, -.6)], 8), CORAL, .10)
    for k, (x, w, d, col) in enumerate(((2.0, .72, 1.05, CREAM), (2.85, .80, 1.45, CREAM), (3.8, .92, 1.25, WHITE), (7.95, .92, 1.75, WHITE), (8.9, .82, 1.15, GOLD), (9.72, .72, 1.05, CREAM))):
        t = 4.42 - .62 * abs((x - X0) / 4) ** 2.2; c.fill(np.concatenate([[(x - w / 2, t + .4), (x + w / 2, t + .4)], [(x + w * .46, t - d * .7), (x + w * .30, t - d), (x - w * .30, t - d), (x - w * .46, t - d * .7)]]), col, .11, shade=("#cfe9e4" if col != GOLD else CORAL, -60, .4, .15))
    for x, w, d in ((2.75, .7, .75), (3.5, .75, .95), (8.2, .75, .95), (8.95, .7, .75)):
        b = .25 + .85 * abs((x - X0) / 4) ** 2.4; c.fill([(x - w / 2, b - .4), (x + w / 2, b - .4), (x + w * .42, b + d * .8), (x, b + d), (x - w * .42, b + d * .8)], WHITE, .10)
    c.clip = keep; big = smooth([(4.32, 4.62), (5.85, 4.75), (7.38, 4.62), (7.45, 2.2), (7.2, .75), (6.55, .42), (5.85, .62), (5.15, .42), (4.5, .75), (4.25, 2.2)], 8); c.fill(big, WHITE, .16, shade=("#bfe6e2", -50, .45, .17)); c.fill(cp.oval(X0, Y0, 1.20, 1.12, 26), "#6b2a1c", .12); c.stroke([(6.85, 2.75), (7.0, 3.2), (6.8, 3.5), (6.98, 3.9)], [.10, .03], INK, .4); c.stroke([(4.62, 3.9), (4.6, 3.2)], .16, "#ffffff", .3)
    for s in (-1, 1):                                                                        # flies, or notes
        c.stroke([(X0 + s * 3.2, 5.55), (X0 + s * 2.95, 5.3)], .08, INK); c.disc(X0 + s * 3.3, 5.6, .13, INK, 0)


def hand(c, x, y, k, col, nail, flip=1, line=.15, shade="#e6b58e"):
    T = lambda q: [(x + flip * a * k, y + b * k) for a, b in q]  # noqa: E731
    c.limb(T([(0, -2.6), (0, -.6)]), [1.45 * k, 1.35 * k], col, line)
    for a0, b0, a1, b1, w in ((-.95, .6, -1.25, 2.6, .58), (-.32, .9, -.38, 3.35, .62), (.34, .9, .42, 3.2, .60), (.95, .6, 1.22, 2.35, .52)):
        c.limb(T([(a0, b0 - .6), ((a0 + a1) / 2, (b0 + b1) / 2), (a1, b1)]), [w * k * 1.05, w * k, w * k * .9], col, line); c.fill(smooth(T([(a1 - .17, b1 - .10), (a1 + .17, b1 - .10), (a1 + .15, b1 + .22), (a1 - .15, b1 + .22)]), 5), nail, line * .5); c.stroke(T([(a0 * .55 + a1 * .45 - .14, b0 * .55 + b1 * .45), (a0 * .55 + a1 * .45 + .14, b0 * .55 + b1 * .45)]), line * .45, INK)
    c.limb(T([(1.0, -.7), (1.75, -.1), (2.15, .75)]), [.85 * k, .68 * k, .55 * k], col, line); c.fill(smooth(T([(2.02, .62), (2.32, .58), (2.38, .95), (2.12, 1.0)]), 5), nail, line * .5); p = smooth(T([(-1.28, .55), (-.6, 1.0), (.6, 1.0), (1.28, .5), (1.25, -.6), (.75, -1.35), (-.75, -1.35), (-1.25, -.6)]), 6); m = c.mask(p); c.lay(m, col); hold = c.clip; c.clip = m if hold is None else ink.ImageChops.multiply(m, hold); c.dots(lambda X, Y: np.clip((y - .2 * k - Y) / (1.8 * k), 0, 1), shade, .16 * max(k, .6), 32); c.clip = hold
    c.stroke(T([(-1.28, .55), (-1.32, 0), (-1.22, -.6), (-.80, -1.3)]), line, INK); c.stroke(T([(1.28, .52), (1.36, .1)]), line * .8, INK)


def m_hand(c):
    c.lay(c.mask([(0, 0), (W, 0), (W, H), (0, H)]), TEAL); c.dots(lambda x, y: np.clip((y - 1.2) / 5, 0, 1), "#6fe0cc", .30, 30); c.dots(lambda x, y: np.clip((1.2 - y) / 2, 0, 1), "#0d7f86", .24, 30)
    for x, y, s, f in ((2.9, 4.7, 1.5, 1), (8.9, 4.6, 1.6, 1), (.45, 5.0, .9, 1), (11.2, 5.1, .9, 1)):
        c.fill([(x + a * s, y + b * s) for a, b in ((-.10, .5), (.32, .5), (.10, .10), (.36, .10), (-.22, -.55), (-.02, -.08), (-.30, -.08))], GOLD, .11)
    hand(c, 1.75, 1.35, .80, CORAL, INK, -1, .13, "#d6452a"); hand(c, 10.0, 1.35, .80, PINK, GOLD, 1, .13, "#c2145c"); hand(c, X0, Y0, 1.10, CREAM, PINK, 1, .17)
    for x, col in ((1.75, WHITE), (10.0, WHITE)):
        c.fill(smooth([(x - .72, 1.3), (x, 1.78), (x + .72, 1.3), (x, .82)], 7), col, .09); c.disc(x, 1.3, .30, GOLD if x < 5 else TEAL, .07); c.disc(x, 1.3, .12, INK, 0)
    for k in range(9):
        a = math.radians(20 + 140 * k / 8); c.stroke([(X0 + 1.18 * math.cos(a), Y0 + 1.02 * math.sin(a)), (X0 + 1.50 * math.cos(a), Y0 + 1.36 * math.sin(a))], [.13, .04], INK)
    c.fill(cp.oval(X0, Y0, 1.22, 1.02, 30), INK, 0)


def record(c, x, y, r, lab, turn=0.0):
    c.disc(x, y, r, INK, 0); [c.stroke(oval(x, y, r * k, n=60), r * .025, "#5b4a86", 0) for k in (.88, .76, .64, .52)]; c.disc(x, y, r * .38, lab, 0); c.disc(x, y, r * .08, WHITE, 0)
    for t in (turn, turn + math.pi):
        c.lay(c.mask([(x + r * .42 * math.cos(t - .14), y + r * .42 * math.sin(t - .14)), (x + r * .96 * math.cos(t - .14), y + r * .96 * math.sin(t - .14)), (x + r * .96 * math.cos(t + .14), y + r * .96 * math.sin(t + .14)), (x + r * .42 * math.cos(t + .14), y + r * .42 * math.sin(t + .14))]), "#8d7ac4")


def m_octopus(c):
    c.lay(c.mask([(0, 0), (W, 0), (W, H), (0, H)]), BLUE); c.rays(X0, 2.6, 22, 1, 12, "#6a86ff", 5, .5)
    arms = [[(5.0, 1.0), (3.4, .35), (2.2, 1.0), (2.1, 2.3)], [(4.6, 2.0), (3.6, 2.3), (3.3, 3.6), (4.0, 4.7), (3.4, 5.3)], [(5.3, .6), (4.2, -.1), (2.6, -.1), (.8, .35), (.35, 1.4)], [(6.7, 1.0), (8.3, .35), (9.5, 1.0), (9.6, 2.3)], [(7.1, 2.0), (8.1, 2.3), (8.4, 3.6), (7.7, 4.7), (8.3, 5.3)], [(6.4, .6), (7.5, -.1), (9.1, -.1), (10.9, .35), (11.35, 1.4)]]
    for x, y, r, lab, t in ((2.0, 3.0, 1.35, GOLD, .6), (9.7, 3.0, 1.35, PINK, 2.2)):
        record(c, x, y, r, lab, t)
    for a in arms:
        c.limb(a, [1.0, .8, .6, .36], CORAL, .15, shade=("#d6452a", -80, .4, .16)); q = smooth(a, 6, False); [c.disc(p[0], p[1], .13 - .003 * k, "#ffd2b8", .05) for k, p in enumerate(q[3:-3:2])]
    c.disc(.4, 1.75, .42, MINT, .1); c.disc(11.3, 1.75, .42, MINT, .1); c.fill(smooth([(3.95, 1.2), (3.85, 3.4), (4.5, 5.0), (5.85, 5.6), (7.2, 5.0), (7.85, 3.4), (7.75, 1.2), (6.9, .45), (5.85, .3), (4.8, .45)], 8), CORAL, .18, shade=("#d6452a", -50, .42, .18))
    q = smooth([(3.6, 3.7), (4.1, 5.2), (5.85, 5.9), (7.6, 5.2), (8.1, 3.7)], 8, False); c.stroke(q, .46, INK, .1); c.stroke(q, .24, GOLD, .1)
    for s in (-1, 1):
        c.fill(oval(X0 + s * 2.15, 3.5, .50, .82), PINK, .15); c.eye(X0 + s * .82, 3.85, .70, GOLD, (-s * .3, -.6), .34, lidc="#ff8d66"); c.stroke([(X0 + s * .30, 4.72), (X0 + s * 1.45, 4.98)], [.22, .10], INK)
    c.fill(cp.oval(X0, Y0, 1.24, 1.08, 30), INK, 0); c.fill(cp.oval(X0, Y0, 1.42, 1.24, 30), PINK, .12); c.fill(cp.oval(X0, Y0, 1.16, 1.0, 30), INK, 0); c.disc(4.45, 5.05, .16, "#ffd2b8", 0); c.disc(4.75, 5.3, .10, "#ffd2b8", 0)


def m_skull(c):
    c.lay(c.mask([(0, 0), (W, 0), (W, H), (0, H)]), VIOLET); c.dots(lambda x, y: np.clip((np.abs(x - X0) - 2.5) / 4, 0, 1), "#b78bff", .30, 30); q = smooth([(1.9, 3.2), (2.7, 5.3), (5.85, 6.1), (9.0, 5.3), (9.8, 3.2)], 8, False); c.stroke(q, .62, INK, .1); c.stroke(q, .34, GOLD, .1)
    c.fill(smooth([(2.5, 3.2), (2.9, 4.7), (4.4, 5.5), (5.85, 5.65), (7.3, 5.5), (8.8, 4.7), (9.2, 3.2), (8.7, 1.8), (7.9, 1.2), (7.8, -.2), (5.85, -.4), (3.9, -.2), (3.8, 1.2), (3.0, 1.8)], 8), CREAM, .20, shade=("#e8c08e", -60, .38, .18))
    for s in (-1, 1):
        c.fill(oval(X0 + s * 3.95, 2.9, .72, 1.25), PINK, .17); c.stroke(oval(X0 + s * 3.95, 2.9, .38, .78), .10, INK); c.disc(X0 + s * 1.85, 3.45, 1.16, INK, 0); record(c, X0 + s * 1.85, 3.45, 1.06, (TEAL, PINK)[s > 0], .8); c.disc(X0 + s * 1.85 + .2, 3.65, .13, WHITE, 0)
    c.fill([(X0, 3.55), (X0 + 1.40, 1.15), (X0 + .5, 1.0), (X0, 1.25), (X0 - .5, 1.0), (X0 - 1.40, 1.15)], INK, .12); c.lay(c.mask([(3.95, .72), (7.75, .72), (7.75, 0), (3.95, 0)]), INK)
    for k in range(8):
        c.lay(c.mask([(4.05 + .46 * k, .64), (4.45 + .46 * k, .64), (4.45 + .46 * k, 0), (4.05 + .46 * k, 0)]), GOLD if k == 5 else WHITE)
    c.stroke([(7.4, 5.4), (7.1, 4.9), (7.5, 4.75), (7.2, 4.35)], [.11, .03], INK, .4)
    for x, y, r in ((1.0, 4.9, .45), (10.7, 4.9, .45), (.8, 1.0, .35), (10.9, 1.0, .35)):
        c.fill([(x + (r if i % 2 == 0 else r * .45) * math.cos(math.pi / 2 + math.pi * i / 5), y + (r if i % 2 == 0 else r * .45) * math.sin(math.pi / 2 + math.pi * i / 5)) for i in range(10)], GOLD, .09)


def m_spider(c):
    c.lay(c.mask([(0, 0), (W, 0), (W, H), (0, H)]), MINT); p = (X0, 6.6)
    for r in (1.6, 2.6, 3.7, 4.9, 6.2):
        a = np.linspace(math.pi, 2 * math.pi, 15); q = [(p[0] + r * 1.3 * math.cos(t), p[1] + r * math.sin(t)) for t in a]; [c.stroke([q[k], ((q[k][0] + q[k + 1][0]) / 2, (q[k][1] + q[k + 1][1]) / 2 + .12 * r / 3), q[k + 1]], .05, "#ffffff", .2) for k in range(14)]
    for t in np.linspace(math.pi, 2 * math.pi, 15):
        c.stroke([p, (p[0] + 11 * math.cos(t), p[1] + 8.5 * math.sin(t))], .05, "#ffffff", .2)
    c.stroke([(X0, 5.9), (X0, 4.6)], .08, INK)
    for s in (-1, 1):                                                                        # legs in striped stockings
        for k, (a, b, d, e) in enumerate(((2.2, 4.6, 3.6, 3.1), (3.3, 4.2, 4.9, 1.9), (3.5, 2.6, 5.4, .5), (2.4, .9, 3.6, -.3))):
            q = [(X0 + s * 1.2, 2.5 - .25 * k), (X0 + s * a, b), (X0 + s * d, e)]; c.limb(q, [.55, .44, .24], VIOLET, .12); z = smooth(q, 14, False); [c.stroke([z[j] + np.array([-(z[j + 1] - z[j])[1], (z[j + 1] - z[j])[0]]) / np.linalg.norm(z[j + 1] - z[j]) * .19 * u for u in (-1, 1)], .13, GOLD, 0) for j in range(5, 25, 4)]
    c.disc(X0, Y0 + .05, 2.02, VIOLET, .18, shade=("#5a2aa8", -50, .45, .18)); c.fill([(X0 - 1.35, Y0 + 1.55), (X0 + 1.35, Y0 + 1.55), (X0 + .98, Y0 + .4), (X0 + .98, Y0 - .4), (X0 + 1.35, Y0 - 1.55), (X0 - 1.35, Y0 - 1.55), (X0 - .98, Y0 - .4), (X0 - .98, Y0 + .4)], PINK, .13); c.fill(cp.oval(X0, Y0, .98, .98, 24), INK, 0); c.disc(X0, 4.35, 1.05, VIOLET, .16)
    for x, y, r in ((-.42, 4.45, .40), (.42, 4.45, .40), (-.95, 4.75, .20), (.95, 4.75, .20), (-.18, 5.08, .17), (.18, 5.08, .17)):
        c.eye(X0 + x, y, r, GOLD, (.2, -.5), .2 if r > .3 else 0, lidc="#a56cf5")
    c.teeth([(X0 - .35, 3.86), (X0 + .35, 3.86)], 2, .42, WHITE, -1, .07, True, 1); c.fill([(X0 - .62, 5.25), (X0 + .62, 5.25), (X0 + .5, 5.4), (X0 + .42, 6.0), (X0 - .42, 6.0), (X0 - .5, 5.4)], INK, 0); c.lay(c.mask([(X0 - .46, 5.42), (X0 + .46, 5.42), (X0 + .44, 5.58), (X0 - .44, 5.58)]), PINK)


def m_fish(c):
    c.lay(c.mask([(0, 0), (W, 0), (W, H), (0, H)]), "#3b2f9e"); c.dots(lambda x, y: np.clip(1.1 - np.hypot(x - 1.9, y - 4.6) / 3.6, 0, 1), GOLD, .26, 30); c.dots(lambda x, y: np.clip((1.5 - y) / 3, 0, 1), "#2a1f78", .24, 30)
    c.fill([(9.4, 2.5), (11.6, 4.7), (11.0, 2.4), (11.6, .1), (9.4, 1.9)], CORAL, .16); c.fill([(5.0, 3.8), (6.2, 5.6), (7.0, 4.6), (7.9, 5.4), (8.4, 4.2), (9.3, 4.4), (9.0, 3.0)], CORAL, .15); body = smooth([(1.2, 2.9), (2.6, 4.0), (5.0, 4.7), (7.6, 4.1), (9.6, 2.8), (9.8, 1.8), (7.8, .3), (5.2, -.2), (2.8, .0), (1.5, .8), (3.2, 1.35), (3.6, 1.9), (3.0, 2.35)], 8); c.fill(body, TEAL, .19, shade=("#0c7480", -80, .42, .18))
    c.fill([(1.25, 2.85), (3.0, 2.30), (3.6, 1.9), (3.2, 1.35), (1.55, .85), (2.3, 1.85)], "#1a0c34", .10); up, lo = [(1.45, 2.80), (2.3, 2.52), (3.35, 2.12)], [(1.7, .88), (2.6, 1.14), (3.3, 1.45)]; c.teeth(up, 5, [.75, .55, .3], WHITE, -1, .07, True, 1); c.teeth(lo, 5, [.8, .55, .3], WHITE, 1, .07, True, 2)
    st = [(5.0, 4.6), (4.2, 5.7), (2.7, 5.75), (1.95, 4.95)]; q = smooth(st, 8, False); c.stroke(q, .24, INK, .1); c.stroke(q, .10, TEAL, .1); c.disc(1.9, 4.6, .52, GOLD, .13); c.disc(1.75, 4.75, .15, WHITE, 0); c.fill(cp.oval(X0, Y0, 1.50, 1.36, 30), CREAM, .14); c.fill(cp.oval(X0, Y0, 1.10, 1.02, 30), INK, 0); c.stroke([(4.4, 3.6), (5.7, 3.85), (7.0, 3.5)], [.12, .28, .12], INK)
    for x in (7.9, 8.5, 9.1):
        c.stroke(smooth([(x, 1.1 + (x - 7.9) * .3), (x + .28, 1.9), (x, 2.9 - (x - 7.9) * .35)], 6, False), .10, INK)
    for x, y, r in ((.6, 3.4, .22), (.9, 4.0, .14), (.5, 2.5, .13), (10.4, 5.2, .2), (10.9, 4.95, .12)):
        c.disc(x, y, r, SKY, .06); c.disc(x - r * .3, y + r * .3, r * .22, WHITE, 0)


def m_singer(c):
    c.lay(c.mask([(0, 0), (W, 0), (W, H), (0, H)]), "#ff8a3c"); c.rays(X0, Y0, 24, 1, 12, "#ffb347", 8, .5); r = np.random.default_rng(3)
    for k in range(13):                                                                      # hair
        a = math.radians(8 + 164 * k / 12); w = math.radians(8); R = 4.6 + 1.0 * r.random() + (1.2 if 3 < k < 9 else 0); c.fill([(X0 + 2.0 * math.cos(a - w * 1.5), 2.3 + 1.9 * math.sin(a - w * 1.5)), (X0 + R * math.cos(a), 2.3 + R * .86 * math.sin(a)), (X0 + 2.0 * math.cos(a + w * 1.5), 2.3 + 1.9 * math.sin(a + w * 1.5))], (MINT, TEAL)[k % 2], .14)
    c.fill(smooth([(3.6, 2.6), (3.95, 4.0), (5.0, 4.75), (5.85, 4.85), (6.7, 4.75), (7.75, 4.0), (8.1, 2.6), (7.7, 1.0), (6.7, .1), (5.85, -.05), (5.0, .1), (4.0, 1.0)], 8), PINK, .19, shade=("#c2145c", -50, .42, .18))
    for s in (-1, 1):
        x = X0 + s * 1.08; c.stroke([(x - .52, 3.95), (x + s * .05, 3.72), (x - .52 * -1, 3.95)][::1], .19, INK); c.stroke([(x - .55, 3.55), (x, 3.78), (x + .55, 3.55)], .10, INK); c.fill(oval(X0 + s * 2.45, 2.7, .38, .55), PINK, .13); c.disc(X0 + s * 2.55, 2.15, .15, GOLD, .06); c.fill([(x - .1, 3.42), (x + .16, 3.42), (x + .30, 2.7), (x + .02, 2.52), (x - .24, 2.7)], SKY, .07)
    c.fill(cp.oval(X0, Y0 - .02, 1.42, 1.32, 30), CREAM, .15); c.fill(cp.oval(X0, Y0 - .02, 1.12, 1.02, 30), INK, 0)
    for k in range(14):
        a = 2 * math.pi * k / 14; c.stroke([(X0 + 1.12 * math.cos(a), Y0 + 1.02 * math.sin(a)), (X0 + 1.40 * math.cos(a), Y0 + 1.30 * math.sin(a))], .06, INK, 0)
    c.limb([(10.4, -.4), (9.2, .7), (8.75, 1.0)], [1.0, .8, .7], PINK, .15); c.fill([(8.35, 1.15), (8.75, .65), (10.1, 1.8), (9.8, 2.2)][::-1], INK, 0); c.disc(8.35, .72, .58, "#c9c4e0", .13); [c.stroke([(8.35 - .4, .72 + d), (8.35 + .4, .72 + d + .1)], .05, INK, 0) for d in (-.25, 0, .22)]
    for x, y, s in ((1.3, 1.0, 1.4), (.9, 3.6, 1.0), (10.9, 3.9, 1.2)):
        c.fill([(x + a * s, y + b * s) for a, b in ((-.10, .5), (.32, .5), (.10, .10), (.36, .10), (-.22, -.55), (-.02, -.08), (-.30, -.08))], WHITE, .10)


CELLS = [m_eye, m_tooth, m_hand, m_octopus, m_skull, m_spider, m_fish, m_singer]


def one(k):
    c = ink.Ink(W, H, CREAM, 1024 / W, 2, 40 + k, size=(1024, 512)); c.line = .14; CELLS[k](c); return c.array(.022, k)


def p_murals():
    from multiprocessing import get_context
    with get_context("fork").Pool(4) as p:
        a = p.map(one, range(8))
    return np.concatenate([np.concatenate(a[2 * r:2 * r + 2], 1) for r in range(4)], 0)


def material():
    return cp.page("mural_print", p_murals, (2048, 2048), 1.0, open(__file__).read()[:open(__file__).read().index("def material")], mat="coat_mural_metal")


def cell_uv(k, x, y):
    """Meters on the canvas -> atlas."""
    i = .003; u = np.clip(np.asarray(x) / W, i, 1 - i); v = np.clip(np.asarray(y) / H, i, 1 - i); return np.stack([(k % 2 + u) / 2, 1 - (k // 2 + 1 - v) / 4], -1)


FRAME = [PINK, GOLD, PINK, GOLD, TEAL, GOLD, CORAL, MINT]                                     # the ring round the hole
INSIDE = [GOLD, CORAL, PINK, MINT, PINK, GOLD, PINK, GOLD]                                    # the four faces inside it

"""coat_quarry3_crates: the speaker crates of QUARRY LIGHT are creatures. Eight long sides, seven ends, one underside, all cut from flat color
(coat_print.Cut), so the ink edge is sharp from any distance. A long side is 6.06 x 2.6 m, an end 2.44 x 2.6 m. No colliders: the crates keep theirs."""
import math

import numpy as np

import coat_ink_o as ink
import coat_print as cp
from coat_print import oval, soft

INK, PINK, CREAM, TEAL, GOLD, MINT, CORAL, VIOLET, PLUM, BLUE, WHITE, SKY = "#15102a", "#ff2f7c", "#fff0d2", "#18b5a8", "#ffc21f", "#8ff0cc", "#ff7048", "#9a5cf0", "#4a1c6a", "#4a6af5", "#fffaf0", "#4fd0ec"


def paper(c, w, h, col, edge=0.055):
    """The sheet itself, with its ink border."""
    c.flat([(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)], INK, 0.0); a, b, k = w / 2 - edge, h / 2 - edge, 0.10; c.flat([(-a + k, -b), (a - k, -b), (a, -b + k), (a, b - k), (a - k, b), (-a + k, b), (-a, b - k), (-a, -b + k)], col, c.STEP); c.z = c.STEP * 2


def burst(c, x, y, n, r0, col, w, h, turn=0.0, share=0.5):
    """Rays behind a figure, clipped to the sheet."""
    a, b = w / 2 - 0.055, h / 2 - 0.055
    for i in range(n):
        q = []
        for s in (-1, 1):
            t = (i + turn + s * share / 2) / n * 2 * math.pi; dx, dy = math.cos(t), math.sin(t); k = min([(a - x) / dx if dx > 1e-6 else (-a - x) / dx if dx < -1e-6 else 99, (b - y) / dy if dy > 1e-6 else (-b - y) / dy if dy < -1e-6 else 99]); q.append(((x + r0 * dx, y + r0 * dy), (x + k * dx, y + k * dy), k))
        (p0, p1, _), (q0, q1, _) = q; poly = [p0, p1]
        for cx, cy in ((a, b), (-a, b), (-a, -b), (a, -b)):                                   # round a corner of the sheet
            t = math.atan2(cy - y, cx - x) % (2 * math.pi); t0, t1 = (i + turn - share / 2) / n * 2 * math.pi % (2 * math.pi), (i + turn + share / 2) / n * 2 * math.pi % (2 * math.pi)
            if (t0 < t < t1) or (t1 < t0 and (t > t0 or t < t1)):
                poly.append((cx, cy))
        c.flat(poly + [q1, q0], col, c.z)
    c.z += c.STEP


def dots(c, x0, x1, y0, y1, step, col, tone):
    """Halftone, big enough to be geometry: hexagons."""
    k = 0
    for j, y in enumerate(np.arange(y0, y1 + 1e-6, step * 0.87)):
        for x in np.arange(x0 + (step / 2 if j % 2 else 0), x1 + 1e-6, step):
            r = step * 0.52 * math.sqrt(max(0.0, min(1.0, tone(x, y))))
            if r > step * 0.10:
                c.flat(oval(x, y, r, n=6), col, c.z); k += 1
    c.z += c.STEP


# ================================================================================================= long sides
def s_grin(c, bg, rays, eye, cap):
    """Loudspeaker eyes, and a mouth whose teeth are the bars of an equalizer."""
    paper(c, 6.06, 2.6, bg); burst(c, 0, -0.1, 14, 0.9, rays, 6.06, 2.6); c.shape(soft([(-1.75, .62), (-0.9, .30), (0, .22), (.9, .30), (1.75, .62), (1.62, -.45), (.95, -1.02), (0, -1.14), (-.95, -1.02), (-1.62, -.45)], 3), PINK if bg != PINK else CORAL, 0.06); c.shape(soft([(-1.55, .44), (-.8, .16), (0, .09), (.8, .16), (1.55, .44), (1.42, -.42), (.85, -.86), (0, -.96), (-.85, -.86), (-1.42, -.42)], 3), "#2a1046", 0.03)
    lv = [2, 4, 3, 5, 4, 2, 4, 3, 2]                                                      # the bars are flat: 29 of them on every such crate
    for k, n in enumerate(lv):
        x = -1.20 + k * 0.30; base = -0.86 + 0.42 * abs(x / 1.2) ** 2.2
        for j in range(n):
            y = base + 0.075 + j * 0.185; top = 0.06 + 0.24 * abs(x / 1.3) ** 1.6
            if y + 0.07 < top:
                c.flat([(x - .115, y - .065), (x + .115, y - .065), (x + .115, y + .065), (x - .115, y + .065)], (MINT, MINT, GOLD, GOLD, PINK)[j], c.z + .012)
    for s in (-1, 1):
        c.speaker(s * 2.22, .36, .70, eye, cap, INK, CREAM, 20, .10, 6, look=(-s * .8, -.5)); c.lid(s * 2.22, .36, .70, bg, .42, s * 16, z=c.z + .10); c.shape([(s * 2.95, -.62), (s * 2.95, -.98), (s * 2.05, -1.02), (s * 2.35, -.70)], cap, .04)


def s_cyclops(c, bg, rays, eye, cap):
    """One great eye, and it has heard everything."""
    paper(c, 6.06, 2.6, bg); burst(c, 0, .18, 18, 1.0, rays, 6.06, 2.6, .5)
    for s in (-1, 1):                                                                         # arms with small mouths of brass
        q = [(s * .9, -.2), (s * 1.6, -.75), (s * 2.2, -.35), (s * 2.35, .35)]; w = ink.tube(q, [.42, .36, .30, .26], 5); c.shape([tuple(p) for p in w], TEAL if bg != TEAL else PINK, .05); c.speaker(s * 2.38, .62, .46, cap, eye, INK, CREAM, 14, .10); c.disc(s * 1.62, -.72, .07, CREAM, .03); c.disc(s * 2.1, -.42, .06, CREAM, .03)
    c.speaker(0, .20, 1.02, eye, CREAM, cap, "#ffe08a", 26, .13, 10); z = c.z; c.lathe(0, .20, [(.42, z + .13), (.26, z + .19), (0, z + .21)], [INK, INK], 14); c.flat(oval(.16, .40, .10, n=9), WHITE, z + .23); c.lid(0, .20, 1.02, bg, .50, 0, z=z + .14, lashes=7)
    c.shape([(-1.15, -.88), (1.15, -.88), (.95, -1.19), (-.95, -1.19)], "#2a1046", .05); c.teeth(-1.05, 1.05, -.90, .22, 8, CREAM, 1, True, .05, odd=((5,), GOLD))


def s_cassette(c, bg, rays, eye, cap):
    """A tape that has eaten other tapes."""
    paper(c, 6.06, 2.6, bg); dots(c, -2.75, 2.75, -1.05, 1.05, .38, rays, lambda x, y: (abs(x) - 1.3) / 1.7)
    b = [(-2.05, -1.05), (2.05, -1.05), (2.12, -.95), (2.12, .95), (2.0, 1.07), (-2.0, 1.07), (-2.12, .95), (-2.12, -.95)]; c.shape(b, cap, .07); c.shape([(-1.85, -.30), (1.85, -.30), (1.85, .88), (-1.85, .88)], CREAM, .045); c.flat([(-1.85, .62), (1.85, .62), (1.85, .76), (-1.85, .76)], eye, c.z)
    c.shape([(-1.45, -.16), (1.45, -.16), (1.45, .52), (-1.45, .52)], "#2a1046", .04)
    for s in (-1, 1):
        x = s * .86; z = c.z; c.lathe(x, .18, [(.46, z), (.44, z + .05), (.30, z + .05)], [INK, "#6b3b2a"], 18); c.lathe(x, .18, [(.30, z + .05), (.28, z + .08), (0, z + .09)], [WHITE, WHITE], 12)
        for k in range(6):
            a = math.pi / 3 * k + s * .2; c.flat([(x + .29 * math.cos(a - .13), .18 + .29 * math.sin(a - .13)), (x + .29 * math.cos(a + .13), .18 + .29 * math.sin(a + .13)), (x + .19 * math.cos(a), .18 + .19 * math.sin(a))], INK, z + .10)
        c.flat(oval(x - s * .06, .13, .10, n=9), INK, z + .10); c.flat(oval(x - s * .06 + .04, .17, .03, n=6), WHITE, z + .105); c.shape([(x - .52, .56 + .13 * -s), (x + .52, .56 + .13 * s), (x + .52, .72 + .13 * s), (x - .52, .72 + .13 * -s)], INK, 0)
    c.shape([(-1.3, -.42), (1.3, -.42), (1.05, -.98), (-1.05, -.98)], "#2a1046", .045); c.teeth(-1.2, 1.2, -.43, .22, 7, WHITE, 1, True, .05); c.shape(soft([(-.30, -.72), (.30, -.72), (.42, -1.05), (.34, -1.22), (-.18, -1.22), (-.28, -1.0)], 3), PINK, .04)
    for s in (-1, 1):                                                                         # loose tape
        q = [(s * 2.16, .55), (s * 2.5, .85), (s * 2.78, .45), (s * 2.42, .10), (s * 2.68, -.35), (s * 2.35, -.70), (s * 2.72, -1.0)]; p = ink.smooth(q, 5, False); c.stroke(p, .20); c.stroke(p, .11, "#8a4a34", c.z + c.STEP)


def s_cat(c, bg, rays, eye, cap):
    """A cat that swallowed the piano."""
    paper(c, 6.06, 2.6, rays); c.shape([(-2.75, -1.10), (-2.85, .45), (-2.70, 1.14), (-1.85, .72), (1.85, .72), (2.70, 1.14), (2.85, .45), (2.75, -1.10)], bg, .06)
    for s in (-1, 1):
        c.shape([(s * 2.66, .55), (s * 2.60, .95), (s * 2.10, .68)], PINK, .03); c.speaker(s * 1.62, .22, .60, INK, eye, eye, cap, 20, .07, 0); z = c.z; c.flat(oval(s * 1.62, .22, .10, .40, n=12), INK, z + .10); c.flat(oval(s * 1.62 + .12, .42, .07, n=7), WHITE, z + .11); c.lid(s * 1.62, .22, .60, bg, .55, -s * 14, z=z + .08)
        for k in range(3):
            y = -.12 - .16 * k; c.stroke([(s * .52, y - .02), (s * 1.1, y - .10 - .05 * k)], [.05, .015], INK)
    c.shape([(-.20, .16), (.20, .16), (0, -.06)], PINK, .04); c.shape(soft([(-2.30, -.42), (-1.2, -.38), (0, -.22), (1.2, -.38), (2.30, -.42), (2.1, -1.05), (0, -1.14), (-2.1, -1.05)], 3), "#2a1046", .05); n = 14; w = 3.9 / n
    for k in range(n):
        x = -1.95 + w * (k + .5); c.block([(x - w * .44, -1.0), (x + w * .44, -1.0), (x + w * .44, -.50), (x - w * .44, -.50)], .03, GOLD if k == 9 else WHITE, line=0) if k % 7 == 9 else c.flat([(x - w * .44, -1.0), (x + w * .44, -1.0), (x + w * .44, -.50), (x - w * .44, -.50)], GOLD if k == 9 else WHITE, c.z + .012)
    for k in range(n - 1):
        if k % 7 not in (2, 6):
            x = -1.95 + w * (k + 1); c.block([(x - w * .24, -.79), (x + w * .24, -.79), (x + w * .24, -.50), (x - w * .24, -.50)], .08, INK, line=0)


def s_dog(c, bg, rays, eye, cap):
    """The long dog, what is left of it."""
    paper(c, 6.06, 2.6, bg); c.shape([(-2.92, -.95), (-1.4, -.87), (0, -.90), (1.4, -.86), (2.92, -.95), (2.92, -1.19), (-2.92, -1.19)], rays, .05); c.disc(1.0, .62, .42, cap, .05); c.disc(1.18, .70, .33, bg, 0)
    for k in range(9):                                                                        # the back
        x = -.95 + k * .38; y = .18 + .10 * math.sin(k * .8); c.shape([(x - .15, y - .11), (x + .15, y - .13), (x + .17, y + .13), (x - .13, y + .15)], CREAM, .045)
        if 0 < k < 7:
            q = ink.smooth([(x, y - .12), (x - .16, y - .42), (x + .05, y - .70)], 4, False); c.stroke(q, [.15, .13] + [.12] * (len(q) - 3) + [.08], INK); c.stroke(q, .075, CREAM, c.z + c.STEP)
    for x0, x1 in ((-.75, -.95), (-.45, -.30), (1.95, 1.80), (2.2, 2.42)):
        c.bone((x0, -.05), (x1, -.82), .11, CREAM); c.shape([(x1 - .20, -.93), (x1 + .10, -.93), (x1 + .10, -.80), (x1 - .12, -.80)], CREAM, .04)
    for k, (x, y) in enumerate(((2.30, .34), (2.46, .56), (2.54, .80), (2.52, 1.02))):
        c.disc(x, y, .10 - .012 * k, CREAM, .04)
    c.shape(soft([(-1.10, .95), (-1.55, 1.12), (-1.95, .98), (-2.15, .58), (-2.82, .34), (-2.88, .06), (-2.55, -.08), (-1.75, -.08), (-1.25, .10), (-1.0, .50)], 3), CREAM, .06); c.shape([(-2.70, -.12), (-1.55, -.12), (-1.45, -.34), (-2.55, -.40)], CREAM, .05); c.teeth(-2.72, -1.62, -.02, .13, 7, WHITE, 1, True, .03)
    c.shape(soft([(-1.32, 1.02), (-1.02, 1.10), (-.80, .75), (-.86, .22), (-1.10, .12), (-1.24, .50)], 3), rays, .05); c.speaker(-1.72, .55, .27, INK, eye, INK, CREAM, 14, .05, 0); c.disc(-2.80, .24, .11, INK, 0)
    c.rect(-1.02, .02, .15, .52, PINK, .04); c.star(-1.0, -.38, .17, GOLD, line=.035); c.bone((.55, 1.0), (1.55, .98), .13, CREAM)


def s_choir(c, bg, rays, eye, cap):
    """Five who sing, one who sleeps."""
    paper(c, 6.06, 2.6, bg); burst(c, 0, -1.25, 13, .2, rays, 6.06, 2.6, .5); pal = [CREAM, MINT, GOLD, PINK, CREAM]
    for k, x in enumerate((-2.32, -1.18, 0.0, 1.18, 2.32)):
        h = (.18, .52, .74, .44, .12)[k]; w = .52; col = pal[k]; y = h - .35
        c.shape([(x - w, -1.16)] + soft([(x - w, -1.16), (x - w * 1.02, y), (x - w * .72, y + .56), (x, y + .78), (x + w * .72, y + .56), (x + w * 1.02, y), (x + w, -1.16)], 3)[1:-2], col, .055)
        if k == 4:
            [c.stroke(ink.smooth([(x + s * .24 - .13, y + .28), (x + s * .24, y + .20), (x + s * .24 + .13, y + .28)], 4, False), .055) for s in (-1, 1)]; c.disc(x, y - .12, .10, INK, 0); c.disc(x + .30, y + .62, .10, SKY, .03)
        else:
            for s in (-1, 1):
                c.disc(x + s * .20, y + .30, .12, WHITE, .035); c.disc(x + s * .20 + .03, y + .32, .055, INK, 0)
            c.speaker(x, y - .18, .31 if k != 2 else .37, INK, "#7a1840", PINK, "#a82255", 14, .07, 0, cap2="#ffb0c8")
        c.rect(x, -.92, .74, .13, INK, 0)
    for x, y, s in ((-1.75, .92, .24), (.60, 1.00, .20), (1.80, .86, .24)):
        c.star(x, y, s, GOLD, line=.04)


def s_eyes(c, bg, rays, eye, cap):
    """Do not turn it up."""
    paper(c, 6.06, 2.6, bg); dots(c, -2.75, 2.75, .35, 1.1, .36, rays, lambda x, y: (y + .1) / 1.4)
    rows = [(-2.30, .45, .60, 0), (-1.02, .20, .78, 1), (.62, .42, .66, 2), (1.95, .16, .82, 0), (-2.35, -.68, .40, 2), (-.05, -.66, .42, 0), (.98, -.74, .36, 1), (2.72, .96, .22, 2), (-.30, .98, .22, 1), (2.72, -.86, .28, 1)]
    for k, (x, y, r, j) in enumerate(rows):
        look = ((0, -.6), (.6, .2), (-.6, -.2), (.3, .6))[k % 4]; col = (eye, cap, MINT)[j]
        if r > .5:
            c.speaker(x, y, r, CREAM, col, INK, WHITE, 18, .08, 0, look=look); c.lid(x, y, r, bg, (.35, .55, .10, .62)[k % 4], (12, -10, 6, 0)[k % 4], z=c.z + .10, lashes=(0, 5, 0, 4)[k % 4])
        else:
            c.disc(x, y, r, CREAM, .05); c.disc(x + look[0] * r * .3, y + look[1] * r * .3, r * .58, col, .025); c.disc(x + look[0] * r * .4, y + look[1] * r * .4, r * .28, INK, 0); c.disc(x + look[0] * r * .4 + .1 * r, y + look[1] * r * .4 + .16 * r, r * .09, WHITE, 0)
    c.shape(soft([(-1.5, -1.0), (-.9, -.92), (-.45, -1.08), (-.9, -1.17)], 3), PINK, .04)


def s_denture(c, bg, rays, eye, cap):
    """Somebody's teeth, wall to wall, and the tongue is a checkerboard."""
    paper(c, 6.06, 2.6, bg); burst(c, 0, 0, 16, 1.0, rays, 6.06, 2.6); lip = [(-2.85, .32), (-1.7, 1.02), (-.55, 1.14), (0, .98), (.55, 1.14), (1.7, 1.02), (2.85, .32), (2.0, -.88), (.8, -1.18), (-.8, -1.18), (-2.0, -.88)]; c.shape(soft(lip, 4), eye, .07); c.shape(soft([(-2.45, .30), (-1.5, .72), (0, .76), (1.5, .72), (2.45, .30), (1.75, -.60), (.7, -.88), (-.7, -.88), (-1.75, -.60)], 3), "#2a1046", .05)
    c.shape(soft([(-.95, -.80), (-.85, -.28), (0, -.08), (.85, -.28), (.95, -.80), (0, -.90)], 3), CORAL, .04)
    for i in range(4):
        for j in range(2):
            if (i + j) % 2:
                x, y = -.60 + .30 * i, -.72 + .26 * j; c.flat([(x, y), (x + .30, y), (x + .30, y + .26), (x, y + .26)], PLUM, c.z)
    for k in range(10):
        x = -1.98 + .44 * k; t = .70 - .30 * abs(x / 2.2) ** 2.4; h = (.50 if abs(x) < 1.2 else .42) * (1.35 if k in (2, 7) else 1.0); q = [(x - .19, t), (x + .19, t), (x + .16, t - h * .8), (x, t - h * (1.1 if k in (2, 7) else 1.0)), (x - .16, t - h * .8)]
        if k != 4:
            c.block(q, .07, GOLD if k == 7 else WHITE, line=.02)
    for k in range(8):
        x = -1.54 + .44 * k; b = -.80 + .34 * abs(x / 1.8) ** 2.4; c.block([(x - .18, b), (x + .18, b), (x + .15, b + .30), (x, b + .37), (x - .15, b + .30)], .06, WHITE, line=.02)
    for s in (-1, 1):
        c.speaker(s * 2.52, .86 if s < 0 else .86, .30, cap, CREAM, INK, WHITE, 12, .06, 0); c.speaker(s * 2.56, -.86, .30, cap, CREAM, INK, WHITE, 12, .06, 0)


# ================================================================================================= ends
def e_cone(c, bg, rays, eye, cap):
    paper(c, 2.44, 2.6, bg); burst(c, 0, .1, 12, .9, rays, 2.44, 2.6); c.speaker(0, .12, .96, eye, CREAM, cap, "#ffe9b0", 24, .13, 8, look=(.3, -.4)); z = c.z; c.flat(oval(.10, .02, .17, n=12), INK, z + .20); c.flat(oval(.18, .12, .055, n=7), WHITE, z + .21); c.lid(0, .12, .96, bg, .38, -9, z=z + .14, lashes=5)


def e_mouth(c, bg, rays, eye, cap):
    paper(c, 2.44, 2.6, bg); [(c.speaker(s * .58, .76, .38, CREAM, eye, INK, WHITE, 16, .07, 0, look=(-s * .5, -.9)), c.shape([(s * .20, 1.02), (s * 1.02, 1.20), (s * 1.02, 1.06), (s * .26, .86)], INK, 0)) for s in (-1, 1)]
    c.shape(soft([(-.95, -.05), (-.5, .24), (0, .30), (.5, .24), (.95, -.05), (.80, -.86), (0, -1.14), (-.80, -.86)], 3), PINK, .06); c.shape(soft([(-.74, -.08), (0, .12), (.74, -.08), (.60, -.76), (0, -.96), (-.60, -.76)], 3), "#2a1046", .04); c.shape(soft([(-.38, -.85), (-.34, -.45), (0, -.36), (.34, -.45), (.38, -.85), (0, -.93)], 3), CORAL, .03); c.stroke([(0, -.85), (0, -.50)], .035, INK); c.teeth(-.62, .62, .02, .28, 5, WHITE, 1, True, .06, odd=((3,), GOLD), bend=-.06)


def e_bat(c, bg, rays, eye, cap):
    paper(c, 2.44, 2.6, bg); c.disc(.15, .28, .82, cap, .05); w = [(0, .30), (.30, .62), (.62, .95), (1.08, .92), (1.06, .35), (1.02, -.12), (.80, .06), (.62, -.24), (.42, -.02), (.26, -.42)]
    c.shape(w + [(-x, y) for x, y in w[::-1][:-1]] + [(-0.0, .30)][:0], PLUM, .06); c.shape(soft([(-.42, .20), (-.30, .62), (0, .70), (.30, .62), (.42, .20), (.34, -.55), (0, -.78), (-.34, -.55)], 3), PLUM, .06)
    for s in (-1, 1):
        c.shape([(s * .10, .60), (s * .38, 1.10), (s * .42, .48)], PLUM, .05); c.speaker(s * .20, .30, .22, eye, CREAM, INK, WHITE, 13, .05, 0, look=(0, -.6)); c.stroke([(s * .16, -.80), (s * .20, -1.0)], .06)
    c.shape([(-.24, -.02), (.24, -.02), (.16, -.24), (-.16, -.24)], INK, 0); c.teeth(-.20, .20, -.03, .17, 2, WHITE, 1, True, .03); c.shape(soft([(-.8, -1.18), (-.5, -.95), (.4, -1.0), (.9, -1.18)], 3), rays, .04)


def e_skull(c, bg, rays, eye, cap):
    paper(c, 2.44, 2.6, bg); burst(c, 0, 0, 12, .9, rays, 2.44, 2.6, .5); c.shape([(-.34, .55), (-.62, 1.08), (-.32, .92), (-.22, 1.22), (0, .98), (.22, 1.22), (.32, .92), (.62, 1.08), (.34, .55)], cap, .05); c.shape(soft([(-.82, .22), (-.62, .66), (0, .80), (.62, .66), (.82, .22), (.62, -.30), (.46, -.42), (.42, -.92), (0, -1.02), (-.42, -.92), (-.46, -.42), (-.62, -.30)], 3), CREAM, .06)
    for s in (-1, 1):
        c.speaker(s * .35, .12, .29, INK, eye, INK, WHITE, 15, .06, 0, look=(0, .4)); c.shape([(s * .92, .30), (s * 1.10, .30), (s * 1.10, -.25), (s * .92, -.25)], cap, .045)
    c.shape([(0, -.10), (.13, -.36), (-.13, -.36)], INK, 0)
    for k in range(4):
        c.block([(-.36 + .18 * k + .02, -.88), (-.36 + .18 * (k + 1) - .02, -.88), (-.36 + .18 * (k + 1) - .02, -.58), (-.36 + .18 * k + .02, -.58)], .03, GOLD if k == 2 else WHITE, line=.015)


def e_robot(c, bg, rays, eye, cap):
    paper(c, 2.44, 2.6, bg); dots(c, -1.0, 1.0, -1.1, 1.1, .24, rays, lambda x, y: -.1 - y * .8); c.shape([(-.88, -.86), (.88, -.86), (.94, -.70), (.94, .62), (.80, .80), (-.80, .80), (-.94, .62), (-.94, -.70)], eye, .06); c.stroke([(0, .82), (0, 1.04)], .07); c.disc(0, 1.08, .10, PINK, .035)
    for s in (-1, 1):
        c.speaker(s * .42, .30, .34, CREAM, cap, INK, WHITE, 16, .07, 4, look=(s * .4, 0)); c.rect(s * 1.06, .1, .14, .46, cap, .04)
    c.shape([(-.66, -.22), (.66, -.22), (.66, -.68), (-.66, -.68)], "#2a1046", .045)
    for k, n in enumerate((1, 3, 2, 3, 2, 1)):
        for j in range(n):
            x, y = -.50 + .20 * k, -.58 + .13 * j; c.block([(x - .075, y - .045), (x + .075, y - .045), (x + .075, y + .045), (x - .075, y + .045)], .03, (MINT, GOLD, PINK)[j], line=0)


def e_spider(c, bg, rays, eye, cap):
    paper(c, 2.44, 2.6, bg)
    for r in (.55, .95, 1.35):
        a = np.radians(np.arange(180, 361, 22.5)); c.stroke([(r * math.cos(t) * .85, 1.24 + r * math.sin(t)) for t in a], .022, rays)
    for t in np.radians(np.arange(180, 361, 22.5)):
        c.stroke([(0, 1.24), (1.45 * math.cos(t) * .8, 1.24 + 1.45 * math.sin(t))], .022, rays)
    c.stroke([(0, 1.22), (0, .2)], .05); c.z += c.STEP
    for s in (-1, 1):
        for k, (a, b, d, e) in enumerate(((.55, .50, .98, -.05), (.72, .18, 1.08, -.45), (.72, -.25, 1.02, -.85), (.50, -.55, .72, -1.12))):
            c.stroke([(s * .25, -.12 - .08 * k), (s * a, b), (s * d, e)], [.13, .11, .04], INK)
    c.z += c.STEP; c.disc(0, -.20, .56, cap, .06); c.shape([(-.17, -.02), (.17, -.02), (0, -.20)], PINK, .03); c.shape([(-.17, -.40), (.17, -.40), (0, -.22)], PINK, .03); c.disc(0, -.72, .34, cap, .05)
    for x, y, r in ((-.16, -.70, .14), (.16, -.70, .14), (-.36, -.42, .07), (.36, -.42, .07)):
        c.disc(x, y, r, CREAM, .03); c.disc(x, y - .02, r * .48, INK, 0)
    c.teeth(-.16, .16, -.86, .14, 2, WHITE, 1, True, .02)


def e_ghost(c, bg, rays, eye, cap):
    paper(c, 2.44, 2.6, bg); burst(c, 0, .1, 12, .9, rays, 2.44, 2.6); c.shape(soft([(-.66, -1.05), (-.72, .25), (-.48, .78), (0, .95), (.48, .78), (.72, .25), (.66, -1.05), (.42, -.84), (.22, -1.08), (0, -.86), (-.22, -1.08), (-.42, -.84)], 3), CREAM, .06); q = ink.smooth([(-.80, .30), (-.62, .90), (0, 1.12), (.62, .90), (.80, .30)], 5, False); c.stroke(q, .20); c.stroke(q, .11, cap, c.z + c.STEP); c.z += c.STEP * 2
    for s in (-1, 1):
        c.speaker(s * .82, .18, .30, cap, eye, INK, CREAM, 14, .10, 0); c.disc(s * .25, .30, .13, INK, 0, ry=.19); c.disc(s * .25 + .04, .38, .04, WHITE, 0); c.disc(s * .44, -.02, .10, PINK, 0, ry=.06)
    c.disc(0, -.18, .19, INK, 0, ry=.25); c.shape(soft([(-.11, -.30), (0, -.22), (.11, -.30), (0, -.40)], 3), PINK, 0)


def belly(c, bg, tooth):
    """The underside of a hanging crate: it is hungry."""
    paper(c, 6.06, 2.44, bg); c.shape([(-2.35, -.80), (2.35, -.80), (2.62, -.55), (2.62, .55), (2.35, .80), (-2.35, .80), (-2.62, .55), (-2.62, -.55)], "#2a1046", .07); c.shape(soft([(-1.2, -.30), (0, -.42), (1.3, -.26), (1.55, 0), (1.3, .26), (0, .42), (-1.2, .30)], 3), PINK, .05); c.stroke([(-1.0, 0), (1.2, 0)], .05); c.teeth(-2.25, 2.25, .78, .34, 9, tooth, 1, True, .10); c.teeth(-2.25, 2.25, -.78, .34, 9, tooth, -1, True, .10)


SIDES, ENDS = [s_grin, s_cyclops, s_cassette, s_cat, s_dog, s_choir, s_eyes, s_denture], [e_cone, e_mouth, e_bat, e_skull, e_robot, e_spider, e_ghost]
# body colors: sheet, its second tone, the eye, the accent
SKINS = {"gold": (GOLD, "#ffd76a", PINK, TEAL), "mint": (MINT, "#c4f8e4", VIOLET, CORAL), "pink": ("#ff5c98", "#ff8ab6", GOLD, SKY), "sky": (SKY, "#93e6f6", CORAL, GOLD), "violet": ("#a56cf5", "#c39bff", GOLD, MINT), "coral": (CORAL, "#ff9a78", TEAL, GOLD), "cream": (CREAM, "#ffe0a8", CORAL, SKY)}

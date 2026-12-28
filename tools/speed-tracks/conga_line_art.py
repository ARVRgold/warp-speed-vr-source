"""Painted pictures for CONGA LINE, all drawn here: parties in windows (two poses each, so that they dance), taxis, washers, the express, the moon, the city at night.
House rules: ink outline, few flat colors, halftone. No words, no numbers, no logos. KING CONGA wears his own skin from the campaign (kong_skin)."""
import hashlib
import inspect
import math
import multiprocessing
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

from star_jar_art import Sheet, _col, _lay, _screen, _steps, arc, bleed, spiky  # noqa: F401
from mapforge import noise as nz, texgen as tg

INK, CREAM, MAGENTA, ROSE, VIOLET, PLUM, NIGHT, ORANGE, TOMATO, YELLOW, MINT, CYAN, TEAL, BLUE, LILAC = (
    "#17101f", "#fff0cf", "#ff2e8a", "#ff8ab8", "#7a3be0", "#4a1a6e", "#1d1454", "#ff8a2a", "#f5402e", "#ffd23a", "#62efc0", "#22e6ff", "#149a9a", "#2f5be8", "#b9a0ff")
PM, SIZE = 100.0, 2048
TWO = 2 * math.pi
KONG = "/home/you/ashfall/speed/Assets/StreamingAssets/PlayableR23/Pit/Foes/kingconga"


def rev(fn):
    """Changes when a picture's code changes, so the texture cache cannot serve an old one."""
    src = open(__file__).read(); mark = "# what the city " + "is made of"
    return hashlib.sha1((src.split(mark)[0] if fn is pictures else inspect.getsource(fn)).encode()).hexdigest()[:10]


# ------------------------------------------------------------------------------------------------ people
# joints in parts of the height, x to the right, y up from the floor: hip, shoulder, head, left elbow, left hand, right elbow, right hand, left knee, left foot, right knee, right foot
POSES = [
    [(0.00, .47), (0.02, .78), (0.04, .93), (-.17, .86), (-.13, 1.06), (.20, .88), (.17, 1.08), (-.10, .25), (-.13, 0), (.13, .26), (.12, 0)],
    [(0.05, .45), (-.04, .76), (-.07, .91), (-.22, .72), (-.33, .90), (.14, .66), (.27, .55), (-.05, .24), (-.16, 0), (.18, .25), (.13, 0)],
    [(-.04, .44), (0.03, .75), (0.08, .90), (-.14, .64), (-.24, .50), (.21, .80), (.33, .97), (-.17, .24), (-.12, 0), (.08, .23), (.17, 0)],
    [(0.00, .50), (0.00, .80), (0.00, .95), (-.19, .80), (-.30, .66), (.19, .80), (.30, .66), (-.07, .26), (-.05, 0), (.20, .36), (.12, .16)],
    [(0.00, .50), (0.00, .80), (0.00, .95), (-.18, .92), (-.08, 1.10), (.18, .92), (.08, 1.10), (-.20, .36), (-.12, .16), (.07, .26), (.05, 0)],
    [(0.06, .46), (-.02, .77), (-.05, .92), (-.16, .60), (-.02, .52), (.15, .92), (.26, 1.10), (-.02, .24), (-.12, 0), (.20, .24), (.17, 0)],
    [(-.06, .46), (0.02, .77), (0.05, .92), (-.15, .92), (-.26, 1.10), (.16, .60), (.02, .52), (-.20, .24), (-.17, 0), (.02, .24), (.12, 0)],
    [(0.00, .40), (-.02, .68), (-.05, .83), (-.20, .62), (-.32, .76), (.17, .60), (.31, .74), (-.17, .24), (-.20, 0), (.17, .24), (.20, 0)]]


def dancer(s, x, y, h, p, shirt, skin=PLUM, legs=PLUM, hair=0, haircol=INK, flip=False, ink=0.0):
    """One dancer standing on (x, y). ink > 0: with an outline that thick (in heights)."""
    sg = -1 if flip else 1; q = [(x + sg * a * h, y - b * h) for a, b in POSES[p % len(POSES)]]; hip, sh, hd, le, lh, re, rh, lk, lf, rk, rf = q; w = 0.040 * h; r = 0.085 * h; mid = lambda a, b, k: (a[0] * (1 - k) + b[0] * k, a[1] * (1 - k) + b[1] * k)  # noqa: E731
    ls, rs, lt, rt = (sh[0] - 0.085 * h * sg, sh[1]), (sh[0] + 0.085 * h * sg, sh[1]), (hip[0] - 0.045 * h * sg, hip[1]), (hip[0] + 0.045 * h * sg, hip[1])
    for e in ((ink * h, 0.0) if ink else (0.0,)):
        c = lambda col: INK if e else col  # noqa: E731,B023
        for t_, k, f in ((lt, lk, lf), (rt, rk, rf)):
            s.line([t_, k], c(legs), w * 1.15 + e, w * 0.9 + e); s.line([k, f], c(legs), w * 0.9 + e, w * 0.7 + e); s.line([f, (f[0] + sg * 0.05 * h * (1 if f[0] * sg > hip[0] * sg else -1), f[1] - 0.005 * h)], c(shirt), w * 0.75 + e)
        s.poly([(ls[0], ls[1] - e), (rs[0], rs[1] - e), (rt[0] + sg * (0.035 * h + e), rt[1] + e), (lt[0] - sg * (0.035 * h + e), lt[1] + e)], c(shirt)); s.line([ls, rs], c(shirt), w * 0.95 + e); s.line([lt, rt], c(shirt if hair % 2 else legs), w * 1.15 + e)
        for a, b, d in ((ls, le, lh), (rs, re, rh)):
            s.line([a, b], c(shirt), w * 0.80 + e, w * 0.65 + e); s.line([b, d], c(skin), w * 0.62 + e, w * 0.52 + e); s.oval(d[0], d[1], w * 0.95 + e, w * 0.95 + e, c(skin))
        s.line([sh, hd], c(skin), w * 0.8 + e); s.oval(hd[0], hd[1], r + e, r * 1.12 + e, c(skin))
    X, Y = hd
    if hair == 0:                                                            # a mane like a ball
        s.oval(X, Y - r * 0.6, r * 1.55, r * 1.25, haircol)
    elif hair == 1:                                                          # spikes
        [s.poly([(X + r * 0.95 * math.cos(a - 0.3), Y + r * 0.95 * math.sin(a - 0.3)), (X + r * 0.95 * math.cos(a + 0.3), Y + r * 0.95 * math.sin(a + 0.3)), (X + r * 2.1 * math.cos(a), Y + r * 2.1 * math.sin(a))], haircol) for a in np.radians([-150, -120, -90, -60, -30])]
    elif hair == 2:                                                          # a drum for a hat
        s.poly([(X - r * 0.85, Y - r * 0.6), (X + r * 0.85, Y - r * 0.6), (X + r * 1.0, Y - r * 2.3), (X - r * 1.0, Y - r * 2.3)], haircol); s.line([(X - r * 1.0, Y - r * 2.2), (X + r * 1.0, Y - r * 2.2)], CREAM, r * 0.16)
    elif hair == 3:                                                          # a pony tail that flies
        s.oval(X, Y - r * 0.45, r * 1.12, r * 0.85, haircol); s.line([(X - sg * r * 0.8, Y - r * 0.6), (X - sg * r * 1.9, Y - r * 1.1), (X - sg * r * 2.5, Y - r * 0.2)], haircol, r * 0.42, r * 0.12)
    else:                                                                    # a wide hat
        s.oval(X, Y - r * 0.55, r * 2.0, r * 0.34, haircol); s.oval(X, Y - r * 0.95, r * 0.95, r * 0.75, haircol)


def maraca(s, x, y, r, col, turn):
    c, n = math.cos(turn), math.sin(turn); s.line([(x, y), (x + c * r * 2.2, y + n * r * 2.2)], INK, r * 0.34); s.oval(x + c * r * 2.7, y + n * r * 2.7, r, r * 1.2, col, INK, r * 0.3, turn=turn)


# what goes on behind each window: (glow, second glow, curtain, [(x, height, poses A and B, shirt, hair, hair color)], thing)
PARTY = [(YELLOW, "#ffe98a", MAGENTA, [(0.33, .74, 0, 7, MAGENTA, 0, INK), (0.70, .66, 2, 1, TEAL, 1, INK)], None),
         (ORANGE, "#ffb04a", VIOLET, [(0.50, .86, 5, 6, CREAM, 4, INK)], "maracas"),
         (MINT, "#b4ffe4", TOMATO, [(0.28, .70, 3, 4, VIOLET, 3, INK), (0.70, .78, 4, 3, ORANGE, 2, TOMATO)], None),
         ("#ff6aa8", "#ffa6cc", YELLOW, [(0.22, .60, 1, 2, YELLOW, 1, INK), (0.52, .72, 6, 5, CYAN, 0, INK), (0.82, .58, 2, 1, YELLOW, 3, INK)], None),
         (YELLOW, "#fff0a0", TEAL, [(0.60, .80, 7, 0, TOMATO, 0, ORANGE)], "cat"),
         ("#5adcff", "#a8f0ff", MAGENTA, [(0.36, .78, 6, 5, ORANGE, 2, MAGENTA), (0.76, .62, 0, 7, VIOLET, 4, INK)], None),
         (ORANGE, "#ffc25a", BLUE, [(0.50, .0, 0, 0, INK, 0, INK)], "drummer"),
         ("#c79bff", "#e2ccff", ORANGE, [(0.30, .74, 4, 3, MAGENTA, 1, TOMATO), (0.72, .74, 3, 4, MAGENTA, 1, TOMATO)], None)]


def win(w, h, k):
    """A party window; k = kind * 2 + pose."""
    s = Sheet(w, h, ss=3); H = h / w; g1, g2, cur, folk, thing = PARTY[k // 2]; b = k % 2
    s.box(0.0, 0.0, 1.0, H, 0.03, INK); x0, x1, y0, y1 = 0.075, 0.925, 0.075, H - 0.125; s.poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], g1); c = (0.5, y0 - 0.10)
    for j in range(5):                                                       # rays of the lamp, they swing with the pose
        a0 = math.radians(18 + 36 * j + (10 if b else -8)); a1 = a0 + math.radians(16); L_ = 2.4; p = [c, (c[0] + L_ * math.cos(a0), c[1] + L_ * math.sin(a0)), (c[0] + L_ * math.cos(a1), c[1] + L_ * math.sin(a1))]; s.poly(p, g2)
    s.box(x0, y1 - 0.10, x1 - x0, 0.10, 0.0, PLUM); s.oval(0.5, y0 + 0.085, 0.060, 0.060, CREAM, INK, 0.018); s.line([(0.5, y0), (0.5, y0 + 0.02)], INK, 0.008)
    if thing == "drummer":                                                   # somebody small behind three big congas
        dancer(s, 0.5, y1 - 0.03, 0.76 * H, 6 if b else 5, TOMATO, PLUM, PLUM, 1, INK)
        for x, c_ in ((0.20, MAGENTA), (0.50, CYAN), (0.80, VIOLET)):
            s.poly([(x - 0.13, y1 - 0.42), (x + 0.13, y1 - 0.42), (x + 0.10, y1), (x - 0.10, y1)], c_, INK, 0.030); s.oval(x, y1 - 0.42, 0.13, 0.040, CREAM, INK, 0.026); s.line([(x - 0.115, y1 - 0.14), (x + 0.115, y1 - 0.14)], INK, 0.010)
    else:
        for x, hh, pa, pb, shirt, hair, hc in folk:
            dancer(s, x, y1 - 0.02, hh * 0.86 * H, pb if b else pa, shirt, PLUM, PLUM, hair, hc, flip=False)
    if thing == "maracas":
        maraca(s, 0.20 if b else 0.80, H * 0.34, 0.052, TOMATO, -1.9 if b else -1.2); maraca(s, 0.80 if b else 0.24, H * 0.52, 0.052, MINT, -0.7 if b else -2.4)
    if thing == "cat":
        x = 0.24; y = y1; s.oval(x, y - 0.13, 0.095, 0.135, INK); s.oval(x + (0.02 if b else -0.02), y - 0.31, 0.090, 0.080, INK); [s.poly([(x + sg * 0.085 + (0.02 if b else -0.02), y - 0.33), (x + sg * 0.075 + (0.02 if b else -0.02), y - 0.44), (x + sg * 0.02, y - 0.375)], INK) for sg in (-1, 1)]; [s.oval(x + sg * 0.036 + (0.02 if b else -0.02), y - 0.315, 0.017, 0.021, YELLOW) for sg in (-1, 1)]; s.line(arc(x - 0.02, y - 0.05, 0.16, 0.10, 90, 210) if b else arc(x - 0.02, y - 0.10, 0.17, 0.14, 100, 250), INK, 0.020)
    for sg in (-1, 1):                                                       # curtains
        X = x0 if sg < 0 else x1; s.poly([(X, y0), (X - sg * 0.17, y0), (X - sg * (0.11 if b else 0.13), H * 0.36), (X - sg * 0.055, H * 0.55), (X, H * 0.60)], cur, INK, 0.020); s.line([(X - sg * 0.06, y0 + 0.01), (X - sg * 0.045, H * 0.46)], INK, 0.006)
    [s.poly(P, INK) for P in ([(-.1, -.1), (1.1, -.1), (1.1, y0), (-.1, y0)], [(-.1, y1), (1.1, y1), (1.1, H + .1), (-.1, H + .1)], [(-.1, 0), (x0, 0), (x0, H), (-.1, H)], [(x1, 0), (1.1, 0), (1.1, H), (x1, H)])]
    s.box(0.0, H - 0.105, 1.0, 0.105, 0.02, CREAM, INK, 0.026); s.line([(x0 - 0.02, y0 - 0.02), (x1 + 0.02, y0 - 0.02), (x1 + 0.02, y1), (x0 - 0.02, y1), (x0 - 0.02, y0 - 0.02)], CREAM, 0.012); return s.done()


def dark(w, h, k):
    """The windows between the parties: shut, a plant, a blue glow, somebody asleep."""
    s = Sheet(w, h, ss=3); H = h / w; s.box(0, 0, 1, H, 0.03, INK); x0, x1, y0, y1 = 0.085, 0.915, 0.085, H - 0.14; base = ("#2c2a86", "#3a2f9a", "#2a5fae", "#38207a")[k]; s.poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], base)
    if k == 0:
        s.poly([(x0, y0 + 0.45), (x0 + 0.42, y0), (x0 + 0.60, y0), (x0, y0 + 0.66)], "#5450c8"); s.poly([(x1 - 0.32, y1), (x1, y1 - 0.36), (x1, y1 - 0.20), (x1 - 0.18, y1)], "#5450c8")
    elif k == 1:
        s.poly([(0.38, y1), (0.62, y1), (0.67, y1 - 0.20), (0.33, y1 - 0.20)], TOMATO, INK, 0.02); [s.line([(0.5, y1 - 0.20), (0.5 + 0.20 * math.cos(a), y1 - 0.42 + 0.10 * math.sin(a)), (0.5 + 0.34 * math.cos(a), y1 - 0.42 - 0.24 * abs(math.sin(a)))], "#2fbf8a", 0.040, 0.012) for a in np.radians([-170, -135, -100, -70, -40, -10])]
    elif k == 2:
        s.oval(0.5, y1 - 0.10, 0.42, 0.40, "#5ad0ff"); s.box(0.30, y1 - 0.42, 0.40, 0.32, 0.03, INK); s.box(0.335, y1 - 0.385, 0.33, 0.25, 0.02, "#c8f6ff"); s.oval(0.5, y1 - 0.02, 0.16, 0.18, PLUM)
    else:
        [s.line([(x0, y0 + 0.08 + 0.105 * j), (x1, y0 + 0.08 + 0.105 * j)], "#7a5fd0" if j % 2 else "#6248b8", 0.036) for j in range(int((y1 - y0) / 0.105))]
    s.line([(0.5, y0), (0.5, y1)], INK, 0.016); s.line([(x0, H * 0.47), (x1, H * 0.47)], INK, 0.016); s.box(0.0, H - 0.115, 1.0, 0.115, 0.02, LILAC, INK, 0.026); return s.done()


HATS = (MAGENTA, YELLOW, MINT, TOMATO, CYAN, CREAM)
SKINS = (LILAC, "#7af0c8", "#ff8ac0", "#ffe05a", "#7ac8ff", "#ff8a70")          # everybody in town is made of candy
HAIR = (VIOLET, MAGENTA, TEAL, BLUE, TOMATO, ORANGE)


def guest(s, x, y, r, i, b, g):
    """Somebody in the crowd: a round head, a hat or a hairdo, arms that change with the beat, a small mouth that sings."""
    skin, hat, coat = SKINS[(i + i // 6) % 6], HATS[(i * 5 + 1) % 6], (VIOLET, TOMATO, TEAL, ORANGE, BLUE, MAGENTA)[(i * 5 + i // 6 + 3) % 6]; ink = r * 0.12; dx = (0.16 if b else -0.16) * r * (1 if i % 2 else -1); x = x + dx
    s.poly([(x - r * 1.45, y + r * 4.4), (x - r * 1.15, y + r * 1.2), (x - r * 0.4, y + r * 0.8), (x + r * 0.4, y + r * 0.8), (x + r * 1.15, y + r * 1.2), (x + r * 1.45, y + r * 4.4)], coat, INK, ink * 1.8)
    for sg in (-1, 1):
        up = (b == 0) == ((sg > 0) == (i % 2 == 0)); el = (x + sg * r * 1.75, y + r * (0.9 if up else 1.9)); hd = (x + sg * r * (1.65 if up else 2.1), y - r * (0.9 if up else -0.6)); S = (x + sg * r * 0.95, y + r * 1.5)
        for w, c, c2 in ((0.42, INK, INK), (0.27, coat, skin)):
            s.line([S, el], c, r * w); s.line([el, hd], c2, r * w * 0.9)
        s.oval(hd[0], hd[1], r * 0.36, r * 0.36, skin, INK, ink * 1.1)
        if up and i % 3 == 0:
            maraca(s, hd[0], hd[1] - r * 0.2, r * 0.42, HATS[(i + 2) % 6], -1.4)
    s.oval(x, y, r, r * 1.05, skin, INK, ink * 2); k = i % 6
    if k == 0:
        s.oval(x, y - r * 0.80, r * 1.75, r * 0.30, hat, INK, ink * 1.4); s.poly(np.concatenate([arc(x, y - r * 0.85, r * 0.85, r * 0.9, 180, 360, 20)]), hat, INK, ink * 1.4)
    elif k == 1:
        [s.oval(x + r * 1.0 * math.cos(a), y - r * 0.15 + r * 0.95 * math.sin(a), r * q, r * q, c_) for q, c_ in ((0.50, INK), (0.36, HAIR[(i + i // 6 + 2) % 6])) for a in np.radians(np.arange(-200, 30, 28))]; s.oval(x, y + r * 0.05, r * 0.80, r * 0.85, skin)
    elif k == 2:
        s.poly([(x - r * 0.75, y - r * 0.65), (x + r * 0.75, y - r * 0.65), (x + r * 0.95, y - r * 2.0), (x - r * 0.95, y - r * 2.0)], hat, INK, ink * 1.6); s.line([(x - r * 0.88, y - r * 1.3), (x + r * 0.88, y - r * 1.3)], INK, ink * 0.7); s.oval(x, y - r * 2.0, r * 0.95, r * 0.25, CREAM, INK, ink * 1.4)
    elif k == 3:
        [s.poly([(x + r * 0.95 * math.cos(a - 0.24), y + r * 0.95 * math.sin(a - 0.24)), (x + r * 0.95 * math.cos(a + 0.24), y + r * 0.95 * math.sin(a + 0.24)), (x + r * 1.85 * math.cos(a), y + r * 1.9 * math.sin(a))], hat, INK, ink * 1.1) for a in np.radians([-150, -120, -90, -60, -30])]
    elif k == 4:
        s.poly([(x - r * 0.8, y - r * 0.6), (x + r * 0.8, y - r * 0.6), (x + r * 0.2, y - r * 2.2)], hat, INK, ink * 1.4); s.oval(x + r * 0.2, y - r * 2.2, r * 0.25, r * 0.25, CREAM, INK, ink)
    else:
        s.poly(arc(x, y - r * 0.35, r * 1.05, r * 0.95, 180, 360, 20), hat, INK, ink * 1.4); s.box(x + (0 if i % 2 else -r * 1.6), y - r * 0.55, r * 1.6, r * 0.26, r * 0.1, hat, INK, ink)
    if i % 4 == 1:
        [s.oval(x + e * r * 0.40, y - r * 0.05, r * 0.36, r * 0.30, INK) for e in (-1, 1)]; s.line([(x - r * 0.4, y - r * 0.1), (x + r * 0.4, y - r * 0.1)], INK, r * 0.07); [s.line([(x + e * r * 0.40 - r * 0.15, y), (x + e * r * 0.40, y - r * 0.18)], CREAM, r * 0.05) for e in (-1, 1)]
    else:
        [(s.oval(x + e * r * 0.38, y - r * 0.08, r * 0.25, r * 0.30, CREAM, INK, ink * 0.8), s.oval(x + e * r * 0.38 + dx * 0.5, y - r * 0.04, r * 0.11, r * 0.14, INK)) for e in (-1, 1)]
    if i % 3 == b:
        s.oval(x, y + r * 0.52, r * 0.17, r * 0.20, "#8a1f5a", INK, ink * 0.8)           # "oh"
    else:
        s.line(arc(x, y + r * 0.34, r * 0.44, r * 0.30, 10, 170, 18), INK, ink * 0.85)     # a closed smile


def crowd(w, h, k):
    """The guests, two rows, two poses (k)."""
    s = Sheet(w, h, ss=2); H = h / w; g = np.random.default_rng(4)
    for row, (y0, r, n) in enumerate(((0.36, 0.0160, 15), (0.62, 0.0185, 13))):
        for j in range(n):
            i = int(g.integers(84)); guest(s, (j + 0.5 * row + 0.25 + g.uniform(-0.08, 0.08)) / n, H * y0 + g.uniform(-0.008, 0.008), r, i, k, g)
    return s.done()


# ------------------------------------------------------------------------------------------------ faces
def ell(s, x, y, rx, ry, fill, w=0.02, turn=0.0):
    s.oval(x, y, rx, ry, fill, INK, w, turn=turn)


def eyeball(s, x, y, r, look=(0, 0), iris="#22b8a0", lid=None, ink=0.10, ry=None):
    """A comic eye; lid = (color, 0..1 shut)."""
    ry = ry or r; s.oval(x, y, r, ry, INK); s.oval(x, y, r * (1 - ink * 1.5), ry * (1 - ink * 1.5), CREAM); px, py = x + look[0] * r * 0.36, y + look[1] * ry * 0.36; q = min(r, ry); s.oval(px, py, q * 0.60, q * 0.60, iris, INK, q * 0.10); s.oval(px, py, q * 0.38, q * 0.38, INK); s.oval(px - q * 0.18, py - q * 0.20, q * 0.15, q * 0.15, "#ffffff")
    if lid:
        col, k = lid; q_ = np.radians(np.linspace(180, 360, 40)); yy = y - ry + 2 * ry * k; p = [(x + r * 0.99 * math.cos(a), y + ry * 0.99 * math.sin(a)) for a in q_ if y + ry * 0.99 * math.sin(a) <= yy]
        if k > 0.5:
            e = np.radians(np.linspace(0, 180, 40)); p = [(x + r * 0.99 * math.cos(a), y + ry * 0.99 * math.sin(a)) for a in np.radians(np.linspace(180, 360, 40))] + [(x + r * 0.99 * math.cos(a), min(yy, y + ry * 0.99 * math.sin(a))) for a in e]; del e
        if len(p) > 2:
            s.poly(p, col, INK, r * 0.12)


def grin(s, x, y, w, h, n, back="#6a0f3a", tongue=TOMATO, ink=0.014, gap=-1, tooth=CREAM):
    """An open laugh: half moon, big upper teeth, a tongue."""
    s.poly(np.concatenate([arc(x, y, w / 2, h, 0, 180, 40), [(x - w / 2, y)]]), back, INK, ink * 2)
    if tongue:
        s.poly(np.concatenate([arc(x, y + h * 0.86, w * 0.26, h * 0.34, 180, 360, 24), arc(x, y, w * 0.47, h * 0.93, 55, 125, 24)]), tongue)
    for k in range(n):
        if k != gap:
            a, b = x - w * 0.45 + w * 0.90 * k / n, x - w * 0.45 + w * 0.90 * (k + 1) / n; m = ((a + b) / 2 - x) / (w / 2); d = h * 0.42 * math.sqrt(max(0.05, 1 - m * m)) + h * 0.05; s.poly([(a, y), (b, y), (b, y + d), (a, y + d)], tooth, INK, ink * 0.9)
    s.line([(x - w / 2, y), (x + w / 2, y)], INK, ink)


def shades(s, x, y, w, h, tilt=0.0):
    """Sunglasses with a shine."""
    c, n = math.cos(tilt), math.sin(tilt); at = lambda P: [(x + a * c - b * n, y + a * n + b * c) for a, b in P]  # noqa: E731
    s.line(at([(-w * 0.5, -h * 0.36), (w * 0.5, -h * 0.36)]), INK, h * 0.13)
    for sg in (-1, 1):
        s.poly(at([(sg * w * 0.04, -h * 0.42), (sg * w * 0.49, -h * 0.42), (sg * w * 0.45, h * 0.28), (sg * w * 0.30, h * 0.50), (sg * w * 0.14, h * 0.42), (sg * w * 0.05, 0)]), INK); s.poly(at([(sg * w * 0.10 + (0 if sg > 0 else -w * 0.05), -h * 0.26), (sg * w * 0.10 + w * 0.13 - (0 if sg > 0 else w * 0.05), -h * 0.26), (sg * w * 0.10 + w * 0.02 - (0 if sg > 0 else w * 0.05), h * 0.22)]), CYAN)


def taxi(w, h, k):
    """The front of a taxi: eyes in the windshield, the grille laughs."""
    s = Sheet(w, h); H = h / w; col = (YELLOW, MAGENTA, CYAN, ORANGE)[k]; s.poly([(0.16, 0.03 * H), (0.84, 0.03 * H), (0.93, 0.46 * H), (0.07, 0.46 * H)], "#3a2a8a", INK, 0.030)
    for sg in (-1, 1):
        eyeball(s, 0.5 + sg * 0.185, 0.27 * H, 0.135, (0.5 if k % 2 else -0.4, 0.3), (TEAL, VIOLET, TOMATO, BLUE)[k], (col, (0.20, 0.42, 0.10, 0.32)[k]), ry=0.165 * H * 1.25); s.oval(0.5 + sg * 0.375, 0.68 * H, 0.085, 0.085, INK); s.oval(0.5 + sg * 0.375, 0.68 * H, 0.066, 0.066, "#fff7d8")
    grin(s, 0.5, 0.60 * H, 0.52, 0.27 * H, 6, gap=2 if k == 1 else -1); s.box(0.04, 0.89 * H, 0.92, 0.10 * H, 0.03, "#cfd2e6", INK, 0.022); return s.done()


def taxiside(w, h):
    """Side windows with passengers who cannot sit still, a checker band."""
    s = Sheet(w, h); H = h / w; s.poly([(0.17, 0.06 * H), (0.80, 0.06 * H), (0.95, 0.52 * H), (0.05, 0.52 * H)], INK)
    for a, b in ((0.10, 0.47), (0.50, 0.88)):
        s.poly([(a + (0.09 if a < 0.2 else 0), 0.12 * H), (b - (0 if a < 0.2 else 0.11), 0.12 * H), (b, 0.47 * H), (a, 0.47 * H)], "#ffcf5a"); c = (a + b) / 2; s.oval(c, 0.33 * H, 0.055, 0.12 * H, PLUM); s.poly([(c - 0.10, 0.47 * H), (c + 0.10, 0.47 * H), (c + 0.05, 0.38 * H), (c - 0.05, 0.38 * H)], PLUM); s.line([(c + 0.07, 0.45 * H), (c + 0.12, 0.22 * H)], PLUM, 0.016)
    for j in range(20):
        s.box(0.0 + j * 0.05, (0.62 + 0.07 * (j % 2)) * H, 0.05, 0.07 * H, 0, INK); s.box(0.0 + j * 0.05, (0.69 - 0.07 * (j % 2)) * H, 0.05, 0.07 * H, 0, CREAM)
    s.line([(0, 0.61 * H), (1, 0.61 * H)], INK, 0.008); s.line([(0, 0.77 * H), (1, 0.77 * H)], INK, 0.008); return s.done()


def washer(w, h, k):
    """The front of a washing machine: knobs for eyes, a brow, the door is its mouth (hole at 0.5, 0.60, radius 0.30)."""
    s = Sheet(w, h, (MINT, "#ffb0cc")[k % 2], ss=2); H = h / w; s.line([(0.012, 0.012), (0.988, 0.012), (0.988, H - 0.012), (0.012, H - 0.012), (0.012, 0.012)], INK, 0.013); s.box(0.03, 0.03, 0.94, 0.225 * H, 0.03, (CREAM, "#fff4dc")[k % 2], INK, 0.016)
    for sg in (-1, 1):
        eyeball(s, 0.5 + sg * 0.17, 0.142 * H, 0.090, (0.5 * sg if k else -0.4, 0.55), (VIOLET, TOMATO)[k % 2], ((TEAL, MAGENTA)[k % 2], (0.30, 0.12)[k % 2]))
    s.oval(0.86, 0.142 * H, 0.055, 0.055, TOMATO, INK, 0.018); s.line([(0.86, 0.142 * H), (0.885, 0.112 * H)], INK, 0.010); [s.box(0.07 + 0.052 * j, 0.105 * H, 0.036, 0.075 * H, 0.008, (YELLOW, CYAN)[j % 2], INK, 0.010) for j in range(3)]
    s.oval(0.5, 0.60 * H, 0.365, 0.365, INK); s.oval(0.5, 0.60 * H, 0.345, 0.345, (ORANGE, VIOLET)[k % 2]); s.oval(0.5, 0.60 * H, 0.300, 0.300, INK); [s.oval(0.5 + 0.323 * math.cos(a), 0.60 * H + 0.323 * math.sin(a), 0.010, 0.010, INK) for a in np.arange(16) * TWO / 16]
    s.dots(0.02, 0.62 * H, 0.98, H - 0.02, INK, 0.026, 0.0, 0.34, mask=lambda x, y: math.hypot(x - 0.5, y - 0.6 * H) > 0.375); return s.done()


def suds(w, h, k):
    """What tumbles in a drum: laundry in a pinwheel, foam between."""
    s = Sheet(w, h); s.oval(0.5, 0.5, 0.495, 0.495, INK); s.oval(0.5, 0.5, 0.465, 0.465, ("#2a57c8", "#4a22a0")[k]); C = ((MAGENTA, YELLOW, MINT, ORANGE, CREAM), (CYAN, TOMATO, YELLOW, ROSE, CREAM))[k]
    for j in range(5):
        a = TWO * j / 5; q = np.linspace(0, 1, 14); rr = 0.05 + 0.38 * q; A = np.stack([0.5 + rr * np.cos(a + 1.1 * q), 0.5 + rr * np.sin(a + 1.1 * q)], 1); B = np.stack([0.5 + rr * np.cos(a + 0.30 + 1.45 * q), 0.5 + rr * np.sin(a + 0.30 + 1.45 * q)], 1); s.poly(np.concatenate([A, B[::-1]]), C[j], INK, 0.020); s.line((A[3:12] + B[3:12]) / 2, INK, 0.006)
        for u in (0.45, 0.8):
            c, n = 0.5 + 0.40 * u * math.cos(a + 1.9), 0.5 + 0.40 * u * math.sin(a + 1.9); s.oval(c, n, 0.045 * u + 0.02, 0.045 * u + 0.02, "#e8f6ff", INK, 0.010)
    s.oval(0.5, 0.5, 0.075, 0.075, CREAM, INK, 0.024); return s.done()


def lens(w, h, k):
    """One lamp of a traffic light. k = 0..2 colors off, 3..5 on: when it is on it is awake."""
    c, on = k % 3, k >= 3; s = Sheet(w, h); base = ((("#5a1a2a", "#5a4a1a", "#124a3a")[c]), (TOMATO, YELLOW, "#3af07a")[c])[on]; s.oval(0.5, 0.5, 0.49, 0.49, INK); s.oval(0.5, 0.5, 0.43, 0.43, base)
    if on:
        s.oval(0.40, 0.36, 0.20, 0.15, "#ffffff" if c else "#ffb0a0"); [s.oval(0.5 + sg * 0.16, 0.42, 0.085, 0.12, INK) for sg in (-1, 1)]; [s.oval(0.5 + sg * 0.16 + 0.02, 0.38, 0.030, 0.040, "#ffffff") for sg in (-1, 1)]; s.poly(np.concatenate([arc(0.5, 0.60, 0.22, 0.20, 0, 180, 24)]), "#4a0f2a", INK, 0.03); s.box(0.36, 0.60, 0.28, 0.06, 0, CREAM)
    else:
        [s.line(arc(0.5 + sg * 0.17, 0.42, 0.09, 0.05, 10, 170), INK, 0.018) for sg in (-1, 1)]; s.line([(0.42, 0.66), (0.58, 0.66)], INK, 0.018)
    return s.done()


def hydrant(w, h, k):
    s = Sheet(w, h); H = h / w
    for sg in (-1, 1):
        eyeball(s, 0.5 + sg * 0.20, 0.30 * H, 0.165, (0.3 * sg, 0.3), (TEAL, VIOLET)[k], ((TOMATO, MAGENTA)[k], 0.24), ry=0.19)
    grin(s, 0.5, 0.60 * H, 0.56, 0.28 * H, 5, gap=1 if k else -1, ink=0.018); return s.done()


def express(w, h):
    """The front of the night express: shades, a mustache of cow catcher, a laugh."""
    s = Sheet(w, h, ss=2); H = h / w; s.box(0.01, 0.01, 0.98, H - 0.02, 0.16, TOMATO, INK, 0.030); s.box(0.06, 0.05, 0.88, 0.44 * H, 0.12, CREAM, INK, 0.022); s.oval(0.5, 0.075, 0.06, 0.045, YELLOW, INK, 0.016)
    shades(s, 0.5, 0.28 * H, 0.80, 0.27 * H, 0.03); grin(s, 0.5, 0.56 * H, 0.62, 0.23 * H, 8, ink=0.012)
    for sg in (-1, 1):
        s.oval(0.5 + sg * 0.405, 0.60 * H, 0.062, 0.062, INK); s.oval(0.5 + sg * 0.405, 0.60 * H, 0.046, 0.046, "#fff7d8")
    s.box(0.05, 0.86 * H, 0.90, 0.11 * H, 0.02, YELLOW, INK, 0.018); [s.poly([(0.06 + j * 0.115, 0.965 * H), (0.12 + j * 0.115, 0.865 * H), (0.16 + j * 0.115, 0.865 * H), (0.10 + j * 0.115, 0.965 * H)], INK) for j in range(8)]; return s.done()


def coach(w, h, k):
    """The side of a coach: windows full of passengers who dance, two poses (k)."""
    s = Sheet(w, h, TOMATO, ss=2); H = h / w; g = np.random.default_rng(11); s.box(0, 0.0, 1, 0.10 * H, 0, "#b8203a"); s.box(0, 0.70 * H, 1, 0.12 * H, 0, CREAM); s.line([(0, 0.70 * H), (1, 0.70 * H)], INK, 0.0022); s.line([(0, 0.82 * H), (1, 0.82 * H)], INK, 0.0022); s.line([(0, 0.10 * H), (1, 0.10 * H)], INK, 0.0022)
    n = 6; G = (YELLOW, "#ff9ac4", "#7ae8ff", "#ffb24a", "#b8ffd8", "#d8b8ff"); q = [(3, 4), (1, 2), (5, 6), (0, 7), (2, 1), (4, 3)]
    for j in range(n):
        x = (j + 0.5) / n; W_ = 0.128; s.box(x - W_ / 2, 0.15 * H, W_, 0.47 * H, 0.010, INK); s.box(x - W_ / 2 + 0.006, 0.18 * H, W_ - 0.012, 0.41 * H, 0.007, G[j])
        for d in (-0.030, 0.030):
            dancer(s, x + d, 0.72 * H, 0.52 * H, q[(j + (d > 0)) % 6][k], (MAGENTA, VIOLET, TEAL, TOMATO, BLUE, ORANGE)[(j * 2 + (d > 0)) % 6], PLUM, PLUM, int(g.integers(5)), INK)
        s.box(x - W_ / 2, 0.585 * H, W_, 0.12 * H, 0, TOMATO); s.line([(x - W_ / 2, 0.60 * H), (x + W_ / 2, 0.60 * H)], INK, 0.0030); s.box(x - W_ / 2, 0.70 * H, W_, 0.12 * H, 0, CREAM)
    s.line([(0, 0.70 * H), (1, 0.70 * H)], INK, 0.0022); s.line([(0, 0.82 * H), (1, 0.82 * H)], INK, 0.0022); return s.done()


def blimp(w, h):
    """The blimp enjoys the view."""
    s = Sheet(w, h, ss=2); H = h / w
    for sg in (-1, 1):
        eyeball(s, 0.5 + sg * 0.20, 0.32 * H, 0.150, (-0.3, 0.6), MAGENTA, (VIOLET, 0.36), ry=0.170); s.oval(0.5 + sg * 0.40, 0.58 * H, 0.075, 0.05, ROSE)
    q = np.linspace(-1, 1, 30); s.poly(np.concatenate([np.stack([0.5 + q * 0.24, 0.62 * H - 0.05 * np.abs(np.sin(q * math.pi)) + 0.03 * np.abs(q)], 1), np.stack([0.5 - q * 0.24, 0.62 * H + 0.15 * (1 - q ** 2) + 0.03 * np.abs(q)], 1)]), TOMATO, INK, 0.030); s.line(np.stack([0.5 + q * 0.23, 0.62 * H + 0.030 + 0.02 * np.cos(q * 3)], 1), INK, 0.012); s.line([(0.40, 0.66 * H - 0.06), (0.46, 0.66 * H - 0.07)], "#ffd0c8", 0.010); return s.done()


def houseface(w, h, k):
    """A house that has noticed the music: windows for eyes with blinds for lids, a balcony of teeth."""
    s = Sheet(w, h, ss=2); H = h / w; lid = (MAGENTA, TEAL, ORANGE)[k]
    for sg in (-1, 1):
        x = 0.5 + sg * 0.25; s.poly(np.concatenate([arc(x, 0.24 * H, 0.185, 0.185, 180, 360, 30), [(x + 0.185, 0.50 * H), (x - 0.185, 0.50 * H)]]), INK); s.poly(np.concatenate([arc(x, 0.24 * H, 0.155, 0.155, 180, 360, 30), [(x + 0.155, 0.47 * H), (x - 0.155, 0.47 * H)]]), YELLOW if k != 1 else "#a8fff0"); px = x + (0.05, -0.05, 0.0)[k]; s.oval(px, 0.34 * H, 0.085, 0.10, INK); s.oval(px - 0.028, 0.30 * H, 0.026, 0.030, "#ffffff")
        L_ = (0.10, 0.22, 0.05)[k] if sg < 0 else (0.10, 0.10, 0.22)[k]
        for j in range(int(L_ / 0.045)):
            y = 0.24 * H - 0.150 + j * 0.052; hw = 0.155 * math.sqrt(max(0.05, 1 - ((0.24 * H - y) / 0.155) ** 2)) if y < 0.24 * H else 0.155; s.box(x - hw, y, 2 * hw, 0.046, 0.0, lid, INK, 0.008)
        s.box(x - 0.215, 0.495 * H, 0.43, 0.035 * H, 0.01, CREAM, INK, 0.014)
    if k == 1:
        s.poly(np.concatenate([arc(0.5, 0.66 * H, 0.30, 0.27 * H, 0, 180, 30)]), "#5a0f3a", INK, 0.034); [s.box(0.5 - 0.27 + 0.09 * j, 0.66 * H, 0.09, 0.11 * H, 0.0, CREAM, INK, 0.012) for j in range(6)]
    else:
        s.box(0.16, 0.66 * H, 0.68, 0.25 * H, 0.06, "#5a0f3a", INK, 0.030)
        for j in range(8):
            s.box(0.18 + 0.08 * j, 0.675 * H, 0.08, 0.10 * H, 0.0, CREAM, INK, 0.010); s.box(0.18 + 0.08 * j, 0.80 * H, 0.08, 0.095 * H, 0.0, CREAM, INK, 0.010)
    return s.done()


def shopfront(w, h, k):
    """Ground floors: awnings, doors with a bouncer, lit shop windows with things that dance in them."""
    s = Sheet(w, h, PLUM, ss=2); H = h / w; n = 4; A = ((MAGENTA, CREAM), (YELLOW, TOMATO), (CYAN, BLUE), (ORANGE, CREAM)); G = (YELLOW, "#ff9ac4", "#8af0ff", "#ffc05a")
    for j in range(n):
        x0 = j / n; W_ = 1 / n; i = (j + 2 * k) % 4; s.box(x0 + 0.010, 0.20 * H, W_ - 0.020, 0.74 * H, 0.004, INK); door = j % 2 == k
        if door:
            s.box(x0 + 0.030, 0.26 * H, W_ - 0.060, 0.68 * H, 0.004, (TEAL, TOMATO)[k]); s.box(x0 + 0.050, 0.34 * H, W_ - 0.100, 0.26 * H, 0.004, G[i], INK, 0.005); dancer(s, x0 + W_ / 2, 0.98 * H, 0.62 * H, (3, 0)[k], INK, SKINS[(1, 3)[k]], INK, 4, MAGENTA, ink=0.02); s.oval(x0 + W_ - 0.05, 0.66 * H, 0.006, 0.006, YELLOW)
        else:
            s.box(x0 + 0.020, 0.26 * H, W_ - 0.040, 0.50 * H, 0.003, G[i]); y = 0.75 * H
            if i % 2:
                for q in range(4):
                    x = x0 + 0.050 + q * 0.050; s.poly([(x - 0.016, y - 0.13 * H), (x + 0.016, y - 0.13 * H), (x + 0.012, y), (x - 0.012, y)], (MAGENTA, BLUE, TOMATO, VIOLET)[q], INK, 0.005); s.oval(x, y - 0.13 * H, 0.017, 0.007, CREAM, INK, 0.004); s.line([(x - 0.014, y - 0.06 * H), (x + 0.014, y - 0.06 * H)], INK, 0.0016)
            else:
                [dancer(s, x0 + 0.060 + 0.065 * q, y, 0.40 * H, (q * 3 + k) % 8, (TOMATO, VIOLET, TEAL)[q], PLUM, PLUM, q, INK) for q in range(3)]
            s.box(x0 + 0.014, 0.76 * H, W_ - 0.028, 0.18 * H, 0.0, (VIOLET, BLUE)[k], INK, 0.005)
        a, b = A[i]; m = 8
        for q in range(m):
            u0, u1 = x0 + 0.004 + (W_ - 0.008) * q / m, x0 + 0.004 + (W_ - 0.008) * (q + 1) / m; c = (u0 + u1) / 2; s.poly([(u0 + (0.008 if q == 0 else 0), 0.05 * H), (u1, 0.05 * H), (u1, 0.24 * H), (u0, 0.24 * H)], (a, b)[q % 2]); s.poly(arc(c, 0.24 * H, (u1 - u0) / 2, 0.055 * H, 0, 180, 12), (a, b)[q % 2], INK, 0.0030)
        s.line([(x0 + 0.004, 0.05 * H), (x0 + W_ - 0.004, 0.05 * H)], INK, 0.0040)
    s.box(0, 0.94 * H, 1, 0.06 * H, 0, INK); return s.done()


def laundry(w, h):
    """A washing line: shirts, socks, a gorilla's bow tie, pants with hearts."""
    s = Sheet(w, h, ss=2); H = h / w; s.line([(0, 0.07 * H), (1, 0.07 * H)], INK, 0.0028); g = np.random.default_rng(3); C = (MAGENTA, YELLOW, CYAN, CREAM, ORANGE, MINT, TOMATO, LILAC); n = 11
    for j in range(n):
        x = (j + 0.5) / n; c = C[(j * 3) % 8]; k = j % 5; q = 0.034; y = 0.07 * H
        if k == 0:
            s.poly([(x - 0.8 * q, y), (x + 0.8 * q, y), (x + 1.35 * q, y + 0.26 * H), (x + 0.95 * q, y + 0.34 * H), (x + 0.72 * q, y + 0.24 * H), (x + 0.74 * q, y + 0.78 * H), (x - 0.74 * q, y + 0.78 * H), (x - 0.72 * q, y + 0.24 * H), (x - 0.95 * q, y + 0.34 * H), (x - 1.35 * q, y + 0.26 * H)], c, INK, 0.0050)
        elif k == 1:
            [s.poly([(x + d * q - 0.30 * q, y), (x + d * q + 0.30 * q, y), (x + d * q + 0.32 * q, y + 0.48 * H), (x + d * q + 0.95 * q, y + 0.62 * H), (x + d * q + 0.85 * q, y + 0.78 * H), (x + d * q - 0.20 * q, y + 0.74 * H)], c, INK, 0.0050) for d in (-0.7, 0.5)]
        elif k == 2:
            s.poly([(x - 0.95 * q, y), (x + 0.95 * q, y), (x + 1.05 * q, y + 0.62 * H), (x + 0.20 * q, y + 0.62 * H), (x, y + 0.34 * H), (x - 0.20 * q, y + 0.62 * H), (x - 1.05 * q, y + 0.62 * H)], c, INK, 0.0050); [s.oval(x + a * q, y + b * H, 0.005, 0.006, TOMATO) for a, b in ((-0.5, 0.18), (0.45, 0.2), (-0.6, 0.42), (0.6, 0.44))]
        elif k == 3:
            s.poly([(x - 0.35 * q, y), (x + 0.35 * q, y), (x + 0.55 * q, y + 0.30 * H), (x + 1.35 * q, y + 0.80 * H), (x - 1.35 * q, y + 0.80 * H), (x - 0.55 * q, y + 0.30 * H)], c, INK, 0.0050); [s.oval(x + a * q, y + b * H, 0.0042, 0.0050, INK) for a, b in ((-0.5, 0.52), (0.1, 0.44), (0.5, 0.60), (-0.2, 0.68))]
        else:
            [s.poly([(x, y + 0.20 * H), (x + sg * 1.35 * q, y + 0.02 * H), (x + sg * 1.35 * q, y + 0.42 * H)], MAGENTA, INK, 0.0050) for sg in (-1, 1)]; s.oval(x, y + 0.21 * H, 0.010, 0.012, MAGENTA, INK, 0.0040)
    return s.done()


def escape(w, h):
    """A fire escape, one floor of it."""
    s = Sheet(w, h, ss=2); H = h / w; s.box(0.02, 0.90 * H, 0.96, 0.05 * H, 0, INK); s.line([(0.03, 0.55 * H), (0.97, 0.55 * H)], INK, 0.016); [s.line([(0.03 + 0.094 * j, 0.55 * H), (0.03 + 0.094 * j, 0.92 * H)], INK, 0.010) for j in range(11)]; s.line([(0.62, 0.92 * H), (0.20, 0.0)], INK, 0.018); s.line([(0.80, 0.92 * H), (0.38, 0.0)], INK, 0.018); [s.line([(0.62 - 0.42 * u, 0.92 * H * (1 - u)), (0.80 - 0.42 * u, 0.92 * H * (1 - u))], ORANGE, 0.012) for u in np.linspace(0.05, 0.95, 9)]; return s.done()


def king(s, x, y, r, bow=True):
    """KING CONGA in his knitted fur: orange with pink bands, a violet nose, a violet patch around one eye, a bow tie with dots."""
    ink = 0.10 * r; e = [(x + r * q * math.cos(a), y + r * q * 0.96 * math.sin(a)) for a, q in ((TWO * j / 44, 1.09 if j % 2 else 0.97) for j in range(44))]
    for sg in (-1, 1):
        s.oval(x + sg * r * 1.02, y + r * 0.02, r * 0.27, r * 0.33, ORANGE, INK, ink); s.oval(x + sg * r * 1.06, y + r * 0.02, r * 0.12, r * 0.17, MAGENTA)
    s.poly(e, ORANGE, INK, ink)
    for q, c in ((-0.68, MAGENTA), (-0.44, ROSE), (0.72, MAGENTA)):          # knitted bands with their stitches
        d = 0.74 * math.sqrt(1 - q * q); u = np.linspace(-d, d, 17); b = lambda v: y + r * (q + 0.09 * (1 - (v / d) ** 2) * (1 if q > 0 else -1))      # noqa: E731,B023
        s.line([(x + r * v, b(v)) for v in u], c, r * 0.15); s.line([(x + r * v, b(v) + r * (0.045 if j % 2 else -0.045)) for j, v in enumerate(u)], "#ffd9a0", r * 0.035)
    s.oval(x - r * 0.40, y - r * 0.08, r * 0.35, r * 0.33, VIOLET, INK, ink * 0.6); eyeball(s, x - r * 0.38, y - r * 0.08, r * 0.22, (0.4, 0.2), "#22b8a0"); eyeball(s, x + r * 0.40, y - r * 0.08, r * 0.24, (-0.3, 0.2), "#22b8a0", (MAGENTA, 0.34))
    s.oval(x, y + r * 0.27, r * 0.31, r * 0.21, VIOLET, INK, ink * 0.8); [s.oval(x + sg * r * 0.12, y + r * 0.29, r * 0.055, r * 0.065, INK) for sg in (-1, 1)]; s.oval(x - r * 0.10, y + r * 0.17, r * 0.08, r * 0.03, LILAC)
    s.line(arc(x, y + r * 0.36, r * 0.56, r * 0.24, 8, 172, 30), INK, ink * 0.6)
    if bow:
        for sg in (-1, 1):
            s.poly([(x, y + r * 1.20), (x + sg * r * 0.78, y + r * 0.92), (x + sg * r * 0.86, y + r * 1.24), (x + sg * r * 0.74, y + r * 1.56)], MAGENTA, INK, ink); [s.oval(x + sg * r * a, y + r * b_, r * 0.065, r * 0.065, CREAM) for a, b_ in ((0.38, 1.18), (0.62, 1.08), (0.60, 1.36))]
        s.oval(x, y + r * 1.21, r * 0.17, r * 0.19, MAGENTA, INK, ink)


def poster(w, h, k):
    """Bills for the walls: a drum, a hand, KING CONGA, dancing shoes."""
    bg, fg = ((YELLOW, MAGENTA), (VIOLET, YELLOW), (BLUE, CREAM), (MINT, PLUM))[k]; s = Sheet(w, h, bg, ss=2); H = h / w; c = (0.5, 0.5 * H)
    for j in range(0, 20, 2):
        a0, a1 = TWO * j / 20, TWO * (j + 1) / 20; s.poly([c, (c[0] + 2 * math.cos(a0), c[1] + 2 * math.sin(a0)), (c[0] + 2 * math.cos(a1), c[1] + 2 * math.sin(a1))], ("#ffe780", "#9a62f0", "#4f86ff", "#a8ffe0")[k])
    if k == 0:
        s.poly([(0.22, 0.34 * H), (0.78, 0.34 * H), (0.66, 0.86 * H), (0.34, 0.86 * H)], fg, INK, 0.04); s.oval(0.5, 0.34 * H, 0.28, 0.085, CREAM, INK, 0.04); [s.poly([(0.27 + 0.115 * j, 0.45 * H), (0.33 + 0.10 * j, 0.62 * H), (0.36 + 0.075 * j, 0.80 * H)], INK) for j in range(5)]; [s.line([(0.5 + sg * 0.12, 0.27 * H), (0.5 + sg * 0.30, 0.10 * H)], INK, 0.022) for sg in (-1, 1)]
    elif k == 1:
        hand(s, 0.5, 0.60 * H, 0.52, fg, INK, 0.03)
    elif k == 2:
        king(s, 0.5, 0.43 * H, 0.345)
    else:
        for x, y, a in ((0.34, 0.42, -0.3), (0.62, 0.66, 0.25)):
            c_, n_ = math.cos(a), math.sin(a); q = lambda P: [(x + (u * c_ - v * n_) * 0.5, y * H + (u * n_ + v * c_) * 0.5) for u, v in P]; s.poly(q([(-0.25, -0.35), (0.10, -0.35), (0.14, 0.02), (0.46, 0.12), (0.50, 0.28), (-0.28, 0.28)]), (MAGENTA, CYAN)[y > 0.5], INK, 0.03); s.poly(q([(-0.30, 0.28), (0.52, 0.28), (0.52, 0.36), (-0.30, 0.36)]), CREAM, INK, 0.02)      # noqa: E731,B023
    s.line([(0.02, 0.02), (0.98, 0.02), (0.98, H - 0.02), (0.02, H - 0.02), (0.02, 0.02)], INK, 0.020); return s.done()


HAND = [(-0.30, 0.42), (-0.33, 0.10), (-0.56, -0.12), (-0.66, -0.30), (-0.54, -0.38), (-0.32, -0.20), (-0.27, -0.24), (-0.31, -0.66), (-0.22, -0.74), (-0.13, -0.66), (-0.09, -0.30), (-0.07, -0.78), (0.02, -0.87), (0.11, -0.78), (0.10, -0.30), (0.17, -0.70), (0.27, -0.76), (0.35, -0.66), (0.27, -0.10), (0.24, 0.42)]


def hand(s, x, y, k, fill, line=INK, w=0.03):
    s.poly([(x + a * k, y + b * k) for a, b in HAND], fill, line, w)


def neon(w, h, k):
    """Signs without words, tubes on a dark board: a cocktail, a shoe, a bolt, lips, a fish, a banana."""
    s = Sheet(w, h, ss=2); H = h / w; s.box(0.02, 0.02, 0.96, H - 0.04, 0.08, "#20104a", INK, 0.03); A, B = ((MAGENTA, YELLOW), (CYAN, MAGENTA), (YELLOW, ORANGE), (TOMATO, ROSE), (MINT, CYAN), (YELLOW, MAGENTA))[k]
    def tube(P, c, r=0.020):
        s.line(P, tuple_dim(c), r * 2.6); s.line(P, c, r); s.line(P, "#fffaf0", r * 0.38)
    q = lambda P: [(0.5 + a, 0.5 * H + b) for a, b in P]                      # noqa: E731
    if k == 0:
        tube(q([(-0.28, -0.28), (0.28, -0.28), (0.0, 0.05), (-0.28, -0.28)]), A); tube(q([(0, 0.05), (0, 0.32)]), A); tube(q([(-0.17, 0.33), (0.17, 0.33)]), A); tube(q([(0.08, -0.18), (0.26, -0.42)]), B); s.oval(0.5 - 0.02, 0.5 * H - 0.18, 0.05, 0.05, "#3af07a")
    elif k == 1:
        tube(q([(-0.30, 0.18), (-0.28, -0.20), (-0.16, -0.26), (-0.10, -0.08), (0.10, 0.06), (0.30, 0.12), (0.32, 0.22), (-0.10, 0.22), (-0.20, 0.10), (-0.24, 0.30)]), A); tube(q([(-0.05, -0.30), (0.08, -0.18)]), B); tube(q([(0.12, -0.32), (0.18, -0.14)]), B)
    elif k == 2:
        tube(q([(0.06, -0.36), (-0.20, 0.04), (0.0, 0.02), (-0.10, 0.36), (0.22, -0.08), (0.02, -0.06), (0.20, -0.36), (0.06, -0.36)]), A)
    elif k == 3:
        t = np.linspace(-1, 1, 24); tube(np.stack([0.5 + t * 0.33, 0.5 * H - 0.02 - 0.16 * np.abs(np.sin(t * math.pi)) * (1 - 0.2 * np.abs(t))], 1), A); tube(np.stack([0.5 + t * 0.33, 0.5 * H - 0.02 + 0.24 * (1 - t ** 2)], 1), A); tube(np.stack([0.5 + t * 0.30, 0.5 * H + 0.03 * np.cos(t * 5)], 1), B, 0.014)
    elif k == 4:
        t = np.linspace(0, math.pi, 24); tube(np.stack([0.5 - 0.32 * np.cos(t) - 0.02, 0.5 * H - 0.18 * np.sin(t)], 1), A); tube(np.stack([0.5 - 0.32 * np.cos(t) - 0.02, 0.5 * H + 0.18 * np.sin(t)], 1), A); tube(q([(0.28, 0.0), (0.38, -0.14), (0.38, 0.14), (0.28, 0.0)]), B); s.oval(0.32, 0.5 * H - 0.04, 0.03, 0.03, YELLOW)
    else:
        t = np.linspace(0.25, 2.6, 30); tube(np.stack([0.56 - 0.36 * np.cos(t - 0.2), 0.36 * H + 0.36 * np.sin(t)], 1), A, 0.026); tube(np.stack([0.56 - 0.24 * np.cos(t - 0.1), 0.34 * H + 0.22 * np.sin(t)], 1), A, 0.020); tube(q([(-0.28, -0.12), (-0.30, -0.26)]), B)
    return s.done()


def tuple_dim(c):
    r = tg.rgb(c); return "#%02x%02x%02x" % tuple(int(255 * (0.30 * v + 0.10 * b)) for v, b in zip(r[:3], (0.5, 0.2, 0.9)))


def drumhead(w, h):
    """The skin of a bongo as big as a house: hide, a worn middle, lugs."""
    s = Sheet(w, h, ss=2); s.oval(0.5, 0.5, 0.495, 0.495, INK); s.oval(0.5, 0.5, 0.47, 0.47, ORANGE); s.oval(0.5, 0.5, 0.425, 0.425, INK); s.oval(0.5, 0.5, 0.410, 0.410, CREAM); s.oval(0.5, 0.5, 0.30, 0.30, "#ffdfae"); s.oval(0.47, 0.52, 0.19, 0.16, "#ffc890")
    [s.oval(0.5 + 0.447 * math.cos(a), 0.5 + 0.447 * math.sin(a), 0.017, 0.017, CREAM, INK, 0.010) for a in np.arange(16) * TWO / 16]; hand(s, 0.49, 0.53, 0.22, "#f0a868", None); s.dots(0.1, 0.1, 0.9, 0.9, "#e8a070", 0.030, 0.10, 0.30, mask=lambda x, y: 0.33 < math.hypot(x - 0.5, y - 0.5) < 0.40); return s.done()


def label(w, h):
    """The middle of a record: rays and KING CONGA, no words."""
    s = Sheet(w, h, ss=2); s.oval(0.5, 0.5, 0.495, 0.495, INK); s.oval(0.5, 0.5, 0.475, 0.475, MAGENTA)
    for j in range(0, 16, 2):
        a0, a1 = TWO * j / 16, TWO * (j + 1) / 16; s.poly([(0.5 + 0.20 * math.cos(a0), 0.5 + 0.20 * math.sin(a0)), (0.5 + 0.47 * math.cos(a0), 0.5 + 0.47 * math.sin(a0)), (0.5 + 0.47 * math.cos(a1), 0.5 + 0.47 * math.sin(a1)), (0.5 + 0.20 * math.cos(a1), 0.5 + 0.20 * math.sin(a1))], YELLOW)
    king(s, 0.5, 0.445, 0.205, bow=False); return s.done()


def pigeon(w, h, k):
    """A pigeon with a gold chain. It nods (k)."""
    s = Sheet(w, h, ss=2); H = h / w; d = 0.05 if k else 0.0
    s.poly([(0.05, 0.62 * H), (0.30, 0.50 * H), (0.34, 0.66 * H)], "#5a5ab8", INK, 0.02); s.oval(0.46, 0.60 * H, 0.27, 0.20, "#7a7ae0", INK, 0.026, turn=-0.25); s.line([(0.62, 0.50 * H), (0.70 + d, 0.28 * H + d)], INK, 0.125); s.line([(0.62, 0.50 * H), (0.70 + d, 0.28 * H + d)], "#2fd0a8", 0.105); s.line([(0.66 + d * .6, 0.38 * H), (0.70 + d, 0.27 * H + d)], "#7a7ae0", 0.105)
    s.oval(0.71 + d, 0.24 * H + d, 0.125, 0.120, "#7a7ae0", INK, 0.024); s.poly([(0.81 + d, 0.20 * H + d), (0.96 + d, 0.27 * H + d), (0.81 + d, 0.31 * H + d)], ORANGE, INK, 0.020); eyeball(s, 0.745 + d, 0.22 * H + d, 0.050, (0.3, 0), TOMATO); s.line(arc(0.62 + d * 0.5, 0.42 * H, 0.13, 0.10, 20, 170), YELLOW, 0.020); s.oval(0.63 + d * 0.5, 0.56 * H, 0.040, 0.040, YELLOW, INK, 0.012)
    s.poly(np.concatenate([arc(0.42, 0.57 * H, 0.20, 0.12, 200, 380, 20), [(0.20, 0.72 * H)]]), "#4a4ab0", INK, 0.020); [(s.line([(x, 0.76 * H), (x + sg, 0.93 * H)], ORANGE, 0.018), s.line([(x + sg - 0.05, 0.94 * H), (x + sg + 0.08, 0.94 * H)], ORANGE, 0.018)) for x, sg in ((0.42, -0.03 if k else 0.02), (0.54, 0.03 if k else -0.02))]; return s.done()


def boat(w, h, k):
    """The bow of a tug boat."""
    s = Sheet(w, h); H = h / w
    for sg in (-1, 1):
        eyeball(s, 0.5 + sg * 0.19, 0.30 * H, 0.150, (0, -0.4 if k else 0.4), BLUE, ((TOMATO, TEAL)[k], 0.16)); s.line([(0.5 + sg * 0.34, 0.04 * H), (0.5 + sg * 0.12, 0.10 * H)], INK, 0.026)
    if k:
        ell(s, 0.5, 0.72 * H, 0.12, 0.13, "#6a0f3a", 0.03)
    else:
        grin(s, 0.5, 0.62 * H, 0.50, 0.24 * H, 5, ink=0.018)
    return s.done()


def craneface(w, h, k):
    """The cab of a harbor crane, busy with the rope."""
    s = Sheet(w, h, (YELLOW, CYAN)[k]); H = h / w; s.box(0.02, 0.02, 0.96, H - 0.04, 0.05, None, INK, 0.036)
    for sg in (-1, 1):
        eyeball(s, 0.5 + sg * 0.20, 0.33 * H, 0.165, (-0.5 if k else 0.5, 0.2), (MAGENTA, VIOLET)[k], ((ORANGE, BLUE)[k], 0.22))
    s.line([(0.24, 0.62 * H), (0.40, 0.70 * H), (0.62, 0.70 * H), (0.78, 0.60 * H)], INK, 0.022); s.poly([(0.52, 0.71 * H), (0.70, 0.67 * H), (0.70, 0.86 * H), (0.60, 0.92 * H), (0.53, 0.86 * H)], TOMATO, INK, 0.022); return s.done()


def bubble(w, h):
    s = Sheet(w, h); s.oval(0.5, 0.5, 0.47, 0.47, "#e8fbff", None); s.oval(0.52, 0.53, 0.40, 0.40, "#a8d8ff"); s.oval(0.55, 0.58, 0.28, 0.28, "#d8b8ff"); s.poly(np.concatenate([arc(0.5, 0.5, 0.36, 0.36, 195, 265, 20), arc(0.5, 0.5, 0.25, 0.25, 195, 265, 20)[::-1]]), "#ffffff"); s.line(arc(0.5, 0.5, 0.47, 0.47, 0, 360, 60), INK, 0.028); return s.done()


def garland(w, h):
    """Paper lanterns on a wire."""
    s = Sheet(w, h, ss=2); H = h / w; x = np.linspace(0, 1, 80); s.line(np.stack([x, 0.08 * H + 0 * x], 1), INK, 0.0026); C = (ORANGE, MAGENTA, YELLOW, MINT, TOMATO, LILAC)
    for j in range(12):
        c = (j + 0.5) / 12; k = j % 2; s.line([(c, 0.08 * H), (c, 0.24 * H)], INK, 0.0022)
        if k:
            s.oval(c, 0.54 * H, 0.026, 0.30 * H, C[j % 6], INK, 0.0060); [s.line(arc(c, (0.40 + 0.14 * i) * H, 0.025 * (0.92 if i != 1 else 1), 0.02 * H, 0, 180, 10), INK, 0.0014) for i in range(3)]; s.oval(c - 0.008, 0.44 * H, 0.006, 0.07 * H, "#fffbe0")
        else:
            s.box(c - 0.020, 0.24 * H, 0.040, 0.56 * H, 0.012, C[j % 6], INK, 0.0060); [s.line([(c - 0.019, (0.36 + 0.10 * i) * H), (c + 0.019, (0.36 + 0.10 * i) * H)], INK, 0.0014) for i in range(4)]; s.line([(c, 0.80 * H), (c, 0.96 * H)], C[(j + 2) % 6], 0.0040)
    return s.done()


CELLS = [("win%d" % k, 184, 232) for k in range(16)] + [("dark%d" % k, 128, 160) for k in range(4)] + [("crowd0", 1160, 216), ("crowd1", 1160, 216), ("coach0", 1000, 196), ("coach1", 1000, 196), ("shopfront0", 900, 200), ("shopfront1", 900, 200), ("laundry", 900, 150), ("garland", 800, 96),
         ("taxi0", 230, 176), ("taxi1", 230, 176), ("taxi2", 230, 176), ("taxi3", 230, 176), ("taxiside", 300, 124), ("washer0", 300, 340), ("washer1", 300, 340), ("suds0", 220, 220), ("suds1", 220, 220), ("hydrant0", 180, 190), ("hydrant1", 180, 190), ("express", 330, 330), ("blimp", 300, 230),
         ("houseface0", 330, 300), ("houseface1", 330, 300), ("houseface2", 330, 300), ("escape", 150, 180), ("poster0", 160, 220), ("poster1", 160, 220), ("poster2", 160, 220), ("poster3", 160, 220), ("drumhead", 260, 260), ("label", 200, 200), ("pigeon0", 190, 170), ("pigeon1", 190, 170), ("boat0", 170, 150), ("boat1", 170, 150),
         ("craneface0", 180, 170), ("craneface1", 180, 170), ("bubble", 90, 90)] + [("lens%d" % k, 96, 96) for k in range(6)] + [("neon%d" % k, 190, 200) for k in range(6)] + [("paint", 164, 164)]


FIT = 0.90                                                                   # every picture this much smaller than drawn up above, so that all fit


def _pack():
    """Tallest first, each at the highest free place, 6 px between neighbors."""
    at, top = {}, np.full(SIZE, 3)
    for name, w, h in sorted(((n, int(a * FIT) // 2 * 2, int(b * FIT) // 2 * 2) for n, a, b in CELLS), key=lambda c: (-c[2], -c[1])):
        y, x = min((int(top[x:x + w + 6].max()), x) for x in range(3, SIZE - w - 2, 4))
        if y + h + 3 > SIZE:
            raise SystemExit("the picture sheet is full at %s (y %d)" % (name, y))
        at[name] = (x, y, w, h); top[x:x + w + 6] = y + h + 6
    return at


AT = _pack()


def cell(name, inset=1.0):
    """(u0, v0, u1, v1) of a picture, v up, times PM."""
    x, y, w, h = AT[name]; return ((x + inset) / SIZE * PM, (1 - (y + h - inset) / SIZE) * PM, (x + w - inset) / SIZE * PM, (1 - (y + inset) / SIZE) * PM)


def _one(name):
    w, h = AT[name][2:]; base = name.rstrip("0123456789"); f = globals()[base]
    return name, f(w, h, int(name[len(base):])) if name != base else f(w, h)


def paint(w, h):
    a = np.tile(flat_paint(w // 2)["albedo"], (2, 2, 1)); return np.dstack([a, np.ones(a.shape[:2])])


def pictures(size=SIZE, rev=""):
    a = np.zeros((SIZE, SIZE, 4))
    with multiprocessing.get_context("fork").Pool(4) as pool:
        for name, q in pool.imap_unordered(_one, list(AT)):
            x, y, w, h = AT[name]; a[y:y + h, x:x + w] = q
    a = bleed(a); return tg.out(a[..., :3], None, 0.9, alpha=a[..., 3])


# ------------------------------------------------------------------------------------------------
# what the city is made of
def kong_skin(size=2048, rev=""):
    """KING CONGA's own skin from the campaign."""
    im = Image.open(os.path.join(KONG, "skin.png")).convert("RGB")
    im = im if im.width == size else im.resize((size, size), Image.LANCZOS); return tg.out(np.asarray(im, float) / 255.0, None, 0.9)


def flat_paint(size=256, rev=""):
    n = tg.n01(size, 5, 5, 2); g = tg.n01(size, 40, 2, 3); return tg.out(np.ones((size, size, 3)) * (0.88 + 0.12 * n + 0.05 * (g - 0.5))[..., None], None, 0.9)


def brick(size=512, rev=""):
    """House walls, 12 m a tile, neutral: painted brick, most of it worn smooth, ink where the rows still show, soot in halftone."""
    X, Y = nz.grid(size); R, C = 16, 6; r = np.floor(Y * R).astype(int); x = X * C + 0.5 * (r % 2); c = np.floor(x).astype(int) % C; u, v = x - np.floor(x), Y * R - r; e = np.minimum(np.minimum(u, 1 - u) / C, np.minimum(v, 1 - v) / R); n = tg.n01(size, 4, 5, 21, warp=0.7); tone = nz.rand01(r, c, seed=7)
    val = 0.90 + 0.06 * (n - 0.5); odd = tone > 0.72; val = np.where(odd, val - 0.13, val); val = np.where(tone < 0.10, val + 0.10, val); a = np.ones((size, size, 3)) * val[..., None]; show = tg.smooth(0.44, 0.56, tg.n01(size, 3, 4, 22)) * 0.85 + odd * 0.6; a = _lay(a, np.clip(show, 0, 1) * tg.smooth(0.0042, 0.0026, e), "#2a1840")
    dots = _screen(size, 64, np.clip(0.62 - n, 0, 0.32) * 1.5); return tg.out(np.clip(_lay(a, 0.34 * dots, "#3a1a5a"), 0, 1), None, 0.9)


def tiles(size=512, rev=""):
    """Glazed wall tiles, 12 m a tile, neutral: ink joints, some darker, a shine on each."""
    X, Y = nz.grid(size); f = 8; i, j = np.floor(X * f).astype(int), np.floor(Y * f).astype(int); u, v = X * f - i, Y * f - j; e = np.minimum(np.minimum(u, 1 - u), np.minimum(v, 1 - v)); tone = nz.rand01(i, j, seed=3); val = 0.88 + 0.08 * tone - 0.20 * (tone > 0.90) + 0.10 * (tone < 0.08); a = np.ones((size, size, 3)) * val[..., None]
    a = _lay(a, 0.45 * ((np.abs(u + v - 0.62) < 0.07) & (e > 0.12) & (nz.rand01(i, j, seed=9) > 0.45)), "#ffffff"); a = _lay(a, tg.smooth(0.060, 0.040, e), "#1f1436"); return tg.out(np.clip(a, 0, 1), None, 0.9)


def street(size=1024, rev=""):
    """The street after rain, 64 m a tile: petrol blue, puddles that mirror windows and neon, cracks, a thousand paper shreds."""
    X, Y = nz.grid(size); n = tg.n01(size, 4, 6, 31, warp=0.8); m = tg.n01(size, 20, 3, 32); val = 0.7 * n + 0.3 * m; stops = np.stack([_col(q) for q in ("#2a2070", "#332a86", "#3f359c", "#5246b4")]); a = stops[(val > 0.40).astype(int) + (val > 0.52) + (val > 0.64)]
    pud = tg.smooth(0.57, 0.585, tg.n01(size, 3, 4, 33, warp=0.9)); warp = 0.006 * np.sin(TWO * Y * 40)
    glow = np.zeros((size, size, 3)); g = np.random.default_rng(6); on = np.zeros((size, size))
    for _ in range(90):                                                      # what stands on its head in the puddles
        x, y, w, h = g.random(), g.random(), g.uniform(0.008, 0.022), g.uniform(0.02, 0.09); k = (np.abs((X + warp - x + 0.5) % 1 - 0.5) < w) & (np.abs((Y - y + 0.5) % 1 - 0.5) < h) & (((Y * 60) % 1) < 0.72); c = _col((YELLOW, MAGENTA, ORANGE, CYAN, YELLOW, ROSE)[g.integers(6)]); glow[k] = c; on = np.maximum(on, k)
    a = _lay(a, pud, "#3a2aa8"); k = (pud * on)[..., None]; a = a * (1 - 0.92 * k) + glow * 0.92 * k; edge = tg.smooth(0.012, 0.005, np.abs(tg.n01(size, 3, 4, 33, warp=0.9) - 0.5775)); a = _lay(a, 0.8 * edge, "#8f7af0")
    crack = tg.smooth(0.955, 0.978, nz.tile_ridged(size, 4, 5, seed=35)) * tg.smooth(0.46, 0.60, tg.n01(size, 3, 3, 36)) * (1 - pud); a = _lay(a, 0.9 * crack, INK)
    for f, sd in ((44, 1), (57, 2)):
        i, j = np.floor(X * f).astype(int) % f, np.floor(Y * f).astype(int) % f; q = nz.rand01(i, j, seed=sd) * math.pi; u, v = X * f % 1 - 0.5, Y * f % 1 - 0.5; p, s_ = u * np.cos(q) + v * np.sin(q), -u * np.sin(q) + v * np.cos(q); k = (np.abs(p) < 0.24) & (np.abs(s_) < 0.11) & (nz.rand01(i, j, seed=sd + 20) < 0.22); c = (nz.rand01(i, j, seed=sd + 40) * 5).astype(int); a = np.where(k[..., None], np.stack([_col(z) for z in (CREAM, YELLOW, CYAN, MAGENTA, MINT)])[np.clip(c, 0, 4)], a)
    return tg.out(np.clip(a, 0, 1), None, 0.9)


def city(size=1024, rev=""):
    """House fronts further off, 72 m a tile (18 columns, 12 floors), neutral walls that take a tint but windows bright enough to stay warm: every fifth one a party."""
    X, Y = nz.grid(size); C, R = 18, 12; i, j = np.floor(X * C).astype(int), np.floor(Y * R).astype(int); u, v = X * C - i, Y * R - j; n = tg.n01(size, 4, 5, 51, warp=0.6); base = np.ones((size, size, 3)) * (0.50 + 0.07 * (n > 0.52) - 0.05 * (n < 0.38))[..., None]; base = _lay(base, 0.5 * ((v < 0.07) | (v > 0.97)), "#241848")
    w = (np.abs(u - 0.5) < 0.31) & (np.abs(v - 0.50) < 0.33); fr = (np.abs(u - 0.5) < 0.39) & (np.abs(v - 0.50) < 0.40); q = nz.rand01(i, j, seed=5); hue = nz.rand01(i, j, seed=8); a = _lay(base, fr, "#1b1038"); lit = q < 0.62; cols = np.stack([_col(z) for z in ("#ffe25a", "#ffc83a", "#ff9a3a", "#fff0a8", "#ff6aa8", "#7af0ff", "#ffd84a", "#b8ffd8")]); c = cols[(hue * 8).astype(int) % 8]
    a = np.where((w & lit)[..., None], c, a); a = np.where((w & ~lit)[..., None], _col("#4a42a8"), a); a = _lay(a, 0.8 * (w & ~lit & (np.abs(u + v - 1.0) < 0.09)), "#6a62d0"); a = _lay(a, w & lit & (hue * 8 % 1 < 0.4) & (np.abs(u - 0.5) < 0.030), "#1b1038")
    head = np.hypot(u - 0.36 - 0.3 * nz.rand01(i, j, seed=11), (v - 0.56) * 1.0) < 0.085; body = (np.abs(u - 0.36 - 0.3 * nz.rand01(i, j, seed=11)) < 0.085 + 0.02) & (v < 0.50) & (v > 0.17); a = _lay(a, w & lit & (nz.rand01(i, j, seed=12) < 0.55) & (head | body), "#3a1452"); a = _lay(a, w & lit & (v > 0.72) & (hue > 0.5), "#b8406a"); return tg.out(np.clip(a, 0, 1), None, 0.9)


def bay(size=512, rev=""):
    """The bay at night, 90 m a tile: deep blue, combed waves, streaks of every light on the shore."""
    X, Y = nz.grid(size); n = tg.n01(size, 4, 4, 61, warp=0.8); a = np.stack([_col(q) for q in ("#1a1f7a", "#2030a0", "#2a48c4")])[(n > 0.44).astype(int) + (n > 0.60)]; w = np.sin(TWO * (Y * 22 + 0.35 * np.sin(TWO * X * 3) + 0.5 * n)); a = _lay(a, 0.75 * (w > 0.86), "#4f7cf0"); g = np.random.default_rng(9)
    for _ in range(46):
        x, y, wd, h = g.random(), g.random(), g.uniform(0.02, 0.06), g.uniform(0.03, 0.10); k = (np.abs((X - x + 0.5) % 1 - 0.5) < wd * (0.4 + 0.6 * np.abs(np.sin(TWO * Y * 11)))) & (np.abs((Y - y + 0.5) % 1 - 0.5) < h) & (((Y * 24 + 0.3 * np.sin(TWO * X * 4)) % 1) < 0.42); a = _lay(a, 0.92 * k, (YELLOW, MAGENTA, ORANGE, CYAN, YELLOW)[g.integers(5)])
    return tg.out(np.clip(a, 0, 1), None, 0.9)


def foam(size=512, rev=""):
    """Suds, 14 m a tile: white, rose and lilac balls with ink between."""
    f1, f2, cid = nz.tile_worley(size, 7, 71); g1, g2, gid = nz.tile_worley(size, 16, 72); tone = nz.rand01(cid, seed=3); cols = np.stack([_col(q) for q in ("#ffffff", "#ffe4f2", "#e6dcff", "#d4f4ff")]); a = cols[(tone * 4).astype(int) % 4]; a = _lay(a, 0.55 * tg.smooth(0.30, 0.60, f1 / np.maximum(f2, 1e-6)), "#c9b0ff"); a = _lay(a, f1 < 0.022 if f1.max() < 1 else f1 < 0.16, "#ffffff"); a = _lay(a, tg.smooth(0.10, 0.06, (f2 - f1) / max(f1.max(), 1e-6)), "#5a3a9a"); return tg.out(np.clip(a, 0, 1), None, 0.9)


def vinyl(size=512, rev=""):
    """Grooves for the tower of records, u round, v outward: 8 m a tile."""
    X, Y = nz.grid(size); n = tg.n01(size, 3, 3, 81); val = 0.10 + 0.05 * (np.sin(TWO * Y * 26) > 0.2) + 0.05 * (np.sin(TWO * Y * 9) > 0.7); a = np.dstack([val * 1.35, val * 0.95, val * 2.4]); sh = np.abs((X + 0.02 * np.sin(TWO * Y * 3) + 0.5) % 1 - 0.5); a = _lay(a, 0.65 * (sh < 0.055) * (np.sin(TWO * Y * 26) > -0.4), "#b48aff"); a = _lay(a, 0.35 * ((sh > 0.075) & (sh < 0.10)), "#7a5ad0"); del n; return tg.out(np.clip(a, 0, 1), None, 0.9)


# ------------------------------------------------------------------------------------------------ the sky
def sky(path, W=2048, H=1024):
    """Column 0 looks north, a quarter further is east. North: the last orange and magenta of the evening behind KING CONGA. South: deep blue night over the bay, a moon in a drum hat."""
    k2 = 2; w2, h2 = W * k2, H * k2; az = (np.arange(w2) + 0.5) / w2 * 360; el = 90 - (np.arange(h2) + 0.5) / h2 * 180; A, E = np.meshgrid(az, el)
    day = 0.5 + 0.5 * np.cos(np.radians(A - 352)); wave = 1.6 * np.sin(np.radians(A * 3 + 20)) + 0.9 * np.sin(np.radians(A * 7)) + 0.6 * np.sin(np.radians(A * 13 + 60)); e = E + wave
    ev = ((-90, "#ffb04a"), (3.5, "#ff8a4a"), (8, "#ff5f72"), (13.5, "#f23f92"), (21, "#c232a8"), (30, "#8f2eb8"), (42, "#5f2ab0"), (58, "#3b249a"), (74, "#2a1d80"))
    ni = ((-90, "#a03ac0"), (3.5, "#7a34c4"), (8, "#5a30bc"), (13.5, "#4430b4"), (21, "#332aa6"), (30, "#2a2696"), (42, "#241f86"), (58, "#1f1a78"), (74, "#1a166a"))
    def band(tab):
        C = np.zeros((h2, w2, 3)) + _col(tab[0][1])
        for lo, c in tab[1:]:
            C[e > lo] = _col(c)
        return C
    kk = np.round(tg.smooth(0.18, 0.86, day) * 5) / 5; dith = 0.10 * (np.sin(TWO * A / 0.55) * np.sin(TWO * E / 0.55)); kk = np.clip(np.round((tg.smooth(0.18, 0.86, day) + dith) * 6) / 6, 0, 1)[..., None]; C = band(ev) * kk + band(ni) * (1 - kk); del az, el
    im = Image.fromarray((np.clip(C, 0, 1) * 255).astype(np.uint8)).convert("RGBA"); d = ImageDraw.Draw(im); per = w2 / 360; c8 = lambda q, a=255: tuple(int(255 * v) for v in tg.rgb(q)[:3]) + (a,)  # noqa: E731
    g = np.random.default_rng(12); px = lambda a, b: ((a % 360) * per, (90 - b) / 180 * h2)  # noqa: E731
    for _ in range(520):                                                     # stars, more of them where it is night
        a, b = g.uniform(0, 360), 90 * g.random() ** 0.8
        if b < 12 or g.random() > 0.35 + 0.65 * (0.5 - 0.5 * math.cos(math.radians(a - 352))):
            continue
        x, y = px(a, b); r = g.uniform(1.2, 3.2) * (2.2 if g.random() < 0.06 else 1); sx = r / max(0.25, math.cos(math.radians(b)))
        d.polygon([(x - sx * 1.7, y), (x, y - r * 0.45), (x + sx * 1.7, y), (x, y + r * 0.45)], fill=c8("#fff0c0")); d.polygon([(x - sx * 0.45, y), (x, y - r * 1.7), (x + sx * 0.45, y), (x, y + r * 1.7)], fill=c8("#fff0c0"))
    for a0, e0, wd in ((20, 17, 40), (328, 11, 46), (70, 24, 34), (290, 26, 36), (120, 12, 30), (232, 15, 40), (180, 31, 30)):      # flat clouds, cut from paper
        q = np.linspace(-1, 1, 40); top = 1.7 * np.sqrt(np.clip(1 - q ** 2, 0, 1)) * (1 + 0.35 * np.sin(q * 9 + a0)); bot = -0.5 * np.sqrt(np.clip(1 - q ** 2, 0, 1)); nightly = 0.5 - 0.5 * math.cos(math.radians(a0 - 352))
        for grow, col in ((0.42, INK), (0.0, "#ff9ab0" if nightly < 0.4 else "#6a52d8")):
            P = [px(a0 + (wd / 2 + grow) * x, e0 + y_ + (grow if y_ >= 0 else -grow)) for x, y_ in list(zip(q, top)) + list(zip(q[::-1], bot))]
            for sh in (-w2, 0, w2):
                d.polygon([(x + sh if abs(x - P[20][0]) < w2 / 2 else x + sh + (w2 if x < P[20][0] else -w2), y) for x, y in P], fill=c8(col))
    m = 760; s = Sheet(m, m, ss=2)                                            # the moon keeps time
    s.oval(0.5, 0.58, 0.37, 0.37, "#ffe9a0", INK, 0.026); s.dots(0.14, 0.30, 0.88, 0.96, "#ffb85a", 0.026, 0.0, 0.42, mask=lambda x, y: math.hypot(x - 0.5, y - 0.58) < 0.35 and x > 0.42); [s.oval(x, y, r, r * 0.8, "#f2c878", INK, 0.012) for x, y, r in ((0.26, 0.74, 0.045), (0.72, 0.80, 0.055), (0.76, 0.42, 0.030))]
    eyeball(s, 0.37, 0.52, 0.085, (0.4, 0.5), VIOLET, (LILAC, 0.30)); s.line(arc(0.64, 0.53, 0.085, 0.055, 185, 355), INK, 0.020); [s.line([(0.5 + sg * 0.21, 0.375 + (0.02 if sg < 0 else -0.02)), (0.5 + sg * 0.08, 0.385)], INK, 0.018) for sg in (-1, 1)]; grin(s, 0.51, 0.67, 0.36, 0.17, 6, ink=0.012); s.oval(0.51, 0.595, 0.035, 0.028, "#ffb85a", INK, 0.012)
    s.poly([(0.33, 0.27), (0.69, 0.27), (0.735, 0.035), (0.285, 0.035)], TOMATO, INK, 0.026); s.oval(0.51, 0.042, 0.226, 0.036, CREAM, INK, 0.022); [s.poly([(0.335 + 0.075 * j, 0.10), (0.375 + 0.072 * j, 0.155), (0.345 + 0.072 * j, 0.235), (0.315 + 0.075 * j, 0.155)], (YELLOW, CYAN)[j % 2], INK, 0.008) for j in range(5)]
    q = Image.fromarray((s.done() * 255).astype(np.uint8)); X_, Y_ = px(205, 30); size = int(27 * per); q = q.resize((int(size / math.cos(math.radians(30))), size), Image.LANCZOS); im.alpha_composite(q, (int(X_ - q.width / 2), int(Y_ - q.height / 2)))
    far = Image.new("RGBA", (w2, h2), (0, 0, 0, 0)); d = ImageDraw.Draw(far)  # the rest of the city: two rows of paper towers with lit windows, lower over the bay in the west and southwest
    for row, (col1, col2, lo, hi) in enumerate((("#6a2a9a", "#3a2a94", 3.0, 10.5), ("#3a1a6e", "#251a66", 1.2, 6.0))):
        x = 0.0
        while x < 360:
            wd = g.uniform(1.6, 4.6); bay_ = max(0.0, 1 - abs(((x - 262 + 180) % 360) - 180) / 58.0); hh = g.uniform(lo, hi) * (1 - 0.80 * bay_); k = 0.5 - 0.5 * math.cos(math.radians(x - 352)); c = tuple(int(255 * v) for v in (tg.rgb(col1)[:3] * (1 - np.ones(3) * k) + tg.rgb(col2)[:3] * k)) if False else tuple(int(255 * (a * (1 - k) + b * k)) for a, b in zip(tg.rgb(col1)[:3], tg.rgb(col2)[:3])); x0, y0 = px(x, hh); x1, y1 = px(min(x + wd, 359.99), -1.5); d.rectangle([x0, y0, x1, y1], fill=c + (255,), outline=c8(INK), width=3)
            kind = g.integers(5)
            if kind == 0:
                d.polygon([(x0, y0), ((x0 + x1) / 2, y0 - 2.2 * per), (x1, y0)], fill=c + (255,), outline=c8(INK))
            elif kind == 1:
                d.rectangle([(x0 * 2 + x1) / 3, y0 - 1.3 * per, (x0 + 2 * x1) / 3, y0], fill=c + (255,), outline=c8(INK), width=3)
            elif kind == 2:
                d.line([(x0 + x1) / 2, y0, (x0 + x1) / 2, y0 - 2.6 * per], fill=c8(INK), width=4); d.ellipse([(x0 + x1) / 2 - 5, y0 - 2.6 * per - 5, (x0 + x1) / 2 + 5, y0 - 2.6 * per + 5], fill=c8(TOMATO))
            for yy in np.arange(y0 + 8, min(y1, px(0, -0.5)[1]) - 6, 13):
                for xx in np.arange(x0 + 8, x1 - 9, 12):
                    if g.random() < (0.46 if row else 0.30):
                        d.rectangle([xx, yy, xx + 6, yy + 7], fill=c8((YELLOW, "#ffb84a", "#fff0a8", ROSE, "#8af0ff")[g.integers(5)]))
            x += wd * g.uniform(0.80, 1.02)
    im.alpha_composite(far); a = np.asarray(im.convert("RGB").resize((W, H), Image.LANCZOS), float) / 255; E = np.linspace(90, -90, H)[:, None]; hz = tg.smooth(-0.4, -1.4, E)[..., None]; a = a * (1 - hz) + _col("#2a1f86") * hz
    os.makedirs(os.path.dirname(path), exist_ok=True); Image.fromarray((np.clip(a, 0, 1) * 255 + 0.5).astype(np.uint8)).save(path); return path


if __name__ == "__main__":                                                   # python3 conga_line_art.py <folder>: the sheet and the surfaces as pictures, to be looked at
    out = sys.argv[1]; only = sys.argv[2:]; os.makedirs(out, exist_ok=True)
    for f in (pictures, brick, tiles, street, city, bay, foam, vinyl):
        if not only or f.__name__ in only:
            d = f(); a = np.asarray(d["albedo"], float); al = d.get("alpha"); a = a if al is None else a * al[..., None] + 0.5 * (1 - al[..., None]); Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).save("%s/%s.png" % (out, f.__name__)); print(f.__name__, a.shape)
    if not only or "sky" in only:
        sky(out + "/sky.png")

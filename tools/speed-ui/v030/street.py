"""The home street (0.3.0): a printed alley behind the venue. The print shop at the end is a face; the menu wall hangs in its mouth and the
paper it prints runs out over the floor like a tongue. Every piece is a flat print on a quad (Lobby/SpeedStreet.cs), nothing here is lit.
    /home/you/miniconda3/envs/warp_art/bin/python -B street.py [name ...] [--out DIR]
Without --out the PNGs and their .meta files go into Lobby/Resources/SpeedStreet. Plate colors as in zine.py."""
import argparse, os, sys
from multiprocessing import get_context
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); ROOT = os.path.abspath(HERE + '/../../..')
for v in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS'): os.environ.setdefault(v, '1')
from zine import *
import zine
from riffs_noise_nerve import fist
DEST = ROOT + '/Assets/Ashfall/Integration/Playable/Lobby/Resources/SpeedStreet'
PLUM, PINK, GOLD, NIGHT = rgb(0x7A3BC9), rgb(0xFF2E93), rgb(0xFFC21F), rgb(0x3A1C66)
INKS = dict(left=(PLUM, GOLD), right=(PLUM, GOLD), back=(PLUM, GOLD), face=(PINK, GOLD), floor=(PLUM, GOLD), tongue=(PINK, GOLD), near=(PINK, GOLD), far=(NIGHT, PINK), moon=(GOLD, PINK),
            stack=(PINK, GOLD), bales=(PINK, GOLD), eye=(PINK, GOLD), lid=(PINK, GOLD))
CUT = {'left', 'right', 'back', 'face', 'near', 'far', 'moon', 'stack', 'bales', 'eye', 'lid'}                 # printed on nothing: the unpainted part stays clear

# ---------------------------------------------------------------- parts
def bricks(a, x0, y0, x1, y1, bh=38, bw=104, light=()):
    """Lino bricks: black faces, plum joints; near a lamp the faces open up to plum and gold."""
    a.rect(x0, y0, x1 - x0, y1 - y0, kc(.42)); n = int((y1 - y0) / bh) + 1
    for j in range(n):
        y = y1 - (j + 1) * bh; x = x0 - (j % 2) * bw / 2 - a.r.uniform(0, 14)
        while x < x1:
            w = bw * a.r.uniform(.82, 1.12); X0, X1, Y0 = max(x0, x + 3), min(x1, x + w - 3), max(y0, y + 3)
            if X1 - X0 > 8 and y + bh - 3 - Y0 > 8:
                glow = max([0] + [max(0, 1 - math.hypot((x + w / 2 - lx) / lr, (y - ly) / (lr * 1.25))) for lx, ly, lr in light]); q = a.r.random()
                fill = kg(.78 - .7 * glow) if glow > .22 else (K if q < .74 else kc(.86) if q < .93 else kc(.62))
                a.poly([(X0, Y0), (X1, Y0), (X1, y + bh - 3), (X0, y + bh - 3)], fill, jit=2.2)
                if q > .80 and w > 60: [a.gouge(X0 + 8, Y0 + 9 + i * 9, X0 + (X1 - X0) * a.r.uniform(.4, .9), Y0 + 10 + i * 9, 3.6, G if glow > .3 else C) for i in range(2)]
            x += w

def scrap(a, x, y, w, h, rot, pic, gone=None):
    """An old poster, half of it torn away. pic(a) draws in a 100 x 140 box around 0,0."""
    with a.group('translate(%s %s) rotate(%s) scale(%s %s)' % (f(x), f(y), f(rot), f(w / 100), f(h / 140))):
        e = [(-50, -70), (50, -70), (50, 70), (-50, 70)]
        if gone == 'low': e = [(-50, -70), (50, -70), (49, 4), (34, 16), (22, 2), (6, 22), (-10, 10), (-24, 34), (-38, 22), (-50, 40)]
        if gone == 'top': e = [(-50, -20), (-34, -34), (-20, -14), (-2, -40), (16, -26), (30, -48), (50, -38), (50, 70), (-50, 70)]
        if gone == 'right': e = [(-50, -70), (18, -70), (4, -44), (22, -20), (2, 8), (16, 34), (-4, 52), (4, 70), (-50, 70)]
        d = 'M' + 'L'.join('%s %s' % (f(p), f(q)) for p, q in e) + 'Z'; a.path(d, W, K, 5); a.path(d, W)
        with a.clip(d): pic(a)

def p_skull(a): a.rect(-46, -66, 92, 132, K); a.rays(0, -8, 120, 16, C, .5); a.skull(0, -4, .36, 0, W, K, line=10)
def p_eye(a): a.rect(-46, -66, 92, 132, G); a.path('M-42 0Q0 -44 42 0Q0 44 -42 0Z', W, K, 7); a.circle(0, 0, 18, K); a.circle(-5, -6, 5, W); [a.brush([(-30 + i * 15, -22 - 8 * (2 - abs(i - 2))), (-34 + i * 17, -48)], [6, 1], K) for i in range(5)]
def p_bolt(a): a.rect(-46, -66, 92, 132, C); a.poly([(6, -58), (-28, 10), (-4, 8), (-16, 60), (30, -14), (6, -12), (24, -58)], G, K, 7)
def p_hand(a): a.rect(-46, -66, 92, 132, W); a.rect(-46, -66, 92, 132, k(.25)); fist(a, 0, 6, .42, 0, K, W, 8, C)
def p_star(a): a.rect(-46, -66, 92, 132, K); a.burst(0, 0, 18, 46, 5, G, W, 5, 0, -90); a.circle(0, 0, 9, K)
def p_amp(a): a.rect(-46, -66, 92, 132, G); a.amp(-34, -52, 68, 104, K, W)
def p_heart(a): a.rect(-46, -66, 92, 132, K); a.heart(0, 12, .8, C, W, 6); a.poly([(2, -34), (-10, -8), (4, -4), (-8, 30)], K)

def drip(a, x, y, L, w, col):
    a.brush([(x, y), (x + a.r.uniform(-1, 1), y + L * .6), (x, y + L)], [w, w * .7, w * .9], col, caps=True, per=6)

def window(a, x, y, w, h, inside, sill=True):
    a.rect(x - 9, y - 9, w + 18, h + 18, K, C, 5); a.rect(x, y, w, h, a.lin(0, y, 0, y + h, (0, G), (.6, G), (1, kg(.32))))
    d = 'M%s %sh%sv%sh%sZ' % (f(x), f(y), f(w), f(h), f(-w))
    with a.clip(d): inside(a, x + w / 2, y + h)
    a.line(x + w / 2, y, x + w / 2, y + h, K, 6); a.line(x, y + h * .46, x + w, y + h * .46, K, 6); a.gouge(x + 8, y + h * .4, x + w * .36, y + 10, 5, W)
    if sill: a.rect(x - 18, y + h + 8, w + 36, 13, W, K, 5)

def in_guitar(a, x, y): a.pilot(dict(head=(x - 4, y - 92), neck=(x, y - 66), hip=(x + 6, y + 10), arms=[((x - 34, y - 34), (x - 4, y - 14)), ((x + 34, y - 48), (x + 48, y - 76))], legs=[]), .8, K, G, W, K, 3); a.line(x - 14, y - 8, x + 66, y - 92, K, 9); a.oval(x - 14, y - 6, 26, 19, K, rot=-40)
def in_cat(a, x, y):
    a.oval(x - 4, y - 26, 30, 32, K); a.circle(x + 10, y - 66, 23, K); [a.poly([(x + 10 + m * 21, y - 72), (x + 10 + m * 19, y - 102), (x + 10 + m * 3, y - 84)], K) for m in (-1, 1)]
    [a.circle(x + 10 + m * 8, y - 68, 4.6, G) for m in (-1, 1)]; a.brush([(x - 30, y - 10), (x - 60, y - 30), (x - 52, y - 62)], [11, 9, 5], K); [a.gouge(x - 18, y - 34 + i * 10, x + 14, y - 36 + i * 10, 3.6, G) for i in range(3)]
def in_skull(a, x, y): a.skull(x, y - 46, .42, -6, W, K, line=12); a.path('M%d %dA42 42 0 0 1 %d %d' % (x - 44, y - 48, x + 44, y - 52), None, K, 9); a.oval(x - 44, y - 40, 10, 17, C, K, 5); a.oval(x + 44, y - 44, 10, 17, C, K, 5)
def in_plant(a, x, y): a.rect(x - 24, y - 34, 48, 40, K); [a.brush([(x, y - 30), (x + math.cos(t) * 20, y - 60), (x + math.cos(t) * 56, y - 66 - 34 * math.sin(t))], [6, 13, 1], K) for t in (.5, 1.1, 1.6, 2.1, 2.7)]
def in_blind(a, x, y): [a.rect(x - 90, y - 220 + i * 19, 180, 10, K) for i in range(9)]

def lamp(a, x, y):
    """A cage lamp on the wall."""
    a.brush([(x, y - 46), (x, y - 78), (x + 30, y - 84)], [9, 9, 9], K, C, 4); a.path('M%s %sL%s %sL%s %sL%s %sZ' % tuple(f(v) for v in (x - 13, y - 46, x + 13, y - 46, x + 36, y - 14, x - 36, y - 14)), K, W, 5)
    a.burst(x, y + 4, 17, 34, 11, G, K, 4); a.circle(x, y + 2, 13, W)

def pipe(a, x, y0, y1, w=19):
    a.rect(x - w / 2 - 4, y0, w + 8, y1 - y0, K); a.rect(x - w / 2, y0, w, y1 - y0, k(.6)); a.rect(x - w / 2 + 3, y0, 4, y1 - y0, C)
    for y in range(int(y0) + 70, int(y1), 190): a.rect(x - w, y, w * 2, 15, K, C, 4)

def crow(a, x, y, s=1, m=1):
    with a.group('translate(%s %s) scale(%s %s)' % (f(x), f(y), f(s * m), f(s))):
        a.path('M-44 6L-20 -8Q-6 -30 14 -34Q20 -46 34 -42L54 -34L36 -30Q32 -10 12 0L-8 4Z', K, C, 4); a.path('M-44 6L-20 -8Q-6 -30 14 -34Q20 -46 34 -42L54 -34L36 -30Q32 -10 12 0L-8 4Z', K); a.circle(30, -37, 3.4, G)
        a.line(-2, 2, -4, 18, K, 4); a.line(8, 0, 8, 18, K, 4)

def bag(a, x, y, s):
    a.blob([(x - 52 * s, y), (x - 58 * s, y - 40 * s), (x - 20 * s, y - 74 * s), (x + 22 * s, y - 74 * s), (x + 58 * s, y - 36 * s), (x + 50 * s, y)], K, C, 7); a.poly([(x - 14 * s, y - 72 * s), (x - 28 * s, y - 100 * s), (x, y - 88 * s), (x + 26 * s, y - 102 * s), (x + 14 * s, y - 70 * s)], K, C, 5)
    for i in range(3): a.gouge(x - 26 * s + i * 22 * s, y - 60 * s, x - 34 * s + i * 30 * s, y - 16 * s, 5, C)

def crate(a, x, y, w, h, col=C):
    a.rect(x, y - h, w, h, K, W, 6, 3); [a.rect(x + 9, y - h + 9 + i * (h - 12) / 3, w - 18, (h - 12) / 3 - 7, col if i % 2 else k(.62), K, 3) for i in range(3)]; a.line(x + 8, y - h + 8, x + w - 8, y - 8, W, 5)

def tank(a, x, y, s=1):
    """A water tank on legs."""
    with a.group('translate(%s %s) scale(%s)' % (f(x), f(y), f(s))):
        for q in (-44, -14, 14, 44): a.line(q, 0, q * .82, -70, K, 9)
        a.line(-44, 0, 36, -66, K, 5); a.line(44, 0, -36, -66, K, 5); a.path('M-54 -66L-50 -168L50 -168L54 -66Z', K, C, 5); a.path('M-60 -166L0 -214L60 -166Z', K, C, 5); [a.line(-53, y2, 53, y2, C, 3.4) for y2 in (-92, -138)]

def coping(a, x0, x1, y): a.rect(x0, y - 13, x1 - x0, 26, K, C, 5); [a.gouge(x, y - 2, x + 46, y - 3, 5, C) for x in range(int(x0) + 14, int(x1) - 50, 84)]

# ---------------------------------------------------------------- the side walls: 13.25 x 6.625 m, 154.6 px to the meter
def left():
    a = Art(2048, 1024, 301); L = ((880, 420, 330), (1660, 420, 330)); top = 262
    tank(a, 1330, top, 1.02); crow(a, 660, top - 28, 1.1); crow(a, 742, top - 26, .9, -1)
    a.line(210, top, 210, 60, K, 8); [a.line(210 - w, y, 210 + w, y, K, 6) for w, y in ((58, 84), (44, 116), (30, 146))]
    a.rect(960, top - 92, 60, 96, K, C, 5); a.rect(950, top - 108, 80, 20, K, C, 5); a.brush([(990, top - 116), (1010, top - 150), (984, top - 186), (1016, top - 226)], [10, 20, 28, 8], k(.55))
    bricks(a, 0, top, 2048, 1024, light=L); coping(a, -10, 2058, top)
    window(a, 470, 336, 150, 176, in_guitar); window(a, 1190, 336, 150, 176, in_cat); window(a, 1836, 336, 130, 176, in_blind)
    pipe(a, 716, top + 14, 1024); pipe(a, 1470, top + 14, 1024)
    # the stage door and its step
    a.rect(110, 560, 250, 470, K, W, 9, 5); a.rect(134, 584, 202, 446, kc(.55), K, 6); [a.rect(156, 610 + i * 200, 158, 160, K, C, 5) for i in range(2)]; a.rect(290, 790, 30, 14, W, K, 4); a.rect(80, 996, 310, 40, W, K, 7)
    a.burst(230, 684, 26, 62, 10, C, W, 5); a.skull(232, 690, .30, 8, W, K, line=13); a.heart(188, 850, .5, G, K, 8, -14); a.poly([(268, 838), (240, 884), (260, 884), (248, 924), (292, 870), (270, 870), (288, 838)], W, K, 5)
    # sprayed on the bricks before the posters came
    a.circle(1004, 760, 104, None, C, 21); [a.line(966 + m * 78 - 15, 716, 966 + m * 78 + 15, 752, C, 15) or a.line(966 + m * 78 + 15, 716, 966 + m * 78 - 15, 752, C, 15) for m in (0, 1)]; a.curve([(946, 790), (980, 826), (1030, 826), (1064, 784)], C, 16)
    for x, y, l in ((930, 836, 70), (986, 862, 118), (1052, 846, 60), (1096, 800, 96)): drip(a, x, y, l, 9, C)
    a.brush([(1560, 600), (1640, 560), (1780, 600), (1900, 560)], [5, 26, 22, 4], G); a.brush([(1880, 530), (1920, 556), (1890, 596)], [6, 18, 6], G); drip(a, 1650, 580, 84, 8, G); drip(a, 1780, 604, 56, 7, G)
    # what is left of last year's posters
    for x, y, w, h, t, p, g0 in ((566, 742, 146, 204, -4, p_skull, 'low'), (824, 640, 128, 178, 5, p_eye, 'right'), (1164, 668, 140, 196, -3, p_bolt, 'low'), (1322, 748, 150, 210, 4, p_hand, 'top'), (1590, 776, 144, 202, -5, p_star, 'low'),
                                (1746, 754, 150, 210, 3, p_heart, 'right'), (1924, 740, 140, 196, -3, p_amp, 'top')): scrap(a, x, y, w, h, t, p, g0)
    for x, y in ((640, 610), (902, 780), (1240, 560), (1420, 640), (1660, 640), (1840, 884)): a.shard(x, y, 26, W, K, 4, n=4)
    lamp(a, 880, 470); lamp(a, 1660, 470)
    bag(a, 800, 1024, 1.1); bag(a, 900, 1026, .84); crate(a, 1180, 1026, 150, 108, G); crate(a, 1210, 918, 120, 84); bag(a, 1420, 1026, .95); a.rect(1880, 850, 110, 180, K, C, 7, 8); a.oval(1935, 850, 62, 18, K, W, 6); [a.line(1900 + i * 24, 880, 1902 + i * 23, 1010, C, 4) for i in range(4)]
    return a

def right():
    a = Art(2048, 1024, 302); L = ((330, 430, 330), (1500, 440, 320)); top = 236
    a.rect(300, top - 70, 170, 80, K, C, 5); [a.line(316 + i * 26, top - 62, 316 + i * 26, top, C, 4) for i in range(6)]; crow(a, 620, top - 27, 1.2, -1); crow(a, 1780, top - 27, 1)
    for x, h in ((880, 120), (930, 160), (980, 100)): a.rect(x, top - h, 34, h + 6, K, C, 4); a.oval(x + 17, top - h, 21, 8, K, C, 4)
    # washing on a line between two poles
    a.line(1180, top, 1180, 96, K, 9); a.line(1600, top, 1600, 90, K, 9); a.curve([(1180, 104), (1390, 134), (1600, 98)], K, 5)
    a.path('M1216 112L1286 122L1282 200L1218 192Z', C, K, 7); a.skull(1250, 156, .20, 0, W, K, line=16); a.path('M1330 128L1356 130L1354 190Q1356 210 1328 206L1318 192L1332 184Z', W, K, 6); a.path('M1380 132L1406 132L1406 192Q1408 212 1380 208L1370 194L1382 186Z', G, K, 6)
    a.path('M1450 126L1540 114L1542 158L1520 160L1522 212L1470 214L1470 164L1452 164Z', K, W, 6)
    bricks(a, 0, top, 2048, 1024, light=L); coping(a, -10, 2058, top)
    window(a, 96, 318, 140, 176, in_skull); window(a, 1700, 326, 150, 170, in_plant)
    pipe(a, 566, top + 14, 1024); pipe(a, 1932, top + 14, 1024)
    # the mural: the house mascot, four meters of it
    a.burst(1030, 676, 300, 420, 21, C, K, 12, .14); 
    for i in range(7): p = pol(1030, 640, 150, -150 + i * 20); q = pol(1030, 660, 380 + 34 * math.sin(i * 1.05), -148 + i * 19.4); a.brush([p, q], [74, 2], G, K, 9)
    a.skull(1030, 690, 1.78, -4, W, K, jaw=26, line=7); [a.burst(1030 + m * 74 - 4, 672, 12, 30, 7, C, None, 0, .2) for m in (-1, 1)]
    for x, y, l in ((880, 900, 90), (930, 930, 70), (1100, 930, 84), (1168, 890, 110)): drip(a, x, y, l, 10, W)
    for x, y, w, h, t, p, g0 in ((330, 690, 146, 204, 4, p_bolt, 'right'), (470, 742, 140, 196, -4, p_amp, 'low'), (1466, 700, 150, 210, -3, p_eye, None), (1626, 742, 140, 196, 5, p_skull, 'top'), (1800, 700, 140, 196, -4, p_heart, 'low')): scrap(a, x, y, w, h, t, p, g0)
    lamp(a, 330, 480); lamp(a, 1500, 490)
    crate(a, 60, 1026, 170, 120, C); crate(a, 84, 906, 130, 92, G); bag(a, 330, 1026, 1.1); bag(a, 1420, 1026, 1); crate(a, 1540, 1026, 150, 108, G); bag(a, 1790, 1026, 1.2)
    return a

def back():
    """Behind you: the loading door of the venue, rolled down. 16 x 6.6 m."""
    a = Art(2048, 845, 303); top = 170; bricks(a, 0, top, 2048, 845, light=((420, 330, 300), (1628, 330, 300))); coping(a, -10, 2058, top)
    a.rect(560, 250, 928, 600, K, W, 10); [a.rect(584, 274 + i * 34, 880, 27, kc(.72) if i % 2 else kc(.88)) for i in range(17)]; a.rect(540, 226, 968, 44, K, C, 7)
    a.circle(1024, 566, 214, C, K, 14); a.circle(1024, 566, 214, None, W, 5); a.rays(1024, 566, 210, 22, K, .42); a.skull(1024, 566, 1.32, 0, W, K, jaw=14, line=8)
    for i in range(5): p = pol(1024, 520, 110, -138 + i * 24); q = pol(1024, 540, 262, -134 + i * 22); a.brush([p, q], [50, 2], G, K, 8)
    for y in range(290, 850, 34): a.line(840, y, 1208, y, K, 3)
    lamp(a, 420, 380); lamp(a, 1628, 380); a.amp(240, 560, 250, 290, K, W); a.amp(1560, 600, 210, 250, K, W); crate(a, 1790, 846, 170, 120, G); bag(a, 120, 846, 1.2)
    for x, t, p in ((130, -4, p_eye), (1900, 4, p_bolt)): scrap(a, x, 470, 130, 182, t, p)
    return a

# ---------------------------------------------------------------- the print shop: 16.2 x 11 m, 126.4 px to the meter
def face():
    a = Art(2048, 1390, 304); cx = 1024; q = lambda x, m: cx + m * x
    # shoulders: the lots on either side
    for m in (-1, 1):
        xs = sorted((q(560, m), q(1040, m))); bricks(a, xs[0], 830, xs[1], 1390, light=((q(800, m), 1010, 300),)); coping(a, xs[0], xs[1], 830); lamp(a, q(800, m), 1050)
        a.rect(min(q(700, m), q(900, m)), 1130, 200, 260, K, W, 8, 5); [a.line(q(716, m), 1160 + i * 30, q(884, m), 1160 + i * 30, C, 5) for i in range(8)]
        for i in range(4): a.line(q(640 + i * 110, m), 820, q(640 + i * 110, m), 742, K, 8)
        [a.curve([(q(600, m), y), (q(800, m), y + 18), (q(1040, m), y)], K, 5) for y in (752, 786)]
    # horns are chimneys
    for m in (-1, 1):
        a.path('M%s 330L%s 60L%s 40L%s 330Z' % tuple(f(v) for v in (q(330, m), q(398, m), q(482, m), q(500, m))), K, C, 9); [a.line(q(384 - i * 14, m), 100 + i * 52, q(486 + i * 3, m), 92 + i * 52, C, 5) for i in range(4)]
        a.rect(min(q(380, m), q(500, m)), 26, 120, 34, K, W, 6, 4)
    skullcap = 'M424 1390L424 700Q404 480 470 340Q620 190 1024 180Q1428 190 1578 340Q1644 480 1624 700L1624 1390Z'
    a.path(skullcap, K, W, 15); a.path(skullcap, K)
    with a.clip(skullcap):
        for j in range(34):                                                                                       # shingles, cut with a small gouge
            y = 214 + j * 37; [a.path('M%s %sQ%s %s %s %s' % tuple(f(v) for v in (x, y, x + 34, y + 27, x + 68, y)), None, C if (i * 7 + j * 3) % 5 else kc(.5), 4.4) for i, x in enumerate(range(396 - (j % 2) * 34, 1680, 68))]
        a.path('M520 560Q700 420 1024 470Q1348 420 1528 560Q1560 760 1400 830Q1024 900 648 830Q488 760 520 560Z', K)     # a dark mask round the eyes
    # eyes are round windows
    for m in (-1, 1):
        ex, ey = q(292, m), 640; a.circle(ex, ey, 196, K); a.circle(ex, ey, 184, W); a.circle(ex, ey, 168, K); a.circle(ex, ey, 156, a.rad(ex, ey, 160, (0, W), (.3, G), (.8, G), (1, kg(.45))))
        for t in range(0, 360, 45): a.gouge(*pol(ex, ey, 158, t + 22), *pol(ex, ey, 184, t + 22), 9, K)
        # angry brows: a bent cornice
        a.path('M%s 400L%s 500L%s 560L%s 470Z' % tuple(f(v) for v in (q(560, m), q(86, m), q(100, m), q(560, m))), C, K, 15); [a.gouge(q(530 - i * 74, m), 424 + i * 15, q(500 - i * 74, m), 478 + i * 11, 10, K) for i in range(6)]
        for i in range(3): a.gouge(q(120 + i * 40, m), 846 - i * 14, q(210 + i * 60, m), 872 - i * 22, 11, C)
    a.path('M1024 640L1078 800Q1050 826 1024 806Q998 826 970 800Z', W, K, 12); [a.path('M%s 806Q%s 778 %s 800Z' % (f(q(10, m)), f(q(30, m)), f(q(44, m))), K) for m in (-1, 1)]
    # the mouth is the shop: pink light, the press inside, an awning for a lip
    mouth = 'M486 1390L486 1010Q486 930 580 926L1468 926Q1562 930 1562 1010L1562 1390Z'; a.path(mouth, C, W, 13); a.path(mouth, a.lin(0, 926, 0, 1390, (0, kc(.75)), (.3, kc(.2)), (1, C)))
    with a.clip(mouth):
        for x, y, r in ((700, 1150, 74), (846, 1210, 96), (1010, 1128, 66), (1180, 1190, 104), (1340, 1130, 70)):
            a.circle(x, y, r, K); a.circle(x, y, r * .72, kc(.55)); a.circle(x, y, r * .3, K); [a.line(x, y, *pol(x, y, r * .7, t + r), K, 9) for t in range(0, 360, 60)]; [a.poly([pol(x, y, r * .97, t - 6), pol(x, y, r * 1.16, t - 3), pol(x, y, r * 1.16, t + 3), pol(x, y, r * .97, t + 6)], K) for t in range(0, 360, 30)]
        a.rect(560, 1262, 930, 140, K); a.brush([(560, 1290), (780, 1090), (1010, 1220), (1250, 1080), (1490, 1290)], [22, 22, 22, 22, 22], W, K, 6)
    n = 11; w = 1080 / n
    for i in range(n): x = 484 + i * w; L = 118 if i in (1, 9) else 84 + 10 * (i % 2); a.path('M%s 940L%s 940Q%s %s %s %sQ%s %s %s 940Z' % tuple(f(v) for v in (x + 3, x + w - 3, x + w - 6, 940 + L * .6, x + w / 2, 940 + L, x + 6, 940 + L * .6, x + 3)), W, K, 9); a.gouge(x + w * .3, 954, x + w * .4, 940 + L * .7, 6, k(.5))
    a.path('M452 960Q470 880 560 874L1488 874Q1578 880 1596 960Q1024 912 452 960Z', C, K, 14); [a.poly([(500 + i * 96, 878), (548 + i * 96, 876), (548 + i * 96, 934), (496 + i * 96, 940)], K) for i in range(0, 11)]
    for i in range(9):
        x = 540 + i * 121; L = 70 if i in (0, 8) else 44
        if abs(x + 40 - 1024) > 180: a.path('M%s 1396L%s 1396L%s %sZ' % tuple(f(v) for v in (x, x + 92, x + 46, 1390 - L)), W, K, 9)
    return a

def eye():
    a = Art(256, 256, 305); a.circle(128, 128, 118, K); a.burst(128, 128, 66, 96, 16, C, None, 0, .1); a.circle(128, 128, 62, K); a.circle(92, 88, 21, W); a.circle(160, 166, 10, W); return a

def lid():
    a = Art(512, 512, 306); a.circle(256, 256, 250, K); d = 'M6 256A250 250 0 1 1 506 256A250 250 0 1 1 6 256Z'
    with a.clip(d): [a.rect(0, 8 + i * 42, 512, 30, kc(.6) if i % 2 else kc(.78)) or a.gouge(40, 22 + i * 42, 470, 24 + i * 42, 6, C) for i in range(12)]
    a.circle(256, 256, 246, None, K, 12); return a

# ---------------------------------------------------------------- the ground
def floor():
    """2.6 m of wet cobbles; repeats both ways."""
    a = Art(1024, 1024, 307); a.bg(kc(.55)); n = 8; s = 1024 / n; rnd = {}
    for j in range(n):
        for i in range(n + 1):
            r = random.Random(j * 31 + (i % n) * 7 + 5); x = (i - (.5 if j % 2 else 0)) * s; y = j * s; g0 = 8
            p = [(x + g0 + r.uniform(0, 9), y + g0 + r.uniform(0, 9)), (x + s / 2, y + g0 - 2), (x + s - g0 - r.uniform(0, 9), y + g0 + r.uniform(0, 9)), (x + s - g0 + 1, y + s / 2), (x + s - g0 - r.uniform(0, 9), y + s - g0 - r.uniform(0, 9)), (x + s / 2, y + s - g0 + 2), (x + g0 + r.uniform(0, 9), y + s - g0 - r.uniform(0, 9)), (x + g0 - 1, y + s / 2)]
            q = r.random(); a.blob(p, K if q < .78 else kc(.84))
            for t in range(3 if q > .3 else 1): a.gouge(x + 24 + r.uniform(0, 8), y + 26 + t * 13, x + s * r.uniform(.4, .75), y + 23 + t * 13, 5, C if q < .9 else W)
    return a

def tongue():
    """The printed web: 2.4 x 4.8 m, repeats lengthwise."""
    a = Art(512, 1024, 308); a.bg(W); a.rect(0, 0, 14, 1024, k(.5)); a.rect(498, 0, 14, 1024, k(.5))
    for i in range(16): [a.circle(x, 32 + i * 64, 7, K) for x in (30, 482)]
    for j in range(2):
        y = j * 512; a.line(0, y + 2, 512, y + 2, K, 5, 'stroke-dasharray="18 12"')
        for x in (70, 442):
            for v in (44, 470): a.circle(x, y + v, 11, None, K, 3); a.line(x - 18, y + v, x + 18, y + v, K, 3); a.line(x, y + v - 18, x, y + v + 18, K, 3)
        for i, col in enumerate((K, k(.5), C, kc(.4), G, kg(.4))): a.rect(166 + i * 30, y + 34, 26, 20, col)
    a.rect(74, 78, 364, 366, K)
    with a.clip('M74 78L438 78L438 444L74 444Z'): a.rays(256, 260, 290, 20, C, .5); a.skull(256, 250, 1.06, 0, W, K, jaw=14)
    with a.group('translate(0 512)'):
        a.rect(74, 78, 364, 366, G); a.path('M92 262Q256 96 420 262Q256 428 92 262Z', W, K, 15); a.circle(256, 262, 66, K); a.burst(256, 262, 30, 54, 12, C, None, 0, .1); a.circle(256, 262, 27, K); a.circle(236, 240, 12, W)
        [a.brush([(256 + 60 * m, 172 + abs(m) * 11), (256 + 84 * m, 108 + abs(m) * 13)], [18, 2], K) for m in (-1.8, -.9, 0, .9, 1.8)]
    for i in range(16): [a.circle(x, 32 + i * 64, 7, K) for x in (30, 482)]
    return a

# ---------------------------------------------------------------- beyond the walls: 180 degrees each, seamless
def towers(a, seed, base, lo, hi, wmin, wmax, fill, line, lit, extras=True):
    r = random.Random(seed); x = 0; xs = []
    while x < a.w - wmin: w = r.uniform(wmin, wmax); xs.append((x, w)); x += w * r.uniform(.8, 1.02)
    for i, (x, w) in enumerate(xs):
        w = min(w, a.w - x); h = r.uniform(lo, hi) * (.72 + .28 * math.sin(i * 2.1)); t = r.uniform(-.045, .045) * h; y = base - h; kind = r.random()
        p = [(x, base + 40), (x + t, y), (x + w + t, y + r.uniform(-14, 14)), (x + w, base + 40)]; a.poly(p, fill, line, 5)
        if extras and w > 60:
            if kind < .22: tank(a, x + w / 2 + t, y + 4, .62)
            elif kind < .42: a.poly([(x + t, y + 2), (x + w * .5 + t, y - w * .7), (x + w + t, y + 2)], fill, line, 5); a.line(x + w * .5 + t, y - w * .7, x + w * .5 + t, y - w * .7 - 46, fill, 6)
            elif kind < .62: a.line(x + w * .3 + t, y, x + w * .3 + t, y - 90, fill, 7); [a.line(x + w * .3 + t - q, y - 90 + i2 * 18, x + w * .3 + t + q, y - 90 + i2 * 18, fill, 5) for i2, q in enumerate((26, 19, 12))]
            elif kind < .74: a.rect(x + w * .2 + t, y - 44, w * .24, 48, fill, line, 4); a.rect(x + w * .55 + t, y - 70, w * .2, 74, fill, line, 4)
        cols = max(1, int((w - 18) / 30)); rows = int((h - 20) / 40)
        for jx in range(rows):
            for ix in range(cols):
                if r.random() < lit: s = t * (1 - (jx + .5) / max(1, rows)); a.rect(x + 13 + ix * 30 + s, y + 20 + jx * 40, 15, 23, G if r.random() < .8 else C, rot=t / h * -57)
def near(): a = Art(4096, 1024, 309); towers(a, 91, 1010, 420, 800, 120, 250, K, C, .26); return a
def far(): a = Art(4096, 1024, 310); towers(a, 47, 1010, 520, 860, 80, 190, kc(.42), None, .16); return a

def moon():
    a = Art(1024, 1024, 311); a.circle(512, 512, 486, K); a.circle(512, 512, 470, W); a.circle(512, 512, 470, a.rad(410, 390, 640, (0, W), (.5, W), (.8, kc(.10)), (1, kc(.42))))
    # it has been in a fight
    for x, y, r in ((250, 300, 58), (690, 214, 42), (780, 700, 66), (330, 800, 44), (560, 850, 30), (840, 420, 28), (170, 560, 34)): a.circle(x, y, r, k(.3), K, 6); a.path('M%s %sA%s %s 0 0 1 %s %s' % tuple(f(v) for v in (x - r * .7, y + r * .2, r * .76, r * .76, x + r * .3, y - r * .7)), None, W, 6)
    a.path('M300 430Q392 356 486 436Q474 520 390 522Q312 512 300 430Z', K); a.circle(410, 452, 20, C); a.line(596, 400, 716, 500, K, 30); a.line(716, 400, 596, 500, K, 30)
    a.path('M296 620Q520 800 764 594Q726 770 540 790Q372 786 296 620Z', K, K, 12)
    for i in range(7): t = (i + .5) / 7; x = lerp(338, 720, t); y = 652 + 62 * math.sin(math.pi * t) - 22 * t; a.poly([(x - 27, y - 8), (x + 27, y - 14), (x + 21, y + 50), (x - 20, y + 54)], G if i == 4 else W, K, 7)
    a.gouge(262, 392, 360, 340, 24, K); a.gouge(580, 352, 730, 348, 24, K); a.line(196, 660, 300, 700, C, 16); [a.line(214 + i * 30, 640 + i * 11, 200 + i * 30, 700 + i * 11, C, 10) for i in range(3)]
    a.hatch(860, 330, 860, 780, 16, 120, 6, 9, K); return a

# ---------------------------------------------------------------- two cutouts that stand in the yard
def stack():
    a = Art(640, 768, 312); a.amp(60, 200, 270, 560, K, W, grid=(1, 2)); a.amp(300, 390, 230, 370, K, W, grid=(1, 1)); a.skull(414, 330, .62, 7, W, K, jaw=10, line=9)
    for i in range(5): p = pol(414, 300, 46, -140 + i * 25); q = pol(414, 310, 132, -136 + i * 23); a.brush([p, q], [26, 2], C, K, 6)
    a.brush([(200, 200), (170, 130), (230, 90), (190, 30)], [9, 9, 9, 9], K, C, 5); crate(a, 520, 766, 110, 90, G); return a
def bales():
    a = Art(640, 768, 313)
    def bale(x, y, w, h, t):
        with a.group('rotate(%s %s %s)' % (f(t), f(x + w / 2), f(y + h / 2))): a.rect(x, y, w, h, W, K, 9, 6); [a.line(x + 8, y + 12 + i * 13, x + w - 8, y + 12 + i * 13 + a.r.uniform(-2, 2), k(.6), 3.6) for i in range(int(h / 13) - 1)]; [a.rect(x + w * q, y - 2, 15, h + 4, C, K, 5) for q in (.2, .72)]
    bale(40, 620, 300, 142, 0); bale(350, 640, 250, 122, 1); bale(110, 486, 270, 134, -3); bale(180, 366, 220, 118, 4)
    a.line(520, 640, 520, 90, K, 26); a.line(520, 640, 520, 90, C, 5); a.brush([(520, 100), (506, 40), (430, 34)], [18, 16, 14], K, C, 4); a.path('M396 40L464 40L490 84L370 84Z', K, W, 6); a.burst(430, 100, 24, 52, 12, G, K, 5); a.circle(430, 98, 18, W)
    crow(a, 262, 348, 1.15); return a

NAMES = ['left', 'right', 'back', 'face', 'eye', 'lid', 'floor', 'tongue', 'near', 'far', 'moon', 'stack', 'bales']

def make(name):
    a = globals()[name](); rng = np.random.default_rng(seed_of('street-' + name)); S = 2; H, Wd = a.h * S, a.w * S
    raw = shoot(a.svg(S), Wd, H, name in CUT); plates = raw[..., :3]
    pic, _ = press(plates, paper(rng, H, Wd, PAPER * 1.06, .7), [INKS[name][0], INKS[name][1]], rng, pitch=15 if name in ('near', 'far') else 13, wear=.75, copier=name not in ('floor', 'tongue', 'near', 'far', 'moon'), wobble=0 if name in ('floor', 'tongue') else 1)
    rgb8 = down(pic, S)
    if name not in CUT: return quantize(rgb8)
    al = down(np.repeat(raw[..., 3:4], 3, -1), S).convert('L')
    # the color runs on under the edge, so a cut never shows a light rim
    q = np.asarray(rgb8, np.float32); m = np.asarray(al, np.float32) / 255; near_i = ndi.distance_transform_edt(m < .98, return_distances=False, return_indices=True); q = q[near_i[0], near_i[1]]
    im = Image.fromarray(q.astype(np.uint8)).convert('RGBA'); im.putalpha(al); return im

def run(q):
    name, out = q; im = make(name); os.makedirs(out, exist_ok=True); im.save('%s/%s.png' % (out, name), optimize=True); return name, im.size

if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('names', nargs='*'); ap.add_argument('--out'); ap.add_argument('--jobs', type=int, default=4); ap.add_argument('--meta', action='store_true', help='only write the .meta files'); o = ap.parse_args(); todo = o.names or NAMES
    if not o.meta:
      with get_context('fork').Pool(min(o.jobs, len(todo))) as p: print(p.map(run, [(n, o.out or DEST) for n in todo], 1))
    if not o.out:
        import assets, hashlib
        old = assets.guid; assets.guid = lambda rel: hashlib.md5(('speedstreet:' + rel).encode()).hexdigest()
        assets.put(DEST + '.meta', assets.plain_meta('SpeedStreet', True))
        for n in NAMES:
            p = '%s/%s.png' % (DEST, n)
            if os.path.exists(p): assets.put(p + '.meta', assets.texture_meta(n + '.png', *Image.open(p).size, int(n in CUT)))

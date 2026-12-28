"""CALLIOPE illustrations: the singing mouth with organ-pipe teeth and fairground scrollwork (stock), the boiler flourish. Drawn by
code in millimetres; canvas axes are model (z, y) for the stock and (z, distance round the boiler) for the flourish."""
from functools import lru_cache
import numpy as np
from . import common as C  # noqa: F401  (puts the fine package on the path)
from .illus import Illus, bez, curve, spiral, turn

INK, RED, RED_L, RED_D = '#120a0a', '#a3161a', '#d83a2c', '#5c0b10'
CREAM, CREAM_D, GOLD, GOLD_L, GOLD_D = '#ead9ae', '#c2a874', '#c98f2c', '#f3cf74', '#7a4d15'
C0 = (-240.0, 0.0); R0 = 45.0


def scroll(cv, root, ctrl1, ctrl2, end, r, turns, w0=2.2, color=GOLD, light=GOLD_L, ink=INK, leaves=(), taper=False, lw=.9):
    """A fairground C-scroll: a tapering stem that ends in a volute with a ball eye, inked, lit along one side, with leaf lobes."""
    st = bez(root, ctrl1, ctrl2, end, 44); d = st[-1] - st[-3]; ang = np.degrees(np.arctan2(d[1], d[0]))
    s = np.sign(turns); c = np.asarray(end) + r * np.array([np.cos(np.radians(ang + 90 * s)), np.sin(np.radians(ang + 90 * s))])
    sp = spiral(c, r, r * .16, ang - 90 * s, turns, 60); path = np.vstack([st, sp[1:]]); w = np.interp(np.linspace(0, 1, len(path)), [0, .35, .8, 1], [w0, w0 * .85, w0 * .5, w0 * .45])
    if taper: w = w * np.clip(np.linspace(0, 6, len(path)), .12, 1)
    lob = []; k0 = min(1.0, w0 / 1.7)
    for t, side, L in leaves:
        i = int(t * (len(st) - 1)); tg = st[min(i + 1, len(st) - 1)] - st[i - 1]; tg /= np.linalg.norm(tg); n = np.array([-tg[1], tg[0]]) * side; p = st[i]
        lob.append(curve([p, p + n * L * .45 + tg * L * .15, p + n * L * .75 + tg * L * .62, p + n * L * .55 + tg * L * 1.05], 24))
    for l in lob: cv.stroke(l, np.array([1.7, 2.3, 1.5, .2]) * k0 + lw, ink)
    cv.stroke(path, w + lw, ink); cv.disc(sp[-1], w0 * .95 + lw, ink)
    for l in lob: cv.stroke(l, np.array([1.7, 2.3, 1.5, .2]) * k0, color, .15); cv.stroke(l[3:-5], np.array([.3, .5, .2]) * k0, light, .2)
    cv.stroke(path, w, color, .2); cv.disc(sp[-1], w0 * .95, color, .3)
    n = np.gradient(path, axis=0); n = np.stack([-n[:, 1], n[:, 0]], 1) / np.linalg.norm(n, axis=1)[:, None]; n *= -s
    cv.stroke(path + n * (w * .4)[:, None], w * .22, light, .25); cv.disc(sp[-1] + [-.4, .5], w0 * .35, light, .32)


def pipe(cv, x, top, bot, hw, down):
    """An organ pipe seen as a tooth. down: hangs from the upper lip, foot (a cone) at the bottom; else stands with an open top."""
    ink = .8
    if down:
        foot = bot + hw * 2.3; body = [(x - hw, top), (x + hw, top), (x + hw, foot), (x + hw * .28, bot), (x - hw * .28, bot), (x - hw, foot)]
    else:
        body = [(x - hw, bot), (x + hw, bot), (x + hw, top), (x - hw, top)]
    cv.outline(body, ink, INK); cv.poly(body, GOLD, .25)
    b = np.array(body)
    cv.poly([(x + hw * .35, top), (x + hw, top), (x + hw, (foot if down else bot)), (x + hw * .35, (foot if down else bot))], GOLD_D, .2)
    cv.poly([(x - hw * .72, top), (x - hw * .2, top), (x - hw * .2, (foot if down else bot)), (x - hw * .72, (foot if down else bot))], GOLD_L, .3)
    if down:
        cv.poly([(x + hw * .35, foot), (x + hw, foot), (x + hw * .28, bot), (x + hw * .1, bot)], GOLD_D, .2)
        y = foot + hw * .5                                               # the pipe's mouth: a lipped slot above the foot
        cv.poly([(x - hw * .72, y), (x + hw * .72, y), (x + hw * .55, y + hw * 1.0), (x, y + hw * 1.55), (x - hw * .55, y + hw * 1.0)], INK, 0.0)
        cv.stroke(np.array([(x - hw * .7, y), (x + hw * .7, y)]), .42, CREAM, .35)
    else:
        cv.disc((x, top), hw + ink, INK, 0.0, ry=hw * .42 + ink); cv.disc((x, top), hw, GOLD_L, .3, ry=hw * .42); cv.disc((x, top - .15), hw * .68, INK, 0.0, ry=hw * .24)


def mouth(cv, c, s=1.0):
    cx, cy = c; P = lambda pts: np.asarray(pts, float) * s + [cx, cy]  # noqa: E731
    top = [(-33, 3), (-25, 14), (-14, 23.5), (-6, 25.5), (0, 22.0)]; bot = [(-33, 3), (-29, -9), (-19, -22), (-8, -28.5), (0, -29.5)]
    half = np.vstack([curve(top, 40), ]); hb = curve(bot, 40)
    outer = np.vstack([half, (half * [-1, 1])[::-1], (hb * [-1, 1])[1:], hb[::-1]])
    it = curve([(-26.5, 2.5), (-19, 9.5), (-10, 15.0), (0, 14.4)], 30); ib = curve([(-26.5, 2.5), (-22, -8), (-13, -17.0), (0, -19.6)], 30)
    inner = np.vstack([it, (it * [-1, 1])[::-1], (ib * [-1, 1])[1:], ib[::-1]])
    cv.outline(P(outer), 2.0 * s, INK); cv.poly(P(outer), '#1c0606', -.3)
    # the throat: a hot furnace glow low in the mouth
    cv.disc(P((0, -4.0)), 13.0 * s, '#3a0a08', -.35, ry=9.0 * s); cv.disc(P((0, -4.5)), 8.0 * s, '#7d1a0c', -.35, ry=5.4 * s); cv.disc(P((0, -5.0)), 4.0 * s, '#e07a1f', -.35, ry=2.6 * s)
    iy = lambda x, up: np.interp(abs(x), np.abs((it if up else ib)[::-1, 0]), (it if up else ib)[::-1, 1])  # noqa: E731
    for x, L, hw in ((-21.5, 8.0, 2.4), (21.5, 8.0, 2.4), (-15.9, 13.0, 2.75), (15.9, 13.0, 2.75), (-9.6, 16.6, 3.05), (9.6, 16.6, 3.05), (-3.2, 19.2, 3.1), (3.2, 19.2, 3.1)):
        t = iy(x, True); pipe(cv, cx + x * s, cy + (t + 1.2) * s, cy + (t - L) * s, hw * s, True)
    for x, L, hw in ((-15.8, 5.6, 2.6), (15.8, 5.6, 2.6), (-9.6, 7.6, 2.95), (9.6, 7.6, 2.95), (-3.2, 9.4, 3.05), (3.2, 9.4, 3.05)):
        b = iy(x, False); pipe(cv, cx + x * s, cy + (b + L) * s, cy + (b - 1.0) * s, hw * s, False)
    ring = np.vstack([outer, outer[:1], inner[:1], inner[::-1]]); cv.poly(P(ring), RED, .35)
    # lips: dark under-roll, then hot highlights
    lo = curve([(-27, -9), (-18, -19.5), (-8, -24.6), (0, -25.4), (8, -24.6), (18, -19.5), (27, -9)], 80); cv.stroke(P(lo + [0, -1.6]), np.array([.3, 1.7, 2.0, 1.7, .3]) * s, RED_D, .3)
    cv.stroke(P(curve([(-15, -20.2), (-8, -23.0), (0, -23.7), (6, -23.2)], 40)), np.array([.2, 1.5, 1.7, .2]) * s, RED_L, .5)
    cv.stroke(P(curve([(-11, -21.6), (-6, -23.0), (-1, -23.3)], 24)), np.array([.1, .7, .1]) * s, CREAM, .52)
    for sg in (-1, 1):
        cv.stroke(P(curve([(sg * 26, 8.0), (sg * 17, 16.5), (sg * 8, 20.6), (sg * 3, 19.4)], 40)), np.array([.2, 1.5, 1.6, .3]) * s, RED_L, .5)
        cv.stroke(P(curve([(sg * 20, 15.2), (sg * 13, 19.4), (sg * 8, 21.2)], 24)), np.array([.1, .7, .1]) * s, CREAM, .52)
    cv.outline(P(inner), .85 * s, INK, 0.0)


@lru_cache(1)
def stock_art():
    cv = Illus(-330.0, -72.0, 270.0, 144.0, ppm=12)
    # scrolls toward the wrist and into the butt corners
    scroll(cv, (-200, 6), (-180, 22), (-160, 30), (-142, 26), 7.0, -1.35, 2.7, leaves=((.3, 1, 11), (.55, -1, 10), (.8, 1, 8)))
    scroll(cv, (-198, -6), (-184, -14), (-168, -12), (-156, -2), 5.6, 1.4, 2.3, leaves=((.35, -1, 8), (.7, -1, 7)))
    scroll(cv, (-136, 27), (-122, 34), (-112, 34), (-103, 29), 5.2, -1.3, 1.9, leaves=((.4, 1, 6), (.6, -1, 7)), taper=True)
    scroll(cv, (-140, 10), (-124, 14), (-114, 16), (-100, 12), 4.2, -1.2, 1.7, leaves=((.4, -1, 6),), taper=True)
    scroll(cv, (-268, 38), (-282, 50), (-292, 50), (-300, 43), 5.5, 1.3, 2.0, leaves=((.5, -1, 7),))
    scroll(cv, (-268, -38), (-280, -51), (-292, -53), (-301, -46), 5.5, -1.3, 2.0, leaves=((.5, 1, 7),))
    scroll(cv, (-212, -36), (-204, -34), (-196, -28), (-190, -22), 3.4, 1.2, 1.5, leaves=((.5, -1, 5),))
    # medallion: gold rope ring, sun rays, the mouth
    cv.disc(C0, R0 + 1.6, INK); cv.disc(C0, R0, GOLD, .35); cv.disc(C0, R0 - 1.0, GOLD_L, .45); cv.disc(C0, R0 - 2.4, GOLD_D, .3); cv.disc(C0, R0 - 4.2, INK, .1); cv.disc(C0, R0 - 5.2, CREAM, .1)
    n = 18
    for k in range(n):
        a = np.radians(np.array([k - .28, k + .28]) * 360 / n + 5); ray = np.stack([np.cos(a), np.sin(a)], 1) * (R0 - 5.2)
        arc = np.radians(np.linspace(k - .28, k + .28, 6) * 360 / n + 5); cv.poly(np.vstack([[0, 0], np.stack([np.cos(arc), np.sin(arc)], 1) * (R0 - 5.2)]) + C0, RED if k % 2 else '#7f1013', .1)
    mouth(cv, (C0[0], C0[1] + 1.5), 1.03)
    return cv


@lru_cache(1)
def boiler_art():
    """A gilt flourish for the boiler's two flank panels: u = z, v = mm round the shell from the flank's midline."""
    cv = Illus(-52.0, -30.0, 60.0, 60.0, ppm=12); kw = dict(ink='#0b0b0c', lw=.6)
    for sg in (1, -1):
        for d in (1, -1):
            scroll(cv, (-24, 0), (-24 + 8 * d, .6 * sg), (-24 + 17 * d, 5 * sg), (-24 + 15 * d, 14 * sg), 4.2, 1.35 * sg * d, 1.2, leaves=((.4, sg * d, 6), (.75, -sg * d, 4)), **kw)
    cv.poly([(-24, 7), (-20.4, 0), (-24, -7), (-27.6, 0)], GOLD_D); cv.poly([(-24, 5.6), (-21.3, 0), (-24, -5.6), (-26.7, 0)], RED_L)
    return cv


if __name__ == '__main__':
    import sys
    stock_art().preview(scale=.6).save(sys.argv[1] + '/art-stock.png'); boiler_art().preview('#141416', 1.0).save(sys.argv[1] + '/art-boiler.png')

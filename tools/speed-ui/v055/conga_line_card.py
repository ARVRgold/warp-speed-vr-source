"""The track card of CONGA LINE (768 x 512), printed by the same press as the other track posters (tools/speed-ui/v030/scenes.py). Picture only, no lettering.
Usage: /home/you/miniconda3/envs/warp_art/bin/python conga_line_card.py <out.png>"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "v030"))
import scenes                                                                # noqa: E402
from scenes import *                                                         # noqa: E402,F401,F403

scenes.INKS["conga_line"] = ("nerve", "orange")                              # violet night, orange evening: a pair no other track uses


def house(a, x, w, top, lean, seed, face=None, hat=False):
    """A house that dances: it leans, there is a party behind every window."""
    with a.group("translate(%s 520) skewX(%s)" % (f(x), f(lean))):
        h = 520 - top; a.rect(0, -h, w, h + 40, K, W, 9); a.rect(-6, -h - 8, w + 12, 16, K, W, 5); n = max(2, int(w // 40)); cw = w / n; r0 = 0
        if face:
            r0 = 2
            for m in (0, 1):
                ex = w * (.29 + .42 * m); a.path("M%s %sA%s %s 0 0 1 %s %sZ" % (f(ex - w * .15), f(-h + 72), f(w * .15), f(w * .22), f(ex + w * .15), f(-h + 72)), G, W, 5); a.circle(ex + face * 5, -h + 60, 8, K); a.circle(ex + face * 5 - 3, -h + 57, 2.6, W)
            q = "M%s %sQ%s %s %s %sZ" % (f(w * .2), f(-h + 92), f(w * .5), f(-h + 142), f(w * .8), f(-h + 92)); a.path(q, W, K, 4); [a.line(w * (.3 + .1 * i), -h + 92, w * (.3 + .1 * i), -h + 114 - 3 * abs(i - 2), K, 3.4) for i in range(5)]
        for r in range(r0, int(h // 50)):
            for c in range(n):
                wx, wy = c * cw + cw * .2, -h + 18 + r * 50 + (14 if face else 0); ww, wh = cw * .6, 34; on = (r * 7 + c * 5 + seed) % 5
                if on == 0:
                    a.rect(wx, wy, ww, wh, K, W, 3); continue
                a.rect(wx, wy, ww, wh, (G, W, C, G)[on - 1]); mx = wx + ww / 2; s = 1 if (r + c + seed) % 2 else -1       # a dancer
                a.circle(mx + 2 * s, wy + 10, 4.2, K); a.brush([(mx + 2 * s, wy + 12), (mx - s, wy + 22), (mx + 3 * s, wy + 34)], [5, 7, 4], K); a.brush([(mx, wy + 17), (mx + 7 * s, wy + 9)], [4, 2.5], K); a.brush([(mx, wy + 17), (mx - 6 * s, wy + 21)], [4, 2.5], K)
        if hat:
            a.rect(-w * .12, -h - 22, w * 1.24, 15, K, W, 6, 6); a.path("M%s %sL%s %sL%s %sL%s %sZ" % (f(w * .16), f(-h - 20), f(w * .10), f(-h - 78), f(w * .90), f(-h - 78), f(w * .84), f(-h - 20)), G, K, 7); a.rect(w * .15, -h - 38, w * .7, 13, K)


def palm_(a, x, y, s, rot, m):
    """His open hand, palm to the front; m = -1 for the left one of the picture."""
    with a.group("translate(%s %s) rotate(%s) scale(%s %s)" % (f(x), f(y), f(rot), f(s * m), f(s))):
        fing = (((-42, -30), (-66, -92), (-70, -122)), ((-15, -42), (-22, -118), (-22, -150)), ((14, -42), (24, -114), (28, -144)), ((40, -28), (62, -84), (70, -110)), ((46, 18), (92, 0), (112, -16)))
        for w, col in ((46, K), (37, W), (30, K)):
            [a.path("M%d %dQ%d %d %d %d" % (p[0] + p[1] + p[2]), None, col, w) for p in fing]
        a.path("M-54 -34Q0 -60 52 -32Q66 20 42 56L-44 56Q-66 14 -54 -34Z", G, W, 14); a.path("M-54 -34Q0 -60 52 -32Q66 20 42 56L-44 56Q-66 14 -54 -34Z", G, K, 8)
        for p in fing:
            a.path("M%d %dQ%d %d %d %d" % (p[0] + p[1] + p[2]), None, G, 24); (x1, y1), (x2, y2) = p[1], p[2]; dx, dy = x2 - x1, y2 - y1; q = math.hypot(dx, dy); nx, ny = -dy / q * 12, dx / q * 12
            for u in (-.6, .1): cx, cy = x1 + dx * u, y1 + dy * u; a.line(cx - nx, cy - ny, cx + nx, cy + ny, K, 5)
            a.circle(x2, y2, 9, W)
        a.oval(-4, 6, 27, 23, None, K, 5); a.oval(-4, 6, 13, 10, W, K, 4)


def bongo(a, x, y, s, mood):
    """A water tower that has become a drum, and likes it."""
    with a.group("translate(%s %s) scale(%s)" % (f(x), f(y), f(s))):
        for lx in (-58, -20, 20, 58): a.line(lx, 96, lx * 1.28, 190, W, 15); a.line(lx, 96, lx * 1.28, 190, K, 8)
        d = "M-86 0L-70 112Q0 134 70 112L86 0Z"; a.path(d, G, W, 16); a.path(d, G, K, 8); a.path("M-80 44Q0 66 80 44L78 58Q0 80 -78 58Z", K)
        a.oval(0, 0, 88, 25, W, K, 9); a.oval(0, 1, 56, 14, None, K, 4)
        for i in range(9): t = math.pi * (i + .5) / 9; a.circle(math.cos(t) * 88, 6 + math.sin(t) * 25, 6, W, K, 4)
        for m in (-1, 1): a.circle(m * 25, 40, 14, W, K, 6); a.circle(m * 25 + 4 * mood, 42, 6, K)
        a.path("M-32 74Q0 %d 32 74Z" % (120 if mood > 0 else 112), W, K, 6); [a.line(q, 76, q, 90, K, 4) for q in (-12, 2, 16)]


def cab(a, x, y, s, rot, col=G):
    """A taxi from the front, hands on the one before."""
    with a.group("translate(%s %s) rotate(%s) scale(%s)" % (f(x), f(y), f(rot), f(s))):
        d = "M-52 40L-56 4L-40 -8L-30 -46L30 -46L40 -8L56 4L52 40Z"; [a.rect(m * 42 - 11, 30, 22, 24, K, W, 6, 5) for m in (-1, 1)]; a.path(d, col, W, 17); a.path(d, col, K, 8); a.path("M-32 -10L-25 -38L25 -38L32 -10Z", K)
        for m in (-1, 1): a.circle(m * 13, -22, 10.5, W, K, 3); a.circle(m * 13 + 2, -20, 5, K); a.circle(m * 43, 10, 7, W, K, 4)
        a.path("M-28 10Q0 18 28 10Q22 34 0 34Q-22 34 -28 10Z", W, K, 5); [a.line(q, 13, q, 31, K, 3.4) for q in (-14, 0, 14)]; a.rect(-14, -58, 28, 11, W, K, 5)


def conga_line():
    # the king himself, as tall as the houses, winking; the town as his drum kit, the taxis in line
    a = Art(768, 512, 171); a.bg(C); a.bg(a.rad(384, 250, 520, (0, kc(0)), (.36, kc(.05)), (1, kc(.92)))); a.rays(384, 214, 720, 28, G, .40, 4, 150); a.rays(384, 214, 720, 28, kc(.55), .16, 4, 150)
    for x, w, top, lean, sd, fc, ht in ((-34, 96, 160, 3, 1, None, True), (44, 92, 262, -4, 3, 1, False), (712, 100, 146, -4, 2, None, False), (624, 96, 236, 4, 5, -1, True)): house(a, x, w, top, lean, sd, fc, ht)
    # paper chains from roof to roof
    for x0, y0, x1, y1, sag in ((-10, 66, 250, 14, 34), (520, 12, 790, 60, 36)):
        P = lambda t: (x0 + (x1 - x0) * t, y0 + (y1 - y0) * t + sag * 4 * t * (1 - t)); a.path("M" + "L".join("%s %s" % (f(P(i / 12)[0]), f(P(i / 12)[1])) for i in range(13)), None, K, 6)      # noqa: E731
        for i in range(7): p = P((i + .5) / 7); a.oval(p[0], p[1] + 17, 9, 14, (G, W)[i % 2], K, 5)
    # shoulders, arms up
    a.path("M196 540Q190 372 300 330L468 330Q578 372 572 540Z", K, W, 13); a.path("M206 540Q202 384 304 342L464 342Q566 384 562 540Z", a.rad(384, 420, 210, (0, kc(.1)), (1, kc(.9))))
    for m in (-1, 1):
        p = [(384 + m * 150, 420), (384 + m * 226, 356), (384 + m * 214, 250)]; a.brush(p, [92, 82, 60], K, W, 9); a.brush(p, [72, 62, 44], C)
        for i in range(4): y = 268 + i * 24; a.line(384 + m * 196, y, 384 + m * (242 + i * 3), y + 4, K, 6)
    palm_(a, 168, 206, .98, -10, -1); palm_(a, 600, 206, .98, 10, 1)
    # head: ears, cheeks, the snout, one eye shut
    for m in (-1, 1): a.circle(384 + m * 140, 180, 32, K, W, 10); a.circle(384 + m * 140, 180, 24, G); a.circle(384 + m * 143, 180, 11, C, K, 5)
    face = "M280 170Q276 92 384 88Q492 92 488 170Q520 214 496 268Q470 338 384 340Q298 338 272 268Q248 214 280 170Z"; fur = [(384 + (141 if i % 2 else 128) * math.cos(math.pi * i / 26), 214 + (148 if i % 2 else 135) * math.sin(math.pi * i / 26)) for i in range(52)]      # knitted fur, orange with violet stitches; black only as a line
    a.poly(fur, W, W, 18); a.poly(fur, G, K, 8); a.path(face, W, K, 8)
    cap = "M282 168Q278 96 384 92Q490 96 486 168Q452 128 420 150Q384 170 348 150Q316 128 282 168Z"; a.path(cap, G, K, 8)
    with a.clip(cap):
        for y in (112, 132): a.path("M" + "L".join("%s %s" % (f(284 + 10 * i), f(y + (5 if i % 2 else -5) + abs(i - 10) ** 2 * .16)) for i in range(21)), None, C, 7)
    a.circle(338, 178, 33, W, K, 9); a.circle(344, 182, 18, G, K, 5); a.circle(345, 183, 8.5, K); a.circle(337, 174, 5.5, W); a.brush([(300, 142), (334, 126), (372, 146)], [5, 16, 5], K)
    a.path("M400 182Q430 146 466 182Q432 204 400 182Z", C, K, 9); a.brush([(396, 184), (432, 200), (470, 182)], [4, 11, 4], K); [a.line(x, y, x + dx, y + 14, K, 5) for x, y, dx in ((410, 192, -6), (432, 199, 0), (454, 193, 6))]; a.brush([(396, 146), (432, 134), (470, 150)], [5, 15, 4], K)
    a.path("M336 226Q338 198 384 198Q430 198 432 226Q430 256 384 256Q338 256 336 226Z", C, K, 9); [a.oval(384 + m * 22, 230, 11, 8, K) for m in (-1, 1)]; a.oval(364, 210, 14, 5, W)
    [a.circle(384 + m * 92, 252, 17, G) for m in (-1, 1)]
    grin = "M300 270Q384 292 468 270Q456 326 384 328Q312 326 300 270Z"; a.path(grin, K, K, 8)
    with a.clip(grin):
        for i in range(8): x = 306 + i * 20; a.rect(x, 268 + 9 * math.sin(math.pi * (i + .5) / 8), 17, 25 + (i % 3 == 1) * 4, W, K, 3, 3)
    # a drum for a hat, a bow tie
    a.path("M318 92L304 22Q384 6 464 22L450 92Q384 108 318 92Z", G, W, 15); a.path("M318 92L304 22Q384 6 464 22L450 92Q384 108 318 92Z", G, K, 8); a.path("M308 42Q384 58 460 42L457 56Q384 72 311 56Z", K); a.oval(384, 20, 82, 13, W, K, 7); [a.path("M%d 62L%d 88L%d 88Z" % (x, x - 11, x + 11), W, K, 4) for x in (340, 370, 400, 430)]
    for m in (-1, 1): a.path("M384 360L%d 330Q%d 362 %d 396Z" % (384 + m * 72, 384 + m * 86, 384 + m * 72), G, K, 9); [a.circle(384 + m * x, y, 5, W) for x, y in ((40, 352), (58, 366), (42, 372))]
    a.circle(384, 361, 15, W, K, 8)
    # his kit
    bongo(a, 246, 372, .80, 1); bongo(a, 522, 372, .80, -1)
    # the lap and the taxis on it
    a.road([(384, 400), (410, 430), (300, 470), (420, 560)], [16, 34, 70, 120], K, W, G, .06, .06)
    cab(a, 404, 418, .46, 5, W); cab(a, 350, 442, .66, -8); cab(a, 402, 480, .92, 7, W)
    # guests, arms up
    for i, x in enumerate((22, 74, 128, 636, 690, 744)):
        y = 474 - (i * 37 % 17)
        for m, ex, ey in ((-1, -22, -40 - i % 3 * 6), (1, 22, -44 + i % 2 * 10)):
            a.path("M%d %dL%d %d" % (x + m * 11, y + 24, x + ex, y + ey), None, W, 18); a.path("M%d %dL%d %d" % (x + m * 11, y + 24, x + ex, y + ey), None, K, 9); a.circle(x + ex, y + ey, 8, (G, W, C)[(i + m) % 3], K, 5)
        a.path("M%d 530L%d %dL%d %dL%d 530Z" % (x - 24, x - 16, y + 18, x + 16, y + 18, x + 24), K, W, 6); a.circle(x, y, 17, W, K, 7); a.poly([(x - 13, y - 12), (x + 13, y - 12), (x + 2, y - 38)], (G, C)[i % 2], K, 5)
        for m in (-1, 1): a.circle(x + m * 6, y - 1, 2.8, K)
        a.path("M%d %dQ%d %d %d %dZ" % (x - 8, y + 5, x, y + 17, x + 8, y + 5), K)
    for i in range(26):
        x, y = a.r.uniform(120, 650), a.r.uniform(40, 330); c, s_ = math.cos(i * 1.7) * 8, math.sin(i * 1.7) * 8
        if abs(x - 384) > 130: a.poly([(x - c, y - s_), (x + s_, y - c), (x + c, y + s_), (x - s_, y + c)], (G, W, K)[i % 3], K if i % 3 != 2 else W, 4)
    return a


scenes.conga_line = conga_line
if __name__ == "__main__":
    from PIL import Image
    import numpy as np
    q = make("tracks", "conga_line"); q = q if isinstance(q, Image.Image) else Image.fromarray(np.uint8(np.clip(q, 0, 255) if q.dtype != np.float32 or q.max() > 2 else q * 255)); q.save(sys.argv[1], optimize=True); print(q.size, os.path.getsize(sys.argv[1]))

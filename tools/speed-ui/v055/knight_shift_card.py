"""The track card of KNIGHT SHIFT (768 x 512), printed by the same press as the other track posters (tools/speed-ui/v030/scenes.py). Picture only, no lettering.
Usage: /home/you/miniconda3/envs/warp_art/bin/python knight_shift_card.py <out.png>"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "v030"))
import scenes                                                                # noqa: E402
from scenes import *                                                         # noqa: E402,F401,F403
from zine import INK, rgb                                                    # noqa: E402

INK["night"] = rgb(0x4C6BFF)                                                 # the blue of a castle after midnight, the one ink no other card uses
scenes.INKS["knight_shift"] = ("night", "orange")


def merlons(a, x, y, w, n, h=22, fill=K, line=W):
    """Battlements on a wall: n teeth from x to x + w, their feet at y."""
    p = w / (2 * n - 1)
    for i in range(n): a.rect(x + 2 * p * i, y - h, p, h + 4, fill, line, 6)


def amp_tower(a, x, y, w, h, cones, fill=K):
    """A tower that is a stack of loudspeakers, y = its foot."""
    merlons(a, x - w / 2, y - h, w, 4, 24, fill); a.rect(x - w / 2, y - h, w, h, fill, W, 9, 3); a.rect(x - w / 2 + 10, y - h + 12, w - 20, 20, G, K, 5, 3)
    for i in range(5): a.circle(x - w / 2 + 23 + i * (w - 46) / 4, y - h + 22, 5, K)
    r = (h - 48) / cones / 2 - 4
    for i in range(cones):
        cy = y - h + 46 + (2 * i + 1) * (r + 4); a.circle(x, cy, r, C, W, 5); a.circle(x, cy, r * .66, K, W, 4); a.circle(x, cy, r * .26, G, W, 4)


def neck_tower(a, x, y, w, h):
    """A tower that is the neck of a guitar, its head with horns and pegs above the roofs; y = its foot."""
    a.poly([(x - w * .42, y - h), (x + w * .42, y - h), (x + w * .5, y), (x - w * .5, y)], K, W, 9)
    for i in range(9): q = y - h + 16 + i * (13 + i * 2.4); a.line(x - w * .40, q, x + w * .40, q, G, 4)
    for q in (.24, .48, .76): a.circle(x, y - h * (1 - q), 5.5, W)
    d = "M%s %sL%s %sL%s %sL%s %sL%s %sL%s %sL%s %sL%s %sL%s %sZ" % tuple(f(v) for px, py in ((-.42, 0), (.42, 0), (.74, -.75), (1.30, -2.05), (.52, -1.72), (0, -2.35), (-.52, -1.72), (-1.30, -2.05), (-.74, -.75)) for v in (x + px * w, y - h + py * w))
    for m in (-1, 1):
        for i in range(3): px, py = x + m * w * (.74 + .20 * i), y - h - w * (.46 + .46 * i); a.line(x + m * w * .4, py, px + m * 9, py, W, 9); a.line(x + m * w * .4, py, px + m * 9, py, K, 4); a.oval(px + m * 16, py, 9, 7, G, K, 4)
    a.path(d, G, K, 22); a.path(d, G, W, 9); a.path(d, G, K, 5)
    for m in (-1, 1):
        for i in range(3): a.circle(x + m * w * (.26 + .07 * i), y - h - w * (.46 + .46 * i), 4.5, K)


def note(a, x, y, s, rot=0, two=False, fill=W):
    """A note that flies about the towers like a bat."""
    with a.group("translate(%s %s) rotate(%s) scale(%s)" % (f(x), f(y), f(rot), f(s))):
        for col, sw in ((K, 9), (fill, 0)):
            a.oval(-10, 20, 12, 8.5, col, col, sw, -18); a.line(0, 18, 0, -30, col, 6 + sw)
            if two: a.oval(26, 14, 12, 8.5, col, col, sw, -18); a.line(36, 12, 36, -36, col, 6 + sw); a.poly([(-2, -34), (38, -40), (38, -26), (-2, -20)], col, col, sw)
            else: a.path("M0 -32Q22 -18 14 4Q14 -12 0 -16Z", col, col, sw)


def dragon(a):
    """She flies the lap with you: body, one wing up, one wing back, a scarf of smoke."""
    a.brush([(590, 66), (640, 42), (690, 62), (732, 40), (790, 50)], [38, 44, 32, 18, 4], K, W, 9)
    for d in ("M628 52Q604 -8 648 -30Q650 -4 676 -22Q674 6 702 -4Q690 28 668 50Z", "M640 66Q618 122 650 158Q654 132 678 146Q676 120 702 122Q692 90 668 66Z"): a.path(d, G, K, 20); a.path(d, G, W, 8); a.path(d, G, K, 5)
    a.path("M632 40Q638 6 648 -20M648 44Q664 14 676 -14M642 78Q640 116 650 146M654 74Q668 100 678 134", None, K, 4)
    a.brush([(590, 66), (640, 42), (690, 62), (732, 40), (790, 50)], [38, 44, 32, 18, 4], K)
    head = "M600 42Q566 30 548 46L506 62Q492 72 508 82L548 84L516 96Q520 106 548 104Q590 104 606 84Z"; a.path(head, K, W, 9); a.path("M512 76L552 80L518 92Z", G); a.circle(504, 68, 3.4, W)
    for q in ((520, 78, 526, 88), (534, 79, 539, 89)): a.poly([(q[0], q[1]), (q[0] + 9, q[1] + 1), (q[2], q[3])], W)
    a.path("M586 36Q606 10 634 10Q618 24 612 42Z", W, K, 5); eye(a, 562, 56, 13, 8, 8, W, G, (1, 1))
    for i in range(5): a.path("M%d %dl10 -17l11 15Z" % (646 + i * 22, (30, 38, 46, 40, 34)[i]), W, K, 4)


def knight_shift():
    # the gate of the castle is a helmet, and the lap runs in through its mouth; the moon behind it is the skin of a drum
    a = Art(768, 512, 150); a.bg(C); a.bg(a.lin(0, 0, 0, 512, (0, kc(.82)), (.42, kc(.32)), (.8, kc(.10)), (1, kc(.7)))); a.rays(384, 214, 900, 28, kc(.72), .40, 4, 180)
    a.circle(384, 176, 196, K); a.circle(384, 176, 188, G); a.circle(384, 176, 172, W, K, 6)
    for i in range(16): p = pol(384, 176, 180, i * 22.5 + 11); a.circle(p[0], p[1], 5, K)
    for x, y, r in ((276, 66, 17), (322, 42, 9), (470, 44, 13), (506, 96, 20), (258, 118, 9)): a.circle(x, y, r, g(.45), K, 4)
    # towers on both sides, strings from the guitar's head down to the bridge
    neck_tower(a, 74, 470, 56, 280); amp_tower(a, 190, 408, 100, 134, 1); amp_tower(a, 580, 408, 104, 142, 1); neck_tower(a, 706, 476, 50, 216)
    a.path("M-20 402L250 402L250 540L-20 540Z", K, W, 8); a.path("M520 402L790 402L790 540L520 540Z", K, W, 8); merlons(a, -14, 402, 250, 7, 20); merlons(a, 532, 402, 250, 7, 20)
    a.hatch(6, 446, 238, 446, 15, 26, 0, 4, W); a.hatch(536, 446, 760, 446, 15, 26, 0, 4, W); a.hatch(-6, 474, 226, 474, 13, 26, 0, 4, W); a.hatch(556, 474, 770, 474, 13, 26, 0, 4, W)
    a.raw('<g transform="translate(384 436) scale(.87) translate(-384 -436)">')
    # horns
    for m in (-1, 1):
        P = [(384 + m * 128, 176), (384 + m * 206, 158), (384 + m * 250, 88), (384 + m * 232, 6)]; a.brush(P, [70, 60, 40, 4], K, K, 18); a.brush(P, [70, 60, 40, 4], W, K, 7)
        for x, y, w, r in ((168, 172, 66, -8), (216, 140, 52, -52), (243, 88, 38, -76)): a.rect(384 + m * x - 7, y - w / 2, 14, w, G, K, 5, 3, m * r)
    # the crest: red bristles, then the skull cap
    for i in range(9): q = -36 + i * 9; p, r = pol(384, 150, 104, q * 1.1 - 90), pol(384, 150, 152 + (i % 2) * 14, q * 1.35 - 90); a.brush([p, r], [25, 9], G, K, 6)
    helm = "M226 236Q216 74 384 58Q552 74 542 236L536 430L232 430Z"; a.path(helm, K, K, 26); a.path(helm, C, W, 13); a.path(helm, C, K, 7); a.path(helm, a.rad(330, 130, 330, (0, kc(0)), (.45, kc(.12)), (1, kc(.9))))
    # the slit, with somebody in it
    slit = "M246 176Q312 160 372 196L396 196Q456 160 522 176L516 232Q456 246 402 236L366 236Q312 246 252 232Z"; a.path(slit, K, W, 15); a.path(slit, K)
    eye(a, 312, 206, 36, 19, 9, G, W, (6, 0)); eye(a, 456, 206, -36, 19, -9, G, W, (6, 0))
    for m in (-1, 1): a.brush([(384 + m * 8, 176), (384 + m * 70, 142), (384 + m * 146, 158)], [16, 30, 8], G, K, 7)
    a.path("M370 62L398 62L402 300L366 300Z", G, K, 7); [a.circle(384, 82 + i * 30, 4.4, K) for i in range(7)]
    # breathing holes, rivets
    for m in (-1, 1):
        for i in range(3):
            for j in range(3): a.circle(384 + m * (112 + j * 17), 268 + i * 19 + j * 4, 5.4, K)
        for i in range(4): a.circle(384 + m * 144, 340 + i * 24, 4.6, W, K, 4)
    # the mouth: a gate with its bars half way up, torch light inside
    mouth = "M296 436L296 350Q298 262 384 258Q470 262 472 350L472 436Z"; a.path(mouth, G, K, 30); a.path(mouth, G, W, 13); a.path(mouth, G, K, 6); a.path(mouth, a.rad(384, 372, 130, (0, kg(0)), (.42, kg(.10)), (.8, kg(.8)), (1, K)))
    with a.clip(mouth):
        for i, r in enumerate((74, 54, 36)): a.path("M%d 440L%d 362A%d %d 0 0 1 %d 362L%d 440" % (384 - r, 384 - r, r, r, 384 + r, 384 + r), None, K, 6 - i)
    a.raw("</g>")
    # the lap
    a.road([(-90, 560), (120, 520), (300, 486), (380, 440), (386, 404), (384, 372)], [150, 126, 92, 56, 34, 18], K, W, G, .05, .05, per=20)
    a.raw('<g transform="translate(384 436) scale(.87) translate(-384 -436)">')
    with a.clip(mouth):
        for i in range(7): x = 306 + i * 26; a.line(x, 250, x, 330 + (i % 2) * 8, W, 13); a.line(x, 250, x, 330 + (i % 2) * 8, K, 7); a.poly([(x - 9, 326 + (i % 2) * 8), (x + 9, 326 + (i % 2) * 8), (x, 354 + (i % 2) * 8)], G, K, 5)
        for y in (284, 312): a.line(290, y, 480, y, W, 11); a.line(290, y, 480, y, K, 6)
    a.raw("</g>")
    for x in (128, 648):                                                     # torches on the wall
        a.line(x, 420, x, 360, W, 17); a.line(x, 420, x, 360, K, 9); a.path("M%d 366Q%d 340 %d 322Q%d 312 %d 292Q%d 316 %d 330Q%d 346 %d 366Z" % (x - 15, x - 26, x - 10, x - 6, x + 3, x + 6, x + 17, x + 25, x + 15), G, K, 16); a.path("M%d 366Q%d 340 %d 322Q%d 312 %d 292Q%d 316 %d 330Q%d 346 %d 366Z" % (x - 15, x - 26, x - 10, x - 6, x + 3, x + 6, x + 17, x + 25, x + 15), G, W, 6); a.path("M%d 364Q%d 350 %d 334Q%d 350 %d 364Z" % (x - 7, x - 10, x + 2, x + 12, x + 8), W)
    
    with a.group("translate(78 4) scale(.94)"): dragon(a)
    note(a, 156, 62, .9, -14, True); note(a, 628, 196, .8, 10, True); note(a, 26, 58, .8, 16)
    flyer(a, 196, 462, .86, -4, hot=G)
    return a


scenes.knight_shift = knight_shift
if __name__ == "__main__":
    from PIL import Image
    import numpy as np
    q = make("tracks", "knight_shift"); q = q if isinstance(q, Image.Image) else Image.fromarray(np.uint8(np.clip(q, 0, 255) if q.dtype != np.float32 or q.max() > 2 else q * 255)); q.save(sys.argv[1], optimize=True); print(q.size, q.mode, os.path.getsize(sys.argv[1]))

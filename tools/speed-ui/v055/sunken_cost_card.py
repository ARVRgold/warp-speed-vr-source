"""The track card of SUNKEN COST (768 x 512), printed by the same press as the other track posters (tools/speed-ui/v030/scenes.py). Picture only, no lettering.
Usage: /home/you/miniconda3/envs/warp_art/bin/python sunken_cost_card.py <out.png>"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "v030"))
import scenes                                                                # noqa: E402
from scenes import *                                                         # noqa: E402,F401,F403
from zine import INK, rgb                                                    # noqa: E402

INK["sea"] = rgb(0x14C8B4)                                                   # deep water, the one ink no other card uses
scenes.INKS["sunken_cost"] = ("sea", "pink")


def jelly(a, x, y, s, rot=0, hat=True, fill=W):
    """A jellyfish in evening dress."""
    with a.group("translate(%s %s) rotate(%s) scale(%s)" % (f(x), f(y), f(rot), f(s))):
        for i in range(5):
            q = -32 + i * 16; a.brush([(q, 6), (q + 9, 34), (q - 7, 62), (q + 4, 92 - abs(i - 2) * 10)], [12, 11, 9, 4], K, W, 6); a.brush([(q, 6), (q + 9, 34), (q - 7, 62), (q + 4, 92 - abs(i - 2) * 10)], [7, 6, 4, 1], G if i % 2 else W)
        d = "M-52 8Q-56 -54 0 -58Q56 -54 52 8Q42 22 34 8Q24 22 17 8Q8 22 0 8Q-8 22 -17 8Q-24 22 -34 8Q-42 22 -52 8Z"; a.path(d, fill, K, 22); a.path(d, fill, W, 10); a.path(d, fill, K, 6)
        for m in (-1, 1): a.oval(m * 17, -20, 12, 14, W, K, 5); a.circle(m * 17 + 4, -17, 5.5, K)
        a.path("M-9 -2Q0 6 9 -2", None, K, 4.5)
        if hat: a.path("M-40 -56L40 -56L40 -66L24 -66L26 -108L-26 -108L-24 -66L-40 -66Z", K, W, 6); a.rect(-24, -78, 48, 11, G)


def sunken_cost():
    # the hungry one, wide open, with the lap going down his throat; the liner behind him, the band's guests in front
    a = Art(768, 512, 138); a.bg(C); a.bg(a.lin(0, 0, 0, 512, (0, kc(0)), (.45, kc(.22)), (1, kc(.95)))); a.rays(384, -160, 900, 26, W, .30, 3, 2)
    a.path("M-20 -20L790 -20L790 26Q700 44 620 26Q540 10 460 30Q380 48 300 28Q210 8 130 30Q60 46 -20 26Z", W)      # the surface, far up
    # the liner, nose down
    with a.group("translate(148 208) rotate(17) scale(.92)"):
        for i in range(3):
            x = -56 + i * 62; a.path("M%d -40L%d -104L%d -104L%d -40Z" % (x, x + 6, x + 40, x + 42), G, K, 22); a.path("M%d -40L%d -104L%d -104L%d -40Z" % (x, x + 6, x + 40, x + 42), G, W, 8); a.path("M%d -40L%d -104L%d -104L%d -40Z" % (x, x + 6, x + 40, x + 42), G, K, 5); a.rect(x + 4, -106, 38, 18, K)
        d = "M-190 -14L-178 -40L154 -40L176 -8L214 -8Q196 62 150 84L-150 84Q-186 60 -190 -14Z"; a.path(d, K, K, 22); a.path(d, K, W, 9)
        a.path("M-186 -2L210 -2L206 12L-186 12Z", W)
        for i in range(9): a.circle(-150 + i * 38, 36, 11, W if i % 3 else G, C, 4)
        a.path("M66 84L78 44L92 66L104 34L116 62L132 46L138 84Z", C, W, 5)
    # weeds of tape on both sides
    for x, h, s in ((20, 250, 1), (58, 180, -1), (726, 236, -1), (760, 300, 1), (690, 150, 1)):
        P = [(x, 540), (x + 18 * s, 540 - h * .3), (x - 16 * s, 540 - h * .62), (x + 10 * s, 540 - h)]; a.brush(P, [30, 28, 24, 5], K, W, 7); a.brush(P, [30, 28, 24, 5], K); a.brush(P, [5, 5, 4, 1], G)
    # him: brow, cheeks, fins
    for m in (-1, 1):
        d = "M%s 330Q%s 262 %s 238Q%s 292 %s 306Q%s 322 %s 352Q%s 358 %s 392Q%s 404 %s 388Z" % tuple(f(400 + m * q) for q in (196, 262, 312, 294, 330, 292, 322, 280, 292, 236, 190)); a.path(d, C, K, 22); a.path(d, C, W, 9); a.path(d, C, K, 6)
        for i in range(3): a.line(400 + m * 214, 330 + i * 18, 400 + m * (288 - i * 8), 292 + i * 40, K, 6)
    head = "M186 372Q168 196 284 150Q400 112 516 150Q632 196 614 372Q604 486 520 540L280 540Q196 486 186 372Z"; a.path(head, C, K, 30); a.path(head, C, W, 13); a.path(head, C, K, 7); a.path(head, a.rad(380, 220, 330, (0, kc(0)), (.5, kc(.08)), (1, kc(.85))))
    for x, y, r in ((236, 236, 9), (222, 268, 6), (566, 240, 8), (580, 272, 11), (556, 212, 5), (250, 206, 5)): a.circle(x, y, r, G, K, 4)
    # the mouth, and the club inside
    mouth = "M212 366Q220 268 400 262Q580 268 588 366Q584 480 500 532L300 532Q216 480 212 366Z"; a.path(mouth, G, K, 20); a.path(mouth, G, W, 8); a.path(mouth, a.rad(400, 380, 190, (0, kg(0)), (.40, kg(.12)), (.72, kg(.8)), (1, K)))
    with a.clip(mouth):
        for i, r in enumerate((150, 118, 90, 66)): a.path("M%d %dA%d %d 0 0 1 %d %d" % (400 - r, 400, r, r * .84, 400 + r, 400), None, W, 13 - i * 2); a.path("M%d %dA%d %d 0 0 1 %d %d" % (400 - r, 400, r, r * .84, 400 + r, 400), None, K, 3)
        a.path("M250 470Q400 372 550 470L590 560L210 560Z", G, K, 9)
    a.line(400, 268, 400, 316, W, 5); a.circle(400, 336, 25, W, K, 6)                                           # a mirror ball where others have a uvula
    for q in (-1, 0, 1): a.path("M%d 314Q%d 336 %d 358" % (400 + q * 9, 400 + q * 20, 400 + q * 9), None, K, 3); a.line(400 - 23 + abs(q) * 5, 336 + q * 11, 400 + 23 - abs(q) * 5, 336 + q * 11, K, 3)
    # the lap runs down his throat
    a.road([(-70, 470), (70, 506), (230, 500), (350, 452), (400, 404), (402, 374)], [128, 92, 62, 38, 22, 11], K, W, G, .05, .05, per=20)
    for i, (x, h) in enumerate(((236, 62), (274, 88), (318, 66), (362, 50), (438, 50), (482, 66), (526, 88), (564, 62))):      # teeth
        y = 366 - 100 * (1 - ((x - 400) / 190) ** 2) ** .5 + 2; w = 19 if h > 55 else 15; a.poly([(x - w, y - 6), (x + w, y - 6), (x + (400 - x) * .05, y + h)], W, K, 7)
    for x, h in ((252, 58), (300, 78), (500, 78), (548, 58)):
        y = 452 + 74 * (1 - ((x - 400) / 190) ** 2) ** .5; a.poly([(x - 18, y + 8), (x + 18, y + 8), (x + (400 - x) * .06, y - h)], W, K, 7)
    # eyes: he smiles like an agent
    for m in (-1, 1):
        x = 400 + m * 96; a.circle(x, 178, 56, W, K, 24); a.circle(x, 178, 56, W, W, 9); a.circle(x, 178, 54, W, K, 7); a.circle(x - m * 12, 190, 31, G, K, 7); a.circle(x - m * 14, 192, 15, K); a.circle(x - m * 14 - 9, 180, 7, W)
        d = "M%s 176Q%s 114 %s 120Q%s 126 %s 188Q%s 158 %s 176Z" % tuple(f(400 + m * q) for q in (36, 58, 98, 146, 156, 96, 36)); a.path(d, K, W, 6); a.path(d, C, K, 7)
        for i in range(3): a.circle(400 + m * (24 + i * 2), 232 - 10 * i, 4, K)
    # the lure is a microphone
    a.path("M400 138Q396 36 476 28Q566 22 596 64", None, K, 24); a.path("M400 138Q396 36 476 28Q566 22 596 64", None, W, 13); a.path("M400 138Q396 36 476 28Q566 22 596 64", None, K, 5)
    a.burst(606, 104, 50, 84, 14, W, K, 7, .12)
    with a.group("translate(606 104) rotate(24)"):
        a.rect(-11, 16, 22, 54, K, W, 6, 5); a.circle(0, 0, 32, G, K, 8)
        for q in (-14, 0, 14): a.line(q, -26, q, 26, K, 3.4); a.line(-26, q, 26, q, K, 3.4)
        a.rect(-24, 18, 48, 13, W, K, 5, 4)
    # the guests
    jelly(a, 668, 312, .92, 11, True, W); jelly(a, 86, 372, .74, -12, True, G)
    for x, y, r in ((622, 60, 8), (640, 36, 5), (300, 74, 9), (322, 48, 5), (290, 104, 4), (716, 190, 8), (734, 164, 5), (30, 128, 7), (48, 104, 4), (690, 428, 6), (640, 470, 9)): a.circle(x, y, r, None, W, 4); a.circle(x - r * .3, y - r * .3, r * .22, W)
    flyer(a, 176, 470, .74, -6, hot=G)
    return a


scenes.sunken_cost = sunken_cost
if __name__ == "__main__":
    from PIL import Image
    import numpy as np
    q = make("tracks", "sunken_cost"); q = q if isinstance(q, Image.Image) else Image.fromarray(np.uint8(np.clip(q, 0, 255) if q.dtype != np.float32 or q.max() > 2 else q * 255)); q.save(sys.argv[1], optimize=True); print(q.size, os.path.getsize(sys.argv[1]))

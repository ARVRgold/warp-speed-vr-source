"""The sleeve of record 3, SOUVENIRS (512 x 512), printed by the same press as the other sleeves (tools/speed-ui/v030/scenes.py). Picture only, no lettering.
Usage: /home/you/miniconda3/envs/warp_art/bin/python souvenirs_cover.py <out.png>"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "v030"))
import scenes                                                                # noqa: E402
from scenes import *                                                         # noqa: E402,F401,F403

scenes.INKS["souvenirs"] = ("cyan", "pink")


def souvenirs():
    # a suitcase that ate the whole tour: teeth where the zipper was, a sticker from every stop
    a = Art(512, 512, 75); a.bg(K); a.rays(256, 292, 470, 26, C, .5, 5); a.circle(256, 280, 200, K)
    # the handle
    a.path("M176 116Q176 44 256 44Q336 44 336 116", None, W, 44); a.path("M176 116Q176 44 256 44Q336 44 336 116", None, K, 32); a.path("M176 116Q176 44 256 44Q336 44 336 116", None, G, 14)
    # the lid, thrown open like an upper jaw, and the lower half
    lid = "M66 262L52 138Q50 106 82 104L430 104Q462 106 460 138L446 262Q256 214 66 262Z"; low = "M58 320Q256 392 454 320L462 452Q462 484 430 486L82 486Q50 484 50 452Z"
    a.path("M66 250Q256 206 446 250L454 330Q256 402 58 330Z", K, W, 18)                            # the dark between them
    for p in (lid, low): a.path(p, K, W, 20); a.path(p, C)
    a.path(lid, a.lin(0, 104, 0, 262, (0, k(0)), (.6, k(.05)), (1, k(.55)))); a.path(low, a.lin(0, 320, 0, 486, (0, k(.5)), (.45, k(.04)), (1, k(.35))))
    a.path("M70 252Q256 206 442 252", None, K, 13); a.path("M62 330Q256 402 450 330", None, K, 13)
    # what is inside: a tongue that is a road, and a glider on its way out
    a.path("M176 356Q190 292 256 288Q322 292 336 356L356 420Q256 462 156 420Z", G, K, 9); a.path("M256 292L256 420", None, K, 9)
    for i in range(4): a.rect(250, 306 + i * 30, 12, 15, W)
    # teeth
    for i in range(9):
        x = 82 + i * 38.6; y = 252 - 42 * math.sin(math.pi * (i + .5) / 9) * .92; h = 44 - 8 * abs(i - 4) * .5; a.poly([(x, y - 4), (x + 35, y - 4 + (4 - i) * -.9), (x + 17, y + h)], W, K, 6)
        y = 326 + 46 * math.sin(math.pi * (i + .5) / 9); h = 34 - 3 * abs(i - 4)
        if abs(i - 4) > 1: a.poly([(x, y + 6), (x + 35, y + 6), (x + 17, y - h)], W, K, 6)
    # corners and locks, the locks are its eyes
    for x, y, t in ((58, 110, 0), (454, 110, 90), (456, 480, 180), (56, 480, 270)):
        with a.group("translate(%d %d) rotate(%d)" % (x, y, t)): a.path("M-6 -6L46 -6Q40 34 -6 46Z", W, K, 7); a.circle(12, 12, 5, K)
    for m in (-1, 1):
        x = 256 + m * 88; a.circle(x, 166, 45, W, K, 10); a.circle(x + m * -5, 172, 21, G, K, 7); a.circle(x + m * -7, 172, 9, K); a.circle(x - 12, 162, 6, W); a.path("M%d 150Q%d 104 %d 150Z" % (x - 52, x, x + 52), C, K, 9)
        a.brush([(x - m * 50, 140), (x, 108), (x + m * 58, 116)], [4, 17, 5], K)
    # three stickers. From the ballroom under water: a fish with a hat
    with a.group("translate(112 428) rotate(-13)"):
        a.circle(0, 0, 43, W, K, 8); a.path("M-26 4Q-4 -24 20 0L34 -14L34 18L20 6Q-4 28 -26 4Z", G, K, 6); a.circle(-10, -1, 4.6, K); a.rect(-15, -34, 18, 17, K); a.rect(-22, -20, 32, 6, K)
    # from the city that dances: a hand on a drum
    with a.group("translate(256 446) rotate(5)"):
        a.rect(-46, -30, 92, 62, W, K, 8, 9); a.path("M-26 -8L-19 24L19 24L26 -8Z", G, K, 6); a.oval(0, -9, 27, 9, W, K, 6)
        for x in (-10, -3.4, 3.4, 10): a.line(x, -10, x * 1.25, -23, K, 5.4)
    # from the castle that works nights: a helmet with horns
    with a.group("translate(402 428) rotate(12)"):
        a.poly([pol(0, 0, 50 if i % 2 else 40, i * 18) for i in range(20)], W, K, 8); a.path("M-20 22L-20 -6Q-18 -26 0 -26Q18 -26 20 -6L20 22Z", C, K, 6); a.rect(-16, -9, 32, 8, K); [a.line(x, 5, x, 17, K, 4) for x in (-9, 0, 9)]
        for m in (-1, 1): a.brush([(m * 19, -10), (m * 32, -14), (m * 32, -31)], [11, 9, 2], G, K, 4)
    return a


scenes.souvenirs = souvenirs
if __name__ == "__main__":
    im = scenes.make("records", "souvenirs"); (im if hasattr(im, "save") else __import__("PIL.Image").Image.fromarray(im)).save(sys.argv[1])

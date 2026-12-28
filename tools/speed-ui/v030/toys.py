"""The toys a level hands you: vehicles, killstreaks, modes without a poster of their own, NIGHTMARE bots and the GOLD ROAD (768 x 512).
Picture only, no lettering. The shapes follow the models in the game (tools/speed-vehicles for the ULTRALIGHT)."""
from gigs import *
import gigs, scenes

TOYS = ['hoverbike', 'tank', 'helicopter', 'ground_drone', 'ultralight', 'nightmare', 'free_for_all', 'team_revive', 'double_bill', 'gold_road']
JOBS = [('toys', n) for n in TOYS]
INKS = dict(hoverbike=('gold', 'noise'), tank=('road', 'pink'), helicopter=('cyan', 'gas'), ground_drone=('orange', 'cyan'), ultralight=('pink', 'gas'),
            nightmare=('noise', 'nerve'), free_for_all=('gas', 'pink'), team_revive=('road', 'pink'), double_bill=('cyan', 'pink'), gold_road=('gold', 'nerve'))

def make(group, name):
    setattr(scenes, name, globals()[name]); scenes.INKS[name] = INKS[name]; return scenes.make(group, name)

def outlined(a, d, fill, sw=12, line=W, ink=K):
    a.path(d, fill, ink, sw * 2.1); a.path(d, fill, line, sw); a.path(d, fill)

def hoverbike():
    a = Art(768, 512, 81); a.bg(K); a.bg(a.rad(384, 250, 430, (0, kg(.2)), (.6, kg(.75)), (1, K)))
    # a hoop of fire, because of course
    for i in range(34): t = i * 360 / 34; p, q = pol(384, 246, 190, t), pol(384, 246, a.r.uniform(236, 300), t + a.r.uniform(-9, 9)); a.brush([p, ((p[0] + q[0]) / 2 + a.r.uniform(-9, 9), (p[1] + q[1]) / 2), q], [46, 30, 1], C if i % 2 else G, K, 7)
    a.circle(384, 246, 202, K, W, 9); a.circle(384, 246, 176, W, K, 8); a.speed(384, 246, 80, 176, 40, K, 11)
    a.path('M-20 520L250 410L350 420L360 540L-20 560Z', K, W, 9); [a.poly([(60 + i * 60, 474 - i * 20), (90 + i * 60, 464 - i * 20), (74 + i * 60, 540), (40 + i * 60, 540)], C) for i in range(5)]
    def crate(a): a.rect(-116, -64, 52, 42, C, W, 7, 4); [a.line(-116, -54 + i * 12, -64, -54 + i * 12, K, 4) for i in range(3)]; a.brush([(-90, -64), (-104, -112), (-112, -140)], [9, 7, 7], W, K, 5); a.rect(-124, -160, 22, 28, G, W, 5, 4, -14)
    bike(a, 392, 292, 1.9, -13, C, G, crate); a.burst(604, 226, 12, 44, 9, W, K, 6)
    return a

def tank():
    a = Art(768, 512, 82); a.bg(C); a.rays(384, 210, 640, 30, K, .46, 6); a.circle(384, 210, 214, W, K, 12); a.speed(384, 210, 150, 214, 44, K, 8)
    a.path('M-20 452Q200 430 384 440T788 446L788 540L-20 540Z', K, W, 9)
    for m in (-1, 1):                                                                                                  # the tracks
        q = lambda x: 384 + m * x; d = 'M%d 250L%d 250Q%d 256 %d 290L%d 470Q%d 500 %d 500L%d 500Q%d 498 %d 470L%d 280Z' % (q(166), q(262), q(290), q(292), q(300), q(296), q(268), q(176), q(156), q(156), q(156))
        outlined(a, d, K)
        for i in range(8): y = 268 + i * 29; a.path('M%d %dL%d %dL%d %dL%d %dZ' % (q(170), y, q(282), y + 4, q(286), y + 18, q(168), y + 14), W if i % 2 else k(.45), K, 4)
    outlined(a, 'M214 270L554 270L590 372L540 470L228 470L178 372Z', K); a.path('M224 372L544 372L516 448L252 448Z', G, K, 8)
    for i in range(9): x = 236 + i * 33; a.poly([(x, 372), (x + 33, 372), (x + 16, 410)], W, K, 5); a.poly([(x + 14, 448), (x + 44, 448), (x + 29, 414)], W, K, 5) if i < 8 else None
    for m in (-1, 1): a.path('M%d 296L%d 312L%d 350L%d 338Z' % (384 + m * 46, 384 + m * 150, 384 + m * 140, 384 + m * 62), W, K, 8); a.circle(384 + m * 96, 328, 13, K)
    outlined(a, 'M266 270L300 158Q384 124 468 158L502 270Z', K); [a.poly([(300 + i * 24, 156 - 14 * math.sin(math.pi * i / 7)), (324 + i * 24, 156 - 14 * math.sin(math.pi * (i + 1) / 7)), (298 + i * 28, 40 + abs(i - 3) * 13)], G, K, 8) for i in range(7)]
    a.circle(384, 214, 78, W, K, 11); a.circle(384, 214, 64, K); a.circle(384, 214, 50, W, None); a.circle(384, 214, 42, K); a.circle(384, 214, 30, C); a.burst(384, 214, 10, 28, 9, W, None, 0, .2)       # and it is looking at you
    for x, y in ((284, 246), (484, 246), (314, 178), (454, 178)): a.circle(x, y, 7, W)
    return a

def helicopter():
    a = Art(768, 512, 83); a.bg(K); a.bg(a.lin(0, 0, 0, 512, (0, K), (.7, kc(.72)), (1, kc(.35))))
    for m, x2 in ((-1, 60), (1, 700)): a.poly([(384 + m * 74, 330), (384 + m * 96, 330), (x2 + 120, 540), (x2 - 120, 540)], G)
    for i in range(15): x = -20 + i * 56; h = (70, 40, 96, 58, 80, 36)[i % 6]; a.rect(x, 512 - h, 58, h + 30, K, W, 4); [a.rect(x + 10 + 20 * (j % 2), 520 - h + 20 * j, 9, 12, G) for j in range(int(h / 24)) if (i + j) % 3]
    a.oval(384, 92, 372, 34, kc(.5), W, 6); a.oval(384, 92, 330, 25, C, None); [a.gouge(384 + s * 40, 92 + s * d, 384 + s * 366, 92 + s * d * 5, 17, K) for s in (-1, 1) for d in (1.4, -2.6)]; a.rect(370, 84, 28, 60, K, W, 7)
    for m in (-1, 1):
        a.brush([(384 + m * 110, 250), (384 + m * 190, 262), (384 + m * 258, 256)], [40, 28, 22], K, W, 8); a.circle(384 + m * 236, 284, 42, K, W, 9)
        for t in range(0, 360, 60): a.circle(*pol(384 + m * 236, 284, 23, t), 8.5, G if (t // 60) % 2 else W, K, 3)
        a.brush([(384 + m * 84, 372), (384 + m * 120, 424), (384 + m * 128, 436)], [13, 13, 13], W, K, 5); a.brush([(384 + m * 166, 436), (384 + m * 120, 446), (384 + m * 78, 432)], [13, 15, 9], W, K, 6)
    outlined(a, 'M384 126Q506 130 520 262Q520 372 442 402L326 402Q248 372 248 262Q262 130 384 126Z', K)
    for m in (-1, 1): a.path('M%d 176Q%d 170 %d 262Q%d 300 %d 306Z' % (384 + m * 14, 384 + m * 104, 384 + m * 112, 384 + m * 60, 384 + m * 14), C, W, 7); a.path('M%d 236L%d 200L%d 268Q%d 292 %d 286Z' % (384 + m * 26, 384 + m * 88, 384 + m * 92, 384 + m * 56, 384 + m * 26), K); a.circle(384 + m * 58, 254, 12, G); a.gouge(384 + m * 28, 188, 384 + m * 74, 206, 7, W)
    a.path('M286 326Q384 356 482 326Q470 388 384 390Q298 388 286 326Z', W, K, 8); [a.line(306 + i * 26, 330 + 8 * math.sin(math.pi * i / 6), 312 + i * 24, 386, K, 7) for i in range(7)]; a.line(296, 354, 472, 354, K, 6)
    for x in (366, 402): a.rect(x - 8, 386, 16, 62, W, K, 6, 3)
    return a

def ground_drone():
    a = Art(768, 512, 84); a.bg(C); a.bg(a.rad(384, 220, 470, (0, C), (.55, kc(.18)), (1, kc(.75))))
    for i in range(7): a.rect(-10 + i * 118, 20 + (i % 2) * 14, 108, 210 + (i % 3) * 16, kc(.55), K, 7, 0, (i % 3 - 1) * 1.5); [a.line(4 + i * 118, 60 + j * 44, 90 + i * 118, 58 + j * 44, K, 4) for j in range(4)]
    a.path('M-20 360Q240 338 500 350T788 344L788 540L-20 540Z', K, W, 9); [a.gouge(a.r.uniform(0, 700), 400 + i * 9, a.r.uniform(60, 768), 402 + i * 9, 5, k(.4)) for i in range(11)]
    a.brush([(330, 300), (180, 250), (96, 120), (30, -30)], [15, 12, 12, 14], W, K, 6)                                       # somebody let go of the leash
    # low, wide, on tracks
    outlined(a, 'M226 356Q210 296 268 292L548 292Q612 296 600 356L588 420Q580 446 548 446L276 446Q244 446 238 420Z', K)
    for x in (286, 350, 414, 478, 542): a.circle(x, 394, 31, W, K, 6); a.circle(x, 394, 14, K); [a.line(*pol(x, 394, 16, t), *pol(x, 394, 28, t), K, 5) for t in range(0, 360, 60)]
    for i in range(15): a.rect(240 + i * 24, 438, 17, 17, W, K, 4); a.rect(250 + i * 22, 284, 15, 14, W, K, 4)
    outlined(a, 'M288 288L306 206L512 198L548 288Z', K); a.rect(296, 240, 236, 28, G, K, 8); [a.poly([(302 + i * 29, 252), (326 + i * 29, 252), (312 + i * 29, 214)], W, K, 6) for i in range(8)]        # the collar
    # one eye, two ears, one gun
    outlined(a, 'M324 196L330 100L300 34L372 78L452 74L520 26L506 100L522 196Z', K); a.path('M316 56L340 92L364 86ZM506 48L482 86L458 82Z', G)
    a.circle(420, 136, 50, W, K, 9); a.circle(420, 136, 38, C, K, 6); a.circle(426, 138, 19, K); a.circle(434, 130, 7, W); a.brush([(362, 92), (420, 88), (480, 98)], [4, 17, 4], K)
    a.rect(520, 146, 150, 26, K, W, 8, 5); a.rect(520, 176, 122, 20, K, W, 7, 5); a.burst(700, 160, 22, 60, 11, G, K, 8); a.burst(694, 160, 8, 26, 8, W)
    [a.bullet(552 + i * 30, 260 - (i % 2) * 26 + i * 12, 34, 13, 40 + i * 50, C, W) for i in range(4)]
    return a

def ultralight():
    a = Art(768, 512, 85); a.bg(K); a.circle(384, 214, 250, a.rad(384, 214, 250, (0, kc(.2)), (.6, kc(.6)), (1, K))); a.circle(384, 206, 150, W, K, 10); [a.oval(x, y, r, r * .7, k(.3)) for x, y, r in ((332, 150, 18), (440, 130, 12), (452, 250, 22))]
    for i in range(44): a.circle(a.r.uniform(0, 768), a.r.uniform(0, 420), a.r.uniform(.8, 2.6), W)
    for m in (-1, 1):                                                                                                  # a moth's wings, torn at the hem
        q = lambda x: 384 + m * x; w = [(14, 118), (96, 66), (230, 26), (356, 34), (334, 96), (350, 140), (306, 166), (316, 214), (262, 206), (250, 254), (206, 214), (170, 236), (120, 190), (40, 168)]
        d = 'M' + 'L'.join('%d %d' % (q(x), y) for x, y in w) + 'Z'; outlined(a, d, C)
        for x, y in ((334, 60), (326, 132), (292, 184), (240, 226), (176, 212)): a.line(q(34), 138, q(x - 14), y, K, 6)
        a.circle(q(224), 112, 42, K, W, 6); a.circle(q(224), 112, 27, G); a.circle(q(224), 112, 12, K); a.circle(q(218), 105, 4.5, W)
        for x, y, s in ((128, 78, .92), (150, 236, 1.1)):                                                                 # four fans in rings
            a.oval(q(x), y, 60 * s, 23 * s, K, W, 9); a.oval(q(x), y, 46 * s, 15 * s, k(.5), None); [a.line(q(x) - math.cos(t) * 46 * s, y - math.sin(t) * 15 * s, q(x) + math.cos(t) * 46 * s, y + math.sin(t) * 15 * s, W, 5) for t in (.4, 1.45, 2.5)]; a.oval(q(x), y, 9, 5, G, K, 3)
    outlined(a, 'M362 90L406 90L402 190L366 190Z', K); a.brush([(372, 92), (352, 44), (314, 18)], [7, 6, 9], W, K, 5); a.brush([(396, 92), (416, 44), (454, 18)], [7, 6, 9], W, K, 5)
    # the gondola in its pink cage
    for m in (-1, 1): a.brush([(384, 178), (384 + m * 74, 224), (384 + m * 86, 330)], [17, 17, 17], K); a.brush([(384, 178), (384 + m * 74, 224), (384 + m * 86, 330)], [10, 10, 10], C)
    a.pilot(dict(head=(384, 250), neck=(384, 286), hip=(384, 352), arms=[((346, 312), (340, 340)), ((422, 312), (428, 340))], legs=[], look=0), .92, keyline=12, hair=G, visor=G)
    outlined(a, 'M292 326L476 326L464 392Q440 428 384 430Q328 428 304 392Z', W, 6); a.path('M304 340L464 340L456 366L312 366Z', C, K, 6); [a.circle(x, 392, 9, K) for x in (330, 366, 402, 438)]
    for m in (-1, 1): a.brush([(384 + m * 60, 424), (384 + m * 74, 452), (384 + m * 82, 462)], [9, 9, 9], W, K, 4); a.brush([(384 + m * 136, 452), (384 + m * 84, 466), (384 + m * 38, 460)], [11, 13, 9], W, K, 5)
    for x in (368, 400): a.rect(x - 7, 416, 14, 54, K, W, 6, 3); a.poly([(x - 5, 470), (x + 5, 470), (x + (x - 384) * 2.2 + 16, 540), (x + (x - 384) * 2.2 - 16, 540)], G)
    return a

def nightmare():
    a = Art(768, 512, 86); a.bg(K); a.bg(a.rad(384, 230, 470, (0, C), (.45, kc(.45)), (.95, K))); a.rays(384, 230, 620, 26, K, .42, 5)
    # its mane is on fire
    for m in (-1, 1):
        for i in range(8): x0, y0 = 384 + m * (34 + i * 6), 96 + i * 34; L = 226 - i * 13; a.brush([(x0, y0), (x0 + m * L * .45, y0 - 66 + i * 8), (x0 + m * L * .7, y0 - 24 + i * 6), (x0 + m * L * 1.08, y0 - 96 + i * 17)], [64, 50, 30, 1], G if i % 2 else C, K, 8, per=10)
    for i in range(5): x = 330 + i * 27; a.brush([(x, 110), (x - 14 + i * 7, 54), (x + (i - 2) * 16, -14)], [42, 28, 1], C if i % 2 else G, K, 8)
    for m in (-1, 1): a.path('M%d 118Q%d 40 %d 14Q%d 70 %d 138Z' % (384 + m * 44, 384 + m * 72, 384 + m * 112, 384 + m * 122, 384 + m * 86), W, K, 10)
    # a night mare
    head = [(384, 78), (442, 86), (484, 128), (486, 186), (460, 230), (446, 300), (452, 356), (446, 418), (412, 452), (384, 456), (356, 452), (322, 418), (316, 356), (322, 300), (308, 230), (282, 186), (284, 128), (326, 86)]
    a.blob(head, W, K, 26); a.blob(head, W)
    with a.clip(catmull(head)): a.brush([(486, 90), (478, 190), (446, 260), (440, 340), (448, 460)], [16, 44, 30, 26, 40], k(.4)); a.brush([(284, 190), (318, 260), (322, 360)], [6, 16, 8], k(.4))
    for m in (-1, 1):
        a.path('M%d 164Q%d 124 %d 150Q%d 214 %d 216Q%d 206 %d 164Z' % (384 + m * 34, 384 + m * 70, 384 + m * 92, 384 + m * 84, 384 + m * 58, 384 + m * 34, 384 + m * 34), K, K, 6); a.burst(384 + m * 62, 176, 8, 23, 9, C, None, 0, .1)
        a.path('M%d 350Q%d 330 %d 366Q%d 398 %d 390Z' % (384 + m * 12, 384 + m * 44, 384 + m * 40, 384 + m * 24, 384 + m * 12), K, K, 6); a.gouge(384 + m * 26, 240, 384 + m * 38, 326, 9, K)
    a.path('M322 408Q384 432 446 408L440 426Q384 446 328 426Z', K); [a.rect(332 + i * 15, 414 + 9 * math.sin(math.pi * i / 6), 13, 27, W, K, 4, 3) for i in range(7)]
    a.path('M384 96L374 126L392 142L378 172L386 200', None, K, 6); [a.path('M%d 366Q%d 420 %d 404' % (384 + m * 34, 384 + m * 66, 384 + m * 96), None, W, 5) for m in (-1, 1)]
    a.path('M300 268Q384 312 468 268L472 288Q384 334 296 288Z', K, K, 5); [a.circle(320 + i * 32, 291 + 13 * math.sin(math.pi * i / 4), 7, G) for i in range(5)]                    # a bridle with studs
    for i, x in enumerate((60, 170, 600, 708)):
        with a.group('translate(%d %d) scale(%s)' % (x, 470 - 20 * (i in (1, 2)), (.95, .8, .8, .95)[i])): a.path('M-46 60L-46 4Q-44 -44 0 -46Q44 -44 46 4L46 60Z', K, W, 8); a.path('M-34 -4L34 -4L28 18L-28 18Z', C, K, 4); [a.poly([(-22 + j * 14, -38), (-8 + j * 14, -38), (-16 + j * 15, -76)], K, W, 5) for j in range(4)]
    return a

def free_for_all():
    a = Art(768, 512, 87); a.bg(C); a.rays(384, 256, 640, 16, G, .5, 11.25); a.rays(384, 256, 640, 16, K, .1, 0)
    a.circle(384, 256, 118, K); a.burst(384, 256, 74, 138, 16, W, K, 10, .16); a.skull(384, 250, .68, 0, W, K, jaw=16, line=9); [a.circle(384 + m * 28, 241, 8, G) for m in (-1, 1)]
    # everybody against everybody
    for i in range(8):
        t = i * 45 + 22.5; ex = 1.42 if i % 4 in (0, 3) else 1.0; gl = (G, C, W, G, C, W, G, C)[i]
        with a.group('translate(384 256) rotate(%s) translate(%s 0)' % (f(t), f(256 * ex if ex > 1 else 214))):
            a.brush([(330, 0), (150, 0), (30, 0)], [84, 66, 52], K, W, 9); a.brush([(330, 0), (150, 0), (30, 0)], [70, 52, 38], K); [a.poly([(66 + j * 24, -15), (82 + j * 24, 0), (66 + j * 24, 15)], gl, None) for j in range(3)]
            if i % 2 == 0: a.brush([(6, -4), (-70, -16), (-150, 2)], [19, 15, 1], W, K, 7); a.line(-6, -26, -2, 20, gl if gl != W else G, 11)
            else: a.path('M10 -14L-96 -14L-96 -2L-40 0L-40 16L-4 18L-12 48L18 48L24 14Z', K, W, 7); a.burst(-112, -8, 8, 25, 8, G, K, 5)
            fist(a, 6, 2, .58, 0, K, W, 11, gl)
    return a

def team_revive():
    a = Art(768, 512, 88); a.bg(K); a.rays(384, 226, 640, 24, kc(.45), .5, 7); a.circle(384, 226, 214, C, K, 14); a.circle(384, 226, 214, a.rad(384, 226, 214, (0, W), (.35, C), (1, kc(.35))))
    # the line goes flat, and then it does not
    p = [(-20, 226), (90, 226), (116, 210), (138, 244), (160, 226), (206, 226), (230, 120), (262, 330), (286, 196), (304, 226)]; a.path('M' + 'L'.join('%d %d' % q for q in p), None, K, 24); a.path('M' + 'L'.join('%d %d' % q for q in p), None, W, 9)
    p = [(464, 226), (500, 196), (524, 336), (556, 90), (584, 270), (604, 226), (788, 226)]; a.path('M' + 'L'.join('%d %d' % q for q in p), None, K, 24); a.path('M' + 'L'.join('%d %d' % q for q in p), None, G, 11)
    a.path('M-20 454Q180 430 330 444L420 474L520 444Q640 430 788 452L788 540L-20 540Z', K, W, 10)
    # one of them is not done yet
    a.brush([(250, 560), (292, 420), (366, 270)], [96, 74, 60], W, K, 11); [a.brush([(258 + i * 26, 500 - i * 50), (296 + i * 24, 512 - i * 50)], [8, 8], K) for i in range(4)]
    for i, (x, y) in enumerate(((352, 176), (382, 164), (412, 168), (438, 186))): a.brush([(372 + i * 8, 262), (x + 2, y + 36), (x + 22, y - 6)], [30, 26, 22], W, K, 8, caps=True)
    a.brush([(620, -40), (520, 104), (420, 232)], [128, 100, 76], K, W, 11); a.brush([(620, -40), (520, 104), (420, 232)], [108, 80, 56], K)
    a.brush([(492, 84), (560, 132)], [24, 24], G, W, 6); [a.poly([(500 + i * 18, 88 + i * 13), (514 + i * 18, 98 + i * 13), (522 + i * 12, 66 + i * 14)], W, K, 5) for i in range(4)]
    for i in range(4): x, y = 324 + i * 24, 236 + i * 22; a.brush([(x + 78, y - 42), (x + 26, y - 26), (x, y + 6)], [30, 30, 25], K, W, 8, caps=True); a.brush([(x + 78, y - 42), (x + 26, y - 26), (x, y + 6)], [20, 20, 15], K, caps=True); a.poly([(x + 18, y - 28), (x + 34, y - 26), (x + 20, y - 10)], G)
    a.brush([(462, 236), (470, 292), (432, 316)], [34, 32, 26], K, W, 8, caps=True); a.brush([(462, 236), (470, 292), (432, 316)], [24, 22, 16], K, caps=True)
    a.heart(116, 116, 1.05, G, K, 10, -14); a.heart(664, 372, .8, G, K, 10, 12); a.heart(196, 78, .5, W, K, 12, 16)
    return a

def double_bill():
    a = Art(768, 512, 90); a.bg(K); a.poly([(-20, -20), (384, -20), (384, 540), (-20, 540)], C); a.poly([(384, -20), (788, -20), (788, 540), (384, 540)], G); a.rays(384, 330, 700, 28, K, .42, 3)
    a.circle(384, 262, 206, W, K, 13); a.speed(384, 262, 146, 206, 44, K, 7)
    # one guitar, two necks, two heads that disagree
    for m, ink, t in ((-1, C, -25), (1, G, 25)):
        with a.group('translate(384 380) rotate(%s)' % t):
            outlined(a, 'M-17 0L-13 -262L13 -262L17 0Z', K, 11, W)
            for i in range(9): a.line(-13, -50 - i * 24, 13, -50 - i * 24, W, 4.5)
            for x in (-6, 0, 6): a.line(x, -262, x, 0, ink, 2.6)
            for s in (-1, 1): [a.circle(s * 60, -276 - i * 26, 8.5, W, K, 5) for i in range(3)]; [a.line(s * 34, -276 - i * 26, s * 56, -276 - i * 26, W, 6) for i in range(3)]
            for i in range(5): a.poly([(-34 + i * 14, -352), (-20 + i * 14, -352), (-34 + i * 17, -426 + abs(i - 2) * 16)], ink, K, 8)
            a.skull(0, -300, .62, -m * 8, W, K, jaw=15 if m < 0 else 5, line=9); [a.circle(s * 25, -308, 8, ink) for s in (-1, 1)]
    outlined(a, 'M384 336Q430 318 478 330Q520 300 566 312Q528 350 540 392Q556 440 604 470Q520 500 452 470Q420 486 384 500Q348 486 316 470Q248 500 164 470Q212 440 228 392Q240 350 202 312Q248 300 290 330Q338 318 384 336Z', K, 13, W)
    a.path('M384 352Q428 336 474 346Q508 326 536 326Q508 356 522 398Q534 436 566 464Q508 478 452 454Q420 470 384 482Z', G); a.path('M384 352Q340 336 294 346Q260 326 232 326Q260 356 246 398Q234 436 202 464Q260 478 316 454Q348 470 384 482Z', C)
    for m in (-1, 1): a.brush([(384 + m * 26, 366), (384 + m * 62, 436)], [15, 15], K, W, 6); a.brush([(384 + m * 62, 354), (384 + m * 96, 424)], [15, 15], K, W, 6); a.circle(384 + m * 128, 432, 11, W, K, 6); a.circle(384 + m * 104, 446, 9, W, K, 6)
    a.path('M384 340L372 384L396 414L374 450L386 488', None, K, 9)                                                   # it is cracking down the middle
    return a

def gold_road():
    a = Art(768, 512, 89); a.bg(K); a.bg(a.rad(470, 130, 520, (0, G), (.4, kg(.55)), (.9, K))); [a.circle(a.r.uniform(0, 768), a.r.uniform(0, 512), a.r.uniform(1, 3), W) for i in range(70)]
    a.burst(478, 118, 70, 126, 5, C, K, 14, 0, -90); a.burst(478, 118, 50, 92, 5, W, None, 0, 0, -90); a.speed(478, 118, 150, 420, 26, C, 13)
    pts = [(486, 186), (560, 214), (590, 262), (470, 296), (292, 300), (206, 352), (330, 420), (520, 460), (420, 620)]; ws = [12, 24, 40, 58, 78, 104, 140, 190, 280]
    a.brush(pts, [w + 26 for w in ws], K, per=20); a.brush(pts, [w + 12 for w in ws], W, per=20); a.road(pts, ws, C, K, W, .05, .05, per=20)
    for x, y, r, t in ((150, 150, 72, 0), (662, 404, 60, 0), (300, 120, 34, 0), (92, 388, 46, 0)):                                                     # every record you ever broke
        a.circle(x, y, r + 7, W, K, 7); a.circle(x, y, r, C); [a.circle(x, y, r * q, None, K, 3) for q in (.9, .78, .66, .54)]; a.circle(x, y, r * .36, G, K, 5); a.circle(x, y, r * .1, K); a.path('M%s %sA%s %s 0 0 1 %s %s' % tuple(f(v) for v in (*pol(x, y, r * .84, 200), r * .84, r * .84, *pol(x, y, r * .84, 250))), None, W, 7)
    flyer(a, 354, 322, 1.35, -14, hot=G)
    return a

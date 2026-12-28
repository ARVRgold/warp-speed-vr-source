"""THE CIRCUIT: one poster for each gig that is not a boss (768 x 512). Picture only, no lettering. The four bosses have their own (prints.py)."""
from scenes import *
import scenes
from riffs_gas_road import skelhand, flame
from riffs_noise_nerve import fist
from icons import moon

GIGS = ['first_night', 'noise_complaint', 'runaways', 'stage_dive', 'gravity_run', 'bootleggers', 'lightning_rod', 'the_heist']
JOBS = [('gigs', n) for n in GIGS]
INKS = dict(first_night=('pink', 'gold'), noise_complaint=('orange', 'gas'), runaways=('nerve', 'road'), stage_dive=('road', 'pink'), gravity_run=('cyan', 'orange'),
            bootleggers=('gold', 'cyan'), lightning_rod=('gas', 'nerve'), the_heist=('noise', 'gold'))

def make(group, name):
    setattr(scenes, name, globals()[name]); scenes.INKS[name] = INKS[name]; return scenes.make(group, name)

def bike(a, x, y, s, rot=0, hot=C, scarf=C, load=None, line=W):
    """A hoverbike from the side, going right, with a hooded rider."""
    with a.group('translate(%s %s) rotate(%s) scale(%s)' % (f(x), f(y), f(rot), f(s))):
        for m in (-74, 78): a.poly([(m - 40, 26), (m + 40, 26), (m + 14, 78), (m - 18, 78)], hot)                                       # the cushion of air
        a.brush([(4, -72), (-46, -84), (-86, -66), (-140, -86)], [17, 21, 15, 3], scarf, line, 6)
        for m in (-74, 78): a.oval(m, 24, 52, 17, K, line, 8); a.oval(m, 24, 34, 9, None, line, 3); a.line(m - 34, 24, m + 34, 24, line, 3)
        a.path('M-122 0Q-78 -30 -22 -18L24 -36Q82 -42 122 4L88 22L-90 24Z', K, line, 13); a.path('M-122 0Q-78 -30 -22 -18L24 -36Q82 -42 122 4L88 22L-90 24Z', K)
        a.path('M34 -28Q74 -32 104 2L62 4Z', hot); a.circle(112, 2, 8, line); a.gouge(-104, 4, -22, -6, 7, line); a.gouge(-90, 14, 30, 8, 5, line)
        for q in (6, 16): a.line(-104, q, -148, q - 6, line, 7); a.line(-104, q, -146, q - 6, K, 3)
        if load: load(a)
        body = [((-24, -20), (-6, -52), (18, -76), 32), ((18, -74), (28, -46), (50, -56), 17), ((-24, -20), (14, -14), (-4, 14), 21)]
        for p, q, r, w in body: a.brush([p, q, r], [w + 10, w + 10, w + 6], line, caps=True, per=8)
        for p, q, r, w in body: a.brush([p, q, r], [w, w, w - 4], K, caps=True, per=8)
        a.line(50, -56, 58, -34, line, 7)
        a.path('M8 -78Q2 -122 34 -122Q62 -118 58 -88Q52 -72 30 -70Q14 -70 8 -78ZM12 -104L-20 -122L24 -122Z', K, line, 8); a.path('M8 -78Q2 -122 34 -122Q62 -118 58 -88Q52 -72 30 -70Q14 -70 8 -78Z', K); a.path('M32 -106L60 -100L56 -86L30 -90Z', hot)

def stagelights(a, y, xs, r=17, on=G):
    a.rect(-20, y - 9, 808, 12, K, W, 4)
    for x in xs: a.rect(x - r, y, r * 2, r * 1.7, K, W, 5, 5); a.oval(x, y + r * 1.8, r * 1.15, r * .5, on, W, 5)

def first_night():
    a = Art(768, 512, 71); a.bg(K); xs = (176, 280, 384, 488, 592)
    for x, d in zip(xs, (-190, -96, 0, 96, 190)): a.poly([(x - 12, 40), (x + 12, 40), (x + d * .9 + 74, 440), (x + d * .9 - 74, 440)], G if d in (-96, 96) else kg(0, .9) if d else W)
    a.oval(384, 436, 236, 38, W)
    # somebody else's stage: their stacks, their curtain
    for m, x in ((0, 128), (1, 544)): a.amp(x, 214, 96, 190, K, W)
    for m in (-1, 1):
        q = lambda x: 384 + m * (384 - x); a.path('M%s -20L%s -20Q%s 130 %s 262Q%s 330 %s 540L%s 540Z' % tuple(f(v) for v in (q(-30), q(232), q(206), q(96), q(120), q(150), q(-30))), C, K, 11)
        for i in range(6): x0 = 4 + i * 36; a.brush([(q(x0), -20), (q(x0 * .9), 130), (q(6 + i * 15), 262), (q(2 + i * 24), 540)], [5, 15, 7, 17], K)
        a.path('M%s 236Q%s 290 %s 272L%s 258Q%s 268 %s 222Z' % tuple(f(v) for v in (q(-24), q(50), q(112), q(108), q(50), q(-24))), G, K, 8)
    stagelights(a, 16, xs)
    # you, first time out, with your back to us
    with a.group('translate(0 6)'):
        a.pilot(dict(head=(384, 196), neck=(384, 238), hip=(384, 330), arms=[((330, 214), (312, 142)), ((438, 214), (458, 144))], legs=[((352, 382), (340, 432)), ((418, 382), (430, 432))], look=0), 1.12, keyline=15, hair=C, visor=K)
        a.brush([(458, 150), (476, 92), (512, 22)], [15, 12, 2], W, K, 6); a.line(444, 134, 474, 144, G, 11)
        with a.group('translate(384 286) rotate(-32)'): a.path('M-34 -4Q-40 30 0 34Q40 30 34 -4Q22 -22 30 -40Q0 -52 -30 -40Q-22 -22 -34 -4Z', G, K, 8); a.rect(-6, -118, 12, 116, K, W, 4); a.circle(0, 2, 10, K)
    # the front row
    for i, (x, y, s) in enumerate(((60, 500, .62), (168, 482, .66), (276, 502, .6), (384, 516, .56), (492, 502, .6), (600, 482, .66), (708, 500, .62))):
        for j in range(5): p = pol(x, y - 12, 62 * s / .62, -150 + j * 30); q = pol(x, y - 12, 116 * s / .62, -146 + j * 28); a.brush([p, q], [22, 1], C if i % 2 else G, K, 7)
        a.skull(x, y, s, (i % 3 - 1) * 9, W, K, jaw=6 * (i % 2), line=9); [a.circle(x + m * 27 * s / .62, y - 9, 7, C) for m in (-1, 1)]
    return a

def noise_complaint():
    a = Art(768, 512, 72); a.bg(C); a.rays(384, 246, 620, 26, K, .42, 3)
    for r, w in ((330, 12), (268, 14), (206, 16)): a.circle(384, 246, r, None, G, w)
    for x, y, w, h, t in ((-6, 214, 150, 300, -6), (626, 214, 150, 300, 6), (118, 128, 168, 384, -3), (482, 128, 168, 384, 3)):
        with a.group('rotate(%d %d %d)' % (t, x + w / 2, y + h)): a.amp(x, y, w, h, K, W, grid=(1, 2))
    a.amp(196, 40, 268, 490, K, W, grid=(1, 1)); a.rect(196, 160, 268, 368, K)
    # the last amp, and the neighbor who finally came round
    a.burst(330, 316, 128, 226, 17, G, K, 11, .2); a.burst(330, 316, 96, 156, 15, W, K, 8, .2, 9); a.burst(322, 316, 60, 98, 13, K, None, 0, .22, 5)
    for i in range(30): p = pol(330, 316, a.r.uniform(140, 330), a.r.uniform(80, 330)); a.shard(*p, a.r.uniform(9, 27), W if i % 3 else K, K if i % 3 else W, 5)
    a.brush([(830, 366), (680, 338), (520, 322)], [196, 156, 128], K, W, 13); a.brush([(830, 366), (680, 338), (520, 322)], [178, 138, 110], K)
    for x in (640, 700, 760): a.brush([(x, 256 + (x - 640) * .06), (x + 14, 330), (x, 412 + (x - 640) * .1)], [4, 9, 4], W)
    a.rect(566, 254, 42, 146, G, K, 9, 6, 6); [a.poly([(574, 276 + i * 34), (606, 284 + i * 34), (562, 294 + i * 34)], W, K, 6) for i in range(4)]
    fist(a, 452, 318, 1.62, 4, K, W, 8, C); a.speed(330, 316, 240, 460, 9, W, 11, -40, 28)
    return a

def runaways():
    a = Art(768, 512, 73); a.bg(K); a.circle(520, 150, 420, a.rad(520, 150, 420, (0, kc(.2)), (.5, kc(.7)), (1, K)))
    for i in range(46): a.circle(a.r.uniform(0, 768), a.r.uniform(0, 260), a.r.uniform(.8, 2.6), W)
    a.circle(566, 148, 116, W, K, 9); a.circle(566, 148, 116, a.rad(530, 110, 190, (0, W), (.55, W), (1, k(.5)))); [a.oval(x, y, r, r * .7, k(.34)) for x, y, r in ((530, 96, 17), (606, 176, 24), (566, 214, 11), (622, 110, 9))]
    # a town asleep
    for i in range(17):
        x = -10 + i * 48; h = (60, 96, 44, 120, 74, 88, 52)[i % 7]; a.rect(x, 330 - h, 50, h + 220, K, W, 4)
        for j in range(int(h / 26)): a.rect(x + 10 + 17 * (j % 2), 340 - h + j * 24, 10, 13, G if (i + j) % 3 == 0 else k(.5))
    a.rect(-20, 372, 808, 170, K)
    # their roads are still wet behind them
    for pts, ws, col in (([(596, 300), (440, 344), (250, 322), (-60, 430)], [16, 44, 78, 170], C), ([(330, 214), (210, 244), (90, 220), (-60, 250)], [12, 28, 42, 70], G), ([(420, 424), (300, 470), (120, 470), (-60, 560)], [22, 60, 96, 180], G)):
        a.brush(pts, [w + 14 for w in ws], W, per=18); a.road(pts, ws, col, K, K, .05, .05, per=18)
    bike(a, 376, 190, .62, -10, G, G); bike(a, 652, 270, .98, -7, C, C); bike(a, 498, 396, 1.24, 4, G, C)
    a.speed(560, 260, 330, 760, 22, W, 9, 150, 215)
    return a

def stage_dive():
    a = Art(768, 512, 74); a.bg(K)
    for x, x2, col in ((110, -40, C), (300, 236, G), (384, 384, C), (468, 532, G), (658, 808, C)): a.poly([(x - 9, 0), (x + 9, 0), (x2 + 104, 540), (x2 - 104, 540)], kc(.5) if col == C else kg(.5))
    a.circle(384, 236, 196, W, K, 12); a.circle(384, 236, 196, a.rad(384, 236, 200, (0, W), (.6, W), (1, k(.5)))); a.speed(384, 236, 120, 196, 40, K, 9)
    for m in (-1, 1): a.poly([(384 + m * 150, -10), (384 + m * 178, -10), (384 + m * 390, 236), (384 + m * 390, 196)], K, W, 6)      # catwalks
    # headfirst off the rig, blade out
    with a.group('rotate(158 384 212)'):
        a.pilot(dict(head=(384, 118), neck=(384, 158), hip=(396, 262), arms=[((316, 186), (250, 150)), ((452, 176), (520, 134))], legs=[((330, 318), (352, 394)), ((462, 308), (508, 372))], look=4), 1.34, keyline=17, hair=G, visor=C)
        a.brush([(246, 156), (196, 92), (152, -2)], [17, 14, 2], W, K, 7); a.line(224, 158, 264, 138, G, 12)
    for m in (-1, 1): a.gouge(384 + m * 96, 6, 384 + m * 92, 130, 10, K); a.gouge(384 + m * 128, 20, 384 + m * 122, 118, 8, K)
    for x, y, s, r in ((40, 380, 1.06, -16), (728, 380, 1.06, 16), (142, 410, .98, -8), (626, 410, .98, 8), (252, 436, .94, -4), (516, 436, .94, 4), (336, 462, .8, -8), (440, 462, .8, 8)): zhand(a, x, y, s, r, K, (C, G)[int(x / 90) % 2])
    for x, y, s in ((92, 476, .4), (196, 494, .42), (300, 506, .4), (468, 506, .4), (572, 494, .42), (676, 476, .4)): a.skull(x, y, s, (x % 3 - 1) * 8, W, K, jaw=18, line=11)
    return a

def gravity_run():
    a = Art(768, 512, 75); a.bg(K); a.bg(a.lin(0, 0, 768, 0, (0, kg(.25)), (.55, kg(.1)), (1, G)))
    # daylight at the end of the pipe
    a.circle(704, 172, 150, G); a.circle(704, 172, 118, W); a.rays(704, 172, 420, 22, W, .3, 4, 124)
    for i in range(6): x = 40 + i * 120; a.path('M%d -20L%d -20L%d 36L%d 36Z' % (x, x + 46, x + 60, x + 22), K, W, 5)
    a.path('M-20 402L788 330L788 540L-20 540Z', K, W, 9)
    for i in range(12): a.gouge(120 + i * 60, 402 - i * 5, 60 + i * 64, 520, 8, k(.42))
    # the flood has a mouth
    wave = [(-60, 560), (-60, 20), (60, -16), (196, 18), (300, 84), (356, 164), (330, 214), (270, 196), (232, 226), (262, 300), (330, 344), (404, 372), (430, 430), (380, 560)]
    a.blob(wave, C, K, 24); a.blob(wave, C, W, 10); a.blob(wave, C)
    for i in range(6): a.brush([(-30 + i * 30, 500 - i * 8), (-20 + i * 30, 260 - i * 18), (60 + i * 36, 90 - i * 2), (190 + i * 22, 74 + i * 14)], [16, 14, 9, 2], K if i % 2 else W)
    a.path('M356 164Q300 246 262 300Q210 262 214 214Q250 160 356 164Z', K, K, 6)
    for x, y, t in ((330, 168, 96), (296, 168, 92), (262, 176, 80), (234, 196, 52)): p = pol(x, y, 44, t); a.poly([(x - 14, y - 2), (x + 14, y + 2), p], W, K, 5)
    for x, y, t in ((300, 296, -98), (262, 282, -82), (234, 254, -50)): p = pol(x, y, 38, t); a.poly([(x - 13, y + 4), (x + 13, y - 2), p], W, K, 5)
    a.path('M168 84Q226 74 268 128Q210 142 168 84Z', W, K, 9); a.circle(224, 108, 13, K); a.brush([(146, 62), (210, 58), (282, 112)], [6, 19, 4], K)
    for x, y, r in ((372, 150, 21), (396, 188, 13), (368, 214, 10), (420, 356, 20), (454, 392, 15), (470, 430, 22), (340, 74, 13), (384, 104, 9)): a.circle(x, y, r, W, K, 6)
    # on foot: the jetpack gave up
    with a.group('translate(6 4)'):
        a.pilot(dict(head=(596, 170), neck=(574, 206), hip=(532, 290), arms=[((628, 238), (676, 204)), ((516, 226), (482, 268))], legs=[((596, 322), (572, 388)), ((478, 330), (420, 316))], look=8), 1.18, keyline=15, hair=G, visor=G)
        with a.group('translate(536 232) rotate(24)'): a.rect(-34, -34, 40, 74, W, K, 8, 8); a.line(-34, -8, 6, -8, K, 6); a.line(-34, 12, 6, 12, K, 6); [a.path('M%d 40L%d 40L%d 58L%d 58Z' % (x - 9, x + 9, x + 13, x - 13), K, W, 4) for x in (-24, -4)]
    a.burst(494, 296, 10, 30, 8, G, K, 6); a.burst(476, 236, 6, 18, 7, W, K, 5)
    for x, y, r in ((470, 200, 17), (446, 172, 23), (412, 128, 29)): a.circle(x, y, r, k(.5), K, 6)
    return a

def bootleggers():
    a = Art(768, 512, 76); a.bg(K); a.circle(440, 200, 184, C, K, 10); a.circle(440, 200, 184, a.lin(430, 20, 430, 372, (0, C), (.62, C), (1, kc(.55))))
    for i in range(5): a.rect(240, 262 + i * 24, 380, 3 + i * 3, K)
    # a derelict car park, seven floors of it
    for m in (0, 1):
        for i in range(6):
            y = 70 + i * 78; q = (lambda x: x) if not m else (lambda x: 768 - x); w = (150, 178, 162, 190, 170, 200)[i]
            a.path('M%s %sL%s %sL%s %sL%s %sZ' % tuple(f(v) for v in (q(-20), y, q(w), y + 14, q(w), y + 34, q(-20), y + 28)), W, K, 6)
            a.poly([(q(-20), y + 28), (q(w - 14), y + 34), (q(w - 14), y + 84), (q(-20), y + 80)], K); [a.rect(q(24 + j * 46) - 7, y + 30, 14, 52, k(.55)) for j in range(3)]
            for j in range(3): a.circle(q(40 + j * 44), y + 46, 5, G)
    a.path('M-20 470L250 392L320 410L300 560L-20 560Z', W, K, 9); [a.poly([(30 + i * 52, 462 - i * 15), (58 + i * 52, 454 - i * 15), (34 + i * 58, 540), (0 + i * 56, 540)], K) for i in range(5)]    # the ramp they left from
    def crates(a):
        for x, y, t in ((-86, -34, -4), (-48, -32, 3), (-70, -66, -7)):
            with a.group('translate(%d %d) rotate(%d)' % (x, y, t)): a.rect(-20, -14, 40, 28, G, K, 5, 3); a.rect(-14, -9, 28, 12, W, K, 3); a.circle(-6, -3, 3.4, K); a.circle(6, -3, 3.4, K)
        a.line(-108, -14, -62, -84, W, 5); a.line(-62, -84, -26, -16, W, 5)
    for m, (x, y) in enumerate(((296, 384), (336, 346), (250, 408))): a.brush([(x, y), (x - 90, y + 34 + m * 8), (x - 190, y + 76)], [15, 9, 1], G)
    bike(a, 442, 262, 1.46, -15, G, W, crates)
    for i, (x, y, t) in enumerate(((246, 236, 24), (196, 286, -30), (166, 214, 60), (290, 176, -14))):                                       # and one gets away from them
        with a.group('translate(%d %d) rotate(%d) scale(%s)' % (x, y, t, (1.05, .9, .7, .8)[i])): a.rect(-28, -19, 56, 38, C if i % 2 else G, K, 8, 4); a.rect(-20, -12, 40, 16, W, K, 4); a.circle(-9, -4, 5, K); a.circle(9, -4, 5, K)
    bike(a, 664, 420, .74, 6, G, C)
    return a

def lightning_rod():
    a = Art(768, 512, 77); a.bg(K); a.bg(a.lin(0, 0, 0, 512, (0, kg(1)), (.5, kg(.55)), (1, K)))
    a.hatch(0, 180, 768, 300, 46, 80, 74, 4, W)
    # the storm points
    cloud = [(-40, -40), (-40, 92), (60, 132), (150, 104), (238, 142), (330, 110), (430, 138), (520, 100), (610, 132), (700, 96), (808, 120), (808, -40)]
    a.blob(cloud, K, W, 12); a.blob(cloud, K); [a.brush([(x, 26 + i % 2 * 26), (x + 44, 60 + i % 2 * 20), (x + 100, 34 + i % 2 * 26)], [2, 15, 2], G) for i, x in enumerate(range(-20, 760, 96))]
    def finger(pts, w, k0=20):
        a.brush(pts, [w + k0] * 3, K, caps=True, per=10); a.brush(pts, [w + 7] * 3, W, caps=True, per=10); a.brush(pts, [w] * 3, C, caps=True, per=10)
    finger([(334, 176), (270, 200), (236, 246)], 38)                                                                                    # the thumb
    palm = [(318, 40), (330, 110), (316, 168), (330, 226), (470, 226), (494, 160), (478, 100), (490, 40)]
    a.poly(palm, K, K, 26); a.poly(palm, W, W, 9); a.poly(palm, C)
    finger([(456, 196), (474, 262), (478, 322)], 40)                                                                                     # one finger is enough
    a.poly([(452, 150), (482, 150), (482, 214), (452, 220)], C)
    for x in (346, 384, 420): finger([(x, 196), (x - 2, 232), (x + 2, 240)], 33, 16)
    for x in (346, 384, 420): a.brush([(x - 12, 216), (x + 1, 224), (x + 14, 216)], [3, 7, 3], K)
    a.gouge(470, 268, 488, 266, 6, K); a.gouge(464, 232, 482, 228, 6, K); a.path('M468 330Q478 352 492 330L490 312L470 312Z', W, K, 6)
    a.brush([(352, 60), (360, 110), (352, 160)], [3, 9, 2], K); a.brush([(446, 60), (440, 100), (452, 140)], [3, 9, 2], K)
    z = [(474, 348), (516, 352), (498, 380), (522, 382), (478, 432), (488, 398), (464, 396)]; a.poly(z, K, K, 18); a.poly(z, W, W, 6); a.poly(z, C)
    a.burst(488, 424, 34, 80, 12, W, K, 9)
    # it wanted you; you led it onto them
    a.path('M-20 452Q200 414 384 446T788 430L788 540L-20 540Z', K, W, 9)
    for x, y, s, hit in ((490, 424, .96, 1), (610, 420, .74, 0), (698, 414, .66, 0)):
        with a.group('translate(%d %d) scale(%s)' % (x, y, s)):
            a.pilot(dict(head=(0, -74), neck=(0, -40), hip=(0, 26), arms=[((-40, -58), (-58, -96)), ((40, -58), (60, -94))], legs=[((-18, 58), (-28, 92)), ((20, 58), (32, 92))], look=0), .84, K if not hit else W, W if not hit else K, G if not hit else K, G if not hit else C, 14)
            if hit: [a.line(-14, -28 + i * 14, 14, -28 + i * 14, K, 5) for i in range(4)]; a.line(0, -36, 0, 24, K, 5)
    flyer(a, 150, 366, 1.12, -20, hot=C); a.brush([(200, 372), (330, 430), (440, 470)], [5, 9, 2], C); a.brush([(180, 400), (300, 452), (400, 486)], [4, 7, 2], W)
    return a

def the_heist():
    a = Art(768, 512, 78); a.bg(K)
    for i in range(9):
        for j in range(6): a.rect(-10 + i * 90, -10 + j * 90, 80, 80, kc(.62) if (i + j) % 2 else kc(.4), K, 5, 8); a.circle(8 + i * 90, 8 + j * 90, 5, W)
    # the door, open by a crack of gold
    cx, cy = 330, 250; a.circle(cx + 40, cy + 6, 246, K); a.circle(cx + 40, cy + 6, 236, G); a.rays(cx + 40, cy + 6, 236, 30, W, .5, 3)
    for i in range(12): p = pol(cx, cy, 226, i * 30 + 8); a.rect(p[0] - 19, p[1] - 19, 38, 38, W, K, 8, 5, i * 30 + 8)
    a.circle(cx, cy, 222, W, K, 14); a.circle(cx, cy, 196, C, K, 10); a.circle(cx, cy, 196, a.rad(cx - 60, cy - 80, 300, (0, C), (.6, C), (1, kc(.7)))); a.circle(cx, cy, 142, K, W, 8)
    for i in range(24): a.circle(*pol(cx, cy, 170, i * 15), 6, K)
    # it has teeth for a lock and an eye for a keyhole
    a.circle(cx, cy, 118, W, K, 6); a.circle(cx, cy, 118, a.rad(cx, cy, 120, (0, W), (.7, W), (1, k(.45)))); [a.brush([pol(cx, cy, 116, t), pol(cx, cy, 92, t + 6), pol(cx, cy, 70, t - 3)], [5, 4, 1], C) for t in range(10, 360, 26)]
    a.circle(cx + 8, cy + 4, 62, G, K, 8); a.path('M%d %dA24 24 0 1 1 %d %dL%d %dL%d %dZ' % (cx - 6, cy + 14, cx + 22, cy + 14, cx + 34, cy + 56, cx - 18, cy + 56), K, K, 5); a.circle(cx + 26, cy - 18, 9, W)
    # three locks: two down
    def lock(x, y, s, t, broken):
        with a.group('translate(%d %d) rotate(%d) scale(%s)' % (x, y, t, s)):
            a.path('M-26 -6L-26 -40Q-26 -70 0 -70Q26 -70 26 -40L26 %d' % (-32 if broken else -6), None, K, 27); a.path('M-26 -6L-26 -40Q-26 -70 0 -70Q26 -70 26 -40L26 %d' % (-32 if broken else -6), None, W, 13)
            a.rect(-44, -10, 88, 70, G, K, 11, 9); a.circle(0, 18, 11, K); a.path('M-6 20L6 20L9 44L-9 44Z', K)
    lock(604, 90, 1.0, 16, 1); lock(700, 200, .94, -22, 1); lock(640, 316, 1.06, 6, 0)
    # and a hand that should not be here
    a.brush([(800, 560), (680, 500), (560, 440)], [130, 104, 78], K, W, 9); a.brush([(800, 560), (680, 500), (566, 444)], [116, 90, 64], K); a.brush([(700, 470), (650, 540)], [26, 26], C, W, 6)
    fist(a, 536, 424, 1.08, -62, K, W, 7, K); a.brush([(520, 400), (452, 330), (392, 278)], [13, 9, 5], W, K, 7); a.path('M392 278L372 280L380 262Z', W, K, 5)
    for x, y in ((600, 172), (652, 134), (736, 264), (568, 152)): a.shard(x, y, 15, W, K, 5)
    return a

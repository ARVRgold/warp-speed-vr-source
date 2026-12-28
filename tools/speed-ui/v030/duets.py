"""The four secret duets: night prints (black sheet, family ink, gold as the third pull)."""
from riffs_noise_nerve import *

def mains_hum():
    a = art(41); a.bg(K); a.circle(256, 214, 208, G); a.circle(256, 214, 208, a.lin(0, 0, 0, 420, (0, kg(0)), (.55, kg(.1)), (1, kg(.9)))); 
    for r in range(196, 74, -11): a.circle(256, 214, r, None, K, 3.4)
    a.circle(256, 214, 70, K); a.circle(256, 214, 62, C); a.circle(256, 214, 9, K)
    for t in (212, 32): a.poly([pol(256, 214, 74, t - 6), pol(256, 214, 200, t - 7), pol(256, 214, 200, t + 7), pol(256, 214, 74, t + 6)], W)
    # the road, live from here to the horizon
    a.poly([(238, 330), (274, 330), (560, 580), (-48, 580)], K, W, 12); a.poly([(238, 330), (274, 330), (560, 580), (-48, 580)], K); a.poly([(238, 330), (242, 330), (-8, 580), (-48, 580)], C); a.poly([(270, 330), (274, 330), (560, 580), (520, 580)], C)
    for q in (0, .16, .4, .74): y0, y1 = 336 + 240 * q, 336 + 240 * min(1, q * 1.25 + .1); w0, w1 = 2 + 20 * q, 2 + 20 * min(1, q * 1.25 + .1); a.poly([(256 - w0, y0), (256 + w0, y0), (256 + w1, y1), (256 - w1, y1)], G)
    # pylons marching in, a record for every insulator
    def pylon(x, y, s, m):
        with a.group('translate(%s %s) scale(%s %s)' % (f(x), f(y), f(s * m), f(s))):
            legs = 'M-58 0L-12 -330L12 -330L58 0L40 0L0 -250L-40 0Z'; a.path(legs, K, K, 34); a.path('M-122 -262L122 -262L0 -306ZM-96 -184L96 -184L0 -222Z', K, K, 34)
            a.path('M-50 0L-10 -330L10 -330L50 0M-42 -56L34 -112L-28 -168L22 -224M42 -56L-34 -112L28 -168L-22 -224M-122 -262L122 -262L0 -306ZM-96 -184L96 -184L0 -222Z', None, W, 12)
            for px, py in ((-112, -224), (112, -224), (-86, -146), (86, -146)): a.line(px, py - 38, px, py, W, 9); a.circle(px, py, 30, W); a.circle(px, py, 25, K); a.circle(px, py, 12, C)
    for x, y, s in ((186, 372, .30), (92, 484, .66)): pylon(x, y, s, 1); pylon(512 - x, y, s, 1)
    for m in (-1, 1): a.bolt(256 + m * 112, 384, 256 + m * 20, 446, 24, W, K, 8, 2, .5)
    a.bolt(268, 336, 246, 566, 66, C, K, 9, 3, .62)
    return a

def pinball():
    a = art(42); a.bg(K); a.bg(a.rad(256, 300, 420, (0, kc(.55)), (.6, kc(.8)), (1, K)))
    path = [(396, 590), (430, 420), (128, 372), (398, 236), (150, 128), (286, 66)]
    for i in range(len(path) - 1):                                                                              # where you have been
        (x1, y1), (x2, y2) = path[i], path[i + 1]; a.line(x1, y1, x2, y2, K, 44); 
    for i in range(len(path) - 1): (x1, y1), (x2, y2) = path[i], path[i + 1]; a.line(x1, y1, x2, y2, G, 26); a.line(x1, y1, x2, y2, W, 8)
    # bumpers with faces
    def bumper(x, y, r, tilt, mood):
        a.burst(x, y, r * 1.06, r * 1.52, 16, C, K, 8, .14, tilt); a.circle(x, y, r * 1.06, K, W, 7); a.circle(x, y, r * .88, W, K, 5); a.skull(x, y + r * .02, r * .0066, tilt, W, K, jaw=mood, line=8, cracks=False)
    bumper(100, 372, 74, -12, 16); bumper(430, 226, 74, 12, 16); bumper(116, 112, 70, -8, 16)
    # you
    a.burst(300, 64, 66, 118, 14, W, K, 9, .2)
    with a.group('translate(300 64) rotate(-24) scale(1.36)'):
        for i in range(7): t = -170 + i * 23; a.poly([pol(0, 0, 32, t - 10), pol(0, 0, 32, t + 10), pol(0, 0, 66, t)], C, K, 6)
        a.circle(0, 0, 40, K, W, 5); a.path('M-6 -16L36 -12Q42 4 34 16L-6 13Q-14 0 -6 -16Z', G, K, 4); a.path('M22 -9L30 -8L24 11L16 11Z', W); a.brush([pol(0, 0, 31, t) for t in (150, 180, 210, 240)], [0, 7, 7, 0], W)
    # flippers
    for m in (-1, 1):
        with a.group('translate(%d 508) scale(%d 1) rotate(%d)' % (256 + m * 150, -m, 20 if m < 0 else -18)): d = 'M0 -32Q32 -32 60 -26L148 -10Q160 0 148 12L60 26Q32 32 0 32A32 32 0 0 1 0 -32Z'; a.path(d, W, K, 15); a.path(d, W, K, 8); a.path('M20 -18L132 -4L132 5L20 18Z', C); a.circle(0, 0, 14, K); a.circle(0, 0, 6, W)
    for x, y, t in ((470, 330, 0), (38, 250, 0), (246, 300, 0), (268, 180, 0), (482, 110, 0), (210, 440, 0)): a.circle(x, y, 13, G, K, 6); a.circle(x - 3, y - 4, 4, W)
    return a

def full_chord():
    a = art(43); a.bg(K); a.rays(256, 270, 560, 24, C, .46, 3); a.circle(256, 270, 196, K); a.burst(256, 270, 168, 214, 24, G, K, 9, .12); a.circle(256, 270, 152, K); a.circle(256, 270, 152, a.rad(256, 270, 152, (0, kc(.1)), (1, kc(.9))))
    # one round, six strings, ready to go off
    with a.group('translate(256 566) rotate(5)'):
        tip = 'M-60 -350Q-58 -452 0 -540Q58 -452 60 -350Z'; case = 'M-74 -36L-74 -318L-60 -350L60 -350L74 -318L74 -36Z'
        for i in range(3):                                                                                    # tuning pegs
            y = -112 - i * 84
            for m in (-1, 1): a.rect(m * 88 - 18, y - 8, 36, 16, W, K, 8); a.path('M%d %dQ%d %d %d %dQ%d %d %d %dZ' % (m * 104, y - 12, m * 128, y - 36, m * 146, y, m * 128, y + 36, m * 104, y + 12), G, K, 9); a.gouge(m * 116, y - 8, m * 130, y - 14, 6, W)
        for d in (tip, case): a.path(d, K, W, 24)
        a.path(tip, C, K, 11); a.path(case, W, K, 11); a.path('M30 -356Q32 -440 6 -520Q52 -446 54 -356Z', kc(.6)); a.path('M44 -44L66 -44L66 -314L50 -342L44 -342Z', k(.55)); a.path('M-66 -44L-58 -44L-58 -330L-66 -314Z', k(.3))
        for i in range(6): x = -45 + i * 18; a.path('M%d -44L%d -340Q%d -420 0 -500' % (x, x, int(x * .72)), None, K, 7.4 - i * .8)
        a.rect(-74, -326, 148, 16, K); a.path('M-86 -36L86 -36L86 0L-86 0Z', W, K, 11); a.rect(-80, -52, 160, 14, K); a.brush([(-34, -372), (-30, -430), (-8, -484)], [0, 13, 0], W)
        for i in range(3): a.circle(-45 + i * 36, -112 - i * 84, 9, G, K, 5)
    for t in range(-160, -10, 25): a.gouge(*pol(252, 150, 150, t), *pol(252, 150, 206, t), 15, W)
    return a

def cash_out():
    a = art(44); a.bg(K); a.burst(258, 236, 190, 420, 21, C, None, 0, .24, 6); a.burst(258, 250, 170, 262, 19, K, None, 0, .2); a.burst(258, 250, 150, 232, 19, G, None, 0, .2, 3)
    a.poly([(-20, 580), (60, 470), (452, 470), (540, 580)], K, W, 9)
    for i in range(4): x = 70 + i * 104; a.poly([(x, 508), (x + 58, 508), (x + 52 + (i - 1.5) * 16, 526), (x - 8 + (i - 1.5) * 16, 526)], C)
    # it pays out
    for x, y, s, r in ((86, 116, .8, -20), (420, 96, .9, 18), (262, 54, .84, 4), (470, 250, .56, 30), (40, 262, .56, -34)): a.heart(x, y, s, C, K, 13, r); a.heart(x, y, s, C, W, 4, r); a.gouge(x - 22 * s, y - 26 * s, x - 8 * s, y - 42 * s, 7 * s, W)
    for x, y, r in ((166, 104, -28), (350, 90, 24), (36, 186, -62), (480, 180, 60), (130, 190, -44), (400, 186, 40)): a.bullet(x, y, 70, 23, r, W, G, sw=6)
    for x, y in ((210, 130), (312, 124), (440, 326), (70, 336), (232, 30), (376, 32)): a.circle(x, y, 14, G, K, 6); a.circle(x, y, 7, None, K, 3)
    # the pig is the bomb
    with a.group('translate(256 350) rotate(-5)'):
        for x in (-86, -34, 50, 100): a.path('M%d 70L%d 70L%d 128L%d 128Z' % (x - 24, x + 22, x + 16, x - 18), K, W, 9)
        body = [(-150, 10), (-136, -60), (-70, -104), (20, -108), (100, -84), (140, -30), (140, 40), (90, 92), (0, 106), (-90, 90), (-138, 56)]
        a.blob(body, K, W, 22); a.path('M-154 -26L-204 -30Q-214 6 -202 40L-150 40Z', K, W, 10)
        a.path('M-128 -66L-138 -132L-74 -104Z', K, W, 10); a.path('M-70 -92L-62 -152L-14 -108Z', K, W, 10); a.path('M-60 -100L-54 -134L-28 -108Z', C)
        a.blob(body, K); a.oval(-203, 5, 15, 34, C, K, 7); a.oval(-204, -7, 4, 7, K); a.oval(-203, 17, 4, 7, K)
        a.path('M-132 -30L-86 -14Q-92 14 -118 10Q-134 2 -132 -30Z', G); a.circle(-110, -8, 7, K); a.path('M-138 -40L-80 -18', None, W, 8)
        a.path('M-152 52Q-120 76 -84 52L-92 74Q-120 90 -146 68Z', W); [a.line(-138 + i * 14, 58, -136 + i * 14, 76, K, 4) for i in range(4)]
        a.rect(-16, -100, 80, 15, G, K, 6, rot=4); a.brush([(-56, -78), (20, -84), (92, -54)], [0, 14, 0], W); a.bolt(60, -90, 34, 60, 22, C, kinks=3, amp=.3); a.bolt(48, -20, 120, 30, 13, C, kinks=2, amp=.3)
        with a.clip(catmull(body)): a.brush([(150, -30), (130, 50), (60, 100), (-20, 112)], [20, 40, 30, 20], kc(.55))
        # curly tail, already lit
        t = [(138, -10), (176, -20), (190, -50), (166, -62), (158, -38), (190, -24), (220, -50), (214, -92)]; a.curve(t, W, 19); a.curve(t, K, 9); a.burst(212, -100, 20, 54, 12, W, K, 7, .3); a.burst(212, -100, 10, 28, 10, G, None, 0, .3)
    return a

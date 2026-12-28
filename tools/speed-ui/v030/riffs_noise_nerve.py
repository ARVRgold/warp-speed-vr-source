"""Riff posters, NOISE and NERVE families, on the same 512 x 560 picture."""
from riffs_gas_road import *

def power_chord():
    a = art(21); a.bg(C); a.rays(256, 236, 520, 22, K, .52, 5); a.burst(256, 240, 196, 262, 26, K, None, 0, .12); a.burst(256, 240, 178, 236, 26, C, None, 0, .12, 3)
    # skull splitting along the pick
    a.skull(256, 296, 1.62, 0, W, K, jaw=18, line=8, cracks=False)
    for x2, y2, w in [(146, 178, 17), (366, 176, 17), (206, 276, 15), (312, 262, 13), (170, 232, 11), (344, 226, 11)]: a.bolt(256, 176, x2, y2, w, K, kinks=3, amp=.24)
    for x, y, s, t in [(128, 92, 34, 20), (392, 92, 36, 80), (86, 156, 22, 50), (430, 168, 22, 10), (176, 40, 20, 0), (344, 38, 18, 30)]: a.shard(x, y, s, W, K, 8, t)
    with a.group('translate(262 100) rotate(11)'):
        d = 'M0 118Q-28 84 -74 2Q-98 -46 -62 -70Q-30 -88 0 -88Q30 -88 62 -70Q98 -46 74 2Q28 84 0 118Z'
        a.path(d, K, W, 20); a.path(d, K); a.path('M0 100Q-26 70 -64 -2Q-80 -38 -54 -58Q-28 -74 0 -74Q28 -74 54 -58Q80 -38 64 -2Q26 70 0 100Z', None, C, 7)
        a.bolt(18, -58, -12, 66, 38, C, kinks=2, amp=.34); a.gouge(-62, -30, -40, 18, 9, W)
    a.path('M172 172Q216 150 256 176Q300 146 346 172L330 190Q296 170 256 198Q214 172 186 190Z', K)
    return a

def downstroke():
    a = art(22); a.bg(K); a.circle(256, 260, 330, a.rad(256, 330, 330, (0, kc(.2)), (.5, kc(.62)), (1, K)))
    # three strokes in the time of one: the blade leaves two prints behind it
    def blade(y, fill, st, sw, tip=None):
        d = 'M116 %sL396 %sL396 %sQ330 %s 256 %sQ182 %s 116 %sZ' % tuple(f(v) for v in (y, y, y + 86, y + 142, y + 224, y + 142, y + 86))
        a.path(d, fill, st, sw); return d
    blade(-32, kc(.62), None, 0); blade(56, kc(.3), None, 0); 
    for x in (132, 172, 212, 300, 340, 380): a.gouge(x, -20, x, 190, 8, W)
    d = blade(168, C, K, 14); a.path('M116 240Q182 298 256 380Q330 298 396 240L396 254Q330 310 256 392Q182 310 116 254Z', W, K, 6)
    a.path('M140 186L372 186L372 198L140 198Z', K); a.circle(256, 246, 20, K); a.circle(256, 246, 9, W); a.gouge(150, 214, 190, 262, 12, W); a.gouge(338, 212, 366, 212, 8, K)
    # frame: two guitar necks, six strings to pull
    for x, m in ((62, 1), (450, -1)):
        a.rect(x - 34, -30, 68, 600, K, W, 9); a.rect(x - 27, -30, 54, 600, W); a.rect(x + (10 if m > 0 else -24), -30, 14, 600, k(.5))
        for i in range(9): a.rect(x - 27, 18 + i * 62, 54, 9, K)
        for i in (1, 3, 5): a.circle(x - 3 * m, 54 + i * 62, 10, C, K, 5)
    a.path('M20 -10L492 -10L492 22L20 22Z', W, K, 9)
    # the block, and the next round waiting on it
    a.path('M96 470L416 470L440 580L72 580Z', W, K, 10); a.path('M330 474L410 474L430 580L340 580Z', k(.5)); a.path('M196 470Q256 530 316 470Z', K)
    for i in range(6): a.gouge(110 + i * 34, 494 + (i % 2) * 14, 150 + i * 34, 498 + (i % 2) * 14, 6, K)
    a.bullet(256, 508, 104, 46, 0, W, C)
    for x, y, r in ((182, 430, -30), (330, 430, 30), (160, 460, -60), (352, 460, 60)): a.gouge(x, y, x + math.sin(math.radians(r)) * 44, y - math.cos(math.radians(r)) * 44, 12, C)
    return a

def feedback_loop():
    a = art(23); a.bg(W); a.bg(a.rad(256, 262, 400, (0, W), (.55, W), (1, k(.6)))); a.circle(256, 266, 226, C); a.circle(256, 266, 84, W); a.circle(256, 266, 72, K); a.bolt(286, 206, 226, 330, 44, C, W, 7, 2, .32)
    for i in range(24): t = i * 15; a.gouge(*pol(256, 266, 238, t), *pol(256, 266, 262 + 16 * (i % 2), t), 11, K)
    # a snake that swallowed its own lead
    R = 158; ang = list(np.linspace(-38, 236, 30)); ring = [pol(256, 266, R + 5 * math.sin(math.radians(t * 5)), t) for t in ang]; wd = list(np.interp(np.linspace(0, 1, 30), [0, .06, .4, .85, 1], [72, 76, 86, 58, 30]))
    a.brush(ring, [w + 24 for w in wd], W, per=6); a.brush(ring, wd, K, per=6)
    s, L, Rr = sides(ring, wd, 6); n = len(s)
    for i in range(6, n - 10, 7):                                                                             # diamond back
        c0, l, r = s[i], L[i], Rr[i]; e = s[min(i + 3, n - 1)]; b = s[max(i - 3, 0)]; a.poly([b, c0 + (l - c0) * .42, e, c0 + (r - c0) * .42], C)
        a.gouge(*(c0 + (l - c0) * .96), *(c0 + (l - c0) * .66), 5, W)
    # head, jaws wide, and the plug it is about to regret
    hx, hy = pol(256, 266, R, -38)
    with a.group('translate(%s %s) rotate(-122) scale(1.3 -1.3)' % (f(hx), f(hy))):
        up = 'M-30 -34Q-6 -62 30 -66Q84 -66 116 -44Q104 -34 74 -32Q40 -28 22 -8L-30 -2Z'; lo = 'M-30 -4L20 0Q40 22 72 34Q96 42 92 52Q58 66 18 54Q-14 48 -30 32Z'
        for d in (up, lo): a.path(d, K, W, 14)
        a.path('M10 -8Q40 -26 80 -30L66 32Q36 20 14 4Z', C); a.path(up, K); a.path(lo, K)
        a.oval(34, -48, 14, 9, W, rot=-6); a.poly([(32, -57), (38, -57), (35, -39)], K); a.path('M8 -60L56 -60', None, C, 7)
        for i in range(6): t = i / 5; a.poly([(-30 + t * 56, -36 - 22 * t), (-14 + t * 56, -42 - 20 * t), (-40 + t * 50, -78 - 20 * t)], C, K, 5)
    tx, ty = ring[-1]
    with a.group('translate(%s %s) rotate(-28)' % (f(tx), f(ty))):
        a.rect(-14, -26, 58, 52, K, W, 9, 6)
        for i in range(4): a.rect(-4 + i * 11, -20, 5, 40, W)
        a.path('M44 -13L98 -13L102 -9L108 -15L128 0L108 15L102 9L98 13L44 13Z', W, K, 8); a.rect(68, -13, 7, 26, K); a.rect(86, -13, 7, 26, K)
    with a.group('translate(%s %s) rotate(-122) scale(1.3 -1.3)' % (f(hx), f(hy))):
        for p in ([(98, -40), (112, -42), (96, -8)], [(76, -33), (88, -35), (74, -6)], [(74, 36), (86, 40), (88, 14)], [(54, 28), (64, 32), (66, 10)]): a.poly(p, W, K, 4)
    return a

def clock_runner(a, body, face, line, ink=True):
    """An alarm clock that has started without you, drawn about 300 wide around (0, 0)."""
    def boot(x, y, r, m=1):
        with a.group('translate(%s %s) rotate(%s) scale(%s 1)' % (f(x), f(y), f(r), f(m))): a.path('M-18 -30L20 -30L22 4Q58 8 60 32L-22 32Z', body, line, 7); a.rect(-24, 26, 86, 11, body, line, 4)
    a.brush([(-30, 96), (-92, 132), (-156, 100)], [22, 22, 18], body, line, 7); boot(-172, 92, 74)
    a.brush([(36, 100), (104, 122), (106, 186)], [22, 22, 18], body, line, 7); boot(108, 204, -14)
    a.brush([(-112, 20), (-160, 44), (-148, 86)], [18, 17, 15], body, line, 7); a.circle(-146, 92, 17, body, line, 7)
    a.brush([(112, 6), (166, 18), (182, -34)], [18, 17, 15], body, line, 7); a.circle(184, -44, 17, body, line, 7)
    for m in (-1, 1):
        with a.group('rotate(%s)' % f(m * 32)): a.path('M-50 -122Q-46 -170 0 -172Q46 -170 50 -122Z', body, line, 8); a.rect(-6, -126, 12, 16, body)
    a.rect(-7, -176, 14, 60, body, line, 6); a.rect(-24, -188, 48, 20, body, line, 7, r=6)
    a.circle(0, 0, 122, body, line, 9); a.circle(0, 0, 122, body); a.circle(0, 0, 96, face)

def double_time():
    a = art(24); a.bg(C); a.bg(a.lin(0, 0, 512, 300, (0, kc(.5)), (.6, kc(.04)), (1, C)))
    for y, L, w in [(70, 180, 14), (128, 120, 20), (214, 90, 16), (300, 70, 22), (372, 150, 14), (420, 110, 18)]: a.gouge(-60, y, L, y - 6, w, W); a.gouge(-60, y + 18, L * .7, y + 13, w * .5, K)
    a.path('M-10 474L530 456L530 570L-10 570Z', K)
    for i in range(7): x = i * 92 - 40; a.path('M%d 512L%d 510L%d 526L%d 528Z' % (x, x + 54, x + 44, x - 12), C)
    # the same clock printed twice: once in tint, once in black
    with a.group('translate(170 244) rotate(2) scale(1.18)'): clock_runner(a, kc(.62), kc(.24), W)
    a.oval(300, 484, 150, 18, kc(.8))
    with a.group('translate(300 256) rotate(10) scale(1.14)'):
        clock_runner(a, K, W, W)
        for i in range(12): t = i * 30; a.line(*pol(0, 0, 88, t), *pol(0, 0, 70 if i % 3 == 0 else 78, t), K, 11 if i % 3 == 0 else 7)
        for m in (-1, 1): a.path('M%d -34Q%d -56 %d -30Q%d 6 %d 4Q%d 2 %d -34Z' % (m * 12, m * 34, m * 56, m * 52, m * 34, m * 14, m * 12), K); a.circle(m * 32 + 7, -18, 8, C)
        a.path('M10 -48L60 -66M-10 -48L-60 -66', None, K, 10)
        a.path('M-50 24Q0 40 50 24Q46 70 0 72Q-46 70 -50 24Z', K); a.path('M-42 31Q0 45 42 31L40 42Q0 55 -40 42Z', W)
        for i in range(5): t = i * 72 - 90; a.line(-26 + i * 13, 36, -26 + i * 13, 48, K, 4)
        a.brush([pol(0, 0, 110, t) for t in range(196, 262, 11)], [0, 9, 12, 8, 0], W)
    for t in (-128, -112, -96): a.gouge(*pol(330, 60, 60, t), *pol(330, 60, 96, t), 12, K)
    for t in (-52, -36, -20): a.gouge(*pol(380, 80, 60, t), *pol(380, 80, 96, t), 12, K)
    return a

def fist(a, x, y, s, rot, fill=K, line=W, sw=7, glove=C):
    """A clenched fist seen from the front of the knuckles, holding something that runs along y."""
    with a.group('translate(%s %s) rotate(%s) scale(%s)' % (f(x), f(y), f(rot), f(s))):
        a.path('M-60 -46Q-68 -60 -46 -64L52 -58Q70 -54 68 -36L66 42Q60 62 34 62L-40 60Q-62 56 -62 34Z', fill, line, sw)
        for i in range(4): a.rect(-66, -58 + i * 29, 84, 27, fill, line, sw * .8, r=12)
        for i in range(4): a.poly([(-52, -52 + i * 29), (-34, -52 + i * 29), (-43, -36 + i * 29)], glove)
        a.path('M10 -66Q52 -76 60 -44Q62 -20 30 -18L-6 -22Q-20 -40 10 -66Z', fill, line, sw * .8)

def smashed_guitar():
    a = art(25); a.bg(C); a.burst(196, 430, 210, 620, 19, K, None, 0, .2, 4); a.burst(196, 440, 190, 300, 19, W, K, 11, .2, 9); a.path('M-10 498L530 470L530 570L-10 570Z', K, W, 8)
    for x2, y2 in ((20, 560), (150, 572), (330, 566), (490, 536)): a.bolt(206, 494, x2, y2, 20, C, kinks=3, amp=.28)
    # the body, still one guitar for another tenth of a second
    with a.group('translate(178 372) rotate(38) scale(1.12)'):
        body = 'M-22 -96Q-34 -134 -70 -128Q-112 -118 -108 -70Q-104 -40 -88 -18Q-108 10 -118 52Q-122 116 -52 126Q8 134 62 116Q116 94 104 40Q96 10 74 -10Q82 -44 84 -72Q82 -104 54 -104Q30 -102 22 -84Z'
        a.path(body, W, W, 34); a.path(body, W, K, 15); a.path('M84 -72Q82 -44 74 -10Q96 10 104 40Q116 94 62 116Q30 124 0 125Q70 100 74 50Q74 20 50 -8Q64 -40 62 -100Q82 -98 84 -72Z', k(.5))
        a.path('M-18 -84L20 -78Q44 -30 34 4Q66 40 44 74L-40 84Q-70 40 -30 6Q-44 -40 -18 -84Z', C, K, 7)
        for y in (-34, 8): a.rect(-32, y, 62, 24, K, W, 5, r=5); [a.circle(-22 + q * 8.5, y + 12, 2.6, W) for q in range(6)]
        a.rect(-34, 50, 68, 13, K); a.circle(-70, 70, 11, K); a.circle(-58, 98, 11, K); a.circle(72, 78, 9, K)
        a.path('M-108 60L-62 26L-84 8L-20 -16L-40 -34L14 -60L44 -20L20 0L62 24L30 40L96 66L52 44L70 22L34 2L58 -22L18 -76L-54 -36L-36 -20L-104 8L-80 28Z', K)
    # neck: still in the hands, broken off at the joint
    with a.group('translate(346 180) rotate(38)'):
        nk = [(-26, 122), (-16, 84), (-6, 126), (5, 82), (14, 118), (26, 88), (22, -190), (-22, -190)]; a.poly(nk, W, W, 30); a.poly(nk, W, K, 12)
        for i in range(9): a.rect(-22, 58 - i * 30, 44, 6, K)
        for i in (0, 2, 4, 6): a.circle(0, 45 - i * 30, 6, C, K, 4)
    a.brush([(570, 40), (500, 60), (430, 86)], [92, 80, 66], K, W, 11); fist(a, 418, 92, .92, 38); a.brush([(570, 236), (480, 210), (368, 168)], [92, 80, 66], K, W, 11); fist(a, 364, 164, .92, 38)
    for p in ([(262, 280), (206, 200), (120, 210), (76, 140), (120, 96)], [(276, 290), (330, 330), (420, 316), (468, 372), (430, 420)], [(252, 276), (180, 250), (90, 262), (44, 214)]): a.curve(p, W, 13); a.curve(p, K, 5)
    for x, y, s, t in [(60, 330, 28, 10), (36, 440, 20, 60), (366, 430, 28, 30), (430, 470, 18, 0), (252, 120, 18, 40), (336, 376, 16, 80), (300, 226, 15, 20)]: a.shard(x, y, s, W, K, 8, t)
    return a

def rocket(a, x, y, s, rot):
    """Flying up its own -y axis, tail flame at the origin."""
    with a.group('translate(%s %s) rotate(%s) scale(%s)' % (f(x), f(y), f(rot), f(s))):
        a.path('M-20 0L-32 70L-12 48L0 120L12 48L32 70L20 0Z', W, K, 9)
        for m in (-1, 1): a.path('M%d -6L%d 22L%d -26L%d -64Z' % (m * 24, m * 62, m * 62, m * 26), K, W, 8)
        d = 'M-29 0L-29 -120Q-28 -176 0 -212Q28 -176 29 -120L29 0Z'; a.path(d, K, W, 14); a.path(d, W, K, 8); a.path('M-29 -118Q-28 -176 0 -212Q28 -176 29 -118Z', K); a.path('M10 -4L24 -4L24 -108L10 -108Z', k(.5)); a.rect(-29, -78, 58, 18, C, K, 6); a.rect(-29, -16, 58, 16, K); a.gouge(-16, -130, -5, -184, 8, W)

def wall_of_sound():
    a = art(26); a.bg(C); a.speed(256, 420, 250, 700, 50, K, 26, 180, 360)
    for t in (-42, 0, 42):                                                                                    # smoke
        for i in range(9):
            q = i / 8; x, y = pol(256, 432, 40 + q * 104, t - 90); r = 15 + 16 * q + a.r.uniform(-3, 5); a.circle(x + a.r.uniform(-7, 7), y, r, W, K, 9)
        for i in range(9): q = i / 8; x, y = pol(256, 432, 40 + q * 104, t - 90); a.circle(x, y, 12 + 14 * q, W)
    for t, s in ((-42, .84), (42, .84), (0, .98)): x, y = pol(256, 440, 170 if t else 188, t - 90); rocket(a, x, y, s, t)
    # the wall
    for i in range(3):
        x = -24 + i * 188; top = 402 + (0 if i == 1 else 26); a.rect(x, top, 184, 190, K, W, 9, r=8); a.rect(x + 12, top + 12, 160, 24, W, r=3)
        for q in range(7): a.circle(x + 26 + q * 21, top + 24, 6.5, K)
        a.cone(x + 92, top + 100, 62)
        for px, py in ((8, 8), (176, 8)): a.circle(x + px, top + py, 7, C)
    a.burst(256, 494, 40, 104, 15, C, K, 9, .25); a.burst(256, 494, 24, 56, 12, W, K, 6, .25)
    return a

# ------------------------------------------------------------------------------------------------ NERVE

def thick_skin():
    a = art(31); a.bg(C); a.bg(a.lin(512, 0, 0, 460, (0, C), (.45, kc(.1)), (1, kc(.65)))); a.rays(420, 250, 640, 26, kc(.72), .34, 5)
    with a.group('translate(4 118) scale(.80)'):
        # rhino in profile, nose to the right
        head = [(-40, 60), (60, 36), (150, 34), (214, 66), (258, 128), (300, 176), (352, 206), (392, 236), (424, 262), (440, 300), (430, 350), (394, 376), (340, 380), (306, 372), (270, 402), (226, 440), (196, 520), (190, 620), (-60, 620)]
        a.blob(head, K, W, 20)
        a.path('M372 224Q414 150 482 84Q486 190 436 282Q404 262 372 224Z', W, K, 11); a.path('M436 282Q484 190 482 84Q466 180 418 268Z', k(.5)); a.path('M298 178Q316 142 348 118Q356 164 340 206Z', W, K, 10)
        a.blob(head, K)
        for x, y, r in [(150, 14, -16), (96, 12, -26), (42, 22, -38), (198, 34, -4)]:                                                        # mohawk
            with a.group('translate(%d %d) rotate(%d)' % (x, y + 34, r)): a.path('M-32 8L-8 -112L36 4Z', W, K, 9); a.path('M4 -56L-8 -112L36 4L18 6Z', k(.45))
        a.path('M96 92Q58 34 86 -22Q138 14 146 86Q126 116 96 92Z', K, W, 10); a.path('M104 80Q82 40 96 8Q126 34 130 80Z', C)                 # ear
        with a.group('translate(98 66) rotate(64)'):                                                                                            # safety pin
            for col, w in ((K, 17), (W, 9)): a.path('M-44 -9L38 -9Q54 -8 54 2Q54 13 38 12L-30 12', None, col, w)
            a.path('M-58 -14Q-36 -18 -34 2Q-36 20 -58 16Q-72 0 -58 -14Z', W, K, 5)
        a.path('M262 208Q290 192 316 214Q296 236 268 228Z', C, None); a.circle(292, 214, 9, K); a.path('M246 196L324 208', None, W, 9)          # eye
        for i in range(3): a.brush([(236 - i * 14, 176 + i * 10), (228 - i * 16, 218 + i * 6), (244 - i * 14, 254 + i * 8)], [0, 7, 0], W)
        a.path('M438 318Q396 322 358 338', None, W, 8); a.oval(414, 290, 11, 7, W, rot=30); a.gouge(330, 356, 350, 330, 7, W)
        for i in range(7): a.gouge(178 + i * 14, 118 + i * 18, 206 + i * 14, 104 + i * 18, 7, W)
        for i in range(6): a.brush([(120 + i * 16, 180 + i * 30), (150 + i * 14, 200 + i * 28), (170 + i * 10, 240 + i * 22)], [0, 6, 0], W)
        # studded collar
        a.path('M-20 356Q90 440 236 428L216 500Q80 506 -20 436Z', W, K, 11)
        for i in range(6): x, y = 8 + i * 40, 400 + 38 * math.sin(i * .30 + .1); a.poly([(x - 16, y + 24), (x + 18, y + 26), (x + 4, y - 26)], K); a.gouge(x - 5, y + 16, x + 1, y - 10, 5, W)
    # rounds that gave up
    for x, y, r in ((470, 450, 118), (400, 484, 200), (318, 508, 150)):
        with a.group('translate(%d %d) rotate(%d)' % (x, y, r)): a.path('M-14 24L-14 -6Q-26 -18 -20 -26Q0 -34 20 -26Q26 -18 14 -6L14 24Z', W, K, 7); a.rect(-16, 12, 32, 9, K)
    for x, y in ((398, 404), (420, 352)): a.burst(x, y, 13, 36, 9, W, K, 6)
    return a

def blood_drive():
    a = art(32); a.bg(W); a.circle(300, 226, 200, C); a.circle(300, 226, 200, a.lin(0, 20, 0, 430, (0, kc(0)), (1, kc(.35))))
    for i in range(7): y = 250 + i * 28; a.path('M40 %dL500 %dL500 %dL40 %dZ' % (y, y, y + 3 + i * 1.6, y + 3 + i * 1.6), W)
    a.path('M-10 460L530 460L530 570L-10 570Z', K); a.path('M-10 500L530 500L530 512L-10 512Z', C)
    for y, L in ((196, 120), (300, 96), (350, 70), (424, 120)): a.gouge(-70, y, L, y, 14, K)
    # pipes, breathing fire
    for i in range(3):
        x, y = 226 - i * 4, 256 + i * 40; a.path('M%d %dL%d %dL%d %dL%d %dZ' % (x, y - 12, x - 84, y - 36, x - 92, y - 10, x - 6, y + 14), W, K, 8)
        with a.group('translate(%d %d) rotate(-76) scale(1.15 1.05)' % (x - 86, y - 23)): a.path('M-14 0Q-34 -34 -10 -56Q-12 -86 4 -122Q10 -86 22 -62Q34 -36 14 0Z', C if i % 2 else W, W, 15); a.path('M-14 0Q-34 -34 -10 -56Q-12 -86 4 -122Q10 -86 22 -62Q34 -36 14 0Z', C if i % 2 else W, K, 8)
    # the engine is a heart
    with a.group('translate(330 262) rotate(-9) scale(.94)'):
        h = 'M8 158C-60 120 -148 66 -152 -24C-152 -96 -84 -124 -30 -96C-10 -84 0 -70 6 -58C22 -96 66 -116 112 -92C164 -62 158 14 118 66C88 106 44 136 8 158Z'
        a.path('M-44 -86L-58 -170L-22 -178L-14 -92Z', K, W, 8); a.path('M12 -76Q10 -150 60 -172Q104 -186 128 -152L104 -132Q84 -148 66 -134Q46 -118 50 -84Z', W, K, 10); a.path('M-6 -84L-4 -196L36 -196L34 -90Z', C, K, 9); a.path('M-16 -204L46 -204L46 -186L-16 -186Z', K, W, 6)
        a.path(h, K, W, 20); a.path(h, C, K, 13)
        with a.clip(h): a.brush([(140, -60), (150, 20), (80, 110), (0, 160)], [30, 70, 60, 40], kc(.6)); a.brush([(-130, 20), (-90, 90), (-20, 130)], [6, 30, 20], kc(.45))
        a.brush([(-10, -60), (-26, -10), (4, 40), (-10, 110)], [13, 12, 10, 4], K); a.brush([(-20, -14), (-66, 14), (-84, 60)], [10, 8, 2], K); a.brush([(0, 36), (44, 52), (60, 90)], [9, 7, 2], K); a.brush([(-22, 0), (26, -20), (74, -14)], [8, 7, 2], K)
        a.brush([(-120, -46), (-104, -76), (-70, -88)], [0, 17, 0], W)
        # blower scoop
        a.path('M-60 -196L-14 -196L-4 -238L-78 -238Z', K, W, 7); a.path('M-70 -232L-12 -232L-15 -220L-66 -220Z', C)
    # wheels
    for x, y, r in ((184, 416, 76), (438, 438, 48)):
        a.circle(x, y, r + 8, W); a.circle(x, y, r, K); a.circle(x, y, r * .62, W); a.circle(x, y, r * .52, K)
        for i in range(5): t = i * 72 + 12; a.poly([pol(x, y, r * .12, t - 60), pol(x, y, r * .54, t - 9), pol(x, y, r * .54, t + 9), pol(x, y, r * .12, t + 60)], W)
        a.circle(x, y, r * .15, C, K, 5); a.brush([pol(x, y, r * .84, t) for t in range(200, 280, 16)], [0, 7, 9, 0], W)
    a.path('M236 424L396 436L396 450L236 442Z', K, W, 6)
    for i in range(5): a.gouge(66 - i * 13, 470 - i * 9, 20 - i * 20, 440 - i * 14, 13, W); 
    for x, y, s in ((118, 150, 1), (74, 116, .7), (150, 96, .6)): a.path('M0 -26Q20 4 0 14Q-20 4 0 -26Z', C, K, 7, 'transform="translate(%d %d) scale(%s) rotate(60)"' % (x, y, s))
    return a

def roadie():
    a = art(33); a.bg(K); a.path('M206 -20L306 -20L500 500L12 500Z', C); a.path('M206 -20L306 -20L500 500L12 500Z', a.lin(0, 0, 0, 500, (0, kc(.65)), (.6, kc(0)))); a.oval(256, 494, 250, 44, W, K, 0); a.oval(256, 494, 232, 36, C)
    # tracks
    for x, w in ((108, 116), (296, 116)):
        a.rect(x, 384, w, 112, K, W, 11, r=34)
        for i in range(6): a.rect(x + 8, 394 + i * 17, w - 16, 8, W if i % 2 else k(.5), r=3)
    # body and the case it carries
    a.path('M168 262L352 262L374 408L146 408Z', K, W, 12); a.path('M186 284L334 284L342 330L178 330Z', W, K, 6); a.path('M182 344L338 344L346 392L174 392Z', k(.45), W, 5)
    for i in range(5): a.gouge(200 + i * 30, 380, 214 + i * 30, 352, 10, W)
    a.path('M196 296L324 296L330 318L190 318Z', K); a.gouge(204, 307, 290, 307, 6, C)
    with a.group('rotate(-6 260 150)'):
        a.rect(96, 62, 330, 122, K, W, 13, r=8); a.rect(108, 74, 306, 98, K); a.rect(108, 74, 306, 98, None, C, 5)
        for x, y in ((96, 62), (426, 62), (96, 184), (426, 184)): a.circle(x, y, 17, W, K, 7)
        a.rect(150, 112, 14, 34, W); a.rect(358, 112, 14, 34, W); a.path('M214 172L214 192Q214 206 230 206L292 206Q308 206 308 192L308 172', None, W, 9); a.cone(262, 120, 42)
    # arms up
    for m in (-1, 1):
        a.brush([(260 + m * 96, 300), (260 + m * 158, 262), (260 + m * 138, 190)], [28, 24, 22], K, W, 9); a.circle(260 + m * 158, 262, 17, W, K, 7); a.path('M-24 0L-30 -34L-12 -30L-8 -10L8 -10L12 -30L30 -34L24 0Z', K, W, 6, 'transform="translate(%d 194)"' % (260 + m * 138))
    # one eye, one bandana, zero complaints
    a.path('M206 262L214 214L306 214L314 262Z', K, W, 9); a.circle(260, 246, 40, K, W, 9); a.circle(260, 246, 27, C); a.circle(260, 246, 14, K); a.circle(251, 237, 6, W); a.path('M212 220Q260 202 308 220L306 238Q260 218 214 238Z', W, K, 6)
    a.path('M306 224L352 214L338 232L356 246L308 238Z', W, K, 6)
    for x in (226, 248, 270, 292): a.circle(x, 222 + abs(x - 259) * .1, 4, K)
    # a little gun of its own, and a coil of cable on the shoulder
    a.rect(382, 316, 104, 24, K, W, 9); a.rect(470, 308, 22, 40, K, W, 8); a.path('M348 300L396 300L396 360L352 360Z', K, W, 9); a.burst(500, 328, 10, 30, 9, W, None, 0, .2)
    for r in (44, 32, 20): a.oval(118, 330, r, r * 1.15, None, W, 11); a.oval(118, 330, r, r * 1.15, None, K, 5)
    return a

def merch_table():
    a = art(34); a.bg(C); a.bg(a.rad(256, 190, 420, (0, C), (.5, kc(.1)), (1, kc(.75))))
    a.curve([(-10, 34), (120, 66), (256, 74), (392, 66), (522, 34)], K, 6)
    for i in range(9): x = 14 + i * 60.5; y = 40 + 38 * math.sin(math.pi * (x / 512)); a.circle(x, y + 16, 14, W, K, 6); a.rect(x - 7, y - 6, 14, 12, K)
    # the shirt everyone wants
    sh = 'M176 96Q256 138 336 96L436 146L398 238L354 216L360 372L152 372L158 216L114 238L76 146Z'
    a.path(sh, K, W, 17); a.path(sh, K); a.path('M176 96Q256 138 336 96L318 88Q256 120 194 88Z', W, K, 6); a.path('M214 90Q220 60 256 58Q256 44 270 44', None, W, 11); a.path('M214 90Q220 60 256 58Q256 44 270 44', None, K, 5)
    a.skull(256, 236, .74, 0, C, K, line=7, shade=kc(.6)); a.brush([(112, 214), (104, 180), (120, 150)], [0, 8, 0], W); a.hatch(172, 250, 172, 350, 5, 20, 20, 5, W); a.hatch(342, 250, 342, 350, 5, 20, 160, 5, W)
    # table and stock
    a.path('M-20 400L532 400L532 440L-20 440Z', W, K, 11); a.path('M-20 440L532 440L532 580L-20 580Z', K)
    for i in range(12): a.gouge(20 + i * 44, 450, 12 + i * 44, 570, 8, C if i % 3 == 0 else k(.4))
    a.path('M22 306L144 306L144 402L22 402Z', W, K, 10); a.path('M12 288L154 288L154 314L12 314Z', K, W, 7); a.heart(84, 362, .78, C, K, 9)
    a.path('M368 330L492 330L492 402L368 402Z', K, W, 9)
    for i in range(5): a.bullet(382 + i * 24, 336, 74, 20, 0, W, C, sw=5)
    a.path('M368 336L492 336L492 402L368 402Z', K, W, 7); a.path('M376 356L484 356L484 366L376 366Z', C)
    a.path('M198 342L256 326L314 342Q314 390 256 414Q198 390 198 342Z', C, K, 10); a.path('M256 340L302 351Q300 382 256 400Z', kc(.5)); a.gouge(212, 352, 240, 344, 8, W)
    # gone in six seconds: a gap with speed marks
    for x, r in ((176, -20), (336, 20)): a.gouge(x, 322, x + r, 286, 10, W)
    return a

def hold_music():
    a = art(35); a.bg(K); a.circle(256, 260, 340, a.rad(256, 250, 330, (0, kc(.1)), (.55, kc(.55)), (1, K)))
    for i in range(34): x, y = a.r.uniform(0, 512), a.r.uniform(0, 540); s = a.r.uniform(3, 9); [a.line(*pol(x, y, s, t), *pol(x, y, s, t + 180), W, 2.6) for t in (0, 60, 120)]
    # the block
    F, T, Rr = [(62, 176), (374, 196), (366, 508), (76, 478)], [(62, 176), (152, 94), (462, 108), (374, 196)], [(374, 196), (462, 108), (452, 404), (366, 508)]
    a.poly(F + [], W, K, 24); a.poly(T, W, K, 24); a.poly(Rr, W, K, 24); a.poly(F, c(.28), W, 8); a.poly(T, W, W, 8); a.poly(Rr, C, W, 8); a.poly(Rr, a.lin(374, 100, 460, 500, (0, kc(0)), (1, kc(.55))))
    for p in ([(74, 200), (170, 206), (90, 330)], [(360, 480), (260, 474), (354, 380)], [(190, 206), (232, 209), (96, 420), (90, 366)]): a.poly(p, W)
    # the call that never gets through
    with a.group('translate(218 344) rotate(-3) scale(.98)'):
        a.path('M-96 96L-74 -6Q-66 -30 -40 -30L40 -30Q66 -30 74 -6L96 96Q96 112 78 112L-78 112Q-96 112 -96 96Z', K, W, 9); a.circle(0, 42, 50, W, K, 5); a.circle(0, 42, 19, K); a.circle(0, 42, 9, C)
        for i in range(10): x, y = pol(0, 42, 34, i * 30 - 110); a.circle(x, y, 7.5, K)
        for m in (-1, 1): a.rect(m * 34 - 9, -58, 18, 32, K, W, 5)
        d = 'M-130 -46Q-140 -104 -96 -112Q0 -138 96 -112Q140 -104 130 -46Q128 -34 112 -34L78 -34Q64 -34 62 -50L58 -70Q0 -84 -58 -70L-62 -50Q-64 -34 -78 -34L-112 -34Q-128 -34 -130 -46Z'; a.path(d, K, W, 10); a.brush([(-104, -92), (-40, -112), (40, -114)], [0, 11, 0], W)
        a.curve([(92, 92), (120, 74), (112, 110), (134, 96), (128, 130)], K, 9)
    # cracks, frost and icicles
    a.path('M150 100L186 128L172 146L214 172M420 150L398 210L424 250L396 300', None, K, 7); a.path('M100 470L132 420L120 396', None, W, 7)
    for i in range(9): x = 76 + i * 35; h = a.r.uniform(30, 78); y = 480 + i * 3.4; a.path('M%s %sL%s %sL%s %sZ' % tuple(f(v) for v in (x - 13, y - 6, x + 15, y - 4, x + 1, y + h)), W, K, 7)
    for x, y, s in ((404, 60, 1.0), (104, 78, .8)):                                                            # two notes that made it out, frozen solid
        with a.group('translate(%d %d) rotate(12) scale(%s)' % (x, y, s)): a.path('M-22 34L-22 -36L30 -48L30 22', None, K, 24); a.path('M-22 34L-22 -36L30 -48L30 22', None, C, 11); a.oval(-32, 36, 17, 12, C, K, 6, -18); a.oval(20, 24, 17, 12, C, K, 6, -18)
    return a

def second_encore():
    a = art(36); a.bg(K); a.poly([(196, -20), (322, -20), (470, 470), (40, 470)], C); a.poly([(196, -20), (322, -20), (470, 470), (40, 470)], a.lin(0, 0, 0, 470, (0, kc(.6)), (.5, kc(0)), (1, kc(.2)))); a.poly([(236, -20), (284, -20), (352, 460), (160, 460)], W)
    # headstone
    with a.group('translate(400 452) rotate(9)'): a.path('M-74 0L-74 -164Q-74 -232 0 -232Q74 -232 74 -164L74 0Z', K, W, 13); a.path('M-54 0L-54 -160Q-54 -212 0 -212Q54 -212 54 -160L54 0Z', None, k(.5), 6); a.skull(0, -136, .42, 0, W, K, line=10); a.gouge(-34, -62, 34, -62, 9, W); a.gouge(-26, -40, 26, -40, 9, W)
    with a.group('translate(66 462) rotate(-11)'): a.path('M-12 0L-12 -76L-44 -76L-44 -102L-12 -102L-12 -138L14 -138L14 -102L46 -102L46 -76L14 -76L14 0Z', K, W, 10)
    # the arm, sleeve in rags
    a.brush([(236, 520), (240, 420), (246, 322)], [92, 78, 62], K, W, 14); a.brush([(236, 520), (240, 420), (246, 322)], [92, 78, 62], K)
    a.poly([(186, 520), (194, 402), (212, 424), (226, 388), (246, 420), (264, 386), (286, 412), (292, 520)], C, K, 9)
    for x, y1, y2 in ((222, 372, 330), (240, 380, 316), (262, 372, 332)): a.gouge(x, y1, x + 2, y2, 9, W)
    # microphone in a dead grip
    with a.group('translate(250 236) rotate(16)'):
        a.path('M-19 -70L19 -70L15 112L-15 112Z', W, K, 10); a.path('M3 -66L16 -66L12 108L1 108Z', k(.5)); a.circle(0, -112, 54, W, K, 13); a.circle(0, -112, 54, a.rad(-14, -130, 66, (0, W), (.7, k(.2)), (1, k(.75))))
        for i in range(-3, 4): a.curve([(-52 + abs(i) * 6, -112 + i * 15 - 6), (0, -112 + i * 15 + 5), (52 - abs(i) * 6, -112 + i * 15 - 6)], K, 4.5); a.curve([(i * 15 - 5, -162 + abs(i) * 6), (i * 15 + 4, -112), (i * 15 - 5, -62 - abs(i) * 6)], K, 4.5)
        a.rect(-32, -74, 64, 17, K, W, 6)
        a.path('M-44 -18Q-60 26 -40 78Q-8 100 38 82Q58 40 44 -10Z', K, W, 0)
        for i in range(4): a.brush([(46, -14 + i * 26), (4, -22 + i * 27), (-46, -10 + i * 26)], [27, 29, 25], K, W, 7, caps=True); a.path('M-50 %dL-38 %dL-42 %dZ' % (-20 + i * 26, -20 + i * 26, 2 + i * 26), W); a.gouge(-14, -24 + i * 27, 18, -27 + i * 27, 7, W)
        a.brush([(44, 84), (54, 40), (30, 0)], [32, 30, 24], K, W, 7, caps=True)
    # earth that did not hold
    a.path('M-10 480Q90 440 180 466L204 440L222 474L254 446L276 474L304 442L326 468Q430 440 530 474L530 580L-10 580Z', K, W, 10)
    for i in range(18): x = a.r.uniform(0, 512); y = a.r.uniform(494, 545); a.gouge(x, y, x + a.r.uniform(14, 34), y - 6, 6, C if i % 3 else W)
    for x, y, s in ((150, 408, 17), (128, 368, 11), (330, 402, 16), (348, 356, 10), (166, 340, 9), (308, 372, 9)): a.shard(x, y, s, K, W, 5, n=5)
    return a

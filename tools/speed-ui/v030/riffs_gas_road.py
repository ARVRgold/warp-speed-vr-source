"""Riff posters, GAS and ROAD families. Every function draws into a 512 x 560 picture; the sheet tears it off near y = 533."""
import math
from zine import *

PW, PH = 512, 560
def art(seed): return Art(PW, PH, seed)

def flame(a, x, y, s, fill, stroke=None, sw=0, lean=0):
    """A three-tongued flame, base centre at (x, y), about 200 wide and 330 tall at s = 1."""
    p = [(0, 0), (-52, -8), (-92, -52), (-104, -112), (-84, -168), (-92, -226), (-60, -196), (-44, -232), (-34, -292), (6, -352), (4, -292), (34, -246), (50, -204), (72, -246), (84, -180), (104, -122), (96, -58), (56, -8)]
    a.blob([(x + (px + lean * (py / -350) ** 2 * 60) * s, y + py * s) for px, py in p], fill, stroke, sw)

def pilot_light():
    a = art(3); a.bg(K)
    for i in range(16): t = 180 + i * 12; a.gouge(*pol(256, 230, 208 + 26 * (i % 2), t), *pol(256, 230, 420, t), 15 - 6 * (i % 2), C)
    flame(a, 256, 366, 1.16, C, W, 9); flame(a, 256, 360, .92, W, K, 6); flame(a, 256, 358, .84, C, K, 0)
    # the pilot: a skull in flying goggles, burning like it enjoys it
    a.skull(256, 226, .74, -4, W, K, jaw=10, eyes=False)
    with a.group('translate(256 211) rotate(-4) scale(.93)'):
        a.path('M-78 -14L78 -14L78 12L-78 12Z', K)
        for m in (-1, 1):
            a.circle(m * 36, 0, 35, K); a.circle(m * 36, 0, 28, C); a.circle(m * 36, 0, 22, K); a.gouge(m * 36 - 14, 4, m * 36 + 6, -14, 8, W, .1); a.gouge(m * 36 - 6, 10, m * 36 + 12, -6, 4, W)
        a.gouge(-60, -60, 40, -72, 9, W, -.1)
    # the lighter
    with a.group('translate(0 6)'):
        a.rect(188, 344, 136, 60, W, K, 7); a.rect(196, 350, 120, 50, k(.35))
        for i in range(5):
            for j in range(2): a.circle(212 + i * 22, 364 + j * 21, 6.5, K)
        a.circle(330, 356, 23, W, K, 7); a.circle(330, 356, 8, K)
        for i in range(12): a.line(*pol(330, 356, 15, i * 30), *pol(330, 356, 22, i * 30), K, 4)
        with a.group('translate(-2 2) rotate(-24 156 404) translate(-2 0)'):
            a.path('M34 404L34 330Q34 314 50 314L142 314Q158 314 158 330L158 404Z', W, K, 9); a.path('M118 324L142 324Q150 324 150 332L150 396L118 396Z', k(.5)); a.gouge(52, 330, 52, 394, 9, K)
        a.path('M154 404L356 404L356 570L154 570Z', W, K, 9); a.path('M306 412L348 412L348 570L306 570Z', k(.5)); a.path('M284 412L300 412L300 570L284 570Z', k(.2)); a.gouge(176, 416, 176, 566, 12, K)
        a.bolt(268, 424, 214, 560, 46, C, K, 6, kinks=2, amp=.3)
        a.circle(156, 402, 13, W, K, 7)
    a.splat(256, 170, 150, 34, C, 1.7)
    return a

def hard_landing():
    a = art(8); a.bg(C); a.rect(0, 0, 512, 300, a.lin(0, 0, 0, 300, (0, kc(.55)), (1, kc(0))))
    for i in range(26):
        x = a.r.uniform(0, 512); a.gouge(x, -30, x + a.r.uniform(-4, 4), a.r.uniform(120, 330), a.r.uniform(4, 13), K if i % 3 else W)
    # shock rings on the ground
    for i, (rx, ry) in enumerate([(420, 120), (330, 92), (244, 66)]): a.oval(250, 438, rx, ry, (kc(.55), W, K)[i], K, 6)
    a.burst(250, 432, 150, 260, 17, W, K, 9, squash=.52)
    # paving slabs thrown up
    for x, y, s, r in [(52, 372, 46, 20), (118, 318, 30, -30), (420, 330, 40, 35), (474, 392, 50, -12), (18, 300, 22, 60), (478, 292, 22, 15), (360, 298, 18, 50)]:
        with a.group('translate(%d %d) rotate(%d)' % (x, y, r)):
            a.path('M%s %sL%s %sL%s %sL%s %sZ' % tuple(f(v * s) for v in (-1, -.5, .8, -.7, 1, .3, -.7, .5)), W, K, 7); a.path('M%s %sL%s %sL%s %sL%s %sZ' % tuple(f(v * s) for v in (-.7, .5, 1, .3, .95, .75, -.6, .95)), K, K, 7)
    for x1, y1, x2, y2 in [(250, 470, 60, 540), (250, 470, 190, 560), (250, 470, 330, 560), (250, 470, 470, 520)]: a.bolt(x1, y1, x2, y2, 26, K, kinks=4, amp=.3)
    # the boot
    sole = 'M92 404L96 366L426 366Q452 372 452 404L446 430L414 430L410 412L378 412L374 432L336 432L332 412L300 412L296 432L256 432L252 412L206 412L202 434L100 434Z'
    a.path(sole, K, W, 16)
    boot = [(118, -20), (112, 80), (122, 190), (108, 290), (98, 372), (430, 372), (438, 322), (398, 280), (330, 258), (288, 214), (282, 120), (290, -20)]
    d = 'M116 -20L112 90Q124 190 110 280Q98 330 98 374L432 374Q444 318 398 284Q352 262 326 246Q290 214 284 130L292 -20Z'
    a.path(d, K, W, 16); a.path(d, K); a.path(sole, K); a.rect(94, 370, 346, 9, C)
    # jeans turned up over the shaft
    a.path('M92 -20L98 66L304 60L314 -20Z', W, K, 9); a.path('M94 66L306 58L302 104L102 110Z', W, K, 9)
    for i in range(9): a.gouge(112 + i * 22, 104, 108 + i * 22, 70, 5, K)
    a.path('M250 -20L304 -20L296 56L254 58Z', k(.45)); a.gouge(130, -10, 136, 60, 8, K); a.gouge(178, -10, 176, 56, 6, K)
    # laces, eyelets, scuffs
    for i in range(6):
        y = 126 + i * 24; x = 262 + (i ** 2.1) * 1.1; a.brush([(x - 66 + i * 4, y + 10), (x - 20, y - 2), (x + 14, y + 4)], [9, 11, 8], W, K, 4, caps=False); a.circle(x - 70 + i * 4, y + 11, 6, C)
    a.path('M392 292Q428 318 424 366L372 366Q396 330 366 290Q380 284 392 292Z', W); a.path('M404 306Q420 330 416 360L396 360Q410 330 398 306Z', k(.5))
    a.hatch(132, 140, 126, 330, 11, 40, 8, 6, W); a.hatch(150, 340, 330, 345, 9, 26, 80, 5, W); a.hatch(118, 348, 118, 300, 3, 26, 8, 5, C)
    return a

def redline():
    a = art(5); a.bg(K)
    a.rays(236, 296, 460, 30, kc(.45, .55), .42, 4)
    cx, cy, R = 232, 300, 206
    a.circle(cx, cy, R + 26, W); a.circle(cx, cy, R + 17, K); a.circle(cx, cy, R + 7, k(.55)); a.circle(cx, cy, R, W)
    a.circle(cx, cy, R, a.rad(cx - 30, cy - 30, R * 1.15, (0, W), (.72, W), (1, k(.5))))
    # the red zone, printed in family ink
    def wedge(a0, a1, r0, r1, fill): a.poly([pol(cx, cy, r1, t) for t in np.linspace(a0, a1, 24)] + [pol(cx, cy, r0, t) for t in np.linspace(a1, a0, 24)], fill)
    wedge(-52, 20, 122, 200, K); wedge(-50, 18, 128, 196, C)
    for i in range(31):
        t = 150 + i * 7.6; big = i % 5 == 0; a.poly([pol(cx, cy, 194, t - (1.5 if big else .7)), pol(cx, cy, 194, t + (1.5 if big else .7)), pol(cx, cy, 146 if big else 172, t + (1.3 if big else .7)), pol(cx, cy, 146 if big else 172, t - (1.3 if big else .7))], K)
    a.skull(cx - 74, cy + 78, .36, -6, W, K, line=10, cracks=False)
    # the glass gives up
    bx, by = pol(cx, cy, R + 8, 24)
    for ang, L in [(150, 190), (176, 150), (204, 230), (228, 170), (128, 120), (252, 210), (100, 130)]:
        x2, y2 = pol(bx, by, L, ang); a.bolt(bx, by, x2, y2, 13, K, kinks=3, amp=.16)
    a.burst(bx + 6, by + 2, 44, 128, 13, C, K, 9, .3); a.burst(bx + 6, by + 2, 26, 72, 11, W, K, 6, .3)
    for x, y, s in [(496, 300, 34), (468, 236, 24), (500, 470, 30), (424, 508, 30), (352, 512, 20), (492, 180, 18), (444, 150, 12)]: a.shard(x, y, s, W, K, 6)
    # the needle, straight through the case
    with a.group('translate(%s %s) rotate(24)' % (cx, cy)):
        n = 'M-74 -17L-74 17L30 13L268 5L318 0L268 -5L30 -13Z'; a.path(n, K, W, 13); a.path(n, K); a.path('M-60 -3L256 -1.6L300 0L256 2L-60 5Z', C)
        a.circle(0, 0, 38, W); a.circle(0, 0, 32, K); a.circle(0, 0, 13, W); a.circle(0, 0, 7, K)
    for t in (45, 135, 225, 315):
        x, y = pol(cx, cy, R + 17, t); a.circle(x, y, 9, W, K, 5); a.line(x - 5, y - 4, x + 5, y + 4, K, 4)
    a.gouge(cx - 150, cy - 90, cx - 40, cy - 176, 13, k(.25), -.16)
    return a

def long_play():
    a = art(4); a.bg(K); a.circle(256, 120, 420, a.rad(256, 150, 420, (0, kc(.45, .8)), (.6, kc(.9, .5)), (1, K)))
    for i in range(46):
        x, y = a.r.uniform(0, 512), a.r.uniform(0, 240); a.circle(x, y, a.r.uniform(1, 3), W)
    # the record, seen from low down, with its outer groove coming loose
    with a.group('translate(214 176) rotate(-9)'):
        a.oval(0, 14, 206, 98, k(.7)); a.oval(0, 0, 206, 96, W); a.oval(0, 0, 200, 91, K)
        for r in np.linspace(.94, .46, 12): a.oval(0, 0, 200 * r, 91 * r, None, C if int(r * 40) % 3 else W, 2.6)
        for s in (0, 180):
            for q in (-8, 2, 10): a.poly([(0, 0)] + [(200 * math.cos(math.radians(t)), 91 * math.sin(math.radians(t))) for t in (s + q - 1.8 + 38, s + q + 1.8 + 38)], W)
        a.oval(0, 0, 76, 35, C); a.oval(0, 0, 70, 31, K, W, 0); a.oval(0, 0, 66, 29, C); a.oval(0, 0, 11, 5.5, K)
        a.gouge(-44, 4, -20, 12, 6, K); a.gouge(18, -14, 46, -6, 6, K)
    rd = [(26, 212), (60, 268), (180, 282), (330, 250), (428, 262), (420, 330), (300, 384), (150, 440), (60, 560), (20, 700)]
    ws = [8, 18, 30, 40, 54, 78, 112, 168, 260, 360]
    a.brush(rd, [w * 1.12 + 8 for w in ws], K, per=20); a.road(rd, ws, C, K, K, .035, .035, per=20)
    # tonearm
    a.brush([(470, 40), (420, 70), (352, 122), (322, 146)], [20, 15, 13, 12], W, K, 7); a.circle(474, 40, 34, W, K, 8); a.circle(474, 40, 15, K)
    with a.group('translate(318 150) rotate(140)'): a.rect(-8, -16, 52, 32, W, K, 7); a.rect(4, -8, 30, 16, k(.5)); a.path('M44 -4L62 8L44 8Z', K)
    # a flyer on the road
    with a.group('translate(330 338) rotate(-20)'):
        a.path('M-64 52L10 34L70 66L4 58Z', K)                                       # its shadow on the road
        a.path('M-120 -46L18 -62L96 26L20 -8Z', K, W, 18); a.path('M-120 -46L18 -62L96 26L20 -8Z', K); a.path('M-88 -42L18 -54L26 -44L-20 -30Z', C); a.path('M18 -62L96 26L20 -8Z', W, K, 5); a.path('M18 -62L20 -8L34 -20Z', K)
        a.circle(-120, -46, 9, K, W, 5); a.circle(96, 26, 9, K, W, 5)
    return a

def bent(px, py, *pts):
    """Joint chain helper: absolute points from offsets."""
    out = []; x, y = px, py
    for dx, dy in pts: x += dx; y += dy; out.append((x, y))
    return out

def skeleton(a, head, neck, hip, arms, legs, s=1.0, rot=0, ink=K, fill=W, sw=5):
    """White bones with a black outline: the one who gets hit."""
    for (e, q) in legs: a.bone(*hip, *e, 17 * s, fill, ink, sw); a.bone(*e, *q, 15 * s, fill, ink, sw); a.oval(q[0] + 6 * s, q[1], 15 * s, 8 * s, fill, ink, sw)
    a.brush([hip, neck], [14 * s, 11 * s], fill, ink, sw)
    n = np.array(neck, float); h = np.array(hip, float); u = h - n; L = np.hypot(*u); u /= L; q = np.array([-u[1], u[0]])
    for i in range(4):
        p = n + u * L * (.16 + i * .15); w = (34 - i * 3.4) * s; bow = u * 9 * s
        a.brush([p - q * w + bow, p - q * w * .6 - bow * .2, p, p + q * w * .6 - bow * .2, p + q * w + bow], [5 * s, 9 * s, 10 * s, 9 * s, 5 * s], fill, ink, sw * .9)
    a.brush([h - q * 24 * s - u * 7 * s, h, h + q * 24 * s - u * 7 * s], [16 * s, 20 * s, 16 * s], fill, ink, sw, caps=False)
    for (e, w) in arms:
        a.bone(*neck, *e, 14 * s, fill, ink, sw); a.bone(*e, *w, 12 * s, fill, ink, sw); d = math.degrees(math.atan2(w[1] - e[1], w[0] - e[0]))
        for t in (-34, -10, 14, 40): x, y = pol(*w, 24 * s, d + t); a.line(*w, x, y, ink, 5 * s + sw * 1.6); a.line(*w, x, y, fill, 5 * s)
    a.skull(*head, .30 * s, rot, fill, ink, jaw=16, line=sw * 2.2, cracks=False, teeth=4)

def slam_dance():
    a = art(11); a.bg(C); a.circle(20, 300, 330, a.rad(20, 300, 330, (0, kc(.7)), (1, kc(0))))
    for y, L, w in [(120, 130, 16), (190, 60, 24), (420, 150, 22), (470, 210, 15), (506, 90, 12)]: a.gouge(-90, y + 40, L, y, w, W); a.gouge(-90, y + 56, L - 40, y + 20, w * .5, K)
    a.burst(352, 226, 116, 236, 17, K, None, 0, .2, 4); a.burst(352, 226, 98, 196, 17, W, K, 10, .2, 9)
    # the one who gets hit folds in half around it
    skeleton(a, (430, 70), (436, 134), (404, 250), [((388, 80), (330, 50)), ((482, 176), (478, 240))], [((458, 318), (400, 372)), ((430, 336), (352, 400))], 1.3, 22)
    # you: a missile with a haircut. Arms pinned back, head down.
    with a.group('translate(282 262) rotate(-20) scale(.86)'):
        parts = [([(-190, 40), (-110, 24), (-20, 4)], [70, 92, 84]), ([(-300, 104), (-232, 64), (-168, 46)], [38, 50, 62]), ([(-318, -4), (-242, 26), (-168, 30)], [38, 50, 62]), ([(-34, -34), (-110, -62), (-186, -40)], [42, 36, 30])]
        for p, w in parts: a.brush(p, [v + 22 for v in w], W, caps=True)
        a.circle(-200, -36, 34, W)
        for x, y, r in ((-306, 108, 58), (-326, -6, 86)):
            with a.group('translate(%d %d) rotate(%d)' % (x, y, r)): a.path('M-24 -26L24 -26L26 18Q70 22 74 54L-30 54Z', K, W, 13)
        for p, w in parts[:3]: a.brush(p, w, K, caps=True)
        a.brush(*parts[3], K, W, 7); a.circle(-200, -36, 24, K, W, 7); a.rect(-176, -62, 14, 44, C, rot=14)
        for x, y, r in ((-306, 108, 58), (-326, -6, 86)):
            with a.group('translate(%d %d) rotate(%d)' % (x, y, r)): a.path('M-24 -26L24 -26L26 18Q70 22 74 54L-30 54Z', K); a.rect(-30, 42, 104, 11, C); a.rect(-24, -12, 48, 7, W); a.rect(-23, 4, 46, 5, W)
        for i in range(7):
            t = -84 + i * 25; a.poly([pol(34, 0, 44, t - 12), pol(34, 0, 44, t + 12), pol(34, 0, 112 + 10 * (i % 2), t - 3)], C, K, 10)
        a.circle(34, 0, 62, K, W, 10); a.circle(34, 0, 62, K); a.path('M6 26Q40 50 80 24L90 44Q50 74 2 52Z', C); a.brush([pol(34, 0, 48, t) for t in range(196, 288, 15)], [0, 10, 14, 9, 0], W)
        a.hatch(-170, 6, -60, -14, 6, 30, 78, 8, W); a.path('M-196 -2L-178 84', None, W, 6)
    for x, y, s in [(296, 40, 18), (478, 420, 24), (300, 470, 22), (232, 430, 14), (420, 470, 16)]: a.shard(x, y, s, W, K, 7, n=4)
    return a

def slow_burn():
    a = art(6); a.bg(C); a.circle(250, 268, 236, K); a.circle(250, 268, 236, a.rad(250, 300, 250, (0, kc(.55)), (.6, kc(.85)), (1, K)))
    a.path('M-10 440Q120 424 256 436T530 430L530 570L-10 570Z', K); a.path('M-10 452Q120 438 256 448T530 442L530 456Q380 452 256 460T-10 466Z', C)
    for i in range(7): x = 6 + i * 30; a.path('M%d 470L%d 470L%d 482L%d 482Z' % (x, x + 18, x + 16, x - 4), C)
    # shell on fire: flames lean back, though it is hardly moving
    with a.group('translate(214 330) rotate(-16)'): flame(a, 0, 0, 1.06, W, K, 14, -.6)
    with a.group('translate(218 326) rotate(-14)'): flame(a, 0, 0, .78, C, K, 9, -.6)
    # body
    body = [(28, 440), (60, 412), (130, 392), (250, 392), (330, 384), (372, 350), (388, 300), (420, 286), (452, 306), (458, 350), (440, 404), (404, 440), (360, 448), (200, 450), (80, 450)]
    a.blob(body, K, W, 16); a.blob(body, K)
    for i in range(12): a.gouge(70 + i * 26, 440, 82 + i * 26, 416 - 8 * math.sin(i), 6, W)
    a.brush([(404, 300), (392, 250), (402, 208)], [16, 12, 10], K, W, 6); a.brush([(436, 300), (450, 254), (472, 226)], [16, 12, 10], K, W, 6)
    for x, y in ((400, 198), (476, 216)): a.circle(x, y, 23, W, K, 7); a.circle(x + 8, y + 2, 9, K); a.path('M%d %dL%d %d' % (x - 24, y - 16, x + 24, y - 4), None, K, 9)
    a.path('M452 356Q432 366 416 356', None, W, 7); a.path('M400 330L388 322M410 316L402 304', None, C, 5)
    # shell: a coil that has been burning for hours
    a.circle(214, 322, 116, K, W, 16); a.circle(214, 322, 112, W); pts = [pol(214 + t * 1.2, 322 + t * 1.4, 104 * (1 - t / 13.5), t * 78) for t in np.linspace(0, 12, 60)]
    a.brush(pts, [17, 16, 14, 11, 8], K, per=3); a.path('M%s' % 'L'.join('%s %s' % (f(x), f(y)) for x, y in [pol(214, 322, 111, t) for t in range(20, 130, 5)] + [pol(214, 322, 84, t) for t in range(130, 20, -5)]) + 'Z', k(.45))
    for i in range(20): t = i * 18 + 5; a.gouge(*pol(214, 322, 112, t), *pol(214, 322, 90, t + 9), 5, K)
    for x, y in [(110, 150), (150, 92), (70, 210), (182, 44), (96, 86)]: a.gouge(x, y, x - 14, y - 22, 9, C, .3)
    return a

def tombstone(a, x, y, s, lean, fill=W, face=True, crack=False):
    """Headstone standing on (x, y); lean in degrees, falling right. Side slab drawn first for thickness."""
    d = 'M-46 0L-46 -104Q-46 -152 0 -152Q46 -152 46 -104L46 0Z'
    with a.group('translate(%s %s) rotate(%s) scale(%s)' % (f(x), f(y), f(lean), f(s))):
        with a.group('translate(-20 0)'): a.path(d, K, K, 9)
        for i in range(7): a.gouge(-62, -16 - i * 16, -48, -14 - i * 16, 5, C)
        a.path(d, fill, K, 9); a.path('M30 -4L42 -4L42 -104Q42 -136 14 -146Q30 -132 30 -104Z', k(.5))
        if face: a.skull(-2, -92, .27, 0, fill, K, line=11, cracks=False, teeth=4); a.gouge(-26, -40, 24, -40, 7, K); a.gouge(-20, -26, 18, -26, 7, K)
        if crack: a.bolt(-10, -150, 10, -60, 9, K, kinks=3, amp=.3)

def chain_reaction():
    a = art(9); a.bg(W); a.circle(256, 330, 500, a.rad(256, 330, 460, (0, W), (.5, k(.1)), (1, k(.7))))
    a.circle(262, 270, 226, C); a.rays(262, 270, 620, 26, C, .4, 3, r0=250)
    a.path('M-10 446L530 446L530 570L-10 570Z', K)
    for i in range(16): x = i * 36 - 6; a.gouge(x, 556, x + a.r.uniform(-10, 24), 466, 10, C)
    # headstones going over like dominoes; each one turns on its lower right corner
    row = [(104, .80, 79), (186, .90, 62), (270, 1.0, 42), (352, 1.1, 20), (478, 1.22, 0)]
    for x, s, l in row[::-1]:
        with a.group('translate(%s 448) rotate(%s) scale(%s)' % (f(x), f(l), f(s))):
            d = 'M-82 0L-82 -122Q-82 -166 -41 -166Q0 -166 0 -122L0 0Z'
            a.path(d, W, W, 17); a.path(d, W, K, 9); a.path('M-14 -6L-5 -6L-5 -122Q-6 -152 -30 -160Q-14 -148 -14 -122Z', k(.55))
            if l: a.skull(-44, -104, .26, 0, W, K, line=11, cracks=False, teeth=4)
            a.gouge(-68, -46, -18, -46, 8, K); a.gouge(-62, -30, -24, -30, 8, K)
            if l > 30: a.bolt(-52, -164, -26, -60, 9, K, kinks=3, amp=.3)
            if not l:                                                                          # it can see what is coming
                a.skull(-44, -104, .26, 0, W, K, line=11, cracks=False, teeth=4, jaw=16)
                for m in (-1, 1): a.circle(-44 + m * 11, -106, 10, W, K, 4); a.circle(-47 + m * 11, -105, 3.6, K)
    for x, y, r in ((374, 246, -22), (394, 212, -10), (470, 208, 20)): a.gouge(x, y, x - r * .5, y + 30, 13, K)
    for r, t0 in ((250, -84), (250, -66), (250, -48)): a.brush([pol(226, 448, r, t0 + q) for q in (0, 6, 12)], [0, 12, 0], K)
    # the push that started it
    a.burst(30, 368, 40, 92, 11, W, K, 9, .25)
    a.brush([(-60, 300), (-20, 330), (22, 362)], [60, 52, 44], K, W, 9); a.circle(28, 366, 30, K, W, 9)
    for q in range(3): a.gouge(24 + q * 10, 350 + q * 12, 48 + q * 5, 346 + q * 13, 6, C)
    for x, y, s in [(130, 300, 13), (196, 250, 11), (90, 250, 9), (276, 190, 12)]: a.shard(x, y, s, W, K, 6)
    return a

# ------------------------------------------------------------------------------------------------ ROAD

def cylinder(a, x, y, r, rot=0, fill=W):
    """A revolver cylinder seen from the back, six chambers full."""
    with a.group('translate(%s %s) rotate(%s)' % (f(x), f(y), f(rot))):
        pts = []
        for i in range(72):
            t = i * 5; cut = .10 * max(0, math.cos(math.radians((t - 30) * 6))) ** 3; pts.append(pol(0, 0, r * (1 - cut), t))
        a.poly(pts, K, W, r * .16); a.poly(pts, K); a.circle(0, 0, r * .86, fill); a.circle(0, 0, r * .86, a.lin(-r, -r, r, r, (0, W), (.5, W), (1, k(.6))))
        for i in range(6):
            px, py = pol(0, 0, r * .54, i * 60); a.circle(px, py, r * .235, K); a.circle(px, py, r * .19, C); a.circle(px, py, r * .19, None, W, r * .03); a.circle(px, py, r * .08, K)
        a.circle(0, 0, r * .2, K); a.circle(0, 0, r * .11, W); a.circle(0, 0, r * .05, K)

def rolling_stage():
    a = art(12); a.bg(C); a.circle(330, 170, 300, a.rad(330, 170, 330, (0, C), (.55, kc(.12)), (1, kc(.55)))); a.speed(300, 230, 250, 560, 34, K, 13, 120, 250)
    a.road([(-60, 566), (80, 520), (230, 484), (380, 420), (470, 320), (540, 180)], [150, 130, 110, 92, 78, 64], K, W, C, .05, .035)
    with a.group('translate(252 372) rotate(-17)'):
        for y, L in [(-6, 250), (28, 200), (-60, 210), (-120, 160), (62, 240)]: a.gouge(-150 - L, y, -166, y, 13, W); a.gouge(-150 - L * .7, y + 13, -170, y + 13, 7, K)
        cylinder(a, -122, 74, 64, 12); cylinder(a, 132, 74, 64, 40)
        a.path('M-222 -14Q-196 14 -160 14L172 14Q206 14 232 -14L240 0Q212 34 172 34L-160 34Q-204 34 -230 0Z', K, W, 13); a.path('M-222 -14Q-196 14 -160 14L172 14Q206 14 232 -14L240 0Q212 34 172 34L-160 34Q-204 34 -230 0Z', K)
        a.path('M-150 20L166 20L166 25L-150 25Z', C)
        for x in (-122, 132): a.path('M%d 30L%d 30L%d 50L%d 50Z' % (x - 30, x + 30, x + 14, x - 14), K, W, 5)
        a.amp(-128, -204, 176, 214, K, W, k(.55)); a.path('M54 14L54 8L112 -12L170 8L170 14Z', K, W, 6)
        # the front person's mic stand, bent into the wind
        a.brush([(112, -6), (110, -90), (92, -168), (66, -214)], [9, 8, 8, 8], K, W, 8)
        with a.group('translate(60 -222) rotate(-38)'): a.path('M-10 2L10 2L16 44L-16 44Z', K, W, 7); a.circle(0, -12, 24, W, K, 9); a.path('M-19 -20L16 -28M-23 -10L20 -18M-20 2L18 -6M-12 -32L-6 10M4 -34L10 8', None, K, 4)
        a.brush([(108, -120), (140, -80), (128, -40), (180, -30), (210, -70)], [7, 7, 6, 6, 5], K)
    return a

def skelhand(a, x, y, s, rot, fill=W, spread=1.0, thumb=1, grip=False):
    """Palm-up bone hand, wrist at (x, y), fingers toward +x."""
    with a.group('translate(%s %s) rotate(%s) scale(%s)' % (f(x), f(y), f(rot), f(s))):
        a.bone(-170, -14, 6, -10, 26, fill, K, 8); a.bone(-170, 18, 4, 14, 22, fill, K, 8)
        for px, py, r in [(14, -14, 15), (18, 12, 15), (36, 0, 15), (38, 24, 12), (36, -24, 12)]: a.circle(px, py, r, fill, K, 7)
        for i in range(4):
            t = (-22 + i * 13) * spread; b = pol(44, -24 + i * 16, 0, 0); m = pol(*b, 74 - 6 * abs(i - 1), t * .55); n = pol(*m, 50 - 4 * abs(i - 1), t * .8 - (46 if not grip else -60)); o = pol(*n, 36 - 4 * abs(i - 1), t - (82 if not grip else -120))
            a.bone(*b, *m, 17, fill, K, 7); a.bone(*m, *n, 14, fill, K, 7); a.bone(*n, *o, 11, fill, K, 7)
        q = pol(24, -30 * thumb, 58, -52 * thumb); a.bone(24, -26 * thumb, *q, 17, fill, K, 7); a.bone(*q, *pol(*q, 42, -84 * thumb), 13, fill, K, 7)

def toll_booth():
    a = art(14); a.bg(K); a.circle(300, 190, 330, a.rad(320, 190, 320, (0, kc(.35, .9)), (.5, kc(.75, .7)), (1, K)))
    a.road([(300, 210), (300, 300), (330, 420), (380, 640)], [22, 90, 230, 520], C, K, K, .03, .03)
    # booth
    a.path('M-20 110L146 96L146 570L-20 570Z', K, W, 10); a.path('M-20 84L176 66L188 104L-20 122Z', C, K, 9); a.path('M-20 168L118 160L118 392L-20 400Z', C, K, 8); a.path('M-20 168L118 160L118 392L-20 400Z', a.lin(0, 160, 0, 400, (0, kc(.2)), (1, kc(.85))))
    for i in range(6): a.gouge(12 + i * 22, 430, 10 + i * 22, 560, 8, k(.2))
    a.skull(52, 236, .54, 6, W, K, jaw=0, line=9); a.path('M-14 196Q40 156 116 186L132 200L-14 214Z', K, W, 7); a.path('M0 168Q48 132 104 176L104 192L0 200Z', K, W, 7)     # a cap with a job to do
    # barrier
    with a.group('translate(140 474) rotate(-7)'):
        a.rect(-10, -30, 460, 60, K, W, 12); a.rect(-10, -30, 460, 60, W)
        for i in range(8): x = i * 60; a.path('M%d -30L%d -30L%d 30L%d 30Z' % (x + 22, x + 52, x + 26, x - 4), K)
        a.circle(0, 0, 42, K, W, 9); a.circle(0, 0, 14, C)
        a.circle(318, -2, 30, C, K, 9); a.gouge(306, -14, 326, -18, 6, W)
    # pay here
    a.brush([(-30, 380), (40, 372), (120, 352)], [96, 84, 70], K, W, 11); a.poly([(112, 312), (134, 306), (142, 394), (120, 400)], C, K, 7)
    for i in range(3): a.poly([(20 + i * 34, 338 - i * 4), (34 + i * 34, 312 - i * 4), (46 + i * 34, 334 - i * 4)], W, K, 4)
    skelhand(a, 176, 342, .94, -6)
    a.heart(330, 226, 1.62, W, K, 9, 8); a.heart(330, 224, 1.28, C, K, 5, 8); a.gouge(286, 186, 306, 158, 14, W, .2)
    for i in range(9): t = 188 + i * 21; a.gouge(*pol(330, 196, 112, t), *pol(330, 196, 142 + 12 * (i % 2), t), 11, W)
    return a

def live_wire():
    a = art(15); a.bg(C); a.speed(256, 230, 250, 560, 44, K, 20); a.burst(256, 236, 186, 296, 19, K, None, 0, .16); a.burst(256, 236, 172, 262, 19, W, None, 0, .16, 4); a.burst(256, 236, 150, 232, 19, K, None, 0, .14, 2)
    # the road is a cable, and it is live
    a.brush([(-40, 520), (120, 462), (256, 452), (392, 470), (560, 430)], [98, 90, 86, 90, 100], K, W, 12); a.brush([(-40, 520), (120, 462), (256, 452), (392, 470), (560, 430)], [98, 90, 86, 90, 100], K)
    for x, y, r in [(40, 490, -22), (118, 463, -14), (400, 470, 6), (478, 456, -10)]: a.rect(x - 26, y - 6, 52, 13, C, rot=r)
    for i in range(7):                                                                                        # bare copper where the foot came down
        t = i / 6; x = lerp(196, 322, t); a.brush([(x - 14, 412), (x + 6, 452), (x - 8, 496)], [12, 17, 12], W if i % 2 else C, K, 5)
    # X-ray
    body = dict(head=(256, 116), neck=(256, 172), hip=(256, 300), arms=[((172, 158), (104, 82)), ((340, 168), (420, 100))], legs=[((196, 354), (222, 432)), ((336, 346), (396, 402))], look=0)
    a.pilot(body, 1.42, keyline=17, hair=K, visor=K); 
    skeleton(a, (256, 118), (256, 174), (256, 296), [((174, 160), (108, 88)), ((338, 170), (416, 106))], [((200, 354), (222, 424)), ((332, 346), (388, 396))], 1.0, 0, sw=3)
    for i in range(9): t = -156 + i * 16.5; a.poly([pol(256, 104, 42, t - 6), pol(256, 104, 42, t + 6), pol(256, 104, 92 + 10 * (i % 2), t)], C, K, 6)
    for x1, y1, x2, y2, w in [(206, 446, 44, 300, 44), (316, 446, 470, 290, 44)]: a.bolt(x1, y1, x2, y2, w, W, K, 8, 2, .62)
    return a

def bomb_face(a, x, y, r, mood=1):
    a.circle(x, y, r, K, W, 14); a.circle(x, y, r, K); a.brush([pol(x, y, r * .82, t) for t in range(188, 262, 12)], [0, 15, 19, 14, 0], W); a.oval(*pol(x, y, r * .8, 276), 9, 6, W, rot=10)
    a.path('M%s' % 'L'.join('%s %s' % (f(p), f(q)) for p, q in [pol(x, y, r * .97, t) for t in range(-20, 100, 5)] + [pol(x - r * .09, y - r * .09, r * .86, t) for t in range(100, -20, -5)]) + 'Z', kc(.62))
    for m in (-1, 1): a.path('M%s %sL%s %sQ%s %s %s %sZ' % tuple(f(v) for v in (x + m * r * .12, y - r * .02, x + m * r * .56, y - r * .3, x + m * r * .52, y + r * .14, x + m * r * .16, y + r * .1)), C); a.circle(x + m * r * .30, y - r * .02, r * .06, K)
    a.path('M%s %sQ%s %s %s %sQ%s %s %s %sZ' % tuple(f(v) for v in (x - r * .52, y + r * .26, x, y + r * .44, x + r * .52, y + r * .26, x, y + r * .92, x - r * .52, y + r * .26)), W)
    for i in range(1, 7): t = i / 7; a.line(x - r * .52 + r * 1.04 * t, y + r * .26, x - r * .4 + r * .8 * t, y + r * .72, K, 5)
    a.path('M%s %sQ%s %s %s %s' % tuple(f(v) for v in (x - r * .44, y + r * .47, x, y + r * .68, x + r * .44, y + r * .47)), None, K, 5)

def lit_fuse():
    a = art(16); a.bg(W); a.bg(a.lin(0, 0, 0, 560, (0, k(.62)), (.42, W), (1, W))); a.circle(150, 120, 250, C); a.speed(120, 104, 150, 700, 40, K, 16, -20, 130)
    pts = [(116, 108), (190, 124), (262, 78), (356, 70), (414, 108), (384, 158), (298, 164), (268, 206), (304, 262)]
    ws = [16, 22, 27, 32, 38, 43, 48, 52, 56, 58]
    a.brush(pts, [w + 16 for w in ws], W, per=20); a.road(pts, ws, K, W, C, .05, .055, per=20)
    a.burst(110, 104, 46, 128, 15, W, K, 10, .28); a.burst(110, 104, 26, 74, 13, C, K, 7, .28); a.circle(110, 104, 13, W)
    for i in range(16): t = i * 22.5 + 8; r = 140 + 26 * (i % 3); a.gouge(*pol(110, 104, r, t), *pol(110, 104, r + 24, t), 9, K)
    with a.group('translate(308 262) rotate(3) scale(.86)'): a.path('M-54 -34L54 -34L60 26L-60 26Z', K, W, 12); a.path('M-54 -34L54 -34L60 26L-60 26Z', k(.72)); a.path('M-54 -34L54 -34L55 -18L-55 -18Z', W)
    bomb_face(a, 306, 396, 134)
    return a

def ghost_note():
    a = art(18); a.bg(C); a.circle(262, 262, 218, K)
    for i in range(5):                                                                                          # the stave is a road it has already left
        y = 356 + i * 26; a.brush([(-20, y + 60), (120, y + 14), (280, y - 26), (400, y - 86), (540, y - 190)], [10, 9, 8, 7, 5], K if i else W)
    a.circle(262, 262, 218, a.rad(262, 262, 218, (0, K), (.8, K), (1, kc(.7))))
    for i in range(5):
        y = 356 + i * 26
        with a.clip('M262 262m-218 0a218 218 0 1 0 436 0a218 218 0 1 0 -436 0'): a.brush([(-20, y + 60), (120, y + 14), (280, y - 26), (400, y - 86), (540, y - 190)], [10, 9, 8, 7, 5], C)
    # an eighth note under a bedsheet
    note = [(300, 60), (330, 96), (386, 128), (424, 176), (420, 236), (398, 278), (396, 226), (366, 194), (330, 182), (326, 260), (322, 350), (300, 410), (296, 446), (262, 432), (238, 462), (206, 438), (170, 458), (150, 424), (112, 418), (108, 362), (132, 312), (186, 286), (240, 290), (282, 306), (284, 200), (284, 110)]
    a.blob(note, W, K, 26); a.blob(note, W)
    with a.clip(catmull(note)):
        a.brush([(322, 100), (330, 190), (322, 300), (312, 400), (290, 470)], [14, 18, 26, 44, 60], k(.42)); a.brush([(330, 110), (392, 150), (420, 210), (404, 290)], [6, 16, 24, 10], k(.42))
        for x in (150, 206, 262): a.gouge(x, 460, x + 12, 392, 10, k(.6))
        a.brush([(118, 440), (200, 450), (300, 440)], [30, 26, 30], k(.3))
    with a.group('translate(206 352) rotate(-12)'):
        a.oval(-34, -8, 17, 27, K, rot=8); a.oval(30, -8, 17, 27, K, rot=-8); a.oval(-2, 42, 15, 22, K); a.oval(-38, -16, 5, 8, W); a.oval(26, -16, 5, 8, W)
    # the sights that lost it
    with a.group('translate(92 122) rotate(-14)'):
        for w, s in ((W, 20), (K, 9)): a.circle(0, 0, 46, None, w, s); a.path('M-74 0L-24 0M24 0L74 0M0 -74L0 -24M0 24L0 74', None, w, s)
        a.path('M-14 -12Q-12 -26 2 -24Q18 -20 10 -6Q2 0 2 8', None, W, 14); a.path('M-14 -12Q-12 -26 2 -24Q18 -20 10 -6Q2 0 2 8', None, K, 8); a.circle(3, 18, 5, K)
    return a

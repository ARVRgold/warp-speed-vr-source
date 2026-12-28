"""Wide pictures: 12 track posters and 4 mode posters (768 x 512) and 4 record sleeves (512 x 512). Picture only, no lettering."""
from duets import *

TRACKS = ['soundhole', 'tape_deck', 'ghost_train', 'underpass', 'scrapheap', 'static', 'soundhole_reversed', 'ghost_train_midnight', 'static_full_storm', 'star_jar', 'windfall', 'ceasefire']
MODES = ['all_nighter', 'bootleg', 'mixtape', 'tonight']
RECORDS = ['demo_tape', 'loud', 'b_sides', 'big_ideas']
JOBS = [('tracks', n) for n in TRACKS] + [('modes', n) for n in MODES] + [('records', n) for n in RECORDS]
INKS = dict(soundhole=('orange', 'gold'), tape_deck=('pink', 'gold'), ghost_train=('road', 'nerve'), underpass=('cyan', 'gold'), scrapheap=('orange', 'gas'), static=('nerve', 'gas'),
            soundhole_reversed=('cyan', 'pink'), ghost_train_midnight=('nerve', 'gold'), static_full_storm=('cyan', 'gas'),
            all_nighter=('noise', 'gold'), bootleg=('gold', 'pink'), mixtape=('pink', 'gas'), tonight=('gas', 'nerve'), demo_tape=('gas', 'noise'), loud=('noise', 'gold'), b_sides=('nerve', 'pink'),
            star_jar=('pink', 'gas'), windfall=('road', 'gold'), ceasefire=('cyan', 'noise'), big_ideas=('road', 'gold'))

def make(group, name):
    """A full-bleed print on its own sheet: scissor-cut edges, creases, tape."""
    a = globals()[name](); rng = np.random.default_rng(seed_of(name)); S = 2; H, Wd = a.h * S, a.w * S
    pic, _ = press(shoot(a.svg(S), Wd, H), paper(rng, H, Wd, PAPER * 1.03), [INK[q] for q in INKS[name]], rng); m = (9 if group != 'records' else 7) * S
    d, db = torn_edges(rng, H, Wd, m, H - m - 10, .45); base = paper(rng, H, Wd); fib = 5 + 4 * np.clip(noise(rng, 4, Wd, 50, 3)[1][None] + .4, 0, 2)
    if group == 'records':                                                                         # a sleeve: printed to the edge, ring wear where the disc sat
        yy, xx = np.mgrid[0:H, 0:Wd].astype(np.float32); r = np.hypot(xx - Wd / 2, yy - H / 2); w = np.exp(-((r - Wd * .455) / 7) ** 2) + .5 * np.exp(-((r - Wd * .435) / 14) ** 2)
        e = np.minimum(np.minimum(xx, Wd - xx), np.minimum(yy, H - yy)); w = w * smooth(-.25, .7, noise(rng, H, Wd, 90, 4)) * .62 + np.exp(-e / 5) * smooth(-.3, .5, noise(rng, H, Wd, 30, 3)) * .9
        w = np.clip(w * smooth(-.7, .4, noise(rng, H, Wd, 3, 2) + .3), 0, 1)[..., None]; return quantize(down(creases(pic * (1 - w) + base * 1.06 * w, rng, [('v', Wd * .985, 0)], .7), S))
    ins = np.minimum(d, db + fib); sheet = smooth(-1, 1, ins); pr = smooth(-1, 1, np.minimum(d, db)); sh = np.roll(ndi.gaussian_filter(sheet, 5), (6, 4), (0, 1)); base = base * (1 - .5 * (sh * (1 - sheet))[..., None])
    out = base * (1 - sheet[..., None]) + (PAPER * 1.12 * (1 - pr[..., None]) + pic * pr[..., None]) * sheet[..., None]
    out = creases(out, rng, [('v', Wd * rng.uniform(.32, .35), .004), ('v', Wd * rng.uniform(.65, .68), -.004)], .7)
    for x, t in (((26, -38), (a.w - 26, 38)) if rng.random() < .6 else ((a.w / 2, 3),)): out = tape(out, rng, x * S, 16 * S, 170, 48, t + rng.uniform(-5, 5))
    return quantize(down(out, S))

def flyer(a, x, y, s, rot=0, trail=True, fill=K, line=W, hot=G):
    """A glider and its pilot from behind and above; the road they lay streams away."""
    with a.group('translate(%s %s) rotate(%s) scale(%s)' % (f(x), f(y), f(rot), f(s))):
        w = 'M-100 14L-6 -30L6 -30L100 14L92 22L10 4L-10 4L-92 22Z'
        a.path(w, fill, line, 13); a.path(w, fill); a.path('M-78 9L-18 -20L-10 -14L-50 8Z', hot); a.path('M78 9L18 -20L10 -14L50 8Z', hot)
        a.brush([(0, 0), (0, 26), (-8, 66)], [30, 24, 12], fill, line, 6); a.brush([(4, 24), (12, 66)], [14, 10], fill, line, 5); a.circle(0, -8, 15, fill, line, 5)
        for i in range(4): a.poly([(-7 + i * 5, -18), (-2 + i * 5, -18), (-6 + i * 5, -36)], hot, fill, 2)

def eye(a, x, y, w, h, tilt=0, white=G, iris=C, look=(0, 0), slit=True):
    """A mean eye: a lid cut from the block, a colored ball, a slit for a pupil."""
    with a.group('translate(%s %s) rotate(%s)' % (f(x), f(y), f(tilt))):
        d = 'M%s %sQ%s %s %s %sQ%s %s %s %sZ' % tuple(f(q) for q in (-w, 0, -w * .1, -h * 1.5, w, -h * .12, w * .1, h * 1.75, -w, 0))
        a.path(d, white, K, w * .34); a.path(d, white, W, w * .16); a.path(d, white, K, w * .06); r = h * .82; lx, ly = look; a.circle(lx, ly, r, iris, K, w * .07)
        if slit: a.oval(lx, ly, r * .27, r * .86, K)
        else: a.circle(lx, ly, r * .46, K)
        a.circle(lx - r * .38, ly - r * .38, r * .17, W); a.brush([(-w * 1.25, -h * .55), (-w * .1, -h * 1.5), (w * 1.2, -h * .5)], [2, h * .62, 3], K)

def jaws(a, x, y, r, n, long, short, fill=W, turn=0):
    """Teeth all the way round a hole, longest at the top and the bottom."""
    for i in range(n):
        t = turn + (i + .5) * 360 / n; q = abs(math.sin(math.radians(t)))
        h = (short + (long - short) * q ** 1.6) * (1 if i % 2 else .74); w = 180 / n * .92
        a.poly([pol(x, y, r, t - w), pol(x, y, r - h, t + a.r.uniform(-2, 2)), pol(x, y, r, t + w)], fill, K, 6)


def soundhole():
    a = Art(768, 512, 51); a.bg(C); a.bg(a.lin(0, 0, 0, 330, (0, kc(.5)), (.7, kc(0)))); a.circle(384, 262, 250, G); a.circle(384, 262, 206, W)
    for i in range(6): y = 268 + i * 25; a.rect(100, y, 570, 5 + i * 2.6, C)
    for x, y, w in ((70, 120, 150), (640, 92, 190), (560, 170, 110), (180, 190, 90)): a.brush([(x - w / 2, y), (x, y - 5), (x + w / 2, y + 2)], [0, 17, 0], K); a.brush([(x - w / 3, y + 13), (x + w / 3, y + 14)], [6, 3], K)
    # hi-hats and a horn on the horizon
    for x, y, s in ((96, 330, 1), (690, 318, 1.15)): a.oval(x, y, 74 * s, 15 * s, K, W, 6, -8); a.oval(x, y - 17 * s, 66 * s, 13 * s, K, W, 6, 7); a.rect(x - 4, y - 54 * s, 8, 300, K)
    # the guitar, as big as a hill
    body = [(384, 214), (446, 192), (500, 206), (520, 254), (508, 306), (556, 350), (598, 432), (590, 560), (178, 560), (170, 432), (212, 350), (260, 306), (248, 254), (268, 206), (322, 192)]
    a.blob(body, K, W, 14); a.blob(body, K); a.brush([(176, 470), (190, 400), (246, 336), (276, 300), (262, 250), (284, 214)], [4, 9, 11, 9, 9, 3], C); a.brush([(592, 470), (578, 400), (522, 336), (492, 300), (506, 250), (484, 214)], [3, 5, 6, 5, 5, 2], C)
    a.path('M352 -20L416 -20L424 330L344 330Z', K, W, 9); 
    for i in range(9): y = -4 + i * 27; a.rect(347, y, 74, 5, W)
    for i in (1, 3, 5): a.circle(384, 10 + i * 27, 6, G)
    a.circle(384, 380, 116, W); a.circle(384, 380, 108, K); a.circle(384, 380, 100, G); a.circle(384, 380, 90, K); a.circle(384, 380, 86, a.rad(384, 380, 86, (0, W), (.18, G), (.62, kg(.55)), (1, K)))
    for i in range(20): a.poly([pol(384, 380, 24, i * 18), pol(384, 380, 86, i * 18 - 2.4), pol(384, 380, 86, i * 18 + 2.4)], K)
    jaws(a, 384, 380, 108, 18, 54, 26)
    for i in range(6): x = 357 + i * 11; a.line(x, -10, 384 + (x - 384) * 1.75, 530, W, 4.2 - i * .4)
    eye(a, 300, 262, 38, 22, 16, G, C, (6, 3)); eye(a, 468, 262, 38, 22, 164, G, C, (6, -3))
    a.road([(384, 392), (330, 440), (470, 490), (384, 600)], [4, 10, 34, 90], G, K, K, .05, .05)
    flyer(a, 392, 336, .78, -9)
    return a

def reel(a, x, y, r, rot=0, fill=W, ink=K, spokes=6):
    a.circle(x, y, r, fill, ink, r * .06)
    for i in range(spokes): t = rot + i * 360 / spokes; p = pol(x, y, r * .62, t); a.poly([pol(x, y, r * .98, t - 9), pol(x, y, r * .98, t + 9), pol(x, y, r * .66, t + 13), pol(x, y, r * .66, t - 13)], ink)
    a.circle(x, y, r * .52, ink)

def tape_deck():
    a = Art(768, 512, 52); a.bg(K); a.bg(a.rad(384, 250, 460, (0, kc(.45)), (.55, kc(.85)), (1, K)))
    # a cassette as big as a house, seen from below its window
    a.path('M66 70L702 70L742 470L26 470Z', K, W, 13); a.path('M66 70L702 70L742 470L26 470Z', K); a.path('M108 100L660 100L680 330L88 330Z', C); a.path('M104 262L664 262L668 292L100 292Z', G); a.path('M106 238L662 238L663 246L105 246Z', K)
    for x, y in ((84, 90), (684, 90), (48, 448), (720, 448)): a.circle(x, y, 13, W, K, 6); a.line(x - 7, y - 6, x + 7, y + 6, K, 5)
    a.path('M198 330L570 330L618 470L150 470Z', K, W, 8)
    for i in range(9): x = 200 + i * 41; h = 46 + 20 * (i % 2); a.poly([(x, 332), (x + 38, 332), (x + 19 + a.r.uniform(-3, 3), 332 + h)], W, K, 5)                                    # and it bites
    for i in range(10): x = 160 + i * 45; h = 34 + 16 * (i % 2); a.poly([(x, 468), (x + 40, 468), (x + 20 + a.r.uniform(-3, 3), 468 - h)], W, K, 5)
    for x in (240, 340, 428, 528): a.oval(x, 412, 19, 15, W, K, 6)
    a.rect(140, 128, 488, 148, K, W, 9, r=74)
    # reels: one full, one nearly empty
    a.circle(222, 202, 104, K, W, 5); [a.circle(222, 202, r, None, k(.45) if r % 8 else W, 2.4) for r in range(62, 104, 6)]; reel(a, 222, 202, 56, 8); a.circle(546, 202, 68, K, W, 5); reel(a, 546, 202, 56, 25)
    for x, lx in ((222, 6), (546, -6)): a.circle(x, 202, 33, G, K, 5); a.circle(x + lx, 206, 21, C, K, 4); a.oval(x + lx, 206, 5.5, 18, K); a.circle(x + lx - 8, 198, 4.5, W)      # the reels look back
    a.brush([(140, 122), (216, 128), (300, 176)], [6, 34, 4], K, W, 6); a.brush([(622, 122), (552, 128), (470, 176)], [6, 34, 4], K, W, 6)
    # the tape has come loose, and it is a road
    pts = [(222, 304), (300, 330), (420, 268), (520, 316), (480, 390), (360, 420), (262, 500), (220, 640)]; ws = [20, 26, 34, 46, 62, 86, 130, 220]
    a.brush(pts, [w + 14 for w in ws], W, per=20); a.road(pts, ws, K, C, G, .05, .04, per=20)
    a.path('M640 -20L700 -20L664 196L628 190Z', W, K, 8); a.path('M622 186L672 194L640 244L612 220Z', K, W, 7)                  # the tonearm waits
    flyer(a, 404, 352, .74, 10)
    return a

def ferris(a, x, y, r, line=W, cab=C, spokes=12, rot=0, clock=False):
    for q in (1, .86): a.circle(x, y, r * q, None, K, 20); a.circle(x, y, r * q, None, line, 7)
    for i in range(spokes): t = rot + i * 360 / spokes; a.line(*pol(x, y, r * .1, t), *pol(x, y, r, t), line, 4); a.line(*pol(x, y, r * .86, t), *pol(x, y, r, t + 180 / spokes), line, 3)
    for i in range(spokes): px, py = pol(x, y, r, rot + i * 360 / spokes); a.path('M-16 2L16 2L12 26L-12 26Z M-18 0Q0 -22 18 0Z', cab, K, 6, 'transform="translate(%s %s)"' % (f(px), f(py)))
    a.circle(x, y, r * .13, line, K, 7)

def ghost_train():
    a = Art(768, 512, 53); a.bg(K); a.circle(600, 130, 300, a.rad(600, 130, 300, (0, kg(.35)), (.6, kg(.8)), (1, K)))
    for i in range(60): a.circle(a.r.uniform(0, 768), a.r.uniform(0, 250), a.r.uniform(.8, 2.4), W)
    ferris(a, 604, 188, 140, W, G, 12, 8); a.path('M604 188L532 420M604 188L676 420', None, W, 11)
    # the coaster climbs behind the tunnel
    tr = [(-20, 250), (70, 120), (170, 60), (262, 110), (330, 250), (430, 330)]; a.curve(tr, W, 16); a.curve(tr, K, 7)
    for x, y in ((30, 190), (92, 100), (164, 62), (232, 86)): a.line(x, y, x, 470, W, 4); a.line(x, y + 60, x + 60, y + 150, W, 3)
    for x, y, t in ((186, 48, 6), (226, 64, 26), (262, 90, 40)): a.rect(x - 17, y - 14, 34, 22, C, K, 6, 6, t)
    # the mouth of the ghost train
    head = [(110, 520), (96, 380), (112, 268), (170, 186), (258, 156), (346, 186), (404, 268), (420, 380), (406, 520)]
    a.blob(head, C, K, 26); a.blob(head, C, W, 10); a.blob(head, C); a.path('M112 268L52 150L170 190ZM404 268L464 150L346 190Z', C, K, 12)
    a.brush([(120, 420), (120, 300), (190, 200)], [30, 24, 4], kc(.45)); a.brush([(400, 420), (398, 300), (330, 200)], [44, 34, 4], kc(.6))
    for m in (-1, 1): a.path('M%d 292Q%d 208 %d 240Q%d 290 %d 304Z' % (258 + m * 26, 258 + m * 66, 258 + m * 118, 258 + m * 104, 258 + m * 44), K, K, 6); a.circle(258 + m * 74, 268, 17, W); a.circle(258 + m * 70, 272, 7, K)
    a.path('M236 300L258 272L280 300L270 312L246 312Z', K); a.path('M136 350Q258 300 380 350L398 540L118 540Z', K, K, 8)
    for i in range(7): x = 146 + i * 33; h = 46 + 18 * (i % 2); y = 344 - 22 * math.sin(math.pi * (i + .5) / 7); a.poly([(x, y), (x + 30, y), (x + 15, y + h)], W, K, 5)
    # train with a lamp, coming out on time
    a.path('M206 420L310 420L324 520L192 520Z', K, W, 8); a.circle(258, 462, 30, G, W, 8); a.circle(258, 462, 14, W); a.poly([(240, 470), (276, 470), (620, 620), (-90, 620)], G); a.circle(258, 462, 28, W, K, 7)
    for m in (-1, 1): a.line(258 + m * 20, 500, 258 + m * 190, 620, W, 10)
    # pier and water
    a.path('M430 420L780 404L780 530L430 530Z', K, W, 8)
    for i in range(9): a.gouge(448 + i * 36, 510, 470 + i * 40, 430, 7, C if i % 3 == 0 else k(.4))
    flyer(a, 470, 372, .82, 16)
    return a

def underpass():
    a = Art(768, 512, 54); a.bg(K); cx, cy = 404, 236
    for i, r in enumerate((470, 372, 290, 222, 166, 120)):                                                                     # rings of the drain
        a.circle(cx, cy, r, W if i % 2 == 0 else C, K, 10); a.circle(cx, cy, r - 12 + i, K); a.circle(cx, cy, r - 12 + i, a.rad(cx, cy, r, (0, kc(.25)), (1, kc(.92 - i * .06))))
        for j in range(26): t = j * 360 / 26 + i * 7; a.line(*pol(cx, cy, r - 14, t), *pol(cx, cy, r * .80, t), K, 7 - i * .7)
    a.circle(cx, cy, 98, W, K, 8)
    # the train that honks first
    a.speed(cx, cy, 100, 420, 34, W, 20); a.rect(cx - 62, cy - 66, 124, 142, K, W, 7, 16); a.rect(cx - 48, cy - 54, 96, 44, C, r=6); a.line(cx, cy - 54, cx, cy - 10, K, 7)
    for m in (-1, 1): a.circle(cx + m * 36, cy + 32, 19, G, W, 5); a.circle(cx + m * 36, cy + 32, 8, W)
    a.path('M%d %dL%d %dL%d %dL%d %dZ' % (cx - 70, cy + 62, cx + 70, cy + 62, cx + 54, cy + 86, cx - 54, cy + 86), W, K, 6)
    # flood in the invert, light on it
    a.path('M-20 420Q120 372 250 388T540 384T790 414L790 540L-20 540Z', C, K, 10); a.poly([(cx - 60, 392), (cx + 60, 392), (cx + 210, 540), (cx - 210, 540)], G)
    for i in range(16): x, y = a.r.uniform(0, 768), a.r.uniform(410, 505); w = a.r.uniform(40, 120); a.brush([(x - w, y), (x - w / 3, y - 6), (x + w / 3, y + 4), (x + w, y - 2)], [0, 8, 9, 0], W if i % 3 == 0 else K)
    # a sluice gate dropping like a blade
    a.path('M-20 -20L226 -20L226 250L-20 292Z', K, W, 11)
    for i in range(5): a.gouge(16 + i * 46, 0, 16 + i * 46, 240 - i * 4, 8, C)
    a.path('M-20 252L226 212L226 250L-20 292Z', W, K, 8)
    for i in range(6): x = -10 + i * 42; a.poly([(x, 290 - i * 7), (x + 22, 286 - i * 7), (x + 34, 246 - i * 7), (x + 12, 250 - i * 7)], K)
    flyer(a, 262, 372, 1.05, -18, hot=G)
    return a

def carstack(a, x, y, n, w, seed=0):
    for i in range(n):
        yy = y - i * w * .36; dx = (a.r.random() - .5) * w * .16; m = -1 if (i + seed) % 2 else 1; q = ['C', 'W', 'G', 'K'][(i * 3 + seed) % 4]; col = dict(C=C, W=W, G=G, K=k(.72))[q]
        with a.group('translate(%s %s) rotate(%s) scale(%s %s)' % (f(x + dx), f(yy), f(a.r.uniform(-5, 5)), f(m * w / 200), f(w / 200))):
            d = 'M-100 -8L-98 -34L-58 -42L-34 -74L38 -74L64 -42L98 -34L100 -8Z'; a.path(d, col, K, 9); a.path('M-46 -44L-28 -66L-2 -66L-2 -44ZM8 -66L32 -66L50 -44L8 -44Z', K)
            for px in (-58, 58): a.circle(px, -8, 19, K, None); a.circle(px, -8, 8, k(.4))
            a.line(-92, -26, -60, -30, K, 5); a.line(66, -30, 94, -24, K, 5); a.gouge(-20, -20, 40, -26, 5, K)

def scrapheap():
    a = Art(768, 512, 55); a.bg(C); a.bg(a.lin(0, 0, 0, 400, (0, kc(.72)), (.6, kc(.08)), (1, C))); a.circle(420, 330, 130, G); 
    for i in range(4): a.rect(270, 350 + i * 22, 300, 6 + i * 3, C)
    a.path('M-20 452Q200 420 384 440T790 440L790 540L-20 540Z', K)
    for x, n, w, s in ((250, 5, 104, 1), (556, 6, 100, 2)): carstack(a, x, 456, n, w, s)
    for x, n, w, s in ((64, 6, 208, 0), (708, 7, 200, 3)): carstack(a, x, 520, n, w, s)
    # the magnet that drags you off line
    a.line(404, -20, 404, 84, K, 9); a.line(396, -20, 340, 100, K, 5); a.line(412, -20, 468, 100, K, 5); a.path('M320 96L488 96L508 136L300 136Z', K, W, 9); a.rect(306, 132, 196, 24, G, K, 8, 5)
    for i in range(6): x = 326 + i * 31; a.gouge(x, 168, x + (404 - x) * -.18, 204 + 12 * (i % 2), 10, W)
    with a.group('translate(404 262) rotate(-16)'): d = 'M-100 -8L-98 -34L-58 -42L-34 -74L38 -74L64 -42L98 -34L100 -8Z'; a.path(d, W, K, 13); a.path('M-46 -44L-28 -66L-2 -66L-2 -44ZM8 -66L32 -66L50 -44L8 -44Z', K); [a.circle(px, -6, 22, K, W, 5) for px in (-58, 58)]; [a.circle(px, -6, 8, W) for px in (-58, 58)]; a.gouge(-90, -22, 92, -22, 7, C)
    for i in range(14): x, y = a.r.uniform(200, 600), a.r.uniform(200, 440); a.shard(x, y, a.r.uniform(6, 12), K, W, 3)
    a.road([(384, 456), (400, 478), (340, 510), (300, 580)], [20, 44, 90, 180], G, K, K, .04, .04); flyer(a, 392, 408, .84, 14, hot=G)
    return a

def mast(a, x, y, h, w, line=W, ink=K, lamp=G):
    n = max(5, int(h / (w * 1.6))); P = lambda t, m: (x + m * w * .5 * (1 - t * .72), y - h * t)
    for col, ex in ((ink, 14), (line, 0)):
        for m in (-1, 1): a.line(*P(0, m), *P(1, m), col, w * .11 + ex)
        for i in range(n): a.line(*P(i / n, -1 if i % 2 else 1), *P((i + 1) / n, 1 if i % 2 else -1), col, w * .07 + ex * .7); a.line(*P((i + 1) / n, -1), *P((i + 1) / n, 1), col, w * .05 + ex * .5)
        a.line(x, y - h, x, y - h * 1.12, col, w * .09 + ex)
    a.circle(x, y - h * 1.12, w * .16, lamp, ink, 5)

def static():
    a = Art(768, 512, 56); a.bg(K); a.bg(a.rad(330, 160, 460, (0, kc(.2)), (.5, kc(.62)), (1, K)))
    for i in range(5):                                                                                                         # storm cloud, cut from paper
        y = 40 + i * 14; a.blob([(-40, -60), (820, -60), (800, y + 20), (690, y + 60), (600, y + 26), (500, y + 70), (380, y + 30), (270, y + 76), (160, y + 34), (60, y + 72), (-30, y + 30)], (K, kc(.6), K, kc(.8), K)[4 - i] if i < 4 else K, None) if i == 0 else None
    cl = [(-40, -60), (820, -60), (800, 60), (690, 106), (600, 66), (500, 118), (390, 74), (270, 126), (160, 80), (60, 120), (-30, 70)]; a.blob(cl, K, C, 9); a.hatch(20, 40, 760, 30, 26, 46, 70, 6, C)
    # sea and headland
    a.path('M-20 430Q90 404 190 426T400 424T610 428T790 420L790 540L-20 540Z', C, K, 9)
    for i in range(16): x, y = a.r.uniform(0, 768), a.r.uniform(440, 505); w = a.r.uniform(26, 70); a.brush([(x - w, y), (x, y - 7), (x + w, y)], [0, 8, 0], K if i % 2 else W)
    a.path('M430 452L470 396L560 372L700 366L790 380L790 540L400 540Z', K, W, 9)
    mast(a, 226, 440, 306, 66); mast(a, 600, 380, 262, 58); mast(a, 420, 430, 160, 34, C)
    for x1, y1, x2, y2 in ((226, 124, 20, 440), (226, 124, 400, 440), (226, 230, 90, 440), (600, 110, 470, 400), (600, 110, 760, 384), (600, 200, 700, 376)): a.line(x1, y1, x2, y2, K, 9); a.line(x1, y1, x2, y2, W, 3)
    a.bolt(350, 70, 236, 104, 26, W, K, 7, 2, .7)
    a.bolt(488, 104, 438, 418, 62, G, K, 10, 3, .62); a.burst(436, 416, 18, 58, 11, W, K, 7, .25)
    with a.group('translate(660 226) rotate(24)'): a.path('M-54 -10Q0 62 54 -10Q0 14 -54 -10Z', W, K, 8); a.line(0, 0, 0, -44, K, 9); a.circle(0, -46, 9, G, K, 5); a.line(0, 30, 0, 70, W, 8)
    a.road([(236, 300), (300, 360), (400, 330), (330, 400), (120, 440), (-60, 560)], [6, 16, 26, 50, 110, 210], G, K, K, .05, .05); flyer(a, 310, 312, .86, -22, hot=G)
    return a

def soundhole_reversed():
    # the same guitar from the inside, printed as a negative
    a = Art(768, 512, 57); a.bg(K); a.circle(384, 244, 560, a.rad(384, 244, 470, (0, kc(.3)), (.55, kc(.78)), (1, K)))
    for i in range(22):                                                                                                        # braces fan away from the hole
        t = i * 360 / 22 + 4; p, q = pol(384, 244, 214, t), pol(384, 244, 620, t - 3); r = pol(384, 244, 620, t + 3.4); a.poly([p, q, r], C if i % 2 else K, K, 6)
    a.circle(384, 244, 220, K); a.circle(384, 244, 208, C); a.circle(384, 244, 192, K); a.circle(384, 244, 184, W); a.circle(384, 244, 184, a.rad(384, 330, 220, (0, W), (.45, g(.35)), (1, G)))
    d = 'M384 244m-184 0a184 184 0 1 0 368 0a184 184 0 1 0 -368 0'
    with a.clip(d):
        a.circle(384, 336, 92, W); a.circle(384, 336, 76, K); 
        for i in range(5): a.rect(200, 330 + i * 19, 370, 5 + i * 2, G)
        for x, y, w in ((280, 170, 130), (500, 140, 150), (450, 220, 80)): a.brush([(x - w / 2, y), (x, y - 4), (x + w / 2, y + 3)], [0, 14, 0], K)
        a.path('M180 420Q260 372 330 396T470 388T590 410L590 460L180 460Z', K)
    jaws(a, 384, 244, 194, 22, 74, 34, C)                                                                                       # out between its teeth
    for i in range(6): x = 244 + i * 56; a.line(x, -20, x + (x - 384) * .10, 540, K, 17 - i * 1.4); a.line(x, -20, x + (x - 384) * .10, 540, W, 9 - i * 1.1)
    a.burst(300, 262, 22, 62, 12, C, K, 8, .25)                                                                                # one string has just been hit
    for q in (-26, 26): a.brush([(300, 40), (300 + q, 250), (296, 470)], [2, 5, 2], W)
    a.road([(410, 330), (460, 392), (384, 440), (384, 560)], [12, 48, 120, 300], C, K, K, .04, .04); flyer(a, 420, 318, 1.12, 13, hot=C)
    return a

def ghost_train_midnight():
    a = Art(768, 512, 58); a.bg(K); a.circle(420, 218, 330, a.rad(420, 218, 330, (0, kc(0)), (.6, kc(.35)), (1, K))); a.circle(420, 218, 330, a.rad(420, 218, 330, (0, C), (.55, kc(.3)), (1, K)))
    # the wheel stopped at twelve
    a.path('M420 218L316 540M420 218L524 540', None, K, 28); a.path('M420 218L316 540M420 218L524 540', None, W, 13)
    a.circle(420, 218, 208, K, W, 9); a.circle(420, 218, 178, G, K, 9); a.circle(420, 218, 178, a.rad(400, 190, 200, (0, W), (.5, G), (1, kg(.35))))
    for i in range(12):
        t = i * 30 - 90; a.line(*pol(420, 218, 176, t), *pol(420, 218, 146 if i % 3 else 130, t), K, 15 if i % 3 == 0 else 8); px, py = pol(420, 218, 208, t)
        a.path('M-20 2L20 2L15 32L-15 32Z M-22 0Q0 -26 22 0Z', C, K, 7, 'transform="translate(%s %s)"' % (f(px), f(py))); a.circle(px, py + 14, 5, K)
    a.path('M412 230L408 118L420 84L432 118L428 230Z', K, W, 5); a.path('M408 232L406 100L420 52L434 100L432 232Z', K); a.circle(420, 218, 22, K, W, 7); a.circle(420, 218, 7, C)
    for m in (-1, 1): a.path('M%d 268Q%d 236 %d 258Q%d 290 %d 288Z' % (420 + m * 26, 420 + m * 60, 420 + m * 92, 420 + m * 74, 420 + m * 40), K)
    a.path('M336 318Q420 372 504 318Q492 384 420 386Q348 384 336 318Z', K); [a.poly([(350 + i * 21, 326 + 14 * math.sin(math.pi * (i + .5) / 7)), (368 + i * 21, 326 + 14 * math.sin(math.pi * (i + 1) / 7)), (359 + i * 21, 356 + 8 * math.sin(math.pi * i / 6))], W) for i in range(7)]
    # everything on the pier is awake
    a.path('M-20 456L790 430L790 540L-20 540Z', K, W, 9)
    def sheet(x, y, s, m):
        with a.group('translate(%s %s) scale(%s %s)' % (f(x), f(y), f(s * m), f(s))):
            g0 = [(-6, -150), (44, -120), (58, -50), (74, 30), (96, 70), (56, 56), (40, 86), (12, 58), (-16, 88), (-40, 56), (-78, 76), (-62, 20), (-60, -60), (-48, -124)]
            a.blob(g0, W, K, 13); a.blob(g0, W); a.oval(-22, -84, 12, 19, K, rot=8); a.oval(20, -84, 12, 19, K, rot=-8); a.oval(0, -42, 15, 23, K); a.brush([(48, -100), (58, -30), (72, 40)], [8, 18, 6], k(.4)); a.brush([(-58, -20), (-112, -50), (-130, -96)], [30, 24, 14], W, K, 7)
    sheet(112, 372, 1.5, 1); sheet(676, 384, 1.36, -1); sheet(236, 452, .8, 1); 
    a.road([(470, 440), (500, 470), (440, 500), (420, 580)], [14, 50, 120, 260], C, K, K, .04, .04); flyer(a, 480, 428, .9, 10, hot=G)
    return a

def static_full_storm():
    a = Art(768, 512, 59); a.bg(K); a.speed(330, -40, 80, 900, 46, kc(.35), 16, 20, 160)
    # the wave
    wave = 'M-20 540L-20 250Q60 90 230 66Q400 50 470 150Q500 214 440 246Q420 196 366 190Q290 186 280 270Q276 380 420 440Q580 480 790 420L790 540Z'
    a.path(wave, C, K, 20); a.path(wave, C, W, 9); a.path(wave, C)
    for i in range(9): q = i / 8; a.brush([(lerp(-10, 246, q), 540), (lerp(6, 250, q), lerp(330, 300, q)), (lerp(90, 300, q), lerp(170, 196, q)), (lerp(250, 372, q), lerp(100, 176, q))], [15, 12, 9, 0], K if i % 3 else W)
    claws = [(300, 66, 74, -28), (352, 66, 84, -12), (404, 80, 92, 8), (448, 110, 96, 26), (474, 150, 92, 48), (474, 194, 80, 74), (440, 224, 62, 104), (396, 204, 50, 112), (352, 194, 40, 118)]      # the lip breaks into claws, like a woodcut sea
    for col, e in ((K, 13), (W, 0)):
        for x, y, L, t in claws:
            p = lambda d, o: (x + d * L * math.cos(math.radians(t)) - o * L * math.sin(math.radians(t)), y + d * L * math.sin(math.radians(t)) + o * L * math.cos(math.radians(t)))
            a.brush([p(-.30, .16), p(.10, -.06), p(.55, .02), p(.86, .30), p(.80, .62)], [L * .34 + e, L * .42 + e, L * .32 + e, L * .19 + e, e * .8], col, caps=True); a.brush([p(.20, .06), p(.42, .24), p(.44, .50)], [L * .26 + e, L * .17 + e, e * .8], col, caps=True)
    for i in range(24): x, y = a.r.uniform(430, 600), a.r.uniform(120, 330); a.circle(x, y, a.r.uniform(2, 8), W, K, 3)
    # one mast, going over, with every bolt in the sky on it
    with a.group('translate(-34 0) rotate(17 640 470)'): mast(a, 640, 484, 232, 84)
    a.bolt(590, -26, 676, 206, 58, G, K, 11, 2, .42); a.bolt(752, -26, 690, 206, 50, G, K, 11, 2, .42); a.burst(683, 212, 30, 88, 14, W, K, 9, .28); a.burst(683, 212, 16, 44, 11, G, K, 5, .28)
    a.line(660, 290, 470, 500, K, 10); a.line(660, 290, 470, 500, W, 4)
    a.path('M-20 500Q150 460 300 486T560 482T790 470L790 540L-20 540Z', K, W, 7)
    a.road([(372, 292), (330, 330), (380, 410), (300, 470), (200, 570)], [8, 26, 56, 110, 220], G, K, K, .05, .05); flyer(a, 392, 280, 1.0, 24, hot=G)
    return a

# ------------------------------------------------------------------------------------------------ modes
def zhand(a, x, y, s, rot, fill=K, line=W):
    with a.group('translate(%s %s) rotate(%s) scale(%s)' % (f(x), f(y), f(rot), f(s))):
        for col, e in ((line, 12), (fill, 0)):
            a.brush([(0, 200), (4, 90), (0, 20)], [58 + e, 46 + e, 54 + e], col, caps=True)
            for p, w in (([(-22, 10), (-44, -32), (-36, -76)], [19, 17, 12]), ([(-8, 0), (-16, -54), (0, -98)], [19, 17, 12]), ([(8, 0), (16, -52), (34, -92)], [19, 17, 12]), ([(22, 10), (44, -30), (62, -62)], [18, 15, 10]), ([(-24, 36), (-58, 24), (-72, -8)], [21, 18, 13])): a.brush(p, [v + e for v in w], col, caps=True)
        a.gouge(-8, 60, -4, 170, 8, line); a.gouge(10, 40, 12, 110, 6, line)

def all_nighter():
    a = Art(768, 512, 61); a.bg(K)
    a.poly([(384, 300), (-60, -40), (180, -40)], C); a.poly([(384, 300), (588, -40), (828, -40)], C); a.poly([(384, 300), (330, -40), (438, -40)], C)
    # the moon keeps the time
    a.circle(384, 196, 176, W, K, 16); a.circle(384, 196, 176, a.rad(350, 158, 210, (0, W), (.6, W), (1, k(.55))))
    for i in range(12): t = i * 30 - 90; a.line(*pol(384, 196, 168, t), *pol(384, 196, 144 if i % 3 else 134, t), G if 1 <= i <= 6 else K, 15 if i % 3 == 0 else 9)
    a.skull(384, 184, 1.02, 0, W, K, jaw=8, line=7, eyes=True); 
    for m in (-1, 1): a.circle(384 + m * 43, 170, 10, C)
    # the horde
    for x, y, s, r in ((70, 330, .92, -14), (706, 322, .95, 14), (214, 352, .72, -6), (560, 356, .72, 8), (150, 402, 1.0, 6), (628, 404, 1.0, -8), (296, 420, .84, -10), (476, 420, .84, 10), (20, 430, .9, -20), (752, 424, .9, 18)): zhand(a, x, y, s, r, K, C if y < 370 else W)
    # you, back to the viewer, guitar and blade
    a.path('M200 500Q384 462 568 500L600 560L168 560Z', K, W, 9)
    with a.group('translate(27 32) scale(.93)'): a.pilot(dict(head=(384, 334), neck=(384, 372), hip=(384, 438), arms=[((334, 386), (296, 350)), ((432, 392), (464, 430))], legs=[((358, 476), (346, 522)), ((410, 476), (424, 522))], look=0), .98, keyline=13, hair=G, visor=K)
    a.poly([(302, 362), (292, 352), (196, 226), (214, 236), (312, 346)], W, K, 6); a.line(288, 372, 314, 340, G, 9)
    return a

def bootleg():
    a = Art(768, 512, 62); a.bg(W); a.bg(a.lin(0, 0, 768, 0, (0, k(.72)), (.5, k(.08)), (1, W))); a.speed(620, 190, 120, 900, 46, K, 20, 120, 250)
    # the road you leave them is made of gold
    pts = [(596, 296), (500, 330), (420, 296), (300, 316), (180, 400), (-60, 520)]; ws = [18, 40, 58, 92, 160, 300]; a.brush(pts, [w + 24 for w in ws], K, per=20); a.road(pts, ws, C, K, W, .045, .05, per=20)
    for x, y, s, r in ((330, 246, .84, -4), (196, 292, 1.14, 6), (62, 218, .9, -10)): flyer(a, x, y, s, r, hot=G)
    # you, with the only copy
    a.burst(706, 96, 70, 116, 15, G, K, 8, .16)
    a.pilot(dict(head=(604, 176), neck=(580, 212), hip=(498, 268), arms=[((634, 236), (676, 178)), ((548, 262), (592, 300))], legs=[((440, 262), (380, 296)), ((452, 306), (416, 352))], look=8), 1.24, keyline=15, hair=G)
    with a.group('translate(704 100) rotate(14) scale(.72)'):
        a.rect(-82, -54, 164, 108, C, K, 12, 8); a.rect(-66, -40, 132, 52, W, K, 6, 4); a.rect(-44, -22, 88, 26, K, r=13); [a.circle(m * 26, -9, 10, W) for m in (-1, 1)]; a.path('M-46 54L-34 26L34 26L46 54Z', K); a.gouge(-54, -32, 40, -33, 5, G)
    for i in range(12): x, y = a.r.uniform(380, 740), a.r.uniform(320, 480); a.path('M0 -11L3 -3L11 0L3 3L0 11L-3 3L-11 0L-3 -3Z', C, K, 4, 'transform="translate(%s %s) scale(%s)"' % (f(x), f(y), f(a.r.uniform(.8, 1.7))))
    return a

def mixtape():
    a = Art(768, 512, 63); a.bg(C); a.rays(384, 256, 620, 28, G, .5, 4); a.circle(384, 256, 200, C)
    with a.group('translate(384 262) rotate(-6)'):
        b = 'M-300 -178Q-300 -196 -282 -196L282 -196Q300 -196 300 -178L300 170Q300 190 280 190L-280 190Q-300 190 -300 170Z'; a.path(b, K, W, 22); a.path(b, K); a.path('M-268 -166L268 -166L268 104L-268 104Z', W)
        for x, y in ((-282, -178), (282, -178), (-282, 172), (282, 172)): a.circle(x, y, 9, W)
        # five slots taped onto one label
        cells = [(-262, -160, 104, 82, G), (-154, -160, 100, 82, K), (-50, -160, 100, 82, C), (54, -160, 100, 82, W), (158, -160, 104, 82, K)]
        for i, (x, y, w, h, col) in enumerate(cells): a.rect(x, y + (i % 2) * 5, w, h, col, K, 7, rot=(-3, 2, -2, 3, -2)[i])
        for i in range(4):
            for j in range(3): a.rect(-244 + i * 18, -146 + j * 18, 18, 18, K if (i + j) % 2 else W)                       # a race
        a.brush([(-140, -88), (-104, -120), (-66, -150)], [12, 9, 1], W); a.line(-132, -108, -116, -92, G, 7); a.brush([(-68, -88), (-104, -118), (-142, -148)], [12, 9, 1], W); a.line(-76, -110, -92, -94, G, 7)   # blades
        a.rect(-34, -144, 68, 46, K, r=5); a.circle(-14, -122, 10, W); a.circle(14, -122, 10, W); a.path('M-22 -98L-16 -109L16 -109L22 -98Z', G)                                                                   # the tape
        a.skull(104, -112, .33, 0, W, K, line=10, cracks=False); a.bolt(224, -156, 198, -82, 32, G, None, 0, 2, .6)                                                                                                    # a fight, a twist
        a.path('M-268 -58L268 -50L268 -36L-268 -44Z', G); a.path('M-268 -30L268 -30L268 104L-268 104Z', C)
        a.rect(-178, -14, 356, 100, K, W, 9, 50); reel(a, -118, 36, 42, 10, W); reel(a, 118, 36, 42, 34, W); a.rect(-62, 2, 124, 68, G, K, 6); 
        for i in range(5): a.line(-48 + i * 24, 14, -48 + i * 24, 58 - (i % 3) * 12, K, 9)
        a.path('M-176 190L-146 116L146 116L176 190Z', K, W, 9); [a.circle(x, 156, 11, W) for x in (-94, -34, 34, 94)]
    for m, r in ((-1, -9), (1, 7)):                                                                                              # everybody's hands are on it
        for i in range(4): a.brush([(384 + m * 400, 150 + i * 46), (384 + m * 330, 160 + i * 43), (384 + m * 284, 168 + i * 40)], [48, 42, 32], K, W, 8, caps=True); a.path('M%d %dL%d %dL%d %dZ' % (384 + m * 300, 158 + i * 41, 384 + m * 274, 166 + i * 41, 384 + m * 300, 178 + i * 41), G if m < 0 else C)
    return a

def tonight():
    a = Art(768, 512, 64); a.bg(K)
    for i in range(70): a.circle(a.r.uniform(0, 768), a.r.uniform(0, 300), a.r.uniform(.8, 2.6), W)
    a.circle(150, 118, 78, G, K, 6); a.circle(186, 98, 72, K); a.poly([(340, -30), (428, -30), (640, 470), (128, 470)], C); a.poly([(340, -30), (428, -30), (640, 470), (128, 470)], a.lin(0, 0, 0, 470, (0, kc(.55)), (.55, kc(0))))
    # one page a day; tonight's is still on the pad
    with a.group('translate(384 262) rotate(-4)'):
        a.rect(-150, -160, 312, 350, K, K, 10); a.rect(-158, -170, 312, 350, k(.35), K, 9); a.path('M-166 -178L146 -178L146 172L74 180L-166 172Z', W, K, 11); a.path('M-166 -178L146 -178L146 -112L-166 -112Z', G, K, 9)
        for x in (-110, -30, 50, 118): a.circle(x - 8, -164, 13, K); a.path('M%d -164L%d -208' % (x - 8, x - 8), None, W, 12); a.path('M%d -164L%d -208' % (x - 8, x - 8), None, K, 4)
        st = [pol(-10, 34, 118 if i % 2 == 0 else 50, i * 36 - 90) for i in range(10)]; a.poly([(x + 9, y + 9) for x, y in st], K, K, 8); a.poly(st, C, K, 11); a.skull(-10, 42, .34, 0, W, K, line=11, cracks=False)
        a.path('M146 98Q92 104 74 180L146 172Z', k(.5), K, 8)
    # yesterday's page, already gone
    with a.group('translate(642 330) rotate(28)'): a.path('M-62 -76Q0 -60 64 -80L60 70Q0 92 -66 66Z', W, K, 10); a.path('M-62 -76Q0 -60 64 -80L63 -50Q0 -34 -63 -48Z', k(.5), K, 7); a.path('M-30 -10L32 44M34 -16L-32 48', None, K, 15)
    a.path('M-20 470L790 456L790 540L-20 540Z', K, W, 9)
    for i in range(15): x = 10 + i * 54; a.circle(x, 512 - 12 * (i % 2), 28, K, C if i % 3 else W, 6)                              # heads in the front row
    for x, r in ((92, -8), (236, 6), (566, -6), (716, 8)): zhand(a, x, 470, .52, r, K, W)
    return a

# ------------------------------------------------------------------------------------------------ record sleeves
def demo_tape():
    # a home-dubbed cassette, pinned through the heart of it
    a = Art(512, 512, 71); a.bg(C); a.hatch(40, 40, 480, 480, 16, 700, -45, 13, kc(.18), .1)
    with a.group('translate(248 262) rotate(-12)'):
        b = 'M-206 -128Q-206 -142 -192 -142L192 -142Q206 -142 206 -128L206 124Q206 138 192 138L-192 138Q-206 138 -206 124Z'; a.path(b, K, W, 20); a.path(b, K); a.path('M-182 -116L182 -116L182 66L-182 66Z', W); a.path('M-182 -46L182 -46L182 66L-182 66Z', G); a.rect(-118, -34, 236, 74, K, W, 7, 37); reel(a, -78, 3, 31, 5, W); reel(a, 78, 3, 31, 30, W)
        a.path('M-120 138L-98 82L98 82L120 138Z', K, W, 7); [a.circle(x, 114, 8, W) for x in (-62, -22, 22, 62)]
        for y, w in ((-100, 300), (-78, 240)): a.curve([(-164, y), (-164 + w * .3, y - 5), (-164 + w * .6, y + 5), (-164 + w, y - 2)], K, 6)
        a.path('M104 -104l20 20M124 -104l-20 20', None, G, 8)
    with a.group('translate(300 214) rotate(38)'):
        for col, w in ((K, 34), (W, 18)): a.path('M-196 -26L150 -26Q196 -24 196 6Q196 34 150 32L-120 32', None, col, w)
        a.path('M-120 24L-172 30L-120 40Z', W, K, 6); d = 'M-232 -48Q-176 -52 -170 4Q-176 56 -232 54Q-262 0 -232 -48Z'; a.path(d, W, K, 10); a.gouge(-222, -30, -224, 30, 10, k(.6)); a.path('M-90 -31L130 -31', None, k(.5), 5)
    a.brush([(70, 402), (120, 470), (230, 440), (330, 490), (470, 420), (530, 470)], [13, 13, 14, 13, 13, 13], K); a.brush([(70, 402), (120, 470), (230, 440), (330, 490), (470, 420), (530, 470)], [5, 5, 5, 5, 5, 5], C)
    return a

def loud():
    # a scream with a speaker for a throat
    a = Art(512, 512, 72); a.bg(C); a.rays(256, 270, 460, 24, K, .5, 6)
    lips = [(256, 128), (330, 84), (424, 130), (478, 262), (432, 400), (330, 464), (256, 470), (182, 464), (80, 400), (34, 262), (88, 130), (182, 84)]
    a.blob(lips, K, W, 24); a.blob(lips, W); a.blob(lips, a.lin(0, 90, 0, 470, (0, k(0)), (1, k(.6)))); mouth = [(256, 176), (340, 146), (408, 190), (426, 268), (388, 366), (310, 412), (256, 414), (202, 412), (124, 366), (86, 268), (104, 190), (172, 146)]
    a.blob(mouth, K, K, 14)
    with a.clip(catmull(mouth)):
        for i in range(8): x = 98 + i * 40; a.rect(x, 128 + 15 * abs(i - 3.5) * .5, 36, 62, W, K, 6, 9)
        for i in range(7): x = 118 + i * 40; a.rect(x, 384 - 11 * abs(i - 3) * .9, 36, 60, W, K, 6, 9)
    a.cone(256, 286, 104); a.circle(256, 286, 31, G, K, 7); a.circle(256, 286, 10, K)
    a.brush([(120, 122), (180, 100), (230, 122)], [0, 14, 0], W); a.brush([(108, 410), (170, 450), (240, 458)], [0, 14, 0], W); a.bolt(66, 40, 104, 118, 36, G, K, 9, 1, .5); a.bolt(446, 40, 408, 118, 36, G, K, 9, 1, .5)
    for t in (200, 340): a.gouge(*pol(256, 270, 236, t), *pol(256, 270, 270, t), 16, W)
    return a

def b_sides():
    # ENCORE, half behind the mask, turned over
    a = Art(512, 512, 73); a.bg(K); a.circle(256, 256, 232, C); [a.circle(256, 256, r, None, K, 4) for r in range(226, 120, -9)]; [a.poly([pol(256, 256, 120, t - 5), pol(256, 256, 230, t - 6), pol(256, 256, 230, t + 6), pol(256, 256, 120, t + 5)], W) for t in (-38, 142)]
    face = 'M256 86Q366 86 382 200Q388 292 350 352Q310 410 256 424Q202 410 162 352Q124 292 130 200Q146 86 256 86Z'; a.path(face, K, W, 22); a.path(face, W)
    with a.clip('M256 60L420 60L420 450L256 450L272 400L246 350L268 300L240 250L270 200L244 150Z'):                              # the half you are shown
        a.path(face, K); a.path('M280 214Q324 176 368 214Q340 246 292 240Z', G); a.circle(328, 219, 9, K); a.path('M264 332Q316 340 344 300Q336 366 268 372Z', G); [a.line(280 + i * 16, 334 - i * 3, 282 + i * 15, 368 - i * 7, K, 5) for i in range(4)]; a.brush([(290, 176), (330, 156), (372, 176)], [0, 15, 0], G)
        for i in range(5): a.gouge(300 + i * 14, 268 + i * 3, 296 + i * 15, 296, 6, k(.3))
    with a.clip('M90 60L256 60L244 150L270 200L240 250L268 300L246 350L272 400L256 450L90 450Z'):
        a.skull(256, 236, 1.62, 0, W, K, jaw=6, line=6)
    a.path('M256 70L244 150L270 200L240 250L268 300L246 350L272 400L256 434', None, K, 10)
    for i in range(7): t = -150 + i * 20; p, q = pol(256, 220, 134, t - 8), pol(256, 220, 134, t + 8); a.poly([p, q, pol(256, 220, 226 - abs(i - 3) * 8, t)], G if i % 2 else K, W, 7)
    return a

def coil(a, x, y, rx, ry, w, lo, hi, line=W, fill=K):
    """A magnet coil round the jar, seen a little from above: the arc from `lo` to `hi` degrees, wound like a pickup."""
    p = [(x + rx * math.cos(math.radians(t)), y + ry * math.sin(math.radians(t))) for t in np.linspace(lo, hi, 25)]
    a.curve(p, K, w + 16); a.curve(p, line, w + 5); a.curve(p, fill, w - 3)
    for i in range(1, 25, 1): q, n = np.array(p[i]), np.array(p[i]) - np.array(p[i - 1]); n = np.array([-n[1], n[0]]) / (np.hypot(*n) or 1) * (w * .36); a.line(*(q - n), *(q + n), line, 3.2)

def star_jar():
    # a small star that somebody has put in a jam jar, with holes in the lid so that it can breathe
    a = Art(768, 512, 61); a.bg(C); a.bg(a.rad(430, 250, 520, (0, kc(0)), (.42, kc(.12)), (1, kc(.8)))); cx, cy = 436, 268; a.rays(cx, cy, 620, 26, kc(.62), .42, 4, 200)
    # the works: chimneys with nothing left to do, a pylon, a row of windows
    a.path('M-20 392L64 392L64 330L150 330L150 372L236 372L236 420L330 420L330 540L-20 540Z', K, W, 7); a.path('M560 420L640 420L640 366L716 366L716 398L790 398L790 540L560 540Z', K, W, 7)
    for x, y, w, h in ((14, 176, 50, 230), (84, 214, 42, 150)): a.path('M%d %dQ%d %d %d %dL%d %dQ%d %d %d %dZ' % (x, y, x + 13, y + h * .5, x - 6, y + h, x + w + 6, y + h, x + w - 13, y + h * .5, x + w, y), K, W, 7); a.oval(x + w / 2, y, w / 2, 8, W, K, 5)
    a.path('M34 172Q22 140 44 128Q30 104 58 96', None, W, 9); mast(a, 712, 392, 170, 46, W, K, G)
    for i in range(13): x = 84 + (i % 5) * 28 if i < 5 else 160 + (i % 4) * 24 if i < 9 else 652 + (i % 4) * 18; a.rect(x, 346 if i < 3 else 392 + (i % 3) * 22, 13, 13, G if i % 3 else W)
    # the magnet cage behind the glass
    coil(a, cx, 122, 226, 36, 24, 180, 360); coil(a, cx, 384, 244, 56, 24, 180, 360)
    # the jar
    jar = 'M%d 92L%d 92Q%d 128 %d 158L%d 420Q%d 470 %d 474L%d 474Q%d 470 %d 420L%d 158Q%d 128 %d 92Z' % (cx - 122, cx + 122, cx + 128, cx + 166, cx + 166, cx + 160, cx + 112, cx - 112, cx - 160, cx - 166, cx - 166, cx - 128, cx - 122)
    a.path(jar, K, W, 17); a.path(jar, a.rad(cx, cy + 12, 210, (0, k(.0)), (.55, kg(.0)), (1, kg(.62))))
    with a.clip(jar):
        a.burst(cx, cy + 14, 128, 196, 17, G, K, 9, .1, 5); a.burst(cx, cy + 14, 116, 152, 17, C, K, 7, .1, 14)
        a.circle(cx, cy + 14, 122, G, K, 10); a.circle(cx, cy + 14, 122, a.rad(cx - 24, cy - 20, 170, (0, kg(0)), (.66, kg(0)), (1, kg(.7))))
        # its face, pressed to the glass
        for m in (-1, 1): a.path('M%d %dQ%d %d %d %dQ%d %d %d %dZ' % tuple(v for q in ((m * 12, -8), (m * 40, -66), (m * 92, -44), (m * 84, 14), (m * 12, -8)) for v in (cx + q[0], cy + 10 + q[1])), W, K, 9); a.circle(cx + m * 47, cy - 12, 17, C, K, 6); a.circle(cx + m * 45, cy - 11, 7, K); a.circle(cx + m * 41, cy - 18, 4, W); a.brush([(cx + m * 4, cy - 18), (cx + m * 46, cy - 60), (cx + m * 104, cy - 66)], [5, 25, 4], K)
        mouth = 'M%d %dQ%d %d %d %dQ%d %d %d %dZ' % (cx - 84, cy + 44, cx, cy + 74, cx + 84, cy + 44, cx, cy + 176, cx - 84, cy + 44); a.path(mouth, K, K, 9)
        with a.clip(mouth):
            for i in range(8): x = cx - 80 + i * 20; h = 26 + 10 * (i % 2); a.poly([(x, cy + 40), (x + 20, cy + 40), (x + 10, cy + 62 + h * .62)], W, K, 3)
            for i in range(6): x = cx - 54 + i * 18; a.poly([(x, cy + 130), (x + 18, cy + 130), (x + 9, cy + 92)], W, K, 3)
    # glass: light on the shoulders, one crack
    a.brush([(cx - 140, 178), (cx - 146, 250), (cx - 142, 330)], [3, 17, 3], W, K, 4); a.brush([(cx - 136, 356), (cx - 134, 384)], [9, 9], W, K, 4); a.brush([(cx + 144, 330), (cx + 144, 412)], [3, 11, 3], W, K, 4)
    a.path('M%d 150L%d 184L%d 196L%d 232M%d 184L%d 176' % (cx + 150, cx + 122, cx + 136, cx + 104, cx + 122, cx + 96), None, K, 11); a.path('M%d 150L%d 184L%d 196L%d 232M%d 184L%d 176' % (cx + 150, cx + 122, cx + 136, cx + 104, cx + 122, cx + 96), None, W, 4.5)
    # the lid, with holes knocked in by hand
    a.path('M%d 34Q%d 22 %d 22L%d 22Q%d 22 %d 34L%d 96Q%d 106 %d 106L%d 106Q%d 106 %d 96Z' % (cx - 140, cx - 138, cx - 122, cx + 122, cx + 138, cx + 140, cx + 144, cx + 142, cx + 126, cx - 126, cx - 142, cx - 144), K, W, 10)
    for i in range(15): a.gouge(cx - 128 + i * 18.3, 50, cx - 129 + i * 18.4, 100, 8, W if i % 4 else C)
    a.oval(cx, 30, 132, 15, W, K, 6)
    for x, y in ((-84, 29), (-36, 34), (16, 27), (66, 33), (102, 28)): a.oval(cx + x, y, 11, 4.5, K)
    # the magnet cage in front
    coil(a, cx, 122, 226, 36, 26, 0, 180); coil(a, cx, 384, 244, 56, 26, 0, 180)
    # the lap goes round it
    pts = [(690, 214), (742, 262), (690, 330), (560, 416), (380, 470), (190, 478), (-50, 600)]; a.road(pts, [7, 18, 30, 48, 74, 120, 220], K, W, G, .05, .05, per=20)
    a.bolt(222, 172, 262, 268, 34, G, K, 8, 1, .5); a.bolt(652, 160, 612, 246, 30, G, K, 8, 1, .5)
    flyer(a, 226, 392, 1.02, 15, hot=G)
    return a

def sunpanel(a, x, y, s, tilt=0, lean=0, face=True):
    # a sunflower that has eaten a solar panel
    with a.group('translate(%s %s) scale(%s)' % (f(x), f(y), f(s))):
        a.path('M%d 250Q%d 130 0 20' % (lean, lean * .2), None, W, 30); a.path('M%d 250Q%d 130 0 20' % (lean, lean * .2), None, K, 16)
        for m in (-1, 1): a.path('M%d 170Q%d 110 %d 116Q%d 168 %d 180Z' % (lean * .5, lean * .5 + m * 40, lean * .5 + m * 86, lean * .5 + m * 60, lean * .5), C, K, 8)
        with a.group('rotate(%s)' % f(tilt)):
            for r, n, w in ((104, 15, 12), (88, 15, 10)):
                for i in range(n): t = (i + (.5 if r < 100 else 0)) * 360 / n; a.path('M%s %sQ%s %s %s %sQ%s %s %s %sZ' % tuple(f(v) for q in (pol(0, 0, 46, t - w), pol(0, 0, r * .8, t - w), pol(0, 0, r, t), pol(0, 0, r * .8, t + w), pol(0, 0, 46, t + w)) for v in q), G, K, 6)
            a.rect(-50, -50, 100, 100, K, W, 9)
            for i in range(1, 4): a.line(-46, -50 + i * 25, 46, -50 + i * 25, W, 2.5); a.line(-50 + i * 25, -46, -50 + i * 25, 46, W, 2.5)
            if face:
                for m in (-1, 1): a.oval(m * 20, -12, 14, 17, W, K, 4); a.circle(m * 17, -8, 6.5, K)
                a.path('M-30 16Q0 30 30 16Q22 42 0 42Q-22 42 -30 16Z', W, K, 4); [a.line(x, 18, x, 40, K, 3) for x in (-14, 0, 14)]

def windfall():
    # a wind turbine that has gone feral and bites the storm it is fed
    a = Art(768, 512, 83); a.bg(C); cx, cy = 446, 196; a.bg(a.rad(cx, cy, 560, (0, kc(0)), (.45, kc(.1)), (1, kc(.85)))); a.rays(cx, cy, 680, 22, kc(.6), .4, 7, 150)
    # the storm: three fat curls of wind
    for x, y, q, m in ((96, 58, .8, 1), (604, 168, .62, 1), (30, 236, .62, 1)):
        with a.group('translate(%s %s) scale(%s)' % (f(x), f(y), f(q))):
            d = 'M-60 40L92 40Q150 40 150 -8Q150 -48 112 -48Q80 -48 80 -18Q80 2 100 2'; a.path(d, None, K, 30); a.path(d, None, W, 15)
    # hills, and the small turbines of the farm on them
    a.path('M-20 402Q120 330 262 384Q420 434 560 372Q680 330 790 372L790 540L-20 540Z', K, W, 8)
    for x, y, h, t in ((676, 352, 104, 20), (742, 356, 72, 55), (206, 372, 78, 40)):
        a.line(x, y, x, y - h, K, 15); a.line(x, y, x, y - h, W, 6)
        for i in range(3): p = pol(x, y - h, h * .52, t + i * 120); a.line(x, y - h, *p, K, 15); a.line(x, y - h, *p, W, 6)
    # the tower
    a.path('M%d %dL%d %dL%d 540L%d 540Z' % (cx - 20, cy, cx + 20, cy, cx + 46, cx - 46), K, W, 11)
    for i in range(9): y = 300 + i * 26; w = 24 + i * 2.5; a.line(cx - w, y, cx + w, y, W, 4)
    # three blades, one has lost a bite
    for i, t in enumerate((-170, -50, 66)):
        with a.group('translate(%s %s) rotate(%s)' % (f(cx), f(cy), f(t))):
            d = 'M40 -26Q120 -66 204 -46Q300 -24 356 6Q250 26 150 22Q80 20 40 26Z' if i != 1 else 'M40 -26Q120 -66 190 -50L204 -24L226 -40L238 -14L262 -32Q310 -18 356 6Q250 26 150 22Q80 20 40 26Z'
            a.path(d, W, K, 26); a.path(d, W, K, 9); a.path('M60 6Q190 18 330 6Q220 24 150 20Q90 18 60 20Z', K)
            for j in range(3): a.path('M%d %dL%d %dL%d %dL%d %dZ' % (250 + j * 34, -34 + j * 9, 266 + j * 34, -30 + j * 9, 262 + j * 32, 20 - j * 3, 246 + j * 32, 21 - j * 3), G if j % 2 == 0 else K)
    # its face
    a.circle(cx, cy, 92, G, K, 26); a.circle(cx, cy, 92, G, W, 12); a.circle(cx, cy, 86, G, K, 8); a.circle(cx, cy, 82, a.rad(cx - 20, cy - 30, 130, (0, kg(0)), (.6, kg(0)), (1, kg(.75))))
    for i in range(12): p = pol(cx, cy, 75, i * 30 + 15); a.circle(*p, 4.6, K)
    eye(a, cx - 33, cy - 22, 27, 17, 14, W, C, (4, 2)); eye(a, cx + 33, cy - 22, 27, 17, -14, W, C, (-4, 2))
    mouth = 'M%d %dQ%d %d %d %dQ%d %d %d %dZ' % (cx - 58, cy + 12, cx, cy + 30, cx + 58, cy + 12, cx, cy + 116, cx - 58, cy + 12); a.path(mouth, K, K, 8)
    with a.clip(mouth):
        for i in range(7): x = cx - 56 + i * 16; a.poly([(x, cy + 8), (x + 16, cy + 8), (x + 8, cy + 40 + 6 * (i % 2))], W, K, 3)
        for i in range(5): x = cx - 38 + i * 15; a.poly([(x, cy + 78), (x + 15, cy + 78), (x + 7.5, cy + 50)], W, K, 3)
    # the lap goes between the blades
    pts = [(790, 236), (700, 250), (628, 306), (560, 384), (430, 446), (250, 462), (40, 520), (-60, 620)]; a.road(pts, [8, 16, 26, 42, 66, 96, 150, 220], K, W, G, .05, .05, per=20)
    # the field
    sunpanel(a, 92, 356, .92, -12, -16); sunpanel(a, 690, 440, .74, 10, 20); sunpanel(a, 610, 482, .5, -6, 6, False)
    a.bolt(318, 24, 350, 104, 28, G, K, 8, 1, .5); a.bolt(716, 34, 678, 116, 28, G, K, 8, 1, .5)
    flyer(a, 270, 372, .98, -16, hot=G)
    return a

def ceasefire():
    # a tank that has been given flowers, and a dove that somebody has built out of what was lying about
    a = Art(768, 512, 97); a.bg(C); a.bg(a.rad(400, 300, 560, (0, kc(0)), (.42, kc(.1)), (1, kc(.85)))); a.rays(400, 330, 700, 24, kc(.6), .42, 5, 120)
    # bunting
    for (x0, y0, x1, y1, sag) in ((-20, 40, 300, 22, 50), (520, 18, 790, 60, 46)):
        P = lambda t: (x0 + (x1 - x0) * t, y0 + (y1 - y0) * t + sag * 4 * t * (1 - t)); a.path('M' + 'L'.join('%s %s' % (f(P(i / 12)[0]), f(P(i / 12)[1])) for i in range(13)), None, K, 7)
        for i in range(7): p, q = P((i + .2) / 7), P((i + .8) / 7); a.poly([p, q, ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2 + 42)], (G, W, K)[i % 3], K, 6)
    # the dove: plates, rivets, a plug in its beak
    with a.group('translate(292 122) rotate(-9) scale(.94)'):
        for m, d in ((-1, 'M-6 10Q-70 -96 -250 -112L-232 -78L-262 -70L-226 -40L-244 -22L-194 -8L-196 14L-134 20Q-70 40 -6 44Z'), (1, 'M20 8Q50 -92 176 -128L172 -92L206 -92L180 -56L208 -46L164 -20L176 0L118 14Q70 34 20 40Z')):
            a.path(d, W, K, 24); a.path(d, W, K, 9)
            for i in range(4): x = m * (62 + i * (44 if m < 0 else 30)); a.path('M%d %dQ%d %d %d %d' % (x, 26 - i * 8, x + m * 14, -14 - i * 12, x + m * 6, -44 - i * 16), None, K, 6)
            for i in range(5): a.circle(m * (44 + i * (40 if m < 0 else 26)), 14 - i * 12, 4.5, K)
        body = 'M-104 84L-150 62L-140 96L-168 108L-118 122Q-60 148 12 122Q74 98 84 44Q88 6 58 -6Q24 -18 4 14Q-40 44 -104 84Z'; a.path(body, W, K, 24); a.path(body, W, K, 9)
        a.path('M-58 74Q-10 112 60 84', None, K, 6); a.path('M-34 58Q0 74 30 58', None, K, 6)
        for q in ((-70, 98), (-40, 112), (-6, 112), (28, 102)): a.circle(*q, 4.5, K)
        a.path('M80 14L124 26L82 42Z', G, K, 8); eye(a, 50, 16, 17, 11, 12, W, G, (2, 1))
        a.path('M112 28Q150 34 156 72Q160 104 190 104', None, K, 13); a.path('M112 28Q150 34 156 72Q160 104 190 104', None, W, 5); a.rect(186, 90, 34, 28, G, K, 7, 5); a.rect(220, 99, 26, 10, W, K, 5)
    # the ground, and people on it, arms up
    a.path('M-20 420L790 404L790 540L-20 540Z', K, W, 8)
    for i, x in enumerate((22, 74, 128, 182, 676, 726, 762)):
        y = 432 - (i * 53 % 23)
        for m, ex, ey in ((-1, -27, -34 - i % 3 * 7), (1, 25, -40 + i % 2 * 12)):
            a.path('M%d %dL%d %d' % (x + m * 12, y + 26, x + ex, y + ey), None, W, 19); a.path('M%d %dL%d %d' % (x + m * 12, y + 26, x + ex, y + ey), None, K, 10); a.circle(x + ex, y + ey, 9, (G, W, C)[(i + m) % 3], K, 5)
        a.circle(x, y, 18, W, K, 7); [a.poly([(x - 10 + n * 7, y - 14), (x - 3 + n * 7, y - 14), (x - 8 + n * 8, y - 33)], (G, K)[i % 2], K, 3) for n in range(3)]
        for m in (-1, 1): a.circle(x + m * 6, y - 1, 2.8, K)
        a.path('M%d %dQ%d %d %d %dZ' % (x - 8, y + 5, x, y + 17, x + 8, y + 5), K)
    # the barrel, a daisy in it, and what it fires
    with a.group('translate(470 300) rotate(-31)'):
        a.rect(0, -25, 176, 50, K, W, 11, 6); a.rect(160, -34, 40, 68, K, W, 11, 8); [a.line(x, -20, x, 20, W, 5) for x in (52, 66, 80)]
        a.path('M200 4Q222 -8 238 0', None, W, 20); a.path('M200 4Q222 -8 238 0', None, K, 10)
        for i in range(9): p = pol(262, 0, 34, i * 40); a.circle(*p, 17, W, K, 7)
        a.circle(262, 0, 23, G, K, 7)
    for i in range(26):
        t = -31 + a.r.uniform(-30, 44); d = a.r.uniform(215, 330) + 70 * (i % 2 == 0) * (i > 13); x, y = pol(470, 300, d, t); c, s_ = math.cos(i * 1.7) * 9, math.sin(i * 1.7) * 9
        a.poly([(x - c, y - s_), (x + s_, y - c), (x + c, y + s_), (x - s_, y + c)], (G, W, K)[i % 3], K if i % 3 != 2 else W, 4)
    # the tank
    hull = 'M214 402L250 344L590 344L632 402L604 470L240 470Z'; a.path(hull, K, W, 14)
    turret = 'M292 346Q288 226 408 220Q528 226 528 346Z'; a.path(turret, G, K, 26); a.path(turret, G, W, 12); a.path(turret, G, K, 7); a.path(turret, a.rad(390, 270, 170, (0, kg(0)), (.55, kg(0)), (1, kg(.75))))
    a.path('M372 224Q374 196 408 194Q442 196 444 224Z', K, W, 8)
    for i in range(3): x = 390 + i * 18; a.poly([(x - 9, 200), (x + 9, 200), (x + (i - 1) * 8, 160 - 8 * (i == 1))], C if i % 2 else W, K, 5)
    eye(a, 366, 272, 34, 20, 12, W, C, (6, 2)); eye(a, 450, 272, 34, 20, -12, W, C, (-6, 2))
    grin = 'M322 304Q410 326 498 304Q488 348 474 350L346 350Q330 346 322 304Z'; a.path(grin, K, K, 7)
    with a.clip(grin):
        for i in range(9): x = 326 + i * 19; a.rect(x, 298 + 8 * math.sin(math.pi * (i + .5) / 9), 16, 24, W, K, 3, 3); a.rect(x, 334, 16, 26, W, K, 3, 3)
    # tracks with flower beds on them
    for i in range(8): x = 262 + i * 45; a.circle(x, 436, 21, W, K, 6); a.circle(x, 436, 8, K)
    a.path('M226 402Q220 474 258 474L590 474Q626 470 622 402', None, W, 8)
    for i in range(7):
        x = 252 + i * 57 + (i % 2) * 8; y = 384 - (i % 3) * 7
        for j in range(6): p = pol(x, y, 13, j * 60 + i * 11); a.circle(*p, 8.5, W if i % 2 else G, K, 4)
        a.circle(x, y, 7, C if i % 2 else W, K, 3)
    # the lap goes through the party
    pts = [(790, 150), (724, 238), (694, 330), (640, 424), (470, 486), (250, 520), (40, 600)]; a.road(pts, [8, 18, 32, 52, 80, 120, 200], K, W, G, .05, .05, per=20)
    flyer(a, 130, 338, 1.0, 14, hot=G)
    return a

def big_ideas():
    # a fist, and what it holds up: an idea with teeth, already lit
    a = Art(512, 512, 74); a.bg(K); a.rays(256, 208, 460, 22, C, .56, 5); a.circle(256, 204, 186, K); a.circle(256, 204, 178, a.rad(256, 204, 178, (0, kc(.0)), (.7, kc(.28)), (1, kc(.8))))
    # sparks where a hairdo should be
    for i, (t, l) in enumerate(((-151, 70), (-121, 84), (-90, 76), (-59, 84), (-29, 70))): p, q = pol(256, 184, 112, t), pol(256, 184, 124 + l, t); a.bolt(*p, *q, 58, G if i % 2 else W, K, 8, 1, .42)
    # the bulb
    bulb = 'M256 62Q372 62 382 178Q384 238 336 286Q318 306 316 336L196 336Q194 306 176 286Q128 238 130 178Q140 62 256 62Z'; a.path(bulb, K, W, 20); a.path(bulb, W); a.path(bulb, a.rad(236, 170, 190, (0, kg(0)), (.5, kg(.04)), (1, kg(.55))))
    for m in (-1, 1): a.path('M%d 178Q%d 122 %d 138Q%d 196 %d 206Q%d 208 %d 178Z' % (256 + m * 16, 256 + m * 48, 256 + m * 98, 256 + m * 92, 256 + m * 50, 256 + m * 20, 256 + m * 16), K); a.circle(256 + m * 54, 172, 15, C); a.circle(256 + m * 52, 172, 6, K); a.brush([(256 + m * 8, 150), (256 + m * 50, 112), (256 + m * 104, 112)], [5, 20, 3], K)
    grin = 'M166 228Q256 262 346 228Q330 316 256 318Q182 316 166 228Z'; a.path(grin, K, K, 8)
    with a.clip(grin):
        for i in range(8): x = 164 + i * 23; a.rect(x, 218 + 9 * math.sin(math.pi * (i + .5) / 8), 19, 42, W, K, 3, 5)
        for i in range(6): x = 188 + i * 23; a.rect(x, 290 - 2 * abs(i - 2.5), 19, 36, W, K, 3, 5)
        pts = [(170, 274), (206, 262), (230, 284), (256, 262), (282, 284), (306, 262), (342, 274)]; a.curve(pts, K, 11); a.curve(pts, G, 5)       # the wire glows between its teeth
    a.brush([(158, 214), (150, 172), (172, 120)], [3, 13, 3], W, K, 3)
    # the fist
    a.path('M166 520L176 420Q170 356 214 344L300 344Q344 356 338 420L350 520Z', K, W, 16); a.path('M176 520L186 424L328 424L340 520Z', W); a.path('M176 520L186 424L328 424L340 520Z', a.lin(170, 0, 344, 0, (0, k(0)), (.55, k(.05)), (1, k(.62))))
    for i in range(4): x = 172 + i * 41; a.rect(x, 330 + 4 * abs(i - 1.5), 45, 74, W, K, 8, 19); a.gouge(x + 12, 346, x + 32, 346, 5, K); a.gouge(x + 36, 356, x + 36, 392, 6, k(.55))
    a.path('M168 392Q196 372 250 392Q300 404 296 428Q286 446 240 440Q190 440 170 424Z', W, K, 9); a.path('M268 402Q292 408 288 424Q276 432 262 426Z', K)
    a.path('M168 462L346 462L350 500L164 500Z', K, W, 6)
    for i in range(6): x = 180 + i * 27; a.poly([(x, 494), (x + 22, 494), (x + 11, 456)], G if i % 2 else W, K, 4)
    return a

"""Die-cut stickers: the band's five (what a beaten rival leaves on your glider), 6 pedals, 6 loud rules, 6 jobs (256), two stars (128), the padlock photocopy stamp and the NEW sticker (256). RGBA."""
from scenes import *

PEDAL = {'fuzz': 0xFF632E, 'flanger': 0x2FD6FF, 'reverb': 0xA66BFF, 'delay': 0x37E08A, 'mute': 0x7C86A0, 'screamer': 0xD8FF3A}   # SkyjackPedals.cs; MUTE lifted so it reads on dark walls
RULES = {'katanas': 'noise', 'low_gravity': 'cyan', 'glass': 'pink', 'lights_out': 'gas', 'tank_night': 'orange', 'warp_night': 'nerve'}
WORK = {'win': 'gold', 'smash': 'noise', 'chase': 'cyan', 'escape': 'road', 'carry': 'gold', 'boss': 'pink'}
BAND = {'treble': 0xFF3D7F, 'bass': 0x4E6CFF, 'alto': 0x2EE59D, 'tenor': 0xFF8A1F, 'reed': 0xB44DFF}   # SkyjackRacers.cs Roster; BASS lifted so it reads on dark wings
EXTRA = {'star_empty': 128, 'star_filled': 128, 'padlock': 256, 'new': 256}
JOBS = [('icons', n) for n in [*PEDAL, *RULES, *WORK, *BAND, *EXTRA]]

def frame(a):
    """The usual window, or a wider one when the drawing, its paper margin and its shadow would not fit."""
    q = shoot(a.svg(1).replace('viewBox="0 0 256 256"', 'viewBox="-72 -72 400 400"'), 256, 256, True)[..., 3] > .3; ys, xs = np.nonzero(q); u = 400 / 256; x0, x1, y0, y1 = xs.min() * u - 72 - 10, (xs.max() + 1) * u - 72 + 14, ys.min() * u - 72 - 10, (ys.max() + 1) * u - 72 + 15
    if min(x0, y0) >= -11 and max(x1, y1) <= 267: return -11, -11, 278, 278
    side = max(278, x1 - x0, y1 - y0); return (x0 + x1 - side) / 2, (y0 + y1 - side) / 2, side, side

def make(group, name):
    fn = globals()['i_' + name]; size = EXTRA.get(name, 256); S = 3 if size == 256 else 6; a = Art(256, 256, seed_of(name) % 997); fn(a)
    ink = rgb(PEDAL[name]) if name in PEDAL else rgb(BAND[name]) if name in BAND else INK[RULES.get(name) or WORK.get(name) or ('pink' if name == 'new' else 'gold')]
    n = 256 * 3; rng = np.random.default_rng(seed_of(name)); im = shoot(a.svg(3).replace('viewBox="0 0 256 256"', 'viewBox="%s %s %s %s"' % frame(a)), n, n, True); al = im[..., 3]; pl = im[..., :3]
    if name == 'padlock':                                                                              # a worn stamp on a photocopied slip
        y = ndi.gaussian_filter(warp(pl[..., 0] * al, noise(rng, n, n, 30, 2) * 3, noise(rng, n, n, 30, 2) * 3), 1.2); t = smooth(.35, .6, y + noise(rng, n, n, 6, 2) * .1)
        t = t * (1 - smooth(.55, .85, noise(rng, n, n, 5, 2) + .35 * noise(rng, n, n, 90, 2))) * (.86 + .14 * noise(rng, n, n, 60, 2)); t = np.clip(t, 0, 1)[..., None]
        gy, gx = np.mgrid[0:n, 0:n] / n * 2 - 1; r = np.maximum(np.abs(gx), np.abs(gy)) + noise(rng, n, n, 34, 3) * .012 + noise(rng, n, n, 7, 2) * .005; slip = smooth(.975, .965, r)[..., None]      # torn slip, so the stamp reads on black posters too
        out = np.dstack([paper(rng, n, n, PAPER * 1.06, .6) * (1 - t) + np.array(TONER) * t, slip])
        return Image.fromarray((np.clip(out, 0, 1) * 255 + .5).astype(np.uint8), 'RGBA').resize((size, size), Image.LANCZOS)
    solid = al > .5; d = ndi.distance_transform_edt(~solid); cut = 13 + noise(rng, n, n, 60, 2) * 3.4                       # white margin, cut by hand
    pic, _ = press(pl * al[..., None], paper(rng, n, n, PAPER * 1.10, .5), [ink], rng, pitch=15, reg=3.5, wear=.55, wobble=.8, copier=False)
    m = smooth(1.2, -1.2, d - cut); lift = ndi.shift(ndi.gaussian_filter(m, 7), (9, 5), order=1, mode='constant') * .55; e = smooth(5, 0, cut - d) * m * .16
    pic = pic * (1 - e[..., None]); A = m + lift * (1 - m); rgb_ = (pic * m[..., None] + np.array([.05, .045, .05]) * (lift * (1 - m))[..., None]) / np.maximum(A, 1e-4)[..., None]
    q = np.dstack([rgb_, A]); pm = np.dstack([q[..., :3] * A[..., None], A]).astype(np.float32)                                   # resize premultiplied so edges stay clean
    ch = [np.asarray(Image.fromarray(pm[..., i], 'F').resize((size, size), Image.LANCZOS)) for i in range(4)]; al2 = np.clip(ch[3], 0, 1); rgb2 = np.dstack(ch[:3]) / np.maximum(al2, .02)[..., None]
    return Image.fromarray((np.clip(np.dstack([rgb2, al2]), 0, 1) * 255 + .5).astype(np.uint8), 'RGBA')

def zap(a, x, y, s=1, rot=0, fill=W, sw=9):
    with a.group('translate(%s %s) rotate(%s) scale(%s)' % (f(x), f(y), f(rot), f(s))): a.path('M22 -64L-34 10L-6 10L-22 64L34 -14L6 -14Z', fill, K, sw)
def moon(a, x, y, r, rot=-30, fill=C, sw=10, bite=.80, off=.52):
    ox, oy = pol(0, 0, r * off, rot); out = [pol(0, 0, r, t) for t in range(0, 360, 4)]; out = [p for p in out if math.hypot(p[0] - ox, p[1] - oy) > r * bite]; k0 = max(range(len(out)), key=lambda i: math.hypot(out[i][0] - out[i - 1][0], out[i][1] - out[i - 1][1])); out = out[k0:] + out[:k0]
    inn = [(ox + r * bite * math.cos(math.radians(t)), oy + r * bite * math.sin(math.radians(t))) for t in range(0, 360, 4)]; inn = [p for p in inn if math.hypot(*p) < r]; k1 = max(range(len(inn)), key=lambda i: math.hypot(inn[i][0] - inn[i - 1][0], inn[i][1] - inn[i - 1][1])); inn = inn[k1:] + inn[:k1]
    if math.hypot(out[-1][0] - inn[0][0], out[-1][1] - inn[0][1]) > math.hypot(out[-1][0] - inn[-1][0], out[-1][1] - inn[-1][1]): inn = inn[::-1]
    a.poly([(x + p, y + q) for p, q in out + inn], fill, K, sw)

# ---------------------------------------------------------------- pedals: one box, six personalities
def box(a, w=66, top=34, bot=224, jacks=True, fill=C):
    if jacks:
        for m in (-1, 1): a.rect(128 + m * (w + 9) - 9, 96, 18, 20, W, K, 6); a.brush([(128 + m * (w + 20), 106), (128 + m * (w + 36), 118), (128 + m * (w + 30), 150)], [11, 11, 11], K, caps=True)
    a.rect(128 - w, top, w * 2, bot - top, fill, K, 11, 13); a.path('M%d %dL%d %dL%d %dL%d %dZ' % (128 + w - 16, top + 12, 128 + w - 7, top + 12, 128 + w - 7, bot - 10, 128 + w - 16, bot - 10), kc(.55))
def knobs(a, y=56, n=3, gap=40):
    for i in range(n): x = 128 + (i - (n - 1) / 2) * gap; a.circle(x, y, 14, K); q = pol(x, y, 11, -130 + i * 50); a.line(x, y, *q, W, 5)
def switch(a, y=200): a.circle(128, y, 17, W, K, 7); a.circle(128, y, 7, K)

def i_fuzz(a):
    a.burst(128, 132, 74, 106, 34, C, K, 10, .10); a.burst(128, 132, 70, 92, 38, C, None, 0, .12)
    for i in range(30): t = i * 12; a.gouge(*pol(128, 132, 58, t), *pol(128, 132, 84, t + 9), 6, K)
    a.circle(128, 132, 58, C); knobs(a, 84, 3, 34)
    for m in (-1, 1): a.path('M%d 112Q%d 98 %d 104Q%d 140 %d 140Q%d 136 %d 112Z' % (128 + m * 8, 128 + m * 26, 128 + m * 46, 128 + m * 44, 128 + m * 26, 128 + m * 10, 128 + m * 8), W, K, 7); a.circle(128 + m * 22, 124, 7, K); a.line(128 + m * 4, 112, 128 + m * 46, 98, K, 9)
    a.path('M92 154Q128 172 164 154Q156 190 128 190Q100 190 92 154Z', K); [a.poly([(100 + i * 14, 159 + 4 * math.sin(i)), (112 + i * 14, 161 + 4 * math.sin(i)), (106 + i * 14, 174)], W) for i in range(4)]
def i_flanger(a):
    for m in (-1, 1): a.path('M%d 86L%d 158L%d 182L%d 160Z' % (128 + m * 44, 128 + m * 112, 128 + m * 112, 128 + m * 44), W, K, 9); a.path('M%d 150L%d 166L%d 178L%d 160Z' % (128 + m * 60, 128 + m * 106, 128 + m * 106, 128 + m * 50), C)
    a.path('M84 186L172 186Q180 214 156 206Q148 246 128 250Q108 246 100 206Q76 214 84 186Z', W, K, 9); a.path('M108 190L148 190Q146 220 128 232Q110 220 108 190Z', C)
    a.path('M78 192L78 74Q84 30 128 10Q172 30 178 74L178 192Z', C, K, 11); a.path('M160 60Q168 66 168 84L168 186L157 186L157 60Z', kc(.55)); a.path('M88 64Q96 36 128 20Q160 36 168 64Z', K); a.gouge(104, 56, 122, 32, 7, W); knobs(a, 88, 2, 40); zap(a, 124, 146, .62, 0, W, 9)
def i_reverb(a):
    for r, col in ((112, C), (92, W), (72, C)): a.circle(128, 128, r, col, K, 9)
    for i in range(12): t = i * 30 + 15; a.gouge(*pol(128, 128, 78, t), *pol(128, 128, 106, t), 7, K)
    a.rect(82, 52, 92, 156, C, K, 11, 11); a.rect(158, 62, 9, 136, kc(.55)); knobs(a, 74, 2, 38); [a.circle(128, 128, r, None, K, 7) for r in (34, 21)]; a.circle(128, 128, 9, K); a.circle(128, 186, 13, W, K, 6)
def i_delay(a):
    for i, t in ((3, .75), (2, .5), (1, .25)):
        with a.group('translate(%d %d) scale(.86)' % (-14 + i * 24, 36 - i * 13)): a.rect(38, 34, 124, 186, c(1 - t * .8), K, 9, 13)
    with a.group('translate(-14 36) scale(.86)'):
        a.rect(38, 34, 124, 186, C, K, 13, 13); a.rect(144, 46, 10, 162, kc(.55))
        for i in range(2): a.circle(76 + i * 44, 62, 14, K); a.line(76 + i * 44, 62, *pol(76 + i * 44, 62, 11, -120 + i * 60), W, 5)
        for q, s in ((0, 1.0), (1, .72), (2, .5)): a.path('M-18 -30L18 0L-18 30L-18 14L-2 0L-18 -14Z', K, K, 5, 'transform="translate(%s 128) scale(%s)"' % (f(70 + q * 32 - q * q * 3), f(s)))
        a.circle(100, 186, 17, W, K, 8); a.circle(100, 186, 6, K)
def i_mute(a):
    box(a, 68, 24, 232); knobs(a, 50)
    a.path('M66 130Q94 106 128 116Q162 106 190 130Q166 170 128 170Q90 170 66 130Z', W, K, 9); a.path('M72 132Q128 146 184 132', None, K, 9)
    for i in range(6): x = 82 + i * 18; a.line(x, 122, x + 3, 152, K, 7)
    for r in (38, -38): a.rect(40, 118, 176, 25, K, W, 6, 0, r)
    a.gouge(70, 92, 96, 112, 5, W); a.gouge(160, 158, 186, 180, 5, W); switch(a, 203)
def i_screamer(a):
    for t in (-150, -120, -90, -60, -30, 180, 0, 150, 30): a.gouge(*pol(128, 128, 86, t), *pol(128, 128, 122, t), 13, K)
    box(a, 64, 30, 228, False); knobs(a, 52, 3, 36)
    for m in (-1, 1): a.path('M%d 84L%d 74L%d 96L%d 94Z' % (128 + m * 10, 128 + m * 46, 128 + m * 40, 128 + m * 12), K)
    a.path('M128 98Q176 96 176 150Q176 214 128 214Q80 214 80 150Q80 96 128 98Z', K, K, 6); a.path('M92 124Q128 104 164 124L158 140Q128 128 98 140Z', W); [a.line(110 + i * 18, 116, 110 + i * 18, 136, K, 5) for i in range(3)]
    a.path('M96 190Q128 164 160 190Q148 210 128 210Q108 210 96 190Z', C); a.path('M124 150Q134 150 134 166Q132 176 128 176Q122 174 122 162Z', W)

# ---------------------------------------------------------------- loud rules
def katana(a, x, y, rot, m=1):
    with a.group('translate(%s %s) rotate(%s) scale(%s 1)' % (f(x), f(y), f(rot), m)):
        a.path('M-9 34Q-12 -50 10 -128Q18 -110 15 -90Q4 -30 9 34Z', W, K, 9); a.path('M2 30Q-1 -40 12 -104Q4 -40 8 30Z', k(.5)); a.rect(-24, 30, 48, 13, C, K, 7, 4); a.rect(-9, 44, 18, 62, K, K, 6, 5)
        for i in range(4): a.path('M-6 %dL0 %dL6 %dL0 %dZ' % (56 + i * 13, 50 + i * 13, 56 + i * 13, 62 + i * 13), W)
def i_katanas(a): a.circle(128, 128, 84, C, K, 9); katana(a, 122, 136, 42); katana(a, 134, 136, -42, -1); a.burst(128, 120, 10, 30, 8, W, K, 6)
def i_low_gravity(a):
    a.oval(128, 62, 52, 56, C, K, 10); a.poly([(116, 122), (140, 122), (128, 106)], C, K, 8); a.brush([(96, 60), (102, 36), (122, 24)], [0, 12, 0], W); a.path('M162 30Q176 70 146 104Q166 76 162 30Z', kc(.6)); a.curve([(128, 122), (134, 138), (124, 152), (128, 166)], K, 7)
    with a.group('rotate(-9 128 200)'): a.path('M42 164L206 164L214 178Q178 184 164 202L170 226L188 236L68 236L86 226L92 202Q66 196 42 164Z', K, W, 7); a.path('M42 164L206 164L214 178Q178 184 164 202L170 226L188 236L68 236L86 226L92 202Q66 196 42 164Z', K); a.gouge(56, 172, 196, 172, 7, W); a.gouge(104, 204, 102, 224, 7, W)
def i_glass(a):
    h = 'M128 224C70 178 24 140 28 88C30 44 90 26 128 74C166 26 226 44 228 88C232 140 186 178 128 224Z'; a.path(h, C, K, 12)
    with a.clip(h): a.poly([(20, 60), (110, 20), (60, 180), (30, 170)], W); a.poly([(150, 30), (186, 30), (120, 220), (96, 210)], W); a.brush([(222, 80), (210, 140), (140, 210)], [16, 26, 18], kc(.5))
    for t in (12, 62, 104, 150, 196, 238, 286, 330): q = pol(140, 118, 96 if t % 4 else 78, t); a.bolt(140, 118, *q, 11, K, kinks=2, amp=.3)
    a.circle(140, 118, 20, K); a.circle(140, 118, 10, W); a.path(h, None, K, 11)
    for x, y, s in ((44, 200, 17), (212, 196, 20), (74, 226, 12)): a.shard(x, y, s, W, K, 7)
def i_lights_out(a):
    a.path('M128 18C180 18 212 56 208 102C204 138 170 152 166 184L90 184C86 152 52 138 48 102C44 56 76 18 128 18Z', K, K, 10); a.path('M100 188L156 188L152 236L136 244L120 244L104 236Z', W, K, 9); [a.line(100, 202 + i * 14, 156, 198 + i * 14, K, 7) for i in range(3)]
    for m in (-1, 1): a.path('M%d 90L%d 74Q%d 116 %d 116Q%d 114 %d 90Z' % (128 + m * 14, 128 + m * 60, 128 + m * 54, 128 + m * 34, 128 + m * 16, 128 + m * 14), C); a.oval(128 + m * 34, 96, 5, 13, K)
    a.brush([(70, 74), (84, 46), (112, 32)], [0, 13, 0], W); a.path('M100 142L108 134L116 144L124 134L132 144L140 134L148 144L156 136', None, C, 7)
def i_tank_night(a):
    moon(a, 188, 62, 48, -30, C, 9); a.rect(20, 176, 216, 58, K, K, 8, 28); [a.circle(52 + i * 38, 206, 16, W) for i in range(5)]; [a.circle(52 + i * 38, 206, 7, K) for i in range(5)]
    a.path('M24 174L44 138L216 138L234 174Z', C, K, 10); a.path('M84 138L96 96L172 96L188 138Z', C, K, 10); a.path('M96 106L16 76L22 58L106 92Z', K, K, 7); a.path('M20 52L4 88L24 94L38 60Z', W, K, 8); a.gouge(60, 156, 190, 156, 8, K); a.rect(116, 82, 40, 14, K); a.path('M156 100L170 100L182 134L164 134Z', kc(.55))
def i_warp_night(a):
    for i in range(16): t = i * 22.5 + 6; a.gouge(*pol(128, 128, 62, t), *pol(128, 128, 118 - 14 * (i % 2), t), 17 - 5 * (i % 2), K if i % 2 else C, 0)
    a.circle(128, 128, 84, W, K, 9); moon(a, 122, 132, 84, -32, C, 11, .74, .5); a.brush([pol(122, 132, 68, t) for t in (110, 140, 170, 200, 230)], [0, 10, 14, 10, 0], kc(.55)); zap(a, 164, 98, 1.12, 8, W, 9)

# ---------------------------------------------------------------- jobs
def i_win(a):
    a.poly([pol(128, 122, 114 if i % 2 == 0 else 58, i * 36 - 90) for i in range(10)], C, K, 11); a.path('M98 250L102 160L158 160L162 250Z', K, W, 6); a.rect(94, 176, 68, 18, W, K, 6); [a.poly([(100 + i * 16, 192), (112 + i * 16, 192), (106 + i * 16, 178)], K) for i in range(4)]
    a.path('M82 96Q80 84 94 84L164 84Q178 84 178 98L174 146Q170 166 150 166L104 166Q84 162 82 146Z', K, W, 7); [a.rect(82 + i * 24, 76, 23, 50, K, W, 6, 10) for i in range(4)]; a.path('M82 122Q120 116 138 128Q140 146 122 148L88 146Z', K, W, 6)
def i_smash(a):
    a.burst(150, 172, 54, 92, 13, C, K, 9, .2); a.amp(116, 134, 102, 96, K, W, k(.5), (2, 1), True); a.bolt(150, 128, 190, 236, 24, W, None, 0, 2, .4)
    with a.group('translate(104 104) rotate(-38)'): a.rect(-10, -8, 20, 150, W, K, 8, 4); a.path('M-62 -44L62 -44L66 -34L66 10L62 18L-62 18L-66 10L-66 -34Z', K, W, 7); a.rect(-56, -34, 16, 42, C); a.rect(40, -34, 16, 42, C); a.gouge(-30, -30, 30, -30, 7, W)
    for x, y, s in ((36, 176, 14), (62, 214, 12), (228, 112, 13)): a.shard(x, y, s, W, K, 7)
def i_chase(a):
    a.circle(150, 110, 82, C, K, 9); a.circle(150, 110, 58, None, K, 8); [a.line(*pol(150, 110, 66, t), *pol(150, 110, 98, t), K, 10) for t in (0, 90, 180, 270)]
    for y, L in ((92, 52), (130, 40), (168, 62)): a.gouge(6, y, L + 20, y, 12, K)
    a.pilot(dict(head=(164, 72), neck=(148, 98), hip=(118, 150), arms=[((178, 118), (200, 92)), ((108, 100), (80, 118))], legs=[((160, 168), (166, 212)), ((84, 176), (44, 172))], look=10), .84, keyline=11, hair=W); a.circle(66, 98, 31, W, K, 9); a.path('M60 70L78 70L74 58L62 56Z', W, K, 7); zap(a, 66, 99, .32, 0, K, 2)
def i_escape(a):
    a.path('M14 232L14 120Q40 26 130 30Q196 34 200 84Q176 62 146 76Q112 96 130 150Q148 200 240 196L240 232Z', C, K, 11)
    for q in range(3): a.brush([(36 + q * 26, 226), (40 + q * 20, 130), (80 + q * 16, 76 + q * 10), (140, 52 + q * 9)], [12, 10, 8, 0], K if q % 2 else W)
    for x, y, r in ((198, 82, 15), (180, 68, 14), (206, 60, 13), (160, 70, 11)): a.circle(x, y, r, W, K, 7)
    flyer(a, 180, 142, .62, 14, hot=C)
def i_carry(a):
    a.path('M94 250L104 170L152 170L162 250Z', K, W, 6); a.rect(96, 186, 64, 16, C, K, 6)
    with a.group('rotate(-8 128 84)'):
        a.rect(20, 26, 216, 130, C, K, 12, 9); a.rect(38, 40, 180, 66, W, K, 7, 4); a.rect(66, 56, 124, 36, K, r=18); [reel(a, 128 + m * 38, 74, 14, 10, W) for m in (-1, 1)]; a.path('M74 154L88 122L168 122L182 154Z', K)
    a.path('M92 168Q90 146 104 146L156 142Q168 146 166 168L160 184L100 184Z', K, W, 6); [a.rect(84 + i * 22, 118 - i * 3, 21, 48, K, W, 6, 10) for i in range(4)]
def i_boss(a):
    for i in range(7): t = -156 + i * 22; a.poly([pol(128, 116, 66, t - 9), pol(128, 116, 66, t + 9), pol(128, 116, 122 - abs(i - 3) * 5, t)], C, K, 9)
    a.skull(128, 144, .84, 0, W, K, jaw=6, line=9); [a.circle(128 + m * 36, 132, 9, C) for m in (-1, 1)]; a.path('M54 104Q128 62 202 104L198 122Q128 84 58 122Z', K, W, 5); [a.circle(74 + i * 27, 104 - 12 * math.sin(math.pi * (i + .3) / 4.6), 6, W) for i in range(5)]

# ---------------------------------------------------------------- the band: a beaten rival's sticker
def i_treble(a):                                                                                          # the ace: a skull in a heart, crowned, with harp-string wings
    for m in (-1, 1):
        for i in range(4): a.brush([(128 + m * 40, 150 - i * 6), (128 + m * (88 - i * 3), 138 - i * 26), (128 + m * (118 - i * 13), 112 - i * 27)], [26, 22, 3], C if i % 2 == 0 else W, K, 7)
    a.heart(128, 176, 1.62, C, K, 7); a.path('M58 128Q60 88 92 84', None, W, 8); a.skull(128, 134, .52, 0, W, K, line=11, teeth=5)
    a.poly([(84, 78), (76, 22), (104, 48), (128, 10), (152, 48), (180, 22), (172, 78)], W, K, 10); a.poly([(88, 66), (168, 66), (166, 76), (90, 76)], K); [a.circle(x, y, 8, C, K, 5) for x, y in ((76, 22), (128, 12), (180, 22))]
def i_bass(a):                                                                                            # the bruiser: a bull skull with a ring in its nose
    for m in (-1, 1): a.brush([(128 + m * 46, 92), (128 + m * 96, 92), (128 + m * 116, 52), (128 + m * 98, 14)], [38, 36, 24, 3], W, K, 10); [a.gouge(128 + m * (72 + i * 14), 82 - i * 4, 128 + m * (76 + i * 14), 104 - i * 7, 6, K) for i in range(3)]
    a.blob([(128, 62), (174, 70), (190, 104), (172, 140), (160, 186), (152, 222), (128, 232), (104, 222), (96, 186), (84, 140), (66, 104), (82, 70)], C, K, 11); a.brush([(180, 92), (164, 140), (152, 190), (142, 222)], [6, 20, 18, 6], kc(.5))
    for m in (-1, 1): a.path('M%d 116L%d 104L%d 132L%d 142Z' % (128 + m * 18, 128 + m * 56, 128 + m * 50, 128 + m * 26), K); a.circle(128 + m * 38, 124, 7, W); a.oval(128 + m * 13, 200, 7, 11, K, rot=m * 16); a.gouge(128 + m * 50, 86, 128 + m * 14, 100, 9, K)
    a.path('M112 76L128 100L144 76L134 78L128 66L122 78Z', K); a.circle(128, 226, 18, None, K, 17); a.circle(128, 226, 18, None, W, 8)
def i_alto(a):                                                                                            # the trickster: a jester who is not on your side
    for pts, col in (([(102, 88), (62, 34), (22, 60), (14, 104)], C), ([(154, 88), (194, 34), (234, 60), (242, 104)], W), ([(128, 86), (124, 46), (140, 22), (168, 14)], K)): a.brush(pts, [56, 50, 28, 8], col, K if col != K else W, 9 if col != K else 5)
    for x, y in ((14, 110), (242, 110), (172, 14)): a.circle(x, y, 13, C, K, 7); a.line(x - 7, y + 3, x + 7, y + 3, K, 4)
    a.blob([(128, 78), (178, 92), (194, 136), (178, 188), (128, 236), (78, 188), (62, 136), (78, 92)], W, K, 11); a.raw('<g clip-path="none">'); a.path('M128 80Q176 88 190 136Q180 190 128 232Z', C); a.raw('</g>')
    for m in (-1, 1): a.path('M%d 138Q%d 106 %d 122Q%d 150 %d 146Z' % (128 + m * 14, 128 + m * 36, 128 + m * 60, 128 + m * 42, 128 + m * 14), K); a.poly([(128 + m * 38, 98), (128 + m * 44, 112), (128 + m * 38, 124), (128 + m * 32, 112)], K); a.circle(128 + m * 36, 134, 5, W)
    a.path('M74 168Q128 196 182 168Q168 222 128 222Q88 222 74 168Z', K); [a.poly([(86 + i * 17, 176 + 7 * math.sin(math.pi * (i + .5) / 5)), (101 + i * 17, 177 + 7 * math.sin(math.pi * (i + 1) / 5)), (94 + i * 17, 194 + 7 * math.sin(math.pi * (i + .5) / 5))], W) for i in range(5)]
def i_tenor(a):                                                                                           # the grudge: a bomb that remembers your face
    a.curve([(166, 60), (184, 30), (212, 36), (226, 18)], K, 17); a.curve([(166, 60), (184, 30), (212, 36), (226, 18)], W, 7); a.burst(228, 22, 11, 28, 9, C, K, 6, .1)
    a.rect(136, 48, 50, 34, W, K, 10, 6, 32); a.circle(118, 148, 92, K); a.circle(118, 148, 84, C); a.path('M194 112Q212 190 142 226Q196 176 178 104Z', kc(.45)); a.path('M52 118Q64 82 98 74', None, W, 11)
    for m in (-1, 1): a.path('M%d 126L%d 96L%d 150Q%d 168 %d 152Z' % (118 + m * 10, 118 + m * 62, 118 + m * 58, 118 + m * 32, 118 + m * 12), W, K, 8); a.circle(118 + m * 32, 140, 8, K); a.brush([(118 + m * 4, 124), (118 + m * 36, 104), (118 + m * 70, 84)], [18, 18, 8], K)
    a.path('M62 182Q118 162 174 182L168 210Q118 192 68 210Z', K); [a.rect(70 + i * 17, 181 - 7 * math.sin(math.pi * (i + .5) / 6), 13, 17, W, r=2) for i in range(6)]
def i_reed(a):                                                                                            # the drafter: a viper that lies in your slipstream
    body = [(38, 226), (96, 236), (176, 226), (206, 188), (160, 158), (88, 156), (52, 120), (84, 82), (132, 78)]; w = [6, 26, 40, 44, 46, 46, 46, 44, 46]
    a.brush(body, [q + 18 for q in w], K, caps=True); a.brush(body, w, C, caps=True); a.brush(body, [q * .34 for q in w], W, caps=True); [a.gouge(x - 9, y - 15, x + 9, y + 15, 7, K) for x, y in ((120, 232), (160, 226), (196, 204), (184, 172), (144, 158), (106, 158), (66, 136), (62, 100))]
    a.path('M206 84L242 88M242 88L252 78M242 88L250 100', None, K, 7)
    a.blob([(108, 60), (140, 24), (186, 26), (222, 52), (226, 76), (196, 82), (150, 84), (118, 92)], C, K, 11); a.path('M150 90L212 90L206 108Q176 122 142 114Z', C, K, 9); a.path('M146 80L222 78L214 92L148 96Z', K); [a.poly([(x, 80), (x + 15, 79), (x + 9, 108)], W, K, 3) for x in (190, 160)]
    a.path('M150 58Q166 38 190 52Q172 66 150 58Z', W, K, 6); a.brush([(172, 44), (170, 54), (172, 62)], [2, 7, 2], K); a.gouge(140, 44, 196, 40, 11, K, .1); a.circle(212, 60, 4, K)

# ---------------------------------------------------------------- odds and ends
STAR = [(128, 16), (160, 88), (240, 98), (180, 152), (196, 232), (126, 192), (58, 230), (76, 150), (16, 96), (98, 88)]
def i_star_filled(a): a.poly(STAR, C, K, 17); a.poly([(160, 88), (240, 98), (180, 152), (196, 232), (126, 192), (150, 140)], kc(.4)); a.poly(STAR, None, K, 17); a.gouge(108, 92, 126, 48, 13, W)
def i_star_empty(a): a.poly(STAR, k(.16), K, 13); a.poly([(128 + (x - 128) * .68, 134 + (y - 134) * .68) for x, y in STAR], None, K, 6, extra='stroke-dasharray="13 13"')
def i_padlock(a):
    a.rect(14, 14, 228, 228, None, K, 11, 10); a.rect(28, 28, 200, 200, None, K, 4, 5); a.path('M88 118L88 88Q88 48 128 48Q168 48 168 88L168 118', None, K, 23); a.rect(66, 114, 124, 96, K, r=10); a.circle(128, 152, 15, W); a.path('M120 156L136 156L142 190L114 190Z', W); a.gouge(78, 124, 176, 124, 5, W)
def i_new(a):
    a.burst(128, 128, 92, 118, 17, C, K, 9, .05, 5)
    with a.group('translate(128 130) rotate(-11)'):                                                       # cut with scissors, not set in type
        def L(pts, x, r, bgc): 
            with a.group('translate(%d 0) rotate(%d)' % (x, r)): a.poly([(-29, -40), (30, -43), (29, 41), (-31, 39)], bgc, K, 6); a.poly(pts, W if bgc == K else K)
        L([(-20, 28), (-21, -29), (-8, -30), (9, 4), (8, -30), (21, -31), (21, 28), (9, 29), (-9, -7), (-8, 28)], -58, -4, W); L([(-18, -30), (19, -31), (19, -18), (-5, -17), (-5, -7), (13, -8), (13, 4), (-5, 5), (-5, 15), (20, 14), (20, 28), (-18, 28)], 2, 5, K); L([(-24, -30), (-12, -31), (-8, 6), (-4, -18), (5, -18), (9, 6), (13, -31), (25, -30), (16, 28), (4, 28), (0, 2), (-4, 28), (-16, 28)], 62, -3, W)

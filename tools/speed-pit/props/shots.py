"""Everything that flies: python props/shots.py <id> [--draft] [--look] [--install]. Names as in PitShotKind. Origin in the middle, flies toward +Z.
Tumbling shots turn round their own X; record, slice and wok turn round Z (the way they fly), so their flat side looks at whoever they are meant for."""
import sys
from _prop import *                                                                                                               # noqa: F401,F403
import numpy as np
IT = {}; Z = dict(axis=(0, 0, 1)); to = lambda m: m.at(deg=(0, 90, 0)); rng = np.random.default_rng                               # noqa: E731


def shot(fn): IT[fn.__name__.strip('_')] = fn; return fn


def S(id, size, floor, light=(-.35, .70, .62), pen=.012, **kw):
    f = Prop(id, id.upper(), kind='shot', floor=floor, size=size, height=size, light=light, pen=size * pen, pitch=4.5, **kw); f.bone('root', None, (0, 0, 0)); f.still(); return f


def face(cv, eye='#fff04a', mouth='#5a0628', tooth='#fffbe8', y=0, k=1., brow=INK, grin=0, line=3., n=5, tongue=None, low=True):
    """Two angry eyes and a mouth full of teeth, bold enough for ten meters. grin > 0 lifts the corners."""
    with cv.at((0, y), k):
        for s in (-1, 1):
            cv.shape([(s * 5, 3), (s * 9, 19), (s * 25, 25), (s * 37, 14), (s * 27, 2), (s * 14, -1)], eye, line); cv.put(cv.mask(ellipse((s * 18, 10), 5.6, 6.4)), INK); cv.brush([(s * 1, 8), (s * 18, 24), (s * 43, 32)], 7.5, brow, taper=(.15, .3))
        P = [(-36, -10 + grin, 1), (-16, -13 - grin * .2), (0, -14 - grin * .4), (16, -13 - grin * .2), (36, -10 + grin, 1), (27, -31), (0, -41), (-27, -31)]; cv.shape(P, mouth, line)
        with cv.inside(cv.mask(path(P, True))):
            if tongue: cv.put(cv.mask(ellipse((4, -40), 15, 9)), tongue)
            for i in range(n):
                x = -30 + 60 * (i + .5) / n; w = 60 / n * .52; g = grin * (abs(x) / 36) ** 2; cv.shape([(x - w, -9 + g, 1), (x + w, -9 + g, 1), (x + 1, -25 + g - 3 * (i % 2), 1)], tooth, line * .45, smooth=False)
                if low and 0 < i: x -= 30 / n; cv.shape([(x - w, -44, 1), (x, -30, 1), (x + w, -44, 1)], tooth, line * .45, smooth=False)
        cv.brush([P[0], P[1], P[2], P[3], P[4]], line * .9)


def two(t, z, size, draw, on, depth=.03, back=None):
    t.decal((0, 0, z), (0, 0, 1), size, draw, on=on, depth=depth); t.decal((0, 0, -z), (0, 0, -1), size, back or draw, on=on, depth=depth)


def lumps(m, k, freq, seed=1): c = m.V.mean(0); return m.warp(lambda P: c + (P - c) * (1 + k * (foekit_paint.noise(P, freq, 2, seed) - .5))[:, None])


# ================================================================================================ everywhere
@shot
def shirt():
    f = S('shirt', .30, 0, extra=dict(spin='x')); f.add('roll', turned([(0, -.125), (.050, -.132), (.070, -.122), (.076, -.060), (.070, 0), (.076, .060), (.070, .122), (.050, .132), (0, .125)], 14, axis=(1, 0, 0)), 'cloth', 'root', wobble=.3)
    f.add('band', ring((0, 0, 0), .0735, .0085, 14, 5, deg=(0, 0, 90)), 'band', 'root', contact=.4); f.add('sleeve', [plate([(-.040, .010), (.040, .010), (.056, -.085), (.004, -.112), (-.050, -.070)], .020, .006).at((s * .070, .036, -.050), (62, s * 14, 0)) for s in (-1, 1)], 'cloth', 'root', wobble=.6)
    f.coat('cloth', '#ff4fb0', shade='#8f1a8c', hi='#ffd0ea', shine=0); f.coat('band', '#ffe04a', shade='#e0701c', shine=.2)

    @f.under
    def stripes(t): t.fill(t.at('cloth') * t.bands(np.abs(t.P[:, 0]) + .02, .048, .28, .05), '#5af0ff')

    @f.over
    def ink(t):
        for s in (-1, 1): q = np.linspace(0, 11, 26); t.stroke([(s * .131, np.cos(a) * .0058 * a, np.sin(a) * .0058 * a) for a in q], .0034, on='roll', depth=.02)
        t.decal((0, .010, .075), (0, .1, 1), .125, lambda cv: face(cv, eye='#ffffff', k=1., line=4), on=('roll', 'band')[0], depth=.05)
    return f


@shot
def record():
    f = S('record', .34, 0, two=2, extra=dict(spin='z')); saw = lambda a, y: 1 + .13 * (np.mod(a * 12 / TAU + .001, 1.)) * (1. if abs(y) < .0065 else 0)                         # noqa: E731
    f.add('disc', turned([(0, -.012), (.052, -.012), (.056, -.008), (.140, -.007), (.156, 0), (.140, .007), (.056, .008), (.052, .012), (0, .012)], 36, zones=['label'] * 2 + ['vinyl'] * 4 + ['label'] * 2, shape=saw, **Z), 'vinyl', 'root'); f.coat('vinyl', '#5a34c0', shade='#26107a', hi='#c8a8ff', shine=.15); f.coat('label', '#ff8a1f', shade='#d83a1c', hi='#ffe08a', shine=.05)

    @f.under
    def rings(t):
        r = np.hypot(t.P[:, 0], t.P[:, 1]); a = np.arctan2(t.P[:, 0], t.P[:, 1]); v = t.at('vinyl'); sh = np.abs(np.mod(a - .8 + np.pi / 2, np.pi) - np.pi / 2); t.fill(v * (sh < .30), '#8a62f0'); t.fill(v * (sh < .11), '#dcc8ff')
        for q in (.074, .092, .110, .126): t.fill(v * t.line(r - q, .0017), '#26107a')
        t.fill(v * (r > .137), '#dff0ff')

    @f.over
    def ink(t): two(t, .012, .112, lambda cv: face(cv, line=4, n=4, low=False), 'disc', .02)
    return f


# ================================================================================================ floor 1
@shot
def cap():
    f = S('cap', .21, 1, two=2); f.add('tin', turned([(0, -.026), (.074, -.026), (.092, -.036), (.103, -.030), (.094, .004), (.080, .022), (.052, .032), (0, .034)], 24, zones=['cork'] + ['tin'] * 6, shape=lambda a, y: 1 + .065 * np.cos(a * 12) * float(ss(.006, -.020, y)), **Z), 'tin', 'root')
    f.coat('tin', '#ff4a24', shade='#9c1038', hi='#ffc890', shine=.3); f.coat('cork', '#7a3cf0', shade='#36128c', shine=.05)

    @f.under
    def rim(t): r = np.hypot(t.P[:, 0], t.P[:, 1]); t.fill(t.at('tin') * (r > .081), '#ffc81f')

    @f.over
    def ink(t): t.decal((0, 0, .034), (0, 0, 1), .150, face, on='tin', depth=.03); t.decal((0, 0, -.026), (0, 0, -1), .130, lambda cv: face(cv, eye='#8dff2a', line=3.5), on='tin', depth=.012)
    return f


@shot
def tack():
    f = S('tack', .18, 1); f.add('tack', turned([(0, -.066), (.040, -.062), (.062, -.048), (.064, -.036), (.040, -.022), (.022, -.014), (.020, .006), (.034, .012), (.032, .022), (.010, .026), (.0075, .070), (0, .104)], 14, zones=['plastic'] * 8 + ['steel'] * 3, **Z), 'plastic', 'root')
    f.coat('plastic', '#ff3f9c', shade='#9c0f6a', hi='#ffd0e8', shine=.5); f.coat('steel', '#e4f0ff', shade='#5a6ac0', shine=.7)

    @f.over
    def ink(t): t.decal((0, 0, -.066), (0, 0, -1), .110, face, on='tack', depth=.03); [t.decal((s * .040, .026, -.030), (s * .55, .35, 1), .036, lambda cv, s=s: (cv.shape([(-40, -14), (-20, 24), (24, 30), (42, 6), (10, -26)], '#fff04a', 7), cv.put(cv.mask(ellipse((2, 2), 13))), cv.brush([(-s * 46, 4), (0, 34), (s * 46, 44)], 15)), on='tack', depth=.03) for s in (-1, 1)]
    return f


@shot
def sneaker():
    f = S('sneaker', .34, 1); B = Sculpt(.008, 'cloth', 'root'); B.add(ell((0, .002, .070), (.056, .050, .094), (-6, 0, 0))); B.add(cone((0, .010, -.070), (0, .085, -.082), .054, .050), .04); B.cut(cyl((0, .145, -.084), .036, .13), .01, 'in'); B.keep(plane((0, -1, 0), .030), 0); f.sculpt('upper', B, 230, 'root')
    o = path([(-.050, -.135), (0, -.152), (.050, -.135), (.052, -.040), (.064, .070), (.044, .148), (0, .168), (-.044, .148), (-.064, .070), (-.052, -.040)], True, step=.055)[:, :2]; f.add('sole', plate(o, .036, .010).at((0, -.062, 0), (90, 0, 0)).warp(lambda P: P - np.stack([0 * P[:, 0], np.clip(P[:, 2] - .03, 0, 1) ** 1.4 * 1.1, 0 * P[:, 0]], 1)), 'sole', 'root', contact=.4)
    f.add('teeth', teeth([(-.056, -.030, .060), (-.040, -.034, .136), (0, -.036, .160), (.040, -.034, .136), (.056, -.030, .060)], 7, .040, (0, -1, .12), .015, jitter=.2, k=4, shrink=.1), 'bone', 'root', contact=.2, line=.7)
    f.add('tongue', plate([(-.026, 0), (.026, 0), (.030, .050), (0, .064), (-.030, .050)], .014, .004).at((0, .078, -.030), (-24, 0, 0)), 'tongue', 'root'); f.coat('cloth', '#22c4f0', shade='#1a3fb0', hi='#c8f8ff', shine=.05); f.coat('in', '#2a1050', light=0); f.coat('sole', '#fff6e4', shade='#c88ad0', shine=.1); f.coat('bone', '#fffbe8', shade='#e6b46a', shine=.3); f.coat('tongue', '#ff4f8c', shade='#a0145a')

    @f.under
    def cloth(t): P = t.P; c = t.at('cloth'); t.fill(c * (P[:, 2] > .098), '#fff6e4'); t.fill(c * (np.hypot(P[:, 1] - .070, P[:, 2] + .082) < .030), '#ffe04a'); t.fill(t.at('sole') * t.edge(np.abs(P[:, 1] + .060 + np.clip(P[:, 2] - .03, 0, 1) ** 1.4 * 1.1) - .0050), '#ff4f8c')

    @f.over
    def ink(t):
        for s in (-1, 1): t.decal((s * .036, .036, .075), (s * .72, .62, .30), .070, lambda cv, s=s: (cv.shape([(-40, -16), (-26, 22), (18, 30), (44, 8), (20, -22)], '#ffffff', 6), cv.put(cv.mask(ellipse((6, 2), 14)), INK), cv.brush([(-s * -46, 2), (0, 36), (s * -46, 46)][::1], 14)), on='upper', depth=.03)
        for k in range(4): z = .040 - .024 * k; y = .050 + .012 * k; t.stroke([(-.028, y - .012, z), (0, y + .002, z + .004), (.028, y - .012, z)], .0065, '#ffffff', on='upper', depth=.04)
    return f


@shot
def ball():
    f = S('ball', .64, 1, pen=.009); body = globe((0, 0, 0), .245, 14, 9); f.add('body', lumps(body, .32, 7, 3), 'dust', 'root', wobble=.5); r = rng(4); hs = []
    for k in range(11): d = r.normal(size=3) * (1, 1, .45); d /= np.linalg.norm(d); hs.append(horn(d * .20, d * .335 + r.normal(0, .035, 3), .062, (0, 0, 0), 4, 3))
    f.add('tuft', hs, 'dust', 'root', wobble=.7, line=.8); f.add('sock', pipe([(.13, .16, .10), (.20, .22, .13), (.27, .20, .10), (.32, .15, .12)], [.035, .040, .042, .026], 6, 5, flat=.6), 'sock', 'root'); f.add('button', turned([(0, 0), (.050, 0), (.050, .014), (0, .014)], 10, at=(-.17, .13, .115), axis=(-.7, .5, .55)), 'button', 'root')
    f.coat('dust', '#c8b89c', shade='#6a5470', hi='#fff4d8', shine=0, scuff=0); f.coat('sock', '#ff4f9c', shade='#9c1560'); f.coat('button', '#28c8c8', shade='#1a5cb0', shine=.3)

    @f.under
    def fluff(t): t.fur('dust', .040, .075, ('#8f7a80', '#e8dcc0', '#a8947c'), .0045, curl=.8, seed=2); t.fill(t.at('sock') * t.bands(t.P[:, 0], .045, .4), '#ffffff')

    @f.over
    def ink(t): two(t, .24, .36, lambda cv: face(cv, line=2.6), 'body', .16)
    return f


@shot
def brush():
    f = S('brush', .34, 1, pen=.010); f.add('handle', pipe([(0, -.012, -.165), (0, .004, -.090), (0, -.012, -.010), (0, 0, .060), (0, 0, .165)], [.017, .021, .013, .014, .019], 7, 9, flat=1.35, up=(0, 1, 0)), 'handle', 'root')
    f.add('bristle', rounded((.046, .060, .104), .008, at=(0, .040, .099)), 'bristle', 'root', contact=.3); f.add('paste', pipe([(0, .076, .050), (0, .088, .080), (0, .078, .105), (0, .092, .135), (0, .106, .150)], [.018, .020, .018, .014, .004], 6, 7), 'paste', 'root')
    f.coat('handle', '#1fe0b8', shade='#0f6a9c', hi='#d8fff0', shine=.4); f.coat('bristle', '#ffffff', shade='#9c8ae0', shine=0); f.coat('paste', '#ff5fb0', shade='#a81a78', hi='#ffe0f0', shine=.5)

    @f.under
    def bands(t): t.fill(t.at('handle') * t.bands(t.P[:, 2] + .5 * t.P[:, 1], .052, .34, .05), '#ffffff'); t.fill(t.at('bristle') * (np.abs(np.abs(t.P[:, 2] - .099) - .052) < .010), '#5af0ff'); t.fill(t.at('paste') * t.bands(t.P[:, 2] + t.P[:, 1], .028, .4), '#ffffff')

    @f.over
    def ink(t):
        for s in (-1, 1): t.decal((s * .023, .042, .099), (s, 0, 0), .094, lambda cv: face(cv, line=3.5, n=4, low=False), on='bristle', depth=.02)
    return f


def _tire(id):
    f = S(id, .66, 1, pen=.009, light=(-.8, .5, .35), two=0, extra=dict(spin='x')); f.add('tire', ring((0, 0, 0), .225, .098, 18, 8, deg=(0, 0, 90)), 'rubber', 'root')
    f.add('hubR', turned([(0, 0), (.150, .030), (.158, .062), (.130, .076), (.090, .070), (.060, .092), (0, .102)], 14, axis=(1, 0, 0)), 'chrome', 'root', contact=.5); f.add('hubL', turned([(0, 0), (.150, .030), (.158, .062), (.130, .076), (.090, .070), (.060, .092), (0, .102)], 14, axis=(-1, 0, 0)), 'chrome', 'root', contact=.5)
    f.coat('rubber', '#4a3a86', shade='#1c1248', hi='#a898f0', shine=.08); f.coat('chrome', '#ffc21f', shade='#c4501c', hi='#fff4b8', shine=.25)

    @f.under
    def tread(t): x, y, z = t.P.T; a = np.arctan2(y, z); r = np.hypot(y, z); m = t.at('rubber'); g = np.abs(np.mod(a * 20 / TAU + np.abs(x) * 7, 1) - .5); t.fill(m * (r > .268) * (g > .33), '#150c38'); t.fill(m * (np.abs(x) > .062) * t.line(r - .232, .010), '#ffffff')

    @f.over
    def ink(t):
        for s in (-1, 1): t.decal((s * .10, 0, 0), (s, 0, 0), .300, lambda cv: face(cv, eye='#ffffff', line=3.2), on='hub' + 'LR'[s > 0], depth=.09)
    return f


@shot
def junk(): return _tire('junk')


@shot
def junk_b(): return _tire('junk_b')


@shot
def junk_a():
    f = S('junk_a', .70, 1, pen=.008); f.add('box', rounded((.56, .50, .30), .035), 'box', 'root'); f.add('cone', turned([(.175, .150), (.190, .166), (.165, .172), (.075, .085), (0, .100)], 16, at=(0, -.050, 0), zones=['ring', 'ring', 'cone', 'cone'], **Z), 'cone', 'root', contact=.3)
    c = np.linspace(0, TAU, 17); f.add('teeth', teeth([(np.sin(q) * .165, -.050 + np.cos(q) * .165, .165) for q in c], 9, .085, [(-np.sin(q), -np.cos(q), .3) for q in c], .026, jitter=.2, k=4, shrink=0), 'bone', 'root', contact=.2, line=.7)
    f.add('grip', pipe([(-.12, .24, 0), (-.10, .30, 0), (.10, .30, 0), (.12, .24, 0)], .018, 5, 6), 'ring', 'root'); f.add('cord', pipe([(.20, -.10, -.14), (.26, -.14, -.24), (.18, -.22, -.30), (.24, -.30, -.36)], .014, 5, 7), 'ring', 'root', wobble=.5)
    f.coat('box', '#ff7a1f', shade='#a8241c', hi='#ffe0a0', shine=.05, scuff=.7); f.coat('ring', '#ffd84a', shade='#c0601c', shine=.4); f.coat('cone', '#5a2a9c', shade='#200a50', light=.3); f.coat('bone', '#fffbe8', shade='#e6b46a', shine=.4)

    @f.under
    def cloth(t): m = t.at('box') * (np.abs(t.P[:, 0]) < .245) * (t.P[:, 1] < .135) * (t.P[:, 1] > -.225) * (t.P[:, 2] > .13); t.fill(m, '#3a1a78'); t.fill(m * t.screen(.35 * np.ones(t.n), 5, 45), '#6a3ac8')

    @f.over
    def ink(t):
        def look(cv):
            for s in (-1, 1): cv.shape([(s * 5, -6), (s * 10, 6), (s * 32, 9), (s * 42, 0), (s * 24, -9)], '#fff04a', 1.8); cv.put(cv.mask(ellipse((s * 20, 0), 4.6)), INK); cv.brush([(s * 2, -4), (s * 20, 9), (s * 47, 13)], 4)
        t.decal((0, .188, .15), (0, 0, 1), .46, look, on='box', depth=.05); two(t, .16, .40, lambda cv: None, 'box', .01, lambda cv: (cv.brush([(-30, -20), (30, 20)], 5, '#ffd84a'), cv.brush([(-30, 20), (30, -20)], 5, '#ffd84a')))
    return f


@shot
def junk_c():
    f = S('junk_c', .74, 1, pen=.008); f.add('box', rounded((.50, .56, .32), .025, at=(0, .03, -.03)), 'wood', 'root')
    for k, (y, d, a) in enumerate(((.195, .060, 0), (.030, .150, 5), (-.135, .090, -4))): f.add('drawer%d' % k, rounded((.42, .135, .10 + d), .014, at=(.01 * k, y, .12 + d / 2), deg=(0, a, 0)), 'front', 'root', contact=.5); f.add('knob%d' % k, [turned([(0, 0), (.022, .004), (.028, .020), (0, .032)], 7, at=(s * .11, y, .17 + d), axis=(0, 0, 1)) for s in (-1, 1)], 'brass', 'root', contact=.3)
    f.add('leg', [horn((sx * .19, -.23, sz * .10 - .03), (sx * .235, -.36, sz * .14 - .03), .042, (0, 0, 0), 5, 3) for sx in (-1, 1) for sz in (-1, 1)], 'brass', 'root'); f.add('rag', sheet(lambda u, v: np.stack([.02 + .16 * (u - .5) * 2, .075 - .16 * v, .24 + .05 * np.sin(v * 3) + .02 * np.sin(u * 9)], 1), 4, 3, .018), 'rag', 'root', wobble=.6)
    f.coat('wood', '#8a3cc8', shade='#3c1078', hi='#e0b0ff', shine=.06, scuff=.6); f.coat('front', '#ffb02a', shade='#c0481c', hi='#fff0a8', shine=.05, scuff=.5); f.coat('brass', '#fff0c0', shade='#c87a3a', shine=.5); f.coat('rag', '#ff4f9c', shade='#9c1560')

    @f.under
    def dots(t): t.fill(t.at('rag') * t.screen(.32 * np.ones(t.n), 9, 45), '#ffffff')

    @f.over
    def ink(t): t.decal((0, .195, .24), (0, 0, 1), .40, lambda cv: [(cv.shape([(s * 8, -8), (s * 14, 8), (s * 36, 12), (s * 44, 0), (s * 28, -10)], '#ffffff', 2.4), cv.put(cv.mask(ellipse((s * 25, 0), 5)), INK), cv.brush([(s * 3, -4), (s * 24, 12), (s * 50, 17)], 5)) for s in (-1, 1)], on='drawer0', depth=.05); [t.stroke([(s * .256, .2 - .13 * k, -.12), (s * .256, .16 - .12 * k, .02), (s * .256, .19 - .13 * k, .10)], .005, '#3c1078', on='box') for s in (-1, 1) for k in range(4)]
    return f


# ================================================================================================ floor 2
@shot
def toast():
    f = S('toast', .20, 2, two=2); o = path([(-.078, -.092), (.078, -.092), (.088, -.080), (.080, .020), (.094, .052), (.070, .084, 1), (.040, .070, 1), (.030, .094, 1), (-.060, .092), (-.094, .056), (-.080, .020), (-.088, -.080)], True, step=.022)[:, :2]
    f.add('bread', plate(o, .042, .009), 'bread', 'root'); f.add('butter', rounded((.050, .036, .014), .005, at=(-.036, .058, .024), deg=(0, 0, 14)), 'butter', 'root', contact=.5); f.coat('bread', '#ffc25a', shade='#c0601c', hi='#fff4c0', shine=0); f.coat('butter', '#fff27a', shade='#e0a01c', shine=.4)

    @f.under
    def burnt(t):
        x, y, z = t.P.T; m = t.at('bread'); n = t.noise(26, 2, 3); e = np.maximum(np.abs(x) / .084, np.abs(y + .002) / .090); t.fill(m * (e + .30 * (n - .5) > .80), '#b0541c'); t.fill(m * ((np.abs(t.N[:, 2]) < .6) | (e + .30 * (n - .5) > .97)), '#5a2418')

    @f.over
    def ink(t): two(t, .021, .150, lambda cv: face(cv, eye='#ff5a1f', mouth='#4a1410', tooth='#ffe8a8', y=2, line=3), 'bread', .015)
    return f


@shot
def knife():
    f = S('knife', .34, 2, light=(-.8, .55, .2), two=0, pen=.010); o = path([(.030, .026, 1), (-.080, .030), (-.150, .012), (-.172, -.016, 1), (-.120, -.026), (.030, -.028, 1)], True, step=.026)[:, :2]; f.add('blade', to(plate(o, .013, .0045)), 'steel', 'root')
    f.add('guard', rounded((.030, .078, .020), .006, at=(0, 0, -.034)), 'brass', 'root', contact=.4); f.add('grip', pipe([(0, 0, -.040), (0, .002, -.080), (0, -.004, -.120), (0, 0, -.160)], [.018, .021, .018, .023], 7, 6, flat=.72, up=(0, 1, 0)), 'grip', 'root')
    f.coat('steel', '#b8f4ff', shade='#3a7ad8', hi='#ffffff', shine=.20); f.coat('brass', '#ffc933', shade='#a4520f', shine=.5); f.coat('grip', '#ff4a3a', shade='#8f1048', hi='#ffc0a0', shine=.2)

    @f.under
    def edge(t): t.fill(t.at('steel') * (t.P[:, 1] < -.010 + .003 * np.sin(t.P[:, 2] * 120)), '#ffffff'); t.fill(t.at('grip') * t.bands(t.P[:, 2] + .4 * t.P[:, 1], .030, .28), '#ffe04a')

    @f.over
    def ink(t):
        for s in (-1, 1): t.decal((s * .008, .002, .072), (s, 0, 0), .100, lambda cv, s=s: (cv.shape([(-26, -2), (-14, 20), (12, 22), (26, 6), (4, -8)], '#fff04a', 4), cv.put(cv.mask(ellipse((2, 6), 7.5)), INK), cv.brush([(s * 34, 4), (0, 28), (s * -34, 34)], 7), [cv.shape([(k * 13 - 6, -28, 1), (k * 13 + 6, -28, 1), (k * 13, -12, 1)], '#ff4a6a', 2.4, smooth=False) for k in (-3, -2, -1, 0, 1, 2, 3)]), on='blade', depth=.02)
    return f


@shot
def scoop():
    f = S('scoop', .30, 2); f.add('ice', lumps(globe((0, 0, 0), .112, 13, 9, deg=(90, 0, 0)), .10, 14, 5), 'ice', 'root', wobble=.2); f.add('skirt', turned([(0, -.090), (.090, -.086), (.128, -.066), (.120, -.038), (.090, -.026), (0, -.030)], 16, shape=lambda a, y: 1 + .08 * np.cos(a * 5 + y * 30)), 'ice', 'root', contact=.5)
    f.add('cherry', globe((.020, .124, 0), .034, 9, 6), 'cherry', 'root'); f.add('stem', pipe([(.020, .150, 0), (.030, .180, .004), (.056, .196, .006)], .0065, 4, 4), 'stem', 'root'); f.add('spike', [horn(np.array(d) * .095, np.array(d) * .160, .024, (0, 0, 0), 5, 3) for d in ((-.86, .50, .1), (.88, .42, -.1), (-.95, -.15, -.2), (.95, -.18, .1), (-.35, .62, -.7), (.30, .30, -.9))], 'spike', 'root')
    f.coat('ice', '#8ce8ff', shade='#3a5ae0', hi='#ffffff', shine=.08); f.coat('cherry', '#ff2a4a', shade='#8a0838', hi='#ffc0c0', shine=.8); f.coat('stem', '#3fae4a', shade='#14604a'); f.coat('spike', '#e8fbff', shade='#4a8af0', shine=.6)

    @f.under
    def swirl(t): P = t.P; a = np.arctan2(P[:, 0], P[:, 2]); t.fill(t.at('ice') * t.bands(P[:, 1] + .013 * a, .0817 / 1., .22, .1), '#ff8ad0')

    @f.over
    def ink(t): two(t, .11, .165, lambda cv: face(cv, eye='#ffffff', mouth='#1c2a8c', y=4, line=2.8, tongue='#ff5fa0'), 'ice', .07)
    return f


@shot
def slice():
    f = S('slice', .44, 2, two=2, pen=.010, extra=dict(spin='z')); f.add('dough', plate(path([(0, -.215, 1), (.060, -.100), (.150, .105, 1), (.080, .135), (0, .145), (-.080, .135), (-.150, .105, 1), (-.060, -.100)], True, step=.050)[:, :2], .030, .008), 'cheese', 'root')
    f.add('crust', pipe([(-.165, .110, 0), (-.090, .150, 0), (0, .162, 0), (.090, .150, 0), (.165, .110, 0)], [.030, .038, .036, .038, .030], 7, 8), 'crust', 'root'); f.add('drip', [horn((x, y, 0), (x + dx, y - .085, .004), .022, (0, 0, .004), 5, 4) for x, y, dx in ((-.100, .020, -.012), (.115, .050, .008), (.050, -.090, .012))], 'cheese', 'root', wobble=.4)
    f.add('salami', [turned([(0, -.024), (r, -.022), (r * 1.04, 0), (r, .022), (0, .024)], 10, at=(x, y, 0), **Z) for x, y, r in ((-.056, .074, .042), (.058, .078, .042), (.004, -.120, .026))], 'salami', 'root', contact=.5)
    f.coat('cheese', '#ffd02a', shade='#e8701c', hi='#fffbc0', shine=.12); f.coat('crust', '#e88a3a', shade='#8a3018', hi='#ffe0a0', shine=.03); f.coat('salami', '#f03a2a', shade='#8f0f38', shine=.12)

    @f.under
    def sauce(t): n = t.noise(16, 2, 8); t.fill(t.at('cheese') * (n > .66), '#ff7a2a'); t.fill(t.at('crust') * (t.noise(22, 2, 2) > .66), '#b0501c')

    @f.over
    def ink(t):
        def look(cv):
            for s in (-1, 1): cv.put(cv.mask(ellipse((s * 19, 25), 9)), '#ffffff'); cv.put(cv.mask(ellipse((s * 17, 24), 4.8)), INK); cv.brush([(s * 2, 26), (s * 16, 39), (s * 36, 45)], 6.5)
            cv.shape([(-26, 4, 1), (0, 0), (26, 4, 1), (16, -14), (0, -20), (-16, -14)], '#6a0a24', 2.4); [cv.shape([(k * 9 - 4.4, 3, 1), (k * 9 + 4.4, 3, 1), (k * 9, -8, 1)], '#fffbe8', 1.4, smooth=False) for k in (-2, -1, 0, 1, 2)]
        two(t, .024, .300, look, None, .016)
    return f


@shot
def olive():
    f = S('olive', .20, 2, pen=.014); f.add('olive', globe((0, 0, 0), (.058, .058, .070), 13, 9), 'olive', 'root'); f.add('red', turned([(0, .050), (.033, .052), (.036, .066), (.028, .078), (0, .082)], 11, **Z), 'red', 'root', contact=.5)
    f.add('stick', pipe([(-.022, -.104, -.010), (.018, .092, -.010)], .0055, 4, 2), 'stick', 'root'); f.add('frill', [horn((.018 + .003 * np.cos(a), .090, -.010 + .003 * np.sin(a)), (.018 + .034 * np.cos(a), .112, -.010 + .034 * np.sin(a)), .010, (0, .010, 0), 4, 3) for a in np.arange(6) / 6 * TAU], 'frill', 'root')
    f.coat('olive', '#a4e02a', shade='#2f8a3a', hi='#f4ffb0', shine=.5); f.coat('red', '#ff3a2a', shade='#9c0f38', shine=.5); f.coat('stick', '#ffd890', shade='#a8602a'); f.coat('frill', '#ff4fb0', shade='#9c1a78')

    @f.over
    def ink(t): t.decal((0, 0, .082), (0, 0, 1), .050, lambda cv: (cv.put(cv.mask(ellipse((0, 0), 20)), INK), cv.put(cv.mask(ellipse((9, 9), 7)), '#ffffff')), on='red', depth=.02); t.stroke([(-.046, .022, .048), (-.018, .040, .056), (0, .024, .070)], .0075, on='olive', depth=.03); t.stroke([(.046, .022, .048), (.018, .040, .056), (0, .024, .070)], .0075, on='olive', depth=.03)
    return f


@shot
def popcorn():
    f = S('popcorn', .22, 2); C = [((0, .010, .030), .058), ((-.056, .030, -.010), .048), ((.054, .036, -.012), .050), ((-.014, .070, -.022), .044), ((.018, -.030, -.040), .050)]; f.add('puff', [lumps(globe(c, r, 9, 6), .22, 22, i) for i, (c, r) in enumerate(C)], 'puff', 'root', wobble=.2, contact=.9)
    f.add('husk', horn((.010, -.020, -.010), (.020, -.105, 0), .044, (0, 0, 0), 7, 4, power=.6), 'husk', 'root'); f.coat('puff', '#fff6cc', shade='#f0a03a', hi='#ffffff', shine=.05); f.coat('husk', '#ff9a1f', shade='#a83a1c', shine=.6)

    @f.over
    def ink(t): t.decal((0, .010, .088), (0, 0, 1), .108, lambda cv: face(cv, eye='#ff5a3a', line=4, n=4, low=False), on='puff', depth=.05); t.decal((.010, .010, -.09), (0, 0, -1), .108, lambda cv: face(cv, eye='#ff5a3a', line=4, n=4, low=False), on='puff', depth=.06)
    return f


@shot
def pudding():
    f = S('pudding', .32, 2); f.bone('top', 'root', (0, -.05, 0)); W = lambda V: dict(top=ss(-.10, .10, V[:, 1]), root=1 - ss(-.10, .10, V[:, 1])); flute = lambda a, y: 1 + .055 * np.cos(a * 8)   # noqa: E731
    f.add('flan', turned([(0, -.108), (.126, -.108), (.136, -.092), (.118, -.010), (.102, .052), (.094, .072), (.078, .086), (0, .092)], 16, zones=['flan'] * 4 + ['sugar'] * 3, shape=flute), 'flan', W, wobble=.8)
    f.add('fuse', pipe([(0, .086, 0), (.004, .118, 0), (.026, .142, 0), (.048, .146, .004)], .0095, 5, 5), 'fuse', 'top'); f.add('spark', merge(globe((.054, .148, .004), .016, 6, 4), *[horn((.054, .148, .004), (.054 + .042 * np.cos(a), .148 + .042 * np.sin(a), .004 + .012 * (-1) ** i), .009, (0, 0, 0), 4, 3) for i, a in enumerate(np.arange(6) / 6 * TAU)]), 'spark', 'top', line=.4)
    f.coat('flan', '#ffd84a', shade='#f0801c', hi='#fffbc8', shine=.10); f.coat('sugar', '#a83a14', shade='#4a1018', hi='#ffb05a', shine=.7); f.coat('fuse', '#fff0d0', shade='#a86a8a'); f.coat('spark', '#fff27a', shade='#ff8a1f', glow=.9, light=0, line=.3, ao=0)

    @f.under
    def drip(t): a = np.arctan2(t.P[:, 0], t.P[:, 2]); d = .026 + .026 * np.sin(a * 5 + 1) + .012 * np.sin(a * 11); t.fill(t.at('flan') * t.edge(d - t.P[:, 1]), '#a83a14'); t.fill(t.at('fuse') * t.bands(t.P[:, 0] + t.P[:, 1], .018, .4), '#e8305a')

    @f.over
    def ink(t): two(t, .118, .190, lambda cv: face(cv, eye='#ffffff', y=-14, line=2.8), 'flan', .06)
    del f.clips[:]; f.clip('idle', .4, loop=True, fn=lambda p, t, u: p.move('top', x=.010 * wave(u, 2), z=.007 * wave(u, 2, .25)).squash('top', 1 + .05 * wave(u, 2, .1))); return f


def _berry(id):
    f = S(id, .24, 2); f.add('berry', turned([(0, -.108), (.020, -.104), (.056, -.070), (.082, -.016), (.088, .030), (.070, .064), (.030, .076), (0, .072)], 13, edge=99), 'berry', 'root'); f.add('leaf', [horn((.006 * np.cos(a), .070, .006 * np.sin(a)), (.080 * np.cos(a), .066, .080 * np.sin(a)), .026, (0, .028, 0), 4, 4, .45, up=(0, 1, 0)) for a in np.arange(6) / 6 * TAU + .3], 'leaf', 'root', contact=.5); f.add('stem', pipe([(0, .070, 0), (.006, .100, 0), (.026, .118, 0)], [.011, .008, .009], 5, 4), 'leaf', 'root')
    f.add('teeth', [horn((x, y, z), (x * .92, y + s * .036, z + .012), .0115, (0, 0, .004), 4, 3) for x, y, z, s in ((-.042, .006, .068, -1), (-.014, .004, .080, -1), (.014, .004, .080, -1), (.042, .006, .068, -1), (-.026, -.050, .056, 1), (0, -.052, .064, 1), (.026, -.050, .056, 1))], 'bone', 'root', contact=.1, line=.6)
    f.coat('berry', '#ff2f5a', shade='#9c0850', hi='#ffc0c8', shine=.10); f.coat('leaf', '#5ad83a', shade='#14804a', hi='#e0ffa0'); f.coat('bone', '#fffbe8', shade='#e6b46a', shine=.3)

    @f.under
    def seeds(t): t.spots(46, .0042, '#ffe04a', on='berry', seed=3, squash=1.6)

    @f.over
    def ink(t): t.decal((0, 0, .085), (0, 0, 1), .155, lambda cv: face(cv, eye='#fff04a', y=8, line=3, n=1, low=False, tooth='#5a0628'), on='berry', depth=.055); t.decal((0, 0, -.085), (0, 0, -1), .155, lambda cv: face(cv, eye='#fff04a', y=4, line=3), on='berry', depth=.055)
    return f


@shot
def fruit(): return _berry('fruit')


@shot
def fruit_a(): return _berry('fruit_a')


@shot
def fruit_b():
    f = S('fruit_b', .34, 2, light=(-.7, .55, .45)); q = [(0, .120, -.090), (0, .066, -.020), (0, .010, .016), (0, -.056, .010), (0, -.118, -.050)]; f.add('banana', pipe(q, [.012, .034, .042, .038, .018], 6, 10), 'peel', 'root'); f.add('tip', [pipe([(0, .116, -.086), (0, .150, -.122)], [.014, .011], 5, 2), pipe([(0, -.112, -.044), (0, -.132, -.070)], [.018, .010], 5, 2)], 'tip', 'root')
    f.add('flap', [plate([(-.022, 0), (.022, 0), (.014, .058), (0, .084), (-.014, .058)], .010, .003).at((x, .060, -.030), d) for x, d in ((-.030, (-20, 0, 66)), (.030, (-20, 0, -66)), (0, (-78, 0, 0)))], 'inside', 'root', wobble=.5)
    f.coat('peel', '#ffe02a', shade='#e88a1c', hi='#fffcc8', shine=.15); f.coat('tip', '#7a4a1c', shade='#3a1a18'); f.coat('inside', '#fff6c0', shade='#e0a84a')

    @f.over
    def ink(t):
        t.decal((0, -.012, .056), (0, .1, 1), .108, lambda cv: face(cv, eye='#ffffff', line=3.4, n=4), on='banana', depth=.05)
        for s in (-1, 1): t.stroke([(s * .030, .070, -.010), (s * .040, .040, .008)], .004, '#b0601c', on='banana', depth=.02); t.stroke([(s * .030, -.076, -.002), (s * .024, -.104, -.030)], .004, '#b0601c', on='banana', depth=.02)
    return f


@shot
def inkblob():
    f = S('inkblob', .36, 2); body = globe((0, 0, .030), .110, 13, 9).warp(lambda P: P + np.stack([0 * P[:, 0], 0 * P[:, 0], -np.clip(-(P[:, 2] - .02), 0, 1) ** 1.6 * 9 * (np.clip(1 - np.hypot(P[:, 0], P[:, 1]) / .11, 0, 1))], 1)); f.add('blob', lumps(body, .16, 11, 2), 'ink', 'root', wobble=.9)
    f.add('drop', [globe(c, r, 8, 6) for c, r in (((.080, .064, -.060), .034), ((-.086, .030, -.070), .028), ((.030, -.090, -.050), .032), ((-.020, .070, -.130), .022))], 'ink', 'root', wobble=.9); f.coat('ink', '#4a22b8', shade='#1a0a5c', hi='#c0a0ff', shine=.25)

    @f.over
    def ink_(t): t.decal((0, 0, .14), (0, 0, 1), .175, lambda cv: face(cv, eye='#ffffff', mouth='#0c0424', tooth='#8df4ff', line=2.6, n=4), on='blob', depth=.09); t.decal((0, 0, -.12), (0, 0, -1), .150, lambda cv: face(cv, eye='#ffffff', mouth='#0c0424', tooth='#8df4ff', line=2.6, n=4), on='blob', depth=.09)
    return f


@shot
def meatball():
    f = S('meatball', .38, 2); f.add('meat', lumps(globe((0, 0, 0), .150, 13, 9), .20, 15, 6), 'meat', 'root'); q = np.linspace(0, TAU, 9)[:-1]
    f.add('noodle', [pipe([(np.sin(a) * .158, .050 * np.sin(2 * a) + y, np.cos(a) * .158) for a in np.linspace(a0, a0 + 3.4, 6)], .0130, 4, 9).at(deg=d) for y, d, a0 in ((.050, (18, 0, 24), .6), (-.040, (-24, 40, -30), 2.2), (.02, (10, 0, 70), 0.))], 'noodle', 'root', contact=.5, wobble=.3, dens=.6)
    f.coat('meat', '#c8501f', shade='#6a1430', hi='#ffc890', shine=.10); f.coat('noodle', '#ffe27a', shade='#e0801c', hi='#fffbd8', shine=.25)

    @f.under
    def sauce(t): n = t.noise(9, 2, 4); t.fill(t.at('meat') * (t.P[:, 1] + .13 * (n - .5) > .050), '#ff2f1f'); t.fill(t.at('meat') * (t.noise(34, 1, 7) > .80), '#7a2a1c'); t.fill(t.at('meat') * (t.noise(40, 1, 15) > .87), '#8df03a')

    @f.over
    def ink(t): two(t, .150, .230, lambda cv: face(cv, line=2.8), 'meat', .09)
    return f


@shot
def wok():
    f = S('wok', .95, 2, two=2, pen=.007, extra=dict(spin='z')); f.add('bowl', turned([(0, .125), (.120, .118), (.230, .080), (.315, .010), (.345, -.055), (.360, -.062), (.355, -.040), (.330, -.030), (.290, .000), (.215, .055), (.110, .092), (0, .098)][::-1], 19, zones=(['in'] * 5 + ['rim'] * 2 + ['iron'] * 4)[:11], **Z), 'iron', 'root')
    f.add('handle', pipe([(0, .330, -.030), (0, .430, -.060), (0, .550, -.066), (0, .640, -.060)], [.026, .030, .036, .032], 7, 6, flat=1.2), 'wood', 'root'); f.add('ear', pipe([(-.060, -.335, -.040), (-.050, -.400, -.050), (.050, -.400, -.050), (.060, -.335, -.040)], .015, 5, 7), 'rim', 'root')
    f.coat('iron', '#4a3f9c', shade='#1c1450', hi='#a8a0ff', shine=.12); f.coat('in', '#5a4ab0', shade='#241a60', shine=.10); f.coat('rim', '#c8d8ff', shade='#5a5cc0', shine=.4); f.coat('wood', '#ff8a2a', shade='#a83a1c', hi='#ffe0a0', shine=.12)

    @f.under
    def flames(t):
        x, y, z = t.P.T; a = np.arctan2(x, y); r = np.hypot(x, y); m = t.at('iron', 'in'); k = np.abs(np.mod(a * 11 / TAU, 1) - .5) * 2; t.fill(m * (r > .225 + .085 * k), '#ff4a1f'); t.fill(m * (r > .268 + .060 * k), '#ffc21f'); t.fill(t.at('wood') * t.bands(y, .09, .22), '#ffe04a')

    @f.over
    def ink(t): t.decal((0, 0, .12), (0, 0, 1), .400, lambda cv: face(cv, line=2.4), on='bowl', depth=.10); t.decal((0, 0, .09), (0, 0, -1), .400, lambda cv: face(cv, line=2.4), on='bowl', depth=.06)
    return f


@shot
def iceblock():
    f = S('iceblock', .32, 2); f.add('ice', rounded((.240, .220, .220), .030), 'ice', 'root'); f.add('crystal', [horn(np.array(d) * .09, np.array(d) * .185, .034, (0, 0, 0), 5, 3) for d in ((-.8, .8, .1), (.7, .85, -.3), (-.85, -.7, -.4), (.85, -.75, .3), (.1, .75, -.85), (-.2, -.7, .85))], 'ice', 'root'); f.coat('ice', '#8af0ff', shade='#2a6af0', hi='#ffffff', shine=.35)

    @f.under
    def cracks(t): t.fill(t.at('ice') * (t.noise(15, 2, 9) > .64), '#c8fbff')

    def fish(cv):
        cv.put(cv.mask(ellipse((-2, 0), 48, 26)), '#4ab8f0'); cv.put(cv.mask(ellipse((6, 6), 34, 15)), '#6ad8ff'); cv.shape([(10, -16), (18, 14), (36, 12), (42, -2), (30, -18)], '#fffbe8', 2.6); cv.put(cv.mask(ellipse((27, 3), 5.5)), INK); cv.brush([(12, -2), (-30, 0)], 4, '#fffbe8', taper=(0, 0)); [cv.brush([(k, 12), (k - 3, 0), (k, -12)], 3, '#fffbe8') for k in (4, -6, -16)]; cv.shape([(-28, 0, 1), (-42, 14, 1), (-37, 0), (-42, -14, 1)], '#fffbe8', 2.2); [cv.shape([(18 + 6 * k, -13, 1), (23 + 6 * k, -13, 1), (20 + 6 * k, -6, 1)], INK, .4, smooth=False) for k in range(3)]

    @f.over
    def ink(t): two(t, .110, .190, fish, 'ice', .02); [t.decal((s * .12, 0, 0), (s, 0, 0), .190, fish, on='ice', depth=.02) for s in (-1, 1)]
    return f


@shot
def tomato():
    f = S('tomato', .24, 2); f.add('tomato', turned([(0, -.078), (.050, -.082), (.096, -.050), (.108, 0), (.094, .048), (.056, .076), (.020, .066), (0, .060)], 15, edge=99, shape=lambda a, y: 1 + .035 * np.cos(a * 5)), 'red', 'root', wobble=.3); f.add('leaf', [horn((.006 * np.cos(a), .068, .006 * np.sin(a)), (.078 * np.cos(a), .072, .078 * np.sin(a)), .020, (0, .026, 0), 4, 4, .45, up=(0, 1, 0)) for a in np.arange(5) / 5 * TAU], 'leaf', 'root', contact=.5); f.add('stem', pipe([(0, .062, 0), (-.006, .096, 0), (-.026, .116, 0)], [.011, .008, .010], 5, 4), 'leaf', 'root')
    f.coat('red', '#ff3a1f', shade='#9c0c44', hi='#ffd0a8', shine=.10); f.coat('leaf', '#5ad83a', shade='#14804a', hi='#e0ffa0')

    @f.over
    def ink(t): two(t, .105, .170, lambda cv: face(cv, line=3), 'tomato', .07)
    return f


# ================================================================================================ floor 3
@shot
def staple():
    f = S('staple', .18, 3, pen=.014); f.add('bar', rounded((.136, .026, .032), .007, at=(0, 0, -.040)), 'steel', 'root'); f.add('fang', [horn((s * .054, 0, -.046), (s * .046, 0, .096), .021, (s * .010, 0, 0), 5, 5, power=.5) for s in (-1, 1)], 'steel', 'root', contact=.4); f.add('eye', [globe((s * .021, .010, -.024), .021, 8, 6) for s in (-1, 1)], 'eye', 'root', contact=.3)
    f.coat('steel', '#d8e8ff', shade='#4a52c0', hi='#ffffff', shine=.5); f.coat('eye', '#ffffff', shade='#b0a0e0', shine=.3)

    @f.over
    def ink(t): [t.decal((s * .020, .010, 0), (0, .1, 1), .030, lambda cv: cv.put(cv.mask(ellipse((0, -4), 21)), INK), on='eye', depth=.02) for s in (-1, 1)]; t.stroke([(-.044, .024, -.014), (-.016, .012, -.002), (0, .016, -.010), (.016, .012, -.002), (.044, .024, -.014)], .0070, on='eye', depth=.02); [t.fill(t.at('fang') * (t.P[:, 2] > .058), '#8dff2a') for _ in (0,)]
    return f


@shot
def paperplane():
    f = S('paperplane', .38, 3, pen=.010, light=(-.4, .85, .3), extra=dict(spin='none')); w = plate([(0, .185), (-.140, -.145), (-.105, -.165), (-.014, -.150)], .0080, .0025); wing = w.at(deg=(90, 0, 0)).warp(lambda P: P + np.stack([0 * P[:, 0], .30 * np.abs(P[:, 0]), 0 * P[:, 0]], 1)); f.add('wings', [wing, wing.flip()], 'paper', 'root'); f.add('keel', [to(plate([(-.185, 0), (.150, .004), (.165, -.052), (.040, -.046)], .0090, .0025)), rounded((.012, .016, .060), .004, at=(0, .010, -.110))], 'paper', 'root')
    f.coat('paper', '#fffdf4', shade='#8a9ae8', hi='#ffffff', shine=.03)

    @f.under
    def rule(t): x, y, z = t.P.T; m = t.at('paper'); t.fill(m * t.bands(z + .55 * np.abs(x), .034, .13, .02), '#5ab8ff'); t.fill(m * (z > .118), '#ff3a5a'); t.fill(t.at('wings') * (np.abs(x) > .104 - .10 * (z > 0)) * (z < -.06), '#ff3a5a')

    @f.over
    def ink(t):
        for u in (1, -1):
            for s in (-1, 1): t.decal((s * .034, .010, .045), (s * -.28 * u, u, 0), .082, lambda cv, s=s, u=u: (cv.shape([(-34, -20), (-22, 14), (14, 22), (38, 4), (16, -18)], '#fff04a', 6), cv.put(cv.mask(ellipse((2, 0), 11)), INK), cv.brush([(-s * u * 44, 30), (0, 24), (s * u * 44, -6)], 12)), up=(0, 0, 1), on='wings', depth=.012)
        for s in (-1, 1): t.decal((s * .005, -.020, .055), (s, 0, 0), .100, lambda cv: [cv.shape([(k * 15 - 7, 8, 1), (k * 15 + 7, 8, 1), (k * 15, -20, 1)], '#ffffff', 3.4, smooth=False) for k in (-2, -1, 0, 1, 2)], on='keel', depth=.012)
        [t.stroke([(s * .012, .004, -.13), (s * .006, .002, 0), (0, 0, .16)], .0024, on='wings', depth=.012) for s in (-1, 1)]
    return f


@shot
def needle():
    f = S('needle', .36, 3, pen=.010, extra=dict(spin='none')); f.add('needle', turned([(0, -.165), (.022, -.165), (.032, -.150), (.032, -.075), (.022, -.060), (.018, -.040), (.012, -.030), (.011, .050), (.007, .120), (0, .185)], 10, zones=['shell'] * 5 + ['steel'] * 4, **Z), 'steel', 'root'); fin = to(plate([(.055, .022), (.135, .026), (.180, .078), (.110, .066)], .012, .004)); f.add('fin', [fin.at(R=foekit.about((0, 0, 1), a)) for a in (90, 210, 330)], 'fin', 'root', contact=.4)
    f.coat('steel', '#e4f4ff', shade='#4a6ad0', hi='#ffffff', shine=.5); f.coat('shell', '#a8ff1f', shade='#2a9c3a', hi='#f8ffc0', shine=.3, glow=.25); f.coat('fin', '#7a3cf0', shade='#36128c', hi='#d8a8ff', shine=.1)

    @f.under
    def drop(t): t.fill(t.at('steel') * (t.P[:, 2] > .112 + .008 * np.sin(np.arctan2(t.P[:, 0], t.P[:, 1]) * 3)), '#a8ff1f'); t.fill(t.at('shell') * (t.P[:, 2] < -.142), '#ffe04a')

    @f.over
    def ink(t):
        for a in (30, 150, 270): R = foekit.about((0, 0, 1), a); p = R @ np.array([0, .032, -.108]); t.decal(p, R @ np.array([0, 1, .15]), .070, lambda cv: (cv.shape([(-34, -16), (-20, 18), (18, 18), (34, -16), (0, -22)], '#ffffff', 6), cv.put(cv.mask(ellipse((0, 0), 12)), INK), cv.brush([(-44, 8), (0, 24), (44, 8)], 12)), up=(0, 0, -1), on='needle', depth=.02)
    return f


@shot
def tapeball():
    f = S('tapeball', .34, 3); f.add('core', lumps(globe((0, 0, 0), .112, 10, 7), .22, 13, 4), 'tape', 'root', wobble=.5); f.add('wrap', [ring((0, 0, 0), .112, .017, 12, 4, deg=d, sq=.42) for d in ((82, 0, 0), (100, 30, 0), (90, -34, 0))], 'tape2', 'root', contact=.6, wobble=.5)
    f.add('tail', [sheet(lambda u, v, a=a, h=h: np.stack([a + .020 * np.sin(u * 5 + a * 40), h + (v - .5) * .040 + .030 * np.sin(u * 4), -.090 - .130 * u], 1), 5, 1, .0070) for a, h in ((-.050, .030), (.060, -.030))], 'tape2', 'root', wobble=1.); f.coat('tape', '#7a4ae0', shade='#2f1280', hi='#d8b8ff', shine=.35); f.coat('tape2', '#b48af8', shade='#4a22a8', hi='#ffffff', shine=.35)

    @f.under
    def rolls(t): t.fill(t.at('tape') * t.bands(t.P[:, 1] + .5 * t.P[:, 0], .038, .24, .08), '#4a22a8')

    @f.over
    def ink(t): two(t, .115, .165, lambda cv: face(cv, eye='#a8ff1f', line=2.8), None, .06)
    return f


@shot
def pointbeam():
    f = S('pointbeam', .52, 3, pen=.006, outline=.8, extra=dict(spin='none')); b = plate([(-.260, 0), (-.080, .062), (-.050, .024), (.070, .060), (.090, .020), (.250, 0), (.080, -.062), (.050, -.024), (-.070, -.060), (-.090, -.020)], .034, .004); f.add('bolt', [to(b), to(b).at(R=foekit.about((0, 0, 1), 90))], 'light', 'root', line=.8, contact=0); f.add('star', [horn((.008 * np.cos(a), .008 * np.sin(a), 0), (.090 * np.cos(a), .090 * np.sin(a), -.02), .022, (0, 0, 0), 4, 3) for a in np.arange(4) / 4 * TAU + .78], 'light', 'root', line=.8, contact=0)
    f.coat('light', '#ff4fd0', shade='#ff4fd0', hi='#ffffff', glow=1., ao=0, crease=0, light=0, shine=0, scuff=0, dots=0, solid=0)

    @f.under
    def core(t): d = np.hypot(t.P[:, 0], t.P[:, 1]); t.fill(t.at('light') * (d < .034), '#ff9ae8'); t.fill(t.at('light') * (d < .021), '#ffffff')
    return f


@shot
def equalizer():
    f = S('equalizer', .34, 3, pen=.010, two=2); h = (.150, .250, .200, .280, .170); f.add('bar', [rounded((.054, a, .070), .010, at=(-.128 + .064 * i, .010 * (-1) ** i, 0)) for i, a in enumerate(h)], 'led', 'root', contact=.2); f.add('rail', rounded((.330, .030, .046), .008, at=(0, -.004, 0)), 'rail', 'root', contact=.4)
    f.coat('led', '#8dff1f', shade='#2fc84a', hi='#ffffff', glow=.6, light=0, shine=.1, ao=.3, scuff=0); f.coat('rail', '#3a2a7a', shade='#170f40', shine=.2)

    @f.under
    def leds(t): y = t.P[:, 1]; m = t.at('led'); t.fill(m * (np.abs(y) > .072), '#ffe81f'); t.fill(m * (np.abs(y) > .108), '#ff3a4a'); t.fill(m * t.bands(y, .036, .24), '#123a2a')

    @f.over
    def ink(t):
        def look(cv):
            for s in (-1, 1): cv.shape([(s * 13, 6), (s * 12, 24, 1), (s * 30, 34, 1), (s * 31, 14), (s * 22, 4)], '#ffffff', 2.2); cv.put(cv.mask(ellipse((s * 21, 14), 4.8, 5.6)), INK); cv.brush([(s * 9, 21), (s * 34, 38)], 6.5, taper=(.1, .1))
            cv.shape([(-49, -8, 1), (49, -8, 1), (49, -26, 1), (-49, -26, 1)], '#10261c', 1.6, smooth=False); [cv.shape([(k * 10.6 - 5, -8, 1), (k * 10.6 + 5, -8, 1), (k * 10.6, -21, 1)], '#ffffff', 1.2, smooth=False) for k in range(-4, 5)]
        two(t, .035, .300, look, None, .012)
    return f


@shot
def legalpaper():
    f = S('legalpaper', .36, 3, two=2, pen=.009); zig = lambda u: .020 * (np.abs(np.mod(u * 5, 1) - .5) * 4 - 1)                                                         # noqa: E731
    f.add('sheet', sheet(lambda u, v: np.stack([(u - .5) * .250, .165 - .315 * v - zig(u) * (v > .99), .040 * np.sin(v * 4.2 + .4) + .030 * np.sin(u * 5)], 1), 10, 4, .0080), 'paper', 'root', wobble=.8, line=.8); p = turned([(0, 0), (.036, 0), (.040, .008), (.024, .016), (0, .012)], 11, shape=lambda a, y: 1 + .07 * np.cos(a * 5)); f.add('seal', [p.at((.070, -.085, .030), (90, 0, 0)), p.at((.070, -.085, .020), (-90, 0, 0))], 'wax', 'root', contact=.5)
    f.coat('paper', '#fffce8', shade='#9c94e8', hi='#ffffff', shine=0, scuff=0); f.coat('wax', '#ff2a4a', shade='#8f0838', hi='#ffc0c0', shine=.5)

    @f.under
    def lines(t): m = t.at('paper'); y = t.P[:, 1]; w = .0030 * np.sin(t.P[:, 0] * 190 + y * 50); t.fill(m * (y < -.030) * (np.abs(t.P[:, 0]) < .100) * (np.abs(np.mod((y + w) / .026, 1) - .5) < .10), '#4a5ae0'); t.fill(m * (y > .132), '#ff2a4a')

    @f.over
    def ink(t): two(t, .010, .240, lambda cv: face(cv, eye='#ffe04a', y=17, line=2.8), 'sheet', .11)
    return f


@shot
def foamball():
    f = S('foamball', .25, 3); f.add('foam', globe((0, 0, 0), .110, 15, 10).warp(lambda P: P * (1 + .05 * np.sin(P[:, 0] * 95) * np.sin(P[:, 1] * 95) * np.sin(P[:, 2] * 95 + 1))[:, None]), 'foam', 'root', wobble=.8); f.add('pull', [ring((.082, -.030, .080), .014, .0055, 8, 4, deg=(90, 30, 0)), rounded((.014, .034, .008), .003, at=(.086, -.058, .082))], 'brass', 'root', contact=.3)
    f.coat('foam', '#ff5a8c', shade='#8f1a78', hi='#ffd8e0', shine=0, scuff=0); f.coat('brass', '#ffd84a', shade='#a8601c', shine=.6)

    @f.under
    def pores(t): t.fill(t.at('foam') * (t.noise(75, 1, 3) > .74), '#b82a78')

    def zipped(cv):
        for s in (-1, 1): cv.shape([(s * 5, 6), (s * 9, 22), (s * 27, 26), (s * 37, 14), (s * 24, 4)], '#ffffff', 3); cv.put(cv.mask(ellipse((s * 18, 13), 6)), INK); cv.brush([(s * 1, 12), (s * 18, 27), (s * 43, 34)], 7.5)
        cv.brush([(-36, -18), (0, -24), (36, -18)], 11, INK, taper=(.1, .1)); [cv.brush([(k * 7, -17 - 5 * np.cos(k * .3)), (k * 7, -26 - 0 * k)], 3.4, '#ffd84a', taper=(0, 0)) for k in range(-4, 5)]

    @f.over
    def ink(t): two(t, .11, .165, zipped, 'foam', .07)
    return f


if __name__ == '__main__': IT[sys.argv[1]]().main()

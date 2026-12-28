"""BOTTOM BOUNCER: an old brass diving suit that works the door of the sea floor. A copper helmet with a grille and one eye behind it, a chest like a boiler, legs that are far too short, a red carpet rope for a belt.
Slow and proud of it. In front everything is armor; the red hot hose at his back is what keeps him upright: cut it and he whizzes about like a balloon. Left hand an anchor, right hand a harpoon gun."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))                                                    # noqa: E401,E702
from _f5 import *                                                                                                                 # noqa: F401,F403

f = Foe('bottombouncer', 'BOTTOM BOUNCER', 'You are not getting in. You are not getting up either.', floor=FLOOR, size=2.3, radius=.72, height=2.3, tex=2048, pen=.0085, accent='#ff3a24', stats=dict(hp=360, speed=1.1), stride=1.0, aim='head', aimLimit=(40, 18), outline=1.1, pitch=8)
f.bone('root', None, (0, 0, 0)); f.bone('hips', 'root', (0, .66, 0)); f.bone('body', 'hips', (0, .80, 0)); f.bone('head', 'body', (0, 1.62, .06)); f.bone('visor', 'head', (0, 2.02, .22)); f.bone('tank', 'body', (0, 1.30, -.46)); f.bone('hose0', 'tank', (.14, 1.62, -.62)); f.bone('hose1', 'hose0', (.26, 1.86, -.50)); f.bone('spray', 'hose0', (.14, 1.62, -.62))
SL, EL, HL = V3(-.60, 1.44, .02), V3(-.88, 1.10, .04), V3(-.90, .80, .20)
for s, q in ((-1, 'L'), (1, 'R')):
    m = V3(-s, 1, 1); f.bone('arm' + q, 'body', SL * m); f.bone('fore' + q, 'arm' + q, EL * m); f.bone('hand' + q, 'fore' + q, HL * m); f.bone('foot' + q, 'root', (s * .25, .16, .02))
f.bone('gun', 'handR', (.90, .72, .30)); f.bone('spear', 'gun', (.90, .74, .62)); f.bone('anchor', 'handL', (-.90, .72, .26)); f.bone('rope0', 'hips', (-.22, .60, .44)); f.bone('rope1', 'rope0', (-.24, .40, .48))

# ---- the suit: canvas with a brass collar; the chest is a boiler
S = Sculpt(res=.0165, zone='canvas', bone='body')
S.add(ell((0, 1.18, .0), (.60, .46, .47))).add(ell((0, 1.40, -.02), (.62, .28, .42)), .10).add(ell((0, .86, .03), (.46, .28, .41)), .12).add(ell((0, .66, .0), (.40, .20, .34)), .10, 'canvas', 'hips')
S.groove(plane((0, 1, 0), 1.02), .010, .012)
f.sculpt('torso', S, tris=1300, weights=lambda V: (lambda k: dict(hips=1 - k, body=k))(ss(.66, .88, V[:, 1])), contact=.6, wobble=.05)
f.add('collar', turned([(.30, 1.50), (.60, 1.44), (.66, 1.47), (.655, 1.53), (.50, 1.600), (.42, 1.640), (.42, 1.68), (.30, 1.70)], 26, scale=(1, 1, .82)), 'brass', 'body', line=1.1, contact=.5)
f.add('bolts', same([turned([(0, 0), (.034, 0), (.034, .018), (.020, .034), (0, .036)], 7, at=(np.sin(a) * .57, 1.545, np.cos(a) * .57 * .82), R=look(V3(np.sin(a) * .35, 1, np.cos(a) * .3))) for a in np.arange(10) / 10 * TAU + .314]), 'steel', 'body', line=.6, contact=.4)
f.add('plate', plate([(-.27, .20), (.27, .20), (.30, .06), (.20, -.22), (0, -.30), (-.20, -.22), (-.30, .06)], .05, .014, at=(0, 1.18, .455), deg=(-6, 0, 0), dome=.05), 'brass', 'body', line=1., contact=.6, dens=1.1)
f.add('hang', links([(-.30, 1.42, .47), (-.18, 1.30, .54), (0, 1.25, .56), (.18, 1.30, .54), (.30, 1.42, .47)], .085, .012, 4, 7), 'gold', 'body', line=.5, contact=.3)

# ---- the helmet: a copper ball with a round door in front, a grille, one eye; small side windows; a horn of a valve on top
S = Sculpt(res=.0135, zone='copper', bone='head')
S.add(ell((0, 1.985, .03), (.330, .335, .320))).add(cyl((0, 1.70, .04), .30, .12, .02), .05).cut(cyl((0, 1.99, .32), .205, .30, 0, (90, 0, 0)), .01, 'dark').welt(plane((1, 0, 0), 0), .010, .014).groove(plane((0, 1, 0), 1.80), .008, .010)
f.sculpt('helmet', S, tris=900, weights='head', contact=.6, dens=1.2)
f.add('door', ring((0, 1.99, .335), .218, .036, 22, 7, (90, 0, 0), sq=1.2), 'brass', 'head', line=1., contact=.4, dens=1.2)
f.add('grille', merge(*[pipe([(x, 1.99 - np.sqrt(.212 ** 2 - x * x), .345), (x * 1.05, 1.99, .392), (x, 1.99 + np.sqrt(.212 ** 2 - x * x), .345)], .0125, 5, 6, cap='flat') for x in (-.150, -.075, .075, .150)]), 'brass', 'head', line=.7, contact=.3)
f.eye('eyeM', (0, 1.99, .165), .182, 'head', deg=(0, 0, 0), flat=.85, iris='#ff3a4a', pupil=.40, irisr=.60, white='#fff6d8', lid='#6a4ad0', lidopen=56, lidtilt=0, low='#6a4ad0', lowopen=70, glow=1., veins=6, n=16, dens=1.3, both=False)
for n in ('eyeM', 'lidM', 'lowM'): f.get(n).contact = 0
f.coats_['eyeM'].ao = 0; f.coats_['eyeM'].shade = rgb('#ffd890'); f.coats_['lidM'].ao = .2; f.coats_['lowM'].ao = .2; f.coats_['lidM'].glow = f.coats_['lowM'].glow = .35
f.add('portL', turned([(.0, -.03), (.115, -.03), (.125, .015), (.105, .045), (.085, .030), (0, .022)], 14, at=(-.300, 2.00, .06), axis=(-1, .06, .22), zones=['brass'] * 4 + ['glass']), 'brass', 'head', line=.9, contact=.5); f.mirror('portL')
f.add('ears', merge(*[pipe([(s * .36, 1.92 + y, .115), (s * .41, 1.93 + y, .125)], .012, 4, 2, cap='flat') for s in (-1, 1) for y in (0,)]), 'steel', 'head', line=.4)
f.add('valve', merge(turned([(0, 0), (.070, 0), (.075, .03), (.045, .05), (.045, .10), (.095, .12), (.100, .15), (.0, .165)], 12, at=(0, 2.295, .0)), pipe([(0, 2.42, -.02), (0, 2.45, -.02)], .03, 6, 2, cap='flat')), 'brass', 'head', line=.9, contact=.5)
f.add('brow', pipe([(-.215, 2.155, .335), (-.10, 2.215, .395), (.10, 2.215, .395), (.215, 2.155, .335)], [.022, .040, .040, .022], 6, 9, flat=.7), 'copper', 'visor', line=.9, contact=.5)

# ---- arms with rubber rings, lead boots
f.add('armL', pipe([SL + (.10, .02, 0), SL, (SL + EL) / 2 + (-.04, .0, 0), EL, (EL + HL) / 2 + (-.02, 0, .0), HL + (0, .04, -.02)], [.200, .225, .205, .180, .175, .140], 11, 13, cap='flat'), 'canvas', Chain(['armL', 'foreL'], tuple(HL), .7), line=1., contact=.5, wobble=.05); f.mirror('armL')
f.add('padL', turned([(0, .13), (.10, .115), (.20, .06), (.245, -.01), (.235, -.035), (.18, -.03)] [::-1], 14, at=SL + (-.02, .07, 0), R=look(V3(-.45, .9, .05))), 'copper', 'armL', line=1., contact=.5); f.mirror('padL')
f.add('ringsL', [ring(EL + (.0, .0, 0), .176, .030, 14, 5, deg=(6, 0, 30)), ring(HL + (0, .06, -.03), .150, .036, 14, 5, deg=(28, 0, 4))], 'rubber', Chain(['armL', 'foreL'], tuple(HL), .7), line=.8, contact=.4); f.mirror('ringsL')
G = Sculpt(res=.0135, zone='glove', bone='handL'); G.add(box(HL + (.0, -.06, .055), (.085, .085, .110), .055)).add(cone(HL + (.075, .0, .09), HL + (.095, -.06, .19), .050, .044), .03)
for i, x in enumerate((-.060, .0, .060)): G.add(tube([HL + (x - .02, -.06, .15), HL + (x - .02, -.11, .215), HL + (x - .01, -.17, .150), HL + (x, -.155, .07)], [.046, .050, .046, .040], 9), .010)
f.sculpt('handL', G, tris=420, weights='handL', contact=.5); f.mirror('handL')
f.add('legL', pipe([(-.20, .70, 0), (-.24, .50, .01), (-.25, .30, .02), (-.25, .20, .02)], [.215, .225, .205, .195], 11, 7, cap='flat'), 'canvas', Chain(['hips', 'footL'], (-.25, 0, .02), .9), line=1., contact=.5); f.mirror('legL')
f.add('kneeL', ring((-.248, .305, .02), .200, .028, 14, 5), 'rubber', 'footL', line=.8, contact=.4); f.mirror('kneeL')
B_ = Sculpt(res=.0145, zone='boot', bone='footL'); B_.add(box((-.25, .16, .02), (.150, .12, .17), .075)).add(ell((-.255, .125, .22), (.180, .135, .200)), .05).add(box((-.253, .035, .09), (.185, .035, .285), .03), .008, 'lead').keep(plane((0, -1, 0), 0), .004)
f.sculpt('bootL', B_, tris=480, weights='footL', contact=.5); f.mirror('bootL'); f.add('toeL', turned([(.0, .10), (.10, .085), (.165, .03), (.185, -.03), (.150, -.035)][::-1], 12, at=(-.255, .135, .285), axis=(0, .35, 1), scale=(1, 1, 1)), 'brass', 'footL', line=.9, contact=.5); f.mirror('toeL')

# ---- the belt: red rope with brass hooks, one end hangs
f.add('belt', pipe([(np.sin(a) * .445, .735 - .06 * np.cos(a) ** 2, np.cos(a) * .405) for a in np.arange(18) / 18 * TAU], .058, 7, 26, closed=True), 'velvet', 'hips', line=1., contact=.6); f.add('ropeE', pipe([(-.20, .67, .400), (-.22, .56, .46), (-.24, .42, .475), (-.235, .30, .47)], [.050, .055, .056, .052], 7, 7), 'velvet', Chain(['hips', 'rope0', 'rope1'], (-.235, .26, .47), .7), line=.9, contact=.4)
f.add('hooks', [turned([(0, -.06), (.05, -.06), (.072, -.02), (.05, .03), (.066, .05), (0, .06)], 10, at=(-.235, .255, .47)), rounded((.15, .13, .07), .02, at=(-.19, .690, .415), deg=(0, -18, 0))], 'gold', lambda V: dict(rope1=1 - ss(.45, .5, V[:, 1]), hips=ss(.45, .5, V[:, 1])), line=.8, contact=.4)

# ---- the back: tank and the hot hose
f.add('tank', turned([(0, .84), (.13, .86), (.215, .92), (.225, .98), (.225, 1.50), (.205, 1.57), (.11, 1.64), (.075, 1.65), (.075, 1.70), (0, 1.71)], 16, at=(0, 0, -.60)), 'tank', 'tank', line=1.1, contact=.5)
f.add('straps', [ring((0, y, -.60), .232, .020, 16, 5, sq=.6) for y in (1.04, 1.42)], 'brass', 'tank', line=.7, contact=.4); f.add('gauge', turned([(0, 0), (.085, 0), (.092, .02), (.075, .04), (.068, .028), (0, .028)], 14, at=(0, 1.24, -.82), axis=(0, 0, -1), zones=['gold'] * 4 + ['dial']), 'gold', 'tank', line=.7, contact=.4)
HO = [(.0, 1.68, -.60), (.05, 1.80, -.68), (.19, 1.90, -.66), (.30, 1.96, -.50), (.30, 2.00, -.30), (.215, 2.02, -.18)]
f.add('hose', pipe(HO, .062, 9, 20, shape=None), 'hot', Chain(['tank', 'hose0', 'hose1', 'head'], HO[-1], .8), line=1., contact=.3, wobble=lambda V: .35 * np.exp(-((V[:, 1] - 1.9) / .1) ** 2)); f.add('nuts', [turned([(.0, -.03), (.09, -.03), (.09, .03), (0, .03)], 6, at=HO[0]), turned([(.0, -.03), (.09, -.03), (.09, .03), (0, .03)], 6, at=HO[-1], axis=(1, -.2, -1.2))], 'gold', lambda V: dict(tank=(V[:, 2] < -.45) * 1., head=(V[:, 2] >= -.45) * 1.), line=.8, contact=.3)
f.add('spray', same([horn((np.sin(a) * .05, 1.76, -.68 + np.cos(a) * .05), (np.sin(a) * .26, 2.15 + .1 * np.cos(a * 2), -1.02 + np.cos(a) * .20), .085, (0, .05, 0), 6, 4, 1., 1.1) for a in np.arange(5) / 5 * TAU]), 'foam', 'spray', line=.6, contact=0); ghost(f, 'spray')

# ---- harpoon gun and anchor
GUN = V3(.90, .72, .30)
f.add('gunB', merge(pipe([GUN + (0, .06, -.42), GUN + (0, .06, .40)], [.075, .070], 9, 3).zoned('brass'), rounded((.09, .20, .26), .03, at=GUN + (0, -.02, -.28), deg=(12, 0, 0)).zoned('wood'), rounded((.055, .19, .08), .02, at=GUN + (0, -.06, .02), deg=(-14, 0, 0)).zoned('wood'), ring(GUN + (0, .06, .40), .078, .022, 12, 5, (90, 0, 0)).zoned('gold'), rounded((.045, .07, .10), .012, at=GUN + (0, .15, .0)).zoned('steel')), 'brass', 'gun', line=.9, contact=.4)
f.add('drum', turned([(0, -.085), (.125, -.085), (.125, -.06), (.085, -.055), (.085, .055), (.125, .06), (.125, .085), (0, .085)], 12, at=GUN + (0, -.01, .22), axis=(1, 0, 0), zones=['gold', 'gold', 'velvet', 'velvet', 'velvet', 'gold', 'gold']), 'gold', 'gun', line=.8, contact=.4)
f.add('spear', merge(pipe([GUN + (0, .06, .10), GUN + (0, .06, .72)], .026, 6, 2, cap='flat').zoned('steel'), horn(GUN + (0, .06, .70), GUN + (0, .06, .96), .075, n=4, rows=3, power=1.).zoned('hot2'), horn(GUN + (0, .09, .74), GUN + (0, .20, .60), .030, n=4, rows=3).zoned('steel'), horn(GUN + (0, .03, .74), GUN + (0, -.08, .60), .030, n=4, rows=3).zoned('steel')), 'steel', 'spear', line=.8, contact=.3)
A0 = V3(-.90, .72, .26); f.add('anchor', merge(pipe([A0 + (0, .06, -.30), A0 + (0, .02, .62)], [.050, .062], 8, 3), pipe([A0 + (-.20, .05, -.12), A0 + (.20, .05, -.12)], .044, 7, 3), pipe([A0 + (-.36, .10, .34), A0 + (-.27, .05, .54), A0 + (0, .02, .66), A0 + (.27, .05, .54), A0 + (.36, .10, .34)], [.030, .058, .074, .058, .030], 8, 11), ring(A0 + (0, .07, -.40), .095, .027, 12, 5, (0, 0, 90)), *[plate([(-.10, 0), (0, .19), (.10, 0), (0, .035)], .05, .012, at=A0 + (s * .35, .09, .30), deg=(-90, s * 24, 0)).flip().flip() for s in (-1, 1)]), 'iron', 'anchor', line=1., contact=.4)

f.coat('canvas', '#ff9a3a', shade='#8a2a5a', hi='#ffe0a0', rim='#ff5a9a', grime=.25, scuff=.3, shine=.04, dots=.8); f.coat('brass', '#ffd03a', shade='#a84a24', hi='#fffbc8', shine=.55, scuff=.4, grime=.1, glow=.06); f.coat('copper', '#f0703a', shade='#7a1f4a', hi='#ffd8a8', rim='#3ad8c8', shine=.45, scuff=.4, grime=.1); f.coat('dark', '#2a1450', shade='#160a30', ao=.4, grime=0, light=0); f.coat('steel', '#dbe6fa', shade='#5a629a', shine=.7, grime=0); f.coat('glass', '#5affe0', shade='#1a7ab0', hi='#ffffff', shine=.7, glow=.5, grime=0, ao=.2)
f.coat('gold', '#ffe03a', shade='#c86a1a', hi='#ffffd0', shine=.7, grime=0, glow=.12); f.coat('rubber', '#3a2a78', shade='#1a0f48', hi='#8a78e0', shine=.25, grime=0); f.coat('glove', '#5a3ac8', shade='#28127a', hi='#a890ff', grime=.1, shine=.12); f.coat('boot', '#4a34a8', shade='#22105e', hi='#9a88f0', grime=.3, shine=.12); f.coat('lead', '#a0a8d0', shade='#4a4a88', shine=.3, grime=.4)
f.coat('velvet', '#ff2445', shade='#8a0538', hi='#ff9aa0', grime=0, scuff=0, shine=.08, glow=.12); f.coat('tank', '#22b8c0', shade='#154a88', hi='#b0fff0', shine=.35, scuff=.5, grime=.15); f.coat('dial', '#fffbe8', shade='#c8a0d8', glow=.3, grime=0); hot(f, 'hot'); hot(f, 'hot2'); f.coat('foam', '#ffffff', shade='#a8f0ff', glow=.9, ao=0, grime=0, scuff=0, line=.4); f.coat('wood', '#c8622a', shade='#6a1f3a', grime=.1, shine=.1); f.coat('iron', '#6a78c0', shade='#2a2468', hi='#c0d0ff', shine=.35, scuff=.8, grime=.1)


@f.under
def pattern(t):
    P = t.P; t.fill(t.at('velvet') * t.bands(P[:, 1] * .8 + np.arctan2(P[:, 0], P[:, 2]) * .35 + P[:, 0] * .3, .085, .22), '#ff6a5a'); h = t.at('hot'); s, d, a = t.along(HO); t.fill(h * t.bands(s, .070, .34), '#ffb03a')
    b = t.at('tank'); t.fill(b * t.edge(np.abs(P[:, 1] - 1.24) - .055), '#fff0d0'); t.fill(b * t.edge(np.abs(P[:, 1] - 1.24) - .030), '#ff5a3a')
    c = t.at('canvas'); [t.fill(c * t.edge(np.linalg.norm(P - q, axis=1) - r) * .9, col) for q, r, col in ((V3(-.42, 1.08, .32), .10, '#ffd03a'), (V3(.36, .92, .30), .085, '#3ad8c8'))]


@f.over
def ink(t):
    t.stitch([(-.50, .99, .28), (-.36, 1.01, .40), (-.30, 1.12, .44)], w=.007, color='#fff0d0', on='canvas'); t.stitch([(.28, .86, .36), (.42, .84, .24), (.45, .96, .24)], w=.007, color='#fff0d0', on='canvas'); t.stitch([(0, 1.50, -.42), (0, 1.0, -.46), (0, .78, -.38)], w=.007, color='#fff0d0', on='canvas')

    def badge(cv):                                                                                                               # a crossed-out swimmer: nobody gets in
        cv.put(cv.mask(ellipse((0, 0), 34, 34)), '#fff6e0'); cv.put(cv.mask(ellipse((14, 10), 7, 7)), INK); cv.brush([(-24, -6), (-8, 2), (6, 0), (16, -8)], 6); cv.brush([(-26, -18), (-14, -12), (0, -18), (14, -12), (26, -18)], 3.4)
        cv.brush([(np.sin(a) * 36, np.cos(a) * 36) for a in np.linspace(0, TAU, 40)], 6, '#ff2445'); cv.brush([(-25, 25), (25, -25)], 6, '#ff2445', taper=(0, 0))
    t.decal((0, 1.17, .50), (0, .08, 1), .36, badge, on='brass', depth=.12)
    [t.stroke([(s * .30, 1.80 + .02 * k, .10 + .02 * k), (s * .335, 1.86 + .02 * k, -.02)], .006, '#7a1f4a', on='copper') for s in (-1, 1) for k in range(2)]


# ---- moves: heavy, everything arrives late
FO = [(['rope0', 'rope1'], 2.2, .3, .8), (['hose0', 'hose1'], 3.5, .3, .5), (['tank'], 4., .35, .25)]
def fits(p, k=0.): p.size('spray', max(k, .01)); return p                                                                         # noqa: E302
def lids(p, a, b=0.): p.rot('lidM', a); p.rot('lowM', -b); return p


def stand(p, u=0., k=1.):                                                                                                         # a gorilla's rest: arms out, weight on both boots
    fits(p); p.rot('armL', -8 + 2 * wave(u, 1, -.1) * k, 0, 10); p.rot('armR', -14 + 2 * wave(u, 1, -.05) * k, 0, -8); p.rot('foreR', -24); p.rot('foreL', -16); p.rot('handR', 28); p.rot('handL', 18); return p


def breathe(p, u): p.move('hips', y=-.012 + .012 * wave(u, 1)); p.size('body', 1 + .010 * wave(u, 1, .1), 1 + .016 * wave(u, 1, .1), 1 + .014 * wave(u, 1, .1)); return p


def look_(p, u): a = np.sign(wave(u, 1)) * abs(wave(u, 1)) ** .4; p.rot('eyeM', 0, 26 * a); p.rot('head', 0, 9 * wave(u, 1, -.04)); return p
f.clip('idle', 2.8, loop=True, fn=lambda p, t, u: (stand(p, u), breathe(p, u), look_(p, u), blink(p, u, .48, .54, 60, ('lidM',)), p.rot('body', 0, 0, 1.5 * wave(u, 1, .2))), follow=FO)


def walk(p, t, u):
    stand(p, u, 0); walkfeet(p, u, 1.0, .20, .60, 22); w = np.cos(TAU * (u - .05)); p.move('hips', x=-.075 * w, y=-.035 + .035 * abs(wave(u, 1, -.05))); p.rot('hips', 3, 9 * wave(u, 1, .08), 5 * w); p.rot('body', 5, -14 * wave(u, 1, .08), -9 * w); p.rot('head', -4, 6 * wave(u, 1, .08), 5 * w); p.rot('armL', 16 * wave(u, 1, .1), 0, 6); p.rot('armR', -12 * wave(u, 1, .1), 0, -4); lids(p, 6)


f.clip('walk', 1.6, loop=True, fn=walk, events=[(.02, 'step'), (.82, 'step')], follow=FO); also(f, move='walk')


def swing(p, t, u):                                                                                                               # the anchor goes round once behind him and comes down in front
    a = key(t, (0, 0), (.34, 1, 'back'), (.40, 1), (.55, -1, 'in'), (.70, -1.05), (1.2, 0)); k = max(a, 0); d = max(-a, 0); r = 1 - max(k, d); fits(p); stand(p, 0, 0); p.rot('hips', -4 * k + 6 * d, 16 * k * -1 + 14 * d); p.rot('body', -14 * k + 26 * d, -34 * k + 34 * d, 6 * k); p.rot('head', 8 * k - 14 * d, 26 * k - 24 * d); p.move('hips', y=.02 * k - .10 * d, z=-.06 * k + .16 * d)
    p.rot('armL', -150 * k - 62 * d, 0, -30 * k + 6 * d); p.rot('foreL', -34 * k - 6 * d); p.rot('handL', -10 * k + 22 * d); p.rot('armR', 24 * k - 10 * d, 0, 10 * k); p.move('footR', z=-.10 * k); p.move('footL', z=.24 * d + .05 * bump(t, .38, .55), y=.16 * bump(t, .36, .56)); lids(p, -10 * k - 10 * d + 24 * bump(t, .7, 1.1)); p.move('visor', y=.02 * k); p.squash('body', 1 + .05 * k - .08 * bump(t, .50, .72))


f.clip('swing', 1.2, fn=swing, events=dict(strike=.55, land=.56), follow=FO)


def aimpose(p, k, j=0.):
    """The gun arm level and straight ahead, the other hand steadies."""
    stand(p, 0, 0); p.rot('armR', -46 * k, 0, 14 * k); p.rot('foreR', -14 * k); p.rot('handR', 32 * k + j); p.rot('body', 4 * k, 0, 0); p.rot('hips', 0, -16 * k); p.rot('head', 4 * k, 14 * k, -8 * k); p.move('footR', z=-.16 * k); p.move('footL', z=.12 * k); p.move('hips', y=-.06 * k); p.rot('armL', -34 * k, 0, 16 * k); p.rot('foreL', -30 * k); return p


def gunlevel(p, k):
    if k > .02: M = p.world()[0][p.sk.i('gun')]; from foekit_anim import _ortho; W = _ortho(M); v = lerp(W @ V3(0, 0, 1), V3(-.10, .02, 1), k); u_ = lerp(W @ V3(0, 1, 0), V3(0, 1, 0), k); p.face('gun', turnto((0, 0, 1), (0, 1, 0), v / np.linalg.norm(v), u_))
    return p


def aim(p, t, u): k = key(t, (0, 0), (.10, -.12), (.38, 1, 'back'), (.8, 1)); aimpose(p, k, 3 * tremble(t, .4, .5, .8, 10)); lids(p, 34 * max(k, 0), 26 * max(k, 0)); p.rot('eyeM', 0, 0); p.move('visor', y=-.03 * k); gunlevel(p, np.clip(k, 0, 1)); p.move('spear', z=-.05 * ramp(t, .5, .8))
f.clip('aim', .8, fn=aim, follow=FO)


def harpoon(p, t, u):
    r = key(t, (.10, 0), (.15, 0), (.22, 1, 'out'), (.60, 0)); aimpose(p, 1); lids(p, 34 - 60 * r, 26 - 26 * r); p.rot('body', -16 * r, 12 * r); p.move('hips', z=-.10 * r); p.rot('armR', -18 * r); p.move('spear', z=0 if t < .15 else 0); p.size('spear', 1 if t < .16 else .01); gunlevel(p, 1); p.rot('head', -10 * r)


f.clip('harpoon', .8, fn=harpoon, events=dict(fire=.15), follow=FO)


def reel(p, t, u):                                                                                                                # both hands haul: gun back, gun back
    aimpose(p, 1); w = wave(u, 1); p.size('spear', .01); p.rot('body', -14 + 9 * w, 10 * w); p.rot('armR', 12 * w); p.rot('foreR', -16 * w); p.move('hips', z=-.14 + .05 * w, y=-.05); p.rot('armL', -30 - 18 * wave(u, 1, .5), 0, 24); p.rot('foreL', -46 - 26 * wave(u, 1, .5)); p.rot('head', 8, 0, 5 * w); lids(p, -8, 0); p.move('footL', z=.16); gunlevel(p, 1)


f.clip('reel', .8, loop=True, fn=reel, follow=FO)


def stagger(p, t, u):                                                                                                             # hose hit: he paws at his back and cannot reach it
    stand(p, 0, 0); fits(p, .34 + .10 * wave(u, 5)); w = wave(u, 1); p.rot('hips', 0, 14 * w, 8 * wave(u, 1, .25)); p.rot('body', 12 + 6 * wave(u, 2), 22 * w, 10 * wave(u, 1, .25)); p.rot('head', -6, 40 * wave(u, 1, .06), 0); p.move('hips', x=.10 * wave(u, 1, .25), y=-.05); p.rot('armL', 62 + 10 * wave(u, 4), 0, -26); p.rot('foreL', 34 + 14 * wave(u, 4)); p.rot('armR', 40 + 10 * wave(u, 4, .3), 0, 30); p.rot('foreR', 20 * wave(u, 4)); lids(p, -18, 0); spin_eyes(p, u, 20, 1, ('eyeM',))
    for q, ph in (('footL', 0.), ('footR', .5)): z, y, on = stride(u, .24, .12, .6, ph); p.move(q, z=z, y=y)
    p.rot('hose0', 0, 0, 14 * wave(u, 4)); p.rot('hose1', 16 * wave(u, 4, .2))


f.clip('stagger', 1.2, loop=True, fn=stagger, follow=FO[:1] + FO[2:])


def whizz(p, t, u):                                                                                                               # a balloon with the knot open: swollen, limbs trailing, foam out of the back
    fits(p, 1.15 + .25 * wave(u, 3)); k = 1.0; q = .72; p.move('hips', y=.35); p.size('body', 1.22 + .05 * wave(u, 6), 1.16 - .05 * wave(u, 6), 1.24); p.size('head', .84); p.rot('root', 0, 0, 0)
    for i in ('armL', 'armR'): s = -1 if i[-1] == 'L' else 1; p.rot(i, 30 + 16 * wave(u, 3, .2 * s), 0, s * (56 + 12 * wave(u, 2, .3 * s))); p.size(i, .88)
    for n, s in (('footL', -1), ('footR', 1)): p.move(n, x=s * .10, y=.24 + .08 * wave(u, 3, .25 * s), z=-.22 + .10 * wave(u, 2, .25 * s)); p.rot(n, 46 + 14 * wave(u, 3, .2 * s), 0, s * 16)
    p.rot('head', -14 + 6 * wave(u, 3), 18 * wave(u, 2)); spin_eyes(p, u, 24, 3, ('eyeM',)); lids(p, -22, -6); M = rot((0, 360 * u, 0)) @ rot((34 * 1., 0, 14 * wave(u, 1))); c = V3(0, 1.30, 0); p.turn('root', M); p.move('root', *(c - M @ c)); p.rot('rope0', 40 * wave(u, 3)); p.rot('hose0', -30 + 20 * wave(u, 4)); p.rot('hose1', 30 * wave(u, 4, .2))


f.clip('whizz', .8, loop=True, fn=whizz, floor=None)
f.clip('spawn', 1.2, fn=lambda p, t, u: (stand(p, 0, 0), p.move('root', y=key(t, (0, 2.4), (.42, 0, 'in'), (1.2, 0))), p.squash('body', key(t, (0, 1.06), (.42, 1.06), (.50, .80, 'out'), (.72, 1.06), (1.2, 1))), p.move('hips', y=key(t, (.42, 0), (.50, -.20, 'out'), (.8, .01), (1.2, 0))), p.rot('armL', -30 * bump(t, 0, .9), 0, -44 * bump(t, 0, .8)), p.rot('armR', -10 * bump(t, 0, .9), 0, 44 * bump(t, 0, .8)), p.rot('head', 22 * bump(t, .40, .8)), lids(p, 50 * bump(t, .40, .8))), events=dict(land=.42), follow=FO)
f.clip('hurt', .25, fn=lambda p, t, u: (stand(p, 0, 0), p.rot('body', -9 * hit(u), 6 * hit(u)), p.rot('head', -12 * hit(u), 0, 10 * hit(u)), p.move('hips', z=-.05 * hit(u)), lids(p, 56 * hit(u), 20 * hit(u)), p.rot('armL', -14 * hit(u)), p.rot('armR', -14 * hit(u))), follow=FO)
f.clip('stun', 1.6, loop=True, fn=lambda p, t, u: (stand(p, u), p.rot('hips', 0, 0, 5 * wave(u, 1)), p.rot('body', 12 + 5 * wave(u, 1, .2), 0, 10 * wave(u, 1, .1)), p.rot('head', 14 * wave(u, 1, .3), 0, 18 * wave(u, 1, .05)), p.move('hips', x=.07 * wave(u, 1), y=-.05), spin_eyes(p, u, 26, 1, ('eyeM',)), lids(p, 16, 10), p.rot('armL', 18, 0, 8), p.rot('armR', 14, 0, -8)), follow=FO)


def taunt(p, t, u):                                                                                                               # arms crossed is not possible, so he points at the badge and shakes his head
    k = key(t, (0, 0), (.28, 1, 'back'), (1.15, 1), (1.5, 0)); stand(p, 0, 0); p.rot('body', -8 * k); p.rot('armL', -30 * k, 0, 22 * k); p.rot('foreL', -74 * k, 40 * k); p.rot('handL', 10 * k); p.rot('head', 4 * k, 26 * np.sin(TAU * (t - .3) * 2.2) * k * (t > .3)); lids(p, 26 * k, 10 * k); p.move('visor', y=.02 * k); p.rot('armR', 12 * k, 0, 16 * k); p.squash('body', 1 + .04 * k)


f.clip('taunt', 1.5, fn=taunt, follow=FO)


def die(p, t, u):                                                                                                                 # the air goes out: he folds from the top, the helmet comes down last and shuts its eye
    k = key(t, (0, 0), (.16, -.12, 'out'), (.75, 1, 'in'), (.86, .90), (1.0, 1)); stand(p, 0, 0); fits(p, .8 * bump(t, .0, .6)); w = max(k, 0); q = 1 - .52 * w if k > 0 else 1.05; g = 1 + .16 * w                                       # no turning below a squashed bone: that would shear
    p.move('hips', y=-.50 * w, z=-.06 * w); p.rot('hips', 9 * w, 0, 10 * w); p.size('body', g, q, g); p.size('head', 1 / g, 1 / q, 1 / g); p.move('head', y=-.16 * w, z=.10 * w); p.size('tank', 1 / g, 1 / q, 1 / g); p.move('tank', y=-.30 * w, z=-.10 * w)
    for a, s in (('armL', -1), ('armR', 1)): p.size(a, 1 / g, 1 / q, 1 / g); p.move(a, y=.10 * w)
    lids(p, -20 * (1 - w) + 74 * ramp(t, .85, 1.1), 40 * ramp(t, .85, 1.1)); [(p.rot(n, 0, s * 26 * w), p.move(n, x=s * .10 * w)) for n, s in (('footL', -1), ('footR', 1))]


f.clip('die', 1.4, fn=die, events=dict(land=.75), follow=FO)
f.hit('body', 'box', (1.24, .96, .80), (0, .42, .08), 'armor'); f.hit('head', 'sphere', .36, (0, .37, .03), 'armor'); f.hit('hose0', 'sphere', .26, (.05, .12, -.02), 'weak'); f.hit('tank', 'capsule', (.25, .90), (0, -.02, -.14), 'weak'); f.hit('armL', 'capsule', (.26, 1.1), (-.24, -.30, .16)); f.hit('armR', 'capsule', (.26, 1.1), (.24, -.30, .30)); f.hit('hips', 'box', (.95, .42, .80), (0, -.06, .02)); f.hit('root', 'box', (.95, .52, .72), (0, .26, .10))
f.point('mouth', 'head', (0, 1.99, .40), model=True); f.point('grille', 'head', (0, 1.99, .40), model=True); f.point('hose', 'hose0', (.17, 1.86, -.66), model=True); f.point('muzzle', 'gun', (.90, .78, 1.0), model=True)

if __name__ == '__main__': f.main()

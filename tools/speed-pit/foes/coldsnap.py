"""COLD SNAP: the fridge from the back of the walk-in, forty years without a defrost. Fruit magnets for eyes, a freezer for a head, icicles for teeth, cooling pipes for arms. Slow, cold, and it does not like being opened. Hit: a clang and some snow comes down."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))                                   # noqa: E401,E702
from foekit import *                                                                                                              # noqa: F401,F403
from foes._f2a import *                                                                                                           # noqa: F401,F403
import numpy as np

DX = -1.75                                                                                                                        # in the bind pose the door stands beside the case, so that the inside is painted in the open; the stance puts it back
f = Foe('coldsnap', 'COLD SNAP', 'Keeps everything. Forgives nothing.', floor=2, size=2.8, radius=.80, height=2.8, tex=2048, pen=.0095, accent='#ff5a1f', stats=dict(hp=850, speed=1.7), stride=1.0, stance='door x%.3f' % -DX, aim='head', aimLimit=(26, 14), outline=.95, pitch=7)
HX, HZ = .600, .430; SH, EL, HA = np.array([-.700, 1.700, .0]), np.array([-1.000, 1.300, .06]), np.array([-1.020, .860, .22])       # hinge; shoulder, elbow, fist (left)
f.bone('root', None, (0, 0, 0)); f.bone('body', 'root', (0, .55, 0)); f.bone('head', 'body', (0, 2.00, -.30)); f.bone('door', 'body', (HX + DX, 1.26, HZ)); f.bone('paper', 'door', (DX + .10, 1.66, HZ + .12)); f.bone('lamp', 'body', (0, 1.850, .12))
for k in range(3): f.bone('c%d' % k, 'body', (-.27 + .27 * k, .690, .24))
for s, S_ in ((-1, 'L'), (1, 'R')):
    m = np.array([-s, 1, 1]); f.bone('arm' + S_, 'body', SH * m); f.bone('fore' + S_, 'arm' + S_, EL * m); f.bone('fist' + S_, 'fore' + S_, HA * m); f.bone('eye' + S_, 'head', (s * .255, 2.360 if s < 0 else 2.345, .470)); f.bone('pup' + S_, 'eye' + S_, (s * .225, 2.345, .515)); f.bone('brow' + S_, 'head', (s * .260, 2.540, .490))
    f.bone('leg' + S_, 'body', (s * .330, .560, 0)); f.bone('shin' + S_, 'leg' + S_, (s * .345, .360, .055)); f.bone('foot' + S_, 'shin' + S_, (s * .345, .150, .0))

# ---- the case: enamel, a cave with a lamp in it
S = Sculpt(res=.0205, zone='enamel', bone='body')
S.add(box((0, 1.235, -.02), (.620, .715, .450), .085)).cut(box((0, 1.245, .12), (.485, .595, .380), .05), .012, 'inside')
S.disp(lambda P: .022 * (noise(P, 2.6, 1, 3) - .5) * ss(.38, .20, P[:, 2]))
S.cut(ell((-.68, 1.05, .10), (.09, .17, .20)), .05).cut(ell((.66, .75, -.15), (.07, .15, .18)), .05)                              # dents
for y in (.62, .665, .71): S.groove(box((0, y, -.02), (.8, .008, .6), .004).at((0, -.045, 0)), .010, .010)
f.sculpt('case', S, tris=1750, weights='body')

zz = [(x, y, -.545) for k, y in enumerate(np.linspace(.78, 1.80, 8)) for x in ((-.43, -.37, .37, .43) if k % 2 else (.43, .37, -.37, -.43))]; f.add('coil', pipe(zz, .024, 4, 40, cap='flat'), 'copper', 'body', line=.6, contact=.7); f.add('grid', merge(*[rounded((.030, 1.16, .020), .004, at=(x, 1.29, -.505)) for x in (-.27, 0, .27)], rounded((.44, .16, .12), .03, at=(0, .665, -.50))), 'hose', 'body', line=.7)

# ---- shelves, leftovers, the lamp
rack = lambda y: merge(*[pipe([(x, y, -.22), (x, y, .33)], .011, 4, 2, cap='flat', smooth=False) for x in np.linspace(-.40, .40, 6)], pipe([(-.475, y, .335), (.475, y, .335)], .017, 5, 2, cap='flat', smooth=False))                # noqa: E731
f.add('racks', merge(rack(1.13), rack(1.47)), 'chrome', 'body', line=.55, contact=.4)
f.add('milk', turned([(0, 1.145), (.075, 1.145), (.080, 1.165), (.080, 1.33), (.040, 1.385), (.036, 1.43), (.048, 1.435), (.048, 1.455), (0, 1.46)], 10, at=(-.30, 0, .15)), 'milk', 'body', line=.7); f.add('pud', merge(turned([(0, 1.145), (.12, 1.145), (.15, 1.165), (.13, 1.170), (.0, 1.170)], 12, at=(.24, 0, .15)).zoned('milk'), turned([(.125, 1.170), (.120, 1.20), (.095, 1.30), (.0, 1.315)], 11, at=(.24, 0, .15), shape=lambda a, y: 1 + .07 * np.cos(a * 11)).zoned('jelly')), 'jelly', 'body', line=.7)
f.add('lampbase', turned([(0, 1.848), (.085, 1.848), (.075, 1.800), (.055, 1.775), (0, 1.775)][::-1], 10, at=(0, 0, .12)), 'chrome', 'lamp', line=.7); f.add('lamp', turned([(0, 1.470), (.060, 1.480), (.112, 1.530), (.125, 1.595), (.105, 1.665), (.062, 1.735), (.055, 1.785), (0, 1.79)], 14, at=(0, 0, .12)), 'lamp', 'lamp', line=.7, contact=0, glow=1.)
f.add('cage', merge(*[pipe([(np.cos(a) * .070, 1.79, .12 + np.sin(a) * .070), (np.cos(a) * .160, 1.64, .12 + np.sin(a) * .160), (np.cos(a) * .125, 1.485, .12 + np.sin(a) * .125), (0, 1.440, .12)], .009, 4, 6) for a in (np.arange(4) / 4 * TAU + .78)]), 'chrome', 'lamp', line=.45, contact=0)

# ---- the door, with everything a door collects
D = np.array([DX, 0, 0]); S = Sculpt(res=.0205, zone='enamel', bone='door')
S.add(box((DX, 1.258, HZ + .055), (.612, .665, .055), .045)).cut(box((DX, 1.258, HZ - .03), (.500, .555, .060), .03), .008, 'inside')
S.add(box((DX, 1.258, HZ + .112), (.640, .030, .012), .008), .004, 'band'); S.cut(ell((DX + .33, .92, HZ + .20), (.17, .13, .105)), .04); S.disp(lambda P: .010 * (noise(P, 3.0, 1, 7) - .5))
f.sculpt('door', S, tris=950, weights='door')
f.add('handle', merge(pipe([(DX - .485, 1.40, HZ + .115), (DX - .485, 1.42, HZ + .200), (DX - .485, 1.60, HZ + .225), (DX - .485, 1.78, HZ + .200), (DX - .485, 1.80, HZ + .115)], [.030, .034, .040, .034, .030], 8, 11), *[rounded((.100, .100, .030), .012, at=(DX - .485, y, HZ + .118)) for y in (1.40, 1.80)]), 'chrome', 'door', line=.8)
f.add('doorrack', merge(*[rounded((.93, .085, .020), .006, at=(DX, y, HZ - .115)) for y in (.88, 1.36)], *[rounded((.93, .014, .110), .005, at=(DX, y - .045, HZ - .065)) for y in (.88, 1.36)]), 'band', 'door', line=.6, contact=.5)
f.add('eggs', same([globe((DX + x, 1.415, HZ - .060), (.050, .064, .050), 8, 6, (90, 0, 0)) for x in (-.36, -.24, -.12, .12, .36)]), 'milk', 'door', line=.6, contact=.6); f.add('sauce', turned([(0, .845), (.060, .845), (.064, .86), (.064, 1.02), (.030, 1.08), (.012, 1.15), (0, 1.155)], 9, at=(DX + .25, 0, HZ - .06)), 'ketchup', 'door', line=.6, contact=.6)
f.add('paper', sheet(lambda u, v: np.stack([DX + .10 + (u - .5) * .42 + .02 * v, 1.68 - v * .335, HZ + .128 + .030 * v ** 2 + .016 * np.sin(u * 5 + 1) * v], 1), 4, 4, .008), 'paper', 'paper', wobble=.5, line=.5, contact=0); f.add('pin', turned([(0, -.006), (.036, -.006), (.036, .014), (.026, .026), (0, .030)], 10, axis=(0, 0, 1)).at((DX + .10, 1.655, HZ + .140)), 'tomato', 'paper', line=.6, contact=.5)

# ---- the freezer is the head: a mouth where the two do not meet any more
S = Sculpt(res=.0205, zone='enamel', bone='head')
S.add(box((0, 2.350, -.01), (.632, .345, .462), .125)).cut(box((0, 2.00, .30), (.52, .040, .30), .03), .02, 'maw'); S.groove(extrude((0, 2.350, .0), [(x * .555, y * .275) for x, y in [(-1, -.8), (-.93, -1), (.93, -1), (1, -.8), (1, .8), (.93, 1), (-.93, 1), (-1, .8)]], .60, .01), .012, .010)
S.disp(lambda P: .018 * (noise(P, 2.8, 1, 13) - .5)); S.cut(ell((.52, 2.60, .44), (.15, .12, .12)), .04)
f.sculpt('head', S, tris=1050, weights='head')
rng = np.random.default_rng(12); ice = lambda x, y, z, h, r: horn((x, y, z), (x + rng.uniform(-.01, .01), y - h, z + rng.uniform(-.01, .01)), r, (.006, 0, .01), 6, 4, 1., .75)                                               # noqa: E731
f.add('teeth', [ice(x, 2.045, .405, h, r) for x, h, r in [(-.47, .12, .036), (-.37, .20, .045), (-.26, .14, .038), (-.16, .23, .048), (-.05, .15, .038), (.06, .24, .050), (.17, .15, .040), (.28, .21, .047), (.38, .13, .038), (.47, .17, .040)]], 'ice', 'head', line=.7, contact=0)
f.add('teethlow', [ice(x, 1.925, .385, -h, r) for x, h, r in [(-.42, .13, .040), (-.31, .09, .034), (-.10, .10, .036), (.0, .13, .040), (.115, .09, .034), (.225, .12, .038), (.43, .12, .040)]], 'ice', 'body', line=.7, contact=0)
S = Sculpt(res=.0215, zone='snow', bone='head')                                                                                   # forty winters on top
S.add(ell((0, 2.690, -.03), (.560, .085, .410)))
for x, z, r in [(-.36, .20, .17), (-.05, .30, .19), (.30, .18, .20), (.42, -.12, .16), (-.45, -.10, .17), (.05, -.20, .20), (-.20, -.05, .20)]: S.add(ell((x, 2.700, z), (r, r * .62, r)), .05)
for x, h in [(-.47, .24), (-.33, .10), (-.12, .13), (.05, .10), (.33, .16), (.49, .25)]: S.add(cone((x, 2.660, .410), (x * 1.01, 2.660 - h, .480), .060, .020), .035)
for z, h, s in [(.22, .30, -1), (-.05, .18, -1), (-.25, .26, -1), (.18, .22, 1), (-.10, .32, 1), (-.30, .16, 1)]: S.add(cone((s * .575, 2.650, z), (s * .650, 2.650 - h, z), .060, .020), .035)
S.disp(lambda P: .012 * (noise(P, 9, 2, 5) - .5)); f.sculpt('snow', S, tris=1050, weights='head', line=.9)

# ---- magnets: an orange, a kiwi, a banana, a horseshoe
EL_, ER_ = np.array([-.255, 2.360, .455]), np.array([.255, 2.345, .455])
f.add('eyeL', turned([(0, -.02), (.150, -.02), (.162, .0), (.162, .022), (.148, .040), (0, .046)], 20, axis=(0, 0, 1), edge=60).at(EL_), 'orange', 'eyeL', line=.9, dens=1.5); f.add('eyeR', turned([(0, -.02), (.118, -.02), (.130, .0), (.130, .022), (.116, .040), (0, .046)], 18, axis=(0, 0, 1), edge=60).at(ER_), 'kiwi', 'eyeR', line=.9, dens=1.5)
for c, S_, r in ((EL_ + (.030, -.012, .066), 'L', .056), (ER_ + (-.030, .0, .066), 'R', .046)): f.add('pup' + S_, turned([(0, -.012), (r, -.012), (r * 1.02, .006), (r * .7, .022), (0, .028)], 12, axis=(0, 0, 1), edge=120).at(c), 'pupil', 'pup' + S_, line=.6, contact=0, dens=1.4)
f.add('browL', pipe([(-.455, 2.585, .475), (-.400, 2.615, .492), (-.270, 2.590, .500), (-.140, 2.510, .500), (-.075, 2.435, .490)], [.014, .038, .050, .040, .015], 6, 11, flat=.75, up=(0, 1, 0)), 'banana', 'browL', line=.9, contact=0)
f.add('browR', pipe([(.105, 2.405, .490), (.085, 2.480, .495), (.150, 2.560, .500), (.330, 2.600, .500), (.420, 2.560, .495), (.440, 2.490, .490)], .036, 4, 15, up=(0, 0, 1), twist=0, cap='flat').at(), 'magnet', 'browR', line=.9, contact=0)

# ---- arms: cooling pipes from its own back; fists: two blocks it froze to
f.add('armL', merge(turned([(0, -.075), (.135, -.075), (.150, -.05), (.150, .05), (.120, .085), (0, .09)], 12, axis=(-1, 0, 0)).at(SH + (.03, 0, 0)).zoned('chrome'), *[pipe([SH + (0, dy, dz), SH + (-.14, dy * .8, dz), (SH + EL) / 2 + (-.05, dy * .5 + .02, dz), EL + (.0, .02, dz * .8)], .043, 6, 7) for dy, dz in ((.055, .055), (-.045, -.005), (.055, -.065))]), 'copper', Chain(['armL', 'foreL'], tuple(EL + (0, -.12, 0)), .55), line=.8, contact=.5)
f.add('foreL', merge(pipe([EL + (0, .05, 0), EL, HA + (0, .12, 0)], [.050, .062, .062], 7, 4).zoned('hose'), spring(EL + (0, .02, 0), HA + (0, .17, 0), .083, .026, 4.2, 5, 34)), 'copper', 'foreL', line=.8, contact=.5)
f.add('cuffL', turned([(0, .13), (.115, .13), (.130, .15), (.130, .20), (.110, .22), (0, .22)], 12).at(HA), 'chrome', 'fistL', line=.8)
S = Sculpt(res=.0205, zone='ice', bone='fistL'); c = HA + (0, -.045, .03); S.add(box(c, (.200, .185, .200), .034, (6, 12, 4)))
for k, (dx, dy) in enumerate([(-.12, -.11), (.0, -.13), (.12, -.11)]): S.add(box(c + (dx, dy, .150), (.058, .070, .090), .018, (8, dx * 60, 5 * k)), .010)
S.add(box(c + (.185, .02, .085), (.055, .062, .105), .018, (0, -14, 0)), .010); S.disp(lambda P: .012 * (noise(P, 7, 2, 3) - .5)); f.sculpt('fistL', S, tris=560, weights='fistL', contact=.4); f.mirror('armL', 'foreL', 'cuffL', 'fistL')

# ---- short legs on lion's feet
f.add('legL', merge(pipe([(-.330, .62, 0), (-.340, .42, .045), (-.345, .30, .045), (-.345, .15, .0)], [.120, .105, .092, .080], 10, 6)), 'chrome', lambda V: (lambda k: dict(legL=1 - k, shinL=k))(ss(.42, .32, V[:, 1])), line=.85, contact=.6)
S = Sculpt(res=.0195, zone='chrome', bone='footL'); S.add(ell((-.345, .135, -.01), (.140, .125, .145))).add(ell((-.345, .075, .04), (.165, .075, .165)), .03)
for dx in (-.105, 0, .105): S.add(ell((-.345 + dx, .078, .175 - abs(dx) * .35), (.052, .066, .085)), .012).add(cone((-.345 + dx * 1.05, .060, .235 - abs(dx) * .35), (-.345 + dx * 1.1, .018, .285 - abs(dx) * .4), .030, .010), .006, 'claw')
S.keep(plane((0, -1, 0), 0), .008); f.sculpt('footL', S, tris=520, weights='footL', line=.85); f.mirror('legL', 'footL')

# ---- three lodgers, only seen while they jump
f.add('cubes', same([merge(rounded((.170, .170, .170), .026, (0, k * 14 - 12, 0), at=(-.27 + .27 * k, .780, .24)), *[pipe([(-.27 + .27 * k + s * .045, .705, .24), (-.27 + .27 * k + s * .050, .650, .25)], .014, 4, 2, cap='flat') for s in (-1, 1)]) for k in range(3)]), 'cube', lambda V: {'c%d' % k: (np.abs(V[:, 0] + .27 - .27 * k) < .134).astype(float) for k in range(3)}, line=.6, contact=0)

# ---- colors
f.coat('enamel', '#8fe0e6', shade='#2f7f9c', hi='#f2ffff', shine=.55, light=1., dots=.8, grime=.6, scuff=.5); f.coat('inside', '#d8f6ff', shade='#5a9ac8', light=.2, grime=.2, scuff=0, dots=.6, glow=.12); f.coat('band', '#fff6e0', shade='#a99ac8', hi='#ffffff', shine=.5, light=.7, grime=.3); f.coat('chrome', '#cfe0ea', shade='#4e6a8a', hi='#ffffff', shine=.9, light=.9, grime=.2, scuff=.3)
f.coat('lamp', '#ff7a1f', shade='#ff3a1a', hi='#fff0a0', shine=.9, glow=1., light=.4, dots=0, ao=0, grime=0, scuff=0, crease=0); f.coat('milk', '#fffaf0', shade='#a9a4d8', shine=.6, light=.4, grime=0, scuff=0); f.coat('jelly', '#8ae03a', shade='#2a8a4a', hi='#eaffb0', shine=.9, light=.6, grime=0, scuff=0); f.coat('ketchup', '#ee2a24', shade='#8f0c20', shine=.8, grime=0, scuff=0)
f.coat('maw', '#1a3a5a', shade='#0a1a34', light=0, grime=0, scuff=0, glow=.1); f.coat('ice', '#a8f2ff', shade='#4aa6e0', hi='#ffffff', shine=.9, light=1., dots=.6, glow=.18, grime=0, scuff=0, crease=.4); f.coat('snow', '#ffffff', shade='#8fb8ea', shine=.1, light=.3, dots=.7, grime=0, scuff=0, crease=.4)
f.coat('orange', '#ff9a1f', shade='#d8501a', crease=0, ao=.3, shine=.5, light=.3, dots=.2, glow=.3, grime=0, scuff=0); f.coat('kiwi', '#8ed63a', shade='#3a8a2a', crease=0, ao=.3, shine=.5, light=.3, dots=.2, glow=.3, grime=0, scuff=0); f.coat('pupil', '#17101f', shade='#0a0610', hi='#ffffff', shine=1., light=0, dots=0, grime=0, scuff=0); f.coat('banana', '#ffdf2e', shade='#d98a14', hi='#fffbc8', shine=.5, light=.8, grime=0, scuff=.1); f.coat('magnet', '#ee2a2a', shade='#8f1024', hi='#ffb0a0', shine=.7, light=.7, grime=0, scuff=.2)
f.coat('copper', '#ff9558', shade='#a03420', hi='#fff0c8', shine=.85, light=.9, grime=.2, scuff=.2); f.coat('hose', '#2a3a4a', shade='#101824', shine=.3, grime=0); f.coat('claw', '#fff2d0', shade='#b89070', shine=.4, grime=.3); f.coat('paper', '#fffdf4', shade='#c8c0e0', light=0, dots=.3, grime=.1, scuff=0); f.coat('tomato', '#ff3a24', shade='#a81420', hi='#ffc0a0', shine=.8, grime=0, scuff=0); f.coat('cube', '#a8f2ff', shade='#4aa6e0', hi='#ffffff', shine=.9, light=1., glow=.25, grime=0, scuff=0)


def disc(t, name, c): L = t.P - c; return t.at(name) * (t.N[:, 2] > .5), np.hypot(L[:, 0], L[:, 1]), np.arctan2(L[:, 1], L[:, 0])


def fruit(t, k=9.):
    """Two slices of fruit; k = how far out (the second time only the middle, over the ink the pupils and brows left there)."""
    m, r, a = disc(t, 'orange', EL_); m = m * (r < .138 * k); t.fill(m, '#ff9a1f'); t.fill(m * t.edge(r - .146), '#fff0c0'); w = np.abs(np.mod(a / TAU * 9, 1) - .5) * TAU / 9 * r; t.fill(m * t.edge(r - .134) * t.edge(-(r - .022)) * t.edge(.0055 - (TAU / 18 * r - w)), '#ff9a1f'); t.fill(m * t.edge(r - .134) * t.edge(-(r - .022)) * t.edge(.0055 - (TAU / 18 * r - w)) * ss(.55, .6, t.noise(40, 1, 3)), '#ffbe4a')
    m, r, a = disc(t, 'kiwi', ER_); m = m * (r < .108 * k); t.fill(m, '#8ed63a'); t.fill(m * t.edge(-(r - .119)), '#8a5a2a'); t.fill(m * t.edge(r - .062 - .006 * np.sin(a * 13)), '#d8f58a'); t.fill(m * t.edge(r - .036), '#fffbe0'); s = np.hypot((np.mod(a / TAU * 15, 1) - .5) * TAU / 15 * .072, (r - .072) * .55); t.fill(m * t.edge(s - .0062), '#1a1420')


@f.under
def wear(t):
    x, y, z = t.P.T; e = t.at('enamel'); n = t.noise(3.5, 3, 2); low = np.where(x < DX / 2, y - .60, y - .52)
    t.fill(e * (y < 1.250), '#35a9bd'); t.fill(e * (x > DX / 2) * (np.abs(y - 1.258) < .022), '#fff6e0'); r = ss(.30, .0, low) * .55 + n; t.fill(e * ss(.88, .93, r), '#e08a3a'); t.fill(e * ss(.95, .99, r), '#a8481c'); t.fill(e * ss(1.06, 1.10, r), '#6a2414')                                              # rust from below
    q = t.noise(11, 2, 7); t.fill(e * ss(.79, .81, q), '#c86a2a'); t.fill(e * ss(.835, .85, q), '#7a2c18')                                                                                                                                              # and in spots
    f_ = ss(1.98, 2.10, y) * ss(2.44, 2.70, y + .28 * t.noise(7, 3, 5)) + ss(1.80, 1.96, y + .18 * t.noise(7, 3, 6)) * (y < 1.97); t.fill(e * np.clip(f_, 0, 1) * .9, '#f4ffff')                                                                             # frost from above
    i = t.at('inside'); t.fill(i * ss(.52, .58, t.noise(8, 3, 9) + .25 * ss(.95, .66, y)), '#ffffff'); t.fill(i * ss(.55, .0, np.hypot(x, y - 1.6)) * (x > DX / 2) * .75, '#ffd9a0')                                                                                   # lamplight on the back wall
    fruit(t)
    b = t.at('banana'); t.fill(b * ss(.028, .012, np.minimum(np.hypot(x + .455, y - 2.585), np.hypot(x + .075, y - 2.435))), '#5a3214'); t.fill(b * ss(.76, .78, t.noise(26, 1, 5)), '#a86a1a'); g = t.at('magnet'); t.fill(g * ((y < 2.475) & (x < .12) | (y < 2.525) & (x > .40)), '#e8f0f6')
    p = t.at('ice', 'cube'); t.fill(p * ss(.60, .63, t.noise(6, 3, 4)), '#d4fbff'); v = np.abs(t.noise(5, 2, 15) - .5); t.fill(p * t.edge(v * .16 - .0045), '#ffffff')


@f.over
def print_(t):
    fruit(t, 1.); g = t.at('lamp'); t.fill(g * ss(.55, .95, t.N[:, 2]) * (t.P[:, 1] < 1.72), '#ffb63a'); t.fill(g * ss(.86, .99, t.N[:, 2]) * (t.P[:, 1] < 1.68), '#fff2b0')
    def child(cv):                                                                                                                # what the family looked like, by the youngest: sun, house, and the fridge, holding hands
        cv.put(cv.mask(ellipse((-33, 24), 8)), '#ffc21a')
        for a in np.linspace(0, TAU, 9)[:-1]: cv.brush([(-33 + 11 * np.cos(a), 24 + 11 * np.sin(a)), (-33 + 16 * np.cos(a), 24 + 16 * np.sin(a))], 1.6, '#ff9a1a')
        cv.brush([(-46, -29), (-20, -31), (0, -29), (24, -31), (46, -29)], 3, '#4ab84a')
        cv.shape([(4, -27), (33, -28), (32, 27), (3, 26)], '#6fdcf0', 1.7, smooth=False); cv.brush([(4, 9), (32, 8)], 1.5, '#2a5ab8')
        for x_ in (12, 24): cv.put(cv.mask(ellipse((x_, 18), 2.8)), '#2a2a5a')
        cv.brush([(9, 3), (17, -3), (27, 2)], 1.9, '#e02a3a')
        c = '#e02a8a'; cv.put(cv.mask(ellipse((-17, 5), 7)), '#ffb890'); cv.put(cv.mask([(-17, -1), (-26, -17), (-8, -17)]), c); cv.brush([(-20, -17), (-21, -27)], 1.7, c); cv.brush([(-14, -17), (-13, -27)], 1.7, c); cv.brush([(-19, -6), (-31, -1)], 1.7, c); cv.brush([(-15, -6), (4, -6)], 1.7, c); cv.brush([(-21, 3), (-17, 0), (-13, 3)], 1.1, '#2a2a5a')
        for x_ in (-20, -14): cv.put(cv.mask(ellipse((x_, 7), 1.2)), '#2a2a5a')
        for u_ in (-1, 1): cv.put(cv.mask(ellipse((40 + 2.4 * u_, 9), 3.2)), '#ff4a5a')
        cv.put(cv.mask([(34.8, 8), (45.2, 8), (40, 0)]), '#ff4a5a')
    t.decal((DX + .11, 1.505, HZ + .14), (0, 0, 1), (.400, .290), child, on='paper', depth=.10)

    def flower(cv):                                                                                                               # a sticker from better days
        for a in np.arange(6) / 6 * TAU: cv.put(cv.mask(ellipse((26 * np.cos(a), 26 * np.sin(a)), 19)), '#ffffff')
        for a in np.arange(6) / 6 * TAU: cv.put(cv.mask(ellipse((25 * np.cos(a), 25 * np.sin(a)), 15)), '#ff7ab8')
        cv.put(cv.mask(ellipse((0, 0), 15)), '#ffd21a')
    t.decal((DX - .22, .88, HZ + .11), (0, 0, 1), .125, flower, on='enamel', depth=.06); t.decal((DX + .06, .77, HZ + .11), (0, 0, 1), .075, flower, up=(.5, 1, 0), on='enamel', depth=.06); t.decal((.625, 1.45, .10), (1, 0, 0), .150, flower, on='enamel', depth=.08)

    def face(cv):
        for s in (-1, 1): cv.put(cv.mask(ellipse((s * 34, 14), 13)), '#ffffff'); cv.put(cv.mask(ellipse((s * 32, 12), 6)), INK)
        cv.brush([(-26, -26), (0, -38), (26, -26)], 6, INK)
    for k in range(3): t.decal((-.27 + .27 * k, .785, .33), (np.sin(np.radians(k * 14 - 12)), 0, 1), .075, face, on='cube', depth=.06)
    for a, b_, w in [((-.30, 1.10), (-.12, 1.22), .010), ((.10, 1.02), (.34, 1.10), .009), ((-.44, 2.20), (-.30, 2.13), .008), ((.40, 2.18), (.52, 2.24), .008)]:                                                                                        # scratches with bare metal in them
        o = DX if a[1] < 2 else 0; zz = HZ + .11 if a[1] < 2 else .45; t.stroke([(a[0] + o, a[1], zz), (b_[0] + o, b_[1], zz)], w, '#2f7f9c', on='enamel', depth=8); t.stroke([(a[0] + o, a[1] - .008, zz), (b_[0] + o, b_[1] - .008, zz)], w * .5, '#f2ffff', on='enamel', depth=8)


# ---- rig helpers
V3 = lambda *v: np.array(v, float)                                                                                                # noqa: E731
IL, IR = V3(-1.02, .92, .26), V3(1.02, .92, .26); CUBES = ['c0', 'c1', 'c2']; SW = [(['paper'], 3., .4)]


def stand(p, L=IL, R=IR, F=None, turn=(0, 0, 0, 0), cubes=False):
    """Feet on the floor, fists where they are told (body space). turn: pitch and roll of either fist."""
    if not cubes: vanish(p, *CUBES)
    F = F or ((0, 0, 0, 0), (0, 0, 0, 0))
    for S_, s, q in (('L', -1, F[0]), ('R', 1, F[1])): p.c[p.sk.i('foot' + S_), :2] += (q[3], s * 8); p.ik('leg' + S_, 'shin' + S_, 'foot' + S_, (s * .345 + q[0], .150 + q[1], q[2]), (0, 0, 1))
    for k, (S_, s, h) in enumerate((('L', -1, L), ('R', 1, R))): p.ik('arm' + S_, 'fore' + S_, 'fist' + S_, p.where('body', h), (s * .9, .2, -.6), flat=False); p.rot('fist' + S_, turn[2 * k], 0, turn[2 * k + 1])
    return p


look_ = lambda p, x, y: p.move('pupL', x, y).move('pupR', x * .8, y * .8)                                                          # noqa: E731
blink = lambda p, k: p.size('eyeL', 1, 1 - .88 * k, 1).size('eyeR', 1, 1 - .88 * k, 1)                                              # noqa: E731
door = lambda p, d: p.rot('door', 0, d)                                                                                            # noqa: E731
GAPE = lambda p, d: p.rot('head', -d)                                                                                              # noqa: E731


def idle(p, t, u):
    """Hums. Now and then the compressor starts and everything in it shakes."""
    h = bump(u, .55, .85); j = h * np.sin(t * TAU * 9); p.move('body', y=-.012 + .010 * wave(u)).rot('body', .6 * wave(u, 1, .1), 0, .7 * wave(u, 1, .3) + .55 * j).rot('head', 1.0 * wave(u, 1, .15), 3 * wave(u, 1, .3), -.8 * j); door(p, .7 * abs(j)); GAPE(p, 3 + 1.2 * wave(u, 1, .4)); look_(p, .040 * float(key(u, (0, 0), (.10, 0), (.16, 1), (.34, 1), (.40, -1), (.55, -1), (.62, 0), (1, 0))), 0); blink(p, bump(u, .36, .43)); p.rot('browL', 0, 0, 5 * h).rot('browR', 0, 0, -5 * h)
    stand(p, IL + (0, .02 * wave(u, 1, .1), .03 * wave(u, 1, .2)), IR + (0, .02 * wave(u, 1, .3), .03 * wave(u, 1, .5)), turn=(6 * wave(u, 1, .1), 0, 6 * wave(u, 1, .3), 0))


f.clip('idle', 2.4, loop=True, fn=idle, follow=SW)


def stomp(p, t, u):
    """Moves like a fridge being walked across a kitchen: tip, turn, thump."""
    F = []
    for s, ph in ((-1, 0.), (1, .5)): z, y, on = stride(u, 1.0, .20, .56, ph); F.append((0, y, z, 0 if on else -12))
    a = wave(u, 1, .02); th = bump(u, .98 - 1, .12) + bump(u, .48, .62) + bump(u, .98, 1.12); p.move('body', x=.050 * a * -1, y=-.030 + .030 * abs(wave(u, 1, .02)) - .025 * th).rot('body', 5, 9 * wave(u, 1, .27), 7.5 * a).rot('head', 2 - 3 * th, -6 * wave(u, 1, .27), -4 * a); GAPE(p, 4 + 5 * th); door(p, 4 * th); p.move('lamp', x=.02 * a)
    stand(p, IL + (-.04, .10 * th, .30 * wave(u, 1, .75)), IR + (.04, .10 * th, .30 * wave(u, 1, .25)), F, (-20 * wave(u, 1, .75), 0, -20 * wave(u, 1, .25), 0))


f.clip('move', .8, loop=True, fn=stomp, events=[(.02, 'step'), (.42, 'step')], follow=SW)


def deliver(p, t, u):
    """Dropped off by nobody. The floor will need tiles."""
    k = float(key(t, (0, 0.), (.32, 1., 'in'))); q = float(key(t, (.32, 0.), (.38, 1., 'out'), (.56, -.25), (.72, .12), (.86, 0.))); p.move('root', y=1.9 * (1 - k)); p.move('body', y=-.17 * max(q, 0) + .03 * max(-q, 0)).squash('body', 1 - .07 * q); door(p, 46 * bump(t, .33, .72)); GAPE(p, 3 + 22 * bump(t, .32, .62)); p.rot('body', 0, 0, 3 * bump(t, .5, .8)); look_(p, 0, -.05 * (1 - k)); fall = 1 - k; r = ramp(t, .62, 1.05)
    F = ((0, .0, .04, 25 * fall), (0, .0, -.04, 25 * fall)); g = p.c[p.sk.i('root'), 4]; F = tuple((a, b + g - .10 * min(1, fall * 4), c, d) for a, b, c, d in F); up = min(1., fall * 3); w = 1 - r; stand(p, IL + V3(-.18, .62, .05) * up * w + V3(-.12, -.18, .10) * max(q, 0), IR + V3(.18, .62, .05) * up * w + V3(.12, -.18, .10) * max(q, 0), F)


f.clip('spawn', 1.15, fn=deliver, events=dict(land=.32), follow=SW)


def clang(p, t, u): q = bump(t, -.05, .25) * (t > 0); p.rot('body', -4 * q, 5 * q, 0).rot('head', -7 * q, 0, 5 * q).move('head', y=.02 * q); door(p, 7 * q); blink(p, .7 * q); p.move('browL', y=.03 * q).move('browR', y=.03 * q); stand(p, IL + V3(-.06, .10, -.05) * q, IR + V3(.06, .10, -.05) * q)


f.clip('hurt', .25, fn=clang)


def dizzy(p, t, u):
    """The door swings, the magnets slide."""
    s = wave(u); p.move('body', y=-.05).rot('body', 4 * wave(u, 1, .25), 0, 6 * s).rot('head', 6 * wave(u, 1, .2) - 6, 0, 8 * wave(u, 1, -.1)); door(p, 40 + 26 * wave(u, 1, .1)); p.rot('lamp', 14 * wave(u, 1, .3), 0, 20 * wave(u, 1, -.15))
    for S_, a in (('L', 0), ('R', .45)): p.move('pup' + S_, .062 * wave(u, 2, a), .062 * wave(u, 2, a + .25)).rot('eye' + S_, 0, 0, 20 * wave(u, 1, a)); p.rot('brow' + S_, 0, 0, 18 * wave(u, 1, a)).move('brow' + S_, y=-.02 + .02 * wave(u, 1, a))
    stand(p, V3(-.96, .74, .22) + (.06 * s, 0, .05 * wave(u, 1, .2)), V3(.96, .74, .22) + (.06 * s, 0, .05 * wave(u, 1, .2)), ((-.06, 0, .06, 0), (.06, 0, -.06, 0)))


f.clip('stun', 1.8, loop=True, fn=dizzy, follow=SW)


def wake(p, t, u):
    """Shakes the snow off and beats its door like a gorilla."""
    k = ramp(t, 0, .22) * ramp(t, 1.5, 1.22); bL, bR = bump(t, .30, .48) + bump(t, .66, .84), bump(t, .48, .66) + bump(t, .84, 1.02); th = bump(t, .40, .50) + bump(t, .58, .68) + bump(t, .76, .86) + bump(t, .94, 1.04); p.move('body', y=.03 * k - .02 * th).rot('body', -9 * k, 5 * (bL - bR), 0); GAPE(p, 3 + 19 * k); p.rot('head', 0, 0, 5 * k * np.sin(t * 34) * ramp(t, .42, .20)); door(p, 5 * th); p.rot('browL', 0, 0, 7 * k).rot('browR', 0, 0, -7 * k)
    stand(p, IL * (1 - k) + (V3(-.78, 1.34, .78) * (1 - bL) + V3(-.34, 1.42, .74) * bL) * k, IR * (1 - k) + (V3(.78, 1.34, .78) * (1 - bR) + V3(.34, 1.42, .74) * bR) * k, turn=(-60 * k, 0, -60 * k, 0))


f.clip('taunt', 1.5, fn=wake, events=[(.42, 'step'), (.60, 'step'), (.78, 'step'), (.96, 'step')], follow=SW)


def doze(p, t, u):
    """An honest fridge: down on its feet, arms behind its back, magnets that happen to look at you."""
    p.move('body', y=-.30 + .002 * wave(u, 24) * ss(.3, .4, np.array(u)) * ss(.8, .7, np.array(u))); p.rot('browL', 0, 0, -22).rot('browR', 0, 0, 22).move('browL', y=.06).move('browR', y=.05); look_(p, .02, 0); p.move('head', y=-.045)
    stand(p, F=((.06, 0, .02, 0), (-.06, 0, .02, 0))); vanish(p, 'armL', 'armR')


f.clip('sleep', 2.4, loop=True, fn=doze)


def timber(p, t, u):
    """Rocks once, twice, and goes over on its back. The light stays on a little longer."""
    a = 9 * bump(t, .0, .30); c = float(key(t, (.26, 0.), (.82, 1., 'in'), (.92, .955, 'out'), (1.02, 1., 'in'))); p.rot('root', a * (t < .3) - 88 * c).move('root', y=.46 * np.sin(np.radians(88 * c)) * 1.0, z=-.44 * (1 - np.cos(np.radians(88 * c)))); door(p, 118 * float(key(t, (.78, 0.), (1.15, 1., 'back')))); GAPE(p, 3 + 20 * bump(t, .7, 1.1) + 12 * ramp(t, .9, 1.2)); w = ramp(t, .80, 1.15); p.rot('browL', 0, 0, -26 * w).rot('browR', 0, 0, 26 * w); p.move('pupL', .05 * w, .06 * w).move('pupR', -.05 * w, .05 * w)
    vanish(p, *CUBES); fl = ramp(t, .2, .5) * ramp(t, .95, .8); g = 10 * bump(t, .82, 1.05)
    for S_, s in (('L', -1), ('R', 1)): p.rot('arm' + S_, -120 * fl - 14 * w, 0, -s * (30 * fl + 22 * w)).rot('fore' + S_, -16 * w); p.rot('leg' + S_, 26 * fl - g, 0, 0).rot('foot' + S_, 26 * w)
    p.size('lamp', 1 - .25 * w * (np.sin(t * 40) > 0) * (t < 1.3))


f.clip('die', 1.4, fn=timber, events=dict(land=.82), floor='above', follow=SW)


# ---- the slam
UL, UR = V3(-1.02, 2.56, .30), V3(1.02, 2.56, .30); DL, DR = V3(-.32, .50, 1.18), V3(.32, .50, 1.18)


def rear(p, t, u):
    k = float(key(t, (0, 0.), (.12, -.12), (.46, 1., 'back'))); tr = np.sin(t * 46) * ramp(t, .5, .56) * ramp(t, .8, .72); p.move('body', y=.04 * k, z=-.10 * k).rot('body', -13 * k, 0, .9 * tr); GAPE(p, 3 + 22 * k); p.rot('browL', 0, 0, 8 * k).rot('browR', 0, 0, -8 * k); door(p, 6 * k + 3 * abs(tr)); kk = max(k, 0)
    stand(p, IL * (1 - k) + UL * k + V3(-.42, 0, .20) * bump(kk, 0, 1), IR * (1 - k) + UR * k + V3(.42, 0, .20) * bump(kk, 0, 1), ((-.03 * kk, 0, .10 * kk, 0), (.03 * kk, 0, -.10 * kk, 0)), (-100 * kk, 0, -100 * kk, 0))


f.clip('tell_slam', .85, fn=rear, follow=SW)


def slam(p, t, u):
    a = float(key(t, (0, 0.), (.13, 1., 'in'))); r = ramp(t, .48, .98); w = a * (1 - r); g = 1 - a; b = bump(t, .13, .30); p.move('root', z=.36 * w).move('body', y=.04 * g - .30 * w + .03 * b, z=-.10 * g + .16 * w).rot('body', -13 * g + 27 * w - 2 * b); GAPE(p, 3 + 22 * g - 2 * w + 14 * b); p.rot('head', -16 * w); door(p, 6 * g + 22 * b); p.rot('browL', 0, 0, 8 * (g + w)).rot('browR', 0, 0, -8 * (g + w))
    stand(p, UL * g + DL * w + IL * r + V3(-.10, 0, .55) * bump(a, .1, 1) * (t < .14), UR * g + DR * w + IR * r + V3(.10, 0, .55) * bump(a, .1, 1) * (t < .14), ((-.03, .05 * bump(r, .1, .9), .10 * g + .30 * w, 0), (.03, 0, -.10 * g - .02 * w, 14 * w)), (-100 * g - 12 * w, 0, -100 * g - 12 * w, 0))


f.clip('do_slam', 1.05, fn=slam, events=dict(strike=.13), follow=SW)


# ---- the wind. The code plays do_gust at 0.4 of its speed and holds it for 2.6 s
OPEN = 122; WIDE_L, WIDE_R = V3(-1.30, 1.86, .30), V3(1.30, 1.86, .30); LOWL, LOWR = V3(-1.16, .62, .10), V3(1.16, .62, .10)


def draw(p, t, u, cubes=False):
    """Breathes in through every crack; the door can hardly hold it."""
    k = float(key(t, (0, 0.), (.40, 1., 'back'))); tr = np.sin(t * 52) * ramp(t, .36, .5) * ramp(t, .85, .78); j = np.sin(t * 90) * k * ramp(t, .85, .78); p.move('body', y=.05 * k, z=-.08 * k).size('body', 1 + .06 * k, 1 + .02 * k, 1 + .05 * k).rot('body', -10 * k, 0, 1.0 * tr); GAPE(p, 3 + 2 * k); p.rot('head', 0, 0, 1.2 * tr); door(p, 9 * k + 5 * abs(j)); p.move('browL', y=.05 * k).move('browR', y=.05 * k); look_(p, 0, -.05 * k); p.size('lamp', 1 + .1 * k)
    stand(p, IL * (1 - k) + WIDE_L * k, IR * (1 - k) + WIDE_R * k, ((-.05 * k, 0, 0, 0), (.05 * k, 0, 0, 0)), (-70 * k, 0, -70 * k, 0))


f.clip('tell_gust', .9, fn=draw, follow=SW)


def gust(p, t, u):
    a = float(key(t, (0, 0.), (.055, 1., 'snap'))); g = 1 - a; e = ramp(t, .90, 1.04); b = 1 - e; n = np.sin(t * TAU * 11) * a * b; m = np.sin(t * TAU * 7 + 1) * a * b; p.move('body', y=.05 * g - .10 * a, z=-.08 * g + .10 * a * b).size('body', 1 + .06 * g, 1 + .02 * g, 1 + .05 * g).rot('body', -10 * g + 9 * a * b, 1.2 * m, .9 * n); GAPE(p, 5 * g + 26 * a * b + 9 * e + 2 * n); door(p, 9 * g + OPEN * a - 5 * (1 + m) * a - 12 * e); p.rot('paper', -40 * a * b + 14 * n); p.rot('lamp', -22 * a * b + 8 * n, 0, 6 * m); p.move('browL', y=.05 * g).move('browR', y=.05 * g); p.rot('browL', 0, 0, 9 * a).rot('browR', 0, 0, -9 * a); look_(p, .01 * n, -.05 * g)
    stand(p, WIDE_L * g + LOWL * a + (0, 0, .03 * n), WIDE_R * g + LOWR * a + (0, 0, -.03 * n), ((-.10, 0, .10 * a, 0), (.10, 0, -.14 * a, 0)), (-70 * g, 0, -70 * g, 0))


f.clip('do_gust', 1.04, fn=gust, events=[(.04, 'open'), (.055, 'strike')], follow=SW)


def opened(p, t, u):
    """Out of breath and wide open. Now."""
    b = wave(u, 2); p.move('body', y=-.11 + .018 * b).rot('body', 4 + 1.6 * b, 0, 1.6 * wave(u)).rot('head', 6 - 2.4 * wave(u, 2, -.1), 0, -2 * wave(u, 1, .1)); GAPE(p, 10 + 4 * b); door(p, OPEN - 17 + 7 * wave(u, 1, .2)); p.rot('lamp', 5 * wave(u, 2, .2), 0, 13 * wave(u, 1, .1)).size('lamp', 1.06 + .05 * wave(u, 4)); blink(p, .35 + .12 * b); p.rot('browL', 0, 0, -16).rot('browR', 0, 0, 16).move('browL', y=.02).move('browR', y=.02); look_(p, .02 * wave(u), -.04)
    stand(p, V3(-1.02, .60, .30) + (0, .02 * b, 0), V3(1.02, .60, .30) + (0, .02 * b, 0), ((-.10, 0, .10, 0), (.10, 0, -.14, 0)))


f.clip('opened', 1.6, loop=True, fn=opened, follow=SW)


# ---- the cubes: something is knocking from inside
HOLD_L, HOLD_R = V3(-.34, 1.06, .84), V3(.34, 1.40, .84)


def knock(p, t, u):
    """Both fists on the door. It is not going to be enough."""
    k = ramp(t, 0, .16); n = [bump(t, a, a + .14) for a in (.18, .32, .45, .57, .67)]; q = sum(n); s = n[0] - n[1] + n[2] - n[3] + n[4]; p.move('body', y=-.06 * k + .05 * q, z=-.03 * k).squash('body', 1 - .03 * k + .05 * q).rot('body', 5 * k - 6 * q, 0, 6 * s).rot('head', 12 * k - 9 * q, 0, 7 * s); door(p, 16 * q); look_(p, 0, -.072 * k); p.move('browL', y=.07 * k + .02 * q).move('browR', y=.07 * k + .02 * q).rot('browL', 0, 0, -14 * k).rot('browR', 0, 0, 14 * k); GAPE(p, 3 + 5 * q)
    stand(p, IL * (1 - k) + HOLD_L * k + V3(-.04, .02, .13) * q, IR * (1 - k) + HOLD_R * k + V3(.04, .02, .16) * q, ((-.10 * k, .06 * n[1], 0, 0), (.10 * k, .06 * n[2], 0, 0)), (-86 * k, 0, -86 * k, 0))


f.clip('tell_cubes', .8, fn=knock, follow=SW)
HOP = (.24, .50, .76)


def cubes(p, t, u):
    """Open sesame. One, two, three."""
    a = float(key(t, (0, 0.), (.09, 1., 'snap'))); g = 1 - a; b = [bump(t, h - .12, h + .10) for h in HOP]; q = sum(b); p.move('body', y=-.06 * g - .10 * a + .05 * q, z=-.03 * g + .05 * q).squash('body', 1 - .03 * g).rot('body', 5 * g + 3 * a - 5 * q, 0, 3 * (b[0] - b[2])).rot('head', 12 * g + 8 * a); GAPE(p, 3 + 10 * q); door(p, 5 * g + (OPEN - 17) * a + 9 * q); look_(p, .05 * (b[2] - b[0]), -.075); p.move('browL', y=.07).move('browR', y=.07).rot('browL', 0, 0, -14).rot('browR', 0, 0, 14); p.rot('lamp', 0, 0, 14 * np.sin(t * 12) * a)
    for n, h in enumerate(HOP):
        k = (1, 0, 2)[n]; c = CUBES[k]; w = ramp(t, h - .20, h - .06); j = float(key(t, (h - .06, 0.), (h + .05, 1., 'lin')))
        if t > h + .045: vanish(p, c); continue
        p.squash(c, 1 - .25 * w * (1 - j) + .15 * j).move(c, y=.16 * abs(np.sin(t * 17 + n * 2)) * (1 - w) * .4 + .34 * np.sin(min(1, j) * 2.2), z=.75 * j).rot(c, -40 * j, 0, 9 * np.sin(t * 23 + n) * (1 - w))
    w = bump(a, .05, 1.) * V3(1, .2, .3); d = 1 - ramp(t, .16, .45); stand(p, HOLD_L * g + (V3(-1.08, .72, .30) + V3(-.16, 1.0, .1) * d) * a + (0, .05 * q, 0) - w * (.5, 0, 0), HOLD_R * g + (V3(1.08, .72, .30) + V3(.16, 1.0, .1) * d) * a + (0, .05 * q, 0) + w * (.5, 0, 0), ((-.10, 0, .10 * a, 0), (.10, 0, -.14 * a, 0)), (-86 * g - 60 * a * d, 0, -86 * g - 60 * a * d, 0), cubes=True)


f.clip('do_cubes', 1.15, fn=cubes, events=[(.03, 'open')] + [(h, 'fire') for h in HOP], follow=SW)

f.hit('body', 'box', (1.28, 1.46, .94), (0, .69, 0)); f.hit('head', 'box', (1.32, .82, 1.02), (0, .38, .30)); f.hit('door', 'box', (1.26, 1.36, .16), (-.60, 0, .06), 'armor'); f.hit('lamp', 'sphere', .22, (0, -.23, .06), 'weak', when='open'); f.hit('fistL', 'box', (.52, .48, .54), (0, -.05, .07), 'armor'); f.hit('fistR', 'box', (.52, .48, .54), (0, -.05, .07), 'armor'); f.hit('foreL', 'capsule', (.14, .66), (0, -.10, .05)); f.hit('foreR', 'capsule', (.14, .66), (0, -.10, .05))
f.point('mouth', 'head', (0, 2.00, .50), model=True); f.point('lamp', 'lamp', (0, 1.60, .12), model=True); f.point('sill', 'body', (0, .72, .55), model=True)

if __name__ == '__main__': f.main()

"""WOK STAR: the old master of the kitchen. Two hundred years, one wok, no hurry. Rice noodle brows, a steamer for a hat, a ladle he leans on. He bows first. Then he pulls everything in, and the wok comes at you with the knives out. Hit: the lid hops, the noodles shake, the dignity stays."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))                                   # noqa: E401,E702
from foekit import *                                                                                                              # noqa: F401,F403
from foekit_anim import _ortho
from foes._f2a import *                                                                                                           # noqa: F401,F403
import numpy as np

f = Foe('wokstar', 'WOK STAR', 'Patience. Then the wok.', floor=2, size=2.6, radius=.75, height=2.6, tex=2048, pen=.0090, accent='#ff5a1f', stats=dict(hp=1650, speed=2), stride=1.6, aim='head', aimLimit=(34, 16), outline=.9, pitch=6.5)
V3 = lambda *v: np.array(v, float)                                                                                                # noqa: E731
WC = V3(0, 1.42, -.30); HL, HR = V3(-.96, 1.00, .36), V3(.96, 1.00, .36)                                                           # middle of the wok's rim; hands
f.bone('root', None, (0, 0, 0)); f.bone('hips', 'root', (0, .80, 0)); f.bone('chest', 'hips', (0, 1.15, 0)); f.bone('neck', 'chest', (0, 1.66, .16)); f.bone('neck1', 'neck', (0, 1.86, .34)); f.bone('head', 'neck1', (0, 2.02, .50)); f.bone('jaw', 'head', (0, 1.98, .60)); f.bone('hat', 'head', (0, 2.27, .50)); f.bone('lid', 'hat', (0, 2.45, .36)); f.bone('tie', 'hat', (.19, 2.37, .13))
f.bone('beard', 'jaw', (0, 1.90, .80)); f.bone('beard1', 'beard', (0, 1.66, .84)); f.bone('wok', 'chest', WC); f.bone('hot', 'wok', WC); f.bone('board', 'hips', (0, .92, .56)); f.bone('knot', 'hips', (.30, .92, .54))
for s, S_ in ((-1, 'L'), (1, 'R')):
    f.bone('brow' + S_, 'head', (s * .11, 2.27, .80)); f.bone('brew' + S_, 'brow' + S_, (s * .37, 2.14, .78)); f.bone('arm' + S_, 'chest', (s * .62, 1.62, .04)); f.bone('fore' + S_, 'arm' + S_, (s * .92, 1.26, .02)); f.bone('hand' + S_, 'fore' + S_, HL * (-s, 1, 1)); f.bone('pad' + S_, 'chest', (s * .58, 1.76, .02)); f.bone('side' + S_, 'hips', (s * .52, .92, .22))
    f.bone('leg' + S_, 'hips', (s * .34, .74, 0)); f.bone('shin' + S_, 'leg' + S_, (s * .47, .44, .12)); f.bone('foot' + S_, 'shin' + S_, (s * .45, .14, .0))
f.bone('ladle', 'handL', HL); f.bone('cleaver', 'handR', HR)

# ---- the barrel of him
S = Sculpt(res=.0235, zone='skin', bone='chest')
S.add(ell((0, 1.18, .06), (.66, .56, .47))).add(ell((0, 1.56, .0), (.60, .36, .37)), .12).add(ell((0, .84, .02), (.52, .30, .40)), .10)
S.add(ell((0, 1.22, .20), (.50, .545, .385)), .012, 'plastron')
for y in (.98, 1.20, 1.42): S.groove(box((0, y, .4), (.8, .004, .5), .002), .014, .012)
S.groove(box((0, 1.2, .4), (.004, .8, .5), .002), .014, .012); S.disp(lambda P: .012 * (noise(P, 4, 2, 3) - .5))
f.sculpt('body', S, tris=1500, weights=lambda V: (lambda k: dict(hips=1 - k, chest=k))(ss(.95, 1.35, V[:, 1])))
f.add('neck', pipe([(0, 1.58, .06), (0, 1.70, .20), (0, 1.80, .29), (0, 1.90, .38), (0, 2.00, .46), (0, 2.08, .54)], [.25, .215, .195, .185, .180, .165], 12, 13, shape=None), 'skin', Chain(['neck', 'neck1'], (0, 2.05, .52), .5), line=.9, contact=.7)

# ---- the wok: black steel outside, copper inside, two ears
PROF = [(0, -.430), (.26, -.430), (.50, -.375), (.73, -.260), (.90, -.105), (.975, .010), (1.0, .040), (.985, .058), (.945, .030), (.865, -.085), (.70, -.225), (.48, -.330), (.25, -.385), (0, -.385)]
f.add('wok', turned(PROF, 34, axis=(0, 0, 1), edge=50, zones=['steel'] * 5 + ['rim'] * 3 + ['copper'] * 5).at(WC), 'steel', 'wok', line=1.)
ear = lambda a: pipe([WC + (np.cos(a + d) * r, np.sin(a + d) * r, z) for d, r, z in ((-.17, .955, -.02), (-.17, 1.08, .02), (-.10, 1.17, .03), (.10, 1.17, .03), (.17, 1.08, .02), (.17, .955, -.02))], .034, 6, 12)                                      # noqa: E731
f.add('ears', merge(ear(np.radians(42)), ear(np.radians(138))), 'rim', 'wok', line=.9, contact=.7)
a = np.arange(14) / 14 * TAU
f.add('hot', merge(ring(WC + (0, 0, .035), 1.005, .042, 28, 5, (90, 0, 0)), *[horn(WC + (np.cos(b) * 1.0, np.sin(b) * 1.0, .03), WC + (np.cos(b + .34) * q, np.sin(b + .34) * q, .03), .060, (np.cos(b + .1) * .05, np.sin(b + .1) * .05, 0), 5, 4) for b, q in zip(a, np.tile([1.24, 1.15], 7))]), 'hot', 'hot', line=.4, contact=0, glow=1.)

# ---- the head: a beak, two hundred years of wrinkles
S = Sculpt(res=.0150, zone='skin', bone='head')
S.add(ell((0, 2.115, .52), (.275, .205, .265))).add(ell((0, 2.085, .72), (.205, .125, .185)), .08).pair(ell((-.185, 2.045, .60), (.100, .090, .140)), .05)
S.add(ell((0, 1.995, .735), (.215, .062, .205)), .012, 'beak').add(cone((0, 2.035, .905), (0, 1.905, .960), .066, .014), .030, 'beak').cut(box((0, 1.880, .76), (.40, .075, .155), .01), .010, 'maw')
for y, z in ((2.012, .52), (1.985, .50)): S.groove(torus((0, y, z), .245, .004, (8, 0, 0)), .010, .010)
f.sculpt('head', S, tris=820, weights='head', dens=1.3)
S = Sculpt(res=.0150, zone='skin', bone='jaw'); S.add(ell((0, 1.945, .62), (.205, .062, .160))).add(ell((0, 1.942, .745), (.185, .040, .165)), .02, 'beak').cut(ell((0, 1.990, .765), (.140, .036, .135)), .01, 'maw'); f.sculpt('jaw', S, tris=240, weights='jaw', dens=1.3)
f.eye('eyeL', (-.150, 2.172, .730), .104, 'head', deg=(2, -12, 0), flat=.82, iris='#ff7a1f', pupil=.36, irisr=.64, lid='#bfe0cc', lidopen=17, low='#bfe0cc', lowopen=36, lidtilt=8, both=True, n=12, dens=1.6, glow=.35); clean_eyes(f); fat_lids(f, 1.03)
nood = lambda pts, r=.021: pipe(pts, [r, r * 1.05, r, r * .95, r * .8, r * .35], 5, 9)                                              # noqa: E731
f.add('browL', merge(*[nood([(-.07 - .035 * k, 2.262 + .012 * k, .835 - .02 * k), (-.17 - .03 * k, 2.300 + .015 * k, .855 - .02 * k), (-.30 - .02 * k, 2.270 + .010 * k, .835 - .02 * k), (-.385 - .012 * k, 2.150, .800 - .02 * k), (-.400 - .022 * k, 1.98 + .02 * k, .785 - .02 * k), (-.375 - .050 * k, L, .800 - .03 * k)]) for k, L in ((0, 1.76), (1, 1.70), (2, 1.82))]), 'noodle', Chain(['browL', 'brewL'], (-.41, 1.75, .78), .5), line=.8, contact=0); f.mirror('browL')
f.add('beard', merge(*[nood([(x * .7, 1.925, .80 - abs(x) * .4), (x, 1.84, .860 - abs(x) * .5), (x * 1.2 + .02 * np.sin(k), 1.72, .850 - abs(x) * .4), (x * 1.15 - .025 * np.sin(k), 1.60, .845 - abs(x) * .3), (x * .9 + .03 * np.sin(k * 2.), 1.48 + .4 * abs(x), .855), (x * .6, L, .870)], .024) for k, (x, L) in enumerate([(-.125, 1.46), (-.075, 1.32), (-.025, 1.24), (.030, 1.28), (.080, 1.36), (.128, 1.50)])]), 'noodle', Chain(['beard', 'beard1'], (0, 1.25, .86), .5), line=.8, contact=0)

# ---- the steamer
HC = V3(0, 2.27, .50); T9 = rot((-7, 0, 0)); hat = lambda m: m.at(HC, R=T9)                                                        # noqa: E731
f.add('steamer', hat(turned([(.0, .035), (.330, .035), (.330, -.012), (.375, -.012), (.375, .045), (.362, .050), (.362, .118), (.375, .124), (.375, .180), (.335, .180), (.335, .140), (0, .140)], 24, edge=40, zones=['weave', 'bamboo', 'bamboo', 'bamboo', 'bamboo', 'strip', 'bamboo', 'bamboo', 'bamboo', 'weave', 'weave'])), 'bamboo', 'hat', line=.9, contact=0)
f.add('band', hat(turned([(.360, .058), (.386, .062), (.386, .108), (.360, .112), (.360, .058)], 24)), 'band', 'hat', line=.8, contact=.4)
f.add('tie', hat(merge(sheet(lambda u, v: np.stack([(u - .5) * .10 + .20 + v * .12, .080 - v * .22 + (u - .5) * .05, -.36 - .05 * v + .02 * np.sin(v * 6)], 1), 2, 4, .010), sheet(lambda u, v: np.stack([(u - .5) * .10 + .16 + v * .02, .080 - v * .28, -.37 - .07 * v + .02 * np.sin(v * 5 + 1)], 1), 2, 4, .010))), 'band', 'tie', line=.8, contact=.4)
f.add('buns', hat(merge(*[turned([(0, .140), (.085, .140), (.108, .150), (.090, .185), (0, .19)], 9, at=(x, 0, z), shape=lambda a, y: 1 + .05 * np.cos(a * 6)) for x, z in ((-.12, .12), (.12, .13), (0, -.10))])), 'bun', 'hat', line=.6, contact=.5)
f.add('lid', hat(merge(turned([(0, .176), (.350, .176), (.388, .186), (.388, .222), (.350, .236), (.20, .285), (0, .300)], 24, edge=40, zones=['weave', 'bamboo', 'bamboo', 'bamboo', 'weave', 'weave']), pipe([(-.055, .285, 0), (-.050, .335, 0), (0, .355, 0), (.050, .335, 0), (.055, .285, 0)], .017, 5, 7).zoned('bamboo'))), 'bamboo', 'lid', line=.9, contact=.6)

# ---- arms, hands, sushi mats on the shoulders
f.add('armL', pipe([(-.50, 1.66, .02), (-.64, 1.60, .04), (-.79, 1.43, .03), (-.92, 1.26, .02), (-.945, 1.13, .17), (-.955, 1.04, .30)], [.190, .185, .155, .148, .140, .115], 11, 10), 'skin', Chain(['armL', 'foreL', 'handL'], tuple(HL + (0, -.02, .05)), .4), line=.95, contact=.6)
S = Sculpt(res=.0160, zone='skin', bone='handL'); c = HL; S.add(ell(c + (0, 0, -.035), (.105, .118, .100)))
for k, y in enumerate((.070, .0, -.070)): S.add(tube([c + (-.075, y, .0), c + (-.090, y, .070), c + (-.02, y, .115), c + (.055, y, .085)], [.048, .050, .047, .036], 12), .010).add(cone(c + (.055, y, .085), c + (.095, y - .005, .040), .026, .008), .004, 'nail')
S.add(tube([c + (.075, .05, -.02), c + (.115, .07, .045), c + (.070, .075, .110)], [.048, .046, .036], 10), .012); f.sculpt('handL', S, tris=430, weights='handL'); f.mirror('armL', 'handL')
sticks = [pipe([(-.58 - .285 * np.sin(q) - .02, 1.70 + .115 * np.cos(q) - .10 * max(0, q - 1.4), z) for z in np.linspace(-.23, .25, 3)], .033, 5, 3, cap='flat', smooth=False) for q in np.linspace(.15, 1.4, 6)] + [pipe([(-.885 - .012 * k, 1.665 - .064 * k, z) for z in np.linspace(-.23, .25, 3)], .033, 5, 3, cap='flat', smooth=False) for k in range(5)]
f.add('matL', merge(*sticks, *[pipe([(-.60, 1.850, z), (-.72, 1.842, z), (-.84, 1.795, z), (-.925, 1.700, z), (-.945, 1.55, z), (-.985, 1.385, z)], .015, 4, 8).zoned('cord') for z in (-.13, .15)]), 'bamboo', 'padL', line=.75, contact=.5); f.mirror('matL')

# ---- sash, boards, legs
W = lambda a, y, k=1.: (np.sin(a) * .575 * k, y, .02 + np.cos(a) * .475 * k)                                                       # noqa: E731
f.add('sash', pipe([W(b, .925 + .02 * np.sin(b * 3)) for b in np.linspace(0, TAU, 18, endpoint=False)], .078, 6, 24, closed=True, flat=1.25), 'band', 'hips', line=.9, contact=.6)
f.add('knot', merge(globe((.30, .925, .500), (.090, .075, .070), 8, 6), *[sheet(lambda u, v, d=d, L=L: np.stack([.30 + (u - .5) * .15 * (1 + .3 * v) + d * v, .90 - L * v, .530 + .05 * v + .025 * np.sin(v * 5 + u * 2)], 1), 2, 4, .012) for d, L in ((.10, .34), (-.03, .42))]), 'band', 'knot', line=.8, contact=.4)
f.add('board', merge(plate([(-.25, .19), (.25, .19), (.27, -.12), (.23, -.20), (.09, -.21), (.07, -.27), (-.07, -.27), (-.09, -.21), (-.23, -.20), (-.27, -.12)], .045, .010, at=(-.02, .665, .600), deg=(-4, 0, 0)), *[pipe([(x, .95, .55), (x, .88, .590), (x, .82, .600)], .017, 5, 3).zoned('cord') for x in (-.19, .15)]), 'wood', 'board', line=.9, contact=.5)
f.add('sideL', plate([(-.17, .17), (.17, .17), (.19, -.14), (.13, -.20), (-.13, -.20), (-.19, -.14)], .040, .009, at=(-.665, .690, .20), deg=(0, -66, 0)).at(), 'wood', 'sideL', line=.9, contact=.5); f.mirror('sideL')
f.add('legL', pipe([(-.28, .84, .0), (-.36, .72, .02), (-.44, .56, .08), (-.47, .42, .10), (-.46, .27, .04), (-.45, .14, .0)], [.235, .230, .205, .180, .165, .160], 11, 9), 'skin', Chain(['legL', 'shinL'], (-.45, .12, .0), .4), line=.95, contact=.6)
S = Sculpt(res=.0180, zone='skin', bone='footL'); S.add(ell((-.45, .120, .01), (.185, .130, .195))).add(ell((-.46, .070, .08), (.205, .085, .230)), .04)
for dx, z in ((-.130, .235), (0, .285), (.125, .240)): S.add(ell((-.46 + dx, .070, z), (.066, .062, .060)), .015).add(ell((-.46 + dx, .066, z + .042), (.048, .046, .040)), .004, 'nail')
S.keep(plane((0, -1, 0), 0), .008); f.sculpt('footL', S, tris=430, weights='footL'); f.mirror('legL', 'footL')

# ---- the tools of the trade
f.add('shaft', merge(pipe([HL + (0, -1.0, 0), HL + (0, -.4, 0), HL + (0, .40, 0), HL + (0, .650, 0)], [.036, .034, .031, .026], 7, 5), pipe([HL + (0, -1.0, 0), HL + (0, -.90, 0)], .046, 7, 2, cap='flat').zoned('rim'), pipe([HL + (0, .36, 0), HL + (0, .46, 0)], .044, 7, 2, cap='flat').zoned('rim')), 'lacquer', 'ladle', line=.8, contact=0)
f.add('scoop', turned([(0, -.150), (.105, -.132), (.180, -.070), (.212, .0), (.226, .012), (.215, .022), (.190, .004), (.160, -.062), (.095, -.112), (0, -.126)], 18, axis=(0, 0, 1), edge=50, zones=['rim'] * 5 + ['copper'] * 4).at(HL + (0, .87, .02)), 'rim', 'ladle', line=.9, contact=0)
f.add('blade', plate([(-.300, .235), (-.315, .56), (-.300, .800), (.0, .840), (.075, .800), (.070, .215), (-.020, .170)], .034, .012, at=HR, deg=(0, 90, 0)), 'blade', 'cleaver', line=.9, contact=0)
f.add('grip', merge(pipe([HR + (0, -.17, 0), HR + (0, .0, 0), HR + (0, .19, 0)], [.050, .042, .046], 7, 4), turned([(.0, .165), (.062, .165), (.062, .215), (0, .215)], 9, at=HR).zoned('rim')), 'lacquer', 'cleaver', line=.8, contact=0)

# ---- colors
f.coat('skin', '#a4d0b8', shade='#3f7486', hi='#f2fff0', shine=.45, light=.9, dots=.9, grime=.2, scuff=0); f.coat('plastron', '#fffaf0', shade='#8f9cd0', hi='#ffffff', shine=.7, light=.9, grime=.3, scuff=.2); f.coat('beak', '#f0d8a4', shade='#9a6a44', hi='#fffbe0', shine=.7, light=.9, grime=.1, scuff=.1); f.coat('maw', '#7a1428', shade='#3a0818', light=0, grime=0, scuff=0)
f.coat('steel', '#4a4f6e', shade='#16162a', hi='#c4d4ff', shine=.85, light=1., dots=.9, grime=.2, scuff=.5); f.coat('copper', '#ffa05c', shade='#b03c22', hi='#fff2c0', shine=.9, light=.9, dots=.8, grime=.1, scuff=.1, glow=.10); f.coat('rim', '#ffb066', shade='#a8401f', hi='#fff6cc', shine=.95, light=1., grime=0, scuff=.3); f.coat('hot', '#ff5a14', shade='#e02a0a', hi='#fff0a0', shine=.2, glow=1., light=.3, dots=0, ao=0, crease=0, grime=0, scuff=0)
f.coat('noodle', '#fffaf0', shade='#e6bd92', hi='#ffffff', shine=.8, light=.6, ao=.25, dots=.5, glow=.12, grime=0, scuff=0, crease=0); f.coat('bamboo', '#f2cc62', shade='#a8622a', hi='#fff4b8', shine=.4, light=.9, grime=.2, scuff=.2); f.coat('weave', '#e8b850', shade='#9a5426', hi='#fff0b0', shine=.3, light=.5, grime=.1, scuff=0); f.coat('strip', '#d8983c', shade='#8a4420', shine=.3, light=.3, grime=0, scuff=0); f.coat('bun', '#fffaf2', shade='#e0b8a0', shine=.4, light=.6, grime=0, scuff=0)
f.coat('band', '#ff4a22', shade='#a81430', hi='#ffb48a', shine=.25, light=.7, glow=.15, grime=.1, scuff=0); f.coat('cord', '#e8321f', shade='#8a1024', shine=.3, light=.5, grime=0, scuff=0); f.coat('wood', '#e2a05a', shade='#94501f', hi='#ffe0a0', shine=.3, light=.8, grime=.3, scuff=.3); f.coat('nail', '#fff0c8', shade='#b98a5a', shine=.6, light=.6, grime=.1); f.coat('lacquer', '#a8242e', shade='#4a0c24', hi='#ff9a8a', shine=.9, light=.9, grime=0, scuff=.2); f.coat('blade', '#c4d2ea', shade='#5f74a0', hi='#ffffff', shine=.95, light=1., dots=.6, grime=.1, scuff=.2)
for z in ('lidL', 'lidR', 'lowL', 'lowR'): f.coat(z, '#bfe0cc', shade='#4f8794', hi='#f8ffff', shine=.4, light=.7, ao=.3, crease=0, scuff=0, grime=0)


@f.under
def age(t):
    x, y, z = t.P.T; sk = t.at('skin'); n = t.noise(6, 3, 2); q = t.noise(9, 2, 7)
    t.fill(sk * ss(.62, .65, q), '#83bba8'); t.fill(sk * ss(.71, .735, q), '#5d9c98'); back = sk * (z < -.10) * (y > .85) * (np.abs(x) < .60); t.fill(back, '#f6dfae'); r = np.hypot(x, y - 1.36); t.fill(back * (np.abs(np.mod(np.arctan2(x, y - 1.36) / TAU * 6, 1) - .5) < .03) * (r > .24), '#d8a870'); t.fill(back * (np.abs(r - .24) < .014), '#d8a870')               # where the sun never comes
    p = t.at('plastron'); d = np.minimum.reduce([np.abs(y - k) for k in (.98, 1.20, 1.42)] + [np.abs(x)]); t.fill(p * t.edge(np.abs(d - .036) - .0055), '#3a62c4'); t.fill(p * t.edge(np.abs(d - .052) - .0025), '#3a62c4')
    cx, cy = np.mod(x, .10) - .05, np.mod(y + .05 * (np.floor(x / .10) % 2), .10); rr = np.hypot(cx, cy); t.fill(p * (d > .062) * (np.abs(np.mod(rr / .017, 1) - .5) < .17) * (rr < .052) * (cy > .0) * .85, '#7f9ee0')                                        # waves, blue on white, like the good plates
    s = t.at('steel'); L = t.P - WC; r = np.hypot(L[:, 0], L[:, 1]); a = np.arctan2(L[:, 0], L[:, 1])                                                                                                        # a shell after all: scutes of heat tint in the steel
    hexr = .43 / np.maximum(np.cos(np.mod(a, TAU / 6) - TAU / 12), .5); ln = np.minimum(np.abs(r - hexr), np.where(r > hexr, np.abs(np.sin((np.mod(a + TAU / 12, TAU / 6) - TAU / 12))) * r, 9)); t.fill(s * ss(.055, .10, ln) * (r < .93), '#5a5f86'); t.fill(s * ss(.10, .17, ln + .05 * (n - .5)) * (r < .92), '#7a6a9a'); t.fill(s * t.edge(.018 - ln) * 0, '#000000'); t.fill(s * t.edge(ln - .017) * (r < .95), '#ff9a4a')
    t.fill(s * ss(.90, .955, r + .02 * (n - .5)), '#c8603a'); c = t.at('copper'); t.fill(c * t.edge(np.abs(np.mod(r * 9, 1) - .5) * .11 - .006) * .5, '#ffd08a'); t.fill(c * ss(.62, .66, t.noise(8, 3, 5)), '#ffbe7c'); t.fill(c * ss(.62, .40, r), '#8a2c22')
    h = t.at('hot'); t.fill(h * ss(1.12, 1.03, r), '#ffb02a'); t.fill(h * ss(1.05, 1.0, r), '#fff2a8')
    w = t.at('weave'); m = (np.mod(np.floor(x / .036) + np.floor(z / .036), 2) == 0); t.fill(w * m, '#fbdc86'); t.fill(w * (np.minimum(np.abs(np.mod(x / .036, 1) - .5), np.abs(np.mod(z / .036, 1) - .5)) > .43), '#a8622a')
    b = t.at('bamboo'); t.fill(b * ss(.60, .63, t.noise(14, 2, 9)), '#ffdf86'); t.fill(b * ss(.70, .73, t.noise(12, 2, 19)), '#d8983c')
    k = t.at('wood'); g = np.abs(np.mod((x * .6 + z * .8) * 13 + 1.5 * t.noise(3, 2, 21), 1) - .5); t.fill(k * ss(.36, .42, g), '#c47a3a'); t.fill(k * ss(.72, .76, t.noise(4, 3, 14)), '#f0b870')
    e = t.at('blade'); zz = z - HR[2]; t.fill(e * t.edge(.245 + .010 * np.sin(y * 34) - zz), '#f4f9ff'); t.fill(e * t.edge(np.hypot(zz - .0, y - HR[1] - .755) - .030), '#1a1626')
    u = t.at('bun'); t.fill(u * (y > 2.40) * (np.hypot(np.mod(x + .06, .12) - .06, z - .6) < .02), '#ff8a9a')


@f.over
def print_(t):
    sockets(t, 'skin', .9)
    for s in (-1, 1):
        t.stroke([(s * .052, 2.140, .895), (s * .070, 2.128, .885)], .016, INK, on='skin', depth=.08)
        for k in range(3): t.stroke([(s * (.262 + .004 * k), 2.10 - .030 * k, .66 - .03 * k), (s * (.268 + .004 * k), 2.07 - .035 * k, .58 - .03 * k), (s * (.262 + .004 * k), 2.06 - .040 * k, .50 - .02 * k)], .010, '#3f7486', on='skin', depth=.10)                        # crow's feet

    def bandaid(cv):
        for d in (38, -38): c_, s_ = np.cos(np.radians(d)), np.sin(np.radians(d)); q = np.array([(-44, -13), (44, -13), (44, 13), (-44, 13)], float); cv.shape(q @ np.array([(c_, s_), (-s_, c_)]), '#ff9a8a', 2.4, smooth=False)
        cv.put(cv.mask([(-12, -12), (12, -12), (12, 12), (-12, 12)]), '#ffd8c8')
    t.decal((-.22, 1.52, -.36), (0, 0, -1), .30, bandaid, on='skin', depth=.25)

    def fish(cv):
        cv.brush([(-34, 0), (-10, 15), (18, 10), (32, 0), (18, -10), (-10, -15), (-34, 0), (-46, 12)], 2.6, '#5f74a0'); cv.brush([(-34, 0), (-46, -12)], 2.6, '#5f74a0'); cv.put(cv.mask(ellipse((18, 3), 3)), '#5f74a0'); [cv.brush([(x_, 9), (x_ + 4, 0), (x_, -9)], 2., '#5f74a0') for x_ in (-14, -2)]
    for n_ in (-1, 1): t.decal(HR + (n_ * .02, .52, .06), (n_, 0, 0), .24, fish, up=(0, 0, 1), on='blade', depth=.03)
    t.stroke([(-.022, .432, .60), (-.018, .432, .60)], .042, '#5a2a12', on='wood', depth=.10)
    for a_, b_ in (((-.17, .74), (-.02, .70)), ((-.12, .60), (.08, .66)), ((.02, .56), (.17, .58)), ((-.20, .52), (-.10, .55))): t.stroke([(*a_, .60), (*b_, .60)], .011, '#7a3a16', on='wood', depth=.10)


# ---- rig helpers. A hand is (where, which way its tool points, where the edge or the open side looks, frame): frame 'c' goes with the chest, 'r' stands in the room
unit = lambda v: np.asarray(v, float) / max(np.linalg.norm(v), 1e-9)                                                               # noqa: E731
STAFF = (V3(-.98, 1.02, .50), V3(.03, 1, -.03), V3(-.1, 0, 1), 'r'); LOW = (V3(.98, .96, .30), V3(.22, -.55, .80), V3(0, -.8, -.6), 'c')
TOOLS = ['ladle', 'cleaver']; HANG = [(['browL', 'brewL'], 2.6, .30), (['browR', 'brewR'], 2.6, .30), (['beard', 'beard1'], 2.4, .28), (['board'], 3., .35), (['sideL'], 3.2, .3), (['sideR'], 3.2, .3), (['knot'], 2.6, .3)]


def put(p, b, pos, M=None, s=1.):
    """A bone somewhere in the room, whatever carries it."""
    i = p.sk.i(b); q = p.sk.parent[i]; A, T = p.world(); A, T = A[q], T[q]; k = np.cbrt(np.linalg.det(A)); p.c[i, 3:6] = np.linalg.inv(A) @ (np.asarray(pos, float) - T) - (p.sk.head[i] - p.sk.head[q]); p.D[i] = _ortho(A).T @ (np.eye(3) if M is None else M); p.c[i, 6:] = s / k; p._w = None; return p


def real(p, h):
    """A hand in room terms."""
    A, T = p.world(); i = p.sk.i('chest' if h[3] == 'c' else 'root'); R = _ortho(A[i]); return p.where(p.sk.names[i], h[0]) if h[3] == 'c' else T[i] + R @ h[0], R @ unit(h[1]), R @ unit(h[2])


def mix(p, a, b, k):
    if k <= 0: return real(p, a) if len(a) == 4 else a
    if k >= 1: return real(p, b) if len(b) == 4 else b
    a, b = (real(p, h) if len(h) == 4 else h for h in (a, b)); return a[0] * (1 - k) + b[0] * k, unit(a[1] * (1 - k) + b[1] * k), unit(a[2] * (1 - k) + b[2] * k)


def stand(p, L=STAFF, R=LOW, F=None, hot=0.):
    """Feet on the floor, hands at their tools, mats and boards where arms and knees push them."""
    F = F or ((0, 0, 0, 0), (0, 0, 0, 0)); Rr, Tr = _ortho(p.world()[0][0]), p.world()[1][0]
    for S_, s, q in (('L', -1, F[0]), ('R', 1, F[1])): p.c[p.sk.i('foot' + S_), :2] += (q[3], s * 14); p.ik('leg' + S_, 'shin' + S_, 'foot' + S_, Tr + Rr @ V3(s * .45 + q[0], .14 + q[1], q[2]), Rr @ V3(s * .45, 0, 1))
    kn = max(p.where('shin' + S_)[2] for S_ in 'LR') - p.where('hips')[2]; p.rot('board', -42 * max(0, kn - .16))
    for S_, s in (('L', -1), ('R', 1)): q = _ortho(p.world()[0][p.sk.i('hips')]).T @ (p.where('shin' + S_) - p.where('hips')); p.rot('side' + S_, -95 * np.clip(q[2] - .10, 0, .5), 0, s * 150 * np.clip(s * q[0] - .45, 0, .3)) if p.c[p.sk.i('leg' + S_), 6] > .6 else None
    for S_, s, h in (('L', -1, L), ('R', 1, R)):
        w, d, e = real(p, h) if len(h) == 4 else h; C = _ortho(p.world()[0][p.sk.i('chest')]); p.ik('arm' + S_, 'fore' + S_, 'hand' + S_, w, C @ V3(s * .8, -.35, -.75), flat=False); p.face('hand' + S_, look(d, e))
        v = C.T @ (p.where('fore' + S_) - p.where('arm' + S_)); out, fw = np.degrees(np.arctan2(s * v[0], -v[1] + .10)), np.degrees(np.arctan2(v[2], abs(v[1]) + .25)); p.rot('pad' + S_, -.45 * fw, 0, s * .42 * (out - 34) * (1 if out > -90 else 0))
    if hot <= .01: vanish(p, 'hot')
    else: p.size('hot', .86 + .16 * hot, .86 + .16 * hot, max(.02, hot)).size('cleaver', 1 + .45 * min(hot, 1)).size('ladle', 1 + .15 * min(hot, 1))
    return p


lids = lambda p, a, b=None: p.rot('lidL', a).rot('lidR', a if b is None else b).rot('lowL', -.35 * max(a, 0)).rot('lowR', -.35 * max(a if b is None else b, 0))                                             # noqa: E731
brow = lambda p, L, R=None: p.rot('browL', 0, 0, -L).rot('browR', 0, 0, L if R is None else R)                                     # noqa: E731    up is +
hop = lambda p, q: p.move('hat', y=.05 * q).move('lid', y=.02 * q).rot('lid', -26 * q)                                             # noqa: E731


def tuck(p, k, lift=0., lean=(0, 0), hat=True):
    """Everything in: k = 1 lies on its belly, the wok over it, rim 40 cm above the floor."""
    s = 1 - .32 * k; p.rot('hips', 90 * k).move('hips', y=-.385 * k + lift, z=-.42 * k).size('hips', s); p.move('wok', z=.33 * k).size('wok', 1 / s); p.move('neck', y=-.34 * k, z=-.36 * k).size('neck', 1 - .38 * k).rot('neck', 20 * k); g = ramp(k, .30, .85)
    for S_ in 'LR': p.size('leg' + S_, 1 - .985 * g); p.size('pad' + S_, 1 - .5 * g); p.size('side' + S_, 1 - .6 * g)
    p.size('board', 1 - .5 * g); p.size('knot', 1 - .6 * g)
    if lean != (0, 0): p.turn('hips', rot((lean[0], 0, lean[1])) @ rot((90 * k, 0, 0)))
    return p


def crown(p, k, dy=0., M=None):
    """The hat moves from the head to the top of the dome."""
    if k <= 0: return p
    A = p.where('hat'); B = p.where('wok', WC + (0, 0, -.415)); e = ramp(k, 0, 1); B = A * (1 - e) + B * e + V3(0, .35 * np.sin(np.pi * e) + dy, 0); Q = _ortho(p.world()[0][p.sk.i('hat')]); u = _ortho(Q * (1 - e) + (np.eye(3) if M is None else M) * e) if k < 1 else (np.eye(3) if M is None else M); return put(p, 'hat', B, u, 1.).rot('tie', 78 * e)


OUT_L, OUT_R = (V3(-.88, .29, .0), V3(-1, .03, 0), V3(0, 0, 1), 'r'), (V3(.88, .29, .0), V3(1, .03, 0), V3(0, 0, -1), 'r')


def idle(p, t, u):
    """Leans on the ladle. Breathes about once a year."""
    b = wave(u); p.move('hips', y=-.015 + .010 * b, x=-.025).rot('hips', 1, 0, -1.2).rot('chest', 1.0 * b, -3, .6 * wave(u, 1, .2)).rot('neck', 2 - 1.5 * b).rot('head', 3 * wave(u, 1, .15), 5 * wave(u, 1, .3), 1.5 * wave(u, 1, .4)); lids(p, 3 * b + 44 * bump(u, .60, .68)); brow(p, 1.5 * b, 7 * bump(u, .28, .46)); p.move('lid', y=.010 * max(0, wave(u, 3))).rot('lid', -3 * max(0, wave(u, 3))); p.move('jaw', y=0).rot('jaw', 2 + 1.5 * b)
    stand(p, STAFF, (LOW[0] + (0, .015 * b, .01 * b), *LOW[1:]))


f.clip('idle', 3.0, loop=True, fn=idle, follow=HANG)


def sumo(p, u, T, wide=.05, roll=6.5):
    F = []; th = bump(u, -.02, .16) + bump(u, .48, .66)
    for s, ph in ((-1, 0.), (1, .5)): z, y, on = stride(u, 1.6, .24, .58, ph); F.append((s * wide + s * .10 * (y > 0) * np.sin(np.pi * y / .24), y, z, 0 if on else -14))
    a = wave(u, 1, .02); p.move('hips', x=-.075 * a, y=-.065 + .045 * abs(a) - .035 * th).rot('hips', 5, 5 * wave(u, 1, .27), roll * a).rot('chest', 2 + 2 * th, -7 * wave(u, 1, .27), -.5 * roll * a).rot('neck', 0, 0, -.2 * roll * a).rot('head', -5 - 3 * th, 2 * wave(u, 1, .27), -.35 * roll * a); p.rot('wok', 0, 0, 2.5 * wave(u, 1, .1)); hop(p, .25 * th); return F, th


def walk(p, t, u):
    """Heavy and even: hip, foot, floor. The ladle walks along."""
    F, th = sumo(p, u, .8); z, y, on = stride(u, 1.6, .22, .50, .5); lids(p, 0); w = (V3(-1.02, 1.04 + y, .42 + .75 * z), V3(.04, 1, .28 * z), V3(-.1, 0, 1), 'r'); stand(p, w, (LOW[0] + (0, .03 * th, .12 * wave(u, 1, .25)), *LOW[1:]), F)


f.clip('move', .8, loop=True, fn=walk, events=[(.03, 'step'), (.43, 'step')], follow=HANG)
XL, XR = (V3(-.42, 1.14, .94), V3(.80, .58, .12), V3(-.1, 0, 1), 'c'), (V3(.42, 1.12, 1.02), V3(-.74, .66, .10), V3(-.6, -.45, .6), 'c')


def guard(p, t, u):
    """Comes on behind crossed tools."""
    F, th = sumo(p, u, .7, .08, 5); p.move('hips', y=-.06).rot('chest', 6); p.rot('head', -4); lids(p, -8); brow(p, -7); stand(p, XL, XR, F)


f.clip('guard', .7, loop=True, fn=guard, events=[(.03, 'step'), (.38, 'step')], follow=HANG)


def arrive(p, t, u):
    """Falls in as a wok, lands as a wok, gets up as a master."""
    y = float(key(t, (0, 2.6), (.30, 0., 'in'), (.40, .10, 'out'), (.50, 0., 'in'))); k = 1 - ramp(t, .52, .96); q = bump(t, .30, .56); p.rot('root', 0, -360 * (1 - ramp(t, 0, .50)), 0); tuck(p, k, y, (7 * q * np.sin(t * 40), 7 * q * np.cos(t * 40)) if k == 1 else (0, 0)); g = bump(t, .60, 1.12); p.move('hips', y=-.10 * g * (1 - k)).rot('chest', 10 * g); lids(p, 40 * k); hop(p, .8 * bump(t, .92, 1.12))
    e = ramp(t, .56, 1.0); stand(p, mix(p, OUT_L, STAFF, e), mix(p, OUT_R, LOW, e)); crown(p, k, .30 * bump(t, .30, .50) + .15 * min(y, .1), rot((0, 0, 0)))


f.clip('spawn', 1.15, fn=arrive, events=dict(land=.30), floor='above', follow=HANG)


def ouch(p, t, u): q = bump(u, 0, 1); p.rot('chest', -4 * q, 4 * q).move('neck', y=-.05 * q, z=-.09 * q).rot('head', -8 * q, 0, 5 * q); lids(p, 46 * q); hop(p, q); brow(p, 10 * q); p.rot('jaw', 9 * q); stand(p, (STAFF[0] + V3(0, 0, -.02) * q, *STAFF[1:]), (LOW[0] + V3(.04, .05, 0) * q, *LOW[1:]))


f.clip('hurt', .26, fn=ouch)


# ---- on his back. The oldest trick there is, and it is always him
def turtle(p, u, k=1., rock=1.):
    r = 15 * rock * wave(u); p.turn('hips', rot((5 * rock * wave(u, 2, .1), 0, r)) @ rot((-90 * k, 0, 0))); p.move('hips', y=(-.07 + .01 * rock * abs(wave(u))) * k, z=.62 * k, x=.10 * rock * wave(u) * k); p.rot('neck', -26 * k + 6 * wave(u, 2)).rot('head', -26 * k + 8 * wave(u, 2, .2), 14 * wave(u, 1, .2), 10 * wave(u, 1, .1)); return r


def paddle(p, u, k=1.):
    for S_, s, ph in (('L', -1, 0.), ('R', 1, .5)):
        q = p.where('hips', V3(s * (.62 + .05 * wave(u, 2, ph)), .30 + .16 * wave(u, 2, ph + .25), .62 + .12 * wave(u, 2, ph))); p.ik('leg' + S_, 'shin' + S_, 'foot' + S_, q, p.where('hips', V3(s * 1.0, .8, .6)) - p.where('hips'), flat=False); p.rot('foot' + S_, 0)
        w = p.where('chest', V3(s * (1.30 + .05 * wave(u, 2, ph)), 1.72 + .14 * wave(u, 2, ph + .5), .30 + .10 * wave(u, 1, ph))); C = _ortho(p.world()[0][p.sk.i('chest')]); d = C @ unit(V3(s * .8, .35, -.10 + .25 * wave(u, 2, ph))); p.ik('arm' + S_, 'fore' + S_, 'hand' + S_, w, C @ V3(0, -.5, -1), flat=False); p.face('hand' + S_, look(d, C @ V3(0, -s * .2, 1))); p.rot('pad' + S_, 0, 0, s * 26)
    vanish(p, 'hot'); return p


def stunned(p, t, u):
    p.rot('root', 0, 180 + 9 * wave(u, 1, .25), 0); turtle(p, u); lids(p, 22, -20); p.rot('eyeL', 24 * wave(u, 3), 24 * wave(u, 3, .25)).rot('eyeR', 24 * wave(u, 3, .5), 24 * wave(u, 3, .75)); p.rot('jaw', 16 + 6 * wave(u, 2)); brow(p, 12); p.rot('board', -30).rot('knot', -20); paddle(p, u); p.rot('lid', -8 - 8 * wave(u, 2)); p.rot('hat', -14)


f.clip('stun', 2.0, loop=True, fn=stunned, floor='on', follow=HANG[:3])


def reel(p, t, u):
    """One turn too many, and down on the wok."""
    k = float(key(t, (.42, 0.), (.80, 1., 'in'), (.90, .93, 'out'), (1.0, 1., 'in'))); y = float(key(t, (0, 0.), (.55, 1.))); w = 1 - k; q = np.sin(t * 22) * w; p.rot('root', 0, 180 * y, 0).move('root', z=-.35 * ramp(t, 0, .5)); turtle(p, 0., k, 0.); p.move('hips', x=.10 * q, y=-.06 * w).rot('chest', -8 * w, 0, 9 * q).rot('head', 0, 0, -12 * q); lids(p, 22 * k - 26 * w, -20); p.rot('jaw', 18); brow(p, 14); hop(p, .7 * bump(t, .05, .4) + bump(t, .78, 1.0)); vanish(p, 'hot')
    if k < .02:
        a = t * 15; stand(p, (V3(-1.25, 1.55 + .25 * np.sin(a), .25 * np.cos(a)), V3(-.75, .6 + .3 * np.sin(a), .2), V3(0, 0, 1), 'c'), (V3(1.25, 1.55 - .25 * np.sin(a), -.25 * np.cos(a)), V3(.75, .6 - .3 * np.sin(a), .2), V3(0, -1, 0), 'c'), ((-.05, .10 * max(0, np.sin(a)), .10 * np.cos(a), 0), (.05, .10 * max(0, -np.sin(a)), -.10 * np.cos(a), 0)))
    else: paddle(p, 0., k)


f.clip('reel', 1.1, fn=reel, events=dict(land=.80), floor='above', follow=HANG[:3])


def gong(p, t, u):
    """Rings his own shell. Dinner."""
    a = float(key(t, (0, 0.), (.40, 1., 'back'), (.46, 1.), (.54, 0., 'in'))); h = ramp(t, 0, .30) * ramp(t, 1.45, 1.10); b = ramp(t, .54, .56) * np.exp(-max(t - .54, 0) * 3.2) * ramp(t, 1.5, 1.3); r = np.sin((t - .54) * 95) * b; p.move('hips', y=-.03 * h - .05 * bump(t, .54, .75)).rot('hips', 0, 0, 3 * h).rot('chest', -5 * a, 10 * h, 4 * a); p.rot('wok', 2.5 * r, 0, 2.5 * r).size('wok', 1 + .02 * r); p.rot('head', -6 * h, -8 * h, 2 * r); lids(p, 30 * h); brow(p, 5 * h + 6 * r, 5 * h + 9 * bump(t, .7, 1.2) - 6 * r); hop(p, 1.0 * bump(t, .54, .72) + .4 * bump(t, .76, .90) + .15 * abs(r)); p.rot('jaw', 4 + 5 * bump(t, .56, 1.1))
    up, hit = (V3(-1.18, 1.98, .10), V3(-.62, .75, .10), V3(.6, .1, -.6), 'c'), (V3(-1.16, 1.62, .32), V3(.18, .92, -.42), V3(.3, .1, -.9), 'c'); w = mix(p, hit, up, a) if t < .60 else mix(p, hit, STAFF, ramp(t, .95, 1.42)); w = mix(p, STAFF, w, ramp(t, 0, .22)); stand(p, w, mix(p, LOW, (V3(.62, 1.10, .74), V3(-.50, .80, .30), V3(0, -.3, 1), 'c'), h))


f.clip('taunt', 1.5, fn=gong, events=[(.54, 'gong')], follow=HANG)


def bow(p, t, u):
    """First things first."""
    k = ramp(t, .10, .60) * ramp(t, 1.95, 1.50); p.move('hips', y=-.03 * k, z=-.16 * k).rot('hips', 24 * k, 0, 0).rot('chest', 20 * k).rot('neck', 12 * k).rot('head', 10 * k); lids(p, 52 * k); brow(p, 4 * k); p.rot('hat', 4 * k); stand(p, mix(p, STAFF, (V3(-.86, 1.05, .62), V3(.10, 1, .02), V3(-.1, 0, 1), 'r'), k), mix(p, LOW, (V3(.10, 1.08, .74), V3(-.95, .10, .10), V3(0, .3, 1), 'c'), k))


f.clip('bow', 2.05, fn=bow, follow=HANG)


# ---- three cuts: ladle, cleaver, both
def cut(tell, act, low=0.): return tell, act


L1a, L1b, L1c = (V3(-1.16, 1.88, .02), V3(-.72, .62, -.24), V3(.4, .3, .85), 'r'), (V3(-.30, 1.20, 1.02), V3(.55, -.10, .82), V3(.6, -.75, 0), 'c'), (V3(.10, 1.00, .86), V3(.95, -.30, .10), V3(.1, -.95, .0), 'c'); R1 = (V3(.52, 1.12, .78), V3(-.62, .72, .25), V3(-.1, -.3, 1), 'c')


def tell1(p, t, u):
    k = float(key(t, (0, 0.), (.10, -.08), (.38, 1., 'back'))); tr = np.sin(t * 48) * ramp(t, .40, .46) * ramp(t, .62, .55); p.move('hips', y=-.05 * k, x=-.08 * k).rot('hips', -3 * k, -14 * k, -4 * k).rot('chest', -4 * k, -24 * k, -5 * k + .8 * tr).rot('head', 3 * k, 34 * k, 6 * k); lids(p, -12 * k); brow(p, -6 * k, 8 * k); kk = max(k, 0); stand(p, mix(p, STAFF, L1a, kk), mix(p, LOW, R1, kk), ((-.10 * kk, 0, -.16 * kk, 0), (.05 * kk, 0, .20 * kk, 0)))


f.clip('tell_cut1', .65, fn=tell1, follow=HANG)


def do1(p, t, u):
    a = float(key(t, (0, 0.), (.11, .62, 'in'), (.18, 1., 'out'))); r = ramp(t, .40, .80); k = 1 - r; tw = (-1 + 2.1 * a) * k; p.move('hips', y=-.05 * k - .05 * a * k, x=-.08 * (1 - a) * k, z=.16 * a * k).rot('hips', (-3 + 9 * a) * k, 14 * tw, (-4 + 6 * a) * k).rot('chest', (-4 + 12 * a) * k, 24 * tw, (-5 + 8 * a) * k).rot('head', 3 * k, -34 * tw, 0); lids(p, -12 * k); brow(p, -6 * k, 8 * k * (1 - a) - 6 * a * k)
    w = mix(p, L1a, L1b, a / .62) if a < .62 else mix(p, L1b, L1c, (a - .62) / .38); stand(p, mix(p, w, STAFF, r), mix(p, R1, LOW, r), ((-.10 * k, 0, (-.16 + .50 * a) * k, 0), (.05 * k, 0, .20 * k, 0))); hop(p, .4 * bump(t, .10, .30))


f.clip('do_cut1', .85, fn=do1, events=dict(strike=.11), follow=HANG)
R2a, R2b, R2c = (V3(1.24, .92, .02), V3(.95, .16, -.16), V3(.1, -.5, .85), 'r'), (V3(.62, .86, 1.00), V3(.22, -.40, .88), V3(-1, 0, .2), 'c'), (V3(-.22, .98, .92), V3(-.92, -.22, .30), V3(-.3, 0, -.9), 'c'); L2 = (V3(-1.02, 1.06, .62), V3(-.20, .97, .08), V3(-.1, 0, 1), 'r')


def tell2(p, t, u):
    k = float(key(t, (0, 0.), (.08, -.08), (.34, 1., 'back'))); tr = np.sin(t * 50) * ramp(t, .36, .42) * ramp(t, .58, .50); p.move('hips', y=-.27 * k, x=.08 * k).rot('hips', 9 * k, 16 * k, 5 * k).rot('chest', 10 * k, 30 * k, 5 * k + .8 * tr).rot('neck', -8 * k).rot('head', -10 * k, -40 * k, -6 * k); lids(p, -12 * k); brow(p, 8 * k, -6 * k); kk = max(k, 0); stand(p, mix(p, STAFF, L2, kk), mix(p, LOW, R2a, kk), ((-.16 * kk, 0, .24 * kk, 0), (.16 * kk, 0, -.18 * kk, 0)))


f.clip('tell_cut2', .60, fn=tell2, follow=HANG)


def do2(p, t, u):
    a = float(key(t, (0, 0.), (.11, .60, 'in'), (.19, 1., 'out'))); r = ramp(t, .40, .80); k = 1 - r; tw = (1 - 2.1 * a) * k; p.move('hips', y=-.27 * k, x=(.08 - .12 * a) * k, z=.14 * a * k).rot('hips', (9 + 6 * a) * k, 16 * tw, (5 - 9 * a) * k).rot('chest', (10 + 8 * a) * k, 30 * tw, (5 - 8 * a) * k).rot('neck', -8 * k).rot('head', (-10 - 8 * a) * k, -40 * tw, 0); lids(p, -12 * k); brow(p, 8 * k * (1 - a) - 6 * a * k, -6 * k)
    w = mix(p, R2a, R2b, a / .60) if a < .60 else mix(p, R2b, R2c, (a - .60) / .40); stand(p, mix(p, L2, STAFF, r), mix(p, w, LOW, r), ((-.16 * k, 0, .24 * k, 0), (.16 * k, 0, (-.18 + .46 * a) * k, 0)))


f.clip('do_cut2', .85, fn=do2, events=dict(strike=.11), follow=HANG)
L3a, R3a = (V3(-.66, 2.36, .24), V3(-.30, .90, -.30), V3(0, .4, .9), 'c'), (V3(.66, 2.36, .26), V3(.30, .90, -.30), V3(-.45, .3, .85), 'c'); L3b, R3b = (V3(-.40, .62, 1.10), V3(.04, -.16, .98), V3(0, -1, -.1), 'r'), (V3(.40, .62, 1.12), V3(.02, -.34, .94), V3(0, -1, -.3), 'r')


def tell3(p, t, u):
    k = float(key(t, (0, 0.), (.12, -.14), (.46, 1., 'back'))); tr = np.sin(t * 46) * ramp(t, .48, .56) * ramp(t, .78, .70); p.move('hips', y=.05 * k, z=-.10 * k).rot('hips', -7 * k).rot('chest', -13 * k, 0, .9 * tr).rot('neck', 6 * k).rot('head', 12 * k); lids(p, -24 * k); brow(p, 10 * k); p.rot('jaw', 14 * k); kk = max(k, 0); stand(p, mix(p, STAFF, L3a, kk), mix(p, LOW, R3a, kk), ((-.12 * kk, 0, .12 * kk, 0), (.12 * kk, 0, -.10 * kk, 0)))


f.clip('tell_cut3', .80, fn=tell3, follow=HANG)


def do3(p, t, u):
    a = float(key(t, (0, 0.), (.13, 1., 'in'))); r = ramp(t, .62, 1.10); g, w = 1 - a, a * (1 - r); b = bump(t, .13, .34); p.move('hips', y=.05 * g - .26 * w + .04 * b, z=-.10 * g + .20 * w).rot('hips', -7 * g + 16 * w).rot('chest', -13 * g + 22 * w - 4 * b).rot('neck', 6 * g - 10 * w).rot('head', 12 * g - 24 * w); lids(p, -24 * g - 14 * w); brow(p, 10 * g - 9 * w + 12 * b); p.rot('jaw', 14 * g + 12 * w); hop(p, 1.1 * b + .4 * bump(t, .36, .50))
    mid = lambda A, B, s: mix(p, A, B, a) if t > .13 else (lambda q: (q[0] + V3(0, .15, .55) * np.sin(np.pi * a), q[1], q[2]))(mix(p, A, B, a))                                                          # noqa: E731
    stand(p, mix(p, mid(L3a, L3b, -1), STAFF, r), mix(p, mid(R3a, R3b, 1), LOW, r), ((-.12 * (g + w), 0, .12 * g + .30 * w, 0), (.12 * (g + w), 0, -.10 * (g + w), 8 * w)))


f.clip('do_cut3', 1.15, fn=do3, events=dict(strike=.13), follow=HANG)


# ---- the spin
def rev(p, t, u):
    """Hop, everything in, clang; then the rim starts to glow."""
    k = float(key(t, (.10, 0.), (.40, 1.))); y = .46 * bump(t, .12, .44); a = -360 * float(key(t, (.46, 0.), (.90, 1., 'in'))); q = bump(t, .43, .60); h = ramp(t, .46, .84); p.rot('root', 0, a, 0); c = bump(t, 0, .20); p.move('hips', y=-.16 * c).rot('chest', 10 * c); tuck(p, k, y, (6 * q * np.sin(t * 50) + 1.2 * h * np.sin(t * 60), 6 * q * np.cos(t * 50)) if k >= 1 else (0, 0)); lids(p, 30 * k - 14 * c)
    e = ramp(t, .16, .46); stand(p, mix(p, STAFF, OUT_L, e), mix(p, LOW, OUT_R, e), hot=h); crown(p, ramp(k, .3, 1.), .22 * q, rot((0, 0, 0)))


f.clip('tell_wokspin', .90, fn=rev, events=[(.43, 'land')], floor='above')


def spin(p, t, u):
    """The wok, the knives, and a very calm hat."""
    p.rot('root', 0, -360 * u, 0); tuck(p, 1., .02 + .008 * wave(u, 2), (3.0 * wave(u, 1), 3.0 * wave(u, 1, .25))); lids(p, 30); stand(p, OUT_L, OUT_R, hot=1. + .5 * max(0, wave(u, 3))); p.rot('hot', 0, 0, 26 * wave(u, 1)); crown(p, 1., .012 * abs(wave(u, 2)), rot((0, 0, 2 * wave(u))))


f.clip('do_wokspin', .40, loop=True, fn=spin, events=dict(strike=.05))


# ---- the throw
BEAK = lambda p: (p.where('head', (-.26, 1.985, .86)), _ortho(p.world()[0][p.sk.i('head')]) @ look((1, .03, .10), (0, -1, .2)))   # noqa: E731    where the cleaver waits: handle in the beak
WIND = V3(1.30, 1.22, -.52); LEFT = (V3(-1.10, 1.52, .55), V3(-.25, .95, .20), V3(-.1, 0, 1), 'c')


def hold(p, pos, n, s=1.):
    """The wok in the right hand: n = the way its open side looks. Returns the hand's place on its rim."""
    M = look((0, 1, 0), n) if abs(unit(n)[1]) < .95 else look((0, 0, -1), n); put(p, 'wok', pos, M, s); return pos


def wind(p, t, u):
    """Takes off his shell, the cleaver goes in the beak, and round he winds."""
    k = float(key(t, (.18, 0.), (.62, 1., 'back'))); m = ramp(t, .0, .20); g = ramp(t, .0, .30); tr = np.sin(t * 44) * ramp(t, .66, .72) * ramp(t, .95, .86); kk = max(0, k); p.move('hips', y=-.03 * g - .17 * k, x=.12 * k).rot('hips', 4 * k, 24 * k, 4 * k).rot('chest', 6 * k, 38 * k, 6 * k + tr).rot('neck', 0, -12 * k).rot('head', -4 * k, -46 * k, -5 * k); lids(p, -16 * k); brow(p, 8 * k, -4 * k); p.rot('jaw', 9 * m)
    A = p.where('wok'); n0 = _ortho(p.world()[0][p.sk.i('wok')]) @ V3(0, 0, 1); e = ramp(k, 0, 1); C = A * (1 - e) + WIND * e + V3(.25, .55, -.10) * np.sin(np.pi * e); n = unit(n0 * (1 - e) + V3(-.35, .90, .25) * e + V3(0, .2, 0)); grab = ramp(t, .04, .20); hold(p, C, n) if e > 0 else None; rim = C + unit(V3(.62, .9, .5) * (1 - e) + V3(-.40, -.05, .55) * e) * .93
    stand(p, mix(p, STAFF, LEFT, kk), mix(p, LOW, (rim, unit(np.cross(n, C - rim)), n), grab), ((-.10 * kk, 0, .26 * kk, 0), (.12 * kk, 0, -.22 * kk, 0))); b, M = BEAK(p); c = p.where('cleaver'); Q = _ortho(p.world()[0][p.sk.i('cleaver')]); put(p, 'cleaver', c * (1 - m) + b * m, _ortho(Q * (1 - m) + M * m + 1e-6 * np.eye(3)))


f.clip('tell_throwwok', 1.0, fn=wind, follow=HANG)


def throw(p, t, u):
    """Away. A moment without a shell. Back."""
    a = float(key(t, (0, 0.), (.14, .72, 'in'), (.26, 1., 'out'))); r = ramp(t, .62, .95); c = ramp(t, 1.12, 1.34) * ramp(t, 1.80, 1.55); k = (1 - r); tw = (1 - 2.0 * a) * k; back = ramp(t, 1.46, 1.74); p.move('hips', y=-.20 * k + .05 * bump(t, .1, .3) - .06 * bump(t, 1.40, 1.62), x=.12 * (1 - a) * k, z=.16 * a * k).rot('hips', (4 + 8 * a) * k, 24 * tw, 4 * k * (1 - a)).rot('chest', (6 + 8 * a) * k - 5 * c, 38 * tw + 10 * c, 6 * (1 - a) * k).rot('neck', 0, -12 * tw).rot('head', -4 * k - 6 * c, -46 * tw + 6 * c, 0); lids(p, -16 * max(k, c) + 40 * bump(t, .80, .94) + 40 * bump(t, .98, 1.10)); brow(p, 8 * k, -4 * k + 12 * bump(t, .7, 1.2)); p.rot('jaw', 9 * ramp(t, 1.86, 1.70)); hop(p, .8 * bump(t, 1.42, 1.60) + .9 * bump(t, 1.72, 1.86))
    FLY = V3(.42, 1.45, 1.55); home = p.where('wok'); hM = _ortho(p.world()[0][p.sk.i('wok')]); hand = None
    if t < .15: e = min(1., a / .72); C = WIND * (1 - e) + FLY * e + V3(.75, .10, .30) * np.sin(np.pi * e); n = unit(V3(-.35, .90, .25) * (1 - e) + V3(.05, 1., .12) * e); hold(p, C, n); q = C + unit(V3(-.40, -.05, .55) * (1 - e) + V3(.1, -.05, -1.) * e) * .93; hand = (q, unit(np.cross(n, C - q)), n)
    elif t < 1.40: vanish(p, 'wok')
    else:
        e = ramp(t, 1.40, 1.46); C0 = V3(1.10, 1.95, 1.15) * (1 - e) + V3(1.22, 1.75, .55) * e; C = C0 * (1 - back) + home * back + V3(.42, .42, 0) * np.sin(np.pi * back); n = unit(V3(-.45, .30, -.85) * (1 - back) + (hM @ V3(0, 0, 1)) * back + V3(0, .55, 0) * np.sin(np.pi * back)); hold(p, C, n, .55 + .45 * e) if back < 1 else None; q = C + unit(V3(-.30, -.60, -.10) * (1 - back) + V3(.75, .35, .2) * back) * .90; hand = (q, unit(np.cross(n, C - q)), n)
    away = (V3(.30, 1.30, 1.05), V3(-.30, .50, .80), V3(0, -1, .3), 'r'); reach = (V3(1.15, 1.75, .72), V3(-.2, .9, -.3), V3(-.5, 0, .8), 'r'); easy = (V3(.98, 1.05, .42), V3(.1, -.5, .8), V3(0, -.8, -.6), 'c'); w = mix(p, mix(p, away, easy, r), reach, c if t < 1.5 else 1.)
    if hand is not None: w = hand if t < .15 else mix(p, w, hand, ramp(t, 1.36, 1.46))
    w = mix(p, w, LOW, ramp(t, 1.72, 1.92)); stand(p, mix(p, LEFT, STAFF, r), w, ((-.10 * k, 0, .26 * k, 0), (.12 * k, 0, (-.22 + .30 * a) * k, 0))); m = ramp(t, 1.92, 1.74); b, M = BEAK(p); c_ = p.where('cleaver'); Q = _ortho(p.world()[0][p.sk.i('cleaver')]); put(p, 'cleaver', c_ * (1 - m) + b * m, _ortho(Q * (1 - m) + M * m + 1e-6 * np.eye(3))) if m > 0 else None


f.clip('do_throwwok', 1.95, fn=throw, events=[(.14, 'fire'), (1.44, 'catch')], follow=HANG)


def rest(p, t, u):
    """One last bow, and he pulls the wok over himself."""
    c = ramp(t, 0, .30) * ramp(t, .62, .42); k = float(key(t, (.36, 0.), (.80, 1., 'in'))); q = np.exp(-max(0, t - .80) * 5) * (t > .80); lids(p, 52 * ramp(t, 0, .25)); p.rot('chest', 20 * c).rot('head', 10 * c).move('hips', y=-.12 * bump(t, .2, .6)); tuck(p, k, .16 * bump(t, .42, .78), (9 * q * np.sin(t * 34), 9 * q * np.cos(t * 34)) if k >= 1 else (0, 0)); e = ramp(t, .34, .80)
    stand(p, mix(p, STAFF, (V3(-.70, .30, .30), V3(-.90, -.10, .45), V3(0, 1, .2), 'r'), e), mix(p, LOW, (V3(.70, .30, .30), V3(.90, -.16, .42), V3(.2, 0, 1), 'r'), e)); crown(p, ramp(t, .50, .98), .10 * bump(t, .98, 1.15))


f.clip('die', 1.4, fn=rest, events=dict(land=.80), floor='above', follow=HANG[:3])

f.hit('wok', 'box', (1.94, 1.94, .50), (0, 0, -.17), 'armor'); f.hit('chest', 'box', (1.70, 1.36, 1.10), (0, .10, .16)); f.hit('head', 'box', (.86, 1.10, .84), (0, .06, .12), 'weak'); f.hit('legL', 'capsule', (.26, .86), (-.09, -.32, .06)); f.hit('legR', 'capsule', (.26, .86), (.09, -.32, .06)); f.hit('foreL', 'capsule', (.22, .84), (0, -.10, .16)); f.hit('foreR', 'capsule', (.22, .84), (0, -.10, .16)); f.hit('ladle', 'capsule', (.09, 1.9), (0, .02, 0), 'armor')
f.point('mouth', 'head', (0, 1.98, .98), model=True); f.point('wok', 'wok', WC, model=True); f.point('blade', 'cleaver', HR + (0, .52, .20), model=True); f.point('scoop', 'ladle', HL + (0, .87, .05), model=True)

if __name__ == '__main__': f.main()

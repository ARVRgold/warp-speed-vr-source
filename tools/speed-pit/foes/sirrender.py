"""SIR RENDER: a knight who gives up. Then he does not. A white flag (his own underpants) on a lance, a helmet like a loudspeaker, always on tiptoe. The glowing glove that holds the flag = hit it. Origin between the feet."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))                                                    # noqa: E401,E702
from _f8 import *                                                                                                                 # noqa: F401,F403

f = Foe('sirrender', 'SIR RENDER', 'He gives up. Give him a second.', floor=FLOOR, size=1.9, radius=.40, height=1.95, tex=1024, pen=.0078, accent='#5a8aff', stats=dict(hp=160, speed=1.6), stride=1.10, aim='head', aimLimit=(45, 25), outline=1.1, pitch=6)
HIP, KN, AN, NE = .83, .47, .115, 1.36
f.bone('root', None, (0, 0, 0)); f.bone('hips', 'root', (0, .90, 0)); f.bone('chest', 'hips', (0, 1.05, 0)); f.bone('head', 'chest', (0, 1.40, .01)); f.bone('visor', 'head', (0, 1.64, .02)); f.bone('plume', 'head', (0, 1.83, -.06)); f.bone('plume2', 'plume', (0, 1.93, -.20))
SH, EL, WR = V3(-.285, 1.300, .0), V3(-.395, 1.085, -.02), V3(-.385, .960, .175)
for s, q in ((-1, 'L'), (1, 'R')):
    m = V3(-s, 1, 1); f.bone('arm' + q, 'chest', SH * m); f.bone('fore' + q, 'arm' + q, EL * m); f.bone('hand' + q, 'fore' + q, WR * m); f.bone('leg' + q, 'hips', (s * .115, HIP, 0)); f.bone('shin' + q, 'leg' + q, (s * .125, KN, .030)); f.bone('foot' + q, 'shin' + q, (s * .130, AN, -.01)); f.bone('brow' + q, 'head', (s * .070, 1.715, .175))
HD, HS = (-18, 0, 4), .205; GR = mitt_hole(WR, HD, HS) * (-1, 1, 1); f.bone('lance', 'handR', tuple(GR)); f.bone('flag', 'lance', tuple(GR + (.02, 1.40, 0))); f.bone('flag2', 'flag', tuple(GR + (.33, 1.36, 0)))

# ---- body: a tin belly
TR = turned([(0, .885), (.150, .885), (.196, .955), (.235, 1.060), (.245, 1.150), (.226, 1.255), (.170, 1.340), (.105, 1.372), (0, 1.375)], 18, zones=['mail'] + ['steel'] * 6 + ['mail']).warp(lambda P: P * (1, 1, .86) + np.stack([0 * P[:, 0], 0 * P[:, 0], .035 * np.exp(-((P[:, 1] - 1.10) / .13) ** 2) * (P[:, 2] > 0)], 1))
f.add('torso', TR, 'steel', 'chest', line=1., contact=.5); f.add('gorget', merge(ring((0, 1.372, .0), .112, .030, 14, 5)), 'white', 'chest', line=.8, contact=.5)
f.add('belt', ring((0, .945, .008), .186, .026, 16, 5), 'strap', 'hips', line=.8, contact=.5); f.add('buckle', plate([(-.042, -.034), (.042, -.034), (.042, .034), (-.042, .034)], .022, .008, at=(0, .945, .205)), 'gold', 'hips', line=.7, contact=.3)
f.add('hipmail', turned([(0, .800), (.150, .790), (.182, .86), (.180, .945), (0, .95)], 16).at(scale=(1, 1, .90)), 'mail', 'hips', line=.8, contact=.5)
f.add('tassL', merge(*[sheet(lambda u, v, a=a: np.stack([np.sin(np.radians(a + (u - .5) * 52)) * (.198 + .055 * v), .935 - .205 * v - .02 * np.cos((u - .5) * 3.1) * v, np.cos(np.radians(a + (u - .5) * 52)) * (.186 + .055 * v)], 1), 3, 2, .020) for a in (-28, -88, -150)]), 'white', lambda V: dict(hips=1 - .5 * ss(.90, .74, V[:, 1]), legL=.5 * ss(.90, .74, V[:, 1])), line=.9, contact=.5); f.mirror('tassL')
PD = lambda m: m                                                                                                                   # noqa: E731
f.add('pauldL', merge(cupola(.128, 0, 96, 12, 4, .016).at((0, 0, 0), (-90, 0, 0)).at((-.292, 1.300, 0), (0, 0, 24), scale=1), ring((-.302, 1.300, 0), .118, .017, 12, 5, (0, 0, 24))), 'white', lambda V: dict(chest=.55 + 0 * V[:, 0], armL=.45 + 0 * V[:, 0]), line=.9, contact=.5); f.mirror('pauldL')
# ---- limbs
f.add('armL', pipe([SH + (.05, .0, 0), SH, EL, WR], [.060, .062, .052, .050], 8, 9), 'mail', Chain(['armL', 'foreL'], tuple(WR), .6), line=.8, contact=.6); f.mirror('armL'); f.add('elbowL', globe(tuple(EL + (-.012, 0, -.012)), (.066, .068, .066), 8, 6), 'steel', 'foreL', line=.8, contact=.4); f.mirror('elbowL')
FA = look(WR - EL); f.add('vambL', turned([(.052, -.02), (.062, -.02), (.078, .135), (.066, .140)], 10, at=tuple(EL + (WR - EL) * .35), R=FA), 'steel', 'foreL', line=.8, contact=.5); f.mirror('vambL')
G = Sculpt(res=.0095, zone='glove', bone='handL'); mitt(G, WR, HD, HS, 'handL', curl=1.); f.sculpt('handL', G, tris=300, weights='handL', dens=1.1)
G2 = Sculpt(res=.0095, zone='rune', bone='handR'); mitt(G2, WR, HD, HS, 'handR', 'rune', curl=1.); f.sculpt('handR', G2, tris=300, weights='handR', dens=1.1)
f.add('thighL', pipe([(-.110, .90, 0), (-.115, HIP, 0), (-.125, KN, .030), (-.130, AN, -.01)], [.086, .092, .070, .058], 8, 9), 'mail', Chain(['legL', 'shinL'], (-.130, AN, -.01), .7), line=.8, contact=.6); f.mirror('thighL')
f.add('kneeL', merge(globe((-.125, KN, .050), (.074, .080, .066), 9, 6)), 'white', 'shinL', line=.8, contact=.4); f.mirror('kneeL'); f.add('greaveL', turned([(.066, 0), (.086, .010), (.098, .16), (.086, .285), (.072, .290)], 10, at=(-.130, .125, -.002)), 'steel', 'shinL', line=.8, contact=.5); f.mirror('greaveL')
f.add('shoeL', merge(pipe([(-.130, .075, -.085), (-.130, .078, -.02), (-.138, .062, .075), (-.146, .050, .165), (-.152, .075, .245), (-.150, .125, .262)], [.044, .072, .066, .050, .026, .010], 8, 9, flat=[1, 1, 1.1, 1.15, 1, 1])).warp(lambda P: P * (1, 1, 1) + np.stack([0 * P[:, 0], np.maximum(0, .004 - P[:, 1]), 0 * P[:, 0]], 1)), 'white', 'footL', line=.9, contact=.5); f.mirror('shoeL')
# ---- the helmet: a loudspeaker cabinet with a face behind it
HP = [(.135, 1.415), (.188, 1.432), (.200, 1.52), (.198, 1.66), (.185, 1.755), (.135, 1.825), (.060, 1.852), (0, 1.856)]; f.add('helm', turned([(0, 1.415)] + HP, 18, zones=['maw', 'white'] + ['steel'] * 6).warp(lambda P: P * (1, 1, 1.0)), 'steel', 'head', line=1., contact=.5)
f.add('slit', sheet(lambda u, v: np.stack([np.sin(np.radians(130 * (u - .5))) * .207, 1.622 + .108 * v, np.cos(np.radians(130 * (u - .5))) * .207], 1), 9, 1, .016), 'dark', 'head', line=.5, contact=.1)
f.eye('eyeL', (-.066, 1.676, .186), .056, 'head', deg=(0, -10, 0), iris='#ffb01f', pupil=.36, irisr=.58, white='#ffffff', lid='#3a4ac8', lidopen=58, lidtilt=14, low='#3a4ac8', lowopen=54, glow=1., dens=1.5, n=10)
f.add('browL', plate([(-.066, -.020), (.054, .012), (.060, .050), (-.058, .022)], .030, .008).at((-.074, 1.742, .200), (0, -20, 0)), 'browz', 'browL', line=.4, contact=.1); f.mirror('browL')
f.add('grille', turned([(0, .016), (.060, .012), (.106, -.006), (.110, .026), (.142, .026), (.146, -.030), (.105, -.04)], 18, at=(0, 1.525, .186), deg=(86, 0, 0), zones=['cone', 'cone', 'rimz', 'rimz', 'rimz', 'rimz']), 'cone', 'visor', line=.6, contact=.3); f.add('bolts', same([globe((s * .196, 1.66, .035), (.030, .030, .030), 8, 5) for s in (-1, 1)]), 'gold', 'head', line=.7, contact=.4)
f.add('comb', pipe([(0, 1.80, .12), (0, 1.868, .05), (0, 1.878, -.05), (0, 1.80, -.15)], [.012, .024, .024, .014], 6, 7), 'white', 'head', line=.8, contact=.4)
f.add('plume', merge(*[horn((0, 1.835, -.045), tip, r, bend=b, n=6, rows=6, flat=.5, power=.65) for tip, r, b in (((0, 1.955, -.42), .085, (0, .155, -.02)), ((.03, 1.80, -.40), .070, (.02, .11, -.05)), ((-.03, 2.06, -.27), .070, (-.01, .06, .03)))]), 'plume', lambda V: (lambda k: dict(plume=1 - k, plume2=k))(ss(-.12, -.28, V[:, 2])), line=.9, contact=.4, wobble=.5)
# ---- the lance and the flag
X, Y, Z = GR; f.add('lance', merge(turned([(0, -.80), (.026, -.80), (.036, -.70), (.026, -.20), (.028, .28), (.100, .20), (.112, .235), (.034, .40), (.022, 1.54), (0, 1.56)], 10, at=(X, Y, Z), zones=['gold', 'gold', 'pole', 'pole', 'gold', 'gold', 'gold', 'pole', 'pole']), globe((X, Y + 1.585, Z), (.036, .036, .036), 8, 6).zoned('gold')), 'pole', 'lance', line=.8, contact=.4)
def cloth(x0, x1, y0, y1, z=.02): return lambda u, v: np.stack([X + .02 + x0 + (x1 - x0) * u, Y + y0 + (y1 - y0) * v - .10 * (x0 + (x1 - x0) * u) ** 2, Z + z * np.sin((x0 + (x1 - x0) * u) * 15 + v)], 1)      # noqa: E302
f.add('flag', merge(sheet(cloth(0, .30, 1.10, 1.52), 5, 4, .016), sheet(cloth(.29, .52, 1.34, 1.54), 4, 3, .016), sheet(cloth(.29, .52, 1.08, 1.28), 4, 3, .016)), 'cloth', lambda V: (lambda k, j: dict(lance=(1 - k), flag=k * (1 - j), flag2=k * j))(ss(X + .02, X + .12, V[:, 0]), ss(X + .22, X + .42, V[:, 0])), line=.9, contact=.2, wobble=.4)

f.coat('steel', '#2f5cf0', shade='#1a1a90', hi='#c8e8ff', dots=.8, shine=.35, scuff=.12, grime=0); f.coat('white', '#f4f6ff', shade='#8a8ae0', hi='#ffffff', dots=.7, shine=.25, scuff=.08, grime=0); f.coat('mail', '#6a3ac0', shade='#2a1070', hi='#c0a0ff', **N0); f.coat('strap', '#ff4f8a', shade='#9a1a70', hi='#ffc8d8', **N0); f.coat('gold', '#ffc62a', shade='#c0481c', hi='#fff8c0', shine=.5, **N0)
f.coat('browz', '#ffffff', shade='#8a8ae0', line=.4, ao=.3, **N0); f.coat('rimz', '#f4f6ff', shade='#8a8ae0', line=.5, ao=.3, crease=.3, **N0); f.coat('glove', '#f4f6ff', shade='#8a8ae0', hi='#ffffff', shine=.15, **N0); f.coat('maw', '#2a1050', shade='#14062a', light=0, **N0); f.coat('dark', '#24105a', shade='#120638', light=0, **N0); f.coat('cone', '#3a2a90', shade='#1a0c50', hi='#9a8aff', shine=.15, **N0); f.coat('plume', '#ff4fa0', shade='#a0188a', hi='#ffd0e8', **N0); f.coat('pole', '#ffffff', shade='#a88ae0', hi='#ffffff', shine=.2, **N0); f.coat('cloth', '#ffffff', shade='#a8b0f0', hi='#ffffff', glow=.18, **N0); hotrune(f, 'rune')


def heart(cv): cv.shape([(x * 2.6, y * 2.6 + 3) for x, y in [(16 * np.sin(a) ** 3, 13 * np.cos(a) - 5 * np.cos(2 * a) - 2 * np.cos(3 * a) - np.cos(4 * a)) for a in np.linspace(0, TAU, 26)[:-1]]], '#ff4f8a', line=1.6)


@f.under
def pattern(t):
    P = t.P; T = t.at('torso') * t.at('steel'); t.fill(T * t.edge(np.abs(P[:, 0]) - .075 - .03 * np.cos((P[:, 1] - 1.1) * 9)) * (P[:, 2] > 0), '#f4f6ff'); m = t.at('mail'); a = np.arctan2(P[:, 0], P[:, 2]); t.fill(m * (np.hypot(np.mod(P[:, 1] / .030, 1) - .5, np.mod((P[:, 0] + P[:, 2]) / .034 + .5 * np.mod(np.floor(P[:, 1] / .030), 2), 1) - .5) > .40) * .7, '#3a1a88')
    p = t.at('pole'); t.fill(p * t.bands(P[:, 1] + (np.arctan2(P[:, 0] - X, P[:, 2] - Z)) * .16 / TAU, .16, .42), '#ff5a9a'); c = t.at('cone'); r = np.hypot(P[:, 0], P[:, 1] - 1.525); g = np.hypot(np.mod(P[:, 0] / .026 + .5 * np.mod(np.floor((P[:, 1] - 1.525) / .023), 2), 1) - .5, np.mod((P[:, 1] - 1.525) / .023, 1) - .5); t.fill(c * (r < .100) * t.edge((g - .33) * .026), '#0e0430'); q = t.at('plume'); t.fill(q * t.bands(P[:, 2] * 1.0 + .3 * P[:, 1], .085, .35), '#ff9ad0')
    w = t.at('cloth'); t.fill(w * t.edge(np.abs(P[:, 0] - X - .055) - .024), '#ff4f8a'); t.fill(w * t.edge(X + .515 - P[:, 0]), '#ff4f8a')


@f.over
def ink(t):
    P = t.P; T = t.at('torso') * t.at('steel'); t.fill(T * t.line(np.abs(P[:, 0]) - .075 - .03 * np.cos((P[:, 1] - 1.1) * 9), .0045) * (P[:, 2] > 0), '#14104a'); t.decal((0, 1.13, .25), (0, 0, 1), .125, heart, on='torso', depth=.10); h = t.at('helm') * t.at('steel'); t.fill(h * t.line(P[:, 1] - 1.745, .005), '#14104a'); t.fill(h * t.line(P[:, 0], .005) * (P[:, 2] < 0), '#14104a')
    for x, y, d in ((.17, 1.41, 0), (.17, 1.21, 20), (.40, 1.44, -15), (.40, 1.18, 10)): [t.decal((X + .02 + x, Y + y - .10 * x * x, Z + s * .02), (0, 0, s), .10, heart, on='cloth', depth=.045) for s in (-1, 1)]
    for s in (-1, 1): a = np.arctan2(P[:, 0], P[:, 2]); t.fill(t.at('helm') * t.edge(np.hypot(P[:, 0] - s * .185, P[:, 1] - 1.50 - 0) - .010) * 0, '#14104a')


SW = [(['plume', 'plume2'], 1.9, .2, .9), (['flag', 'flag2'], 1.5, .2, .9)]
TT = dict(tip=34, high=.105)                                                                                                       # always on tiptoe


def stance(p, y=0., z=0., tip=34, wide=.02, a=0., b=0.): k = tip / 34; p.move('hips', y=y + .080 * k, z=z); return legs(p, (wide, .105 * k + a, .03, tip), (wide, .105 * k + b, -.03, tip))
def grip(p, x=0., y=0., z=0.): p.face('lance', x=x, y=y, z=z); return p                                                            # the lance keeps its own attitude in the world       # noqa: E302
def worry(p, k): p.rot('browL', 0, 0, 24 * k); p.rot('browR', 0, 0, -24 * k); p.move('browL', y=.012 * k); p.move('browR', y=.012 * k); return p      # noqa: E302
def wave_(p, u, k=1., n=1): sway(p, u, ['flag', 'flag2'], 24 * k, n, .22); return p                                                   # noqa: E302


def idle(p, t, u): b = wave(u, 2); p.rot('hips', 4, 7 * wave(u, 1), 3 * wave(u, 1, .1)); stance(p, .010 * b); p.rot('chest', 4 + 2 * b); p.rot('head', -4, 26 * np.sin(TAU * u) + 6 * wave(u, 3), 3 * wave(u, 2, .2)); arm2(p, 'R', 6 * b, 4); arm2(p, 'L', -30 + 6 * b, -6, 52, 26); worry(p, .8 + .2 * b); blink(p, u, .3, .36); grip(p, -4 + 3 * b, 0, -6 + 2 * wave(u, 1)); wave_(p, u, 1, 2)
f.clip('idle', 2.2, loop=True, fn=idle, follow=SW)


def move(p, t, u): b = np.cos(TAU * 2 * u); p.move('hips', y=.075 + .022 * b); p.rot('hips', 8, 9 * np.cos(TAU * u), 5 * wave(u, 1)); gait2(p, u, 1.10, .13, .52, 14, tip=38, high=.105); p.rot('chest', 6, -12 * np.cos(TAU * u)); p.rot('head', -12, 20 * wave(u, 1, .1)); arm2(p, 'R', 10 * wave(u, 1), 6); arm2(p, 'L', -34 - 20 * np.cos(TAU * u), -4, 58, 22); worry(p, .7); grip(p, 8 + 4 * b, 0, -8); wave_(p, u, .8, 2)
f.clip('move', .80, loop=True, fn=move, events=dict(step=.02), follow=SW)
f.clip('spawn', 1.1, fn=lambda p, t, u: (lambda k: (p.move('hips', y=-.52 * (1 - k)), p.rot('hips', 24 * (1 - k)), p.size('root', key(t, (0, .02), (.22, 1, 'out'), (1.1, 1))), legs(p, (.02, .105 * k, .03, 34 * k), (.02, .105 * k, -.03, 34 * k)), p.move('hips', y=.080 * k), p.rot('head', 30 * (1 - k)), arm2(p, 'L', -120 * bump(t, .45, 1.1), 20 * bump(t, .3, 1.), 30), p.rot('visor', 0, 0, 0), worry(p, k), grip(p, 30 * bump(t, .1, .8), 0, -6), wave_(p, u, 1.6, 2)))(key(t, (0, 0), (.25, 0), (.62, 1, 'back'), (1.1, 1))), follow=SW)
f.clip('hurt', .25, fn=lambda p, t, u: (p.rot('hips', -12 * hit(u), 8 * hit(u)), stance(p), p.rot('chest', -10 * hit(u)), p.rot('head', -18 * hit(u), 14 * hit(u), 0), arm2(p, 'L', -20 * hit(u), 40 * hit(u), 20 * hit(u)), arm2(p, 'R', 0, 12 * hit(u)), p.rot('lidL', 60 * hit(u)), p.rot('lidR', 60 * hit(u)), grip(p, -14 * hit(u))), follow=SW)
f.clip('stun', 1.5, loop=True, fn=lambda p, t, u: (p.rot('hips', 5 * wave(u, 1), 0, 7 * wave(u, 1, .25)), legs(p, (.08, 0, .06, 0), (.08, 0, -.05, 0)), p.move('hips', y=-.03), p.rot('chest', 14, 0, 8 * wave(u, 1, .1)), p.rot('head', 8, 360 * u, 8 * wave(u, 1)), arm2(p, 'L', 0, 8, 0), arm2(p, 'R', -10, 10, 0), spin_eyes(p, u, 22, 2), grip(p, 10, 0, -22 + 8 * wave(u, 1, .2)), wave_(p, u, .6, 1)), follow=SW)


def taunt(p, t, u): k = key(t, (0, 0), (.22, 1, 'back'), (1.05, 1), (1.4, 0)); w = np.sin(t * 15) * k; stance(p, .03 * k); arm2(p, 'L', -70 * k, 46 * k, 70 * k, 0, 20 * w); arm2(p, 'R', -10 * k, 30 * k, 20 * k); p.rot('head', -8 * k, 0, 18 * k + 5 * w); p.rot('chest', -8 * k); worry(p, 1.2 * k); grip(p, 0, 0, -10 * k + 20 * w); wave_(p, u, 1.6 * k, 3)
f.clip('taunt', 1.4, fn=taunt, follow=SW)


def giveup(p, t, u):                                                                                                              # on one knee, the flag goes to and fro
    w = wave(u, 2); p.move('hips', y=-.30, z=-.02); p.rot('hips', 6, 4 * wave(u, 1)); legs(p, (.05, 0, .26, 0), (.03, .03, -.32, 62)); p.rot('chest', 8 + 2 * w); p.rot('head', -14, 8 * wave(u, 1), 10 + 4 * wave(u, 2, .2)); arm2(p, 'L', -70, -10, 84, 40, 6 * w); arm2(p, 'R', -52, 22, 34); worry(p, 1.5); grip(p, 4, 0, 26 * w); wave_(p, u, 1.3, 2); blink(p, u, .1, .18); blink(p, u, .24, .32); return p


f.clip('giveup', 1.6, loop=True, fn=giveup, follow=SW)
f.clip('tell_lunge', .7, fn=lambda p, t, u: (lambda k, s, h: (p.move('hips', y=-.14 * k + .080 * (1 - k), z=-.16 * k), p.rot('hips', 6 * k, 34 * k), legs(p, (.06 * k, .105 * (1 - k), .03 + .20 * k, 34 * (1 - k)), (.08 * k, .105 * (1 - k), -.03 - .30 * k, 34 * (1 - k))), p.rot('chest', 10 * k, 16 * k), p.rot('head', 0, -48 * k + h, 0), arm2(p, 'R', 46 * k, 26 * k, 40 * k), arm2(p, 'L', -76 * k, 10 * k, 30 * k, 10 * k), worry(p, 1 - 2.2 * k), p.rot('lidL', 14 * k), p.rot('lidR', 14 * k), grip(p, 87 * k + s, 0, 0), wave_(p, u, .3 * k, 2)))(key(t, (0, 0), (.24, 0), (.50, 1, 'back'), (.7, 1)), 2.5 * tremble(t, .45, .52, .7), 40 * np.sin(np.clip(t / .3, 0, 1) * TAU)), follow=SW[:1])


def lunge(p, t, u):
    k = 1 - ramp(t, .42, .95); g = key(t, (0, 0), (.18, 1, 'in'), (.42, 1), (1., 0)); y = -.14 * k + .080 * (1 - k)
    p.move('root', z=.62 * g); p.move('hips', y=y - .06 * g, z=-.16 * k * (1 - g) + .10 * g); p.rot('hips', 6 * k + 14 * g, 34 * k * (1 - 2 * g)); legs(p, (.06 * k, .105 * (1 - k), .03 + .20 * k + .22 * g, 34 * (1 - k)), (.08 * k, .105 * (1 - k), -.03 - .30 * k - .20 * g, 34 * (1 - k) + 34 * g)); p.rot('chest', 10 * k, 16 * k * (1 - 2.4 * g)); p.rot('head', -14 * g, -48 * k * (1 - 1.1 * g), 0); arm2(p, 'R', 46 * k * (1 - g) - 82 * g, 26 * k * (1 - .8 * g), 40 * k * (1 - .9 * g)); arm2(p, 'L', -76 * k + 116 * g, 10 * k + 20 * g, 30 * k); worry(p, 1 - 2.2 * k); p.rot('lidL', 14 * k); p.rot('lidR', 14 * k); grip(p, 87 * k + 3 * g, 0, 0); wave_(p, u, .4, 3)


f.clip('do_lunge', 1.0, fn=lunge, events=dict(strike=.18), follow=SW[:1])
f.clip('clang', 1.5, fn=lambda p, t, u: (lambda k, v: (p.rot('hips', -16 * k + 1.5 * v, 0, 2.5 * v), legs(p, (.12 * k, .105 * (1 - k), .10 * k, 34 * (1 - k)), (.12 * k, .105 * (1 - k), -.16 * k, 34 * (1 - k))), p.move('hips', y=.080 * (1 - k) - .05 * k, z=-.05 * k), p.squash('chest', 1 + .05 * v * k), p.rot('chest', -14 * k, 0, 3 * v), p.rot('head', -10 * k, 11 * v, 5 * v), p.size('head', 1 + .05 * v, 1 - .04 * v, 1 + .05 * v), arm2(p, 'L', 0, 74 * k + 5 * v, 10 * k), arm2(p, 'R', 0, 70 * k + 5 * v, 10 * k), spin_eyes(p, u, 20 * k, 3), worry(p, 1.6 * k), grip(p, 0, 0, -52 * k + 5 * v), wave_(p, u, 1.4 * k, 4)))(key(t, (0, 0), (.08, 1, 'out'), (1.2, 1), (1.5, 0)), np.sin(t * TAU * 8.) * key(t, (0, 0), (.05, 1), (1.2, .12), (1.5, 0))), follow=SW)


def drop(p, t, q):                                                                                                                # the lance is on its own now: turns over, falls, is gone
    if t >= q: return gone(p, 'lance')
    a, b = ramp(t, .12, q), key(t, (0, 0), (.15, 0), (q, 1, 'in')); p.face('lance', x=-20 * a, z=-96 * a); at = p.where('lance'); put(p, 'lance', at + V3(.34 * a, .12 * bump(t, .12, q * .8) - (at[1] - .06) * b, .10 * a), (-20 * a, 0, -96 * a)); return p


f.clip('dropflag', .8, fn=lambda p, t, u: (lambda k, v: (stance(p, .03 * k, 0, 34, .02 + .04 * k), p.rot('hips', -10 * k, -10 * k), p.rot('chest', -8 * k), p.rot('head', 14 * k, 26 * k, 6 * v), arm2(p, 'R', -64 * k, 24 * k, 74 * k, 0, 14 * v), arm2(p, 'L', -74 * k, -6 * k, 80 * k, 44 * k), worry(p, 1.6 * k), p.rot('lidL', -14 * k), p.rot('lidR', -14 * k), drop(p, t, .66)))(ramp(t, .08, .28), np.sin(t * 50) * ramp(t, .15, .3)), events=dict(drop=.15), follow=SW)
f.clip('panic', .6, loop=True, fn=lambda p, t, u: (p.move('hips', y=.03 + .03 * np.cos(TAU * 2 * u)), p.rot('hips', 12, 8 * np.cos(TAU * u)), gait2(p, u, 1.5, .20, .42, 40, tip=18, high=.05), p.rot('chest', 2, -8 * np.cos(TAU * u)), p.rot('head', -12, 12 * wave(u, 1), 9 * wave(u, 2)), arm2(p, 'L', -10, 128 + 14 * wave(u, 2), 0, 0, 30 + 22 * wave(u, 2, .1)), arm2(p, 'R', -10, 128 - 14 * wave(u, 2), 0, 0, 30 - 22 * wave(u, 2, .1)), worry(p, 1.8), p.rot('lidL', -14), p.rot('lidR', -14), gone(p, 'lance')), follow=SW[:1])


def die(p, t, u):                                                                                                                 # comes apart, neatly, from the bottom to the top; the flag stays up
    a = ramp(t, .10, .42); b = ramp(t, .34, .66); h = key(t, (0, 0), (.46, 0), (.78, 1, 'in'), (1.2, 1)); p.move('hips', y=-.66 * a + .080 * (1 - a), z=-.05 * a); p.rot('hips', 0, 24 * a, -7 * a); legs(p, (.10 * a, .105 * (1 - a), .42 * a, 34 * (1 - a) - 60 * a), (.16 * a, .105 * (1 - a), .36 * a, 34 * (1 - a) - 60 * a), pole=(0, .4, 1)); p.rot('chest', 16 * b, 0, 10 * b); p.move('head', x=-.10 * h, y=.12 * bump(t, .42, .8) - .62 * h, z=.42 * h); p.rot('head', 80 * h, 0, 50 * h); arm2(p, 'L', -30 * a, 14 * b, 20 * a); arm2(p, 'R', -64 * a, 24 * a, 30 * a); worry(p, 1.6); p.rot('lidL', 90 * h); p.rot('lidR', 90 * h); grip(p, 0, 0, -14 * h + 6 * bump(t, .5, 1.1)); wave_(p, u, 1., 2)


f.clip('die', 1.3, fn=die, follow=SW)
f.hit('chest', 'capsule', (.27, .60), (0, .06, .01)); f.hit('head', 'sphere', .25, (0, .23, .02)); f.hit('handR', 'sphere', .175, tuple(GR - WR * (-1, 1, 1)), 'weak'); f.hit('hips', 'box', (.52, .30, .46), (0, -.05, 0)); f.hit('shinL', 'capsule', (.13, .70), (0, -.12, .02)); f.hit('shinR', 'capsule', (.13, .70), (0, -.12, .02)); f.hit('foreL', 'sphere', .17, (0, -.10, .10)); f.hit('foreR', 'sphere', .15, (0, 0, 0))
f.point('mouth', 'visor', (0, 1.525, .22), model=True); f.point('flag', 'flag', tuple(GR + (.25, 1.33, 0)), model=True); f.point('hand', 'handR', tuple(GR), model=True)

if __name__ == '__main__': f.main()

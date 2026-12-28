"""SHORT FUSE: a miner with a barrel for a belly and a beard that is a fuse. Always about to go off, and very happy about it. The burning end of the beard = hit it (state "lit"). Origin between the boots."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))                                                    # noqa: E401,E702
from _f8 import *                                                                                                                 # noqa: F401,F403

f = Foe('shortfuse', 'SHORT FUSE', 'Grew the beard for years. It takes four seconds to burn.', floor=FLOOR, size=1.2, radius=.38, height=1.26, tex=1024, pen=.0062, accent='#ff6a1f', stats=dict(hp=120, speed=3.2), stride=.80, aim='head', aimLimit=(55, 30), outline=1., pitch=6)
f.bone('root', None, (0, 0, 0)); f.bone('hips', 'root', (0, .46, 0)); f.bone('head', 'hips', (0, .76, .02)); f.bone('jaw', 'head', (0, .80, .10)); f.bone('helm', 'head', (0, 1.02, -.02))
FU = [V3(0, .735, .185), V3(.0, .655, .285), V3(.02, .53, .350), V3(.10, .415, .375), V3(.215, .385, .345), V3(.31, .44, .32), V3(.335, .53, .315)]
for i, (k, q) in enumerate([('fuse0', FU[0]), ('fuse1', FU[1]), ('fuse2', FU[3]), ('fuse3', FU[4])]): f.bone(k, ['head', 'fuse0', 'fuse1', 'fuse2'][i], q)
f.bone('flame', 'fuse3', FU[6]); f.bone('lick', 'flame', FU[6] + (0, .09, 0))
SH, EL, WR = V3(-.262, .625, .0), V3(-.375, .50, -.01), V3(-.372, .375, .055)
for s, q in ((-1, 'L'), (1, 'R')):
    m = V3(-s, 1, 1); f.bone('arm' + q, 'hips', SH * m); f.bone('fore' + q, 'arm' + q, EL * m); f.bone('hand' + q, 'fore' + q, WR * m); f.bone('leg' + q, 'hips', (s * .115, .25, 0)); f.bone('foot' + q, 'root', (s * .125, .10, 0)); f.bone('brow' + q, 'head', (s * .07, .965, .15)); f.bone('tash' + q, 'head', (s * .03, .835, .19))

S = Sculpt(res=.0088, zone='skin', bone='head'); S.add(ell((0, .905, .02), (.182, .150, .160))).add(ell((0, .795, .075), (.135, .075, .105)), .035, 'skin', 'jaw').pair(ell((-.190, .890, .0), (.034, .054, .038), (0, 25, 0)), .012).pair(ell((-.112, .858, .118), (.050, .038, .042)), .02)
S.add(ell((0, .765, .050), (.150, .070, .120), (12, 0, 0)), .008, 'hair', 'jaw').add(cone((0, .745, .150), (0, .715, .200), .062, .045), .03, 'hair', 'jaw').pair(cone((-.150, .80, .055), (-.172, .905, .015), .036, .020), .02, 'hair', 'head').cut(ell((0, .812, .190), (.108, .040, .085), (-8, 0, 0)), .008, 'maw')
f.sculpt('head', S, tris=1120, weights=Soft(.035), dens=1.25); f.add('nose', globe((0, .893, .208), (.050, .043, .050), 9, 7), 'nose', 'head', line=.9, contact=.5, dens=1.2)
f.eye('eyeL', (-.072, .952, .126), .064, 'head', deg=(-2, -8, 0), iris='#18b0ff', pupil=.28, irisr=.50, white='#fffdf0', lid='#f07a4a', lidopen=58, lidtilt=8, low='#f07a4a', lowopen=58, glow=.9, dens=1.5, n=12)
f.add('teeth', same([rounded((.036, .034, .014), .005, at=(x, .830 + .9 * x * x, .180 - 2.6 * x * x), deg=(0, x * 300, 0)) for x in (-.060, -.020, .020, .060)]), 'tooth', 'head', line=.6, contact=.1); f.add('teethlow', same([rounded((.034, .024, .014), .005, at=(x, .793 + .9 * x * x, .180 - 2.6 * x * x), deg=(0, x * 300, 0)) for x in (-.038, 0, .038)]), 'tooth', 'jaw', line=.6, contact=.1)
f.add('browL', pipe([(-.150, 1.000, .110), (-.100, 1.030, .158), (-.028, 1.000, .186)], [.010, .021, .012], 6, 7), 'hair', 'browL', line=.9, contact=.4); f.mirror('browL')
f.add('tashL', pipe([(.010, .862, .222), (-.055, .860, .222), (-.120, .848, .180), (-.180, .876, .135), (-.205, .930, .120), (-.178, .952, .128)], [.014, .021, .020, .015, .010, .005], 6, 12), 'hair', 'tashL', line=.9, contact=.4, wobble=.25); f.mirror('tashL')
# ---- the beard: three strands laid like a fuse, the end is already black
def strand(k, n=26):                                                                                                               # noqa: E302
    c = spline(np.array(FU), n); T = np.gradient(c, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; A = np.cross(T, (.3, .1, 1.)); A /= np.linalg.norm(A, axis=1)[:, None]; B = np.cross(T, A); u = np.linspace(0, 1, n); a = TAU * (3.4 * u + k / 3); r = (.028 * (1 - .42 * u))[:, None]; return c + r * (np.cos(a)[:, None] * A + np.sin(a)[:, None] * B)
FC = Chain(['fuse0', 'fuse1', 'fuse2', 'fuse3'], tuple(FU[6]), .8); f.add('beard', merge(*[pipe(strand(k), list(.033 * (1 - .42 * np.linspace(0, 1, 6))), 5, 17, cap='flat').zoned(z) for k, z in enumerate(('hair', 'hair2', 'hair'))]), 'hair', FC, line=.8, contact=.6, wobble=.3)
f.add('collar', ring(tuple(FU[0] + (0, -.018, .022)), .050, .015, 10, 4, (52, 0, 0)), 'brass', 'fuse0', line=.8, contact=.4); f.add('collar2', ring(tuple(FU[4]), .036, .012, 9, 4, (0, 0, -62)), 'brass', 'fuse3', line=.7, contact=.3)
f.add('ember', globe(tuple(FU[6]), (.030, .034, .030), 8, 6), 'char', 'fuse3', line=.7, contact=.2)
fl = FU[6]; f.add('fire', merge(solid(horn(fl + (0, -.030, 0), fl + (.02, .235, 0), .078, bend=(.02, 0, 0), n=8, rows=6, power=1.5)).zoned('fire'), *[solid(horn(fl + (.045 * np.cos(a), -.01, .045 * np.sin(a)), fl + (.105 * np.cos(a), .13, .105 * np.sin(a)), .036, n=5, rows=4, power=1.4)).zoned('fire') for a in (.4, 2.4, 4.5)]), 'fire', lambda V: (lambda k: dict(flame=1 - k, lick=k))(ss(fl[1] + .04, fl[1] + .15, V[:, 1])), line=.8, contact=0, wobble=.5)
# ---- the barrel
BP = [(0, .235), (.205, .235), (.232, .250), (.272, .345), (.292, .46), (.276, .575), (.238, .675), (.212, .695), (0, .695)]; f.add('barrel', turned(BP, 20, zones=['lid', 'wood', 'wood', 'wood', 'wood', 'wood', 'wood', 'lid']), 'wood', 'hips', line=1., contact=.5, dens=1.1)
f.add('hoops', merge(*[turned([(r0 - .008, y - .024), (r0 + .013, y - .022), (r1 + .013, y + .022), (r1 - .008, y + .024)], 20) for y, r0, r1 in ((.318, .250, .271), (.600, .277, .260))]), 'hoop', 'hips', line=.8, contact=.6); f.add('rivets', same([globe((x * .286, y, z * .286), (.014, .014, .014), 6, 4) for y in (.318, .600) for x, z in ((-.64, .77), (.64, .77))]), 'brass', 'hips', line=.5, contact=.2)
f.add('bung', turned([(0, 0), (.040, 0), (.034, .034), (0, .036)], 8, at=(0, .54, -.283), deg=(-90, 0, 0)), 'brass', 'hips', line=.7, contact=.4)
# ---- helmet with a lamp
TILT = lambda P: (P - (0, .86, 0)) @ rot((-9, 0, 4)).T + (0, .995, -.012)                                                          # noqa: E731
f.add('helmet', turned([(.150, .925), (.222, .922), (.224, .938), (.186, .952), (.180, 1.02), (.146, 1.105), (.075, 1.155), (0, 1.165)], 18, at=(0, 0, -.004), zones=['strap', 'cap', 'cap', 'cap', 'cap', 'cap', 'cap']).warp(lambda P: P * (1.02, .92, 1.02) + np.stack([0 * P[:, 0], -.012 * np.cos(np.arctan2(P[:, 0], P[:, 2]) * 2) * (P[:, 1] < .945), .022 * (P[:, 1] < .945) * (P[:, 2] > 0)], 1)).warp(TILT), 'cap', 'helm', line=1., contact=.6)
f.add('crest', pipe([(0, .985, -.186), (0, 1.09, -.150), (0, 1.172, -.03), (0, 1.140, .095), (0, 1.09, .148)], [.018, .024, .026, .024, .018], 6, 8).warp(lambda P: P * (1.02, .92, 1.02)).warp(TILT), 'hoop', 'helm', line=.8, contact=.5)
f.add('lamp', merge(turned([(0, 0), (.046, 0), (.058, .050), (.058, .064), (.046, .066)], 12, at=(0, 1.040, .158), deg=(80, 0, 0)).zoned('brass'), turned([(.047, 0), (.036, .014), (0, .020)], 12, at=(0, 1.0515, .2215), deg=(80, 0, 0)).zoned('light')).warp(lambda P: P * (1.02, .92, 1.02)).warp(TILT), 'brass', 'helm', line=.8, contact=.4)
# ---- arms, gloves, legs, boots
f.add('armL', pipe([SH + (.05, .02, 0), SH, EL, WR + (0, .02, 0)], [.062, .060, .050, .046], 8, 10), 'sleeve', Chain(['armL', 'foreL'], tuple(WR), .8), line=.9, contact=.6); f.mirror('armL')
G = Sculpt(res=.0075, zone='glove', bone='handL'); mitt(G, WR, (-22, 0, 4), .165, 'handL', curl=.75); f.sculpt('handL', G, tris=330, weights='handL', dens=1.1); f.mirror('handL')
f.add('legL', pipe([(-.115, .29, 0), (-.122, .19, .0), (-.125, .10, 0)], [.076, .070, .066], 8, 5, cap='flat'), 'sleeve', lambda V: (lambda k: dict(legL=1 - k, footL=k))(ss(.25, .13, V[:, 1])), line=.8, contact=.6); f.mirror('legL')
B = Sculpt(res=.0085, zone='boot', bone='footL'); B.add(ell((-.130, .066, .070), (.084, .066, .125), (0, -8, 0))).add(cone((-.125, .165, -.010), (-.125, .06, -.02), .078, .070), .03).add(torus((-.125, .165, -.010), .070, .018), .006).cut(plane((0, 1, 0), 0)).groove(plane((0, 1, 0), .030), .006, .008); f.sculpt('bootL', B, tris=340, weights='footL'); f.mirror('bootL')

f.coat('skin', '#ff8f5a', shade='#c23a5a', hi='#ffe0b0', dots=.8, **N0); f.coat('nose', '#ff4f6a', shade='#a8186a', hi='#ffd8d0', shine=.35, **N0); f.coat('maw', '#7a1038', shade='#3a0420', light=0, **N0); f.coat('tooth', '#fffbe8', shade='#d8b890', glow=.3, ao=.15, **N0)
f.coat('hair', '#fff0cc', shade='#d8829a', hi='#ffffff', **N0); f.coat('hair2', '#ff5a9a', shade='#9a1a80', hi='#ffc0d8', **N0); f.coat('char', '#3a1a4a', shade='#1a0828', hi='#ff8a4a', **N0); f.coat('fire', '#ff2a3c', shade='#ff2a3c', hi='#ffe0a8', glow=1., ao=0, crease=0, line=.6, dots=0, grime=0, scuff=0)
f.coat('wood', '#19b4e8', shade='#1a3fb0', hi='#b8f6ff', dots=.8, shine=.1, scuff=.12, grime=0); f.coat('lid', '#1590c8', shade='#1a2f90', **N0); f.coat('hoop', '#ff8a1f', shade='#b02a3a', hi='#ffe0a0', shine=.35, **N0); f.coat('brass', '#ffc23a', shade='#b8501c', hi='#fff6c0', shine=.5, **N0)
f.coat('cap', '#b4e82a', shade='#2a9a5a', hi='#fbffc8', shine=.28, scuff=.1, grime=0); f.coat('strap', '#5a2a9a', shade='#2a0f60', **N0); f.coat('light', '#f4ffd8', shade='#a8f0ff', glow=1., ao=0, **N0); f.coat('sleeve', '#e0348a', shade='#7a1280', hi='#ffb0d8', **N0); f.coat('glove', '#ffe9c8', shade='#c8788a', hi='#ffffff', **N0); f.coat('boot', '#5a34c8', shade='#26107a', hi='#b8a0ff', shine=.2, **N0)


def boom(cv):
    a = np.arange(22) / 22 * TAU; r = np.where(np.arange(22) % 2, 27, 46) * (1 + .10 * np.sin(np.arange(22) * 5.1)); o = [(x, y) for x, y in zip(r * np.sin(a), r * np.cos(a))]; cv.shape(o, '#ff7a1a', line=2.6); cv.shape([(x * .68, y * .68) for x, y in o], '#ffd83a', line=1.6); cv.shape([(x * .34, y * .34) for x, y in o], '#ffffff', line=1.2)


@f.under
def pattern(t):
    P = t.P; w = t.at('wood'); a = np.arctan2(P[:, 0], P[:, 2]); k = np.floor(a / TAU * 16); t.fill(w * (np.mod(k, 3) == 0) * .5, '#0f98d8'); t.fill(w * (np.mod(k * 7, 5) == 1) * .55, '#3accf4')
    s = t.at('sleeve'); t.fill(s * t.bands(P[:, 1] + .3 * np.abs(P[:, 0]), .066, .45), '#7a34d8'); c = t.at('cap'); t.fill(c * (np.abs(np.abs(P[:, 0]) - .095) < .020) * (P[:, 1] > 1.075), '#fff6c8'); t.fill(t.at('skin') * t.edge(np.hypot(np.abs(P[:, 0]) - .118, P[:, 1] - .858) - .030) * (P[:, 2] > .05) * .8, '#ff5a6a'); v = t.at('beard'); t.fill(v * t.edge(.475 - P[:, 1]) * (P[:, 0] > .30), '#5a2050')


@f.over
def ink(t):
    P = t.P; w = t.at('wood'); a = np.arctan2(P[:, 0], P[:, 2]); t.fill(w * t.line((np.mod(a / TAU * 16 + .5, 1) - .5) * TAU / 16 * .28, .0042), '#152a80'); g = np.mod(np.floor(a / TAU * 16) * .37, 1); t.fill(w * t.line(np.mod(P[:, 1] * 1.0 + .02 * np.sin(a * 40 + P[:, 1] * 30) + g, .17) - .085, .0022) * (np.abs(np.mod(a / TAU * 16, 1) - .5) < .3), '#1a4ab8')
    t.decal((-.075, .46, .285), (-.26, 0, .96), .27, boom, on='wood', depth=.10); t.decal((0, .40, -.30), (0, 0, -1), .25, boom, on='wood', depth=.12); t.fur('hair', .015, .034, ('#ffffff', '#e08a8a'), w=.0030, flow=(0, -1, .1), seed=2)
    h = t.at('fire'); y = P[:, 1] - fl[1]; d = np.hypot(P[:, 0] - fl[0] - .1 * y, P[:, 2] - fl[2]); t.fill(h * t.edge(d + y * .20 - .052) * (y < .16), '#ff9a1f'); t.fill(h * t.edge(d + y * .30 - .034) * (y < .10), '#fff2a0')


SW = [(['fuse0', 'fuse1', 'fuse2', 'fuse3'], 2.1, .22, .8), (['tashL'], 3.2, .2, .6), (['tashR'], 3.2, .2, .6), (['helm'], 3.4, .3, .5)]
def flame(p, t, k=1.):                                                                                                             # noqa: E302
    if k <= .01: return gone(p, 'flame')
    p.size('flame', k * (1 + .10 * np.sin(t * 41)), k * (1 + .16 * np.sin(t * 29)), k); p.rot('flame', 0, 90 * t * 0, 10 * np.sin(t * 23)); p.rot('lick', 0, 0, 22 * np.sin(t * 31 + 1)); return p
def arms(p, x=0., z=0., e=0., s=0.): [(p.rot('arm' + q, x + (s if q == 'L' else -s), 0, m * z), p.rot('fore' + q, -e)) for q, m in (('L', -1), ('R', 1))]; return p      # noqa: E302
def feet(p, y=0., z=0., x=0.): [(p.move('foot' + q, y=y, z=z), p.rot('foot' + q, x)) for q in 'LR']; return p
def sit(p, k): p.move('hips', y=-.235 * k, z=-.10 * k); p.rot('hips', -10 * k); feet(p, .035 * k, .20 * k, -62 * k); return p


def idle(p, t, u): flame(p, t, 0); b = wave(u, 4); p.squash('hips', 1 + .025 * b); p.rot('hips', 0, 6 * wave(u, 1), 3 * wave(u, 2)); p.rot('head', 2 * b, 16 * wave(u, 1, .1), 5 * wave(u, 2, .2)); arms(p, 4 * b, 12 + 4 * wave(u, 4, .2), 24, 6 * wave(u, 2)); p.rot('footR', -22 * max(0, wave(u, 6))); blink(p, u, .40, .47); p.rot('jaw', 3 + 3 * b); p.rot('browL', 0, 0, 6 * wave(u, 2)); p.rot('browR', 0, 0, 6 * wave(u, 2, .3))
f.clip('idle', 2.0, loop=True, fn=idle, follow=SW)


def gait(L, lift, lean, lit):
    def fn(p, t, u): flame(p, t, lit); walkfeet(p, u, L, lift, .48, 34); p.move('hips', y=.028 * abs(np.sin(TAU * u)) - .01); p.rot('hips', lean, 10 * wave(u, 1), 7 * wave(u, 1, .25)); p.rot('head', -lean * .8, -8 * wave(u, 1), -5 * wave(u, 1, .25)); arms(p, -20 if lit else 0, 16 if not lit else 34, 50, 44 * wave(u, 1)); p.rot('jaw', 6 + (14 if lit else 0) + 4 * wave(u, 2)); lid = -10 if lit else 0; p.rot('lidL', lid); p.rot('lidR', lid); p.rot('fuse0', -34 * bool(lit), 0, 10 * wave(u, 1)); p.rot('fuse1', -24 * bool(lit), 0, 16 * bool(lit)); p.move('helm', y=.012 * abs(np.sin(TAU * u + .6)))
    return fn


f.clip('move', .42, loop=True, fn=gait(.80, .07, 10, 0), events=dict(step=(.01, .21)) if False else None, follow=SW); f.clip('run', .45, loop=True, fn=gait(1.5, .15, 24, 1.15), follow=SW)
f.clip('spawn', 1.0, fn=lambda p, t, u: (flame(p, t, 0), (lambda k: (p.turn('root', rot((-360 * (1 - k), 0, 0))), p.move('root', y=.55 * bump(t, .0, .62))))(ramp(t, .05, .55)), p.size('root', key(t, (0, .02), (.30, 1, 'out'), (1, 1))), p.squash('hips', key(t, (0, 1), (.55, 1), (.64, .72, 'out'), (.82, 1.10), (1, 1))), arms(p, -150 * bump(t, .5, 1.), 30 * bump(t, .4, 1.), 10), p.rot('jaw', 24 * bump(t, .5, 1.)), p.rot('head', -12 * bump(t, .5, 1.))), follow=SW)
f.clip('hurt', .25, fn=lambda p, t, u: (flame(p, t, 0), p.rot('hips', -18 * hit(u), 8 * hit(u), 6 * hit(u)), p.rot('head', -14 * hit(u)), p.move('helm', y=.07 * hit(u)), p.rot('helm', -14 * hit(u)), p.rot('jaw', 24 * hit(u)), p.rot('lidL', 60 * hit(u)), p.rot('lidR', 60 * hit(u)), arms(p, 0, 34 * hit(u), 0)), follow=SW[:3])
f.clip('stun', 1.6, loop=True, fn=lambda p, t, u: (flame(p, t, 0), p.rot('hips', 9 * wave(u, 1), 0, 11 * wave(u, 1, .25)), p.rot('head', 10, 0, 14 * wave(u, 1)), p.move('helm', y=-.045, z=.03), p.rot('helm', 16, 0, 9 * wave(u, 1)), p.rot('jaw', 16 + 5 * wave(u, 2)), arms(p, 10, 8, 0, 10 * wave(u, 1)), spin_eyes(p, u, 22, 2)), follow=SW)
f.clip('taunt', 1.4, fn=lambda p, t, u: (lambda k, d: (flame(p, t, 0), p.rot('hips', -14 * k, 0, 4 * d * k), p.squash('hips', 1 + .05 * k * abs(d)), arms(p, -52 * k, -18 * k, (52 + 0 * d) * k, 22 * d * k), p.rot('head', -16 * k, 0, 7 * d * k), p.rot('jaw', (18 + 8 * d) * k), p.rot('browL', 0, 0, -10 * k), p.rot('browR', 0, 0, 10 * k), p.move('browL', y=.018 * k), p.move('browR', y=.018 * k)))(key(t, (0, 0), (.22, 1, 'back'), (1.15, 1), (1.4, 0)), np.sin(t * 26)), follow=SW)


def light(p, t, u):                                                                                                               # strikes a match on his own belly, holds the beard up to it
    a = key(t, (0, 0), (.20, 1, 'back'), (.62, 1), (.8, 0)); m = key(t, (0, 0), (.18, .25), (.34, 1, 'in'), (.5, .7), (.8, 0)); flame(p, t, key(t, (0, 0), (.44, 0), (.52, 1.7, 'out'), (.66, 1.0), (.8, 1.15))); p.rot('hips', -8 * a, 10 * a, 0); p.rot('armR', -58 * a - 30 * m, 0, -22 * a); p.rot('foreR', -62 * a); p.rot('armL', -40 * a, 0, -14 * a); p.rot('foreL', -50 * a); p.rot('fuse1', -30 * a); p.rot('fuse2', -16 * a, 0, 10 * a); p.rot('head', 12 * a, 14 * a, 0); g = ramp(t, .46, .6); p.rot('jaw', 24 * g); p.rot('lidL', -14 * g); p.rot('lidR', -14 * g); p.move('browL', y=.02 * g); p.move('browR', y=.02 * g)


f.clip('light', .8, fn=light, events=dict(spark=.45), follow=SW[1:])
f.clip('leap', .7, fn=lambda p, t, u: (lambda w, k: (flame(p, t, 1.15), p.squash('hips', 1 - .22 * w + .08 * k), p.move('hips', y=-.07 * w), p.rot('root', 38 * k), p.move('root', y=.30 * bump(t, .16, .7)), arms(p, 40 * w - 150 * k, 30 * k, 10), feet(p, 0, -.22 * k, 60 * k), p.rot('head', -30 * k + 10 * w), p.rot('jaw', 8 + 26 * k), p.rot('fuse0', -30 * k), p.rot('fuse1', -20 * k)))(bump(t, 0, .28), key(t, (0, 0), (.18, 0), (.40, 1, 'out'), (.52, 1), (.7, 0))), events=dict(strike=.45), follow=SW)


def roll(p, t, u):
    M = rot((-360 * u, 0, 0)) @ rot((0, 0, 90)); c = V3(0, .40, 0); p.turn('root', M); q = V3(0, .30, 0) - M @ c; p.move('root', *q); flame(p, t, 1.); feet(p, .06, .02, 0); p.move('head', y=-.10); p.size('head', .92); arms(p, -20, -14, 100); p.rot('lidL', -10); p.rot('lidR', -10); p.rot('jaw', 22); p.rot('fuse0', 20); p.rot('fuse1', 14)


f.clip('roll', .6, loop=True, fn=roll, floor='above')
f.clip('burst', .6, fn=lambda p, t, u: (flame(p, t, 1.2 + .8 * ramp(t, 0, .12)), p.size('hips', key(t, (0, 1), (.13, 1.42, 'in'), (.6, 1.42))), p.move('hips', y=.10 * ramp(t, 0, .13)), p.rot('jaw', 20), p.move('helm', y=.12 * ramp(t, .04, .14)), gone(p, 'root') if t > .16 else None), events=dict(burst=.15))
f.clip('fizzle', 1.8, fn=lambda p, t, u: (lambda s, g: (flame(p, t, key(t, (0, 1.1), (.15, .5), (.3, .8), (.42, 0))), sit(p, s), p.rot('head', 18 * ramp(t, .1, .4) * (1 - .3 * s) + 8 * g - 14 * bump(t, .85, 1.25), 0, 6 * s), arms(p, -26 * s, 6 * s, 20 * s), p.squash('hips', 1 + .06 * bump(t, .85, 1.25) - .07 * bump(t, 1.2, 1.8) - .10 * bump(t, .62, .84)), p.rot('jaw', 16 * bump(t, 1.15, 1.7)), p.rot('lidL', 34 * s), p.rot('lidR', 34 * s), p.rot('browL', 0, 0, 26 * s), p.rot('browR', 0, 0, -26 * s)))(ramp(t, .40, .72), wave(u, 3)), follow=SW)
f.clip('ride', 1.6, loop=True, fn=lambda p, t, u: (flame(p, t, 0), sit(p, 1), p.move('hips', y=.012 * wave(u, 8)), p.rot('hips', 0, 0, 4 * wave(u, 2)), p.rot('head', 6, 10 * wave(u, 1), 5 * wave(u, 2, .2)), p.rot('armR', -10, 0, 118 + 18 * wave(u, 4)), p.rot('foreR', 0, 0, 26 * wave(u, 4, .1)), p.rot('armL', -40, 0, -10), p.rot('foreL', -30), p.rot('jaw', 12 + 6 * wave(u, 4))), follow=SW)
f.clip('die', 1.2, fn=lambda p, t, u: (lambda k, r: (flame(p, t, 0), p.rot('root', -88 * k + 9 * r), p.move('root', y=.30 * k + .16 * bump(t, 0, .5), z=.30 * k), feet(p, .03 * k, .04 * k, -10 * k), p.rot('head', 16 * k - 8 * r), arms(p, -20 * k, 62 * k, 0), p.rot('jaw', 24 * bump(t, 0, .7) + 6 * k), p.rot('lidL', 100 * ramp(t, .5, .75)), p.rot('lidR', 100 * ramp(t, .5, .75)), p.move('helm', y=.09 * k), p.rot('helm', -14 * k), p.rot('fuse0', 24 * k)))(ramp(t, .12, .55), np.sin((t - .55) * 13) * ramp(t, .5, .56) * (1 - ramp(t, .6, 1.15))), follow=SW[:3])
f.hit('hips', 'capsule', (.315, .66), (0, 0, 0)); f.hit('head', 'sphere', .235, (0, .12, .03)); f.hit('helm', 'sphere', .215, (0, .06, 0)); f.hit('fuse3', 'sphere', .15, tuple(FU[6] - FU[4] + (0, .05, 0)), 'weak', when='lit'); f.hit('handL', 'sphere', .13, (0, -.08, .02)); f.hit('handR', 'sphere', .13, (0, -.08, .02)); f.hit('footL', 'box', (.20, .24, .30), (0, .0, .05)); f.hit('footR', 'box', (.20, .24, .30), (0, .0, .05))
f.point('mouth', 'jaw', (0, .81, .21), model=True); f.point('fuse', 'flame', tuple(FU[6] + (0, .05, 0)), model=True)

if __name__ == '__main__': f.main()

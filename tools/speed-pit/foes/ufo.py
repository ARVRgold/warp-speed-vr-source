"""UNIDENTIFIED FRYING OBJECT: a frying pan from far away. Under its glass lid a fried egg flies it: a flat glossy yolk in a ruff of its own crisp white, half asleep, very pleased with its pencil mustache, a colander for a helmet and a bent fork for an antenna. Hot plate below:
that is the beam. Batted from below the whole breakfast turns over, the lid flies open and the egg slides out."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))                                                    # noqa: E401,E702
from _f6 import *                                                                                                                 # noqa: F401,F403

f = Foe('ufo', 'UNIDENTIFIED FRYING OBJECT', 'It comes for your breakfast.', floor=FLOOR, size=.9, radius=.45, height=.72, tex=1024, pen=.0036, accent='#ff9a2a', stats=dict(hp=60, speed=3.0), stride=1.4, aim='egg', aimLimit=(50, 25), outline=.75, pitch=6, ground=False)
f.bone('root', None, (0, 0, 0)); f.bone('pan', 'root', (0, -.06, 0)); f.bone('lid', 'pan', (0, .035, -.375)); f.bone('knob', 'lid', (0, .345, 0)); f.bone('egg', 'pan', (0, .0, -.01)); f.bone('yolk', 'egg', (0, .100, .02)); f.bone('jaw', 'yolk', (0, .125, .13)); f.bone('hat', 'yolk', (0, .215, .0)); f.bone('ant', 'hat', (.060, .268, -.02)); f.bone('ruff', 'yolk', (0, .085, .01)); f.bone('fork', 'pan', (.0, .0, .22))
f.bone('scarf0', 'yolk', (.060, .085, -.10)); f.bone('scarf1', 'scarf0', (.120, .085, -.20)); f.bone('scarf2', 'scarf1', (.150, .090, -.31)); f.bone('plate', 'pan', (0, -.145, 0)); f.bone('spin', 'pan', (0, -.10, 0)); f.bone('handle', 'pan', (0, -.02, -.44))
for s, q in ((-1, 'L'), (1, 'R')): f.bone('arm' + q, 'egg', (s * .125, .075, .06)); f.bone('hand' + q, 'arm' + q, (s * .110, .040, .19))
for k in range(3): f.bone('beam%d' % k, 'root', (0, -.24, 0))

# ---- the pan: copper outside, black iron inside gets violet, a pouring lip in front
lip = lambda a, y: 1 + .11 * np.exp(-((np.mod(a - np.pi / 2 + np.pi, TAU) - np.pi) / .17) ** 2) * ss(-.09, .035, y)                # noqa: E731   a = 90 degrees is +z
f.add('pan', turned([(0, -.150), (.215, -.150), (.265, -.140), (.330, -.095), (.388, -.030), (.412, .022), (.430, .030), (.428, .044), (.404, .044), (.372, -.020), (.315, -.075), (.250, -.098), (0, -.100)], 30, zones=['copper'] * 5 + ['rim'] * 3 + ['iron'] * 4, shape=lip), 'copper', 'pan', dens=1.0)
f.add('plate', turned([(0, -.188), (.150, -.188), (.172, -.176), (.176, -.150), (0, -.150)], 20), 'hot', 'plate', contact=.4)
LA = np.arange(9) / 9 * TAU
f.add('lamps', same([globe((np.sin(a) * .302, -.120, np.cos(a) * .302), (.036, .036, .036), 8, 6, R=look((np.sin(a) * .75, -.75, np.cos(a) * .75)) @ rot((-90, 0, 0))) for a in LA + .35]), 'lamp', 'spin', contact=.4, line=.8)
f.add('hand', pipe([(0, .000, -.40), (0, .020, -.47), (0, .030, -.60), (0, .040, -.74), (0, .030, -.80)], [.030, .024, .034, .040, .034], 9, 12, flat=[1., 1., 1.5, 1.5, 1.4], up=(0, 1, 0)), 'red', 'handle', contact=.5); f.add('hring', ring((0, .040, -.835), .036, .010, 10, 5), 'rim', 'handle', contact=.4); f.add('rivets', same([globe((s * .045, .012, -.408), (.016, .016, .014), 7, 5) for s in (-1, 1)]), 'rim', 'pan', contact=.4)

# ---- the lid: glass is what the light does on it: a chrome hoop, two ribs, two big glints
f.add('hoop', pipe([(np.sin(a) * .392, .058, np.cos(a) * .392) for a in np.arange(28) / 28 * TAU], .0165, 5, 28, closed=True), 'chrome', 'lid', contact=.3)
DOME = lambda u, z: (np.cos(u) * .388, .055 + np.sin(u) * .285, z)                                                               # noqa: E731
f.add('ribs', pipe([(0, .055 + np.sin(a) * .285, np.cos(a) * -.388) for a in np.radians(np.linspace(0, 92, 9))], .0100, 5, 10, cap='flat', up=(1, 0, 0)), 'chrome', 'lid', contact=.2)
f.add('knob', turned([(0, .318), (.050, .322), (.054, .334), (.022, .342), (.020, .356), (.044, .372), (.050, .394), (.034, .414), (0, .420)], 12), 'red', 'knob', contact=.4)


def glint(a0, a1, e0, e1, k=0.):
    """A curved patch of light on the glass."""
    def fn(u, v): a = np.radians(a0 + (a1 - a0) * u); e = np.radians(e0 + (e1 - e0) * v) + 0 * a; w = np.sin(np.pi * np.clip(v, .06, .94)) ** .5; a = np.radians((a0 + a1) / 2) + (a - np.radians((a0 + a1) / 2)) * w; return np.stack([np.sin(a) * np.cos(e) * .388, .055 + np.sin(e) * .285, np.cos(a) * np.cos(e) * .388], 1)     # noqa: E704
    return sheet(fn, 2, 5, .008, lines=False)


f.add('glints', merge(glint(-74, -58, 10, 60), glint(-52, -46, 14, 52), glint(118, 134, 12, 58), glint(66, 70, 12, 40)), 'glint', 'lid', line=0., contact=0, dens=.5)

# ---- the pilot
S = Sculpt(res=.0075, zone='white', bone='egg')
RW = lambda a: 1 + .13 * np.sin(3 * a + .6) + .09 * np.sin(5 * a + 2.)                                                            # noqa: E731
A_ = np.linspace(0, TAU, 50, endpoint=False); S.add(extrude((0, -.055, .0), np.stack([np.sin(A_) * .235 * RW(A_), -np.cos(A_) * .235 * RW(A_)], 1), .012, .012, (-90, 0, 0))).add(ell((0, -.02, -.01), (.175, .070, .165)), .05).add(ell((0, .06, -.02), (.135, .075, .120)), .05)
f.sculpt('white', S, tris=400, weights='egg', wobble=lambda V: .6 * ss(.10, .22, np.hypot(V[:, 0], V[:, 2])), dens=.9)
YZ = lambda x, y: .015 + .152 * np.sqrt(max(1 - (x / .170) ** 2 - ((y - .152) / .098) ** 2, 0))                                  # noqa: E731   the front of the yolk
S = Sculpt(res=.0062, zone='yolk', bone='yolk'); S.add(ell((0, .152, .015), (.170, .098, .152))).add(ell((0, .108, .070), (.105, .034, .080)), .025, 'yolk', 'jaw')
S.cut(tube([(-.050, .121, YZ(-.050, .121) + .004), (-.015, .1115, YZ(0, .11) + .006), (.025, .114, YZ(.025, .11) + .006), (.072, .137, YZ(.072, .137) + .002)], [.0035, .0062, .0066, .0035], 12), .003, 'maw', 'yolk'); f.sculpt('yolk', S, tris=540, weights=Soft(.026), dens=1.35, wobble=.15)
f.eye('eyeL', (-.062, .176, .112), .047, 'yolk', deg=(-2, -9, 0), iris='#9a3af0', pupil=.38, irisr=.52, lid='#f0701a', lidopen=33, lidtilt=8, n=11, dens=1.5, glow=.35)
f.add('stache', merge(*[pipe([(s * .004, .1335, YZ(0, .1335) + .004), (s * .024, .1375, YZ(.024, .1375) + .005), (s * .046, .1345, YZ(.046, .1345) + .005), (s * .060, .1440, YZ(.060, .144) + .006)], [.0036, .0046, .0034, .0014], 4, 6) for s in (-1, 1)]), 'dark', 'yolk', contact=0, line=.3)
RF = lambda u, v: (lambda a, q: np.stack([np.sin(a) * q * 1.12, .083 + .024 * v * np.sin(8 * a) + .012 * v - .014 * np.cos(a) * v, .008 + np.cos(a) * q * .94], 1))(np.pi + u * TAU, .100 + (.122 + .010 * np.sin(4 * (np.pi + u * TAU) + 1)) * v)     # noqa: E731
f.add('ruff', sheet(RF, 48, 2, .013), 'ruff', 'ruff', contact=.4, line=.8, dens=1.1)
HC = V3(0, .200, .0); HR = rot((-13, 0, 7)); hat = lambda m: Mesh((m.V - HC) @ HR.T + HC, m.F, m.st, m.lines) if 0 else m.at(tuple(-HC)).at((0, 0, 0), R=HR).at(tuple(HC))       # noqa: E731
f.add('hat', hat(turned([(0, .216), (.112, .216), (.124, .218), (.124, .226), (.113, .230), (.104, .250), (.086, .271), (.060, .287), (.048, .291), (.048, .302), (.040, .302), (.038, .291), (0, .293)], 15)), 'steel', 'hat', contact=.5, dens=1.3); f.add('ears', merge(*[hat(pipe([(s * .118, .222, -.032), (s * .152, .226, -.026), (s * .160, .227, 0), (s * .152, .226, .026), (s * .118, .222, .032)], .0062, 4, 7, cap='flat')) for s in (-1, 1)]), 'red', 'hat', contact=.4, line=.7)
f.add('ant', merge(pipe([(.058, .262, -.02), (.076, .296, -.026), (.112, .306, -.034), (.150, .290, -.040), (.176, .296, -.044)], [.0072, .0062, .0060, .0066, .0105], 5, 9), *[horn((.180, .294 + h * .4, -.044 + d), (.222, .298 + h, -.046 + d * 1.5), .0056, (0, .004, 0), 5, 3, 1., .4) for d, h in ((-.014, .0), (0, .012), (.014, -.016))]), 'chrome', 'ant', contact=.4, line=.7)
BAC = lambda pts, w=.036: sheet(lambda u, v: (lambda q: np.stack([q[:, 0], q[:, 1] + .010 * np.sin(u * 26), q[:, 2]], 1))(spline_at(pts, u) + np.stack([0 * v, (v - .5) * 2 * w, 0 * v], 1)), 14, 2, .012)       # noqa: E731


def spline_at(pts, u): from foekit_sdf import spline as sp; q = sp(np.asarray(pts, float), 60); return np.stack([np.interp(u, np.linspace(0, 1, 60), q[:, i]) for i in range(3)], 1)


f.add('scarf', BAC([(.050, .095, -.085), (.105, .092, -.16), (.140, .098, -.24), (.150, .085, -.33), (.190, .10, -.43)]), 'bacon', Chain(['scarf0', 'scarf1', 'scarf2'], (.19, .10, -.43)), wobble=.4, line=.8, contact=.3)
TO = [(-.150, -.06, 1), (-.150, .10), (-.185, .16), (-.165, .235), (-.09, .262), (0, .252), (.09, .262), (.165, .235), (.185, .16), (.150, .10), (.150, -.06, 1)]
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'props'))


def smooth_outline(pts, n=4):
    P = [np.asarray(p[:2], float) for p in pts]; C = [len(p) > 2 for p in pts]; out = []
    for i in range(len(P)):
        a, b, c, d = P[i - 1], P[i], P[(i + 1) % len(P)], P[(i + 2) % len(P)]; m0 = (c - b) * .8 if C[i] else (c - a) / 2; m1 = (c - b) * .8 if C[(i + 1) % len(P)] else (d - b) / 2
        for t in np.arange(n) / n: out.append(tuple((2 * t ** 3 - 3 * t ** 2 + 1) * b + (t ** 3 - 2 * t ** 2 + t) * m0 + (-2 * t ** 3 + 3 * t ** 2) * c + (t ** 3 - t ** 2) * m1))
    return out


f.add('toast', plate(smooth_outline(TO, 3), .055, .014, at=(0, .02, -.215), deg=(-12, 0, 0)), 'toast', 'pan', contact=.5, line=.9)
f.add('armL', pipe([(-.120, .055, .045), (-.160, .040, .11), (-.120, .040, .180), (-.070, .048, .212)], [.028, .024, .022, .026], 6, 7), 'white', Chain(['armL', 'handL'], (-.04, .05, .22), .8), contact=.4, line=.8); f.mirror('armL')
f.add('mitt', same([globe((s * .050, .050, .222), (.030, .028, .028), 7, 5) for s in (-1, 1)]), 'white', lambda V: dict(handL=(V[:, 0] < 0) * 1., handR=(V[:, 0] >= 0) * 1.), contact=.4, line=.8)
f.add('fork', merge(pipe([(0, -.06, .235), (0, .02, .225), (0, .072, .215)], [.012, .009, .011], 6, 5), pipe([(-.026, .094, .210), (-.022, .072, .212), (.022, .072, .212), (.026, .094, .210)], .0085, 5, 7, cap='flat'), *[horn((x, .090, .210), (x, .140, .206), .0075, (0, 0, .004), 5, 3, 1., .4) for x in (-.026, 0, .026)]), 'chrome', 'fork', contact=.4, line=.7)
for k in range(3): f.add('beam%d' % k, pipe([(np.sin(a) * (.17 + .05 * k), -.24, np.cos(a) * (.17 + .05 * k)) for a in np.arange(18) / 18 * TAU], .016, 4, 18, closed=True, flat=1.6), 'beam', 'beam%d' % k, line=0., contact=0, dens=.35)
ghost(f, 'beam0', 'beam1', 'beam2', 'glints', 'hoop', 'ribs', 'knob')

f.coat('copper', '#ff7a34', shade='#b02a56', hi='#ffd8a0', shine=.35, grime=0, scuff=.15, dots=.7, solid=.2, glow=.10); f.coat('rim', '#ffd9a0', shade='#c8683a', hi='#ffffff', shine=.6, **N0); f.coat('iron', '#5a4a9a', shade='#2c1c60', hi='#a89aec', shine=.10, light=.3, ao=.5, **N0); f.coat('hot', '#ff3a1a', shade='#c4001c', hi='#ffe08a', glow=.95, ao=0, crease=0, dots=.5, **N0)
f.coat('lamp', '#fff27a', shade='#ffb01a', hi='#ffffff', glow=1., ao=0, crease=0, shine=.4, **N0); f.coat('red', '#e8283e', shade='#7a0c48', hi='#ffb0a8', shine=.45, **N0); f.coat('chrome', '#e8f0fc', shade='#6a74b0', hi='#ffffff', shine=.8, glow=.18, **N0); f.coat('glint', '#f4ffff', shade='#d0f4ff', glow=1., ao=0, line=0, crease=0, light=0, dots=0, **N0)
f.coat('white', '#fffaf2', shade='#a99fe0', hi='#ffffff', shine=.35, glow=.12, dots=.8, ao=.6, **N0); f.coat('yolk', '#ffb81a', shade='#ee5f10', hi='#fff4a8', shine=.8, glow=.15, dots=.8, ao=.5, **N0); f.coat('ruff', '#fffaf2', shade='#a99fe0', hi='#ffffff', shine=.4, glow=.18, dots=.7, ao=.4, **N0); f.coat('dark', '#4a1a2a', shade='#2a0a1a', shine=.3, light=0, **N0); f.coat('steel', '#dfe8fa', shade='#6a74b0', hi='#ffffff', shine=.8, glow=.15, **N0); f.coat('maw', '#7a0f22', shade='#3a0514', light=0, ao=.4, **N0)
f.coat('bacon', '#e8453e', shade='#8a1a3a', hi='#ffb0a0', shine=.15, ao=.5, **N0); f.coat('toast', '#d98a3a', shade='#8a3a24', hi='#ffd890', grime=0, scuff=0); f.coat('beam', '#8affd8', shade='#40e8c8', hi='#ffffff', glow=1., ao=0, line=0, crease=0, light=0, dots=0, **N0)
quiet(f, 'eyeL', 'eyeR', 'lidL', 'lidR')


@f.under
def pattern(t):
    P = t.P; c = t.at('copper'); a = np.arctan2(P[:, 0], P[:, 2]); r = np.hypot(P[:, 0], P[:, 2]); t.fill(c * t.edge(np.abs(P[:, 1] + .030) - .012), '#fff0c8'); t.fill(c * t.edge(np.abs(P[:, 1] + .030) - .0065), '#22b8c8')
    h = t.at('hot'); t.fill(h * t.edge(np.abs(np.mod(r + .032 * a / TAU, .032) - .016) - .0052) * (P[:, 1] < -.18), '#ffd83a'); t.fill(t.at('iron') * ss(.12, .04, np.abs(r - .30)) * .5, '#8a6ae0')
    b = t.at('bacon'); y = P[:, 1] + .010 * np.sin(P[:, 2] * 60) + .012 * t.noise(20, 2, 3); t.fill(b * t.bands(y + .3 * r * (np.abs(P[:, 2]) < .13), .034, .42), '#ffd8b8'); t.fill(b * t.bands(y + .3 * r * (np.abs(P[:, 2]) < .13) + .006, .034, .12), '#a01a30')
    o = t.at('toast'); q = V3(0, .11, -.22); d = np.maximum(np.abs(P[:, 0]) / 1.05 - .02, 0); t.fill(o * (np.abs(t.N[:, 2]) > .6) * t.edge(np.maximum(np.abs(P[:, 0]) - .128 - .022 * ss(.10, .17, P[:, 1]), np.abs(P[:, 1] - .10) - .125)), '#ffdf9a'); t.fill(o * (np.abs(t.N[:, 2]) > .6) * ss(.60, .63, t.noise(40, 2, 8)) * t.edge(np.abs(P[:, 0]) - .12), '#f0b45a')
    k = t.at('red'); t.fill(k * t.edge(np.abs(P[:, 2] + .62) - .010) * (P[:, 2] < -.45), '#ffd9a0')
    w = t.at('white'); t.fill(w * ss(.195, .225, r + .05 * (t.noise(26, 2, 2) - .5)) * (P[:, 1] < -.03), '#ffc46a'); t.fill(w * ss(.225, .245, r + .05 * (t.noise(26, 2, 2) - .5)) * (P[:, 1] < -.03), '#c8742a')


    q = t.at('ruff'); e = np.hypot(P[:, 0] / 1.12, (P[:, 2] - .008) / .94); n = t.noise(30, 2, 4); m = .010 * np.sin(4 * np.arctan2(P[:, 0], P[:, 2]) + 1) + .045; t.fill(q * ss(.150, .162, e - m + .022 * (n - .5)), '#ffd27a'); t.fill(q * ss(.162, .169, e - m + .022 * (n - .5)), '#d07a2a'); t.fill(q * ss(.172, .177, e - m + .022 * (n - .5)), '#8a3a1a')
    k = t.at('steel'); L = (P - HC) @ HR; g = np.arctan2(L[:, 0], L[:, 2]); h = L[:, 1] + .200; [t.fill(k * t.edge(np.hypot((np.mod(g * c / TAU + .5 * (i % 2), 1) - .5) * TAU / c * w, h - y) - .0068), '#3a2a78') for i, (y, w, c) in enumerate(((.2375, .109, 16), (.2540, .100, 14), (.2690, .087, 12), (.2805, .070, 9)))]


@f.over
def ink(t):
    t.stroke([(-.128, .196, .02), (-.112, .214, .055), (-.098, .218, .075)], .0085, '#fff6c0', on='yolk'); t.stroke([(-.142, .172, .040), (-.140, .168, .050)], .0070, '#fff6c0', on='yolk')
    t.stroke([(.070, .137, YZ(.070, .137)), (.082, .146, YZ(.082, .146)), (.084, .158, YZ(.084, .158))], .0036, '#b83a10', on='yolk'); t.stroke([(-.052, .121, YZ(-.052, .121)), (-.062, .124, YZ(-.062, .124))], .0030, '#b83a10', on='yolk')


# ---- moves
FO = [(['scarf0', 'scarf1', 'scarf2'], 2.6, .25, .8), (['yolk'], 3.4, .25, .35), (['knob'], 5., .3, .3), (['ant'], 6., .22, .5), (['ruff'], 4., .25, .3)]


def nobeam(p): [p.size('beam%d' % k, .004) for k in range(3)]; return p
def lids(p, a): [p.rot(n, a) for n in ('lidL', 'lidR')]; return p                                                                 # noqa: E302


def fly(p, t, u, k=1., n=1):
    nobeam(p); p.move('root', y=.030 * wave(u, n)); p.rot('pan', 6 * wave(u, n, .2) * k, 0, 7 * wave(u, n, .45) * k); p.rot('spin', 0, 360 / 9 * 2 * u * n, 0); p.rot('egg', -3 * wave(u, n, .2) * k, 0, -5 * wave(u, n, .40) * k); p.rot('yolk', 2 * wave(u, n, .1), 8 * wave(u, n, .3), 0); p.squash('yolk', 1 + .03 * wave(u, 2 * n)); p.rot('jaw', 5 + 5 * wave(u, 2 * n)); p.size('plate', 1 + .03 * wave(u, 2 * n))
    a = 9 * wave(u, n, .4); p.rot('fork', 6 * wave(u, n, .2), 0, a); [p.move('hand' + q, x=.012 * wave(u, n, .4)) for q in 'LR']; p.rot('lid', -2 * max(0, wave(u, 2 * n))); blink(p, u, .60, .68, 62); return p


f.clip('idle', 2.0, loop=True, fn=lambda p, t, u: fly(p, t, u), follow=FO)
f.clip('fly', 1.2, loop=True, fn=lambda p, t, u: (fly(p, t, u, 1.3), p.rot('pan', 16), p.rot('egg', -8), p.rot('scarf0', 0, 10 * wave(u, 1), 0)), follow=FO)
f.clip('move', 1.2, loop=True, fn=lambda p, t, u: (fly(p, t, u, 1.3), p.rot('pan', 16), p.rot('egg', -8), p.rot('scarf0', 0, 10 * wave(u, 1), 0)), follow=FO)


def rings(p, t, k):
    """Three rings of light travel up from .9 m below into the hot plate."""
    for i in range(3): v = (t / .8 + i / 3.) % 1.; s = (1.9 - 1.25 * v) * np.sin(np.pi * v) ** .35 * k; p.move('beam%d' % i, y=-.85 * (1 - v)); p.size('beam%d' % i, max(s, .004))


def beam(p, t, u, T=2.0):
    k = key(t, (0, 0), (.14, -.15), (.42, 1, 'back'), (.70, 1)); g = ramp(t, .60, .72); nobeam(p); p.move('root', y=.10 * k + .006 * np.sin(t * TAU * 7.5) * k); p.rot('pan', 0, 0, 2.5 * np.sin(t * TAU * 5) * k); p.rot('spin', 0, 80 * t * 3); s = 1 + .55 * k + .08 * np.sin(t * TAU * 5) * k; p.size('plate', s, 1 + .9 * k, s); p.move('plate', y=-.012 * k); [p.size('beam%d' % i, 1) for i in range(3)]
    for i in range(3): p.c[p.sk.i('beam%d' % i), 6:] = 1
    p._w = None; rings(p, t, g); p.rot('yolk', 26 * k, 0, 6 * wave(t, 2.5) * k); p.rot('egg', 8 * k); p.rot('jaw', 6 + 16 * k + 5 * wave(t, 5) * k); lids(p, -14 * k); p.rot('fork', 34 * k); [p.move('hand' + q, y=-.02 * k, z=.045 * k) for q in 'LR']; p.rot('lid', -6 * k - 2 * np.sin(t * TAU * 5) * k)


f.clip('beam', 2.0, fn=beam, events=dict(grab=.70), follow=FO); f.clip('beamhold', .8, loop=True, fn=lambda p, t, u: beam(p, 1.2 + t, u), follow=FO)


def spit(p, t, u):
    k = key(t, (0, 0), (.32, 1, 'back'), (.40, 1), (.47, -1, 'in'), (.60, -.6), (.9, 0)); a, b = max(k, 0), max(-k, 0); fly(p, t, 0, 0); p.rot('pan', -46 * a + 30 * b); p.move('root', z=-.10 * a + .12 * b, y=.05 * a); p.rot('egg', 22 * a - 14 * b); p.rot('yolk', -14 * a + 20 * b); p.squash('yolk', 1 + .18 * a - .14 * b); p.rot('jaw', 4 + 30 * b); p.rot('fork', -34 * a + 30 * b); [p.move('hand' + q, z=-.045 * a + .03 * b, y=.02 * a) for q in 'LR']; p.rot('lid', -8 * b); lids(p, 20 * a - 10 * b); s = 1 + .5 * a; p.size('plate', s)


f.clip('spit', .9, fn=spit, events=dict(fire=.46), follow=FO)


def slide(p, k):
    """The egg on its way out: 0 at home, 1 hangs an egg's length outside, scarf over its face."""
    p.move('egg', y=.02 + .50 * k, z=.10 * np.sin(np.pi * min(k, 1))); p.size('egg', 1 - .06 * k, 1 + .45 * np.sin(np.pi * min(k, 1)) + .10 * k, 1 - .06 * k)


def flip(p, t, u):
    a = 180 * key(t, (0, 0), (.42, 1.10, 'out'), (.60, .96), (.75, 1.)); nobeam(p); p.turn('root', rot((-a, 0, 0))); p.move('root', y=key(t, (0, 0), (.22, .22, 'out'), (.6, 0), (1.0, 0))); p.size('pan', 1, 1 - .25 * bump(t, 0, .12), 1); p.rot('lid', -118 * key(t, (.18, 0), (.42, 1.1, 'out'), (.60, .92), (.75, 1))); p.rot('spin', 0, 300 * t); slide(p, key(t, (.42, 0), (.56, .12), (.90, 1, 'in'), (1., 1.08))); p.rot('jaw', 34 * ramp(t, .1, .2)); lids(p, -34); [p.rot('arm' + q, -60 * ramp(t, .3, .6), 0, s * 90 * ramp(t, .3, .6)) for q, s in (('L', -1), ('R', 1))]; spin_eyes(p, t, 14, 3); p.size('plate', 1 - .4 * ramp(t, .3, .6))


f.clip('flip', 1.0, fn=flip, events=dict(open=.35, slip=.60), follow=FO)
f.clip('wobble', .8, loop=True, fn=lambda p, t, u: (nobeam(p), p.rot('pan', 24 * wave(u, 1), 0, 24 * wave(u, 1, .25)), p.move('root', y=.03 * wave(u, 2)), p.rot('egg', -14 * wave(u, 1, -.08), 0, -16 * wave(u, 1, .17)), p.rot('yolk', 0, 0, -12 * wave(u, 1, .1)), p.rot('jaw', 18 + 8 * wave(u, 2)), lids(p, -26), p.rot('spin', 0, 80 * u), p.rot('fork', 30 * wave(u, 2), 0, 30 * wave(u, 1, .3)), p.rot('lid', -9 * abs(wave(u, 1)))), follow=FO)


def spawn(p, t, u): fly(p, t, 0, 0); k = key(t, (0, 0), (.55, 1, 'out'), (1.1, 1)); p.turn('root', rot((0, -540 * (1 - k), 0)) @ rot((0, 0, 50 * (1 - k)))); p.move('root', y=.9 * (1 - k)); p.size('root', .15 + .85 * ramp(t, 0, .3)); p.rot('pan', 14 * bump(t, .5, .8) - 8 * bump(t, .75, 1.05)); p.rot('jaw', 24 * bump(t, .5, 1.1)); p.rot('lid', -30 * bump(t, .52, .9))


f.clip('spawn', 1.1, fn=spawn, follow=FO)
f.clip('hurt', .25, fn=lambda p, t, u: (nobeam(p), p.rot('pan', -22 * hit(u), 0, 14 * hit(u)), p.move('root', y=.05 * hit(u)), p.squash('yolk', 1 - .22 * hit(u)), p.rot('jaw', 5 + 30 * hit(u)), p.rot('lid', -24 * hit(u)), lids(p, 50 * hit(u))))
f.clip('stun', 1.4, loop=True, fn=lambda p, t, u: (nobeam(p), p.rot('pan', 15 * wave(u, 1), 0, 15 * wave(u, 1, .25)), p.move('root', y=-.04 + .03 * wave(u, 2)), p.rot('yolk', 12, 0, 20 * wave(u, 1, .1)), spin_eyes(p, u, 24, 2), p.rot('jaw', 22), lids(p, 8), p.rot('spin', 0, 40 * u), [p.rot('arm' + q, 30, 0, s * 20) for q, s in (('L', -1), ('R', 1))]), follow=FO)


def taunt(p, t, u):                                                                                                               # a barrel roll, then he tips his own lid like a hat
    fly(p, t, 0, 0); p.rot('pan', 0, 0, 360 * key(t, (.05, 0), (.62, 1, 'ease'), (1.4, 1))); h = bump(t, .72, 1.36) ** .5 if .72 < t < 1.36 else 0.; p.rot('lid', -52 * h); p.rot('yolk', -10 * h, 0, 12 * h); p.move('yolk', y=.03 * h); p.rot('jaw', 6 + 22 * h + 6 * wave(t, 6) * h); lids(p, 16 * h); p.move('root', y=.10 * bump(t, .05, .62))


f.clip('taunt', 1.4, fn=taunt, follow=FO)


def die(p, t, u):                                                                                                                 # turned over, the egg hangs out by its scarf, the hot plate goes cold
    flip(p, min(t * 1.35, 1.), 0); e = ramp(t, .75, 1.2); p.move('root', y=-.05 * e); p.size('plate', 1 - .5 * e); lids(p, 34 + 60 * e); p.rot('pan', 0, 0, 10 * bump(t, .7, 1.2))


f.clip('die', 1.2, fn=die, events=dict(open=.26), follow=FO)
f.hit('pan', 'box', (.86, .26, .86), (0, .01, 0)); f.hit('yolk', 'sphere', .22, (0, .08, 0)); f.hit('handle', 'box', (.12, .12, .46), (0, .05, -.20)); f.hit('plate', 'capsule', (.20, .10), (0, -.01, 0), 'weak')
f.point('mouth', 'pan', (0, .03, .46), model=True); f.point('grab', 'root', (0, -.95, 0)); f.point('plate', 'plate', (0, -.04, 0))

if __name__ == '__main__': f.main()

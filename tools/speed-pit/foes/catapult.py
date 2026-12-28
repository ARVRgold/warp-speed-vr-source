"""CATAPULT: a very well kept long-haired cat with a siege engine. She coughs up what it throws; if that does not help, she throws herself. The twisted rope that drives the arm glows = burn it. Origin on the floor between the wheels.
Bind pose: arm back and down (cocked), cat on her cushion at the front."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))                                                    # noqa: E401,E702
from _f8 import *                                                                                                                 # noqa: F401,F403

f = Foe('catapult', 'CATAPULT', 'Always lands on somebody else\'s feet.', floor=FLOOR, size=2.4, radius=.85, height=1.75, tex=1024, pen=.0088, accent='#ff5fb8', stats=dict(hp=260, speed=.8), stride=1.885, aim='chead', aimLimit=(50, 25), outline=1.2, pitch=6)
AX, SP = V3(0, .62, .10), V3(0, .62, -1.16)                                                                                         # the axle of the arm, the bowl of the spoon
f.bone('root', None, (0, 0, 0)); f.bone('frame', 'root', (0, .42, 0)); f.bone('arm', 'frame', tuple(AX)); f.bone('spoon', 'arm', tuple(SP)); f.bone('rope', 'frame', tuple(AX)); f.bone('ball', 'spoon', tuple(SP + (0, .14, 0)))
for n, z in (('wf', .66), ('wb', -.62)): f.bone(n, 'frame', (0, .30, z))
C = V3(0, .66, .62); f.bone('cat', 'root', tuple(C)); f.bone('chest', 'cat', (0, .90, .66)); f.bone('chead', 'chest', (0, 1.13, .70)); f.bone('cjaw', 'chead', (0, 1.13, .84))
for s, q in ((-1, 'L'), (1, 'R')): f.bone('cear' + q, 'chead', (s * .13, 1.42, .68)); f.bone('paw' + q, 'chest', (s * .115, .93, .84))
f.bone('tail0', 'cat', (.12, .74, .40)); f.bone('tail1', 'tail0', (.38, .80, .30)); f.bone('tail2', 'tail1', (.52, 1.04, .30))

# ---- the engine
def beam(size, at, deg=None, z='wood'): return rounded(size, .022, deg, at).zoned(z)                                                # noqa: E302
f.add('beams', merge(*[beam((.13, .15, 1.90), (s * .40, .42, 0)) for s in (-1, 1)], *[beam((.70, .12, .14), (0, .42, z)) for z in (-.84, .36)], beam((.98, .10, .44), (0, .50, .70), None, 'seat')), 'wood', 'frame', line=1., contact=.5)
f.add('posts', merge(*[beam((.11, 1.10, .13), (s * .40, .98, .26), (-9, 0, 0)) for s in (-1, 1)], *[beam((.085, .92, .085), (s * .40, .82, -.10), (36, 0, 0)) for s in (-1, 1)]), 'wood', 'frame', line=.9, contact=.5)
f.add('bar', merge(pipe([(-.52, 1.46, .20), (.52, 1.46, .20)], .055, 7, 2).zoned('gold'), pipe([(-.28, 1.46, .185), (-.14, 1.46, .180), (.14, 1.46, .180), (.28, 1.46, .185)], [.085, .115, .115, .085], 8, 5).zoned('cushion')), 'gold', 'frame', line=.8, contact=.4)
f.add('hearts', plate([(x * .0115, y * .0115 + .004) for x, y in [(16 * np.sin(a) ** 3, 13 * np.cos(a) - 5 * np.cos(2 * a) - 2 * np.cos(3 * a) - np.cos(4 * a)) for a in np.linspace(0, TAU, 21)[:-1]]], .05, .014, at=(0, 1.62, .20)), 'cushion', 'frame', line=.9, contact=.3)
def wheel(x, z): return merge(ring((0, 0, 0), .262, .038, 15, 4, sq=1.3).zoned('gold'), turned([(0, -.045), (.075, -.045), (.075, .045), (0, .045)], 7).zoned('gold'), *[pipe([(.05 * np.cos(a), 0, .05 * np.sin(a)), (.25 * np.cos(a), 0, .25 * np.sin(a))], [.036, .028], 4, 2, cap='flat').zoned('wood') for a in np.arange(5) / 5 * TAU]).at((x, .30, z), (0, 0, 90))      # noqa: E302
f.add('wheelL', wheel(-.55, .66), 'wood', 'wf', line=.8, contact=.4); [f.again('wheelL', 'wheel%d' % i, b, pos=(dx, 0, dz)) for i, (b, dx, dz) in enumerate((('wf', 1.10, 0), ('wb', 0, -1.28), ('wb', 1.10, -1.28)))]
f.add('axles', merge(*[pipe([(-.56, .30, z), (.56, .30, z)], .032, 6, 2, cap='flat') for z in (.66, -.62)]), 'gold', 'frame', line=.6, contact=.4)
# ---- the rope that drives it: a thick twisted skein between the beams, glowing
sk_ = lambda k: [(x, AX[1] + (.050 + .028 * (abs(x) / .4) ** 2) * np.cos(x * 22 + k * TAU / 3), AX[2] + (.050 + .028 * (abs(x) / .4) ** 2) * np.sin(x * 22 + k * TAU / 3)) for x in np.linspace(-.40, .40, 12)]      # noqa: E731
f.add('rope', merge(*[pipe(sk_(k), .046, 4, 12, cap='flat') for k in range(3)]), 'rune', 'rope', line=.9, contact=.2, dens=1.1); f.add('drums', merge(*[turned([(0, -.028), (.125, -.028), (.125, .028), (0, .028)], 10, at=(s * .605, AX[1], AX[2]), deg=(0, 0, 90)) for s in (-1, 1)]), 'gold', 'frame', line=.8, contact=.4); f.add('coils', merge(*[turned([(0, -.070), (.130, -.066), (.166, -.036), (.140, .0), (.166, .036), (.130, .066), (0, .070)], 9, at=(s * .525, AX[1], AX[2]), deg=(0, 0, 90)) for s in (-1, 1)]), 'rune', 'rope', line=.8, contact=.2)
f.add('arm', pipe([AX + (0, -.03, .12), AX, AX + (0, 0, -.55), SP + (0, 0, .16)], [.060, .072, .062, .048], 7, 5, flat=.8), 'wood', 'arm', line=.9, contact=.4); f.add('bands', merge(*[ring((0, .62, z), .070, .018, 9, 4, (90, 0, 0)) for z in (-.32, -.82)]), 'gold', 'arm', line=.6, contact=.3)
f.add('bowl', turned([(0, -.055), (.115, -.040), (.205, .030), (.235, .100), (.215, .108), (.180, .045), (.090, -.005), (0, -.012)], 14, at=tuple(SP), zones=['gold', 'gold', 'gold', 'gold', 'cushion', 'cushion', 'cushion']), 'gold', 'spoon', line=.9, contact=.4)
f.add('furball', S_ := merge(globe(tuple(SP + (0, .15, 0)), (.155, .145, .155), 9, 7), *[horn(SP + (0, .15, 0) + V3(*d) * .11, SP + (0, .15, 0) + V3(*d) * .235, .045, n=4, rows=3, flat=.6) for d in ((.7, .6, .3), (-.6, .7, .3), (.2, .8, -.6), (-.5, .3, -.8), (.1, .4, .9))]), 'hair', 'ball', line=.8, contact=.2, wobble=.3)

# ---- the cat
B = Sculpt(res=.0145, zone='fur', bone='cat'); B.add(ell((0, .80, .62), (.235, .185, .200))).add(ell((0, .955, .700), (.180, .190, .150)), .05, 'ruff', 'chest').pair(ell((-.150, .715, .735), (.095, .075, .115)), .04, 'fur', 'cat')
for k in range(7): a = np.radians(-78 + 26 * k); B.add(cone((.10 * np.sin(a), .94, .72 + .08 * np.cos(a)), (.215 * np.sin(a), .835 - .02 * (k % 2), .72 + .185 * np.cos(a)), .062, .016), .03, 'ruff', 'chest')
f.sculpt('body', B, tris=820, weights=Soft(.05), wobble=.15)
H = Sculpt(res=.0118, zone='fur', bone='chead'); H.add(ell((0, 1.255, .700), (.205, .165, .165))).pair(ell((-.058, 1.190, .845), (.068, .050, .048)), .02, 'ruff', 'chead').add(ell((0, 1.148, .815), (.055, .030, .045)), .02, 'ruff', 'cjaw')
[H.pair(cone((-.15, 1.215 - .04 * k, .72), (-.305 + .02 * k, 1.205 - .085 * k, .66 + .02 * k), .060, .012), .025, 'ruff' if k else 'fur', 'chead') for k in range(3)]
H.pair(cone((-.125, 1.36, .69), (-.185, 1.545, .665), .072, .012), .025, 'fur', 'cearL').add(cone((0, 1.39, .74), (.02, 1.47, .80), .045, .012), .02, 'fur', 'chead').cut(ell((0, 1.150, .885), (.036, .020, .045)), .006, 'maw', 'cjaw')
f.sculpt('head', H, tris=1070, weights=Soft(.03), dens=1.35, wobble=.05)
f.eye('eyeL', (-.082, 1.283, .812), .066, 'chead', deg=(-4, -10, 0), iris='#3af0b0', pupil=.62, irisr=.74, slit=.42, white='#f8ffe0', lid='#a040d8', lidopen=30, lidtilt=-10, low='#ff8ac8', lowopen=50, glow=.95, dens=1.5, n=12); f.get('eyeL').contact = 0; f.get('eyeL').line = .5
f.add('lashL', merge(*[horn((x, y, z), (x + dx, y + dy, z + .035), .011, n=4, rows=3) for x, y, z, dx, dy in ((-.110, 1.330, .855, -.030, .040), (-.135, 1.318, .838, -.050, .028), (-.150, 1.300, .820, -.055, .010))]), 'dark', 'lidL', line=.4, contact=0); f.mirror('lashL')
f.add('nose', globe((0, 1.222, .890), (.024, .018, .018), 7, 5), 'nose', 'chead', line=.7, contact=.3); f.add('whiskL', merge(*[pipe([(-.09, 1.20 - .018 * k, .875), (-.20, 1.215 - .03 * k, .89), (-.31, 1.20 - .055 * k, .85)], [.005, .004, .002], 3, 4) for k in (0, 1)]), 'white', 'chead', line=.2, contact=0); f.mirror('whiskL')
f.add('innerL', solid(horn((-.135, 1.385, .735), (-.178, 1.505, .695), .036, n=5, rows=3, flat=.4)), 'nose', 'cearL', line=.4, contact=.2); f.mirror('innerL')
f.add('pawL', merge(pipe([(-.105, .93, .79), (-.120, .80, .885), (-.110, .665, .905)], [.060, .054, .050], 7, 6).zoned('fur'), globe((-.110, .640, .930), (.064, .044, .076), 8, 6).zoned('ruff')), 'fur', 'pawL', line=.8, contact=.5); f.mirror('pawL')
f.add('tail', pipe([(.10, .74, .46), (.26, .74, .32), (.44, .84, .28), (.52, 1.02, .30), (.47, 1.24, .33), (.38, 1.33, .36)], [.060, .085, .115, .135, .110, .030], 8, 13), 'fur', Chain(['cat', 'tail0', 'tail1', 'tail2'], (.40, 1.33, .36), .7), line=.9, contact=.3, wobble=.35)
f.add('cushion', turned([(0, .548), (.30, .545), (.345, .585), (.30, .625), (0, .630)], 16, at=(0, 0, .62)).at(scale=(1, 1, 1)), 'cushion', 'frame', line=.8, contact=.5); f.add('tassel', same([globe((s * .335, .585, .74), (.035, .035, .035), 7, 5) for s in (-1, 1)]), 'gold', 'frame', line=.6, contact=.3)
f.add('collar', ring((0, 1.105, .70), .135, .022, 14, 5, (12, 0, 0)), 'gold', 'chest', line=.7, contact=.4); f.add('gem', globe((0, 1.075, .842), (.030, .034, .020), 7, 5), 'gem', 'chest', line=.7, contact=.2)

f.coat('wood', '#18b8c0', shade='#1a3f9a', hi='#b0fff0', dots=.8, scuff=.10, grime=0); f.coat('seat', '#7a3ad8', shade='#34108a', **N0); f.coat('gold', '#ffc62a', shade='#c0481c', hi='#fff8c0', shine=.45, **N0); f.coat('cushion', '#8a3af0', shade='#3a128a', hi='#d8b0ff', **N0); hotrune(f, 'rune'); f.coat('hair', '#ff6ac0', shade='#a01a9a', hi='#ffe0f0', **N0)
f.coat('fur', '#ff5fb8', shade='#b01a90', hi='#ffd8ec', dots=.7, glow=.05, **N0); f.coat('ruff', '#fff0d8', shade='#e07aa8', hi='#ffffff', dots=.7, glow=.08, **N0); f.coat('maw', '#8a1048', shade='#50062a', light=0, line=.6, **N0); f.coat('dark', '#2a0f50', shade='#1a0838', **N0); f.coat('nose', '#ff8a9a', shade='#c0286a', shine=.3, **N0); f.coat('white', '#ffffff', glow=.4, ao=0, **N0); f.coat('gem', '#4af0d0', shade='#1a7ad0', hi='#ffffff', shine=.6, glow=.3, **N0)


@f.under
def pattern(t):
    P = t.P; w = t.at('wood') * t.at('beams', 'posts', 'arm'); t.fill(w * t.edge(t.noise(9, 2, 3) - .42) * .6, '#1fd0c8'); u = t.at('fur') * t.at('tail'); t.fill(u * t.bands(P[:, 1] - .6 * P[:, 0] + .02 * np.sin(P[:, 2] * 40), .13, .40), '#ffb0dc'); h = t.at('fur') * t.at('head'); t.fill(h * t.edge(np.abs(P[:, 0]) - .020 - .10 * (P[:, 1] - 1.36)) * (P[:, 1] > 1.36) * (P[:, 2] > .66), '#ffb0dc'); t.fill(h * t.edge(.055 - np.abs(np.abs(P[:, 0]) - .125)) * 0, '#ffb0dc')
    t.fill(t.at('fur') * t.at('body') * t.edge(np.abs(np.mod(P[:, 1] / .09 + .3 * np.abs(P[:, 0]) * 8, 1) - .5) * .09 - .010) * .7, '#e03aa0'); t.fill(t.at('cushion') * (np.mod(np.floor(np.arctan2(P[:, 0], P[:, 2] - .62) / TAU * 12), 2) == 0) * (P[:, 1] < .7) * .6, '#ff5fb8')


@f.over
def ink(t):
    P = t.P; w = t.at('wood') * t.at('beams', 'posts', 'arm'); a = np.where(t.at('posts') > .5, P[:, 0] * 1.0 + P[:, 2], P[:, 0] + P[:, 1]); t.fill(w * t.line(np.mod(a + .008 * np.sin((P[:, 1] + P[:, 2]) * 17), .056) - .028, .0024) * (np.sin((P[:, 1] + P[:, 2]) * 9 + np.floor(a / .056) * 2.1) > -.2), '#14307a')
    t.fur('fur', .026, .046, ('#ffd0ea', '#c82a98'), w=.0042, flow=(0, -1, .1), seed=2); t.fur('ruff', .026, .050, ('#ffffff', '#e88ab0'), w=.0042, flow=(0, -1, .1), seed=4); t.fur('hair', .026, .040, ('#ffd0ea', '#8a1080'), w=.0045, flow=(.6, -.6, .2), seed=7)


SW = [(['tail1', 'tail2'], 1.6, .2, .8), (['cearL'], 4., .25, .6), (['cearR'], 4., .25, .6)]
def cat(p, t, u, k=1.): p.rot('tail0', 0, 0, 10 * k * wave(u, 1)); p.rot('tail1', 0, 24 * k * wave(u, 1, -.12), 0); p.rot('tail2', 0, 30 * k * wave(u, 1, -.25), 0); return p      # noqa: E302
def shut(p, a): p.rot('lidL', a); p.rot('lidR', a); return p                                                                       # noqa: E302
def fire(p, a, b=0.): p.rot('arm', a); p.rot('rope', a * .5); return gone(p, 'ball') if b <= .02 else p.size('ball', b)             # a = how far the arm has come up (105 = at the bar)       # noqa: E302
def bowl(p): return p.where('spoon', SP + V3(0, .02, 0))                                                                           # noqa: E302


def ride(p, k, sit=.62):                                                                                                          # the cat moves from her cushion (0) into the spoon (1), whatever the arm does
    if k > .001: a, b = p.sk.pos('cat'), bowl(p); i = p.sk.i('arm'); put(p, 'cat', lerp(a, b, k) + V3(0, .55 * np.sin(np.pi * k), 0)); p.size('cat', 1 - .26 * k)
    return p


def idle(p, t, u):                                                                                                                # licks a paw, looks who is watching
    b = wave(u, 2); fire(p, 0, 1); cat(p, t, u); p.squash('chest', 1 + .02 * b); l = bump(u, .10, .62); w = l * np.sin(TAU * u * 5); p.rot('pawR', -74 * l, 0, -26 * l); p.move('pawR', y=.05 * l, z=.02 * l); p.rot('chead', 15 * l + 7 * w, 12 * l - 24 * bump(u, .62, .98), 9 * l); p.rot('cjaw', 12 * l); shut(p, 34 * l + 60 * bump(u, .78, .84))


f.clip('idle', 3.0, loop=True, fn=idle, follow=SW)
f.clip('move', 1.6, loop=True, fn=lambda p, t, u: (fire(p, 0, 1), cat(p, t, u, 1.4), p.rot('wf', 360 * u), p.rot('wb', 360 * u), p.move('frame', y=.010 * abs(wave(u, 3))), p.rot('frame', .8 * wave(u, 3), 0, .8 * wave(u, 2)), p.move('cat', y=.014 * abs(wave(u, 3, -.05))), p.rot('chest', 3 * wave(u, 3, -.1), 0, 3 * wave(u, 2)), p.rot('chead', -4 * wave(u, 3, -.1), 10 * wave(u, 1), 0), p.rot('pawR', -40, 0, 0), p.rot('arm', 1.5 * wave(u, 3))), follow=SW)
f.clip('spawn', 1.2, fn=lambda p, t, u: (fire(p, 26 * bump(t, .30, .7), 1), p.size('root', key(t, (0, .02), (.24, 1, 'out'), (1.2, 1))), p.move('root', y=1.1 * (1 - key(t, (0, 0), (.34, 1, 'in'), (1.2, 1)))), p.squash('frame', 1 - .14 * bump(t, .33, .52)), p.move('cat', y=.42 * bump(t, .36, .86) - .06 * bump(t, .84, 1.0)), p.rot('cat', 0, 360 * ramp(t, .36, .86), 0), p.squash('cat', 1 - .16 * bump(t, .84, 1.02)), shut(p, 34 * bump(t, .8, 1.2)), p.rot('tail1', 0, 0, 40 * bump(t, .3, .9))), events=dict(land=.34), follow=SW)
f.clip('hurt', .25, fn=lambda p, t, u: (fire(p, 4 * hit(u), 1), p.rot('frame', -3 * hit(u), 0, 2 * hit(u)), p.rot('chest', -12 * hit(u), 14 * hit(u)), p.rot('chead', -10 * hit(u), 0, 10 * hit(u)), p.rot('cjaw', 30 * hit(u)), p.rot('cearL', -30 * hit(u), 0, 40 * hit(u)), p.rot('cearR', -30 * hit(u), 0, -40 * hit(u)), p.size('tail1', 1 + .35 * hit(u))), follow=SW[:1])
f.clip('stun', 1.6, loop=True, fn=lambda p, t, u: (fire(p, 0, 1), cat(p, t, u, .5), p.rot('cat', 5 * wave(u, 1), 0, 7 * wave(u, 1, .25)), p.rot('chead', 12, 0, 18 * wave(u, 1)), spin_eyes(p, u, 20, 2), p.rot('cjaw', 14), p.rot('cearL', 0, 0, 44), p.rot('cearR', 0, 0, -44), p.rot('arm', 2 * wave(u, 2))), follow=SW)


def taunt(p, t, u): k = key(t, (0, 0), (.25, 1, 'back'), (1.1, 1), (1.4, 0)); w = np.sin(t * 18) * k; fire(p, 0, 1); cat(p, t, u, 2); p.rot('chest', -8 * k); p.rot('chead', -12 * k, 24 * k, 12 * k); shut(p, 40 * k); p.rot('pawR', (-96 + 14 * w) * k, 0, 20 * k); p.move('pawR', y=.06 * k); p.rot('cjaw', 12 * k)      # examines her claws
f.clip('taunt', 1.4, fn=taunt, follow=SW)                                                                                          # noqa: E305


def lever(p, k, w=0.): p.rot('chest', -14 * k, 0, 0); p.rot('chead', -8 * k + w); p.rot('pawL', -120 * k, 0, 16 * k); p.rot('pawR', -120 * k, 0, -16 * k); p.move('pawL', y=.05 * k); p.move('pawR', y=.05 * k); return p


def tell_lob(p, t, u):                                                                                                            # the hairball comes up, the arm strains
    k = key(t, (0, 0), (.36, 1), (.8, 1)); h = np.sin(t * 34) * (1 - ramp(t, .50, .8)); fire(p, -7 * k + 1.2 * h * k, 1 + .55 * k); p.rot('frame', -3 * k, 0, .6 * h); p.rot('chest', 14 * bump(t, 0, .5) - 14 * ramp(t, .3, .6), 0, 0); lever(p, ramp(t, .32, .6)); p.rot('chead', 14 * bump(t, .0, .5) + 7 * h * bump(t, 0, .6)); p.rot('cjaw', 34 * bump(t, .05, .55) + 10 * k); shut(p, 40 * bump(t, .0, .5)); p.size('rope', 1, 1 + .22 * k, 1 + .22 * k); p.size('tail1', 1 + .25 * k); p.rot('tail0', 0, 0, 34 * k); return p


f.clip('tell_lob', .8, fn=tell_lob, follow=SW[:0])
SHOT = lambda t: key(t, (0, -7), (.15, 86, 'in'), (.19, 100), (.26, 90, 'out'), (.32, 97), (.40, 92), (.52, 92), (.9, 0))               # noqa: E731
f.clip('do_lob', .9, fn=lambda p, t, u: (fire(p, SHOT(t), 1.55 if t < .15 else ramp(t, .6, .9)), p.rot('frame', -3 * (1 - ramp(t, 0, .12)) + 7 * bump(t, .12, .42), 0, 0), p.move('frame', y=.03 * bump(t, .12, .34)), lever(p, 1 - ramp(t, .0, .14)), p.rot('chest', 22 * bump(t, .02, .5)), p.rot('pawL', 40 * bump(t, .06, .4)), p.rot('pawR', 40 * bump(t, .06, .4)), p.rot('cjaw', 10 * (1 - ramp(t, .1, .3)) + 18 * bump(t, .1, .6)), p.rot('tail0', 0, 0, 34 * (1 - ramp(t, .1, .5))), p.size('tail1', 1 + .25 * (1 - ramp(t, .1, .5))), p.size('rope', 1, 1 + .22 * (1 - ramp(t, 0, .15)), 1 + .22 * (1 - ramp(t, 0, .15)))), events=dict(fire=.15), follow=SW[:0])


def curl(p, k): p.rot('chead', 26 * k); p.rot('chest', 24 * k); p.rot('pawL', -40 * k); p.rot('pawR', -40 * k); p.rot('tail0', 0, 60 * k, 0); p.rot('tail1', 0, 50 * k, 0); p.rot('tail2', 0, 40 * k, 0); shut(p, -10 * k); return p


def tell_fling(p, t, u):
    k = ramp(t, .10, .44); s = tremble(t, .52, .6, .9, 9); fire(p, -7 * ramp(t, .44, .6) + s, 1 - ramp(t, 0, .12)); p.rot('cat', -30 * bump(t, .06, .3) + 26 * bump(t, .26, .46), 180 * ramp(t, .10, .42) + 180 * ramp(t, .50, .72), 0); ride(p, k); p.squash('cat', 1 - .16 * bump(t, .42, .58)); curl(p, ramp(t, .60, .78)); p.rot('cjaw', 10); p.size('rope', 1, 1 + .3 * ramp(t, .44, .7), 1 + .3 * ramp(t, .44, .7)); p.rot('frame', -3 * ramp(t, .44, .7)); return p


f.clip('tell_fling', .9, fn=tell_fling, follow=SW[:0])
def nocat(p): put(p, 'cat', p.where('frame', C + V3(0, -.12, 0))); return gone(p, 'cat')                                            # noqa: E302


def do_fling(p, t, u):
    fire(p, SHOT(t), 0.); p.rot('frame', -3 * (1 - ramp(t, 0, .12)) + 8 * bump(t, .12, .42)); r = 1 + .3 * (1 - ramp(t, 0, .15)); p.size('rope', 1, r, r)
    if t < .149: p.rot('cat', SHOT(t) + 7, 360, 0); ride(p, 1.); curl(p, 1.); p.rot('cjaw', 10)                                    # noqa: E702
    else: nocat(p)
    return p


f.clip('do_fling', .9, fn=do_fling, events=dict(fire=.15))
f.clip('empty', 1.6, loop=True, fn=lambda p, t, u: (fire(p, 1.5 * wave(u, 1), 0.), nocat(p), p.rot('frame', 0, 0, .5 * wave(u, 1))))
f.clip('back', .9, fn=lambda p, t, u: (fire(p, 0, ramp(t, .7, .9)), p.move('cat', y=1.9 * (1 - key(t, (0, 0), (.55, 1, 'in'), (.9, 1)))), p.size('cat', key(t, (0, .4), (.2, 1), (.9, 1))), p.rot('cat', 360 * (1 - key(t, (0, 0), (.50, 1, 'out'), (.9, 1))), 0, 0), curl(p, 1 - ramp(t, .3, .5)), p.squash('cat', 1 - .30 * bump(t, .54, .72) + .06 * bump(t, .7, .85)), p.squash('frame', 1 - .05 * bump(t, .54, .7)), p.rot('cjaw', 16 * bump(t, .6, .9)), shut(p, 34 * bump(t, .62, .9))), events=dict(land=.55), follow=SW)


def flopped(p, k, w=0.): p.rot('arm', -17 * k + w); gone(p, 'ball') if k > .3 else None; p.rot('rope', 0, 0, 0); p.size('rope', 1 - .1 * k, 1 - .55 * k, 1 - .55 * k); p.move('rope', y=-.10 * k); p.rot('frame', 2.5 * k, 0, -3.5 * k); return p


f.clip('snapped', 1.0, fn=lambda p, t, u: (fire(p, 0, 1), flopped(p, key(t, (0, 0), (.20, 0), (.34, 1, 'in'), (1., 1)), 12 * bump(t, .34, .5) + 5 * bump(t, .5, .62)), p.rot('rope', 200 * bump(t, .2, .5)), p.move('cat', y=.55 * bump(t, .22, .66)), p.rot('chest', -10 * bump(t, .2, .8)), p.size('tail1', 1 + .5 * ramp(t, .2, .3)), p.size('tail2', 1 + .2 * ramp(t, .2, .3)), p.rot('tail0', 0, 0, 40 * ramp(t, .2, .3) * (1 - ramp(t, .7, 1.))), p.rot('cjaw', 34 * ramp(t, .2, .3) * (1 - ramp(t, .7, 1.))), p.rot('cearL', -20 * ramp(t, .2, .3), 0, 40 * ramp(t, .2, .3)), p.rot('cearR', -20 * ramp(t, .2, .3), 0, -40 * ramp(t, .2, .3)), shut(p, -12 * bump(t, .2, .9)), p.squash('cat', 1 - .12 * bump(t, .64, .82))), events=dict(crack=.20), follow=SW[:0])
f.clip('broken', 1.6, loop=True, fn=lambda p, t, u: (fire(p, 0, 0), flopped(p, 1, 0), p.size('tail1', 1.5), p.size('tail2', 1.2), p.rot('tail1', 0, 0, 14 * np.sign(wave(u, 4)) * abs(wave(u, 4)) ** .4), p.rot('chest', 4, 12 * wave(u, 1)), p.rot('chead', 6, 26 * wave(u, 1, -.05), 6 * wave(u, 2)), p.rot('cearL', -20, 0, 40), p.rot('cearR', -20, 0, -40), shut(p, 30), p.rot('cjaw', 9 + 9 * wave(u, 4))), follow=SW[:0])


def die(p, t, u):                                                                                                                 # the engine falls apart round her; she sits, offended, then topples
    k = key(t, (0, 0), (.12, 0), (.42, 1, 'in'), (1.3, 1)); d = key(t, (0, 0), (.70, 0), (1.02, 1, 'in'), (1.3, 1)); fire(p, 60 * bump(t, .1, .5) - 17 * k, 0 if t > .2 else 1); p.move('frame', y=-.17 * k); p.rot('frame', 5 * k, 0, 9 * k); p.rot('wf', 0, 0, 0); p.move('cat', y=.30 * bump(t, .1, .5) - .16 * k, x=.40 * d, z=.10 * d); p.rot('cat', 0, 0, -84 * d); p.move('cat', y=-.38 * d); shut(p, 20 * k + 60 * d); p.rot('cjaw', 22 * d); p.rot('tail0', 0, 0, 30 * d); p.rot('chead', -6 * k, 0, 10 * k); p.rot('pawL', -40 * d); p.rot('pawR', -60 * d); return p


f.clip('die', 1.3, fn=die, follow=SW)
f.hit('cat', 'sphere', .27, (0, .14, .02)); f.hit('chead', 'sphere', .27, (0, .13, .02)); f.hit('frame', 'box', (1.20, .34, 1.95), (0, -.02, 0)); f.hit('frame', 'box', (1.0, 1.15, .20), (0, .60, -.16)); f.hit('rope', 'box', (1.24, .34, .34), (0, 0, 0), 'weak'); f.hit('arm', 'box', (.30, .30, 1.0), (0, 0, -.68)); f.hit('spoon', 'sphere', .27, (0, .08, 0)); f.hit('tail1', 'sphere', .24, (.10, .22, 0), 'soft')
f.point('spoon', 'spoon', tuple(SP + (0, .15, 0)), model=True); f.point('rope', 'rope', tuple(AX), model=True); f.point('mouth', 'cjaw', (0, 1.15, .92), model=True)

if __name__ == '__main__': f.main()

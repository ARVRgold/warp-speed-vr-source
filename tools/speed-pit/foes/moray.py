"""MORAY MI: a moray eel whose body is the neck of a bass guitar: maple fretboard, frets and four strings on the back, the headstock for a skull, tuning pegs for ears, a golden jack plug for a tongue.
It hums before it strikes (the strings swing, the eyes light up), and afterwards it hangs out of its hole for a while and cannot remember why. Origin = middle of the hole, the body comes out along +z."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))                                                    # noqa: E401,E702
from _f5 import *                                                                                                                 # noqa: F401,F403

NB, SEG, ZH = 9, .27, 2.0                                                                                                         # neck bones behind the head, their distance, where the head sits in the bind pose
f = Foe('moray', 'MORAY MI', 'When it hums, it is your turn.', floor=FLOOR, size=2.6, radius=.38, height=.8, tex=1024, pen=.0068, accent='#ffe02a', stats=dict(hp=130, speed=0), stride=0, aim='', outline=.9, pitch=6, ground=False)
f.bone('root', None, (0, 0, 0)); f.bone('head', 'root', (0, 0, ZH)); f.bone('jaw', 'head', (0, -.045, ZH + .06)); f.bone('plug', 'head', (0, -.045, ZH + .16)); f.bone('crest', 'head', (0, .120, ZH - .02))
for i in range(NB): f.bone('n%d' % i, 'root', (0, 0, ZH - SEG * (i + 1)))
for s, q in ((-1, 'L'), (1, 'R')): f.bone('peg' + q, 'crest', (s * .150, .165, ZH + .02)); f.bone('pog' + q, 'crest', (s * .135, .190, ZH - .16)); f.bone('fin' + q, 'head', (s * .150, -.03, ZH - .10))
ZB = np.array([ZH - SEG * (i + 1) for i in range(NB)]); BACK = ZB[-1]


def along(V):
    """Weights of everything that runs along the neck: neighbors share, the head takes the front end."""
    z = V[:, 2]; g = np.r_[ZH, ZB]; k = np.clip((ZH - z) / SEG, 0, NB - 1e-6); i = k.astype(int); w = k - i; w = w * w * (3 - 2 * w); names = ['head'] + ['n%d' % j for j in range(NB)]; out = {}
    for j, n in enumerate(names): out[n] = np.where(i == j, 1 - w, 0.) + np.where(i + 1 == j, w, 0.)
    return out


# ---- the neck: a D on its back, fretboard, frets, strings
ZS = np.linspace(BACK - .10, ZH + .06, 26); wide = lambda z: np.interp(z, [BACK, ZH - .4, ZH + .06], [.205, .165, .140])                                  # noqa: E731
f.add('neck', pipe([(0, 0, z) for z in ZS], [wide(z) * .92 for z in ZS], 11, 26, flat=1.08, up=(0, -1, 0), cap='flat', shape=lambda a: np.where(np.cos(a) < 0, np.minimum(1, .62 / np.maximum(-np.cos(a), 1e-6)), 1.)), 'skin', along, line=.9)
f.add('board', pipe([(0, .105, z) for z in np.linspace(BACK - .10, ZH - .015, 24)], [.030] * 24, 6, 24, flat=[wide(z) * 1.02 / .030 for z in np.linspace(BACK - .10, ZH - .015, 24)], up=(0, 1, 0), cap='flat', shape=lambda a: 1 / np.maximum(np.abs(np.cos(a)) ** 6 + np.abs(np.sin(a)) ** 6, 1e-6) ** (1 / 6.)), 'board', along, line=.8, contact=.6)
FR = [ZH - .06 - x for x in np.cumsum([.165 * .955 ** k for k in range(14)])]
f.add('frets', same([pipe([(-wide(z) * .98, .134, z), (0, .1385, z), (wide(z) * .98, .134, z)], .0085, 4, 3, cap='flat') for z in FR if z > BACK - .05]), 'chrome', along, line=.3, contact=.4)
f.add('nut', rounded((.300, .050, .040), .008, at=(0, .130, ZH - .010)), 'bone', 'head', line=.6, contact=.5)
for i, x in enumerate((-.093, -.031, .031, .093)): f.add('string%d' % i, pipe([(x * 1.32, .158, BACK - .08), (x * 1.18, .158, .8), (x, .158, ZH - .010), (x * 1.0, .192, ZH + .05 - .10 * (abs(x) > .05))], .0105 - .0012 * i, 3, 20, cap='flat', smooth=False), 'string', along, line=.25, contact=.3, wobble=lambda V: .8 * np.sin(np.pi * np.clip((V[:, 2] - BACK) / (ZH - BACK), 0, 1))) if i == 0 else f.again('string0', 'string%d' % i, along, pos=((i * .062), 0, 0))
FZ = np.linspace(BACK, ZH - .02, 24)


def frill(u, v):
    z = BACK + (ZH - .02 - BACK) * u; h = .105 * np.sin(np.pi * np.clip(u * .96 + .04, 0, 1)) ** .5 * (.80 + .20 * np.cos(u * 24 * np.pi)); return np.stack([.022 * np.sin(u * 24 * np.pi) * v, -.120 - h * v, z], 1)


f.add('frill', sheet(frill, 25, 2, .012), 'fin', along, line=.7, contact=.3, wobble=lambda V: .5 * ss(-.14, -.24, V[:, 1]))

# ---- the head
S = Sculpt(res=.0085, zone='skin', bone='head')
S.add(ell((0, .020, ZH + .08), (.176, .150, .225))).add(ell((0, .012, ZH + .32), (.126, .106, .225), (6, 0, 0)), .07).add(ell((0, .050, ZH + .50), (.085, .052, .070)), .05).pair(ell((-.098, .120, ZH + .26), (.072, .040, .092), (-6, 26, 22)), .035)
S.cut(box((0, -.190, ZH + .42), (.40, .158, .36), .0, (-3, 0, 0)), .010, 'maw')
f.sculpt('head', S, tris=1150, weights='head', dens=1.2, contact=.6)
S = Sculpt(res=.0085, zone='skin', bone='jaw')
S.add(ell((0, -.080, ZH + .27), (.120, .066, .270), (-2, 0, 0))).add(ell((0, -.060, ZH + .06), (.156, .125, .150)), .06).cut(box((0, .055, ZH + .40), (.40, .105, .40), 0, (0, 0, 0)), .008, 'maw').cut(ell((0, -.045, ZH + .30), (.082, .038, .215)), .010, 'maw')
f.sculpt('jaw', S, tris=620, weights='jaw', dens=1.2, contact=.5)
arc = lambda y, w, z0, z1, n=15: [(np.sin(a) * w, y, z0 + (z1 - z0) * np.cos(a) ** .8) for a in np.linspace(-1.45, 1.45, n)]                       # noqa: E731
def fangs(line, n, size, up, r):                                                                                                    # needles, curved back into the mouth
    q = np.array(line); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; x = np.linspace(0, d[-1], n); L = np.broadcast_to(size, n); o = []
    for u, l in zip(x, L): c = np.array([np.interp(u, d, q[:, k]) for k in range(3)]); m = V3(c[0], 0, (c[2] - ZH - .20) * .6); m /= max(np.linalg.norm(m), 1e-6); o.append(horn(c - V3(0, up * .012, 0), c + V3(0, up * l, 0) + m * .012, r * (.7 + 5 * l), m * .012, 5, 3, 1., .85))
    return same(o)


f.add('teethU', fangs(arc(-.022, .110, ZH + .16, ZH + .525), 13, [.055, .042, .056, .046, .070, .105, .062, .105, .070, .046, .056, .042, .055], -1, .0165), 'tooth', 'head', line=.4, contact=.2, dens=1.1)
f.add('teethL', fangs(arc(-.058, .098, ZH + .16, ZH + .490), 11, [.040, .050, .044, .064, .092, .050, .092, .064, .044, .050, .040], 1, .0155), 'tooth', 'jaw', line=.4, contact=.2, dens=1.1)
f.add('plug', turned([(0, -.02), (.030, -.02), (.030, .055), (.021, .062), (.021, .125), (.0165, .130), (.0165, .136), (.021, .141), (.018, .165), (.006, .182), (0, .184)], 9, zones=['collar', 'collar', 'collar', 'gold', 'ink', 'ink', 'ink', 'gold', 'gold', 'gold'], at=(0, -.050, ZH + .16), **dict(axis=(0, .06, 1))), 'gold', 'plug', line=.5, contact=.3)
f.eye('eyeL', (-.108, .108, ZH + .285), .084, 'head', deg=(-4, -30, 0), iris='#ffe81a', white='#ffe81a', pupil=.62, irisr=.92, slit=.42, lid='#a01a8a', lidopen=26, lidtilt=-14, low='#a01a8a', lowopen=40, glow=.95, n=12, dens=1.4)
for n in ('eyeL', 'lidL', 'lowL'): f.get(n).contact = 0
f.coats_['eyeL'].ao = 0; f.coats_['eyeL'].shade = rgb('#ffb01a'); f.add('nostL', pipe([(-.044, .070, ZH + .53), (-.052, .100, ZH + .565), (-.060, .112, ZH + .600)], [.014, .013, .017], 6, 4), 'fin', 'head', line=.5, contact=.4); f.mirror('nostL')

# the headstock on top of the skull with four pegs that stand out like ears
HS = [(-.120, -.20), (-.150, -.10), (-.142, .03), (-.120, .13), (-.060, .20), (.0, .175), (.070, .215), (.135, .15), (.150, .03), (.158, -.08), (.115, -.20)]
f.add('stock', plate(HS, .034, .009, at=(0, .186, ZH - .01), deg=(104, 0, 0)), 'stock', 'crest', line=.9, contact=.6, dens=1.2)
f.add('posts', same([turned([(0, -.01), (.022, -.01), (.022, .012), (.013, .020), (.013, .040), (.018, .048), (0, .052)], 8, at=(x, .205, z)) for x, z in ((-.10, ZH + .02), (.10, ZH + .02), (-.095, ZH - .15), (.095, ZH - .15))]), 'chrome', 'crest', line=.4, contact=.4)
KEY = [(0, -.022), (.060, -.036), (.105, -.075), (.165, -.060), (.182, 0), (.165, .060), (.105, .075), (.060, .036), (0, .022)]
f.add('pegL', merge(pipe([(-.10, .176, ZH + .02), (-.215, .206, ZH + .02)], .0145, 6, 2, cap='flat').zoned('chrome'), plate([(-x * .92, y) for x, y in KEY], .026, .009, at=(-.200, .204, ZH + .02), deg=(0, 0, -16)).zoned('peg')), 'peg', 'pegL', line=.8, contact=.3, dens=1.2)
f.again('pegL', 'pogL', 'pogL', pos=(.016, .026, -.18)); f.mirror('pegL'); f._copy(f.get('pegL'), 'pogR', lambda m: m.at(pos=(.016, .026, -.18)).flip(), True).weights = 'pogL'
f.add('finL', plate(ragged([(0, .05), (-.10, .10), (-.21, .06), (-.24, -.03), (-.15, -.08), (0, -.05)], .08, 2, 5), .016, .005, at=(-.150, -.040, ZH - .10), deg=(0, -48, -10)), 'fin', 'finL', line=.7, contact=.4, wobble=lambda V: .4 * ss(-.2, -.36, V[:, 0])); f.mirror('finL')

f.coat('skin', '#c22ab0', shade='#4a128a', hi='#ff9ae8', rim='#7a3af0', grime=0, scuff=0, shine=.14, dots=.8); f.coat('maw', '#ff3a6a', shade='#8a0a4a', glow=.25, ao=.5, crease=0, light=0, grime=0); f.coat('board', '#ffd98a', shade='#c2603a', hi='#fff6d0', grime=.05, scuff=.15, shine=.12, glow=.10); f.coat('chrome', '#e8f0ff', shade='#5a629a', shine=.8, grime=0, scuff=0, glow=.15); f.coat('string', '#f6fbff', shade='#8a92c8', shine=.6, glow=.45, grime=0, scuff=0, ao=.2, line=.3)
f.coat('bone', '#fffbe8', shade='#c8a0d8', grime=0, scuff=0); f.coat('fin', '#ffb42a', shade='#d02a6a', hi='#fff2a0', glow=.25, grime=0, scuff=0); f.coat('tooth', '#fffbe8', shade='#e8c0e0', glow=.45, ao=.4, grime=0, scuff=0, shine=.3); f.coat('gold', '#ffc62a', shade='#c0601a', shine=.7, grime=0); f.coat('collar', '#2a1440', shade='#120620', hi='#8a5aff', shine=.3, grime=0); f.coat('ink', '#1a0c2a', shade='#120620', grime=0)
f.coat('stock', '#ff5a2a', shade='#7a0f4a', hi='#ffd08a', shine=.35, grime=0, scuff=.1); f.coat('peg', '#fff2d0', shade='#b888d0', hi='#ffffff', shine=.5, grime=0, scuff=0, glow=.12)


@f.under
def pattern(t):
    P = t.P; s = t.at('skin'); a = np.arctan2(P[:, 0], -P[:, 1]); rng = np.random.default_rng(3); z0 = BACK - .1
    g = np.abs(((P[:, 2] - z0) / .115 + .5 * (np.floor(a / .52) % 2)) % 1 - .5) * .115; h = np.abs((a / .52) % 1 - .5) * .52 * .15; cell = np.hypot(g, h) - (.036 + .012 * np.sin(P[:, 2] * 17 + a * 3)) + .010 * (t.noise(22, 2, 4) - .5)
    body = s * (P[:, 2] < ZH + .10); t.fill(body * t.edge(cell), '#ffe23a'); t.fill(body * t.edge(cell + .020), '#ff7a2a')                                    # yellow rings along the belly side
    face = s * (P[:, 2] >= ZH + .10); t.fill(face * t.edge(np.abs(P[:, 0]) * .5 + .15 * np.abs(P[:, 1] + .05) - .028 - .012 * np.sin(P[:, 2] * 60)) * (P[:, 1] > .02), '#ff7ad0')
    for _ in range(46):
        c = V3(rng.uniform(-.17, .17), rng.uniform(-.14, .13), rng.uniform(ZH + .02, ZH + .52)); r = rng.uniform(.010, .022); t.fill(face * t.edge(np.linalg.norm(P - c, axis=1) - r), '#ffe23a')
    b = t.at('stock'); d = np.hypot(P[:, 0] / .15, (P[:, 2] - ZH + .01) / .21); t.fill(b * t.edge((d - .92) * .15), '#ffb02a'); t.fill(b * t.edge((d - .62) * .15), '#ffe86a')                 # sunburst
    m = t.at('board'); t.hatch(m, .16, '#d88a4a', coord=P[:, 0] + .010 * np.sin(P[:, 2] * 9), pitch=7)
    F = np.r_[ZH - .02, FR]
    for i in range(1, len(F) - 1):
        z = (F[i] + F[i + 1]) / 2
        if i % 2 == 0 and z > BACK: [t.fill(m * t.edge(np.hypot(P[:, 0] - x, P[:, 2] - z) - .024), '#7a1f9a') for x in ((-.062, .062) if i == 10 else (0.,))]
    n = t.at('fin'); t.fill(n * t.bands(np.where(np.abs(P[:, 0]) > .12, np.abs(P[:, 0]), P[:, 2]), .036, .22), '#ff4a5a')


@f.over
def ink(t):
    for s in (-1, 1): [t.stroke([(s * .172, .055, ZH - .02 - k * .045), (s * .180, .0, ZH - .035 - k * .045), (s * .150, -.070, ZH - .02 - k * .045)], .0065, '#2a0a4a', on='skin') for k in range(3)]


# ---- moves: the body slides out of the hole along a path; what is still inside is packed together behind it
def path_(D, bend, n=60):
    """Points and directions of the path of length D that starts in the hole; bend(s) = sideways and up at distance s."""
    s = np.linspace(0, max(D, 1e-3), n); q = np.array([(*bend(x), 0.) for x in s]); q[:, 2] = s; d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; return q, d


def lay(p, D, bend=lambda s: (0., 0.), twist=0., head=(0, 0, 0), inside=.34):
    """Head joint D meters out of the hole (negative = still inside)."""
    q, d = path_(D, bend); L = d[-1] if D > 0 else 0.

    def at(x):
        if D <= 0: return V3(0, 0, D + (x - 0)) if D + x > -inside * 2 else V3(0, 0, -inside * 2)
        if x >= 0: return np.array([np.interp(x, d, q[:, k]) for k in range(3)])
        return V3(0, 0, max(x, -inside))
    for i in range(-1, NB):
        x = (L if D > 0 else 0.) - SEG * (i + 1); a = at(x); b, c = at(x + .06), at(x - .06); v = b - c; v = V3(0, 0, 1) if np.linalg.norm(v) < 1e-4 or x < .03 else v / np.linalg.norm(v)
        if x < -inside: a = a - V3(0, 0, .012 * (i + 1))
        M = turnto((0, 0, 1), (0, 1, 0), v, (0, 1, 0)) @ rot((0, 0, twist * max(x, 0)))
        if i < 0: put(p, 'head', a, M @ rot(head))
        else: put(p, 'n%d' % i, a, M)
    return p


def curl(t, amp=.12, hz=.6, ph=0., drop=0., k=2.6): return lambda s: (amp * ss_(s) * np.sin(TAU * (hz * t + ph) - k * s), amp * .55 * ss_(s) * np.sin(TAU * (hz * t + ph + .22) - k * s) - drop * s * s)     # noqa: E731


def ss_(s): x = min(max(s / .7, 0), 1); return x * x * (3 - 2 * x)
def lidz(p, a, lo=0.): [p.rot('lid' + q, a).rot('low' + q, -lo) for q in 'LR']; return p
def gape(p, a, tongue=0.): p.rot('jaw', a); p.move('plug', z=.16 * tongue, y=-.01 * tongue); p.rot('plug', .4 * a + 14 * tongue); return p
def ears(p, a, b=0.): [p.rot(n + q, b, 0, s * a) for n in ('peg', 'pog') for q, s in (('L', -1), ('R', 1))]; return p


FO = [(['pegL', 'pegR', 'pogL', 'pogR'], 6., .25, .6), (['finL', 'finR'], 3.5, .3, .7)]
REST, OUT = .42, 1.62


def idle(p, t, u, D=REST): lay(p, D + .05 * wave(u, 1), lambda s: (.10 * ss_(s * 1.5) * wave(u, 1, -.25 * s), .05 * ss_(s * 1.5) * wave(u, 2, -.3 * s)), 0, (6 * wave(u, 1, .1), 16 * wave(u, 1, -.05), 8 * wave(u, 1, .2))); gape(p, 9 + 6 * wave(u, 2)); ears(p, 6 * wave(u, 2, .2)); lidz(p, 50 * bump(u, .62, .72))


f.clip('idle', 2.4, loop=True, fn=idle, follow=FO); also(f, move='idle')
f.clip('hidden', 1.6, loop=True, fn=lambda p, t, u: (lay(p, -.80 + .02 * wave(u, 1)), gape(p, 2), lidz(p, 40, 10)))


def hum(p, t, u):                                                                                                                 # the snout and two lamps in a dark hole; everything trembles in the pitch of a low note
    b = .5 - .5 * np.cos(TAU * u * 4); lay(p, -.34 + .05 * wave(u, 1), head=(3 * wave(u, 1), 10 * wave(u, 1, .3), 5 * np.sin(TAU * 8 * u))); p.move('head', x=.012 * wave(u, 8), y=.008 * wave(u, 8, .25)); gape(p, 6 + 9 * b); lidz(p, -14 - 6 * b, -8); ears(p, 16 * b, 0)
    for e in ('eyeL', 'eyeR'): p.size(e, 1 + .16 * b)


f.clip('hum', 1.0, loop=True, fn=hum, follow=FO)


def outpose(p, t, u, k=1.):                                                                                                       # it hangs out and wonders
    lay(p, OUT + .05 * wave(u, 1), lambda s: (.17 * ss_(s) * wave(u, 1, -.42 * s) * k, (.11 * ss_(s) * wave(u, 1, .22 - .42 * s) - .035 * s * s) * k), 8 * wave(u, 1) * k, (8 * wave(u, 2, .1) * k, 20 * wave(u, 1, .1) * k, 12 * wave(u, 1, .4) * k)); gape(p, 18 + 10 * wave(u, 2) * k); ears(p, 10 * wave(u, 2)); lidz(p, 16 + 34 * bump(u, .3, .44) + 34 * bump(u, .5, .64))


f.clip('out', 2.0, loop=True, fn=outpose, follow=FO)


def strike(p, t, u):
    D = key(t, (0, -.34), (.13, -.52, 'out'), (.30, 1.88, 'in'), (.40, 1.80, 'out'), (.55, 1.86), (1.0, OUT)); r = ramp(t, .5, 1.0); s0 = bump(t, .18, .7)
    lay(p, D, lambda s: (.12 * s0 * np.sin(7 * s - 30 * t) * ss_(s) * (1 - r) + r * .17 * ss_(s) * np.sin(-TAU * .42 * s), r * (.11 * ss_(s) * np.sin(TAU * (.22 - .42 * s)) - .035 * s * s)), 0, (-22 * key(t, (.08, 0), (.24, 1), (.30, 0, 'in'), (.4, 0)) + r * 8 * np.sin(TAU * .1), 20 * r * np.sin(TAU * .1), 18 * tremble(t, .32, .36, .7, 9) + 12 * r * np.sin(TAU * .4)))
    gape(p, key(t, (0, 8), (.10, 4), (.25, 62, 'out'), (.30, 0, 'in'), (.36, 12), (.42, 2), (1.0, 18)), key(t, (.12, 0), (.25, 1), (.30, 0))); lidz(p, key(t, (0, -20), (.3, -26), (.5, 44), (1.0, 16))); ears(p, key(t, (0, 10), (.2, -34), (.32, 40, 'back'), (1., 0)))


f.clip('strike', 1.0, fn=strike, events=dict(strike=.30), follow=FO)


def back(p, t, u):
    D = key(t, (0, OUT), (.10, OUT + .08), (.60, -.80, 'in')); r = 1 - ramp(t, 0, .35); lay(p, D, lambda s: (r * .17 * ss_(s) * np.sin(-TAU * .42 * s), r * (.11 * ss_(s) * np.sin(TAU * (.22 - .42 * s)) - .035 * s * s)), 0, (r * 5, r * 12, r * 7)); gape(p, 18 * r); lidz(p, 16 - 40 * bump(t, .02, .4) + 24 * ramp(t, .4, .6)); ears(p, -24 * ramp(t, .1, .4))


f.clip('back', .6, fn=back, follow=FO)
f.clip('spawn', .9, fn=lambda p, t, u: (lay(p, key(t, (0, -.80), (.40, .62, 'back'), (.9, REST)), lambda s: (.08 * ss_(s) * np.sin(9 * t), 0)), gape(p, 40 * bump(t, .2, .7) + 9 * ramp(t, .5, .9)), ears(p, 30 * bump(t, .2, .6)), lidz(p, -20 * bump(t, .2, .8))), events=dict(open=.34), follow=FO)
f.clip('hurt', .25, fn=lambda p, t, u: (lay(p, REST), p.move('head', z=-.10 * hit(u), y=.03 * hit(u)), p.rot('head', -26 * hit(u), 0, 22 * hit(u)), gape(p, 9 + 30 * hit(u)), lidz(p, 40 * hit(u), 20 * hit(u)), p.squash('head', 1 - .12 * hit(u))), follow=FO)
f.clip('stun', 1.6, loop=True, fn=lambda p, t, u: (lay(p, 1.35, lambda s: (.16 * ss_(s) * wave(u, 1, -.2 * s), -.20 * s * s + .05 * ss_(s) * wave(u, 1, .25 - .2 * s)), 14 * wave(u, 1), (22 + 8 * wave(u, 1, .3), 0, 24 * wave(u, 1, .1))), gape(p, 30, .8), spin_eyes(p, u, 20), lidz(p, 22), ears(p, -26)), follow=FO)


def taunt(p, t, u):                                                                                                               # slap bass: the head goes up and down on the beat, tongue out
    b = bump(u, 0, 1); w = abs(np.sin(TAU * u * 2.5)); lay(p, REST + .35 * b, lambda s: (.10 * b * ss_(s * 1.4) * wave(u, 2.5, -.3 * s), .10 * b * w * ss_(s * 1.4)), 0, (-26 * b * w + 14 * b, 14 * b * wave(u, 2.5), 0)); gape(p, 9 + 34 * b * w, .9 * b * w); ears(p, 34 * b * w); lidz(p, 20 * b)


f.clip('taunt', 1.4, fn=taunt, follow=FO)


def die(p, t, u):                                                                                                                 # a string snaps, it goes stiff as a board, then limp
    k = ramp(t, .30, 1.1); st = 1 - ramp(t, .2, .4); lay(p, key(t, (0, 1.3), (.10, 1.75, 'out'), (.30, 1.72), (1.2, 1.45)), lambda s: (.05 * np.sin(60 * t) * st * ss_(s) + .10 * k * ss_(s), -.42 * k * s * s), 40 * k, (30 * k - 40 * st * bump(t, 0, .35), 0, 60 * k)); gape(p, 46 - 16 * k, k); lidz(p, -20 * st + 62 * k, 20 * k); ears(p, 40 * st - 50 * k); [p.rot(e, -40 * k) for e in ('eyeL', 'eyeR')]


f.clip('die', 1.2, fn=die, follow=FO)
f.hit('head', 'sphere', .22, (0, .03, .10), 'weak'); f.hit('head', 'sphere', .17, (0, -.01, .40), 'weak')
for i in (0, 2, 4, 6, 8): f.hit('n%d' % i, 'box', (.36, .36, .56), (0, 0, 0))
f.point('mouth', 'head', (0, -.04, ZH + .55), model=True)

if __name__ == '__main__': f.main()

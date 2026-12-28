"""FIREHYDRA: a hydrant with three heads on hoses, and no two of them agree. Left: angry. Middle: asleep. Right: silly. He hops, because hydrants have one foot. The yellow noses can be hooked: hook two and they tie themselves in a knot, the pressure goes into the front cap, and the cap glows."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))                                                    # noqa: E401,E702
from _f9 import *                                                                                                                 # noqa: F401,F403
from _f1b import lay

f = Foe('firehydra', 'FIREHYDRA', 'Three heads, one opinion about you.', floor=FLOOR, size=2.0, radius=.55, height=2.05, tex=1024, pen=.0088, accent='#ff4a1e', stats=dict(hp=260, speed=1.2), stride=.9, aim='body', aimLimit=(40, 16), outline=1., pitch=6); manyhits()
BASE = {1: V3(-.135, .98, .02), 2: V3(0, 1.02, -.02), 3: V3(.135, .98, .02)}; HEAD = {1: V3(-.56, 1.36, .30), 2: V3(0, 1.74, .16), 3: V3(.56, 1.30, .32)}; NB = 5; DOWN = {1: (.0, -.30), 2: (0., -.30), 3: (0., -.30)}
f.bone('root', None, (0, 0, 0)); f.bone('body', 'root', (0, .06, 0)); f.bone('cap', 'body', (0, .56, .25)); f.bone('top', 'body', (0, .90, 0))


def bez(a, b, c, d, t): t = np.asarray(t, float)[..., None]; return (1 - t) ** 3 * a + 3 * (1 - t) ** 2 * t * b + 3 * (1 - t) * t * t * c + t ** 3 * d                                                    # noqa: E302


def swan(i, h, fwd, up=.34, back=.26):
    """The line of a neck: straight up out of the hydrant, over, and into the back of a head that looks along fwd."""
    a = BASE[i]; return a, a + (.55 * (h[0] - a[0]) * .5, up, -.10), h - np.asarray(fwd) * back + (0, .02, 0), h - np.asarray(fwd) * .05


REST = {i: bez(*swan(i, HEAD[i], V3(0, 0, 1)), np.linspace(0, 1, NB + 1)) for i in (1, 2, 3)}
for i in (1, 2, 3):
    for k in range(NB): f.bone('n%d%s' % (i, 'abcde'[k]), 'top' if k == 0 else 'n%d%s' % (i, 'abcde'[k - 1]), tuple(REST[i][k]))
    h = HEAD[i]; f.bone('head%d' % i, 'n%de' % i, tuple(h)); f.bone('nose%d' % i, 'head%d' % i, tuple(h + (0, -.02, .10)))
f.bone('tongue', 'nose3', tuple(HEAD[3] + (0, -.05, .30))); f.bone('tongue1', 'tongue', tuple(HEAD[3] + (0, -.16, .36))); f.bone('night', 'head2', tuple(HEAD[2] + (0, .13, -.03))); f.bone('night1', 'night', tuple(HEAD[2] + (.13, .20, -.08))); f.bone('night2', 'night1', tuple(HEAD[2] + (.21, .08, -.09)))

# ---- the hydrant
f.add('foot', turned([(0, 0), (.330, 0), (.340, .012), (.340, .055), (.330, .066), (.270, .072), (.262, .090), (0, .090)], 16), 'red', 'body', line=1., contact=.6); f.add('bolts', same([turned([(0, .055), (.030, .055), (.030, .088), (.022, .096), (0, .096)], 6, at=(np.sin(a) * .295, 0, np.cos(a) * .295), shape=None) for a in np.arange(6) / 6 * TAU + .39]), 'steel', 'body', line=.7, contact=.3)
B = Sculpt(res=.0115, zone='red', bone='body'); B.add(lathe((0, 0, 0), [(0, .07), (.215, .07), (.222, .12), (.226, .40), (.232, .70), (.268, .73), (.272, .785), (.236, .81), (.222, .86), (.180, .93), (.110, .965), (0, .97)], .010)); B.add(cyl((0, .56, .20), .118, .16, .012, (90, 0, 0)), .025)
B.pair(cyl((-.235, .58, 0), .088, .15, .012, (0, 0, 90)), .02); [B.groove(cyl((0, 0, 0), .4, 2 * y, .0), .006, .006) for y in (.20,)]; f.sculpt('body', B, tris=660, weights='body')
f.add('band', turned([(0, .125), (.232, .125), (.242, .135), (.242, .165), (.232, .175), (0, .175)], 16), 'cream', 'body', line=.8, contact=.4)
f.add('sideL', turned([(0, .30), (.105, .30), (.112, .310), (.112, .345), (.100, .360), (.045, .368), (.045, .405), (0, .410)], 12, at=(0, .58, 0), axis=(-1, 0, 0), zones=['teal'] * 5 + ['steel'] * 3), 'teal', 'body', line=.9, contact=.5); f.mirror('sideL')
f.add('chain', same([ring((x, y, z), .024, .0075, 6, 3, deg=(90, 60 * k, 0), sq=1.) for k, (x, y, z) in enumerate(spline([(-.33, .47, .05), (-.26, .37, .19), (-.10, .34, .275), (-.02, .42, .30)], 6))]), 'steel', 'body', line=.6, contact=0)
f.add('cap', turned([(0, .245), (.150, .245), (.162, .258), (.162, .300), (.148, .318), (.120, .322), (.110, .345), (.056, .352), (0, .354)], 16, at=(0, .56, 0), axis=(0, 0, 1)), 'hot', 'cap', line=.9, contact=.4); f.add('nut', turned([(0, .345), (.050, .345), (.050, .392), (.040, .402), (0, .402)], 5, at=(0, .56, 0), axis=(0, 0, 1)), 'hot', 'cap', line=.8, contact=.2)
f.add('lugs', same([rounded((.040, .034, .040), .008, at=(np.cos(a) * .170, .56 + np.sin(a) * .170, .280), deg=(0, 0, np.degrees(a))) for a in np.radians((0, 90, 180, 270))]), 'hot', 'cap', line=.7, contact=.2)
f.add('sockets', same([turned([(0, -.055), (.082, -.055), (.090, -.045), (.090, -.010), (.080, 0), (.070, .010), (0, .012)], 12, at=tuple(BASE[i]), deg=(0, 0, {1: 14, 2: 0, 3: -14}[i])) for i in (1, 2, 3)]), 'brass', 'top', line=.8, contact=.5)

# ---- three hoses, three noses
for i in (1, 2, 3):
    h = HEAD[i]; f.add('hose%d' % i, pipe(bez(*swan(i, h, V3(0, 0, 1)), np.linspace(0, 1, 15)), .062, 8, 11, cap='flat'), 'hose', Chain(['n%d%s' % (i, c) for c in 'abcde'] + ['head%d' % i], tuple(h + (0, 0, .2)), .8), line=.9, contact=.4, dens=.9)
Hd = Sculpt(res=.0092, zone='red', bone='head1'); h = HEAD[1]; Hd.add(ell(h + (0, .010, .0), (.128, .118, .130))).add(cone(h + (0, -.012, .06), h + (0, -.020, .125), .098, .090), .03).add(torus(h + (0, .0, -.095), .078, .022, (90, 0, 0)), .01, 'brass'); Hd.pair(ell((h[0], 0, 0), (.0, .0, .0))) if False else None
f.sculpt('skull1', Hd, tris=250, weights='head1', contact=.5)
f.add('nose1', turned([(0, .105), (.082, .105), (.088, .115), (.088, .140), (.074, .150), (.060, .215), (.052, .270), (.072, .286), (.080, .300), (.080, .322), (.050, .326), (.040, .290), (0, .286)], 11, at=tuple(h + (0, -.020, 0)), axis=(0, 0, 1), zones=['brass'] * 6 + ['yellow'] * 4 + ['maw'] * 2), 'brass', 'nose1', line=.9, contact=.4, dens=1.05); f.add('ears1', same([rounded((.050, .036, .030), .008, at=tuple(h + (s * .098, -.020, .128))) for s in (-1, 1)]), 'yellow', 'nose1', line=.7, contact=.3)
for i in (2, 3): [f.again(n + '1', n + str(i), b + str(i), pos=tuple(HEAD[i] - HEAD[1])) for n, b in (('skull', 'head'), ('nose', 'nose'), ('ears', 'nose'))]
EY = {1: ((-1, .056, 8, 26, '#ffe23a', .36), (1, .056, 8, 26, '#ffe23a', .36)), 2: ((-1, .056, 12, -6, '#3ab8ff', .42), (1, .056, 12, -4, '#3ab8ff', .42)), 3: ((-1, .070, 50, 0, '#5af07a', .30), (1, .050, 40, 0, '#5af07a', .48))}
LC = {1: '#ff8a3a', 2: '#ffa8c8', 3: '#a8f0ff'}
for i, ee in EY.items():
    for (s, r, op, tl, col, pu), q in zip(ee, 'LR'):
        n = 'eye%d%s' % (i, q); f.eye(n, tuple(HEAD[i] + (s * .058, .082, .062)), r, 'head%d' % i, deg=(-4, 4 * s if i != 3 else -10 * s, 0), iris=col, pupil=pu, irisr=.66, white='#fffdf0', lid=LC[i], lidopen=op, lidtilt=tl * -s, glow=.8, both=False, n=9, dens=1.5); z = 'lid%d%s' % (i, q); c = f.coats_[z]; c.shine = 0; c.line = 0; c.crease = 0; c.ao = 0; c.dots = .2; c.solid = 0; c.glow = .25; f.get(n).contact = 0
# angry: a crest of steel spikes and a scowl; sleepy: a nightcap; silly: a tongue
f.add('crest', same([horn(tuple(HEAD[1] + (0, .100 + .02 * np.cos(a), -.02 - .085 * k)), tuple(HEAD[1] + (0, .215 - .02 * k, -.07 - .115 * k)), .030, n=5, rows=3) for k, a in ((-.4, 0), (.35, 0), (1.05, 1.))]), 'steel', 'head1', line=.8, contact=.3); f.add('browA', same([rounded((.092, .030, .040), .009, at=tuple(HEAD[1] + (s * .056, .142, .098)), deg=(0, 0, s * 26)) for s in (-1, 1)]), 'steel', 'head1', line=.8, contact=.3)
h = HEAD[2]; f.add('nightcap', pipe([h + (0, .080, -.028), h + (0, .125, -.035), h + (.035, .195, -.050), h + (.115, .225, -.070), h + (.190, .165, -.085), h + (.215, .070, -.090)], [.116, .104, .080, .056, .036, .020], 8, 9, up=(0, 0, 1)), 'teal', Chain(['night', 'night1', 'night2'], tuple(h + (.215, .03, -.09)), .7), line=.9, contact=.5); f.add('capband', ring(tuple(h + (0, .098, -.030)), .112, .024, 12, 5, deg=(-3, 0, 0)), 'cream', 'night', line=.8, contact=.4); f.add('bobble', globe(tuple(h + (.216, .035, -.090)), (.042, .042, .042), 8, 5), 'cream', 'night2', line=.8, contact=.3)
h = HEAD[3]; f.add('tongue', pipe([h + (0, -.028, .270), h + (.004, -.034, .345), h + (.010, -.085, .385), h + (.016, -.165, .385), h + (.020, -.225, .370)], [.034, .036, .038, .036, .020], 8, 9, flat=.42, up=(0, 0, 1)), 'tongue', Chain(['tongue', 'tongue1'], tuple(h + (.02, -.23, .37)), .8), line=.8, contact=.3, wobble=.4)

N0 = dict(grime=0, scuff=0); f.coat('red', '#ff4420', shade='#8a0f52', hi='#ffc09a', shine=.35, glow=.05, grime=.15, scuff=.45); f.coat('cream', '#fff0d0', shade='#c08ac8', hi='#ffffff', glow=.15, **N0); f.coat('steel', '#c8ccff', shade='#4a48a8', hi='#ffffff', shine=.6, glow=.05, **N0); f.coat('brass', '#ff9a2a', shade='#9a3a3a', hi='#fff0a8', shine=.6, glow=.10, **N0); f.coat('teal', '#22c8b8', shade='#125a8a', hi='#c8fff0', shine=.2, glow=.08, **N0); f.coat('hose', '#fff0d4', shade='#a87ac8', hi='#ffffff', shine=.05, glow=.10, **N0); yellow(f, 'yellow', line=.45, crease=.25, ao=.1); pink(f, 'hot'); f.coat('maw', '#3a0a4a', shade='#18041e', light=0); f.coat('tongue', '#ff6aa8', shade='#a82a7a', hi='#ffd8ea', shine=.5, glow=.1, **N0)


@f.under
def pattern(t):
    P = t.P; m = t.at('hose'); r = np.concatenate([P[:, :1] * 0]) ; d = np.min([np.linalg.norm(P - (bez(*swan(i, HEAD[i], V3(0, 0, 1)), np.array([k / 60.]))[0]), axis=1) + 0 * k for i in (1, 2, 3) for k in range(0, 0)] or [r[:, 0]], 0)                         # noqa: E203,F841
    best = np.full(len(P), 9.); u = np.zeros(len(P))
    for i in (1, 2, 3):
        Q = bez(*swan(i, HEAD[i], V3(0, 0, 1)), np.linspace(0, 1, 90)); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]
        for q, l in zip(Q, L): e = np.linalg.norm(P - q, axis=1); k = e < best; best[k] = e[k]; u[k] = l
    t.fill(m * (np.mod(u / .115, 1) < .22), '#ff4420'); t.fill(m * (np.abs(np.mod(u / .115, 1) - .11) < .035), '#fff0d4'); c = t.at('teal') * (P[:, 1] > 1.5); t.fill(c * (np.mod((P[:, 0] * .8 - P[:, 1]) / .062, 1) < .4), '#fff0d0')
    h = t.at('hot'); a = np.arctan2(P[:, 1] - .56, P[:, 0]); t.fill(h * (np.mod(a / TAU * 16, 1) < .22) * (np.abs(np.hypot(P[:, 0], P[:, 1] - .56) - .155) < .02), '#ffd0ea')


@f.over
def ink(t): [lids(t, f, 'eye%d%s' % (i, q), LC[i], lines=()) for i in (1, 2, 3) for q in 'LR']


# ================================================================================================ moves: three necks as lines, one foot that hops
def neck(p, i, h=None, look_=(0, 0, 0), up=.34, back=.26, via=None, thick=1., tw=0.):
    """Puts head i at h (space of the hydrant at rest), looking along the angles look_ (nose down, to its right, tilted)."""
    A, T = p.world(); k = p.sk.i('top'); to = lambda q: T[k] + A[k] @ (np.asarray(q, float) - p.sk.head[k]); h = HEAD[i] if h is None else np.asarray(h, float); R = rot(look_); d = R @ V3(0, 0, 1)                                # noqa: E731
    if via is None: Q = bez(*swan(i, h, d, up, back), np.linspace(0, 1, 40))
    else: Q = spline(np.array([BASE[i], BASE[i] + (0, .14, 0), *[np.asarray(v, float) for v in via], h - d * .16, h - d * .05]), 60)
    L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]; Q = np.stack([np.interp(np.linspace(0, L[-1], NB + 1), L, Q[:, j]) for j in range(3)], 1); bones = ['n%d%s' % (i, c) for c in 'abcde']; lay(p, bones, [to(q) for q in Q], REST[i][-1]); p.face('head%d' % i, _o(A[k]) @ R)
    e = p.sk.i('n%de' % i); A2, T2 = p.world(); g = p.sk.i('head%d' % i); p.c[g, 3:6] += np.linalg.solve(A2[e], to(h) - T2[g]); p._w = None
    return p


def _o(M): u, _, v = np.linalg.svd(M); return u @ v                                                                                # noqa: E302


def L3(a, b, k): return [np.asarray(x, float) + (np.asarray(y, float) - np.asarray(x, float)) * k for x, y in zip(a, b)]            # noqa: E302


def heads(p, S):                                                                                                                   # S = {i: (place, look, lid)}
    for i, (h, l, lid) in S.items(): neck(p, i, h, l); [p.rot('lid%d%s' % (i, q), lid) for q in 'LR']
    return p


REST3 = {1: (HEAD[1], V3(4, 10, 6), 0.), 2: (HEAD[2], V3(16, -4, 4), 10.), 3: (HEAD[3], V3(-4, -8, -12), 0.)}; Z3 = lambda S: np.concatenate([np.r_[S[i][0], S[i][1], S[i][2]] for i in (1, 2, 3)]); U3 = lambda v: {i: (v[7 * i - 7:7 * i - 4], v[7 * i - 4:7 * i - 1], v[7 * i - 1]) for i in (1, 2, 3)}                 # noqa: E731
def tr(*k): return lambda t: U3(key(t, *[(a, Z3(b)) + ((e,) if e else ()) for a, b, e in k]))                                       # noqa: E302
def add(S, i, d=(0, 0, 0), l=(0, 0, 0), lid=0.): h, a, b = S[i]; return {**S, i: (h + d, a + l, b + lid)}                           # noqa: E302


FO = [(['night', 'night1', 'night2'], 2.6, .25, .8), (['tongue', 'tongue1'], 3.2, .25, .7)]


def sway3(u, k=1., S=REST3):                                                                                                      # each breathes to his own beat; the middle one snores
    s = lambda n, ph: k * np.sin(TAU * (n * u + ph)); S = add(S, 1, (.02 * s(2, 0), .025 * s(2, .25), .03 * s(1, .1)), (3 * s(2, .1), 12 * s(1, .2), 3 * s(2, 0)), 6 * s(2, .3)); S = add(S, 2, (.035 * s(1, .1), .035 * s(1, .35), 0), (9 * s(1, .4), 0, 8 * s(1, .1)), 5 * s(1, .2)); return add(S, 3, (.05 * s(1, .6), .04 * s(2, .6), .02 * s(1, .3)), (5 * s(2, .4), 9 * s(1, .5), 12 * s(1, .7)))       # noqa: E731


def idle(p, t, u): p.size('body', 1, 1 + .012 * np.sin(TAU * u)); heads(p, sway3(u)); p.rot('eye3L', 0, 20 * wave(u, 2), 0); p.rot('eye3R', 0, -22 * wave(u, 2, .3), 0); p.rot('eye1L', 0, 14 * wave(u), 0); p.rot('eye1R', 0, 14 * wave(u), 0); [p.rot('lid1' + q, 40 * bump(u, .3, .36)) for q in 'LR']; [p.rot('lid3' + q, 58 * bump(u, .62, .70)) for q in 'LR']; p.size('nose2', 1 + .06 * wave(u, 1, .2), None, 1 - .05 * wave(u, 1, .2))
f.clip('idle', 2.4, loop=True, fn=idle, follow=FO)                                                                                # noqa: E305
LA, OF = .60, .20


def hop(p, t, u):
    z = hopz(u, .9, LA, OF); w = (u - OF) % 1. / ((LA - OF) % 1.); air = w < 1; y = .30 * 4 * w * (1 - w) if air else 0.; sq = 1 - .20 * bump((u - LA) % 1., 0, .26) - .16 * bump((u - LA) % 1., .30, .62) + (.10 * np.sin(np.pi * w) if air else 0)
    p.move('root', z=z, y=y); p.rot('root', 10 * np.sin(TAU * w) * -1 if air else 0); p.squash('body', sq); v = (1 - 2 * w) if air else -.4 * np.exp(-((u - LA) % 1.) * 9) * np.cos(((u - LA) % 1.) * 30); d = V3(0, -.12 * v, -.05 * abs(v)); S = REST3
    for i, l in ((1, (14 * v, 0, 0)), (2, (22 * v, 0, 10 * v)), (3, (18 * v, 0, -14 * v))): S = add(S, i, d * (1 + .3 * (i == 2)), l)
    heads(p, S); [p.rot('lid3' + q, -20) for q in 'LR']


f.clip('move', .8, loop=True, fn=hop, events=dict(step=LA * .8), follow=FO)
SW = {1: (V3(-.62, 1.40, -.10), V3(-20, 16, 8), -10.), 2: (V3(0, 1.62, -.22), V3(-24, 0, 0), -44.), 3: (V3(.62, 1.36, -.08), V3(-22, -16, -8), -20.)}; JE = {1: (V3(-.34, 1.18, .74), V3(4, 6, 0), 14.), 2: (V3(0, 1.46, .80), V3(6, 0, 0), -44.), 3: (V3(.34, 1.16, .74), V3(4, -6, 0), 40.)}; DR = {1: (V3(-.50, 1.10, .46), V3(40, 6, 0), 20.), 2: (V3(0, 1.36, .44), V3(46, 0, 0), 30.), 3: (V3(.50, 1.06, .46), V3(38, -6, 0), 30.)}
a_ = tr((0, REST3, None), (.16, add(add(add(REST3, 1, (.03, -.05, .1), (10, 0, 0)), 2, (0, -.08, .08), (14, 0, 0)), 3, (-.03, -.05, .1), (10, 0, 0)), 'ease'), (.50, SW, 'back'), (.80, SW, None))


def puff(p, k): [p.size('nose%d' % i, 1 + .34 * k, None, 1 - .14 * k) for i in (1, 2, 3)]                                           # noqa: E302


def tell(p, t, u): q = tremble(t, .42, .5, .79, 10); k = ramp(t, .2, .75); p.squash('body', 1 + .10 * k); p.rot('body', -7 * k, 0, 1.6 * q); S = a_(t); [S.__setitem__(i, (S[i][0] + V3(.012 * q, 0, 0), S[i][1], S[i][2])) for i in (1, 2, 3)]; heads(p, S); puff(p, k); p.size('cap', 1 + .10 * k)
f.clip('tell', .8, fn=tell, follow=FO)                                                                                            # noqa: E305


def jet(p, t, u):
    q = np.sin(TAU * u * 5); S = JE
    for i, ph in ((1, 0), (2, .33), (3, .66)): S = add(S, i, (.03 * np.sin(TAU * (2 * u + ph)), .03 * np.cos(TAU * (2 * u + ph)), .02 * np.sin(TAU * (5 * u + ph))), (3 * np.sin(TAU * (5 * u + ph)), 5 * np.sin(TAU * (u + ph)), 0))
    p.squash('body', .95 + .02 * q); p.rot('body', -5 + q, 0, 0); heads(p, S); puff(p, .35 + .15 * q)


f.clip('jet', .6, loop=True, fn=jet, follow=FO)
c_ = tr((0, JE, None), (.16, DR, 'out'), (.30, DR, None), (.5, REST3, 'ease')); f.clip('after', .5, fn=lambda p, t, u: (p.squash('body', key(t, (0, .95), (.12, 1.05), (.25, .97), (.5, 1))), p.rot('body', key(t, (0, -5), (.5, 0))), heads(p, c_(t)), puff(p, .35 * (1 - ramp(t, 0, .2))), [p.rot('head%d' % i, 0, 16 * np.sin(t * 50) * bump(t, .1, .45)) for i in (1, 2, 3)]), follow=FO)
# the knot: over, under, round, pull
KN = {1: ((.30, 1.44, .42), (0, 62, 20), [(-.10, 1.30, .22), (.10, 1.26, .40), (.26, 1.34, .30)]), 2: ((.03, 1.74, .30), (-28, 0, -30), [(.14, 1.24, .08), (.02, 1.30, .46), (-.16, 1.44, .36)]), 3: ((-.32, 1.36, .46), (6, -64, -20), [(.12, 1.34, .34), (-.06, 1.42, .24), (-.24, 1.40, .30)])}


def tie(p, k, q=0., tight=1.):
    for i, (h, l, via) in KN.items():
        A = bez(*swan(i, REST3[i][0], rot(REST3[i][1]) @ V3(0, 0, 1)), np.array([.35, .6, .85])); V = [a + (np.asarray(b) * (1, 1, 1) + (0, .02 * q * (i - 2), 0) - a) * k for a, b in zip(A, via)]; neck(p, i, REST3[i][0] + (V3(*h) + V3(.02 * q * (2 - i), .02 * q, 0) - REST3[i][0]) * k, REST3[i][1] + (V3(*l) + V3(6 * q, 0, 8 * q * (i - 2)) - REST3[i][1]) * k, via=V if k > .02 else None)
    [p.rot('lid1' + q_, -14 * k) for q_ in 'LR']; [p.rot('lid2' + q_, -48 * k) for q_ in 'LR']; [p.rot('lid3' + q_, -10 * k) for q_ in 'LR']


def swell(p, k): p.size('cap', 1 + .55 * k, None, 1 + .45 * k); p.size('body', 1 + .10 * k, 1 - .03 * k, 1 + .10 * k)                # noqa: E302


def knot(p, t, u): k = key(t, (0, 0), (.45, 1, 'in'), (.55, .94, 'out'), (.7, 1, 'ease')); p.rot('body', key(t, (0, 0), (.45, 8), (.55, -4), (.7, 0)), 0, 5 * np.sin(t * 26) * (1 - ramp(t, .4, .7))); tie(p, max(0, k), .6 * np.sin(t * 30) * ramp(t, .4, .5) * (1 - ramp(t, .6, .7))); swell(p, key(t, (.40, 0), (.62, 1, 'back')))
f.clip('knot', .7, fn=knot, events=dict(tie=.45), follow=FO)                                                                      # noqa: E305


def tied(p, t, u): s = np.sin(TAU * u); b = abs(np.sin(TAU * u * 2)); p.rot('body', 3 * np.sin(TAU * u * 2), 0, 5 * s); tie(p, 1, s); swell(p, 1 + .16 * b); p.rot('cap', 0, 0, 5 * np.sin(TAU * u * 6)); [p.rot('eye%d%s' % (i, q), 14 * s, 20 * np.sin(TAU * (u + i / 3.)), 0) for i in (1, 2, 3) for q in 'LR']
f.clip('tied', 1.4, loop=True, fn=tied, follow=FO)                                                                                # noqa: E305


def untie(p, t, u): k = key(t, (0, 1), (.16, 1.06, 'ease'), (.42, -.12, 'in'), (.55, .05), (.8, 0)); tie(p, k) if k > .02 else heads(p, REST3); swell(p, key(t, (0, 1), (.2, 1.2), (.40, 0, 'in'))); p.rot('body', key(t, (0, 0), (.16, 8), (.42, -8), (.8, 0))); p.squash('body', 1 + .10 * bump(t, .3, .6)); [p.rot('head%d' % i, 0, 0, 200 * bump(t, .30, .74) * (i - 2)) for i in (1, 3)]
f.clip('untie', .8, fn=untie, follow=FO)                                                                                          # noqa: E305


def spawn(p, t, u):                                                                                                               # through the wall, one hop
    k = np.clip(t / .45, 0, 1); p.move('root', z=-2.2 * (1 - k), y=.55 * 4 * k * (1 - k)); p.rot('root', 16 * (1 - k)); p.squash('body', key(t, (0, 1.1), (.44, 1.12), (.53, .74, 'out'), (.70, 1.08), (.85, .97), (1.1, 1))); heads(p, tr((0, SW, None), (.40, SW, None), (.55, DR, 'out'), (.78, add(REST3, 2, (0, .06, 0), (-14, 0, 0), -30), 'back'), (1.1, REST3, 'ease'))(t))


f.clip('spawn', 1.1, fn=spawn, events=dict(land=.45), follow=FO)


def hurt(p, t, u): k = hit(u); p.squash('body', 1 - .08 * k); p.rot('body', -7 * k); S = add(add(add(REST3, 1, (-.06 * k, .05 * k, -.12 * k), (-26 * k, 20 * k, 0), 46 * k), 2, (.03 * k, .04 * k, -.16 * k), (-34 * k, 0, 14 * k), -40 * k), 3, (.08 * k, .03 * k, -.12 * k), (-20 * k, -30 * k, 0), 40 * k); heads(p, S)
f.clip('hurt', .3, fn=hurt)                                                                                                       # noqa: E305


def stun(p, t, u):
    S = REST3
    for i in (1, 2, 3): a = TAU * (u + i / 3.); S = add(S, i, (.13 * np.cos(a), .10 * np.sin(2 * a) - .06, .13 * np.sin(a)), (22 + 14 * np.sin(a), 0, 24 * np.cos(a)), 24)
    p.rot('body', 4 * np.sin(TAU * u), 0, 5 * np.cos(TAU * u)); heads(p, S); [p.rot('eye%d%s' % (i, q), 22 * np.sin(TAU * 2 * u + (q == 'R') * 3), 22 * np.cos(TAU * 2 * u + (q == 'R') * 3), 0) for i in (1, 2, 3) for q in 'LR']


f.clip('stun', 1.6, loop=True, fn=stun, follow=FO)
TA = {1: (V3(-.46, 1.52, .52), V3(12, 8, 10), 14.), 2: (V3(0, 1.62, .24), V3(30, 0, 10), 14.), 3: (V3(.46, 1.58, .56), V3(-10, -6, -28), -16.)}


def taunt(p, t, u):                                                                                                               # the silly one blows a raspberry, the angry one looks at him
    k = ramp(t, .15, .3) * (1 - ramp(t, .95, 1.15)); S = tr((0, REST3, None), (.25, TA, 'back'), (1.0, {**TA, 1: (TA[1][0], V3(6, 74, 0), 0.)}, 'ease'), (1.3, REST3, 'ease'))(t); S = add(S, 3, (0, .012 * k * np.sin(t * 60), 0), (4 * k * np.sin(t * 60), 0, 14 * k * np.sin(t * 9))); heads(p, S); p.squash('body', 1 + .03 * k * np.sin(t * 24)); p.rot('tongue', -62 * k + 12 * k * np.sin(t * 60)); p.rot('tongue1', -24 * k + 26 * k * np.sin(t * 60 + 1.)); p.size('tongue', 1 + .2 * k, 1 + .3 * k, 1 + .2 * k)


f.clip('taunt', 1.3, fn=taunt, follow=FO[:1])
DD = {1: (V3(-.52, .34, .34), V3(70, -40, 20), 70.), 2: (V3(.05, .42, .56), V3(84, 0, 10), 60.), 3: (V3(.54, .30, .30), V3(64, 40, -20), 60.)}; UU = {1: (V3(-.42, 1.62, .04), V3(-70, 0, 14), -20.), 2: (V3(0, 1.95, .0), V3(-80, 0, 0), -44.), 3: (V3(.42, 1.60, .04), V3(-70, 0, -14), -20.)}


def die(p, t, u):                                                                                                                 # the cap goes off like a cork, the pressure is gone, three heads hang
    S = tr((0, REST3, None), (.18, UU, 'back'), (.55, UU, None), (.95, DD, 'in'), (1.05, add(add(DD, 1, (0, .05, 0)), 3, (0, .04, 0)), 'out'), (1.4, DD, 'in'))(t); p.squash('body', key(t, (0, 1), (.16, 1.18, 'out'), (.30, 1.06), (.95, .92), (1.4, .86))); p.rot('body', 0, 0, 4 * np.sin(t * 50) * bump(t, .1, .7)); heads(p, S); swell(p, .9 * bump(t, 0, .24)); k = ramp(t, .16, .75); p.move('cap', z=1.5 * k, y=.9 * np.sin(np.pi * min(1, k * 1.02)) - .47 * k); p.rot('cap', 0, 0, 0); p.rot('cap', 640 * k * 1.265); [p.rot('tongue', 30 * ramp(t, .9, 1.2))]


f.clip('die', 1.4, fn=die, events=dict(land=.75), follow=FO)
f.hit('cap', 'sphere', .20, (0, 0, .06), 'cap'); f.hit('body', 'box', (.56, .52, .56), (0, .22, 0)); f.hit('body', 'box', (.86, .52, .58), (0, .68, 0)); f.hit('body', 'box', (.70, .12, .70), (0, 0, 0))
for i in (1, 2, 3): f.hit('head%d' % i, 'sphere', .20, (0, .03, .0), 'head'); f.hit('nose%d' % i, 'sphere', .15, (0, -.02, .14)); f.hit('n%dc' % i, 'sphere', .17, (0, .0, 0)); f.hit('n%de' % i, 'sphere', .13, (0, 0, 0))
f.hit('night1', 'sphere', .16, (.04, -.02, 0)); f.hit('tongue1', 'sphere', .12, (0, -.02, 0))
for i in (1, 2, 3): f.point('mouth%d' % i, 'nose%d' % i, tuple(HEAD[i] + (0, -.02, .33)), model=True); f.point('head%d' % i, 'head%d' % i)
f.point('cap', 'cap', (0, .56, .36), model=True)
if __name__ == '__main__': f.main()

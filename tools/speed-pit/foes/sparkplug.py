"""SPARK PLUG: fell out of an engine and has been charging himself ever since. Ceramic face, a nut for a belly, two cables for arms with a plug at each end, two for legs with clamps as shoes, hair of lightning.
The pink terminal on his head is where it hurts. Water, or his own prongs in the wrong place = short circuit, hair hangs, 2.5 s of peace."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))                                                    # noqa: E401,E702
from _f10 import *                                                                                                                # noqa: F401,F403
from _f1b import short as _sh

f = Foe('sparkplug', 'SPARK PLUG', 'Has not been himself since the car.', floor=FLOOR, size=1.6, radius=.42, height=1.9, tex=1024, pen=.0085, accent='#6af0ff', stats=dict(hp=140, speed=2.4), stride=1.0, aim='', pitch=7)
f.bone('root', None, (0, 0, 0)); f.bone('hips', 'root', (0, .46, 0)); f.bone('belly', 'hips', (0, .68, 0)); f.bone('head', 'belly', (0, .88, 0)); f.bone('neck', 'head', (0, 1.27, 0)); f.bone('cap', 'neck', (0, 1.45, 0)); f.bone('maw', 'head', (0, .945, .265)); f.bone('tail', 'hips', (0, .50, -.15)); f.bone('arc', 'root', (0, 1.0, .60))
AP = [(.255, .88, .0), (.350, .855, .015), (.420, .775, .03), (.455, .665, .06), (.465, .55, .13)]; AE = (.465, .55, .33); LP = [(.095, .46, .0), (.165, .28, .03), (.170, .10, .0)]
for s, q in ((-1, 'L'), (1, 'R')):
    m = V3(s, 1, 1); [f.bone('arm%d%s' % (i, q) if i < 4 else 'hand' + q, 'belly' if i == 0 else 'arm%d%s' % (i - 1, q), tuple(V3(*AP[i]) * m)) for i in range(5)]; [f.bone('leg%d%s' % (i, q) if i < 2 else 'foot' + q, 'hips' if i == 0 else 'leg%d%s' % (i - 1, q), tuple(V3(*LP[i]) * m)) for i in range(3)]
HA = [(np.radians(a), t, l) for a, t, l in ((60, 64, .40), (-64, 70, .44), (104, 44, .48), (-110, 48, .46), (158, 32, .52), (-152, 30, .46))]
for i, (a, t, l) in enumerate(HA): f.bone('h%d' % i, 'neck', (.105 * np.sin(a), 1.43, .105 * np.cos(a)))

# ---- threads, nut, ceramic, ribs, terminal
n = 6
f.add('thread', turned([(0, .435), (.120, .44)] + [q for i in range(n) for q in ((.178, .460 + i * .030), (.140, .475 + i * .030))] + [(.140, .66)], 14, edge=20), 'steel', 'hips', line=.8, contact=.6)
f.add('nut', turned([(.150, .610), (.285, .625), (.330, .660), (.330, .800), (.285, .840), (.150, .850)], 6, edge=16), 'nut', 'belly', line=1.1, contact=.7)
f.add('ceramic', turned([(.200, .835), (.265, .855), (.300, .92), (.310, 1.02), (.295, 1.12), (.250, 1.21), (.185, 1.265), (.170, 1.28)], 22, edge=60), 'ceramic', Chain(['head', 'neck'], (0, 1.45, 0), .5), line=1., contact=.6, dens=1.2)
f.add('ribs', turned([(.165, 1.262), (.225, 1.282), (.225, 1.305), (.158, 1.325), (.205, 1.345), (.205, 1.366), (.145, 1.386), (.185, 1.404), (.185, 1.424), (.10, 1.45)], 18, edge=40), 'ceramic', 'neck', line=.8, contact=.6)
f.add('cap', turned([(.075, 1.43), (.075, 1.485), (.150, 1.500), (.160, 1.530), (.160, 1.575), (.105, 1.605), (.105, 1.630), (.150, 1.655), (.150, 1.705), (.100, 1.745), (0, 1.755)], 14, edge=34), 'hot', 'cap', line=.9, contact=.4, dens=1.2)
f.add('hook', merge(pipe([(0, .52, -.13), (0, .50, -.24), (0, .54, -.33), (0, .64, -.34), (0, .67, -.29)], [.036, .034, .032, .030, .030], 6, 7), globe((0, .675, -.24), (.022, .022, .022), 6, 4).zoned('bolt')), 'steel', 'tail', line=.8, wobble=.2, contact=.5)

# ---- a face that has seen 12 volts too many: one eye bigger than the other
f.eye('eyeL', (-.115, 1.105, .264), .122, 'head', deg=(-3, -14, 0), flat=.72, iris='#ff8a1a', pupil=.26, irisr=.60, white='#ffffff', lid='#7fa2e8', lidopen=40, low='#a8c0f4', lowopen=48, lidtilt=-12, glow=.4, n=14, dens=1.5); f.get('eyeL').contact = 0; puffy(f, k=1.09)
for z in ('lidL', 'lowL'): c = f.coats_[z]; c.shine = 0; c.line = .5; c.ao = .2; c.dots = .2; c.solid = 0; c.light = 0
f.add('maw', globe((0, .945, .272), (.158, .058, .040), 16, 7), 'maw', 'maw', line=.8, contact=0)
ZZ = lambda y, d, k: merge(*[plate([(-.023, 0), (.023, 0), (0, d * 1.12)], .022, .003).at((x, y - .10 * x * x * 8 * (1 if d > 0 else -1) * .0, .302 - x * x * 1.1), (0, np.degrees(x * 3.2), 0)) for x in k])                         # noqa: E731
f.add('teeth', merge(ZZ(.992, -.052, np.linspace(-.110, .110, 5)), ZZ(.900, .046, np.linspace(-.084, .084, 4))), 'tooth', 'maw', line=.2, contact=0, dens=2.2)

# ---- cables: arms red and blue, a plug at the end of each
m = V3(-1, 1, 1); c = V3(*AP[4]) * m; k_ = V3(*LP[2]) * m
PL = merge(rounded((.185, .140, .165), .036, at=c + V3(0, 0, .062)), turned([(0, -.07), (.056, -.055), (.066, -.02), (.068, .01)], 9, at=c + V3(0, 0, -.005), axis=(0, 0, 1)), rounded((.140, .105, .060), .020, at=c + V3(0, 0, .160)), *[plate([(-.022, 0), (.022, 0), (.022, .135), (.012, .160), (-.012, .160), (-.022, .135)], .019, .004).at(c + V3(x, 0, .180), (90, 0, 90)).zoned('brass') for x in (-.042, .042)])
FT = merge(rounded((.150, .060, .260), .024, at=k_ + V3(0, -.066, .070)), plate([(-.060, 0), (.060, 0), (.042, .220), (-.042, .220)], .036, .009).at(k_ + V3(0, -.004, -.045), (74, 0, 0)), ring(k_ + V3(0, -.024, .0), .044, .015, 8, 4, deg=(0, 0, 90)).zoned('steel'), globe(k_ + V3(0, .0, 0), (.046, .046, .046), 7, 5), *[horn(k_ + V3(x, -.050, .196), k_ + V3(x, .0, .218), .021, n=4, rows=2).zoned('steel') for x in (-.044, 0, .044)])
for q, z in (('L', ''), ('R', 'r')):
    o = (lambda a: a) if q == 'L' else (lambda a: a.flip()); s = -1 if q == 'L' else 1; e = V3(s, 1, 1)
    f.add('arm' + q, o(pipe([V3(*b) * m for b in AP], .044, 7, 13, cap='flat')), 'cable' + z, Chain(['arm%d%s' % (i, q) for i in range(4)], tuple(V3(*AP[4]) * e)), line=.8, contact=.5); f.add('hand' + q, o(PL).zoned('plug' + z, 'plug') if False else o(PL), 'plug' + z, 'hand' + q, line=.9, contact=.5, dens=1.1)
    f.add('leg' + q, o(pipe([V3(*b) * m for b in LP], .040, 7, 8, cap='flat')), 'cable' + z, Chain(['leg0' + q, 'leg1' + q], tuple(V3(*LP[2]) * e)), line=.8, contact=.5); f.add('foot' + q, o(FT), 'plug' + z, 'foot' + q, line=.9, contact=.5)

# ---- hair: six bolts, each on its own bone, and a ball of sparks for the blows
BO = [(-.02, 0), (.075, .34), (-.040, .40), (.060, .72), (-.022, .77), (.022, 1.0)]; BR = [.055, .050, .048, .038, .034, .005]
BOLT = lambda at, R, l, w=1.: pipe([V3(*at) + R @ V3(x * w, y * l, 0) for x, y in BO], [b * w for b in BR], 4, 6, flat=.45, up=tuple(R[:, 2]), smooth=False)      # noqa: E731
for i, (a, t, l) in enumerate(HA): d = V3(np.sin(np.radians(t)) * np.sin(a), np.cos(np.radians(t)), np.sin(np.radians(t)) * np.cos(a)); f.add('hair%d' % i, BOLT(f.sk.pos('h%d' % i) - d * .02, look(d, (np.sin(a) * .3 + .2, 0, np.cos(a) + (.8 if abs(np.cos(a)) < .3 else 0))), l), 'bolt', 'h%d' % i, line=.8, contact=0)                # noqa: F405
AC = f.sk.pos('arc'); f.add('arc', merge(globe(AC, (.10, .10, .10), 8, 6), *[BOLT(AC, look(V3(*d), (.3, .2, .9)), .34, .85) for d in ((0, 1, 0), (.95, .3, .1), (-.95, .3, -.1), (.6, -.8, .1), (-.6, -.8, 0), (.2, .1, 1.))]), 'bolt', 'arc', line=.7, contact=0, dens=.8)          # noqa: F405

f.coat('ceramic', '#fff4dc', shade='#8a86d0', hi='#ffffff', shine=.8, dots=.55, **N0); f.coat('steel', '#c4d0f4', shade='#4648a0', hi='#ffffff', shine=.8, **N0); f.coat('nut', '#ff9c2e', shade='#a03a3a', hi='#fff0b0', shine=.7, **N0); f.coat('cable', '#ff4632', shade='#96124a', hi='#ffb09a', shine=.4, **N0); f.coat('plug', '#ff4632', shade='#8a1048', hi='#ffc0a8', shine=.45, **N0)
f.coat('brass', '#ffd98a', shade='#b06a2a', hi='#ffffff', shine=.9, **N0); f.coat('bolt', '#9af6ff', shade='#4ac8ff', hi='#ffffff', glow=1., light=0, ao=0, dots=0, **N0); f.coat('cabler', '#2f7dff', shade='#1c1f96', hi='#a8d8ff', shine=.4, **N0); f.coat('plugr', '#2f7dff', shade='#181c8c', hi='#b8dcff', shine=.45, **N0); f.coat('tooth', '#f4f8ff', shade='#b8b8f0', light=0, ao=0, crease=0, solid=0, **N0); f.coat('maw', '#3a0a3c', shade='#1c0424', light=0, ao=.2, **N0); pink(f, 'hot', shine=.6)


@f.under
def pattern(t):
    P = t.P; X, Y, Z = P.T; c = t.at('ceramic'); t.fill(c * (np.abs(Y - .862) < .013), '#2a5cff'); t.fill(c * (np.abs(Y - 1.236) < .011), '#2a5cff'); t.fill(c * (np.abs(Y - 1.258) < .005), '#2a5cff')
    q = np.maximum(t.at('cable'), t.at('cabler')); t.fill(q * t.bands(t.st[:, 0] + t.st[:, 1] * .06, .075, .16), '#ffe9d0')                                    # a thin spiral along the cable
    t.fill(c * np.clip((.05 - np.hypot(np.abs(X) - .205, (Y - .985) * 1.1)) * 60, 0, 1) * (Z > 0) * .8, '#ff9ab0')                 # warm cheeks


@f.over
def drawings(t):
    P = t.P; X, Y, Z = P.T; lids(t, f, color='#7fa2e8', lines=(34.,), low=True)
    n_ = t.at('nut') * (Z > .22); b = [(-.045, .012), (.012, .078), (.004, .022), (.045, .022), (-.012, -.072), (-.002, -.012), (-.045, -.012)]
    t.fill(n_ * t.edge(pdist(X, Y - .728, b)), '#fff6d0'); s = t.at('steel') * (Y < .66) * (Z > -.2); t.fill(s * (t.noise(16, 2, 7) > .64), '#8a7ac0')


# ---- moves
FO = [(['tail'], 3.2, .22, .8)]
SH = {q: V3(s * .255, .88, 0) for s, q in ((-1, 'L'), (1, 'R'))}; HD = {'L': (-.47, .55, .13), 'R': (.47, .55, .13)}


def cables(p, L=None, R=None, dl=(0, -.55, .85), dr=(0, -.55, .85), sag=(0, 0), feet=((0, 0, 0), (0, 0, 0)), tilt=(0, 0), knee=(.10, .10)):
    """Hands (places in the world) and the way their prongs point; feet (offsets) with toes down by tilt."""
    for q, s, g, d, k in (('L', -1, L, dl, sag[0]), ('R', 1, R, dr, sag[1])):
        a = p.where('arm0' + q); g = V3(*(g if g is not None else HD[q])); d = V3(*d) / np.linalg.norm(d); w = g - d * .05; D = np.linalg.norm(w - a); o = p.world()[0][p.sk.i('belly')] @ V3(s, .15, 0); c1 = a + o * (.10 + .30 * max(.62 - D, 0)) + V3(0, -.02 - k, 0); c2 = w - d * (.10 + .25 * max(.62 - D, 0)) + V3(0, -k, 0)
        B = lambda x: a * (1 - x) ** 3 + c1 * 3 * x * (1 - x) ** 2 + c2 * 3 * x * x * (1 - x) + w * x ** 3                                # noqa: E731
        lay(p, ['arm%d%s' % (i, q) for i in range(4)] + ['hand' + q], [a, B(.27), B(.54), B(.80), w, w + d * .2], tuple(V3(*AE) * (s, 1, 1)))
    for q, s, o, r, k in (('L', -1, feet[0], tilt[0], knee[0]), ('R', 1, feet[1], tilt[1], knee[1])):
        h = p.where('leg0' + q); a = p.sk.pos('foot' + q) + V3(*o); k_ = (h + a) / 2 + V3(s * .045, 0, k + .06 * np.clip(.40 - (h - a)[1], 0, .4) * 3); lay(p, ['leg0' + q, 'leg1' + q, 'foot' + q], [h, k_, a, a + V3(0, -.1, 0)], tuple(p.sk.pos('foot' + q) + V3(0, -.1, 0))); p.face('foot' + q, None, r)
    return p


def hair(p, a=0., t=0., k=1., amp=1.):
    """a: 1 stands up, 0 rest, -1 hangs; k = length."""
    for i, (az, ti, l) in enumerate(HA):
        d = (-(ti - 16 - 12 * (i < 2)) * a if a > 0 else (158 - ti) * -a) + amp * 5 * np.sin(TAU * (t * 2 + i * .37)); x = V3(np.cos(az), 0, -np.sin(az)); c, s = np.cos(np.radians(d)), np.sin(np.radians(d)); K = np.array([[0, -x[2], x[1]], [x[2], 0, -x[0]], [-x[1], x[0], 0]]); p.turn('h%d' % i, np.eye(3) * c + s * K + (1 - c) * np.outer(x, x)); q = max(k * (1 + .35 * max(a, 0) + amp * .14 * np.sin(TAU * (t * 3 + i * .61))), .001); p.size('h%d' % i, min(q, 1.3), q, min(q, 1.3))


def face_(p, maw=.3, bl=0., look_=(0, 0), wide=0.): p.size('maw', .94 + .10 * maw, .55 + .80 * maw, 1); [(p.rot('lid' + q, 62 * bl - 26 * wide + (10 if q == 'R' else 0) * (1 - wide)), p.rot('low' + q, -34 * bl + 14 * wide), p.rot('eye' + q, look_[1], look_[0])) for q in 'LR']


def arc_(p, at=None, k=0., t=0.):
    if at is not None and k > .02: p.move('arc', *(V3(*at) - AC))
    else: p.move('arc', 0, -.35, -.60)
    p.rot('arc', 0, 0, 400 * t); p.size('arc', max(k * (1 + .22 * np.sin(TAU * 13 * t)), .001))


def body(p, y=0., x=0., z=0., r=(0, 0, 0), b=(0, 0, 0), n=(0, 0, 0)): p.move('hips', x, y, z); p.rot('hips', *r); p.rot('belly', b[0] * .4, b[1] * .4, b[2] * .4); p.rot('head', b[0] * .6, b[1] * .6, b[2] * .6); p.rot('neck', *n)


def rel(p, q, v): return p.where('arm0' + q) + V3(*v)


def idle(p, t, u):
    s = wave(u, 2); tw = bump(u, .62, .68) + bump(u, .72, .78); body(p, -.014 * s, .015 * wave(u), 0, (0, 0, 2 * wave(u)), (2 * s, 7 * wave(u, 1, .1) + 10 * tw, 3 * wave(u, 1, .3)), (3 * s, 0, 6 * tw)); face_(p, .25 + .15 * s + .5 * tw, bump(u, .30, .36) + bump(u, .84, .89), (10 * wave(u, 1, .1), 0), tw); arc_(p, None, 0)
    cables(p, rel(p, 'L', (-.22, -.33 + .02 * s, .13)), rel(p, 'R', (.22, -.33 - .02 * s, .13 + .06 * tw)), (-.1 + .1 * s, -.5, .85), (.1, -.5 + .5 * tw, .85)); hair(p, .30 * tw, u, 1.)


f.clip('idle', 2.0, loop=True, fn=idle, follow=FO)


def walk(p, t, u):
    zl, yl, _ = stride(u, 1.0, .13, .5, 0); zr, yr, _ = stride(u, 1.0, .13, .5, .5); w = wave(u); body(p, -.035 + .035 * wave(u, 2, .1), .035 * w, 0, (8, 8 * w, -6 * w), (3, -14 * w, 8 * wave(u, 1, .08)), (-6, 0, 5 * wave(u, 1, .2))); face_(p, .4 + .2 * wave(u, 2)); arc_(p, None, 0)
    cables(p, rel(p, 'L', (-.20, -.30 + .05 * abs(w), .10 - .26 * w)), rel(p, 'R', (.20, -.30 + .05 * abs(w), .10 + .26 * w)), (-.2, -.5 - .3 * w, .8), (.2, -.5 + .3 * w, .8), feet=((.02, yl, zl), (-.02, yr, zr)), tilt=(26 * yl / .13, 26 * yr / .13)); hair(p, -.10, u)


f.clip('move', .6, loop=True, fn=walk, events=[(.03, 'step'), (.33, 'step')], follow=FO)
UPL, UPR = V3(-.13, 2.10, .10), V3(.13, 2.10, .10)


def tell(p, t, u):                                                                                                                # both plugs over his head, the hair stands up, the arc grows between them
    a = key(t, (0, 0), (.10, -.12, 'out'), (.42, 1, 'back'), (.7, 1)); j = tremor(t, .40, .74, 15); body(p, -.05 * bump(t, .02, .25) + .02 * a, .006 * j, 0, (-6 * a, 0, 0), (-9 * a, 0, 0), (4 * a, 0, 0)); face_(p, .3 + .7 * a, 0, (0, -8 * a), .8 * a); l, r = rel(p, 'L', (-.22, -.33, .13)), rel(p, 'R', (.22, -.33, .13)); m = V3(0, 0, 0)
    o = lambda s: V3(s * .85, 1.35, .10)                                                                                          # noqa: E731
    A = np.clip(a, 0, 1.1); B = lambda q, s, g: q * (1 - A) ** 2 + o(s) * 2 * A * (1 - A) + g * A * A                              # noqa: E731
    cables(p, B(l, -1, UPL + (-.16, 0, 0)) + (0, .01 * j, 0), B(r, 1, UPR + (.16, 0, 0)), lerp(V3(0, -.5, .85), V3(1, .12, 0), A), lerp(V3(0, -.5, .85), V3(-1, .12, 0), A), feet=((-.03 * A, 0, 0), (.03 * A, 0, 0))); arc_(p, (0, 2.10, .10), key(t, (0, 0), (.38, 0), (.62, 1.0), (.7, 1.1)), t); hair(p, .85 * ss(.05, .5, t), t * 2, 1.)


f.clip('tell', .7, fn=tell, follow=FO)


def zap(p, t, u):
    a = key(t, (0, 1), (.04, 1.05), (.14, 0, 'in')); b = key(t, (.04, 0), (.14, 1, 'in'), (.40, .94), (.8, 0, 'ease')); k = .02 * np.sin(TAU * 16 * t) * bump(t, .10, .46); body(p, -.07 * b + .02 * a, 0, .05 * b, (-6 * a + 12 * b, 0, 0), (-9 * a + 10 * b, 0, 0), (4 * a - 14 * b, 0, 0)); face_(p, .3 + .7 * max(a, b), 0, (0, -8 * a), .8 * max(a, b))
    q = {s: rel(p, s, (x * .22, -.33, .13)) for s, x in (('L', -1), ('R', 1))}; g = lambda s, x: lerp(q[s] * (1 - a) + (UPL if x < 0 else UPR) * a + V3(x * .16 * a, 0, 0), V3(x * .085, 1.06 + k, .66 - k), b)            # noqa: E731
    cables(p, g('L', -1), g('R', 1), lerp(lerp(V3(0, -.5, .85), V3(1, .12, 0), a), V3(.05, 0, 1), b), lerp(lerp(V3(0, -.5, .85), V3(-1, .12, 0), a), V3(-.05, 0, 1), b), feet=((-.04, 0, .16 * b), (.04, 0, -.14 * b))); arc_(p, lerp(V3(0, 2.10, .10), V3(0, 1.06, .86), 1 - np.clip(a, 0, 1)), 1.1 * a * (t < .1) + key(t, (.06, .3), (.15, 1.35, 'out'), (.34, .9), (.48, 0)), t); hair(p, .85 * (1 - ss(.10, .5, t)) , t * 2, 1.)


f.clip('zap', .8, fn=zap, events=dict(fire=.15), follow=FO)


def tellground(p, t, u):
    a = key(t, (0, 0), (.09, -.12, 'out'), (.36, 1, 'back'), (.6, 1)); j = tremor(t, .34, .64, 15); body(p, .10 * a, .006 * j, -.04 * a, (-10 * a, 0, 0), (-14 * a, 0, 0), (6 * a, 0, 0)); face_(p, .3 + .6 * a, 0, (0, 10 * a), .5 * a); q = {s: rel(p, s, (x * .22, -.33, .13)) for s, x in (('L', -1), ('R', 1))}
    cables(p, lerp(q['L'], V3(-.72, 1.50, .02), a), lerp(q['R'], V3(.72, 1.50, .02), a), lerp(V3(0, -.5, .85), V3(.25, -.95, .30), a), lerp(V3(0, -.5, .85), V3(-.25, -.95, .30), a), feet=((-.05 * a, 0, 0), (.05 * a, 0, 0)), tilt=(24 * a, 24 * a)); arc_(p, None, 0); hair(p, .5 * ss(.05, .4, t), t * 2)


f.clip('tellground', .6, fn=tellground, follow=FO)


def ground(p, t, u):
    a = key(t, (0, 1), (.06, 1.05), (.20, 0, 'in')); b = key(t, (.06, 0), (.20, 1, 'in'), (.52, .97), (.9, 0, 'ease')); k = np.sin(TAU * 17 * t) * bump(t, .18, .60); body(p, .10 * a - .20 * b + .01 * k, .008 * k, -.04 * a + .02 * b, (-10 * a + 16 * b, 0, 0), (-14 * a + 20 * b, 0, 2 * k), (6 * a - 26 * b, 0, 0)); face_(p, .3 + .7 * max(a, b), 0, (0, 10 * a), .5 * a + 1. * b * (t < .55))
    q = {s: rel(p, s, (x * .22, -.33, .13)) for s, x in (('L', -1), ('R', 1))}; g = lambda s, x: q[s] * (1 - min(a, 1) - b * (1 - a)) + V3(x * .72, 1.50, .02) * min(a, 1) + V3(x * .40, .225, .42) * b * (1 - a)                    # noqa: E731
    cables(p, g('L', -1), g('R', 1), lerp(lerp(V3(0, -.5, .85), V3(.25, -.95, .30), a), V3(0, -1, .12), b), lerp(lerp(V3(0, -.5, .85), V3(-.25, -.95, .30), a), V3(0, -1, .12), b), feet=((-.07 * b, 0, -.02), (.07 * b, 0, -.02)), knee=(.10 + .10 * b, .10 + .10 * b)); arc_(p, (0, .14, .42), key(t, (.16, 0), (.22, 1.3, 'out'), (.40, 1.), (.58, 0)), t); hair(p, .5 * a + 1. * b * (1 - ss(.45, .8, t)), t * 3)


f.clip('ground', .9, fn=ground, events=dict(shock=.22), follow=FO)


def limp(p, t, u, k=1.):
    """Shorted: everything hangs, he sways like a drunk lamp post."""
    s = wave(u); body(p, -.10 * k, .03 * s * k, 0, (4 * k, 0, 5 * s * k), (13 * k, 5 * s * k, 8 * wave(u, 1, .1) * k), (20 * k, 0, 10 * wave(u, 1, .2) * k)); face_(p, .55 * k, .42 * k, (0, 0)); [p.rot('eye' + q, 14 * np.sin(TAU * (u * x + h)) * k, 14 * np.cos(TAU * (u * x + h)) * k) for q, x, h in (('L', 1, 0), ('R', -1, .3))]


def shorted(p, t, u): limp(p, t, u); s = wave(u, 1, .15); cables(p, V3(-.40 + .05 * s, .20, .20 + .03 * s), V3(.40 + .05 * s, .20, .20 - .03 * s), (.1, -1, .15), (-.1, -1, .15), feet=((-.05, 0, .02), (.05, 0, -.04)), knee=(.16, .16)); arc_(p, None, 0); hair(p, -.93 + .05 * s, 0, .92, 0)


f.clip('shorted', 1.4, loop=True, fn=shorted, follow=FO); also(f, stun='shorted')


def shrt(p, t, u):
    """Stiff as a star, then down."""
    a = key(t, (0, .4), (.04, 1), (.20, 1), (.32, 0, 'in')); b = ss(.22, .46, t); j = np.sin(TAU * 19 * t) * a; limp(p, 0, 0, b); p.move('hips', .012 * j, .08 * a, 0); p.rot('head', -8 * a, 0, 4 * j); [(p.rot('lid' + q, -30 * a), p.rot('low' + q, 14 * a)) for q in 'LR']; p.size('maw', 1, 1 + .6 * a, 1); H = {s: rel(p, s, (x * .22, -.33, .13)) * (1 - max(a, b)) + V3(x * .86, 1.20 + .02 * j, .05) * a + V3(x * .40, .20, .20) * b * (1 - a) for s, x in (('L', -1), ('R', 1))}
    if a + b > 1: pass
    cables(p, H['L'], H['R'], lerp(lerp(V3(0, -.5, .85), V3(-1, .3, 0), a), V3(.1, -1, .15), b * (1 - a)), lerp(lerp(V3(0, -.5, .85), V3(1, .3, 0), a), V3(-.1, -1, .15), b * (1 - a)), feet=((-.14 * a - .05 * b, .10 * a, .02 * b), (.14 * a + .05 * b, .10 * a, -.04 * b)), knee=(.10 + .06 * b,) * 2); arc_(p, (0, 1.05, .10), key(t, (0, 2.2), (.06, 3.2), (.16, 2.6), (.26, 0)), t); hair(p, .4 * a - .93 * b, t * 3, 1 + .55 * a - .08 * b, 1 - b)


f.clip('short', .5, fn=shrt, events=dict(spark=.05), follow=FO)


def recharge(p, t, u):                                                                                                            # plugs himself into himself, hums, and the hair is back
    k = 1 - ss(.10, .50, t); c = key(t, (0, 0), (.30, 1, 'ease'), (.55, 1), (.8, 0, 'ease')); z = bump(t, .46, .72); j = np.sin(TAU * 15 * t) * bump(t, .28, .56); limp(p, 0, 0, k); p.move('hips', .008 * j, .07 * z, 0); p.rot('head', -8 * z, 0, 2 * j); q = {s: lerp(rel(p, s, (x * .22, -.33, .13)), V3(x * .40, .20, .20), k * (1 - c)) for s, x in (('L', -1), ('R', 1))}; [(p.rot('lid' + s, -30 * z)) for s in 'LR']
    cables(p, lerp(q['L'], V3(-.15, .74, .50), c), lerp(q['R'], V3(.15, .74, .50), c), lerp(V3(0, -.6, .8), V3(1, 0, .1), c), lerp(V3(0, -.6, .8), V3(-1, 0, .1), c), feet=((-.05 * k, .06 * z, .02 * k), (.05 * k, .06 * z, -.04 * k))); arc_(p, (0, .74, .52), key(t, (.26, 0), (.46, .8), (.52, 1.5, 'out'), (.66, 0)), t); hair(p, -.93 * (1 - ss(.44, .54, t)) + .9 * bump(t, .48, .80), t * 2, .92 + .5 * z, ss(.4, .6, t))


f.clip('recharge', .8, fn=recharge, events=dict(spark=.50), follow=FO)
f.clip('hurt', .25, fn=lambda p, t, u: (body(p, -.03 * hit(u), 0, -.05 * hit(u), (-9 * hit(u), 0, 5 * hit(u)), (-14 * hit(u), 0, 6 * hit(u)), (-12 * hit(u), 0, 0)), face_(p, .3 + .7 * hit(u), .9 * hit(u)), arc_(p, None, 0), cables(p, rel(p, 'L', (-.22 - .08 * hit(u), -.33 + .14 * hit(u), .13)), rel(p, 'R', (.22 + .08 * hit(u), -.33 + .14 * hit(u), .13))), hair(p, -.25 * hit(u), 0, 1, 0)))


def spawn(p, t, u):                                                                                                               # screws himself out of the air into the floor, too far, pops back up
    y = key(t, (0, 1.7), (.40, 0, 'in'), (1., 0)); s = key(t, (0, -900), (.42, 0, 'out'), (1., 0)); g = bump(t, .38, .60); p.move('root', y=y); p.rot('root', 0, s); body(p, -.17 * g + .05 * bump(t, .56, .8), 0, 0, (0, 0, 0), (0, 0, 0), (-10 * g, 0, 0)); face_(p, .3 + .6 * bump(t, .5, .9), bump(t, .36, .56), (0, 0), .8 * bump(t, .55, .9)); c = 1 - ss(.36, .60, t); R = rot((0, s, 0)); O = p.where('root')           # noqa: F405
    H = {q: lerp(rel(p, q, R @ V3(x * .22, -.33, .13)), p.where('arm0' + q) + R @ V3(x * .60, .08, 0), c) for q, x in (('L', -1), ('R', 1))}; W0 = p.world(); ft = [R @ p.sk.pos('foot' + q) + O - p.sk.pos('foot' + q) + V3(0, 0, 0) for q in 'LR']
    cables(p, H['L'], H['R'], lerp(R @ V3(0, -.5, .85), R @ V3(-1, .1, 0), c), lerp(R @ V3(0, -.5, .85), R @ V3(1, .1, 0), c), feet=ft); [p.face('foot' + q, None, 0, s) for q in 'LR']; arc_(p, None, 0); hair(p, -.5 * c + .8 * bump(t, .52, .9), t * 2, .25 + .75 * ss(.48, .62, t))


f.clip('spawn', 1.0, fn=spawn, events=dict(land=.40, spark=.55), follow=FO)


def taunt(p, t, u):                                                                                                               # one prong to his own terminal: a fresh hairdo, very pleased with it
    a = key(t, (0, 0), (.30, 1, 'ease'), (.85, 1), (1.3, 0, 'ease')); z = bump(t, .32, 1.10); j = np.sin(TAU * 14 * t) * bump(t, .32, .62); body(p, .02 * z, .02 * a + .005 * j, 0, (0, 0, -5 * a), (-4 * a, -12 * a, -7 * a + 1.5 * j), (0, 0, -6 * a)); face_(p, .3 + .6 * z, .30 * bump(t, .62, 1.2), (6 * a, 0), .8 * bump(t, .30, .66))
    cap = p.where('cap', V3(0, 1.58, 0)); r = rel(p, 'R', (.22, -.33, .13)); m = V3(.62, 1.30, .20); g = cap + V3(.27, .05, .05); cables(p, lerp(rel(p, 'L', (-.22, -.33, .13)), rel(p, 'L', (-.14, -.17, .20)), a), r * (1 - a) ** 2 + m * 2 * a * (1 - a) + g * a * a, lerp(V3(-.1, -.5, .85), V3(1, -.3, .2), a), lerp(V3(.1, -.5, .85), V3(-1, -.05, -.15), a), feet=((0, 0, 0), (.05 * a, 0, .06 * a))); arc_(p, cap + V3(.07, .02, .03), key(t, (.28, 0), (.36, .7), (.60, .5), (.70, 0)), t); hair(p, 1.0 * ss(.34, .5, t) * (1 - ss(.95, 1.25, t)), t * 2, 1)


f.clip('taunt', 1.3, fn=taunt, events=dict(spark=.36), follow=FO)


def die(p, t, u):                                                                                                                 # right plug into left plug: 24 volts, all hair at once, then he tips over like a bottle and rolls
    t = t * 1.6 / 1.4; a = key(t, (0, 0), (.22, 1, 'ease'), (.62, 1), (.80, 0)); z = bump(t, .20, .66); j = np.sin(TAU * 18 * t) * z; g = key(t, (0, 0), (.62, 0), (.98, 1, 'in'), (1.08, .93, 'out'), (1.18, 1, 'in'), (1.6, 1)); r = 24 * np.sin(TAU * 1.1 * (t - 1.18)) * np.exp(-3 * max(t - 1.18, 0)) * (t > 1.18); fl = ss(.60, .98, t)
    p.rot('root', 0, 0, -90 * g); p.move('root', y=.30 * fl, x=-.10 * fl); p.rot('hips', 0, r); p.move('hips', .012 * j, .05 * z, 0); p.rot('head', -4 * z, 0, 3 * j); face_(p, .3 + .7 * max(z, .5 * fl), .85 * ss(1.0, 1.15, t), (0, 0), 1. * max(z, .4 * (t < 1.0) * fl)); A, T = p.world(); Rr, O = A[0], T[0]; w = lambda v: O + Rr @ V3(*v)               # noqa: E731
    q = {s: rel(p, s, (x * .22, -.33, .13)) for s, x in (('L', -1), ('R', 1))}; h = {s: w((x * .30, .52 + .05 * x, .24 + .14 * x)) for s, x in (('L', -1), ('R', 1))}
    H = {s: lerp(lerp(q[s], V3(x * .15, 1.02, .52 + .01 * j), a), h[s], fl) for s, x in (('L', -1), ('R', 1))}; ft = [w(p.sk.pos('foot' + s) + V3(0, 0, .05 * x * fl)) - p.sk.pos('foot' + s) for s, x in (('L', -1), ('R', 1))]
    cables(p, H['L'], H['R'], lerp(lerp(V3(0, -.5, .85), V3(1, 0, .05), a), Rr @ V3(.1, -1, .2), fl), lerp(lerp(V3(0, -.5, .85), V3(-1, 0, .05), a), Rr @ V3(-.1, -1, .3), fl), feet=ft); [p.face('foot' + s, Rr @ rot((30 * fl, 0, 0))) for s in 'LR']; arc_(p, (0, 1.02, .54), key(t, (.18, 0), (.26, .9), (.55, 1.8), (.62, 3.2, 'out'), (.70, 0)), t); hair(p, 1. * ss(.2, .35, t), t * 3, (1 + 1.1 * ss(.3, .6, t)) * (1 - ss(.60, .68, t)), 1)
    if t > .68: [p.move('h%d' % i, 0, -.08, 0) for i in range(6)]


f.clip('die', 1.4, fn=die, events=dict(spark=.21, burst=.54, land=.86), follow=FO)
f.hit('cap', 'sphere', .19, (0, .16, 0), 'weak'); f.hit('head', 'box', (.60, .40, .60), (0, .16, 0), 'soft'); f.hit('neck', 'sphere', .22, (0, .06, 0), 'soft'); f.hit('belly', 'box', (.64, .27, .60), (0, .05, 0)); f.hit('hips', 'box', (.36, .30, .60), (0, .04, -.10)); f.hit('root', 'box', (.56, .44, .46), (0, .22, .04)); f.hit('handL', 'sphere', .17, (0, .0, .08)); f.hit('handR', 'sphere', .17, (0, .0, .08))
f.point('mouth', 'head', (0, .945, .33), model=True); f.point('handL', 'handL', tuple(V3(*AE) * (-1, 1, 1)), model=True); f.point('handR', 'handR', AE, model=True); f.point('hand', 'arc', tuple(AC), model=True); f.point('cap', 'cap', (0, 1.64, 0), model=True)
if __name__ == '__main__': f.main()

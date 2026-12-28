"""WOBBLE: a cube of lime jelly that never leaves anything on the plate. In it: a fork, a cherry, a boot. A dab of cream for a hairdo. Proud of: the boot. Hit: the dent travels once round and comes out the other side."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))                                                    # noqa: E401,E702
from _f2b import *                                                                                                                # noqa: F401,F403

f = Foe('wobble', 'WOBBLE', 'Dessert. Yours or his.', floor=2, size=2.0, radius=.9, height=2.0, tex=2048, pen=.0085, accent='#ff5a2a', stats=dict(hp=350, speed=1.6), stride=1.2, aim='', outline=1.3, pitch=7)
f.bone('root', None, (0, 0, 0)); LAT = {}
for nm, y in (('A', .22), ('B', .86), ('C', 1.48)):
    for sd, x in (('L', -.55), ('M', 0.), ('R', .55)): LAT[nm + sd] = V3(x, y, 0); f.bone('b' + nm + sd, 'root', (x, y, 0))
LIPS, JAWS = ['lipL', 'lipM', 'lipR'], ['jawL', 'jawM', 'jawR']
for k, x in enumerate((-.34, 0, .34)): f.bone(LIPS[k], 'root', (x, .98, .70)); f.bone(JAWS[k], 'root', (x, .76, .70))
f.bone('cream', 'root', (0, 1.66, 0)); f.bone('cream1', 'cream', (0, 1.88, 0)); f.bone('fork', 'root', (.60, 1.60, -.06))
A0, A1, A2 = V3(-.74, .92, .0), V3(-1.02, .84, .14), V3(-1.30, .74, .30)
for s, S_ in ((-1, 'L'), (1, 'R')):
    for i, q in enumerate((A0, A1, A2)): f.bone('arm%d%s' % (i, S_), 'root', q * (-s, 1, 1))
SM = lambda x: .87 + .36 * x * x                                                                                                 # noqa: E731  the line of the mouth

# ---- the cube
S = Sculpt(res=.021, zone='jelly', bone='root'); S.add(box((0, .86, 0), (.80, .81, .74), .20)).add(ell((0, .13, 0), (.97, .15, .91)), .22).add(ell((0, 1.62, 0), (.60, .10, .56)), .10)
X = np.linspace(-.56, .56, 15); S.cut(extrude((0, 0, .70), [(x, SM(x) + .062 * (1 - (x / .565) ** 2) ** .5) for x in X] + [(x, SM(x) - .062 * (1 - (x / .565) ** 2) ** .5) for x in X[::-1]], .42, .012), .025, 'maw', 'root')
S.keep(plane((0, -1, 0), 0), .02); S.disp(lambda P: -.050 * ss(.35, 1.6, P[:, 1]) + .022 * (noise(P, 1.7, 2, 4) - .5) * 2)
ARMC = {s: Chain(['arm0' + s, 'arm1' + s, 'arm2' + s], tuple((A2 + (-.25, -.08, .10)) * (1 if s == 'L' else -1, 1, 1)), .9) for s in 'LR'}


def weights(V):
    x, y, z = V.T; W = {}; c = 1 - ss(.02, .22, np.abs(x)); h = {'A': ss(.80, .24, y), 'C': ss(.92, 1.46, y)}; h['B'] = 1 - h['A'] - h['C']; a = 0 * x
    d = (x / .78) ** 2 + (np.minimum(z - .55, 0) / .55) ** 2 + ((y - SM(x)) / .46) ** 2; g = np.clip(1 - d, 0, 1); g = g * g * (3 - 2 * g) * (z > -.1); g = np.minimum(g * 1.25, 1); up = ss(-.03, .03, y - SM(x)); r = (1 - a) * (1 - g)
    for k, v in h.items(): W['b' + k + 'L'] = r * v * (1 - c) * (x < 0); W['b' + k + 'M'] = r * v * c; W['b' + k + 'R'] = r * v * (1 - c) * (x >= 0)
    
    for k, v in (('L', (1 - c) * (x < 0)), ('M', c), ('R', (1 - c) * (x >= 0))): W['lip' + k] = g * up * v; W['jaw' + k] = g * (1 - up) * v
    return W


f.sculpt('cube', S, tris=5600, weights=weights, wobble=lambda V: .45 + .5 * ss(0, 1.4, V[:, 1]), maxedge=.17)
f.add('armL', pipe([A0 + (.10, .02, -.02), A0, (A0 + A1) / 2, A1, (A1 + A2) / 2, A2, A2 + (-.12, -.05, .05)], [.20, .215, .195, .185, .205, .235, .21], 11, 11), 'arm', ARMC['L'], line=.8, contact=0, wobble=.7); f.mirror('armL')


def drools(V):
    x = V[:, 0]; k = ss(-.05, .05, V[:, 1] - SM(x)); c = 1 - ss(.02, .22, np.abs(x)); s = 'L'; return {a + b: q * v for a, q in (('lip', k), ('jaw', 1 - k)) for b, v in (('L', (1 - c) * (x < 0)), ('M', c), ('R', (1 - c) * (x >= 0)))}


STR = [(-.33, .034), (-.10, .022), (.21, .030), (.40, .020)]
f.add('strands', merge(*[pipe([(x, SM(x) + .11, .60 + .05 * i % .1), (x + .01, SM(x) + .03, .61), (x, SM(x), .61), (x - .01, SM(x) - .03, .61), (x, SM(x) - .11, .60)], [r * 1.7, r * 1.0, r * .7, r * .9, r * 1.6], 6, 7, cap='flat') for i, (x, r) in enumerate(STR)]), 'drool', drools, wobble=.6, line=.6, contact=.3)
f.eye('eyeL', (-.36, 1.315, .635), .205, 'root', deg=(-3, -8, 0), iris='#8a3ad8', pupil=.40, irisr=.50, lid='#5fb52a', lidopen=16, lidtilt=10, both=False, glow=.15, dens=1.2, n=16, veins=0)
f.eye('eyeR', (.31, 1.235, .660), .150, 'root', deg=(-3, 8, 0), iris='#8a3ad8', pupil=.46, irisr=.56, lid='#5fb52a', lidopen=36, lidtilt=-6, both=False, glow=.15, dens=1.2, n=14, veins=0)
T_ = np.linspace(0, 1, 26); SP = np.stack([(.30 * (1 - T_) ** .8) * np.cos(T_ * TAU * 2.6) + .10 * T_ ** 3, 1.70 + .38 * T_ ** 1.15, (.28 * (1 - T_) ** .8) * np.sin(T_ * TAU * 2.6) - .02 * T_], 1)
S = Sculpt(res=.018, zone='cream', bone='cream'); S.add(ell((0, 1.67, 0), (.40, .10, .38))).add(tube(SP, list(.120 * (1 - T_) ** .75 + .012), 90), .018)
f.sculpt('cream', S, tris=900, weights=lambda V: (lambda k: dict(cream1=k, cream=1 - k))(ss(1.78, 1.98, V[:, 1])), wobble=.5)
f.add('handle', merge(pipe([(.585, 1.40, -.055), (.60, 1.62, -.06), (.625, 1.86, -.075), (.655, 2.02, -.09)], [.026, .026, .030, .044], 6, 6, flat=.55, cap='round'), pipe([(.655, 2.02, -.09), (.672, 2.13, -.10), (.675, 2.16, -.10)], [.050, .056, .040], 6, 3, flat=.4)), 'steel', 'fork', line=.8)

f.coat('jelly', '#86d62c', shade='#1f8f3e', hi='#f4ffc0', rim='#e2ff6a', shine=.55, glow=.16, dots=.75, solid=.25, scuff=0, grime=0, ao=.55, crease=.4, light=.7); f.coat('maw', '#2f8a3a', shade='#0c3a2e', hi='#7ad048', light=0, scuff=0, grime=0, crease=0); f.coat('arm', '#a2e23c', shade='#3a9f3a', hi='#f4ffc0', rim='#e2ff6a', shine=.5, glow=.16, dots=.8, solid=.2, scuff=0, grime=0, ao=.2); f.coat('drool', '#c9f25a', shade='#5fb52a', hi='#ffffff', shine=.8, glow=.25, scuff=0, grime=0, ao=.2)
f.coat('cream', '#fffaf0', shade='#c9a8d8', hi='#ffffff', dots=.8, scuff=0, grime=0, ao=.8); f.coat('steel', '#c6d6dc', shade='#5a6488', hi='#ffffff', shine=.6, scuff=0, grime=0)
for s in 'LR': f.coat('lid' + s, '#5fb52a', shade='#1a7a3a', hi='#e8ffa0', shine=.4, scuff=0, grime=0)
LIME, DEEP = '#7ccb2c', '#17552c'


def ins(cv, pts, color, k, line=1.6, smooth=True, tone=None):
    """Something inside the jelly: tinted the deeper it lies, outlined in dark green instead of ink."""
    P = cv.world(path(pts, True) if smooth else np.asarray(pts, float)); c = hexc(mix(color, LIME, k)); M = cv.mask(P, world=True); cv.put(cv.contour(P, line, .22, 1.), hexc(mix(DEEP, LIME, k * .55))); cv.put(M, c)
    if tone: cv.shape(pts, c, 0, tone=hexc(mix(tone, LIME, k)), smooth=smooth, depth=.6)


def boot(cv, k):
    d = hexc(mix(DEEP, LIME, k * .55)); ins(cv, [(-15, 42), (13, 45), (14, 10), (18, 2), (36, -4), (46, -14), (45, -25), (-17, -25), (-18, 0)], '#d8502a', k, 2.2, tone='#8a2a34'); ins(cv, [(-19, -24), (47, -24), (50, -32), (20, -36), (-8, -34), (-20, -36)], '#5a3a5a', k, 2., smooth=False); ins(cv, [(-19, 44), (16, 47), (17, 36), (-18, 33)], '#f0b05a', k, 1.8, smooth=False)
    for i in range(4): cv.brush([(6, 26 - 8 * i), (20 + 2 * i, 23 - 7 * i)], 1.6, d); cv.brush([(6, 22 - 8 * i), (19 + 2 * i, 27 - 7 * i)], 1.2, hexc(mix('#fff0c0', LIME, k)))
    cv.brush([(-10, 28), (-11, 0), (-6, -14)], 2.4, hexc(mix('#ff9a6a', LIME, k))); cv.put(cv.mask(ellipse((34, -14), 6, 4, -20)), d); cv.put(cv.mask(ellipse((33, -13), 4.5, 2.6, -20)), hexc(mix('#ffe0b0', LIME, k)))


def cherry(cv, k): cv.brush([(2, 16), (8, 34), (24, 50)], 2.6, hexc(mix(DEEP, LIME, k * .5)), taper=(0, .2)); ins(cv, ellipse((0, 0), 22, 20), '#ff1f3a', k, 2.4, tone='#a00a40'); cv.put(cv.mask(ellipse((-8, 8), 6, 4, 35)), '#ffffff'); cv.brush([(-4, 15), (2, 13), (7, 15)], 1.6, hexc(mix(DEEP, LIME, k * .5)))              # noqa: E302,E704


def tines(cv, k):                                                                                                               # hangs head down, 100 units long
    ins(cv, [(-2.6, 60), (2.6, 60), (2.4, -4), (9, -14), (10, -46), (7.6, -47), (6, -20), (3.6, -20), (3.0, -48), (.8, -48), (.6, -20), (-1.8, -20), (-2.6, -48), (-4.8, -48), (-4.8, -20), (-7, -20), (-8.2, -46), (-10.6, -45), (-9.4, -14), (-2.4, -4)], '#e8f2f4', k, 1.3, smooth=False); cv.brush([(-.8, 58), (-.8, -4)], .7, '#ffffff')


RNG = np.random.default_rng(5); BUB = np.c_[RNG.uniform(-.70, .70, 34), RNG.uniform(.12, 1.55, 34), RNG.uniform(-.6, .6, 34), RNG.uniform(.012, .040, 34)]
STUFF = [(boot, V3(-.40, .40, .12), .62, 24, (1, 1)), (cherry, V3(.40, .42, .05), .42, -10, (1, 1)), (tines, V3(.665, 1.02, .0), 1.05, 5, (1, 1))]


def face(n, w=1.62, h=1.66, near=.76):
    """All that swims inside, as this face shows it."""
    n = V3(*n); r = np.cross((0, 1, 0), -n); U = 100. / w

    def draw(cv):
        a, b = 48, 50 * h / w - 1; i, j = a * .74, b * .74                                                                       # the edges behind, seen through
        for q in ([(-i, -j), (i, -j)], [(i, -j), (i, j)], [(i, j), (-i, j)], [(-i, j), (-i, -j)]): cv.brush(q, 1.0, '#57a92a', taper=(.05, .05), smooth=False); cv.brush([(x + 1.6, y - 1.6) for x, y in q], .7, '#d4f56a', taper=(.1, .1), smooth=False)
        for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)): cv.brush([(sx * i, sy * j), (sx * a, sy * b)], .9, '#57a92a', taper=(.05, .4), smooth=False)
        L = sorted([(near - q @ n, k) for k, q in enumerate(x[1] for x in STUFF)], reverse=True)
        for d, k in L:
            fn, q, s, deg, _ = STUFF[k]; t = np.clip(.16 + .30 * d, 0, .72); sc = s * U / 100 * (1 - .10 * d); side = abs(n[0]) > .5; fl = r[0] < 0 if not side else n[0] < 0
            with cv.at((q @ r * U * (1 - .12 * d), (q[1] - h / 2 - .02) * U), sc, deg * (-1 if fl else 1), flip=fl): fn(cv, t)
        for x, y, z, s in BUB:
            q = V3(x, y, z); c = (q @ r * U * .95, (y - h / 2) * U); s = s * U * (1.15 - .35 * (near - q @ n)); cv.put(cv.mask(ellipse(c, s)), '#4da02c'); cv.put(cv.mask(ellipse((c[0], c[1] - s * .12), s * .74)), '#a6e63c'); cv.put(cv.mask(ellipse((c[0] - s * .3, c[1] + s * .32), s * .26)), '#ffffff')
        cv.brush([(-a * .3, -b + 7), (a * .35, -b + 5), (a * .86, -b + 13), (a * .93, -b * .3)], 2.2, '#f2ff9a', taper=(.4, .5))                         # light that went through and comes out below
    return draw


@f.under
def pattern(t):
    x, y, z = t.P.T; j = t.at('jelly'); n = np.abs(t.N); side = n[:, 0] > n[:, 2]; e = np.minimum(np.minimum(np.where(side, .76 - np.abs(z), .82 - np.abs(x)), y), 1.68 - y); arm = np.abs(x) > 9
    t.rgb += (mix('#d2f450', '#86d62c', .0) - t.rgb) * (j * ss(.16, .0, e) * .85)[:, None]; t.rgb += (rgb('#5fbb2c') - t.rgb) * (j * ss(.22, .55, e) * .8 * ~arm)[:, None]; t.dots(j, np.clip((.55 - y) * 1.3, 0, .8) * ~arm, '#c6f046')
    for nn, at in (((0, 0, 1), (0, .83, .70)), ((0, 0, -1), (0, .83, -.70)), ((1, 0, 0), (.77, .83, 0)), ((-1, 0, 0), (-.77, .83, 0))): t.decal(at, nn, (1.62 if nn[2] else 1.50, 1.66), face(nn, 1.62 if nn[2] else 1.50), on='jelly', depth=.17, ppm=9)


@f.over
def drawings(t):
    W = '#fbffe6'
    for nn, at, w in (((0, 0, 1), (0, .86, .74), 1.62), ((0, 0, -1), (0, .86, -.74), 1.62), ((1, 0, 0), (.80, .86, 0), 1.46), ((-1, 0, 0), (-.80, .86, 0), 1.46)):
        def lights(cv): cv.put(cv.mask(path([(-44, 40), (-37, 42), (-36.5, 16), (-39.5, 8), (-44, 11)], True)), W); cv.put(cv.mask(ellipse((-41.5, 1), 2.2, 3.6)), W); cv.brush([(-27, 45), (0, 46.5), (24, 45)], 1.7, W, taper=(.2, .7)); cv.brush([(45, 24), (46, -6), (44, -30)], 1.2, W, taper=(.5, .5)); cv.put(cv.mask(ellipse((36, 41), 4, 2.4, -20)), W)                                      # noqa: E306,E704
        t.decal(at, nn, (w, w), lights, on='jelly', depth=.20, ppm=9)
    for s in (-1, 1): t.stroke([(s * 1.06, 1.02, .17), (s * 1.20, .98, .24), (s * 1.34, .93, .33)], .020, W, on='arm', depth=6)
    m = t.at('cream')
    for i, (c, k) in enumerate((('#ff4a6a', 11), ('#ffb01e', 9), ('#3ab0ff', 9))): t.spots(k, .016, c, on='cream', seed=i + 2, squash=.4)
    _ = m


# ---- moves: the body is a space that bends; everything in it follows
def jelly(q=1., lean=(0, 0), twist=0., sway=(0, 0), ph=0., belly=0., off=(0, 0, 0), low=1.):
    """q height, lean = how far the top goes (x, z), twist of the top, sway = size of a wave that climbs up (x, z)."""
    def fn(h):
        x, y, z = h; k = np.clip(y / 1.65, 0, 1.4); w = min(q ** -.5, 1.42) * (1 + belly * np.sin(np.pi * min(k, 1))) * (1 + (low - 1) * (1 - min(k, 1))); a = np.radians(twist) * k; c, s = np.cos(a), np.sin(a); X, Z = x * w, z * w
        return V3(X * c + Z * s + lean[0] * k ** 1.4 + sway[0] * k * np.sin(TAU * ph - 1.9 * k), y * q, -X * s + Z * c + lean[1] * k ** 1.4 + sway[1] * k * np.cos(TAU * ph - 1.9 * k)) + off
    return fn


def bend(p, fn, names=None):
    for b in names or ['b' + k for k in LAT] + LIPS + JAWS + ['eyeL', 'lidL', 'eyeR', 'lidR', 'cream', 'fork']:
        if b.startswith('lid'): e = 'eye' + b[3]; p.c[p.sk.i(b), 3:6] = p.c[p.sk.i(e), 3:6]; p.turn(b, p.D[p.sk.i(e)]); continue
        h = f.sk.pos(b); J = np.stack([(fn(h + d) - fn(h - d)) / .1 for d in np.eye(3) * .05], 1); U, s, Vt = np.linalg.svd(J); R = U @ Vt; M = Vt.T @ np.diag(s) @ Vt; o = fn(h) - h; p.move(b, *o); p.turn(b, R)
        if not b.startswith('eye'): p.size(b, *np.diag(M))
    p.fn = fn; return p


def look_(p, x=0., y=0., la=0., lb=None):
    for n, l in (('L', la), ('R', la if lb is None else lb)): i, j = p.sk.i('eye' + n), p.sk.i('lid' + n); p.D[j] = p.D[i] @ rot((l, 0, 0)); p.D[i] = p.D[i] @ rot((x, y, 0)); p._w = None
    return p


def mouth(p, o, z=0., wide=0.):
    for i, b in enumerate(LIPS): e = i != 1; p.move(b, x=(i - 1) * .34 * wide, y=(.36 - .05 * e) * o, z=z - .02 * o)
    for i, b in enumerate(JAWS): e = i != 1; p.move(b, x=(i - 1) * .34 * wide, y=-(.33 - .05 * e) * o, z=z + (.10 - .03 * e) * o)
    return p


def arm(p, n, P1, P2, s0=1., s1=1., s2=1.):
    """n = L or R; P1 elbow, P2 hand in the world, for the left one (the right one is mirrored)."""
    m = V3(1 if n == 'L' else -1, 1, 1); P0 = p.fn(A0 * m); Q = [P0, V3(*P1) * m, V3(*P2) * m]; H = [A0 * m, A1 * m, A2 * m]
    for i, s in enumerate((s0, s1, s2)): a = H[min(i + 1, 2)] - H[min(i, 1)]; b = Q[min(i + 1, 2)] - Q[min(i, 1)]; put(p, 'arm%d%s' % (i, n), Q[i], turnto(a / np.linalg.norm(a), (0, 0, 1), b / max(np.linalg.norm(b), 1e-6), (0, 0, 1))); p.size('arm%d%s' % (i, n), s)
    return p


def nubs(p, u=0., amp=.02, k=1.):
    for n, ph in (('L', 0.), ('R', .5)): m = V3(1 if n == 'L' else -1, 1, 1); b = p.fn(A0 * m) * m; w = amp * wave(u, 1, ph); arm(p, n, b + (-.10 * k, -.07 + w, .05), b + (-.17 * k, -.15 + 2 * w, .10), 1., .78, .66)
    return p


CR = [('cream1', 3.2, .18, 1.2), ('fork', 3.4, .2, .8)]


def idle(p, t, u): bend(p, jelly(1 + .035 * wave(u), sway=(.05, .035), ph=u, belly=.02 * wave(u, 1, .3))); nubs(p, u, .03); b = bump(u, .62, .69); look_(p, 8 * wave(u, 1, .3), 20 * wave(u, 1, .1), 78 * b, 60 * bump(u, .64, .71)); mouth(p, .10 + .08 * wave(u, 1, .2)); p.rot('cream1', 0, 0, 8 * wave(u, 1, .3))


f.clip('idle', 2.2, loop=True, fn=idle, follow=CR)


def hop(p, t, u):
    sq = -.24 * bump(u, .02, .32) + .20 * bump(u, .27, .60) - .30 * bump(u, .68, .88) + .09 * bump(u, .86, 1.02); ln = key(u, (0, 0), (.20, -.16), (.42, .22), (.66, -.06), (.82, .24), (1, 0)); p.move('root', y=.30 * bump(u, .28, .71), z=hopz(u, 1.2, .71, .28)); bend(p, jelly(1 + sq, lean=(0, ln), sway=(.05 * wave(u, 1), .0), ph=u, low=1 + .10 * bump(u, .68, .92))); nubs(p, u, .05, 1 + 1.2 * bump(u, .26, .8)); mouth(p, .08 + .34 * bump(u, .3, .75)); look_(p, -14 * bump(u, .26, .6) + 16 * bump(u, .66, .95), 0, -10 * bump(u, .3, .7) + 44 * bump(u, .68, .86))


f.clip('move', 1.0, loop=True, fn=hop, events=[(.28, 'step'), (.71, 'land')], follow=CR)


def spawn(p, t, u): q = key(t, (0, .05), (.34, 1.34, 'out'), (.52, .80), (.70, 1.10), (.88, .96), (1.1, 1)); w = key(t, (0, .10), (.16, 1.25, 'out'), (.34, 1)); bend(p, jelly(q, twist=key(t, (0, 60), (.6, -8), (1.1, 0)), low=w)); [p.size('b' + k, w, 1, w) for k in LAT] if w < 1 else 0; nubs(p, u, .06 * (1 - u), 1 + bump(t, .2, .7)); mouth(p, .08 + .5 * bump(t, .22, .66)); look_(p, 0, 0, 90 * key(t, (0, 1), (.3, 1), (.42, 0))); p.size('eyeL', min(1, w)); p.size('eyeR', min(1, w)); p.size('cream', min(1, q))        # noqa: E302,E704


f.clip('spawn', 1.1, fn=spawn, events=[(.02, 'open'), (.5, 'land')], follow=CR)


def hurt(p, t, u): k = hit(u); s = np.sin(u * TAU * 1.5) * (1 - u); bend(p, jelly(1 - .10 * k, lean=(.08 * s, -.20 * k), belly=.10 * k, sway=(.06 * k, 0), ph=2 * u)); nubs(p, 0, 0, 1 + .8 * k); mouth(p, .10 + .34 * k); look_(p, -10 * k, 0, 70 * k, 30 * k)       # noqa: E302,E704


f.clip('hurt', .3, fn=hurt)


def stun(p, t, u): bend(p, jelly(.92 + .05 * wave(u, 2), sway=(.20, .17), ph=u, twist=10 * wave(u))); nubs(p, u, .08, 1.3); mouth(p, .22 + .08 * wave(u, 2)); look_(p, 0, 0, 24, -10); [p.turn('eye' + n, p.D[p.sk.i('eye' + n)] @ rot((26 * wave(u, 2, h), 26 * wave(u, 2, h + .25), 0))) for n, h in (('L', 0.), ('R', .5))]           # noqa: E302,E704


f.clip('stun', 1.6, loop=True, fn=stun, follow=CR)


def taunt(p, t, u):                                                                                                              # a burp that goes through the whole house, then a pat on the belly
    k = key(t, (0, 0), (.30, 1, 'ease'), (.38, 1), (.46, 0, 'in')); o = key(t, (.38, 0), (.46, 1, 'back'), (.86, 1), (1.0, 0)); r = np.sin(t * TAU * 8) * bump(t, .40, .98); pt = bump(t, 1.0, 1.14) + bump(t, 1.18, 1.32); bend(p, jelly(1 + .08 * k - .10 * o + .02 * r, lean=(0, -.14 * k + .14 * o), belly=.16 * k + .03 * r, sway=(.03 * r, 0), ph=3 * u)); mouth(p, .06 * (1 - k) + .62 * o + .06 * r, wide=-.12 * o); look_(p, -10 * k, 0, 50 * k + 60 * o * .5, 50 * k + 10 * o); h = key(t, (.90, 0), (1.02, 1), (1.32, 1), (1.45, 0)); b = p.fn(A0) + 0; nubs(p, 0, 0, 1 + .6 * k)
    if h > .01: arm(p, 'L', lerp(b + (-.10, -.07, .05), (-.98, .72, .62), h), lerp(b + (-.17, -.15, .10), (-.42, .42 - .02 * pt, 1.00 - .12 * pt), h), 1., .78 + .1 * h, .66 + .2 * h)


f.clip('taunt', 1.45, fn=taunt, events=[(.42, 'burp')], follow=CR)


# slapjelly: two paws grow out of him, go up, come down
def paws(p, P1, P2, s=1., base=None):
    for n in 'LR': arm(p, n, P1, P2, 1., s, s * 1.15)


def rest1(p, n='L'): b = p.fn(A0); return b + (-.10, -.07, .05), b + (-.17, -.15, .10)


def tell_slap(p, t, u): k = key(t, (0, 0), (.15, -.18), (.50, 1, 'back'), (.80, 1)); s = tremble(t, .48, .56, .80); bend(p, jelly(1 + .10 * k, lean=(.02 * s, -.24 * k), belly=.03 * k)); a, b = rest1(p); paws(p, lerp(a, (-1.18, 1.72, -.05), k), lerp(b, (-1.00 + .02 * s, 2.36, .02), k), lerp(.78, 1.12, k)); mouth(p, .08 + .22 * k); look_(p, 6 * k, 0, 18 * k, 4 * k)                    # noqa: E302,E704


def do_slap(p, t, u):
    k = key(t, (0, 1), (.13, 0, 'in')); c = key(t, (.03, 0), (.13, 1, 'in'), (.42, 1), (.90, 0)); o = max(1 - k - c, 0); r = np.sin((t - .13) * TAU * 6) * ramp(t, .12, .15) * np.exp(-max(t - .13, 0) * 6); bend(p, jelly(1 + .10 * k - .20 * c - .10 * r, lean=(0, -.24 * k + .52 * c), belly=.03 * k + .10 * c, off=(0, 0, .12 * c))); a, b = rest1(p); mid = V3(-1.10, 1.70, 1.10) * 4 * k * c
    paws(p, V3(-1.18, 1.72, -.05) * k + V3(-.92, .62, 1.16) * c + a * o + mid * .4, V3(-1.00, 2.36, .02) * k + V3(-.44, .24, 1.72) * c + b * o + mid * .4, 1.12 * k + 1.20 * c + .78 * o); mouth(p, .30 * k + .42 * c + .08 * o); look_(p, 6 * k + 12 * c, 0, 18 * k - 10 * c, 4 * k - 10 * c)
    for n in 'LR': p.size('arm2' + n, 1 + .22 * c, 1 - .34 * c, 1 + .22 * c)


f.clip('tell_slapjelly', .8, fn=tell_slap, follow=CR); f.clip('do_slapjelly', .95, fn=do_slap, events=[(.13, 'strike')], follow=CR)


# gulp: he is mostly mouth
def tell_gulp(p, t, u): k = key(t, (0, 0), (.15, -.15), (.50, 1, 'back'), (.80, 1)); s = tremble(t, .48, .56, .80); bend(p, jelly(1 + .13 * k, lean=(.02 * s, -.34 * k), belly=.05 * k)); nubs(p, 0, 0, 1 + 1.4 * k); mouth(p, .08 + 1.10 * max(k, 0) + .03 * s, .04 * k, .16 * max(k, 0)); look_(p, -16 * k, 0, -8 * k, -14 * k)                                                       # noqa: E302,E704


def do_gulp(p, t, u):
    k = key(t, (0, 1), (.13, 0, 'in')); c = key(t, (.03, 0), (.13, 1, 'in'), (.24, 1), (.62, 0)); o = key(t, (0, 1.10), (.09, 1.25), (.17, .0, 'in'), (.9, 0)); sw = bump(t, .30, .56); bend(p, jelly(1 + .13 * k - .10 * c + .14 * sw - .07 * bump(t, .54, .74), lean=(0, -.34 * k + .62 * c), belly=.05 * k + .22 * bump(t, .22, .50), off=(0, 0, .26 * c))); nubs(p, 0, 0, 1 + 1.4 * max(k, c)); mouth(p, .08 * (1 - max(k, c)) + o, .04 * k + .10 * c, .16 * k); look_(p, -16 * k + 8 * c, 0, -8 * k + 80 * bump(t, .14, .50), -14 * k + 80 * bump(t, .14, .50))


f.clip('tell_gulp', .8, fn=tell_gulp, follow=CR); f.clip('do_gulp', .9, fn=do_gulp, events=[(.14, 'strike'), (.40, 'gulp')], follow=CR)


def part(p, a, q=1., flat=0.):
    """The cube comes apart in the middle: a = 0..1, flat = the halves sink into puddles."""
    n = max(1 - 1.15 * a, .02); d = .46 * a
    for k in LAT:
        if k[1] == 'M': p.move('b' + k, y=(.5 - LAT[k][1]) * (1 - n) * .8 * (1 - flat)); p.size('b' + k, 1, n * (1 - .9 * flat), n)
        else: p.move('b' + k, x=d * (-1 if k[1] == 'L' else 1))
    for b in ('lipM', 'jawM'): p.move(b, y=(.5 - f.sk.pos(b)[1]) * (1 - n) * .8 * (1 - flat), z=-.62 * (1 - n)); p.size(b, 1, n * (1 - .9 * flat), n)
    for b in ('lipL', 'jawL', 'lipR', 'jawR'): p.move(b, x=d * (-1 if b[-1] == 'L' else 1))
    for b, s in (('eyeL', -1), ('lidL', -1), ('eyeR', 1), ('lidR', 1), ('cream', 1), ('fork', 1)): p.move(b, x=d * s * (1. if b != 'cream' else .9))
    for b in ('arm0L', 'arm1L', 'arm2L'): p.move(b, x=-d); p.move(b[:-1] + 'R', x=d)


def split(p, t, u): a = key(t, (0, 0), (.16, -.10), (.62, 1, 'ease'), (.95, 1)); s = np.sin(t * TAU * 5) * bump(t, .1, 1.0); bend(p, jelly(1 + .10 * bump(t, .05, .6) - .14 * bump(t, .56, .84), sway=(0, .05 * s), ph=0)); nubs(p, 0, 0, 1); mouth(p, .10); look_(p, 0, 20 * a, -10 * a); part(p, max(a, 0))                                                 # noqa: E302,E704


def die(p, t, u):
    a = key(t, (0, 0), (.08, -.08), (.42, 1, 'ease')); m = key(t, (.36, 0), (.84, 1, 'in'), (1.1, 1)); e = key(t, (.84, 1), (1.15, .30)); q = 1 + .16 * bump(t, .05, .4) - .90 * m; bend(p, jelly(q, belly=.0, low=1 + .25 * m)); nubs(p, 0, 0, 1 + m); mouth(p, .10); look_(p, 0, 20 * a, -10 * a + 100 * m); part(p, max(a, 0), q, m)
    for b in ['b' + k for k in LAT]: p.size(b, e, 1, e)
    for b, x, z in (('cream', .62, .1), ('fork', 1.0, .3)): i = p.sk.i(b); y = max(.10 if b == 'cream' else .04, p.c[i, 4] + p.sk.head[i][1]); put(p, b, V3(lerp(p.where(b)[0], x, m), y, lerp(p.where(b)[2], z, m)), (0, 40 * m, (-14 if b == 'cream' else -84) * m)); p.c[i, 6:] = 1 - .25 * m; p._w = None
    for n, s in (('L', -1), ('R', 1)):
        i = p.sk.i('eye' + n); y = max(.14, p.c[i, 4] + p.sk.head[i][1]); w = V3(p.where('eye' + n)[0], y, .62 + .22 * m); put(p, 'eye' + n, w); put(p, 'lid' + n, w); p.size('eye' + n, 1 - .2 * m); p.size('lid' + n, 1 - .2 * m)
        for j in range(3): p.size('arm%d%s' % (j, n), 1 - .8 * m); p.move('arm%d%s' % (j, n), x=-s * .5 * m)


f.clip('split', 1.0, fn=split, events=[(.45, 'split')], follow=CR); f.clip('die', 1.2, fn=die, events=dict(split=.36, land=.84))
f.hit('bBM', 'box', (1.72, 1.66, 1.56), (0, -.02, 0)); f.hit('arm2L', 'sphere', .26, (0, 0, 0)); f.hit('arm2R', 'sphere', .26, (0, 0, 0)); f.hit('cream', 'sphere', .30, (0, .16, 0))
f.point('mouth', 'jawM', (0, .87, .80), model=True); f.point('belly', 'bBM', (0, .75, 0), model=True)

if __name__ == '__main__': f.main()

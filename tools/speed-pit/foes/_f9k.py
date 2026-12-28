"""The body of KING CONGA (lane F9): shapes and paint. The moves are in kingconga.py. Not a foe.
A gorilla sewn together from old carpets, 48 m with his hat. The hat is a conga drum, his ears are two cymbals, on his back hang a pair of bongos and a rolled-up rug, he wears house slippers, a string of party flags and a bow tie. Nobody ever came to his party."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))                                                    # noqa: E401,E702
from _f9 import *                                                                                                                 # noqa: F401,F403
from scipy.spatial import cKDTree

SH, EL, WR = V3(-10.5, 28, 0), V3(-15.5, 19, -1), V3(-15, 10, 1.5); HJ, KN, AN = V3(-4.8, 13.5, 0), V3(-6.5, 7.5, 2.5), V3(-6.2, 2.2, 0); BY = 26.5; BOW = V3(0, BY, .4); HATB = V3(0, 38.2, 2.2)
TH = [V3(-14.7, 8.4, 4.0), V3(-14.4, 6.4, 6.0), V3(-14.2, 4.5, 7.3)]; IX = [V3(-15, 4.9, 4.1), V3(-15, 2.4, 4.4), V3(-14.9, -.1, 4.4)]; MD = [V3(-15, 4.7, 1.8), V3(-15, 2.0, 1.8), V3(-14.9, -.8, 1.8)]; RN = [V3(-15, 4.9, -.5), V3(-15, 2.6, -.7), V3(-14.9, .4, -.8)]


def build(f):
    f.bone('root', None, (0, 0, 0)); f.bone('hips', 'root', (0, 13.5, 0)); f.bone('body', 'hips', (0, 19.5, 0)); f.bone('head', 'body', (0, 30, 1.2)); f.bone('jaw', 'head', (0, 32.6, 3.0)); f.bone('hat', 'head', tuple(HATB)); f.bone('bow', 'body', tuple(BOW))
    for s, q in ((-1, 'L'), (1, 'R')):
        m = V3(-s, 1, 1); f.bone('bow' + q, 'bow', (s * .9, BY, 7.9)); f.bone('mou' + q, 'head', (s * 4.5, 32.4, 7.6)); f.bone('ear' + q, 'head', (s * 5.3, 36.2, 1.9)); f.bone('brow' + q, 'head', (s * 2.5, 38.3, 8.3))
        f.bone('arm' + q, 'body', SH * m); f.bone('fore' + q, 'arm' + q, EL * m); f.bone('hand' + q, 'fore' + q, WR * m); f.bone('leg' + q, 'hips', HJ * m); f.bone('shin' + q, 'leg' + q, KN * m); f.bone('foot' + q, 'shin' + q, AN * m)
        for a, b, C in (('tha', 'thb', TH), ('ixa', 'ixb', IX), ('mda', 'mdb', MD)): f.bone(a + q, 'hand' + q, C[0] * m); f.bone(b + q, a + q, C[1] * m)
    trunk(f); limbs(f); head(f); things(f); rings(f); paint(f)
    for n in ('eyeL', 'lidL', 'lowL', 'teethU', 'teethD'): f.get(n).mesh.lines = []                                                # lines of no width would still print as dots
    for p in f.parts: assert p.mesh is None or np.isfinite(p.mesh.V).all(), 'a ray missed: ' + p.name


def WT(V): k = ss(15.0, 22.5, V[:, 1]); return dict(hips=1 - k, body=k)


def trunk(f):
    S = Sculpt(res=.36, zone='rug', bone='body'); S.add(ell((0, 16.6, .9), (8.9, 8.1, 8.1))).add(ell((0, 25.0, -.9), (10.3, 7.6, 7.2)), 2.0).add(ell((0, 30.2, .4), (6.4, 3.4, 5.6)), 1.6); S.pair(ell((-4.3, 12.0, -2.4), (4.8, 4.6, 4.9)), 1.2); f.S = S
    f.sculpt('trunk', S, tris=2150, weights=WT, maxedge=3.6, contact=.4, dens=1.)
    # a string of party flags from the left shoulder to the right hip
    q = []
    front = lambda x, y: S.ray((x, y, 16.), (-x * .45, 0, -16.))                                                                  # noqa: E731   a ray that aims at the middle and so never misses him
    for x, y in zip(np.linspace(-7.4, 9.6, 12), 30.3 - 13.6 * np.linspace(0, 1, 12) ** .85 - 1.2 * np.sin(np.linspace(0, np.pi, 12))): a, n = front(x, y); q.append(np.asarray(a) + np.asarray(n) * .22)
    f.line_ = np.array(q); f.add('string', pipe(q, .15, 5, 22, cap='flat'), 'plum', WT, line=.8, contact=.3); Q = spline(q, 41); fl = []
    for k, i in enumerate(range(7, 39, 4)):
        c, d = Q[i], Q[i + 1] - Q[i - 1]; d = d / np.linalg.norm(d); n = np.asarray(front(c[0] * 1.25, c[1] - 1.1)[1]); dn = np.cross(d, n); dn = dn if dn[1] < 0 else -dn; fl.append(solid(Mesh(np.array([c - d * .85 + n * .10, c + d * .85 + n * .10, c + dn * 2.2 + n * .45, c - d * .85 + n * .32, c + d * .85 + n * .32, c + dn * 2.2 + n * .67]), np.array([[0, 2, 1], [3, 4, 5], [0, 1, 4], [0, 4, 3], [1, 2, 5], [1, 5, 4], [2, 0, 3], [2, 3, 5]]), np.zeros((6, 2)))).zoned('flag%d' % (k % 4)))
    f.add('flags', merge(*fl), 'flag0', WT, line=.8, contact=.2)


def tassels(rows, r=.34, L=2.0, zone='fringe'): return [horn(a, V3(*a) + V3(*d) / np.linalg.norm(d) * L, r, n=4, rows=3, flat=.6, power=.45) for a, d in rows]


def limbs(f):
    A = Sculpt(res=.32, zone='rug', bone='armL'); A.add(cone(SH, EL, 4.2, 3.35)).add(cone(EL, WR + (0, .5, 0), 3.35, 2.45), .8); f.sculpt('armL', A, tris=780, weights=Chain(['armL', 'foreL', 'handL'], tuple(WR - (0, 5, 0)), .55), maxedge=3.4, contact=.5, dens=.95)
    f.add('fringeL', same(tassels([((-18.25 + .16 * (17.6 - y) * .6, y, -.6 + .26 * (17.6 - y) * .5), (-.75, -1, -.1)) for y in np.linspace(17.8, 11.6, 6)], .42, 2.3)), 'fringe', 'foreL', line=.8, contact=.3)
    H = Sculpt(res=.17, zone='rug', bone='handL'); H.add(cone(WR + (0, .4, 0), WR + (0, -1.2, .2), 2.3, 1.9)).add(box((-15, 6.9, 1.9), (1.15, 2.4, 2.75), 1.1), .7).add(ell((-14.05, 6.9, 1.8), (.75, 2.1, 2.5)), .25, 'felt').add(ell((-14.2, 7.9, 3.9), (1.15, 1.4, 1.3)), .5, 'felt')
    for C, a, b, r in ((TH, 'tha', 'thb', 1.16), (IX, 'ixa', 'ixb', 1.08), (MD, 'mda', 'mdb', 1.12), (RN, 'mda', 'mdb', 1.0)):
        m = lambda k: C[1] + (C[2] - C[1]) * k                                                                                    # noqa: E731,B023
        H.add(cone(C[0], C[1], r * 1.02, r * .96), .35, 'felt', a + 'L').add(cone(C[1], C[2], r * .96, r * .92), .10, 'felt', b + 'L').add(cone(m(.34), m(.92), r * 1.06, r * 1.03), .04, 'hot', b + 'L')
    f.sculpt('handL', H, tris=1650, weights=Soft(.75), contact=.5, dens=1.45); f.add('bandL', ring(tuple(WR + (0, .1, .05)), 2.35, .52, 16, 6, sq=1.7), 'teal', 'handL', line=1., contact=.5)
    L = Sculpt(res=.32, zone='rug', bone='legL'); L.add(cone(HJ + (0, .3, 0), KN, 4.2, 3.3)).add(cone(KN, AN + (0, .8, 0), 3.2, 2.3), .7); f.sculpt('legL', L, tris=600, weights=Chain(['legL', 'shinL', 'footL'], tuple(AN - (0, 3, 0)), .55), maxedge=3.4, contact=.5, dens=.9)
    P = Sculpt(res=.20, zone='slip', bone='footL'); P.add(ell((-6.25, 1.9, -.7), (2.2, 2.1, 2.3)), 0, 'rug').add(ell((-6.35, 1.75, 3.3), (2.75, 2.15, 3.5)), .15).keep(plane((0, -1, 0), -.45)); a = np.arange(28) / 28 * TAU; P.add(extrude((-6.3, .42, 1.55), np.c_[np.sign(np.sin(a)) * np.abs(np.sin(a)) ** .82 * (2.55 + .55 * np.cos(a)), 5.15 * np.sign(np.cos(a)) * np.abs(np.cos(a)) ** .9], .44, .25, (90, 0, 0)), .05, 'sole').add(ball((-6.35, 4.1, 4.3), 1.15), .05, 'pom').add(torus((-6.3, 2.5, 1.0), 2.15, .42, (62, 0, 0)), .12, 'pom'); f.sculpt('footL', P, tris=640, weights='footL', contact=.5, dens=1.1)
    f.mirror('armL', 'fringeL', 'handL', 'bandL', 'legL', 'footL')


MOUTH = lambda x: 31.0 + .075 * x * x                                                                                            # noqa: E731   the line of his mouth


def head(f):
    x = np.linspace(-6, 6, 13); S = Sculpt(res=.22, zone='rug', bone='head'); S.add(ell((0, 34.8, 2.6), (5.7, 5.3, 5.2))).add(ell((0, 38.0, 1.9), (4.4, 3.0, 4.1)), 1.2).add(cone((0, 29.5, .8), (0, 32.0, 1.4), 5.2, 4.8), 1.4)
    S.pair(ell((-2.35, 36.1, 6.2), (2.95, 2.75, 2.2)), .5, 'felt').add(ell((0, 33.0, 6.9), (4.9, 3.1, 3.9)), .7, 'felt').pair(ell((-3.6, 33.2, 6.9), (2.1, 1.7, 2.3)), .8, 'felt'); S.add(ell((0, 36.3, 6.5), (1.7, 2.2, 1.95)), .4, 'felt').pair(ell((-2.5, 38.65, 6.6), (2.7, .75, 1.5), (0, 0, 6)), .5)
    S.cut(extrude((0, 0, 9.), [(a, MOUTH(a) + .10) for a in x] + [(6.2, 26), (-6.2, 26)], 5.6, .1), .10, 'maw'); S.cut(ell((0, 31.6, 7.0), (3.6, 1.5, 3.0)), .15, 'maw')
    S.pair(ell((-1.05, 34.75, 10.35), (1.25, .95, .85), (0, 0, 24)), .35, 'nose').add(ell((0, 34.1, 10.4), (.9, .8, .7)), .4, 'nose'); S.cut(ell((-1.05, 34.35, 11.2), (.46, .34, .6), (0, 0, 20)), .08, 'maw'); S.cut(ell((1.05, 34.35, 11.2), (.46, .34, .6), (0, 0, -20)), .08, 'maw'); f.H = S; corner = lambda V, b: (lambda k, s_: {b: 1 - k, 'mouL': k * (s_ < 0), 'mouR': k * (s_ >= 0)})(.85 * np.exp(-(((np.abs(V[:, 0]) - 4.3) / 1.7) ** 2 + ((V[:, 1] - 32.3) / 1.7) ** 2 + ((V[:, 2] - 8.0) / 3.2) ** 2)), V[:, 0])                         # noqa: E731
    lipw = lambda V, b: (lambda k, s_: {b: 1 - k, 'mouL': k * (s_ < 0), 'mouR': k * (s_ >= 0)})(.92 * ss(2.2, 4.5, np.abs(V[:, 0])), V[:, 0]); f.sculpt('head', S, tris=2500, weights=lambda V: corner(V, 'head'), contact=.5, dens=1.35)
    J = Sculpt(res=.22, zone='felt', bone='jaw'); J.add(ell((0, 31.0, 6.3), (4.6, 2.6, 3.9))).add(ell((0, 30.2, 3.6), (4.4, 2.2, 3.4)), .8, 'rug'); J.cut(extrude((0, 0, 7.), [(a, MOUTH(a) - .10) for a in x] + [(6.2, 38), (-6.2, 38)], 9., .1), .10, 'maw'); J.cut(ell((0, 31.5, 6.6), (3.5, 1.3, 2.9)), .15, 'maw'); f.J = J; f.sculpt('jaw', J, tris=820, weights=lambda V: corner(V, 'jaw'), contact=.5, dens=1.25)
    lip = lambda S_, d: [np.asarray(S_.ray((np.sin(a) * 9.5, MOUTH(np.sin(a) * 4.6) + d, 6.3 + np.cos(a) * 9.5), (-np.sin(a), 0, -np.cos(a)))[0]) for a in np.radians(np.linspace(-72, 72, 11))]                                       # noqa: E731
    f.add('lipU', pipe(lip(S, .42), [.10, .30, .36, .38, .40, .36, .40, .38, .36, .30, .10], 6, 17, flat=.8), 'lip', lambda V: lipw(V, 'head'), line=.9, contact=.5); f.add('lipD', pipe(lip(J, -.46), [.10, .32, .40, .46, .50, .50, .50, .46, .40, .32, .10], 6, 17, flat=.8), 'lip', lambda V: lipw(V, 'jaw'), line=.9, contact=.5)
    tooth = lambda a, w, h, up, z=3.25: rounded((w, h, .62), .20, at=(np.sin(np.radians(a)) * 3.9, MOUTH(np.sin(np.radians(a)) * 3.9) + (-h * .30 if up else h * .30), 6.6 + np.cos(np.radians(a)) * z), deg=(0, a * .8, 0))                # noqa: E731
    f.add('teethU', merge(*[tooth(a, w, h, True) for a, w, h in ((-52, 1.15, 1.2), (-33, 1.25, 1.35), (-13, 1.35, 1.65), (13, 1.35, 1.65), (33, 1.25, 1.35), (52, 1.15, 1.2))]), 'tooth', 'head', line=.7, contact=0); f.add('teethD', merge(*[tooth(a, w, h, False) for a, w, h in ((-44, 1.1, 1.1), (-24, 1.15, 1.5), (4, 1.2, 1.1), (26, 1.15, 1.2), (46, 1.1, 1.1))]), 'tooth', 'jaw', line=.7, contact=0)
    f.add('tongue', pipe([(0, 30.6, 4.4), (0, 30.9, 6.4), (0, 30.85, 8.3), (0, 30.5, 9.0)], [.8, .85, .75, .45], 9, 7, flat=2.4, up=(0, 1, 0)), 'tongue', 'jaw', line=.8, contact=.3)
    f.eye('eyeL', (-2.5, 36.35, 7.15), 1.82, 'head', deg=(-2, -5, 0), flat=.86, iris='#22d8a8', pupil=.44, irisr=.58, white='#fffbe8', lid='#8a4ae8', lidopen=44, lidtilt=7, low='#e8a07a', lowopen=48, glow=.85, n=18, dens=1.9)
    for z in ('lidL', 'lowL'): c = f.coats_[z]; c.shine = 0; c.line = 0; c.crease = 0; c.ao = 0; c.dots = .2; c.solid = 0; c.glow = .15
    c = f.coats_['eyeL']; c.ao = 0; c.crease = 0; c.dots = .15; c.solid = 0; c.line = 0; f.get('eyeL').contact = 0; puffy(f)
    f.add('browL', merge(pipe([(-4.75, 37.7, 7.2), (-3.7, 38.55, 8.5), (-2.4, 38.75, 9.0), (-1.15, 38.45, 9.0)], [.30, .62, .72, .50], 8, 9), *tassels([((-4.5, 37.9, 7.5), (-1, .25, .1)), ((-4.0, 38.35, 8.0), (-.8, .75, .2)), ((-3.2, 38.75, 8.6), (-.45, 1, .3))], .42, 1.25)), 'plum', 'browL', line=.9, contact=.3)
    CY = [(0, -.10), (1.0, -.16), (2.9, .10), (2.95, .22), (1.05, .06), (.95, .42), (.55, .66), (0, .70)]; f.add('earL', merge(turned(CY, 22, at=(-6.35, 36.6, 1.9), axis=(-1, .16, .34), zones=['copper'] * 7), turned([(0, -.9), (.22, -.9), (.22, .95), (.42, .95), (.42, 1.2), (0, 1.3)], 8, at=(-6.35, 36.6, 1.9), axis=(-1, .16, .34)).zoned('plum')), 'copper', 'earL', line=1., contact=.5, dens=1.15)
    f.mirror('browL', 'earL')
    # the hat: a conga drum with a strap under the chin
    R = rot((-5, 0, -7)); BAR = [(0, 0), (2.55, 0), (2.62, .3), (3.05, 1.8), (3.42, 3.8), (3.50, 5.2), (3.38, 6.9), (3.15, 8.2), (0, 8.2)]; up = V3(0, 0, 0); put = lambda m: m.at(R=R).at(pos=tuple(HATB)); f.hatR = R                                         # noqa: E731
    f.add('drum', put(turned(BAR, 20, at=up)), 'stave', 'hat', line=1., contact=.6, dens=1.1); f.add('skin', put(turned([(0, 8.1), (3.05, 8.1), (3.20, 8.35), (3.10, 8.75), (2.75, 8.80), (0, 8.80)], 20)), 'skin', 'hat', line=.8, contact=.4, dens=1.1); f.add('hoops', merge(*[put(ring((0, y, 0), r, .20, 18, 4)) for y, r in ((8.28, 3.24), (2.4, 3.22), (.25, 2.66))]), 'mint', 'hat', line=.9, contact=.4)
    f.add('lugs', same([put(merge(rounded((.46, 1.7, .42), .12, at=(0, 7.5, 3.36)), rounded((.62, .4, .55), .12, at=(0, 6.7, 3.42))).at(deg=(0, a, 0))) for a in np.arange(6) * 60. + 30]), 'copper', 'hat', line=.8, contact=.4)
    st = [(-3.0, 39.6, 2.4), (-5.3, 37.0, 4.4), (-5.6, 34.0, 4.9), (-4.7, 31.0, 5.2), (-2.6, 28.75, 5.6), (0, 28.05, 5.8)]; st = st + [(-x_, y, z) for x_, y, z in st[-2::-1]]; f.add('strap', pipe(st, .30, 6, 26, flat=.5, up=(0, 0, 1), cap='flat'), 'plum', lambda V: (lambda k: dict(head=1 - k, jaw=k))(ss(33.5, 30.0, V[:, 1])), line=.8, contact=.4)


def things(f):
    W = [(0, .75), (1.3, 1.55), (3.0, 2.35), (4.35, 2.55), (4.75, 1.5), (4.55, .1), (4.75, -1.3), (4.30, -2.35), (3.0, -2.15), (1.3, -1.45), (0, -.75)]
    f.add('bowL', plate([(-x - .55, y + BY) for x, y in W], 1.05, .38, at=(0, 0, 7.75), dome=.75, rings=3), 'hot', 'bowL', line=1., contact=.4, dens=1.5); f.mirror('bowL'); f.add('knot', rounded((2.1, 2.5, 1.9), .55, at=(0, BY, 8.0)), 'hot', 'bow', line=1., contact=.4, dens=1.5); c = []
    for a in np.arange(24) / 24 * TAU: h = 29.0 - 2.4 * np.cos(a); q, n = f.S.ray((np.sin(a) * 14, h, .2 + np.cos(a) * 14), (-np.sin(a), 0, -np.cos(a))); c.append(np.asarray(q) + np.asarray(n) * .12)
    f.add('collar', pipe(c, .46, 6, 24, flat=.5, up=(0, 1, 0), closed=True), 'plum', 'body', line=.8, contact=.4)
    # bongos on his shoulder blades: places to stand
    B = [(0, 0), (1.5, 0), (1.62, .2), (1.95, 1.9), (2.02, 3.4), (2.0, 3.9), (1.75, 4.02), (0, 4.02)]
    for q, s in (('L', -1), ('R', 1)): f.add('bongo' + q, turned(B, 16, at=(s * 6.7, 25.6, -7.9), zones=['stave'] * 4 + ['mint', 'skin', 'skin']), 'stave', 'body', line=1., contact=.5, dens=1.05) if s < 0 else f.mirror('bongoL')
    f.add('strapB', merge(pipe([(-6.7, 27.4, -6.0), (-3.5, 27.6, -7.7), (0, 27.7, -8.2), (3.5, 27.6, -7.7), (6.7, 27.4, -6.0)], .42, 6, 11, flat=.45, up=(0, 1, 0))), 'plum', 'body', line=.8, contact=.4)
    # a rolled-up rug across the small of his back, a pocket on his seat
    sp = [(0, -5.0), (1.42, -5.0), (1.50, -4.85), (1.50, 4.85), (1.42, 5.0), (0, 5.0)]; f.add('roll', merge(turned(sp, 14, at=(0, 18.1, -8.7), axis=(1, 0, 0)), rounded((10.4, .5, 2.3), .2, at=(0, 19.35, -8.5))), 'roll', 'hips', line=1., contact=.5, dens=1.1); f.add('belts', same([ring((x, 18.1, -8.7), 1.62, .24, 14, 5, (0, 0, 90)) for x in (-2.8, 2.8)]), 'plum', 'hips', line=.8, contact=.4)
    f.add('pocket', rounded((6.4, 5.6, 1.9), .55, at=(0, 11.3, -7.7), taper=1.), 'pocket', 'hips', line=1., contact=.6, dens=1.2); f.add('button', turned([(0, 0), (.85, 0), (.95, .16), (.80, .34), (.5, .26), (0, .26)], 12, at=(0, 12.6, -8.6), axis=(0, 0, -1)), 'mint', 'hips', line=.9, contact=.4)


HOOKS = [('footL', (-6.2, 3.1, -3.0), (0, .3, -1)), ('shinL', (-6.4, 6.6, -1.0), (0, 0, -1)), ('legL', (-6.0, 10.4, -2.3), (0, 0, -1)), ('hips', (-6.9, 14.6, -6.2), (-.35, 0, -1)), ('hips', (1.2, 15.8, -8.5), (0, 0, -1)), ('hips', (3.6, 20.9, -7.8), (.2, 0, -1)), ('body', (.6, 25.0, -8.2), (0, 0, -1)), ('body', (3.4, 29.3, -7.1), (.2, .3, -1)), ('body', (6.8, 32.1, -3.2), (.40, .8, -.7)),
         ('head', (3.3, 34.6, -2.2), (.5, .1, -1)), ('head', (5.4, 38.6, -.3), (.8, .2, -.7)), ('hat', (2.6, 42.3, -.9), (.6, 0, -.8)), ('hat', (0, 47.1, 5.6), (0, .15, 1)), ('bow', (0, BY - 1.5, 8.6), (0, -.2, 1)),
         ('hips', (-8.5, 10.9, -3.0), (-1, -.1, -.35)), ('hips', (-3.5, 15.6, -8.1), (-.1, 0, -1)), ('hat', (4.2, 45.0, 2.0), (1, 0, .05))]


def rings(f):
    """Curtain rings, the way up: 1 to 13 from his heel to the top of his hat, 14 on the bow tie, 15 to 17 close the widest gaps."""
    f.hooks = []
    for k, (b, c, n) in enumerate(HOOKS):
        n = V3(*n) / np.linalg.norm(n); c = V3(*c); r = c + n * .55 + V3(0, -.62, 0); m = merge(ring((0, 0, 0), .82, .16, 12, 4).at(R=look(n)).at(pos=tuple(r)), turned([(0, -.9), (.40, -.9), (.36, .45), (0, .55)], 6).at(R=look(n)).at(pos=tuple(c))); f.hooks.append((b, r)); f.add('ring%d' % (k + 1), m, 'yellow', b, line=.7, contact=.3, dens=.9)


PAL = dict(tan=('#ff7a2a', '#ffb066', '#d8481e'), red=('#e83c2a', '#ff9a5a', '#a01a3a'), teal=('#16a89a', '#ffe6c0', '#0e6a8a'), plum=('#a03aa0', '#ff9ac8', '#5a1a7a'), cream=('#ffe2b8', '#e8542a', '#f0a060'), blue=('#4a6af0', '#ffd8a0', '#2a2aa0'), rose=('#ff6a7a', '#ffe6c0', '#c0286a'))


def paint(f):
    N0 = dict(grime=0, scuff=0); f.coat('rug', '#e8d8c8', shade='#9a5c84', hi='#ffffff', shine=0, glow=.10, ao=.45, dots=.6, solid=.35, **N0); f.coat('felt', '#ffd2a4', shade='#c05a70', hi='#fff4e0', shine=.05, glow=.14, **N0); f.coat('fringe', '#ffe6c0', shade='#b0609a', glow=.12, **N0); f.coat('teal', '#1fc0b0', shade='#14408a', hi='#d0fff4', glow=.10, **N0); f.coat('slip', '#7a5af0', shade='#2a1080', hi='#d8ccff', glow=.12, **N0); f.coat('pom', '#fff0d8', shade='#b880c0', glow=.16, **N0); f.coat('sole', '#ffb0c4', shade='#c0608a', glow=.16, ao=.4, dots=.4, solid=.2, **N0)
    f.coat('nose', '#7a2a8a', shade='#30104a', hi='#ffb8f0', shine=.6, glow=.05, **N0); f.coat('lip', '#e8705a', shade='#8a2050', hi='#ffd8c0', shine=.25, glow=.08, **N0); f.coat('maw', '#5a0a3a', shade='#26041c', light=0, glow=.06, **N0); f.coat('tooth', '#fff8e8', shade='#e8c0d8', hi='#ffffff', shine=.4, glow=.30, ao=0, crease=0, dots=.15, solid=0, line=0, **N0); f.coat('tongue', '#ff6a90', shade='#a82a6a', hi='#ffd8ea', shine=.35, glow=.12, **N0); f.coat('plum', '#6a2a9a', shade='#28104e', hi='#d0a0ff', shine=.15, glow=.08, **N0)
    f.coat('copper', '#ff9a50', shade='#9a2a4a', hi='#fff0c8', shine=.75, glow=.12, **N0); f.coat('stave', '#ffe0b0', shade='#a84a7a', hi='#ffffff', shine=.30, glow=.10, **N0); f.coat('skin', '#fff4dc', shade='#c898c0', hi='#ffffff', shine=.05, glow=.20, **N0); f.coat('mint', '#3affc0', shade='#1a7aa0', hi='#ffffff', shine=.45, glow=.15, **N0); f.coat('roll', '#c03a8a', shade='#4a1060', hi='#ffc0e0', glow=.08, **N0); f.coat('pocket', '#3a8af0', shade='#1a2a8a', hi='#c8e8ff', glow=.08, **N0); pink(f, 'hot'); yellow(f, 'yellow')
    for i, (c, s) in enumerate((('#3affc0', '#1a7aa0'), ('#ff5a7a', '#9a1a5a'), ('#fff0d0', '#b880b0'), ('#5a8aff', '#2a2aa0'))): f.coat('flag%d' % i, c, shade=s, hi='#ffffff', glow=.25, **N0)

    @f.under
    def rugs(t):
        P, N = t.P, t.N; m = t.at('rug') > .5; I = np.flatnonzero(m); g = np.random.RandomState(12); pick = I[g.choice(len(I), 5000, replace=False)]; C = P[pick]; keep = [0]; d = np.linalg.norm(C - C[0], axis=1)
        while len(keep) < 74:
            i = int(np.argmax(d)); keep.append(i); d = np.minimum(d, np.linalg.norm(C - C[i], axis=1))
        S, Sn = C[keep], N[pick][keep]; far, near_ = cKDTree(S).query(P[I], k=2, workers=4); a_, b_ = near_[:, 0], near_[:, 1]; Q = P[I]; names = list(PAL); order = ['tan', 'red', 'tan', 'teal', 'tan', 'plum', 'cream', 'tan', 'rose', 'red', 'tan', 'blue']
        nb = cKDTree(S).query(S, k=6)[1]; col = [''] * len(S)
        for i in range(len(S)):                                                                                                   # neighbors never wear the same color
            used = {col[j] for j in nb[i][1:]}; o = [c for c in np.roll(np.array(order, dtype=object), -int(g.randint(12))) if c not in used]; col[i] = o[0] if o else 'tan'
        rgb = np.zeros((t.n, 1)); full = np.zeros(t.n); kind = g.randint(0, 7, len(S)); ang = np.radians(g.uniform(-24, 24, len(S)))
        def lay_(sel, k, c): full[:] = 0; full[I[sel]] = k; t.fill(full, c)                                                      # noqa: E306
        for i in range(len(S)):
            s = np.flatnonzero(a_ == i)
            if not len(s): continue
            n = Sn[i]; e1 = np.cross((0, 1, .01), n); e1 = e1 / np.linalg.norm(e1); e2 = np.cross(n, e1); e1, e2 = e1 * np.cos(ang[i]) + e2 * np.sin(ang[i]), e2 * np.cos(ang[i]) - e1 * np.sin(ang[i]); q = Q[s] - S[i]; x, y = q @ e1, q @ e2; base, two, three = PAL[col[i]]; lay_(s, 1., base); k = kind[i]
            if k == 0: r = np.maximum(np.abs(x), np.abs(y)); lay_(s, (np.abs(r - 1.7) < .22) | (r < .6), two); lay_(s, np.abs(r - 2.4) < .12, three)
            if k == 1: z = np.mod(np.abs(x) + np.abs(y), 1.9); lay_(s, z < .45, two); lay_(s, (z > .95) & (z < 1.12), three)
            if k == 2: z = np.mod(y, 1.7); lay_(s, z < .55, two); lay_(s, (z > .75) & (z < .92), three)
            if k == 3: z = np.mod(y + np.abs(np.mod(x / 1.5, 1) - .5) * 1.6, 1.8); lay_(s, z < .5, two); lay_(s, (z > .8) & (z < 1.0), three)
            if k == 4: lay_(s, np.hypot(np.mod(x, 1.5) - .75, np.mod(y, 1.5) - .75) < .38, two)
            if k == 5: z = np.hypot(x, y); w = np.arctan2(y, x); lay_(s, z < 1.35 + .55 * np.cos(w * 6), two); lay_(s, z < .62, three); lay_(s, np.abs(z - 2.35) < .13, two)
            if k == 6: z = (np.mod(np.floor(x / 1.1) + np.floor(y / 1.1), 2) < 1); lay_(s, z, three)
        # pile: short strokes that follow the cloth
        c1 = np.floor(Q[:, 0] / .34 + Q[:, 2] / .41); v = np.mod(Q[:, 1] / .85 + np.mod(c1 * .618, 1), 1); u = np.mod(Q[:, 0] / .34 + Q[:, 2] / .41, 1); lay_(slice(None), .30 * ((u < .30) & (v < .55)), '#5a0a50'); lay_(slice(None), .34 * ((u > .55) & (u < .80) & (v > .45)), '#fff0c8')
        # seams: a dark ditch and cream thread across it
        A, B = S[a_], S[b_]; D = B - A; L = np.linalg.norm(D, axis=1); e = (far[:, 1] ** 2 - far[:, 0] ** 2) / 2 / L; T = np.cross(D / L[:, None], N[I]); T /= np.maximum(np.linalg.norm(T, axis=1, keepdims=True), 1e-6); w = np.mod((Q * T).sum(1) / .95, 1); lay_(slice(None), np.clip(.5 - (e - .11) / .06, 0, 1), '#3a0a48'); lay_(slice(None), (e < .52) & (np.abs(w - .5) < .15), '#3a0a48'); lay_(slice(None), (e < .46) & (np.abs(w - .5) < .095), '#fff2d8')
        X, Y, Z = P.T                                                                                                             # a round rug on his belly
        b = (t.at('trunk') * (Z > 3) * (Y < 24)); r = np.hypot(X, (Y - 16.6) * 1.0); w = np.arctan2(Y - 16.6, X)
        for R, c in ((6.7, '#3a0a48'), (6.5, '#ffe2b8'), (5.9, '#16a89a'), (5.0, '#ffe2b8'), (4.75, '#e83c2a')): t.fill(b * (r < R), c)
        t.fill(b * (r > 5.05) * (r < 5.85) * (np.abs(np.mod(w / TAU * 22, 1) - .5) < .22), '#ffe2b8'); t.fill(b * (r < 3.1 + 1.1 * np.cos(w * 8)), '#ffb066'); t.fill(b * (r < 1.9 + .5 * np.cos(w * 8)), '#a03aa0'); t.fill(b * (r < .95), '#ffe2b8'); t.fill(b * (r < 6.45) * (np.mod(r / .42, 1) < .16) * .35, '#5a0a50')

    @f.under
    def rest(t):
        X, Y, Z = t.P.T; s = t.at('stave'); H = (t.P - HATB) @ f.hatR; h = Y > 37.5; a = np.where(h, np.arctan2(H[:, 0], H[:, 2]), np.arctan2(np.abs(X) - 6.7, Z + 7.9)); k = np.mod(np.floor(a / TAU * 12 + .25), 3); t.fill(s * (k < 1), '#ff6a4a'); t.fill(s * (k > 1.5), '#2a9ae0'); t.fill(s * (np.abs(np.mod(a / TAU * 12 + .25, 1)) < .05), '#4a1060'); hy = np.where(h, H[:, 1], Y - 25.6); t.fill(s * h * (np.abs(hy - 5.3) < .75), '#fff4dc'); t.fill(s * h * (np.abs(hy - 5.3) < .62) * (np.abs(np.mod(a / TAU * 12 + hy * .0, 1) - .5) + np.abs(hy - 5.3) * .7 < .42), '#8a2a9a')
        q = t.at('skin'); r = np.where(h, np.hypot(H[:, 0], H[:, 2]), np.hypot(np.abs(X) - 6.7, Z + 7.9)); w = np.where(h, np.arctan2(H[:, 0], H[:, 2]), np.arctan2(np.abs(X) - 6.7, Z + 7.9)); k = np.where(h, 1., .6); t.fill(q * (np.abs(r - 2.35 * k) < .09), '#16a89a'); t.fill(q * (r < (1.35 + .35 * np.cos(w * 7)) * k), '#ff9a50'); t.fill(q * (r < .55 * k), '#a03aa0')
        c = t.at('copper'); E = (np.abs(X) - 6.35) ** 2 + (Y - 36.6) ** 2 + (Z - 1.9) ** 2; r = np.sqrt(E); t.fill(c * (Y < 45) * (np.mod(r / .42, 1) < .16) * (r > 1.1), '#d8603a')
        n = t.at('roll'); r = np.hypot(Y - 18.1, Z + 8.7); w = np.arctan2(Y - 18.1, Z + 8.7); e = np.abs(X) > 4.95; t.fill(n * ~e * (np.mod(X / 1.7, 1) < .3), '#ffe2b8'); t.fill(n * ~e * (np.abs(np.mod(X / 1.7, 1) - .65) < .07), '#ff9a50'); t.fill(n * e * (np.mod(r / .42 + w / TAU, 1) < .4), '#ffe2b8')
        p = t.at('pocket'); t.fill(p * (np.maximum(np.abs(X) - 2.65, np.abs(Y - 11.1) - 2.2) > 0) * (np.maximum(np.abs(X) - 2.82, np.abs(Y - 11.1) - 2.37) < 0) * (np.mod((X + Y) / .5, 1) < .6), '#ffe2b8'); t.fill(p * (Y > 13.35), '#ffe2b8'); t.fill(p * (np.hypot(np.mod(X, 1.4) - .7, np.mod(Y, 1.4) - .7) < .22) * (Y < 13.2), '#8ac8ff')
        k = t.at('hot'); bw = np.abs(X) < 6; t.fill(k * bw * (np.hypot(np.mod(X + np.floor(Y / 1.1) * .55, 1.1) - .55, np.mod(Y, 1.1) - .55) < .20), '#ffe6f6'); d = np.minimum(np.abs(np.mod((Y - Z * .3) / .55, 1) - .5), 1); t.fill(k * ~bw * (d < .10), '#ffb8dc'); b_ = t.at('browL'); t.fill(b_ * (np.mod((np.abs(X) + Y * .5) / .8, 1) < .16), '#c08aff'); s = t.at('slip'); t.fill(s * (np.mod((np.abs(X) - 6.35) / 1.1 + .5, 1) < .18), '#b8a4ff'); t.fill(s * (np.mod(Z / 1.1, 1) < .18), '#b8a4ff'); o = t.at('sole'); q = np.hypot((np.abs(X) - 6.3) / (2.35 + .1 * Z), (Z - 1.55) / 4.6); t.fill(o * (Y < .5) * (np.abs(q - .86) < .05), '#c03a7a'); t.fill(o * (Y < .5) * (q < .74) * (np.mod((np.abs(X) - Z) / 1.5, 1) < .42), '#ff6a9a'); [t.fill(o * (Y < .5) * (np.hypot(np.abs(X) - 6.3 - a, Z - b) < c), '#7a5af0') for a, b, c in ((0, -1.4, .95), (0, 3.2, 1.25))]
        l = t.at('felt'); hd = Y > 26; t.fill(l * hd * (np.hypot((np.abs(X) - 3.9) / 1.25, (Y - 33.3) / .95) < 1), '#ff9a90'); t.fill(l * hd * (np.hypot(np.mod(np.abs(X) * 1.0 - 2.6, .9) - .45, np.mod(Y, .8) - .4) < .11) * (np.abs(np.abs(X) - 3.3) < .95) * (Y > 32.4) * (Y < 34.) * (Z > 8), '#c8503a')
        t.fill(l * ~hd * (np.abs(np.hypot((Y - 6.9) / 2.0, (Z - 1.8) / 2.3) - .82) < .06) * (np.abs(X) < 14.2), '#e88a70')

    @f.over
    def ink(t):
        X, Y, Z = t.P.T; m = t.at('tooth'); up = t.at('teethU'); e = Y - (MOUTH(X) + .45 * (2 * up - 1)); t.fill(m, '#fffaf0'); t.fill(m * np.clip((e * (2 * up - 1) + .25) / .35, 0, 1), '#f0c8dc'); n, at, R, r_, flat, *_ = f.eyes[0]; q = np.linalg.norm((np.c_[-np.abs(X), Y, Z] - at) @ R / (1, 1, flat), axis=1) / r_; t.fill((t.at('felt') + t.at('rug') > 0) * (Y > 33) * np.clip((1.085 - q) / .012, 0, 1), '#2a1040'); lids(t, f, color='#8a4ae8', lines=(26.,), low=True)

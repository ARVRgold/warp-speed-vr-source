"""Mascots 12 to 23: sun, anglerfish, joker, moth, bulldog, heart, storm, raccoon, koi, owl, volcano, paper wolf."""
from mascot_kit import *

def dune_signal():              # the sun, on vacation
    T = BODY['mid']; H = ball(1.710, .158, .158, .094, p=2.1); H.mouth = dict(w=.150, y=1.668, s1=.006, s2=.046, tongue='paper')
    S = shirt(T, 'shirt', True) + opened(T, 'main', .40, .90, lapel='main', palms=True, zipper=False) + badge(T) + hips('legs', 'trim2') + neck('a', .050)
    S += H.skin('a', sun=True, glow=.14)
    for i in range(14):
        a = 2 * PI * i / 14 + PI / 2; d = V3(np.cos(a), np.sin(a), 0); L = .125 if i % 2 == 0 else .085; q = V3(0, 1.710, -.004) + d * .148
        S.append(cone(q, q + d * L, .040, .002, flat=.55, e1=nrm3(np.cross(d, [0, 0, 1.])), nu=8, nv=4, part='AvatarHead', tag='flat', data=D('b', glow=.18, crease=20.)))
    S += pair(lambda s: ellipsoid(H.at(s * .066, 1.752, .010)[0], .060, .040, .016, nu=22, nv=12, ex=3., axis=(0, 1, 0), part='AvatarHead', tag='lens', data=D('ink', side=s, ts=2.))) + [box(H.at(0, 1.768, .012)[0], (.016, .014, .060), np.stack([V3(0, 1, 0), V3(0, 0, 1), V3(1, 0, 0)], 1), 'AvatarHead', 'flat', data=D('ink'))]
    S += pair(lambda s: strap([H.at(s * .120, 1.768, .008)[0], V3(s * .158, 1.770, .02), V3(s * .160, 1.762, -.03)], lambda P: P * [1, 0, 1], .007, .004, 'AvatarHead', 'flat', nu=8, nv=12, data=D('ink')))
    R = [limb('RUpperArm', (.078, .086, .090, .092), tag='cloth', folds=lambda th, y, q: .006 * fold(th, y, 6, 1.3, 1), data=D('main', palms=True)), ring('RUpperArm', .52, .094, 'trim', .010, .004), limb('RForearm', (.052, .056, .048, .042), tag='cloth', data=D('a')), limb_wrap('RForearm', lambda t: .052 + 0 * t, 0, 2 * PI, .26, .42, 'flat', h=.005, nu=22, nv=6, pv=6, flip=1, data=D('trim', line=.003))]
    R += [limb('RThigh', (.100, .108, .110, .114), tag='cloth', folds=lambda th, y, q: .008 * fold(th, y, 5, 1.4, 3), nu=30, nv=20, data=D('legs', pat='dots')), limb('RShin', (.062, .066, .058, .052), tag='cloth', data=D('a')), limb_wrap('RShin', lambda t: .064 - .004 * t, 0, 2 * PI, .02, .46, 'sock', h=.005, nu=24, nv=12, pv=8, flip=1, data=D('paper'))] + boots('boot', width=1.25, chunky=1.2, shaft=.10, toecap='paper')
    return finish(S, R)

def tidewrecker():              # an anglerfish in a raincoat
    T = BODY['mid']; H = ball(1.700, .178, .212, .172, .150, p=2.35); H.mouth = dict(w=.330, y=1.742, s1=.062, s2=.178)
    S = closed(T, 'main', .92) + tails('main', .58, .10, 1.02, .070, hem=.03, lining='trim2') + collar('main', .085, (.090, .150), .35) + badge(T) + hips('legs', None, None) + neck('ink')
    S += [box(front(T, 0, y, .018), (.012, .010, .055), np.stack([V3(0, 1, 0), V3(0, 0, 1), V3(1, 0, 0)], 1), 'Jacket', 'flat', data=D('ink')) for y in (1.435, 1.05, .985)]
    S += H.skin('a', fish=True, deep=.034, nu=68, nv=52) + H.teeth(9, .092, .0155, big=(1., .45)) + eye(H, .102, 1.812, .044, look=(-.22, -.05, 1), sunk=.15)
    S += [horn((0, 1.868, .04), [(0, .085, .02), (0, .150, .09), (0, .150, .175), (0, .105, .215)], .016, 'a', tip=.6, nv=22), ellipsoid((0, 1.948, .262), .036, .040, .036, nu=18, nv=14, part='AvatarHead', tag='flat', data=D('c', glow=.95)), lathe((0, 1.980, .258), (0, 1, 0), [(0, .016), (.010, .016), (.014, .008), (.014, .001)], 'AvatarHead', 'flat', nu=12, data=D('ink'))]
    S += pair(lambda s: [leaf((s * .195, 1.735 - .055 * i, -.02), (s, .42 - .42 * i, -.30), (0, 0, 1), .150 - .012 * i, .070, 'AvatarHead', 'b', 0, tip=.65, fin=True) for i in range(3)])
    for i in range(5): S.append(leaf((0, 1.875 - .052 * i, -.045 - .034 * i), (0, 1 - .18 * i, -.55 - .25 * i), (1, 0, 0), .115 - .010 * i, .075, 'AvatarHead', 'b', 0, tip=.7, fin=True))
    R = arms('main', cuff='trim2') + legs('legs') + [limb_wrap('RShin', lambda t: .090 + .006 * (1 - t), 0, 2 * PI, -.30, .50, 'flat', h=.006, nu=28, nv=12, pv=8, flip=1, data=D('boot', line=.006))] + boots('boot', width=1.45, chunky=1.4, shaft=.17, toecap=None, laces=None)
    return finish(S, R)

def circuit_jester():           # the joker, both of them
    T = BODY['slim']; H = Head([1.490, 1.510, 1.56, 1.64, 1.72, 1.79, 1.835, 1.86], [.020, .040, .076, .116, .130, .124, .092, .03], [.030, .056, .088, .108, .112, .104, .080, .03], [.02, .04, .080, .112, .124, .116, .086, .03], 2.2, 0.); H.mouth = dict(w=.170, y=1.655, s1=.026, s2=.086, tongue='b')
    S = closed(T, 'main', .93, split=True, back=True) + badge(T) + hips('legs', 'trim', w=.96) + neck('paper', .044)
    S.append(Sheet(lambda s, t: np.stack([(.070 + .135 * t) * np.cos(2 * PI * s), 1.500 + .030 * np.sin(PI * t) - .040 * t, (.066 + .115 * t) * np.sin(2 * PI * s) - .010], -1), .005, 'Jacket', 'ruff', relief=lambda s, t: .030 * t * np.sin(2 * PI * s * 16), nu=100, nv=8, data=D('paper', line=.005)))
    S += H.skin('paper', jester=True) + eye(H, .054, 1.735, .026, 'b', kind='slit', sunk=.55, glow=.5, rim='ink') + [ellipsoid(H.at(0, 1.686, .006)[0], .024, .022, .024, nu=16, nv=12, part='AvatarHead', tag='flat', data=D('c'))]
    for pts, c in (([(-.10, .10, 0), (-.215, .085, .005), (-.265, -.035, .01)], 'a'), ([(.10, .10, 0), (.215, .085, .005), (.265, -.035, .01)], 'ink'), ([(0, .125, -.02), (.015, .215, -.09), (.03, .185, -.185)], 'b')):
        b = V3(np.sign(pts[0][0]) * .045, 1.795, -.012); S.append(horn(b, pts, .094, c, nu=18, nv=26, tip=.14, flat=1.05)); S.append(ellipsoid(b + A_(pts[-1], float) + V3(0, -.012, 0), .027, .027, .027, nu=16, nv=12, part='AvatarHead', tag='flat', data=D('b' if c != 'b' else 'c', glow=.12)))
    S.append(strap(lambda t: H.surf(2 * PI * t, 1.800 + .022 * np.abs(np.sin(2 * PI * A_(t) * 4)), .008), radial, .015, .008, 'AvatarHead', 'flat', ring=True, nu=8, nv=52, data=D('b')))
    for i in range(10): a = 2 * PI * i / 10; q = V3(.176 * np.cos(a), .928, .122 * np.sin(a)); S.append(leaf(q, (np.cos(a) * .25, -1, np.sin(a) * .25), (np.cos(a), 0, np.sin(a)), .150, .115, 'Belt', 'a' if i % 2 else 'b', .10, nu=8, nv=8)); S.append(ellipsoid(q + V3(np.cos(a) * .055, -.150, np.sin(a) * .055), .014, .014, .014, nu=10, nv=8, part='Belt', tag='flat', data=D('metal', metal=1.)))
    R = arms('main', cuff='trim') + legs('legs', pat='checker', th=(.084, .088, .080, .070), sh=(.068, .070, .062, .056)) + boots('boot', width=1.05, chunky=1.0, toe=.050, curl=.055, toecap='b', laces=None, cuff='b') + [ellipsoid((.13, .115, .262), .020, .020, .020, nu=12, nv=10, part='RBoot', tag='flat', data=D('b'))]
    return finish(S, R)

def lantern_keeper():           # a moth that found the light and kept it
    T = BODY['mid']; H = ball(1.700, .150, .128, .124, p=2.2, shape=lambda t: .92 + .16 * t)
    S = closed(T, 'main') + badge(T) + hips('legs', 'trim') + neck('fur')
    S += H.skin('fur', fuzz=True) + eye(H, .076, 1.735, .062, 'c2', kind='compound', sunk=.30, look=(.45, 0, 1)) + [horn(H.at(0, 1.640)[0], [(0, -.03, .03), (.012, -.085, .035), (.028, -.10, .015), (.020, -.080, .0)], .012, 'ink', tip=.5, nu=8, nv=18)]
    for s in (-1, 1):
        b = V3(s * .045, 1.825, .03); path = polyline([b, b + V3(s * .045, .075, .035), b + V3(s * .120, .130, .055), b + V3(s * .190, .135, .050)], 2); S.append(tube(path, A=interp([0, 1], [.008, .004]), nu=7, nv=16, part='AvatarHead', tag='flat', data=D('ink')))
        for i in range(9): t = .16 + .80 * i / 8; p = path(np.array(t)); L = .058 * np.sin(PI * (.20 + .72 * i / 8)); S += [leaf(p, V3(s * .5, g, .15), (0, 0, 1), L, .017, 'AvatarHead', 'b', .1, nu=6, nv=4, line=0.) for g in (1, -1)]
    g = np.random.default_rng(3)
    for j, (y, r, n, L) in enumerate(((1.485, .098, 18, .105), (1.455, .120, 20, .110), (1.415, .138, 22, .100))):
        for i in range(n): a = 2 * PI * (i + .5 * j) / n; d = V3(np.cos(a), -.35 - .2 * j, np.sin(a)); S.append(horn((r * np.cos(a) * 1.15, y, r * np.sin(a) * .85 - .008), [tuple(nrm3(d) * L * .5 + V3(0, .014, 0)), tuple(nrm3(d) * L * g.uniform(.85, 1.15))], .030, 'fur', 'Jacket', tip=.05, nu=6, nv=5, flat=.7))
    def wing(s, top):           # opens outward from the shoulder blades: a cape of two pairs of wings
        w = (lambda u: .30 + .70 * np.sin(PI * np.clip(.08 + .70 * u, 0, 1)))
        def mid(a, t):
            ang = (.95 - 1.30 * a) if top else (-.42 - 1.02 * a); R = (.44 if top else .37) * (1 - .13 * np.cos(a * PI * 4)) * A_(t); return np.stack([s * (.030 + R * np.cos(ang)), (1.36 if top else 1.24) + R * np.sin(ang), -.150 - .10 * A_(t) ** 1.4 + (0 if top else -.016)], -1)
        return Sheet(mid, .004, 'Jacket', 'wing', nu=26, nv=16, data=D('a' if top else 'trim3', wing=(s, top), line=.008, two=False, ts=1.2))
    S += [wing(s, t) for s in (-1, 1) for t in (True, False)]
    S += [lathe((.215, .720, .075), (0, 1, 0), [(0, .002), (0, .038), (.010, .040), (.012, .034), (.085, .034), (.087, .040), (.098, .040), (.115, .018), (.125, .010), (.125, .001)], 'Belt', 'lamp', nu=18, nv=20, data=D('b', glow=.0)), tube(lambda t: V3(.215, .845, .075) + np.stack([0 * A_(t), .038 * np.sin(PI * A_(t)), .026 * np.cos(PI * A_(t))], -1), A=.004, nu=6, nv=10, part='Belt', tag='flat', data=D('metal', metal=1.))]
    R = arms('main', cuff='fur', pat='dots') + legs('legs', pat='rings', th=(.086, .090, .082, .070), sh=(.068, .070, .062, .056)) + boots('boot', width=1.2, toecap='b', cuff='fur')
    return finish(S, R)

def rivet_bruiser():            # a bulldog off the chain
    T = BODY['heavy']; H = Head([1.48, 1.51, 1.57, 1.64, 1.72, 1.79, 1.835, 1.86], [.080, .130, .170, .176, .156, .134, .096, .03], [.070, .108, .140, .138, .120, .108, .080, .03], [.07, .10, .124, .128, .130, .120, .086, .03], 2.4, 0.)
    S = shirt(T, 'shirt', True) + opened(T, 'main', .50, .98, .020, lapel=None, hem=None) + badge(T) + hips('legs', 'ink', w=1.12) + pouch('trim', .10, w=1.1)
    S += H.skin('a', dog=True, nu=56, nv=44) + eye(H, .068, 1.752, .036, look=(-.12, 0, 1)) + brow(H, .072, 1.796, .104, 20, .026, .028)
    S += pair(lambda s: ellipsoid(H.at(s * .052, 1.632, -.004)[0], .070, .058, .050, axis=nrm3(V3(-s * .35, 1, 0)), nu=22, nv=14, part='AvatarHead', tag='flat', data=D('fur', jowl=True))) + [ellipsoid(H.at(0, 1.695, .012)[0], .046, .030, .034, nu=20, nv=12, part='AvatarHead', tag='flat', data=D('ink')), ellipsoid((0, 1.562, .128), .086, .034, .054, nu=22, nv=12, part='AvatarHead', tag='flat', data=D('a')), ellipsoid((0, 1.590, .150), .070, .016, .040, nu=20, nv=10, part='AvatarHead', tag='flat', data=D('ink'))]
    S += pair(lambda s: cone(V3(s * .056, 1.575, .160), V3(s * .062, 1.662, .186), .017, .001, nu=10, nv=5, part='AvatarHead', tag='flat', data=D('paper', tooth=True))) + pair(lambda s: cone(V3(s * .022, 1.582, .176), V3(s * .023, 1.612, .186), .011, .001, nu=8, nv=4, part='AvatarHead', tag='flat', data=D('paper', tooth=True)))
    S += pair(lambda s: [leaf((s * .098, 1.815, -.02), (s * .75, .62, .02), (0, -.1, 1), .125, .110, 'AvatarHead', 'a', .10, tip=.75, h=.009), leaf((s * .120, 1.832, -.004), (s * .75, .62, .02), (0, -.1, 1), .085, .066, 'AvatarHead', 'c', .10, tip=.75, h=.006, line=0.)])
    C = Loft([1.42, 1.52], [.150, .140], [.118, .112], [.122, .116], 2.1, -.004); S.append(strap(lambda t: C.surf(2 * PI * t, 1.478 + 0 * t, .010), radial, .024, .010, 'Jacket', 'flat', ring=True, nu=8, nv=44, data=D('c')))
    for i in range(12): a = 2 * PI * i / 12; q = C.surf(a, 1.478, .018); S.append(spike(q, V3(np.cos(a), 0, np.sin(a)), .052, .016, 'Jacket', 'flat', nu=8, data=D('metal', metal=1.)))
    S += [tube(polyline([front(T, .02, 1.445, .040), front(T, .05, 1.36, .048), front(T, .045, 1.28, .044), front(T, .06, 1.21, .040)], 2), A=.0085, nu=8, nv=28, part='Jacket', tag='chain', data=D('metal', metal=1.))]
    S.append(Sheet(lambda s, t: V3(0, 1.812, .01) + np.stack([.142 * np.cos(2 * PI * s) * np.cos(PI / 2 * t), .098 * np.sin(PI / 2 * t), (.135 + .0 * s) * np.sin(2 * PI * s) * np.cos(PI / 2 * t)], -1), .007, 'AvatarHead', 'hat', nu=34, nv=12, data=D('b', line=.006))) if False else None
    R = [limb('RUpperArm', (.084, .092, .088, .076), tag='cloth', data=D('a', brindle=True)), limb('RForearm', (.080, .090, .076, .056), tag='cloth', data=D('a', brindle=True)), limb_wrap('RForearm', lambda t: .076 - .008 * t, 0, 2 * PI, .02, .42, 'flat', h=.006, nu=26, nv=9, pv=7, flip=1, data=D('ink', line=0.))] + [spike(limb_pt('RForearm', a, y, .074), limb_dir(a), .036, .013, 'RForearm', 'flat', nu=8, data=D('metal', metal=1.)) for y in (.10, .30) for a in np.arange(6) * PI / 3 + (y > .2) * PI / 6]
    R += legs('legs', None, (.110, .114, .106, .094), (.090, .094, .088, .082), knee='b', kr=.104) + boots('boot', width=1.55, chunky=1.45, toecap='metal')
    return [q for q in finish(S, R) if q is not None]

def aurora_medic():             # a heart held together with tape
    T = BODY['slim']; cy = 1.700
    def heart(U, V):            # u round, v from the point at the bottom to the two lobes
        a = 2 * PI * U; t = np.clip(V, 0, 1); ph = PI * (t - .5); x = np.cos(a) * np.cos(ph); z = np.sin(a) * np.cos(ph); y = np.sin(ph)
        ax = np.abs(x); X = x * (.172 + .034 * y) * (1 - .34 * np.clip(-y, 0, 1) ** 1.4); Y = .150 * y - .030 * np.clip(-y, 0, 1) ** 2 * 1.5 + .105 * np.sqrt(ax + 1e-6) * np.clip(y + .35, 0, 1) - .030 * np.clip(y, 0, 1) * (1 - np.clip(ax * 2.2, 0, 1)) ** 2; return np.stack([X, cy - .035 + Y, z * .118 * (1 - .22 * np.clip(-y, 0, 1))], -1)
    class Heart:
        part, tag, side, sign, nu, nv, capfrac = 'AvatarHead', 'skin', 0, 1, 56, 44, (0, 0)
        def __init__(s, H): s.data = D('a', head=H, ts=1.7)
        def __call__(s, U, V): P = heart(np.asarray(U, float), np.asarray(V, float)); H = s.data['head']; i = H.inside(P[..., 0], P[..., 1], .008) * (P[..., 2] > 0); P[..., 2] -= .022 * i; return P
        def disp(s, U, V): return np.zeros(np.shape(U))
    ys = np.linspace(1.530, 1.835, 15); W, F = [], []
    U, V = np.meshgrid(np.linspace(0, .5, 90), np.linspace(0, 1, 160)); P0 = heart(U, V)
    for y in ys: m = np.abs(P0[..., 1] - y) < .006; W.append(np.abs(P0[..., 0][m]).max() + .004 if m.any() else .03); F.append(P0[..., 2][m].max() if m.any() else .03)
    H = Head(ys, W, F, F, 2.1, 0.); H.mouth = dict(w=.150, y=1.672, s1=.008, s2=.056)
    S = closed(T, 'main', .92) + tails('main', .60, .16, .96, .050, hem=.02, lining='trim') + collar('trim2', .060, (.080, .108), .55) + badge(T) + hips('legs', None, None) + neck('a', .040) + pocket(T, 'main')
    S += [Heart(H)] + H.teeth(6, .030, .0115) + eye(H, .062, 1.748, .040, look=(-.10, 0, 1), sunk=.25) + brow(H, .064, 1.802, .082, -12, .020)
    P, N = H.at(.112, 1.832, .006); e1 = nrm3(V3(.78, .62, 0) - N * (V3(.78, .62, 0) @ N)); S += [box(P, (.040, .012, .130), np.stack([np.cross(N, e1), N, e1], 1), 'AvatarHead', 'plaster', ex=5, nu=14, nv=14, data=D('b', ax=e1, at=P))]
    S.append(strap([T.surf(PI * .80, 1.485, .030), front(T, -.085, 1.36, .036), front(T, .03, 1.18, .038), front(T, .150, 1.02, .030), V3(.190, .95, 0), V3(.12, 1.10, -.155), V3(-.06, 1.36, -.150), T.surf(PI * .86, 1.485, .030)], lambda P: P * [1, .2, 1], .018, .004, 'Jacket', 'flat', nv=50, nu=8, data=D('trim')))
    S += [box((.222, .860, .01), (.070, .150, .190), rot((0, 0, 1), -5), 'Belt', 'kitbag', ex=6, nu=22, nv=12, data=D('paper', ts=1.4)), box((.222, .945, .01), (.014, .018, .070), rot((0, 0, 1), 0), 'Belt', 'flat', data=D('trim'))]
    R = arms('main', cuff='trim2') + legs('legs', pat='rings', th=(.084, .088, .080, .070), sh=(.068, .070, .062, .056)) + boots('boot', width=1.25, chunky=1.2, toecap='trim')
    return finish(S, R)

def thunderhead():              # a storm in a raincoat, which is a joke it does not get
    T = BODY['mid']; H = ball(1.705, .140, .180, .128, p=2.3); H.mouth = dict(w=.200, y=1.682, s1=.002, s2=.058)
    S = closed(T, 'main', .92) + tails('main', .66, .10, 1.02, .060, hem=.0, lining='trim2') + badge(T) + hips('legs', None, None) + neck('a', .056)
    S += H.skin('a', cloud=True) + H.teeth(8, .036, .0125) + eye(H, .066, 1.756, .042, kind='slit', look=(-.12, 0, 1), sunk=.2, glow=.35) + brow(H, .072, 1.810, .110, 20)
    for x, y, z, r in ((-.150, 1.690, -.02, .098), (.155, 1.695, -.02, .104), (-.100, 1.800, -.015, .098), (.085, 1.815, -.010, .108), (-.010, 1.850, -.020, .095), (-.190, 1.655, -.045, .070), (.198, 1.650, -.040, .072), (-.085, 1.720, -.100, .105), (.085, 1.730, -.100, .110), (0, 1.800, -.095, .110), (0, 1.660, -.105, .100)): S.append(ellipsoid((x, y, z), r, r * .92, r, nu=18, nv=12, part='AvatarHead', tag='puff', data=D('a', c=V3(x, y, z), r=r)))
    def bolt(p, s, part, c='c', sx=1):
        pts = np.array([(-.10, 1), (.34, 1), (.08, .36), (.36, .36), (-.22, -1), (-.02, -.06), (-.34, -.06)]) * [sx * .55, 1] * s; p = A_(p, float); out = []
        for i in range(3): a, b = ((-.02, .98), (.02, .10)), ((.10, .34), (-.02, -.10)); 
        seg = [((.12, 1), (-.10, .14), .20, .15), ((.20, .30), (-.18, -.02), .10, .17), ((.12, .22), (-.22, -1), .17, .01)]
        for (x0, y0), (x1, y1), w0, w1 in seg: a = p + V3(x0 * sx * .6, y0, 0) * s; b = p + V3(x1 * sx * .6, y1, 0) * s; out.append(cone(a, b, w0 * s * .62, w1 * s * .62, ex=6., flat=.35, e1=(1., 0, 0), nu=8, nv=3, part=part, tag='flat', data=D(c, glow=.55, crease=20.)))
        return out
    S += bolt((-.165, 1.545, .02), .085, 'AvatarHead') + bolt((.170, 1.540, .02), .095, 'AvatarHead', sx=-1) + bolt((.0, 1.480, .150), .075, 'Jacket')
    S += [box(front(T, 0, y, .018), (.012, .010, .055), np.stack([V3(0, 1, 0), V3(0, 0, 1), V3(1, 0, 0)], 1), 'Jacket', 'flat', data=D('trim2')) for y in (1.05, .985)]
    R = arms('main', cuff='trim2') + legs('legs', pat='bolts') + [limb_wrap('RShin', lambda t: .090 + .006 * (1 - t), 0, 2 * PI, -.24, .50, 'flat', h=.006, nu=28, nv=12, pv=8, flip=1, data=D('boot', line=.006))] + boots('boot', width=1.45, chunky=1.4, shaft=.17, toecap=None, laces=None, sole='trim2')
    return finish(S, R)

def mirage_thief():             # a raccoon, and it has your wallet
    T = BODY['mid']; H = Head([1.50, 1.53, 1.59, 1.65, 1.72, 1.78, 1.830, 1.855], [.050, .076, .106, .146, .160, .140, .098, .03], [.060, .088, .104, .112, .114, .106, .080, .03], [.05, .07, .096, .118, .126, .118, .084, .03], 2.2, 0.)
    S = closed(T, 'main') + hooddown('main') + cords(T, 'c') + pocket(T, 'main') + badge(T) + hips('legs', 'trim') + neck('ink')
    S += H.skin('a', raccoon=True) + eye(H, .066, 1.722, .034, 'c', look=(-.20, .02, 1), sunk=.30, rim=None, glow=.6, size=.36)
    M_ = Head([1.560, 1.575, 1.60, 1.64, 1.68, 1.695], [.030, .052, .066, .064, .044, .02], [.045, .080, .092, .076, .048, .02], [.02] * 6, 2.1, .085); M_.mouth = dict(w=.085, y=1.612, s1=.006, s2=.030); S += M_.skin('fur', nu=34, nv=24, deep=.010) + M_.teeth(5, .018, .0075, low=False) + [ellipsoid((0, 1.668, .152), .030, .021, .024, nu=16, nv=12, part='AvatarHead', tag='flat', data=D('ink'))]
    S += pair(lambda s: [leaf((s * .100, 1.800, -.02), (s * .50, .90, 0), (0, -.1, 1), .150, .115, 'AvatarHead', 'a', .06, tip=.62, h=.011), leaf((s * .108, 1.816, -.004), (s * .50, .90, 0), (0, -.1, 1), .105, .070, 'AvatarHead', 'b', .06, tip=.62, h=.008, line=0.)])
    S += pair(lambda s: [horn(H.at(s * .140, 1.665 - .030 * i)[0] - V3(s * .02, 0, .0), [(s * .040, -.020, -.02), (s * .072, -.050 - .01 * i, -.045)], .026, 'fur', tip=.05, nu=6, nv=6, flat=.6) for i in range(3)])
    S += [ellipsoid((-.02, 1.180, -.235), .150, .165, .118, nu=26, nv=20, part='Jacket', tag='sack', data=D('rope', ts=1.1), mod=lambda th, q: .010 * fold(th, q * .3, 6, 1.6, 9)), tube(lambda t: V3(-.02, 1.350, -.205) + np.stack([.044 * np.cos(2 * PI * A_(t)), 0 * A_(t), .040 * np.sin(2 * PI * A_(t))], -1), A=.012, ring=True, nu=8, nv=20, part='Jacket', tag='flat', data=D('trim'))] + [leaf((-.02 + .03 * np.cos(a), 1.352, -.205 + .03 * np.sin(a)), (np.cos(a) * .8, 1, np.sin(a) * .8), (np.cos(a), -.8, np.sin(a)), .085, .080, 'Jacket', 'rope', .1, nu=7, nv=6) for a in np.arange(6) * PI / 3]
    S.append(strap([V3(-.02, 1.345, -.17), V3(-.10, 1.47, -.10), T.surf(PI * .80, 1.492, .026), front(T, -.115, 1.40, .030), front(T, -.150, 1.22, .030), V3(-.205, 1.05, .0), V3(-.13, 1.03, -.17)], lambda P: P * [1, .4, 1], .016, .004, 'Jacket', 'flat', nv=36, nu=8, data=D('trim')))
    S += tail([(0, .90, -.12), (.02, .84, -.24), (.06, .70, -.33), (.10, .52, -.36), (.16, .42, -.32), (.22, .40, -.24)], (.050, .070, .084, .080, .060, .010), 'a', ringed=True)
    R = arms('main', cuff='trim', pat='rings') + legs('legs', knee='trim') + boots('boot', width=1.25, toecap='ink')
    return finish(S, R)

def koi_lancer():               # a koi in lacquered armor
    T = BODY['mid']; H = ball(1.700, .165, .142, .165, .150, p=2.2, cz=.005)
    S = shirt(T, 'shirt', False) + neck('skin2', .056) + badge(T) + hips('legs', 'trim', w=1.02) + H.skin('skin2', koi=True) + eye(H, .110, 1.730, .042, 'b', look=(.35, .05, 1), sunk=.18, glow=.35)
    q = V3(0, 1.655, .152); S += [tube(lambda t: q + np.stack([.052 * np.cos(2 * PI * A_(t)), .040 * np.sin(2 * PI * A_(t)), .010 * np.sin(2 * PI * A_(t)) ** 2], -1), A=.017, ring=True, ref=(0, 0, 1), nu=12, nv=30, part='AvatarHead', tag='flat', data=D('a')), ellipsoid(q - V3(0, 0, .006), .046, .034, .014, nu=18, nv=10, part='AvatarHead', tag='flat', data=D('ink'))]
    S += pair(lambda s: [horn(V3(s * .056, 1.640, .140), [(s * .050, -.030, .030), (s * .075, -.105, .025), (s * .065, -.160, .045)], .012, 'a', tip=.25, nu=8, nv=16), horn(V3(s * .030, 1.610, .148), [(s * .020, -.045, .030), (s * .030, -.105, .020)], .010, 'a', tip=.25, nu=8, nv=12)])
    S += pair(lambda s: [leaf((s * .125, 1.665 - .02 * i, -.02), (s, .30 - .50 * i, -.45), (0, .1, 1), .185, .110, 'AvatarHead', 'a', 0, tip=.55, fin=True, nu=10, nv=12) for i in range(2)])
    for i in range(5): S.append(leaf((0, 1.835 - .045 * i, .035 - .048 * i), (0, 1 - .14 * i, -.55 - .22 * i), (1, 0, 0), .165 - .020 * abs(i - 1), .090, 'AvatarHead', 'a', 0, tip=.6, fin=True, h=.004))
    for i, y in enumerate((1.36, 1.27, 1.18, 1.09, 1.00)): S.append(grow(T, .016 + .003 * i).sweep('Jacket', 'plate', cap=(.004, .004), capfrac=(.10, .10), y0=y - .040, y1=y + .080 if i else y + .115, nu=50, nv=7, mod=lambda th, q: .012 * (1 - q), data=D('main', laced=y, print='chest' if False else None)))
    S.append(T.wrap(PI / 2 + .95, PI / 2 - .95, 1.140, 1.440, .042, 'Jacket', 'flat', h=.006, nu=32, nv=18, dome=lambda s, v: .012, data=D('main', print='chest', line=.007, ts=1.3))); S.append(T.wrap(-PI / 2 + 1.05, -PI / 2 - 1.05, 1.060, 1.440, .042, 'Jacket', 'flat', h=.006, nu=34, nv=20, dome=lambda s, v: .010, data=D('main', print='back', line=.007, ts=1.3)))
    for i in range(6): a = PI / 2 + (i + .5) * PI / 3 - PI; q = V3(.186 * np.cos(a), .930, .134 * np.sin(a)); e = V3(-np.sin(a), 0, np.cos(a)); S.append(Sheet(lambda s, t, q=q, e=e, a=a: q + e * ((A_(s) - .5) * .150)[..., None] + np.stack([.085 * A_(t) * np.cos(a), -.230 * A_(t), .085 * A_(t) * np.sin(a)], -1), .006, 'Belt', 'plate', nu=16, nv=12, dome=lambda s, v: .010, data=D('main', laced=.90, line=.005)))
    R = [limb('RUpperArm', (.066, .070, .066, .058), tag='cloth', data=D('skin2', pat='scales')), limb('RForearm', (.062, .066, .056, .046), tag='cloth', data=D('skin2', pat='scales'))] + [limb_wrap('RUpperArm', lambda t, i=i: .088 + .010 * i + .010 * t, -1.35, 1.35, -.62 + .22 * i, -.34 + .22 * i, 'plate', h=.005, nu=22, nv=6, pv=6, flip=1, data=D('main', line=.005)) for i in (3, 2, 1, 0)] + [limb_wrap('RForearm', lambda t: .072 - .012 * t, -1.5, 1.5, -.28, .38, 'flat', h=.005, nu=20, nv=10, dome=lambda s, v: .010 * np.sin(PI * v), data=D('main', line=.005))] + [leaf(limb_pt('RForearm', 0, y, .080), limb_dir(0, -.55), (0, 0, 1), .105, .060, 'RForearm', 'a', 0, tip=.6, fin=True, nu=7, nv=7) for y in (-.12, .12)]
    R += legs('skin2', pat='scales', knee='main') + boots('boot', width=1.25, chunky=1.2, toecap='b', laces=None, cuff='trim')
    return finish(S, R)

def static_owl():               # an owl with records for eyes
    T = BODY['heavy']; H = ball(1.700, .172, .172, .138, p=2.4); g = np.random.default_rng(6)
    S = shirt(T, 'shirt', False) + opened(T, 'main', .56, .96, lapel='trim2') + tails('main', .52, .56, 1.06, .07, hem=.05, lining='trim') + badge(T) + hips('legs', 'ink', w=1.08) + neck('a')
    S += H.skin('a', owl=True)
    for s in (-1, 1): P, N = H.at(s * .074, 1.742, .004); N = nrm3(N * [.5, .5, 1]); S.append(lathe(P - N * .020, N, [(0, .002), (0, .084), (.016, .086), (.026, .080), (.028, .070), (.028, .001)], 'AvatarHead', 'record', nu=36, nv=18, side=0, data=D('paper', n=N, at=P, lab='b' if s < 0 else 'c', ts=2.2)))
    S += [horn(H.at(0, 1.722)[0] + V3(0, .0, .012), [(0, -.020, .040), (0, -.075, .042)], .030, 'c', nu=12, nv=12, tip=.06, flat=1.2)] + brow(H, .084, 1.838, .150, 26, .024, .030)
    S += pair(lambda s: [leaf((s * (.095 + .022 * i), 1.835 - .012 * i, -.015 - .02 * i), (s * (.55 + .25 * i), 1, -.05), (0, -.1, 1), .175 - .030 * i, .075, 'AvatarHead', 'a' if i % 2 == 0 else 'c2', .05, tip=.9, h=.006) for i in range(3)])
    for j, (y, r, n, L) in enumerate(((1.500, .100, 13, .13), (1.455, .128, 15, .13))): S += [leaf((r * 1.15 * np.cos(a), y, r * .85 * np.sin(a) - .006), (np.cos(a), -.55, np.sin(a)), (np.cos(a), 1.2, np.sin(a)), L, .062, 'Jacket', 'trim2' if (i + j) % 2 else 'a', -.10, nu=7, nv=7) for i, a in enumerate(2 * PI * (np.arange(n) + .5 * j) / n)]
    for j, y in enumerate((1.30, 1.21, 1.12)): S += [leaf(front(T, x, y + .035, .006), (x * .6, -1, .16), (x * 2, .1, 1), .100, .070, 'ChestPlate' if False else 'Jacket', 'trim2' if (i + j) % 2 else 'a', .02, nu=7, nv=6) for i, x in enumerate(np.linspace(-.088, .088, 4) + (.022 if j % 2 else 0))]
    R = [limb('RUpperArm', (.078, .084, .080, .070), tag='cloth', data=D('main')), limb('RForearm', (.072, .076, .066, .052), tag='cloth', data=D('main'))] + feathers('RUpperArm', 'a', ((-.34, 5, .125), (-.04, 5, .125), (.24, 5, .10)), .058, .076, (-1.25, 1.25), 'c2') + feathers('RForearm', 'a', ((-.36, 5, .115), (-.08, 5, .110), (.18, 4, .09)), .050, .066, (-1.25, 1.25), 'c2')
    R += legs('legs', None, (.100, .104, .096, .084), (.080, .084, .078, .074), pat='tiger') + boots('boot', width=1.45, chunky=1.35, toecap='c')
    return finish(S, R)

def magma_golem():              # a volcano clearing its throat
    T = BODY['heavy']; ys = np.array([1.49, 1.51, 1.56, 1.64, 1.72, 1.79, 1.850, 1.862]); w = np.array([.150, .176, .180, .160, .134, .112, .098, .080]); H = Head(ys, w, w * .82, w * .88, 2.3, 0.); H.mouth = dict(w=.250, y=1.630, s1=.006, s2=.088, glow='c'); rock = lambda th, y: .020 * (np.abs(fbm(np.stack([np.cos(th) * 1.7, y * 9, np.sin(th) * 1.7], -1), 2, 4) - .5) * 4 - .5)
    S = [T.sweep('Jacket', 'rock', nu=52, nv=34, mod=lambda th, q: .024 * (np.abs(fbm(np.stack([np.cos(th) * 1.6, q * 3.4, np.sin(th) * 1.6], -1), 2, 9) - .5) * 4 - .4), data=D('main', print='both', ts=1.3))]
    S += pads('main', (.112, .078, .108), 1.450, .228, 3, 'main', .10) + badge(T) + hips('main', 'ink', w=1.12) + neck('main', .07) + H.skin('a', relief=rock, volcano=True, deep=.030) + H.teeth(8, .048, .016, c='ink') + eye(H, .066, 1.722, .032, 'c', kind='slit', look=(-.1, 0, 1), glow=.8, sunk=.40) + brow(H, .070, 1.764, .096, 22, .028, .034, 'a')
    S += [lathe((0, 1.850, -.002), (0, 1, 0), [(0, .096), (.010, .102), (.020, .092), (.012, .076), (.012, .001)], 'AvatarHead', 'flat', nu=26, data=D('b', glow=.7))]
    for i, (a, L) in enumerate(((.4, .10), (1.5, .16), (2.3, .08), (3.6, .13), (4.6, .15), (5.6, .09))): P = H.surf(a, 1.850, .004); Q = H.surf(a, 1.850 - L * .5, .010); R_ = H.surf(a, 1.850 - L, .010); S.append(tube(polyline([P + V3(0, .012, 0), Q, R_], 2), A=interp([0, .6, 1], [.022, .016, .020]), nu=10, nv=12, part='AvatarHead', tag='flat', data=D('b', glow=.65)))
    S += flame((0, 1.850, 0), .22, .12, n=4, glow=.7) + [ellipsoid(p, r, r, r, nu=10, nv=8, part='AvatarHead', tag='flat', data=D('c', glow=.6)) for p, r in (((.115, 1.930, .03), .018), ((-.105, 1.965, -.02), .015), ((.06, 2.030, -.05), .013))]
    rk = lambda k, n: lambda th, y, q: k * (np.abs(fbm(np.stack([np.cos(th) * 1.7, y * 11, np.sin(th) * 1.7], -1) + n, 2, n) - .5) * 4 - .4)
    R = [limb('RUpperArm', (.082, .090, .086, .076), tag='rock', folds=rk(.018, 3), nv=26, data=D('main')), limb('RForearm', (.080, .096, .090, .064), tag='rock', folds=rk(.020, 5), nv=26, data=D('main'))] + [horn(limb_pt('RForearm', a, y, .085), [tuple(limb_dir(a, -.5) * .035), tuple(limb_dir(a, -.8) * .075)], .026, 'main', 'RForearm', tip=.1, nu=7, nv=5) for a, y in ((0, -.20), (.3, .06))]
    R += [limb('RThigh', (.106, .114, .108, .096), tag='rock', folds=rk(.020, 7), nu=32, nv=28, data=D('main')), limb('RShin', (.092, .102, .102, .100), tag='rock', folds=rk(.022, 9), nu=32, nv=28, data=D('main'))] + boots('boot', width=1.6, chunky=1.55, shaft=.14, toecap='main', laces=None)
    return finish(S, R)

class Facet:
    """a folded sheet: flat triangles with hard creases, each with its own share of paint"""
    def __init__(s, a, b, c, part, col_, th=.004, **k): s.a, s.b, s.c = (A_(q, float) for q in (a, b, c)); s.part, s.tag, s.side, s.sign, s.nu, s.nv, s.capfrac = part, 'facet', 0, 1, 6, 4, (0, 0); s.th = th; s.data = D(col_, crease=12., tri=True, **k); s.n = nrm3(np.cross(s.b - s.a, s.c - s.a))
    def __call__(s, U, V):      # a very flat closed lens: u runs round the rim, v from the back to the front face
        U, V = np.broadcast_arrays(A_(U, float), A_(V, float)); m = (s.a + s.b + s.c) / 3; q = np.mod(U, 1) * 3; i = np.floor(q).astype(int) % 3; f = (q - np.floor(q))[..., None]; C_ = np.stack([s.a, s.b, s.c]); rim = C_[i] * (1 - f) + C_[(i + 1) % 3] * f; k = np.minimum(1, 2 * np.minimum(V, 1 - V) * 1.0)[..., None]; k = np.where(V[..., None] < .25, V[..., None] * 4, np.where(V[..., None] > .75, (1 - V[..., None]) * 4, 1.)); off = np.clip((V - .5) * 4, -1, 1)[..., None] * s.th; return m + (rim - m) * k + s.n * off
    def disp(s, U, V): return np.zeros(np.shape(U))
def fold_mirror(tris, part): return [q for t in tris for s in (1, -1) for q in [Facet(*[V3(p[0] * s, p[1], p[2]) for p in t[0]], part, t[1], **(t[2] if len(t) > 2 else {}))]]

def paper_crane():              # a folded wolf
    T = BODY['slim']; Z = V3
    br, top, nose, chin, jaw, ear, eart, cheek, back = Z(.030, 1.790, .105), Z(.075, 1.850, .030), Z(.022, 1.640, .268), Z(0, 1.560, .180), Z(.095, 1.600, .040), Z(.135, 1.815, -.010), Z(.150, 2.045, -.030), Z(.150, 1.700, .015), Z(.060, 1.720, -.135); mid0, midn, midt = Z(0, 1.800, .110), Z(0, 1.655, .272), Z(0, 1.870, .025); nk = Z(.070, 1.520, -.060); bt = Z(0, 1.840, -.090); bk = Z(0, 1.700, -.150); nb = Z(0, 1.500, -.080)
    tris = [((mid0, br, midn), 'main'), ((br, nose, midn), 'main'), ((br, cheek, nose), 'skin2'), ((cheek, jaw, nose), 'main'), ((jaw, chin, nose), 'skin2'), ((nose, chin, midn), 'ink'), ((mid0, midt, top), 'main'), ((mid0, top, br), 'skin2'), ((br, top, cheek), 'main'), ((top, ear, cheek), 'skin2'), ((top, eart, ear), 'main'), ((Z(.092, 1.862, .026), Z(.146, 2.000, -.018), Z(.128, 1.835, .004)), 'a'), ((top, Z(.098, 1.85, -.05), eart), 'skin2'), ((ear, eart, Z(.098, 1.85, -.05)), 'main'), ((midt, bt, Z(.098, 1.85, -.05)), 'main'), ((midt, Z(.098, 1.85, -.05), top), 'skin2'), ((Z(.098, 1.85, -.05), bt, back), 'main'), ((ear, Z(.098, 1.85, -.05), back), 'skin2'), ((ear, back, cheek), 'main'), ((cheek, back, jaw), 'skin2'), ((back, nk, jaw), 'main'), ((bt, bk, back), 'skin2'), ((back, bk, nb), 'main'), ((back, nb, nk), 'skin2'), ((jaw, nk, chin), 'main'), ((br + Z(.012, -.018, .010), Z(.112, 1.755, .062), Z(.062, 1.728, .118)), 'b', dict(glow=.8)), ((mid0 + Z(0, .01, .006), br + Z(-.008, .004, .006), Z(0, 1.715, .212)), 'a')]
    S = neck('ink', .052) + fold_mirror(tris, 'AvatarHead') + pair(lambda s: cone(V3(s * .040, 1.612, .200), V3(s * .038, 1.556, .216), .012, .001, nu=5, nv=2, part='AvatarHead', tag='flat', data=D('paper', tooth=True, crease=10.)))
    S += shirt(T, 'shirt', False) + badge(T) + hips('legs', 'trim2')
    J = T; f = lambda th, y, o: J.surf(th, y, o); rows = [(1.475, .030), (1.36, .046), (1.23, .034), (1.09, .050), (.955, .046)]; n = 10
    for i in range(len(rows) - 1):
        for k in range(n):
            g0, g1 = PI / 2 + .30, PI / 2 - .30 + 2 * PI; a0, a1 = g0 + (g1 - g0) * k / n, g0 + (g1 - g0) * (k + 1) / n; (ya, oa), (yb, ob) = rows[i], rows[i + 1]; p = [f(a0, ya, oa), f(a1, ya, oa), f(a0, yb, ob), f(a1, yb, ob)]; am = (a0 + a1) / 2; q = f(am, (ya + yb) / 2, max(oa, ob) + .014)
            S += [Facet(p[0], q, p[1], 'Jacket', 'main'), Facet(p[1], q, p[3], 'Jacket', 'skin2'), Facet(p[3], q, p[2], 'Jacket', 'main'), Facet(p[2], q, p[0], 'Jacket', 'skin2')] if False else [Facet(p[0], p[2], p[1], 'Jacket', 'main' if (i + k) % 2 else 'skin2', print='back'), Facet(p[1], p[2], p[3], 'Jacket', 'skin2' if (i + k) % 2 else 'main', print='back')]
    S += fold_mirror([((Z(.040, 1.475, .108), Z(.150, 1.590, .02), Z(.105, 1.430, .125)), 'a'), ((Z(.105, 1.430, .125), Z(.150, 1.590, .02), Z(.200, 1.450, .02)), 'main'), ((Z(.200, 1.450, .02), Z(.150, 1.590, .02), Z(.120, 1.470, -.115)), 'skin2'), ((Z(.13, 1.47, -.02), Z(.330, 1.560, -.03), Z(.205, 1.40, .075)), 'main'), ((Z(.13, 1.47, -.02), Z(.215, 1.40, -.105), Z(.330, 1.560, -.03)), 'a')], 'Jacket')
    S += fold_mirror([((Z(.02, .945, -.135), Z(.175, .945, -.075), Z(.130, .560, -.230)), 'main'), ((Z(.02, .945, -.137), Z(.130, .560, -.232), Z(.010, .640, -.170)), 'a'), ((Z(.150, .945, .090), Z(.200, .945, -.020), Z(.215, .700, .040)), 'skin2')], 'Belt')
    R = arms('main', cuff=None, up=(.060, .064, .058, .054), lo=(.056, .058, .050, .044), f=.004)
    for part, r in (('RForearm', .066),):
        for y in (-.34, -.06, .22): p = lambda a, yy, rr: limb_pt(part, a, yy, rr); R += [Facet(p(-.8, y, r), p(.8, y, r), p(0, y - .26, r + .070), part, 'main'), Facet(p(.8, y, r), p(-.8, y, r), p(0, y + .22, r + .004), part, 'a')]
    R += legs('legs', pat='checker', th=(.084, .088, .080, .070), sh=(.068, .070, .062, .056))
    for y in (-.36, .02): p = lambda a, yy, rr: limb_pt('RShin', a, yy, rr); R += [Facet(p(.5, y, .080), p(2.6, y, .080), p(PI / 2, y - .13, .112), 'RShin', 'main'), Facet(p(2.6, y, .080), p(.5, y, .080), p(PI / 2, y + .26, .076), 'RShin', 'skin2')]
    R += boots('boot', width=1.15, chunky=1.05, toe=.015, toecap='main')
    return finish(S, R)

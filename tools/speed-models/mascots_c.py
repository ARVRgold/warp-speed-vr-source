"""Mascots 24 to 30, in the place of the 0.2 outfits: iguana, vampire bat, sheet ghost, bomb, shark, hare, bull. New players start in the first."""
from mascot_kit import *
Z = V3

def ear(path, W, tag_c, h=.010, dz=0., part='AvatarHead', face=-1, **k):
    """a long ear along a bent path, its face to the front"""
    f = polyline([A_(p, float) + V3(0, 0, dz) for p in path], 2); prof = lambda t: np.sin(PI * np.clip(.20 + .80 * np.clip(t, 0, 1) ** 1.1, 0, 1)) ** .62 + .02
    def mid(s, t):
        t = A_(t, float); q = np.clip(t, .001, .999); T = nrm3(f(np.clip(q + .02, 0, 1)) - f(np.clip(q - .02, 0, 1))); E = nrm3(np.cross(T, np.broadcast_to(V3(0, .0, 1), T.shape))); return f(q) + E * ((A_(s) - .5) * W * prof(t))[..., None] + V3(0, 0, 1) * (.35 * W * (2 * A_(s) - 1) ** 2 * prof(t))[..., None]
    k.setdefault('line', .0035); return Sheet(mid, h, part, 'flat', nu=14, nv=22, flip=face, data=D(tag_c, two=False, outward=False, **k))

def volt_mohawk():              # an iguana with a mohawk
    T = BODY['mid']; H = Head([1.500, 1.525, 1.58, 1.64, 1.70, 1.76, 1.815, 1.845], [.070, .122, .160, .164, .146, .130, .100, .03], [.090, .150, .186, .182, .150, .120, .088, .03], [.06, .09, .112, .122, .126, .118, .090, .03], 2.2, 0.); H.mouth = dict(w=.236, y=1.640, s1=.006, s2=.062)
    S = shirt(T, 'shirt') + opened(T, 'main', .46, 1.0, .018, lapel='trim2') + collar('main', .080, (.088, .130), .72) + pads('main', spikes=4, L=.075) + badge(T) + hips('legs', 'ink') + neck('a', .056)
    S += H.skin('a', iguana=True) + H.teeth(9, .032, .0115) + eye(H, .070, 1.752, .045, kind='slit', look=(-.12, 0, 1), sunk=.18, glow=.3) + brow(H, .074, 1.802, .108, 20, .026, .026)
    S += pair(lambda s: ellipsoid(H.surf(PI / 2 - s * 1.16, 1.588, -.004), .012, .034, .036, axis=(0, 1, 0), e1=nrm3(V3(1, 0, -s * .45)), nu=18, nv=12, part='AvatarHead', tag='flat', data=D('c', disc=H.surf(PI / 2 - s * 1.16, 1.588, 0))))
    S += pair(lambda s: ellipsoid(H.at(s * .026, 1.678)[0], .010, .007, .008, nu=8, nv=6, part='AvatarHead', tag='flat', data=D('ink'))); P, N = H.at(.034, 1.668, .004); S.append(tube(lambda t: P + np.stack([.014 * np.sin(2 * PI * A_(t)), -.010 + .014 * np.cos(2 * PI * A_(t)), 0 * A_(t) + .004], -1), A=.0032, ring=True, ref=(0, 0, 1), nu=6, nv=18, part='AvatarHead', tag='flat', data=D('metal', metal=1.)))
    for i in range(9):          # the mohawk: three fat spikes wide enough to be seen from the front
        t = i / 8; y, z = 1.835 + .020 * np.sin(PI * t) - .115 * max(0, t - .45) ** 1.3 * 2, .085 - .235 * t; L = .15 + .13 * np.sin(PI * (.18 + .62 * t)); lean = (-1) ** i * .045
        S.append(horn((lean * .35, y - .02, z), [(lean * .5, L * .5, -.012 - .05 * t), (lean * (1.1 if i % 3 else -.2), L, -.03 - .13 * t)], .040, 'b', flat=.62, nu=9, nv=12, tip=.06, tips=True))
    S.append(leaf((0, 1.552, .118), (0, -1, .34), (1, 0, 0), .115, .110, 'AvatarHead', 'b', 0, tip=.55, h=.006))
    S += tail([(0, .90, -.12), (.01, .80, -.23), (.05, .62, -.32), (.04, .42, -.38), (-.08, .28, -.42), (-.20, .27, -.40), (-.27, .36, -.36)], (.078, .070, .056, .042, .030, .020, .006), 'a', scales=True)
    for i in range(7): t = i / 6; p = V3(.05 * np.sin(PI * t), .845 - .50 * t, -.255 - .19 * t); S.append(horn(p, [(0, .045, -.045), (0, .068, -.090)], .024 - .010 * t, 'b', 'Belt', nu=8, nv=6, tip=.08))
    R = [limb('RUpperArm', (.070, .076, .074, .070), tag='cloth', folds=lambda th, y, q: .007 * fold(th, y, 8, 1.4, 2), data=D('main')), ring('RUpperArm', .30, .076, 'b', .012, .004), limb('RForearm', (.060, .066, .054, .046), tag='cloth', data=D('a', scales=True)), limb_wrap('RForearm', lambda t: .062 - .006 * t, 0, 2 * PI, .06, .40, 'flat', h=.006, nu=24, nv=8, pv=7, flip=1, data=D('ink', line=0.))] + [spike(limb_pt('RForearm', a, .20, .062), limb_dir(a), .036, .013, 'RForearm', 'flat', nu=7, data=D('metal', metal=1.)) for a in np.arange(6) * PI / 3]
    R += legs('legs', pat='plaid', knee='ink') + boots('boot', width=1.35, chunky=1.35, shaft=.18, toecap='a', laces='b')
    return finish(S, R)

def crimson_reaper():           # a vampire bat in a skeleton suit
    T = BODY['slim']; H = ball(1.690, .158, .146, .134, p=2.2, shape=lambda t: .94 + .12 * t); H.mouth = dict(w=.140, y=1.646, s1=.004, s2=.040)
    S = closed(T, 'main', .93, back='only') + collar('main', .165, (.092, .205), .80, rag=.22, inside='trim') + badge(T) + hips('legs', 'trim') + neck('a', .050)
    for i, y in enumerate((1.385, 1.325, 1.265, 1.205, 1.150)):
        for s in (-1, 1): S.append(tube(polyline([front(T, s * x, y - .10 * x + .20 * x * x * 4, .017) for x in (.014, .06, .10, .135 - .012 * i)], 1), A=interp([0, 1], [.0125, .008]), Bp=.006, ref=(0, 0, 1), nu=8, nv=12, part='Jacket', tag='flat', data=D('paper')))
    S.append(tube(polyline([front(T, 0, y, .016) for y in (1.415, 1.30, 1.18, 1.08)], 1), A=.013, Bp=.007, ref=(0, 0, 1), nu=8, nv=14, part='Jacket', tag='flat', data=D('paper')))
    S += H.skin('a', bat=True) + H.teeth(6, .018, .009, low=True) + pair(lambda s: cone(H.at(s * .040, 1.640)[0], H.at(s * .040, 1.640)[0] + V3(-s * .004, -.066, .020), .0125, .001, nu=9, nv=5, part='AvatarHead', tag='flat', data=D('paper', tooth=True)))
    S += eye(H, .060, 1.728, .036, 'b', kind='slit', look=(-.12, 0, 1), sunk=.25, glow=.6) + brow(H, .064, 1.772, .092, 22)
    S += pair(lambda s: [ear([(s * .070, 1.775, -.010), (s * .125, 1.88, -.012), (s * .160, 1.99, -.02), (s * .150, 2.09, -.03)], .165, 'a', .011), ear([(s * .083, 1.805, -.0), (s * .125, 1.885, -.002), (s * .152, 1.975, -.010), (s * .147, 2.045, -.018)], .100, 'c', .007, .010, face=1, line=0.)])
    N = H.at(0, 1.690)[0]; S += [leaf(N + V3(0, -.022, .006), (0, 1, .12), (0, 0, 1), .078, .058, 'AvatarHead', 'c', .0, tip=.7, h=.009)] + pair(lambda s: ellipsoid(N + V3(s * .011, -.012, .016), .0065, .009, .006, nu=8, nv=6, part='AvatarHead', tag='flat', data=D('ink')))
    S += pair(lambda s: [horn(V3(s * (.128 - .008 * i), 1.655 - .034 * i, .010), [(s * .034, -.022, -.004), (s * .058, -.056, -.014)], .030, 'a', tip=.05, nu=6, nv=6, flat=.7) for i in range(3)])
    def wing(s):                # half folded, three fingers, scalloped edge
        def mid(a, t): ang = 1.12 - 1.95 * a; R = (.50 - .15 * np.abs(np.sin(3 * PI * a)) ** .8 + .05 * np.cos(PI * a)) * A_(t); return np.stack([s * (.035 + R * np.cos(ang)), 1.34 + R * np.sin(ang), -.150 - .13 * A_(t) ** 1.3 + .018 * np.cos(6 * PI * a) * A_(t)], -1)
        return Sheet(mid, .005, 'Jacket', 'wing', nu=40, nv=18, data=D('main', two=True, inside='a', batwing=True, line=.007, ts=1.1))
    S += [wing(s) for s in (-1, 1)] + pair(lambda s: horn((s * .30, 1.80, -.255), [(s * .02, .045, .01), (s * .0, .085, .03)], .014, 'paper', 'Jacket', nu=7, nv=6, tip=.1))
    S += tails('main', .60, .60, .98, .05, hem=.26, lining='trim')
    R = arms('main', cuff=None, pat='bones', up=(.062, .066, .060, .054), lo=(.058, .062, .050, .044)) + [ring('RForearm', .40, .056, 'trim', .016, .006)] + legs('legs', pat='bones', th=(.084, .088, .078, .068), sh=(.066, .068, .060, .056)) + boots('boot', width=1.15, chunky=1.15, shaft=.18, toecap='trim')
    return finish(S, R)

def turbo_ghost():              # a sheet that got a speeding ticket
    T = BODY['slim']; H = ball(1.700, .178, .150, .150, p=2.3, shape=lambda t: 1.06 - .10 * t); H.e = 2.
    fold2 = lambda k, n, seed: lambda s, t: k * np.clip(t, 0, 1) * (pleat(s, t, n, seed) - .5)
    S = closed(T, 'main', .90, off=.020, sheet=True) + badge(T, 'c') + hips('main', 'trim')
    S += H.skin('main', sheet=True, relief=lambda th, y: .004 * fold(th, y, 5, 1.2, 3)) + [Sheet(lambda s, t: np.stack([(.140 + .085 * t) * np.cos(2 * PI * s), 1.600 - .150 * t, (.138 + .030 * t) * np.sin(2 * PI * s)], -1), .006, 'AvatarHead', 'cloth', t1=ragged(17, .22, 4), relief=fold2(.030, 11, 5), nu=64, nv=12, data=D('main', sheet=True, line=.005))]
    S.append(strap(lambda t: H.surf(2 * PI * t, 1.748 + 0 * t, .006), radial, .022, .008, 'AvatarHead', 'flat', ring=True, nu=8, nv=48, data=D('ink')))
    S += pair(lambda s: ellipsoid(H.at(s * .064, 1.748, .012)[0], .062, .050, .024, nu=26, nv=14, ex=2.6, axis=(0, 1, 0), part='AvatarHead', tag='lens', data=D('b', ts=2.2))) + pair(lambda s: tube(lambda t: H.at(s * .064, 1.748, .018)[0] + np.stack([.062 * np.cos(2 * PI * A_(t)), .050 * np.sin(2 * PI * A_(t)), -.10 * np.abs(.062 * np.cos(2 * PI * A_(t)) + s * .02)], -1), A=.0085, ring=True, ref=(0, 0, 1), nu=8, nv=28, part='AvatarHead', tag='flat', data=D('ink')))
    M = H.at(0, 1.628)[0]; S += [ellipsoid(M - V3(0, 0, .006), .052, .044, .016, nu=20, nv=12, part='AvatarHead', tag='flat', data=D('ink')), strap([M + V3(0, .010, -.006), M + V3(0, -.012, .020), M + V3(0, -.052, .034), M + V3(0, -.098, .026)], lambda P: np.broadcast_to(V3(0, .25, 1), P.shape), .027, .010, 'AvatarHead', 'tongue', nu=10, nv=18, data=D('c'))]
    S += tails('main', .46, .10, 1.04, .085, n=1, hem=.20, lining='trim', sheet=True)
    R = [limb('RUpperArm', (.070, .076, .078, .080), tag='cloth', folds=lambda th, y, q: .007 * fold(th, y, 6, 1.4, 1), data=D('main')), limb('RForearm', (.080, .084, .086, .084), tag='cloth', folds=lambda th, y, q: .008 * fold(th, y, 6, 1.2, 2), data=D('main')), Sheet(lambda s, t: np.stack([(.084 + .018 * A_(t)) * np.cos(2 * PI * A_(s)), LIMB['Forearm'][1] * (.30 + .24 * A_(t)), (.084 + .018 * A_(t)) * np.sin(2 * PI * A_(s))], -1), .005, 'RForearm', 'cloth', t1=ragged(11, .45, 8), nu=34, nv=8, data=D('main', two=True, inside='trim', line=.004))]
    R += legs('legs', pat='bolts') + boots('boot', width=1.40, chunky=1.35, toe=.012, toecap='paper', laces='b', s=.024) + flame((.13, .085, -.085), .19, .075, 'RBoot', 'fire', (0, .25, -1), n=3, glow=.7)
    return finish(S, R)

def riot_spark():               # a bomb in a good mood, dressed for a ska show
    T = BODY['mid']; H = ball(1.700, .172, .172, .168, p=2.); H.mouth = dict(w=.230, y=1.682, s1=.002, s2=.080)
    S = shirt(T, 'shirt', False) + opened(T, 'main', .42, .90, .018, lapel='ink', zipper=False) + collar('shirt', .038, (.070, .092), .32, y=1.462) + badge(T, 'b', .098, 1.345) + hips('legs', 'ink') + neck('bomb', .058)
    S += [box(front(T, 0, 1.446, .024), (.034, .020, .040), rot((0, 0, 1), 0), 'Jacket', 'flat', ex=4, nu=10, nv=6, data=D('b')), strap([front(T, 0, 1.44, .020), front(T, .004, 1.34, .026), front(T, -.002, 1.22, .024), front(T, .004, 1.10, .022)], lambda P: np.broadcast_to(V3(0, 0, 1), P.shape), .021, .005, 'Jacket', 'flat', nv=20, nu=8, data=D('b'))]
    S += [leaf(front(T, .118 + .012 * i, 1.300, .030), (.10 - .25 * i, 1, .1), (.5, 0, 1), .070, .040, 'Jacket', 'b' if i else 'paper', 0, tip=.8, nu=7, nv=6) for i in (0, 1)] + [box(front(T, s * .125, 1.02, .032), (.095, .008, .030), np.stack([nrm3(V3(1, 0, -s * .75)), nrm3(V3(s * .75, 0, 1)), V3(0, 1, 0)], 1), 'Jacket', 'flat', ex=6, nu=10, nv=6, data=D('ink')) for s in (-1, 1)]
    S += H.skin('bomb', bomb=True, deep=.026, nu=64) + H.teeth(9, .046, .0145) + eye(H, .066, 1.756, .050, look=(-.16, -.02, 1), sunk=.18) + brow(H, .070, 1.812, .116, 20, .028, .030, 'a')
    S += [lathe((.012, 1.855, 0), nrm3(V3(.10, 1, 0)), [(-.02, .058), (.0, .064), (.034, .062), (.040, .052), (.040, .001)], 'AvatarHead', 'flat', nu=26, data=D('cap', metal=.6)), tube(polyline([(.016, 1.880, 0), (.020, 1.945, .004), (.060, 1.985, .008), (.120, 1.985, .012), (.150, 1.940, .016)], 3), A=.0105, nu=9, nv=30, part='AvatarHead', tag='fuse', data=D('rope'))]
    q = V3(.155, 1.925, .016); S.append(ellipsoid(q, .024, .024, .024, nu=14, nv=10, part='AvatarHead', tag='flat', data=D('paper', glow=1.)))
    for i in range(12): a = 2 * PI * i / 12; d = nrm3(V3(np.cos(a), np.sin(a), .55 * (-1) ** i)); S.append(cone(q + d * .012, q + d * (.082 if i % 2 == 0 else .054), .014, .001, nu=6, nv=3, part='AvatarHead', tag='flat', data=D('b' if i % 2 == 0 else 'c', glow=.9)))
    R = arms('main', cuff='shirt', cw=.16, cr=.056) + [ring('RUpperArm', y, .072, 'ink', .008, .003) for y in (.10, .22)] + legs('legs', pat='checker', th=(.088, .092, .082, .070), sh=(.070, .072, .064, .060)) + boots('boot', width=1.25, chunky=1.15, shaft=.10, s=.036, toecap='paper', laces='a')
    return finish(S, R)

def nitro_fang():               # a shark with two bottles of nitro
    T = BODY['heavy']; H = Head([1.500, 1.525, 1.575, 1.630, 1.685, 1.740, 1.795, 1.835, 1.855], [.066, .110, .142, .156, .158, .146, .116, .072, .02], [.070, .112, .134, .146, .222, .236, .160, .080, .02], [.06, .09, .118, .132, .136, .128, .102, .066, .02], 2.1, 0.); H.mouth = dict(w=.250, y=1.606, s1=-.044, s2=.044, glow=None)
    S = shirt(T, 'shirt', True) + opened(T, 'main', .50, .96, .020, lapel=None) + collar('trim', .045, (.094, .112), .55) + badge(T) + hips('legs', 'trim2', w=1.12) + neck('c', .066)
    S += H.skin('a', shark=True, deep=.030, nu=64, nv=54) + H.teeth(10, .046, .0140, big=(1., .7), lean=.05) + pair(lambda s: ellipsoid(H.surf(PI / 2 - s * .72, 1.728, -.006), .026, .026, .026, nu=18, nv=12, part='AvatarHead', tag='flat', data=D('paper'))) + pair(lambda s: ellipsoid(H.surf(PI / 2 - s * .70, 1.728, .010), .015, .015, .015, nu=12, nv=8, part='AvatarHead', tag='flat', data=D('ink')))
    for s in (-1, 1):
        a = PI / 2 - s * .74; P = H.surf(a, 1.768, .008); N = nrm3(V3(np.cos(a), .35, np.sin(a))); X = nrm3(np.cross(V3(0, 1, 0), N)); X = nrm3(X * np.cos(.42) + np.cross(N, X) * np.sin(.42) * s); S.append(box(P, (.024, .024, .092), np.stack([np.cross(N, X), N, X], 1), 'AvatarHead', 'flat', ex=5., nu=10, nv=8, data=D('ink')))
    S += pair(lambda s: ellipsoid(H.at(s * .034, 1.742, -.001)[0], .009, .006, .006, nu=8, nv=6, part='AvatarHead', tag='flat', data=D('ink')))
    S.append(Sheet(lambda s, t: np.stack([0 * s, 1.800 + .225 * A_(t) - .03 * (1 - A_(s)) * (1 - A_(t)), .070 - .215 * (1 - A_(s)) * np.clip(1 - A_(t), 0, 1) ** 1.15 - .165 * np.clip(A_(t), 0, 1) ** 1.35], -1), lambda v: .016 * (1 - .75 * v) + .002, 'AvatarHead', 'flat', nu=16, nv=14, data=D('a', line=0.)))
    S += pair(lambda s: leaf((s * .140, 1.625, -.035), (s * 1., -.10, -.55), (0, 1, .2), .175, .105, 'AvatarHead', 'a', 0, tip=.55, h=.007))
    S += tail([(0, .90, -.13), (0, .78, -.25), (0, .62, -.34), (0, .50, -.42)], (.095, .076, .050, .024), 'a') + [Sheet(lambda s, t, k=k: np.stack([0 * s, .505 + k * .195 * A_(t) + .02 * A_(s), -.400 - .115 * A_(t) - (.075 * (1 - A_(t)) + .015) * A_(s)], -1), lambda v: .012 * (1 - .7 * v) + .002, 'Belt', 'flat', nu=12, nv=10, data=D('a', line=0.)) for k in (1, -1)]
    S += [q for s in (-1, 1) for q in (lathe((s * .074, 1.075, -.205), (0, 1, 0), [(0, .002), (.004, .040), (.020, .058), (.235, .058), (.262, .044), (.275, .022), (.300, .020), (.302, .030), (.322, .030), (.324, .001)], 'Jacket', 'tank', nu=22, nv=30, data=D('tank')),)] + [strap([V3(-.165, y, -.150), V3(-.135, y, -.262), V3(0, y, -.232), V3(.135, y, -.262), V3(.165, y, -.150)], lambda P: P * [1, 0, 1] + [0, 0, .05], .015, .005, 'Jacket', 'flat', nu=8, nv=34, data=D('ink')) for y in (1.135, 1.275)] + [tube(polyline([(-.074, 1.392, -.205), (-.02, 1.47, -.20), (.09, 1.50, -.13), T.surf(.45, 1.485, .03)], 2), A=.010, nu=8, nv=22, part='Jacket', tag='flat', data=D('trim2'))]
    R = arms('trim', cuff='main', cr=.068, up=(.080, .086, .080, .070), lo=(.074, .078, .066, .054)) + [ring('RForearm', y, .069, 'paper', .006, .007) for y in (.18, .34)] + [leaf(limb_pt('RForearm', 0, -.05, .064), limb_dir(0, -.6), (0, 0, 1), .130, .085, 'RForearm', 'a', 0, tip=.55, h=.006)]
    R += legs('legs', None, (.106, .110, .102, .090), (.088, .092, .084, .078), knee='tank', kr=.100) + boots('boot', width=1.5, chunky=1.4, toecap='paper', laces='paper')
    return finish(S, R)

def ash_drifter():              # a hare that has seen things
    T = BODY['slim']; H = Head([1.490, 1.515, 1.57, 1.635, 1.70, 1.76, 1.815, 1.845], [.050, .086, .120, .134, .132, .118, .088, .03], [.070, .108, .130, .128, .120, .110, .082, .03], [.05, .08, .110, .126, .128, .118, .090, .03], 2.2, 0.)
    S = shirt(T, 'shirt', False) + badge(T, 'accent', .060, 1.405) + hips('legs', 'trim2') + neck('a', .048)
    def pon(s, t): a = 2 * PI * A_(s); n = np.sin(a); q = np.clip(A_(t), 0, 1.2); drop = .43 - .19 * np.abs(np.cos(a)) ** 1.6; return np.stack([(.088 + .215 * q ** .62) * np.cos(a), 1.500 - .012 * q - drop * q ** 1.45, (.084 + .130 * q ** .75) * n - .006], -1)
    S.append(Sheet(pon, .006, 'Jacket', 'cloth', t1=lambda s: 1 - .055 * (np.mod(A_(s) * 44, 1) < .5), relief=lambda s, t: .024 * np.clip(t, 0, 1) * (pleat(s, t, 9, 6) - .5), nu=88, nv=26, data=D('main', two=True, inside='wood', poncho=True, print='both', line=.0, ts=1.25)))
    S.append(tube(lambda t: V3(0, 1.500, -.006) + np.stack([.104 * np.cos(2 * PI * A_(t)), .010 * np.sin(4 * PI * A_(t)), .098 * np.sin(2 * PI * A_(t))], -1), A=.030, Bp=.026, ring=True, nu=12, nv=36, part='Jacket', tag='cloth', mod=lambda th, q: .007 * fold(th, q * .5, 7, 1.6, 4), data=D('trim')))
    S += [leaf((-.085, 1.480, .095), (-.35, -1, .30), (0, .2, 1), .20, .085, 'Jacket', 'trim', -.10, tip=1.2, h=.006), leaf((-.055, 1.475, .110), (.05, -1, .28), (0, .2, 1), .16, .075, 'Jacket', 'trim', -.10, tip=1.2, h=.006)]
    S += H.skin('a', hare=True) + eye(H, .058, 1.735, .040, look=(-.10, -.02, 1), both=False, sunk=.22) + brow(H, .062, 1.788, .094, -4, both=False)
    P, N = H.at(-.058, 1.735, .004); e = nrm3(np.cross([0, 1., 0], N)); u = np.cross(N, e); S += [tube(polyline([P + (e * a + u * b) * .036, P + N * .004, P - (e * a + u * b) * .036], 1), A=.0080, nu=8, nv=10, part='AvatarHead', tag='flat', data=D('ink')) for a, b in ((1, 1), (1, -1))]
    S += pair(lambda s: ellipsoid(H.at(s * .036, 1.612, -.008)[0], .050, .038, .036, nu=20, nv=14, part='AvatarHead', tag='flat', data=D('fur'))) + [ellipsoid(H.at(0, 1.658, .012)[0], .026, .019, .020, nu=16, nv=12, part='AvatarHead', tag='flat', data=D('b')), ellipsoid(H.at(0, 1.572, -.010)[0], .045, .026, .030, nu=18, nv=12, part='AvatarHead', tag='flat', data=D('throat'))]
    S += [box(H.at(s * .0145, 1.568, .006)[0] + V3(0, 0, .002), (.026, .016, .056), np.stack([V3(1, 0, 0), V3(0, .06, 1), V3(0, -1, .06)], 1), 'AvatarHead', 'flat', ex=5, nu=10, nv=8, data=D('paper', tooth=True)) for s in (-1, 1)]
    S += pair(lambda s: [tube(polyline([H.at(s * .060, 1.622 - .014 * i, .020)[0], H.at(s * .060, 1.622 - .014 * i, .020)[0] + V3(s * .075, .020 - .022 * i, -.01), H.at(s * .060, 1.622 - .014 * i, .020)[0] + V3(s * .130, .010 - .040 * i, -.035)], 1), A=.0026, nu=5, nv=9, part='AvatarHead', tag='flat', data=D('ink')) for i in range(3)])
    up = [(-.052, 1.800, -.015), (-.080, 1.93, -.022), (-.095, 2.06, -.040), (-.080, 2.16, -.060)]; dn = [(.052, 1.800, -.015), (.075, 1.92, -.018), (.120, 2.02, -.010), (.200, 2.02, .012), (.255, 1.935, .030)]
    for pth, W in ((up, .118), (dn, .112)): q = [A_(p, float) for p in pth]; S += [ear(q, W, 'a', .011), ear([q[0] * .7 + q[1] * .3] + q[1:-1] + [q[-1] * .72 + q[-2] * .28], W * .60, 'b', .006, .012, face=1, line=0.)]
    R = arms('shirt', cuff='trim2', pat='stripes', cw=.30) + legs('legs', None, (.090, .096, .088, .076), (.072, .076, .068, .060)) + boots('boot', width=1.15, chunky=1.05, shaft=.24, toe=.030, heel=.030, toecap='main', laces=None, cuff='trim2')
    for q in R:
        if getattr(q, 'part', '') == 'RThigh': q.data = dict(q.data, patch=True)
    R.append(ellipsoid((.13, .30, -.075), .030, .030, .012, nu=12, nv=8, part='RBoot', tag='flat', data=D('metal', metal=1.)))
    return finish(S, R)

def oxblood_ace():              # a bull with a pilot's license
    T = BODY['heavy']; H = Head([1.490, 1.515, 1.57, 1.63, 1.70, 1.765, 1.820, 1.850], [.060, .100, .112, .118, .142, .150, .120, .03], [.080, .150, .176, .166, .136, .122, .094, .03], [.06, .09, .110, .124, .136, .134, .104, .03], 2.3, 0.); g = np.random.default_rng(7)
    S = shirt(T, 'shirt') + opened(T, 'main', .48, .95, .020, lapel='fur', zipper=True) + badge(T) + hips('legs', 'trim2', w=1.12) + neck('a', .070)
    S += H.skin('a', bull=True) + eye(H, .066, 1.722, .036, kind='slit', look=(-.12, 0, 1), sunk=.25, glow=.3) + brow(H, .070, 1.762, .096, 22, .026, .028)
    m = V3(0, 1.588, .152); S += [ellipsoid(m, .104, .070, .072, nu=30, nv=20, ex=2.4, part='AvatarHead', tag='flat', data=D('c', muzzle=True, ts=1.6))] + pair(lambda s: ellipsoid(m + V3(s * .045, .022, .064), .019, .015, .014, axis=nrm3(V3(s * .3, 1, 0)), nu=14, nv=10, part='AvatarHead', tag='flat', data=D('ink'))) + [tube(lambda t: m + V3(0, -.026, .078) + np.stack([.034 * np.cos(2 * PI * A_(t)), -.010 + .036 * np.sin(2 * PI * A_(t)), .006 * np.sin(2 * PI * A_(t))], -1), A=.0078, ring=True, ref=(0, 0, 1), nu=10, nv=28, part='AvatarHead', tag='flat', data=D('b', metal=.5))]
    S += pair(lambda s: horn(V3(s * .112, 1.792, -.015), [(s * .100, -.012, .010), (s * .180, .040, .035), (s * .200, .130, .050), (s * .170, .210, .045)], .050, 'paper', nu=14, nv=24, tip=.07, rings=True)) + pair(lambda s: leaf((s * .130, 1.728, -.030), (s, -.18, -.12), (0, .15, 1), .150, .085, 'AvatarHead', 'a', -.05, tip=.62, h=.010))
    S += [strap(lambda t: H.surf(2 * PI * t, 1.806 + 0 * t, .006), radial, .013, .006, 'AvatarHead', 'flat', ring=True, nu=8, nv=44, data=D('ink'))]
    for s in (-1, 1): P, N = H.at(s * .052, 1.806, .004); N = nrm3(N * [.7, .4, 1]); S += [lathe(P, N, [(0, .002), (0, .044), (.018, .046), (.024, .040), (.022, .034), (.016, .032), (.018, .001)], 'AvatarHead', 'flat', nu=24, nv=18, data=D('metal', metal=1.)), lathe(P + N * .017, N, [(0, .031), (.004, .026), (.006, .001)], 'AvatarHead', 'flat', nu=20, data=D('b', glow=.45))]
    S += [horn((x, 1.838, .02 - .4 * abs(x)), [(x * .4, .035, .035), (x * .9, .050, .085)], .026, 'ink', nu=7, nv=7, tip=.06, flat=.7) for x in (-.05, -.022, .006, .034, .058)]
    S.append(tube(lambda t: V3(0, 1.482, -.008) + np.stack([.136 * np.cos(2 * PI * A_(t)), .016 * np.sin(2 * PI * A_(t)) ** 2, .112 * np.sin(2 * PI * A_(t))], -1), A=.052, Bp=.040, ring=True, nu=18, nv=54, part='Jacket', tag='cloth', mod=lambda th, q: .016 * np.abs(np.sin(q * PI * 13 + 1.5 * np.sin(th))) * np.abs(np.cos(th * 1.5)) ** .5, data=D('fur')))
    S += [leaf((.075, 1.490, -.120), d, n, L, .135, 'Jacket', 'trim', k, tip=1.35, h=.005, nu=10, nv=16) for d, n, L, k in (((.80, -.10, -.62), (.1, .35, -1), .44, .16), ((.50, -.62, -.55), (0, .3, -1), .36, -.10))] + [strap(lambda t: T.surf(2 * PI * t, .985 + 0 * t, .030), radial, .034, .012, 'Jacket', 'cloth', ring=True, nu=10, nv=46, data=D('fur'))]
    S += tails('kilt', .66, .12, 1.10, .055, hem=.05, lining='ink', pat='plaid')
    R = arms('main', cuff='fur', cr=.076, cw=.26, up=(.082, .088, .082, .072), lo=(.076, .080, .068, .056)) + [ring('RUpperArm', .10, .087, 'trim', .012, .004)] + legs('a', None, (.104, .108, .098, .084), (.084, .090, .082, .076)) + [limb_wrap('RShin', lambda t: .090 - .006 * t, 0, 2 * PI, -.20, .46, 'flat', h=.006, nu=26, nv=12, pv=8, flip=1, data=D('fur', line=.003)), ring('RShin', -.18, .095, 'trim', .014, .007)] + boots('boot', width=1.5, chunky=1.45, shaft=.14, toecap='metal', laces='paper')
    return finish(S, R)

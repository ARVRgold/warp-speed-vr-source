"""Mascots 0 to 11: match, furnace, letter, rooster, eye, wasp, dragon, sparrow, candle skull, flytrap, robot, yeti."""
from mascot_kit import *

def cinder_scout():             # a struck match in a stolen biker jacket
    T = BODY['slim']; H = ball(1.700, .165, .128, .128, p=2.3, shape=lambda t: 1.12 - .42 * t ** 2.2); H.mouth = dict(w=.150, y=1.690, s1=.012, s2=.066)
    S = shirt(T, 'paper') + opened(T, 'main', .46, 1.02, lapel='trim2') + collar('main', .075, (.085, .120), .75) + pads('main', spikes=3) + badge(T) + hips('legs', 'trim2')
    S += [Loft([1.40, 1.46, 1.56], [.050, .046, .050], [.048, .044, .048], [.050, .046, .050], 5., -.006).sweep('AvatarHead', 'flat', nu=20, nv=8, data=D('wood', pat='wood'))]
    S += H.skin('a') + H.teeth(6, .034, .012) + eye(H, .052, 1.752, .034, look=(-.10, 0, 1)) + brow(H, .054, 1.795, .072, 20)
    for i in range(9): a = 2 * PI * i / 9; S.append(horn(H.surf(a, 1.78, -.020), [(.03 * np.cos(a), .07, .03 * np.sin(a)), (.006 * np.cos(a) + .02 * (-1) ** i, .15 + .03 * (i % 3), .006 * np.sin(a))], .044, 'fire', flat=.8, grad=True, glow=.45, tip=.05))
    S += flame((0, 1.80, 0), .27, .13, n=4)
    R = arms('main', cuff='trim2') + legs('legs', pat='flames') + boots('boot', toecap='b') + [ring('RUpperArm', .10, .074, 'b')]
    return finish(S, R)

def slag_warden():              # a furnace with a door for a mouth
    T = BODY['heavy']; H = Head([1.47, 1.50, 1.56, 1.70, 1.86, 1.90, 1.915], [.150, .186, .186, .178, .164, .150, .120], [.110, .142, .144, .138, .128, .112, .09], [.110, .140, .142, .136, .124, .112, .09], 6.5, 0.); H.mouth = dict(w=.250, y=1.675, s1=.002, s2=.150, glow='b')
    H.lip = lambda x, k: 1.672 if k == 's1' else 1.530
    S = shirt(T, 'shirt', False) + bib(T, 'main') + badge(T) + hips('main', 'trim2', w=1.12) + pouch('trim', .10, w=1.1) + pads('metal', (.092, .060, .092), x=.215, spikes=2, metal=1.) + neck('ink', .075)
    S += H.skin('a', deep=.040, nu=72, rivets=True)
    for x in (-.090, -.045, 0, .045, .090): S.append(tube(line_center(V3(x, 1.515, .150), V3(x, 1.690, .144)), A=.0095, nu=10, nv=6, part='AvatarHead', tag='flat', data=D('metal', metal=1.)))
    for y in (1.690, 1.515): S.append(box((0, y, .143), (.018, .022, .285), np.stack([V3(0, 1, 0), V3(0, 0, 1), V3(1, 0, 0)], 1), 'AvatarHead', 'flat', data=D('metal', metal=1.)))
    S += eye(H, .082, 1.768, .036, 'b', look=(-.05, 0, 1), sunk=.45, glow=.6) + brow(H, .084, 1.808, .098, 22, .026, .028)
    for x, z, h, r in ((-.075, -.045, .13, .040), (.080, -.03, .075, .032)): S.append(lathe((x, 1.895, z), (0, 1, 0), [(0, r), (h, r), (h, r + .012), (h + .022, r + .012), (h + .022, r - .010), (h - .02, r - .012), (h - .02, .001)], 'AvatarHead', 'flat', nu=20, data=D('metal', metal=1.)))
    S += flame((-.075, 2.00, -.045), .12, .062, n=3)
    R = arms('shirt', 'shirt', (.076, .082, .078, .070), (.074, .080, .068, .054), 'a', cr=.074) + legs('main', None, (.106, .110, .102, .090), (.088, .092, .088, .084), knee='metal', kr=.104) + boots('boot', width=1.5, chunky=1.4, toecap='metal') + [ring('RForearm', .42, .070, 'b')]
    return finish(S, R)

def ember_courier():            # a letter that bites
    T = BODY['mid']; w, h = .215, .150; cy = 1.705; H = Head([cy - h, cy - h + .012, cy, cy + h - .012, cy + h], [w - .012, w, w, w, w - .012], [.050, .064, .070, .064, .050], [.050, .064, .070, .064, .050], 9., .005); H.mouth = dict(w=.270, y=1.685, s1=.018, s2=.108)
    S = closed(T, 'main') + hooddown('main') + cords(T) + pocket(T, 'main') + badge(T) + hips('legs', 'trim2') + neck('ink')
    S += H.skin('paper', nu=72, letter=True) + H.teeth(8, .046, .015, big=(1., .7)) + eye(None, 0, 0, .046, kind='slit', look=(-.08, 0, 1), sunk=.22, pt=lambda s: (V3(s * .078, 1.776, .088), nrm3(V3(s * .12, .06, 1)))) + brow(H, .082, 1.836, .105, 17, .026, .026, off=.030)
    S.append(Sheet(lambda s, t: np.stack([(s - .5) * 2 * (w - .004) * (1 - t), cy + h - .004 - .175 * t, .074 + .020 * np.sin(PI * np.clip(t, 0, 1)) + 0 * s], -1), .004, 'AvatarHead', 'flat', nu=26, nv=14, data=D('a', line=.006)))
    S += flame((.175, 1.800, 0), .24, .115, n=4)
    S.append(strap([T.surf(PI * .80, 1.485, .030), front(T, -.085, 1.36, .036), front(T, .03, 1.18, .038), front(T, .155, 1.02, .030), V3(.205, .95, 0), V3(.12, 1.10, -.165), V3(-.06, 1.36, -.160), T.surf(PI * .86, 1.485, .030)], lambda P: P * [1, .2, 1], .024, .005, 'Jacket', 'flat', nv=50, nu=8, data=D('trim2')))
    S.append(box((.236, .865, .01), (.062, .165, .205), rot((0, 0, 1), -6), 'Belt', 'flat', ex=6, nu=20, nv=10, data=D('trim2', flap=True)))
    for i, (a, z) in enumerate(((-10, -.05), (6, .0), (16, .05))): S.append(box((.236, .955 + .012 * i, z), (.010, .10, .085), rot((1, 0, 0), a), 'Belt', 'flat', ex=9, nu=12, nv=5, data=D('paper')))
    R = arms('main', pat='stripes') + legs('legs') + boots('boot', width=1.3)
    return finish(S, R)

def kiln_duelist():             # a fighting cock's skull in a tailcoat
    T = BODY['slim']; H = Head([1.50, 1.54, 1.60, 1.66, 1.74, 1.81, 1.855, 1.88], [.052, .072, .090, .116, .126, .112, .076, .03], [.060, .100, .112, .116, .122, .108, .074, .03], [.05, .07, .095, .120, .132, .118, .080, .03], 2.2, -.005)
    S = shirt(T, 'shirt') + opened(T, 'main', .42, .98, lapel='trim') + collar('main', .115, (.084, .140), .62, rag=.0) + tails('main', .42, .95, hem=.16, lining='trim', n=2) + badge(T) + hips('legs', 'trim2') + neck('paper', .046)
    S += H.skin('paper', sockets=((.056, 1.735, .040, .034),)) + eye(H, .058, 1.733, .024, 'b', kind='slit', sunk=.72, rim=None, glow=.7)
    S.append(horn((0, 1.675, .085), [(0, -.010, .085), (0, -.055, .150), (0, -.105, .165)], .052, 'b', flat=.85, nu=16, tip=.06)); S.append(horn((0, 1.625, .075), [(0, -.020, .060), (0, -.050, .092)], .036, 'b', flat=.6, tip=.08))
    for i, (y, z, L) in enumerate(((1.800, .105, .085), (1.850, .070, .115), (1.872, .015, .135), (1.862, -.045, .120), (1.825, -.095, .095))): S.append(leaf((0, y - .02, z), (0, 1, .55 - .42 * i), (1, 0, 0), L, .078, 'AvatarHead', 'a', 0, tip=.75, h=.012, line=0.))
    S += pair(lambda s: leaf((s * .022, 1.600, .120), (s * .25, -1, .10), (0, .1, 1), .105, .062, 'AvatarHead', 'a', .08, tip=.62, h=.008))
    S += tuft([(V3(.085 * np.cos(a), 1.470, .080 * np.sin(a) - .01), V3(np.cos(a), .45, np.sin(a))) for a in np.linspace(-PI, PI, 15)[:-1]], .075, .020, 'Jacket', 'a', 4)
    R = arms('main', cuff='paper') + legs('legs', pat='checker', th=(.084, .086, .078, .068), sh=(.066, .068, .060, .056)) + boots('boot', width=1.05, chunky=1.05, toe=.020, heel=.030, toecap='b', shaft=.17)
    return finish(S, R)

def glasswalker():              # an eye that has been hit with a brick
    T = BODY['slim']; H = ball(1.720, .172, .172, .166, p=2.); r = np.random.default_rng(5)
    S = shirt(T, 'shirt') + opened(T, 'main', .44, 1.0, lapel='trim') + collar('main', .06, (.082, .112), .7) + badge(T) + hips('legs', 'trim2') + neck('ink')
    S += H.skin('paper', iris=True, nu=64, nv=50)
    for i in range(22):
        a = r.uniform(-PI, PI) if i > 8 else PI + PI * i / 8; y = r.uniform(1.66, 1.86) if i > 8 else 1.86 - .02 * (i % 3); d = nrm3(V3(np.cos(a), (y - 1.72) * 6, np.sin(a)))
        if d[2] > .30: continue
        S.append(spike(V3(0, 1.72, 0) + d * .145, d, r.uniform(.07, .16), r.uniform(.026, .042), 'AvatarHead', 'flat', nu=5, nv=2, data=D('a' if i % 3 else 'c', facet=True, crease=10., glow=.10)))
    for s, y0, y1 in ((1, 1.835, 1.905), (-1, 1.615, 1.545)): S.append(Sheet(lambda u, t, s=s: (lambda a, e: V3(0, 1.720, 0) + .185 * np.stack([np.cos(a) * np.cos(e), np.sin(e), np.sin(a) * np.cos(e)], -1))(PI * (.04 + .92 * u), s * (.40 + .62 * t + (.30 * (np.abs(2 * u - 1) ** 2)) * -.9 * (1 - t))), .008, 'AvatarHead', 'flat', nu=34, nv=10, data=D('a', line=.006)))
    for sd in (-1, 1):
        for i in range(4): d = nrm3(V3(sd * (1 - .16 * i), .75 + .1 * i, -.6 + .42 * i)); S.append(spike(V3(sd * .185, 1.445, 0) + d * .02, d, .085 + .03 * (i % 2), .026, 'Jacket', 'flat', nu=5, nv=2, data=D('c' if i % 2 else 'b', facet=True, crease=10., glow=.12)))
    R = arms('main', pat='bolts') + legs('legs', pat='bolts', th=(.084, .088, .080, .070), sh=(.068, .070, .062, .058), knee='b') + boots('boot', width=1.15, toecap='b')
    return finish(S, R)

def tephra_diver():             # a wasp in a puffer jacket
    T = BODY['mid']; H = Head([1.50, 1.53, 1.60, 1.68, 1.76, 1.83, 1.87, 1.89], [.030, .062, .112, .140, .146, .122, .080, .03], [.050, .080, .110, .120, .124, .108, .076, .03], [.04, .065, .098, .118, .124, .108, .076, .03], 2.1, .0)
    S = closed(T, 'main', puff=.018, off=.022, hoops=True) + collar('trim2', .085, (.090, .118), .30) + badge(T) + hips('legs', 'trim2') + neck('ink')
    S += H.skin('a', wasp=True) + eye(H, .098, 1.748, .072, 'b', kind='compound', sunk=.28, look=(.5, 0, 1)) + brow(H, .070, 1.835, .100, 24)
    S += pair(lambda s: [horn(H.at(s * .035, 1.862)[0] - V3(0, .01, .01), [(s * .025, .085, .02), (s * .085, .135, .05), (s * .135, .120, .075)], .013, 'ink', tip=.8), ellipsoid(H.at(s * .035, 1.862)[0] + V3(s * .140, .112, .068), .024, .024, .024, nu=14, nv=10, part='AvatarHead', tag='flat', data=D('a', glow=.2))])
    S += pair(lambda s: horn(H.at(s * .040, 1.575)[0] - V3(0, 0, .015), [(s * .030, -.030, .040), (s * .006, -.075, .052)], .026, 'c', tip=.10))
    S += pair(lambda s: [leaf((s * .055, 1.36, -.150), (s * .86, .62, -.30), (0, .15, -1), .46, .165, 'Jacket', 'paper', .05, tip=.80, nu=12, nv=16, veins=True, line=.006), leaf((s * .050, 1.27, -.155), (s * .92, -.22, -.26), (0, .1, -1), .33, .125, 'Jacket', 'paper', .05, tip=.80, nu=10, nv=14, veins=True, line=.006)])
    S.append(horn((0, .90, -.135), [(0, -.05, -.085), (0, -.15, -.13), (0, -.26, -.115)], .060, 'a', 'Belt', nu=16, nv=26, tip=.04, hoops=True))
    R = arms('main', puff=.013, pat='rings', cuff='trim2', up=(.074, .080, .076, .068), lo=(.070, .074, .064, .052), cr=.066) + legs('legs', knee='main') + boots('boot', width=1.35, chunky=1.35, toecap='main')
    return finish(S, R)

def caldera_knight():           # a dragon that kept the armor
    T = BODY['heavy']; H = Head([1.49, 1.53, 1.60, 1.67, 1.74, 1.80, 1.850, 1.875], [.060, .090, .106, .118, .130, .120, .084, .03], [.075, .150, .186, .168, .128, .106, .074, .03], [.06, .09, .112, .126, .132, .118, .080, .03], 2.3, -.005); H.mouth = dict(w=.165, y=1.600, s1=.004, s2=.052)
    S = shirt(T, 'shirt', False) + neck('shirt', .066) + badge(T) + hips('legs', 'trim', w=1.10)
    for i, y in enumerate((1.00, 1.09, 1.18)): S.append(T.wrap(PI / 2 + 1.25, PI / 2 - 1.25, y - .035, y + .075, .014 + .004 * i, 'Jacket', 'flat', h=.006, nu=34, nv=9, dome=lambda s, v: .010 * np.sin(PI * v), data=D('belly', line=.005)))
    S.append(T.wrap(PI / 2 + 1.30, PI / 2 - 1.30, 1.225, 1.475, .026, 'Jacket', 'flat', h=.007, nu=40, nv=18, dome=lambda s, v: .022 * np.sin(PI * v) ** .7, data=D('main', print='bib2', line=.006, ts=1.5)))
    S.append(T.wrap(-PI / 2 + 1.35, -PI / 2 - 1.35, .97, 1.475, .020, 'Jacket', 'flat', h=.007, nu=40, nv=24, dome=lambda s, v: .016 * np.sin(PI * v) ** .7, data=D('main', print='back', line=.006, ts=1.4)))
    S += pads('main', (.112, .066, .112), x=.225, spikes=3, sc='paper', L=.095, line=0.)
    S += H.skin('a', scales=True) + H.teeth(6, .036, .012, big=(1., 1.)) + eye(H, .066, 1.756, .034, 'c', kind='slit', look=(-.25, -.05, 1), glow=.5) + brow(H, .070, 1.795, .090, 24, .026, .030, 'a')
    S += pair(lambda s: horn(V3(s * .062, 1.828, -.040), [(s * .055, .070, -.055), (s * .085, .175, -.075), (s * .060, .265, -.030)], .036, 'paper', rings=True)) + pair(lambda s: [leaf((s * .100, 1.72 - .035 * i, -.035), (s * 1, .42 - .45 * i, -.35), (0, 0, 1), .165 - .03 * i, .075, 'AvatarHead', 'b', 0, tip=.7) for i in range(3)])
    S += pair(lambda s: ellipsoid(H.at(s * .036, 1.655)[0], .022, .016, .022, nu=12, nv=8, part='AvatarHead', tag='flat', data=D('a')))
    for i in range(5): S.append(leaf((0, 1.86 - .075 * i, -.05 - .030 * i), (0, 1, -.75), (1, 0, 0), .105 - .008 * i, .085, 'AvatarHead', 'b', 0, tip=.8, h=.006))
    S += tail([(0, .90, -.12), (0, .80, -.22), (.04, .62, -.31), (.02, .44, -.36), (-.10, .33, -.40), (-.20, .37, -.44)], (.080, .070, .056, .042, .028, .008), 'a', scales=True)
    R = [limb('RUpperArm', (.076, .080, .076, .066), tag='cloth', data=D('a', pat='scales')), limb('RForearm', (.072, .078, .066, .052), tag='cloth', data=D('a', pat='scales')), limb_wrap('RForearm', lambda t: .082 - .014 * t, -1.5, 1.5, -.30, .40, 'flat', h=.005, nu=20, nv=10, dome=lambda s, v: .012 * np.sin(PI * v), data=D('main', line=.005))]
    R += [spike(limb_pt('RForearm', a, y, .085), limb_dir(a, .1), .055, .016, 'RForearm', 'flat', data=D('paper')) for a, y in ((0, -.18), (0, .06))] + legs('a', None, (.102, .106, .098, .086), (.084, .088, .082, .078), pat='scales', knee='main', kr=.100) + boots('main', 'sole', 1.45, 1.35, toecap='paper', laces=None)
    return finish(S, R)

def soot_sparrow():             # a small bird with a very large voice
    T = BODY['slim']; H = ball(1.710, .168, .160, .150, p=2.4, shape=lambda t: 1.04 - .16 * t)
    S = shirt(T, 'belly') + opened(T, 'main', .62, 1.02, lapel=None, hem=lambda s: .0) + collar('trim', .05, (.082, .104), .6) + pads('main', spikes=4, L=.055) + badge(T) + hips('legs', 'trim2') + neck('a')
    S += H.skin('a', bird=True) + eye(H, .072, 1.775, .050, look=(-.12, -.02, 1), sunk=.25) + brow(H, .078, 1.834, .112, 20)
    up = lambda s, t: np.stack([(s - .5) * .215 * np.clip(1 - t, 0, 1) ** .62, 1.722 + .034 * (1 - (2 * s - 1) ** 2) * (1 - .4 * t) - .066 * t ** 1.4, .115 + .185 * t - .035 * (2 * s - 1) ** 2 * (1 - t)], -1); lo = lambda s, t: np.stack([(s - .5) * .190 * np.clip(1 - t, 0, 1) ** .62, 1.632 - .036 * (1 - (2 * s - 1) ** 2) - .080 * t, .110 + .120 * t - .035 * (2 * s - 1) ** 2 * (1 - t)], -1)
    S += [Sheet(up, .010, 'AvatarHead', 'flat', nu=22, nv=14, data=D('b', two=True, inside='ink')), Sheet(lo, .010, 'AvatarHead', 'flat', nu=22, nv=14, data=D('b', two=True, inside='ink')), ellipsoid((0, 1.655, .150), .046, .014, .070, nu=16, nv=10, part='AvatarHead', tag='flat', data=D('tongue')), ellipsoid((0, 1.675, .095), .088, .050, .040, nu=18, nv=12, part='AvatarHead', tag='flat', data=D('throat'))]
    for i, (x, z, L) in enumerate(((0, .035, .16), (-.028, .0, .19), (.030, -.015, .20), (-.012, -.05, .18), (.020, -.085, .14))): S.append(leaf((x, 1.850 - .05 * (i == 4), z), (x * 6, 1, -.2 - .22 * i), (1, 0, .3 * (-1) ** i), L, .092, 'AvatarHead', 'ink' if i % 2 else 'b', .06, tip=1.0, h=.006, line=0.))
    S += [leaf((x, .915, -.125), (x * 1.5, -.72, -1), (0, 1, -.5), .27, .085, 'Belt', 'a' if i % 2 else 'main', .06) for i, x in enumerate((-.08, -.03, .03, .08))]
    R = [limb('RUpperArm', (.064, .066, .060, .054), tag='cloth', data=D('a')), limb('RForearm', (.058, .058, .050, .044), tag='cloth', data=D('a'))] + feathers('RUpperArm', 'a', ((-.18, 5, .13), (.16, 5, .12)), c2='main') + feathers('RForearm', 'main', ((-.28, 4, .13), (.02, 4, .11)), .046, .052, c2='a')
    R += legs('legs', 'b', (.090, .098, .086, .062), (.050, .040, .036, .038), f=.006) + [ring('RShin', y, .041, 'b2', .005, .003) for y in (-.05, .10, .25)] + boots('boot', width=1.35, chunky=1.4, shaft=.12, toecap='b', cuff='trim')
    return finish(S, R)

def pumice_monk():              # a skull with a candle on it
    T = BODY['mid']; H = Head([1.500, 1.520, 1.575, 1.625, 1.68, 1.75, 1.81, 1.855, 1.875], [.060, .076, .080, .094, .128, .142, .128, .086, .03], [.060, .092, .098, .100, .112, .122, .112, .078, .03], [.05, .07, .080, .100, .124, .134, .122, .084, .03], 2.4, 0.)
    S = closed(T, 'main', .92, back='only') + tails('main', .30, .22, 1.02, .085, hem=.07, lining='trim') + [Sheet(lambda s, t: np.stack([(.080 + .150 * t ** .8) * np.cos(2 * PI * s), 1.545 - .125 * t ** 1.3 - .03 * t * np.sin(2 * PI * s), (.076 + .088 * t ** .8) * np.sin(2 * PI * s) - .012], -1), .006, 'Jacket', 'cloth', t1=ragged(21, .16, 6), relief=lambda s, t: .012 * t * (pleat(s, t, 15, 2) - .5), nu=56, nv=14, data=D('trim', line=.004))]
    S += badge(T) + hips('main', 'rope', None, studs=False) + neck('paper', .044) + H.skin('paper', sockets=((.060, 1.715, .044, .040), (0, 1.655, .020, .026)), skull=True) + eye(H, .060, 1.712, .021, 'b', sunk=.95, rim=None, glow=.9, size=.0)
    S += [lathe((0, 1.862, 0), (0, 1, 0), [(0, .050), (.012, .056), (.020, .040), (.105, .036), (.110, .030), (.104, .010), (.104, .001)], 'AvatarHead', 'flat', nu=20, data=D('b2'))] + [horn((.036 * np.cos(a), 1.965, .036 * np.sin(a)), [(.008 * np.cos(a), -.03, .008 * np.sin(a)), (.010 * np.cos(a), -L, .010 * np.sin(a))], .012, 'b2', tip=1.2, nu=8, nv=8) for a, L in ((1.2, .085), (2.4, .05), (4.0, .07), (5.5, .10))] + flame((0, 1.968, 0), .13, .058, n=4, glow=.8)
    S += [tube(lambda t: V3(0, 1.40, .02) + np.stack([.135 * np.cos(PI + PI * A_(t)), -.150 * np.sin(PI * A_(t)), .105 + .055 * np.sin(PI * A_(t))], -1), A=.004, nu=6, nv=26, part='Jacket', tag='flat', data=D('ink'))] + [ellipsoid(V3(0, 1.40, .02) + V3(.135 * np.cos(PI + PI * t), -.150 * np.sin(PI * t), .108 + .055 * np.sin(PI * t)), .0155, .0155, .0155, nu=10, nv=8, part='Jacket', tag='flat', data=D('b' if i % 3 == 1 else 'paper')) for i, t in enumerate(np.linspace(.06, .94, 13))]
    R = [limb('RUpperArm', (.074, .082, .086, .086), tag='cloth', folds=lambda th, y, q: .007 * fold(th, y, 7, 1.4, 1), data=D('main')), limb('RForearm', (.086, .092, .098, .100), tag='cloth', folds=lambda th, y, q: .008 * fold(th, y, 7, 1.2, 2), data=D('main')), ring('RForearm', .44, .104, 'trim', .012, .006)] + legs('ink', pat='bones') + boots('boot', width=1.1, chunky=1.0, shaft=.10, toecap=None, laces=None, cuff='rope')
    return finish(S, R)

def verdant_reclaimer():        # a flytrap in dungarees
    T = BODY['mid']; H = ball(1.700, .150, .185, .150, p=2.2); th = lambda s: PI * (1.12 - 1.24 * s); r = np.random.default_rng(2)
    def lobe(sg, open_):        # half a clam: s along the rim, t from the hinge at the back to the rim
        def mid(s, t): a = th(s); e = sg * (open_ + (1.45 - open_) * (1 - np.clip(t, 0, 1)) ** 1.0); return V3(0, 1.690, -.01) + np.stack([.190 * np.cos(a) * np.cos(e), .165 * np.sin(e), .172 * np.sin(a) * np.cos(e)], -1)
        return mid
    S = shirt(T, 'shirt', False) + bib(T, 'main') + badge(T) + hips('main', 'trim2') + neck('c', .040)
    S += [Sheet(lobe(1, .30), .012, 'AvatarHead', 'flat', nu=44, nv=18, data=D('a', two=True, inside='b', spots=True, ts=1.4)), Sheet(lobe(-1, -.02), .012, 'AvatarHead', 'flat', nu=44, nv=18, data=D('a', two=True, inside='b', spots=True, ts=1.4)), ellipsoid((0, 1.690, -.052), .176, .158, .125, nu=30, nv=20, part='AvatarHead', tag='bulb', data=D('a', spots=True)), ellipsoid((0, 1.690, .012), .150, .085, .080, nu=22, nv=14, part='AvatarHead', tag='throat', data=D('b')), ellipsoid((0, 1.640, .06), .055, .016, .085, nu=16, nv=10, part='AvatarHead', tag='flat', data=D('tongue'))]
    for sg, op, n, L in ((1, .30, 10, .100), (-1, .02, 9, .085)):
        for i in range(n): a = PI * (1.02 - 1.04 * (i + .5) / n); p = V3(.190 * np.cos(a) * np.cos(op), 1.690 + sg * .165 * np.sin(op), .172 * np.sin(a) * np.cos(op) - .01); S.append(horn(p, [(.016 * np.cos(a), -sg * L * .5, .030 * np.sin(a)), (.004 * np.cos(a), -sg * L, .022 * np.sin(a))], .0135, 'paper', tip=.08, nu=8, nv=8))
    E = lambda s: (V3(s * .075, 1.840, .062), nrm3(V3(s * .22, .35, 1))); S += eye(None, 0, 0, .046, 'c2', kind='slit', pt=E, sunk=.15, look=(-.1, -.12, 1), glow=.4)
    S += [box(V3(s * .078, 1.888, .080), (.020, .030, .098), (lambda a: np.stack([np.cross(V3(0, .2, .98), a), V3(0, .2, .98), a], 1))(nrm3(V3(1, s * .34, 0))), 'AvatarHead', 'flat', ex=5, nu=10, nv=8, data=D('ink')) for s in (-1, 1)]
    for i in range(9): a = 2 * PI * i / 9 + .2; S.append(leaf((.070 * np.cos(a), 1.500, .066 * np.sin(a) - .01), (np.cos(a), -.05 + .1 * (i % 2), np.sin(a)), (0, 1, 0), .20 + .03 * (i % 3), .105, 'Jacket', 'c' if i % 2 else 'a', -.38, nu=9, nv=11, veins=True))
    R = arms('shirt', cuff=None, pat='stripes') + [tube(lambda t: np.stack([.074 * np.cos(7 * A_(t) * 2 * PI / 2.4), -.11 + .21 * A_(t), .074 * np.sin(7 * A_(t) * 2 * PI / 2.4)], -1), A=interp([0, 1], [.010, .006]), nu=8, nv=46, part='RForearm', tag='flat', data=D('c'))] + [leaf(limb_pt('RForearm', a, y, .076), limb_dir(a, .5), V3(0, -1, 0), .085, .050, 'RForearm', 'a', .1, nu=7, nv=7) for a, y in ((.2, -.25), (2.2, .02), (-.8, .28))]
    R += legs('main', knee='trim') + boots('boot', width=1.35, chunky=1.3, shaft=.19, toecap=None, laces=None, cuff='trim')
    return finish(S, R)

def neon_smelter():             # a robot that got too hot
    T = BODY['mid']; H = Head([1.525, 1.540, 1.60, 1.70, 1.85, 1.872, 1.885], [.150, .166, .170, .170, .166, .152, .12], [.110, .124, .128, .128, .124, .112, .09], [.110, .124, .128, .128, .124, .112, .09], 7., 0.); r = np.random.default_rng(8)
    S = closed(T, 'main', puff=.016, off=.020) + collar('a', .070, (.088, .116), .35) + badge(T) + hips('legs', 'trim2') + neck('ink', .060)
    S += H.skin('a', robot=True, nu=68, nv=52) + [box((0, 1.770, .128), (.108, .020, .250), np.stack([V3(0, 1, 0), V3(0, 0, 1), V3(1, 0, 0)], 1), 'AvatarHead', 'screen', ex=7, nu=22, nv=12, data=D('ink', ts=2.2)), box((0, 1.625, .127), (.052, .016, .190), np.stack([V3(0, 1, 0), V3(0, 0, 1), V3(1, 0, 0)], 1), 'AvatarHead', 'grille', ex=7, nu=18, nv=12, data=D('paper', ts=2.))]
    S += pair(lambda s: lathe((s * .160, 1.735, 0), (s, 0, 0), [(0, .030), (.020, .046), (.044, .046), (.050, .036), (.052, .001)], 'AvatarHead', 'flat', nu=20, data=D('b'))) + [horn((0, 1.875, 0), [(.004, .05, 0), (-.004, .100, 0)], .010, 'metal', tip=.8, nu=8), ellipsoid((-.004, 1.990, 0), .028, .028, .028, nu=16, nv=12, part='AvatarHead', tag='flat', data=D('c', glow=.7))]
    for i in range(15): a = 2 * PI * i / 15; P = H.surf(a, 1.585, -.012); L = r.uniform(.08, .17); S.append(horn(P, [(0, -L * .5, 0), (.004 * np.cos(a), -L, .004 * np.sin(a))], r.uniform(.022, .036), 'a', tip=.72, nu=10, nv=10))
    for sd in (-1, 1):
        for i in range(4): a = (.35 + .32 * i) * (1 if sd > 0 else 1); P = T.surf(a if sd > 0 else PI - a, 1.475, .020); L = r.uniform(.05, .13); S.append(horn(P, [(sd * .012, -L * .5, .010), (sd * .012, -L, .012)], .024, 'a', 'Jacket', tip=.8, nu=10, nv=10))
    R = arms('main', puff=.012, up=(.074, .078, .074, .066), lo=(.070, .072, .062, .052), cuff='a', cr=.066) + legs('legs', pat='bolts', knee='a') + boots('boot', width=1.35, chunky=1.35, toecap='a')
    return finish(S, R)

def frostline_surveyor():       # a yeti in a life vest
    T = BODY['heavy']; H = ball(1.715, .172, .160, .140, p=2.3); H.mouth = dict(w=.160, y=1.672, s1=.006, s2=.052); g = np.random.default_rng(4)
    S = [T.sweep('Jacket', 'cloth', nu=40, nv=20, data=D('fur'))] + opened(T, 'main', .40, .97, .030, lapel=None, puffy=True, zipper=True) + badge(T) + hips('legs', 'trim2', w=1.12)
    S += H.skin('a', yeti=True) + H.teeth(6, .030, .012) + eye(H, .056, 1.765, .036, look=(-.08, 0, 1)) + brow(H, .060, 1.812, .100, 16, .034, .032, 'fur') + [ellipsoid(H.at(0, 1.712)[0], .026, .018, .020, nu=14, nv=10, part='AvatarHead', tag='flat', data=D('ink'))]
    S += pair(lambda s: cone(H.at(s * .052, 1.640)[0], H.at(s * .052, 1.640)[0] + V3(s * .010, .078, .034), .014, .001, nu=10, nv=5, part='AvatarHead', tag='flat', data=D('paper', tooth=True)))
    for k, (rr, n, L, z) in enumerate(((.118, 17, .105, .058), (.142, 19, .125, .010), (.140, 19, .130, -.045), (.110, 15, .125, -.095))):
        for i in range(n): a = 2 * PI * (i + .5 * (k % 2)) / n; d = V3(np.cos(a), np.sin(a), 0); S.append(horn(V3(0, 1.715, z) + d * V3(rr * .92, rr, 1), [tuple(d * L * .55 + V3(0, -.006, .012 - .012 * k)), tuple(d * L * g.uniform(.85, 1.15) + V3(0, -.022, -.004 - .02 * k))], .034, 'fur', tip=.05, nu=6, nv=6, flat=.7))
    S.append(ellipsoid((0, 1.715, -.055), .150, .165, .095, nu=22, nv=14, part='AvatarHead', tag='flat', data=D('fur')))
    S += [horn((x, y, -.115), [(x * .30, (y - 1.715) * .3 - .012, -.045), (x * .55, (y - 1.715) * .5 - .045, -.080)], .046, 'fur', tip=.05, nu=6, nv=6, flat=.7) for x, y in [(rr * np.cos(a), 1.715 + rr * np.sin(a)) for rr, n in ((.025, 3), (.070, 8), (.110, 13)) for a in 2 * PI * np.arange(n) / n + rr * 9]]
    S += pair(lambda s: horn(V3(s * .110, 1.855, -.02), [(s * .065, .035, 0), (s * .105, .105, .01), (s * .085, .175, .02)], .034, 'b', rings=True))
    R = [limb('RUpperArm', (.082, .086, .080, .070), tag='cloth', data=D('fur')), limb('RForearm', (.076, .082, .074, .056), tag='cloth', data=D('fur')), ring('RForearm', .40, .068, 'b', .016, .007)]
    for pt, rows in (('RUpperArm', ((-.10, .080), (.18, .078))), ('RForearm', ((-.20, .078), (.06, .074)))):
        for j, (y, rr) in enumerate(rows): R += [horn(limb_pt(pt, a, y, rr * .9), [tuple(limb_dir(a) * .022 + V3(0, .040, 0)), tuple(limb_dir(a) * .030 + V3(0, .090, 0))], .026, 'fur', pt, tip=.05, nu=6, nv=5, flat=.7) for a in np.linspace(-PI, PI, 12)[:-1] + .28 * j]
    R += legs('legs', None, (.106, .110, .104, .094), (.090, .096, .092, .086), pat='tiger') + boots('boot', width=1.55, chunky=1.45, shaft=.13, toecap='b', cuff='fur')
    return finish(S, R)

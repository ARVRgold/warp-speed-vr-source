"""FAN CLUB: the crowd of floor 7. They queued, they died, they still want the encore. Four bodies, five heads, three tour shirts, all on one skeleton, one page, one clip list; far copies without bones. Hot green worm in both ears = shoot.
foe.bytes = body a, shirt 1, head 1. kit.bytes = everything (format in v050/floor7/foes/CLIPS.md).      python foes/fan.py --crowd     draws the combinations and the far crowd from kit.bytes"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))                                                    # noqa: E401,E702
from _f7 import *                                                                                                                 # noqa: F401,F403

f = Crowd('fan', 'FAN CLUB', 'They have been in the queue since they died.', floor=FLOOR, size=1.7, radius=.34, height=1.72, tex=2048, pen=.0070, accent='#a4ff1e', stats=dict(hp=45, speed=.9), stride=.90, aim='head', aimLimit=(50, 25), outline=1., pitch=7)
B = Biped(f, (0, .68, 0), (0, .92, 0), (0, 1.20, .01), (0, 1.33, .05), (-.185, 1.115, 0), (-.325, .905, .0), (-.415, .690, .045), (-.090, .66, 0), (-.110, .385, .012), (-.118, .115, -.012))
EY = V3(-.082, 1.475, .165)
for q, s in (('L', 1), ('R', -1)): m = V3(s, 1, 1); f.bone('eye' + q, 'head', EY * m); f.bone('lid' + q, 'head', EY * m); f.bone('plug' + q, 'head', V3(-.205, 1.415, -.005) * m)
f.bone('hair', 'head', (0, 1.60, -.02)); HR = B.ha * (-1, 1, 1); f.bone('foam', 'handR', HR + (.02, -.05, .03))
SK = 'felt'; SIDE = ((1, 'L'), (-1, 'R'))

# ================================================================================================ shapes, used twice: near (own parts) and far (all in one, few triangles)
def legs(S, b):                                                                                                                   # noqa: E302
    for s, q in SIDE:
        m = V3(s, 1, 1); H, K, A = B.hi * m, B.kn * m, B.an * m; th, sh = 'thigh' + q, 'shin' + q
        if b == 'd': S.add(cone(H, K, .070, .056), .02, 'sock', th).add(cone(K, A + (0, .02, 0), .056, .044), .01, 'sock', sh)
        elif b == 'c': S.add(cone(H, H * .25 + K * .75, .092, .098), .02, 'pants', th).add(cone(H * .35 + K * .65, K, .052, .050), .006, SK, th).add(cone(K, A + (0, .02, 0), .052, .042), .01, SK, sh)
        else: S.add(cone(H, K, .080 if b == 'a' else .098, .066 if b == 'a' else .080), .02, 'pants', th).add(cone(K, K * .30 + A * .70, .066 if b == 'a' else .080, .078 if b == 'a' else .090), .012, 'pants', sh).add(cone(K * .4 + A * .6, A, .044, .040), .006, SK, sh)
    if b == 'd': S.add(lathe((0, 0, 0), [(0, .84), (.150, .84), (.190, .72), (.285, .50), (.300, .475), (.275, .470), (.15, .66), (0, .70)], .006), .015, 'skirt', 'hips')
    else: S.add(ell((0, .69, 0), dict(a=(.142, .105, .112), b=(.205, .120, .165), c=(.172, .110, .130))[b]), .04, 'pants', 'hips')
    S.add(ell((0, .84, .0), dict(a=(.118, .14, .092), b=(.225, .165, .195), c=(.160, .14, .115), d=(.115, .12, .090))[b]), .02, SK, 'hips')
    if b == 'b': S.cut(ell((0, .845, .215), (.020, .024, .035)), .012)


def shoe(S, s, q, far=False):
    m = V3(s, 1, 1); a = B.an * m; S.add(ell(a + (0, -.052, .055), (.066, .055, .125)), .0, 'shoe', 'foot' + q).add(ell(a + (0, -.020, -.010), (.054, .062, .060)), .03, 'shoe', 'foot' + q).add(box(a + (0, -.093, .055), (.062, .021, .120), .020), .012, 'shoe', 'foot' + q)


def arm(S, s, q):
    m = V3(s, 1, 1); P, E_, H = B.sh * m, B.el * m, B.ha * m; S.add(cone(P * .45 + E_ * .55, E_, .030, .042), 0, SK, 'arm' + q).add(cone(E_, H, .043, .036), .012, SK, 'fore' + q); d = (H - E_) / np.linalg.norm(H - E_)
    S.add(ell(H + d * .050, (.040, .062, .050), (0, 0, s * -23)), .014, SK, 'hand' + q)
    for k, (z, l) in enumerate(((.040, .100), (.004, .115), (-.032, .098))): a_ = H + d * .085 + (0, 0, z); S.add(cone(a_, a_ + d * l * .62 + (0, 0, z * .25 + .012), .0205, .0170), .007, SK, 'hand' + q)
    S.add(cone(H + d * .02 + (0, 0, .035), H + d * .075 + (-.022 * s, 0, .088), .019, .016), .008, SK, 'hand' + q)


def shirt(S, b):
    c, r = dict(a=((0, 1.000, 0), (.160, .215, .118)), b=((0, 1.010, .015), (.248, .190, .200)), c=((0, 1.050, 0), (.255, .165, .150)), d=((0, 1.035, 0), (.160, .150, .118)))[b]; hem = dict(a=.775, b=.900, c=.800, d=.905)[b]
    S.add(ell(c, r), 0, 'shirt', 'chest').add(cone((-.12, 1.115, 0), (.12, 1.115, 0), .072, .072), .05, 'shirt', 'chest')
    if b == 'c': S.add(ell((0, .92, 0), (.185, .16, .125)), .06, 'shirt', 'chest')
    if b == 'a': S.add(cone((0, .95, 0), (0, .78, 0), .125, .150), .05, 'shirt', 'hips')
    for s, q in SIDE:
        m = V3(s, 1, 1); P, E_ = B.sh * m, B.el * m; k = dict(a=.62, b=.55, c=.12, d=.42)[b]; T_ = P + (E_ - P) * k; S.add(cone(P * .8 + V3(0, 1.115, 0) * .2, T_, .072, .076 if b != 'c' else .082), .03, 'sleeve', 'arm' + q).cut(Shape_cut(P, E_, k), .004, 'sleeve')
    S.keep(plane((0, -1, 0), -hem), .010).cut(ell((0, 1.225, .015), (.082, .055, .080)), .012, 'collar')
    if b == 'c':
        for i in range(9): S.cut(cone((-.20 + .05 * i, hem - .03, .3), (-.20 + .05 * i, hem - .03, -.3), .022 + .010 * (i % 2), .022 + .008 * (i % 3)), .004)


def Shape_cut(P, E_, k): d = (E_ - P) / np.linalg.norm(E_ - P); a = P + (E_ - P) * k; return cone(a + d * .085, a + d * .40, .082, .12)


def neck(S): S.add(cone((0, 1.10, -.005), (0, 1.27, .0), .062, .058), .0, SK, 'chest')


def skull(S, h):
    w, hh, z = {1: (.150, .205, .178), 2: (.186, .190, .185), 3: (.166, .190, .176), 4: (.142, .215, .172), 5: (.176, .176, .180)}[h]; S.add(ell((0, 1.445, .0), (w, hh, z)), 0, SK, 'head')
    jw, jy, jz = {1: (.142, 1.305, .070), 2: (.160, 1.320, .050), 3: (.112, 1.312, .060), 4: (.106, 1.270, .062), 5: (.140, 1.325, .046)}[h]; S.add(ell((0, jy, jz), (jw, .078, .125)), .035, SK, 'jaw')
    S.pair(ell((-w * .62, 1.400, .115), (.058, .052, .050)), .03, SK, 'head')
    n = {1: ((0, 1.425, .195), (.030, .044, .034)), 2: ((0, 1.415, .200), (.052, .042, .042)), 3: ((0, 1.420, .182), (.022, .026, .030)), 4: ((0, 1.400, .185), (.026, .062, .042)), 5: ((0, 1.410, .192), (.036, .036, .038))}[h]; S.add(ell(*n), .014, 'nose', 'head')
    for s, q in SIDE: x = -s * (w + .040); S.add(ell((x, 1.418, -.012), (.032, .088, .070), (0, s * 24, s * -6)), .016, SK, 'head').cut(ell((x - s * .022, 1.415, .012), (.026, .058, .045), (0, s * 24, 0)), .010, 'ear')
    return w


def mouth(S, h):
    """A slit between head and jaw, open a hand wide: the jaw closes it."""
    o = {1: [(-.105, 1.352), (-.05, 1.336), (.05, 1.336), (.105, 1.352), (.09, 1.318), (0, 1.300), (-.09, 1.318)], 2: [(-.095, 1.362), (0, 1.346), (.095, 1.362), (.070, 1.316), (0, 1.302), (-.070, 1.316)], 3: [(-.055, 1.345), (0, 1.352), (.055, 1.345), (.045, 1.306), (0, 1.296), (-.045, 1.306)],
         4: [(-.085, 1.340), (0, 1.318), (.085, 1.340), (.075, 1.322), (0, 1.296), (-.075, 1.322)], 5: [(-.085, 1.340), (0, 1.352), (.085, 1.340), (.060, 1.312), (0, 1.304), (-.060, 1.312)]}[h]; S.cut(extrude((0, 0, .16), o, .085, .004), .006, 'mouth', 'head')


CURL = [((0, 1.655, .02), .105), ((-.105, 1.625, .04), .092), ((.105, 1.625, .04), .092), ((-.165, 1.545, -.01), .086), ((.165, 1.545, -.01), .086), ((-.06, 1.625, -.10), .105), ((.07, 1.62, -.10), .105), ((-.14, 1.50, -.11), .098), ((.14, 1.50, -.11), .098), ((0, 1.52, -.155), .110), ((-.185, 1.455, -.075), .070), ((.185, 1.455, -.075), .070), ((-.045, 1.655, .085), .070), ((.06, 1.650, .080), .072), ((-.08, 1.41, -.145), .085), ((.08, 1.41, -.145), .085)]


def hair(S, h):
    if h == 1:
        for i in range(6): a = np.radians(-44 + 33 * i); c = V3(0, 1.445 + .175 * np.cos(a), -.02 - .165 * np.sin(a)); e = V3(0, 1.445 + .345 * np.cos(a - .05), -.03 - .315 * np.sin(a - .05)); S.add(cone(c, e, .042, .012), .010, 'mane', 'hair')
    elif h == 2: S.add(lathe((0, 0, 0), [(0, 1.690), (.140, 1.690), (.165, 1.665), (.195, 1.545), (.262, 1.485), (.268, 1.468), (.250, 1.466), (.180, 1.520), (0, 1.540)], .006), .0, 'hat', 'hair')
    elif h == 3: [S.add(ball(c, r), .012, 'curl', 'hair') for c, r in CURL]
    elif h == 4:
        S.add(ell((0, 1.505, -.030), (.160, .175, .178)), 0, 'strand', 'hair').cut(box((0, 1.40, .17), (.125, .19, .12), .05), .012, 'strand', 'hair')
        for s in (1, -1): S.add(tube([(-s * .135, 1.52, .03), (-s * .172, 1.38, .02), (-s * .168, 1.24, .05), (-s * .150, 1.14, .085)], [.040, .046, .040, .012], 9), .015, 'strand', 'hair')
        S.add(tube([(0, 1.55, -.17), (0, 1.36, -.175), (0, 1.16, -.15)], [.085, .090, .040], 8), .03, 'strand', 'hair')
    else:
        S.add(ell((0, 1.500, -.030), (.184, .150, .178)), 0, 'white', 'hair').cut(box((0, 1.37, .17), (.17, .17, .125), .06), .012, 'white', 'hair')
        for x, y, z, a in ((0, 1.655, .010, 0), (-.105, 1.620, .010, 28), (.105, 1.620, .010, -28), (0, 1.625, -.120, 0), (-.110, 1.565, -.125, 30), (.110, 1.565, -.125, -30)): R_ = rot((0, 0, a)); d = R_ @ V3(.052, 0, 0); c = V3(x, y, z); S.add(tube([c - d, c + d], [.047, .047], 3), .0, 'roller', 'hair')


# ================================================================================================ near
def legw(V):
    x, y = V[:, 0], V[:, 1]; k = ss(.70, .55, y); L = (x < 0).astype(float); sh = ss(.42, .34, y); ft = ss(.135, .105, y); out = {'hips': 1 - k}                                               # noqa: E702
    for q, m in (('L', L), ('R', 1 - L)): out['thigh' + q] = k * (1 - sh) * m; out['shin' + q] = k * sh * (1 - ft) * m; out['foot' + q] = k * ft * m
    return out


def skirtw(V):
    w = legw(V); r = np.hypot(V[:, 0], V[:, 2]); s = ((r > .115) & (V[:, 1] > .42)).astype(float) * ss(.42, .46, V[:, 1]); x = np.clip(V[:, 0] / .2, -1, 1); d = ss(.72, .48, V[:, 1]) * .5; o = {k: v * (1 - s) for k, v in w.items()}; o['hips'] = o['hips'] + s * (1 - d * np.abs(x)); o['thighL'] = o['thighL'] + s * d * np.maximum(-x, 0); o['thighR'] = o['thighR'] + s * d * np.maximum(x, 0); return o


BODY = 'abcd'; GR = lambda b: ['ga', 'gb', 'gc', 'gd'][BODY.index(b)]                                                             # noqa: E731
def part(g, piece, *names):                                                                                                       # noqa: E302
    for n in names: f._add(g, n); f.pieces.setdefault(piece, []).append(n)


TRI = dict(a=440, b=440, c=500, d=560)
for b in BODY:
    g, t_ = 'body_' + b, 'trunk_' + b; S = Sculpt(res=.0085, zone=SK, bone='hips'); legs(S, b); f.sculpt('legs_' + b, S, dens=.72, tris=TRI[b], weights=skirtw if b == 'd' else legw, maxedge=.21, wobble=(lambda V: .25 * ss(.62, .48, V[:, 1])) if b == 'd' else 0.)
    if b == 'a': S = Sculpt(res=.0065, zone=SK, bone='armL'); arm(S, 1, 'L'); f.sculpt('arm_aL', S, tris=270, weights=Chain(['armL', 'foreL', 'handL'], tuple(B.ha + (B.ha - B.el)), .5), maxedge=.13, contact=0); S = Sculpt(res=.0070, zone='shoe', bone='footL'); shoe(S, 1, 'L'); f.sculpt('shoe_aL', S, tris=130, weights='footL', line=.9)
    else: [f.again(n + '_aL', n + '_%sL' % b, f.get(n + '_aL').weights) for n in ('arm', 'shoe')]
    [f._copy(f.get(n + '_aL'), n + '_%sR' % b, lambda m: m.flip(), True) for n in ('arm', 'shoe')]                                # straight from the first: a copy of a copy has no texels
    f.add('neck_' + b, pipe([(0, 1.10, -.005), (0, 1.29, .0)], [.064, .058], 9, 3, cap='flat'), SK, lambda V: (lambda k: dict(chest=1 - k, head=k))(ss(1.16, 1.27, V[:, 1])), line=.8)
    caps = same([turned([(0, -.012), (.041, -.012), (.041, .004), (0, .014)], 8, at=c, axis=ax) for c, ax in [(B.el, B.el - B.sh), (B.el * (-1, 1, 1), (B.el - B.sh) * (-1, 1, 1)), (B.kn, (0, -1, 0)), (B.kn * (-1, 1, 1), (0, -1, 0))]]); f.add('caps_' + b, caps, 'cap', lambda V: dict(armL=(V[:, 0] < 0) * (V[:, 1] > .7), armR=(V[:, 0] > 0) * (V[:, 1] > .7), thighL=(V[:, 0] < 0) * (V[:, 1] < .7), thighR=(V[:, 0] > 0) * (V[:, 1] < .7)), line=.3, contact=0, dens=.7)
    part(g, t_, 'legs_' + b, 'arm_%sL' % b, 'arm_%sR' % b, 'shoe_%sL' % b, 'shoe_%sR' % b, 'neck_' + b, 'caps_' + b)
    S = Sculpt(res=.0080, zone='shirt', bone='chest'); shirt(S, b)
    for k in (1, 2, 3): n = 'shirt_%s_%d' % (b, k); f.sculpt(n, S, dens=.86, tris=400, weights=Soft(.07), maxedge=.17, wobble=lambda V: .15 * ss(1.0, .80, V[:, 1])); part(g if k == 1 else 'sh_%s%d' % (b, k), n, n); (f.ghosts.__setitem__('sh_%s%d' % (b, k), ['legs_' + b, 'arm_%sL' % b, 'arm_%sR' % b, 'neck_' + b]) if k > 1 else None)
    f.ghosts[g] = ['skull_1']
FW = HR + V3(.02, -.05, .03)                                                                                                      # where the right hand holds its thing; it points along +Z, as the forearm hangs that is forward
def finger(k, z):                                                                                                                 # noqa: E302   a foam hand: flat outline, 6 cm thick, in the plane of the thumb
    if k == 'one': o = [(-.085, -.10), (-.105, .04), (-.100, .14), (-.052, .165), (-.048, .40), (-.020, .435), (.012, .400), (.014, .175), (.060, .172), (.098, .150), (.104, .05), (.165, .105), (.190, .075), (.110, -.055), (.080, -.105)]
    else: o = [(-.080, -.10), (-.115, .04), (-.118, .36), (-.092, .392), (-.064, .36), (-.056, .165), (.050, .165), (.062, .33), (.090, .362), (.116, .33), (.110, .04), (.168, .085), (.186, .055), (.108, -.06), (.080, -.105)]
    return plate(o, .066, .016, deg=(90, 0, 0)).at(FW + (0, .012, .06), (0, 0, 22)).zoned(z)
f.add('foam_a', finger('one', 'foamA'), 'foamA', 'foam', line=1., wobble=.12, dens=.7); f.add('foam_c', finger('horns', 'foamB'), 'foamB', 'foam', line=1., wobble=.12, dens=.7)                                                                 # noqa: E305
f.add('foam_b', rounded((.150, .016, .085), .010, (0, 0, 22), FW + (0, .02, .04), lines=True), 'phone', 'foam', line=.8, dens=1.4); f.add('foam_d', merge(pipe([FW + (0, .01, -.06), FW + (0, .01, .26)], .017, 7, 3), pipe([FW + (.03, .01, -.06), FW + (.09, .02, .24)], .017, 7, 3)), 'stick', 'foam', line=.7, contact=.3)
for b in BODY: part('body_' + b, 'trunk_' + b, 'foam_' + b)

LARVA = lambda s: merge(globe((-s * .222, 1.415, .012), (.044, .050, .050), 9, 6), globe((-s * .266, 1.424, .020), (.036, .040, .040), 8, 5), globe((-s * .300, 1.440, .026), (.028, .030, .030), 7, 5))      # noqa: E731
for h in range(1, 6):
    g, p_ = 'head_%d' % h, 'head_%d' % h; S = Sculpt(res=.0070, zone=SK, bone='head'); skull(S, h); mouth(S, h); f.sculpt('skull_%d' % h, S, tris=700, weights=Soft(.05), dens=1.55); names = ['skull_%d' % h]
    S = Sculpt(res=.0078, zone='mane', bone='hair'); hair(S, h); f.sculpt('hair_%d' % h, S, tris={1: 170, 2: 200, 3: 340, 4: 330, 5: 330}[h], weights=lambda V: (lambda k: dict(hair=k, head=1 - k))(ss(1.40, 1.60, V[:, 1])) if h != 4 else (lambda k: dict(hair=k, head=1 - k))(ss(1.45, 1.15, V[:, 1])), dens=.85, wobble=(lambda V: .35 * ss(.18, .33, np.hypot(V[:, 1] - 1.445, V[:, 2]))) if h == 1 else (lambda V: .3 * ss(1.36, 1.16, V[:, 1])) if h == 4 else .05, line=.9); names.append('hair_%d' % h)
    r, dy, iris, lid = {1: ((.066, .052), (0, -.004), '#ffb01e', 'felt'), 2: ((.058, .058), (-.022, -.022), '#4aa8ff', 'felt'), 3: ((.062, .062), (0, 0), '#c05aff', 'felt'), 4: ((.056, .066), (0, .004), '#ff5a4a', 'felt'), 5: ((.052, .052), (-.012, -.012), '#28c8a0', 'lidv')}[h]
    for i, (s, q) in enumerate(SIDE):
        n = 'eye_%d%s' % (h, q); at = EY * (s, 1, 1) + (0, dy[i], {1: .004, 2: .006, 3: .0, 4: -.006, 5: .008}[h]); zeye(f, n, at, r[i], 'eye' + q, (0, s * -8, 0), .72, iris, .30 if h != 3 else .5, .46 if h != 3 else .62, lid=lid, lidopen={1: 30, 2: 14, 3: 34, 4: (4, 34)[i], 5: 6}[h], lidbone='lid' + q, tilt=s * {1: 10, 2: -8, 3: 0, 4: 0, 5: -12}[h], n=9, glow=.5); names += [n, n + 'lid']
    top = {1: 5, 2: 2, 3: 4, 4: 3, 5: 1}[h]; pth = {1: [(-.085, 1.345, .150), (0, 1.335, .192), (.085, 1.345, .150)], 2: [(-.030, 1.353, .186), (0, 1.350, .190), (.030, 1.353, .186)], 3: [(-.040, 1.352, .162), (0, 1.354, .178), (.040, 1.352, .162)], 4: [(-.060, 1.330, .150), (0, 1.316, .184), (.060, 1.330, .150)], 5: [(.010, 1.350, .180), (.025, 1.348, .178), (.04, 1.346, .176)]}[h]
    f.add('teeth_%d' % h, teeth(pth, top, .034 if h != 2 else .046, (0, -1, .05), {1: .016, 2: .017, 3: .010, 4: .015, 5: .015}[h], sharp=False, k=4, jitter=.3), 'tooth', 'head', line=.4, contact=.3); names.append('teeth_%d' % h)
    if h == 1: f.add('low_1', teeth([(-.070, 1.318, .166), (0, 1.300, .200), (.070, 1.318, .166)], 4, [.044, .026, .026, .044], (0, 1, .10), .016, sharp=False, k=4, jitter=.2), 'tooth', 'jaw', line=.4, contact=.3); names.append('low_1')
    x = {1: 0, 2: .036, 3: .016, 4: -.008, 5: .026}[h]; f.add('plug_%dL' % h, LARVA(1).at((-x, 0, 0)), 'plug', 'plugL', line=.7, contact=.3, dens=1.1); f.mirror('plug_%dL' % h); names += ['plug_%dL' % h, 'plug_%dR' % h]
    if h == 3:
        st = star((0, 0), .040, .088, 5, deg=90, jitter=0); hole = 1.
        f.add('shades_3', merge(*[plate([(a_ * 1., b_ * 1.) for a_, b_ in st], .014, .004, at=(s * .086, 1.478, .212), deg=(0, s * 10, 0)) for s in (-1, 1)], pipe([(-.03, 1.485, .222), (.03, 1.485, .222)], .009, 5, 2, cap='flat')), 'shades', 'head', line=.8, contact=.4, dens=1.2); names.append('shades_3')
    if h == 4: f.add('band_4', merge(ring((0, 1.545, -.012), .178, .020, 18, 5, (8, 0, 0), sq=.55), horn((.165, 1.53, -.09), (.275, 1.40, -.13), .034, (.02, .02, 0), 5, 4, .4), horn((.165, 1.53, -.09), (.235, 1.36, -.17), .030, (.02, .02, 0), 5, 4, .4)), 'band', 'hair', line=.8, contact=.4); names.append('band_4')
    if h == 5: f.add('specs_5', merge(*[ring((s * .082, 1.462, .222), .060, .009, 12, 4, (90, s * 8, 0)) for s in (-1, 1)], *[horn((s * .128, 1.492, .214), (s * .178, 1.545, .195), .014, (0, 0, 0), 4, 3, .6) for s in (-1, 1)], pipe([(-.024, 1.468, .226), (.024, 1.468, .226)], .008, 4, 2, cap='flat')), 'specs', 'head', line=.5, contact=.4); names.append('specs_5')
    part(g, p_, *names); f.ghosts[g] = ['neck_a', 'shirt_a_1']

# ================================================================================================ far: one closed lump per piece
def swallow(S, b): legs(S, b); [(shoe(S, s, q), arm(S, s, q)) for s, q in SIDE]; neck(S)                                          # noqa: E302
def armw(V): return Soft(.05)                                                                                                     # noqa: E302
for b in BODY:
    S = Sculpt(res=.0110, zone=SK, bone='hips')
    for s, q in SIDE:                                                                                                             # limbs a little fatter: thin things flicker at 20 m
        m = V3(s, 1, 1); H, K, A = B.hi * m, B.kn * m, B.an * m; z1 = dict(a='pants', b='pants', c='pants', d='sock')[b]; z2 = dict(a='pants', b='pants', c=SK, d='sock')[b]; w = dict(a=.080, b=.098, c=.092, d=.068)[b]; S.add(cone(H, K, w, w * .85), .02, z1, 'thigh' + q).add(cone(K, A, w * .85, w * .72), .01, z2, 'shin' + q); S.add(ell(A + (0, -.045, .050), (.070, .066, .135)), .0, 'shoe', 'foot' + q)
        P, E_, W_ = B.sh * m, B.el * m, B.ha * m; d = (W_ - E_) / np.linalg.norm(W_ - E_); S.add(cone(P, E_, .052, .048), 0, SK, 'arm' + q).add(cone(E_, W_ + d * .06, .048, .052), .01, SK, 'fore' + q).add(cone(W_ + d * .06, W_ + d * .16, .052, .034), .01, SK, 'hand' + q)
    if b == 'd': S.add(lathe((0, 0, 0), [(0, .84), (.150, .84), (.190, .72), (.290, .48), (0, .50)], .006), .0, 'skirt', 'hips')
    else: S.add(ell((0, .69, 0), dict(a=(.142, .105, .112), b=(.205, .120, .165), c=(.172, .110, .130))[b]), .04, 'pants', 'hips')
    S.add(ell((0, .84, .0), dict(a=(.118, .14, .092), b=(.225, .165, .195), c=(.160, .14, .115), d=(.115, .12, .090))[b]), .02, SK, 'hips')
    z, o = dict(a=('foamA', [((0, .05, .02), (0, .05, .11), .092, .092), ((-.03, .05, .1), (-.03, .05, .40), .040, .036)]), b=('phone', [((-.05, .02, .04), (.05, .02, .04), .045, .045)]), c=('foamB', [((0, .05, .02), (0, .05, .11), .092, .092), ((-.085, .05, .1), (-.09, .05, .37), .036, .032), ((.085, .05, .1), (.09, .05, .34), .036, .032)]), d=('stick', [((0, .01, -.03), (.0, .01, .26), .026, .024), ((.03, .01, -.03), (.10, .02, .24), .026, .024)]))[b]
    for p0, p1, r0, r1 in o: S.add(cone(FW + V3(*p0) * (1, .4, 1), FW + V3(*p1) * (1, .4, 1), r0, r1), .005, z, 'foam')
    f.sculpt('far_' + b, S, tris=dict(a=178, b=172, c=170, d=186)[b], weights=Soft(.05), dens=.32, line=.8, contact=0); part('fbody_' + b, 'ftrunk_' + b, 'far_' + b)
    S = Sculpt(res=.0110, zone='shirt', bone='chest'); shirt(S, b)
    for k in (1, 2, 3): n = 'fshirt_%s_%d' % (b, k); f.sculpt(n, S, tris=62, weights=Soft(.08), dens=.42, line=.8, contact=0); part('fbody_' + b if k == 1 else 'fsh_%s%d' % (b, k), n, n); (f.ghosts.__setitem__('fsh_%s%d' % (b, k), ['far_' + b]) if k > 1 else None)
for h in range(1, 6):
    S = Sculpt(res=.0100, zone=SK, bone='head'); (hair(S, h) if h in (4, 5) else None); w = skull(S, h); S.add(extrude((0, 0, .165), [(-.06, 1.35), (.06, 1.35), (.04, 1.305), (-.04, 1.305)], .040, .004), 0, 'mouth', 'jaw')
    for i, s in enumerate((1, -1)): S.add(ell(EY * (s, 1, 1) + (0, 0, .010), (.056, .056, .045)), 0, 'feye', 'eye' + 'LR'[i]); x = -s * (w + .055); S.add(ball((x - s * .03, 1.420, .012), .056), 0, 'plug', 'plug' + 'LR'[i]).add(ball((x - s * .080, 1.435, .022), .036), .004, 'plug', 'plug' + 'LR'[i])
    if h == 1: S.add(extrude((0, 0, 0), [(.15, 1.56), (.30, 1.66), (.20, 1.70), (.16, 1.80), (.05, 1.74), (-.04, 1.80), (-.12, 1.70), (-.25, 1.68), (-.22, 1.56), (-.30, 1.46), (-.17, 1.42), (0, 1.5)], .030, .004, (0, -90, 0)), 0, 'mane', 'hair')
    elif h == 3: [S.add(ball(c, r), .012, 'curl', 'hair') for c, r in CURL[:12]]; S.add(box((0, 1.478, .205), (.15, .040, .012), .01), 0, 'shades', 'head')
    elif h == 2: hair(S, h)
    f.sculpt('fskull_%d' % h, S, tris={1: 112, 2: 112, 3: 108, 4: 118, 5: 112}[h], weights=Soft(.03), dens=.50, line=.8, contact=0); part('fhead_%d' % h, 'fhead_%d' % h, 'fskull_%d' % h)
f.default = ['trunk_a', 'shirt_a_1', 'head_1']; f.sets = [('walk', 'move', 2), ('sway', 'sway', 2), ('cheer', 'cheer', 2), ('fall', 'die', 2)]

# ================================================================================================ paint
N0 = dict(grime=0, scuff=0)
felt(f, dots=.6, solid=.4); felt(f, 'nose', '#ff9ac8', '#a04aa0', '#ffe0f0'); f.coat('ear', '#ff9ac8', shade='#8a3a90', light=0, **N0); felt(f, 'lidv', '#b48aff', '#5a3ab8', '#e8d8ff'); green(f, 'plug'); f.coat('mouth', '#5a1250', shade='#2c0630', light=0, crease=0, ao=.5, **N0); f.coat('tooth', '#fff6d8', shade='#c0a0c0', shine=.4, ao=.3, **N0); f.coat('cap', '#c8a8ff', shade='#6a4ac0', **N0); f.coat('feye', '#fffbe6', shade='#d8c8f0', glow=.35, line=1., **N0)
f.coat('pants', '#5a56e0', shade='#28208a', hi='#a8b0ff', dots=.8, grime=.3, scuff=.1); f.coat('skirt', '#b04aff', shade='#561a9a', hi='#ecc0ff', dots=.8, grime=.1, scuff=0); f.coat('sock', '#fff2e0', shade='#b888d0', grime=.2, scuff=0); f.coat('shoe', '#ff5a4a', shade='#a01a5a', hi='#ffd0b8', shine=.12, grime=.3); f.coat('sole', '#fff2e0', shade='#b090c8', grime=.4)
f.coat('mane', '#28c8ff', shade='#1a4ac0', hi='#d0f8ff', grime=0); f.coat('hat', '#8a4aff', shade='#3c1a9a', hi='#d8c0ff', grime=.1); f.coat('curl', '#ff7a30', shade='#b82a4a', hi='#ffd8a0', grime=0); f.coat('strand', '#c090ff', shade='#6038b8', hi='#f0e0ff', grime=0); f.coat('white', '#f2ecff', shade='#a08ad0', hi='#ffffff', grime=0); f.coat('roller', '#ff6ab0', shade='#a8206a', hi='#ffd0e8', **N0)
f.coat('band', '#ff4a4a', shade='#a01a4a', hi='#ffc0a8', **N0); f.coat('shades', '#ff4aa8', shade='#a01a78', hi='#ffe0f4', shine=.6, glow=.1, **N0); f.coat('specs', '#28d8d0', shade='#146a94', shine=.5, **N0); f.coat('foamA', '#ff6ab8', shade='#b8288a', hi='#ffd8ec', dots=.9, glow=.08, **N0); f.coat('foamB', '#38b8ff', shade='#1a5ac8', hi='#d0f4ff', dots=.9, glow=.08, **N0); f.coat('phone', '#3a2a78', shade='#1c1048', shine=.6, **N0); f.coat('stick', '#ff8af0', shade='#ff3ab8', hi='#ffffff', glow=.9, ao=0, **N0)
f.coat('shirt', '#ff3d8f', shade='#9a1470', hi='#ffc0dc', dots=.85, grime=.12, scuff=0); f.coat('sleeve', '#ff3d8f', shade='#9a1470', hi='#ffc0dc', dots=.85, grime=0, scuff=0); f.coat('collar', '#5a1250', shade='#2c0630', light=0, **N0)
f.pose_ready = True


def P_(t): return t.P - np.stack([[f.off(p.name)[0] for p in f.uniq]] + [np.zeros(len(f.uniq))] * 2, 1)[t.part]
def ear_logo(cv, a, b, c):                                                                                                        # noqa: E302   the emblem of the tour: an ear that is all ears, with a flash
    cv.put(cv.mask(star((0, 2), 33, 49, 11, deg=8, jitter=.12)), a); cv.shape([(-14, -30), (-6, -34), (4, -24), (8, -8), (20, 4), (20, 24), (6, 36), (-12, 32), (-20, 16), (-16, -2), (-18, -18)], b, 3.4); cv.brush([(-8, 14), (-2, 24), (8, 20), (8, 8), (0, 2), (-2, -10)], 3.2, c)


@f.under
def pattern(t):
    far = t.at(*['far_' + b for b in BODY], *['fshirt_%s_%d' % (b, n) for b in BODY for n in (1, 2, 3)], *['fskull_%d' % h for h in range(1, 6)]) > 0; t.conc[far] = np.minimum(t.conc[far], 0)          # no crease ink on 60 triangles: it comes out as blots
    P = P_(t); x, y, z = P.T; a = np.arctan2(x, z); tex = np.maximum(t.noise(26, 2, 4) - .60, 0) * 1.2
    for n in (2, 3):                                                                                                              # the three shirts: pink, blue, cream with red sleeves
        m = t.at(*['shirt_%s_%d' % (b, n) for b in BODY], *['fshirt_%s_%d' % (b, n) for b in BODY]); s_ = m * t.at('shirt'); l = m * t.at('sleeve'); t.fill(s_, {2: '#2f86ff', 3: '#fff0d4'}[n]); t.fill(l, {2: '#1f5ae8', 3: '#ff5038'}[n])
    m1 = t.at(*['shirt_%s_1' % b for b in BODY], *['fshirt_%s_1' % b for b in BODY]); t.fill(m1 * t.at('shirt') * t.edge(.04 - np.abs(x)) * 0, '#fff'  '000'); sh = t.at('shirt')
    for b, h in (('a', .775), ('b', .900), ('c', .800), ('d', .905)): t.fill(sh * t.at(*['shirt_%s_%d' % (b, n) for n in (1, 2, 3)]) * t.line(y - h - .024, .004), '#5a1250')
    p = t.at('pants'); t.fill(p * t.bands(a * .10 + y * .1, .040, .12), '#4038c0'); q = t.at('sock'); t.fill(q * t.bands(y, .066, .5), '#ff4a9a'); k = t.at('skirt'); t.fill(k * t.edge(np.abs(y - .505) - .012), '#ffd0f8'); t.fill(k * t.bands(a * .2, .1257, .22), '#8a2ae0')
    g = t.at(SK); t.fill(g * (tex > .06), '#6ad8b4'); [t.fill(g * t.at('skull_%d' % h) * ss(.062, .030, np.linalg.norm((np.abs(x) - .115, y - 1.392, z - .135), axis=0)) * .75, '#ff9ac8') for h in range(1, 6)]
    r = t.at('roller'); t.fill(r * t.bands(x, .026, .35), '#ffb0d8'); w = t.at('white'); t.fill(w * t.bands(y + .3 * np.abs(z), .040, .25), '#d8c8f8'); s = t.at('strand'); t.fill(s * t.bands(a * .17 + .1 * y, .034, .28), '#9a68e8'); c = t.at('curl'); t.fill(c * (t.noise(30, 2, 8) > .60), '#ff9c4a'); h_ = t.at('hat'); t.fill(h_ * t.edge(np.abs(y - 1.560) - .014), '#ff8a30'); t.fill(h_ * t.line(y - 1.485, .003), '#d8c0ff')
    fa = t.at('foamA', 'foamB'); t.fill(fa * (t.noise(70, 1, 2) > .78), '#ffffff'); so = t.at('shoe'); t.fill(so * t.edge(y - .034), '#fff2e0'); t.fill(so * t.line(y - .036, .003), '#5a1250'); t.fill(so * t.edge(np.abs(np.mod(z, .034) - .017) - .006) * (y > .075) * (y < .105) * (z > .02), '#fff2e0'); e = t.at('feye'); t.fill(e * t.edge(np.hypot(np.abs(x) - .080, y - 1.473) - .021) * (z > .14), '#1a0a28')


@f.over
def drawings(t):
    O = lambda n: f.off(n); st = lambda n, pts, **kw: t.stitch([V3(*q) + O(n) for q in pts], on=n, **kw)                           # noqa: E731
    for b in BODY:
        zf = dict(a=.12, b=.205, c=.15, d=.12)[b]; yy = dict(a=1.00, b=1.04, c=1.00, d=1.035)[b]; sz = dict(a=.20, b=.24, c=.25, d=.18)[b]
        for n in (1, 2, 3):
            A, B_, C_ = {1: ('#ffe24a', '#7fe6c0', '#5a1250'), 2: ('#ff8a30', '#fff0d4', '#2a1a78'), 3: ('#8a4aff', '#ff9ac8', '#5a1250')}[n]
            for k, d in (('shirt', .16), ('fshirt', .16)):
                q = '%s_%s_%d' % (k, b, n); t.decal(V3(0, yy, zf) + O(q), (0, 0, 1), sz, lambda cv: ear_logo(cv, A, B_, C_), on=q, depth=d, bend=.15, ppm=4)
                m = t.at(q) * (t.N[:, 2] < -.2); X = P_(t); xx, yv = X[:, 0], (X[:, 1] - yy) / sz                               # the towns they played, as bars
                for i in range(6): w_ = (.30, .22, .34, .18, .28, .24)[i]; e = np.abs(yv - .38 + .15 * i) - .038; t.fill(m * t.edge(np.maximum(e, xx / sz - w_) * sz) * t.edge((-xx / sz - w_ * .5) * sz), A); t.fill(m * t.edge(np.maximum(e, np.abs(xx / sz + w_ * .5 + .12) - .05) * sz), B_)
    for b in ('a', 'b'): n = 'legs_' + b; k = B.kn * (-1, 1, 1); patch(t, n, k + (0, .02, .075), (.2, 0, 1), .125, '#ff8a30', o=O(n), deg=8); patch(t, n, B.hi + (-.02, -.05, .085), (-.2, 0, 1), .105, '#ff6ab8', o=O(n), deg=-10, seed=5)
    n = 'legs_c'; patch(t, n, B.hi * (-1, 1, 1) + (.01, -.08, .09), (.2, 0, 1), .12, '#ffe24a', o=O(n), deg=12)
    n = 'legs_b'; t.stroke([V3(-.03, .872, .19) + O(n), V3(0, .880, .20) + O(n), V3(.03, .872, .19) + O(n)], .0045, '#2f7fa8', on=n); [t.decal(V3(s * .085, .845, .17) + O(n), (s * .3, 0, 1), .07, lambda cv: (cv.brush([(-26, 0), (26, 0)], 6, '#2f7fa8'), [cv.brush([(x_, -16), (x_, 16)], 5, '#2f7fa8') for x_ in (-16, 0, 16)]), on=n) for s in (1,)]
    x, y, z = P_(t).T; k = t.at('skirt'); t.fill(k * t.edge(np.hypot(np.mod(np.arctan2(x, z) * .235 + .5, .050) - .025, y - .600) - .0125), '#ffd0f8'); t.fill(k * t.edge(np.hypot(np.mod(np.arctan2(x, z) * .235 + .525, .050) - .025, y - .566) - .0075), '#ff8ae0')
    n = 'arm_aL'; E_ = B.el; t.stitch([E_ * .55 + B.ha * .45 + V3(-.03, 0, .03) + O(n), E_ * .40 + B.ha * .60 + V3(.0, 0, .045) + O(n), E_ * .3 + B.ha * .7 + V3(.03, 0, .035) + O(n)], on=n, cross=True, color='#ff6ab8'); patch(t, n, B.sh * .3 + E_ * .7 + (-.02, 0, .035), (-.4, 0, 1), .085, '#c8a8ff', o=O(n))
    # caps where a limb came off: a button with its thread
    n = 'caps_a#2'
    # faces
    n = 'skull_1'; patch(t, n, (.075, 1.575, .115), (.3, .5, 1), .10, '#c8a8ff', o=O(n), deg=14); st(n, [(-.095, 1.405, .165), (-.11, 1.36, .15), (-.115, 1.315, .13)], cross=True, color='#ff6ab8'); [t.stroke([V3(s * .040, 1.555 - .012 * (s > 0), .172) + O(n), V3(s * .085, 1.565, .165) + O(n), V3(s * .130, 1.545, .135) + O(n)], [.004, .010, .003], '#1a4ac0', on=n) for s in (-1, 1)]
    n = 'skull_2'; [t.decal(V3(s * .105, 1.375, .15) + O(n), (s * .4, 0, 1), .06, lambda cv: [cv.put(cv.mask(ellipse((x_, y_), 7)), '#d8609a') for x_, y_ in ((-20, 10), (8, 22), (14, -14), (-12, -18))], on=n) for s in (-1, 1)]; patch(t, n, (-.10, 1.30, .13), (-.5, -.2, 1), .10, '#ffb04a', o=O(n), deg=-12); st(n, [(.03, 1.30, .165), (.055, 1.28, .15), (.06, 1.255, .13)], color='#ffffff')
    n = 'skull_3'; [t.stroke([V3(s * .020, 1.366, .178) + O(n), V3(0, 1.372, .180) + O(n), V3(-s * .020, 1.366, .178) + O(n)], .009, '#ff3d8f', on=n) for s in (1,)]; t.stroke([V3(-.050, 1.347, .160) + O(n), V3(0, 1.360, .180) + O(n), V3(.050, 1.347, .160) + O(n)], .009, '#ff3d8f', on=n); t.stroke([V3(-.045, 1.306, .17) + O(n), V3(0, 1.292, .185) + O(n), V3(.045, 1.306, .17) + O(n)], .012, '#ff3d8f', on=n); st(n, [(.10, 1.36, .14), (.12, 1.32, .12)], cross=True, color='#8a4aff')
    n = 'skull_4'; [t.stroke([V3(x_, 1.352, .175) + O(n), V3(x_ * .98, 1.285, .178) + O(n)], .0055, '#1a0a28', on=(n,), taper=(.1, .1), depth=5) for x_ in (-.062, -.036, .040, .066)]; patch(t, n, (.070, 1.215, .130), (.4, -.4, 1), .09, '#ff8ac0', o=O(n), deg=20); [t.stroke([V3(s * .045, 1.545, .15) + O(n), V3(s * .09, 1.552, .14) + O(n)], .009, '#6038b8', on=n) for s in (-1, 1)]
    n = 'skull_5'; [t.stroke([V3(s * .03, 1.348 + k * .012, .185) + O(n), V3(s * .055, 1.344 + k * .012, .180) + O(n)], .0035, '#2f7fa8', on=n) for s in (-1, 1) for k in (0, 1)]; t.stroke([V3(-.075, 1.342, .165) + O(n), V3(0, 1.358, .185) + O(n), V3(.075, 1.342, .165) + O(n)], .010, '#ff3d5a', on=n); [t.stroke([V3(s * .09, 1.40 - .012 * k, .16) + O(n), V3(s * .125, 1.402 - .014 * k, .135) + O(n)], .003, '#2f7fa8', on=n) for s in (-1, 1) for k in range(3)]
    # star glasses: dark lens in a pink frame; the phone is filming you
    P = P_(t); x, y, z = P.T; m = t.at('shades_3') * (z > .205); d = np.hypot(np.abs(x) - .086, y - 1.478); t.fill(m * t.edge(d - .036), '#2a1060'); t.fill(m * t.edge(np.abs((np.abs(x) - .086) * .7 + (y - 1.478) * .7 - .008) - .005) * (d < .032), '#c0a0ff')
    n = 'foam_b'; m = t.at(n); L = (P - (FW + (0, .02, .04))) @ rot((0, 0, 22)); t.fill(m * (L[:, 1] < -.004) * t.edge(np.maximum(np.abs(L[:, 0]) - .062, np.abs(L[:, 2]) - .032)), '#8af0ff'); t.fill(m * (L[:, 1] > .004) * t.edge(np.hypot(L[:, 0] - .050, L[:, 2] - .022) - .012), '#ffffff')
    for s in (1, -1):                                                                                                             # the larva in the ear has a face: two dots and a smile
        for h in (1,): n = 'plug_%dL' % h
    for h in range(1, 6): n = 'plug_%dL' % h; X = {1: 0, 2: .036, 3: .016, 4: -.008, 5: .026}[h]; c = V3(-.300 - X, 1.440, .026); [dab7(t, c + (-.018, .010, .014 * q) + (0, 0, .006) + O(n), .0062, '#0e2a08', n) for q in (-1, 1)]


def dab7(t, p, r, color, on): t.fill(t.at(on) * t.edge(np.linalg.norm(t.P - np.asarray(p, float), axis=1) - r), color)


# ================================================================================================ moves
HL, HR_ = V3(-.17, 1.05, .43), V3(.47, 1.24, .14)
Z0 = B(hip=(0, -.030, 0), hr=(4, 0, 0), cr=(8, 0, 0), dr=(-6, 0, 0), jaw=-4., l=HL, r=HR_, pl=(-.5, -1., -.2), pr=(.7, -1., -.2), wl=(16, 0, 0), wr=(0, 0, 0), a=B.an + (-.02, 0, .02), b=(B.an + (-.02, 0, -.03)) * (-1, 1, 1), ya=-10, yb=10)
SW = [('hair', 3.2, .22, .8), ('foam', 2.6, .22, .9)]


def zput(p, q, u=0., k=1.):
    """Pose plus what never rests: the two larvae wiggle."""
    B.put(p, q); [p.rot('plug' + b, 0, 14 * k * wave(u, 2, ph), 12 * k * wave(u, 2, ph + .25)) for b, ph in (('L', 0), ('R', .5))]; g = p.world()[0][0]; p.face('foam', g @ rot((-78, 14, -8 + 10 * k * wave(u, 1)))); return p


def idle(p, t, u): w = wave(u, 1); zput(p, B(Z0, hip=(.018 * w, -.030 + .008 * wave(u, 2), 0), hr=(4, 0, 4 * w), cr=(8, 0, -6 * w), dr=(-6, 0, 9 * wave(u, 1, .12)), jaw=-4 + 4 * abs(w), l=HL + (0, .02 * w, 0), r=HR_ + (0, -.03 * w, 0), lid=(10 + 60 * bump(u, .7, .78), 14 + 60 * bump(u, .72, .80))), u)     # noqa: E302
f.clip('idle', 2.0, loop=True, fn=idle, follow=SW)


def walkpose(u, length=.90, lift=.075, arms=1.):
    """One step per beat: he falls onto the left foot at 0, onto the right at .5, squashes on it and rocks over."""
    ft = B.walk(u, length, lift, .60, 20, .012); s = -np.cos(TAU * (u - .10)); land = max(bump(u, -.02, .20), bump(u, .48, .70), bump(u, .98, 1.2)); y = -.040 - .030 * land + .016 * abs(np.sin(TAU * (u - .12)))
    return B(Z0, hip=(.040 * s, y, 0), hr=(5, 9 * s, 7 * s), cr=(9 + 3 * land, -14 * s, -11 * s), dr=(-8 + 7 * land, 5 * s, 12 * s), jaw=-2 + 7 * land, l=HL + (-.02, .055 * s * arms, .05 * -s), r=HR_ + (.02, -.075 * s * arms + .06, .05 * s), wl=(26 - 34 * land, 0, 0), lid=(8, 22), **ft)


f.clip('move', 1.0, loop=True, fn=lambda p, t, u: zput(p, walkpose(u), u), events=[(0., 'step'), (.5, 'step')], follow=SW)


def swaypose(u): s = wave(u, 1); d = max(bump(u, .0, .3), bump(u, .5, .8)); return B(Z0, hip=(.050 * s, -.035 - .025 * d, 0), hr=(0, 0, 7 * s), cr=(-4, 0, 9 * s), dr=(-12, 0, 10 * s), jaw=8, l=V3(-.27 + .12 * s, 1.60, .10), r=V3(.27 + .12 * s, 1.64, .10), pl=(-1, -.2, -.2), pr=(1, -.2, -.2), wl=(10, 0, -14 * s), wr=(10, 0, -14 * s), a=B.an + (-.05, 0, 0), b=B.rest['b'] + (.05, 0, 0), lid=(40, 40))      # noqa: E302
def cheerpose(u): d = max(bump(u, .05, .45), bump(u, .55, .95)); s = 1 if u < .5 else -1; return B(Z0, hip=(0, -.070 + .085 * d, 0), hr=(0, 0, 3 * s * d), cr=(-6 - 6 * d, 0, 0), dr=(-14 + 8 * d, 0, 6 * s * d), jaw=22 * d + 4, l=V3(-.26, 1.42 + .24 * d, .16), r=V3(.26, 1.46 + .22 * d, .14), pl=(-1, -.4, -.1), pr=(1, -.4, -.1), wr=(0, 0, 0), a=B.an + (-.06, 0, .02), b=B.rest['b'] + (.06, 0, .02), ta=18 * d, tb=18 * d, lid=(0, 0))      # noqa: E302
f.clip('sway', 1.0, loop=True, fn=lambda p, t, u: zput(p, swaypose(u), u), follow=SW); f.clip('cheer', 1.0, loop=True, fn=lambda p, t, u: zput(p, cheerpose(u), u), follow=SW)


def knock(p, t, u):
    k1, k2 = key(u, (0, 1), (.10, .9), (.34, 0), (.42, -.1), (1, 1, 'in')), key((u + .5) % 1, (0, 1), (.10, .9), (.34, 0), (.42, -.1), (1, 1, 'in')); g = lambda k, s: lerp(V3(s * .17, 1.50, .16), V3(s * .15, 1.24, .46), k)      # noqa: E731
    zput(p, B(Z0, hr=(6, 8 * (k1 - k2), 0), cr=(8 + 4 * max(k1, k2), 0, 0), dr=(-6, 0, 8 * (k2 - k1)), jaw=6, l=g(k1, -1), r=g(k2, 1), wl=(40 * (1 - k1), 0, 0), wr=(-40 + 40 * (1 - k2), 0, 0)), u)


f.clip('knock', 1.0, loop=True, fn=knock, events=[(0., 'strike'), (.5, 'strike')], follow=SW)
GRAB = B(Z0, hr=(10, 0, 0), cr=(14, 0, 0), dr=(-14, 0, 0), l=V3(-.16, 1.26, .46), r=V3(.16, 1.24, .46), a=B.an + (0, 0, .16), b=B.rest['b'] + (0, 0, -.14)); PULL = B(GRAB, hip=(0, -.10, -.16), hr=(-14, 0, 0), cr=(-20, 6, 0), dr=(10, 0, 8), jaw=16, l=V3(-.15, 1.12, .26), r=V3(.15, 1.10, .26), lid=(40, 40)); TORN = B(Z0, hip=(0, -.02, -.06), hr=(-8, 0, 0), cr=(-14, 0, 6), dr=(-10, 0, -8), jaw=24, l=V3(-.22, 1.46, .22), r=V3(.22, 1.44, .20), pl=(-1, -.3, 0), pr=(1, -.3, 0))
f.clip('pull', 1.0, fn=lambda p, t, u: zput(p, B.seq(t, (0, Z0), (.18, GRAB, 'out'), (.46, PULL, 'ease'), (.52, PULL), (.64, TORN, 'back'), (.82, TORN), (1.0, Z0)), u), events=dict(rip=.5), follow=SW)


def window(p, t, u):                                                                                                              # belly over the sill, legs up, down on the other side; ends 1.1 m further
    a = B(Z0, l=V3(-.18, 1.10, .40), r=V3(.18, 1.10, .40)); b = B(Z0, root=(0, .52, .30), rr=(62, 0, 0), l=V3(-.20, 1.45, .10), r=V3(.20, 1.45, .10), a=B.an + (0, .02, -.10), b=B.rest['b'] + (0, .14, -.02), ta=40, tb=40, dr=(-34, 0, 0), jaw=14); c = B(Z0, root=(0, .20, .85), rr=(30, 0, 0), l=V3(-.24, 1.20, .30), r=V3(.24, 1.20, .30), a=B.an + (0, .10, .16), b=B.rest['b'] + (0, .22, -.10), dr=(-20, 0, 0)); d = B(Z0, root=(0, 0, 1.1), hip=(0, -.16, 0), cr=(20, 0, 0))
    zput(p, B.seq(t, (0, Z0), (.20, a), (.55, b, 'out'), (.88, c, 'ease'), (1.0, d, 'in'), (1.2, B(Z0, root=(0, 0, 1.1)), 'ease')), u)


f.clip('window', 1.2, fn=window, events=dict(land=1.0), follow=SW, floor=None)
f.clip('lean', 1.0, loop=True, fn=lambda p, t, u: zput(p, B(Z0, hip=(.02 * wave(u, 1), -.04, .10), hr=(8, 0, 3 * wave(u, 1)), cr=(6, 0, -4 * wave(u, 1)), dr=(-10, 0, 14 + 4 * wave(u, 1, .1)), jaw=12 + 6 * wave(u, 1), hs=.96, l=V3(-.24, 1.42 + .04 * wave(u, 1), .28), r=V3(.26, 1.38 - .04 * wave(u, 1), .28), wl=(-70, 0, 0), wr=(-70, 0, 0), a=B.an + (0, 0, -.10), b=B.rest['b'] + (0, 0, -.14), ey=(14 * wave(u, 1), 0)), u), follow=SW)
WIDE = B(Z0, hip=(0, .01, -.05), hr=(-6, 0, 0), cr=(-14, 0, 0), dr=(4, 0, 10), jaw=26, l=V3(-.62, 1.34, .16), r=V3(.62, 1.38, .16), pl=(-.4, -1, -.3), pr=(.4, -1, -.3), wl=(0, 0, -14), wr=(0, 0, 14), a=B.an + (-.05, 0, .06), b=B.rest['b'] + (.05, 0, -.04), hs=1.08, lid=(-14, -14)); HUG = B(Z0, hip=(0, -.07, .14), hr=(16, 0, 0), cr=(20, 0, 0), dr=(-20, 0, 14), jaw=2, l=V3(.10, 1.16, .44), r=V3(-.10, 1.10, .42), pl=(-1, .1, .3), pr=(1, .1, .3), a=B.an + (0, 0, .16), b=B.rest['b'] + (0, 0, -.12), lid=(70, 70), hs=.96)
f.clip('tell_hug', .6, fn=lambda p, t, u: (zput(p, B.seq(t, (0, Z0), (.10, B(Z0, cr=(14, 0, 0), hip=(0, -.05, 0))), (.36, WIDE, 'back'), (.6, WIDE)), u), p.rot('chest', 0, 0, 3 * tremble(t, .36, .45, .6))), follow=SW)
f.clip('do_hug', .8, fn=lambda p, t, u: zput(p, B.seq(t, (0, WIDE), (.25, HUG, 'in'), (.50, B(HUG, cr=(22, 0, 8))), (.8, Z0)), u), events=dict(strike=.25), follow=SW)
LOSTA = dict(l=V3(-.36, .96, .10))
f.clip('armoff', .5, fn=lambda p, t, u: (zput(p, B.seq(t, (0, Z0), (.10, B(Z0, cr=(4, 26, 10), dr=(-6, -20, 12), jaw=20, l=V3(-.50, 1.20, .10), lid=(-10, -10)), 'out'), (.30, B(Z0, dr=(16, -34, -6), cr=(8, 6, 0), l=V3(-.36, 1.05, .20))), (.5, Z0)), u), gone(p, 'foreL') if t >= .10 else None), events=dict(pop=.10), follow=SW)


def crawlpose(u):
    s = wave(u, 1); c = np.cos(TAU * u); return B(Z0, root=(0, .0, 0), hip=(0, -.52, -.12), hr=(66, 0, 5 * s), cr=(6, 10 * s, 8 * s), dr=(-58, 0, 10 * s), jaw=8 + 8 * abs(s), l=V3(-.24, .10 + .12 * max(c, 0), .52 + .15 * s), r=V3(.24, .10 + .12 * max(-c, 0), .52 - .15 * s), pl=(-1, .9, -.4), pr=(1, .9, -.4), wl=(-50, 0, 0), wr=(-50, 0, 0), a=V3(-.10, .16, -.62), b=V3(.10, .16, -.62), ta=60, tb=60, ka=(0, -1, 0), kb=(0, -1, 0), lid=(4, 4))


STUB = ('shinL', 'shinR'); f.clip('legoff', .7, fn=lambda p, t, u: (zput(p, B.seq(t, (0, Z0), (.10, B(Z0, hip=(0, .02, 0), dr=(20, 0, 10), jaw=22, l=V3(-.5, 1.25, .1), r=V3(.5, 1.25, .1), lid=(-14, -14)), 'out'), (.20, B(Z0, hip=(0, .0, 0), dr=(24, 0, 10), jaw=22, l=V3(-.5, 1.3, .1), r=V3(.5, 1.3, .1), lid=(-14, -14))), (.55, crawlpose(0.), 'in'), (.7, crawlpose(0.))), u), gone(p, *STUB) if t >= .10 else None), events=[(.10, 'pop'), (.55, 'land')], follow=SW, floor=None)
f.clip('crawl', 1.0, loop=True, fn=lambda p, t, u: (zput(p, crawlpose(u), u), gone(p, *STUB)), events=[(.0, 'step'), (.5, 'step')], follow=SW)


def spawn(p, t, u):                                                                                                               # out of the ground: a hand, the other hand, the head, and up
    y = key(t, (0, -1.75), (.30, -1.05, 'back'), (.45, -1.0), (.78, -.42, 'ease'), (1.0, 0, 'in'), (1.2, 0)); k = ramp(t, .78, 1.0); up = B(Z0, l=V3(-.24, 1.70, .10), r=V3(.24, 1.72, .10), pl=(-1, -.2, -.2), pr=(1, -.2, -.2), dr=(-24, 0, 8 * np.sin(t * 16)), jaw=16); ho = B(Z0, l=V3(-.40, 1.02 - y - .42 + .0, .18), r=V3(.40, 1.02 - y - .42, .18), dr=(-10, 0, 0), jaw=8)
    q = B.seq(t, (0, up), (.40, up), (.55, ho, 'ease'), (.95, B(Z0, hip=(0, -.12, 0), cr=(20, 0, 0)), 'ease'), (1.2, Z0)); q['root'] = (.05 * np.sin(t * 22) * (1 - k) * (t > .1), y, 0); zput(p, q, u)


f.clip('spawn', 1.2, fn=spawn, events=dict(land=1.0), follow=SW, floor=None)
f.clip('hurt', .25, fn=lambda p, t, u: zput(p, B.mix(Z0, B(Z0, hip=(0, -.02, -.05), cr=(-10, 10, 0), dr=(-16, -14, 14), jaw=24, l=HL + (-.10, .16, -.05), r=HR_ + (.10, .16, -.05), lid=(60, 60)), hit(u)), 0, 0), follow=SW)
f.clip('stun', 1.6, loop=True, fn=lambda p, t, u: (zput(p, B(Z0, hip=(.04 * wave(u, 1), -.07, .03 * wave(u, 1, .25)), hr=(4, 0, 8 * wave(u, 1)), cr=(8 * wave(u, 1, .25), 0, 8 * wave(u, 1)), dr=(12 * wave(u, 1, .25), 0, 18 * wave(u, 1, .1)), jaw=16, l=V3(-.40, .84, .10 + .06 * wave(u, 1)), r=V3(.40, .84, .10 - .06 * wave(u, 1)), wr=(0, 0, 0), wl=(0, 0, 0), lid=(16, 24)), u, 2), spin_eyes(p, u, 24, 2)), follow=SW)
GO = B(Z0, cr=(-8, 0, 0), hr=(-4, 0, 0), dr=(-10, 0, 0), jaw=22, l=V3(-.30, 1.62, .06), r=V3(.26, 1.70, .10), pl=(-1, -.3, 0), pr=(1, -.3, 0), wr=(0, 0, 0))
f.clip('taunt', 1.2, fn=lambda p, t, u: (zput(p, B.seq(t, (0, Z0), (.25, GO, 'back'), (.95, GO), (1.2, Z0)), u), p.move('hips', y=.05 * abs(np.sin(t * TAU * 1.67)) * bump(u, .15, .85)), p.rot('chest', 0, 0, 10 * np.sin(t * TAU * 1.67) * bump(u, .1, .9))), follow=SW)


def die(p, t, u):                                                                                                                 # the plug shoots out, he stands there amazed, tips over like a plank and sleeps
    sh = B(Z0, hip=(0, .02, 0), hr=(0, 0, 0), cr=(-6, 0, 0), dr=(-6, 0, 22), jaw=26, l=V3(-.44, 1.12, .12), r=V3(.44, 1.12, .12), lid=(-20, -20), hs=1.12); st_ = B(Z0, hip=(0, 0, 0), hr=(0, 0, 0), cr=(0, 0, 0), dr=(-4, 0, 6), jaw=2, l=V3(-.36, .86, .12), r=V3(.36, .86, .12), lid=(56, 56), wl=(0, 0, 0), wr=(0, 0, 0)); ly = B(st_, l=V3(-.10, .98, .17), r=V3(.10, 1.02, .19), pl=(-1, -.4, .1), pr=(1, -.4, .1), lid=(80, 80), wr=(-60, 0, -20), dr=(0, 0, 10))
    q = B.seq(t, (0, Z0), (.12, sh, 'out'), (.34, st_, 'ease'), (.62, st_), (.95, ly, 'ease'), (1.2, ly)); a = key(t, (.34, 0), (.75, -90, 'in'), (.86, -84, 'out'), (.95, -90, 'in')); q['rr'] = (a, 0, 0); q['root'] = (0, .165 * np.sin(np.radians(-a)), 0); zput(p, q, u)
    if t >= .12: k = min(1, (t - .12) / .22); [(p.move('plug' + b, s * 1.1 * k, .35 * k - .9 * k * k, 0), p.size('plug' + b, max(.01, 1 - k ** 3))) for b, s in (('L', -1), ('R', 1))]


f.clip('die', 1.2, fn=die, events=[(.12, 'pop'), (.75, 'land')], follow=SW)


def wake(p, t, u):
    am = B(Z0, hip=(0, .02, 0), hr=(0, 0, 0), cr=(-6, 0, 0), dr=(-8, 0, 20), jaw=26, l=V3(-.44, 1.10, .12), r=V3(.44, 1.10, .12), lid=(-20, -20), hs=1.10); lo = B(am, hip=(0, 0, 0), dr=(0, 34, 0), jaw=2, l=V3(-.36, .84, .10), r=V3(.36, .86, .12), wl=(0, 0, 0), wr=(0, 0, 0), lid=(0, 0), hs=1.); hi = B(lo, dr=(-4, 0, 10), r=V3(.42, 1.52, .16), pr=(1, -.8, 0), jaw=12, lid=(30, 30))
    q = B.seq(t, (0, Z0), (.30, B(Z0, dr=(6, 0, -26), jaw=6)), (.40, am, 'back'), (.66, lo), (.82, B(lo, dr=(0, 36, 0))), (1.02, B(lo, dr=(0, -36, 0))), (1.22, hi, 'back'), (1.6, hi), (1.8, B(lo, dr=(0, 0, 0)))); q['lid'] = V3(*q['lid']) + 70 * max(bump(t, .52, .62), bump(t, .70, .80), bump(t, .92, .99)); zput(p, q, u); p.rot('handR', 0, 0, 26 * np.sin(t * 22) * bump(t, 1.18, 1.65))
    if t >= .35: k = min(1, (t - .35) / .22); [(p.move('plug' + b, s * 1.1 * k, .35 * k - .9 * k * k, 0), p.size('plug' + b, max(.01, 1 - k ** 3))) for b, s in (('L', -1), ('R', 1))]


f.clip('wake', 1.8, fn=wake, events=dict(pop=.35), follow=SW)


def home(p, t, u):
    ft = B.walk(u, 1.1, .11, .55, 24); s = -np.cos(TAU * (u - .08)); zput(p, B(Z0, hip=(.02 * s, -.02 + .035 * abs(np.sin(TAU * (u - .1))), 0), hr=(0, 10 * s, 4 * s), cr=(-6, -14 * s, -5 * s), dr=(-6, 0, 8 * s), jaw=10, l=V3(-.36, .90 + .06 * abs(s), .02 + .24 * s), r=V3(.36, .92 + .06 * abs(s), .02 - .24 * s), wl=(0, 0, 0), wr=(0, 0, 0), lid=(28, 28), **ft), u); gone(p, 'plugL', 'plugR')


f.clip('home', 1.0, loop=True, fn=home, events=[(0., 'step'), (.5, 'step')], follow=SW)
f.hit('plugL', 'sphere', .15, (-.03, .01, .01), 'weak'); f.hit('plugR', 'sphere', .15, (.03, .01, .01), 'weak'); f.hit('head', 'capsule', (.20, .62), (0, .24, .01)); f.hit('chest', 'capsule', (.25, .62), (0, .02, .01)); f.hit('hips', 'box', (.36, .72, .28), (0, -.30, .02)); f.hit('foam', 'sphere', .20, (0, 0, .13)); f.hit('foreL', 'capsule', (.09, .42), (-.05, -.11, .03)); f.hit('footL', 'box', (.60, .30, .36), (.13, .02, .05))
f.point('earL', 'head', (-.225, 1.415, 0), model=True); f.point('earR', 'head', (.225, 1.415, 0), model=True); f.point('mouth', 'jaw', (0, 1.33, .20), model=True); f.point('handL', 'handL', B.ha + (-.02, -.08, .02), model=True); f.point('handR', 'handR', HR + (.02, -.08, .02), model=True); f.point('neck', 'chest', (0, 1.20, 0), model=True)


# ================================================================================================ pictures of the crowd, from kit.bytes only
def crowd():
    import foe_look as fl; from PIL import Image                                                                                  # noqa: E401
    K = Kit(os.path.join(f.where, 'kit.bytes')); ff = fl.FoeFile(f.where); print('pieces:', ' '.join('%s %d/%d' % (n, len(q['v']), len(q['F'])) for n, q in K.P.items())); T = lambda b, h, far: len(K.fan(b, 1, h, far)[1])                                                            # noqa: E731
    print('near', min(T(b, h, 0) for b in BODY for h in range(1, 6)), 'to', max(T(b, h, 0) for b in BODY for h in range(1, 6)), 'triangles, far', min(T(b, h, 1) for b in BODY for h in range(1, 6)), 'to', max(T(b, h, 1) for b in BODY for h in range(1, 6)), '| 36 far fans:', sum(len(K.fan(BODY[i % 4], 1, i % 5 + 1, True)[0]) for i in range(36)), 'vertices'); C = lambda v: np.array(v)                       # noqa: E731
    def near(L, b, s, h, clip, fr, pos, yaw=0., sc=1., black=0.):                                                                 # noqa: E306
        v, F, _ = K.fan(b, s, h); g = type('G', (), {})(); g.clips, g.inv, g.where = ff.clips, ff.inv, ff.where; g.P, g.N, g.UV, g.C, g.B, g.W, g.F = v['p'].astype(float), v['n'].astype(float), v['t'].astype(float), v['c'], v['b'].astype(int), v['w'].astype(int), F; L.foe(g, clip, fr, pos, yaw, scale=sc, black=black)

    def far(L, b, s, h, st, k, pos, yaw=0., sc=1., black=0.):
        v, F, Q = K.fan(b, s, h, True); q = Q[st, k]; y = np.radians(yaw); R = np.array([[np.cos(y), 0, np.sin(y)], [0, 1, 0], [-np.sin(y), 0, np.cos(y)]]); L.mesh(q[:, :3] @ R.T * sc + pos, q[:, 3:] @ R.T, v['t'].astype(float), v['c'], F, L.skin(os.path.join(ff.where, 'skin.png')), True, black)
    L = fl.Look(2600, 1500)                                                                                                       # the twenty, near
    for r in range(4):
        L.start((0, 1.35, 7.4), (0, .92, 0), 20, box=(0, r * 375, 2600, 375)); L.flat([([(-9, 0, -4), (-9, 0, 4), (9, 0, 4), (9, 0, -4)], (.27, .30, .36))])
        for i in range(10): near(L, BODY[(i + r) % 4], (i + r) % 3 + 1, (i * 2 + r) % 5 + 1, ('move', 'idle', 'sway', 'cheer')[r], i * 2 % 20, ((i - 4.5) * 1.75, 0, 0), (0, 24, -24, 160)[(i // 2 + r) % 4] if r != 0 else 0)
    L.read().save(os.path.join(f.where, 'look-twenty.png')); L.c.release()
    L = fl.Look(2400, 1500)                                                                                                       # near against far at the change-over, then the horde
    for r, d in enumerate((9, 9)):
        L.start((0, 1.65, d), (0, .95, 0), 30, box=(r * 1200, 0, 1200, 640), back=(.16, .12, .26), light=(1., .9, .95)); L.flat([([(-9, 0, -9), (-9, 0, 9), (9, 0, 9), (9, 0, -9)], (.24, .20, .36))])
        for i in range(8): (near(L, BODY[i % 4], i % 3 + 1, i % 5 + 1, 'move', 5, ((i - 3.5) * 1.05, 0, 0)) if r == 0 else far(L, BODY[i % 4], i % 3 + 1, i % 5 + 1, 0, 2, ((i - 3.5) * 1.05, 0, 0)))
    L.start((0, 1.65, 7), (0, 1.0, 0), 30, box=(0, 640, 2400, 860), back=(.16, .12, .26), light=(1., .9, .95)); L.flat([([(-19, 0, -30), (-19, 0, 9), (19, 0, 9), (19, 0, -30)], (.24, .20, .36))]); g = np.random.default_rng(2)
    for i in range(36): far(L, BODY[int(g.integers(4))], int(g.integers(3)) + 1, int(g.integers(5)) + 1, 0, 3, ((i % 9 - 4) * 1.35 + g.uniform(-.3, .3), 0, -1.0 - 3.2 * (i // 9) + g.uniform(-.5, .5)), 0, g.uniform(.92, 1.08))
    im = L.read(); fl.label(im, (8, 8), 'near, 9 m'); fl.label(im, (1208, 8), 'far copies, 9 m'); fl.label(im, (8, 648), '36 far copies, pose 3 of walk'); im.save(os.path.join(f.where, 'look-crowd.png')); L.c.release()
    L = fl.Look(8 * 300, 4 * 330)
    for st in range(4):
        for k in range(8): L.start((2.6, 1.5, 4.4), (0, .85, 0), 26, box=(k * 300, st * 330, 300, 330), back=(.36, .40, .47)); L.flat([([(-4, 0, -4), (-4, 0, 4), (4, 0, 4), (4, 0, -4)], (.27, .30, .36))]); far(L, 'abcd'[st], 1 + st % 3, 1 + st, st, k, (0, 0, 0))
    im = L.read(); [fl.label(im, (8, st * 330 + 8), K.sets[st][0]) for st in range(4)]; im.save(os.path.join(f.where, 'look-far.png')); L.c.release()


if __name__ == '__main__':
    if '--crowd' in sys.argv: crowd()
    else: f.main(); crowd() if '--look' in sys.argv else None

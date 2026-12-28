"""The head of DEADHEAD: once on its body (foes/deadhead.py), once loose (prop loosehead). Same shapes, same colors, same grin."""
from _f7 import *                                                                                                                 # noqa: F401,F403
LAV, LAVS, LAVH = '#b4a4ff', '#5a3ac8', '#f0eaff'


def head(f, C, hi=1.):
    """Builds the head with its middle at C on the bones head and jaw (they exist already). Adds eyes, lids, hairL hairR hairT."""
    C = V3(*C); c = lambda *q: C + V3(*q)                                                                                          # noqa: E731
    for q, s in (('L', 1), ('R', -1)): f.bone('eye' + q, 'head', c(s * -.060, .034, .098)); f.bone('lid' + q, 'head', c(s * -.060, .034, .098)); f.bone('hair' + q, 'head', c(s * -.13, .03, -.03))
    f.bone('hairT', 'head', c(0, .165, -.02))
    S = Sculpt(res=.0072, zone='felt', bone='head'); S.add(ell(c(0, .0, 0), (.140, .150, .132))).add(ell(c(0, -.070, .030), (.125, .070, .105)), .03).add(ell(c(0, -.040, .128), (.090, .034, .045)), .025).pair(ell(c(-.060, .072, .102), (.058, .022, .034), (0, 0, -8)), .015)
    S.add(ell(c(0, -.004, .172), (.036, .032, .056)), .014, 'nose').add(ell(c(0, -.022, .200), (.046, .042, .042)), .02, 'nose').pair(ell(c(-.152, -.010, .005), (.030, .046, .022), (0, 20, 0)), .012)
    S.cut(ell(c(0, -.100, .130), (.098, .044, .085)), .006, 'mouth').add(ell(c(0, -.140, .050), (.106, .036, .092)), .010, 'felt', 'jaw').add(ell(c(0, -.124, .100), (.088, .022, .048)), .008, 'felt', 'jaw'); f.sculpt('skull', S, tris=int(800 * hi), weights=Soft(.012), dens=1.3)
    for q, s in (('L', 1), ('R', -1)): zeye(f, 'ball' + q, c(s * -.060, .034, .098), .050, 'eye' + q, (-2, s * -8, 0), .78, '#ff4ab0', .42, .52, lid='lid', lidopen=(28, 6)[q == 'R'], lidbone='lid' + q, tilt=s * 10, n=12, glow=.5, dens=1.5)
    U = [c(-.074, -.072, .125), c(-.036, -.074, .150), c(0, -.075, .158), c(.036, -.074, .150), c(.074, -.072, .125)]; f.add('teethU', teeth(U, 5, .040, (0, -1, .1), .021, sharp=False, k=4, jitter=.25, gap=.06, flat=.55), 'tooth', 'head', line=.5, contact=0, dens=1.2)
    D = [c(-.056, -.112, .128), c(0, -.114, .148), c(.056, -.112, .128)]; f.add('teethD', teeth(D, 3, .030, (0, 1, .1), .019, sharp=False, k=4, jitter=.3, gap=.30, flat=.55), 'tooth', 'jaw', line=.5, contact=0, dens=1.2)
    # the hair: a bush on both sides, a palm tree on top, a goatee; the band around the palm tree is where a hand goes
    S = Sculpt(res=.0100, zone='hair', bone='head'); S.add(ell(c(0, .050, -.045), (.152, .126, .132))).add(ell(c(0, -.045, -.105), (.150, .125, .080)), .03)
    for s, b in ((-1, 'hairL'), (1, 'hairR')): S.add(ell(c(s * .165, .035, -.030), (.066, .080, .080)), .02, 'hair', b).add(ell(c(s * .198, -.055, -.022), (.070, .078, .078)), .015, 'hair', b).add(ell(c(s * .172, -.135, -.020), (.056, .058, .062)), .012, 'hair', b)
    S.cut(ell(c(0, -.050, .175), (.128, .140, .160)), .010); f.sculpt('bush', S, tris=int(480 * hi), weights=Soft(.05), dens=1.0, wobble=.1)
    rng = np.random.default_rng(4); H = {'hairL': [], 'hairR': [], 'head': []}
    for s, b in ((-1, 'hairL'), (1, 'hairR')):
        for a, r0, l, z in ((70, .085, .115, -.02), (38, .090, .125, -.05), (8, .085, .130, .00), (-22, .080, .130, -.05), (-55, .080, .110, .0), (20, .075, .10, .045)): a_ = np.radians(a); o = V3(s * .160, -.030, z); d = V3(s * np.cos(a_), np.sin(a_), rng.uniform(-.25, .25)); H[b].append(horn(c(*(o + d * r0 * .55)), c(*(o + d * (r0 + l * .75))), .040, V3(0, .022 * np.sign(a - 5), 0), 5, 4, .7))
    for x, y, z in ((-.10, -.12, -.20), (0, -.02, -.25), (.10, -.12, -.20), (.0, -.19, -.16)): H['head'].append(horn(c(x * .7, y * .8, z * .55), c(x * 1.25, y * 1.1 - .02, z * .98), .046, (0, .02, 0), 5, 4, .7))
    for b, q in H.items(): f.add('tufts' + b[4:], merge(*q), 'hair', b, line=.8, contact=.4)
    f.add('palm', merge(*[horn(c(x * .25, .155, -.02 + z * .25), c(x, y, z - .02), .030, (-x * .30, .035, -z * .3), 5, 4, .65) for x, y, z in ((0, .335, .0), (-.085, .300, .035), (.085, .305, .030), (-.050, .310, -.075), (.060, .300, -.080), (0, .285, .085))]), 'hair', 'hairT', line=.8, contact=.4)
    f.add('scrunch', ring(c(0, .178, -.02), .036, .023, 10, 5), 'grab', 'hairT', line=.7, contact=0); f.add('goatee', merge(horn(c(0, -.160, .100), c(.006, -.262, .128), .034, (0, 0, -.015), 6, 4, .5), horn(c(-.03, -.158, .095), c(-.045, -.212, .108), .022, n=5, rows=3), horn(c(.03, -.158, .095), c(.045, -.212, .108), .022, n=5, rows=3)), 'hair', 'jaw', line=.7, contact=.3)
    f.add('brows', merge(*[pipe([c(s * .118, .078, .100), c(s * .070, .104, .125), c(s * .022, .088, .136)], [.011, .020, .012], 6, 5) for s in (-1, 1)]), 'hair', 'head', line=.6, contact=.3)
    f.add('band', turned([(.146, -.020), (.158, -.016), (.158, .016), (.142, .020)], 14, zones=['band'] * 3, edge=70, shape=lambda a, y: 1 + .0 * a).at((0, 0, 0), (-10, 0, 0), scale=(1., 1., .76)).at(c(0, .104, -.026)), 'band', 'head', line=.7, contact=.4)
    f.add('gem', globe(c(0, .126, .096), (.036, .036, .022), 9, 5).at((0, 0, 0)), 'gem', 'head', line=.8, contact=0); f.add('knot', merge(horn(c(.150, .095, .02), c(.235, .010, .065), .024, (0, .02, 0), 5, 4, .4), horn(c(.150, .095, .02), c(.225, .055, .100), .020, (0, .02, 0), 5, 4, .4)), 'band', 'hairR', line=.6, contact=.3)
    f.add('screw', turned([(0, -.225), (.022, -.225), (.034, -.212), (.052, -.206), (.044, -.196), (.056, -.188), (.046, -.178), (.060, -.168), (.050, -.158), (.064, -.146), (.05, -.13), (0, -.13)], 9).at(C), 'brass', 'head', line=.8, contact=.4)
    N0 = dict(grime=0, scuff=0); f.coat('felt', LAV, shade=LAVS, hi=LAVH, dots=.85, solid=.45, grime=.08, scuff=0, shine=.03, glow=.06); f.coat('nose', '#8a6cf6', shade='#3a1aa0', hi='#e0d4ff', shine=.25, **N0); f.coat('mouth', '#5a0a44', shade='#2c0420', light=0, **N0); f.coat('lid', '#7a5af0', shade='#3a1aa0', hi='#c8b8ff', light=0, ao=.2, crease=0, **N0); f.coat('tooth', '#fff6de', shade='#d0a8d8', ao=.1, glow=.30, **N0)
    f.coat('hair', '#ff7212', shade='#a01a3c', hi='#ffd890', dots=.85, solid=.4, **N0); f.coat('grab', YEL_, shade='#c86a10', hi='#fffbd0', glow=.75, ao=.1, crease=.2, dots=.5, solid=.2, shine=.2, **N0); f.coat('band', '#18c8c0', shade='#0a4a90', hi='#c0fff4', **N0); f.coat('brass', '#ffb02a', shade='#b04a1c', hi='#fff2b0', shine=.6, **N0); green(f, 'gem', glow=.95)


YEL_ = '#ffd21a'


def paint(t, C):
    """Freckles, cheeks and the thread around the neck: called from @f.under."""
    q = t.P - V3(*C); k = t.at('skull') * t.at('felt'); x, y, z = q.T; t.fill(k * ss(.050, .020, np.linalg.norm((np.abs(x) - .104, y + .040, z - .085), axis=0)) * .8, '#ff8ad8'); h = t.at('hair'); t.fill(h * t.bands(np.hypot(x, y) * .30 + np.arctan2(x, y) * .055 + t.noise(8, 2, 5) * .02, .036, .20, .3), '#e0480c'); g = t.at('gem'); t.fill(g * t.edge(np.abs(np.hypot(x, y - .126) - .017) - .003), '#3a9a10')

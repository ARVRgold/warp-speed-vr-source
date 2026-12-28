"""THE ANGLER, boss of floor 5: a talent agent of fourteen meters. Half of him is mouth. Pinstripe suit, shirt collar, a tie that hangs in the current, gold teeth, a toupee of kelp that never sits right, a cigar,
hands that are fins with cuffs and a ring. Out of his forehead grows a fishing rod, and on its line hangs what every singer wants: a golden microphone. Origin in the middle of the body, he looks along +Z."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))                                                    # noqa: E401,E702
from _f5 import *                                                                                                                 # noqa: F401,F403

f = Foe('angler', 'THE ANGLER', 'Kid, he can make you HUGE. He is speaking of himself.', floor=FLOOR, size=14., radius=3.2, height=7., tex=2048, pen=.030, accent='#ffc83a', stats=dict(hp=6800, speed=3.), stride=6., aim='head', aimLimit=(22, 18), outline=3., pitch=8.5, ground=False); manyhits()
f.bone('root', None, (0, 0, 0)); f.bone('body', 'root', (0, .15, -.2)); f.bone('head', 'body', (0, .2, .6)); f.bone('jaw', 'head', (0, -.25, 1.9)); f.bone('tongue', 'jaw', (0, -.95, 3.1))
f.bone('tail1', 'body', (0, .2, -2.0)); f.bone('tail2', 'tail1', (0, .27, -3.3)); f.bone('tail3', 'tail2', (0, .32, -4.4)); f.bone('fluke', 'tail3', (0, .35, -5.2)); f.bone('dors', 'body', (0, 2.6, -1.4))
f.bone('rod0', 'head', (0, 2.05, 4.15)); f.bone('rod1', 'rod0', (0, 3.75, 4.60)); f.bone('rod2', 'rod1', (0, 4.80, 5.70)); f.bone('rod3', 'rod2', (0, 5.02, 7.00)); f.bone('line', 'rod3', (0, 5.05, 8.05)); f.bone('mic', 'line', (0, 4.34, 8.05))
f.bone('wig0', 'head', (0, 2.60, 2.2)); f.bone('wig1', 'wig0', (0, 2.9, 1.0)); f.bone('tie0', 'body', (0, -2.45, .85)); f.bone('tie1', 'tie0', (0, -3.35, .70)); f.bone('tie2', 'tie1', (0, -4.25, .35)); f.bone('cigar', 'head', (1.62, -.22, 4.85))
CT = V3(2.55, .10, 6.75); BU = V3(4.2, 2.2, 8.4); f.bone('bub1', 'head', BU); f.bone('bub2', 'head', BU)
W0, W1 = V3(-2.35, -1.00, -.25), V3(-3.35, -1.42, -.55); DV, SV = V3(-.86, -.38, -.34), V3(-.22, .78, .60); DV /= np.linalg.norm(DV); SV = SV - DV * (DV @ SV); SV /= np.linalg.norm(SV); NV = np.cross(SV, DV)
for s, q in ((-1, 'L'), (1, 'R')): m = V3(-s, 1, 1); f.bone('fin' + q, 'body', W0 * m); f.bone('hand' + q, 'fin' + q, W1 * m); f.bone('fing' + q, 'hand' + q, (W1 + DV * 1.05) * m); f.bone('brow' + q, 'head', (s * 1.45, 2.55, 4.35))

# ---- the face: brow, snout, an underbite like a drawer. One skin, the cheeks stretch
UP = [(-2.12, .34, 3.05), (-1.98, .12, 4.20), (-1.30, -.06, 5.25), (0, -.12, 5.72), (1.30, -.06, 5.25), (1.98, .12, 4.20), (2.12, .34, 3.05)]; LOW = [(-2.12, .06, 3.05), (-2.10, -.62, 4.30), (-1.42, -1.00, 5.62), (0, -1.10, 6.22), (1.42, -1.00, 5.62), (2.10, -.62, 4.30), (2.12, .06, 3.05)]
S = Sculpt(res=.0795, zone='face', bone='head')
S.add(ell((0, .30, 1.7), (2.70, 2.60, 3.35))).add(ell((0, .85, 4.00), (2.15, 1.02, 1.72)), .55).pair(ell((-1.42, 2.00, 3.75), (1.05, .62, .95), (0, -12, 0)), .35, 'face', 'head').add(ell((0, .98, 5.55), (.62, .42, .42)), .30, 'face', 'head')
S.add(ell((0, -1.45, 3.75), (2.32, 1.02, 2.62)), .30, 'face', 'jaw').add(ell((0, -2.05, 2.2), (2.05, .85, 1.9)), .40, 'face', 'jaw')
S.cut(ell((0, -.46, 4.35), (1.98, .52, 3.1), (7, 0, 0)), .06, 'maw', 'head').cut(cone((0, -.42, 3.2), (0, -.25, .9), .92, .50), .25, 'throat', 'head')
S.add(tube(UP, [.20, .27, .30, .31, .30, .27, .20], 24), .08, 'lip', 'head').add(tube(LOW, [.20, .28, .33, .35, .33, .28, .20], 24), .08, 'lip', 'jaw')
S.pair(cone((-.26, .92, 5.72), (-.30, .84, 5.98), .16, .13), .10, 'face', 'head').pair(ball((-.31, .82, 6.06), .085), .03, 'throat', 'head', op=1)
for x, y, z, r in ((1.75, -1.55, 5.0, .17), (-1.2, -1.95, 5.3, .13), (2.42, .75, 2.9, .16), (-2.35, 1.15, 2.6, .20), (.7, 1.55, 5.05, .13), (-.95, -2.35, 4.3, .15)): p_, n_ = onskin(S, (0, .1, 2.6), np.array((x, y - .1, z - 2.6))); S.add(ball(p_, r), .06, 'wart', 'jaw' if y < -1 else 'head')
f.sculpt('skull', S, tris=5600, weights=Soft(.42), dens=1.12, maxedge=.75, contact=.6)
f.add('tongue', globe((0, -1.02, 4.30), (1.15, .30, 1.65), 14, 9), 'tongue', 'tongue', line=1., contact=.4)

# ---- the suit: rear half, cut flat where the collar covers the seam
B = Sculpt(res=.085, zone='suit', bone='body'); B.add(ell((0, .12, -.6), (2.80, 2.70, 2.9))).add(cone((0, .22, -2.0), (0, .35, -5.15), 1.80, .40), .9).keep(plane((0, 0, 1), .30), .06)
f.sculpt('suit', B, tris=2700, weights=lambda V: (lambda z: (lambda a, b, c: dict(body=1 - a, tail1=a * (1 - b), tail2=a * b * (1 - c), tail3=a * b * c))(ss(-1.4, -2.6, z), ss(-2.7, -3.9, z), ss(-3.9, -4.9, z)))(V[:, 2]), dens=.92, maxedge=.9, contact=.6)


def collar(u, v):
    a = np.radians(9 + 342 * u); k = np.exp(-(np.minimum(u, 1 - u) / .085) ** 2); r = 2.62 + .34 * v + .10 * k; w = .85 + 1.05 * k; return np.stack([-np.sin(a) * r, .14 - np.cos(a) * r * .975 - .10 * k * v, .05 + w * v ** .9], 1)


f.add('collar', sheet(collar, 34, 4, .10), 'shirt', lambda V: (lambda k: dict(body=1 - k, head=k))(.75 * ss(.0, .9, V[:, 2])), line=1., contact=.12, dens=.9)
f.add('knot', turned([(0, .40), (.36, .36), (.46, .10), (.34, -.30), (.24, -.42), (0, -.44)][::-1], 8, at=(0, -2.62, .95), deg=(14, 0, 0), scale=(1, 1, .7)), 'tie', 'tie0', line=1., contact=.4)
TIE = lambda u, v: np.stack([(u - .5) * 2 * (np.interp(v, [0, .80, 1], [.24, .66, .02])), -2.95 - 2.75 * v, .82 - .10 * v - .75 * v ** 2 + .10 * np.cos((u - .5) * 3)], 1)      # noqa: E731
f.add('tie', sheet(TIE, 4, 12, .10, zones=('tie', 'tie')), 'tie', Chain(['tie0', 'tie1', 'tie2'], (0, -5.6, .0), .8), line=1., contact=.3, wobble=lambda V: .5 * ss(-3.2, -5.4, V[:, 1])); f.add('pin', rounded((.95, .15, .12), .04, at=(0, -3.62, .74)), 'gold', 'tie1', line=.7, contact=.3)
f.add('buttons', same([turned([(0, 0), (.20, 0), (.22, .06), (.15, .10), (0, .08)], 10, at=onskin(B, (0, 0, z), (0, -1, 0))[0], R=look(onskin(B, (0, 0, z), (0, -1, 0))[1])) for z in (-1.85, -2.55, -3.2)]), 'gold', lambda V: (lambda k: dict(body=1 - k, tail1=k))(ss(-1.4, -2.6, V[:, 2])), line=.7, contact=.4)
LAMPS = [onskin(B, (0, .15, z), (s * np.cos(np.radians(h)), np.sin(np.radians(h)), 0)) for s in (-1, 1) for z, h in ((-.45, 12), (-1.05, 5), (-1.65, 0), (-2.25, -2), (-2.85, -2), (-3.4, 0), (-3.9, 3), (-4.4, 7))]
f.add('lamps', same([globe(p, (.15, .15, .06), 8, 5, R=turnto((0, 0, 1), (0, 1, 0), n, (0, 1, .01))) for p, n in LAMPS]), 'lamp', lambda V: (lambda z: (lambda a, b, c: dict(body=1 - a, tail1=a * (1 - b), tail2=a * b * (1 - c), tail3=a * b * c))(ss(-1.4, -2.6, z), ss(-2.7, -3.9, z), ss(-3.9, -4.9, z)))(V[:, 2]), line=.6, contact=.3)
PK = onskin(B, (0, .15, -.75), (-1, .42, 0)); PR_ = turnto((0, 0, 1), (0, 1, 0), PK[1], (0, 1, 0)); f.add('pocket', merge(plate([(-.55, .06), (.55, .06), (.52, -.10), (-.52, -.10)], .10, .03).zoned('lining'), plate([(-.46, 0), (-.40, .52), (-.20, .30), (.02, .74), (.20, .34), (.42, .50), (.46, 0)], .08, .02, at=(0, .02, -.02)).zoned('hanky')).at(PK[0], R=PR_), 'hanky', 'body', line=.8, contact=.5)

# ---- teeth of gold: needles, no two alike; the lower ones stand before the upper lip
g = np.random.default_rng(5); q_ = lambda path, t: np.array([np.interp(t, np.linspace(0, 1, 7), [p[i] for p in path]) for i in range(3)])      # noqa: E731
UT = [horn(q_(UP, t) + (0, -.10, -.14), q_(UP, t) + (g.uniform(-.10, .10), -L, -.20 + g.uniform(-.1, .12)), .155 if L > .8 else .13, (0, 0, .10), 6, 4, .8) for t, L in zip(np.linspace(.13, .87, 10), (.62, .95, .70, 1.20, .85, 1.02, .60, 1.12, .78, .66))]
LT = [horn(q_(LOW, t) + (0, .10, .02), q_(LOW, t) + (g.uniform(-.12, .12), L, .22 + g.uniform(-.1, .1)), .165 if L > .8 else .135, (0, 0, .12), 6, 4, .8) for t, L in zip(np.linspace(.10, .90, 11), (.55, .92, 1.15, .72, 1.42, .95, 1.25, .66, 1.36, .88, .60))]
f.add('teethU', same(UT), 'gold', 'head', line=.8, contact=.3, dens=1.1); f.add('teethL', same(LT), 'gold', 'jaw', line=.8, contact=.3, dens=1.1)

# ---- eyes, brows of weed, the kelp on top
f.eye('eyeL', (-1.46, 1.62, 4.02), .86, 'head', deg=(2, -13, 0), flat=.9, iris='#ffd02a', pupil=.26, irisr=.60, white='#eafff0', lid='#7a2ab8', lidopen=30, lidtilt=6, low='#7a2ab8', lowopen=44, glow=1., veins=7, n=18, dens=1.35)
for n in ('eyeL', 'lidL', 'lowL'): f.get(n).contact = 0
f.coats_['eyeL'].ao = 0
f.add('browL', pipe([(-2.42, 2.50, 3.75), (-1.95, 2.82, 4.30), (-1.35, 2.82, 4.68), (-.62, 2.46, 4.80)], [.10, .24, .30, .14], 7, 9), 'kelp', 'browL', line=.9, contact=.4, wobble=.3); f.mirror('browL')
S = Sculpt(res=.075, zone='kelp', bone='wig0'); S.add(ell((.08, 2.62, 2.10), (1.75, .50, 1.60), (-8, 0, -4))).add(ell((.15, 2.85, 1.10), (1.40, .42, 1.10), (6, 0, 0)), .25, 'kelp', 'wig1')
f.sculpt('wig', S, tris=900, weights=Soft(.5), line=1., contact=.6, dens=.9); ST = []
for k, (a, L, y) in enumerate(((-100, 1.25, 2.30), (-76, 1.5, 2.35), (-52, 1.35, 2.45), (-26, 1.2, 2.6), (2, 1.3, 2.62), (30, 1.15, 2.55), (56, 1.45, 2.42), (82, 1.3, 2.34), (106, 1.5, 2.28), (128, 1.7, 2.35), (150, 1.9, 2.5), (178, 2.2, 2.62), (-154, 1.9, 2.5), (-128, 1.6, 2.35))):
    d = V3(np.sin(np.radians(a)), 0, np.cos(np.radians(a))); b = V3(.1, y + .12, 1.75) + d * (1.20, 0, 1.25); ST.append(horn(b, b + d * L + (0, -.50 + .12 * (k % 3), -.30), .30, (d * .1 + (0, .28, 0)), 6, 6, .42, .55))
for n_, r0, L0, y0, ph in ((11, .78, 1.05, 2.86, 12), (7, .30, .95, 3.04, 40)):
    for k in range(n_): a = np.radians(k * 360 / n_ + ph); d = V3(np.sin(a), 0, np.cos(a)); b = V3(.1, y0, 1.72) + d * r0; ST.append(horn(b, b + d * L0 * (1 + .25 * (k % 2)) + (.10 * np.cos(a * 3), -.22 - .06 * (k % 3), -.12), .27, d * .08 + (0, .26, 0), 6, 6, .42, .55))
f.add('strands', same(ST), 'kelp', lambda V: (lambda k: dict(wig0=1 - k, wig1=k))(ss(1.6, .4, V[:, 2])), line=.9, contact=.3, wobble=lambda V: .6 * ss(1.3, 2.6, np.hypot(V[:, 0], V[:, 2] - 1.75)))

# ---- the rod, the reel, the microphone
ROD = [(0, 1.95, 4.05), (0, 3.0, 4.28), (0, 4.25, 4.85), (0, 5.10, 5.95), (0, 5.28, 7.10), (0, 5.05, 8.02)]; RB = ['rod0', 'rod1', 'rod2', 'rod3']
f.add('rod', pipe(ROD, [.27, .19, .155, .12, .085, .055], 9, 26), 'rod', Chain(RB, ROD[-1], .8), line=1., contact=.4); f.add('rings', [ring(q, r, .05, 10, 5, R_) for q, r, R_ in (((0, 2.72, 4.20), .24, (12, 0, 0)), ((0, 4.25, 4.85), .20, (42, 0, 0)), ((0, 5.12, 6.05), .17, (80, 0, 0)), ((0, 5.05, 8.0), .13, (0, 0, 90)))], 'gold', Chain(RB, ROD[-1], .8), line=.6, contact=.3)
f.add('reel', merge(turned([(0, -.30), (.42, -.30), (.42, -.22), (.24, -.18), (.24, .18), (.42, .22), (.42, .30), (0, .30)], 14, at=(0, 3.05, 3.86), axis=(1, 0, 0), zones=['gold'] * 2 + ['line'] * 3 + ['gold'] * 2), pipe([(.30, 3.05, 3.86), (.46, 3.05, 3.86), (.50, 3.34, 3.72)], .055, 5, 4, cap='flat').zoned('gold'), globe((.52, 3.40, 3.70), .11, 8, 5).zoned('lining')), 'gold', 'rod0', line=.8, contact=.4)
f.add('string', pipe([(0, 5.05, 8.02), (0, 4.7, 8.06), (0, 4.32, 8.05)], .030, 5, 5, cap='flat'), 'line', Chain(['line', 'mic'], (0, 2.6, 8.05), .5), line=.5, contact=0)
MC = V3(0, 2.55, 8.05); f.add('mic', turned([(0, .36), (.44, .38), (.50, .46), (.50, .58), (.37, .63), (.33, .98), (.27, 1.55), (.27, 1.66), (.17, 1.74), (.08, 1.80), (0, 1.81)], 14, at=MC, zones=['gold'] * 4 + ['micb', 'micb'] + ['gold'] * 4), 'gold', 'mic', line=.9, contact=.3, dens=1.5)
f.add('grill', globe(MC, (.62, .62, .60), 18, 12, (90, 0, 0)), 'grill', 'mic', line=1., contact=.2, dens=1.7); f.add('belt', ring(MC, .625, .065, 18, 5), 'gold', 'mic', line=.7, contact=.2, dens=1.4)

# ---- cigar and bubbles
f.add('cigar', merge(pipe([(1.50, -.26, 4.65), (2.05, -.06, 5.75), CT], [.15, .235, .20], 9, 6, cap='flat').zoned('cigar'), ring((1.80, -.15, 5.22), .215, .045, 12, 5, (64, 27, 0)).zoned('gold'), globe(CT, .205, 9, 6).zoned('ember')), 'cigar', 'cigar', line=.9, contact=.3)
f.add('bub1', globe(BU, .30, 10, 7), 'bub', 'bub1', line=.6, contact=0, dens=.5); f.add('bub2', globe(BU, .20, 10, 7), 'bub', 'bub2', line=.6, contact=0, dens=.5); ghost(f, 'bub1', 'bub2', 'eyeL', 'eyeR')

# ---- fins: sleeves, cuffs, hands; the back fin, the tail
f.add('sleeveL', pipe([W0 + (.75, .32, .10), W0 + (.1, .05, 0), (W0 + W1) / 2, W1 + DV * .05], [1.02, .95, .74, .62], 12, 7, cap='flat'), 'suit', Chain(['body', 'finL', 'handL'], tuple(W1 + DV * 2), .6), line=1., contact=.5, dens=.9); f.mirror('sleeveL')
f.add('cuffL', turned([(.40, -.12), (.70, -.14), (.76, -.08), (.78, .24), (.70, .28), (.40, .26)], 14, at=W1 + DV * .02, R=look(DV)), 'shirt', 'handL', line=.9, contact=.5); f.mirror('cuffL'); f.add('linkL', globe(W1 + DV * .12 + NV * .78, (.15, .15, .10), 8, 5, R=turnto((0, 0, 1), (0, 1, 0), NV, DV)), 'gold', 'handL', line=.5, contact=.3); f.mirror('linkL')


def hand(u, v):
    w = np.cos(TAU * 4 * u); a = np.radians(-54 + 108 * u); L = 2.75 * (.80 + .20 * w * v) * (1 - .10 * (2 * u - 1) ** 2); q = W1 + DV * .15; return q + DV * (L * v * np.cos(a))[:, None] + SV * (L * v * np.sin(a) + (u - .5) * .86 * (1 - v))[:, None] + NV * (.11 * w * np.sin(np.pi * np.clip(v, 0, 1)) ** .5 - .30 * v ** 2)[:, None]


f.add('handL', sheet(hand, 24, 6, .13), 'fin', lambda V: (lambda k: dict(handL=1 - k, fingL=k))(ss(.5, 1.5, (V - W1) @ DV)), line=1., contact=.4, wobble=lambda V: .25 * ss(1., 2.3, (V - W1) @ DV)); f.mirror('handL')
RQ = hand(np.array([.75]), np.array([.50]))[0]; f.add('ringL', merge(pipe([RQ + SV * (np.cos(a) * .27) + NV * (np.sin(a) * .19) for a in np.arange(12) / 12 * TAU], .065, 5, 12, closed=True).zoned('gold'), rounded((.26, .26, .20), .07).at(RQ + NV * .24, R=turnto((0, 0, 1), (0, 1, 0), NV, DV)).zoned('gem')), 'gold', 'fingL', line=.6, contact=.3); f.mirror('ringL')
DZ = np.linspace(.0, -4.5, 25); DY = np.array([onskin(B, (0, .2, z), (0, 1, 0))[0][1] for z in DZ])


def dorsal(u, v): z = 0. - 4.5 * u; w = np.cos(TAU * 6 * u); h = (1.55 * np.sin(np.pi * (.12 + .80 * u)) ** .7 + .10) * (1 + .20 * w * v); return np.stack([.03 * w * v, np.interp(-z, -DZ, DY) - .12 + h * v, z - .85 * v * (1 - .3 * u)], 1)
f.add('dorsal', sheet(dorsal, 24, 4, .11), 'fin', lambda V: (lambda z: (lambda a, b, c, d: dict(dors=a * (1 - b), body=(1 - a) * (1 - b), tail1=b * (1 - c), tail2=b * c * (1 - d), tail3=b * c * d))(ss(2.2, 3.3, V[:, 1]), ss(-1.4, -2.8, z), ss(-2.9, -4.1, z), ss(-4.1, -5.1, z)))(V[:, 2]), line=1., contact=.5, wobble=lambda V: .2 * ss(3., 4., V[:, 1]))


def fluke(u, v): a = np.radians(-68 + 136 * u); w = np.cos(TAU * 6 * u); L = 2.45 * (.82 + .18 * w * v) * (1 + .16 * (2 * u - 1) ** 2); return np.stack([.05 * w * v, .36 + L * v * np.sin(a) + (u - .5) * .62 * (1 - v), -4.92 - L * v * np.cos(a) * .92], 1)
f.add('fluke', sheet(fluke, 24, 5, .11), 'fin', lambda V: (lambda k: dict(tail3=1 - k, fluke=k))(ss(-5.0, -5.7, V[:, 2])), line=1., contact=.4, wobble=lambda V: .25 * ss(-5.8, -7.2, V[:, 2]))

N0 = dict(grime=0, scuff=0)
f.coat('face', '#2fb09c', shade='#1c2a86', hi='#c0ffe4', shine=.20, glow=.10, dots=.85, solid=.45, ao=.8, **N0); f.coat('wart', '#c8f07a', shade='#2f8a7a', hi='#ffffd0', shine=.3, glow=.25, **N0); f.coat('lip', '#d83aa8', shade='#6a1290', hi='#ffc0f0', shine=.45, glow=.28, **N0); f.coat('maw', '#7a1264', shade='#34053e', light=0, shine=0, glow=1., ao=.4, crease=0, **N0); f.coat('throat', '#4a0a58', shade='#1c0228', light=0, shine=0, glow=1., ao=.5, crease=0, **N0)
f.coat('tongue', '#ff6ab8', shade='#9a1a80', hi='#ffd0ea', shine=.45, glow=.28, ao=.4, **N0); f.coat('suit', '#2c229a', shade='#120a52', hi='#8a80ff', shine=.10, glow=.08, dots=.8, solid=.5, **N0); f.coat('shirt', '#fbf6ff', shade='#9a8ae0', hi='#ffffff', glow=.35, dots=.7, solid=.3, light=.3, **N0); f.coat('tie', '#ff4ab0', shade='#8a1290', hi='#ffc8ee', shine=.25, glow=.30, **N0)
f.coat('gold', '#ffc62a', shade='#c0541a', hi='#fffbd0', shine=.75, glow=.42, ao=.4, **N0); f.coat('lamp', '#7affe0', shade='#2ac0d8', hi='#ffffff', glow=1., ao=0, line=.5, **N0); f.coat('hanky', '#ff7ad0', shade='#a02ab0', hi='#ffe0f8', glow=.3, **N0); f.coat('lining', '#ff4ab0', shade='#8a1290', glow=.25, **N0)
f.coat('kelp', '#c8761e', shade='#5a2060', hi='#ffe08a', shine=.22, glow=.12, dots=.8, **N0); f.coat('rod', '#ff9a4a', shade='#8a2a5a', hi='#ffe8b0', shine=.3, glow=.20, **N0); f.coat('line', '#fff6d0', shade='#d0a0e0', glow=.8, ao=0, **N0); f.coat('micb', '#ffb81a', shade='#b8481a', hi='#fff6b0', shine=.8, glow=.45, ao=.3, **N0); f.coat('grill', '#ff3a22', shade='#c80a28', hi='#ffe8b0', glow=1., ao=0, shine=.6, crease=0, **N0); f.coat('cigar', '#a8552a', shade='#4a1838', hi='#f0b080', glow=.05, **N0); f.coat('ember', '#ffb03a', shade='#ff6a1a', hi='#fff6c0', glow=1., ao=0, line=.5, **N0)
f.coat('bub', '#c8f4ff', shade='#6ac0ff', hi='#ffffff', shine=.9, glow=.6, ao=0, **N0); f.coat('fin', '#8a4aff', shade='#3a1aa8', hi='#e0c8ff', shine=.12, glow=.34, dots=.8, **N0); f.coat('gem', '#7affe0', shade='#1a9ad0', hi='#ffffff', glow=.8, shine=.8, **N0)
for z in ('lidL', 'lowL'): f.coats_[z].glow = .22


@f.under
def pattern(t):
    P = t.P; X = np.abs(P[:, 0]); s = t.at('suit'); a = np.arctan2(P[:, 0], P[:, 1] - .2); m = (np.abs(P[:, 0]) < 2.86) * (P[:, 2] < .5); ar = np.where(P[:, 0] < 0, P @ SV, (P * (-1, 1, 1)) @ SV)
    body = np.linalg.norm(P[:, :2] - (0, .2), axis=1); sl = X > 2.35; sl = sl * (P[:, 1] < -.35) * (P[:, 2] > -1.4); st = np.where(sl, np.mod(ar * 2.6 + 50, 1), np.mod(a / TAU * 44 + 50, 1)); w = np.where(sl, .13, np.clip(.30 / np.maximum(body, .4), .09, .34) * .9)
    t.fill(s * m * t.edge((np.abs(st - .5) - w / 2) * .4), '#c8b8ff')
    # shirt front and lapels, seen from below
    b = np.pi - np.abs(a); v = np.interp(-P[:, 2], [-.4, 2.6], [.62, .0]); q = (P[:, 1] < 0) * (P[:, 2] < .5) * (1 - sl); t.fill(s * q * t.edge(b * body - (v * 2.6 + .62)) * (P[:, 2] > -2.7), '#3a2ec8'); t.fill(s * q * t.edge(np.abs(b * body - (v * 2.6 + .62)) - .03) * (P[:, 2] > -2.7), '#ff7ad0'); t.fill(s * q * t.edge(b * body - v * 2.6), '#fbf6ff'); t.fill(s * q * t.line(b * body - v * 2.6, .03), '#120a52')
    # the face: pale round the mouth, blotches, bags under the eyes
    h = t.at('face'); t.fill(h * ss(-1.3, -2.4, P[:, 1]) * .85, '#9af0c0'); [t.fill(h * t.edge(np.linalg.norm((P - c) * (1, 1, .8), axis=1) - r + .05 * np.sin(P[:, 0] * 9) * np.cos(P[:, 2] * 8)), '#1f8a94') for c, r in ((V3(2.2, 1.35, 2.0), .55), (V3(-2.3, .9, 1.4), .62), (V3(1.2, 2.55, 2.9), .4), (V3(-2.2, -1.2, 3.0), .5), (V3(1.7, -1.9, 3.6), .42), (V3(2.55, .0, 1.4), .4), (V3(-.4, 1.9, 4.9), .28), (V3(-1.1, -2.3, 5.0), .3))]
    t.fill(h * t.edge(np.linalg.norm((X - 1.62, (P[:, 1] - .78) * 2.1, (P[:, 2] - 4.5) * .8), axis=0) - .72), '#5a6ad0')
    f_ = t.at('fin'); FL = (P[:, 2] < -4.9); u = np.where(FL, np.arctan2(P[:, 1] - .36, -(P[:, 2] + 4.92)) / np.radians(136) * 6, np.where((P[:, 1] > 1.) & (X < .6), -P[:, 2] / 4.5 * 6 - .8 * (P[:, 1] - 2.2) / 4.5 * 6 * .85, 0)); QH = np.where(P[:, :1] < 0, P, P * (-1, 1, 1)) - (W1 + DV * .15); uh = np.arctan2(QH @ SV, QH @ DV + .35) / np.radians(108) * 4; u = np.where(X > 2.2, uh, u); t.fill(f_ * t.edge((np.abs(np.mod(u + .5, 1) - .5) - .13) * .5), '#b88aff'); t.fill(f_ * t.line((np.abs(np.mod(u + .5, 1) - .5) - .13) * .5, .018), '#2a1288')
    rim = np.where(FL, np.hypot(P[:, 1] - .36, P[:, 2] + 4.92) - 1.95, np.where(X > 2.2, np.linalg.norm(QH, axis=1) - 1.85, -1)); t.fill(f_ * ss(0, .35, rim) * .9, '#ff7ad0')
    k = t.at('kelp'); t.fill(k * t.edge(.10 - np.abs(np.mod(np.arctan2(P[:, 0] - .1, P[:, 2] - 1.75) * 7 + 1.2 * np.sin(np.hypot(P[:, 0], P[:, 2] - 1.75) * 5), 1) - .5) * .5) * .9, '#e8a83a'); t.fill(k * ss(1.75, 2.6, np.hypot(P[:, 0] - .1, P[:, 2] - 1.75)) * .8, '#b8e03a')
    T_ = t.at('tie'); t.fill(T_ * t.bands(P[:, 1] + P[:, 0] * .8, .62, .34), '#7a2ae0'); t.fill(T_ * t.bands(P[:, 1] + P[:, 0] * .8 + .20, .62, .08), '#fff0a0'); r = t.at('rod'); t.fill(r * t.bands(P[:, 1] * .7 + P[:, 2] * .7, .62, .14), '#8a2a5a')
    G_ = t.at('grill'); q = (P - MC) / .62; la = np.arcsin(np.clip(q[:, 1], -1, 1)); lo = np.arctan2(q[:, 0], q[:, 2]); g1 = np.minimum(np.abs(np.mod((la * 7 / np.pi * 1.6 + lo * 14 / TAU), 1) - .5), np.abs(np.mod((la * 7 / np.pi * 1.6 - lo * 14 / TAU), 1) - .5)); t.fill(G_ * t.edge((.13 - (.5 - g1)) * .3) * 0, '#ffd23a'); t.fill(G_ * (g1 > .30), '#ffc62a'); t.fill(G_ * (g1 > .36) * (q[:, 1] > .1), '#fff2a0')
    k = t.at('micb'); t.fill(k * t.bands(P[:, 1], .17, .22), '#c8541a'); c = t.at('cigar'); t.fill(c * t.bands(P[:, 2] + P[:, 0] * .8, .42, .12), '#7a3524'); o = t.at('tongue'); t.fill(o * t.edge(np.abs(P[:, 0]) - .035), '#c02a90')


@f.over
def ink(t):
    for s in (-1, 1):
        [t.stroke([(s * (2.55 - .05 * k), 1.25 - .1 * k, .95 + .38 * k), (s * (2.74 - .05 * k), .35, 1.10 + .38 * k), (s * (2.55 - .05 * k), -.55 - .05 * k, .98 + .38 * k)], .035, '#1c2a86', on='face') for k in range(3)]                    # gills
        t.stroke([(s * 2.30, .62, 2.75), (s * 2.46, .30, 3.05), (s * 2.34, -.10, 3.0)], .03, '#1c2a86', on='face')
    m = t.at('maw'); z = t.P[:, 2]; t.fill(m * ss(3.3, 1.9, z), '#4a0850'); t.fill(m * ss(2.3, 1.2, z), '#22022c')                    # the floor of the mouth goes dark towards the gullet
    t.spots(90, (.03, .07), '#a0ffd8', 'face'); [t.stroke([(x0, 1.75, 5.02), (x0 * 1.25, 1.95 + .06 * k, 4.72)], .022, '#1c2a86', on='face') for k, x0 in enumerate((-.3, 0., .3))]


# ================================================================================================ moves
FO = [(['rod1', 'rod2', 'rod3'], 1.5, .25, .5), (['line', 'mic'], 1.0, .16, .9), (['tie0', 'tie1', 'tie2'], .9, .25, .9), (['wig0', 'wig1'], 2.2, .25, .35), (['dors'], 1.6, .3, .5)]
def jaw(p, a): p.rot('jaw', a); return p                                                                                          # noqa: E302   -8 shut, 0 as built, 50 a garage
def lids(p, a, b=0.): [(p.rot('lid' + q, a), p.rot('low' + q, -b)) for q in 'LR']; return p                                       # noqa: E302
def brows(p, y, z=0., d=0.): p.move('browL', y=y + d); p.move('browR', y=y - d); p.rot('browL', 0, 0, z); p.rot('browR', 0, 0, -z); return p      # noqa: E302   z > 0: angry
def eyes(p, x, y): [p.rot('eye' + q, -y, x) for q in 'LR']; return p                                                              # noqa: E302


def hands(p, lift=0., back=0., curl=0., twist=0., only='LR'):
    """Fins: lift up (degrees), sweep back, fingers curl forward."""
    for q, s in (('L', -1), ('R', 1)):
        if q in only: p.rot('fin' + q, twist, s * back, s * lift); p.rot('hand' + q, 0, s * back * .4, s * lift * .4); p.rot('fing' + q, 0, -s * curl, 0)
    return p


def lick(p, out, up=0.): p.move('tongue', y=.30 * out, z=1.35 * out); p.rot('tongue', 12 * out - up); return p


def smoke(p, u, on=1.):                                                                                                           # two bubbles from the cigar
    for b, ph, r in (('bub1', 0., 1.), ('bub2', .5, .9)):
        v = (u * 2 + ph) % 1; k = np.sin(np.pi * min(1, v * 1.05)) ** .5 * r * on
        if k < .06: p.size(b, .004); p.move(b, *(V3(0, .6, 2.4) - BU)); continue
        c = p.where('cigar', CT); h = p.sk.i('head'); A, T = p.world(); w = c + V3(.25 + .9 * v + .12 * np.sin(v * 9 + ph * 7), .25 + 2.2 * v, .2 + .5 * v); p.move(b, *(np.linalg.inv(A[h]) @ (w - T[h]) - (p.sk.head[p.sk.i(b)] - p.sk.head[h]))); p.size(b, k)
    return p


def fish(p, u, k=1., n=1):                                                                                                        # the tail does the work
    sway(p, u, ['tail1', 'tail2', 'tail3', 'fluke'], [6 * k, 9 * k, 13 * k, 20 * k], n, .13); p.rot('body', 0, -4 * k * wave(u, n, .10), 0); p.rot('head', 0, 3 * k * wave(u, n, .02), 0); return p


def rest(p, u, k=1.):
    fish(p, u, k); p.move('root', y=.14 * k * wave(u, 1)); p.rot('root', 1.5 * k * wave(u, 1, .2), 0, 1.5 * k * wave(u, 1, .1)); hands(p, 8 + 9 * k * wave(u, 1, .3), 6 * k * wave(u, 1), 14 + 8 * k * wave(u, 1, .15)); jaw(p, -6 + 2 * k * wave(u, 1, .4)); lids(p, 4); return p


def idle(p, t, u): rest(p, u); blink(p, u, .55, .60, 60); eyes(p, 14 * wave(u, 1), -4); p.rot('cigar', 4 * wave(u, 2), 4 * wave(u, 1)); brows(p, .04 * wave(u, 1), 6); smoke(p, u)
f.clip('idle', 4.0, loop=True, fn=idle, follow=FO)


def swim(p, t, u): fish(p, u, 1.7); p.move('root', y=.12 * wave(u, 2), x=.12 * wave(u, 1, .2)); p.rot('root', 0, 0, 4 * wave(u, 1, .1)); hands(p, -4 + 8 * wave(u, 1, .3), 34 + 6 * wave(u, 1), 6); jaw(p, -7); lids(p, 6); brows(p, 0, 10); smoke(p, u, .8)
f.clip('swim', 2.6, loop=True, fn=swim, follow=FO); also(f, move='swim')


def lure(p, t, u):                                                                                                                # come, kid. The microphone dances, one hand beckons, the mouth is already a little open
    rest(p, u, .5); p.rot('rod0', 10 + 4 * wave(u, 1), 7 * wave(u, 1, .1), 5 * wave(u, 1)); p.rot('rod2', 6 * wave(u, 2), 9 * wave(u, 1, .2)); p.rot('line', 16 * wave(u, 2, .1), 0, 20 * wave(u, 1, .15)); p.rot('mic', 0, 360 * u, 0); jaw(p, 14 + 4 * wave(u, 1)); lids(p, 16, 6); brows(p, .10, -8, .12 * wave(u, 1)); eyes(p, 8 * wave(u, 1), 14); hands(p, 34, -34, 40 + 34 * wave(u, 3), only='R'); hands(p, 4, 24, 10, only='L'); smoke(p, u, .9)


f.clip('lure', 3.2, loop=True, fn=lure, follow=FO[2:])


def snap(p, t, u):
    o = key(t, (0, 0), (.36, 1, 'out'), (.42, 1), (.50, -.16, 'in'), (.60, .02), (.68, -.10), (1.2, 0)); z = key(t, (0, 0), (.34, -1.3, 'out'), (.50, 2.8, 'in'), (.62, 3.0, 'out'), (1.2, 0)); b = bump(t, .0, .5)
    fish(p, t / 1.2, .8); p.move('root', z=z, y=.15 * b); p.rot('root', -8 * bump(t, 0, .46) + 9 * bump(t, .42, .9)); jaw(p, -6 + 56 * max(o, 0) + 20 * min(o, 0)); p.rot('head', -16 * max(o, 0) + 8 * bump(t, .46, .8)); lids(p, -8 * b + 40 * bump(t, .46, .66), 20 * bump(t, .46, .7)); brows(p, 0, 18); hands(p, 26 * b - 10 * bump(t, .4, .9), -18 * b + 44 * bump(t, .4, .9), 20); q = 1 + .07 * bump(t, .48, .66); p.size('head', q, 1 / q, q); p.rot('rod0', -30 * b + 22 * bump(t, .42, .8)); smoke(p, 0., 0.)


f.clip('snap', 1.2, fn=snap, events=dict(strike=.50), follow=FO)


def turn(p, t, u):                                                                                                                # bends like a banana to his right, then the tail follows
    k = bump(t, 0, .85); l_ = bump(t, .3, 1.2); p.rot('body', 0, 16 * k, 0); p.rot('head', 0, 20 * k, -6 * k); p.rot('root', 0, 0, 16 * bump(t, .05, 1.1)); [p.rot(b, 0, a * k - c * l_ * .8, 0) for b, a, c in (('tail1', -14, 8), ('tail2', -20, 14), ('tail3', -24, 22), ('fluke', -20, 34))]
    hands(p, 40 * k, -30 * k, 26, only='L'); hands(p, -26 * k, 40 * k, 10, only='R'); jaw(p, -6 + 6 * k); eyes(p, 34 * k, 0); brows(p, 0, 10); lids(p, 6); smoke(p, 0., 0.)


f.clip('turn', 1.2, fn=turn, follow=FO)


def inhale(p, t, u):                                                                                                              # everything goes in: tie, toupee, tail feathers
    w = wave(u, 4); fish(p, u, .7, 2); p.rot('root', -4 + 1.2 * w); jaw(p, 48 + 2.5 * w); p.rot('head', -12 + 1.2 * w); q = 1 + .04 * wave(u, 2); p.size('head', q, q, 1); p.size('body', 1 + .05 * wave(u, 2, -.12), 1 + .05 * wave(u, 2, -.12), 1); lick(p, 0, 12 + 7 * wave(u, 4, .2)); lids(p, -10, -8); eyes(p, 5 * wave(u, 4), -14); brows(p, .12, 14); hands(p, 24 + 6 * wave(u, 2), -48, 46 + 14 * wave(u, 4)); p.rot('tie0', -44 + 8 * wave(u, 4)); p.rot('tie1', -26 + 12 * wave(u, 4, -.2)); p.rot('tie2', -18 + 16 * wave(u, 4, -.4)); p.rot('wig0', 9 + 5 * w); p.rot('wig1', 12 + 8 * wave(u, 4, -.2)); p.rot('rod0', 16 + 3 * w); p.rot('line', -36 + 10 * wave(u, 4)); p.rot('cigar', 0, -20 + 6 * w); smoke(p, 0., 0.)


f.clip('inhale', 1.6, loop=True, fn=inhale)


def bang(p, k):                                                                                                                   # eyes out, toupee off
    p.move('wig0', y=1.5 * k, z=-.4 * k); p.rot('wig0', -26 * k, 10 * k); [p.size('eye' + q, 1 + .22 * max(k, 0)) for q in 'LR']; return p


def choke(p, t, u):
    sh = ramp(t, .0, .16); g = ramp(t, .16, .95) * (t < 1.0); b = key(t, (1.0, 0), (1.10, 1, 'out'), (1.5, .55), (2.2, 0)); s = np.sin(t * 46) * g; d = ramp(t, 1.3, 1.7) * (1 - ramp(t, 1.95, 2.2))
    fish(p, t / 1.1, .6); q = 1 + .16 * g + .05 * s + .20 * b; p.size('head', q, q, 1 + .3 * (q - 1)); p.size('body', 1 + .12 * g + .16 * b, 1 + .12 * g + .16 * b, 1); jaw(p, 46 * (1 - sh) - 9 * sh * (t < 1.0) + (58 * b if t >= 1.0 else 0) - 7 * ramp(t, 1.9, 2.2)); p.rot('head', -12 * (1 - sh) - 20 * b + 3 * s); lids(p, -14 * g - 16 * b + 34 * d, -14 * g - 10 * b + 14 * d); bang(p, b); brows(p, .25 * g + .3 * b, -14 * g - 10 * b); eyes(p, 10 * s, 24 * g)
    hands(p, 10 + 50 * b + 20 * g, -52 * g - 10 * b, 60 * g); p.move('root', z=-1.4 * b); p.rot('root', -10 * b, 0, 10 * d * np.sin(t * 7)); spin_eyes(p, t, 22 * d, 2); lick(p, d); smoke(p, 0., 0.)


f.clip('choke', 2.2, fn=choke, events=dict(burst=1.0), follow=FO)
f.clip('stun', 1.8, loop=True, fn=lambda p, t, u: (fish(p, u, .5), p.rot('root', 6 * wave(u, 1, .3), 0, 20 + 7 * wave(u, 1)), p.move('root', y=-.3 + .15 * wave(u, 1, .2)), jaw(p, 20 + 5 * wave(u, 1)), lick(p, 1., 6 * wave(u, 2)), spin_eyes(p, u, 24, 2), lids(p, 14, 8), brows(p, .15, -16), hands(p, -18 + 8 * wave(u, 1), 12, 6), p.rot('wig0', 10, 24, -14), p.rot('rod0', 26, 14 * wave(u, 1)), p.rot('rod2', 26), p.rot('head', 6 * wave(u, 1), 0, 6 * wave(u, 1, .2)), smoke(p, 0., 0.)), follow=FO[1:3])


def swallow(p, t, u):                                                                                                             # the garage door, the lump goes down, he pats it
    o = key(t, (0, 0), (.45, 1, 'out'), (.62, 1), (.80, -.05, 'in'), (2.0, 0)); z = key(t, (0, 0), (.40, -1.0, 'out'), (.78, 3.4, 'in'), (1.1, 2.6), (2.0, 0)); lump = lambda a, b_: bump(t, a, b_)                                             # noqa: E731
    fish(p, t / 2, .8); p.move('root', z=z); jaw(p, -6 + 64 * max(o, 0) - 3 * lump(.8, 1.2)); p.rot('head', -20 * max(o, 0) - 14 * lump(.85, 1.35)); k = 1 + .12 * lump(.76, 1.1); p.size('head', k, 1 + .06 * lump(.76, 1.1), 1); b = 1 + .16 * lump(1.0, 1.5); p.size('body', b, b, 1); c = 1 + .22 * lump(1.25, 1.75); p.size('tail1', c, c, 1); lids(p, -10 * max(o, 0) + 40 * lump(.95, 1.9), 26 * lump(1.0, 1.9)); brows(p, .15 * lump(.9, 1.9), 14 * max(o, 0) - 10 * lump(1.0, 1.9)); hands(p, 30 * max(o, 0) - 34 * lump(1.2, 1.95), -30 * max(o, 0) - 20 * lump(1.2, 1.95), 30 + 30 * lump(1.2, 1.95)); p.rot('rod0', -20 * max(o, 0) + 12 * lump(.8, 1.3)); smoke(p, 0., 0.)


f.clip('swallow', 2.0, fn=swallow, events=dict(gulp=.80), follow=FO)


def roar(p, t, u):
    k = key(t, (0, 0), (.24, -.35, 'out'), (.42, 1, 'back'), (1.35, 1), (1.8, 0)); m = max(k, 0); s = np.sin(t * 52) * m; fish(p, t / .9, .9); p.move('root', z=1.2 * k); p.rot('root', -5 * m); jaw(p, -6 + 50 * m + 3 * s); p.rot('head', -14 * k + 1.5 * s); lick(p, 0, (14 + 6 * np.sin(t * 30)) * m); lids(p, -14 * m, 8 * m); brows(p, -.05, 24 * m); hands(p, 52 * m, 10 * m, -10 + 5 * s); q = 1 + .08 * m + .015 * s; p.size('head', q, q, 1); p.rot('wig0', -12 * m + 5 * s); p.rot('rod0', -24 * m + 3 * s); smoke(p, 0., 0.)


f.clip('roar', 1.8, fn=roar, events=dict(shock=.42), follow=FO)


def burst(p, t, u):                                                                                                               # from the inside: three kicks, a balloon, the burp of his life, then an empty sack
    ks = [bump(t, a, a + .36) for a in (.05, .42, .78)]; g = ramp(t, .1, 1.55) * (1 - ramp(t, 1.6, 1.9)); b = key(t, (1.6, 0), (1.72, 1, 'out'), (2.2, .8), (3.0, .55)); d = ramp(t, 1.9, 2.9); s = np.sin(t * 40) * g; fish(p, t / 1.5, .5 + .4 * b)
    q = 1 + .34 * g + .10 * ks[0] + .03 * s - .10 * d; r = 1 + .30 * g + .12 * ks[1] - .14 * d; p.size('body', q, q + .04 * ks[2], 1); p.size('tail1', r / q ** .5, r / q ** .5, 1); p.size('head', 1 + .10 * g * 0 + .06 * b); jaw(p, -7 * (t < 1.6) + 62 * b * (1 - .55 * d)); p.rot('head', -8 * ks[1] - 26 * b * (1 - .8 * d) + 14 * d); p.rot('body', 0, 8 * ks[0] - 9 * ks[1], 7 * ks[2]); lids(p, -16 * g - 14 * b + 52 * d, -16 * g + 16 * d); bang(p, .15 * ks[1] + 1.1 * b * (1 - d)); brows(p, .3 * g + .2 * b, -20 * max(g, b)); eyes(p, 16 * s, 20 * g)
    hands(p, 16 + 40 * g + 30 * b * (1 - d) - 40 * d, -40 * g + 10 * d, 50 * g); p.move('root', z=-2.2 * b, y=-.6 * d); p.rot('root', -14 * b * (1 - d) + 6 * d, 0, 14 * d); lick(p, d, 20 * b * (1 - d)); p.rot('rod0', 30 * d); p.rot('rod2', 34 * d); smoke(p, 0., 0.)


f.clip('burst', 3.0, fn=burst, events=dict(burst=1.6), follow=FO)
f.clip('spawn', 1.8, fn=lambda p, t, u: (rest(p, u, 1.), p.move('root', z=-7.5 * (1 - ramp(t, 0, 1.3)), y=1.2 * (1 - ramp(t, 0, 1.2))), jaw(p, 34 * bump(t, .5, 1.6)), lids(p, 58 * (1 - ramp(t, .4, .8))), hands(p, 30 * bump(t, .3, 1.5), 30 * (1 - ramp(t, .4, 1.2)), 0), smoke(p, 0., 0.)), follow=FO)
f.clip('hurt', .3, fn=lambda p, t, u: (rest(p, 0., 1.), p.rot('head', -7 * hit(u), 7 * hit(u), 5 * hit(u)), p.move('root', z=-.5 * hit(u)), jaw(p, 16 * hit(u)), lids(p, 54 * hit(u), 26 * hit(u)), p.rot('rod0', -14 * hit(u)), hands(p, 20 * hit(u), -20 * hit(u)), smoke(p, 0., 0.)), follow=FO)


def taunt(p, t, u):                                                                                                               # leans in, wiggles one brow, points at you with a finger like a door
    k = key(t, (0, 0), (.30, 1, 'back'), (1.15, 1), (1.5, 0)); rest(p, 0., 1.); w = np.sin(t * 14) * k; p.rot('root', 3 * k, 0, 10 * k); p.rot('head', 4 * k, -8 * k, 8 * k); jaw(p, 5 * k + 2 * w); lids(p, 22 * k, 12 * k); brows(p, .10 * k, 0, .26 * w); hands(p, 40 * k, -58 * k, -8 * k + 10 * w, only='R'); hands(p, -4 * k, 30 * k, 0, only='L'); p.rot('cigar', -24 * k + 6 * w, 10 * k); smoke(p, 0., 0.)


f.clip('taunt', 1.5, fn=taunt, follow=FO)


def die(p, t, u):                                                                                                                 # rolls over like a goldfish; the toupee leaves first
    k = key(t, (0, 0), (.3, -.12, 'out'), (1.6, 1), (3.0, 1.04)); d = ramp(t, .2, 1.4); fish(p, t / 1.6, 1.2 * (1 - ramp(t, .6, 2.6))); p.rot('root', -10 * bump(t, 0, 1.4), 0, 172 * k); p.move('root', y=-.9 * ramp(t, 1.0, 3.0)); jaw(p, 30 * bump(t, 0, .9) + 16 * d); lick(p, .8 * d, 14 * d); lids(p, 62 * ramp(t, 1.4, 2.0) - 14 * bump(t, 0, 1.2), 30 * ramp(t, 1.4, 2.0)); brows(p, .2 * d, -20 * d); hands(p, 30 * bump(t, 0, 1.) + 44 * d, 10 * d, 20 * d)
    p.move('wig0', y=2.6 * ramp(t, .5, 2.6), x=-.8 * ramp(t, .6, 2.6)); p.rot('wig0', 0, 40 * ramp(t, .5, 2.8), 30 * ramp(t, .5, 2.4)); [p.rot(b, a * d) for b, a in (('rod0', 24), ('rod1', 22), ('rod2', 30))]; smoke(p, 0., 0.)


f.clip('die', 3.0, fn=die, follow=FO[1:3])
f.hit('mic', 'sphere', .95, (0, -1.72, 0), 'weak'); f.hit('head', 'box', (4.6, 3.0, 4.4), (0, 1.30, 2.6)); f.hit('jaw', 'box', (4.5, 1.7, 4.6), (0, -1.45, 2.0)); f.hit('body', 'sphere', 2.72, (0, 0, -.3)); f.hit('wig0', 'box', (3.6, 1.1, 4.2), (0, .30, -.5)); f.hit('rod0', 'capsule', (.42, 2.0), (0, .8, .1)); f.hit('rod2', 'box', (.5, .7, 2.6), (0, .1, 1.0))
f.hit('tail1', 'sphere', 1.75, (0, 0, -.2)); f.hit('tail2', 'sphere', 1.15, (0, .05, -.2)); f.hit('tail3', 'sphere', .75, (0, 0, -.2)); f.hit('fluke', 'box', (.7, 4.8, 2.3), (0, 0, -1.0)); f.hit('dors', 'box', (.6, 1.7, 3.6), (0, .75, -1.6)); f.hit('tie1', 'box', (1.2, 3.2, 1.0), (0, -.55, -.25))
for q, s in (('L', -1), ('R', 1)): f.hit('fin' + q, 'sphere', .95, (s * .30, -.10, 0)); f.hit('hand' + q, 'box', (2.4, 1.6, 4.0), (s * 1.15, -.45, -.40))
f.point('lure', 'mic', tuple(MC), model=True); f.point('mouth', 'head', (0, -.45, 5.6), model=True); f.point('eye1', 'eyeL', (0, 0, .8)); f.point('eye2', 'eyeR', (0, 0, .8)); f.point('throat', 'head', (0, -.3, 2.0), model=True); f.point('cigar', 'cigar', tuple(CT), model=True)

if __name__ == '__main__': f.main()

"""COAT CHECK: a coat rack that became head waiter. Six coats, twelve sleeves, nobody in them; a hanger hangs on its peg nose and is its moustache. Proud of the pink bowler, bald as a doorknob below it.
Walks the way you walk a wardrobe: twist left, twist right. The tell: all twelve sleeves rise like a peacock's fan and show their pink lining."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))                                   # noqa: E401,E702
from foekit import *                                                                                                              # noqa: F401,F403
from _f1b import *                                                                                                                # noqa: F401,F403
import numpy as np

f = Foe('coatcheck', 'COAT CHECK', 'May I take your coat? And your arms?', floor=1, size=2.4, radius=.62, height=2.4, tex=1024, pen=.0105, accent='#ff3f8e', stats=dict(hp=260, speed=1.2), stride=.90, aim='head', aimLimit=(60, 25), outline=1.25, pitch=6)
f.bone('root', None, (0, 0, 0)); f.bone('spin', 'root', (0, .04, 0)); f.bone('body', 'spin', (0, .60, 0)); f.bone('chest', 'body', (0, 1.30, 0)); f.bone('head', 'chest', (0, 1.72, .02)); f.bone('jaw', 'head', (0, 1.80, .10)); f.bone('hat', 'head', (0, 2.165, -.02)); f.bone('hanger', 'head', (0, 1.985, .335))
LEGS = {'FL': (-.27, .33), 'FR': (.27, .33), 'BL': (-.27, -.31), 'BR': (.27, -.31)}
for k, (x, z) in LEGS.items(): f.bone('foot' + k, 'spin', (x, .07, z))
# sleeves of the left side: name, zone, radius, points from the shoulder to the cuff
SL = {'arm': ('camel', .098, [(-.36, 1.50, .11), (-.60, 1.34, .16), (-.74, 1.10, .22), (-.76, .86, .32), (-.70, .68, .44)]),
      'sa': ('puffer', .105, [(-.34, 1.46, -.16), (-.64, 1.22, -.24), (-.76, .84, -.28)]), 'sb': ('leo', .088, [(-.36, 1.24, .20), (-.60, 1.00, .30), (-.64, .66, .40)]), 'sc': ('rain', .090, [(-.36, 1.18, -.20), (-.60, .92, -.32), (-.66, .58, -.38)]),
      'sd': ('plaid', .080, [(-.32, .98, .22), (-.50, .74, .32), (-.50, .44, .40)]), 'se': ('knit', .084, [(-.32, .94, -.20), (-.48, .70, -.32), (-.50, .40, -.38)])}
ROW = {}
for k, (z, r, P) in SL.items():
    for s, S_ in ((1, 'L'), (-1, 'R')):
        n = ['%s%s%s' % (k, '' if i == 0 else i, S_) for i in range(len(P) - 1)]; ROW[k + S_] = (n, np.array(P[-1]) * (s, 1, 1))
        for i, b in enumerate(n): f.bone(b, 'chest' if i == 0 else n[i - 1], np.array(P[i]) * (s, 1, 1))
f.bone('scarf', 'chest', (.17, 1.58, .30)); f.bone('scarf1', 'scarf', (.20, 1.26, .47))

# ---- the rack: painted wood, four hooks, claw feet of brass
f.add('post', turned([(0, .46), (.085, .51), (.045, .60), (.085, .655), (.045, .72), (.040, 1.66), (.085, 1.725), (0, 1.78)], 7), 'wood', lambda V: dict(body=1 - ss(1.2, 1.4, V[:, 1]), chest=ss(1.2, 1.4, V[:, 1])), line=.8)
for k in ('FL', 'BL'):
    x, z = LEGS[k]; e = np.array([x, 0, z])
    f.add('leg' + k, pipe([(x * .10, .60, z * .10), (x * .50, .63, z * .50), (x * .95, .44, z * .95), (x * .98, .20, z * .98), (x, .09, z)], [.040, .046, .042, .034, .030], 6, 6, cap='flat'), 'wood', lambda V, b='foot' + k: {'body': ss(.14, .50, V[:, 1]), b: 1 - ss(.14, .50, V[:, 1])}, line=.9)
    d = e / np.linalg.norm(e); q = np.array([d[2], 0, -d[0]]); C = [horn(e * 1.02 + q * a + (0, .115, 0), e * 1.02 + d * (.135 - abs(a) * .5) + q * a * 2.1 + (0, .004, 0), .036, d * .045 + (0, .035, 0), 4, 3, .8) for a in (-.045, 0, .045)]
    f.add('claw' + k, merge(globe(e + (0, .066, 0), (.082, .068, .082), 7, 5), *C), 'brass', 'foot' + k, line=.9); f.mirror('leg' + k, 'claw' + k)
HOOKS = [(-84, -.03), (84, -.03), (-146, .04), (146, .04)]
f.add('hooks', same([merge(pipe([(0, 1.71, .04), (0, 1.70, .20), (0, 1.735, .315), (0, 1.86, .365), (0, 1.94, .330)], [.026, .026, .024, .021, .018], 5, 5, cap='flat'), globe((0, 1.955, .322), .042, 6, 4)).at((0, dy, 0), (0, a, 0)) for a, dy in HOOKS]), 'brass', 'chest', line=.8)


# ---- three coats over each other, open in front; the inner one buttoned
def folds(a, y, n, d): return d * np.sin(a * n + 1.3 * np.sin(a * 3)) * ss(1.55, .9, y)                                          # noqa: E302,E704


def coat(top, hem, r0, r1, gap, n, deep, depth=.80, rag=.03, lift=0.):
    def g(u, v):
        a = np.radians(180) + (u - .5) * 2 * np.radians(180 - gap * (1 - .25 * v)); y = top + (hem - top) * v; w = np.interp(v, [0, .06, .17, .35, 1], [.12, .26, r0, r0 * .97, r1]); w = w + folds(a, y, n, deep); y = y - .10 * np.interp(v, [0, .17, .3], [0, 1, 0]) * np.abs(np.sin(a)) ** 2 + rag * np.sin(a * 5 + n) * v - lift * v * np.cos(a); return np.stack([np.sin(a) * w * 1.08, y, np.cos(a) * w * depth], -1)
    return g


TRUNK = lambda V: dict(body=1 - ss(.85, 1.35, V[:, 1]), chest=ss(.85, 1.35, V[:, 1]))                                              # noqa: E731
f.add('vest', turned([(0, .62), (.31, .585), (.325, .62), (.30, .84), (.27, 1.10), (.29, 1.38), (.25, 1.54), (.10, 1.63)], 15, shape=lambda a, y: 1 + folds(a, y, 7, .10), zones=['void'] + ['plaid'] * 6).at(scale=(1, 1, .86)), 'plaid', TRUNK, wobble=lambda V: .25 * ss(1., .6, V[:, 1]))
f.add('mid', sheet(coat(1.64, .74, .36, .435, 34, 6, .022, .84), 13, 4, .030, zones=('lining', 'leo')), 'leo', TRUNK, wobble=lambda V: .35 * ss(1.3, .75, V[:, 1]), contact=.6)
f.add('coat', sheet(coat(1.665, 1.00, .435, .500, 52, 5, .024, .84, .025, .06), 13, 4, .036, zones=('lining', 'camel')), 'camel', TRUNK, wobble=lambda V: .4 * ss(1.4, 1., V[:, 1]), contact=.6)


def collar(u, v): a = np.radians(180) + (u - .5) * 2 * np.radians(143); b = np.abs(u - .5) * 2; r = .225 + (.115 - .02 * b) * v; return np.stack([np.sin(a) * r * 1.1, 1.605 + (.27 - .10 * b ** 3) * v - .05 * b * (1 - v), np.cos(a) * r + .015], -1)      # noqa: E302,E704


f.add('collar', sheet(collar, 11, 2, .030, zones=('camel', 'camel')), 'camel', 'chest', line=.9, contact=.6)
f.add('lapelL', plate([(-.06, .19), (.045, .175), (.075, -.02), (.02, -.22), (-.075, -.02), (-.11, .05), (-.055, .075)], .030, .010).at((-.250, 1.44, .338), (-6, -30, 6)), 'camel', 'chest', line=.9); f.mirror('lapelL')
for k, (z, r, P) in SL.items():
    big = k == 'arm'; n = 7 if big else 6; m = 13 if big else 7; rr = [r * .92, r, r * .96, r * 1.02] if k != 'puffer' else r
    if k == 'sa': rr = [r * (1.10 if i % 2 else .82) for i in range(8)]; m = 8
    B, E_ = ROW[k + 'L']; f.add('slv' + k + 'L', pipe(P, rr, n, m, cap='flat', smooth=True), z, Chain(B, E_, .8), wobble=.10, line=.9, contact=.35, dens=.85); f.mirror('slv' + k + 'L')
    d = np.array(P[-1]) - np.array(P[-2]) * .6 - np.array(P[-3]) * .4; q = r * 1.12; c = turned([(0, -.050), (q * .84, -.045), (q * 1.0, .050), (q * 1.12, .015), (q * 1.02, -.095)], n + 1, zones=['lining', 'lining'] + [z + '2'] * 2)
    f.add('cuf' + k + 'L', c.at(np.array(P[-1]) + d / np.linalg.norm(d) * .03, R=look(d)), z + '2', B[-1], line=.9, contact=.5); f.mirror('cuf' + k + 'L')
d = np.array([.06, -.18, .12]); d /= np.linalg.norm(d); M = look(d); O = np.array(SL['arm'][2][-1]) + d * .02                      # fingers of wire hangers in the two long ones
f.add('fingersL', same([pipe([(0, -.02, .045), (0, .08, .055), (0, .155, .105), (0, .215, .085), (0, .215, .035)], .0135, 4, 5, cap='flat', smooth=True).at(O, R=M @ rot((0, a, 0))) for a in (0, 120, 240)]), 'steel', 'arm3L', line=.7); f.mirror('fingersL')

# ---- the head: a knob of painted wood with the face of a head waiter
S = Sculpt(res=.0105, zone='wood', bone='head')
S.add(ell((0, 1.985, .01), (.205, .215, .190))).add(cone((0, 1.88, .02), (0, 1.80, .02), .160, .115), .05).add(cone((0, 1.965, .16), (0, 1.985, .385), .036, .030), .02, 'peg').add(ball((0, 1.988, .410), .056), .012, 'peg')
S.pair(ell((-.105, 2.150, .135), (.088, .026, .040), (16, -18, -14)), .02).pair(ell((-.105, 1.915, .110), (.070, .055, .060)), .04).add(ell((0, 1.795, .085), (.112, .052, .095)), .0, 'wood', 'jaw').cut(box((0, 1.840, .16), (.085, .008, .10), .004, (4, 0, 0)), .008, 'maw', 'head')
f.sculpt('head', S, tris=900, weights=Soft(.02), dens=1.5)
f.eye('eyeL', (-.100, 2.062, .142), .070, 'head', deg=(4, -10, 0), flat=.8, iris='#ffd21f', pupil=.34, irisr=.60, lid='#2a8a80', lidopen=8, lidtilt=8, veins=0, both=False, glow=.45, dens=1.6, n=10)
f.eye('eyeR', (.108, 2.058, .140), .084, 'head', deg=(4, 10, 0), flat=.8, iris='#ffd21f', pupil=.34, irisr=.60, lid='#2a8a80', lidopen=20, lidtilt=-10, veins=4, both=False, glow=.45, dens=1.6, n=10)
f.add('monocle', ring((.113, 2.058, .192), .094, .0115, 14, 4, (84, 14, 0)), 'brass', 'head', line=.8); f.add('chain', wire([(.200, 2.030, .175), (.235, 1.90, .15), (.215, 1.76, .20), (.185, 1.62, .315)], .0080, 3, 6), 'brass', lambda V: dict(head=ss(1.68, 1.80, V[:, 1]), chest=1 - ss(1.68, 1.80, V[:, 1])), line=.5, contact=0)
f.add('teeth', teeth([(-.070, 1.842, .150), (0, 1.846, .182), (.070, 1.842, .150)], 5, .040, (0, -1, .1), .0155, jitter=.05, sharp=False, k=5, flat=.7, shrink=.1), 'bone', 'head', line=.7, contact=.6, dens=1.3)
f.add('hangerbar', pipe([(-.330, 1.790, .205), (-.240, 1.838, .268), (-.10, 1.882, .325), (0, 1.897, .345), (.10, 1.882, .325), (.240, 1.838, .268), (.330, 1.790, .205)], [.024, .034, .036, .032, .036, .034, .024], 6, 9, flat=.62), 'birch', 'hanger', line=.9, dens=1.2)
f.add('hangerhook', pipe([(0, 1.900, .335), (0, 1.925, .335), (.040, 1.955, .335), (.045, 2.005, .335), (.0, 2.040, .335), (-.045, 2.005, .335)], .0110, 4, 8), 'steel', 'hanger', line=.6)
f.add('hairs', merge(*[wire([(x * .4, 2.18, 0), (x * 1.2, 2.245, .0), (x * 2.4, 2.26, .02)], .0055, 4, 4) for x in (-.03, .004, .034)]), 'void', 'head', wobble=1., line=.4)
f.add('hat', turned([(0, .02), (.235, -.004), (.292, .012), (.318, .046), (.300, .056), (.240, .030), (.206, .036), (.204, .100), (.202, .170), (.172, .240), (.100, .285), (0, .297)], 15, zones=['void'] * 1 + ['bowler'] * 5 + ['band'] + ['bowler'] * 4).at((0, 2.150, -.030), (-13, 0, 8), scale=(1, 1.06, 1)), 'bowler', 'hat', dens=1.15)
f.add('scarfbit', sheet(lambda u, v: np.stack([.165 + (u - .5) * (.125 + .02 * v) + .05 * v, 1.62 - .60 * v, .275 + .30 * np.minimum(v, .45) * 1.1 + .035 * np.sin(v * 7) - .02], -1), 2, 7, .022), 'scarf', Chain(['chest', 'scarf', 'scarf1'], (.23, 1.0, .46), .8), wobble=lambda V: .8 * ss(1.5, 1.0, V[:, 1]), contact=.5)
f.add('tag', plate([(-.055, .075), (0, .11), (.055, .075), (.055, -.09), (-.055, -.09)], .016, .005).at((-.245, 1.16, .425), (-4, -24, -8)), 'birch', 'chest', wobble=.3, line=.8)

# ---- colors
f.coat('wood', '#2fb3a2', shade='#125a6a', hi='#a8f0dc', shine=.10, scuff=.75, grime=.5); f.coat('peg', '#ff9a3a', shade='#a8401c', shine=.35, scuff=.3); f.coat('brass', '#ffcb45', shade='#94561a', shine=.7, scuff=.3); f.coat('birch', '#f6dda0', shade='#b0703a', shine=.12, scuff=.2, grime=0); f.coat('steel', '#c9ced6', shade='#565c78', shine=.7, scuff=0); f.coat('bone', '#fff3d6', shade='#c9a05a', shine=.4, scuff=0, grime=0)
f.coat('maw', '#3a0a1c', light=0, scuff=0, grime=0); f.coat('void', '#2a1430', shade='#120816', light=0, scuff=0, grime=0, dots=.4); f.coat('lining', '#ff3f8e', shade='#a3125a', light=0, glow=.45, scuff=0, grime=0, ao=.45, crease=0); f.coat('bowler', '#ff3f8e', shade='#94145a', hi='#ffc0d8', shine=.16, dots=.9, scuff=.15, grime=0, glow=.12); f.coat('band', '#2b1c38', shade='#120a1a', scuff=0)
f.coat('camel', '#e9a83a', shade='#8f4a1c', dots=.85, scuff=.1, grime=.25); f.coat('camel2', '#c9741f', shade='#6e3013', scuff=0, grime=0); f.coat('puffer', '#5a4a9a', shade='#2a1c56', hi='#a898e8', shine=.12, scuff=0); f.coat('puffer2', '#3a2c6e', shade='#1c1240', scuff=0); f.coat('leo', '#f3dfae', shade='#a8745a', scuff=0, grime=.2); f.coat('leo2', '#2b1c38', shade='#120a1a', scuff=0)
f.coat('rain', '#d6431c', shade='#6e1426', hi='#ff9a70', shine=.30, scuff=.1); f.coat('rain2', '#a82a14', shade='#5a0f1c', scuff=0); f.coat('plaid', '#7f9a34', shade='#3a4a16', scuff=0, grime=.3); f.coat('plaid2', '#4f6a22', shade='#26360f', scuff=0); f.coat('knit', '#f4ead0', shade='#a88a8a', scuff=0, grime=.3); f.coat('knit2', '#d9c8a4', shade='#94706a', scuff=0, grime=.2); f.coat('scarf', '#ffd21f', shade='#b86a14', scuff=0, grime=0)


@f.under
def cloth(t):
    x, y, z = t.P.T; a = np.arctan2(x, z); m = t.at('plaid'); sl = np.zeros(t.n); s0 = np.zeros(t.n); ang = np.zeros(t.n)
    for k, (zn, r, P) in SL.items():
        s, d, q = t.along(P); w = t.at('slv' + k + 'L') > 0; sl[w] = 1; s0[w] = s[w]; ang[w] = q[w]
    u = np.where(sl > 0, ang * .085, a * .30); v = np.where(sl > 0, s0, y)
    for c, col, k in ((u, '#c9d25a', .50), (v, '#c9d25a', .50)): t.fill(m * t.edge(np.abs(np.mod(c / .13, 1) - .5) * .13 - .021) * k * 1.4, col)
    for c in (u, v): t.fill(m * t.edge(np.abs(np.mod(c / .13 + .5, 1) - .5) * .13 - .006), '#e2542a')
    n = t.at('leo'); rng = np.random.default_rng(3); g = np.stack([u / .092, v / .080], 1); c = np.floor(g); best = np.full(t.n, 9.); an = np.zeros(t.n)                          # rosettes: broken rings round a brown heart
    for i in (-1, 0, 1):
        for j in (-1, 0, 1):
            h = c + (i, j); h1 = np.mod(np.sin(h[:, 0] * 127.1 + h[:, 1] * 311.7) * 43758.5, 1); h2 = np.mod(np.sin(h[:, 0] * 269.5 + h[:, 1] * 183.3) * 43758.5, 1); q = g - h - .5 - np.stack([h1 - .5, h2 - .5], 1) * .55; r = np.hypot(q[:, 0], q[:, 1]) * (1 + .25 * np.sin(np.arctan2(q[:, 1], q[:, 0]) * 3 + h1 * 9)); e = r < best; best[e] = r[e]; an[e] = (np.arctan2(q[:, 1], q[:, 0]) + h2 * 6)[e]
    t.fill(n * t.edge((best - .30) * .085), '#d98a34'); t.fill(n * t.edge((np.abs(best - .30) - .085) * .085) * (np.sin(an * 2.5) > -.55), '#3a1c34')
    t.fill(t.at('knit') * t.edge(np.abs(np.mod(v / .115, 1) - .5) * .115 - .019), '#d6431c'); t.fill(t.at('knit') * t.edge(np.abs(np.mod(v / .115 + .5, 1) - .5) * .115 - .007), '#2fb3a2')
    t.fill(t.at('scarf') * t.bands(y, .15, .36), '#e2542a'); t.fill(t.at('camel') * ss(.62, .66, t.noise(3.2, 2, 6)) * .6, '#d9922c')


@f.over
def print_(t):
    x, y, z = t.P.T
    for k, (zn, r, P) in SL.items():                                                                                             # folds at the elbows, herringbone on the knit
        P = np.array(P); mid = P[len(P) // 2]
        for j in (-1, 0, 1): t.stroke([mid + (r * .9, .05 + .05 * j, .06), mid + (.2 * r, .01 + .05 * j, r), mid + (-r * .8, .03 + .05 * j, r * .7)], .008, on='slv' + k + 'L', depth=9)
    s, d, q = t.along(SL['se'][2]); t.hatch(t.at('knit') * .5, .30, '#c9a898', 5, s + .02 * np.abs(np.mod(q * 3, 2) - 1))
    s, d, q = t.along(SL['arm'][2]); t.fill(t.at('slvarmL') * t.edge(np.abs(s - s[t.at('slvarmL') > 0].max() + .10) - .030), '#8f4a1c')           # the strap of the trench coat
    for e in (-1, 1): t.stitch([(e * .33, 1.60, .02), (e * .43, 1.50, .02), (e * .50, 1.36, .02), (e * .52, 1.2, .0)], w=.007, color='#fff0c8', on='camel')
    def button(cv): cv.put(cv.mask(ellipse((0, 0), 34)), '#0e0a14'); cv.put(cv.mask(ellipse((0, 0), 28)), '#ffcb45'); cv.put(cv.mask(ellipse((0, 0), 19)), '#e0962a'); [cv.put(cv.mask(ellipse((a, b), 4.5))) for a in (-7, 7) for b in (-7, 7)]      # noqa: E306
    for yy in (.76, .96, 1.16, 1.36): t.decal((0, yy, .28), (0, 0, 1), .125, button, on='plaid', depth=.12)
    t.stroke([(.035, .62, .29), (.04, 1.0, .25), (.03, 1.5, .25)], .008, on='vest', depth=6)
    for e in (-1, 1): t.decal((e * .262, 1.43, .355), (e * -.5, .1, 1), .055, button, on='camel', depth=.05)
    # the head: grain of the wood, crow's feet, a painted beauty spot, chipped paint
    for e in (-1, 1):
        for i in range(3): t.stroke([(e * .150, 2.03 - .025 * i, .105), (e * .178, 2.035 - .040 * i, .06), (e * .186, 2.03 - .05 * i, .02)], .0055, '#125a6a', on='wood')
        t.stroke([(e * .035, 1.955, .20), (e * .095, 1.905, .175), (e * .125, 1.85, .12)], .0075, '#0f4a58', on='wood')
    for xx in (-.03, .0, .03): t.stroke([(xx, 2.13, .13), (xx * 1.2, 2.09, .165), (xx, 2.06, .185)], .005, '#125a6a', on='wood')
    t.stroke([(0, 1.79, .18), (.004, 1.775, .178)], .009, '#125a6a', on='wood'); t.spots(26, (.006, .013), '#f6dda0', on=('legFL', 'legBL', 'post'), seed=4)
    def skull(cv):                                                                                                               # a ticket: your receipt
        cv.shape([(-22, 8), (-14, 28), (0, 32), (14, 28), (22, 8), (12, -8), (10, -22), (-10, -22), (-12, -8)], '#2b1c38', 0); [cv.put(cv.mask(ellipse((e * 9, 8), 6)), '#f6dda0') for e in (-1, 1)]; [cv.brush([(e, -12), (e, -23)], 1.6, '#f6dda0', taper=(0, 0)) for e in (-4, 1, 6)]; cv.put(cv.mask(ellipse((0, 58), 6)))
    t.decal((-.245, 1.15, .43), (-.42, .07, 1), .125, skull, on='tag', depth=.05, up=(-.1, 1, 0))
    for e in np.linspace(-.8, .8, 9): t.stroke([(.32 * e * .95, 1.890 - .10 * e * e, .345 - .12 * e * e), (.32 * e * .95 + .012, 1.857 - .10 * e * e, .345 - .12 * e * e)], .0045, '#b0703a', on='birch', depth=9)
    t.fill(t.at('scarfbit') * t.line(np.mod(x * 1. + y * .1, .018) - .009, .0022) * (y < 1.09), '#8f4a14')


# ---- moves: L(...) lays the sleeves; every pose starts from how they hang
KEYS = list(SL); SW = [(['scarf', 'scarf1'], 1.8, .2)]; DROP = [(ROW[k + s][0], 1.5 + .12 * i, .24, .85) for i, k in enumerate(KEYS) for s in 'LR']; LONG = {k: sum(np.linalg.norm(np.diff(np.array(P), axis=0), axis=1)) for k, (z, r, P) in SL.items()}


def sleeves(p, fn, only=None):
    """fn(key, side -1/1, index, points now) -> new points or None."""
    W = p.world()
    for i, k in enumerate(only or KEYS):
        for s, S_ in ((-1, 'L'), (1, 'R')):
            B, E_ = ROW[k + S_]; Q = now(p, B, E_, W); q = fn(k, s, KEYS.index(k), Q)
            if q is not None: lay(p, B, q, E_, W)
    return p


def mixq(a, b, w): return a + (b - a) * w


def bank(k, s, i, t, amp=1.):                                                                                                    # small life of a hanging sleeve
    return np.array([np.sin(t * TAU + i * 1.1 + s) * .035, abs(np.sin(t * TAU + i * 1.7)) * .02, np.cos(t * TAU + i * 1.3) * .035]) * amp


def hang(p, u, amp=1.): return sleeves(p, lambda k, s, i, Q: Q + np.linspace(0, 1, len(Q))[:, None] ** 1.5 * bank(k, s, i, u, amp))


def waiter(p, u, w=1.):                                                                                                          # left arm across the chest, right one twirls the end of the moustache
    def g(k, s, i, Q):
        if k != 'arm': return Q + np.linspace(0, 1, len(Q))[:, None] ** 1.5 * bank(k, s, i, u)
        c = Q[0]; R = curve([c, c + (s * .24, -.28, .16), c + (s * .10, -.40, .40), c + (-s * .20, -.30, .46)], 5) if s < 0 else curve([c, c + (.30, -.26, .10), c + (.40, .00, .20), p.where('head', (.385, 1.76, .20)) + (.014 * np.cos(u * TAU * 4), .014 * np.sin(u * TAU * 4), .02)], 5); return mixq(Q, R, w)
    return sleeves(p, g)


def idle(p, t, u):
    p.rot('chest', 1.5 * wave(u, 1), 3 * wave(u, 1, .2), 1.5 * wave(u, 1, .1)); p.squash('body', 1 + .012 * wave(u, 1)); p.rot('head', -5 + 2 * wave(u, 1, .2), 13 * wave(u, 1, .1), 4 * wave(u, 1, .3)); p.rot('jaw', 3 * max(wave(u, 3), 0)); p.rot('lidL', 70 * bump(u, .55, .63)); p.rot('lidR', 55 * bump(u, .55, .63) - 14 * bump(u, .1, .4)); p.rot('hanger', 0, 0, 4 * wave(u, 4) * bump(u, .1, .9)); p.rot('hat', 0, 0, 3 * wave(u, 1, .3)); waiter(p, u)


f.clip('idle', 2.8, loop=True, fn=idle, follow=SW)


def walk(p, t, u):                                                                                                               # how you walk a wardrobe: one side stands, the other swings round
    for k in LEGS: z, y, on = stride(u, .90, .10, .54, 0. if k[1] == 'L' else .5); p.move('foot' + k, z=z * .92 if not on else z, y=y); p.rot('foot' + k, 0 if on else -14)
    s = np.cos(TAU * (u - .27)); p.move('body', x=-.07 * s, y=.03 * abs(np.sin(TAU * (u - .27)))); p.rot('body', 3, 20 * np.sin(TAU * (u - .02)), 8 * s); p.rot('chest', 2, 4 * np.sin(TAU * (u - .10)), -4 * s); p.rot('head', -7, -21 * np.sin(TAU * (u - .02)), -5 * s); p.rot('hat', 0, 0, 5 * np.cos(TAU * (u - .4))); p.rot('hanger', 0, 0, 7 * np.cos(TAU * (u - .45)))
    hang(p, 0., 0)


f.clip('move', .75, loop=True, fn=walk, events=[(.02, 'step'), (.39, 'step')], follow=SW + DROP)


def fan(p, k_, t, buzz=0., long=1.0, lean=.16):                                                                                  # twelve sleeves like a peacock, linings to the front
    A = {'arm': 24, 'sa': 50, 'sb': 76, 'sc': 100, 'sd': 124, 'se': 146}

    def g(k, s, i, Q):
        a = np.radians(A[k] + buzz * 2.4 * np.sin(t * 46 + i * 1.9 + s)); L = (LONG[k] * .96 + (.34 if k == 'arm' else .20)) * long; d = np.array([s * np.sin(a), np.cos(a), lean]); e = np.array([s * np.sin(a) * .35, np.cos(a) * .35, 1.]); c = Q[0]; R = curve([c, c + d * L * .45 + (0, 0, -.05), c + d * L * .88, c + d * L * .92 + e * .22], len(Q)); return mixq(Q, R, k_)
    return sleeves(p, g)


def tell_reach(p, t, u):
    k = key(t, (0, 0), (.16, -.12, 'out'), (.50, 1, 'back'), (.95, 1)); b = ramp(t, .5, .65) * (1 - ramp(t, .85, .95)); w = key(t, (0, 1), (.16, 0)); waiter(p, 0., w) if w > 0 else None; q = max(k, 0); p.rot('body', -5 * q); p.rot('chest', -7 * q); p.move('body', y=.05 * k); p.rot('head', -5 + 12 * q, 0, 2 * b * np.sin(t * 60)); p.rot('jaw', 24 * q); p.rot('lidL', -24 * q); p.rot('lidR', -14 * q); p.move('hat', y=.07 * q); p.rot('hanger', 0, 0, 5 * b * np.sin(t * 50)); fan(p, k, t, b)


f.clip('tell_reach', .95, fn=tell_reach, events=dict(open=.40), follow=SW)


def do_reach(p, t, u):                                                                                                           # all go; the two long ones shoot 4 m out, snap shut, haul in
    k = key(t, (0, 1), (.16, 0, 'in')); c = key(t, (.02, 0), (.20, 1, 'out'), (.42, 1), (.80, 0, 'ease')); e = key(t, (.75, 0), (1.1, 1)); p.rot('body', -5 * k + 12 * c); p.rot('chest', -7 * k + 8 * c); p.move('body', y=.05 * k, z=.10 * c); p.rot('head', -5 + 12 * k - 8 * c); p.rot('jaw', 24 * k + 12 * c); p.rot('lidL', -24 * k); p.rot('lidR', -14 * k); p.move('hat', y=.07 * k); p.rot('hat', -10 * c); fan(p, k, t) if k > 0 else None; w = np.sin(t * 40) * bump(t, .2, .5)

    def g(K, s, i, Q):
        if K == 'arm': A_, B_ = Q[0], V3(s * .20, 1.08 + .10 * s, 4.0); m = (A_ + B_) / 2; R = curve([A_, A_ * .75 + B_ * .25 + (s * .30, .10 + .05 * w, 0), m + (s * .26, -.05 * w - .12, 0), B_ - (0, 0, .3), B_], 5)
        else: d = np.array([s * (.42 + .12 * (i % 3)), .55 - .24 * i, 1.0]); L = LONG[K] * 1.35; R = curve([Q[0], Q[0] + d * L * .5 + (s * .12, 0, 0), Q[0] + d * L], len(Q))
        return mixq(Q, R, c)
    if c > 0: sleeves(p, g)
    if e > 0: waiter(p, 0., e)


f.clip('do_reach', 1.1, fn=do_reach, events=dict(fire=.05, strike=.20, pull=.42), follow=SW)


def drag(p, t, u):                                                                                                               # hand over hand
    a = wave(u, 1); p.rot('body', -9 + 3 * wave(u, 2), 7 * a); p.rot('chest', -5, 7 * a); p.rot('head', 8, -12 * a, 7 * a); p.rot('jaw', 14 + 10 * wave(u, 2)); p.rot('lidL', 12); p.rot('lidR', 20); p.rot('hat', 0, 0, 6 * a); p.rot('hanger', 0, 0, 8 * wave(u, 1, .1))

    def g(k, s, i, Q):
        r = np.linspace(0, 1, len(Q))[:, None]
        if k == 'arm': z = 1.75 + .42 * s * a; B_ = V3(s * .24, 1.08 + .10 * s * wave(u, 1, .25), z); return curve([Q[0], Q[0] + (s * .30, -.18, .45), (Q[0] + B_) / 2 + (s * .22, -.12, .10), B_], 5)
        if k in ('sb', 'sd'): return Q + r * V3(-s * .10, .22, .55 + .20 * s * wave(u, 1, .1 * i))
        return Q + r * bank(k, s, i, u, 2.)
    sleeves(p, g)


f.clip('drag', .9, loop=True, fn=drag, events=[(.22, 'pull'), (.67, 'pull')], follow=SW)


def wrap(p, k_, lead, out, y=1.0, drop=0.):                                                                                      # sleeves wound round the body like thread on a spool; out 0..1 = how far they fly
    def g(k, s, i, Q):
        c = Q[0]; a0 = np.arctan2(c[0], c[2]); L = LONG[k] * (1 + 1.35 * out) + (.75 if k == 'arm' else .35) * out; n = len(Q); r = np.linspace(0, 1, n)[:, None]; wind = np.radians(-150 * (1 - out) - 34 * out) * lead; a = a0 + wind * r[:, 0]; R0 = np.hypot(c[0], c[2]); rad = R0 + (.20 * (1 - out) + L * out) * r[:, 0]; yy = c[1] + (y - c[1]) * r[:, 0] * (.25 + .60 * out) - drop * r[:, 0]; return mixq(Q, np.stack([np.sin(a) * rad, yy, np.cos(a) * rad], 1), k_)
    return sleeves(p, g)


def tell_whip(p, t, u):                                                                                                          # winds itself up, sinks, one sleeve pair stands up like flags
    k = key(t, (0, 0), (.45, 1, 'back'), (.85, 1)); b = ramp(t, .45, .6) * (1 - ramp(t, .75, .85)); waiter(p, 0., 1 - ramp(t, 0, .25)) if t < .25 else None; q = min(max(k, 0), 1); p.rot('body', 6 * k, 58 * k); p.rot('chest', 4 * k, 44 * k, -6 * k); p.move('body', y=-.10 * k); p.rot('head', -5 - 6 * k, -80 * k, 12 * k); p.rot('jaw', 18 * k); p.rot('lidL', 20 * k); p.rot('hat', 0, 2 * b * np.sin(t * 60), 8 * k); wrap(p, q, 1, 0)

    def flag(K, s, i, Q): c = Q[0]; d = V3(s * .95, .62 - .10 * i, .10); return mixq(Q, curve([c, c + d * LONG[K] * .6 + (0, .10, 0), c + d * (LONG[K] + .35) + (0, .06 * np.sin(t * 40 + i) * b, 0)], len(Q)), q)
    sleeves(p, flag, ['arm', 'sa'])


f.clip('tell_whip', .85, fn=tell_whip, events=dict(step=.1), follow=SW)


def do_whip(p, t, u):                                                                                                            # one full turn, sleeves 3 m out at chest height
    y = key(t, (0, 102), (.50, -360, 'lin'), (.72, -372, 'out'), (1., -360)); o = key(t, (0, 0), (.14, 1, 'out'), (.46, 1), (.78, 0)); k = key(t, (0, 1), (.14, 0)); p.rot('spin', 0, y - 102 * k); p.rot('body', 6 * k, 58 * k); p.rot('chest', 4 * k, 44 * k, -6 * k); p.move('body', y=-.10 * k); p.rot('head', -5 - 6 * k + 6 * o, -80 * k, 12 * k); p.rot('jaw', 18 * k + 26 * o); p.move('hat', y=.06 * o)
    for n in LEGS: p.move('foot' + n, y=.05 * o)
    if k > 0:
        wrap(p, k, 1, 0); sleeves(p, lambda K, s, i, Q: mixq(Q, curve([Q[0], Q[0] + V3(s * .95, .62 - .10 * i, .10) * LONG[K] * .6 + (0, .10, 0), Q[0] + V3(s * .95, .62 - .10 * i, .10) * (LONG[K] + .35)], len(Q)), k), ['arm', 'sa'])
    W = p.world(); g = p.where('spin'); M = W[0][p.sk.i('spin')]
    if o > 0:
        def fly(K, s, i, Q): c = M.T @ (Q[0] - g); a0 = (np.arctan2(c[0], c[2])); L = 2.62 if K == 'arm' else 1.25 + .22 * (i % 3) + LONG[K] * .5; r = np.linspace(0, 1, len(Q)); a = a0 + .55 * r * r; R0 = np.hypot(c[0], c[2]); rad = R0 + (L - R0 * .2) * r; q = np.stack([np.sin(a) * rad, c[1] + (1.05 - .05 * i - c[1]) * r * .8 + .06 * np.sin(r * 5 + t * 30), np.cos(a) * rad], 1); return mixq(Q, q @ M.T + g, o)                         # noqa: E306,E704
        sleeves(p, fly)
    w = ramp(t, .74, 1.0)
    if w > 0: waiter(p, 0., w)


f.clip('do_whip', 1., fn=do_whip, events=[(.02, 'step'), (.16, 'strike')], follow=SW)


def spawn(p, t, u):                                                                                                              # a rack under a pile of coats; it opens one eye, then stands to attention
    k = key(t, (0, 0), (.35, .06), (.75, 1, 'back'), (1.2, 1)); d = 1 - k; p.squash('body', 1 - .30 * d); p.rot('chest', 34 * d); p.move('chest', y=-.10 * d); p.rot('head', 30 * d - 5, 0, 10 * d); p.move('head', y=-.22 * d); p.rot('lidL', 90 * key(t, (.30, 1), (.45, 0))); p.rot('lidR', 90 * key(t, (.10, 1), (.25, .2), (.6, 0))); p.move('hat', y=-.06 * d + .16 * bump(t, .60, .95)); p.rot('hat', 26 * d); p.rot('jaw', 22 * bump(t, .55, 1.)); hang(p, 0., 0); fan(p, bump(t, .45, 1.02), t, 0, .9); w = ramp(t, .9, 1.2)
    if w > 0: waiter(p, 0., w)


f.clip('spawn', 1.2, fn=spawn, events=dict(open=.55, land=.95), follow=SW)


def hurt(p, t, u):
    k = bump(u, -.30, 1.); waiter(p, 0., 1.); p.rot('body', -9 * k, 0, 5 * k); p.rot('chest', -8 * k, 14 * k); p.rot('head', -5 - 12 * k, 12 * k, 14 * k); p.rot('jaw', 26 * k); p.move('hat', y=.12 * k); p.rot('hat', 0, 0, -20 * k); p.rot('lidL', -26 * k); p.rot('lidR', 60 * k); p.rot('hanger', 0, 0, 24 * k); W = p.world(); sleeves(p, lambda K, s, i, Q: Q + np.linspace(0, 1, len(Q))[:, None] * V3(s * .30, .34, .10) * k)


f.clip('hurt', .3, fn=hurt, follow=SW)


def stun(p, t, u):
    p.rot('body', 5 * wave(u, 1), 0, 7 * wave(u, 1, .25)); p.rot('chest', 6 + 5 * wave(u, 1, .1), 0, 7 * wave(u, 1, .33)); p.rot('head', 10 + 8 * wave(u, 1, .2), 10 * wave(u, 1), 14 * wave(u, 1, .45)); p.rot('jaw', 18); p.rot('lidL', 26); p.rot('lidR', 6); p.rot('eyeL', 24 * wave(u, 2), 24 * wave(u, 2, .25)); p.rot('eyeR', 24 * wave(u, 2, .5), 24 * wave(u, 2, .75)); p.rot('hat', 10, 0, 14 * wave(u, 1, .6)); p.rot('hanger', 0, 0, 26 * wave(u, 1, .7)); hang(p, u, 1.5)


f.clip('stun', 1.8, loop=True, fn=stun, follow=SW + DROP)


def taunt(p, t, u):                                                                                                              # takes off its hat to you, looks at the tag, waves you closer with ten sleeves
    k = key(t, (0, 0), (.30, 1, 'back'), (.80, 1), (1.05, 0)); b = bump(t, .35, .80); p.rot('body', 9 * k); p.rot('chest', 15 * k); p.rot('head', -5 + 13 * k, -14 * k, 9 * k); p.rot('jaw', 8 * k); p.rot('lidL', 30 * k); p.rot('lidR', 30 * k); p.move('hat', x=.36 * k, y=.32 * k, z=.10 * k); p.rot('hat', 0, 0, -38 * k); waiter(p, 0., 1.); h = p.where('hat')

    def g(K, s, i, Q):
        if K == 'arm' and s > 0: return mixq(Q, curve([Q[0], Q[0] + (.34, .02, .12), h + (.20, -.20, .0), h + (.05, -.10, .02)], 5), k)
        if K == 'arm': return None
        r = np.linspace(0, 1, len(Q))[:, None]; return Q + r * V3(s * .10, .30, .55) * k * (.75 + .25 * np.sin(t * 22 - i * .9))
    sleeves(p, g)


f.clip('taunt', 1.4, fn=taunt, follow=SW)


def panic(p, t, u):                                                                                                              # bald! two sleeves hide the knob, ten wave for help, it runs on the spot
    p.size('hat', .001); a = wave(u, 1)
    for i, k in enumerate(LEGS): p.move('foot' + k, y=.09 * max(np.sin(TAU * (u * 2 + (i in (0, 3)) * .5)), 0))
    p.move('body', y=-.05 + .035 * abs(wave(u, 2))); p.rot('body', 7, 9 * a, 6 * wave(u, 2)); p.rot('chest', 6, 10 * a); p.rot('head', 9, 24 * a, 9 * wave(u, 2)); p.rot('jaw', 30 + 6 * wave(u, 4)); p.rot('lidL', -26); p.rot('lidR', -16); p.size('eyeL', 1.16); p.size('eyeR', 1.12); p.rot('hanger', 0, 0, 16 * wave(u, 2, .2)); h = p.where('head', (0, 2.20, .02))

    def g(k, s, i, Q):
        if k == 'arm': return curve([Q[0], Q[0] + (s * .30, .22, .06), h + (s * .34, .02 + .03 * wave(u, 4), .06), h + (s * .16, -.01 + .03 * wave(u, 4, .5), .08)], 5)
        r = np.linspace(0, 1, len(Q))[:, None]; q = np.sin(TAU * (u * 2 + i * .23 + (s > 0) * .5)); return Q[0] + r * (V3(s * (.80 + .05 * i), .52 - .12 * i + .42 * q, .26 * np.cos(TAU * (u * 2 + i * .23))) * LONG[k] * 1.15) + np.sin(r * np.pi) * V3(0, -.12 * q, 0)
    sleeves(p, g)


f.clip('panic', .8, loop=True, fn=panic, events=[(.02, 'step'), (.22, 'step'), (.42, 'step'), (.62, 'step')], follow=SW)


def die(p, t, u):                                                                                                                # the coats slide off, the rack falls over like a tree
    a = key(t, (0, 0), (.18, 1, 'out'), (.42, .3)); b = key(t, (.40, 0), (.95, 1, 'in'), (1.06, .93, 'out'), (1.18, 1, 'in')); p.rot('chest', -12 * a); p.rot('head', -5 - 16 * a + 12 * b, 0, 10 * b); p.rot('jaw', 26 * a + 14 * b); p.rot('lidL', 95 * ramp(t, .7, 1.)); p.rot('lidR', 80 * ramp(t, .8, 1.1)); p.rot('spin', -84 * b, 0, 0); p.move('spin', y=.30 * b, z=.30 * b); p.move('hat', y=.10 * a + .30 * bump(t, .55, 1.1), z=-.20 * b); p.rot('hat', -30 * b); p.rot('hanger', 0, 0, 30 * a); p.squash('body', 1 - .05 * b)
    for n in LEGS: p.move('foot' + n, y=.05 * b)
    fan(p, bump(t, 0, .62) * .85, t, 0, .85)
    if b > 0: sleeves(p, lambda K, s, i, Q: mixq(Q, np.stack([Q[0][0] + s * np.linspace(0, 1, len(Q)) * LONG[K] * 1.05, np.maximum(Q[0][1] * (1 - np.linspace(0, 1, len(Q))) ** 2, .10), Q[0][2] + np.linspace(0, .16 - .10 * i, len(Q))], 1), b ** 2))


f.clip('die', 1.4, fn=die, events=dict(fall=.45, land=.95), follow=SW)

f.hit('hat', 'sphere', .34, (0, .12, .0), 'weak'); f.hit('head', 'sphere', .33, (0, .20, .06)); f.hit('chest', 'box', (1.08, .72, .86), (0, .02, .0)); f.hit('body', 'box', (1.02, .80, .92), (0, .24, 0)); f.hit('spin', 'box', (.86, .60, .96), (0, .28, 0)); f.hit('arm2L', 'capsule', (.15, .70), (0, -.10, .04)); f.hit('arm2R', 'capsule', (.15, .70), (0, -.10, .04)); f.hit('body', 'box', (1.66, 1.00, .90), (0, .30, 0))
f.point('mouth', 'jaw', (0, 1.83, .20), model=True); f.point('hat', 'hat', (0, 2.165, -.02), model=True); f.point('grab', 'root', (0, 1.08, 1.75), model=True); f.point('cuffL', 'arm3L', tuple(np.array(SL['arm'][2][-1])), model=True); f.point('cuffR', 'arm3R', tuple(np.array(SL['arm'][2][-1]) * (-1, 1, 1)), model=True)

if __name__ == '__main__': f.main()

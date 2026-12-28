"""THE HEADLINER: the main stage of a festival, which got up and walked off with the show. Sixteen meters. Two spotlights with barn doors for eyes, a drum riser for a lower jaw, a curtain for a lip, line arrays for ears, a row of stage lamps for a mohawk, truss legs in flight-case shoes, speaker stacks for fists.
Behind him: backstage. Torn-open curtains like a cape, fan, amplifiers, cables, a star. Four big red fuses: 1 left shoulder, 2 right shoulder, 3 back left, 4 back right. His belt is a real stage of 7 x 6.6 m; on it, under his chin, stands the master fader.
`enter` starts as an honest stage and stands up; `kneels` holds the deck level and still, 2.8 m above the ground; `die` starts from the kneeling pose and ends as an honest stage again."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))                                                    # noqa: E401,E702
from _f4 import *                                                                                                                 # noqa: F401,F403
manyhits()

f = Foe('headliner', 'THE HEADLINER', 'He never left the stage. The stage left with him.', floor=FLOOR, size=16.0, radius=4.6, height=16.0, tex=2048, pen=.042, accent='#ff3fa0', stats=dict(hp=6500, speed=2.0), stride=6.0, aim='head', aimLimit=(26, 14), outline=3.2, pitch=7)
H, K, A = V3(1.9, 5.9, 0), V3(2.55, 3.55, .85), V3(2.6, 1.25, .15); S, E, W = V3(4.5, 12.3, -.1), V3(6.35, 9.4, -.55), V3(6.2, 6.5, .8); EY = V3(1.36, 13.0, 2.30); DK = 7.2
f.bone('root', None, (0, 0, 0)); f.bone('hips', 'root', (0, 6.6, 0)); f.bone('chest', 'hips', (0, 7.3, -1.0)); f.bone('head', 'chest', (0, 11.9, -.7)); f.bone('jaw', 'chest', (0, 9.6, .3)); f.bone('kick', 'jaw', (0, 10.58, 1.72)); f.bone('hair', 'head', (0, 15.0, -.3)); f.bone('fan', 'chest', (0, 11.0, -2.6)); f.bone('fader', 'hips', (0, DK, .45)); f.bone('cap', 'fader', (0, 8.05, .62)); f.bone('skirt', 'hips', (0, 6.7, .5))
MX = V3(-1, 1, 1)
for q, m in (('L', MX), ('R', V3(1, 1, 1))):
    f.bone('can' + q, 'head', EY * m); f.bone('brow' + q, 'head', V3(1.36, 14.15, 2.7) * m); f.bone('ear' + q, 'head', V3(3.25, 14.3, .5) * m); f.bone('ear1' + q, 'ear' + q, V3(3.35, 13.2, .6) * m); f.bone('cym' + q, 'jaw', V3(2.52, 10.75, 1.25) * m)
    f.bone('thigh' + q, 'hips', H * m); f.bone('shin' + q, 'thigh' + q, K * m); f.bone('foot' + q, 'shin' + q, A * m); f.bone('up' + q, 'chest', S * m); f.bone('lo' + q, 'up' + q, E * m); f.bone('fist' + q, 'lo' + q, W * m); f.bone('curt' + q, 'chest', V3(3.3, 11.9, -2.7) * m); f.bone('curt1' + q, 'curt' + q, V3(3.6, 9.0, -2.8) * m)
FU = {1: V3(-4.5, 13.72, -.1), 2: V3(4.5, 13.72, -.1), 3: V3(-1.75, 9.35, -3.22), 4: V3(1.75, 9.35, -3.22)}
for n, q in FU.items(): f.bone('fuse%d' % n, 'chest', q)


# ---- bits a stage is made of
def truss(a, b, n, w, r=.095, up=(0, 0, 1)):
    """A square lattice beam from a to b: four chords and one diagonal per side and field."""
    a, b = V3(*a), V3(*b); R = _al(b - a, up); L = np.linalg.norm(b - a); h = w / 2; C = [(-h, -h), (h, -h), (h, h), (-h, h)]
    ch = [pipe([a + R @ V3(x, 0, z), a + R @ V3(x, L, z)], r, 5, 2, cap='flat') for x, z in C]; dg = []
    for k in range(n):
        for i in range(4):
            (x0, z0), (x1, z1) = C[i], C[(i + 1) % 4]; y0, y1 = L * k / n, L * (k + 1) / n; y0, y1 = (y0, y1) if (k + i) % 2 else (y1, y0); e = .012 * (i - 1.5); y0, y1 = y0 + e, y1 + e; dg.append(pipe([a + R @ V3(x0, y0, z0), a + R @ V3(x1, y1, z1)], r * .62, 4, 2, cap='flat'))
    return same(ch), same(dg)


def _al(d, up): y = d / np.linalg.norm(d); x = np.cross(y, V3(*up)); x /= np.linalg.norm(x); return np.stack([x, y, np.cross(x, y)], 1)     # noqa: E302,E704
def lattice(name, a, b, n, w, bone, **kw): c, d = truss(a, b, n, w, **kw); f.add(name + 'cL', c, 'steel', bone, contact=.3, line=.9); f.add(name + 'dL', d, 'steel2', bone, contact=.2, line=.6)       # noqa: E302,E704
def bulbs(name, pts, bone, r=.13, zone='bulb'): f.add(name, same([globe(p, r, 6, 3) for p in pts]), zone, bone, contact=0, line=.6)          # noqa: E302,E704
def woofer(r): return turned([(0, -.06), (r * 1.05, -.05), (r * 1.02, .10), (r * .86, .05), (r * .42, -.03), (r * .30, .08), (0, .12)], 13, edge=50, zones=['rim'] * 3 + ['cone'] + ['cream'] * 2)          # noqa: E302,E704


# ---- the belt: a stage deck, its bulbs, a skirt of pleated cloth, the hips under it
f.add('deck', rounded((7.0, .52, 6.6), .10, at=(0, DK - .26, .5)), 'deck', 'hips', dens=1.15, contact=.5); f.add('lipbar', merge(*[rounded(s, .05, at=c) for s, c in (((7.24, .20, .20), (0, 6.80, 3.84)), ((7.24, .20, .20), (0, 6.80, -2.84)), ((.20, .20, 6.7), (-3.54, 6.80, .5)), ((.20, .20, 6.7), (3.54, 6.80, .5)))]), 'neon', 'hips', contact=0, line=.7)
bulbs('bulbsD', [(x, 7.03, 3.86) for x in np.linspace(-3.2, 3.2, 10)] + [(s * 3.56, 7.03, z) for s in (-1, 1) for z in np.linspace(-2.2, 3.2, 7)] + [(x, 7.03, -2.86) for x in np.linspace(-3.0, 3.0, 7)], 'hips')
def cloth(u, v): a = u * TAU; c, s = np.cos(a), np.sin(a); e = lambda q: np.sign(q) * np.abs(q) ** .45; w = 1 + (.035 * np.cos(a * 20)) * (.3 + v) - .10 * v; return np.stack([e(c) * 3.28 * w, 6.74 - 1.35 * v - .16 * v * np.abs(np.sin(a * 5)), .5 + e(s) * 3.08 * w], 1)     # noqa: E302,E704
f.add('skirt', solid(sheet(cloth, 40, 2, .06, close_u=True, zones=('drape', 'drape'))), 'drape', lambda V: (lambda k: dict(skirt=k, hips=1 - k))(ss(6.7, 5.9, V[:, 1])), contact=.4, wobble=lambda V: ss(6.6, 5.6, V[:, 1]) * .5)
f.add('pelvis', rounded((4.6, 1.5, 3.4), .25, at=(0, 6.0, .1)), 'case', 'hips', contact=.5); f.add('monL', merge(rounded((1.25, .62, .8), .10, (-28, 0, 0), (-2.75, DK + .22, 3.18)), woofer(.27).at((-2.75, DK + .52, 2.98), R=look(V3(0, 1, -.6)))), 'case', 'hips', contact=.5); f.mirror('monL')

# ---- legs: lattice masts, a rubber knee, flight cases on casters for shoes
M = lambda q: q * MX                                                                                                              # noqa: E731
lattice('thigh', M(H), M(K), 3, .92, 'thighL'); lattice('shin', M(K), M(A) + V3(0, .1, 0), 3, .92, 'shinL')
f.add('hipL', globe(M(H), .74, 10, 6), 'pink', 'thighL', contact=.5); f.add('kneeL', merge(globe(M(K), .72, 10, 6), turned([(0, 0), (.52, 0), (.58, .10), (.40, .26), (0, .32)], 10).at(M(K) + V3(0, .05, .50), R=look(V3(0, .1, 1))).zoned('gold')), 'pink', 'shinL', contact=.5)
f.add('cuffL', turned([(0, -.32), (.80, -.32), (.86, -.10), (.70, .22), (.52, .34), (0, .36)], 12).at(M(A) + V3(0, .05, 0)), 'gold', 'footL', contact=.5)
f.add('shoeL', merge(rounded((2.25, .80, 3.0), .14, at=(-2.6, .80, .62)), rounded((2.05, .34, 1.5), .14, at=(-2.6, 1.22, 1.15), taper=.8)), 'case', 'footL', contact=.5); f.add('soleL', rounded((2.36, .20, 3.14), .06, at=(-2.6, .44, .62)), 'alu', 'footL', contact=.4)
f.add('cornL', same([globe((-2.6 + x * 1.06, .62 + y, .62 + z * 1.42), .20, 6, 4) for x in (-1, 1) for y in (0, .52) for z in (-1, 1)]), 'alu', 'footL', contact=.4, line=.8); f.add('latchL', same([rounded((.36, .40, .14), .04, at=(x, .82, 2.14)) for x in (-3.2, -2.0)] + [rounded((.36, .40, .14), .04, at=(x, .82, -.90)) for x in (-3.2, -2.0)]), 'gold', 'footL', contact=.4, line=.7)
f.add('castL', same([turned([(0, -.12), (.19, -.12), (.21, 0), (.19, .12), (0, .12)], 8, axis=(1, 0, 0)).at((-2.6 + x, .21, .62 + z)) for x in (-.8, .8) for z in (-1.2, 1.2)]), 'rubber', 'footL', contact=.3, line=.7)

# ---- the chest: backstage block, shoulder beam, shoulder pads
f.add('chest', merge(rounded((5.4, 4.9, 2.7), .22, at=(0, 9.65, -1.2)), rounded((5.9, .55, 3.0), .12, at=(0, 7.62, -1.2)).zoned('case'), rounded((5.9, .45, 3.0), .12, at=(0, 11.85, -1.2)).zoned('case')), 'panel', 'chest', dens=1.1, contact=.5)
c, d = truss((-4.4, 12.45, -.35), (4.4, 12.45, -.35), 8, 1.05, r=.11); f.add('beamc', c, 'steel', 'chest', contact=.3, line=.9); f.add('beamd', d, 'steel2', 'chest', contact=.2, line=.6)
f.add('padL', rounded((1.75, 1.15, 1.95), .20, at=(-4.5, 12.40, -.1), taper=.86), 'case', 'chest', contact=.5); f.add('ballL', globe(M(S) + V3(-.62, -.28, 0), .74, 10, 6), 'pink', 'upL', contact=.5)

# ---- arms and fists
S1, E1, W1 = M(S) + V3(-.45, -.45, 0), M(E), M(W); lattice('up', S1, E1, 3, .80, 'upL', r=.085); lattice('lo', E1, W1 + V3(0, .1, 0), 3, .80, 'loL', r=.085)
f.add('elbL', globe(E1, .62, 10, 6), 'pink', 'loL', contact=.5); f.add('wriL', turned([(0, -.30), (.66, -.30), (.74, -.10), (.60, .18), (.48, .30), (0, .32)], 12).at(W1 + V3(0, .05, 0)), 'gold', 'fistL', contact=.5)
f.add('wireAL', merge(pipe([S1 + V3(.2, .3, .5), S1 + V3(-.9, -1.2, .75), E1 + V3(-.55, .5, .45), E1 + V3(-.5, -.9, .5), W1 + V3(-.3, .3, .55)], .10, 5, 11), pipe([S1 + V3(.1, .2, -.5), S1 + V3(-.6, -1.6, -.85), E1 + V3(-.2, .2, -.75), E1 + V3(.1, -1.2, -.45), W1 + V3(.2, .3, -.5)], .10, 5, 11).zoned('cyan')), 'pinkw', Chain(['upL', 'loL'], tuple(W1), .8), contact=.3, line=.7)
FC = V3(-6.2, 4.95, 1.0); f.add('stackL', merge(rounded((2.65, 1.62, 2.25), .14, at=FC + V3(0, -.68, 0)), rounded((2.45, 1.22, 2.1), .14, at=FC + V3(0, .78, 0))), 'box', 'fistL', dens=1.1, contact=.5)
WO = [(x, -.68, 1.13, .56, 1) for x in (-.63, .63)] + [(x, -.68, -1.13, .56, -1) for x in (-.63, .63)]; f.add('woofL', same([woofer(r).at(FC + V3(x, y, z), R=look(V3(0, 0, s))) for x, y, z, r, s in WO] + [woofer(.56).at(FC + V3(-1.33, -.68, 0), R=look(V3(-1, 0, 0)))]), 'cone', 'fistL', contact=.3)
f.add('hornL', same([rounded((1.9, .70, .16), .06, at=FC + V3(0, .80, s * 1.05)) for s in (1, -1)]), 'gold', 'fistL', contact=.4); f.add('throatL', same([rounded((1.55, .42, .10), .04, at=FC + V3(0, .80, s * 1.12)) for s in (1, -1)]), 'maw', 'fistL', contact=0, line=.5)
f.add('knuckL', same([rounded((.52, .34, .60), .13, at=FC + V3(-.93 + .62 * k, -1.52, .82)) for k in range(4)]), 'alu', 'fistL', contact=.5, line=.8); f.add('thumbL', pipe([FC + V3(1.18, .35, .3), FC + V3(1.62, -.05, .75), FC + V3(1.42, -.55, 1.25)], [.30, .32, .26], 8, 6), 'pink', 'fistL', contact=.5)

# ---- the mouth: a dark stage door, a curtain for a lip, a riser with drums for a jaw
f.add('maw', rounded((4.9, 2.2, .24), .08, at=(0, 10.62, .16)), 'maw', 'chest', contact=0)
LP = V3((-2.95, 10.55, .75), (-2.40, 11.22, 1.50), (-1.25, 11.60, 2.15), (0, 11.74, 2.36), (1.25, 11.60, 2.15), (2.40, 11.22, 1.50), (2.95, 10.55, .75)); f.add('lip', pipe(LP, [.22, .32, .36, .34, .36, .32, .22], 10, 21), 'curtain', 'head', contact=.6)
f.add('roofm', plate([(-2.5, 0), (-1.9, 1.35), (0, 2.0), (1.9, 1.35), (2.5, 0)], .26, .06, at=(0, 11.52, .25), R=V3((1, 0, 0), (0, 0, -1), (0, 1, 0))), 'case', 'head', contact=.3); f.add('teethU', teeth(LP[1:-1] + V3(0, -.20, -.02), 8, [.36, .50, .44, .44, .50, .36], out=(0, -1, .05), r=.22, sharp=True, k=6, flat=.7), 'ivory', 'head', contact=.4, line=.8)
RI = [(-2.62, 0), (-2.62, -.55), (-2.25, -1.55), (-1.40, -2.30), (0, -2.60), (1.40, -2.30), (2.25, -1.55), (2.62, -.55), (2.62, 0)]; f.add('riser', plate(RI, .54, .08, at=(0, 9.54, .15), R=V3((1, 0, 0), (0, 0, 1), (0, -1, 0))), 'case', 'jaw', contact=.5); f.add('rug', plate([(x * .88, y * .88 - .05) for x, y in RI], .06, .02, at=(0, 9.83, .15), R=V3((1, 0, 0), (0, 0, 1), (0, -1, 0))), 'curtain', 'jaw', contact=.4, line=.5)
bulbs('bulbsJ', [(x * 1.02, 9.54, .15 - y * 1.02) for x, y in ((-2.62, -.45), (-2.44, -1.1), (-1.9, -1.87), (-1.05, -2.4), (0, -2.6), (1.05, -2.4), (1.9, -1.87), (2.44, -1.1), (2.62, -.45))], 'jaw')
def drum(r, h): return turned([(0, 0), (r, 0), (r * 1.07, .07), (r, .14), (r, h - .14), (r * 1.07, h - .09), (r * .99, h), (0, h - .02)], 12, zones=['gold'] * 3 + ['shell'] + ['gold'] * 2 + ['cream'])       # noqa: E302,E704
f.add('drums', same([drum(r, h).at(p, R=look(V3(*n))) for r, h, p, n in ((.46, .72, (-1.22, 9.84, 1.62), (-.14, 1, .20)), (.46, .72, (1.22, 9.84, 1.62), (.14, 1, .20)), (.52, .92, (-1.98, 9.84, .78), (-.12, 1, .05)), (.52, .92, (1.98, 9.84, .78), (.12, 1, .05)))]), 'shell', 'jaw', contact=.4)
f.add('kick', turned([(0, -.40), (.70, -.40), (.76, -.36), (.76, -.24), (.71, -.22), (.71, .22), (.76, .24), (.76, .38), (.70, .42), (0, .46)], 18, zones=['gold'] * 4 + ['shell'] + ['gold'] * 3 + ['cream']).at((0, 10.58, 1.72), R=look(V3(0, .05, 1))), 'cream', 'kick', contact=.4)
f.add('cymL', turned([(0, -.02), (.66, -.09), (.67, -.05), (.20, .04), (.13, .13), (0, .15)], 14).at((-2.52, 10.86, 1.25), R=look(V3(-.25, 1, .25))), 'gold', 'cymL', contact=.2); f.add('standL', pipe([(-2.40, 9.8, 1.1), (-2.51, 10.84, 1.24)], .05, 5, 2), 'alu', 'jaw', contact=.3); f.mirror('cymL', 'standL')

# ---- the head: housing, spotlights for eyes, mirror ball for a nose
f.add('skull', rounded((5.3, 2.7, 3.5), .24, at=(0, 13.05, -.75)), 'panel', 'head', contact=.5)
f.add('canL', turned([(0, -1.75), (.62, -1.75), (.80, -1.60), (.98, -1.10), (1.02, -.55), (1.20, -.50), (1.24, .22), (1.18, .34), (1.06, .30), (1.00, .05), (0, -.30)], 18, zones=['box'] * 5 + ['gold'] * 4 + ['pit']).at(M(EY), R=look(V3(0, 0, 1))), 'box', 'canL', contact=.4); f.mirror('canL')
f.eye('eyeL', M(EY) + V3(0, 0, -.16), .97, 'canL', flat=.80, white='#fff4b4', iris='#ff5aa8', pupil=.40, irisr=.58, lid='#4a2ab8', lidopen=36, lidtilt=15, glow=.95, veins=0, n=16, dens=1.3)
for n in ('eyeL', 'eyeR'): f.get(n).contact = 0
f.add('browL', plate([(-1.35, .0), (-1.02, .92), (.95, .92), (1.30, .0)], .13, .04, dome=.05).at((0, 0, 0), R=rot((-52, 0, 0))).at((0, 0, 0), R=rot((0, 0, -13))).at((-1.36, 14.10, 2.62)), 'box', 'browL', contact=.4); f.mirror('browL')
f.add('nose', globe((0, 12.40, 2.42), .42, 12, 8), 'mirror', 'head', contact=.5)

# ---- roof, neon, mohawk of lamps
def vault(u, v): x = (u - .5) * 2; z = -3.05 + 6.35 * v; y = 14.55 + 1.15 * (1 - np.abs(x) ** 2.2) + .30 * np.abs(x) ** 5 + .35 * ss(.62, 1., v) * (1 - x * x) - .25 * ss(.35, .0, v); return np.stack([x * 3.75, y, z], 1)     # noqa: E302,E704
f.add('roof', solid(sheet(vault, 13, 6, .24, zones=('under', 'canopy'))), 'canopy', 'head', dens=1.05, contact=.5); U = np.linspace(0, 1, 15)
f.add('rimF', pipe(vault(U, np.ones(15)) + V3(0, .12, .06), .14, 6, 20), 'neon', 'head', contact=0, line=.7); f.add('rimB', pipe(vault(U, np.zeros(15)) + V3(0, .12, -.06), .14, 6, 20), 'neon', 'head', contact=0, line=.7)
f.add('postL', same([pipe([(-3.0, 12.6, z), (-3.45, 14.6, z)], .10, 5, 2, cap='flat') for z in (-2.4, 2.2)]), 'steel', 'head', contact=.3, line=.8); f.mirror('postL')
HA = [(2.55, 52), (1.55, 34), (.50, 14), (-.55, -10), (-1.60, -34), (-2.60, -58)]; can = turned([(0, -.05), (.26, -.02), (.34, .16), (.40, .52), (.48, .56), (.48, .80), (.40, .82), (0, .78)], 10, zones=['box'] * 4 + ['gold'] * 2 + ['pit'])
hp = lambda z, a: (V3(0, float(vault(V3(.5, .5, .5)[:1], V3((z + 3.05) / 6.35, 0, 0)[:1])[0, 1]) + .14, z), rot((a, 0, 0)))                                          # noqa: E731
f.add('mohawk', same([can.at(hp(z, a)[0], R=hp(z, a)[1]) for z, a in HA]), 'box', 'hair', contact=.4, line=.8)
for col, ks in (('cyan', (0, 3)), ('neon', (1, 4)), ('bulb', (2, 5))): f.add('lens' + col, same([globe((0, .80, 0), (.38, .15, .38), 9, 4).at(hp(*HA[k])[0], R=hp(*HA[k])[1]) for k in ks]), col, 'hair', contact=0, line=.6)

# ---- line arrays for ears
def curve(k): a = np.radians(-4 + 9.5 * k); y = 14.15; z = .55                                                                     # noqa: E302,E704
EARS = []; q = V3(-3.42, 14.10, .55)
for k in range(5): a = -6 + 10 * k; EARS.append((q.copy(), a)); q = q + rot((a + 5, 0, 0)) @ V3(0, -.60, 0)
WE = lambda V: (lambda k: dict(ear1L=k, earL=1 - k))(ss(13.5, 12.9, V[:, 1]))                                                     # noqa: E731
f.add('earL', same([rounded((1.20, .54, .95), .07).at(p, R=rot((a, 0, 0))) for p, a in EARS]), 'box', WE, contact=.4, line=.9); f.add('grilL', same([rounded((.98, .36, .10), .03).at(p + rot((a, 0, 0)) @ V3(0, 0, .48), R=rot((a, 0, 0))) for p, a in EARS] + [rounded((.98, .36, .10), .03).at(p + rot((a, 0, 0)) @ V3(0, 0, -.48), R=rot((a, 0, 0))) for p, a in EARS]), 'pinkw', WE, contact=.2, line=.5); f.mirror('earL', 'grilL')

# ---- behind: fan, meters, patch bay, star, curtains
f.add('fanring', turned([(.80, -.10), (1.12, -.10), (1.16, .10), (1.04, .22), (.88, .20), (.803, -.096)], 18).at((0, 11.0, -2.55), R=look(V3(0, 0, -1))), 'gold', 'chest', contact=.4); f.add('fanpit', turned([(0, 0), (.86, 0), (.86, .04), (0, .04)], 16).at((0, 11.0, -2.56), R=look(V3(0, 0, -1))), 'maw', 'chest', contact=0, line=.3)
f.add('fanB', merge(*[plate([(.10, -.08), (.40, -.26), (.76, -.20), (.78, .10), (.40, .10), (.10, .08)], .05, .015).at(deg=(22, 0, 0)).at(deg=(0, 0, d)) for d in range(0, 360, 72)], globe((0, 0, -.03), (.17, .17, .12), 9, 5)).at((0, 11.0, -2.70)), 'cyan', 'fan', contact=.2, line=.7)
f.add('meterL', rounded((1.35, .95, .16), .05, at=(-1.85, 11.15, -2.58)), 'led', 'chest', contact=.3); f.mirror('meterL'); f.add('bay', rounded((1.65, 1.15, .22), .06, at=(0, 9.05, -2.60)), 'case', 'chest', contact=.4)
f.add('jacks', same([turned([(0, 0), (.13, 0), (.14, .08), (.08, .16), (0, .16)], 9).at((x, y, -2.70), R=look(V3(0, 0, -1))) for x in (-.5, 0, .5) for y in (8.80, 9.28)]), 'gold', 'chest', contact=.3, line=.6)
for i, (z, a, b, c) in enumerate((('pinkw', (-.5, 9.28), (-.9, 8.0), (-1.75, 8.2)), ('cyan', (.5, 9.28), (.95, 7.9), (1.75, 8.2)), ('orange', (0, 8.80), (-.4, 7.35), (-1.1, 7.35)), ('pinkw', (.5, 8.80), (.3, 7.25), (1.3, 7.4)))): f.add('cab%d' % i, pipe([(a[0], a[1], -2.80), (a[0] * 1.05, a[1] - .45, -3.10), (b[0], b[1], -3.12), (c[0], c[1], -2.75)], .085, 6, 11), z, 'chest', contact=.3, line=.7)
ST = [(np.sin(k * TAU / 10) * (1.15 if k % 2 == 0 else .52), np.cos(k * TAU / 10) * (1.15 if k % 2 == 0 else .52)) for k in range(10)]; f.add('star', plate(ST, .20, .05, dome=.10).at((0, 13.05, -2.58), R=rot((0, 180, 0))), 'gold', 'head', contact=.4); bulbs('bulbsS', [(x * .80, 13.05 + y * .80, -2.74) for x, y in ST[::2]], 'head', .11)
def cape(front):                                                                                                                  # noqa: E302
    zz, x0, x1 = (.42, 2.45, 3.70) if front else (-2.85, 2.45, 4.75)
    def g(u, v): pin = np.exp(-((v - .62) / .17) ** 2); w = (1 - .62 * pin) * (1 - .10 * v); c = x0 + (x1 - x0) * (.42 if front else .60); x = c + ((x0 + (x1 - x0) * u) - c) * w; return np.stack([-x, 12.05 - 4.75 * v - .10 * np.abs(np.sin(u * TAU * 2)) * (v > .9), zz + .13 * np.sin(u * TAU * (2.5 if front else 3.5)) * (1 - .4 * pin) + (.12 if front else -.18) * np.sin(np.pi * v)], 1)
    return solid(sheet(g, 8 if front else 12, 6, .07, zones=('curtain', 'curtain')))
WC = lambda V: (lambda k, m: dict(chest=1 - k, curtL=k * (1 - m), curt1L=k * m))(ss(12.0, 11.0, V[:, 1]), ss(9.6, 8.4, V[:, 1]))                                      # noqa: E731
f.add('capeL', cape(False), 'curtain', WC, contact=.4, wobble=lambda V: .6 * ss(11, 7.5, V[:, 1])); f.add('sideL', cape(True), 'curtain', 'chest', contact=.4); f.add('tieL', merge(ring((-3.83, 9.10, -3.00), .46, .10, 11, 5, sq=1.).at((0, 0, 0)), globe((-3.83, 8.95, -3.44), .17, 8, 5)), 'gold', 'curt1L', contact=.4); f.mirror('capeL', 'sideL', 'tieL')

# ---- the four fuses: glass as thick as a man, visible from everywhere
f.add('glass1', turned([(0, -.60), (.42, -.60), (.46, -.30), (.46, .30), (.42, .60), (0, .60)], 13, edge=70).at(FU[1]), 'hot', 'fuse1', contact=0); f.add('ends1', same([turned([(0, 0), (.53, .02), (.52, .30), (.34, .40), (0, .40)], 11).at(FU[1] + V3(0, s * .52, 0), R=look(V3(0, s, 0))) for s in (-1, 1)]), 'gold', 'fuse1', contact=.3)
for n in (2, 3, 4): [f.again(p + '1', p + str(n), 'fuse%d' % n, pos=FU[n] - FU[1]) for p in ('glass', 'ends')]
f.add('plateL', rounded((1.35, 2.25, .22), .07, at=FU[3] + V3(0, 0, .60)), 'haz', 'chest', contact=.4); f.add('clampL', same([rounded((.40, .26, .62), .06, at=FU[3] + V3(0, s * .72, .42)) for s in (-1, 1)]), 'alu', 'chest', contact=.4); f.mirror('plateL', 'clampL')

# ---- the master fader, under his chin
f.add('desk', merge(rounded((1.15, 1.45, .40), .08, (-10, 0, 0), (0, 7.95, .38)), rounded((1.45, .26, .80), .07, at=(0, 7.32, .42)).zoned('case')), 'desk', 'fader', dens=1.6, contact=.3); f.add('slot', rounded((.13, 1.08, .05), .02, (-10, 0, 0), (0, 7.98, .60)), 'maw', 'fader', contact=0, line=.4); f.add('cap', rounded((.62, .36, .34), .08, (-10, 0, 0), (0, 8.18, .74)), 'hot', 'cap', contact=0, line=.8)
for n in ('thighc', 'thighd', 'shinc', 'shind', 'hip', 'knee', 'cuff', 'shoe', 'sole', 'corn', 'latch', 'cast', 'pad', 'ball', 'upc', 'upd', 'loc', 'lod', 'elb', 'wri', 'wireA', 'stack', 'woof', 'horn', 'throat', 'knuck', 'thumb'): f.mirror(n + 'L')

f.coat('panel', '#6a3fe0', shade='#2a147a', hi='#c8b4ff', shine=.12, grime=.12); f.coat('case', '#3a3aa8', shade='#16165a', hi='#a4b0ff', shine=.18, grime=.15); f.coat('box', '#3448b4', shade='#141c60', hi='#a8bcff', shine=.18, grime=.12); f.coat('steel', '#d4daf6', shade='#6068b0', hi='#ffffff', shine=.45, grime=.1); f.coat('steel2', '#aab4e4', shade='#4a5298', hi='#ffffff', shine=.3, grime=.1); f.coat('alu', '#dfe4fa', shade='#6a70b4', hi='#ffffff', shine=.4, grime=.15)
f.coat('deck', '#ffa24a', shade='#b04a3a', hi='#ffe6b8', shine=.08, grime=.25); f.coat('neon', '#ff4fb4', shade='#ff2f98', hi='#ffd8f0', glow=1, ao=0, crease=0, shine=0, grime=0, scuff=0, line=.4); f.coat('bulb', '#fff2a0', shade='#ffcf4a', hi='#ffffff', glow=1, ao=0, crease=0, shine=0, grime=0, scuff=0, line=.4); f.coat('cyan', '#3ae4f4', shade='#1a84c8', hi='#e0ffff', glow=.55, shine=.2, grime=0); f.coat('pinkw', '#ff4fa8', shade='#a0146c', hi='#ffd0e8', glow=.2, shine=.2, grime=0); f.coat('orange', '#ff9a2a', shade='#b84a1c', hi='#ffe6a8', glow=.2, shine=.2, grime=0)
f.coat('drape', '#8a2ac0', shade='#3a0c6a', hi='#e0a8ff', scuff=0, grime=.1); f.coat('curtain', '#ff2f86', shade='#8a0c5c', hi='#ffc0dc', scuff=0, grime=.05, shine=.05); f.coat('pink', '#ff5fae', shade='#a01a78', hi='#ffd8ee', shine=.3, grime=.05); f.coat('gold', '#ffc63a', shade='#b8541c', hi='#fff8c0', shine=.45, grime=.05); f.coat('rubber', '#2c2258', shade='#100a30', hi='#8a7ad8', shine=.1)
f.coat('rim', '#ffc63a', shade='#b8541c', hi='#fff8c0', shine=.4, grime=0); f.coat('cone', '#ff6a3a', shade='#9a1c50', hi='#ffd8a8', shine=.12, grime=0); f.coat('cream', '#fff4dc', shade='#b894c8', hi='#ffffff', shine=.15, grime=.05); f.coat('desk', '#fff0d0', shade='#b894c8', hi='#ffffff', shine=.1, ao=0, crease=0, grime=0, glow=.25); f.coat('ivory', '#fffaf0', shade='#a894d0', hi='#ffffff', shine=.4, grime=0); f.coat('maw', '#3a0c58', shade='#16042c', hi='#a02a90', light=.2, crease=0, grime=0); f.coat('pit', '#1c1048', shade='#0c0628', light=0, crease=0, grime=0); f.coat('shell', '#22d0d8', shade='#126a9a', hi='#d8fff8', shine=.3, grime=0)
f.coat('mirror', '#dfe8ff', shade='#5a62b0', hi='#ffffff', shine=.8, grime=0); f.coat('canopy', '#24ccd8', shade='#145a9a', hi='#d0fff8', shine=.1, grime=.12); f.coat('under', '#2a1e78', shade='#120a40', hi='#7a6ae0', grime=.1); f.coat('led', '#1e1450', shade='#0e0830', glow=.75, light=0, crease=0, grime=0, shine=.1); hot(f, 'hot', glow=1.); f.coat('haz', '#ffb02a', shade='#a84a1c', hi='#ffe8a8', shine=.1, grime=.2)


@f.under
def paint(t):
    x, y, z = t.P.T; ax = np.abs(x); nx, ny, nz = np.abs(t.N).T
    d = t.at('deck'); top = d * (t.N[:, 1] > .7); t.fill(top * (np.mod(np.floor(z / .55), 2) == 0), '#ffb866'); t.fill(top * t.line(np.mod(z, .55) - .275, .016), '#8a3a3a'); t.fill(top * t.line(np.mod(x + .9 * np.mod(np.floor(z / .55), 3), 2.4) - 1.2, .014) * 1., '#8a3a3a'); t.fill(top * t.edge(np.abs(np.hypot(x, z - 1.9) - 1.25) - .07), '#fff4dc'); t.fill(top * t.edge(np.maximum(3.12 - ax, 0) * 0 + np.abs(ax - 3.15) - .06), '#ff4fb4'); t.fill(d * (1 - top) * t.bands(np.where(nz > nx, x, z) + (y - 6.9) * .9, .8, .5), '#7a3ae0')
    c = t.at('curtain') * (t.at('capeL') + t.at('sideL')); t.fill(c * (y < 7.78), '#ffc63a'); t.fill(c * (y < 7.72) * t.bands(x, .16, .4), '#c8641c'); t.fill(c * (y > 11.75), '#c81468'); dr = t.at('drape'); t.fill(dr * t.bands(y + .10 * np.abs(np.mod(np.where(nz > nx, x, z) / .9, 1) - .5) * 4, .62, .30), '#ff9a2a'); t.fill(dr * (y < 5.52), '#ffc63a')
    l = t.at('lip'); s, dd, a = t.along([tuple(q) for q in LP]); t.fill(l * t.bands(s, .34, .38), '#d01470'); r = t.at('riser') * (ny < .6); t.fill(r * (np.abs(y - 9.54) < .19), '#ff4fa8')
    cp = t.at('canopy'); t.fill(cp * t.bands(x + .55, 1.1, .5), '#fff4dc'); t.fill(cp * t.edge(np.abs(np.abs(np.mod(x + .55, .55) - .275) - .275) - .022), '#145a9a')
    b = t.at('box') * (t.at('stackL')); t.fill(b * t.line(np.abs(y - 5.02) - .03, .02), '#141c60'); t.fill(b * t.edge(1.42 - np.maximum(np.abs(x + 6.2) * 1.25, np.abs(z - 1.0) * 1.45)) * (ny > .7), '#4a62e0')
    ca = t.at('shoeL'); e = np.minimum(np.abs(np.abs(x + 2.6) - 1.12), 9) ; t.fill(ca * (ny < .7) * (np.abs(y - .84) < .10), '#22d0d8'); t.fill(ca * (nx > .7) * t.bands(z + y, .7, .16) * (np.abs(y - .84) > .12), '#5a60d8')
    h = t.at('haz'); t.fill(h * t.bands(x + y, .52, .5), '#2a1c5a'); g = t.at('grilL'); t.fill(g * t.bands(x, .15, .35), '#8a0c5c'); k = t.at('cone'); w = t.at('woofL')
    m = t.at('mirror'); az = np.arctan2(x, z - 2.42); el = np.arcsin(np.clip((y - 12.42) / .42, -1, 1)); i, j = np.floor(el / .30), np.floor(az / .32); q = np.mod(np.sin(i * 12.9 + j * 78.2) * 43758.5, 1); t.fill(m * (q > .72), '#ff9ad0'); t.fill(m * (q < .22), '#6ae0f4'); t.fill(m * (np.minimum(np.abs(np.mod(el / .30, 1) - .5), np.abs(np.mod(az / .32, 1) - .5)) > .43), '#5a62b0') if False else t.fill(m * ((np.mod(el / .30, 1) < .10) | (np.mod(az / .32, 1) < .10)), '#5a62b0')
    p = t.at('panel') * t.at('chest'); t.fill(p * (nx > .7) * t.bands(y, .62, .42), '#8a5aff'); t.fill(p * (nz > .7) * (z < -1) * t.edge(np.abs(np.abs(x) - 1.0) - .03), '#2a147a'); q = t.at('skull') * (nx > .7); t.fill(q * t.bands(y + z, .7, .45), '#8a5aff')
    fr = p * (nz > .7) * (z > 0) * (y < 9.6); an = np.arctan2(x, y - 7.9); t.fill(fr * (np.mod(an * 16 / TAU, 1) < .5), '#8f5cff'); mw = t.at('maw') * (z > .2) * (y > 9.6); rr = np.hypot(x * .55, y - 10.6); t.fill(mw * t.bands(rr, .42, .42), '#a01a78')


@f.over
def ink(t):
    def meter(cv):                                                                                                                # noqa: E306
        for i in range(9):
            n = [3, 6, 8, 5, 7, 9, 6, 4, 2][i]
            for j in range(n): x, y = -40 + i * 10, -27 + j * 6.4; cv.shape([(x - 3.6, y - 2.2), (x + 3.6, y - 2.2), (x + 3.6, y + 2.2), (x - 3.6, y + 2.2)], '#3affb0' if j < 5 else '#ffe04a' if j < 7 else '#ff5ab0', 0)
    t.decal((-1.85, 11.15, -2.7), (0, 0, -1), 1.30, meter, on='led', depth=.3)

    def bolt(cv): cv.shape([(8, 44), (-26, -4), (-4, -4), (-12, -44), (28, 10), (4, 10)], '#ffc63a', 4)                           # noqa: E306
    def flame(cv): cv.shape([(0, 44, 1), (18, 14), (30, 22, 1), (34, -10), (18, -38), (-18, -38), (-34, -10), (-24, 16, 1), (-10, 6)], '#ff9a2a', 4); cv.shape([(0, 12, 1), (12, -10), (8, -30), (-8, -30), (-12, -12)], '#fff2a0', 0)       # noqa: E306
    def heart(cv): cv.shape([(0, -38, 1), (36, 0), (32, 28), (14, 34), (0, 18, 1), (-14, 34), (-32, 28), (-36, 0)], '#ff5fae', 4); cv.brush([(-4, 22), (6, 6), (-6, -4), (4, -22)], 4)       # noqa: E306
    def smile(cv): cv.shape(ellipse((0, 0), 38, 38), '#22d0d8', 4); [cv.brush([(s * 10, 18), (s * 22, 4)], 6) for s in (-1, 1)]; [cv.brush([(s * 22, 18), (s * 10, 4)], 6) for s in (-1, 1)]; cv.shape([(-22, -8, 1), (0, -12), (22, -8, 1), (12, -26), (-12, -26)], '#fff4dc', 4)       # noqa: E306
    def star(cv): cv.shape([(np.sin(k * TAU / 10) * (42 if k % 2 == 0 else 18), np.cos(k * TAU / 10) * (42 if k % 2 == 0 else 18)) for k in range(10)], '#fff4dc', 4)     # noqa: E306
    for (px, py, pz), n, w, fn, tilt in (((-2.7, 10.4, -1.7), (-1, 0, 0), 1.05, bolt, 10), ((-2.7, 9.3, -.7), (-1, 0, 0), .95, heart, -12), ((2.7, 10.5, -.8), (1, 0, 0), 1.0, flame, -8), ((2.7, 9.2, -1.7), (1, 0, 0), 1.0, smile, 12), ((-2.65, 13.2, -1.2), (-1, 0, 0), 1.05, star, 0), ((2.65, 13.2, -1.2), (1, 0, 0), 1.05, bolt, 0)):
        t.decal((px, py, pz), n, w, fn, up=(0, 1, np.tan(np.radians(tilt))), depth=.4)
    t.decal((-3.75, .95, .3), (-1, 0, 0), .62, star, on='case', depth=.3); t.decal((0, 10.6, 2.2), (0, 0, 1), 1.10, lambda cv: ([(cv.shape([(s * 5, 4, 1), (s * 32, 22, 1), (s * 26, 2), (s * 12, -3)], INK, 0), cv.put(cv.mask(ellipse((s * 19, 6), 3.4, 3.4)), '#ff5fae')) for s in (-1, 1)], cv.shape([(-32, -10, 1), (0, -16), (32, -10, 1), (20, -34), (0, -39), (-20, -34)], '#5a0a4a', 3.4), [cv.shape([(x - 5, -13 - abs(x) * -.12, 1), (x + 5, -13 - abs(x) * -.12, 1), (x, -23, 1)], '#fffaf0', 1.6) for x in (-18, -6, 6, 18)]), on='cream', depth=.5)
    for s in (-1, 1): t.stroke([(s * .34, 7.52, .62), (s * .34, 8.48, .50)], .02, '#6a4a9a', on='desk', depth=6); [t.stroke([(s * .22, yy, .6), (s * .40, yy, .6)], .016, '#6a4a9a', on='desk', depth=8) for yy in np.linspace(7.55, 8.45, 7)]


# ---- poses. Left and right are given alike, x outward; feet and wrists are places, the rest are offsets
REST = dict(h=(0, 0, 0), hr=(0, 0, 0), ch=(0, 0, 0), hd=(0, 0, 0), jw=(0, 0, 0), fL=(*A, 0), fR=(*A, 0), wL=W, wR=W, rL=(0, 0, 0), rR=(0, 0, 0), kp=(.25, .1, 1.), ep=(.7, .2, -1.), lid=0., br=(0, 0), fd=1., eye=1.)
KNEE = {**REST, 'h': (0, -4.4, 0), 'ch': (-7, 0, 0), 'hd': (11, 0, 0), 'jw': (0, 0, 7), 'fL': (3.7, .75, -1.35, 160), 'fR': (3.7, .75, -1.35, 160), 'wL': (6.0, 3.24, 2.3), 'wR': (6.0, 3.24, 2.3), 'kp': (1.3, -.1, 1.), 'ep': (.9, .5, -.5), 'lid': 14., 'br': (.10, -14)}
SHOW = {**REST, 'h': (0, -6.42, 0), 'jw': (-2.0, .30, 0), 'fL': (4.9, 1.25, -2.9, 0), 'fR': (4.9, 1.25, -2.9, 0), 'wL': (6.0, 3.02, 1.3), 'wR': (6.0, 3.02, 1.3), 'kp': (.5, 1., -.4), 'ep': (.35, 1., -.6), 'lid': 80., 'br': (-.10, 10), 'fd': .01}


def mix(a, b, k):
    k = float(k); return {n: tuple(np.asarray(a[n], float) + (np.asarray(b[n], float) - np.asarray(a[n], float)) * k) if np.ndim(a[n]) else a[n] + (b[n] - a[n]) * k for n in a}


def with_(d, **kw):
    """Offsets on top of a pose; names as in REST."""
    d = dict(d)
    for n, v in kw.items(): d[n] = tuple(np.asarray(d[n], float) + np.asarray(v, float)) if np.ndim(d[n]) else d[n] + v
    return d


def toes(d):
    """Toes clear the ground while the feet turn over between standing (0) and kneeling (160)."""
    d = dict(d)
    for n in ('fL', 'fR'): x = d[n]; d[n] = (x[0], x[1] + 1.32 * float(np.sin(np.pi * np.clip(x[3] / 160., 0, 1))) ** 1.2, x[2], x[3])
    return d


def pose(p, d):
    p.move('hips', *d['h']); p.rot('hips', *d['hr']); p.rot('chest', *d['ch']); p.rot('head', *d['hd']); p.move('jaw', y=d['jw'][0], z=d['jw'][1]); p.rot('jaw', d['jw'][2])
    for q, s in (('L', -1), ('R', 1)):
        a, w, r = d['f' + q], d['w' + q], d['r' + q]; p.rot('foot' + q, a[3]); p.ik('thigh' + q, 'shin' + q, 'foot' + q, (s * a[0], a[1], a[2]), V3(s, 1, 1) * d['kp']); p.rot('fist' + q, r[0], s * r[1], s * r[2]); p.ik('up' + q, 'lo' + q, 'fist' + q, V3(s, 1, 1) * w, V3(s, 1, 1) * d['ep'])
        p.rot('lid' + q, d['lid']); p.move('brow' + q, y=d['br'][0]); p.rot('brow' + q, 0, 0, s * d['br'][1]); p.size('eye' + q, d['eye']); p.size('lid' + q, d['eye'])
    p.size('fader', max(d['fd'], .01)); return p


def beat(u, n, sharp=3.): x = np.mod(u * n, 1.); return float(np.exp(-x * sharp) * (1 - np.exp(-x * 40)))                          # noqa: E302,E704
def groove(p, u, n=8, k=1.): b = beat(u, n); p.size('kick', 1 + .07 * k * b, 1 + .07 * k * b, 1 + .22 * k * b); p.rot('fan', 0, 0, 72 * 5 * n / 8 * u); [p.rot('cym' + q, 5 * k * wave(u, n / 2, s), 0, 4 * k * wave(u, n / 2, s + .3)) for q, s in (('L', 0), ('R', .5))]; return b       # noqa: E302,E704


FOL = [(['ear' + q, 'ear1' + q], 2.0, .35, .28) for q in 'LR'] + [(['curt' + q, 'curt1' + q], .8, .30) for q in 'LR'] + [(['skirt'], 1.5, .35, .40)]; BAR = 60 / 128 * 4


def idle(p, t, u):
    b = groove(p, u); w = wave(u, 1); pose(p, with_(REST, h=(.22 * w, -.14 * b - .05, 0), hr=(0, 0, -1.4 * w), ch=(2 * b, 3 * w, 1.8 * w), hd=(5 * b - 1, 5 * wave(u, 1, -.1), 3 * wave(u, 2)), jw=(-.06 * b, 0, 4 * b), wL=(.10 * w, .12 * b, .25 * wave(u, 1, .2)), wR=(-.10 * w, .12 * b, -.25 * wave(u, 1, .2)), lid=60 * bump(u, .66, .72))); [p.rot('eye' + q, 5, 12 * np.clip(1.8 * wave(u, 1, .1), -1, 1)) for q in 'LR']


f.clip('idle', 2 * BAR, loop=True, fn=idle, follow=FOL)


def walk(p, t, u):
    zl, yl, on_ = stride(u, 6., 1.25, .60, 0.); zr, yr, onr = stride(u, 6., 1.25, .60, .5); b = wave(u, 1, .20); g = abs(wave(u, 1, .02)); groove(p, u, 6)
    pose(p, with_(REST, h=(-.40 * b, -.55 + .28 * g, 0), hr=(3, 5 * wave(u, 1), 2.5 * b), ch=(4, -8 * wave(u, 1), -3 * b), hd=(-4 + 3 * wave(u, 2), 4 * wave(u, 1), 2 * b), fL=(-.25, yl, zl - .1, 0 if on_ else -16 * bump(yl / 1.25, 0, 2)), fR=(-.25, yr, zr - .1, 0 if onr else -16 * bump(yr / 1.25, 0, 2)), wL=(0, .15, -1.5 * wave(u, 1, .20)), wR=(0, .15, 1.5 * wave(u, 1, .20)), rL=(14 * wave(u, 1, .2), 0, 0), rR=(-14 * wave(u, 1, .2), 0, 0), br=(-.06, 6)))


f.clip('move', 3.0, loop=True, fn=walk, events=[(.85, 'step'), (2.35, 'step')], follow=FOL); f.clip('walk', 3.0, loop=True, fn=walk, events=[(.85, 'step'), (2.35, 'step')], follow=FOL)


def stomp(q):
    s = -1 if q == 'L' else 1

    def fn(p, t, u):
        a = key(t, (0, 0), (.80, 1, 'back'), (1.0, 1.05), (1.10, 0, 'in')); b = key(t, (1.06, 0), (1.12, 1, 'out'), (1.8, 0, 'ease')); sh = np.sin(t * 34) * b; groove(p, u, 4, 1 + b); o = 'R' if q == 'L' else 'L'
        pose(p, with_(REST, h=(-s * .75 * a, -.35 * a - .75 * b, 0), hr=(-4 * a, 0, s * 5 * a), ch=(-8 * a + 12 * b, 0, s * 5 * a + 1.2 * sh), hd=(10 * a + 6 * b + 2 * sh, -s * -8 * a, 0), jw=(-.10 * a - .25 * b, 0, 10 * b), **{'f' + q: (.35 * a, 3.6 * a, 1.7 * a, -24 * a), 'w' + q: (.6 * a + .3 * b, 1.6 * a - .5 * b, .6 * a), 'w' + o: (.9 * a + .3 * b, 2.6 * a - .4 * b, -.4 * a), 'r' + o: (0, 0, 20 * a)}, br=(-.08 * a + .12 * b, 12 * a), lid=-14 * b + 10 * a)); [p.rot('eye' + e, 22 * a + 10 * b, s * 14 * a) for e in 'LR']; [p.rot('cym' + e, 20 * sh, 0, 14 * sh) for e in 'LR']
    return fn


f.clip('stompl', 1.8, fn=stomp('L'), events=[(.45, 'open'), (1.1, 'land')], follow=FOL); f.clip('stompr', 1.8, fn=stomp('R'), events=[(.45, 'open'), (1.1, 'land')], follow=FOL)


def sweep(p, t, u):
    """Both eyes wide open. Left goes left to right, right the other way round, and nobody can do that and look clever."""
    k = ramp(t, 0, .35) * (1 - ramp(t, 3.7, 4.0)); x = -1 + 2 * float(np.clip(u, 0, 1)); groove(p, u, 8, .6); pose(p, with_(REST, h=(0, -.5 * k, 0), ch=(9 * k, 7 * x * k, 0), hd=(11 * k, 4 * x * k, 0), jw=(-.18 * k, 0, 8 * k), wL=(1.1 * k, 1.8 * k, .8 * k), wR=(1.1 * k, 1.8 * k, .8 * k), rL=(-30 * k, 0, 16 * k), rR=(-30 * k, 0, 16 * k), br=(.34 * k, -8 * k), lid=-40 * k, eye=.10 * k + .03 * np.sin(t * 30) * k))
    p.rot('canL', 7 * k, 27 * x * k); p.rot('canR', 7 * k, (4 - 27 * x) * k); p.rot('eyeL', 6 * k, 18 * x * k); p.rot('eyeR', 6 * k, -18 * x * k)


f.clip('sweep', 4.0, fn=sweep, events=[(.35, 'open')], follow=FOL)


def bass(p, t, u):
    """Fills the chest, drops the jaw, and the kick drum comes to meet you."""
    a = key(t, (0, 0), (.85, 1, 'ease'), (1.0, 1.08), (1.10, 0, 'in')); b = key(t, (1.04, 0), (1.12, 1, 'out'), (1.45, .55), (2.0, 0, 'ease')); q = tremble(t, .5, .75, 1.08, 11); sh = np.sin(t * 40) * b
    pose(p, with_(REST, h=(0, .15 * a - .85 * b, -.2 * a), ch=(-13 * a + 15 * b, 0, 1.0 * q), hd=(-9 * a + 10 * b + 1.5 * sh, 0, 1.2 * q), jw=(.10 * a - .42 * b, .10 * b, -5 * a + 8 * b), wL=(.9 * a + .5 * b, 2.6 * a - .3 * b, -1.1 * a + 1.5 * b), wR=(.9 * a + .5 * b, 2.6 * a - .3 * b, -1.1 * a + 1.5 * b), rL=(-25 * a, 0, 25 * a), rR=(-25 * a, 0, 25 * a), lid=46 * a - 26 * b, br=(-.05 * a + .28 * b, 14 * a - 10 * b), eye=.10 * b)); p.size('chest', 1 + .06 * a, 1 + .025 * a, 1 + .10 * a - .04 * b)
    p.size('kick', 1 + .10 * a + .50 * b + .06 * sh, 1 + .10 * a + .50 * b + .06 * sh, 1 - .2 * a + 1.3 * b); p.move('kick', z=-.2 * a + .5 * b); [p.size('fist' + e, 1 + .10 * b + .04 * sh) for e in 'LR']; [p.rot('cym' + e, 26 * sh, 0, 18 * sh) for e in 'LR']; [p.rot('ear' + e, 0, 0, z * (3 * b + 2 * sh)) for e, z in (('L', -1), ('R', 1))]; p.rot('fan', 0, 0, 720 * u)


f.clip('bass', 2.0, fn=bass, events=[(.5, 'open'), (1.1, 'fire')], follow=FOL)


def confetti(p, t, u):
    """Paper takes a run-up: the head goes back, cheeks full, and out over the drums."""
    a = key(t, (0, 0), (.62, 1, 'back'), (.80, 1.05), (.90, 0, 'in')); b = key(t, (.85, 0), (.93, 1, 'out'), (1.3, .4), (1.8, 0, 'ease')); sh = np.sin(t * 38) * b; groove(p, u, 4)
    pose(p, with_(REST, h=(0, -.35 * a - .15 * b, -.25 * a + .3 * b), ch=(-9 * a + 9 * b, 0, 0), hd=(-15 * a + 12 * b, 0, 1.4 * sh), jw=(.12 * a - .42 * b, 0, -8 * a + 11 * b), wL=(-1.3 * a + 1.5 * b, .5 * a + 1.5 * b, 1.0 * a), wR=(-1.3 * a + 1.5 * b, .5 * a + 1.5 * b, 1.0 * a), rL=(0, 30 * a, 24 * b), rR=(0, 30 * a, 24 * b), lid=30 * a - 24 * b, br=(.10 * a + .24 * b, -10 * b), eye=.08 * b)); [p.rot('cym' + e, 30 * sh, 0, 20 * sh) for e in 'LR']


f.clip('confetti', 1.8, fn=confetti, events=[(.45, 'open'), (.9, 'fire')], follow=FOL)


def smash(p, t, u):
    """Right stack, straight down in front of him."""
    a = key(t, (0, 0), (.26, 1, 'out'), (.33, 1), (.40, 0, 'in')); b = key(t, (.32, 0), (.40, 1, 'in'), (.62, 1), (1.1, 0, 'ease')); sh = np.sin(t * 46) * bump(t, .40, .85); groove(p, u, 2)
    d = with_(REST, h=(.2 * b, -.3 * a - 2.2 * b, .5 * b), hr=(11 * b, 0, 0), ch=(-10 * a + 20 * b, 10 * a - 14 * b, 0), hd=(8 * a - 19 * b + 2 * sh, -8 * b, 0), jw=(-.05 * b, 0, 7 * b), fR=(.2 * b, 0, -1.0 * b, 0), fL=(.3 * b, 0, .8 * b, 0), wL=(.8 * a + .6 * b, 1.2 * a + .5 * b, -.8 * b), br=(-.06, 14), lid=8 * a - 16 * b); d['wR'] = tuple(lerp(lerp(W, (5.2, 15.2, .6), a), (1.6, 3.35, 7.6), b)); d['rR'] = (-70 * a + 6 * sh, 0, 0); d['ep'] = tuple(lerp(REST['ep'], (1., .3, -.3), max(a, b))); pose(p, d); [p.rot('cym' + e, 24 * sh, 0, 16 * sh) for e in 'LR']


f.clip('smash', 1.1, fn=smash, events=[(.2, 'open'), (.40, 'strike')], follow=FOL)


def kneel(p, t, u):
    k = key(t, (0, 0), (.35, .10), (.95, 1.03, 'in'), (1.05, .97), (1.25, 1)); j = key(t, (0, 0), (.30, -.6, 'out'), (.95, 0)); b = bump(t, .95, 1.45); sh = np.sin(t * 40) * b; w = key(t, (0, 0), (1.10, 1.02, 'in'), (1.25, 1)); groove(p, u, 2, 1 - .5 * k)
    d = toes(mix(REST, KNEE, k)); x = mix(REST, KNEE, w); d['wL'], d['wR'] = x['wL'], x['wR']; pose(p, with_(d, ch=(12 * j + 10 * b, 0, 1.5 * sh), hd=(-14 * j * 0 + 14 * b, 0, 3 * sh), jw=(-.35 * b, 0, 10 * b), lid=-30 * bump(t, .1, 1.0), wL=(1.5 * bump(t, .1, .9), 1.5 * bump(t, .1, .9), 0), wR=(1.5 * bump(t, .1, .9), 2.2 * bump(t, .1, .9), 0))); [p.rot('cym' + e, 26 * sh, 0, 18 * sh) for e in 'LR']; [p.rot('eye' + e, 0, 20 * np.sin(t * 9) * bump(t, 0, 1.1)) for e in 'LR']; p.size('cap', 1 + .25 * ramp(t, 1.2, 1.5))


f.clip('kneel', 1.6, fn=kneel, events=[(.95, 'land')], floor=None, follow=FOL)


def kneels(p, t, u):
    """Out of breath. The belt keeps perfectly still: people stand on it."""
    b = wave(u, 2); pose(p, with_(KNEE, ch=(-2.2 * b, 1.5 * wave(u, 1), 0), hd=(3 * b, 7 * wave(u, 1, .1), 5 * wave(u, 1, .3)), jw=(-.05 + .06 * b, 0, 4 * b), lid=8 * wave(u, 2, .1) + 50 * bump(u, .60, .68), rL=(0, 0, 0))); p.size('chest', 1, 1, 1 + .035 * b); [p.rot('eye' + e, 10 * wave(u, 1, s), 14 * wave(u, 1, .25 + s)) for e, s in (('L', 0), ('R', .5))]; p.size('cap', 1.25 + .14 * wave(u, 4)); p.rot('fan', 0, 0, 72 * u); p.rot('hair', .8 * b)


f.clip('kneels', 3.0, loop=True, fn=kneels, floor=None, follow=FOL)
f.clip('rise', 1.6, fn=lambda p, t, u: (lambda k, g: (groove(p, u, 2, k), pose(p, with_(toes(mix(KNEE, REST, k)), h=(0, -.5 * g, 0), ch=(18 * g, 0, 4 * np.sin(t * 22) * bump(t, .1, .9)), hd=(-12 * g, 0, 0), lid=-20 * bump(t, .7, 1.5), br=(-.08 * bump(t, .5, 1.5), 22 * bump(t, .4, 1.5)))), p.size('cap', 1 + .25 * (1 - k))))(key(t, (.30, 0), (1.15, 1.04, 'ease'), (1.45, 1)), bump(t, 0, .75)), floor=None, follow=FOL)


def enter(p, t, u):
    """An honest stage. Then the lamps look at you, the towers take hold, and it gets up."""
    k = key(t, (.95, 1), (1.35, .94, 'out'), (2.35, .0, 'ease')); w = key(t, (.9, 1), (1.5, .85), (2.4, 0, 'ease')); sh = np.sin(t * 38); d = mix(REST, SHOW, k); x = mix(REST, SHOW, w); d['wL'], d['wR'] = x['wL'], x['wR']; d['lid'] = key(t, (.42, 80), (.52, 10, 'out'), (.60, 60), (.72, -10, 'back'), (1.4, 0)); d['fd'] = ramp(t, 1.5, 2.0); d['jw'] = mix(REST, SHOW, key(t, (.95, 1), (1.5, 0, 'back')))['jw']
    a = key(t, (2.35, 0), (2.80, 1, 'out'), (2.90, 1), (3.0, 0, 'in')); b = key(t, (2.96, 0), (3.03, 1, 'out'), (4.0, 0, 'ease')); q = tremble(t, .75, .95, 1.6, 12); r = bump(t, 3.05, 3.95)
    pose(p, with_(d, h=(-.6 * a, .05 * q - .7 * b, 0), ch=(14 * bump(t, 1.0, 2.1) - 8 * a + 9 * b - 8 * r, 0, 1.2 * q), hd=(-6 * bump(t, .7, 1.4) + 8 * a - 8 * r, 14 * np.sin(TAU * ramp(t, .85, 1.7)), 0), jw=(-.75 * r, 0, 14 * r), fL=(.3 * a, 3.2 * a, 1.4 * a, -20 * a), wL=(1.2 * r, 3.2 * r + a, .6 * r), wR=(1.2 * r, 3.2 * r + 1.8 * a, .6 * r), rL=(-30 * r, 0, 24 * r), rR=(-30 * r, 0, 24 * r), br=(.10 * bump(t, .6, 1.1), 12 * a + 8 * r), eye=.10 * r + .15 * bump(t, .62, 1.0))); p.rot('fan', 0, 0, 360 * ramp(t, .6, 4)); [p.rot('cym' + e, 24 * sh * (b + .5 * abs(q)), 0, 16 * sh * b) for e in 'LR']; p.size('kick', 1 + .25 * r + .05 * sh * r)


f.clip('enter', 4.0, fn=enter, events=[(.70, 'open'), (3.0, 'land')], floor=None, follow=FOL); f.clip('spawn', 1.0, fn=lambda p, t, u: pose(p, SHOW), floor=None)
f.clip('hurt', .5, fn=lambda p, t, u: (pose(p, with_(REST, h=(0, -.25 * hit(u), -.2 * hit(u)), ch=(-7 * hit(u), 0, 5 * hit(u)), hd=(-6 * hit(u), 0, -9 * hit(u)), jw=(-.40 * hit(u), 0, 10 * hit(u)), lid=56 * hit(u), br=(.12 * hit(u), -16 * hit(u)), wL=(.7 * hit(u), .8 * hit(u), 0), wR=(.7 * hit(u), .8 * hit(u), 0))), [p.rot('cym' + e, 20 * hit(u)) for e in 'LR']), follow=FOL)
f.clip('stun', 2.4, loop=True, fn=lambda p, t, u: (pose(p, with_(REST, h=(.35 * wave(u, 1), -.7, 0), ch=(7, 5 * wave(u, 1), 6 * wave(u, 1, .1)), hd=(8, 10 * wave(u, 1, .2), 9 * wave(u, 1, .3)), jw=(-.35, 0, 9 + 3 * wave(u, 2)), lid=20, br=(.16, -16), wL=(-.2, -.6, .7 * wave(u, 1, .2)), wR=(-.2, -.6, -.7 * wave(u, 1, .2)))), [p.rot('eye' + e, 22 * wave(u, 2, s), 22 * wave(u, 2, .25 + s)) for e, s in (('L', 0), ('R', .5))], p.rot('fan', 0, 0, 72 * u)), follow=FOL)


def taunt(p, t, u):
    """Both stacks up, once round with the hips: he hears a crowd nobody else hears."""
    k = ramp(t, 0, .45) * (1 - ramp(t, 1.65, 2 * BAR / 2)); b = beat(u, 4); w = wave(u, 2); groove(p, u, 4, 1.4); pose(p, with_(REST, h=(.35 * w * k, -.35 * b * k, 0), hr=(0, 0, -3 * w * k), ch=(-9 * k, 0, 4 * w * k), hd=(-8 * k + 10 * b * k, 0, -6 * w * k), jw=(-.45 * b * k, 0, 12 * b * k), wL=(.4 * k, (9.2 + 1.0 * w) * k, -.4 * k), wR=(.4 * k, (9.2 - 1.0 * w) * k, -.4 * k), rL=(180 * k * 0 - 20 * k, 0, 12 * w * k), rR=(-20 * k, 0, -12 * w * k), ep=(1.2 * k, -.4 * k, .4 * k), lid=34 * k, br=(.2 * k, -4 * k)))


f.clip('taunt', BAR, fn=taunt, events=dict(voice=.4), follow=FOL)


def die(p, t, u):
    """From his knees. The show is over: one last spin of the eyes, the stacks drop where stacks belong, the belt sinks to the ground, the riser comes down on it, the lamps go out one after the other. A stage. A good one."""
    q = tremble(t, .0, .25, 1.35, 9); k = key(t, (1.15, 0), (2.35, 1.0, 'in'), (2.55, .955, 'out'), (2.78, 1, 'in')); w = key(t, (.75, 0), (1.35, 1, 'in')); fl = key(t, (1.0, 0), (2.4, 1, 'ease')); d = mix(KNEE, SHOW, k); d['h'] = tuple(lerp(KNEE['h'], SHOW['h'], k)); sh = np.sin(t * 38)
    up = bump(t, .10, .95); d['wL'] = tuple(lerp(KNEE['wL'], SHOW['wL'], w) + V3(.6 * up, 5.2 * up, 0)); d['wR'] = tuple(lerp(KNEE['wR'], SHOW['wR'], w) + V3(.6 * up, 4.2 * up, .8 * up)); a = mix(KNEE, SHOW, fl); d['fL'] = tuple(V3(*a['fL'][:3]) + V3(0, 1.3 * bump(t, 1.0, 2.4), 0)) + (a['fL'][3],); d['fR'] = tuple(V3(*a['fR'][:3]) + V3(0, 1.0 * bump(t, 1.2, 2.4), 0)) + (a['fR'][3],); d['kp'] = a['kp']; d['ep'] = a['ep']
    j = key(t, (2.95, 0), (3.30, 1, 'in'), (3.42, .93, 'out'), (3.55, 1, 'in')); d['jw'] = tuple(lerp(V3(-.5, 0, 14) * (1 - ramp(t, 2.4, 2.9)), SHOW['jw'], j)); d['ch'] = (-7 - 8 * up + 16 * bump(t, 1.2, 2.5) + 9 * ramp(t, .9, 1.4) * (1 - ramp(t, 2.8, 3.6)), 0, 7 * q + 3 * sh * bump(t, 2.35, 2.9)); d['ch'] = tuple(V3(*d['ch']) * (1 - ramp(t, 3.4, 3.9))) if t > 3.4 else d['ch']
    h1 = key(t, (3.7, 0), (4.05, 1, 'ease'), (4.5, 1), (4.95, 0, 'ease')); d['hd'] = tuple(V3(11 * (1 - ramp(t, 2.6, 3.6)) + 10 * bump(t, 2.3, 2.9) + 13 * h1, 0, 16 * q + 5 * sh * bump(t, 2.35, 2.9))); d['fd'] = max(.01, 1 - ramp(t, .10, .32)); d['br'] = tuple(lerp((.30, -18), SHOW['br'], ramp(t, 3.0, 3.8)))
    d['lid'] = key(t, (0, -30), (2.4, -20), (2.55, 40, 'out'), (3.0, 0), (3.8, 26), (4.9, 34), (5.35, 80, 'ease')); d['eye'] = 1 + .12 * (1 - ramp(t, 1.4, 2.0)); pose(p, d); e_ = 1 - ramp(t, 1.9, 2.6)
    for e, s in (('L', 0), ('R', .5)): p.rot('eye' + e, 24 * e_ * np.sin(TAU * (t * 1.6 + s)) + 16 * h1, 24 * e_ * np.cos(TAU * (t * 1.6 + s))); c = bump(t, .1, 1.2) + bump(t, 2.35, 3.0) + 1.2 * bump(t, 3.28, 4.2); p.rot('cym' + e, 22 * sh * c, 0, 15 * sh * c)
    p.rot('fan', 0, 0, 720 * (1 - (1 - min(t / 4.5, 1)) ** 2)); p.size('kick', 1 + .3 * bump(t, .05, .5) + .2 * bump(t, 3.28, 3.7)); p.rot('hair', 2 * sh * bump(t, 2.35, 3.0))
    for n in FU: x = bump(t, .15 * n, .15 * n + .5); p.rot('fuse%d' % n, 12 * np.sin(t * 50 + n) * x, 0, 12 * np.sin(t * 43 + n) * x)


f.clip('die', 6.0, fn=die, events=[(.10, 'open'), (1.35, 'land'), (2.35, 'land'), (3.30, 'land')], floor=None, follow=FOL)

# ---- what can be hit
for n, q in FU.items(): f.hit('fuse%d' % n, 'sphere', 1.0, (0, 0, 0), 'weak')
f.hit('cap', 'sphere', .85, inbone(f, 'cap', (0, 8.05, .70)), 'weak', when='open'); C = lambda b, s, at, **k: f.hit(b, 'box', s, inbone(f, b, at), **k)                                                       # noqa: E731
C('chest', (5.9, 4.9, 3.0), (0, 9.7, -1.2)); C('head', (7.6, 4.3, 5.9), (0, 13.65, .2)); C('jaw', (5.4, 1.9, 2.9), (0, 10.2, 1.5)); C('hips', (7.3, 1.9, 6.9), (0, 6.42, .5)); C('chest', (10.2, 1.3, 1.6), (0, 12.4, -.3))
for q, m in (('L', MX), ('R', V3(1, 1, 1))): C('fist' + q, (2.9, 3.3, 2.6), FC * MX * m + V3(0, .1, 0)); C('foot' + q, (2.6, 1.6, 3.4), V3(2.6, .85, .62) * m); C('thigh' + q, (1.5, 3.0, 1.7), (H + K) / 2 * m); C('shin' + q, (1.4, 2.6, 1.6), (K + A) / 2 * m)
f.point('mouth', 'jaw', (0, 10.6, 2.9), model=True); f.point('eye1', 'canL', M(EY) + V3(0, 0, .6), model=True); f.point('eye2', 'canR', EY + V3(0, 0, .6), model=True); f.point('stage', 'hips', (0, DK, 1.6), model=True); f.point('fader', 'cap', (0, 8.15, .85), model=True)
for n, q in FU.items(): f.point('fuse%d' % n, 'fuse%d' % n, (0, 0, 0))
for q, m in (('L', MX), ('R', V3(1, 1, 1))): f.point('fist' + q, 'fist' + q, V3(6.2, 3.45, 1.0) * m, model=True); f.point('foot' + q, 'foot' + q, V3(2.6, .1, .6) * m, model=True)

if __name__ == '__main__': f.main()

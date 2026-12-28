"""PEARL CLUTCHER, mini boss of floor 5: an oyster who sings opera. Her two valves are a floor-long coat with an ermine collar, her hair is an anemone, her gloves are coral up to the elbow,
her eyes swim behind huge opera glasses, and she never lets go of the pearl: it is her mirror ball. Red hot pearl = shoot it or pull it out of her hands. Without it she is a sobbing heap."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))                                                    # noqa: E401,E702
from _f5 import *                                                                                                                 # noqa: F401,F403

f = Foe('pearl', 'PEARL CLUTCHER', 'She clutches. You pull. Nobody claps.', floor=FLOOR, size=4.5, radius=1.5, height=4.5, tex=2048, pen=.0125, accent='#ff7ad8', stats=dict(hp=2600, speed=.8), aim='head', aimLimit=(30, 14), outline=1.7, pitch=8); manyhits()
f.bone('root', None, (0, 0, 0)); f.bone('hips', 'root', (0, .95, -.12)); f.bone('waist', 'hips', (0, 1.45, -.10)); f.bone('chest', 'waist', (0, 1.92, -.08)); f.bone('head', 'chest', (0, 2.62, -.02)); f.bone('jaw', 'head', (0, 2.82, .14)); f.bone('glass', 'head', (0, 3.16, .74)); f.bone('hair0', 'head', (0, 3.45, -.02)); f.bone('hair1', 'hair0', (.02, 3.92, -.02))
HZ = -.82; f.bone('valves', 'root', (0, 2.2, HZ)); SL, EL, HL = V3(-.64, 2.24, .0), V3(-1.02, 1.72, .22), V3(-.70, 1.84, .90); PB = V3(0, 1.95, 1.12); PR = .62; OB = 72.
for s, q in ((-1, 'L'), (1, 'R')):
    m = V3(-s, 1, 1); f.bone('valve' + q, 'valves', (s * .02, 2.2, HZ)); f.bone('flap' + q, 'valve' + q, (s * 1.22, 2.2, -.75)); f.bone('arm' + q, 'chest', SL * m); f.bone('fore' + q, 'arm' + q, EL * m); f.bone('hand' + q, 'fore' + q, HL * m); f.bone('fing' + q, 'hand' + q, (HL + (0, 0, .17)) * m); f.bone('brow' + q, 'head', (s * .28, 3.47, .62)); f.bone('ear' + q, 'head', (s * .57, 2.96, .12)); f.bone('tear' + q, 'head', (s * .20, 3.05, .10)); f.bone('train' + q, 'root', (s * .40, .30, -.10))
f.bone('pearl', 'root', PB); f.bone('pearlhot', 'pearl', PB); BB = V3(0, 1.20, -.12); f.bone('ball', 'root', BB)

# ---- the valves: half an egg each, fluted like a fan, built shut and then opened by OB degrees for the bind pose
RIB = 7.5


def valve(u, v):
    """u 0 hinge .. 1 front rim, v 0 bottom .. 1 top; the left half, shut."""
    th = np.pi * u; y = .40 + 3.72 * v; rr = np.sqrt(np.maximum(1 - ((y - 2.26) / 2.08) ** 2, .0)); w = np.cos(TAU * RIB * v); k = u ** 1.6; rr = rr * (1 - .30 * (1 - v) ** 2.5); x = -(1.40 * rr + .085 * k * w) * np.sin(np.minimum(th, np.pi)) ** .85 - .015; zf = .02 + 1.24 * rr + .13 * w * u ** 5; z = HZ + (zf - HZ) * (1 - np.cos(th)) / 2; return np.stack([x - .10 * w * u ** 7, y + .10 * np.sin(TAU * RIB * v) * u ** 5 + .50 * u ** 2 * ss(.55, 1, v), z], 1)


HP = V3(0, 0, HZ); ROT = rot((0, -OB, 0)); opened = lambda P: (np.asarray(P) - HP) @ ROT.T + HP                                     # noqa: E731
f.add('shellL', sheet(lambda u, v: opened(valve(u, v)), 6, 30, .075, zones=('shell', 'nacre')), 'shell', lambda V: (lambda k: dict(valveL=1 - k, flapL=k))(ss(-1.0, -1.75, V[:, 0])), line=1.2, contact=.3, dens=.62); f.mirror('shellL')
FUR = np.vstack([valve(np.ones(27), np.linspace(.0, 1, 27)), valve(np.linspace(.93, .45, 7), np.ones(7))]); f.add('furL', pipe(opened(FUR + (-.02, 0, -.02)), [.10 + .055 * abs(np.sin(i * 1.18)) for i in range(34)], 6, 32, flat=1.1), 'fur', lambda V: (lambda k: dict(valveL=1 - k, flapL=k))(ss(-1.0, -1.75, V[:, 0])), line=.9, contact=.3, wobble=.25, dens=.8); f.mirror('furL')
f.add('hinge', pipe([(0, .46, HZ - .02), (0, 1.4, HZ - .06), (0, 3.0, HZ - .06), (0, 4.06, HZ - .02)], [.07, .11, .11, .07], 6, 6), 'gown', 'valves', line=.8, contact=.3)

# ---- the gown: a mermaid's, tight at the knees, a ruffled train on the floor
S = Sculpt(res=.030, zone='gown', bone='chest')
S.add(ell((0, 1.18, -.12), (.52, .50, .43))).add(cone((0, 1.0, -.12), (0, .42, -.10), .42, .25), .12).add(ell((0, 1.62, -.06), (.47, .40, .42)), .14).add(ell((0, 2.02, .06), (.62, .34, .46)), .12).add(ell((0, 2.25, -.05), (.72, .23, .36)), .05, 'flesh').add(cone((0, 2.3, -.04), (0, 2.78, .02), .36, .34), .10, 'flesh')
S.groove(plane((0, 1, 0), 2.56), .022, .03)
f.sculpt('body', S, tris=900, weights=lambda V: (lambda y: (lambda a, b, c: dict(root=1 - a, hips=a * (1 - b), waist=a * b * (1 - c), chest=a * b * c))(ss(.35, .8, y), ss(1.15, 1.55, y), ss(1.65, 2.05, y)))(V[:, 1]), contact=.6, wobble=.10, dens=.9)


def train(u, v): a = TAU * u; w = np.cos(a * 7); r = .30 + .74 * v ** 1.7 + .13 * w * v ** 2; return np.stack([np.sin(a) * r, .78 - .72 * v ** .75 + .05 * w * v ** 3, np.cos(a) * r - .10], 1)
f.add('train', sheet(train, 35, 3, .035, close_u=True, zones=('gown', 'lining')), 'gown', lambda V: (lambda k, x: dict(hips=1 - k, root=k * (1 - np.abs(x)), trainL=k * np.maximum(-x, 0), trainR=k * np.maximum(x, 0)))(ss(.75, .45, V[:, 1]), np.clip(V[:, 0] / .9, -1, 1)), line=.9, contact=.5, wobble=lambda V: .5 * ss(.6, .1, V[:, 1]), dens=.8)
NECK = [onskin(S, (0, 2.42, -.02), (np.sin(a), -.24 * np.cos(a) - .02, np.cos(a)), 3.)[0] for a in np.arange(17) / 17 * TAU]; f.add('necklace', same([globe(p, .082, 6, 4) for p in NECK]), 'bead', 'chest', line=.6, contact=.5)

# ---- the head: all cheeks and mouth
S = Sculpt(res=.0215, zone='flesh', bone='head')
S.add(ell((0, 3.08, .10), (.55, .52, .48))).pair(ell((-.33, 2.84, .32), (.27, .25, .25)), .10, 'flesh', 'head').add(ell((0, 2.55, .30), (.35, .19, .31)), .08, 'flesh', 'jaw').add(ell((0, 2.44, .16), (.47, .15, .35)), .05, 'flesh', 'jaw').add(cone((0, 3.04, .56), (0, 2.985, .76), .06, .088), .04, 'nose', 'head')
S.add(tube([(-.33, 2.75, .54), (-.15, 2.855, .72), (0, 2.815, .76), (.15, 2.855, .72), (.33, 2.75, .54)], [.035, .085, .070, .085, .035], 14), .025, 'lips', 'head').add(tube([(-.33, 2.73, .54), (-.17, 2.575, .69), (0, 2.545, .73), (.17, 2.575, .69), (.33, 2.73, .54)], [.035, .085, .105, .085, .035], 14), .025, 'lips', 'jaw')
S.cut(ell((0, 2.705, .62), (.255, .095, .42)), .02, 'mouth', 'head')
f.sculpt('head', S, tris=1720, weights=Soft(.10), contact=.6, wobble=.08, dens=1.15)
f.add('teeth', teeth([(-.20, 2.80, .52), (-.10, 2.825, .655), (0, 2.825, .69), (.10, 2.825, .655), (.20, 2.80, .52)], 6, .095, (0, -1, .05), .055, jitter=.05, sharp=False, k=6, flat=.5, shrink=.3), 'tooth', 'head', line=.6, contact=.4); f.add('tongue', globe((0, 2.625, .46), (.17, .055, .20), 10, 6), 'tongue', 'jaw', line=.6, contact=.4); f.add('uvula', turned([(0, -.075), (.040, -.055), (.045, -.02), (.018, .02), (0, .06)], 7, at=(0, 2.76, .30)), 'tongue', 'head', line=.5, contact=.2)
f.eye('eyeL', (-.262, 3.16, .50), .232, 'head', deg=(0, -3, 0), iris='#2af0e0', pupil=.40, irisr=.62, lid='#7a3ae8', lidopen=31, lidtilt=5, low='#ff9ad8', lowopen=52, glow=.85, n=14, dens=1.1)
for n in ('eyeL', 'lidL', 'lowL'): f.get(n).contact = 0
f.coats_['eyeL'].ao = 0
f.add('glassL', turned([(.246, 0), (.262, .10), (.300, .115), (.300, .165), (.252, .165), (.226, -.10), (.238, -.10), (.246, 0)], 15, at=(-.268, 3.16, .80), axis=(0, 0, 1)), 'gold', 'glass', line=.9, contact=.4, dens=.9); f.mirror('glassL')
f.add('glassW', merge(horn((-.53, 3.27, .92), (-.88, 3.62, .84), .070, (-.05, -.05, 0), 6, 5, .5), horn((-.55, 3.17, .92), (-.90, 3.36, .84), .055, (-.04, -.05, 0), 6, 5, .5)), 'gold', 'glass', line=.8, contact=.4); f.mirror('glassW')
f.add('handle', merge(pipe([(.50, 3.02, .90), (.68, 2.80, .98), (.86, 2.50, 1.02)], [.030, .024, .034], 5, 6), ring((.90, 2.42, 1.02), .065, .022, 9, 4, (90, 0, 0)), pipe([(-.03, 3.24, .82), (.03, 3.24, .82)], .055, 8, 2, cap='flat')), 'gold', 'glass', line=.8, contact=.4)
f.add('browL', pipe([(-.50, 3.50, .50), (-.36, 3.66, .52), (-.18, 3.66, .56), (-.06, 3.54, .58)], [.012, .030, .038, .026], 6, 9), 'brow', 'browL', line=.4, contact=.3); f.mirror('browL')
f.add('earL', merge(globe((-.575, 2.90, .12), .05, 7, 5), globe((-.585, 2.74, .12), .105, 10, 7)), 'bead', 'earL', line=.7, contact=.3); f.mirror('earL')
f.add('mole', globe((.335, 2.72, .555), .026, 6, 4), 'brow', 'head', line=.2, contact=0)

# ---- the hair: an anemone, whipped like cream
S = Sculpt(res=.026, zone='hair', bone='hair0'); S.add(ell((0, 3.50, -.04), (.50, .22, .44)))
TW = np.linspace(0, 1, 44); SPI = np.stack([.02 + .06 * TW + (.36 * (1 - TW) ** .8) * np.sin(TAU * TW * 2.6 + 2.6), 3.54 + .84 * TW, -.04 + (.33 * (1 - TW) ** .8) * np.cos(TAU * TW * 2.6 + 2.6)], 1)
for i, j, b in ((0, 24, 'hair0'), (22, 44, 'hair1')): S.add(tube(SPI[i:j], np.interp(np.linspace(TW[i], TW[j - 1], 8), [0, 1], [.200, .060]), 22), .02, 'hair', b)
f.sculpt('hair', S, tris=760, weights=Soft(.12), wobble=.15, contact=.6, line=.9)
TEN = same([horn((np.sin(a) * .43, 3.52 + .05 * np.cos(a * 3), -.05 + np.cos(a) * .37), (np.sin(a) * (.74 + .05 * (k % 2)), 3.80 + .10 * (k % 2) - .05 * np.cos(a), -.08 + np.cos(a) * .60), .070, (np.sin(a) * .10, -.09, np.cos(a) * .08), 6, 5) for k, a in enumerate(np.arange(11) / 11 * TAU + .28)]); f.add('tentacles', TEN, 'tent', 'hair0', line=.8, wobble=.35, contact=.4)

# ---- arms, coral gloves
SM = SL * .52 + EL * .48; f.add('armL', pipe([SL + (.12, .0, 0), SL, SM + (-.03, .03, 0), EL], [.19, .205, .180, .14], 9, 7, cap='flat'), 'flesh', Chain(['armL', 'foreL'], tuple(HL), .7), line=.9, contact=.5, wobble=.1); f.mirror('armL')
f.add('gloveL', pipe([SM + (.04, .04, -.02), SM + (-.02, .0, .01), EL, (EL + HL) / 2, HL + (0, 0, .02)], [.165, .195, .165, .130, .085], 9, 12, cap='flat'), 'coral', Chain(['armL', 'foreL', 'handL'], tuple(HL + (0, 0, .2)), .7), line=.9, contact=.2); f.mirror('gloveL')
D_ = (EL - SL) / np.linalg.norm(EL - SL); A1 = np.cross(D_, (0, 0, 1)); A1 /= np.linalg.norm(A1); A2 = np.cross(D_, A1); CO = []
for k, a in enumerate(np.arange(7) / 7 * TAU): o = A1 * np.cos(a) + A2 * np.sin(a); b = SM + o * .15; t_ = b + o * (.24 + .05 * (k % 2)) - D_ * .16; CO.append(merge(horn(b, t_, .055, -D_ * -.03, 5, 4), horn(b + (t_ - b) * .45, b + (t_ - b) * .62 + np.cross(o, D_) * .13 - D_ * .05, .034, (0, 0, 0), 4, 3)))
f.add('cuffL', same(CO), 'cuff', 'armL', line=.6, contact=0); f.mirror('cuffL')
G = Sculpt(res=.0165, zone='coral', bone='handL'); G.add(box(HL + (.0, .0, .09), (.050, .105, .100), .045, (0, 6, 0))).add(tube([HL + (.01, .05, .05), HL + (.07, .17, .08), HL + (.15, .25, .15)], [.055, .048, .030], 7), .02)
for y, L_ in ((.095, .92), (.030, 1.04), (-.036, 1.0), (-.098, .84)): G.add(tube([HL + (.0, y, .15), HL + (.015, y * 1.12, .15 + .17 * L_), HL + (.085, y * 1.18, .15 + .31 * L_), HL + (.175, y * 1.2, .15 + .40 * L_)], [.046, .044, .038, .024], 8), .012, 'coral', 'fingL')
f.sculpt('handL', G, tris=430, weights=Soft(.05), contact=0, line=.8); f.mirror('handL')

# ---- the pearl, cold and hot, the bowling pearl, the tears (bubbles: under water one weeps upward)
f.add('pearl', globe(PB, PR, 22, 12, (90, 0, 0)), 'pearl', 'pearl', line=1., contact=0, dens=1.1); f.add('pearlhot', globe(PB, PR * 1.03, 18, 10, (90, 0, 0)), 'hotp', 'pearlhot', line=1., contact=0, dens=.7); f.add('ball', globe(BB, .30, 14, 9), 'ball', 'ball', line=.8, contact=0, dens=.7)
f.add('tearL', globe((-.20, 3.05, .10), .085, 9, 6), 'tear', 'tearL', line=.5, contact=0, dens=.6); f.mirror('tearL'); ghost(f, 'pearl', 'pearlhot', 'ball', 'tearL', 'tearR', 'glassL', 'glassR', 'glassW', 'glassW_r', 'handle', 'handL', 'handR')

N0 = dict(grime=0, scuff=0)
f.coat('shell', '#3a2aa0', shade='#170c58', hi='#8a7cf8', shine=.18, scuff=.25, grime=.2, glow=.05, dots=.8); f.coat('nacre', '#8ff0e8', shade='#7a5ae0', hi='#ffffff', shine=.30, glow=.30, ao=.55, dots=.9, solid=.5, **N0); f.coat('fur', '#fffaf4', shade='#a890e8', hi='#ffffff', glow=.45, light=0, dots=.7, solid=.3, ao=.4, crease=.5, **N0)
f.coat('gown', '#6a1ed0', shade='#2a0a78', hi='#c08aff', shine=.35, glow=.12, dots=.8, **N0); f.coat('lining', '#ff5ab8', shade='#a01a90', hi='#ffc0e8', glow=.3, **N0); f.coat('flesh', '#ffc4e4', shade='#b060d8', hi='#fff4fa', shine=.30, glow=.18, dots=.8, solid=.4, **N0); f.coat('nose', '#ff9ad0', shade='#c050b8', hi='#ffe8f4', shine=.4, glow=.2, **N0)
f.coat('lips', '#e8106a', shade='#80084a', hi='#ff9ac0', shine=.6, glow=.25, **N0); f.coat('mouth', '#6a0a48', shade='#38062c', light=0, ao=.3, crease=0, glow=.15, **N0); f.coat('tooth', '#fffbea', shade='#c8b0e0', shine=.7, glow=.6, ao=.15, **N0); f.coat('tongue', '#ff6aa0', shade='#b81a68', shine=.5, glow=.25, ao=.2, **N0)
f.coat('gold', '#ffe4b0', shade='#c8683a', hi='#ffffff', shine=.7, glow=.30, **N0); f.coat('brow', '#3a1070', shade='#1c0840', light=0, glow=.1, **N0); f.coat('bead', '#fff6fa', shade='#b090f0', hi='#ffffff', shine=.8, glow=.45, ao=.3, **N0); f.coat('hair', '#12c4bc', shade='#0a5a98', hi='#b8fff4', shine=.25, glow=.22, **N0); f.coat('tent', '#3af0d8', shade='#0a80b0', hi='#eafff8', shine=.4, glow=.5, **N0)
f.coat('cuff', '#ff9a5a', shade='#e8386a', hi='#fff0c8', glow=.3, ao=.2, crease=0, dots=.6, solid=.2, **N0); f.coat('coral', '#ff7f56', shade='#b82a6a', hi='#ffe0b8', shine=.12, glow=.16, dots=.8, **N0); f.coat('pearl', '#f4ecff', shade='#a88af0', hi='#ffffff', shine=.9, glow=.80, ao=0, dots=.3, solid=.1, light=.5, crease=0, **N0); hot(f, 'hotp', glow=1., ao=0, crease=0); f.coat('ball', '#fff2fa', shade='#c08af0', hi='#ffffff', shine=.8, glow=.6, ao=0, **N0); f.coat('tear', '#b8f4ff', shade='#58b0ff', hi='#ffffff', shine=.9, glow=.7, ao=0, **N0)
for z in ('lidL', 'lidR', 'lowL', 'lowR'):
    if z in f.coats_: f.coats_[z].glow = .3; f.coats_[z].ao = .15


def tiles(P, c, rows=13):
    """Mirror tiles round the upright axis: (distance to the nearest joint in m, a random number per tile)."""
    q = P - c; r = np.linalg.norm(q, axis=1); la = np.arccos(np.clip(q[:, 1] / r, -1, 1)) / np.pi * rows; i = np.floor(la).astype(int); n = np.maximum(3, np.round(2 * rows * np.sin((i + .5) / rows * np.pi))); lo = (np.arctan2(q[:, 0], q[:, 2]) / TAU + .5) * n; j = np.floor(lo).astype(int); size = np.pi * PR / rows
    return np.minimum(np.abs(la - np.round(la)) * size, np.abs(lo - np.round(lo)) * size), np.modf(np.abs(np.sin(i * 127.1 + j * 311.7) * 43758.5))[0]


@f.under
def pattern(t):
    P = t.P; m = t.at('pearl'); d, h = tiles(P, PB)
    for lo, hi, c in ((.0, .2, '#ffd0f0'), (.2, .36, '#c8e4ff'), (.36, .5, '#d8c4ff'), (.5, .62, '#b8fff0'), (.86, 1.01, '#ffffff')): t.fill(m * (h >= lo) * (h < hi), c)
    t.fill(m * t.edge(d - .0085), '#8a6ae0'); m = t.at('hotp'); [t.fill(m * (h >= lo) * (h < hi), c) for lo, hi, c in ((0, .25, '#ff5a2a'), (.25, .45, '#ff9a3a'), (.45, .55, '#ffe08a'))]; t.fill(m * t.edge(d - .0085), '#a00020')
    b = t.at('ball'); q = P - BB; t.fill(b * t.bands(q[:, 1] + .06 * np.sin(np.arctan2(q[:, 0], q[:, 2]) * 3), .20, .34), '#ff9ae0')
    # the valves: growth lines outside, a rainbow inside
    iv = ((P * np.where(P[:, :1] > 0, (-1, 1, 1), (1, 1, 1))) - HP) @ ROT + HP; dist = np.hypot(iv[:, 0], iv[:, 2] - HZ); y = iv[:, 1]; s_ = t.at('shell'); w = dist + .10 * np.cos(TAU * RIB * (y - .40) / 3.72) * ss(.4, 1.6, dist) + .25 * np.abs(y - 2.2) ** 1.5
    t.fill(s_ * t.bands(w, .46, .30, .02), '#5a44d8'); t.fill(s_ * t.line(np.mod(w, .46) - .02, .014), '#22d0d8'); t.fill(s_ * t.edge(.045 - np.abs(np.mod((y - .40) / 3.72 * RIB + .5, 1) - .5) * .5) * 0, '#120840')
    n = t.at('nacre'); g = ss(1.9, .4, dist); t.fill(n * g, '#ffa8ec'); t.fill(n * ss(1.35, .2, dist) * .8, '#a88aff'); t.fill(n * t.line(np.mod(w * 1.2, .52) - .26, .020), '#ffffff'); t.fill(n * (np.abs(np.mod((y - .40) / 3.72 * RIB + .5, 1) - .5) < .045) * ss(.5, 1., dist), '#5ac0e8')
    # ermine: little black tails
    k = t.at('fur'); u = y * 5.2; v_ = np.arctan2(iv[:, 0] + 0 * u, iv[:, 2] - 1.0) * .0; r_ = np.random.default_rng(4); FP = opened(FUR)
    for i in range(2, 33, 2): a = r_.uniform(0, TAU, 3); [t.fill(k * t.edge((np.linalg.norm((P * np.where(P[:, :1] > 0, (-1, 1, 1), (1, 1, 1)) - (FP[i] + .13 * V3(np.cos(b_), .1, np.sin(b_)))) * (1, .55, 1), axis=1) - .046)), '#24104a') for b_ in a[:2]]
    # gown: sequins and a slit of light, gloves: polyps
    o = t.at('gown'); a = np.arctan2(P[:, 0], P[:, 2] + .1); t.fill(o * t.bands(P[:, 1] + .10 * np.cos(a * 3), .36, .16), '#9a3aff'); t.fill(o * t.edge(np.abs(P[:, 1] - 2.13 - .10 * np.abs(P[:, 0])) - .03) * (P[:, 1] > 1.9), '#ff7ad8')
    e = t.at('lips'); t.fill(e * t.edge(np.abs(P[:, 0] - .12) - .025) * (P[:, 1] < 2.6) * (P[:, 2] > .7), '#ffd0e4'); c = t.at('flesh'); t.fill(c * ss(.17, .05, np.linalg.norm((np.abs(P[:, 0]) - .38, P[:, 1] - 2.88, P[:, 2] - .55), axis=0)) * .8, '#ff7ac0')
    h_ = t.at('hair'); t.fill(h_ * t.bands(np.arctan2(P[:, 0] - .04, P[:, 2] + .04) * .16 + P[:, 1] * .62, .115, .20), '#7affea'); T_ = t.at('tent'); t.fill(T_ * t.edge(.17 - np.hypot(P[:, 0], P[:, 2] + .05) * .28 + .0), '#ff7ad8')


@f.over
def ink(t):
    t.spots(70, (.012, .024), '#ffe8c0', 'coral'); t.spots(60, (.012, .02), '#8affea', 'gown')
    [t.stroke([(s * .10, 2.50, .52), (s * .30, 2.46, .44), (s * .42, 2.52, .26)], .010, '#b060d8', on='flesh') for s in (-1, 1)]


# ================================================================================================ moves
def arm(p, q, target, turn=(0, 0, 0), curl=0., pole=None, stretch=1.):
    """Hand to a place, hand turned (degrees, for the left; mirrored for the right). Past her reach the arm becomes rubber."""
    s = -1 if q == 'L' else 1; tg = np.asarray(target, float); pole = pole or (s * 1., -.7, -.35); p.ik('arm' + q, 'fore' + q, 'hand' + q, tg, pole); r = tg - p.where('hand' + q)
    if np.linalg.norm(r) > .01:
        for b, par in (('fore' + q, 'arm' + q), ('hand' + q, 'fore' + q)): A = p.world()[0][p.sk.i(par)]; p.move(b, *(np.linalg.inv(A) @ (r * .5)))
    x, y, z = turn; p.face('hand' + q, None, x, y * -s, z * -s); p.rot('fing' + q, 0, -curl * s, 0); return p


def valves(p, o=72., flap=0., lift=0.):
    for q, s in (('L', -1), ('R', 1)): p.rot('valve' + q, 0, -s * (OB - o), -s * lift); p.rot('flap' + q, 0, -s * flap)
    return p


def hold(p, P, spin=0., hot_=0., both=True, wob=0.):
    """The pearl at P between both hands (or on nothing: both=False)."""
    P = np.asarray(P, float); p.move('pearl', *(P - PB)); p.turn('pearl', rot((0, spin, 0))); p.size('pearlhot', max(hot_, .004))
    if both: arm(p, 'L', P + (-.70, -.10 + wob, -.24), (0, 8, 0), -6); arm(p, 'R', P + (.70, -.10 - wob, -.24), (0, 8, 0), -6)
    return p


def tray(p, q, P, spin=0.):
    """The pearl on one open palm like a waiter's tray."""
    s = -1 if q == 'L' else 1; P = np.asarray(P, float); p.move('pearl', *(P - PB)); p.turn('pearl', rot((0, spin, 0))); p.size('pearlhot', .004); return arm(p, q, P + (0, -.68, -.24), (0, 0, 90), -14)


def off(p, tears=0., ball=0.): [p.size(b, .004) for b in (() if ball else ('ball',)) + (() if tears else ('tearL', 'tearR'))]; return p
def mouth(p, a): p.rot('jaw', a); p.move('jaw', y=-.0012 * max(a, 0)); return p                                                    # noqa: E302   a: -11 shut, 0 a soft O, 30 the high note
def lids(p, a, b=0.): [(p.rot('lid' + q, a), p.rot('low' + q, -b)) for q in 'LR']; return p                                       # noqa: E302
def brows(p, y, z=0.): [(p.move('brow' + q, y=y), p.rot('brow' + q, 0, 0, z * s)) for q, s in (('L', 1), ('R', -1))]; return p    # noqa: E302
def eyes(p, x, y): [p.rot('eye' + q, -y, x) for q in 'LR']; return p                                                              # noqa: E302
def trainw(p, u, k=1.): [(p.rot('train' + q, 5 * k * wave(u, 1, ph), 6 * k * wave(u, 1, ph + .25), 0), p.move('train' + q, y=.02 * k * (1 + wave(u, 1, ph)))) for q, ph in (('L', 0.), ('R', .4))]; return p      # noqa: E302


FO = [(['hair0', 'hair1'], 1.8, .28, .8), (['earL'], 2.4, .2, 1.), (['earR'], 2.5, .2, 1.)]


def rest(p, u=0., k=1., ball=0.):
    off(p, 0, ball); trainw(p, u, k); p.move('hips', y=.02 * k * wave(u, 1)); p.rot('hips', 0, 0, 2.5 * k * wave(u, 1, .1)); p.rot('waist', 0, 0, -3.0 * k * wave(u, 1, .16)); p.rot('chest', -2, 0, 2.0 * k * wave(u, 1, .22)); p.rot('head', 2, 0, 3.0 * k * wave(u, 1, .02)); p.size('chest', 1 + .012 * k * wave(u, 1), 1 + .012 * k * wave(u, 1), 1 + .02 * k * wave(u, 1)); return p


def idle(p, t, u): rest(p, u); valves(p, 72 + 4 * wave(u, 1, .1), 4 * wave(u, 1, .3), 1.5 * wave(u, 1)); hold(p, PB + (0, .05 * wave(u, 1), 0), 360 * u / 2 * 2, 0, True, .03 * wave(u, 1, .2)); mouth(p, -9 + 4 * wave(u, 1)); blink(p, u, .55, .61, 70); eyes(p, 14 * wave(u, 1, .1), 0); p.rot('glass', 1.5 * wave(u, 2))
f.clip('idle', 3.6, loop=True, fn=idle, follow=FO)


def shutpose(p, u, o=10.):                                                                                                       # inside the coat: hugs the pearl, holds the collar shut from inside, only the glasses look out
    rest(p, u, .4); valves(p, o + 1.6 * wave(u, 1), 2 * wave(u, 1, .2)); hold(p, (0, 1.62, .34), 0, 0, False); p.size('hair0', .86, .92, .86); p.size('glass', .84); arm(p, 'L', (-.30, 2.02, 1.02), (0, 30, 0), 30); arm(p, 'R', (.30, 2.02, 1.02), (0, 30, 0), 30); mouth(p, -10); return p


f.clip('closed', 2.4, loop=True, fn=lambda p, t, u: (shutpose(p, u), eyes(p, 30 * np.sign(wave(u, 1)) * abs(wave(u, 1)) ** .3, -6), lids(p, 14, 10), blink(p, u, .46, .53, 60)), follow=FO)


def blendto(p, fa, fb, k):
    """Mix of two whole poses: fa and fb pose the figure, k 0..1. Rotations are mixed through their matrices."""
    from foekit_anim import _ortho
    if k <= 0: return fa(p)
    if k >= 1: return fb(p)
    sk = p.sk; Q = [type(p)(sk) for _ in range(2)]; fa(Q[0]); fb(Q[1]); (A0, T0), (A1_, T1) = Q[0].world(), Q[1].world(); from scipy.spatial.transform import Rotation as Ro
    for i in range(len(sk.names)):
        pa = sk.parent[i]; I = np.eye(3); La, Lb = (np.linalg.inv(A[pa]) @ A[i] if pa >= 0 else A[i] for A in (A0, A1_)); sa, sb = (np.linalg.norm(L, axis=0) for L in (La, Lb)); Ra, Rb = Ro.from_matrix(La / sa), Ro.from_matrix(Lb / sb); Rm = Ra * Ro.from_rotvec((Ra.inv() * Rb).as_rotvec() * k); p.D[i] = Rm.as_matrix(); p.c[i, 6:] = sa ** (1 - k) * sb ** k
        o = [(np.linalg.inv(A[pa]) @ (T[i] - T[pa]) if pa >= 0 else T[i]) - (sk.head[i] - (sk.head[pa] if pa >= 0 else 0)) for A, T in ((A0, T0), (A1_, T1))]; p.c[i, 3:6] = o[0] * (1 - k) + o[1] * k
    p._w = None; return p


def ta(p, k=1.):                                                                                                                  # ta-da: coat thrown open, the pearl high
    rest(p, 0, 0); valves(p, 92, 10); hold(p, PB + (0, .55, .10)); p.rot('chest', -10); p.rot('head', -8); mouth(p, 14); lids(p, -10); brows(p, .05); return p


REST0 = lambda p: idle(p, 0., 0.)                                                                                                 # noqa: E731
f.clip('open', .9, fn=lambda p, t, u: blendto(p, lambda q: shutpose(q, 0.), ta, key(t, (0, 0), (.10, -.0), (.34, 1, 'back'))) if t < .5 else blendto(p, ta, REST0, ramp(t, .5, .9)), follow=FO)


def singp(p, a, trem=0.):
    """a -1: she breathes in, coat half shut; +1: the high note, everything open."""
    i, n = max(-a, 0), max(a, 0); off(p); valves(p, 72 - 38 * i + 26 * n + 2.5 * trem, -8 * i + 14 * n + 3 * trem); tray(p, 'L', (-.86 - .10 * n, 1.80 + .25 * n - .1 * i, .92), 0); arm(p, 'R', V3(.42, 2.10, .74) + i * V3(-.10, .06, -.05) + n * V3(.95, 1.05, .20), (0, 40 - 60 * n, 40 * n), 8 - 14 * n); p.rot('waist', 6 * i - 8 * n); p.rot('chest', 8 * i - 12 * n + .6 * trem); g = 1 + .10 * i + .02 * n; p.size('chest', g, g, g); p.size('head', 1 / g); p.rot('head', 10 * i - 16 * n + 1.2 * trem)
    mouth(p, -9 * i + 32 * n + 3 * trem * n); lids(p, 40 * i + 34 * n, 14 * n); brows(p, .10 * n - .02 * i, -10 * n); p.move('hips', y=-.06 * i + .05 * n); trainw(p, 0, 0); return p


f.clip('sing', 2.0, fn=lambda p, t, u: singp(p, key(t, (0, -.12), (.55, -1, 'out'), (.68, -1), (.80, 1, 'back'), (1.55, .92), (2.0, -.12)), wave(t, 9) * bump(t, .78, 1.7) ** .5), events=dict(shock=.80), follow=FO)


def beams(p, t, u):                                                                                                               # the pearl turns on a fingertip high above, she lets herself be admired
    rest(p, u, 1.3); valves(p, 84 + 5 * wave(u, 1), 6 * wave(u, 1, .2)); tray(p, 'R', (1.36 + .05 * wave(u, 1), 3.50 + .05 * wave(u, 2), .78), 360 * u); arm(p, 'L', (-1.45 + .10 * wave(u, 1, .2), 2.10 + .16 * wave(u, 1), .55), (0, -30, 30), -14); p.rot('chest', -6, 8, 6 + 2 * wave(u, 1)); p.rot('head', -8, 16, -6 + 4 * wave(u, 1, .2)); lids(p, 26, 6); eyes(p, 22, 16); mouth(p, 2 + 9 * wave(u, 2)); brows(p, .05)


f.clip('beams', 4.0, loop=True, fn=beams, follow=FO)


def hotp(p, t, u):                                                                                                                # hot potato: she cannot hold it and cannot let go
    rest(p, u, .6); w = wave(u, 2); valves(p, 88 + 3 * wave(u, 4), 8 * wave(u, 2)); hold(p, PB + (.05 * wave(u, 1), .10 + .06 * abs(w), .30), 60 * wave(u, 1), 1., True, .10 * w); [p.rot('fing' + q, 0, s * (16 + 14 * wave(u, 2, ph)), 0) for q, s, ph in (('L', 1), ('R', -1)) for ph in ((0.,) if q == 'L' else (.5,))] if False else None
    p.rot('chest', -8, 0, 3 * w); p.rot('head', -14, 6 * wave(u, 1), 5 * w); mouth(p, 16 + 6 * w); lids(p, -14, -8); eyes(p, 0, -22); brows(p, .09, -14)


f.clip('hot', 1.2, loop=True, fn=hotp, follow=FO)


def throw(p, t, u):                                                                                                               # skittles: back, down, out
    a = key(t, (0, 0), (.30, 1, 'out'), (.36, 1), (.55, -1, 'in'), (.70, -1.12, 'out'), (1.1, 0)); k, d = max(a, 0), max(-a, 0); rest(p, 0, 0, 1); valves(p, 72 + 14 * k + 8 * d, 8 * k - 6 * d); tray(p, 'L', (-.92 - .06 * k, 1.90 + .15 * k, .78), 0)
    H = lerp(lerp(V3(.86, 1.62, .66), V3(1.30, 1.50, -.72), k), V3(.62, 1.70, 1.25), d); H = H + (0, -.62 * bump(a, -1., 1.) * (t > .36) * (t < .7), 0); arm(p, 'R', H, (0, 0, 80 * max(k, 1 - d) - 40 * d), 20 * (1 - d), (1., -.2, -.8)); on = ramp(t, .02, .16) if t < .55 else 0.; p.size('ball', max(on, .004)); q = p.where('handR') + (0, .26, .20); p.move('ball', *(q - BB)); p.turn('ball', rot((-300 * u, 0, 0)))
    p.rot('hips', 6 * d, 10 * k - 8 * d); p.rot('waist', -4 * k + 14 * d, 16 * k - 14 * d); p.rot('chest', -6 * k + 12 * d, 14 * k - 12 * d, -6 * k); p.rot('head', 4 * k - 18 * d, -26 * k + 18 * d); mouth(p, -8 + 18 * d); lids(p, 22 * k - 8 * d, 14 * k); p.move('hips', y=-.12 * d, z=.10 * d); brows(p, 0, 16 * k)


f.clip('throw', 1.1, fn=throw, events=dict(fire=.55), follow=FO)


def pulled(p, t, u):                                                                                                              # a tug of war she is losing: heels in, arms of rubber
    off(p); trainw(p, u, 1.5); w = wave(u, 2); g = wave(u, 1); valves(p, 58 + 8 * w, 12 * wave(u, 2, .2)); p.rot('hips', 10 + 2 * w, 0, 3 * g); p.rot('waist', 8 + 3 * w, 0, -4 * g); p.rot('chest', 6, 6 * g, 4 * g); p.move('hips', z=.10); hold(p, V3(.04 * g, 2.0 + .03 * w, 2.02 + .07 * w), 30 * g, 1., True, .05 * g); p.rot('head', -30 - 4 * w, 10 * g, 8 * wave(u, 1, .2)); mouth(p, 20 + 8 * w); lids(p, -14, -10); eyes(p, 0, -20); brows(p, .10, -18); p.rot('glass', 6 * w, 0, 5 * g)


f.clip('pulled', 1.0, loop=True, fn=pulled, follow=FO)


def lostp(p, u):                                                                                                                 # empty hands before the face, bubbles for tears
    s = abs(wave(u, 1)); off(p, 1); trainw(p, u, .6); hold(p, PB, 0, 0, False); p.size('pearl', .004); valves(p, 40 + 5 * s, -10 + 6 * s, -4); p.move('hips', y=-.16 + .05 * s); p.rot('waist', 10); p.rot('chest', 14 - 7 * s); p.rot('head', 16 - 12 * s, 7 * wave(u, 1), 6 * wave(u, 1, .1)); arm(p, 'L', p.where('head', (-.62, 2.88, .74)) + (0, .03 * s, 0), (-58, 20, 0), 10); arm(p, 'R', p.where('head', (.62, 2.88, .74)) + (0, .03 * s, 0), (-58, 20, 0), 10); mouth(p, 14 + 14 * s); lids(p, 34 + 10 * s, 22); brows(p, .05, -24); p.move('glass', y=-.05, z=.03); p.rot('glass', 8, 0, 4)
    for q, sd, ph in (('L', -1, 0.), ('R', 1, .5)): v = (u * 2 + ph) % 1; k = np.sin(np.pi * v) ** .6; p.size('tear' + q, max(.004, 1.2 * k)); p.move('tear' + q, sd * (.34 + .22 * v), .07 + 1.0 * v, .90)
    return p


f.clip('lost', 2.0, loop=True, fn=lambda p, t, u: lostp(p, u), follow=FO)


def move(p, t, u): rest(p, u, 1.6); w = wave(u, 1); p.move('root', y=.03 * abs(wave(u, 1, .25))); p.rot('hips', 3, 8 * w, 5 * wave(u, 1, .25)); p.rot('waist', 0, -8 * w, -5 * wave(u, 1, .2)); valves(p, 62 + 6 * wave(u, 2), 9 * wave(u, 2, .2)); hold(p, PB + (.05 * w, .03 * wave(u, 2), 0), 180 * wave(u, 1) * .2); mouth(p, -8); eyes(p, 0, 0); lids(p, 10)      # noqa: E302
f.clip('move', 1.6, loop=True, fn=move, follow=FO)


def spawn(p, t, u):                                                                                                               # comes down like a chandelier, shut and turning; lands; ta-da
    if t < .72: shutpose(p, 0., 4.)
    elif t < 1.1: blendto(p, lambda q: shutpose(q, 0., 4.), ta, key(t, (.72, 0), (.98, 1, 'back')))
    else: blendto(p, ta, REST0, ramp(t, 1.1, 1.5))
    y = key(t, (0, 3.4), (.50, 0, 'in'), (.60, .0)); a = key(t, (0, -540), (.60, 0, 'out')); p.turn('root', rot((0, a, 0))); p.move('root', y=y)


f.clip('spawn', 1.5, fn=spawn, events=dict(land=.50), follow=FO, floor=None)
f.clip('hurt', .25, fn=lambda p, t, u: (REST0(p), p.rot('chest', -10 * hit(u), 8 * hit(u)), p.rot('head', -10 * hit(u), 0, 10 * hit(u)), valves(p, 72 - 20 * hit(u), -8 * hit(u)), lids(p, 50 * hit(u), 26 * hit(u)), mouth(p, -9 + 24 * hit(u))), follow=FO)
f.clip('stun', 1.8, loop=True, fn=lambda p, t, u: (rest(p, u, 2.2), valves(p, 58 + 10 * wave(u, 1), 14 * wave(u, 1, .2)), hold(p, PB + (.10 * wave(u, 1), -.12, -.02), 40 * wave(u, 1)), p.rot('head', 8 * wave(u, 1, .25), 0, 16 * wave(u, 1)), spin_eyes(p, u, 24, 2), lids(p, 12, 6), mouth(p, 4 + 6 * wave(u, 1))), follow=FO)


def taunt(p, t, u):                                                                                                               # ho ho ho, behind the hand
    k = key(t, (0, 0), (.26, 1, 'back'), (1.2, 1), (1.5, 0)); h = abs(np.sin(np.pi * 4 * (t - .3))) * bump(t, .28, 1.2) ** .4; rest(p, 0, 0); valves(p, 72 + 10 * k + 3 * h, 5 * h); P = lerp(PB, V3(-.86, 1.80, .90), k); p.move('pearl', *(P - PB)); p.size('pearlhot', .004); arm(p, 'L', lerp(PB + (-.70, -.10, -.24), P + (0, -.68, -.24), k), (0, 8, 90 * k), -10); arm(p, 'R', lerp(PB + (.70, -.10, -.24), V3(.44, 2.66 + .04 * h, 1.02), k), (-40 * k, 50 * k, 0), 14 * k)
    p.rot('chest', -10 * k + 3 * h, -10 * k); p.rot('head', -12 * k - 4 * h, 8 * k, -8 * k); lids(p, 40 * k, 16 * k); mouth(p, -9 + (12 + 9 * h) * k); brows(p, .06 * k); p.move('chest', y=.03 * h)


f.clip('taunt', 1.5, fn=taunt, follow=FO)


def die(p, t, u):                                                                                                                 # the swoon, then the coat falls shut and she goes over backward: an oyster again
    def swoon(q, s_=1.):
        rest(q, 0, 0); valves(q, 84 - 10 * s_, 6); tray(q, 'L', (-.95, 1.62, .80), 0); arm(q, 'R', (.42, 3.02, 1.06), (-30, 60, 60), 0); q.rot('chest', -16, 10, 8); q.rot('head', -22, 0, 16); lids(q, 46, 20); mouth(q, 22); brows(q, .08, -22); q.rot('waist', -8, 0, 6); return q
    if t < 1.0: blendto(p, REST0, swoon, key(t, (0, 0), (.35, 1, 'back')))
    else: blendto(p, swoon, lambda q: shutpose(q, 0., 0.), key(t, (1.0, 0), (1.45, 1, 'in')))
    a = key(t, (1.35, 0), (2.05, -88, 'in'), (2.2, -83, 'out'), (2.35, -88, 'in')) - 5 * bump(t, .3, 1.2); c = V3(0, .35, -.95); M = rot((a, 0, 0)); p.turn('root', M); p.move('root', *(c - M @ c)); p.move('root', y=-.35 * ramp(t, 1.5, 2.05))


f.clip('die', 2.6, fn=die, events=dict(land=2.05), follow=FO)
f.hit('pearl', 'sphere', .66, (0, 0, 0), 'weak'); f.hit('head', 'box', (1.15, 1.20, 1.25), (0, .44, .36)); f.hit('hair0', 'capsule', (.48, 1.1), (0, .28, 0)); f.hit('chest', 'box', (1.40, .74, .86), (0, .26, .10)); f.hit('hips', 'capsule', (.54, 1.5), (0, .30, .02)); f.hit('root', 'box', (1.9, .5, 1.9), (0, .25, -.1))
for q, s in (('L', -1), ('R', 1)): f.hit('valve' + q, 'box', (1.62, 4.1, 1.7), (s * 1.43, .16, -.22), 'armor'); f.hit('arm' + q, 'capsule', (.24, .85), (s * .20, -.26, .11)); f.hit('fore' + q, 'sphere', .22, (s * -.16, .06, .34)); f.hit('hand' + q, 'sphere', .20, (s * -.05, .05, .25))
f.point('pearl', 'pearl', (0, 0, 0)); f.point('mouth', 'head', (0, 2.70, .78), model=True); f.point('hand1', 'handL', HL + (.05, 0, .15), model=True); f.point('hand2', 'handR', (HL + (.05, 0, .15)) * (-1, 1, 1), model=True)

if __name__ == '__main__': f.main()

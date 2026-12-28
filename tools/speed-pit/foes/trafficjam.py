"""TRAFFIC JAM: a jar of strawberry jam on a car frame with thirty cars stuck in it. The headlights are his eyes, bumpers his lips, cream cars his teeth, a bulb horn his nose; he honks in chords.
Real traffic knocks him over onto his nose; then the lid with the two yellow grips looks at you: unscrew it (counterclockwise) and hit the pink heart in the jam."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))                                                    # noqa: E401,E702
from _f9 import *                                                                                                                 # noqa: F401,F403

f = Foe('trafficjam', 'TRAFFIC JAM', 'Preserved since rush hour.', floor=FLOOR, size=7., radius=2.8, height=7., tex=2048, pen=.026, accent='#ff2f45', stats=dict(hp=3200, speed=1.6), stride=6., aim='jar', aimLimit=(24, 10), outline=2.4, pitch=7); manyhits()
RW = .955; WH = dict(wheelFL=V3(-2.36, RW, 1.75), wheelFR=V3(2.36, RW, 1.75), wheelBL=V3(-2.36, RW, -1.75), wheelBR=V3(2.36, RW, -1.75)); A = V3(0, 1.1, 0)
f.bone('root', None, (0, 0, 0)); f.bone('car', 'root', tuple(A)); f.bone('jar', 'car', (0, 1.45, 0)); f.bone('jaw', 'jar', (0, 2.0, 1.2)); f.bone('tongue', 'jaw', (0, 1.93, 1.0)); f.bone('tongue1', 'tongue', (0, 1.98, 1.60)); f.bone('nose', 'jar', (0, 3.92, 2.1)); f.bone('lid', 'jar', (0, 6.10, 0)); f.bone('heart', 'jar', (0, 5.45, 0))
for n, c in WH.items(): f.bone(n, 'car', tuple(c))
for s, q in ((-1, 'L'), (1, 'R')): f.bone('horn' + q, 'jar', (s * 1.95, 4.55, .05)); f.bone('cheek' + q, 'jar', (s * 1.75, 2.55, 1.15)); f.bone('brow' + q, 'jar', (s * .22, 5.06, 1.98))
CARS = dict(c1=((-1.42, 5.18, -.98), (-34, -128, 8), 'blue', 1.), c2=((1.50, 5.12, -.90), (-30, 122, -10), 'orange', 1.), c3=((-2.12, 3.72, -.55), (-14, -100, 24), 'mint', .92), c4=((2.10, 2.55, -.45), (10, 96, -16), 'violet', .92),
            c5=((2.02, 4.10, .62), (-28, 66, 30), 'cream', .80), c6=((-.95, 2.45, -1.98), (12, -160, -20), 'orange', .92), c7=((.85, 4.35, -1.95), (-26, 170, 16), 'blue', .85), c8=((-2.02, 2.05, .10), (16, -82, -28), 'orange', .74))
for n, (c, *_) in CARS.items(): f.bone(n, 'jar', c)


# ================================================================================================ the frame
S = Sculpt(res=.05, zone='frame', bone='car'); S.add(box((0, 1.14, 0), (1.78, .26, 2.62), .22)).add(box((0, 1.05, 2.55), (1.95, .30, .34), .20), .12).add(box((0, 1.05, -2.55), (1.95, .30, .34), .20), .12); S.add(lathe((0, 0, 0), [(0, 1.2), (2.02, 1.2), (2.02, 1.50), (1.9, 1.62), (0, 1.62)], .05), .08, 'chrome'); f.sculpt('frame', S, tris=540, weights='car', contact=.6)
f.add('fenderL', pipe([(-2.34, RW + np.sin(a) * 1.20, 1.75 + np.cos(a) * 1.20) for a in np.radians(np.linspace(-12, 196, 10))], .45, 8, 10, flat=.24, up=(1, 0, 0), cap='round'), 'frame', 'car', line=1., contact=.6); f.mirror('fenderL')
f._copy(f.get('fenderL'), 'fenderBL', lambda m: m.at(pos=(0, 0, -3.5)), False).weights = 'car'; f._copy(f.get('fenderL'), 'fenderBR', lambda m: m.at(pos=(0, 0, -3.5)).flip(), True).weights = 'car'
f.add('stepL', rounded((.74, .13, 1.30), .05, at=(-2.22, .80, 0)), 'chrome', 'car', line=.9, contact=.5); f.mirror('stepL')
f.add('bumper', pipe([(-2.45, 1.02, 2.62), (-2.05, 1.00, 2.95), (-1.0, .98, 3.08), (0, .98, 3.10), (1.0, .98, 3.08), (2.05, 1.00, 2.95), (2.45, 1.02, 2.62)], .165, 7, 11, flat=1.25, up=(0, 1, 0)), 'chrome', 'car', line=1., contact=.5); f._copy(f.get('bumper'), 'bumperB', lambda m: m.at(deg=(0, 180, 0)), False).weights = 'car'
TIRE = [(0, -.30), (.46, -.30), (.80, -.40), (RW, -.20), (RW, .20), (.80, .40), (.46, .32), (.40, .25), (.16, .24), (.12, .34), (0, .36)]
f.add('wheelFL', turned(TIRE, 15, at=tuple(WH['wheelFL']), axis=(-1, 0, 0), zones=['hub'] + ['tire'] * 5 + ['hub'] * 4), 'tire', 'wheelFL', line=1., contact=.5)
for n in ('wheelFR', 'wheelBL', 'wheelBR'): d = WH[n] - WH['wheelFL']; f._copy(f.get('wheelFL'), n, (lambda m, d=d: m.at(pos=(0, 0, d[2]))) if n[-1] == 'L' else (lambda m, d=d: m.at(pos=(0, 0, d[2])).flip()), n[-1] == 'R').weights = n

# ================================================================================================ the jar: a mouth in front, a well under the lid
JR = [(0, 1.40), (1.80, 1.40), (2.03, 1.62), (2.10, 2.1), (2.10, 4.55), (2.02, 4.95), (1.78, 5.34), (1.50, 5.55), (1.46, 5.70), (1.46, 6.22), (0, 6.22)]


def glass(V): k = [np.clip(1.25 * np.exp(-((V - (s * 1.75, 2.75, 1.05)) ** 2).sum(1) / .95 ** 2), 0, 1) * (V[:, 1] < 4.2) for s in (-1, 1)]; return dict(jar=1 - k[0] - k[1], cheekL=k[0], cheekR=k[1])


J = Sculpt(res=.047, zone='jam', bone='jar'); J.add(lathe((0, 0, 0), JR, .06)); [J.welt(torus((0, y, 0), 1.46, .02), .035, .05) for y in ()]; J.add(torus((0, 5.62, 0), 1.44, .10), .05, 'rim').add(torus((0, 6.14, 0), 1.40, .10), .04, 'rim')
J.cut(box((0, 2.62, 1.90), (1.34, .86, 1.25), .42), .06, 'maw'); J.cut(cyl((0, 6.1, 0), 1.24, 2.7, .10), .03, 'well'); f.sculpt('jar', J, tris=1400, weights=glass, contact=.5, dens=.9)
LIP = lambda y, r, a0=43, k=1., d=0.: [(np.sin(a) * r, y + d * (np.sin(a) / np.sin(np.radians(a0))) ** 2, np.cos(a) * r * k) for a in np.radians(np.linspace(-a0, a0, 9))]                          # noqa: E731
f.add('lipU', pipe(LIP(3.50, 2.20, 44, 1.05, -.20), .185, 7, 11, flat=1.15, up=(0, 1, 0)), 'chrome', 'jar', line=1., contact=.6); f.add('lipD', pipe(LIP(1.80, 2.24, 42, 1.06, .16), .185, 7, 11, flat=1.15, up=(0, 1, 0)), 'chrome', 'jaw', line=1., contact=.6)


def tooth(a, y, up):
    """The nose of a small cream car, seen from the front."""
    m = merge(rounded((.60, .27, .72), .07, at=(0, .20, 0)).zoned('tooth'), rounded((.46, .25, .44), .07, at=(0, .42, -.04), taper=.86).zoned('pane'), *[turned([(0, 0), (.074, 0), (.060, .045), (0, .055)], 6, at=(x, .22, .355), axis=(0, 0, 1)).zoned('lamp') for x in (-.18, .18)])
    R = 1.93; return m.at(deg=(0, 0, 0 if up else 180)).at(deg=(0, a, 0)).at(pos=(np.sin(np.radians(a)) * R, y, np.cos(np.radians(a)) * R * 1.0))


ANG = (-31.5, -10.5, 10.5, 31.5); f.add('teethU', merge(*[tooth(a, 3.42 - .12 * (abs(a) > 20), False) for a in ANG]), 'tooth', 'jar', line=.55, contact=.4); f.add('teethD', merge(*[tooth(a, 1.80 + .10 * (abs(a) > 20), True) for a in ANG]), 'tooth', 'jaw', line=.55, contact=.4)
f.add('tongue', pipe([(0, 1.88, .95), (0, 1.98, 1.35), (0, 2.03, 1.75), (0, 2.02, 2.05), (0, 1.99, 2.24)], [.17, .20, .20, .17, .12], 9, 9, flat=2.7, up=(0, 1, 0)), 'flow', Chain(['tongue', 'tongue1'], (0, 1.98, 2.25), .35), line=.6, contact=0)
f.add('chin', sheet(lambda u, v: np.stack([np.sin((u - .5) * 1.50) * 2.20, 1.18 + .64 * v, np.cos((u - .5) * 1.50) * 2.20 * 1.035], 1), 8, 2, .10, zones=('jam', 'maw')), 'jam', 'jaw', line=.8, contact=.4)

# ---- jam that ran over: under the lid, down the shoulders, over the bumper
D = Sculpt(res=.045, zone='drip', bone='jar'); D.add(torus((0, 5.66, 0), 1.50, .15))
for a, L, w in ((-62, 1.15, .20), (-24, .62, .17), (20, .72, .19), (58, .95, .19), (104, .55, .17), (150, 1.45, .22), (196, .75, .18), (232, 1.60, .21), (268, .70, .18)):
    s, c = np.sin(np.radians(a)), np.cos(np.radians(a)); q = [V3(s * r, y, c * r) for r, y in ((1.52, 5.62), (1.80, 5.36), (2.03, 4.98), (2.12, 4.55), (2.12, 3.6))]; l = np.r_[0, np.cumsum([np.linalg.norm(b - a_) for a_, b in zip(q, q[1:])])]; at = lambda d: V3(*[np.interp(d, l, [v[i] for v in q]) for i in range(3)])    # noqa: E731
    D.add(tube([at(d) for d in np.linspace(0, L, 6)], w * .72, 14), .10).add(ell(at(L), (w, w * 1.15, w)), .12)
f.sculpt('drips', D, tris=560, weights='jar', contact=.4, dens=.9)
f.add('spill', merge(*[globe((x, y, z), (r, h, r * .8), 9, 6) for x, y, z, r, h in ((-1.55, 1.42, 1.72, .26, .30), (1.62, 1.46, 1.62, .30, .34), (1.55, .98, 2.88, .20, .30), (-1.2, .96, 3.08, .16, .26))]), 'drip', 'car', line=.9, contact=.4)

# ---- a face of car parts
f.eye('eyeL', (-.80, 4.36, 1.80), .66, 'jar', deg=(-2, -8, 0), flat=.88, iris='#ffb42a', pupil=.44, irisr=.66, white='#fff8e0', lid='#1fc8b8', lidopen=30, lidtilt=8, low='#1fc8b8', lowopen=44, glow=.85, n=16, dens=1.2)
for z in ('lidL', 'lowL'): c = f.coats_[z]; c.shine = 0; c.line = 0; c.crease = 0; c.ao = 0; c.dots = .2; c.solid = 0; c.glow = .2
f.get('eyeL').contact = 0; puffy(f); f.add('caseL', ring((-.80, 4.36, 1.86), .72, .105, 16, 6, deg=(88, -8, 0)), 'chrome', 'jar', line=1., contact=.6); f.mirror('caseL')
f.add('browL', merge(turned([(0, -.08), (.11, -.08), (.11, .06), (.07, .10), (0, .10)], 10, at=(-.22, 5.06, 2.03), axis=(0, 0, 1)), pipe([(-.22, 5.06, 2.12), (-.55, 5.16, 2.16), (-.95, 5.16, 2.10)], .045, 6, 5), rounded((1.36, .15, .10), .045, at=(-.93, 5.17, 2.10), deg=(0, -8, 4))), 'black', 'browL', line=.9, contact=.4); f.mirror('browL')
f.add('nose', globe((0, 3.92, 2.52), (.40, .37, .40), 14, 9), 'bulb', 'nose', line=1., contact=.5); f.add('collar', turned([(0, 0), (.20, 0), (.24, .05), (.20, .13), (0, .15)], 12, at=(0, 3.92, 2.05), axis=(0, 0, 1)), 'brass', 'jar', line=.9, contact=.4)
BELL = [(0, 0), (.10, 0), (.13, .42), (.25, .72), (.46, .88), (.43, .90), (.20, .74), (0, .50)]
f.add('hornL', merge(pipe([(-1.90, 4.42, .05), (-2.26, 4.40, .02), (-2.46, 4.62, -.02), (-2.42, 4.95, -.02), (-2.36, 5.16, .10)], [.10, .11, .105, .10, .10], 6, 8), turned(BELL, 11, at=(-2.38, 5.10, .06), axis=(-.12, .62, .78), zones=['brass'] * 5 + ['throat'] * 2), pipe([(-1.86, 4.70, .42), (-2.20, 4.70, .50), (-2.30, 4.62, .62)], [.07, .075, .075], 6, 4), turned(np.array(BELL) * .66, 9, at=(-2.27, 4.64, .58), axis=(-.22, .10, .97), zones=['brass'] * 5 + ['throat'] * 2)), 'brass', 'hornL', line=.9, contact=.5); f.mirror('hornL')


# ================================================================================================ cars in jam
def mini(c):
    """A stuck car, 1.5 long, nose along +Z."""
    return merge(rounded((.80, .32, 1.50), .11, at=(0, .30, 0)).zoned('c_' + c), rounded((.68, .30, .82), .10, at=(0, .59, -.10), taper=.84).zoned('pane'), rounded((.62, .085, .72), .035, at=(0, .755, -.10)).zoned('c_' + c), rounded((.84, .10, .14), .035, at=(0, .20, .74)).zoned('chrome'),
                 *[turned([(0, 0), (.10, 0), (0, .07)], 6, at=(x, .35, .735), axis=(0, 0, 1)).zoned('lamp') for x in (-.24, .24)], *[turned([(0, -.07), (.17, -.07), (.17, .07), (0, .09)], 8, at=(s * .37, .17, z), axis=(s, 0, 0), zones=['tire', 'tire', 'hub']) for s in (-1, 1) for z in (-.46, .48)])


for n, (c, d, col, k) in CARS.items(): f.add(n, mini(col).at(pos=(0, -.35, .42)).at(deg=d, scale=k).at(pos=c), 'c_' + col, n, line=.42, contact=.25, dens=.85)

# ================================================================================================ the lid: turn it to the left
f.add('lid', turned([(0, 6.10), (1.60, 6.10), (1.72, 6.17), (1.74, 6.26), (1.74, 6.66), (1.70, 6.78), (1.56, 6.84), (.70, 6.88), (0, 6.89)], 24), 'cloth', 'lid', line=1.1, contact=.5, dens=1.05)
f.add('grips', same([merge(pipe([(s * .62, 6.84, -.44), (s * .66, 7.10, -.36), (s * .66, 7.14, 0), (s * .66, 7.10, .36), (s * .62, 6.84, .44)], .085, 8, 11), *[turned([(0, 6.84), (.17, 6.84), (.15, 6.90), (0, 6.92)], 9, at=(s * .62, 0, z)) for z in (-.44, .44)]) for s in (-1, 1)]), 'yellow', 'lid', line=.9, contact=.5, dens=1.1)
HO = lambda n=22: [(np.sin(a) ** 3 * .84, (13 * np.cos(a) - 5 * np.cos(2 * a) - 2 * np.cos(3 * a) - np.cos(4 * a)) / 16 * .84 + .06) for a in np.linspace(0, TAU, n, endpoint=False)]       # noqa: E731   a heart; its lobes point to his back, which is up when he lies on his nose
H = Sculpt(res=.035, zone='hot', bone='heart'); H.add(extrude((0, 5.45, 0), HO(48), .16, .15, (-90, 0, 0))); [H.add(ell((x, 5.60, -.30), (.42, .26, .42)), .10) for x in (-.40, .40)]; H.add(ell((0, 5.58, .10), (.48, .24, .50)), .12); f.sculpt('heart', H, tris=420, weights='heart', contact=.2, dens=1.1)

N0 = dict(grime=0, scuff=0); f.coat('jam', '#f0203c', shade='#7a0a4e', hi='#ff9aa0', shine=.35, glow=.12, ao=.5, **N0); f.coat('rim', '#ffc8d8', shade='#b84a8a', hi='#ffffff', shine=.6, glow=.12, **N0); f.coat('drip', '#d00f3a', shade='#5a0640', hi='#ff8a9a', shine=.75, glow=.10, **N0); f.coat('flow', '#f0203c', shade='#a00a48', hi='#ff9aa8', shine=.25, glow=.25, ao=.05, crease=.2, **N0); f.coat('maw', '#5a0530', shade='#22021a', light=0, glow=.05, **N0); f.coat('well', '#8a0a3c', shade='#3a0428', light=0, glow=.10, **N0)
f.coat('frame', '#1fb8b0', shade='#1a2a8a', hi='#c8fff0', shine=.40, glow=.06, scuff=.35, grime=.12); f.coat('chrome', '#d0ccff', shade='#4038a0', hi='#ffffff', shine=.75, glow=.07, **N0); f.coat('tire', '#33246e', shade='#120a36', hi='#988cff', shine=.12, grime=.15, scuff=.25); f.coat('hub', '#fff0d0', shade='#a878b8', hi='#ffffff', shine=.4, glow=.10, **N0); f.coat('tooth', '#fff6e0', shade='#c088b8', hi='#ffffff', shine=.55, glow=.28, ao=.35, **N0); f.coat('pane', '#1c6a92', shade='#0c1f5a', hi='#b8fff4', shine=.6, glow=.12, **N0); f.coat('lamp', '#fff0a8', shade='#ffb04a', hi='#ffffff', glow=1., ao=.05, line=.25, crease=.1, **N0)
f.coat('black', '#2a1a66', shade='#120a36', hi='#9a8cff', shine=.35, **N0); f.coat('bulb', '#ff7a1e', shade='#a82a4a', hi='#ffe0a0', shine=.6, glow=.12, **N0); f.coat('brass', '#ff9a3a', shade='#9a2a50', hi='#fff0b0', shine=.7, glow=.06, **N0); f.coat('throat', '#7a1a3a', shade='#2a0820', **N0); f.coat('cloth', '#fff4e4', shade='#a888c8', hi='#ffffff', shine=.15, glow=.10, **N0); pink(f, 'hot'); yellow(f, 'yellow')
for n, c, s in (('blue', '#4a7aff', '#1a1a8a'), ('orange', '#ff8a2a', '#9a1f5a'), ('mint', '#5aeab8', '#1a6a9a'), ('violet', '#a060ff', '#3a1590'), ('cream', '#ffeccc', '#b080b8')): f.coat('c_' + n, c, shade=s, hi='#ffffff', shine=.5, glow=.08, scuff=.2, grime=0)

RND = np.random.RandomState(9); GHOST = [(a, y, r) for a, y, r in ((-1.05, 2.1, 12), (-1.25, 3.05, -20), (-1.15, 4.35, 25), (1.08, 3.35, -15), (1.15, 1.95, 160), (1.02, 4.45, 200), (-1.75, 1.95, -30), (-1.95, 4.35, 10), (-2.35, 3.35, 170), (-2.75, 4.45, -12), (-2.85, 1.95, 20), (2.80, 3.30, 0) if False else (2.45, 1.95, 14), (2.15, 3.45, 190), (1.72, 3.55, -35), (2.72, 2.70, -18), (-1.62, 2.75, 200))]


@f.under
def pattern(t):
    P = t.P; X, Y, Z = P.T; j = t.at('jam'); an = np.arctan2(X, Z); lvl = 4.86 + .07 * np.sin(an * 5) + .05 * np.sin(an * 11 + 1); n = t.noise(1.4, 3, 7)
    t.fill(j * (n > .58) * (Y < lvl), '#c8103e'); t.fill(j * (n < .36) * (Y < lvl), '#ff4650')
    for a, y, r in GHOST:                                                                                                         # cars deeper in the jam: only their shapes
        d = np.mod(an - a + np.pi, TAU) - np.pi; u = d * 2.1; v = Y - y; c, s = np.cos(np.radians(r)), np.sin(np.radians(r)); u, v = u * c + v * s, -u * s + v * c; b = np.maximum(np.abs(u) - .52, np.abs(v) - .13) < .06; k = np.maximum(np.abs(u + .04) - .27 + v * .35, np.abs(v - .30) - .13) < .05; w = np.minimum(np.hypot(u - .32, v + .20), np.hypot(u + .32, v + .20)); m = j * (Y < lvl)
        t.fill(m * (b | k | (w < .13)), '#8a0a46'); t.fill(m * (np.maximum(np.abs(u + .04) - .20 + v * .3, np.abs(v - .30) - .085) < .02), '#c04a80'); t.fill(m * (w < .06), '#d8406a'); t.fill(m * (np.hypot(u - .54, v - .02) < .075), '#ffd88a')
    t.fill(j * (Y >= lvl), '#ffb4c4'); t.fill(j * (np.abs(Y - lvl) < .035), '#ff8a9a')
    for a, w in ((-.86, .055), (-.74, .022), (.98, .040), (2.62, .06), (2.76, .025), (-2.2, .045)): t.fill(j * (np.abs(np.mod(an - a + np.pi, TAU) - np.pi) < w) * (Y > 1.85) * (Y < 5.1) * (np.mod(Y * .9 + a, 1) > .10), '#ffd8dc')
    lb = j * (np.abs(np.mod(an, TAU) - np.pi) < .62) * (np.abs(Y - 3.32) < .80) * (np.maximum(np.abs(np.mod(an, TAU) - np.pi) * 2.1 - 1.30, np.abs(Y - 3.32) - .80) < -.0); u = -(np.mod(an, TAU) - np.pi) * 2.1; v = Y - 3.30; t.fill(lb, '#fff2dc'); t.fill(lb * (np.maximum(np.abs(u) - 1.18, np.abs(Y - 3.32) - .68) > 0), '#1fb8b0')
    be = np.hypot(u / (.52 - .22 * np.clip(-v, 0, 1)), (v + .08) / .52) < 1; t.fill(lb * be, '#f0203c'); g = np.hypot(np.mod(u / .20 + np.floor(v / .16) * .5, 1) - .5, np.mod(v / .16, 1) - .5) < .17; t.fill(lb * be * g, '#ffe08a'); t.fill(lb * (np.abs(v - .42 - .07 * np.cos(u * 22)) < .09) * (np.abs(u) < .40), '#3ac86a'); t.fill(lb * (np.abs(u - .04 * v) < .035) * (v > .45) * (v < .62), '#3ac86a')
    c = t.at('cloth'); r = np.hypot(X, Z); side = r > 1.66; q = np.where(side, an * 1.74 / .40, X / .40); w = np.where(side, Y / .40 + .1, Z / .40); a1 = np.mod(q, 1) < .5; a2 = np.mod(w, 1) < .5; t.fill(c * (a1 ^ a2), '#7ad8cc'); t.fill(c * (a1 & a2), '#0f9a94'); t.fill(c * (np.abs(Y - 6.28) < .045) * side, '#f0203c')
    m = t.at('tire'); wz = np.where(Z > 0, 1.75, -1.75); aw = np.arctan2(Y - RW, Z - wz); rr = np.hypot(Y - RW, Z - wz); t.fill(m * (rr > .88) * (np.mod(aw / TAU * 22 + np.abs(np.abs(X) - 2.36) * 1.4, 1) < .30), '#120a36'); t.fill(m * (np.abs(rr - .66) < .045), '#fff0d0'); h = t.at('hub') * (np.abs(X) > 2.2) * (np.abs(Z) > .8); t.fill(h * (rr > .14) * (np.mod(aw / TAU * 5, 1) < .45), '#ff8a2a')
    k = t.at('hot'); g = np.hypot(np.mod(X / .30 + np.floor(Z / .24) * .5, 1) - .5, np.mod(Z / .24, 1) - .5) < .13; t.fill(k * g * (Y > 5.5), '#ffe0f4'); f_ = t.at('frame'); t.fill(f_ * (np.abs(Y - 1.13) < .05) * (np.abs(X) < 1.9), '#fff0d0')


@f.over
def ink(t):
    lids(t, f, color='#1fc8b8', lines=(), low=True)


# ================================================================================================ moves
P0 = dict(cy=[0.], cz=[0.], cr=[0., 0., 0.], jr=[0., 0., 0.], js=[1.], jaw=[.45], lid=[0.], low=[0.], look=[0., 0.], br=[0., 0.], no=[1.], hn=[0., 0.], hs=[1.], ck=[0.], tg=[0., 0., 1.], w=[0., 0.], lt=[0., 0.], ls=[1.], he=[1.], cars=[0.]); P0 = {k: np.asarray(v, float) for k, v in P0.items()}
KS = list(P0); C0 = np.cumsum([0] + [len(P0[k]) for k in KS])


def mk(base=None, **k):
    d = dict(P0 if base is None else base); assert all(a in P0 for a in k), k; d.update({a: np.atleast_1d(np.asarray(b, float)) for a, b in k.items()}); return d


def vec(d): return np.concatenate([np.asarray(d[k], float) for k in KS])


def track(steps): K = [(a, vec(d)) + ((e,) if e else ()) for a, d, e in steps]; return lambda t: key(t, *K)


def on(p, v):
    """cy cz cr: the car; jr js: the jar on its springs; jaw 0 shut .. 1 wide; lid (+ shut) low; look; br: brow lift, brow turn (+ angry); no: nose; hn: horns turn; hs: horns' size; ck: cheeks; tg: tongue lift, lean, length; w: wheels front, back (degrees); lt: lid turn, lid lift; ls: lid's size; he: heart; cars: how hard they shiver"""
    v = vec(v) if isinstance(v, dict) else v; g = {k: v[C0[i]:C0[i + 1]] for i, k in enumerate(KS)}
    p.move('car', y=g['cy'][0], z=g['cz'][0]); p.rot('car', *g['cr']); p.rot('jar', *g['jr']); s = g['js'][0]; p.size('jar', s ** -.5, s, s ** -.5); p.move('jaw', y=.42 - .54 * g['jaw'][0]); p.rot('jaw', 10 * g['jaw'][0] - 4)
    for q, x in (('L', -1), ('R', 1)):
        p.rot('lid' + q, g['lid'][0]); p.rot('low' + q, -g['low'][0]); p.rot('eye' + q, -g['look'][1], g['look'][0]); p.move('brow' + q, y=g['br'][0]); p.rot('brow' + q, 0, 0, x * g['br'][1]); p.rot('horn' + q, g['hn'][0], 0, x * g['hn'][1]); p.size('horn' + q, g['hs'][0]); c = g['ck'][0]; p.move('cheek' + q, x=x * .62 * c, y=.05 * c, z=.42 * c); p.size('cheek' + q, 1 + .30 * c)
    n = g['no'][0]; p.size('nose', 2 - n, 2 - n, n); p.rot('tongue', g['tg'][0]); p.rot('tongue1', g['tg'][1]); n = g['tg'][2]; p.size('tongue', 1, 1, 1 + .16 * (n - 1)); p.size('tongue1', 1 + .10 * (n - 1), 1 + .3 * (n - 1), n); [p.rot(k, g['w'][0 if 'F' in k else 1]) for k in WH]
    p.rot('lid', 0, g['lt'][0], 0); p.move('lid', y=g['lt'][1]); vanish(p, 'lid', g['ls'][0]) if False else p.size('lid', max(g['ls'][0], .001)); p.size('heart', g['he'][0]); return g


def jig(p, t, k, hz=1.):
    """Every stuck car has its own idea of getting out."""
    for i, n in enumerate(CARS): p.rot(n, k * 5 * np.sin(TAU * (t * hz + i * .31)), k * 6 * np.sin(TAU * (t * hz + i * .47)), k * 4 * np.sin(TAU * (t * hz * 2 + i * .13)))


def blinks(p, u, *q): [p.rot('lid' + s, 52 * bump(u, a, b)) for s in 'LR' for a, b in q]


FO = [(['hornL'], 3.4, .30, .5), (['hornR'], 3.4, .30, .5), (['c1'], 2.8, .22, .5), (['c2'], 3.0, .22, .5)]; N_ = mk()


def idle(p, t, u):
    s, c = wave(u), wave(u, 1, .25); on(p, mk(cy=-.03 + .03 * wave(u, 2), jr=[1.2 * wave(u, 2, .1), 1.5 * s, 1.6 * s], js=1 + .012 * wave(u, 2), jaw=.35 + .22 * max(0, wave(u, 3)), look=[14 * wave(u, 1, .1), 0], br=[.03 * wave(u, 2), 3 * c], no=1 - .18 * bump(u, .60, .70), hs=1 + .12 * bump(u, .60, .72), tg=[3 * s, 0, 1])); jig(p, u, .6, 1); blinks(p, u, (.20, .26), (.80, .86))


f.clip('idle', 2.4, loop=True, fn=idle, follow=FO)


def move(p, t, u):
    b = wave(u, 2); on(p, mk(cy=.035 * wave(u, 4), cr=[.8 * wave(u, 2, .1), 0, 1.4 * wave(u)], jr=[2.2 * wave(u, 2, .2), 0, -3.2 * wave(u, 1, .1)], js=1 + .02 * wave(u, 4), jaw=.42 + .25 * b * (b > 0), look=[8 * wave(u), -2], br=[-.04, 8 + 3 * b], w=[360 * u, 360 * u], hn=[4 * b, 3 * wave(u, 1, .2)], tg=[4 * b, 0, 1])); jig(p, u, 1., 2); blinks(p, u, (.45, .50))


f.clip('move', 2.4, loop=True, fn=move, events=[(.05, 'step'), (1.25, 'step')], follow=FO)
SQ = mk(js=.80, cy=-.10, jaw=.0, lid=30, low=10, br=[-.10, 14], ck=.3)
f.clip('spawn', 1.2, fn=lambda p, t, u: (on(p, track([(0, mk(cy=9., cz=0, js=1.12, jaw=1., lid=-18, br=[.25, -12], cr=[6, 0, 0], w=[200, 200], hs=.8), None), (.34, mk(cy=0, js=1.10, jaw=1., lid=-18, br=[.25, -12], hs=.8), 'in'), (.42, mk(SQ, cy=-.22, ls=1), 'out'), (.62, mk(cy=.36, js=1.10, jaw=.8, lt=[70, .45], lid=-10, br=[.12, 0]), 'ease'), (.80, mk(cy=0, js=.93, lt=[90, 0], jaw=.3), 'in'), (.94, mk(js=1.03, jaw=.5, no=.6, hs=1.25, lt=[90, 0]), 'ease'), (1.2, mk(lt=[90, 0]), 'ease')])(t)), jig(p, t, 1.6 * (1 - u), 3)), events=dict(land=.34, step=.80), floor=None, follow=FO)
f.clip('hurt', .3, fn=lambda p, t, u: (on(p, mk(jr=[-5 * hit(u), 3 * hit(u), 4 * hit(u) * np.cos(9 * u)], js=1 - .05 * hit(u), lid=26 * hit(u), low=14 * hit(u), jaw=.45 + .4 * hit(u), hn=[-8 * hit(u), 6 * hit(u)], br=[.05 * hit(u), -8 * hit(u)])), jig(p, t, 1.4 * hit(u), 8)))


def stun(p, t, u):
    s, c = wave(u), wave(u, 1, .25); on(p, mk(cy=-.12, cr=[1.5 * c, 0, 2.4 * s], jr=[4 * wave(u, 1, .15), 0, 6 * wave(u, 1, .9)], js=.96 + .02 * wave(u, 2), jaw=.75 + .1 * s, lid=22, low=8, look=[0, 0], br=[.04, -14 + 4 * s], tg=[14, 16 + 4 * s, 1.35], hn=[10 * s, -12], w=[8 * s, -8 * s])); jig(p, u, 1.3, 1)
    for q, x in (('L', 1), ('R', -1)): p.rot('eye' + q, 17 * np.sin(TAU * u * x), 17 * np.cos(TAU * u))


f.clip('stun', 1.6, loop=True, fn=stun, follow=FO)


def taunt(p, t, u):                                                                                                               # a lowrider: nose up, tail up, wipes his eyes, toots
    a = bump(u, .05, .30) + bump(u, .52, .74); b = bump(u, .28, .52); o = bump(u, .74, .96); on(p, mk(cy=.34 * (a + b), cr=[-9 * a + 8 * b, 0, 0], jr=[-3 * a + 5 * b, 0, 5 * wave(u, 2) * (1 - o)], js=1 + .04 * a - .05 * o, jaw=.45 + .5 * a, lid=-12 * a + 30 * o, look=[16 * wave(u, 2), 0], no=1 - .4 * o, hs=1 + .30 * o, br=[.12 * a, -10 * a + 8 * o])); jig(p, t, 1., 2)
    w = np.sin(TAU * 3 * u) * bump(u, .0, .74); [p.rot('brow' + q, 0, 0, x * -26 * abs(w)) for q, x in (('L', -1), ('R', 1))]


f.clip('taunt', 1.5, fn=taunt, events=dict(step=.42, honk=1.20), follow=FO)
T1 = mk(cr=[-4, 0, 0], jr=[-9, 0, 0], js=.92, jaw=0., ck=1., lid=-6, br=[.10, 16], hn=[-12, 6], no=1.1); FI = mk(cr=[2, 0, 0], cz=-.10, jr=[8, 0, 0], js=1.07, jaw=1.15, ck=-.25, lid=24, low=10, br=[-.06, 18], hn=[14, -6], tg=[-6, -10, 1.2])
f.clip('tell', .8, fn=lambda p, t, u: (on(p, track([(0, N_, None), (.30, mk(jr=[-4, 0, 0], jaw=.95, ck=.1, br=[.1, 4]), 'ease'), (.62, T1, 'ease'), (.8, T1, None)])(t)), p.move('jar', x=.03 * tremble(t, .5, .6, .8, 13)), jig(p, t, 1.2 * u, 5)), follow=FO)
f.clip('spit', .8, fn=lambda p, t, u: (on(p, track([(0, T1, None), (.16, mk(T1, jr=[-13, 0, 0], js=.88), 'ease'), (.25, FI, 'in'), (.42, mk(FI, cz=-.30, jr=[3, 0, 0], jaw=.8), 'out'), (.8, N_, 'ease')])(t)), jig(p, t, 1.3 * (1 - u), 6)), events=dict(fire=.25), follow=FO)
TP = mk(cr=[-7, 0, 0], jr=[-14, 0, 0], js=1.06, jaw=.9, ck=.35, lid=-10, br=[.16, 10], tg=[-24, -20, 1.1], hn=[-10, 8]); PO = mk(cr=[9, 0, 0], cy=.10, jr=[21, 0, 0], js=.94, jaw=1.2, ck=-.2, lid=18, low=8, br=[-.05, 16], tg=[-34, 46, 3.6], hn=[16, -8])
f.clip('tellpour', .9, fn=lambda p, t, u: (on(p, track([(0, N_, None), (.35, mk(jr=[4, 0, 0], js=.94, jaw=.1), 'ease'), (.72, TP, 'ease'), (.9, TP, None)])(t)), p.move('jar', x=.03 * tremble(t, .6, .7, .9, 11)), jig(p, t, u, 4)), follow=FO)
f.clip('pour', 1.4, fn=lambda p, t, u: (on(p, track([(0, TP, None), (.12, mk(TP, jr=[-17, 0, 0]), 'ease'), (.42, PO, 'in'), (.55, mk(PO, tg=[-32, 62, 5.4]), 'ease'), (.92, mk(PO, tg=[-30, 58, 4.4], jr=[19, 0, 0]), 'ease'), (1.4, N_, 'ease')])(t)), jig(p, t, .8, 3)), events=dict(splat=.55), floor=None, follow=FO)


def honk(p, t, u):
    e = sum(np.clip((t - a) / .07, 0, 1) * np.exp(-np.maximum(t - a - .07, 0) * 6.5) for a in (.30, .80, 1.30)); d = sum(bump(t, a - .22, a + .02) for a in (.30, .80, 1.30)); o = key(t, (0, 0), (.15, 1, 'ease'), (1.6, 1), (2.0, 0, 'ease'))
    on(p, mk(cy=.16 * d - .06 * e, jr=[-6 * d + 5 * e, 0, 0], js=1 + .09 * d - .10 * e, jaw=.2 + .85 * e + .25 * (1 - o), ck=.6 * d, lid=34 * e * o, low=16 * e, br=[-.08 * o, 14 * o], no=1.08 * (1 - 0 * e) - .42 * e if o > .5 else 1 - .42 * e, hs=1 + .42 * e - .08 * d, hn=[-8 * d + 12 * e, 0], tg=[-10 * e, 0, 1])); jig(p, t, 1.5 * e, 8)


f.clip('honk', 2.0, fn=honk, events=[(.30, 'shock'), (.80, 'shock'), (1.30, 'shock')], follow=FO)
RA = mk(cz=.75, cy=.30, cr=[15, 0, 4], jr=[-14, 0, 5], js=1.06, jaw=1.1, lid=-20, low=-8, look=[0, 6], br=[.28, -16], hn=[-20, -10], w=[90, 40], tg=[-10, -20, 1.3])
f.clip('rammed', 1.0, fn=lambda p, t, u: (on(p, track([(0, N_, None), (.05, mk(jr=[-6, 0, 0], cz=.10, jaw=.7, lid=-16), 'out'), (.20, RA, 'out'), (.42, mk(cz=.55, cr=[-4, 0, -5], jr=[12, 0, -8], js=.92, jaw=.2, lid=20, br=[.1, -14], w=[70, 60]), 'ease'), (.64, mk(cz=.2, cr=[2, 0, 3], jr=[-6, 0, 5], lid=10, br=[.05, -12], w=[30, 30]), 'ease'), (1.0, N_, 'ease')])(t)), jig(p, t, 2 * (1 - u), 7)), events=dict(hit=.05), floor=None, follow=FO)

# ---- on his nose
TH = 108.; HULL = np.array([(6.15, 1.72), (6.85, 1.60), (7.16, .7), (3.92, 2.92), (1.0, 3.26), (3.5, 2.50), (4.4, 2.42), (1.8, 2.48), (5.0, 2.05)])


def low(th): c, s = np.cos(np.radians(th)), np.sin(np.radians(th)); y = A[1] + (HULL[:, 0] - A[1]) * c - HULL[:, 1] * s; w = A[1] + (RW - A[1]) * c - 1.75 * s - RW; b = A[1] + (RW - A[1]) * c + 1.75 * s - RW; return min(y.min(), w, b)


CZ = 5.4 - 5.4 * np.sin(np.radians(TH)); DIG = .06


def down(k, **q): th = TH * k; return mk(**{**dict(cr=[th, 0, 0], cy=-low(th) - DIG * k, cz=CZ * k, jaw=.3, lid=16, low=6, br=[.10, -16], tg=[4, 20, 1.5], look=[0, 8]), **q})


TI = down(1.)


def tip(p, t, u):
    k = key(t, (0, 0), (.10, -.03, 'ease'), (.42, .55, 'ease'), (.70, 1, 'in'), (.84, .965, 'out'), (.98, 1, 'in'), (1.2, 1)); b = bump(t, .70, .92); e = key(t, (0, 0), (.15, 1, 'ease'), (.68, 1), (.80, 0, 'ease')); g = down(max(k, 0)); z = ss(.0, .30, t)
    d = {q: P0[q] * (1 - z) + np.asarray(g[q]) * z if q not in ('cr', 'cy', 'cz') else g[q] for q in P0}; d['lid'] = d['lid'] * (1 - e) - 20 * e; d['jaw'] = d['jaw'] * (1 - e) + 1.1 * e; d['js'] = np.array([1 - .10 * b]); d['w'] = np.array([500., 640.]) * ss(.2, 1.25, t) ; d['br'] = d['br'] + V3(.18, 0)[:2] * e; on(p, d); jig(p, t, 2 * (1 - u) + .3, 5)


f.clip('tip', 1.2, fn=tip, events=dict(land=.70), floor=None, follow=FO)


def tipped(p, t, u, base=None, k=1.):
    s = wave(u); on(p, mk(base or TI, jr=[.8 * s * k, 0, 1.6 * wave(u, 1, .25) * k], w=[500 + 360 * u, 640 - 720 * u], look=[14 * wave(u, 2), 8], tg=[4, 20 + 6 * s, 1.5], br=[.10 + .04 * wave(u, 2), -16], hn=[6 * s, 0], jaw=.3 + .12 * wave(u, 2))); jig(p, u, 1., 2); blinks(p, u, (.3, .38))


f.clip('tipped', 1.6, loop=True, fn=tipped, floor=None, follow=FO)
UN = mk(TI, lt=[-540., .42], w=[500., 640.])
f.clip('unscrew', 2.0, fn=lambda p, t, u: (on(p, mk(TI, lt=[-540 * u, .42 * u], w=[500., 640.], lid=16 - 34 * u, br=[.10 + .16 * u, -16], jaw=.3 + .5 * u, jr=[0, 1.6 * np.sin(TAU * 4.5 * u) * bump(u, 0, 1), 0], he=1 + .1 * u)), jig(p, t, 1 + u, 3)), floor=None)
OP = mk(TI, ls=0., lt=[-540., .42], w=[500., 640.], lid=-16, br=[.26, -18], jaw=.8, he=1.14)


def lidoff(p, t, u):
    k = np.clip((t - .10) / .55, 0, 1); b = bump(t, .08, .34); on(p, track([(0, UN, None), (.08, mk(UN, js=.93, ls=1.), 'ease'), (.16, mk(OP, ls=1., js=1.08, jaw=1.1), 'out'), (.40, mk(OP, ls=.92, js=.97), 'ease'), (.62, mk(OP, ls=0.), 'in'), (.8, OP, None)])(t))
    p.rot('lid', 260 * k, -400 * k, 0) if k > 0 else None; p.move('lid', x=2.4 * k, y=2.0 * np.sin(np.pi * min(k, .5)) * (k > 0), z=-(9.5 * k - 7.5 * k * k)); p.size('heart', 1 + .35 * b); jig(p, t, 2.2, 7)


f.clip('lidoff', .8, fn=lidoff, events=dict(burst=.10), floor=None)
f.clip('open', 1.4, loop=True, fn=lambda p, t, u: (tipped(p, t, u, OP), p.size('heart', 1.14 + .13 * max(0, wave(u, 2)) ** 2), p.move('heart', y=.10 * max(0, wave(u, 2)) ** 2)), floor=None, follow=FO)


def rise(p, t, u):
    k = key(t, (0, 1), (.16, 1.03, 'ease'), (.50, .45, 'in'), (.80, 0, 'in'), (1.0, .06, 'out'), (1.18, 0, 'in'), (1.6, 0)); g = down(max(k, 0)); z = 1 - ss(.30, .80, t); d = {q: P0[q] * (1 - z) + np.asarray(OP[q]) * z if q not in ('cr', 'cy', 'cz') else g[q] for q in P0}; d['w'] = np.array([500 + 220., 640 + 80.]) * ss(0, .8, t) + np.array([500., 640.]) * (1 - ss(0, .8, t))
    d['ls'] = [key(t, (0, 0), (1.08, 0), (1.34, 1.12, 'out'), (1.5, 1, 'ease'))]; d['lt'] = [key(t, (0, 90), (1.10, 90), (1.55, 450, 'out')), .5 * bump(t, 1.08, 1.45)]; d['js'] = [1 - .13 * bump(t, .78, .98) - .06 * bump(t, 1.40, 1.55)]; d['he'] = [1.]; on(p, d); jig(p, t, 1.6 * (1 - u), 5)


f.clip('rise', 1.6, fn=rise, events=dict(land=.80, clack=1.42), floor=None, follow=FO)


def die(p, t, u):                                                                                                                 # starts open, on his nose: the jam lets go, every car pops out and off, the empty glass rocks and sinks
    k = ss(.0, .9, t); q = ss(1.25, 2.1, t); d = mk(OP, w=[500 + 700 * (1 - np.exp(-t)), 640 - 700 * (1 - np.exp(-t))], js=1 + .05 * np.sin(t * 40) * bump(t, 0, .9), jaw=1.1 - .7 * q, lid=-16 + 62 * ss(1.1, 1.7, t), low=10 * q, br=[.26 * (1 - q), -18], he=max(1.14 + .5 * bump(t, 0, .5) - 1.14 * ss(.35, .6, t), .001)); d['cy'] = d['cy'] - .55 * q; on(p, d)
    for i, n in enumerate(CARS):
        a = .30 + .11 * i; j = np.clip((t - a) / .62, 0, 1)
        if j > 0: s = 1 if CARS[n][0][0] > 0 else -1; p.move(n, x=s * 4.6 * j, y=1.2 * j, z=-(8.5 * j - 9.0 * j * j)); p.rot(n, -300 * j, 90 * s * j, 0); p.size(n, max(1 - ss(.72, 1, j), .001))
    p.rot('jar', 0, 0, 7 * np.sin(TAU * 1.3 * (t - .9)) * bump(t, .9, 2.2)); p.size('jar', 1 - .10 * q, 1, 1 - .30 * q)


f.clip('die', 2.4, fn=die, events=dict(burst=.35, land=1.30), floor=None)

f.hit('heart', 'sphere', 1.05, (0, .1, 0), 'weak', when='open'); f.hit('jar', 'box', (3.9, 3.6, 3.9), (0, 1.75, 0)); f.hit('jar', 'box', (3.0, .9, 3.0), (0, 3.75, 0)); f.hit('lid', 'box', (3.0, .95, 3.0), (0, .40, 0)); f.hit('car', 'box', (4.4, .85, 6.5), (0, .02, 0))
for q, x in (('L', -1), ('R', 1)): f.hit('eye' + q, 'sphere', .84, (0, -.05, .1), 'head'); f.hit('horn' + q, 'box', (1.1, 1.6, 1.2), (x * .40, .45, .25)); f.hit('car', 'box', (1.05, 2.3, 6.1), (x * 2.36, .02, 0))
f.hit('jaw', 'box', (3.1, .9, 1.5), (0, .0, .75), 'head'); [f.hit(n, 'box', (1.15, .95, 1.35), (0, .12, .10) if n in ('c1', 'c2') else (.0, .05, .0)) for n in ('c1', 'c2', 'c3', 'c4', 'c5', 'c7')]
f.point('mouth', 'jar', (0, 2.6, 2.6), model=True); f.point('lid', 'lid', (0, 6.5, 0), model=True); f.point('grip1', 'lid', (-.66, 7.12, 0), model=True); f.point('grip2', 'lid', (.66, 7.12, 0), model=True); f.point('heart', 'heart', (0, 5.6, 0), model=True); f.point('car1', 'c1', (-1.55, 5.75, -1.1), model=True); f.point('car2', 'c2', (1.6, 5.7, -1.0), model=True)
if __name__ == '__main__': f.main()

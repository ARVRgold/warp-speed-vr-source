"""STOMPERS: two giant boots from the lost and found, nobody in them, never a pair. The short red one is brave, loud and first through every door. The tall rubber one is a child's rain boot
that would rather go home, and hides behind it. They clap their soles like jaws. Hit: into the open tops (hot pink lining)."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))                                   # noqa: E401,E702
from foekit import *                                                                                                              # noqa: F401,F403
import numpy as np

f = Foe('stompers', 'STOMPERS', 'Left and wrong.', floor=1, size=1.4, radius=.56, height=1.45, tex=1024, pen=.0064, accent='#ff5a2a', stats=dict(hp=300, speed=2.3), stride=1.1, aim='shaftL', aimLimit=(35, 20), outline=1.1, pitch=6)
A, B = -.29, .29                                                                                                                  # x of the brave one, x of the timid one
f.bone('root', None, (0, 0, 0)); f.bone('body', 'root', (0, 0, 0))
f.bone('bootL', 'body', (A, .10, -.20)); f.bone('vampL', 'bootL', (A, .13, -.28)); f.bone('shaftL', 'vampL', (A, .40, -.14)); f.bone('head', 'shaftL', (A, .66, -.16)); f.bone('flap', 'head', (A, .76, .02)); f.bone('insole', 'bootL', (A, .13, .18)); f.bone('insole1', 'insole', (A - .05, .15, .40))
for n, s in (('laceA', -1), ('laceB', 1)): f.bone(n, 'shaftL', (A + s * .10, .60, .07)); f.bone(n + '1', n, (A + s * .23, .47, .13)); f.bone(n + '2', n + '1', (A + s * .27, .30, .13))
f.bone('bootR', 'body', (B, .08, -.18)); f.bone('vampR', 'bootR', (B, .10, -.23)); f.bone('shaftR', 'vampR', (B, .34, -.12)); f.bone('shaftR1', 'shaftR', (B, .66, -.12)); f.bone('topR', 'shaftR1', (B, 1.02, -.12)); f.bone('earA', 'topR', (B - .17, 1.24, -.12)); f.bone('earB', 'topR', (B + .17, 1.24, -.12)); f.bone('browA', 'shaftR1', (B - .11, 1.05, .06)); f.bone('browB', 'shaftR1', (B + .115, 1.05, .06))


def foot(L, W, c, bite=0., n=22):                                                                                                 # a sole seen from above, toe forward; bite = teeth of the tread
    a = np.arange(n) / n * TAU; z = np.cos(a); x = np.sin(a); w = W * (1 - .16 * np.exp(-((z + .15) / .38) ** 2)) * np.where(z > 0, 1.05, .90); r = 1 + bite * (np.arange(n) % 2 * 2 - 1); return [(xx * ww * r_, c + zz * L * r_) for xx, ww, zz, r_ in zip(np.sign(x) * np.abs(x) ** .8, w, np.sign(z) * np.abs(z) ** .9, r)]


# ---- the brave one: work boot, steel cap showing through, sole hanging open like a jaw
S = Sculpt(res=.0125, zone='hide', bone='vampL')
S.add(ell((A, .22, .06), (.205, .20, .33))).add(ell((A, .20, .24), (.215, .165, .20)), .05).add(cone((A, .22, -.16), (A, .42, -.15), .205, .185), .09)
S.add(cone((A, .44, -.145), (A, .60, -.155), .180, .195), .05, 'hide', 'shaftL').add(cone((A, .62, -.16), (A, .78, -.17), .200, .222), .04, 'hide', 'head').add(torus((A, .80, -.17), .195, .052), .025, 'collar', 'head')
S.add(ell((A, .245, .285), (.200, .135, .170), (-8, 0, 0)), .012, 'steel', 'vampL')
for s in (-1, 1): S.add(ell((A + s * .105, .635, .035), (.115, .042, .070), (14, s * 22, s * 24)), .025, 'hide', 'shaftL')         # brows: two angry folds
S.cut(box((A, 1.335, 0), (.5, .5, .8)), .012, 'collar', 'head').cut(cone((A, .52, -.17), (A, .95, -.17), .135, .172), .02, 'lining', 'head')
S.cut(box((A, -.375, 0), (.5, .5, .8)), .010, 'mouth', 'vampL').cut(ell((A, .10, .14), (.165, .105, .30)), .015, 'mouth', 'vampL')
S.disp(lambda P: .010 * np.sin(P[:, 1] * 62 + 2.2 * np.sin(P[:, 0] * 9 + 1) + 6 * P[:, 2]) * ss(.36, .42, P[:, 1]) * ss(.60, .50, P[:, 1]) * ss(.02, -.12, P[:, 2]) + .008 * (noise(P, 6, 2, 3) - .5))
f.sculpt('hideL', S, tris=2300, weights=Soft(.055), wobble=.10, maxedge=.13)
f.add('soleL', plate(foot(.42, .222, .045), .055, .014, at=(A, .098, 0), deg=(90, 0, 0)), 'welt', 'bootL', line=.9); f.add('treadL', plate(foot(.425, .225, .045, .035, 28), .075, .010, at=(A, .038, 0), deg=(90, 0, 0)), 'tread', 'bootL', line=.9)
f.add('heelL', plate(foot(.12, .19, -.24, 0, 12), .03, .008, at=(A, .016, 0), deg=(90, 0, 0)), 'tread', 'bootL', line=.7)


def nail(p, d, l=.10, k=1.): return turned([(0, -.012), (.025, 0), (.0215, l * .55), (0, l)], 5).at(p, R=look(np.asarray(d, float)))                 # noqa: E302,E704


arc = lambda W, L, c, q: (W * np.sin(q), c + L * np.cos(q))                                                                       # noqa: E731
up = [(nail((A + x, .135, z), (.10 * np.sin(i * 2.3), -1, .10), .092 + .030 * (i % 2))) for i, (x, z) in enumerate(arc(.172, .30, .115, q) for q in np.radians([-88, -58, -32, -9, 14, 38, 63, 90]))]
dn = [(nail((A + x, .110, z), (.12 * np.sin(i * 1.7), 1, .08), .080 + .034 * ((i + 1) % 2))) for i, (x, z) in enumerate(arc(.176, .315, .110, q) for q in np.radians([-76, -45, -20, 26, 50, 78]))]
f.add('nailU', same(up), 'nail', 'vampL', line=.45, contact=.05); f.add('nailD', same(dn), 'nail', 'bootL', line=.45, contact=.05)
f.add('insoleT', pipe([(A, .150, -.02), (A - .01, .165, .20), (A - .04, .175, .40), (A - .065, .125, .505), (A - .075, .060, .515)], [.105, .115, .115, .100, .055], 9, 10, flat=.20, up=(1, 0, 0)), 'insole', Chain(['bootL', 'insole', 'insole1'], (A - .08, .05, .52)), wobble=.4)
f.add('flapT', sheet(lambda u, v: np.stack([A + (u - .5) * (.17 + .12 * v) * (1 - .5 * ss(.7, 1., v)), .66 + .32 * v, .055 + .06 * v - .24 * (u - .5) ** 2 + .10 * v * v], 1), 6, 5, .022), 'collar', Chain(['head', 'flap'], (A, .98, .20)), line=.9)

# laces: hooks, three crossings above the brows, two loose ends it always steps on
RY = [.655, .715, .775]; EL = []
for i, y in enumerate(RY):
    for s in (-1, 1): p, n = S.ray((A + s * .092, y + .012 * (i % 2), 1.), (0, 0, -1)); EL.append((p + n * .004, n))
f.add('hooks', same([ring((0, 0, 0), .017, .008, 7, 4).at(deg=(90, 0, 0)).at(p, R=look(n) @ rot((90, 0, 0))) for p, n in EL]), 'brass', 'head', line=.5, contact=.5)
c = np.array([0, .004, .020]); f.add('crossing', [pipe([EL[a][0] + c * .2, (EL[a][0] + EL[b][0]) / 2 + c * (2.3 if k % 2 else 1.7), EL[b][0] + c * .2], .0125, 4, 4, cap='flat') for k, (a, b) in enumerate(((0, 1), (0, 3), (1, 2), (2, 5), (3, 4), (4, 5)))], 'lace', 'head', line=.7, contact=.6)
for n, s in (('laceA', -1), ('laceB', 1)):
    p = EL[0 if s < 0 else 1][0]; pts = [p, p + [s * .07, .035, .05], (A + s * .245, .55, .115), (A + s * .262, .40, .135), (A + s * .275, .235, .150)]
    f.add(n, pipe(pts, .0135, 6, 14, cap='flat'), 'lace', Chain([n, n + '1', n + '2'], (A + s * .275, .20, .15)), wobble=.8, line=.7); f.add(n + 'tip', turned([(0, -.055), (.010, -.05), (.0165, -.01), (.0165, .02), (0, .024)], 6).at((A + s * .277, .215, .152)), 'steel', n + '2', line=.6)
f.eye('eyeAL', (A - .098, .535, .078), .098, 'shaftL', deg=(-4, -9, 0), iris='#ffc21f', pupil=.34, irisr=.60, lid='#b3202a', lidopen=24, lidtilt=-22, both=False, glow=.25, n=16); f.eye('eyeAR', (A + .098, .535, .078), .098, 'shaftL', deg=(-4, 9, 0), iris='#ffc21f', pupil=.34, irisr=.60, lid='#b3202a', lidopen=24, lidtilt=22, both=False, glow=.25, n=16)

# ---- the timid one: a tall rain boot with weak knees
T = Sculpt(res=.0125, zone='rubber', bone='vampR')
T.add(ell((B, .18, .05), (.160, .165, .28))).add(ell((B, .175, .20), (.170, .140, .165)), .05).add(cone((B, .20, -.12), (B, .34, -.12), .160, .140), .08)
T.add(cone((B, .36, -.12), (B, .58, -.12), .136, .140), .05, 'rubber', 'shaftR').add(cone((B, .62, -.12), (B, .95, -.12), .142, .156), .04, 'rubber', 'shaftR1').add(cone((B, .98, -.12), (B, 1.27, -.12), .158, .182), .04, 'rubber', 'topR').add(torus((B, 1.285, -.12), .166, .040), .012, 'rim', 'topR').add(torus((B, 1.20, -.12), .172, .020), .010, 'rim', 'topR')
T.cut(box((B, 1.812, 0), (.5, .5, .8)), .012, 'rim', 'topR').cut(cone((B, .92, -.12), (B, 1.5, -.12), .115, .158), .015, 'lining', 'topR')
T.cut(box((B, -.405, 0), (.5, .5, .8)), .010, 'mouth', 'vampR').cut(ell((B, .085, .12), (.125, .085, .24)), .012, 'mouth', 'vampR')
T.disp(lambda P: .013 * np.sin(P[:, 1] * 50 + 1.5 * np.sin(P[:, 0] * 11)) * ss(.30, .37, P[:, 1]) * ss(.62, .50, P[:, 1]))
f.sculpt('rubberR', T, tris=1700, weights=Soft(.07), wobble=.22, maxedge=.13)
f.add('soleR', plate(foot(.345, .178, .025), .050, .012, at=(B, .070, 0), deg=(90, 0, 0)), 'white', 'bootR', line=.9); f.add('treadR', plate(foot(.35, .182, .025, .03, 26), .045, .008, at=(B, .023, 0), deg=(90, 0, 0)), 'white', 'bootR', line=.9)
f.add('teethU', teeth([(B - .128, .108, .06), (B - .112, .108, .20), (B - .06, .108, .295), (B, .108, .315), (B + .06, .108, .295), (B + .112, .108, .20), (B + .128, .108, .06)], 9, [.05, .055, .06, .075, .085, .075, .06, .055, .05], (0, -1, .04), .024, jitter=.05, sharp=False, k=6, flat=.5, shrink=.15), 'tooth', 'vampR', line=.5, contact=0)
f.add('teethD', teeth([(B - .118, .092, .10), (B - .09, .092, .22), (B, .092, .30), (B + .09, .092, .22), (B + .118, .092, .10)], 6, .045, (0, 1, .04), .024, jitter=.08, sharp=False, k=6, flat=.5, shrink=.15), 'tooth', 'bootR', line=.45, contact=0)
for n, s in (('earA', -1), ('earB', 1)): f.add(n, pipe([(B + s * .165, 1.22, -.09), (B + s * .225, 1.29, -.08), (B + s * .275, 1.24, -.08), (B + s * .272, 1.15, -.09), (B + s * .225, 1.13, -.10), (B + s * .185, 1.17, -.10)], .024, 7, 11, flat=.55), 'rim', Chain([n], (B + s * .28, 1.15, -.09)), wobble=.6, line=.8)      # pull loops, they droop like ears
f.eye('eyeBL', (B - .098, .885, .015), .112, 'shaftR1', deg=(-2, -10, 0), iris='#8a4fd8', pupil=.30, irisr=.46, lid='#17a08c', lidopen=40, lidtilt=20, both=False, glow=.25, n=16); f.eye('eyeBR', (B + .102, .905, .015), .096, 'shaftR1', deg=(-2, 10, 0), iris='#8a4fd8', pupil=.30, irisr=.46, lid='#17a08c', lidopen=40, lidtilt=-20, both=False, glow=.25, n=16)
for n in ('eyeAL', 'eyeAR', 'eyeBL', 'eyeBR'): f.get(n).contact = 0
f.add('browA', pipe([(B - .185, 1.005, .055), (B - .125, 1.055, .085), (B - .045, 1.100, .070)], [.014, .024, .015], 5, 5), 'brow', 'browA', line=.6); f.add('browB', pipe([(B + .185, 1.010, .055), (B + .130, 1.058, .080), (B + .050, 1.095, .070)], [.013, .022, .014], 5, 5), 'brow', 'browB', line=.6)

# ---- colors
f.coat('hide', '#e23a26', shade='#74123a', hi='#ffa27e', scuff=.7, grime=.5, shine=.12); f.coat('collar', '#8a1a34', shade='#3c0a26', hi='#e8606a', scuff=.5); f.coat('steel', '#cdd3e2', shade='#5f6285', shine=.35, scuff=.7, grime=.4); f.coat('welt', '#ffc83a', shade='#b45a1a', scuff=.7, grime=.5); f.coat('tread', '#4a3658', shade='#1f1430', hi='#8d78a8', scuff=.5, grime=.5)
f.coat('mouth', '#5a0f3a', shade='#26061c', light=0, crease=0, scuff=0, grime=0); f.coat('nail', '#fffbe8', shade='#c8bce0', shine=.5, scuff=0, grime=0, ao=.04, crease=0, light=.2, glow=.30); f.coat('insole', '#8fe0c0', shade='#2f8a86', light=.4, scuff=0, grime=0); f.coat('lining', '#ff3f8e', shade='#a3146a', glow=.35, light=0, crease=0, ao=.55, scuff=0, grime=0); f.coat('brass', '#ffd75a', shade='#a8641c', shine=.7); f.coat('lace', '#fff0c8', shade='#d09a78', scuff=0, grime=.1, ao=.25, crease=0)
f.coat('rubber', '#22c4a6', shade='#0f5f7a', hi='#c8fff0', shine=.22, scuff=.15, grime=.6); f.coat('rim', '#fff3d6', shade='#b79aa0', shine=.2, scuff=.2); f.coat('white', '#fff3d6', shade='#b08c94', scuff=.3, grime=.9); f.coat('tooth', '#fffdf4', shade='#e8dcf0', glow=.45, shine=.3, light=0, scuff=0, grime=0, ao=.03, crease=0); f.coat('brow', '#0f5f7a', shade='#0a2f4a', light=0, scuff=0)
for a, c, sh in (('A', '#a81c30', '#5a0c2a'), ('B', '#17a08c', '#0c5468')):
    for q in 'LR': f.coat('lid' + a + q, c, shade=sh, ao=0, crease=0, light=.35, shine=.25, scuff=0, grime=0); e = f.coats_['eye' + a + q]; e.ao = 0; e.crease = 0; e.light = 0; e.dots = 0; e.shine = .3


@f.over
def print_(t):
    P = t.P; h = t.at('hide'); q = P - [A, 0, 0]
    # double seams: where the shaft meets the foot, the back stay, and round the cap
    for d in (0, .017): t.stitch([(A + s * x, y, z) for s, x, y, z in ((-1, .13, .36 - d, .19), (-1, .19, .27 - d, .10), (-1, .21, .25 - d, -.02), (-1, .21, .33 - d, -.14), (-1, .20, .42 - d, -.20))], color='#ffd75a', w=.0042, on='hide'); t.stitch([(A + s * x, y, z) for s, x, y, z in ((1, .13, .36 - d, .19), (1, .19, .27 - d, .10), (1, .21, .25 - d, -.02), (1, .21, .33 - d, -.14), (1, .20, .42 - d, -.20))], color='#ffd75a', w=.0042, on='hide')
    for x in (-.055, .055): t.stitch([(A + x, .20, -.36), (A + x, .40, -.33), (A + x, .58, -.35), (A + x, .74, -.38)], color='#ffd75a', w=.0042, on='hide')
    st = t.at('steel'); t.fill(st * t.edge(np.abs(np.linalg.norm((P - [A + .07, .34, .36]) * (1, 1.6, 1), axis=1) - .040) - .004), '#8a8fae')      # a dent in the cap
    for a, b, w in (((-.10, .33, .38), (-.02, .27, .45), .0045), ((-.07, .345, .36), (-.01, .305, .42), .003), ((.04, .24, .45), (.12, .27, .40), .0035)): t.stroke([(A + a[0], a[1], a[2]), (A + b[0], b[1], b[2])], [w * .4, w, w * .4], '#ffffff', on='steel')
    t.stitch([(A + .235 * np.sin(a), .112, .045 + .44 * np.cos(a)) for a in np.linspace(-2.9, 2.9, 40)], color='#fff6d8', w=.0045, on='welt')

    def plaster(cv):
        for a in (40, -40):
            with cv.at((0, 0), 1, a): cv.shape([(-42, -11), (-46, 0), (-42, 11), (42, 11), (46, 0), (42, -11)], '#ffc9a0', 2.4, tone='#d87a5a', depth=.35); [cv.put(cv.mask(ellipse((x, y), 1.8)), '#b85a48') for x in (-32, -26, 26, 32) for y in (-4, 4)]
        cv.put(cv.mask(ellipse((0, 0), 10, 10)), '#ffe4c8')
    t.decal((A - .20, .70, -.10), (-.95, 0, .3), .17, plaster, on='hide')

    def bomb(cv):                                                                                                                 # a tattoo: a skull that is a boot print
        cv.put(cv.mask(ellipse((0, 0), 40, 40)), '#74123a'); cv.put(cv.mask(ellipse((0, 0), 35, 35)), '#ffc83a'); cv.shape([(-10, -30), (-16, -8), (-14, 14), (-6, 28), (8, 28), (15, 12), (10, -8), (12, -30)], '#74123a', 0); [cv.put(cv.mask(ellipse((0, y), 9, 2.6)), '#ffc83a') for y in (20, 11, 2, -7)]
    t.decal((A + .20, .52, -.18), (.96, 0, .15), .20, bomb, on='hide')
    # the insole: perforated, worn at the ball of the foot
    i = t.at('insole'); gx, gz = P[:, 0] / .030, P[:, 2] / .030; r = np.hypot(gx - np.round(gx), gz - np.round(gz)) * .030; t.fill(i * t.edge(r - .0068) * (P[:, 2] > .1), '#1f6f74'); t.stroke([(A - .01, .19, .15), (A - .035, .20, .36), (A - .06, .16, .49)], .005, '#1f6f74', on='insole')
    for name, at, R, r, flat, *_ in t.foe.eyes: L = (P - at) @ R / (1, 1, flat * 1.04); t.fill(t.at('hide', 'rubber') * t.edge(np.linalg.norm(L, axis=1) - r * 1.10 - .0075), INK)      # sockets
    # rain boot: daisies, a tube patch at the knee, a glossy window
    rng = np.random.default_rng(5)
    for a, y, s in ((-62, .66, .17), (66, .74, .18), (150, .60, .19), (-150, .84, .20), (110, 1.08, .17), (-100, 1.04, .18), (180, 1.12, .16), (20, .56, .13), (-20, 1.12, .12), (-120, .46, .14), (118, .44, .13), (35, 1.13, .11)):
        a = np.radians(a); n = np.array([np.sin(a), 0, np.cos(a)]); turn = rng.uniform(0, 72)

        def daisy(cv, turn=turn):
            for k in range(6):
                with cv.at((0, 0), 1, turn + 60 * k): cv.shape([(-9, 10), (-14, 30), (0, 43), (14, 30), (9, 10)], '#fff8e4', 2.6)
            cv.put(cv.mask(ellipse((0, 0), 15.5)), INK); cv.put(cv.mask(ellipse((0, 0), 13)), '#ffc21f'); cv.put(cv.mask(ellipse((-4, 4), 4)), '#fff0a0')
        t.decal(np.array([B, y, -.12]) + n * .15, n, s, daisy, on='rubber')
    t.decal((B + .10, .26, .16), (.6, .7, .3), .15, lambda cv: (cv.shape([(-40, -26), (-44, 0), (-38, 26), (38, 28), (44, 2), (40, -26)], '#ff8a2a', 3, tone='#b3401a', depth=.4), [cv.brush([(x, -14), (x + 6, 14)], 3.4, '#ffe0a8') for x in (-22, -4, 14)]), on='rubber')
    t.stroke([(B - .085, .50, .02), (B - .09, .60, .02), (B - .088, .70, .02)], [.004, .012, .004], '#e8fff8', on='rubber'); t.stroke([(B - .11, .27, .13), (B - .10, .24, .22), (B - .07, .235, .30)], [.003, .010, .004], '#e8fff8', on='rubber')


# ---- moves. The stance: the brave one half a step ahead with its mouth ajar, the timid one tucked in behind
f.stance = 'bootL z.10 ry-6; vampL rx-13; bootR z-.16 ry-10; vampR rx-9'
SW = [(['laceA', 'laceA1', 'laceA2', 'laceB', 'laceB1', 'laceB2'], 2.0, .22, .9), (['flap', 'earA', 'earB'], 3., .25), (['insole', 'insole1'], 2.6, .3)]
def brows(p, k): p.move('browA', y=.045 * k).move('browB', y=.045 * k).rot('browA', 0, 0, 14 * k).rot('browB', 0, 0, -14 * k)                                # noqa: E302,E704
def shake(p, t, a=1.): p.rot('shaftR', 0, 0, 1.6 * a * np.sin(t * 47)).rot('shaftR1', 0, 0, -2.6 * a * np.sin(t * 47 + .6)).rot('vampR', -2.2 * a * (np.sin(t * 58) > 0))                 # noqa: E302,E704


def idle(p, t, u):
    tap = sum(bump(u, a, a + .09) for a in (.10, .21, .32)); p.rot('bootL', -13 * tap).rot('vampL', 5 * tap - 3 * wave(u, 1)).squash('shaftL', 1 + .03 * wave(u, 1, .1)).rot('shaftL', 3 * wave(u, 1, .2), 5 * wave(u, 1), 2 * wave(u, 1, .4)).rot('head', -4 * wave(u, 1, .3))
    pk = ramp(u, .45, .58) * ramp(u, .95, .82); p.rot('shaftR', 4 - 4 * pk, 0, 5 + 9 * pk).rot('shaftR1', 8 * (1 - pk), -12 * pk, 4 + 8 * pk).rot('topR', 6 * (1 - pk), 0, 5 * pk).squash('shaftR', .90 + .12 * pk); shake(p, t, 1 - .6 * pk); brows(p, .6 * pk)
    for b in ('lidAL', 'lidAR'): p.rot(b, 70 * bump(u, .62, .70))
    for b in ('lidBL', 'lidBR'): p.rot(b, 60 * bump(u, .40, .47) - 14 * pk)
    for b in ('eyeBL', 'eyeBR'): p.rot(b, 0, -16 * pk + 10)


f.clip('idle', 2.4, loop=True, fn=idle, follow=SW)


def run(p, t, u):                                                                                                                 # hop, hop: the brave one stamps, the timid one scurries and lifts its hem
    for b, ph, lift, v in (('L', 0., .20, 1), ('R', .5, .28, 0)):
        z, y, on = stride(u, 1.1, lift, .42, ph); w = (u + ph) % 1; air = 0 if on else np.sin(np.pi * (w - .42) / .58); p.move('boot' + b, z=z, y=y); p.rot('boot' + b, 0 if on else 26 * np.sin(TAU * (w - .42) / .58), 0, 0); p.rot('vamp' + b, (-16 if v else -10) * air - 6 * bump(w, 0, .12)); p.squash('shaft' + b, 1 - .16 * bump(w, -.02, .30) + .10 * air); p.rot('shaft' + b, 10 - 14 * air, 0, 0)
    p.rot('head', 6 * wave(u, 1, .1)); p.rot('shaftR1', 8 + 8 * wave(u, 1, .4), 0, 4); p.rot('topR', 10 * wave(u, 1, .3)); [p.rot(b, -12) for b in ('lidBL', 'lidBR')]


f.clip('move', .55, loop=True, fn=run, events=[(.01, 'step'), (.28, 'step')], follow=SW)


def spawn(p, t, u):                                                                                                               # the brave one drops in; the timid one is still falling, and would like to go back up
    a = key(t, (0, 1.9), (.24, 0, 'in'), (.34, .10, 'out'), (.44, 0, 'in')); b = key(t, (0, 2.6), (.34, 1.5, 'lin'), (.62, 0, 'in'), (.72, .12, 'out'), (.84, 0, 'in')); p.move('bootL', y=a); p.move('bootR', y=b); p.squash('shaftL', 1 + .16 * (t < .22) - .42 * bump(t, .20, .42)); p.squash('head', 1 - .25 * bump(t, .20, .42)); p.rot('vampL', -20 * ramp(t, .0, .1) * (t < .24) - 26 * bump(t, .30, .62))
    p.squash('shaftR', 1 + .20 * (t < .60) - .46 * bump(t, .58, .82)); p.rot('bootR', 18 * np.sin(t * 16) * ramp(t, .62, .5)); p.rot('vampR', -26 * (t < .60)); p.rot('shaftL', 0, 26 * bump(t, .40, .74) if t < .74 else 0, 0); [p.rot(q, -30 * ramp(t, .7, .5)) for q in ('lidBL', 'lidBR')]; shake(p, t, ramp(t, .8, 1.) * 1.)


f.clip('spawn', 1.15, fn=spawn, events=[(.24, 'land'), (.62, 'land')], follow=SW)
f.clip('hurt', .25, fn=lambda p, t, u: (p.rot('shaftL', -20 * bump(u, 0, 1), 0, 8 * bump(u, 0, 1)), p.rot('vampL', -18 * bump(u, 0, 1)), p.squash('head', 1 - .18 * bump(u, 0, .8)), p.squash('shaftR', 1 - .34 * bump(u, 0, 1)), p.rot('shaftR', 10, 0, 5), p.rot('shaftR1', 8, 0, 4), [p.rot(q, 66 * bump(u, 0, 1)) for q in ('lidAL', 'lidAR', 'lidBL', 'lidBR')]), follow=SW[:1])


def stun(p, t, u):                                                                                                                # stood on their own laces: heads circle, they hold each other up
    p.add('bootL ry16 z-.04; bootR ry-22 z.08; vampL rx-10; insole ry-16'); p.rot('bootL', 0, 0, -6 + 4 * wave(u, 1)); p.rot('bootR', 0, 0, 7 + 4 * wave(u, 1)); p.rot('shaftL', 10 * wave(u, 1), 0, -8 + 10 * wave(u, 1, .25)); p.rot('head', 12 * wave(u, 1, .9), 0, 12 * wave(u, 1, .15)); p.rot('shaftR', 8 * wave(u, 1, .5), 0, 10 + 7 * wave(u, 1, .75)); p.rot('shaftR1', 14 * wave(u, 1, .4), 0, 6 + 12 * wave(u, 1, .65)); p.rot('topR', 16 * wave(u, 1, .3), 0, 16 * wave(u, 1, .55))
    for i, b in enumerate(('eyeAL', 'eyeAR', 'eyeBL', 'eyeBR')): p.rot(b, 30 * wave(u, 2, i * .25), 30 * wave(u, 2, i * .25 + .25)); p.rot(b.replace('eye', 'lid'), (30, 6, -6, 26)[i])


f.clip('stun', 1.6, loop=True, fn=stun, follow=SW)


def taunt(p, t, u):                                                                                                               # the brave one stamps three times and barks; the timid one ducks at every stamp, then nods along
    for k in (.12, .46, .80): a = bump(t, k, k + .24); h = bump(t, k + .20, k + .34); p.rot('bootL', -30 * a); p.move('bootL', y=.05 * a); p.rot('vampL', -20 * h); p.squash('shaftL', 1 - .16 * h); p.squash('shaftR', 1 - .34 * h); [p.rot(q, 70 * h) for q in ('lidBL', 'lidBR')]
    p.rot('shaftL', 8 * ramp(t, 0, .1) * ramp(t, 1.4, 1.2)); g = ramp(t, 1.05, 1.12) * ramp(t, 1.4, 1.3); p.rot('topR', 16 * g * np.sin(t * 30)); p.rot('shaftR', 4, 0, 5); p.rot('shaftR1', 8, 0, 4); shake(p, t, 1 - g)


f.clip('taunt', 1.4, fn=taunt, events=[(.34, 'step'), (.68, 'step'), (1.02, 'step')], follow=SW)


def die(p, t, u):                                                                                                                 # the brave one salutes and keels over forward; the timid one sees it, faints straight backward
    a = key(t, (.18, 0), (.52, 1, 'in'), (.60, .93, 'out'), (.68, 1, 'in')); b = key(t, (.50, 0), (.92, 1, 'in'), (1.0, .95, 'out'), (1.08, 1, 'in')); p.rot('shaftL', key(t, (0, 0), (.12, -26, 'out'), (.40, 0, 'ease'))); p.rot('bootL', 0, -20 * a, 86 * a); p.move('bootL', x=-.10 * a, y=.12 * a); p.rot('vampL', key(t, (0, 0), (.12, -20, 'out'), (.5, 0), (.62, -26, 'out'), (1.3, -20)))
    p.rot('bootR', -60 * b, 14 * b, 0); p.move('bootR', y=.10 * b, z=-.02 * b); p.squash('shaftR', 1 + .10 * bump(t, .40, .70)); p.rot('vampR', -18 * ramp(t, .4, .5)); p.rot('shaftR1', -2 * b); [p.rot(q, 95 * ramp(t, .56, .66)) for q in ('lidAL', 'lidAR')]; [p.rot(q, -26 * bump(t, .38, .75) + 95 * ramp(t, .92, 1.0)) for q in ('lidBL', 'lidBR')]


f.clip('die', 1.35, fn=die, events=[(.52, 'fall'), (.92, 'fall')], follow=SW)


def crouch(p, k, t=0., tr=0.):
    p.squash('shaftL', 1 - .34 * k); p.rot('vampL', 9 * k + 1.5 * tr * np.sin(t * 60)); p.rot('shaftL', 12 * k); p.rot('head', -16 * k); p.squash('shaftR', 1 - .40 * k); p.rot('shaftR', 12 * k, 0, 0); p.rot('shaftR1', -10 * k, 0, 0); p.rot('topR', -8 * k, 20 * tr * np.sin(t * 22), 0); p.rot('flap', -20 * k)
    for q, g in (('AL', .34), ('AR', .34), ('BL', .40), ('BR', .40)): e = 1 / np.sqrt(max(.3, 1 - g * k)); y = 1 / max(.3, 1 - g * k); p.size('eye' + q, 1.06 / e, y / 1.12, 1 / e); p.size('lid' + q, 1.06 / e, y / 1.12, 1 / e)                 # the eyes stay round while the leather folds
    [p.rot(q, -14 * k) for q in ('lidBL', 'lidBR')]; [p.rot(q, 14 * k) for q in ('lidAL', 'lidAR')]; [p.rot(q, -14 * k) for q in ('eyeAL', 'eyeAR', 'eyeBL', 'eyeBR')]; brows(p, .7 * k); p.move('bootL', z=-.06 * k); p.move('bootR', z=.10 * k)


f.clip('tell_stomp', .8, fn=lambda p, t, u: crouch(p, key(t, (0, 0), (.14, -.30, 'ease'), (.42, 1.06, 'back'), (.8, 1.)), t, ramp(t, .42, .5) * ramp(t, .78, .70)), follow=SW)


def stomp(p, t, u):                                                                                                               # up 1.6 m together, flat down together: that is the ring
    k = key(t, (0, 1), (.07, 0, 'out'), (.70, 0), (.78, 1.2, 'snap'), (.98, -.12, 'ease'), (1.12, 0, 'ease'), (1.3, 0)); crouch(p, k); x = np.clip((t - .05) / .70, 0, 1); y = 1.6 * 4 * x * (1 - x); p.move('body', y=y); s = bump(t, .05, .45); d = ramp(t, .50, .70) * (t < .76)
    p.squash('shaftL', 1 + .22 * s + .12 * d); p.squash('shaftR', 1 + .26 * s + .10 * d); p.squash('shaftR1', 1 + .12 * s); p.rot('bootL', 24 * s - 16 * d); p.rot('bootR', 30 * s - 14 * d, 0, 10 * s); p.rot('vampL', -26 * s - 30 * d); p.rot('vampR', -24 * s - 22 * d); [p.rot(q, -30 * (s + d)) for q in ('lidBL', 'lidBR')]


f.clip('do_stomp', 1.3, fn=stomp, events=[(.05, 'step'), (.75, 'strike'), (.76, 'land')], follow=SW)
BACK = 'bootL z-.50 y.46 rx58 x-.04 rz-10; vampL rx-16; shaftL rx10; head rx-8; lidA* rx14; bootR z.10 x.02 ry-26; shaftR rx-6 rz8 q.9; shaftR1 rx-10 ry-14; topR rx-12; lidB* rx92; browA y-.03 rz-10; browB y-.03 rz10'
f.clip('tell_kick', .65, keys={0: 'root y0', .12: ('bootL z.05; vampL rx6; shaftL rx8; bootR ry-6', 'ease'), .42: (BACK, 'back'), .65: BACK}, fn=lambda p, t, u: p.rot('bootL', 3 * np.sin(t * 60) * ramp(t, .42, .48) * ramp(t, .64, .56)), follow=SW)
HIT = 'bootL z.95 y.62 rx-52 x.10; vampL rx-34; shaftL rx-14 q1.12; head rx-10; lidA* rx-6; bootR z.02 ry-16; shaftR rx8 q.86; shaftR1 rx10; lidB* rx92; browA y-.04 rz-10; browB y-.04 rz10'
f.clip('do_kick', .85, keys={0: BACK, .13: (HIT, 'snap'), .24: ('bootL z.88 y.60 rx-46 x.10; vampL rx10; shaftL rx-8; bootR ry-16; shaftR q.84; lidB* rx92; browA y-.04 rz-10; browB y-.04 rz10', 'ease'), .44: ('bootL z.30 y.26 rx-10; vampL rx-10; bootR ry-6; shaftR q.95; lidB* rx10', 'ease'), .56: ('bootL z.04 y0; shaftL q.78; vampL rx6', 'in'), .72: ('shaftL q1.06', 'ease'), .85: 'root y0'}, events=[(.12, 'strike'), (.56, 'land')], follow=SW)

f.hit('vampL', 'box', (.48, .46, .94), (0, .06, .32)); f.hit('shaftL', 'sphere', .25, (0, .12, .02)); f.hit('head', 'sphere', .25, (0, .15, .02), 'weak'); f.hit('vampR', 'box', (.39, .38, .76), (0, .06, .24)); f.hit('shaftR', 'capsule', (.18, .50), (0, .20, 0)); f.hit('shaftR1', 'sphere', .24, (0, .24, .06)); f.hit('topR', 'sphere', .24, (0, .23, 0), 'weak')
f.point('mouth', 'vampL', (A, .14, .42), model=True); f.point('bootL', 'bootL', (A, .04, .10), model=True); f.point('bootR', 'bootR', (B, .04, .08), model=True); f.point('topL', 'head', (A, .84, -.17), model=True); f.point('topR', 'topR', (B, 1.30, -.12), model=True)

if __name__ == '__main__': f.main()

"""SUCKER: a canister vacuum cleaner that is quite sure it is an elephant. Pressure gauges for eyes, paper filters for ears, crevice tools for tusks, a plug for a tail, and on its back the bag with everything it ever regretted.
The tell: the ears fold out like two parasols and the trunk goes up over the head with the nozzle wide open. The bag (hot pink) is the weak spot; it swells with all it swallows."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))                                   # noqa: E401,E702
from foekit import *                                                                                                              # noqa: F401,F403
from _f1b import *                                                                                                                # noqa: F401,F403
import numpy as np

f = Foe('sucker', 'SUCKER', 'It never forgets. It keeps everything in the bag.', floor=1, size=2.2, radius=.99, height=2.2, tex=2048, pen=.0115, accent='#ff3f8e', stats=dict(hp=600, speed=1.), stride=1.1, aim='head', aimLimit=(25, 15), outline=1.35, pitch=8)
f.bone('root', None, (0, 0, 0)); f.bone('body', 'root', (0, .95, -.20)); f.bone('head', 'body', (0, 1.18, .42)); f.bone('jaw', 'head', (0, .98, .62)); f.bone('bag', 'body', (0, 1.38, -.25)); f.bone('bag1', 'bag', (0, 1.72, -.42)); f.bone('bagtop', 'bag1', (0, 2.00, -.70))
LEGS = {'FL': (-.36, .22), 'FR': (.36, .22), 'BL': (-.38, -.66), 'BR': (.38, -.66)}
for k, (x, z) in LEGS.items(): f.bone('foot' + k, 'root', (x, .10, z))
f.bone('earL', 'head', (-.36, 1.36, .44)); f.bone('earR', 'head', (.36, 1.36, .44)); f.bone('tail', 'body', (0, 1.02, -1.04)); f.bone('tail1', 'tail', (0, .80, -1.18)); f.bone('tail2', 'tail1', (0, .50, -1.24))
HB = curve([(0, 1.10, .90), (0, 1.05, 1.14), (0, .80, 1.29), (0, .52, 1.27), (0, .35, 1.36), (0, .34, 1.54)], 9); HOSE = ['hose%d' % i for i in range(8)]
for i in range(8): f.bone(HOSE[i], 'head' if i == 0 else HOSE[i - 1], HB[i])
f.bone('nozzle', 'hose7', HB[8]); LH = np.linalg.norm(np.diff(HB, axis=0), axis=1).sum()

# ---- body: an enamel canister with a chrome waist
S = Sculpt(res=.021, zone='blue', bone='body')
S.add(ell((0, .98, -.24), (.56, .52, .74))).add(ell((0, .93, -.62), (.52, .47, .42)), .10).add(ell((0, .86, .10), (.47, .42, .42)), .08).pair(ell((-.34, .74, .20), (.20, .22, .22)), .08).pair(ell((-.36, .74, -.62), (.21, .23, .24)), .08)
for z in (-.66, .10): S.groove(plane((0, 0, 1), z), .016, .013)
f.sculpt('body', S, tris=1500, weights='body', dens=.9, contact=.45)
WAIST = lambda a, y: 1.0                                                                                                           # noqa: E731
f.add('band', pipe([(np.sin(a) * .575, .985 + np.cos(a) * .530, -.27) for a in np.linspace(0, TAU, 25)[:-1]], .030, 5, 24, closed=True, flat=1.9, up=(0, 0, 1)), 'chrome', 'body', line=.9)
f.add('vent', turned([(0, -.06), (.27, -.05), (.30, -.01), (.285, .035), (.235, .045), (.215, .020), (0, .030)], 18, zones=['chrome'] * 5 + ['grill']).at((0, .97, -1.055), R=look((0, .06, -1))), 'chrome', 'body', line=.9)
for k in ('FL', 'BL'):
    x, z = LEGS[k]; sx = x * .88; n = 10; rr = [(.205 if i % 2 else .168) - .003 * i for i in range(n)]
    f.add('leg' + k, pipe([(sx, .74, z), (sx, .62, z), (x, .36, z), (x, .17, z)], rr, 11, n, cap='flat'), 'rubber', lambda V, b='foot' + k: {'body': ss(.20, .62, V[:, 1]), b: 1 - ss(.20, .62, V[:, 1])}, line=.9, dens=.8, contact=.3)
    f.add('shoe' + k, turned([(0, 0), (.225, .0), (.245, .035), (.235, .10), (.195, .175), (.14, .19), (0, .19)], 14).at((x, 0, z)), 'blue', 'foot' + k, line=1.)
    f.add('toes' + k, same([globe((x + np.sin(np.radians(a)) * .218, .070, z + np.cos(np.radians(a)) * .218), (.055, .060, .045), 7, 5, (0, a, 0)) for a in (-44, 0, 44)]), 'chrome', 'foot' + k, line=.8); f.mirror('leg' + k, 'shoe' + k, 'toes' + k)

# ---- the bag: swollen cloth, patches, a neck tied with cord
B = Sculpt(res=.019, zone='bag', bone='bag')
B.add(ell((0, 1.60, -.30), (.42, .30, .52), (-8, 0, 0))).add(ell((.03, 1.80, -.44), (.36, .30, .42), (-20, 0, 0)), .12).add(ball((-.17, 1.70, -.08), .20), .09).add(ball((.20, 1.62, -.62), .22), .10).add(cone((0, 1.90, -.62), (0, 2.06, -.80), .16, .055), .08).add(ball((-.27, 1.86, -.44), .13), .05).add(ball((.24, 1.90, -.30), .12), .05).add(ell((.12, 1.98, -.52), (.10, .12, .16)), .05).add(ell((-.30, 1.60, -.62), (.12, .16, .12)), .05)
B.disp(lambda P: .018 * np.sin(np.arctan2(P[:, 0], P[:, 1] - 1.55) * 9 + 2.5 * noise(P, 3., 2, 4)) * (ss(1.75, 2.02, P[:, 1]) * 1.2 + ss(1.52, 1.40, P[:, 1])))
f.sculpt('bag', B, tris=1500, weights=lambda V: (lambda h: {'bag': 1 - h, 'bag1': h * (1 - ss(1.92, 2.04, V[:, 1])), 'bagtop': h * ss(1.92, 2.04, V[:, 1])})(ss(1.50, 1.80, V[:, 1])), wobble=lambda V: .5 * ss(1.45, 1.8, V[:, 1]), maxedge=.24)
AX = V3(0, .66, -.75) / np.linalg.norm((.66, .75)); RX = look(AX); f.add('cord', merge(*[ring((0, 0, 0), .070, .024, 11, 5).at(V3(0, 2.06, -.80) + AX * o, R=RX) for o in (-.018, .022)]), 'rope', 'bagtop', line=.8)
f.add('frill', turned([(.055, -.03), (.060, .04), (.110, .12), (.190, .20), (.200, .215), (.165, .205), (.085, .13), (0, .08)], 20, shape=lambda a, y: 1 + .24 * np.cos(a * 5 + .4) * ss(.03, .18, y), zones=['bag'] * 4 + ['bagin'] * 3).at((0, 2.06, -.80), R=RX), 'bag', 'bagtop', line=.9, wobble=.6)
f.add('collar', pipe([(np.sin(a) * .39, 1.415 + .10 * np.cos(a) * -.35, -.26 + np.cos(a) * .47) for a in np.linspace(0, TAU, 21)[:-1]], .036, 5, 20, closed=True), 'chrome', 'body', line=.9)

# ---- the head
H = Sculpt(res=.0165, zone='blue', bone='head')
H.add(ell((0, 1.24, .52), (.43, .40, .40))).add(ell((0, 1.10, .68), (.33, .25, .26)), .08).pair(ell((-.27, 1.05, .66), (.16, .15, .18)), .07).pair(ell((-.215, 1.565, .72), (.170, .045, .10), (22, -18, -16)), .035).add(cone((0, 1.12, .84), (0, 1.095, .955), .165, .140), .03, 'chrome')
H.pair(cyl((-.250, 1.360, .775), .160, .20, .025, (90, -8, 0)), .02, 'chrome')
H.add(ell((0, .845, .705), (.215, .070, .215), (6, 0, 0)), .0, 'blue', 'jaw').cut(box((0, .925, .80), (.205, .030, .20), .02, (4, 0, 0)), .012, 'maw', 'head')
f.sculpt('head', H, tris=1750, weights=Soft(.03), dens=1.35)
f.eye('eyeL', (-.263, 1.361, .822), .140, 'head', deg=(0, -8, 0), flat=.80, white='#fff3d0', iris='#ff6a1f', pupil=.26, irisr=.31, lid='#c3aaff', lidopen=14, low='#8a68d8', lowopen=46, lidtilt=-12, glow=.35, dens=1.5, n=14)
f.bone('needleL', 'eyeL', (-.266, 1.361, .948)); f.bone('needleR', 'eyeR', (.266, 1.361, .948)); f.add('needleL', horn((-.268, 1.338, .950), (-.268, 1.462, .915), .020, n=4, rows=3, flat=.5, power=.6), 'red', 'needleL', line=.6, contact=0); f.mirror('needleL')
f.add('lamp', turned([(0, -.05), (.085, -.05), (.100, .0), (.092, .035), (.075, .030), (.055, .055), (0, .070)], 12, zones=['chrome'] * 4 + ['lamp'] * 2).at((0, 1.625, .715), R=look((0, .42, 1))), 'chrome', 'head', line=.8)
f.add('handle', pipe([(0, 1.56, .22), (0, 1.74, .26), (0, 1.815, .40), (0, 1.76, .56), (0, 1.62, .60)], [.030, .036, .042, .036, .030], 6, 13, cap='flat'), 'chrome', 'head', line=.9)
f.add('tuskL', horn((-.200, 1.00, .78), (-.375, 1.115, 1.37), .076, (-.065, -.150, .03), 8, 9, 1., .55), 'ivory', 'head', line=.9, dens=1.1); f.mirror('tuskL')
f.add('tuskcapL', pipe([(-.170, 1.035, .755), (-.215, .982, .830)], .092, 9, 2, cap='flat'), 'chrome', 'head', line=.8); f.mirror('tuskcapL')
f.add('teeth', teeth([(-.125, .905, .845), (0, .895, .905), (.125, .905, .845)], 4, .055, (0, 1, .1), .026, jitter=.15, sharp=False, k=5, flat=.7, shrink=.1, gap=.02), 'ivory', 'jaw', line=.7, contact=.5)


# ---- ears: pleated filters
def ear(u, v):
    a = u * TAU; R = .43 * (1 + .10 * np.cos(a - .55) - .06 * np.cos(2 * a) + .06 * np.sin(a)); i = np.round(u * 40).astype(int); r = .055 + (R - .055) * v; return np.stack([np.sin(a) * -r - .40, np.cos(a) * r - .02, (.030 + .012 * v) * (1 - 2 * (i % 2)) * v ** .5 + .05 * v ** 2], -1)


EM = lambda m: m.at((-.36, 1.37, .43), (0, -34, 0))                                                                                 # noqa: E731
f.add('earL', EM(sheet(ear, 40, 2, .014, close_u=True, zones=('paper', 'paper'))), 'paper', 'earL', line=.6, dens=.9, wobble=.15, contact=.4); q = np.array([ear(np.array([k / 20.]), np.array([1.]))[0] * (1, 1, 0) + (0, 0, .05) for k in range(20)])
f.add('rimL', EM(pipe(q, .024, 5, 20, closed=True)), 'red', 'earL', line=.8); f.add('hubL', EM(merge(turned([(0, -.05), (.085, -.05), (.095, 0), (.070, .055), (0, .065)], 10).at((-.40, -.02, 0), (90, 0, 0)), pipe([(-.40, -.02, -.02), (-.18, -.03, -.03), (.06, -.03, .0)], [.040, .045, .055], 6, 4, cap='flat'))), 'chrome', 'earL', line=.8); f.mirror('earL', 'rimL', 'hubL')

# ---- trunk and nozzle
nr = 45; f.add('hose', pipe(HB, [(.108 if i % 2 else .080) * (1 - .16 * i / nr) for i in range(nr)], 12, nr, cap='flat', smooth=True), 'hose', Chain(HOSE, HB[8], .9), line=.8, contact=.5, dens=.9)
D = HB[8] - HB[7]; D = D / np.linalg.norm(D); NM = lambda m: m.at(HB[8], R=np.stack([(1, 0, 0), np.cross(D, (1, 0, 0)), D], 1))                                                                                            # noqa: E731
f.add('snout', NM(pipe([(0, 0, -.05), (0, 0, .05), (0, .0, .13), (0, .0, .22), (0, 0, .28)], [.088, .098, .100, .118, .128], 14, 7, flat=[1., 1.05, 1.7, 2.35, 2.45], cap='flat')), 'blue', 'nozzle', line=1., dens=1.2)
E = [(np.cos(a) * .315, np.sin(a) * .128, .285) for a in np.linspace(0, TAU, 19)[:-1]]; f.add('lip', NM(pipe(E, .034, 6, 18, closed=True)), 'red', 'nozzle', line=.9, dens=1.1); f.add('gullet', NM(plate([(x * .97, y * .97) for x, y, z in E], .02, .004).at((0, 0, .290))), 'gullet', 'nozzle', line=.3)
br = [(np.cos(a) * .300, np.sin(a) * .118, np.cos(a), np.sin(a)) for a in np.radians([200, 218, 236, 253, 270, 287, 304, 322, 340, 20, 40, 60, 80, 100, 120, 140, 160])]; f.add('bristle', NM(merge(*[horn((x, y, .285), (x + cx * .012, y + sy * .025, .385 + .02 * (i % 2)), .024, (0, sy * .012, 0), 4, 3, .7) for i, (x, y, cx, sy) in enumerate(br)])), 'ivory', 'nozzle', line=.6)

# ---- tail: the cord
f.add('tailcord', pipe([(0, 1.02, -1.02), (0, .97, -1.15), (0, .74, -1.20), (0, .50, -1.24), (0, .36, -1.28)], .024, 5, 13, cap='flat'), 'cordz', Chain(['tail', 'tail1', 'tail2'], (0, .36, -1.28), .9), line=.7)
f.add('plug', merge(turned([(0, 0), (.030, .0), (.062, -.05), (.066, -.11), (.050, -.14), (0, -.14)], 8).at((0, .38, -1.28)), rounded((.016, .075, .030), .004, at=(-.030, .205, -1.28)), rounded((.016, .075, .030), .004, at=(.030, .205, -1.28))), 'red', 'tail2', line=.8)

# ---- colors
f.coat('blue', '#a88cf0', shade='#4a2a92', hi='#e6dcff', rim='#c0a8ff', shine=.14, scuff=.55, grime=.35); f.coat('chrome', '#dfe5ee', shade='#5d6a92', shine=.75, scuff=.2, grime=.15); f.coat('grill', '#2a1c3c', shade='#140a20', scuff=0, light=.2); f.coat('rubber', '#4a3a66', shade='#20142e', hi='#9a86c8', shine=.10, scuff=.2, grime=.6); f.coat('bag', '#ff4f98', shade='#a01a62', hi='#ffc8de', shine=.05, scuff=0, grime=.10, glow=.12, dots=.8); f.coat('bagin', '#c42a74', shade='#6e1048', scuff=0, grime=0, light=.2); f.coat('rope', '#f2d9a0', shade='#a06a34', scuff=0, grime=0)
f.coat('maw', '#8a1440', shade='#3a0a24', light=0, scuff=0, grime=0, dots=.3); f.coat('red', '#f0442a', shade='#8a1430', hi='#ffb09a', shine=.4, scuff=.2, grime=0); f.coat('lamp', '#fff2b0', shade='#ffb01f', shine=.5, scuff=0, grime=0, glow=.8, ao=.2); f.coat('ivory', '#fff0c8', shade='#c08a4a', shine=.3, scuff=.2, grime=0); f.coat('paper', '#ffe9b8', shade='#c98a56', hi='#fffbe8', scuff=0, grime=.25, dots=.7, shine=.0); f.coat('hose', '#ffc02e', shade='#a8501c', hi='#fff0a8', shine=.18, scuff=.2, grime=.2); f.coat('gullet', '#c01a5a', shade='#5a0a34', light=0, scuff=0, grime=0, glow=.35, ao=.3); f.coat('cordz', '#f2e6d0', shade='#94706a', scuff=0, grime=.2)


@f.under
def prints(t):
    x, y, z = t.P.T; b = t.at('blue') * (t.at('body') > 0); sw = y - (.90 + .16 * np.sin((z + .85) * 2.2)); t.fill(b * t.edge(np.abs(sw) - .070), '#fff0c8'); t.fill(b * t.edge(np.abs(sw - .115) - .016), '#fff0c8')
    s, d, q = t.along(HB); h = t.at('hose'); k = s / s.max() * 44; t.fill(h * ss(.75, .30, np.abs(np.mod(k, 2) - 1)), '#c2661c')
    e = t.at('paper'); a = t.noise(6, 2, 3); L = np.array([-.36, 1.37, .43]); R = rot((0, -34, 0)); q = (t.P - L) @ R; r = np.hypot(q[:, 0] + .40, q[:, 1] + .02); t.fill(e * ss(.30, .10, r + .10 * (a - .5)), '#c9a47a'); t.fill(e * t.edge(.055 - np.abs(r - .30 * 0 - .36) - .046), '#ffcf7a')
    c = t.at('cordz'); s, d, q = t.along([(0, 1.02, -1.02), (0, .97, -1.15), (0, .74, -1.20), (0, .50, -1.24), (0, .36, -1.28)]); t.fill(c * (np.mod(s / .07 + q / TAU, 1) < .4), '#f0442a')
    g = t.at('bag'); n = t.noise(4.5, 2, 8); t.fill(g * t.edge((.38 - n) * .2) * .0, '#d42c78')
    t.fill(g * (np.abs(np.mod(np.arctan2(x, y - 1.35) / np.radians(24) + .5, 1) - .5) < .11) * ss(2.02, 1.96, y), '#ff86b8')
    gr = t.at('grill'); t.fill(gr * (np.mod(x / .062, 1) < .40), '#8f86b8')


@f.over
def ink(t):
    x, y, z = t.P.T
    # gauges: ticks and a red corner
    at, R = np.array([-.263, 1.361, .822]), rot((0, -8, 0)); q = (t.P - at) @ R; r = np.hypot(q[:, 0], q[:, 1]); a = np.degrees(np.arctan2(q[:, 0], q[:, 1])); e = t.at('eyeL')
    t.fill(e * (r > .088) * (r < .121) * (a < -58) * (a > -128), '#f0442a'); t.fill(e * (r > .088) * (r < .121) * (a > 58) * (a < 128), '#35c4b8')
    for k in range(-4, 5): w = np.abs(a - k * 32) * np.pi / 180 * r; t.fill(e * t.edge(w - (.0045 if k % 2 else .0065)) * (r > (.098 if k % 2 else .084)) * (r < .121), INK)
    # bag: patches, seams, dust
    def patch(cv): cv.shape([(-34, -28), (30, -34), (36, 26), (-28, 34)], '#ffd21f', 1.6); [cv.brush([(-30 + 12 * i, -40), (-34 + 12 * i, 42)], 1.2, '#e2542a', taper=(0, 0)) for i in range(6)]                                # noqa: E704
    def patch2(cv): cv.shape([(-30, -30), (34, -24), (28, 32), (-36, 26)], '#35c4b8', 1.6); [cv.put(cv.mask(ellipse((a, b), 4.5)), '#fff0c8') for a in (-20, 0, 20) for b in (-16, 4, 22)]                                                # noqa: E704
    p, n = B.ray((-1.2, 1.75, -.25), (1, -.05, 0)); t.decal(p, n, .30, patch, on='bag', depth=.10); p, n = B.ray((1.2, 1.80, -.50), (-1, -.05, 0)); t.decal(p, n, .32, patch2, on='bag', depth=.10); p, n = B.ray((.15, 1.62, -1.6), (0, 0, 1)); t.decal(p, n, .28, patch, on='bag', depth=.10); p, n = B.ray((-.10, 1.9, .9), (0, -.12, -1)); t.decal(p, n, .22, patch2, on='bag', depth=.10)
    pts = [B.ray((0, 1.6 + 1.2 * np.cos(k), -.35 + 1.4 * np.sin(k)), (0, -np.cos(k), -np.sin(k)))[0] for k in np.linspace(-1.25, 1.1, 12)]; t.stitch(pts, w=.011, on='bag', cross=True)
    # head: laugh lines, rivets, bolts
    for s_ in (-1, 1):
        for i in range(3): t.stroke([(s_ * .405, 1.33 - .055 * i, .72 - .02 * i), (s_ * .430, 1.31 - .070 * i, .62), (s_ * .435, 1.30 - .085 * i, .54)], .0075, '#3d2080', on='blue')
        t.stroke([(s_ * .20, 1.00, .90), (s_ * .27, .955, .86), (s_ * .315, .945, .76)], .009, '#3d2080', on='blue')
    for i, yy in enumerate((1.535, 1.50, 1.465)): t.stroke([(-.10 + .02 * i, yy, .90), (0, yy - .012, .92), (.10 - .02 * i, yy, .90)], .0065, '#3d2080', on='blue')
    rivets = [(np.sin(a) * .62, .985 + np.cos(a) * .57, zz) for zz in (-.70, .14) for a in np.linspace(-2.2, 2.2, 13)]
    for p in rivets: d = np.linalg.norm((t.P - p) * (1, 1, 1), axis=1); u = np.arctan2(x, y - .985); m = t.at('body') * t.at('blue') * t.edge(np.hypot((u - np.arctan2(p[0], p[1] - .985)) * .53, z - p[2]) - .017); t.fill(m, '#e6dcff'); t.fill(m * 0, INK)
    t.spots(26, (.010, .022), '#fff0c8', on=('body', 'shoeFL', 'shoeBL'), seed=3)


# ---- moves
SW = [(['tail', 'tail1', 'tail2'], 1.7, .2, .9), (['bag1', 'bagtop'], 2.6, .22, .5)]; EAR = [(['earL'], 2.8, .25, .5), (['earR'], 2.7, .25, .5)]


def trunk(p, Q, k=1.):                                                                                                            # world points, any number, the hose lies on them
    Q0 = now(p, HOSE, HB[8]); Q1 = curve(Q, 9); Q1 = Q1 + (Q0[0] - Q1[0]) * (1 - np.linspace(0, 1, 9)[:, None]) ** 1.3; lay(p, HOSE, Q0 + (Q1 - Q0) * k if k < 1 else Q1, HB[8]); return p


def swell(p, ks):                                                                                                                 # thickness of each of the 8 pieces and the nozzle, without passing it on
    a = 1.
    for b, s in zip(HOSE + ['nozzle'], ks): p.size(b, s / a); a = s


def pts(*q): return np.array(q, float)


def needle(p, a, b=None): p.rot('needleL', 0, 0, a); p.rot('needleR', 0, 0, a if b is None else b)                                 # noqa: E302


REST = lambda w, c=0.: pts((0, 1.10, .90), (.02 * w, 1.05, 1.14), (.10 * w, .80, 1.29 + c * .3), (.22 * w, .52, 1.27 + c), (.32 * w, .35, 1.36 + c), (.38 * w, .34, 1.54 + c))                                                    # noqa: E731


def idle(p, t, u):
    b = wave(u, 1); p.squash('body', 1 + .012 * b); p.rot('body', 0, 0, 1.2 * wave(u, 1, .25)); p.squash('bag', 1 + .035 * wave(u, 2, .2)); p.rot('head', 2 * wave(u, 1, .1), 6 * wave(u, 1, .3), 3 * wave(u, 1, .2)); p.rot('jaw', 3 * wave(u, 2)); needle(p, 40 + 14 * wave(u, 1) + 4 * wave(u, 5), 34 + 14 * wave(u, 1, .1)); p.rot('lidL', 80 * bump(u, .7, .77)); p.rot('lidR', 80 * bump(u, .7, .77)); fl = bump(u, .2, .5); p.rot('earL', 0, 16 * fl * np.sin(u * TAU * 5)); p.rot('earR', 0, -16 * fl * np.sin(u * TAU * 5)); trunk(p, REST(wave(u, 1), .04 * wave(u, 2)))


f.clip('idle', 3., loop=True, fn=idle, follow=SW)
PH = {'BL': 0., 'FL': .25, 'BR': .5, 'FR': .75}


def move(p, t, u):                                                                                                                # an elephant's walk: every foot for itself, the bag a beat behind
    for k, h in PH.items(): z, y, on = stride(u, 1.1, .16, .66, h); p.move('foot' + k, z=z * .92 if not on else z, y=y); p.rot('foot' + k, 0 if on else 12)
    s = np.sin(TAU * (u - .1)); p.move('body', x=.05 * s, y=.03 * abs(np.sin(TAU * (u * 2)))); p.rot('body', 2 * wave(u, 2), 5 * s, 4.5 * s); p.rot('head', 3 * wave(u, 2, .2), -6 * s, -5 * s); p.rot('bag', 0, 0, -5 * s); p.squash('bag', 1 + .06 * wave(u, 2, .3)); needle(p, 20 + 10 * wave(u, 2)); p.rot('earL', 0, 12 * wave(u, 2)); p.rot('earR', 0, -12 * wave(u, 2)); trunk(p, REST(-1.4 * s, .06 * wave(u, 2)) + (.05 * s, .02, 0)); p.rot('jaw', 4)


f.clip('move', 1.1, loop=True, fn=move, events=[(.0, 'step'), (.275, 'step'), (.55, 'step'), (.825, 'step')], follow=SW)


def ears(p, k, fl=0.): p.rot('earL', -4 * k, 38 * k + fl, -8 * k); p.rot('earR', -4 * k, -38 * k - fl, 8 * k); p.size('earL', 1 + .32 * k); p.size('earR', 1 + .32 * k)                                                             # noqa: E302,E704


UP = pts((0, 1.10, .90), (.10, 1.14, 1.24), (.44, 1.46, 1.38), (.56, 2.02, 1.20), (.26, 2.46, .98), (.04, 2.62, 1.18)); OUT = pts((0, 1.10, .90), (0, 1.08, 1.20), (0, 1.06, 1.55), (0, 1.05, 1.95), (0, 1.04, 2.30), (0, 1.03, 2.52))


def rear(p, k, b=0., t=0.):
    p.rot('body', -9 * k); p.move('body', y=.05 * k, z=-.10 * k); p.rot('head', -4 * k, 0, 2 * b * np.sin(t * 57)); p.rot('jaw', 26 * k); ears(p, k, 3 * b * np.sin(t * 60)); p.squash('bag', 1 - .22 * k); needle(p, 40 - 130 * k + 9 * b * np.sin(t * 70)); p.rot('lidL', -26 * k); p.rot('lidR', -26 * k); swell(p, [1, 1, 1, 1, 1, 1, 1 + .10 * k, 1 + .25 * k, 1 + .75 * k]); trunk(p, UP + (.04 * b * np.sin(t * 50), 0, 0), k)
    for n, s in (('FL', 1), ('FR', 1)): p.move('foot' + n, z=.04 * k)


def tell_suck(p, t, u): k = key(t, (0, 0), (.14, -.10, 'out'), (.50, 1, 'back'), (.90, 1)); b = ramp(t, .5, .62) * (1 - ramp(t, .80, .90)); trunk(p, REST(0)); rear(p, max(k, 0), b, t); p.rot('head', 30 * max(-k, 0) * 5 * .2)       # noqa: E302,E704


f.clip('tell_suck', .9, fn=tell_suck, events=dict(open=.35), follow=SW)


def inhale(p, u, k=1.):                                                                                                           # what goes up the hose arrives in the bag
    n = wave(u, 6); ks = [1 + .34 * k * max(0, np.cos(TAU * (u * 2 + i / 8.))) ** 3 for i in range(8)]; swell(p, ks + [1 + (.62 + .06 * n) * k]); p.rot('body', 7 * k, 1.5 * k * wave(u, 1)); p.move('body', z=-.06 * k + .02 * k * wave(u, 4)); p.rot('head', -7 * k, 2 * k * wave(u, 1), 1.5 * k * n); p.rot('jaw', 8 * k); ears(p, .85 * k, 9 * k * wave(u, 4)); p.squash('bag', 1 + .10 * k + .07 * k * wave(u, 2, .1)); p.size('bag', 1 + .10 * k); needle(p, 40 - 130 * k + 8 * k * n); p.rot('lidL', 18 * k); p.rot('lidR', 18 * k)
    for m, z in (('FL', .10), ('FR', .10), ('BL', -.05), ('BR', -.05)): p.move('foot' + m, z=z * k)
    trunk(p, OUT + np.linspace(0, 1, 6)[:, None] ** 1.5 * V3(.10 * wave(u, 1), .05 * wave(u, 2) + .04 * n, 0), k)


def do_suck(p, t, u):
    a = key(t, (0, 1), (.16, 0, 'in')); k = key(t, (.02, 0), (.20, 1.05, 'out'), (.40, 1)); trunk(p, REST(0))
    if a > 0: rear(p, a, 0, t)
    if k > 0: inhale(p, 0., min(k, 1.)) if a <= 0 else trunk(p, OUT, k)


f.clip('do_suck', .4, fn=do_suck, events=dict(fire=.16), follow=SW)
f.clip('suck', 1., loop=True, fn=lambda p, t, u: inhale(p, u), follow=SW)
LOW = pts((0, 1.10, .90), (0, .98, 1.14), (0, .70, 1.12), (0, .52, .92), (0, .62, .84), (0, .78, 1.02))


def load(p, k, b=0., t=0.):                                                                                                       # the bag swells, the trunk bends back like a sling
    p.rot('body', -6 * k); p.move('body', y=-.08 * k, z=-.08 * k); p.rot('head', 14 * k); p.size('bag', 1 + .34 * k + .02 * b * np.sin(t * 60)); p.rot('bag', -6 * k); ears(p, .5 * k); p.rot('earL', 0, -52 * k); p.rot('earR', 0, 52 * k); needle(p, 40 - 100 * k + 8 * b * np.sin(t * 66)); p.rot('lidL', 34 * k); p.rot('lidR', 34 * k); g = np.array([1.5, 1.25, 1.05, 1, 1, 1, 1, 1, .85]); swell(p, 1 + (g - 1) * k); trunk(p, LOW + (.03 * b * np.sin(t * 52), 0, 0), k)


def tell_blow(p, t, u): k = key(t, (0, 0), (.42, 1, 'back'), (.80, 1)); b = ramp(t, .4, .55) * (1 - ramp(t, .70, .80)); trunk(p, REST(0)); load(p, max(k, 0), b, t)                                                                  # noqa: E302,E704


f.clip('tell_blow', .8, fn=tell_blow, events=dict(open=.3), follow=SW)


def do_blow(p, t, u):
    a = key(t, (0, 1), (.12, 0, 'in')); s = key(t, (.02, 0), (.14, 1, 'out'), (.30, .75), (.85, 0)); trunk(p, REST(0))
    if a > 0: load(p, a, 0, t)
    w = max(0., np.sin(t * 32)) * bump(t, .10, .5); p.rot('body', 6 * s - 5 * bump(t, .14, .5)); p.move('body', z=.10 * s); p.rot('head', -12 * s); p.rot('jaw', 24 * s); p.size('bag', 1 - .10 * s, 1 - .36 * s, 1 - .04 * s); ears(p, .7 * s, 10 * w)
    swell(p, [1] * 6 + [1 + .15 * s, 1 + .30 * s, 1 + .55 * s + .1 * w]) if a <= 0 else None; q = OUT + np.linspace(0, 1, 6)[:, None] ** 2 * V3(0, .42 * bump(t, .10, .55) + .06 * w, -.25 * bump(t, .14, .6)); trunk(p, q, min(s * 1.25, 1.)) if s > 0 else None; needle(p, 40 * (1 - a) - 60 * a + 70 * s)


f.clip('do_blow', 1., fn=do_blow, events=dict(fire=.14), follow=SW)
SIDE = pts((0, 1.10, .90), (.22, 1.20, 1.16), (.70, 1.42, 1.18), (1.22, 1.66, .80), (1.52, 1.86, .36), (1.70, 2.06, .30))


def coil(p, k, b=0., t=0.): p.rot('body', 0, 16 * k, -4 * k); p.rot('head', -4 * k, 22 * k, 10 * k); p.rot('jaw', 14 * k); ears(p, .6 * k); needle(p, 40 - 100 * k); p.rot('lidL', 24 * k); p.rot('lidR', 10 * k); p.rot('bag', 0, 0, -10 * k); swell(p, [1, 1, 1, 1, 1, 1, 1, 1 + .1 * k, 1 + .35 * k]); trunk(p, SIDE + np.linspace(0, 1, 6)[:, None] ** 2 * V3(0, .10 * b * np.sin(t * 50), 0), k)                 # noqa: E302,E704


def tell_lash(p, t, u): k = key(t, (0, 0), (.42, 1, 'back'), (.75, 1)); b = ramp(t, .4, .5) * (1 - ramp(t, .65, .75)); trunk(p, REST(0)); coil(p, max(k, 0), b, t)                                                                       # noqa: E302,E704


f.clip('tell_lash', .75, fn=tell_lash, follow=SW)


def do_lash(p, t, u):                                                                                                             # from its right to its left, 3 m out, tip last
    s = key(t, (0, 0), (.24, 1, 'out'), (.42, 1.06), (.95, 1.06)); w = 1 - ramp(t, .45, .85); b = key(t, (0, 1), (.10, 0)); y = 16 - 40 * s; p.rot('body', 3 * bump(t, .05, .5), y * w, -4 * b + 5 * s * w); p.rot('head', -4 * b, (22 - 46 * s) * w, (10 - 18 * s) * w); p.rot('jaw', 14 * b + 20 * bump(t, .04, .6)); ears(p, .6 * w, 8 * np.sin(t * 40) * bump(t, .05, .6)); p.rot('bag', 0, 0, (-10 + 24 * s) * w); needle(p, 40 - 100 * w); swell(p, [1] * 7 + [1 + .1 * w, 1 + .35 * w]); trunk(p, REST(-.6 * w))
    h = np.linspace(0, 1, 6); L = 1.62 + .62 * bump(t, .0, .42); a = np.radians(62 - 138 * np.clip(s * 1.12 - .22 * h * (1 - s), -.2, 1.06)); R = pts((0, 1.10, .90)) + np.stack([np.sin(a) * h * L, .10 * np.sin(h * 3) + .06 * h, np.cos(a) * h * L], 1); Q = SIDE + (R - SIDE) * min(1., t / .07); trunk(p, Q, w) if w > 0 else None


f.clip('do_lash', 1., fn=do_lash, events=dict(strike=.12), follow=SW)


def choke(p, t, u):                                                                                                               # a balloon went off in its throat: eyes to all corners, the bag about to burst
    n = wave(u, 7); c, s = np.cos(TAU * u), np.sin(TAU * u); p.rot('body', 5 * c, 5 * s, 6 * s); p.move('body', x=.05 * s, y=-.02 + .03 * abs(wave(u, 2))); p.rot('head', -12 + 9 * c, 12 * s, 12 * wave(u, 1, .2)); p.rot('jaw', 30 + 6 * n); p.size('bag', 1.30 + .06 * wave(u, 2) + .015 * n); p.rot('bag', 5 * wave(u, 2, .1), 0, -9 * s); needle(p, 360 * u * 2, -360 * u * 3); p.rot('lidL', -26); p.rot('lidR', 20 + 20 * wave(u, 2)); ears(p, .5 + .2 * wave(u, 2), 26 * wave(u, 3)); swell(p, [1 + .75 * max(0, np.cos((i / 8. - .42 - .16 * wave(u, 2)) * 5)) ** 4 for i in range(8)] + [.80 + .1 * n])
    for i, k in enumerate(LEGS): p.move('foot' + k, y=.09 * max(0, np.sin(TAU * (u * 2 + .5 * (i in (0, 3))))), x=.02 * s)
    trunk(p, pts((0, 1.10, .90), (.06 * s, 1.26, 1.18), (.26 * s, 1.62, 1.30), (.42 * s + .10 * c, 1.98, 1.20), (.52 * s + .22 * c, 2.02, .98 + .1 * n), (.50 * s + .36 * c, 1.84, .92)))


f.clip('choke', 1.2, loop=True, fn=choke, events=[(.0, 'step'), (.3, 'step'), (.6, 'step'), (.9, 'step')], follow=SW)


def spawn(p, t, u):                                                                                                               # stands in the dust like an old machine; somebody finds the switch
    k = key(t, (0, 0), (.30, .04), (.72, 1.0, 'back'), (1.2, 1)); d = 1 - k; j = np.sin(t * 70) * bump(t, .16, .62); p.move('body', y=-.42 * d + .012 * j); p.rot('body', 5 * d, 0, 1.4 * j); p.rot('head', 22 * d); p.size('bag', 1 - .05 * d, 1 - .58 * d, 1 - .02 * d); p.rot('earL', 0, -46 * d); p.rot('earR', 0, 46 * d); p.rot('lidL', 92 * key(t, (.22, 1), (.40, 0))); p.rot('lidR', 92 * key(t, (.34, 1), (.5, 0))); needle(p, 120 * d + 40 * k - 60 * bump(t, .4, .9)); p.rot('jaw', 20 * bump(t, .6, 1.1)); trunk(p, REST(0)); r = pts((0, .84, .93), (.10, .62, 1.12), (.40, .22, 1.20), (.62, .14, .95), (.52, .14, .70), (.30, .15, .62)); trunk(p, r, 1 - ramp(t, .35, .85)) if t < .85 else None


f.clip('spawn', 1.2, fn=spawn, events=dict(open=.3, land=.72), follow=SW)


def hurt(p, t, u): k = bump(u, -.3, 1.); trunk(p, REST(0)); p.rot('body', -5 * k, 0, 4 * k); p.move('body', z=-.05 * k); p.rot('head', -14 * k, 10 * k, 8 * k); p.rot('jaw', 24 * k); p.squash('bag', 1 - .20 * k); ears(p, .4 * k); needle(p, 40 - 150 * k, 40 + 90 * k); p.rot('lidL', 60 * k); p.rot('lidR', -20 * k); trunk(p, REST(1.4) + np.linspace(0, 1, 6)[:, None] * V3(0, .30, .10), k * .8)     # noqa: E302,E704


f.clip('hurt', .3, fn=hurt, follow=SW)


def stun(p, t, u):                                                                                                                # sits down and counts its feet
    c, s = np.cos(TAU * u), np.sin(TAU * u); p.move('body', y=-.16); p.rot('body', -14 + 2 * c, 0, 4 * s); p.rot('head', 20 + 6 * c, 8 * s, 12 * wave(u, 1, .15)); p.rot('jaw', 16); needle(p, 360 * u, -360 * u); p.rot('lidL', 30); p.rot('lidR', 16); p.rot('earL', 8, -20 + 8 * c, 26); p.rot('earR', 8, 20 + 8 * s, -26); p.rot('bag', 0, 0, -6 * s); p.squash('bag', .86 + .03 * c); p.move('footFL', z=.16); p.move('footFR', z=.16); trunk(p, pts((0, 1.02, .84), (.03 * s, .84, 1.12), (.12 * s, .52, 1.24), (.26 * s, .26, 1.20), (.40 * s, .17, 1.36), (.52 * s, .19, 1.56 + .05 * c)))


f.clip('stun', 1.8, loop=True, fn=stun, follow=SW + EAR)


def taunt(p, t, u):                                                                                                               # trumpets, stamps, and is very pleased with the sound
    k = key(t, (0, 0), (.30, 1, 'back'), (.95, 1), (1.3, 0)); b = bump(t, .30, 1.); h = max(0, np.sin((t - .30) * TAU / .35)) * (.30 < t < 1.0); trunk(p, REST(0)); rear(p, k * .62, b, t); p.move('footFR', y=.30 * h, z=.06 * h); p.rot('body', 0, 0, 4 * h); p.rot('head', -8 * k, 8 * np.sin(t * 9) * b); p.rot('lidL', 60 * k); p.rot('lidR', 60 * k); ears(p, 0, 22 * np.sin(t * 26) * b)


f.clip('taunt', 1.4, fn=taunt, events=[(.50, 'step'), (.85, 'step')], follow=SW)


def die(p, t, u):                                                                                                                 # the bag gives up first
    a = key(t, (0, 0), (.30, 1, 'back'), (.36, 1), (.60, 0, 'out')); b = key(t, (.34, 0), (.78, 1, 'in'), (.88, .94, 'out'), (.98, 1, 'in')); d = key(t, (.36, 0), (.95, 1, 'out')); n = np.sin(t * 70) * bump(t, .05, .4); p.size('bag', 1 + .55 * a - .05 * d + .02 * n, (1 + .55 * a) * (1 - .80 * d), 1 + .50 * a + .05 * d); p.rot('bag', 0, 0, 5 * n); p.move('body', y=.05 * a - .52 * b); p.rot('body', -6 * a + 3 * b, 0, 7 * b); p.rot('head', -16 * a + 22 * b, 0, 8 * b); p.rot('jaw', 28 * a); needle(p, 40 - 150 * a + 80 * d, 40 - 150 * a + 95 * d); p.rot('lidL', -26 * a + 88 * ramp(t, .8, 1.15)); p.rot('lidR', -26 * a + 66 * ramp(t, .7, 1.05))
    p.rot('earL', 0, -10 * b + 26 * a, 40 * b); p.rot('earR', 0, 10 * b - 26 * a, -40 * b)
    for k, (x, z) in LEGS.items(): p.move('foot' + k, x=np.sign(x) * .30 * b, z=np.sign(z) * .24 * b); p.rot('foot' + k, 34 * b * np.sign(z), 0, -30 * b * np.sign(x))
    trunk(p, REST(0)); q = pts((0, .62, .86), (.08, .42, 1.10), (.16, .16, 1.34), (.02, .12, 1.66), (-.26, .12, 1.86), (-.50, .13, 1.98)); trunk(p, UP, a) if a > 0 else None; trunk(p, q, b) if b > 0 else None


f.clip('die', 1.4, fn=die, events=dict(burst=.36, land=.78), follow=SW)

f.hit('bag', 'sphere', .54, (0, .36, -.20), 'weak'); f.hit('head', 'sphere', .50, (0, .04, .14), 'armor'); f.hit('body', 'box', (1.16, 1.06, 1.62), (0, .02, -.04), 'armor'); f.hit('body', 'box', (1.24, .66, 1.40), (0, -.62, .0), 'armor'); f.hit('nozzle', 'box', (.72, .36, .46), (0, .0, .18), 'soft'); f.hit('hose3', 'sphere', .34, (0, .0, .0), 'soft'); f.hit('earL', 'sphere', .43, (-.33, .0, -.23), 'armor'); f.hit('earR', 'sphere', .43, (.33, .0, -.23), 'armor')
tip = tuple(HB[8] + D * .36); f.point('mouth', 'nozzle', tip, model=True); f.point('nozzle', 'nozzle', tip, model=True); f.point('hose0', 'hose0', (0, 0, 0)); f.point('hose7', 'hose7', (0, 0, 0)); f.point('bag', 'bag', (0, 1.75, -.42), model=True); f.point('exhaust', 'body', (0, .98, -1.06), model=True)

if __name__ == '__main__': f.main()

"""LOST BROLLY: an umbrella with a carved bulldog above the thumb who is not amused. Folded = club, open = shield: a big painted palm says stop, somebody took a bite out of it."""
from _prop import *                                                                                                               # noqa: F401,F403
import numpy as np

f = Prop('brolly', 'LOST BROLLY', 'Unclaimed since the flood.', kind='hand', floor=1, size=.98, height=.98, radius=.12, need='open shut', light=(-.35, .55, -.75), pen=.0011, penf=lambda P: 1 + 2.0 * ss(.10, .20, np.hypot(P[:, 0], P[:, 2])), accent='#17c3b2', outline=.62, pitch=6, open_=.45, fps=40, weld=[('canopy', 'lining')],
         show=dict(eyes=[('open', 9, 1), ('idle', 0, 1)], more=[dict(eyes=1, clip='open', t=9, deg=(66, -6, 0), fov=90, target=(.05, -.02, .6)), dict(clip='open', t=9, yaw=20, pitch=62), dict(yaw=60, pitch=-10, zoom=5, at=(0, -.05, .02)), dict(clip='open', t=9, yaw=190, pitch=5, zoom=1.2)], eye=dict(fov=80, target=(.07, .02, .55)), close=dict(yaw=196, pitch=16, zoom=4.6, at=(0, .10, 0)), stripbox=((-.8, -.1, -.8), (.8, .9, .8))))
APEX, TH = .800, np.radians(40); RS = .75 / np.sin(TH); SPLIT = .50
cap = lambda a, th, d=0.: np.stack([(RS - d) * np.sin(th) * np.sin(a), APEX - RS + (RS - d) * np.cos(th), (RS - d) * np.sin(th) * np.cos(a)], -1)                                                                          # noqa: E731
RIB = np.arange(8) * np.pi / 4; MID = RIB + np.pi / 8; out = lambda a: np.array([np.sin(a), 0, np.cos(a)])                       # noqa: E731

f.bone('root', None, (0, 0, 0)); f.bone('crown', 'root', (0, APEX, 0)); f.bone('runner', 'root', (0, .53, 0)); f.bone('strap', 'root', (0, .43, 0)); f.bone('head', 'root', (0, .095, 0)); f.bone('jaw', 'head', (0, .112, -.012)); f.bone('tag', 'root', (0, -.082, .083))
for k, a in enumerate(RIB): p0, p1, p2 = cap(a, .012), cap(a, TH * SPLIT), cap(a, TH); f.bone('a%d' % k, 'crown', p0, p1 - p0); f.bone('b%d' % k, 'a%d' % k, p1, p2 - p1)
for k, a in enumerate(MID): f.bone('c%d' % k, 'crown', cap(a, .012), cap(a, TH) - cap(a, .012))
J = [cap(a, TH * .46, .014) for a in RIB]; F0 = [np.array([0, .53, 0]) + out(a) * .024 for a in RIB]
for k in range(8): f.bone('s%d' % k, 'runner', F0[k], J[k] - F0[k])

# ---- the cloth: eight panels, a bite of five teeth out of the fourth
BITE = np.radians(157.5); q0 = np.array([.76 * np.sin(BITE), .76 * np.cos(BITE)]); tn = np.array([np.cos(BITE), -np.sin(BITE)]); rd = q0 / .76
HOLES = [(q0 - rd * .13 * np.cos(w) + tn * .155 * np.sin(w), .058) for w in np.radians([-88, -46, 0, 46, 88])] + [(q0 - rd * .02, .135)]


def edge(a):
    """Radius at which the cloth ends at an angle (scalloped between ribs, bitten)."""
    x = np.mod(a / TAU * 8, 1); r = .75 * (1 - .085 * (1 - np.abs(2 * x - 1) ** 2.2)); t = np.linspace(0, .80, 161)[:, None]; P = np.stack([t * np.sin(a), t * np.cos(a)], -1); hit = np.zeros(P.shape[:2], bool)
    for c, h in HOLES: hit |= np.linalg.norm(P - c, axis=-1) < h
    return np.minimum(r, np.where(hit.any(0), t[np.argmax(hit, 0), 0], 9))


_a = np.linspace(0, TAU, 3001); _e = edge(_a); rim_ = lambda a: np.interp(np.mod(a, TAU), _a, _e)                                                                  # noqa: E731,E702
ug = np.unique(np.concatenate([np.linspace(0, 1, 41), BITE / TAU + np.linspace(-.062, .062, 18)])); NU = len(ug) - 1


def cloth(u, v):
    a = np.interp(u, np.linspace(0, 1, NU + 1), ug) * TAU; e = np.arcsin(edge(a) / RS); x = np.mod(a / TAU * 8, 1); m = 1 - np.abs(2 * x - 1) ** 2; th = .02 + (e - .02) * v; q = cap(a, th); q[:, 1] -= .030 * m * (th / TH) ** 1.3; return q


def hang(V):
    """Who carries the cloth: the two nearest of rib, middle, rib; along a rib its two halves."""
    a = np.mod(np.arctan2(V[:, 0], V[:, 2]) / TAU * 16, 16); r = np.arcsin(np.clip(np.hypot(V[:, 0], V[:, 2]) / RS, 0, 1)) / TH; s = ss(SPLIT - .09, SPLIT + .09, r); w = {}
    for k in range(8):
        g = np.clip(1 - np.abs(np.mod(a - 2 * k + 8, 16) - 8), 0, 1); w['a%d' % k] = g * (1 - s); w['b%d' % k] = g * s; w['c%d' % k] = np.clip(1 - np.abs(np.mod(a - 2 * k - 1 + 8, 16) - 8), 0, 1)
    return w


inner, outer = shells(sheet(cloth, NU, 6, .007, True, zones=('lining', 'cloth')), 'lining', 'cloth'); flap = lambda V: .25 * ss(.3, .75, np.hypot(V[:, 0], V[:, 2]))                                                         # noqa: E731
f.add('canopy', outer, 'cloth', hang, wobble=flap, contact=0, line=1.2, dens=.66); f.add('lining', inner, 'lining', hang, wobble=flap, contact=0, line=1.2, dens=.95)
f.add('ribs', same([wire(cap(np.full(5, a), np.linspace(.03, TH * 1.0, 5), .012), .0050, 4, 7) for a in RIB]), 'steel', hang, line=.5, contact=0, dens=1.3)
f.add('tips', same([globe(cap(a, TH * 1.01, .006), .013, 6, 4) for a in RIB]), 'brass', hang, line=.7, contact=0)
f.add('struts', same([pipe([F0[k], J[k]], [.0062, .0045], 5, 2, cap='flat') for k in range(8)]), 'steel', lambda V: {'s%d' % k: (np.mod(np.round(np.arctan2(V[:, 0], V[:, 2]) / TAU * 8), 8) == k) * 1. for k in range(8)}, line=.5, contact=0, dens=1.3)
f.add('hinges', same([rounded((.014, .020, .014), .003, at=J[k], deg=(0, np.degrees(RIB[k]), 0), lines=False) for k in range(8)]), 'brass', hang, line=.5, contact=0)

# ---- the stick
f.add('shaft', pipe([(0, .10, 0), (0, .48, 0), (0, .86, 0)], .0088, 9, 3), 'steel', 'root', line=.8, contact=.6)
f.add('runner', turned([(0, .500), (.019, .500), (.021, .506), (.015, .514), (.015, .532), (.027, .536), (.027, .548), (.015, .552), (0, .552)], 10), 'brass', 'runner', line=.7)
f.add('hub', turned([(0, .776), (.026, .776), (.030, .786), (.026, .795), (0, .795)], 12), 'brass', 'crown', line=.7, contact=.5)
f.add('cap', turned([(0, .797), (.050, .795), (.052, .801), (.036, .811), (.018, .817), (.0145, .832), (.021, .840), (.021, .848), (.012, .856), (.0085, .885), (0, .918)], 11), 'brass', 'crown', line=.8)
f.add('strap', merge(ring((0, .43, 0), .0690, .0130, 14, 5, sq=2.6), turned([(0, -.004), (.013, -.004), (.014, .001), (.009, .006), (0, .007)], 10, axis=(-.35, 0, -.94), at=(-.024, .43, -.0655)).zoned('brass')), 'strap', 'strap', line=.7, contact=0)

# ---- the grip and its tail
f.add('grip', turned([(0, -.066), (.0150, -.064), (.0185, -.052), (.0175, -.036), (.0195, -.020), (.0180, -.004), (.0195, .012), (.0180, .028), (.0195, .044), (.0190, .060), (.0165, .072), (0, .074)], 12), 'rubber', 'root', line=.8)
f.add('tail', pipe([(0, -.056, 0), (0, -.082, .004), (0, -.108, .022), (0, -.118, .050), (0, -.106, .076), (0, -.082, .083), (0, -.066, .074)], [.0150, .0155, .0160, .0160, .0150, .0130, .0080], 8, 13), 'wood', 'root', line=.8)
f.add('ringlow', ring((0, -.060, 0), .0165, .0042, 12, 5), 'brass', 'root', line=.6)
f.add('collar', ring((0, .080, 0), .0245, .0078, 14, 6, sq=.7), 'strap', 'head', line=.8)
f.add('studs', same([horn((np.sin(a) * .029, .080, np.cos(a) * .029), (np.sin(a) * .044, .0795, np.cos(a) * .044), .0056, (0, 0, 0), 5, 3) for a in np.arange(9) / 9 * TAU + .35]), 'steel', 'head', line=.6)

# ---- the bulldog, facing his owner (-Z)
S = Sculpt(res=.0026, zone='wood', bone='head')
S.add(ell((0, .140, .002), (.043, .036, .037))).add(cone((0, .090, 0), (0, .120, 0), .022, .034), .012)
S.pair(ell((-.0230, .1190, -.0300), (.0245, .0205, .0195), (0, 0, -20)), .007, 'cream').add(ell((0, .1290, -.0380), (.0130, .0110, .0120)), .007, 'cream')              # jowls hang below the mouth
S.pair(ell((-.0200, .1665, -.0250), (.0195, .0075, .0130), (0, 0, -24)), .006)                                                     # brow, inner end low
S.pair(cone((-.0330, .1700, .0060), (-.0560, .1560, -.0100), .0110, .0065), .006).pair(ell((-.0570, .1490, -.0130), (.0065, .0125, .0095), (0, 10, 30)), .008)        # folded ears
S.add(ell((0, .0985, -.0300), (.0250, .0100, .0200)), .004, 'cream', 'jaw').cut(ell((0, .1090, -.0420), (.0290, .0036, .0220), (6, 0, 0)), .002, 'mouth', 'head')
S.add(ell((0, .1400, -.0500), (.0135, .0085, .0075)), .002, 'nose')
S.pair(ell((-.0060, .1385, -.0575), (.0030, .0021, .0030)), .001, 'mouth', 'head', op=1)
for i in range(3): S.groove(torus((0, .100 + .0125 * i, -.010), .056 + .002 * i, .010, (74, 0, 0)), .0010, .0012) if i == 9 else None
S.disp(lambda P: .0012 * np.sin(P[:, 1] * 720 + 260 * np.abs(P[:, 0])) * ss(.150, .160, P[:, 1]) * ss(.004, -.016, P[:, 2]) * ss(.026, .010, np.abs(P[:, 0])))
f.sculpt('head', S, tris=1200, weights=Soft(.010), dens=3.0, line=.9)
f.eye('eyeL', (-.0190, .1490, -.0300), .0142, 'head', deg=(0, 187, 0), iris='#1fd6c2', pupil=.40, irisr=.70, white='#fff3cf', lid='#c85a18', lidopen=22, lidtilt=-10, low='#a83c24', lowopen=38, glow=.30, veins=3, dens=2.6, n=10)
f.add('tusks', same([horn((s * .0150, .1030, -.0420), (s * .0180, .1270, -.0530), .0056, (s * .002, 0, -.002), 7, 5) for s in (-1, 1)]), 'bone', 'jaw', line=.6, contact=.5, dens=1.8)
f.add('teeth', teeth([(-.0090, .1040, -.0470), (0, .1040, -.0495), (.0090, .1040, -.0470)], 3, .0085, (0, 1, 0), .0030, jitter=.2, k=5, shrink=0), 'bone', 'jaw', line=.5, contact=.5, dens=1.8)
f.add('monocle', merge(pipe(np.stack([np.cos(np.arange(16) / 16 * TAU) * .0172, np.sin(np.arange(16) / 16 * TAU) * .0172, 0 * np.arange(16)], 1), .0021, 4, 16, closed=True).at((.0190, .1490, -.0440), (0, -10, 0)), wire([(.0350, .1440, -.0400), (.0500, .1220, -.0260), (.0450, .0980, -.0180), (.0300, .0850, -.0140)], .0011, 4, 8)), 'brass', 'head', line=.5, contact=.8)
f.add('tag', merge(plate([(-.0165, -.024), (.0165, -.024), (.0165, .015), (.008, .025), (-.008, .025), (-.0165, .015)], .0032, .0010, at=(0, -.125, .084)), wire([(0, -.076, .084), (.003, -.090, .085), (0, -.106, .084)], .0010, 4, 5, cap='flat')), 'paper', 'tag', wobble=.35, line=.6)

# ---- colors
f.coat('cloth', '#0fa79d', shade='#0b4a63', scuff=.35, shine=.03, light=.35); f.coat('lining', '#ffb325', shade='#e0601a', dots=.42, solid=0, light=0, ao=.3, scuff=.1, glow=.5); f.coat('steel', '#cdd8e4', shade='#5a6286', shine=.75); f.coat('brass', '#ffc933', shade='#a4520f', shine=.7, scuff=.1)
f.coat('wood', '#ee7f22', shade='#8a2a16', hi='#ffc06a', shine=.30, scuff=.25); f.coat('cream', '#ffe6b0', shade='#c9732e', hi='#fffaf0', shine=.25, scuff=.2); f.coat('rubber', '#3a2a56', shade='#1b1030', hi='#7a62b0', shine=.20, rim='#ff4f9a'); f.coat('strap', '#ff3f86', shade='#8f1050', shine=.25); f.coat('nose', '#2c1838', shade='#150a20', hi='#c9a7ff', shine=.8); f.coat('mouth', '#5a0c26', light=0); f.coat('bone', '#fff3d6', shade='#cf9a55', shine=.5); f.coat('paper', '#ffe9b8', shade='#c98f4a')
PATCH = [(.36, np.radians(66), 0), (.43, np.radians(236), 1), (.30, np.radians(300), 2)]


def tri(t): a = np.arctan2(t.P[:, 0], t.P[:, 2]); return a, np.floor(np.mod(a / TAU * 8, 8)), np.hypot(t.P[:, 0], t.P[:, 2])


@f.under
def panels(t):
    a, k, r = tri(t); c, l = t.at('cloth'), t.at('lining'); t.fill(c * (k % 2 == 0), '#fff0cf'); t.fill(l * (k % 2 == 0), '#ff8f24'); e = rim_(a[c + l > 0]); d = np.full(t.n, 9.); d[c + l > 0] = e - r[c + l > 0]
    t.fill(c * t.edge(d - .032), '#ff3f86'); t.fill(l * t.edge(d - .026), '#fff0cf'); t.fill(t.at('rubber') * t.bands(t.P[:, 1] + .006 * np.sin(np.arctan2(t.P[:, 0], t.P[:, 2])), .016, .20), '#17c3b2')
    w = t.at('wood'); t.fill(w * t.line(np.sin(t.P[:, 1] * 210 + 5 * t.noise(60) + t.P[:, 0] * 90), .05) * 0, '#c2541a')


def glove(cv):
    """The palm that says no."""
    cv.put(cv.mask(star((0, -1), 47, 35, 15, 4, jitter=.2)), '#ffc933'); cv.put(cv.mask(star((0, -1), 42, 31, 15, 4, jitter=.2)), '#ff3f86'); cv.rays((0, 0), 16, 34, 26, .8, '#ffd9e8', seed=2)
    arm = [(-10, -34), (-11, -22), (11, -22), (10, -34)]; cv.shape(arm, '#0fa79d', 1.1, tone='#0b4a63', smooth=False)
    for (x, y), (tx, ty), w in (((-10, 2), (-15, 23), 5.2), ((-3.4, 5), (-4.5, 29), 5.4), ((3.6, 5), (6.0, 28), 5.3), ((10, 2), (15.5, 21), 4.9)): d = np.array([tx - x, ty - y]); cv.shape(ellipse(((x + tx) / 2, (y + ty) / 2), np.linalg.norm(d) / 2 + w * .7, w, np.degrees(np.arctan2(d[1], d[0]))), '#fff6e2', 1.2, tone='#e0a070', smooth=False)
    cv.shape(ellipse((-19.5, -3), 12.5, 5.2, 142), '#fff6e2', 1.2, tone='#e0a070', smooth=False); M = cv.shape([(-15, 4), (-6, 9), (6, 9), (15, 5), (15, -9), (10, -21), (-10, -21), (-16, -9)], '#fff6e2', 1.2, tone='#e0a070', R=9)
    with cv.inside(M): cv.put(cv.mask(ellipse((-8, 5), 8, 7)), '#fff6e2'); cv.put(cv.mask(ellipse((6, 5), 9, 6)), '#fff6e2'); cv.put(cv.mask(ellipse((-15, -6), 6, 5)), '#fff6e2')
    w = np.linspace(0, 5.2 * np.pi, 60); cv.brush(np.stack([np.cos(w) * w * .62, np.sin(w) * w * .56 - 5], 1), [.7, 1.2, 1.5, 1.0], '#ff3f86', taper=(.1, .2)); cv.shape(ellipse((0, -23), 13, 3.4), '#ffc933', 1.1, tone='#a4520f', smooth=False)
    for x in (-10.5, -4, 4, 10.5): cv.brush([(x * .95, 8), (x * .9, 4)], .7, taper=(.1, .7))
    cv.brush([(15, 26), (20, 31)], 1.0); cv.brush([(-19, 27), (-24, 31)], 1.0)


def rag(kind):
    def draw(cv):
        M = cv.shape([(-36, -30, 1), (-30, 34, 1), (32, 30, 1), (37, -34, 1)], ['#ff3f86', '#7a4fe0', '#a7d129'][kind], 2.6, smooth=False)
        with cv.inside(M):
            if kind == 0: [cv.put(cv.mask(ellipse((x * 17 + 8 * (y % 2), y * 15), 5)), '#fff0cf') for x in range(-3, 4) for y in range(-3, 4)]
            elif kind == 1:
                for i in range(-4, 5): cv.brush([(i * 13, -50), (i * 13 + 6, 50)], 2.2, '#ffc933', taper=(0, 0)); cv.brush([(-50, i * 13), (50, i * 13 + 4)], 1.1, '#2c1838', taper=(0, 0))
            else: [cv.brush([(-50, i * 15 - 30), (50, i * 15 + 25)], 3., '#2f7a3c', taper=(0, 0)) for i in range(-4, 6)]
        for a, b in (((-36, -30), (-30, 34)), ((-30, 34), (32, 30)), ((32, 30), (37, -34)), ((37, -34), (-36, -30))):
            a, b = np.array(a, float), np.array(b, float); n = np.array([-(b - a)[1], (b - a)[0]]) / np.linalg.norm(b - a)
            for i in range(6): m = a + (b - a) * (i + .5) / 6; cv.brush([m - n * 6, m + n * 5 + (1.5, 1)], 2.7, taper=(0, 0)); cv.brush([m - n * 5, m + n * 4 + (1.5, 1)], 1.3, '#fff6e2', taper=(0, 0))
    return draw


@f.over
def drawings(t):
    t.decal((0, .74, 0), (0, 1, 0), 1.06, glove, up=(0, 0, -1), on='cloth', depth=.6, ppm=10)
    for r, a, k in PATCH:
        for on, n in (('cloth', 1), ('lining', -1)): P = cap(a, np.arcsin((r + .14 * (n > 0)) / RS)); t.decal(P, out(a) * .35 * n + (0, n, 0), .20, rag(k), up=-out(a), on=on, depth=.12, ppm=8)
    for a in RIB: t.stroke(cap(np.full(9, a), np.linspace(.03, TH, 9)), .0040, on='cloth', taper=(0, 0)); t.stroke(cap(np.full(9, a), np.linspace(.03, TH, 9)), .0085, '#a83c10', on='lining', taper=(0, 0))
    for a, w in ((2.05, .5), (5.05, .36)): t.stitch(cap(np.linspace(a, a + w, 8), np.linspace(.30, .42, 8)), color='#ff3f86', w=.0030, on='lining', cross=True)
    for s in (-1, 1):                                                                                                            # grain, wrinkles, whisker dots, the fold of the lip
        for i in range(4): t.stroke([(s * (.013 + .007 * i), .1770 - .003 * i, .012), (s * (.018 + .008 * i), .1700 - .005 * i, -.012)], .0008, '#a83c14', on='wood')
        for i in range(5): t.stroke([(s * (.020 + .006 * (i % 3)), .1230 - .006 * (i // 3), -.0475 + .003 * (i % 3)), (s * (.0204 + .006 * (i % 3)), .1226 - .006 * (i // 3), -.0475 + .003 * (i % 3))], .0010, '#7a2a12', on='cream', taper=(0, 0))
        t.stroke([(s * .0010, .1300, -.0510), (s * .011, .1215, -.0520), (s * .0240, .1130, -.0480), (s * .0390, .1080, -.0330)], .0012, on='cream')
        t.stroke([(s * .0105, .1700, -.0390), (s * .0070, .1610, -.0410), (s * .0085, .1540, -.0420)], .0013, on='wood')
    t.stroke([(0, .1330, -.054), (0, .1240, -.053)], .0011, on='cream')
    for i in range(5): t.stroke([(.0155 * np.cos(w), -.084 - .0 * i, .0) for w in (0, 1)] if False else [(-.012, -.098 - .004 * i, .012 + .012 * i), (.012, -.100 - .004 * i, .013 + .012 * i)], .0012, '#a83c14', on='wood')
    t.decal((0, -.127, .082), (0, 0, -1), .030, lambda cv: (cv.brush([(-30, 14), (0, 18), (28, 12)], 4, '#ff3f86'), cv.brush([(-28, -4), (24, -6)], 3), cv.brush([(-28, -22), (10, -24)], 3)), on='paper'); t.decal((0, -.127, .086), (0, 0, 1), .034, lambda cv: (cv.put(cv.mask(ellipse((0, 0), 26))), cv.put(cv.mask(ellipse((0, 0), 20)), '#17c3b2'), cv.put(cv.mask(ellipse((0, 0), 9)))), on='paper')


# ---- moves: w = 0 open (as built) .. 1 folded
def fold(p, w, puff=0., swirl=1.):
    c = np.clip(w, 0, 1); tilt = np.degrees(TH)
    for k, a in enumerate(RIB): ax = np.cross(out(a), [0, 1., 0]); A0, B0 = 90 - tilt / 4, 90 - tilt * .75; x, y = A0 + (4.5 - A0) * w, B0 + (0.5 - B0) * w; tw = about((0, 1, 0), 34 * c * swirl); p.turn('a%d' % k, tw @ about(ax, x - A0)); p.turn('b%d' % k, about(ax, (y - B0) - (x - A0))); p.size('a%d' % k, 1, 1 - .20 * c, 1); p.size('b%d' % k, 1, 1 - .17 * c, 1)
    for k, a in enumerate(MID): ax = np.cross(out(a), [0, 1., 0]); C0 = 90 - tilt / 2; z = C0 + (-.5 - C0) * w; p.turn('c%d' % k, about((0, 1, 0), 78 * c * swirl) @ about(ax, z - C0 + puff)); p.size('c%d' % k, 1 - .35 * c, 1 - .30 * c, 1 - .10 * c)
    p.move('runner', y=-.19 * c)
    for k in range(8):
        j = p.where('a%d' % k, J[k]); o = p.where('runner', F0[k]); d0, d1 = J[k] - F0[k], j - o; ax = np.cross(d0, d1); s = np.linalg.norm(ax); g = np.degrees(np.arctan2(s, d0 @ d1)); p.turn('s%d' % k, about(ax, g) if s > 1e-9 else np.eye(3)); p.size('s%d' % k, 1, np.linalg.norm(d1) / np.linalg.norm(d0), 1)
    return p


GRUMP = 'lid* rx-16'
f.clip('idle', 2.4, loop=True, fn=lambda p, t, u: fold(p, 1.).add(GRUMP).rot('lidL', -58 * bump(u, .60, .68)).rot('lidR', -58 * bump(u, .60, .68)).rot('jaw', -4 * wave(u)).rot('eyeL', 0, 16 * bump(u, .1, .45)).rot('eyeR', 0, 16 * bump(u, .1, .45)).size('strap', 1.).rot('tag', 7 * wave(u), 0, 5 * wave(u, 1, .3)))


def opens(p, t, u):
    fold(p, key(t, (0, 1), (.03, 1.02), (.14, -.10, 'out'), (.22, .03), (.32, 0)), puff=key(t, (0, 0), (.12, -9), (.19, 12), (.26, -4), (.32, 0))); s = key(t, (0, 1), (.05, 1.5, 'out'), (.09, .01)); p.size('strap', s); p.rot('jaw', key(t, (0, 0), (.10, -34, 'out'), (.32, -20))); w = key(t, (0, -16), (.08, 26, 'out'), (.32, 12)); p.rot('lidL', w); p.rot('lidR', w); p.size('eyeL', key(t, (0, 1), (.10, 1.22, 'out'), (.32, 1.08))); p.size('eyeR', key(t, (0, 1), (.10, 1.22, 'out'), (.32, 1.08))); p.rot('tag', key(t, (0, 0), (.12, 40, 'out'), (.32, 0)))


def shuts(p, t, u):
    fold(p, key(t, (0, 0), (.04, -.06), (.17, 1.03, 'in'), (.25, 1)), puff=key(t, (0, 0), (.12, 16), (.18, -3), (.25, 0))); s = key(t, (.14, .01), (.20, 1.25, 'out'), (.25, 1)); p.size('strap', s); p.rot('jaw', key(t, (0, -20), (.17, -20), (.20, 3, 'out'), (.25, 0))); w = key(t, (0, 12), (.17, -44), (.25, -16)); p.rot('lidL', w); p.rot('lidR', w); p.size('eyeL', key(t, (0, 1.08), (.25, 1))); p.size('eyeR', key(t, (0, 1.08), (.25, 1)))


f.clip('open', .32, fn=opens, events=dict(open=.12)); f.clip('shut', .25, fn=shuts, events=dict(shut=.17))
f.point('tip', 'crown', (0, .918, 0), model=True); f.point('face', 'head', (0, .135, -.05), model=True)

if __name__ == '__main__': f.main()

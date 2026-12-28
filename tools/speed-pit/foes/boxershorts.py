"""BOXER SHORTS: somebody's lucky heart-print trunks and two gloves far too big for anyone. The boxer inside has long since gone home, the fight has not. No face, so everything is said with cloth: gloves up and bouncing on
invisible toes = covered; gloves hanging, waistband sagging, sweat flying off nobody's forehead = hit it now. One glove wears a heart, the other a broken one. Hit: the hot pink elastic."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))                                   # noqa: E401,E702
from foekit import *                                                                                                              # noqa: F401,F403
import numpy as np

f = Foe('boxershorts', 'BOXER SHORTS', 'Undefeated. Unwashed.', floor=1, size=1.8, radius=.5, height=1.75, tex=1024, pen=.0066, accent='#ff3f6e', stats=dict(hp=240, speed=1.9), stride=1.1, aim='chest', aimLimit=(25, 14), outline=1.15, pitch=6, ground=False)
f.bone('root', None, (0, 0, 0)); f.bone('body', 'root', (0, .92, 0)); f.bone('head', 'body', (0, 1.24, 0)); f.bone('chest', 'root', (0, 1.30, 0))
GX, GY, GZ = .66, 1.20, .05                                                                                                       # where the gloves are modeled: apart from everything, pointing ahead, backs up
for q, s in (('L', -1), ('R', 1)):
    f.bone('leg' + q, 'body', (s * .17, .88, 0)); f.bone('hem' + q, 'leg' + q, (s * .215, .64, .01)); f.bone('glove' + q, 'chest', (s * GX, GY, GZ - .12)); f.bone('fist' + q, 'glove' + q, (s * GX, GY, GZ))
    f.bone('lace' + q, 'glove' + q, (s * (GX - .11), GY - .04, GZ - .22)); f.bone('lace1' + q, 'lace' + q, (s * (GX - .15), GY - .15, GZ - .25))
f.bone('cordA', 'head', (-.028, 1.255, .285)); f.bone('cordB', 'head', (.028, 1.255, .285)); f.bone('tag', 'head', (0, 1.27, -.27))
for i, n in enumerate(('dropA', 'dropB', 'dropC')): f.bone(n, 'chest', (-.12 + .12 * i, 1.72, .05))

# ---- the trunks: worn, but by nobody. Full in the hips, flared legs, a slit up each side
RX, RZ = .325, .270
S = Sculpt(res=.0125, zone='satin', bone='body')


def cloth(g):                                                                                                                     # g = how far inside the cloth
    return [ell((0, 1.20, -.005), (RX + .012 - g, .40 - g, RZ + .012 - g)), ell((0, .98, -.050), (.365 - g, .245 - g, .295 - g))] + [cone((s * .165, .93, -.005), (s * .272, .50, .020), .185 - g, .212 - g) for s in (-1, 1)]


a, b, c, d = cloth(0.); S.add(a).add(b, .05).add(c, .05).add(d, .05)
S.cut(box((0, 1.80, 0), (.8, .5, .8)), .004).cut(box((0, -.055, 0), (.8, .5, .8)), .004)
for s in (-1, 1): S.cut(extrude((s * .50, .43, .02), [(-.050, 0), (.050, 0), (0, .150)], .12, 0, (0, 90, 0)), .004)
for q in cloth(.027): S.cut(q, .012, 'lining')
for s in (-1, 1): S.cut(cone((s * .268, .54, .018), (s * .30, .34, .024), .184, .194), .01, 'lining')
S.cut(cyl((0, 1.28, 0), .23, .3), .02, 'lining')


SHELL = Sculpt(res=.0125); [SHELL.add(q, .05) for q in cloth(0.)]


def folds(P):                                                                                                                     # gathers under the elastic, long folds falling from the hips, a ripple at the hem
    a = np.arctan2(P[:, 0], P[:, 2]); s = np.sign(P[:, 0]); l = np.arctan2(P[:, 0] - s * .265, P[:, 2] - .018)
    side = np.clip((SHELL(P) + .013) / .009, -1, 1)                                                                               # outside +, lining -
    return side * (.010 * np.sin(a * 17) * ss(1.06, 1.20, P[:, 1]) + .013 * np.sin(l * 6 + 1.2 * s + 3 * P[:, 1]) * ss(.86, .50, P[:, 1]))


def wear(V):
    y = V[:, 1]; h = ss(1.05, 1.21, y); lo = ss(1.0, .74, y) * (1 - h); left = ss(.07, -.07, V[:, 0]); m = ss(.78, .54, y); return dict(head=h, body=(1 - h) - lo, legL=lo * left * (1 - m), legR=lo * (1 - left) * (1 - m), hemL=lo * left * m, hemR=lo * (1 - left) * m)


S.disp(folds); f.sculpt('trunks', S, tris=2050, weights=wear, wobble=lambda V: .7 * ss(.75, .48, V[:, 1]), maxedge=.15)


def band(u, v):                                                                                                                   # the elastic: a fat ruched ring
    a = u * TAU; k = 1 + .045 * np.sin(np.pi * v) + .010 * np.sin(a * 28); return np.stack([(RX + .012) * k * np.sin(a), 1.225 + .125 * v + .008 * np.cos(a * 2), (RZ + .012) * k * np.cos(a)], 1)


f.add('bandM', sheet(band, 28, 4, .030, close_u=True), 'elastic', 'head', line=1.1, contact=.3)
for n, s in (('cordA', -1), ('cordB', 1)):
    f.add(n, pipe([(s * .020, 1.290, .292), (s * .045, 1.262, .322), (s * .055, 1.16, .330), (s * .062, 1.06, .335)], .0125, 5, 6, cap='flat'), 'cord', n, wobble=.6, line=.7, contact=0); f.add(n + 'K', turned([(0, -.055), (.022, -.050), (.016, -.012), (.021, 0), (.012, .016), (0, .018)], 7).at((s * .062, 1.052, .335)), 'cord', n, wobble=.6, line=.6, contact=0)
f.add('knot', globe((0, 1.288, .300), (.036, .028, .024), 8, 5), 'cord', 'head', line=.7, contact=.2)
f.add('tagP', plate([(-.062, 0), (-.062, -.125), (.062, -.125), (.062, 0)], .008, .002).at((0, 1.330, -.300), deg=(200, 0, 6)), 'tag', 'tag', line=.4, contact=0)

# ---- gloves. The left one; the right one is its mirror picture
O = np.array([-GX, GY, GZ]); at = lambda *p: tuple(O + p)                                                                         # noqa: E731
G = Sculpt(res=.0115, zone='leather', bone='fistL')
G.add(ell(at(0, .010, .060), (.172, .150, .185))).add(ell(at(-.005, .030, .125), (.176, .140, .140)), .05).add(ell(at(0, -.070, .085), (.150, .100, .135)), .045)
G.add(cone(at(0, 0, -.11), at(0, 0, .0), .108, .130), .05, 'leather', 'gloveL')
G.groove(box(at(0, -.052, .200), (.20, .006, .13), 0, (18, 0, 0)), .016, .010)                                                     # the roll of the fingers
G.add(cone(at(.130, -.030, -.020), at(.160, -.045, .110), .058, .068), .014).add(ell(at(.150, -.050, .135), (.066, .058, .062)), .02)
G.add(cone(at(0, 0, -.135), at(0, 0, -.27), .118, .150), .010, 'cuff', 'gloveL').add(torus(at(0, 0, -.128), .112, .019, (90, 0, 0)), .008, 'piping', 'gloveL').cut(box(at(0, 0, -.80), (.4, .4, .5)), .010, 'piping', 'gloveL').cut(cone(at(0, 0, -.20), at(0, 0, -.44), .100, .150), .012, 'lining', 'gloveL')
G.disp(lambda P: .0045 * np.sin(np.arctan2(P[:, 1] - GY, P[:, 0] + GX) * 9 + 1) * ss(GZ - .02, GZ - .09, P[:, 2]) * ss(GZ - .13, GZ - .10, P[:, 2]))
f.sculpt('gloveL', G, tris=1050, weights=Soft(.07), maxedge=.13)
f.add('laceL', pipe([at(.095, -.055, -.215), at(.140, -.085, -.225), at(.150, -.165, -.225), at(.135, -.250, -.215), at(.150, -.315, -.205)], .0125, 5, 8, cap='flat'), 'cord', Chain(['laceL', 'lace1L'], at(.15, -.32, -.2)), wobble=.8, line=.7, contact=0)
f.add('bowL', merge(globe(at(.108, -.050, -.215), .024, 6, 4), pipe([at(.110, -.045, -.215), at(.165, -.005, -.225), at(.180, -.055, -.225), at(.115, -.055, -.215)], .0115, 4, 7, cap='flat'), pipe([at(.095, -.065, -.215), at(.115, -.130, -.230), at(.070, -.140, -.225), at(.095, -.065, -.215)], .0115, 4, 7, cap='flat')), 'cord', 'gloveL', line=.7, contact=.2)
f.mirror('gloveL', 'laceL', 'bowL')


def heart(n=9):
    a = np.linspace(0, np.pi, n); return np.stack([.0625 * 16 * np.sin(a) ** 3, .0625 * (13 * np.cos(a) - 5 * np.cos(2 * a) - 2 * np.cos(3 * a) - np.cos(4 * a))], 1)       # right half, top to tip, about 1 high and wide


H = heart(); whole = np.concatenate([H, (H * (-1, 1))[-2:0:-1]]); Z = np.array([(.0, .30), (.17, .10), (-.13, -.14), (.12, -.38), (.0, -.99)])
R_ = np.concatenate([H[1:-1], [(.02, -1.02)], Z[::-1][1:]]) + (.10, 0); L_ = np.concatenate([(H * (-1, 1))[1:-1], [(-.02, -1.02)], Z[::-1][1:]]) - (.10, 0)
pt, nn = G.ray(at(-.005, 1., .095), (0, -1, 0)); K = .098


def patch(o, side, deg=0.):                                                                                                       # sewn on the back of the hand, tip toward the wrist, bent over the knuckles
    m = plate([(x * K, y * K) for x, y in o], .016, .005, rings=2).at((0, 0, 0), deg=(-90, 0, 0)).at(deg=(0, deg, 0)); m = m.warp(lambda V: V + np.stack([0 * V[:, 0], -2.6 * V[:, 0] ** 2 - 2.4 * V[:, 2] ** 2, 0 * V[:, 0]], 1)); return m.at((side * abs(pt[0]), pt[1] + .010, pt[2]))


f.add('loveL', patch(whole, -1), 'heart', 'fistL', line=1.1, contact=.4); f.add('hateR', [patch(L_, 1, 9), patch(R_, 1, -9)], 'heart', 'fistR', line=1.1, contact=.4)
tear = [(0, -.040), (.018, -.036), (.028, -.018), (.024, .004), (.010, .034), (0, .056)]
for i, n in enumerate(('dropA', 'dropB', 'dropC')): f.add(n, turned(tear, 6).at((-.12 + .12 * i, 1.72, .05)), 'sweat', n, line=.7, contact=0)

# ---- colors: white satin, red hearts, cobalt gloves, everything else gold. Pink only where it hurts
f.coat('satin', '#f1f6ff', shade='#a99ae0', hi='#ffffff', shine=.35, scuff=.05, grime=.08, ao=.8, crease=.35, glow=.12); f.coat('lining', '#8a1650', shade='#2a0620', light=.2, crease=0, scuff=0, grime=0, ao=1.); f.coat('elastic', '#ff3f8e', shade='#a3146a', hi='#ffd0e4', shine=.25, scuff=0, grime=0, glow=.22, ao=.4)
f.coat('leather', '#2f62ff', shade='#18208c', hi='#b8dcff', shine=.55, scuff=.35, grime=.15); f.coat('cuff', '#fff3d6', shade='#b79ab8', shine=.15, scuff=.2, grime=.2); f.coat('piping', '#ffc21f', shade='#b8641a', shine=.4, scuff=0, grime=0, crease=.4); f.coat('cord', '#ffd23f', shade='#c2701a', hi='#fffbe0', scuff=0, grime=0, ao=.3, crease=.3)
f.coat('heart', '#ff2f4a', shade='#8e0f3c', hi='#ffc0b8', shine=.35, scuff=.1, grime=0); f.coat('tag', '#fffaf0', shade='#c8b0c8', scuff=0, grime=0, ao=.2, crease=0); f.coat('sweat', '#7fe4ff', shade='#2f9ae0', hi='#ffffff', shine=.9, glow=.35, scuff=0, grime=0, ao=0, crease=0)


@f.over
def print_(t):
    P = t.P; sa = t.at('satin'); y = P[:, 1]; s = np.sign(P[:, 0]); ax = np.abs(P[:, 0])
    # side stripes, hem tape, seam down the middle
    out = np.arctan2(P[:, 2] - .010, ax - .02 - .235 * ss(1.0, .55, y)); w = .070 + .03 * ss(1.1, .5, y); d = np.abs(out) * .30 - w; side = sa * (ax > .16); t.fill(side * t.edge(d - .020), '#ffc21f'); t.fill(side * t.edge(d - .006), '#2f62ff'); t.fill(side * t.line(d - .020, .0035), INK); t.fill(side * t.line(d - .006, .0022), INK)
    for q in (-1, 1):                                                                                                             # pulls in the cloth: from the crotch outward, and down from the gathers
        for a, b, c_ in (((.03, .775, .165), (.13, .835, .215), (.24, .850, .200)), ((.05, .725, .150), (.15, .745, .205), (.25, .735, .200)), ((.04, .770, -.20), (.14, .820, -.28), (.25, .850, -.24))): t.stroke([(q * a[0], *a[1:]), (q * b[0], *b[1:]), (q * c_[0], *c_[1:])], [.002, .0062, .001], '#a58fd0', on='satin', depth=8)
        for a in (12, 31, 47, 140, 160, 176): a = np.radians(a); t.stroke([(q * .34 * np.sin(a), yy, .285 * np.cos(a)) for yy in (1.215, 1.17, 1.10 + .02 * np.sin(a * 9))], [.005, .004, .001], '#a58fd0', on='satin', depth=8)
    h = sa * t.edge(y - .492); t.fill(h, '#ffc21f'); t.fill(sa * t.line(y - .492, .0035), INK)

    def one(cv, deg=0.):
        with cv.at((0, 0), 1, deg): cv.shape([(x * 36, z * 36) for x, z in whole], '#ff2f4a', 3.0, tone='#b8123c', depth=.35, smooth=False); cv.brush([(-19, 6), (-23, 14), (-17, 21)], 5, '#ffffff', taper=(.2, .2))
    rng = np.random.default_rng(3)
    for j, yy in enumerate((1.115, .965, .815, .665, .560)):
        for i in range(12):
            a = (i + .5 * (j % 2)) / 12 * TAU
            if abs(abs(np.sin(a)) - 1) < .06: continue                                                                             # the stripe lives there
            if yy > .80: p = np.array([.33 * np.sin(a), yy, .29 * np.cos(a) - .01]); n = np.array([np.sin(a), 0, np.cos(a)])
            else:
                if i >= 8 or yy < .6 and i % 2: continue
                q = -1 if i < 4 else 1; a = np.radians((-150, -30, 20, 160)[i % 4] * q + (25 if j % 2 else 0)); p = np.array([q * .225 + .20 * np.sin(a), yy, .013 + .20 * np.cos(a)]); n = np.array([np.sin(a), 0, np.cos(a)])
            t.decal(p, n, .125 * rng.uniform(.88, 1.08), lambda cv, g=rng.uniform(-24, 24): one(cv, g), on='satin', depth=.10)
    # the elastic: ribs and two pale threads
    e = t.at('elastic'); a = np.arctan2(P[:, 0] / RX, P[:, 2] / RZ); t.fill(e * (np.abs(y - 1.288) < .052) * t.edge((np.abs(np.mod(a / TAU * 56, 1) - .5) - .14) * .032), '#d01c70'); [t.fill(e * t.line(y - q, .0062), '#fff0f6') for q in (1.243, 1.333)]
    # gloves: stripe and stitches on the cuff, lacing on the inside, scars and a plaster
    c = t.at('cuff'); z = P[:, 2] - GZ; t.fill(c * t.edge(np.abs(z + .200) - .017), '#ff2f4a'); [t.fill(c * t.line(np.abs(z + .200) - .017, .0028), INK) for _ in (0,)]
    for x in (.045, .085): t.stitch([at(x, -.12, -.04), at(x + .005, -.125, -.09)], color='#ffd23f', w=.004, on='leather')
    t.stitch([at(np.sin(q) * .128, np.cos(q) * .128, -.092) for q in np.linspace(-2.2, 2.2, 24)], color='#ffd23f', w=.0045, on='leather')
    for p, q in (((-.15, .06, .17), (-.11, .11, .20)), ((-.165, .03, .14), (-.13, .09, .18)), ((.08, .12, .20), (.10, .06, .25))): t.stroke([at(*p), at(*q)], [.002, .0050, .002], '#b8dcff', on='leather')

    def plaster(cv):
        cv.shape([(-42, -13), (-47, 0), (-42, 13), (42, 13), (47, 0), (42, -13)], '#ffc9a0', 2.6, tone='#d87a5a', depth=.35); cv.put(cv.mask([(-15, -12), (-15, 12), (15, 12), (15, -12)]), '#ffe4c8'); [cv.put(cv.mask(ellipse((x, q), 2.0)), '#b85a48') for x in (-34, -26, 26, 34) for q in (-5, 5)]
    t.decal(at(.165, -.030, .13), (.9, .35, .3), .13, plaster, up=(0, .6, .8), on='leather'); 

    def tub(cv):                                                                                                                  # the care label: never wash
        cv.brush([(-34, 20), (-26, -22), (26, -22), (34, 20)], 5, '#3a2a78', taper=(0, 0), smooth=False); cv.brush([(-32, 12), (-16, 17), (0, 10), (16, 17), (32, 12)], 4, '#2f62ff', taper=(0, 0)); cv.brush([(-38, 34), (38, -34)], 6.5, '#ff2f4a', taper=(0, 0)); cv.brush([(-38, -34), (38, 34)], 6.5, '#ff2f4a', taper=(0, 0))
    for d in (1, -1): t.decal((0, 1.395, -.300 - .022), (0, .34 * d, -.94 * d), .105, tub, on='tag', depth=.05)


# ---- moves. A glove is told where its middle is, where the knuckles point and where its back looks; everything between two such poses is a blend
SW = [(['hemL', 'hemR'], 3.4, .30, .9), (['cordA', 'cordB'], 3.4, .25, .7), (['laceL', 'lace1L', 'laceR', 'lace1R'], 3.8, .32, .55), (['tag'], 4., .25, .8)]                # all faster than the bounce, or they swing up like propellers
v3 = lambda *a: np.array(a, float)                                                                                                # noqa: E731
HANG = (v3(.56, .62, .08), v3(.02, -1, .12), v3(.35, .1, .95)); LEAD = (v3(.17, 1.43, .56), v3(-.30, .92, .22), v3(.10, -.20, 1)); REAR = (v3(.20, 1.38, .36), v3(-.22, .95, .12), v3(.25, -.10, 1)); HIP = (v3(.50, .98, .10), v3(-.6, -.5, .5), v3(.5, .6, .6))
mix3 = lambda A, B, k: tuple(a + (b - a) * k for a, b in zip(A, B))                                                               # noqa: E731


def hand(p, q, pose, size=1., curl=0., lay=0.):                                                                                           # pose: (out, up, ahead), knuckles, back; out = away from the middle
    s = -1 if q == 'L' else 1; m = v3(s, 1, 1); c, d, b = pose[0] * m, pose[1] * m, pose[2] * m; d = d / np.linalg.norm(d); b = b - d * (b @ d); b /= np.linalg.norm(b); M = np.stack([np.cross(b, d), b, d], 1)
    p.move('glove' + q, *(c - d * .12 * 1.14 * size - v3(s * GX, GY, GZ - .12))); p.turn('glove' + q, M); size *= 1.14; p.size('glove' + q, size); p.rot('fist' + q, curl); u = M @ v3(-s, 0, 0); h = np.hypot(u[0], u[2]); p.face('lace' + q, about((-u[2], 0, u[0]), -24 * h - 62 * lay) if h > .05 else None)


def dry(p, k=0., t=0., at_=None):                                                                                                 # sweat: hidden unless k > 0
    for i, n in enumerate(('dropA', 'dropB', 'dropC')):
        h = (t - .12 * i) / .55 if k > 0 else -1
        if 0 < h < 1: s = np.sin(np.pi * min(1, h * 1.15)) if h < .87 else .01; a = (i - 1) * .9 + .5; p.move(n, (.10 + .42 * h) * np.sin(a) * 1.2 + .12 - .12 * i, .10 + .75 * h - 1.55 * h * h, .10 + .30 * h * np.cos(a)); p.size(n, max(.01, k * 1.25 * s))
        else: p.size(n, .01); p.hid = getattr(p, 'hid', []) + [n]


def under(fn):
    """Wraps a move: drops nobody sees now are parked just under the floor, however high it jumps."""
    def go(p, t, u):
        fn(p, t, u); A, T = p.world(); i = p.sk.i('chest'); at_ = np.linalg.inv(A[i]) @ (v3(0, -.08, 0) - T[i]) + p.sk.head[i]
        for n in getattr(p, 'hid', []): k = p.sk.i(n); p.c[k, 3:6] = at_ - p.sk.head[k]
        p._w = None
    return go


def tired(p, t, u, k=1., n=2):                                                                                                    # out of breath: waist going in and out, everything hangs
    b = wave(u, n); p.rot('body', (13 + 4 * b) * k); p.move('body', y=(-.10 + .022 * b) * k, z=-.03 * k); p.size('head', 1 + (.05 + .055 * b) * k, 1 - .06 * k, 1 + (.05 + .075 * b) * k); p.rot('head', (10 + 3 * b) * k); p.move('head', y=-.02 * k)
    p.rot('legL', -10 * k, 0, 3 * k); p.rot('legR', -10 * k, 0, -3 * k); p.rot('chest', 6 * k)


def hop(p, u, n=2, h=.075, side=.045):                                                                                            # on invisible toes
    x = np.mod(u * n, 1); a = np.sin(np.pi * x); y = h * a; sq = .05 * np.cos(TAU * x); p.move('root', side * wave(u, 1), y); p.size('body', 1 + sq * .7, 1 - sq, 1 + sq * .7)
    for q, s in (('L', 1), ('R', -1)): p.rot('leg' + q, -8 + 10 * s * wave(u, n / 2), 0, -s * 3); p.rot('hem' + q, -14 * a + 6)


def up_(p, t, u, k=1., n=2):                                                                                                       # gloves up
    b = wave(u, n, .1); l = (LEAD[0] + v3(.02 * wave(u, 1), .030 * b, .045 * wave(u, n, .3)), LEAD[1], LEAD[2]); r = (REAR[0] + v3(0, .026 * wave(u, n, .35), .02 * b), REAR[1], REAR[2]); return l, r


def stand(p, k=1.): p.rot('body', 9 * k, -20 * k); p.rot('chest', 0, -6 * k); p.size('head', 1 - .045 * k, 1, 1 - .045 * k); p.rot('head', -4 * k)                                                             # noqa: E302,E704


def idle(p, t, u):
    tired(p, t, u); s = wave(u, 1); w = key(u, (.44, 0), (.56, 1, 'back'), (.62, 1), (.72, 1.0), (.90, 0, 'ease')); x = ramp(u, .60, .72)
    hand(p, 'L', (HANG[0] + v3(.02 * s, .015 * wave(u, 2, .1), .06 * wave(u, 1, .1)), HANG[1] + v3(0, 0, .25 * wave(u, 1, .15)), HANG[2]), curl=24)
    brow = (v3(-.14 + .42 * x, 1.70, .30 - .06 * x), v3(-1 + .5 * x, .35 + .3 * x, .1), v3(0, .25, 1)); hand(p, 'R', mix3((HANG[0] + v3(.02 * s, .015 * wave(u, 2, .1), .06 * wave(u, 1, .6)), HANG[1] + v3(0, 0, .25 * wave(u, 1, .65)), HANG[2]), brow, w), curl=24 * (1 - w)); dry(p, 1., t - .64 * 2.8)
    p.rot('body', 0, 0, 3 * wave(u, 1, .1))


f.clip('idle', 2.8, loop=True, fn=under(idle), follow=SW)


def guard(p, t, u): hop(p, u); stand(p); l, r = up_(p, t, u); hand(p, 'L', l); hand(p, 'R', r); p.rot('body', 0, 0, 4 * wave(u, 1)); dry(p)                                                                    # noqa: E302,E704


f.clip('guard', .84, loop=True, fn=under(guard), events=[(.01, 'step'), (.43, 'step')], follow=SW)


def move(p, t, u):                                                                                                                # a shuffle, gloves half way
    hop(p, u, 2, .09, .02); stand(p, .6); l, r = up_(p, t, u); low = (v3(.34, 1.05, .34), v3(-.2, .35, 1), v3(.2, 1, 0)); hand(p, 'L', mix3(l, low, .55)); hand(p, 'R', mix3(r, low, .7)); s = wave(u, 1)
    p.rot('legL', 24 * s); p.rot('legR', -24 * s); p.rot('hemL', 14 * wave(u, 1, -.12)); p.rot('hemR', -14 * wave(u, 1, -.12)); p.rot('body', 8, 7 * s, 3 * s); dry(p)


f.clip('move', .68, loop=True, fn=under(move), events=[(.01, 'step'), (.35, 'step')], follow=SW)


def spawn(p, t, u):                                                                                                               # lies there folded, the elastic snaps, it fills; gloves up, bump, bump
    o = key(t, (0, 0), (.20, 0), (.24, -.05), (.44, 1.12, 'out'), (.60, 1, 'ease')); fl = .06 + .94 * max(0., o); p.move('body', y=(-.86) * (1 - min(1, o)) + .14 * bump(t, .28, .60)); p.size('body', 1.12 - .12 * min(1, o), fl, 1.12 - .12 * min(1, o)); p.size('head', 1 + .30 * bump(t, .26, .52), 1, 1 + .30 * bump(t, .26, .52)); p.rot('body', 0, 360 * ramp(t, .22, .56))
    r = ramp(t, .34, .62); dn = ramp(t, .98, 1.18); hit = bump(t, .60, .74) * .16 + bump(t, .78, .92) * .16; fold = (v3(.60, .20, .25), v3(-.2, .02, 1), v3(.1, 1, 0)); bang = (v3(.32 - hit, 1.42, .42), v3(-1, .15, .1), v3(0, .3, 1))
    for q in 'LR': hand(p, q, mix3(mix3(fold, bang, r), HANG, dn), curl=24 * dn, lay=1 - r)
    if dn > 0: tired(p, 0, 0, dn)
    dry(p)


f.clip('spawn', 1.18, fn=under(spawn), events=[(.24, 'pop'), (.70, 'ding'), (.88, 'ding')], follow=SW)


def hurt(p, t, u):                                                                                                                # doubled up around the punch
    k = key(t, (0, 0), (.06, 1, 'out'), (.25, 0, 'ease')); tired(p, 0, 0); p.rot('body', -26 * k, 10 * k); p.move('root', z=-.12 * k); p.size('head', 1 + .24 * k, 1 - .1 * k, 1 + .10 * k); p.rot('legL', -34 * k); p.rot('legR', -30 * k)
    for q, s in (('L', 1), ('R', -1)): hand(p, q, mix3(HANG, (v3(.72, 1.0 + .1 * s, .42), v3(.3, .3, 1), v3(.2, 1, -.2)), k), curl=24)
    dry(p)


f.clip('hurt', .25, fn=under(hurt), follow=SW)


def stun(p, t, u):                                                                                                                # the elastic is gone: down round the ankles, the waistband rolls like a coin, gloves on noodles
    a = u * TAU; p.move('body', y=-.49); p.size('body', 1.10, .78, 1.10); p.rot('body', 9 * np.cos(a), 0, 9 * np.sin(a)); p.size('head', 1.16, .9, 1.16); p.rot('head', 13 * np.cos(a - .7), 0, 13 * np.sin(a - .7)); p.move('head', y=-.05)
    for q, s, h in (('L', -1, 0.), ('R', 1, np.pi)): w = a + h; hand(p, q, (v3(.62 + .07 * np.cos(w), .60 + .07 * np.sin(2 * w), .16 + .12 * np.sin(w)), v3(.3 * np.cos(w), -1, .25 * np.sin(w)), v3(.35, .1, .95)), curl=38)
    p.rot('legL', 0, 0, -6); p.rot('legR', 0, 0, 6); p.move('root', .05 * np.sin(a), 0, .05 * np.cos(a)); dry(p, 1., np.mod(t, .8))


f.clip('stun', 1.6, loop=True, fn=under(stun), follow=SW)


def taunt(p, t, u):                                                                                                               # pulls its own elastic out, lets it snap, bangs its gloves: come on then
    g = ramp(t, 0, .14) * (1 - ramp(t, 1.16, 1.34)); tired(p, 0, 0, 1 - g); pull = key(t, (.16, 0), (.46, 1, 'ease'), (.52, 1), (.56, -.35, 'out'), (.64, .16), (.74, 0)); r = ramp(t, .04, .18) * (1 - ramp(t, .54, .66)); b = ramp(t, .60, .74) * (1 - ramp(t, 1.16, 1.34))
    p.size('head', 1 + .42 * pull, 1, 1 - .10 * pull); p.rot('body', (-7 + 5 * pull) * g, 0, 5 * np.sin(t * 24) * b); p.move('root', y=.07 * abs(np.sin(t * 12)) * b); hit = .17 * max(bump(t, .74, .90), bump(t, .92, 1.08))
    grab = (v3(.52 + .24 * pull + .25 * bump(t, .52, .66), 1.27 - .04 * pull, .10), v3(-1, .05, .15), v3(.1, 1, .1)); bang = (v3(.33 - hit, 1.45, .44), v3(-1, .15, .1), v3(0, .3, 1))
    for q in 'LR': hand(p, q, mix3(mix3(HANG, grab, r), bang, b), curl=24 * (1 - g))
    dry(p)


f.clip('taunt', 1.35, fn=under(taunt), events=[(.55, 'snap'), (.82, 'ding'), (1.0, 'ding')], follow=SW)


def die(p, t, u):                                                                                                                 # the elastic bursts, the trunks sail up and come down as laundry; glove, glove
    k = ramp(t, .02, .16); tired(p, 0, 0, 1 - k); o = ramp(t, .14, .62); y = key(t, (0, 0), (.24, .42, 'out'), (.72, -.86, 'in'), (.80, -.84), (.88, -.86)); p.move('body', y=y); p.rot('body', -90 * o, 0, 0); p.rot('body', 0, 0, 24 * np.sin(t * 9) * o * (1 - ramp(t, .6, .76)))
    z = 1 - .84 * ramp(t, .50, .78); p.size('body', 1 + .06 * ramp(t, .5, .8), 1, z); e = key(t, (0, 0), (.08, .55, 'out'), (.30, .12), (.8, .10)); p.size('head', 1 + e, 1 - .3 * k, 1 + e * .6); p.rot('legL', 0, 0, -9 * o); p.rot('legR', 0, 0, 12 * o)
    for q, s, d in (('L', -1, .0), ('R', 1, .20)): a = key(t, (0, 0), (.20 + d, .30, 'out'), (.60 + d, -.40, 'in'), (.70 + d, -.33, 'out'), (.80 + d, -.40, 'in')); h = ramp(t, .30 + d, .60 + d); hand(p, q, mix3((HANG[0] + v3(.10 * h, a, .10 * h), HANG[1], HANG[2]), (HANG[0] + v3(.14, a + .02, .16), v3(.5, .02, 1), v3(.1, 1, 0)), h), curl=24, lay=h)
    dry(p)


f.clip('die', 1.15, fn=under(die), events=[(.05, 'snap'), (.60, 'fall'), (.72, 'fall'), (.80, 'fall')], follow=SW)


def base(p, k=1.): stand(p, k); p.rot('legL', -8); p.rot('legR', -8); dry(p)                                                      # guard without the bounce  # noqa: E302,E704


DRAW = (v3(.36, 1.36, -.12), v3(-.15, .10, 1), v3(.25, 1, 0)); LONG = (v3(.02, 1.40, 1.62), v3(-.04, .02, 1), v3(.1, 1, 0))


def tell_jab(p, t, u): k = key(t, (0, 0), (.30, 1.06, 'back'), (.5, 1)); base(p); p.rot('body', -10 * k, -24 * k); p.move('root', z=-.10 * k, y=-.03 * k); hand(p, 'L', mix3(LEAD, DRAW, k), 1 + .10 * k); hand(p, 'R', (REAR[0] + v3(-.02, .02, .10 * k), REAR[1], REAR[2])); p.move('gloveL', x=.008 * np.sin(t * 70) * k)      # noqa: E302,E704


f.clip('tell_jab', .5, fn=under(tell_jab), follow=SW)


def do_jab(p, t, u):
    k = 1 - ramp(t, 0, .10); o = key(t, (0, 0), (.13, 1.04, 'in'), (.19, 1), (.40, 0, 'ease')); base(p); p.rot('body', -10 * k + 10 * o, -24 * k + 30 * o); p.move('root', z=-.10 * k + .10 * o, y=-.03 * k)
    hand(p, 'L', mix3(mix3(LEAD, DRAW, k), LONG, o), 1 + .10 * k + .16 * o); hand(p, 'R', (REAR[0] + v3(-.02, .02, .10 * k), REAR[1], REAR[2])); p.size('head', 1 - .08 * o, 1 + .05 * o, 1 + .10 * o)


f.clip('do_jab', .45, fn=under(do_jab), events=[(.02, 'swing'), (.14, 'strike')], follow=SW)
BACK = (v3(1.02, 1.28, -.34), v3(.75, .10, .65), v3(.1, 1, .1))


def tell_hook(p, t, u): k = key(t, (0, 0), (.14, -.12), (.42, 1.06, 'back'), (.6, 1)); base(p); p.rot('body', 4 * k, 46 * k, 8 * k); p.rot('chest', 0, 14 * k); p.move('root', x=.10 * k, y=-.07 * k); hand(p, 'R', mix3(REAR, BACK, k), 1 + .22 * max(0, k)); hand(p, 'L', mix3(LEAD, (v3(.10, 1.40, .62), v3(-.3, .8, .4), v3(.1, -.4, 1)), k)); p.move('gloveR', y=.010 * np.sin(t * 66) * k)  # noqa: E302,E704


f.clip('tell_hook', .6, fn=under(tell_hook), follow=SW)


def do_hook(p, t, u):                                                                                                             # all the way round; the swing takes the trunks along and winds them up
    s = key(t, (0, 0), (.24, 1, 'in'), (.40, 1.45, 'out')); e = ramp(t, .44, .80); k = 1 - ramp(t, 0, .16); g = 1 - e; base(p, g); a = np.radians(100 - 118 * s); r = 1.02 + .42 * np.sin(np.pi * min(1, s)); tired(p, 0, 0, e)
    p.rot('body', 4 * k, (46 - 88 * min(s, 1.45)) * g, 8 * k); p.rot('body', 0, -360 * ramp(t, .22, .62)); p.rot('chest', 0, 14 * k); p.move('root', x=.10 * k, y=-.07 * k + .10 * bump(t, .16, .44)); sw = (v3(r * np.sin(a), 1.30 + .06 * s, r * np.cos(a) + .02), v3(-np.cos(a) * .8 + .3 * np.sin(a), .05, np.sin(a) * .8 + .5 * np.cos(a)), v3(.05, 1, .1))
    hand(p, 'R', mix3(mix3(sw, BACK, k * (1 - min(1, s * 3))), HANG, e), 1 + .22 * g, 24 * e); hand(p, 'L', mix3((v3(.10 + .3 * ramp(t, .1, .4), 1.40 - .2 * ramp(t, .1, .4), .62 - .4 * ramp(t, .1, .4)), v3(-.3, .8, .4), v3(.1, -.4, 1)), HANG, e), 1, 24 * e)


f.clip('do_hook', .85, fn=under(do_hook), events=[(.03, 'swing'), (.19, 'strike')], follow=SW)
LOW = (v3(.46, .735, -.30), v3(0, -.25, 1), v3(.3, -1, -.2))


def tell_upper(p, t, u):                                                                                                          # the big one: two turns of the windmill, sinks, and the glove swells
    w = ramp(t, .04, .14) * (1 - ramp(t, .62, .74)); k = key(t, (.58, 0), (.82, 1.05, 'back'), (1., 1)); a = -TAU * 2 * ramp(t, .04, .72) - 1.2; base(p); g = 1 + .75 * ramp(t, .10, .92); wh = (v3(.52, 1.30 + .52 * np.sin(a), .02 + .52 * np.cos(a)), v3(0, np.sin(a) + .01, np.cos(a)), v3(.9, np.cos(a) * .5, -np.sin(a) * .5))
    p.rot('body', 12 * k, 34 * k, 6 * k); p.move('root', y=-.17 * k); p.size('body', 1 + .10 * k, 1 - .16 * k, 1 + .10 * k); p.size('head', 1 + .10 * k, 1, 1 + .10 * k); hand(p, 'R', mix3(mix3(REAR, wh, w), LOW, k), g); hand(p, 'L', mix3(LEAD, (v3(.22, 1.30, .60), v3(-.2, .6, .7), v3(.1, -.6, .8)), k)); p.move('gloveR', x=.014 * np.sin(t * 70) * k)


f.clip('tell_upper', 1., fn=under(tell_upper), events=[(.10, 'swing'), (.42, 'swing')], follow=SW)


def do_upper(p, t, u):
    s = key(t, (0, 0), (.17, 1, 'in'), (.32, 1.25, 'out')); k = 1 - ramp(t, 0, .14); e = ramp(t, .52, .92); g = 1 - e; base(p, g); tired(p, 0, 0, e); a = np.radians(-150 + 170 * s); arc = (v3(.40 - .36 * min(1, s), 1.25 + .98 * np.sin(np.radians(-62 + 126 * s)), .30 + 1.02 * np.cos(np.radians(-88 + 108 * s)) * min(1, .35 + s)), v3(0, np.sin(np.radians(-10 + 95 * min(1, s))), np.cos(np.radians(-10 + 95 * min(1, s)))), v3(.2, -np.cos(np.radians(95 * min(1, s))), np.sin(np.radians(95 * min(1, s))) + .1))
    p.rot('body', 12 * k - 16 * bump(t, .08, .6), 34 * k); p.rot('body', 0, -360 * ramp(t, .14, .58)); air = key(t, (.08, 0), (.30, .42, 'out'), (.56, 0, 'in')); p.move('root', y=-.17 * k + air); l = .16 * bump(t, .08, .34) - .16 * k - .14 * bump(t, .54, .70); p.size('body', 1 - l * .6, 1 + l, 1 - l * .6); p.rot('hemL', -20 * bump(t, .3, .6)); p.rot('hemR', -20 * bump(t, .3, .6))
    hand(p, 'R', mix3(mix3(arc, LOW, k * (1 - min(1, 3 * s))), HANG, e), 1 + .75 * (1 - ramp(t, .34, .80)), 24 * e); hand(p, 'L', mix3(mix3((v3(.22, 1.30, .60), v3(-.2, .6, .7), v3(.1, -.6, .8)), (v3(.62, 1.0, -.05), v3(.4, -.6, .5), v3(.4, .5, .6)), ramp(t, .05, .25)), HANG, e), 1, 24 * e)


f.clip('do_upper', .95, fn=under(do_upper), events=[(.03, 'swing'), (.13, 'strike'), (.56, 'land')], follow=SW)

f.hit('body', 'capsule', [.36, .76], (0, -.08, 0)); f.hit('head', 'box', [.76, .21, .66], (0, .05, 0), 'weak')
for q in 'LR': f.hit('fist' + q, 'sphere', [.21], (0, 0, .05), 'armor', 'guard')
f.point('mouth', 'head', (0, 1.32, 0), model=True); f.point('band', 'head', (0, 1.29, .16), model=True)
for q, s in (('L', -1), ('R', 1)): f.point('glove' + q, 'fist' + q, (s * GX, GY, GZ + .20), model=True)

if __name__ == '__main__': f.main()

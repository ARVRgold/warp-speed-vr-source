"""MISTER BLISTER: the mascot of the mall, a foot on roller skates. Foam, air and a very large smile that opens like the trunk of a car. The zip in front has never closed properly, and the one inside would like to say hello."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))                                                    # noqa: E401,E702
from _f7 import *                                                                                                                 # noqa: F401,F403
from _f4 import manyhits

f = Foe('misterblister', 'MISTER BLISTER', 'He is on a roll. Mind the toes.', floor=FLOOR, size=4.5, radius=1.35, height=4.75, tex=2048, pen=.0130, accent='#ff6a96', stats=dict(hp=3000, speed=3.), stride=1.80, aim='head', aimLimit=(30, 12), outline=1.9, pitch=8); manyhits()
B = Biped(f, (0, 1.34, -.05), (0, 1.60, -.05), (0, 2.88, -.60), (0, 2.20, -.10), (-.82, 1.98, .02), (-1.34, 1.66, .04), (-1.52, 1.10, .14), (-.40, 1.34, -.02), (-.46, .88, .06), (-.46, .46, -.02))
TOE = [(-.78, 3.70, .06, .330, .52, 10), (-.22, 3.80, .04, .205, .48, 4), (.20, 3.74, .03, .190, .44, -3), (.58, 3.62, .02, .178, .40, -9), (.92, 3.44, .0, .165, .36, -17)]     # place, thickness, length, tilt of each toe; the big one first (its left)
for i, (x, y, z, r, l, a) in enumerate(TOE): f.bone('toe%d' % i, 'head', (x, y - .12, z))
bt = TOE[0]; BL = V3(bt[0] + .02, bt[1] + .44, bt[2] + .26); f.bone('blister', 'toe0', BL)
ZP = V3(0, 1.21, .60); f.bone('belly', 'chest', (0, 1.60, -.05)); f.bone('zipL', 'belly', ZP); f.bone('zipR', 'belly', ZP); f.bone('slider', 'belly', ZP + (0, .86, .12)); f.bone('valve', 'belly', (0, 1.66, .42)); f.bone('sock', 'belly', (.0, 2.30, -.72)); f.bone('tong', 'belly', (0, 2.24, -.25))
f.bone('imp', 'root', (0, 0, 0)); f.bone('impH', 'imp', (0, .84, 0)); f.bone('impL', 'imp', (-.17, .76, 0)); f.bone('impR', 'imp', (.17, .76, 0)); f.bone('impHL', 'impL', (-.40, .62, .03)); f.bone('impHR', 'impR', (.40, .62, .03)); f.bone('hatT', 'impH', (0, 1.24, 0))
EX, EYY = .40, 3.13
f.bone('eyeL', 'head', (-EX, EYY, .42)); f.bone('eyeR', 'head', (EX + .04, EYY - .04, .42)); f.bone('lidL', 'head', (-EX, EYY, .42)); f.bone('lidR', 'head', (EX + .04, EYY - .04, .42))
for s in 'LR':
    for k in 'FB': f.bone('wh' + k + s, 'foot' + s, ((-.46, .46)[s == 'R'], .15, (.30, -.28)[k == 'B']))


# ---- a foot, seen from the sole, cut in two along its smile
def smile(x): x = abs(x); return 2.40 + .42 * (min(x, .9) / .9) ** 2 + .22 * max(0, x - .9)                                       # noqa: E302


def foot(S, bone):
    S.add(ell((.02, 1.74, -.02), (.86, .74, .70)), 0, 'skin', bone).add(ell((.15, 2.33, -.04), (.80, .74, .56)), .26, 'skin', bone).add(ell((.02, 3.06, -.04), (1.12, .60, .48)), .28, 'skin', bone).add(ell((-.52, 3.26, .02), (.62, .56, .47)), .18, 'skin', bone)
    return S


XS = np.linspace(-1.6, 1.6, 41); up_ = [(x, smile(x)) for x in XS]; ABOVE = extrude((0, 0, 0), up_ + [(1.6, 5.5), (-1.6, 5.5)], 3., 0.); BELOW = extrude((0, 0, 0), [(-1.6, .2), (1.6, .2)] + up_[::-1], 3., 0.)
XB = np.linspace(-.94, .94, 25); BAND = extrude((0, 0, 1.16), [(x, smile(x) - .17 * (1 - (abs(x) / .95) ** 4)) for x in XB] + [(x, smile(x) + .17 * (1 - (abs(x) / .95) ** 4)) for x in XB[::-1]], .95, 0.)
SF = foot(Sculpt(res=.036, zone='skin', bone='belly'), 'belly')


def surf(x, y, S=SF, z1=1.4):                                                                                                     # z of the front skin at (x, y)
    x, y = np.broadcast_arrays(np.asarray(x, float), np.asarray(y, float)); sh = x.shape; Z = np.linspace(z1, -.4, 91); P = np.stack([np.repeat(x.ravel(), 91), np.repeat(y.ravel(), 91), np.tile(Z, x.size)], 1); d = np.asarray(S(P)).reshape(-1, 91); i = np.argmax(d < 0, 1); return Z[np.where((d < 0).any(1), i, 90)].reshape(sh)


S = foot(Sculpt(res=.034, zone='skin', bone='belly'), 'belly'); S.cut(ABOVE, .02, 'mouth').cut(BAND, .02, 'mouth').cut(ell((0, 1.66, .74), (.265, .47, .46)), .02, 'inside'); f.sculpt('lower', S, tris=1420, weights=Soft(.05), dens=1.0)
S = foot(Sculpt(res=.034, zone='skin', bone='head'), 'head'); S.cut(BELOW, .02, 'mouth').cut(BAND, .02, 'mouth').add(ell((-EX, EYY, .36), (.35, .33, .13)), .04, 'eyebag').add(ell((EX + .04, EYY - .04, .36), (.29, .28, .13)), .04, 'eyebag')
for x, y, z, r, l, a in TOE: d = rot((0, 0, a)) @ V3(0, 1, 0); S.add(ball(V3(x, y - .16, z) - d * .10, r * .80), .10, 'skin', 'head')
f.sculpt('upper', S, tris=1640, weights=Soft(.05), dens=1.0)
for i, (x, y, z, r, l, a) in enumerate(TOE):
    d = rot((0, 0, a)) @ V3(0, 1, 0); p0 = V3(x, y - .14, z); S = Sculpt(res=.022, zone='skin', bone='toe%d' % i); S.add(cone(p0, p0 + d * (l - r * .55), r * .86, r * .84)).add(ball(p0 + d * (l - r * .10) + (0, 0, .02), r), .06); S.groove(cyl(p0 + d * .10 + (0, 0, 0), .012, 2., .0, (0, 0, a)), .012, .014) if False else None; f.sculpt('toe%d' % i, S, tris=(280, 180, 170, 160, 150)[i], dens=1.05, contact=.5)
    n0 = p0 + d * (l + r * .06) + (0, 0, -r * .72); R_ = rot((-34, 0, 0)); f.add('nail%d' % i, globe((0, 0, 0), (r * .66, r * .72, r * .30), 10, 6).at(R=rot((0, 0, a)) @ rot((24, 0, 0))).at(n0), 'nail', 'toe%d' % i, line=.8, contact=.4)
f.add('blister', merge(globe(BL, (.235, .225, .215), 14, 8)), 'blister', 'blister', line=.9, contact=0, dens=1.3); f.add('blring', ring(BL + (0, -.01, -.08), .225, .040, 14, 5, (74, 0, 0)), 'sore', 'toe0', line=.6, contact=.3)

# ---- lips, tombstone teeth, tongue
xs = np.linspace(-.80, .90, 15); lip = lambda o: np.stack([xs, [smile(x) + o * (1 - (abs(x - .05) / .90) ** 4) for x in xs], 0 * xs], 1)                # noqa: E731
for nm, o, b in (('lipU', .20, 'head'), ('lipD', -.20, 'belly')): P = lip(o); P[:, 2] = surf(P[:, 0], P[:, 1]) - .005; f.add(nm, pipe(P, list(.030 + .042 * np.clip(1 - (np.abs(xs - .05) / .88) ** 2, 0, 1)), 6, 16, up=(0, 0, 1)), 'lip', b, line=.9, contact=.5)
for nm, o, b, n, sz, ou, sd in (('teethU', .17, 'head', 8, .250, -1, 3), ('teethD', -.17, 'belly', 7, .205, 1, 5)): x_ = np.linspace(-.70, .80, 9); P = np.stack([x_, [smile(x) + o for x in x_], surf(x_, [smile(x) for x in x_]) - .095], 1); f.add(nm, teeth(P, n, sz, (0, ou, .02), .098, seed=sd, sharp=False, k=6, jitter=.10, gap=.02, flat=.42, shrink=.30, skip=((5,) if nm == 'teethU' else ())), 'tooth', b, line=.8, contact=0, dens=1.1)
f.add('goldie', teeth(np.stack([x_, [smile(x) + .17 for x in x_], surf(x_, [smile(x) for x in x_]) - .095], 1), 8, .250, (0, -1, .02), .098, seed=3, sharp=False, k=6, jitter=.10, gap=.02, flat=.42, shrink=.30, skip=tuple(i for i in range(8) if i != 5)), 'gold', 'head', line=.8, contact=.4)
f.add('tongue', globe((0, 2.33, .02), (.40, .13, .46), 14, 7).warp(lambda V: V + np.stack([0 * V[:, 0], .10 * (V[:, 2] / .46) ** 2 - .06 * np.exp(-(V[:, 0] / .08) ** 2), 0 * V[:, 0]], 1)), 'tongue', 'tong', line=.7, contact=.3)
# ---- face
zf = surf([-EX, EX + .04], [EYY, EYY - .04]); r1, r2 = .285, .235
zeye(f, 'ballL', (-EX, EYY, zf[0] - .02), r1, 'eyeL', (-2, -6, 0), .74, '#18b8ff', .44, .50, lid='lid', lidopen=20, lidbone='lidL', tilt=-8, n=14, glow=.4, dens=1.3); zeye(f, 'ballR', (EX + .04, EYY - .04, zf[1] + .01), r2, 'eyeR', (-2, 6, 0), .74, '#18b8ff', .40, .50, lid='lid', lidopen=2, lidbone='lidR', tilt=10, n=14, glow=.4, dens=1.3)
f.add('brows', merge(pipe([(-.76, 3.40, surf(-.76, 3.40) + .02), (-.44, 3.55, surf(-.44, 3.55) + .05), (-.12, 3.42, surf(-.12, 3.42) + .05)], [.035, .070, .045], 7, 9), pipe([(.80, 3.36, surf(.80, 3.36) + .02), (.52, 3.56, surf(.52, 3.52) + .07), (.20, 3.46, surf(.20, 3.46) + .05)], [.035, .065, .045], 7, 9)), 'brow', 'head', line=.8, contact=.4)
# ---- the zip and what is behind it
v0, v1 = 1.21, 2.09
def flap(s):                                                                                                                      # noqa: E302
    def P(u, v): y = v0 + (v1 - v0) * v; w = .06 + .30 * np.sin(np.pi * np.clip(.12 + .80 * v, 0, 1)) ** .8; x = s * w * u; return np.stack([x, y, surf(x, y) + .016 + .012 * (1 - u)], 1)
    return sheet(P, 5, 9, .030, zones=(('skin', 'inside') if s > 0 else ('inside', 'skin')))


for q, s in (('L', -1), ('R', 1)):
    f.add('flap' + q, flap(s), 'skin', 'zip' + q, line=.35, contact=.1); f.add('tape' + q, sheet(lambda u, v, s=s: (lambda y, w: np.stack([s * (-.030 * w + (.075 + .030 * w) * u), y, surf(0. * y, y) + .040 - .012 * u], 1))(v0 + .02 + (v1 - v0 - .04) * v, np.where(np.round(v * 20).astype(int) % 2 == (s > 0), 1., -.6)), 1, 20, .045), 'zip', 'zip' + q, line=.6, contact=.3)
f.add('slider', merge(rounded((.13, .15, .07), .025, at=ZP + (0, .86, .0) * V3(1, 1, 1) + (0, 0, float(surf(0., 2.05)) - .60 + .06)), pipe([(0, 2.02, float(surf(0., 2.05)) + .10), (-.05, 1.93, float(surf(0., 1.95)) + .10), (0, 1.84, float(surf(0., 1.9)) + .10), (.05, 1.93, float(surf(0., 1.95)) + .10), (0, 2.02, float(surf(0., 2.05)) + .10)], .018, 6, 13)), 'gold', 'slider', line=.8, contact=.4)
f.add('valve', merge(globe((0, 1.62, .40), (.19, .19, .13), 12, 6), ring((0, 1.62, .42), .20, .045, 12, 5, (90, 0, 0))), 'valve', 'valve', line=.8, contact=0, dens=1.2)
# ---- back: a sock that came down
f.add('cuff', turned([(.30, 2.02), (.40, 2.06), (.42, 2.16), (.37, 2.24), (.42, 2.32), (.43, 2.44), (.36, 2.50), (.26, 2.47), (.22, 2.36), (0, 2.34)], 14, zones=['sock'] * 7 + ['inside'] * 2).at((0, -2.2, 0)).at(deg=(-66, 0, 0)).at((0, 2.18, -.60)), 'sock', 'sock', line=1., contact=.5)

# ---- arms, gloves, legs, skates
S = Sculpt(res=.024, zone='skin', bone='armL'); H = B.ha; d = (H - B.el) / np.linalg.norm(H - B.el); S.add(cone(B.sh, B.el, .175, .125)).add(cone(B.el, H, .125, .105), .03, 'skin', 'foreL').add(cone(H - d * .08, H + d * .02, .165, .185), .008, 'cuffz', 'handL').add(ell(H + d * .19, (.150, .200, .185), (0, 0, -14)), .02, 'glove', 'handL')
for z, l in ((.125, .22), (0, .27), (-.12, .22)): a_ = H + d * .28 + (0, 0, z); S.add(cone(a_, a_ + d * l + (.05, 0, z * .35 + .03), .078, .070), .02, 'glove', 'handL')
S.add(cone(H + d * .10 + (.02, 0, .13), H + d * .20 + (.06, 0, .33), .074, .064), .025, 'glove', 'handL'); f.sculpt('armL', S, tris=480, weights=Chain(['armL', 'foreL', 'handL'], tuple(H + d * .5), .5), contact=.4); f.mirror('armL')
A = B.an; S = Sculpt(res=.024, zone='sock', bone='thighL'); S.add(cone(B.hi, B.kn, .235, .170)).add(cone(B.kn, A, .170, .150), .03, 'sock', 'shinL'); f.sculpt('legL', S, tris=260, weights=Soft(.12)); f.mirror('legL')
S = Sculpt(res=.024, zone='skate', bone='footL'); S.add(cone(A + (0, .10, -.02), A + (0, -.10, -.02), .205, .190)).add(ell((A[0], .345, .20), (.195, .135, .33)), .06).add(ell((A[0], .32, -.06), (.185, .12, .24)), .05).add(torus(A + (0, .13, -.02), .165, .052), .01, 'cream').add(ell((A[0], .40, .46), (.150, .110, .110)), .012, 'cream').cut(plane((0, 1, 0), .235), .01).add(box((A[0], .240, .06), (.185, .026, .46), .02), .004, 'plate'); f.sculpt('skateL', S, tris=440); f.mirror('skateL')
W_ = [(0, -.07), (.09, -.07), (.135, -.055), (.150, -.02), (.150, .02), (.135, .055), (.09, .07), (0, .07)]
for k, z in (('F', .30), ('B', -.28)): f.add('wh' + k + 'L', merge(*[turned(W_, 10, zones=['hub', 'wheel', 'wheel', 'wheel', 'wheel', 'wheel', 'hub']).at(deg=(0, 0, 90)).at((A[0] + s * .155, .15, z)) for s in (-1, 1)]), 'wheel', 'wh' + k + 'L', line=.8, contact=.3); f.mirror('wh' + k + 'L')
f.add('laces', merge(*[pipe([(A[0] - .10, y, z), (A[0], y + .02, z + .035), (A[0] + .10, y, z)], .020, 5, 4) for y, z in ((.56, .175), (.50, .235), (.45, .315))]), 'cream', 'footL', line=.6, contact=.3); f.mirror('laces')

# ---- the one inside: 1.25 m of somebody in underpants
S = Sculpt(res=.0135, zone='felt', bone='imp'); S.add(ell((0, .64, 0), (.155, .165, .115)), 0, 'vest').add(ell((0, .45, .01), (.165, .13, .135)), .03, 'shorts').add(cone((0, .74, 0), (0, .86, 0), .06, .06), .03, 'felt')
for s in (-1, 1): S.add(cone((s * .085, .42, 0), (s * .10, .24, 0), .078, .088), .02, 'shorts').add(cone((s * .10, .26, 0), (s * .10, .09, 0), .044, .042), .006, 'felt').add(cone((s * .10, .13, 0), (s * .10, .07, 0), .056, .058), .004, 'socko').add(ell((s * .105, .045, .05), (.060, .050, .11)), .015, 'socko')
S.cut(plane((0, 1, 0), .004), 0); f.sculpt('impB', S, tris=460, weights=Soft(.03), contact=.4)
S = Sculpt(res=.0125, zone='felt', bone='impH'); S.add(ell((0, 1.02, 0), (.185, .180, .165))).pair(ell((-.19, 1.02, 0), (.045, .06, .03)), .012).add(ell((0, .985, .165), (.045, .055, .05)), .02, 'nosei').cut(ell((0, .915, .13), (.095, .028, .07)), .008, 'mouth'); f.sculpt('impH', S, tris=330, contact=.4)
for s, q in ((-1, 'L'), (1, 'R')): h = V3(s * .40, .62, .03); S = Sculpt(res=.0125, zone='felt', bone='imp' + q); S.add(cone((s * .15, .75, 0), h, .044, .036)).add(ell(h + (s * .05, -.03, .01), (.058, .050, .06)), .01, 'felt', 'impH' + q); [S.add(cone(h + (s * .08, -.045, z), h + (s * .15, -.075, z * 1.4), .021, .018), .008, 'felt', 'impH' + q) for z in (-.030, .012, .052)]; S.add(cone(h + (s * .03, .0, .04), h + (s * .055, .045, .085), .021, .018), .008, 'felt', 'impH' + q); f.sculpt('impA' + q, S, tris=170, weights=Soft(.03), contact=.4)
f.bone('eyeIL', 'impH', (-.075, 1.055, .135)); f.bone('eyeIR', 'impH', (.075, 1.055, .135)); zeye(f, 'ballIL', (-.075, 1.055, .130), .070, 'eyeIL', (0, -8, 0), .74, '#ffa81f', .40, .5, n=10, glow=.5, dens=1.2); zeye(f, 'ballIR', (.078, 1.055, .130), .058, 'eyeIR', (0, 8, 0), .74, '#ffa81f', .40, .5, n=10, glow=.5, dens=1.2)
f.add('impT', merge(*[horn((x * .4, 1.17, 0), (x, 1.36, z), .034, (-x * .3, .02, 0), 5, 4, .6) for x, z in ((0, .03), (-.10, -.01), (.10, -.01))]), 'hairi', 'hatT', line=.7, contact=.4); f.add('impS', merge(*[pipe([(s * .095, .56, .118), (s * .10, .68, .112), (s * .09, .775, .050), (s * .10, .70, -.10), (s * .09, .56, -.112)], .013, 4, 8) for s in (-1, 1)]), 'socko', 'imp', line=.4, contact=.3)

# ---- colors
N0 = dict(grime=0, scuff=0)
f.coat('skin', '#ff6f96', shade='#8a1f8c', hi='#ffe0dc', dots=.85, solid=.45, grime=.10, scuff=0, shine=.06); f.coat('eyebag', '#ff4f9c', shade='#8a1488', light=0, ao=.3, crease=0, **N0); f.coat('nail', '#18c8c0', shade='#0a4a90', hi='#d0fff6', shine=.8, **N0); f.coat('sore', '#e83a6a', shade='#8a0c4a', hi='#ff9ab0', **N0); green(f, 'blister', glow=.9); green(f, 'valve', glow=.95)
f.coat('lip', '#e81e6a', shade='#6a0a4c', hi='#ffc0d0', shine=.6, **N0); f.coat('mouth', '#4a0a3c', shade='#22041c', light=0, **N0); f.coat('tongue', '#ff8a9c', shade='#a0207c', hi='#ffe0e0', shine=.4, **N0); f.coat('tooth', '#fff4da', shade='#c8a8d0', hi='#ffffff', shine=.4, glow=.45, ao=0, grime=0, scuff=0); f.coat('lid', '#c83a9a', shade='#6a1478', light=0, ao=.2, crease=0, **N0); f.coat('brow', '#4a1a9c', shade='#200a58', hi='#c0a0ff', **N0)
f.coat('inside', '#5a1478', shade='#2c0640', light=0, ao=.5, **N0); f.coat('zip', '#ffb02a', shade='#a0401c', hi='#fff2b0', shine=.6, **N0); f.coat('gold', '#ffb02a', shade='#b04a1c', hi='#fff2b0', shine=.6, **N0); f.coat('glove', '#6a4af4', shade='#26107c', hi='#d8ccff', dots=.8, **N0); f.coat('cuffz', '#fff2e2', shade='#a88ad0', hi='#ffffff', **N0); f.coat('sock', '#fff2e2', shade='#a88ad0', hi='#ffffff', dots=.8, grime=.15, scuff=0)
f.coat('skate', '#12b4c0', shade='#0a3a88', hi='#c0fff8', shine=.45, grime=.1, scuff=.2); f.coat('cream', '#fff2e2', shade='#a88ad0', hi='#ffffff', **N0); f.coat('plate', '#5a4ab8', shade='#241870', hi='#c8c0ff', shine=.4, **N0); f.coat('wheel', '#ff8a1e', shade='#a0301c', hi='#ffe0a0', shine=.4, **N0); f.coat('hub', '#fff2e2', shade='#a88ad0', **N0)
NI = dict(N0, ao=0, light=0); felt(f, 'felt', ao=0, light=0); f.coat('vest', '#fff2e2', shade='#a88ad0', hi='#ffffff', **NI); f.coat('shorts', '#ff5a3a', shade='#a01a4a', hi='#ffd0a0', **NI); f.coat('socko', '#8a5aff', shade='#3a1a98', hi='#dcc8ff', **NI); f.coat('nosei', '#5ad0b0', shade='#1a6a88', hi='#d8fff0', **NI); f.coat('hairi', '#ff8a2a', shade='#a02a3a', hi='#ffe0a0', **NI)


@f.under
def pattern(t):
    x, y, z = t.P.T; k = t.at('skin'); fr = ss(.05, .30, t.N[:, 2])
    pads = np.minimum.reduce([np.hypot((x - .02) / .60, (y - 1.62) / .44) - 1, np.hypot((x + .52) / .40, (y - 3.02) / .30) - 1, np.hypot((x - .50) / .42, (y - 2.95) / .26) - 1]); m = t.at('lower') + t.at('upper') + t.at('flapL') + t.at('flapR'); t.fill(k * np.clip(m, 0, 1) * t.edge(pads * .4) * fr, '#ffa08c')
    for (a, b, c_, r, l, g) in TOE: t.fill(k * t.edge(np.hypot(x - a + np.sin(np.radians(g)) * l * .8, y - b - l * .72 + .14) - r * .62) * fr * (y > 3.55), '#ffb49a')
    t.fill(k * ss(.24, .10, np.hypot(np.abs(x) - .80, y - 2.98)) * fr * .7, '#ff3a8c'); s = t.at('sock'); t.fill(s * t.bands(np.where(t.at('cuff') > 0, (t.P - V3(0, 2.18, -.60)) @ V3(0, np.cos(np.radians(66)), -np.sin(np.radians(66))), y), .15, .5), '#7a3af0')
    b = t.at('blister'); q = t.P - BL; t.fill(b * t.edge(np.abs(np.linalg.norm(q[:, :2], axis=1) - .10) - .010) * (q[:, 2] > 0), '#e8ffb0'); w = t.at('wheel'); t.fill(w * t.edge(np.abs(np.hypot(y - .15, np.minimum(np.abs(z - .30), np.abs(z + .28))) - .118) - .008), '#fff2d8'); h = t.at('shorts'); g_ = .075; t.fill(h * t.edge(np.hypot(np.mod(x + .5 + np.floor(y / g_) * g_ / 2, g_) - g_ / 2, np.mod(y, g_) - g_ / 2) - .015), '#fff2e2')
    v = t.at('valve'); q = np.arctan2(x, y - 1.62); t.fill(v * t.edge(np.abs(np.mod(q / TAU * 6, 1) - .5) * .20 - .025) * (np.hypot(x, y - 1.62) < .17), '#3a9a10'); sk = t.at('skate'); t.fill(sk * t.edge(np.abs(np.abs(z - .02) - .05 - .35 * (y - .33)) - .022) * (y < .56) * (y > .27), '#fff2e2')


@f.over
def drawings(t):
    [t.stitch([V3(s * (1.10 - .02 * k), 3.42 - .26 * k, .02) for k in range(4)], on='upper', color='#ffe0dc') for s in (-1, 1)]; patch(t, 'lower', (.52, 1.52, surf(.52, 1.52)), (.55, -.1, 1), .34, '#ffb02a', deg=14); patch(t, 'lower', (-.50, 1.98, -.62), (-.4, .1, -1), .36, '#18c8c0', deg=-10)
    def plaster(cv): cv.put(cv.mask(rrect(-42, -15, 84, 30, 14)), '#ffd8a0'); cv.put(cv.mask(rrect(-14, -13, 28, 26, 4)), '#fff2d8'); [cv.put(cv.mask(ellipse((x, y), 2.2)), '#c87a4a') for x in (-32, -24, 24, 32) for y in (-6, 6)]                    # noqa: E302,E704
    t.decal((.86, 2.84, surf(.86, 2.84)), (.5, 0, 1), .42, plaster, on='upper', deg=-32) if 'rrect' in globals() else None


# ================================================================================================ moves
F0 = B.an.copy(); FM = V3(-1, 1, 1); SW = [(['toe0', 'blister'], 2.6, .22, .5), (['toe1'], 3.2, .24, .5), (['toe2'], 3.4, .24, .5), (['toe3'], 3.6, .24, .5), (['toe4'], 3.8, .24, .5), ('slider', 2.4, .3), ('sock', 2.2, .3)]
D0 = B(hip=(0, -.05, 0), hr=(0, 0, 0), cr=(-2, 0, 0), dr=(-4, 0, 0), l=V3(-1.62, 1.72, .42), pl=(-.6, -1, -.3), wl=(0, 0, -96), r=V3(1.62, 1.72, .42), pr=(.6, -1, -.3), wr=(0, 0, 96), a=F0, b=F0 * FM, ya=-18, yb=18, lid=(20, 2), jaw=0.)


def out(p, q, zp=5., val=1., imp=None, roll=0., bl=1.):
    """Pose; how far the zip is open (degrees), valve size, the small one (None = put away, else (place, turn, hand up L, hand up R, head x, size) in root), how far the wheels have rolled (m)."""
    B.put(p, q); p.rot('tong', float(q['jaw'])); p.rot('zipL', 0, -zp * .9, zp).rot('zipR', 0, zp * .9, -zp); p.move('slider', 0, -.80 * ramp(zp, 4, 24), .10 * bump(ramp(zp, 4, 24), 0, 1)); p.size('valve', max(.01, val * (.55 + .45 * ramp(zp, 6, 20)))); p.size('blister', max(.01, bl))
    for s in 'LR': [p.rot('wh' + k + s, np.degrees(roll / .15)) for k in 'FB']
    if imp is None: p.size('imp', .01); p.move('imp', 0, 1.6, 0)
    else: at, tr, hl, hr, hx, sz = imp; p.move('imp', *at); p.rot('imp', *tr); p.rot('impL', 0, 0, -hl); p.rot('impR', 0, 0, hr); p.rot('impH', hx, 0, 0); p.size('imp', sz)
    return p


def pulse(u, n=2): return 1 + .07 * wave(u, n)
def idleq(u): s = wave(u, 1); return B(D0, hip=(.06 * s, -.05 - .03 * abs(wave(u, 1, .25)), 0), hr=(0, 0, 3 * s), cr=(-2 + 2 * wave(u, 2), 0, -3 * s), dr=(-4 - 3 * abs(wave(u, 1, .1)), 0, 0), l=D0['l'] + (0, .10 * wave(u, 1, .1), 0), r=D0['r'] + (0, -.10 * wave(u, 1, .1), 0), lid=(20 + 60 * bump(u, .62, .70), 2 + 76 * bump(u, .62, .70)))    # noqa: E302,E704


f.clip('idle', 2.4, loop=True, fn=lambda p, t, u: out(p, idleq(u), 6 + 3 * bump(u, .2, .5), bl=pulse(u, 2)), follow=SW)              # noqa: E305


def walk(p, t, u): s = -np.cos(TAU * (u - .07)); d = abs(np.sin(TAU * (u - .07))); out(p, B(D0, hip=(.12 * s, -.10 + .07 * d, 0), hr=(2, 8 * s, 8 * s), cr=(0, -8 * s, -8 * s), dr=(-4 - 6 * d, 0, 0), l=D0['l'] + (.1, .16 * s, .20 * s), r=D0['r'] + (-.1, -.16 * s, -.20 * s), **B.walk(u, 1.80, .20, .60, 16)), 7, bl=pulse(u))                      # noqa: E704


f.clip('move', 1.2, loop=True, fn=walk, events=[(0., 'step'), (.6, 'step')], follow=SW)


def skate(p, t, u):                                                                                                               # one long push to the left, one to the right, hands behind the back like a gentleman on a pond
    s = wave(u, 1, .0); c = wave(u, 1, .25); ps = lambda v: np.clip(np.sin(TAU * v), 0, 1); a_, b_ = ps(u), ps(u + .5); out(p, B(D0, hip=(.26 * s, -.14 - .03 * abs(c), .04), hr=(12, 14 * s, 9 * s), cr=(8, -8 * s, 6 * s), dr=(-14, 0, 0), a=F0 + (-.10 - .42 * b_, .16 * b_, .10 - .62 * b_), b=(F0 + (-.10 - .42 * a_, .16 * a_, .10 - .62 * a_)) * FM, tb=16 * a_, ta=16 * b_, ya=-18 - 26 * b_, yb=18 + 26 * a_, l=V3(-1.42, 1.45, -.30 + .5 * s), r=V3(1.42, 1.45, -.30 - .5 * s), pl=(-1, -.2, -.5), pr=(1, -.2, -.5), wl=(0, 0, -30), wr=(0, 0, 30)), 7, roll=u * 3.77, bl=pulse(u))    # noqa: E731


f.clip('skate', 1.2, loop=True, fn=skate, follow=SW)
CH = B(D0, hip=(0, -.24, .10), hr=(26, 0, 0), cr=(14, 0, 0), dr=(-26, 0, 0), a=F0 + (.04, 0, .42), b=(F0 + (.04, 0, -.42)) * FM, l=V3(-1.50, 1.75, -.55), r=V3(1.50, 1.75, -.55), pl=(-1, .2, -.4), pr=(1, .2, -.4), wl=(0, 0, -20), wr=(0, 0, 20), lid=(-14, -14))


def tell_charge(p, t, u):                                                                                                         # scrapes the ice with one skate like a bull, twice, leans back
    k = bump(t, .10, .34) + bump(t, .34, .58); q = B.seq(t, (0, idleq(0.)), (.14, B(D0, hip=(-.10, -.20, -.10), hr=(-10, 0, -4), cr=(-10, 0, 0), l=V3(-1.5, 2.3, .6), r=V3(1.5, 2.3, .6), lid=(-14, -14), dr=(-16, 0, 0)), 'back'), (.58, B(D0, hip=(-.10, -.20, -.10), hr=(-10, 0, -4), cr=(-10, 0, 0), l=V3(-1.5, 2.3, .6), r=V3(1.5, 2.3, .6), lid=(-14, -14), dr=(-16, 0, 0))), (.90, CH)); q['b'] = q['b'] + V3(0, .14 * abs(np.sin(np.pi * ramp(t, .10, .58) * 2)), .55 * np.sin(TAU * ramp(t, .10, .58) * 2) * (t < .58)); out(p, q, 8, bl=1 + .25 * k)


f.clip('tell_charge', .9, fn=tell_charge, follow=SW)
f.clip('charge', .8, loop=True, fn=lambda p, t, u: out(p, B(CH, hip=(.05 * wave(u, 1), -.24 + .02 * wave(u, 2), .10), hr=(26, 0, 4 * wave(u, 1)), dr=(-26 - 9 * abs(wave(u, 2)), 0, 0), l=CH['l'] + (0, .12 * wave(u, 2), 0), r=CH['r'] + (0, .12 * wave(u, 2, .5), 0)), 12, roll=u * 5.655, bl=1.1), follow=SW)
BR = B(D0, hip=(0, -.34, -.34), hr=(-24, 0, 0), cr=(-8, 0, 0), dr=(-18, 0, 0), a=F0 + (-.06, .06, .60), b=(F0 + (-.06, .06, .60)) * FM, ta=-22, tb=-22, l=V3(-1.55, 2.4, .5), r=V3(1.55, 2.4, .5), wl=(0, 0, -30), wr=(0, 0, 30), lid=(-16, -16))
f.clip('brake', .7, fn=lambda p, t, u: out(p, B.seq(t, (0, CH), (.16, BR, 'out'), (.46, B(BR, hip=(.05 * np.sin(t * 60), -.36, -.34))), (.70, idleq(0.))), 8), follow=SW, floor='above')
SIT = B(D0, hip=(0, -.62, -.40), hr=(-14, 0, 0), cr=(2, 0, 0), dr=(-9, 0, 0), a=V3(-.80, .52, .66), b=V3(.80, .52, .66), ta=-52, tb=-52, ya=-24, yb=24, ka=(-.5, 1, .2), kb=(.5, 1, .2), l=V3(-1.62, .62, .10), r=V3(1.62, .62, .10), pl=(-1, .4, -.4), pr=(1, .4, -.4), wl=(0, 0, 14), wr=(0, 0, -14), lid=(34, 46))
IN = V3(0, .52, .28)                                                                                                              # where the small one stands while the costume sits


def crash(p, t, u):                                                                                                               # flat against the glass, slides down it, sits; the zip gives up
    FL = B(D0, hip=(0, .06, .34), hr=(2, 0, 0), cr=(0, 0, 0), dr=(4, 0, 0), l=V3(-1.7, 2.7, .55), r=V3(1.7, 2.6, .55), pl=(-1, -.2, 0), pr=(1, -.2, 0), wl=(-70, 0, -20), wr=(-70, 0, 20), a=F0 + (-.3, .30, .20), b=(F0 + (-.3, .30, .20)) * FM, lid=(-20, -20), sq=1.10); q = B.seq(t, (0, CH), (.09, CH), (.13, B(FL, sq=1.16), 'out'), (.42, FL), (.78, B(SIT, hip=(0, -.70, -.36)), 'in'), (.88, B(SIT, hip=(0, -.56, -.40)), 'out'), (1.2, SIT)); out(p, q, key(t, (0, 12), (.70, 8), (.86, 34, 'out'), (.96, 26), (1.2, 28)), 1.); zpimp(p, 0., 0.) if t > 1.1 else None


def zpimp(p, u, k):
    """The small one in the open zip: only his arm comes out and waves."""
    p.size('imp', 78.); c = p.where('chest'); A = p.world()[0][p.sk.i('chest')]; R = A @ rot((0, 0, 0)); put(p, 'imp', c + A @ V3(-.05, -.60 + .06 * k, .40), R); p.rot('impH', -10, 14 * wave(u, 1), 8 * wave(u, 2)); p.rot('impL', 0, 40, 40); p.rot('impR', 0, -52, 72 + 24 * wave(u, 2)); p.rot('impHR', 0, 0, 24 * wave(u, 2, .1))


f.clip('crash', 1.2, fn=crash, events=dict(shock=.10, land=.78), follow=SW, floor='above')


def down(p, t, u, k=1.): out(p, B(SIT, hip=(0, -.62 + .02 * wave(u, 1), -.40), cr=(2 + 2 * wave(u, 1, .2), 0, 3 * wave(u, 1)), dr=(-9 - 4 * wave(u, 1), 0, 0)), 28 + 2 * wave(u, 2), 1 + .10 * wave(u, 2)); zpimp(p, u, 1.); spin_eyes(p, u, 16, 1)


f.clip('down', 1.6, loop=True, fn=down, follow=SW, floor='above')


def zipup(p, t, u):                                                                                                               # looks down, one glove pushes the small one back in, the other pulls the zip up
    LK = B(SIT, cr=(12, 0, 0), dr=(4, 0, 0), l=V3(-.42, 1.30, 1.02), r=V3(.34, 1.00, 1.05), pl=(-1, -.1, .3), pr=(1, -.1, .3), wl=(-50, 0, 60), wr=(-50, 0, -60), lid=(30, 30)); q = B.seq(t, (0, SIT), (.24, LK), (.44, B(LK, l=V3(-.30, 1.22, .92))), (.70, B(LK, r=V3(.20, 1.75, 1.02))), (1.0, B(SIT, lid=(0, 0)))); out(p, q, key(t, (0, 28), (.44, 28), (.70, 6, 'in'), (1.0, 6)))
    if t < .44: zpimp(p, t * .8, 1 - ramp(t, .24, .44)); p.size('imp', max(.01, 1 - ramp(t, .26, .44)))


f.clip('zipup', 1.0, fn=zipup, events=dict(shut=.68), follow=SW, floor='above')
f.clip('getup', 1.0, fn=lambda p, t, u: out(p, B.seq(t, (0, B(SIT, lid=(0, 0))), (.22, B(SIT, hip=(0, -.72, -.30), hr=(10, 0, 0), l=V3(-1.5, .7, -.5), r=V3(1.5, .7, -.5))), (.48, B(D0, root=(0, .55, 0), hip=(0, .0, 0), l=V3(-1.5, 2.5, .3), r=V3(1.5, 2.5, .3), a=F0 + (-.1, .12, .1), b=(F0 + (-.1, .12, .1)) * FM), 'out'), (.70, B(D0, hip=(0, -.12, 0)), 'in'), (.78, B(D0, hip=(0, -.34, 0), cr=(10, 0, 0), dr=(6, 0, 0)), 'out'), (1.0, idleq(0.))), 6), events=dict(land=.70), follow=SW, floor='above')
OP = B(D0, hip=(0, -.12, -.20), hr=(-12, 0, 0), cr=(-8, 0, 0), dr=(-58, 0, 0), jaw=-10, l=V3(-1.45, 2.75, .20), r=V3(1.45, 2.75, .20), pl=(-1, -.2, 0), pr=(1, -.2, 0), wl=(0, 0, 0), wr=(0, 0, 0), a=F0 + (-.1, 0, .28), b=(F0 + (-.1, 0, -.28)) * FM, lid=(-16, -16))
f.clip('tell_bite', .8, fn=lambda p, t, u: out(p, B.seq(t, (0, idleq(0.)), (.18, B(D0, hip=(0, -.22, .06), cr=(10, 0, 0), dr=(3, 0, 0), l=V3(-1.2, 2.3, .7), r=V3(1.2, 2.3, .7), lid=(40, 40))), (.42, OP, 'back'), (.80, B(OP, dr=(-62 + 3 * np.sin(t * 46), 0, 0), jaw=-14 + 6 * np.sin(t * 30)))), 7, bl=1.1), events=dict(open=.40), follow=SW)
BT = B(D0, hip=(0, -.40, .62), hr=(34, 0, 0), cr=(26, 0, 0), dr=(6, 0, 0), l=V3(-1.35, 1.5, -.5), r=V3(1.35, 1.5, -.5), pl=(-1, .3, -.3), pr=(1, .3, -.3), wl=(0, 0, -30), wr=(0, 0, 30), a=F0 + (-.1, 0, .62), b=(F0 + (-.1, 0, -.30)) * FM, lid=(60, 60))
f.clip('do_bite', .9, fn=lambda p, t, u: out(p, B.seq(t, (0, B(OP, dr=(-62, 0, 0))), (.10, B(OP, dr=(-66, 0, 0), hr=(-4, 0, 0))), (.20, BT, 'in'), (.28, B(BT, dr=(-8, 0, 0))), (.36, BT), (.50, B(BT, dr=(-6, 0, 0), lid=(20, 2))), (.9, idleq(0.))), 7), events=dict(strike=.20, land=.20), follow=SW)
f.clip('spin', .8, loop=True, fn=lambda p, t, u: out(p, B(D0, rr=(0, -360 * u, 0), hip=(0, -.10, 0), cr=(0, 0, 4 * wave(u, 1)), dr=(-14, 0, 0), l=V3(-1.86, 2.30, .10), r=V3(1.86, 2.30, .10), pl=(-.2, -1, -.2), pr=(.2, -1, -.2), wl=(0, 0, 0), wr=(0, 0, 0), a=F0 + (.10, 0, .16), b=(F0 + (.10, 0, .16)) * FM, ya=-40, yb=40, lid=(-10, -10)), 10, roll=u * 1.885, bl=1.1), follow=SW[:5])
ST = B(D0, hip=(-.30, .02, -.10), hr=(-10, 0, 10), cr=(-6, 0, 6), dr=(-24, 0, 0), b=V3(.62, 1.18, .72), tb=-20, kb=(.4, 1, .4), l=V3(-1.5, 2.7, .1), r=V3(1.5, 2.6, .2), wl=(0, 0, 0), wr=(0, 0, 0), lid=(-14, -14)); SD = B(D0, hip=(.10, -.36, .10), hr=(16, 0, -4), cr=(16, 0, 0), dr=(4, 0, 0), b=V3(.56, .46, .56), l=V3(-1.5, 1.2, .3), r=V3(1.5, 1.2, .3), a=F0 + (-.05, 0, -.15), lid=(50, 50))
f.clip('tell_stomp', .7, fn=lambda p, t, u: out(p, B.seq(t, (0, idleq(0.)), (.12, B(D0, hip=(.10, -.18, 0), cr=(8, 0, 0))), (.44, ST, 'back'), (.70, B(ST, b=V3(.62, 1.22 + .02 * np.sin(t * 50), .72)))), 7), follow=SW)
f.clip('do_stomp', .9, fn=lambda p, t, u: out(p, B.seq(t, (0, ST), (.10, B(ST, b=V3(.62, 1.34, .70))), (.25, SD, 'in'), (.34, B(SD, hip=(.10, -.42, .10))), (.50, SD), (.9, idleq(0.))), 7), events=dict(shock=.25, land=.25), follow=SW)


def spawn(p, t, u):                                                                                                               # rolls in from behind, spins once, arms wide: ta-daa
    z = key(t, (0, -7.0), (.80, 0, 'out')); q = B.seq(t, (0, CH), (.36, CH), (.80, B(BR, hip=(0, -.30, -.20))), (1.10, B(D0, hip=(0, 0, 0), l=V3(-1.75, 2.45, .30), r=V3(1.75, 2.45, .30), wl=(0, 0, 0), wr=(0, 0, 0), dr=(-34, 0, 0), lid=(-14, -14)), 'back'), (1.25, B(D0, hip=(0, 0, 0), l=V3(-1.75, 2.45, .30), r=V3(1.75, 2.45, .30), wl=(0, 0, 0), wr=(0, 0, 0), dr=(-28, 0, 0), lid=(-14, -14))), (1.5, idleq(0.))); q['root'] = (0, 0, z); q['rr'] = (0, 360 * ramp(t, .30, .84), 0); out(p, q, 7, roll=z)


f.clip('spawn', 1.5, fn=spawn, events=dict(land=1.10), follow=SW, floor=None)
f.clip('hurt', .3, fn=lambda p, t, u: (lambda k: out(p, B.mix(idleq(0.), B(D0, hip=(-.05, -.14, -.16), hr=(-8, 0, -5), cr=(-8, 8, 0), dr=(-22, 0, 6), l=V3(-1.7, 2.1, .3), r=V3(1.7, 2.1, .3), lid=(-18, -18), sq=.95), k), 6 + 8 * k, bl=1 + .3 * k))(hit(u)), follow=SW)
f.clip('stun', 1.6, loop=True, fn=lambda p, t, u: (out(p, B(D0, hip=(.16 * wave(u, 1), -.14, 0), hr=(4 * wave(u, 1, .25), 0, 8 * wave(u, 1)), cr=(4, 0, 6 * wave(u, 1, .1)), dr=(-12 + 6 * wave(u, 2), 0, 6 * wave(u, 1, .2)), a=F0 + (-.08, 0, .16 * wave(u, 1)), b=(F0 + (-.08, 0, -.16 * wave(u, 1))) * FM, l=V3(-1.45, 1.35, .2), r=V3(1.45, 1.35, .2), wl=(0, 0, -20), wr=(0, 0, 20)), 14 + 4 * wave(u, 2)), spin_eyes(p, u, 20, 2)), follow=SW)


def taunt(p, t, u):                                                                                                               # wiggles all five toes, tips the big one like a hat
    a = bump(t, .15, 1.15); q = B.seq(t, (0, idleq(0.)), (.24, B(D0, l=V3(-1.38, 3.20, .30), pl=(-1, 0, .1), wl=(0, 0, 0), r=V3(1.28, 1.60, .10), pr=(1, .2, -.5), wr=(0, 30, -60), hr=(0, 0, -6), dr=(-10, 0, -4), lid=(60, 2)), 'back'), (1.10, B(D0, l=V3(-1.38, 3.20, .30), pl=(-1, 0, .1), wl=(0, 0, 0), r=V3(1.28, 1.60, .10), pr=(1, .2, -.5), wr=(0, 30, -60), hr=(0, 0, 6), dr=(-14, 0, 4), lid=(60, 2))), (1.4, idleq(0.))); out(p, q, 7, bl=1 + .15 * a); [p.rot('toe%d' % i, 26 * a * np.sin(t * 17 - i * 1.1), 0, (0 if i else 14 * a)) for i in range(5)]


f.clip('taunt', 1.4, fn=taunt, follow=SW[5:])


def die(p, t, u):                                                                                                                 # fills up like a balloon, bang; the top goes round the room, the rest falls down like a wet towel; and there he stands, in his socks, and bows
    k = ramp(t, .10, .88); q = B.seq(t, (0, idleq(0.)), (.30, B(D0, hip=(0, .05, 0), l=V3(-1.6, 2.6, .2), r=V3(1.6, 2.6, .2), wl=(0, 0, 0), wr=(0, 0, 0), lid=(-20, -20), dr=(-8, 0, 0))), (.88, B(D0, hip=(0, .30, 0), l=V3(-1.75, 2.8, .2), r=V3(1.75, 2.8, .2), wl=(0, 0, 0), wr=(0, 0, 0), lid=(-26, -26), dr=(-14, 0, 0), a=F0 + (-.35, .10, 0), b=(F0 + (-.35, .10, 0)) * FM))); sw = 1 + .26 * k ** 2 + .025 * tremble(t, .3, .5, .9); fl = ramp(t, .90, 1.40)
    if t <= .90: out(p, q, 6 + 10 * k, bl=1 + .5 * k); p.size('hips', sw, sw, sw); [p.size('thigh' + s, 1 / sw, 1 / sw, 1 / sw) for s in 'LR'] if False else None; return
    PU = B(SIT, hip=(0, -1.18, -.10), hr=(0, 0, 0), cr=(0, 0, 0), dr=(0, 0, 0), a=V3(-1.2, .44, .2), b=V3(1.3, .44, -.1), ta=0, tb=0, ya=-70, yb=60, l=V3(-1.7, .30, .5), r=V3(1.7, .30, .5)); out(p, B.mix(q, PU, fl), 30, .01 if t > 1.0 else 1., bl=max(.01, 1.5 * (1 - ramp(t, .90, .98))), imp=((0, .10 * (1 - ramp(t, 1.0, 1.3)) + .06, .10), (30 * (bump(t, 1.52, 1.98) + bump(t, 2.04, 2.48)), 0, 0), key(t, (1.1, 20), (1.36, 150, 'back'), (1.55, 60), (2.5, 10)), key(t, (1.1, 20), (1.36, 150, 'back'), (1.55, 60), (2.5, 10)), 44 * (bump(t, 1.50, 2.0) + bump(t, 2.02, 2.5)), max(.01, ramp(t, 1.0, 1.14))))
    p.size('belly', lerp(1.26, 1.25, fl), lerp(1.26, .12, fl), lerp(1.26, 1.30, fl)); [p.size('arm' + n, .9, .9, .9) for n in 'LR'] if False else None
    a = ramp(t, .90, 1.75); g = V3(1.5 * np.sin(a * 7.5) * (1 - a * .3), 2.9 + 1.6 * np.sin(np.pi * min(1, a * 1.05)) - 2.75 * a ** 2, -.6 - 1.4 * np.cos(a * 7.5) * a); z_ = lerp(1.26, .55, a); put(p, 'head', p.where('root', g), rot((-160 * a, 720 * a, 40 * np.sin(a * 11)))); p.size('head', z_)


f.clip('die', 2.6, fn=die, events=dict(burst=.90, land=1.40), floor=None)
f.hit('valve', 'sphere', .46, (0, -.04, .12), 'weak', when='open'); f.hit('blister', 'sphere', .36, (0, 0, 0), 'weak'); f.hit('chest', 'sphere', .80, (0, .20, .05)); f.hit('chest', 'box', (1.45, .7, 1.05), (0, .75, .0)); f.hit('head', 'box', (2.1, .80, 1.0), (.02, .22, .56)); f.hit('head', 'capsule', (.45, 1.9), (0, .60, .62)) if False else None
for i, (x, y, z, r, l, a) in enumerate(TOE): f.hit('toe%d' % i, 'capsule', (r, l + r * .8), (0, l * .5, .02))
for s, m in (('L', 1), ('R', -1)): f.hit('fore' + s, 'capsule', (.17, .75), (-.06 * m, -.26, .04)); f.hit('hand' + s, 'sphere', .30, (-.04 * m, -.24, .05)); f.hit('thigh' + s, 'capsule', (.22, .7), (-.03 * m, -.28, .02)); f.hit('foot' + s, 'box', (.44, .56, .95), (0, -.16, .10), 'armor')
f.point('zip', 'valve', (0, 1.66, .62), model=True); f.point('blister', 'blister', BL + (0, 0, .10), model=True); f.point('mouth', 'tong', (0, 2.42, .55), model=True); f.point('handL', 'handL', B.ha + (0, -.22, .04), model=True); f.point('handR', 'handR', B.ha * FM + (0, -.22, .04), model=True)

if __name__ == '__main__': f.main()

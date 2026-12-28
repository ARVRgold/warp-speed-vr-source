"""ASHLEY, daughter of HOARD ROCK: a dragon the size of a bus, plum and orange, wings too large, hiccups, stage fright, dental headgear (the reins hang on it), a saddle of four bus seats.
Origin = her feet, below the first seat: seats at (0, 2.4, 0 -1.5 -3 -4.5). In ride, hicride and hover chest and hips do not move at all. The rider's eyes are .95 above the seat, his hands at (+-.27, 3.02, .5).
python props/ashley.py [--draft] [--look] [--install]     pictures: foes/_f8d.py big ashley out.png prop clip:eye:target:angle[:sec]"""
import os, sys; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(1, os.path.join(HERE, '..', 'foes'))      # noqa: E401,E702
from _prop import *                                                                                                               # noqa: F401,F403
from _f8d import _align, _ortho
from _f8d import *                                                                                                                # noqa: F401,F403

def box_(s, deg, at): x, y, z = np.array(s) / 2; return plate([(-x, -y), (x, -y), (x, y), (-x, y)], 2 * z, .001).at((0, 0, 0), deg).at(tuple(at))      # noqa: E704


SEAT = [V3(0, 2.4, z) for z in (0, -1.5, -3., -4.5)]
f = Prop('ashley', 'ASHLEY', 'Wings too large. Hiccups. Stage fright. Your friend.', kind='scene', floor=FLOOR, size=9., height=3.2, radius=1.6, tex=2048, pen=.0125, outline=2.2, pitch=6., tris=(9000, 18600), stride=3., accent='#ff9a2a', aim='head', aimLimit=(50, 26), open_=.8, light=(-.40, .82, .42),
         need='walk peep peephic hiccup shy nuzzle sit lie sleep sad cheer takeoff land fly glide ride hicride hover try breathe count chord proud')
B = f.bone; B('root', None, (0, 0, 0)); B('hips', 'root', (0, 1.30, -3.6)); B('chest', 'hips', (0, 1.36, -1.0)); NK = [V3(0, 1.62, .30), V3(0, 1.74, .98), V3(0, 1.93, 1.60)]; H = V3(0, 2.17, 2.15); h = lambda *q: H + V3(*q)     # noqa: E702,E731
NB = ['neck1', 'neck2', 'neck3']; [B(n, 'chest' if k == 0 else NB[k - 1], tuple(q)) for k, (n, q) in enumerate(zip(NB, NK))]; B('head', 'neck3', tuple(H)); B('jaw', 'head', tuple(h(0, -.10, .40)))
TL = [V3(0, 1.22, -5.1), V3(0, 1.10, -6.05), V3(0, 1.04, -7.0), V3(0, 1.08, -7.9), V3(0, 1.22, -8.7)]; TB = ['tail%d' % k for k in range(1, 6)]; [B(n, 'hips' if k == 0 else TB[k - 1], tuple(q)) for k, (n, q) in enumerate(zip(TB, TL))]; TE = V3(0, 1.45, -9.45)
SH, EL, WR = V3(-.80, 1.25, -.60), V3(-1.04, .82, -1.05), V3(-.94, .30, -.45); HP, KN, AN = V3(-.82, 1.38, -3.9), V3(-1.12, .86, -3.30), V3(-1.02, .30, -3.95); WS, WE, WW = V3(-.86, 1.95, -.95), V3(-2.65, 2.70, -1.30), V3(-4.25, 2.50, -.35); F1, F2, F3, WB = V3(-6.45, 1.85, -1.95), V3(-5.45, 1.50, -4.0), V3(-3.40, 1.40, -4.65), V3(-.80, 1.50, -4.1)
for s, q in ((-1, 'L'), (1, 'R')):
    m = V3(-s, 1, 1)
    for n, par, at in (('arm', 'chest', SH), ('fore', 'arm', EL), ('hand', 'fore', WR), ('leg', 'hips', HP), ('shin', 'leg', KN), ('foot', 'shin', AN), ('wingA', 'chest', WS), ('wingB', 'wingA', WE), ('wingC', 'wingB', WW), ('wingD', 'wingB', WW)): B(n + q, par + q if par not in ('chest', 'hips') else par, tuple(at * m))
    B('ear' + q, 'head', tuple(h(s * .46, .40, .10))); B('brow' + q, 'head', tuple(h(s * .34, .80, .84)))
B('fringe', 'head', tuple(h(0, .74, .55))); B('tuft', 'head', tuple(h(0, .52, -.12)))

# ---- body and neck
S = Sculpt(res=.062, zone='skin', bone='chest'); S.add(ell((0, 1.32, -3.45), (1.10, .98, 2.05)), .4, 'skin', 'hips').add(ell((0, 1.36, -1.25), (1.00, .94, 1.55)), .5, 'skin', 'chest').add(cone((0, 1.50, -.55), tuple(NK[0] + (0, 0, .10)), .84, .54), .35, 'skin', 'chest')
R_ = [.80, .60, .46, .35, .26, .19]; Q = TL + [TE]; S.add(cone((0, 1.28, -4.3), tuple(TL[0]), .92, .80), .3, 'skin', 'hips')
for k in range(5): S.add(cone(tuple(Q[k]), tuple(Q[k + 1]), R_[k], R_[k + 1]), .2, 'skin', TB[k])
NN = Sculpt(res=.06, zone='skin', bone='chest'); [NN.ops.append(o) for o in S.ops]; NN.add(cone(tuple(NK[0] - (0, .02, .30)), tuple(NK[1]), .66, .535)); f.sculpt('body', S, tris=1850, weights=Soft(.40), dens=.62, maxedge=.9, contact=.2)
N = Sculpt(res=.045, zone='skin', bone='neck1'); N.add(cone(tuple(NK[0] - (0, .02, .20)), tuple(NK[1]), .645, .535)).add(cone(tuple(NK[1]), tuple(NK[2]), .53, .455), .15, 'skin', 'neck2').add(cone(tuple(NK[2]), tuple(H - (0, .02, 0)), .455, .42), .15, 'skin', 'neck3'); f.sculpt('neck', N, tris=620, weights=Soft(.30), dens=1.35, contact=.2)
# ---- head: a big round one
E = Sculpt(res=.036, zone='skin', bone='head'); E.add(ell(h(0, .22, .40), (.62, .53, .68))).add(ell(h(0, .04, 1.12), (.47, .32, .62)), .22).add(ell(h(0, .13, 1.52), (.37, .245, .28)), .12).pair(ell(h(-.43, .02, .66), (.25, .24, .40)), .14).pair(ell(h(-.33, .50, .66), (.29, .27, .30)), .10)
E.pair(ell(h(-.15, .25, 1.73), (.075, .055, .10), (0, 0, 24)), .03, 'nostril', 'head', op=1).cut(ell(h(0, -.21, 1.08), (.36, .19, .66)), .03, 'maw', 'head'); f.sculpt('head', E, tris=1560, weights='head', dens=1.7, contact=.45)
J = Sculpt(res=.036, zone='skin', bone='jaw'); J.add(ell(h(0, -.25, .98), (.42, .16, .68))).add(ell(h(0, -.27, 1.40), (.31, .165, .25)), .1).cut(ell(h(0, -.10, 1.05), (.32, .13, .58)), .03, 'maw', 'jaw'); f.sculpt('jaw', J, tris=480, weights='jaw', dens=1.4, contact=.4)
f.add('tongue', solid(pipe([h(0, -.20, .55), h(0, -.165, .95), h(0, -.15, 1.25), h(0, -.175, 1.46)], [.13, .18, .165, .07], 8, 7, flat=.36)), 'tongue', 'jaw', line=.6, contact=.3)
up = [h(-.36, -.13, 1.00), h(-.36, -.14, 1.36), h(-.24, -.10, 1.62), h(0, -.10, 1.72), h(.24, -.10, 1.62), h(.36, -.14, 1.36), h(.36, -.13, 1.00)]; f.add('teethU', teeth(up, 10, [.12, .13, .15, .16, .15, .13, .12], r=.074, seed=2, k=5, jitter=.08, sharp=False), 'teeth', 'head', line=.4, contact=.1)
bw = [h(x * 1.05, y - .065, z + .040) for x, y, z in [tuple(np.array(q) - H) for q in up]]; f.add('braces', merge(pipe(bw, .011, 3, 16), *[box_((.050, .046, .022), (0, float(np.degrees(np.arctan2(p_[0], (p_[2] - .95) * 1.0))), 0), H + p_) for p_ in [np.array(q) - H for q in [spline(np.array(bw), 41)[i] for i in (5, 10, 15, 20, 25, 30, 35)]]]), 'wire', 'head', line=.4, contact=.1)
lo = [h(-.33, -.19, 1.00), h(-.31, -.19, 1.32), h(-.17, -.19, 1.53), h(.17, -.19, 1.53), h(.31, -.19, 1.32), h(.33, -.19, 1.00)]; f.add('teethD', teeth(lo, 8, .10, out=(0, 1, 0), r=.050, seed=9, k=4, jitter=.2, skip=(3, 4)), 'teeth', 'jaw', line=.4, contact=.1)
EA = h(-.335, .52, .84); f.eye('eyeL', tuple(EA), .262, 'head', deg=(0, -12, 0), flat=.86, iris='#22d8d0', pupil=.52, irisr=.74, slit=.72, white='#fffaf0', lid='#a43ab8', lidopen=38, lidtilt=8, low='#a43ab8', lowopen=40, glow=.95, dens=2.2, n=16); f.get('eyeL').contact = 0; f.get('eyeL').line = .5; fatlids(f, EA, 1.05)
LA = [(lambda d: (EA + d * .262 * 1.10, EA + d * .262 * 1.10 + nrm(d + V3(-.55, .75, 0)) * q))(rot((0, -12, 0)) @ V3(np.sin(np.radians(z)) * np.cos(np.radians(36)), np.sin(np.radians(36)), np.cos(np.radians(z)) * np.cos(np.radians(36)) * .86)) for z, q in ((-62, .24), (-34, .25), (-6, .20))]
f.add('lashL', same([solid(horn(a_, b_, .034, n=5, rows=3, bend=(0, .05, 0))) for a_, b_ in LA]), 'lash', 'lidL', line=.3, contact=0); f.mirror('lashL')
f.add('browL', solid(pipe([h(-.12, .90, .98), h(-.32, .97, .98), h(-.55, .87, .80)], [.045, .072, .030], 6, 6)), 'mane', 'browL', line=.6, contact=.2); f.mirror('browL')
# ---- horns with scrunchies, ears, hair
f.add('hornL', solid(horn(h(-.27, .62, .22), h(-.44, 1.10, -.38), .135, bend=(-.02, .10, .10), n=8, rows=7, power=.8)), 'horn', 'head', line=.8, contact=.4, dens=1.2); f.add('scrunchL', merge(ring(tuple(h(-.292, .735, .160)), .135, .046, 9, 5, (-52, 0, 14)), ring(tuple(h(-.325, .86, .055)), .112, .034, 9, 5, (-50, 0, 14)).zoned('scr2')), 'scr1', 'head', line=.7, contact=.3, dens=1.2); f.mirror('hornL', 'scrunchL')
ear = solid(horn(h(-.42, .40, .10), h(-1.30, .62, -.42), .20, bend=(0, .20, .04), n=8, rows=7, flat=.42, power=.7)); f.add('earL', ear, 'skin', 'earL', line=.9, contact=.4, dens=1.2); f.add('studL', same([globe(h(-1.00, .60, -.17), (.040, .040, .030), 6, 4), globe(h(-.90, .585, -.115), (.032, .032, .026), 6, 4)]), 'wire', 'earL', line=.4, contact=.1); f.mirror('earL', 'studL')
lock = lambda a, b, r, bend: solid(horn(h(*a), h(*b), r, bend=bend, n=5, rows=5, flat=.7))                                       # noqa: E731
f.add('fringe', merge(lock((.02, .74, .60), (-.40, .72, 1.20), .125, (0, .20, .06)), lock((.12, .75, .58), (.06, .70, 1.28), .120, (0, .22, .06)), lock((-.10, .76, .52), (-.66, .80, .82), .105, (0, .16, .10))), 'mane', 'fringe', line=.8, contact=0, dens=1.3)
f.add('tuft', merge(lock((0, .70, .30), (.10, .92, -.42), .13, (0, .16, 0)), lock((.10, .62, .10), (.30, .62, -.60), .12, (0, .16, 0)), lock((-.10, .62, .10), (-.26, .58, -.62), .12, (0, .16, 0)), lock((0, .50, -.12), (.02, .40, -.72), .12, (0, .12, 0))), 'mane', 'tuft', line=.8, contact=0, dens=1.3)
# ---- the bridle: headgear of her dentist
RG = h(-.665, .02, .70); f.add('bow', pipe([h(-.40, -.16, 1.42), h(-.44, -.14, 1.66), h(-.24, -.10, 1.94), h(0, -.09, 2.02), h(.24, -.10, 1.94), h(.44, -.14, 1.66), h(.40, -.16, 1.42)], .019, 4, 16), 'wire', 'head', line=.5, contact=.1, dens=1.1)
f.add('gearL', pipe([h(-.44, -.14, 1.66), h(-.58, -.08, 1.20), tuple(RG)], .019, 4, 6), 'wire', 'head', line=.5, contact=.2); f.add('ringL', ring(tuple(RG), .098, .026, 12, 5, (0, 0, 90)), 'gold', 'head', line=.6, contact=.2, dens=1.2); f.mirror('gearL', 'ringL')
band = [tuple(RG + (0, .04, -.08)), h(-.665, .16, .34), h(-.50, .44, .0), h(-.24, .66, -.17), h(0, .72, -.20), h(.24, .66, -.17), h(.50, .44, .0), h(.665, .16, .34), tuple(RG * (-1, 1, 1) + (0, .04, -.08))]
bd = []
for q in [np.array(q) - H for q in band]: d_ = q - V3(0, .20, .30); p_, n_ = onskin(E, H + V3(0, .20, .30), d_); bd.append(tuple(p_ + n_ * .022))      # noqa: E702
f.add('band', pipe(bd, .022, 4, 20, flat=3.6, up=(0, .55, -.85)), 'band', 'head', line=.7, contact=.4, dens=1.5); f.add('gems', same([globe(tuple(np.array(bd[k])), (.036, .036, .036), 5, 4) for k in (2, 3, 4, 5, 6)]), 'gold', 'head', line=.4, contact=.2)
# ---- back: plectrums like her father's, a small plug at the end of the tail
pick = lambda s: plate([(x * s, y * s) for x, y in ((-.16, -.30), (.16, -.30), (.40, .10), (.58, .56), (.46, .78), (0, .90), (-.46, .78), (-.58, .56), (-.40, .10))], .20 * s, .05 * s)     # noqa: E731
SP = np.array([TE] + TL[::-1] + [V3(0, 1.30, -4.2), V3(0, 1.32, -2.6), V3(0, 1.38, -1.0)] + NK + [H, h(0, .30, .8)])
for k, (G_, c, b, s) in enumerate(((S, (0, 1.2, -5.55), 'tail1', .42), (S, (0, 1.1, -6.25), 'tail2', .38), (S, (0, 1.05, -6.9), 'tail2', .33), (S, (0, 1.05, -7.5), 'tail3', .28), (S, (0, 1.08, -8.05), 'tail4', .24), (S, (0, 1.2, -8.6), 'tail4', .20), (S, (0, 1.35, -9.05), 'tail5', .16))):
    c = V3(*c); j = min(range(len(SP)), key=lambda i: np.linalg.norm(SP[i] - c)); t_ = nrm(SP[min(j + 1, len(SP) - 1)] - SP[max(j - 1, 0)]); u_ = nrm(V3(0, 1, 0) - t_ * t_[1]); p_, n_ = onskin(G_, c, u_); M_ = np.stack([np.cross(u_, -t_), u_, -t_], 1) @ rot((0, 90, 0)); f.add('pick%d' % k, pick(s).at((0, 0, 0), R=M_ @ rot((0, 0, 16))).at(tuple(p_ - u_ * .02)), 'pick%d' % (k % 2), b, line=.8, contact=.4, dens=.7)      # noqa: E702
def crest(c, b, r, k, name):                                                                                                       # a row of locks down her neck: that is what the one in front has before the eyes
    p_, n_ = onskin(N, c, (0, 1, -.15)); f.add(name, merge(*[solid(horn(p_ + V3(x, -.05, .10), p_ + V3(x * 2.6, .15 + .05 * (x == 0), -.36 - .06 * (x == 0)), r, bend=(0, .13, .02), n=5, rows=5, flat=.7)) for x in ((0, -.10, .10) if k else (0,))]), 'mane', b, line=.7, contact=0, dens=1.2)


crest((0, 2.02, 1.78), 'neck3', .105, 1, 'crest1'); crest((0, 1.88, 1.36), 'neck2', .110, 1, 'crest2'); crest((0, 1.74, .95), 'neck1', .100, 1, 'crest3')
td = nrm(TE - TL[-1]); f.add('plug', turned([(0, .30), (.21, .30), (.25, .22), (.25, -.12), (.18, -.16), (.18, -.22), (.25, -.25), (.25, -.33), (.12, -.36), (.105, -.62), (.12, -.64), (.12, -.70), (.105, -.72), (.105, -.92), (.07, -.98), (.10, -1.05), (.07, -1.14), (0, -1.20)], 8, at=(0, 0, 0), zones=['band'] * 5 + ['gold'] * 4 + ['wire'] * 3 + ['gold'] * 5).at((0, 0, 0), R=look(-td) @ rot((-90, 0, 0)) if False else _align(Y_, X_, -td, X_)).at(tuple(TE)), 'gold', 'tail5', line=.8, contact=.3, dens=.8)
# ---- wings
f.C0, f.D0 = nrm(F1 - WW), nrm((F2 - WW) * .6 + (F3 - WW) * .4); wingparts(f, WS, WE, WW, F1, F2, F3, WB, .17, zones=('web', 'web'), thick=.045, seg=(6, 5), arm='skin2', lineR=.8)
for q in ('wingaL', 'wingbL', 'wingcL'): f.get(q).dens = .42; f.get(q).contact = 0                                                                     # noqa: E701
# ---- arms and legs, chipped nail polish
A_ = Sculpt(res=.045, zone='skin', bone='armL'); A_.add(ell(SH + (.02, .04, 0), (.42, .50, .47))).add(cone(SH + (-.08, -.12, -.10), EL, .33, .25), .12, 'skin', 'armL').add(cone(EL, WR, .25, .19), .08, 'skin', 'foreL').add(ell(WR + (0, -.11, .16), (.30, .185, .31)), .08, 'skin', 'handL')
FG = [(-.20, 0), (0, .05), (.20, 0)]
for x, dz in FG: A_.add(ell(WR + (x, -.17, .40 + dz), (.115, .125, .15)), .04, 'skin', 'handL')                                 # noqa: E701
f.sculpt('armL', A_, tris=600, weights=Soft(.16), dens=.75, contact=.5); f.mirror('armL'); f.add('nailL', same([solid(ell_ := globe(tuple(WR + (x, -.13, .53 + dz)), (.068, .072, .075), 6, 4)) for x, dz in FG]), 'nail', 'handL', line=.5, contact=.2); f.mirror('nailL')
f.add('bandsL', merge(ring(tuple(lerp(EL, WR, .62)), .235, .034, 10, 4, (50, 0, 8)), ring(tuple(lerp(EL, WR, .78)), .222, .030, 10, 4, (46, 0, 4)).zoned('scr2')), 'scr1', 'foreL', line=.6, contact=.3); f.mirror('bandsL')
L = Sculpt(res=.05, zone='skin', bone='legL'); L.add(ell(HP + (-.02, -.05, .05), (.52, .64, .70))).add(cone(HP + (-.12, -.15, .20), KN, .42, .32), .14, 'skin', 'legL').add(cone(KN, AN, .32, .22), .1, 'skin', 'shinL').add(ell(AN + (0, -.11, .22), (.34, .19, .40)), .08, 'skin', 'footL')
for x, dz in FG: L.add(ell(AN + (x * 1.1, -.17, .52 + dz), (.125, .125, .16)), .04, 'skin', 'footL')                            # noqa: E701
f.sculpt('legL', L, tris=640, weights=Soft(.18), dens=.68, contact=.15); f.mirror('legL'); f.add('toesL', same([solid(globe(tuple(AN + (x * 1.1, -.13, .66 + dz)), (.074, .074, .08), 6, 4)) for x, dz in FG]), 'nail', 'footL', line=.5, contact=.2); f.mirror('toesL')
# ---- the saddle: a quilt and four seats of the night bus
U_, V__ = np.linspace(-1, 1, 11), np.linspace(.50, -5.15, 12); GR = np.zeros((12, 11, 3))
for i, z in enumerate(V__):
    cy = 1.36 if z < -.6 else np.interp(z, [-.6, .3, .98], [1.40, 1.62, 1.74])
    for j, u in enumerate(U_): an = np.radians(100 * u); p_, n_ = onskin(NN, (0, cy, z), (np.sin(an), np.cos(an), 0), 3.); GR[i, j] = p_ + n_ * .045      # noqa: E702
def quilt(u, v):                                                                                                                  # noqa: E302
    u, v = np.ravel(u) * 10, np.ravel(v) * 11; a, b = np.minimum(u.astype(int), 9), np.minimum(v.astype(int), 10); x, y = (u - a)[:, None], (v - b)[:, None]; return (GR[b, a] * (1 - x) + GR[b, a + 1] * x) * (1 - y) + (GR[b + 1, a] * (1 - x) + GR[b + 1, a + 1] * x) * y


WB_ = lambda V: (lambda k: dict(chest=k, hips=1 - k))(ss(-2.9, -1.7, V[:, 2]))                                                    # noqa: E305,E731
f.add('quilt', sheet(quilt, 10, 11, .05, zones=('quilt', 'quilt')), 'quilt', WB_, line=.9, contact=.4, dens=1.15); f.add('hem', merge(*[pipe([GR[i, j] + V3(-np.sign(5 - j) * .0, 0, 0) for i in range(12)], .040, 4, 11) for j in (0, 10)], pipe([GR[0, j] for j in range(11)], .046, 5, 10), pipe([GR[11, j] for j in range(11)], .040, 4, 9)), 'hem', WB_, line=.7, contact=.3, dens=.9)
BL = [GR[i, j] + V3(0, -.10, 0) for j in (0, 10) for i in range(0, 12, 2 if j else 2)]; f.add('bobbles', same([globe(tuple(q), (.070, .080, .070), 5, 4) for q in BL]), 'mane', WB_, line=.6, contact=.2, dens=.7)
for k, s_ in enumerate(SEAT):
    b = 'chest' if k < 2 else 'hips'; z = s_[2]; low = onskin(NN, (0, 1.40, z), (0, 1, 0), 3.)[0][1] - .02; f.add('seat%d' % k, merge(rounded((.72, 2.40 - low, .74), .075, at=(0, (2.40 + low) / 2, z - .02)), rounded((.70, .46, .13), .055, (-13, 0, 0), (0, 2.58, z - .47))), 'moquette', b, line=.9, contact=.4, dens=1.25)
    f.add('grab%d' % k, merge(pipe([(-.25, 2.72, z - .50), (-.24, 2.90, z - .56), (0, 2.94, z - .57), (.24, 2.90, z - .56), (.25, 2.72, z - .50)], .030, 6, 8), *[globe((s * .25, 2.735, z - .505), (.05, .05, .05), 5, 4) for s in (-1, 1)]), 'yellow', b, line=.6, contact=.2)
f.add('girth', merge(*[pipe([onskin(S, (0, y, z), (np.sin(a), np.cos(a), 0), 3.)[0] + V3(np.sin(a), np.cos(a), 0) * .012 for a in np.radians(np.linspace(94, 266, 11))], .030, 4, 12, flat=3.2, up=(0, 0, 1)) for z, y in ((-1.35, 1.36), (-3.55, 1.32))]), 'band', WB_, line=.7, contact=.4, dens=.8)
zc = lambda a: .44 - .56 * np.sin(np.pi * np.clip((np.degrees(a) - 98) / 164, 0, 1)) ** .8                                       # noqa: E731    from the hem of the quilt down over the seam of neck and chest
f.add('collar', pipe([onskin(NN, (0, 1.52, zc(a)), (np.sin(a), np.cos(a), 0), 3.)[0] + V3(np.sin(a), np.cos(a), 0) * .02 for a in np.radians(np.linspace(98, 262, 15))], .040, 4, 18, flat=2.6, up=(0, .2, 1)), 'band', 'chest', line=.7, contact=.2, dens=.9)
pb, pn = onskin(NN, (0, 1.52, zc(np.pi)), (0, -.94, .34), 3.); f.add('pendant', pick(.44).at((0, 0, 0), R=look(pn) @ rot((0, 0, 180))).at(tuple(pb + pn * .07)), 'belly', 'chest', line=.8, contact=0, dens=1.2)

G = dict(grime=0, scuff=0); f.coat('skin', '#a43ab8', shade='#3c1a8a', hi='#ffa8f0', rim='#c65ce0', dots=.7, shine=.05, ao=.75, **G); f.coat('skin2', '#7a2ab0', shade='#2a1078', hi='#e898ff', shine=.05, **G); f.coat('belly', '#ffa63a', shade='#e0503a', hi='#fff0b0', rim='#ffc47a', dots=.55, solid=.35, ao=.55, light=.5, **G); f.coat('nostril', '#4a1478', shade='#2a0a50', light=0, **G)
f.coat('maw', '#d02a78', shade='#7a0c58', light=0, crease=.3, ao=.4, glow=.2, **G); f.coat('tongue', '#ff7aa8', shade='#c0307a', hi='#ffd8e8', shine=.3, glow=.1, **G); f.coat('teeth', '#fffdf4', shade='#d8d0f0', glow=.5, ao=.1, crease=0, light=0, dots=.2, **G); f.coat('wire', '#c8f4ff', shade='#5a7ac8', hi='#ffffff', shine=.6, glow=.15, ao=.4, line=.6, **G)
f.coat('lash', '#2a0c50', shade='#180430', light=0, **G); f.coat('mane', '#ff8a1e', shade='#d8383a', hi='#ffe88a', shine=.10, ao=.45, crease=0, **G); f.coat('horn', '#ffe8b8', shade='#d88a5a', hi='#ffffff', shine=.2, **G); f.coat('scr1', '#2ad8d8', shade='#1a5ac0', hi='#d0ffff', **G); f.coat('scr2', '#ffe03a', shade='#e0782a', hi='#ffffd8', **G); f.coat('band', '#ff4a9a', shade='#a0187a', hi='#ffc8e8', **G); f.coat('gold', '#ffc42a', shade='#c0541c', hi='#fff8c0', shine=.4, glow=.08, **G)
f.coat('pick0', '#ff9a2a', shade='#d0303a', hi='#fff0a8', shine=.18, **G); f.coat('pick1', '#ffd23a', shade='#e0602a', hi='#ffffd0', shine=.18, **G); f.coat('web', '#ff9a3a', shade='#d0305a', hi='#ffe8a0', glow=.30, light=.3, dots=.5, ao=.5, **G); f.coat('claw', '#ffe8b8', shade='#d88a5a', shine=.2, **G); f.coat('nail', '#2ae0d0', shade='#1a78c0', hi='#e0ffff', shine=.5, **G)
f.coat('quilt', '#2a2a8a', shade='#140c50', hi='#6a7aff', shine=0, **G); f.coat('hem', '#ffd23a', shade='#d8641a', hi='#fffac0', **G); f.coat('moquette', '#12a0a8', shade='#0c4a88', hi='#7af0e0', ao=.6, **G); f.coat('yellow', '#ffd61a', shade='#d8781a', hi='#fffac0', shine=.35, glow=.45, **G)
RND = np.random.default_rng(5); FR = [(sg * RND.uniform(.20, .55), RND.uniform(.05, .34), RND.uniform(.70, 1.35), RND.uniform(.016, .030)) for sg in (-1, 1) for _ in range(9)]; SPOT = np.stack([RND.uniform(-6.4, -1, 60), RND.uniform(-4.6, 0, 60)], 1); SPR = RND.uniform(.07, .20, 60)


@f.under
def pattern(t):
    P = t.P; s, r, a = t.along(SP, 160); aa = np.abs(a); body = t.at('body', 'neck') * t.at('skin'); gz = 1.95 - .15 * ss(3, 6, s); und = body * (aa > gz); jw = t.at('jaw') * t.at('skin') * (t.N[:, 1] < -.15); bz = (und + jw) > .5; t.zone[bz] = f._z('belly'); t.fill(bz * 1., '#ffa63a')
    sk = body * (1 - und); d = t.noise(1.6, 2, 3); t.fill(sk * t.edge((.62 - d) * .5), '#7a2ab0'); row = np.floor(s / .20); u = np.mod(s / .20, 1) - .5; w = a * np.maximum(r, .25) / .23 + .5 * np.mod(row, 2); v = np.mod(w, 1) - .5; arc = (np.hypot(v * 1.05, (u + .32) * .86) - .60) * .20; t.fill(sk * t.line(arc, .0075) * (u > -.1) * t.at('neck'), '#6a1fa0'); t.fill(sk * t.line(arc, .010) * (u > -.1) * t.at('body') * (np.mod(row * 7 + np.floor(w) * 3, 5) < 2.5), '#7a2ab0')
    t.fill(sk * t.edge(np.hypot(np.mod(s + .3, 1.15) - .575, (aa - 1.15) * r) - .15), '#ff9a3a'); t.fill(sk * t.edge(np.hypot(np.mod(s + .3, 1.15) - .575, (aa - 1.15) * r) - .08), '#ffd86a')
    hd = t.at('head', 'jaw') * t.at('skin'); l = P - H; t.fill(hd * ss(1.0, 1.55, l[:, 2]) * (l[:, 1] > -.12) * .6, '#d070e0')
    for x, y, z, q in FR: t.fill(t.at('head') * t.at('skin') * t.edge(np.hypot(l[:, 0] - x, l[:, 2] - z) - q) * (l[:, 1] > -.05), '#ffb04a')                                 # noqa: E701
    for sg in (-1, 1): t.fill(t.at('head') * t.at('skin') * t.edge(np.linalg.norm((l - (sg * .60, .08, .86)) * (.5, 1., .8), axis=1) - .115) * .85, '#ff5ab0')      # noqa: E701      blush
    e = t.at('earL') * t.at('skin'); t.fill(e * (t.N[:, 2] > .15) * t.edge(np.abs(l[:, 1] - .55) - .085) * (l[:, 0] < -.52), '#ff9a4a')
    w_ = t.at('web'); X = np.stack([-np.abs(P[:, 0]), P[:, 2]], 1); g = np.clip((np.abs(P[:, 0]) - 1.2) / 5, 0, 1); t.fill(w_ * t.edge((.50 - g - .10 * t.noise(1.2, 2, 8)) * .8), '#ff6a6a'); t.fill(w_ * t.edge((.82 - g - .10 * t.noise(1.2, 2, 9)) * .8), '#e83a9a'); D = np.full(t.n, 9.); o = np.flatnonzero(w_ > 0); d_, k_ = cKDTree(SPOT).query(X[o], k=4); D[o] = (d_ - SPR[k_]).min(1); t.fill(w_ * t.edge(D), '#8a2ab0'); t.fill(w_ * t.edge(D + .045), '#a84ad0')
    t.fill(t.at('hornL') * t.bands(l[:, 1] - .5 * l[:, 2], .13, .22), '#e0a070'); t.fill(t.at('scr1') * t.bands(P[:, 0] * 1.3 + P[:, 2], .06, .3), '#8af8f0'); t.fill(t.at('band') * t.bands(P[:, 0] + P[:, 1], .16, .28), '#ffd84a')
    q = t.at('quilt'); z = P[:, 2]; x = (aa * 1.02) * 1.; zz = np.abs(np.mod(z / .50, 1) - .5) * .5; bnd = x + zz * .9; k = np.floor(bnd / .16); [t.fill(q * (np.mod(k, 5) == i), c) for i, c in ((1, '#ff4a8a'), (2, '#2a2a8a'), (3, '#ffb02a'), (4, '#1aa8b0'))]; t.fill(q * t.edge(np.abs(np.mod(bnd / .16 + .5, 1) - .5) * .16 - .012), '#fff0c8')
    m = t.at('moquette'); U1, V1 = P[:, 0], P[:, 2] + P[:, 1]; c1 = np.mod(U1 / .24 + .5 * np.mod(np.floor(V1 / .20), 2), 1) - .5; c2 = np.mod(V1 / .20, 1) - .5; id_ = np.mod(np.floor(V1 / .20) * 3 + np.floor(U1 / .24 + .5 * np.mod(np.floor(V1 / .20), 2)) * 5, 4)                                  # the cloth of the night bus: squiggles, wedges and dots
    t.fill(m * (id_ == 0) * t.edge(np.abs(c2 * .20 - .035 * np.sin(c1 * 14)) + .3 * np.maximum(0, np.abs(c1) - .36) - .017), '#ff5aa0'); t.fill(m * (id_ == 1) * t.edge(np.hypot(c1 * .24, c2 * .20) - .045), '#ffd83a'); t.fill(m * (id_ == 2) * t.edge(np.maximum(-c2 * .2 - .05, c2 * .2 + np.abs(c1) * .4 - .06)), '#6a3ad8'); t.fill(m * (id_ == 3) * t.edge(np.abs(np.abs(c1 * .24) - .035) - .012) * (np.abs(c2) < .3), '#fff0d8')


@f.over
def ink(t):
    P = t.P; s, r, a = t.along(SP, 160); aa = np.abs(a); body = t.at('body', 'neck'); gz = 1.95 - .15 * ss(3, 6, s); und = body * (aa > gz); q = np.mod(s / .42, 1); t.fill(und * t.edge(np.abs(q - .5) * .42 - .012), '#c8402a'); t.fill(und * t.edge(np.abs(np.mod(q + .10, 1) - .5) * .42 - .022) * .7, '#fff0b0'); t.fill(body * t.line((aa - gz) * r, .012), '#3a0a50')
    for sg in (-1, 1): t.stroke([h(sg * .30, .27, 1.18), h(sg * .16, .33, 1.28), h(sg * .02, .30, 1.30)], .010, '#5a1a80', on='head'); t.stroke([h(sg * .56, .30, .74), h(sg * .46, .24, .98), h(sg * .30, .27, 1.08)], .010, '#5a1a80', on='head')      # noqa: E701,E702
    w_ = t.at('web'); X = np.stack([-np.abs(P[:, 0]), P[:, 2]], 1); W2 = np.array([WW[0], WW[2]])
    for T, a_ in ((F1, .5), (F2, .5)):                                                                                            # veins that branch from the wrist
        o = F2 if T is F1 else F3; m2 = (np.array([T[0], T[2]]) + np.array([o[0], o[2]])) / 2; d = m2 - W2; L_ = np.linalg.norm(d); d = d / L_; al = (X - W2) @ d; ac = (X - W2) @ np.array([-d[1], d[0]]); t.fill(w_ * t.line(ac - .10 * np.sin(al * 2.2), .012) * (al > .2) * (al < L_ * .8), '#a01a6a')      # noqa: E702
        for k in (1.0, 1.7, 2.4): t.fill(w_ * t.line(np.abs(ac) - (al - k) * .55, .009) * (al > k) * (al < k + .75), '#a01a6a')      # noqa: E701


# ------------------------------------------------------------------------------------------------ states
K = lambda *q: np.array(q, float)                                                                                                 # noqa: E731
FOLD = dict(w=K(-1.15, .45, .20), wp=K(-.5, 1.0, -1.0), wc=K(-.30, -.16, -.95), wd=K(-.16, -.40, -.90)); OPEN = dict(w=WW - WS, wp=K(0, 1, -.6), wc=F1 - WW, wd=(F2 - WW) * .6 + (F3 - WW) * .4)
STAND = dict(hip=K(0, 0, 0), hr=K(0, 0, 0), cr=K(0, 0, 0), fl=AN * 1., fr=AN * (-1, 1, 1), fla=K(0, -6, 0), fra=K(0, 6, 0), al=WR * 1., ar=WR * (-1, 1, 1), ala=K(0, -4, 0), ara=K(0, 4, 0), hd=K(0, 3.30, 1.55), ha=K(9, 0, 0), nb=K(0, .62, .78), ni=K(0, .55, .83), tail=K(.1, .95, -6.2, .5, .45, -7.3, 1.2, .30, -8.3, 2.1, .55, -9.1), jaw=K(2), lid=K(0, 0), low=K(0), brow=K(0, 0), look=K(0, 0), ear=K(0, 0), **FOLD)
def S_(base, **kw): d = dict(base); d.update({k: np.asarray(v, float) for k, v in kw.items()}); return d                          # noqa: E302
def add_(S, **kw): return dict(S, **{k: np.asarray(S[k], float) + np.asarray(v, float) for k, v in kw.items()})                     # noqa: E302
FLY = S_(STAND, fl=(-.86, .62, -5.0), fr=(.86, .62, -5.0), fla=(52, -8, 0), fra=(52, 8, 0), al=(-.80, .52, -.30), ar=(.80, .52, -.30), ala=(48, 0, 0), ara=(48, 0, 0), hd=tuple(H), ha=(0, 0, 0), nb=(0, .17, 1), ni=(0, .36, .93), tail=(0, 1.12, -6.4, 0, 1.0, -7.6, 0, 1.12, -8.8, 0, 1.5, -10.1), **OPEN)                                          # noqa: E305
LIE = S_(STAND, hip=(0, -.36, 0), fl=(-1.36, .30, -3.5), fr=(1.36, .30, -3.5), fla=(0, -28, 0), fra=(0, 28, 0), al=(-1.14, .30, -.05), ar=(1.14, .30, -.05), ala=(0, -14, 0), ara=(0, 14, 0), hd=(0, .62, 2.25), ha=(0, 0, 0), nb=(0, -.15, 1), ni=(0, .05, 1), tail=(.2, .60, -6.2, 1.0, .34, -7.2, 2.0, .26, -7.7, 3.0, .40, -7.5))
SLEEP = S_(LIE, hd=(-.75, .60, 2.05), ha=(0, -34, 8), lid=(62, 62), low=16, ear=(16, 16), brow=(0, -.02), jaw=0, tail=(.7, .56, -6.1, 1.9, .34, -6.4, 2.7, .26, -5.6, 2.9, .30, -4.5))
SIT = S_(STAND, hip=(0, -.34, -.3), hr=(-30, 0, 0), cr=(-8, 0, 0), fl=(-1.10, .32, -2.7), fr=(1.10, .32, -2.7), fla=(-14, -16, 0), fra=(-14, 16, 0), al=(-.36, 1.95, -.15), ar=(.36, 1.95, -.15), ala=(10, 34, 0), ara=(10, -34, 0), hd=(0, 4.35, .55), ha=(10, 0, 0), nb=(0, .6, .8), ni=(0, .8, .6), tail=(.4, .62, -6.0, 1.5, .30, -6.4, 2.6, .26, -5.6, 3.1, .42, -4.6))
SAD = S_(STAND, hip=(0, -.12, 0), cr=(5, 0, 0), hd=(0, 1.35, 2.25), ha=(30, 0, 0), nb=(0, .10, 1), ni=(0, .5, .87), ear=(34, 34), lid=(24, 24), low=6, brow=(-24, .04), w=(-1.25, .05, .35), jaw=0, tail=(.05, .62, -6.2, .2, .28, -7.4, .4, .24, -8.6, .6, .24, -9.8))
NR, CH = V3(0, .13, 1.80), V3(0, -.40, 1.05)                                                                                     # nose tip and chin from the bone of the head
def reach(at, part, x=0., y=0., z=0.): return V3(*at) - rot((x, y, z)) @ part                                                    # noqa: E302


def pose(p, S):
    p.move('hips', *S['hip']); p.rot('hips', *S['hr']); p.rot('chest', *S['cr']); A = _ortho(p.world()[0][p.sk.i('hips')]); C = _ortho(p.world()[0][p.sk.i('chest')])
    for q, s in (('L', -1), ('R', 1)): l = q.lower(); p.ik('leg' + q, 'shin' + q, 'foot' + q, S['f' + l], A @ V3(s * .55, .6, 1.), flat=False); p.face('foot' + q, rot(S['f' + l + 'a'])); p.ik('arm' + q, 'fore' + q, 'hand' + q, S['a' + l], C @ V3(s * .7, .1, -1.), flat=False); p.face('hand' + q, rot(S['a' + l + 'a']))      # noqa: E702
    neckto(p, NB, S['hd'], rot(S['ha']), S['nb'], S['ni'], .42); T = np.asarray(S['tail']).reshape(-1, 3); b = p.where('tail1'); chain(p, TB, TE + td * 1.2, [b, b + A @ V3(0, -.10, -1) * .55] + list(T), A @ X_)
    p.C0, p.D0 = f.C0, f.D0; wingpose(p, S['w'], S['wp'], S['wc'], S['wd']); p.rot('jaw', float(np.ravel(S['jaw'])[0])); a, y = S['brow']; p.rot('browL', 0, 0, -a); p.rot('browR', 0, 0, a); p.move('browL', y=y); p.move('browR', y=y); lo_ = float(np.ravel(S['low'])[0]); e1, e2 = S['ear']; p.rot('earL', 0, 0, e1); p.rot('earR', 0, 0, -e2)
    for n, k in (('L', 0), ('R', 1)): p.rot('lid' + n, float(S['lid'][k])); p.rot('low' + n, -lo_); p.rot('eye' + n, S['look'][0], S['look'][1])                                                                                                                                # noqa: E702
    return p


def swell(p, k): p.size('chest', 1 + .030 * k, 1 + .035 * k, 1.); return p
def flap(S, u, amp=1., n=1, base=6., body=.16):                                                                                    # noqa: E302
    a = np.cos(TAU * u * n); b = np.cos(TAU * (u * n - .10)); c = np.cos(TAU * (u * n - .19)); up_ = max(0, -np.sin(TAU * (u * n - .02))); z = -(base + 30 * amp * a); S = dict(S); S['w'] = turnv(OPEN['w'] * (1 - .12 * up_ * amp), z); S['wp'] = turnv(OPEN['wp'], z); S['wc'] = turnv(OPEN['wc'] + V3(.5, 0, -1.0) * up_ * amp, -(base + 40 * amp * b)); S['wd'] = turnv(OPEN['wd'] + V3(.3, 0, -.5) * up_ * amp, -(base + 46 * amp * c)); S['hip'] = S['hip'] + V3(0, -body * amp * np.sin(TAU * (u * n - .02)), 0); return S


def wavetail(S, u, a=1., n=1, y=.6): T = np.array(S['tail'], float).reshape(-1, 3); k = np.arange(1, 5); T[:, 0] += a * k * .13 * np.sin(TAU * (u * n - .13 * k)); T[:, 1] += a * y * k * .10 * np.cos(TAU * (u * n - .13 * k)); return dict(S, tail=T.ravel())      # noqa: E702
def paddle(S, u, a=1.): return add_(S, fl=(0, .10 * a * wave(u, 1), .14 * a * wave(u, 1, .2)), fr=(0, -.10 * a * wave(u, 1), -.14 * a * wave(u, 1, .2)), al=(0, .05 * a * wave(u, 1, .4), .05 * a * wave(u, 1, .1)), ar=(0, -.05 * a * wave(u, 1, .4), -.05 * a * wave(u, 1, .1)))      # noqa: E302
blinks = lambda u, *at: max([62 * bump(u, x - .025, x + .03) for x in at])                                                       # noqa: E731
SWG = [(['fringe'], 2.6, .20, .8), (['tuft'], 2.2, .22, .8), (['earL', 'earR'], 3.2, .30, .7)]; LP = dict(loop=True, follow=SWG, floor=None); ONE = dict(follow=SWG, floor=None); br = lambda u: np.sin(np.pi * np.clip(u / .45, 0, 1) * .5) ** 2 * (1 - ss(.45, .95, u))                # noqa: E731


def idle(p, t, u): k = br(u); w = wave(u, 1); b = blinks(u, .32, .38, .80); pose(p, wavetail(add_(STAND, hd=(.16 * w, .06 * k, 0), ha=(-2 * k, 9 * w, 5 * wave(u, 1, .2)), look=(0, 12 * wave(u, 1, .12)), lid=(b, b), ear=(5 * wave(u, 2), 5 * wave(u, 2, .3)), jaw=1.5 * k), u, 1.2)); swell(p, k); return p


f.clip('idle', 4.0, fn=idle, **LP)


def walk(p, t, u):                                                                                                                # diagonal pairs, 3 m per cycle
    S = dict(STAND); D = .58
    for n, ph, lift in (('fl', .0, .30), ('ar', .06, .26), ('fr', .5, .30), ('al', .56, .26)):
        v = np.mod(u + ph, 1); L_ = 3.0 * D; x = v / D; dz, dy = (L_ * (.5 - x), 0) if v < D else (L_ * (-.5 + ss(D, 1, v)), lift * np.sin(np.pi * (v - D) / (1 - D))); S[n] = np.asarray(STAND[n], float) + V3(0, dy, dz * (1. if n[0] == 'f' else .92) + (.12 if n[0] == 'a' else 0)); S[n + 'a'] = np.asarray(STAND[n + 'a'], float) + K((0 if v < D else 34 * np.sin(np.pi * (v - D) / (1 - D)) * (1 if n[0] == 'f' else 1.2)), 0, 0)      # noqa: E702
    w = wave(u, 1); S = add_(S, hip=(.07 * w, -.10 + .05 * wave(u, 2, .1), 0), hr=(0, 3 * w, 3 * w), cr=(0, -5 * w, -2 * w), hd=(.10 * w, .07 * wave(u, 2, .3), .1), ha=(3 * wave(u, 2, .2), 0, 4 * w), ear=(8 * wave(u, 2, .4),) * 2); pose(p, wavetail(S, u, 1.8)); return p


f.clip('walk', 1.2, fn=walk, **LP); f.clip('move', 1.2, fn=walk, **LP)
# ---- over the wall: her chin at the origin, the rest hangs behind and below it
PEEP = S_(STAND, hip=(0, -5.65, -.55), hr=(-58, 0, 0), cr=(-6, 0, 0), fl=(-1.0, -6.4, -4.4), fr=(1.0, -6.4, -4.4), al=(-.8, -1.9, -1.75), ar=(.8, -1.9, -1.75), ala=(-60, 0, 0), ara=(-60, 0, 0), hd=reach((0, 0, 0), CH, 2), ha=(2, 0, 0), nb=(0, .45, .9), ni=(0, .55, .83), tail=(0, -6.2, -5.2, 0, -6.4, -6.2, 0, -6.4, -7.2, 0, -6.4, -8.2), low=0, brow=(-12, .05), ear=(6, 6))


def peep(p, t, u): d = key(u, (0, 0), (.46, 0), (.53, 1), (.70, 1), (.80, 0, 'back'), (1, 0)); w = wave(u, 1); b = blinks(u, .18, .40, .60, .66); S = add_(PEEP, hd=(.10 * w * (1 - d), -.52 * d + .02 * wave(u, 2), -.05 * d), ha=(-8 * d, 10 * w * (1 - d), 4 * w), look=(-4 * d, 18 * wave(u, 1, .1) * (1 - d) + 16 * wave(u, 3) * d), lid=(b - 10 * d, b - 10 * d), brow=(-10 * d, .05 * d), ear=(22 * d, 22 * d)); pose(p, S); return p      # sees you, ducks, looks again


f.clip('peep', 4.0, fn=peep, **LP)
def hic(t, at): return key(t, (0, 0), (at - .30, .8), (at - .05, 1), (at + .03, -1, 'in'), (at + .22, -.25), (at + .42, 0)), bump(t, at - .06, at + .26)      # noqa: E302    swallow (+) and jolt (-), mouth


def hicc(p, S, t, at, body=1., rise=.16):
    q, m = hic(t, at); s, j = max(q, 0), max(-q, 0); S = add_(S, hd=(0, -.10 * s + rise * j, -.16 * s + .14 * j), ha=(12 * s - 20 * j, 0, 0), jaw=-2 * s + 30 * m, lid=(30 * s * (t < at) - 34 * j, 30 * s * (t < at) - 34 * j), brow=(-6 * s - 14 * j, -.03 * s + .10 * j), ear=(16 * s - 34 * j, 16 * s - 34 * j), hip=(0, body * (-.10 * s + .20 * j), 0)); pose(p, S); p.size('neck2', 1 + .13 * s, 1 + .13 * s, 1.); p.size('neck3', 1 + .10 * bump(t, at - .16, at + .06), 1 + .10 * bump(t, at - .16, at + .06), 1.); return p      # noqa: E702


f.clip('peephic', 1.1, fn=lambda p, t, u: hicc(p, PEEP, t, .62, 0, .34), events=dict(fire=.62), **ONE)


def hiccup(p, t, u): q, m = hic(t, .62); j = max(-q, 0); S = add_(STAND, al=(0, .22 * j, 0), ar=(0, .22 * j, 0), fl=(0, .10 * j, 0), fr=(0, .10 * j, 0), w=(-.5 * j, .5 * j, 0), tail=(0, 0, 0, 0, .3 * j, 0, 0, .7 * j, 0, 0, 1.1 * j, 0)); hicc(p, S, t, .62, 1.1, .30); return p


f.clip('hiccup', 1.1, fn=hiccup, events=dict(fire=.62), **ONE)
SHY = S_(STAND, hip=(0, -.12, -.15), cr=(-4, 0, 0), hd=(0, 2.45, 1.05), ha=(20, 0, 0), nb=(0, .75, .6), ni=(0, .4, .9), w=(-.42, .42, 3.05), wp=(-1, .7, .2), wc=(.90, -.55, .10), wd=(.45, -.92, -.10), ear=(26, 26), brow=(-22, .06), jaw=0, lid=(10, 10))
f.clip('shy', 2.4, fn=lambda p, t, u: (lambda o, w: pose(p, wavetail(add_(SHY, w=(-.70 * o, .10 * o, -.1 * o), wc=(-.75 * o, 0, .3 * o), hd=(.05 * w, .10 * o, .05 * o), ha=(-8 * o, 6 * w, 0), look=(-6 * o, 14 * wave(u, 1, .3)), lid=(26 * (1 - o) + blinks(u, .5), 26 * (1 - o) + blinks(u, .5))), u, .6)))(ss(.25, .42, u) * (1 - ss(.68, .84, u)), wave(u, 1)), **LP)


def nuzzle(p, t, u): k = key(t, (0, 0), (.62, 1), (1.30, 1), (1.8, 0)); w = np.sin((t - .62) * 9) * bump(t, .60, 1.45); S = mix(STAND, S_(STAND, hip=(0, -.10, .25), cr=(7, 0, 0), nb=(0, .20, 1), ni=(0, .30, .95), ha=(8, 0, 0), hd=reach((0, 1.45, 4.55), NR, 8), lid=(56, 56), low=18, brow=(-8, .05), ear=(18, 18), jaw=0), k); S = add_(S, ha=(0, 8 * w, 16 * k + 7 * w), hd=(.10 * w - .05 * k, .05 * w, .06 * abs(w))); pose(p, wavetail(S, t / 1.8, 2.4 * k, 2)); return p


f.clip('nuzzle', 1.8, fn=nuzzle, events=dict(touch=.70), **ONE)


def sit(p, t, u): w = wave(u, 4); v = wave(u, 1); b = blinks(u, .22, .62, .67); pose(p, wavetail(add_(SIT, al=(.05 * w, .05 * w, 0), ar=(.05 * w, -.05 * w, 0), hd=(.14 * v, .05 * br(u), 0), ha=(0, 12 * v, 6 * wave(u, 1, .2)), look=(4, 14 * wave(u, 1, .1)), lid=(b, b), brow=(-8, .03)), u, 1.)); swell(p, br(u)); return p      # nervous fingers


f.clip('sit', 4.0, fn=sit, **LP)
f.clip('lie', 4.0, fn=lambda p, t, u: (lambda k, b: (pose(p, wavetail(add_(LIE, hd=(0, .03 * k, 0), ha=(-2 * k, 5 * wave(u, 1), 3 * wave(u, 1, .2)), look=(-10, 16 * wave(u, 1, .1)), lid=(b, b), ear=(6 * wave(u, 2), 6 * wave(u, 2, .3))), u, .7, y=.1)), swell(p, k * .6)))(br(u), blinks(u, .3, .7, .75)), **LP)
f.clip('sleep', 5.0, fn=lambda p, t, u: (lambda k: (pose(p, add_(SLEEP, hd=(0, .05 * k, 0), ha=(-3 * k, 0, 0), jaw=7 * bump(u, .5, .85), ear=(-8 * bump(u, .62, .68), 0))), swell(p, 1.6 * k)))(br(u)), **LP)
f.clip('sad', 3.0, fn=lambda p, t, u: (lambda k: (pose(p, wavetail(add_(SAD, hd=(.05 * wave(u, 1), .08 * k, 0), ha=(-5 * k, 7 * wave(u, 1), 0), look=(6, 8 * wave(u, 1, .2)), lid=(blinks(u, .7), blinks(u, .7))), u, .35, y=0)), swell(p, 1.4 * k)))(br(u)), **LP)


def cheer(p, t, u):
    j = abs(np.sin(TAU * u)); a = wave(u, 2, .1); S = S_(STAND, hip=(0, -.14 + .42 * j, 0), hr=(-9, 0, 5 * wave(u, 1)), hd=(.14 * wave(u, 1), 3.45 + .30 * j, 1.35), ha=(-4 + 8 * a, 0, 12 * wave(u, 1)), jaw=22 + 6 * a, lid=(20, 20), low=24, brow=(-10, .10), ear=(-20 * j, -20 * j)); z = -(26 + 26 * wave(u, 2, .2)); S = dict(S, w=turnv(OPEN['w'] * .92, z), wp=turnv(OPEN['wp'], z), wc=turnv(OPEN['wc'], z - 14), wd=turnv(OPEN['wd'], z - 16))
    for n, k in (('fl', 1), ('fr', 1), ('al', 1.3), ('ar', 1.3)): S[n] = np.asarray(S[n], float) + V3(0, max(0, j - .45) * .55 * k, 0)                                                                                                                                      # noqa: E701
    pose(p, wavetail(S, u, 2.6, 2)); return p


f.clip('cheer', 1.2, fn=cheer, **LP)
# ---- in the air
def air(p, u, amp=1., S=FLY, body=.16, base=6., n=1): pose(p, wavetail(paddle(flap(S, u, amp, n, base, body), u), u, 1.1)); return p                                                                     # noqa: E302
def nod(S, u, k=1.): return add_(S, hd=(0, .05 * k * wave(u, 1, .1), 0), ha=(2.5 * k * wave(u, 1, .3), 0, 0), ear=(9 * wave(u, 1, .2), 9 * wave(u, 1, .2)))                                                 # noqa: E302
F0 = lambda body=.16: wavetail(paddle(flap(nod(FLY, 0), 0, 1., 1, 6., body), 0), 0, 1.1)                                         # noqa: E731,E305    first moment of fly


f.clip('fly', 1.2, fn=lambda p, t, u: air(p, u, 1., nod(FLY, u)), events=dict(flap=.32), **LP); f.clip('glide', 4.0, fn=lambda p, t, u: air(p, u, .10, add_(nod(FLY, u, .6), hr=(0, 0, 3 * wave(u, 1)), ha=(0, 9 * wave(u, 1, .1), 0)), .10, 12.), **LP)
RB = lambda u: add_(nod(FLY, u, .8), lid=(blinks(u, .5), blinks(u, .5)))                                                         # noqa: E731
f.clip('ride', 1.6, fn=lambda p, t, u: air(p, u, .82, RB(u), 0., 8.), events=dict(flap=.42), **LP)
HOV = S_(FLY, fl=(-.92, .02, -4.1), fr=(.92, .02, -4.1), fla=(24, -6, 0), fra=(24, 6, 0), al=(-.92, .10, -.55), ar=(.92, .10, -.55), ala=(26, 0, 0), ara=(26, 0, 0), hd=(0, 2.32, 2.02), ha=(6, 0, 0), nb=(0, .32, .95), ni=(0, .42, .9), tail=(0, .85, -6.3, 0, .35, -7.4, 0, -.05, -8.4, 0, -.2, -9.5))
f.clip('hover', 1.2, fn=lambda p, t, u: air(p, u, 1.05, add_(HOV, ha=(2 * wave(u, 1), 0, 3 * wave(u, 1, .2)), ear=(9 * wave(u, 1, .2), 9 * wave(u, 1, .2))), 0., 10.), events=dict(flap=.32), **LP)


def hicride(p, t, u):                                                                                                             # neck and head only: the seats do not move
    q, m = hic(t, .45); s, j = max(q, 0), max(-q, 0); S = wavetail(paddle(flap(RB(0), t / 1.6 * (1.6 / .9), .82, 1, 8., 0.), t / .9), t / .9, 1.1); S = add_(S, hd=(0, -.05 * s + .10 * j, -.08 * s + .12 * j), ha=(9 * s - 15 * j, 0, 0), jaw=30 * m, lid=(26 * s * (t < .45) - 30 * j,) * 2, brow=(-6 * s - 14 * j, .10 * j), ear=(14 * s - 32 * j,) * 2, tail=(0, 0, 0, 0, .2 * j, 0, 0, .5 * j, 0, 0, .8 * j, 0), w=(0, -.25 * j, 0)); pose(p, S); p.size('neck3', 1 + .11 * s, 1 + .11 * s, 1.); return p


f.clip('hicride', .9, fn=hicride, events=dict(fire=.45), **ONE)


def takeoff(p, t, u):
    c = key(t, (0, 0), (.50, 1), (.72, 1), (.84, 0, 'in'), (1.8, 0)); k = key(t, (0, 0), (.72, 0), (1.15, 1), (1.8, 1)); w = key(t, (0, 0), (.15, 0), (.62, 1), (1.8, 1)); G_ = FLY; S = mix(STAND, S_(G_), k); W_ = flap(G_, (t - .78) / 1.02 * 1.0 if t > .78 else 0., key(t, (0, 0), (.3, 0), (.7, 1.4), (1.4, 1.2), (1.8, 1)), 1, 6., 0)
    for n in ('w', 'wp', 'wc', 'wd'): S[n] = lerp(np.asarray(STAND[n]), np.asarray(W_[n]), w)                                     # noqa: E701
    S = add_(S, hip=(0, -.34 * c + .25 * bump(t, .76, 1.5), 0), cr=(6 * c - 14 * bump(t, .76, 1.5), 0, 0), hd=(0, -.75 * c + .2 * bump(t, .76, 1.5), .2 * c), jaw=18 * bump(t, .7, 1.5), brow=(-14 * bump(t, .1, 1.5), .06 * bump(t, .1, 1.5)), lid=(26 * bump(t, .2, .8),) * 2); e = ramp(t, 1.3, 1.8); Fz = F0(); S = mix(S, Fz, e); pose(p, S); return p


f.clip('takeoff', 1.8, fn=takeoff, events=dict(step=.80), **ONE)


def land(p, t, u):
    k = key(t, (0, 0), (.45, .55), (.60, 1, 'in'), (1.4, 1)); q = bump(t, .56, 1.0); W_ = flap(FLY, t / .6 * 1.0, 1.3, 1, 10., 0) if t < .6 else flap(FLY, 1., 1.3, 1, 10., 0); S = mix(F0(), STAND, k); w = ramp(t, .62, 1.15)
    for n in ('w', 'wp', 'wc', 'wd'): S[n] = lerp(lerp(np.asarray(F0()[n]), np.asarray(W_[n]), ramp(t, 0, .1)), np.asarray(STAND[n]), w)      # noqa: E701
    S = add_(S, hip=(0, -.36 * q + .10 * bump(t, .1, .6), 0), hr=(-13 * bump(t, .05, .62), 0, 0), hd=(0, -.7 * q, .15 * q), ha=(14 * q, 0, 0), lid=(40 * bump(t, .5, .8),) * 2, brow=(-12 * bump(t, .05, .9), .05), ear=(-26 * bump(t, .1, .62) + 26 * bump(t, .6, .9),) * 2, jaw=12 * bump(t, .1, .7)); S['brow'] = K(-12 * bump(t, .05, .9), .05 * bump(t, .05, .9)); pose(p, S); return p


f.clip('land', 1.4, fn=land, events=dict(land=.60), **ONE)
# ---- stage fright, and the end of it
BACK = S_(STAND, hip=(0, -.10, -.25), hr=(-6, 0, 0), cr=(-8, 0, 0), hd=(0, 3.45, .75), ha=(-16, 0, 0), nb=(0, .95, .3), ni=(0, .6, .8), lid=(30, 30), brow=(10, -.02), jaw=6); OUT = S_(STAND, hip=(0, -.06, .15), cr=(4, 0, 0), hd=(0, 3.05, 2.10), ha=(-8, 0, 0), nb=(0, .55, .85), ni=(0, .25, 1), jaw=38, lid=(16, 16), brow=(12, -.02), ear=(-24, -24))


def try_(p, t, u): k = key(t, (0, 0), (.62, 1), (.84, 1), (1.0, 0), (1.6, 0)); o = key(t, (0, 0), (.82, 0), (.92, 1, 'in'), (1.08, 1), (1.40, 0)); e = bump(t, 1.05, 1.6); S = add_(mix(mix(STAND, BACK, k), OUT, o * .8), hd=(.03 * tremble(t, .3, .4, .84), -.35 * e, 0), ha=(14 * e, 12 * e, 0), look=(8 * e, 14 * e), ear=(24 * e, 24 * e), brow=(-18 * e, .05 * e), lid=(8 * e, 8 * e)); pose(p, S); swell(p, 2.4 * k); return p


f.clip('try', 1.6, fn=try_, events=dict(puff=.90), **ONE)
def breathe(p, t, u): k = key(t, (0, 0), (2.0, 1, 'ease'), (4.0, 0, 'ease')); S = S_(STAND, hip=(0, -.10, .45), cr=(7, 0, 0), nb=(0, .12, 1), ni=(0, .28, .96), ha=(10 - 3 * k, 0, 3), hd=reach((0, 1.5 + .025 * k, 4.87 - .03 * k), NR, 10 - 3 * k, 0, 3), lid=(56 - 6 * k, 56 - 6 * k), low=14, brow=(-16 + 4 * k, .03 + .03 * k), ear=(20 - 12 * k, 20 - 12 * k), jaw=1.5 * (1 - k)); pose(p, wavetail(S, u, .5, y=.1)); swell(p, 2.6 * k); return p                                                                         # noqa: E302


f.clip('breathe', 4.0, fn=breathe, events=[(0., 'in'), (2., 'out')], **LP)                                                       # noqa: E305
def count(p, t, u): b = np.mod(t / .5, 1); d = np.exp(-((min(b, 1 - b)) / .16) ** 2); i = int(min(t / .5 + .5, 4)) % 4; S = add_(STAND, hd=(0, -.20 * d, .10 * d), ha=(12 * d, 0, (4, -4, 4, -4)[i] * d), ar=(0, .22 * (1 - d), .10 * (1 - d)), ara=(-22 * (1 - d), 0, 0), lid=(14, 14), brow=(6, .03 * d), jaw=3, look=(4, 0)); pose(p, wavetail(S, u, 1.2, 2)); return p                                                                         # noqa: E302


f.clip('count', 2.0, fn=count, events=[(0., 'beat'), (.5, 'beat'), (1., 'beat'), (1.5, 'beat')], **LP)                             # noqa: E305


def chord(p, t, u):
    k = key(t, (0, 0), (.55, 1), (.70, 1), (.80, 0, 'in'), (3.6, 0)); o = key(t, (0, 0), (.68, 0), (.80, 1, 'in'), (2.7, 1), (3.15, 0)); q = np.sin(t * 60) * o; e = bump(t, 2.75, 3.6); S = mix(mix(STAND, BACK, k), OUT, o); z = -(24 + 6 * np.sin(t * 9)); W_ = dict(w=turnv(OPEN['w'], z), wp=turnv(OPEN['wp'], z), wc=turnv(OPEN['wc'], z - 10 + 3 * q), wd=turnv(OPEN['wd'], z - 12 + 3 * q)); w = key(t, (0, 0), (.15, 0), (.60, 1), (2.8, 1), (3.5, 0))
    for n in W_: S[n] = lerp(np.asarray(S[n], float), W_[n], w)                                                                    # noqa: E701
    S = add_(S, hd=(.012 * q, .05 * o * np.sin(t * 4) + .2 * e, 0), ha=(-14 * o + 3 * np.sin(t * 3) * o, 7 * np.sin(t * 2.2) * o, 0), jaw=2 * q, hip=(0, .02 * q, -.10 * o), lid=(-24 * e, -24 * e), brow=(-20 * e, .08 * e), tail=(0, 0, 0, 0, .25 * o, 0, 0, .7 * o, 0, 0, 1.3 * o, 0)); pose(p, S); swell(p, 3 * k); return p


f.clip('chord', 3.6, fn=chord, events=dict(fire=.80), **ONE)
f.clip('proud', 2.0, fn=lambda p, t, u: (lambda k: (pose(p, wavetail(S_(STAND, cr=(-8, 0, 0), hd=(.06 * wave(u, 1), 3.62 + .05 * k, 1.15), ha=(-6, 6 * wave(u, 1), 5 * wave(u, 1, .2)), nb=(0, .9, .4), ni=(0, .6, .8), lid=(58, 58), low=26, brow=(-6, .08), ear=(-14 + 5 * wave(u, 2), -14 + 5 * wave(u, 2)), w=(-1.7, .75, -.5), jaw=5), u, 2.0, 2)), swell(p, 1.8 + k)))(br(u)), **LP)

P_ = lambda n, b, at: f.point(n, b, tuple(at), model=True)                                                                         # noqa: E731
for k, q in enumerate(SEAT): P_('seat' if k == 0 else 'seat%d' % (k + 1), 'chest' if k < 2 else 'hips', q)                        # noqa: E701
P_('rein1', 'head', RG + (-.02, .02, -.06)); P_('rein2', 'head', RG * (-1, 1, 1) + (.02, .02, -.06)); P_('mouth', 'head', h(0, -.14, 1.72)); P_('nose', 'head', H + NR); P_('eye1', 'eyeL', EA + (-.03, 0, .22)); P_('eye2', 'eyeR', EA * (-1, 1, 1) + (.03, 0, .22)); P_('back', 'hips', (0, 2.4, -4.5)); P_('chin', 'head', H + CH); P_('tail', 'tail5', TE + td * 1.1)

if __name__ == '__main__':
    if 'count' in sys.argv: f._geometry(); print(sum(len(q.F) for q in f.parts), sorted([(len(q.F), q.name) for q in f.parts], reverse=True)); sys.exit()      # noqa: E701,E702
    f.main()

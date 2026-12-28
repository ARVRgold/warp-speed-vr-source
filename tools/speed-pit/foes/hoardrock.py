"""HOARD ROCK: the oldest dragon there is, forty meters of moss on a bed of gold and amplifiers. Spectacles on a cable, slippers, a plug at the end of his tail. The missing scale on his chest glows red behind his medal = hit it (state "open").
Origin = middle of his bed, top of the gold; the gold falls away 5 m (room 10) or 1.2 m (room 11) from 11 to 20 m around it, so tail and head go below y 0. Every clip mixes states (LIE, SLEEP, FLY, SIT): dictionaries of places in the world."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))                                                    # noqa: E401,E702
from _f8d import _align, _ortho
from _f8d import *                                                                                                                # noqa: F401,F403

f = Foe('hoardrock', 'HOARD ROCK', 'He does not play. He just likes having it.', floor=FLOOR, size=40., radius=4.5, height=12., tex=2048, pen=.050, accent='#8ae03a', stats=dict(hp=8000, speed=4.), stride=0., aim='head', aimLimit=(24, 14), outline=5.5, pitch=6, ground=False)
B = f.bone; B('root', None, (0, 0, 0)); B('hips', 'root', (0, 4.3, -5.2)); B('belly', 'hips', (0, 4.4, -2.2)); B('chest', 'belly', (0, 4.9, 1.0))
NK = [V3(0, 5.9, 4.0), V3(0, 7.1, 5.8), V3(0, 8.4, 7.2), V3(0, 9.6, 8.5), V3(0, 10.5, 9.9)]; NB = ['neck%d' % k for k in range(1, 6)]; [B(n, 'chest' if k == 0 else NB[k - 1], tuple(q)) for k, (n, q) in enumerate(zip(NB, NK))]
H = V3(0, 10.9, 11.4); h = lambda *q: H + V3(*q); B('head', 'neck5', tuple(H)); B('jaw', 'head', tuple(h(0, -.25, .9))); B('tongue', 'jaw', tuple(h(0, -.72, 1.6)))   # noqa: E731
TL = [V3(0, 3.7, -8.0), V3(0, 2.9, -11.6), V3(0, 2.1, -15.2), V3(0, 1.4, -18.7), V3(0, .95, -22.0), V3(0, .8, -25.0)]; TB = ['tail%d' % k for k in range(1, 7)]; [B(n, 'hips' if k == 0 else TB[k - 1], tuple(q)) for k, (n, q) in enumerate(zip(TB, TL))]; TE = V3(0, .8, -28.0)
SH, EL, WR = V3(-2.8, 4.7, 2.3), V3(-3.9, 2.9, .9), V3(-3.55, 1.15, 2.9); HP, KN, AN = V3(-2.4, 3.6, -5.5), V3(-3.75, 2.7, -3.9), V3(-3.5, 1.05, -5.7)
WS, WE, WW = V3(-1.9, 7.2, .8), V3(-6.8, 9.4, -1.2), V3(-12.2, 8.8, 1.2); F1, F2, F3, WB = V3(-20.0, 6.7, -3.6), V3(-16.6, 5.4, -9.2), V3(-10.4, 5.0, -10.6), V3(-2.2, 5.3, -6.6)
for s, q in ((-1, 'L'), (1, 'R')):
    m = V3(-s, 1, 1)
    for n, par, at in (('arm', 'chest', SH), ('fore', 'arm', EL), ('hand', 'fore', WR), ('leg', 'hips', HP), ('shin', 'leg', KN), ('foot', 'shin', AN), ('wingA', 'chest', WS), ('wingB', 'wingA', WE), ('wingC', 'wingB', WW), ('wingD', 'wingB', WW)): B(n + q, par + q if par not in ('chest', 'hips') else par, tuple(at * m))
    B('brow' + q, 'head', tuple(h(s * .8, 2.0, 2.3)))
B('glasses', 'head', tuple(h(0, 1.15, 3.9))); B('medal', 'chest', (0, 6.3, 5.35)); manyhits()

# ---- the body: one piece from the back of the head to the tail
S = Sculpt(res=.185, zone='skin', bone='chest'); S.add(ell((0, 4.3, -5.0), (2.85, 2.75, 3.3)), .5, 'skin', 'hips').add(ell((0, 4.15, -1.9), (3.45, 3.35, 3.9)), .9, 'skin', 'belly').add(ell((0, 4.95, 1.9), (3.0, 3.05, 3.2)), .9, 'skin', 'chest')
R_ = [2.30, 1.95, 1.62, 1.40, 1.28, 1.20]; Q = NK + [H]
for k in range(5): S.add(cone(tuple(Q[k]), tuple(Q[k + 1]), R_[k], R_[k + 1]), .5, 'skin', NB[k])
R_ = [2.10, 1.62, 1.26, .98, .76, .60, .50]; Q = TL + [TE]; S.add(cone((0, 4.0, -6.4), tuple(TL[0]), 2.5, 2.1), .5, 'skin', 'hips')
for k in range(6): S.add(cone(tuple(Q[k]), tuple(Q[k + 1]), R_[k], R_[k + 1]), .4, 'skin', TB[k])
S.disp(lambda P: .10 * (noise(P, .45, 2, 4) - .5)); f.sculpt('body', S, tris=3950, weights=Soft(1.1), dens=1., maxedge=1.7, contact=.6)
# ---- head: long, tired, a nose he looks down
E = Sculpt(res=.085, zone='skin', bone='head'); E.add(ell(h(0, .50, 1.0), (1.42, 1.18, 1.75))).add(ell(h(0, .22, 3.3), (1.16, .74, 2.0)), .35).add(ell(h(0, .42, 4.75), (1.02, .66, .72)), .22).pair(ell(h(-1.02, .02, 1.6), (.60, .56, 1.0)), .25).pair(ell(h(-.84, 1.36, 1.72), (.74, .74, .82)), .22).pair(ell(h(-.84, 1.98, 1.86), (.70, .26, .66), (0, 0, 8)), .14).pair(ell(h(-.98, -.12, 3.3), (.26, .30, 1.7)), .20)
E.pair(ell(h(-.46, .62, 5.28), (.24, .17, .30), (0, 0, 24)), .06, 'nostril', 'head', op=1).cut(ell(h(0, -.60, 3.3), (.86, .48, 2.05)), .05, 'maw', 'head'); f.sculpt('head', E, tris=1950, weights='head', dens=1.75, contact=.7)
J = Sculpt(res=.085, zone='skin', bone='jaw'); J.add(ell(h(0, -.82, 2.9), (1.06, .44, 2.05))).add(ell(h(0, -.90, 4.35), (.80, .46, .66)), .2).pair(ell(h(-.98, -.60, 1.7), (.30, .46, .8)), .2).cut(ell(h(0, -.38, 3.1), (.78, .36, 1.75)), .05, 'maw', 'jaw'); f.sculpt('jaw', J, tris=800, weights='jaw', dens=1.6, contact=.6)
f.add('tongue', solid(pipe([h(0, -.70, 1.5), h(0, -.62, 2.5), h(0, -.58, 3.4), h(0, -.66, 4.1)], [.36, .46, .42, .16], 8, 8, flat=.36)), 'tongue', Chain(['jaw', 'tongue'], tuple(h(0, -.6, 4.2)), .8), line=.7, contact=.4)
up = [h(s * x, y, z) for s, pts in ((-1, ((1.02, -.30, 1.9), (1.08, -.36, 2.8), (1.00, -.34, 3.7), (.86, -.22, 4.5))), (1, ((.86, -.22, 4.5), (1.00, -.34, 3.7), (1.08, -.36, 2.8), (1.02, -.30, 1.9)))) for x, y, z in pts]
f.add('teethU', merge(teeth(up[:4], 6, [.30, .40, .42, .46], r=.15, seed=2, k=4, jitter=.2), teeth(up[4:], 6, [.46, .42, .40, .30], r=.15, seed=3, k=4, jitter=.2), teeth([h(-.62, -.10, 5.05), h(0, -.12, 5.28), h(.62, -.10, 5.05)], 5, .30, r=.15, seed=5, k=5, sharp=False)), 'teeth', 'head', line=.5, contact=.15)
lo = [h(-1.0, -.62, 2.2), h(-1.0, -.62, 3.2), h(-.82, -.64, 4.2), h(-.45, -.66, 4.80), h(.45, -.66, 4.80), h(.82, -.64, 4.2), h(1.0, -.62, 3.2), h(1.0, -.62, 2.2)]; f.add('teethD', teeth(lo, 13, .36, out=(0, 1, 0), r=.14, seed=9, k=5, skip=(4, 9), jitter=.3), 'teeth', 'jaw', line=.5, contact=.15); f.add('goldtooth', horn(h(.70, -.70, 4.52), h(.74, -.20, 4.60), .15, n=6, rows=4, power=.6), 'belly', 'jaw', line=.6, contact=.2)
EA = h(-.84, 1.50, 2.22); f.eye('eyeL', tuple(EA), .64, 'head', deg=(4, -20, 0), flat=.85, iris='#ffc81f', pupil=.50, irisr=.66, slit=.42, white='#fffbe0', lid='#4a9a3a', lidopen=22, lidtilt=-6, low='#4a9a3a', lowopen=30, glow=.95, dens=2.3, n=16); f.get('eyeL').contact = 0; f.get('eyeL').line = .5; fatlids(f, EA, 1.05)
# ---- brows of moss
def moss(base, tips, r, n=5): return merge(*[solid(horn(V3(*b), V3(*t), r * k, bend=(0, -.10, .04), n=n, rows=4, flat=.75)) for b, t, k in tips])      # noqa: E302,E704
f.add('browL', moss(None, [(h(-.42, 2.18, 2.40), h(-.30, 2.18, 3.10), .8), (h(-.70, 2.26, 2.35), h(-.78, 2.22, 3.20), 1.), (h(-1.02, 2.22, 2.15), h(-1.42, 1.98, 2.95), 1.), (h(-1.28, 2.10, 1.85), h(-2.05, 1.58, 2.45), .95), (h(-.86, 2.32, 2.05), h(-1.30, 2.62, 2.45), .8)], .26), 'moss', 'browL', line=.9, contact=.4); f.mirror('browL')      # noqa: E305
# ---- horns: the scroll of a fiddle, with its pegs
A0 = np.linspace(0, 1, 15); cx, cy, cz = -1.95, 3.55, -2.05; spiral = [(-.86 - .18 * k, 1.05 + 1.35 * k, .25 - 1.55 * k) for k in (0, .5, 1.)] + [(cx - .06 * a * 8, cy + (.98 - .80 * a) * np.sin(np.radians(-150 + 560 * a)) * 1., cz + (.98 - .80 * a) * np.cos(np.radians(-150 + 560 * a)) * -1.) for a in A0]
spiral = [(-.86, 1.05, .25), (-1.10, 1.75, -.55), (-1.38, 2.35, -1.25)] + [(-1.62 - .55 * a, 3.55 - (1.02 - .84 * a) * np.cos(np.radians(620 * a)), -2.0 - (1.02 - .84 * a) * np.sin(np.radians(620 * a))) for a in np.linspace(0, 1, 16)]
f.add('hornL', pipe([h(*q) for q in spiral], [.46, .40, .36] + list(np.linspace(.34, .17, 16)), 6, 25), 'horn', 'head', line=.9, contact=.4)
PG = [pipe([h(x + .55, y, z), h(x - .62, y + .10, z)], .085, 6, 2, cap='flat').zoned('dark') for x, y, z in ((-1.16, 1.80, -.62), (-1.36, 2.28, -1.18))]; PG += [globe(h(x - .80, y + .12, z), (.13, .24, .20), 7, 5).zoned('gold') for x, y, z in ((-1.16, 1.80, -.62), (-1.36, 2.28, -1.18))]; f.add('pegsL', merge(*PG), 'gold', 'head', line=.7, contact=.3); f.mirror('hornL', 'pegsL')
f.add('earL', solid(horn(h(-1.30, .75, .35), h(-3.05, .35, -.70), .50, bend=(-.1, .45, 0), n=7, rows=6, flat=.35)), 'skin2', 'head', line=.9, contact=.5); f.mirror('earL'); f.add('earmossL', moss(None, [(h(-1.50, .72, .40), h(-2.05, .20, .75), 1.), (h(-1.70, .78, .15), h(-2.35, .18, .45), .9), (h(-1.42, .60, .60), h(-1.75, .02, .95), .8)], .15), 'moss', 'head', line=.7, contact=.3); f.mirror('earmossL')
# ---- half-moon spectacles on a cable
GC = V3(-.74, 1.08, 3.96); arc = [(GC[0] + .64 * np.cos(np.radians(a)), GC[1] + .60 * np.sin(np.radians(a)), GC[2] + .10 * np.cos(np.radians(a))) for a in np.linspace(180, 360, 9)]; f.add('rimL', pipe([h(*q) for q in arc + [arc[0]]], .066, 6, 20, closed=False), 'gold', 'glasses', line=.7, contact=.15); f.mirror('rimL')
f.add('bridge', pipe([h(-.12, 1.08, 4.02), h(0, 1.24, 4.08), h(.12, 1.08, 4.02)], .06, 6, 5), 'gold', 'glasses', line=.6, contact=.15); f.add('glints', same([rounded((.055, .30, .02), .006, (0, 0, -28), h(s * .74 + x, .84, 4.0)) for s in (-1, 1) for x in (-.09, .11)]), 'glint', 'glasses', line=.12, contact=0)
f.add('cableL', pipe([h(-1.40, 1.08, 3.88), h(-1.75, .40, 3.2), h(-2.0, -.35, 1.9), h(-1.95, -.20, .5), h(-1.45, .55, -.7)], .070, 6, 18), 'cable', lambda V: (lambda k: dict(glasses=k, head=1 - k))(ss(H[2] + 2.6, H[2] + 3.8, V[:, 2])), line=.7, contact=.25); f.mirror('cableL')
# ---- belly of coins, back of plectrums
SP = np.array([TE] + TL[::-1] + [V3(0, 4.3, -5), V3(0, 4.2, -2), V3(0, 4.9, 1.6)] + NK[:] + [H, h(0, .4, 2)]); down = [(NK[1], 'neck2', (0, -.72, .70), .92), (NK[2], 'neck3', (0, -.72, .70), .82), (NK[3], 'neck4', (0, -.76, .66), .74), (NK[4], 'neck5', (0, -.86, .5), .66)]
coin = lambda R: turned([(0, -.10), (R, -.10), (R * 1.03, .02), (R * .95, .11), (R * .80, .10), (R * .76, .05), (0, .07)], 13, zones=['coin'] * 6)     # noqa: E731
for k, (c, b, d, R) in enumerate(down): p_, n_ = onskin(S, c, d); f.add('coin%d' % k, coin(R).at((0, 0, 0), R=look(n_ + V3(0, -.35, .10))).at(tuple(p_ + n_ * .02)), 'coin', b, line=.40, contact=.15, dens=1.1)      # noqa: E702
pick = lambda s: plate([(x * s, y * s) for x, y in ((-.16, -.30), (.16, -.30), (.40, .10), (.58, .56), (.46, .78), (0, .90), (-.46, .78), (-.58, .56), (-.40, .10))], .16 * s, .05 * s)     # noqa: E731
BK = [(NK[4], 'neck5', .70), (NK[3] - (0, 0, .2), 'neck4', .85), (NK[2], 'neck3', 1.0), (NK[1], 'neck2', 1.15), (NK[0], 'neck1', 1.3), (V3(0, 5, 1.6), 'chest', 1.45), (V3(0, 4.7, -.9), 'belly', 1.5), (V3(0, 4.6, -3.4), 'belly', 1.45), (V3(0, 4.4, -5.9), 'hips', 1.3), (TL[0], 'tail1', 1.15), (TL[1] + (0, 0, 1.1), 'tail1', 1.0), (TL[1] + (0, 0, -1.4), 'tail2', .9), (TL[2] + (0, 0, -.6), 'tail3', .8), (TL[3] + (0, 0, .2), 'tail3', .7), (TL[3] + (0, 0, -2.0), 'tail4', .62), (TL[4] + (0, 0, -.9), 'tail5', .54), (TL[5] + (0, 0, .2), 'tail5', .48)]
for k, (c, b, s) in enumerate(BK): j = min(range(len(SP)), key=lambda i: np.linalg.norm(SP[i] - c)); t_ = nrm(SP[min(j + 1, len(SP) - 1)] - SP[max(j - 1, 0)]); u_ = nrm(V3(0, 1, 0) - t_ * t_[1]); p_, n_ = onskin(S, c, u_); M_ = np.stack([np.cross(u_, -t_), u_, -t_], 1) @ rot((0, 90, 0)); f.add('pick%d' % k, pick(s * 1.12).at((0, 0, 0), R=M_ @ rot((0, 0, 14))).at(tuple(p_ - u_ * .06)), 'pick%d' % (k % 3), b, line=.9, contact=.5, dens=.9)      # noqa: E702
# ---- the plug: where another dragon has a spike
tz = TE[2]; f.add('plug', turned([(0, .9), (.62, .9), (.74, .7), (.74, -.35), (.56, -.45), (.56, -.62), (.80, -.70), (.80, -.95), (.40, -1.02), (.36, -1.9), (.40, -1.95), (.40, -2.12), (.36, -2.17), (.36, -2.9), (.24, -3.1), (.34, -3.3), (.26, -3.62), (0, -3.80)], 11, at=(0, TE[1], tz), deg=(90, 0, 0), zones=['cable'] * 5 + ['gold'] * 4 + ['dark'] * 3 + ['gold'] * 5), 'gold', 'tail6', line=.9, contact=.4, dens=.9)
# ---- the missing scale low on the chest, the medal of the collar in front of it
SC, n0_ = onskin(S, (0, 4.75, 1.7), (0, -.62, .78)); RS = rot((np.degrees(np.arcsin(-n0_[1])), 0, 0)); heart = [(x * 1.62, y * 1.62) for x, y in ((0, -.95), (.62, -.40), (.86, .22), (.62, .78), (0, .62), (-.62, .78), (-.86, .22), (-.62, -.40))]
f.add('scale', plate(heart, .34, .08).at((0, 0, 0), R=RS).at(tuple(SC - n0_ * .02)), 'rune', 'chest', line=.8, contact=.1, dens=1.4); f.add('scalerim', pipe([RS @ V3(x * 1.13, y * 1.13, 0) + SC + n0_ * (.10 - .05 * abs(x) - .03 * abs(y)) for x, y in heart], .20, 5, 22, closed=True), 'skin2', 'chest', line=.8, contact=.3)
CC = NK[0] + V3(0, .02, .12); AX = nrm(NK[1] - NK[0]); DN = np.cross(X_, AX); DN = DN if DN[1] < 0 else -DN; ch = [CC + X_ * np.sin(a) * 2.42 + DN * np.cos(a) * 2.42 for a in np.linspace(0, TAU, 19)[:-1]]; f.add('collar', pipe(ch, .19, 5, 24, closed=True), 'gold', 'neck1', line=.8, contact=.5, dens=.8)
MD = SC + n0_ * .62; HG = CC + DN * 2.46; f.sk.head[f.sk.i('medal')] = HG; f.add('medal', turned([(0, -.16), (1.50, -.16), (1.66, 0), (1.50, .17), (1.24, .17), (1.18, .08), (0, .12)], 20, deg=(90, 0, 0)).at((0, 0, 0), R=RS).at(tuple(MD)), 'medal', 'medal', line=1., contact=.1, dens=1.3); UP = RS @ Y_
f.add('hang', links([tuple(HG), tuple(MD + UP * 1.6)], .50, .09, 5, 6), 'gold', 'medal', line=.7, contact=.1)
# ---- wings of stained glass
f.C0, f.D0 = nrm(F1 - WW), nrm((F2 - WW) * .6 + (F3 - WW) * .4); wingparts(f, WS, WE, WW, F1, F2, F3, WB, .52, thick=.13, seg=(8, 6), arm='skin2')
# ---- arms, hands
A = Sculpt(res=.12, zone='skin', bone='armL'); A.add(ell(SH + (0, .1, 0), (1.25, 1.5, 1.4))).add(cone(SH + (-.3, -.4, -.1), EL, 1.0, .74), .4, 'skin', 'armL').add(cone(EL, WR, .76, .52), .3, 'skin', 'foreL').add(ell(WR + (0, -.38, .55), (.92, .48, .86)), .3, 'skin', 'handL')
FG = [(-.62, .16), (0, 0), (.62, -.10)]
for x, dz in FG: a, b_, c = WR + (x, -.45, 1.05), WR + (x * 1.15, -.18, 1.85 - abs(x) * .25), WR + (x * 1.25, -.72, 2.55 - abs(x) * .35); A.add(cone(a, b_, .32, .29), .12, 'skin', 'handL').add(cone(b_, c, .29, .22), .08, 'skin', 'handL')      # noqa: E702
A.add(cone(WR + (.55, -.45, .3), WR + (1.25, -.75, .85), .30, .22), .14, 'skin', 'handL'); f.sculpt('armL', A, tris=1010, weights=Soft(.45), dens=.95); f.mirror('armL')
f.add('clawsL', same([solid(horn(WR + (x * 1.25, -.66, 2.45 - abs(x) * .35), WR + (x * 1.3, -1.10, 3.25 - abs(x) * .35), .22, bend=(0, .14, .05), n=6, rows=4)) for x, _ in FG]), 'claw', 'handL', line=.7, contact=.3); f.mirror('clawsL')
# ---- hind legs in slippers: two brave little knights of plush
L = Sculpt(res=.13, zone='skin', bone='legL'); L.add(ell(HP + (-.35, -.1, .3), (1.45, 1.75, 1.85))).add(cone(HP + (-.6, -.3, .6), KN, 1.15, .90), .4, 'skin', 'legL').add(cone(KN, AN, .92, .62), .3, 'skin', 'shinL'); f.sculpt('legL', L, tris=560, weights=Soft(.45), dens=.85); f.mirror('legL')
Z = Sculpt(res=.10, zone='plush', bone='footL'); Z.add(ell(AN + (-.03, -.28, .75), (1.12, .76, 1.75))).add(torus(AN + (0, .38, -.05), .72, .26), .08, 'cuff', 'footL').add(ell(AN + (-.03, .10, 2.35), (1.05, .98, .92)), .12, 'plush2', 'footL').keep(plane((0, -1, 0), 0.0), .03); f.sculpt('slipL', Z, tris=640, weights='footL', dens=1.2); f.mirror('slipL')
SF = AN + (-.03, .10, 2.35); f.add('visorL', sheet(lambda u, v: np.stack([SF[0] + np.sin(np.radians(130 * (u - .5))) * 1.09, SF[1] + .02 + .34 * v, SF[2] + np.cos(np.radians(130 * (u - .5))) * (.97 - .10 * v)], 1), 8, 1, .07), 'dark', 'footL', line=.7, contact=.2); f.add('buttonsL', same([globe(SF + (s * .34, .20, .92), (.15, .15, .08), 8, 5) for s in (-1, 1)]), 'button', 'footL', line=.6, contact=.2)
f.add('plumeL', merge(*[solid(horn(SF + (0, .85, -.1 - .15 * k), SF + (.12 * (k - 1), 1.75 - .25 * k, -.55 - .45 * k), .26, bend=(0, .15, 0), n=6, rows=4, flat=.6)) for k in range(3)]), 'plume', 'footL', line=.8, contact=.4); f.add('shieldL', plate([(x * .62, y * .62) for x, y in ((-.7, .7), (0, .85), (.7, .7), (.68, -.1), (0, -.95), (-.68, -.1))], .14, .04).at((0, 0, 0), (0, -90, 0)).at(tuple(AN + (-1.18, -.12, 1.05))), 'cuff', 'footL', line=.8, contact=.4); f.mirror('visorL', 'buttonsL', 'plumeL', 'shieldL')
TU = []                                                                                                                           # moss on his back
for x, y, z, b in ((-1.5, 6, 2.2, 0), (1.7, 6, .6, 0), (-1.9, 6, -2.4, 1), (1.4, 6, -3.2, 1), (1.0, 6, 3.4, 0)): p_, n_ = onskin(S, (x * .5, 4.6, z), (x * .55, 1, 0)); TU.append((b, moss(None, [(p_ + V3(dx, -.12, dz), p_ + n_ * .55 + V3(dx * 2.6, .05, dz * 2.6), 1.) for dx, dz in ((0, .3), (.28, -.1), (-.28, -.12))], .30)))      # noqa: E702
f.add('tuftA', merge(*[m for b, m in TU if b == 0]), 'moss', 'chest', line=.8, contact=.5); f.add('tuftB', merge(*[m for b, m in TU if b == 1]), 'moss', 'belly', line=.8, contact=.5)

G = dict(grime=0, scuff=0); f.coat('skin', '#5cb83c', shade='#12606a', hi='#d8ff7a', rim='#3ad0b0', dots=.8, shine=.03, **G); f.coat('skin2', '#3f9a4a', shade='#143a78', hi='#b0f080', shine=.03, **G); f.coat('moss', '#c8e83a', shade='#4a9a2a', hi='#fbffb0', **G); f.coat('nostril', '#1a4a5a', shade='#0c2440', light=0, **G); f.coat('maw', '#c02468', shade='#6a0c4c', light=0, crease=.3, ao=.4, glow=.15, **G); f.coat('tongue', '#ff6a9a', shade='#b01a70', hi='#ffd0e0', shine=.3, **G)
f.coat('teeth', '#fff6d8', shade='#e8b080', glow=.35, ao=.2, crease=0, light=0, dots=.3, **G); f.coat('claw', '#fff0c8', shade='#c07a5a', shine=.2, **G); f.coat('gold', '#ffc62a', shade='#c0481c', hi='#fff8c0', shine=.45, glow=.06, **G); f.coat('medal', '#ffb81e', shade='#c0481c', hi='#ffe680', shine=.12, glow=.05, light=.3, **G); f.coat('coin', '#ffc62a', shade='#c86a1c', hi='#fff8c0', shine=.3, glow=.06, line=.3, crease=0, ao=.3, light=.4, **G); f.coat('glint', '#ffffff', shade='#c8e0ff', glow=.8, ao=0, light=0, dots=0, crease=0, **G); f.coat('belly', '#ffc63a', shade='#d8642a', hi='#fff2a8', rim='#ffb44a', dots=.55, solid=.35, ao=.6, light=.4, **G); f.coat('horn', '#c8642a', shade='#6a1a4a', hi='#ffd08a', shine=.25, **G); f.coat('dark', '#24104a', shade='#120628', light=0, **G); f.coat('cable', '#7a3ae0', shade='#2e0f8a', hi='#e0b8ff', shine=.15, **G)
f.coat('glass', '#ffb02a', shade='#d0406a', hi='#fff0b0', glow=.55, light=0, dots=.3, ao=.35, line=1.2, **G); f.coat('glass2', '#ffb02a', shade='#d0406a', glow=.55, light=0, dots=.3, ao=.35, **G); f.coat('plush', '#ff6aa8', shade='#a01a90', hi='#ffd8ec', **G); f.coat('plush2', '#b8c8ff', shade='#4a3ac0', hi='#ffffff', **G); f.coat('cuff', '#fff0d8', shade='#d890b0', **G); f.coat('button', '#ffd23a', shade='#d0602a', glow=.4, ao=.2, **G); f.coat('plume', '#ffb02a', shade='#d0402a', hi='#fff0b0', **G)
[f.coat('pick%d' % k, c, shade=s, hi=h_, shine=.18, **G) for k, (c, s, h_) in enumerate((('#ff9a2a', '#b02a4a', '#fff0a8'), ('#ffd23a', '#c85a1a', '#ffffd0'), ('#e85a2a', '#8a1a5a', '#ffd0a0')))]; hotrune(f, 'rune')
RG = np.random.default_rng(8); SEED = np.stack([RG.uniform(-21, 1, 70), RG.uniform(-12, 3, 70)], 1); PANE = ['#ffb02a', '#ff6a3a', '#ff4a8a', '#3ad0c0', '#8ae03a', '#ffd84a', '#3a8ae8']; PC = RG.integers(0, 7, 70)
NB_ = SEED[cKDTree(SEED).query(SEED, k=6)[1]]; SEED = SEED * .5 + NB_.mean(1) * .5                                               # evener panes


@f.under
def pattern(t):
    P = t.P; s, r, a = t.along(SP, 200); body = t.at('body') * t.at('skin'); gz = 1.78 - .20 * ss(6, 20, s) * ss(34, 28, s); und = body * (np.abs(a) > gz); row = np.floor(s / .82); u = np.mod(s / .82, 1) - .5; w = a * np.maximum(r, .4) / .95 + .5 * np.mod(row, 2); v = np.mod(w, 1) - .5
    t.fill(body * t.edge(.42 - t.noise(.30, 3, 3)) * .55, '#3a9a5a'); arc_ = np.hypot(v * .95, (u + .30) * .82) - .60; t.fill(body * (1 - und) * t.line(arc_, .030) * (u > -.1) * .8, '#1f7a4a'); t.fill(body * t.edge(t.noise(.55, 3, 11) - .34) * ss(1.25, .7, np.abs(a)), '#b8e04a'); t.fill(body * t.edge(t.noise(.55, 3, 11) - .29) * ss(1.1, .5, np.abs(a)), '#e0f86a')
    jw = t.at('jaw') * t.at('skin') * (t.N[:, 1] < -.30); bz = (und + jw) > .5; t.zone[bz] = f._z('belly'); t.fill(bz * 1., '#ffc63a')
    g = t.at('glass', 'glass2'); X = np.stack([-np.abs(P[:, 0]), P[:, 2]], 1); d, k = cKDTree(SEED).query(X, k=2)
    for c in range(7): t.fill(g * (PC[k[:, 0]] == c), PANE[c])
    t.fill(g * t.edge((d[:, 1] - d[:, 0]) - .13), '#2a1060'); t.fill(g * (d[:, 1] - d[:, 0] > .13) * t.edge(np.abs(np.mod((X[:, 0] + X[:, 1]) / 2.4, 1) - .5) * 2.4 - .16) * .4, '#fff8d0')
    hd = t.at('head', 'jaw') * t.at('skin'); l = P - H; t.fill(hd * ss(3.6, 4.6, l[:, 2]) * .55, '#a8d858'); t.fill(hd * t.edge(t.noise(1.0, 3, 21) - .34) * (l[:, 1] > .5) * (l[:, 2] < 3.0), '#b8e04a'); t.fill(hd * (np.sin(l[:, 0] * 9.1) * np.sin(l[:, 2] * 7.3 + 1) > .93) * (l[:, 1] > .1) * .8, '#3a8a4a')
    t.fill(t.at('armL', 'legL') * t.at('skin') * t.edge(.42 - t.noise(.35, 3, 6)) * .5, '#3a9a5a'); t.fill(t.at('hornL') * t.bands(t.along([h(*q) for q in spiral], 160)[0], .52, .16), '#8a3a2a'); t.fill(t.at('cableL') * t.bands(l[:, 2] + l[:, 1], .5, .3), '#ffd23a'); c = t.at('slipL') * t.at('plush'); t.fill(c * t.bands(P[:, 2], .62, .4), '#ff9ac8')
    n = SF; t.fill(t.at('slipL') * t.at('plush2') * t.line(P[:, 0] - n[0], .09) * (P[:, 1] > n[1] + .3), '#ffd23a')


@f.over
def ink(t):
    P = t.P; s, r, a = t.along(SP, 200); body = t.at('body'); gz = 1.78 - .20 * ss(6, 20, s) * ss(34, 28, s); und = body * (np.abs(a) > gz); q = np.mod(s / 1.35, 1); t.fill(und * t.edge(np.abs(q - .5) * 1.35 - .05), '#a8481a'); t.fill(und * t.edge(np.abs(q - .62) * 1.35 - .10) * .6, '#fff0a0'); t.fill(body * t.line((np.abs(a) - gz) * r, .06), '#3a2a10')
    for sg in (-1, 1):                                                                                                            # bags under the eyes, a line of the mouth, wrinkles of the nose
        for k in range(3): t.stroke([h(sg * (.40 + .05 * k), .84 - .13 * k, 2.95 + .06 * k), h(sg * (.86 + .05 * k), .68 - .16 * k, 2.90 + .02 * k), h(sg * (1.30 + .02 * k), .86 - .14 * k, 2.45)], .035, '#12505a', on='head')
        t.stroke([h(sg * .25, .98, 3.0), h(sg * .10, .92, 3.25), h(sg * .26, .86, 3.5)], .03, '#12505a', on='head')
    m = (P - MD) @ RS; rr = np.hypot(m[:, 0], m[:, 1]); M_ = t.at('medal') * (m[:, 2] > 0); t.fill(M_ * t.line(rr - .98, .045), '#a04018')
    def face(cv): cv.brush([(-14, 9), (-8, 2), (-2, 9)], 3.2, '#8a2a18'); cv.brush([(2, 9), (8, 2), (14, 9)], 3.2, '#8a2a18'); cv.brush([(-11, -7), (0, -13), (11, -7)], 3.0, '#8a2a18')      # noqa: E306,E702    himself, asleep
    t.decal(tuple(MD + n0_ * .12), tuple(n0_), 4.6, face, on='medal', depth=.6)


# ------------------------------------------------------------------------------------------------ states
def ground(x, z, h=5.): r = np.hypot(x, z); return -h * ss(11, 20, r)
K = lambda *q: np.array(q, float)                                                                                                 # noqa: E305,E731
def tailon(pts, up=.75, h=5.): return np.array([V3(x, ground(x, z, h) + up + y, z) for x, y, z in pts]).ravel()                  # noqa: E302
FOLD = dict(w=K(-2.7, 1.0, 1.0), wp=K(-.5, 1.0, -1.0), wc=K(-.30, -.30, -.92), wd=K(-.10, -.52, -.86)); OPEN = dict(w=WW - WS + V3(0, .4, 0), wp=K(0, 1, -.6), wc=F1 - WW, wd=(F2 - WW) * .6 + (F3 - WW) * .4)
LIE = dict(root=K(0, 0, 0), yaw=K(0), hip=K(0, -.75, 0), hr=K(0, 0, 0), cr=K(-4, 0, 0), fl=K(-4.7, .98, -4.0), fr=K(4.7, .98, -4.0), fla=K(0, -22, 0), fra=K(0, 22, 0), al=K(-3.9, 1.15, 5.8), ar=K(3.7, 1.15, 5.4), ala=K(0, 8, 0), ara=K(0, -8, 0), hd=K(0, 3.6, 12.4), ha=K(26, 0, 0), nb=K(0, .66, .75), ni=K(0, .70, .71),
           tail=tailon([(-3.0, 1.5, -11.6), (-8.6, .5, -12.0), (-13.4, 0, -8.0), (-15.0, 0, -1.6)]), jaw=K(4), lid=K(14, 14), low=K(0), brow=K(0, 0), med=K(0, 0), glas=K(0, 0, 0), look=K(0, 0), **FOLD)
def S_(base, **kw): d = dict(base); d.update({k: np.asarray(v, float) for k, v in kw.items()}); return d                          # noqa: E302
SLEEP = S_(LIE, hip=(0, -.85, 0), cr=(4, 0, 0), hd=(0, 1.75, 12.2), ha=(6, 0, 7), nb=(0, .30, .95), ni=(0, .25, .95), jaw=0, lid=(70, 70), low=8, brow=(-4, -.08))                                          # noqa: E305
FLY = S_(LIE, hip=(0, 0, 0), cr=(-3, 0, 0), fl=(-2.9, 1.2, -9.6), fr=(2.9, 1.2, -9.6), fla=(48, -6, 0), fra=(48, 6, 0), al=(-2.5, 2.1, 4.9), ar=(2.5, 2.1, 4.9), ala=(34, 10, 0), ara=(34, -10, 0), hd=(0, 6.0, 13.2), ha=(6, 0, 0), nb=(0, .5, .87), ni=(0, .35, .94), tail=np.array([(0, 2.9, -12), (0, 2.3, -17.5), (0, 2.2, -23), (0, 2.6, -28.4)]).ravel(), lid=(4, 4), **OPEN)
SIT = S_(LIE, hip=(0, -1.6, -1.2), hr=(-34, 0, 0), cr=(-16, 0, 0), fl=(-4.3, 1.02, .6), fr=(4.3, 1.02, .6), fla=(-26, -16, 0), fra=(-26, 16, 0), al=(-2.6, 4.3, 3.6), ar=(2.6, 4.3, 3.6), ala=(-20, 18, 0), ara=(-20, -18, 0), hd=(0, 9.3, 5.4), ha=(12, 0, 0), nb=(0, .75, .66), ni=(0, .8, .6), tail=tailon([(-2.0, .5, -11.8), (-7.6, .1, -13.0), (-12.8, 0, -10.0), (-15.2, 0, -4.4)], h=1.2), lid=(10, 10), **dict(FOLD, wc=K(-.42, -.62, -.66), wd=K(-.20, -.80, -.56)))


def _spin(n, a): c, s = np.cos(a), np.sin(a); K_ = np.array([[0, -n[2], n[1]], [n[2], 0, -n[0]], [-n[1], n[0], 0]]); return np.eye(3) + s * K_ + (1 - c) * K_ @ K_


def back(S, z):
    S = dict(S); T = np.array(S['tail'], float).reshape(-1, 3); T[:, 2] += z; S['tail'] = T.ravel()
    for k in ('hip', 'fl', 'fr', 'al', 'ar', 'hd'): S[k] = np.asarray(S[k], float) + V3(0, 0, z)                                   # noqa: E701
    return S


SIT = back(SIT, -4.5)


def pose(p, S):
    p.move('root', *S['root']); Y = float(S['yaw'][0] if np.ndim(S['yaw']) else S['yaw']); R = rot((0, Y, 0)); p.rot('root', 0, Y, 0); o = np.asarray(S['root'], float) * 0; W = lambda q: R @ np.asarray(q, float) + o                                                     # noqa: E731
    p.move('hips', *S['hip']); p.rot('hips', *S['hr']); p.rot('belly', *(np.asarray(S['cr']) * .45)); p.rot('chest', *(np.asarray(S['cr']) * .55)); A = _ortho(p.world()[0][p.sk.i('hips')]); C = _ortho(p.world()[0][p.sk.i('chest')])
    for q, s in (('L', -1), ('R', 1)): l = q.lower(); p.ik('leg' + q, 'shin' + q, 'foot' + q, W(S['f' + l]), A @ V3(s * .9, .8, .9), flat=False); p.face('foot' + q, R @ rot(S['f' + l + 'a'])); p.ik('arm' + q, 'fore' + q, 'hand' + q, W(S['a' + l]), C @ V3(s * 1., .35, -.9), flat=False); p.face('hand' + q, R @ rot(S['a' + l + 'a']))      # noqa: E702
    neckto(p, NB, S['hd'], rot(S['ha']), S['nb'], S['ni'], .42); T = np.asarray(S['tail']).reshape(-1, 3); b = p.where('tail1'); d = A @ V3(0, -.10, -1); chain(p, TB, TE + V3(0, 0, -3.8), [b, b + d * 1.8] + list(T), A @ X_)
    p.C0, p.D0 = f.C0, f.D0; wingpose(p, S['w'], S['wp'], S['wc'], S['wd']); p.rot('jaw', float(np.ravel(S['jaw'])[0])); p.rot('tongue', -.25 * float(np.ravel(S['jaw'])[0])); a, y = S['brow']; p.rot('browL', 0, 0, -a); p.rot('browR', 0, 0, a); p.move('browL', y=y); p.move('browR', y=y); lo_ = float(np.ravel(S['low'])[0])
    for n, k in (('L', 0), ('R', 1)): p.rot('lid' + n, float(S['lid'][k])); p.rot('low' + n, -lo_); p.rot('eye' + n, S['look'][0], S['look'][1])                                                                                                                                # noqa: E702
    a, y = np.radians(S['med']); p.turn('medal', _spin(n0_, y) @ rot((-np.degrees(a), 0, 0))); p.rot('glasses', *S['glas']); return p


def br(u, a=.05, b=.45, c=.9): return bump(u, a, c) if False else np.sin(np.pi * np.clip((u - a) / (b - a), 0, 1) * .5) ** 2 * (1 - ss(b, c, u))      # in, out
def swell(p, k): p.size('chest', 1 + .035 * k, 1 + .045 * k, 1 + .03 * k); p.size('belly', 1 + .03 * k, 1 + .05 * k, 1); return p                    # noqa: E302
def flap(S, u, amp=1., n=1, base=8.):                                                                                              # noqa: E302
    """Wings on the beat: down fast and wide, up folded a little. The body answers."""
    a = np.cos(TAU * u * n); b = np.cos(TAU * (u * n - .10)); c = np.cos(TAU * (u * n - .19)); up_ = max(0, -np.sin(TAU * (u * n - .02))); z = -(base + 34 * amp * a); S = dict(S); S['w'] = turnv(np.asarray(OPEN['w']) * (1 - .10 * up_ * amp), z); S['wp'] = turnv(OPEN['wp'], z); S['wc'] = turnv(OPEN['wc'] + V3(1.2, 0, -2.6) * up_ * amp, -(base + 40 * amp * b)); S['wd'] = turnv(OPEN['wd'] + V3(.8, 0, -1.2) * up_ * amp, -(base + 44 * amp * c)); S['hip'] = S['hip'] + V3(0, -.55 * amp * np.sin(TAU * (u * n - .02)), 0); S['cr'] = S['cr'] + V3(3 * amp * a, 0, 0); return S


def wavetail(S, u, a=1., n=1, y=.6): T = np.array(S['tail'], float).reshape(-1, 3); k = np.arange(1, 5); T[:, 0] += a * k * .55 * np.sin(TAU * (u * n - .13 * k)); T[:, 1] += a * y * k * .35 * np.cos(TAU * (u * n - .13 * k)); return dict(S, tail=T.ravel())      # noqa: E702
def add_(S, **kw): return dict(S, **{k: np.asarray(S[k], float) + np.asarray(v, float) for k, v in kw.items()})                     # noqa: E302


SWG = [(['glasses'], 2.4, .22, .35), (['medal'], 1.2, .18, .8)]
def lying(p, u, S=LIE, look=1.):                                                                                                  # noqa: E302
    k = br(u); w = wave(u, 1); S = add_(S, hd=(.9 * w * look, .35 * k, 0), ha=(-2 * k, 7 * w * look, 3 * wave(u, 1, .2) * look), look=(0, 14 * wave(u, 1, .12) * look)); pose(p, S); swell(p, k); return p


f.clip('idle', 5.0, loop=True, fn=lambda p, t, u: (lying(p, u, S_(LIE, lid=(14 + 60 * bump(u, .60, .66), 14 + 60 * bump(u, .60, .66))))), follow=SWG, floor=None)
f.clip('lie', 5.0, loop=True, fn=lambda p, t, u: (lying(p, u, S_(LIE, lid=(26 + 50 * bump(u, .40, .47), 26 + 50 * bump(u, .40, .47)), hd=(-1.2, 3.0, 12.4)))), follow=SWG, floor=None)


def sleep(p, t, u): i = key(t, (0, .04), (.2, .05), (2.3, 1, 'ease'), (2.6, 1), (4.3, .02), (5, .04)); o = bump(t, 2.6, 4.2); q = np.sin(t * 60) * o; pose(p, add_(SLEEP, hd=(0, .45 * i + .02 * q, -.1 * i), ha=(-5 * i, 0, .5 * q), jaw=9 * o + 1.5 * q, brow=(0, .05 * i))); swell(p, 1.5 * i); return p


f.clip('sleep', 5.0, loop=True, fn=sleep, events=[(.20, 'in'), (2.60, 'out')], follow=SWG[:1], floor=None)


def wake(p, t, u):                                                                                                                # one eye, the other eye, up, and a yawn that shakes the hall
    e1 = key(t, (0, 0), (.25, .5), (.40, .35), (.55, 1)); k = key(t, (0, 0), (.45, 0), (1.10, 1, 'back'), (2.6, 1)); y = bump(t, 1.0, 2.15); S = mix(SLEEP, LIE, k); S = add_(S, hd=(0, 3.6 * y, -1.6 * y), ha=(-30 * y, 0, 0), jaw=34 * y, brow=(-8 * y, .22 * y)); q = 70 - 54 * k; S['lid'] = K(70 - 56 * e1 + 40 * y, q + 40 * y); S['look'] = K(4 * (1 - k), 16 * e1 * (1 - k)); pose(p, S); swell(p, 1.8 * bump(t, .5, 1.6)); return p


f.clip('wake', 2.6, fn=wake, events=dict(shock=1.60), follow=SWG, floor=None); f.clip('spawn', 2.6, fn=wake, events=dict(shock=1.60), follow=SWG, floor=None)
f.clip('hurt', .35, fn=lambda p, t, u: (lambda k: pose(p, add_(LIE, hd=(.8 * k, 1.1 * k, -1.2 * k), ha=(-14 * k, 9 * k, 9 * k), jaw=20 * k, lid=(44 * k, 44 * k), brow=(-10 * k, .1 * k), cr=(-5 * k, 0, 0), glas=(8 * k, 0, 12 * k))))(hit(u)), follow=SWG, floor=None)
f.clip('stun', 2.0, loop=True, fn=lambda p, t, u: (pose(p, S_(LIE, hd=(0 + .25 * wave(u, 1), .5, 13.6), ha=(14, 4 * wave(u, 1), 9 + 3 * wave(u, 1, .3)), nb=(0, .15, 1), ni=(0, -.05, 1), jaw=16 + 3 * wave(u, 2), lid=(-6, 22), brow=(-10, .10), glas=(6, 0, 16), cr=(6, 0, 3))), spin_eyes(p, u, 20, 2)), follow=SWG[1:], floor=None)


def taunt(p, t, u): k = key(t, (0, 0), (.30, 1, 'back'), (1.2, 1), (1.6, 0)); w = np.sin(t * 13) * bump(t, .2, 1.35); pose(p, add_(LIE, hd=(-.9 * k, 2.2 * k, -.8 * k), ha=(16 * k, -14 * k + 6 * w, 8 * k), lid=(16 * k, -10 * k), brow=(0, .12 * k), jaw=8 * k + 5 * w, ar=(-1.2 * k, 2.6 * k + .25 * w, 2.6 * k), ara=(-40 * k, 0, 0), glas=(-10 * k, 0, 0))); return p      # over the spectacles; one claw goes no, no


f.clip('taunt', 1.6, fn=taunt, follow=SWG, floor=None)
BACK = S_(LIE, hd=(2.6, 8.6, 7.6), ha=(-14, 30, 0), cr=(-13, 6, 0), nb=(0, .85, .5), ni=(0, .8, .5), jaw=2, brow=(15, -.04), lid=(-4, -4), w=(-4.6, 3.6, .2), wp=(-.4, 1, -.6), wc=(-.62, .35, -.70), wd=(-.35, -.15, -.9))
f.clip('tell_fire', .9, fn=lambda p, t, u: (lambda k, q: (pose(p, add_(mix(LIE, BACK, k), hd=(.10 * q, .08 * q, 0))), swell(p, 2.6 * k)))(key(t, (0, 0), (.42, 1, 'back'), (.9, 1)), tremble(t, .45, .55, .9)), follow=SWG, floor=None)


def do_fire(p, t, u):
    a = key(t, (0, 1), (.20, 1), (2.40, -1, 'ease'), (2.8, -.6)); g = key(t, (0, 0), (.20, 1, 'in'), (2.40, 1), (2.8, 0)); b = 1 - ramp(t, 2.35, 2.8); q = np.sin(t * 70) * g; S = dict(LIE, hd=K(6.6 * a, 5.0 + .05 * q, 12.8 - 1.8 * a * a), ha=K(17 + .8 * q, 36 * a, -5 * a), jaw=K(38 + 2 * q), brow=K(18, -.05), lid=K(12, 12), cr=K(-2, 13 * a, 0), nb=K(.10 * a, .6, .8)); S = mix(S, LIE, 1 - b); pose(p, mix(BACK, S, key(t, (0, 0), (.20, 1, 'in'), (2.8, 1)))); swell(p, 2.6 * (1 - ramp(t, .2, 2.3))); return p


f.clip('do_fire', 2.8, fn=do_fire, events=[(.20, 'fire'), (2.40, 'stop')], follow=SWG, floor=None)
COIL = S_(LIE, hd=(0, 5.2, 7.4), ha=(-8, 0, 0), cr=(-8, 0, 0), hip=(0, -.75, -1.2), nb=(0, .95, .2), ni=(0, .5, .85), jaw=30, brow=(18, -.04), lid=(-8, -8), al=(-4.6, 1.15, 5.8), ar=(4.6, 1.15, 5.8)); SNAP = S_(LIE, root=(0, -.6, 4.0), hd=(0, .9, 18.0), ha=(19, 0, 0), cr=(12, 0, 0), nb=(0, .1, 1), ni=(0, -.05, 1), jaw=0, brow=(18, -.05), lid=(20, 20))
f.clip('tell_bite', .8, fn=lambda p, t, u: (lambda k, q: pose(p, add_(mix(LIE, COIL, k), hd=(.10 * q, 0, .06 * q), jaw=3 * q)))(key(t, (0, 0), (.38, 1, 'back'), (.8, 1)), tremble(t, .4, .5, .8)), follow=SWG, floor=None)


def do_bite(p, t, u): k = key(t, (0, 0), (.20, 1, 'in'), (.5, 1), (1.4, 0)); a = key(t, (0, 1), (.20, 0, 'in'), (1.4, 0)); S = mix(mix(LIE, COIL, a), SNAP, k); S['jaw'] = K(key(t, (0, 30), (.14, 44), (.22, -2, 'in'), (.30, 5), (.38, 0), (1.4, 4))); S = add_(S, ha=(0, 0, 9 * np.sin(t * 34) * bump(t, .24, .7))); pose(p, S); return p


f.clip('do_bite', 1.4, fn=do_bite, events=dict(strike=.22), follow=SWG, floor=None)
# his whole body turns to his right, so that the tail comes round from his left: radius about 25 m at the foot of the gold
TU_ = dict(yaw=K(58), hd=K(5.4, 7.0, 9.0), ha=K(16, -12, -6), nb=K(-.35, .8, .5), ni=K(.35, .55, .75), brow=K(14, 0), lid=K(4, 4), cr=K(-4, -10, 0)); WIND = S_(LIE, **TU_, tail=np.array([(-10.5, 5.5, -7.6), (-15.6, 7.6, -7.0), (-20.2, 9.4, -4.6), (-23.5, 12.0, -.8)]).ravel())
def sweep(a, yaw, y=0.):                                                                                                          # an arc from his rump to the tip at angle a (0 = toward the players), lying on the slope
    o = []
    for k in (.22, .50, .78, 1.): A_, r = np.radians(lerp(yaw - 180, a, k ** .85)), 8.5 + 16 * k; g = max(ground(r, 0), -4.); o.append(V3(np.sin(A_) * r, g + 1.35 - .55 * k + y * k, np.cos(A_) * r))      # noqa: E702
    return np.array(o).ravel()


f.clip('tell_tail', .9, fn=lambda p, t, u: (lambda k, q: pose(p, add_(mix(LIE, WIND, k), tail=np.array([0, 0, 0, 0, .2, 0, 0, .5, 0, 0, 1., 0]) * q * .6)))(key(t, (0, 0), (.5, 1, 'back'), (.9, 1)), tremble(t, .5, .6, .9)), follow=SWG, floor=None)                                                          # noqa: E305


def do_tail(p, t, u):
    k = 1 - ramp(t, .85, 1.4); S = mix(LIE, WIND, k); a = key(t, (0, -100), (.10, -94, 'lin'), (.15, -80, 'lin'), (.24, -40, 'lin'), (.35, 0, 'lin'), (.46, 40, 'lin'), (.56, 76, 'lin'), (.80, 90, 'out'), (1.4, 90)); y = key(t, (0, 14), (.12, 1, 'in'), (.2, 0), (.6, 0), (.85, 7), (1.4, 9)); Y = key(t, (0, 58), (.12, 64), (.50, 124, 'lin'), (.66, 132, 'out'), (.78, 130), (1.4, 0)); T = lerp(np.asarray(WIND['tail']), sweep(a, max(Y, 80), y), ramp(t, 0, .12)); S['yaw'] = K(Y); m = ramp(t, .85, 1.4); home = np.asarray(LIE['tail']) + np.array([0, 2, 0, 0, 5, 0, 0, 7, 0, 0, 7, 0]) * np.sin(np.pi * m); S['tail'] = lerp(T, home, m); S = add_(S, jaw=14 * bump(t, .1, .8)); pose(p, S); return p


f.clip('do_tail', 1.4, fn=do_tail, events=dict(strike=.35), follow=SWG, floor=None)


def slide(p, t, u):                                                                                                               # the gold goes from under him
    s = key(t, (0, 0), (.30, .06), (.90, 1, 'in'), (1.1, .86, 'out'), (1.8, 0)); w = np.sin(t * 24) * bump(t, .12, .95); S = add_(LIE, root=(0, -.9 * s, 1.6 * s), hr=(8 * s, 0, 9 * w), cr=(-12 * s * (t < .9) + 4 * s, 0, 0), al=(-1.2 * s, .4 + 2.4 * abs(w), 1.2 * s), ar=(1.2 * s, .4 + 2.4 * abs(w - .3) * bump(t, .1, .95), 1.2 * s), hd=(0, 2.2 * bump(t, .2, .95) - 1.2 * bump(t, .85, 1.5), 1.2 * s), ha=(-16 * bump(t, .2, .95) + 14 * bump(t, .85, 1.5), 0, 8 * w), jaw=26 * bump(t, .2, 1.2), lid=(-22 * bump(t, .1, 1.3),) * 2, brow=(-14 * bump(t, .1, 1.4), .25 * bump(t, .1, 1.4)), glas=(0, 0, 10 * w)); pose(p, mix(S, dict(S, **{k_: OPEN[k_] for k_ in ('w', 'wp', 'wc', 'wd')}), .45 * bump(t, .15, 1.3))); return p


f.clip('slide', 1.8, fn=slide, events=dict(shock=.90), follow=SWG, floor=None)


def count(p, t, u): b = np.mod(u * 3, 1); i = int(min(u * 3, 2.999)); d = bump(b, .10, .62); x = (1.6, 3.4, 5.2)[i]; pose(p, S_(LIE, hd=(1.2, 3.4 - .5 * d, 11.6), ha=(26 + 6 * d, 6 + 5 * (i - 1), 4), look=(8, 6 * (i - 1)), ar=(x, 1.25 + 1.7 * np.sin(np.pi * np.clip(b / .34, 0, 1)) * (b < .34) + 0 * d, 7.2), ara=(8, -6, 0), jaw=4 + 12 * d, brow=(4, .06 * d), lid=(20, 20))); return p


f.clip('count', 3.0, loop=True, fn=count, events=[(.34, 'tap'), (1.34, 'tap'), (2.34, 'tap')], follow=SWG, floor=None)
# ---- in the air: the game carries the body, its middle stays where it is
def air(p, u, amp=1., n=1, S=FLY, base=8.): pose(p, wavetail(flap(S, u, amp, n, base), u, 1., 1)); return p                       # noqa: E302
f.clip('fly', 2.4, loop=True, fn=lambda p, t, u: air(p, u), events=dict(flap=.62), follow=SWG, floor=None); f.clip('move', 2.4, loop=True, fn=lambda p, t, u: air(p, u), events=dict(flap=.62), follow=SWG, floor=None)                                            # noqa: E305
f.clip('glide', 4.0, loop=True, fn=lambda p, t, u: air(p, u, .10, 1, add_(FLY, hr=(0, 0, 3 * wave(u, 1)), ha=(0, 8 * wave(u, 1, .1), 0)), 14.), follow=SWG, floor=None)


def takeoff(p, t, u):
    c = key(t, (0, 0), (.55, 1), (.95, 1), (1.12, 0, 'in'), (2.6, 0)); k = key(t, (0, 0), (.95, 0), (1.45, 1), (2.6, 1)); w = key(t, (0, 0), (.25, 0), (.85, 1), (2.6, 1)); S = mix(LIE, FLY, k); W_ = flap(FLY, (t - 1.10) / 1.5 * 1.25 + 0. if t > 1.10 else 0., key(t, (0, 0), (.4, 0), (.95, 1.35), (1.8, 1.15), (2.6, 1)), 1, 8.)
    for n in ('w', 'wp', 'wc', 'wd'): S[n] = lerp(np.asarray(LIE[n]), np.asarray(W_[n]), w)                                       # noqa: E701
    e = ramp(t, 1.9, 2.6); Fz = flap(FLY, 0, 1.); [S.__setitem__(n, lerp(np.asarray(S[n]), np.asarray(Fz[n]), e)) for n in ('w', 'wp', 'wc', 'wd', 'hip', 'cr')]; S = add_(S, hip=(0, -.35 * c, -.5 * c), cr=(8 * c - 22 * bump(t, 1.05, 2.1), 0, 0), hd=(0, -1.0 * c + 2.2 * bump(t, 1.05, 2.2), -1. * c), jaw=20 * bump(t, .9, 1.9), brow=(12 * bump(t, .2, 1.8), 0)); S = wavetail(S, t / 2.6, 1. * k, 1); pose(p, S); return p


f.clip('takeoff', 2.6, fn=takeoff, events=dict(step=1.10), follow=SWG, floor=None)
AB = S_(FLY, hd=(0, 10.4, 8.6), ha=(-10, 0, 0), cr=(-16, 0, 0), nb=(0, .9, .4), ni=(0, .8, .5), brow=(16, -.04), jaw=3)
f.clip('tell_breath', .8, fn=lambda p, t, u: (lambda k, q: (air(p, 0, 1, 1, add_(mix(FLY, AB, k), hd=(.1 * q, 0, 0))), swell(p, 2.6 * k)))(key(t, (0, 0), (.4, 1, 'back'), (.8, 1)), tremble(t, .4, .5, .8)), follow=SWG, floor=None)
f.clip('do_breath', 2.2, fn=lambda p, t, u: (lambda k, g, q: (air(p, t / 2.2, 1. - .45 * g, 1, mix(mix(FLY, AB, 1 - ramp(t, .04, .20)), S_(FLY, hd=(1.8 * np.sin(t * 2.4), 4.6 + .05 * q, 13.6), ha=(26 + q, 12 * np.sin(t * 2.4), 0), jaw=40 + 2 * q, brow=(18, -.05), lid=(12, 12)), k)), swell(p, 2.6 * (1 - ramp(t, .2, 1.7)))))(key(t, (0, 0), (.04, 0), (.20, 1, 'in'), (1.80, 1), (2.2, 0)), bump(t, .1, 2.1), np.sin(t * 70)), events=[(.20, 'fire'), (1.80, 'stop')], follow=SWG, floor=None)
DW = dict(w=turnv(OPEN['w'], -62) * .92, wp=turnv(OPEN['wp'], -62), wc=turnv(OPEN['wc'], -76) + V3(2, 0, -3), wd=turnv(OPEN['wd'], -80) + V3(1, 0, -2)); DU = S_(FLY, hr=(-16, 0, 0), hd=(0, 9.0, 10.6), ha=(24, 0, 0), brow=(18, -.05), nb=(0, .8, .6), ni=(0, .7, .7), al=(-3.0, 2.6, 6.0), ar=(3.0, 2.6, 6.0), ala=(-10, 0, 0), ara=(-10, 0, 0), jaw=8, **DW)
DD = S_(FLY, hr=(20, 0, 0), hip=(0, 1.0, 0), hd=(0, .2, 12.2), ha=(38, 0, 0), nb=(0, 0, 1), ni=(0, 0, 1), al=(-3.2, -.9, 7.0), ar=(3.2, -.9, 7.0), ala=(-34, 8, 0), ara=(-34, -8, 0), fl=(-3.0, 4.6, -9.6), fr=(3.0, 4.6, -9.6), tail=np.array([(0, 7.0, -12), (0, 9.2, -17), (0, 11, -22), (0, 12, -27)]).ravel(), jaw=22, brow=(18, -.05), w=turnv(OPEN['w'], -30) * .62 + V3(0, 0, -4), wp=(0, 1, -.4), wc=(-.35, .35, -1), wd=(-.12, .1, -1))
FZ = flap(FLY, 0, 1.)
f.clip('tell_dive', .8, fn=lambda p, t, u: (lambda k, q: pose(p, add_(mix(FZ, DU, k), hd=(.1 * q, 0, 0), wc=(0, .3 * q, 0))))(key(t, (0, 0), (.42, 1, 'back'), (.8, 1)), tremble(t, .4, .5, .8)), follow=SWG, floor=None)


def do_dive(p, t, u): k = key(t, (0, 0), (.32, 1, 'in'), (.62, 1), (1.05, 0), (1.6, 0)); o = key(t, (0, 0), (.55, 0), (.85, 1), (1.6, 1)); S = mix(mix(DU, FLY, o), DD, k); Fq = flap(FLY, (t - .60), 1.2); w = ramp(t, .62, .95); [S.__setitem__(n, lerp(np.asarray(S[n]), np.asarray(Fq[n]), w)) for n in ('w', 'wp', 'wc', 'wd')]; S = add_(S, hr=(-14 * bump(t, .7, 1.4), 0, 0), jaw=16 * bump(t, .2, .8)); pose(p, S); return p


f.clip('do_dive', 1.6, fn=do_dive, events=dict(strike=.55), follow=SWG, floor=None)
BARE = S_(FLY, hr=(-46, 0, 0), hip=(0, -1.6, 1.0), cr=(-10, 0, 0), fl=(-2.8, -1.6, -3.4), fr=(2.8, -1.6, -3.4), fla=(26, -10, 0), fra=(26, 10, 0), al=(-5.4, 7.6, 2.4), ar=(5.4, 7.6, 2.4), ala=(-50, 20, 40), ara=(-50, -20, -40), hd=(0, 14.2, 2.4), ha=(-22, 0, 0), nb=(0, .8, .6), ni=(0, .9, .45), tail=np.array([(0, -3.6, -8.4), (0, -7.0, -9.6), (0, -10.6, -9.6), (0, -14.5, -8.4)]).ravel(), jaw=20, brow=(-12, .14), lid=(30, 30), med=(34, 118))


def bare(p, t, u): q = bump(u, .08, .22) + bump(u, .30, .44); S = wavetail(add_(BARE, hd=(0, -.5 * q, .9 * q), ha=(16 * q, 0, 5 * wave(u, 1)), jaw=16 * q, cr=(5 * q, 0, 0)), u, .8); Fq = flap(FLY, u * 2, .95); S = dict(S, **{n: Fq[n] for n in ('w', 'wp', 'wc', 'wd')}); S['hip'] = S['hip'] + V3(0, -.45 * np.sin(TAU * u * 2), 0); pose(p, S); return p      # winded: he coughs smoke


f.clip('bare', 2.0, loop=True, fn=bare, events=[(.30, 'cough'), (.74, 'cough')], follow=SWG[:1], floor=None)
f.clip('hurtair', .5, fn=lambda p, t, u: (lambda k: air(p, 0, 1., 1, add_(FLY, hr=(-7 * k, 0, 12 * k), hd=(1.6 * k, 1.6 * k, -1.6 * k), ha=(-18 * k, 12 * k, 14 * k), jaw=26 * k, lid=(40 * k, 40 * k), glas=(0, 0, 14 * k), fl=(0, -1.2 * k, 1.5 * k), fr=(0, -.8 * k, 2.4 * k))))(hit(u)), follow=SWG, floor=None)


def fall(p, t, u):
    k = key(t, (0, 0), (.35, 1), (1.5, 1), (1.70, 0, 'in'), (2.6, 0)); s = key(t, (0, 0), (1.45, 0), (1.75, 1, 'out'), (2.6, 1)); r = np.sin(t * 17) * bump(t, .1, 1.7); S = mix(FLY, SIT, s); q = bump(t, 1.70, 2.15); S = add_(S, hr=(-22 * k * (1 - s), 0, 13 * r), hip=(0, -.9 * q, 0), fl=(-1.2 * k, 1.8 * r + .6 * k, 3 * k), fr=(1.2 * k, -1.8 * r + .6 * k, 3 * k), al=(-2.6 * k, 3.4 * k + 1.4 * r, 0), ar=(2.6 * k, 3.4 * k - 1.4 * r, 0), hd=(1.0 * r, 1.4 * k - 2.4 * q, -1.4 * k), ha=(-20 * k + 22 * q, 0, 12 * r), jaw=36 * k + 12 * q, lid=(-20 * k + 40 * q,) * 2, brow=(-16 * k, .25 * k), glas=(0, 0, 14 * r))
    a = turnv(OPEN['w'], -26 - 30 * np.sin(t * 13)); W_ = dict(w=a, wp=turnv(OPEN['wp'], -26), wc=turnv(OPEN['wc'], -50 - 24 * np.sin(t * 13 - 1)), wd=turnv(OPEN['wd'], -56 - 24 * np.sin(t * 13 - 1.4)))
    for n in W_: S[n] = lerp(np.asarray(S[n], float), W_[n], ramp(t, 0, .25) * (1 - ramp(t, 1.55, 1.95)))                         # noqa: E701
    pose(p, S); p.squash('belly', 1 - .10 * q); return p


f.clip('fall', 2.6, fn=fall, events=dict(land=1.70), follow=SWG, floor=None)
# ---- the last act: he sits, the end of the great string between his teeth (0, 2.8, 7)
TEE = h(0, -.42, 5.0) - H
def bites(at, x=12., y=0., z=0.): return V3(*at) - rot((x, y, z)) @ TEE                                                          # noqa: E302    where the head has to be so that the teeth are at `at`
GRIP = S_(back(SIT, -2.6), hr=(-26, 0, 0), cr=(-2, 0, 0), hd=bites((0, 2.8, 7.0), 4), ha=(4, 0, 0), nb=(0, .35, .93), ni=(0, .30, .95), jaw=1.5, brow=(16, -.03), lid=(6, 6), al=(-4.2, 1.2, -1.2), ar=(4.2, 1.2, -1.2), ala=(-6, 12, 0), ara=(-6, -12, 0), look=(4, 0))      # noqa: E305


def harp(p, t, u, k=1.): w = np.sin(TAU * u * 3) * .5 + .5 * np.sin(TAU * u * 5); pose(p, add_(GRIP, ha=(1.0 * w, 0, 3.5 * wave(u, 1)), hd=bites((0, 2.8, 7.), 4 + 1.0 * w, 0, 3.5 * wave(u, 1)) - bites((0, 2.8, 7.), 4) + V3(0, 0, .05 * w), hip=(0, 0, -.25 * wave(u, 1, .1)), brow=(2 * w, 0), lid=(8 * wave(u, 1, .3),) * 2)); return p


f.clip('harp', 1.4, loop=True, fn=harp, follow=SWG, floor=None)
f.clip('tug', 1.0, fn=lambda p, t, u: (lambda k, e: pose(p, add_(GRIP, root=(0, 0, .9 * k), hd=(0, -.15 * k, 1.7 * k - .5 * e), ha=(8 * k - 6 * e, 0, 5 * k), lid=(-20 * k,) * 2, brow=(-20 * k, .16 * k), cr=(8 * k - 5 * e, 0, 0), al=(0, .7 * k, 1.0 * k), jaw=1.5 * k)))(key(t, (0, 0), (.22, 0), (.36, 1, 'out'), (.55, .7), (1., 0)), bump(t, .02, .32)), events=dict(slip=.35), follow=SWG, floor=None)
SHOCK = S_(SIT, hd=(0, 10.2, -1.5), ha=(-16, 0, 0), jaw=30, lid=(-18, -18), brow=(-14, .24), al=(-5.0, 7.2, -1.1), ar=(5.0, 7.2, -1.1), ala=(-70, 10, 20), ara=(-70, -10, -20))


def letgo(p, t, u): k = key(t, (0, 0), (.34, 0), (.62, 1, 'out'), (1.15, 1), (1.8, 1)); b = ramp(t, 1.15, 1.8); q = np.sin(t * 44) * bump(t, .40, 1.2); S = add_(mix(mix(GRIP, SHOCK, k), SIT, b), ha=(1.5 * q, 7 * q, 0), jaw=8 * bump(t, .3, .5) + 3 * q, hd=(.12 * q, 0, 0)); pose(p, S); p.rot('jaw', 0, 5 * q); return p


f.clip('letgo', 1.8, fn=letgo, events=dict(twang=.40), follow=SWG, floor=None)


def cry(p, t, u): w = wave(u, 3); s = max(0, wave(u, 1)); a = p; S = add_(SIT, hd=(0, -2.5 + .35 * abs(w) + 1.2 * s, .4), ha=(20 - 30 * s + 3 * w, 0, 6 * wave(u, 1, .25)), jaw=9 + 20 * s + 3 * w, low=20, brow=(-22, .16), cr=(3 * w, 0, 0)); S['lid'] = K(48, 48); e = V3(*S['hd']) + rot(S['ha']) @ V3(1.3, .75, 2.6); S['ar'] = e + V3(.5, -1.5 + .3 * w, -.1); S['ara'] = K(-96, -30, 10); pose(p, S); swell(p, .8 * abs(w)); return p


f.clip('cry', 2.4, loop=True, fn=cry, follow=SWG, floor=None)
HAPPY = S_(SIT, hd=(-.7, 9.1, 1.1), ha=(9, -6, 13), jaw=5, lid=(66, 66), low=22, brow=(-16, .20), al=(-1.7, 3.6, -.1), ar=(1.7, 3.6, -.1), ala=(-24, 34, 0), ara=(-24, -34, 0))
f.clip('listen', 5.0, loop=True, fn=lambda p, t, u: (lambda w, b: (pose(p, add_(HAPPY, hd=(.7 * w, .12 * b, 0), ha=(2 * b, 4 * w, 5 * w), cr=(0, 0, 3 * w), fra=(-13 * max(0, wave(u, 5)), 0, 0), brow=(0, .03 * b))), swell(p, .6 * br(u))))(wave(u, 1), wave(u, 5)), follow=SWG, floor=None)


def again(p, t, u):
    k = key(t, (0, 0), (.30, 1, 'out'), (1.42, 1), (1.8, 0)); c = max([bump(t, a - .16, a + .02) * 0 + np.exp(-((t - a) / .07) ** 2) for a in (.60, .95, 1.30)]); S = add_(mix(SIT, HAPPY, .0), jaw=16 * k, lid=(-12 * k,) * 2, brow=(-16 * k, .22 * k), hd=(0, .5 * k - .3 * c, .4 * k), ha=(-6 * k + 7 * c, 0, 0)); x = 2.5 - 1.62 * c
    S['al'] = lerp(np.asarray(SIT['al']), V3(-x, 6.4, .9), k); S['ar'] = lerp(np.asarray(SIT['ar']), V3(x, 6.4, .9), k); S['ala'] = lerp(np.asarray(SIT['ala']), K(-60, 40, 60), k); S['ara'] = lerp(np.asarray(SIT['ara']), K(-60, -40, -60), k); S = add_(S, hip=(0, .25 * k * abs(np.sin(t * 9)), 0)); pose(p, S); return p


f.clip('again', 1.8, fn=again, events=[(.60, 'clap'), (.95, 'clap'), (1.30, 'clap')], follow=SWG, floor=None)
JOY = S_(LIE, hd=(1.0, 1.2, 12.0), ha=(4, 4, 16), nb=(0, .2, .98), ni=(0, .1, 1), jaw=7, lid=(68, 68), low=24, brow=(-14, .2), cr=(5, 0, 0), al=(-5.4, 1.1, 5.4), ar=(5.6, 1.1, 5.0), tail=tailon([(-3.0, .8, -11.6), (-8.6, .1, -12.0), (-13.4, 0, -8.0), (-15.0, 0, -1.6)], h=1.2), w=(-8.6, -1.2, -1.6), wp=(-.2, 1, -.3), wc=(-.75, -.22, -.62), wd=(-.35, -.20, -.92))


def die(p, t, u): s = key(t, (0, 0), (.7, .10), (1.6, 1, 'in'), (3.0, 1)); a = key(t, (0, 0), (.5, 1), (1.0, 1), (1.6, 0)); q = bump(t, 1.58, 2.1); S = mix(mix(SIT, HAPPY, min(1, t / .5)), JOY, s); S = add_(S, hd=(0, 1.2 * a - .1 * q + .5 * bump(t, 1.6, 1.95), 0), ha=(-12 * a, 0, 7 * np.sin(t * 5) * (1 - s)), jaw=12 * bump(t, .3, 1.3) + 8 * bump(t, 1.9, 2.8)); pose(p, S); p.squash('belly', 1 - .09 * q); return p


f.clip('die', 3.0, fn=die, events=dict(land=1.60), follow=SWG, floor=None)
X = f.hit; X('head', 'sphere', 2.0, (0, .75, .7)); X('head', 'box', (2.8, 2.2, 4.2), (0, -.05, 3.6)); X('head', 'box', (4.9, 2.6, 2.6), (0, 3.1, -1.7), 'soft'); X('neck1', 'sphere', 2.6, (0, .5, .8)); X('neck3', 'sphere', 2.2, (0, .6, .7)); X('chest', 'sphere', 3.4, (0, .1, .8)); X('belly', 'sphere', 3.8, (0, -.2, .2)); X('hips', 'sphere', 3.3, (0, 0, -.4))
X('tail2', 'sphere', 2.5, (0, 0, -.6)); X('tail4', 'sphere', 2.2, (0, 0, -.6)); X('tail6', 'box', (1.7, 1.7, 8.0), (0, 0, -3.0)); X('chest', 'sphere', 1.9, tuple(SC + n0_ * .2 - f.sk.pos('chest')), 'weak', when='open')
for q, s in (('L', -1), ('R', 1)): X('foot' + q, 'box', (2.8, 3.0, 4.6), (s * .1, .1, 1.2)); X('hand' + q, 'box', (3.0, 1.6, 4.4), (0, -.4, 1.2)); X('wingD' + q, 'box', (11., 2.4, 11.), (-s * -4.2 if False else s * -2.6, -1.8, -4.8), 'soft')      # noqa: E701,E702
f.point('mouth', 'head', tuple(h(0, -.45, 4.9)), model=True); f.point('teeth', 'head', tuple(h(0, -.42, 5.0)), model=True); f.point('nose', 'head', tuple(h(0, .75, 5.35)), model=True); f.point('eye1', 'eyeL', tuple(EA + (-.1, 0, .45)), model=True); f.point('eye2', 'eyeR', tuple(EA * (-1, 1, 1) + (.1, 0, .45)), model=True); f.point('scale', 'chest', tuple(SC + n0_ * .3), model=True); f.point('tail', 'tail6', tuple(TE + (0, 0, -3.6)), model=True)

if __name__ == '__main__': f.main()

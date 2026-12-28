"""MISTER HUSH, act one: the man who took the sound away. Three meters of white suit, a ball of studio foam where a face should be, and one long finger for the lips he does not have.
He does not walk; he is simply nearer. Music throws him on his knees: the foam splits into four petals full of wedge teeth, and behind them sits a small chrome microphone with stage fright and a party horn.
Dead: the suit is empty. It was not all of him."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))                                                    # noqa: E401,E702
from _hush import *                                                                                                               # noqa: F401,F403
import _hush as HH

f = Foe('hush', 'MISTER HUSH', 'Good evening. Please do not make a sound.', floor=3, size=3.2, radius=.60, height=3.2, tex=2048, pen=.0115, accent=ACID, stats=stats('hush'), stride=1.5, aim='head', aimLimit=(45, 22), outline=1.3, pitch=8)
C = V3(0, 2.86, .035); K = .298
f.bone('root', None, (0, 0, 0)); f.bone('hips', 'root', (0, 1.60, 0)); f.bone('body', 'hips', (0, 1.72, 0)); f.bone('chest', 'body', (0, 2.05, -.01)); f.bone('head', 'chest', (0, 2.50, .0))
SL, EL, HL = V3(-.29, 2.31, 0), V3(-.41, 1.72, -.05), V3(-.44, 1.14, .05); KL, AL = V3(-.125, .87, .03), V3(-.125, .12, 0)
f.bone('tie', 'chest', (0, 2.30, .16)); f.bone('tie1', 'tie', (0, 2.05, .19))
HK = 1.45                                                                                                                         # his hands are one and a half sizes too long
hp = lambda y, z, x=0.: HL + V3(x, -y, z) * HK                                                                                     # noqa: E731
for s, S_ in ((-1, 'L'), (1, 'R')):
    m = V3(-s, 1, 1); f.bone('arm' + S_, 'chest', SL * m); f.bone('fore' + S_, 'arm' + S_, EL * m); f.bone('wri' + S_, 'fore' + S_, HL * m); f.bone('hand' + S_, 'wri' + S_, HL * m); f.bone('idx' + S_, 'hand' + S_, hp(.150, .036) * m); f.bone('jdx' + S_, 'idx' + S_, hp(.245, .038) * m); f.bone('fin' + S_, 'hand' + S_, hp(.150, -.014) * m); f.bone('gin' + S_, 'fin' + S_, hp(.235, -.014) * m); f.bone('thb' + S_, 'hand' + S_, hp(.055, .042) * m)
    f.bone('leg' + S_, 'hips', (s * .11, 1.58, 0)); f.bone('shin' + S_, 'leg' + S_, KL * m); f.bone('foot' + S_, 'shin' + S_, AL * m); f.bone('coat' + S_, 'body', (s * .13, 1.70, -.10)); f.bone('doat' + S_, 'coat' + S_, (s * .16, 1.22, -.17))

HH.head(f, C, K)

# ---- the suit
S = Sculpt(res=.0165, zone='suit', bone='chest')
S.add(extrude((0, 0, 0), [(-.355, 2.300), (-.300, 2.390), (-.10, 2.425), (.10, 2.425), (.300, 2.390), (.355, 2.300), (.190, 1.800), (.225, 1.56), (-.225, 1.56), (-.190, 1.800)], .130, .075)).add(ell((0, 2.14, .035), (.235, .26, .145)), .08)
f.sculpt('jacket', S, tris=1250, weights=lambda V: (lambda a, b: dict(hips=1 - a, body=a * (1 - b), chest=a * b))(ss(1.58, 1.76, V[:, 1]), ss(1.86, 2.14, V[:, 1])), maxedge=.17, contact=.15)
y0, y1 = 1.86, 2.40; VX = lambda y: .008 + .105 * ss(y0, y1, y)                                                                     # noqa: E731


def lap(u, v): y = y0 + (y1 - y0) * v; w = .012 + .125 * np.sin(np.pi * np.minimum(v * .72, 1)) ** .9 * (v < .74) + .075 * (v >= .74); return onto(S, -VX(y) - w * u, y, .010 + .014 * np.sin(np.pi * u))                              # noqa: E302,E704


f.add('lapelL', sheet(lap, 3, 9, .018), 'suit', 'chest', line=1., contact=.15); f.mirror('lapelL')
# frock coat: two tails to the calves, open in front, dark violet inside
def tail(u, v): a = np.radians(4 + 128 * u) ; r = .215 + .085 * v; x, z = -np.sin(a) * r * 1.06, -np.cos(a) * r * (.72 + .22 * v) ; cut = .52 * ss(.55, 1., u) ; return np.stack([x, 1.735 - (1.02 - cut) * v, z - .02 - .05 * v], -1)             # noqa: E302,E704
f.add('tailL', sheet(tail, 7, 7, .022, zones=('lining', 'suit')), 'suit', lambda V: (lambda a, b: dict(body=1 - a, coatL=a * (1 - b), doatL=a * b))(ss(1.72, 1.52, V[:, 1]), ss(1.42, 1.02, V[:, 1])), wobble=.35, line=1., contact=.3); f.mirror('tailL')
def coll(u, v): a = np.radians(-142 + 284 * u) + np.pi; w = np.abs(u * 2 - 1); r = .118 + .150 * v ** 1.2; return np.stack([np.sin(a) * r * 1.12, 2.385 + v * (.330 - .150 * w ** 2.2), np.cos(a) * r * 1.0 - .005], -1)                       # noqa: E302,E704
f.add('collar', sheet(coll, 16, 4, .020, zones=('suit', 'lining')), 'suit', 'chest', line=1., contact=.3)
f.add('neck', pipe([(0, 2.34, .0), (0, 2.46, .005), (0, 2.535, .01)], [.085, .070, .074], 12, 5, cap='flat'), 'shirt', lambda V: (lambda k: dict(chest=1 - k, head=k))(ss(2.42, 2.54, V[:, 1])), line=.8)
TZ = [onto(S, 0, y, .022) for y in (2.33, 2.22, 2.08, 1.94, 1.84)]
f.add('tie', merge(plate([(-.040, .035), (.040, .035), (.024, -.045), (-.024, -.045)], .05, .014).at(TZ[0] + (0, .035, .012)), pipe([TZ[0], TZ[1], TZ[2], TZ[3], TZ[4], TZ[4] + (0, -.055, 0)], [.024, .036, .046, .052, .046, .006], 6, 8, flat=.32, up=(0, 0, 1))), 'acid', lambda V: (lambda a, b: dict(chest=1 - a, tie=a * (1 - b), tie1=a * b))(ss(2.32, 2.22, V[:, 1]), ss(2.14, 1.98, V[:, 1])), line=.9, wobble=.25, contact=.4)
f.add('cloth', plate([(-.056, 0), (.056, 0), (.050, .070), (.016, .040), (-.012, .092), (-.052, .050)], .016, .005).at(onto(S, -.205, 2.045, .010), (-6, -16, 4)), 'acid', 'chest', line=.9, contact=0)
f.add('buts', same([turned([(0, 0), (.020, 0), (.022, .008), (.014, .013), (0, .010)], 8, edge=80).at(onto(S, 0, y, .001), R=look((0, 0, 1))) for y in (1.80, 1.69)]), 'band', 'body', line=.8, contact=.4)

# ---- arms, cuffs, gloves. wri: where the sleeve ends; it never turns, so the sleeve can grow out to it


def SLV(V): q = ss(EL[1] + .27, EL[1] - .27, V[:, 1]); k = np.clip((EL[1] - V[:, 1]) / (EL[1] - HL[1]), 0, 1); return dict(armL=1 - q, foreL=q * (1 - k), wriL=q * k)              # noqa: E302,E704


f.add('armL', pipe([SL + (.06, .05, 0), SL + (-.030, .0, 0), (SL + EL) / 2 + (-.012, 0, 0), EL, (EL + HL) / 2, HL + (0, .05, 0)], [.080, .092, .076, .068, .066, .072], 11, 13), 'suit', SLV, contact=.2, wobble=.08); f.mirror('armL')
f.add('cuffL', turned([(.045, -.035), (.068, -.040), (.072, 0), (.066, .035), (.045, .035)], 12, edge=70).at(HL + (0, .020, 0), R=look(EL - HL)), 'lining', 'wriL', line=.9); f.add('linkL', turned([(0, 0), (.026, 0), (.028, .010), (.018, .016), (0, .012)], 9, edge=80).at(HL + (-.070, .022, .015), R=look((-1, 0, .2))), 'acid', 'wriL', line=.7); f.mirror('cuffL', 'linkL')
G = Sculpt(res=.0098, zone='glove', bone='handL'); G.add(box(hp(.085, .0), (.027 * HK, .070 * HK, .050 * HK), .026)).add(cone(hp(.02, .0), hp(-.02, 0.), .040, .042), .02)
f.sculpt('palmL', G, tris=300, weights='handL', wobble=0); f.mirror('palmL')
fl = lambda z, l, r_, x=0.: [hp(.135, z, x), hp(.150 + l * .48, z * 1.10, x - .004), hp(.150 + l * .78, z * 1.16, x + .002), hp(.150 + l, z * 1.2, x + .010)]                                                                             # noqa: E731
f.add('idxL', pipe(fl(.036, .205, 0), [.0165 * HK, .0160 * HK, .0145 * HK, .0110 * HK], 7, 9), 'glove', Chain(['idxL', 'jdxL'], tuple(hp(.355, .042)), .35), line=.9, contact=.3)
f.add('finL', merge(pipe(fl(.010, .220, 0), [.0165 * HK, .0160 * HK, .0145 * HK, .0110 * HK], 7, 8), pipe(fl(-.016, .200, 0), [.0160 * HK, .0155 * HK, .0140 * HK, .0105 * HK], 7, 8), pipe(fl(-.041, .160, 0), [.0150 * HK, .0140 * HK, .0125 * HK, .0100 * HK], 7, 8)), 'glove', Chain(['finL', 'ginL'], tuple(hp(.36, -.014)), .35), line=.9, contact=.3)
f.add('thbL', pipe([hp(.035, .030, .006), hp(.085, .070, .016), hp(.150, .086, .022)], [.020 * HK, .0175 * HK, .0125 * HK], 7, 6), 'glove', 'thbL', line=.9, contact=.3); f.mirror('idxL', 'finL', 'thbL')

# ---- trousers with a crease like a knife, shoes that shine; a gap of light under them
f.add('legL', pipe([(-.085, 1.66, 0), (-.112, 1.52, .0), (-.122, 1.20, .012), KL, (-.125, .50, .018), (-.125, .19, .008)], [.115, .128, .100, .080, .076, .098], 12, 13), 'suit', Chain(['hips', 'legL', 'shinL'], tuple(AL), .6), contact=.4, wobble=.08); f.mirror('legL')
F_ = Sculpt(res=.0125, zone='shoe', bone='footL'); F_.add(ell((-.125, .090, .0), (.070, .075, .095))).add(cone((-.128, .072, .06), (-.142, .050, .275), .064, .026), .05).keep(plane((0, -1, 0), -.030), .004)
f.sculpt('shoeL', F_, tris=330, weights='footL', maxedge=.12); f.add('soleL', plate([(-.075, -.085), (.045, -.085), (.062, .02), (.030, .20), (-.012, .315), (-.045, .20), (-.085, .02)], .028, .008).at((-.115, .018, .0), (90, 0, 0)), 'acid', 'footL', line=.8, contact=.3); f.mirror('shoeL', 'soleL')

HH.coats(f)
f.coat('suit', '#ffffff', shade='#8c7ce0', hi='#ffffff', rim='#c4b4ff', scuff=0, grime=0, dots=1., shine=.05); f.coat('lining', '#4a2aa8', shade='#1e0c58', hi='#a88cff', shine=.25, scuff=0, grime=0); f.coat('shirt', '#2e1a78', shade='#160844', hi='#8f78ff', shine=.15, scuff=0, grime=0); f.coat('glove', '#fbf8ff', shade='#9a86e6', hi='#ffffff', scuff=0, grime=0, dots=.8); f.coat('shoe', '#2c1a72', shade='#120636', hi='#c8b8ff', shine=.8, scuff=0, grime=0)


@f.under
def pattern(t):
    HH.under(t, C, K); x, y, z = t.P.T; j = t.at('jacket') * (z > .03) * t.edge(np.abs(x) - VX(y)) * (y > y0) * (y < 2.45); t.fill(j, '#2e1a78'); t.fill(j * t.edge(np.abs(np.mod(x / .026 + .5, 1) - .5) * .026 - .0016), '#5a3cc4')
    e = t.at('tie'); t.fill(e * t.bands(y + x * .8, .062, .22), '#3f9a1c'); l = t.at('lining') * t.at('tailL', 'collar'); t.dots(l, .22, '#7a5ae0', pitch=6)


@f.over
def ink(t):
    HH.over(t, C, K); x, y, z = t.P.T; j = t.at('jacket'); t.fill(j * (z > .03) * t.line(np.abs(x) - VX(y), .0045) * (y > y0) * (y < 2.42), INK); t.fill(j * (z > .03) * t.edge(np.abs(x - .004) - .0035) * (y < y0), INK)
    for s in (-1, 1): t.stroke([(s * .115, 1.70, .25), (s * .205, 1.715, .22)], .006, INK, on='jacket', depth=.2, taper=(0, 0)); t.stroke([(s * .16, 2.02, .22), (s * .150, 1.86, .22), (s * .165, 1.70, .22)], .0045, '#8c7ce0', on='jacket', depth=.2)
    t.stroke([(-.265, 2.043, .22), (-.140, 2.041, .24)], .0055, INK, on='jacket', depth=.2, taper=(0, 0)); lg = t.at('legL') * (z > .0); t.fill(lg * t.edge(np.abs(x + .124) - .0030) * (y < 1.5), '#8c7ce0'); [t.stroke([hp(.045, d, -.032), hp(.125, d * 1.05, -.030)], .0045, '#6a58c8', on='palmL', depth=.05) for d in (-.026, .0, .026)]
    sh = t.at('shoe'); t.stroke([(-.16, .125, .05), (-.128, .118, .075), (-.095, .125, .05)], .005, '#a894ff', on='shoe', depth=.06); del sh


# ---- moves. Hands: idx/jdx the finger, fin/gin the other three, thb the thumb; curl 0 straight, 1 fist
TIP = {'L': tuple(hp(.36, .04)), 'R': tuple(hp(.36, .04) * V3(-1, 1, 1))}
def before(p, g, to, Ro): p.rot('chest', *g['cr']); g['lM'] = rot(g['lw']) @ rot((0, g['tl'][0], 0)); g['rM'] = rot(g['rw']) @ rot((0, g['tr'][0], 0))                                                                                     # noqa: E302,E704


def after(p, g, to, Ro):
    for n, s in (('L', -1), ('R', 1)):
        l = n.lower(); a, b, c = g['i' + l][0], g['q' + l][0], g['z' + l][0]; p.rot('idx' + n, 0, 0, -s * 78 * a); p.rot('jdx' + n, 0, 0, -s * 100 * a); p.rot('fin' + n, 0, 0, -s * 84 * b); p.rot('gin' + n, 0, 0, -s * 104 * b); p.rot('thb' + n, 34 * b, 0, -s * 30 * b); p.size('hand' + n, c, c, c)
    HH.open_(p, g['op'][0], flap=g['fl'][0]); HH.horn_out(p, g['ho'][0]); p.move('mic', *(g['mi'] * K)); p.rot('mic', *g['mr'])
    for n in 'LR': p.rot('lid' + n, g['lid'][0]); p.rot('coat' + n, g['ct'][0], 0, (-1 if n == 'L' else 1) * g['cs'][0]); p.rot('doat' + n, g['ct'][0] * .5, 0, (-1 if n == 'L' else 1) * g['cs'][0] * .5)


HV = .05                                                                                                                          # he hovers a hand's width over the floor
R_ = Puppet(dict(cr=[0, 0, 0], LH=[-.205, 1.66, -.255], RH=[.215, 1.60, -.290], lw=[0, 0, 60], rw=[0, 0, -60], tl=0., tr=0., le=[-1, .1, -.35], re=[1, .1, -.35], LF=[-.085, .12 + HV, 0], RF=[.085, .12 + HV, -.015], lf=[14, -8, 0], rf=[14, 8, 0], hip=[0, HV, 0], il=.25, ir=.25, ql=.3, qr=.3, zl=1., zr=1., op=0., fl=0., ho=0., mi=[0, 0, 0], mr=[0, 0, 0], lid=0., ct=0., cs=0.), before, after, hands='root', stretch=True, wrist='wri', pairs=(('il', 'ir'), ('ql', 'qr'), ('zl', 'zr')))
mk, on, track, P0 = R_.mk, R_.on, R_.track, R_.P0; B0 = mk()
SW = [(['coatL', 'coatR', 'doatL', 'doatR'], 1.7, .26, .9), (['tie', 'tie1'], 2.4, .24, .9)]; SWL = [SW[0], (['tie', 'tie1'], 2.4, .3, .25)]; SWP = SW + [(['pet0', 'pet1', 'pet2', 'pet3'], 5., .25, .35)]


def idle(p, t, u):                                                                                                             # hands behind his back; tilts the head as if he had heard something. It was you
    a, b = np.sin(TAU * u), np.sin(TAU * 2 * u); k = key(u, (0, 0), (.38, 0), (.42, 1, 'out'), (.70, 1), (.80, 0, 'ease'), (1, 0)); on(p, mk(hip=[.012 * a, HV + .022 * b, 0], br=[1.5 * a, 0, 0], cr=[-2 + 1.2 * b, 3 * a, 0], hd=[2 + 5 * k, -5 * a + 10 * k, 17 * k], LF=[-.085 + .012 * a, .12 + HV + .022 * b, 0], RF=[.085 + .012 * a, .12 + HV + .022 * b, -.015], ct=2 * a, cs=2))


f.clip('idle', 3.2, loop=True, fn=idle, follow=SW, floor=None)


def move(p, t, u):                                                                                                             # from the coat up he does not move at all; under it, very small and very quick steps
    q = {}
    for n, s, ph in (('L', -1, 0.), ('R', 1, .5)): z, y, ok = stride(u, 1.5, .085, .5, ph); q[n] = [s * .075, .12 + y, z - .07], [9 * min(1, y / .06), s * 4, 0]
    b = np.sin(TAU * 2 * u); on(p, mk(hip=[0, -.055 + .004 * b, .02], hr=[7, 0, 0], br=[5, 0, 0], cr=[3, 0, 0], hd=[-14, 0, 0], LF=q['L'][0], RF=q['R'][0], lf=q['L'][1], rf=q['R'][1], ct=-20 - 2 * b, cs=5))


f.clip('move', .5, loop=True, fn=move, events=[(.0, 'step'), (.25, 'step')], follow=[(['tie', 'tie1'], 2.4, .24, .9)])


def hurt(p, t, u): k = hit(u); on(p, mk(hip=[0, HV, -.05 * k], br=[-8 * k, 0, 0], cr=[-2 - 10 * k, 8 * k, 0], hd=[2 - 16 * k, 12 * k, -10 * k], op=16 * k, LH=lerp(P0['LH'], [-.42, 1.70, .20], k), RH=lerp(P0['RH'], [.42, 1.66, .20], k), ql=.3 - .3 * k, qr=.3 - .3 * k, ct=-8 * k)); p.squash('head', 1 - .06 * k)                  # noqa: E302,E704


f.clip('hurt', .28, fn=hurt, floor=None)
EAR = dict(LH=[-.415, 2.80, .02], RH=[.415, 2.80, .02], lw=[-178, 0, -6], rw=[-178, 0, 6], le=[-1, .15, .25], re=[1, .15, .25], il=.1, ir=.1, ql=.1, qr=.1)


def ears(p, sway=0.):                                                                                                              # palms on the ear defenders wherever the head goes; elbows out
    A, T = p.world(); i = p.sk.i('head'); Hd = np.linalg.svd(A[i]); M = Hd[0] @ Hd[2]
    for n, s in (('L', -1), ('R', 1)): at = T[i] + A[i] @ (C + V3(s * 1.42, -.42, -.10) * K - p.sk.head[i]); p.ik('arm' + n, 'fore' + n, 'hand' + n, at, M @ V3(s, -.05 + sway, .25), flat=False); p.face('hand' + n, M @ rot((-172, 0, s * 10)))


KN = mk(hip=[0, -.86, -.10], hr=[6, 0, 0], br=[10, 0, 0], cr=[8, 0, 0], hd=[-4, 0, 0], LF=[-.17, .14, -.62], RF=[.17, .14, -.60], lf=[74, -8, 0], rf=[74, 8, 0], op=72, fl=6., ho=.2, il=.1, ir=.1, ql=.1, qr=.1, ct=8, cs=14)
BEAT = .375


def kneel(p, t, u):                                                                                                            # eight beats of the song; the horn cannot help itself
    b = np.exp(-4.5 * ((u * 8) % 1.)); h = (u * 4) % 1.; a = np.sin(TAU * u); c = np.sin(TAU * 2 * u); w = wave(u, 3); on(p, mk(KN, hip=[.03 * a, -.86 - .03 * b, -.10], hr=[6 + 3 * c, 0, 3 * a], br=[10 + 10 * c, 9 * a, 7 * w], cr=[8 + 7 * c + 6 * b, 0, 5 * w], hd=[-10 - 8 * c - 8 * b, 12 * a, 11 * w], op=70 + 22 * b + 4 * c, fl=6 + 8 * b, ho=.2 + .8 * np.clip(np.sin(np.pi * np.clip(h / .55, 0, 1)) * 1.5, 0, 1), mi=[.05 * w, .03 * b, .34 + .12 * b], mr=[-6 * b, 14 * a, 12 * w], lid=-10 + 16 * b, ct=20 + 8 * b)); ears(p, .1 * c)


f.clip('kneel', 8 * BEAT, loop=True, fn=kneel, events=[(BEAT * 2 * i + .02, 'toot') for i in range(4)], follow=SW)


def stun(p, t, u): b = np.exp(-4.5 * ((u * 4) % 1.)); a = np.sin(TAU * u); on(p, mk(hip=[.06 * a, HV - .16 - .02 * b, 0], hr=[4, 0, 3 * a], br=[14, 8 * a, 6 * a], cr=[10 + 5 * b, 0, 5 * a], hd=[-6 - 6 * b, 10 * a, 12 * a], LF=[-.20, .12, .10], RF=[.20, .12, -.12], lf=[0, -10, 0], rf=[0, 10, 0], op=34 + 22 * b, ho=0., mi=[0, 0, .10], lid=6, ct=6, cs=8)); ears(p)                                     # noqa: E302,E704


f.clip('stun', 1.5, loop=True, fn=stun, follow=SW)

# he comes up through the floor like an elevator, with his back to you
DWN = mk(hd=[26, 0, 0], ry=180.); g_sp = track([(0, DWN, None), (.52, DWN, None), (.86, mk(hd=[14, 0, 0], ry=0.), 'ease'), (.95, mk(hd=[-6, 0, 0]), 'back'), (1.02, mk(hd=[2, 0, 16]), 'ease'), (1.2, B0, 'ease')])


def spawn(p, t, u): on(p, g_sp(t)); p.move('root', y=key(t, (0, -3.5), (.60, 0, 'out')))                                              # noqa: E302,E704


f.clip('spawn', 1.2, fn=spawn, events=[(.58, 'land')], follow=SW, floor=None)
NO1 = mk(RH=[.60, 2.30, .36], rw=[-170, 0, 8], tr=-90., zr=1.35, il=.25, ir=0., qr=1., re=[1, -.6, .1], cr=[-4, 6, 0], hd=[4, -6, -8]); NO2 = mk(NO1, hd=[8, -4, 12], hr=[2, 0, 0]); BOW = mk(hr=[4, 0, 0], br=[14, 0, 0], cr=[16, 0, 0], hd=[10, 0, 0], RH=[.10, 1.66, .30], rw=[-60, 0, -80], re=[1, 0, .3], qr=.1, ir=.1, ct=8)
g_ta = track([(0, B0, None), (.26, NO1, 'back'), (.80, NO2, 'ease'), (1.04, BOW, 'ease'), (1.20, BOW, None), (1.45, B0, 'ease')])


def taunt(p, t, u): on(p, g_ta(t)); k = ramp(t, .22, .32) * (1 - ramp(t, .80, .90)); p.rot('handR', 0, 0, 24 * k * np.sin(TAU * (t - .26) / .27))                                                                                       # tut, tut, tut   # noqa: E302,E704


f.clip('taunt', 1.45, fn=taunt, events=[(.33, 'tick'), (.60, 'tick'), (.87, 'tick')], follow=SW, floor=None)

# the finger
LIP = V3(.015, C[1] - .035 - .40, C[2] + 1.16 * K)
SH1 = mk(hip=[0, HV - .04, -.02], br=[-4, 16, 0], cr=[-6, 10, 0], hd=[-4, -20, 6], RH=[.72, 2.42, .10], rw=[-172, 0, 34], ir=0., qr=.9, re=[1, -.7, 0], LH=[-.62, 1.60, .10], lw=[-20, 0, -40], tl=0., zr=1.35, ql=.1, il=0., le=[-1, 0, -.3])
SH2 = mk(hip=[0, HV + .06, .0], br=[-3, 0, 0], cr=[-3, 0, 0], hd=[8, 0, 0], RH=LIP + V3(-.065, -.13, .02), rw=[-178, 0, 0], tr=-90., zr=1.3, ir=0., qr=1., re=[1, -.12, .1], LH=[-1.14, 2.36, .22], lw=[-90, -74, 0], ql=0., il=0., le=[-1, -.5, -.2], zl=1.35, ct=4, cs=10); SH3 = mk(hip=[0, HV - .10, .16], hr=[8, 0, 0], br=[12, 0, 0], cr=[12, 0, 0], hd=[-22, 0, 0], RH=[.92, 1.94, .62], rw=[-100, 50, 0], ir=0., qr=0., re=[1, -.3, -.3], LH=[-.92, 1.94, .62], lw=[-100, -50, 0], il=0., ql=0., le=[-1, -.3, -.3], op=34, zl=1.3, zr=1.3, ct=-26, cs=22, RF=[.12, .12, -.26], rf=[24, 8, 0], LF=[-.11, .12, .10])
g_ts = track([(0, B0, None), (.26, SH1, 'ease'), (.58, SH2, 'back'), (.95, SH2, None)]); g_ds = track([(0, SH2, None), (.05, mk(SH2, op=0., hip=[0, HV + .02, -.04]), 'ease'), (.12, SH3, 'out'), (.34, mk(SH3, op=22), None), (.50, mk(SH3, op=0.), 'ease'), (.90, B0, 'ease')])


def tell_shush(p, t, u): on(p, g_ts(t)); q = tremble(t, .56, .66, .95, 7); p.rot('head', 0, 0, 1.6 * q)                                # noqa: E302,E704
def do_shush(p, t, u): on(p, g_ds(t)); q = np.sin(t * 90) * bump(t, .08, .46); [p.rot('pet%d' % i, 2.5 * q * (-1) ** i) for i in range(0)]; p.rot('head', 1.5 * q)                                                                 # noqa: E302


f.clip('tell_shush', .95, fn=tell_shush, follow=SW, floor=None); f.clip('do_shush', .90, fn=do_shush, events=[(.12, 'strike')], follow=SW, floor=None)

# the slap: an arm that is longer than the law allows, at the height of a face
PA1 = mk(hip=[.05, HV - .06, -.06], hr=[0, 14, 0], br=[-4, 26, 0], cr=[-6, 24, -6], hd=[2, -52, 4], RH=[1.10, 2.36, -.10], rw=[-174, 0, 16], tr=-90., ir=0., qr=0., zr=2.0, re=[1, -.8, -.1], LH=[-.34, 1.78, .42], lw=[-60, 50, 0], le=[-1, -.4, 0], LF=[-.14, .12, .16], RF=[.14, .12, -.20], ct=6, cs=8); PA2 = mk(hip=[-.04, HV - .12, .10], hr=[4, -16, 0], br=[6, -26, 0], cr=[4, -24, 5], hd=[0, 40, 0], RH=[-1.6, 1.62, 2.4], tr=0., rw=[-90, -58, 0], ir=0., qr=0., zr=2.0, re=[.6, .2, 1], LH=[-.62, 1.50, -.34], lw=[30, 0, -30], LF=[-.14, .12, .16], RF=[.14, .12, -.20], ct=-10, cs=16)
g_tp = track([(0, B0, None), (.20, mk(hip=[0, HV - .04, 0], cr=[2, 8, 0], hd=[2, -10, 0], RH=[.60, 1.30, .10], rw=[0, 0, 40], re=[1, 0, -.4], zr=1.3), 'ease'), (.52, PA1, 'back'), (.80, PA1, None)]); g_dp = track([(0, PA1, None), (.05, mk(PA1, hr=[2, 6, 0], cr=[0, 10, 0], hd=[0, -30, 0]), 'in'), (.22, PA2, 'out'), (.40, PA2, None), (.90, B0, 'ease')])


def tell_palm(p, t, u): on(p, g_tp(t)); p.rot('handR', 0, 0, 3.5 * tremble(t, .50, .56, .80, 9))                                         # noqa: E302,E704


def do_palm(p, t, u):
    v = R_.vec(g_dp(t)) if isinstance(g_dp(t), dict) else g_dp(t).copy(); g = {k: v[R_.C[i]:R_.C[i + 1]].copy() for i, k in enumerate(R_.K)}; a = key(t, (0, 96), (.03, 96), (.13, 6, 'in'), (.24, -74, 'out'), (.36, -80)); L = key(t, (0, .95), (.04, 1.6), (.13, 3.7, 'out'), (.24, 3.5), (.36, 3.0), (.56, .75, 'in')); w = ramp(t, .0, .04) * (1 - ramp(t, .52, .80)); y = key(t, (0, 2.62), (.09, 1.80, 'in'), (.36, 1.66)); d = V3(np.sin(np.radians(a)), 0, np.cos(np.radians(a)))
    g['RH'] = lerp(g['RH'], V3(.2, y, .1) + d * L, w); g['rw'] = lerp(g['rw'], [-90, a, 0], w); on(p, g)


f.clip('tell_palm', .80, fn=tell_palm, follow=SW, floor=None); f.clip('do_palm', .90, fn=do_palm, events=[(.13, 'strike')], follow=SWL, floor=None)

# the foam: bends down politely and pulls the wedges out of the floor like weeds
FO1 = mk(hip=[0, -.46, -.10], hr=[16, 0, 0], br=[24, 0, 0], cr=[22, 0, 0], hd=[-46, 0, 0], LH=[-.52, .52, .62], RH=[.52, .52, .62], lw=[-24, 0, -14], rw=[-24, 0, 14], tl=90., tr=-90., il=.35, ir=.35, ql=.35, qr=.35, zl=1.5, zr=1.5, le=[-1, .4, -.3], re=[1, .4, -.3], LF=[-.24, .12, .16], RF=[.24, .12, -.20], rf=[24, 14, 0], lf=[0, -14, 0], ct=-22, cs=16); FO2 = mk(hip=[0, HV + .05, .02], br=[-8, 0, 0], cr=[-12, 0, 0], hd=[-4, 0, 0], LH=[-.78, 3.06, .30], RH=[.78, 3.06, .30], lw=[-176, 0, -20], rw=[-176, 0, 20], tl=90., tr=-90., il=.3, ir=.3, ql=.35, qr=.35, zl=1.5, zr=1.5, le=[-1, -.3, .1], re=[1, -.3, .1], op=26, LF=[-.18, .12, .10], RF=[.18, .12, -.14], rf=[16, 10, 0], ct=26, cs=18)
g_tf = track([(0, B0, None), (.18, mk(hip=[0, HV, 0], cr=[-6, 0, 0], LH=[-.62, 2.10, .30], RH=[.62, 2.10, .30], lw=[-150, 0, -30], rw=[-150, 0, 30], il=0., ir=0., ql=0., qr=0.), 'ease'), (.48, FO1, 'back'), (.80, FO1, None)]); g_df = track([(0, FO1, None), (.12, FO2, 'in'), (.42, mk(FO2, op=10), None), (.85, B0, 'ease')])


def tell_foam(p, t, u): on(p, g_tf(t)); q = tremble(t, .46, .54, .80, 11); p.move('hips', y=.012 * q); p.rot('head', 0, 0, 1.5 * q)       # noqa: E302,E704
def do_foam(p, t, u): on(p, g_df(t))                                                                                               # noqa: E302


f.clip('tell_foam', .80, fn=tell_foam, follow=SW, floor=None); f.clip('do_foam', .85, fn=do_foam, events=[(.12, 'strike')], follow=SW, floor=None)

# the glide: he lies down on the air
GL1 = mk(hip=[0, -.22, -.20], hr=[-6, 0, 0], br=[-8, 0, 0], cr=[-8, 0, 0], hd=[18, 0, 0], LH=[-.90, 2.10, -.10], RH=[.90, 2.10, -.10], lw=[0, 0, -100], rw=[0, 0, 100], il=0., ir=0., ql=0., qr=0., LF=[-.10, .12, .16], RF=[.10, .12, -.10], ct=0, cs=24); GL2 = mk(hip=[0, -.40, .0], hr=[40, 0, 0], br=[14, 0, 0], cr=[10, 0, 0], hd=[-58, 0, 0], LH=[-.62, 1.40, -.62], RH=[.62, 1.40, -.62], lw=[62, 0, -14], rw=[62, 0, 14], il=0., ir=0., ql=0., qr=0., zl=1.2, zr=1.2, LF=[-.07, .16, -.66], RF=[.07, .16, -.72], lf=[50, 0, 0], rf=[54, 0, 0], le=[-1, .2, 0], re=[1, .2, 0], op=12, ct=-10, cs=14)
GL3 = mk(GL2, hip=[0, -.52, .10], hr=[58, 0, 0], br=[12, 0, 0], cr=[8, 0, 0], hd=[-72, 0, 0], LH=[-.44, 1.24, -.80], RH=[.44, 1.24, -.80], lw=[84, 0, -8], rw=[84, 0, 8], LF=[-.06, .66, -1.22], RF=[.06, .62, -1.28], lf=[78, 0, 0], rf=[80, 0, 0], op=30, ct=6, cs=10)
g_tg = track([(0, B0, None), (.24, GL1, 'ease'), (.46, GL2, 'back'), (.65, GL2, None)]); g_dg = track([(0, GL2, None), (.10, GL3, 'in'), (1.1, GL3, None)])


def tell_glide(p, t, u): on(p, g_tg(t)); p.move('hips', z=.010 * tremble(t, .44, .50, .65, 12))                                           # noqa: E302,E704
def do_glide(p, t, u): on(p, g_dg(t)); k = ramp(t, .05, .15) * (1 - ramp(t, 1.0, 1.1)); p.move('hips', y=.03 * np.sin(t * 17) * k); [p.rot(b + n, 9 * np.sin(t * 31 + q) * k) for b, q in (('coat', 0.), ('doat', -1.3)) for n in 'LR']                                                                           # noqa: E302


f.clip('tell_glide', .65, fn=tell_glide, follow=SW, floor=None); f.clip('do_glide', 1.1, fn=do_glide, events=[(.02, 'step'), (1.0, 'land')], floor=None)

# the suit is empty
D1 = mk(hip=[0, HV + .02, -.05], br=[-8, 0, 0], cr=[-12, 0, 0], hd=[-14, 0, 0], LH=[-.80, 2.62, .10], RH=[.80, 2.62, .10], lw=[-170, 0, -20], rw=[-170, 0, 20], il=0., ir=0., ql=0., qr=0., op=88, fl=4, ho=1., mi=[0, .1, .34], le=[-1, -.6, 0], re=[1, -.6, 0]); D2 = mk(D1, ho=0., op=20, mi=[0, -.9, -.05], hd=[4, 0, 0], cr=[0, 0, 0], br=[0, 0, 0], LH=[-.86, 1.96, .0], RH=[.86, 1.96, .0], lw=[0, 0, -100], rw=[0, 0, 100]); D3 = mk(D2, op=0., mi=[0, -2.2, -.05], LH=[-.94, 1.70, 0], RH=[.94, 1.84, 0], LF=[-.26, .12, 0], RF=[.24, .12, 0], lf=[0, -40, 0], rf=[0, 40, 0], hd=[0, 0, 12], cs=20)
g_di = track([(0, B0, None), (.14, D1, 'back'), (.36, D1, None), (.52, D2, 'in'), (.68, D3, 'ease'), (1.4, D3, None)])


def die(p, t, u):
    on(p, g_di(t)); k = ramp(t, .44, .74); a = key(t, (.62, 0), (.84, -34, 'in'), (1.0, -58), (1.20, -90, 'in')); w = bump(t, .66, 1.20); p.rot('root', a, 14 * w, 9 * np.sin((t - .66) * 11) * w); q = 1 - .86 * k; p.size('hips', 1 + .06 * k, 1, q); p.size('mic', *[max(1 - ramp(t, .40, .56), .001)] * 3); p.move('root', y=.06 * ramp(t, .7, 1.2)); [p.size('foot' + n, 1, 1, 1 - .5 * k) for n in 'LR']


f.clip('die', 1.4, fn=die, events=[(.14, 'toot'), (1.18, 'land')], follow=[(['tie', 'tie1'], 2.4, .24, .9)])

f.hit('head', 'sphere', .36, (0, .36, .03), 'weak', 'open'); f.hit('chest', 'box', (.74, .62, .36), (0, .12, .03)); f.hit('body', 'box', (.56, .72, .44), (0, -.14, -.02)); f.hit('legL', 'capsule', (.14, .85), (0, -.36, .0)); f.hit('legR', 'capsule', (.14, .85), (0, -.36, .0)); f.hit('shinL', 'capsule', (.14, .85), (0, -.40, .02)); f.hit('shinR', 'capsule', (.14, .85), (0, -.40, .02)); f.hit('coatL', 'capsule', (.16, .8), (-.04, -.40, -.06))
f.point('mouth', 'mic', tuple(C + V3(0, 0, .5) * K), model=True); f.point('hand', 'jdxR', tuple(hp(.36, .042) * V3(-1, 1, 1)), model=True); f.point('head', 'head', tuple(C), model=True)

if __name__ == '__main__': f.main()

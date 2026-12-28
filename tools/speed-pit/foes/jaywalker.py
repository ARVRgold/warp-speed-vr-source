"""JAYWALKER: a blue jay who has wings and walks everywhere, eyes shut, headphones on, straight through your line of fire. High-top sneakers two sizes too big, a cassette player on his belt, a crest like a quiff.
He struts one step per beat at 120. The two glowing ear cups are what you hit; he never hears it coming."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))                                                    # noqa: E401,E702
from _f9 import *                                                                                                                 # noqa: F401,F403

f = Foe('jaywalker', 'JAYWALKER', 'He has two wings and one opinion about traffic.', floor=FLOOR, size=1.6, radius=.34, height=1.66, tex=1024, pen=.0078, accent='#2f8dff', stats=dict(hp=90, speed=1.6), stride=1.0, aim='', outline=.85, pitch=6)
manyhits(); f.bone('root', None, (0, 0, 0)); f.bone('hips', 'root', (0, .74, 0)); f.bone('body', 'hips', (0, .80, 0)); f.bone('head', 'body', (0, 1.15, .03)); f.bone('jaw', 'head', (0, 1.255, .17)); f.bone('crest', 'head', (0, 1.43, .05)); f.bone('crest1', 'crest', (0, 1.55, -.04)); f.bone('tail', 'body', (0, .80, -.22)); f.bone('tail1', 'tail', (0, .74, -.46)); f.bone('deck', 'hips', (.20, .74, .13)); f.bone('cord', 'body', (.23, .98, .14))
for s, q in ((-1, 'L'), (1, 'R')):
    f.bone('arm' + q, 'body', (s * .235, 1.04, .0)); f.bone('fore' + q, 'arm' + q, (s * .385, .87, -.02)); f.bone('hand' + q, 'fore' + q, (s * .425, .68, .06)); f.bone('leg' + q, 'hips', (s * .115, .70, 0)); f.bone('shin' + q, 'leg' + q, (s * .130, .425, .10)); f.bone('foot' + q, 'shin' + q, (s * .125, .155, -.01))

# ---- an egg with a chest, a head without a neck
S = Sculpt(res=.0125, zone='blue', bone='body'); S.add(ell((0, .885, -.01), (.245, .235, .240))).add(ell((0, 1.02, .045), (.215, .185, .185)), .07).add(ell((0, .80, -.16), (.13, .10, .13), (24, 0, 0)), .06).add(cone((0, 1.10, .04), (0, 1.20, .04), .17, .165), .05, 'blue', 'head')
S.add(ell((0, 1.305, .035), (.198, .178, .192)), .03, 'blue', 'head').pair(ell((-.088, 1.235, .135), (.098, .078, .080)), .035, 'cheek', 'head').pair(ell((-.085, 1.415, .150), (.082, .026, .050), (10, 0, 8)), .022, 'dark', 'head')
f.sculpt('body', S, tris=1400, weights=Soft(.07))
f.eye('eyeL', (-.082, 1.332, .172), .066, 'head', deg=(-4, -16, 0), flat=.9, iris='#ffb21a', pupil=.46, irisr=.74, white='#fff8e6', lid='#6fc0ff', lidopen=14, lidtilt=-4, glow=.35, n=12); f.get('eyeL').contact = 0; f.coats_['lidL'].shine = 0; f.coats_['lidL'].glow = .22; f.coats_['lidL'].ao = 0; f.coats_['lidL'].dots = .25; f.coats_['lidL'].solid = 0; f.coats_['lidL'].line = 0; f.coats_['lidL'].crease = 0; f.coats_['lidL'].shade = rgb('#3a5ad8')
f.add('beak', merge(horn((0, 1.300, .185), (0, 1.262, .430), .062, (0, .034, 0), 8, 6, .82), globe((-.024, 1.325, .235), (.014, .009, .016), 6, 4).zoned('dark'), globe((.024, 1.325, .235), (.014, .009, .016), 6, 4).zoned('dark')), 'beak', 'head', line=.9, contact=.5); f.add('under', horn((0, 1.262, .185), (0, 1.236, .372), .044, (0, .004, 0), 7, 4, .85), 'beak2', 'jaw', line=.8, contact=.5)
f.add('crest', merge(*[horn(b, t, r, (0, .06, .01), 7, 6, .7, up=(1, 0, 0)) for b, t, r in (((0, 1.43, .100), (.015, 1.680, -.020), .066), ((-.045, 1.43, .050), (-.125, 1.640, -.110), .056), ((.045, 1.42, .030), (.120, 1.600, -.150), .054), ((0, 1.40, -.055), (-.01, 1.540, -.285), .058))]), 'crest', Chain(['crest', 'crest1'], (0, 1.66, -.16)), line=1., contact=.6, wobble=lambda V: .5 * ss(1.48, 1.64, V[:, 1]))

# ---- headphones: the only thing about him that listens
C = V3(-.205, 1.300, .010); D = V3(-1, .02, .10); D /= np.linalg.norm(D); f.add('cupL', turned([(0, -.030), (.098, -.030), (.112, -.012), (.112, .024), (.094, .042), (0, .042)], 18, at=C, R=look(D)), 'mint', 'head', line=.9, contact=.5); f.add('padL', turned([(0, .036), (.080, .036), (.086, .048), (.070, .066), (.030, .074), (0, .076)], 16, at=C, R=look(D)), 'hot', 'head', line=.6, contact=.2)
f.mirror('cupL', 'padL'); f.add('band', pipe([(-.232, 1.36, .008), (-.225, 1.47, -.004), (-.13, 1.545, -.012), (0, 1.565, -.016), (.13, 1.545, -.012), (.225, 1.47, -.004), (.232, 1.36, .008)], [.018, .020, .024, .026, .024, .020, .018], 6, 13, flat=1.7, up=(0, 0, 1), cap='flat'), 'mint', 'head', line=.9, contact=.4)
f.add('cable', pipe([(.250, 1.21, .03), (.285, 1.10, .10), (.250, .98, .175), (.262, .86, .185), (.232, .77, .18)],   .0085, 4, 11, cap='flat'), 'mint', Chain(['head', 'cord', 'deck'], (.22, .74, .17), .8), line=.5, contact=.2, wobble=.4)
f.add('deck', merge(rounded((.150, .105, .055), .014, (0, 34, -6), (.205, .735, .160)), rounded((.105, .050, .02), .006, (0, 34, -6), (.222, .742, .184)).zoned('window'), *[turned([(0, 0), (.012, 0), (.010, .012), (0, .014)], 7, at=(.222 + dx, .790, .148 - dx * .6), axis=(0, 1, 0)).zoned('beak') for dx in (-.045, -.015, .015)]), 'deck', 'deck', line=.8, contact=.5)
f.add('belt', ring((0, .765, -.005), .222, .021, 18, 5, (3, 0, 0), sq=.6), 'dark', 'hips', line=.7, contact=.6)

# ---- wings used as arms: a sleeve of feathers, a hand of three
f.add('armL', pipe([(-.185, 1.05, .0), (-.275, 1.00, -.01), (-.375, .87, -.02), (-.405, .77, .02), (-.425, .67, .06)], [.075, .078, .062, .056, .050], 8, 9, flat=.8, up=(0, 0, 1)), 'wing', Chain(['armL', 'foreL', 'handL'], (-.43, .55, .10), .8), line=1., contact=.6)
f.add('featL', merge(*[horn((-.360 - .012 * k, .90 - .075 * k, -.035 + .022 * k), (-.360 - .020 * k, .755 - .080 * k, -.180 + .012 * k), .042, (0, -.02, 0), 6, 4, .45, up=(1, 0, 0)) for k in range(3)]), 'tip', Chain(['armL', 'foreL', 'handL'], (-.43, .55, .10), .8), line=.8, contact=.4, wobble=.3)
f.add('handL', merge(*[pipe([(-.426, .700, .060 + .020 * (k - 1)), (-.446, .610, .076 + .042 * (k - 1)), (-.430 + .012 * abs(k - 1), .520 + .020 * abs(k - 1), .096 + .058 * (k - 1))], [.034, .036, .022], 6, 5, flat=.75, up=(1, 0, 0)) for k in range(3)], pipe([(-.415, .675, .080), (-.375, .630, .125), (-.352, .592, .150)], [.026, .026, .017], 6, 4)), 'tip', 'handL', line=.9, contact=.4); f.mirror('armL', 'featL', 'handL')
f.add('tail', plate([(-.050, 0), (-.085, .20), (-.110, .40), (-.075, .445), (-.040, .420), (-.030, .475), (.030, .475), (.040, .420), (.075, .445), (.110, .40), (.085, .20), (.050, 0)], .030, .010, at=(0, .820, -.200), deg=(-104, 0, 0), rings=3), 'wing', Chain(['tail', 'tail1'], (0, .69, -.66)), line=1., contact=.5, wobble=lambda V: .3 * ss(-.4, -.65, V[:, 2]))

# ---- legs like pencils, sneakers like boats
f.add('legL', pipe([(-.112, .745, 0), (-.128, .56, .055), (-.130, .425, .10), (-.128, .29, .045), (-.125, .165, -.01)], [.060, .036, .034, .029, .030], 7, 10), 'leg', Chain(['legL', 'shinL', 'footL'], (-.125, .02, 0), .5), line=.9, contact=.5)
B = Sculpt(res=.0085, zone='shoe', bone='footL'); B.add(ell((-.135, .088, .100), (.092, .066, .165))).add(cone((-.130, .110, -.030), (-.126, .225, -.012), .073, .070), .035).keep(plane((0, -1, 0), -.040), .01).cut(cyl((-.126, .262, -.010), .050, .07, .01), .01, 'inn'); B.add(ell((-.137, .082, .205), (.085, .052, .072)), .008, 'cap'); f.sculpt('shoeL', B, tris=410, weights='footL', contact=.6, dens=1.15)
SO = lambda k, y0, y1, z: plate([(np.sin(a) * .100 * k * (1 + .10 * np.cos(a)), np.cos(a) * .200 * k) for a in np.arange(22) / 22 * TAU], y1 - y0, .010, at=(-.136, (y0 + y1) / 2, .082), deg=(90, 0, 0))                                                            # noqa: E731
f.add('soleL', SO(1., .004, .052, 0), 'sole', 'footL', line=.9, contact=.4); f.add('laceL', same([pipe([(-.196 + .004 * k, .118 + .030 * k, .098 - .040 * k), (-.134, .146 + .032 * k, .118 - .040 * k), (-.072 - .004 * k, .118 + .030 * k, .098 - .040 * k)], .0095, 5, 5) for k in range(3)]), 'mint', 'footL', line=.5, contact=.4); f.mirror('legL', 'shoeL', 'soleL', 'laceL')

N0 = dict(grime=0, scuff=0); f.coat('blue', '#2f86ff', shade='#2a2aa8', hi='#bfe4ff', shine=.05, dots=.85, glow=.10, **N0); f.coat('cheek', '#fff4e0', shade='#a89ae8', hi='#ffffff', glow=.15, **N0); f.coat('crest', '#1f5cf0', shade='#24188a', hi='#8fd0ff', glow=.12, **N0); f.coat('dark', '#2c1c72', shade='#160a40', hi='#7a6ae0', **N0)
f.coat('wing', '#3f9cff', shade='#2a2ab0', hi='#d0f0ff', glow=.10, **N0); f.coat('tip', '#fff4e0', shade='#9a90e8', glow=.15, **N0); f.coat('beak', '#ff9a3a', shade='#a83a5a', hi='#ffe6b0', shine=.3, glow=.15, **N0); f.coat('beak2', '#ff7a4a', shade='#9a2a5a', shine=.2, **N0); f.coat('leg', '#ff9a3a', shade='#a83a5a', hi='#ffe0a0', glow=.1, **N0)
f.coat('mint', '#4affc0', shade='#149a9a', hi='#e8fff4', shine=.35, glow=.25, **N0); pink(f, 'hot'); f.coat('deck', '#ff7a2a', shade='#9a2a4a', hi='#ffd8a0', shine=.2, **N0); f.coat('window', '#241a5a', shade='#120a38', hi='#8fe0ff', shine=.6, glow=.2, **N0); f.coat('shoe', '#ff5a2a', shade='#9a1a4a', hi='#ffd0a0', shine=.08, glow=.12, grime=.1, scuff=0); f.coat('cap', '#fff6e4', shade='#a89ad8', glow=.15, grime=.05, scuff=0); f.coat('sole', '#fff6e4', shade='#a89ad8', glow=.15, grime=.15, scuff=0); f.coat('inn', '#2c1c72', shade='#160a40', light=0, **N0)


@f.under
def pattern(t):
    P = t.P; X = np.abs(P[:, 0]); b = t.at('blue'); w = .012 * np.sin(np.arctan2(P[:, 0], P[:, 2]) * 11)
    front = np.hypot(P[:, 0] / .185, (P[:, 1] - .90) / .185); t.fill(b * (P[:, 2] > .02) * t.edge((front - 1) * .18 + w * .6), '#fff4e0')                                                            # belly
    y0 = 1.112 + .10 * np.minimum(X / .22, 1.2) ** 2 * (P[:, 2] > -.02) + .02; t.fill(b * t.line(P[:, 1] - y0 - w * .5, .024) * (P[:, 1] < 1.30), '#2c1c72')                                                                                        # the collar of a jay
    m = t.at('wing'); s = np.where(P[:, 2] < -.18, -P[:, 2] * 1.0, 1.2 - P[:, 1]); on = np.where(P[:, 2] < -.18, 1., (P[:, 1] < .97) * 1.)
    t.fill(m * on * t.bands(s, .075, .30), '#241a7a'); T_ = m * (P[:, 2] < -.18); t.fill(T_ * t.edge(-.600 - P[:, 2] * -1. * -1.) * 0, '#fff4e0'); t.fill(T_ * ss(-.60, -.625, P[:, 2]), '#fff4e0'); t.fill(m * (P[:, 2] > -.18) * t.line(P[:, 1] - .985 - .3 * (P[:, 2] + .02) ** 2, .016), '#fff4e0')
    k = t.at('leg'); t.fill(k * t.bands(P[:, 1], .055, .16), '#d85a4a'); k = t.at('sole'); t.fill(k * t.line(P[:, 1] - .030, .0065), '#ff5a2a'); k = t.at('shoe'); t.fill(k * t.edge(np.abs(P[:, 2] + .085 + .25 * (P[:, 1] - .12)) - .013), '#fff6e4')
    c = t.at('crest'); t.fill(c * ss(1.545, 1.60, P[:, 1] - .10 * P[:, 2]) * .9, '#8fe4ff')


@f.over
def ink(t):
    for q in (-1, 1): t.stroke([(q * .146, 1.300, .226), (q * .118, 1.288, .245), (q * .082, 1.283, .255), (q * .046, 1.288, .250)], .0062, '#2c1c72', on='cheek', depth=.06)
    lids(t, f, color='#6fc0ff')
    for j, y in enumerate((.965, .900, .835)):
        for i in range(-2, 3): a = (i + .5 * (j % 2)) * .36; t.stroke([V3(np.sin(a + d) * .245, y - .018 * np.cos(d * 9), np.cos(a + d) * .245) for d in (-.13, -.06, 0, .06, .13)], .0048, '#b8a4e0', on='blue', depth=.09, taper=(.3, .3))
    for s in (-1, 1):
        for a in (0, 1, 2): t.stroke([(s * .30, 1.30 + .052 * np.cos(q), .02 + .052 * np.sin(q)) for q in np.linspace(a * TAU / 3, a * TAU / 3 + 1.2, 5)], .005, '#fff0fa', on='hot', depth=.06)
    t.stroke([(.190, .742, .212), (.254, .742, .172)], .004, '#4affc0', on='window'); [t.fill(t.at('window') * t.line(np.linalg.norm(t.P - V3(x, .742, z), axis=1) - .014, .0035), '#fff4e0') for x, z in ((.203, .204), (.242, .178))]


# ================================================================================================ moves
FO = [(['crest', 'crest1'], 3.0, .22, .8), (['tail', 'tail1'], 2.2, .28, .7), (['cord'], 3.0, .3, .5)]
HL, HR = [-.425, .66, .10], [.425, .66, .10]
R_ = Puppet(dict(LH=HL, RH=HR, LF=[-.13, .155, 0], RF=[.13, .155, 0], lf=[0, -8, 0], rf=[0, 8, 0], le=[-1, -.2, -.8], re=[1, -.2, -.8], lid=[56.], cr=[0.], look=[0, 0]), knee=(.12, 0, 1), after=lambda p, g, to, Ro: (p.rot('lidL', g['lid'][0]), p.rot('lidR', g['lid'][0]), p.rot('crest', g['cr'][0]), p.rot('eyeL', -g['look'][1], g['look'][0]), p.rot('eyeR', -g['look'][1], g['look'][0])))
mk, on, track = R_.mk, R_.on, R_.track


def groove(p, t, u):                                                                                                              # waiting at no light at all: heel, heel, shoulder, shoulder, two beats
    b = abs(np.sin(TAU * u)); s = wave(u, 1); on(p, mk(hip=[.035 * s, -.045 + .030 * b, 0], hr=[0, 6 * s, -4 * s], br=[-4 + 5 * b, -8 * s, 6 * s], hd=[-8 + 15 * (1 - b), 8 * s, -7 * s], LH=[-.40, .78 + .06 * s, .22], RH=[.40, .78 - .06 * s, .22], lf=[14 * max(s, 0), -10, 0], LF=[-.14, .155 + .05 * max(s, 0), -.01], RF=[.14, .155 + .05 * max(-s, 0), .02], rf=[14 * max(-s, 0), 10, 0], jaw=4 + 9 * (1 - b), cr=-6 * b)); p.squash('body', 1 + .04 * b)


f.clip('idle', 1.0, loop=True, fn=groove, follow=FO)


def strut(p, t, u):                                                                                                               # chest first, a dip on every step, wings snap on two and four
    s, c = np.sin(TAU * (u + .04)), np.cos(TAU * (u + .04)); b = abs(np.sin(TAU * (u - .02))); g = {}
    for q, ph, x in (('L', 0., -1), ('R', .5, 1)):
        z, y, down = stride(u, 1.0, .17, .58, ph); w = (u + ph) % 1.; toe = -24 * bump(w, .88, 1.10) + 34 * bump(w, .46, .82) - 26 * bump(w, 0 - .12, .12); g[q + 'F'] = [x * .085, .155 + y + .02 * bump(w, .46, .66), z + .02]; g[q.lower() + 'f'] = [toe if not down else 0 if w > .06 else toe * (1 - w / .06), x * 10, 0]
    on(p, mk(hip=[.045 * c, -.085 + .045 * b, .0], hr=[0, -13 * s, 5 * c], br=[-10 + 4 * b, 20 * s, -8 * c], hd=[2 - 13 * np.cos(2 * TAU * (u + .02)), -9 * s, 5 * c], LH=[-.36, .80 - .16 * s, .10 - .26 * s], RH=[.36, .80 + .16 * s, .10 + .26 * s], jaw=5 + 5 * np.cos(2 * TAU * u), cr=6 * np.cos(2 * TAU * u), lw=[-30, 0, 20], rw=[-30, 0, -20], **g))


f.clip('strut', 1.0, loop=True, fn=strut, events=[(.02, 'step'), (.52, 'step')], follow=FO); also(f, move='strut')

# the kick: he feels the drop coming, leans back, one boat of a shoe comes up behind him ... and through
B0 = mk(); K1 = mk(hip=[.02, -.03, .04], hr=[16, 0, 0], br=[26, 20, 0], hd=[-34, -14, 8], RF=[.17, .62, -.44], rf=[70, 10, 0], LF=[-.06, .155, .02], LH=[-.52, 1.18, .10], RH=[.52, 1.06, -.20], jaw=22, cr=-20); K2 = mk(hip=[.02, .02, -.02], hr=[-26, 0, 0], br=[-22, -20, 0], hd=[14, 14, -6], RF=[.10, .92, .60], rf=[-64, 6, 0], LF=[-.05, .155, .02], LH=[-.55, 1.20, .16], RH=[.55, .84, -.26], jaw=26, cr=20)
K3 = mk(K2, RF=[.10, 1.02, .50], hip=[.02, .03, -.05], jaw=12); a_, b_ = track([(0, B0, None), (.12, mk(hip=[0, -.08, .02], br=[8, 0, 0], hd=[10, 0, 0], jaw=8), 'ease'), (.34, K1, 'back'), (.55, K1, None)]), track([(0, K1, None), (.09, mk(K1, RF=[.13, .26, .0], rf=[20, 8, 0], hr=[0, 0, 0], br=[4, 0, 0]), 'in'), (.14, K2, 'lin'), (.24, K3, 'out'), (.44, mk(hip=[0, -.10, .02], br=[10, 0, 0], RF=[.13, .20, .14], hd=[8, 0, 0]), 'ease'), (.70, B0, 'back')])


def tell(p, t, u): on(p, a_(t)); q = tremble(t, .30, .36, .55, 7); p.rot('hips', 0, 0, 1.6 * q); p.rot('footR', 6 * q)
f.clip('tell', .55, fn=tell, follow=FO); f.clip('kick', .7, fn=lambda p, t, u: (on(p, b_(t)), p.size('footR', *(1 + .35 * bump(t, .08, .28),) * 3)), events=dict(strike=.14), follow=FO)                   # noqa: E305
f.clip('bump', .6, fn=lambda p, t, u: (on(p, track([(0, B0, None), (.07, mk(hip=[0, -.02, -.09], hr=[-8, 0, 0], br=[-20, 0, 0], hd=[30, 0, 0], LH=[-.58, 1.06, .22], RH=[.58, 1.06, .22], jaw=20, cr=30), 'out'), (.24, mk(hip=[0, -.03, -.03], hd=[-6, 24, 0], cr=-10), 'back'), (.40, mk(hd=[-6, 24, -8], hip=[0, -.03, 0]), None), (.6, B0, 'ease')])(t)), p.squash('head', 1 - .16 * bump(t, .02, .22))), follow=FO)

# flat on his back, feet still walking
F1 = mk(hip=[0, -.10, .10], hr=[30, 0, 0], br=[24, 0, 0], hd=[-30, 0, 0], LH=[-.60, 1.0, .5], RH=[.60, 1.0, .5], LF=[-.13, .30, -.30], RF=[.13, .22, -.22], lf=[60, 0, 0], rf=[60, 0, 0], jaw=26, lid=-10, cr=20); LY = mk(hip=[0, -.555, -.10], hr=[-86, 0, 0], br=[-4, 0, 0], hd=[22, 0, 0], LH=[-.74, .10, -.28], RH=[.74, .10, -.28], LF=[-.15, .52, .42], RF=[.15, .52, .42], lf=[-90, -10, 0], rf=[-90, 10, 0], jaw=18, lid=-12, look=[0, 0], cr=0)
tr = track([(0, B0, None), (.16, mk(hip=[0, .16, -.02], hr=[-40, 0, 0], br=[-10, 0, 0], hd=[10, 0, 0], LF=[-.14, .52, .40], RF=[.14, .60, .44], lf=[-50, 0, 0], rf=[-50, 0, 0], LH=[-.66, 1.3, 0], RH=[.66, 1.3, 0], jaw=28, lid=-14), 'out'), (.40, LY, 'in'), (.48, mk(LY, hip=[0, -.50, -.10], hd=[6, 0, 0]), 'out'), (.56, LY, 'in'), (1.50, LY, None), (1.72, mk(hip=[0, -.34, -.05], hr=[-14, 0, 0], br=[24, 0, 0], hd=[-10, 0, 0], LF=[-.16, .155, .10], RF=[.16, .155, -.12], LH=[-.40, .36, .22], RH=[.40, .36, .22], lid=30), 'ease'), (2.0, B0, 'back')])


def lying(p, t, w): z = wave(t / .5, 1) * w; p.move('footL', 0, 0, 0); [p.rot('leg' + q, s * 24 * z) or p.rot('shin' + q, -s * 10 * z) for q, s in (('L', 1), ('R', -1))]


def tripped(p, t, u):
    v = tr(t); k = ramp(t, .5, .62) * (1 - ramp(t, 1.42, 1.52)); z = wave(t / .5, 1) * k; g = {n: v[R_.C[i]:R_.C[i + 1]].copy() for i, n in enumerate(R_.K)}; g['LF'] = g['LF'] + V3(0, .14 * z, -.16 * z); g['RF'] = g['RF'] + V3(0, -.14 * z, .16 * z); on(p, g); spin_eyes(p, t / 2, 24 * k, 4)
f.clip('tripped', 2.0, fn=tripped, events=dict(land=.40), follow=FO)                                                              # noqa: E305
LK = mk(hip=[0, -.02, 0], hd=[-4, 30, 10], br=[-4, 8, 0], jaw=2, RH=[.34, 1.22, .22], rw=[-120, 0, -30], re=[1, -.8, 0], cr=14)


def look_(p, t, u): on(p, track([(0, B0, None), (.22, LK, 'back'), (.62, LK, None), (.9, B0, 'ease')])(t)); k = ramp(t, .16, .24) * (1 - ramp(t, .60, .70)); p.rot('lidR', -62 * k); p.rot('eyeR', 0, -20 * k); p.move('cupR' if False else 'head', 0, 0, 0)
f.clip('look', .9, fn=look_, follow=FO)                                                                                           # noqa: E305
f.clip('spawn', .8, fn=lambda p, t, u: (on(p, track([(0, mk(hip=[0, 1.2, -.3], LF=[-.14, 1.0, -.2], RF=[.14, 1.25, .1], LH=[-.62, 2.4, 0], RH=[.62, 2.4, 0], hd=[-14, 0, 0], jaw=24), None), (.30, mk(hip=[0, -.02, 0], LF=[-.14, .155, .04], RF=[.14, .155, -.02], LH=[-.62, 1.3, 0], RH=[.62, 1.3, 0], jaw=16), 'in'), (.40, mk(hip=[0, -.26, .02], br=[24, 0, 0], hd=[-6, 0, 0], LH=[-.56, .60, .1], RH=[.56, .60, .1]), 'out'), (.60, mk(hip=[0, .02, 0], br=[-10, 0, 0], hd=[-14, 0, 0], cr=-12), 'back'), (.8, B0, 'ease')])(t))), events=dict(land=.30), follow=FO)
f.clip('hurt', .3, fn=lambda p, t, u: on(p, mk(hip=[0, -.03 * hit(u), -.05 * hit(u)], br=[-16 * hit(u), 8 * hit(u), 0], hd=[24 * hit(u), -14 * hit(u), 10 * hit(u)], LH=lerp(HL, [-.60, .95, .1], hit(u)), RH=lerp(HR, [.60, .95, .1], hit(u)), jaw=24 * hit(u), lid=56 - 54 * hit(u), cr=26 * hit(u))))


def stun(p, t, u): a = TAU * u; on(p, mk(hip=[.04 * np.sin(a), -.09, .02 * np.cos(a)], hr=[0, 0, 5 * np.sin(a)], br=[8 + 5 * np.cos(a), 0, 9 * np.sin(a)], hd=[10 * np.cos(a), 0, 15 * np.sin(a + .7)], LF=[-.20, .155, .06], RF=[.20, .155, -.04], LH=[-.44, .56, .16], RH=[.44, .56, .16], jaw=18, lid=0)); spin_eyes(p, u, 26, 2)
f.clip('stun', 1.4, loop=True, fn=stun, follow=FO)                                                                                # noqa: E305


def taunt(p, t, u):                                                                                                               # snaps, spins once on one heel, points at nobody
    k = ramp(t, .25, .85); PO = mk(hip=[.04, -.05, 0], hr=[0, 0, -6], br=[-10, 14, 6], hd=[-16, 10, 8], RH=[.56, 1.52, .22], rw=[-170, 0, 0], re=[1, -.6, 0], LH=[-.32, .84, -.02], LF=[-.17, .155, .10], RF=[.15, .155, -.04], jaw=18, cr=-14); on(p, track([(0, B0, None), (.22, mk(hip=[0, -.12, 0], br=[10, -24, 0], LH=[-.30, .92, .28], RH=[.30, .92, .28]), 'ease'), (.55, mk(hip=[0, .02, 0], LH=[-.24, 1.0, .26], RH=[.24, 1.0, .26], RF=[.10, .30, .10]), 'ease'), (.88, PO, 'back'), (1.10, PO, None), (1.3, B0, 'ease')])(t)); p.rot('root', 0, 360 * (3 * k * k - 2 * k ** 3))
f.clip('taunt', 1.3, fn=taunt, follow=FO)                                                                                         # noqa: E305


def die(p, t, u):                                                                                                                 # does not notice that either: three more steps lying down
    v = track([(0, B0, None), (.14, F1, 'out'), (.42, mk(hip=[0, -.58, .06], hr=[88, 0, 0], br=[4, 0, 0], hd=[-8, 26, 0], LH=[-.66, .08, .5], RH=[.66, .08, .5], LF=[-.14, .10, -.62], RF=[.14, .10, -.62], lf=[80, 0, 0], rf=[80, 0, 0], jaw=20, lid=40), 'in')])(t); g = {n: v[R_.C[i]:R_.C[i + 1]].copy() for i, n in enumerate(R_.K)}; k = ramp(t, .46, .55) * (1 - ramp(t, .95, 1.15)); z = wave(t / .4, 1) * k; g['LF'] = g['LF'] + V3(0, .13 * max(z, 0), .10 * z); g['RF'] = g['RF'] + V3(0, .13 * max(-z, 0), -.10 * z); on(p, g)
f.clip('die', 1.3, fn=die, events=dict(land=.42), follow=FO[:2])                                                                  # noqa: E305

f.hit('head', 'sphere', .15, (-.235, .150, -.02), 'weak'); f.hit('head', 'sphere', .15, (.235, .150, -.02), 'weak'); f.hit('head', 'sphere', .22, (0, .17, .02)); f.hit('body', 'sphere', .29, (0, .12, 0)); f.hit('hips', 'box', (.36, .5, .32), (0, -.26, .04)); f.hit('footL', 'box', (.26, .28, .44), (0, -.04, .09)); f.hit('footR', 'box', (.26, .28, .44), (0, -.04, .09)); f.hit('tail', 'box', (.24, .16, .50), (0, -.05, -.20))
[f.hit('hand' + q, 'sphere', .15, (0, -.05, .04)) or f.hit('fore' + q, 'sphere', .13, (0, 0, 0)) for q in 'LR']; f.point('mouth', 'head', (0, 1.27, .42), model=True); f.point('foot', 'footR', (.135, .09, .24), model=True); f.point('head', 'head', (0, 1.30, .03), model=True)
if __name__ == '__main__': f.main()

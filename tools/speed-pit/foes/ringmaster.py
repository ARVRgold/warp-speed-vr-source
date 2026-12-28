"""RINGMASTER, mini boss of floor 6: a gas giant in a red tail coat. Three rings hold his trousers up, and he throws them at you, one after the other. Float through a ring and it flies back at him.
When all three are out the trousers are down, the hat is all he has left, and it is not a big hat."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))                                                    # noqa: E401,E702
from _f6 import *                                                                                                                 # noqa: F401,F403

f = Foe('ringmaster', 'RINGMASTER', 'Three rings, no safety net.', floor=FLOOR, size=5.0, radius=1.7, height=5.0, tex=2048, pen=.0135, accent='#ff3a2a', stats=dict(hp=2800, speed=1.0), stride=3., aim='body', aimLimit=(30, 14), outline=1.8, pitch=5, ground=False); manyhits()
C = V3(0, .22, 0); R0 = 1.22; W = V3(0, -.34, 0)                                                                                  # planet, and the middle of the rings
f.bone('root', None, (0, 0, 0)); f.bone('hips', 'root', (0, -.75, 0)); f.bone('body', 'hips', C); f.bone('jaw', 'body', (0, .06, .74)); f.bone('hat', 'body', (.06, 1.33, -.04)); f.bone('belt', 'body', W); f.bone('pants', 'hips', (0, -.75, 0))
for i in (1, 2, 3): f.bone('ring%d' % i, 'belt', W); f.bone('moon%d' % i, 'body', (0, 1.95, 0))
SL, EL, HL = V3(-1.10, .62, -.02), V3(-1.62, .10, .02), V3(-1.66, .16, .78)
for s, q in ((-1, 'L'), (1, 'R')):
    m = V3(-s, 1, 1); f.bone('arm' + q, 'body', SL * m); f.bone('fore' + q, 'arm' + q, EL * m); f.bone('must' + q, 'body', (s * .10, .345, 1.27)); f.bone('brow' + q, 'body', (s * .36, .98, .98)); f.bone('tail' + q, 'body', (s * .42, -.36, -.98))
    f.bone('leg' + q, 'hips', (s * .42, -.80, 0)); f.bone('shin' + q, 'leg' + q, (s * .46, -1.42, .06)); f.bone('foot' + q, 'shin' + q, (s * .46, -2.08, .0))

# ---- the planet: all face
S = Sculpt(res=.034, zone='skin', bone='body'); S.add(ell(C, (R0 * 1.02, R0, R0 * .98)))
S.pair(ell((-.42, .30, .86), (.34, .26, .34)), .12, 'skin', 'body').add(ell((0, -.02, .82), (.46, .24, .36)), .12, 'skin', 'jaw').add(cone((0, .52, 1.10), (0, .43, 1.36), .13, .20), .09, 'nose', 'body').add(tube([(-.70, .92, .82), (-.40, 1.02, 1.0), (0, .93, 1.10), (.40, 1.02, 1.0), (.70, .92, .82)], [.05, .12, .10, .12, .05], 12), .10, 'skin', 'body')
S.cut(tube([(-.42, .19, 1.10), (-.20, .115, 1.18), (0, .10, 1.20), (.20, .115, 1.18), (.42, .19, 1.10)], [.03, .095, .115, .095, .03], 14), .02, 'maw', 'body')
f.sculpt('planet', S, tris=1620, weights=Soft(.12), dens=1.15)
f.add('teeth', teeth([(-.30, .225, 1.055), (-.15, .19, 1.13), (0, .18, 1.15), (.15, .19, 1.13), (.30, .225, 1.055)], 6, .105, (0, -1, .1), .062, jitter=.08, sharp=False, k=5, shrink=.3), 'tooth', 'body', line=.6, contact=.3); f.add('goldtooth', rounded((.092, .118, .06), .02, at=(.152, .150, 1.165)), 'gold', 'body', line=.6, contact=.2); f.add('tongue', globe((0, .02, 1.0), (.21, .06, .20), 11, 6, (8, 0, 0)), 'tongue', 'jaw', line=.6, contact=.2)
f.eye('eyeL', (-.37, .665, .985), .245, 'body', deg=(-6, -10, 0), iris='#2ad8e0', pupil=.34, irisr=.60, lid='#ff9a4a', lidopen=30, lidtilt=16, glow=.7, n=11, dens=1.4, flat=.86); deepen(f, 1.04, 'lidL')
f.add('mono', turned([(.235, 0), (.250, .055), (.295, .062), (.305, .0), (.290, -.05), (.240, -.05), (.235, 0)], 15, at=(.385, .665, 1.150), axis=(.17, .06, 1)), 'gold', 'body', contact=.3, line=.8); f.add('chain', pipe([(.66, .60, 1.08), (.86, .22, 1.06), (.98, -.05, .92), (.96, -.20, .78)], .020, 4, 7), 'gold', 'body', contact=.2, line=.7)
f.add('browL', pipe([(-.76, 1.18, .74), (-.56, 1.13, .95), (-.34, 1.02, 1.09), (-.13, .885, 1.17)], [.020, .075, .080, .035], 6, 6, flat=.8), 'hair', 'browL', contact=0); f.mirror('browL')
# a mustache one could hang a coat on
f.add('mustL', pipe([(-.02, .345, 1.36), (-.26, .275, 1.375), (-.55, .235, 1.27), (-.86, .32, 1.12), (-1.04, .55, 1.04), (-.98, .77, 1.04), (-.80, .80, 1.10), (-.76, .67, 1.14), (-.86, .62, 1.13)], [.070, .125, .118, .085, .062, .048, .038, .030, .020], 7, 17), 'hair', 'mustL', contact=.4, line=.9); f.mirror('mustL')
f.add('beard', pipe([(0, -.13, 1.08), (0, -.24, 1.20), (.01, -.36, 1.23), (.04, -.45, 1.17), (.08, -.44, 1.10)], [.085, .100, .070, .042, .018], 6, 7), 'hair', 'jaw', contact=.4, line=.8)
f.add('tuft', merge(*[pipe([(x, 1.36, .0), (x * 1.4, 1.52, .03), (x * 1.4 + .10, 1.63, .06), (x * 1.4 + .16, 1.56, .08)], [.034, .030, .024, .010], 4, 5) for x in (-.10, 0, .10)]), 'hair', 'body', contact=.3, line=.6)

# ---- the coat
dr = lambda a, y, k=1.: (lambda r: np.stack([np.sin(a) * r * k * 1.02, y, np.cos(a) * r * k * .98], -1))(np.sqrt(np.maximum(R0 ** 2 - (y - C[1]) ** 2, .05)))     # noqa: E731
A0 = np.radians(64)                                                                                                              # where the front edge runs


def shell(u, v): y = -.42 + 1.34 * v; a = np.pi + (2 * u - 1) * (np.pi - A0 - .16 * np.sin(np.pi * v) + .22 * v); return dr(a, y, 1.075 + .05 * (1 - v) ** 3 + .010 * np.sin(u * 40) * (1 - v))      # noqa: E302,E704
f.add('coat', sheet(shell, 20, 5, .06, zones=('red', 'lining')), 'red', 'body', contact=.35, line=1.); E0 = np.array([shell(np.zeros(1), np.array([v]))[0] for v in np.linspace(0, 1, 9)])       # noqa: E305
if E0[0, 0] > 0: E0 = E0 * (-1, 1, 1)
f.add('trimL', pipe(E0 * 1.012, .045, 5, 9, flat=1.3), 'gold', 'body', contact=.3, line=.8); f.mirror('trimL')


def collar(u, v): a = np.pi + (2 * u - 1) * (np.pi - A0 + .06); w = abs(2 * u - 1); r = dr(a, .90 + 0 * a, 1.07); h = .52 - .20 * w ** 3; return r + np.stack([np.sin(a) * .22 * v, h * v, np.cos(a) * .22 * v], -1)      # noqa: E302,E704
f.add('collar', sheet(collar, 17, 2, .05, zones=('red', 'gold')), 'red', 'body', contact=.35, line=1.)                          # noqa: E305
def lapel(u, v): i = v * (len(E0) - 1); e = np.stack([np.interp(i, np.arange(len(E0)), E0[:, k]) for k in range(3)], -1); w = .27 * np.sin(np.pi * np.clip(v, .02, 1) ** .8) ** .7 * u; d = np.stack([-np.ones_like(u) * .92, 0 * u, -.30 + 0 * u], -1); return e * 1.02 + d * w[..., None] + np.stack([0 * u, 0 * u, .07 * np.sin(np.pi * u)], -1)      # noqa: E302,E704
f.add('lapelL', sheet(lapel, 2, 7, .045), 'satin', 'body', contact=0, line=.9); f.mirror('lapelL')                                 # noqa: E305
f.add('buttons', same([turned([(0, 0), (.085, 0), (.095, .025), (.060, .050), (0, .040)], 8, at=dr(np.array(s * (A0 - .30)), np.array(y), 1.03), axis=dr(np.array(s * (A0 - .30)), np.array(y)) - C) for s in (-1, 1) for y in (-.05, -.25)]), 'gold', 'body', contact=.4, line=.8)
f.add('cord', pipe([dr(np.array(a), np.array(-.16 - .10 * np.cos(a * 1.6)), 1.055) for a in np.linspace(-A0 + .3, A0 - .3, 9)], .028, 4, 9), 'gold', 'body', contact=.4, line=.7)


def tail(u, v): x = -.05 - .72 * u * (1 + .25 * v); z = -np.sqrt(np.maximum(1.17 ** 2 - (x * .9) ** 2, .1)) - .16 * v - .12 * v * v + .05 * np.sin(u * 9) * v; cut = .55 * u ** 2; return np.stack([x, -.36 - (1.62 - cut) * v, z], -1)      # noqa: E302,E704
f.add('tailL', sheet(tail, 4, 6, .05, zones=('lining', 'red')), 'red', Chain(['body', 'tailL'], (-.45, -1.2, -1.25), .6), contact=.3, line=1.); f.mirror('tailL')                                     # noqa: E305

# ---- sleeves, epaulettes, hands
SM = (SL + EL) / 2; f.add('sleeveL', pipe([SL + (.18, .02, 0), SL, SM + (-.05, .03, -.02), EL + (-.03, -.03, -.03), (EL + HL) / 2 + (-.01, 0, 0), HL + (0, 0, -.10)], [.25, .28, .24, .215, .205, .235], 9, 11, cap='flat'), 'red', Chain(['armL', 'foreL'], tuple(HL), .8), contact=.4, line=1., wobble=.12)
f.add('cuffL', turned([(.16, 0), (.265, -.02), (.285, .02), (.275, .22), (.245, .24), (.16, .22)], 12, at=HL + (0, 0, -.24), axis=(0, 0, 1)), 'gold', 'foreL', contact=.3, line=.9); f.add('ruffL', turned([(.12, 0), (.24, .02), (.26, .06), (.20, .09), (.12, .08)], 12, at=HL + (0, 0, -.03), axis=(0, 0, 1), shape=lambda a, y: 1 + .09 * np.sin(a * 7)), 'white', 'handL', contact=.3, line=.8); f.mirror('sleeveL', 'cuffL', 'ruffL')
hand5(f, HL, .86, 'white', n=3, sides=6, rows=6, tris=170, fat=1.25, simple=True)
f.add('epauL', turned([(0, .10), (.24, .07), (.315, .0), (.300, -.03), (0, -.03)], 12, at=SL + (-.06, .23, .0), axis=(-.35, 1, 0)), 'gold', 'armL', contact=.4, line=.9); f.add('fringeL', same([horn(SL + (-.06, .23, 0) + V3(-.29 * np.cos(a) - .02, -.06 + .10 * np.cos(a) - .05, .30 * np.sin(a)), SL + (-.06, .23, 0) + V3(-.36 * np.cos(a) - .05, -.36 + .04 * np.cos(a), .36 * np.sin(a)), .070, (0, 0, 0), 4, 3) for a in np.radians(np.linspace(-110, 110, 8))]), 'gold', 'armL', contact=.2, line=.6); f.mirror('epauL', 'fringeL')

# ---- the hat
HM = lambda m: m.at(deg=(-4, 0, -9)).at((.06, 1.30, -.04))                                                                       # noqa: E731
f.add('hat', HM(turned([(0, .10), (.60, .08), (.92, .02), (1.04, .10), (1.00, .15), (.68, .135), (.60, .30), (.575, .62), (.615, 1.00), (.660, 1.20), (.60, 1.235), (0, 1.22)], 19, shape=lambda a, y: 1 + .05 * np.cos(2 * a) * (y < .2))), 'hat', 'hat', contact=.4, line=1.)
f.add('band', HM(turned([(.60, .16), (.655, .17), (.635, .40), (.585, .41)], 19)), 'gold', 'hat', contact=.3, line=.8)
f.add('badge', HM(globe((0, .30, .635), (.13, .13, .10), 10, 6)), 'badge', 'hat', contact=.3, line=.8); f.add('badger', HM(ring((0, .30, .66), .215, .030, 13, 4, (72, 0, 18))), 'hot', 'hat', contact=0, line=.6)
f.add('plume', HM(merge(*[flame((-.60, .30, .05 * i), (-.98 - .10 * i, 1.05 + .16 * i, -.20 + .16 * i), .13, (-.16, -.02, 0), 5, 6, .45) for i in (0, 1, 2)])), 'plume', 'hat', contact=.3, line=.8)

# ---- the rings: number one is the widest, he throws it first
RINGS = ((2.10, .185, ('#ff5a2a', '#ffe08a')), (1.72, .150, ('#ffc42a', '#ff5aa8')), (1.38, .140, ('#ff4a8a', '#fff0b0')))
TR = rot((9, 0, -7))
for i, (R, w, _) in enumerate(RINGS): f.add('ring%d' % (i + 1), same([(lambda m: m.at(R=TR).at(W))(pipe([(np.sin(b) * R, 0, np.cos(b) * R) for b in np.linspace(a - .010, a + TAU / 5 + .010, 7)], .040, 6, 7, cap='flat', up=(0, 1, 0), flat=w / .040)) for a in np.arange(5) / 5 * TAU]), 'rg%d' % (i + 1), 'ring%d' % (i + 1), contact=0, line=.8)

# ---- under the trousers
S = Sculpt(res=.036, zone='dots', bone='hips'); S.add(ell((0, -.62, 0), (.99, .44, .95))).pair(cone((-.42, -.80, 0), (-.46, -1.22, .02), .40, .33), .10, 'dots', 'legL').cut(plane((0, 1, 0), -.42), 0.) if False else S.add(ell((0, -.60, 0), (1.0, .46, .96))).pair(cone((-.42, -.78, 0), (-.46, -1.20, .02), .41, .34), .10, 'dots', 'legL')
f.sculpt('undies', S, tris=440, weights=Soft(.14), contact=.4); f.add('frillL', turned([(.24, .06), (.335, .05), (.350, -.05), (.32, -.08), (.24, -.04)], 13, at=(-.462, -1.22, .02), shape=lambda a, y: 1 + .05 * np.sin(a * 6) * (y < 0)), 'white', 'legL', contact=.4, line=.8); f.mirror('frillL')
f.add('shinL', pipe([(-.46, -1.10, .02), (-.46, -1.42, .05), (-.46, -1.80, .02)], [.23, .185, .17], 8, 5, cap='flat'), 'skin', Chain(['legL', 'shinL'], (-.46, -2., 0), .6), contact=.4); f.mirror('shinL')
f.add('bootL', turned([(.12, -2.13), (.215, -2.12), (.215, -1.95), (.225, -1.75), (.275, -1.47), (.300, -1.42), (.270, -1.40), (.12, -1.42)], 11, at=(-.46, 0, .01)), 'boot', lambda V: (lambda k: dict(footL=1 - k, shinL=k))(ss(-2.02, -1.80, V[:, 1])), contact=.4, line=.9); f.add('topL', turned([(.24, 0), (.315, .0), (.325, .10), (.24, .10)], 11, at=(-.46, -1.50, .01)), 'gold', 'shinL', contact=.4, line=.8)
B = Sculpt(res=.026, zone='boot', bone='footL'); B.add(ell((-.46, -2.17, -.02), (.21, .15, .25))).add(ell((-.47, -2.20, .30), (.20, .13, .27)), .07).add(cone((-.47, -2.16, .44), (-.47, -2.02, .66), .10, .045), .06).keep(plane((0, -1, 0), 2.30), .01); f.sculpt('shoeL', B, tris=210, weights='footL', contact=.3); f.add('soleL', plate([(-.19, -.20), (.0, -.26), (.19, -.20), (.18, .10), (.21, .36), (.12, .54), (-.12, .54), (-.21, .36), (-.18, .10)], .07, .02, deg=(90, 0, 0), at=(-.465, -2.31, .0)), 'gold', 'footL', contact=.3, line=.8); f.mirror('bootL', 'topL', 'shoeL', 'soleL')
# the trousers: held up by three rings and nothing else
S = Sculpt(res=.036, zone='pants', bone='pants'); S.add(ell((0, -.62, 0), (1.08, .56, 1.04))).pair(cone((-.43, -.78, 0), (-.465, -1.40, .02), .49, .37), .10, 'pants', 'pants').keep(plane((0, 1, 0), -.36), .01).keep(plane((0, -1, 0), 1.47), .01)
f.sculpt('pants', S, tris=440, weights='pants', contact=.4); f.add('waist', pipe([(np.sin(a) * 1.065, -.38, np.cos(a) * 1.025) for a in np.arange(20) / 20 * TAU], .055, 5, 20, closed=True, flat=.7), 'gold', 'pants', contact=0, line=.8)

# ---- the whip: a stick and a lash of stardust; and three small moons
HR = HL * (-1, 1, 1); G = HR + V3(0, -.05, .30); f.bone('whip', 'handR', G); WP = [G + V3(.36 + .72 * i, 0, 0) for i in range(6)]; WB = ['wh%d' % i for i in range(5)]
for i, b in enumerate(WB): f.bone(b, WB[i - 1] if i else 'whip', WP[i])
f.add('stick', turned([(0, -.34), (.060, -.33), (.075, -.27), (.050, -.22), (.050, .22), (.066, .26), (.046, .36), (0, .37)], 9, at=G, axis=(1, 0, 0), zones=['gold'] * 3 + ['boot'] + ['gold'] * 3), 'gold', 'whip', contact=.2, line=.8)
f.add('lash', pipe(WP, [.060, .054, .047, .040, .030, .014], 5, 19), 'dust', Chain(WB, tuple(WP[-1] + (.2, 0, 0)), .8), contact=0, line=.7)
def star(at, r, th=.4): a = np.arange(8) / 8 * TAU; return plate([(np.sin(x) * r * (1 if i % 2 == 0 else .42), np.cos(x) * r * (1 if i % 2 == 0 else .42)) for i, x in enumerate(a)][::-1], r * th, r * .1, at=at)                         # noqa: E302,E704
f.add('stars', merge(*[star(WP[i] + (.1 * (i % 2), 0, 0), .185 - .012 * i, .4) for i in range(1, 6)]), 'star', Chain(WB, tuple(WP[-1] + (.2, 0, 0)), .5), contact=0, line=.25)                                           # noqa: E305
MC = [V3(np.sin(a) * 1.55, 1.95, np.cos(a) * 1.55) for a in np.radians((30, 150, 270))]; MR = (.21, .165, .185)
for i in range(3): f.add('moon%d' % (i + 1), globe(MC[i], MR[i], 11, 7), 'mo%d' % (i + 1), 'moon%d' % (i + 1), contact=0, line=.8)
ghost(f, 'pants', 'waist', 'stick', 'lash', 'stars', 'moon1', 'moon2', 'moon3', 'ring1', 'ring2', 'ring3', 'hat', 'band', 'badge', 'badger', 'plume')

f.coat('skin', '#ffb45a', shade='#c0484a', hi='#fff0b8', shine=.16, glow=.12, dots=.9, **N0); f.coat('nose', '#ff6a3a', shade='#b0204a', hi='#ffd0a0', shine=.4, glow=.15, **N0); f.coat('maw', '#7a0a3a', shade='#3a0424', light=0, ao=.3, crease=0, **N0); f.coat('tooth', '#ffffff', shade='#c8b8f0', shine=.6, glow=.4, ao=.1, **N0); f.coat('tongue', '#ff5a8a', shade='#a01a5a', shine=.4, ao=.2, **N0)
f.coat('gold', '#ffc83a', shade='#b8521c', hi='#fff8c0', shine=.65, glow=.12, **N0); f.coat('hair', '#5a2ad8', shade='#280c78', hi='#c8a0ff', shine=.45, glow=.10, **N0); f.coat('red', '#f0203c', shade='#80084a', hi='#ff9a8a', shine=.12, glow=.10, dots=.9, **N0); f.coat('satin', '#fff0d8', shade='#d88ac0', hi='#ffffff', shine=.5, glow=.18, ao=.2, crease=0, dots=.5, **N0); f.coat('lining', '#ffd23a', shade='#c0581c', glow=.1, **N0)
f.coat('white', '#ffffff', shade='#9a88e8', hi='#ffffff', glow=.18, dots=.8, **N0); f.coat('hat', '#e01a48', shade='#6a0848', hi='#ff9ab0', shine=.45, glow=.10, **N0); f.coat('badge', '#2ad8e0', shade='#0c6ab0', hi='#e0ffff', glow=.5, shine=.6, **N0); f.coat('hot', '#ff8a2a', shade='#ff3a1a', hi='#fff0b0', glow=.9, ao=0, **N0); f.coat('plume', '#2ad8e0', shade='#2a4ae0', hi='#e8ffff', glow=.3, dots=.8, **N0)
f.coat('dots', '#fff4fa', shade='#a88ae8', hi='#ffffff', glow=.18, **N0); f.coat('boot', '#5a2ae0', shade='#240c80', hi='#d0b0ff', shine=.75, glow=.05, **N0); f.coat('pants', '#fff0d0', shade='#b890d8', hi='#ffffff', shine=.15, glow=.10, dots=.8, **N0); f.coat('dust', '#ffe88a', shade='#ff8a3a', hi='#ffffff', glow=1., ao=0, crease=0, light=0, dots=.6, **N0); f.coat('star', '#ffffff', shade='#ffd83a', hi='#ffffff', glow=1., ao=0, **N0)
for i, (_, _, c) in enumerate(RINGS): f.coat('rg%d' % (i + 1), c[0], shade=mix(c[0], '#8a0a5a', .5), hi='#fff4d0', glow=.75, ao=0, crease=0, shine=.15, dots=.6, **N0)
for i, (c, sh) in enumerate((('#b8b0ff', '#4a3ab0'), ('#8af0d0', '#1a7a90'), ('#ff9ac8', '#a02a80'))): f.coat('mo%d' % (i + 1), c, shade=sh, hi='#ffffff', glow=.25, **N0)
quiet(f, 'eyeL', 'eyeR', 'lidL', 'lidR')


@f.under
def pattern(t):
    P = t.P; x, y, z = P.T; m = t.at('skin'); a = np.arctan2(x, z); n = t.noise(3.0, 3, 5); q = y - .05 * np.sin(a * 5 + y * 7) - .06 * (n - .5) + .10 * x                                                                                      # storm bands, a little crooked
    for lo, hi, c in ((.96, 1.16, '#ff7a3a'), (.985, 1.03, '#fff0c0'), (.52, .60, '#ff8a4a'), (.12, .26, '#ff6a3a'), (.215, .235, '#ffe8b0'), (-.16, -.02, '#e8486a'), (-.34, -.26, '#ff8a4a'), (1.26, 1.6, '#e8486a')): t.fill(m * t.edge(np.maximum(lo - q, q - hi)), c)
    # the great spot: a storm round his left eye (our right)
    d = P - V3(-.40, .66, .98); r = np.sqrt((d[:, 0] / 1.15) ** 2 + d[:, 1] ** 2 + (d[:, 2] * .8) ** 2); g = np.arctan2(d[:, 1], d[:, 0]); s = m * (z > .4) * (x < .0); t.fill(s * t.edge(r - .43 - .02 * np.sin(g * 5)), '#e8304a'); t.fill(s * t.edge(r - .43) * (np.mod(g / TAU * 2 + r * 5, 1) < .28), '#ffb04a')
    ch = np.linalg.norm(np.stack([np.abs(x) - .62, y - .33, (z - .92) * .7], 1), axis=1); t.fill(m * ss(.20, .04, ch) * .8, '#ff5a5a')
    u = t.at('dots'); t.fill(u * t.edge(near(P, (0, -.70, 0), 90) * .9 - .085), '#ff3a6a')
    w = t.at('pants'); t.fill(w * (np.mod(a / TAU * 26, 1) < .42) * (y > -.92), '#ff8a9a') if False else t.fill(w * t.edge(np.abs(np.abs(x) - .72 - .10 * (y + 1.)) - .055) * (np.abs(z) < .5), '#f0203c'); t.fill(w * t.edge(np.abs(np.abs(x) - .72 - .10 * (y + 1.)) - .018) * (np.abs(z) < .5), '#ffc83a')
    for i, (R, w_, c) in enumerate(RINGS): b = t.at('rg%d' % (i + 1)); v = np.linalg.norm((P - W), axis=1) - R; v = v / w_ + .06 * np.sin(a * 7); [t.fill(b * t.edge((np.abs(v - o) - h) * w_), k) for o, h, k in ((-.45, .13, c[1]), (.12, .22, mix(c[0], '#7a0a7a', .35)), (.62, .10, c[1]), (.92, .10, '#ffffff'))]
    p_ = t.at('plume'); t.fill(p_ * t.bands(y + .3 * x, .16, .3), '#8af8f0')
    for i in range(3): craters(t, t.at('mo%d' % (i + 1)), MC[i], MR[i], [((.5, -.45, .7), .045), ((-.7, .5, .3), .04), ((.7, .5, -.4), .06), ((-.4, -.3, -.8), .07)], ('#6a5ad0', '#2aa0a8', '#c84a98')[i])


@f.over
def ink(t):
    P = t.P
    for i in range(3):
        for s in (-1, 1): d = np.linalg.norm((P - (MC[i] + MR[i] * V3(s * .36, .16, .92))) / (MR[i] * V3(.24, .30, .9)), axis=1); m = t.at('mo%d' % (i + 1)) * (P[:, 2] > MC[i][2]); t.fill(m * t.edge((d - 1.12) * MR[i] * .25), '#241060'); t.fill(m * t.edge((d - .95) * MR[i] * .25), '#ffffff'); e = np.linalg.norm((P - (MC[i] + MR[i] * V3(s * .36 + .03, .12, .92))) / MR[i] * (1, 1, .3), axis=1); t.fill(m * t.edge((e - .12) * MR[i]), '#241060')
    for i in range(3): t.stroke([MC[i] + MR[i] * V3(x_, -.36 - .10 * np.cos(x_ * 5), .92 - .3 * abs(x_)) for x_ in (-.30, 0, .30)], .012, '#241060', on='moon%d' % (i + 1))
    for s in (-1, 1): t.stroke([(s * .52, .22, 1.10), (s * .66, .20, 1.02), (s * .74, .10, .95)], .016, '#a02a3a', on='planet'); t.stitch([(s * .55, -.30, -1.0), (s * .62, .1, -1.05), (s * .56, .7, -.98)], on='coat', color='#ffc83a', w=.014)
    t.decal((0, .42, -1.32), (0, 0, -1), .62, lambda cv: [cv.put(cv.mask([(np.sin(a) * (24 if i % 2 == 0 else 10), np.cos(a) * (24 if i % 2 == 0 else 10)) for i, a in enumerate(np.arange(16) / 16 * TAU)]), '#ffc83a')], on='coat', depth=.3)


# ================================================================================================ moves
FO = [(['tailL'], 1.6, .25, .9), (['tailR'], 1.6, .25, .9), (['mustL'], 3.2, .2, .7), (['mustR'], 3.2, .2, .7), (['hat'], 4., .3, .3)]
FW = FO + [(WB[1:], 1.8, .28, .9)]
RL, RR = V3(-1.78, .95, .85), V3(1.72, .72, .80)


def vanish(p, *n): [p.size(b, .004) for b in n]; return p
def moons(p, a, r=1., up=0., k=1.):                                                                                              # noqa: E302   the three run round his hat
    for i in range(3): q = V3(*MC[i]) - (0, 1.95, 0); M = rot((0, a, 0)) @ q * r; p.move('moon%d' % (i + 1), *(M - q + V3(0, up + .10 * np.sin(np.radians(a * 2 + i * 120)), 0) + (V3(0, 0, 0)))); p.size('moon%d' % (i + 1), max(k, .004)) if k != 1 else None
    return p


def moonset(p, i, at, k=1.): p.move('moon%d' % (i + 1), *(V3(*at) - MC[i])); k != 1 and p.size('moon%d' % (i + 1), max(k, .004)); return p


def lash(p, a=(-14, -40, -34, -4, 40), lift=0., side=0.):
    """How the lash hangs: degrees per joint in the plane of the player (- = down)."""
    for b, d in zip(WB, a): p.rot(b, 0, side, d)
    p.rot('whip', 0, 0, lift); return p


def legs(p, k=1., t=0.): [(p.rot('leg' + q, 6 * k * np.sin(TAU * t + s), 0, s * 5 * k), p.rot('shin' + q, 10 * k + 6 * k * np.sin(TAU * t + s - .7)), p.rot('foot' + q, 14 * k + 5 * k * np.sin(TAU * t + s - 1.4))) for s, q in ((-1, 'L'), (1, 'R'))]; return p
def face(p, jaw=0., lid=0., brow=0., must=0.): p.rot('jaw', jaw); [p.rot('lid' + q, lid) for q in 'LR']; [(p.move('brow' + q, y=.10 * brow), p.rot('brow' + q, 0, 0, s * 14 * brow), p.rot('must' + q, 0, 0, s * 12 * must)) for s, q in ((-1, 'L'), (1, 'R'))]; return p      # noqa: E302
def rings(p, a, tilt=1.): [p.turn('ring%d' % (i + 1), rot((tilt * (5 + 2 * i) * np.sin(np.radians(a + 70 * i)), 0, tilt * (5 + 2 * i) * np.cos(np.radians(a + 70 * i))))) for i in range(3)]; return p                                         # noqa: E302


def base(p, u, L=None, R=None, ml=(-30, 25, -50), mr=(-10, -10, 20), k=1.):
    b = wave(u, 1); p.move('root', y=.10 * b); p.rot('body', 2 * wave(u, 2) * k, 5 * wave(u, 1, .2) * k, 2 * b * k); legs(p, 1., u); rings(p, 360 * u); moons(p, 360 * u / 1.); arms(p, RL + V3(0, .06 * wave(u, 1, .2), 0) if L is None else L, RR + V3(0, .06 * wave(u, 1, .4), 0) if R is None else R, ml, mr); curl(p, 'L', .10, .28, .1); curl(p, 'R', .85, .85, .7); lash(p); return p


def idle(p, t, u): base(p, u); face(p, 5 + 6 * max(0, wave(u, 2, .1)), 0, .25 * wave(u, 1), .5 * wave(u, 2)); p.rot('lidL', 80 * max(bump(u, .70, .75), 0)); p.rot('lidR', 80 * max(bump(u, .70, .75), 0)); [p.rot('eye' + q, 0, 16 * wave(u, 1, .1)) for q in 'LR']


f.clip('idle', 3.0, loop=True, fn=idle, follow=FW)
f.clip('float', 2.4, loop=True, fn=lambda p, t, u: (base(p, u, RL + V3(-.10, .25 + .10 * wave(u, 2), -.1)), p.rot('hips', 9, 0, 4 * wave(u, 1, .3)), face(p, 8 + 5 * wave(u, 2), 4, .2, .6 * wave(u, 2, .2))), follow=FW); also(f, move='float')


def whip(p, t, u):
    k = key(t, (0, 0), (.18, -.15), (.62, 1, 'out'), (.72, 1), (.84, -1, 'in'), (1.0, -.92), (1.4, 0)); a, b = max(k, 0), max(-k, 0); base(p, 0, lerp(RL, V3(-1.5, .25, 1.2), a), None); p.rot('body', -12 * a + 16 * b, 24 * a - 26 * b, 0)
    R = lerp(lerp(RR, V3(1.55, 1.75, -.35), a), V3(1.05, .30, 1.85), b); arms(p, None, R, mr=lerp(V3(-10, -10, 20), V3(-80, 0, 30), a) + V3(20, -62, -20) * b); curl(p, 'R', .85, .85, .7)
    for i, n in enumerate(WB): p.rot(n, 0, (30 + 4 * i) * a - (4 if i else 0) * b, (60, 66, 58, 30, -30)[i] * a + (14, 40, 34, 4, -40)[i] * b)
    face(p, 26 * b + 6 * a, -10 * a + 20 * a, .8 * a - .6 * b, a); p.move('root', z=-.18 * a + .25 * b)


f.clip('whip', 1.4, fn=whip, events=dict(strike=.84), follow=FO + [(WB[2:], 3.0, .35, .6)])


def throw(n):
    R, w, _ = RINGS[n - 1]; b = 'ring%d' % n; K = 1.75 / R

    def fn(p, t, u):
        up = key(t, (0, 0), (.10, -.15), (.36, 1, 'back'), (.70, 1), (.82, 0, 'in'), (1.15, 0)); go = key(t, (.68, 0), (.80, 1, 'in'), (1.0, .85), (1.25, 0)); base(p, 0); vanish(p, *['ring%d' % i for i in range(1, n)])
        a = max(up, 0); H = lerp(lerp(RR, V3(1.05, 2.25, .55), a), V3(1.25, .95, 1.75), go); p.rot('body', -10 * a + 14 * go, 16 * a - 22 * go, -6 * a); arms(p, lerp(RL, V3(-1.85, .55, 1.0), a), H, mr=lerp(lerp(V3(-10, -10, 20), V3(-85, 0, 0), a), V3(-10, -8, 0), go), pr=(1, -.2, -.6)); curl(p, 'R', .85 - .55 * go - .85 * a * (1 - go), .85 - .5 * go, .7 - .6 * a); p.size('whip', .004) if False else None
        lash(p, side=20 * a); face(p, 10 * a + 26 * go, 10 * a, .7 * a - .5 * go, a); p.move('root', y=.12 * a, z=-.12 * a + .20 * go)
        if t < .805:                                                                                                              # up past the hat, round the wrist, away
            A, T = p.world(); i = p.sk.i('handR'); hand = T[i]; bi = p.sk.parent[p.sk.i(b)]; g = np.radians(t * 1100); lift = ramp(t, .06, .40); c0 = T[bi] + A[bi] @ (W - p.sk.head[bi]); c1 = hand + V3(np.sin(g), 0, np.cos(g)) * (R * .30) + V3(0, .30, 0); c2 = hand + V3(0, .1, .75)
            c = lerp(lerp(c0, c1, lift), c2, go) + V3(0, .55 * np.sin(np.pi * lift), 0); M = rot((0, 0, 0)) if lift <= 0 else rot((16 * np.sin(g) * lift, 0, 16 * np.cos(g) * lift)); M = M if go <= 0 else rot((90 * go, 0, 0)) @ M; k = 1 + (K - 1) * max(lift * .5, go)
            q = np.linalg.solve(A[bi], c - T[bi]) - (W - p.sk.head[bi]); p.move(b, *q); p.turn(b, np.linalg.solve(A[bi], M @ np.eye(3)) if False else M); p.size(b, k)
        else: p.size(b, .004)
    return fn


for n in (1, 2, 3): f.clip('throw%d' % n, 1.25, fn=throw(n), events={'throw': .80}, follow=FW)


def bare(p, u, k=1.):
    """k = 1: trousers at the ankles, the hat where it is needed most."""
    w = np.sin(TAU * u * 6) * .02 * k; vanish(p, 'ring1', 'ring2', 'ring3') if k > .5 else None; p.move('pants', y=-.98 * k, z=.02 * k); p.size('pants', 1 - .30 * k, 1 - .52 * k, 1 - .34 * k); p.move('hat', *(V3(-.06, -2.00, 1.30) * k)); p.rot('hat', 96 * k, 0, 9 * k); p.size('hat', 1 - .34 * k)
    for s, q in ((-1, 'L'), (1, 'R')): p.rot('leg' + q, -4 * k, s * -10 * k, s * -9 * k + 40 * w); p.rot('shin' + q, 12 * k, 0, s * 10 * k); p.rot('foot' + q, 0, s * -12 * k, 0)
    arms(p, lerp(RL, V3(-.80, -.60, 1.42), k), lerp(RR, V3(.80, -.60, 1.42), k), lerp(V3(-30, 25, -50), V3(-10, 62, 0), k), lerp(V3(-10, -10, 20), V3(-10, -62, 0), k)); curl(p, 'L', .3, .3, .3); curl(p, 'R', .3 + .55 * (1 - k), None, .4); return w


def naked(p, t, u):
    p.move('root', y=.05 * wave(u, 1)); moons(p, 360 * u); lash(p, lift=-50); w = bare(p, u); p.rot('body', 6 + 2 * wave(u, 2), 10 * wave(u, 1), 0); face(p, 4 + 4 * abs(np.sin(TAU * u * 3)), -24, 1., -.8); p.rot('browL', 0, 0, 40); p.rot('browR', 0, 0, -40); [p.rot('eye' + q, 0, 30 * np.sin(TAU * u)) for q in 'LR']; p.move('body', x=w)


f.clip('naked', 1.8, loop=True, fn=naked, follow=FW)


def call(p, t, u):                                                                                                                # a whistle, and everything comes back: rings, trousers, dignity
    k = key(t, (0, 1), (.30, 1), (.62, 0, 'back'), (1.5, 0)); base(p, 0); moons(p, 720 * u); kk = float(np.clip(k, 0, 1)); w = bare(p, u, kk) if kk > .001 else 0; s = bump(t, .05, .55) ** .5 if .05 < t < .55 else 0.
    if t < .62: arms(p, None, lerp(V3(.80, -.60, 1.42), V3(.42, .02, 1.62), s) if t < .4 else lerp(RR, V3(.42, .02, 1.62), s), mr=(-60, -60, 0)); curl(p, 'R', .1, .9, .4)
    for i in range(3):
        q = ramp(t, .34 + .16 * i, .72 + .16 * i); b = 'ring%d' % (3 - i); p.size(b, max(.004, 1 + 2.2 * (1 - q)) if q > 0 else .004); p.move(b, y=1.8 * (1 - q) ** 2); p.turn(b, rot((40 * (1 - q), 0, 60 * (1 - q)))) if q < 1 else None
    j = bump(t, .60, 1.25); p.move('root', y=.26 * j); arms(p, V3(-1.9, 1.45, .7), V3(1.9, 1.45, .7), (-60, 20, 0), (-60, -20, 0)) if .75 < t < 1.2 else None; face(p, 30 * s + 24 * j, -20 * kk + 10 * j, .8 * j, j); lash(p)


f.clip('call', 1.5, fn=call, events=dict(back=.72), follow=FW)


def jump(p, t, u):                                                                                                                # hop, hop, hop into the mouth; cheeks; out they come
    base(p, 0); k = key(t, (0, 0), (.55, 1, 'out'), (.72, 1.15), (.80, -.5, 'out'), (1.2, 0)); a, b = max(k, 0), max(-k, 0); p.rot('body', -14 * a + 26 * b, 0, 0); face(p, 34 * bump(t, .02, .60) ** .5 * (t < .6) + (0 if t < .74 else 40 * bump(t, .74, 1.15) ** .5 if t < 1.15 else 0), 20 * a - 20 * b, .9 * a - .4 * b, a); arms(p, V3(-1.70, .55 + .5 * a, 1.1), None, (-20, 20, 0)); p.size('jaw', 1 + .22 * bump(t, .5, .80), 1 + .1 * bump(t, .5, .80), 1 + .10 * bump(t, .5, .80))
    for i in range(3):
        g = ramp(t, .08 + .12 * i, .34 + .12 * i)
        if g < 1: moonset(p, i, lerp(MC[i], V3(0, .20, 1.15), g) + V3(0, .85 * np.sin(np.pi * g), .35 * np.sin(np.pi * g)), 1 - .4 * g)
        else: e = ramp(t, 1.12 + .08 * i, 1.32 + .08 * i); moonset(p, i, lerp(V3(.1, 2.2, 0), MC[i], e) + V3(0, .4 * np.sin(np.pi * e), 0), e if e > 0 else .004)
    p.move('hat', y=.30 * bump(t, 1.05, 1.42)); lash(p)


f.clip('jump', 1.5, fn=jump, events=dict(jump=.78), follow=FW)


def spawn(p, t, u):                                                                                                               # out of his own hat
    k = key(t, (.18, 0), (.70, 1.08, 'out'), (.95, 1)); base(p, 0); p.size('body', max(.02, k)); p.size('hips', max(.02, k)); s = max(.02, k); p.size('hat', 1 / s) ; h = 1 - np.clip(k, 0, 1); p.move('hat', y=.0); rings(p, 700 * (1 - u), 3 * (1 - u)); moons(p, 500 * u, .2 + .8 * np.clip(k, 0, 1)); arms(p, V3(-1.95, 1.35, .6) * s, V3(1.95, 1.35, .6) * s, (-70, 0, 0), (-70, 0, 0)); face(p, 30 * bump(t, .4, 1.15), -10, .6, .8); p.rot('root', 0, 360 * h, 0)


f.clip('spawn', 1.2, fn=spawn, follow=FO)
f.clip('hurt', .28, fn=lambda p, t, u: (base(p, 0), p.rot('body', -16 * hit(u), 10 * hit(u), 8 * hit(u)), p.move('hat', y=.28 * hit(u)), p.rot('hat', -12 * hit(u)), face(p, 28 * hit(u), 50 * hit(u), .8 * hit(u), -hit(u)), rings(p, 0, 1 + 3 * hit(u))), follow=FO)


def stun(p, t, u): base(p, u, V3(-1.55, .15 + .1 * wave(u, 1), 1.05), V3(1.60, .10 - .1 * wave(u, 1), 1.0), (20, 10, 0), (20, -10, 0)); p.rot('body', 10 * wave(u, 1), 8 * wave(u, 1, .5), 14 * wave(u, 1, .25)); face(p, 18, 10, -.3, -.7); [p.rot('eye' + q, 26 * np.sin(TAU * u * 2 + s), 26 * np.cos(TAU * u * 2 + s), 0) for s, q in ((0, 'L'), (2, 'R'))]; rings(p, 360 * u, 3.); moons(p, 720 * u, .8, -.25); p.rot('hat', 0, 0, 14 * wave(u, 1, .1))


f.clip('stun', 1.8, loop=True, fn=stun, follow=FW)


def taunt(p, t, u):                                                                                                               # hat off, a bow, a twirl of the mustache
    k = key(t, (0, 0), (.26, 1, 'back'), (.70, 1), (.95, 0)); a = float(np.clip(k, 0, 1)); base(p, 0); p.rot('hips', 34 * a); p.rot('body', 8 * a, 0, 0); p.move('hat', *(V3(-1.75, -.10, .95) * a)); p.rot('hat', 40 * a, 0, 60 * a); arms(p, lerp(RL, V3(-1.85, .10, 1.55), a), None, (-20, 30, 60)); s = bump(t, .82, 1.48); arms(p, None, lerp(RR, V3(.95, .62, 1.55), s ** .5 if s > 0 else 0.), mr=(-40, -50, 0)); curl(p, 'L', .5); face(p, 14 * a + 24 * s, 14 * a - 10 * s, .8 * s, 1.4 * s * np.sin(t * 22)); p.rot('mustR', 0, 0, 16 * s)


f.clip('taunt', 1.5, fn=taunt, follow=FW)


def die(p, t, u):                                                                                                                 # the band breaks: he lets off his gas like a balloon, round and round, and the hat comes down last
    k = ramp(t, .30, 1.3); base(p, 0); s = 1 + .22 * bump(t, .0, .45) - .90 * k; fl = np.sin(t * 40) * .05 * k * (1 - k) * 4; a = t * 900 * k; p.move('root', x=.9 * np.sin(np.radians(a)) * k * (1 - k) * 3, y=1.4 * k * (1 - k) * 4 * .6 - .4 * k, z=.9 * np.cos(np.radians(a)) * k * (1 - k) * 3); p.rot('root', 0, a, 40 * np.sin(np.radians(a)) * (1 - k)); [p.size(b, max(.04, s) * (1 + fl), max(.04, s) * (1 - fl), max(.04, s)) for b in ('body', 'hips')]
    p.size('hat', 1 / max(.10, s) * (1 - .15 * k)); p.move('hat', y=.6 * k); face(p, 38, -26 + 20 * k, 1., -1.); arms(p, V3(-1.8, 1.4, .5) * max(.1, s), V3(1.8, 1.4, .5) * max(.1, s), (-80, 0, 0), (-80, 0, 0)); [(p.size('ring%d' % (i + 1), 1 + (2.6 + i) * ramp(t, .15, 1.0)), p.turn('ring%d' % (i + 1), rot((200 * u * (i + 1), 0, 120 * u)))) for i in range(3)]; [p.size('ring%d' % (i + 1), .004) for i in range(3)] if t > .95 else None; moons(p, 900 * u, 1 + 2.5 * k, 0, 1 - .9 * k)


f.clip('die', 1.4, fn=die, events=dict(pop=.30), follow=FO)
f.hit('body', 'sphere', 1.28, (0, 0, 0)); f.hit('body', 'sphere', .62, (0, .42, 1.0), 'weak'); f.hit('hat', 'box', (1.25, 1.2, 1.25), (0, .62, 0)); f.hit('pants', 'box', (1.5, .95, 1.4), (0, -.10, 0))
for q, s in (('L', -1), ('R', 1)): f.hit('arm' + q, 'sphere', .34, (s * .2, -.1, 0)); f.hit('fore' + q, 'sphere', .30, (0, 0, .35)); f.hit('hand' + q, 'sphere', .36, (0, 0, .35)); f.hit('shin' + q, 'box', (.60, 1.1, .75), (0, -.35, .10))
for i in (0, 1, 2): f.hit('ring%d' % (i + 1), 'box', (2 * RINGS[i][0] + .3, .34, 2 * RINGS[i][0] + .3))
f.point('mouth', 'jaw', (0, .10, 1.25), model=True); f.point('face', 'body', (0, .55, 1.30), model=True); f.point('handR', 'handR', tuple(HR + (0, 0, .45)), model=True)
for i in (1, 2, 3): f.point('ring%d' % i, 'ring%d' % i, tuple(W), model=True)

if __name__ == '__main__': f.main()

"""COSMO-NAUGHT: a cocktail that went to space and never came back sober. A cone of sunset with foam on top, two olives on a skewer for eyes, a paper umbrella for a hat, a lemon wheel behind the ear,
an astronaut's gloves and moon boots. When it leans back to laugh the glass is wide open."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))                                                    # noqa: E401,E702
from _f6 import *                                                                                                                 # noqa: F401,F403

f = Foe('cosmonaught', 'COSMO-NAUGHT', 'Shaken. Stirred. Still talking.', floor=FLOOR, size=1.7, radius=.42, height=1.7, tex=1024, pen=.0058, accent='#ff5a9a', stats=dict(hp=120, speed=1.3), stride=.9, aim='glass', aimLimit=(50, 25), outline=1., pitch=6)
f.bone('root', None, (0, 0, 0)); f.bone('hips', 'root', (0, .50, 0)); f.bone('stem', 'hips', (0, .60, 0)); f.bone('glass', 'stem', (0, .82, 0)); f.bone('jaw', 'glass', (0, 1.02, .16)); f.bone('drink', 'glass', (0, 1.32, 0)); f.bone('eyes', 'glass', (0, 1.41, .16))
f.bone('brolly', 'glass', (-.16, 1.34, -.10)); f.bone('brolly1', 'brolly', (-.22, 1.60, -.13)); f.bone('lemon', 'glass', (.30, 1.36, -.08)); f.bone('crack', 'glass', (0, 1.12, .20)); f.bone('drop', 'glass', (.10, .98, .20))
for s, q in ((-1, 'L'), (1, 'R')):
    m = V3(-s, 1, 1); f.bone('arm' + q, 'glass', V3(-.17, 1.00, .0) * m); f.bone('fore' + q, 'arm' + q, V3(-.38, .84, .03) * m); f.bone('hand' + q, 'fore' + q, V3(-.44, .66, .20) * m); f.bone('fing' + q, 'hand' + q, V3(-.44, .62, .29) * m)
    f.bone('leg' + q, 'hips', V3(-.075, .49, 0) * m); f.bone('foot' + q, 'root', V3(-.135, .16, .0) * m)

# ---- the glass: a thick cone; its wall is the drink, its rim is glass
GR = lambda y: .045 + (y - .82) * .86                                                                                             # noqa: E731   radius at a height
S = Sculpt(res=.0135, zone='juice', bone='glass')
S.add(lathe((0, 0, 0), [(0, .800), (.040, .800), (.060, .835), (.130, .935), (.250, 1.080), (.350, 1.200), (.424, 1.300), (.440, 1.345), (0, 1.345)], .012)).add(ell((0, 1.015, .170), (.165, .070, .110)), .05, 'juice', 'jaw')
S.cut(tube([(-.205, 1.170, .235), (-.12, 1.085, .275), (0, 1.055, .290), (.12, 1.085, .275), (.205, 1.170, .235)], [.012, .044, .056, .044, .012], 14), .012, 'maw', 'glass')
f.sculpt('glass', S, tris=1120, weights=Soft(.055), dens=1.15)
f.add('rim', pipe([(np.sin(a) * .446, 1.345, np.cos(a) * .446) for a in np.arange(26) / 26 * TAU], 0.0190, 5, 26, closed=True), 'sugar', 'glass', contact=.4)
f.add('foam', turned([(0, 1.330), (.425, 1.330), (.425, 1.352), (.330, 1.372), (.18, 1.365), (0, 1.372)], 22, shape=lambda a, y: 1 + .02 * np.sin(a * 5)), 'foam', 'drink', contact=.5, wobble=.35)
f.add('ice', same([rounded((.13, .13, .13), .022, deg=d, at=p) for p, d in (((.12, 1.375, -.13), (20, 30, 14)), ((.02, 1.360, -.24), (-14, 10, 30)), ((.23, 1.350, .03), (30, 60, -20)))]), 'ice', 'drink', contact=.5)
f.add('teeth', teeth([(-.150, 1.150, .275), (-.06, 1.120, .312), (.06, 1.120, .312), (.150, 1.150, .275)], 5, .050, (0, -1, .1), .030, jitter=.12, sharp=False, k=5, shrink=.2), 'tooth', 'glass', line=.6, contact=.4); f.add('tongue', globe((.02, 1.030, .215), (.090, .032, .080), 9, 6, (10, 0, 0)), 'tongue', 'jaw', line=.6, contact=.3)

# ---- olives on a skewer
for s, r, y in ((-1, .118, 1.435), (1, .100, 1.425)):
    q = 'LR'[(s + 1) // 2]; f.eye('eye' + q, (s * .125, y, .235), r, 'eyes', deg=(-3, s * 6, 0), flat=.95, white='#a8d83a', iris='#ff2a3a', pupil=.30, irisr=.52, lid='#5a9a2a', lidopen=40 if s < 0 else 22, lidtilt=-6 * s, glow=.25, both=False, n=13, dens=1.3)
f.add('skewer', pipe([(-.37, 1.470, .190), (0, 1.430, .235), (.36, 1.395, .190)], .0105, 5, 5, cap='flat'), 'wood', 'eyes', contact=.3); f.add('onion', globe((-.385, 1.472, .188), (.040, .040, .040), 9, 6), 'pearl', 'eyes', contact=.3)

# ---- umbrella, lemon
UB, UT = V3(-.16, 1.33, -.10), V3(-.235, 1.70, -.135); UA = (UT - UB) / np.linalg.norm(UT - UB); f.add('stick', pipe([UB, UT + UA * .05], .0125, 6, 2, cap='flat'), 'wood', 'brolly', contact=.4)
f.add('brolly', turned([(0, .055), (.10, .030), (.205, -.020), (.300, -.085), (.288, -.098), (.19, -.038), (.09, .010), (0, .032)], 16, at=UT, axis=UA, shape=lambda a, y: 1 + .055 * np.cos(a * 8) * (y < 0)), 'paper', 'brolly1', contact=.4, wobble=.15, dens=1.1); f.add('tip', globe(UT + UA * .080, (.022, .030, .022), 7, 5), 'red', 'brolly1', contact=.3)
f.add('lemon', turned([(0, -.020), (.128, -.020), (.140, -.010), (.140, .010), (.128, .020), (0, .020)], 18, at=(.375, 1.420, -.10), axis=(.45, .12, .9)), 'lemon', 'lemon', contact=.5, dens=1.2)

# ---- stem in a space suit collar, hips, legs, moon boots
f.add('collar', turned([(0, .755), (.090, .755), (.118, .772), (.118, .800), (.085, .822), (0, .822)], 14), 'steel', 'glass', contact=.5); f.add('stem', turned([(0, .600), (.052, .600), (.046, .66), (.048, .72), (.060, .765), (0, .765)], 10), 'juice', 'stem', contact=.5)
f.add('hips', turned([(0, .425), (.080, .425), (.150, .455), (.172, .505), (.160, .555), (.105, .590), (.075, .612), (0, .612)], 16), 'suit', 'hips', contact=.6); f.add('belt', turned([(0, .492), (.176, .492), (.184, .502), (.184, .530), (.176, .540), (0, .540)], 16), 'red', 'hips', contact=.4); f.add('buckle', turned([(0, .0), (.046, .0), (.050, .012), (.036, .022), (0, .022)], 12, at=(0, .516, .172), axis=(0, 0, 1)), 'steel', 'hips', contact=.4)
LW = lambda V: (lambda a, b: dict(hipsz=0) if False else dict(hips=a, legL=(1 - a) * b, footL=(1 - a) * (1 - b)))(ss(.42, .49, V[:, 1]), ss(.18, .40, V[:, 1]))        # noqa: E731
f.add('legL', pipe([(-.070, .500, .0), (-.092, .41, .012), (-.120, .30, .010), (-.135, .19, .0)], [.075, .078, .078, .086], 8, 8, cap='flat', shape=None), 'suit', LW, contact=.4); f.mirror('legL')
B = Sculpt(res=.0115, zone='boot', bone='footL'); B.add(cone((-.135, .185, -.02), (-.135, .12, -.01), .100, .105)).add(ell((-.140, .085, .085), (.108, .078, .155)), .05).keep(plane((0, -1, 0), .0), .008); f.sculpt('bootL', B, tris=300, weights='footL')
f.add('soleL', rounded((.232, .050, .372), .022, at=(-.139, .025, .042)), 'sole', 'footL', contact=.4); f.add('cuffL', same([ring((-.135, y, -.018), r, .026, 13, 5) for y, r in ((.245, .092), (.200, .102))]), 'red', 'footL', contact=.4); f.add('strapL', pipe([(-.245, .085, .06), (-.215, .150, .075), (-.140, .172, .085), (-.065, .150, .075), (-.035, .085, .06)], .017, 5, 9, flat=1.8, up=(0, 1, 0), cap='flat'), 'steel', 'footL', contact=.5); f.mirror('bootL', 'soleL', 'cuffL', 'strapL')

# ---- arms, astronaut's gloves
f.add('armL', pipe([(-.120, 1.02, .0), (-.23, .975, .0), (-.38, .84, .03), (-.425, .73, .13), (-.440, .665, .195)], [.045, .056, .060, .060, .066], 8, 13, cap='flat'), 'suit', Chain(['armL', 'foreL', 'handL'], (-.44, .6, .3), .7), contact=.4)
f.add('wristL', same([ring(p, .064, .020, 12, 5, R) if False else ring((0, 0, 0), .064, .020, 12, 5).at(p, R=look((-.05, -.35, .4))) for p, R in (((-.436, .690, .172), 0), ((-.441, .660, .202), 0))]), 'red', 'handL', contact=.4)
G = Sculpt(res=.0105, zone='glove', bone='handL'); G.add(ell((-.445, .620, .270), (.062, .070, .072), (-40, 0, 0))).add(tube([(-.400, .640, .262), (-.362, .640, .300), (-.350, .622, .340)], [.032, .030, .024], 7), .02)
for x in (-.488, -.445, -.402): G.add(tube([(x, .612, .315), (x, .590, .365), (x + .002, .548, .385)], [.032, .031, .026], 7), .012, 'glove', 'fingL')
f.sculpt('gloveL', G, tris=250, weights=Soft(.03), contact=.3); f.mirror('armL', 'wristL', 'gloveL')

# ---- cracks (only in crack and die), a drop of the drink
CR = [[(-.26, 1.27, .33), (-.20, 1.21, .315), (-.23, 1.16, .26), (-.16, 1.10, .245)], [(.10, 1.33, .435), (.13, 1.27, .372), (.075, 1.225, .352), (.12, 1.17, .30)], [(.25, 1.23, .27), (.20, 1.16, .245), (.24, 1.10, .16)]]
f.add('crack', merge(*[pipe(np.array(q) * (1.012, 1, 1.012) + (0, 0, .004), [.010, .013, .004], 4, len(q), smooth=False, cap='flat') for q in CR]), 'crackz', 'crack', line=.3, contact=0, dens=.5); f.add('drop', same([globe((x, y, z), (.024, .034, .022), 7, 5) for x, y, z in ((.13, 1.05, .235), (-.17, 1.06, .235), (.02, .94, .16))]), 'dropz', 'drop', line=.6, contact=0, dens=.5); ghost(f, 'crack', 'drop')

f.coat('juice', '#ff6a3a', shade='#b01a5a', hi='#fff0b0', shine=.55, glow=.38, dots=.8, solid=.3, ao=.5, **N0); f.coat('maw', '#6a0a3a', shade='#3a0428', light=0, ao=.3, crease=0, **N0); f.coat('sugar', '#ffffff', shade='#c0b0f0', hi='#ffffff', shine=.5, glow=.3, **N0); f.coat('foam', '#ffe8f0', shade='#ff9ac0', hi='#ffffff', glow=.3, **N0); f.coat('ice', '#d8f8ff', shade='#6ab8ff', hi='#ffffff', shine=.8, glow=.35, **N0)
f.coat('tooth', '#fffbea', shade='#c8b0e0', shine=.5, glow=.3, ao=.15, **N0); f.coat('tongue', '#ff5a8a', shade='#a01a5a', shine=.4, ao=.2, **N0); f.coat('wood', '#f0b45a', shade='#9a4a2a', **N0); f.coat('pearl', '#fff6ea', shade='#b8a0e0', shine=.7, **N0); f.coat('paper', '#22c8c0', shade='#12609a', hi='#c8fff4', glow=.12, shine=.05, dots=.8, **N0); f.coat('red', '#ff3a5a', shade='#980c4a', hi='#ffc0c8', shine=.3, **N0)
f.coat('lemon', '#ffe03a', shade='#e08a1a', hi='#fffbc0', shine=.25, glow=.2, **N0); f.coat('steel', '#dfe8fa', shade='#5f68a4', shine=.7, **N0); f.coat('suit', '#fff4e4', shade='#8f86d0', hi='#ffffff', shine=.05, grime=.15, scuff=.1); f.coat('glove', '#fff8ec', shade='#9088d4', hi='#ffffff', shine=.1, **N0); f.coat('boot', '#f4f0ff', shade='#7a74c0', hi='#ffffff', shine=.25, grime=.25, scuff=.15); f.coat('sole', '#ff8a2a', shade='#a03a2a', grime=.3, scuff=.2)
f.coat('crackz', '#ffffff', shade='#e8f8ff', glow=1., ao=0, line=0, crease=0, **N0); f.coat('dropz', '#ff8a5a', shade='#e8306a', hi='#fff0c0', shine=.8, glow=.4, ao=0, **N0); quiet(f, 'eyeL', 'eyeR', 'lidL', 'lidR')


@f.under
def pattern(t):
    P = t.P; j = t.at('juice'); y = P[:, 1]; w = .010 * np.sin(np.arctan2(P[:, 0], P[:, 2]) * 5); t.fill(j * ss(1.09, 1.30, y + w), '#ffb42a'); t.fill(j * ss(1.235, 1.29, y + w), '#ffe05a'); t.fill(j * ss(1.00, .84, y), '#e82a7a')
    for x0, k in ((.27, .020), (.335, .009)): t.fill(j * t.edge(np.abs(np.arctan2(P[:, 0], P[:, 2]) - (1.0 if k > .01 else 1.14)) * .3 - k) * (y > 1.06) * (y < 1.30) * (y > .9), '#fff4d8')
    rng = np.random.default_rng(3)                                                                                                # bubbles
    for i in range(34): a = rng.uniform(0, TAU); yy = rng.uniform(.90, 1.29); r = GR(yy) * 1.0; c = V3(np.sin(a) * r, yy, np.cos(a) * r); d = np.linalg.norm(P - c, axis=1); s = rng.uniform(.007, .014); t.fill(j * t.edge(d - s) * (P[:, 2] < .22 + (abs(c[0]) > .24) * 1.), '#fff2c0')
    m = t.at('paper'); q = (P - UT) @ look(UA); a = np.arctan2(q[:, 0], q[:, 2]); r = np.hypot(q[:, 0], q[:, 2]); t.fill(m * (np.mod(a / TAU * 8, 1) < .5), '#ff4a8a'); t.fill(m * t.edge(np.abs(r - .215) - .012), '#ffe05a'); t.fill(m * t.edge(np.abs(r - .095) - .009), '#fff6e0'); t.fill(m * t.edge(np.abs(np.mod(a / TAU * 8 + .25, .5) - .25) / 8 * TAU * r - .003), '#0e0a14')
    l = t.at('lemon'); M = look(V3(.45, .12, .9)); q = (P - (.375, 1.420, -.10)) @ M; r = np.hypot(q[:, 0], q[:, 2]); a = np.arctan2(q[:, 0], q[:, 2]); t.fill(l * t.edge(r - .112), '#fffbe0'); t.fill(l * t.edge(r - .102) * t.edge(.012 - r) * (np.abs(np.mod(a / TAU * 8, 1) - .5) < .44), '#ffd21a'); t.fill(l * t.edge(r - .070) * t.edge(.030 - r) * (np.abs(np.mod(a / TAU * 8, 1) - .5) < .25), '#ffef7a')
    s_ = t.at('suit'); t.fill(s_ * t.edge(np.abs(np.mod(y, .062) - .031) - .0045) * (y < .43), '#8f86d0'); t.fill(s_ * t.line(np.abs(P[:, 0]) - .1385, .006) * (y < .43) * (P[:, 2] > -.5), '#ff3a5a')


@f.over
def ink(t):
    t.stroke([(-.42, .66, .33), (-.445, .672, .335), (-.47, .66, .33)], .004, on='glove'); [t.stroke([(s * .150, 1.215, .315), (s * .205, 1.200, .29), (s * .232, 1.165, .235)], .0055, '#8a1050', on='juice') for s in (-1, 1)]
    t.stroke([(-.22, .10, .16), (-.14, .13, .20), (-.06, .10, .16)], .006, '#7a74c0', on='boot')


# ================================================================================================ moves
FO = [(['brolly', 'brolly1'], 3.0, .22, .7), (['lemon'], 3.5, .25, .7), (['eyes'], 4.0, .28, .45), (['drink'], 2.4, .18, .6)]


def off(p): p.size('crack', .004); p.size('drop', .004); return p
def lids(p, a, b=0.): [p.rot('lid' + q, a) for q in 'LR']; return p                                       # noqa: E302


def arm(p, q, target, curl=0., pole=None, turn=None):
    s = -1 if q == 'L' else 1; p.ik('arm' + q, 'fore' + q, 'hand' + q, V3(*target), pole or (s * 1., .1, -.6), flat=False); p.rot('fing' + q, curl)
    if turn is not None: p.face('hand' + q, None, turn[0], turn[1] * -s, turn[2] * -s)
    return p


def sway(p, u, k=1., n=1):                                                                                                        # never sober: hips and glass go round, not in step
    off(p); p.rot('hips', 3 * k * wave(u, n, .25), 0, 5 * k * wave(u, n)); p.rot('stem', 5 * k * wave(u, n, .45), 0, 7 * k * wave(u, n, .20)); p.rot('glass', 4 * k * wave(u, n, .6), 6 * k * wave(u, n, .1), 6 * k * wave(u, n, .38)); p.move('hips', y=-.02 * k + .015 * k * wave(u, 2 * n)); p.rot('drink', -3 * k * wave(u, n, .5), 0, -3.5 * k * wave(u, n, .28)); return p


def hands(p, u, k=1.):                                                                                                            # loose arms that look for balance
    g = lambda s, ph: p.where('glass', V3(s * .47, .72, .20)) + (.0, .05 * k * wave(u, 1, ph), .05 * k * wave(u, 1, ph + .3))      # noqa: E731
    arm(p, 'L', g(-1, 0)); arm(p, 'R', g(1, .4)); return p


def idle(p, t, u): sway(p, u); hands(p, u); p.rot('jaw', 6 + 5 * wave(u, 1, .1)); lids(p, 12 + 8 * wave(u, 1, .3)); blink(p, u, .62, .74, 60); p.rot('eyeL', 0, 12 * wave(u, 1)).rot('eyeR', 0, -8 * wave(u, 1, .2))


f.clip('idle', 2.4, loop=True, fn=idle, follow=FO)


def walk(p, t, u):                                                                                                                # one foot always lands where the other should
    sway(p, u, 1.9)
    for q, ph, x in (('L', 0., .09), ('R', .5, -.09)): z, y, on = stride(u, .9, .13, .58, ph); p.move('foot' + q, x=x * wave(u, 1, ph + .12), z=z, y=y); p.rot('foot' + q, 0 if on else -20 * np.sin(np.pi * min(y / .13, 1) * .5), (12 if q == 'L' else -12))
    p.rot('hips', 8, 12 * wave(u, 1), 0); arm(p, 'L', p.where('glass', V3(-.52, .86, .20 - .22 * wave(u, 1))) + (0, .10 * wave(u, 1, .2), 0)); arm(p, 'R', p.where('glass', V3(.55, .98, .16 + .20 * wave(u, 1))) + (0, .12 * wave(u, 1, .6), 0)); p.rot('jaw', 12 + 8 * wave(u, 2)); lids(p, 10)


f.clip('walk', 1.0, loop=True, fn=walk, events=[(.02, 'step'), (.52, 'step')], follow=FO, floor=None); f.clip('move', 1.0, loop=True, fn=walk, events=[(.02, 'step'), (.52, 'step')], follow=FO, floor=None)


def slide(p, t, u):                                                                                                               # a drink along the bar: wind up at the hip, one long push
    k = key(t, (0, 0), (.30, 1, 'back'), (.38, 1), (.50, -1, 'in'), (.66, -.9), (1.0, 0)); a, b = max(k, 0), max(-k, 0); e = 1 - max(a, b); sway(p, u, .4 * e); p.rot('hips', 6 * b, 16 * a - 18 * b, 6 * a); p.rot('stem', 10 * b - 4 * a, 14 * a - 14 * b, -8 * a); p.rot('glass', 6 * b, -26 * a + 26 * b, 0)
    R0 = p.where('glass', V3(.47, .72, .20)); arm(p, 'R', lerp(lerp(R0, V3(.56, .80, -.28), a), V3(.16, .86, .66), b), -10 - 30 * b, turn=None if e > .3 else (0, 0, 0)); arm(p, 'L', p.where('glass', V3(-.50, .78 + .26 * a, .22)), 10); p.rot('jaw', 8 + 16 * b); lids(p, 16 * a - 4 * b); p.move('footR', z=-.10 * a + .05 * b); p.move('hips', y=-.05 * max(a, b))


f.clip('slide', 1.0, fn=slide, events=dict(throw=.50), follow=FO)


def lob(p, t, u):                                                                                                                 # dips into its own drink and throws a handful
    d = bump(t, .02, .40); k = key(t, (.22, 0), (.44, 1, 'back'), (.50, 1), (.60, -1, 'in'), (.74, -.85), (1.1, 0)); a, b = max(k, 0), max(-k, 0); sway(p, u, .4); H = p.where('glass', V3(.20, 1.46, .02)); R0 = p.where('glass', V3(.47, .72, .20))
    T = lerp(lerp(lerp(R0, H, d ** .6), V3(.50, 1.36, -.42), a), V3(.24, 1.16, .72), b); arm(p, 'R', T, 50 * d + 40 * a - 40 * b, pole=(1., .4, -.5)); arm(p, 'L', p.where('glass', V3(-.52, .80 + .20 * a, .30)), 0); p.rot('hips', 0, 14 * a - 12 * b, 0); p.rot('stem', -12 * a + 12 * b, 10 * a - 12 * b, 0); p.rot('glass', -10 * a + 10 * b, 6 * a, -12 * d); p.rot('jaw', 6 + 8 * a + 14 * b); lids(p, -10 * a); p.move('drink', y=.02 * d)


f.clip('lob', 1.1, fn=lob, events=dict(fire=.60), follow=FO)


def laugh(p, t, u):                                                                                                               # HA HA HA: folds back over its own hips
    k = key(t, (0, 0), (.10, -.12), (.32, 1, 'back'), (1.15, 1), (1.4, 0)); h = abs(np.sin(np.pi * 5.2 * (t - .25))) * bump(t, .22, 1.24) ** .4; sway(p, 0, 1 - k); p.move('hips', y=-.06 * k + .02 * h, z=.10 * k); p.rot('hips', -14 * k); p.rot('stem', -20 * k - 3 * h); p.rot('glass', -22 * k - 6 * h, 0, 5 * np.sin(t * 9) * k); p.rot('jaw', 6 + (24 + 16 * h) * k); lids(p, 52 * k, 26 * k)
    arm(p, 'L', lerp(p.where('glass', V3(-.47, .72, .20)), V3(-.16, .66, .24), k)); arm(p, 'R', lerp(p.where('glass', V3(.47, .72, .20)), V3(.17, .62, .24), k)); p.move('drink', y=.030 * h); p.move('footL', x=-.05 * k); p.move('footR', x=.05 * k); [p.rot('brolly', -10 * h, 0, 0)]


f.clip('laugh', 1.4, fn=laugh, events=dict(open=.30, shut=1.18), follow=FO)


def crackp(p, k, t=0.):
    p.size('crack', max(k, .004), max(k, .004), 1); p.size('drop', 1. if k > .5 else .004); p.move('drop', y=-.30 * (t % .5) / .5)


def crack(p, t, u):
    sway(p, 0, .3); k = key(t, (0, 0), (.08, 1, 'out'), (.60, 1), (.9, .0)); p.size('crack', 1 if t > .04 else .004); p.size('drop', 1 if .10 < t < .85 else .004); p.move('drop', y=-.42 * ramp(t, .1, .8)); p.rot('stem', -16 * k); p.rot('glass', -12 * k + 14 * bump(t, .35, .8), 0, 6 * np.sin(t * 50) * (1 - ramp(t, 0, .4))); p.rot('jaw', 8 + 30 * k); lids(p, -22 * k, -10 * k); [arm(p, q, lerp(p.where('glass', V3(s * .47, .72, .20)), p.where('glass', V3(s * .30, 1.20, .40)), k), -10) for q, s in (('L', -1), ('R', 1))]; p.move('hips', y=-.04 * k)


f.clip('crack', .9, fn=crack, events=dict(crack=.04), follow=FO)
f.clip('spawn', 1.1, fn=lambda p, t, u: (sway(p, u, .3), p.move('root', y=key(t, (0, 1.5), (.42, 0, 'in'))), p.squash('hips', 1 - .30 * bump(t, .40, .66)), p.rot('glass', 16 * bump(t, .40, .72) - 10 * bump(t, .68, 1.0)), [arm(p, q, p.where('glass', V3(s * .47, .72 + .55 * (1 - ramp(t, .4, .8)), .20))) for q, s in (('L', -1), ('R', 1))], p.move('drink', y=.10 * bump(t, .42, .72)), p.rot('jaw', 6 + 24 * bump(t, .2, .9)), lids(p, -20 * bump(t, .1, .8))), events=dict(land=.42), follow=FO)
f.clip('hurt', .25, fn=lambda p, t, u: (idle(p, 0, 0), p.rot('stem', -12 * hit(u), 10 * hit(u)), p.rot('glass', -14 * hit(u), 0, 8 * hit(u)), p.rot('jaw', 22 * hit(u)), lids(p, 40 * hit(u))), follow=FO)
f.clip('stun', 1.6, loop=True, fn=lambda p, t, u: (sway(p, u, 2.6), hands(p, u, 2.), spin_eyes(p, u, 24, 2), p.rot('jaw', 20), lids(p, 6)), follow=FO)


def taunt(p, t, u):                                                                                                               # cheers: tips its own hat, hiccup
    k = bump(t, .05, 1.0) ** .5 if .05 < t < 1.0 else 0.; h = bump(t, 1.02, 1.22); sway(p, u, .6); arm(p, 'L', lerp(p.where('glass', V3(-.47, .72, .20)), p.where('glass', V3(-.30, 1.58, .10)), k), 30 * k, pole=(-1., .3, -.3)); arm(p, 'R', p.where('glass', V3(.50, .80, .26))); p.move('brolly', y=.12 * k); p.rot('brolly', 18 * k); p.rot('stem', 12 * k); p.rot('jaw', 8 + 10 * k + 26 * h); p.move('hips', y=.06 * h); lids(p, 26 * k - 30 * h); p.move('drink', y=.07 * h)


f.clip('taunt', 1.4, fn=taunt, follow=FO)


def die(p, t, u):                                                                                                                 # cracks, runs out, folds over its stem and hangs there upside down between its boots
    off(p); c = ramp(t, .05, .12); e = key(t, (.30, 0), (.85, 1, 'in'), (.98, .93), (1.12, 1.)); p.size('crack', max(c, .004)); p.size('drop', 1 if t > .1 else .004); p.move('drop', y=-.5 * ramp(t, .1, .7), z=.1 * ramp(t, .1, .7)); w = np.sin(t * 40) * (1 - ramp(t, .1, .4)); p.rot('glass', 0, 0, 7 * w); p.rot('hips', 34 * e); p.rot('stem', 74 * e); p.rot('glass', 30 * e); p.move('hips', y=-.10 * e, z=-.06 * e); p.rot('jaw', 10 + 24 * c); lids(p, -24 * c + 100 * ramp(t, .7, .95)); p.size('drink', 1 - .5 * e, 1 - .3 * e, 1 - .5 * e); p.move('footL', x=-.09 * e); p.move('footR', x=.09 * e, z=.05 * e)
    [arm(p, q, lerp(p.where('glass', V3(s * .47, .72, .20)), V3(s * .46, .10, .34), e), 0) for q, s in (('L', -1), ('R', 1))]


f.clip('die', 1.3, fn=die, events=dict(crack=.05, land=.85), follow=FO, floor=None)
f.hit('glass', 'capsule', (.33, .74), (0, .44, .03)); f.hit('glass', 'sphere', .34, (0, .36, .06), 'weak', when='open'); f.hit('eyes', 'box', (.98, .40, .90), (0, .02, -.16)); f.hit('hips', 'capsule', (.17, .50), (0, .06, 0)); f.hit('footL', 'box', (.28, .44, .42), (0, .02, .04)); f.hit('footR', 'box', (.28, .44, .42), (0, .02, .04)); f.hit('handL', 'sphere', .15, (0, .02, .05)); f.hit('handR', 'sphere', .15, (0, .02, .05))
f.point('mouth', 'jaw', (0, 1.06, .32), model=True); f.point('glass', 'glass', (0, 1.16, .30), model=True); f.point('handL', 'handL', (-.40, .57, .33), model=True); f.point('handR', 'handR', (.40, .57, .33), model=True)

if __name__ == '__main__': f.main()

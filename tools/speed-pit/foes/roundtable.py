"""THE ROUND TABLE: mini boss. An oak table that is a record, eight meters across; its label stands up in the middle and has a face. Knights ride on the edge (bone `disc`). Yellow handle on the chain = pull the lance down, the record stops, the mouth opens: what glows red = hit it.
Origin on the floor under the middle. Top at y 1.15."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))                                                    # noqa: E401,E702
from _f8 import *                                                                                                                 # noqa: F401,F403

f = Foe('roundtable', 'THE ROUND TABLE', 'Everybody gets a turn. Nobody gets off.', floor=FLOOR, size=8.0, radius=4.0, height=4.2, tex=2048, pen=.0200, accent='#ff5a8a', stats=dict(hp=3000, speed=0), stride=0., aim='head', aimLimit=(120, 10), outline=2.0, pitch=7)
TY = 1.15; f.bone('root', None, (0, 0, 0)); f.bone('top', 'root', (0, .70, 0)); f.bone('disc', 'top', (0, TY, 0)); f.bone('head', 'top', (0, TY + .02, 0)); f.bone('crown', 'head', (0, 3.62, 0)); f.bone('jaw', 'head', (0, 2.02, .20)); f.bone('uplip', 'head', (0, 2.02, .20))
LA = [36 + 72 * k for k in range(5)]; LP = [V3(2.35 * np.sin(np.radians(a)), 0, 2.35 * np.cos(np.radians(a))) for a in LA]; [f.bone('leg%d' % (k + 1), 'root', tuple(q)) for k, q in enumerate(LP)]
PV, HD_, BT, TP = V3(2.95, 3.05, -2.60), V3(2.42, 2.02, 2.02), V3(2.78, 2.10, 3.36), V3(2.08, 1.17, 1.02)                          # pivot of the arm, its head, butt and point of the lance
f.bone('arm', 'top', tuple(PV)); f.bone('lance', 'arm', tuple(HD_)); HN = V3(2.78, .85, 3.39); f.bone('chain', 'root', tuple(BT)); f.bone('handle', 'root', tuple(HN))
for s, q in ((-1, 'L'), (1, 'R')): f.bone('brow' + q, 'head', (s * .48, 3.24, .26))

# ---- the table: oak, a golden belt, five lion feet
f.add('rim', turned([(0, .72), (3.1, .72), (3.86, .76), (3.98, .84), (4.0, 1.08), (3.96, 1.17), (3.80, 1.17), (3.785, 1.04), (0, 1.04)], 56, zones=['under', 'oak', 'gold', 'oak', 'gold', 'gold', 'dark', 'dark']), 'oak', 'top', line=1., contact=.3, dens=.75)
f.add('column', turned([(0, .02), (.95, .02), (1.02, .14), (.62, .30), (.44, .48), (.62, .74), (0, .76)], 20, zones=['oak', 'gold', 'oak', 'oak', 'oak', 'oak']), 'oak', 'root', line=.8, contact=.4, dens=.6)
leg = merge(pipe([(0, .80, -.18), (0, .66, .10), (0, .40, .08), (0, .22, -.02), (0, .16, .10)], [.26, .25, .155, .135, .16], 8, 8).zoned('oak'), globe((0, .15, .16), (.235, .15, .26), 9, 6).zoned('gold'), *[globe((x, .095, .37), (.082, .092, .12), 6, 4).zoned('gold') for x in (-.145, 0, .145)])
f.add('leg1', leg.at((0, 0, 0), (0, LA[0], 0)).at(tuple(LP[0])), 'oak', 'leg1', line=.9, contact=.4, dens=.7)
for k in range(1, 5): c = f.again('leg1', 'leg%d' % (k + 1), 'leg%d' % (k + 1)); c.xf = (lambda m, k=k: m.at((0, 0, 0), (0, LA[k] - LA[0], 0)))                                                # noqa: E702
SHIELD = [(-.20, .15), (0, .185), (.20, .15), (.195, -.02), (.11, -.16), (0, -.215), (-.11, -.16), (-.195, -.02)]                    # ten small shields round the edge, plain colors
for k in range(10):
    a = 36 * k + 18; n = 'badge%d' % k; g = plate([(x * 1.02, y * .80) for x, y in SHIELD], .06, .016)
    if k < 5: f.add(n, g.at((0, 0, 0), (0, a, 0)).at(tuple(V3(np.sin(np.radians(a)) * 4.02, .955, np.cos(np.radians(a)) * 4.02))), 'badge%d' % k, 'top', line=.9, contact=.4, dens=1.2)
    else: c = f.again('badge%d' % (k - 5), n, 'top'); c.xf = lambda m: m.at((0, 0, 0), (0, 180, 0))                               # noqa: E702
f.add('studs', same([globe((np.sin(np.radians(a)) * 4.0, .96, np.cos(np.radians(a)) * 4.0), (.050, .050, .050), 7, 5) for a in range(0, 360, 12) if (a - 18) % 36 != 0 and (a % 36) in (0, 12, 24)]), 'gold', 'top', line=.7, contact=.3)
# ---- the record
f.add('disc', turned([(0, 1.06), (3.70, 1.06), (3.755, 1.10), (3.70, 1.15), (2.55, 1.15), (1.42, 1.15), (1.38, 1.175), (0, 1.175)], 52, zones=['dark', 'vinyl', 'vinyl', 'vinyl', 'vinyl', 'label2', 'label2']), 'vinyl', 'disc', line=.8, contact=.25, dens=.85)
SA = [72 * k for k in range(5)]; SP = [V3(3.36 * np.sin(np.radians(a)), 1.15, 3.36 * np.cos(np.radians(a))) for a in SA]
for k in range(5): f.add('seat%d' % k, merge(globe((0, .045, 0), (.34, .085, .31), 12, 6)).at((0, 0, 0), (0, SA[k], 0)).at(tuple(SP[k])), 'badge%d' % k, 'disc', line=.8, contact=.4, dens=.7)
cup = merge(turned([(0, .0), (.095, .0), (.090, .03), (.026, .06), (.026, .16), (.090, .20), (.120, .34), (.100, .345), (.080, .24), (0, .22)], 9)); CA = [36 + 72 * k for k in range(5)]
f.add('cups', same([cup.at((0, 0, 0), (0, 40 * k, 0)).at((np.sin(np.radians(a)) * (2.75 + .2 * (k % 2)), 1.15, np.cos(np.radians(a)) * (2.75 + .2 * (k % 2)))) for k, a in enumerate(CA)]), 'gold', 'disc', line=.8, contact=.4)
f.add('snack', merge(globe((0, .13, 0), (.21, .135, .17), 11, 7).zoned('roast'), *[pipe([(s * .12, .16, .10), (s * .20, .20, .22)], [.060, .030], 6, 3).zoned('roast') for s in (-1, 1)], *[globe((s * .215, .205, .245), (.034, .034, .034), 6, 4).zoned('cream') for s in (-1, 1)], turned([(0, 0), (.30, 0), (.33, .035), (0, .03)], 14).zoned('gold')).at((np.sin(np.radians(190)) * 2.35, 1.15, np.cos(np.radians(190)) * 2.35)), 'gold', 'disc', line=.8, contact=.4)
# ---- the label: a face
FC = V3(0, 2.52, 0); face = turned([(0, -.17), (1.16, -.17), (1.26, -.11), (1.26, .11), (1.16, .17), (1.05, .175), (0, .215)], 40, deg=(90, 0, 0), zones=['back', 'gold', 'gold', 'gold', 'gold', 'label']); f.add('face', face.at(tuple(FC)), 'label', 'head', line=1., contact=.4, dens=1.15)
f.add('neck', turned([(0, 1.10), (.42, 1.10), (.36, 1.20), (.22, 1.28), (.24, 1.42), (0, 1.44)], 14), 'gold', 'head', line=.8, contact=.4)
f.eye('eyeL', (-.47, 2.86, .185), .290, 'head', deg=(0, -6, 0), flat=.75, iris='#2ae0d0', pupil=.40, irisr=.56, white='#ffffff', lid='#c8702a', lidopen=34, lidtilt=7, low='#c8702a', lowopen=34, glow=.95, dens=1.2, n=16); f.get('eyeL').contact = 0; f.get('eyeL').line = .5
fatlids(f, (-.47, 2.86, .185), 1.07); f.add('browL', solid(pipe([(-.12, 3.10, .34), (-.42, 3.26, .36), (-.80, 3.22, .27), (-.98, 3.36, .20)], [.060, .105, .080, .018], 7, 8, flat=.7, up=(0, 0, 1))), 'oak2', 'browL', line=.9, contact=.4); f.mirror('browL')
f.add('nose', solid(horn((0, 2.76, .20), (0, 2.46, .44), .15, bend=(0, .03, .05), n=9, rows=5, power=.45)), 'nose', 'head', line=.9, contact=.6)
MC = V3(0, 2.02, .20); f.add('lips', ring((0, 0, 0), .50, .115, 26, 7, (90, 0, 0)).warp(lambda P: P * (1.12, .78, 1) + MC), 'lips', 'head', line=.9, contact=.5)
f.add('hole', merge(turned([(0, .0), (.46, .0), (.50, .05), (0, .06)], 22, deg=(90, 0, 0)).warp(lambda P: P * (1.12, .78, 1) + MC + (0, 0, -.02)), *[ring((0, 0, 0), r, .030, 18, 4, (90, 0, 0)).warp(lambda P: P * (1.12, .78, 1) + MC + (0, 0, .045)) for r in (.34, .17)]), 'rune', 'head', line=.5, contact=0, dens=1.2)
for nme, s, b in (('teethU', 1, 'uplip'), ('teethD', -1, 'jaw')): f.add(nme, merge(*[rounded((.150, h, .08), .030, (0, 0, 0), (x, 2.02 + s * (h / 2 + .005), .275)) for x, h in ((-.39, .19), (-.235, .29), (-.079, .335), (.079, .335), (.235, .29), (.39, .19))]), 'teeth', b, line=.6, contact=0)
# ---- a crown of table knives, spoons and one fork: he is the only king here
f.add('crown', merge(pipe([(np.sin(a) * .64, 3.70 - .20 * np.sin(a) ** 2, np.cos(a) * .17) for a in np.arange(16) / 16 * TAU], .075, 5, 16, closed=True).zoned('gold'), *[solid(horn((x, 3.66 - .20 * (x / .64) ** 2, .0), (x * 1.42, 3.66 + h, 0), .115, n=6, rows=3, flat=.5, power=.7)).zoned('gold') for x, h in ((-.52, .32), (-.27, .50), (0, .66), (.27, .50), (.52, .32))], *[globe((x * 1.42, 3.68 + h, 0), (.060, .060, .060), 7, 5).zoned(z) for x, h, z in ((-.52, .32, 'lips'), (-.27, .50, 'badge1'), (0, .66, 'lips'), (.27, .50, 'badge1'), (.52, .32, 'lips'))]), 'gold', 'crown', line=.9, contact=.4)
# ---- the tone arm: a jousting lance for a needle
f.add('post', turned([(0, 1.12), (.30, 1.12), (.32, 1.24), (.17, 1.34), (.135, 2.2), (.20, 2.72), (.30, 2.80), (.28, 2.88), (0, 2.90)], 14, at=(PV[0], 0, PV[2]), zones=['gold', 'gold', 'gold', 'oak2', 'oak2', 'gold', 'gold', 'gold']), 'gold', 'top', line=.9, contact=.5, dens=.9)
f.add('arm', merge(globe(tuple(PV), (.24, .24, .24), 12, 8).zoned('gold'), pipe([PV + (.08, .05, -.75), PV, lerp(PV, HD_, .33) + (.18, .16, 0), lerp(PV, HD_, .70) + (.12, .16, 0), HD_ + (.02, .10, -.10)], [.085, .10, .085, .078, .085], 8, 14).zoned('silver'), turned([(0, -.22), (.19, -.22), (.21, -.16), (.21, .16), (.19, .22), (0, .22)], 12, at=tuple(PV + (.08, .05, -.78)), deg=(90, 0, 0)).zoned('oak2'), rounded((.26, .20, .56), .05, (18, -4, 0), tuple(HD_ + (.0, .06, .05))).zoned('gold')), 'silver', 'arm', line=.9, contact=.3)
LD = (TP - BT) / np.linalg.norm(TP - BT); LL = np.linalg.norm(TP - BT); LM = look(LD); Lp = lambda y: BT + LD * y                 # noqa: E731
f.add('lance', merge(turned([(0, 0), (.062, .0), (.074, .10), (.056, .30), (.060, .62)], 9).zoned('strap'), turned([(.060, .60), (.30, .52), (.315, .56), (.13, .82), (.105, .90)], 14).zoned('gold'), turned([(.105, .88), (.120, 1.05), (.085, 1.9), (.045, LL - .30), (.040, LL - .28)], 10).zoned('stripe'), turned([(.070, LL - .30), (.058, LL - .22), (0, LL)], 8).zoned('silver')).at((0, 0, 0), R=LM).at(tuple(BT)), 'stripe', 'lance', line=.9, contact=.3)
f.add('eyelet', ring(tuple(BT + (0, -.02, .03)), .085, .026, 12, 5, (0, 0, 90)), 'gold', 'lance', line=.6, contact=.2)
f.add('chain', links([BT + (0, -.09, .03), HN + (0, .17, 0)], .15, .017, 4, 7), 'silver', 'chain', line=.5, contact=0)
f.add('handle', merge(pipe([HN + (-.21, 0, 0), HN + (.21, 0, 0)], .040, 8, 3).zoned('yellow'), *[globe(HN + (s * .215, 0, 0), (.055, .060, .060), 7, 5).zoned('yellow') for s in (-1, 1)], *[pipe([HN + (s * .17, .02, 0), HN + (s * .10, .13, 0), HN + (0, .175, 0)], .024, 5, 3).zoned('yellow') for s in (-1, 1)], ring(tuple(HN + (0, .20, 0)), .050, .018, 9, 4, (90, 0, 0)).zoned('gold')), 'yellow', 'handle', line=.8, contact=.3, dens=1.5)

f.coat('oak', '#d8742a', shade='#7a1f5a', hi='#ffd08a', shine=.08, **N0); f.coat('oak2', '#8a3a1a', shade='#4a1050', hi='#ffb070', **N0); f.coat('under', '#6a2a50', shade='#2a0a40', light=0, **N0); f.coat('dark', '#24104a', shade='#120628', light=0, **N0); f.coat('gold', '#ffc22a', shade='#c04a1c', hi='#fff8c0', shine=.35, glow=.05, **N0); f.coat('silver', '#c8d8f4', shade='#5a4ab8', hi='#ffffff', shine=.4, **N0)
f.coat('vinyl', '#2a1670', shade='#170a4a', hi='#5a3ad0', shine=.02, dots=.3, light=0, **N0); f.coat('label', '#ffb02a', shade='#e0403a', hi='#fff2b8', shine=.04, dots=.8, **N0); f.coat('label2', '#ff5a8a', shade='#a01a6a', light=0, **N0); f.coat('back', '#a03a8a', shade='#4a1060', **N0); f.coat('nose', '#ff6a3a', shade='#b01a4a', hi='#ffe0a0', shine=.25, **N0); f.coat('lips', '#ff3f8f', shade='#a0106a', hi='#ffd0e8', shine=.35, **N0)
f.coat('teeth', '#fffdf0', shade='#ffd8a8', glow=1., ao=0, crease=0, line=.35, light=0, dots=0, **N0); f.coat('roast', '#e8823a', shade='#9a2a2a', hi='#ffe0a0', shine=.4, **N0); f.coat('cream', '#fff6e0', shade='#e0b0c0', **N0); f.coat('strap', '#5a22a8', shade='#2a0a6a', **N0); f.coat('stripe', '#ffffff', shade='#a8b0f0', hi='#ffffff', shine=.15, **N0); f.coat('yellow', '#ffe11a', shade='#ff9a1a', hi='#ffffff', shine=.2, glow=.45, **N0); hotrune(f, 'rune')
[(setattr(f.coats_[b], 'light', 0), setattr(f.coats_[b], 'shine', .05)) for b in ('lidL', 'lowL')]; BADGE = [('#ffffff', '#b8a8f0'), ('#3ad0ff', '#2a4ad0'), ('#9a5aff', '#4a1aa8'), ('#5af0a0', '#1a9a9a'), ('#ff8a2a', '#c02a4a')]; [f.coat('badge%d' % k, c, shade=s, hi='#ffffff', shine=.12, **N0) for k, (c, s) in enumerate(BADGE)]


@f.under
def pattern(t):
    P = t.P; r = np.hypot(P[:, 0], P[:, 2]); v = t.at('disc') * t.at('vinyl') * (P[:, 1] > 1.12); g = t.noise(.9, 2, 4); t.fill(v * (np.abs(np.mod(r / .105, 1) - .5) < .11), '#170a4a'); t.fill(v * (np.abs(r - 2.05) < .05), '#4a2ab0'); t.fill(v * (np.abs(r - 2.98) < .05), '#4a2ab0'); a = np.arctan2(P[:, 0], P[:, 2])
    for c, w, q in (('#6a4af0', .20, .3), ('#ff5ab0', .09, .52), ('#4ae0ff', .07, .16)): t.fill(v * (np.abs(np.mod((a - q) / np.pi + .5, 1) - .5) * np.pi < w) * (np.abs(np.mod(r / .105, 1) - .5) >= .11) * .75, c)      # light on the grooves: a bow tie of color
    w = t.at('rim') * t.at('oak'); t.fill(w * t.edge(np.abs(np.mod(P[:, 1] * 9 + .5 * t.noise(1.6, 3, 2) * 2.2 + .12 * np.sin(a * 7), 1) - .5) * .11 - .012), '#b0502a')
    L = t.at('label') * (P[:, 2] > 0); d = P - FC; q = np.hypot(d[:, 0], d[:, 1]); b = np.arctan2(d[:, 0], d[:, 1] + .5); t.fill(L * (np.abs(np.mod(b / TAU * 18, 1) - .5) < .25), '#ffd04a'); t.fill(L * t.edge(np.abs(q - 1.02) - .035), '#ff4a8a')
    t.fill(L * t.edge(np.hypot(np.abs(P[:, 0]) - .78, P[:, 1] - 2.34) - .15) * .9, '#ff6a5a'); K = t.at('label2'); t.fill(K * (np.abs(np.mod(a / TAU * 24, 1) - .5) < .25), '#ffd04a'); t.fill(t.at('back') * (np.abs(np.mod(q / .16, 1) - .5) < .22), '#7a2a90'); s = t.at('lance') * t.at('stripe'); x = (P - BT) @ LD; an = np.arctan2(P[:, 0] - (BT + x[:, None] * LD)[:, 0], P[:, 1] - (BT + x[:, None] * LD)[:, 1]); t.fill(s * (np.mod(x / .42 + an / TAU, 1) < .5), '#ff4a7a')


@f.over
def ink(t):
    P = t.P
    for k in range(10):                                                                                                           # chalk marks of guests who got off the hard way
        pass
    a = np.degrees(np.arctan2(P[:, 0], P[:, 2])) % 360; u = np.abs((a - 18 + 18) % 36 - 18) * np.pi / 180 * 4.02; B = t.at(*['badge%d' % k for k in range(5)]) * (np.hypot(P[:, 0], P[:, 2]) > 3.95); k5 = np.floor((a - 18 + 18) / 36).astype(int) % 5; y = P[:, 1] - .965
    marks = [np.hypot(u, y) - .058, np.minimum(np.abs(u) - .022, 9.) , np.abs(y) - .026, np.abs(u - .05 - .35 * y) - .020, np.abs(np.hypot(u, y) - .060) - .016]
    for k, m in enumerate(marks): t.fill(B * (k5 == k) * t.edge(m), ['#ffb02a', '#fff6e0', '#ffd04a', '#1a4a8a', '#ffe07a'][k])


# ------------------------------------------------------------------------------------------------ poses
UP = -13.
def table(p, spin=0., arm=1., face=1., open_=0., tilt=0.):                                                                        # noqa: E302
    """spin = record in degrees, arm = 1 up .. 0 the lance in the groove, face = 1 stands .. 0 lies flat, open_ = mouth, tilt + = front edge down."""
    p.rot('top', tilt); p.rot('disc', 0, spin)
    for k, q in enumerate(LP): y = p.where('top', (q[0], .74, q[2]))[1]; p.size('leg%d' % (k + 1), 1, max(.2, y / .74), 1)
    p.rot('arm', UP * arm, 0, 0); b = p.where('lance', BT + (0, -.02, .03)); put(p, 'chain', b); h = V3(b[0], lerp(1.02, 1.45, np.clip(arm, 0, 1.2)), b[2]); put(p, 'handle', h); d = h + V3(0, .20, 0) - b; L0 = BT + V3(0, -.02, .03) - HN - (0, .20, 0); p.turn('chain', look(d) @ look(-L0).T); p.size('chain', 1, np.linalg.norm(d) / np.linalg.norm(L0), 1)
    if face < 1: q = 1 - face; p.rot('head', -88 * q); p.move('head', y=-.02 * q, z=1.36 * q); p.size('crown', 1, max(.02, face), max(.05, face))
    p.size('uplip', 1, max(.04, 1 - open_), 1); p.size('jaw', 1, max(.04, 1 - open_), 1); p.move('uplip', y=.30 * open_); p.move('jaw', y=-.30 * open_); return p


def brows(p, a=0., y=0.): p.rot('browL', 0, 0, -a); p.rot('browR', 0, 0, a); p.move('browL', y=y); p.move('browR', y=y); return p   # a + = angry
def lids(p, k): [p.rot(b, 62 * k) for b in ('lidL', 'lidR')]; return p                                                            # noqa: E302


SW = [(['crown'], 3.0, .2, .3)]
def idle(p, t, u, n=1, w=1.): table(p, 360 * n * u); p.rot('head', 2 * wave(u, 2), 7 * wave(u, 1), 5 * w * wave(u, 2, .2)); p.move('head', y=.03 * abs(wave(u, 4))); brows(p, 4 + 4 * wave(u, 1)); blink(p, u, .30, .325); blink(p, u, .72, .745); return p      # noqa: E302


f.clip('idle', 8.0, loop=True, fn=idle, follow=SW)
f.clip('move', 2.0, loop=True, fn=lambda p, t, u: (table(p, 360 * u), p.rot('head', 5 + 3 * wave(u, 2), 9 * wave(u, 1), 10 * wave(u, 2, .2)), p.move('head', y=.06 * abs(wave(u, 4))), brows(p, 12), table_mouth(p, .12 + .10 * abs(wave(u, 4)))), follow=SW)
def table_mouth(p, o): p.size('uplip', 1, max(.04, 1 - o), 1); p.size('jaw', 1, max(.04, 1 - o), 1); p.move('uplip', y=.30 * o); p.move('jaw', y=-.30 * o); return p      # noqa: E302,E305


f.clip('fast', .8, loop=True, fn=lambda p, t, u: (table(p, 360 * u), p.rot('head', 14 + 3 * wave(u, 2), 0, 8 * wave(u, 1)), p.move('head', y=.05 * abs(wave(u, 2))), brows(p, 20, -.04), table_mouth(p, .35), p.rot('top', .8 * wave(u, 1), 0, .8 * wave(u, 1, .25)), p.rot('eyeL', 0, 0, 0)), follow=SW)
f.clip('sleep', 4.0, loop=True, fn=lambda p, t, u: (table(p, 0, 1, 0), lids(p, 1), p.move('head', y=.012 * wave(u, 1)), p.move('browL', z=.0)), follow=SW[:0])
f.clip('wake', 1.8, fn=lambda p, t, u: (lambda s: (table(p, 0, 1, min(s, 1)), p.rot('head', 14 * (s - 1) * (s > 1), 8 * np.sin(t * 40) * bump(t, 1.1, 1.6)), lids(p, 1 - key(t, (0, 0), (.25, .5), (.45, .15), (.6, .5), (1.0, .4), (1.12, 1.2, 'out'), (1.8, 1))), table_mouth(p, .9 * bump(t, 1.06, 1.7)), brows(p, 16 * ramp(t, 1.0, 1.2) - 12 * ramp(t, 1.4, 1.8)), p.move('top', y=-.06 * bump(t, 1.05, 1.3)), p.rot('root', 0, 0, 1.2 * np.sin(t * 30) * bump(t, .55, 1.0))))(key(t, (0, 0), (.55, 0), (.72, .10), (.86, .06), (1.08, 1.06, 'in'), (1.25, .97), (1.45, 1), (1.8, 1))), events=dict(shock=1.10), follow=SW)
f.clip('spawn', 1.2, fn=lambda p, t, u: (lambda h, k: (table(p, 540 * (1 - ramp(t, 0, 1.15))), p.size('root', key(t, (0, .02), (.14, 1), (1.2, 1))), p.move('root', y=5. * h), p.squash('top', 1 - .12 * k), table_mouth(p, .8 * bump(t, .38, 1.0)), brows(p, 14 * k), p.rot('root', 0, 0, 6 * h)))(key(t, (0, 1), (.45, 0, 'in'), (1.2, 0)), key(t, (0, 0), (.44, 0), (.52, 1, 'out'), (.75, -.3), (1.0, 0), (1.2, 0))), events=dict(land=.45), follow=SW)
f.clip('hurt', .28, fn=lambda p, t, u: (lambda h: (table(p, 0), p.rot('head', -16 * h, 10 * h, 8 * h), lids(p, .7 * h), table_mouth(p, .5 * h), brows(p, -14 * h, .05 * h), p.rot('top', -1.5 * h)))(hit(u)), follow=SW)
f.clip('stun', 1.8, loop=True, fn=lambda p, t, u: (table(p, 0, 0, 1, 1), p.rot('head', 8 * wave(u, 1), 10 * wave(u, 1, .25), 9 * wave(u, 1, .5)), spin_eyes(p, u, 24, 2), brows(p, -16, .06), p.rot('top', 1.2 * wave(u, 1), 0, 1.2 * wave(u, 1, .25))), follow=SW)
f.clip('taunt', 1.4, fn=lambda p, t, u: (lambda k: (table(p, 360 * key(t, (0, 0), (.2, -.05), (1.15, 1, 'ease'), (1.4, 1))), p.rot('head', -6 * k, 360 * key(t, (0, 0), (.2, -.04), (.85, 1, 'out'), (1.4, 1)), 8 * k * np.sin(t * 14)), table_mouth(p, .45 * k * abs(np.sin(t * 13))), lids(p, .3 * k), brows(p, -8 * k, .05 * k)))(key(t, (0, 0), (.25, 1, 'back'), (1.1, 1), (1.4, 0))), follow=SW)


def scratch(p, t, u):
    a = key(t, (0, 0), (.14, 20), (.30, -75, 'out'), (.50, -60), (.70, 40, 'out'), (.90, 26), (1.10, -80, 'out'), (1.6, 0)); v = bump(t, .2, .45) + bump(t, .6, .85) + bump(t, 1.0, 1.3); table(p, a); p.rot('head', 8 * v, -a * .30, a * .16); brows(p, 18); table_mouth(p, .5 * v); p.rot('top', 0, 0, a * .02); p.rot('eyeL', 0, -a * .25); p.rot('eyeR', 0, -a * .25); return p


f.clip('scratch', 1.6, fn=scratch, events=[(.30, 'shock'), (.70, 'shock'), (1.10, 'shock')], follow=SW)
f.clip('tell_tilt', .9, fn=lambda p, t, u: (lambda k, s: (table(p, 0, 1, 1, 0, -10 * k + .5 * s), p.move('top', y=.10 * k), p.rot('head', -14 * k, 0, 3 * s), brows(p, 22 * k, -.03 * k), table_mouth(p, .5 * k)))(key(t, (0, 0), (.40, 1, 'back'), (.9, 1)), tremble(t, .45, .55, .9)), follow=SW)
f.clip('do_tilt', 1.1, fn=lambda p, t, u: (lambda a, k: (table(p, 0, 1, 1, 0, a), p.move('top', y=.10 * k - .04 * bump(t, .2, .5)), p.rot('head', 1.4 * a), brows(p, 22 * max(k, bump(t, 0, 1.0))), table_mouth(p, .5 * k + .9 * bump(t, .2, .8))))(key(t, (0, -10), (.12, -11), (.25, 9, 'in'), (.36, 7.6), (.46, 9), (.70, 8), (1.1, 0)), key(t, (0, 1), (.12, 1), (.25, 0, 'in'), (1.1, 0))), events=dict(strike=.25), follow=SW)
def shutdisc(t): return 220 * (1 - (1 - min(t / .55, 1)) ** 1.) * (t < .55) + 220 * (t >= .55)                                    # noqa: E302
f.clip('needle', 1.2, fn=lambda p, t, u: (lambda a, j: (table(p, 360 * key(t, (0, 0), (.55, 1, 'lin'), (1.2, 1)) + 5 * j, a, 1, key(t, (0, 0), (.62, 0), (.80, 1, 'out'), (1.2, 1))), p.rot('head', 22 * bump(t, .52, .95), 0, 10 * j), lids(p, -.25 * bump(t, .3, .8)), brows(p, -18 * ramp(t, .5, .7), .08 * ramp(t, .5, .7)), p.rot('top', 2.0 * bump(t, .53, .85) + .7 * j)))(key(t, (0, 1), (.10, 1.05), (.52, 0, 'in'), (.60, .07), (.70, 0), (1.2, 0)), np.sin(t * 46) * bump(t, .54, 1.15)), events=dict(crack=.55), follow=SW)      # noqa: E305
f.clip('stuck', 1.6, loop=True, fn=lambda p, t, u: (lambda j: (table(p, 7 * j, .02 * abs(j), 1, 1), p.rot('head', 5 + 4 * wave(u, 1), 9 * j, 6 * wave(u, 2)), spin_eyes(p, u, 14, 2), brows(p, -18, .08), p.rot('top', .4 * j)))((lambda x: (x * 6 % 1. - (x * 6 % 1. > .7) * ((x * 6 % 1.) - .7) / .3 * .7) if True else 0)(u)), follow=SW)
f.clip('free', 1.0, fn=lambda p, t, u: (lambda a, o: (table(p, -30 * bump(t, .1, .6), a, 1, o), p.rot('head', -12 * bump(t, .25, .75), 0, 6 * np.sin(t * 30) * bump(t, 0, .4)), brows(p, -18 * o + 14 * bump(t, .4, 1.), .08 * o), lids(p, .5 * bump(t, .0, .3))))(key(t, (0, 0), (.24, -.05), (.44, 1.25, 'out'), (.60, .92), (.75, 1.04), (.9, 1), (1., 1)), key(t, (0, 1), (.40, 1), (.52, 0, 'in'), (1., 0))), events=dict(open=.40), follow=SW)
f.clip('sing', 1.6, fn=lambda p, t, u: (lambda k: (table(p, 90 * ramp(t, 0, 1.6) * 0, 1, 1, k), p.rot('head', -10 * k + 3 * k * np.sin(t * 36), 0, 7 * k * np.sin(t * 9)), p.squash('head', 1 + .03 * k * np.sin(t * 36)), brows(p, -14 * k, .10 * k), lids(p, .45 * k)))(key(t, (0, 0), (.14, -.0), (.30, 1, 'out'), (1.25, .9), (1.6, 0))), events=dict(fire=.30), follow=SW)


def die(p, t, u):                                                                                                                 # runs down, wobbles like a dropped plate, and is a table again
    s = 420 * (1 - (1 - min(t / 1.6, 1)) ** 2); w = key(t, (0, 0), (.25, 4), (1.0, 3), (1.7, 0), (2.2, 0)); fall = key(t, (0, 1), (.9, 1), (1.02, 1.05), (1.45, 0, 'in'), (1.55, .06), (1.68, 0), (2.2, 0)); a = 16 * t * (1 + t * .5); table(p, s, key(t, (0, 0), (.3, 0), (2.2, 0)), min(fall, 1), key(t, (0, 1), (.8, 1), (1.3, .3), (2.2, 0)), w * np.sin(a)); p.rot('top', 0, 0, w * np.cos(a)); spin_eyes(p, t / 2.2, 24 * (1 - ramp(t, .8, 1.3)), 3); lids(p, ramp(t, .9, 1.4)); brows(p, -20 * (1 - ramp(t, 1.2, 1.5)), 0); p.rot('head', 0, 0, 16 * np.sin(t * 9) * (1 - ramp(t, .5, 1.1))); return p


f.clip('die', 2.2, fn=die, events=dict(land=1.45), follow=SW)
manyhits(); f.hit('top', 'capsule', (4.0, .1), (0, .26, 0)) if False else None
[f.hit('top', 'box', (x, .50, z), (0, .26, 0)) for x, z in ((5.9, 5.9), (7.2, 4.3), (4.3, 7.2), (8.0, 2.3), (2.3, 8.0))]; f.hit('head', 'capsule', (.62, 2.7), (0, 1.36, 0)); f.hit('head', 'box', (2.40, 1.9, .42), (0, 1.36, 0)); f.hit('head', 'sphere', .48, (0, .85, .12), 'weak', when='open'); f.hit('crown', 'box', (1.5, .75, .4), (0, .30, 0)); f.hit('root', 'box', (5.0, .74, 5.0), (0, .37, 0), 'armor'); f.hit('arm', 'capsule', (.20, .5), (0, -.4, 0), 'armor'); f.hit('lance', 'box', (.35, 1.1, 2.7), (0, -.35, .20), 'armor'); f.hit('handle', 'sphere', .28, (0, .05, 0), 'soft')
f.point('mouth', 'head', (0, 2.02, .36), model=True); f.point('hole', 'head', (0, 2.02, .24), model=True); f.point('handle', 'handle', tuple(HN), model=True); f.point('needle', 'lance', tuple(TP), model=True); [f.point('seat%d' % (k + 1), 'disc', tuple(SP[k] + (0, .12, 0)), model=True) for k in range(5)]

if __name__ == '__main__': f.main()

"""VACUUM TUBE: a cleaning robot as wide as a house, with a ginger brush for a moustache, a dustpan for a jaw and a crown of five radio valves. He rams, spins his brushes, sucks, spits and throws lightning;
each valve sleeps under a tin cap and comes out for the bolt and when he has run hot. In the end you ride him: the middle of the crown is flat and hardly moves."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))                                                    # noqa: E401,E702
from _f10 import *                                                                                                                # noqa: F401,F403
from _f10 import closed as turned                                                                                                # noqa: E402   the one that closes every ring

manyhits()
f = Foe('vacuumtube', 'VACUUM TUBE', 'Cleans up. Starts with you.', floor=FLOOR, size=5.4, radius=6.5, height=5.4, tex=2048, pen=.030, accent='#ff8a3a', stats=dict(hp=3400, speed=5.), stride=6., aim='', outline=2.6, pitch=4)
C = V3(0, 1.40, 0); f.bone('root', None, (0, 0, 0)); f.bone('body', 'root', tuple(C)); f.bone('crown', 'body', (0, 2.9, 0))
f.bone('jaw', 'body', (0, .34, 6.12)); f.bone('tongue', 'body', (0, .72, 4.9)); f.bone('tongue1', 'tongue', (0, .78, 5.9)); f.bone('tongue2', 'tongue1', (0, .78, 6.7)); f.bone('swirl', 'body', (0, 1.02, 4.42)); f.bone('nose', 'body', (0, 2.28, 6.4)); f.bone('roller', 'body', (0, .62, 3.2))
POL = lambda a, y, R: V3(np.sin(np.radians(a)) * R, y, np.cos(np.radians(a)) * R)                                                  # noqa: E731   a place on the round body: degrees from the front, height, distance
BA = 50.; BD = lambda s: POL(s * BA, 0, 1.)                                                                                        # noqa: E731   the side brushes come out along this line
for s, q in ((-1, 'L'), (1, 'R')):
    f.bone('must' + q, 'body', tuple(POL(s * 3, 1.95, 6.7))); f.bone('curl' + q, 'must' + q, tuple(POL(s * 27, 1.78, 6.85))); f.bone('brow' + q, 'body', (s * 1.30, 4.02, 5.55)); f.bone('knob' + q, 'body', (s * 6.35, 1.55, 0)); f.bone('wheel' + q, 'body', (s * 4.9, .95, -.6))
    f.bone('slide' + q, 'body', tuple(POL(s * BA, .50, 5.75))); f.bone('brush' + q, 'slide' + q, tuple(POL(s * BA, .50, 5.75)))
VA = [180 + 72 * i for i in range(-2, 3)]; VP = [POL(a, 3.05, 2.18) for a in VA]                                                    # valve 1 .. 5 from his left round the back to his right; the gap is in front
for i, q in enumerate(VP): f.bone('valve%d' % (i + 1), 'crown', tuple(q)); f.bone('cap%d' % (i + 1), 'crown', tuple(q))
TLP = [V3(0, 1.75, -6.3), V3(.5, 1.0, -7.5), V3(.9, .30, -8.6), V3(.2, .52, -9.9)]; [f.bone('tail%d' % i, 'body' if i == 0 else 'tail%d' % (i - 1), tuple(TLP[i])) for i in range(3)]

# ---- the disc
PR = [(0, .46), (5.3, .46), (5.9, .52), (6.28, .80), (6.46, 1.25), (6.46, 1.75), (6.32, 2.18), (6.02, 2.50), (5.5, 2.72), (4.7, 2.84), (0, 2.90)]
S = Sculpt(res=.105, zone='tin', bone='body'); S.add(lathe((0, 0, 0), PR, .05)); S.pair(ell((-1.42, 2.55, 5.05), (1.10, .75, 1.10)), .35); S.add(ell((0, 1.95, 6.05), (1.6, .55, .62)), .30)
S.cut(box((0, 1.02, 6.4), (2.28, .70, 2.05), .34), .10, 'maw'); S.cut(cyl((0, 2.9, 0), 1.75, .5, .05), .02); f.sculpt('body', S, tris=3600, weights='body', contact=.5, dens=.95)
f.add('belt', ring((0, 2.36, 0), 6.20, .105, 56, 6), 'chrome', 'body', line=.8, contact=.4, dens=.6); f.add('skirt', ring((0, .60, 0), 6.06, .17, 56, 6), 'rubber', 'body', line=.8, contact=.3, dens=.5)
f.add('knobL', turned([(0, -.1), (.82, -.1), (.86, .10), (.80, .22), (.62, .26), (.56, .52), (.42, .60), (0, .62)], 18, at=(-6.35, 1.55, 0), axis=(-1, .10, 0), shape=lambda a, y: 1 + .05 * np.cos(9 * a) * (y < .23)), 'brass', 'knobL', line=.9, contact=.5); f.mirror('knobL')
f.add('mark', rounded((.10, .10, .46), .04, at=(-7.0, 1.98, 0), deg=(0, 0, -6)), 'dark', 'knobL', line=.5, contact=0); f.mirror('mark')

# ---- wheels, the brush roller below, the fan at the end of the mouth
f.add('wheelL', turned([(0, -.34), (.55, -.34), (.90, -.30), (.95, -.18), (.95, .18), (.90, .30), (.55, .34), (.50, .22), (.18, .22), (0, .30)], 18, at=(-4.9, .95, -.6), axis=(-1, 0, 0), zones=['hub'] + ['rubber'] * 5 + ['hub'] * 3), 'rubber', 'wheelL', line=.9, contact=.3, dens=.7); f.mirror('wheelL')
f.add('roller', pipe([(-2.5, .62, 3.2), (2.5, .62, 3.2)], .50, 10, 9, cap='flat'), 'roller', 'roller', line=.8, contact=.2, dens=.6)
f.add('swirl', turned([(0, -.05), (.62, -.05), (.62, .04), (0, .10)], 20, at=(0, 1.02, 4.42), axis=(0, 0, 1)), 'fan', 'swirl', line=.6, contact=0, dens=1.)

# ---- a dustpan for a jaw, eight teeth like a comb
AR = np.linspace(-20.5, 20.5, 11)
f.add('jaw', sheet(lambda u, v: np.stack([np.sin((u - .5) * np.radians(41)) * (6.56 + .10 * np.sin(np.pi * v)), .30 + .84 * v, np.cos((u - .5) * np.radians(41)) * (6.56 + .10 * np.sin(np.pi * v))], 1), 12, 4, .12, zones=('pan', 'maw')), 'pan', 'jaw', line=.9, contact=0)
f.add('lip', pipe([POL(a, 1.16, 6.60) for a in AR], .15, 8, 12), 'rubber', 'jaw', line=.9, contact=.3)
TA = np.linspace(-15.5, 15.5, 6); f.add('teethU', merge(*[rounded((.50, .56, .17), .07, taper=.86, deg=(180, 0, 0)).at(deg=(0, a, 0)).at(pos=POL(a, 1.45, 6.33)) for a in TA]), 'tooth', 'body', line=.45, contact=0, dens=1.3)
f.add('teethD', merge(*[rounded((.46, .34, .16), .06, taper=.86).at(deg=(0, a, 0)).at(pos=POL(a, 1.28, 6.42)) for a in (-9.3, 9.3)]), 'tooth', 'jaw', line=.45, contact=0, dens=1.3)
f.add('tongue', pipe([(0, .70, 4.7), (0, .74, 5.3), (0, .78, 5.9), (0, .78, 6.5), (0, .76, 7.1), (0, .74, 7.45)], [.13, .13, .13, .13, .12, .10], 9, 12, flat=5.6, up=(0, 1, 0)), 'carpet', Chain(['tongue', 'tongue1', 'tongue2'], (0, .74, 7.45), .4), line=.8, contact=0)
f.add('fringe', merge(*[horn((x, .74, 7.40), (x * 1.08, .70, 7.74), .075, n=4, rows=2, flat=.6) for x in np.linspace(-.62, .62, 8)]), 'tassel', 'tongue2', line=.5, contact=0)

# ---- the moustache: a fat brush that curls up at the ends
MA = [-1.0, -8, -17, -26, -34, -40.5, -44, -43]; MY = [1.98, 1.90, 1.75, 1.76, 2.0, 2.45, 2.92, 3.22]; MR = [6.72, 6.86, 6.90, 6.88, 6.86, 6.90, 6.95, 6.92]; MT = [.24, .47, .52, .45, .34, .23, .13, .04]; MP = [POL(*q) for q in zip(MA, MY, MR)]
mus = lambda V: (lambda k: {'mustL': 1 - k, 'curlL': k})(ss(-.0, 1., np.clip((-np.degrees(np.arctan2(V[:, 0], V[:, 2])) - 16) / 18, 0, 1)))                                                    # noqa: E731
fr = []
for a, l, w in ((-2.5, .46, .17), (-6, .60, .21), (-9.8, .68, .23), (-13.6, .70, .24), (-17.4, .68, .24), (-21.2, .62, .23), (-25, .56, .21), (-28.8, .48, .19), (-32.4, .40, .17), (-35.6, .32, .14)): y = np.interp(-a, [-q for q in MA[:-1]], MY[:-1]); r = np.interp(-a, [-q for q in MA[:-1]], MT[:-1]); b = POL(a, y - r * .50, 6.93); fr.append(horn(b, b + V3(0, -l, 0) + POL(a - 90, 0, .10 + .20 * l) + POL(a, 0, .06), w, tuple(POL(a - 90, 0, -.16)), n=5, rows=4, flat=.55))
f.add('mustL', merge(pipe(MP, MT, 10, 17, flat=.80, up=(0, 1, 0)), *fr), 'ginger', mus, line=.9, contact=.35, dens=1.1); f.mirror('mustL')
f.add('nose', globe((0, 2.30, 6.72), (.50, .46, .46), 16, 10), 'nose', 'nose', line=.9, contact=.4)

# ---- eyes on the edge like a frog's, bristles for brows
f.eye('eyeL', (-1.32, 3.02, 5.42), .86, 'body', deg=(4, -4, 0), flat=.86, iris='#35c8ff', pupil=.38, irisr=.62, white='#fffdf0', lid='#12b0a4', lidopen=28, low='#12b0a4', lowopen=44, lidtilt=-12, glow=.35, n=18, dens=1.3); f.get('eyeL').contact = 0; puffy(f, k=1.10)
for z in ('lidL', 'lowL'): c = f.coats_[z]; c.shine = 0; c.line = .5; c.ao = .2; c.dots = .2; c.solid = 0; c.light = 0
BW = [(-.40, 3.78, 5.92), (-.90, 4.02, 5.98), (-1.55, 4.14, 5.86), (-2.22, 4.02, 5.50)]
f.add('browL', merge(pipe(BW, [.12, .20, .19, .07], 8, 8), *[horn(V3(x, y + .04, z), V3(x, y + .04, z) + V3(dx, h, -.10), .12, n=5, rows=2, flat=.6) for x, y, z, dx, h in ((-.62, 3.90, 5.95, .02, .36), (-.95, 4.03, 5.97, -.06, .44), (-1.28, 4.09, 5.92, -.12, .44), (-1.62, 4.12, 5.84, -.20, .40), (-1.94, 4.07, 5.68, -.26, .32))]), 'ginger', 'browL', line=.9, contact=.3); f.mirror('browL')

# ---- side brushes: three long arms of bristles on a rod that slides out of him
for s, q in ((-1, 'L'),):
    c = POL(s * BA, .50, 5.75); arms = []
    for k in range(3):                                                                                                            # a broom: a wooden back, seven tufts that sweep the floor
        a = 120 * k + 20; d = POL(a, 0, 1.); e = POL(a + 90, 0, 1.); arms.append(rounded((.34, .24, 1.75), .06).at(deg=(0, a, 0)).at(pos=c + d * 1.27 + V3(0, .17, 0)).zoned('pan')); arms += [horn(c + d * (.52 + .26 * j) + V3(0, .16, 0), c + d * (.50 + .30 * j) - e * (.16 + .03 * j) + V3(0, -.38, 0), .165, n=5, rows=3, flat=.8, power=.35) for j in range(7)]
    f.add('brushL', merge(turned([(0, -.26), (.42, -.26), (.46, -.10), (.44, .20), (.26, .38), (0, .42)], 12, at=tuple(c)).zoned('chrome'), *arms), 'ginger', 'brushL', line=.8, contact=.2, dens=.75)
    f.add('rodL', pipe([c + V3(0, .12, 0), c - BD(s) * 3.4 + V3(0, .12, 0)], .13, 8, 2, cap='flat'), 'chrome', 'slideL', line=.7, contact=0, dens=.5)
f.mirror('brushL', 'rodL')

# ---- the crown: a gold ring, five valves under tin caps, a flat place in the middle with two handles
f.add('crown', turned([(1.42, 2.78), (1.42, 3.02), (1.52, 3.09), (2.86, 3.09), (3.00, 3.00), (3.04, 2.80), (1.42, 2.78)], 40), 'gold', 'crown', line=1., contact=.5, dens=.9)
f.add('points', merge(*[merge(horn(POL(a, 3.02, 2.80), POL(a, 4.02, 3.10), .36, n=8, rows=3, flat=.6, up=tuple(POL(a, 0, 1.))), globe(POL(a, 4.06, 3.11), (.15, .15, .15), 9, 6)) for a in [0, 72, 144, 216, 288]]), 'gold', 'crown', line=.9, contact=.4)
f.add('deck', turned([(0, 2.72), (1.44, 2.72), (1.44, 2.96), (0, 2.98)], 30), 'deck', 'crown', line=.6, contact=.4, dens=1.3)
f.add('posts', merge(*[merge(pipe([(s * .62, 2.9, 1.12), (s * .62, 3.60, 1.16), (s * .56, 3.86, 1.10)], .055, 7, 5)) for s in (-1, 1)], pipe([(-.62, 3.35, 1.15), (.62, 3.35, 1.15)], .045, 6, 3)), 'chrome', 'crown', line=.7, contact=.4)
f.add('grips', merge(*[pipe([(s * .80, 3.88, 1.09), (s * .30, 3.88, 1.09)], .078, 9, 5) for s in (-1, 1)]), 'yellow', 'crown', line=.8, contact=.3, dens=1.6)
VL = [(0, .06), (.40, .06), (.40, .30), (.34, .36), (.36, .50), (.47, .85), (.49, 1.45), (.44, 1.80), (.27, 2.06), (.10, 2.16), (.07, 2.30), (0, 2.34)]; CP = [(0, 0), (.58, 0), (.60, .10), (.575, .20), (.575, 1.75), (.50, 2.04), (.30, 2.28), (.15, 2.33), (.15, 2.43), (0, 2.46)]
for i, q in enumerate(VP): f.add('valve%d' % (i + 1), turned(VL, 14, at=tuple(q), zones=['bake', 'bake', 'bake'] + ['hot'] * 8), 'hot', 'valve%d' % (i + 1), line=.8, contact=.2, dens=1.25); f.add('cap%d' % (i + 1), turned(CP, 14, at=tuple(q)), 'chrome', 'cap%d' % (i + 1), line=.9, contact=.3, dens=1.)
f.add('sockets', merge(*[turned([(.44, 0), (.68, 0), (.68, .12), (.60, .20), (.44, .20), (.44, 0)], 16, at=tuple(q - (0, .02, 0))) for q in VP]), 'dark', 'crown', line=.7, contact=.4)

# ---- the window over the dust, the cord
f.add('window', turned([(1.36, 2.72), (1.62, 2.74), (1.62, 2.88), (1.50, 2.98), (1.36, 2.96), (1.36, 2.72)], 26, at=(0, 0, -4.45)), 'chrome', 'body', line=.8, contact=.4); f.add('glass', turned([(0, 2.80), (1.38, 2.80), (1.38, 2.94), (1.10, 3.16), (.62, 3.30), (0, 3.34)], 22, at=(0, 0, -4.45)), 'glass', 'body', line=.8, contact=.2, dens=1.1)
f.add('cord', pipe(TLP[:1] + [V3(.18, 1.55, -6.9)] + TLP[1:3] + [V3(.75, .26, -9.3)] + TLP[3:], .13, 7, 18), 'dark', Chain(['tail0', 'tail1', 'tail2'], tuple(TLP[3])), line=.8, contact=.3, dens=.7); f.add('plug', merge(turned([(0, -.1), (.20, -.1), (.36, .12), (.38, .55), (.32, .64), (0, .66)], 10, at=tuple(TLP[3]), axis=(-.35, .25, -.9)), *[pipe([TLP[3] + V3(-.35, .25, -.9) * .6 + V3(s * .17, 0, -.06 * s), TLP[3] + V3(-.35, .25, -.9) * 1.12 + V3(s * .17, 0, -.06 * s)], .062, 6, 2).zoned('chrome') for s in (-1, 1)]), 'dark', 'tail2', line=.8, contact=.3)

f.coat('tin', '#12a89c', shade='#0a3a78', hi='#b8fff0', shine=.30, dots=.7, **N0); f.coat('chrome', '#d4dcff', shade='#5250b0', hi='#ffffff', shine=.8, **N0); f.coat('rubber', '#3a2470', shade='#150c44', hi='#9a88f0', shine=.25, **N0); f.coat('dark', '#33207a', shade='#150c44', hi='#9a88f0', shine=.3, **N0); f.coat('brass', '#ffb62e', shade='#a0402a', hi='#fff0b0', shine=.7, **N0)
f.coat('gold', '#ffb62e', shade='#a0402a', hi='#fff4b8', shine=.8, **N0); f.coat('hub', '#ff8a2a', shade='#a0323a', hi='#ffe0a0', shine=.4, **N0); f.coat('roller', '#ff7a2a', shade='#8a2440', **N0); f.coat('fan', '#7a1a8a', shade='#3a0a5a', light=0, ao=0, crease=0, glow=.5, dots=0, **N0); f.coat('maw', '#4a0a3a', shade='#22041e', light=0, ao=.35, **N0)
f.coat('pan', '#fff0d2', shade='#b06a9a', hi='#ffffff', shine=.2, ao=0, crease=.2, **N0); f.coat('tooth', '#fffbe8', shade='#e8c0b0', hi='#ffffff', light=0, ao=0, crease=0, solid=0, dots=.2, glow=.15, **N0); f.coat('carpet', '#e8283a', shade='#7a0a3a', hi='#ff9a8a', **N0); f.coat('tassel', '#ffe2a0', shade='#c07a3a', **N0); f.coat('ginger', '#ff6a1a', shade='#8a1a3a', hi='#ffd08a', shine=.15, dots=.5, **N0)
f.coat('nose', '#8a3ad8', shade='#3a1070', hi='#e0b8ff', shine=.9, **N0); f.coat('deck', '#3a2470', shade='#1a0c4a', hi='#8a78e0', dots=.4, **N0); f.coat('bake', '#4a2050', shade='#1a0828', hi='#c88ae0', shine=.5, **N0); f.coat('glass', '#8fc8e8', shade='#3a5ab0', hi='#ffffff', shine=.9, dots=.3, **N0); yellow(f, 'yellow'); pink(f, 'hot', shine=.6)


@f.under
def pattern(t):
    P = t.P; X, Y, Z = P.T; R = np.hypot(X, Z); A = np.degrees(np.arctan2(X, Z)); m = t.at('tin')
    top = m * (Y > 2.62) * (R < 5.36); t.fill(top, '#fff0d2'); t.fill(m * (Y > 2.55) * t.line(R - 5.36, .05), '#0a3a78'); t.fill(top * t.line(R - 4.86, .035), '#ff8a2a'); t.fill(top * t.line(R - 3.20, .05), '#ff8a2a')
    d = top * (R > 3.55) * (R < 4.55) * (np.abs(A) < 47); t.fill(d, '#ffb038'); t.fill(d * (np.mod(A + 1.5, 6) < 1.) * (R > 4.0), '#7a1f3a'); t.fill(d * (np.mod(A + .75, 3) < .7) * (R > 4.27), '#7a1f3a'); t.fill(d * t.line(R - 3.86, .03), '#7a1f3a'); t.fill(d * t.line(A - 13, .8), '#e8283a')                       # the dial of an old radio, lit from behind
    t.fill(top * t.line(np.maximum(np.maximum(3.55 - R, R - 4.55), (np.abs(A) - 47) * .07), .05), '#33207a')
    side = m * (Y < 2.2) * (Y > .8); t.fill(side * (np.abs(Y - 1.50) < .30) * (np.abs(A) > 50) * (np.abs(A) < 152) * (np.abs(np.abs(A) - 90) > 10.5), '#0c6a86'); t.fill(side * (np.abs(Y - 1.50) < .24) * (np.abs(A) > 53) * (np.abs(A) < 149) * (np.abs(np.abs(A) - 90) > 13) * (np.mod(A, 4) < 1.5), '#0a2050'); t.fill(m * (Y > .8) * t.line(Y - 1.02, .035), '#0a3a78')
    r = t.at('roller'); t.fill(r * (np.mod(X * .55 + np.arctan2(Y - .62, Z - 3.2) / TAU, 1) < .42), '#fff0d2'); u, v = X, Y - 1.02; fr = t.at('fan'); a = np.arctan2(v, u) / TAU; q = np.hypot(u, v); t.fill(fr * (np.mod(a * 3 + q * 2.2, 1) < .42), '#ff9ad0')
    c = t.at('carpet'); t.fill(c * (np.abs(np.abs(X) - .52) < .055), '#ffd27a'); t.fill(c * (np.abs(np.abs(np.mod(Z, .62) - .31) + np.abs(X) * .9 - .24) < .06) * (np.abs(X) < .42), '#ffd27a')
    d = t.at('deck'); t.fill(d * (np.abs(R - 1.16) < .10), '#ffd21f'); [t.fill(d * (np.hypot(X - x, Z - z) < .24), '#6a4ad0') for x, z in SEAT]; b = t.at('pan'); t.fill(b * (np.abs(Y - .62) < .05), '#ff8a2a')
    g = t.at('ginger'); s = np.mod((np.abs(A) + Y * 5.) / 2.3, 1); u = g * (Y > 1.) * (R > 5.2); t.fill(u * (s < .20), '#d43a1c'); t.fill(u * (s > .52) * (s < .64), '#ff9a48')
    w = t.at('glass'); x, z = X, Z + 4.45; t.fill(w * (np.hypot(x, z) < 1.36), '#b8a0d8'); a = np.arctan2(z, x) / TAU; q = np.hypot(x, z); t.fill(w * (np.mod(a * 2 + q * 1.1, 1) < .36), '#8a70c0')
    for cx, cz, col, th in ((-.50, .35, '#ff4a5a', .5), (.45, -.25, '#2fd0a0', -.6)):                                               # a sock, another sock: no pair
        c_, s_ = np.cos(th), np.sin(th); a, b = (x - cx) * c_ + (z - cz) * s_, -(x - cx) * s_ + (z - cz) * c_; k = np.minimum(np.maximum(np.abs(a) - .13, np.abs(b) - .36), np.maximum(np.abs(a - .16) - .29, np.abs(b - .30) - .12)); t.fill(w * (k < .035), '#2a1450'); t.fill(w * (k < 0), col); t.fill(w * (k < 0) * (np.mod(b, .16) < .06), '#fff6df')
    k = np.hypot(x - .15, z - .55) - .20; t.fill(w * (k < .03), '#2a1450'); t.fill(w * (k < 0), '#ffd21f'); h = t.at('hot')
    for q in VP:                                                                                                                  # what glows inside: two dark plates, a bright wire going up and down
        x, z, y = X - q[0], Z - q[2], Y - q[1]; near_ = h * (np.hypot(x, z) < .6); a = np.arctan2(x, z); w_ = np.abs(np.mod(a / TAU * 4, 1) - .5) * 2; t.fill(near_ * (y > .62) * (y < 1.62) * (w_ < .55), '#a80a5a'); zz = np.abs(np.mod(y * 3.2, 1) - .5) * 2; t.fill(near_ * (y > .70) * (y < 1.54) * (np.abs(w_ - .10 - .32 * zz) < .10), '#fff0c0'); t.fill(near_ * (y > 1.86) * (y < 1.97), '#ffe0f0')


SEAT = [(-.52, .42), (.52, .42), (-.48, -.56), (.48, -.56)]


@f.over
def drawings(t):
    lids(t, f, color='#12b0a4', lines=(34.,), low=True); P = t.P; h = t.at('chrome'); b = t.at('pan') * (np.abs(P[:, 0]) < 1.05) * (P[:, 2] > 6.2) * (P[:, 1] > .36) * (P[:, 1] < 1.06); t.fill(b, '#fff0d2'); t.fill(b * (np.abs(P[:, 1] - .62) < .05), '#ff8a2a')                       # the rolled up tongue left its shadow there
    for q in VP:                                                                                                                  # slits in the caps
        x, z, y = P[:, 0] - q[0], P[:, 2] - q[2], P[:, 1] - q[1]; k = h * (np.hypot(x, z) < .62) * (np.hypot(x, z) > .5); a = np.mod(np.arctan2(x, z) / TAU * 7, 1); t.fill(k * (y > .5) * (y < 1.55) * (np.abs(a - .5) < .13), '#33207a')


# ---- moves
FO = [(['curlL'], 2.6, .22, .7), (['curlR'], 2.6, .22, .7), (['browL', 'browR'], 4., .3, .4)]


def cord(p, wag=0.):
    """The cord lies on the floor behind him however he tilts."""
    M = p.world()[0][p.sk.i('body')]; r = p.where('tail0'); a = np.arctan2(-M[0, 2], -M[2, 2]) + np.radians(wag); w = V3(np.sin(a), 0, np.cos(a)); k = V3(w[2], 0, -w[0]); d = min(max(r[1] - .30, 0) / 3.05, .9); g = r + w * 2.92 * np.sqrt(1 - d * d) - k * .75; g[1] = .30; p.ik('tail0', 'tail1', 'tail2', g, V3(0, -.6, 0) - k * .8); p.face('tail2', None, 0, np.degrees(a) + 180 + wag * 1.4, 0)


def pose(p, y=0., pitch=0., roll=0., yaw=0., x=0., z=0., jaw=0., must=0., brow=0., lid=0., low=0., look_=(0, 0), caps=0., pop=0., out=0., spin=0., fan=0., tongue=0., lick=0., wheel=0., nose=0., wag=0., cross=0., knob=0.):
    """pitch + = nose down; jaw = 0 shut .. 1 the dustpan lies on the floor; must = moustache lifted (degrees); brow + = angry; caps = five numbers or one: 0 closed, 1 down in the crown; pop = the valves swell; out = side brushes 0..1; tongue 0..1 rolls out."""
    p.move('body', x=x, y=y, z=z); p.rot('body', pitch, yaw, roll); p.rot('jaw', 82 * jaw); caps = caps if np.ndim(caps) else [caps] * 5; pop = pop if np.ndim(pop) else [pop] * 5
    for i in range(5): p.move('cap%d' % (i + 1), y=-2.62 * caps[i]); p.size('valve%d' % (i + 1), 1 + .16 * pop[i], 1 + .10 * pop[i], 1 + .16 * pop[i]); p.size('cap%d' % (i + 1), 1 - .12 * bump(caps[i], .05, .95))
    for s, q in ((-1, 'L'), (1, 'R')):
        d = BD(s) * 2.95 * out; p.move('slide' + q, *d); k = .72 + .42 * out; p.size('brush' + q, k, 1., k); p.move('brush' + q, y=.16 * (1 - out)); p.rot('brush' + q, 0, -s * spin, 0); p.rot('must' + q, 0, 0, s * must * .85); p.rot('curl' + q, 0, 0, s * must * .7); p.rot('wheel' + q, wheel); p.rot('brow' + q, 0, 0, s * 11 * brow); p.move('brow' + q, y=-.16 * max(brow, 0) + .22 * max(-brow, 0)); p.rot('lid' + q, 70 * lid); p.rot('low' + q, -34 * low); p.rot('eye' + q, look_[1], look_[0] - s * cross); p.rot('knob' + q, knob)
    p.rot('swirl', 0, 0, fan); p.rot('roller', spin * 1.5 + wheel * 1.5); p.size('nose', 1 + nose); k = tongue; p.move('tongue', z=-1.9 * (1 - k)); p.size('tongue', 1, 1, .55 + .45 * k); p.rot('tongue', 7 * k); p.rot('tongue1', 14 * k + lick); p.rot('tongue2', 12 * k + lick); cord(p, wag); return p


def idle(p, t, u):
    s = wave(u, 2); k = bump(u, .52, .80); pose(p, .035 * s, .5 * wave(u, 2, .2), .5 * wave(u), jaw=.06 + .05 * wave(u, 4) * (1 - k), must=3 * s + 8 * bump(u, .55, .62) + 8 * bump(u, .66, .73), brow=.15 + .25 * wave(u, 1, .3), lid=bump(u, .30, .35) + bump(u, .88, .93), look_=(16 * np.sign(wave(u)) * abs(wave(u)) ** .5, 5), spin=TAU * 0 + 120 * u, fan=720 * u, nose=.06 * k * wave(u, 6), wag=9 * wave(u), knob=20 * wave(u))


f.clip('idle', 2.4, loop=True, fn=idle, follow=FO)
f.clip('move', 1.2, loop=True, fn=lambda p, t, u: pose(p, .025 * wave(u, 4), .35 + .35 * wave(u, 2), .35 * wave(u, 2, .25), jaw=.10 + .06 * wave(u, 4), must=5 * wave(u, 4, .1), brow=.35, look_=(6 * wave(u), 6), spin=360 * u, fan=1080 * u, wheel=360 * u, wag=14 * wave(u), knob=10 * wave(u, 2)), follow=FO)


# charge: he sits back on his tail, glows with rage, then goes
def tellcharge(p, t, u): a = key(t, (0, 0), (.14, -.18, 'out'), (.45, 1, 'back'), (.9, 1)); r = tremor(t, .35, .95, 13); pose(p, .30 * a + .02 * r, -4.2 * a, .5 * r, z=-.75 * a, jaw=.15 * a, must=20 * a + 4 * r, brow=1.25 * a, lid=.28 * a, low=.5 * a, look_=(0, 9 * a), spin=60 * a + 500 * ss(.4, .9, t), fan=500 * t, wheel=-40 * a - 1300 * max(t - .40, 0) ** 1.6, nose=.12 * a + .04 * r, wag=6 * r)      # noqa: E302
f.clip('tellcharge', .9, fn=tellcharge, follow=FO)                                                                                 # noqa: E305
f.clip('charge', .5, loop=True, fn=lambda p, t, u: pose(p, .04 + .06 * wave(u, 2), 3.2 + .8 * wave(u, 2, .2), .8 * wave(u, 2, .3), jaw=.55 + .06 * wave(u, 4), must=24 + 5 * wave(u, 4), brow=1.25, lid=.22, low=.4, look_=(0, 6), spin=360 * u, fan=1080 * u, wheel=360 * u, wag=10 * wave(u, 2)), follow=FO)
ST = dict(pitch=-13.5, y=1.22, z=-.5)


def stuckpose(p, u, k=1., r=0.):
    s = wave(u, 2); pose(p, ST['y'] * k + .04 * s, ST['pitch'] * k + 1.0 * s + r, 1.6 * wave(u, 1, .1) * k, z=ST['z'] * k, jaw=.40 * k + .12 * wave(u, 4) * k, must=-8 * k + 6 * wave(u, 4), brow=-1.2 * k, lid=0., look_=(12 * np.sin(TAU * u) * k, 8 * k + 6 * np.cos(TAU * u) * k), cross=6 * k, spin=360 * u, fan=360 * u, wheel=720 * u, tongue=0, wag=16 * wave(u, 2), knob=30 * wave(u, 2)); return p


def crash(p, t, u):
    k = key(t, (0, 0), (.05, .10), (.20, 1.35, 'out'), (.42, .85), (.60, 1.08), (.78, .97), (1.0, 1)); h = hit(np.clip(t / .5, 0, 1)); stuckpose(p, 0, k, 0); p.size('body', 1 + .05 * bump(t, .03, .20), 1 + .04 * bump(t, .03, .2), 1 - .12 * bump(t, .02, .18)); [p.rot('lid' + q, 60 * bump(t, .03, .28)) for q in 'LR']; p.move('body', z=.9 * (1 - ss(0, .2, t)) * 0)


f.clip('crash', 1.0, fn=crash, events=dict(hit=.05), follow=FO); f.clip('stuck', 1.6, loop=True, fn=lambda p, t, u: stuckpose(p, u), follow=FO)
f.clip('free', .9, fn=lambda p, t, u: (lambda k, q: (stuckpose(p, 0, k), p.move('body', y=.35 * bump(t, .22, .60)), p.size('body', 1 + .04 * q, 1 - .10 * q, 1 + .04 * q)))(key(t, (0, 1), (.24, 1.18, 'out'), (.60, 0, 'in')), bump(t, .56, .84)), events=dict(land=.60), follow=FO)


# spin: brushes out on both sides, three times round
def tellspin(p, t, u): a = key(t, (0, 0), (.16, -.12, 'out'), (.50, 1, 'back'), (1., 1)); r = tremor(t, .4, 1.05, 12); pose(p, .12 * a, 1.5 * a, 0, -26 * key(t, (0, 0), (.45, 0), (.95, 1, 'ease')) + 1.2 * r, jaw=.10, must=16 * a + 4 * r, brow=1.0 * a, lid=.15 * a, look_=(24 * np.sin(TAU * 1.0 * t) * (1 - ss(.7, 1., t)), 6), out=a, spin=40 * a + 700 * ss(.3, 1., t) * t, fan=300 * t, wag=20 * a)      # noqa: E302


def spin(p, t, u):
    y = -26 + 1106 * key(t, (0, 0), (.16, .06), (.35, .26), (.80, .6233), (1.25, .987 * 1.0), (1.50, 1.02, 'out'), (1.8, 1, 'ease')); w = bump(t, .10, 1.45); o = 1 - ss(1.50, 1.78, t); pose(p, .12 * o, 1.5 * o, 1.6 * w * np.sin(TAU * 2.2 * t), y, jaw=.35 * w, must=16 * o + 12 * w, brow=1.0 * o, lid=.2 * w, look_=(0, 6), cross=9 * ss(1.4, 1.6, t) * (1 - ss(1.7, 1.8, t)), out=o, spin=508 * o + 1400 * t * (t < 1.5) + 2100 * (t >= 1.5) * 1., fan=300 * t, wag=30 * w)


f.clip('tellspin', 1.0, fn=tellspin, events=dict(clack=.42), follow=FO); f.clip('spin', 1.8, fn=spin, events=[(.35, 'strike'), (.80, 'strike'), (1.25, 'strike')], follow=FO)


# suck: the dustpan falls down, the moustache flies up
def suckpose(p, a, u, t=0.): s = wave(u, 4); pose(p, .10 * a, -3.0 * a + .3 * s, .3 * wave(u, 2), jaw=key(a, (0, 0), (.5, .5), (1, 1)) - .03 * abs(s) * a, must=30 * a + 4 * s * a, brow=.9 * a, lid=.12 * a, low=.7 * a, look_=(0, 9 * a), spin=-360 * u, fan=1440 * u, nose=.10 * a + .04 * s * a, wag=5 * s, wheel=0); p.size('swirl', 1 + .55 * a + .10 * s * a); p.move('swirl', z=.6 * a); return p      # noqa: E302


f.clip('tellsuck', .9, fn=lambda p, t, u: suckpose(p, key(t, (0, 0), (.16, -.10, 'out'), (.50, 1.05, 'back'), (.9, 1)), ss(.3, .9, t) * 0 + 0), events=dict(clack=.42), follow=FO); f.clip('suck', 1.0, loop=True, fn=lambda p, t, u: suckpose(p, 1., u), follow=FO)


# spit: cheeks full, nose up, three balls of fur
def spitpose(p, a, j=0., r=0., kick=0.): pose(p, .62 * a + .05 * kick, -9 * a - 2.2 * kick, .4 * r, z=-.25 * a - .30 * kick, jaw=j, must=-10 * a + 34 * j + 3 * r, brow=-.5 * a + 1.0 * j, lid=.55 * a * (1 - j), low=.4 * a, look_=(0, 5), nose=.30 * a * (1 - j) + .05 * r, fan=0, wag=10 * kick); p.size('body', 1 + .035 * a * (1 - j), 1 + .05 * a * (1 - j), 1 + .02 * a * (1 - j)); return p      # noqa: E302


f.clip('tellspit', .8, fn=lambda p, t, u: spitpose(p, key(t, (0, 0), (.14, -.15, 'out'), (.42, 1, 'back'), (.8, 1)), 0, tremor(t, .3, .85, 14)), follow=FO)
f.clip('spit', 1.0, fn=lambda p, t, u: (lambda a, k: spitpose(p, a, .75 * k, 0, k))(key(t, (0, 1), (.68, 1), (1.0, 0, 'ease')), max(bump(t, .16, .36), bump(t, .37, .56), bump(t, .57, .80))), events=[(.22, 'fire'), (.42, 'fire'), (.62, 'fire')], follow=FO)


# bolt: one cap after the other drops, the last one is the signal
CT = [.10, .28, .46, .64, .82]


def tellbolt(p, t, u): c = [ss(q, q + .12, t) for q in CT]; o = [bump(t, q + .06, q + .30) + .5 * ss(.94, 1.06, t) for q in CT]; a = key(t, (0, 0), (.10, -.1), (.40, 1, 'back'), (1.1, 1)); r = tremor(t, .6, 1.15, 14); pose(p, -.10 * a, 2.4 * a, .5 * r + sum(1.4 * bump(t, q + .04, q + .2) * (1 if i % 2 else -1) for i, q in enumerate(CT)), jaw=.06, must=9 * a + 5 * r, brow=1.0 * a, lid=.25 * a, low=.5 * a, look_=(0, -14 * a), caps=c, pop=o, nose=.06 * r, wag=8 * r, knob=200 * ss(.1, 1.1, t))      # noqa: E302


def bolt(p, t, u): c = [1 - ss(.74 + .05 * i, .92 + .05 * i, t) for i in range(5)]; k = bump(t, .20, .60); r = tremor(t, .22, .75, 16); a = 1 - ss(.7, 1.1, t); pose(p, -.10 * a - .22 * bump(t, .22, .5), 2.4 * a, 1.0 * r, jaw=.45 * k, must=9 * a + 26 * k + 4 * r, brow=1.0 * a, lid=.25 * a, low=.5 * a, look_=(0, -14 * a), caps=c, pop=[.5 * (1 - ss(0, .3, t)) + 1.5 * k + .3 * r for i in range(5)], wag=12 * r, knob=200 * (1 - ss(.6, 1.1, t)))      # noqa: E302


f.clip('tellbolt', 1.1, fn=tellbolt, events=[(q + .02, 'clack') for q in CT], follow=FO); f.clip('bolt', 1.2, fn=bolt, events=[(.25, 'fire'), (.92, 'clack')], follow=FO)
f.clip('over', 1.6, loop=True, fn=lambda p, t, u: pose(p, -.22 + .06 * wave(u, 4), 2.6 + .8 * wave(u, 2), 1.6 * wave(u), jaw=.85, must=-9 + 4 * wave(u, 4), brow=-1.0, lid=.42 + .06 * wave(u, 2), low=.2, look_=(16 * np.sin(TAU * u), 10 * np.cos(TAU * u)), caps=1., pop=[.45 + .55 * wave(u, 2, i * .2) for i in range(5)], tongue=1., lick=5 * wave(u, 4, .1), fan=0, cross=7, wag=5 * wave(u), nose=.05 * wave(u, 2)), follow=FO)


# the ride: the crown stays quiet, everything round it does not
def ridepose(p, u, k=1., mad=1.): pose(p, .045 * wave(u, 4) * k, 1.3 * wave(u, 2) * k, 1.4 * wave(u, 2, .25) * k, 1.6 * wave(u) * k, jaw=.18 + .10 * wave(u, 4), must=10 * wave(u, 4) * k, brow=mad * .9 - .4 * (1 - mad), lid=.10, low=.3 * mad, look_=(14 * wave(u), -24), spin=360 * u, fan=360 * u, wheel=360 * u, wag=26 * wave(u, 2), knob=40 * wave(u, 2)); return p      # noqa: E302


f.clip('board', .8, fn=lambda p, t, u: (lambda a: pose(p, -.13 * bump(t, .06, .36), .8 * bump(t, .1, .5), 1.0 * tremor(t, .1, .8, 4), jaw=.18 * a + .2 * bump(t, .1, .5), must=14 * bump(t, .05, .5), brow=-1.1 * bump(t, .05, .6) + .9 * ss(.5, .8, t), lid=.10 * a, low=.3 * a, look_=(0, -24 * a), nose=.1 * bump(t, .05, .4)))(ss(.05, .5, t)), follow=FO)
f.clip('ride', 2.0, loop=True, fn=lambda p, t, u: ridepose(p, u), follow=FO)


def buck(p, t, u):                                                                                                                # one hop you have to hold on for
    a = key(t, (0, 0), (.18, -1, 'out'), (.35, 1.15, 'in'), (.55, -.5), (.75, .2), (1., 0)); y = key(t, (0, 0), (.18, -.30, 'out'), (.35, .75, 'out'), (.58, -.22, 'in'), (.72, .06), (1.0, 0)); pose(p, y, 5.5 * a, 3.0 * wave(np.clip(t, 0, 1), 1) * bump(t, .1, .9), jaw=.18 + .5 * bump(t, .2, .6), must=30 * bump(t, .16, .62), brow=.9, lid=.10 + .5 * bump(t, .5, .75), low=.3, look_=(0, -24), spin=360 * u, fan=360 * u, wheel=360 * u, wag=40 * wave(u, 1), knob=0)


f.clip('buck', 1.0, fn=buck, events=[(.35, 'step'), (.58, 'land')], follow=FO)


def happy(p, u, k=1.): pose(p, .02 * wave(u, 8) * k, .6 * wave(u, 1), .8 * wave(u, 1, .25), jaw=.20 * k + .04 * wave(u, 2), must=20 * k + 6 * wave(u, 2), brow=-.9 * k, lid=.82 * k, low=1.5 * k, look_=(0, -6), tongue=.0, spin=120 * u, fan=360 * u, wag=26 * wave(u, 2), nose=.05 * wave(u, 2), knob=16 * wave(u)); return p                             # noqa: E302


def tame(p, t, u):                                                                                                                # the rage runs out of him; first surprise, then bliss
    if t < .7: a = ss(0, .6, t); ridepose(p, 0, 1 - a, 1 - a); w = bump(t, .30, .95); [(p.rot('lid' + q, -14 * w), p.rot('eye' + q, 14 * a)) for q in 'LR']; p.move('body', y=-.08 * bump(t, .3, .9)); return
    a = ss(1.0, 1.7, t); happy(p, 0, a); w = bump(t, .30, 1.15); [(p.rot('lid' + q, -14 * w), p.rot('eye' + q, -10 * (1 - a))) for q in 'LR']; p.move('body', y=-.08 * bump(t, .3, .9) + .06 * bump(t, 1.1, 1.6)); p.rot('jaw', 14 * (1 - a) + 30 * bump(t, 1.2, 1.8)); [p.rot('brow' + q, 0) for q in 'LR']


f.clip('tame', 2.0, fn=tame, follow=FO); f.clip('purr', 2.0, loop=True, fn=lambda p, t, u: happy(p, u), follow=FO)

# ---- the rest
f.clip('hurt', .25, fn=lambda p, t, u: (p.rot('body', -1.6 * hit(u), 0, 1.2 * hit(u)), p.move('body', y=-.06 * hit(u)), [(p.rot('lid' + q, 50 * hit(u)), p.rot('must' + q, 0, 0, -s * 14 * hit(u)), p.move('brow' + q, y=.16 * hit(u))) for s, q in ((-1, 'L'), (1, 'R'))], p.rot('jaw', 20 * hit(u))))
f.clip('stun', 1.6, loop=True, fn=lambda p, t, u: pose(p, -.18 + .05 * wave(u, 2), 1.8 + 1.2 * wave(u, 2), 2.4 * wave(u), 3 * wave(u, 1, .25), jaw=.55 + .08 * wave(u, 4), must=-12 + 5 * wave(u, 2), brow=-.9, lid=.38, look_=(20 * np.sin(TAU * u), 16 * np.cos(TAU * u)), cross=8, tongue=.75, lick=4 * wave(u, 2), wag=8 * wave(u)), follow=FO)


def taunt(p, t, u):                                                                                                               # rolls out the red carpet: this way, please
    a = key(t, (0, 0), (.15, -.08), (.42, 1, 'back'), (1.30, 1), (1.55, 0, 'in'), (1.8, 0)); w = bump(t, .5, 1.3); pose(p, .10 * a, -2.0 * a, 1.6 * np.sin(TAU * 1.6 * t) * w, 0, jaw=max(a, 0) * 1.0, must=20 * a + 16 * w * np.sin(TAU * 3.2 * t), brow=-.6 * a + .9 * bump(t, .5, 1.4), lid=.30 * w, low=.6 * w, look_=(0, 6), tongue=max(a, 0), lick=9 * w * np.sin(TAU * 1.6 * t), fan=720 * t, wag=24 * np.sin(TAU * 1.6 * t) * w); p.rot('browL', 0, 0, -16 * bump(t, .7, 1.2))


f.clip('taunt', 1.8, fn=taunt, events=[(.36, 'clack'), (1.56, 'clack')], follow=FO)
BT_ = [.3, .6, .9, 1.2, 1.5]


def die(p, t, u):                                                                                                                 # the valves go one after the other, each blow lets a corner sink; a last ring of smoke, the moustache droops
    k = [ss(q - .20, q - .10, t) for q in BT_]; s = sum(bump(t, q, q + .26) * (1 if i % 2 else -1) for i, q in enumerate(BT_)); j = sum(bump(t, q, q + .22) for q in BT_); d = key(t, (0, 0), (1.62, 0), (1.76, -.25, 'out'), (2.0, 1, 'in'), (2.12, .86, 'out'), (2.24, 1, 'in'), (2.6, 1)); q_ = bump(t, 1.96, 2.25)
    pose(p, .28 * j * (1 - ss(1.5, 1.7, t)) - .40 * d, 2.0 * s - 1.5 * d, 5.0 * s * (1 - .3 * t) + 0, 9 * s, jaw=np.clip(.30 * j + .95 * max(d, 0), 0, 1), must=20 * s - 24 * max(d, 0), brow=-1.1 * ss(0, .3, t), lid=.25 * j + .95 * ss(2.05, 2.3, t), low=.9 * ss(2.05, 2.3, t), look_=(24 * s, -10 * (1 - d)), caps=k, pop=[1.8 * bump(t, q - .14, q + .02) for q in BT_], tongue=max(d, 0), cross=9 * ss(1.5, 1.7, t), wag=30 * s, knob=300 * t)
    for i, q in enumerate(BT_):
        if t > q: z = max(1 - (t - q) / .06, .001); p.size('valve%d' % (i + 1), z); p.move('valve%d' % (i + 1), y=-.5 * (1 - z))
    p.size('body', 1 + .025 * q_, 1 - .07 * q_, 1 + .025 * q_)


f.clip('die', 2.6, fn=die, events=[(q, 'burst') for q in BT_] + [(2.0, 'land')], follow=FO)


def spawn(p, t, u):                                                                                                               # comes out from under something, backwards, brakes, turns, sees you
    y = 180 * (1 - ss(.55, 1.20, t)); z = lerp(-9., 0, ss(0, .62, t)); b = bump(t, .48, .90); pose(p, .10 * bump(t, 1.2, 1.5), -3.2 * b * (1 if t < .8 else 0) + 1.6 * bump(t, 1.1, 1.4), 2.2 * bump(t, .6, 1.2), y, 0, z, jaw=.10 + .5 * bump(t, 1.3, 1.75), must=18 * bump(t, 1.15, 1.6), brow=.15 - .9 * bump(t, 1.15, 1.45) + .8 * bump(t, 1.4, 1.8), lid=bump(t, 1.22, 1.32), look_=(0, 6), spin=300 * t, fan=900 * t, wheel=-600 * ss(0, .6, t), wag=30 * bump(t, .5, 1.2))


f.clip('spawn', 1.8, fn=spawn, events=[(.55, 'step'), (1.20, 'land')], follow=FO)
for i in range(5): f.hit('valve%d' % (i + 1), 'capsule', [.56, 2.5], (0, 1.22, 0), 'weak', 'open')
for i in range(5): f.hit('cap%d' % (i + 1), 'capsule', [.62, 2.5], (0, 1.24, 0), 'body')                                          # the tin caps: they sink with their bones
for w, d, h in ((13.8, 4.2, 2.45), (4.6, 12.9, 2.9), (11.5, 7.8, 2.45), (7.8, 11.5, 2.45)): f.hit('body', 'box', (w, h, d), (0, .28 + (h - 2.45) / 2, 0), 'body')
f.hit('tail2', 'box', (1.1, .9, 1.5), (0, 0, -.5), 'body')
f.hit('crown', 'box', (6.5, 1.1, 6.5), (0, .38, 0), 'body'); f.hit('body', 'box', (4.9, 2.5, 2.2), (0, 2.1, 4.10), 'body'); f.hit('body', 'box', (10.2, 3.1, 2.4), (0, .40, 5.9), 'body')
for q in 'LR': f.hit('brush' + q, 'box', (3.6, .9, 3.6), (0, 0, 0), 'body')
f.point('mouth', 'body', (0, 1.0, 6.5), model=True); f.point('crown', 'crown', (0, 5.2, 0), model=True); f.point('gripL', 'crown', (-.55, 3.88, 1.09), model=True); f.point('gripR', 'crown', (.55, 3.88, 1.09), model=True)
for i, q in enumerate(VP): f.point('valve%d' % (i + 1), 'valve%d' % (i + 1), tuple(q + (0, 1.35, 0)), model=True)
for i, q in enumerate(SEAT): f.point('seat%d' % (i + 1), 'crown', (q[0], 2.98, q[1]), model=True)
for s, q in ((-1, 'L'), (1, 'R')): f.point('brush' + q, 'slide' + q, tuple(POL(s * BA, .5, 5.75)), model=True)
if __name__ == '__main__': f.main()

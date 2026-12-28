"""THE BIG HUSH, act two: the same man, 25 meters of him, from the belt up, in a hole in the roof. The white suit was cut for somebody of three meters: it bursts at every seam, and under it is only studio foam and all the noise he ever swallowed, glowing.
A piece of an office still stands on his shoulder, a street lamp serves as a flower in his buttonhole. Open him, and between eight dozen teeth sits the same small microphone with stage fright.
He nods to the beat. He does not know it. At the end he sings."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))                                                    # noqa: E401,E702
from _hush import *                                                                                                               # noqa: F401,F403
import _hush as HH

f = Foe('bighush', 'THE BIG HUSH', 'Did you think that suit was all of me?', floor=3, size=25., radius=5., height=25., tex=2048, pen=.062, accent=ACID, stats=stats('bighush'), stride=0, aim='head', aimLimit=(40, 20), outline=6., pitch=7, ground=False)
ROOF = 4.                                                                                                                         # his feet would stand four meters below the roof; the hole is 13 m wide each way
C = V3(0, 20.35, .95); K = 3.45
f.bone('root', None, (0, 0, 0)); f.bone('hips', 'root', (0, 1.5, 0)); f.bone('body', 'hips', (0, 5.0, 0)); f.bone('chest', 'body', (0, 9.6, -.2)); f.bone('head', 'chest', (0, 16.4, .1))
SL, EL, HL = V3(-5.9, 13.3, 0), V3(-8.3, 5.3, -.8), V3(-8.2, -2.7, 1.0)
HK = 17.5; hp = lambda y, z, x=0.: HL + V3(x, -y, z) * HK                                                                           # noqa: E731
f.bone('tie', 'chest', (0, 14.4, 2.6)); f.bone('tie1', 'tie', (0, 11.6, 3.3)); f.bone('tie2', 'tie1', (0, 9.0, 3.2)); f.bone('lamp', 'chest', (2.7, 9.6, 3.3)); f.bone('mast', 'chest', (4.3, 15.4, -1.2)); f.bone('slab', 'chest', (-4.4, 15.2, -.3))
for s, S_ in ((-1, 'L'), (1, 'R')):
    m = V3(-s, 1, 1); f.bone('arm' + S_, 'chest', SL * m); f.bone('fore' + S_, 'arm' + S_, EL * m); f.bone('wri' + S_, 'fore' + S_, HL * m); f.bone('hand' + S_, 'wri' + S_, HL * m); f.bone('idx' + S_, 'hand' + S_, hp(.150, .040) * m); f.bone('jdx' + S_, 'idx' + S_, hp(.245, .042) * m); f.bone('fin' + S_, 'hand' + S_, hp(.150, -.014) * m); f.bone('gin' + S_, 'fin' + S_, hp(.235, -.014) * m); f.bone('thb' + S_, 'hand' + S_, hp(.055, .046) * m)
HH.head(f, C, K, big=True)
for q in f.parts: q.dens = .6 if q.name == 'skull' else 1.5 if q.name.startswith(('pet', 'eye', 'mic', 'ember')) else 1.

# ---- the body
S = Sculpt(res=.17, zone='suit', bone='chest')
S.add(extrude((0, 0, 0), [(-6.4, 13.9), (-5.3, 15.2), (-2.2, 16.0), (2.2, 16.0), (5.3, 15.2), (6.4, 13.9), (3.6, 6.2), (4.1, 1.8), (4.3, -4.), (-4.3, -4.), (-4.1, 1.8), (-3.6, 6.2)], 1.7, 1.3)).add(ell((0, 11.9, .75), (4.7, 4.2, 2.9)), 1.4).add(ell((0, 3.0, .2), (4.2, 3.4, 2.7)), 1.4)
WT = lambda V: (lambda a, b: dict(hips=1 - a, body=a * (1 - b), chest=a * b))(ss(2.6, 6.2, V[:, 1]), ss(7.0, 11.5, V[:, 1]))         # noqa: E731
f.sculpt('jacket', S, tris=1900, weights=WT, maxedge=1.8, contact=.15, dens=.85)
y0, y1 = 7.2, 15.9; VX = lambda y: .06 + 2.5 * ss(y0, y1, y)                                                                      # noqa: E731


def lap(u, v): y = y0 + (y1 - y0) * v; w = .12 + 2.1 * np.sin(np.pi * np.minimum(v * .72, 1)) ** .9 * (v < .74) + 1.2 * (v >= .74); return onto(S, -VX(y) - w * u, y, .10 + .20 * np.sin(np.pi * u), 9.)                              # noqa: E302,E704


f.add('lapelL', sheet(lap, 3, 10, .22), 'suit', WT, line=1., contact=.15); f.mirror('lapelL')
def coll(u, v): a = np.radians(-128 + 256 * u) + np.pi; w = np.abs(u * 2 - 1); z = .22 * (np.abs(np.mod(u * 9, 1) - .5) * 2) ** 2; r = 2.15 + 1.95 * v ** 1.2; return np.stack([np.sin(a) * r * 1.10, 15.2 + v * (4.0 - 2.7 * w ** 2.4) - v * z * 1.8, np.cos(a) * r * 1.0], -1)                       # noqa: E302,E704
f.add('collar', sheet(coll, 18, 4, .22, zones=('suit', 'lining')), 'suit', 'chest', line=1., contact=.3, dens=.75)
f.add('neck', pipe([(0, 14.6, .0), (0, 15.8, .1), (0, 17.0, .2)], [1.7, 1.45, 1.5], 12, 5, cap='flat'), 'shirt', lambda V: (lambda k: dict(chest=1 - k, head=k))(ss(15.6, 16.8, V[:, 1])), line=.8)
TZ = [onto(S, 0, y, .28, 9.) for y in (15.0, 13.6, 11.6, 9.4, 7.8)]
f.add('tie', merge(plate([(-.85, .75), (.85, .75), (.50, -.75), (-.50, -.75)], .8, .2).at(TZ[0] + (0, .3, .25)), pipe([TZ[0], TZ[1], TZ[2], TZ[3], TZ[4], TZ[4] + (0, -1.3, 0)], [.42, .62, .86, 1.0, .92, .10], 6, 10, flat=.28, up=(0, 0, 1))), 'acid', lambda V: (lambda a, b, c: dict(chest=1 - a, tie=a * (1 - b), tie1=a * b * (1 - c), tie2=a * b * c))(ss(14.4, 13.0, V[:, 1]), ss(12.4, 10.8, V[:, 1]), ss(9.8, 8.4, V[:, 1])), line=1., wobble=.25, contact=.3)
f.add('buts', same([turned([(0, 0), (.50, 0), (.56, .18), (.36, .32), (0, .24)], 10, edge=80).at(onto(S, 0, y, .02, 9.), R=look((0, 0, 1))) for y in (6.3, 4.3)]), 'band', 'body', line=.9, contact=.3)
f.add('buckle', merge(rounded((2.3, 1.5, .5), .16, at=onto(S, 0, 1.9, .1, 9.))), 'band', 'hips', line=1., contact=.3)
def skirt(u, v): a = np.radians(14 + 332 * u); z = np.abs(np.mod(u * 13, 1) - .5) * 2; r = 1. + .16 * v; return np.stack([np.sin(a) * 4.45 * r, 3.5 - (5.6 + 1.8 * z) * v * (.6 + .4 * ss(0, .2, np.minimum(u, 1 - u))), .1 + np.cos(a) * 3.1 * r], -1)                       # noqa: E302,E704
f.add('skirt', sheet(skirt, 26, 2, .2, zones=('lining', 'suit')), 'suit', 'hips', line=1., contact=.3, dens=.5)


# ---- where the suit gave up: a star-shaped hole, embers in it, foam that grows out, and the rags of the edge
TEARS = [('slitL', V3(-9.6, 6.5, -.7), 2.3)]


def tear(name, c, n, up, R, w, big=1., seed=0, rag=1., spikes=9, stick=1., ring_=False):
    c, n = V3(*c), V3(*n) / np.linalg.norm(n); a = np.cross(up, n); a /= np.linalg.norm(a); b = np.cross(n, a); g = np.random.default_rng(seed); j = g.uniform(.80, 1.22, 11); far = 9.

    def hit_(x, y, off):
        q = np.zeros(np.shape(x) + (3,))
        for i in np.ndindex(np.shape(x)):
            for k in range(30):
                h = 1 - .03 * k
                with np.errstate(all='ignore'): p, m = S.ray(c + a * x[i] * h + b * y[i] * h + n * far, -n)
                if np.isfinite(m).all() and np.linalg.norm(p - c) < 3.2 * max(R): break
            q[i] = p + m * off[i]
        assert np.isfinite(q).all(); return q
    TEARS.append((name, hit_(np.zeros(1), np.zeros(1), np.zeros(1))[0], (a * 0 + np.mean(R) * 1.05)))
    rim = lambda t: np.interp(np.mod(t, 1) * 11, np.arange(12), np.r_[j, j[:1]]) * (1 + .20 * (np.mod(np.round(t * 22), 2) * 2 - 1))                                      # noqa: E731
    def hole(u, v): t = TAU * u; r = rim(u) * (.03 + .97 * v); return hit_(np.cos(t) * R[0] * r, np.sin(t) * R[1] * r, .06 + 0 * u)                                                       # noqa: E306,E704
    f.add(name, rimmed(sheet(hole, 22, 2, .10, close_u=True)), 'ember', w, line=0, contact=0, dens=.5)
    def rags(u, v): t = TAU * u; r = rim(u) * (.95 + .27 * v); return hit_(np.cos(t) * R[0] * r, np.sin(t) * R[1] * r, (.12 + (1 - v) * rag * (.25 + .75 * np.mod(np.round(u * 22), 2))) * big)                                 # noqa: E306,E704
    f.add(name + 'rag', sheet(rags, 22, 1, .12, close_u=True, zones=('lining', 'suit')), 'suit', w, line=1., contact=.2, dens=.45)
    q, k = [], 0
    while len(q) < spikes and k < 400:
        k += 1; x, y = g.uniform(-1, 1, 2); r = np.hypot(x, y)
        if (r > .74 if not ring_ else abs(r - .74) > .10) or any(np.hypot(x - e[0], y - e[1]) < 1.25 / np.sqrt(spikes) for e in q): continue
        q.append((x, y))
    P = hit_(np.array([e[0] * R[0] for e in q]), np.array([e[1] * R[1] for e in q]), np.full(len(q), -.35)); M = []
    for p, e in zip(P, q): h = big * stick * (1.75 - .7 * np.hypot(*e)) * g.uniform(.8, 1.15); d = n + (a * e[0] + b * e[1]) * .55; d /= np.linalg.norm(d); M.append(horn(p, p + d * h, big * .82, (0, 0, 0), 4, 2, 1., 1., up=tuple(a * .6 + b)))
    f.add(name + 'foam', merge(*M), 'foam', w, line=1., contact=.35, dens=.7)


tear('tearA', (5.0, 14.7, 0), (.62, 1., .30), (0, 0, 1), (2.1, 2.0), 'chest', 1.45, 1, .7, 7, 1.35)                                  # the right shoulder: a crown of spikes
tear('tearB', (-3.6, 9.2, 2.4), (-.50, .05, 1.), (.25, 1, 0), (1.55, 2.5), WT, .95, 2, .9, 7, 1., True)                                            # across the ribs
tear('tearC', (2.9, 5.0, 2.2), (.60, 0, 1.), (-.2, 1, 0), (1.35, 1.8), WT, .85, 3, .9, 6, 1., True)
tear('tearD', (.2, 11.0, -2.), (0, .12, -1.), (0, 1, 0), (1.8, 4.2), WT, 1.4, 4, .9, 9, 1.25, True)                                         # the back seam, for those who fly behind him
tear('tearE', (-5.6, 13.0, -.4), (-1., .35, -.5), (0, 1, 0), (1.3, 1.5), 'chest', 1., 5, .9, 3)

# ---- sleeves, cuffs with searchlights for links, gloves
def SLV(V): q = ss(EL[1] + 3.2, EL[1] - 3.2, V[:, 1]); k = np.clip((EL[1] - V[:, 1]) / (EL[1] - HL[1]), 0, 1); return dict(armL=1 - q, foreL=q * (1 - k), wriL=q * k)              # noqa: E302,E704
AP = np.array([SL + (1.2, .6, 0), SL + (-.5, .1, 0), (SL + EL) / 2 + (-.35, 0, 0), EL, (EL + HL) / 2, HL + (0, .7, 0)]); AR = [1.55, 1.95, 1.62, 1.40, 1.36, 1.58]
f.add('armL', pipe(AP, AR, 12, 16), 'suit', SLV, contact=.2, wobble=.08, dens=.85); f.mirror('armL')
f.add('cuffL', turned([(.95, -.8), (1.42, -.9), (1.62, 0), (1.55, .8), (.95, .8)], 14, edge=70).at(HL + (0, .45, 0), R=look(EL - HL)), 'lining', 'wriL', line=1.); f.add('linkL', turned([(0, 0), (.66, 0), (.72, .30), (.60, .48)], 12, edge=80).at(HL + (-1.50, .5, .25), R=look((-1, 0, .2))), 'band', 'wriL', line=.9); f.add('beadL', turned([(.60, 0), (.52, .14), (.28, .26), (0, .30)], 12, edge=60).at(HL + (-1.95, .5, .34), R=look((-1, 0, .2))), 'acid', 'wriL', line=.8, contact=0); f.mirror('cuffL', 'linkL', 'beadL')
def slit(u, v): t = TAU * u; j = 1 + .24 * (np.mod(np.round(u * 16), 2) * 2 - 1); x, y = np.cos(t) * j * (.03 + .97 * v), np.sin(t) * j * (.03 + .97 * v); a = np.pi + x * .82; Y = EL[1] + 1.2 + y * 2.3; c = np.stack([np.interp(Y, AP[::-1, 1], AP[::-1, i]) for i in range(3)], -1); r = np.interp(Y, AP[::-1, 1], AR[::-1]) + .10; return c + np.stack([np.cos(a) * r, 0 * a, -np.sin(a) * r], -1)                  # noqa: E302,E704
f.add('slitL', rimmed(sheet(slit, 16, 2, .08, close_u=True)), 'ember', SLV, line=0, contact=0); f.mirror('slitL')
PY = [(-.35, 2.4), (.3, 1.5), (-.25, .55), (.32, -.2)]; M = []
for a_, y_ in PY: a = np.pi + a_; Y = EL[1] + y_; c = V3(*[np.interp(Y, AP[::-1, 1], AP[::-1, i]) for i in range(3)]); d = V3(np.cos(a), .1, -np.sin(a)); M.append(horn(c + d * 1.2, c + d * 2.75, .58, (0, 0, 0), 4, 2, 1., 1.))
f.add('slitfoamL', merge(*M), 'foam', SLV, line=1., contact=.3); f.mirror('slitfoamL')
G = Sculpt(res=.155, zone='glove', bone='handL'); G.add(box(hp(.085, .0), (.030 * HK, .070 * HK, .054 * HK), .42)).add(cone(hp(.02, .0), hp(-.02, 0.), .72, .76), .3)
f.sculpt('palmL', G, tris=560, weights='handL', wobble=0); f.mirror('palmL')
fl = lambda z, l, x=0.: [hp(.135, z, x), hp(.150 + l * .48, z * 1.12, x - .004), hp(.150 + l * .78, z * 1.20, x + .002), hp(.150 + l, z * 1.26, x + .010)]                                                                          # noqa: E731
FR = lambda k: [r * HK * k for r in (.0205, .0200, .0190, .0150)]                                                                 # noqa: E731
f.add('idxL', pipe(fl(.040, .205), FR(1.), 8, 10), 'glove', Chain(['idxL', 'jdxL'], tuple(hp(.355, .042)), .35), line=.9, contact=.3)
f.add('finL', merge(pipe(fl(.011, .225), FR(1.), 8, 9), pipe(fl(-.018, .205), FR(.97), 8, 9), pipe(fl(-.045, .165), FR(.90), 8, 9)), 'glove', Chain(['finL', 'ginL'], tuple(hp(.36, -.014)), .35), line=.9, contact=.3)
f.add('thbL', pipe([hp(.035, .034, .006), hp(.085, .078, .016), hp(.150, .098, .022)], [.024 * HK, .0215 * HK, .0165 * HK], 8, 7), 'glove', 'thbL', line=.9, contact=.3); f.mirror('idxL', 'finL', 'thbL')

# ---- what stuck to him on the way up: an office, a mast, a street lamp for a flower
O = lambda *q: V3(-4.55, 16.05, -.2) + V3(*q)                                                                                      # noqa: E731
f.add('floor', plate([(-1.9, -1.5), (-.6, -1.75), (.3, -1.35), (1.7, -1.6), (2.0, -.2), (1.55, .5), (1.8, 1.5), (.2, 1.7), (-.5, 1.3), (-1.7, 1.55), (-2.05, .3)], .55, .10).at(O(0, -.05, 0), (90, 0, 0)), 'lining', 'slab', line=1., contact=.3)
f.add('desk', merge(rounded((1.7, .13, .85), .03, at=O(-.1, .98, .35)), rounded((.40, .8, .75), .03, at=O(-.65, .60, .35)), rounded((.12, .8, .75), .02, at=O(.62, .60, .35))), 'wood', 'slab', line=.8, contact=.3)
f.add('chair', merge(rounded((.62, .14, .62), .05, at=O(.05, .72, -.65)), rounded((.62, .85, .13), .05, at=O(.05, 1.22, -.98)), pipe([O(.05, .2, -.65), O(.05, .7, -.65)], .07, 6, 2)), 'chair', 'slab', line=.8, contact=.3)
f.add('plant', merge(turned([(0, 0), (.24, 0), (.32, .5), (0, .5)], 8, edge=60).at(O(1.35, .22, -.7)).zoned('pot'), *[horn(O(1.35, .65, -.7), O(1.35 + np.cos(a) * .62, 1.55 + .22 * np.sin(a * 3), -.7 + np.sin(a) * .62), .17, (0, .25, 0), 4, 3, 2.5).zoned('leaf') for a in np.arange(6) * TAU / 6 + .3]), 'leaf', 'slab', line=.7, contact=.2)
f.add('light', merge(pipe([O(.45, 1.0, .5), O(.45, 1.5, .52), O(.18, 1.68, .5)], .05, 5, 5).zoned('chair'), turned([(.09, .22), (.30, 0), (0, .02)], 9, edge=60).at(O(.12, 1.46, .48)).zoned('acid')), 'chair', 'slab', line=.7, contact=.2)
W_ = lambda *q: V3(4.3, 15.4, -1.2) + V3(*q)                                                                                        # noqa: E731
f.add('mast', merge(pipe([W_(0, -.6, 0), W_(.35, 2.4, -.2), W_(.15, 4.6, -.35)], [.17, .13, .08], 6, 6), *[pipe([W_(.33 - w, h, -.25), W_(.33 + w, h + .12, -.25)], .06, 5, 2) for w, h in ((1.0, 2.3), (.75, 3.0), (.5, 3.7))]), 'lining', 'mast', line=.8, contact=.2); f.add('beacon', globe(W_(.13, 4.85, -.37), .34, 9, 6), 'ember', 'mast', line=.8, contact=0)
LO = onto(S, 3.1, 10.2, .15, 9.); L_ = lambda *q: LO + V3(*q)                                                                       # noqa: E731
f.add('lamp', merge(pipe([L_(-.7, -1.9, -.1), L_(0, 0, .25), L_(.35, 1.9, .75), L_(.55, 3.2, 1.2), L_(.75, 3.55, 2.2)], [.24, .22, .19, .17, .17], 7, 11), rounded((1.25, .34, 1.9), .12, at=L_(.85, 3.55, 2.8), deg=(8, 12, 0)), ring(L_(0, 0, .25), .30, .10, 10, 5)), 'shaft', 'lamp', line=.9, contact=.3); f.add('bulb', merge(rounded((1.0, .42, 1.55), .16, at=L_(.85, 3.24, 2.8), deg=(8, 12, 0))), 'warm', 'lamp', line=.7, contact=0)

HH.coats(f, True)
f.coat('suit', '#ffffff', shade='#8c7ce0', hi='#ffffff', rim='#c4b4ff', scuff=0, grime=0, dots=1., shine=.05, light=.75); f.coat('lining', '#4a2aa8', shade='#1e0c58', hi='#a88cff', shine=.25, scuff=0, grime=0); f.coat('shirt', '#2e1a78', shade='#160844', hi='#8f78ff', shine=.15, scuff=0, grime=0); f.coat('glove', '#fbf8ff', shade='#9a86e6', hi='#ffffff', scuff=0, grime=0, dots=.8)
f.coat('wood', '#d98a4a', shade='#8a3c3c', scuff=0, grime=0); f.coat('chair', '#ff4f9a', shade='#a81870', scuff=0, grime=0); f.coat('pot', '#fff2d8', shade='#b08ad0', scuff=0, grime=0); f.coat('leaf', '#5fd04a', shade='#1f7a5a', scuff=0, grime=0); f.coat('warm', '#fff0a8', shade='#ffc04a', glow=1., ao=0, crease=0, solid=0, dots=0, scuff=0, grime=0)


@f.under
def pattern(t):
    HH.under(t, C, K, True); x, y, z = t.P.T; j = t.at('jacket') * (z > .5) * t.edge(np.abs(x) - VX(y)) * (y > y0); t.fill(j, '#2e1a78'); t.fill(j * t.edge(np.abs(np.mod(x / .42 + .5, 1) - .5) * .42 - .03), '#5a3cc4')
    t.fill(t.at('jacket') * (y < 1.05), '#d9d0ff'); t.fill(t.at('jacket') * t.edge(np.abs(y - 1.9) - .85), '#24125e'); e = t.at('tie'); t.fill(e * t.bands(y + x * .8, 1.15, .22), '#3f9a1c'); l = t.at('lining') * t.at('skirt', 'collar'); t.dots(l, .22, '#7a5ae0', pitch=6)
    for n_, c, R in TEARS: d = np.sqrt((((t.P - c) / R) ** 2).sum(1)); e = t.at(n_); t.fill(e * ss(1.1, .55, d), '#ff9a2a'); t.fill(e * ss(.75, .15, d), '#fff07a')                              # white-hot in the middle


@f.over
def ink(t):
    HH.over(t, C, K, True); x, y, z = t.P.T; j = t.at('jacket'); t.fill(j * (z > .5) * t.line(np.abs(x) - VX(y), .045) * (y > y0), INK); t.fill(j * (z > .5) * t.edge(np.abs(x - .04) - .035) * (y < y0) * (y > 2.8), INK); [t.fill(j * t.line(y - q, .05), INK) for q in (1.05, 2.75)]
    t.stroke([(-1.9, 13.9, 4), (-3.2, 13.2, 4), (-4.3, 11.9, 4)], .05, '#8c7ce0', on='jacket', depth=2.); t.stroke([(1.9, 9.2, 4), (2.6, 7.6, 4), (2.2, 6.0, 4)], .05, '#8c7ce0', on='jacket', depth=2.); [t.stroke([hp(.045, d, -.036), hp(.125, d * 1.05, -.034)], .05, '#6a58c8', on='palmL', depth=.6) for d in (-.028, .0, .028)]


# ---- moves. ld, rd: where the fingers point; ln, rn: where the palm looks
def frame(d, n, s): d = d / max(np.linalg.norm(d), 1e-6); n = n - d * (n @ d); n = n / max(np.linalg.norm(n), 1e-6); a, b = V3(0, -1, 0), V3(-s, 0, 0); return np.stack([d, n, np.cross(d, n)], 1) @ np.stack([a, b, np.cross(a, b)], 1).T                    # noqa: E302,E704


def before(p, g, to, Ro): p.rot('chest', *g['cr']); g['lM'] = frame(g['ld'], g['ln'], -1); g['rM'] = frame(g['rd'], g['rn'], 1)            # noqa: E704


def after(p, g, to, Ro):
    for n, s in (('L', -1), ('R', 1)):
        l = n.lower(); a, b, c = g['i' + l][0], g['q' + l][0], g['z' + l][0]; p.rot('idx' + n, 0, 0, -s * 78 * a); p.rot('jdx' + n, 0, 0, -s * 100 * a); p.rot('fin' + n, 0, 0, -s * 84 * b); p.rot('gin' + n, 0, 0, -s * 104 * b); p.rot('thb' + n, 34 * b, 0, -s * 30 * b); p.size('hand' + n, c, c, c)
    HH.open_(p, g['op'][0], flap=g['fl'][0]); HH.horn_out(p, g['ho'][0]); p.move('mic', *(g['mi'] * K)); p.rot('mic', *g['mr']); p.rot('tie', g['tx'][0]); p.rot('tie1', g['tx'][0] * .6); p.rot('tie2', g['tx'][0] * .5)
    for n in 'LR': p.rot('lid' + n, g['lid'][0])


R_ = Puppet(dict(cr=[0, 0, 0], LH=[-10.4, 5.15, 8.4], ld=[-.50, -.10, .86], ln=[0, -1, 0], RH=[9.4, 11.4, 8.2], rd=[-.12, 1, .10], rn=[-.75, 0, .65], le=[-1, .25, -.45], re=[1, -.5, -.3], il=.05, ir=.05, ql=.05, qr=.8, zl=1., zr=1., op=0., fl=0., ho=0., mi=[0, 0, 0], mr=[0, 0, 0], lid=0., tx=0.), before, after, hands='root', legs=False, stretch=True, wrist='wri', pairs=(('il', 'ir'), ('ql', 'qr'), ('zl', 'zr')))
R_.SWAP = {'LH': 'RH', 'RH': 'LH', 'le': 're', 're': 'le', 'ld': 'rd', 'rd': 'ld', 'ln': 'rn', 'rn': 'ln'}; _flip = R_.flip
def flip(d): q = _flip(d); q['cr'] = d['cr'] * V3(1, -1, -1); return q                                                                    # noqa: E302,E704
mk, on, track = R_.mk, R_.on, R_.track; B0 = mk(); BEAT = .375
SW = [(['tie', 'tie1', 'tie2'], 1.0, .24, .9), (['lamp'], 1.4, .2, .5), (['mast'], 1.8, .15, .5)]; SWP = SW + [(['pet0', 'pet1', 'pet2', 'pet3'], 3., .25, .3)]
C2 = lambda *a, **k: f.clip(*a, floor=None, **{'follow': SW, **k})                                                                 # noqa: E731


def idle(p, t, u):                                                                                                              # one hand on the edge of the hole, one finger up; the head nods to the beat, and he hates that
    a, b = np.sin(TAU * u), np.sin(TAU * 2 * u); n = abs(np.sin(np.pi * t / (2 * BEAT))) ** 3; g = mk(hip=[.35 * a, .15 * b, 0], cr=[2 + 1.0 * b, 3 * a, 1.2 * a], br=[1 + b, 0, 0], hd=[3 + 5.5 * n, -4 * a, -3 * a]); g['RH'] = g['RH'] + V3(.5 * a, .5 * b + .35 * n, .3 * a); on(p, g); p.rot('handR', 0, 0, 9 * np.sin(TAU * 2 * u + .5))


C2('idle', 8 * BEAT, loop=True, fn=idle)


def move(p, t, u): a = np.sin(TAU * u); g = mk(hip=[.7 * a, 0, .3], cr=[6, 5 * a, 2.5 * a], hd=[0, -5 * a, -4 * a]); g['RH'] = g['RH'] + V3(1.0 * a, .6 * np.cos(TAU * 2 * u), 0); on(p, g)                                    # noqa: E704


C2('move', 4 * BEAT, loop=True, fn=move)


def hurt(p, t, u): k = hit(u); on(p, mk(hip=[0, 0, -.6 * k], br=[-4 * k, 0, 0], cr=[2 - 7 * k, 7 * k, 0], hd=[3 - 14 * k, 9 * k, -8 * k], op=20 * k)); p.squash('head', 1 - .05 * k)                                                       # noqa: E302,E704


f.clip('hurt', .30, fn=hurt, floor=None)
EARS = dict(LH=[-5.4, 18.6, 1.6], RH=[5.4, 18.6, 1.6], ld=[.12, 1, -.1], rd=[-.12, 1, -.1], ln=[1, 0, 0], rn=[-1, 0, 0], le=[-1, -.1, .3], re=[1, -.1, .3], il=.1, ir=.1, ql=.1, qr=.1)


def stun(p, t, u):                                                                                                              # both hands on his ears, the head turns in circles, the petals flap
    a, b = np.sin(TAU * u), np.cos(TAU * u); on(p, mk(hip=[.9 * a, -.4, .4 * b], cr=[8 + 4 * b, 4 * a, 5 * a], hd=[6 * b, 0, 9 * a], op=46 + 12 * np.sin(TAU * 3 * u), mi=[0, .04 * b, .10], mr=[0, 14 * a, 0], ho=.2, **EARS))


C2('stun', 2.25, loop=True, fn=stun, follow=SW)
TA = mk(RH=[.8, 15.0, 7.6], rd=[-.02, 1, -.12], rn=[0, 0, -1], re=[1, -.45, .1], ir=0., qr=1., zr=1.25, cr=[-3, 0, 0], hd=[7, 0, 0]); g_ta = track([(0, B0, None), (.42, TA, 'back'), (1.15, mk(TA, hd=[9, 0, 7], cr=[6, 0, 0]), 'ease'), (1.8, B0, 'ease')])


def taunt(p, t, u): on(p, g_ta(t))                                                                                                 # the finger. Twenty-five meters of it


C2('taunt', 1.8, fn=taunt, events=[(.42, 'tick')])

# he climbs out of the hole: a hand, another hand, then rather a lot of him
UP = dict(LH=[-10.4, 5.15, 8.4], RH=[10.4, 5.15, 8.4], ld=[-.50, -.10, .86], rd=[.50, -.10, .86], ln=[0, -1, 0], rn=[0, -1, 0], re=[1, .25, -.45], qr=.05, zl=1.15, zr=1.15)
def lo(d, **k): return mk({**B0, **{a: np.atleast_1d(np.asarray(b, float)) for a, b in d.items()}}, **k)                                  # noqa: E302,E704
S0 = lo(UP, hip=[0, -36, -1], hd=[30, 0, 0], LH=[-7.5, -13, 6], RH=[7.5, -13, 6], ld=[0, 1, 0], rd=[0, 1, 0], ln=[0, 0, 1], rn=[0, 0, 1]); S1 = lo(UP, hip=[0, -27, -1], hd=[30, 0, 0], LH=[-9.6, 9.5, 7.6], RH=[7.5, -8, 6], ld=[-.2, 1, .4], rd=[0, 1, 0], ln=[0, 0, 1], rn=[0, 0, 1]); S2 = lo(UP, hip=[0, -25.5, -1], hd=[28, 0, 0], RH=[9.6, 9.5, 7.6], rd=[.2, 1, .4], rn=[0, 0, 1]); S3 = lo(UP, hip=[0, -24.5, -1], hd=[26, 0, 0]); S4 = lo(UP, hip=[0, 1.6, .8], cr=[14, 0, 0], hd=[14, 0, 0]); S5 = lo(UP, hip=[0, .4, 0], cr=[-6, 0, 0], hd=[-12, 0, 0], op=10)
g_sp = track([(0, S0, None), (.45, S1, 'out'), (.62, lo(UP, hip=[0, -26.5, -1], hd=[30, 0, 0], RH=[8, -4, 6], rd=[0, 1, 0], rn=[0, 0, 1]), 'in'), (1.0, S2, 'out'), (1.16, S3, 'in'), (2.35, S4, 'ease'), (2.80, S5, 'ease'), (3.05, S5, None), (3.6, B0, 'ease')])


def spawn(p, t, u): on(p, g_sp(t))


C2('spawn', 3.6, fn=spawn, events=[(.62, 'land'), (1.16, 'land'), (2.75, 'roar')])

# the arm along the roof. swipeL: his right arm, from his right (+62) to his left (-62) in a second and a half
def pol(a, r, y): return V3(np.sin(np.radians(a)) * r, y, np.cos(np.radians(a)) * r)                                                   # noqa: E302,E704


SWP0 = mk(hip=[.8, .3, -.8], cr=[-6, 26, -8], br=[-3, 8, 0], hd=[2, -30, 8], RH=[15.6, 20.4, -2.0], rd=[.35, 1, -.15], rn=[-.75, .1, .65], re=[1, -.4, -.5], ir=0., qr=0., zr=1.35); SWH = mk(SWP0, RH=[13.2, 21.0, 1.5], rd=[.1, 1, .25], rn=[-.4, -.2, .9])
g_tw = track([(0, B0, None), (.30, mk(RH=[8.0, 6.5, 7.0], rd=[.3, -.3, 1], rn=[-.4, -1, 0], qr=.3, cr=[7, -8, 0], hd=[6, 0, 0]), 'ease'), (.72, SWP0, 'back'), (1.1, SWP0, None)]); g_dw = track([(0, SWP0, None), (.08, SWH, 'ease'), (.22, mk(SWP0, cr=[20, 18, -6], hip=[.5, -.6, .9], hd=[-12, 20, 0]), 'in'), (.97, mk(SWP0, cr=[22, -6, 0], hip=[0, -.6, 1.5], hd=[-14, 0, 0]), None), (1.72, mk(SWP0, cr=[18, -30, 5], hip=[-.8, -.5, .9], hd=[-10, -22, 0]), None), (2.4, B0, 'ease')])


def tell_swipe(p, t, m): g = g_tw(t); d = R_.mk(**{k: g[R_.C[i]:R_.C[i + 1]] for i, k in enumerate(R_.K)}); on(p, m(d)); p.rot('hand' + ('R' if m(d) is d else 'L'), 0, 0, 4 * tremble(t, .70, .78, 1.1, 8))                        # noqa: E704


def do_swipe(p, t, m):
    g = g_dw(t); d = R_.mk(**{k: g[R_.C[i]:R_.C[i + 1]].copy() for i, k in enumerate(R_.K)}); w = ramp(t, .10, .22) * (1 - ramp(t, 1.72, 2.15)); a = key(t, (.22, 62.), (1.72, -62., 'lin'), (2.3, -80.)); y = key(t, (0, 21.), (.08, 21.), (.22, 5.25, 'in'), (1.72, 5.25), (2.1, 9.)); tan = V3(-np.cos(np.radians(a)), 0, np.sin(np.radians(a)))
    d['RH'] = lerp(d['RH'], pol(a, 16.5, y), w); d['rd'] = lerp(d['rd'], pol(a + 10, 1., -.06), w); d['rn'] = lerp(d['rn'], tan * .55 + V3(0, -1, 0), w); d['re'] = lerp(d['re'], [.6, .5, -.6], w); on(p, m(d))


one = lambda d: d                                                                                                                 # noqa: E731
for n_, m_ in (('L', one), ('R', flip)): C2('tell_swipe' + n_, 1.1, fn=lambda p, t, u, m=m_: tell_swipe(p, t, m)); C2('do_swipe' + n_, 2.4, fn=lambda p, t, u, m=m_: do_swipe(p, t, m), events=[(.22, 'strike')])

# the clap
CL0 = mk(hip=[0, .5, -1.0], cr=[-8, 0, 0], br=[-4, 0, 0], hd=[6, 0, 0], LH=[-15.0, 15.0, 4.5], RH=[15.0, 15.0, 4.5], ld=[-.25, .9, .5], rd=[.25, .9, .5], ln=[1, 0, .35], rn=[-1, 0, .35], le=[-1, -.5, -.3], re=[1, -.5, -.3], ql=0., qr=0., il=0., ir=0., zl=1.35, zr=1.35); CL1 = mk(CL0, hip=[0, -.3, 1.4], cr=[14, 0, 0], br=[4, 0, 0], hd=[-8, 0, 0], LH=[-1.05, 11.0, 12.0], RH=[1.05, 11.0, 12.0], ld=[0, .75, .7], rd=[0, .75, .7], ln=[1, 0, 0], rn=[-1, 0, 0], op=26, lid=30)
g_tc = track([(0, B0, None), (.60, CL0, 'back'), (1.0, CL0, None)]); g_dc = track([(0, CL0, None), (.16, CL1, 'in'), (.24, mk(CL1, op=34), None), (.55, CL0, 'ease'), (.75, CL0, None)])


def tell_clap(p, t, u): on(p, g_tc(t)); q = tremble(t, .58, .66, 1.0, 9); p.rot('handL', 0, 0, 4 * q); p.rot('handR', 0, 0, -4 * q)             # noqa: E302,E704
def do_clap(p, t, u): on(p, g_dc(t))                                                                                              # noqa: E302


C2('tell_clap', 1.0, fn=tell_clap); C2('do_clap', .75, fn=do_clap, events=[(.16, 'strike')], follow=SWP)

# he breathes in the night: hands on the edge, the whole head a drain. The code plays it at .15, so everything here is six times too fast
SU0 = lo(UP, hip=[0, 1.6, -1.6], cr=[-14, 0, 0], br=[-7, 0, 0], hd=[-22, 0, 0], LH=[-14.5, 14.0, 1.0], RH=[14.5, 14.0, 1.0], ld=[-.8, .5, .3], rd=[.8, .5, .3], ln=[.3, 0, 1], rn=[-.3, 0, 1], op=58, fl=0, zl=1.25, zr=1.25); SU1 = lo(UP, hip=[0, -.6, 2.2], cr=[20, 0, 0], br=[8, 0, 0], hd=[-26, 0, 0], LH=[-11.4, 5.15, 9.4], RH=[11.4, 5.15, 9.4], op=98, tx=-46., mi=[0, -.05, .16])
g_tu = track([(0, B0, None), (.70, SU0, 'back'), (1.0, SU0, None), (1.3, SU1, 'ease')])


def tell_swallow(p, t, u): on(p, g_tu(t)); q = tremble(t, .55, .70, 1.05, 9); [p.rot('pet%d' % i, 5 * q * (-1) ** i) for i in range(0)]; p.rot('head', 0, 0, 2 * q)                                   # noqa: E302,E704


def do_swallow(p, t, u):
    a, b = np.sin(TAU * 2 * u), np.cos(TAU * 2 * u); on(p, mk(SU1, hip=[.5 * a, -.6 + .3 * b, 2.2], cr=[20 + 2 * b, 2 * a, 1.5 * a], hd=[-26, 0, 5 * a], op=95 + 5 * np.sin(TAU * 5 * u), fl=3 * np.sin(TAU * 4 * u), tx=-46 + 9 * np.sin(TAU * 4 * u), mi=[.03 * np.sin(TAU * 6 * u), -.05, .16 + .05 * b], mr=[0, 0, 9 * np.sin(TAU * 5 * u)], ho=.2))


C2('tell_swallow', 1.3, fn=tell_swallow, follow=[SW[1], SW[2]]); C2('do_swallow', 1.0, fn=do_swallow, events=[(.03, 'strike')], follow=[])

# the megaphone: hands round the mouth; what comes out is violet and has corners
BE0 = mk(hip=[0, .8, -1.6], cr=[-12, 0, 0], br=[-5, 0, 0], hd=[-4, 0, 0], LH=[-5.6, 16.4, 6.0], RH=[5.6, 16.4, 6.0], ld=[.05, .85, .55], rd=[-.05, .85, .55], ln=[1, 0, -.25], rn=[-1, 0, -.25], le=[-1, -.4, .1], re=[1, -.4, .1], ql=.12, qr=.12, il=.12, ir=.12, zl=1.35, zr=1.35, op=30); BE1 = mk(BE0, hip=[0, -.4, 1.8], cr=[16, 0, 0], br=[5, 0, 0], hd=[-14, 0, 0], LH=[-5.4, 14.6, 10.4], RH=[5.4, 14.6, 10.4], op=62, mi=[0, .02, .42], ho=1.)
g_tb = track([(0, B0, None), (.66, BE0, 'back'), (1.1, BE0, None)]); g_db = track([(0, BE0, None), (.09, BE1, 'out'), (.75, BE1, None)])


def tell_beam(p, t, u): on(p, g_tb(t)); q = tremble(t, .62, .72, 1.1, 10); p.rot('head', 1.6 * q); p.move('mic', z=.12 * K * abs(q))             # noqa: E302,E704
def do_beam(p, t, u): on(p, g_db(t)); q = np.sin(TAU * t / .11) * ramp(t, .07, .12); p.rot('head', 1.0 * q); p.size('mic', 1 + .06 * q)          # noqa: E302,E704


C2('tell_beam', 1.1, fn=tell_beam); C2('do_beam', .75, fn=do_beam, events=[(.09, 'strike')], follow=[])

# the last chord: he cannot hold it any longer, and sings
OP0 = mk(cr=[14, 0, 0], br=[5, 0, 0], **{**EARS, 'hd': [16, 0, 0]}, op=8, hip=[0, -1.2, .4]); OP1 = mk(hip=[0, 1.6, .4], cr=[-6, 0, 0], br=[-3, 0, 0], hd=[14, 0, 0], LH=[-13.6, 19.0, 3.4], RH=[13.6, 19.0, 3.4], ld=[-.45, 1, .25], rd=[.45, 1, .25], ln=[.5, 0, 1], rn=[-.5, 0, 1], ql=0., qr=0., il=0., ir=0., zl=1.25, zr=1.25, op=100, ho=1., mi=[0, .06, .46], lid=-14)
g_op = track([(0, B0, None), (.40, OP0, 'ease'), (.80, OP0, None), (1.05, OP1, 'back'), (2.2, OP1, None)])


def open__(p, t, u): on(p, g_op(t)); q = tremble(t, .38, .60, .84, 9); k = ramp(t, 1.05, 1.2) * np.sin(TAU * t / .275); p.rot('head', 0, 0, 2 * q + 2.2 * k); p.squash('mic', 1 + .07 * k)                      # noqa: E302,E704


C2('open', 2.2, fn=open__, events=[(1.02, 'roar')])

# and that is how it goes: he sinks. The hands hold the edge a little longer; one of them has something to say
F1 = mk(OP1, op=72, ho=.25, mi=[0, .02, .30], hd=[8, 0, 0], cr=[4, 0, 0], br=[0, 0, 0], hip=[0, .4, 0], LH=[-11.4, 12.5, 7.0], RH=[11.4, 12.5, 7.0], ld=[-.4, .4, 1], rd=[.4, .4, 1], ln=[0, -1, .3], rn=[0, -1, .3], ql=.3, qr=.3); F2 = lo(UP, hip=[0, -17.4, -1.4], hd=[-20, 0, 6], op=30, mi=[0, .12, .36], ho=.2, zl=1.25, zr=1.25); F3 = mk(F2, RH=[4.6, 9.6, 8.6], rd=[-.05, 1, .05], rn=[-.2, 0, -1], re=[1, 0, 0], qr=1., ir=0., op=0., mi=[0, 0, 0], ho=0.); F4 = mk(F3, hip=[0, -46, -1.4], LH=[-9.6, -22, 6], RH=[4.6, -20.5, 7], ld=[-.1, 1, .1], ln=[0, 0, 1])
g_fa = track([(0, B0, None), (.35, F1, 'ease'), (.95, F1, None), (2.0, F2, 'in'), (2.12, mk(F2, hip=[0, -16.6, -1.4]), 'out'), (2.75, mk(F2, hip=[0, -17.4, -1.4]), 'ease'), (3.15, F3, 'back'), (3.75, F3, None), (4.6, F4, 'in'), (5.0, F4, None)])


def fall(p, t, u): on(p, g_fa(t)); k = ramp(t, .5, 1.9); q = np.sin((t - .4) * 13) * bump(t, .4, 2.0); p.rot('chest', 0, 0, 3 * q); p.rot('head', 0, 0, -5 * q); p.size('body', 1 + .05 * k, 1 - .10 * k, 1 + .05 * k); p.rot('handR', 0, 0, 14 * np.sin(TAU * (t - 3.15) / .30) * bump(t, 3.1, 3.8))                    # noqa: E302,E704


for n_ in ('fall', 'die'): C2(n_, 5.0, fn=fall, events=[(.05, 'toot'), (2.0, 'land'), (3.2, 'tick'), (3.5, 'tick')])

f.hit('head', 'sphere', 4.1, (0, 3.9, .8), 'weak', 'open'); f.hit('chest', 'box', (12.4, 8.6, 6.4), (0, 2.6, .3)); f.hit('hips', 'box', (10.8, 12.6, 7.4), (0, .9, .2)); f.hit('armL', 'capsule', (2.0, 10.), (-1.2, -4.0, -.3)); f.hit('armR', 'capsule', (2.0, 10.), (1.2, -4.0, -.3)); f.hit('foreL', 'capsule', (1.8, 10.4), (0, -4.4, .9)); f.hit('foreR', 'capsule', (1.8, 10.4), (0, -4.4, .9)); f.hit('handL', 'capsule', (1.6, 6.8), (0, -3.2, 0))
f.point('mouth', 'mic', tuple(C + V3(0, 0, .5) * K), model=True); f.point('head', 'head', tuple(C), model=True); f.point('armL', 'handL', tuple(hp(.09, 0)), model=True); f.point('armR', 'handR', tuple(hp(.09, 0) * V3(-1, 1, 1)), model=True); f.point('hand', 'handR', tuple(hp(.09, 0) * V3(-1, 1, 1)), model=True)

if __name__ == '__main__': f.main()                                                                                              # without --look: the kit's camera sees 80 m, he needs more: foes/_f3b.py far bighush sheet | clips | sky=clip:sec,..

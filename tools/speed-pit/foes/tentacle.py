"""TENTACLE: one of calamari's arms, on dish duty. A yellow rubber glove on the end, because he has standards. Comes up through the drain and wears the grate as a collar. Proud of: clean hands. Hit: shakes the hand that got hit."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))                                                    # noqa: E401,E702
from _f2b import *                                                                                                                # noqa: F401,F403

f = Foe('tentacle', 'TENTACLE', 'He washes. You get dried.', floor=2, size=3.0, radius=.35, height=3.0, tex=1024, pen=.0095, accent='#ff5a2a', stats=dict(hp=130, speed=1.0), stride=0, outline=1.2, pitch=7)
N = 10; Y = np.array([.02, .30, .58, .86, 1.13, 1.39, 1.64, 1.87, 2.09, 2.32]); YE = 2.50                                      # ten bones, straight up; t9 is the wrist and the palm
f.bone('root', None, (0, 0, 0)); f.bone('grate', 'root', (0, .05, 0))
for i in range(N): f.bone('t%d' % i, 't%d' % (i - 1) if i else 'root', (0, Y[i], 0))
FG = [(-.105, 2.63, .33, -9), (-.036, 2.665, .37, -3), (.036, 2.66, .36, 3), (.105, 2.62, .30, 10)]                                 # x, y of the knuckle, length, spread
for i, (x, y, l, a) in enumerate(FG): d = rot((0, 0, a)).T @ V3(0, 1, 0); d = V3(np.sin(np.radians(a)), np.cos(np.radians(a)), 0); f.bone('f%d0' % i, 't9', (x, y, 0)); f.bone('f%d1' % i, 'f%d0' % i, V3(x, y, 0) + d * l * .48)
f.bone('th0', 't9', (.13, 2.42, .02)); f.bone('th1', 'th0', (.27, 2.52, .05))

R_ = lambda y: np.interp(y, [0, .15, .6, 1.2, 1.8, 2.2, 2.4], [.235, .215, .185, .155, .120, .098, .092])                          # noqa: E731  half width of the arm
S = Sculpt(res=.0145, zone='skin', bone='t0'); ys = np.linspace(-.06, 2.36, 26); S.add(tube([(0, y, 0) for y in ys], [float(R_(max(y, 0))) for y in ys], 30))
SY = []; y = .20
while y < 2.05: SY.append(y); y += .085 + .33 * R_(y)
for k, y in enumerate(SY):                                                                                                        # suckers in two rows, on the side that slaps (+Z when it bends over)
    for s in (-1, 1): r = R_(y) * (.40 if s < 0 else .36); a = np.radians(24 * s); c = V3(np.sin(a), 0, np.cos(a)); yy = y + .05 * s; q = c * R_(yy); S.add(cone(tuple(q * .86 + (0, yy, 0)), tuple(q * 1.08 + (0, yy, 0)), r * .98, r * .86), .010, 'sucker').cut(ball(tuple(q * (1.08 + .04) + c * r * .92 + (0, yy, 0)), r * .78), .008, 'cupz')
S.add(tube([(0, y, -R_(y) * .92) for y in np.linspace(.1, 2.2, 14)], [.055 * float(R_(y)) / .2 for y in np.linspace(.1, 2.2, 14)], 24), .05).cut(box((0, -.52, 0), (.6, .52, .6), .001), .002)
f.sculpt('arm', S, tris=5200, weights=lambda V: {('t%d' % i): w for i, w in enumerate(Chain(['t%d' % i for i in range(N)], (0, YE, 0), .95)(f.sk, V, None)[:, [f.sk.i('t%d' % i) for i in range(N)]].T)}, wobble=lambda V: .25 * ss(.3, 2., V[:, 1]), contact=.5, line=.9)

# ---- the glove
G = Sculpt(res=.0125, zone='glove', bone='t9'); G.add(ell((0, 2.50, 0), (.150, .175, .090))).add(tube([(0, 2.13, 0), (0, 2.22, 0), (0, 2.34, 0), (0, 2.44, 0)], [.150, .122, .112, .118], 12), .05); G.add(torus((0, 2.115, 0), .150, .024), .012, 'cuff')
for i, (x, y, l, a) in enumerate(FG):
    d = V3(np.sin(np.radians(a)), np.cos(np.radians(a)), 0); b = V3(x, y - .06, 0); G.add(tube([tuple(b), tuple(b + d * (l * .5 + .03)), tuple(b + d * (l + .02))], [.050, .052, .046], 10), .018, 'glove', 'f%d0' % i)
G.add(tube([(.09, 2.40, .01), (.19, 2.46, .03), (.27, 2.52, .05), (.325, 2.62, .06)], [.062, .058, .055, .046], 12), .03, 'glove', 'th0')
G.groove(plane((0, 1, 0), 2.235), .007, .008); G.groove(plane((0, 1, 0), 2.275), .007, .008)


def wglove(V):
    x, y, z = V.T; W = {}; tot = np.zeros(len(V)); th = ss(.145, .20, x - .10 * (y > 2.6)) * (y < 2.70) * ss(2.36, 2.44, y + .3 * (x - .13)); t1 = th * ss(.24, .30, x + .6 * (y - 2.52)); W['th0'] = th - t1; W['th1'] = t1; tot += th; D = np.stack([np.hypot(x - (fx + np.sin(np.radians(a)) * (y - fy)), z) for fx, fy, l, a in FG]); b = np.argmin(D, 0)
    for i, (fx, fy, l, a) in enumerate(FG): m = (b == i) * (1 - th); k = m * ss(fy - .035, fy + .045, y); k1 = k * ss(fy + l * .48 - .035, fy + l * .48 + .035, y); W['f%d0' % i] = k - k1; W['f%d1' % i] = k1; tot += k
    c = (1 - tot); w8 = c * ss(2.32, 2.20, y); W['t8'] = w8; W['t9'] = c - w8; return W


f.sculpt('glove', G, tris=3000, weights=wglove, contact=.5, line=.9)

# ---- the grate he came through, water, suds
O = [(np.cos(a), np.sin(a)) for a in np.linspace(0, TAU, 25)[:-1]]
f.add('rim', ring((0, .12, 0), .325, .046, 24, 6, sq=1.25), 'steel', 'grate', line=.9, contact=.4)
f.add('shards', merge(*[horn(V3(np.sin(a) * .32, .10, np.cos(a) * .32), V3(np.sin(a + b) * (r + .17), h + .02, np.cos(a + b) * (r + .17)), .046, (0, .06, 0), 5, 4, .5) for a, b, r, h in ((.3, .1, .255, .30), (1.15, -.1, .27, .24), (2.0, .15, .25, .33), (2.9, 0, .27, .22), (3.7, .1, .25, .31), (4.5, -.12, .27, .25), (5.4, .1, .25, .35))]), 'steel', 'grate', line=.9, contact=.4)
Q = Sculpt(res=.015, zone='foam', bone='root'); rng = np.random.default_rng(8); Q.add(ell((0, .0, 0), (.44, .07, .44)))
for k in range(15): a = k / 15 * TAU + rng.uniform(-.15, .15); r = rng.uniform(.40, .52); Q.add(ball((np.sin(a) * r, rng.uniform(.01, .05), np.cos(a) * r), rng.uniform(.07, .125)), .012)
f.sculpt('foam', Q, tris=1000, weights='root', wobble=.35, contact=.5, line=.7)
f.add('suds', merge(*[globe(q, r, 8, 6) for q, r in (((-.10, 2.52, -.085), .050), ((-.045, 2.56, -.10), .040), ((-.06, 2.485, -.10), .034), ((-.105, 1.30, -.10), .050), ((-.13, 1.24, -.065), .034), ((.12, .74, -.12), .045))]), 'foam', lambda V: {'t9': (V[:, 1] > 2) * 1., 't4': ((V[:, 1] > 1) & (V[:, 1] < 2)) * 1., 't2': (V[:, 1] < 1) * 1.}, line=.7, contact=.4)

f.coat('skin', '#e84f9c', shade='#62208a', hi='#ffd0ea', rim='#e07af0', shine=.26, dots=.9, scuff=0, grime=0, ao=.6); f.coat('sucker', '#ffd2c4', shade='#b8488e', hi='#ffffff', shine=.3, line=.6, scuff=0, grime=0, ao=.5); f.coat('cupz', '#a82e7e', shade='#5a1a5e', light=.3, scuff=0, grime=0, ao=.7)
f.coat('glove', '#ffd21f', shade='#f08a1e', hi='#fffbd0', rim='#fff080', shine=.42, dots=.9, scuff=0, grime=0, ao=.35); f.coat('cuff', '#ffe45a', shade='#f08a1e', hi='#fffbd0', shine=.4, scuff=0, grime=0); f.coat('steel', '#a8bccb', shade='#3c4a7a', hi='#ffffff', rim='#50d0d0', shine=.5, scuff=.5, grime=.3); f.coat('foam', '#f2fbff', shade='#8fc4ec', hi='#ffffff', shine=.5, dots=.7, scuff=0, grime=0, ao=.6)


@f.under
def pattern(t):
    x, y, z = t.P.T; k = t.at('skin'); n = t.noise(6, 2, 4); t.fill(k * ss(-.02, -.05, z + .03 * np.sin(y * 9)), '#b42c96'); t.fill(k * ss(.60, .62, n) * (z < .05), '#7e2496'); t.fill(k * ss(.70, .72, n) * (z < .05), '#ff8ac0'); t.fill(k * t.edge(np.abs(x) - R_(y) * .72) * (z > 0), '#ffb0c4')


@f.over
def drawings(t):
    for y in SY[::1]: t.stroke([(-R_(y) * .95, y + .10, .02), (-R_(y) * .98, y + .09, -.04), (-R_(y) * .7, y + .085, -R_(y) * .7)], .006, '#5a1a7e', on='skin', depth=9) if int(y * 10) % 2 else None
    t.spots(34, .020, '#5a1a7e', on='skin', seed=5); t.spots(20, .014, '#ffa0d0', on='skin', seed=9)
    t.stroke([(-.085, 2.36, .10), (-.10, 2.50, .10), (-.088, 2.60, .10)], .010, '#fffbd8', on='glove', depth=9)
    for (x, y, l, a) in FG:
        d = V3(np.sin(np.radians(a)), np.cos(np.radians(a)), 0); c = V3(x, y, 0); t.stroke([c + d * (l * .66) + (-.016, 0, .06), c + d * (l * .84) + (-.014, 0, .06)], .008, '#fffbd8', on='glove', depth=9)
        for q in (.30, .46): t.stroke([c + d * l * q + (-.035, 0, .05), c + d * l * q + (0, -.008, .06), c + d * l * q + (.035, 0, .05)], .0045, '#b8501a', on='glove', depth=9)
    for q in ((-.05, 2.46), (.03, 2.42), (.06, 2.50), (-.02, 2.53), (.0, 2.36)): t.stroke([(q[0] - .018, q[1], .10), (q[0] + .018, q[1] + .006, .10)], .005, '#b8501a', on='glove', depth=9)


# ---- moves: bends are absolute lean angles of the ten bones, + = forward
SW = [(['t%d' % i for i in range(5, 10)], 2.4, .28, .55), (['f%d1' % i for i in range(4)] + ['th1'], 4., .3, .5)]
FIST, OPEN, REL = 1., -.12, .16


def bend(p, lean, side=0., yaw=0., stretch=1.):
    """lean: ten angles from the vertical (forward +), side the same to its right, yaw turns the whole arm."""
    lean = np.broadcast_to(np.asarray(lean, float), N); side = np.broadcast_to(np.asarray(side, float), N)
    for i in range(N): p.rot('t%d' % i, lean[i] - (lean[i - 1] if i else 0), 0, -(side[i] - (side[i - 1] if i else 0)))
    if yaw: p.rot('t0', 0, yaw, 0)
    if stretch != 1: p.size('t0', stretch ** -.4, stretch, stretch ** -.4)
    return p


def hand(p, fist=REL, thumb=None, spread=0., one=None):
    th = fist if thumb is None else thumb
    for i in range(4): k = fist if one is None else one[i]; p.rot('f%d0' % i, 82 * k, 0, -spread * (i - 1.5) * 9); p.rot('f%d1' % i, 95 * max(k, 0) + 20 * min(k, 0))
    p.rot('th0', 30 * th, -50 * max(th, 0), 40 * th - 16 * spread); p.rot('th1', 20 * th, 0, 55 * max(th, 0)); return p


ARC = np.linspace(0, 1, N)
REST = np.array([-6, -14, -20, -20, -12, 4, 22, 40, 48, 40.])                                                                    # an S, hand looks down at you


def sway(p, t, u, w=1.):
    a = np.array([wave(u, 1, -.10 * i) for i in range(N)]); b = np.array([wave(u, 1, .25 - .10 * i) for i in range(N)]); bend(p, REST + 7 * w * a * (.3 + ARC), 14 * w * b * (.2 + ARC)); v = wave(u, 2); hand(p, 0, None, .6, [REL + .20 * bump((u + .1 * i) % 1, .1, .5) for i in range(4)]); p.rot('grate', 2 * b[0], 0, 3 * a[0]); _ = v


f.clip('idle', 2.4, loop=True, fn=sway, follow=SW)
f.clip('sway', 1.8, loop=True, fn=lambda p, t, u: sway(p, t, u, 1.5), follow=SW)
f.clip('move', 1.2, loop=True, fn=lambda p, t, u: sway(p, t, u, 1.2), events=[(.05, 'step')], follow=SW)


def rise(p, t, u):                                                                                                               # hand first: feels the floor, then all of him
    y = key(t, (0, -3.3), (.12, -2.65, 'out'), (.30, -2.60), (.62, .12, 'out'), (.78, 0)); k = key(t, (.28, 0), (.62, 1, 'out')); bend(p, REST * k + (1 - k) * np.r_[np.zeros(8), 30, 60], 10 * np.sin(t * 16) * (1 - ramp(t, .5, .95)) * ARC, 0, 1 + .10 * bump(t, .3, .66)); p.move('t0', y=y); hand(p, key(t, (0, -.1), (.18, -.1), (.26, .4), (.34, .1), (.6, -.12), (.95, REL)), None, 1.4 * (1 - k)); p.move('grate', y=.10 * bump(t, .02, .16) + .12 * bump(t, .32, .60)); p.rot('grate', 16 * bump(t, .02, .2) - 20 * bump(t, .3, .62))


for c in ('rise', 'spawn'): f.clip(c, .95, fn=rise, events=[(.05, 'open'), (.34, 'whoosh')], follow=SW, floor=None)


def hurt(p, t, u): k = hit(u); bend(p, REST - 26 * k * ARC, 18 * k * ARC); hand(p, REL - .3 * k, None, 1.6 * k); p.rot('t9', -20 * k)      # noqa: E302,E704


f.clip('hurt', .25, fn=hurt)


def stun(p, t, u):                                                                                                               # hangs over like a wet towel, wrist limp
    w = np.array([wave(u, 1, -.08 * i) for i in range(N)]); v = np.array([wave(u, 1, .25 - .08 * i) for i in range(N)]); bend(p, np.array([0, 6, 18, 38, 66, 98, 124, 140, 150, 154.]) + 6 * w, 12 * v * ARC); hand(p, -.05 + .05 * wave(u, 2), .1, .2)


f.clip('stun', 1.4, loop=True, fn=stun, follow=SW)


def taunt(p, t, u):                                                                                                               # snaps the glove, then: come here
    a = key(t, (0, 0), (.28, 1, 'ease'), (1.02, 1), (1.35, 0, 'ease')); w = bump(t, .34, .56) + bump(t, .60, .82); bend(p, lerp(REST, [-4, -8, -8, 0, 12, 20, 16, 2, -14, -24], a), 8 * a * ARC); hand(p, 0, REL + .7 * a, 0, [REL + a * .75, REL + a * .75, REL + a * .75, lerp(REL, .10 + .75 * w, a)]); p.rot('t9', 0, 165 * a, 0)


f.clip('taunt', 1.4, fn=taunt, follow=SW)
# slap: leans far back, hand open and huge; then all of it flat on the floor
BACK = np.array([-8, -22, -32, -32, -24, -12, -4, -4, -14, -26.]); FLAT = np.array([26, 62, 92, 97, 95, 92, 90, 89, 89, 87.])


def tell_slap(p, t, u): k = key(t, (0, 0), (.14, -.12), (.52, 1, 'back'), (.80, 1)); s = tremble(t, .48, .58, .80); bend(p, lerp(REST, BACK, k) + 1.6 * s * ARC, 0, 0, 1 + .14 * k); hand(p, lerp(REL, OPEN, k), None, 1.5 * max(k, 0)); p.size('t9', 1 + .50 * max(k, 0)); p.rot('grate', -7 * max(k, 0))                                          # noqa: E302,E704


def do_slap(p, t, u):
    q = np.array([key(t, (0, 0), (.015 + .006 * i, 0), (.11 + .005 * i, 1, 'in'), (.42, 1), (.95 - .012 * i, 0, 'ease')) for i in range(N)]); a = np.array([key(t, (0, 1), (.015 + .006 * i, 1), (.11 + .005 * i, 0, 'in')) for i in range(N)]); r = np.exp(-max(t - .16, 0) * 9) * np.sin(max(t - .16, 0) * 40) * (t > .16)
    L = REST + (BACK - REST) * a + (FLAT - REST) * q; bend(p, L - 7 * r * ARC, 0, 0, 1 + .14 * a[0] + .10 * q[4]); k = float(q[-1]); hand(p, lerp(lerp(REL, OPEN, float(a[-1])), -.06, k), None, 1.5 * max(a[-1], k)); p.size('t9', 1 + max(.50 * float(a[-1]), .34 * k)); p.rot('grate', -7 * a[0] + 10 * q[0])


f.clip('tell_slap', .80, fn=tell_slap, follow=[(b, h, .7, g * .6) for b, h, _, g in SW]); f.clip('do_slap', 1.0, fn=do_slap, events=[(.16, 'strike')], follow=SW[1:])
# grab: the hand comes down low and opens like a crab, then shoots out
LOW = np.array([-16, -38, -56, -52, -20, 34, 78, 98, 96, 84.]); OUT = np.array([8, 30, 52, 68, 78, 84, 86, 84, 80, 78.])


def tell_grab(p, t, u): k = key(t, (0, 0), (.12, -.10), (.46, 1, 'back'), (.72, 1)); s = tremble(t, .42, .52, .72); K = max(k, 0); bend(p, lerp(REST, LOW, k) + 1.5 * s * ARC); w = K * .22 * np.sin(t * TAU * 5) * (1 - ramp(t, .60, .70)); hand(p, 0, lerp(REL, -.1, K), 1.7 * K, [lerp(REL, .10, K) + w * (1 if i % 2 else -1) for i in range(4)]); p.size('t9', 1 + .22 * K)          # noqa: E302,E704


def do_grab(p, t, u):
    a = key(t, (0, 1), (.02, 1), (.14, 0, 'in')); q = key(t, (.02, 0), (.14, 1, 'in'), (.34, .9), (.85, 0, 'ease')); L = REST + (LOW - REST) * a + (OUT - REST) * q; bend(p, L, 0, 0, 1 + .08 * q); g = key(t, (0, .10), (.09, -.05), (.17, 1, 'in'), (.55, 1), (.88, REL)); hand(p, g, key(t, (0, -.1), (.09, -.1), (.17, .9, 'in'), (.55, .9), (.88, REL)), 1.7 * a); p.size('t9', 1 + .22 * max(a, q))


f.clip('tell_grab', .72, fn=tell_grab, follow=[(b, h, .7, g * .6) for b, h, _, g in SW]); f.clip('do_grab', .90, fn=do_grab, events=[(.14, 'strike')], follow=SW[1:])


def cutoff(p, t, u):                                                                                                             # cut in the middle: the hand flies, waves goodbye, the rest goes home
    y = key(t, (.30, 0), (.95, -2.2, 'in')); e = np.exp(-t * 3); w = np.array([np.sin(t * 34 - .9 * i) for i in range(N)]); bend(p, REST * (1 - ramp(t, 0, .25)) + 16 * e * w * ARC, 14 * e * w * ARC); p.move('t0', y=y); k = ramp(t, .0, .05); j = p.sk.i('t6')
    G_, T = p.world(); h = key(t, (0, T[j][1]), (.22, T[j][1] * 0 + 1.75, 'out'), (.62, .13, 'in'), (.72, .22, 'out'), (.80, .12, 'in'), (1.2, .12)) if t > .02 else T[j][1]; z = key(t, (0, T[j][2]), (.62, -.55), (1.2, -.62)); p.size('t5', 1 - .95 * k)
    if t > .02: p.size('t6', 1 / (1 - .95 * k)); put(p, 't6', (0, h, z), (key(t, (0, 10), (.62, 86 - 360, 'lin'), (1.2, 88 - 360)), 0, 0))
    v = np.sin(t * 24) * ramp(t, .70, .80); hand(p, key(t, (0, -.1), (.6, -.1), (.8, .05)), None, 1.2); p.rot('t8', -34 * ramp(t, .62, .74)); p.rot('t9', -44 * ramp(t, .62, .74), 0, 26 * v); p.rot('grate', 10 * np.sin(t * 30) * e)


f.clip('cutoff', 1.2, fn=cutoff, events=dict(pop=.02, land=.62), floor=None)


def die(p, t, u):                                                                                                                # white flag: shakes, waves bye, slips down the drain
    y = key(t, (.55, 0), (1.10, -2.9, 'in'), (1.2, -3.0)); s = bump(t, 0, .35); a = ramp(t, .15, .50); w = np.array([np.sin(t * 26 - .6 * i) for i in range(N)]); bend(p, REST * (1 - a) - 30 * s * ARC, (16 * s * w + 0 * a) * ARC); p.move('t0', y=y); hand(p, lerp(REL, -.1, a), None, .8 * a); p.rot('t9', 0, 0, 24 * a * np.sin(t * 22)); p.move('grate', y=.05 * bump(t, 1.0, 1.2))


f.clip('die', 1.25, fn=die, events=dict(sink=.55, land=1.1), floor=None)

for b, r, l in (('t0', .24, .62), ('t2', .20, .60), ('t4', .17, .58), ('t6', .145, .54)): f.hit(b, 'capsule', (r, l), (0, .26, 0))
f.hit('t8', 'capsule', (.13, .40), (0, .10, 0)); f.hit('t9', 'sphere', .20, (0, .19, 0)); f.hit('t9', 'box', (.38, .30, .22), (0, .52, .02)); f.hit('root', 'box', (.90, .16, .90), (0, .04, 0), 'soft')
f.point('t9', 't9', (0, 2.52, .10), model=True); f.point('mouth', 't9', (0, 2.60, .10), model=True)

if __name__ == '__main__': f.main()

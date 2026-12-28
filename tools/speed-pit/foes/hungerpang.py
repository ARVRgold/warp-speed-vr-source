"""HUNGER PANG: a dinner gong on two legs that has not eaten since the whale before last. Bronze face, folded arms' worth of temper, a checkered napkin round the neck it does not have, and a
gnawed drumstick for a mallet. It hits ITSELF in the belly: PANG, and the hunger goes round the room as a ring on the floor. Whoever hits the gong first, while the drumstick is up, has the ring rattle inside it."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))                                                    # noqa: E401,E702
from _f5 import *                                                                                                                 # noqa: F401,F403

f = Foe('hungerpang', 'HUNGER PANG', 'It rings for dinner. You are dinner.', floor=FLOOR, size=1.7, radius=.52, height=1.72, tex=1024, pen=.0085, accent='#ffb52e', stats=dict(hp=460, speed=1.5), stride=.72, aim='', outline=1.1)
C = V3(0, 1.02, 0); R = .56                                                                                                       # middle and radius of the gong
f.bone('root', None, (0, 0, 0)); f.bone('body', 'root', (0, .52, 0)); f.bone('gong', 'body', (0, 1.02, 0)); f.bone('jaw', 'gong', (0, .84, .06)); f.bone('boss', 'gong', (0, 1.02, .12)); f.bone('bib', 'gong', (0, .66, .13)); f.bone('bib1', 'bib', (0, .50, .17))
for s, q in ((-1, 'L'), (1, 'R')):
    f.bone('arm' + q, 'gong', (s * .54, 1.04, 0)); f.bone('fore' + q, 'arm' + q, (s * .72, .84, .05)); f.bone('hand' + q, 'fore' + q, (s * .74, .62, .16)); f.bone('foot' + q, 'root', (s * .20, .09, .03)); f.bone('brow' + q, 'gong', (s * .21, 1.31, .10)); f.bone('cord' + q, 'gong', (s * .30, 1.48, 0))
f.bone('mallet', 'handR', (.74, .58, .19)); f.bone('mallet1', 'mallet', (.74, .60, .62))

# the gong: a shallow bowl with a turned rim, a boss as a nose, a wide unhappy mouth
S = Sculpt(res=.0145, zone='bronze', bone='gong')
S.add(cyl(tuple(C), R - .02, .15, .05, deg=(90, 0, 0))).add(ell((0, 1.02, .05), (R * .86, R * .86, .115)), .05).add(torus(tuple(C), R - .012, .062, deg=(90, 0, 0)), .03, 'rim')
S.add(ell((0, 1.035, .185), (.125, .125, .085)), .02, 'boss', 'boss')
S.add(ell((0, .765, .135), (.25, .060, .065)), .04, 'bronze', 'jaw')
S.cut(ell((0, .845, .19), (.265, .060, .13)), .014, 'mouth')
S.pair(ell((-.205, 1.335, .135), (.150, .036, .050), (0, -10, -20)), .02, 'bronze', 'browL')
f.sculpt('gong', S, tris=2100, weights=Soft(.05), wobble=.25)
f.add('teethU', teeth([(-.215, .888, .160), (-.11, .900, .200), (0, .902, .212), (.11, .900, .200), (.215, .888, .160)], 7, [.055, .07, .05, .075, .05, .07, .055], (0, -1, .06), .032, sharp=False), 'bone', 'gong', line=.8)
f.add('teethD', teeth([(-.18, .792, .195), (0, .784, .226), (.18, .792, .195)], 5, [.075, .05, .06, .05, .08], (0, 1, .04), .030), 'bone', 'jaw', line=.8)
f.eye('eyeL', (-.205, 1.205, .118), .118, 'gong', deg=(-2, -8, 0), iris='#ff5a2a', pupil=.34, irisr=.60, white='#fff4d8', lid='#b86a1c', lidtilt=-20, lidopen=22, glow=.35)

# cords and a loop it once hung from, legs in rubber boots, arms, one drumstick
f.add('cordL', pipe([(-.27, 1.46, 0), (-.30, 1.58, -.01), (-.20, 1.68, -.02), (0, 1.71, -.02)], .026, 6, 8), 'cord', Chain(['cordL'], (0, 1.70, 0))); f.mirror('cordL'); f.add('knot', globe((0, 1.705, -.02), (.055, .045, .045), 9, 6), 'cord', 'gong')
f.add('legL', pipe([(-.17, .60, 0), (-.20, .42, .015), (-.20, .24, .01)], [.070, .060, .064], 8, 6), 'limb', lambda V: dict(body=ss(.24, .52, V[:, 1]), footL=1 - ss(.24, .52, V[:, 1]))); f.mirror('legL')
B = Sculpt(res=.0125, zone='boot', bone='footL'); B.add(cone((-.20, .13, -.01), (-.20, .30, -.005), .098, .098)).add(ell((-.205, .085, .12), (.112, .085, .175)), .05).add(torus((-.20, .305, -.005), .092, .024), .01, 'bootrim').keep(plane((0, -1, 0), 0.))
f.sculpt('bootL', B, tris=360, weights=lambda V: dict(footL=np.ones(len(V)))); f.mirror('bootL')
f.add('armL', pipe([(-.52, 1.05, 0), (-.66, .98, .01), (-.72, .84, .05), (-.74, .64, .15)], [.066, .056, .052, .058], 8, 10), 'limb', Chain(['armL', 'foreL', 'handL'], (-.74, .52, .20))); f.mirror('armL')
H = Sculpt(res=.0115, zone='glove', bone='handL'); H.add(ell((-.74, .575, .185), (.088, .100, .088))).add(cone((-.70, .56, .25), (-.665, .50, .265), .036, .032), .02).add(cone((-.74, .54, .265), (-.735, .475, .262), .036, .032), .02).add(cone((-.785, .55, .25), (-.80, .485, .245), .034, .030), .02).add(cone((-.665, .61, .20), (-.625, .60, .25), .034, .030), .02).add(torus((-.742, .660, .148), .062, .022, deg=(-28, 0, 0)), .012, 'cuff')
f.sculpt('gloveL', H, tris=420, weights=lambda V: dict(handL=np.ones(len(V)))); f.mirror('gloveL')
D = Sculpt(res=.0145, zone='meat', bone='mallet1'); D.add(cone((.74, .58, .58), (.74, .60, .84), .085, .165)).add(ball((.74, .605, .86), .155), .05)
D.cut(ball((.90, .66, .93), .095), .02, 'bite').cut(ball((.86, .78, .84), .075), .02, 'bite')
f.sculpt('meat', D, tris=600, weights=lambda V: dict(mallet1=np.ones(len(V))), wobble=.2)
f.add('shin', pipe([(.74, .565, -.02), (.74, .570, .25), (.74, .580, .60)], [.034, .027, .034], 7, 5), 'bone', lambda V: dict(mallet=1 - ss(.40, .60, V[:, 2]), mallet1=ss(.40, .60, V[:, 2])))
f.add('knob', same([globe((.74 + d * .034, .565, -.045), (.046, .042, .050), 8, 6) for d in (-1, 1)]), 'bone', 'mallet')

# the napkin: two ears of a knot at the sides, the cloth over the lower rim
f.add('bib', sheet(lambda u, v: np.stack([(u - .5) * (.62 - .30 * v ** 2.2), .675 - .30 * v + .030 * np.cos((u - .5) * 9), .175 - .30 * (u - .5) ** 2 + .015 * v + .012 * np.sin(u * 14) * v], -1), 11, 6, .012), 'napkin', lambda V: dict(gong=ss(.60, .68, V[:, 1]), bib=(1 - ss(.60, .68, V[:, 1])) * ss(.42, .54, V[:, 1]), bib1=(1 - ss(.60, .68, V[:, 1])) * (1 - ss(.42, .54, V[:, 1]))), line=.8, wobble=lambda V: .5 * (1 - ss(.40, .62, V[:, 1])))

f.coat('bronze', '#e8a02c', shade='#7a2a24', hi='#fff0a0', rim='#ff7ac0', shine=.34, dots=.8); f.coat('rim', '#c4701c', shade='#5a1a24', hi='#ffd870', rim='#ff7ac0', shine=.4); f.coat('boss', '#ff3f8f', shade='#8a1050', hi='#ffc0e0', shine=.45, glow=.25)
f.coat('mouth', '#4a0a2c', light=0, ao=.4, crease=0); f.coat('bone', '#fff3d6', shade='#c9a05a', shine=.4); f.coat('cord', '#b8204a', shade='#5a0a34', hi='#ff8aa8'); f.coat('limb', '#5a3aa0', shade='#26124e', hi='#b090ff', rim='#ff7ac0')
f.coat('boot', '#2fb8a8', shade='#0e4a5a', hi='#c8fff0', shine=.4); f.coat('bootrim', '#fff3d6', shade='#c9a05a'); f.coat('glove', '#fff3d6', shade='#b8804a', hi='#ffffff'); f.coat('cuff', '#ff3f8f', shade='#8a1050'); f.coat('meat', '#c8622a', shade='#5e1c18', hi='#ffc070', shine=.4); f.coat('bite', '#ffc8a0', shade='#c86a4a', light=0); f.coat('napkin', '#fff6ea', shade='#c08aa8', hi='#ffffff', shine=.03)


@f.under
def pattern(t):
    P = t.P; b = t.at('bronze'); r = np.hypot(P[:, 0], P[:, 1] - 1.02); front = P[:, 2] > .02
    for q, w in ((.235, .010), (.300, .006), (.455, .012)): t.fill(b * front * t.line(r - q - .004 * np.sin(np.arctan2(P[:, 0], P[:, 1] - 1.02) * 9), w), '#b8641c')     # turned rings
    t.fill(b * front * (r < .455) * (r > .30) * (t.noise(9, 2, 5) > .60), '#ffc24a'); t.fill((b + t.at('rim')) * (t.noise(7, 3, 11) > .665), '#4fb89a')                    # verdigris
    t.fill(b * ~front * t.bands(r, .09, .3), '#b8641c')
    n = t.at('napkin'); t.fill(n * t.bands(P[:, 0] + .04, .10, .5) * .55, '#ff3f6f'); t.fill(n * t.bands(P[:, 1] + .02, .10, .5) * .55, '#ff3f6f')
    m = t.at('meat'); t.fill(m * (t.noise(16, 2, 3) > .62), '#e88a3a'); t.fill(t.at('limb') * t.bands(P[:, 1], .10, .34), '#7a54d0')


@f.over
def drawings(t):
    rng = np.random.default_rng(8)
    for i in range(26):                                                                                                          # hammer marks and dents
        a, q = rng.random() * TAU, .33 + .12 * rng.random(); t.stroke([(np.sin(a + d) * q, 1.02 + np.cos(a + d) * q, .2) for d in (-.05, 0, .05)], .005, '#8a3a1c', on='bronze', depth=.25)
    for s in (-1, 1): t.stroke([(s * .290, .905, .16), (s * .318, .860, .15), (s * .305, .800, .15)], .009, '#6a1c20', on='bronze', depth=.12)
    t.stitch([(-.42, 1.18, .10), (-.36, 1.10, .13), (-.38, 1.01, .13)], w=.007, color='#6a1c20', cross=True, on='bronze')


SW = [(['bib', 'bib1'], 2.2, .22, .9), (['cordL'], 3., .3, .6), (['cordR'], 3., .3, .6), (['mallet1'], 6., .4, .15)]
REST = 'armL rz24 rx-8; foreL rx-20 rz-14; jaw rx4'
# the drumstick arm: the hand goes to a place, the drumstick keeps its attitude (rx -70 = up, ry -90 = across the belly)
HOLD, LEAN = (.80, .70, .20), (-74, 34, 0)
HIGH, BACK = (.66, 1.53, .06), (-98, 18, 0)
HERE, FLAT = (.58, .97, .47), (-4, -92, 0)
LOW, DOWN = (.76, .60, .16), (31, 10, 0)


def K(t, *k): return key(t, *[(q[0], np.asarray(q[1], float), *q[2:]) for q in k])


def arm(p, hand=HOLD, att=LEAN, own=0.):
    """own 0..1: how much the hand goes along with the body."""
    if own: hand = np.asarray(hand, float) * (1 - own) + p.where('gong', hand) * own
    p.ik('armR', 'foreR', 'handR', hand, (.9, -.5, -.3), flat=False); p.face('handR', x=att[0] * .55 + 20, y=att[1] * .7); p.face('mallet', x=att[0], y=att[1], z=att[2]); return p


def breathe(p, t, u): p.move('body', y=.012 * wave(u, 1)); p.rot('gong', 1.5 * wave(u, 1, .2), 3 * wave(u, 1, .1), 2.5 * wave(u, 1, .35)); p.rot('jaw', 3 * wave(u, 2)); p.rot('armL', 3 * wave(u, 1, .4)); p.rot('footL', -16 * max(0, wave(u, 3)) * (u > .33)); arm(p, att=(LEAN[0] + 4 * wave(u, 1, .3), LEAN[1], 0), own=.8)


f.clip('idle', 1.8, loop=True, keys={0: REST, 1.8: REST}, fn=breathe, follow=SW)


def walk(p, t, u):
    for b, ph in (('footL', 0.), ('footR', .5)): z, y, on = stride(u, .72, .15, .56, ph); p.move(b, z=z, y=y); p.rot(b, -20 * bump(u, .6 + ph - (ph > .3), .98 + ph - (ph > .3)))
    p.move('body', y=.035 * abs(np.sin(TAU * (u - .28)))); p.rot('gong', 5, -9 * wave(u), 9 * np.cos(TAU * (u - .28))); p.rot('armL', 26 * wave(u)); p.rot('jaw', 4 * wave(u, 2)); arm(p, att=(LEAN[0] + 10 * wave(u, 2, .2), LEAN[1] + 8 * wave(u), 0), own=.8)


still = lambda p, t, u: arm(p, own=.8)                                                                                              # noqa: E731
f.clip('move', .62, loop=True, keys={0: REST, .62: REST}, fn=walk, events=[(.01, 'step'), (.32, 'step')], follow=SW)
f.clip('spawn', 1.05, keys={0: 'root y-1.75 q1.1; ' + REST, .32: ('root y.32 q1.15; armL rz-60; jaw rx20', 'out'), .5: ('root y0 q.78; ' + REST, 'in'), .72: ('root q1.05; ' + REST, 'back'), 1.05: REST}, fn=lambda p, t, u: arm(p, own=1.), events=dict(land=.5), follow=SW, floor=None)
f.clip('hurt', .26, keys={0: REST, .07: (REST + '; gong rx-13 q.95; boss z-.05; lid* rx40; jaw rx18', 'out'), .26: REST}, fn=still, follow=SW)


def rattle(p, t, u): p.rot('gong', 6 * wave(u, 4), 0, 12 * wave(u, 2)); p.move('gong', x=.018 * wave(u, 14)); p.rot('eyeL', 30 * wave(u, 4), 30 * wave(u, 4, .25)); p.rot('eyeR', 30 * wave(u, 4, .5), 30 * wave(u, 4, .75)); p.rot('jaw', 10 * wave(u, 7)); p.move('body', y=-.05 + .02 * wave(u, 4)); p.rot('armL', 14 * wave(u, 2, .2)); p.rot('footL', 0, -12, 0); p.rot('footR', 0, 12, 0); arm(p, V3(*LOW) + (.03 * wave(u, 2), 0, .03 * wave(u, 2, .25)), (DOWN[0], DOWN[1] + 9 * wave(u, 2), 0))


LIMP = 'armL rz18 rx4; foreL rx-6; jaw rx24; lidL rx30; lidR rx-10'
f.clip('stun', 1.6, loop=True, keys={0: LIMP, 1.6: LIMP}, fn=rattle, follow=SW)
f.clip('taunt', 1.2, keys={0: REST, .22: ('gong rx-12; armL rx-40 rz40; foreL rx-70 rz-60; jaw rx26; lid* rx36', 'back'), .95: 'gong rx-12; armL rx-40 rz40; foreL rx-70 rz-60; jaw rx26; lid* rx36', 1.2: REST}, fn=lambda p, t, u: arm(p.rot('foreL', 16 * np.sin(t * 22) * bump(u, .15, .85)).rot('gong', 0, 0, 5 * np.sin(t * 11) * bump(u, .15, .85)), own=.8), follow=SW)


def fall(p, t, u):
    p.rot('gong', 0, 0, 0 if u < .45 else 9 * np.sin(t * 34) * (1 - u) * 2); k = key(t, (0, 0), (.18, 1, 'out'), (.55, 2, 'in'), (1.35, 2)); a = [V3(*LOW), V3(.92, 1.30, .1), V3(1.04, .12, -.40)]; d = [V3(*DOWN), V3(-60, 40, 0), V3(2, 62, 0)]; i = min(int(k), 1); w = k - i; arm(p, a[i] * (1 - w) + a[i + 1] * w, d[i] * (1 - w) + d[i + 1] * w)


f.clip('die', 1.35, keys={0: LIMP, .18: ('root y.12; gong rx-14 q1.06; armL rz-60; jaw rx34; lid* rx-10', 'out'), .5: ('body y-.30 rx-40; gong rx-28; foot* rx-34; armL rz-40; jaw rx30; lid* rx40', 'in'), .72: ('body y-.36 z-.15 rx-60; gong rx-26 z.02; foot* rx-74 y.03; armL rz-30; jaw rx20; lid* rx70', 'out'), 1.35: 'body y-.38 z-.18 rx-62; gong rx-27; foot* rx-70 y.03; armL rz-30; jaw rx10; lid* rx84'}, fn=fall, events=dict(land=.55), follow=SW)

# the only thing it can do: the drumstick straight up over its head, belly out, eyes wide; then right into its own belly
UP = 'body rx-4 y.03; gong rx-9 ry-6 rz-7; armL rz-62 rx-30; foreL rx-24 rz-20; jaw rx30; lid* rx-22; brow* y.045'
IN = 'body rx2; gong rx-7 q.97; armL rz-70 rx-16; foreL rz-30; jaw rx42; lid* rx70; boss z-.05'


def windup(p, t, u): k = float(key(t, (0, 0), (.16, -.12, 'ease'), (.50, 1, 'back'), (.95, 1))); arm(p.rot('gong', 0, 0, 2.5 * np.sin(t * 62) * ramp(u, .55, .7) * ramp(u, 1, .92)), V3(*HOLD) * (1 - k) + V3(*HIGH) * k, V3(*LEAN) * (1 - k) + V3(*BACK) * k + V3(5 * np.sin(t * 48) * ramp(u, .55, .7) * ramp(u, 1, .92), 0, 0))


def pang(p, t, u):
    s = max(0, 1 - (t - .12) / .60) if t > .12 else 0.; p.move('gong', x=.024 * np.sin(t * 95) * s).rot('gong', 0, 5 * np.sin(t * 60) * s).rot('eyeL', 16 * np.sin(t * 50) * s).rot('eyeR', -16 * np.sin(t * 50) * s)
    hand = K(t, (0, HIGH), (.12, HERE, 'in'), (.22, (.66, .98, .56), 'out'), (.45, (.74, .95, .48)), (.85, HOLD), (1.15, HOLD)); att = K(t, (0, BACK), (.12, FLAT, 'in'), (.22, (-12, -74, 0), 'out'), (.45, (-30, -50, 0)), (.85, LEAN), (1.15, LEAN)); arm(p, hand, att)


f.clip('tell_gong', .95, keys={0: REST, .16: (REST + '; body y-.05; gong rx6', 'ease'), .50: (UP, 'back'), .95: UP}, fn=windup, follow=SW)
f.clip('do_gong', 1.15, keys={0: UP, .12: (IN, 'snap'), .45: (IN, 'ease'), .80: ('gong rx-4; armL rz-20; jaw rx16; lid* rx30', 'ease'), 1.15: REST}, fn=pang, events=dict(strike=.12), follow=SW)

f.hit('gong', 'box', (1.02, 1.02, .30), (0, 0, .02)); f.hit('boss', 'sphere', .19, (0, .01, .07), 'weak'); f.hit('root', 'box', (.66, .60, .44), (0, .30, .06)); f.hit('mallet1', 'sphere', .20, (0, .0, .18)); f.hit('mallet', 'capsule', (.09, .60), (0, 0, .15)); f.hit('handL', 'sphere', .15, (0, -.03, .03)); f.hit('foreL', 'sphere', .15, (0, 0, 0)); f.hit('foreR', 'sphere', .15, (0, 0, 0))
f.point('mouth', 'jaw', (0, .85, .22), model=True); f.point('boss', 'boss', (0, 1.035, .28), model=True); f.point('mallet', 'mallet1', (.74, .61, .92), model=True)

if __name__ == '__main__': f.main()

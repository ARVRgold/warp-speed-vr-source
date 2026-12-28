"""HAMMERHEAD: a shark with a real claw hammer for a head: steel poll left, claw right, an eye at either end, and long headbanger hair where the handle begins. The tail is the end of an ash handle with a rubber grip.
Charges in a straight line, hits what stands there, and then the hammer sticks. Proud of never having missed a wall. Origin in the middle of the body."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))                                                    # noqa: E401,E702
from _f5 import *                                                                                                                 # noqa: F401,F403

f = Foe('hammerhead', 'HAMMERHEAD', 'Everything looks like a nail.', floor=FLOOR, size=3.4, radius=.62, height=1.5, tex=2048, pen=.0085, accent='#ff4a2a', stats=dict(hp=260, speed=4.), stride=3., aim='head', aimLimit=(30, 25), outline=1.1, pitch=8, ground=False)
f.bone('root', None, (0, 0, 0)); f.bone('body', 'root', (0, 0, .25)); f.bone('neck', 'body', (0, .02, .72)); f.bone('head', 'neck', (0, .06, 1.10)); f.bone('jaw', 'neck', (0, -.16, .92))
f.bone('b1', 'body', (0, 0, -.25)); f.bone('b2', 'b1', (0, .02, -.72)); f.bone('b3', 'b2', (0, .03, -1.12)); f.bone('fluke', 'b3', (0, .03, -1.42)); f.bone('dorsal', 'body', (0, .34, .10)); f.bone('claw', 'head', (.34, .10, 1.22))
for s, q in ((-1, 'L'), (1, 'R')): f.bone('fin' + q, 'body', (s * .30, -.14, .38)); f.bone('fin2' + q, 'fin' + q, (s * .68, -.28, .16)); f.bone('vent' + q, 'b1', (s * .14, -.20, -.52))
HAIR = [(-.23, .22, .80, 1.05), (-.15, .31, .78, 1.25), (-.05, .36, .76, 1.4), (.05, .36, .76, 1.4), (.15, .31, .78, 1.25), (.23, .22, .80, 1.05)]
for i, (x, y, z, L) in enumerate(HAIR): f.bone('h%da' % i, 'neck', (x, y, z)); f.bone('h%db' % i, 'h%da' % i, (x * 1.35, y + .03, z - .34 * L)); f.bone('h%dc' % i, 'h%db' % i, (x * 1.5, y - .06, z - .68 * L))

# ---- the shark
S = Sculpt(res=.020, zone='hide', bone='body')
S.add(ell((0, .01, .22), (.330, .335, .62))).add(cone((0, .02, .60), (0, .03, 1.02), .285, .185), .12, 'hide', 'neck').add(cone((0, .01, -.10), (0, .025, -1.02), .285, .105), .14, 'hide', 'b1').add(cone((0, .025, -.95), (0, .03, -1.40), .110, .062), .08, 'hide', 'b2')
S.add(ell((0, -.10, .84), (.215, .16, .26)), .10, 'hide', 'neck').cut(ell((0, -.150, 1.10), (.185, .072, .26), (-10, 0, 0)), .016, 'maw', 'neck')
f.sculpt('body', S, tris=2300, weights=Soft(.16), dens=1.0, maxedge=.17)
S = Sculpt(res=.015, zone='hide', bone='jaw'); S.add(ell((0, -.205, .985), (.172, .062, .220), (-8, 0, 0))).cut(ell((0, -.165, 1.00), (.130, .052, .175), (-8, 0, 0)), .010, 'maw')
f.sculpt('jaw', S, tris=420, weights='jaw', contact=.6)
f.add('teethU', same([horn((np.sin(a) * .160, -.098 - .012 * np.cos(a), .985 + .130 * np.cos(a)), (np.sin(a) * .150, -.180, 1.000 + .125 * np.cos(a)), .030, (0, 0, 0), 5, 2, .7) for a in np.linspace(-1.25, 1.25, 8)]), 'tooth', 'neck', line=.4, contact=.2)
f.add('teethL', same([horn((np.sin(a) * .145, -.172 - .010 * np.cos(a), .985 + .185 * np.cos(a)), (np.sin(a) * .150, -.105, .990 + .195 * np.cos(a)), .026, (0, 0, 0), 5, 2, .7) for a in np.linspace(-1.1, 1.1, 7)]), 'tooth', 'jaw', line=.4, contact=.2)

# ---- the hammer: a steel bar across, poll on its left, split claw on its right
HZ, HY = 1.20, .10
f.add('cheek', rounded((.40, .250, .230), .045, at=(0, HY, HZ)), 'steel', 'head', line=1., contact=.5, dens=1.3)
f.add('poll', turned([(0, 0), (.085, 0), (.080, .10), (.088, .16), (.135, .20), (.150, .23), (.150, .345), (.135, .365), (0, .375)], 16, zones=['steel'] * 5 + ['face'] * 3), 'steel', 'head', line=1., contact=.4, dens=1.2); f.get('poll').mesh = f.get('poll').mesh.at((-.185, HY, HZ), R=look(V3(-1, 0, 0)))


def prong(s): return pipe([(.15, HY + s * .030, HZ + .01), (.34, HY + s * .060 + .02, HZ + .035), (.52, HY + s * .092 + .03, HZ - .005), (.68, HY + s * .100 + .02, HZ - .110), (.80, HY + s * .098, HZ - .255)], [.080, .086, .076, .058, .020], 7, 11, flat=1.25, up=(0, 1, 0), cap='round')


f.add('claw', merge(prong(1), prong(-1)), 'steel', lambda V: dict(head=1 - ss(.22, .42, V[:, 0]), claw=ss(.22, .42, V[:, 0])), line=1., contact=.3, dens=1.2)
f.add('socket', turned([(0, 0), (.175, 0), (.190, .025), (.190, .09), (.165, .12), (0, .12)], 14, at=(0, .06, 1.00), axis=(0, 0, 1)), 'brass', 'head', line=.9, contact=.5); f.add('wedge', rounded((.10, .05, .05), .012, at=(0, HY, HZ + .115)), 'brass', 'head', line=.6, contact=.5)
f.eye('eyeL', (-.300, HY + .150, HZ + .035), .108, 'head', deg=(-10, -22, 0), iris='#ffb01a', pupil=.42, irisr=.68, white='#fffbe8', lid='#ff4ab0', lidopen=20, lidtilt=-16, glow=.5, veins=5, n=14, dens=1.3, both=False)
f.eye('eyeR', (.290, HY + .165, HZ + .035), .092, 'head', deg=(-10, 24, 0), iris='#ffb01a', pupil=.42, irisr=.68, white='#fffbe8', lid='#ff4ab0', lidopen=20, lidtilt=16, glow=.5, veins=5, n=14, dens=1.3, both=False)
f.bone('redL', 'head', (-.300, HY + .150, HZ + .035)); f.bone('redR', 'head', (.290, HY + .165, HZ + .035))                         # the red eyes of the warning lie inside the others until they are needed
f.add('redL', globe((-.300, HY + .150, HZ + .035), (.112, .112, .092), 11, 6, (-10, -22, 0)), 'red', 'redL', line=.8, contact=0); f.add('redR', globe((.290, HY + .165, HZ + .035), (.096, .096, .080), 11, 6, (-10, 24, 0)), 'red', 'redR', line=.8, contact=0); ghost(f, 'redL', 'redR')
for n in ('eyeL', 'lidL', 'eyeR', 'lidR'): f.get(n).contact = 0

# ---- fins, tail with the grip, hair
FIN = [(0, .17), (-.22, .15), (-.52, -.10), (-.66, -.36), (-.42, -.27), (-.18, -.20), (0, -.18)]
f.add('finL', plate(ragged(FIN, .035, 2, 3), .050, .016, at=(-.27, -.13, .34), deg=(90, 0, 0), dome=.0).at((0, 0, 0)).warp(lambda V: V + np.stack([0 * V[:, 0], -.32 * np.maximum(-V[:, 0] - .27, 0), 0 * V[:, 0]], 1)), 'hide', lambda V: dict(body=ss(-.36, -.26, V[:, 0]), finL=(1 - ss(-.36, -.26, V[:, 0])) * ss(-.74, -.58, V[:, 0]), fin2L=1 - ss(-.74, -.58, V[:, 0])), line=1., contact=.5); f.mirror('finL')
f.add('dorsal', plate(ragged([(-.30, 0), (-.13, .20), (.10, .46), (.24, .50), (.20, .28), (.24, .0)], .04, 2, 6), .050, .016, at=(0, .30, .10), deg=(0, 90, 0)), 'hide', 'dorsal', line=1., contact=.5, wobble=lambda V: .2 * ss(.5, .8, V[:, 1]))
f.add('ventL', plate([(0, .08), (-.20, -.05), (-.26, -.18), (-.10, -.12), (0, -.10)], .034, .010, at=(-.10, -.17, -.52), deg=(62, 0, 20)), 'hide', 'ventL', line=.9, contact=.4); f.mirror('ventL')
f.add('fluke', plate(ragged([(.06, .06), (-.14, .22), (-.34, .56), (-.46, .60), (-.36, .24), (-.30, .02), (-.36, -.20), (-.38, -.36), (-.24, -.30), (-.08, -.12), (.06, -.05)], .025, 2, 9), .050, .016, at=(0, .03, -1.40), deg=(0, -90, 0)), 'hide', lambda V: dict(b3=ss(-1.5, -1.38, V[:, 2]), fluke=1 - ss(-1.5, -1.38, V[:, 2])), line=1., contact=.5)
f.add('grip', pipe([(0, .024, -.74), (0, .027, -.95), (0, .030, -1.18), (0, .030, -1.30)], [.168, .150, .128, .124], 11, 9, cap='flat'), 'grip', Chain(['b1', 'b2', 'b3'], (0, .03, -1.42), .7), line=1., contact=.6)
f.add('gripr', [ring((0, .027, z), r, .020, 14, 5, (90, 0, 0)) for z, r in ((-.76, .164), (-1.29, .120))], 'gripr', Chain(['b1', 'b2', 'b3'], (0, .03, -1.42), .7), line=.7, contact=.4)
for i, (x, y, z, L) in enumerate(HAIR):
    if i > 2: continue
    q = [(x * .7, y - .08, z + .16), (x, y + .03, z + .02), (x * 1.25, y + .06, z - .28 * L), (x * 1.5, y - .02, z - .60 * L), (x * 1.55, y - .12, z - .92 * L), (x * 1.75, y - .15, z - 1.05 * L)]
    f.add('lock%dL' % i, pipe(q, [.085, .098, .088, .070, .040, .012], 6, 9, flat=.52, up=(0, 1, 0)), 'hair', 'root', line=.9, contact=.4, wobble=lambda V: .5 * ss(.5, -.4, V[:, 2])); w = Chain(['h%da' % i, 'h%db' % i, 'h%dc' % i], q[-1], .7); f.get('lock%dL' % i).weights = w
    w2 = Chain(['h%da' % (5 - i), 'h%db' % (5 - i), 'h%dc' % (5 - i)], (-q[-1][0], *q[-1][1:]), .7); r = f._copy(f.get('lock%dL' % i), 'lock%dR' % i, lambda m: m.flip(), True)

    class Mir(Chain):                                                                                                            # the mirrored lock hangs on the mirrored bones, whose names are counted from the other side
        def __init__(self, w): self.w = w

        def __call__(self, sk, V, part): return self.w(sk, V * (-1, 1, 1), part)
    r.weights = Mir(w2)
BANDANA = [(np.sin(a) * .300, .050 + np.cos(a) * .285, .735 - .02 * np.cos(a)) for a in np.linspace(-1.95, 1.95, 13)]
f.add('bandana', pipe(BANDANA, [.050] * 13, 5, 15, flat=.34, up=(0, 0, 1), cap='flat'), 'cloth', 'neck', line=.8, contact=.5)

f.coat('hide', '#6b4cf5', shade='#2a127c', hi='#c0b4ff', rim='#ff4ab0', grime=0, scuff=.12, shine=.14, dots=.8); f.coat('maw', '#ff3a5a', shade='#7a0a3a', glow=.3, ao=.4, crease=0, light=0, grime=0); f.coat('tooth', '#fffbe8', shade='#e0b8e0', glow=.4, ao=.4, grime=0, scuff=0, shine=.3); f.coat('steel', '#d4e2f8', shade='#4a5298', hi='#ffffff', shine=.55, scuff=.5, grime=0, glow=.08); f.coat('face', '#fff4d8', shade='#8a7ab8', shine=.4, scuff=.9, grime=0)
f.coat('brass', '#ffc23a', shade='#b0561a', shine=.6, grime=0); f.coat('grip', '#ff4a2a', shade='#8a0f3a', hi='#ffb08a', grime=0, scuff=.2, shine=.10); f.coat('gripr', '#2a1440', shade='#120620', hi='#8a5aff', shine=.3, grime=0); f.coat('hair', '#ffd02a', shade='#e0502a', hi='#fffbc0', grime=0, scuff=0, shine=.18, glow=.15); f.coat('cloth', '#ff2f4a', shade='#8a0a4a', hi='#ffa0a0', grime=0, scuff=0); f.coat('red', '#ff2a1a', shade='#ff6a2a', hi='#ffffff', glow=1., ao=0, crease=0, grime=0, scuff=0, shine=.4)


@f.under
def pattern(t):
    P = t.P; h = t.at('hide'); body = np.maximum(np.abs(P[:, 0]) * .0, 0); belly = P[:, 1] + .115 + .035 * np.sin(P[:, 2] * 7) - .10 * ss(.55, .95, P[:, 2]) - .11 * ss(-.4, -1.2, P[:, 2]); main = np.abs(P[:, 0]) < .335
    t.fill(h * main * t.edge(belly) * (P[:, 1] < .2), '#fff0e0'); t.fill(h * main * t.line(belly, .010), '#1a1464')
    for z in np.arange(-.62, .56, .165): d = np.abs(P[:, 2] - z - .10 * (P[:, 1] - .1) - .02 * np.sin(P[:, 1] * 14)); t.fill(h * main * t.edge(d - .030 * np.clip((P[:, 1] - .02) / .26, 0, 1)), '#31189c')      # tiger stripes
    tip = np.where(np.abs(P[:, 0]) > .34, np.abs(P[:, 0]) - .74 - .03 * np.sin(P[:, 2] * 40), np.where(P[:, 2] < -1.38, np.abs(P[:, 1] - .03) - .36, P[:, 1] - .66)); t.fill(h * t.edge(-tip), '#ff4ab0')
    t.fill(t.at('grip') * t.bands(P[:, 2] + .10 * np.arctan2(P[:, 0], P[:, 1] - .03) / TAU * 1., .10, .28), '#ffb02a'); t.fill(t.at('hair') * t.bands(P[:, 0] + .03 * np.sin(P[:, 2] * 9), .040, .22), '#ff8a1a')
    c = t.at('cloth'); t.fill(c * (np.hypot((np.arctan2(P[:, 0], P[:, 1] - .05) / .30 + 50) % 1 - .5, (P[:, 2] - .72) / .08) < .28), '#fffbe8'); s = t.at('steel'); chrome(t, s * .55, freq=4.)


@f.over
def ink(t):
    for s in (-1, 1): [t.stroke([(s * .300, .11, .70 - k * .085), (s * .325, .0, .685 - k * .085), (s * .290, -.13, .705 - k * .085)], .0095, '#1a1464', on='hide') for k in range(4)]
    t.stroke([(.30, .02, .02), (.33, .08, -.08), (.31, .13, -.20)], .008, '#ff8ab8', on='hide'); t.stitch([(-.29, .16, .20), (-.33, .06, .08), (-.32, -.04, -.06)], w=.007, color='#fffbe8', on='hide', cross=True)
    t.decal((0, HY + .13, HZ), (0, 1, 0), .16, lambda cv: cv.shape([(6, 44, 1), (-22, -4, 1), (-3, -2, 1), (-10, -44, 1), (22, 8, 1), (2, 6, 1)], '#ff4a2a', 5), up=(0, 0, 1), on='steel', depth=.06)


# ---- moves
SP = ['b1', 'b2', 'b3', 'fluke']; HA = [['h%d%s' % (i, k) for k in 'abc'] for i in range(6)]
FO = [(h, 2.2 + .25 * (i % 3), .30, .75) for i, h in enumerate(HA)] + [(['dorsal'], 5., .3, .4)]
def red(p, k): p.size('redL', .80 + .38 * k); p.size('redR', .80 + .38 * k); return p                                               # noqa: E302
def lids(p, a): [p.rot(n, a) for n in ('lidL', 'lidR')]; return p


def swim_(p, u, n=1, amp=1., roll=1.):
    sway(p, u, SP, [9 * amp, 14 * amp, 18 * amp, 26 * amp], n, .13); p.rot('body', 0, -5 * amp * wave(u, n, .16), 5 * roll * wave(u, n, .3)); p.rot('neck', 0, 7 * amp * wave(u, n, .05)); p.rot('head', 0, 4 * amp * wave(u, n, -.05)); p.move('root', y=.03 * wave(u, 1), x=.02 * wave(u, n, .2))
    for q, s in (('L', -1), ('R', 1)): p.rot('fin' + q, 6 * wave(u, 1, .1), 0, s * (8 * wave(u, 1, .2 * s) + 4)); p.rot('fin2' + q, 0, 0, s * 10 * wave(u, 1, .2 * s - .12)); p.rot('vent' + q, 0, 0, s * 8 * wave(u, n, .3))
    return p


f.clip('idle', 2.0, loop=True, fn=lambda p, t, u: (swim_(p, u, 1, .75), red(p, 0), p.rot('jaw', 6 + 4 * wave(u, 1)), blink(p, u, a=.6, b=.7)), follow=FO)
f.clip('swim', 1.0, loop=True, fn=lambda p, t, u: (swim_(p, u, 1, 1.15), red(p, 0), p.rot('jaw', 5)), follow=FO)


def tell(p, t, u):                                                                                                                # he draws back, the hair stands up, the eyes go red
    k = key(t, (0, 0), (.12, -.15), (.42, 1, 'back'), (.8, 1)); swim_(p, t / .8 * .5, 1, .4 * (1 - k)); red(p, ramp(t, .22, .40) * (1 + .08 * np.sin(t * 60))); p.move('root', z=-.40 * k, y=.10 * k); p.rot('body', -16 * k, 0, 0); p.rot('neck', -12 * k); p.rot('head', 34 * k + 2.5 * tremble(t, .4, .5, .8, 11)); p.rot('jaw', 34 * k); sway(p, 0, SP, 0); [p.rot(b, -13 * k) for b in ('b1', 'b2', 'b3')]
    for i in range(6): s = (i - 2.5) / 2.5; p.rot('h%da' % i, 78 * k, 0, s * -52 * k); p.rot('h%db' % i, -22 * k, 0, s * -10 * k + 5 * tremble(t, .4, .5, .8, 9 + i)); p.rot('h%dc' % i, -26 * k)
    for q, s in (('L', -1), ('R', 1)): p.rot('fin' + q, -20 * k, s * 14 * k, s * 30 * k); p.rot('fin2' + q, 0, 0, s * 18 * k)
    lids(p, -14 * k); p.rot('dorsal', -12 * k)


f.clip('tell', .8, fn=tell, events=dict(open=.40))


def charge(p, t, u):                                                                                                              # stretched like an arrow, hammer first
    swim_(p, u, 2, .55, .4); red(p, 1 + .06 * wave(u, 4)); p.size('root', .95, .95, 1.10); p.rot('head', 24 + 2 * wave(u, 4)); p.move('head', y=-.03, z=.05); p.rot('jaw', 26 + 5 * wave(u, 4)); lids(p, 4)
    for q, s in (('L', -1), ('R', 1)): p.rot('fin' + q, 10, s * 40, s * -14 + 2 * wave(u, 4)); p.rot('fin2' + q, 0, s * 18, 0)
    for i in range(6): p.rot('h%da' % i, -12 + 4 * wave(u, 2, .13 * i), 5 * wave(u, 2, .2 * i)); p.rot('h%db' % i, 5 * wave(u, 4, .17 * i), 9 * wave(u, 2, .2 * i - .15)); p.rot('h%dc' % i, 8 * wave(u, 4, .17 * i - .2), 14 * wave(u, 2, .2 * i - .3))


f.clip('charge', .6, loop=True, fn=charge)


def stuckpose(p, u, k=1., n=2):                                                                                                   # the head holds still in the wall, everything behind it pulls
    p.rot('head', 30); a = wave(u, n); p.move('body', z=-.05 * abs(a) * k); sway(p, u, ['b1', 'b2', 'b3', 'fluke'], [16 * k, 20 * k, 24 * k, 34 * k], n, .10); p.rot('body', 0, 16 * a * k, 14 * wave(u, n, .2) * k); p.rot('neck', 0, -14 * a * k, -12 * wave(u, n, .2) * k); p.rot('jaw', 24 + 12 * abs(a)); spin_eyes(p, u, 16, n); lids(p, -16)
    q = p.where('head'); p.move('root', *(V3(0, .06, 1.10) - q))
    for q, s in (('L', -1), ('R', 1)): p.rot('fin' + q, -24, s * -30, s * (22 + 24 * wave(u, n * 2, .1 * s))); p.rot('fin2' + q, 0, 0, s * 26 * wave(u, n * 2, .1 * s - .15))


f.clip('stuck', 1.2, loop=True, fn=lambda p, t, u: (red(p, 0), stuckpose(p, u)), follow=FO)


def free(p, t, u):
    k = 1 - ramp(t, .30, .5); red(p, 0); stuckpose(p, t * 1.2, k, 2) if t < .34 else (p.rot('jaw', 6 + 24 * bump(t, .34, .8)), p.rot('head', -34 * bump(t, .34, .62) + 16 * np.sin(t * 40) * bump(t, .45, .8), 24 * np.sin(t * 34) * bump(t, .40, .8)), swim_(p, u, 1, .75 * ramp(t, .5, .8)), spin_eyes(p, t * 2, 18 * (1 - ramp(t, .55, .8)))); p.move('root', z=key(t, (.20, 0), (.34, -.10), (.46, -.62, 'out'), (.8, -.50))); lids(p, 0)


f.clip('free', .8, fn=free, events=dict(open=.34), follow=FO)
f.clip('spawn', 1.0, fn=lambda p, t, u: (swim_(p, u, 2, 1.2), red(p, 0), p.move('root', z=key(t, (0, -2.6), (.5, .15, 'out'), (1, 0))), p.size('root', key(t, (0, .1), (.22, 1))), p.rot('root', 0, 0, key(t, (0, -200), (.55, 0, 'out'))), p.rot('jaw', 46 * bump(t, .3, .95))), events=dict(open=.4), follow=FO)
f.clip('hurt', .25, fn=lambda p, t, u: (red(p, 0), p.rot('body', -8 * hit(u), 16 * hit(u), 12 * hit(u)), p.rot('neck', 0, 14 * hit(u)), p.rot('head', -22 * hit(u), 12 * hit(u)), p.rot('jaw', 30 * hit(u)), p.rot('b1', 0, -16 * hit(u)), p.rot('b2', 0, -20 * hit(u)), lids(p, 40 * hit(u)), p.move('root', z=-.12 * hit(u))), follow=FO)
f.clip('stun', 1.6, loop=True, fn=lambda p, t, u: (swim_(p, u, 1, .5), red(p, 0), p.rot('root', 10 * wave(u, 1), 0, 38 + 16 * wave(u, 1, .25)), p.rot('head', 16 * wave(u, 2), 20 * wave(u, 1, .4)), p.rot('jaw', 30), spin_eyes(p, u, 26), lids(p, 14)), follow=FO)
def taunt(p, t, u):                                                                                                               # noqa: E302  headbanging, whole body
    b = bump(u, 0, 1) ** .6; w = wave(u, 4); red(p, 0); swim_(p, u, 1, .4); p.rot('body', 10 * w * b); p.rot('neck', 26 * w * b); p.rot('head', 34 * w * b); p.rot('b1', -14 * w * b); p.rot('b2', -14 * wave(u, 4, -.1) * b); p.rot('jaw', 20 * b + 14 * b * max(w, 0)); lids(p, 30 * b); [p.rot('h%da' % i, 34 * wave(u, 4, -.14) * b) for i in range(6)]


f.clip('taunt', 1.5, fn=taunt, follow=FO)
def die(p, t, u):                                                                                                                 # noqa: E302  a last bang, then belly up like every fish
    k = ramp(t, .25, 1.0); swim_(p, t, 3, .9 * (1 - k)); red(p, 1 - ramp(t, .1, .35)); p.rot('root', -20 * bump(t, 0, .4) + 12 * k, 30 * k, 176 * k); p.move('root', y=.10 * bump(t, 0, .5) - .10 * k); p.rot('head', -40 * bump(t, 0, .35) + 22 * k); p.rot('jaw', 40); [p.rot(b, 10 * k) for b in ('b1', 'b2', 'b3')]; lids(p, -10 + 62 * ramp(t, .7, 1.1)); [p.rot('fin' + q, 0, 0, s * -44 * k) for q, s in (('L', -1), ('R', 1))]


f.clip('die', 1.3, fn=die, follow=FO); also(f, move='swim')
f.hit('head', 'box', (1.15, .36, .32), (.10, .05, .10), 'armor'); f.hit('neck', 'sphere', .32, (0, 0, .06), 'weak'); f.hit('body', 'box', (.68, .66, 1.0), (0, 0, -.05)); f.hit('b1', 'box', (.52, .52, .60), (0, 0, -.20)); f.hit('b2', 'box', (.32, .32, .60), (0, 0, -.18)); f.hit('fluke', 'box', (.18, 1.1, .55), (0, .08, -.10)); f.hit('finL', 'box', (.62, .30, .55), (-.24, -.06, -.06)); f.hit('finR', 'box', (.62, .30, .55), (.24, -.06, -.06))
f.point('mouth', 'neck', (0, -.14, 1.18), model=True); f.point('head', 'head', (0, HY, HZ + .12), model=True)

if __name__ == '__main__': f.main()

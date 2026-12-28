"""COMET ME BRO: a comet that never skips chest day. Shoulders like asteroids, no legs at all (nobody told him), a tail of fire instead, a burning headband and a jaw one could land on.
Three dashes from wall to wall, then he has to lean on his own knees, and he has none."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))                                                    # noqa: E401,E702
from _f6 import *                                                                                                                 # noqa: F401,F403

f = Foe('cometbro', 'COMET ME BRO', 'Do you even orbit?', floor=FLOOR, size=1.1, radius=.50, height=1.1, tex=1024, pen=.0042, accent='#ff7a1a', stats=dict(hp=90, speed=3.0), stride=1.6, aim='head', aimLimit=(50, 30), outline=.8, pitch=6, ground=False)
f.bone('root', None, (0, 0, 0)); f.bone('chest', 'root', (0, .02, 0)); f.bone('head', 'chest', (0, .22, .06)); f.bone('jaw', 'head', (0, .265, .10)); f.bone('tongue', 'jaw', (0, .24, .14)); f.bone('fire0', 'head', (0, .42, -.02)); f.bone('fire1', 'fire0', (0, .52, -.08)); f.bone('knot', 'head', (0, .375, -.115)); f.bone('knot1', 'knot', (0, .38, -.26))
f.bone('waist', 'chest', (0, -.14, -.02)); f.bone('tail0', 'waist', (0, -.24, -.05)); f.bone('tail1', 'tail0', (0, -.36, -.12)); f.bone('tail2', 'tail1', (0, -.46, -.25)); f.bone('tail3', 'tail2', (0, -.52, -.42)); f.bone('sweat', 'head', (0, .40, .12))
AR = [V3(-.235, .125, .0), V3(-.400, -.02, .0), V3(-.345, -.10, .20)]
for s, q in ((-1, 'L'), (1, 'R')): m = V3(-s, 1, 1); f.bone('arm' + q, 'chest', AR[0] * m); f.bone('fore' + q, 'arm' + q, AR[1] * m); f.bone('hand' + q, 'fore' + q, AR[2] * m); f.bone('pec' + q, 'chest', V3(-.10, .08, .11) * m); f.bone('brow' + q, 'head', V3(-.050, .378, .128) * m)

# ---- torso: a rock that was carved at the gym
S = Sculpt(res=.0092, zone='rock', bone='chest')
S.add(ell((0, .060, -.015), (.215, .150, .115))).pair(ell((-.105, .075, .085), (.115, .085, .058), (0, 0, -10)), .018, 'rock', 'pecL').pair(ell((-.150, .165, -.03), (.115, .060, .080), (0, 0, -24)), .03).add(ell((0, -.055, .0), (.135, .11, .090)), .03).add(ell((0, -.155, -.02), (.105, .070, .080)), .04, 'rock', 'waist')
for y, w in ((-.035, .042), (-.090, .038), (-.142, .033)): S.pair(ell((-.036, y, .078 - (.035 + y) * -.12), (w, .027, .026)), .010, 'rock', 'chest' if y > -.12 else 'waist')
S.add(cone((0, .18, -.01), (0, .25, .02), .088, .075), .03); S.disp(lambda P: .010 * (noise(P, 13, 2, 3) - .5))
f.sculpt('torso', S, tris=1270, weights=Soft(.045), dens=1.05)
f.add('nips', same([globe((s * .125, .068, .140), (.014, .014, .010), 7, 4) for s in (-1, 1)]), 'dark', lambda V: dict(pecL=(V[:, 0] < 0) * 1., pecR=(V[:, 0] >= 0) * 1.), line=.4, contact=.3)

# ---- arms the size of the rest of him
S = Sculpt(res=.0092, zone='rock', bone='armL'); a, b, c = AR
S.add(ell(a + (-.035, .015, 0), (.105, .100, .098))).add(ell((a + b) / 2 + (-.012, .028, .02), (.100, .066, .070), (0, 0, 42)), .025).add(ell((a + b) / 2 + (-.018, -.020, -.035), (.085, .058, .056), (0, 0, 42)), .025).add(ball(b, .055), .025, 'rock', 'foreL').add(cone(b, c, .072, .046), .025, 'rock', 'foreL').add(ell(b * .62 + c * .38 + (-.01, 0, .0), (.075, .070, .082)), .02, 'rock', 'foreL')
S.disp(lambda P: .008 * (noise(P, 14, 2, 5) - .5)); f.sculpt('armL', S, tris=620, weights=Soft(.04))
G = Sculpt(res=.0080, zone='rock', bone='handL'); G.add(ell(c + (0, 0, .055), (.066, .062, .064)))
for i, y in enumerate((.036, .010, -.016, -.042)): G.add(tube([c + (-.030, y, .095), c + (.012, y, .128), c + (.052, y, .108), c + (.050, y, .065)], [.0195, .020, .019, .017], 8), .006)
G.add(tube([c + (.020, .055, .040), c + (.045, .052, .085), c + (.040, .030, .125)], [.022, .020, .017], 7), .008); f.sculpt('handL', G, tris=300, weights='handL', contact=.5)
f.add('wristL', turned([(0, -.028), (.056, -.028), (.064, -.018), (.064, .018), (.056, .028), (0, .028)], 11, at=c * 1. + (-.004, .008, -.020), axis=c - b), 'pink', 'foreL', contact=.4, line=.8); f.mirror('armL', 'handL', 'wristL')

# ---- the head: small, with a jaw like a drawer
S = Sculpt(res=.0076, zone='rock', bone='head'); S.add(ell((0, .345, .045), (.108, .112, .108))).add(box((0, .262, .105), (.066, .038, .048), .030), .035, 'rock', 'jaw').add(ell((0, .236, .138), (.066, .028, .030)), .020, 'rock', 'jaw').add(ell((0, .388, .100), (.092, .024, .050)), .018).add(cone((0, .345, .135), (0, .318, .162), .016, .026), .012)
S.cut(tube([(-.062, .292, .130), (-.02, .281, .160), (.03, .283, .160), (.070, .302, .128)], [.006, .013, .017, .008], 12), .005, 'maw', 'head'); S.groove(tube([(0, .240, .19), (0, .20, .165)], .001), .004, .005); S.disp(lambda P: .005 * (noise(P, 20, 2, 7) - .5)); f.sculpt('head', S, tris=900, weights=Soft(.028), dens=1.4)
f.add('teeth', teeth([(-.046, .298, .140), (0, .294, .158), (.052, .304, .138)], 5, .017, (0, -1, .1), .0115, jitter=.05, k=4, sharp=False, shrink=.1), 'tooth', 'head', line=.5, contact=.3); f.add('tongue', globe((.0, .268, .135), (.030, .010, .030), 8, 5), 'tongue', 'tongue', line=.5, contact=.2)
f.eye('eyeL', (-.052, .352, .112), .045, 'head', deg=(0, -8, 0), iris='#ffb01a', pupil=.36, irisr=.60, lid='#1a8ab8', lidopen=30, lidtilt=14, glow=.8, n=10, dens=1.7)
f.add('browL', pipe([(-.108, .400, .100), (-.060, .402, .156), (-.012, .380, .168)], [.008, .0145, .012], 5, 5), 'dark', 'browL', line=.5, contact=.3); f.mirror('browL')
f.add('band', pipe([(np.sin(a) * .116, .408 - .030 * -np.cos(a) * .5, .045 + np.cos(a) * .118) for a in np.arange(18) / 18 * TAU], .0190, 6, 18, closed=True, flat=.62), 'band', 'head', contact=.4)
HF = []
for k, a in enumerate(np.arange(9) / 9 * TAU + .1): d = V3(np.sin(a), 0, np.cos(a)); b0 = V3(0, .418 + .014 * np.cos(a), .045) + d * (.108, 0, .110); HF.append(flame(b0, b0 + d * .040 + (0, .125 + .055 * (k % 2) + .05 * (abs(a - np.pi) < 1), -.055), .036, d * .012, 5, 5, .7))
HF.append(flame((0, .42, .02), (0, .66, -.10), .070, (.01, 0, .02), 5, 5, .9)); f.add('flames', merge(*HF), 'fire', lambda V: (lambda k: dict(fire0=1 - k, fire1=k))(ss(.47, .58, V[:, 1])), wobble=.5, line=.6, contact=.2)
f.add('knot', merge(*[flame((s * .012, .395, -.075), (s * .075, .36 + .05 * s, -.36), .024, (0, .03, 0), 5, 5, .5) for s in (-1, 1)]), 'band', Chain(['knot', 'knot1'], (0, .37, -.38), .8), wobble=.5, line=.6, contact=.3)

# ---- tank top: two straps and a belly free shirt

# ---- the tail: three layers of fire
TL = ['waist', 'tail0', 'tail1', 'tail2', 'tail3']; W = Chain(TL, (0, -.54, -.62), .9)
f.add('core', pipe([(0, -.150, -.022), (0, -.23, -.045), (0, -.335, -.105), (0, -.43, -.215), (0, -.49, -.36), (0, -.525, -.56)], [.088, .094, .082, .060, .036, .006], 9, 12, cap='flat'), 'hotf', W, wobble=.3, line=.5, contact=.2)
TF = [];
for k in range(8): a = k / 8 * TAU + .2; d = V3(np.sin(a), 0, np.cos(a)); b0 = V3(0, -.165, -.024) + d * .078; TF.append(flame(b0, b0 + d * (.055 if d[2] > 0 else .035) + V3(0, -.24 - .05 * (k % 2), -.12 - .03 * (k % 3)), .050, d * .034, 5, 6, .6))
for k in range(6): a = k / 6 * TAU; d = V3(np.sin(a), np.cos(a) * .7, np.cos(a) * .4); b0 = V3(0, -.35, -.12) + d * .066; TF.append(flame(b0, b0 + d * .055 + V3(0, -.135, -.26 - .04 * (k % 2)), .040, d * .022, 5, 5, .6))
f.add('tail', merge(*TF), 'fire', W, wobble=.6, line=.7, contact=.2, dens=.9)
f.add('sweat', same([globe(p, (.015, .021, .013), 7, 4) for p in ((-.125, .44, .10), (.130, .40, .11), (.05, .47, .10))]), 'sweat', 'sweat', line=.5, contact=0, dens=.6); ghost(f, 'sweat')

f.coat('rock', '#28b4d8', shade='#123a90', hi='#c8fbff', rim='#7a5aff', shine=.12, glow=.10, grime=0, scuff=.15, dots=.8); f.coat('dark', '#0e3a80', shade='#0a2060', light=0, **N0); f.coat('maw', '#4a0a4a', shade='#2a0430', light=0, ao=.3, crease=0, **N0); f.coat('tooth', '#ffffff', shade='#b8c8f8', shine=.8, glow=.6, ao=.1, **N0); f.coat('tongue', '#ff5a8a', shade='#a01a5a', ao=.2, **N0)
f.coat('pink', '#ff2f8a', shade='#980c60', hi='#ffc0dc', shine=.2, glow=.12, **N0); f.coat('band', '#ff4a1a', shade='#c01020', hi='#ffe08a', glow=.7, ao=.1, crease=.2, **N0); f.coat('fire', '#ff8a1a', shade='#ff4a1a', hi='#fff0a0', glow=1., ao=0, crease=0, line=.7, dots=.5, light=0, **N0); f.coat('hotf', '#fff4b0', shade='#ffc83a', hi='#ffffff', glow=1., ao=0, crease=0, line=.5, dots=.4, light=0, **N0); f.coat('sweat', '#c8f8ff', shade='#6ac0ff', shine=.9, glow=.7, ao=0, **N0); quiet(f, 'eyeL', 'eyeR', 'lidL', 'lidR')


@f.under
def pattern(t):
    P = t.P; r = t.at('rock'); y = P[:, 1]; n = t.noise(9, 3, 2)
    v = np.abs(np.mod(t.noise(5.5, 2, 11) * 5, 1) - .5); t.fill(r * ss(.030, .012, v) * (n > .48) * (y < .22), '#8afcff')                                # glowing veins
    t.fill(r * t.edge(np.minimum(np.abs(np.abs(P[:, 0]) - .105 - .25 * np.maximum(y - .08, 0) * -1) - .030, 9)) * (y > .09) * (y < .235) * ((P[:, 2] < .085) | (y < .19)) * (np.abs(P[:, 0]) < .19), '#ff2f8a')
    sh = np.maximum(y - .100 + 1.6 * np.maximum(np.abs(P[:, 0]) - .125, 0), -.045 - y); t.fill(r * t.edge(sh) * (np.abs(P[:, 0]) < .215), '#ff2f8a'); t.fill(r * t.edge(np.abs(y + .040) - .0055) * (np.abs(P[:, 0]) < .22), '#ffe05a')
    craters(t, r, (0, .345, .045), .11, [((-.7, .2, -.7), .026), ((.75, .1, -.4), .020)], '#1a6ab0'); craters(t, r, (-.40, .0, 0), .10, [((-.8, .5, .2), .024)], '#1a6ab0'); craters(t, r, (.40, .0, 0), .10, [((.8, .5, .2), .024)], '#1a6ab0')
    q = t.at('fire'); d0 = np.linalg.norm(P - (0, -.15, -.02), axis=1); low = y < .2; t.fill(q * low * ss(.20, .08, d0), '#ffe04a'); t.fill(q * low * ss(.26, .40, d0), '#ff3f5a'); t.fill(q * low * ss(.38, .52, d0), '#d82ad8'); t.fill(q * (~low) * ss(.475, .43, y), '#ffe04a'); t.fill(q * (~low) * ss(.54, .62, y), '#ff3a4a'); h = t.at('hotf'); t.fill(h * ss(.30, .46, d0), '#ffb02a')


@f.over
def ink(t):
    for s in (-1, 1): t.stroke([(s * .010, .010, .150), (s * .060, -.003, .165), (s * .150, .012, .135)], .0042, '#0a2060', on='rock'); t.stroke([(s * .088, .30, .115), (s * .098, .285, .10)], .0035, '#0a2060', on='rock')
    t.stroke([(0, .13, .13), (0, .06, .14), (0, .0, .12)], .0042, '#8a0c50', on='rock'); t.decal((0, .062, .16), (0, 0, 1), .075, lambda cv: cv.put(cv.mask(path(star((0, 0), 42, 18, 5), True)), '#ffe05a'), on='rock', depth=.05)


# ================================================================================================ moves
FO = [(['tail0', 'tail1', 'tail2', 'tail3'], 2.6, .22, .75), (['fire0', 'fire1'], 4.5, .25, .8), (['knot', 'knot1'], 3.2, .22, .9)]
def lids(p, a): [p.rot('lid' + q, a) for q in 'LR']; return p                                                                     # noqa: E302
def nosweat(p, on=0): p.size('sweat', 1 if on else .004); return p                                                                # noqa: E302


def arm(p, q, target, turn=(0, 0, 0), pole=None):
    s = -1 if q == 'L' else 1; p.ik('arm' + q, 'fore' + q, 'hand' + q, V3(s * target[0], target[1], target[2]), pole or (s * 1., -.4, -.5), flat=False); p.rot('hand' + q, turn[0], -s * turn[1], -s * turn[2]); return p


def burn(p, u, n=2, k=1.):                                                                                                        # fire is never still
    for i in range(4): p.size('tail%d' % i, 1 + .05 * k * wave(u, n, i * .27), 1 + .09 * k * wave(u, n, i * .27 + .2), 1 + .05 * k * wave(u, n, i * .27)); p.rot('tail%d' % i, 5 * k * wave(u, n, -.18 * i), 0, 9 * k * wave(u, 1, -.18 * i))
    p.size('fire0', 1 + .06 * k * wave(u, n * 2), 1 + .14 * k * wave(u, n * 2, .3), 1); return p


def idle(p, t, u):
    nosweat(p); burn(p, u, 3); b = wave(u, 1); p.move('root', y=.025 * b); p.rot('chest', 2 * b, 6 * wave(u, 1, .2), 0); p.size('chest', 1 + .02 * wave(u, 1, .1)); p.rot('head', -3, 8 * wave(u, 1, .3), 3 * b); arm(p, 'L', (.35, -.16 + .02 * b, .15)); arm(p, 'R', (.35, -.16 - .02 * b, .15)); blink(p, u, .6, .68, 60); p.rot('jaw', 3 + 3 * wave(u, 2))
    for q, ph in (('L', 0), ('R', .5)): k = max(0, wave(u, 2, ph)) ** 6; p.size('pec' + q, 1 + .10 * k); p.move('pec' + q, y=.014 * k)           # the pecs dance


f.clip('idle', 2.0, loop=True, fn=idle, follow=FO)
f.clip('fly', 1.0, loop=True, fn=lambda p, t, u: (nosweat(p), burn(p, u, 2, 1.3), p.rot('chest', 34 + 3 * wave(u, 1), 0, 6 * wave(u, 1, .2)), p.rot('head', -30, 0, -4 * wave(u, 1, .2)), p.rot('tail0', 26), p.rot('tail1', 14), p.move('root', y=.02 * wave(u, 1)), arm(p, 'L', (.40, .02, -.10), pole=(-1, .2, -.6)), arm(p, 'R', (.40, .02, -.10), pole=(1, .2, -.6)), p.rot('jaw', 4)), follow=FO)
also(f, move='fly')


def flex(p, t, u):                                                                                                                # double biceps, everything grows, then he points himself at you
    a = key(t, (0, 0), (.10, -.15), (.34, 1, 'back'), (.56, 1), (.80, 0, 'in')); d = key(t, (.54, 0), (.80, 1, 'out')); nosweat(p); burn(p, t * 1.25, 4, 1 + .6 * a); g = 1 + .16 * max(a, 0); p.size('chest', g, 1 + .08 * max(a, 0), g); p.size('head', 1 / g, 1, 1 / g); p.rot('chest', -12 * a + 60 * d); p.rot('head', -6 * a - 52 * d); p.move('root', y=.05 * a, z=-.14 * d)
    for q, s in (('L', -1), ('R', 1)): arm(p, q, lerp(lerp(V3(.35, -.16, .15), V3(.30, .50, .03), max(a, 0)), V3(.20, .40, .36), d), (30 * a, 0, 0), pole=(s * 1., -.2 - .4 * d, -.1)); p.size('arm' + q, 1 + .22 * max(a, 0)); p.size('pec' + q, 1 + .12 * max(a, 0)); p.move('root', x=.006 * np.sin(t * TAU * 9) * bump(t, .3, .6))
    p.rot('tail0', 40 * d); p.rot('tail1', 14 * d); p.rot('jaw', 12 * a); lids(p, 10 * a - 14 * d); p.size('fire0', 1 + .25 * a, 1 + .6 * a, 1 + .25 * a)


f.clip('flex', .8, fn=flex, events=dict(go=.78), follow=FO)


def dashp(p, u, n=3):
    nosweat(p); burn(p, u, n, 1.6); p.rot('chest', 64, 0, 8 * wave(u, 1)); p.rot('head', -54, 0, -6 * wave(u, 1)); [arm(p, q, (.17, .43, .38), pole=(s, -.6, -.1)) for q, s in (('L', -1), ('R', 1))]; p.rot('tail0', 36); p.rot('tail1', 16); [p.size('tail%d' % i, .92, 1.22, .92) for i in range(3)]; p.size('fire0', .9, 1.5, .9); p.rot('fire0', -50); p.rot('jaw', 24); lids(p, -10); return p


f.clip('dash', .5, loop=True, fn=lambda p, t, u: dashp(p, u), follow=FO[2:])


def bounce(p, t, u):                                                                                                              # squashed on the wall, a roll, off again
    k = key(t, (0, 0), (.06, 1, 'out'), (.14, .8), (.24, -.3, 'out'), (.5, 0)); dashp(p, u, 2); p.size('root', 1 + .22 * k, 1 + .22 * k, 1 - .42 * max(k, 0) - .25 * min(k, 0)); a = 360 * ramp(t, .12, .46); M = rot((-a, 0, 0)); p.turn('root', M); p.rot('jaw', 14 * k); lids(p, 60 * max(k, 0))


f.clip('bounce', .5, fn=bounce, events=dict(land=.02), follow=FO[2:])


def puff(p, t, u):                                                                                                                # hands on the knees he does not have
    w = wave(u, 1); nosweat(p, 1); burn(p, u, 2, .5); p.move('root', y=-.03 + .02 * w); p.rot('chest', 34 - 8 * w); p.size('chest', 1 + .05 * w, 1 + .03 * w, 1 + .08 * w); p.rot('head', -22 + 16 * w, 0, 6 * wave(u, 1, .3)); arm(p, 'L', (.18, -.27, .10), pole=(-1, .3, .1)); arm(p, 'R', (.18, -.27, .10), pole=(1, .3, .1)); p.rot('jaw', 24 + 8 * w); p.move('tongue', z=.035, y=-.010); p.rot('tongue', 24); lids(p, 26 + 6 * w); [p.size('tail%d' % i, .80, .74, .80) for i in range(2)]; p.size('fire0', .7, .35, .7); v = u % 1.; p.move('sweat', y=.03 - .16 * v, z=.02 + .03 * v); p.size('sweat', np.sin(np.pi * v) ** .4 + .01); p.rot('browL', 0, 0, 16); p.rot('browR', 0, 0, -16)


f.clip('puff', 1.0, loop=True, fn=puff, follow=FO)
f.clip('spawn', .9, fn=lambda p, t, u: (lambda k: (nosweat(p), burn(p, u, 2), p.move('root', y=1.2 * (1 - ramp(t, 0, .4)), z=-1.0 * (1 - ramp(t, 0, .4))), p.rot('root', 40 * (1 - ramp(t, .1, .45)), 0, 0), p.squash('chest', 1 - .16 * bump(t, .36, .6)), [arm(p, q, lerp(V3(.35, -.16, .15), V3(.30, .50, .03), k), (30 * k, 0, 0), pole=(s, -.2, -.1)) for q, s in (('L', -1), ('R', 1))], p.rot('jaw', 14 * k), p.size('fire0', 1, 1 + .5 * k, 1)))(bump(t, .38, .9) ** .6 if .38 < t < .9 else 0.), events=dict(land=.40), follow=FO)
f.clip('hurt', .25, fn=lambda p, t, u: (idle(p, 0, 0), p.rot('chest', -14 * hit(u), 12 * hit(u)), p.rot('head', -18 * hit(u), 0, 12 * hit(u)), p.rot('jaw', 24 * hit(u)), lids(p, 40 * hit(u))), follow=FO)
f.clip('stun', 1.4, loop=True, fn=lambda p, t, u: (nosweat(p), burn(p, u, 2, .6), p.move('root', y=-.02), p.rot('chest', 10 * wave(u, 1, .25), 0, 14 * wave(u, 1)), p.rot('head', 14 * wave(u, 1, .5), 0, 18 * wave(u, 1, .1)), spin_eyes(p, u, 26, 2), arm(p, 'L', (.36, -.26, .06)), arm(p, 'R', (.36, -.26, .06)), p.rot('jaw', 20), p.move('tongue', z=.03), p.size('fire0', .8, .5, .8)), follow=FO)


def taunt(p, t, u):                                                                                                               # kisses left, kisses right
    nosweat(p); burn(p, u, 3); k = bump(t, .02, 1.48) ** .35 if .02 < t < 1.48 else 0.; s = key(t, (.2, 1), (.62, 1), (.78, -1), (1.3, -1)); [arm(p, q, lerp(V3(.35, -.16, .15), V3(.30, .48, .03), k), (30 * k, 0, 0), pole=(x, -.2, -.1)) for q, x in (('L', -1), ('R', 1))]; h = bump(t, .28, .56) + bump(t, .88, 1.16); p.size('armR', 1 + .22 * k * (s > 0)); p.size('armL', 1 + .22 * k * (s < 0)); p.rot('head', 6 * h, 56 * s * k, 12 * s * k * h); p.rot('chest', -4 * k, -10 * s * k); lids(p, 40 * h); p.rot('jaw', -3 * h)


f.clip('taunt', 1.5, fn=taunt, follow=FO)


def die(p, t, u):                                                                                                                 # deflates: the fire goes first, then the muscles
    nosweat(p); e = ramp(t, .12, .7); burn(p, u, 3, 1 - e); [p.size('tail%d' % i, max(1 - .55 * e, .1), max(1 - .45 * e, .1), max(1 - .55 * e, .1)) for i in range(2)]; p.size('fire0', 1 - .6 * e, 1.3 * (1 - e) + .05, 1 - .6 * e); p.rot('chest', key(t, (0, 0), (.15, -20, 'out'), (.8, 70), (1.2, 64)), 0, 14 * e); [(p.size('arm' + q, 1 - .42 * e), p.size('pec' + q, 1 - .15 * e, 1 - .3 * e, 1 - .4 * e), arm(p, q, lerp(V3(.35, -.16, .15), V3(.26, -.36, .10), e))) for q in 'LR']; p.rot('head', key(t, (0, 0), (.15, -20), (.8, 30))); p.rot('jaw', 26 * ramp(t, 0, .2)); lids(p, -20 * bump(t, 0, .5) + 80 * ramp(t, .7, 1.)); p.move('tongue', z=.04 * e); p.rot('root', 0, 60 * e, 0)


f.clip('die', 1.2, fn=die, follow=FO)
f.hit('chest', 'box', (.52, .38, .32), (0, .02, .02)); f.hit('head', 'sphere', .18, (0, .12, .02), 'weak'); f.hit('armL', 'sphere', .16, (-.07, -.05, 0)); f.hit('armR', 'sphere', .16, (.07, -.05, 0)); f.hit('handL', 'sphere', .12, (0, 0, .05)); f.hit('handR', 'sphere', .12, (0, 0, .05)); f.hit('tail0', 'sphere', .20, (0, -.06, -.05)); f.hit('tail2', 'sphere', .20, (0, -.02, -.10))
f.point('mouth', 'jaw', (0, .29, .17), model=True); f.point('head', 'head', (0, .35, .10), model=True)

if __name__ == '__main__': f.main()

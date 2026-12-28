"""HOTHEAD: a red chili who has seen paintings of devils and agrees. Calyx for horns, a cocktail fork for a pitchfork, his own tip for a tail. Proud of: his temper. Hit: takes it personally. Dies of rage."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))                                                    # noqa: E401,E702
from _f2b import *                                                                                                                # noqa: F401,F403

f = Foe('hothead', 'HOTHEAD', 'Rated five peppers. Wanted six.', floor=2, size=1.3, radius=.34, height=1.32, tex=1024, pen=.0056, accent='#ff5a2a', stats=dict(hp=210, speed=2.6), stride=.92, stance='body rx-4', aim='head', aimLimit=(45, 25), outline=.8, pitch=6)
f.bone('root', None, (0, 0, 0)); f.bone('hips', 'root', (0, .54, -.02)); f.bone('body', 'hips', (0, .66, .01)); f.bone('head', 'body', (0, .84, .03)); f.bone('jaw', 'head', (0, .90, .10)); f.bone('stalk', 'head', (0, 1.19, .0)); f.bone('stalk1', 'stalk', (.012, 1.30, -.035))
TP = V3((0, .54, -.02), (0, .42, -.18), (0, .365, -.38), (0, .42, -.58), (0, .58, -.71), (0, .80, -.70))
for i in range(4): f.bone('tail%d' % i, 'tail%d' % (i - 1) if i else 'hips', TP[i + 1])
SH, EL, HA = V3(-.170, .80, .0), V3(-.330, .66, -.03), V3(-.285, .505, .07)
HI, KN, AN = V3(-.085, .52, -.01), V3(-.125, .30, .055), V3(-.115, .115, -.035)
for s, S_ in ((-1, 'L'), (1, 'R')):
    m = V3(-s, 1, 1); f.bone('arm' + S_, 'body', SH * m); f.bone('fore' + S_, 'arm' + S_, EL * m); f.bone('hand' + S_, 'fore' + S_, HA * m); f.bone('leg' + S_, 'hips', HI * m); f.bone('shin' + S_, 'leg' + S_, KN * m); f.bone('foot' + S_, 'shin' + S_, AN * m)
    f.bone('cheek' + S_, 'head', (s * .150, .915, .125)); f.bone('brow' + S_, 'head', (s * .085, 1.105, .205)); f.bone('horn' + S_, 'head', (s * .10, 1.175, .05))
f.bone('fork', 'handR', (.285, .47, .085))

# ---- the pepper
S = Sculpt(res=.0085, zone='red', bone='body'); S.add(ell((0, .985, .035), (.232, .205, .210))).add(tube([(0, .93, .035), (0, .80, .035), (0, .66, .015), (0, .54, -.03), (0, .425, -.17), (0, .365, -.37), (0, .42, -.58), (0, .58, -.70), (0, .79, -.70)], [.205, .195, .160, .130, .100, .076, .052, .030, .007], 26), .07)
S.add(ell((0, .885, .150), (.150, .070, .110)), .045, 'red', 'jaw').cut(extrude((0, .925, .24), [(-.158, .060), (-.07, .022), (0, .014), (.07, .022), (.158, .060), (.125, -.018), (.06, -.046), (0, -.052), (-.06, -.046), (-.125, -.018)], .15, .006), .008, 'maw', 'head')
S.disp(lambda P: -.010 * np.exp(-(np.mod(np.arctan2(P[:, 0], P[:, 2] - .03) / TAU * 5 + .5, 1) - .5) ** 2 * 60) * ss(1.02, 1.14, P[:, 1]) + .006 * np.sin(np.arctan2(P[:, 0], P[:, 2] + .02) * 3 + 6 * P[:, 1]) * ss(.86, .72, P[:, 1]) * (P[:, 2] > -.25))
TAILC = Chain(['hips', 'tail0', 'tail1', 'tail2', 'tail3'], TP[5], .9)


def bodyw(V):
    W = TAILC(f.sk, V, None); q = ss(.52, .64, V[:, 1]) * (V[:, 2] > -.35); b = ss(.52, .70, V[:, 1]) * (V[:, 2] > -.35); h = ss(.78, .90, V[:, 1]) * (V[:, 2] > -.35); W *= (1 - np.maximum(b, h))[:, None]; _ = q
    j = ss(.07, .15, V[:, 2]) * ss(.935, .905, V[:, 1]) * ss(.78, .86, V[:, 1]) * ss(.18, .14, np.abs(V[:, 0])); W[:, f.sk.i('body')] += b * (1 - h) * (1 - j); W[:, f.sk.i('head')] += h * (1 - j); W[:, f.sk.i('jaw')] += j * np.maximum(b, h); return {n: W[:, i] for i, n in enumerate(f.sk.names) if W[:, i].any()}


f.sculpt('pepper', S, tris=2150, weights=bodyw, dens=1.05, maxedge=.09)
up = [(x, .985 - .036 + .20 * x * x * 1.0 + .012, .243 - x * x * 1.9) for x in np.linspace(-.118, .118, 7)]; lo = [(x, .873 + .55 * x * x, .238 - x * x * 2.0) for x in np.linspace(-.085, .085, 5)]
f.add('teeth', merge(*[horn(V3(*p) + (0, .014, 0), V3(*p) + (0, -.040 - .020 * (i in (1, 5)), .006), .020, (0, 0, .004), 5, 3, .8) for i, p in enumerate(up)]), 'tooth', 'head', line=.7, contact=.4)
f.add('unders', merge(*[horn(V3(*p) + (0, -.012, 0), V3(*p) + (0, .034 + .014 * (i in (0, 4)), .004), .018, (0, 0, .004), 5, 3, .8) for i, p in enumerate(lo)]), 'tooth', 'jaw', line=.7, contact=.4)
f.eye('eyeL', (-.086, 1.035, .180), .082, 'head', deg=(-3, -11, 0), white='#ffe98a', iris='#ff5a1e', pupil=.40, irisr=.55, slit=.42, lid='#c8142c', lidopen=34, lidtilt=-24, glow=.55, dens=1.5, n=12, veins=0)
f.add('cheekL', globe((-.150, .915, .125), (.070, .062, .070), 9, 6), 'cheek', 'cheekL', wobble=.4, line=.5, contact=.3); f.mirror('cheekL')
f.add('browL', merge(horn((-.020, 1.088, .245), (-.215, 1.215, .150), .036, (0, -.012, .035), 5, 5, .7), horn((-.100, 1.115, .220), (-.150, 1.225, .205), .024, (.01, 0, 0), 4, 3, .7), horn((-.055, 1.100, .235), (-.085, 1.185, .235), .020, (.008, 0, 0), 4, 3, .7)), 'flame', 'browL', wobble=.5, line=.7, contact=.6); f.mirror('browL')
f.add('goatee', merge(horn((0, .838, .225), (.0, .665, .300), .040, (0, -.01, -.030), 6, 4, .8), horn((-.030, .845, .215), (-.050, .735, .262), .024, (0, 0, -.015), 4, 3), horn((.030, .845, .215), (.050, .735, .262), .024, (0, 0, -.015), 4, 3)), 'flame', 'jaw', wobble=lambda V: ss(.83, .68, V[:, 1]), line=.7, contact=.6)

# ---- calyx, horns, stalk
f.add('calyx', merge(turned([(0, 1.150), (.085, 1.158), (.118, 1.176), (.095, 1.198), (.045, 1.212), (0, 1.214)], 10, at=(0, 0, .0)), *[horn((.075 * np.sin(a), 1.178, .075 * np.cos(a)), (.222 * np.sin(a), 1.085 + .02 * (i % 2), .012 + .205 * np.cos(a)), .044, (.028 * np.sin(a), .046, .028 * np.cos(a)), 4, 4, .35) for i, a in enumerate(np.radians([0, 68, 124, 180, 236, 292]))]), 'green', 'head', line=.9)
f.add('hornL', horn((-.092, 1.168, .055), (-.205, 1.395, .085), .050, (-.062, -.020, .02), 6, 6, .85), 'horn', 'hornL', line=.9); f.mirror('hornL')
f.add('stalk', pipe([(0, 1.20, 0), (.004, 1.255, -.012), (.014, 1.315, -.045), (.020, 1.345, -.105), (.016, 1.350, -.150)], [.036, .028, .028, .034, .043], 7, 6, cap='flat'), 'green', Chain(['stalk', 'stalk1'], (.02, 1.35, -.16), .8), line=.9); f.add('ember', globe((.016, 1.351, -.153), (.036, .036, .016), 8, 5, (10, 0, 0)), 'ember', 'stalk1', line=.6, contact=.4)

# ---- limbs
f.add('armL', pipe([SH + (.05, .01, .01), SH, (SH + EL) / 2 + (0, .012, 0), EL, (EL + HA) / 2, HA + (0, .015, 0)], [.036, .034, .029, .036, .027, .032], 6, 9), 'limb', Chain(['armL', 'foreL', 'handL'], tuple(HA + (0, -.15, .02)), .7), line=.9); f.mirror('armL')
S = Sculpt(res=.0075, zone='limb', bone='handL'); S.add(ell(HA + (0, -.035, .008), (.030, .044, .040)))
for a, b in (((0, -.055, -.018), (.020, -.125, -.030)), ((0, -.065, .010), (.022, -.138, .014)), ((0, -.052, .034), (.020, -.115, .052)), ((.012, -.022, .036), (.048, -.050, .062))): S.add(cone(HA + a, HA + b, .018, .011), .010)
f.sculpt('handL', S, tris=190, weights='handL', dens=1.1); f.mirror('handL')
f.add('legL', pipe([(-.050, .585, 0), HI, (HI + KN) / 2, KN, (KN + AN) / 2 + (0, 0, .006), AN + (0, .02, 0), AN + (0, -.03, .006)], [.062, .060, .046, .042, .030, .030, .036], 7, 10), 'limb', Chain(['hips', 'legL', 'shinL', 'footL'], (-.115, .0, 0), .7), line=.9); f.mirror('legL')
f.add('hoofL', turned([(0, 0), (.060, 0), (.064, .012), (.046, .070), (.038, .104), (0, .108)], 9).at(scale=(1, 1, 1.25)).at((-.115, 0, -.012)), 'hoof', 'footL', line=.9); f.mirror('hoofL')
FK = V3(.285, .47, .085); f.add('fork', merge(pipe([FK + (0, -.36, 0), FK + (0, -.10, 0), FK + (0, .22, 0), FK + (0, .34, 0)], [.017, .012, .011, .018], 5, 4), pipe([FK + (0, .33, 0), FK + (0, .39, 0), FK + (0, .42, 0)], [.018, .040, .046], 5, 3, flat=.45, cap='flat'), *[pipe([FK + (s * .012, .385, 0), FK + (s * .046, .45, 0), FK + (s * .050, .53, 0), FK + (s * .034, .635, 0)], [.021, .019, .015, .003], 4, 4, flat=.7) for s in (-1, 1)], globe(FK + (0, -.375, 0), .028, 7, 5)), 'steel', 'fork', line=.8, contact=0)

f.coat('red', '#ee2a1c', shade='#820f3e', hi='#ffc09a', rim='#f4491f', shine=.16, dots=.9, scuff=0, grime=.05, ao=.7); f.coat('maw', '#ff9a1e', shade='#e0301a', light=0, scuff=0, grime=0, ao=0, crease=0, line=.35, glow=.9); f.coat('tooth', '#fff3c8', shade='#e09a3a', scuff=0, grime=0, ao=.4); f.coat('cheek', '#ff7a24', shade='#d8221c', hi='#fff0a0', shine=.2, glow=.35, scuff=0, grime=0, ao=.3)
f.coat('flame', '#ffcf2a', shade='#ff6a14', hi='#fffbd0', glow=.5, scuff=0, grime=0, ao=.3); f.coat('green', '#6fbf3a', shade='#1f5f3a', hi='#dcf59a', scuff=0, grime=0); f.coat('horn', '#8ccf4a', shade='#2a6a3a', hi='#f2ffb0', shine=.2, scuff=0, grime=0); f.coat('ember', '#ff6a1e', shade='#c81c1c', glow=1., scuff=0, grime=0, ao=0, light=0)
f.coat('limb', '#4f9a3e', shade='#1a4a3c', hi='#c8ee8a', scuff=0, grime=.1); f.coat('hoof', '#46305e', shade='#1b1030', hi='#b6a0ff', shine=.3, scuff=.3, grime=.3); f.coat('steel', '#c6d6dc', shade='#5a6488', hi='#ffffff', shine=.5, scuff=.1, grime=0)
for s in 'LR': f.coat('lid' + s, '#c8142c', shade='#6a0c38', scuff=0)


@f.under
def pattern(t):
    x, y, z = t.P.T; r = t.at('red'); k = np.degrees(np.arctan2(-(z + .30), .80 - y)); w = 8 * np.sin(np.arctan2(x, z + .55) * 4 + 9 * y); tail = (z < -.28) * (y < .84)
    t.fill(r * tail * t.edge((24 + w - k) * .006), '#ff5a1c'); t.fill(r * tail * t.edge((44 + w - k) * .006), '#ff9a1e'); t.fill(r * tail * t.edge((64 + w - k) * .006), '#ffe05a')
    t.dots(r, np.clip(1 - np.hypot(x * .8, (y - .90) * 1.2, ) / .26, 0, .75) * ss(-.02, .14, z), '#ff6a1c'); g = t.at('green', 'horn'); t.fill(g * t.bands(np.arctan2(x, z) * .12 + .3 * y, .022, .20, .001), '#3f8a34'); t.fill(t.at('horn') * t.edge(1.325 - y), '#f6f2a0')
    t.fill(t.at('limb') * t.bands(y + .4 * x, .045, .16, .003), '#2f7434'); f_ = t.at('flame'); t.fill(f_ * ss(.55, .57, t.noise(22, 2, 5)), '#fff08a')


@f.over
def drawings(t):
    x, y, z = t.P.T
    for q, w in (([(-.205, 1.06, .10), (-.225, .98, .07), (-.200, .90, .05)], .013), ([(-.165, .82, .10), (-.150, .72, .085), (-.125, .63, .06)], .010), ([(.02, .50, -.16), (.035, .445, -.28), (.03, .44, -.42)], .008)): t.stroke(q, w, '#fff6e0', on='red', depth=7, taper=(.4, .7))      # long wet lights
    for q in ([(.13, .80, .13), (.115, .70, .11), (.08, .60, .07)], [(-.05, .78, .20), (-.055, .68, .16), (-.045, .59, .09)], [(.05, .78, .20), (.052, .70, .17)]): t.stroke(q, .0045, '#7a0c34', on='red', depth=7, taper=(.3, .8))
    for s in (-1, 1): t.stroke([(s * .030, 1.045, .235), (s * .012, 1.072, .235), (s * .020, 1.095, .23)], .006, '#6a0a30', on='red', depth=5)
    for s in (-1, 1): t.decal((s * .022, .995, .250), (s * .2, -.1, 1), .024, lambda cv: cv.put(cv.mask(ellipse((0, 0), 34, 20, 30)), INK), on='red', depth=.05)
    e = t.at('ember'); t.fill(e * ss(.52, .56, t.noise(60, 2, 4)), '#ffe05a'); h = t.at('hoof'); t.fill(h * t.line(np.abs(x) - .115, .0045) * (z > .0), INK)


# ---- moves
SW = [(['tail1', 'tail2', 'tail3'], 2.2, .22, .8), (['stalk', 'stalk1'], 4.2, .22), ('browL', 6., .3, .5), ('browR', 6., .3, .5)]
LH, RH = V3(-.215, .565, .10), V3(.40, .62, .20)                                                                                # one hand on the hip, one on the fork


def legs(p, l=(-.115, .115, -.035), r=(.115, .115, -.035), tl=0., tr=0., G=None):
    for n, q, a in (('L', l, tl), ('R', r, tr)):
        if G is not None: q = G @ (V3(*q) - (0, 0, 0)) + p.world()[1][p.sk.i('root')]
        p.rot('foot' + n, a); p.ik('leg' + n, 'shin' + n, 'foot' + n, q, (0, .1, 1) if G is None else G @ V3(0, .1, 1), flat=G is None)
    return p


def hands(p, l=LH, r=RH, fork=(0, 0, 0), wl=(0, 0, 0), wr=(0, 0, 0), pl=(-1, .1, -.6), pr=(1, .0, -.5)):
    p.rot('handL', *wl); p.rot('handR', *wr); p.ik('armL', 'foreL', 'handL', l, pl, flat=False); p.ik('armR', 'foreR', 'handR', r, pr, flat=False); p.face('fork', rot(fork)); return p


def lids(p, a, b=None): p.rot('lidL', a); p.rot('lidR', a if b is None else b); return p


def tail(p, t, amp=1., hz=1.): [p.rot('tail%d' % i, 0, amp * (9 + 5 * i) * np.sin(TAU * hz * t - .8 * i), 0) for i in range(4)]; return p


def idle(p, t, u):                                                                                                              # impatient: hip out, taps a hoof, the tip of the tail counts
    tail(p, t, 1., 1 / 1.8); p.move('hips', x=.03, y=.006 * wave(u, 2) - .018); p.rot('hips', 0, 6, 5 + 2 * wave(u)); p.squash('body', 1 + .025 * wave(u, 1, .1)); p.rot('body', -3, 0, -6); p.rot('head', 2 * wave(u, 2), 9 * wave(u, 1, .1), 4 * wave(u, 1, .3)); p.rot('jaw', 3 + 3 * wave(u, 2)); lids(p, 70 * bump(u, .60, .67)); tp = abs(np.sin(TAU * u * 2)) if u < .5 else 0; legs(p, tl=-24 * tp, l=(-.135, .115 + .02 * tp, .03)); hands(p); s = bump(u, .5, .95); p.size('cheekL', 1 + .22 * s); p.size('cheekR', 1 + .22 * s); p.rot('hornL', 0, 0, 3 * wave(u)); p.rot('hornR', 0, 0, -3 * wave(u))


f.clip('idle', 1.8, loop=True, fn=idle, follow=SW)


def walk(p, t, u):                                                                                                              # the strut: chest first, hips count the beat, feet on one line
    q = {}
    for s, n, ph in ((-1, 'L', 0.), (1, 'R', .5)): z, y, on = stride(u, .92, .15, .56, ph); q[n] = (s * .055, .115 + y, z - .02); q['t' + n] = 0 if on else 34 * np.sin(np.pi * min(y / .15, 1) * .5)
    w = np.cos(TAU * (u - .28)); p.move('hips', y=.022 * abs(np.sin(TAU * (u - .28))) - .075, x=-.03 * w); p.rot('hips', 6, -16 * wave(u), 10 * w); p.rot('body', -14, 24 * wave(u), -13 * w); p.rot('head', 8, -9 * wave(u), 4 * w); p.rot('jaw', 5 + 5 * wave(u, 2)); tail(p, t, 1.5, 1 / .5); p.rot('tail0', -8); p.rot('tail1', -8); legs(p, q['L'], q['R'], q['tL'], q['tR']); hands(p, LH + V3(-.02, .01, 0), V3(.40, .72 + .05 * abs(w), .16 + .16 * wave(u)), (16 * wave(u), 0, -8))


f.clip('move', .5, loop=True, fn=walk, events=[(.01, 'step'), (.26, 'step')], follow=SW[1:])


def spawn(p, t, u):                                                                                                              # shoots out of the floor like a spark, lands in a pose
    g = key(t, (0, .02), (.16, 1.05, 'out'), (.3, 1)); y = key(t, (0, -.2), (.30, .62, 'out'), (.56, 0, 'in')); p.size('root', g); p.move('root', y=max(y, 0)); p.rot('root', 0, key(t, (0, -540), (.54, 0, 'out'))); a = bump(t, .0, .56); k = key(t, (.56, 0), (.66, 1, 'out'), (1.0, 0)); p.squash('body', 1 + .16 * a - .16 * k); p.move('hips', y=-.12 * k - .018); p.rot('body', 14 * k - 10 * a); p.rot('head', -18 * k - 8 * a); p.rot('jaw', 24 * max(a, k)); lids(p, -10 * k); tail(p, t, 1 + a, 1.5)
    G, T = p.world(); G, T = G[0], T[0]; d = .05 * a; legs(p, (-.115 - .05 * k, .115 + d, -.035 + .05 * k), (.115 + .05 * k, .115 + d, -.035 - .05 * k), 30 * a, 30 * a, G / max(g, .02)) if t < .56 else legs(p, (-.165 + .05 * (1 - k), .115, .015 * k - .035 * (1 - k)), (.165 - .05 * (1 - k), .115, -.085 * k - .035 * (1 - k)))
    if t < .56: p.rot('armL', 0, 0, -70); p.rot('armR', 0, 0, 70)
    else: hands(p, lerp(LH, (-.46, .80, .10), k), lerp(RH, (.42, 1.08, .10), k), (-30 * k, 0, -20 * k))


f.clip('spawn', 1.05, fn=spawn, events=[(.02, 'open'), (.56, 'land')], follow=SW, floor=None)


def hurt(p, t, u): k = hit(u); p.move('hips', y=-.018 - .03 * k, z=-.04 * k); p.rot('body', 20 * k, -10 * k); p.rot('head', -24 * k, 0, 12 * k); p.rot('jaw', 26 * k); lids(p, 60 * k, 20 * k); p.size('cheekL', 1 + .4 * k); p.size('cheekR', 1 + .4 * k); p.rot('stalk', -30 * k); legs(p); hands(p, LH + V3(-.14, .16, .05) * k, RH + V3(.08, .16, -.05) * k, (-14 * k, 0, 10 * k)); tail(p, 0, 2 * k, 3.)        # noqa: E302,E704


f.clip('hurt', .25, fn=hurt)


def stun(p, t, u):                                                                                                              # burned out: hangs on his fork and pants
    b = wave(u, 3); p.move('hips', y=-.10 + .012 * b, x=.05); p.rot('hips', 8, 0, 6 * wave(u)); p.rot('body', 20 + 5 * b, 0, 8 * wave(u, 1, .1)); p.rot('head', 14 + 7 * b, 0, 9 * wave(u, 1, .2)); p.rot('jaw', 26 + 8 * b); lids(p, 34 + 10 * wave(u, 1, .3), 46); p.rot('stalk', 40 + 10 * wave(u, 1, .2), 0, 12 * wave(u, 1, .5)); p.rot('hornL', 0, 0, -26); p.rot('hornR', 0, 0, 26); p.size('cheekL', .82 + .10 * b); p.size('cheekR', .82 + .10 * b); [p.rot('tail%d' % i, 14 if i < 1 else 6, 6 * wave(u, 1, .1 * i)) for i in range(4)]; legs(p, (-.150, .115, .03), (.150, .115, -.05)); hands(p, V3(-.34, .44 + .02 * b, .20), V3(.36, .66, .30), (12, 0, -6 + 3 * wave(u)))


f.clip('stun', 1.5, loop=True, fn=stun, follow=SW[1:])


def taunt(p, t, u):                                                                                                              # ole: stamps twice, fork up, chin up
    k = key(t, (0, 0), (.18, 1, 'back'), (.80, 1), (1.05, 0)); st = bump(t, .20, .36) + bump(t, .42, .58); p.move('hips', y=.01 * k - .018 - .02 * st, x=.03); p.rot('hips', 0, -26 * k, 7 * k); p.rot('body', -14 * k, -8 * k, -8 * k); p.rot('head', -8 * k, 34 * k, 6 * k); p.rot('jaw', 4 + 18 * bump(t, .5, .9)); lids(p, 22 * k); legs(p, (-.115, .115 + .13 * st, -.035 + .02 * st), (.115, .115, -.035)); hands(p, LH, lerp(RH, (.30, 1.24, .08), k), (0, 0, -62 * k), pr=(1, .2, 0)); [p.rot('tail%d' % i, -10 * k, (14 + 8 * i) * k * np.sin(t * 9 - i)) for i in range(4)]


f.clip('taunt', 1.1, fn=taunt, events=[(.36, 'step'), (.58, 'step')], follow=SW[1:])
IN = lambda p, k, s: (p.size('cheekL', 1 + 1.15 * k + .06 * s), p.size('cheekR', 1 + 1.15 * k - .06 * s), p.rot('hornL', 0, 0, 22 * k), p.rot('hornR', 0, 0, -22 * k), p.rot('stalk', -26 * k + 5 * s), p.rot('browL', 0, 0, -10 * k), p.rot('browR', 0, 0, 10 * k))         # noqa: E731


def fire(p, a, s=0., sh=0.):                                                                                                    # the pose of the flame thrower
    p.move('hips', y=-.07 * a, z=.06 * a); p.rot('hips', 6 * a); p.rot('body', 14 * a + 1.5 * s, 2 * sh); p.rot('head', 2 * a + 2 * s, 3 * sh, 0); p.rot('jaw', 40 * a + 3 * s); lids(p, -10 * a)


def tell_breath(p, t, u):
    k = key(t, (0, 0), (.14, -.10), (.50, 1, 'back'), (.72, 1.05), (.84, .30, 'in')); o = key(t, (.72, 0), (.84, 1, 'in')); s = tremble(t, .42, .52, .74); K = max(k, 0) * (1 - o); p.move('hips', y=.02 * K - .018 * (1 - o), z=-.05 * K); p.rot('body', -22 * K); p.size('body', 1 + .12 * K, 1 + .05 * K, 1 + .16 * K); p.rot('head', -16 * K, 0, 3 * s); p.rot('jaw', -6 * K); lids(p, 46 * K); IN(p, k, s); fire(p, o); [p.rot('tail%d' % i, -12 * K - 4 * o, 0) for i in range(4)]; legs(p, (-.115 - .06 * k, .115, -.035 + .13 * o), (.115 + .06 * k, .115, -.035 - .10 * o)); hands(p, lerp(LH, (-.40, .62, -.14), max(k, o)), lerp(RH, (.42, .74, -.08), max(k, o)), (-26 * max(k, o), 0, -16 * max(k, o)))


def do_breath(p, t, u):
    s, sh = wave(u, 5), wave(u, 1); IN(p, .30 + .05 * s, s); fire(p, 1, s * np.sin(np.pi * u) ** .5, sh); [p.rot('tail%d' % i, -4 + 3 * wave(u, 5, .2 * i), 8 * wave(u, 1, -.1 * i)) for i in range(4)]; legs(p, (-.133, .115, .095), (.133, .115, -.135)); hands(p, V3(-.40, .62, -.14), V3(.42, .74, -.08), (-26, 0, -16))


f.clip('tell_breath', .85, fn=tell_breath, follow=SW[1:2]); f.clip('do_breath', .6, loop=True, fn=do_breath, events=[(.0, 'strike'), (.3, 'strike')])


def swing(p, k, out, y): [p.rot('tail%d' % i, a * k + b * out, y * (.4 + .3 * i)) for i, (a, b) in enumerate(((14, 30), (16, -8), (12, -32), (10, -36)))]; [p.size('tail%d' % i, 1, 1, 1 + .16 * out) for i in range(3)]; return p


def tell_tail(p, t, u): k = key(t, (0, 0), (.12, -.12), (.42, 1, 'back'), (.62, 1)); s = tremble(t, .40, .48, .62); p.rot('root', 0, 64 * k); p.move('hips', y=-.018 - .07 * k); p.rot('hips', 10 * k, 0, 0); p.rot('body', 6 * k, -14 * k, 6 * k); p.rot('head', -8 * k, -44 * k, -6 * k); p.rot('jaw', 16 * k); G, _ = p.world(); legs(p, (-.150, .115, .03 * k - .035), (.150, .115, -.05 * k - .035), G=G[0]); hands(p, G[0] @ lerp(LH, (-.40, .86, .06), k), G[0] @ lerp(RH, (.36, 1.02, .10), k), (-40 * k, 64 * k, -30 * k)); swing(p, -1.3 * k, 0, 24 * k + 5 * s)                         # noqa: E302,E704


def do_tail(p, t, u):
    y = key(t, (0, 64), (.04, 58, 'in'), (.38, -290, 'lin'), (.60, -360, 'out')); k = key(t, (0, 1), (.10, 0)); o = key(t, (.02, 0), (.12, 1, 'out'), (.36, 1), (.60, 0)); c = max(k, 0); p.rot('root', 0, y); p.move('hips', y=-.018 - .07 * c - .06 * o); p.rot('hips', 10 * c + 22 * o); p.rot('body', 6 * c + 10 * o, -14 * c, 6 * c); p.rot('head', -8 * c - 24 * o, -44 * c - 20 * o, -6 * c); p.rot('jaw', 16 * c + 22 * o); G, _ = p.world(); G = G[0]; legs(p, (-.150 + .03 * (1 - c - o), .115, .03 * c - .035), (.150 - .03 * (1 - c - o), .115 + .16 * o, -.05 * c - .035 + .05 * o), G=G); hands(p, G @ (LH * (1 - c - o) + V3(-.40, .86, .06) * c + V3(-.52, .82, .02) * o), G @ (RH * (1 - c - o) + V3(.36, 1.02, .10) * c + V3(.52, .84, .02) * o), (-40 * c - 60 * o, y, -30 * c)); swing(p, -1.3 * c, o, 24 * c + 16 * o)


f.clip('tell_tail', .62, fn=tell_tail, follow=SW[1:]); f.clip('do_tail', .75, fn=do_tail, events=[(.06, 'whoosh'), (.24, 'strike')], follow=SW[1:])


def die(p, t, u):                                                                                                              # swells with rage, bigger, bigger, gone. The stalk comes down last
    k = key(t, (0, 0), (.10, .10), (.90, 1, 'ease')); b = t >= .95; s = np.sin(t * TAU * (7 + 5 * t)) * (.3 + .7 * k); g = 1 + .62 * k + .05 * s; p.move('hips', y=.06 * k); p.rot('body', -10 * k, 5 * s, 4 * s); p.rot('head', -8 * k, 4 * s); p.rot('jaw', 10 * k + 6 * s)
    if not b:
        p.size('body', g, 1 + .34 * k, g); p.size('head', 1 + .10 * k); IN(p, k * .9, s); lids(p, -26 * k); p.size('eyeL', 1 + .35 * k); p.size('eyeR', 1 + .35 * k); p.rot('armL', 0, 0, -66 * k + 12 * s); p.rot('armR', 0, 0, 66 * k + 12 * s); p.rot('footL', 0); legs(p, (-.115 - .06 * k, .115 + .05 * max(s, 0), -.035), (.115 + .06 * k, .115 + .05 * max(-s, 0), -.035)); [p.rot('tail%d' % i, -10 * k, 20 * k * np.sin(t * 24 - i)) for i in range(4)]; p.face('fork', rot((0, 0, -50 * k)))
        return
    e = .02; p.size('hips', e); q = key(t, (.95, 1.42), (1.10, 1.75, 'out'), (1.36, .06, 'in'), (1.42, .10, 'out'), (1.48, .06, 'in')); put(p, 'stalk', V3(0, q, 0), (-10 * (t - .95) * 100 / 10 - 60 * ramp(t, 1.2, 1.36), 300 * (t - .95), 60 * ramp(t, 1.0, 1.36))); p.size('stalk', 1 / e * 1.25); a = key(t, (.95, 0), (1.36, 1, 'out')); put(p, 'fork', V3(.35 + .35 * a, max(.95 + .5 * bump(t, .90, 1.4) - .93 * ramp(t, 1.0, 1.36), .03), .15), (90 * ramp(t, 1.0, 1.36), 500 * (t - .95), 0)); p.size('fork', 1 / e)


f.clip('die', 1.4, fn=die, events=dict(burst=.95, land=1.36), floor=None)

f.hit('body', 'capsule', (.215, .58), (0, .0, -.02)); f.hit('head', 'sphere', .25, (0, .13, .02)); f.hit('stalk', 'sphere', .13, (.01, .08, -.03), 'weak'); f.hit('tail1', 'sphere', .16, (0, .02, -.02)); f.hit('footL', 'sphere', .14, (0, .03, .02)); f.hit('footR', 'sphere', .14, (0, .03, .02)); f.hit('handR', 'sphere', .19, (-.02, .05, 0))
f.point('mouth', 'head', (0, .915, .27), model=True); f.point('stalk', 'stalk1', (.016, 1.35, -.16), model=True); f.point('tail', 'tail3', tuple(TP[5]), model=True)

if __name__ == '__main__': f.main()

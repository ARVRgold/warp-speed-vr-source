"""DUST BUNNY: what lives under the shelf. Lint, a lost thread, a button, a staple; two guitar picks for teeth. He is allergic to dust, which is hard for him.
Hit him softly and he comes apart into two smaller ones; hit the pink nose and he sneezes himself to bits. Skins b and c are his halves."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))                                                    # noqa: E401,E702
from _f10 import *                                                                                                                # noqa: F401,F403
from foekit_paint import noise

f = Foe('dustbunny', 'DUST BUNNY', 'Allergic to himself.', floor=FLOOR, size=.9, radius=.34, height=.9, tex=1024, pen=.0062, accent='#b9c6ff', stats=dict(hp=40, speed=2.6), stride=1.2, aim='', outline=.85, pitch=6)
f.bone('root', None, (0, 0, 0)); f.bone('body', 'root', (0, .12, 0)); f.bone('nose', 'body', (0, .345, .30)); f.bone('maw', 'body', (0, .235, .285)); f.bone('tail', 'body', (0, .30, -.24)); f.bone('thread', 'body', (.17, .20, -.20)); f.bone('thread1', 'thread', (.30, .10, -.30)); f.bone('tuft', 'body', (0, .60, -.02))
for s, q in ((-1, 'L'), (1, 'R')): f.bone('ear' + q, 'body', (s * .105, .56, -.03)); f.bone('tip' + q, 'ear' + q, (s * .165, .74, -.05)); f.bone('paw' + q, 'body', (s * .245, .24, .16)); f.bone('foot' + q, 'root', (s * .135, .05, .02))

# ---- a ball of lint with cheeks
S = Sculpt(res=.0105, zone='lint', bone='body'); S.add(ell((0, .345, 0), (.285, .265, .265))).pair(ell((-.115, .255, .195), (.115, .085, .085)), .05).add(ell((0, .50, -.02), (.19, .13, .17)), .07)
RN = np.random.RandomState(5); B0 = V3(0, .345, 0)
for i in range(46):                                                                                                               # wisps of lint all round, blended in, none in the face
    y = 1 - 2 * (i + .5) / 46; a = i * 2.39996; r = np.sqrt(1 - y * y); d = V3(r * np.sin(a), y, r * np.cos(a)); ang = abs(np.degrees(np.arctan2(d[0], d[2])))
    if (ang < 62 and -.75 < y < .72) or y < -.80 or y > .88 or d @ V3(.70, .60, .41) > .86: continue
    q = B0 + d * (.285, .262, .265); w = V3(-d[2], .25, d[0]) * RN.choice([-1, 1]); L = RN.uniform(.055, .115); S.add(tube([q - d * .05, q + d * L * .45, q + d * L * .8 + w * L * .35, q + d * L + w * L * .85], [.052, .036, .021, .008], 10), .040)
S.disp(lambda P: .026 * (noise(P, 13, 2, 4) - .45) + .010 * (noise(P, 34, 2, 9) - .5)); f.sculpt('body', S, tris=2300, weights='body', wobble=.12)
W = lambda x, y, z=2.: np.asarray(S.ray((x, y, z), (0, 0, -1)))                                                                   # noqa: E731   point and normal on the front
f.add('mop', merge(*[horn((x, .585, z), (x * 2.4 + dx, .715 + h, z - .02), .038, (dx * .5, 0, .03), 5, 4, .7) for x, z, dx, h in ((-.03, .06, -.03, .0), (.035, .05, .05, .035), (.0, -.05, .01, .055))]), 'lint', 'tuft', line=.8, wobble=.8, contact=.3)
f.add('tail', merge(globe((0, .30, -.30), (.085, .08, .08), 9, 6), *[horn((0, .30, -.31), V3(0, .30, -.31) + V3(*d) * .135, .045, (0, .01, 0), 5, 3) for d in ((.7, .5, -.5), (-.7, .4, -.6), (0, -.5, -.9), (.1, .9, -.4), (-.5, -.6, -.4), (.6, -.4, -.5))]), 'pale', 'tail', line=.8, wobble=.5)
f.add('thread', wire([(.16, .20, -.20), (.27, .10, -.25), (.33, .075, -.33), (.27, .06, -.43), (.36, .05, -.50), (.45, .055, -.44)], .0125, 5, 16, cap='round'), 'thread', Chain(['thread', 'thread1'], (.45, .05, -.44)), line=.6, wobble=.7)

# ---- ears: two long rolls of lint, one kinked, a hair band round it
E = [(-.10, .54, -.03), (-.135, .66, -.035), (-.165, .77, -.05), (-.20, .885, -.02), (-.215, .915, .0)]
f.add('earL', pipe(E, [.045, .070, .076, .052, .018], 8, 10, flat=.55, up=(1, 0, 0)), 'lint', Chain(['earL', 'tipL'], (-.215, .92, 0)), wobble=.25, contact=.5); f.mirror('earL')
f.add('innerL', pipe([(p[0] - .002, p[1], p[2] + .026) for p in E[:4]], [.016, .040, .045, .018], 7, 8, flat=.42, up=(1, 0, 0)), 'inner', Chain(['earL', 'tipL'], (-.215, .92, 0)), line=.7, wobble=.25, contact=.2); f.mirror('innerL')
f.add('band', ring((.140, .665, -.037), .072, .020, 14, 6, deg=(8, 0, -20)), 'band', 'earR', line=.8, contact=.5)

# ---- the face: watery eyes, a sore nose, a mouth that opens for the sneeze, two picks
f.eye('eyeL', (-.108, .425, .215), .098, 'body', deg=(-6, -13, 0), flat=.80, iris='#3a1a8c', pupil=.52, irisr=.80, white='#fffdf4', lid='#7f8ede', lidopen=38, low='#ff8fae', lowopen=44, lidtilt=13, glow=.35, n=16, dens=1.5); f.get('eyeL').contact = 0; puffy(f, k=1.10)
for z in ('lidL', 'lowL'): c = f.coats_[z]; c.shine = 0; c.line = .5; c.ao = .2; c.dots = .2; c.solid = 0
f.add('nose', globe((0, .345, .315), (.062, .050, .050), 12, 8), 'hot', 'nose', line=.9, contact=.5, dens=1.3)
p, n = W(0, .235); f.add('maw', globe(p + n * .002, (.088, .062, .034), 14, 8), 'maw', 'maw', line=.7, contact=0); f.add('tongue', globe(p + n * .022 + V3(0, -.030, 0), (.050, .024, .020), 9, 6), 'inner', 'maw', line=.5, contact=0)
PK = [(-.036, .0), (-.030, .018), (0, .026), (.030, .018), (.036, .0), (.022, -.034), (0, -.062), (-.022, -.034)]
f.add('teeth', merge(*[plate(PK, .014, .004).at((s * .034, .265, W(0, .25)[0][2] + .030), (-6, s * 9, s * -5)).zoned('pick' + 'ab'[s > 0]) for s in (-1, 1)]), 'picka', 'body', line=.7, contact=.4, dens=1.3)

# ---- what stuck to him
p, n = onskin(S, (0, .35, 0), (.72, .62, .42)); f.add('button', turned([(0, -.012), (.056, -.012), (.062, .0), (.058, .014), (.044, .010), (0, .009)], 14, at=p + n * .006, axis=n), 'button', 'body', line=.8, contact=.6, dens=1.2); PB, NB = p, n
p, n = onskin(S, (0, .35, 0), (-.86, .52, .10)); R = look(n); f.add('staple', wire([p + R @ V3(-.05, -.01, .0), p + R @ V3(-.05, .036, .0), p + R @ V3(.05, .036, .0), p + R @ V3(.05, -.01, .0)], .0105, 5, 7, smooth=False), 'steel', 'body', line=.7)
p, n = onskin(S, (0, .33, 0), (-.80, -.10, -.62)); f.add('crumb', rounded((.085, .075, .080), .024, at=p + n * .02, deg=(20, 30, 40)), 'crumb', 'body', line=.8)

# ---- paws and long feet
f.add('pawL', merge(globe((-.245, .215, .185), (.055, .060, .055), 9, 6), *[horn((-.245 + .03 * i, .20, .20), (-.250 + .045 * i, .165, .255), .026, (0, 0, .01), 5, 3) for i in (-1, 0, 1)]), 'pale', 'pawL', line=.8, contact=.5); f.mirror('pawL')
F_ = Sculpt(res=.010, zone='pale', bone='footL'); F_.add(ell((-.135, .046, .075), (.075, .046, .165))).add(ell((-.130, .060, -.05), (.060, .058, .060)), .03); F_.disp(lambda P: .008 * (noise(P, 24, 2, 3) - .5)); f.sculpt('footL', F_, tris=230, weights='footL', line=.9); f.mirror('footL')

f.coat('lint', '#9fb0ea', shade='#38348f', hi='#eef2ff', dots=.75, crease=.35, **N0); f.coat('pale', '#d6ddfb', shade='#6b6cc4', hi='#ffffff', **N0); f.coat('inner', '#ff8fb8', shade='#b83a86', hi='#ffd8e8', glow=.08, **N0); f.coat('thread', '#ff4530', shade='#a01c4a', **N0); f.coat('band', '#ffd12a', shade='#d06a1a', hi='#fff6b0', shine=.35, **N0)
f.coat('maw', '#4a0a3c', shade='#2a0424', light=0, ao=.2, **N0); f.coat('picka', '#fff3cf', shade='#d8a060', hi='#ffffff', shine=.5, glow=.15, **N0); f.coat('pickb', '#38d6c0', shade='#137a94', hi='#d0fff4', shine=.5, glow=.15, **N0); f.coat('button', '#ff7a2a', shade='#a8304a', hi='#ffd890', shine=.4, **N0); f.coat('steel', '#cfd2ff', shade='#4a4aa8', shine=.8, **N0); f.coat('crumb', '#e8a24a', shade='#96502e', **N0); pink(f, 'hot', shine=.5)


@f.under
def pattern(t):
    P = t.P; m = t.at('lint'); k = t.noise(9, 3, 2); t.fill(m * (k > .60), mix(f.coats_['lint'].color, '#ffffff', .30)); t.fill(m * (k < .37), mix(f.coats_['lint'].color, f.coats_['lint'].shade, .22)); d = P - PB; r = np.linalg.norm(d - np.outer(d @ NB, NB), axis=1); R = look(NB); u, w = d @ R[:, 0], d @ R[:, 2]; b = t.at('button'); t.fill(b * (np.minimum(np.hypot(np.abs(u) - .017, w), np.hypot(u, np.abs(w) - .017)) < .0085), '#4a1030'); t.fill(b * (np.abs(r - .047) < .003), '#c04a2a')
    c = t.at('crumb'); t.fill(c * (t.noise(60, 2, 5) > .62), '#7a3a22'); t.fill(t.at('thread') * t.bands(t.st[:, 0], .030, .35), '#ffb0a0'); t.fill(t.at('band') * t.bands(np.arctan2(P[:, 2] + .037, P[:, 0] - .14) * .07, .022, .4), '#ff9a1a')


@f.over
def drawings(t):
    COL = {'': ('#dfe6ff', '#6a78cc', '#ffffff'), 'b': ('#a8f0dc', '#2f9c96', '#dcfff2'), 'c': ('#ffd9b0', '#d0703c', '#fff0da')}[f.variant]
    t.fur('lint', .042, .060, (COL[0], COL[1], COL[2], COL[1]), w=.0042, flow=lambda P: np.stack([np.sin(P[:, 1] * 30 + P[:, 0] * 14), np.cos(P[:, 0] * 26 + P[:, 2] * 19), np.sin(P[:, 0] * 22 - P[:, 1] * 17)], 1), curl=.9, seed=3); t.fur('pale', .05, .05, (COL[1],), w=.0034, curl=.8, seed=5)
    L = {'': '#7f8ede', 'b': '#2fb8a4', 'c': '#ff8a5a'}[f.variant]; lids(t, f, color=L, lines=()); t.fill(t.at('lowL'), '#ff8fae')


@f.skin('b')
def mint(q): f.coat('lint', '#6fe0c8', shade='#0f5a7c', hi='#dcfff4', dots=.75, **N0); f.coat('pale', '#c8fff0', shade='#2f9c96', hi='#ffffff', **N0); f.coat('band', '#ff5a9a', shade='#a01c6a', shine=.35, **N0); f.coat('button', '#7a5aff', shade='#33208c', shine=.4, **N0)
@f.skin('c')                                                                                                                      # noqa: E302
def peach(q): f.coat('lint', '#ffab74', shade='#a8325a', hi='#fff0d8', dots=.75, **N0); f.coat('pale', '#ffe2c4', shade='#d0703c', hi='#ffffff', **N0); f.coat('band', '#3ab8ff', shade='#1a4aa8', shine=.35, **N0); f.coat('button', '#fff0d0', shade='#b07a9a', shine=.4, **N0); f.coat('thread', '#3a5aff', shade='#1a1a8c', **N0)


# ---- moves
FO = [(['earL', 'tipL'], 3.2, .24, .9), (['earR', 'tipR'], 2.9, .24, .9), (['thread', 'thread1'], 2.2, .2, 1.), (['tail'], 4., .25, .6), (['tuft'], 4., .25, .8)]
N_ = 'maw sy.18 sx.85'


def base(p, maw=0., **k): p.size('maw', .85 + .35 * maw, .18 + 1.15 * maw, 1); return p


def twitch(p, u): n = sum(bump(u, a, a + .05) for a in (.12, .18, .24, .66, .72)); p.move('nose', y=.012 * n); p.size('nose', 1 + .08 * n)


def blinks(p, u, *q): [(p.rot('lid' + s, 62 * bump(u, a, b)), p.rot('low' + s, -26 * bump(u, a, b))) for s in 'LR' for a, b in q]


def idle(p, t, u): s = wave(u, 2); base(p, .10 + .06 * s); p.squash('body', 1 + .028 * s); p.rot('body', 0, 5 * wave(u), 3 * wave(u, 1, .2)); p.rot('earL', 4 * s, 0, 6 * wave(u, 1, .1)); p.rot('earR', 14 * bump(u, .30, .42), 0, -5 * wave(u, 1, .3)); twitch(p, u); blinks(p, u, (.45, .52), (.86, .93)); [p.rot('paw' + q, 10 * s) for q in 'LR']


f.clip('idle', 2.0, loop=True, fn=idle, follow=FO)


def hop(p, t, u):
    z = hopz(u, 1.2, .72, .22); a = np.clip(((u - .22) % 1.) / .50, 0, 1); air = np.sin(np.pi * a) if a < 1 else 0.; g = bump((u - .70) % 1., 0, .34); st = bump((u - .14) % 1., 0, .26)
    for q in 'LR': p.move('foot' + q, z=z, y=.26 * air); p.rot('foot' + q, 34 * np.sin(np.pi * 2 * a) * (a < 1))
    p.move('body', z=z, y=.30 * air - .055 * g); p.squash('body', 1 - .22 * g + .15 * st + .05 * air); p.rot('body', 12 * np.cos(np.pi * a) * (a < 1) * -1 + 7 * g); base(p, .15 + .35 * air); [(p.rot('ear' + q, 22 * air - 26 * st), p.rot('paw' + q, -50 * air)) for q in 'LR']; twitch(p, u)


f.clip('move', .6, loop=True, fn=hop, events=[(.13, 'step'), (.43, 'land')], follow=FO); also(f, hop='move')
f.clip('spawn', .9, fn=lambda p, t, u: (base(p, .2 + .6 * bump(u, .2, .6)), p.move('root', y=key(t, (0, .0), (.34, .62, 'out'), (.56, 0, 'in'))), p.size('body', key(t, (0, .15), (.28, 1.2, 'back'), (.56, 1.08), (.62, 1.0), (.9, 1))), p.squash('body', key(t, (0, .5), (.28, 1.2), (.56, 1.1), (.63, .66, 'out'), (.76, 1.08, 'back'), (.9, 1))), [p.size('foot' + q, key(t, (0, .1), (.3, 1, 'back'))) for q in 'LR'], p.rot('body', 0, key(t, (0, -360), (.5, 0, 'out')), 0)), events=dict(burst=.02, land=.56), follow=FO)
f.clip('hurt', .25, fn=lambda p, t, u: (base(p, .7 * hit(u)), p.rot('body', -18 * hit(u), 0, 6 * hit(u)), p.squash('body', 1 - .14 * hit(u)), [(p.rot('lid' + q, 60 * hit(u)), p.rot('low' + q, -30 * hit(u)), p.rot('ear' + q, 30 * hit(u))) for q in 'LR']))


def stun(p, t, u):
    base(p, .30 + .08 * wave(u, 2)); p.rot('body', 7 * wave(u, 1, .25), 0, 11 * wave(u)); [p.rot('eye' + q, 20 * np.sin(TAU * (u * x + h)), 20 * np.cos(TAU * (u * x + h))) for q, x, h in (('L', 1, 0), ('R', -1, .3))]; [(p.rot('ear' + q, 40, 0, x * 34), p.rot('lid' + q, 18)) for q, x in (('L', -1), ('R', 1))]; p.size('nose', 1 + .12 * wave(u, 2))


f.clip('stun', 1.4, loop=True, fn=stun, follow=FO)


def taunt(p, t, u):                                                                                                               # scratches his ear with one long foot, dust flies, then shakes himself
    a = bump(u, .05, .60); k = np.sin(TAU * 7 * t) * a; b = bump(u, .62, .98); base(p, .3 * a + .25 * b); p.rot('body', -6 * a, 8 * a, -20 * a + 14 * np.sin(TAU * 8 * t) * b); p.move('footR', x=.10 * a, y=(.44 + .05 * k) * a, z=.06 * a); p.rot('footR', -96 * a, 0, 18 * k); p.rot('earR', 26 * a + 8 * k, 0, 22 * a); blinks(p, u, (.10, .58)); p.squash('body', 1 + .06 * b)


f.clip('taunt', 1.3, fn=taunt, events=dict(puff=.45), follow=FO)


def die(p, t, u):                                                                                                                 # one last sneeze that blows him flat: ears, button and picks lie on a gray spot
    a = key(t, (0, 0), (.30, 1, 'ease'), (.36, 0, 'in')); b = ss(.33, .55, t); y = key(t, (0, 0), (.32, .05), (.50, .34, 'out'), (.80, 0, 'in'), (1.2, 0)); base(p, 1. * a + .5 * (1 - b) * (t > .33)); p.move('body', y=y); p.size('body', 1 + .30 * a, 1 + .34 * a, 1 + .30 * a); q_ = key(t, (0, 1), (.33, 1), (.42, .55, 'out'), (.6, .8), (.80, .62), (.90, .20, 'out'), (1.2, .16)); p.size('body', q_ ** -.42, q_, q_ ** -.42); p.rot('body', -14 * a, 420 * ss(.34, .8, t), 0)
    for q, x in (('L', -1), ('R', 1)): p.rot('lid' + q, 62 * max(a, ss(.8, .9, t))); p.rot('low' + q, -30 * a); p.rot('ear' + q, -34 * a + 74 * ss(.8, .95, t), 0, x * 58 * ss(.8, .95, t)); p.move('foot' + q, x=x * .16 * ss(.36, .55, t), y=.16 * bump(t, .34, .75)); p.rot('foot' + q, -70 * bump(t, .34, .8), x * 60 * ss(.36, .6, t), 0); p.rot('paw' + q, -60 * a)


f.clip('die', 1.2, fn=die, events=dict(burst=.34, land=.80), follow=FO[:1] + FO[2:])
f.clip('tell', .6, fn=lambda p, t, u: (lambda a, k: (base(p, .25 + .95 * a), p.size('body', 1 + .20 * a, 1 + .24 * a, 1 + .20 * a), p.rot('body', -20 * a + 2 * k, 0, 2.5 * k), p.size('nose', 1 + .35 * a), [(p.rot('lid' + q, 58 * a), p.rot('low' + q, -28 * a), p.rot('ear' + q, 46 * a, 0, x * 20 * a), p.rot('paw' + q, -34 * a)) for q, x in (('L', -1), ('R', 1))]))(key(t, (0, 0), (.16, .45, 'out'), (.24, .40), (.42, 1, 'back'), (.6, 1)), tremor(t, .38, .6)), follow=FO)


def sneeze(p, t, u):
    a = key(t, (0, 1), (.08, 1.1), (.12, -.35, 'snap'), (.26, -.28), (.8, 0, 'ease')); m = key(t, (0, 1.2), (.12, 1.5, 'out'), (.24, .1, 'ease'), (.8, .05)); z = key(t, (0, 0), (.10, 0), (.24, -.26, 'out'), (.5, -.20), (.8, 0, 'ease')); base(p, m); p.size('body', 1 + .20 * max(a, 0) - .30 * min(a, 0), 1 + .24 * max(a, 0) + .55 * min(a, 0), 1 + .20 * max(a, 0) - .3 * min(a, 0)); p.rot('body', -20 * a if a > 0 else -62 * a); p.move('root', z=z, y=.10 * bump(t, .12, .30))
    for q, x in (('L', -1), ('R', 1)): p.rot('lid' + q, 60 * key(t, (0, 1), (.28, 1), (.40, 0, 'ease'))); p.rot('low' + q, -28 * key(t, (0, 1), (.28, 1), (.40, 0, 'ease'))); p.rot('ear' + q, 46 * a if a > 0 else 150 * a, 0, x * 20 * max(a, 0)); p.rot('paw' + q, -34 * a)
    p.size('nose', 1 + .35 * abs(a)); p.rot('body', 0, 0, 7 * np.sin(TAU * 9 * t) * bump(t, .42, .72))


f.clip('sneeze', .8, fn=sneeze, events=dict(fire=.12), follow=FO)
LP = 'body rx16 q.66 y-.03; ear* rx40; paw* rx-30; maw sy.7; lid* rx-14; foot* z-.03'; f.clip('tellleap', .5, keys={0: N_, .30: (LP, 'back'), .5: LP}, fn=lambda p, t, u: p.rot('body', 0, 0, 4 * tremor(t, .28, .5)), follow=FO)
f.clip('leap', .7, keys={0: LP, .10: ('body rx-26 q1.30 y.10; ear* rx64; paw* rx-120; maw sy1.4; foot* rx50 y.10', 'out'), .28: ('body rx-10 q1.12 y.16; ear* rx40; paw* rx-130; maw sy1.5; foot* rx-30 y.18 z.10', 'ease'), .35: ('body rx20 q.92 y.08; paw* rx-60; maw sy1.2; foot* z.06 y.03', 'in'), .45: ('body rx14 q.72 y-.02; paw* rx-20; maw sy.3; ear* rx-20', 'out'), .7: N_}, events=dict(step=.06, strike=.35, land=.42), follow=FO)


def split(p, t, u):                                                                                                               # swells sideways, a waist, pop
    a = key(t, (0, 0), (.24, 1, 'ease'), (.30, 1.25)); g = ss(.30, .42, t); base(p, .4 + .5 * a); p.size('body', (1 + .55 * a) * max(1 - g, .001), (1 - .10 * a + .06 * np.sin(t * 60)) * max(1 - g, .001), max(1 - g, .001)); p.rot('body', 0, 0, 9 * np.sin(TAU * 9 * t) * a)
    for q, x in (('L', -1), ('R', 1)): p.rot('eye' + q, 0, x * 34 * a); p.rot('ear' + q, 0, 0, -x * 34 * a); p.move('foot' + q, x=x * .10 * a); p.size('foot' + q, max(1 - g, .001))


f.clip('split', .6, fn=split, events=dict(burst=.30), follow=())


def roll(p, t, u, k=1.):                                                                                                          # a tumbleweed: everything tucked in, the ears whip round
    p.rot('body', 0, 0, 0); p.move('body', y=.21 * k + .05 * abs(np.sin(TAU * u)) * k); p.size('body', 1 + .04 * wave(u, 2)); A = rot((360 * u * k, 0, 10 * wave(u)))      # noqa: F405
    p.turn('body', A); c = V3(0, .345 - .12, 0); d = c - A @ c; p.move('body', *d)
    for q, x in (('L', -1), ('R', 1)): i = p.where('body', (x * .16, .13, .16)); b = p.sk.pos('foot' + q); w = (np.asarray(i) - b) * k; p.move('foot' + q, *w); p.turn('foot' + q, A @ rot((-50, 0, 0))); p.rot('ear' + q, 120, 0, -x * 10); p.rot('tip' + q, 40); p.rot('lid' + q, 58); p.rot('low' + q, -28); p.rot('paw' + q, -70)     # noqa: F405
    base(p, .1)


f.clip('roll', .6, loop=True, fn=roll, floor='plant')
f.clip('unroll', .5, keys={0: 'body q.72 rx20; ear* rx90; lid* rx58; paw* rx-60; maw sy.4', .16: ('body q1.22 rx-10 y.05; ear* rx-10; maw sy.8; foot* rx-20', 'back'), .32: ('body q.94; ear* rx10', 'ease'), .5: N_}, fn=lambda p, t, u: p.rot('body', 0, 0, 12 * np.sin(TAU * 7 * t) * bump(u, .1, .9)), events=dict(land=.05), follow=FO)
f.hit('nose', 'sphere', .11, (0, 0, .02), 'weak'); f.hit('body', 'sphere', .33, (0, .22, 0)); f.hit('earL', 'capsule', (.09, .40), (-.05, .17, 0)); f.hit('earR', 'capsule', (.09, .40), (.05, .17, 0)); f.hit('root', 'box', (.52, .16, .52), (0, .08, .05))
f.point('mouth', 'body', (0, .27, .34), model=True)
halfskins(f, 'b', 'c')
if __name__ == '__main__': f.main()

"""MOTH BALL: he ate the winter sweaters, so his wings are knitted from them, with his own holes in them. Yarn still hangs out of his mouth. He cannot resist a lamp; the pink one in his belly he swallowed.
Closes his wings into a ball, drops, rolls; claps clouds of powder; a light in his eyes and he forgets everything."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))                                                    # noqa: E401,E702
from _f10 import *                                                                                                                # noqa: F401,F403
from foekit_paint import noise

f = Foe('moth', 'MOTH BALL', 'Your sweater was delicious.', floor=FLOOR, size=.8, radius=.42, height=.95, tex=1024, pen=.0060, accent='#ff5a3a', stats=dict(hp=60, speed=3.2), stride=1.4, aim='', outline=.8, pitch=6, ground=False)
C = V3(0, .40, 0); f.bone('root', None, (0, 0, 0)); f.bone('body', 'root', tuple(C)); f.bone('torso', 'body', tuple(C)); f.bone('head', 'body', (0, .53, .07)); f.bone('maw', 'head', (0, .475, .255)); f.bone('yarn', 'head', (.05, .455, .27)); f.bone('yarn1', 'yarn', (.095, .33, .285)); f.bone('lamp', 'torso', (0, .27, .12)); f.bone('cage', 'body', (0, .27, .16)); f.bone('shell', 'root', (0, .34, 0))
for s, q in ((-1, 'L'), (1, 'R')):
    f.bone('ant' + q, 'head', (s * .06, .73, .08)); f.bone('antt' + q, 'ant' + q, (s * .16, .90, .10)); f.bone('wing' + q, 'body', (s * .13, .47, -.10)); f.bone('fold' + q, 'wing' + q, (s * .50, .66, -.12)); f.bone('hind' + q, 'body', (s * .13, .38, -.11)); f.bone('hinf' + q, 'hind' + q, (s * .40, .26, -.13)); f.bone('arm' + q, 'body', (s * .20, .37, .13)); f.bone('leg' + q, 'body', (s * .11, .20, .05))

# ---- a ball of fluff with a collar, a face, a lamp in the belly
S = Sculpt(res=.0095, zone='fluff', bone='torso'); S.add(ell((0, .33, -.01), (.205, .205, .195))).add(ell((0, .575, .05), (.205, .180, .175)), .035, 'fluff', 'head').pair(ell((-.10, .49, .155), (.085, .062, .06)), .04, 'fluff', 'head'); RN = np.random.RandomState(3)
for i in range(17):                                                                                                               # the collar: wisps all round, longer at the back
    a = TAU * i / 17; d = V3(np.sin(a), 0, np.cos(a)); L = .13 + .05 * (d[2] < 0) + .03 * (i % 2); q = V3(0, .455, 0) + d * .15; S.add(tube([q, q + d * L * .6 + V3(0, -.012, 0), q + d * L + V3(0, -.05 - .02 * (i % 2), 0)], [.050, .040, .010], 8), .028, 'collar')
S.cut(ell((0, .27, .20), (.115, .115, .09)), .02, 'nest'); S.disp(lambda P: .014 * (noise(P, 22, 2, 4) - .45)); f.sculpt('body', S, tris=1750, weights=Soft(.05))
f.add('lamp', globe((0, .27, .135), (.112, .116, .098), 16, 10), 'hot', 'lamp', line=.7, contact=.25, dens=1.2); f.add('cage', merge(*[pipe([(x * .6, .390, .160), (x, .335, .222), (x, .205, .222), (x * .6, .150, .160)], .0095, 5, 6) for x in (-.056, .056)], ring((0, .150, .160), .044, .013, 10, 5, deg=(70, 0, 0)), ring((0, .392, .155), .050, .013, 10, 5, deg=(110, 0, 0))), 'brass', 'cage', line=.6, contact=.3)

# ---- lamp-struck eyes, a chewing mouth, yarn
f.eye('eyeL', (-.108, .605, .150), .112, 'head', deg=(-10, -16, 0), flat=.78, iris='#c8ff3a', pupil=.30, irisr=.84, white='#fff8e0', lid='#ff7a3a', lidopen=36, low='#ff7a3a', lowopen=56, lidtilt=9, glow=.55, n=16, dens=1.4); f.get('eyeL').contact = 0; puffy(f, k=1.10)
for z in ('lidL', 'lowL'): c = f.coats_[z]; c.shine = 0; c.line = .5; c.ao = .2; c.dots = .2; c.solid = 0
f.add('maw', globe((0, .475, .235), (.050, .030, .030), 12, 7), 'maw', 'maw', line=.8, contact=0); f.add('fangs', merge(*[rounded((.040, .050, .020), .009, at=(x, .484, .268), deg=(6, 0, x * 160)) for x in (-.023, .023)]), 'tooth', 'head', line=.22, contact=0, dens=2.4)
f.add('yarn', wire([(.050, .462, .25), (.075, .44, .285), (.105, .39, .29), (.095, .33, .285), (.135, .27, .285), (.120, .20, .30)], .0105, 5, 14, cap='round'), 'yarn', Chain(['yarn', 'yarn1'], (.12, .20, .30)), line=.6, wobble=.6, contact=.2)

# ---- feathered antennas like combs
AN = [(-.055, .72, .08), (-.085, .80, .10), (-.150, .88, .11), (-.235, .93, .10)]; q = spline(np.array(AN, float), 9)              # noqa: F405
QT = np.gradient(q, axis=0); QT /= np.linalg.norm(QT, axis=1)[:, None]; QS = np.cross(QT, V3(0, 0, 1)); QS /= np.linalg.norm(QS, axis=1)[:, None]
f.add('antL', merge(pipe(AN, [.014, .013, .011, .008], 5, 8), *[horn(q[i], q[i] + (QS[i] * s + QT[i] * .55) * (.105 - .013 * abs(i - 4)), .0125, n=4, rows=3) for i in range(1, 9) for s in (-1, 1)]), 'orange', Chain(['antL', 'anttL'], (-.24, .94, .10)), line=.6, wobble=.4, contact=.3, dens=1.2); f.mirror('antL')

# ---- wings of wool: a grid between an upper and a lower edge, the rim ribbed like a cuff
UP = np.array([(0, .06, 0), (-.20, .27, 0), (-.46, .44, 0), (-.76, .50, 0)], float); DN = np.array([(0, -.05, 0), (-.20, -.05, 0), (-.42, -.03, 0), (-.60, .03, 0)], float); HU = np.array([(0, .05, 0), (-.20, .07, 0), (-.42, .02, 0), (-.60, -.04, 0)], float); HD = np.array([(0, -.05, 0), (-.10, -.17, 0), (-.20, -.30, 0), (-.32, -.37, 0)], float)


def wing(U, D, at, scal, n, m=6):
    U, D = spline(U, 25), spline(D, 25); w = np.linspace(0, 1, 25)                                                                # noqa: F405

    def g(u, v):
        a = np.stack([np.interp(u, w, U[:, i]) for i in range(3)], 1); b = np.stack([np.interp(u, w, D[:, i]) for i in range(3)], 1); q = b + (a - b) * v[:, None]; e = u ** 5 * (.055 * np.sin(np.pi * v) + .045 * np.abs(np.sin(v * np.pi * scal))); q[:, 0] -= e * .85; q[:, 1] -= e * (.35 if scal > 2 else .75); q[:, 2] = -.10 * u + .05 * np.sin(np.pi * v) * np.sin(np.pi * u); return q + at
    return sheet(g, n, m, .020, zones=('wool', 'woolb'))


WA = V3(-.13, .47, -.10); HA = V3(-.13, .38, -.11); f.add('wingL', wing(UP, DN, WA, 3, 7), 'wool', Chain(['wingL', 'foldL'], (-.90, .85, -.20)), line=.9, contact=.3, dens=1.05); f.mirror('wingL'); f.add('hindL', wing(HU, HD, HA, 2, 6, 4), 'wool', Chain(['hindL', 'hinfL'], (-.68, .16, -.22)), line=.9, contact=.3, dens=1.05); f.mirror('hindL')

# ---- little arms and legs in mittens
f.add('armL', merge(pipe([(-.18, .385, .12), (-.245, .35, .175), (-.225, .31, .235)], .016, 5, 5).zoned('orange'), globe((-.222, .30, .245), (.034, .038, .034), 8, 6).zoned('mitten')), 'mitten', 'armL', line=.7, contact=.4); f.mirror('armL')
f.add('legL', merge(pipe([(-.10, .18, .04), (-.12, .12, .055), (-.115, .07, .06)], .017, 5, 5).zoned('orange'), globe((-.115, .040, .085), (.036, .036, .060), 8, 6).zoned('mitten')), 'mitten', 'legL', line=.7, contact=.4); f.mirror('legL')

# ---- the ball he turns into: his own wings, shut tight
f.add('shell', globe((0, .34, 0), (.315, .325, .315), 20, 13), 'ball', 'shell', line=1., contact=0, dens=.8); ghost(f, 'shell', 'wingL', 'wingR', 'hindL', 'hindR')
f.coat('fluff', '#fff0cc', shade='#c07a8c', hi='#ffffff', dots=.7, crease=.3, **N0); f.coat('collar', '#ffffff', shade='#b48ad0', hi='#ffffff', dots=.7, crease=.3, **N0); f.coat('nest', '#7a1a4a', shade='#3a0a34', light=0, **N0); f.coat('brass', '#ffb03a', shade='#a0402a', hi='#fff0b0', shine=.7, **N0); f.coat('maw', '#4a0a30', shade='#2a0420', light=0, ao=.2, **N0); f.coat('tooth', '#ffffff', shade='#fff0ff', light=0, ao=0, crease=0, solid=0, **N0)
f.coat('orange', '#ff8a30', shade='#b03a3a', hi='#ffe0a0', **N0); f.coat('yarn', '#ff3a4a', shade='#a0104a', **N0); f.coat('mitten', '#2ec4c0', shade='#0f5a8c', hi='#c8fff4', dots=.7, **N0)
for z in ('wool', 'woolb', 'ball'): f.coat(z, '#e8283c', shade='#7a0a4e', hi='#ff9a90', dots=.55, light=.25, ao=.6, crease=.3, **N0)
pink(f, 'hot', shine=.6)


def sweater(t, m, u, v, cell=.17):
    """An argyle sweater: red ground, cream and teal diamonds, thin yellow lines across, stitches over all of it."""
    a, b = u / cell, v / (cell * 1.25); d = np.abs(np.mod(a, 1) - .5) + np.abs(np.mod(b, 1) - .5); k = np.mod(np.floor(a) + np.floor(b), 2); t.fill(m * (d < .47) * (k < .5), '#fff0d6'); t.fill(m * (d < .47) * (k >= .5), '#23b8b4'); x = np.minimum(np.abs(np.mod(a + b, 1) - .5), np.abs(np.mod(a - b, 1) - .5)); t.fill(m * (x < .035), '#ffc93a')


HOLES = [(-.66, .78, .046), (-.55, .58, .030), (-.76, .66, .024), (-.40, .70, .022), (-.50, .27, .036), (-.37, .17, .022), (-.62, .32, .019)]


@f.under
def pattern(t):
    P = t.P; X, Y, Z = P.T; w = np.maximum(t.at('wool'), t.at('woolb')); sweater(t, w, X * .94 + Y * .34, Y * .94 - X * .34, .165); part = t.at('hindL'); q = np.where(part > 0, t.st[:, 1], t.st[:, 1])
    rim = w * (q > .925); t.fill(rim, '#ffc93a'); t.fill(rim * t.bands(t.st[:, 0], .030, .45), '#d8791c')                          # a ribbed cuff along the outer edge
    b = t.at('ball'); an = np.arctan2(X, Z); sweater(t, b, an * .315, Y, .165); s = b * (np.abs(X + .05 * np.sin(Y * 9)) < .020); t.fill(b * (np.abs(X + .05 * np.sin(Y * 9)) < .050), '#ffc93a'); t.fill(s, '#7a0a4e'); knit(t, w, X * .94 + Y * .34, Y * .94 - X * .34, .021, '#b06a8a'); knit(t, b, an * .315, Y, .021, '#b06a8a')
    for x, y, r in HOLES: d = np.hypot((X - x), Y - y) * (1 + .18 * np.sin(np.arctan2(Y - y, X - x) * 7)); m = w * (d < r); t.fill(w * (d < r * 1.45), '#ffe0c0'); t.fill(m, '#1a1040')
    for a, y, r in ((.9, .42, .034), (-.8, .27, .026), (2.4, .40, .030), (-2.2, .30, .036)): d = np.hypot((np.mod(an - a + np.pi, TAU) - np.pi) * .315, Y - y); t.fill(b * (d < r * 1.4), '#ffe0c0'); t.fill(b * (d < r), '#1a1040')
    t.fill(t.at('mitten') * t.bands(Y, .022, .4), '#7af0e0'); t.fill(t.at('yarn') * t.bands(t.st[:, 0] + t.st[:, 1] * .02, .020, .4), '#ff9a9a')


@f.over
def drawings(t):
    t.fur('collar', .035, .055, ('#ffffff', '#c8a0dc', '#ffe8f0'), w=.0038, curl=.6, seed=3); t.fur('fluff', .045, .045, ('#ffffff', '#d89aa0'), w=.0034, curl=.8, seed=5); lids(t, f, color='#ff7a3a', lines=(), low=True)
    for n, at, R, r, *_ in f.eyes:                                                                                                # the lamp he always sees: a ring of light in each eye
        q = (t.P - at) @ R; d = np.hypot(q[:, 0], q[:, 1]) / r; t.fill(t.at(n) * (np.abs(d - .62) < .045) * (q[:, 2] > 0), '#6fbf10')


# ---- moves. Wings: flap(+1 up .. -1 down)
FO = [(['antL', 'anttL'], 3.4, .22, .8), (['antR', 'anttR'], 3.1, .22, .8), (['yarn', 'yarn1'], 2.2, .2, 1.), (['legL'], 3., .25, .7), (['legR'], 2.8, .25, .7)]


def wings(p, a, back=0., fold=0., k=1.):
    """a: up in degrees; back: swept back (+) or closed forward (-); fold: the outer half follows late."""
    for q, x in (('L', -1), ('R', 1)): p.rot('wing' + q, 0, x * back, x * a); p.rot('fold' + q, 0, x * (back * .55), x * fold); p.rot('hind' + q, 0, x * back * .9, x * a * .75 - x * 4); p.rot('hinf' + q, 0, x * back * .5, x * fold * .8)
    if k != 1: [p.size(b + q, max(k, .001)) for b in ('wing', 'hind') for q in 'LR']


def body(p, shell=0., maw=0., blink_=0., look=(0, 0)):
    p.size('shell', max(shell, .001)); p.size('maw', .8 + .5 * maw, .35 + 1.2 * maw, 1); [(p.rot('lid' + q, 60 * blink_), p.rot('low' + q, -36 * blink_), p.rot('eye' + q, look[1], look[0], 0)) for q in 'LR']


def hide(p, k):
    """He himself shrinks into the ball."""
    k = max(k, .001); p.size('body', k); return p


def fly(p, t, u, n=1, lean=16, amp=46, bob=.030):
    a = np.cos(TAU * n * u); wings(p, 8 + amp * a, 8, 26 * np.sin(TAU * n * u)); p.move('root', y=-bob * np.cos(TAU * (n * u + .10))); p.rot('body', lean + 4 * a); p.rot('head', -lean * .7); body(p, 0, .15)


f.clip('idle', 1.6, loop=True, fn=lambda p, t, u: (fly(p, t, u, 4, 4, 38, .022), p.move('root', x=.03 * wave(u), y=.03 * wave(u, 1, .3)), p.rot('head', -3 + 4 * wave(u, 1, .1), 9 * wave(u), 5 * wave(u, 1, .4)), body(p, 0, .1 + .18 * max(0, wave(u, 5)), bump(u, .55, .64), (0, 0))), follow=FO)
f.clip('move', .4, loop=True, fn=lambda p, t, u: fly(p, t, u, 1), follow=FO); also(f, fly='move')


def close(p, k, t=0.):
    """k 0 open .. 1 a ball."""
    a = ss(0, .72, k); wings(p, 16 - 40 * a, -128 * a, 0, 1 - .55 * ss(.6, 1, k)); body(p, ss(.62, 1, k) if k > .62 else 0, 0, a); hide(p, 1 - .97 * ss(.80, 1., k)); p.rot('head', 30 * a)


def spun(p, ang): c = p.sk.pos('shell'); p.rot('shell', ang); return p


f.clip('tell', .6, fn=lambda p, t, u: (close(p, key(t, (0, 0), (.08, -.12, 'out'), (.36, 1, 'ease'), (.6, 1))), p.move('root', y=.10 * bump(t, .0, .5), x=.012 * tremor(t, .40, .6, 14)), p.size('shell', 1 + .10 * bump(t, .32, .46))), follow=FO)
f.clip('ball', .4, loop=True, fn=lambda p, t, u: (close(p, 1), spun(p, 360 * u)))
f.clip('bounce', .3, fn=lambda p, t, u: (close(p, 1), p.move('shell', y=.14 * bump(t, .09, .30) - .05 * bump(t, 0, .11)), p.squash('shell', 1 - .30 * bump(t, 0, .13) + .10 * bump(t, .12, .24)), spun(p, 0)), events=dict(land=.05))
f.clip('open', .5, fn=lambda p, t, u: (close(p, key(t, (0, 1), (.06, 1.0), (.20, 0, 'out'))), wings(p, 30 * bump(t, .12, .44), 14 * bump(t, .12, .40), 24 * bump(t, .10, .32)), body(p, 0 if t > .12 else 1, .8 * bump(t, .1, .45), 0), p.move('root', y=.08 * bump(t, .05, .5))), events=dict(wings=.15), follow=FO)
f.clip('spawn', .9, fn=lambda p, t, u: (close(p, key(t, (0, 1), (.44, 1), (.60, 0, 'out'))), spun(p, key(t, (0, -540), (.44, 0, 'out'))), p.move('root', y=key(t, (0, 1.3), (.30, .02, 'in'), (.40, .16, 'out'), (.9, 0, 'ease'))), wings(p, 34 * bump(t, .5, .86), 12 * bump(t, .5, .8), 26 * bump(t, .48, .7)), body(p, 0 if t > .53 else 1, .7 * bump(t, .5, .85))), events=dict(land=.30, wings=.52), follow=FO)
f.clip('hurt', .25, fn=lambda p, t, u: (wings(p, 26 * hit(u), 22 * hit(u), -20 * hit(u)), body(p, 0, .9 * hit(u), .9 * hit(u)), p.rot('body', -22 * hit(u), 0, 8 * hit(u)), p.move('root', y=.03 * hit(u))))


def stun(p, t, u):
    wings(p, -26 + 12 * wave(u, 4), 26, -18 + 10 * wave(u, 4, .2)); body(p, 0, .5 + .1 * wave(u, 2), .12); p.rot('body', 8 * wave(u, 1, .25), 0, 12 * wave(u)); p.rot('head', 10 * wave(u, 1, .1), 0, 14 * wave(u, 1, .2)); p.move('root', y=.02 * wave(u, 2)); [p.rot('eye' + q, 24 * np.sin(TAU * (u * x + h)), 24 * np.cos(TAU * (u * x + h))) for q, x, h in (('L', 1, 0), ('R', -1, .3))]


f.clip('stun', 1.2, loop=True, fn=stun, follow=FO)


def taunt(p, t, u):                                                                                                               # slurps the yarn in like a noodle, burps, is delighted
    s = key(t, (0, 0), (.15, 0), (.62, 1, 'in'), (1.02, 1), (1.3, 0, 'ease')); b = bump(t, .74, 1.02); a = np.cos(TAU * 6 * u); wings(p, 8 + 36 * a + 24 * b, 8 + 10 * b, 22 * np.sin(TAU * 6 * u)); body(p, 0, .25 + .35 * abs(np.sin(TAU * 5 * t)) * (t < .66) + 1. * b, .75 * bump(t, .1, .7)); p.size('yarn', 1, max(1 - s, .02), 1); p.rot('head', -16 * bump(t, .1, .66) + 18 * b, 0, 6 * np.sin(TAU * 6 * t) * bump(t, .2, .66)); p.size('lamp', 1 + .22 * bump(t, .55, .9)); p.squash('body', 1 + .08 * bump(t, .55, .8) - .08 * b)


f.clip('taunt', 1.3, fn=taunt, events=dict(puff=.80), follow=FO)
f.clip('tellpuff', .6, fn=lambda p, t, u: (lambda a: (wings(p, 14 + 20 * a, 74 * a, 14 * a), body(p, 0, .5 * a, -.25 * a), p.rot('body', -26 * a), p.rot('head', 14 * a), p.size('lamp', 1 + .45 * a + .06 * tremor(t, .4, .6)), p.move('root', y=.05 * a, x=.010 * tremor(t, .38, .6, 13)), [p.rot('arm' + q, 0, 0, -x * 60 * a) for q, x in (('L', -1), ('R', 1))]))(key(t, (0, 0), (.10, -.15, 'out'), (.40, 1, 'back'), (.6, 1))), follow=FO)


def puff(p, t, u):
    a = key(t, (0, 1), (.05, 1.1), (.16, -1.25, 'in'), (.26, -1.1), (.7, 0, 'ease')); w = max(a, 0); g = max(-a, 0); wings(p, 14 + 20 * w - 10 * g + 26 * np.cos(TAU * 5 * t) * ss(.35, .7, t) * (1 - ss(.62, .7, t)), 74 * a, 14 * w - 12 * g); body(p, 0, .5 * w + .9 * g, .9 * g * (t < .4)); p.rot('body', -26 * w + 18 * g); p.rot('head', 14 * w - 10 * g); p.size('lamp', 1 + .45 * w); p.move('root', y=.05 * w, z=-.10 * bump(t, .14, .6)); [p.rot('arm' + q, 0, 0, -x * 60 * w) for q, x in (('L', -1), ('R', 1))]


f.clip('puff', .7, fn=puff, events=dict(burst=.16), follow=FO)


def dazzled(p, t, u):                                                                                                             # hangs under his lamp like a drunk: eyes wide, arms out, smiling
    a = np.cos(TAU * 3 * u); wings(p, 16 + 30 * a, 18, 20 * np.sin(TAU * 3 * u)); body(p, 0, .55 + .1 * wave(u), -.45); p.rot('body', -16, 0, 7 * wave(u)); p.rot('head', -20, 0, 10 * wave(u, 1, .2)); p.move('root', x=.06 * wave(u), y=.04 * wave(u, 2)); p.size('lamp', 1.18 + .10 * wave(u, 2)); [(p.size('eye' + q, 1.08 + .05 * wave(u, 2)), p.rot('arm' + q, -70, 0, -x * 20)) for q, x in (('L', -1), ('R', 1))]


f.clip('dazzled', 1.2, loop=True, fn=dazzled, follow=FO)
f.clip('chew', .6, loop=True, fn=lambda p, t, u: (fly(p, t, u, 2, 22, 34, .02), body(p, 0, .15 + .75 * max(0, wave(u, 3)), .35), p.rot('head', 8 + 9 * wave(u, 3), 0, 5 * wave(u)), [p.rot('arm' + q, -46 + 10 * wave(u, 3), x * -26) for q, x in (('L', -1), ('R', 1))]), follow=FO)


def die(p, t, u):                                                                                                                 # the lamp goes out with a pop, he unravels: an empty cage and four mittens drop, the sweater sails down after them like leaves
    a = key(t, (0, 0), (.22, 1, 'ease'), (.30, 1.3, 'in'), (.42, 0)); g = ss(.30, .40, t); body(p, 0, .4 + .8 * a, -.5 * a); p.rot('body', -14 * a); k = max(1 - g, .001); j = ss(.32, 1.2, t); d = key(t, (0, 0), (.32, 0), (.60, 1, 'in'), (.70, .86, 'out'), (.80, 1, 'in'), (1.2, 1)); p.size('lamp', max((1 + .7 * a) * k, .001)); p.size('head', k); p.size('torso', k); p.size('shell', .001)
    q = V3(.02, -.205, .10) * d; p.move('shell', q[0], -.07 * g + q[1], .16 * g + q[2]); p.move('cage', *q); p.rot('cage', 74 * d, 0, 24 * d); p.move('torso', 0, -.13 * g + q[1], .16 * g + q[2]); p.move('head', 0, -.26 * g + q[1], .09 * g + q[2])
    for n, x in (('L', -1), ('R', 1)): p.rot('wing' + n, -78 * j, x * 20 * np.sin(TAU * 1.1 * t) * j, x * (30 * a * (1 - j) + 14 * np.sin(TAU * 1.4 * t) * j)); p.move('wing' + n, x=x * .22 * j + .06 * np.sin(TAU * 1.4 * t) * j, y=-.38 * j, z=.05 * j); p.rot('hind' + n, 82 * j, 0, x * 22 * np.sin(TAU * 1.2 * t + 1) * j); p.move('hind' + n, x=x * .10 * j, y=-.32 * j, z=-.18 * j); p.move('arm' + n, x=x * (.16 * d + .05 * a), y=-.265 * d + .10 * bump(t, .28, .5), z=.14 * d); p.rot('arm' + n, 300 * d, 0, x * 60 * d); p.move('leg' + n, x=x * .06 * d, y=-.02 * d + .16 * bump(t, .28, .62), z=.18 * d); p.rot('leg' + n, 84 * d, x * -30 * d)


f.clip('die', 1.2, fn=die, events=dict(burst=.30, land=.60), follow=())
f.hit('lamp', 'sphere', .135, (0, 0, .03), 'weak'); f.hit('head', 'sphere', .22, (0, .05, 0), 'soft'); f.hit('head', 'box', (.52, .24, .14), (0, .30, .03)); f.hit('body', 'sphere', .28, (0, -.08, 0)); f.hit('wingL', 'box', (.74, .50, .14), (-.40, .20, -.03)); f.hit('wingR', 'box', (.74, .50, .14), (.40, .20, -.03)); f.hit('hindL', 'box', (.48, .30, .12), (-.30, -.14, -.03)); f.hit('hindR', 'box', (.48, .30, .12), (.30, -.14, -.03));
f.point('mouth', 'head', (0, .475, .29), model=True); f.point('belly', 'lamp', (0, .27, .22), model=True)
if __name__ == '__main__': f.main()

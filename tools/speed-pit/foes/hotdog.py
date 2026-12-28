"""HOT DOG: a dachshund of six sausages on a string, with a bun for a face, bacon ears, an olive for a nose and mustard down its back. Means well, bites anyway. Cut it across and the front half runs on by itself. Hit: yelps, and the string holds, just."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))                                   # noqa: E401,E702
from foekit import *                                                                                                              # noqa: F401,F403
from foes._f2a import *                                                                                                           # noqa: F401,F403
import numpy as np

f = Foe('hotdog', 'HOT DOG', 'Best in show. Worst in stomach.', floor=2, size=1.2, radius=.30, height=.66, tex=1024, pen=.0040, accent='#ff5a2a', stats=dict(hp=95, speed=5.5), stride=1.2, aim='head', aimLimit=(50, 30), outline=.85, pitch=6)
Y = .295; ZT = [.270, .145, .020, -.105, -.230, -.355, -.480]                                                                     # the ties along the string
f.bone('root', None, (0, 0, 0)); f.bone('body', 'root', (0, Y, ZT[3])); f.bone('l2', 'body', (0, Y, ZT[3])); f.bone('l1', 'l2', (0, Y, ZT[2])); f.bone('l0', 'l1', (0, Y, ZT[1])); f.bone('neck', 'l0', (0, Y + .010, ZT[0])); f.bone('head', 'neck', (0, .430, .375)); f.bone('jaw', 'head', (0, .435, .385)); f.bone('tongue', 'jaw', (0, .440, .50)); f.bone('tongue1', 'tongue', (.012, .435, .615))
f.bone('l3', 'body', (0, Y, ZT[3])); f.bone('l4', 'l3', (0, Y, ZT[4])); f.bone('l5', 'l4', (0, Y, ZT[5])); f.bone('tail', 'l5', (0, Y + .01, ZT[6])); f.bone('tail1', 'tail', (0, Y + .085, ZT[6] - .060))
LEG = dict(F=('l1', np.array([[.058, .262, .085], [.082, .162, .058], [.084, .045, .084]]), (0, 0, -1)), H=('l4', np.array([[.058, .262, -.295], [.082, .168, -.262], [.084, .045, -.300]]), (0, 0, 1)))
for s, S_ in ((-1, 'L'), (1, 'R')):
    f.bone('ear' + S_, 'head', (s * .080, .520, .400)); f.bone('eartip' + S_, 'ear' + S_, (s * .118, .435, .395))
    for k, (b, J, _) in LEG.items(): q = J * (s, 1, 1); f.bone('leg' + k + S_, b, q[0]); f.bone('shin' + k + S_, 'leg' + k + S_, q[1]); f.bone('paw' + k + S_, 'shin' + k + S_, q[2])

# ---- six links, each a little different, tied with kitchen string
rng = np.random.default_rng(8); FAT = [.069, .077, .071, .070, .076, .068]
for k in range(6):
    a, b = ZT[k] - .004, ZT[k + 1] + .004; dy = rng.uniform(-.006, .010); f.add('link%d' % k, pipe([(0, Y, a), (rng.uniform(-.004, .004), Y + dy, (a + b) / 2), (0, Y, b)], [.024, .066, .079, .080, .079, .066, .024], 9, 7, cap='flat').at((0, Y * (1 - FAT[k] / .080), 0), scale=(FAT[k] / .080, FAT[k] / .080, 1)), 'saus', 'l%d' % k, line=.95, contact=.5)
f.add('necklink', pipe([(0, Y, ZT[0] - .004), (0, .350, .315), (0, .440, .400)], [.028, .058, .062, .055], 10, 6), 'saus', 'neck', line=.9, contact=.6)
f.add('string', same([ring((0, Y, z), .0290, .0115, 8, 4, (90, 0, 0)) for z in ZT[1:6]] + [ring((0, Y + .008, ZT[0]), .0290, .0115, 8, 4, (70, 0, 0))] + [ring((0, Y + .008, ZT[6]), .0290, .0115, 8, 4, (90, 0, 0))]), 'string', lambda V: {b: (np.abs(V[:, 2] - z) < .03).astype(float) for b, z in zip(['neck', 'l0', 'l1', 'body', 'l4', 'l5', 'tail'], ZT)}, line=.6, contact=.7)
for k, z in enumerate(ZT[1:6]): f.add('knot%d' % k, merge(*[horn((s * .004, Y + .034, z), (s * .034, Y + .062, z + .010), .009, (0, .008, 0), 4, 3, .6, .4) for s in (-1, 1)]), 'string', ['l0', 'l1', 'body', 'l4', 'l5'][k], line=.5, contact=0)
f.add('tail', pipe([(0, Y, ZT[6] - .004), (0, Y + .050, ZT[6] - .045), (0, Y + .130, ZT[6] - .075), (0, Y + .205, ZT[6] - .070)], [.024, .036, .036, .032, .012], 8, 8), 'saus', Chain(['tail', 'tail1'], (0, Y + .20, ZT[6] - .07)), line=.8)

# ---- mustard, laid on by somebody in a hurry
zz = [(( -1) ** i * .036, Y + .0835 - .010 * (i % 2 == 9), z) for i, z in enumerate(np.linspace(ZT[0] - .035, ZT[6] + .035, 21))]
def on_top(q):                                                                                                                    # noqa: E302
    """Lies on the links: down into the ties, up over the bellies."""
    q = np.array(q, float); k = np.clip(np.searchsorted(-np.array(ZT), -q[:, 2]) - 1, 0, 5); u = (np.array(ZT)[k] - q[:, 2]) / .125; r = np.array(FAT)[k] * np.interp(u, [0, .12, .3, .5, .7, .88, 1], [.40, .74, .98, 1.02, .98, .74, .40]); q[:, 1] = Y + np.sqrt(np.maximum(r * r - q[:, 0] ** 2, .0004)) + .004; return q


mz = on_top(spline(np.array(zz), 45)); f.add('mustard', pipe(mz, [.007] + [.0135] * 8 + [.008], 4, 45, smooth=False), 'mustard', lambda V: (lambda k: {b: ((k == i) if i < 6 else 0 * k).astype(float) for i, b in enumerate(['l0', 'l1', 'l2', 'l3', 'l4', 'l5'])})(np.clip(np.searchsorted(-np.array(ZT), -V[:, 2]) - 1, 0, 5)), line=.6, contact=.6)

# ---- the face is a bun
S = Sculpt(res=.0062, zone='bun', bone='head')
S.add(ell((0, .462, .505), (.108, .078, .172))).add(ell((0, .490, .425), (.096, .062, .080)), .03).keep(plane((0, -1, 0), -.4545), .010, 'crumb')
for s in (-1, 1): S.cut(ell((s * .054, .562, .455), (.050, .050, .050)), .012)
S.cut(cone((0, .545, .52), (0, .515, .64), .010, .006), .014); S.disp(lambda P: .003 * (noise(P, 26, 2, 3) - .5))
f.sculpt('bun', S, tris=640, weights='head')
S = Sculpt(res=.0062, zone='bun', bone='jaw'); S.add(ell((0, .452, .490), (.098, .066, .152))).keep(plane((0, 1, 0), .4405), .010, 'crumb').cut(ell((0, .452, .50), (.060, .022, .115)), .010, 'crumb'); S.disp(lambda P: .003 * (noise(P, 26, 2, 5) - .5))
f.sculpt('bunlow', S, tris=370, weights='jaw')
rim = lambda a, rx, rz, z0: (np.sin(a) * rx, z0 + np.cos(a) * rz)                                                                  # noqa: E731
f.add('fangs', same([horn((x, .462, z), (x * 1.02, .462 - h, z + .006), .0125, (0, 0, .004), 5, 3, .8, .6) for a, h in [(a, .044 if abs(abs(a) - .75) < .2 else .030) for a in np.linspace(-1.75, 1.75, 10)] for x, z in [rim(a, .084, .142, .505)]]), 'fang', 'head', line=.55, contact=0)
f.add('fangslow', same([horn((x, .434, z), (x * 1.02, .434 + h, z + .004), .0115, (0, 0, .004), 5, 3, .8, .6) for a, h in [(a, .040 if abs(abs(a) - .62) < .15 else .026) for a in np.linspace(-1.6, 1.6, 8)] for x, z in [rim(a, .075, .124, .490)]]), 'fang', 'jaw', line=.55, contact=0)
f.add('olive', merge(globe((0, .512, .668), (.036, .032, .034), 10, 7), globe((0, .515, .698), (.012, .011, .010), 6, 4).zoned('pimento')), 'olive', 'head', line=.8, contact=.8)
f.add('tongue', pipe([(0, .438, .42), (0, .446, .53), (.008, .443, .635), (.022, .395, .690), (.026, .330, .688)], [.022, .034, .036, .034, .018], 7, 9, flat=.30, up=(1, 0, 0)), 'ketchup', Chain(['jaw', 'tongue', 'tongue1'], (.026, .33, .69)), wobble=.6, line=.8, contact=.3)
f.add('seeds', same([globe(p_, (.0105, .0045, .0075), 5, 4, d_) for p_, d_ in [((.045, .531, .53), (18, 30, -22)), ((-.030, .540, .555), (20, -40, 14)), ((.012, .536, .585), (26, 10, -6)), ((-.066, .513, .515), (4, 20, 40)), ((.070, .500, .565), (24, 60, -40)), ((-.052, .512, .600), (34, -20, 26))]]), 'crumb', 'head', line=.5, contact=.4)

# ---- wall eyes; the world has two sides and it wants to bite both
f.eye('eyeL', (-.055, .566, .455), .054, 'head', deg=(-3, -17, 0), flat=.92, iris='#ff7a1f', pupil=.40, irisr=.60, lid='#d8923e', lidopen=34, low='#d8923e', lowopen=42, lidtilt=-20, n=12, dens=1.6, glow=.4); clean_eyes(f); fat_lids(f, 1.03)

# ---- bacon ears
f.add('earL', sheet(lambda u, v: np.stack([-.066 - .062 * np.sin(np.minimum(v * 1.5, 1) * np.pi / 2) + .010 * np.sin(v * 11 + u * 1.2) - .012 * v, .532 - .205 * v ** 1.25 + .010 * np.sin(v * 3) - .018 * (u - .5) ** 2, .405 + (u - .5) * (.074 + .026 * v) + .010 * np.sin(v * 9)], 1), 3, 9, .011), 'bacon', Chain(['earL', 'eartipL'], (-.125, .32, .395)), wobble=.6, line=.8, contact=.3); f.mirror('earL')
f.add('collar', ring((0, .345, .300), .070, .0195, 12, 5, (58, 0, 0)), 'onion', 'neck', line=.8, contact=.5)

# ---- cocktail sausages for legs
for k, (b, J, _) in LEG.items():
    q = J * (-1, 1, 1); f.add('thigh%sL' % k, pipe([q[0] + (.012, .012, 0), (q[0] + q[1]) / 2, q[1]], [.036, .047, .044, .026], 8, 5), 'saus', 'leg%sL' % k, line=.85, contact=.4); f.add('calf%sL' % k, pipe([q[1], q[1] * .55 + q[2] * .45, q[2] + (0, -.004, 0)], [.024, .036, .034, .024], 8, 5), 'saus', 'shin%sL' % k, line=.85, contact=.3)
    S = Sculpt(res=.0060, zone='saus', bone='paw%sL' % k); c = q[2] + (0, -.012, .018); S.add(ell(c, (.036, .030, .044)))
    for dx in (-.021, 0, .021): S.add(ell(c + (dx, -.006, .036), (.0150, .020, .021)), .004)
    S.keep(plane((0, -1, 0), 0), .004); f.sculpt('paw%sL' % k, S, tris=130, weights='paw%sL' % k); f.mirror('thigh%sL' % k, 'calf%sL' % k, 'paw%sL' % k)

# ---- colors
f.coat('saus', '#e8502c', shade='#8f1a28', hi='#ffc890', shine=.85, light=.9, dots=.8, grime=0, scuff=0, crease=.6); f.coat('string', '#fff0cc', shade='#b8906a', light=.3, grime=0, scuff=0); f.coat('mustard', '#ffd41c', shade='#e08a10', hi='#fffbd0', shine=.8, light=.4, grime=0, scuff=0, ao=.4)
f.coat('bun', '#f2a848', shade='#b05420', hi='#ffeaa8', shine=.45, light=1., dots=.8, grime=0, scuff=0); f.coat('crumb', '#fff2cc', shade='#e0a060', light=.2, grime=0, scuff=0, dots=.4); f.coat('fang', '#fffdf2', shade='#e8d0c0', shine=.3, light=.2, glow=.4, ao=.3, dots=.3, grime=0, scuff=0); f.coat('olive', '#3a4a2a', shade='#141a1c', hi='#b8d88a', shine=.9, light=.5, grime=0, scuff=0); f.coat('pimento', '#ff3a1a', shade='#c01818', glow=.7, light=0, grime=0, scuff=0)
f.coat('ketchup', '#ee1c24', shade='#9a0c20', hi='#ffb0a0', shine=.9, light=.6, glow=.12, grime=0, scuff=0); f.coat('bacon', '#d8322a', shade='#8a1428', hi='#ffb090', shine=.6, light=.6, grime=0, scuff=0); f.coat('onion', '#f0b04a', shade='#a8581c', hi='#ffecb0', shine=.3, light=.8, grime=0, scuff=0, dots=.9)


@f.under
def cooked(t):
    x, y, z = t.P.T; m = t.at('saus'); g = np.zeros(t.n); up = ss(-.25, .25, t.N[:, 1] + .3)
    d = np.mod(z + .55 * np.abs(x) * np.sign(x) * .9 + .004 * t.noise(18, 2, 4), .0415) - .0208; body = (z < ZT[0] - .01) & (z > ZT[6]) & (y > .20); t.fill(m * body * up * t.line(d, .0052), '#6e1a1c'); t.fill(m * body * up * t.line(d - .0075, .0014), '#ff9a5c'); _ = g
    t.fill(m * ss(.66, .72, t.noise(15, 2, 11)) * .55, '#c8361f')
    b = t.at('bun') * (1 - t.at('crumb')); t.fill(b * ss(.505, .545, y + .010 * t.noise(16, 2, 2)), '#d9822e'); t.fill(b * ss(.452, .440, y) * ss(.40, .388, y + .008 * t.noise(16, 2, 3)), '#d9822e')
    e = t.at('bacon'); s = z - .405 + .010 * np.sin(y * 42) + .006 * t.noise(20, 2, 6); t.fill(e * t.line(np.mod(s, .042) - .021, .0065), '#ffe0c0'); t.fill(e * t.line(np.mod(s + .013, .042) - .021, .0018), '#ffa88c')
    o = t.at('onion'); t.fill(o * ss(.55, .62, t.noise(60, 2, 8)), '#d98a2e'); t.fill(o * ss(.70, .76, t.noise(70, 2, 18)), '#ffdc8a')


@f.over
def print_(t):
    sockets(t, 'bun')
    for k in range(6):                                                                                                            # the wet light on every link
        zc = (ZT[k] + ZT[k + 1]) / 2
        for s in (-1, 1): r = FAT[k]; t.stroke([(s * r * .86, Y + r * .50, zc + .034), (s * r * .90, Y + r * .46, zc), (s * r * .86, Y + r * .50, zc - .026)], .0060, '#ffe6cc', taper=(.4, .6), on='saus', depth=5)
    t.stroke([(0, .447, .46), (0, .452, .55), (.008, .447, .635), (.020, .40, .70), (.026, .345, .70)], .004, '#9a0c20', taper=(.2, .4), on='ketchup', depth=5)
    for s in (-1, 1): t.stroke([(s * .030, .612, .485), (s * .062, .622, .465), (s * .095, .600, .452)], .0, INK) if False else None
    t.stroke([(-.07, .472, .625), (0, .478, .690), (.07, .472, .625)], .0028, '#b05420', on='bun', depth=6)


# ---- the dog's rig
HALF = [False]; PAWS = dict(FL=(0, 0, 0, 0), FR=(0, 0, 0, 0), HL=(0, 0, 0, 0), HR=(0, 0, 0, 0))


def paws(p, F=None):
    """Paws where they are told: x, y, z from their place, pitch. Half a dog balances on two."""
    F = dict(PAWS, **(F or {}))
    if HALF[0]: vanish(p, 'l3'); p.move('body', y=.012, z=-.030).rot('body', -24).rot('l0', 6).rot('neck', 8).rot('head', 8)
    for k, (b, J, pole) in LEG.items():
        if k == 'H' and HALF[0]: continue
        for s, S_ in ((-1, 'L'), (1, 'R')): x, y, z, a = F[k + S_]; p.c[p.sk.i('paw' + k + S_), 0] += a; p.ik('leg' + k + S_, 'shin' + k + S_, 'paw' + k + S_, J[2] * (s, 1, 1) + (x, y + .05 * max(0, np.sin(np.radians(a))), z + (.035 if HALF[0] else 0)), pole)
    return p


def ears(p):
    """In the clips + lifts either ear's near side; here it becomes: + = out and up."""
    for b in ('earL', 'eartipL', 'earR', 'eartipR'): p.c[p.sk.i(b), 2] *= -1
    p._w = None; return p


def dog(name, seconds, fn, **kw):
    def whole(p, t, u): HALF[0] = False; fn(p, t, u); return ears(p)
    def front(p, t, u): HALF[0] = True; fn(p, t, u); HALF[0] = False; return ears(p)                                              # noqa: E306
    f.clip(name, seconds, fn=whole, **kw); f.clip('half_' + name, seconds, fn=front, **kw)


SW = [(['earL', 'eartipL'], 2.6, .28, .8), (['earR', 'eartipR'], 2.6, .28, .8), (['tongue', 'tongue1'], 2.8, .3, .7), (['tail', 'tail1'], 3.4, .3)]
STAND = 'body y-.022; l0 rx-4; neck rx-4; head rx4'


def pant(p, u, n, deep=1.): w = .5 + .5 * wave(u, n); p.rot('jaw', 9 + 9 * w * deep).rot('tongue', 5 * w * deep).rot('tongue1', 8 * w * deep); return p


def idle(p, t, u):
    pant(p.add(STAND), u, 6); p.move('body', y=.004 * wave(u, 6)); p.rot('tail', 0, 0, 26 * wave(u, 4)).rot('tail1', 0, 0, 20 * wave(u, 4, -.12)).rot('l5', 0, 5 * wave(u, 4, .05)).rot('l4', 0, 2 * wave(u, 4, .1)).rot('head', 0, 8 * wave(u, 1), 5 * wave(u, 1, .3)); b = bump(u, .4, .47); p.rot('lidL', 60 * b).rot('lidR', 60 * bump(u, .47, .54)); p.rot('earR', 0, 0, 24 * bump(u, .7, .8)); paws(p)


dog('idle', 1.6, idle, loop=True, follow=SW)
WARP = lambda p, a, b=0.: p.rot('l2', a * .5).rot('l1', a * .8).rot('l0', a * .6).rot('l3', -a * .5).rot('l4', -a * .8).rot('l5', -a * .6)     # noqa: E731  (+: the back arches up, both ends go down)


def gallop(p, t, u):
    """Bunched up, stretched out, bunched up: the string takes it all."""
    a = wave(u, 1, .02); p.move('body', y=-.045 + .030 * wave(u, 2, .10)).rot('body', 7 * wave(u, 1, .27)); WARP(p, 6 + 13 * a); p.rot('neck', -10 - 8 * a).rot('head', 10 - 4 * wave(u, 1, .3)).rot('jaw', 22).rot('tongue1', 0, 20); p.rot('earL', -34 - 16 * a, 0, 30 + 12 * a).rot('earR', -34 - 16 * a, 0, -30 - 12 * a); p.rot('tail', -30, 0, 16 * wave(u, 2)); p.add('lid* rx10'); F = {}
    if HALF[0]:                                                                                                                   # two legs, twice the panic
        for S_, ph in (('L', 0.), ('R', .5)): z, y, on = stride(u, 1.2, .10, .25, ph); F['F' + S_] = (-.010 if S_ == 'R' else .010, y, z, 0 if on else 40)
        p.rot('body', 0, 0, 9 * wave(u)).rot('l2', 0, 24 * wave(u, 1, .2)).move('body', y=.012); return paws(p, F)
    for k, ph in (('FL', 0.), ('FR', .90), ('HL', .50), ('HR', .60)): z, y, on = stride(u, 1.2, .115, .24, ph); F[k] = (0, y, z + (.02 if k[0] == 'F' else -.01), 0 if on else 45 * np.sin(np.pi * min(1, y / .115)))
    paws(p, F)


dog('move', .27, gallop, loop=True, events=[(.01, 'step'), (.14, 'step')], follow=SW)


def rear(p, t, u):
    """The other half. It has no head, which has never stopped it."""
    vanish(p, 'l2'); p.move('body', y=-.02 + .03 * wave(u, 2, .1), z=.10).rot('body', 20 + 5 * wave(u, 2, .2), 0, 12 * wave(u)); p.rot('l5', -16, 14 * wave(u, 1, .3)).rot('tail', -10, 0, 34 * wave(u, 2))
    for s, S_, ph in ((-1, 'L', 0.), (1, 'R', .5)): z, y, on = stride(u, 1.2, .12, .25, ph); J = LEG['H'][1]; p.c[p.sk.i('pawH' + S_), 0] += 0 if on else 40; p.ik('legH' + S_, 'shinH' + S_, 'pawH' + S_, J[2] * (s, 1, 1) + (0, y, z + .10), (0, 0, 1))


f.clip('rear_move', .27, loop=True, fn=rear, events=[(.02, 'step')], follow=SW)


def drop(p, t, u):
    """Lets go of the hook: falls as a string of sausages, lands as a dog."""
    k = float(key(t, (0, 0.), (.28, 1., 'in'))); h = 1.35 * (1 - k); s = 1 - k; q = np.interp(t, [.28, .36, .50, .62, .8], [0, 1, -.25, .08, 0]); p.add(STAND); p.move('body', y=h - .075 * max(q, 0) + .05 * max(-q, 0)).rot('body', 74 * s); WARP(p, -10 * max(q, 0) + 14 * s * np.sin(t * 26)); p.rot('jaw', 24 * (1 - ramp(t, .5, .8)) + 8); p.rot('lidL', -14 * s).rot('lidR', -14 * s)
    if t < .28: vanish(p, 'l3') if HALF[0] else None; [p.rot('leg' + k_ + S_, (40 if k_ == 'F' else -40) * s) for k_ in 'FH' for S_ in 'LR']; return p
    j = bump(t, .5, .64) * .03; paws(p, dict(FL=(-.05 * max(q, 0), j, .05 * max(q, 0), 0), FR=(.05 * max(q, 0), j, .05 * max(q, 0), 0), HL=(-.05 * max(q, 0), j, -.05 * max(q, 0), 0), HR=(.05 * max(q, 0), j, -.05 * max(q, 0), 0)))


dog('spawn', .85, drop, events=dict(land=.29), follow=SW)


def yelp(p, t, u): q = bump(t, -.04, .25) * (t > 0) ; p.add(STAND); p.move('body', y=.015 * q, z=-.05 * q); WARP(p, 14 * q); p.rot('neck', -20 * q).rot('head', -16 * q, 0, 12 * q).rot('jaw', 9 + 22 * q); p.add('lid* rx-20; low* rx-14; eye* s1.12; earL rz70; earR rz-70; tail rx50', q); paws(p)


f.clip('hurt', .25, fn=lambda p, t, u: (yelp(p, t, u), ears(p)), follow=SW)


def skid(p, t, u):
    """After the bite: legs in four directions, birds in the head."""
    p.add('body y-.085; jaw rx16; lidL rx-8; lidR rx26; tongue1 ry30 rx10').rot('neck', 8 + 6 * wave(u), 12 * wave(u, 1, .25), 0).rot('head', 4, 0, 16 * wave(u, 1, .1)).rot('body', 0, 0, 5 * wave(u, 1, .4)); p.rot('l1', 0, 7 * wave(u, 1, .1)).rot('l0', 0, 9 * wave(u, 1, .2)).rot('l4', 0, 7 * wave(u, 1, .5)).rot('l5', 0, 9 * wave(u, 1, .6))
    for S_, a in (('L', 0), ('R', .45)): p.rot('eye' + S_, 28 * wave(u, 2, a), 28 * wave(u, 2, a + .25))
    p.rot('tail', 40, 0, 10 * wave(u, 2)); paws(p, dict(FL=(-.085, 0, .07, 0), FR=(.085, 0, .05, 0), HL=(-.085, 0, -.05, 0), HR=(.085, 0, -.07, 0)))


dog('stun', 1.2, skid, loop=True, follow=SW)


def sit(p, t, u):
    """Sits, wags, barks twice: throw it again."""
    k = ramp(t, 0, .18) * ramp(t, 1.3, 1.08); b = bump(t, .30, .46) + bump(t, .58, .74); p.add(STAND); p.rot('tail', -14 * k, 0, 40 * k * np.sin(t * TAU * 5)).rot('tail1', 0, 0, 30 * k * np.sin(t * TAU * 5 - .6)); pant(p, u, 8, 1 - .5 * k)
    if HALF[0]: p.rot('body', -8 * k - 6 * b).rot('jaw', 22 * b).rot('head', -12 * b).rot('l2', 0, 26 * k * np.sin(t * TAU * 5)); return paws(p)
    p.rot('body', -27 * k).move('body', y=-.035 * k + .02 * b).rot('l3', -8 * k).rot('l4', -6 * k).rot('l5', 18 * k, 8 * k * np.sin(t * TAU * 5)).rot('l0', 10 * k).rot('neck', 12 * k - 8 * b).rot('head', 8 * k - 14 * b).rot('jaw', 24 * b); p.rot('earL', 0, 0, 30 * b).rot('earR', 0, 0, -30 * b); paws(p, dict(FL=(0, .02 * b, -.055 * k, 0), FR=(0, .02 * b, -.055 * k, 0), HL=(-.03 * k, 0, .055 * k, 0), HR=(.03 * k, 0, .055 * k, 0)))


dog('taunt', 1.3, sit, follow=SW)


def unstrung(p, t, u):
    """Goes stiff, tips over, and is a string of sausages again."""
    a = ramp(t, 0, .10) * ramp(t, .42, .30); c = float(key(t, (.16, 0.), (.46, 1., 'in'))); z = ramp(t, .44, .85); p.add(STAND, 1 - c); p.add('tail rx40; earL rz80; earR rz-80; lid* rx-20', a); WARP(p, -6 * a); p.rot('body', 0, 0, -88 * c - 4 * bump(t, .46, .6)).move('body', y=-.205 * c + .05 * bump(t, .1, .4)); p.add('lidL rx60; lidR rx60; jaw rx22; tongue rz10; tongue1 rx-20', ramp(t, .40, .6))
    for n, (b, g) in enumerate([('l2', 26), ('l1', -44), ('l0', 40), ('neck', -34), ('l3', -26), ('l4', 46), ('l5', -44), ('tail', 30)]): p.rot(b, 0 + g * z * .9, 0, 0)
    for k_ in 'FH':
        for S_, s in (('L', -1), ('R', 1)): p.rot('leg' + k_ + S_, (-24 if k_ == 'F' else 24) * a + (18 if S_ == 'L' else -12) * z, 0, -s * 24 * a + s * 14 * z)
    if HALF[0]: vanish(p, 'l3')


dog('die', 1.2, unstrung, events=dict(land=.46), follow=SW[:3])


# ---- the bite
def windup(p, t, u):
    """Chest on the floor, stern in the air, ears out like handlebars, bun wide open."""
    k = float(key(t, (.0, 0.), (.24, 1., 'back'))); tr = np.sin(t * 58) * ramp(t, .28, .34) * ramp(t, .5, .43); p.add(STAND, 1 - k); HB = -.010 if HALF[0] else 0
    p.move('body', y=(-.030 + HB) * k, z=-.075 * k).rot('body', (24 if not HALF[0] else 10) * k, 0, 2 * tr); p.rot('l3', 10 * k).rot('l4', 16 * k).rot('l5', 26 * k).rot('l1', -8 * k).rot('l0', -16 * k).rot('neck', -14 * k).rot('head', -14 * k, 0, 3 * tr).rot('jaw', 9 + 35 * k); p.rot('earL', 0, 0, 92 * k + 8 * tr).rot('eartipL', 0, 0, 20 * k).rot('earR', 0, 0, -92 * k - 8 * tr).rot('eartipR', 0, 0, -20 * k); p.add('lid* rx-8; tail rx34 s1.15; tongue1 rx-30', k)
    paws(p, dict(FL=(-.045 * k, 0, .03 * k, 0), FR=(.045 * k, 0, .03 * k, 0), HL=(-.02 * k, 0, -.06 * k, 0), HR=(.02 * k, 0, -.06 * k, 0)))


dog('tell_bite', .5, windup, follow=[SW[2]])


def bite(p, t, u):
    """The code flies the arc; here it only stretches, snaps, and arrives on its chin."""
    g = ramp(t, .09, 0); s = ramp(t, 0, .09) * ramp(t, .44, .34); sn = ramp(t, .15, .20); L_ = bump(t, .34, .62); e = ramp(t, .36, .72)
    if g > 0: windup(p, .5, 1.); p.D = [None] * len(p.D); p.c[:, 3:6] *= g; p.c[:, :3] *= g; p.c[:, 6:] = 1; vanish(p, 'l3') if HALF[0] else None
    p.move('body', y=-.022 * (1 - g) - .055 * L_).rot('body', -10 * s + 12 * L_); WARP(p, -9 * s + 12 * L_); p.rot('neck', 6 * s).rot('jaw', 40 * s * (1 - sn) - 2 * sn * s + 9 * e).rot('head', -12 * s * (1 - sn) + 10 * bump(t, .15, .30)).squash('head', 1 - .06 * bump(t, .16, .26)); p.rot('earL', -60 * s, 0, 50 * s + 40 * L_).rot('earR', -60 * s, 0, -50 * s - 40 * L_).rot('tail', -40 * s); p.add('lid* rx16; lowL rx10; lowR rx10', bump(t, .13, .36)); a = s * (1 - .0)
    paws(p, dict(FL=(-.02 * L_, .10 * a, .13 * a + .05 * L_, 30 * a), FR=(.02 * L_, .11 * a, .10 * a + .06 * L_, 30 * a), HL=(-.02 * L_, .09 * a, -.15 * a - .03 * L_, 60 * a), HR=(.02 * L_, .07 * a, -.17 * a - .04 * L_, 60 * a)))


dog('do_bite', .72, bite, events=dict(step=.03, strike=.18, land=.40), follow=SW)

f.hit('head', 'sphere', .13, (0, .050, .11), 'weak'); f.hit('l1', 'box', (.20, .20, .26), (0, 0, .06)); f.hit('l3', 'box', (.19, .19, .27), (0, 0, -.01)); f.hit('l4', 'box', (.24, .30, .28), (0, -.06, -.08)); f.hit('neck', 'sphere', .085, (0, .06, .04)); f.hit('legFL', 'box', (.12, .24, .16), (0, -.12, 0)); f.hit('legFR', 'box', (.12, .24, .16), (0, -.12, 0))
f.point('mouth', 'jaw', (0, .45, .62), model=True); f.point('back', 'body', (0, .39, -.10), model=True)

if __name__ == '__main__': f.main()

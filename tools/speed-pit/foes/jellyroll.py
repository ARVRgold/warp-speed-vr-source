"""JELLY ROLL: a jellyfish that never left the roller disco. The bell is her head, the skirt has a petticoat, four stockinged legs end in roller skates. Dark she is a dress with a face, on the beat she is a lamp:
a second, glowing skin sits inside the first one (bones lit and litsk) and comes out when it shocks. Skins: a pink, b cyan, c lime. Origin in the middle of the body."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))                                                    # noqa: E401,E702
from _f5 import *                                                                                                                 # noqa: F401,F403

f = Foe('jellyroll', 'JELLY ROLL', 'Shocking on the dance floor.', floor=FLOOR, size=1.4, radius=.62, height=1.4, tex=1024, pen=.0052, accent='#ff5ad0', stats=dict(hp=70, speed=.8), stride=.8, aim='body', aimLimit=(50, 15), outline=.8, pitch=6, ground=False)
f.bone('root', None, (0, 0, 0)); f.bone('body', 'root', (0, .30, 0)); f.bone('lit', 'body', (0, .36, 0)); f.bone('bow', 'body', (0, .600, -.02)); f.bone('bowL', 'bow', (-.03, .615, -.02)); f.bone('bowR', 'bow', (.03, .615, -.02)); f.bone('skirt', 'body', (0, .215, 0)); f.bone('litsk', 'skirt', (0, .215, 0)); f.bone('pet', 'skirt', (0, .180, 0)); f.bone('bolts', 'body', (0, .05, 0)); f.bone('lips', 'body', (0, .245, .335))
AN = [(-1, 1), (1, 1), (-1, -1), (1, -1)]; HIPS = [V3(x * .105, .13, z * .100) for x, z in AN]
for i, h in enumerate(HIPS): f.bone('leg%d' % i, 'body', h); f.bone('shin%d' % i, 'leg%d' % i, h + (0, -.33, 0)); f.bone('foot%d' % i, 'shin%d' % i, h + (0, -.655, 0))

PROF = [(0, .185), (.285, .175), (.338, .200), (.352, .270), (.335, .370), (.288, .462), (.205, .540), (.100, .590), (0, .603)]
grow = lambda d: [(max(r + d * (r > 0) * min(1, r * 4), 0), y + d * ((y - .30) / .30)) for r, y in PROF]                            # noqa: E731
f.add('bell', turned(PROF, 20, edge=99), 'bell', 'body', line=1., dens=1.3); f.add('glowbell', turned(grow(.014), 20, edge=99), 'lit', 'lit', line=.9, contact=0, dens=1.0)


def cloth(r0, r1, y0, y1, waves, amp, ph=0., sag=0.):                                                                             # a skirt: flares out in a curve and falls in waves
    def g(u, v): a = TAU * u; k = v ** .8; w = np.sin(a * waves + ph) * v ** 1.3; r = r0 + (r1 - r0) * k + amp * w; return np.stack([r * np.sin(a), y0 + (y1 - y0) * v ** 1.35 + amp * .5 * np.cos(a * waves + ph) * v - sag * v, r * np.cos(a)], 1)
    return g


SK = cloth(.292, .600, .222, -.005, 9, .040); wob = lambda y0, y1, k: (lambda V: k * ss(y0, y1, V[:, 1]))                           # noqa: E731
f.add('skirt', sheet(SK, 36, 3, .014, close_u=True, zones=('skirt', 'lining')), 'skirt', 'skirt', line=.9, contact=.5, wobble=wob(.2, 0, .45))
def fat(u, v): p = SK(u, v); return p + np.stack([p[:, 0], 0 * u, p[:, 2]], 1) * .012 + np.array([0, .012, 0])                      # noqa: E302,E704
f.add('glowskirt', sheet(fat, 36, 2, .040, close_u=True), 'lit', 'litsk', line=.8, contact=0, dens=.8, wobble=wob(.2, 0, .45))
U = np.arange(36) / 36.; f.add('hem', pipe(SK(U, np.ones(36)), .014, 3, 36, closed=True, smooth=False), 'neon', 'skirt', line=.4, contact=.3, wobble=.45)
f.add('pet0', sheet(cloth(.200, .520, .170, -.070, 9, .040, 1.), 36, 2, .012, close_u=True), 'pet', 'pet', line=.7, contact=.5, wobble=wob(.15, -.05, .5)); f.add('pet1', sheet(cloth(.140, .395, .150, -.120, 7, .040, 2.), 28, 2, .012, close_u=True), 'pet2', 'pet', line=.7, contact=.5, wobble=wob(.15, -.1, .5))
f.add('belt', ring((0, .212, 0), .316, .022, 18, 5, sq=.6), 'belt', 'body', line=.7, contact=.5)

# face: long lashes, a beauty mark, a small mouth that whistles along
f.eye('eyeL', (-.130, .368, .262), .098, 'body', deg=(-8, -25, 0), iris='#3ad8ff', pupil=.46, irisr=.70, white='#ffffff', lid='#ffd23a', lidopen=20, lidtilt=8, glow=.45, n=13, dens=1.4)
for n in ('eyeL', 'lidL'): f.get(n).contact = 0
LA = rot((-8, -25, 0)); f.add('lashL', merge(*[horn(V3(-.130, .368, .262) + LA @ (.100 * np.sin(a), .074 * np.cos(a) - .014, .058), V3(-.130, .368, .262) + LA @ (.158 * np.sin(a), .130 * np.cos(a) - .004, .095), .011, (0, .010, 0), 4, 3) for a in np.radians([-72, -44, -16])]), 'ink', 'lidL', line=.3, contact=0); f.mirror('lashL')
f.add('lips', merge(ring((0, .245, .345), .026, .0135, 11, 5, (90, 0, 0)), globe((0, .245, .338), (.020, .020, .008), 8, 4).zoned('ink')), 'lipstick', 'lips', line=.5, contact=.3, dens=1.4)
BO = [(0, .022), (.085, .100), (.165, .105), (.180, .030), (.170, -.055), (.090, -.050), (0, -.022)]
f.add('bowL', plate([(-x, y) for x, y in BO], .040, .014, at=(-.012, .628, -.02), deg=(-8, 14, 0), dome=.012), 'bow', 'bowL', line=.8, contact=.4); f.mirror('bowL'); f.add('knot', rounded((.060, .062, .062), .018, at=(0, .626, -.015)), 'belt', 'bow', line=.7, contact=.4)

# legs in striped stockings, skates
h = HIPS[0]; f.add('leg', pipe([h + (0, .02, 0), h + (0, -.16, 0), h + (0, -.33, 0), h + (0, -.50, 0), h + (0, -.63, 0)], [.046, .043, .036, .034, .032], 7, 9, cap='flat'), 'sock', Chain(['leg0', 'shin0', 'foot0'], tuple(h + (0, -.70, 0)), .8), line=.7, contact=.4)
for i in (1, 2, 3): f.again('leg', 'leg_%d' % i, Chain(['leg%d' % i, 'shin%d' % i, 'foot%d' % i], tuple(HIPS[i] + (0, -.70, 0)), .8), pos=tuple(HIPS[i] - HIPS[0]))
f0 = HIPS[0] + (0, -.655, 0)
boot = merge(pipe([f0 + (0, .070, -.012), f0 + (0, .010, -.012), f0 + (0, -.018, .010)], [.046, .043, .050], 8, 4).zoned('boot'), pipe([f0 + (0, -.012, -.030), f0 + (0, -.016, .050), f0 + (0, -.022, .092)], [.040, .038, .026], 7, 4, flat=1.1).zoned('boot'), rounded((.070, .016, .170), .005, at=f0 + (0, -.052, .030)).zoned('steel'), rounded((.030, .030, .024), .006, at=f0 + (0, -.040, .122)).zoned('bow'))
wheel = lambda x, z: turned([(0, -.014), (.022, -.014), (.029, -.009), (.029, .009), (.022, .014), (0, .014)], 9, at=f0 + (x, -.080, z), axis=(1, 0, 0))      # noqa: E731
f.add('skate', boot, 'boot', 'foot0', line=.7, contact=.4, dens=1.1); f.add('wheels', same([wheel(x, z) for x in (-.030, .030) for z in (-.030, .090)]), 'neon', 'foot0', line=.5, contact=.3)
for i in (1, 2, 3): h = HIPS[i] + (0, -.655, 0); f.again('skate', 'skate%d' % i, 'foot%d' % i, pos=tuple(h - f0)); f.again('wheels', 'wheels%d' % i, 'foot%d' % i, pos=tuple(h - f0))

# what stands around her when she shocks
Z_ = [(0, .030), (.090, .055), (.075, .012), (.200, .020), (.110, -.045), (.120, -.008), (.0, -.030)]
f.add('bolts', same([plate([(x * 1.25 + .60, y * 1.25) for x, y in Z_], .016, .005, at=(0, .10 + .10 * (-1) ** i, 0), deg=(0, y - 90, 14 * (-1) ** i)) for i, y in enumerate((52, 92, 135, 180, 225, 268, 308))]), 'bolt', 'bolts', line=.6, contact=0, dens=.8)

ghost(f, 'glowbell', 'glowskirt', 'bolts')
NEON = dict(glow=1., ao=0, crease=0, grime=0, scuff=0, light=.4, dots=.4, solid=0)
f.coat('bell', '#a02ad8', shade='#3a1290', hi='#ff8af0', rim='#ff4ad0', grime=0, scuff=0, shine=.30, glow=.35); f.coat('lit', '#ff5ad8', shade='#ff9ae8', hi='#ffffff', line=.7, **{**NEON, 'dots': .9, 'solid': .3, 'light': 1.}); f.coat('skirt', '#ff3ab8', shade='#7a14a0', hi='#ffb0ea', rim='#ff7aff', grime=0, scuff=0, glow=.35, shine=.10); f.coat('lining', '#c81a9a', shade='#5a0f8a', grime=0, scuff=0, glow=.2)
f.coat('neon', '#fff27a', shade='#ffb84a', **NEON, line=.4); f.coat('pet', '#fff0ff', shade='#c89aff', hi='#ffffff', grime=0, scuff=0, glow=.45, ao=.6); f.coat('pet2', '#ffc0f0', shade='#a070ff', grime=0, scuff=0, glow=.35, ao=.6); f.coat('belt', '#ffe23a', shade='#ff8a2a', hi='#ffffff', shine=.4, grime=0, scuff=0, glow=.3); f.coat('ink', '#1a0830', shade='#120620', grime=0); f.coat('lipstick', '#ff2a6a', shade='#a00a5a', shine=.6, grime=0, scuff=0, glow=.3)
f.coat('bow', '#ffe23a', shade='#ff7a3a', hi='#fffad0', shine=.15, grime=0, scuff=0, glow=.3); f.coat('sock', '#ffffff', shade='#b08aff', grime=0, scuff=0, glow=.25); f.coat('boot', '#fff4e8', shade='#c89ad8', grime=0, scuff=0, shine=.3, glow=.2); f.coat('steel', '#dfe8ff', shade='#5a629a', shine=.7, grime=0); f.coat('bolt', '#fffbb0', shade='#ffe04a', **NEON, line=.6)


@f.under
def pattern(t):
    P = t.P; a = np.arctan2(P[:, 0], P[:, 2]); r = np.hypot(P[:, 0], P[:, 2]); v = f.variant; dot, stripe = {'b': ('#7afcff', '#2a6aff'), 'c': ('#e8ff5a', '#1fb86a')}.get(v, ('#ffd0f6', '#ff2a9a'))
    s = t.at('skirt')                                                                                                            # polka dots in two rows
    for k, (rr, n) in enumerate(((.385, 14), (.505, 18))): d = (a / TAU * n + .5 * k) % 1 - .5; t.fill(s * t.edge(np.hypot(d * TAU / n * rr, (r - rr) * 1.1) - (.026 + .008 * k)), dot)
    t.fill(t.at('sock') * t.bands(P[:, 1], .062, .5), stripe)
    b = t.at('bell'); g = np.abs(((a / TAU * 12) % 1) - .5) * TAU / 12 * r; t.fill(b * (P[:, 1] > .43) * t.edge(g - .007), dot); t.fill(b * t.edge(np.hypot(P[:, 0], P[:, 2]) - .075) * (P[:, 1] > .4), dot)
    for sx in (-1, 1): t.fill(b * t.edge(np.linalg.norm((P - V3(sx * .205, .275, .275)) * (1, 1.3, 1), axis=1) - .040), '#ff4a9a')
    l = t.at('lit'); up = P[:, 1] > .222; t.fill(l * up * t.edge(np.abs(((a / TAU * 12) % 1) - .5) * TAU / 12 * r - .010), '#ffffff'); t.fill(l * (~up) * t.edge(np.abs(((a / TAU * 9 + .25) % 1) - .5) * TAU / 9 * r - .013), '#ffffff')
    k = t.at('boot'); [t.fill(k * t.edge(np.abs(P[:, 1] - f0[1] - .040 + .02 * j) - .005) * (P[:, 2] > f0[2] + .01), stripe) for j in range(3)]


@f.over
def ink(t):
    t.fill(t.at('bell') * t.edge(np.linalg.norm(t.P - V3(.075, .272, .335), axis=1) - .009), '#1a0830')
    for sx in (-1, 1): t.stroke([(sx * .070, .470, .240), (sx * .130, .492, .200), (sx * .190, .465, .180)], .0055, '#1a0830', on='bell')


def tint(g, bell, lit, skirt, bow): recolor(g, 'bell', *bell); recolor(g, 'lit', *lit); recolor(g, 'skirt', *skirt); recolor(g, 'lining', skirt[1], bell[1]); recolor(g, 'bow belt', *bow)


@f.skin('b')
def cyan(g): tint(g, ('#2a5af0', '#1a1a90', '#8ae8ff'), ('#2ae8ff', '#8affff', '#ffffff'), ('#14b8e8', '#1a3ab0', '#c0ffff'), ('#ff5ab8', '#b01a9a', '#ffd8f0')); recolor(g, 'pet2', '#b8f0ff', '#6a8aff')
@f.skin('c')                                                                                                                      # noqa: E302
def lime(g): tint(g, ('#12a070', '#0a3a6a', '#b0ffb0'), ('#a8ff2a', '#dcff8a', '#ffffff'), ('#6ad82a', '#0f7a6a', '#f0ffb0'), ('#ff8a2a', '#c02a4a', '#ffe8a0')); recolor(g, 'pet2', '#e0ffb8', '#5ac8a0')


# ---- moves
FO = [(['bowL', 'bowR'], 4.5, .25, .8), (['shin0', 'shin1', 'shin2', 'shin3'], 1.6, .4, .45), (['foot0', 'foot1', 'foot2', 'foot3'], 2.6, .35, .5)]


def light(p, k, zap=0., neon=1.): p.size('lit', .86 + .14 * np.clip(k, 0, 1.4)); s = max(k, .02); p.size('litsk', *(max(.10, min(1, k * 1.0 + .10)),) * 3) if k < .95 else p.size('litsk', 1.); p.size('bolts', max(zap, .01)); return p


def pulse(p, c):
    """c = 1 closed (narrow, tall: she pushes the water out), 0 open."""
    p.size('body', 1 - .10 * c, 1 + .12 * c, 1 - .10 * c); p.size('skirt', 1 - .30 * c, 1 + .30 * c, 1 - .30 * c); p.size('pet', 1 - .10 * c, 1 + .12 * c, 1 - .10 * c); return p


def legs(p, u, a=16, n=1, spread=0.):
    for i, (x, z) in enumerate(AN): ph = .25 * [0, 2, 3, 1][i]; p.rot('leg%d' % i, a * wave(u, n, ph) - z * spread, 0, x * spread + .4 * a * wave(u, n, ph + .25)); p.rot('shin%d' % i, a * 1.1 * wave(u, n, ph - .18)); p.rot('foot%d' % i, a * .7 * wave(u, n, ph - .3))
    return p


def beat(u): return max(0., np.sin(TAU * u)) ** 1.4 if u % 1 < .5 else 0.
def drift(p, t, u, lit=0., k=1.):                                                                                                 # noqa: E302
    c = key(u, (0, 0), (.22, 1, 'ease'), (.62, -.12), (1, 0)); light(p, lit); pulse(p, c * k); p.move('root', y=key(u, (0, -.03), (.34, .05), (1, -.03)) * k); p.rot('body', 4 * wave(u, 1), 0, 7 * wave(u, 1, .25)); legs(p, u, 15 * k, 1, 6 - 12 * c * k); blink(p, u, a=.70, b=.80, deg=52); p.rot('bow', 6 * wave(u, 1, .2))


f.clip('idle', 2.4, loop=True, fn=drift, follow=FO); also(f, drift='idle', move='idle')


def glow(p, t, u):
    k = key(t, (0, 0), (.18, -.25, 'out'), (.34, -.35), (.45, 1.15, 'back'), (.5, 1)); light(p, max(k, 0), key(t, (.38, 0), (.45, 1.25, 'out'), (.5, 1.05))); pulse(p, key(t, (0, 0), (.30, 1.25, 'out'), (.36, 1.3), (.45, -.75, 'out'), (.5, -.6))); legs(p, 0, 0, 1, key(t, (0, 6), (.32, -14), (.45, 38, 'out'), (.5, 34))); [p.rot(n, key(t, (0, 0), (.3, 50), (.42, -26, 'out'))) for n in ('lidL', 'lidR')]; p.rot('bowL', 0, 0, -30 * max(k, 0)); p.rot('bowR', 0, 0, 30 * max(k, 0)); p.move('root', y=key(t, (0, -.03), (.3, -.09), (.45, .05)))


f.clip('glow', .5, fn=glow, events=dict(shock=.45))


def bright(p, t, u):                                                                                                              # stays lit: every other frame the bolts jump
    j = int(round(t * FPS)) % 4; light(p, 1 + .10 * wave(u, 4), [1.05, .86, 1.12, .92][j]); p.rot('bolts', [0, 12, -8, 5][j], [0, 9, -7, 4][j]); pulse(p, -.6 + .12 * wave(u, 4)); legs(p, u, 5, 4, 34); [p.rot(n, -26) for n in ('lidL', 'lidR')]; p.rot('bowL', 0, 0, -30); p.rot('bowR', 0, 0, 30); p.move('root', y=.05 * np.cos(TAU * u), x=.006 * wave(u, 6))


FPS = 20
f.clip('bright', .8, loop=True, fn=bright)
f.clip('dark', 2.4, loop=True, fn=lambda p, t, u: (drift(p, t, u, 0, .55), p.size('skirt', .86, 1.10, .86), [p.rot(n, 40) for n in ('lidL', 'lidR')], p.rot('bowL', 0, 0, 24), p.rot('bowR', 0, 0, -24)), follow=FO)


def pop(p, t, u):                                                                                                                 # burst: she becomes a flash, the dress stays behind and sinks
    k = key(t, (0, 0), (.10, 1.3, 'out'), (.20, 1.7), (.26, 0, 'in')); light(p, min(k, 1.4), key(t, (0, 0), (.10, 1.6, 'out'), (.24, 2.2), (.30, 0))); e = ramp(t, .22, .7); p.size('root', key(t, (0, 1), (.10, 1.25, 'out'), (.2, 1.38), (.30, .80, 'out'), (.8, .72))); pulse(p, -1.0 * bump(t, 0, .3) + 1.2 * e); p.size('body', 1 + .2 * e, 1 - .55 * e, 1 + .2 * e); p.rot('root', 34 * e, 50 * e, 24 * e); p.move('root', y=-.28 * e); legs(p, t, 40 * (1 - e), 3, 40 * (1 - e)); [p.rot(n, -26 + 90 * e) for n in ('lidL', 'lidR')]


f.clip('pop', .8, fn=pop, events=dict(burst=.20), follow=FO); also(f, die='pop')
f.clip('spawn', 1.0, fn=lambda p, t, u: (light(p, 1 - ramp(t, .5, .9), bump(t, .2, .55)), pulse(p, key(t, (0, 1.2), (.40, -.5, 'back'), (1., 0))), p.size('root', key(t, (0, .06), (.38, 1.08, 'out'), (1, 1))), p.move('root', y=key(t, (0, -.5), (.45, .06, 'out'), (1, -.03))), p.rot('root', 0, key(t, (0, -540), (.7, 0, 'out'))), legs(p, t, 20, 1, 6 + 26 * bump(t, .1, .9))), events=dict(open=.34), follow=FO)
f.clip('hurt', .25, fn=lambda p, t, u: (light(p, 0), pulse(p, 1.1 * hit(u)), p.rot('body', -18 * hit(u), 0, 20 * hit(u)), legs(p, 0, 0, 1, 6 + 24 * hit(u)), [p.rot(n, -26 * hit(u)) for n in ('lidL', 'lidR')], p.move('root', y=-.03)), follow=FO)
f.clip('stun', 1.6, loop=True, fn=lambda p, t, u: (light(p, .0), pulse(p, .25 * wave(u, 2)), p.rot('body', 14 * wave(u, 1), 0, 20 * wave(u, 1, .25)), spin_eyes(p, u, 22), [p.rot(n, 16) for n in ('lidL', 'lidR')], legs(p, u, 26, 2, 10)), follow=FO)
def taunt(p, t, u):                                                                                                               # noqa: E302  a pirouette with the skirt out flat, then a wink
    b = bump(u, .05, .80); light(p, 0); pulse(p, -.9 * b); p.rot('root', 0, 720 * ramp(t, .10, 1.05)); legs(p, u, 8, 2, 6 + 30 * b); p.move('root', y=-.03 + .14 * b); p.rot('lidL', 70 * bump(u, .78, 1)); p.rot('body', 0, 0, -12 * bump(u, .74, 1)); p.size('lips', 1 + .5 * bump(u, .74, 1))


f.clip('taunt', 1.5, fn=taunt, follow=FO)
f.hit('body', 'sphere', .37, (0, .06, 0)); f.hit('skirt', 'box', (1.16, .40, 1.16), (0, -.14, 0)); f.hit('leg0', 'capsule', (.15, .90), (0, -.42, 0)); f.hit('leg1', 'capsule', (.15, .90), (0, -.42, 0)); f.hit('leg2', 'capsule', (.15, .90), (0, -.42, 0)); f.hit('leg3', 'capsule', (.15, .90), (0, -.42, 0))
f.point('mouth', 'lips', (0, .245, .37), model=True)

if __name__ == '__main__': f.main()

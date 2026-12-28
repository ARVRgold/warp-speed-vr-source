"""SPELLING BEE: a schoolmistress of a bee with a wizard's hat, reading glasses, a wand and a stinger that is a pen nib. She gets every spell wrong and is proud of all of them. Red star on the wand = hit it. Origin at the tip of the nib."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))                                                    # noqa: E401,E702
from _f8 import *                                                                                                                 # noqa: F401,F403

f = Foe('spellingbee', 'SPELLING BEE', 'She knows ten thousand spells. None of them on purpose.', floor=FLOOR, size=.8, radius=.36, height=.98, tex=1024, pen=.0046, accent='#ff4fd0', stats=dict(hp=70, speed=3.4), stride=.0, aim='head', aimLimit=(50, 30), outline=.8, pitch=6, ground=False)
f.bone('root', None, (0, 0, 0)); f.bone('body', 'root', (0, .40, 0)); f.bone('abd1', 'body', (0, .33, -.03)); f.bone('abd2', 'abd1', (0, .19, -.045)); f.bone('nib', 'abd2', (0, .085, -.01)); f.bone('head', 'body', (0, .46, .02)); f.bone('jaw', 'head', (0, .475, .10)); f.bone('hat0', 'head', (0, .665, -.01)); f.bone('hat1', 'hat0', (0, .775, -.03)); f.bone('hat2', 'hat1', (.0, .875, -.065)); f.bone('star', 'hat2', (.0, .955, -.125))
SL, EL, HL = V3(-.125, .375, .03), V3(-.225, .305, .05), V3(-.255, .255, .165)
for s, q in ((-1, 'L'), (1, 'R')):
    m = V3(-s, 1, 1); f.bone('wing' + q, 'body', (s * .07, .42, -.105)); f.bone('wtip' + q, 'wing' + q, (s * .30, .56, -.15)); f.bone('arm' + q, 'body', SL * m); f.bone('fore' + q, 'arm' + q, EL * m); f.bone('hand' + q, 'fore' + q, HL * m); f.bone('leg' + q, 'abd1', (s * .075, .245, .055)); f.bone('foot' + q, 'leg' + q, (s * .085, .165, .075)); f.bone('ant' + q, 'head', (s * .06, .645, .11)); f.bone('brow' + q, 'head', (s * .075, .632, .165))
f.bone('wand', 'handR', HL * (-1, 1, 1)); f.bone('book', 'handL', HL); f.bone('page', 'book', HL + (0, .02, 0))

S = Sculpt(res=.0066, zone='fuzz', bone='head'); S.add(ell((0, .545, .02), (.165, .140, .150))).pair(ell((-.090, .500, .095), (.062, .052, .060)), .03, 'fuzz', 'head').add(ell((0, .465, .115), (.060, .034, .050)), .02, 'fuzz', 'jaw').cut(ell((0, .487, .172), (.066, .016, .060), (0, 0, 0)), .006, 'maw')
S.add(ell((0, .385, -.005), (.135, .085, .115)), .02, 'ruff', 'body'); f.sculpt('head', S, tris=1040, weights=Soft(.03), dens=1.1)
A = Sculpt(res=.0066, zone='abd', bone='abd1'); A.add(ell((0, .285, -.03), (.142, .110, .132))).add(ell((0, .195, -.045), (.112, .095, .105)), .05, 'abd', 'abd2').add(cone((0, .14, -.035), (0, .085, -.012), .062, .024), .03, 'abd', 'abd2'); f.sculpt('abd', A, tris=540, weights=Soft(.05))
f.add('nib', merge(turned([(0, .062), (.021, .062), (.024, .072), (.023, .100), (0, .100)], 9, at=(0, 0, -.012), zones=['dark'] * 4).zoned('gold'), solid(horn((0, .070, -.012), (0, .000, .006), .0235, n=6, rows=5, flat=.45, power=.6))), 'gold', 'nib', line=.8, contact=.4)
f.eye('eyeL', (-.066, .562, .118), .060, 'head', deg=(-2, -9, 0), iris='#7a2ae0', pupil=.44, irisr=.62, white='#fffbf0', lid='#e08a1a', lidopen=34, lidtilt=-6, low='#e08a1a', lowopen=44, glow=.95, dens=1.5, n=12); f.get('eyeL').contact = 0
f.add('glassL', merge(pipe([(np.cos(a) * .069 - .070, .560 + np.sin(a) * .066, .172 - .012 * np.cos(a) ** 2) for a in np.arange(14) / 14 * TAU], .0072, 5, 14, closed=True), pipe([(-.135, .565, .160), (-.166, .570, .08), (-.168, .56, .0)], .0055, 5, 4, cap='flat')), 'specs', 'head', line=.6, contact=.3); f.mirror('glassL'); f.add('bridge', pipe([(-.010, .575, .172), (0, .584, .178), (.010, .575, .172)], .0055, 5, 4, cap='flat'), 'specs', 'head', line=.5, contact=0)
f.add('nose', globe((0, .520, .172), (.018, .015, .018), 8, 5), 'blush', 'head', line=.7, contact=.4); f.add('teeth', same([rounded((.0175, .020, .010), .004, at=(s * .0095, .485, .163)) for s in (-1, 1)]), 'tooth', 'head', line=.5, contact=0); f.add('browL', pipe([(-.120, .628, .140), (-.078, .650, .160), (-.030, .632, .172)], [.007, .012, .007], 5, 6), 'dark', 'browL', line=.7, contact=.3); f.mirror('browL')
f.add('antL', merge(pipe([(-.050, .635, .115), (-.085, .690, .170), (-.140, .710, .190)], [.0075, .0060], 5, 7).zoned('dark'), globe((-.150, .712, .194), (.019, .019, .019), 8, 6).zoned('lamp')), 'dark', 'antL', line=.6, contact=.3, wobble=.4); f.mirror('antL')
# ---- the hat: a cone that has seen things
HC = [(0, .655, -.02), (0, .72, -.03), (.0, .80, -.045), (-.0, .875, -.075), (.0, .935, -.125), (.0, .925, -.180)]
f.add('hat', pipe(HC, [.128, .098, .068, .046, .028, .012], 12, 12, cap='flat'), 'hat', Chain(['hat0', 'hat1', 'hat2'], HC[-1], .8), line=1., contact=.5, wobble=lambda V: .25 * ss(.78, .95, V[:, 1])); f.add('brim', sheet(lambda u, v: np.stack([np.sin(TAU * u) * (.115 + .125 * v), .668 - .018 * v + .030 * v * np.cos(TAU * u * 2 + .6) + .020 * np.sin(TAU * u * 3) * v, -.02 + np.cos(TAU * u) * (.115 + .115 * v)], 1), 22, 2, .011, close_u=True, zones=('hat', 'lining')), 'hat', 'hat0', line=.9, contact=.4)
f.add('hband', turned([(.115, -.016), (.130, -.014), (.124, .016), (.110, .018), (0, .018), (0, -.016), (.115, -.016)][:4], 14, at=(0, .688, -.022)), 'gold', 'hat0', line=.7, contact=.4); f.add('buckle', plate(star((0, 0), .017, .040, 5, jitter=0), .012, .004, at=(0, .695, .104), deg=(-10, 0, 0)), 'lamp', 'hat0', line=.7, contact=.3); f.add('tipstar', plate(star((0, 0), .012, .028, 5, jitter=0), .010, .003).at((0, .905, -.196), (0, 20, 0)), 'lamp', 'hat2', line=.6, contact=.2)
# ---- wings: four panes of stained glass
def wing(r0, a0, L, w): return lambda u, v: (lambda c, b: np.stack([-.060 - L * v * np.cos(np.radians(a0)) - b * np.sin(np.radians(a0)) * -1, .42 + r0 + L * v * np.sin(np.radians(a0)) + b * np.cos(np.radians(a0)), -.105 - .10 * v + .02 * c], 1))(np.cos(TAU * u * 1), (u - .5) * w * np.sin(np.pi * np.clip(.10 + .86 * v, 0, 1)) ** .6)      # noqa: E302,E731
f.add('wingL', merge(sheet(wing(.0, 34, .46, .25), 5, 6, .008), sheet(wing(-.035, -10, .34, .17), 4, 5, .008)), 'wing', lambda V: (lambda k: dict(wingL=1 - k, wtipL=k))(ss(-.16, -.34, V[:, 0])), line=.8, contact=.2, wobble=.15); f.mirror('wingL')
# ---- arms, gloves; the wand and the book
f.add('armL', pipe([SL + (.03, .01, 0), SL, EL, HL], [.022, .021, .018, .021], 6, 9), 'dark', Chain(['armL', 'foreL', 'handL'], tuple(HL + (-.02, -.02, .06)), .7), line=.8, contact=.5); f.mirror('armL')
G = Sculpt(res=.0050, zone='glove', bone='handL'); G.add(ball(HL + (0, 0, .018), .032)).add(torus(HL + (.004, .004, -.012), .024, .010, (80, 0, 0)), .004); [G.add(cone(HL + (-.016 + .016 * k, .004, .034), HL + (-.014 + .014 * k, -.022, .058), .0125, .0115), .006) for k in range(3)]; G.add(cone(HL + (.018, .014, .018), HL + (.010, .034, .044), .0115, .010), .006); f.sculpt('handL', G, tris=230, weights='handL', dens=1.1); f.mirror('handL')
W0 = HL * (-1, 1, 1) + (0, .005, .045); f.add('wand', merge(pipe([W0 + (0, -.055, -.020), W0, W0 + (.008, .10, .038), W0 + (.0, .175, .070)], [.0085, .0105, .0085, .0070], 6, 9).zoned('dark'), *[ring(W0 + (0, y, y * .38), .0115, .0045, 8, 4, (20, 0, 0)).zoned('gold') for y in (-.040, .040)]), 'dark', 'wand', line=.7, contact=.3)
WT = W0 + (0, .222, .088); f.add('wstar', plate(star((0, 0), .030, .066, 5, jitter=0), .030, .011).at(WT, (-6, 0, 0)), 'rune', 'wand', line=.9, contact=.1, dens=1.3)
B0 = HL + (0, .035, .070); f.add('book', merge(*[plate([(0, -.070), (s * .115, -.062), (s * .115, .078), (0, .070)], .012, .003).at(B0, (-52, 0, 0)).at() for s in (-1, 1)]), 'cover', 'book', line=.9, contact=.4); f.add('pages', merge(*[sheet(lambda u, v, s=s: np.stack([s * .105 * u, .058 * (2 * v - 1) + .004, .012 + .020 * np.sin(np.pi * u ** .6)], 1), 5, 3, .010).at(B0, (-52, 0, 0)) for s in (-1, 1)]), 'paper', 'book', line=.6, contact=.3); f.add('leaf', sheet(lambda u, v: np.stack([.02 * u, .054 * (2 * v - 1) + .004, .020 + .095 * u], 1), 4, 2, .005).at(B0, (-52, 0, 0)), 'paper', 'page', line=.5, contact=.2, wobble=.6)
f.add('legL', merge(pipe([(-.070, .250, .045), (-.090, .205, .085), (-.085, .160, .080)], [.018, .015, .015], 6, 7).zoned('dark')), 'dark', Chain(['legL', 'footL'], (-.09, .10, .1), .6), line=.8, contact=.4); f.add('shoeL', pipe([(-.085, .160, .062), (-.088, .148, .100), (-.094, .150, .145), (-.098, .180, .162), (-.098, .186, .146)], [.024, .028, .020, .010, .005], 7, 11), 'hat', 'footL', line=.8, contact=.4); f.mirror('legL', 'shoeL')

f.coat('fuzz', '#ffae1f', shade='#c8482a', hi='#fff0a0', dots=.9, glow=.08, **N0); f.coat('ruff', '#fff0c8', shade='#d88a6a', hi='#ffffff', **N0); f.coat('abd', '#ffae1f', shade='#c8482a', hi='#fff0a0', dots=.9, glow=.08, **N0); f.coat('dark', '#43208a', shade='#1e0c52', hi='#9a78ff', shine=.25, **N0); f.coat('maw', '#7a1038', shade='#3a0420', light=0, **N0); f.coat('blush', '#ff5a8a', shade='#b01a6a', hi='#ffd0e0', shine=.4, **N0); f.coat('tooth', '#ffffff', shade='#d0c0f0', glow=.3, ao=.1, **N0)
f.coat('gold', '#ffcc2a', shade='#b8501c', hi='#fff6b0', shine=.6, glow=.12, **N0); f.coat('specs', '#ff3f7a', shade='#8a1060', hi='#ffc8d8', shine=.5, **N0); f.coat('hat', '#2a3ad0', shade='#160f70', hi='#90a8ff', shine=.08, **N0); f.coat('lining', '#ff4fb0', shade='#8a1290', **N0); f.coat('lamp', '#7affe0', shade='#2ac0d8', hi='#ffffff', glow=1., ao=0, **N0); f.coat('wing', '#8af0ff', shade='#3a9ae8', hi='#ffffff', glow=.5, ao=.1, shine=.2, dots=.4, **N0); f.coat('glove', '#ffffff', shade='#a89ae0', **N0)
hotrune(f, 'rune'); f.coat('cover', '#e02a7a', shade='#6a0a5a', shine=.2, **N0); f.coat('paper', '#fff6dc', shade='#d8a88a', glow=.25, ao=.4, **N0)


@f.under
def pattern(t):
    P = t.P; a = t.at('abd'); y = P[:, 1] + .35 * (P[:, 2] + .03) * .3; t.fill(a * t.bands(y + .012 * np.sin(np.arctan2(P[:, 0], P[:, 2]) * 9), .092, .44), '#43208a'); h = t.at('fuzz'); t.fill(h * t.edge(np.hypot(np.abs(P[:, 0]) - .108, (P[:, 1] - .498) * 1.1) - .028) * (P[:, 2] > .05), '#ff7a7a')
    w = t.at('wing'); X = np.abs(P[:, 0]) - .06; Y = P[:, 1] - .42; r = np.hypot(X, Y); g = np.arctan2(Y, X); t.fill(w * t.edge((np.abs(np.mod(g * 5.2, 1) - .5) - .42) * -.03 * (1 + r * 6)), '#2a4ad0'); t.fill(w * t.line(np.mod(r + .02 * np.sin(g * 9), .115) - .057, .0045), '#2a4ad0'); t.fill(w * (np.mod(np.floor(g * 5.2 + .0) + np.floor((r + .02 * np.sin(g * 9)) / .115), 3) == 0) * .6, '#ff8af0'); t.fill(w * (np.mod(np.floor(g * 5.2) + np.floor((r + .02 * np.sin(g * 9)) / .115), 3) == 1) * .5, '#fff08a')
    c = t.at('hat'); rng = np.random.default_rng(4)
    for k in range(26):
        q = V3(rng.uniform(-.2, .2), rng.uniform(.68, .92), rng.uniform(-.24, .2)); d = P - q; an = np.arctan2(d[:, 1], np.hypot(d[:, 0], d[:, 2]) * np.sign(d[:, 0] + d[:, 2])); t.fill(c * t.edge(np.linalg.norm(d, axis=1) - (.012 + .007 * np.cos(an * 5))), '#ffe04a')
    b = t.at('paper'); t.fill(b * t.bands(P[:, 2] * .6 - P[:, 1] * .8, .016, .22), '#8a6ad0')


@f.over
def ink(t):
    t.fur('fuzz', .020, .022, ('#ffe88a', '#d8621a'), w=.0021, flow=(0, -1, .1), seed=2); t.fur('abd', .024, .022, ('#ffe88a',), w=.0020, flow=(0, -1, 0), seed=3); t.fur('ruff', .016, .024, ('#ffffff', '#d08a7a'), w=.0022, flow=(0, -1, 0), seed=4)


SW = [(['hat1', 'hat2'], 2.2, .22, .8), (['antL'], 3., .2, .8), (['antR'], 3., .2, .8), (['legL', 'footL'], 1.8, .2, .8), (['legR', 'footR'], 1.8, .2, .8), (['page'], 2.4, .2, .8)]


def flap(p, t, k=1., hz=5., up=0.):
    for q, s in (('L', -1), ('R', 1)): w = np.sin(TAU * hz * t); p.rot('wing' + q, 0, s * 16 * w * k, s * (up + 30 * w * k)); p.rot('wtip' + q, 0, 0, s * 20 * k * np.sin(TAU * hz * t - 1.1))
    return p


def hands_(p, wand=0., book=0., out=0.): p.rot('armR', -wand, 0, out); p.rot('foreR', -wand * .4); p.rot('armL', -book, 0, -out * .4); return p
def lids(p, a, b=0.): [(p.rot('lid' + q, a), p.rot('low' + q, -b)) for q in 'LR']; return p                                       # noqa: E302


def idle(p, t, u): flap(p, t); p.move('body', y=.035 * wave(u, 2)); p.rot('body', 4, 6 * wave(u, 1), 3 * wave(u, 1, .2)); p.rot('abd1', -8 + 8 * wave(u, 2, .2)); p.rot('abd2', -10 + 8 * wave(u, 2, .1)); lids(p, 6 + 50 * bump(u, .60, .68), 20 * bump(u, .60, .68)); p.rot('head', 5 * wave(u, 1, .3), 8 * wave(u, 1, .1), 5 * wave(u, 1)); hands_(p, 6 * wave(u, 2), 6); p.rot('wand', 0, 0, 10 * wave(u, 2, .3)); p.rot('page', 0, 0, 60 * wave(u, 1))
f.clip('idle', 2.0, loop=True, fn=idle, follow=SW)


def fly(p, t, u): flap(p, t, 1.15); p.rot('body', 24, 16 * np.cos(TAU * u), -16 * np.cos(TAU * u)); p.move('body', x=.10 * wave(u, 1), y=.06 * wave(u, 2)); p.rot('abd1', 16 + 8 * wave(u, 2)); p.rot('abd2', 12 + 10 * wave(u, 2, -.1)); p.rot('head', -18, 0, 8 * np.cos(TAU * u)); hands_(p, 30, 10, 10); lids(p, 10); p.rot('page', 0, 0, 40 * wave(u, 4))
f.clip('fly', 1.2, loop=True, fn=fly, follow=SW); also(f, move='fly')
f.clip('spawn', 1.0, fn=lambda p, t, u: (flap(p, t, 1.1), p.size('root', max(.02, key(t, (0, .02), (.35, 1.25, 'out'), (.55, .94), (.7, 1)))), p.rot('body', 0, 540 * (1 - ramp(t, 0, .6)), 0), p.rot('jaw', 22 * bump(t, .4, 1.)), hands_(p, 90 * bump(t, .3, 1.), 0)), follow=SW)
f.clip('hurt', .25, fn=lambda p, t, u: (flap(p, t, .6), p.rot('body', -26 * hit(u), 10 * hit(u), 14 * hit(u)), p.move('hat0', y=.07 * hit(u)), p.rot('hat0', -16 * hit(u)), lids(p, 60 * hit(u), 30 * hit(u)), p.rot('jaw', 26 * hit(u))), follow=SW)
f.clip('stun', 1.6, loop=True, fn=lambda p, t, u: (flap(p, t, .35, 5., -26), p.rot('body', 14 * wave(u, 1), 0, 16 * wave(u, 1, .25)), p.rot('head', 12 * wave(u, 1, .2), 0, 14 * wave(u, 1)), lids(p, 26, 10), spin_eyes(p, u, 26, 2), p.rot('jaw', 18), hands_(p, -26, -20, 0), p.rot('hat0', 14, 0, 12 * wave(u, 1))), follow=SW)


def taunt(p, t, u):                                                                                                               # corrects your spelling: pushes the glasses up, wags the wand
    k = key(t, (0, 0), (.25, 1, 'back'), (1.1, 1), (1.4, 0)); w = np.sin(t * 17) * k; flap(p, t); p.rot('body', -8 * k, 0, 0); hands_(p, 86 * k, 30 * k, 12 * k); p.rot('foreR', 0, 0, 26 * w); p.rot('wand', 0, 0, 16 * w); p.rot('head', -8 * k, 0, 10 * k + 4 * w); lids(p, 24 * k, 12 * k); p.rot('jaw', 10 * k + 5 * w); p.move('browL', y=.022 * k); p.move('browR', y=.022 * k); p.rot('abd1', -18 * k)


f.clip('taunt', 1.4, fn=taunt, follow=SW)
TELL = lambda p, k, s: (p.rot('body', -26 * k, 0, 6 * s), p.move('body', y=.10 * k, z=-.06 * k), p.rot('armR', -165 * k, 0, -26 * k + 5 * s), p.rot('foreR', -26 * k), p.rot('wand', -10 * k), p.size('wand', 1 + .5 * k), p.rot('armL', -20 * k, 0, -70 * k), p.rot('foreL', 0, 0, -30 * k), p.size('book', 1 + .25 * k), p.rot('abd1', 34 * k), p.rot('abd2', 34 * k), p.rot('hat0', 0, 0, 0), p.rot('hat1', 14 * k), p.rot('hat2', 34 * k), p.size('hat0', 1, 1 + .22 * k, 1), lids(p, -18 * k, -14 * k), p.rot('jaw', 24 * k), p.move('browL', y=.018 * k), p.move('browR', y=.018 * k), p.rot('browL', 0, 0, 22 * k), p.rot('browR', 0, 0, -22 * k), p.rot('page', 0, 0, 70 * s))      # noqa: E731
f.clip('tell_spell', .7, fn=lambda p, t, u: (flap(p, t, .8, 5., 26 * ramp(t, 0, .3)), TELL(p, key(t, (0, 0), (.34, 1, 'back'), (.7, 1)), np.sin(t * 50) * ramp(t, .2, .4) * (1 - ramp(t, .5, .7)))))
f.clip('do_spell', .7, fn=lambda p, t, u: (lambda k, s: (flap(p, t, .8, 5., 26 * k), TELL(p, k, 0.), p.rot('body', 44 * s), p.move('body', z=.14 * s), p.rot('armR', -30 * s, 0, 0), p.rot('wand', 50 * s)))(key(t, (0, 1), (.10, .25, 'in'), (.7, 0)), key(t, (0, 0), (.12, 1, 'in'), (.30, .8), (.7, 0))), events=dict(fire=.12), follow=SW[1:5])


def backfire(p, t, u):                                                                                                            # puff: the hat is a size too large, she coughs, nobody saw it
    b = bump(t, .10, .40); h = key(t, (0, 0), (.15, 1, 'out'), (.75, 1), (1., 0)); flap(p, t, .7); p.squash('body', 1 - .30 * b); p.rot('body', -14 * b, 720 * ramp(t, .12, .62), 0); p.move('hat0', y=-.105 * h, z=.02 * h); p.size('hat0', 1 + .22 * h); lids(p, 50 * h, 20 * h); c = max(0, np.sin(t * 30)) * bump(t, .5, 1.); p.rot('jaw', 34 * c); p.rot('head', 20 * c); hands_(p, 40 * h * (1 - b), 40 * h, 0); p.size('wand', 1 - .5 * b)


f.clip('backfire', 1.0, fn=backfire, events=dict(puff=.15), follow=SW)
f.clip('die', 1.1, fn=lambda p, t, u: (flap(p, t, 1. - .9 * ramp(t, .2, .8), 5., -50 * ramp(t, .3, .8)), p.rot('root', -96 * ramp(t, .15, .8)), p.move('root', y=.24 * bump(t, 0, .7) + .13 * ramp(t, .3, .8), z=.35 * ramp(t, .15, .8)), lids(p, 75 * ramp(t, .5, .8), 30 * ramp(t, .5, .8)), p.rot('jaw', 24 * bump(t, 0, .8)), hands_(p, -40 * ramp(t, .2, .8), -40 * ramp(t, .2, .8), 50 * ramp(t, .2, .8)), p.move('hat0', y=.10 * ramp(t, .4, .9)), p.size('wand', 1 - .3 * ramp(t, .4, .9)), p.rot('legL', -30 * ramp(t, .3, .8)), p.rot('legR', -50 * ramp(t, .3, .8))), follow=SW[:1])
f.hit('head', 'sphere', .235, (0, .10, .02)); f.hit('abd1', 'capsule', (.21, .50), (0, -.06, .02)); f.hit('hat1', 'box', (.26, .34, .30), (0, .035, -.05)); f.hit('wand', 'sphere', .13, tuple(WT - HL * (-1, 1, 1) + (0, -.03, -.01)), 'weak'); f.hit('book', 'sphere', .13, (0, .03, .07)); f.hit('wingL', 'box', (.44, .46, .20), (-.22, .10, -.05)); f.hit('wingR', 'box', (.44, .46, .20), (.22, .10, -.05))
f.point('mouth', 'jaw', (0, .487, .19), model=True); f.point('wand', 'wand', tuple(WT), model=True)

if __name__ == '__main__': f.main()

"""TERM MITE: reads you the small print, then eats the table it lies on. Vest, collar, tie, four polished shoes, no trousers. The pink wax seal on his back and the tie are what holds him together.
Jaws in the wood = stuck; the paper throws letters nobody can read."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))                                                    # noqa: E401,E702
from _f10 import *                                                                                                                # noqa: F401,F403
from foekit_paint import noise

f = Foe('termite', 'TERM MITE', 'Eats the contract, then your cover.', floor=FLOOR, size=1.1, radius=.44, height=1.15, tex=1024, pen=.0070, accent='#ff7a54', stats=dict(hp=70, speed=3.0), stride=.9, aim='', outline=.9, pitch=7)
f.bone('root', None, (0, 0, 0)); f.bone('body', 'root', (0, .42, -.04)); f.bone('tail', 'body', (0, .43, -.24)); f.bone('tip', 'tail', (0, .44, -.52)); f.bone('chest', 'body', (0, .50, .05)); f.bone('tie', 'chest', (0, .755, .275)); f.bone('tie1', 'tie', (0, .60, .335)); f.bone('head', 'chest', (0, .80, .17)); f.bone('maw', 'head', (0, .82, .43)); f.bone('hair', 'head', (0, 1.09, .22))
LEG = {'FL': (-.44, .035, .27), 'FR': (.44, .035, .27), 'BL': (-.46, .035, -.36), 'BR': (.46, .035, -.36)}
for n, q in LEG.items(): s = np.sign(q[0]); fr = n[0] == 'F'; f.bone('hip' + n, 'body', (s * .13, .40, .08 if fr else -.14)); f.bone('shin' + n, 'hip' + n, (s * .34, .50, .20 if fr else -.29)); f.bone('foot' + n, 'shin' + n, (q[0], .085, q[2]))
for s, q in ((-1, 'L'), (1, 'R')):
    f.bone('jaw' + q, 'head', (s * .115, .835, .40)); f.bone('ant' + q, 'head', (s * .09, 1.05, .30)); f.bone('antt' + q, 'ant' + q, (s * .20, 1.20, .36)); f.bone('arm' + q, 'chest', (s * .155, .70, .15)); f.bone('fore' + q, 'arm' + q, (s * .285, .58, .19)); f.bone('hand' + q, 'fore' + q, (s * .30, .56, .39))
f.bone('paper', 'chest', (.30, .56, .43)); f.bone('page1', 'paper', (.30, .52, .45)); f.bone('page2', 'page1', (.30, .36, .47))

# ---- the body: a fat ringed rear, a chest in a vest, all one skin
S = Sculpt(res=.0135, zone='ivory', bone='body'); S.add(ell((0, .41, -.02), (.165, .150, .20))).add(ell((0, .45, -.30), (.215, .205, .200), (8, 0, 0)), .05, 'ivory', 'tail').add(ell((0, .47, -.50), (.225, .215, .220), (10, 0, 0)), .05, 'ivory', 'tip').add(ell((0, .50, -.70), (.150, .145, .160)), .06, 'ivory', 'tip')
S.add(ell((0, .60, .12), (.180, .205, .160)), .05, 'vest', 'chest'); S.add(cone((0, .76, .15), (0, .84, .18), .115, .10), .03, 'vest', 'chest')
for z, r, b in ((-.17, .200, 'tail'), (-.40, .232, 'tip'), (-.615, .205, 'tip')): S.cut(torus((0, .455 - (z + .4) * .10, z), r, .016, (90 + 8, 0, 0)), .020)
f.sculpt('body', S, tris=1330, weights=Soft(.07))
f.add('collar', merge(ring((0, .785, .165), .112, .024, 12, 5, deg=(16, 0, 0), sq=.95), *[plate([(0, 0), (s * .105, .012), (s * .075, -.085)], .016, .004).at((s * .012, .785, .283), (-16, s * 18, s * -6)) for s in (-1, 1)]), 'collar', 'chest', line=.7, contact=.5)
f.add('tie', merge(rounded((.052, .050, .036), .012, at=(0, .757, .292), deg=(-10, 0, 0), taper=.8), plate([(-.020, 0), (.020, 0), (.052, -.215), (0, -.285), (-.052, -.215)], .018, .005, at=(0, .735, .300), deg=(-14, 0, 0))), 'hot', Chain(['tie', 'tie1'], (0, .44, .37)), line=.8, wobble=.3, contact=.3, dens=1.2)
p, n = onskin(S, (0, .46, -.50), (0, 1., -.18)); NS = n; PS = p
f.add('seal', merge(turned([(0, -.02), (.122, -.02), (.135, .004), (.122, .030), (.090, .034), (.082, .024), (0, .024)], 14, at=p + n * .012, axis=n), globe(p + n * .034, (.034, .034, .022), 7, 3)), 'hot', 'tip', line=.9, contact=.5, dens=1.2)
f.add('ribbon', merge(*[plate([(-.034, .02), (.034, .02), (.046, -.20), (0, -.165), (-.046, -.20)], .012, .003).at(p + V3(s * .055, -.004, -.075), (68, s * 14, 0)) for s in (-1, 1)]), 'collar', 'tip', line=.7, contact=.4)
f.add('buttons', merge(*[globe(np.asarray(S.ray((.085, y, 2), (0, 0, -1)))[0], (.018, .018, .010), 6, 3) for y in (.66, .58, .50)]), 'gold', 'chest', line=.6, contact=.4)

# ---- the head: coral, bald, four hairs combed across; reading glasses at the end of the nose
H = Sculpt(res=.0115, zone='coral', bone='head'); H.add(ell((0, .945, .215), (.205, .175, .190))).add(ell((0, .845, .30), (.175, .105, .140)), .05).pair(ell((-.115, .835, .375), (.060, .060, .050)), .03); H.add(ell((0, .905, .43), (.045, .042, .050)), .02); f.sculpt('head', H, tris=600, weights='head')
f.eye('eyeL', (-.090, .985, .345), .092, 'head', deg=(4, -8, 0), flat=.80, iris='#22d0a0', pupil=.36, irisr=.74, white='#fffdf0', lid='#e0503c', lidopen=30, low='#ff9a6a', lowopen=52, lidtilt=-13, glow=.35, n=12, dens=1.6); f.get('eyeL').contact = 0; puffy(f, k=1.10)
for z in ('lidL', 'lowL'): c = f.coats_[z]; c.shine = 0; c.line = .5; c.ao = .2; c.dots = .2; c.solid = 0
a = np.radians(np.linspace(180, 360, 7)); GL = lambda s: [(s * .088 + .070 * np.cos(x), .905 + .052 * np.sin(x), .478 - .02 * abs(np.cos(x)) * 0) for x in a]                                                            # noqa: E731
f.add('glasses', merge(*[pipe(GL(s) + [(s * .088 - .070, .905, .478)], .0095, 4, 8, closed=False, smooth=False) for s in (-1, 1)], pipe([(-.020, .905, .478), (0, .930, .484), (.020, .905, .478)], .009, 4, 3), *[pipe([(s * .158, .905, .478), (s * .205, .935, .36), (s * .205, .955, .24)], .008, 4, 3) for s in (-1, 1)]), 'gold', 'head', line=.6, contact=.2, dens=1.2)
f.add('lens', merge(*[plate([(q[0], q[1]) for q in GL(s)], .006, .001, at=(0, 0, .476)) for s in (-1, 1)]), 'lens', 'head', line=0, contact=0)
f.add('hair', merge(*[wire([(-.13, 1.075 + .006 * i, .10 + .05 * i), (-.05, 1.135 + .010 * i, .11 + .05 * i), (.07, 1.130 + .012 * i, .13 + .05 * i), (.165, 1.040 + .02 * i, .12 + .05 * i), (.215, 1.03 + .03 * i, .12 + .055 * i)], .010, 4, 6, cap='flat') for i in range(4)]), 'ink', 'hair', line=.3, wobble=.6, contact=.2)
AN = [(-.085, 1.06, .29), (-.13, 1.16, .33), (-.20, 1.215, .37), (-.285, 1.20, .42), (-.335, 1.14, .45)]; f.add('antL', pipe(AN, np.where(np.arange(15) % 3 == 0, .023, .0095) + 0, 5, 15), 'coral', Chain(['antL', 'anttL'], (-.34, 1.13, .45)), line=.6, wobble=.5, contact=.3); f.mirror('antL')         # noqa: F405

# ---- the jaws: two curved chisels of dark wood, a comb of teeth inside
JW = Sculpt(res=.0105, zone='wood', bone='jawL'); JC = [(-.100, .835, .39), (-.205, .825, .50), (-.215, .815, .65), (-.145, .805, .79), (-.030, .80, .875)]; JW.add(tube(JC, [.062, .066, .058, .042, .014], 18)); f.sculpt('jawL', JW, tris=300, weights='jawL', line=1.); f.mirror('jawL')
f.add('sawL', merge(*[horn((x, .81, z), (x + dx, .805, z + dz), .026, (0, 0, 0), 4, 2, .7) for x, z, dx, dz in ((-.155, .56, .085, .03), (-.165, .635, .085, .03), (-.140, .710, .080, .035), (-.095, .780, .065, .04))]), 'tooth', 'jawL', line=.6, contact=.4); f.mirror('sawL')
f.add('maw', globe((0, .825, .425), (.080, .040, .035), 10, 5), 'maw', 'maw', line=.7, contact=0)

# ---- four legs in polished shoes, two arms, a pen, a roll of small print
for n in ('FL', 'BL'):
    a, b, c = f.sk.pos('hip' + n), f.sk.pos('shin' + n), f.sk.pos('foot' + n); f.add('thigh' + n[0] + 'L', merge(pipe([a, a + (b - a) * .5 + V3(0, .015, 0), b], [.041, .035, .036], 6, 3)), 'coral', 'hip' + n, line=.8, contact=.5); f.add('shin' + n[0] + 'L', merge(pipe([b, b + (c - b) * .5 + V3(-.01, 0, 0), c + V3(0, .01, 0)], [.036, .024, .022], 6, 3), pipe([c + V3(0, .035, 0), c + V3(0, -.015, 0)], .034, 6, 2).zoned('collar')), 'coral', 'shin' + n, line=.8, contact=.4)
    Z = Sculpt(res=.0095, zone='shoe', bone='foot' + n); Z.add(ell(c + V3(0, -.040, .055), (.052, .040, .095))).add(ell(c + V3(0, -.030, -.012), (.044, .046, .046)), .02).cut(plane((0, .004, 0), (0, 1, 0))) if False else Z.add(ell(c + V3(0, -.040, .055), (.052, .040, .095))).add(ell(c + V3(0, -.030, -.012), (.044, .046, .046)), .02); f.sculpt('shoe' + n[0] + 'L', Z, tris=104, weights='foot' + n, line=.9); f.mirror('thigh' + n[0] + 'L', 'shin' + n[0] + 'L', 'shoe' + n[0] + 'L')
a, b, c = (f.sk.pos(q) for q in ('armL', 'foreL', 'handL')); f.add('armL', merge(pipe([a, (a + b) / 2 + V3(-.012, 0, 0), b], [.046, .042, .038], 6, 3)), 'shirt', 'armL', line=.8, contact=.5); f.mirror('armL')
f.add('foreL', merge(pipe([b, c + (b - c) * .25], [.038, .038], 6, 2).zoned('shirt'), ring(c + (b - c) * .24, .036, .013, 8, 4, deg=(90, 0, 0)).zoned('collar'), pipe([c + (b - c) * .25, c], .022, 5, 2, cap='flat').zoned('coral')), 'shirt', 'foreL', line=.8, contact=.4); f.mirror('foreL')
f.add('handL', merge(globe(c + V3(0, 0, .02), (.042, .036, .042), 7, 4), *[horn(c + V3(x, .01, .035), c + V3(x * 1.5, -.012, .088), .019, (0, .012, 0), 4, 2) for x in (-.024, 0, .024)], horn(c + V3(.026, .0, .01), c + V3(.066, .03, .045), .019, (0, .01, 0), 4, 2)), 'coral', 'handL', line=.8, contact=.4); f.mirror('handL')
f.add('pen', merge(pipe([c + V3(.02, .13, -.03), c + V3(0, -.05, .085)], [.015, .017], 6, 2).zoned('pen'), horn(c + V3(0, -.05, .085), c + V3(-.012, -.125, .132), .017, n=6, rows=2).zoned('gold')), 'pen', 'handL', line=.6, contact=.3)
q = f.sk.pos('paper'); f.add('roll', merge(pipe([q + V3(-.155, 0, 0), q + V3(.155, 0, 0)], .042, 8, 2, cap='flat').zoned('page'), *[pipe([q + V3(s * .15, 0, 0), q + V3(s * .185, 0, 0)], .020, 5, 2, cap='flat').zoned('wood') for s in (-1, 1)], *[globe(q + V3(s * .195, 0, 0), (.022, .028, .028), 6, 4).zoned('wood') for s in (-1, 1)]), 'page', 'paper', line=.8, contact=.4)


def page(u, v): return np.stack([.30 + (u - .5) * .29, .555 - .42 * v, .470 + .035 * np.sin(v * 5.) + .10 * np.clip(v - .72, 0, 1) ** 1.5 * 4], 1)


f.add('page', sheet(page, 2, 8, .007, zones=('page', 'page')), 'page', Chain(['paper', 'page1', 'page2'], (.30, .13, .50)), line=.7, wobble=.3, contact=.1, dens=1.4)
f.coat('ivory', '#ffe6bc', shade='#b8566e', hi='#fffdf0', dots=.7, crease=.5, **N0); f.coat('vest', '#5a37b8', shade='#1f1460', hi='#b49aff', dots=.5, **N0); f.coat('collar', '#ffffff', shade='#a59be0', hi='#ffffff', **N0); f.coat('shirt', '#fdf6ff', shade='#9a86d8', hi='#ffffff', **N0); f.coat('coral', '#ff7a4e', shade='#a81f5a', hi='#ffd49a', dots=.7, **N0)
f.coat('wood', '#7a3420', shade='#35103a', hi='#ffae5a', shine=.45, **N0); f.coat('tooth', '#ffe9c0', shade='#c07a5a', **N0); f.coat('gold', '#ffc23a', shade='#a8502a', hi='#fff4b8', shine=.7, **N0); f.coat('lens', '#c8f4ff', shade='#7ab8e8', light=0, ao=0, glow=.35, **N0); f.coat('ink', '#2a1a4a', shade='#140a2a', hi='#6a5ab0', **N0); f.coat('maw', '#4a0a30', shade='#2a0420', light=0, ao=.2, **N0)
f.coat('shoe', '#2a2a80', shade='#0c0c3a', hi='#9ab0ff', shine=.9, **N0); f.coat('pen', '#1f9a8c', shade='#0a3c5a', hi='#b0fff0', shine=.6, **N0); f.coat('page', '#fffbe8', shade='#c8b0d8', hi='#ffffff', dots=.3, light=.2, ao=.4, **N0); pink(f, 'hot', shine=.5)


@f.under
def pattern(t):
    P = t.P; X, Y, Z = P.T; v = t.at('vest'); an = np.arctan2(X, Z - .12) * .17; pinstripe(t, v, an, .036, .0042, '#b49cff'); t.fill(v * (np.abs(X) < .055 * np.clip((Y - .46) / .26, 0, 1) + .004) * (Z > .12), '#fdf6ff')                                      # the shirt in the neck of the vest
    m = t.at('ivory'); t.fill(m * (Z < -.10) * (np.abs(np.mod((Z + .17) / .222 + .5, 1) - .5) < .20) * (Y > .30), mix('#ffe6bc', '#ff9a5a', .55)); t.fill(m * (Y < .36), mix('#ffe6bc', '#ffffff', .5))
    w = t.at('wood'); t.fill(w * (np.abs(np.sin(X * 60 + Y * 150 + 3 * t.noise(9, 2, 4))) < .20), '#5a2030')


@f.over
def drawings(t):
    P = t.P; lids(t, f, color='#e0503c', lines=(34.,), low=True); m = t.at('page'); x, y = P[:, 0] - .30, P[:, 1]; k = np.mod(y / .021, 1); row = np.floor(y / .021); r = np.sin(row * 12.9) * 43758.5; r = r - np.floor(r); g = np.sin(x * 420 + row * 5) + np.sin(x * 263 + row * 9)
    t.fill(m * (k > .28) * (k < .72) * (np.abs(x + .012 * (r - .5)) < .105 + .02 * r) * (g > -.75) * (y < .50) * (y > .245), '#3a2f7a')                                      # rows of print too small to read, on purpose
    t.fill(m * (np.abs(y - .200) < .0042) * (np.abs(x + .02) < .09), '#2a1a6a'); t.fill(m * (np.abs(y - .222 - .018 * np.sin(x * 95) * np.cos(x * 31)) < .0042) * (np.abs(x + .02) < .075), '#e8283c')                                      # and a line to sign on, signed
    d = P - PS; e = d - np.outer(d @ NS, NS); r_ = np.linalg.norm(e, axis=1); R = look(NS); u, w = d @ R[:, 0], d @ R[:, 2]; h = t.at('hot') * (np.linalg.norm(d, axis=1) < .16); t.fill(h * (np.abs(r_ - .100) < .007), '#ffd0e4'); t.fill(h * (r_ < .076) * (np.abs(np.sin(np.arctan2(u, w) * 4)) < .32) * (r_ > .036), '#ffd0e4')      # noqa: F405


# ---- moves
FO = [(['tie', 'tie1'], 2.8, .22, .9), (['page1', 'page2'], 2.4, .22, 1.), (['antL', 'anttL'], 3.2, .22, .8), (['antR', 'anttR'], 2.9, .22, .8), (['hair'], 4., .25, .8), (['tip'], 3., .28, .6)]
HL = V3(-.145, -.14, .24); P0 = f.sk.pos('paper')                                                                                 # where the left hand rests, seen from the shoulder


def pose(p, feet=None, jaw=0., maw=0., l=(0, 0, 0), pp=(0, 0, 0), pg=0., two=0., wl=(0, 0, 0), blink_=0., at=None, yaw=0.):
    """Feet stay where they stand (offsets by name). pp = the paper moves (on the chest), pg = its attitude in the world: 0 hangs, -90 points at you, -180 stands up; two = the left hand takes the other end. Call after the body is posed."""
    for n, q in LEG.items(): s = np.sign(q[0]); d = V3(*(feet or {}).get(n, (0, 0, 0))); p.ik('hip' + n, 'shin' + n, 'foot' + n, p.sk.pos('foot' + n) + d, (s * .55, 1, .10 if n[0] == 'F' else -.25))
    p.move('paper', *pp)
    if at is not None: A, T = p.world(); i = p.sk.i('chest'); p.c[p.sk.i('paper'), 3:6] = np.linalg.solve(A[i], V3(*at) - T[i]) - (P0 - p.sk.head[i]); p._w = None
    p.face('paper', None, pg, yaw); A = _ortho(p.world()[0][p.sk.i('chest')]); p.rot('handL', *wl); p.ik('armR', 'foreR', 'handR', p.where('paper', P0 + lerp(V3(.02, 0, -.045), V3(.172, 0, -.01), two)), A @ V3(1., -.6, -.5), flat=False)
    p.ik('armL', 'foreL', 'handL', lerp(p.where('armL') + A @ (HL + V3(*l)), p.where('paper', P0 + (-.172, 0, -.01)), two), A @ V3(-1., -.6, -.5), flat=False)
    p.rot('jawL', 0, -jaw); p.rot('jawR', 0, jaw); p.size('maw', .9 + .3 * maw, .3 + 1.1 * maw, 1); [(p.rot('lid' + q, 60 * blink_), p.rot('low' + q, -34 * blink_)) for q in 'LR']; return p


from foekit_anim import _ortho                                                                                                    # noqa: E402


def idle(p, t, u):                                                                                                                # reads, looks up at you over the glasses, clicks his jaws, reads on
    s = wave(u, 2); k = bump(u, .36, .86); p.move('body', y=-.010 * s); p.rot('chest', 2 * s); p.rot('head', 9 - 15 * k + 1.5 * s, 13 * (1 - k) - 4 * k, 5 * (1 - k)); p.rot('tail', 3 * s, 4 * wave(u)); [p.rot('eye' + q, 12 * (1 - k), 8 * (1 - k)) for q in 'LR']; c = bump(u, .55, .62) + bump(u, .66, .73); pose(p, None, 5 + 2 * s + 17 * c, .3 * c, (0, .01 * s, 0), (0, .02 - .02 * k + .01 * s, 0), -14 * (1 - k), blink_=bump(u, .28, .35) + bump(u, .88, .95))


f.clip('idle', 2.4, loop=True, fn=idle, follow=FO)


def scurry(p, t, u, lean=6):
    d = {}
    for n, ph in (('FL', 0), ('BR', .06), ('FR', .5), ('BL', .56)): z, y, _ = stride(u, .9, .13, .42, ph); d[n] = (0, y, z)
    p.move('body', y=.012 * wave(u, 2)); p.rot('body', lean, 3 * wave(u), 3.5 * wave(u, 1, .1)); p.rot('tail', -4, -6 * wave(u), 0); p.rot('head', -6 + 3 * wave(u, 2, .2), 0, -3 * wave(u)); pose(p, d, 9 + 7 * wave(u, 2), .2, (0, .04 + .03 * wave(u), .02), (.02, .05 - .03 * wave(u), 0), 26)


f.clip('move', .4, loop=True, fn=scurry, events=[(.02, 'step'), (.22, 'step')], follow=FO)


def gnaw(p, t, u): s = wave(u, 2); p.move('root', z=.06); p.rot('body', 9 + 1.5 * s); p.move('body', y=-.05, z=.03 * s); p.rot('head', 15 + 5 * s, 0, 7 * wave(u)); p.rot('tail', -9, 6 * wave(u)); pose(p, {n: (0, 0, -.06) for n in LEG}, 16 - 18 * s, .5, (-.05, .07, -.06), (.05, .03, -.07), 10, blink_=.5)


f.clip('gnaw', .4, loop=True, fn=gnaw, follow=FO)


def rear(p, a, jaw=34.):
    """Up on the hind legs."""
    p.rot('body', -34 * a); p.move('body', y=.13 * a, z=-.13 * a); p.rot('tail', 26 * a); p.rot('head', -4 * a); sh = 0; pose(p, dict(FL=(.02 * a, .40 * a, .06 * a), FR=(-.02 * a, .34 * a, .02 * a), BL=(-.03 * a, 0, 0), BR=(.03 * a, 0, 0)), 6 + jaw * a, .9 * a, (-.09 * a, .20 * a, -.20 * a), (.12 * a, .14 * a, -.16 * a), 24 * a, blink_=-.35 * a)


f.clip('tell', .6, fn=lambda p, t, u: (p.move('root', x=.010 * tremor(t, .38, .62, 14)), rear(p, key(t, (0, 0), (.10, -.18, 'out'), (.38, 1, 'back'), (.6, 1)))), follow=FO)


def bite(p, t, u):
    a = key(t, (0, 1), (.05, 1.06), (.16, 0, 'in')); b = key(t, (.05, 0), (.16, 1, 'in'), (.42, .92), (.8, 0, 'ease')); p.move('root', z=.42 * b); p.rot('body', -34 * a + 17 * b); p.move('body', y=.13 * a - .07 * b, z=-.13 * a + .12 * b); p.rot('tail', 26 * a - 15 * b); p.rot('head', -4 * a + 2 * b)
    z = -.42 * b; h = .06 * bump(t, .42, .8); pose(p, dict(FL=(0, .40 * a, .06 * a + z * .10), FR=(0, .34 * a, .02 * a + z * .10), BL=(0, h, z * .85), BR=(0, h * .6, z * .85)), key(t, (0, 40), (.10, 46), (.16, -13, 'in'), (.24, -5), (.32, -12), (.8, 6)), .9 * a, (-.09 * a, .20 * a, -.20 * a - .12 * b), (.12 * a + .04 * b, .14 * a, -.16 * a - .10 * b), 24 * a + 40 * b, blink_=-.35 * a + .7 * bump(t, .14, .5))


f.clip('bite', .8, fn=bite, events=dict(strike=.16), follow=FO)


def tug(p, k, u, w=1.):
    """Jaws in the wood, everything else pulls: the head stays where it is."""
    s = wave(u, 3); p.move('root', z=.30); p.rot('body', 10 * k); p.move('body', y=-.05 * k + .015 * s, z=(-.05 - .035 * s) * k); p.rot('chest', 12 * k); d = {}
    for i, n in enumerate(('FL', 'BR', 'FR', 'BL')): h = max(0., wave(u, 3, i * .25)); d[n] = (0, .10 * h * w * k, -.30 + (.16 if n[0] == 'F' else -.04) + .10 * wave(u, 3, i * .25 + .25) * w * k)
    p.rot('tail', -14 * k + 6 * s, 16 * wave(u, 2) * w); p.rot('head', -20 * k - 3 * s); q = p.where('head'); g = V3(0, .74, .50) - q; p.move('head', *(g * k)); pose(p, d, -9 * k, .6, (-.10 * k, .10 * s, .06 * k), (.05 * k, -.06 * s, -.05 * k), 12 * k, blink_=-.4 * k); [p.rot('eye' + q_, 12 * wave(u, 2, .1), 10 * wave(u)) for q_ in 'LR']


f.clip('stuck', 1.2, loop=True, fn=lambda p, t, u: tug(p, 1., u), follow=FO)


def free(p, t, u):
    a = key(t, (0, 1), (.20, 1.0), (.25, 0, 'in')); b = bump(t, .22, .60); p.move('root', z=.30 * a - .10 * b); p.rot('body', 10 * a - 30 * b); p.move('body', y=-.05 * a + .10 * b, z=-.05 * a - .05 * b); p.rot('chest', 12 * a); p.rot('head', -20 * a - 16 * b); q = p.where('head'); p.move('head', *((V3(0, .74, .50) - q) * a)); p.rot('tail', -14 * a + 22 * b)
    d = {n: (0, (.26 if n[0] == 'F' else .04) * b, -.30 * a + (.16 if n[0] == 'F' else -.04) * a + (.12 if n[0] == 'F' else .1) * b) for n in LEG}; pose(p, d, -9 * a + 34 * bump(t, .22, .42) - 8 * bump(t, .42, .52), .6 * a + .8 * b, (-.10 * a - .12 * b, .24 * b, 0), (.05 * a + .10 * b, .20 * b, -.05 * a), 12 * a - 30 * b, blink_=-.4 * a + .9 * b)


f.clip('free', .6, fn=free, events=dict(pop=.25), follow=FO)


UPP = V3(-.30, .565, -.36)


def paperup(p, a, b=0., g=1.):
    """Both hands lift the roll over his head, the page stands up like a banner; b = whipped down at you."""
    p.rot('body', -20 * a + 9 * b); p.move('body', y=.05 * a - .03 * b, z=-.05 * a + .05 * b); p.rot('tail', 16 * a - 8 * b); p.rot('head', 8 * a - 8 * b); p.move('head', y=-.03 * a, z=.03 * a); [p.move('arm' + q, y=.075 * a) for q in 'LR']; w = min(a + b, 1.)
    pose(p, dict(FL=(0, .12 * a, .04 * a), FR=(0, .05 * a, 0)), 6 + 6 * a + 14 * b, .7 * a + .8 * b, (0, 0, 0), UPP * a + V3(-.30, .06, .02) * b, -172 * a - 78 * b, ss(.25, .6, w), blink_=-.2 * a - .1 * b); p.size('page1', 1 + .35 * w, 1 + (1.05 * a + .8 * b) * g, 1)


f.clip('tellread', .7, fn=lambda p, t, u: (p.move('root', x=.008 * tremor(t, .42, .72, 12)), paperup(p, key(t, (0, 0), (.10, -.10, 'out'), (.42, 1, 'back'), (.7, 1)))), follow=[FO[0]] + FO[2:])


def read(p, t, u):                                                                                                                # whips the page down at you: the letters come off
    a = key(t, (0, 1), (.08, 1.06), (.20, 0, 'in')); b = key(t, (.08, 0), (.20, 1, 'in'), (.50, .92), (.9, 0, 'ease')); j = np.sin(TAU * 8 * t) * bump(t, .16, .62); paperup(p, a, b); p.rot('jawL', 0, -11 * j); p.rot('jawR', 0, 11 * j); p.rot('page1', 7 * j)


f.clip('read', .9, fn=read, events=dict(fire=.20), follow=[FO[0]] + FO[2:])
f.clip('hurt', .25, fn=lambda p, t, u: (p.rot('body', -9 * hit(u), 0, 5 * hit(u)), p.rot('head', -20 * hit(u), 0, 8 * hit(u)), p.rot('tail', 12 * hit(u)), p.move('body', y=-.03 * hit(u)), pose(p, None, 26 * hit(u), .8 * hit(u), blink_=.95 * hit(u))))


def stun(p, t, u):
    p.rot('body', 3, 0, 5 * wave(u)); p.move('body', y=-.09 + .01 * wave(u, 2)); p.rot('chest', 6 + 5 * wave(u, 1, .25), 0, 8 * wave(u)); p.rot('head', 8 + 8 * wave(u, 1, .3), 0, 14 * wave(u, 1, .1)); [p.rot('eye' + q, 18 * np.sin(TAU * (u * x + h)), 18 * np.cos(TAU * (u * x + h))) for q, x, h in (('L', 1, 0), ('R', -1, .3))]; pose(p, {n: (np.sign(q[0]) * .07, 0, 0) for n, q in LEG.items()}, 14 + 6 * wave(u, 2), .5, (0, -.10, -.08), (.02, -.06, -.07), 16, blink_=.15)


f.clip('stun', 1.4, loop=True, fn=stun, follow=FO)


def taunt(p, t, u):                                                                                                               # looks at you, ticks something on the page twice, snaps it with satisfaction
    a = key(t, (0, 0), (.25, 1, 'ease'), (.95, 1), (1.3, 0, 'ease')); k = bump(t, .38, .56) + bump(t, .60, .80); p.rot('head', 12 * a - 20 * bump(t, .80, 1.2), 16 * a, 6 * a); p.rot('chest', 4 * a); p.move('body', y=-.015 * k); [p.rot('eye' + q, 14 * a, 10 * a) for q in 'LR']; pose(p, None, 5 + 24 * bump(t, .86, 1.0), .7 * bump(t, .86, 1.05), (.24 * a, .05 * a + .06 * k, .10 * a), (-.12 * a, .07 * a, .06 * a), -34 * a, 0., (20 * a - 16 * k, 0, 0), blink_=.35 * a * (t < .8))


f.clip('taunt', 1.3, fn=taunt, events=dict(clack=.93), follow=FO)


def die(p, t, u):                                                                                                                 # the seal pops: he flies up, lands on his back, four polished shoes in the air; the last page comes down on him as a blanket
    y = key(t, (0, 0), (.10, -.03), (.38, .72, 'out'), (.70, 0, 'in'), (.82, .07, 'out'), (.92, 0, 'in'), (1.4, 0)); r = key(t, (0, 0), (.10, 6), (.70, -180, 'ease'), (1.4, -180)); g = ss(.55, .75, t); w = ss(.15, .5, t); tw = (np.sin(TAU * 7 * t) * (1 - ss(.95, 1.25, t))) * ss(.7, .8, t); p.move('body', y=y - .16 * g, z=.05 * g); p.rot('body', r); p.rot('chest', 66 * g); p.move('chest', y=.02 * g, z=.05 * g); p.rot('head', -4 * g + 20 * bump(t, .1, .6)); p.rot('tail', 6 * g)
    B = p.world()[0][p.sk.i('body')]; O = p.where('body')
    for n, q in LEG.items(): s = np.sign(q[0]); F = n[0] == 'F'; v = lerp(V3(s * .44, -.34, .31 if F else -.32), V3(s * .26, -.40 + .03 * tw * (1 if n in ('FL', 'BR') else -1) - .05 * F, .24 if F else -.24), w); p.ik('hip' + n, 'shin' + n, 'foot' + n, lerp(p.sk.pos('foot' + n), O + B @ v, ss(.06, .2, t)), B @ V3(s, .5, 0) * (1 if w > .02 else 1)); p.rot('foot' + n, 30 * g)
    A = _ortho(p.world()[0][p.sk.i('chest')]); fl = p.where('chest', V3(0, .60, .30)) + V3(0, .02 + .85 * bump(t, .30, 1.12), .02); c0 = p.where('paper'); z = ss(.12, .34, t); p.c[p.sk.i('paper'), 3:6] = np.linalg.solve(p.world()[0][p.sk.i('chest')], lerp(c0, fl, z) - p.where('chest')) - (P0 - p.sk.pos('chest')); p._w = None; p.face('paper', None, -90 * z - 360 * ss(.2, .95, t) * 0, 0, 0); p.size('page1', 1 + .5 * z, 1 + .55 * z, 1)
    for n, s in (('L', -1), ('R', 1)): h = p.where('arm' + n) + A @ (V3(s * .145, -.14, .24)); p.ik('arm' + n, 'fore' + n, 'hand' + n, lerp(lerp(h, p.where('arm' + n) + A @ V3(s * .26, .10, .10), z * (1 - ss(.8, 1., t))), p.where('chest', V3(-s * .06, .66, .32 + .03 * s)), ss(.8, 1., t)), A @ V3(s * 1., -.3, -.6), flat=False)
    p.rot('jawL', 0, -5 - 30 * w * (1 - g) - 14 * g); p.rot('jawR', 0, 5 + 30 * w * (1 - g) + 14 * g); p.size('maw', 1.1, .4 + w, 1); [(p.rot('lid' + q, 62 * g - 10 * w * (1 - g)), p.rot('low' + q, -34 * g)) for q in 'LR']


f.clip('die', 1.4, fn=die, events=dict(pop=.10, land=.70), follow=[FO[0]] + FO[2:5])


def spawn(p, t, u):                                                                                                               # comes up through the floor jaws first, shakes off the sawdust, straightens the tie
    y = key(t, (0, -1.25), (.30, -.55, 'ease'), (.38, -.50), (.58, .20, 'out'), (.72, 0, 'in'), (1.0, 0)); k = ss(.45, .72, t); p.move('root', y=y); p.rot('body', -52 * (1 - k)); p.rot('tail', 26 * (1 - k)); p.rot('head', 8 * np.sin(TAU * 7 * t) * bump(t, .70, 1.), 12 * np.sin(TAU * 7 * t) * bump(t, .68, 1.)); d = {n: ((0, -.10 * (1 - k), -.10 * (1 - k)) if n[0] == 'B' else (0, .12 * (1 - k), .05 * (1 - k))) for n in LEG}
    O = p.where('root')
    for n in LEG: d[n] = tuple(V3(*d[n]) + (0, y, 0))
    pose(p, d, 6 + 22 * abs(np.sin(TAU * 4 * t)) * (t < .55), .5 * (1 - k), blink_=.8 * bump(t, .68, .95))


f.clip('spawn', 1.0, fn=spawn, events=dict(burst=.38, land=.72), follow=FO, floor=None)
f.hit('tip', 'sphere', .15, tuple(PS - f.sk.pos('tip')), 'weak'); f.hit('tie', 'box', (.15, .34, .12), (0, -.15, .06), 'weak'); f.hit('head', 'sphere', .235, (0, .13, .06), 'soft'); f.hit('tip', 'sphere', .25, (0, .03, -.05)); f.hit('chest', 'box', (.78, .44, .34), (0, .08, .11)); f.hit('body', 'box', (.98, .50, .92), (0, -.17, -.02)); f.hit('head', 'box', (.46, .16, .52), (0, .02, .48), 'soft'); f.hit('head', 'box', (.68, .22, .26), (0, .36, .20), 'soft')
f.point('mouth', 'head', (0, .82, .50), model=True); f.point('paper', 'paper', (0, -.06, .06)); f.point('seal', 'tip', tuple(PS), model=True)
if __name__ == '__main__': f.main()

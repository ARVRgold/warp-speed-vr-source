"""JACK RAT: a rat somebody repaired with a guitar cable. Its tail ends in a jack plug as long as its head, held up like a scorpion's sting. Proud of the plug, afraid of everything else.
Two skins: pale and nervous (pin pupils, ribs), ginger and calm (wide pupils, belly). Moves like a dachshund on springs. Hit: the eyes jump out of step."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))                                   # noqa: E401,E702
from foekit import *                                                                                                              # noqa: F401,F403
import numpy as np

f = Foe('jackrat', 'JACK RATS', 'Two rats, one cable. Do not trip.', floor=1, size=.6, radius=.24, height=.6, tex=1024, pen=.0031, accent='#ff3f8e', stats=dict(hp=45, speed=6), stride=1.2, aim='head', aimLimit=(45, 25), outline=.55, pitch=6.5)
f.bone('root', None, (0, 0, 0)); f.bone('body', 'root', (0, .19, -.02)); f.bone('hips', 'body', (0, .19, -.08)); f.bone('chest', 'body', (0, .19, .04)); f.bone('head', 'chest', (0, .255, .12)); f.bone('jaw', 'head', (0, .235, .20))
TAIL = [(0, .185, -.225), (0, .145, -.315), (0, .175, -.415), (0, .285, -.455), (0, .395, -.415), (0, .455, -.335)]
for i, p in enumerate(TAIL): f.bone('tail%d' % i, 'tail%d' % (i - 1) if i else 'hips', p)
PLUG = np.array([0, .468, -.300]); PDIR = np.array([0, .10, 1.]); PDIR = PDIR / np.linalg.norm(PDIR)
f.bone('plug', 'tail5', PLUG)
for s, S_ in ((-1, 'L'), (1, 'R')): f.bone('ear' + S_, 'head', (s * .070, .345, .12)); f.bone('footF' + S_, 'root', (s * .062, .03, .105)); f.bone('footB' + S_, 'root', (s * .078, .03, -.135))
f.bone('mane', 'chest', (0, .295, .02)); f.bone('mane1', 'hips', (0, .285, -.12)); f.bone('quiff', 'head', (0, .365, .15))

# ---- body: hunched back, a pinched waist, one skull that is too big for it
S = Sculpt(res=.0062, zone='fur', bone='body')
S.add(ell((0, .185, -.135), (.098, .098, .112)), .0, 'fur', 'hips').add(ell((0, .222, -.050), (.074, .074, .105), (12, 0, 0)), .05, 'fur', 'body').add(ell((0, .195, .045), (.080, .088, .085)), .04, 'fur', 'chest').add(ell((0, .152, -.03), (.058, .050, .125)), .03, 'belly', 'body')
S.pair(ell((-.075, .150, -.135), (.045, .082, .070), (0, -8, 8)), .03, 'fur', 'hips').pair(ell((-.058, .150, .072), (.040, .072, .050), (0, 0, 8)), .03, 'fur', 'chest')
S.add(cone((0, .21, .06), (0, .265, .13), .070, .066), .03, 'fur', 'chest')
S.disp(lambda P: .010 * (noise(P * (1, .7, 1), 26, 2, 3) - .5))
f.sculpt('body', S, tris=1050, weights=Soft(.05), wobble=.10, maxedge=.06)
H = Sculpt(res=.0050, zone='fur', bone='head')
H.add(ell((0, .300, .150), (.092, .080, .090))).add(cone((0, .285, .19), (0, .247, .345), .064, .030), .04).pair(ell((-.040, .250, .285), (.036, .028, .045), (0, -12, 0)), .02, 'pale').add(ell((0, .264, .377), (.026, .021, .021)), .006, 'nose').pair(ell((-.055, .262, .19), (.050, .044, .050)), .03)
H.add(cone((0, .214, .185), (0, .202, .295), .040, .026), .0, 'pale', 'jaw').cut(box((0, .226, .30), (.10, .0045, .12), .003, (6, 0, 0)), .006, 'maw', 'head')
H.pair(ell((-.055, .358, .205), (.046, .014, .030), (22, 10, -30)), .012, 'fur')
f.sculpt('head', H, tris=1050, weights=Soft(.012), dens=1.45, wobble=.04)

# ---- face: two eyes of two sizes, four yellow chisels, whiskers of fuse wire
f.eye('eyeL', (-.050, .328, .214), .046, 'head', deg=(-6, -16, 0), flat=.85, iris='#ff3f8e', pupil=.17, irisr=.43, lid='#a8746e', lidopen=48, lidtilt=22, veins=8, both=False, glow=.55, dens=1.7, n=14)
f.eye('eyeR', (.050, .322, .222), .037, 'head', deg=(-4, 18, 0), flat=.85, iris='#ff3f8e', pupil=.19, irisr=.46, lid='#a8746e', lidopen=30, lidtilt=-26, veins=6, both=False, glow=.55, dens=1.7, n=14)
f.add('chisels', same([rounded((.024, .070, .010), .004, at=(s * .0135, .200, .352), deg=(12, 0, s * 4), lines=False) for s in (-1, 1)]), 'tooth', 'head', line=.8, dens=1.3)
f.add('chisels2', same([rounded((.017, .036, .009), .003, at=(s * .010, .222, .318), deg=(-8, 0, s * 5), lines=False) for s in (-1, 1)]), 'tooth', 'jaw', line=.7, dens=1.2)
f.add('whiskersL', same([wire([(-.030, .254 + .010 * i, .335), (-.095, .262 + .034 * i, .345), (-.160, .240 + .055 * i, .310)], .0028, 4, 4) for i in (-1, 0, 1)]), 'copper', 'head', wobble=1., line=.35, contact=0); f.mirror('whiskersL')


def ear(u, v):                                                                                                                    # a dish with a bite taken out of the rim
    a = (u - .5) * TAU * .955; r = .092 * v ** .8 * (1 - .22 * np.exp(-((u - .30) / .035) ** 2) * v ** 3); return np.stack([-np.sin(a) * r * -1, np.cos(a) * r * 1.08 + .070, .030 * (v ** 2) - .012 * np.cos(a * 2) * v], -1)


EAR = sheet(ear, 14, 4, .010, zones=('earin', 'fur')); f.add('earL', EAR.at((-.070, .345, .118), (4, -24, 30)), 'fur', 'earL', wobble=.35, line=.8, contact=.4, dens=1.05); f.mirror('earL')
f.add('ringL', ring((-.150, .372, .128), .020, .0042, 10, 4, (90, 30, 0)), 'steel', 'earL', line=.5, contact=.4)
f.add('cheeksL', merge(*[horn(a, b, r, (0, .008, 0), 5, 3, .5) for a, b, r in (((-.085, .262, .165), (-.150, .235, .150), .024), ((-.088, .290, .140), (-.155, .285, .115), .022), ((-.070, .235, .170), (-.118, .188, .165), .020))]), 'fur', 'head', wobble=.3, line=.7); f.mirror('cheeksL')
f.add('quiff', teeth([(0, .355, .225), (0, .375, .165), (0, .355, .085)], 5, [.055, .100, .085], [(0, 1, .55), (0, 1, .1), (0, 1, -.5)], .021, jitter=.18, k=5, flat=.5, shrink=.1, gap=-.2), 'punk', 'quiff', wobble=.45, line=.8, contact=.6)
f.add('mane', teeth([(0, .278, .055), (0, .292, .0), (0, .292, -.05)], 4, .062, [(0, 1, 0), (0, 1, -.5)], .020, jitter=.2, k=5, flat=.5, shrink=.1, gap=-.2), 'punk', 'mane', wobble=.4, line=.8, contact=.6)
f.add('mane1', teeth([(0, .290, -.075), (0, .278, -.13), (0, .245, -.195)], 4, .055, [(0, 1, -.6), (0, 1, -1.2)], .020, jitter=.2, k=5, flat=.5, shrink=.3, gap=-.2), 'punk', 'mane1', wobble=.4, line=.8, contact=.6)

# ---- feet: rubber legs, long pink toes
for e, x, z, top, ln in (('F', -.062, .105, .165, 1.), ('B', -.078, -.135, .160, 1.35)):
    k = 'foot' + e + 'L'; toes = [horn((x + d * .5, .016, z + .020 * ln), (x + d * 1.5, .006, z + .072 * ln), .0125, (0, .012, 0), 5, 4, .9, .6) for d in (-.020, 0, .020)]
    f.add('leg' + e + 'L', pipe([(x * .82, top, z - (.024 if e == 'F' else .004)), (x * 1.06, .098, z - .016), (x, .034, z - .006)], [.020, .0245, .0165], 7, 5, cap='flat'), 'fur', lambda V, k=k, t=top, b=('hips' if e == 'B' else 'chest'): {b: ss(.045, t - .02, V[:, 1]), k: 1 - ss(.045, t - .02, V[:, 1])}, line=.8, contact=0)
    f.add('paw' + e + 'L', merge(globe((x, .021, z + .004), (.024, .020, .030 * ln), 8, 5), *toes), 'skin', k, line=.8); f.mirror('leg' + e + 'L', 'paw' + e + 'L')

# ---- the tail: gaffer tape where it was spliced on, a fat cable, a plug to be proud of
f.add('splice', turned([(0, -.030), (.030, -.030), (.036, -.020), (.037, .022), (.027, .036), (0, .036)], 10, shape=lambda a, y: 1 + .05 * np.sin(a * 5 + y * 90)).at((0, .176, -.236), R=look((0, -.35, -1))), 'tape', 'tail0', line=.9)
f.add('cable', pipe([(0, .19, -.21)] + TAIL[1:] + [tuple(PLUG - PDIR * .01)], [.0165, .0160, .0155, .0150, .0150, .0150, .0165], 7, 19), 'cable', Chain(['tail%d' % i for i in range(6)] + ['plug'], tuple(PLUG + PDIR * .05), .9), wobble=.15, line=.9)
JACK = [(0, -.012), (.0205, -.012), (.0225, -.004), (.0290, .012), (.0310, .022), (.0310, .092), (.0270, .100), (.0270, .106), (.0190, .108), (.0190, .150), (.0168, .152), (.0168, .158), (.0190, .160), (.0190, .182), (.0165, .185), (.0165, .190), (.0195, .194), (.0205, .204), (.0115, .216), (.0115, .220), (.0170, .230), (0, .254)]
JZ = ['grip'] * 5 + ['steel'] * 3 + ['chrome'] * 1 + ['grip'] * 3 + ['chrome'] + ['grip'] * 3 + ['chrome'] * 5
f.add('plug', turned(JACK, 12, zones=JZ[:len(JACK) - 1]).at(PLUG, R=look(PDIR)), 'chrome', 'plug', line=1., dens=1.5)

# ---- colors
f.coat('fur', '#ead9c0', shade='#8d6a8c', hi='#fffaf0', dots=.85, scuff=0, grime=.25, crease=.8); f.coat('belly', '#f7b9a8', shade='#a85a78', scuff=0, grime=.2); f.coat('pale', '#f3c0b4', shade='#b0607c', scuff=0, grime=0); f.coat('earin', '#ff86a4', shade='#b52e68', scuff=0, grime=0, dots=.9); f.coat('skin', '#ff8fa6', shade='#b8376c', scuff=0, grime=.3)
f.coat('nose', '#ff3f7e', shade='#a3125a', shine=.6, scuff=0); f.coat('maw', '#3a0a1c', light=0, scuff=0, grime=0); f.coat('tooth', '#ffd75a', shade='#c27a1c', shine=.5, scuff=0, grime=0); f.coat('copper', '#f08a3a', shade='#8f3f14', shine=.4, scuff=0); f.coat('punk', '#ff3f8e', shade='#94145a', hi='#ffc0d8', scuff=0, grime=0)
f.coat('tape', '#aeb6bd', shade='#565c78', shine=.12, scuff=.5); f.coat('cable', '#ff3f8e', shade='#8f1258', shine=.45, scuff=.1, grime=.1); f.coat('grip', '#2f2742', shade='#130e1e', shine=.3, scuff=.3); f.coat('steel', '#c9ced6', shade='#5b6280', shine=.7, scuff=.3); f.coat('chrome', '#ffd766', shade='#9a5a1c', hi='#fffbe0', shine=.9, scuff=.2)


@f.under
def pattern(t):
    x, y, z = t.P.T; w = t.at('fur')
    if f.variant == '': t.fill(w * ss(.60, .64, t.noise(15, 2, 4)), '#d9bfae')
    else:                                                                                                                       # ginger, striped like a cushion
        t.fill(w * t.bands(z + .05 * np.abs(x) + .25 * y, .058, .34, .010, 2, 22) * (z < .13) * (y > .15), '#a83a1a')
        t.fill(w * t.at('head') * t.edge(np.abs(x) - .016) * (y > .29), '#a83a1a')
    s, d, a = t.along([(0, .19, -.21)] + TAIL[1:] + [tuple(PLUG)]); c = t.at('cable'); t.fill(c * t.edge(np.abs(np.mod(s / .052 + a / TAU, 1) - .5) * .052 - .008), '#ffd21f' if f.variant == '' else '#fff3d6')      # a woven cable: a thread winds round it


@f.over
def print_(t):
    t.fur('fur', .020, .020, ['#8d6a8c', '#b58a8a', '#ffffff'] if f.variant == '' else ['#7a2416', '#ffb060', '#8f2f1c'], .0013, flow=lambda P: np.stack([0 * P[:, 0], -.35 + 0 * P[:, 0], -1 + 0 * P[:, 0]], 1))
    for s in (-1, 1):
        if f.variant == '':                                                                                                    # ribs, and rings under eyes that never close
            for i, z in enumerate((-.015, .012, .039)): t.stroke([(s * .050, .262, z), (s * .080, .215, z + .008), (s * .062, .160, z + .014)], .0034, '#8d5a86', on='fur')
        for i in range(2): t.stroke([(s * .022, .292 - .010 * i, .272), (s * .050, .276 - .010 * i, .268), (s * .080, .290 - .010 * i, .235)], .0026, '#7a2a5a', on=('fur', 'pale'))
        for a, b in ((.012, .300), (.024, .285), (.018, .270)): t.stroke([(s * (a + .022), .252, b), (s * (a + .0225), .251, b)], .0030, '#7a1f4a', on='pale', taper=(0, 0))
        t.stroke([(s * .068, .355, .12), (s * .110, .395, .135), (s * .135, .425, .145)], .0030, '#b52e68', on='earin'); t.stroke([(s * .085, .372, .12), (s * .125, .378, .135)], .0024, '#b52e68', on='earin')
    t.stitch([(-.055, .272, -.115), (-.025, .284, -.125), (.02, .285, -.130), (.055, .270, -.120)], w=.0032, color='#fff3d6', on='fur', cross=True)
    def plaster(cv):                                                                                                             # first aid
        for d in (38, -38):
            with cv.at((0, 0), 1, d): cv.shape([(-40, -10), (-44, 0), (-40, 10), (40, 10), (44, 0), (40, -10)], '#ffd21f', 2.6)
        with cv.at((0, 0), 1, 38): cv.shape([(-11, -9, 1), (-11, 9, 1), (11, 9, 1), (11, -9, 1)], '#fff3d6', 1.4)
    t.decal((-.098, .185, -.135), (-1, .25, -.1), .100, plaster, on='fur', depth=.05); t.decal((.055, .345, .115), (.55, 1, .1), .070, plaster, on='fur', depth=.04)
    for y in (.02, -.004): t.stroke([(np.cos(a) * .039, .176 + np.sin(a) * .037, -.236 + y) for a in np.linspace(0, TAU, 12)], .0022, '#565c78', on='tape')
    P = lambda h, a, r: PLUG + look(PDIR) @ np.array([np.cos(a) * r, h, np.sin(a) * r])                                         # noqa: E731
    for a in np.arange(9) / 9 * TAU: t.stroke([P(.030, a, .031), P(.084, a, .031)], .0024, '#7a6aa8', on='grip', taper=(0, 0))


@f.skin('b')
def _(f):
    f.coat('fur', '#ee7d2c', shade='#8a2f3a', hi='#ffd08a', dots=.85, scuff=0, grime=.2, crease=.8); f.coat('belly', '#ffe6b8', shade='#c08058', scuff=0, grime=.2); f.coat('pale', '#ffe6b8', shade='#c08058', scuff=0, grime=0); f.coat('punk', '#35dcc4', shade='#0e6a74', scuff=0, grime=0); f.coat('lidL', '#b5481c', scuff=0); f.coat('lidR', '#b5481c', scuff=0); f.coat('nose', '#5a1a3a', shade='#2a0a1c', shine=.6, scuff=0)
    f.eyes = [(n, at, R, r, fl, rgb('#35dcc4'), .66, .46, sl, 0, rg) for n, at, R, r, fl, ir, irr, pu, sl, ve, rg in f.eyes]


# ---- moves
TL = ['tail1', 'tail2', 'tail3', 'tail4', 'tail5']; SW = [(TL, 2.6, .22, .8), (['earL', 'earR'], 4.5, .2), (['quiff', 'mane', 'mane1'], 5., .2)]
FEET = {'FL': (-.062, .03, .105), 'FR': (.062, .03, .105), 'BL': (-.078, .03, -.135), 'BR': (.078, .03, -.135)}


def hands(p, w=1., l=(0, 0, 0), r=None):
    """Front paws leave the floor and hang on the chest (the rat stands up)."""
    for n, d in (('FL', l), ('FR', r or (-l[0], l[1], l[2]))): b = np.array(FEET[n]); t = p.where('chest', b + d); p.move('foot' + n, *((t - b) * w))
    return p


CH_ = ['tail%d' % i for i in range(6)] + ['plug']; NEXT = [f.sk.pos(b) for b in CH_[1:]] + [PLUG + PDIR]; SEG = [b - f.sk.pos(a) for a, b in zip(CH_, NEXT)]


def tail(p, angles, w=1., long=1.):
    """Lays the tail out in the world: one angle per piece (0 up, 90 forward, -90 back), w = how much, long = stretch."""
    G = p.world()[0][p.sk.i('hips')]; G = G / np.linalg.norm(G, axis=0); last = 0.
    for i, (b, d, a) in enumerate(zip(CH_, SEG, angles)):
        v = G.T @ np.array([0, np.cos(np.radians(a)), np.sin(np.radians(a))]); q = np.degrees(np.arctan2(v[2], v[1]) - np.arctan2(d[2], d[1])); q = last + (q - last + 180) % 360 - 180 if i else (q + 180) % 360 - 180; k = p.sk.i(b); p.c[k, 0] = p.c[k, 0] * (1 - w) + (q - last) * w; last = q
        if i: p.move(b, *(SEG[i - 1] * (long - 1) * w))
    return p


def shiver(p, t, a=1.): p.rot('body', .8 * a * np.sin(t * TAU * 9), 0, 1.2 * a * np.sin(t * TAU * 7)); p.rot('head', 0, 0, 1.6 * a * np.sin(t * TAU * 8)); return p                                       # noqa: E302,E704


def idle(p, t, u):                                                                                                                # sniffs left, sniffs right, up on its hands, never still
    k = key(u, (0, -1), (.10, -1), (.18, 1, 'back'), (.45, 1), (.55, -.4, 'back'), (.82, -.4), (.92, -1, 'back'), (1, -1)); p.squash('body', 1 + .03 * wave(u, 3)); p.rot('head', -4 + 5 * abs(wave(u, 6)) * .6, 24 * k, -9 * k); p.rot('jaw', 3 + 4 * wave(u, 6)); p.rot('earL', 0, 0, 16 * bump(u, .30, .38)); p.rot('earR', 0, 0, -18 * bump(u, .62, .72)); p.rot('lidR', 60 * bump(u, .70, .77)); p.rot('lidL', 70 * bump(u, .72, .79)); shiver(p, u * 2, .35)
    p.rot('tail0', 0, 9 * wave(u, 1)); p.rot('tail2', 0, 10 * wave(u, 1, .2)); p.rot('tail3', 5 * wave(u, 2), 8 * wave(u, 1, .3)); p.rot('plug', 6 * wave(u, 2, .1)); p.move('footFR', y=.018 * bump(u, .48, .58))


f.clip('idle', 2., loop=True, fn=idle, follow=SW)


def gallop(p, t, u, taut=0.):
    for n, ph in (('BL', .02), ('BR', .10), ('FL', .50), ('FR', .58)): z, y, on = stride(u, 1.2, .085, .32, ph); p.move('foot' + n, z=np.clip(z * .82, -.17, .17) if not on else z * 1., y=y); p.rot('foot' + n, 0 if on else 34 * np.sin(np.pi * ((u + ph) % 1. - .32) / .68))
    c = np.cos(TAU * (u - .08)); p.move('body', y=.030 + .034 * np.sin(TAU * (u * 2 - .1)), z=.02 * c); p.size('body', 1 - .05 * c, 1 - .05 * c, 1 + .15 * c); p.rot('body', 11 * np.sin(TAU * (u - .12))); p.rot('hips', -16 * c); p.rot('chest', 13 * c); p.rot('head', -9 * c - 8 * np.sin(TAU * (u - .12)) - 6 * taut); p.rot('jaw', 9 + 6 * c)
    for s in 'LR': p.rot('ear' + s, -46 - 10 * c, 0, 0)
    p.rot('quiff', -16); p.rot('mane', -12); p.rot('mane1', -10); p.rot('tail0', 14 + 6 * c - 6 * taut); p.rot('tail1', -10 * np.cos(TAU * (u - .2))); p.rot('tail2', -10 * np.cos(TAU * (u - .3)) * (1 - taut)); p.rot('plug', 10 * np.cos(TAU * (u - .4)) * (1 - taut))


f.clip('move', .4, loop=True, fn=gallop, events=[(.02, 'step'), (.22, 'step')], follow=SW[1:])


def pull(p, t, u):                                                                                                                # the cable is tight: low, leaning into it, the plug drags out sideways
    gallop(p, t, u, 1.); p.move('body', y=-.018); w = 3 * wave(u, 2); tail(p, (-84 + w, -80 - w, -76 + w, -78 - w, -80 + w, -82 - w, -84 + 2 * w), 1., 1.12); p.rot('lidL', -14); p.rot('lidR', -14); p.rot('jaw', 14); p.rot('body', 3 * wave(u, 2, .1))


f.clip('pull', .4, loop=True, fn=pull, events=[(.02, 'step'), (.22, 'step'), (.32, 'spark')], follow=SW[1:])
f.clip('spawn', .9, keys={0: 'root y.02 z-.30 q.55 rx-20; body rx-18; head rx-30; tail0 rx40', .25: ('root y.42 z-.06 rx10 q1.18; body sz1.12; head rx-16; jaw rx26; footF* y-.05; footB* y-.05; tail0 rx-30', 'out'), .45: ('root y0 q.62; body rx4; head rx22; jaw rx-2; ear* rx-40', 'in'), .62: ('root q1.12; head rx-16; jaw rx20', 'back'), .9: 'root q1'}, fn=lambda p, t, u: (p.rot('body', 0, 0, 16 * np.sin(t * 52) * bump(t, .50, .86)), p.rot('head', 0, 22 * np.sin(t * 52 + 1) * bump(t, .50, .86))), events=dict(step=.05, land=.45), follow=SW)
f.clip('hurt', .25, keys={0: 'jaw rx3', .08: ('body y.05 rx-16 rz10 q.86; head rx-26 ry18 rz16; jaw rx30; eyeL s1.28; eyeR s1.1; lid* rx-26; footF* y.03; footB* y.03; quiff s1.3; tail0 rx-24', 'out'), .25: 'jaw rx3'}, follow=SW)
f.clip('stun', 1.4, loop=True, fn=lambda p, t, u: p.add('body y-.05 rx6; head rx16; jaw rx20; lidL rx40; lidR rx10; footFL x-.03 z.02; footFR x.03 z.02; footBL x-.03; footBR x.03; ear* rz-34; tail0 rx-20').rot('head', 10 * wave(u, 1), 14 * wave(u, 1, .25), 16 * wave(u, 1, .1)).rot('body', 0, 6 * wave(u, 1), 7 * wave(u, 1, .3)).rot('eyeL', 32 * wave(u, 2), 32 * wave(u, 2, .25)).rot('eyeR', 32 * wave(u, 2, .5), 32 * wave(u, 2, .75)).rot('tail2', 0, 16 * wave(u, 1)).rot('plug', 0, 18 * wave(u, 2)), follow=SW)


def upright(p, k, lean=-52):                                                                                                      # stands on its hind feet
    p.move('body', y=.075 * k, z=-.080 * k); p.rot('body', lean * k); p.rot('head', (-lean - 8) * k); return p


def taunt(p, t, u):                                                                                                               # stands up, polishes the plug, sticks its teeth out
    k = key(t, (0, 0), (.22, 1, 'back'), (.95, 1), (1.2, 0)); upright(p, k); r = .020 * np.sin(t * 34) * bump(t, .25, .95); tail(p, (-58, -30, 0, 6, 20, 56, 84 + 26 * np.sin(t * 17)), min(max(k, 0), 1), 1 + .5 * k); p.rot('jaw', 26 * k); p.rot('head', -6 * k, 0, 12 * np.sin(t * 17) * k); p.rot('lidL', 24 * k); p.rot('lidR', 40 * k); hands(p, k, (-.02, .09 + r, .07), (.02, .09 - r, .07)); p.squash('body', 1 + .04 * np.sin(t * 34) * k)


f.clip('taunt', 1.2, fn=taunt, follow=SW)
f.clip('die', 1., keys={0: 'jaw rx3', .12: ('body y.16 q1.1 rx-10; head rx-30; jaw rx36; eye* s1.25; lid* rx-30; footF* y.10; footB* y.10; quiff s1.5; mane s1.5; mane1 s1.5; ear* rz40; tail0 rx-40', 'snap'), .32: ('body y.18 rz70; head rx-20; jaw rx30; eye* s1.25; lid* rx-30; footF* y.14; footB* y.14; quiff s1.5; mane s1.5; tail0 rx-50', 'out'), .55: ('body y-.075 rz176 q.86; head rx-14; jaw rx24; footF* y.13; footB* y.13; tail0 rx-10; tail1 rx-30; tail2 rx-60; tail3 rx-40', 'in'), 1.: 'body y-.085 rz180 q.80; head rx-16 rz8; jaw rx20; footF* y.12; footB* y.12; lidL rx95; lidR rx60'}, fn=lambda p, t, u: tail(p, (-138, -126, -98, -90, -90, -90, -91), ramp(t, .35, .60)) and [p.move('foot' + n, x=(-1 if n[1] == 'L' else 1) * .012, y=.010 * np.sin(t * 60 + i * 2) * bump(t, .5, .95), z=.012 * np.sin(t * 60 + i) * bump(t, .5, .95)) for i, n in enumerate(FEET)] and p.rot('body', 0, 0, 5 * np.sin(t * 90) * bump(t, 0, .45)), events=dict(zap=.10, land=.55), follow=[(TL[2:], 3., .3, .4)])


# zap: up on its hind feet, every hair on end, the plug swings over its head and stares at you; then it plugs itself into the floor
def charge(p, t, k, buzz):
    upright(p, k, -62); p.move('body', y=.02 * k); p.add('ear* rz-34 s1.15; eyeL s1.18; eyeR s1.12; lid* rx-26; jaw rx34', k); p.size('quiff', 1 + .75 * k); p.size('mane', 1 + .9 * k); p.size('mane1', 1 + .9 * k); p.squash('body', 1 + .10 * k); j = np.sin(t * TAU * 10); hands(p, k, (-.105, .065, .0)); w = 5 * j * buzz; tail(p, (-52, -26 + w, 2 - w, 6 + w, 18 - w, 62 + w, 100 - 2 * w), min(max(k, 0), 1), 1 + .62 * k); p.rot('body', 0, 0, 3.4 * j * buzz); p.rot('head', 0, 0, -5 * j * buzz); p.size('mane', 1 + .15 * j * buzz)


f.clip('tell_zap', .7, fn=lambda p, t, u: charge(p, t, key(t, (0, 0), (.12, -.22, 'out'), (.38, 1, 'back'), (.7, 1)), ramp(t, .30, .45) * (1 - ramp(t, .60, .70))), events=[(.36, 'spark'), (.50, 'spark'), (.62, 'spark')], follow=[(['earL', 'earR'], 4.5, .2)])


def zap(p, t, u):                                                                                                                 # drops on its paws, the plug stabs forward over its head
    k = key(t, (0, 1), (.13, 0, 'in')); c = key(t, (.03, 0), (.14, 1, 'in'), (.42, 1), (.75, 0)); b = bump(t, .13, .50); charge(p, t, k, 0); p.add('body y-.020 z.04 rx9; hips rx-10; chest rx12; head rx8; jaw rx36; lid* rx-20; footBL z-.05; footBR z-.05; footFL x-.03 z.04; footFR x.03 z.04; ear* rx-34', c); j = np.sin(t * TAU * 10); p.rot('body', 0, 0, 5 * j * b); p.rot('head', 0, 7 * j * b, 0); p.size('quiff', 1 + .6 * b); p.size('mane', 1 + .8 * b); p.size('mane1', 1 + .8 * b); p.squash('body', 1 + .08 * j * b); w = 4 * j * b
    if c > 0: tail(p, (-20, 14 + w, 52 - w, 84 + w, 96 - w, 100 + w, 102 - w), c, 1.45)


f.clip('do_zap', .8, fn=zap, events=[(.14, 'strike'), (.26, 'spark'), (.38, 'spark')], follow=[(['earL', 'earR'], 4.5, .2)])

f.hit('body', 'capsule', (.13, .30), (0, .0, -.02)); f.hit('hips', 'sphere', .15, (0, -.02, -.05)); f.hit('chest', 'sphere', .14, (0, -.04, .03)); f.hit('head', 'sphere', .165, (0, .055, .07), 'weak'); f.hit('jaw', 'sphere', .09, (0, .01, .12)); f.hit('tail3', 'capsule', (.09, .40), (0, .02, .04)); f.hit('plug', 'sphere', .12, (0, .01, .10))
f.point('tail', 'plug', tuple(PLUG + PDIR * .245), model=True); f.point('mouth', 'jaw', (0, .225, .36), model=True); f.point('knot', 'tail0', (0, .176, -.236), model=True)

if __name__ == '__main__': f.main()

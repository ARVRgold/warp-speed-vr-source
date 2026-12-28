"""TAXIDERMY: a taxi, stuffed. Above the seam he is a cab, below it he is plush; the hood is a moose's muzzle, the grille his teeth, the headlights glass eyes, and he wears antlers with lamps on them. He gallops on four tires.
Yellow rings hang on his doors: hook one and he turns round; then you see the glowing meter on his rump."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))                                                    # noqa: E401,E702
from _f9 import *                                                                                                                 # noqa: F401,F403

f = Foe('taxidermy', 'TAXIDERMY', 'Stuffed, mounted, and still on the clock.', floor=FLOOR, size=2.8, radius=1.2, height=2.6, tex=1024, pen=.0125, accent='#ff8a1e', stats=dict(hp=620, speed=3.2), stride=2.0, aim='front', aimLimit=(20, 12), outline=1.5, pitch=6.5); manyhits()
WR = .27; FT = dict(FL=V3(-.50, WR, .86), FR=V3(.50, WR, .86), BL=V3(-.50, WR, -.98), BR=V3(.50, WR, -.98))
f.bone('root', None, (0, 0, 0)); f.bone('body', 'root', (0, 1.10, -.45)); f.bone('front', 'body', (0, 1.20, .50)); f.bone('head', 'front', (0, 1.25, 1.00)); f.bone('jaw', 'head', (0, 1.06, 1.02)); f.bone('meter', 'body', (0, 1.56, -1.05)); f.bone('flag', 'meter', (.21, 1.76, -1.24)); f.bone('sign', 'body', (0, 2.02, -.10)); f.bone('tailp', 'body', (0, 1.26, -1.38)); f.bone('tag', 'front', (-.50, 1.86, .30))
for s, q in ((-1, 'L'), (1, 'R')):
    f.bone('horn' + q, 'front', (s * .30, 1.98, .28)); f.bone('ear' + q, 'front', (s * .50, 1.84, .34)); f.bone('door' + q, 'body', (s * .66, 1.28, .42)); f.bone('ring' + q, 'door' + q, (s * .755, 1.40, -.14))
    for e, z, par, k in (('F', .86, 'front', .05), ('B', -.98, 'body', -.05)): f.bone('leg' + e + q, par, (s * .50, 1.02, z)); f.bone('shin' + e + q, 'leg' + e + q, (s * .50, .64, z + k)); f.bone('foot' + e + q, 'shin' + e + q, (s * .50, WR, z))

BW = lambda V: (lambda k: dict(body=1 - k, front=k))(ss(.25, .80, V[:, 2]))                                                         # noqa: E731   a car that bends like a pillow
def HW(V): k = ss(.25, .80, V[:, 2]); h = ss(.98, 1.28, V[:, 2]) * k; return dict(body=1 - k, front=k - h, head=h)                  # noqa: E302,E704


S = Sculpt(res=.024, zone='plush', bone='body'); S.add(box((0, 1.08, -.27), (.64, .24, 1.08), .17)).add(box((0, 1.38, -.27), (.655, .20, 1.10), .13), .02, 'taxi').add(box((0, 1.76, -.27), (.56, .26, .62), .14), .06, 'taxi').add(box((0, 1.745, -.27), (.575, .150, .635), .10), .01, 'glass')
[S.pair(box((-.545, 1.745, z), (.050, .19, .045), .02), .01, 'taxi') for z in (-.24,)]; [S.pair(box((-.50, 1.745, z), (.085, .19, .070), .03), .01, 'taxi') for z in (-.86, .32)]
S.add(ell((0, 1.36, .92), (.54, .25, .46)), .10, 'taxi').add(ell((0, 1.21, 1.30), (.43, .27, .42)), .10, 'plush').add(ell((0, 1.30, 1.55), (.36, .20, .20)), .08, 'plush'); S.pair(ell((-.19, 1.385, 1.66), (.095, .075, .075)), .04, 'plush').pair(ell((-.195, 1.37, 1.735), (.050, .036, .030), (0, 0, -20)), .008, 'maw', op=1) if False else S.pair(ell((-.19, 1.385, 1.66), (.095, .075, .075)), .04, 'plush')
[S.cut(ell((x, 1.375, 1.735), (.050, .036, .034)), .010, 'maw') for x in (-.20, .20)]; S.cut(box((0, .915, 1.45), (.60, .125, .52), .05), .03, 'maw')
S.welt(plane((0, 1, 0), 1.205), .010, .012); f.sculpt('hull', S, tris=2500, weights=HW, contact=.6)
f.add('jawline', pipe([(-.50, 1.01, .98), (-.47, .955, 1.30), (-.27, .935, 1.60), (0, .930, 1.68), (.27, .935, 1.60), (.47, .955, 1.30), (.50, 1.01, .98)], .072, 9, 17, flat=1.3, up=(0, 1, 0)), 'chrome', 'jaw', line=1., contact=.5); f.add('floor', plate([(-.46, .98), (-.43, 1.30), (-.25, 1.58), (0, 1.65), (.25, 1.58), (.43, 1.30), (.46, .98)], .030, .006, at=(0, .945, 0), deg=(90, 0, 0)), 'maw', 'jaw', line=0, contact=.2)
f.add('tongue', pipe([(0, .975, 1.05), (0, 1.02, 1.35), (0, 1.075, 1.60), (.02, 1.02, 1.80), (.03, .84, 1.85)], [.040, .045, .045, .040, .026], 8, 9, flat=3.4, up=(0, 1, 0)), 'tongue', 'jaw', line=.9, contact=.3)
f.add('grille', same([rounded((.082, .150, .050), .016, at=(np.sin(a) * .40, 1.030, 1.16 + np.cos(a) * .46), deg=(0, np.degrees(a) * .8, 0)) for a in np.radians((-72, -48, -24, 0, 24, 48, 72))]), 'teeth', 'head', line=.9, contact=.4)
f.eye('eyeL', (-.345, 1.560, 1.06), .175, 'front', deg=(-3, -6, 0), iris='#ffb42a', pupil=.46, irisr=.70, white='#fffbe0', lid='#ff8a2a', lidopen=30, lidtilt=14, glow=.85, n=14, dens=1.3); c = f.coats_['lidL']; c.shine = 0; c.line = 0; c.crease = 0; c.ao = 0; c.dots = .2; c.solid = 0; c.glow = .2; f.get('eyeL').contact = 0; puffy(f)
f.add('socketL', ring((-.345, 1.560, 1.065), .185, .030, 18, 6, deg=(87, -6, 0)), 'chrome', 'front', line=.9, contact=.4); f.mirror('socketL')

# ---- the doors, with rings to hook
f.add('doorL', merge(rounded((.080, .640, .800), .035, at=(-.690, 1.285, .02), taper=1.)), 'door', 'doorL', line=1., contact=.5, dens=1.05); f.add('ringL', merge(ring((-.780, 1.27, -.14), .125, .028, 16, 7, deg=(0, 0, 84)), turned([(0, 0), (.060, 0), (.060, .020), (.036, .034), (.030, .070), (0, .074)], 10, at=(-.728, 1.40, -.14), axis=(-1, 0, 0))), 'yellow', 'ringL', line=.9, contact=.4); f.add('inL', rounded((.020, .56, .70), .008, at=(-.652, 1.285, .02)), 'maw', 'body', line=0, contact=.2); f.mirror('doorL', 'ringL', 'inL')
f.add('puffs', same([globe((s * x, y, z), (r * .7, r, r), 7, 5) for s in (-1, 1) for x, y, z, r in ((.640, 1.20, -.12, .115), (.640, 1.38, .10, .105), (.645, 1.17, .16, .100))]), 'stuff', 'body', line=.8, contact=.2)
f.add('burst', same([globe(q, (r, r * .85, r), 8, 5) for q, r in (((.36, 1.99, -.70), .125), ((.47, 1.93, -.60), .10), ((.27, 2.02, -.60), .09), ((-.62, 1.26, -1.12), .12), ((-.60, 1.36, -1.22), .10), ((-.62, 1.16, -1.22), .09))]), 'stuff', 'body', line=.9, contact=.3)

# ---- antlers, ears, a label on a string, the roof lamp
OUT = [(-.52, 2.04), (-.76, 2.00), (-1.02, 2.06), (-1.32, 2.22), (-1.15, 2.26), (-1.33, 2.46), (-1.09, 2.40), (-1.14, 2.64), (-.95, 2.46), (-.89, 2.68), (-.78, 2.42), (-.64, 2.54), (-.62, 2.26), (-.50, 2.16)]
f.add('hornL', merge(pipe([(-.26, 1.95, .28), (-.42, 2.05, .29), (-.60, 2.10, .30)], [.075, .070, .080], 8, 4), plate(OUT[::-1], .075, .022, at=(0, 0, .30)), horn((-.50, 2.08, .32), (-.62, 2.28, .72), .052, n=6, rows=4)), 'antler', 'hornL', line=1.1, contact=.5)
f.add('bulbL', same([globe((x, y, z), (.052, .058, .052), 8, 6) for x, y, z in ((-1.34, 2.235, .30), (-1.35, 2.48, .30), (-1.15, 2.67, .30), (-.89, 2.71, .30), (-.63, 2.30, .75))]), 'bulb', 'hornL', line=.8, contact=.4); f.add('earL', sheet(lambda u, v: np.stack([-.46 - .36 * v, 1.84 + .02 * v - .05 * np.sin(np.pi * v) + (u - .5) * .21 * np.sin(np.pi * np.clip(.18 + .82 * v, 0, 1)) ** .8, .30 - .06 * v + (u - .5) * .12 * np.sin(np.pi * np.clip(.18 + .82 * v, 0, 1)) ** .8], 1), 4, 6, .040, zones=('plush', 'inner')), 'plush', 'earL', line=.9, contact=.5, wobble=lambda V: .5 * ss(.5, .8, np.abs(V[:, 0]))); f.mirror('hornL', 'bulbL', 'earL')
f.add('tag', merge(pipe([(-.60, 1.80, .36), (-.64, 1.72, .42), (-.64, 1.62, .43)], .009, 5, 4), plate([(-.075, 0), (-.045, .04), (.045, .04), (.075, 0), (.075, -.24), (-.075, -.24)], .014, .003, at=(-.64, 1.59, .435), deg=(0, -20, 6))), 'card', 'tag', line=.7, contact=.3)
f.add('sign', rounded((.46, .165, .17), .045, at=(0, 2.105, -.10)), 'sign', 'sign', line=1., contact=.5); f.add('signfoot', rounded((.38, .05, .13), .015, at=(0, 2.025, -.10)), 'chrome', 'sign', line=.8, contact=.4)

# ---- the meter on the rump, the flag, a tail that is an exhaust
MR = lambda m: m.at(pos=(0, -1.62, 1.18)).at(deg=(34, 0, 0)).at(pos=(0, 1.66, -1.20))                                              # noqa: E731   looks backward and up
f.add('meter', MR(merge(rounded((.44, .40, .22), .05, at=(0, 1.70, -1.20)), rounded((.36, .28, .05), .02, at=(0, 1.715, -1.315)), turned([(0, 0), (.060, 0), (.066, .02), (.050, .045), (0, .05)], 10, at=(0, 1.895, -1.20)))), 'hot', 'meter', line=1., contact=.4); f.add('stand', MR(rounded((.30, .14, .16), .03, at=(0, 1.47, -1.18))), 'chrome', 'meter', line=.9, contact=.5)
f.add('flag', MR(merge(pipe([(.21, 1.72, -1.20), (.28, 1.74, -1.20), (.30, 1.98, -1.20)], .016, 6, 6), plate([(0, 0), (.17, .03), (.17, .13), (0, .16)], .024, .006, at=(.30, 1.94, -1.20)))), 'chrome', 'flag', line=.8, contact=.3); f.add('tailp', pipe([(0, 1.18, -1.28), (0, 1.22, -1.46), (0, 1.34, -1.55), (0, 1.46, -1.55)], [.062, .058, .058, .075], 9, 8, cap='flat'), 'chrome', 'tailp', line=.9, contact=.5)
f.add('plume', same([globe((0, 1.18, -1.40), (.13, .12, .13), 9, 6)]), 'stuff', 'tailp', line=.9, contact=.4)

# ---- legs of plush, tires for hooves
f.add('legFL', pipe([(-.46, 1.10, .84), (-.50, .90, .87), (-.50, .64, .90), (-.50, .44, .875), (-.50, .30, .86)], [.215, .200, .150, .125, .120], 9, 10), 'plush', Chain(['legFL', 'shinFL', 'footFL'], (-.50, .0, .86), .7), line=1., contact=.6); f.add('cuffFL', ring((-.50, .52, .875), .135, .040, 12, 6), 'cuff', 'shinFL', line=.9, contact=.5)
f.add('legBL', pipe([(-.46, 1.12, -.94), (-.50, .90, -.99), (-.50, .64, -1.03), (-.50, .44, -1.0), (-.50, .30, -.98)], [.245, .225, .155, .125, .120], 9, 10), 'plush', Chain(['legBL', 'shinBL', 'footBL'], (-.50, .0, -.98), .7), line=1., contact=.6); f.again('cuffFL', 'cuffBL', 'shinBL', pos=(0, 0, -1.87))
f.add('tireFL', turned([(0, -.085), (.130, -.085), (.150, -.105), (.225, -.112), (.258, -.090), (.270, -.040), (.270, .040), (.258, .090), (.225, .112), (.150, .105), (.130, .085), (0, .085)], 18, at=(-.50, WR, .86), axis=(-1, 0, 0), zones=['hub'] + ['tire'] * 9 + ['hub']), 'tire', 'footFL', line=1., contact=.6); f.again('tireFL', 'tireBL', 'footBL', pos=(0, 0, -1.84)); f.mirror('legFL', 'legBL', 'cuffFL', 'tireFL')
for n, b in (('cuffFL', 'shinBR'), ('tireFL', 'footBR')): f._copy(f.get(n), n[:4] + 'BR', lambda m, n=n: m.at(pos=(0, 0, -1.87 if n == 'cuffFL' else -1.84)).flip(), True).weights = b

f.get('grille').mesh.lines = []; f.get('grille').contact = 0; N0 = dict(grime=0, scuff=0); f.coat('taxi', '#ff8a1e', shade='#a0225a', hi='#fff0a8', shine=.40, glow=.06, grime=.1, scuff=.35); f.coat('door', '#ffb04a', shade='#b03a5a', hi='#fff4c0', shine=.30, glow=.08, grime=.1, scuff=.35); f.coat('plush', '#7a2a6a', shade='#2c0f4a', hi='#e88ab8', shine=0, glow=.05, grime=0, scuff=0); f.coat('inner', '#ff9ab0', shade='#a83a7a', **N0); f.coat('glass', '#1a6a8a', shade='#0c1f5a', hi='#b8fff4', shine=.55, glow=.12, **N0); f.coat('chrome', '#d4d0ff', shade='#4a3fa8', hi='#ffffff', shine=.7, glow=.06, **N0); f.coat('teeth', '#fff8e8', shade='#c890c0', hi='#ffffff', shine=.5, glow=.35, ao=0, crease=0, dots=.2, solid=0, line=0, **N0); f.coat('maw', '#5a0a3a', shade='#26041c', light=0, glow=.06, **N0)
f.coat('tongue', '#ff6aa0', shade='#a82a6a', hi='#ffd8ea', shine=.4, glow=.10, **N0); f.coat('stuff', '#fffdf4', shade='#a89ae8', hi='#ffffff', glow=.35, ao=.6, **N0); f.coat('antler', '#ffe6b8', shade='#a85a7a', hi='#ffffff', shine=.10, glow=.10, grime=.1, scuff=.1); f.coat('bulb', '#5affd0', shade='#1aa8a8', hi='#ffffff', shine=.4, glow=.9, ao=.1, line=.6, **N0); f.coat('card', '#fff0d0', shade='#b88ac0', glow=.15, **N0); f.coat('sign', '#fff6d8', shade='#e0b070', hi='#ffffff', glow=.85, ao=.2, line=.7, **N0)
pink(f, 'hot'); yellow(f, 'yellow'); f.coat('cuff', '#e87ab0', shade='#7a2a7a', hi='#ffe0f0', **N0); f.coat('tire', '#3a2a78', shade='#140c38', hi='#a098ff', shine=.15, grime=.2, scuff=.3); f.coat('hub', '#5ae8e0', shade='#1a6a9a', hi='#ffffff', shine=.6, glow=.12, **N0)


@f.under
def pattern(t):
    P = t.P; X, Y, Z = P.T; a = np.abs(X); m = t.at('taxi') * (Y > 1.27) * (Y < 1.43) * ((a > .55) | (Z < -1.2)) * (Z < .62); q = np.where(a > .55, Z, X); t.fill(m, '#fff4dc'); t.fill(m * (np.mod(np.floor(q / .08) + np.floor((Y - 1.27) / .08), 2) < 1), '#2a1458')
    d = t.at('door'); t.fill(d * (Y > 1.27) * (Y < 1.43), '#fff4dc'); t.fill(d * (Y > 1.27) * (Y < 1.43) * (np.mod(np.floor(Z / .08) + np.floor((Y - 1.27) / .08), 2) < 1), '#2a1458'); s = t.at('sign'); t.fill(s * (np.abs(Y - 2.105) < .042) * (np.mod(np.floor(X / .042) + np.floor((Y - 2.063) / .042), 2) < 1), '#ff8a1e')
    g = t.at('glass'); t.fill(g * (np.mod((np.where(a > .5, Z, X) + Y * .7) / .55, 1) < .16), '#5ad8e8'); n = t.noise(16, 2, 5); p = t.at('plush'); t.fill(p * (n > .60), '#94397e'); k = t.at('hot'); t.fill(k * (np.mod((Y - Z * .6) / .11, 1) < .14) * (a < .15), '#ffd0ea')
    h = t.at('hub'); [t.fill(h * t.edge(np.abs(np.hypot(P[:, 1] - WR, Z - .86) - .075) - .012), '#1a4a8a')]; w = t.at('tire'); an = np.arctan2(Y - WR, Z - .86); r = np.hypot(Y - WR, Z - .86); t.fill(w * (r > .255) * (np.mod(an / TAU * 26 + np.abs(a - .5) * 6, 1) < .28), '#150b3a'); c = t.at('card'); [t.fill(c * t.line(Y - y, .006) * (np.abs(X + .64) < .05), '#7a5ab0') for y in (1.50, 1.46, 1.42)]


@f.over
def ink(t):
    lids(t, f, color='#ff8a2a', lines=()); rr = np.random.RandomState(4); G = t.at('plush')
    for s in (-1, 1): t.stitch([(s * .66, 1.205, -1.2), (s * .665, 1.205, -.6), (s * .665, 1.205, .2), (s * .62, 1.21, .75)], w=.011, color='#ffe0c0')
    t.stitch([(0, 1.62, .85), (0, 1.56, 1.15), (0, 1.50, 1.45), (0, 1.42, 1.72)], w=.010, color='#ffe0c0'); t.stitch([(-.55, 1.0, -1.32), (-.1, 1.05, -1.36), (.45, 1.0, -1.34)], w=.011, color='#ffe0c0')
    P = t.P; n = np.mod(P[:, 0] * 37 + P[:, 2] * 53, 1); k = np.abs(np.mod(P[:, 1] / .05 + np.sin(P[:, 0] * 90) * .3 + np.sin(P[:, 2] * 83) * .3, 1) - .5); t.fill(G * (k < .07) * (np.mod(np.floor(P[:, 0] / .035) + np.floor(P[:, 2] / .035) + np.floor(P[:, 1] / .05), 3) < 1) * .55, '#c0609a')


# ================================================================================================ moves
class Beast(Puppet):
    def on(s, p, v):
        if isinstance(v, dict): v = s.vec(v)
        g = {k: v[s.C[i]:s.C[i + 1]] for i, k in enumerate(s.K)}; p.rot('root', *g['rt']); p.move('body', *g['hip']); p.rot('body', *g['hr']); p.rot('front', *g['br']); p.rot('head', *g['hd']); p.rot('jaw', g['jaw'][0]); A, T = p.world(); R, O = A[0], T[0]; Ro = R / np.cbrt(np.linalg.det(R))
        for e in ('F', 'B'):
            for q in 'LR': p.ik('leg' + e + q, 'shin' + e + q, 'foot' + e + q, O + R @ g[e + q], Ro @ V3(0, 0, 1 if e == 'F' else -1), flat=False); p.face('foot' + e + q, Ro @ rot((g['sp'][0] if e == 'B' else g['sp'][1], g['st'][0] if e == 'F' else 0, 0)))
        for q, x in (('L', -1), ('R', 1)): p.rot('horn' + q, g['hn'][0], 0, x * g['hn'][1]); p.rot('ear' + q, 0, 0, x * g['ea'][0]); p.rot('lid' + q, g['lid'][0]); p.rot('eye' + q, -g['look'][1], g['look'][0]); p.rot('door' + q, 0, g['d' + q][0], 0); p.rot('ring' + q, 0, 0, g['rg'][0] * x)
        p.rot('flag', 0, 0, g['fl'][0]); p.rot('tailp', g['tp'][0], g['tp'][1]); return p


R_ = Beast(dict(rt=[0, 0, 0], **{k: v for k, v in FT.items()}, sp=[0., 0.], st=[0.], hn=[0., 0.], ea=[0.], lid=[0.], look=[0., 0.], dL=[0.], dR=[0.], rg=[0.], fl=[0.], tp=[0., 0.]))
mk, on, track = R_.mk, R_.on, R_.track; I0 = mk(); FO = [(['tag'], 2.6, .25, .9), (['ringL'], 2.4, .3, .6), (['ringR'], 2.4, .3, .6), (['earL'], 3.2, .3, .5), (['earR'], 3.2, .3, .5)]; at_ = lambda k, d: FT[k] + np.asarray(d, float)                                                 # noqa: E731


def idle(p, t, u): s, c = np.sin(TAU * u), np.cos(TAU * u); on(p, mk(hip=[0, -.02 + .018 * np.sin(2 * TAU * u), 0], hr=[.8 * s, 0, 0], br=[1.2 * c, 5 * s, 0], hd=[3 * np.sin(TAU * 2 * u), 4 * s, 0], jaw=5 + 6 * abs(np.sin(TAU * u)), ea=8 * np.sin(TAU * 3 * u) * bump(u, .5, .9), look=[10 * np.sin(TAU * u + .4), 0], tp=[6 * s, 10 * np.sin(2 * TAU * u)], fl=3 * s)); p.size('body', 1 + .006 * np.sin(TAU * 12 * u)); blink(p, u, .22, .28, 58); blink(p, u, .66, .71, 58)
f.clip('idle', 2.4, loop=True, fn=idle, follow=FO)                                                                                # noqa: E305


def gait(u, L, lift, duty, ph, mid=0.):
    g = {}
    for k, a in ph.items(): z, y, down = stride(u, L, lift, duty, a); g[k] = FT[k] + (0, y, z + mid)
    return g


def trot(p, t, u): s, c = np.sin(TAU * u), np.cos(TAU * u); b = abs(np.sin(TAU * u + .3)); on(p, mk(hip=[.03 * s, -.06 + .09 * b, 0], hr=[1.5 * np.sin(2 * TAU * u), 0, 2.5 * s], br=[-2 * np.sin(2 * TAU * u), 4 * s, 0], hd=[5 * np.sin(2 * TAU * u + .8), 0, 0], jaw=6 + 6 * b, hn=[3 * b, 0], ea=10 * b, tp=[14 * b, 0], **gait(u, 2.0, .24, .42, dict(FL=0, BR=.04, FR=.5, BL=.54))))
f.clip('move', .8, loop=True, fn=trot, events=[(.02, 'step'), (.42, 'step')], follow=FO)                                          # noqa: E305


def charge(p, t, u): s, c = np.sin(TAU * u), np.cos(TAU * u); on(p, mk(hip=[0, .02 + .13 * s, 0], hr=[7 * c, 0, 0], br=[10 - 9 * c, 0, 0], hd=[8 + 5 * c, 0, 0], jaw=16 + 8 * s, hn=[14 + 3 * s, 0], ea=-26 + 8 * s, lid=22, tp=[34 + 10 * c, 0], fl=-20 + 10 * s, **gait(u, 3.4, .30, .23, dict(BL=.0, BR=.10, FL=.46, FR=.56))))
f.clip('charge', .45, loop=True, fn=charge, events=[(.02, 'step'), (.22, 'step')], follow=FO)                                     # noqa: E305
TE = mk(hip=[0, -.10, -.12], hr=[6, 0, 0], br=[16, 0, 0], hd=[12, 0, 0], hn=[16, 0], lid=26, jaw=2, ea=-24, FL=at_('FL', (-.05, 0, .10)), BL=at_('BL', (-.06, 0, -.06)), BR=at_('BR', (.06, 0, -.06)), tp=[30, 0], look=[0, 14])


def tell(p, t, u):                                                                                                                # antlers down, the hoof scrapes twice, the engine revs
    v = track([(0, I0, None), (.14, mk(hip=[0, .05, 0], br=[-8, 0, 0], hd=[-8, 0, 0], lid=-10), 'ease'), (.34, TE, 'back'), (.8, TE, None)])(t); on(p, v); k = (t - .30) / .25; w = k % 1.
    if .30 < t < .80: p.ik('legFR', 'shinFR', 'footFR', FT['FR'] + (0, .22 * np.sin(np.pi * w) if w < .5 else 0., .30 * np.cos(TAU * w * .5) - .10), (0, 0, 1), flat=False); p.face('footFR', rot((220 * w, 0, 0)))
    q = tremble(t, .34, .40, .79, 14); p.rot('body', 0, 0, .9 * q); p.rot('tailp', 8 * q)


f.clip('tell', .8, fn=tell, follow=FO)
CR = mk(hip=[0, -.10, .10], hr=[4, 0, 0], br=[-4, 0, 0], hd=[-10, 0, 0], jaw=26, lid=46, hn=[-22, -10], ea=30, FL=at_('FL', (-.22, 0, .16)), FR=at_('FR', (.22, 0, .16)), BL=at_('BL', (-.05, .16, .24)), BR=at_('BR', (.05, .10, .24)))


def crash(p, t, u): on(p, track([(0, mk(TE, hip=[0, .02, 0]), None), (.12, CR, 'in'), (.24, mk(CR, hip=[0, .02, -.22], hr=[-5, 0, 0], BL=FT['BL'], BR=FT['BR'], jaw=30), 'out'), (.42, mk(hip=[0, -.08, -.10], lid=30, jaw=14, hd=[8, 0, 0]), 'ease'), (.7, I0, 'ease')])(t)); q = key(t, (0, 1), (.10, 1), (.14, .72, 'in'), (.30, 1.08), (.46, .98), (.7, 1)); p.size('front', q ** -.5, q ** -.5, q); w = np.exp(-max(0, t - .12) * 6) * (t > .12) * (1 - ramp(t, .55, .7)); [p.rot('horn' + s, 0, 0, x * 13 * w * np.sin((t - .12) * 60)) for s, x in (('L', 1), ('R', 1))]; spin_eyes(p, t / .35, 20 * bump(t, .16, .66), 2); p.rot('flag', 0, 0, 120 * bump(t, .1, .5))
f.clip('crash', .7, fn=crash, events=dict(land=.12), follow=FO)                                                                   # noqa: E305
RE = mk(hip=[0, .24, -.25], hr=[-46, 0, 0], br=[-8, 0, 0], hd=[24, 0, 0], jaw=30, FL=V3(-.62, 1.62, .92), FR=V3(.62, 1.48, 1.02), BL=at_('BL', (-.10, 0, .16)), BR=at_('BR', (.10, 0, .16)), lid=-16, hn=[-6, 0], tp=[-30, 0], ea=18, look=[0, -26])
f.clip('rear', .7, fn=lambda p, t, u: (on(p, track([(0, I0, None), (.16, mk(hip=[0, -.16, -.10], hr=[-3, 0, 0], br=[10, 0, 0], lid=16), 'ease'), (.46, RE, 'back'), (.7, RE, None)])(t)), p.move('body', y=.01 * tremble(t, .44, .5, .69, 9)), p.rot('footFL', 300 * ramp(t, .2, .7)), p.rot('footFR', 300 * ramp(t, .2, .7))), follow=FO)
FLAT = dict(FL=V3(-1.12, WR, 1.10), FR=V3(1.12, WR, 1.10), BL=V3(-1.10, WR, -1.20), BR=V3(1.10, WR, -1.20)); PA = mk(hip=[0, -.80, 0], br=[2, 0, 0], hd=[-6, 0, 0], jaw=12, lid=30, ea=14, hn=[0, -4], **FLAT)


def park(p, t, u): on(p, track([(0, RE, None), (.18, mk(RE, hip=[0, .42, .10], hr=[-10, 0, 0], BL=V3(-.8, .7, -1.2), BR=V3(.8, .7, -1.2), FL=V3(-1., 1.3, 1.1), FR=V3(1., 1.3, 1.1)), 'ease'), (.35, PA, 'in'), (.48, mk(PA, hip=[0, -.72, 0], ea=30, hn=[0, 8]), 'out'), (.60, PA, 'in'), (.9, PA, None)])(t)); q = key(t, (.30, 1), (.37, .74, 'in'), (.50, 1.07, 'out'), (.64, .97), (.9, 1)); p.squash('body', q); p.rot('flag', 0, 0, 90 * bump(t, .33, .6))
f.clip('park', .9, fn=park, events=dict(land=.35), follow=FO)                                                                     # noqa: E305


def parked(p, t, u): s = np.sin(TAU * u); on(p, mk(PA, hd=[-6 + 4 * np.sin(TAU * u + 1), 10 * s, 0], jaw=10 + 7 * abs(s), look=[22 * s, 0], tp=[0, 24 * np.sin(TAU * 2 * u)], ea=14 + 10 * bump(u, .3, .5), lid=30)); p.squash('body', 1 + .025 * np.sin(2 * TAU * u)); blink(p, u, .7, .78, 34)
f.clip('parked', 1.6, loop=True, fn=parked, follow=FO)                                                                            # noqa: E305
f.clip('getup', .6, fn=lambda p, t, u: (on(p, track([(0, PA, None), (.24, mk(hip=[0, -.40, -.05], hr=[8, 0, 0], br=[-10, 0, 0], FL=at_('FL', (-.25, 0, .1)), FR=at_('FR', (.25, 0, .1)), BL=at_('BL', (-.12, 0, 0)), BR=at_('BR', (.12, 0, 0)), jaw=10, lid=10), 'ease'), (.42, mk(hip=[0, .08, 0], jaw=4, ea=20), 'out'), (.6, I0, 'ease')])(t)), p.rot('body', 0, 0, 5 * np.sin(t * 34) * bump(t, .2, .6))), follow=FO)
SI = mk(hip=[0, -.50, -.10], hr=[-24, 0, 0], br=[6, 0, 0], hd=[16, 0, 0], jaw=22, lid=16, BL=V3(-.86, WR, -.50), BR=V3(.86, WR, -.50), FL=at_('FL', (-.12, 0, .02)), FR=at_('FR', (.12, 0, .02)), dL=[104.], hn=[0, -8], ea=26, fl=-100)


def hooked(p, t, u):                                                                                                              # the door flies open and pulls him round after it: the game turns him, he skids
    on(p, track([(0, I0, None), (.10, mk(hip=[-.10, .02, 0], hr=[0, 0, 9], br=[0, -12, 0], lid=-18, jaw=26), 'out'), (.18, mk(hip=[-.12, .02, 0], hr=[0, 0, 13], br=[0, -26, 0], hd=[0, -14, 0], dL=[112.], lid=-22, jaw=34, FL=at_('FL', (.2, .12, 0)), BL=at_('BL', (.2, .10, 0)), ea=34), 'in'), (.46, mk(hip=[.08, -.12, 0], hr=[0, 0, -7], br=[0, 14, 0], dL=[96.], jaw=30, lid=-10, FL=at_('FL', (-.3, 0, .1)), FR=at_('FR', (.3, 0, .1)), BL=at_('BL', (-.3, 0, -.1)), BR=at_('BR', (.3, 0, -.1))), 'ease'), (.7, SI, 'ease')])(t)); p.rot('ringL', 0, 0, 60 * bump(t, .02, .4))


f.clip('hooked', .7, fn=hooked, events=dict(open=.18), follow=FO)


def spun(p, t, u): s, c = np.sin(TAU * u), np.cos(TAU * u); on(p, mk(SI, hr=[-24 + 2 * c, 0, 5 * s], br=[6, 8 * s, 0], hd=[16 + 6 * c, 10 * np.sin(TAU * u + .7), 12 * np.sin(TAU * u + .5)], dL=[104 + 9 * np.sin(TAU * u + 1)], fl=-100 + 16 * np.sin(TAU * 3 * u), ea=26 + 12 * c)); spin_eyes(p, u, 24, 2)
f.clip('spun', 1.2, loop=True, fn=spun, follow=FO)                                                                                # noqa: E305
f.clip('stun', 1.6, loop=True, fn=lambda p, t, u: (on(p, mk(hip=[.06 * np.sin(TAU * u), -.12, 0], hr=[2, 0, 6 * np.sin(TAU * u)], br=[8, 6 * np.cos(TAU * u), 0], hd=[14 + 6 * np.cos(TAU * u), 0, 14 * np.sin(TAU * u + .6)], jaw=22, lid=18, ea=26, hn=[0, -6 + 4 * np.cos(TAU * u)], FL=at_('FL', (-.18, 0, .06)), FR=at_('FR', (.18, 0, -.04)), BL=at_('BL', (-.18, 0, -.05)), BR=at_('BR', (.18, 0, .05)))), spin_eyes(p, u, 24, 2)), follow=FO)
f.clip('hurt', .3, fn=lambda p, t, u: on(p, mk(hip=[0, .03 * hit(u), -.08 * hit(u)], hr=[-3 * hit(u), 0, 4 * hit(u)], br=[-9 * hit(u), 8 * hit(u), 0], hd=[-12 * hit(u), 0, 8 * hit(u)], jaw=30 * hit(u), lid=36 * hit(u), ea=30 * hit(u), hn=[-8 * hit(u), 6 * hit(u)])))
sp = dict(BL=V3(-.8, 1.0, -1.1), BR=V3(.8, 1.0, -1.1), FL=V3(-.8, 1.1, 1.1), FR=V3(.8, 1.1, 1.1))


def spawn(p, t, u):                                                                                                               # over the parked cars in one leap, and he lands with a skid
    on(p, track([(0, mk(hr=[-14, 0, 0], jaw=20, lid=-14, ea=24, FL=V3(-.5, 1.2, 1.5), FR=V3(.5, 1.1, 1.6), BL=V3(-.5, .8, -1.5), BR=V3(.5, .8, -1.6)), None), (.40, mk(hr=[10, 0, 0], FL=at_('FL', (0, .05, .25)), FR=at_('FR', (0, 0, .35)), BL=V3(-.5, .9, -1.3), BR=V3(.5, 1.0, -1.3), jaw=20), 'ease'), (.54, mk(hip=[0, -.34, .10], hr=[3, 0, 0], br=[12, 0, 0], jaw=4, lid=20, FL=at_('FL', (-.1, 0, .3)), FR=at_('FR', (.1, 0, .3)), ea=-20), 'out'), (.78, mk(hip=[0, .05, 0], br=[-8, 0, 0], hd=[-6, 0, 0], jaw=22), 'ease'), (1.1, I0, 'ease')])(t)); k = np.clip(t / .42, 0, 1); p.move('root', y=1.5 * (1 - k ** 2) + .4 * np.sin(np.pi * k), z=-2.0 * (1 - k)); p.rot('horn' + 'L', 0, 0, 10 * np.sin(t * 50) * bump(t, .42, .9)); p.rot('hornR', 0, 0, 10 * np.sin(t * 50) * bump(t, .42, .9))


f.clip('spawn', 1.1, fn=spawn, events=dict(land=.42), follow=FO)
TA = mk(hip=[0, .05, -.05], hr=[-5, 0, 0], br=[-14, 0, 0], hd=[-16, 0, 0], jaw=34, ea=20, lid=20)


def taunt(p, t, u):                                                                                                               # a long bellow through the horn, and the flag goes down: fare, please
    on(p, track([(0, I0, None), (.20, mk(hip=[0, -.08, 0], br=[10, 0, 0], hd=[10, 0, 0], jaw=0), 'ease'), (.40, TA, 'back'), (1.0, TA, None), (1.4, I0, 'ease')])(t)); q = ramp(t, .34, .44) * (1 - ramp(t, .95, 1.1)); p.rot('head', 2 * np.sin(t * 90) * q, 0, 9 * np.sin(t * 9) * q); p.size('jaw', 1 + .05 * np.sin(t * 90) * q); p.rot('flag', 0, 0, -110 * q); [p.rot('horn' + s, 0, 0, 5 * np.sin(t * 40) * q) for s in 'LR']


f.clip('taunt', 1.4, fn=taunt, follow=FO)


def die(p, t, u):                                                                                                                 # stiff as a museum piece he tips over; a bit of him comes out
    ST = mk(jaw=2, lid=-24, ea=-10, fl=-110, hip=[0, .02, 0]); on(p, track([(0, I0, None), (.14, mk(ST, hip=[0, .10, 0], hd=[-10, 0, 0], jaw=26), 'out'), (.26, ST, 'in'), (1.4, ST, None)])(t)); a = key(t, (.36, 0), (.86, -80, 'in'), (.98, -70, 'out'), (1.08, -80, 'in'), (1.4, -80)); p.rot('root', 0, 0, a + 3 * np.sin(t * 40) * bump(t, .24, .4)); p.rot('doorL', 0, 60 * bump(t, .86, 1.3), 0); [p.rot('lid' + q, 70 * ramp(t, 1.05, 1.3)) for q in 'LR']; [p.rot('foot' + e + q, 200 * t) for e in 'FB' for q in 'LR']; p.rot('jaw', 24 * ramp(t, .9, 1.2))


f.clip('die', 1.4, fn=die, events=dict(land=.86), follow=FO)
f.hit('meter', 'box', (.52, .52, .52), (0, .16, -.17), 'weak'); f.hit('body', 'box', (1.34, .74, 1.60), (0, .16, .02)); f.hit('body', 'box', (1.20, .62, 1.30), (0, .66, .20)); f.hit('front', 'box', (1.16, .66, .62), (0, .12, .36), 'body'); f.hit('head', 'box', (.92, .52, .76), (0, -.02, .38), 'head'); f.hit('jaw', 'box', (1.10, .20, .80), (0, -.10, .30), 'head'); f.hit('sign', 'box', (.50, .26, .24), (0, .06, 0)); f.hit('tailp', 'box', (.30, .46, .34), (0, .08, -.06))
for q, x in (('L', -1), ('R', 1)): f.hit('horn' + q, 'box', (.94, .82, .56), (x * .58, .36, .20)); f.hit('door' + q, 'box', (.22, .72, .90), (x * .06, 0, -.40)); f.hit('ear' + q, 'box', (.42, .28, .30), (x * .16, -.08, 0))
for e in 'FB':
    for q in 'LR': f.hit('foot' + e + q, 'box', (.34, .92, .58), (0, .16, 0))
f.point('doorL', 'ringL', (-.79, 1.16, -.14), model=True); f.point('doorR', 'ringR', (.79, 1.16, -.14), model=True); f.point('meter', 'meter', (0, 1.80, -1.32), model=True); f.point('mouth', 'jaw', (0, 1.0, 1.55), model=True); f.point('lampL', 'eyeL', (-.36, 1.56, 1.24), model=True); f.point('lampR', 'eyeR', (.36, 1.56, 1.24), model=True)
if __name__ == '__main__': f.main()

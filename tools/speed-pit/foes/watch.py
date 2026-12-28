"""NEIGHBORHOOD WATCH: a wrist watch that walks its beat. The face is the dial, the hands of the clock are his mustache (twenty past eight = grumpy, ten past ten = pleased), the nose is the pin they turn on. Strap in high-visibility lime with silver bands,
arms of bracelet links, white gloves, cap, whistle, a flashlight. The glowing crown at his right side is what you hit: on the quarter it winds him back and he forgets you."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))                                                    # noqa: E401,E702
from _f9 import *                                                                                                                 # noqa: F401,F403

f = Foe('watch', 'NEIGHBORHOOD WATCH', 'He knows what time you came home.', floor=FLOOR, size=1.9, radius=.42, height=1.92, tex=1024, pen=.0085, accent='#c8ff3a', stats=dict(hp=200, speed=1.4), stride=1.0, aim='body', aimLimit=(40, 20), outline=.95, pitch=6); manyhits()
CY = 1.10; f.bone('root', None, (0, 0, 0)); f.bone('hips', 'root', (0, .74, 0)); f.bone('body', 'hips', (0, CY, 0)); f.bone('head', 'body', (0, 1.50, -.01)); f.bone('hat', 'head', (0, 1.67, -.02)); f.bone('jaw', 'body', (0, .955, .10)); f.bone('hour', 'body', (0, CY - .01, .14)); f.bone('minute', 'body', (0, CY - .01, .15)); f.bone('crown', 'body', (.43, CY, .0)); f.bone('tip', 'hips', (0, .70, .06))
for s, q in ((-1, 'L'), (1, 'R')):
    f.bone('brow' + q, 'body', (s * .14, 1.345, .12)); f.bone('arm' + q, 'body', (s * .36, 1.30, -.01)); f.bone('fore' + q, 'arm' + q, (s * .575, 1.09, -.04)); f.bone('hand' + q, 'fore' + q, (s * .585, .84, .08)); f.bone('leg' + q, 'hips', (s * .135, .70, 0)); f.bone('shin' + q, 'leg' + q, (s * .150, .42, .045)); f.bone('foot' + q, 'shin' + q, (s * .150, .145, 0))
f.bone('lamp', 'handR', (.585, .80, .11))

# ---- the case: brass bezel, a dial as big as a pizza
f.add('case', turned([(0, -.115), (.30, -.115), (.375, -.090), (.405, -.040), (.405, .035), (.392, .060), (0, .060)], 28, at=(0, CY, 0), axis=(0, 0, 1)), 'navy', 'body', line=1., contact=.5); f.add('bezel', turned([(0, .050), (.392, .050), (.418, .066), (.418, .092), (.396, .116), (.360, .118), (.346, .100), (0, .100)], 28, at=(0, CY, 0), axis=(0, 0, 1), zones=['brass'] * 6 + ['dial']), 'brass', 'body', line=1., contact=.4, dens=1.15)
f.eye('eyeL', (-.135, 1.235, .064), .094, 'body', deg=(0, -3, 0), iris='#2a8cff', pupil=.42, irisr=.66, white='#ffffff', lid='#ffb98a', lidopen=18, lidtilt=12, low='#ffb98a', lowopen=38, glow=.65, n=12, dens=1.4)
for z in ('lidL', 'lowL'): c = f.coats_[z]; c.shine = 0; c.line = 0; c.crease = 0; c.ao = 0; c.dots = .2; c.solid = 0; c.glow = .3
f.get('eyeL').contact = 0; puffy(f); f.coats_['eyeL'].ao = 0
f.add('nose', globe((0, CY - .01, .165), (.060, .056, .058), 12, 8), 'nose', 'body', line=.9, contact=.5)
MU = [(-.004, -.052), (.060, -.060), (.130, -.105), (.190, -.128), (.250, -.112), (.285, -.060), (.262, -.050), (.236, -.076), (.200, -.072), (.150, -.030), (.085, .020), (.020, .042), (-.004, .040)]                                              # half a handlebar
f.add('hour', plate(MU, .038, .012, at=(0, CY - .015, .140)), 'stache', 'hour', line=1., contact=.6); f.add('minute', plate([(-x * 1.08, y) for x, y in MU][::-1], .038, .012, at=(0, CY - .015, .148)), 'stache', 'minute', line=1., contact=.6)
f.add('whistle', merge(pipe([(0, .955, .118), (0, .952, .205)], [.026, .024], 8, 2), turned([(0, -.030), (.040, -.030), (.044, 0), (.040, .030), (0, .030)], 12, at=(0, .925, .225), axis=(1, 0, 0)), globe((0, .960, .232), (.012, .012, .012), 5, 3)), 'mint', 'jaw', line=.8, contact=.4)
f.add('browL', pipe([(-.225, 1.335, .112), (-.165, 1.372, .125), (-.070, 1.345, .130)], [.016, .030, .018], 7, 7), 'stache', 'browL', line=.8, contact=.5); f.mirror('browL')
f.add('crown', turned([(0, .385), (.055, .385), (.055, .420), (.088, .428), (.096, .445), (.096, .490), (.086, .508), (.050, .516), (0, .518)], 14, at=(0, CY, 0), axis=(1, 0, 0), zones=['brass'] * 2 + ['hot'] * 6, shape=None), 'hot', 'crown', line=.8, contact=.3)
f.add('lugs', same([rounded((.09, .13, .13), .03, at=(s * .235, CY + y, -.01), deg=(0, 0, r)) for s, y, r in ((-1, .375, 0), (1, .375, 0), (-1, -.370, 0), (1, -.370, 0))]), 'brass', 'body', line=.8, contact=.5)

# ---- the strap: up to the cap, down into two legs
f.add('neck', sheet(lambda u, v: np.stack([(u - .5) * (.40 - .07 * v), CY + .33 + .295 * v, -.02 - .05 * np.sin(np.pi * v * .8) + 0 * u], 1), 4, 6, .055, zones=('strap', 'strap')), 'strap', lambda V: (lambda k: dict(body=1 - k, head=k))(ss(1.44, 1.56, V[:, 1])), line=1., contact=.5)
f.add('pelvis', sheet(lambda u, v: np.stack([(u - .5) * (.42 + .02 * v), CY - .33 - .13 * v, -.02 + .02 * v + 0 * u], 1), 4, 3, .070, zones=('strap', 'strap')), 'strap', lambda V: (lambda k: dict(body=1 - k, hips=k))(ss(.78, .68, V[:, 1])), line=1., contact=.5)
f.add('buckle', merge(pipe([(-.175, .735, .058), (.175, .735, .058), (.175, .615, .058), (-.175, .615, .058)], .020, 5, 16, closed=True, smooth=False, up=(0, 0, 1)), pipe([(0, .735, .060), (0, .625, .085)], .015, 6, 2)), 'brass', 'tip', line=.8, contact=.4)
f.add('legL', sheet(lambda u, v: np.stack([-.140 - .010 * v + (u - .5) * (.185 - .02 * v), .735 - .60 * v, .055 * np.sin(np.pi * v) + 0 * u], 1), 3, 11, .055, zones=('strap', 'strap')), 'strap', Chain(['legL', 'shinL', 'footL'], (-.150, .0, 0), .7), line=1., contact=.5)
B = Sculpt(res=.0105, zone='boot', bone='footL'); B.add(ell((-.155, .085, .085), (.092, .070, .150))).add(cone((-.150, .10, -.03), (-.150, .215, -.01), .080, .082), .04).keep(plane((0, -1, 0), -.030), .01); B.welt(plane((0, 1, 0), .195), .010, .012); f.sculpt('bootL', B, tris=310, weights='footL', contact=.6); f.add('soleL', plate([(np.sin(a) * .104, np.cos(a) * .185) for a in np.arange(16) / 16 * TAU], .040, .010, at=(-.155, .022, .060), deg=(90, 0, 0)), 'sole', 'footL', line=.9, contact=.4); f.mirror('legL', 'bootL', 'soleL')

# ---- arms of links, gloves, the flashlight
PA = spline(np.array([(-.345, 1.310, -.01), (-.500, 1.23, -.03), (-.575, 1.09, -.04), (-.592, .96, .0), (-.585, .86, .07)]), 60); L_ = np.linalg.norm(np.diff(PA, axis=0), axis=1).cumsum(); at_ = lambda s: V3(*[np.interp(s, np.r_[0, L_], PA[:, i]) for i in range(3)])               # noqa: E731
NL = 8; LK = [];
for k in range(NL):
    a, b = at_(L_[-1] * (k + .06) / NL), at_(L_[-1] * (k + .94) / NL); d = b - a; LK.append(rounded((.088 if k % 2 else .074, np.linalg.norm(d), .062 if k % 2 else .050), .014).at((a + b) / 2, R=turnto((0, 1, 0), (1, 0, 0), d, (0, 0, 1))).zoned('brass' if k % 2 else 'silver'))
f.add('armL', merge(*LK), 'brass', Chain(['armL', 'foreL', 'handL'], (-.585, .70, .14), .35), line=.8, contact=.3); f.add('ballL', globe((-.365, 1.305, -.01), (.075, .075, .070), 10, 6), 'navy', 'armL', line=.9, contact=.5)
G = Sculpt(res=.0078, zone='glove', bone='handL'); G.add(ell((-.585, .800, .100), (.066, .075, .062), (30, 0, 0))).add(torus((-.585, .862, .070), .052, .020, (30, 0, 0)), .008)
for k, x in enumerate((-.045, 0, .045)): G.add(tube([(-.585 + x, .775, .135), (-.585 + x * 1.1, .725, .175), (-.585 + x, .690, .140)], .026), .012)
G.add(tube([(-.545, .815, .130), (-.520, .780, .185), (-.545, .745, .195)], .024), .012); f.sculpt('gloveL', G, tris=330, weights='handL', contact=.5, dens=1.1); f.mirror('armL', 'ballL', 'gloveL')
FL = V3(.585, .752, .118); f.add('torch', turned([(0, -.125), (.034, -.125), (.040, -.112), (.040, .100), (.046, .125), (.078, .175), (.084, .235), (.076, .246), (.068, .236), (0, .232)], 14, at=FL, axis=(0, 0, 1), zones=['orange'] * 4 + ['navy'] * 3 + ['orange'] + ['light']), 'orange', 'lamp', line=.9, contact=.4)

# ---- the cap
f.add('cap', turned([(0, 1.665), (.185, 1.665), (.196, 1.680), (.196, 1.735), (.235, 1.790), (.252, 1.830), (.225, 1.868), (.120, 1.892), (0, 1.896)], 18, zones=['band'] * 4 + ['navy'] * 4, scale=(1, 1, .92), at=(0, 0, -.02)), 'navy', 'hat', line=1., contact=.5)
f.add('visor', sheet(lambda u, v: (lambda a: np.stack([np.sin(a) * (.180 + .035 * v), 1.690 - .060 * v - .030 * v * np.cos(a * .9), -.02 + np.cos(a) * (.172 + .150 * v * np.cos(a * .85))], 1))(np.radians(-78 + 156 * u)), 10, 2, .018, zones=('orange', 'orange')), 'orange', 'hat', line=.9, contact=.5); f.add('badge', plate(star((0, 0), .030, .058, 6, 0, 0, 0.), .022, .006, at=(0, 1.788, .205), deg=(-24, 0, 0)), 'brass', 'hat', line=.7, contact=.4)

N0 = dict(grime=0, scuff=0); f.coat('navy', '#3a34c8', shade='#1a1268', hi='#a8a8ff', shine=.25, glow=.08, **N0); f.coat('brass', '#ffb42a', shade='#a8481c', hi='#fff0a8', shine=.6, glow=.15, **N0); f.coat('dial', '#fff2dc', shade='#d0b0e8', hi='#ffffff', glow=.55, ao=.5, dots=.5, solid=0, shine=.02, **N0); f.coat('nose', '#ff6a3a', shade='#a02a4a', hi='#ffe0c0', shine=.6, glow=.25, **N0); f.coat('stache', '#2a1a6a', shade='#120a3a', hi='#8a7af0', shine=.15, **N0)
f.coat('mint', '#4affc0', shade='#149a9a', hi='#f0fff8', shine=.5, glow=.3, **N0); pink(f, 'hot'); f.coat('strap', '#c4f53a', shade='#3a9a4a', hi='#f8ffc0', shine=.05, glow=.22, grime=.1, scuff=0); f.coat('boot', '#4a2a9a', shade='#1e0f50', hi='#c0a8ff', shine=.45, grime=.1, scuff=0); f.coat('sole', '#ff8a3a', shade='#9a2a4a', glow=.1, **N0); f.coat('silver', '#dfe6ff', shade='#6a6ac0', hi='#ffffff', shine=.6, glow=.1, **N0); f.coat('glove', '#ffffff', shade='#9a94e0', hi='#ffffff', glow=.2, **N0); f.coat('orange', '#ff7a2a', shade='#9a2a4a', hi='#ffe0a8', shine=.35, glow=.12, **N0)
f.coat('light', '#fffbd0', shade='#ffe07a', hi='#ffffff', glow=1., ao=0, line=.5, **N0); f.coat('band', '#c4f53a', shade='#3a9a4a', hi='#f8ffc0', glow=.2, **N0)


@f.under
def pattern(t):
    P = t.P; m = t.at('strap'); y = P[:, 1]; X = np.abs(P[:, 0])                                                                 # silver bands across, holes in the end of the strap
    for y0, w in ((.565, .030), (.300, .030), (1.555, .024)): t.fill(m * t.line(y - y0, w), '#f4f6ff'); t.fill(m * t.line(np.abs(y - y0) - w - .008, .005), '#ff7a2a')
    d = t.at('dial'); r = np.hypot(P[:, 0], P[:, 1] - CY); a = np.arctan2(P[:, 0], P[:, 1] - CY) / TAU * 12; k = np.abs(a - np.round(a)) / 12 * TAU * r; big = np.mod(np.round(a), 3) == 0
    t.fill(d * t.edge(np.maximum(k - np.where(big, .013, .008), np.abs(r - .312) - np.where(big, .026, .018))), '#3a34c8'); [t.fill(d * t.edge(np.hypot(X - .215, (P[:, 1] - 1.075) * 1.15) - .058), '#ffb8a8')]
    t.fill(d * t.edge(np.hypot(P[:, 0] / 1.6, P[:, 1] - .950) - .034), '#6a1a4a')
    c = t.at('hot'); a = np.arctan2(P[:, 1] - CY, P[:, 2]); t.fill(c * (np.mod(a / TAU * 14, 1) < .22) * (np.hypot(P[:, 1] - CY, P[:, 2]) > .08), '#ffd0ea')


@f.over
def ink(t):
    lids(t, f, color='#ffb98a', lines=(), low=True)
    [t.fill(t.at('strap') * t.edge(np.hypot(np.abs(t.P[:, 0]) - .145, (t.P[:, 1] - y) * .8) - .016) * (t.P[:, 2] > 0), '#1c5a3a') for y in (.500, .432, .364)]                              # the holes of the strap
    for s in (-1, 1): t.stitch([(s * .168, 1.45, .03), (s * .150, 1.60, .0)], w=.0045, color='#2f8a3a', on='strap'); [t.stitch([(x, .60, .06), (x, .20, .06)], w=.0045, color='#2f8a3a', on='strap') for x in (-.080, -.200)]
    [t.fill(t.at('strap') * t.edge(np.hypot(t.P[:, 0], t.P[:, 1] - y) - .016) * (t.P[:, 1] > 1.42), '#1c5a3a') for y in (1.475, 1.615)]


# ================================================================================================ moves: everything in ticks
tk = lambda x, n, k=.30: (np.floor(x * n) + float(np.interp(x * n - np.floor(x * n), (0, k * .6, k, 1), (0, 1.18, 1, 1)))) / n                                                        # noqa: E731   a clock's second hand: jump, overshoot, wait
HL, HR = [-.585, .84, .08], [.60, .86, .28]; UPR = [-8, 0, 0]
R_ = Puppet(dict(LH=HL, RH=HR, rw=[4, 0, 0], LF=[-.150, .145, 0], RF=[.150, .145, 0], lf=[0, -8, 0], rf=[0, 8, 0], le=[-1, -.1, -.4], re=[1, -.4, -.3], brow=[0.], lid=[0.], hm=[0., 0.], hat=[0., 0.], look=[0., 0.], cr=[0.], wh=[0.]), knee=(.12, 0, 1),
            after=lambda p, g, to, Ro: (p.face('handR', Ro @ rot(g['rw'])), p.rot('browL', 0, 0, g['brow'][0]), p.rot('browR', 0, 0, -g['brow'][0]), [p.rot('lid' + q, g['lid'][0]) for q in 'LR'], p.rot('hour', 0, 0, g['hm'][0]), p.rot('minute', 0, 0, g['hm'][1]), p.move('hat', y=g['hat'][0]), p.rot('hat', 0, 0, g['hat'][1]), [p.rot('eye' + q, -g['look'][1], g['look'][0]) for q in 'LR'], p.rot('crown', g['cr'][0]), p.size('jaw', 1 + g['wh'][0]), p.move('jaw', z=.02 * g['wh'][0])))
mk, on, track = R_.mk, R_.on, R_.track; FO = [(['hat'], 4., .35, .25)]; B0 = mk()


def idle(p, t, u):                                                                                                                # tick, tock: he looks left on one, right on three
    a = (0, 1, 0, -1)[int(u * 4) % 4]; b = (0, 1, 0, -1)[(int(u * 4) - 1) % 4]; w = float(np.interp(u * 4 % 1, (0, .16, .26, 1), (0, 1.15, 1, 1))); k = b + (a - b) * w; j = bump(u * 4 % 1, 0, .4); on(p, mk(hip=[0, -.02 * j, 0], hr=[0, 5 * k, 0], br=[2, 12 * k, 3 * k], hd=[0, 14 * k, 4 * k], look=[16 * k, 0], hm=[2.5 * k, 2.5 * k], RH=V3(*HR) + (-.05 * k, 0, 0), rw=[4, 16 * k, 0], brow=4 * k)); blink(p, u, .40, .46, 58); blink(p, u, .90, .95, 58)


f.clip('idle', 2.0, loop=True, fn=idle, follow=FO)


def march(p, t, u):                                                                                                               # legs stiff as straps, knees never heard of it; every quarter of a second a tick
    s = np.sin(TAU * u); c = np.cos(TAU * u); g = {}
    for q, ph, x in (('L', 0., -1), ('R', .5, 1)): z, y, down = stride(u, 1.0, .20, .56, ph); w = (u + ph) % 1.; g[q + 'F'] = [x * .125, .145 + y, z]; g[q.lower() + 'f'] = [0 if down else -30 * bump(w, .62, 1.0) + 20 * bump(w, .5, .72), x * 8, 0]
    b = abs(np.sin(TAU * (u + .03))); on(p, mk(hip=[.03 * c, -.085 + .055 * b, 0], hr=[0, -10 * s, 3 * c], br=[-3, 14 * s, -4 * c], hd=[0, -4 * s, 3 * c], LH=[-.52, .92 + .05 * s, .10 - .34 * s], RH=[.58, .90 - .03 * s, .30], look=[10 * s, 0], hm=[4 * s, 4 * s], hat=[.02 * b, 0], brow=6, **g))


f.clip('move', 1.0, loop=True, fn=march, events=[(.02, 'step'), (.52, 'step')], follow=FO)


def dash(p, t, u):
    s = np.sin(TAU * u); c = np.cos(TAU * u); g = {}
    for q, ph, x in (('L', 0., -1), ('R', .5, 1)): z, y, down = stride(u, 1.6, .26, .36, ph); g[q + 'F'] = [x * .11, .155 + y, z - .05]; g[q.lower() + 'f'] = [0 if down else 34 * bump((u + ph) % 1., .36, .8), x * 6, 0]
    on(p, mk(hip=[0, -.13 + .06 * abs(c), 0], hr=[12, -14 * s, 0], br=[14, 20 * s, 0], hd=[-10, -6 * s, 0], LH=[-.42, 1.02, .20 - .36 * s], RH=[.40, 1.30, .42], rw=[6, 0, 0], brow=14, hat=[.05 * abs(s), 5 * s], wh=.12 * abs(s), hm=[8 * s, 8 * s], **g))


f.clip('dash', .5, loop=True, fn=dash, events=[(.02, 'step'), (.27, 'step')], follow=FO)


def search(p, t, u):
    k = np.sin(TAU * u); q = np.round(k * 6) / 6 * .5 + k * .5; on(p, mk(hip=[.03 * k, -.05, .02], hr=[4, 10 * q, 0], br=[10, 26 * q, 0], hd=[0, 14 * q, 5 * q], RH=[.44 - .06 * q, 1.24, .44], rw=[9, 50 * q, 0], LH=[-.44, .86, -.06], LF=[-.17, .145, .10], RF=[.17, .145, -.08], look=[18 * q, -4], brow=9, lid=14, hm=[3 * q, 3 * q])); blink(p, u, .48, .51, 50)


f.clip('search', 3.0, loop=True, fn=search, follow=FO)
LI = mk(hip=[0, -.10, .02], hr=[2, 0, 0], br=[8, -10, 0], hd=[0, 8, 0], RH=[.36, 1.40, .52], rw=[5, 0, 0], LH=[-.58, 1.52, .22], lw=[-170, 0, 0], le=[-1, -.6, 0], LF=[-.21, .145, .12], RF=[.21, .145, -.12], lf=[0, -20, 0], rf=[0, 20, 0], brow=18, lid=-10, hm=[34, -34], hat=[.03, 0], wh=.15)
TE = mk(LI, RH=[.62, 1.92, .10], rw=[-78, 0, 0], hip=[0, .02, -.04], br=[-10, -14, 0], hat=[.10, -6], re=[1, -.3, 0]); a_ = track([(0, B0, None), (.10, mk(hip=[0, -.10, 0], br=[8, 0, 0], brow=12), 'ease'), (.32, TE, 'back'), (.44, TE, None), (.60, LI, 'snap')])


def tell(p, t, u): on(p, a_(t)); q = tremble(t, .26, .32, .46, 9); p.rot('hips', 0, 0, 1.8 * q)
f.clip('tell', .6, fn=tell, follow=FO)                                                                                            # noqa: E305


def light(p, t, u): j = abs(np.sin(TAU * u * 2)); on(p, mk(LI, hip=[0, -.10 + .03 * j, .02], LH=[-.58, 1.50 + .06 * j, .22 + .05 * j], hat=[.03 + .02 * j, 0], wh=.15 + .15 * j, hm=[34 + 5 * j, -34 - 5 * j]))
f.clip('light', 1.0, loop=True, fn=light, follow=FO)                                                                              # noqa: E305
BL = mk(LI, hip=[0, .02, .03], br=[14, 0, 0], hd=[8, 0, 0], RH=[.66, 1.72, .14], rw=[-50, 40, 0], LH=[-.66, 1.72, .14], lw=[-170, 0, -20], hat=[.22, 8], wh=.8, hm=[-52, 52], lid=38, brow=24); IN = mk(LI, hip=[0, -.06, -.05], br=[-18, 0, 0], RH=[.60, 1.10, .16], LH=[-.60, 1.10, .16], lw=[0, 0, 0], rw=[0, 20, 0], brow=-10, wh=-.1, hat=[0, 0]); ca = track([(0, LI, None), (.24, IN, 'out'), (.30, BL, 'in'), (.42, mk(BL, hat=[.30, -10]), 'out'), (.72, mk(BL, hat=[.04, 0], hip=[0, -.04, .03]), 'ease'), (1.0, LI, 'ease')])


def call(p, t, u): on(p, ca(t)); q = np.sin(t * 70) * ramp(t, .28, .32) * (1 - ramp(t, .6, .75)); p.rot('body', 0, 0, 2.2 * q); p.size('body', 1 + .10 * bump(t, .06, .30) - .02 * abs(q), None, 1 + .3 * bump(t, .06, .30)); p.rot('jaw', 0, 0, 10 * q)
f.clip('call', 1.0, fn=call, events=dict(alarm=.30), follow=FO)                                                                   # noqa: E305


def rewind(p, t, u):                                                                                                              # the crown is pushed in, his hands race back, his legs too: like a tape
    k = ramp(t, .10, .30) * (1 - ramp(t, 1.45, 1.75)); w = -(t - .10) / .30; g = {}
    for q, ph, x in (('L', 0., -1), ('R', .5, 1)): g[q + 'F'] = [x * .15, .145 + k * .10 * max(0, np.sin(TAU * (w + ph))), k * .22 * np.cos(TAU * (w + ph))]; g[q.lower() + 'f'] = [k * 22 * np.sin(TAU * (w + ph)), x * 8, 0]
    e = hit(min(1, t / .30)) * (t < .30); on(p, mk(hip=[.02 * k * np.sin(TAU * w), -.07 * k, -.03 * k], hr=[-6 * k, 0, -10 * e], br=[-12 * k - 10 * e, 10 * k * np.sin(TAU * w), 8 * e], hd=[14 * k, 0, 8 * k * np.sin(TAU * w)], LH=lerp(HL, [-.62, 1.20, .1 + .2 * np.cos(TAU * w)], k), RH=lerp(HR, [.62, 1.20, .1 - .2 * np.cos(TAU * w)], k), brow=-22 * k, lid=-16 * k, hat=[.10 * k + .1 * e, 6 * np.sin(TAU * w) * k], hm=[0, 0], cr=-500 * ramp(t, .05, 1.6))); T_ = 3 * k ** 0 * (lambda x: x * x * (3 - 2 * x))(np.clip((t - .08) / 1.55, 0, 1)); p.rot('minute', 0, 0, -360 * T_); p.rot('hour', 0, 0, -360 * round(T_ / 3) if T_ in (0, 3) else -360 * T_ / 3); spin_eyes(p, -t / 1.2, 26 * k, 3); p.move('crown', x=-.07 * bump(t, 0, .2))
f.clip('rewind', 1.8, fn=rewind, follow=FO)                                                                                       # noqa: E305
SH = mk(hip=[0, -.02, 0], br=[-4, 0, 6], hd=[0, 0, 14], LH=[-.66, 1.16, .28], lw=[-100, 0, -70], RH=[.66, 1.16, .28], rw=[-10, 60, 0], brow=-16, look=[0, 14], hm=[18, -18]); SA = mk(hip=[0, .015, 0], br=[-8, 0, 0], hd=[0, 0, 0], LH=[-.33, 1.60, .20], lw=[-150, 0, 60], le=[-1, -.1, .1], RH=[.52, .84, .14], rw=[50, 0, 0], hm=[58, -58], brow=-6, lid=12)
f.clip('forget', 1.0, fn=lambda p, t, u: on(p, track([(0, B0, None), (.20, SH, 'back'), (.42, SH, None), (.60, SA, 'snap'), (.84, SA, None), (1.0, B0, 'ease')])(t)), follow=FO)
f.clip('spawn', 1.0, fn=lambda p, t, u: (on(p, track([(0, mk(hip=[0, -.50, 0], br=[60, 0, 0], hd=[0, 0, 0], LF=[-.15, .145, -.12], RF=[.15, .145, .12], LH=[-.40, .50, .4], RH=[.40, .50, .4], lid=50), None), (.12, mk(hip=[0, -.50, 0], br=[60, 0, 0], LF=[-.15, .145, -.12], RF=[.15, .145, .12], LH=[-.40, .50, .4], RH=[.40, .50, .4], lid=50), None), (.42, mk(hip=[0, .03, 0], br=[-14, 0, 0], hat=[.35, 0], LH=[-.60, 1.2, .1], RH=[.60, 1.2, .1], brow=-16), 'back'), (.62, SA, 'snap'), (.84, SA, None), (1.0, B0, 'ease')])(t)), p.move('hat', y=.5 * bump(t, .2, .62))), events=dict(land=.12), follow=FO)
f.clip('hurt', .3, fn=lambda p, t, u: on(p, mk(hip=[0, -.03 * hit(u), -.05 * hit(u)], br=[-14 * hit(u), 10 * hit(u), 0], hd=[-10 * hit(u), 0, 10 * hit(u)], brow=-20 * hit(u), lid=36 * hit(u), hat=[.10 * hit(u), 8 * hit(u)], hm=[-24 * hit(u), 24 * hit(u)], LH=lerp(HL, [-.66, 1.10, .15], hit(u)))))


def stun(p, t, u): a = TAU * u; on(p, mk(hip=[.05 * np.sin(a), -.10, .03 * np.cos(a)], hr=[0, 0, 5 * np.sin(a)], br=[6 * np.cos(a), 0, 11 * np.sin(a)], hd=[10 * np.cos(a), 0, 14 * np.sin(a + .8)], LF=[-.21, .145, .05], RF=[.21, .145, -.05], LH=[-.52, .70, .14], RH=[.52, .72, .16], rw=[55, 20, 0], brow=-20, lid=20, hat=[.02, 14 * np.sin(a + 1)], hm=[60 * np.sin(2 * a), 60 * np.cos(2 * a) - 60])); spin_eyes(p, u, 24, 2)
f.clip('stun', 1.6, loop=True, fn=stun, follow=FO)                                                                                # noqa: E305
TA = mk(hip=[0, -.02, 0], br=[6, -14, 0], hd=[6, 6, 0], LH=[-.36, .98, .46], lw=[-90, 0, 0], RH=[.60, .86, .0], rw=[40, 0, 0], brow=16, lid=16)


def taunt(p, t, u):                                                                                                               # taps the glass: you are late
    on(p, track([(0, B0, None), (.22, TA, 'back'), (1.0, TA, None), (1.25, B0, 'ease')])(t)); k = ramp(t, .2, .28) * (1 - ramp(t, .95, 1.05)); s = abs(np.sin(TAU * (t - .2) / .5)); p.move('handL', z=-.10 * s * k); p.rot('handL', 24 * s * k); p.rot('footR', -20 * s * k); p.rot('head', 0, 0, 6 * np.sin(TAU * t / .5) * k)
f.clip('taunt', 1.25, fn=taunt, follow=FO)                                                                                        # noqa: E305
FL_ = mk(hip=[0, -.62, -.16], hr=[-88, 0, 0], br=[0, 0, 0], hd=[-4, 0, 0], LF=[-.24, .09, .62], RF=[.24, .09, .62], lf=[-80, -20, 0], rf=[-80, 20, 0], LH=[-.66, .08, -.30], RH=[.70, .08, -.25], lw=[0, 0, 0], rw=[-10, 30, 0], brow=-24, lid=20, hat=[0, 0], hm=[-90, 90])
f.clip('die', 1.3, fn=lambda p, t, u: (on(p, track([(0, B0, None), (.18, mk(hip=[0, .02, 0], br=[-10, 0, 0], brow=-24, hm=[60, -60], hat=[.2, 0], LH=[-.62, 1.4, 0], RH=[.62, 1.4, 0]), 'out'), (.55, FL_, 'in'), (.66, mk(FL_, hip=[0, -.56, -.16]), 'out'), (.76, FL_, 'in'), (1.3, FL_, None)])(t)), p.move('hat', y=.16 * bump(t, .1, .9), z=.0), p.rot('hour', 0, 0, 340 * ramp(t, .1, 1.0)), p.rot('minute', 0, 0, -700 * ramp(t, .1, 1.2)), [p.rot('lid' + q, 34 * ramp(t, .9, 1.2)) for q in 'LR']), events=dict(land=.55))

f.hit('crown', 'sphere', .17, (.06, 0, 0), 'weak'); f.hit('body', 'box', (.82, .84, .30), (0, 0, .02)); f.hit('head', 'box', (.50, .36, .46), (0, .22, .03)); f.hit('hips', 'box', (.46, .30, .20), (0, -.04, 0))
for q in 'LR': f.hit('shin' + q, 'box', (.22, .56, .20), (0, 0, -.02)); f.hit('foot' + q, 'box', (.24, .24, .40), (0, -.04, .05)); f.hit('fore' + q, 'sphere', .15, (0, 0, 0)); f.hit('hand' + q, 'sphere', .15, (0, -.06, .04))
f.point('lamp', 'lamp', tuple(FL + (0, 0, .25)), model=True); f.point('mouth', 'jaw', (0, .94, .25), model=True); f.point('crown', 'crown', (.51, CY, 0), model=True)
if __name__ == '__main__': f.main()

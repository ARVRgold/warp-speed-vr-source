"""SKYSCRAPER: he scrapes the sky. An old stepped tower in overalls on a window cleaner's rope, four arms: squeegee, sponge, spray bottle, bucket of soap. The windows are eyes, the front door is his mouth, its red carpet is his tongue, his hat is the water tank on the roof.
The glowing knot over his head holds everything. Origin = soles; the wall is .75 behind him."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))                                                    # noqa: E401,E702
from _f9 import *                                                                                                                 # noqa: F401,F403

f = Foe('skyscraper', 'SKYSCRAPER', 'He scrapes. He soaps. He judges your curtains.', floor=FLOOR, size=2.0, radius=.55, height=2.3, tex=1024, pen=.0088, accent='#ff5a3a', stats=dict(hp=210, speed=1.5), stride=.9, aim='head', aimLimit=(30, 16), outline=1., pitch=6, ground=False); manyhits()
f.bone('root', None, (0, 0, 0)); f.bone('hips', 'root', (0, .56, 0)); f.bone('body', 'hips', (0, .78, 0)); f.bone('head', 'body', (0, 1.08, 0)); f.bone('jaw', 'head', (0, 1.075, -.02)); f.bone('carpet', 'jaw', (0, 1.060, .16)); f.bone('carpet1', 'carpet', (0, .975, .30)); f.bone('hat', 'head', (0, 1.66, 0)); f.bone('knot', 'root', (0, 2.24, 0)); f.bone('rope', 'root', (0, 2.24, 0))
for s, q in ((-1, 'L'), (1, 'R')):
    f.bone('brow' + q, 'head', (s * .12, 1.43, .22)); f.bone('arm' + q, 'body', (s * .27, 1.04, .0)); f.bone('fore' + q, 'arm' + q, (s * .50, 1.13, .0)); f.bone('hand' + q, 'fore' + q, (s * .60, 1.36, .10))
    f.bone('arx' + q, 'body', (s * .28, .84, .02)); f.bone('fox' + q, 'arx' + q, (s * .50, .72, .02)); f.bone('hax' + q, 'fox' + q, (s * .56, .66, .26)); f.bone('leg' + q, 'hips', (s * .145, .52, 0)); f.bone('shin' + q, 'leg' + q, (s * .160, .32, .04)); f.bone('foot' + q, 'shin' + q, (s * .160, .11, 0))
f.bone('pail', 'haxR', (.56, .63, .26))

# ---- the tower: three steps, ribs up the front, a door for a mouth
SQ = lambda w, d, r: (lambda a: np.stack([np.sign(np.sin(a)) * np.abs(np.sin(a)) ** .35 * w, np.sign(np.cos(a)) * np.abs(np.cos(a)) ** .35 * d], 1))(np.arange(r) / r * TAU + 1e-3)                                                    # noqa: E731
B = Sculpt(res=.0125, zone='denim', bone='hips'); B.add(box((0, .74, 0), (.285, .215, .205), .035, )).add(ell((0, .72, .05), (.24, .18, .20)), .05).add(box((0, .885, 0), (.292, .035, .212), .012), .01); B.welt(plane((0, 1, 0), .855), .006, .008); [B.pair(cone((-.145, .56, 0), (-.150, .45, .01), .105, .098), .03)]
f.sculpt('trunks', B, tris=520, weights=lambda V: (lambda k: dict(hips=1 - k, body=k))(ss(.60, .78, V[:, 1])), contact=.6)
f.add('chest', rounded((.52, .22, .37), .020, at=(0, .955, 0)), 'stone', 'body', line=1., contact=.5)
U = Sculpt(res=.0105, zone='stone', bone='head'); U.add(box((0, 1.300, 0), (.250, .205, .190), .018)); [U.add(box((x, 1.315, .185), (.022, .215, .020), .008), .004, 'rib') for x in (-.228, 0, .228)]; U.add(box((0, 1.530, 0), (.200, .045, .155), .012), .003, 'rib').add(box((0, 1.60, 0), (.145, .045, .115), .012), .003)
U.cut(box((0, 1.130, .16), (.155, .082, .13), .02), .006, 'maw'); [U.pair(box((-.115, 1.330, .20), (.082, .082, .035), .012), .004, 'rib')]
f.sculpt('tower', U, tris=860, weights='head', contact=.6)
f.eye('eyeL', (-.115, 1.330, .203), .090, 'head', deg=(0, -3, 0), iris='#ff7a2a', pupil=.40, irisr=.62, white='#fffbe0', lid='#7af0d8', lidopen=26, lidtilt=8, glow=.8, n=12, dens=1.4); c = f.coats_['lidL']; c.shine = 0; c.line = 0; c.crease = 0; c.ao = 0; c.dots = .2; c.solid = 0; c.glow = .3; f.get('eyeL').contact = 0; puffy(f)
f.add('browL', rounded((.185, .042, .050), .012, at=(-.115, 1.437, .222), deg=(0, 0, 0)), 'rib', 'browL', line=.9, contact=.5); f.mirror('browL')                                                  # window ledges
f.add('nose', merge(rounded((.052, .050, .050), .010, at=(0, 1.262, .222)), pipe([(0, 1.250, .220), (0, 1.225, .250)], [.018, .026], 7, 2)), 'brass', 'head', line=.8, contact=.5)
f.add('jaw', merge(rounded((.335, .045, .130), .014, at=(0, 1.040, .155)), rounded((.365, .032, .060), .010, at=(0, 1.030, .205))), 'rib', 'jaw', line=.9, contact=.5); f.add('teeth', same([rounded((.056, .056, .030), .008, at=(x, 1.183, .185)) for x in (-.105, -.035, .035, .105)]), 'bone', 'head', line=.7, contact=.3); f.add('awning', sheet(lambda u, v: np.stack([(u - .5) * (.34 + .05 * v), 1.240 - .022 * v, .195 + .075 * v], 1), 6, 1, .012), 'awning', 'head', line=.8, contact=.4)
f.add('carpet', sheet(lambda u, v: np.stack([(u - .5) * .15, 1.075 - .005 * v - .16 * ss(.35, 1, v), .10 + .20 * v - .03 * ss(.6, 1, v)], 1), 2, 7, .012, zones=('carpet', 'carpet')), 'carpet', lambda V: (lambda k: dict(carpet=1 - k, carpet1=k))(ss(1.03, .95, V[:, 1])), line=.8, contact=.3)
f.add('straps', same([sheet(lambda u, v, s=s: np.stack([s * (.165 + (u - .5) * .062 + .03 * v), .90 + .19 * v, .198 - .002 * v + 0 * u], 1), 1, 3, .012) for s in (-1, 1)]), 'denim', 'body', line=.8, contact=.4); f.add('buttons', same([turned([(0, 0), (.026, 0), (.024, .012), (0, .014)], 9, at=(s * .17, .925, .208), axis=(0, 0, 1)) for s in (-1, 1)]), 'brass', 'body', line=.7, contact=.3)

# ---- the tank on the roof
f.add('tank', turned([(0, 1.690), (.150, 1.690), (.158, 1.700), (.158, 1.745), (.163, 1.750), (.163, 1.765), (.158, 1.770), (.158, 1.875), (.163, 1.880), (.163, 1.895), (.158, 1.900), (.158, 1.925), (0, 1.925)], 12, zones=['wood'] * 3 + ['brass'] * 3 + ['wood'] + ['brass'] * 3 + ['wood'] * 2), 'wood', 'hat', line=.9, contact=.5)
f.add('roof', turned([(0, 1.915), (.196, 1.910), (.200, 1.922), (.060, 2.020), (.030, 2.045), (.034, 2.062), (0, 2.080)], 12), 'roof', 'hat', line=.9, contact=.5); f.add('stilts', same([pipe([(s * .115, 1.60, z * .095), (s * .118, 1.70, z * .100)], .014, 5, 2) for s in (-1, 1) for z in (-1, 1)]), 'wood', 'hat', line=.7, contact=.3)

# ---- the rope: a sling under both shoulders, the knot, and up
def tie(V): k = ss(1.25, 2.10, V[:, 1]); return dict(body=1 - k, knot=k)                                                          # noqa: E302,E704


f.add('sling', merge(*[pipe([(s * .20, .90, -.215), (s * .29, 1.10, -.130), (s * .275, 1.50, -.050), (s * .225, 1.85, -.02), (s * .06, 2.17, 0), (0, 2.23, 0)], .0145, 5, 11) for s in (-1, 1)]), 'rope', tie, line=.8, contact=.4)
f.add('knot', merge(globe((0, 2.245, 0), (.085, .075, .080), 9, 6), ring((0, 2.245, 0), .070, .026, 12, 5, deg=(38, 0, 28)), ring((0, 2.245, 0), .070, .026, 12, 5, deg=(-40, 0, -30))), 'hot', 'knot', line=.8, contact=.4); f.add('rope', pipe([(0, 2.28, 0), (0, 2.42, .006), (0, 2.56, 0)], [.026, .019, .019], 7, 4), 'rope', 'rope', line=.8, contact=.3)

# ---- arms, gloves, what they hold
f.add('armL', pipe([(-.245, 1.04, 0), (-.385, 1.055, -.01), (-.500, 1.13, 0), (-.565, 1.24, .05), (-.600, 1.35, .10)], [.062, .058, .054, .048, .044], 7, 9), 'sleeve', Chain(['armL', 'foreL', 'handL'], (-.61, 1.44, .13), .4), line=.9, contact=.5, dens=.95)
f.add('arxL', pipe([(-.250, .84, .02), (-.385, .79, .0), (-.500, .72, .02), (-.545, .68, .13), (-.560, .66, .25)], [.062, .058, .054, .048, .044], 7, 9), 'sleeve', Chain(['arxL', 'foxL', 'haxL'], (-.56, .65, .34), .4), line=.9, contact=.5, dens=.95)
G = Sculpt(res=.0078, zone='glove', bone='handL'); G.add(ell((-.612, 1.425, .125), (.060, .066, .050))).add(torus((-.602, 1.365, .105), .046, .018, (16, 0, 8)), .008); [G.add(tube([(-.612 + x, 1.450, .150), (-.612 + x * 1.1, 1.462, .200), (-.612 + x, 1.420, .212)], .0235), .012) for x in (-.040, 0, .040)]; G.add(tube([(-.570, 1.420, .150), (-.545, 1.440, .190), (-.560, 1.470, .200)], .022), .012); f.sculpt('gloveL', G, tris=205, weights='handL', contact=.5, dens=1.1)
f.mirror('armL', 'arxL', 'gloveL'); MV = V3(-.56, .645, .315) - V3(-.612, 1.425, .125); f.again('gloveL', 'gloveXL', 'haxL', pos=tuple(MV)); f._copy(f.get('gloveL'), 'gloveXR', lambda m: m.at(pos=tuple(MV)).flip(), True).weights = 'haxR'
f.add('squeegee', merge(pipe([(-.612, 1.33, .195), (-.612, 1.62, .195)], .0170, 7, 2, cap='flat').zoned('orange'), rounded((.300, .040, .040), .012, at=(-.612, 1.640, .195)).zoned('orange'), rounded((.310, .055, .014), .004, at=(-.612, 1.680, .195)).zoned('rubber')), 'orange', 'handL', line=.8, contact=.4)
SP = Sculpt(res=.0115, zone='sponge', bone='handR'); SP.add(box((.612, 1.475, .215), (.105, .062, .050), .025)); f.sculpt('sponge', SP, tris=120, weights='handR', contact=.4)
f.add('bottle', merge(turned([(0, .545), (.055, .545), (.064, .560), (.064, .640), (.050, .680), (.026, .700), (.026, .715), (0, .715)], 10, at=(-.56, 0, .365)).zoned('mint'), rounded((.046, .050, .105), .012, at=(-.56, .735, .385)).zoned('orange'), pipe([(-.56, .735, .43), (-.56, .735, .465)], [.014, .020], 6, 2, cap='flat').zoned('orange'), pipe([(-.56, .720, .42), (-.56, .680, .44)], .009, 5, 2).zoned('orange')), 'mint', 'haxL', line=.8, contact=.4)
f.add('pail', turned([(0, .345), (.092, .345), (.098, .352), (.130, .545), (.140, .552), (.138, .566), (.124, .562), (.118, .535), (0, .530)], 16, at=(.56, 0, .315), zones=['pail'] * 7 + ['foam']), 'pail', 'pail', line=.9, contact=.4); f.add('handle', pipe([(.56 - .134, .550, .315), (.56 - .10, .635, .315), (.56, .668, .315), (.56 + .10, .635, .315), (.56 + .134, .550, .315)], .010, 5, 9), 'brass', 'pail', line=.7, contact=.3)
FO_ = np.random.RandomState(3); f.add('foam', same([globe((.56 + x, .555 + h, .315 + z), (r, r * .85, r), 6, 4) for x, z, h, r in ((-.05, .02, .010, .056), (.045, -.035, .016, .060), (.040, .050, .008, .050), (-.03, -.055, .010, .052))]), 'foam', 'pail', line=.8, contact=.2)
B = Sculpt(res=.0105, zone='boot', bone='footL'); B.add(ell((-.165, .072, .070), (.082, .062, .130))).add(cone((-.160, .09, -.01), (-.160, .230, .0), .074, .080), .035).keep(plane((0, -1, 0), -.022), .008); B.welt(plane((0, 1, 0), .215), .010, .012); f.sculpt('bootL', B, tris=230, weights='footL', contact=.6); f.add('shinL', pipe([(-.150, .47, .01), (-.160, .34, .035), (-.160, .20, .0)], [.078, .070, .066], 8, 6), 'denim', Chain(['legL', 'shinL', 'footL'], (-.16, .0, 0), .4), line=.9, contact=.5); f.mirror('shinL', 'bootL')

N0 = dict(grime=0, scuff=0); f.coat('stone', '#ffe2c4', shade='#b86a9a', hi='#ffffff', shine=.05, glow=.10, grime=.15, scuff=.2); f.coat('rib', '#ffb48a', shade='#a84a7a', hi='#fff0d8', shine=.08, glow=.08, **N0); f.coat('denim', '#2a78ff', shade='#1a1f9a', hi='#a8dcff', shine=.08, glow=.06, grime=.15, scuff=.2); f.coat('sleeve', '#ffffff', shade='#8a80e0', hi='#ffffff', glow=.12, **N0); f.coat('brass', '#ffb42a', shade='#a8481c', hi='#fff0a8', shine=.6, glow=.12, **N0); f.coat('maw', '#6a0a3a', shade='#30041c', light=0, glow=.1); f.coat('bone', '#fffbe8', shade='#d8a8c0', glow=.15, **N0)
f.coat('awning', '#ff4a3a', shade='#9a1a4a', hi='#ffd0b0', glow=.15, **N0); f.coat('carpet', '#ff2f4a', shade='#9a0f4a', hi='#ffb0b0', glow=.18, **N0); f.coat('wood', '#c8683a', shade='#5e1f4a', hi='#ffc890', shine=.05, grime=.2, scuff=.2); f.coat('roof', '#22c8b0', shade='#125a8a', hi='#c8fff0', shine=.2, glow=.08, **N0); f.coat('rope', '#ffcf9a', shade='#a85a5a', hi='#fff4d8', glow=.12, **N0); pink(f, 'hot'); f.coat('glove', '#ff7a2a', shade='#9a2a4a', hi='#ffe0b0', shine=.35, glow=.10, **N0); f.coat('orange', '#ff7a2a', shade='#9a2a4a', hi='#ffe0a8', shine=.35, glow=.12, **N0)
f.coat('rubber', '#3a2a7a', shade='#160c40', hi='#9a90ff', shine=.3, **N0); f.coat('sponge', '#7af0a0', shade='#1f8a8a', hi='#e8ffe8', glow=.15, **N0); f.coat('mint', '#4affc0', shade='#149a9a', hi='#f0fff8', shine=.5, glow=.3, **N0); f.coat('pail', '#8a5aff', shade='#3a1a9a', hi='#dcc8ff', shine=.4, glow=.1, **N0); f.coat('foam', '#ffffff', shade='#a8c0ff', hi='#ffffff', glow=.45, ao=.4, **N0); f.coat('boot', '#22c8b0', shade='#125a8a', hi='#d8fff4', shine=.55, glow=.08, **N0)


@f.under
def pattern(t):
    P = t.P; X, Y, Z = P.T; s = t.at('stone'); side = np.abs(X) > .235; back = Z < -.15; LIT = (np.sin(np.floor(Y / .098) * 12.9 + np.floor((np.where(side, Z, X)) / .100) * 7.7) * 43758.5) % 1                                  # lit windows round the sides and the back
    q = np.where(side, Z, X); u, v = np.abs(np.mod(q / .100, 1) - .5) * .100, np.abs(np.mod(Y / .098, 1) - .5) * .098; w = s * (side | back) * (Y < 1.52) * (Y > .90); t.fill(w * t.edge(np.maximum(u - .032, v - .034)), '#ffb48a'); t.fill(w * t.edge(np.maximum(u - .026, v - .028)) * (LIT < .55), '#5af0ff'); t.fill(w * t.edge(np.maximum(u - .026, v - .028)) * (LIT >= .55), '#4a2a9a')
    a = t.at('awning'); t.fill(a * (np.mod(X / .064 + .25, 1) < .5), '#fff4e0'); c = t.at('sleeve'); t.fill(c * (np.mod(np.abs(X) / .050 + Z / .07 - np.abs(Y - .94) / .05 * .5, 1) < .5), '#ff4a5a')
    d = t.at('denim'); t.fill(d * t.line(np.maximum(np.abs(X) - .100, np.abs(Y - .765) - .055), .006) * (Z > .1), '#ffb42a'); k = t.at('carpet'); t.fill(k * (np.abs(np.abs(X) - .058) < .007), '#ffd89a'); r = t.at('rope'); t.fill(r * (np.mod(Y / .045 + np.arctan2(Z, X) / TAU, 1) < .28), '#d8864a'); w = t.at('wood'); t.fill(w * (np.mod(np.arctan2(X, Z) / TAU * 18, 1) < .10), '#5e1f4a')
    h = t.at('hot'); t.fill(h * (np.mod(Y / .03 + np.arctan2(Z, X) / TAU * 3, 1) < .22), '#ffd0ea'); n = t.noise(22, 1, 3); t.fill(t.at('sponge') * (n > .60), '#2f9a80')


@f.over
def ink(t): lids(t, f, color='#7af0d8', lines=()); [t.stitch([(s * (.165 + x), .90, .2), (s * (.195 + x), 1.08, .2)], w=.004, color='#c8f0ff', on='denim') for s in (-1, 1) for x in (-.022, .022)]


# ================================================================================================ moves: a clock weight on a rope, four hands that never agree
TOP = 2.56; FO = [(['hat'], 4., .35, .25), (['pail'], 1.6, .2, .9), (['carpet', 'carpet1'], 3., .3, .4)]
R_ = Puppet(dict(LH=[-.66, 1.36, -.30], RH=[.60, 1.30, .22], lw=[0, 0, 0], rw=[0, 0, 0], XL=[-.56, .78, .30], XR=[.58, .68, .28], xl=[0, 0, 0], xr=[0, 0, 0], LF=[-.165, .11, 0], RF=[.165, .11, 0], lf=[14, -10, 0], rf=[14, 10, 0], le=[-1, -.5, -.2], re=[1, -.5, -.2], xe=[1, -.5, -.6], brow=[0.], lid=[0.], look=[0., 0.], sw=[0., 0.], kn=[0.], carp=[0., 0.], hat=[0.]), knee=(.15, 0, 1), hands='root',
            before=lambda p, g, to, Ro: (p.rot('body', *(-.35 * V3(g['sw'][1], 0, g['sw'][0]))), g)[1],
            after=lambda p, g, to, Ro: ([(p.ik('arx' + q, 'fox' + q, 'hax' + q, to(g['X' + q]), Ro @ (g['xe'] * (s, 1, 1)), flat=False), p.face('hax' + q, Ro @ rot(g['x' + q.lower()]))) for q, s in (('L', -1), ('R', 1))], p.rot('browL', 0, 0, g['brow'][0]), p.rot('browR', 0, 0, -g['brow'][0]), p.move('browL', y=-.0006 * g['brow'][0]), p.move('browR', y=-.0006 * g['brow'][0]), [p.rot('lid' + q, g['lid'][0]) for q in 'LR'], [p.rot('eye' + q, -g['look'][1], g['look'][0]) for q in 'LR'], p.rot('knot', 0, 0, g['kn'][0]), p.rot('carpet', g['carp'][0]), p.size('carpet', 1, 1, 1 + g['carp'][1]), p.move('hat', y=g['hat'][0])))
mk, track = R_.mk, R_.track; I0 = mk()


def on(p, v, a=0., b=0., y=0.):                                                                                                    # a = swing to his left and right, b = to and fro, all about the top of the rope
    p.rot('root', b, 0, a); r = V3(TOP * np.sin(np.radians(a)), TOP * (1 - np.cos(np.radians(a))) + TOP * (1 - np.cos(np.radians(b))) + y, TOP * np.sin(np.radians(b)) * -1); p.move('root', *(r * (1, 1, 1))); return R_.on(p, v)


def hang(p, t, u):
    s, c = np.sin(TAU * u), np.cos(TAU * u); on(p, mk(hip=[0, .012 * np.sin(2 * TAU * u), 0], hr=[0, 5 * s, 0], hd=[2, 8 * np.sin(TAU * u + .6), -3 * s], RH=[.60 + .03 * c, 1.30 + .05 * s, .22], rw=[0, 0, 10 * c], XL=[-.56, .78 + .04 * c, .30], xl=[8 * s, 0, 0], LF=[-.165 - .02 * s, .11, .05 * c], RF=[.165 - .02 * s, .11, -.05 * c], look=[14 * np.sin(TAU * u + .6), 0], carp=[4 * s, 0]), a=2.6 * s); blink(p, u, .30, .36, 60); blink(p, u, .72, .77, 60)


f.clip('idle', 2.6, loop=True, fn=hang, follow=FO); f.clip('hang', 2.6, loop=True, fn=hang, follow=FO)


def crawl(p, t, u):                                                                                                               # sideways along the wall behind him, hand over hand over hand over hand
    g = {}; W = -.66
    for k, (n, x, y) in enumerate((('LH', -.42, 1.40), ('XL', -.40, .74), ('XR', .40, .70), ('RH', .42, 1.36))): z, up, down = stride(u, .9, .10, .62, k / 4.); g[n] = [x + z * .72, y, W + 1.3 * up]
    s = np.sin(TAU * 2 * u); on(p, mk(hip=[.02 * s, .02 * abs(s), -.12], hr=[-6, 12, 5 * s], br=[4, 0, 0], hd=[4, 40, -4 * s], look=[22, 0], lw=[-70, 0, 0], rw=[-70, 0, 0], xl=[-60, 0, 0], xr=[0, 0, 0], le=[-1, -1, .2], re=[1, -1, .2], xe=[1, -1, .2], LF=[-.17 + .10 * np.sin(TAU * u), .14, -.42], RF=[.17 + .10 * np.sin(TAU * u + np.pi), .14, -.42], lf=[-60, 0, 0], rf=[-60, 0, 0], brow=4, **g))


f.clip('move', 1.0, loop=True, fn=crawl, events=[(.0, 'step'), (.25, 'step'), (.5, 'step'), (.75, 'step')], follow=FO); f.clip('crawl', 1.0, loop=True, fn=crawl, events=[(.0, 'step'), (.25, 'step'), (.5, 'step'), (.75, 'step')], follow=FO)


def clean(p, t, u):                                                                                                               # his back to you, his whole heart in the glass
    s, c = np.sin(TAU * u), np.cos(TAU * u); on(p, mk(ry=172, hip=[.02 * s, .01 * abs(c), 0], hr=[0, 5 * s, 3 * s], hd=[4 + 6 * c, 10 * s, 6 * s], LH=[-.34 + .30 * s, 1.46 + .10 * abs(c), .50], lw=[70, 0, -24 * c], RH=[.40 + .16 * c, 1.18 + .16 * s, .52], rw=[0, 0, 40 * s], XL=[-.44, .86, .44], xl=[-10 * max(c, 0), 20, 0], XR=[.62, .66 + .03 * s, .16], le=[-1, -.3, 0], re=[1, -.3, 0], brow=-8, lid=12, carp=[-16, -.2], LF=[-.17, .12, .10], RF=[.17, .12, .10], lf=[-20, 0, 0], rf=[-20, 0, 0]), a=1.4 * s)


f.clip('clean', 1.2, loop=True, fn=clean, follow=FO)
BK = mk(hip=[0, .02, -.02], hr=[0, 34, -4], br=[-6, 24, 0], hd=[6, -52, 0], XR=[.52, .98, -.46], xr=[-70, 0, -10], LH=[-.52, 1.34, .46], lw=[60, 0, 0], RH=[.40, 1.62, .16], rw=[0, 0, 20], XL=[-.60, .90, .36], xl=[-10, 0, 0], brow=18, lid=-6, jaw=16, carp=[0, .2], look=[-8, 0]); SO = mk(BK, hip=[0, -.02, .08], hr=[10, -30, 4], br=[12, -26, 0], hd=[-10, 46, 0], XR=[.30, 1.02, .78], xr=[74, 0, 20], RH=[.62, 1.06, -.12], LH=[-.62, 1.10, -.10], jaw=22, brow=22, look=[0, 0]); a_ = track([(0, I0, None), (.14, mk(XR=[.50, .56, .42], hip=[0, -.03, .02], br=[8, -8, 0], brow=12), 'ease'), (.46, BK, 'back'), (.7, BK, None)]); d_ = track([(0, BK, None), (.20, SO, 'in'), (.32, mk(SO, xr=[96, 0, 24], hip=[0, .01, .12]), 'out'), (.8, I0, 'ease')])


def tell(p, t, u): on(p, a_(t), b=-5 * ramp(t, .14, .46)); q = tremble(t, .40, .45, .69, 9); p.rot('pail', 0, 0, 7 * q)
f.clip('tell', .7, fn=tell, follow=FO)                                                                                            # noqa: E305
f.clip('soap', .8, fn=lambda p, t, u: (on(p, d_(t), b=key(t, (0, -5), (.22, 9, 'in'), (.45, -4, 'ease'), (.8, 0, 'ease'))), p.size('foam', 1) if 'foam' in f.sk.names else None), events=dict(fire=.24), follow=FO)
FA = mk(hip=[0, 0, 0], hr=[-10, 0, 0], br=[-8, 0, 0], hd=[16, 0, 0], LH=[-.52, 1.72, .10], RH=[.52, 1.72, .10], XL=[-.74, 1.0, .20], XR=[.74, 1.0, .20], lw=[-10, 0, 30], rw=[-10, 0, -30], xl=[-30, 0, 0], xr=[-30, 0, 0], LF=[-.26, .16, .10], RF=[.26, .16, .14], lf=[30, 0, 0], rf=[30, 0, 0], brow=-24, lid=-22, jaw=30, carp=[-60, .5], hat=.12, look=[0, -16], le=[-1, .1, 0], re=[1, .1, 0])


def up_rope(p, k): p.move('knot', y=.10 * k); p.rot('knot', 60 * k, 0, 40 * k); p.size('rope', 1 - .985 * k)                                    # noqa: E302   the rope is gone, the knot flies


HO = mk(hd=[14, 0, 0], look=[0, 20], lid=-24, brow=-20, LH=[-.60, 1.30, .20], RH=[.60, 1.30, .20])                                  # one moment of thought


def drop(p, t, u): on(p, track([(0, I0, None), (.06, mk(HO, hip=[0, .05, 0]), 'out'), (.24, HO, None), (.4, FA, 'in')])(t)); up_rope(p, ramp(t, .03, .10))
f.clip('drop', .4, fn=drop, events=dict(snap=.05), follow=FO)                                                                     # noqa: E305


def falling(p, t, u): s, c = np.sin(TAU * u), np.cos(TAU * u); on(p, mk(FA, LH=[-.52 - .10 * c, 1.72 + .10 * s, .10 + .20 * s], RH=[.52 + .10 * c, 1.72 + .10 * c, .10 - .20 * s], XL=[-.74, 1.0 + .16 * c, .20 + .1 * s], XR=[.74, 1.0 + .16 * s, .20 + .1 * c], LF=[-.26, .16 + .06 * s, .10 + .14 * c], RF=[.26, .16 - .06 * s, .10 - .14 * c], br=[-8, 0, 5 * s], carp=[-60 + 14 * s, .5], hat=.12 + .03 * s)); up_rope(p, 1)
f.clip('falling', .5, loop=True, fn=falling)                                                                                      # noqa: E305
ST = mk(hip=[0, -.33, 0], hr=[0, 0, 0], br=[4, 0, 0], hd=[0, 0, 0], LF=[-.30, .10, .30], RF=[.30, .10, .30], lf=[-64, -24, 0], rf=[-64, 24, 0], LH=[-.58, .40, .24], RH=[.58, .40, .24], lw=[90, 0, 40], rw=[70, 0, -40], XL=[-.42, .40, .46], XR=[.62, .36, .30], xl=[30, -30, 0], xr=[0, 0, 0], brow=-22, lid=22, jaw=20, carp=[10, .4])


def squish(p, k): p.size('hips', 1 + .22 * k, 1 - .42 * k, 1 + .22 * k)


def splat(p, t, u): on(p, track([(0, FA, None), (.05, mk(ST, hip=[0, -.40, 0], jaw=34, hat=0), 'in'), (.20, mk(ST, hip=[0, -.26, 0], hat=.16), 'out'), (.36, ST, 'in'), (1.0, ST, None)])(t)); up_rope(p, 1); squish(p, key(t, (0, 0), (.05, 1, 'in'), (.16, -.35, 'out'), (.30, .30), (.44, 0))); p.rot('hat', 0, 0, 20 * np.sin(t * 22) * np.exp(-t * 4)); spin_eyes(p, u, 24 * ramp(t, .05, .2), 2)
f.clip('splat', 1.0, fn=splat, events=dict(land=.05), follow=[(['carpet', 'carpet1'], 3., .3, .4)])                               # noqa: E305


def stun(p, t, u): a = TAU * u; s, c = np.sin(a), np.cos(a); on(p, mk(ST, hr=[0, 0, 5 * s], br=[4 + 4 * c, 0, 8 * s], hd=[7 * c, 0, 12 * np.sin(a + .7)], LH=[-.58, .40 + .03 * s, .24], RH=[.58, .40 - .03 * s, .24], hat=.01 + .01 * s)); up_rope(p, 1); spin_eyes(p, u, 24, 2); p.rot('hat', 0, 0, 7 * np.sin(a + 1.2))
f.clip('stun', 1.6, loop=True, fn=stun, follow=[(['carpet', 'carpet1'], 3., .3, .4)])                                             # noqa: E305
f.clip('spawn', 1.0, fn=lambda p, t, u: on(p, track([(0, mk(FA, LF=[-.10, .30, .16], RF=[.10, .30, .16]), None), (.42, mk(FA, LF=[-.16, .16, .1], RF=[.16, .16, .1]), None), (.55, mk(hip=[0, -.05, 0], hd=[12, 0, 0], LF=[-.18, .08, .02], RF=[.18, .08, .02], brow=10, lid=20), 'out'), (.72, mk(hip=[0, .03, 0], hd=[-6, 0, 0], brow=8), 'ease'), (1.0, I0, 'ease')])(t), y=1.9 * (1 - ramp(t, 0, .50)) - .10 * bump(t, .46, .74)), events=dict(land=.50), follow=FO)
f.clip('hurt', .3, fn=lambda p, t, u: on(p, mk(hip=[0, .02 * hit(u), 0], br=[-10 * hit(u), 12 * hit(u), 0], hd=[-12 * hit(u), 0, 12 * hit(u)], brow=-22 * hit(u), lid=40 * hit(u), jaw=22 * hit(u), hat=.07 * hit(u), kn=20 * hit(u)), a=-3.5 * hit(u), b=-4 * hit(u)))


def taunt(p, t, u):                                                                                                               # rolls out the red carpet, wipes the lens of nobody: tut tut tut
    TA = mk(hip=[0, 0, .04], hd=[8, 0, 0], RH=[.20, 1.40, .62], rw=[60, 0, 0], LH=[-.60, 1.62, .10], XR=[.60, .74, .26], XL=[-.30, .84, .56], xl=[-6, 10, 0], brow=14, lid=14, jaw=20, carp=[-10, 1.0]); on(p, track([(0, I0, None), (.24, TA, 'back'), (1.05, TA, None), (1.4, I0, 'ease')])(t)); k = ramp(t, .2, .3) * (1 - ramp(t, .95, 1.05)); s = np.sin(TAU * (t - .2) / .4); p.rot('head', 0, 0, 9 * s * k); p.move('foreR', x=.0); p.rot('armR', 0, 9 * s * k, 0); p.rot('armL', 0, 0, 7 * s * k)


f.clip('taunt', 1.4, fn=taunt, follow=FO)


def die(p, t, u):                                                                                                                 # one last wipe, then he folds up floor by floor
    on(p, track([(0, I0, None), (.14, mk(HO, jaw=26, hat=.2), 'out'), (.42, mk(ST, hip=[0, -.40, 0]), 'in'), (.55, mk(ST, hip=[0, -.30, 0]), 'out'), (.66, mk(ST, lid=48), 'in'), (1.3, mk(ST, lid=60, br=[14, 0, 0], hd=[22, 0, 0], carp=[20, 1.1], jaw=30), 'ease')])(t)); up_rope(p, ramp(t, .1, .2)); k = ramp(t, .66, .9); p.size('body', 1 + .10 * k, 1 - .30 * k, 1 + .10 * k); p.size('head', 1 + .06 * k, 1 - .22 * k, 1 + .06 * k); squish(p, .5 * bump(t, .40, .6)); p.move('knot', y=-1.45 * ramp(t, .2, .7) ** 2, z=.45 * ramp(t, .2, .7)); p.size('knot', 1 - .1 * k)


f.clip('die', 1.3, fn=die, events=dict(land=.42), follow=[(['carpet', 'carpet1'], 3., .3, .4)])
f.hit('knot', 'sphere', .20, (0, .02, 0), 'rope'); f.hit('head', 'box', (.56, .56, .48), (0, .24, 0)); f.hit('hat', 'box', (.42, .46, .42), (0, .20, 0)); f.hit('body', 'box', (.58, .34, .46), (0, .16, 0)); f.hit('hips', 'box', (.60, .42, .44), (0, .14, 0))
for q, s in (('L', -1), ('R', 1)): f.hit('fore' + q, 'sphere', .15, (0, .04, .02)); f.hit('hand' + q, 'sphere', .19, (0, .15, .08)); f.hit('fox' + q, 'sphere', .15, (0, -.02, .06)); f.hit('hax' + q, 'sphere', .15, (0, 0, .08)); f.hit('shin' + q, 'box', (.20, .34, .20)); f.hit('foot' + q, 'box', (.20, .24, .32), (0, .02, .05))
f.hit('pail', 'box', (.30, .30, .30), (0, -.16, .055)); f.hit('knot', 'box', (.34, .46, .16), (0, -.26, 0))
f.point('rope', 'rope', (0, TOP, 0), model=True); f.point('mouth', 'jaw', (0, 1.13, .24), model=True); f.point('hand1', 'handL', (-.612, 1.70, .195), model=True); f.point('hand2', 'handR', (.612, 1.475, .27), model=True); f.point('hand3', 'haxR', (.56, .60, .33), model=True); f.point('hand4', 'haxL', (-.56, .735, .47), model=True); f.point('bucket', 'pail', (.56, .58, .315), model=True)
if __name__ == '__main__': f.main()

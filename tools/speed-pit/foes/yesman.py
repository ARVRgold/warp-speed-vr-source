"""YES MAN: a suit whose head is a foam thumbs-up on a spring. Agrees with everybody, most of all while he hits you with the briefcase. Proud of: his star of the month. Hit: the thumb whips, the grin stays."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))                                                    # noqa: E401,E702
from _f3a import *                                                                                                                # noqa: F401,F403

f = Foe('yesman', 'YES MAN', 'Great point. Great point. Great point.', floor=3, size=1.8, radius=.40, height=1.95, tex=1024, pen=.0066, accent='#b8f52a', stats=dict(hp=165, speed=2.2), stride=1.08, stance='body rx3; head rx-3', aim='head', aimLimit=(50, 22), pitch=6)
f.bone('root', None, (0, 0, 0)); f.bone('hips', 'root', (0, .66, 0)); f.bone('body', 'hips', (0, .76, 0))
f.bone('neck0', 'body', (0, 1.150, 0)); f.bone('neck1', 'neck0', (0, 1.205, 0)); f.bone('neck2', 'neck1', (0, 1.260, 0)); f.bone('head', 'neck2', (0, 1.315, 0)); f.bone('jaw', 'head', (0, 1.515, -.02)); f.bone('thumb', 'head', (0, 1.690, -.03)); f.bone('thumb1', 'thumb', (.004, 1.805, -.045))
SH, EL, HA = V3(-.285, 1.075, .0), V3(-.455, .915, -.03), V3(-.62, .72, .03)
for s, S_ in ((-1, 'L'), (1, 'R')):
    m = V3(-s, 1, 1); f.bone('arm' + S_, 'body', SH * m); f.bone('fore' + S_, 'arm' + S_, EL * m); f.bone('hand' + S_, 'fore' + S_, HA * m); f.bone('leg' + S_, 'hips', (s * .088, .64, 0)); f.bone('shin' + S_, 'leg' + S_, (s * .105, .37, .02)); f.bone('foot' + S_, 'shin' + S_, (s * .108, .085, -.01))
f.bone('case', 'handL', HA + (0, -.045, .02)); f.bone('paper', 'handR', HA * (-1, 1, 1) + (0, .02, .05)); f.bone('tie', 'body', (0, 1.085, .125)); f.bone('tie1', 'tie', (0, .95, .150))

# ---- the head: a foam fist, thumb up. The mouth is the gap between the second and the third finger
FY = (1.668, 1.585, 1.452, 1.375); FR = (.054, .050, .048, .042)
S = Sculpt(res=.0089, zone='foam', bone='head')
S.add(box((0, 1.545, -.035), (.158, .175, .115), .085)).add(cone((0, 1.36, -.01), (0, 1.46, -.02), .105, .13), .04)
S.add(tube([(.0, 1.67, -.03, ), (.010, 1.80, -.045), (.0, 1.915, -.022)], [.085, .064, .060], 14), .045, 'foam', 'thumb1').add(ell((.0, 1.885, -.010), (.068, .072, .060)), .03, 'foam', 'thumb1')
for i, (y, r) in enumerate(zip(FY, FR)): S.add(tube([(-.150, y, -.05), (-.160, y, .035), (-.105, y - .002, .115), (0, y - .004, .142), (.095, y - .002, .125), (.135, y, .070)], [r, r, r, r, r, r * .95], 18), .012, 'foam', 'jaw' if i > 1 else 'head')
S.cut(tube([(-.136, 1.560, .115), (-.075, 1.526, .172), (0, 1.512, .185), (.075, 1.526, .172), (.136, 1.560, .115)], [.018, .036, .042, .036, .018], 14), .008, 'maw', 'head')
f.sculpt('fist', S, tris=1420, weights=Soft(.035), wobble=.06)
GX = np.linspace(-.105, .105, 7)
f.add('teeth', same([rounded((.0345, .044, .022), .008, (0, x * 330, -x * 170), (x, 1.531 + x * x * 2.0, .174 - x * x * 3.6)) for x in GX]), 'tooth', 'head', line=.45, contact=.15)
f.add('unders', same([rounded((.0345, .036, .022), .008, (0, x * 330, -x * 170), (x, 1.493 + x * x * 2.2, .168 - x * x * 3.6)) for x in GX[1:-1]]), 'tooth', 'jaw', line=.45, contact=.15)
f.eye('eyeL', (-.082, 1.650, .150), .076, 'head', deg=(-3, -5, 0), iris='#ff3f98', pupil=.30, irisr=.44, lid='#ff9ad0', lidopen=66, lidtilt=10, glow=.45, dens=1.5, n=14, flat=.86); f.get('eyeL').contact = .0
GR = lambda s: ring((s * .084, 1.648, .212), .083, .0135, 13, 5, (88, 0, 0), 1.)                                                   # noqa: E731
f.add('glasses', merge(GR(-1), GR(1), pipe([(-.012, 1.668, .222), (0, 1.678, .228), (.012, 1.668, .222)], .012, 5, 4, cap='flat'), *[pipe([(s * .166, 1.655, .205), (s * .188, 1.660, .150), (s * .186, 1.655, .02)], .010, 5, 5, cap='flat') for s in (-1, 1)]), 'frame', 'head', line=.7, contact=.4)
f.add('cuff', turned([(0, 1.296), (.105, 1.296), (.120, 1.306), (.126, 1.350), (.128, 1.392), (.118, 1.398), (.09, 1.385), (0, 1.385)], 14), 'cuffw', 'head', contact=.4)
f.add('spring', spring((0, 1.128, 0), (0, 1.310, 0), .062, .0135, 3.2, 5, 26), 'chrome', Chain(['neck0', 'neck1', 'neck2'], (0, 1.315, 0), .9), line=.7)

# ---- the suit: all shoulders
S = Sculpt(res=.0105, zone='suit', bone='body')
S.add(box((0, .985, -.005), (.215, .15, .098), .08)).add(ell((0, .86, .0), (.185, .16, .115)), .05).pair(box((-.235, 1.092, -.005), (.095, .036, .098), .034, (0, 0, 7)), .03).add(cone((0, .80, 0), (0, .645, -.005), .150, .178), .05, 'suit', 'hips').keep(plane((0, -1, 0), -.600), .012).cut(cone((0, .52, 0), (0, .635, 0), .165, .10), .01, 'lining', 'hips').cut(box((0, .60, .20), (.018, .13, .12), .01, (0, 0, 8)), .01, 'lining', 'hips')
S.add(torus((0, 1.128, .004), .078, .026, (10, 0, 0), .7), .012, 'shirt')
f.sculpt('jacket', S, tris=980, weights=Soft(.07))
f.add('tie', merge(pipe([(0, 1.075, .124), (0, 1.02, .136), (0, .93, .150), (0, .845, .152), (0, .800, .146)], [.020, .026, .038, .046, .010], 6, 8, flat=.38, up=(1, 0, 0), cap='flat'), rounded((.054, .044, .036), .012, (12, 0, 0), (0, 1.092, .120), 1.25)), 'tie', Chain(['tie', 'tie1'], (0, .80, .15), .8), wobble=.5, line=.8)
f.add('buttons', same([turned([(0, -.006), (.019, -.006), (.021, .003), (.012, .009), (0, .007)], 8).at(S.ray((.036, y, .5), (0, 0, -1), .001)[0], (88, 0, 0)) for y in (.745, .675)]), 'gold', 'body', line=.6)
f.add('armL', pipe([SH + (.06, .015, 0), SH, (SH + EL) / 2, EL, (EL + HA) / 2, HA + (.030, .036, 0)], [.060, .066, .056, .053, .050, .054], 8, 9), 'suit', Chain(['armL', 'foreL', 'handL'], tuple(HA + (-.12, -.14, .02)), .7)); f.add('sleeveL', turned([(0, -.012), (.050, -.012), (.054, 0), (.052, .035), (0, .035)], 9).at(HA + (.020, .024, 0), R=look(EL - HA)), 'shirt', 'handL', line=.8, contact=.45); f.mirror('armL', 'sleeveL')
S = Sculpt(res=.0085, zone='glove', bone='handL'); S.add(ell(HA + (-.006, -.022, .006), (.048, .056, .054)))
for a, b, r in (((-.02, -.045, -.022), (.020, -.080, -.022), .021), ((-.02, -.050, .010), (.024, -.088, .012), .022), ((-.02, -.040, .042), (.020, -.074, .046), .020), ((.025, -.005, .040), (.048, -.040, .058), .019)): S.add(cone(HA + a, HA + b, r, r), .012)
f.sculpt('handL', S, tris=170, weights='handL', dens=1.1); f.mirror('handL')
f.add('legL', pipe([(-.075, .690, 0), (-.090, .61, .0), (-.104, .48, .012), (-.106, .36, .016), (-.108, .26, .006), (-.110, .185, .0)], [.095, .098, .084, .074, .072, .082], 8, 9, shape=lambda a: 1 + .10 * np.maximum(0, np.cos(a - np.pi / 2)) ** 6 + .10 * np.maximum(0, np.cos(a + np.pi / 2)) ** 6), 'suit', Chain(['hips', 'legL', 'shinL'], (-.108, .08, 0), .7)); f.add('sockL', pipe([(-.108, .215, .0), (-.108, .150, -.004), (-.108, .075, -.006)], [.042, .040, .044], 7, 4, cap='flat'), 'sock', lambda V: dict(shinL=ss(.08, .16, V[:, 1]), footL=1 - ss(.08, .16, V[:, 1])), line=.7); f.mirror('legL', 'sockL')
S = Sculpt(res=.0095, zone='shoe', bone='footL'); S.add(ell((-.110, .055, .035), (.058, .050, .115))).add(ell((-.114, .050, .150), (.050, .044, .085), (-6, -4, 0)), .03).add(box((-.109, .028, -.055), (.042, .028, .032), .010), .006).keep(plane((0, -1, 0), 0), .004)
f.sculpt('shoeL', S, tris=200, weights='footL'); f.mirror('shoeL')

# ---- briefcase and paper plane
CC = HA + V3(0, -.225, .02)
f.add('casebox', rounded((.44, .30, .105), .028, at=CC), 'case', 'case'); f.add('caseband', merge(rounded((.452, .024, .118), .008, at=CC + (0, .045, 0))), 'chrome', 'case', line=.6); f.add('handle', pipe([CC + (-.065, .145, 0), CC + (-.060, .180, 0), CC + (0, .190, 0), CC + (.060, .180, 0), CC + (.065, .145, 0)], .0145, 6, 9, cap='flat'), 'shoe', 'case', line=.8)
f.add('locks', same([rounded((.052, .058, .018), .007, at=CC + (x, .052, .058)) for x in (-.125, .125)]), 'gold', 'case', line=.7, dens=1.3); f.add('corners', same([globe(CC + (sx * .200, sy * .130, .036), (.034, .034, .026), 7, 4) for sx in (-1, 1) for sy in (-1, 1)]), 'chrome', 'case', line=.6)
PP = f.sk.pos('paper') + V3(0, .03, .02); wing = plate([(0, .20), (.125, -.13), (0, -.095)], .011, .004)
f.add('plane', merge(wing.at(PP, (90, 0, -14)), wing.at(scale=(-1, 1, 1)).at(PP, (90, 0, 14)), plate([(.20, .0), (-.115, .0), (-.115, -.065)], .012, .004).at(PP, (0, -90, 0))), 'paper', 'paper', line=.7, dens=.9)

f.coat('foam', ACID, shade='#3d9a34', hi='#f4ffb8', rim='#e8ff70', dots=.9, scuff=0, grime=0, crease=.8, shine=.04); f.coat('maw', '#4a0a3a', shade='#20041c', light=0, scuff=0, grime=0); f.coat('tooth', '#ffffff', shade='#cdbcf6', shine=.3, scuff=0, grime=0, ao=.25, dots=.5, light=0); f.coat('lidL', '#8fe04a', shade='#3d9a34', scuff=0); f.coat('frame', '#ff3f98', shade='#96125f', hi='#ffd0e8', shine=.6, scuff=0, grime=0); f.coat('cuffw', '#ffffff', shade='#a79be0', ao=.35, crease=.4, scuff=0, grime=0)
f.coat('suit', '#6a45f0', shade='#2c1a86', hi='#b9a2ff', rim='#ff6ac0', dots=.9, scuff=0, grime=.1, shine=.05); f.coat('lining', '#2a1260', light=0, scuff=0); f.coat('shirt', '#ffffff', shade='#a79be0', scuff=0, grime=0, shine=.1); f.coat('tie', '#ff3f98', shade='#96125f', hi='#ffc0de', shine=.25, scuff=0, grime=0); f.coat('gold', '#ffd23a', shade='#b0601a', hi='#fffbd0', shine=.6, scuff=0, grime=0); f.coat('chrome', '#cfd8ee', shine=.6, dots=0, solid=0, light=0, scuff=0, grime=0)
f.coat('glove', '#ffffff', shade='#a79be0', scuff=0, grime=.1); f.coat('sock', ACID, shade='#3d9a34', scuff=0, grime=.1); f.coat('shoe', '#2b1c4e', shade='#120a28', hi='#c9b6ff', shine=.5, light=1., scuff=.1, grime=.1); f.coat('case', '#ff7420', shade='#a02a26', hi='#ffc78a', rim='#ffd23a', shine=.12, scuff=.3, grime=.1); f.coat('paper', '#ffffff', shade='#cfdcff', scuff=0, grime=0, glow=.45, ao=0, line=.7)


@f.under
def pattern(t):
    x, y, z = t.P.T; j = t.at('jacket') * t.at('suit') * (z > 0); v = np.abs(x) - np.clip((y - .80) * .34, 0, .115); t.fill(j * t.edge(v) * (y > .79), '#ffffff')                                              # shirt
    w = np.abs(x) - np.clip((y - .80) * .34, 0, .115); t.fill(j * t.edge(np.abs(w - .032) - .032 - .012 * np.sin(np.clip((y - .80) * 11, 0, 3.1))) * (y > .775) * (y < 1.125), '#4b2bcc')                    # lapels
    k = t.at('tie'); t.fill(k * t.bands(y + .9 * x, .055, .42, .001), '#ffffff'); t.fill(k * t.bands(y + .9 * x + .012, .055, .10, .001), '#ffd23a'); s = t.at('sock'); t.fill(s * t.bands(y, .030, .45), '#ffffff')
    c = t.at('casebox'); t.fill(c * t.edge(.0 - (y - CC[1] - .045)), '#ff8c34')
    fm = t.at('foam'); t.fill(fm * t.edge(np.hypot((x + .115) / 1.25, y - 1.585) - .030) * (z > .05), '#8fe04a'); t.fill(fm * t.edge(np.hypot((x - .125) / 1.25, y - 1.585) - .030) * (z > .05), '#8fe04a')


@f.over
def drawings(t):
    chrome(t, t.at('chrome'), sky='#ffffff', mid='#b7a9f2', horizon='#2a1660', ground='#8f7ae6', deep='#3a2478'); x, y, z = t.P.T
    t.spots(150, (.0022, .0046), '#4fae30', on='foam', seed=4); t.spots(40, (.002, .004), '#f6ffc8', on='foam', seed=9)
    t.decal((.0, 1.895, .05), (0, .15, 1), .110, lambda cv: (cv.shape([(-30, -40), (-34, 8), (-18, 36), (18, 36), (34, 8), (30, -40), (0, -46)], '#f0ffb0', 5, tone='#9fdc4a'), cv.brush([(-16, 20), (-18, 0), (-15, -18)], 4, '#ffffff')), on='foam', depth=.07)
    for yy in (1.775, 1.790): t.stroke([(-.040, yy, .02), (0, yy - .006, .04), (.045, yy + .002, .02)], .0036, on='foam', depth=8)
    for s in (-1, 1): t.stroke([(s * .128, 1.592, .115), (s * .152, 1.578, .085), (s * .162, 1.552, .070)], .0058, on='foam', depth=6)   # corners of the smile
    for s in (-1, 1):                                                                                                            # lapel edges, notch, pocket
        t.stroke([(s * .125, 1.125, .09), (s * .090, .99, .115), (s * .052, .885, .118), (s * .012, .795, .118)], .0058, on='suit', depth=9, taper=(0, .2)); t.stroke([(s * .062, 1.125, .10), (s * .050, .975, .11), (s * .006, .815, .12)], .0045, on='suit', depth=9, taper=(0, .2)); t.stroke([(s * .118, 1.035, .1), (s * .088, 1.050, .11)], .005, on='suit', depth=9); t.stroke([(s * .085, .705, .13), (s * .165, .715, .09)], .0055, on='suit', depth=9)
        t.stroke([(s * .262, 1.128, .06), (s * .245, 1.06, .10), (s * .225, .96, .10)], .0048, on='suit', depth=9)
    t.decal((-.150, .985, .10), (-.35, 0, 1), .085, lambda cv: (cv.put(cv.mask(star((0, 0), 23, 46, 5, deg=90, jitter=0))), cv.put(cv.mask(star((0, 0), 17, 37, 5, deg=90, jitter=0)), '#ffd23a'), cv.put(cv.mask(ellipse((-8, 8), 6)), '#fffbe0')), on='suit', depth=.08)
    c = t.at('casebox'); [t.fill(c * t.line(np.maximum(np.abs(x - CC[0]) - .196, np.abs(y - CC[1]) - .126), .0028) * (np.mod((x - y) / .022, 1) < .62) * (np.abs(t.N[:, 2]) > .8), '#ffd9a0')]
    t.decal(CC + (0, -.045, .055), (0, 0, 1), .13, lambda cv: (cv.shape([(-44, -6), (-20, -20), (0, -24), (20, -20), (44, -6), (36, -26), (0, -40), (-36, -26)], '#7a1830', 3), [cv.put(cv.mask(ellipse((q, 12), 9, 12))) for q in (-24, 24)]), on='casebox', depth=.04)
    p = t.at('plane'); t.fill(p * t.bands(z * .7 + np.abs(x - PP[0]), .036, .09), '#8fb4ff'); q = t.at('locks'); t.fill(q * t.line(y - CC[1] - .046, .004), INK)


# ---- moves
SW = [(['thumb', 'thumb1'], 3.0, .20, .8), (['tie', 'tie1'], 2.6, .25)]
LH, RH = V3(-.085, .865, .270), V3(.335, .640, .06)                                                                               # the case before the belly, the other arm down


def legs(p, l=(-.108, .085, -.01), r=(.108, .085, -.01), tl=0., tr=0.):
    for n, q, a in (('L', l, tl), ('R', r, tr)): p.rot('foot' + n, a); p.ik('leg' + n, 'shin' + n, 'foot' + n, q, (0, .1, 1))
    return p


def arms(p, l=LH, r=RH, case=(0, 0, 0), wr=(0, 0, 0), pl=(-1, -.3, -.3), pr=(1, -.2, -.6), paper=0., plane=(0, 0, 0)):
    p.rot('handR', *wr); p.ik('armL', 'foreL', 'handL', l, pl, flat=False); p.ik('armR', 'foreR', 'handR', r, pr, flat=False); p.face('handL', rot((case[0], case[1], case[2]))); p.face('paper', rot(plane)); grow(p, 'paper', paper); return p


def neck(p, a=0., b=0., c=0., s=0.):
    """Bends the spring forward, turns, tips; s stretches it."""
    for i in range(3): p.rot('neck%d' % i, a / 3, b / 3, c / 3); p.move('neck%d' % i, y=s / 3)
    p.move('head', y=s / 3); return p


def idle(p, t, u):                                                                                                             # tiny nods, always
    n = max(wave(u, 3), 0); p.move('hips', y=-.012 + .006 * wave(u)); p.squash('body', 1 + .012 * wave(u)); neck(p, 14 * n - 3, 9 * wave(u), 4 * wave(u, 1, .2), .010 * wave(u, 3, .2)); p.rot('jaw', 3 + 3 * n); k = bump(u, .55, .64); p.rot('lidL', 60 * k); p.rot('lidR', 60 * k); legs(p); arms(p, LH + V3(0, .006, 0) * wave(u), case=(3 * n, 0, 2 * wave(u)))


f.clip('idle', 1.8, loop=True, fn=idle, follow=SW)


def walk(p, t, u):                                                                                                             # little stiff steps, heels first, head a beat behind
    q = {}
    for s, n, ph in ((-1, 'L', 0.), (1, 'R', .5)): z, y, on = stride(u, 1.08, .13, .56, ph); q[n] = (s * .095, .085 + y, z - .01); q['t' + n] = 0 if on else (-22 if (u + ph) % 1 > .8 else 16) * np.sin(np.pi * min(y / .13, 1)) * .8
    c = np.cos(TAU * (u - .28)); w = wave(u); p.move('hips', y=.022 * abs(np.sin(TAU * (u - .28))) - .055, x=-.022 * c); p.rot('hips', 0, -10 * w, 5 * c); p.rot('body', 2, 16 * w, -7 * c); neck(p, 14 * wave(u, 2, .15) + 2, -8 * w, 14 * c, .018 * wave(u, 2, .3)); p.rot('jaw', 6 + 5 * wave(u, 2)); legs(p, q['L'], q['R'], q['tL'], q['tR']); arms(p, LH + V3(.02 * w, .012 * wave(u, 2), .02), V3(.33, .68 + .08 * max(w, 0), .06 + .24 * w), case=(4 * wave(u, 2, .1), 0, 6 * c))


f.clip('move', .74, loop=True, fn=walk, events=[(.01, 'step'), (.38, 'step')], follow=SW)


def nod(p, t, u):                                                                                                              # yes, yes, yes
    n = .5 - .5 * np.cos(TAU * u); p.rot('body', 9 * n); p.move('hips', y=-.012 - .012 * n); neck(p, 66 * n - 14, 0, 0, .05 * wave(u, 1, .1)); p.rot('jaw', 24 * (1 - n)); p.rot('lidL', 34 * n); p.rot('lidR', 34 * n); p.rot('thumb', 14 * wave(u, 1, .2)); legs(p); arms(p, LH + V3(0, -.02 * n, 0), V3(.24, .95 + .04 * n, .30), case=(6 * n, 0, 0), wr=(-70, 0, 0), pr=(1, -.5, 0))


f.clip('nod', .55, loop=True, fn=nod, follow=SW)


def spawn(p, t, u):                                                                                                            # jack in the box: the head comes last
    g = key(t, (0, .02), (.28, 1.12, 'out'), (.42, .95), (.55, 1)); p.size('root', g ** .5, g, g ** .5); h = key(t, (.0, 0), (.30, 0), (.46, 1.35, 'out'), (.60, .85), (.74, 1.08), (.88, 1)); grow(p, 'head', min(h, 1)); neck(p, 30 * bump(t, .5, .75) - 20 * bump(t, .7, 1.), 0, 14 * np.sin(t * 22) * bump(t, .4, 1.0), .30 * (h - 1) if h > 1 else -.10 * (1 - h)); p.rot('jaw', 26 * bump(t, .4, .95)); legs(p); arms(p)


f.clip('spawn', 1., fn=spawn, events=[(.03, 'open'), (.46, 'land')], follow=SW, floor=None)


def hurt(p, t, u): k = hit(u); neck(p, -58 * k, 14 * k, 16 * k, .06 * k); p.rot('body', -9 * k); p.rot('thumb', -22 * k); p.rot('thumb1', -26 * k); p.rot('jaw', 22 * k); p.rot('lidL', 40 * k); p.rot('lidR', 40 * k); p.move('hips', z=-.05 * k, y=-.02 * k); legs(p); arms(p, LH + V3(-.06, .08, -.02) * k, RH + V3(.12, .16, .05) * k, case=(-14 * k, 0, 16 * k))    # noqa: E302,E704


f.clip('hurt', .25, fn=hurt)


def stun(p, t, u):                                                                                                             # the thumb goes sideways, then down
    p.move('hips', y=-.05, x=.03 * wave(u)); p.rot('hips', 4 * wave(u), 0, 5 * wave(u, 1, .25)); p.rot('body', 8, 0, 7 * wave(u, 1, .3)); neck(p, 34 * wave(u, 1, 0) + 16, 0, 46 * wave(u, 1, .25), .04); p.rot('thumb', 26, 0, 34 + 10 * wave(u, 1, .3)); p.rot('thumb1', 34, 0, 34); p.rot('jaw', 20); spin_eyes(p, u); p.rot('lidL', -8); p.rot('lidR', 20); legs(p); arms(p, V3(-.32, .70 + .02 * wave(u), .14), V3(.38, .66 - .03 * wave(u), .10), case=(0, 14, 8 * wave(u, 1, .4)))


f.clip('stun', 1.5, loop=True, fn=stun, follow=SW[1:])


def taunt(p, t, u):                                                                                                            # finger guns would be too much: he shows you two more thumbs... he only has the one
    k = key(t, (0, 0), (.20, 1, 'back'), (1.0, 1), (1.2, 0)); n = max(np.sin(t * 17), 0) * bump(t, .2, 1.05); p.rot('body', -10 * k, -12 * k); p.move('hips', y=.012 * k - .012); neck(p, -12 * k + 44 * n, 12 * k, 8 * k, .03 * k); p.rot('jaw', 24 * k); p.rot('lidL', 58 * k); p.rot('lidR', 8 * k); p.rot('thumb', 0, 0, 14 * np.sin(t * 34) * k); legs(p); arms(p, LH, lerp(RH, (.42, 1.30, .26), k), wr=(-120 * k, 0, -20 * k), pr=(1, -.3, 0))


f.clip('taunt', 1.2, fn=taunt, follow=SW)
# paper plane: folds it before the tie, then high behind the head
PB = V3(.47, 1.50, -.06)


def tell_plane(p, t, u):
    a = bump(t, .02, .40); k = key(t, (.30, 0), (.58, 1, 'back'), (.85, 1)); s = tremble(t, .56, .64, .85); r = np.sin(t * 60) * .014 * a; p.rot('hips', 0, 10 * k); p.rot('body', 6 * a - 12 * k, 22 * k, -8 * k); p.move('hips', y=-.012 - .01 * k, z=-.05 * k); neck(p, 36 * a - 6 * k, -24 * k, 10 * k, .05 * k); p.rot('jaw', 6 + 20 * k); p.rot('lidL', 16 * a + 50 * k); p.rot('lidR', 16 * a - 8 * k); p.rot('thumb', 0, 0, 4 * s); legs(p, (-.115, .085, .13 * k), (.125, .085, -.13 * k))
    arms(p, LH + V3(.0 + r, .14 * a, .02 * a) + V3(-.24, -.04, .02) * k, lerp(lerp(RH, (.09 - r, 1.06, .32), key(t, (0, 0), (.12, 1), (.30, 1), (.5, 1))), PB, k) + V3(0, .008, 0) * s, case=(0, -30 * k, 0), pr=(1, -.1, -.2), paper=key(t, (.06, .05), (.18, .8), (.40, .9), (.56, 1.75, 'back')), plane=(-62 * k + 60 * a, 24 * k, 200 * a * u - 10 * k))


def do_plane(p, t, u):
    k, c, o = blow(t, .12, .30, .75); p.rot('hips', 0, 10 * k - 14 * c); p.rot('body', -12 * k + 20 * c, 22 * k - 30 * c, -8 * k + 4 * c); p.move('hips', y=-.022 * k - .05 * c - .012 * o, z=-.05 * k + .10 * c); neck(p, -6 * k + 50 * c * bump(t, .05, .6) - 10 * c, -24 * k + 22 * c, 10 * k, .05 * k + .06 * c); p.rot('jaw', 26 * k + 28 * c); p.rot('lidL', 50 * k); p.rot('lidR', -8 * k); legs(p, (-.115, .085, .13 * k + .02 * c), (.125, .085 + .05 * bump(t, .02, .13), -.13 * k + .20 * c)); arms(p, LH + V3(-.24, -.04, .02) * (k + c * .8), PB * k + V3(.22, 1.12, .52) * c + RH * o, case=(0, -30 * k - 20 * c, 10 * c), pr=(1, -.1, -.2), paper=1.75 if t < .115 else .01, plane=(-62 * k + 10 * c, 24 * k, -10 * k))


f.clip('tell_plane', .85, fn=tell_plane, follow=SW); f.clip('do_plane', .75, fn=do_plane, events=[(.12, 'fire')], follow=SW)
# briefcase: overhead like an ax
CB = V3(-.24, 1.50, -.10)


def tell_case(p, t, u):
    k = pose3(t, .40, .68); s = tremble(t, .40, .48, .68); p.rot('hips', 0, -12 * k); p.rot('body', -14 * k, -20 * k, 8 * k); p.move('hips', y=-.012 + .01 * k, z=-.08 * k); neck(p, -16 * k, 18 * k, -14 * k, .05 * k); p.rot('jaw', 28 * k); p.rot('lidL', -10 * k); p.rot('lidR', -10 * k); p.rot('thumb', 0, 0, 4 * s); legs(p, (-.120, .085, -.15 * k), (.120, .085, .12 * k)); arms(p, lerp(LH, CB, k) + V3(0, .006, 0) * s, lerp(RH, (.42, 1.05, .30), k), case=(-150 * max(k, 0) + 3 * s, 8 * k, 0), pl=(-1, .1, -.1), pr=(1, -.4, 0), wr=(-60 * k, 0, 0))


def do_case(p, t, u):
    k, c, o = blow(t, .14, .34, .80); q = key(t, (.02, 0), (.14, 1, 'in'), (.20, 1.25, 'out'), (.34, 1.1), (.80, 1.1)); p.rot('hips', 0, -12 * k + 10 * c); p.rot('body', -14 * k + 34 * c, -20 * k + 26 * c, 8 * k); p.move('hips', y=-.012 - .09 * c, z=-.08 * k + .30 * c); neck(p, -16 * k + 26 * c, 18 * k - 16 * c, -14 * k, .05 * k + .07 * c); p.rot('jaw', 28 * k + 16 * c); p.rot('lidL', -10 * k + 26 * c); p.rot('lidR', -10 * k + 26 * c); legs(p, (-.120, .085 + .08 * bump(t, .0, .15), -.15 * k + .46 * c), (.120, .085, .12 * k - .06 * c))
    arms(p, CB * k + V3(-.10, .86 - .06 * (q - 1), .86) * c + LH * o, V3(.42, 1.05, .30) * k + V3(.46, .92, -.20) * c + RH * o, case=(-150 * k - 82 * c * (2 - min(q, 1.2)) * .5, 8 * k, 0), pl=(-1, .1, -.1), pr=(1, -.3, -.3))


f.clip('tell_case', .68, fn=tell_case, follow=SW); f.clip('do_case', .80, fn=do_case, events=[(.12, 'step'), (.14, 'strike')], follow=SW)


def headless(p, t, u):                                                                                                         # runs on, feels about for what is missing
    q = {}
    for s, n, ph in ((-1, 'L', 0.), (1, 'R', .5)): z, y, on = stride(u * 2 % 1, .8, .20, .46, ph); q[n] = (s * .13, .085 + y, z)
    w = wave(u, 2); c = np.cos(TAU * 2 * (u - .14)); gone(p, 'head'); p.move('hips', y=.03 * abs(w) - .06); p.rot('hips', 4, -10 * w, 5 * c); p.rot('body', -10, 14 * w, -6 * c); neck(p, 34 * wave(u, 3), 0, 42 * wave(u, 3, .25), .10 + .05 * wave(u, 4)); legs(p, q['L'], q['R']); arms(p, V3(-.40, .92 + .08 * w, .22), V3(.16 + .10 * wave(u, 2, .1), 1.36 + .08 * wave(u, 4), .10 + .10 * wave(u, 2, .35)), case=(20 * w, 40, 20 * c), wr=(-90, 0, 0), pr=(1, -.2, -.1))


f.clip('headless', .9, loop=True, fn=headless, events=[(.02, 'step'), (.24, 'step'), (.47, 'step'), (.69, 'step')], follow=SW[1:])


def die(p, t, u):                                                                                                              # stiff as a board onto his back; the last thing standing is the thumb, then it turns down
    a = key(t, (.12, 0), (.16, 0), (.52, -88, 'in'), (.62, -80, 'out'), (.72, -88, 'in')); b = -a / 88; p.rot('root', a); p.rot('body', 12 * bump(t, 0, .3)); neck(p, -30 * bump(t, 0, .3) + 74 * key(t, (.50, 0), (.80, 1, 'back')) + 14 * np.sin(t * 26) * bump(t, .55, 1.2), 0, 0, .06 * b); d = key(t, (.92, 0), (1.18, 1, 'back')); p.rot('thumb', 0, 0, 70 * d); p.rot('thumb1', 0, 0, 70 * d); p.rot('jaw', 24 * (1 - d) * b + 4); p.rot('lidL', key(t, (.9, 0), (1.15, 90))); p.rot('lidR', key(t, (.9, 0), (1.15, 90)))
    G = p.world()[0][p.sk.i('root')]; legs(p, G @ V3(-.13, .085, -.01 + .10 * bump(t, .5, .9)), G @ V3(.13, .085, .0)); arms(p, G @ lerp(LH, (-.52, .86, .02), b), G @ lerp(RH, (.56, .98, .02), b), case=(a * .98, 0, 10 * b), pl=(-1, 0, 0), pr=(1, 0, 0))


f.clip('die', 1.4, fn=die, events=dict(land=.52), follow=SW[1:])

f.hit('head', 'sphere', .25, (0, .24, .02), 'weak'); f.hit('thumb', 'sphere', .13, (0, .13, 0), 'weak'); f.hit('body', 'box', (.66, .50, .32), (0, .16, .03)); f.hit('hips', 'box', (.44, .32, .34), (0, -.02, .02)); f.hit('footL', 'sphere', .19, (0, .10, .05)); f.hit('footR', 'sphere', .19, (0, .10, .05)); f.hit('case', 'box', (.46, .36, .16), (0, -.16, 0)); f.hit('foreR', 'sphere', .20, (0, -.08, .02))
f.point('mouth', 'jaw', (0, 1.50, .20), model=True); f.point('hand', 'paper', PP + V3(0, 0, .16), model=True); f.point('case', 'case', CC, model=True)
for n in ('neck0', 'neck2', 'head'): f.point(n, n)

if __name__ == '__main__': f.main()

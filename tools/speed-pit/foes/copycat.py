"""COPYCAT: an office copier that sits like a cat. Folds out copies of itself; only the real one has the warm light in its belly. Proud of: being an original, all four of it. Hit: the lid flies open. Skin `paper` = its copies."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))                                                    # noqa: E401,E702
from _f3a import *                                                                                                                # noqa: F401,F403

f = Foe('copycat', 'COPYCAT', 'One is real. The rest is paper with an attitude.', floor=3, size=1.2, radius=.38, height=1.22, tex=1024, pen=.0050, accent='#ffb02e', stats=dict(hp=260, speed=3.9), stride=1.25, aim='head', aimLimit=(55, 35), outline=.9, pitch=6)
f.bone('root', None, (0, 0, 0)); f.bone('hips', 'root', (0, .56, -.30)); f.bone('chest', 'hips', (0, .60, -.06)); f.bone('flap', 'chest', (0, .800, -.060)); f.bone('bar', 'chest', (0, .60, .33))
HC = V3(0, .925, .345); f.bone('neck', 'chest', (0, .76, .20)); f.bone('head', 'neck', (0, .86, .29)); f.bone('jaw', 'head', (0, .835, .25)); f.bone('tong0', 'head', (0, .845, .47)); f.bone('tong1', 'tong0', (0, .800, .535)); f.bone('tong2', 'tong1', (0, .750, .543))
for s, S_ in ((-1, 'L'), (1, 'R')): f.bone('ear' + S_, 'head', (s * .140, 1.055, .33))
TP = [V3(0, .68, -.46), V3(0, .74, -.60), V3(0, .92, -.70), V3(0, 1.08, -.66), V3(0, 1.17, -.55)]
for i, q in enumerate(TP): f.bone('tail%d' % i, 'tail%d' % (i - 1) if i else 'hips', q)
FL = [V3(-.170, .52, .15), V3(-.185, .29, .10), V3(-.180, .055, .17)]; BL = [V3(-.180, .50, -.31), V3(-.205, .30, -.20), V3(-.190, .055, -.35)]
for q, k, par in ((FL, 'f', 'chest'), (BL, 'b', 'hips')):
    for s, S_ in ((1, 'L'), (-1, 'R')):
        for i, n in enumerate(('leg', 'shin', 'paw')): f.bone(k + n + S_, k + ('leg', 'shin', 'paw')[i - 1] + S_ if i else par, q[i] * (s, 1, 1))

# ---- body: two cabinets and a bellows
S = Sculpt(res=.0092, zone='plastic', bone='hips'); S.add(box((0, .565, -.315), (.200, .165, .150), .045))
for s in (-1, 1): S.add(ell((s * .180, .480, -.300), (.075, .165, .155)), .02)
S.cut(box((0, .385, -.310), (.145, .030, .115), .012), .004, 'glass'); f.sculpt('hips', S, tris=620, weights='hips')
S = Sculpt(res=.0092, zone='plastic', bone='chest'); S.add(box((0, .600, .130), (.220, .190, .160), .045)); S.add(box((0, .770, .110), (.232, .022, .172), .014), .004, 'trim'); S.cut(extrude((0, .600, .300), [(-.165, -.135), (.165, -.135), (.165, .125), (-.165, .125)], .020, .014), .004, 'glass'); S.cut(box((0, .400, .120), (.150, .020, .120), .012), .004, 'glass'); S.cut(box((0, .800, .110), (.180, .018, .125), .008), .003, 'glass')
f.sculpt('chest', S, tris=760, weights='chest')
f.add('bellows', pipe([(0, .570, -.200), (0, .575, -.10), (0, .580, .0)], [.185] * 3, 12, 13, flat=.92, up=(0, 1, 0), cap='flat', smooth=False).warp(lambda V: V * (1, 1, 1) + (V - (0, .575, 0)) * (1, 1, 0) * (.13 * np.cos((V[:, 2:3] + .2) / .0333 * np.pi))), 'bellows', Chain(['hips', 'chest'], (0, .58, .02), 1.), line=.7, contact=.6)
f.add('bar', rounded((.300, .022, .012), .005, (0, 0, 0), (0, .600, .290)), 'barlight', 'bar', line=0, contact=0)
f.add('flap', merge(rounded((.440, .040, .345), .016, (0, 0, 0), (0, .822, .112)), rounded((.120, .018, .030), .006, (0, 0, 0), (0, .822, .292)).zoned('trim')), 'lidtop', 'flap', line=1., contact=.5); f.add('buttons', merge(*[turned([(0, 0), (.017, 0), (.017, .010), (.012, .014), (0, .014)], 8).at((x, .841, z)).zoned(c) for x, z, c in ((.150, .02, 'green'), (.150, .07, 'cy'), (.150, .12, 'mg'), (.150, .17, 'ye'))]), 'green', 'flap', line=.6, contact=.3)
f.add('neck', pipe([(0, .70, .14), (0, .80, .23), (0, .88, .29)], [.105, .095, .095], 10, 5), 'bellows', Chain(['chest', 'neck', 'head'], (0, .92, .33), .8), line=.8, contact=.7)
# ---- head: the paper tray of a cat
S = Sculpt(res=.0076, zone='plastic', bone='head'); S.add(box(tuple(HC + V3(0, .028, -.005)), (.222, .124, .140), .058)); S.add(ell((-.062, .885, .455), (.080, .052, .060)), .02).add(ell((.062, .885, .455), (.080, .052, .060)), .02); S.cut(box((0, .848, .42), (.150, .014, .130), .006), .003, 'maw'); S.cut(box((0, .70, .3), (.4, .135, .4), .0), .012, 'maw')
f.sculpt('head', S, tris=820, weights='head'); S = Sculpt(res=.0080, zone='trim', bone='jaw'); S.add(box((0, .795, .345), (.165, .034, .130), .024)); S.cut(box((0, .834, .355), (.135, .016, .105), .006), .003, 'maw'); f.sculpt('jaw', S, tris=230, weights='jaw')
f.add('nose', plate([(-.026, .014), (.026, .014), (0, -.020)], .024, .006, (0, .920, .512), (-8, 0, 0)), 'mg', 'head', line=.8, contact=.4); f.add('fangs', same([horn((s * .105, .852, .478), (s * .105, .785, .492), .017, (0, 0, .004), 5, 3) for s in (-1, 1)]), 'tooth', 'head', line=.7, contact=0)
f.add('whiskL', merge(*[pipe([(-.120, .892 - .016 * i, .470), (-.215, .905 - .030 * i, .475), (-.300, .935 - .055 * i, .440)], [.0055, .0045, .003], 3, 4, cap='flat') for i in range(2)]), 'cord', 'head', line=.3, contact=0); f.mirror('whiskL')
f.add('tongue', sheet(lambda u, v: (lambda c: np.stack([(u - .5) * .165, c[..., 1], c[..., 2]], -1))(spline([(0, .842, .400), (0, .842, .490), (0, .815, .530), (0, .770, .545), (0, .725, .535), (0, .700, .555)], 40)[np.clip((np.asarray(v) * 39).round().astype(int), 0, 39)]), 3, 9, .007), 'paper', Chain(['tong0', 'tong1', 'tong2'], (0, .70, .56), .8), line=.8, contact=.2)
f.add('earL', merge(plate([(-.078, -.02), (.070, -.02), (-.030, .165)], .044, .010).at((-.140, 1.060, .335), (-10, -14, 8)), plate([(-.046, .004), (.038, .004), (-.024, .112)], .012, .004).zoned('mg').at((-.140, 1.060, .335) + rot((-10, -14, 8)) @ V3(0, 0, .024), (-10, -14, 8))), 'plastic', 'earL', line=.9, contact=.6); f.mirror('earL')
f.eye('eyeL', (-.104, .975, .452), .092, 'head', deg=(-3, -10, 0), flat=.80, white='#f6ffd0', iris=ACID, pupil=.62, irisr=.86, slit=.40, lid='#a98cff', lidopen=22, lidtilt=14, glow=.35, dens=1.6, n=12); f.get('eyeL').contact = 0; f.coats_['eyeL'].ao = .2
# ---- legs, inky paws, cord
for q, k, r in ((FL, 'f', [.060, .058, .050, .046, .044]), (BL, 'b', [.070, .066, .054, .046, .044])):
    f.add(k + 'legL', pipe([q[0] + (.03, .03, 0), (q[0] + q[1]) / 2, q[1], (q[1] + q[2]) / 2, q[2] + (0, .03, 0)], r, 8, 8), 'legs', Chain([k + 'legL', k + 'shinL'], tuple(q[2]), .5), line=.9)
    S = Sculpt(res=.0080, zone='toner', bone=k + 'pawL'); S.add(ell(q[2] + (0, -.002, .025), (.064, .052, .082))).add(ell(q[2] + (-.030, -.012, .085), (.027, .032, .032)), .008).add(ell(q[2] + (.030, -.012, .085), (.027, .032, .032)), .008).add(ell(q[2] + (0, -.010, .098), (.026, .032, .032)), .008).cut(box((0, -.10, 0), (1, .10, 1), 0), .004); f.sculpt(k + 'pawL', S, tris=170, weights=k + 'pawL'); f.mirror(k + 'legL', k + 'pawL')
f.add('tail', pipe(TP[:1] + TP, [.030, .026, .023, .022, .022, .024], 6, 14), 'cord', Chain(['tail%d' % i for i in range(5)], (0, 1.19, -.50), .8), line=.8, contact=.3)
f.add('plug', merge(turned([(0, -.02), (.026, -.02), (.034, .01), (.052, .04), (.052, .095), (.044, .105), (0, .105)], 10).zoned('orange'), *[rounded((.012, .062, .024), .004, (0, 0, 0), (x, .130, 0)).zoned('chrome') for x in (-.024, .024)]).at((0, 1.170, -.545), R=rot((66, 0, 0))), 'orange', 'tail4', line=.9, contact=.3)

f.coat('plastic', '#fbf8ff', shade='#9c8fe0', hi='#ffffff', shine=.35, dots=.8, scuff=0, grime=0, ao=.8); f.coat('trim', '#a98cff', shade='#5a3cc0', hi='#e2d6ff', shine=.3, scuff=0, grime=0); f.coat('lidtop', '#a98cff', shade='#5a3cc0', hi='#e2d6ff', shine=.45, scuff=0, grime=0); f.coat('legs', '#fbf8ff', shade='#9c8fe0', hi='#ffffff', scuff=0, grime=0, ao=.7)
f.coat('glass', '#ffc02a', shade='#ff8a1f', hi='#fff6bf', glow=1., ao=0, crease=0, light=.6, shine=.7, scuff=0, grime=0, dots=.35, solid=.1); f.coat('barlight', '#ffffff', shade='#fff0b0', glow=1., ao=0, crease=0, scuff=0, grime=0, light=0); f.coat('bellows', '#4a35a0', shade='#241460', hi='#9a84f0', scuff=0, grime=0, ao=.6); f.coat('toner', '#2b1a52', shade='#130830', hi='#7a62d0', shine=.5, scuff=0, grime=0); f.coat('cord', '#3a2478', shade='#1a0c44', hi='#9a7cf0', shine=.4, scuff=0, grime=0)
f.coat('maw', '#7a0f52', shade='#3a0630', light=0, scuff=0, grime=0, ao=.4); f.coat('tooth', '#ffffff', shade='#cdbcf6', shine=.3, scuff=0, grime=0, ao=.1, light=0, glow=.12); f.coat('paper', '#ffffff', shade='#b9b0ea', scuff=0, grime=0, ao=.3, light=0); f.coat('orange', '#ff7420', shade='#a02a3a', hi='#ffd09a', shine=.4, scuff=0, grime=0); f.coat('chrome', '#cfd8ee', shine=.6, dots=0, solid=0, light=0, scuff=0, grime=0)
f.coat('green', ACID, shade='#4fae30', glow=.6, ao=.1, crease=0, scuff=0, grime=0); f.coat('cy', '#1fc4f0', shade='#136aa8', hi='#c0f6ff', scuff=0, grime=0, shine=.3); f.coat('mg', '#ff3f98', shade='#96125f', hi='#ffc0de', scuff=0, grime=0, shine=.3); f.coat('ye', '#ffd21f', shade='#d0743a', hi='#fff6bf', scuff=0, grime=0, shine=.3); f.coat('lidL', '#b79cff', shade='#5a3cc0', scuff=0, grime=0); f.coat('lidR', '#b79cff', shade='#5a3cc0', scuff=0, grime=0)


@f.under
def pattern(t):                                                                                                                # tabby stripes in the four inks
    x, y, z = t.P.T; C = ('#1fc4f0', '#ff3f98', '#ffd21f')
    b = t.at('plastic') * t.at('hips', 'chest') * (np.abs(x) > .165) * (y > .50) * (y < .745)
    for i, zz in enumerate((-.405, -.330, -.255, .035, .110, .185)): w = .021 * np.clip((y - .50) / .16, 0, 1); t.fill(b * t.edge(np.abs(z - zz - .018 * np.sin(y * 34 + i)) - w), C[i % 3])
    h = t.at('head') * t.at('plastic') * (y > 1.005)
    for i, xx in enumerate((-.050, 0, .050)): t.fill(h * t.edge(np.abs(x - xx * (1 + (1.09 - y) * 3)) - .013 * np.clip((y - .99) / .05, 0, 1)) * (z > .30), C[i])
    for i in range(3): l = t.at('legs'); t.fill(l * t.edge(np.abs(y - (.205 + .062 * i) - .010 * np.sin(np.arctan2(x, z) * 3)) - .012), C[(i + 1) % 3])
    g = t.at('glass'); t.fill(g * t.bands(x + y * .6 + z * .6, .085, .28), '#ffd45a')
    p = t.at('tongue'); t.fill(p * t.edge(np.hypot(x / 1.25, y - .738) - .017) * (z > .5), '#2b1a52'); [t.fill(p * t.edge(np.hypot(x - q, y - h) - .0095) * (z > .5), '#2b1a52') for q, h in ((-.024, .762), (0, .772), (.024, .762))]


@f.over
def drawings(t):
    chrome(t, t.at('chrome'), sky='#ffffff', mid='#b7a9f2', horizon='#2a1660', ground='#8f7ae6', deep='#3a2478'); x, y, z = t.P.T; g = t.at('glass'); shine_lines(t, g * (z > .25), x * .7 - y * .7 + .42, (.0, .045), (.013, .005), '#fffbe0')
    for s in (-1, 1): t.stroke([(0, .893, .52), (s * .045, .868, .515), (s * .100, .876, .50), (s * .140, .900, .46)], .0050, on='plastic', depth=7); [t.stroke([(s * q, .012, .30), (s * q, .040, .30)], .004, '#9a7cf0', on='toner', depth=6) for q in (.165, .195)]
    l = t.at('lidtop') * (t.N[:, 1] > .8); t.fill(l * t.line(np.maximum(np.abs(x + .035) - .140, np.abs(z - .100) - .125), .0035), '#5a3cc0'); d = t.at('hips') * t.at('plastic') * (z < -.44); [t.fill(d * t.line(y - q, .0032) * (np.abs(x) < .15), INK) for q in (.52, .61)]; t.fill(d * t.edge(np.maximum(np.abs(x) - .035, np.abs(np.abs(y - .555) - .0) - .008)), '#a98cff')


def on_paper(t):                                                                                                               # a copy of a cat: gray, coarse dots, no warm light
    L = t.rgb @ np.array([.30, .55, .15]); g = t.at('glass', 'barlight'); L = np.where(g > .5, .80 + .06 * np.sin(t.P[:, 1] * 160), L); L = np.clip((L - .12) / .80, 0, 1); hard = L < .20; t.rgb[:] = rgb('#f2f6ff') * (.93 + .07 * L)[:, None]; t.dots(np.ones(t.n), np.clip((.90 - L) * 1.05, 0, .9), '#22202e', pitch=6); t.fill(hard.astype(float), '#16141f')


@f.skin('paper')
def _p(f):
    for z in list(f.coats_): c = f.coat_of(z); recolor(f, z, c.color, c.shade, c.hi); f.coats_[z].glow = 0.; f.coats_[z].shine = 0.
    f.eyes = [e[:5] + (rgb('#8a8c9c'),) + e[6:] for e in f.eyes]


@f.over
def last(t):
    if getattr(f, 'variant', None) == 'paper': t.flush(); on_paper(t)


# ---- moves
SW = [(['tong1', 'tong2'], 2.8, .22), (['tail2', 'tail3', 'tail4'], 2.4, .25), (['earL', 'earR'], 5., .2, .7)]
FP, BP = V3(-.115, .055, .24), V3(-.225, .055, -.02)                                                                              # paws when it sits


def legs(p, fl, fr, bl, br, ta=(0, 0, 0, 0)):
    """Places for the four paws (left side given as is, right side with its own x); ta = toe angles."""
    for n, q, a, pole in (('fL', fl, ta[0], (-.4, 0, -1)), ('fR', fr, ta[1], (.4, 0, -1)), ('bL', bl, ta[2], (-.5, .2, 1)), ('bR', br, ta[3], (.5, .2, 1))): p.rot(n[0] + 'paw' + n[1], a); p.ik(n[0] + 'leg' + n[1], n[0] + 'shin' + n[1], n[0] + 'paw' + n[1], q, pole)
    return p


def mir(q): return V3(*q) * (-1, 1, 1)                                                                                            # noqa: E302,E704
def lids(p, a, b=None): p.rot('lidL', a); p.rot('lidR', a if b is None else b); return p                                         # noqa: E302,E704
def tail(p, x=0., z=0., curl=0.): [p.rot('tail%d' % i, x / 4 + curl, 0, z / 4) for i in range(5)]; return p                      # noqa: E302,E704


def sit(p, k=1.):
    """k 0 = on all fours, 1 = sits up like a cat: the glass faces you."""
    p.move('hips', y=-.330 * k, z=.13 * k); p.rot('hips', -62 * k); p.rot('chest', 26 * k); p.move('chest', y=.0, z=.02 * k); p.rot('neck', 18 * k); p.rot('head', 18 * k); p.rot('tail0', 48 * k); return p


STAND = (V3(*FL[2]), mir(FL[2]), V3(*BL[2]), mir(BL[2])); SIT = (FP, mir(FP), BP, mir(BP))
def stance(k): return [lerp(a, b, k) for a, b in zip(STAND, SIT)]                                                                # noqa: E302,E704


def idle(p, t, u):                                                                                                             # sits, breathes, the light goes over the glass and back
    sit(p); b = wave(u, 1); p.squash('chest', 1 + .012 * b); p.rot('head', 2 * wave(u, 1, .2), 10 * wave(u, 1, .1), 5 * wave(u, 1, .35)); p.move('bar', y=.105 * np.cos(TAU * u)); p.rot('jaw', 2); lids(p, 70 * bump(u, .40, .50)); p.rot('earL', 0, 0, 22 * bump(u, .62, .70)); p.rot('earR', 0, 0, -14 * bump(u, .16, .22)); tail(p, 10 * wave(u, 1, .4), 46 * wave(u)); p.rot('tong0', 4 * wave(u, 1, .3)); legs(p, *SIT)


f.clip('idle', 2.2, loop=True, fn=idle, follow=SW)


def asleep(p, t, u):                                                                                                           # an honest copier: legs folded in, head level with the lid, nothing to see here
    p.move('hips', y=-.375); p.move('neck', y=-.205, z=.02); p.rot('neck', 6); p.move('bar', y=.105 * np.cos(TAU * u)); lids(p, 78); p.rot('earL', 0, 0, 74); p.rot('earR', 0, 0, -74); p.rot('tong0', 30); tail(p, -20, 20, 0); p.rot('tail0', -100); p.rot('tail1', 24); p.rot('tail2', 40); p.rot('tail3', 34)
    for n in 'LR':
        for k in 'fb': p.size(k + 'leg' + n, .4)
    q = [V3(-.12, .03, .12), V3(.12, .03, .12), V3(-.12, .03, -.30), V3(.12, .03, -.30)]; legs(p, *q)


f.clip('asleep', 2.2, loop=True, fn=asleep)


def move(p, t, u):                                                                                                             # prowls low, shoulders rolling, the light sweeps the floor
    q = []; ta = []
    for x, ph, z0 in ((-.105, 0., .15), (.105, .5, .15), (-.115, .55, -.34), (.115, .05, -.34)): z, y, on = stride(u, 1.25, .13, .42, ph); q.append((x, .055 + y, z0 + z)); ta.append(0 if on else 34 * np.sin(np.pi * min(y / .13, 1)))
    p.move('hips', y=-.085 + .022 * wave(u, 2, .1)); p.rot('hips', 3 * wave(u, 2, .3), 9 * wave(u), 6 * wave(u, 1, .25)); p.rot('chest', -4 * wave(u, 2, .3), -17 * wave(u), -11 * wave(u, 1, .25)); p.rot('neck', 16); p.move('neck', z=.03, y=-.05); p.rot('head', -14 + 3 * wave(u, 2), 8 * wave(u), 5 * wave(u, 1, .25)); p.move('bar', y=.10 * wave(u)); lids(p, 10); tail(p, 20 + 8 * wave(u, 2), 40 * wave(u)); p.rot('flap', -5 - 4 * wave(u, 2)); p.rot('jaw', 4); p.rot('tong0', 24); legs(p, *q, ta=ta)


f.clip('move', 1.25 / 3.9, loop=True, fn=move, events=[(.01, 'step'), (.16, 'step')], follow=SW)


def spawn(p, t, u):                                                                                                            # a sheet of paper stands up, gets a body
    z = key(t, (0, .03), (.34, .03), (.50, 1.25, 'out'), (.62, .92), (.74, 1)); y = key(t, (0, .02), (.24, 1.08, 'out'), (.34, 1)); w = key(t, (0, .3), (.2, 1)); p.size('root', w, y, z); sit(p); p.rot('head', 0, 0, 20 * np.sin(t * 18) * bump(t, .45, .95)); p.rot('flap', -80 * bump(t, .42, .78)); lids(p, key(t, (0, 70), (.5, 70), (.62, 0))); tail(p, 0, 60 * bump(t, .5, .95)); p.move('bar', y=.105 * np.cos(t * 9)); p.rot('jaw', 20 * bump(t, .45, .8)); legs(p, *SIT)


f.clip('spawn', .95, fn=spawn, events=[(.02, 'open'), (.36, 'land')], follow=SW)


def hurt(p, t, u): k = hit(u); sit(p); p.move('hips', z=-.05 * k); p.rot('hips', -8 * k); p.rot('chest', -14 * k, 10 * k); p.rot('neck', -16 * k); p.rot('head', -10 * k, 0, 18 * k); p.rot('flap', -62 * k); p.rot('jaw', 26 * k); lids(p, 46 * k); p.rot('earL', 0, 0, 40 * k); p.rot('earR', 0, 0, -40 * k); tail(p, 30 * k); legs(p, *SIT)                    # noqa: E302,E704


f.clip('hurt', .25, fn=hurt)


def stun(p, t, u):                                                                                                             # paper jam: the lid claps, the light runs wild
    sit(p, .92); p.rot('hips', 0, 0, 6 * wave(u)); p.rot('chest', 4 * wave(u, 2), 0, 9 * wave(u, 1, .2)); p.rot('head', 14, 0, 24 * wave(u, 1, .3)); spin_eyes(p, u, 24, 2); lids(p, -8, 26); p.rot('flap', -26 - 24 * wave(u, 3)); p.rot('jaw', 24); p.rot('tong0', -20 + 12 * wave(u, 3), 20 * wave(u)); p.move('bar', y=.11 * wave(u, 4)); p.rot('earL', 0, 0, 50); p.rot('earR', 0, 0, -30); tail(p, -40, 40 * wave(u, 2)); legs(p, *stance(.92))


f.clip('stun', 1.4, loop=True, fn=stun, follow=SW)


def taunt(p, t, u):                                                                                                            # wakes: the arched back, the lid up, all hair on end
    k = key(t, (0, 0), (.26, 1, 'back'), (.92, 1), (1.2, 0)); s = np.sin(t * 60) * .006 * bump(t, .2, 1.); sit(p, 1 - k); p.move('hips', y=.10 * k, x=s, z=.05 * k); p.rot('hips', 24 * k, 14 * k); p.rot('chest', -52 * k); p.move('chest', y=.06 * k); p.rot('neck', 44 * k); p.rot('head', -6 * k, -26 * k, 10 * k); p.rot('flap', -96 * k); p.rot('jaw', 34 * k); lids(p, -8 * k); p.rot('earL', -30 * k, 0, 30 * k); p.rot('earR', -30 * k, 0, -30 * k); tail(p, -44 * k, 10 * np.sin(t * 40) * k); p.move('bar', y=.10 * np.sin(t * 16)); p.rot('tong0', -30 * k)
    legs(p, *[lerp(a, b, k) for a, b in zip(SIT, ((-.13, .055, .10), (.13, .055, .10), (-.13, .055, -.22), (.13, .055, -.22)))])


f.clip('taunt', 1.2, fn=taunt, follow=SW)


# pounce: chest to the floor, the rear up and wiggling; then a long flying sheet
CROUCH = [V3(-.20, .055, .46), V3(.20, .055, .46), V3(-.21, .055, -.30), V3(.21, .055, -.30)]
def crouch(p, k, s=0.): p.move('hips', y=-.02 * k, z=-.12 * k, x=.030 * s); p.rot('hips', 24 * k, 6 * s, 6 * s); p.rot('chest', 12 * k, -6 * s); p.move('chest', y=-.03 * k); p.rot('neck', -26 * k); p.rot('head', -8 * k); p.rot('flap', -16 * k - 4 * s); p.rot('jaw', 22 * k); lids(p, -10 * k); p.rot('earL', -40 * k, 0, 24 * k); p.rot('earR', -40 * k, 0, -24 * k); tail(p, -50 * k, 30 * s); return p                   # noqa: E302,E704


def tell_pounce(p, t, u): k = pose3(t, .32, .66); s = np.sin(t * TAU * 6) * ramp(t, .28, .36) * (1 - ramp(t, .58, .66)); sit(p, 1 - min(max(k, 0), 1)); crouch(p, k, s); p.move('bar', y=.10 * np.cos(t * 20) * (1 - ramp(t, .5, .66))); p.rot('tong0', 40 * k); legs(p, *[lerp(a, b, k) for a, b in zip(SIT, CROUCH)])                                                 # noqa: E302,E704


def do_pounce(p, t, u):                                                                                                        # the game carries it 0 to .50 along an arc
    k = key(t, (0, 1), (.09, 0, 'in')); a = key(t, (.02, 0), (.12, 1, 'out'), (.34, 1), (.48, 0)); c = bump(t, .44, .66); o = key(t, (.50, 0), (.72, 1)); crouch(p, k); sit(p, o)
    p.move('hips', y=.02 * a - .16 * c * (1 - o), z=.04 * a); p.rot('hips', -14 * a * (t < .24) + 16 * bump(t, .22, .50)); p.move('chest', z=.16 * a); p.rot('chest', -6 * a); p.rot('neck', 10 * a); p.rot('head', -16 * a); p.rot('flap', -70 * a); p.rot('jaw', 36 * a); lids(p, -10 * a); p.rot('earL', -50 * a); p.rot('earR', -50 * a); tail(p, 60 * a); p.rot('tong0', -50 * a)
    q = [lerp(lerp(CROUCH[i], [(-.17, .40, .74), (.17, .40, .74), (-.17, .30, -.78), (.17, .30, -.78)][i], a), lerp(STAND[i], SIT[i], o), key(t, (.36, 0), (.48, 1))) for i in range(4)]; legs(p, *q, ta=(-40 * a, -40 * a, 70 * a, 70 * a))


f.clip('tell_pounce', .66, fn=tell_pounce, follow=SW[:2]); f.clip('do_pounce', .74, fn=do_pounce, events=[(.02, 'step'), (.40, 'strike'), (.49, 'land')], follow=SW[:2])


# print: sits up tall, the lid all the way open, the light bar runs; slam, and two sheets peel off
def tall(p, k, s=0.): p.move('hips', y=.05 * k); p.rot('hips', -8 * k); p.rot('chest', -4 * k, 0, 1.2 * s); p.squash('chest', 1 + .16 * k); p.rot('neck', -14 * k); p.rot('head', -16 * k); p.rot('flap', -118 * k + 2 * s); lids(p, 74 * k); p.rot('jaw', 8 * k); tail(p, -30 * k); p.rot('earL', 0, 0, -10 * k); p.rot('earR', 0, 0, 10 * k); return p                    # noqa: E302,E704


def tell_print(p, t, u): k = pose3(t, .36, .75); sit(p); tall(p, k, tremble(t, .40, .50, .75, 12)); p.move('bar', y=.125 * key(t, (0, 1), (.30, 1), (.72, -1, 'lin'))); legs(p, *[a + V3(0, .30 * k, .12 * k) * (i < 2) for i, a in enumerate(SIT)])                                     # noqa: E302,E704


def do_print(p, t, u):
    k, c, o = blow(t, .14, .30, .80); sit(p); tall(p, k); p.move('bar', y=.125 * key(t, (0, -1), (.8, 1))); w = np.sin(t * TAU * 5.5) * bump(t, .12, .62); p.size('chest', 1 + .30 * c, 1 - .20 * c, 1 + .05 * c); p.size('head', 1 / (1 + .30 * c), 1 / (1 - .20 * c), 1 / (1 + .05 * c)); p.move('hips', y=-.03 * c, x=.03 * w); p.rot('chest', 8 * c, 0, 8 * w); p.rot('head', 8 * c, 0, -10 * w); p.rot('flap', 2 * c); p.rot('jaw', 26 * c); lids(p, 74 * k - 8 * c); p.rot('tong0', -40 * c); p.size('tong0', 1, 1 + .5 * c, 1 + .5 * c); p.rot('earL', 0, 0, 50 * c); p.rot('earR', 0, 0, -50 * c); tail(p, 0, 80 * w); legs(p, *[a + V3(0, .30 * k, .12 * k) * (i < 2) + V3((-.05, .05, -.03, .03)[i] * c, 0, 0) for i, a in enumerate(SIT)])


f.clip('tell_print', .75, fn=tell_print, follow=SW[:2]); f.clip('do_print', .80, fn=do_print, events=[(.14, 'strike')], follow=SW[:2])


def die(p, t, u):                                                                                                              # out of toner: folds up flat, the lid claps shut, a last sheet, the plug drops
    a = key(t, (.10, 0), (.48, 1, 'in')); c = bump(t, .46, .72); p.rot('flap', -100 * bump(t, 0, .62) - 16 * bump(t, .62, .80)); sit(p, 1 - a); p.move('hips', y=-.375 * a + .10 * bump(t, 0, .3)); p.squash('root', 1 - .10 * c); p.rot('hips', 0, 0, 7 * a); p.rot('chest', -20 * bump(t, 0, .34)); p.rot('neck', -30 * bump(t, 0, .34) + 34 * a); p.move('neck', y=-.06 * a, z=.03 * a); p.rot('head', -20 * bump(t, 0, .34) - 10 * a, 0, 14 * a); p.rot('jaw', 28 * bump(t, 0, .4) + 12 * a); lids(p, 80 * key(t, (.4, 0), (.9, 1)), 66 * key(t, (.5, 0), (1., 1)))
    p.rot('earL', 0, 0, 80 * a); p.rot('earR', 0, 0, -50 * a); tail(p, -30 * a, 20 * a); p.rot('tail0', -70 * a); p.rot('tail1', -30 * a); p.rot('tong0', 10 * a); p.size('tong0', 1, 1 + .5 * a, 1 + .3 * a); p.rot('tong1', -50 * a); p.rot('tong2', -30 * a); p.move('bar', y=.105 * np.cos(9 * key(t, (0, 0), (.9, 1, 'out')))); legs(p, *[lerp(q, r, a) for q, r in zip(SIT, ((-.40, .055, .34), (.42, .055, .28), (-.42, .055, -.40), (.40, .055, -.46)))])


f.clip('die', 1.1, fn=die, events=[(.48, 'land'), (.62, 'clack')], follow=SW[:2])

f.hit('chest', 'box', (.46, .42, .34), (0, 0, .19)); f.hit('hips', 'box', (.46, .36, .34), (0, -.01, -.02)); f.hit('head', 'box', (.44, .34, .34), (0, .06, .07)); f.hit('bar', 'sphere', .15, (0, 0, -.06), 'weak'); f.hit('fshinL', 'sphere', .13, (0, -.11, .04)); f.hit('fshinR', 'sphere', .13, (0, -.11, .04)); f.hit('bshinL', 'sphere', .14, (0, -.11, -.06)); f.hit('bshinR', 'sphere', .14, (0, -.11, -.06))
f.point('mouth', 'head', (0, .845, .52), model=True); f.point('glass', 'chest', (0, .60, .32), model=True); f.point('plug', 'tail4', (0, 1.22, -.42), model=True)

if __name__ == '__main__': f.main()

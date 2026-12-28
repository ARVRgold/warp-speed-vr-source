"""TALKING HEAD: a television with a news reader's hair. Hangs from the ceiling and knows everything better. Proud of: the teeth. Hit: the picture falls apart, the smile stays."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))                                                    # noqa: E401,E702
from _f3a import *                                                                                                                # noqa: F401,F403

f = Foe('talkinghead', 'TALKING HEAD', 'And now the news. It is about you. It is bad.', floor=3, size=1.1, radius=.46, height=1.10, tex=1024, pen=.0056, accent='#b8f52a', stats=dict(hp=300, speed=1), stride=0, aim='body', aimLimit=(30, 20), outline=1., pitch=6, ground=False)
TALL = 1.10; ys = lambda x: .400 + .42 * np.minimum(np.abs(x), .36) ** 2                                                          # ys: where the case splits, a smile          # noqa: E731
f.bone('root', None, (0, 0, 0)); f.bone('body', 'root', (0, TALL, 0)); f.bone('case', 'body', (0, .56, 0)); f.bone('jaw', 'case', (0, .42, -.17)); f.bone('core', 'case', (0, .42, .02)); f.bone('hair', 'case', (0, .86, -.17)); f.bone('quiff', 'hair', (.05, .93, .18)); f.bone('tie', 'jaw', (0, .180, .17))
for s, S_ in ((-1, 'L'), (1, 'R')): f.bone('ant' + S_, 'case', (s * .045, .93, -.12)); f.bone('brow' + S_, 'case', (s * .155, .755, .22)); f.bone('dial' + S_, 'case', (s * .44, .60, .0)); f.bone('wing' + S_, 'tie', (s * .025, .115, .20))
XS = np.linspace(-.52, .52, 21); W, B, T_, D = .425, .185, .865, .205


def case(S, up):                                                                                                               # the whole television, cut in two along the smile
    c = (B + T_) / 2; h = (T_ - B) / 2; O = [(-W, -h + .06), (-W + .06, -h), (W - .06, -h), (W, -h + .06), (W + .012, 0), (W, h - .06), (W - .06, h), (-W + .06, h), (-W, h - .06), (-W - .012, 0)]
    S.add(extrude((0, c, .0), O, D, .040)); S.add(extrude((0, c, -.24), [(x * .74, y * .70) for x, y in O], .075, .03), .03)
    S.cut(extrude((0, .535, .215), [(-.335, -.265), (.335, -.265), (.352, 0), (.335, .265), (-.335, .265), (-.352, 0)], .035, .02), .006, 'bezel'); S.add(ell((0, .535, .095), (.350, .278, .145)), .0, 'screen')
    if up: S.add(ell((0, .545, .245), (.034, .056, .046)), .016, 'screen')
    S.cut(extrude((0, 0, .200), [(x * .285, ys(x * .285) + .072 * (1 - x ** 2) ** .5) for x in np.linspace(-1, 1, 11)] + [(x * .285, ys(x * .285) - .066 * (1 - x ** 2) ** .5) for x in np.linspace(.9, -.9, 9)], .100, .004), .004, 'maw'); S.cut(box((0, .42, -.015), (.325, .150, .130), .05), .01, 'maw')
    edge_ = [(x, ys(x)) for x in XS]; S.cut(extrude((0, 0, 0), edge_ + ([(.52, -.2), (-.52, -.2)] if up else [(.52, 1.2), (-.52, 1.2)]), .60, .0), .004, 'rimcut'); return S


f.sculpt('case', case(Sculpt(res=.0105, zone='plastic', bone='case'), True), tris=1900, weights='case', dens=1.1); f.sculpt('jaw', case(Sculpt(res=.0105, zone='plastic', bone='jaw'), False), tris=1100, weights='jaw', dens=1.1)
TX = np.linspace(-.205, .205, 8); f.add('teethU', same([rounded((.0560, .078, .036), .012, (0, x * 60, x * 24), (x, ys(x) + .030, .222 - .32 * x * x)) for x in TX]), 'tooth', 'case', line=.5, contact=0, dens=1.3)
TX = np.linspace(-.180, .180, 7); f.add('teethL', same([rounded((.0560, .062, .034), .012, (0, x * 60, x * 24), (x, ys(x) - .042, .216 - .32 * x * x)) for x in TX]), 'tooth', 'jaw', line=.5, contact=0, dens=1.3)
f.add('core', merge(turned([(0, -.06), (.062, -.055), (.078, .0), (.070, .055), (.040, .085), (.018, .095), (0, .115)], 12, at=(0, .42, .02)), *[ring((0, .42 + q, .02), .086, .009, 14, 4) for q in (-.03, .025)]), 'core', 'core', line=.6, contact=0)
f.add('tongue', pipe([(0, .345, -.10), (0, .350, .02), (0, .345, .11), (0, .322, .160)], [.075, .090, .084, .050], 9, 6, flat=.42, up=(1, 0, 0)), 'tongue', 'jaw', line=.6, contact=.2)
# ---- hair: one piece, poured
S = Sculpt(res=.0100, zone='hair', bone='hair')
S.add(ell((0, .900, .0), (.420, .125, .225))).add(ell((-.20, .935, .10), (.215, .105, .150)), .03).add(ell((.10, .965, .13), (.300, .112, .150), (0, 0, -8)), .02).add(ell((.300, .900, .150), (.150, .080, .095), (0, 0, -30)), .02).add(torus((.375, .870, .170), .052, .030, (90, 0, 20)), .014)
for s in (-1, 1): S.add(ell((s * .425, .790, -.02), (.045, .150, .120), (0, 0, s * 4)), .03)
S.cut(cone((-.235, .985, .28), (-.17, 1.08, -.12), .012, .016), .012); S.cut(box((0, .70, .0), (.415, .168, .60), .02), .012, 'hairdark')
f.sculpt('hair', S, tris=980, weights=lambda V: (lambda k: dict(quiff=k, hair=1 - k))(ss(.05, .22, V[:, 2]) * ss(.86, .95, V[:, 1])), wobble=.25)
# ---- the rest
for s, n in ((-1, 'L'), (1, 'R')):
    f.add('brow' + n, pipe([(s * .060, .742, .262), (s * .150, .778, .262), (s * .250, .748, .235)], [.020, .031, .013], 6, 6, flat=.75, up=(0, 1, 0)), 'browhair', 'brow' + n, line=.8, contact=.4)
    f.add('dial' + n, merge(turned([(.0, -.02), (.072, -.02), (.078, .018), (.060, .034), (0, .034)], 14).zoned('chrome'), turned([(0, .02), (.034, .02), (.036, .066), (.026, .074), (0, .074)], 8).zoned('knob')).at((s * .440, .600, .0), (0, 0, -90 * s)), 'chrome', 'dial' + n, line=.8, contact=.6)
    f.add('eyelet' + n, merge(pipe([(s * .28, .84, 0), (s * .28, 1.035, 0)], .016, 6, 2, cap='flat'), ring((s * .28, TALL - .035, 0), .030, .011, 10, 5, (90, 0, 0))), 'chrome', 'case', line=.8, contact=.3)
    f.add('wing' + n, plate([(s * .012, -.030), (s * .012, .030), (s * .100, .074), (s * .160, .060), (s * .172, 0), (s * .160, -.060), (s * .100, -.074)], .052, .012, (0, .115, .215), dome=.012), 'tie', 'wing' + n, line=.9, contact=.5)
f.add('knot', rounded((.062, .070, .070), .018, (0, 0, 0), (0, .115, .215), 1.), 'knot', 'tie', line=.9, contact=.5); f.add('collar', merge(rounded((.20, .050, .16), .016, (0, 0, 0), (0, .165, .13), .9)), 'white', 'tie', line=.8, contact=.7)
f.add('antL', pipe([(-.045, .92, -.12), (-.10, 1.04, -.13), (-.170, 1.20, -.14)], [.014, .011, .009], 6, 5), 'chrome', 'antL', line=.8, contact=.2); f.add('antR', pipe([(.045, .92, -.12), (.10, 1.05, -.13), (.085, 1.12, -.13), (.175, 1.22, -.14)], [.014, .011, .010, .009], 6, 7), 'chrome', 'antR', line=.8, contact=.2)
for q, n in (((-.170, 1.205, -.14), 'L'), ((.175, 1.225, -.14), 'R')): f.add('ball' + n, globe(q, .032, 10, 6), 'lamp', 'ant' + n, line=.8, contact=0)
f.eye('eyeL', (-.150, .640, .186), .092, 'case', deg=(-3, -6, 0), flat=.80, white='#ffffff', iris='#1fb9ff', pupil=.40, irisr=.56, lid='#9a6bff', lidopen=22, lidtilt=-6, low='#9a6bff', lowopen=52, glow=.5, dens=1.6, n=14); f.get('eyeL').contact = 0

f.coat('plastic', '#27d3c4', shade='#1a5f96', hi='#c8fff2', shine=.5, dots=.8, scuff=0, grime=0, ao=.8); f.coat('bezel', '#fff2d8', shade='#b98ac0', hi='#ffffff', shine=.3, scuff=0, grime=0, light=0, ao=.5); f.coat('screen', '#9a6bff', shade='#5a2fc0', hi='#e0ccff', shine=.6, light=.3, scuff=0, grime=0, ao=.25, glow=.5, crease=.4); f.coat('rimcut', '#1b7f9c', shade='#123a6a', light=0, scuff=0, grime=0, ao=.5)
f.coat('maw', '#5fbf1c', shade='#2f7a2a', hi=ACID, light=0, scuff=0, grime=0, ao=.5, glow=.55, crease=0); f.coat('core', ACID, shade='#6fd020', hi='#ffffff', glow=.9, ao=0, crease=0, scuff=0, grime=0, dots=.4, shine=.4); f.coat('tooth', '#ffffff', shade='#cdbcf6', shine=.6, scuff=0, grime=0, ao=.08, dots=.4, light=0, glow=.20); f.coat('tongue', '#ff4f9a', shade='#a01a78', hi='#ffc0dc', shine=.4, scuff=0, grime=0, ao=.4)
f.coat('hair', '#ff9a1f', shade='#b8402e', hi='#ffe79a', shine=.9, dots=.8, scuff=0, grime=0, ao=.7); f.coat('hairdark', '#8a2f3a', light=0, scuff=0, grime=0); f.coat('browhair', '#e8661a', shade='#8a2a2e', hi='#ffc46a', shine=.6, scuff=0, grime=0); f.coat('chrome', '#cfd8ee', shine=.6, dots=0, solid=0, light=0, scuff=0, grime=0); f.coat('knob', '#ff3f86', shade='#8f1560', hi='#ffc0dc', shine=.4, scuff=0, grime=0); f.coat('white', '#ffffff', shade='#9d95dc', scuff=0, grime=0)
f.coat('tie', '#ff3f86', shade='#8f1560', hi='#ffc0dc', shine=.3, scuff=0, grime=0, ao=.6); f.coat('knot', '#ff3f86', shade='#8f1560', hi='#ffc0dc', scuff=0, grime=0); f.coat('lamp', ACID, shade='#4fae30', hi='#fbffe0', glow=.7, ao=0, crease=0, scuff=0, grime=0, shine=.4)
[f.coat(q + w, '#9a6bff', shade='#5a2fc0', hi='#e0ccff', scuff=0, grime=0, ao=.3, glow=.4) for q in ('lid', 'low') for w in 'LR']


@f.under
def pattern(t):
    x, y, z = t.P.T; s = t.at('screen'); t.fill(s * t.bands(y, .0200, .22), mix(f.coats_['screen'].color, f.coats_['screen'].shade, .32)); t.fill(s * t.edge(np.hypot((np.abs(x) - .235) / 1.2, y - .545) - .042) * (z > .1), '#ff6fc0')
    k = t.at('tie'); cx = np.round(x / .042) * .042; cy = np.round((y + (np.round(x / .042) % 2) * .021) / .042) * .042 - (np.round(x / .042) % 2) * .021; t.fill(k * t.edge(np.hypot(x - cx, y - cy) - .0105), '#ffffff'); c = t.at('core'); t.fill(c * t.bands(y, .034, .3), '#ffffff')
    p = t.at('plastic'); t.fill(p * t.edge(np.abs(np.abs(x) - .392) - .0055) * (z > .15), '#ffffff')


@f.over
def drawings(t):
    chrome(t, t.at('chrome'), sky='#ffffff', mid='#b7a9f2', horizon='#2a1660', ground='#8f7ae6', deep='#3a2478'); x, y, z = t.P.T; s = t.at('screen')
    shine_lines(t, s * (y > .60), x * .8 + y * .55 + .0, (.165, .195), (.010, .0045), f.coats_['screen'].hi); h = t.at('hair') * (z > -.05)
    for k in range(9): a = -.33 + k * .078; t.stroke([(a - .05, .885 + .03 * np.cos(a * 4), .24), (a + .02, .985, .20), (a + .10, 1.045, .06), (a + .12, 1.02, -.12)], .0050, f.coats_['hair'].shade, on='hair', depth=14)
    for a in (-.10, .12): t.stroke([(a - .03, .93, .27), (a + .05, 1.02, .22), (a + .11, 1.06, .10)], .010, f.coats_['hair'].hi, on='hair', depth=14)
    for q in (-1, 1): t.stroke([(q * .285, ys(.285) - .012, .20), (q * .310, ys(.285) + .022, .19), (q * .306, ys(.285) + .052, .19)], .0070, on='screen', depth=6)
    t.stroke([(-.030, .275, .225), (0, .266, .23), (.030, .275, .225)], .0060, on='screen', depth=8)
    for q in (-1, 1): [t.stroke([(q * .432, yy, -.10), (q * .432, yy, .10)], .0052, on='plastic', depth=6, taper=(0, 0)) for yy in (.330, .300, .270)]
    d = t.at('knob'); t.fill(d * t.bands(np.arctan2(y - .6, z) * .03, .0157, .3), '#8f1560')


@f.skin('b')
def _b(f):                                                                                                                     # the evening edition
    recolor(f, 'plastic', '#ff5f5a', '#99205e', '#ffd0b8'); recolor(f, 'rimcut', '#a0305a', '#5a1444'); recolor(f, 'hair', '#5a37c8', '#26105e', '#c8b0ff'); recolor(f, 'browhair', '#4a2ab0', '#200c50', '#a890ff'); recolor(f, 'tie knot', '#22c4d0', '#14558a'); recolor(f, 'screen lidL lidR lowL lowR', '#ff9f3a', '#c04a3a', '#ffe6b0')


@f.skin('c')
def _c(f):                                                                                                                     # the weather
    recolor(f, 'plastic', '#ffd02e', '#c65a2e', '#fff6bf'); recolor(f, 'rimcut', '#b8702a', '#7a2f3a'); recolor(f, 'hair', '#f4f0ff', '#9384d0', '#ffffff'); recolor(f, 'browhair', '#d8d0f4', '#8272c0', '#ffffff'); recolor(f, 'tie knot', '#7a4dff', '#341a90'); recolor(f, 'screen lidL lidR lowL lowR', '#ff6fae', '#a8247c', '#ffd6ea')


# ---- moves: it hangs, so everything swings round the two cables
SW = [(['quiff'], 2.8, .22), ('tie', 2.4, .25), (['antL', 'antR'], 4.0, .16), (['wingL', 'wingR'], 3.4, .2)]


def lids(p, a, b=None): p.rot('lidL', a); p.rot('lidR', a if b is None else b); return p                                         # noqa: E302,E704
def look_(p, x=0., y=0.): p.rot('eyeL', x, y); p.rot('eyeR', x, y); return p                                                    # noqa: E302,E704
def brows(p, y=0., tilt=0., d=0.): p.move('browL', y=y + d); p.move('browR', y=y - d); p.rot('browL', 0, 0, -tilt); p.rot('browR', 0, 0, tilt); return p                    # noqa: E302,E704


def idle(p, t, u):                                                                                                             # smiles; one brow, then the other
    p.rot('body', 2 * wave(u, 1, .2), 5 * wave(u), 2.5 * wave(u, 1, .1)); p.rot('jaw', 1.5 + 1.5 * wave(u, 2)); lids(p, 72 * bump(u, .44, .51) + 72 * bump(u, .53, .60)); look_(p, 0, 12 * wave(u, 1, .1)); brows(p, .010 * max(wave(u, 2), 0), 6 * wave(u), .014 * wave(u, 1, .3)); p.rot('dialR', 40 * key(u, (.70, 0), (.76, 1), (.86, 1), (.92, 0)))


f.clip('idle', 2.4, loop=True, fn=idle, follow=SW); f.clip('move', 1.6, loop=True, fn=lambda p, t, u: (p.rot('body', 8 * wave(u), 0, 6 * wave(u, 1, .25)), p.rot('jaw', 6 + 5 * wave(u, 2)), brows(p, .02)), follow=SW)


def spawn(p, t, u):                                                                                                            # let down on its cables, bounces, smiles
    y = key(t, (0, 1.3), (.42, -.10, 'in'), (.58, .05, 'out'), (.72, -.02), (.84, 0)); p.move('body', y=y); p.squash('case', 1 + .20 * bump(t, .05, .44) - .22 * bump(t, .40, .62) + .06 * bump(t, .60, .85)); p.rot('body', 12 * bump(t, .4, .8) - 8 * bump(t, .7, 1.)); p.rot('hair', -44 * bump(t, .38, .74)); p.rot('jaw', 40 * bump(t, .40, .80)); lids(p, key(t, (0, 72), (.55, 72), (.68, 0))); brows(p, .04 * bump(t, .5, 1.))


f.clip('spawn', 1., fn=spawn, events=[(.42, 'land'), (.60, 'open')], follow=SW, floor=None)


def hurt(p, t, u): k = hit(u); p.rot('body', -20 * k, 12 * k, 10 * k); p.rot('jaw', 26 * k, 0, 12 * k); p.rot('hair', -36 * k); lids(p, 60 * k, 10 * k); brows(p, .02 * k, -20 * k); p.squash('case', 1 - .08 * k)                                                             # noqa: E302,E704


f.clip('hurt', .25, fn=hurt)


def stun(p, t, u):                                                                                                             # bad reception
    j = (1 if (u * 8) % 1 < .5 else -1) * (.5 + .5 * wave(u)); p.rot('body', 7 * wave(u), 8 * wave(u, 1, .3), 10 * wave(u, 1, .25)); p.size('case', 1 + .05 * j, 1 - .04 * j, 1); p.rot('case', 0, 0, 3 * j); p.rot('jaw', 24 + 8 * wave(u, 2), 0, 14 * wave(u, 1, .1)); p.rot('hair', -14, 0, 16); p.move('hair', x=.05); spin_eyes(p, u, 24, 2); lids(p, -6, 30); brows(p, .02, -24); p.rot('antL', 0, 0, 30); p.rot('antR', 0, 0, 24)


f.clip('stun', 1.4, loop=True, fn=stun, follow=[SW[0], SW[1]])


def taunt(p, t, u):                                                                                                            # shuffles papers it does not have; a wink and a flash of the teeth
    k = key(t, (0, 0), (.22, 1, 'back'), (1.0, 1), (1.2, 0)); n = bump(t, .30, .56) + bump(t, .56, .82); p.rot('body', -8 * k, 16 * k, 9 * k); p.rot('jaw', 12 * k + 8 * n); lids(p, 0, 76 * key(t, (.30, 0), (.38, 1), (.80, 1), (.92, 0))); p.move('browL', y=.045 * k); p.move('browR', y=-.016 * k); p.rot('hair', -8 * n); p.rot('case', 5 * n)


f.clip('taunt', 1.2, fn=taunt, follow=SW)


def talk(p, t, u):                                                                                                             # and another thing: the whole lower half flaps, the light comes out
    a = .5 - .5 * np.cos(TAU * u * 3); b = .75 + .25 * wave(u, 1, .1); p.rot('jaw', 22 + 26 * a * b); p.rot('body', -5 + 5 * a, 12 * wave(u), 3 * wave(u, 1, .3)); p.rot('case', -7 * a); p.rot('hair', -9 * a); lids(p, 38 + 10 * wave(u, 1, .2)); brows(p, .030 * a, 8, .018 * wave(u)); p.size('core', 1.05 + .14 * a); look_(p, 6, -10 * wave(u))


f.clip('talk', 1.2, loop=True, fn=talk, follow=SW)


# LOW: bows down over you, the jaw drops to the floor.  HIGH: throws the head back, the hair flips up like a lid.
def low(p, k, s=0.): p.rot('body', 24 * k, 0, 1.2 * s); p.size('case', 1 + .10 * k, 1 - .10 * k, 1 + .06 * k); p.rot('jaw', 58 * k + 1.5 * s); p.rot('tie', -30 * k); lids(p, 2 * k); brows(p, -.030 * k, -24 * k); look_(p, -20 * k); p.size('core', 1 + .25 * k); p.rot('antL', 26 * k, 0, 40 * k); p.rot('antR', 26 * k, 0, -40 * k); return p              # noqa: E302,E704
def high(p, k, s=0.): p.rot('body', -26 * k, 0, 1.2 * s); p.size('case', 1 - .08 * k, 1 + .13 * k, 1); p.move('case', y=-.02 * k); p.rot('hair', -74 * k + 2 * s); p.rot('jaw', 6 * k); lids(p, -14 * k); brows(p, .055 * k, 20 * k); look_(p, -16 * k); p.rot('antL', -20 * k); p.rot('antR', -20 * k); p.rot('tie', 24 * k); return p                               # noqa: E302,E704


def tell(pose): return lambda p, t, u: pose(p, pose3(t, .42, .75), tremble(t, .42, .50, .75))                                     # noqa: E302,E704


def do_low(p, t, u): k, c, o = blow(t, .12, .30, .80); low(p, k); p.rot('body', -14 * c, 22 * np.sin(np.clip((t - .10) / .24, 0, 1) * TAU) * (c > 0)); p.rot('jaw', 8 * c); p.squash('case', 1 + .10 * c); p.rot('hair', -30 * c); brows(p, .02 * c); p.rot('tie', 40 * c)                    # noqa: E302,E704
def do_high(p, t, u): k, c, o = blow(t, .12, .30, .80); high(p, k); p.rot('body', 22 * c, 22 * np.sin(np.clip((t - .10) / .24, 0, 1) * TAU) * (c > 0)); p.rot('jaw', 40 * c); p.squash('case', 1 - .08 * c); p.rot('hair', 10 * c); lids(p, 30 * c); p.rot('tie', -20 * c)                          # noqa: E302,E704


f.clip('tell_beamlow', .75, fn=tell(low), follow=SW[1:2]); f.clip('do_beamlow', .80, fn=do_low, events=[(.12, 'strike')], follow=SW[1:2]); f.clip('tell_beamhigh', .75, fn=tell(high), follow=SW[1:2]); f.clip('do_beamhigh', .80, fn=do_high, events=[(.12, 'strike')], follow=SW[1:2])


def die(p, t, u):                                                                                                              # switched off: the eyes shrink to a line, then to a dot; the hair slips; the smile stays
    a = key(t, (.10, 0), (.34, 1, 'in')); b = key(t, (.44, 0), (.64, 1, 'in')); h = key(t, (.40, 0), (.95, 1, 'in')); p.rot('body', -18 * bump(t, 0, .34) + 14 * key(t, (.3, 0), (.7, 1)), 0, key(t, (.10, 0), (.40, 13, 'out'), (.7, -7), (1.0, 9)))
    [p.size(q, max((1 + .35 * a) * (1 - b), .02), max(1 - .94 * a, .05), 1) for q in ('eyeL', 'eyeR')]; [p.size(q, .02) for q in ('lidL', 'lidR', 'lowL', 'lowR')]; brows(p, .05 * bump(t, 0, .5) - .02 * a, -26 * a); p.rot('jaw', 40 * bump(t, .02, .42) + key(t, (.5, 0), (.66, 34, 'out'), (.78, 24), (.9, 30)), 0, 16 * key(t, (.5, 0), (.7, 1))); p.rot('hair', 50 * h, 0, 22 * h); p.move('hair', z=.18 * h, y=-.16 * h); p.rot('antL', 0, 0, 40 * b); p.rot('antR', 0, 0, -50 * b); p.size('core', 1 - .9 * b)


f.clip('die', 1.2, fn=die, events=[(.10, 'off'), (.64, 'clack')], follow=SW[1:2])

f.hit('case', 'box', (.88, .46, .46), (0, .07, 0)); f.hit('jaw', 'box', (.84, .24, .46), (0, -.12, .17)); f.hit('core', 'sphere', .20, (0, 0, .10), 'weak', 'open'); f.hit('hair', 'box', (.86, .20, .42), (0, .08, .19)); f.hit('tie', 'box', (.34, .16, .12), (0, -.06, .04))
f.point('mouth', 'case', (0, .40, .26), model=True); f.point('eyes', 'case', (0, .64, .27), model=True)
for s, n in ((-1, 'L'), (1, 'R')): f.point('hook' + n, 'body', (s * .28, TALL, 0), model=True)

if __name__ == '__main__': f.main()

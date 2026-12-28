"""STAPLEGATOR: an alligator that is a stapler. Orange enamel lid for a snout, a magazine full of teeth, spare staples down its back. Proud of: the click. Hit: the lid jumps, the spring sings."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))                                                    # noqa: E401,E702
from _f3a import *                                                                                                                # noqa: F401,F403

f = Foe('staplegator', 'STAPLEGATOR', 'Holds everything together. Mostly your trousers.', floor=3, size=1.4, radius=.46, height=.66, tex=1024, pen=.0062, accent='#b8f52a', stats=dict(hp=230, speed=4.2), stride=.92, stance='top rx-6', aim='head', aimLimit=(40, 14), pitch=6)
f.bone('root', None, (0, 0, 0)); f.bone('body', 'root', (0, .25, -.20)); f.bone('head', 'body', (0, .25, -.10)); f.bone('top', 'head', (0, .285, -.09)); f.bone('low', 'head', (0, .200, -.09)); f.bone('tong', 'low', (0, .225, .02)); f.bone('tong1', 'tong', (0, .235, .22))
f.bone('tail0', 'body', (0, .24, -.38)); f.bone('tail1', 'tail0', (0, .20, -.54)); f.bone('tail2', 'tail1', (0, .175, -.69)); f.bone('tail3', 'tail2', (0, .19, -.82))
for s, S_ in ((-1, 'L'), (1, 'R')): f.bone('ff' + S_, 'root', (s * .255, .045, -.06)); f.bone('bf' + S_, 'root', (s * .245, .045, -.38))
X90 = (0, -90, 0)                                                                                                                 # outlines are drawn as (z, y)

# ---- the lid: upper jaw
S = Sculpt(res=.0092, zone='lid', bone='top')
S.add(extrude((0, 0, 0), [(-.170, .315), (-.165, .420), (-.09, .492), (.05, .482), (.22, .438), (.42, .395), (.54, .385), (.625, .402), (.685, .395), (.705, .355), (.690, .315), (.62, .305), (.30, .305)], .118, .034, X90))
S.pair(ell((-.062, .396, .630), (.050, .038, .060)), .025).pair(ball((-.066, .412, .678), .017), .006, 'maw', op=1).pair(ell((-.098, .530, -.050), (.070, .078, .080)), .03)
S.groove(box((0, .345, .27), (.30, .001, .60)), .0, .001)
f.sculpt('lid', S, tris=900, weights='top')
f.add('pad', rounded((.150, .030, .230), .013, (7, 0, 0), (0, .408, .43)), 'rubber', 'top', line=.8, contact=.7)
f.add('rail', rounded((.176, .044, .80), .012, at=(0, .292, .275)), 'chrome', 'top', line=.8, contact=.6); f.add('gum', rounded((.140, .016, .66), .006, at=(0, .266, .30)), 'acid', 'top', line=0, contact=0)
ST = lambda z, y, w, h, up=1, lean=0: pipe([(-w * .92, -h, lean), (-w, -h * .45, lean * .3), (-w, 0, 0), (0, .004, 0), (w, 0, 0), (w, -h * .45, lean * .3), (w * .92, -h, lean)], [.004, .013, .0165, .0165, .0165, .013, .004], 4, 7, smooth=False, cap='flat').at((0, y, z), scale=(1, up, 1))        # noqa: E731
f.add('teethT', same([ST(z, .288, .088, h, 1, .012) for z, h in ((.655, .125), (.53, .085), (.41, .095), (.29, .080), (.17, .085))]), 'steel', 'top', line=.7, contact=0)
f.add('teethB', same([ST(z, .196, .098, h, -1, .012) for z, h in ((.59, .100), (.47, .080), (.35, .085), (.23, .075))]), 'steel', 'low', line=.7, contact=0)
f.eye('eyeL', (-.108, .575, .010), .074, 'top', deg=(-2, -14, 0), iris='#ffd21f', pupil=.62, irisr=.74, slit=.34, lid='#e84a18', lidopen=28, lidtilt=-24, glow=.4, dens=1.4, n=12, flat=.9); f.get('eyeL').contact = 0
# ---- the base: lower jaw, anvil, tongue
S = Sculpt(res=.0092, zone='base', bone='low')
S.add(extrude((0, 0, 0), [(-.20, .095), (-.20, .20), (-.12, .228), (.10, .205), (.40, .190), (.58, .200), (.66, .222), (.700, .200), (.690, .130), (.62, .092)], .134, .030, X90)).cut(box((0, .235, .30), (.080, .030, .32), .02), .012, 'maw')
f.sculpt('base', S, tris=560, weights='low')
f.add('anvil', rounded((.12, .014, .13), .005, at=(0, .207, .55)), 'steel', 'low', line=.8, contact=.5)
f.add('tongue', pipe([(0, .222, -.06), (0, .232, .10), (0, .238, .24), (0, .240, .36), (0, .236, .42)], [.030, .034, .034, .028, .014], 7, 8, flat=2.0, up=(0, 1, 0)), 'acid', Chain(['tong', 'tong1'], (0, .23, .44), .8), line=.5, contact=0, wobble=.3)
f.add('hinge', merge(turned([(0, -.165), (.040, -.165), (.050, -.155), (.050, .155), (.040, .165), (0, .165)], 12).at((0, .262, -.105), (0, 0, 90))), 'chrome', 'head', line=.8, contact=.7); f.add('spring', spring((0, .20, -.035), (0, .30, -.035), .040, .010, 2.6, 5, 20), 'chrome', lambda V: dict(top=ss(.21, .29, V[:, 1]), low=1 - ss(.21, .29, V[:, 1])), line=.6, contact=0)
f.add('throat', globe((0, .250, -.055), (.095, .050, .07), 10, 6), 'acid', 'head', line=0, contact=0)

# ---- body, tail, a row of spare staples
S = Sculpt(res=.0098, zone='hide', bone='body')
S.add(cone((0, .262, -.14), (0, .258, -.34), .135, .125)).add(ell((0, .200, -.24), (.145, .085, .185)), .04, 'belly').add(tube([(0, .25, -.30), (0, .225, -.44), (0, .190, -.60), (0, .175, -.74), (0, .205, -.90)], [.115, .092, .066, .046, .018], 20), .05, 'hide', 'tail0')
f.sculpt('body', S, tris=720, weights=Chain(['body', 'tail0', 'tail1', 'tail2', 'tail3'], (0, .21, -.92), .8), maxedge=.10)
SP = [(-.10, .388, .060, .085), (-.20, .388, .062, .100), (-.30, .378, .060, .095), (-.40, .345, .052, .085), (-.50, .305, .044, .075), (-.60, .262, .036, .062), (-.70, .228, .028, .050), (-.79, .215, .021, .040)]
f.add('spares', same([pipe([(-w, -h * .7, 0), (-w, h * .3, 0), (0, h * .36, 0), (w, h * .3, 0), (w, -h * .7, 0)], .0135, 4, 5, smooth=False, cap='flat').at((0, y, z), (-14, 0, 0)) for z, y, w, h in SP]), 'steel', Chain(['body', 'tail0', 'tail1', 'tail2', 'tail3'], (0, .21, -.92), .3), line=.7, contact=.5)
for n, z in (('ff', -.06), ('bf', -.38)):
    b = n + 'L'; f.add('leg' + b, pipe([(-.075, .245, z - .02), (-.165, .250, z - .015), (-.232, .185, z), (-.246, .085, z + .005)], [.062, .066, .052, .046], 7, 7), 'hide', (lambda b: lambda V: (lambda k: {'body': 1 - k, b: k})(ss(.25, .12, V[:, 1]) * ss(-.14, -.21, V[:, 0])))(b)); f.mirror('leg' + b)
    S = Sculpt(res=.0085, zone='rubber', bone=b); S.add(ell((-.250, .040, z + .020), (.056, .042, .072)))
    for a in (-30, 0, 30): q = np.radians(a); S.add(ell((-.250 + .052 * np.sin(q), .026, z + .030 + .062 * np.cos(q)), (.023, .025, .034), (0, a, 0)), .012)
    S.keep(plane((0, -1, 0), 0), .003); f.sculpt('foot' + b, S, tris=150, weights=b); f.mirror('foot' + b)

f.coat('lid', '#ff6418', shade='#a8203a', hi='#ffc48a', dots=.9, shine=.28, scuff=.25, grime=0); f.coat('hide', '#ff7a2a', shade='#a8203a', hi='#ffd0a0', rim='#ff6ac0', dots=.9, scuff=0, grime=.1); f.coat('belly', '#ffe2b0', shade='#c9703a', scuff=0, grime=.1); f.coat('base', '#7a4dff', shade='#33189a', hi='#cdb8ff', rim='#ff6ac0', shine=.15, scuff=.25, grime=.1)
f.coat('rubber', '#33205e', shade='#150a30', hi='#b9a2ff', shine=.12, light=.8, scuff=0, grime=.1); f.coat('maw', '#4a0a4a', shade='#22041f', light=0, scuff=0, grime=0); f.coat('acid', ACID, shade='#4fae30', hi='#f8ffd0', glow=.75, ao=0, crease=0, scuff=0, grime=0, dots=.3); f.coat('chrome', '#cfd8ee', shine=.6, dots=0, solid=0, light=0, scuff=0, grime=0); f.coat('steel', '#f2f5ff', shade='#8b86c8', hi='#ffffff', shine=.5, dots=.5, ao=.4, scuff=0, grime=0, line=.8)
f.coat('lidL', '#e84a18', shade='#8a1a34', scuff=0)


@f.under
def pattern(t):
    x, y, z = t.P.T; m = t.at('lid') * (t.part == [p.name for p in t.foe.uniq].index('lid')); t.fill(m * t.edge(np.abs(y - (.375 - .06 * np.clip(z, 0, .6))) - .012) * (np.abs(x) > .06) * (z < .60), '#ffe2b0'); b = t.at('base'); t.fill(b * t.edge(np.abs(y - .150) - .010) * (z < .64), ACID)
    h = t.at('hide'); n = t.noise(13, 2, 8); t.fill(h * ss(.62, .64, n) * (y > .2), '#ff9a3c'); t.fill(h * ss(.72, .74, t.noise(15, 2, 3)) * (y > .2), '#e84a18'); t.fill(t.at('belly') * t.bands(z, .052, .16), '#e89a5a')


@f.over
def drawings(t):
    chrome(t, t.at('chrome'), sky='#ffffff', mid='#b7a9f2', horizon='#2a1660', ground='#8f7ae6', deep='#3a2478'); x, y, z = t.P.T
    for k in range(6): t.stroke([(-.055, .4245 - .0032 * k, .345 + .034 * k), (.055, .4245 - .0032 * k, .345 + .034 * k)], .0042, '#8a6ae0', on='pad', depth=8, taper=(.1, .1))
    for s in (-1, 1):
        t.stroke([(s * .118, .300, -.10), (s * .118, .302, .30), (s * .118, .306, .66)], .005, on='lid', depth=6, taper=(.1, .1)); t.stroke([(s * .040, .625, .04), (s * .090, .665, .010), (s * .165, .640, -.03)], .010, on='lid', depth=5); t.stroke([(s * .118, .455, .13), (s * .118, .432, .24)], .006, '#fff0d0', on='lid', depth=6)
        for a in (.10, .16, .22): t.stroke([(s * .118, .415 - a * .16, a), (s * .118, .398 - a * .16, a + .03)], .0040, on='lid', depth=6)
    r = t.at('gum', 'tongue', 'throat'); t.dots(r, np.clip((np.abs(x) - .02) * 9, 0, .5), '#5fd02a'); t.stroke([(0, .255, -.02), (0, .262, .2), (0, .258, .36)], .0045, '#4fae30', on='tongue', depth=8)


# ---- moves
SW = [(['tail0', 'tail1', 'tail2', 'tail3'], 2.6, .22), ('tong1', 3.2, .25, .8)]
FEET = (('ffL', 0.), ('ffR', .5), ('bfL', .5), ('bfR', 0.))


def jaw(p, a, low=0., eyes=.75):
    """a = degrees the lid goes up from rest; the eyes keep looking at you."""
    p.rot('top', -a); p.rot('low', low)
    for s in 'LR': p.rot('eye' + s, a * eyes); p.rot('lid' + s, a * eyes * .7)
    return p


def idle(p, t, u):                                                                                                             # breathes, then tries the click: twice
    c = max(bump(u, .50, .60), bump(u, .64, .74)); jaw(p, 5 * wave(u) - 1 + 16 * c, 3 * c); p.move('body', y=.008 * wave(u) - .012); p.rot('body', -1.5 * wave(u), 0, 1.5 * wave(u, 1, .2)); p.rot('head', -4 * c, 8 * wave(u, 1, .1)); p.rot('tail0', 0, 16 * wave(u, 1, .2)); p.rot('tail2', 0, 16 * wave(u, 1, .0)); k = bump(u, .20, .27); p.rot('lidL', 70 * k); p.rot('lidR', 70 * k)


f.clip('idle', 1.7, loop=True, fn=idle, follow=SW)


def run(p, t, u):                                                                                                              # wriggles like a lizard late for a meeting
    for b, ph in FEET: z, y, on = stride(u, .92, .085, .42, ph); p.move(b, z=z, y=y); p.rot(b, 0 if on else -26 * y / .085)
    w = wave(u); p.move('root', y=0); p.move('body', y=.020 * abs(np.cos(TAU * u)) - .010, x=.03 * w); p.rot('body', -2, 13 * w, 7 * wave(u, 1, .15)); p.rot('head', 0, -17 * w, -5 * w); jaw(p, 9 + 9 * wave(u, 2, .1), 3); p.rot('tail0', 0, -26 * w); p.rot('tail1', 0, -24 * wave(u, 1, -.12)); p.rot('tail2', 0, -26 * wave(u, 1, -.24)); p.rot('tail3', 0, -24 * wave(u, 1, -.36))


f.clip('move', .34, loop=True, fn=run, events=[(.01, 'step'), (.17, 'step')])


def spawn(p, t, u):                                                                                                            # dropped on the desk like a real one: lies open, then clicks shut and is awake
    y = key(t, (0, .75), (.22, 0, 'in'), (.32, .10, 'out'), (.44, 0, 'in')); p.move('root', y=y); jaw(p, key(t, (0, 20), (.22, 30), (.34, 118, 'out'), (.62, 118), (.72, -9, 'in'), (.84, 14, 'out'), (1.0, 0)), key(t, (.2, 0), (.3, 6), (.7, 6), (.8, 0)), .3); q = 1 - .30 * bump(t, .20, .34) - .16 * bump(t, .70, .86); p.squash('body', q); s = key(t, (.0, 0), (.1, .3), (.72, .3), (.86, 1.1), (1., 1)); p.rot('lidL', 80 * (1 - min(s, 1))); p.rot('lidR', 80 * (1 - min(s, 1))); p.rot('tail0', -20 * bump(t, .2, .5)); p.rot('body', key(t, (0, 14), (.22, 0)))


f.clip('spawn', 1.0, fn=spawn, events=[(.22, 'land'), (.72, 'clack')], follow=SW)


def hurt(p, t, u): k = hit(u); jaw(p, 44 * k, 8 * k); p.rot('head', -14 * k, 8 * k, 14 * k); p.move('body', y=-.03 * k, z=-.05 * k); p.rot('tail0', -18 * k); p.rot('tail1', -22 * k)                                      # noqa: E302,E704


f.clip('hurt', .25, fn=hurt)


def stun(p, t, u):                                                                                                             # the lid will not stay shut
    jaw(p, 30 + 12 * wave(u, 2), 6, .4); p.rot('body', 0, 0, 7 * wave(u)); p.move('body', y=-.05); p.rot('head', 4, 12 * wave(u, 1, .1), 10 * wave(u, 1, .3)); spin_eyes(p, u, 28); p.rot('tail0', 0, 14 * wave(u, 1, .4)); p.rot('tong', 0, 26 * wave(u, 1, .2)); p.rot('tong1', 12, 30 * wave(u, 1, .1))
    for b, _ in FEET: p.move(b, x=.035 * (1 if b[-1] == 'R' else -1))


f.clip('stun', 1.4, loop=True, fn=stun, follow=SW)


def taunt(p, t, u):                                                                                                            # up on the front feet: click, click, click
    k = key(t, (0, 0), (.16, 1, 'back'), (.92, 1), (1.1, 0)); c = max(bump(t, .16, .36), bump(t, .38, .58), bump(t, .60, .90)); p.rot('body', -15 * k); p.move('body', y=.07 * k); p.rot('head', -10 * k, 10 * np.sin(t * 9) * k); jaw(p, 50 * c - 9 * k * (c < .02), 6 * c, .6); p.rot('tail0', 10 * k, 24 * np.sin(t * 12) * k); p.rot('tail1', 12 * k, 20 * np.sin(t * 12 - .8) * k)


f.clip('taunt', 1.1, fn=taunt, events=[(.36, 'clack'), (.58, 'clack'), (.90, 'clack')], follow=SW)


# snap: crouches, the lid goes up like a trunk. The green shows from across the hall
def coil(p, k, s): p.rot('body', -10 * k); p.move('body', y=-.045 * k + .004 * s, z=-.11 * k); p.rot('head', -12 * k, 0, 3 * s); jaw(p, 76 * k + 2 * s, 9 * k, .74); p.rot('tail0', -22 * k, 6 * s); p.rot('tail1', -28 * k); p.rot('tail2', -30 * k); p.move('tong', y=.02 * k); p.rot('tong', -14 * k); p.rot('tong1', -16 * k, 14 * s); [p.move(b, x=(.05 if b[-1] == 'R' else -.05) * k, z=(-.03 if b[0] == 'f' else .05) * k) for b, _ in FEET]; return p     # noqa: E302,E704


f.clip('tell_snap', .62, fn=lambda p, t, u: coil(p, pose3(t, .36, .62), tremble(t, .36, .44, .62)), follow=SW)


def do_snap(p, t, u):                                                                                                          # the game carries it 0 to .42 (Leap) and then goes back to the loop: everything must be over by then
    k = key(t, (0, 1), (.08, 0, 'in')); a = key(t, (.01, 0), (.09, 1, 'out'), (.29, 1), (.40, 0)); sq = bump(t, .35, .52); coil(p, k, 0); jaw(p, 84 * key(t, (.01, 0), (.09, 1, 'out'), (.28, 1), (.355, -.11, 'in'), (.45, -.11), (.52, 0)), 8 * a, .7)
    p.rot('body', -16 * a * (t < .24) + 14 * bump(t, .22, .44)); p.size('body', 1 - .08 * a + .10 * sq, 1 - .06 * a - .20 * sq, 1 + .24 * a - .10 * sq); p.move('body', y=.05 * a - .05 * sq); p.rot('tail0', 10 * a); p.rot('tail1', 14 * a - 10 * sq)
    for b, _ in FEET: f_ = b[0] == 'f'; p.move(b, y=.10 * a, z=(.17 if f_ else -.18) * a, x=(.04 if b[-1] == 'R' else -.04) * a); p.rot(b, (-40 if f_ else 60) * a)


f.clip('do_snap', .52, fn=do_snap, events=[(.02, 'step'), (.35, 'strike'), (.35, 'clack'), (.40, 'land')], follow=SW)


def pant(p, t, u):                                                                                                             # after a snap: hooked on nothing, mouth open, tongue out. This is when you shoot into it
    z = key(t, (0, 0), (.14, 1, 'back'), (.80, 1), (1., 0)); w = wave(t / .22) * z; jaw(p, 46 * z + 5 * w, 8 * z, .7); p.rot('body', 3 * z); p.move('body', y=-.03 * z + .012 * w); p.size('body', 1 + .03 * w, 1 - .04 * w, 1); p.rot('tong', -10 * z, 14 * z); p.rot('tong1', 26 * z + 8 * w, 20 * z); p.rot('lidL', 20 * z); p.rot('lidR', 20 * z)
    for b, _ in FEET: p.move(b, x=(.04 if b[-1] == 'R' else -.04) * z)


f.clip('pant', 1.0, fn=pant, follow=SW)


# staples: rears up on its tail, aims down the magazine
def rear(p, k, s): p.rot('body', -40 * k); p.move('body', y=.13 * k, z=-.03 * k); p.rot('head', 27 * k, 0, 0); jaw(p, 38 * k + 2 * s, 20 * k, .7); p.rot('tail0', 26 * k); p.rot('tail1', 20 * k); p.rot('tail2', 10 * k, 8 * s); [(p.move(b, x=(.10 if b[-1] == 'R' else -.10) * k, y=.27 * k, z=.10 * k), p.rot(b, 34 * k, 0, (-1 if b[-1] == 'R' else 1) * -30 * k)) for b in ('ffL', 'ffR')]; return p    # noqa: E302,E704


f.clip('tell_staple', .66, fn=lambda p, t, u: rear(p, pose3(t, .40, .66, .12, -.08), tremble(t, .40, .48, .66)), follow=SW)


def do_staple(p, t, u):
    k = key(t, (0, 1), (.52, 1), (.85, 0)); rear(p, k, 0)
    for i in range(3): h = .10 + .15 * i; c = key(t, (h - .05, 0), (h, 1, 'in'), (h + .03, 1), (h + .10, 0)); r = bump(t, h, h + .13); jaw(p, -42 * c, -14 * c); p.rot('body', -7 * r); p.move('body', z=-.035 * r); p.rot('head', -6 * r)


f.clip('do_staple', .85, fn=do_staple, events=[(.10, 'fire'), (.25, 'fire'), (.40, 'fire')], follow=SW)


def shutdown(p, t, u):                                                                                                         # somebody stands on the lid: click. It has its own staple through the lip and chews
    q = key(t, (0, 1), (.08, .52, 'in'), (.20, .62), (.34, .86, 'back'), (2.4, .88), (2.8, .92)); c = key(t, (.0, 0), (.08, 1, 'in'), (2.5, 1), (2.8, .6)); w = ramp(t, .5, .7) * (1 - ramp(t, 2.4, 2.7)); m = wave(t / .23) * w; p.squash('body', q); p.move('body', y=-.05 * c); jaw(p, -13 * c + 5 * abs(m), -4 * c + 3 * m, 0); p.rot('head', 6 * c, 9 * m, 12 * np.sin(t * 9) * w); p.rot('body', 0, 7 * np.sin(t * 9 + 1) * w, 5 * m)
    for s in 'LR': e = 1 + .30 * bump(t, .02, .5) + .12 * c; p.size('eye' + s, e); p.rot('lid' + s, -40 * c); p.rot('eye' + s, 20 * wave(t / .31) * w, 24 * wave(t / .31, 1, .25) * w)
    for b, _ in FEET: p.move(b, x=(.085 if b[-1] == 'R' else -.085) * c, z=(.06 if b[0] == 'f' else -.05) * c); p.rot(b, 0, (30 if b[-1] == 'R' else -30) * c)
    p.rot('tail0', -30 * bump(t, .02, .4) + 6 * c, 26 * np.sin(t * 14) * w); p.rot('tail1', -24 * bump(t, .02, .4), 22 * np.sin(t * 14 - .8) * w); p.rot('tail2', 0, 22 * np.sin(t * 14 - 1.6) * w)


f.clip('shutdown', 2.8, fn=shutdown, events=[(.08, 'clack')], follow=SW)


def die(p, t, u):                                                                                                              # jumps, lands on its back and falls open flat, as staplers do
    y = key(t, (0, 0), (.24, .42, 'out'), (.48, 0, 'in'), (.58, .06, 'out'), (.68, 0, 'in')); r = key(t, (.04, 0), (.48, 180, 'lin')); p.move('body', y=y + key(t, (.3, 0), (.5, -.085))); p.rot('body', 0, 0, r); jaw(p, key(t, (0, 0), (.15, 60), (.40, 50), (.50, -8)), key(t, (.30, 0), (.48, 10), (.66, 138, 'in'), (.74, 122, 'out'), (.84, 138, 'in')), .1); p.rot('tail0', 8 * bump(t, .1, .5)); k = ramp(t, .2, .48)
    for i, (b, _) in enumerate(FEET): s = 1 if b[-1] == 'R' else -1; w = np.sin(t * 30 + i) * bump(t, .45, 1.1); p.move(b, x=-2 * s * .25 * k + s * .05 * k, y=y + (.36 + .02 * w) * k - .10 * ramp(t, .9, 1.15), z=.03 * w); p.rot(b, 0, 0, 180 * k + 14 * w)
    p.rot('lidL', 90 * ramp(t, .8, 1.)); p.rot('lidR', 90 * ramp(t, .8, 1.)); p.rot('tong', 0, 20 * ramp(t, .5, .8)); p.rot('tong1', 0, 30 * ramp(t, .5, .8))


f.clip('die', 1.2, fn=die, events=[(.48, 'land'), (.62, 'clack')], follow=SW[:1])

f.hit('top', 'box', (.30, .26, .92), (0, .10, .33)); f.hit('low', 'box', (.30, .15, .90), (0, -.05, .34)); f.hit('head', 'box', (.26, .24, .66), (0, .03, .34), 'weak', 'open'); f.hit('body', 'box', (.40, .36, .50), (0, .03, -.02)); f.hit('tail1', 'capsule', (.13, .60), (0, .02, -.02)); f.hit('ffL', 'sphere', .13, (0, .04, 0)); f.hit('ffR', 'sphere', .13, (0, .04, 0))
f.point('mouth', 'top', (0, .27, .70), model=True); f.point('back', 'body', (0, .40, -.18), model=True); f.point('nose', 'top', (0, .43, .70), model=True)

if __name__ == '__main__': f.main()

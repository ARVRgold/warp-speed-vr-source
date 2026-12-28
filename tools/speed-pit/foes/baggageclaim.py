"""BAGGAGE CLAIM, the head: a doctor's bag that lost its doctor and went on alone. The mouth is the brass frame with a zip for teeth, the tongue is a luggage tag, a stethoscope serves as feelers, and it stares without a single eyelid.
The tells: the whole upper half flips back (bite), or a fan of toothbrushes rises between the teeth (spray). Weak: the tongue and the pink lining."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))                                   # noqa: E401,E702
from foekit import *                                                                                                              # noqa: F401,F403
from _f1b import *                                                                                                                # noqa: F401,F403
import numpy as np

UP = .90                                                                                                                          # the upper jaw is built this much higher, so that the mouth gets clean paint; the stance shuts it
f = Foe('baggageclaim', 'BAGGAGE CLAIM', 'Please keep your hands and feet with you at all times.', floor=1, size=1.2, radius=.54, height=1.2, tex=2048, pen=.0075, accent='#ff3f8e', stats=dict(hp=700, speed=3.), stride=.96, stance='upper y-%.2f' % UP, aim='head', aimLimit=(30, 20), outline=1.15, pitch=7)
f.bone('root', None, (0, 0, 0)); f.bone('body', 'root', (0, .30, -.10)); f.bone('head', 'body', (0, .34, -.10)); f.bone('upper', 'head', (0, .60 + UP, -.40)); f.bone('tongue', 'head', (0, .40, .22)); f.bone('tongue1', 'tongue', (0, .375, .52)); f.bone('tongue2', 'tongue1', (0, .30, .72)); f.bone('brush', 'head', (0, .36, .06)); f.bone('slider', 'upper', (-.300, .37 + UP, .60))
f.bone('antL', 'upper', (-.20, .93 + UP, -.18)); f.bone('tipL', 'antL', (-.30, 1.16 + UP, -.12)); f.bone('antR', 'upper', (.20, .93 + UP, -.18)); f.bone('tipR', 'antR', (.30, 1.16 + UP, -.12)); f.bone('disc', 'head', (.42, .56, -.30)); f.bone('disc1', 'disc', (.52, .34, -.16)); f.bone('hitch', 'body', (0, .36, -.62)); f.bone('handle', 'upper', (0, .92 + UP, -.10))
f.bone('browL', 'upper', (-.20, 1.10 + UP, .30)); f.bone('browR', 'upper', (.20, 1.10 + UP, .30))
LEGS = {'FL': (-.32, .27), 'FR': (.32, .27), 'BL': (-.32, -.33), 'BR': (.32, -.33)}
for k, (x, z) in LEGS.items(): f.bone('foot' + k, 'root', (x, .05, z))
SEAM = lambda z: .50 - .20 * z                                                                                                    # noqa: E731 the mouth line climbs to the back: a grin from the front and the side
u = lambda x, y, z: (x, y + UP, z)                                                                                                # noqa: E731

# ---- leather: a jaw below, a hood above
L = Sculpt(res=.0125, zone='leather', bone='head')
L.add(ell((0, .36, -.02), (.47, .235, .56))).add(box((0, .33, -.06), (.40, .17, .46), .10), .05).add(ell((0, .33, .36), (.39, .17, .22)), .05).keep(plane((0, 1, .20), .475 / np.hypot(1, .2)), .012, 'leather').cut(box((0, .56, .04), (.385, .26, .47), .16), .02, 'lining')
f.sculpt('lower', L, tris=2300, weights='head', dens=1.1)
U = Sculpt(res=.0125, zone='leather', bone='upper')
U.add(ell(u(0, .60, -.05), (.455, .36, .55))).add(ell(u(0, .74, -.16), (.36, .24, .38)), .08).add(ell(u(0, .56, .38), (.385, .165, .20)), .07).pair(ell(u(-.205, .895, .19), (.185, .125, .17)), .05).pair(ell(u(-.36, .62, .10), (.13, .15, .26)), .06).keep(plane((0, -1, -.20), -(.525 + UP) / np.hypot(1, .2)), .012, 'leather').cut(box(u(0, .43, -.01), (.345, .23, .43), .20), .02, 'lining').cut(ell(u(0, .60, -.10), (.30, .26, .30)), .05, 'lining')
f.sculpt('hood', U, tris=3300, weights='upper', dens=1.25)


def on(sc, a, d, lift):                                                                                                           # the skin under a ray; slides to the middle until it hits
    a = np.array(a, float)
    for _ in range(12):
        with np.errstate(all='ignore'): p_, n_ = sc.ray(a, d)
        if np.isfinite(n_).all() and np.abs(p_).max() < 3: return tuple(np.array(p_) + np.array(n_) * lift)
        a[0] *= .95
    raise ValueError(a)


for s_, nm in ((-1, 'L'),):                                                                                                       # piping round the end panels, as on every good bag
    P = [on(U, (s_ * 1.2, y + UP, z), (-s_, 0, 0), .004) for y, z in ((.50, .13), (.60, .10), (.70, .03), (.76, -.06))] + [on(U, (s_ * x, 2. + UP, z), (0, -1, 0), .004) for x, z in ((.355, -.15), (.32, -.27), (.27, -.40))] + [on(U, (s_ * .26, .68 + UP, -1.2), (0, 0, 1), .004)]
    f.add('piping' + nm, pipe(P, .017, 6, 25, cap='flat'), 'strap', 'upper', line=.8, contact=.5)
    P = [on(L, (s_ * x, y, 1.2), (0, 0, -1), .004) for x, y in ((.30, .36), (.29, .27), (.27, .20))] + [on(L, (s_ * .30, -1., z), (0, 1, 0), .004) for z in (.34, .1, -.15, -.40)] + [on(L, (s_ * x, y, -1.2), (0, 0, 1), .004) for x, y in ((.30, .24), (.31, .36), (.30, .45))]
    f.add('welt' + nm, pipe(P, .017, 6, 25, cap='flat'), 'strap', 'head', line=.8, contact=.5); f.mirror('piping' + nm, 'welt' + nm)
f.add('spine', rounded((.64, .30, .10), .035, at=(0, .56, -.455)), 'strap', 'head', line=.8)
f.add('nose', merge(rounded((.21, .105, .06), .020, at=u(0, .520, .590)), turned([(0, 0), (.040, 0), (.046, .018), (.040, .045), (0, .055)], 12).at(u(-.050, .560, .615), (70, 0, 0)), turned([(0, 0), (.040, 0), (.046, .018), (.040, .045), (0, .055)], 12).at(u(.050, .560, .615), (70, 0, 0))), 'brass', 'upper', line=.9, dens=1.6, contact=.5)

# ---- the brass frame, the zip
an = np.radians(np.linspace(-118, 118, 21)); sq = (np.abs(np.sin(an)) ** 3.2 + np.abs(np.cos(an)) ** 3.2) ** (-1 / 3.2); RIM = np.stack([np.sin(an) * sq * .462, 0 * an, np.cos(an) * sq * .555 - .015], 1)
lo, hi = RIM.copy(), RIM.copy(); lo[:, 1] = SEAM(lo[:, 2]) - .030; hi[:, 1] = SEAM(hi[:, 2]) + .030 + UP
f.add('frameA', pipe(lo, .036, 8, 37, cap='round', flat=.8), 'brass', 'head', line=.9, dens=.9); f.add('frameB', pipe(hi, .038, 8, 37, cap='round', flat=.8), 'brass', 'upper', line=.9, dens=.9)
IN = lambda q, k, dy: np.stack([q[2:-2, 0] * k, q[2:-2, 1] + dy, q[2:-2, 2] * k + .015 * (1 - k)], 1)                              # noqa: E731
f.add('zipA', teeth(IN(lo, .965, .020), 21, .088, (0, 1, 0), .022, seed=1, jitter=0, sharp=False, k=4, flat=.85, gap=.10, shrink=.22), 'steel', 'head', line=.7, contact=.4); f.add('zipB', teeth(IN(hi, .925, -.020), 20, .088, (0, -1, 0), .022, seed=2, jitter=0, sharp=False, k=4, flat=.85, gap=.10, shrink=.22), 'steel', 'upper', line=.7, contact=.4)
f.add('hinges', same([turned([(0, -.045), (.055, -.045), (.062, -.02), (.062, .02), (.055, .045), (0, .045)], 10).at((x, .585, -.415), (0, 0, 90)) for x in (-.40, .40)]), 'brass', 'head', line=.8)
f.add('slider', merge(rounded((.075, .115, .060), .012, at=u(-.300, .435, .570)), ring(u(-.300, .360, .605), .028, .009, 10, 4, (90, 0, 0)), plate([(-.034, .0), (.034, .0), (.048, -.16), (0, -.205), (-.048, -.16)], .020, .006).at(u(-.300, .342, .612))), 'steel', 'slider', line=.8, contact=0, dens=1.3)

# ---- the tongue: a tag on a string
def tag(uu, v): w = .135 * np.interp(v, [0, .80, .90, 1.], [.86, 1.0, .92, .52]); return np.stack([(uu - .5) * 2 * w, .40 - .02 * np.sin(v * 3.0) - .20 * ss(.55, 1.05, v) - .05 * (np.abs(uu - .5) * 2) ** 2 * (1 - v), .10 + .66 * v - .10 * ss(.6, 1.1, v)], -1)                          # noqa: E302,E704


f.add('tongue', sheet(tag, 4, 11, .026, zones=('tag', 'tag')), 'tag', Chain(['head', 'tongue', 'tongue1', 'tongue2'], (0, .20, .76), .8), wobble=lambda V: .5 * ss(.3, .7, V[:, 2]), line=.9, dens=1.5, contact=.3); f.add('eyelet', ring((0, .262, .668), .040, .014, 10, 5, (-52, 0, 0)), 'brass', 'tongue2', line=.7)
f.add('string', wire([(0, .270, .675), (.03, .190, .735), (.06, .150, .70), (.02, .10, .72)], .009, 4, 7), 'string', 'tongue2', line=.6)

# ---- toothbrushes, folded away behind the teeth
def brushes(k):                                                                                                                   # noqa: E302
    a = (k - 2) * 25; h = plate([(-.022, .0), (.022, .0), (.019, .26), (.028, .34), (.030, .47), (.0, .495), (-.030, .47), (-.028, .34), (-.019, .26)], .026, .007); b = rounded((.050, .115, .060), .008, at=(0, .405, .040)); return merge(h.zoned('tb%d' % (k % 3)), b.zoned('bristle')).at((0, 0, 0), (24, 0, 0)).at((0, 0, 0), (0, 0, -a)).at((.030 * (k - 2), .36, .10 + .02 * (k % 2)))


f.add('brushes', merge(*[brushes(k) for k in range(5)]), 'bristle', 'brush', line=.8, dens=1.2, contact=0)

# ---- eyes without lids, straps for brows
f.eye('eyeL', u(-.205, .985, .285), .178, 'upper', deg=(0, -5, 0), flat=.86, white='#fff8e4', iris='#35d0a8', pupil=.20, irisr=.40, veins=7, glow=.35, both=False, dens=1.6, n=20); f.eye('eyeR', u(.205, .965, .290), .150, 'upper', deg=(0, 5, 0), flat=.86, white='#fff8e4', iris='#35d0a8', pupil=.42, irisr=.58, veins=5, glow=.35, both=False, dens=1.6, n=20)
f.add('rings', merge(ring(u(-.205, .985, .275), .180, .020, 22, 5, (84, 0, 0)), ring(u(.205, .965, .280), .152, .018, 22, 5, (84, 0, 0))), 'brass', 'upper', line=.7)
f.add('browL', merge(plate([(-.20, .035), (.185, .030), (.205, 0), (.185, -.030), (-.20, -.035)], .034, .008, dome=.012).at(u(-.215, 1.120, .400), (16, -8, -16)), ), 'strap', 'browL', line=.9, contact=.5); f.add('buckleL', pipe([u(-.215 + a, 1.120 + b, .425 - .01 * (b > 0)) for a, b in ((-.05, -.050), (.05, -.066), (.075, .038), (-.025, .054))], .011, 4, 4, closed=True, smooth=False), 'brass', 'browL', line=.7, contact=0); f.mirror('browL', 'buckleL')

# ---- handle, feelers, listening disc, legs, hitch
f.add('handle', pipe([u(0, .90, .06), u(0, 1.00, .05), u(0, 1.075, -.04), u(0, 1.08, -.20), u(0, 1.01, -.31), u(0, .88, -.32)], [.024, .034, .044, .044, .034, .024], 7, 13, cap='flat'), 'strap', 'handle', line=.9); f.add('mounts', same([turned([(0, -.03), (.060, -.02), (.065, .01), (.040, .035), (0, .04)], 10).at(u(0, .915, z)) for z in (.055, -.315)]), 'brass', 'upper', line=.8)
f.add('antL', pipe([u(-.17, .86, -.20), u(-.24, 1.04, -.17), u(-.32, 1.22, -.10), u(-.31, 1.37, -.02), u(-.23, 1.43, .02)], [.020, .017, .015, .014, .014], 6, 11, cap='flat'), 'steel', Chain(['antL', 'tipL'], u(-.23, 1.43, .02), .8), line=.8); f.add('budL', globe(u(-.205, 1.438, .028), (.048, .036, .036), 8, 6, (0, 0, 14)), 'rubber', 'tipL', line=.8); f.mirror('antL', 'budL')
f.add('tube', pipe([u(-.18, .87, -.20), u(-.06, .90, -.33), u(.12, .88, -.36), u(.18, .87, -.20)], .024, 6, 10, cap='flat'), 'rubber', 'upper', line=.8); f.add('hose', pipe([(.40, .60, -.36), (.50, .52, -.32), (.525, .42, -.22), (.52, .33, -.14)], .022, 6, 9, cap='flat'), 'rubber', Chain(['disc', 'disc1'], (.52, .30, -.10), .8), line=.8)
f.add('disc', turned([(0, -.03), (.030, -.03), (.050, -.005), (.095, .0), (.100, .022), (.080, .034), (.074, .024), (0, .026)], 14, zones=['steel'] * 6 + ['drum']).at((.530, .275, -.115), R=look((1, -.1, .25))), 'steel', 'disc1', line=.8)
for k in ('FL', 'BL'):
    x, z = LEGS[k]; f.add('leg' + k, pipe([(x * .86, .30, z), (x * 1.02, .20, z), (x, .075, z)], [.085, .078, .066], 8, 5, cap='flat'), 'strap', lambda V, b='foot' + k: {'body': ss(.10, .24, V[:, 1]), b: 1 - ss(.10, .24, V[:, 1])}, line=.9, contact=.4); f.add('cap' + k, turned([(0, 0), (.082, 0), (.095, .02), (.092, .06), (.070, .095), (0, .10)], 11).at((x, 0, z + .012), scale=(1, 1, 1.18)), 'brass', 'foot' + k, line=.9); f.mirror('leg' + k, 'cap' + k)
f.add('hitch', merge(plate([(-.045, .02), (.045, .02), (.045, -.24), (0, -.28), (-.045, -.24)], .022, .006).at((0, .37, -.54), (96, 0, 0))), 'strap', 'hitch', line=.8); f.add('dring', ring((0, .355, -.79), .062, .013, 12, 5, (0, 0, 0)), 'brass', 'hitch', line=.7)

# ---- colors
f.coat('leather', '#3f74ea', shade='#1f2478', hi='#b4d0ff', rim='#7a9aff', shine=.20, scuff=.7, grime=.35); f.coat('lining', '#ff4a94', shade='#a01a62', light=.2, scuff=0, grime=0, glow=.30, ao=.5, crease=.3, dots=.6); f.coat('brass', '#ffcb45', shade='#94561a', shine=.7, scuff=.25, grime=.1); f.coat('steel', '#e2e8f0', shade='#66719a', shine=.7, scuff=0, grime=0); f.coat('tag', '#ff3f8e', shade='#a3125a', hi='#ffc0d8', shine=.14, scuff=.1, grime=0, glow=.25, dots=.6); f.coat('string', '#fff0c8', shade='#a07a4a', scuff=0, grime=0)
f.coat('tb0', '#ffcb2a', shade='#c2561c', shine=.4, scuff=0, grime=0, ao=.4); f.coat('tb1', '#35d8c0', shade='#12707a', shine=.4, scuff=0, grime=0, ao=.4); f.coat('tb2', '#ff6a2a', shade='#9a1f2a', shine=.4, scuff=0, grime=0, ao=.4); f.coat('bristle', '#fffaf0', shade='#9fb4e0', scuff=0, grime=0, ao=.4); f.coat('strap', '#a8501f', shade='#54182a', hi='#ffb878', shine=.18, scuff=.5, grime=.2); f.coat('rubber', '#ff8a1f', shade='#a83a1c', hi='#ffe0a0', shine=.35, scuff=0, grime=0); f.coat('drum', '#fff0c8', shade='#b0905a', scuff=0, grime=0)


@f.under
def prints(t):
    x, y, z = t.P.T; l = t.at('leather'); n = noise(t.P, 26., 2, 3); t.fill(l * t.edge(np.abs(n - .5) * .10 - .0030) * .55, '#2d58c8')                    # grain
    y = np.where(y > UP + .3, y - UP, y); a = np.mod(x / .115 + z / .115, 1); b = np.mod(x / .115 - z / .115, 1); q = t.at('lining'); t.fill(q * (t.line((a - .5) * .08, .0035) + t.line((b - .5) * .08, .0035)).clip(0, 1), '#c42a74')
    g = t.at('tag'); d = .135 * np.interp(z, [.10, .60, .70], [.86, 1., .9]) - np.abs(x); t.fill(g * t.line(d - .024, .009) * (z < .705) * (y > .16), '#ffe0ec')


@f.over
def ink(t):
    x, y, z = t.P.T
    pts_ = [(0, .395 - .02 * np.sin(v * 3) - .2 * ss(.55, 1.05, v) + .02, .10 + .66 * v - .10 * ss(.6, 1.1, v)) for v in np.linspace(.30, .80, 15)]; sh = [0, 0, 0, .03, -.05, .085, -.075, .04, 0, 0, .02, 0, 0, 0, 0]
    t.stroke([(s, p[1], p[2]) for s, p in zip(sh, pts_)], .0085, '#fff4d8', on='tag', smooth=False, taper=(.1, .1), depth=.2)                                              # its pulse
    for s_ in (-1, 1):
        t.stitch([(s_ * .315, .90 + UP, -.10), (s_ * .28, .85 + UP, -.26), (s_ * .23, .77 + UP, -.40)], w=.008, on='leather'); t.stitch([(s_ * .47, .27, .30), (s_ * .48, .25, -.05), (s_ * .44, .25, -.44)], w=.008, on='leather'); t.stitch([(s_ * .245, .36, .60), (s_ * .235, .27, .60), (s_ * .215, .20, .55)], w=.008, on='leather')
        t.stroke([(s_ * .20, .60 + UP, .60), (s_ * .27, .655 + UP, .57), (s_ * .31, .72 + UP, .50)], .0075, '#1f2478', on='leather')     # laugh lines
        for a in (0, 1): t.stroke([(s_ * (.10 + .04 * a), .80 + .03 * a + UP, .50), (s_ * (.17 + .05 * a), .795 - .015 * a + UP, .50), (s_ * (.25 + .05 * a), .80 - .03 * a + UP, .46)], .007, '#1f2478', on='leather')
    def plaster(cv):                                                                                                              # two sticking plasters
        for d in (38, -46):
            with cv.at((0, 0), 1., d): cv.shape([(-44, -12), (-40, -15), (40, -15), (44, -12), (44, 12), (40, 15), (-40, 15), (-44, 12)], '#ffd9a0', 1.8); cv.put(cv.mask([(-13, -13), (13, -13), (13, 13), (-13, 13)]), '#ffb870'); [cv.put(cv.mask(ellipse((a, b), 1.8))) for a in (-34, -27, 27, 34) for b in (-6, 6)]
    p, n = U.ray((.60, .74 + UP, .75), (-.72, -.08, -.85)); t.decal(p, n, .20, plaster, on='leather', depth=.10); p, n = L.ray((-1.2, .32, -.05), (1, 0, 0)); t.decal(p, n, .20, plaster, on='leather', depth=.10)
    t.fill(t.at('nose') * t.edge(np.maximum(np.hypot(x, y - (.527 + UP)) - .012, -9)), INK); t.fill(t.at('nose') * t.edge(np.maximum(np.abs(x) - .006, np.abs(y - (.505 + UP)) - .020)), INK)
    for nm, zz in (('brow', .4),):
        for e in (-.36, -.31, -.12, -.07): t.fill(t.at('browL') * t.edge(np.hypot(x - e - .02, y - (1.125 + UP - (e + .215) * -.28 * -1)) - .008), INK)


# ---- moves
SW = [(['antL', 'tipL'], 3.4, .16, .9), (['antR', 'tipR'], 3.1, .16, .9), (['tongue1', 'tongue2'], 2.6, .2, .8), (['disc', 'disc1'], 2.2, .15, 1.), (['slider'], 3., .15, 1.), (['hitch'], 2.4, .25, .7)]
GONE = .02


def jaw(p, a): p.rot('upper', -a); p.rot('slider', a)                                                                                                 # noqa: E704 degrees open


def stow(p, k, wide=1.): p.size('brush', max(GONE, k) * (1 - .25 * (1 - wide)), max(GONE, k), max(GONE, k)); p.move('brush', y=-.04 * (1 - k))                                                                     # noqa: E302,E704


def look_(p, x, y, x2=None, y2=None): p.rot('eyeL', y, x); p.rot('eyeR', y if y2 is None else y2, x if x2 is None else x2)          # noqa: E302,E704


def brows(p, k, up=0.): p.rot('browL', 0, 0, -16 * k); p.rot('browR', 0, 0, 16 * k); p.move('browL', y=.05 * up - .02 * max(k, 0)); p.move('browR', y=.05 * up - .02 * max(k, 0))                                                    # noqa: E302,E704


def idle(p, t, u):                                                                                                                # chatters to itself, the eyes wander off alone
    c = max(0, wave(u, 6)) * (bump(u, .08, .45) + bump(u, .60, .85)); stow(p, 0); p.squash('body', 1 + .018 * wave(u, 1)); jaw(p, 5 + 15 * c); p.rot('head', 2 * wave(u, 1, .1), 10 * wave(u, 1), 5 * wave(u, 1, .25)); look_(p, 16 * wave(u, 1, .3), 10 * wave(u, 2), -14 * wave(u, 1, .1), 8 * wave(u, 1, .6)); brows(p, .25 * wave(u, 1), .4 * bump(u, .5, .7)); p.rot('tongue', -3 * c); p.rot('tongue2', 8 * wave(u, 2)); p.rot('antL', 0, 0, 5 * wave(u, 2)); p.rot('antR', 0, 0, 5 * wave(u, 2, .3))


f.clip('idle', 2.4, loop=True, fn=idle, follow=SW)


def feet(p, u, L_=.96, lift=.10):
    for k, h in (('FL', 0.), ('BR', .06), ('FR', .5), ('BL', .56)): z, y, on = stride(u, L_, lift, .5, h); p.move('foot' + k, z=z * .8, y=y); p.rot('foot' + k, 0 if on else -18)


def move(p, t, u):                                                                                                                # scuttles, the hood claps along
    stow(p, 0); feet(p, u); b = abs(np.sin(TAU * u)); p.move('body', y=.05 * b); p.rot('body', 4 + 3 * wave(u, 2), 3 * wave(u, 1), 6 * wave(u, 1, .1)); p.rot('head', -4, 0, -4 * wave(u, 1, .1)); jaw(p, 4 + 16 * max(0, wave(u, 2, .1))); brows(p, .5); look_(p, 6 * wave(u, 1), -4, 6 * wave(u, 1, .3)); p.rot('tongue1', 12 * wave(u, 2)); p.rot('tongue2', 16 * wave(u, 2, .2))


f.clip('move', .32, loop=True, fn=move, events=[(0., 'step'), (.16, 'step')], follow=[])


def gape(p, k, b=0., t=0.):                                                                                                       # sits up on its hind legs, open like a piano
    stow(p, 0); p.rot('body', -24 * k); p.move('body', y=.12 * k, z=-.06 * k); p.rot('head', -2 * k, 0, 2 * b * np.sin(t * 55)); jaw(p, 5 + 86 * k + 3 * b * np.sin(t * 60)); brows(p, 1.3 * k); look_(p, 0, 26 * k); p.size('eyeL', 1 + .10 * k); p.size('eyeR', 1 + .18 * k); p.rot('tongue', -10 * k); p.rot('tongue1', 62 * k, 0, 8 * b * np.sin(t * 40)); p.rot('tongue2', 14 * k); p.size('tongue', 1 + .35 * k, 1, 1 + .45 * k)
    for e, s in (('FL', -1), ('FR', 1)): p.move('foot' + e, y=.20 * k, z=.06 * k, x=.05 * s * k); p.rot('foot' + e, -40 * k)


def tell_bite(p, t, u): k = key(t, (0, 0), (.12, -.08, 'out'), (.42, 1, 'back'), (.65, 1)); b = ramp(t, .38, .48) * (1 - ramp(t, .56, .65)); gape(p, k, b, t)                                                       # noqa: E302,E704


f.clip('tell_bite', .65, fn=tell_bite, events=dict(open=.3), follow=SW)


def do_bite(p, t, u):                                                                                                             # the game throws it forward; the hood comes down like a trap
    k = key(t, (0, 1), (.16, .92), (.22, 0, 'in')); s = bump(t, .18, .46); e = ramp(t, .5, .8); gape(p, k * (1 - 0), 0, t); jaw(p, -5 * bump(t, .2, .4)); p.rot('body', 26 * k * ramp(t, 0, .12) + 12 * s); p.move('body', y=.05 * k - .05 * s, z=.10 * s); p.squash('body', 1 + .10 * k * ramp(t, 0, .1) - .14 * bump(t, .21, .38)); brows(p, 1.3 * (1 - k) * (1 - e)); p.size('tongue', 1, 1, 1 - .5 * (1 - k) * (1 - e)); look_(p, 0, 8 * s)
    for n in LEGS: p.move('foot' + n, y=.09 * bump(t, 0, .24))


f.clip('do_bite', .8, fn=do_bite, events=dict(strike=.22), follow=SW)


def fan(p, k, b=0., t=0.):                                                                                                        # crouches, the brushes stand up in the open mouth
    p.move('body', y=-.05 * k, z=-.05 * k); p.rot('body', -8 * k); jaw(p, 5 + 62 * k); stow(p, k, k); p.rot('brush', 0, 0, 3 * b * np.sin(t * 60)); brows(p, 1. * k); look_(p, 10 * k, 16 * k, -10 * k); p.rot('head', 2 * b * np.sin(t * 47)); p.rot('tongue1', 26 * k); p.rot('tongue2', 24 * k); p.size('eyeR', 1 + .12 * k)


def tell_spray(p, t, u): k = key(t, (0, 0), (.42, 1, 'back'), (.70, 1)); b = ramp(t, .4, .5) * (1 - ramp(t, .6, .7)); fan(p, max(k, 0), b, t)                                                                          # noqa: E302,E704


f.clip('tell_spray', .7, fn=tell_spray, events=dict(open=.25), follow=SW)


def do_spray(p, t, u):
    k = key(t, (0, 1), (.08, 1.06), (.14, .9), (.75, 0)); s = key(t, (.05, 0), (.12, 1, 'out'), (.5, 0)); fan(p, k); p.size('brush', max(.02, 1 - ramp(t, .08, .13)) if t < .13 else .02); p.move('brush', y=.18 * ramp(t, .06, .12), z=.30 * ramp(t, .06, .12)); p.rot('body', 12 * s); p.move('body', z=.06 * s); p.rot('head', -8 * s, 0, 3 * np.sin(t * 60) * s); p.rot('tongue1', -50 * s); p.rot('tongue2', -30 * s)


f.clip('do_spray', .8, fn=do_spray, events=dict(fire=.10), follow=SW)


def spawn(p, t, u):                                                                                                               # comes down the chute, lands, opens one slit, then says ah
    y = key(t, (0, 1.5), (.24, 0, 'in'), (.34, .12, 'out'), (.44, 0, 'in')); q = bump(t, .23, .36) + .5 * bump(t, .43, .56); stow(p, 0); p.move('root', y=y); p.squash('body', 1 - .24 * q); p.rot('body', 14 * bump(t, 0, .26), 0, 7 * bump(t, .25, .45)); a = key(t, (0, 0), (.52, 0), (.62, 14), (.78, 10), (.92, 62, 'back'), (1.2, 5)); jaw(p, a); look_(p, 24 * bump(t, .55, .85), 0); brows(p, .8 * bump(t, .5, 1.2), 1.4 * bump(t, .55, .9)); p.rot('tongue1', -40 * bump(t, .8, 1.15)); p.size('tongue', 1, 1, key(t, (0, .45), (.8, .45), (.95, 1.)))


f.clip('spawn', 1.2, fn=spawn, events=dict(land=.24, open=.86), follow=SW, floor=None)


def hurt(p, t, u): k = bump(u, -.3, 1.); stow(p, 0); p.rot('body', -10 * k, 0, 8 * k); p.rot('head', -6 * k, 12 * k); jaw(p, 5 + 34 * k); brows(p, -1.2 * k, 1. * k); look_(p, 26 * k, 16 * k, -26 * k); p.rot('antL', 0, 0, 34 * k); p.rot('antR', 0, 0, -34 * k); p.rot('tongue1', -30 * k)                               # noqa: E302,E704


f.clip('hurt', .3, fn=hurt, follow=SW)


def stun(p, t, u):                                                                                                                # legs in the air is for beetles; this one lies flat with its mouth open
    c, s = np.cos(TAU * u), np.sin(TAU * u); stow(p, 0); p.move('body', y=-.12); p.rot('body', 4 * c, 0, 6 * s); p.rot('head', 3 * c, 6 * s, 3 * s); jaw(p, 42 + 9 * c); brows(p, -1.1, .5); look_(p, 26 * c, 26 * s, 26 * s, -26 * c); p.rot('tongue', 12); p.rot('tongue1', 20 + 5 * s, 10 * s); p.rot('tongue2', 10); p.size('tongue', 1, 1, 1.25); p.rot('antL', 20, 0, 34 + 10 * s); p.rot('antR', 20, 0, -34 + 10 * c)
    for n, (x, z) in LEGS.items(): p.move('foot' + n, x=.12 * np.sign(x), z=.06 * np.sign(z))


f.clip('stun', 1.6, loop=True, fn=stun, follow=SW)


def taunt(p, t, u):                                                                                                               # listens to your heart, does not like it, sticks its tongue out
    k = key(t, (0, 0), (.22, 1, 'back'), (.62, 1), (.80, 0)); z = key(t, (.62, 0), (.82, 1, 'back'), (1.12, 1), (1.4, 0)); stow(p, 0); p.rot('body', 0, 12 * k, -10 * k - 6 * z); p.rot('head', -6 * z, 14 * k, 6 * k); jaw(p, 5 - 5 * k + 30 * z); p.rot('disc', -70 * k, -40 * k, 20 * k); p.rot('antL', 0, 0, 20 * k * np.sin(t * 30)); p.rot('antR', 0, 0, 20 * k * np.sin(t * 30 + 1)); look_(p, 22 * k, 10 * k, 22 * k); brows(p, -.8 * k + .8 * z, .8 * k); p.size('tongue', 1 + .15 * z, 1, 1 + .55 * z); p.rot('tongue1', -20 * z + 26 * z * np.sin(t * 34)); p.rot('tongue2', -10 * z + 30 * z * np.sin(t * 34 - .8))


f.clip('taunt', 1.4, fn=taunt, events=dict(open=.72), follow=SW)


def die(p, t, u):                                                                                                                 # coughs up everything it carries, folds flat
    a = key(t, (0, 0), (.16, 1, 'out'), (.44, .6)); b = key(t, (.42, 0), (.86, 1, 'in'), (.96, .92, 'out'), (1.06, 1, 'in')); n = np.sin(t * 55) * bump(t, .05, .5); stow(p, bump(t, .02, .52) * 1.1); p.rot('body', -16 * a + 14 * b, 0, 5 * n); p.move('body', y=.08 * a - .17 * b); p.rot('head', -6 * a, 0, 4 * n); jaw(p, 5 + 60 * a + 98 * b); brows(p, -1.2, .8 * a); look_(p, 20 * a, 20 * a - 30 * b, -20 * a, 20 * a - 30 * b); p.rot('tongue', 10 * b); p.rot('tongue1', -30 * a + 32 * b); p.rot('tongue2', 14 * b); p.size('tongue', 1, 1, 1 + .4 * b); p.rot('antL', 0, 0, 40 * b); p.rot('antR', 0, 0, -30 * b)
    for m, (x, z) in LEGS.items(): p.move('foot' + m, x=.20 * np.sign(x) * b, z=.12 * np.sign(z) * b); p.rot('foot' + m, 0, 0, -50 * np.sign(x) * b)


f.clip('die', 1.3, fn=die, events=dict(land=.86), follow=SW)

f.hit('upper', 'box', (.98, .60, 1.12), (0, .16, .36)); f.hit('head', 'box', (1.02, .40, 1.16), (0, -.04, .08)); f.hit('tongue1', 'box', (.32, .22, .56), (0, -.02, .0), 'weak'); f.hit('eyeL', 'sphere', .19); f.hit('eyeR', 'sphere', .17); f.hit('body', 'box', (.80, .30, .84), (0, -.16, .06)); f.hit('tipL', 'sphere', .22, (.02, .10, .06)); f.hit('tipR', 'sphere', .22, (-.02, .10, .06))
f.point('mouth', 'head', (0, .46, .56), model=True); f.point('hitch', 'hitch', (0, .355, -.80), model=True); f.point('tongue', 'tongue2', (0, .22, .74), model=True)

if __name__ == '__main__': f.main()

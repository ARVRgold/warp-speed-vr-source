"""LEVELS: one bar of an equalizer, taken personally. Bars on a chrome pole, a hi-fi for a head, two knobs for eyes, the port is a cannon. The peak light floats above it and serves as eyebrows. Proud of: never clipping. The game colors it, so its paint is white. Hit: the bars jump out of line."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))                                                    # noqa: E401,E702
from _f3a import *                                                                                                                # noqa: F401,F403

f = Foe('levels', 'LEVELS', 'It goes up. It goes down. It takes you with it.', floor=3, size=2.5, radius=.46, height=2.35, tex=1024, pen=.0080, accent='#ffffff', stats=dict(hp=120, speed=1), stride=0, aim='head', aimLimit=(35, 25), outline=1.1, pitch=6)
N, H0, DH = 5, .185, .232; f.bone('root', None, (0, 0, 0)); f.bone('base', 'root', (0, 0, 0)); f.bone('col', 'root', (0, 0, 0))
for i in range(N): f.bone('b%d' % i, 'b%d' % (i - 1) if i else 'col', (0, H0 + DH * i - DH / 2, 0))
HY = H0 + DH * N - DH / 2; f.bone('head', 'b%d' % (N - 1), (0, HY, 0)); f.bone('port', 'head', (0, HY + .190, .20)); f.bone('cap', 'port', (0, HY + .190, .30))
for s, S_ in ((-1, 'L'), (1, 'R')): f.bone('brow' + S_, 'head', (s * .200, HY + .755, .03))

# ---- floor plate, pole, bars
f.add('plate', merge(rounded((.96, .044, .74), .018, (0, 0, 0), (0, .022, 0)), *[turned([(0, 0), (.030, 0), (.030, .014), (.020, .024), (0, .024)], 8).at((sx * .420, .042, sz * .310)) for sx in (-1, 1) for sz in (-1, 1)]), 'chrome', 'base', line=1., contact=.7)
f.add('pole', pipe([(0, .02, 0), (0, .6, 0), (0, HY + .05, 0)], [.115] * 3, 10, 6, cap='flat'), 'pole', Chain(['col'] + ['b%d' % i for i in range(N)], (0, HY, 0), .3), line=.7, contact=.5)
for i in range(N):
    y = H0 + DH * i; w = (.70, .64, .60, .60, .64)[i]
    f.add('bar%d' % i, merge(rounded((w, .176, .500), .034, (0, 0, 0), (0, y, 0)), *[rounded((w * .27, .092, .030), .012, (0, 0, 0), (q * w * .295, y, .252)).zoned('led') for q in (-1, 0, 1)]), 'frame', 'b%d' % i, line=1., contact=.7)
    f.add('knuckle%d' % i, merge(*[turned([(0, 0), (.040, 0), (.046, .018), (.030, .030), (0, .030)], 8).at((s * w / 2, y, 0), (0, 0, -90 * s)) for s in (-1, 1)]), 'chrome', 'b%d' % i, line=.7, contact=.4)
# ---- the head: a hi-fi
S = Sculpt(res=.0125, zone='frame', bone='head'); C = V3(0, HY + .310, 0); S.add(box(tuple(C), (.400, .290, .270), .055)); S.cut(extrude(tuple(C + V3(0, .0, .275)), [(-.345, -.235), (.345, -.235), (.345, .235), (-.345, .235)], .020, .02), .006, 'panel'); S.add(torus((0, HY + .190, .262), .150, .030, (90, 0, 0)), .012, 'chromish')
S.cut(cyl((0, HY + .190, .29), .118, .24, 0, (90, 0, 0)), .004, 'hole')
f.sculpt('head', S, tris=1050, weights='head')
f.add('port', turned([(0, .02), (.080, .02), (.084, .165), (.108, .175), (.116, .150), (.116, -.06), (.100, -.10), (0, -.10)], 18, zones=['heart', 'hole', 'chrome', 'chrome', 'chrome', 'chrome', 'chrome']).at((0, HY + .190, .160), (90, 0, 0)), 'chrome', 'port', line=1., contact=.3)
f.add('handles', merge(*[pipe([(s * .385, HY + .13, .06), (s * .490, HY + .13, .06), (s * .505, HY + .16, .06), (s * .505, HY + .46, .06), (s * .490, HY + .49, .06), (s * .385, HY + .49, .06)], .028, 7, 9, cap='flat') for s in (-1, 1)]), 'chrome', 'head', line=.9, contact=.6)
f.add('feet', merge(*[turned([(0, 0), (.044, 0), (.050, .012), (.050, .040), (0, .040)], 8).at((x, HY + .590, z)) for x in (-.30, .30) for z in (-.17, .17)]), 'pole', 'head', line=.7, contact=.5)
for s, n in ((-1, 'L'), (1, 'R')):                                                                                              # knobs: the pointer is the pupil
    f.eye('eye' + n, (s * .205, HY + .438, .235), .122, 'head', deg=(0, 0, 0), flat=.55, white='#ffffff', iris='#e8e2ff', pupil=.40, irisr=.94, both=False, glow=.45, dens=1.3, n=16, lid='#cfc6f2', lidopen=34, lidtilt=-s * 0 + 0); f.get('eye' + n).contact = 0
    f.add('rim' + n, turned([(.126, .0), (.146, .0), (.150, .040), (.136, .062), (.119, .054), (.117, .010)], 18).at((s * .205, HY + .438, .245), (90, 0, 0)), 'chrome', 'head', line=.9, contact=.4)
    f.add('brow' + n, merge(rounded((.375, .120, .300), .034, (0, 0, 0), (s * .200, HY + .755, .06)), *[rounded((.092, .062, .024), .010, (0, 0, 0), (s * .200 + q * .110, HY + .755, .210)).zoned('led') for q in (-1, 0, 1)]), 'frame', 'brow' + n, line=1., contact=.3)

f.coat('frame', '#f1edff', shade='#7f74b4', hi='#ffffff', shine=.5, dots=.8, scuff=0, grime=0, ao=.8); f.coat('panel', '#37305c', shade='#1d1838', hi='#7a70b0', shine=.5, light=.3, scuff=0, grime=0, ao=.5); f.coat('chromish', '#ffffff', shade='#8a80ba', shine=.6, scuff=0, grime=0); f.coat('chrome', '#e4e0f8', shine=.6, dots=0, solid=0, light=0, scuff=0, grime=0); f.coat('pole', '#4a4270', shade='#262040', hi='#a69cd8', shine=.5, scuff=0, grime=0)
f.coat('led', '#ffffff', shade='#e4dcff', glow=1., ao=0, crease=0, light=0, scuff=0, grime=0, dots=.3); f.coat('hole', '#1a1430', shade='#0c0818', light=0, crease=0, scuff=0, grime=0); f.coat('heart', '#ffffff', shade='#efe8ff', glow=1., ao=0, crease=0, light=0, scuff=0, grime=0)
for w in 'LR': f.coat('lid' + w, '#cfc6f2', shade='#7f74b4', shine=.4, scuff=0, grime=0)


@f.over
def drawings(t):
    chrome(t, t.at('chrome', 'chromish'), sky='#ffffff', mid='#cfcae6', horizon='#1d1838', ground='#a8a0cc', deep='#4a4270'); x, y, z = t.P.T
    l = t.at('led'); t.fill(l * t.line(np.mod(x + .5, .0165) - .008, .0011) * (z > .22), '#cfc4f4')
    p = t.at('panel'); [t.stroke([(s * .205 + .185 * np.sin(a), HY + .438 + .185 * np.cos(a), .26), (s * .205 + .205 * np.sin(a), HY + .438 + .205 * np.cos(a), .26)], .0045, '#ffffff', on='panel', depth=6, taper=(0, 0)) for s in (-1, 1) for a in np.radians(np.arange(-130, 131, 26))]
    for s in (-1, 1): [t.fill(p * t.edge(np.maximum(np.abs(x - s * .285) - .030, np.abs(y - (HY + .115 + .034 * i)) - .009)), '#ffffff' if i < 3 else '#8a80ba') for i in range(4)]
    h = t.at('head') * t.at('frame'); [t.fill(h * t.line(z + q, .0055) * (np.abs(x) < .24) * (t.N[:, 1] > .8), INK) for q in (-.14, -.07, 0, .07, .14)]; b = t.at('chrome') * t.at('plate'); t.fill(b * t.line(np.maximum(np.abs(x) - .400, np.abs(z) - .290), .006), INK)
    for s, n in ((-1, 'L'), (1, 'R')): c = V3(s * .205, HY + .438, 0); e = t.at('eye' + n); t.fill(e * t.edge(np.maximum(np.abs(x - c[0]) - .018, np.abs(y - c[1] - .055) - .055)), '#120c26'); r = np.hypot(x - c[0], y - c[1]); t.fill(e * t.line(r - .104, .003), '#120c26')


# ---- moves: a pile of bars with a beat
FULL = 0.
SW = [(['browL', 'browR'], 3.4, .24, .9)]


def bars(p, h=0., lean=0., sway=0., tw=0., off=None):
    """h: every gap wider or tighter (m); lean, sway, tw: degrees over the whole pile; off(i) -> (x, y, z) of a bar alone."""
    for i in range(N):
        b = 'b%d' % i; p.rot(b, lean / N, tw / N, sway / N); p.move(b, y=h)
        if off: d = V3(*off(i)); p.move(b, *d); n = 'b%d' % (i + 1) if i < N - 1 else 'head'; p.move(n, *(-d * (1, 1, 1)))
    p.move('head', y=h); return p


def brows(p, y=0., a=0., d=0.): p.move('browL', y=y + d); p.move('browR', y=y - d); p.rot('browL', 0, 0, -a); p.rot('browR', 0, 0, a); return p                                # noqa: E302,E704
def lids(p, a, b=None): p.rot('lidL', a); p.rot('lidR', a if b is None else b); return p                                         # noqa: E302,E704
def knobs(p, a, b=None): p.rot('eyeL', 0, 0, a); p.rot('eyeR', 0, 0, -a if b is None else b); return p                           # noqa: E302,E704


def up(p, t, u, k=1.): b = abs(np.sin(TAU * u)); bars(p, .012 * k * (b - .5), 4 * wave(u, 2, .1) * k, 5 * wave(u) * k, 6 * wave(u, 1, .2) * k, lambda i: (.030 * k * wave(u, 1, .16 * i), 0, 0)); p.rot('head', 5 * wave(u, 2, .35) * k, 0, -7 * wave(u) * k); brows(p, .050 * k * b - .015, 14); knobs(p, 24 * wave(u)); p.move('port', z=.020 * k * wave(u, 2, .2)); lids(p, 10)                                 # noqa: E302,E704


f.clip('idle', 1.6, loop=True, fn=lambda p, t, u: up(p, t, u, .5), follow=SW); f.clip('move', 1.0, loop=True, fn=up, follow=SW); f.clip('up', 1.0, loop=True, fn=up, follow=SW)
UNDER = -(HY + .640)


def sunk(p, k, sq=0.): p.move('col', y=UNDER * k); bars(p, -.050 * sq); return p                                                 # noqa: E302,E704


f.clip('down', 1.0, loop=True, fn=lambda p, t, u: (sunk(p, 1.), brows(p, -.018 + .010 * wave(u), 0), lids(p, 60)), floor=None)


def rise(p, t, u):                                                                                                             # out of the floor like a fist
    k = key(t, (0, 1), (.05, 1.02), (.17, -.075, 'out'), (.28, .030), (.38, 0)); p.move('col', y=UNDER * k); bars(p, .050 * bump(t, .08, .26) - .040 * bump(t, .22, .44), -10 * bump(t, .12, .5)); p.rot('head', -16 * bump(t, .10, .40)); brows(p, key(t, (0, -.018), (.10, -.10), (.24, .22, 'out'), (.40, -.05, 'in'), (.50, -.015)), 14 * ramp(t, .2, .5)); lids(p, key(t, (0, 60), (.16, 60), (.26, 0), (.6, 5))); knobs(p, 360 * key(t, (.05, 1), (.5, 0, 'out'))); p.size('base', 1 + .06 * bump(t, .08, .3), 1, 1 + .06 * bump(t, .08, .3))


f.clip('rise', .60, fn=rise, events=[(.08, 'open'), (.14, 'strike')], floor=None); f.clip('spawn', .80, fn=lambda p, t, u: rise(p, max(t - .20, 0), 0), events=[(.28, 'open'), (.34, 'strike')], floor=None)


def sink(p, t, u): k = key(t, (0, 0), (.16, -.02), (.50, 1, 'in'), (.56, .985), (.62, 1)); sq = key(t, (0, 0), (.14, .8, 'out'), (.5, .2)); p.move('col', y=UNDER * k); bars(p, -.050 * sq, 0, 0, 30 * bump(t, .1, .6)); lids(p, key(t, (0, 5), (.20, 60))); brows(p, -.015 + .06 * bump(t, .02, .3) * 1. - .003, 14 * (1 - ramp(t, .1, .5)))                         # noqa: E302,E704


f.clip('sink', .62, fn=sink, events=[(.50, 'clack')], floor=None)


def hurt(p, t, u): k = hit(u); bars(p, .010 * k, -14 * k, 0, 0, lambda i: (.085 * k * (1 if i % 2 else -1), 0, 0)); p.rot('head', -12 * k, 0, 10 * k); brows(p, .10 * k, -18 * k); knobs(p, 70 * k); lids(p, 20 * k)                                # noqa: E302,E704


f.clip('hurt', .25, fn=hurt)


def stun(p, t, u): bars(p, .008 * wave(u, 3), 10 * wave(u, 1, .25), 12 * wave(u), 0, lambda i: (.110 * wave(u, 1, .28 * i), 0, .05 * wave(u, 2, .3 * i))); p.rot('head', 8, 0, 14 * wave(u, 1, .2)); knobs(p, 360 * u, 360 * u); lids(p, 0, 26); brows(p, .06 * wave(u, 2), -22, .04 * wave(u))                      # noqa: E302,E704


f.clip('stun', 1.4, loop=True, fn=stun)


def taunt(p, t, u): k = bump(t, 0, 1.2) ** .5; b = abs(np.sin(t * TAU * 1.66)); bars(p, (.045 * b - .030) * k, 0, 0, 34 * np.sin(t * TAU * 1.66) * k, lambda i: (.05 * np.sin(t * 10.4 + i) * k, 0, 0)); p.rot('head', 0, -30 * np.sin(t * TAU * 1.66) * k, 8 * np.sin(t * TAU * 1.66) * k); brows(p, (.20 * b) * k - .015 * (1 - k), 14); knobs(p, 90 * np.sin(t * TAU * 1.66) * k); lids(p, 10)                       # noqa: E302,E704


f.clip('taunt', 1.2, fn=taunt)


# shoot: the bars press together like a spring, the port comes out; three kicks
def load(p, k, s=0.): bars(p, -.046 * k, -16 * k, 0, 1.5 * s); p.rot('head', 20 * k); p.move('head', y=.02 * k, z=-.05 * k); p.move('port', z=.150 * k + .006 * s); p.size('port', 1 + .16 * k); brows(p, -.015 - .075 * k, 14 + 14 * k); p.move('browL', z=.05 * k); p.move('browR', z=.05 * k); lids(p, 10 + 6 * k); return p                     # noqa: E302,E704


def tell_shoot(p, t, u): k = pose3(t, .42, .75); load(p, k, tremble(t, .42, .50, .75, 13)); knobs(p, 200 * t * t)               # noqa: E302,E704


def do_shoot(p, t, u): k = key(t, (0, 1), (.66, 1), (.95, 0)); q = sum(key(t, (a - .05, 0), (a, 1, 'in'), (a + .20, 0, 'out')) for a in (.10, .35, .60)); load(p, k); bars(p, .040 * q, -7 * q); p.rot('head', -16 * q); p.move('port', z=-.150 * q); p.size('port', 1 + .22 * q, 1 + .22 * q, 1); brows(p, .11 * q, -10 * q); knobs(p, 112.5 * (1 - u) + 40 * q)                     # noqa: E302,E704


f.clip('tell_shoot', .75, fn=tell_shoot); f.clip('do_shoot', .95, fn=do_shoot, events=[(.10, 'fire'), (.35, 'fire'), (.60, 'fire')])


def die(p, t, u):                                                                                                              # the peak falls to zero: bar on bar on bar, and off the pole
    a = key(t, (.10, 0), (.50, 1, 'in')); c = key(t, (.50, 0), (.95, 1, 'out')); w = bump(t, 0, .22); S_ = (1, -1, 1, -1, 1); bars(p, .03 * w - .052 * a, -12 * w, 0, 0, lambda i: (S_[i] * .21 * c * (.5 + .2 * i), -.004 * i * c, .10 * c * (i % 3 - 1)))
    for i in range(N): p.rot('b%d' % i, 0, S_[i] * 13 * c, 0)
    p.rot('head', 26 * c, 0, -15 * c); p.move('head', z=.26 * c, y=.05 * bump(t, .5, .75) - .02 * c); p.move('port', z=-.05 * c); p.rot('port', 22 * c); lids(p, 70 * key(t, (.55, 0), (1.05, 1)), 44 * key(t, (.6, 0), (1.1, 1))); knobs(p, -300 * key(t, (0, 0), (1.1, 1, 'out')))
    y = key(t, (0, 0), (.16, .30, 'out'), (.55, .05, 'in'), (.62, .10), (.70, 0)); d = key(t, (.6, 0), (1.05, 1, 'in')); p.move('browL', y=y - .135 - 1.02 * d, x=-.34 * d, z=.10 * d); p.move('browR', y=y - .115 - 1.02 * d, x=.36 * d, z=.16 * d); p.rot('browL', 0, 0, 60 * bump(t, .6, 1.1)); p.rot('browR', 0, 0, -80 * bump(t, .6, 1.1))


f.clip('die', 1.2, fn=die, events=[(.10, 'off'), (.50, 'land'), (1.02, 'clack')])

f.hit('b1', 'box', (.68, .46, .50), (0, .116, 0), 'armor'); f.hit('b3', 'box', (.64, .46, .50), (0, .116, 0), 'armor'); f.hit('b0', 'box', (.70, .20, .50), (0, .116, 0), 'armor'); f.hit('head', 'box', (.86, .60, .54), (0, .31, 0)); f.hit('port', 'sphere', .20, (0, 0, .06), 'weak', 'open'); f.hit('browL', 'box', (.38, .14, .30), (0, 0, .03)); f.hit('browR', 'box', (.38, .14, .30), (0, 0, .03))
f.point('port', 'port', (0, HY + .190, .34), model=True); f.point('mouth', 'port', (0, HY + .190, .34), model=True)

if __name__ == '__main__': f.main()

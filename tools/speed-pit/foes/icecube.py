"""ICE CUBE: a prawn that was put on ice and never told why. It still has its legs, its feelers and its opinions; the rest is freezer. Shivers, scuttles, and goes down on its bottom like a curling stone. Hit: it rings, and a corner chips off its dignity."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))                                   # noqa: E401,E702
from foekit import *                                                                                                              # noqa: F401,F403
from foes._f2a import *                                                                                                           # noqa: F401,F403
import numpy as np

f = Foe('icecube', 'ICE CUBE', 'Best before: long ago.', floor=2, size=.4, radius=.17, height=.42, tex=512, pen=.0030, accent='#ff5a1f', stats=dict(hp=14, speed=2.4), stride=.56, aim='head', aimLimit=(40, 20), outline=.45, pitch=5.5)
CY = .238; f.bone('root', None, (0, 0, 0)); f.bone('head', 'root', (0, .118, 0)); f.bone('jaw', 'head', (0, .170, .10)); f.bone('tail', 'head', (.082, .345, -.070)); f.bone('tail1', 'tail', (.140, .392, -.085))
for s, S_ in ((-1, 'L'), (1, 'R')):
    f.bone('stalk' + S_, 'head', (s * .058, .335, .072)); f.bone('feel' + S_, 'head', (s * .012, .350, .046)); f.bone('feeb' + S_, 'feel' + S_, (s * .055, .478, .060)); f.bone('feec' + S_, 'feeb' + S_, (s * .160, .486, .072))
    f.bone('leg' + S_, 'head', (s * .056, .128, .0)); f.bone('shin' + S_, 'leg' + S_, (s * .072, .070, .034)); f.bone('foot' + S_, 'shin' + S_, (s * .066, .0, .0))
    f.bone('arm' + S_, 'head', (s * .118, .188, .070)); f.bone('fore' + S_, 'arm' + S_, (s * .168, .128, .105)); f.bone('claw' + S_, 'fore' + S_, (s * .146, .063, .150))

# ---- the cube: straight from the tray, wider on top, a bite of it missing, a mouth cracked open
S = Sculpt(res=.0058, zone='ice', bone='head')
S.add(extrude((0, CY, 0), [(-.108, -.118), (.108, -.118), (.138, .118), (-.138, .118)], .122, .022))
S.cut(ell((-.150, .350, .125), (.055, .050, .055)), .004).cut(ell((.140, .130, .130), (.040, .042, .040)), .004).cut(ell((.0, .372, -.01), (.085, .026, .075)), .008)
S.cut(tube([(-.096, .228, .126), (-.047, .203, .132), (.01, .207, .132), (.062, .199, .132), (.100, .232, .124)], [.010, .028, .032, .029, .010], 14), .004, 'maw'); S.disp(lambda P: .004 * (noise(P, 16, 2, 4) - .5))
f.sculpt('cube', S, tris=640, weights='head', dens=1.25)
f.add('teethT', teeth([(-.080, .242, .112), (0, .237, .124), (.084, .243, .112)], 6, [.024, .030, .026, .030, .024, .026], (0, -1, .05), .0145, jitter=.12, k=4, shrink=0, seed=2), 'tooth', 'head', line=.7, contact=0)
f.add('teethB', teeth([(-.070, .190, .112), (0, .178, .124), (.072, .188, .112)], 5, [.022, .026, .022, .026, .022], (0, 1, .05), .0145, jitter=.12, k=4, shrink=0, seed=5), 'tooth', 'jaw', line=.7, contact=0)

# ---- the part of the prawn that got out: eyes on stalks, feelers, tail, legs
for s, S_, r, y in ((-1, 'L', .046, .395), (1, 'R', .038, .388)):
    f.add('stalk' + S_, pipe([(s * .050, .325, .066), (s * .058, .350, .076), (s * .066, y - .01, .082)], [.020, .015, .013], 6, 3), 'shell', 'stalk' + S_, line=.8, contact=.6)
    f.eye('eye' + S_, (s * .068, y, .090), r, 'stalk' + S_, deg=(-4, s * 9, 0), flat=.85, iris='#ff7a1f', pupil=.40, irisr=.62, lid='#8f9cf0', lidopen=24, lidtilt=22 * s, both=False, n=10, dens=1.5, glow=.25)
clean_eyes(f); fat_lids(f, 1.03)
f.add('feelL', pipe([(-.012, .345, .046), (-.018, .400, .048), (-.032, .448, .054), (-.070, .486, .062), (-.125, .496, .070), (-.180, .478, .074), (-.232, .425, .076)], [.0080, .0068, .0060, .0052, .0044, .0036, .0016], 4, 9), 'shell', Chain(['feelL', 'feebL', 'feecL'], (-.240, .41, .076), .6), line=.6, contact=0); f.mirror('feelL')
f.add('legL', pipe([(-.054, .140, -.002), (-.060, .110, .018), (-.072, .070, .034), (-.069, .035, .018), (-.066, .002, .000)], [.0150, .0135, .0125, .0095, .0035], 6, 8), 'shell', Chain(['legL', 'shinL'], (-.066, 0, 0), .4), line=.8, contact=.5); f.mirror('legL')
f.add('armL', pipe([(-.108, .192, .068), (-.146, .161, .080), (-.168, .128, .105), (-.160, .093, .132), (-.146, .061, .152)], [.0125, .0115, .0110, .0105, .0030], 6, 8), 'shell', Chain(['armL', 'foreL'], (-.146, .061, .152), .4), line=.8, contact=0); f.mirror('armL')
f.add('tail', pipe([(.064, .320, -.060), (.090, .352, -.072), (.140, .392, -.085), (.160, .405, -.090)], [.036, .033, .024, .017], 7, 5, flat=.8), 'shell', Chain(['tail', 'tail1'], (.175, .415, -.095), .5), line=.8, contact=.6)
leaf = lambda d, L, w: sheet(lambda u, v: np.stack([.154 + np.sin(np.radians(d + (u - .5) * w * np.sin(np.pi * np.clip(v * .8 + .12, 0, 1)))) * L * v, .402 + np.cos(np.radians(d + (u - .5) * w * np.sin(np.pi * np.clip(v * .8 + .12, 0, 1)))) * L * v, -.096 + .012 * np.cos((u - .5) * 3) - .02 * v * v + d * -.0001], 1), 2, 4, .006)              # noqa: E731
f.add('fan', merge(leaf(-14, .104, 60), leaf(48, .114, 56), leaf(108, .098, 60)), 'fan', 'tail1', line=.8, contact=.3)

# ---- colors
f.coat('ice', '#8fe4ff', shade='#4a9fe6', hi='#ffffff', shine=.95, light=.9, dots=.5, glow=.16, grime=0, scuff=0, crease=.3); f.coat('maw', '#1c3f7a', shade='#0c1c44', light=0, grime=0, scuff=0, glow=.05); f.coat('tooth', '#ffffff', shade='#9ab0e8', shine=.5, light=.3, grime=0, scuff=0, glow=.3)
f.coat('shell', '#ff7a3a', shade='#c02a2a', hi='#ffe0b0', shine=.75, light=.8, dots=.8, grime=0, scuff=0); f.coat('fan', '#ff6a3a', shade='#b01a34', hi='#ffd0a0', shine=.6, light=.6, dots=.5, grime=0, scuff=0)
for z in ('lidL', 'lidR'): f.coat(z, '#a8b4ff', shade='#5a5ac8', hi='#ffffff', shine=.6, light=.5, ao=.3, crease=0, scuff=0, grime=0)


def inside(t):
    """The prawn in the ice, seen through whatever side you look at: a curled body in the (z, y) plane, wider in the middle."""
    x, y, z = t.P.T; return x, y - CY, z


@f.under
def frozen(t):
    x, y, z = inside(t); i = t.at('ice'); n = t.noise(22, 3, 3) - .5; side = np.abs(t.N[:, 0]); back = t.N[:, 2] < -.5; top = t.N[:, 1] > .6
    t.fill(i * ss(.03, .10, -y + .10 * n) * .55, '#5cc4f8'); a = np.arctan2(y + .012, z - .005); r = np.hypot(y + .012, z - .005); u = np.mod(a - .9, TAU) / TAU                                                       # u runs along the curled body
    w = .036 * ss(-.02, .22, u) * ss(1.02, .55, u) + .010; b = i * (side > .55) * (u < .84) * t.edge(np.abs(r - .066) - w - .006 * np.sin(u * 44)); t.fill(b, '#ff9a6e'); t.fill(b * (np.mod(u * 8.5, 1) < .30) * .85, '#ffd9b8'); t.fill(b * t.edge(.010 - np.abs(np.abs(r - .066) - w)) * .0, '#c02a2a')
    k = i * back * t.edge(np.abs(x) - .060 * np.sqrt(np.clip(1 - (y / .100) ** 2, 0, 1))); t.fill(k, '#ff9a6e'); t.fill(k * (np.mod(y * 26 + 6 * x * x * 26, 1) < .30) * .85, '#ffd9b8')
    fr = i * (t.N[:, 2] > .5) * (y > -.115); w = np.interp(y, [-.115, -.060, .0, .045, .085, .112], [.030, .058, .076, .084, .070, .040]); h = fr * t.edge(np.abs(x) - w); t.fill(h, '#ffa27a'); t.fill(h * (np.mod((y + 5 * x * x) * 27 + .1, 1) < .27) * (y < -.055), '#ffe2c8')                       # and its front: shell and rostrum right behind the pane
    t.fill(h * t.edge(np.abs(x) - .016 * ss(.0, .10, y)) * (y > 0), '#ff6a3a'); t.fill(h * t.edge(np.abs(np.abs(x) - w + .010) - .0035), '#ff7a4a')
    t.fill(i * ss(.60, .64, t.noise(18, 3, 11)) * (.75 - .55 * h), '#e4fbff'); v = np.abs(t.noise(13, 2, 15) - .5); t.fill(i * t.edge(v * .055 - .0011), '#ffffff'); t.spots(26, (.0025, .0060), '#f4ffff', on='ice', seed=9)                                      # frost, cracks, bubbles
    e = np.minimum(np.abs(np.abs(x) - (.123 + (y / .118) * .015)), np.abs(np.abs(z) - .122)); t.fill(i * t.edge(e - .006 - .010 * np.clip(n, 0, 1)) * (np.abs(np.abs(x) - .12) < .03) * (np.abs(np.abs(z) - .122) < .03) * .9, '#ffffff'); t.fill(i * t.edge(.108 - y + .012 * n) * (~top) * .8, '#ffffff')
    s = t.at('shell'); xx, yy, zz = t.P.T; t.fill(s * (np.mod(yy * 38 + 9 * np.abs(xx), 1) < .28), '#ffd9b8'); g = t.at('fan'); q = np.hypot(xx - .154, yy - .402); t.fill(g * ss(.074, .080, q), '#ffd9b8'); t.fill(g * ss(.090, .094, q), '#d8203a')


@f.over
def print_(t): sockets(t, 'shell', .8)


@f.skin('b')
def _(f): f.coat('ice', '#b4f5dc', shade='#3fae9e', hi='#ffffff', shine=.95, light=.9, dots=.5, glow=.16, grime=0, scuff=0, crease=.3); f.coat('shell', '#ff5a7a', shade='#a01a4a', hi='#ffd8d8', shine=.75, light=.8, dots=.8, grime=0, scuff=0); f.coat('fan', '#ff4a7a', shade='#90123e', hi='#ffc8d8', shine=.6, light=.6, dots=.5, grime=0, scuff=0)


# ---- rig helpers
V3 = lambda *v: np.array(v, float)                                                                                                # noqa: E731
HUG_L, HUG_R = V3(.052, .138, .156), V3(-.060, .127, .168); FEEL = [(['feelL', 'feebL', 'feecL'], 4.5, .22), (['feelR', 'feebR', 'feecR'], 4.5, .22), (['tail', 'tail1'], 4., .25)]


def stand(p, F=None, L=HUG_L, R=HUG_R):
    F = F or ((0, 0, 0), (0, 0, 0))
    for S_, s, q in (('L', -1, F[0]), ('R', 1, F[1])): p.ik('leg' + S_, 'shin' + S_, 'foot' + S_, (s * .066 + q[0], max(.0, q[1]), q[2]), (s * .3, 0, 1), flat=False)
    for S_, s, h in (('L', -1, L), ('R', 1, R)): p.ik('arm' + S_, 'fore' + S_, 'claw' + S_, p.where('head', h), (s, -.6, .2), flat=False)
    return p


jaw = lambda p, y: p.move('jaw', y=y * .5)                                                                                          # noqa: E731
chat = lambda p, t, k=1., hz=11: p.move('jaw', y=-.007 * k * (.5 + .5 * np.sin(t * TAU * hz)))                                     # noqa: E731    chattering teeth
shiver = lambda p, t, k=1., hz=15: p.move('head', x=.0040 * k * np.sin(t * TAU * hz)).rot('head', 0, 1.6 * k * np.sin(t * TAU * hz + 1), 0)                                                                        # noqa: E731
lids = lambda p, a, b=None: p.rot('lidL', a).rot('lidR', a if b is None else b)                                                    # noqa: E731
look_ = lambda p, x, y: p.rot('eyeL', -y, x).rot('eyeR', -y, x)                                                                    # noqa: E731    x to its right, y up


def idle(p, t, u):
    """Hugs itself. It does not help."""
    q = .55 + .45 * wave(u, 2); shiver(p, t, q, 15); chat(p, t, 1, 10); p.rot('head', 2, 0, 3 * wave(u)); g = float(key(u, (0, 0), (.12, 0), (.18, 1), (.40, 1), (.46, -1), (.68, -1), (.76, 0), (1, 0))); look_(p, 20 * g, 0); lids(p, 10 + 55 * bump(u, .80, .92)); [p.rot('stalk' + S_, 4 * wave(u, 1, .1), 0, 5 * wave(u, 1, .3)) for S_ in 'LR']
    for S_, s in (('L', -1), ('R', 1)): p.rot('feel' + S_, 6 * wave(u, 2, .1), 0, 6 * wave(u, 1, .2 * s))
    stand(p, None, HUG_L + (0, .008 * wave(u, 4), 0), HUG_R + (0, .008 * wave(u, 4, .5), 0))


f.clip('idle', 2., loop=True, fn=idle, follow=FEEL)


def scuttle(p, t, u):
    """High heels on tiles."""
    F = []
    for s, ph in ((-1, 0.), (1, .5)): z, y, on = stride(u, .56, .050, .34, ph); F.append((-s * .030, y, z))
    p.move('head', y=.012 * abs(wave(u, 1, .20)) - .002, x=.012 * wave(u, 1, .1)).rot('head', 9, 7 * wave(u, 1, .3), -8 * wave(u, 1, .1)); lids(p, 4); p.move('jaw', y=-.010 * (.5 + .5 * wave(u, 2))); [p.rot('feel' + S_, -26 + 8 * wave(u, 1, .1), 0, 0) for S_ in 'LR']; p.rot('tail', 0, 0, 10 * wave(u, 1, .3))
    stand(p, F, V3(-.150, .175 + .02 * wave(u), .165), V3(.150, .175 - .02 * wave(u), .165))


f.clip('move', .25, loop=True, fn=scuttle, events=[(.0, 'step'), (.125, 'step')], follow=FEEL)


def plop(p, t, u):
    """Clonk. Then the legs come out."""
    y = float(key(t, (0, .62), (.20, 0., 'in'), (.34, .09, 'out'), (.46, 0., 'in'))); e = float(key(t, (.52, 0.), (.68, 1., 'back'))); q = bump(t, .20, .30) + .6 * bump(t, .46, .55); p.move('head', y=y - .115 * (1 - e)).rot('head', -50 * ramp(t, .20, 0) + 16 * bump(t, .22, .46), 0, 34 * ramp(t, .20, 0) - 14 * bump(t, .20, .46)).squash('head', 1 - .16 * q)
    k = max(.02, min(1.1, e)); shiver(p, t, 1.3 * ramp(t, .70, .78)); chat(p, t, ramp(t, .66, .74)); lids(p, 70 * (1 - ramp(t, .56, .64)) + 10 * ramp(t, .6, .9)); [p.size('stalk' + S_, .55 + .45 * k).move('stalk' + S_, y=-.03 * (1 - k)) for S_ in 'LR']
    if e < .02: stand(p); vanish(p, 'legL', 'legR', 'armL', 'armR')
    else: stand(p, None, HUG_L * k + V3(-.17, .27, .10) * (1 - k), HUG_R * k + V3(.17, .27, .10) * (1 - k)); [p.size(b + S_, k) for b in ('leg', 'arm') for S_ in 'LR']


f.clip('spawn', 1.0, fn=plop, events=dict(land=.20), follow=FEEL)
f.clip('hurt', .22, fn=lambda p, t, u: (p.rot('head', -20 * bump(u, 0, 1), 9 * bump(u, 0, 1), 0).squash('head', 1 - .12 * bump(u, 0, .7)), lids(p, 70 * bump(u, 0, .9)), jaw(p, -.018 * bump(u, 0, 1)), stand(p, None, HUG_L + V3(-.12, .06, -.02) * bump(u, 0, 1), HUG_R + V3(.12, .06, -.02) * bump(u, 0, 1))))


def daze(p, t, u):
    p.move('head', y=-.030).rot('head', 9 * wave(u, 1, .25), 12 * wave(u, 1, .1), 11 * wave(u)); lids(p, 34, 12); p.rot('eyeL', 26 * wave(u, 2), 26 * wave(u, 2, .25)).rot('eyeR', 26 * wave(u, 2, .5), 26 * wave(u, 2, .75)); [p.rot('stalk' + S_, 12 * wave(u, 1, .3), 0, 14 * wave(u, 1, .1 * s)).rot('feel' + S_, 18, 0, -s * 24) for S_, s in (('L', 1), ('R', -1))]; jaw(p, -.016)
    stand(p, ((-.030, 0, .02), (.030, 0, -.02)), V3(-.170, .090, .06), V3(.170, .090, .06))


f.clip('stun', 1.3, loop=True, fn=daze, follow=FEEL)


def sneeze(p, t, u):
    """Ah. Ahh. CHOO."""
    a = .45 * ramp(t, 0, .18) * ramp(t, .40, .30) + ramp(t, .34, .62) * (t < .70); a = min(a, 1.) if t < .70 else 0.; c = ramp(t, .68, .74) * ramp(t, 1.15, .86); p.rot('head', -26 * a + 34 * c, 0, 0).squash('head', 1 + .10 * a - .16 * bump(t, .70, .86)).move('head', y=-.02 * c, z=-.02 * a - .05 * c); lids(p, 10 + 62 * max(a * .8, c)); jaw(p, -.014 * a - .024 * bump(t, .69, .95)); shiver(p, t, .8 * ramp(t, .95, 1.1)); [p.rot('feel' + S_, -20 * a + 40 * c) for S_ in 'LR']
    stand(p, ((0, 0, .01), (0, .02 * bump(t, .72, .86), -.03 * c)), HUG_L * (1 - a - c) + V3(-.170, .300, .06) * a + V3(-.160, .150, -.04) * c, HUG_R * (1 - a - c) + V3(.170, .300, .06) * a + V3(.160, .150, -.04) * c)


f.clip('taunt', 1.2, fn=sneeze, events=dict(sneeze=.72), follow=FEEL)


def melt(p, t, u):
    """Free at last, and gone."""
    y = float(key(t, (0, 0.), (.12, .06, 'out'), (.30, 0., 'in'))); m = ramp(t, .34, .95); d = ramp(t, .06, .26); p.move('head', y=y - .112 * d).rot('head', -8 * bump(t, .0, .3), 0, 10 * bump(t, .05, .36)); h, w = 1 - .88 * m, 1 + .62 * m; p.size('head', w, h, w)
    lids(p, 60 * bump(t, .06, .30) + 78 * ramp(t, .78, .98)); look_(p, 0, 24 * bump(t, .3, .9)); jaw(p, -.016 * bump(t, .05, .6))
    for S_, s in (('L', -1), ('R', 1)): p.size('stalk' + S_, 1 / w, 1 / h, 1 / w).move('stalk' + S_, y=.05 * m).rot('feel' + S_, 0, 0, -s * -30 * m).size('feel' + S_, 1 / w, 1 / max(h, .3), 1 / w)
    p.size('tail', 1 / w, min(1 / h, 2.6), 1 / w); fl = d; stand(p, ((-.05 * fl, .02 * fl, .10 * fl), (.05 * fl, .02 * fl, .09 * fl)), V3(-.170, .200, .10), V3(.170, .200, .10)); [p.size(b + S_, 1 - .95 * m) for b in ('leg', 'arm') for S_ in 'LR']


f.clip('die', 1.1, fn=melt, events=dict(splat=.30), floor='above', follow=FEEL)


def windup(p, t, u):
    """Runs on the spot until its feet smoke."""
    k = float(key(t, (0, 0.), (.22, 1., 'back'))); r = ramp(t, .10, .22) * ramp(t, .60, .52); a = t * TAU * 7; p.move('head', y=-.030 * k, z=-.055 * k).size('head', 1 + .10 * k, 1 - .13 * k, 1 + .05 * k).rot('head', -20 * k, 0, 2.5 * np.sin(a) * r); lids(p, 10 - 34 * k); jaw(p, -.018 * k); look_(p, 0, -12 * k); [p.rot('feel' + S_, -12 * k, 0, -s * 16 * k).rot('stalk' + S_, 10 * k, 0, 0) for S_, s in (('L', -1), ('R', 1))]
    F = [(s * .035 * k, .030 * max(0, np.sin(a + ph)) * r, .030 * k + .055 * np.cos(a + ph) * r) for s, ph in ((-1, 0), (1, np.pi))]; stand(p, F, HUG_L * (1 - k) + V3(-.245, .300, -.02) * k, HUG_R * (1 - k) + V3(.245, .300, -.02) * k)


f.clip('tell_leap', .62, fn=windup, follow=FEEL)


def curl(p, t, u):
    """Down on its bottom, legs first, wheee."""
    a = float(key(t, (0, 0.), (.09, 1., 'in'))); e = ramp(t, .82, 1.02); k = a * (1 - e); g = 1 - a; p.move('head', y=-.030 * g - .104 * k + .05 * bump(t, 0, .10), z=-.055 * g).size('head', 1 + .10 * g, 1 - .13 * g, 1 + .05 * g).rot('head', -20 * g - 9 * k, 7 * k * np.sin(t * 13), 5 * k * np.sin(t * 17)); lids(p, 10 - 34 * (g + k)); jaw(p, -.018 * g - .022 * k); [p.rot('feel' + S_, -34 * k + 6 * np.sin(t * 40) * k, 0, -s * 16 * g).rot('stalk' + S_, 10 * g - 12 * k, 0, 0) for S_, s in (('L', -1), ('R', 1))]
    F = [(s * (.035 * g + .030 * k), (.045 + .012 * np.sin(t * 30 + s)) * k, .030 * g + .135 * k) for s in (-1, 1)]; up = V3(-.215, .400, .02); stand(p, F, V3(-.245, .300, -.02) * g + up * k + HUG_L * (1 - g - k), (V3(-.245, .300, -.02) * g + up * k) * (-1, 1, 1) + HUG_R * (1 - g - k))


f.clip('do_leap', 1.05, fn=curl, events=dict(strike=.07), follow=FEEL)

f.hit('head', 'box', (.29, .26, .27), (0, .122, 0)); f.hit('stalkL', 'sphere', .058, (-.010, .058, .016)); f.hit('stalkR', 'sphere', .050, (.010, .052, .016)); f.hit('tail1', 'sphere', .075, (.03, .03, 0))
f.point('mouth', 'head', (0, .19, .14), model=True)

if __name__ == '__main__': f.main()

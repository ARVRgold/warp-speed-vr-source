"""ROVER: they sent a planet rover, and it came back a dog. A camera for a head, solar panels for ears, an antenna that wags, gold foil for a coat. It fetches: your gun, mostly.
Throw anything and it runs after it; then the red battery on its back is all yours."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))                                                    # noqa: E401,E702
from _f6 import *                                                                                                                 # noqa: F401,F403

f = Foe('rover', 'ROVER', 'Good boy. Drop it. DROP IT.', floor=FLOOR, size=1.2, radius=.50, height=1.28, tex=1024, pen=.0044, accent='#ffc62a', stats=dict(hp=180, speed=3.2), stride=1.2, aim='head', aimLimit=(50, 30), outline=.8, pitch=7)
WR = .170; HB = (.300, WR, .355), (.310, WR, -.380)
f.bone('root', None, (0, 0, 0)); f.bone('body', 'root', (0, .56, -.10)); f.bone('neck', 'body', (0, .74, .26)); f.bone('head', 'neck', (0, .955, .43)); f.bone('jaw', 'head', (0, .905, .56)); f.bone('tongue', 'jaw', (.035, .895, .72)); f.bone('tongue1', 'tongue', (.055, .86, .80)); f.bone('nose', 'head', (0, .965, .84)); f.bone('iris', 'head', (0, 1.075, .60)); f.bone('dot', 'head', (0, 1.075, .72))
f.bone('tail0', 'body', (0, .72, -.50)); f.bone('tail1', 'tail0', (0, .88, -.58)); f.bone('tail2', 'tail1', (0, 1.06, -.62)); f.bone('battery', 'body', (0, .76, -.36)); f.bone('tag', 'neck', (0, .745, .372))
for s, q in ((-1, 'L'), (1, 'R')):
    f.bone('ear' + q, 'head', (s * .165, 1.135, .42)); f.bone('ear1' + q, 'ear' + q, (s * .285, 1.05, .41)); f.bone('fleg' + q, 'body', (s * .215, .56, .24)); f.bone('fwheel' + q, 'fleg' + q, V3(*HB[0]) * (s, 1, 1)); f.bone('bleg' + q, 'body', (s * .225, .56, -.28)); f.bone('bwheel' + q, 'bleg' + q, V3(*HB[1]) * (s, 1, 1))

# ---- the body: a box somebody wrapped in gold foil, with a lid of solar cells
S = Sculpt(res=.0105, zone='foil', bone='body'); S.add(box((0, .575, -.10), (.205, .125, .345), .070)).add(ell((0, .60, .20), (.185, .150, .130)), .05).add(ell((0, .56, -.36), (.195, .145, .130)), .05)
S.disp(lambda P: .030 * (np.abs(noise(P, 9, 2, 3) - .5) * 2 - .3)); f.sculpt('body', S, tris=860, weights='body', dens=1.05, wobble=.3)
f.add('deck', rounded((.300, .030, .380), .012, at=(0, .728, -.02)), 'solar', 'body', contact=.6); f.add('rails', same([rounded((.026, .046, .430), .010, at=(s * .162, .728, -.02)) for s in (-1, 1)]), 'white', 'body', contact=.4)
f.add('belly', rounded((.300, .070, .520), .028, at=(0, .445, -.08)), 'violet', 'body', contact=.5)
f.add('battery', turned([(0, -.075), (.080, -.075), (.088, -.066), (.088, .070), (.080, .080), (.040, .084), (.038, .104), (0, .106)], 12, at=(0, .765, -.350), axis=(0, 1, -.45)), 'hot', 'battery', contact=.3); f.add('batring', same([(lambda m: m)(turned([(0, y - .012), (.094, y - .012), (.098, y), (.094, y + .012), (0, y + .012)], 12, at=(0, .765, -.350), axis=(0, 1, -.45))) for y in (-.050, .056)]), 'chrome', 'battery', contact=.4, line=.7)

# ---- neck, collar with a bone
f.add('neck', pipe([(0, .700, .220), (0, .775, .285), (0, .86, .365), (0, .945, .430)], [.070 if i % 2 else .056 for i in range(9)], 8, 8), 'rubber', lambda V: (lambda k: dict(body=1 - k, neck=k))(ss(.70, .80, V[:, 1])), contact=.5, line=.8)
f.add('collar', ring((0, .795, .305), .078, .0185, 12, 5, (50, 0, 0)), 'red', 'neck', contact=.5); BN = [(-.030, .010), (-.046, .026), (-.062, .018), (-.060, .0), (-.062, -.018), (-.046, -.026), (-.030, -.010), (.030, -.010), (.046, -.026), (.062, -.018), (.060, .0), (.062, .018), (.046, .026), (.030, .010)]; f.add('tag', plate(BN[::-1], .018, .005, at=(0, .708, .384), deg=(14, 0, 0)), 'gold', 'tag', contact=.3, line=.7)

# ---- the head: a camera
S = Sculpt(res=.0082, zone='white', bone='head'); S.add(box((0, 1.060, .455), (.150, .105, .135), .045)).add(box((0, .955, .600), (.088, .040, .190), .034), .035).add(ell((0, .975, .47), (.120, .070, .110)), .03)
f.sculpt('head', S, tris=600, weights='head', dens=1.15)
S = Sculpt(res=.0082, zone='white', bone='jaw'); S.add(box((0, .880, .625), (.074, .018, .150), .017)).add(ell((0, .885, .53), (.080, .030, .050)), .02); f.sculpt('jaw', S, tris=190, weights='jaw')
f.add('maw', rounded((.140, .024, .270), .010, at=(0, .908, .620)), 'maw', 'jaw', contact=.2, line=.4)
f.add('teethU', same([horn((s * .072, .922, z), (s * .074, .886, z + .004), .0135, n=5, rows=3) for s in (-1, 1) for z in (.62, .68, .74)]), 'tooth', 'head', line=.2, contact=0); f.add('fangs', same([horn((s * .055, .924, .782), (s * .057, .868, .790), .0170, n=6, rows=3) for s in (-1, 1)]), 'gold', 'head', line=.6, contact=.2); f.add('teethL', same([horn((s * .062, .894, z), (s * .063, .928, z), .0120, n=5, rows=3) for s in (-1, 1) for z in (.65, .71, .762)]), 'tooth', 'jaw', line=.2, contact=0)
f.add('tongue', sheet(lambda u, v: (lambda q, w: np.stack([q[:, 0] + (v - .5) * w, q[:, 1] + .010 * np.cos((v - .5) * 5), q[:, 2]], 1))(np.stack([np.interp(u, [0, .4, .7, 1], [.0, .035, .060, .072]), np.interp(u, [0, .4, .7, 1], [.917, .918, .885, .800]), np.interp(u, [0, .4, .7, 1], [.60, .74, .800, .806])], 1), .070 * np.interp(u, [0, .8, 1], [.9, 1.1, .55])), 6, 2, .014), 'tongue', Chain(['jaw', 'tongue', 'tongue1'], (.07, .80, .81), .9), line=.6, contact=.3)
f.add('nose', globe((0, .985, .800), (.050, .038, .040), 10, 7), 'dark', 'nose', line=.7, contact=.4)
f.add('barrel', turned([(.082, -.03), (.128, -.03), (.136, -.015), (.130, .030), (.140, .046), (.140, .070), (.126, .076), (.112, .060), (.106, .010), (0, .004)], 16, at=(0, 1.078, .575), axis=(0, 0, 1), zones=['orange'] * 2 + ['orange'] * 4 + ['dark'] * 3), 'orange', 'head', contact=.4)
f.eye('eyeM', (0, 1.078, .588), .098, 'iris', deg=(0, 0, 0), flat=.70, both=False, iris='#2ae0ff', pupil=.40, irisr=.66, lid='#ff9a2a', lidopen=40, lidtilt=0, glow=.8, n=11, dens=1.6)
f.add('dot', globe((0, 1.078, .672), (.026, .026, .012), 8, 5), 'hot', 'dot', contact=0, line=.3)
f.add('lens2', turned([(0, -.02), (.040, -.02), (.044, .0), (.042, .034), (.030, .036), (0, .026)], 11, at=(.125, 1.150, .578), axis=(0, 0, 1), zones=['orange'] * 3 + ['dark', 'cy']), 'orange', 'head', contact=.4, line=.7); f.add('lampL', globe((-.112, 1.160, .575), (.022, .022, .018), 8, 5), 'hot', 'head', contact=.2, line=.5)
f.add('browL', pipe([(-.105, 1.205, .600), (-.050, 1.222, .640), (-.006, 1.216, .650)], [.010, .018, .014], 5, 5), 'violet', 'head', contact=.3, line=.6); f.mirror('browL')
EAR = [(.0, .035), (.09, .055), (.24, .062), (.30, .040), (.31, -.010), (.29, -.055), (.22, -.068), (.09, -.055), (.0, -.035)]
RE = rot((0, 0, -142)) @ rot((90, 0, 0)); ear = lambda m: m.at(tuple(0 for _ in range(3))).at((-.165, 1.135, .42), R=RE)              # noqa: E731
f.add('earL', ear(plate(EAR, .020, .006, rings=3)), 'solar', lambda V: (lambda k: dict(earL=1 - k, ear1L=k))(ss(.09, .17, np.hypot(V[:, 0] + .165, V[:, 1] - 1.135))), contact=.3); f.add('hingeL', globe((-.158, 1.135, .42), (.026, .030, .034), 8, 6), 'chrome', 'head', contact=.4, line=.7); f.mirror('earL', 'hingeL')

# ---- the tail: an antenna
f.add('tail', pipe([(0, .690, -.470), (0, .780, -.550), (0, .92, -.595), (0, 1.08, -.622)], [.020, .013, .010, .009], 5, 9), 'chrome', Chain(['body', 'tail0', 'tail1', 'tail2'], (0, 1.12, -.63), .8), contact=.4, line=.7); f.add('tip', globe((0, 1.115, -.628), (.036, .036, .036), 9, 7), 'hot', 'tail2', contact=.2); f.add('dish', turned([(0, 0), (.050, .010), (.078, .034), (.072, .036), (.044, .020), (0, .012)], 12, at=(0, .925, -.600), axis=(0, .25, -1)), 'white', 'tail1', contact=.3, line=.7)

# ---- legs and wheels
f.add('flegL', pipe([(-.170, .575, .220), (-.250, .515, .265), (-.262, .36, .37), (-.250, WR, .355)], [.044, .044, .036, .034], 7, 8), 'white', 'flegL', contact=.5); f.add('blegL', merge(pipe([(-.170, .575, -.260), (-.262, .53, -.235), (-.270, .40, -.260), (-.262, WR, -.380)], [.046, .054, .044, .034], 7, 8)), 'white', 'blegL', contact=.5); f.add('kneeL', same([turned([(0, 0), (.050, 0), (.054, .014), (.040, .026), (0, .030)], 10, at=(x, y, z), axis=(-1, 0, 0)) for x, y, z in ((-.275, .520, .262), (-.300, .515, -.238))]), 'orange', lambda V: dict(flegL=(V[:, 2] > 0) * 1., blegL=(V[:, 2] <= 0) * 1.), contact=.4, line=.7)
TY = [(.070, -.050), (.128, -.058), (.152, -.040), (.158, 0), (.152, .040), (.128, .058), (.070, .050)]


def wheel(c):
    c = V3(*c) * (-1, 1, 1); t = [turned([(0, -.040), (.074, -.046), *TY[1:-1], (.074, .046), (0, .040)], 14, at=c, axis=(1, 0, 0), zones=['rim', 'rubber', 'rubber', 'rubber', 'rubber', 'rubber', 'rubber', 'rim'])]
    return t[0], same([wire([(-.052, 0, 0), (.052, 0, 0)], .027, 4, 2).at(deg=(45, 0, 0)).at(deg=(np.degrees(a), 0, 0)).at(c + V3(0, np.cos(a), np.sin(a)) * .152) for a in np.arange(8) / 8 * TAU])


for q, c in (('f', HB[0]), ('b', HB[1])): a, b = wheel(c); f.add(q + 'tireL', a, 'rubber', q + 'wheelL', contact=.3); f.add(q + 'lugL', b, 'rubber', q + 'wheelL', contact=.4, line=.7); f.add(q + 'capL', turned([(0, 0), (.036, 0), (.040, .012), (.022, .026), (0, .028)], 8, at=V3(*c) * (-1, 1, 1) + (-.042, 0, 0), axis=(-1, 0, 0)), 'orange', q + 'wheelL', contact=.3, line=.6); f.mirror(q + 'tireL', q + 'lugL', q + 'capL')
f.mirror('flegL', 'blegL', 'kneeL')

f.coat('foil', '#ffc42a', shade='#c0501a', hi='#fff8b8', shine=.65, glow=.10, dots=.7, **N0); f.coat('white', '#f2f0ff', shade='#8078d0', hi='#ffffff', shine=.35, glow=.06, **N0); f.coat('solar', '#2a6af0', shade='#1a208a', hi='#b0e8ff', shine=.7, glow=.12, **N0); f.coat('violet', '#8a6af8', shade='#3a1a9c', hi='#dcd0ff', **N0); f.coat('chrome', '#d8e6ff', shade='#5a58c0', hi='#ffffff', shine=.8, **N0)
f.coat('rubber', '#5a4ac0', shade='#241070', hi='#a8a0ff', shine=.15, **N0); f.coat('rim', '#ff8a1f', shade='#b0301c', hi='#ffe0a0', shine=.4, **N0); f.coat('orange', '#ff8a1f', shade='#b8301c', hi='#ffe0a0', shine=.4, **N0); f.coat('red', '#ff3a5a', shade='#8a104a', hi='#ffc0c0', shine=.4, **N0); f.coat('gold', '#ffd23a', shade='#c0601c', hi='#fffac0', shine=.6, glow=.15, **N0)
f.coat('maw', '#6a0a3a', shade='#2a0422', light=0, **N0); f.coat('tooth', '#ffffff', shade='#b8b8f0', shine=.6, glow=.3, ao=.2, **N0); f.coat('tongue', '#ff5a8a', shade='#a01a5a', hi='#ffd0dc', shine=.5, **N0); f.coat('dark', '#3a2a80', shade='#180a48', hi='#b0a0ff', shine=.7, **N0); f.coat('cy', '#4af0ff', shade='#1a9ae8', glow=1., ao=0, **N0); f.coat('hot', '#ff2a24', shade='#c4001c', hi='#ffe0a8', glow=.95, ao=.1, shine=.3, **N0)
quiet(f, 'eyeM', 'lidM')


@f.under
def pattern(t):
    P = t.P; x, y, z = P.T; g = t.at('foil'); n = t.noise(16, 3, 4); v = np.abs(np.mod(n * 5, 1) - .5); t.fill(g * ss(.10, .03, v), '#fff0a0'); t.fill(g * ss(.40, .47, v), '#e8801a'); t.fill(g * t.edge(np.abs(z + .10 + .02 * np.sin(y * 30)) - .018), '#ff6a2a')
    s = t.at('solar'); d = s * (z > -.3) * (np.abs(x) < .16) * (y < .8); t.fill(d * np.maximum(t.edge(np.abs(np.mod(x / .075 + .5, 1) - .5) * .075 - .0040), t.edge(np.abs(np.mod(z / .075, 1) - .5) * .075 - .0040)), '#a8f0ff')
    e = s * (y > .80); q = np.stack([np.abs(x) - .165, y - 1.135], 1); u = np.hypot(q[:, 0], q[:, 1]); w = z - .42; t.fill(e * np.maximum(t.edge(np.abs(np.mod(u / .055, 1) - .5) * .055 - .0034), t.edge(np.abs(np.mod(w / .042 + .5, 1) - .5) * .042 - .0034)), '#a8f0ff')
    h = t.at('white'); t.fill(h * (y > .99) * (z < .60) * t.edge(np.abs(z - .37) - .020), '#ff8a1f'); t.fill(h * (y < .66) * (np.abs(x) > .2) * t.edge(np.abs(y - .33) - .018), '#ff8a1f'); r = t.at('hot'); b = P - V3(0, .765, -.35); a = b @ (V3(0, 1, -.45) / np.linalg.norm((0, 1, -.45))); t.fill(r * (z < -.2) * (y < 1.) * t.edge(np.abs(a - .002) - .012), '#ffd86a')


@f.over
def ink(t):
    for s in (-1, 1): t.spots(3, (.004, .006), '#5a4ac0', on='head', seed=3) if 0 else [t.stroke([(s * .086, .962 + dy, .70 + dz), (s * .087, .964 + dy, .706 + dz)], .0075, '#5a4ac0', on='head') for dy, dz in ((0, 0), (-.018, .035), (.006, .055))]


# ================================================================================================ moves
FO = [(['ear1L'], 3.2, .22, .8), (['ear1R'], 3.2, .22, .8), (['tail0', 'tail1', 'tail2'], 4.0, .2, .55), (['tongue', 'tongue1'], 3.5, .25, .7), (['tag'], 4.5, .2, .9)]
ROT = 1.2 / (TAU * WR) * 360                                                                                                      # degrees the wheels turn per loop
ROT = round(ROT / 45) * 45


def dot(p, k=0.): p.size('dot', max(k, .004)); return p
def wag(p, u, n=4, a=26): p.rot('tail0', 0, 0, a * wave(u, n)); p.rot('tail1', 0, 0, a * .6 * wave(u, n, -.12)); p.rot('tail2', 0, 0, a * .6 * wave(u, n, -.24)); return p      # noqa: E302
def roll(p, a, b=None): [(p.rot('fwheel' + q, a), p.rot('bwheel' + q, a if b is None else b)) for q in 'LR']; return p           # noqa: E302
def ears(p, a, s=0.): p.rot('earL', 0, 0, a + s); p.rot('earR', 0, 0, -a + s); return p                                          # noqa: E302   + = up


def sink(p, front=0., back=0.):
    """The legs fold: the body goes down in front or behind, the wheels stay where they are."""
    y = -(front + back) / 2; a = np.degrees(np.arctan2(front - back, .72)); p.move('body', y=y); p.rot('body', a)
    for n, c, k in (('fleg', HB[0], front), ('bleg', HB[1], back)):
        for s, q in ((-1, 'L'), (1, 'R')): h = V3(s * .22, .56, .24 if n == 'fleg' else -.28); d0 = V3(s * c[0], c[1], c[2]) - h; M = rot((a, 0, 0)); h1 = M @ (h - V3(0, .56, -.10)) + V3(0, .56 + y, -.10); d1 = V3(s * c[0], c[1], c[2]) - h1; g = np.degrees(np.arctan2(d1[2], -d1[1]) - np.arctan2(d0[2], -d0[1])); L = np.linalg.norm(d1[1:]) / np.linalg.norm(d0[1:]); p.rot(n + q, -g - a); p.size(n + q, 1, L, L) if 0 else None
    return p


def idle(p, t, u):
    dot(p); b = wave(u, 2); sink(p, .012 * b + .012, .012 * b + .012); wag(p, u, 6); k = key(u, (0, 0), (.30, 0), (.38, 1, 'back'), (.62, 1), (.72, 0), (1, 0)); p.rot('head', -4 + 2 * b, 0, 20 * k); p.rot('neck', 2 * b); p.rot('jaw', 9 + 5 * wave(u, 4)); ears(p, 4 * b, 0); p.rot('ear1L', 0, 0, 24 * k); p.rot('eyeM', 0, 16 * wave(u, 1, .1)); p.rot('lidM', 90 * max(bump(u, .80, .86), 0))


f.clip('idle', 2.4, loop=True, fn=idle, follow=FO)


def drive(p, t, u, k=1.): dot(p); b = wave(u, 2); sink(p, .020 + .020 * b * k, .020 + .020 * wave(u, 2, .3) * k); roll(p, ROT * u); p.rot('neck', 10 + 3 * b); p.rot('head', -8 + 3 * b, 0, 4 * wave(u, 1)); ears(p, 22 + 14 * wave(u, 2, .2)); wag(p, u, 2, 14); p.rot('tail0', -24); p.rot('jaw', 16 + 6 * wave(u, 2)); p.rot('body', 0, 0, 3 * wave(u, 1)); p.rot('tongue', -10, 0, 12)


f.clip('drive', 1.0, loop=True, fn=drive, follow=FO); also(f, move='drive')


def bark(p, t, u):
    dot(p); k = bump(t, .06, .28) + .8 * bump(t, .32, .54); sink(p, .05 * (1 - k) * bump(t, 0, .6) - .03 * k, .06 * k); p.rot('neck', 14 * bump(t, 0, .1) - 16 * k); p.move('head', z=.06 * k); p.rot('head', -12 * k); p.rot('jaw', 34 * k); ears(p, 40 * k); p.rot('lidM', -20 * k); wag(p, u, 2, 10); p.move('body', z=.04 * k); p.rot('tongue', -30 * k)


f.clip('bark', .6, fn=bark, events=[(.10, 'bark'), (.36, 'bark')], follow=FO)


def aim(p, t, u, hold=0.):                                                                                                        # head low, ears back, the red dot comes on
    k = key(t, (0, 0), (.30, 1, 'out'), (.8, 1)) if not hold else 1.; sink(p, .07 * k, .0); wag(p, 0, 1, 0); p.rot('tail0', 22 * k); p.rot('neck', 26 * k); p.rot('head', -36 * k + .5 * np.sin(t * TAU * 5) * k); ears(p, -26 * k); p.rot('jaw', 3); dot(p, k * (1. + .35 * np.sin(t * TAU * 5)) if t > .10 or hold else 0); p.rot('lidM', 34 * k); p.size('eyeM', 1 + .05 * k); [p.rot('brow' + q, 0) if 0 else None for q in 'LR']


f.clip('aim', .8, fn=aim, events=dict(aim=.30), follow=FO); f.clip('aimhold', .8, loop=True, fn=lambda p, t, u: aim(p, u * .8, u, 1.), follow=FO)


def snatch(p, t, u):
    k = key(t, (0, 0), (.30, -1, 'out'), (.36, -1), (.45, 1.1, 'in'), (.55, .9), (.9, 0)); a, b = max(-k, 0), max(k, 0); dot(p); sink(p, .10 * a, .10 * b); p.move('root', z=-.14 * a + .34 * b); roll(p, -48 * a + 114 * b); p.rot('neck', -26 * a + 30 * b); p.rot('head', 8 * a - 26 * b); p.move('head', z=-.03 * a + .06 * b); p.rot('jaw', key(t, (0, 6), (.30, 38), (.43, 46), (.47, 0, 'in'), (.9, 4))); ears(p, -24 * a + 46 * b); p.rot('lidM', 30 * a - 10 * b); p.rot('tail0', -30 * b); p.rot('tongue', -20 * a); p.rot('body', 0, 0, 10 * np.sin(t * 40) * bump(t, .47, .8)); p.rot('head', 0, 0, 16 * np.sin(t * 40) * bump(t, .47, .8))


f.clip('snatch', .9, fn=snatch, events=dict(strike=.45), follow=FO)


def run(p, t, u):                                                                                                                 # its ears fly, it has your gun
    dot(p); b = wave(u, 1); sink(p, .04 + .05 * b, .04 - .05 * b); roll(p, ROT * u); p.move('root', y=.05 * max(0, wave(u, 1, .1))); p.rot('neck', -10 - 6 * b); p.rot('head', -2 + 9 * b, 0, 6 * wave(u, 1, .2)); p.rot('jaw', 15); ears(p, 52 + 26 * wave(u, 1, .3)); p.rot('tail0', -46, 0, 18 * wave(u, 2)); p.rot('lidM', -14); p.move('tongue', z=-.10, y=.0); p.size('tongue', .6); p.rot('eyeM', 0, 24 * wave(u, 1))


f.clip('run', .5, loop=True, fn=run, follow=FO)


def fetch(p, t, u):                                                                                                               # nose to the floor, up with it, proud
    k = key(t, (0, 0), (.36, 1, 'out'), (.48, 1), (.72, -.35, 'back'), (.9, -.2)); a, b = max(k, 0), max(-k, 0); dot(p); sink(p, .21 * a, 0); p.rot('neck', 84 * a - 22 * b); p.rot('head', -18 * a - 8 * b); p.rot('jaw', key(t, (0, 6), (.30, 40), (.42, 40), (.50, 13, 'in'), (.9, 13))); ears(p, 20 * a + 40 * b); wag(p, u, 5, 34 * (.3 + b * 2)); p.rot('tongue', -20 * a)


f.clip('fetch', .9, fn=fetch, events=dict(grab=.46), follow=FO)
f.clip('sit', 1.6, loop=True, fn=lambda p, t, u: (dot(p), sink(p, -.05, .20), wag(p, u, 6, 40), p.rot('neck', 18), p.rot('head', -34 + 3 * wave(u, 2), 0, 10 * wave(u, 1)), p.rot('jaw', 18 + 8 * wave(u, 4)), ears(p, 8 * wave(u, 2)), p.rot('lidM', -12), p.rot('tongue', 6 * wave(u, 4))), follow=FO)


def stagger(p, t, u):
    dot(p); sink(p, .06 + .05 * wave(u, 1), .06 + .05 * wave(u, 1, .5)); p.rot('body', 0, 0, 12 * wave(u, 1, .2)); roll(p, 45 * wave(u, 1), -45 * wave(u, 1)); p.rot('neck', 20 + 12 * wave(u, 1, .3), 22 * wave(u, 1), 0); p.rot('head', 12 * wave(u, 1, .6), 0, 26 * wave(u, 1, .1)); p.rot('jaw', 26); ears(p, -10, 22 * wave(u, 1, .2)); p.rot('eyeM', 26 * wave(u, 2), 26 * wave(u, 2, .25)); p.rot('lidM', 16); p.size('battery', 1 + .12 * max(0, wave(u, 4))); wag(p, u, 1, 30)


f.clip('stagger', 1.4, loop=True, fn=stagger, follow=FO); also(f, stun='stagger')
f.clip('spawn', 1.0, fn=lambda p, t, u: (dot(p), p.move('root', y=1.3 * (1 - key(t, (0, 0), (.32, 1, 'in'), (1, 1))) + .16 * bump(t, .36, .60)), sink(p, .16 * bump(t, .30, .48) + .06 * bump(t, .58, .72), .16 * bump(t, .30, .50) + .06 * bump(t, .60, .74)), roll(p, 360 * (1 - u) ** 2), ears(p, 70 * (1 - ramp(t, .25, .5)) - 20 * bump(t, .36, .6)), p.rot('neck', 20 * bump(t, .30, .5)), p.rot('jaw', 24 * bump(t, .55, 1.)), p.rot('head', 0, 0, 14 * np.sin(t * 30) * bump(t, .6, 1.)), p.rot('body', 0, 0, 10 * np.sin(t * 30 + 1) * bump(t, .6, 1.)), wag(p, u, 4, 30 * ramp(t, .5, .8))), events=dict(land=.32), follow=FO)
f.clip('hurt', .25, fn=lambda p, t, u: (dot(p), sink(p, .06 * hit(u), .03 * hit(u)), p.rot('neck', -22 * hit(u)), p.rot('head', -10 * hit(u), 0, 18 * hit(u)), p.rot('jaw', 9 + 24 * hit(u)), ears(p, 40 * hit(u)), p.rot('lidM', 80 * hit(u))), follow=FO)


def taunt(p, t, u):                                                                                                               # after its own tail, twice, then very pleased
    k = key(t, (0, 0), (.12, -.04), (.95, 1.02, 'ease'), (1.05, 1.)); dot(p); p.rot('root', 0, -720 * k, 0); w = bump(t, .05, 1.0) ** .4 if .05 < t < 1. else 0.; p.rot('body', 0, 0, 12 * w); roll(p, 720 * k, 720 * k); p.rot('neck', 10 * w, -46 * w, 0); p.rot('head', 0, -30 * w, 0); p.rot('tail0', 0, 0, 50 * w); p.rot('jaw', 8 + 26 * abs(np.sin(t * 22)) * w + 14 * ramp(t, 1.05, 1.15)); ears(p, 40 * w); e = ramp(t, 1.0, 1.15); wag(p, t, 6, 40 * e); p.rot('head', -14 * e, 0, 12 * e)


f.clip('taunt', 1.4, fn=taunt, follow=FO)


def die(p, t, u):                                                                                                                 # rolls over, wheels in the air, one last wag
    k = key(t, (0, 0), (.12, -.05), (.52, 1, 'in'), (.64, .92), (.76, 1)); dot(p); p.turn('root', rot((0, 0, 176 * k))); p.move('root', y=.24 * np.sin(np.pi * min(max(k, 0), 1)) + 1.02 * max(k, 0) * 1. - .10 * max(k, 0), x=-.2 * k); roll(p, 500 * u * (2 - u), 380 * u * (2 - u)); [(p.rot('fleg' + q, -30 * k), p.rot('bleg' + q, 30 * k)) for q in 'LR']; p.rot('neck', -34 * k); p.rot('head', 10 * k, 0, 10 * k); p.rot('jaw', 34 * k); ears(p, 20 * k); p.rot('lidM', 90 * ramp(t, .8, 1.05)); p.rot('tail0', 60 * k, 0, 24 * np.sin(t * 26) * (1 - u)); p.size('battery', 1 - .5 * ramp(t, .7, 1.2)); p.rot('tongue', 40 * k)


f.clip('die', 1.3, fn=die, events=dict(land=.52), follow=FO)
deepen(f, 1.06, 'lidM')
f.hit('body', 'box', (.52, .34, .80), (0, .02, .02)); f.hit('head', 'box', (.34, .32, .46), (0, .08, .16)); f.hit('neck', 'sphere', .15, (0, .08, .05)); f.hit('battery', 'sphere', .17, (0, .02, -.01), 'weak'); f.hit('fwheelL', 'sphere', .19, (0, .04, 0)); f.hit('fwheelR', 'sphere', .19, (0, .04, 0)); f.hit('bwheelL', 'sphere', .19, (0, .04, 0)); f.hit('bwheelR', 'sphere', .19, (0, .04, 0))
f.point('mouth', 'jaw', (0, .91, .76), model=True); f.point('eye', 'iris', (0, 1.078, .68), model=True); f.point('battery', 'battery', (0, .78, -.36), model=True)

if __name__ == '__main__': f.main()

"""What lies about in THE PIT: soda, tape, ammo, pick and the pedestal they float on.   python props/pickups.py <id> --look --install"""
from _prop import *                                                                                                               # noqa: F401,F403
import numpy as np

ID = next(a for a in sys.argv[1:] if not a.startswith('-'))
VIEW = dict(views=((0, 6), (40, 14), (90, 6), (180, 8)), far=5, lift=1.1)


def soda():
    """A can that has been shaken. Heals, burps."""
    f = Prop('soda', 'SODA', 'Shaken by someone who hates you.', kind='thing', floor=0, size=.24, height=.24, radius=.07, tris=(300, 2600), tex=512, pen=.0016, accent='#ff4fa0', outline=.7, pitch=5.5, light=(-.4, .7, .6), show=dict(VIEW, close=dict(yaw=12, pitch=8, zoom=1.25), close2=dict(yaw=-60, pitch=35, zoom=1.3)))
    f.bone('root', None, (0, 0, 0)); f.bone('top', 'root', (0, .02, 0)); f.bone('foam', 'top', (0, .092, 0)); f.bone('straw', 'top', (.018, .095, -.01)); f.bone('tongue', 'root', (0, -.028, .055)); f.bone('tongue1', 'tongue', (0, -.052, .078))
    R = .058; dent = lambda a, y: 1 - .16 * np.exp(-((np.mod(a - 1.9 + np.pi, TAU) - np.pi) / .5) ** 2 - ((y + .035) / .022) ** 2) - .10 * np.exp(-((np.mod(a - 4.6 + np.pi, TAU) - np.pi) / .45) ** 2 - ((y - .03) / .02) ** 2)   # noqa: E731
    f.add('can', turned([(0, -.090), (.040, -.092), (.046, -.100), (.050, -.096), (R, -.082), (R, -.045), (R, -.008), (R, .030), (R, .062), (.050, .080), (.051, .087), (.047, .088), (.045, .081), (0, .080)], 20, shape=dent, zones=['tin', 'tin', 'tin', 'tin', 'label', 'label', 'label', 'label', 'tin', 'tin', 'tin', 'tin', 'tin']), 'label', lambda V: dict(root=1 - ss(-.05, .05, V[:, 1]), top=ss(-.05, .05, V[:, 1])), line=1.)
    S = Sculpt(res=.0042, zone='foam', bone='foam'); rng = np.random.default_rng(4)
    for x, y, z, r in ((0, .088, .012, .030), (-.026, .092, .018, .021), (.022, .094, .026, .019), (-.010, .106, .004, .023), (-.034, .080, .036, .016), (-.040, .062, .044, .013), (-.043, .046, .046, .010), (.010, .112, -.012, .015)): S.add(ball((x, y, z), r), .006)
    f.sculpt('foam', S, tris=420, weights='foam', wobble=.5, line=.8)
    f.add('straw', pipe([(.016, .085, -.014), (.024, .118, -.020), (.027, .128, -.021), (.044, .137, -.016), (.066, .143, -.008)], .0062, 7, 10, cap='flat'), 'straw', 'straw', line=.7)
    f.eye('eyeL', (-.021, .036, .0500), .0175, 'top', deg=(-3, -20, 0), flat=.62, iris='#22d3c6', pupil=.40, irisr=.64, white='#ffffff', lid='#ff2f6e', lidopen=38, lidtilt=-10, glow=.35, n=10, dens=1.1)
    f.add('teeth', teeth([(-.036, -.012, .0470), (0, -.017, .0590), (.036, -.012, .0470)], 6, .015, (0, -1, .1), .0058, jitter=.2, k=4, shrink=0, sharp=True), 'bone', 'root', line=.5, contact=.4)
    f.add('tongue', pipe([(0, -.030, .046), (0, -.034, .066), (.002, -.050, .080), (.006, -.070, .080)], [.013, .0135, .013, .008], 7, 8, flat=2.0, up=(1, 0, 0)), 'tongue', Chain(['tongue', 'tongue1'], (.004, -.07, .08)), line=.7, wobble=.4)
    f.coat('label', '#ff3f86', shade='#a01064', hi='#ffc4dc', shine=.35, scuff=.15, grime=0); f.coat('tin', '#d3e6ee', shade='#5f7fa8', shine=.8, grime=0); f.coat('foam', '#fff4fa', shade='#ffa2cc', hi='#ffffff', shine=.4, grime=0, scuff=0); f.coat('straw', '#ffffff', shade='#a8b4e0', shine=.2, grime=0, scuff=0); f.coat('bone', '#fff8e6', shade='#f0c88a', grime=0, scuff=0, shine=.4, solid=.2, ao=.4); f.coat('tongue', '#ff8ab4', shade='#c42a6e', shine=.5, grime=0, scuff=0)

    @f.under
    def _(t):
        x, y, z = t.P.T; a = np.arctan2(x, z); m = t.at('label'); t.fill(m * t.edge(np.abs(y + .004 + .012 * np.sin(a * 3 + .6)) - .050), '#22d3c6'); t.fill(m * t.edge(np.abs(y + .004 + .012 * np.sin(a * 3 + .6)) - .043), '#ff3f86')
        d = np.maximum(np.hypot(a * .058 / .046, (y + .024) / .024) - 1, 0) * .02 + np.minimum(np.hypot(a * .058 / .046, (y + .024) / .024) - 1, 0) * .02; t.fill(m * t.edge(d), '#4a0830'); t.fill(t.at('straw') * t.bands(np.where(x > .034, x * 1.2, y) + z * .3, .014, .5), '#ff3f86')
        for k in range(9): c = (k * 2.4) % TAU - np.pi; h = -.075 + .017 * k; t.fill(m * (np.abs(a) > .95) * t.edge(np.hypot((np.mod(a - c + np.pi, TAU) - np.pi) * .058, y - h) - .004 - .0012 * (k % 3)), '#ffe6f0')

    @f.over
    def _(t): t.decal((0, .0, -.058), (0, 0, -1), .09, lambda cv: cv.shape([(6, 42, 1), (-20, -4, 1), (-3, -4, 1), (-10, -42, 1), (22, 8, 1), (4, 8, 1), (16, 42, 1)], '#ffe04a', 3., smooth=False), on='label'); t.stroke([(-.034, .055, .048), (-.022, .061, .054), (-.010, .056, .058)], .0022, on='label'); t.stroke([(.034, .061, .048), (.022, .066, .054), (.010, .058, .058)], .0022, on='label')
    f.clip('idle', 2., loop=True, fn=lambda p, t, u: p.size('foam', 1 + .06 * wave(u, 2), 1 + .13 * wave(u, 2, .2), 1 + .06 * wave(u, 2)).rot('top', 2.5 * wave(u, 2), 0, 3 * wave(u)).rot('straw', 0, 0, 7 * wave(u, 2, .3)).rot('tongue', 9 * wave(u, 1, .1)).rot('tongue1', 14 * wave(u, 1, -.05), 0, 8 * wave(u, 2)).rot('lidL', 60 * bump(u, .5, .62)).rot('lidR', 60 * bump(u, .5, .62)))
    return f


def tape():
    """Gaffer tape: armor by the meter. Somebody lives in the hole."""
    f = Prop('tape', 'GAFFER TAPE', 'Holds shows, vans and people together.', kind='thing', floor=0, size=.24, height=.24, radius=.09, tris=(300, 2600), tex=512, pen=.0016, accent='#22d3c6', outline=.7, pitch=5.5, light=(-.4, .7, .6), two=2, open_=.7, show=dict(VIEW, close=dict(yaw=14, pitch=6, zoom=1.25), close2=dict(yaw=-125, pitch=20, zoom=1.3)))
    f.bone('root', None, (0, 0, 0)); f.bone('end', 'root', (.082, .060, 0)); f.bone('end1', 'end', (.125, .018, 0)); f.bone('end2', 'end1', (.118, -.035, 0))
    W = .036
    f.eye('eye', (0, 0, .013), .0500, 'root', deg=(0, 0, 0), flat=.42, iris='#ffb21f', pupil=.42, irisr=.60, white='#fff6df', lid='#ff5a3c', lidopen=22, lidtilt=0, glow=.45, veins=6, both=False, n=12, dens=1.1); f.deepen(1.15, 'lid')
    f.add('teethT', same([horn((x, .046 - .28 * abs(x), W - .004), (x * .9, .046 - .28 * abs(x) - .021, W + .003), .0082, n=4, rows=3) for x in (-.027, -.009, .010, .028)]), 'bone', 'root', line=.5, contact=0)
    f.get('eye').contact = 0; f.both()
    f.add('roll', turned([(.056, -W), (.061, -W - .002), (.101, -W + .001), (.106, -W + .006), (.107, W - .006), (.102, W), (.061, W + .002), (.056, W), (.050, W - .003), (.049, -W + .003), (.056, -W)][:-1] + [(.0555, -W + .0005)], 26, axis=(0, 0, 1), shape=lambda a, y: 1 + .012 * np.sin(a * 5), zones=['core', 'side', 'side', 'tape', 'side', 'side', 'core', 'core', 'core', 'core']), 'tape', 'root', line=1.)
    path_ = [(.060, .088, 0), (.092, .070, 0), (.118, .044, 0), (.127, .008, 0), (.118, -.030, 0), (.126, -.062, 0)]
    f.add('end', pipe(path_, .0036, 6, 14, flat=9.6, up=(1, 0, 0), cap='flat'), 'sticky', Chain(['end', 'end1', 'end2'], (.126, -.062, 0)), line=.6, wobble=lambda V: ss(.09, .13, V[:, 0]) * .5)
    f.coat('tape', '#b9c2e4', shade='#5a55a0', hi='#ffffff', rim='#22d3c6', shine=.55, scuff=.3, grime=0); f.coat('side', '#8f93cf', shade='#4a4494', hi='#dfe4ff', shine=.15, grime=0, scuff=.2); f.coat('core', '#ffc22e', shade='#b2560f', shine=.2, grime=0); f.coat('sticky', '#dfe4ff', shade='#8f86d0', shine=.4, grime=0); f.coat('bone', '#fff8e6', shade='#e0b070', grime=0, shine=.4)

    @f.under
    def _(t):
        x, y, z = t.P.T; r = np.hypot(x, y); a = np.arctan2(x, y); m = t.at('side'); s = np.mod(r * 1 + a / TAU * .0058, .0058) / .0058; t.fill(m * t.edge(np.abs(s - .5) * .0058 - .0008), '#4a4494'); t.fill(t.at('tape') * t.bands(z + .25 * r * a, .030, .5) * (np.abs(np.mod(a - .3, TAU) - 3.2) < 1.2), '#ffd21f'); t.fill(t.at('tape') * t.bands(z, .0045, .22), '#a2abdc')
        t.fill(t.at('core') * t.bands(a * .055, .029, .5), '#ff5a3c')

    @f.over
    def _(t):
        f.painted_lid(t, 'eye', -.55, .60, '#ff5a3c')
        for a in (.6, 2.2, 3.6, 5.1): c = A(np.sin(a), np.cos(a), 0); [t.stroke([c * .066 + (0, 0, s * W), c * .080 + (c[1] * .006, -c[0] * .006, s * W), c * .097 + (0, 0, s * W)], .0016, '#ffffff' if a < 1 else '#2a1d5c', on='side') for s in (-1, 1)]
    f.clip('idle', 2.4, loop=True, fn=lambda p, t, u: [f.ways(p, 'eye', (9 * wave(u, 1, .1), 12 * wave(u, 2), 0)), f.ways(p, 'lid', (40 * bump(u, .55, .66), 0, 0))] and p.rot('root', 0, 0, 7 * wave(u)).rot('end', 0, 0, 9 * wave(u, 1, .3)).rot('end1', 0, 0, 13 * wave(u, 1, .15)).rot('end2', 0, 0, 18 * wave(u, 1, 0.)))
    return f


def ammo():
    """An ammunition box with a full set of teeth."""
    f = Prop('ammo', 'AMMO', 'Eats brass, spits brass.', kind='thing', floor=0, size=.34, height=.34, radius=.14, tris=(300, 3600), tex=512, pen=.0021, accent='#ffd21f', outline=.8, pitch=5.5, light=(-.35, .55, .78), open_=.6, show=dict(VIEW, close=dict(yaw=16, pitch=10, zoom=1.25), close2=dict(yaw=-45, pitch=38, zoom=1.35)))
    f.bone('root', None, (0, 0, 0)); f.bone('lid', 'root', (0, .035, -.075)); f.bone('handle', 'lid', (0, .150, -.075)); [f.bone('b%d' % i, 'root', (0, .02, 0)) for i in range(3)]
    f.add('box', merge(rounded((.270, .150, .165), .012, at=(0, -.075, 0)).zoned('green'), rounded((.286, .026, .181), .008, at=(0, -.142, 0)).zoned('dark'), rounded((.286, .018, .181), .006, at=(0, -.008, 0)).zoned('dark')), 'green', 'root', line=1.)
    f.add('throat', rounded((.236, .012, .130), .004, at=(0, .004, 0)), 'mouth', 'root', line=.3)
    L = A(0, .035, -.082); T = lambda m: m.at(-L).at(L, deg=(-58, 0, 0))                                                            # noqa: E731    the lid stands open
    f.add('lid', T(merge(rounded((.284, .046, .180), .012, at=(0, .040, .002)).zoned('green'), rounded((.240, .010, .140), .004, at=(0, .014, .002)).zoned('mouth'))), 'green', 'lid', line=1.)
    f.add('grip', T(pipe([(-.055, .060, .0), (-.050, .088, .0), (0, .096, .0), (.050, .088, .0), (.055, .060, .0)], .0085, 6, 12)), 'dark', 'lid', line=.7)
    f.add('hinge', pipe([(-.10, .026, -.086), (.10, .026, -.086)], .011, 6, 2, cap='flat'), 'steel', 'root', line=.6)
    shell = lambda x, z, y, r=.0185: merge(turned([(0, -.02), (r, -.02), (r, .040), (r * .94, .047), (0, .049)], 9, at=(x, y, z)).zoned('shell'), turned([(r * 1.12, -.02), (r * 1.12, .006), (r * 1.02, .009), (0, .009)], 9, at=(x, y, z)).zoned('brass'))   # noqa: E731
    bullet = lambda x, z, y, r=.0125: turned([(0, -.02), (r, -.02), (r, .034), (r * .84, .044), (r * .80, .052), (r * .52, .070), (0, .080)], 8, at=(x, y, z), zones=['brass', 'brass', 'brass', 'copper', 'copper', 'copper'])   # noqa: E731
    rng = np.random.default_rng(3)
    f.add('front', same([bullet(x, .062, .004 + .008 * (i % 2)) for i, x in enumerate(np.linspace(-.105, .105, 8))]), 'brass', 'b0', line=.6, contact=.5)
    f.add('shells', same([shell(x, .020 + .006 * (i % 2), .012 + .010 * ((i * 2) % 3)) for i, x in enumerate(np.linspace(-.092, .092, 5))]), 'shell', 'b1', line=.7, contact=.5)
    f.add('mags', same([rounded((.030, .098, .052), .005, at=(x, .050 + .014 * (i % 2), -.032), deg=(0, 0, 5 * (i - 1))) for i, x in enumerate((-.062, .0, .066))]), 'dark', 'b2', line=.7, contact=.5)
    f.add('upper', same([T(turned([(0, -.02), (.0115, -.02), (.0115, .018), (.0085, .030), (0, .046)], 7, at=(x, .012, .068), axis=(0, -1, 0))) for x in np.linspace(-.10, .10, 7)]), 'brass', 'lid', line=.6, contact=.4)
    e = T(Mesh(A((-.066, .058, .072)).reshape(1, 3), np.zeros((0, 3), int))).V[0]; f.eye('eyeL', tuple(e + (0, .012, .010)), .034, 'lid', deg=(-6, -4, 0), flat=.85, iris='#ffb21f', pupil=.38, irisr=.60, white='#fff6df', lid='#5a8f2a', lidopen=26, lidtilt=22, glow=.4, veins=4, n=12, dens=1.2)
    f.add('latch', merge(rounded((.046, .056, .014), .004, at=(0, -.040, .087)).zoned('steel'), rounded((.030, .016, .020), .004, at=(0, -.058, .094)).zoned('steel')), 'steel', 'root', line=.7)
    f.coat('green', '#7fb52e', shade='#2c5a3a', hi='#dcf48a', rim='#22d3c6', shine=.12, scuff=.5, grime=.2); f.coat('dark', '#4a3a78', shade='#231548', hi='#a08cf0', shine=.25, scuff=.4, grime=0); f.coat('mouth', '#5c0c34', shade='#2c0420', light=0, line=.4); f.coat('steel', '#cfe3e8', shade='#4a6c9a', shine=.8, grime=0); f.coat('shell', '#ff3f3a', shade='#9c0f3c', hi='#ffb09a', shine=.35, grime=0); f.coat('brass', '#ffce3a', shade='#b2560f', hi='#fff6c0', shine=.7, grime=0); f.coat('copper', '#ff8a4a', shade='#a83a1a', shine=.6, grime=0)

    @f.under
    def _(t):
        x, y, z = t.P.T; m = t.at('green') * (y < 0); t.fill(m * (np.abs(z) > .06) * t.edge(np.abs(y + .076) - .020), '#ffd21f'); t.fill(m * (np.abs(z) > .06) * t.edge(np.abs(y + .076) - .020) * t.bands(x + y, .036, .5), '#3a2a5c'); t.fill(t.at('dark') * (z < -.0) * (y > .0) * (z > -.07) * t.line(np.mod(y, .017) - .0085, .0012), '#8c78d8')

    @f.over
    def _(t):
        t.decal((-.138, -.070, 0), (-1, 0, 0), .11, lambda cv: (cv.put(cv.mask(star((0, 0), 40, 22, 11, 2, jitter=.3)), '#ffd21f'), cv.shape([(0, 24), (12, 8), (9, -18), (-9, -18), (-12, 8)], '#ff3f3a', 2.6)), on='green'); t.decal((.138, -.070, 0), (1, 0, 0), .11, lambda cv: (cv.put(cv.mask(star((0, 0), 40, 22, 11, 2, jitter=.3)), '#ffd21f'), cv.shape([(0, 24), (12, 8), (9, -18), (-9, -18), (-12, 8)], '#ff3f3a', 2.6)), on='green')
        for a, b in (((-.12, -.03, .084), (-.09, -.05, .084)), ((.10, -.11, .084), (.125, -.095, .084)), ((.08, -.115, .084), (.10, -.105, .084))): t.stroke([a, b], .0018, '#f0ffc0', on='green')
    f.clip('idle', 1.8, loop=True, fn=lambda p, t, u: p.rot('lid', 7 * wave(u, 2) + 5 * abs(wave(u, 1))).rot('lidL', 70 * bump(u, .30, .42)).rot('lidR', 70 * bump(u, .30, .42)).move('b0', y=.006 * wave(u, 2, .2)).move('b1', y=.007 * wave(u, 2, .45)).move('b2', y=.007 * wave(u, 2, .7)))
    return f


def pick():
    """The hidden treasure: a glowing guitar pick with a face you do not forget."""
    f = Prop('pick', 'GOLDEN PICK', 'Lost in 1974, still warm.', kind='thing', floor=0, size=.18, height=.18, radius=.07, tris=(300, 2200), tex=512, pen=.0014, accent='#ffd21f', outline=.6, pitch=5.5, light=(-.4, .7, .6), two=2, show=dict(VIEW, close=dict(yaw=14, pitch=6, zoom=1.25), close2=dict(yaw=-150, pitch=16, zoom=1.3), far=6))
    f.bone('root', None, (0, 0, 0)); f.bone('wingL', 'root', (-.050, .020, 0)); f.bone('wingR', 'root', (.050, .020, 0)); [f.bone('s%d' % i, 'root', q) for i, q in enumerate(((-.075, .066, .0), (.080, -.030, .0), (.066, .078, .0)))]
    q = path([(0, -.082, 1), (.034, -.034), (.062, .026), (.052, .060), (0, .070), (-.052, .060), (-.062, .026), (-.034, -.034)], step=.011)[:, :2]; q = q[:-1] if np.linalg.norm(q[0] - q[-1]) < .004 else q
    f.add('pick', plate(q, .018, .006, dome=.007, rings=2), 'gold', 'root', line=1.); f.add('rim', pipe(np.c_[q * 1.02, 0 * q[:, 0]], .0062, 6, 40, closed=True, up=(0, 0, 1)), 'edge', 'root', line=.8, contact=0)
    f.add('hornL', horn((-.032, .064, 0), (-.046, .108, .0), .013, (-.012, 0, 0), 7, 5), 'red', 'root', line=.7); f.mirror('hornL')
    w = lambda k: horn((-.062 + .006 * k, .026 - .016 * k, 0), (-.112 + .012 * k, .062 - .030 * k, 0), .0115, (.006, .012, 0), 5, 5, .55, up=(0, 0, 1))   # noqa: E731
    f.add('wingL', merge(*[w(k) for k in range(3)]), 'white', 'wingL', line=.6, contact=0); f.mirror('wingL')
    f.add('spark', same([merge(plate(np.array([(np.cos(a) * r, np.sin(a) * r) for a, r in zip(np.arange(8) * np.pi / 4, (.016, .0045) * 4)]), .0045, .0012)).at(f.sk.head[f.sk.i('s%d' % i)]) for i in range(3)]), 'white', lambda V: {'s%d' % i: (np.linalg.norm(V - f.sk.head[f.sk.i('s%d' % i)], axis=1) < .03) * 1. for i in range(3)}, line=.5, contact=0)
    f.coat('gold', '#ffc21f', shade='#ff7a1f', hi='#fff6a8', shine=.7, glow=.75, scuff=0, grime=0, ao=.2); f.coat('edge', '#ff8a1f', shade='#c4340f', hi='#ffe04a', shine=.6, glow=.55, scuff=0, grime=0, ao=0); f.coat('red', '#ff3f3a', shade='#a00f3c', shine=.5, glow=.3, grime=0, scuff=0); f.coat('white', '#fffbe0', shade='#ffb84a', shine=.3, glow=.75, grime=0, scuff=0, ao=.2)

    def face(cv):
        for s in (-1, 1): cv.put(cv.mask(ellipse((s * 21, 14), 14.5, 17, )), INK); cv.put(cv.mask(ellipse((s * 21, 13), 11.5, 14)), '#ffffff'); cv.put(cv.mask(ellipse((s * 17, 11), 6.5, 9)), INK); cv.put(cv.mask(ellipse((s * 15, 15), 2.4, 2.8)), '#ffffff'); cv.brush([(s * 38, 36), (s * 22, 33), (s * 7, 24)], 4.2, taper=(.2, .1))
        cv.shape([(-31, -12, 1), (0, -20), (31, -12, 1), (14, -40), (0, -45), (-14, -40)], '#5c0c1a', 2.4)
        for x in (-20, -10, 0, 10, 20): cv.tooth((x, -15 - 4 * (1 - abs(x) / 24)), (x * .9, -30 + abs(x) * .25), 9)

    @f.over
    def _(t): t.decal((0, .006, .01), (0, 0, 1), .118, face, on='gold', depth=.02); t.decal((0, .006, -.01), (0, 0, -1), .118, face, on='gold', depth=.02)
    f.clip('idle', 1.6, loop=True, fn=lambda p, t, u: [p.rot('wingL', 0, 0, 24 * wave(u, 2)), p.rot('wingR', 0, 0, -24 * wave(u, 2)), p.move('root', y=.008 * wave(u, 1)), p.size('root', 1 + .025 * wave(u, 2, .1))] + [p.size('s%d' % i, max(.08, wave(u, 1, i / 3.))).rot('s%d' % i, 0, 0, 90 * u) for i in range(3)])
    return f


def pedestal():
    """A flight case that thinks it is a stage. The thing floats at 1.12."""
    f = Prop('pedestal', 'STAGE CASE', 'Fragile. This side up. Bites.', kind='thing', floor=0, size=1.05, height=1.05, radius=.32, tris=(300, 4200), pen=.0042, accent='#ffd21f', outline=1., pitch=6, open_=.6, light=(-.30, .50, .85), show=dict(views=((0, 6), (35, 14), (90, 6), (180, 8)), close=dict(yaw=20, pitch=20, zoom=1.35), close2=dict(yaw=-40, pitch=45, zoom=1.5, at=(0, .95, 0)), far=6))
    f.bone('root', None, (0, 0, 0)); f.bone('body', 'root', (0, .06, 0)); f.bone('jaw', 'body', (0, .52, 0)); [f.bone('l%d' % i, 'jaw', (0, .985, 0)) for i in range(3)]
    side = lambda y0, y1, n, w: f.add(n, plate([(-w, y0), (w, y0), (w, y1), (-w, y1)], .012, .003, at=(0, 0, .236)), 'black', 'jaw' if y0 > .5 else 'body', line=.8, glow=.42 if y0 > .5 else .22)   # noqa: E731
    f.add('core', merge(rounded((.462, .425, .462), .010, at=(0, .300, 0)).zoned('inside'), rounded((.462, .385, .462), .010, at=(0, .760, 0)).zoned('inside')), 'inside', lambda V: dict(body=(V[:, 1] < .53) * 1., jaw=(V[:, 1] >= .53) * 1.), line=.8, dens=.5)
    side(.105, .500, 'low0', .205); side(.590, .940, 'up0', .205)
    ed = [pipe([(.232, .085, .232), (.232, .512, .232)], .024, 5, 2, cap='flat').zoned('alu'), pipe([(-.232, .505, .232), (.232, .505, .232)], .022, 5, 2, cap='flat').zoned('alu'), pipe([(-.232, .098, .232), (.232, .098, .232)], .022, 5, 2, cap='flat').zoned('alu')]
    f.add('edgeA0', merge(*ed), 'alu', 'body', line=.7, contact=.6, dens=.8); f.add('edgeB0', merge(*[pipe(a, .022, 5, 2, cap='flat') for a in ([(.232, .580, .232), (.232, .945, .232)], [(-.232, .585, .232), (.232, .585, .232)], [(-.232, .945, .232), (.232, .945, .232)])]), 'alu', 'jaw', line=.7, contact=.6, dens=.8)
    f.add('ballA0', merge(globe((.236, .098, .236), .040, 7, 5), globe((.236, .505, .236), .034, 7, 5)), 'steel', 'body', line=.7, dens=.8); f.add('ballB0', merge(globe((.236, .585, .236), .034, 7, 5), globe((.236, .945, .236), .040, 7, 5)), 'steel', 'jaw', line=.7, dens=.8)
    f.add('biteU0', same([horn((x, .574, .212), (x, .580 - L, .230), .034, n=4, rows=3, flat=.7, up=(1, 0, 0)) for x, L in ((-.15, .072), (-.05, .082), (.05, .070), (.15, .082))]), 'bone', 'jaw', line=.6, contact=.3); f.add('biteL0', same([horn((x, .518, .208), (x, .512 + L, .226), .032, n=4, rows=3, flat=.7, up=(1, 0, 0)) for x, L in ((-.10, .066), (0, .072), (.10, .062))]), 'bone', 'body', line=.6, contact=.3)
    f.add('wheel0', turned([(0, -.020), (.040, -.020), (.046, -.012), (.046, .012), (.040, .020), (0, .020)], 9, at=(.17, .046, .17), axis=(1, 0, 0)), 'red', 'root', line=.7, dens=.8)
    for k in (1, 2, 3):
        for n, b in (('low', 'body'), ('up', 'jaw'), ('edgeA', 'body'), ('edgeB', 'jaw'), ('ballA', 'body'), ('ballB', 'jaw'), ('biteU', 'jaw'), ('biteL', 'body'), ('wheel', 'root')): f.again(n + '0', n + str(k), b, deg=(0, 90 * k, 0))
    f.add('top', turned([(.0, .952), (.215, .952), (.232, .962), (.232, .988), (.205, .996), (.150, .990), (0, .990)], 20, zones=['alu', 'alu', 'red', 'red', 'velvet', 'velvet']), 'red', 'jaw', line=.8)
    f.add('lamps', same([globe((np.sin(a) * .216, 1.004, np.cos(a) * .216), (.0215, .0215, .0215), 7, 5) for a in np.arange(12) * TAU / 12]), 'lamp', lambda V: {'l%d' % i: (np.round(np.mod(np.arctan2(V[:, 0], V[:, 2]), TAU) / (TAU / 12)).astype(int) % 3 == i) * 1. for i in range(3)}, line=.5, contact=.5)
    f.coat('black', '#6a2fb4', shade='#2c1260', hi='#c49cff', shine=.12, scuff=.45, grime=.35); f.coat('inside', '#3a0a44', light=0, shade='#1c0424'); f.coat('alu', '#d6e2ea', shade='#5a6ca4', shine=.6, scuff=.3, grime=.1); f.coat('steel', '#ffc62e', shade='#a84f10', shine=.75, grime=0); f.coat('bone', '#fff4d8', shade='#e0a860', shine=.4, grime=0, ao=.4); f.coat('red', '#ff3f6e', shade='#a00f4a', shine=.3, grime=0); f.coat('velvet', '#ff8a1f', shade='#c43a1a', light=.3, shine=0, grime=0, glow=.25); f.coat('lamp', '#fff2a0', shade='#ffb21f', glow=1., shine=.6, grime=0, scuff=0, ao=0)

    def look(cv):
        for s in (-1, 1):
            cv.shape([(s * 40, 2), (s * 30, 21), (s * 12, 17), (s * 8, -6), (s * 22, -15)], '#fff6df', 2.6); cv.put(cv.mask(ellipse((s * 21, 0), 8.5, 11)), '#ff8a1f'); cv.put(cv.mask(ellipse((s * 21, 0), 3.2, 10)), INK); cv.put(cv.mask(ellipse((s * 18, 5), 2.2)), '#ffffff'); cv.shape([(s * 46, 32, 1), (s * 26, 30), (s * 5, 12, 1), (s * 8, 24), (s * 28, 40)], '#ffd21f', 2.2)
        cv.shape([(-5, -14), (0, -10), (5, -14), (0, -20)], INK, 1.)

    def star_(cv): cv.put(cv.mask(star((0, 0), 46, 24, 5, 1, jitter=0, deg=-90)), '#ffd21f'); cv.put(cv.mask(star((0, 0), 30, 15, 5, 1, jitter=0, deg=-90)), '#ff3f6e')

    @f.over
    def _(t): t.decal((0, .765, .24), (0, 0, 1), .40, look, on='up0', depth=.03); t.decal((0, .300, .24), (0, 0, 1), .26, star_, on='low0', depth=.03); [t.stroke([a, b], .0036, '#c49cff', on=('low0', 'up0')) for a, b in (((-.17, .16, .24), (-.11, .21, .24)), ((.13, .43, .24), (.18, .47, .24)), ((.15, .41, .24), (.185, .435, .24)), ((-.19, .47, .24), (-.15, .45, .24)))]
    f.clip('idle', 1.5, loop=True, fn=lambda p, t, u: [p.move('jaw', y=.007 * wave(u, 2)), p.rot('jaw', 0, 0, .8 * wave(u))] + [p.size('l%d' % i, 1, 1, 1).move('l%d' % i, y=.010 * max(0, wave(u, 1, i / 3.))) for i in range(3)])
    return f


if __name__ == '__main__': globals()[ID]().main()

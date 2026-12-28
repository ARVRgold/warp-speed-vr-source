"""Things of floor 5 (DEEP CUTS) that came with 0.5.1: python props/scene5b.py <id> [--draft] [--look] [--install]
eelcork   the plug in the hole of a moray that is gone. The middle of the hole is the origin, it looks out of the hole along +Z.
maw       the mouth of THE ANGLER from inside, round somebody who sits on the tongue. The origin is that person's eye; he looks along +Z at the backs of the teeth and out between them."""
from scene5 import *                                                                                                              # noqa: F401,F403
from scene5 import T
from _scene import IT, scene, main, Z
from foekit import turned, pipe, rounded, same, merge, sheet, horn, globe, wire, Chain
import numpy as np
V3 = lambda *q: np.array(q, float); TAU = 2 * np.pi                                                                                # noqa: E731


@scene
def eelcork():
    """Somebody lived here."""
    f = T('eelcork', 1.4, 'shut', height=1.4, tex=512, pen=.0070, light=(-.4, .65, .65), tris=(300, 1500), show=dict(views=((0, 0), (35, 12), (70, 8), (20, 40)), more=[dict(clip='shut', t=.10, yaw=40, pitch=10), dict(clip='shut', t=.24, yaw=40, pitch=10)]))
    f.bone('all', 'root', (0, 0, 0)); f.bone('wire', 'all', (0, 0, .30))
    f.add('cork', turned([(0, -.34), (.50, -.34), (.545, -.30), (.565, 0.0), (.655, .05), (.690, .10), (.690, .27), (.640, .335), (.50, .350), (0, .350)], 22, zones=['cork'] * 7 + ['top'] * 2, **Z), 'cork', 'all', contact=.4, dens=.8)
    # the wire of a bottle, round it and over it
    f.add('ring', pipe([(np.sin(a) * .705, np.cos(a) * .705, .13) for a in np.arange(18) / 18 * TAU], .026, 5, 20, closed=True, up=(0, 0, 1)), 'wire', 'wire', contact=.3)
    f.add('bows', same([pipe([(np.sin(a) * .705, np.cos(a) * .705, .13), (np.sin(a) * .700, np.cos(a) * .700, .29), (np.sin(a) * .60, np.cos(a) * .60, .375), (np.sin(a) * .05, np.cos(a) * .05, .362)], .022, 5, 7, cap='flat') for a in np.arange(4) / 4 * TAU + .3]), 'wire', 'wire', contact=.3)
    # two strips of sticking plaster: this one is dealt with
    P = lambda a: (lambda c, s: [tuple(np.array([x * c - y * s, x * s + y * c])) for x, y in ((-.40, -.105), (.40, -.105), (.44, -.06), (.44, .06), (.40, .105), (-.40, .105), (-.44, .06), (-.44, -.06))])(np.cos(a), np.sin(a))      # noqa: E731
    for i, a in enumerate((.62, -.70)): f.add('tape%d' % i, plate(P(a), .022, .006, at=(0, 0, .396 + .020 * i)), 'tape%d' % i, 'all', contact=.25, line=.8)
    f.coat('cork', '#e0a05a', shade='#9a4e34', hi='#ffe0a8', shine=.05, grime=.1, scuff=.2); f.coat('top', '#f0b870', shade='#b8683c', hi='#ffeabc', shine=.05, grime=0); f.coat('wire', '#ffd23a', shade='#c8661a', hi='#fff6b8', shine=.5, grime=0, glow=.2); f.coat('tape0', '#ff9a8a', shade='#c84a6a', hi='#ffe0d0', shine=.1, grime=0, glow=.25); f.coat('tape1', '#ffb4a0', shade='#d05a70', hi='#fff0e4', shine=.1, grime=0, glow=.25)

    @f.under
    def pores(t):
        m = t.at('cork', 'top') if False else t.at('cork') + t.at('top'); g = t.noise(11, 3, 2); h = t.noise(26, 7, 2); t.fill(m * (g > np.quantile(g, .80)), '#c87c48'); t.fill(m * (h > np.quantile(h, .94)), '#8a4a34')
        for i, a in enumerate((.62, -.70)): c, s = np.cos(a), np.sin(a); u, v = t.P[:, 0] * c + t.P[:, 1] * s, -t.P[:, 0] * s + t.P[:, 1] * c; t.fill(t.at('tape%d' % i) * t.edge(np.maximum(np.abs(u) - .13, np.abs(v) - .072)), '#fff0dc')

    f.clip('idle', 1.0, loop=True, fn=lambda p, t, u: p)

    def shut(p, t, u):                                                                                                            # out of the dark it comes like a hammer: in, squashed, and it sits
        z = key(t, (0, 1.6), (.16, -.10, 'in'), (.26, .05), (.40, 0)); q = bump(t, .13, .42); p.move('all', z=z); p.size('all', 1 + .16 * q, 1 + .16 * q, 1 - .30 * q); p.rot('all', 0, 0, 130 * (1 - ramp(t, 0, .18)) + 6 * q * np.sin(t * 60)); p.size('wire', 1 + .10 * q)
    f.clip('shut', .5, fn=shut, events=dict(shut=.16)); return f


@scene
def maw():
    """Nobody has written a review from here yet."""
    f = T('maw', 5.2, 'mouth', height=3., tex=2048, pen=.0105, light=(.1, .35, .93), tris=(3000, 9800), show=dict(clip='mouth', views=((180, 0), (150, 10)), more=[]))
    HZ = -1.35                                                                                                                    # the hinge, behind the ears of whoever sits here
    f.bone('all', 'root', (0, 0, 0)); f.bone('up', 'all', (0, 0, HZ)); f.bone('low', 'all', (0, 0, HZ)); f.bone('tongue', 'low', (0, -1.0, -.9)); f.bone('tongue1', 'tongue', (0, -.95, .7)); f.bone('uvula', 'up', (0, .78, -1.75)); f.bone('rod', 'all', (0, 1.9, 3.0)); f.bone('mic', 'rod', (0, 1.9, 4.6))
    RX, RZ, UPY, LOWY = 2.05, 2.30, 1.18, 1.30; A = np.radians(152)

    def shell(top):
        def g(u, v):
            a = (u - .5) * 2 * A; e = v * np.pi / 2 * .999; c = np.cos(e) ** .75; x, z = np.sin(a) * RX * c, np.cos(a) * RZ * c; r = .045 * np.sin(z * 8.5 + .6 * np.cos(x * 2)) * ss(.12, .5, v) * (np.abs(x) > .10 if top else 1) + .10 * np.exp(-(x / .10) ** 2) * ss(.2, .6, v) * (-1 if top else 0)
            return np.stack([x, (UPY * np.sin(e) - r if top else -LOWY * np.sin(e) + r * .5), z], -1)
        return g
    f.add('palate', sheet(shell(True), 42, 12, .07), 'palate', 'up', contact=0, dens=.9); f.add('floor', sheet(shell(False), 38, 10, .07), 'floor', 'low', contact=0, dens=.7)
    edge = lambda a, k=1.: V3(np.sin(a) * RX * k, 0, np.cos(a) * RZ * k)                                                            # noqa: E731
    path = np.linspace(-A * .92, A * .92, 31)
    f.add('gumU', pipe([edge(a, .985) + (0, .10 + .035 * np.sin(a * 13), 0) for a in path], .150, 8, 44, up=(0, 1, 0)), 'gum', 'up', contact=.15); f.add('gumL', pipe([edge(a, 1.0) + (0, -.11 + .035 * np.sin(a * 11 + 1), 0) for a in path], .165, 8, 44, up=(0, 1, 0)), 'gum', 'low', contact=.15)
    g = np.random.default_rng(12); LU = (.42, .66, .50, .82, .58, .92, .62, .78, .54, .86, .50, .68, .44); LL = (.50, .74, .56, .96, .62, .80, 1.02, .66, .90, .58, .72, .46)
    AU, AL = np.radians(np.linspace(-112, 112, 13)), np.radians(np.linspace(-104, 104, 12))
    f.add('teethU', merge(*[horn(edge(a, .97) + (0, .10, 0), edge(a + g.uniform(-.03, .03), .90) + (0, -L * .74, 0), .125 + .06 * L, tuple(edge(a) * .03), 7, 5, .82) for a, L in zip(AU, LU)]), 'gold', 'up', contact=.25, dens=1.1)
    f.add('teethL', merge(*[horn(edge(a, 1.02) + (0, -.12, 0), edge(a + g.uniform(-.03, .03), 1.05) + (0, L * .74, 0), .130 + .06 * L, tuple(edge(a) * -.03), 7, 5, .82) for a, L in zip(AL, LL)]), 'gold', 'low', contact=.25, dens=1.1)
    TG = lambda V: (lambda k: dict(tongue=1 - k, tongue1=k))(ss(-.4, .8, V[:, 2]))                                                 # noqa: E731
    f.add('tongue', globe((0, -1.06, .30), (1.08, .30, 1.62), 22, 12), 'tongue', TG, contact=.3)
    # threads of spit between the jaws: they stretch, and one looks through them
    for i, (a, r) in enumerate(((-.62, .015), (-.20, .009), (.47, .018), (.95, .012), (-1.15, .014))): q = edge(a, .90); f.add('spit%d' % i, pipe([q + (0, .12, 0), q + (.015, .02, 0), q + (.02, -.10, .01), q + (0, -.22, 0)], [r * 1.9, r, r, r * 2.1], 6, 7), 'spit', lambda V: dict(up=ss(-.20, .10, V[:, 1]), low=1 - ss(-.20, .10, V[:, 1])), line=.4, contact=0)
    # the way down, behind: folds that get narrower and redder, and the little bell in front of it
    def gullet(u, v): a = u * TAU; r = np.interp(v, [0, .16, .32, 1], [1.95, 1.25, .80, .42]) * (1 + .07 * np.sin(v * 26)); return np.stack([-np.sin(a) * r * 1.15, -.10 - .75 * v ** 1.6 + np.cos(a) * r * np.interp(v, [0, .2], [.72, .95]), -1.30 - 2.7 * v], -1)
    f.add('gullet', sheet(gullet, 20, 12, .06, close_u=True), 'gullet', 'all', contact=0, dens=.6); f.add('deep', globe((0, -.85, -4.0), (.55, .52, .10), 12, 5), 'deep', 'all', contact=0); f.add('uvula', merge(pipe([(0, .95, -1.75), (0, .62, -1.72), (0, .42, -1.70)], [.10, .075, .10], 8, 5), globe((0, .32, -1.70), (.15, .17, .15), 10, 7)), 'gum', Chain(['uvula'], (0, .2, -1.7)), contact=.2)
    # and out there hangs what he fishes with
    f.add('line', wire([(0, 2.6, 3.0), (0, 2.2, 4.1), (0, 1.75, 4.55), (0, 1.0, 4.6), (0, .30, 4.6)], [.05, .035, .020, .016, .016], 5, 12), 'rod', lambda V: (lambda k: dict(rod=1 - k, mic=k))(1 - ss(1.6, 2.0, V[:, 1])), contact=0)
    f.add('grill', globe((0, .12, 4.60), (.23, .23, .23), 12, 8), 'grill', 'mic'); f.add('micb', pipe([(0, -.08, 4.60), (0, -.11, 4.60), (0, -.62, 4.60)], [.15, .135, .090], 9, 5), 'gold', 'mic')

    N = dict(grime=0, scuff=0, ao=0, crease=0)
    f.coat('palate', '#b82a98', shade='#4a0a62', hi='#ff9ae0', dots=.7, shine=0, light=0, glow=.20, **N); f.coat('floor', '#8a1a80', shade='#30064a', hi='#e070d0', dots=.7, shine=0, light=0, glow=.14, **N); f.coat('gum', '#ff62b8', shade='#a01a80', hi='#ffd8f0', shine=.45, glow=.24, **N)
    f.coat('gold', '#ffc62a', shade='#b04a1a', hi='#fffbd0', shine=.6, glow=.30, **N); f.coat('tongue', '#ff6aa8', shade='#a01a70', hi='#ffd8e8', shine=.35, glow=.22, **N); f.coat('spit', '#c8fff0', shade='#6ad0d8', shine=.8, glow=.55, **N); f.coat('gullet', '#6a0a50', shade='#1a0230', hi='#ff5a9a', shine=.10, glow=.30, **N); f.coat('deep', '#1a0210', light=0, glow=.3, **N); f.coat('rod', '#ff9a5a', shade='#a03a3a', glow=.3, **N); f.coat('grill', '#fff0a0', shade='#e89a1a', hi='#ffffff', glow=1., **N)

    @f.under
    def flesh(t):
        P = t.P; p = t.at('palate'); x, y, z = P[:, 0], P[:, 1], P[:, 2]; w = z + .30 * np.abs(x) + .05 * np.sin(x * 9); t.fill(p * t.edge(.12 - np.abs(np.mod(w / .37, 1) - .5) * .37) * (np.abs(x) > .06) * ss(-1.7, -.9, z), '#7a1480'); t.fill(p * t.line(x + .02 * np.sin(z * 7), .030), '#ff8ad8')
        for m, c, seed in ((p, '#e050b8', 4), (t.at('floor'), '#b83098', 9)): t.fill(m * (t.noise(2.6, 3, seed) > .62) * .8, c)
        t.fill(t.at('floor') * t.bands(np.arctan2(x, z) * 1.6, .34, .16), '#5a0c68')
        for zone in ('palate', 'floor'): t.fill(t.at(zone) * ss(-.5, -1.9, z) * .85, '#2a0440')
        T_ = t.at('tongue'); t.fill(T_ * t.edge(np.abs(x) - .045 - .012 * np.sin(z * 6)) * (y > -1.05), '#c02a80'); rng = np.random.default_rng(3); t.spots(150, .040, '#ff9cc8', on='tongue')
        t.fill(t.at('gullet') * t.bands(z, .30, .4, .02), '#a01860'); t.fill(t.at('gullet') * ss(-2.4, -3.9, z), '#ff3a5a')
        G = t.at('gold'); t.fill(G * (t.noise(5, 2, 7) > .66), '#e89a1a'); t.fill(t.at('grill') * t.bands(y + x, .05, .4), '#ffc62a')

    def jaws(p, k): p.rot('up', -.42 * k); p.rot('low', .58 * k); return p

    def alive(p, t): p.rot('tongue1', 5 * np.sin(t * 2.3)); p.move('tongue1', y=.035 * np.sin(t * 2.9)); p.rot('uvula', 9 * np.sin(t * 5), 0, 6 * np.sin(t * 3.7)); p.rot('mic', 7 * np.sin(t * 2.1), 0, 9 * np.sin(t * 1.7)); p.rot('rod', 2.5 * np.sin(t * 1.3)); return p
    f.clip('idle', 2.0, loop=True, fn=lambda p, t, u: jaws(alive(p, u * TAU), 38 + 2 * np.sin(u * TAU)))

    def mouth(p, t, u):                                                                                                            # shut; he opens to see what he caught; two bites; then the tongue lifts and pushes
        k = float(key(t, (0, 2), (.25, 2), (.95, 47, 'back'), (2.05, 43), (2.22, 11, 'in'), (2.32, 15), (2.75, 33, 'out'), (3.05, 31), (3.22, 7, 'in'), (3.32, 11), (3.75, 22, 'out'), (4.25, 19), (5.0, 1, 'in'), (5.4, 1))); jaws(alive(p, t * 1.4), k + 1.2 * np.sin(t * 21) * bump(t, 1.0, 2.0)); s = ramp(t, 3.9, 5.1); p.move('tongue', y=.30 * s, z=-.10 * s); p.rot('tongue', -13 * s); p.rot('tongue1', -10 * s); b = bump(t, 2.10, 2.5) + bump(t, 3.10, 3.5); p.move('tongue1', y=-.06 * b)
    f.clip('mouth', 5.4, fn=mouth, events={'open': .30, 'bite': 2.20, 'chew': 3.20, 'gulp': 4.60}); f.point('mic', 'mic', (0, .12, 4.6), model=True); f.point('throat', 'all', (0, -.2, -2.6), model=True); return f


if __name__ == '__main__': main()

"""Things of floor 5 (DEEP CUTS): python props/scene5.py <id> [--draft] [--look] [--install]     `all` instead of <id> builds every one.
Origin at the bottom: fins, scooter, oyster, doors; the tuning fork has it in the middle of the grip, the sock where it comes out of the hole; everything else in the middle. All look along +Z. Yellow = grab or turn, hot red glow = shoot."""
from _scene import *                                                                                                              # noqa: F401,F403
from foekit_anim import rot
from foekit import extrude, horn, turned, ring, spring, sheet, teeth, wire, links, same, Sculpt, ell, cone, ball, box, torus, tube, look, solid, star, cyl
import numpy as np
F5 = 6; V3 = lambda *q: np.array(q, float); HOT = dict(shade='#c4001c', hi='#ffe0a8', glow=.95, ao=.10, crease=.2, line=.5, grime=0, scuff=0, shine=.25, dots=.6, solid=.2)       # noqa: E731
CLOSE = lambda y, z=.9, yaw=24, pitch=8: dict(yaw=yaw, pitch=pitch, zoom=z, at=(0, y, 0))                                            # noqa: E731
ARCS = lambda R, r, n, m, k=9, z=0.: same([pipe([(np.sin(b) * R, np.cos(b) * R, z) for b in np.linspace(a - .010, a + TAU / k + .011, m)], r, n, m, cap='flat', up=(0, 0, 1)) for a in np.arange(k) / k * TAU])       # noqa: E731
ARC = lambda R, a, b, n, z=0.: [(np.sin(q) * R, np.cos(q) * R, z) for q in np.radians(np.linspace(a, b, n))]                       # noqa: E731


def T(id, size, need='', tex=1024, pen=None, tris=(300, 7000), **kw): return S(id, size, F5, need, tex=tex, pen=pen or max(.0022, size * .0058), tris=tris, outline=kw.pop('outline', .9 if size > .8 else .6), **kw)


def bob(p, t, u, y=.02, a=6, b='all'): return p.move(b, y=y * wave(u, 1)).rot(b, 0, a * wave(u, 1, .2), 2.5 * wave(u, 1, .4))


def disk(p, r, z0, z1, n=16, b=.006): return turned([(0, z0), (r, z0), (r + b, z0 + b), (r + b, z1 - b), (r, z1), (0, z1)], n, at=p, **Z)


# ================================================================================================ what you find
@scene
def fins():
    """A pair of swim fins that were hot rods in a former life."""
    f = T('fins', .52, light=(-.35, .6, .72), tris=(300, 6000)); f.bone('all', 'root', (0, .06, 0)); D = {}
    for s, q in ((-1, 'L'), (1, 'R')): f.bone('fin' + q, 'all', (s * .115, .06, 0)); f.bone('tip' + q, 'fin' + q, (s * .125, .26, .0))
    O = Comicpts([(-.050, .15, 1), (-.085, .30), (-.112, .47, 1), (-.055, .495), (-.030, .455, 1), (.0, .515), (.030, .455, 1), (.060, .500), (.112, .47, 1), (.085, .30), (.050, .15, 1)], 4)
    W = lambda V: (lambda h: {'tipL': h, 'finL': 1 - h})(ss(.20, .40, V[:, 1]))                                                   # noqa: E731
    bend = lambda V: np.stack([V[:, 0] - .125, V[:, 1], V[:, 2] - .10 * np.clip(V[:, 1] - .16, 0, 1) - .55 * np.clip(V[:, 1] - .24, 0, 1) ** 2 + .06 * (V[:, 0] / .1) ** 2 * .35], 1)      # noqa: E731
    B = plate(O, .014, .004, rings=3).warp(bend); f.add('bladeL', B, 'blade', W, dens=1.2)
    f.add('ribsL', merge(*[pipe([(x * .78, .13, .010), (x * .95, .28, .014), (x * 1.18, .455, .010)], [.017, .013, .006], 6, 8).warp(bend) for x in (-.070, .070)]), 'rail', W, contact=.5)
    M = Sculpt(res=.0040, zone='shoe', bone='finL'); M.add(ell((-.118, .130, .010), (.058, .092, .046))).add(cone((-.118, .070, .006), (-.118, .045, .002), .050, .044), .02).cut(ell((-.118, .040, .040), (.036, .062, .040)), .008, 'in'); M.welt(ell((-.118, .040, .040), (.043, .069, .046)), .004, .006); f.sculpt('shoeL', M, tris=760, weights='finL')
    f.add('strapL', pipe([(-.170, .085, .010), (-.172, .035, .044), (-.118, .012, .066), (-.064, .035, .044), (-.066, .085, .010)], .0095, 6, 13, flat=1.7, up=(0, 1, 0)), 'strap', 'finL', contact=.4); f.add('buckL', same([rounded((.016, .028, .026), .005, at=(x, .055, .032)) for x in (-.174, -.062)]), 'gold', 'finL', contact=.4)
    f.add('pipeL', same([pipe([(-.118 + s * .044, .165, .038), (-.118 + s * .064, .110, .046), (-.118 + s * .078, .055, .030)], [.010, .011, .014], 7, 6, cap='flat') for s in (-1, 1)]), 'chrome', 'finL', contact=.4); f.add('capL', same([globe((-.118 + s * .019, .188 + .012 * k, .036 - .006 * k), (.011, .011, .009), 8, 5) for k, s in ((0, -1), (0, 1))]), 'chrome', 'finL', contact=.3)
    f.mirror('bladeL', 'ribsL', 'shoeL', 'strapL', 'buckL', 'pipeL', 'capL')
    f.coat('blade', '#2436c8', shade='#101470', hi='#90a8ff', shine=.15, grime=0); f.coat('rail', '#ffce1a', shade='#c8601a', hi='#fff6b0', shine=.3, grime=0); f.coat('shoe', '#ff3a5a', shade='#8a0c4a', hi='#ffc0c8', shine=.35, grime=0); f.coat('in', '#2a0c30', shade='#14041c', line=0); f.coat('strap', '#28d8d0', shade='#146a94', hi='#d0fff4', shine=.2); f.coat('gold', '#ffce1a', shade='#c8601a', shine=.5); f.coat('chrome', '#e4ecfc', shade='#5a6294', shine=.6, grime=0)

    @f.under
    def flames(t):
        m = t.at('blade'); x, y = np.abs(t.P[:, 0]) - .125, t.P[:, 1]; w = .012 * np.sin(y * 34); tongue = lambda k: .50 - .06 * k + .055 * np.cos((x + w) * TAU / .066) - 1.3 * np.abs(x + w) - .025 * k * np.cos((x + w) * TAU / .066)     # noqa: E731
        for k, c in ((0, '#ff3a1a'), (.9, '#ff8a1a'), (1.9, '#ffd21a'), (2.9, '#fff6b8')): t.fill(m * t.edge(y - tongue(k)), c)

    def swim(p, t, u):
        bob(p, t, u, .010, 8); p.move('all', y=.03)
        for q, s in (('L', -1), ('R', 1)): h = u + (.5 if s > 0 else 0); p.rot('fin' + q, 9 * wave(h, 1), s * 5, s * -7); p.rot('tip' + q, 26 * wave(h, 1, -.16), 0, 0)
    f.clip('idle', 2.0, loop=True, fn=swim); return f


@scene
def oyster():
    """It sleeps on what it swallowed. Pull the yellow handle."""
    f = T('oyster', 1.4, 'open', height=.8, tex=1024, pen=.0062, light=(-.4, .72, .56), tris=(300, 7000), open_=.8, show=dict(more=[dict(clip='open', t=.8, yaw=0, pitch=14, zoom=1.), dict(clip='open', t=.8, yaw=30, pitch=34, zoom=1.2)])); f.bone('low', 'root', (0, .15, 0)); f.bone('lid', 'root', (0, .24, -.46)); f.bone('grip', 'lid', (0, .30, .56)); f.bone('tongue', 'low', (0, .20, 0))
    NR = 11; rim = lambda a: 1 + .075 * (.5 + .5 * np.cos(a * NR)) - .22 * np.exp(-((np.abs(np.mod(a, TAU) - np.pi)) / .55) ** 2)       # noqa: E731   a = 0 at the front
    def shell(prof, n=44):                                                                                                        # noqa: E306  profile of (share of the rim, y), ribs fade towards the middle
        P = np.array(prof, float); A = np.arange(n) / n * TAU; V, F = [], []
        for k, (r, y) in enumerate(P):
            for a in A: q = r * (1 + (rim(a) - 1) * min(1, max(0, r)) ** 1.5); V.append((np.sin(a) * q * .66, y + .030 * r ** 3 * np.cos(a * NR) * (1 if y > .1 else .4) + .035 * r * r * np.cos(a), np.cos(a) * q * .60))
        for k in range(len(P) - 1):
            for i in range(n): a, b, c, d = k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i; F += [(a, b, c), (a, c, d)]
        return Mesh(np.array(V), np.array(F))
    def z(m, k, n, N1, N2):                                                                                                       # noqa: E306  outside, lip, inside by row
        r = np.arange(len(m.F)) // (2 * n); m.zone = [('shell' if i < k else ('lip' if i < k + 3 else 'nacre')) for i in r]; return m
    LOW = [(.004, .02), (.35, .0), (.66, .035), (.90, .13), (.985, .215), (1.0, .245), (.975, .262), (.94, .250), (.86, .20), (.60, .135), (.30, .115), (.004, .110)]
    LID = [(.004, .245), (.30, .250), (.60, .262), (.86, .278), (.94, .270), (.975, .268), (1.0, .285), (.99, .315), (.92, .42), (.72, .53), (.42, .615), (.18, .64), (.004, .645)]
    f.add('low', solid(z(shell(LOW), 4, 44, 0, 0)), 'shell', 'low', dens=.9); m = shell(LID); r = np.arange(len(m.F)) // 88; m.zone = ['nacre' if i < 4 else ('lip' if i < 7 else 'shell') for i in r]; f.add('lid', solid(m), 'shell', 'lid', dens=1.)
    f.add('hinge', merge(pipe([(-.24, .25, -.50), (0, .26, -.545), (.24, .25, -.50)], .050, 8, 7), *[ring((x, .255, -.525), .052, .014, 12, 5, (0, 0, 90)) for x in (-.13, .13)]), 'horn', 'low', contact=.5)
    T_ = Sculpt(res=.013, zone='meat', bone='tongue'); T_.add(ell((0, .175, .02), (.47, .085, .40))).add(ell((0, .205, .30), (.26, .070, .16)), .06).cut(ell((0, .285, .02), (.34, .075, .15)), .04); T_.groove(tube([(0, .30, -.30), (0, .25, .42)], .001), .012, .014); f.sculpt('tongue', T_, tris=620, weights='tongue', contact=0); f.get('lid').contact = 0; f.get('low').contact = 0
    f.add('grip', merge(pipe([(-.150, .370, .535), (-.150, .385, .690), (-.090, .390, .735), (.090, .390, .735), (.150, .385, .690), (.150, .370, .535)], .034, 9, 19, cap='flat'), *[disk((x, .372, .545), .056, 0, .030, 12) for x in (-.15, .15)]), 'yellow', 'grip', contact=.5); f.add('tape', same([pipe([(x - .052, .390, .735), (x + .052, .390, .735)], .040, 9, 2, cap='flat') for x in (0,)]), 'tape', 'grip', contact=.4)
    f.eye('eyeL', (-.205, .475, .400), .092, 'lid', deg=(-20, -14, 0), flat=.8, iris='#ff5a9a', pupil=.42, irisr=.62, lid='#ff8a4a', lidopen=-6, lidtilt=6, low='#ff8a4a', lowopen=8, glow=.35, n=12)
    B = [((-.44, .43, .18), (-.6, .7, .3), .055), ((-.50, .36, .04), (-.8, .5, .1), .042), ((.42, .47, .10), (.6, .8, .2), .060), ((.50, .37, .22), (.8, .5, .3), .040), ((.12, .625, -.12), (.1, 1, -.1), .050)]
    f.add('barn', same([turned([(0, -.02), (r, -.02), (r * .62, r * .9), (r * .40, r * .9), (r * .34, r * .4), (0, r * .4)], 8, at=p, axis=d) for p, d, r in B]), 'barn', 'lid', contact=.5)
    f.add('weed', same([pipe([p, V3(*p) + V3(dx * .4, .10, .02), V3(*p) + V3(dx, .16, .07), V3(*p) + V3(dx * 1.5, .10, .10)], [.020, .026, .020, .006], 5, 7, flat=2.4, up=(0, 0, 1)) for p, dx in (((.28, .55, -.04), .10), ((.24, .57, -.10), .02), ((-.34, .52, -.08), -.10))]), 'weed', 'lid', contact=.4, wobble=.5)
    f.coat('shell', '#5a4ad8', shade='#231a78', hi='#b8b0ff', rim='#1a4a9a', shine=.06, dots=1.); f.coat('lip', '#ff7ab8', shade='#a02a8a', hi='#ffe0f0', shine=.2); f.coat('nacre', '#ffe0f2', shade='#e0a0e8', hi='#ffffff', shine=.4, glow=.55, grime=0, ao=.12, crease=.4); f.coat('horn', '#ffb03a', shade='#a8481c', shine=.2); f.coat('meat', '#ff6a9a', shade='#b0246a', hi='#ffd0e0', shine=.5, grime=0, ao=.1, glow=.3); f.coat('yellow', '#ffd61a', shade='#d8781a', hi='#fffac0', shine=.35, glow=.45, grime=0, scuff=0); f.coat('tape', '#ff4a2a', shade='#a01a3a', shine=.1); f.coat('barn', '#e8dcd0', shade='#8a6a9c', hi='#ffffff'); f.coat('weed', '#30c878', shade='#0f6a5a', hi='#c0ffb0')
    f.coats_['lidL'].shine = .2

    @f.under
    def pat(t):
        m = t.at('shell'); a = np.arctan2(t.P[:, 0], t.P[:, 2]); r = np.hypot(t.P[:, 0] / .66, t.P[:, 2] / .60); w = .035 * (t.noise(5, 2, 3) - .5) + .020 * np.cos(a * NR); t.fill(m * t.bands(r + w, .20, .42), '#3a9ad8'); t.fill(m * (np.mod(r + w, .20) < .022), '#e8c8ff'); t.spots(26, .016, '#ffd0a0', on='shell', seed=4)

    @f.over
    def ink(t):
        t.stroke([(-.32, .60, .40), (-.20, .625, .40), (-.09, .575, .46)], w=.014, on='shell'); t.stroke([(.09, .575, .46), (.20, .625, .40), (.32, .60, .40)], w=.014, on='shell')

    def zzz(p, t, u): k = max(0, wave(u, 1)); p.rot('lid', -2.6 * k, 0, 0); p.rot('grip', 5 * wave(u, 2) * k, 0, 0); p.rot('lidL', 2 * k); p.rot('lidR', 2 * k); p.size('tongue', 1, 1 + .05 * k, 1)
    f.clip('idle', 2.6, loop=True, fn=zzz)

    def opn(p, t, u):
        k = key(t, (0, 0), (.10, -.03, 'out'), (.50, 1.06, 'back'), (.62, .97), (.72, 1.01), (.8, 1)); p.rot('lid', -74 * k, 0, 0); p.rot('grip', -14 * bump(t, .02, .5), 0, 0); [p.rot(n, -52 * ramp(t, .10, .34)) for n in ('lidL', 'lidR')]; [p.rot(n, 30 * ramp(t, .10, .34)) for n in ('lowL', 'lowR')]; p.size('tongue', 1 + .04 * bump(t, .3, .8), 1 + .55 * bump(t, .22, .60) - .12 * bump(t, .5, .8), 1); p.move('low', y=-.012 * bump(t, .3, .6))
    f.clip('open', .8, fn=opn, events=dict(open=.30)); f.point('handle', 'grip', (0, .39, .735), model=True); f.point('lie', 'tongue', (0, .25, .02), model=True); return f


@scene
def wheel():
    """Turn me. Really."""
    f = T('wheel', .8, height=.8, pen=.0046, light=(-.4, .65, .65), tris=(300, 6000)); f.bone('base', 'root', (0, 0, -.10)); f.bone('wheel', 'base', (0, 0, 0)); N = 5
    f.add('rim', pipe([(np.sin(a) * .345, np.cos(a) * .345, 0) for a in np.arange(30) / 30 * TAU], .036, 9, 40, closed=True, up=(0, 0, 1)), 'yellow', 'wheel', dens=1.1)
    f.add('grips', same([pipe([(np.sin(a) * .345, np.cos(a) * .345, 0) for a in np.linspace(b - .16, b + .16, 6)], [.040, .049, .044, .044, .049, .040], 9, 9, cap='flat', up=(0, 0, 1)) for b in (np.arange(N) + .5) / N * TAU]), 'red', 'wheel', contact=.5)
    f.add('spokes', same([pipe([(np.sin(a) * .088, np.cos(a) * .088, .028), (np.sin(a + .10) * .19, np.cos(a + .10) * .19, .040), (np.sin(a) * .335, np.cos(a) * .335, .004)], [.040, .026, .032], 7, 8, flat=.75, up=(0, 0, 1)) for a in np.arange(N) / N * TAU]), 'yellow', 'wheel', contact=.6)
    f.add('hub', turned([(0, -.05), (.090, -.05), (.104, -.03), (.108, .045), (.094, .072), (.078, .078), (.074, .066), (.030, .060), (0, .060)], 20, zones=['yellow'] * 5 + ['face'] * 3, **Z), 'yellow', 'wheel', contact=.5); f.add('nut', turned([(0, .055), (.030, .055), (.030, .092), (.022, .102), (0, .102)], 6, **Z), 'steel', 'wheel', contact=.4)
    f.add('stem', turned([(0, -.300), (.150, -.300), (.156, -.290), (.156, -.262), (.146, -.252), (.080, -.246), (.060, -.220), (.052, -.120), (.066, -.112), (.066, -.070), (0, -.070)], 18, **Z), 'steel', 'base', contact=.5); f.add('bolts', same([turned([(0, -.260), (.018, -.260), (.018, -.236), (.012, -.230), (0, -.230)], 6, at=(np.sin(a) * .122, np.cos(a) * .122, 0), **Z) for a in np.arange(6) / 6 * TAU]), 'steel', 'base', contact=.3)
    f.coat('yellow', '#ffd61a', shade='#d8701a', hi='#fffbc0', shine=.35, glow=.35, grime=.05, scuff=.1); f.coat('red', '#ff3f7a', shade='#9a1050', hi='#ffc8d8', shine=.2, grime=0); f.coat('face', '#ff8a1a', shade='#b8381c', hi='#ffe0a0', shine=.1, glow=.2); f.coat('steel', '#8a90c8', shade='#343078', hi='#e4e8ff', shine=.35)

    @f.over
    def ink(t):
        def arrow(cv):
            for a0 in (0, 180):
                P = np.radians(np.linspace(a0 + 20, a0 + 128, 9)); cv.brush([(np.sin(a) * 34, np.cos(a) * 34) for a in P], 9, '#fffbe8', taper=(.6, 1)); a = P[-1] + .10; c = V3(np.sin(a) * 34, np.cos(a) * 34); d = V3(np.cos(a), -np.sin(a)); n = V3(np.sin(a), np.cos(a)); cv.shape([(*(c + d * 17), 1), (*(c + n * 14), 1), (*(c - n * 14), 1)], '#fffbe8', 2)
        t.decal((0, 0, .1), (0, 0, 1), .150, arrow, on='face', depth=.08)
    f.still(); f.point('hub', 'wheel', (0, 0, .06), model=True); f.point('rim', 'wheel', (0, .345, 0), model=True); return f


@scene
def tuningfork():
    """Two prongs, one note, and everybody within two meters is sorry."""
    f = Prop('tuningfork', 'TUNING FORK', 'Two prongs, one note, everybody is sorry.', kind='hand', floor=F5, size=1.5, height=1.5, radius=.2, need='ring', light=(-.35, .62, -.70), two=2, pen=.0024, accent='#35e8ff', outline=.8, pitch=6.5, open_=.85, fps=40, tris=(2500, 7000),
             show=dict(eye=dict(fov=84, target=(.05, .15, .60)), close=dict(yaw=192, pitch=6, zoom=2.0, at=(0, .55, 0)), more=[dict(yaw=0, pitch=5, zoom=1.9, at=(0, .55, 0)), dict(yaw=150, pitch=12, zoom=2.4, at=(0, .30, 0)), dict(yaw=200, pitch=5, zoom=2.4, at=(0, -.25, 0)), dict(clip='ring', t=.10, yaw=190, pitch=5, zoom=1.7, at=(0, .62, 0))]))
    f.bone('root', None, (0, 0, 0)); f.bone('yoke', 'root', (0, .22, 0)); f.bone('jaw', 'yoke', (0, .300, -.02)); [f.bone('p' + q, 'yoke', (s * .10, .46, 0)) for s, q in ((-1, 'L'), (1, 'R'))]; [f.bone('t' + q, 'p' + q, (s * .10, .70, 0)) for s, q in ((-1, 'L'), (1, 'R'))]; f.bone('tassel', 'root', (0, -.50, 0)); f.bone('tassel1', 'tassel', (.03, -.60, 0))
    f.add('shaft', turned([(0, -.53), (.020, -.53), (.0215, -.50), (.0190, -.20), (.0190, -.075), (.0200, .10), (.0235, .19), (0, .19)], 11), 'wood', 'root'); f.add('wrap', merge(*[ring((0, y, 0), .0205, .0092, 12, 5, (6, 0, 0)) for y in np.linspace(-.070, .072, 9)]), 'wrap', 'root', contact=.5, line=.7); f.add('collars', same([turned([(0, y - .014), (.028, y - .014), (.031, y - .008), (.031, y + .008), (.028, y + .014), (0, y + .014)], 12) for y in (-.105, .108)]), 'gold', 'root', contact=.4)
    f.add('butt', merge(turned([(0, -.60), (.018, -.592), (.034, -.560), (.030, -.530), (.024, -.515), (0, -.515)], 12), ), 'gold', 'root', contact=.4)
    M = Sculpt(res=.0056, zone='steel', bone='yoke'); M.add(ell((0, .285, 0), (.085, .085, .046))).add(cone((0, .20, 0), (0, .16, 0), .034, .028), .03); [M.add(tube([(s * .04, .33, 0), (s * .105, .375, 0), (s * .112, .47, 0)], .036), .03) for s in (-1, 1)]
    M.cut(ell((0, .268, -.052), (.056, .032, .030)), .008, 'mouth').pair(ell((-.036, .328, -.044), (.030, .024, .012)), .006, 'socket', op=1); f.sculpt('yoke', M, tris=1100, weights='yoke')
    f.eye('eyeL', (-.037, .330, -.031), .0265, 'yoke', deg=(4, 184, 0), iris='#2af0ff', pupil=.5, irisr=.7, white='#fffbe8', lid='#5a4ae0', lidopen=30, lidtilt=18, low='#5a4ae0', lowopen=44, glow=.9, dens=1.4, n=10); f.add('lip', pipe([(np.cos(a) * .060, .268 + np.sin(a) * .036, -.044 + .012 * np.cos(a) ** 2) for a in np.arange(14) / 14 * TAU], .0085, 6, 20, closed=True), 'red', 'yoke', contact=.4)
    f.add('fangs', same([horn((x, .294, -.048), (x * .9, .272 if abs(x) > .02 else .280, -.050), .0085, n=5, rows=3) for x in (-.034, -.012, .012, .034)] + [horn((x, .242, -.046), (x, .258, -.050), .007, n=5, rows=3) for x in (-.022, .022)]), 'gold', 'yoke', line=.5, contact=.3)
    f.add('browL', pipe([(-.084, .382, -.030), (-.045, .374, -.050), (-.006, .346, -.054)], [.007, .013, .008], 6, 7), 'red', 'yoke', contact=.4); f.mirror('browL')
    wt = lambda V: (lambda h, g: {'yoke': 1 - h, 'pL': h * (1 - g), 'tL': h * g})(ss(.42, .52, V[:, 1]), ss(.60, .80, V[:, 1]))      # noqa: E731
    f.add('prongL', pipe([(-.112, .45, 0), (-.112, .56, 0), (-.110, .70, 0), (-.108, .80, 0), (-.106, .845, 0)], [.036, .031, .030, .034, .030], 8, 12, cap='flat', up=(0, 0, 1), flat=.85, smooth=False), 'steel', wt); f.add('spikeL', turned([(0, .835), (.036, .838), (.040, .850), (.026, .880), (.008, .94), (0, .955)], 8, at=(-.106, 0, 0)), 'blue', 'tL', contact=.3); f.add('barbL', horn((-.125, .842, 0), (-.180, .770, 0), .020, (0, -.004, 0), 6, 4, .6, up=(0, 0, 1)), 'blue', 'tL', contact=.3)
    f.add('ringsL', same([turned([(0, y - .011), (.040, y - .011), (.043, y), (.040, y + .011), (0, y + .011)], 10, at=(-.112, 0, 0)) for y in (.475, .530)]), 'gold', wt, contact=.4); f.mirror('prongL', 'spikeL', 'barbL', 'ringsL')
    f.add('tassel', pipe([(0, -.575, 0), (.026, -.595, 0), (.020, -.625, 0), (-.012, -.635, 0)], .0065, 6, 8), 'red', 'tassel', contact=.3)
    f.coat('steel', '#7a6cf0', shade='#2a1a80', hi='#dcd6ff', shine=.6, grime=0, scuff=.3); f.coat('blue', '#4af0ff', shade='#1a9ae8', hi='#ffffff', glow=1, ao=0, crease=.2, shine=.2, grime=0); f.coat('gold', '#ffcc2a', shade='#b8501c', hi='#fffac0', shine=.5, grime=0); f.coat('wood', '#c86a34', shade='#5a1c34', hi='#ffc88a', shine=.1); f.coat('wrap', '#22c8b8', shade='#125a7a', hi='#c8fff0', scuff=.1); f.coat('red', '#ff3f6a', shade='#9a104a', hi='#ffc8d0', shine=.35, grime=0); f.coat('mouth', '#3a0630', shade='#1c0218', line=.6); f.coat('socket', '#2a1468', shade='#140a3c', line=.6)

    @f.under
    def pat(t): m = t.at('steel'); y = t.P[:, 1]; t.fill(m * (y > .56) * t.bands(y + .3 * np.abs(np.abs(t.P[:, 0]) - .11), .075, .30), '#b0a4ff'); w = t.at('wood'); t.fill(w * t.bands(t.noise(14, 2, 2) * .1 + t.P[:, 0], .014, .35), '#a04a2c')

    def hum(p, t, u):
        for q, s in (('L', -1), ('R', 1)): p.rot('p' + q, 0, 0, s * .55 * np.sin(TAU * u * 9)); p.rot('t' + q, 0, 0, s * .7 * np.sin(TAU * u * 9 + 1)); p.size('t' + q, 1 + .025 * wave(u, 1))
        p.rot('tassel', 0, 0, 8 * wave(u, 1))
    f.clip('idle', 1.0, loop=True, fn=hum)

    def hit(p, t, u):
        k = np.exp(-t * 4.2) * (1 - ramp(t, .6, .8))
        for q, s in (('L', -1), ('R', 1)): p.rot('p' + q, 0, 0, s * 8 * k * np.sin(t * 95)); p.rot('t' + q, 0, 0, s * 10 * k * np.sin(t * 95 - .9)); p.size('t' + q, 1 + .4 * k); p.rot('lid' + q, -34 * k); p.rot('low' + q, 24 * k)
        p.size('yoke', 1 + .05 * k * np.cos(t * 60)); p.rot('tassel', 0, 0, 40 * k * np.sin(t * 20))
    f.clip('ring', .8, fn=hit, events=dict(ring=.0)); f.point('tip', 'yoke', (0, .95, 0), model=True); f.point('tip1', 'tL', (-.106, .95, 0), model=True); f.point('tip2', 'tR', (.106, .95, 0), model=True); f.point('mouth', 'yoke', (0, .268, -.06), model=True); return f


@scene
def mine():
    """The party ball of the wrong party."""
    f = T('mine', 1.1, 'armed', height=1.1, pen=.0062, light=(-.4, .65, .65), tris=(300, 6000), show=dict(more=[dict(clip='armed', t=.10, yaw=0, zoom=1.2), dict(clip='armed', t=.35, yaw=30, pitch=-20, zoom=1.1)])); f.bone('all', 'root', (0, 0, 0)); f.bone('lamp', 'all', (0, .30, .27)); f.bone('jaw', 'all', (0, -.06, .1)); f.bone('spin', 'all', (0, 0, 0)); R = .385
    f.add('ball', globe((0, 0, 0), (R, R, R), 26, 17), 'tile', 'all', dens=1.1); D = [V3(np.sin(a) * np.cos(e), np.sin(e), np.cos(a) * np.cos(e)) for e, n, o in ((.0, 6, .5), (.80, 5, .5), (-.80, 5, 0.5)) for a in (np.arange(n) + o) / n * TAU] + [V3(0, -1, 0)]
    D = [d for d in D if not (d[2] > .55 and d[1] < .85 and abs(d[0]) < .62)] + [V3(-.62, -.70, .36), V3(.62, -.70, .36)]
    f.add('studs', same([turned([(0, R - .03), (.070, R - .03), (.072, R + .010), (.054, R + .022), (.040, R + .070), (.046, R + .080), (.042, R + .118), (.020, R + .146), (0, R + .150)], 10, axis=d) for d in D]), 'stud', 'all', contact=.5)
    f.add('lampring', turned([(0, R - .05), (.150, R - .05), (.156, R - .006), (.140, R + .024), (.116, R + .024), (.110, R + .005), (0, R + .005)], 18, axis=(0, .55, .83)), 'stud', 'all', contact=.5); f.add('lamp', globe(V3(0, .55, .83) / np.hypot(.55, .83) * (R + .010), (.110, .110, .120), 16, 10, R=look(V3(0, .55, .83))), 'hot', 'lamp', contact=0, line=.8); f.add('cage', same([pipe([V3(*q) @ look(V3(0, .55, .83)).T for q in [(np.cos(a) * .128, R + .01, np.sin(a) * .128), (np.cos(a) * .110, R + .105, np.sin(a) * .110), (0, R + .150, 0), (-np.cos(a) * .110, R + .105, -np.sin(a) * .110), (-np.cos(a) * .128, R + .01, -np.sin(a) * .128)]], .010, 5, 11, cap='flat') for a in (np.pi / 4, 3 * np.pi / 4)]), 'stud', 'all', contact=.2, line=.6)
    f.add('chain', links([(0, -R - .12, 0), (.01, -R - .20, 0), (0, -R - .27, .0)], .075, .013, 5, 8), 'stud', 'all', contact=.2)
    f.coat('tile', '#7a5af0', shade='#26107a', hi='#e8dcff', shine=.6, grime=0, scuff=0, dots=.5); f.coat('stud', '#ff9a2a', shade='#a02a3a', hi='#fff0b0', shine=.45, grime=.1); f.coat('hot', '#ff2a20', **HOT); f.coat('band', '#ffcc2a', shade='#b8501c', shine=.4)

    @f.under
    def tiles(t):
        m = t.at('tile'); e = np.arcsin(np.clip(t.P[:, 1] / R, -1, 1)); a = np.arctan2(t.P[:, 0], t.P[:, 2]); H = np.pi / 15; k = np.floor(e / H); c = np.maximum(4, np.round(np.cos((k + .5) * H) * 30)); i = np.floor(a / TAU * c + .5); r = np.sin(i * 127.1 + k * 311.7) * 43758.5; r = r - np.floor(r)
        for lo, hi, col in ((0, .16, '#ff5ac0'), (.16, .34, '#4ac8ff'), (.34, .46, '#c8b0ff'), (.46, .53, '#fffbe8'), (.53, .62, '#3a1a9c')): t.fill(m * (r >= lo) * (r < hi), col)
        d = np.minimum((.5 - np.abs(e / H - k - .5)) * H * R, (.5 - np.abs(a / TAU * c + .5 - i - .5)) / c * TAU * R * np.cos(e)); t.fill(m * t.edge(d - .0055), '#1a0a50')

    @f.over
    def face(t):
        def grin(cv):
            for s in (-1, 1): cv.shape([(s * 8, 8, 1), (s * 12, 24), (s * 40, 34, 1), (s * 38, 10), (s * 20, 2)], '#fff23a', 4); cv.put(cv.mask(ellipse((s * 21, 14), 5, 7)), INK)
            cv.shape([(-42, -6, 1), (-20, -13), (0, -15), (20, -13), (42, -6, 1), (28, -36), (0, -44), (-28, -36)], '#2a0420', 5)
            for x in (-28, -14, 0, 14, 28): cv.shape([(x - 7, -11 - .0 * x, 1), (x + 7, -11, 1), (x, -25, 1)], '#fffbe8', 2)
            for x in (-20, -7, 7, 20): cv.shape([(x - 6, -41 + abs(x) * .22, 1), (x + 6, -41 + abs(x) * .22, 1), (x, -29, 1)], '#fffbe8', 2)
        t.decal((0, -.085, R), (0, -.22, 1), .43, grin, on='tile', depth=.16)

    f.clip('idle', 3.0, loop=True, fn=lambda p, t, u: (bob(p, t, u, .025, 14), p.size('lamp', 1 + .06 * wave(u, 3))))

    def arm(p, t, u): j = np.sin(TAU * u * 8); k = max(0, wave(u, 2)); p.move('all', x=.008 * j, y=.006 * np.cos(TAU * u * 8)); p.rot('all', 0, 2.5 * j, 2 * np.cos(TAU * u * 6)); p.size('lamp', 1 + .38 * k); p.size('all', 1 + .05 * k)
    f.clip('armed', .6, loop=True, fn=arm); f.point('lamp', 'lamp', V3(0, .55, .83) * .45, model=True); return f


# ================================================================================================ doors
def D(id, title, size, wide, **kw):
    f = Prop(id, title, kind='door', floor=F5, size=size, height=size, radius=size * .45, wide=wide, need='open shut', light=(-.35, .75, .62), pen=.0092, outline=1., pitch=6, open_=.6, tris=(300, 7000), **kw); f.bone('root', None, (0, 0, 0)); return f


@scene
def door_hatch():
    """A ship's hatch that has seen too many drunk sailors: the wheel is its nose, the bolts go back, then the halves slide away."""
    f = D('door_hatch', 'HATCH', 2.4, 2.4, show=dict(views=((0, 2), (32, 8), (90, 4), (180, 2)), close=dict(yaw=12, pitch=4, zoom=1.35, at=(0, 1.25, 0)), close2=dict(yaw=-40, pitch=12, zoom=1.7, at=(0, 1.2, 0)), far=7, strip=(18, 5), stripbox=((-1.25, 0, -.1), (1.25, 2.4, .1))))
    for s, q in ((-1, 'L'), (1, 'R')): f.bone('leaf' + q, 'root', (s * .6, 1.2, 0))
    f.bone('wheel', 'leafL', (0, 1.16, .16)); DG = [30, 75, 120, 165, 210, 255, 300, 345]; C = V3(0, 1.2, 0)
    for k, a in enumerate(np.radians(DG)): f.bone('dog%d' % k, 'leafR' if np.sin(a) > 0 else 'leafL', C + (np.sin(a) * .96, np.cos(a) * .96, .10))
    half = [(-.003, 0, 1), (-.003, 2.4, 1), (-1.2, 2.4, 1), (-1.2, 0, 1)]
    dome = lambda V: V + np.stack([0 * V[:, 0], 0 * V[:, 0], np.where(V[:, 2] > 0, .085 * np.clip(1 - ((V[:, 0]) ** 2 + (V[:, 1] - 1.2) ** 2) / .86 ** 2, 0, 1), 0)], 1)       # noqa: E731
    H = [(-.003, 1.2 - .86), *[(np.sin(a) * .86, 1.2 + np.cos(a) * .86) for a in np.radians(np.linspace(180, 360, 19))][1:-1], (-.003, 1.2 + .86)]; f.add('hatL', plate(H[::-1], .05, .010, at=(0, 0, .055), rings=3).warp(dome), 'hatch', 'leafL', dens=1.1); f.mirror('hatL')
    f.add('ringL', pipe([(min(np.sin(a) * .905, -.004), 1.2 + np.cos(a) * .905, .055) for a in np.radians(np.linspace(180, 360, 25))], .062, 6, 14, cap='flat', up=(0, 0, 1), flat=1.25), 'brass', 'leafL', contact=.6); f.mirror('ringL')
    for k, a in enumerate(np.radians(DG)):
        o = V3(np.sin(a), np.cos(a), 0); c = C + o * .96 + (0, 0, .095); f.add('dog%d' % k, merge(plate([(-.048, -.135), (.048, -.135), (.048, .135), (-.048, .135)], .062, .018, deg=(0, 0, -DG[k]), at=c), turned([(0, -.03), (.052, -.03), (.055, .040), (.040, .052), (0, .052)], 6, at=c + o * .035, axis=(0, 0, 1))), 'iron', 'dog%d' % k, contact=.5, line=.8)
    f.add('rivL', same([turned([(0, 0), (.030, 0), (.024, .018), (0, .024)], 6, at=(x, y, .036), axis=(0, 0, 1)) for x, y in ((-1.10, .10), (-1.12, .62), (-1.12, 1.78), (-1.10, 2.30), (-.45, 2.31), (-.45, .09))]), 'iron', 'leafL', line=.5, contact=.4); f.mirror('rivL')
    f.eye('eyeL', (-.36, 1.555, .125), .190, 'leafL', deg=(-6, -10, 0), flat=.55, iris='#ffd21f', pupil=.42, irisr=.60, white='#fff6df', lid='#1a8a9c', lidopen=24, lidtilt=-10, low='#1a8a9c', lowopen=34, glow=.55, veins=5, n=9, dens=1.2); f.deepen(1.15, 'lidL', 'lowL')
    f.add('portL', ring((-.36, 1.555, .120), .222, .038, 13, 4, (90 - 6, 0, 0), .8), 'brass', 'leafL', contact=.5, line=.9); f.mirror('portL')
    wr = .245; f.add('wrim', pipe([(np.sin(a) * wr, 1.16 + np.cos(a) * wr, .235) for a in np.arange(20) / 20 * TAU], .030, 6, 18, closed=True, up=(0, 0, 1)), 'red', 'wheel', contact=.4); f.add('wspoke', same([pipe([(0, 1.16, .225), (np.sin(a) * wr, 1.16 + np.cos(a) * wr, .235)], .024, 6, 2, cap='flat') for a in np.arange(4) / 4 * TAU + .4]), 'red', 'wheel', contact=.5); f.add('whub', turned([(0, .10), (.060, .10), (.060, .20), (.085, .215), (.085, .255), (.060, .275), (0, .280)], 10, at=(0, 1.16, 0), axis=(0, 0, 1)), 'brass', 'wheel', contact=.5)
    f.add('teethL', same([plate([(-.052, -.066), (.052, -.066), (.052, .068), (-.052, .068)], .05, .016, at=(-.062 - .118 * i, .795 + .012 * i * i, .118 - .012 * i * i)) for i in range(4)] + [plate([(-.052, -.05), (.052, -.05), (.052, .05), (-.052, .05)], .05, .016, at=(-.062 - .118 * i, .665 + .020 * i * i, .110 - .012 * i * i)) for i in range(4)]), 'bone', 'leafL', line=.7, contact=.5); f.mirror('teethL')
    f.add('lipL', merge(pipe([(-.004, .895, .130), (-.20, .905, .124), (-.40, .955, .096), (-.52, 1.010, .070)], [.036, .034, .030, .018], 6, 5, flat=.8, up=(0, 0, 1), cap='flat'), pipe([(-.004, .590, .110), (-.20, .605, .108), (-.40, .720, .092), (-.54, .930, .066)], [.044, .042, .034, .018], 6, 7, flat=.8, up=(0, 0, 1), cap='flat')), 'hatch2', 'leafL', contact=.6); f.mirror('lipL')
    f.both(dict(leafL='leafR', leafR='leafL'))
    f.add('leafL', plate([q[:2] for q in half], .075, .006), 'wall', 'leafL', dens=.85); f.mirror('leafL')
    f.coat('wall', '#5a4a9c', shade='#241a5c', hi='#b0a4ec', shine=.05, grime=.5, scuff=.4); f.coat('hatch', '#ff7a3a', shade='#a0243c', hi='#ffd09a', shine=.12, grime=.35, scuff=.35); f.coat('hatch2', '#ff5a4a', shade='#8a1440', hi='#ffc0a8', shine=.3); f.coat('brass', '#ffc62a', shade='#a8481c', hi='#fff6b0', shine=.6, grime=.1); f.coat('iron', '#3ab8c0', shade='#14506e', hi='#c0fff8', shine=.35); f.coat('red', '#d8dcf4', shade='#6a5a9c', hi='#ffffff', shine=.4); f.coat('bone', '#fff4d8', shade='#d89a6a', shine=.45, grime=0, solid=.3, ao=.4)

    @f.under
    def pat(t):
        x, y, z = t.P[:, 0], t.P[:, 1], np.abs(t.P[:, 2]); h = t.at('hatch'); r = np.hypot(x, y - 1.2); t.fill(h * t.edge(np.abs(r - .72) - .012), '#ffd23a'); t.fill(h * t.edge(np.maximum(y - .90 - .42 * x * x, .60 + 1.15 * x * x - y)), '#3a0626')
        w = t.at('wall'); t.fill(w * (y < .34) * (np.mod(x * .9 + y, .30) < .15), '#ffc62a'); t.fill(w * t.edge(np.abs(y - .34) - .010), '#1a1040'); g = t.noise(4, 3, 7); t.fill(h * t.edge(.63 - g + .25 * np.clip(y - 1.1, 0, 1)), '#d8482a')

    @f.over
    def ink(t):
        for s in (-1, 1): t.stroke([(s * .60, 1.86, .075), (s * .40, 1.90, .10), (s * .16, 1.80, .125)], w=.026, on='hatch')

    def opn(p, t, u):
        w = 250 * key(t, (0, 0), (.24, 1)); g = key(t, (.08, 0), (.20, 1, 'out')); k = key(t, (.20, 0), (.50, 1, 'in')); f.ways(p, 'wheel', (0, 0, w), (-.32 * k, 0, 0))
        for i, a in enumerate(DG): f.ways(p, 'dog%d' % i, (0, 0, 70 * g), (0, 0, 0))
        p.move('leafL', x=-1.215 * k); p.move('leafR', x=1.215 * k)
        for q in 'LR':
            for n in ('lid', 'low'): p.rot(n + q, (-34 if n == 'lid' else 20) * bump(t, 0, .45))
    f.clip('open', .5, fn=opn); f.clip('shut', .5, fn=lambda p, t, u: opn(p, .5 - t, 1 - u)); f.clip('idle', 3., loop=True, fn=lambda p, t, u: [p.rot(n + q, 60 * max(bump(u, .40, .47), 0) * (1 if n == 'lid' else -.6)) for q in 'LR' for n in ('lid', 'low')]); return f


@scene
def door_gate():
    """The drain: two rows of rusty bars that bite. Upper jaw up, lower jaw down."""
    f = D('door_gate', 'DRAIN GATE', 3.0, 3.0, show=dict(views=((0, 2), (32, 8), (90, 4), (180, 2)), close=dict(yaw=12, pitch=4, zoom=1.35, at=(0, 1.9, 0)), close2=dict(yaw=-40, pitch=12, zoom=1.5, at=(0, 1.4, 0)), far=8, strip=(18, 5), stripbox=((-1.5, 0, -.1), (1.5, 3., .1))))
    f.bone('up', 'root', (0, 2.2, 0)); f.bone('down', 'root', (0, .7, 0)); X7 = np.linspace(-1.28, 1.28, 8)
    f.add('riv', same([turned([(0, 0), (.040, 0), (.032, .024), (0, .032)], 8, at=(x, y, .078), axis=(0, 0, 1)) for x, y in ((-1.38, 2.88), (-1.38, 2.48), (1.38, 2.88), (1.38, 2.48), (0, 2.90), (-.95, 2.90), (.95, 2.90))]), 'bolt', 'up', line=.6, contact=.4); f.add('rivB', same([turned([(0, 0), (.040, 0), (.032, .024), (0, .032)], 8, at=(x, .24, .078), axis=(0, 0, 1)) for x in np.linspace(-1.3, 1.3, 6)]), 'bolt', 'down', line=.6, contact=.4)
    f.eye('eyeL', (-.48, 2.60, .085), .185, 'up', deg=(4, -4, 0), flat=.6, iris='#7aff5a', pupil=.40, irisr=.58, white='#fffbd8', lid='#b8401c', lidopen=16, lidtilt=14, low='#b8401c', lowopen=30, glow=.7, veins=4, n=12, dens=1.2); f.deepen(1.15, 'lidL', 'lowL')
    f.add('weed', same([pipe([p, V3(*p) + V3(.03 * s, -.14, .05), V3(*p) + V3(-.03 * s, -.30, .05), V3(*p) + V3(.05 * s, -L, .02)], [.035, .050, .042, .008], 5, 6, flat=2.4, up=(0, 0, 1)) for p, s, L in (((-1.18, 2.36, .08), 1, .62), ((-1.03, 2.34, .08), -1, .44), ((.90, 2.32, .08), 1, .50), ((1.24, 2.36, .08), -1, .72))]), 'weed', 'up', contact=.4, line=.8)
    f.add('barn', same([turned([(0, -.02), (r, -.02), (r * .62, r * .9), (r * .40, r * .9), (r * .34, r * .4), (0, r * .4)], 7, at=(x, y, .075), axis=(.1, .1, 1)) for x, y, r in ((-1.2, .16, .09), (-1.02, .10, .06), (.62, .36, .07), (1.22, .30, .10), (1.05, .20, .06))]), 'barn', 'down', contact=.4)
    f.both(dict(up='up', down='down'))
    f.add('top', plate([(-1.5, 2.36), (-1.1, 2.30), (-.5, 2.24), (0, 2.22), (.5, 2.24), (1.1, 2.30), (1.5, 2.36), (1.5, 3.0), (-1.5, 3.0)][::1], .16, .025), 'plate', 'up', dens=.9)
    f.add('bot', plate([(-1.5, 0), (1.5, 0), (1.5, .40), (1.0, .47), (0, .50), (-1.0, .47), (-1.5, .40)], .16, .025), 'plate', 'down', dens=.9)
    f.add('barsT', same([merge(pipe([(x, 2.45, 0), (x, 1.62 + .10 * np.cos(x * 1.1), 0)], .062, 7, 2, cap='flat'), turned([(0, .0), (.092, 0), (.098, -.04), (.075, -.09), (.030, -.30), (0, -.36)][::-1], 8, at=(x, 1.66 + .10 * np.cos(x * 1.1), 0))) for x in X7]), 'bar', 'up', contact=.6)
    f.add('barsB', same([merge(pipe([(x, .36, 0), (x, 1.06 + .08 * np.cos(x * 1.1), 0)], .062, 7, 2, cap='flat'), turned([(0, .0), (.092, 0), (.098, .04), (.075, .09), (.030, .30), (0, .36)], 8, at=(x, 1.02 + .08 * np.cos(x * 1.1), 0))) for x in (X7[1:] + X7[:-1]) / 2]), 'bar', 'down', contact=.6)
    f.add('railT', pipe([(-1.48, 1.92, 0), (1.48, 1.92, 0)], .048, 7, 2, cap='flat'), 'bar', 'up', contact=.5); f.add('railB', pipe([(-1.48, .78, 0), (1.48, .78, 0)], .048, 7, 2, cap='flat'), 'bar', 'down', contact=.5)
    f.coat('plate', '#e0642a', shade='#7a1c3c', hi='#ffc08a', shine=.05, grime=.6, scuff=.5); f.coat('bar', '#8a7ae0', shade='#33207a', hi='#dcd4ff', shine=.25, grime=.3, scuff=.3); f.coat('bolt', '#ffc62a', shade='#a8481c', shine=.4); f.coat('weed', '#30c878', shade='#0f6a5a', hi='#c0ffb0', shine=.1); f.coat('barn', '#f0e4d8', shade='#8a6a9c', hi='#ffffff')

    @f.under
    def rust(t):
        m = t.at('plate'); g = t.noise(3, 3, 5); t.fill(m * t.edge(.60 - g), '#c0402a'); t.fill(m * t.edge(.68 - g), '#ff9a3a'); y = t.P[:, 1]; b = t.at('bar'); t.fill(b * (np.abs(y - 1.42) < .42) * t.bands(y, .15, .28), '#ff8a3a')

    @f.over
    def ink(t):
        for s in (-1, 1): t.stroke([(s * .86, 2.86, .09), (s * .52, 2.90, .09), (s * .14, 2.72, .09)], w=.032, on='plate')

    def opn(p, t, u):
        k = key(t, (.06, 0), (.12, -.035, 'out'), (.5, 1, 'in')); p.move('up', y=1.76 * k); p.move('down', y=-1.56 * k)
        for n, a in (('lid', -30), ('low', 20)): [p.rot(n + q, a * bump(t, 0, .45)) for q in 'LR']
    f.clip('open', .5, fn=opn); f.clip('shut', .5, fn=lambda p, t, u: opn(p, .5 - t, 1 - u)); f.clip('idle', 3., loop=True, fn=lambda p, t, u: [p.rot(n + q, 60 * max(bump(u, .40, .47), 0) * (1 if n == 'lid' else -.6)) for q in 'LR' for n in ('lid', 'low')]); return f


# ================================================================================================ Walter's lock and sock
@scene
def chain_lock():
    """A heart, but not a kind one. The chains end 1 m left and right of it."""
    f = T('chain_lock', .9, 'break', height=1.0, pen=.0056, light=(-.4, .65, .65), tris=(300, 6000), show=dict(more=[dict(clip='break', t=.30, yaw=10, zoom=1.), dict(clip='break', t=.6, yaw=10, zoom=1.)])); f.bone('all', 'root', (0, 0, 0)); f.bone('hL', 'all', (-.15, -.05, 0)); f.bone('hR', 'all', (.15, -.05, 0)); f.bone('bow', 'all', (0, .22, 0)); f.bone('cL', 'all', (-.42, .30, 0)); f.bone('cR', 'all', (.42, .30, 0))
    HT = Comicpts([(0, -.44, 1), (-.20, -.28), (-.38, -.02), (-.36, .18), (-.20, .265), (-.05, .20), (0, .12, 1), (.05, .20), (.20, .265), (.36, .18), (.38, -.02), (.20, -.28)], 5); Q = np.array(HT)
    ys = np.arange(-.60, .45, .062); zz = [(.036 * (-1) ** i, y) for i, y in enumerate(ys)]
    for q, sg in (('L', -1), ('R', 1)): M = Sculpt(res=.0105, zone='hot', bone='h' + q); M.add(extrude((0, 0, 0), Q, .070, .035)).add(ell((sg * .17, .02, 0), (.19, .20, .118)), .05).keep(extrude((0, 0, 0), [(x + sg * -.0015, y) for x, y in zz] + [(sg * 1., ys[-1]), (sg * 1., ys[0])], .5), .006); f.sculpt('heart' + q, M, tris=760, weights='h' + q, contact=.3, dens=1.1)
    f.add('bow', pipe([(-.20, .14, 0), (-.215, .34, 0), (-.13, .485, 0), (0, .525, 0), (.13, .485, 0), (.215, .34, 0), (.20, .14, 0)], .050, 9, 20, cap='flat', up=(0, 0, 1)), 'steel', 'bow', contact=.5); f.add('key', merge(disk((0, .0, 0), .068, .08, .155, 14, .008), ), 'steel', 'hL', contact=.4)
    for s, q in ((-1, 'L'), (1, 'R')): f.add('c' + q, links([(s * .10, .50, 0), (s * .42, .42, .0), (s * .78, .47, 0), (s * 1.0, .50, 0)], .20, .036, 6, 9), 'steel', 'c' + q, contact=.4)
    f.coat('hot', '#ff2a2a', shade='#b8003a', hi='#ffd0a0', glow=.75, ao=.2, crease=.6, grime=0, scuff=.1, shine=.35, dots=.7); f.coat('steel', '#8a90d8', shade='#33307c', hi='#e8ecff', shine=.5, grime=.1)

    @f.over
    def face(t):
        def grim(cv):
            for s in (-1, 1): cv.shape([(s * 14, 12, 1), (s * 19, 25), (s * 44, 33, 1), (s * 42, 14), (s * 26, 6)], '#fff6c0', 4); cv.put(cv.mask(ellipse((s * 27, 17), 5, 6)), INK); cv.brush([(s * 8, 24), (s * 24, 38), (s * 48, 44)], 7, taper=(.2, .4))
            cv.shape([(-26, -28, 1), (-12, -22), (12, -22), (26, -28, 1), (16, -40), (-16, -40)], '#4a0018', 4); [cv.brush([(x, -23), (x, -39)], 3, '#fff6c0') for x in (-14, -5, 5, 14)]
        for s in (-1, 1): t.decal((0, -.01, s * .14), (0, 0, s), .54, grim, on='hot', depth=.12)
        t.decal((0, 0, .16), (0, 0, 1), .13, lambda cv: (cv.put(cv.mask(ellipse((0, 10), 14, 14)), INK), cv.shape([(-7, 6), (7, 6), (12, -34), (-12, -34)], INK, 2)), on='steel', depth=.05)

    def tick(p, t, u): b = max(0, wave(u, 2)) ** 2; p.size('all', 1 + .05 * b); [p.rot('c' + q, 0, 0, 2 * wave(u, 1, .2)) for q in 'LR']
    f.clip('idle', 1.2, loop=True, fn=tick)

    def crack(p, t, u):
        a = key(t, (0, 0), (.10, 1, 'out')); k = ramp(t, .16, .85) ** .7; v = 1 - ramp(t, .70, .9) * .98; p.size('all', 1 + .16 * bump(t, 0, .2)); p.rot('all', 0, 0, 4 * np.sin(t * 90) * bump(t, 0, .2))
        for q, s in (('L', -1), ('R', 1)): p.move('h' + q, s * (.03 * a + .55 * k), .10 * k - .95 * k * k, .35 * k).rot('h' + q, 80 * k, s * 40 * k, -s * (6 * a + 130 * k)).size('h' + q, v); p.move('c' + q, s * .25 * k, -.55 * k * k, 0).rot('c' + q, 0, 0, -s * (60 * k + 8 * wave(u, 3)))
        p.move('bow', .1 * k, .75 * k - .5 * k * k, .1 * k).rot('bow', 200 * k, 0, 60 * k).size('bow', v)
    f.clip('break', .9, fn=crack, events=dict(crack=.10)); f.point('heart', 'all', (0, 0, .15), model=True); f.point('endL', 'cL', (-1., .5, 0), model=True); f.point('endR', 'cR', (1., .5, 0), model=True); return f


@scene
def sock():
    """An odd sock, size 212. Origin where it comes out of the blowhole: .9 m of leg are hidden below it."""
    f = T('sock', 2.5, 'stuck pull out', height=1.7, pen=.0095, light=(-.4, .65, .65), tris=(300, 6000), show=dict(views=((0, 6), (35, 14), (90, 6), (180, 8)), zoom=.9, more=[dict(clip='pull', t=.4, yaw=40, zoom=.9), dict(clip='out', t=.7, yaw=40, zoom=.8), dict(clip='out', t=1.3, yaw=40, zoom=.9)])); CH = [(0, -.9, 0), (0, -.35, 0), (0, .15, 0), (.0, .60, -.02), (.0, 1.02, -.06), (.02, 1.34, .16), (.05, 1.36, .62), (.08, 1.04, 1.02)]
    for k, q in enumerate(CH[:-1]): f.bone('s%d' % k, 's%d' % (k - 1) if k else 'root', q)
    P = [(0, -.90, 0), (0, -.55, 0), (0, -.20, 0), (0, .15, .0), (0, .50, -.02), (0, .84, -.04), (.01, 1.14, -.04), (.02, 1.36, .14), (.03, 1.42, .42), (.05, 1.32, .72), (.07, 1.10, .96), (.09, .84, 1.06)]; r = [.42, .40, .34, .31, .345, .320, .355, .385, .340, .330, .325, .225]
    W = Chain(['s%d' % k for k in range(7)], CH[-1]); f.add('sock', pipe(P, np.interp(np.linspace(0, 11, 48), range(12), r) * (1 + .045 * np.sin(np.arange(48) * 1.9) * (np.arange(48) < 27)), 18, 42, flat=[1, 1, 1, 1, 1, 1, .95, .95, 1.1, 1.3, 1.35, 1.3], up=(0, 0, 1)).warp(lambda V: V + .13 * np.exp(-((V - (0, 1.22, -.34)) ** 2).sum(1) / .05)[:, None] * V3(0, .1, -1)), 'wool', W, wobble=.3)
    f.add('patch', turned([(0, 0), (.13, .0), (.15, .02), (.10, .045), (0, .05)], 12, at=(-.300, .86, .06), axis=(-1, .1, .2)), 'patch', W, contact=.6)
    f.add('loop', ring((-.40, .52, -.02), .12, .038, 14, 6, (90, 0, 0)), 'yellow', W, contact=.4); f._copy(f.get('loop'), 'loopR', lambda m: m.at((.80, 0, 0)), False)
    f.add('ribs', same([ring((0, y, 0), rr, .030, 20, 5) for y, rr in ((-.88, .392), (-.79, .390))]), 'band', W, contact=.3)
    f.coat('wool', '#fff0d8', shade='#a07ac8', hi='#ffffff', grime=.3, scuff=0, dots=.8); f.coat('patch', '#ff9a2a', shade='#a8401c', hi='#ffe0a0'); f.coat('yellow', '#ffd61a', shade='#d8781a', hi='#fffac0', shine=.3, glow=.6, grime=0); f.coat('band', '#ff3f7a', shade='#8a0c4a'); f.coat('hole', '#2a0c30', shade='#14041c')

    @f.under
    def stripes(t):
        m = t.at('wool'); a, d, q = t.along(P, 120); b = np.mod(a + .02 * np.sin(q * 5), .46); t.fill(m * (b < .16), '#ff3f7a'); t.fill(m * (b > .23) * (b < .39), '#22b8d8'); t.fill(m * t.edge(np.linalg.norm(t.P - (0, 1.30, -.36), axis=1) - .31), '#5a3ae0'); t.fill(m * t.edge(a.max() * .895 - a), '#5a3ae0')
        t.fill(m * t.line(np.mod(q, .16) - .08, .012) * (a < .30), '#c89ad0'); t.fill(m * t.edge(np.linalg.norm(t.P - (.12, .74, 1.24), axis=1) - .085), '#1c0a2c')

    @f.over
    def ink(t): t.stitch([(-.36, .78, -.04), (-.36, .97, .03), (-.36, .92, .18), (-.36, .76, .12)], w=.010, color='#fff6d0', closed=True)

    def flop(p, u, k=1.):
        for i in range(2, 7): p.rot('s%d' % i, 5 * k * wave(u, 1, -.09 * i), 0, 6 * k * wave(u, 1, -.09 * i + .2))
    f.clip('idle', 2.4, loop=True, fn=lambda p, t, u: flop(p, u)); f.clip('stuck', 2.4, loop=True, fn=lambda p, t, u: flop(p, u))

    def pull(p, t, u):
        k = key(t, (0, 0), (.42, 1, 'out'), (.60, 1.04), (.74, -.10, 'in'), (.88, .06), (1, 0)); j = .012 * np.sin(t * 80) * bump(t, .1, .62); flop(p, u, 1 - bump(t, 0, .9))
        for i in range(2, 7): p.move('s%d' % i, x=j * (-1) ** i, y=.085 * k)
        for i in range(2, 6): p.size('s%d' % i, 1 - .035 * k, 1, 1 - .035 * k)
        p.rot('s5', -26 * k, 0, 0).rot('s6', -22 * k, 0, 0)
    f.clip('pull', 1.0, fn=pull, events=dict(slip=.68))

    def out(p, t, u):
        a = key(t, (0, 0), (.26, 1, 'out'), (.34, 1.)); k = ramp(t, .32, 1.4) ** .75; b = bump(t, .30, .95); p.move('s0', x=.5 * k, y=.10 * a + 3.2 * k - .5 * k * k, z=.5 * k); p.rot('s0', 40 * k + 200 * k * k, 60 * k, 25 * k); p.size('s0', 1 + .12 * b, 1 - .10 * b, 1 + .12 * b)
        for i in range(1, 7): p.rot('s%d' % i, 22 * b * np.sin(t * 15 - i * .9) + 5 * k, 0, 18 * k * np.sin(t * 9 - i)); p.move('s%d' % i, y=.09 * a * (1 - k))
    f.clip('out', 1.4, fn=out, events=dict(pop=.32)); f.point('gripL', 's2', (-.50, .52, -.02), model=True); f.point('gripR', 's2', (.50, .52, -.02), model=True); return f


# ================================================================================================ the ride
@scene
def scooter():
    """A torpedo built from a stage microphone: grille in front, propeller behind, a handle bar like a chopper."""
    f = T('scooter', 1.15, height=.62, pen=.0058, light=(-.4, .65, .65), tris=(300, 7000), show=dict(views=((20, 8), (60, 14), (90, 6), (180, 8)), close=dict(yaw=32, pitch=10, zoom=1.5), close2=dict(yaw=150, pitch=16, zoom=1.4)))
    CY = .30; f.bone('all', 'root', (0, CY, 0)); f.bone('prop', 'all', (0, CY, -.47)); f.bone('bar', 'all', (0, CY + .10, .02)); f.bone('jaw', 'all', (0, CY - .06, .30)); at = dict(at=(0, CY, 0), axis=(0, 0, 1))
    f.add('hull', turned([(0, -.50), (.050, -.50), (.072, -.44), (.110, -.30), (.140, -.10), (.150, .05), (.146, .16), (.156, .165), (.162, .19), (.156, .215), (.146, .22), (0, .22)], 20, zones=['shell'] * 6 + ['gold'] * 5, **at), 'shell', 'all')
    f.add('grille', turned([(0, .215), (.150, .215), (.178, .26), (.186, .32), (.174, .385), (.140, .44), (.085, .478), (0, .490)], 22, **at), 'mesh', 'all', contact=.5); f.add('gband', turned([(0, .310), (.190, .310), (.200, .320), (.200, .342), (.190, .352), (0, .352)], 22, **at), 'gold', 'all', contact=.4)
    f.add('stripe', turned([(0, -.03), (.150, -.03), (.158, -.022), (.160, .055), (.152, .063), (0, .063)], 20, **at), 'red', 'all', contact=.4)
    f.add('nac', turned([(0, -.50), (.046, -.50), (.052, -.52), (.046, -.555), (.024, -.585), (0, -.592)], 12, **at), 'gold', 'prop', contact=.4)
    bl = [(.0, -.030), (.10, -.045), (.185, -.030), (.200, .010), (.160, .040), (.06, .030)]; f.add('blades', same([plate(bl, .014, .004, R=rot((0, 0, a)) @ rot((38, 0, 0)), at=(0, CY, -.525)) for a in (0, 120, 240)]), 'blade', 'prop', contact=.4)
    f.add('cage', merge(pipe([(np.sin(a) * .225, CY + np.cos(a) * .225, -.525) for a in np.arange(24) / 24 * TAU], .020, 6, 24, closed=True, up=(0, 0, 1)), *[pipe([(np.sin(a) * .10, CY + np.cos(a) * .10, -.32), (np.sin(a) * .20, CY + np.cos(a) * .20, -.42), (np.sin(a) * .225, CY + np.cos(a) * .225, -.525)], [.020, .016, .014], 6, 5) for a in np.radians((45, 135, 225, 315))]), 'red', 'all', contact=.5)
    f.add('bar', merge(pipe([(0, CY + .12, .04), (0, CY + .20, .0)], .026, 8, 2, cap='flat'), pipe([(-.33, CY + .170, -.10), (-.21, CY + .215, -.035), (-.08, CY + .205, .0), (.08, CY + .205, .0), (.21, CY + .215, -.035), (.33, CY + .170, -.10)], .019, 8, 17)), 'chrome', 'bar', contact=.4)
    f.add('gripL', pipe([(-.355, CY + .160, -.112), (-.31, CY + .180, -.088), (-.24, CY + .206, -.050)], [.030, .034, .030], 9, 6), 'yellow', 'bar', contact=.4); f.add('tassL', same([pipe([(-.365, CY + .155, -.115), (-.40 - .02 * k, CY + .12, -.15 - .03 * k), (-.40 - .03 * k, CY + .07 - .02 * k, -.24 - .02 * k)], [.007, .009, .003], 4, 5) for k in range(3)]), 'tass', 'bar', contact=.2, wobble=.6); f.mirror('gripL', 'tassL')
    f.add('lampL', merge(turned([(0, .10), (.040, .10), (.052, .13), (.056, .19), (.050, .20), (0, .20)], 14, at=(-.090, CY + .185, .03), axis=(0, 0, 1)), ), 'chrome', 'all', contact=.4); f.add('glassL', globe((-.090, CY + .185, .226), (.045, .045, .022), 12, 6), 'light', 'all', contact=0, line=.6); f.mirror('lampL', 'glassL')
    f.add('keel', plate([(-.16, -.13), (.05, -.13), (.02, -.225), (-.05, -.26), (-.17, -.24)], .022, .006, R=rot((0, 90, 0)), at=(0, CY, 0)), 'red', 'all', contact=.4); f.add('skids', merge(*[pipe([(s * .13, .022, -.20), (s * .13, .020, .12), (s * .125, .06, .20)], .020, 6, 8) for s in (-1, 1)] + [pipe([(s * .13, .02, z), (s * .07, CY - .11, z)], .014, 5, 2, cap='flat') for s in (-1, 1) for z in (-.13, .09)]), 'chrome', 'all', contact=.4)
    f.coat('shell', '#22b8d8', shade='#14508c', hi='#c8fbff', shine=.4, grime=.1); f.coat('gold', '#ffc62a', shade='#a8481c', hi='#fff6b0', shine=.6, grime=0); f.coat('mesh', '#c8ccf0', shade='#4a3a90', hi='#ffffff', shine=.3, grime=0); f.coat('red', '#ff3f6a', shade='#8a0c4a', hi='#ffc8d0', shine=.35, grime=0); f.coat('blade', '#ffe45a', shade='#c8701c', hi='#ffffff', shine=.3); f.coat('chrome', '#dfe6fa', shade='#5a5a9c', shine=.6, grime=0); f.coat('yellow', '#ffd61a', shade='#d8781a', hi='#fffac0', shine=.3, glow=.4, grime=0, scuff=0); f.coat('tass', '#ff5ac0', shade='#8a1070', shine=.2); f.coat('light', '#fffbd0', shade='#ffe45a', hi='#ffffff', glow=1, ao=0, crease=0, shine=0)

    @f.under
    def pat(t):
        m = t.at('mesh'); x, y, z = t.P[:, 0], t.P[:, 1] - CY, t.P[:, 2]; a = np.arctan2(x, y); g = np.minimum(np.abs(np.mod(a * 14 / np.pi + z * 38, 1) - .5), np.abs(np.mod(a * 14 / np.pi - z * 38, 1) - .5)); t.fill(m * (g > .20) * (z < .44), '#4a3a90'); s = t.at('shell')
        t.fill(s * t.edge(z + .085 + .13 * np.abs(np.cos(a * 3)) ** .7), '#5a3ae0'); t.fill(s * t.edge(z + .125 + .13 * np.abs(np.cos(a * 3)) ** .7), '#ff9a2a'); t.fill(s * t.edge(z + .195 + .13 * np.abs(np.cos(a * 3)) ** .7), '#ffe45a')

    @f.over
    def face(t):
        def shark(cv):
            cv.shape([(-44, 8, 1), (-20, -4), (0, -7), (20, -4), (44, 8, 1), (30, -22), (0, -34), (-30, -22)], '#3a0626', 5)
            for x in (-30, -18, -6, 6, 18, 30): cv.shape([(x - 6, 1 - 5 * np.cos(x / 22) + abs(x) * .12, 1), (x + 6, 1 - 5 * np.cos(x / 22) + abs(x) * .12, 1), (x, -13, 1)], '#fffbe8', 2)
            for x in (-22, -11, 0, 11, 22): cv.shape([(x - 5, -31 + abs(x) * .38, 1), (x + 5, -31 + abs(x) * .38, 1), (x, -19 + abs(x) * .2, 1)], '#fffbe8', 2)
        t.decal((0, CY - .055, .47), (0, -.25, 1), .30, shark, on='mesh', depth=.14)

    def purr(p, t, u): bob(p, t, u, .012, 4); p.rot('prop', 0, 0, 360 * u * 2); p.rot('bar', 0, 2.5 * wave(u, 1, .3), 0); p.move('all', y=.03)
    f.clip('idle', 2.0, loop=True, fn=purr); f.point('gripL', 'bar', (-.31, CY + .18, -.088), model=True); f.point('gripR', 'bar', (.31, CY + .18, -.088), model=True); f.point('prop', 'prop', (0, CY, -.56), model=True); f.point('lamp', 'all', (0, CY + .185, .25), model=True); return f


@scene
def hoop():
    """A hoop of bubbles, opening 2 m; a fish's idea of a gate."""
    f = T('hoop', 2.6, 'hit', height=2.6, pen=.010, light=(-.4, .65, .65), outline=1.2, tris=(300, 6000), open_=.4, show=dict(more=[dict(clip='hit', t=.12, yaw=10), dict(clip='hit', t=.35, yaw=10)])); f.bone('all', 'root', (0, 0, 0)); R = 1.12; N = 16; rnd = np.random.default_rng(5); A_ = np.arange(N) / N * TAU; rad = [(.165 if k % 2 else .115) * (.88 + .24 * rnd.random()) for k in range(N)]; C = [V3(np.sin(a) * R, np.cos(a) * R, .05 * (-1) ** k) for k, a in enumerate(A_)]
    for k, c in enumerate(C): f.bone('b%d' % k, 'all', c)
    near = lambda V: {'b%d' % k: (np.argmin(np.stack([np.linalg.norm(V - c, axis=1) for c in C]), 0) == k) * 1. for k in range(N)}              # noqa: E731
    f.add('bub', same([globe(c, (r, r, r), 12, 8) for c, r in zip(C, rad)]), 'bub', near, contact=0); SM = [(V3(np.sin(a) * (R + q), np.cos(a) * (R + q), z), r) for a, q, z, r in [(A_[k] + .19 + .06 * rnd.random(), .13 * (-1) ** k + .03 * rnd.random(), .10 * (1 if k % 3 else -1), .040 + .028 * rnd.random()) for k in range(N)]]; f.add('small', same([globe(c, (r, r, r), 8, 5) for c, r in SM]), 'bub2', lambda V: {'b%d' % k: (np.argmin(np.stack([np.linalg.norm(V - c, axis=1) for c, r in SM]), 0) == k) * 1. for k in range(N)}, contact=0)
    f.add('rope', ARCS(R, .026, 5, 4, 16), 'rope', near, contact=0, line=.6)
    f.coat('bub', '#48d8ff', shade='#2a7af0', hi='#e8ffff', glow=.70, ao=0, crease=0, grime=0, scuff=0, shine=.75, dots=.5); f.coat('bub2', '#d0fbff', shade='#7ac8ff', hi='#ffffff', glow=.8, ao=0, crease=0, grime=0, scuff=0, shine=.5); f.coat('rope', '#ffe45a', shade='#ff9a2a', glow=.9, ao=0, crease=0, grime=0, shine=0)

    @f.under
    def film(t):
        m = t.at('bub'); k = np.argmin(np.stack([np.linalg.norm(t.P - c, axis=1) for c in C]), 0); q = (t.P - np.array(C)[k]) / np.array(rad)[k][:, None]; a = np.arctan2(q[:, 0], q[:, 1]); r = np.hypot(q[:, 0], q[:, 1]); t.fill(m * (r > .72) * (np.mod(a / TAU + k * .3, 1) < .42), '#ff7ae0'); t.fill(m * (r > .72) * (np.mod(a / TAU + k * .3 + .4, 1) < .20), '#b8ff7a'); t.fill(m * t.edge((np.hypot(q[:, 0] + .36, q[:, 1] - .40) - .20) * .1), '#ffffff'); t.fill(m * t.edge((np.hypot(q[:, 0] - .42, q[:, 1] + .42) - .10) * .1), '#ffffff')

    def idle(p, t, u):
        for k, a in enumerate(A_): w = wave(u, 1, k * .23); p.size('b%d' % k, 1 + .07 * w); p.move('b%d' % k, np.sin(a) * .028 * w, np.cos(a) * .028 * w, .03 * wave(u, 1, k * .41))
    f.clip('idle', 2.4, loop=True, fn=idle)

    def hit(p, t, u):
        for k, a in enumerate(A_): d = .010 * min(k, N - k); g = key(t, (d, 0), (d + .10, 1, 'out'), (.44, 0)); z = 1 - ramp(t, .34 + d, .54 + d); p.move('b%d' % k, np.sin(a) * (.34 * g + .5 * (1 - z)), np.cos(a) * (.34 * g + .5 * (1 - z)), .16 * g * (-1) ** k); p.size('b%d' % k, max(.02, (1 + .45 * g) * z))
    f.clip('hit', .7, fn=hit); return f


@scene
def window():
    """A pane of the panorama, 6 x 3.5 m, 12 shards. It is see-through: whole = three glints, crack1 and crack2 = white cracks in the air, burst = the shards appear and fly along +Z (into the room)."""
    f = T('window', 6.0, 'whole crack1 crack2 burst', height=3.5, pen=.016, light=(-.4, .65, .65), outline=1., tris=(300, 6000), show=dict(views=((0, 0), (35, 10), (90, 4), (180, 4)), more=[dict(clip='crack1', t=.5, yaw=0, pitch=0, zoom=1.35), dict(clip='crack2', t=.5, yaw=0, pitch=0, zoom=1.35), dict(clip='burst', t=.35, yaw=30, zoom=1.)])); W, H = 3.0, 1.75; rnd = np.random.default_rng(8); f.bone('pane', 'root', (0, 0, 0))
    ce = V3(.35, .15)[:2]; ang = np.sort(np.arange(9) / 9 * TAU + rnd.uniform(-.16, .16, 9)); inner = [ce + np.array([np.sin(a), np.cos(a)]) * (.62 + .24 * rnd.random()) for a in ang]
    def edge(a):                                                                                                                  # noqa: E306
        d = np.array([np.sin(a), np.cos(a)]); k = min([(W * np.sign(d[0]) - ce[0]) / d[0] if abs(d[0]) > 1e-6 else 9, (H * np.sign(d[1]) - ce[1]) / d[1] if abs(d[1]) > 1e-6 else 9]); return ce + d * k
    outer = [edge(a) for a in ang]; corner = [np.array([x, y]) for x, y in ((W, H), (W, -H), (-W, -H), (-W, H))]; SH = []
    for i in range(9):
        j = (i + 1) % 9; a0, a1 = ang[i], ang[j] + (TAU if j == 0 else 0); mid = [c for c in corner for w in (np.arctan2(*(c - ce)),) for q in (np.mod(w - a0, TAU),) if q < a1 - a0]; mid.sort(key=lambda c: np.mod(np.arctan2(*(c - ce)) - a0, TAU)); SH.append([inner[i], outer[i], *mid, outer[j], inner[j]])
    for i in (0, 3, 6): SH.append([ce, *[inner[(i + k) % 9] for k in range(4)]])
    cen = [np.mean(s, 0) for s in SH]
    for k, c in enumerate(cen): f.bone('s%d' % k, 'pane', (*c, 0)); q = [tuple(c + (p - c) * (1 - .004 / max(np.linalg.norm(p - c), .1))) for p in SH[k]]; ar = sum(q[i][0] * q[(i + 1) % len(q)][1] - q[(i + 1) % len(q)][0] * q[i][1] for i in range(len(q))); f.add('s%d' % k, plate(q if ar > 0 else q[::-1], .07, .010), 'glass', 's%d' % k, contact=0, dens=.62, line=.35)
    def web(n0, n1, seed, w):                                                                                                     # noqa: E306  raised white cracks, hidden (thin) until they are wanted
        r_ = np.random.default_rng(seed); out = []
        for a in np.arange(n0) / n0 * TAU + r_.uniform(-.2, .2, n0):
            L = n1 * (.6 + .6 * r_.random()); pts = [ce]; b = a
            for s in np.linspace(0, 1, 6)[1:]: b = a + r_.uniform(-.22, .22); q = ce + np.array([np.sin(b), np.cos(b)]) * L * s; pts.append(np.clip(q, (-W + .02, -H + .02), (W - .02, H - .02)))
            out.append(pipe([(*p, 0) for p in pts], np.array([1., .8, .7, .5, .35, .15]) * w, 4, 6, cap='flat', smooth=False, up=(0, 0, 1)))
        for q in np.linspace(.28, n1 * .62, 3 if n1 > 1.5 else 2): out += [pipe([(*np.clip(ce + np.array([np.sin(a), np.cos(a)]) * q * (1 + .16 * (-1) ** i), (-W + .02, -H + .02), (W - .02, H - .02)), 0) for i, a in enumerate(np.linspace(a0, a0 + 1.5 + r_.random(), 5))], w * .72, 4, 6, cap='flat', smooth=False, up=(0, 0, 1)) for a0 in r_.uniform(0, TAU, 2)]
        return same(out)
    f.bone('c1', 'pane', (*ce, 0)); f.bone('c2', 'pane', (*ce, 0)); f.add('c1', web(7, 1.15, 3, .060), 'crack', 'c1', contact=0, line=.3, dens=.6); f.add('c2', web(11, 3.1, 4, .058), 'crack', 'c2', contact=0, line=.3, dens=.6)
    f.bone('glint', 'pane', (0, 0, 0)); f.add('glint', same([plate([(x - .55 * w - .62, -.75), (x + .55 * w - .62, -.75), (x + .55 * w + .62, .75), (x - .55 * w + .62, .75)], .012, .003, at=(0, y, 0)) for x, y, w in ((-1.7, .35, .34), (-1.2, .35, .08), (1.6, -.45, .22))]), 'crack', 'glint', contact=0, line=0, dens=.3)
    f.coat('glass', '#2a7ad8', shade='#1a3f9c', hi='#7ac8ff', glow=.35, ao=0, crease=0, grime=0, scuff=0, shine=.2, solid=.1, dots=.5); f.coat('crack', '#f4ffff', shade='#a8e0ff', glow=.95, ao=0, crease=0, grime=0, scuff=0, shine=0, solid=0)

    @f.under
    def shine(t):
        m = t.at('glass'); q = t.P[:, 0] * .8 + t.P[:, 1]; [t.fill(m * t.edge(np.abs(q - a) - w), c) for a, w, c in ((-1.6, .30, '#4a9ae8'), (-1.0, .10, '#4a9ae8'), (1.5, .42, '#4a9ae8'), (2.25, .08, '#8ad0ff'))]; t.fill(m * (np.abs(t.P[:, 2]) < .028), '#c8f4ff')

    def st(p, a, b, sh=.004):
        [p.size('s%d' % k, sh) for k in range(len(cen))]; p.size('glint', 1 if sh < .5 else .004); p.size('c1', max(a, .02), max(a, .02), 1.45 if a > .02 else .02); p.size('c2', max(b, .02), max(b, .02), 1.35 if b > .02 else .02)
    f.clip('idle', .1, loop=True, fn=lambda p, t, u: st(p, 0, 0)); f.clip('whole', .1, loop=True, fn=lambda p, t, u: st(p, 0, 0)); sh = lambda p, t, k: p.move('pane', z=.05 * k * np.sin(t * 70) * np.exp(-t * 9))       # noqa: E731
    f.clip('crack1', .5, fn=lambda p, t, u: (st(p, key(t, (0, 0), (.06, .8, 'out'), (.30, .85), (.36, 1, 'out')), 0), sh(p, t, 1)), events=dict(crack=.0)); f.clip('crack2', .5, fn=lambda p, t, u: (st(p, 1, key(t, (0, .1), (.07, .75, 'out'), (.28, .8), (.34, 1, 'out'))), sh(p, t, 1.6)), events=dict(crack=.0))

    def burst(p, t, u):
        st(p, max(0, 1 - t * 14), max(0, 1 - t * 14), 1.); r_ = np.random.default_rng(2)
        for k, c in enumerate(cen):
            d = np.linalg.norm(c - ce); q = max(0, t - .05 * d); v = r_.uniform(-1, 1, 4); g = 1 - ramp(t, .75 + .1 * v[3], 1.15); p.move('s%d' % k, (c[0] - ce[0]) * .55 * q, (c[1] - ce[1]) * .5 * q - .5 * q * q, (5.2 - .9 * d) * q - 1.0 * q * q); p.rot('s%d' % k, 190 * v[0] * q, 190 * v[1] * q, 120 * v[2] * q); p.size('s%d' % k, max(.01, g))
    f.clip('burst', 1.3, fn=burst, events=dict(burst=.0)); f.point('hole', 'pane', (*ce, 0), model=True); return f


@scene
def heart():
    """His heart is a subwoofer: a fist of meat round a big red cone, two bass ports, veins like cables."""
    f = T('heart', 3.0, 'beat hurt burst', height=3.0, tex=2048, pen=.0135, light=(-.4, .65, .65), outline=1.3, tris=(4000, 12000), open_=.7, show=dict(more=[dict(clip='beat', t=.12, yaw=30), dict(clip='hurt', t=.10, yaw=10), dict(clip='burst', t=.5, yaw=10), dict(clip='burst', t=1.1, yaw=10)])); f.bone('all', 'root', (0, 0, 0)); f.bone('meat', 'all', (0, 0, 0)); f.bone('cone', 'meat', (0, -.05, .55)); f.bone('cap', 'cone', (0, -.05, .60)); f.bone('pipeL', 'meat', (-.45, .85, 0)); f.bone('pipeR', 'meat', (.40, .90, 0)); f.bone('browL', 'meat', (-.42, 1.2, .6)); f.bone('browR', 'meat', (.42, 1.2, .6)); f.bone('tear', 'meat', (0, -.2, .3))
    M = Sculpt(res=.034, zone='meat', bone='meat'); M.add(ell((-.40, .32, 0), (.80, .78, .72))).add(ell((.42, .28, 0), (.76, .76, .70)), .12).add(cone((0, -.2, 0), (.10, -1.12, .05), .82, .20), .22).add(ell((0, -.05, .30), (.92, .92, .50)), .15); M.cut(cyl((0, -.05, .85), .70, 1.16, .02, (90, 0, 0)), .03, 'dark')
    VE = [[(-1.0, .75, .30), (-1.12, .30, .38), (-.92, -.20, .50), (-.80, -.55, .42), (-.42, -1.0, .30)], [(-1.12, .30, .38), (-1.18, .05, .10), (-1.0, -.15, -.15)], [(1.05, .70, .25), (1.10, .2, .42), (.95, -.30, .48), (.62, -.80, .34)], [(1.10, .2, .42), (1.18, .0, .05), (.98, -.2, -.25)], [(.95, .45, -.50), (.55, .05, -.74), (.15, -.40, -.66), (.02, -.95, -.25)], [(.55, .05, -.74), (.05, .20, -.76), (-.25, .55, -.70)], [(-.95, .45, -.45), (-.62, .0, -.70), (-.42, -.45, -.56)]]
    [M.welt(tube([tuple(M.snap(np.array([q]), 6)[0]) for q in v], .01), .045, .060) for v in VE]
    f.sculpt('meat', M, tris=2600, weights='meat')
    Zc = dict(at=(0, -.05, 0), axis=(0, 0, 1)); f.add('basket', turned([(.61, .67), (.60, .60), (.86, .62), (.90, .72), (.88, .82), (.82, .87), (.72, .86), (.655, .80), (.62, .74), (.61, .67)], 32, **Zc), 'chrome', 'meat', contact=.6); f.add('bolts', same([turned([(0, 0), (.055, 0), (.048, .035), (0, .045)], 6, at=(np.sin(a) * .775, -.05 + np.cos(a) * .775, .855), axis=(0, 0, 1)) for a in (np.arange(8) + .5) / 8 * TAU]), 'gold', 'meat', contact=.4, line=.7)
    f.add('cone', turned([(0, .34), (.42, .40), (.67, .66), (.672, .760), (.645, .805), (.605, .818), (.565, .800), (.52, .735), (.24, .47), (0, .45)], 30, zones=['dark', 'dark', 'rub', 'rub', 'rub', 'rub', 'cone', 'cone', 'cone'], **Zc), 'cone', 'cone', contact=0, dens=1.1); f.add('cap', turned([(0, .45), (.25, .47), (.262, .50), (.225, .585), (.12, .640), (0, .655)], 20, **Zc), 'cap', 'cap', contact=.3)
    f.add('pipeL', pipe([(-.38, .75, -.05), (-.52, 1.10, -.05), (-.78, 1.30, .0), (-1.02, 1.28, .06)], [.24, .20, .19, .21], 12, 10, cap='flat'), 'vein', 'pipeL', contact=.7); f.add('endL', merge(ring((-1.03, 1.28, .06), .20, .050, 18, 6, (0, -14, 88)), ), 'gold', 'pipeL', contact=.4); f.add('portL', turned([(0, 0), (.185, 0), (.185, .02), (0, .02)], 14, at=(-1.02, 1.28, .06), axis=(-1, -.05, .22)), 'dark', 'pipeL', contact=0)
    f.add('pipeR', pipe([(.30, .80, .0), (.30, 1.10, .0), (.42, 1.34, .0), (.62, 1.44, .02)], [.28, .23, .20, .22], 12, 10, cap='flat'), 'vein2', 'pipeR', contact=.7); f.add('endR', ring((.63, 1.445, .02), .215, .050, 18, 6, (0, 0, -64)), 'gold', 'pipeR', contact=.4); f.add('portR', turned([(0, 0), (.195, 0), (.195, .02), (0, .02)], 14, at=(.62, 1.44, .02), axis=(.90, .43, .03)), 'dark', 'pipeR', contact=0); f.add('pipeB', pipe([(.62, .50, -.35), (.95, .72, -.40), (1.18, .60, -.35)], [.15, .13, .14], 9, 7, cap='flat'), 'vein', 'meat', contact=.6)
    f.eye('eyeL', (-.42, .93, .50), .260, 'meat', deg=(-4, -8, 0), flat=.75, iris='#ffe45a', pupil=.34, irisr=.56, white='#fff6d8', lid='#a01050', lidopen=34, lidtilt=14, low='#a01050', lowopen=44, glow=.8, veins=6, n=14); f.add('browL', pipe([(-.80, 1.24, .46), (-.48, 1.30, .66), (-.10, 1.10, .74)], [.05, .085, .055], 7, 7, flat=1.3, up=(0, 0, 1)), 'brow', 'browL', contact=.5); f.mirror('browL')
    f.add('wires', same([pipe(q, .036, 6, 12, cap='flat') for q in ([(-.70, -.55, .62), (-1.10, -.80, .55), (-.95, -1.15, .20), (-.35, -1.05, .10)], [(.72, -.52, .62), (1.05, -.95, .50), (.70, -1.25, .15), (.20, -1.08, .10)])]), 'yell', 'meat', contact=.4)
    f.coat('meat', '#e8246a', shade='#6a0a50', hi='#ffb0c8', shine=.3, grime=.15, scuff=0, glow=.12); f.coat('dark', '#2a0828', shade='#14041a', line=.5); f.coat('chrome', '#aab0f0', shade='#3a2a80', hi='#ffffff', shine=.6, grime=0); f.coat('gold', '#ffc62a', shade='#a8481c', hi='#fff6b0', shine=.5, grime=0); f.coat('cone', '#ff2a1a', shade='#b8002c', hi='#ffd090', glow=.9, ao=.15, crease=.5, grime=0, scuff=0, shine=.1); f.coat('rub', '#3a1a5a', shade='#1a0a34', hi='#a07ae0', shine=.35, grime=0); f.coat('cap', '#ff8a1a', shade='#e02a1a', hi='#fff6b0', glow=1, ao=0, crease=.3, shine=.4, grime=0); f.coat('vein', '#5a5af0', shade='#22187c', hi='#c0c8ff', shine=.25); f.coat('vein2', '#ff7a3a', shade='#a0243c', hi='#ffd8a8', shine=.25); f.coat('brow', '#4a0a4a', shade='#22041f', hi='#c04a9c', shine=.2); f.coat('yell', '#30d8c8', shade='#125a7a', hi='#d0fff4', shine=.3)

    @f.under
    def pat(t):
        m = t.at('cone'); r = np.hypot(t.P[:, 0], t.P[:, 1] + .05); a = np.arctan2(t.P[:, 0], t.P[:, 1] + .05); t.fill(m * t.line(np.mod(r, .095) - .0475, .010), '#ffb03a'); g = t.at('meat'); n = t.noise(1.6, 3, 9); t.fill(g * t.edge((.40 - n) * .3), '#ff5a8a'); [(lambda d: (t.fill(g * t.edge(d - .072), '#4a1a8a'), t.fill(g * t.edge(d - .046), '#6a6aff')))(t.along(v, 60)[1]) for v in VE]

    def pump(p, t, u, k=1.):
        b = bump(t, .0, .26) + .55 * bump(t, .20, .46); c = key(t, (0, 0), (.05, -.05, 'out'), (.13, .16, 'out'), (.26, -.05), (.36, .07), (.5, -.02), (.62, 0)); p.size('meat', 1 + .07 * b * k, 1 - .035 * b * k, 1 + .08 * b * k); p.move('cone', z=c * k * 1.1); p.move('cap', z=c * .3 * k); p.size('cap', 1 + .15 * b * k)
        p.size('pipeL', 1 + .10 * bump(t, .12, .42) * k); p.size('pipeR', 1 + .10 * bump(t, .16, .46) * k)
    f.clip('idle', 1.2, loop=True, fn=lambda p, t, u: pump(p, t, u, .6)); f.clip('beat', .7, loop=True, fn=lambda p, t, u: pump(p, t, u, 1.25), events=dict(shock=.10))

    def hurt(p, t, u):
        k = np.exp(-t * 5) * (1 - ramp(t, .5, .7)); j = np.sin(t * 60) * k; p.move('all', x=.10 * j, z=-.22 * bump(t, 0, .45)); p.rot('all', -7 * bump(t, 0, .4), 0, 5 * j); p.size('meat', 1 - .09 * bump(t, 0, .3), 1 + .08 * bump(t, 0, .3), 1 - .09 * bump(t, 0, .3)); p.move('cone', z=-.16 * bump(t, 0, .3)); [p.rot('lid' + q, 46 * bump(t, .02, .45)) for q in 'LR']; [p.rot('low' + q, -34 * bump(t, .02, .45)) for q in 'LR']; p.rot('browL', 0, 0, -16 * bump(t, 0, .5)).rot('browR', 0, 0, 16 * bump(t, 0, .5))
    f.clip('hurt', .7, fn=hurt)

    def burst(p, t, u):
        w = ramp(t, 0, 1.0); j = np.sin(t * 75) * w; b = max(0, np.sin(t * (10 + 10 * t))) * (1 - ramp(t, 1.0, 1.1)); g = 1 + .22 * w * w + .10 * b; z = 1 - ramp(t, 1.16, 1.34); p.move('all', x=.05 * j, y=.03 * np.cos(t * 60) * w); p.size('meat', g * (1 + .55 * ramp(t, 1.04, 1.16)) * max(z, .01)); [p.rot('lid' + q, -46 * w) for q in 'LR']; [p.rot('low' + q, 34 * w) for q in 'LR']; q = max(0, t - 1.02); p.move('cone', z=.14 * b + 0); p.move('browL', y=.22 * w).move('browR', y=.22 * w); p.rot('pipeL', 0, 0, 14 * j).rot('pipeR', 0, 0, -14 * j)
        if q > 0: p.size('cone', 1 / max(z, .12) * (1 - ramp(t, 1.5, 1.95))); p.move('cone', 0, 1.6 * q - 2.2 * q * q, 5.5 * q); p.rot('cone', 260 * q, 60 * q, 0)
    f.clip('burst', 2.0, fn=burst, events=dict(burst=1.10)); f.point('cone', 'cone', (0, -.05, .80), model=True); f.point('mouth', 'cone', (0, -.05, .90), model=True); return f


@scene
def lamp_red2():
    """A round ship's lamp that means trouble, sealed against the sea."""
    f = T('lamp_red2', .34, pen=.0030, light=(-.4, .65, .65), tris=(300, 3000), tex=512); f.bone('all', 'root', (0, 0, 0)); f.bone('bulb', 'all', (0, 0, .05)); f.bone('turn', 'bulb', (0, 0, .05))
    f.add('base', turned([(0, -.09), (.150, -.09), (.158, -.080), (.158, -.050), (.146, -.040), (.112, -.036), (.106, .0), (.114, .006), (.114, .024), (0, .024)], 18, **Z), 'brass', 'all'); f.add('bulb', turned([(0, .0), (.094, .01), (.100, .040), (.094, .080), (.070, .118), (.036, .138), (0, .144)], 16, **Z), 'hot', 'bulb', contact=0); f.add('beam', same([globe((s * .045, 0, .085), (.030, .038, .050), 8, 5) for s in (-1, 1)]), 'hot2', 'turn', contact=0, line=.5)
    f.add('cage', merge(ring((0, 0, .070), .113, .0085, 18, 5, (90, 0, 0)), *[pipe([(np.cos(a) * .113, np.sin(a) * .113, .01), (np.cos(a) * .112, np.sin(a) * .112, .075), (np.cos(a) * .075, np.sin(a) * .075, .140), (0, 0, .164), (-np.cos(a) * .075, -np.sin(a) * .075, .140), (-np.cos(a) * .112, -np.sin(a) * .112, .075), (-np.cos(a) * .113, -np.sin(a) * .113, .01)], .0085, 5, 13, cap='flat') for a in (np.pi / 4, 3 * np.pi / 4)]), 'brass', 'all', contact=.2, line=.7); f.add('bolts', same([turned([(0, 0), (.015, 0), (.012, .010), (0, .013)], 6, at=(np.sin(a) * .134, np.cos(a) * .134, -.046), **Z) for a in np.arange(4) / 4 * TAU + .4]), 'steel', 'all', contact=.3, line=.5)
    f.coat('brass', '#ffb42a', shade='#a0441c', hi='#fff6b0', shine=.5, grime=.2); f.coat('hot', '#ff2a24', **HOT); f.coat('hot2', '#ffd0a0', shade='#ff9a6a', glow=1, ao=0, crease=0, line=0, shine=0); f.coat('steel', '#8a90c8', shade='#343078', shine=.4)
    f.clip('idle', 1.0, loop=True, fn=lambda p, t, u: (p.size('bulb', 1 + .07 * max(0, wave(u, 2))), p.rot('turn', 0, 0, 360 * u))); return f


# ================================================================================================ shots, all fly along +Z
def shot(id, size, light=(-.35, .70, .62), **kw): kw.setdefault('tris', (120, 900)); f = Prop(id, id.upper(), kind='shot', floor=F5, size=size, height=size, light=light, pen=size * .012, pitch=4.5, **kw); f.bone('root', None, (0, 0, 0)); return f      # noqa: E704


@scene
def spike():
    """One of the puffer punk's."""
    f = shot('spike', .28); f.bone('all', 'root', (0, 0, 0)); f.add('horn', turned([(0, -.10), (.030, -.10), (.040, -.075), (.034, -.05), (.026, .03), (.010, .125), (0, .150)], 8, **Z), 'spike', 'all'); f.add('cuff', turned([(0, -.125), (.034, -.125), (.050, -.105), (.050, -.085), (.036, -.070), (0, -.070)], 9, **Z), 'stud', 'all', contact=.4); f.add('tail', same([horn((np.sin(a) * .015, np.cos(a) * .015, -.115), (np.sin(a) * .050, np.cos(a) * .050, -.185), .016, (0, 0, 0), 5, 3, .5) for a in np.arange(3) / 3 * TAU]), 'pink', 'all', contact=0)
    f.coat('spike', '#ffd61a', shade='#ff7a1a', hi='#ffffff', glow=.9, ao=0, crease=.2, grime=0, scuff=0); f.coat('stud', '#7a5af0', shade='#2a107a', hi='#e0d4ff', shine=.4, grime=0); f.coat('pink', '#ff5ac0', shade='#c01a8a', glow=.7, ao=0, grime=0)

    @f.under
    def pat(t): t.fill(t.at('spike') * t.bands(t.P[:, 2] + .02, .062, .32), '#ff4a1a')
    f.clip('idle', .4, loop=True, fn=lambda p, t, u: p.rot('all', 0, 0, 360 * u)); return f


@scene
def harpoon():
    """The bottom bouncer's; the cable starts at the ring behind."""
    f = shot('harpoon', .75, tris=(120, 1200)); f.bone('all', 'root', (0, 0, 0)); f.add('rod', turned([(0, -.34), (.016, -.34), (.018, -.32), (.018, .14), (0, .14)], 7, **Z), 'steel', 'all')
    f.add('head', merge(turned([(0, .12), (.040, .12), (.046, .15), (.030, .27), (0, .40)], 7, **Z), *[horn((sg * .010, 0, .27), (sg * .115, 0, .075), .036, (sg * .02, 0, .02), 6, 4, .5) for sg in (-1, 1)]), 'hot', 'all', contact=.3)
    f.add('ring', ring((0, 0, -.375), .040, .011, 12, 5, (0, 0, 0)), 'gold', 'all', contact=.3); f.add('coll', same([turned([(0, z - .014), (.030, z - .014), (.034, z), (.030, z + .014), (0, z + .014)], 8, **Z) for z in (-.30, .10)]), 'gold', 'all', contact=.4)
    f.coat('steel', '#aab0e8', shade='#3a3a8c', hi='#ffffff', shine=.5, grime=0); f.coat('hot', '#ff2a2a', shade='#c4002c', hi='#ffd8a0', glow=.85, ao=0, crease=.4, grime=0, scuff=0); f.coat('gold', '#ffc62a', shade='#a8481c', shine=.5, grime=0)
    f.clip('idle', .6, loop=True, fn=lambda p, t, u: p.rot('all', 0, 0, 360 * u)); f.point('cable', 'all', (0, 0, -.40), model=True); return f


@scene
def pearlball():
    """One of the diva's bowling pearls: three finger holes and a bad temper."""
    f = shot('pearlball', .6, tris=(120, 1200), tex=512); f.bone('all', 'root', (0, 0, 0)); f.add('ball', globe((0, 0, 0), (.29, .29, .29), 20, 14), 'pearl', 'all'); f.coat('pearl', '#ffd8f0', shade='#b078f0', hi='#ffffff', glow=.55, ao=0, crease=0, grime=0, scuff=0, shine=.7)

    @f.under
    def film(t): m = t.at('pearl'); n = t.noise(3, 2, 4) * .16; q = t.P[:, 1] + n + .25 * t.P[:, 0]; [t.fill(m * t.edge(np.abs(q - a) - w), c) for a, w, c in ((.16, .030, '#ffffff'), (.02, .022, '#8ae8ff'), (-.10, .030, '#ff9ad8'))]

    @f.over
    def face(t):
        def mad(cv):
            for s in (-1, 1): cv.shape([(s * 6, 8), (s * 9, 24), (s * 26, 28), (s * 34, 16), (s * 24, 4)], '#fffbe8', 3); cv.put(cv.mask(ellipse((s * 18, 14), 6, 7)), INK); cv.brush([(s * 2, 14), (s * 18, 29), (s * 42, 34)], 7, taper=(.15, .3))
            cv.shape([(-24, -20, 1), (0, -12), (24, -20, 1), (14, -36), (-14, -36)], '#5a0a4a', 3); [cv.brush([(x, -15), (x, -33)], 2.5, '#fffbe8') for x in (-10, 0, 10)]
        t.decal((0, 0, .29), (0, 0, 1), .44, mad, on='pearl', depth=.14); [t.decal((x, y, -.27), (0, 0, -1), .10, lambda cv: cv.put(cv.mask(ellipse((0, 0), 36, 36)), INK), on='pearl', depth=.08) for x, y in ((-.05, .06), (.05, .06), (0, -.05))]
    f.clip('idle', .9, loop=True, fn=lambda p, t, u: p.rot('all', 360 * u, 0, 0)); return f


@scene
def bubblering():
    """What a smoker does under water: 1.6 m across, open in the middle."""
    f = shot('bubblering', 1.6, tris=(120, 1800), tex=512); f.bone('in', 'root', (0, 0, 0)); A9 = np.arange(12) / 12 * TAU; f.add('ring', ARCS(.62, .100, 8, 4), 'bub', 'root', contact=0); f.add('core', ARCS(.50, .030, 5, 4, 9, .03), 'core', 'in', contact=0, line=.4)
    f.add('drops', same([globe((np.sin(a) * (.62 + .10 * (-1) ** k), np.cos(a) * (.62 + .10 * (-1) ** k), -.10 - .03 * (k % 3)), .035 + .020 * (k % 3), 7, 5) for k, a in enumerate(A9)]), 'core', 'root', contact=0, line=.6); f.coat('bub', '#48c8ff', shade='#2a6af0', hi='#e8ffff', glow=.85, ao=0, crease=0, grime=0, scuff=0, shine=.4, dots=.5); f.coat('core', '#eaffff', shade='#9ae0ff', glow=1, ao=0, crease=0, grime=0, shine=0)

    @f.under
    def film(t): m = t.at('bub'); a = np.arctan2(t.P[:, 0], t.P[:, 1]); r = np.hypot(t.P[:, 0], t.P[:, 1]); q = np.mod(a * 6 / TAU + (r - .62) * 4 + t.P[:, 2] * 3, 1); t.fill(m * (q < .22), '#ff8ae8'); t.fill(m * (q > .22) * (q < .34), '#ffffff'); t.fill(m * (q > .62) * (q < .72), '#b8ffb0')
    f.clip('idle', 1.0, loop=True, fn=lambda p, t, u: (p.rot('root', 0, 0, 360 * u), p.size('root', 1 + .05 * wave(u, 2), 1 - .05 * wave(u, 2), 1), p.size('in', 1 + .10 * wave(u, 2, .2)))); return f


@scene
def whale():
    """BIG WALTER, 24 m, the best bass player there is. Nose at +Z. His back is flat enough to sit on (y 2.6 between z -3 and 3), the blowhole is at (0, 3.6, 6) and takes the leg of the sock, the eyes are as big as you.
    Freckles that glow, on either flank they make a bass clef. Two iron bands with rings hold the chains; they burst when he breathes."""
    f = S('whale', 24., F5, 'chained struggle breath sing look swim ride', height=6.5, radius=2.6, tex=2048, pen=.034, tris=(8000, 14000), outline=2.6, light=(-.25, .86, .44), pitch=8.5, show=dict(views=((0, 4), (55, 10), (90, 0), (180, 8)), close=dict(yaw=62, pitch=4, zoom=2.6, at=(0, .2, 7.5)), close2=dict(yaw=20, pitch=-22, zoom=1.6, at=(0, -.4, 6)), more=[dict(clip='breath', t=1.5, yaw=50), dict(clip='sing', t=1., yaw=40), dict(clip='swim', t=1., yaw=70, pitch=12)]))
    B = lambda n, par, q: f.bone(n, par, q); B('body', 'root', (0, .1, 0)); B('belly', 'body', (0, -.3, 1.2)); B('head', 'body', (0, .3, 5.0)); B('jaw', 'head', (0, -.75, 7.2)); B('hole', 'head', (0, 3.45, 6.0)); B('tail1', 'body', (0, .15, -3.8)); B('tail2', 'tail1', (0, .22, -6.2)); B('tail3', 'tail2', (0, .30, -8.3)); B('fluke', 'tail3', (0, .36, -10.0))        # noqa: E731
    for s_, q in ((-1, 'L'), (1, 'R')): B('fin' + q, 'body', (s_ * 2.15, -1.25, 4.5)); B('fin2' + q, 'fin' + q, (s_ * 3.9, -2.05, 3.6)); B('tip' + q, 'fluke', (s_ * 1.5, .40, -10.8))
    skin = lambda c, d, far=9.: M.ray(np.asarray(c, float) + np.asarray(d, float) / np.linalg.norm(d) * far, -np.asarray(d, float))        # noqa: E731   from inside to the skin
    MZ, MY = [8.75, 9.2, 10., 11., 12.6], [-.58, -.70, -.62, -.36, .12]; ym = lambda z: np.interp(z, MZ, MY)                       # noqa: E731   the line of the mouth
    M = Sculpt(res=.1035, zone='skin', bone='body')
    M.add(ell((0, .05, 1.5), (2.62, 2.45, 7.7))).pair(ell((-1.05, 1.0, -.1), (1.70, 1.59, 7.6)), .5).add(ell((0, .30, 6.7), (2.62, 2.30, 5.0)), .6).add(ell((0, .55, 9.6), (1.95, 1.18, 2.75)), .6).add(ell((0, 1.95, 6.2), (1.85, 1.16, 3.2)), .7).add(ell((0, 3.02, 6.0), (.86, .55, 1.10)), .35)
    M.add(ell((0, -1.05, 7.2), (2.72, 1.70, 5.0)), .45).add(ell((0, -.95, 2.4), (2.50, 1.65, 5.2)), .8).add(cone((0, .15, -3.6), (0, .34, -10.0), 1.72, .32), 1.3).add(ell((0, .32, -7.8), (.20, .62, 2.3)), .5)
    EY = V3(-2.42, -.28, 7.7); M.pair(ell(EY + (.10, .10, 0), (.60, 1.04, 1.16), (0, 24, 0)), .45).pair(ell(EY + (-.18, .80, -.05), (.42, .24, .95), (8, 24, 10)), .46)      # sockets and brows
    CUP = EY + (-.12, 0, .06); M.pair(ball(CUP, .90), .06, op=CUT)
    M.cut(extrude((0, 0, 0), [(z, y - .14) for z, y in zip(MZ, MY)] + [(z, y + (.02 if i == 4 else .14)) for i, (z, y) in enumerate(zip(MZ[::-1], MY[::-1]))], 3.4, .0, (0, -90, 0)), .09).cut(ell((0, -.62, 9.85), (1.72, .60, 1.72), (-12, 0, 0)), .03, 'maw')
    M.cut(cyl((0, 3.2, 6.0), .43, 2.6, .0), .10, 'hole'); M.welt(cyl((0, 3.2, 6.0), .60, 2.6, .0), .05, .12)

    def W(V):
        x, y, z = V.T; a, b, c, d = ss(-2.4, -5.2, z), ss(-5.2, -7.2, z), ss(-7.2, -9.2, z), ss(-9.4, -10.4, z); h = ss(3.2, 6.0, z); j = ss(ym(z) + .05, ym(z) - .05, y) * ss(6.6, 9.0, z); o = ss(1.05, .45, np.hypot(x, z - 6.0)) * ss(2.6, 3.2, y); g = ss(1.0, -.8, y) * ss(-4., -1.5, z) * ss(6.0, 3.5, z)
        t_ = dict(tail1=a * (1 - b), tail2=a * b * (1 - c), tail3=a * b * c * (1 - d), fluke=a * b * c * d); m = (1 - a) * (1 - h); return dict(body=m * (1 - g), belly=m * g, head=h * (1 - j) * (1 - o), hole=h * (1 - j) * o, jaw=h * j, **t_)
    f.sculpt('hull', M, tris=5760, weights=W, maxedge=1.1)
    # ---- fins, fluke, the small fin on the back
    f.add('finL', pipe([(-1.9, -1.15, 4.7), (-2.9, -1.62, 4.35), (-4.2, -2.18, 3.55), (-5.3, -2.55, 2.45), (-5.95, -2.72, 1.45)], [.72, .82, .72, .48, .06], 11, 15, flat=.27, up=(.35, -.12, .93)), 'fin', lambda V: (lambda a, b: dict(body=1 - a, finL=a * (1 - b), fin2L=a * b))(ss(-1.9, -2.6, V[:, 0]), ss(-3.2, -4.6, V[:, 0])), contact=.4); f.mirror('finL')
    f.add('flukeL', pipe([(.12, .34, -9.85), (-.95, .37, -10.25), (-2.3, .42, -10.70), (-3.6, .50, -11.35), (-4.55, .62, -12.30)], [.42, .84, .92, .62, .05], 11, 14, flat=.20, up=(.35, 0, .93)), 'fin', lambda V: (lambda a: dict(fluke=1 - a, tipL=a))(ss(-.8, -2.2, V[:, 0])), contact=.4); f.mirror('flukeL')
    p, _ = skin((0, .2, -7.1), (0, 1, 0)); f.add('dorsal', plate([(.62, -.15), (.15, .34), (-.42, .72), (-.62, .70), (-.38, .20), (-.45, -.15)], .20, .06, at=tuple(p), deg=(0, -90, 0)), 'fin', 'tail2', contact=.5)
    # ---- the mouth: baleen like the teeth of a comb, a tongue
    BU = lambda u: np.stack([-1.52 * np.cos(np.pi * u), 0 * u, 9.35 + 2.05 * np.sin(np.pi * u) ** .8], 1)                         # noqa: E731
    f.add('baleen', sheet(lambda u, v: BU(u) * np.stack([1 - .06 * v, v * 0, 1 - .01 * v], 1) + np.stack([0 * u, ym(BU(u)[:, 2]) + .12 - .62 * v, 0 * u], 1), 26, 2, .08), 'comb', 'head', contact=.3); f.add('tongue', globe((0, -1.05, 9.7), (1.15, .26, 1.45), 12, 7), 'tongue', 'jaw', contact=.3)
    # ---- the eyes
    f.eye('eyeL', tuple(EY), .80, 'head', deg=(0, -66, 0), flat=.86, iris='#ffd060', pupil=.36, irisr=.62, white='#f4fbff', lid='#2f74f0', lidopen=30,  low='#2f74f0', lowopen=40, glow=.75, n=20, dens=2.4)
    clean(f, 'eyeL', 'lidL', 'lowL', shine=.6); [setattr(q, 'contact', 0) for q in f.parts if q.name in ('eyeL', 'eyeR')]; f.coats_['eyeL'].line = 0; e = list(f.eyes[-1]); e[5] = V3(1.6, .98, .30); f.eyes[-1] = tuple(e)      # brighter than white: the outer iris is .62 of it, orange
    # ---- barnacles on the chin and the brow, freckles that glow
    rnd = np.random.default_rng(9); BA = []
    for c, d, n in (((0, -1., 8.6), (-.5, -.55, .9), 4), ((0, -1., 8.6), (.55, -.35, .9), 3), ((0, .6, 8.), (.35, .8, .8), 3), ((0, .5, 6.), (-.75, .75, .1), 3)):
        for _k in range(n): q, m = skin(c, V3(*d) + rnd.uniform(-.20, .20, 3)); r = rnd.uniform(.11, .22); BA.append(turned([(0, -.05), (r, -.05), (r * .66, r * .9), (r * .34, r * .62), (0, r * .3)], 6, at=q, axis=m))
    f.add('barn', same(BA), 'barn', W, contact=.4, line=.7)
    CL = [(-.52, .16, .20), (-.60, .50, .10), (-.36, .80, .13), (.0, .92, .15), (.38, .80, .17), (.60, .48, .19), (.62, .08, .18), (.48, -.32, .16), (.22, -.68, .13), (-.12, -.96, .11), (-.48, -1.18, .08), (1.02, .56, .14), (1.02, .02, .14)]; FR = []
    for s_ in (-1, 1):
        FR += [(skin((0, .15, -.4 + s_ * u * 1.55), (s_, .08 + v * .50, 0)), r * 1.25) for u, v, r in CL]
        FR += [(skin((0, .15, z), (s_ * np.cos(np.radians(h)), np.sin(np.radians(h)), 0)), r) for z, h, r in ((9.6, 28, .10), (9.0, 20, .13), (8.9, 34, .09), (9.8, 14, .08), (6.4, -22, .12), (6.1, -34, .09), (5.8, -14, .10), (6.9, 48, .10), (5.2, 38, .13), (4.1, 30, .09), (3.0, 44, .11), (-2.6, 30, .12), (-3.4, 12, .10), (-3.9, 40, .13), (-4.8, 20, .09), (-5.8, 34, .11), (-6.6, 10, .09), (-7.6, 26, .10), (-8.6, 14, .08))]
    f.add('freckles', same([turned([(r, -.04), (r * .92, .03), (0, .06)], 8, at=q, axis=m) for (q, m), r in FR]), 'lamp', W, contact=0, line=.5)
    # ---- the iron he was sold with
    for n, z, yc in (('band1', 4.5, -.1), ('band2', -4.9, .15)):
        B(n, 'body' if z > 0 else 'tail1', (0, yc, z)); a = np.arange(30) / 30 * TAU; P = [skin((0, yc, z), (np.sin(q), np.cos(q), 0))[0] for q in a]; f.add(n, pipe([V3(*q) - V3(q[0], q[1] - yc, 0) * .005 for q in P], .36, 6, 30, flat=.34, up=(0, 0, 1), closed=True), 'iron', n, contact=0)
        f.add(n + 's', same([turned([(0, -.02), (.12, -.02), (.10, .08), (0, .11)], 6, at=P[i] * V3(1.05, 1.05, 1), axis=(P[i][0], P[i][1] - yc, 0)) for i in range(0, 30, 3) if i not in (9, 21)]), 'stud', n, contact=0)
        for s_, k in ((1, 1 if z < 0 else 2), (-1, 3 if z < 0 else 4)): q, m = skin((0, yc, z), (s_, -.42, 0)); q = q + m * .42; f.add('ring%d' % k, merge(pipe([q + V3(0, 0, np.sin(b) * .40) + m * np.cos(b) * .40 for b in np.arange(10) / 10 * TAU], .11, 5, 10, closed=True, up=(0, 1, 0)), rounded((.40, .40, .56), .08, at=q - m * .42)), 'iron', n, contact=0); f.point('lock%d' % k, n, tuple(q + m * .40), model=True)
    ghost_ = ('band1', 'band2', 'band1s', 'band2s', 'ring1', 'ring2', 'ring3', 'ring4'); old = f._scene

    def scene_(): ps = f.parts; f.parts = [q for q in ps if q.name not in ghost_]; old(); f.parts = ps                              # the bands go away later: no shade of theirs on his skin
    f._scene = scene_
    K = dict(grime=0, scuff=0); f.coat('skin', '#2f7cf4', shade='#1c2ba6', hi='#b4e4ff', shine=.20, glow=.20, dots=.85, solid=.45, ao=.8, **K); f.coat('maw', '#c83a90', shade='#5a0c60', light=0, glow=.25, ao=.4, crease=0, **K); f.coat('hole', '#141c70', shade='#0a0c40', light=0, ao=.5, **K); f.coat('fin', '#2a68e8', shade='#1a2698', hi='#a8dcff', shine=.16, glow=.20, **K)
    f.coat('comb', '#fff0c8', shade='#c89ad8', glow=.35, light=0, **K); f.coat('tongue', '#ff8ac0', shade='#a83090', shine=.3, glow=.2, **K); f.coat('barn', '#ffe8d0', shade='#b07ad0', hi='#ffffff', glow=.15, **K); f.coat('lamp', '#aafff0', shade='#6ae8ff', hi='#ffffff', glow=1., ao=0, line=.35, crease=0, **K); f.coat('iron', '#7a5a8a', shade='#2c1c50', hi='#e8c0d8', shine=.30, scuff=.8, grime=0); f.coat('stud', '#ff9a4a', shade='#8a2a4a', shine=.4, **K)

    @f.under
    def pattern(t):
        P = t.P; x, y, z = P.T; h = t.at('skin'); b = np.interp(z, [-10, -6, -2, 3, 7, 9, 12.5], [.15, -.45, -.85, -.80, -1.35, -.95, -.10]) + .16 * np.sin(z * 1.5) + .07 * np.sin(z * 4.1); r = b - y
        n = t.noise(.55, 3, 5); t.fill(h * (n > .56) * (y > b), '#4a98ff'); t.fill(h * (n > .66) * (y > b), '#74bcff'); t.fill(h * (t.noise(.8, 2, 8) > .66) * (y > b), '#2358d8')
        t.fill(h * t.edge(-r), '#dff4ff'); t.fill(h * t.line(r, .045), '#8ad0ff'); ph = np.arctan2(x, -(y - .3)); q = np.abs(np.mod(ph / np.pi * 21, 1) - .5); long_ = t.edge(-(z - (-.6 + .5 * np.cos(ph * 9)))) * t.edge(z - 12.6); w = np.pi / 21 * np.hypot(x, y - .3)
        t.fill(h * t.edge(-r + .10) * long_ * t.edge((.5 - q) * w - .040), '#2f62d8'); t.fill(h * t.edge(-r + .10) * long_ * t.edge(np.abs((.5 - q) * w - .085) - .022), '#8fd8ff')
        cup = np.linalg.norm(P * (-np.sign(x)[:, None] * (1, 0, 0) + V3(0, 1, 1)) - CUP, axis=1); t.fill(h * t.edge(cup - .925), '#2358d8'); lip = np.abs(y - ym(z)) - .115; t.fill(h * t.edge(lip) * (z > 8.72), '#1a2a9a')
        k = t.at('fin'); t.fill(k * t.edge(np.abs(np.mod(np.abs(x) * 1.0 + z * .35, .9) - .45) - .05) * (np.abs(x) > 2.8), '#4a98ff'); t.fill(k * ss(4.6, 5.8, np.abs(x)) * .8, '#8fd8ff'); t.fill(k * (z < -9) * ss(2.4, 3.6, np.abs(x)) * .8, '#8fd8ff'); c = t.at('comb'); t.fill(c * t.bands(np.arctan2(x, z - 9.3) * 1.7, .16, .34), '#c89ad8')
        i_ = t.at('iron'); t.fill(i_ * (t.noise(2.2, 2, 3) > .60), '#d8683a')

    @f.over
    def ink_(t):
        d = V3(.52, .33, .68); k = np.clip(1.25 - np.linalg.norm(t.rgb - d, axis=1) / .30, 0, 1) * t.at('skin') * (t.P[:, 1] < .6); t.fill(k, '#6ea4f6'); x, y, z = t.P.T; h = t.at('skin'); cup = np.linalg.norm(t.P * (-np.sign(x)[:, None] * (1, 0, 0) + V3(0, 1, 1)) - CUP, axis=1); t.fill(h * t.line(cup - .94, .030), '#120e30'); t.fill(h * t.line(np.abs(y - ym(z)) - .125, .026) * (z > 8.75), '#120e30')      # drawn by rule, not by the mesh: smooth at arm's length
       
        for s_ in (-1, 1):
            c = [skin((0, yy, zz), (s_, 0, 0))[0] for yy, zz in ((-.58, 8.95), (-.62, 8.72), (-.80, 8.50), (-1.02, 8.42))]; t.stroke([tuple(q) for q in c], .045, '#141c70', on='skin')
            for k in range(2): t.stroke([tuple(skin((0, yy + .16 * k, zz), (s_, 0, 0))[0]) for yy, zz in ((.72, 8.5), (.92, 8.0), (.92, 7.3), (.74, 6.8))], .028, '#1c2ba6', on='skin')
    # ================================================================ moves: slow, like a tide
    def iron(p, k): [p.size(n, max(k, .004)) for n in ('band1', 'band2')]; return p                                               # noqa: E306
    def side(k, a): R = rot((0, 66 if k == 'R' else -66, 0)); return R @ rot((a, 0, 0)) @ R.T                                     # noqa: E306   a nod in the eye's own frame: they look sideways
    def lids(p, a, lo=0., q='LR'): a = min(a, 73 - lo); [(p.turn('lid' + k, side(k, a)), p.turn('low' + k, side(k, -lo))) for k in q]; return p      # noqa: E306
    def gaze(p, x, y=0., q='LR'): [p.turn('eye' + k, rot((0, x * (1 if k == 'R' else -1), 0)) @ side(k, -y)) for k in q]; return p      # noqa: E306  x + = outward, back; - = forward
    def tail(p, u, k, n=1, d=0.): [p.rot(b, a * k * wave(u, n, -.13 * i) + d * e, 0, 0) for i, (b, a, e) in enumerate((('tail1', 4, 1), ('tail2', 7, 1.2), ('tail3', 10, 1.3), ('fluke', 16, 1.5)))]; [p.rot('tip' + q, 9 * k * wave(u, n, -.62)) for q in 'LR']; return p      # noqa: E306
    def fins(p, up, back=0., tw=0.): [(p.rot('fin' + q, tw, back * m, up * m), p.rot('fin2' + q, 0, back * m * .5, up * m * .6)) for q, m in (('L', -1), ('R', 1))]; return p      # noqa: E306
    def base(p, u, k=1., shut=2.9, slit=.30): p.rot('jaw', -shut); p.size('hole', slit, 1, .75); g = 1 + .012 * k * wave(u, 1); p.size('belly', g, g, 1); return p      # noqa: E306

    def idle(p, t, u): base(p, u); iron(p, 0); tail(p, u, .6); fins(p, 5 * wave(u, 1, .2), 0, 4 * wave(u, 1)); p.move('body', y=.05 * wave(u, 1)); lids(p, 8 + 60 * bump(u, .60, .66), 4 + 14 * bump(u, .60, .66)); gaze(p, 4 * wave(u, 1), 0)
    f.clip('idle', 6.0, loop=True, fn=idle)

    def chained(p, t, u): base(p, u, 1., 2.9, 1.); iron(p, 1); tail(p, u, .35, 1, 5); fins(p, -20 + 3 * wave(u, 1, .2), 10, 0); p.rot('jaw', -2.9 + .8 * wave(u, 1)); lids(p, 24 + 40 * bump(u, .52, .62), 8 + 12 * bump(u, .52, .62)); gaze(p, -12 + 6 * wave(u, 1), -16)      # noqa: E306   the head stays where the sock is
    f.clip('chained', 5.0, loop=True, fn=chained)

    def struggle(p, t, u):
        e = bump(t, 0, 2.4) ** .7; w = np.sin(TAU * t / .8); base(p, u, 1., 2.9, 1.); iron(p, 1); q = 1 + .05 * e * np.sin(TAU * t / .4); [p.size(n, q, q, 1) for n in ('band1', 'band2')]; g = 1 + .10 * e * (.5 + .5 * np.sin(TAU * t / .4)); p.size('belly', g, g, 1); tail(p, t / .8, 2.2 * e, 1, 5 * (1 - e)); [p.rot(b, 0, a * e * np.sin(TAU * (t / 1.2 - .1 * i)), 0) for i, (b, a) in enumerate((('tail1', 6), ('tail2', 9), ('tail3', 12)))]
        fins(p, -20 * (1 - e) + 26 * e * w, 10 - 10 * e, 14 * e * w); p.rot('jaw', -2.9 + 9 * e * (.5 + .5 * np.sin(TAU * t / .8))); lids(p, 24 - 40 * e, 8 - 14 * e); gaze(p, -12 + 22 * e * np.sin(TAU * t / 1.2), -16 + 20 * e)
    f.clip('struggle', 2.4, fn=struggle)

    def breath(p, t, u):                                                                                                         # a long breath in, held; then the water above him belongs to him
        i_, o = ramp(t, 0, 1.3) * (1 - ramp(t, 1.45, 1.75)), key(t, (1.45, 0), (1.62, 1, 'out'), (2.1, .6), (2.5, 0)); base(p, 0., 0., 2.9, 1); g = 1 + .20 * i_ - .05 * o; p.size('belly', g, g, 1 + .03 * i_); p.size('hole', 1 + .55 * o - .10 * i_ - .62 * ramp(t, 2.0, 2.5), 1 + .25 * o, 1 + .5 * o - .25 * ramp(t, 2.0, 2.5)); b = 1 + .10 * i_ if t < 1.5 else (1.15 + 1.1 * (t - 1.5)) * (1 - ramp(t, 1.62, 1.80)); p.size('band1', max(b, .004), max(b, .004), max(min(1., b), .004)); p.size('band2', max(b, .004), max(b, .004), max(min(1., b), .004))
        p.rot('head', -3 * i_ + 5 * o); p.rot('jaw', -2.9 + 12 * i_ * (t < 1.45) + 5 * o); lids(p, 24 * (1 - ramp(t, 0, .6)) + 44 * bump(t, .5, 1.5) - 10 * o, 10 * (1 - i_) - 8 * o); gaze(p, -10, 10 * i_); tail(p, 0, 0, 1, 5 * (1 - ramp(t, 0, .8)) - 8 * i_ + 12 * o); fins(p, -20 * (1 - ramp(t, 0, .9)) + 20 * i_ - 26 * o, 10 * (1 - ramp(t, 0, .9)))
    f.clip('breath', 2.5, fn=breath, events=dict(breath=1.5))

    def sing(p, t, u): base(p, u, 1., 0); iron(p, 0); g = 1 + .055 + .045 * wave(u, 4); p.size('belly', g, g, 1); p.rot('jaw', 6 + 4 * wave(u, 2) + .8 * wave(u, 12)); p.rot('head', -4 + 2.5 * wave(u, 1)); tail(p, u, 1.0); fins(p, 14 + 10 * wave(u, 1, .1), -8, 8 * wave(u, 1)); lids(p, 50, 24 + 3 * wave(u, 2)); gaze(p, -6, 8); p.move('body', y=.10 * wave(u, 1))      # noqa: E306   eyes shut, throat like a bass drum
    f.clip('sing', 4.0, loop=True, fn=sing)

    def look(p, t, u):                                                                                                           # a slow blink joins the loop: when he opens the eye it is on you
        c = max(1 - ramp(t, .15, .95), ramp(t, 6.75, 7.0)) + .9 * bump(t, 3.7, 4.25); base(p, u); iron(p, 0); tail(p, u, .3); fins(p, 3 * wave(u, 1), 0); lids(p, -8 + 66 * c, -6 + 32 * c, 'R'); lids(p, 20 + 44 * c, 10, 'L'); d = 2.2 * np.sign(np.sin(TAU * u * 3)) * min(1., abs(np.sin(TAU * u * 3)) * 6); gaze(p, 24 + d, 1.5 * wave(u, 2), 'R'); p.rot('jaw', -2.9 - .3 * ramp(t, 1.5, 2.5) * (1 - ramp(t, 6, 7))); p.rot('head', 0, .8 * wave(u, 1), 0)
    f.clip('look', 7.0, loop=True, fn=look)

    def swim(p, t, u): base(p, u); iron(p, 0); tail(p, u, 2.0); p.move('body', y=.22 * wave(u, 1, .3)); p.rot('body', 2.6 * wave(u, 1, .05)); p.rot('head', -2.4 * wave(u, 1, .0)); fins(p, 8 + 16 * wave(u, 1, .35), 16, 8 * wave(u, 1, .1)); lids(p, 10 + 60 * bump(u, .5, .57), 6); gaze(p, -10, 0)      # noqa: E306
    f.clip('swim', 4.0, loop=True, fn=swim)

    def ride(p, t, u): base(p, u, .5); iron(p, 0); tail(p, u, 1.5); p.move('body', y=.03 * wave(u, 1)); p.rot('head', 1.0 * wave(u, 1, .2)); fins(p, 10 + 9 * wave(u, 1, .3), 22, 0); lids(p, 16 + 54 * bump(u, .7, .77), 16); gaze(p, 6 * wave(u, 1), 6)      # noqa: E306   people sit on him: the back stays put, he smiles
    f.clip('ride', 4.0, loop=True, fn=ride)
    f.point('eye', 'eyeR', (0, 0, .72)); f.point('hole', 'head', (0, 3.6, 6.0), model=True); f.point('mouth', 'head', (0, -.1, 12.1), model=True); [f.point('seat%d' % (i + 1), 'body', (0, 2.6, z), model=True) for i, z in enumerate((-3., -1., 1., 3.))]; return f


if __name__ == '__main__':
    if sys.argv[1] == 'all': [IT[n]().main() for n in (sys.argv[2:] and [a for a in sys.argv[2:] if a in IT] or list(IT))]
    else: main()

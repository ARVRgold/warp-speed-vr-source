"""Things of floor 4 (ON AIR): python props/scene4.py <id> [--draft] [--look] [--install]     `all` instead of <id> builds every one.
What lies on a pedestal has its origin at the bottom; ring, balloon, socket, lamp_red and the shots have it in the middle; everything looks along +Z. Yellow = take or grab, hot red = hit."""
from _scene import *                                                                                                              # noqa: F401,F403
from foekit_anim import rot
from foekit import horn, turned, ring, spring, sheet, teeth, wire, same, Sculpt, ell, cone, ball, box, torus, tube, look, solid, star
import numpy as np
F4 = 5; V3 = lambda *q: np.array(q, float); HOT = dict(shade='#c4001c', hi='#ffe0a8', glow=.85, ao=.15, crease=.2, line=.5, grime=0, scuff=0, shine=.25, dots=.6, solid=.2)       # noqa: E731
CLOSE = lambda y, z=.9, yaw=24: dict(yaw=yaw, pitch=8, zoom=z, at=(0, y, 0))                                                         # noqa: E731


def T(id, size, need='', tex=1024, pen=None, tris=(300, 7000), **kw): return S(id, size, F4, need, tex=tex, pen=pen or max(.0022, size * .0058), tris=tris, outline=kw.pop('outline', .9 if size > .8 else .6), **kw)


def bob(p, t, u, y=.02, a=6, b='all'): return p.move(b, y=y * wave(u, 1)).rot(b, 0, a * wave(u, 1, .2), 2.5 * wave(u, 1, .4))


# ================================================================================================ what you find on pedestals
@scene
def gloves():
    f = T('gloves', .34, light=(-.35, .6, .72)); f.bone('all', 'root', (0, .02, 0)); f.bone('gL', 'all', (-.085, .05, 0)); f.bone('gR', 'all', (.085, .05, 0))
    TIP = [((-.126, .172), (-.150, .262), .0170), ((-.102, .182), (-.108, .300), .0180), ((-.074, .182), (-.064, .296), .0178), ((-.049, .170), (-.024, .256), .0160)]
    for k in range(4):
        for s, q in ((1, 'L'), (-1, 'R')): f.bone('f%d%s' % (k, q), 'g' + q, (s * TIP[k][0][0], TIP[k][0][1], 0))
    M = Sculpt(res=.0032, zone='hide', bone='gL'); M.add(ell((-.088, .135, 0), (.050, .058, .024))).add(cone((-.088, .085, 0), (-.088, .040, 0), .036, .042), .02)
    for k, (a, b, r) in enumerate(TIP): M.add(cone((*a, 0), (*b, .012), r, r * .92), .010, 'hide', 'f%dL' % k)
    M.add(cone((-.052, .115, .008), (-.012, .172, .030), .018, .0155), .014, 'hide', 'gL'); f.sculpt('handL', M, tris=1000, weights=Soft(.02))
    f.add('capsL', [turned([(.0, -.030), (r * 1.06, -.028), (r * 1.14, -.008), (r * .98, .012), (r * .5, .021), (0, .023)], 9).at((*b, .012), R=look(V3(b[0] - a[0], b[1] - a[1], .012))) for a, b, r in TIP] + [turned([(0, -.020), (.0205, -.018), (.0215, .000), (.013, .021), (0, .025)], 9).at((-.012, .172, .030), R=look(V3(.04, .057, .022)))], 'tip', lambda V: {'f%dL' % k: (np.argmin(np.stack([np.hypot(V[:, 0] - b[0], V[:, 1] - b[1]) for a, b, r in TIP] + [np.hypot(V[:, 0] + .012, V[:, 1] - .172)]), 0) == k) * 1. for k in range(4)} | {'gL': (np.argmin(np.stack([np.hypot(V[:, 0] - b[0], V[:, 1] - b[1]) for a, b, r in TIP] + [np.hypot(V[:, 0] + .012, V[:, 1] - .172)]), 0) == 4) * 1.}, contact=.4)
    f.add('cuffL', turned([(0, .0), (.050, .0), (.055, .010), (.052, .040), (.047, .062), (0, .066)], 16, at=(-.088, 0, 0), scale=(1, 1, .82)), 'cuff', 'gL', contact=.5); f.add('strapL', ring((-.088, .068, 0), .043, .009, 16, 6, sq=.5), 'tip', 'gL', contact=.4)
    f.add('pads', merge(*[globe((x, y, .024), (r, r * .8, .008), 9, 5) for x, y, r in ((-.112, .150, .016), (-.080, .156, .016), (-.060, .134, .013), (-.100, .112, .022))]), 'pad', 'gL', contact=.4); f._copy(f.get('pads'), 'padsR', lambda m: m.flip(), True); f.mirror('handL', 'capsL', 'cuffL', 'strapL')
    f.add('hook', pipe([(-.028, .085, .010), (-.012, .108, .010), (.012, .108, .010), (.028, .085, .010), (.022, .050, .010), (-.022, .050, .010)], .0072, 7, 20, closed=True), 'steel', 'all', contact=.4)
    f.coat('hide', '#ffc21a', shade='#c85a1a', hi='#fff6b0', shine=.08); f.coat('tip', '#ff6a2a', shade='#a82a2a', hi='#ffd8a0', shine=.2); f.coat('cuff', '#4a3ae0', shade='#1e1478', hi='#b0a8ff'); f.coat('pad', '#33206a', shade='#1a0c40', hi='#8a6ae0', shine=.15); f.coat('steel', '#d8e0f4', shade='#5a608c', shine=.6)

    @f.under
    def pat(t): c = t.at('cuff'); t.fill(c * t.bands(t.P[:, 1], .018, .4), '#35d8d0')

    @f.over
    def ink(t):
        for s in (-1, 1): t.stitch([(s * .125, .10, -.024), (s * .088, .112, -.03), (s * .052, .10, -.024)], w=.0016, color='#fff6d0', on='hide'); t.decal((s * .088, .145, -.03), (0, 0, -1), .055, lambda cv: cv.shape(star(40, 18, 5), '#ff6a2a', 5) if False else cv.shape([(0, 40, 1), (10, 12, 1), (38, 10, 1), (16, -8, 1), (24, -36, 1), (0, -18, 1), (-24, -36, 1), (-16, -8, 1), (-38, 10, 1), (-10, 12, 1)], '#ff6a2a', 5), on='hide', depth=.03)

    def wag(p, t, u):
        bob(p, t, u, .008, 10)
        for q, s in (('L', -1), ('R', 1)):
            p.rot('g' + q, 0, s * -10, s * (-9 - 5 * wave(u, 1, .1))); [p.rot('f%d%s' % (k, q), 26 * max(0, wave(u, 2, .09 * k + (.5 if s > 0 else 0))), 0, 0) for k in range(4)]
    f.clip('idle', 2.6, loop=True, fn=wag); return f


@scene
def jetpack():
    """Two hair spray cans with ambition, a pressure gauge for a face."""
    f = T('jetpack', .66, open_=.5, pen=.0036, light=(-.4, .6, .69)); f.bone('all', 'root', (0, .3, 0)); f.bone('lid', 'all', (0, .36, .09)); f.bone('needle', 'all', (0, .325, .135))
    for s, q in ((-1, 'L'), (1, 'R')): f.bone('can' + q, 'all', (s * .125, .30, 0)); f.bone('fire' + q, 'can' + q, (s * .125, .085, 0)); f.bone('fin' + q, 'can' + q, (s * .20, .16, 0))
    f.add('canL', turned([(0, .135), (.062, .135), (.080, .150), (.084, .165), (.084, .440), (.078, .462), (.050, .492), (.036, .500), (.034, .530), (.042, .534), (.040, .562), (.022, .580), (0, .584)], 18, at=(-.125, 0, 0), zones=['chrome', 'chrome', 'can', 'can', 'can', 'chrome', 'chrome', 'chrome', 'cap', 'cap', 'cap', 'cap']), 'can', 'canL')
    f.add('nozL', turned([(0, .130), (.034, .130), (.040, .112), (.060, .072), (.066, .066), (.062, .058), (.050, .064), (.030, .100), (0, .104)], 16, at=(-.125, 0, 0)), 'chrome', 'canL', contact=.5); f.add('fireL', turned([(0, -.060), (.016, -.030), (.036, .015), (.050, .055), (.040, .090), (0, .098)], 9, at=(-.125, 0, 0), shape=lambda a, y: 1 + .16 * np.cos(a * 3)), 'fire', 'fireL', contact=0, line=.5, wobble=.6); f.add('coreL', turned([(0, -.015), (.018, .015), (.030, .052), (0, .080)], 7, at=(-.125, 0, .024)), 'core', 'fireL', contact=0, line=0)
    f.add('finL', plate([(0, 0), (-.085, -.055), (-.095, -.030), (-.075, .060), (0, .110)], .014, .004, at=(-.200, .175, 0)), 'fin', 'finL', contact=.4); f.mirror('canL', 'nozL', 'fireL', 'coreL', 'finL')
    f.add('block', rounded((.150, .270, .110), .026, at=(0, .305, .020)), 'block', 'all', contact=.5); f.add('gauge', turned([(0, -.02), (.066, -.02), (.070, .010), (.060, .022), (.054, .012), (0, .012)], 20, at=(0, .325, .080), zones=['gold'] * 4 + ['dial'], **Z), 'dial', 'all', contact=.4); f.add('needle', merge(plate([(-.006, -.010), (0, .046), (.006, -.010)], .006, .0015).at((0, .325, .100)), globe((0, .325, .100), (.010, .010, .007), 7, 4)), 'hot', 'needle', contact=0, line=.6)
    f.add('bandsL', same([ring((-.125, y, 0), .083, .011, 18, 5, sq=.6) for y in (.222, .420)]), 'belt', 'canL', contact=.4); f.mirror('bandsL'); f.add('strapL', pipe([(-.07, .43, -.03), (-.085, .47, -.09), (-.088, .38, -.150), (-.080, .24, -.130), (-.07, .19, -.04)], .018, 5, 11, flat=.45, up=(1, 0, 0)), 'belt', 'all', contact=.4); f.mirror('strapL')
    f.add('grip', pipe([(-.045, .44, .02), (-.040, .485, .02), (.040, .485, .02), (.045, .44, .02)], .012, 7, 9), 'gold', 'all', contact=.4); f.add('hoseL', pipe([(-.05, .20, .07), (-.09, .165, .11), (-.125, .19, .09)], .012, 6, 7, cap='flat'), 'cap', 'all', contact=.4); f.mirror('hoseL')
    f.coat('can', '#ff3f9a', shade='#8a1070', hi='#ffd0e8', shine=.3); f.coat('chrome', '#dfe8fa', shade='#5a6294', shine=.6); f.coat('cap', '#30d8c8', shade='#1a6a9a', hi='#d0fff4', shine=.35); f.coat('fire', '#ff9a1a', shade='#ff5a1a', hi='#fff0a0', glow=1, ao=0, crease=0, line=.3, shine=0); f.coat('core', '#fff6b0', shade='#ffe06a', glow=1, ao=0, line=0, shine=0); f.coat('fin', '#ffd21a', shade='#c8601a', hi='#fffac0', shine=.15)
    f.coat('block', '#4a3ae0', shade='#1e1478', hi='#b0a8ff', shine=.12); f.coat('gold', '#ffc62a', shade='#b8501c', shine=.5); f.coat('dial', '#fffbe8', shade='#c8a0d8', shine=.1, glow=.2); f.coat('hot', '#ff2a24', **HOT); f.coat('belt', '#8a4a2a', shade='#3e1a2a', hi='#e8a870', shine=.08)

    @f.under
    def pat(t):
        c = t.at('can'); y = t.P[:, 1]; a = np.arctan2(np.abs(t.P[:, 0]) - .125, t.P[:, 2]); t.fill(c * (y > .235) * (y < .355), '#fff0c8'); t.fill(c * t.edge(np.abs(y - .295 - .030 * np.sin(a * 4)) - .013), '#30d8c8'); f_ = t.at('fin'); t.fill(f_ * t.edge(np.abs(np.abs(t.P[:, 0]) - .262) - .012), '#ff3f9a')

    @f.over
    def ink(t):
        def smug(cv):                                                                                                             # the dial has a face
            for s in (-1, 1): cv.put(cv.mask(ellipse((s * 17, 10), 6.5, 9)), INK); cv.put(cv.mask(ellipse((s * 17 + 2, 13), 2.2, 2.8)), '#ffffff'); cv.brush([(s * 8, 24), (s * 18, 27), (s * 28, 21)], 4)
            cv.brush([(-20, -14), (-4, -24), (22, -12)], 4.5); [cv.brush([(np.sin(a) * 36, np.cos(a) * 36), (np.sin(a) * 43, np.cos(a) * 43)], 4, '#e0304a' if a > .9 else INK) for a in np.linspace(-2.1, 2.1, 9)]
        t.decal((0, .325, .1), (0, 0, 1), .125, smug, on='dial', depth=.03)

    def hum(p, t, u):
        j = np.sin(TAU * u * 12); bob(p, t, u, .010, 7); p.move('all', x=.0014 * j, y=.075); p.rot('needle', 0, 0, 40 * wave(u, 1) + 10 * wave(u, 5))
        for q, s in (('L', -1), ('R', 1)): k = .88 + .16 * wave(u, 5, .3 * s) + .08 * j * s; p.size('fire' + q, 1 + .10 * j * s, k, 1 + .10 * j * s); p.rot('can' + q, 0, 0, 1.2 * wave(u, 4, .5 * (s > 0))); p.rot('fin' + q, 0, 0, s * 5 * wave(u, 2))
    f.clip('idle', 2.0, loop=True, fn=hum); return f


@scene
def wings():
    """A glider sewn from the old stage curtain: gold cord, brass ribs, patches."""
    f = T('wings', 1.4, height=.95, pen=.0055, light=(-.4, .55, .73), tris=(300, 6000), open_=.6); f.bone('all', 'root', (0, .48, 0)); RIB = [(-.70, .86), (-.735, .56), (-.60, .30), (-.36, .13)]
    for s, q in ((-1, 'L'), (1, 'R')): f.bone('arm' + q, 'all', (s * .09, .60, 0)); f.bone('tip' + q, 'arm' + q, (s * .40, .72, -.02))
    B0 = np.array([(-.08, .62), (-.36, .745), (-.70, .86)]); edge = [(-.70, .86), (-.735, .56), (-.60, .30), (-.36, .13), (-.09, .20)]
    def cloth(u, v):                                                                                                              # noqa: E306  u along the spar and round the ribs, v from the shoulder outward
        k = u * 4; i = np.minimum(k.astype(int), 3); w = k - i; E = np.array(edge); q = E[i] * (1 - w)[:, None] + E[i + 1] * w[:, None]; sc = .16 * 4 * w * (1 - w); q = q + (V3(-.09, .62, 0)[:2] - q) * (sc * v)[:, None]; r = V3(-.09, .62, 0)[:2] + (q - V3(-.09, .62, 0)[:2]) * (.03 + .97 * v)[:, None]; return np.stack([r[:, 0], r[:, 1], .055 * np.sin(np.pi * w) * v - .06 * v * v], 1)
    WT = lambda V: (lambda h: {'tipL': h, 'armL': 1 - h})(ss(-.30, -.52, V[:, 0]))                                               # noqa: E731
    f.add('clothL', solid(sheet(cloth, 21, 8, .012, zones=('back', 'cloth'))), 'cloth', WT, wobble=lambda V: .5 * ss(-.3, -.7, V[:, 0]) + .4 * ss(.4, .15, V[:, 1]), dens=1.); K = lambda p: [(-.09, .62, .0), ((p[0] - .09) / 2, (p[1] + .62) / 2, .012 - .015), (p[0] * 1.01, p[1] + (p[1] - .62) * .01, -.058)]     # noqa: E731
    f.add('ribsL', merge(*[pipe(K(p), [.014, .011, .008], 6, 6) for p in edge[1:4]]), 'gold', WT, contact=.4); f.add('sparL', pipe([(-.06, .60, .0), (-.36, .745, -.005), (-.70, .86, -.06)], [.026, .021, .012], 8, 9), 'gold', WT, contact=.4); f.add('ballsL', same([globe((p[0] * 1.015, p[1], -.06), .021, 8, 6) for p in edge[:4]]), 'pearl', WT, contact=.3); f.mirror('clothL', 'ribsL', 'sparL', 'ballsL')
    f.add('plate', rounded((.200, .380, .070), .034, at=(0, .52, .0)), 'hide', 'all', contact=.5); f.add('bell', turned([(0, 0), (.060, 0), (.066, .014), (.045, .032), (0, .040)], 16, at=(0, .56, .034), **Z), 'gold', 'all', contact=.4); f.add('strapL', pipe([(-.06, .70, .01), (-.085, .73, -.07), (-.092, .58, -.135), (-.082, .40, -.11), (-.06, .34, -.01)], .021, 5, 11, flat=.42, up=(1, 0, 0)), 'hide', 'all', contact=.4); f.mirror('strapL')
    f.add('foot', turned([(0, 0), (.110, 0), (.112, .020), (.030, .050), (.022, .34), (0, .34)], 16), 'gold', 'all', contact=.3)
    f.coat('cloth', '#ff2f7a', shade='#8a0c5a', hi='#ffc0d8', dots=.8, scuff=0, grime=0); f.coat('back', '#22c8c8', shade='#1a4a9a', hi='#d0fff4', scuff=0, grime=0); f.coat('gold', '#ffcc2a', shade='#b8501c', hi='#fffac0', shine=.5, grime=0); f.coat('pearl', '#fffbe8', shade='#c8a0d8', shine=.6, grime=0); f.coat('hide', '#5a3ae0', shade='#22107a', hi='#c0b0ff', shine=.12)

    @f.under
    def pat(t):
        q = V3(np.abs(t.P[:, 0]) * 0 + 0, 0, 0) if False else None; x, y = np.abs(t.P[:, 0]) - .09, t.P[:, 1] - .62; r = np.hypot(x, y); a = np.arctan2(y, x); c = t.at('cloth'); t.fill(c * t.bands(a, .30, .42), '#ff7a2a'); t.fill(c * (r > .60) * (r < .625), '#ffe45a'); t.fill(c * (r > .30) * (r < .318), '#ffe45a'); b = t.at('back'); t.fill(b * t.bands(r, .14, .35), '#7ae8d8')

    @f.over
    def ink(t):
        for s in (-1, 1): t.decal((s * .50, .685, .03), (0, 0, 1), .115, lambda cv: (cv.shape([(-36, -32), (-38, 34), (34, 38), (40, -30)], '#ffd21a', 4), [cv.brush([(x, 40), (x + 2, 28)], 3) for x in (-24, -8, 8, 24)], [cv.brush([(x, -28), (x + 2, -42)], 3) for x in (-24, -8, 8, 24)]), on='cloth', depth=.12)
        t.decal((0, .56, .08), (0, 0, 1), .10, lambda cv: cv.shape([(0, 34, 1), (9, 10, 1), (34, 0, 1), (9, -10, 1), (0, -34, 1), (-9, -10, 1), (-34, 0, 1), (-9, 10, 1)], '#ff2f7a', 5), on='bell', depth=.05)

    def breathe(p, t, u):
        w = wave(u, 1); bob(p, t, u, .012, 3)
        for q, s in (('L', -1), ('R', 1)): p.rot('arm' + q, 0, s * (10 + 12 * w), s * (4 + 9 * w)); p.rot('tip' + q, 0, s * (8 + 14 * wave(u, 1, -.12)), s * 11 * wave(u, 1, -.12))
    f.clip('idle', 2.8, loop=True, fn=breathe); return f


@scene
def builder():
    """A gauntlet that throws up walls: a panel of light hovers over the palm."""
    f = T('builder', .42, pen=.0028, light=(-.35, .6, .72)); f.bone('all', 'root', (0, .02, 0)); f.bone('wall', 'all', (0, .335, .055)); f.bone('thumb', 'all', (.045, .165, .01)); f.bone('disk', 'all', (0, .145, .046)); FX = [(-.052, .236, -10), (-.018, .256, -2), (.018, .250, 6), (.050, .226, 16)]
    for k, (x, y, d) in enumerate(FX): f.bone('f%d' % k, 'all', (x * .82, .175, 0))
    f.add('cuff', turned([(0, .0), (.066, .0), (.072, .014), (.066, .030), (.056, .075), (.058, .088), (.050, .096), (0, .098)], 18, scale=(1, 1, .86), zones=['trim', 'trim', 'trim', 'shell', 'trim', 'trim', 'trim']), 'shell', 'all', contact=.4)
    M = Sculpt(res=.0036, zone='shell', bone='all'); M.add(box((0, .140, 0), (.052, .046, .026), .016)); f.sculpt('palm', M, tris=360, weights='all')
    f.add('disk', turned([(0, 0), (.034, 0), (.038, .008), (.030, .016), (.026, .010), (0, .012)], 16, at=(0, .145, .026), zones=['trim'] * 4 + ['glow'], **Z), 'glow', 'disk', contact=.3)
    for k, (x, y, d) in enumerate(FX):
        a, b = V3(x * .82, .178, 0), V3(x * 1.15, y, .020); f.add('fa%d' % k, merge(turned([(0, 0), (.015, .003), (.017, .016), (.015, .034), (0, .038)], 8).at(a, R=look(b - a)), turned([(0, 0), (.0145, .003), (.016, .012), (.011, .034), (0, .040)], 8).at(a + (b - a) * .52, R=look(b - a + V3(0, 0, .02))).zoned('trim')), 'shell', 'f%d' % k, contact=.4, dens=.9)
    f.add('thumb', merge(turned([(0, 0), (.017, .003), (.018, .018), (.015, .034), (0, .038)], 8).at((.046, .118, .012), R=look(V3(.7, .7, .35))), turned([(0, 0), (.0155, .003), (.0165, .012), (.011, .034), (0, .040)], 8).at((.072, .145, .026), R=look(V3(.35, .9, .35))).zoned('trim')), 'shell', 'thumb', contact=.4)
    f.add('wall', merge(plate([(-.105, -.062), (-.112, -.054), (-.112, .054), (-.105, .062), (.105, .062), (.112, .054), (.112, -.054), (.105, -.062)], .012, .004)).at((0, .335, .055)), 'light', 'wall', contact=0, line=.6, wobble=0); f.add('studs', same([globe((x, .335 + y, .055), .010, 7, 5) for x in (-.112, .112) for y in (-.062, .062)]), 'trim', 'wall', contact=0, line=.5); f.add('wire', pipe([(-.040, .055, .044), (-.078, .100, .050), (-.036, .148, .040)], .0065, 5, 8, cap='flat'), 'hot2', 'all', contact=.3)
    f.coat('shell', '#5a3ae0', shade='#22107a', hi='#c8b8ff', shine=.2); f.coat('trim', '#ffd21a', shade='#c8601a', hi='#fffac0', shine=.35); f.coat('glow', '#6affff', shade='#22b8f0', hi='#ffffff', glow=1, ao=0, crease=0, shine=0); f.coat('light', '#3ae0ff', shade='#2a9af0', hi='#e8ffff', glow=.95, ao=0, crease=0, grime=0, scuff=0, shine=0, solid=0, dots=.3); f.coat('hot2', '#ff3f9a', shade='#8a1070', shine=.3)

    @f.under
    def pat(t): m = t.at('light'); x, y = t.P[:, 0], t.P[:, 1] - .335; r = np.mod(np.floor((y + .062) / .0413), 2); t.fill(m * ((np.abs(np.mod(y + .062, .0413) - .0206) > .0180) | (np.abs(np.mod(x + r * .028, .056) - .028) > .0255)), '#f0ffff')

    def hum(p, t, u): bob(p, t, u, .008, 12); k = key(u, (0, 1), (.12, .12, 'in'), (.20, .12), (.34, 1.12, 'back'), (.42, 1), (1, 1)); p.size('wall', k, max(.10, key(u, (0, 1), (.12, .06, 'in'), (.24, .06), (.40, 1.1, 'back'), (.5, 1), (1, 1))), 1); p.move('wall', y=.006 * wave(u, 2)); p.rot('disk', 0, 0, 360 * u); [p.rot('f%d' % q, -10 - 16 * bump(u, .10 + .02 * q, .36) + 5 * wave(u, 1, .1 * q)) for q in range(4)]; p.rot('thumb', 0, 0, 10 * bump(u, .1, .36))       # noqa: E704
    f.clip('idle', 3.0, loop=True, fn=hum); return f


# ================================================================================================ courses
@scene
def ring_():
    """The hoop to fly through: opening 2.6 m. Dark bulbs; `hit` lets them jump up one after the other, `lit` keeps them on."""
    N, R = 14, 1.40; f = T('ring', 2.6, 'hit lit', pen=.010, height=1.4, light=(-.4, .6, .69), outline=1.3, open_=.6, tris=(300, 6000)); f.bone('all', 'root', (0, 0, 0)); A = [k / N * TAU for k in range(N)]
    for k, a in enumerate(A): f.bone('b%d' % k, 'all', (np.sin(a) * R, np.cos(a) * R, 0))
    tz = lambda m: m.at(deg=(90, 0, 0))                                                                                           # noqa: E731
    arc = lambda r, th, k, n, sq=1.: same([pipe([(np.sin(b) * r, np.cos(b) * r, 0) for b in np.linspace(a - .004, a + TAU / 7 + .005, 5)], th, k, n, cap='flat', up=(0, 0, 1), flat=sq) for a in A[::2]])       # noqa: E731
    f.add('hoop', arc(R, .072, 7, 7), 'hoop', 'all', dens=.9, contact=.5); f.add('wireF', arc(R + .13, .020, 4, 7), 'gold', 'all', line=.7, contact=.3)
    f.add('ties', same([pipe([(np.sin(a + .11) * (R + .05), np.cos(a + .11) * (R + .05), 0), (np.sin(a + .224) * (R + .13), np.cos(a + .224) * (R + .13), 0), (np.sin(a + .338) * (R + .05), np.cos(a + .338) * (R + .05), 0)], .014, 4, 4, cap='flat', smooth=False) for a in A]), 'gold', 'all', line=.5, contact=.3)
    f.add('sock', same([turned([(0, -.105), (.060, -.105), (.066, 0), (.060, .105), (0, .105)], 9, **Z).at((np.sin(a) * R, np.cos(a) * R, 0)) for a in A]), 'gold', 'all', contact=.3, line=.8)
    W = lambda V: {'b%d' % k: (np.argmin(np.stack([np.hypot(V[:, 0] - np.sin(a) * R, V[:, 1] - np.cos(a) * R) for a in A]), 0) == k) * 1. for k in range(N)}                                       # noqa: E731
    f.add('bulb', same([globe((np.sin(a) * R, np.cos(a) * R, 0), (.078, .078, .165), 10, 8) for a in A]), 'bulb', W, contact=0, line=.7)
    f.add('ray', same([merge(*[horn((np.sin(a) * R + np.sin(b) * .02, np.cos(a) * R + np.cos(b) * .02, 0), (np.sin(a) * R + np.sin(b) * .062, np.cos(a) * R + np.cos(b) * .062, 0), .030, (0, 0, 0), 4, 2) for b in np.arange(6) / 6 * TAU + a]) for a in A]), 'ray', W, contact=0, line=.4)
    f.coat('hoop', '#ff3f9a', shade='#7a1080', hi='#ffd0e8', shine=.1, grime=.1, glow=.25, dots=.6); f.coat('gold', '#ffcc2a', shade='#d8701c', hi='#fffac0', shine=.35, dots=.5, glow=.3); f.coat('bulb', '#8affc8', shade='#30c8a0', hi='#ffffff', glow=.75, ao=0, crease=0, shine=.3, grime=0); f.coat('ray', '#fff6a0', shade='#ffd83a', hi='#ffffff', glow=1, ao=0, crease=0, line=.3, shine=0, grime=0)

    @f.under
    def pat(t): m = t.at('hoop'); a = np.arctan2(t.P[:, 0], t.P[:, 1]); t.fill(m * (np.mod(a * N / TAU + .5 + .25 * np.sign(t.P[:, 2]) * 0 + (np.hypot(t.P[:, 0], t.P[:, 1]) - R) * 1.6, 1) < .5), '#fff0e0')

    def lamps(p, u, on):
        for k in range(N): q = on(k); p.size('b%d' % k, .92 + .50 * q + .10 * q * wave(u, 4, k * .5), .92 + .50 * q + .10 * q * wave(u, 4, k * .5), .80 + .40 * q)
    f.clip('idle', 2.4, loop=True, fn=lambda p, t, u: (lamps(p, u, lambda k: .22 * max(0, wave(u, 1, -k / N * 2)) ** 3), p.rot('all', 0, 3 * wave(u, 1), 0), p.move('all', y=.03 * wave(u, 1, .3))))
    f.clip('hit', .7, fn=lambda p, t, u: (lamps(p, 0, lambda k: key(t, (0, 0), (.02 + .022 * k, 0), (.12 + .022 * k, 1.9, 'out'), (.30 + .022 * k, 1, 'ease'))), p.squash('all', 1), p.size('all', *(1 + V3(1, 1, 0) * key(t, (0, 0), (.10, .10, 'out'), (.30, -.03), (.5, 0)))), p.rot('all', 0, 0, 360 / N * ramp(t, 0, .6) * 2)), events=[(.02, 'open')])
    f.clip('lit', 1.6, loop=True, fn=lambda p, t, u: (lamps(p, u, lambda k: 1.), p.rot('all', 0, 0, 360 / N * 1 * u * 0)))
    return f


IT['ring'] = IT.pop('ring_')


@scene
def balloon():
    """Red, round and worried. pop: swells, bursts into rags."""
    f = T('balloon', .78, 'pop', pen=.0052, height=.4, light=(-.4, .65, .65), outline=.9); f.bone('all', 'root', (0, -.42, 0)); f.bone('skin', 'all', (0, 0, 0)); f.bone('knot', 'all', (0, -.40, 0)); f.bone('s0', 'knot', (0, -.42, 0)); f.bone('s1', 's0', (0, -.62, 0)); f.bone('rags', 'all', (0, 0, 0)); RG = [(np.sin(a) * np.cos(b), np.sin(b), np.cos(a) * np.cos(b)) for a, b in [(k * 2.4, np.arcsin(-.85 + 1.7 * (k + .5) / 12)) for k in range(12)]]
    for k, d in enumerate(RG): f.bone('r%d' % k, 'rags', V3(*d) * .20)
    prof = [(0, -.385), (.030, -.380), (.075, -.340), (.170, -.230), (.255, -.090), (.300, .060), (.296, .190), (.240, .300), (.140, .370), (.060, .392), (0, .396)]; f.add('ball', turned(prof, 26, edge=99), 'red', 'skin', contact=0, dens=1.1); f.add('knot', merge(turned([(0, -.425), (.040, -.430), (.046, -.418), (.018, -.392), (.016, -.375), (0, -.375)], 9)), 'red', 'knot', contact=.3)
    f.add('string', pipe([(0, -.42, 0), (.03, -.52, .01), (-.025, -.64, 0), (.02, -.78, .01), (0, -.90, 0)], .0065, 5, 14), 'cord', Chain(['knot', 's0', 's1'], (0, -.92, 0)), contact=0, line=.6); f.add('rag', same([plate([(-.070, -.05), (-.02, -.09), (.05, -.055), (.085, .02), (.02, .085), (-.055, .05)], .010, .003).at(V3(*d) * .20, R=look(V3(*d)) @ rot((90, 0, 0))) for d in RG]), 'red2', lambda V: {'r%d' % k: (np.argmin(np.stack([np.linalg.norm(V - V3(*d) * .20, axis=1) for d in RG]), 0) == k) * 1. for k in range(12)}, contact=0)
    f.coat('red', '#ff2a24', **{**HOT, 'solid': .35, 'glow': .55, 'shine': .5}); f.coat('red2', '#ff2a24', **HOT); f.coat('cord', '#fff0d0', shade='#b08aa0')

    @f.over
    def ink(t):
        def face(cv):
            for s in (-1, 1): cv.shape(ellipse((s * 17, 8), 10, 15), '#fffbe8', 3); cv.put(cv.mask(ellipse((s * 15, 4), 4.6, 6.5)), INK); cv.put(cv.mask(ellipse((s * 15 + 1.5, 7), 1.7, 2.2)), '#ffffff'); cv.brush([(s * 10, 31), (s * 19, 30), (s * 30, 22)], 4)
            cv.brush([(-14, -22), (-7, -17), (0, -22), (7, -17), (14, -22)], 3.6)
        t.decal((0, .06, .3), (0, 0, 1), .56, face, on='red', depth=.2); t.stroke([(-.15, .30, .15), (-.215, .20, .16), (-.235, .10, .15)], .020, '#ffd0c0', on='red', depth=.12)

    def sway(p, t, u): p.size('rags', .01); p.rot('all', 4 * wave(u, 1, .25), 0, 7 * wave(u, 1)); p.move('all', y=.03 * wave(u, 2, .1)); p.squash('skin', 1 + .012 * wave(u, 2)); p.rot('s0', 0, 0, -12 * wave(u, 1, -.12)); p.rot('s1', 0, 0, -18 * wave(u, 1, -.24))       # noqa: E704

    def pop(p, t, u):
        g = key(t, (0, 1), (.10, 1.32, 'out')); on = t < .11; p.size('skin', *((V3(g, 2 - g if False else g * .96, g)) if on else V3(.01, .01, .01))); p.size('rags', .01 if on else 1.); p.rot('knot', 0, 0, 200 * ramp(t, .1, .6)); p.move('knot', y=-.10 - .9 * max(0, t - .1) ** 1.5 if not on else 0)
        for k, d in enumerate(RG): v = V3(*d); s = max(0, t - .10); p.move('r%d' % k, *(v * (.24 * (1 - np.exp(-s * 9)) * 2.1) + V3(0, -1.5 * s * s, 0))); p.rot('r%d' % k, 500 * s * (1 if k % 2 else -1), 300 * s, 0); p.size('r%d' % k, max(.02, 1.25 * (1 - ramp(t, .30, .60))))
        p.size('s0', max(.02, 1 - ramp(t, .4, .6)) if not on else 1)
    f.clip('idle', 3.0, loop=True, fn=sway); f.clip('pop', .6, fn=pop, events=[(.10, 'open')]); f.point('knot', 'knot', (0, 0, 0)); return f


# ================================================================================================ hail room
@scene
def hailgun():
    """A snow cannon that hates picnics: barrel = head, nozzles = teeth, hopper of ice for a hat. Muzzle 1.2 m up."""
    f = T('hailgun', 2.2, 'spit', tex=2048, pen=.0085, height=2.0, outline=1.2, open_=.5, tris=(300, 12000), light=(-.42, .62, .66)); f.bone('base', 'root', (0, 0, 0)); f.bone('head', 'base', (0, 1.20, -.10)); f.bone('mouth', 'head', (0, 1.20, .40)); f.bone('jaw', 'mouth', (0, 1.05, .40)); f.bone('fan', 'head', (0, 1.20, .02)); f.bone('hat', 'head', (0, 1.66, -.44)); f.bone('ice', 'mouth', (0, 1.20, .34)); Y = 1.20
    for s, q in ((-1, 'L'), (1, 'R')): f.bone('brow' + q, 'head', (s * .24, 1.98, .28)); f.bone('wheel' + q, 'root', (s * .50, .30, -.20))
    f.add('barrel', turned([(0, -.62), (.24, -.62), (.36, -.58), (.46, -.46), (.50, -.28), (.50, .06), (.54, .10), (.54, .20), (.50, .24), (.54, .40), (.60, .48), (.60, .53), (.54, .54), (.48, .46), (.44, .20), (0, .14)], 28, at=(0, Y, -.08), zones=['shell'] * 5 + ['trim'] * 3 + ['shell'] + ['lip'] * 4 + ['throat'] * 2, **Z), 'shell', lambda V: (lambda w: dict(mouth=w, head=1 - w))(ss(.18, .34, V[:, 2])), contact=.4)
    f.add('fan', merge(*[plate([(.03, -.02), (.12, -.07), (.36, -.13), (.42, -.02), (.38, .08), (.12, .05)], .02, .006).at(deg=(24, 0, 0)).at(deg=(0, 0, d)).at((0, Y, .13)) for d in range(0, 360, 60)], globe((0, Y, .16), (.085, .085, .10), 12, 7)), 'steel', 'fan', contact=.2, line=.8)
    TA = lambda a, r=.505, z=.44: (np.sin(a) * r, Y + np.cos(a) * r, z)                                                           # noqa: E731
    f.add('teethU', [horn(TA(a), (np.sin(a) * (.505 - L), Y + np.cos(a) * (.505 - L), .52), .062, (0, 0, .03), 6, 4, .75) for a, L in zip(np.linspace(-1.15, 1.15, 7), (.15, .20, .16, .26, .16, .22, .15))], 'icicle', 'mouth', contact=.3, line=.8); f.add('teethD', [horn(TA(np.pi + a), (np.sin(np.pi + a) * (.505 - L), Y + np.cos(np.pi + a) * (.505 - L), .52), .060, (0, 0, .03), 6, 4, .75) for a, L in zip(np.linspace(-1.0, 1.0, 6), (.14, .20, .15, .17, .22, .14))], 'icicle', 'mouth', contact=.3, line=.8)
    f.add('beard', [horn((np.sin(a) * .58, Y - np.cos(a) * .58, .42), (np.sin(a) * .58, Y - np.cos(a) * .58 - L, .43), .05, (0, 0, .01), 6, 4) for a, L in zip(np.linspace(-.9, .9, 7), (.12, .22, .16, .30, .20, .24, .12))], 'icicle', 'mouth', contact=.4, line=.8); f.add('ball', lumpy(globe((0, Y, .30), .20, 14, 10)), 'snow', 'ice', contact=0)
    f.eye('eyeL', (-.235, 1.885, .20), .185, 'head', deg=(4, -4, 0), flat=.85, iris='#3ae8ff', pupil=.26, irisr=.56, white='#f8fdff', lid='#3a4ae0', lidopen=44, lidtilt=-20, glow=.7, veins=6, n=16); clean(f, 'eyeL'); f.add('browL', pipe([(-.46, 2.09, .27), (-.27, 2.08, .37), (-.05, 1.92, .39)], [.030, .058, .046], 8, 8, flat=.8), 'snow', 'browL', contact=.4); f.mirror('browL')
    f.add('hopper', turned([(0, 1.62), (.16, 1.62), (.18, 1.70), (.34, 1.98), (.37, 2.00), (.36, 2.04), (.30, 2.03), (.28, 1.98), (0, 1.94)], 18, at=(0, 0, -.44)), 'trim', 'hat', contact=.4); f.add('heap', lumpy(turned([(0, 1.96), (.30, 1.96), (.27, 2.06), (.16, 2.16), (0, 2.20)], 16, at=(0, 0, -.44), edge=99)), 'snow', 'hat', contact=.3)
    f.add('neck', turned([(0, .34), (.20, .34), (.16, .44), (.14, .62), (.22, .72), (0, .74)], 14, at=(0, 0, -.12)), 'steel', 'base', contact=.4); f.add('forkL', pipe([(-.16, .55, -.12), (-.52, .66, -.12), (-.56, .95, -.10), (-.55, 1.20, -.10)], [.06, .055, .05, .055], 8, 10, flat=.7), 'trim', 'base', contact=.4); f.add('boltL', turned([(0, 0), (.09, 0), (.09, .04), (.05, .06), (0, .06)], 10, at=(-.56, 1.20, -.10), axis=(-1, 0, 0)), 'steel', 'base', contact=.4)
    f.add('bed', rounded((.74, .16, 1.10), .05, at=(0, .32, -.10)), 'shell', 'base', contact=.4); f.add('ski', merge(pipe([(-.26, .30, .30), (-.26, .16, .36), (-.26, .07, .38)], .035, 6, 4), pipe([(-.26, .05, -.02), (-.26, .045, .50), (-.26, .10, .68), (-.26, .24, .76)], [.05, .055, .05, .04], 7, 9, flat=1.9, up=(0, 1, 0))), 'lip', 'base', contact=.4); f._copy(f.get('ski'), 'skiR', lambda m: m.flip(), True)
    f.add('wheelL', turned([(0, -.07), (.10, -.08), (.12, -.05), (.21, -.05), (.28, -.07), (.30, -.04), (.30, .04), (.28, .07), (.21, .05), (.12, .05), (.10, .08), (0, .07)], 20, at=(-.50, .30, -.20), axis=(1, 0, 0), zones=['steel'] * 2 + ['trim'] + ['tire'] * 5 + ['trim'] + ['steel'] * 2), 'tire', 'wheelL', contact=.4); f.mirror('forkL', 'boltL', 'wheelL'); f.add('hose', pipe([(.10, 1.66, -.42), (.36, 1.50, -.72), (.40, .90, -.82), (.16, .46, -.66)], .05, 8, 15, shape=None), 'lip', lambda V: (lambda w: dict(head=w, base=1 - w))(ss(.6, 1.4, V[:, 1])), contact=.4)
    f.coat('shell', '#3a4ae0', shade='#141a78', hi='#b0c0ff', shine=.12); f.coat('trim', '#ff7a2a', shade='#a02a30', hi='#ffd8a0', shine=.15); f.coat('lip', '#ff4f7a', shade='#8a1060', hi='#ffd0d8', shine=.2); f.coat('throat', '#3a1460', shade='#160630', light=0, crease=0, grime=0); f.coat('steel', '#c8d4ec', shade='#545c94', shine=.5); f.coat('icicle', '#b8f6ff', shade='#4aa0e8', hi='#ffffff', shine=.8, glow=.25, grime=0, scuff=0); f.coat('snow', '#ffffff', shade='#9ab8f0', hi='#ffffff', grime=0, scuff=0, shine=.05); f.coat('tire', '#3a2a6a', shade='#180c3a', hi='#8a7ad8')

    @f.under
    def pat(t):
        P = t.P; m = t.at('barrel') * t.at('shell'); a = np.arctan2(P[:, 0], P[:, 1] - Y); t.fill(m * t.bands(P[:, 2] + .10 * np.abs(np.mod(a * 8 / TAU, 1) - .5), .16, .30), '#5a7aff'); b = t.at('bed'); t.fill(b * (np.abs(P[:, 1] - .32) < .035) * (np.mod((P[:, 2] + P[:, 0]) / .12, 1) < .5), '#ffd21a')

    @f.over
    def ink(t):
        for s in (-1, 1):
            t.decal((s * .52, 1.24, -.36), (s, 0, 0), .36, lambda cv: [(cv.brush([(0, 0), (np.cos(k * TAU / 6) * 40, np.sin(k * TAU / 6) * 40)], 6, '#ffffff'), cv.brush([(np.cos(k * TAU / 6 + .35) * 34, np.sin(k * TAU / 6 + .35) * 34), (np.cos(k * TAU / 6) * 20, np.sin(k * TAU / 6) * 20), (np.cos(k * TAU / 6 - .35) * 34, np.sin(k * TAU / 6 - .35) * 34)], 5, '#ffffff')) for k in range(6)], on='shell', depth=.2)

    def base(p, u, k=0.): p.rot('fan', 0, 0, 360 * 3 * u); p.squash('mouth', 1); [p.rot('brow' + q, 0, 0, s * -5 * (1 + k)) for q, s in (('L', -1), ('R', 1))]; p.size('ice', .01)       # noqa: E704

    def idle(p, t, u): base(p, u); p.rot('head', 2 * wave(u, 1), 5 * wave(u, 1, .2), 0); p.move('head', x=.006 * np.sin(TAU * u * 24)); p.rot('hat', 0, 0, 3 * wave(u, 2)); p.size('mouth', 1 + .03 * wave(u, 1), 1 + .05 * wave(u, 1), 1); [p.rot('lid' + q, 70 * bump(u, .6, .66)) for q in 'LR']      # noqa: E704

    def spit(p, t, u):
        a = key(t, (0, 0), (.34, 1, 'ease'), (.42, 1), (.50, 0, 'in')); b = key(t, (.42, 0), (.50, 1, 'out'), (1.0, 0)); base(p, u); p.rot('head', -12 * a + 9 * b); p.move('head', z=-.12 * a + .05 * bump(t, .42, .6) - .16 * bump(t, .5, .9)); p.size('head', 1 + .06 * a, 1 + .06 * a, 1 - .10 * a + .10 * b); p.size('mouth', 1 - .20 * a + .22 * b, 1 - .24 * a + .24 * b, 1 + .2 * b); p.rot('hat', -14 * b); p.move('hat', y=-.08 * a + .10 * b); p.size('ice', max(.01, a * .95) if t < .46 else .01); p.move('ice', z=.10 * a); [p.size('eye' + q, 1 + .22 * a) for q in 'LR']; [p.rot('lid' + q, 26 * a - 26 * b) for q in 'LR']; [(p.rot('brow' + q, 0, 0, s * (-5 - 16 * a + 18 * b)), p.move('brow' + q, y=.06 * b - .03 * a)) for q, s in (('L', -1), ('R', 1))]; p.move('base', z=-.05 * b)
    f.clip('idle', 2.4, loop=True, fn=idle); f.clip('spit', 1.0, fn=spit, events=[(.46, 'fire')]); f.point('mouth', 'mouth', (0, 0, .16)); return f


def lumpy(m, k=.14, freq=7.): c = m.V.mean(0); from foekit_paint import noise; return m.warp(lambda P: c + (P - c) * (1 + k * (noise(P, freq, 2, 3) - .5))[:, None])       # noqa: E702,E704


@scene
def loudspeaker():
    """The good one, the one to guard: round cheeks, big eyes, sings with its whole chest. Antenna on top sends the song up."""
    f = T('loudspeaker', 1.8, 'play hurt', tex=2048, pen=.0075, height=1.95, outline=1.2, open_=.55, tris=(300, 11000), light=(-.42, .66, .62)); f.bone('cab', 'root', (0, 0, 0)); f.bone('head', 'cab', (0, .98, 0)); f.bone('mouth', 'cab', (0, .52, .32)); f.bone('cone', 'mouth', (0, .52, .26)); f.bone('ant', 'head', (0, 1.52, -.05)); f.bone('ant1', 'ant', (0, 1.72, -.05)); FZ = .335
    for s, q in ((-1, 'L'), (1, 'R')): f.bone('brow' + q, 'head', (s * .23, 1.42, .33)); f.bone('hand' + q, 'cab', (s * .50, .78, .0)); f.bone('foot' + q, 'root', (s * .26, .05, .12)); f.bone('w' + q, 'ant1', (s * .12, 1.80, -.05))
    M = Sculpt(res=.013, zone='box', bone='cab'); M.add(box((0, .52, 0), (.44, .42, .32), .09)).add(box((0, 1.22, 0), (.40, .30, .28), .11), .02, 'box2', 'head'); f.sculpt('box', M, tris=1500, weights=Soft(.08))
    f.add('rim', ring((0, .52, FZ - .01), .335, .045, 30, 8, (90, 0, 0)), 'gold', 'mouth', contact=0); f.add('hole', turned([(0, -.030), (.320, -.030), (.320, .012), (.22, -.004), (.11, -.012), (0, -.012)], 28, at=(0, .52, FZ), edge=99, **Z), 'cone', 'mouth', contact=0, line=.4); f.add('dust', turned([(0, -.03), (.125, -.03), (.120, .02), (.085, .055), (.040, .070), (0, .074)], 18, at=(0, .50, FZ), edge=99, **Z), 'tongue', 'cone', contact=.2)
    f.add('tooth', rounded((.20, .09, .035), .02, at=(0, .795, FZ + .012)), 'pearl', 'mouth', contact=.2, line=.8); f.eye('eyeL', (-.185, 1.235, .255), .155, 'head', deg=(-3, -6, 0), flat=.72, iris='#8a4ae8', pupil=.62, irisr=.72, white='#fffdf4', lid='#ff9a3a', lidopen=64, lidtilt=8, glow=.5, n=16); clean(f, 'eyeL')
    f.add('browL', pipe([(-.33, 1.43, .27), (-.22, 1.475, .31), (-.10, 1.455, .30)], [.016, .028, .020], 7, 7), 'dark', 'browL', contact=.4); f.add('knobL', turned([(0, 0), (.060, 0), (.064, .035), (.050, .05), (0, .052)], 14, at=(-.40, 1.10, .0), axis=(-1, 0, 0), shape=lambda a, y: 1 + .07 * np.cos(a * 7)), 'gold', 'head', contact=.4)
    f.add('handL', merge(pipe([(-.43, .80, .02), (-.54, .74, .06), (-.58, .62, .12)], .042, 7, 7), globe((-.585, .57, .14), (.075, .085, .075), 10, 7)), 'glove', 'handL', contact=.4); f.add('footL', merge(globe((-.24, .07, .14), (.15, .085, .21), 12, 7)).warp(lambda P: P * V3(1, 1, 1) + V3(0, 1, 0) * np.maximum(0, .004 - P[:, 1])[:, None]), 'glove', 'footL', contact=.4); f.mirror('browL', 'knobL', 'handL', 'footL')
    f.add('mast', pipe([(0, 1.49, -.05), (0, 1.66, -.05), (0, 1.86, -.05)], [.026, .018, .014], 7, 5), 'gold', Chain(['ant', 'ant1'], (0, 1.9, -.05)), contact=.4); f.add('tip', globe((0, 1.89, -.05), .050, 10, 7), 'glow', 'ant1', contact=0); f.add('waveL', merge(*[pipe([(-np.sin(a) * r, 1.89 + np.cos(a) * r, -.05) for a in np.linspace(.9, 2.2, 6)], .016, 5, 6) for r in (.10, .17)]), 'glow', 'wL', contact=0, line=.6); f.mirror('waveL')
    f.add('plug', merge(rounded((.30, .20, .05), .02, at=(0, .55, -.33)), pipe([(.05, .50, -.34), (.06, .24, -.42), (.20, .035, -.46), (.42, .03, -.40)], .024, 6, 12)), 'dark', 'cab', contact=.4)
    f.coat('box', '#25c8bc', shade='#1a4f96', hi='#d0fff4', shine=.08); f.coat('box2', '#ff9a3a', shade='#b03a3a', hi='#ffe8b0', shine=.08); f.coat('gold', '#ffd23a', shade='#b8501c', hi='#fffac0', shine=.35); f.coat('cone', '#6a2a9a', shade='#2a0c50', light=0, crease=0, grime=0); f.coat('tongue', '#ff5f8c', shade='#a01e58', hi='#ffd0dc', shine=.25, grime=0); f.coat('pearl', '#fffdf4', shade='#c8a8d8', shine=.3, grime=0); f.coat('dark', '#3a2070', shade='#180a3a', hi='#8a7ad8'); f.coat('glove', '#fff6e4', shade='#a88ac0', hi='#ffffff'); f.coat('glow', '#fff27a', shade='#ffc83a', glow=1, ao=0, crease=0, line=.5, shine=0, grime=0)

    @f.under
    def pat(t):
        P = t.P; r = np.hypot(P[:, 0], P[:, 1] - .52); b = t.at('box') * t.at('box'); t.fill(t.at('box') * (P[:, 1] < .94) * (P[:, 1] > .13) * (P[:, 2] > .25) * (np.abs(P[:, 0]) < .39), '#1fa8b0'); t.fill(t.at('hole') * t.bands(r, .070, .34), '#a04ad8'); t.fill(t.at('box') * (np.abs(np.abs(P[:, 0]) - .30) < .02) * (P[:, 2] < .2), '#fff0c0')

    @f.over
    def ink(t):
        for s in (-1, 1):
            t.decal((s * .305, 1.075, .28), (0, 0, 1), .13, lambda cv: cv.put(cv.mask(ellipse((0, 0), 40, 26)), '#ff5f6a'), on='box2', depth=.1); [t.stroke([(s * (.27 + .035 * k), 1.055, .30), (s * (.285 + .035 * k), 1.095, .30)], .006, '#8a1c3a', on='box2', depth=.08) for k in range(3)]
            t.decal((s * .44, .52, 0), (s, 0, 0), .34, lambda cv: (cv.put(cv.mask(ellipse((-14, -26), 12, 9, -18)), '#fff0c0'), cv.brush([(-3, -24), (-3, 28), (22, 18), (22, 4)], 7, '#fff0c0')), on='box', depth=.1)

    def common(p, u): [p.size('w' + q, .7 + .0 * u) for q in 'LR']                                                                # noqa: E704

    def idle(p, t, u): b = wave(u, 1); p.squash('cab', 1 + .012 * b); p.rot('head', 0, 5 * wave(u, 1, .1), 2 * b); p.size('mouth', .80, .62 + .03 * b, 1); [p.size('w' + q, .55 + .1 * wave(u, 2)) for q in 'LR']; [p.rot('lid' + q, 78 * bump(u, .5, .56)) for q in 'LR']; [p.rot('hand' + q, 6 * b) for q in 'LR']; p.rot('ant1', 0, 0, 5 * wave(u, 1, -.1))      # noqa: E704

    def play(p, t, u):
        K = np.exp(-np.mod(u * 4, 1) * 3.2) * (1 - np.exp(-np.mod(u * 4, 1) * 50)); w = wave(u, 1); p.squash('cab', 1 - .07 * K + .02).rot('cab', 0, 0, 4 * w); p.rot('head', -6 * K, 8 * w, -7 * w); p.size('mouth', 1 + .10 * K, 1 + .12 * K); p.size('cone', 1 + .25 * K); p.move('cone', z=.08 * K); p.rot('ant', 0, 0, 10 * wave(u, 2)); p.rot('ant1', 0, 0, 12 * wave(u, 2, -.1))
        for q, s in (('L', -1), ('R', 1)): g = np.mod(u * 4 + .25 * (s > 0) * 0, 1); p.size('w' + q, .6 + .9 * g ** .6 * (1 - .9 * ramp(g, .75, 1.))); p.rot('hand' + q, -30 - 30 * abs(wave(u, 2)), 0, s * (20 + 26 * wave(u, 2, .25 * (s > 0)))); p.move('foot' + q, y=.07 * max(0, wave(u, 2, .25 if s > 0 else -.25))); p.move('brow' + q, y=.03 * K); p.rot('lid' + q, -8)

    def hurt(p, t, u): h = key(u, (0, 0), (.25, 1, 'out'), (1, 0, 'ease')); p.squash('cab', 1 - .10 * h).rot('cab', -7 * h, 0, 6 * h); p.rot('head', -8 * h, 0, -10 * h); p.size('mouth', .80 + .05 * h, .62 + .40 * h, 1); [p.rot('lid' + q, 78 * h) for q in 'LR']; [p.size('w' + q, .55) for q in 'LR']; [(p.rot('hand' + q, -70 * h), p.rot('brow' + q, 0, 0, s * 26 * h), p.move('brow' + q, y=.03 * h)) for q, s in (('L', -1), ('R', 1))]       # noqa: E704
    f.clip('idle', 2.6, loop=True, fn=idle); f.clip('play', BAR, loop=True, fn=play); f.clip('hurt', .3, fn=hurt); f.point('mouth', 'mouth', (0, 0, .1)); f.point('tip', 'ant1', (0, 1.95, -.05), model=True); return f


BAR = 60. / 128 * 4


# ================================================================================================ the plug and where it goes
@scene
def jackplug():
    """Big as a forearm, held like a torch: +Z is the tip. Origin = middle of the grip."""
    f = Prop('jackplug', 'JACK PLUG', kind='hand', floor=F4, size=.44, height=.12, pen=.0024, light=(-.3, .7, -.65), tris=(300, 3500), show=None); f.bone('root', None, (0, 0, 0)); f.bone('tail', 'root', (0, 0, -.115)); f.bone('tail1', 'tail', (0, -.02, -.18))
    f.add('grip', turned([(0, -.112), (.030, -.110), (.037, -.095), (.037, -.075), (.030, -.066), (.030, .060), (.037, .068), (.037, .090), (.030, .100), (.020, .106), (0, .106)], 18, zones=['gold'] * 4 + ['grip'] + ['gold'] * 5, **Z), 'grip', 'root'); f.add('ribs', same([ring((0, 0, z), .0305, .0045, 18, 5, (90, 0, 0)) for z in (-.045, -.022, .001, .024, .047)]), 'glow', 'root', contact=.2, line=.5)
    f.add('shaft', turned([(0, .100), (.017, .102), (.017, .172), (.0175, .173), (.0175, .180), (.017, .181), (.017, .206), (.0175, .207), (.0175, .214), (.017, .215), (.0165, .228), (.0205, .246), (.0190, .262), (.010, .282), (0, .288)], 14, zones=['steel'] * 2 + ['ring'] * 3 + ['steel'] + ['ring'] * 3 + ['tip'] * 5, **Z), 'steel', 'root', contact=.4)
    f.add('tail', pipe([(0, 0, -.108), (0, -.004, -.15), (.004, -.026, -.185), (.010, -.060, -.200)], [.016, .013, .012, .012], 8, 9), 'cord', Chain(['root', 'tail', 'tail1'], (.01, -.08, -.21)), contact=.4)
    f.coat('grip', '#ff3f9a', shade='#8a1070', hi='#ffd0e8', shine=.15); f.coat('gold', '#ffcc2a', shade='#b8501c', hi='#fffac0', shine=.6); f.coat('glow', '#fff27a', shade='#ffc83a', glow=.9, ao=0, crease=0, shine=0); f.coat('steel', '#e4ecfc', shade='#6068a0', shine=.7); f.coat('ring', '#2a1a5a', shade='#120828', shine=.2); f.coat('tip', '#ffdc5a', shade='#c0601c', hi='#ffffff', shine=.8); f.coat('cord', '#4a3ae0', shade='#1e1478', hi='#b0a8ff', shine=.2)

    @f.under
    def pat(t): m = t.at('cord'); t.fill(m * t.bands(t.P[:, 2] - t.P[:, 1], .022, .4), '#35d8d0')
    f.clip('idle', 2.0, loop=True, fn=lambda p, t, u: p.rot('tail', 5 * wave(u, 1), 5 * wave(u, 1, .25)).rot('tail1', 8 * wave(u, 1, -.1), 8 * wave(u, 1, .15))); f.point('tip', 'root', (0, 0, .288)); return f


@scene
def socket():
    """Hungry since Tuesday: brass plate, round mouth for the plug, two lamps for eyes, twelve little bulbs. Looks along +Z, origin in the middle of the hole."""
    f = T('socket', .72, 'lit', height=.36, pen=.0045, light=(-.4, .62, .68), outline=.9, tris=(300, 6500)); f.bone('all', 'root', (0, 0, 0)); f.bone('mouth', 'all', (0, 0, .05)); f.bone('beam', 'mouth', (0, 0, .06)); AN = [k / 12 * TAU for k in range(12)]
    for k, a in enumerate(AN): f.bone('b%d' % k, 'all', (np.sin(a) * .295, np.cos(a) * .295, .035))
    for s, q in ((-1, 'L'), (1, 'R')): f.bone('brow' + q, 'all', (s * .12, .215, .06))
    f.add('plate', turned([(0, -.07), (.34, -.07), (.36, -.055), (.36, .015), (.345, .030), (.245, .030), (.235, .040), (.225, .030), (0, .030)], 36, zones=['steel'] * 4 + ['gold'] + ['steel'] * 2 + ['face'], **Z), 'face', 'all', dens=.9); f.add('lip', turned([(.050, -.02), (.112, -.02), (.118, .030), (.102, .058), (.078, .062), (.056, .046), (.050, .0), (.0502, -.0195)], 24, at=(0, -.02, .03), **Z), 'lip', 'mouth', contact=.4); f.add('hole', turned([(0, -.012), (.056, -.012), (.056, .0), (0, .0)], 18, at=(0, -.02, .040), **Z), 'dark', 'mouth', contact=0, line=.3)
    f.add('teeth', same([horn((np.sin(a) * .062, -.02 + np.cos(a) * .062, .082), (np.sin(a) * .042, -.02 + np.cos(a) * .042, .092), .012, (0, 0, .004), 5, 3) for a in (-.55, .0, .55, np.pi - .35, np.pi + .35)]), 'pearl', 'mouth', contact=.2, line=.6); f.add('beam', turned([(0, 0), (.055, 0), (.052, .008), (0, .012)], 16, at=(0, -.02, .078), **Z), 'glow', 'beam', contact=0, line=0)
    f.eye('eyeL', (-.105, .135, .035), .062, 'all', deg=(0, 0, 0), flat=.75, iris='#ff7a2a', pupil=.45, irisr=.66, white='#fffbe8', lid='#ffb02a', lidopen=42, lidtilt=6, glow=.5, n=12); clean(f, 'eyeL'); f.add('browL', pipe([(-.180, .195, .055), (-.115, .220, .07), (-.045, .205, .065)], [.010, .016, .012], 6, 6), 'dark', 'browL', contact=.3); f.mirror('browL')
    f.add('cup', same([turned([(0, 0), (.026, 0), (.028, .014), (0, .014)], 9, at=(np.sin(a) * .295, np.cos(a) * .295, .026), **Z) for a in AN]), 'dark', 'all', contact=.2, line=.6); f.add('bulb', same([globe((np.sin(a) * .295, np.cos(a) * .295, .042), (.024, .024, .030), 8, 6) for a in AN]), 'glow', lambda V: {'b%d' % k: (np.argmin(np.stack([np.hypot(V[:, 0] - np.sin(a) * .295, V[:, 1] - np.cos(a) * .295) for a in AN]), 0) == k) * 1. for k in range(12)}, contact=0, line=.5)
    f.add('screws', same([turned([(0, 0), (.018, 0), (.016, .012), (0, .014)], 8, at=(x, y, .028), **Z) for x, y in ((-.19, -.10), (.19, -.10), (-.12, -.185), (.12, -.185))]), 'steel', 'all', contact=.4, line=.6)
    f.coat('face', '#ffb02a', shade='#b84a1c', hi='#fff2b0', shine=.12); f.coat('gold', '#ff4f8c', shade='#8a1060', hi='#ffd0dc', shine=.15); f.coat('steel', '#5a4ae0', shade='#22147a', hi='#c0b8ff', shine=.25); f.coat('lip', '#ff4f8c', shade='#8a1060', hi='#ffd8e4', shine=.4); f.coat('dark', '#2a1450', shade='#0e0428', hi='#7a5ad0'); f.coat('pearl', '#fffdf4', shade='#c8a8d8', shine=.3); f.coat('glow', '#fff27a', shade='#ffd04a', hi='#ffffff', glow=1, ao=0, crease=0, line=.4, shine=0, grime=0)

    @f.under
    def pat(t): m = t.at('face') * (t.P[:, 2] > 0); a = np.arctan2(t.P[:, 0], t.P[:, 1] + .02); r = np.hypot(t.P[:, 0], t.P[:, 1] + .02); t.fill(m * (np.mod(a * 12 / TAU + .25, 1) < .5) * (r > .125), '#ffd05a')

    def idle(p, t, u): p.size('beam', .01); [p.size('b%d' % k, .42) for k in range(12)]; p.squash('mouth', 1 + .05 * wave(u, 1)); p.size('mouth', 1 + .05 * wave(u, 1)); [p.rot('eye' + q, 14 * wave(u, 1), 22 * wave(u, 1, .25)) for q in 'LR']; [p.rot('lid' + q, 76 * bump(u, .42, .48)) for q in 'LR']; [p.rot('brow' + q, 0, 0, s * 12) for q, s in (('L', -1), ('R', 1))]      # noqa: E704

    def lit(p, t, u): p.size('beam', 1 + .15 * wave(u, 4)); [p.size('b%d' % k, 1.15 + .45 * wave(u, 2, k / 6)) for k in range(12)]; p.size('mouth', 1.10 + .05 * wave(u, 4)); [p.size('eye' + q, 1.18) for q in 'LR']; [p.size('lid' + q, 1.18) for q in 'LR']; [p.rot('lid' + q, -26) for q in 'LR']; [p.move('brow' + q, y=.030 + .010 * wave(u, 4)) for q in 'LR']; p.rot('all', 0, 0, 3 * wave(u, 2))       # noqa: E704
    f.clip('idle', 2.6, loop=True, fn=idle); f.clip('lit', BAR, loop=True, fn=lit); f.point('hole', 'mouth', (0, -.02, .10), model=True); return f


@scene
def fader():
    """Master fader, one meter: a console leaning back, a slot, a cap as big as two fists. up = pushed all the way up, humming; smash = down it goes and stays there, bent."""
    f = T('fader', 1.0, 'up smash', height=1.12, pen=.0055, light=(-.4, .62, .68), outline=1.); f.bone('all', 'root', (0, 0, 0)); f.bone('cap', 'all', (0, .86, .115)); f.bone('spring', 'all', (0, .30, .12)); f.bone('shard', 'all', (0, .30, .10)); LED = [(.180, .26 + .075 * k) for k in range(9)]
    for k, (x, y) in enumerate(LED): f.bone('l%d' % k, 'all', (0, y, .085))
    f.add('panel', rounded((.480, 1.00, .150), .035, at=(0, .58, 0)), 'panel', 'all'); f.add('face', rounded((.420, .92, .030), .012, at=(0, .58, .070)), 'face', 'all', contact=.4); f.add('slot', rounded((.050, .74, .012), .005, at=(0, .58, .087)), 'dark', 'all', contact=0, line=.5); f.add('foot', rounded((.60, .10, .34), .035, at=(0, .05, 0)), 'dark2', 'all', contact=.4); f.add('screws', same([turned([(0, 0), (.020, 0), (.018, .012), (0, .014)], 8, at=(x, y, .084), **Z) for x in (-.18, .18) for y in (.16, 1.0)]), 'gold', 'all', contact=.4, line=.6)
    f.add('cap', merge(rounded((.250, .150, .110), .030, at=(0, .86, .165), taper=.86), rounded((.040, .060, .06), .01, at=(0, .86, .10)).zoned('dark')), 'hot', 'cap', contact=.2); f.add('capline', rounded((.235, .022, .020), .006, at=(0, .86, .216)), 'pearl', 'cap', contact=0, line=.5)
    f.add('leds', same([merge(*[rounded((.062, .040, .020), .008, at=(s * x, y, .090)) for s in (-1, 1)]) for x, y in LED]), 'led', lambda V: {'l%d' % k: (np.argmin(np.stack([np.abs(V[:, 1] - y) for x, y in LED]), 0) == k) * 1. for k in range(9)}, contact=0, line=.6)
    f.add('spring', spring((0, .30, .12), (.10, .46, .30), .030, .007, 5, 4), 'steel', 'spring', contact=0, line=.5); f.add('shard', merge(*[horn((x, .28, .10), (x * 3.2, .30 + h, .24), .030, (0, .03, .02), 4, 3, .5) for x, h in ((-.05, .10), (.04, .16), (.07, .02), (-.07, -.05))]), 'panel', 'shard', contact=0)
    f.coat('panel', '#4a3ae0', shade='#1e1478', hi='#b8b0ff', shine=.12); f.coat('face', '#ffeccc', shade='#b888b0', hi='#ffffff', shine=.05, ao=0, crease=0, grime=.2); f.coat('dark', '#1e0e3e', shade='#0c0420', light=0); f.coat('dark2', '#3a2070', shade='#180a3a', hi='#8a7ad8'); f.coat('gold', '#ffcc2a', shade='#b8501c', shine=.5); f.coat('hot', '#ff2a24', **HOT); f.coat('pearl', '#ffffff', shade='#ffd0c0', glow=.6, ao=0); f.coat('led', '#6aff8a', shade='#1ac86a', hi='#ffffff', glow=.9, ao=0, crease=0, line=.4, grime=0); f.coat('steel', '#d8e0f4', shade='#5a608c', shine=.6)

    @f.under
    def pat(t): m = t.at('face') * (t.P[:, 2] > .07); y, x = t.P[:, 1], np.abs(t.P[:, 0]); t.fill(m * (np.mod(y - .23, .0375) < .006) * (x > .045) * (x < .105), '#3a2070'); L = t.at('led'); t.fill(L * (y > .66), '#ffe03a'); t.fill(L * (y > .80), '#ff8a2a')

    def up(p, t, u): p.size('spring', .01); p.size('shard', .01); p.move('cap', y=.012 * np.sin(TAU * u * 8), x=.003 * np.sin(TAU * u * 11)); p.size('cap', 1 + .03 * wave(u, 4)); [p.size('l%d' % k, 1, 1 if k < 5 + 4 * abs(wave(u, 2)) else .25, 1) for k in range(9)]       # noqa: E704

    def smash(p, t, u): d = key(t, (0, 0), (.10, -.56, 'in'), (.17, -.50, 'out'), (.24, -.56)); h = bump(t, .08, .5); p.move('cap', y=d, z=-.035 * ramp(t, .06, .10)); p.rot('cap', 0, 0, 24 * ramp(t, .08, .12)); p.squash('cap', 1 - .30 * bump(t, .06, .3)); p.rot('all', -8 * h, 0, 5 * np.sin(t * 42) * bump(t, .1, .6)); q = max(.01, key(t, (.09, .01), (.18, 1.2, 'out'), (.3, 1))); p.size('spring', q); p.rot('spring', 30 * np.sin(t * 30) * bump(t, .1, .8)); p.size('shard', q); [p.size('l%d' % k, 1, max(.12, 1 - ramp(t, .06 + .02 * (8 - k), .12 + .02 * (8 - k))), 1) for k in range(9)]      # noqa: E704
    f.clip('idle', 2.0, loop=True, fn=up); f.clip('up', 2.0, loop=True, fn=up); f.clip('smash', .8, fn=smash, events=[(.10, 'strike')]); f.point('cap', 'cap', (0, 0, .06)); return f


@scene
def lamp_red():
    """Weak spot: a red lamp in a brass cage, 30 cm. Origin at the back, looks along +Z; glued to whatever has to be hit."""
    f = T('lamp_red', .30, tex=512, height=.15, pen=.0024, light=(-.4, .62, .68), outline=.8); f.bone('all', 'root', (0, 0, 0)); f.bone('glow', 'all', (0, 0, .03)); f.add('base', turned([(0, -.02), (.130, -.02), (.148, 0), (.146, .022), (.118, .034), (0, .034)], 20, **Z), 'gold', 'all'); f.add('dome', turned([(0, .026), (.106, .026), (.112, .050), (.100, .096), (.066, .132), (.030, .146), (0, .148)], 20, edge=99, **Z), 'hot', 'glow', contact=.1)
    f.add('core', globe((0, 0, .105), (.045, .045, .048), 10, 6), 'core', 'glow', contact=0, line=0); f.add('cage', merge(*[pipe([(np.sin(a) * .126, np.cos(a) * .126, .020), (np.sin(a) * .122, np.cos(a) * .122, .080), (np.sin(a) * .070, np.cos(a) * .070, .148), (0, 0, .165)], .0085, 5, 7, cap='flat') for a in np.arange(3) / 3 * TAU]), 'gold', 'all', contact=0, line=.6); f.add('nut', globe((0, 0, .166), (.018, .018, .012), 8, 5), 'gold', 'all', contact=0)
    f.coat('hot', '#ff2a24', **{**HOT, 'glow': 1.}); f.coat('core', '#ffb0a0', shade='#ff7a6a', glow=1, ao=0, line=0, shine=0); f.coat('gold', '#ffcc2a', shade='#b8501c', hi='#fffac0', shine=.5)
    f.clip('idle', .9, loop=True, fn=lambda p, t, u: p.size('glow', 1 + .13 * wave(u, 1)).size('all', 1 + .03 * wave(u, 1))); return f


# ================================================================================================ shots: origin in the middle, they fly along +Z
def shot(id, size, light=(-.35, .70, .62), **kw): kw.setdefault('tris', (120, 700)); f = Prop(id, id.upper(), kind='shot', floor=F4, size=size, height=size, light=light, pen=size * .012, pitch=4.5, **kw); f.bone('root', None, (0, 0, 0)); return f                                                               # noqa: E704


def angry(cv, y=0., k=1., white='#fffbe8', mouth='#5a0628'):
    with cv.at((0, y), k):
        for s in (-1, 1): cv.shape([(s * 5, 4), (s * 8, 20), (s * 25, 25), (s * 36, 14), (s * 27, 2), (s * 14, 0)], white, 3); cv.put(cv.mask(ellipse((s * 18, 11), 5, 6)), INK); cv.brush([(s * 2, 10), (s * 18, 25), (s * 42, 32)], 7, taper=(.15, .3))
        cv.shape([(-30, -14, 1), (0, -20), (30, -14, 1), (20, -34), (0, -38), (-20, -34)], mouth, 3)


@scene
def paperbag():
    f = shot('paperbag', .25, extra=dict(spin='x')); f.add('bag', rounded((.170, .180, .120), .030, at=(0, -.030, 0), taper=.80), 'paper', 'root'); f.add('neck', turned([(0, .040), (.040, .046), (.026, .066), (.034, .086), (.068, .124), (0, .110)], 10, scale=(1.1, 1, .62), shape=lambda a, y: 1 + .14 * np.cos(a * 5) * (y > .08)), 'paper', 'root', contact=.4); f.add('tie', ring((0, .066, 0), .030, .008, 10, 5).at(scale=(1.1, 1, .7)), 'tie', 'root', contact=.3)
    f.coat('paper', '#e8b878', shade='#9a5a3a', hi='#fff0c8', scuff=0, grime=0); f.coat('tie', '#ff2f4c', shade='#8a0c30')

    @f.over
    def ink(t):
        [t.decal((0, -.03, s * .06), (0, 0, s), .175, lambda cv: angry(cv, 4), on='paper', depth=.04) for s in (-1, 1)]; [t.stroke([(s * .085, .02, .05), (s * .088, -.03, .0), (s * .085, -.08, .04)], .0028, on='paper', depth=.03) for s in (-1, 1)]
    f.clip('idle', .5, loop=True, fn=lambda p, t, u: p.rot('root', 360 * u)); return f


@scene
def hailball():
    f = shot('hailball', .30); f.add('ball', lumpy(globe((0, 0, 0), .128, 14, 10), .22, 9.), 'ice', 'root'); f.add('spikes', same([horn(V3(*d) * .10, V3(*d) * .172, .034, (0, 0, 0), 5, 3) for d in ((1, .1, -.1), (-1, .15, -.1), (.1, 1, -.15), (-.1, -1, -.1), (.68, .70, -.2), (-.70, .68, -.2), (.68, -.70, -.2), (-.68, -.68, -.2), (.1, .1, -1))]), 'tip', 'root', contact=.3)
    f.coat('ice', '#d8f8ff', shade='#4a8ae8', hi='#ffffff', shine=.5, glow=.25, grime=0, scuff=0); f.coat('tip', '#8ae8ff', shade='#3a7ae0', hi='#ffffff', shine=.6, glow=.3, grime=0)

    @f.over
    def ink(t): t.decal((0, 0, .12), (0, 0, 1), .235, lambda cv: angry(cv, 2, mouth='#1a2a7a'), on='ice', depth=.12)
    f.clip('idle', .8, loop=True, fn=lambda p, t, u: p.rot('root', 0, 0, 360 * u)); return f


@scene
def ringbeam():
    """Fat, slow, cold: 1.2 m across, open in the middle."""
    f = shot('ringbeam', 1.2, tris=(120, 1400), tex=256); f.bone('in', 'root', (0, 0, 0)); A9 = np.arange(9) / 9 * TAU; arc = lambda r, th, k, n, z=0.: same([pipe([(np.sin(b) * r, np.cos(b) * r, z) for b in np.linspace(a - .012, a + TAU / 9 + .013, 4)], th, k, n, cap='flat', up=(0, 0, 1)) for a in A9])       # noqa: E731
    f.add('ring', arc(.50, .088, 8, 4), 'ice', 'root', contact=0); f.add('core', arc(.385, .030, 4, 4, .02), 'core', 'in', contact=0, line=.3); f.add('flakes', same([horn((np.sin(a) * .54, np.cos(a) * .54, -.02), (np.sin(a + .22) * .70, np.cos(a + .22) * .70, -.10), .060, (0, 0, -.02), 5, 3, .6) for a in np.arange(9) / 9 * TAU]), 'core', 'root', contact=0, line=.6)
    f.coat('ice', '#4ae0ff', shade='#2a8af0', hi='#e8ffff', glow=.95, ao=0, crease=0, grime=0, scuff=0, shine=0, solid=.1); f.coat('core', '#eaffff', shade='#9ae8ff', glow=1, ao=0, crease=0, grime=0, shine=0, line=.4)

    @f.under
    def pat(t): m = t.at('ice'); a = np.arctan2(t.P[:, 0], t.P[:, 1]); r = np.hypot(t.P[:, 0], t.P[:, 1]); t.fill(m * (np.mod(a * 9 / TAU + (r - .5) * 4 + t.P[:, 2] * 3, 1) < .34), '#a8f6ff'); t.fill(m * (np.mod(a * 9 / TAU + (r - .5) * 4 + t.P[:, 2] * 3 + .3, 1) < .08), '#ffffff')
    f.clip('idle', .8, loop=True, fn=lambda p, t, u: (p.rot('root', 0, 0, 120 * u * 0 + 360 * u), p.size('root', 1 + .04 * wave(u, 2), 1 - .04 * wave(u, 2), 1), p.size('in', 1 + .12 * wave(u, 2, .2)))); return f


@scene
def sandbag():
    f = shot('sandbag', .48, tris=(120, 900), extra=dict(spin='x')); M = Sculpt(res=.007, zone='sack', bone='root'); M.add(ell((0, -.03, 0), (.150, .175, .115))).add(cone((0, .10, 0), (0, .175, 0), .075, .040), .05); f.sculpt('sack', M, tris=420, weights='root'); f.add('top', turned([(0, .165), (.040, .165), (.034, .180), (.080, .225), (0, .215)], 10, shape=lambda a, y: 1 + .16 * np.cos(a * 5) * (y > .2)), 'sack', 'root', contact=.4); f.add('rope', ring((0, .172, 0), .042, .013, 12, 5), 'rope', 'root', contact=.3)
    f.coat('sack', '#e0a45a', shade='#8a3c34', hi='#ffe8b0', scuff=.4); f.coat('rope', '#fff0d0', shade='#b07a6a')

    @f.over
    def ink(t):
        [t.decal((0, -.03, s * .1), (0, 0, s), .26, lambda cv: (cv.brush([(-34, 24), (-16, 6)], 7), cv.brush([(-34, 6), (-16, 24)], 7), cv.brush([(34, 24), (16, 6)], 7), cv.brush([(34, 6), (16, 24)], 7), cv.shape([(-28, -10, 1), (0, -14), (28, -10, 1), (14, -32), (-14, -32)], '#5a0628', 4), cv.shape([(4, -14, 1), (12, -14, 1), (8, -24, 1)], '#fffbe8', 2)), on='sack', depth=.1) for s in (-1, 1)]; t.stitch([(.12, .05, .06), (.135, -.03, .04), (.11, -.12, .05)], w=.004, color='#fff0c0', on='sack', cross=True)
    f.clip('idle', .7, loop=True, fn=lambda p, t, u: p.rot('root', 360 * u)); return f


if __name__ == '__main__':
    if sys.argv[1] == 'all': [IT[n]().main() for n in (sys.argv[2:] and [a for a in sys.argv[2:] if a in IT] or list(IT))]
    else: main()

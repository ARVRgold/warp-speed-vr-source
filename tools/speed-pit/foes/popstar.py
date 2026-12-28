"""POP STAR: a foil party balloon, diva of the toy grave: false lashes, lipstick, a bent quiff. It thinks the light is for it, and it is right, it is the only lamp in the room.
Proud of its glow. Drifts, bows, throws its arms up for applause. Hit: it takes no hits, it goes bang. Three skins: gold, lime, turquoise."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))                                   # noqa: E401,E702
from foekit import *                                                                                                              # noqa: F401,F403
import numpy as np

f = Foe('popstar', 'POP STAR', 'Full of itself. Handle with tacks.', floor=1, size=1.0, radius=.42, height=1.0, tex=512, pen=.0062, accent='#ffc21f', stats=dict(hp=1, speed=1.1), stride=.9, aim='body', aimLimit=(60, 30), outline=.85, pitch=5.5, ground=False)
CY = .62                                                                                                                          # middle of the balloon; the bag of tacks hangs below, lowest point at 0
f.bone('root', None, (0, CY, 0)); f.bone('body', 'root', (0, CY, 0)); f.bone('head', 'body', (0, CY + .16, 0)); f.bone('jaw', 'body', (0, CY - .07, .12)); f.bone('knot', 'body', (0, .325, 0)); f.bone('string', 'knot', (0, .300, 0)); f.bone('string1', 'string', (0, .235, 0)); f.bone('bag', 'string1', (0, .165, 0))
ANG = np.radians([90, 18, -54, -126, 162]); TIP = [np.array([np.cos(a), np.sin(a), 0]) for a in ANG]
for n, d in zip(('tipT', 'tipR', 'legR', 'legL', 'tipL'), TIP): f.bone(n, 'body', np.array([0, CY, 0]) + d * .17)

# ---- the balloon: five fat points, foil creases running in from the seam
S = Sculpt(res=.0085, zone='foil', bone='body')
S.add(ell((0, CY, 0), (.215, .215, .150)))
for n, d, L, r, off in zip(('tipT', 'tipR', 'legR', 'legL', 'tipL'), TIP, (.24, .31, .30, .315, .32), (.066, .050, .056, .054, .048), ((-.010, 0), (0, .03), (0, 0), (-.02, 0), (0, -.01))): c = np.array([0, CY, 0]); S.add(cone(c + d * .10, c + d * L + (*off, 0), .128, r), .055, 'foil', n)
S.add(cone((-.012, CY + .235, 0), (.075, CY + .335, .005), .064, .030), .03, 'foil', 'tipT')                                        # the quiff


def creases(P):
    q = P - [0, CY, 0]; a = np.arctan2(q[:, 1], q[:, 0]); r = np.hypot(q[:, 0], q[:, 1]); w = np.abs(np.sin(a * 13 + 1.2 * np.sin(a * 5))); return -.0055 * w ** 3 * ss(.05, .015, np.abs(q[:, 2])) * ss(.12, .2, r)


S.disp(creases); LIPS = [(-.146, .062), (-.075, .030), (0, .020), (.075, .030), (.146, .046), (.128, -.018), (.070, -.066), (0, -.082), (-.070, -.066), (-.128, -.014)]
S.cut(extrude((0, CY - .062, .135), LIPS, .070, .008), .008, 'mouth', 'body')
f.sculpt('body', S, tris=980, weights=Soft(.09), wobble=.25)
f.add('teethU', teeth([(-.118, CY - .026, .118), (-.06, CY - .034, .158), (0, CY - .037, .168), (.06, CY - .034, .158), (.118, CY - .026, .118)], 7, .034, (0, -1, .05), .0185, jitter=.04, sharp=False, k=6, flat=.45, shrink=.25), 'tooth', 'body', line=.55, contact=.5)
f.add('tongue', globe((0, CY - .118, .098), (.058, .030, .050), 8, 5), 'tongue', 'jaw', line=.5, contact=.5)
f.eye('eyeL', (-.084, CY + .070, .112), .064, 'head', deg=(-4, -8, 0), iris='#ff2f86', pupil=.44, irisr=.60, lid='#8a3fc8', lidopen=34, lidtilt=8, glow=.75, dens=1.5, n=10); f.get('eyeL').contact = 0
R_ = rot((-4, -8, 0)); f.add('lashL', same([horn(np.array([-.084, CY + .070, .112]) + R_ @ np.array(a), np.array([-.084, CY + .070, .112]) + R_ @ np.array(b_), .0115, (0, -.012, .006), 4, 3, .6) for a, b_ in (((-.062, .040, .022), (-.112, .070, .040)), ((-.046, .054, .028), (-.082, .104, .050)), ((-.022, .062, .032), (-.040, .122, .056)))]), 'lash', 'lidL', line=.3, contact=0); f.mirror('lashL')

# ---- tail end: a tied neck, a curled ribbon, and the little sack of tacks it will share with everybody
f.add('knot', turned([(0, .296), (.026, .296), (.034, .303), (.014, .322), (.020, .345), (.050, .385), (0, .385)], 8, zones=None), 'foil', 'knot', line=.7)
f.add('string', pipe([(0, .305, 0), (.030, .270, .012), (-.026, .232, 0), (.022, .196, -.010), (0, .160, 0)], .0075, 5, 10, flat=.6), 'ribbon', Chain(['string', 'string1', 'bag'], (0, .10, 0)), wobble=.8, line=.6, contact=.4)
f.add('bag', turned([(0, .006), (.042, .004), (.072, .030), (.078, .062), (.058, .100), (.024, .128), (.022, .142), (.046, .170), (0, .162)], 10, shape=lambda a, y: 1 + .07 * np.sin(a * 5 + 1)), 'sack', 'bag', wobble=.3, line=.8)
f.add('tie', ring((0, .133, 0), .027, .0085, 9, 5), 'ribbon', 'bag', line=.6)
rng = np.random.default_rng(8); TK = []
for a, y, k in ((.5, .070, 20), (1.75, .034, -8), (2.9, .080, 14), (4.1, .040, 4), (5.3, .074, -4)):                                # tacks poke through the cloth, points out
    d = np.array([np.sin(a), .10 * np.sin(k), np.cos(a)]); d /= np.linalg.norm(d); TK.append(turned([(0, -.012), (.0105, -.010), (.0085, .004), (0, .050)], 5).at((np.sin(a) * .062, y, np.cos(a) * .062), R=look(d)))
f.add('tacks', same(TK), 'steel', 'bag', line=.6, contact=.6)

# ---- colors
BASE = dict(foil=('#ffc21f', '#d9581a', '#fff6c0'), rib='#ff3f8e')
def foil(f, c, sh, hi, rib): f.coat('foil', c, shade=sh, hi=hi, shine=.12, light=.6, dots=.9, solid=.3, scuff=0, grime=0, glow=.62, ao=.45, crease=.4); f.coat('ribbon', rib, shine=.3, glow=.35, scuff=0, grime=0, ao=.3)                                                                                                              # noqa: E302,E704
foil(f, '#ffc21f', '#e0601a', '#fff6c0', '#ff3f8e')                                                                               # noqa: E305
f.coat('lidL', '#8a3fc8', shade='#4a1a86', hi='#e0a8ff', shine=.3, glow=.45, scuff=0, grime=0, ao=0, crease=0); f.coat('lash', '#1c0f26', light=0, ao=0, glow=.2, scuff=0, grime=0)
f.coat('mouth', '#6a0f45', shade='#33082a', light=0, ao=.3, crease=0, glow=.2, scuff=0, grime=0); f.coat('tooth', '#fffbee', shade='#cdb7d8', shine=.7, light=0, glow=.75, ao=.15, scuff=0, grime=0); f.coat('tongue', '#ff5f9f', shade='#b01a62', shine=.5, glow=.3, ao=.1, scuff=0, grime=0)
f.coat('sack', '#5a3f8a', shade='#2a1a4a', hi='#9f86d8', glow=.12, grime=0, scuff=0); f.coat('steel', '#dfe4ee', shade='#6a6e8a', shine=.8, glow=.25, scuff=0, grime=0, ao=.2)

for z in ('eyeL', 'eyeR', 'eye'):
    if z in f.coats_: f.coats_[z].ao = 0; f.coats_[z].light = 0; f.coats_[z].dots = 0; f.coats_[z].crease = 0


@f.under
def pattern(t):
    q = t.P - [0, CY, 0]; m = t.at('foil') * (t.P[:, 1] > .37); r = np.hypot(q[:, 0], q[:, 1]); a = np.arctan2(q[:, 1], q[:, 0]) - np.pi / 2; k = np.cos(5 * a); R = .245 + .045 * k                          # an inner star printed on the foil, paler
    sk = dict([('', ('#ffdf5a', '#ff3f8e')), ('b', ('#dcff6a', '#2f9a4a')), ('c', ('#8ff4ea', '#7a3fd0'))])[f.variant]; t.fill(m * t.edge((r - R) * .8), sk[0]); t.fill(m * t.line((r - R) * .8, .0055), sk[1])
    if f.variant == 'b': rng = np.random.default_rng(2); [t.fill(m * t.edge(np.linalg.norm(t.P - p, axis=1) - rr), '#8fdc2f') for p, rr in zip(t.P[np.flatnonzero(m * (np.abs(t.N[:, 2]) > .4))[rng.integers(0, 9000, 13)]], rng.uniform(.018, .042, 13))]
    if f.variant == 'c': t.fill(m * (r > R) * t.bands(a * .22, .0553, .45), '#c6fff6')
    side = m * ss(.5, .2, np.abs(t.N[:, 2])); t.fill(side * t.edge((np.abs(np.mod(a / TAU * 34 + .3 * np.sin(a * 7), 1) - .5) - .10) * .05) * (np.abs(q[:, 2]) < .030 + .02 * np.sin(a * 17)), sk[1])       # pleats of the seam


@f.over
def print_(t):
    for s in (-1, 1): t.decal((s * .185, CY + .008, .11), (s * .5, 0, 1), .062, lambda cv: (cv.put(cv.mask(ellipse((0, 0), 44, 36)), '#ff7fae'), cv.brush([(-16, 14), (-22, -12)], 5, '#ffd9e8'), cv.brush([(8, 14), (2, -12)], 5, '#ffd9e8')), on='foil')                      # cheeks
    front = t.at('foil') * (t.N[:, 2] > .15); W = Sculpt().add(extrude((0, CY - .062, .10), LIPS, .5, .012)); d = W(t.P); lip = '#ff2f86' if f.variant != 'c' else '#ff5f3a'; t.fill(front * t.edge(d - .0285), INK); t.fill(front * t.edge(d - .0225), lip); t.fill(front * t.line(d - .013, .0032) * (t.P[:, 1] < CY - .09) * (np.abs(t.P[:, 0] + .03) < .05), '#ffe0ee')     # lipstick
    for s in (-1, 1): t.stroke([(s * .165, CY + .165, .09), (s * .125, CY + .192, .12), (s * .055, CY + .172, .14)], [.003, .0085, .005], on='foil')       # drawn-on brows, high and unimpressed
    t.fill(front * t.edge(np.hypot(t.P[:, 0] - .148, t.P[:, 1] - CY + .115) - .0085), INK)                                          # a beauty spot
    for s in (-1, 1): t.fill(t.at('foil') * t.edge(np.linalg.norm(t.P - [s * .084, CY + .070, .112], axis=1) - .0715), INK)                 # mascara round the sockets
    # foil glints: long white slashes on every point
    for d in TIP: c = np.array([0, CY, .10]); u = np.array([-d[1], d[0], 0]); t.stroke([c + d * .20 + u * .030, c + d * .30 + u * .012], [.004, .009, .003], '#fffdf0', on='foil', face=(0, 0, 1))
    t.stroke([(-.05, .09, .06), (-.02, .075, .075), (.03, .085, .07)], .0045, '#9f86d8', on='sack'); t.stitch([(.055, .10, .035), (.068, .06, .038), (.055, .025, .040)], color='#ffc21f', w=.0032, on='sack')


@f.skin('b')
def _(f): foil(f, '#a4e02a', '#2f8a4a', '#f4ffc0', '#ffc21f')                                                                     # noqa: E704


@f.skin('c')
def _(f): foil(f, '#2fd6c8', '#2f5fc0', '#e6fffa', '#ff5f3a')                                                                     # noqa: E704


# ---- moves: everything hangs from the balloon, the bag swings late
SW = [(['string', 'string1', 'bag'], 1.5, .16), (['tipT', 'tipL', 'tipR', 'legL', 'legR'], 5, .25)]
def bob(p, t, u, a=1.): p.move('root', y=.035 * a * wave(u, 1), x=.02 * a * wave(u, 1, .25)); p.squash('body', 1 + .03 * wave(u, 1, .15))                          # noqa: E302,E704


f.clip('idle', 2.4, loop=True, fn=lambda p, t, u: (bob(p, t, u), p.rot('body', 4 * wave(u, 1, .1), 13 * wave(u, 1, .2), 7 * wave(u, 1)), p.rot('tipL', 0, 0, -14 * wave(u, 2, .1)), p.rot('tipR', 0, 0, 14 * wave(u, 2, .1)), p.rot('lidL', 66 * bump(u, .62, .70)), p.rot('lidR', 66 * bump(u, .62, .70))), follow=SW)
f.clip('move', 1.5, loop=True, fn=lambda p, t, u: (bob(p, t, u, 1.4), p.rot('body', 13 + 5 * wave(u, 1, .2), 0, 10 * wave(u, 1, .3)), p.rot('tipL', 0, 0, -22 * wave(u, 1, .1)), p.rot('tipR', 0, 0, -22 * wave(u, 1, .1)), p.rot('legL', 14 * wave(u, 1), 0, -8), p.rot('legR', -14 * wave(u, 1), 0, 8)), follow=SW)


def spawn(p, t, u):                                                                                                               # blown up from a rag in four puffs
    k = key(t, (0, .10), (.16, .34, 'out'), (.24, .30), (.38, .60, 'out'), (.46, .55), (.60, .88, 'out'), (.68, .82), (.84, 1.14, 'out'), (1.1, 1., 'elastic')); p.size('body', k, k, .35 + .65 * k); p.move('root', y=-.30 * (1 - min(k, 1))); [p.size(b, 1 / max(k, .3)) for b in ('knot',)]; p.rot('body', 24 * (1 - k), key(t, (0, -40), (.84, 0)), 16 * np.sin(t * 24) * (1 - ramp(t, .5, .9))); p.rot('lidL', 80 * (1 - ramp(t, .7, .84))); p.rot('lidR', 80 * (1 - ramp(t, .7, .84)))
    for b in ('tipL', 'tipR', 'tipT', 'legL', 'legR'): p.size(b, .5 + .5 * ramp(t, .3, .84))


f.clip('spawn', 1.1, fn=spawn, events=[(.10, 'puff'), (.32, 'puff'), (.54, 'puff'), (.78, 'puff')], follow=SW)
f.clip('hurt', .25, fn=lambda p, t, u: (p.squash('body', 1 - .30 * bump(u, -.2, .8) + .14 * bump(u, .5, 1)), p.rot('body', -26 * bump(u, 0, 1), 0, 18 * bump(u, 0, 1)), p.rot('lidL', 70 * bump(u, 0, 1)), p.rot('lidR', 70 * bump(u, 0, 1))), follow=SW[:1])
f.clip('stun', 1.6, loop=True, fn=lambda p, t, u: (bob(p, t, u), p.rot('body', 18 * wave(u, 1), 26 * wave(u, 1, .5), 20 * wave(u, 1, .25)), p.squash('body', .90 + .04 * wave(u, 2)), p.rot('eyeL', 30 * wave(u, 2), 30 * wave(u, 2, .25)), p.rot('eyeR', 30 * wave(u, 2, .5), 30 * wave(u, 2, .75)), p.rot('lidL', 34), p.rot('tipT', 30 + 10 * wave(u, 2)), p.rot('tipL', 0, 0, 24), p.rot('tipR', 0, 0, -24)), follow=SW)


def taunt(p, t, u):                                                                                                               # takes a bow, then throws its arms up for the applause that never comes
    k = key(t, (0, 0), (.28, 1, 'back'), (.55, 1), (.75, 0)); g = key(t, (.60, 0), (.80, 1, 'back'), (1.12, 1), (1.35, 0)); p.rot('body', 58 * k - 14 * g, 0, 6 * np.sin(t * 26) * g); p.move('root', y=-.05 * k + .06 * g); p.squash('body', 1 - .05 * k + .07 * g); p.rot('tipL', 30 * k, 0, 22 * k - 46 * g); p.rot('tipR', 30 * k, 0, -22 * k + 46 * g); p.rot('lidL', 56 * k); p.rot('lidR', 56 * k + 60 * bump(t, .85, 1.02))


f.clip('taunt', 1.35, fn=taunt, follow=SW)


def die(p, t, u):                                                                                                                 # bang: the skin flies out flat, then the rag whistles off in a curl
    a = key(t, (0, 1), (.05, 1.32, 'out'), (.10, 1.75, 'lin'), (.15, .40, 'out'), (1., .30)); fl = key(t, (.05, 1), (.13, .10, 'out')); p.size('body', a, a * (1. if t < .12 else .62), max(fl, .10) * a); w = ramp(t, .12, .9); p.move('root', x=.30 * np.sin(w * 11) * w, y=.34 * np.sin(min(1, w * 2.4) * np.pi / 2) - 1.0 * w * w, z=.16 * np.sin(w * 8) * w); p.rot('body', 300 * w, 420 * w, 540 * w)
    p.size('knot', 1 / max(a, .3)); [p.size(b, .02) for b in ('eyeL', 'eyeR', 'lidL', 'lidR') if t > .11]
    for i, b in enumerate(('tipL', 'tipR', 'tipT', 'legL', 'legR')): p.rot(b, 60 * np.sin(i * 2.1) * w, 0, 50 * np.cos(i * 1.7) * w); p.size(b, 1 + .5 * bump(t, .04, .16))


f.clip('die', 1., fn=die, events=dict(bang=.10), follow=SW[:1])


def inflate(p, t, u):                                                                                                             # swells in three gulps until the points vanish in the ball; the game turns it red
    k = key(t, (0, 0), (.10, -.10, 'ease'), (.26, .40, 'back'), (.36, .32), (.52, .74, 'back'), (.62, .66), (.80, 1., 'back'), (1.1, 1.06)); tr = np.sin(t * 74) * ramp(t, .7, .85) * (1 - ramp(t, .98, 1.08)); s = 1 + .52 * k; p.size('body', s * (1 + .03 * tr), s * (1 - .03 * tr), 1 + 1.15 * k); p.size('knot', (1 + .25 * k) / s); p.move('knot', y=.048 * k); p.rot('body', -8 * k, 0, 4 * tr); p.move('root', y=.10 * k)
    for b in ('tipL', 'tipR', 'tipT', 'legL', 'legR'): p.size(b, 1 - .16 * k)
    e = 1 + .26 * k; ez = e * s / (1 + 1.15 * k)
    for b in 'LR': p.size('eye' + b, e, e, ez); p.size('lid' + b, e * 1.03, e * 1.03, ez * 1.03); p.rot('lid' + b, -24 * k); p.rot('eye' + b, 0, (16 if b == 'L' else -16) * k)


f.clip('tell_inflate', 1.1, fn=inflate, events=[(.20, 'puff'), (.46, 'puff'), (.74, 'puff')], follow=SW[:1])

f.hit('body', 'sphere', .34, (0, 0, 0), 'weak'); f.hit('head', 'sphere', .20, (0, .06, 0), 'weak'); f.hit('bag', 'sphere', .13, (0, -.08, 0), 'weak'); f.hit('tipL', 'sphere', .14, (-.10, .03, 0), 'weak'); f.hit('tipR', 'sphere', .14, (.10, .03, 0), 'weak')
f.point('mouth', 'body', (0, CY - .07, .16), model=True); f.point('bag', 'bag', (0, .06, 0), model=True); f.point('knot', 'knot', (0, 0, 0))

if __name__ == '__main__': f.main()

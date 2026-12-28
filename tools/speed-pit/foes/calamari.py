"""CALAMARI DAMAGE: a gentleman squid who rents the sink. One eye, a fried batter ring for a monocle (he does not ask who it was), dishwater in a teacup, a brush for a cane. Proud of: his manners. Hit: the monocle jumps."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))                                                    # noqa: E401,E702
from _f2b import *                                                                                                                # noqa: F401,F403

f = Foe('calamari', 'CALAMARI DAMAGE', 'He was here before the plumbing.', floor=2, size=2.0, radius=.5, height=2.0, tex=2048, pen=.0085, accent='#ff5a2a', stats=dict(hp=360, speed=1.0), stride=0, aim='head', aimLimit=(38, 22), outline=1.2, pitch=7)
f.bone('root', None, (0, 0, 0)); f.bone('body', 'root', (0, .10, 0)); f.bone('head', 'body', (0, .42, 0)); f.bone('siph0', 'head', (0, .40, .24)); f.bone('siph1', 'siph0', (0, .365, .42)); f.bone('ring', 'head', (0, .76, .33))
MT = V3((0, 1.02, -.03), (0, 1.30, -.07), (0, 1.56, -.12), (0, 1.78, -.15)); MEND = V3(.02, 2.02, -.10)
for i in range(4): f.bone('m%d' % i, 'm%d' % (i - 1) if i else 'head', MT[i])
f.bone('finL', 'm2', (-.17, 1.60, -.13)); f.bone('finR', 'm2', (.17, 1.60, -.13))
AZ = [30, -30, 82, -82, 138, -138]                                                                                                # six short arms over the rim


def arm(a, k):                                                                                                                    # where arm a is at share k of its length
    r = np.interp(k, [0, .28, .55, .80, 1], [.20, .40, .60, .74, .70]); y = np.interp(k, [0, .28, .55, .80, 1], [.10, .25, .10, .07, .20]); b = np.radians(a + 16 * np.sign(a) * k ** 2); return V3(np.sin(b) * r, y, np.cos(b) * r)


for i, a in enumerate(AZ): [f.bone('a%d%d' % (i, j), 'a%d%d' % (i, j - 1) if j else 'body', arm(a, k)) for j, k in enumerate((.0, .30, .62))]
CB, CE, CW, CT = V3(-.24, .18, .12), V3(-.66, .40, .20), V3(-.63, .90, .40), V3(-.60, 1.10, .46)
for s, S_ in ((-1, 'L'), (1, 'R')): m = V3(-s, 1, 1); f.bone('c0' + S_, 'body', CB * m); f.bone('c1' + S_, 'c0' + S_, CE * m); f.bone('c2' + S_, 'c1' + S_, CW * m)
f.bone('cup', 'c2L', (-.60, 1.10, .50)); f.bone('brush', 'c2R', (.60, 1.08, .47))

# ---- head, hood, fins
S = Sculpt(res=.0135, zone='skin', bone='head'); S.add(ell((0, .60, -.01), (.385, .42, .325))).add(ell((0, .22, 0), (.33, .24, .30)), .10).cut(ball((0, .76, .22), .245), .03)
S.add(tube([(0, .98, -.02), (0, 1.16, -.05), (0, 1.36, -.08), (0, 1.58, -.12), (0, 1.80, -.15), (0, 1.94, -.14), (.02, 2.02, -.10)], [.375, .392, .350, .255, .150, .080, .030], 26), .03, 'mantle', 'm0')
S.add(torus((0, 1.035, .005), .345, .068, (17, 0, 0)), .035, 'brim', 'm0').cut(ell((0, .985, .36), (.27, .085, .16)), .04, 'brim')
S.pair(extrude((0, 0, -.13), [(-.06, 1.30), (-.30, 1.36), (-.54, 1.44), (-.74, 1.56), (-.60, 1.70), (-.40, 1.82), (-.20, 1.93), (-.03, 2.0)], .012, .020), .055, 'mantle', 'm2')
S.add(tube([(0, .42, .20), (0, .385, .34), (0, .365, .43), (0, .37, .50)], [.125, .092, .080, .100], 14), .05, 'siph', 'siph0').cut(cone((0, .37, .56), (0, .366, .40), .078, .040), .012, 'maw', 'siph1')
S.groove(ell((0, 1.30, -.06), (.50, .02, .5)), .008, .012); S.disp(lambda P: -.007 * ss(1.15, 1.45, P[:, 1]) * np.sin(P[:, 1] * 30 + 1.5 * np.sin(P[:, 0] * 8)) ** 2 * ss(.42, .26, np.abs(P[:, 0])))


def wtrunk(V):
    x, y, z = V.T; h = ss(.94, 1.03, y - .32 * z * (z > 0)); u = np.interp(y, [1.0, MT[1][1], MT[2][1], MT[3][1], 2.1], [0, 1, 2, 3, 4.]); q = {}; fin = ss(.16, .30, np.abs(x)) * (y > 1.36); sp = ss(.27, .36, z) * ss(.53, .47, y); s1 = ss(.38, .46, z) * sp
    for k in range(4): q['m%d' % k] = h * (1 - fin) * np.clip(1 - np.abs(np.clip(u, 0, 3) - k), 0, 1) if k else h * (1 - fin) * np.clip(1 - u, 0, 1)
    q['finL'] = h * fin * (x < 0); q['finR'] = h * fin * (x > 0); b = ss(.42, .20, y) * (1 - h) * (1 - sp); q['body'] = b; q['siph0'] = (1 - h) * (sp - s1); q['siph1'] = (1 - h) * s1; q['head'] = (1 - h) * (1 - sp) * (1 - ss(.42, .20, y)); return q


f.sculpt('trunk', S, tris=4300, weights=wtrunk, wobble=lambda V: .5 * ss(1.0, 1.9, V[:, 1]), contact=.6)
f.eye('eye', (0, .765, .165), .262, 'head', deg=(-3, 0, 0), flat=.90, white='#fff4c8', iris='#ff8a1a', pupil=.30, irisr=.62, lid='#d83a78', lidopen=34, low='#d83a78', lowopen=34, lidtilt=8, both=False, n=24, veins=6, glow=.35, dens=1.5)
Q = Sculpt(res=.0115, zone='batter', bone='ring'); Q.add(torus((0, .76, .335), .315, .050, (90 - 5, 0, 0)))
Q.disp(lambda P: .024 * (noise(P, 13, 3, 5) - .42) + .010 * (noise(P, 34, 2, 8) - .5)); f.sculpt('ring', Q, tris=1300, weights='ring', contact=.7)

# ---- arms
AP = [[arm(a, k) for k in np.linspace(0, 1, 11)] for a in AZ]
for i, a in enumerate(AZ): f.add('arm%d' % i, pipe(AP[i], [.105, .104, .098, .090, .081, .072, .063, .053, .043, .032, .014], 8, 14, cap='flat'), 'arm', Chain(['a%d%d' % (i, j) for j in range(3)], tuple(AP[i][-1]), .9), line=.9, contact=.6)
CPL = [tuple(CB), (-.46, .24, .15), tuple(CE), (-.72, .64, .30), tuple(CW), (-.57, 1.02, .44), (-.565, 1.115, .50), (-.62, 1.165, .50), (-.665, 1.12, .46)]; CR = [.075, .066, .060, .054, .050, .047, .040, .030, .014]
f.add('clubL', pipe(CPL, CR, 8, 20, cap='flat'), 'arm', Chain(['c0L', 'c1L', 'c2L'], tuple(CT), .8), line=.9, contact=.6); f.mirror('clubL')

# ---- cup and saucer, brush, foam
C = V3(-.60, 1.10, .50); up = C + (0, .055, .065)
f.add('cup', merge(turned([(0, .0), (.045, .0), (.050, .012), (.095, .055), (.122, .120), (.128, .165), (.118, .165), (.108, .135), (0, .135)], 14, zones=['china'] * 7 + ['tea']).at(up), turned([(0, -.022), (.06, -.022), (.165, .004), (.170, .014), (.060, -.004), (0, -.004)], 14).zoned('china').at(up), pipe([up + (.0, .040, -.085), up + (.0, .060, -.165), up + (.0, .125, -.170), up + (.0, .140, -.108)], .016, 5, 6).zoned('china')), 'china', 'cup', line=.8, contact=.4)
f.add('suds', merge(*[globe(up + q, r, 8, 6) for q, r in (((.03, .155, .03), .045), ((-.04, .15, .02), .038), ((.0, .150, -.05), .040))]), 'foam', 'cup', line=.7, contact=.3)
B = V3(.60, 1.08, .47); bu = V3(.10, .98, .12); bu /= np.linalg.norm(bu); BR = look(tuple(bu))
f.add('stick', merge(turned([(0, -.34), (.024, -.335), (.030, -.30), (.018, -.20), (.022, .02), (.020, .20), (.030, .235), (0, .24)], 9).at(B, R=BR), turned([(0, .22), (.075, .225), (.092, .25), (.092, .285), (.07, .30), (0, .30)], 12).at(B, R=BR)), 'wood', 'brush', line=.8, contact=.5)
f.add('bristle', turned([(.066, .292), (.105, .40), (.112, .43), (.0, .445)], 14, shape=lambda a, y: 1 + .10 * np.sign(np.sin(a * 7)) * (y > .35)).at(B, R=BR), 'bristle', 'brush', line=.8, contact=.4)
rng = np.random.default_rng(5); Q = Sculpt(res=.0145, zone='foam', bone='root')
for k in range(19): a = k / 19 * TAU + rng.uniform(-.1, .1); r = rng.uniform(.38, .47); Q.add(ball((np.sin(a) * r, rng.uniform(.0, .05), np.cos(a) * r), rng.uniform(.075, .125)), .012)
Q.add(ell((0, -.01, 0), (.43, .085, .43)), .04)
f.sculpt('foam', Q, tris=1250, weights='root', wobble=.35, contact=.5, line=.7)
f.add('dab', merge(*[globe(q, r, 9, 6) for q, r in (((.045, 1.985, -.085), .062), ((-.030, 1.945, -.075), .046), ((.09, 1.925, -.12), .040))]), 'foam', 'm3', line=.7, contact=.4)

f.coat('skin', '#ff6a9a', shade='#8a2a8e', hi='#ffe0ea', rim='#e07af0', shine=.30, dots=.9, scuff=0, grime=0, ao=.8); f.coat('mantle', '#ff5a92', shade='#7a2490', hi='#ffd0e0', rim='#e07af0', shine=.14, light=.6, dots=.9, scuff=0, grime=0, ao=.7); f.coat('brim', '#ffc0cc', shade='#c04a90', hi='#fff2f2', shine=.2, scuff=0, grime=0, ao=.8); f.coat('siph', '#ff8fae', shade='#9a2f8e', hi='#fff0f0', shine=.3, scuff=0, grime=0, ao=.6); f.coat('maw', '#3a1a5e', shade='#1c0c34', light=0, scuff=0, grime=0)
f.coat('arm', '#ff6a9a', shade='#8a2a8e', hi='#ffe0ea', rim='#e07af0', shine=.30, dots=.9, scuff=0, grime=0, ao=.6); f.coat('batter', '#f2a63a', shade='#a8521e', hi='#ffe9a0', dots=.9, shine=.12, scuff=0, grime=0, ao=1.1); f.coat('foam', '#f2fbff', shade='#8fc4ec', hi='#ffffff', shine=.5, dots=.7, scuff=0, grime=0, ao=.7); f.coat('china', '#fbf6ea', shade='#8fa8d0', hi='#ffffff', shine=.5, scuff=0, grime=0); f.coat('tea', '#8fb86a', shade='#4a7a50', scuff=0, grime=0)
f.coat('wood', '#e08a3a', shade='#8a3a2a', hi='#ffd890', shine=.2, scuff=.2, grime=0); f.coat('bristle', '#fff0c0', shade='#c89a5a', scuff=0, grime=0); f.coat('lid', '#d83a78', shade='#7a1f70', hi='#ffc0d8', shine=.3, scuff=0, grime=0); f.coat('low', '#e8548a', shade='#7a1f70', hi='#ffc0d8', shine=.3, scuff=0, grime=0)


@f.under
def pattern(t):
    x, y, z = t.P.T; m = t.at('mantle'); t.fill(m * ss(-.02, -.05, z + .30 * (np.abs(x) - .30) * (np.abs(x) > .2) + .09), '#c63aa0'); n = t.noise(9, 2, 4); t.fill(m * ss(.60, .62, n + .10 * ss(1.2, 1.9, y)), '#b8309a'); t.fill(m * ss(.72, .74, n + .10 * ss(1.2, 1.9, y)), '#7a2490')
    for s in (-1, 1): d = np.hypot((x - s * .47) / .20, (y - 1.62) / .13); t.fill(m * (np.abs(x) > .24) * t.bands(np.hypot(x - s * .10, y - 1.60), .085, .34), '#ffa0b8'); _ = d
    k = t.at('skin'); t.fill(k * ss(.60, .62, t.noise(10, 2, 8)) * (z < .2), '#e0488e'); q = np.hypot(x, y - .76); t.fill(k * t.edge(q - .375) * (z > .05), '#c03a8e'); sp = t.at('siph'); t.fill(sp * t.bands(z, .055, .4), '#e8568e')
    a = t.at('arm'); t.fill(a * ss(.60, .62, t.noise(12, 2, 3)) * (t.N[:, 1] > .1), '#d8408a'); t.fill(a * ss(-.15, -.30, t.N[:, 1]), '#ffc8c0')                # pale belly, wine-red back


def sucker(cv): cv.put(cv.mask(ellipse((0, 0), 46, 46)), '#7a2470'); cv.put(cv.mask(ellipse((0, 0), 38, 38)), '#ffe4d0'); cv.put(cv.mask(ellipse((0, 0), 19, 19)), '#d0508e'); cv.put(cv.mask(ellipse((-4, -4), 12, 12)), '#7a2470')           # noqa: E302,E704


def wave_cup(cv):                                                                                                                # blue china: a fish, a wave, a knife and fork
    cv.brush([(-60, -20), (-40, -8), (-20, -20), (0, -8), (20, -20), (40, -8), (60, -20)], 6, '#2a7ad0', taper=(0, 0)); cv.shape([(-26, 12), (-6, 26), (16, 14), (32, 26), (30, 0), (16, 10), (-6, 0)], '#2a7ad0', 0); cv.put(cv.mask(ellipse((-12, 14), 3, 3)), '#ffffff')


@f.over
def drawings(t):
    for i, a in enumerate(AZ):
        for j, k in enumerate(np.linspace(.34, .93, 8)):                                                                         # suckers show on the outside, where one can see them
            c = arm(a, k); e = arm(a, min(k + .04, 1)) - arm(a, k - .04); e /= np.linalg.norm(e); o = np.cross(e, (0, 1, 0)); o /= np.linalg.norm(o); n = np.cross(o, e); n = n if n[1] > 0 else -n; o = o * (1 if j % 2 else -1); n = n * .9 + o * .55; r = np.interp(k, [0, 1], [.10, .03]); t.decal(tuple(c + n * r), tuple(n / np.linalg.norm(n)), np.interp(k, [.3, 1], [.060, .024]), sucker, on='arm', depth=.05)
    for s in (-1, 1):
        for j, k in enumerate(np.linspace(.22, .82, 9)):
            P = V3(*CPL) * V3(-s, 1, 1); q = k * (len(P) - 1); b = int(q); c = P[b] + (P[min(b + 1, len(P) - 1)] - P[b]) * (q - b); n = V3(s * .35 * (1 if j % 2 else -1), .1, 1); t.decal(tuple(c + n * .05), tuple(n / np.linalg.norm(n)), .042 - .014 * k, sucker, on='arm', depth=.06)
    t.stroke([(-.30, 1.045, .235), (-.16, 1.075, .345), (0, 1.085, .375), (.16, 1.075, .345), (.30, 1.045, .235)], .010, '#fff6f0', on='brim', depth=8)
    for s in (-1, 1): t.stroke([(s * .20, 1.20, .27), (s * .235, 1.34, .23), (s * .20, 1.50, .15)], .013, '#ffe0ea', on='mantle', depth=9); [t.stroke([(s * (.30 + .02 * i), .52 - .05 * i, .25), (s * (.355 + .012 * i), .55 - .05 * i, .14)], .006, '#8a2a8e', on='skin', depth=9) for i in range(3)]
    t.spots(16, .018, '#7a2490', on='mantle', seed=3); t.spots(10, .012, '#8a2a8e', on='skin', seed=6); t.spots(70, .008, '#a8521e', on='batter', seed=2); t.spots(40, .007, '#fff0b0', on='batter', seed=9)
    for a in (0, 120, 240): t.decal(tuple(up + rot((0, a, 0)) @ V3(0, .10, .115)), tuple(rot((0, a, 0)) @ V3(0, -.35, 1)), .17, wave_cup, on='china', depth=.06, bend=.9) if a != 240 else None
    t.stroke([up + (np.sin(b) * .128, .150, np.cos(b) * .128) for b in np.linspace(0, TAU, 20)], .005, '#ff7a3a', on='china', depth=3, taper=(0, 0)); [t.stroke([B + BR @ V3(np.sin(b) * .08, .31, np.cos(b) * .08), B + BR @ V3(np.sin(b) * .108, .42, np.cos(b) * .108)], .004, '#a86a3a', on='bristle', depth=5) for b in np.linspace(0, TAU, 15)[:-1]]


# ---- moves
SW = [(['m1', 'm2', 'm3'], 2.2, .26, .9), (['finL', 'finR'], 2.6, .25, .8), (['a%d2' % i for i in range(6)], 2.4, .3, .7), (['ring'], 5., .35, .4)]
HL, HR = V3(-.63, .90, .40), V3(.63, .90, .40)


def arms(p, lift=0., curl=0., t=0., amp=6., spread=0.):
    """lift: the root of every arm goes up; curl: the tip rolls up (+) or hangs (-); amp: how much they swim."""
    for i, a in enumerate(AZ):
        ax = V3(np.cos(np.radians(a)), 0, -np.sin(np.radians(a))); w = np.sin(t * TAU + i * 1.7) * amp; l = lift[i] if np.ndim(lift) else lift; c = curl[i] if np.ndim(curl) else curl
        p.turn('a%d0' % i, spin(ax, -l) @ spin((0, 1, 0), spread * np.sign(a))); p.turn('a%d1' % i, spin(ax, -c * .5 - w * .3)); p.turn('a%d2' % i, spin(ax, -c - w))
    return p


def hands(p, l, r, cup=(0, 0, 0), brush=(0, 0, 0)):
    p.ik('c0L', 'c1L', 'c2L', V3(*l), (-1, -.5, -.1), flat=False); p.ik('c0R', 'c1R', 'c2R', V3(*r), (1, -.5, -.1), flat=False); p.face('cup', rot(cup)); p.face('brush', rot(brush)); return p


def lids(p, a, b=None): p.rot('lid', a); p.rot('low', -(a if b is None else b)); return p


def gaze(p, yaw, pitch=0): p.rot('eye', pitch, yaw); return p


def mantle(p, bend, side=0., fat=1.):
    for i in range(4): p.rot('m%d' % i, bend * (.6 + .3 * i), 0, side * (.6 + .3 * i))
    p.size('m0', fat ** -.5 if fat < 1 else fat, 1, fat ** -.5 if fat < 1 else fat) if fat != 1 else None; return p


def fins(p, a): p.rot('finL', 0, a, -a * .5); p.rot('finR', 0, -a, a * .5); return p


def idle(p, t, u):
    b = wave(u, 1); p.move('body', y=.012 * b); p.squash('m0', 1 + .025 * b); lk = key(u, (0, 0), (.10, 26, 'ease'), (.34, 26), (.46, -24, 'ease'), (.72, -24), (.86, 0, 'ease'), (1, 0)); gaze(p, lk, 3 * wave(u, 2)); p.rot('head', 0, lk * .25, 3 * b); lids(p, 70 * bump(u, .38, .45) + 6 * b); mantle(p, 3 * wave(u, 1, .2), 4 * b); fins(p, 16 * wave(u, 2)); p.rot('siph0', 6 * wave(u, 2)); arms(p, 3 * b, 0, u, 14); hands(p, HL + (0, .02 * wave(u, 1, .1), 0), HR + (0, .02 * wave(u, 1, .6), 0), (0, 0, 5 * wave(u, 1, .3)), (0, 0, -5 * wave(u, 1, .3)))


f.clip('idle', 2.4, loop=True, fn=idle, follow=SW)
f.clip('move', 1.2, loop=True, fn=lambda p, t, u: (idle(p, t, u), p.move('body', y=.03 * wave(u, 2), x=.03 * wave(u))), events=[(.05, 'step')], follow=SW)


def spawn(p, t, u):                                                                                                              # plop, up, a drink spilled
    y = key(t, (0, -2.1), (.10, -2.1), (.42, .16, 'out'), (.62, -.06), (.80, 0)); p.move('body', y=y); q = 1 + .30 * bump(t, .1, .42) - .16 * bump(t, .40, .72); p.squash('head', q); mantle(p, -10 * bump(t, .1, .45) + 14 * bump(t, .4, .8), 0); lids(p, key(t, (0, 70), (.40, 70), (.52, -20, 'back'), (.9, 0))); arms(p, key(t, (0, 60), (.45, 50), (.75, 0, 'back')), key(t, (0, -60), (.45, -40), (.8, 0, 'back')), t); fins(p, 40 * bump(t, .3, .8)); hands(p, HL + (0, y, 0), HR + (0, y, 0), (0, 0, 30 * bump(t, .35, .8)), (0, 0, -30 * bump(t, .35, .8)))


f.clip('spawn', 1.0, fn=spawn, events=[(.12, 'open')], follow=SW, floor=None)


def hurt(p, t, u): k = hit(u); p.squash('head', 1 - .10 * k); p.rot('head', -12 * k, 8 * k); lids(p, 62 * k); mantle(p, -8 * k, 6 * k); p.move('ring', z=.12 * k, y=.05 * k); p.rot('ring', 0, 0, 25 * k); arms(p, 14 * k, 20 * k); hands(p, HL + (-.06 * k, .06 * k, 0), HR + (.06 * k, .06 * k, 0), (0, 0, 24 * k), (0, 0, -20 * k)); p.size('siph1', 1 + .4 * k, 1, 1 + .1 * k)                                                      # noqa: E302,E704


f.clip('hurt', .25, fn=hurt)
OFF = V3(0, -.315, .215)                                                                                                          # the monocle hangs on his nose


def limp(p, t, u, a=1., sway=1):                                                                                                  # monocle off, hood over to one side, arms hang
    w = wave(u) * sway; p.move('body', y=-.05 * a + .02 * wave(u, 2)); p.squash('head', 1 - .05 * a + .02 * wave(u, 2)); p.rot('head', 6 * a, 0, 7 * w); mantle(p, 9 * a, 24 * a + 4 * w, 1); fins(p, -26 * a); lids(p, -16 * a); p.move('ring', *(OFF * a)); p.rot('ring', 28 * a, 0, 12 * w); arms(p, -10 * a, -26 * a, u, 5); p.rot('siph0', 8 * a); p.size('siph1', 1 + .25 * a + .2 * wave(u, 2), 1 + .25 * a + .2 * wave(u, 2), 1)
    hands(p, HL + V3(-.14, -.44, .05) * a, HR + V3(.14, -.50, .05) * a, (20 * a, 0, 38 * a), (0, 0, -100 * a))


def look_(p, t, u): limp(p, t, u); gaze(p, 22 * wave(u, 1, .1), 6 * wave(u, 2))                                                  # noqa: E302,E704


f.clip('look', 1.6, loop=True, fn=look_, follow=SW)


def stun(p, t, u): limp(p, t, u, 1., 1.6); gaze(p, 26 * wave(u), 22 * wave(u, 1, .25))                                           # noqa: E302,E704


f.clip('stun', 1.4, loop=True, fn=stun, follow=SW)


def peek(p, t, u):                                                                                                               # periscope: flat hood, narrow eye, arms on the rim
    lk = key(u, (0, -26), (.30, -26), (.42, 26, 'back'), (.80, 26), (.94, -26, 'back'), (1, -26)); p.squash('head', .90); mantle(p, -20, 0); fins(p, -30); gaze(p, lk); p.rot('head', 0, lk * .5); lids(p, 26 + 3 * wave(u, 2)); arms(p, 8, 20, u, 8); hands(p, HL + (.06, -.26, .02), HR + (-.06, -.26, .02), (0, 0, 0), (0, 0, 10))


f.clip('peek', 1.2, loop=True, fn=peek, follow=SW)


def hidden(p, t, u):
    p.move('body', y=-.10); p.squash('head', .62); mantle(p, -24, 0); fins(p, -40); lids(p, 78); arms(p, -30, -40, u, 6); hands(p, V3(-.40, .36, .30), V3(.40, .36, .30), (0, 0, 0), (0, 0, 60))


f.clip('hidden', 1.2, loop=True, fn=hidden, follow=SW, floor=None)


def taunt(p, t, u):                                                                                                               # sips, tip of the arm out, looks at you over the rim
    a = key(t, (0, 0), (.30, 1, 'ease'), (.92, 1), (1.25, 0, 'ease')); s = bump(t, .45, .90); p.rot('head', -9 * a, -8 * a, -5 * a); mantle(p, -4 * a, 0); fins(p, 14 * a); lids(p, key(t, (0, 0), (.30, 42), (.86, 42), (.98, -8), (1.35, 0)), key(t, (0, 0), (.30, 20), (.90, 20), (1.2, 0))); p.rot('siph0', -34 * a, -8 * a); p.size('siph1', 1 - .3 * a + .12 * s * wave(u, 6), 1 - .3 * a, 1 + .5 * a); arms(p, 0, 10 * a, u, 10)
    hands(p, lerp(HL, (-.34, .47, .60), a), HR + (.06 * a, .10 * a, 0), (0 + 16 * s, 40 * a, 0), (0, 0, -24 * a + 10 * wave(u, 3) * a))


f.clip('taunt', 1.4, fn=taunt, follow=SW)
BACK = (V3(-.80, 1.12, .20), V3(.80, 1.12, .20))


def ink(p, k, s=0., al=0., ac=0.):
    """k 0..1: the hood fills like a bagpipe, the nose comes up and points."""
    K = max(k, 0); p.move('body', y=-.10 * K, z=-.07 * k); p.rot('head', -10 * k, 0, 1.5 * s); mantle(p, -5 * k, 0); p.size('m0', 1 + .34 * K, 1 - .10 * K, 1 + .34 * K); p.size('m1', 1 + .10 * K, 1, 1 + .10 * K); fins(p, 40 * k + 5 * s); lids(p, 20 * K, 26 * K); p.rot('siph0', -8 * k); p.size('siph1', 1 - .30 * K, 1 - .30 * K, 1 + .7 * K); arms(p, 34 * k + 2 * s + al, 34 * k + ac); hands(p, lerp(HL, BACK[0], k), lerp(HR, BACK[1], k), (0, 0, 18 * k), (0, 0, -30 * k)); return p


f.clip('tell_ink', .75, fn=lambda p, t, u: ink(p, key(t, (0, 0), (.12, -.14), (.48, 1, 'back'), (.75, 1)), tremble(t, .44, .54, .75)), follow=[(b, h, .7, g) for b, h, _, g in SW])


def do_ink(p, t, u):
    k = key(t, (0, 1), (.10, 1.12, 'in'), (.17, 0, 'in')); c = key(t, (.08, 0), (.16, 1, 'in'), (.30, 1), (.80, 0, 'ease')); r = np.exp(-max(t - .12, 0) * 7) * np.sin(max(t - .12, 0) * 44); ink(p, k, 0., -6 * c, -20 * c); p.move('body', y=-.03 * c, z=.06 * c - .05 * bump(t, .12, .4)); p.rot('head', 9 * c); mantle(p, 13 * c, 5 * r); p.size('m0', 1 - .26 * c, 1 + .16 * c, 1 - .26 * c); fins(p, -44 * c); lids(p, 46 * c, 30 * c)
    p.rot('siph0', -14 * c); p.size('siph1', 1 + .75 * c, 1 + .75 * c, 1 + .6 * c); K = max(k, 0); hands(p, HL + (BACK[0] - HL) * K + V3(.06, -.10, .10) * c, HR + (BACK[1] - HR) * K + V3(-.06, -.10, .10) * c, (0, 0, 18 * K - 12 * c), (0, 0, -30 * K + 14 * c))


f.clip('do_ink', .85, fn=do_ink, events=[(.12, 'fire')], follow=SW)


def die(p, t, u):                                                                                                                # goes down with his cup up
    s = bump(t, .0, .30); a = key(t, (.10, 0), (.45, 1, 'ease')); y = key(t, (0, 0), (.36, .02), (.95, -1.46, 'in'), (1.02, -1.5), (1.30, -1.5), (1.4, -2.0)); c = key(t, (.40, 0), (.70, 1), (1.02, 1), (1.30, 0, 'in')); p.move('body', y=y); p.squash('head', 1 + .12 * s - .30 * a); p.rot('head', -10 * s, 0, 12 * a); mantle(p, 8 * a, 44 * a); p.size('c0L', 1 + .22 * c); fins(p, 40 * s - 30 * a); lids(p, -20 * s + 20 * a, -20 * s); gaze(p, 0, -58 * a); p.move('ring', *(OFF * a)); p.rot('ring', 28 * a); arms(p, 40 * s, -30 * a + 40 * s)
    hands(p, lerp(HL + (-.05 * s, .15 * s, 0), (-.16, .62 - .72 * ramp(t, .62, .98), .10), ramp(t, .25, .60)) + (0, -1.0 * ramp(t, 1.10, 1.38) + .02 * np.sin(t * 40) * c, 0), HR + (.1 * s, y * .9 - .2 * a, 0), (0, 0, 8 * np.sin(t * 30) * c), (0, 0, -80 * a))


f.clip('die', 1.4, fn=die, events=dict(pop=.10, sink=.62, land=1.30), follow=SW[:2], floor=None)

f.hit('eye', 'sphere', .285, (0, 0, .02), 'weak'); f.hit('m0', 'capsule', (.41, .98), (0, .14, -.02)); f.hit('m2', 'sphere', .27, (0, .16, 0)); f.hit('m2', 'box', (1.40, .56, .24), (0, .08, -.02)); f.hit('cup', 'sphere', .20, (0, .10, .04), 'soft'); f.hit('body', 'box', (1.40, .42, 1.36), (0, .04, 0)); f.hit('c1L', 'capsule', (.13, .75), (0, .28, .1)); f.hit('c1R', 'capsule', (.13, .75), (0, .28, .1))
f.point('mouth', 'siph1', (0, .37, .56), model=True); f.point('eye', 'eye', (0, .765, .42), model=True)

if __name__ == '__main__': f.main()

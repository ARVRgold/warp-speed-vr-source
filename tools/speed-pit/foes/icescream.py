"""ICE SCREAM: the ghost of every ice cream that ever hit the floor. The cone is its hat now, the sauce its tears, and it is still upset. Spits scoops; when it howls you can see the cherry it choked on. Hit: a dent that runs back out."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))                                   # noqa: E401,E702
from foekit import *                                                                                                              # noqa: F401,F403
from foes._f2a import *                                                                                                           # noqa: F401,F403
import numpy as np

f = Foe('icescream', 'ICE SCREAM', 'Dropped once. Never got over it.', floor=2, size=1.6, radius=.34, height=1.6, tex=1024, pen=.0062, accent='#ff5a2a', stats=dict(hp=110, speed=2.6), aim='head', aimLimit=(40, 25), outline=.9, pitch=6.5, ground=False)
SH, EL, HA = np.array([-.205, .735, .03]), np.array([-.350, .600, .07]), np.array([-.440, .470, .17]); MY = .888                     # shoulder, elbow, hand (left); height of the mouth
AN = [k * TAU / 6 + .30 for k in range(6)]; LEN = [.02, .13, .06, .16, .04, .10]                                                    # the six long drips of the hem: where, how far they stop above the floor
f.bone('root', None, (0, 0, 0)); f.bone('body', 'root', (0, .62, 0)); f.bone('head', 'body', (0, .80, 0)); f.bone('jaw', 'head', (0, MY + .01, .10)); f.bone('cherry', 'head', (0, MY + .045, .120)); f.bone('ball', 'head', (0, MY - .005, .16)); f.bone('hat', 'head', (0, 1.165, -.015)); f.bone('hat1', 'hat', (.008, 1.36, -.045))
f.bone('dent', 'body', (0, .70, .12)); f.bone('hem', 'body', (0, .50, 0)); f.bone('hem1', 'hem', (0, .31, 0))
for k, a in enumerate(AN): f.bone('d%d' % k, 'hem1', (np.sin(a) * .20, .24, np.cos(a) * .19))
for s, S_ in ((-1, 'L'), (1, 'R')):
    m = np.array([-s, 1, 1]); f.bone('arm' + S_, 'body', SH * m); f.bone('fore' + S_, 'arm' + S_, EL * m); f.bone('hand' + S_, 'fore' + S_, HA * m); f.bone('eye' + S_, 'head', (s * .108, 1.030, .200))

# ---- head: a strawberry scoop with the ruffle the spoon leaves, two holes to be sad through, a mouth to say so
S = Sculpt(res=.0108, zone='berry', bone='head')
S.add(ell((0, .985, 0), (.283, .225, .262)))
for k in range(13): a = k * TAU / 13; r = 1 + .05 * np.sin(k * 2.7); S.add(ell((np.sin(a) * .235 * r, .845 + .012 * np.sin(k * 1.9), np.cos(a) * .215 * r), (.066, .044, .066)), .020)                             # the ruffle
for s in (-1, 1): S.cut(ell((s * .106, 1.028, .262), (.064, .082, .085), (0, 0, s * -20)), .016, 'hollow')
S.cut(ell((0, MY, .200), (.078, .046, .165)), .014, 'maw')
S.disp(lambda P: .011 * (noise(P, 13, 2, 3) - .5) + .007 * (noise(P, 34, 1, 5) - .5))
S.add(ell((0, 1.150, -.01), (.232, .060, .222)), .004, 'sauce')                                                                     # sauce: a lid of chocolate with long drops, two of them tears
for x, y, z, l, r in [(-.150, 1.13, .150, .10, .026), (-.030, 1.13, .222, .085, .026), (.060, 1.13, .214, .055, .022), (.172, 1.13, .130, .12, .026), (.235, 1.12, .0, .09, .024), (-.232, 1.12, -.01, .13, .025), (.13, 1.12, -.19, .13, .026), (-.10, 1.12, -.205, .10, .024), (.0, 1.12, -.225, .16, .024)]:
    n = np.array([x, 0, z]) / np.hypot(x, z); S.add(cone((x, y, z), (x + n[0] * .040, y - l, z + n[2] * .040), r * .72, r), .010, 'sauce')
for s in (-1, 1): S.add(cone((s * .128, .965, .222), (s * .150, .880 - .02 * s, .205), .013, .020), .006, 'sauce')
jaw_ = lambda V: ss(MY + .022, MY - .030, V[:, 1]) * ss(-.02, .10, V[:, 2]) * ss(.25, .13, np.abs(V[:, 0]))                         # noqa: E731
f.sculpt('head', S, tris=2150, weights=lambda V: (lambda j: dict(head=1 - j, jaw=j))(jaw_(V)), maxedge=.075)

# ---- a waffle cone for a hat, tip bent; a wafer stuck in beside it
prof = [(0, 1.150), (.190, 1.150), (.216, 1.156), (.222, 1.176), (.216, 1.196), (.198, 1.200), (.158, 1.290), (.118, 1.380), (.078, 1.470), (.038, 1.555), (0, 1.600)]
f.add('cone', turned(prof, 16, edge=50).warp(lambda V: V + np.stack([.030 * ss(1.25, 1.6, V[:, 1]) ** 1.5, 0 * V[:, 0], -.015 - .150 * ss(1.22, 1.6, V[:, 1]) ** 1.6], 1)), 'waffle', Chain(['hat', 'hat1'], (.03, 1.60, -.16)), line=1.)
f.add('wafer', pipe([(.150, 1.10, -.10), (.265, 1.43, -.165)], .034, 9, 2, cap='flat', smooth=False), 'wafer', 'head', line=.9)

# ---- the cherry in its throat; the scoop it is about to give you
f.add('cherry', merge(globe((0, MY + .012, .125), (.036, .034, .036), 9, 7), pipe([(0, MY + .040, .125), (.004, MY + .062, .118)], .006, 4, 2)), 'cherry', 'cherry', line=.7, contact=0, glow=.9)
S = Sculpt(res=.0105, zone='mint', bone='ball'); S.add(ell((0, MY - .005, .16), (.082, .078, .082))); S.disp(lambda P: .010 * (noise(P, 24, 2, 9) - .5)); f.sculpt('ball', S, tris=240, weights='ball', line=.8, contact=0)
for s, S_ in ((-1, 'L'),): f.add('pupilL', globe((-.106, 1.022, .215), (.0245, .029, .0245), 10, 6), 'pupil', 'eyeL', line=.3, contact=0, glow=1.)
f.mirror('pupilL')

# ---- body: mint on vanilla, and the vanilla has given up
S = Sculpt(res=.0118, zone='mint', bone='body')
S.add(ell((0, .690, 0), (.242, .160, .226)))
for k in range(11): a = k * TAU / 11 + .2; S.add(ell((np.sin(a) * .205, .585 + .010 * np.sin(k * 2.3), np.cos(a) * .192), (.064, .040, .064)), .020)
S.keep(plane((0, 1, 0), .800), .02).add(cone((0, .52, 0), (0, .30, 0), .185, .215), .020, 'vanilla')
for k, a in enumerate(AN): c, l = np.array([np.sin(a), 0, np.cos(a)]), LEN[k]; S.add(cone(c * .165 + (0, .36, 0), c * .205 + (0, .22, 0), .085, .062), .035, 'vanilla').add(cone(c * .205 + (0, .22, 0), c * .220 + (0, l + .036, 0), .050, .034), .025, 'vanilla')
for k, a in enumerate(AN): b = a + TAU / 12; S.add(cone((np.sin(b) * .175, .33, np.cos(b) * .165), (np.sin(b) * .205, .205 - .03 * (k % 2), np.cos(b) * .195), .055, .030), .030, 'vanilla')
S.cut(ell((0, .10, 0), (.150, .200, .140)), .02, 'under'); S.disp(lambda P: (.010 * (noise(P, 13, 2, 3) - .5) + .006 * (noise(P, 34, 1, 5) - .5)) * ss(.30, .55, P[:, 1]))


def bodyw(V):
    """Mint sits on the body, the vanilla hangs from it, the long drips swing by themselves."""
    y = V[:, 1]; a = ss(.62, .46, y); b = ss(.44, .27, y); c = ss(.27, .15, y); e = (1 - a) * ss(.02, .10, V[:, 2]) * ss(.20, .11, np.abs(V[:, 0])) * ss(.53, .62, y); w = dict(body=1 - a - e, dent=e, hem=a * (1 - b), hem1=a * b * (1 - c)); q = np.stack([np.exp(-((V[:, 0] - np.sin(k) * .21) ** 2 + (V[:, 2] - np.cos(k) * .2) ** 2) / .006) for k in AN], 1); q /= q.sum(1, keepdims=True) + 1e-9
    for k in range(6): w['d%d' % k] = a * b * c * q[:, k]
    return w


f.sculpt('body', S, tris=2150, weights=bodyw, wobble=lambda V: .4 * ss(.45, .1, V[:, 1]), maxedge=.12)

# ---- arms that run down themselves
S = Sculpt(res=.0100, zone='vanilla', bone='armL')
S.add(cone(SH + (.03, .01, 0), EL, .060, .044)).add(cone(EL, HA, .044, .040), .02).add(ell(HA + (-.012, -.012, .018), (.050, .044, .050)), .02)
for d, l in [((-.050, -.085, .055), .016), ((-.010, -.110, .070), .017), ((.036, -.080, .062), .015)]: S.add(cone(HA + (-.01 + d[0] * .4, -.02, .03), HA + d, .021, l), .012).add(ell(HA + d, (l * 1.25,) * 3), .008)
for q, l in [(.35, .075), (.8, .055)]: p_ = SH + (EL - SH) * q; S.add(cone(p_ + (0, -.03, 0), p_ + (-.004, -.045 - l, 0), .026, .016), .02)
p_ = EL * .45 + HA * .55; S.add(cone(p_ + (0, -.02, 0), p_ + (0, -.110, 0), .024, .015), .018)
f.sculpt('armL', S, tris=560, weights=lambda V: (lambda t, q: dict(body=(1 - q) * .0, armL=1 - ss(.34, .46, t), foreL=ss(.34, .46, t) * (1 - ss(.72, .84, t)), handL=ss(.72, .84, t)))(np.clip((SH[0] + .03 - V[:, 0]) / (SH[0] + .03 - HA[0]) * .80, 0, 1), 0), line=.95, contact=.4, maxedge=.09); f.mirror('armL')

# ---- sprinkles
rng = np.random.default_rng(3); SP = []
for i in range(11): a = [-.9, -.55, -.2, .25, .6, .95, 1.6, 2.3, 3.1, 3.9, 4.6][i]; r = rng.uniform(.150, .205); SP.append(pipe([(-.018, 0, 0), (.018, 0, 0)], .0085, 5, 2, cap='round', smooth=False).at((np.sin(a) * r, 1.204 - (r / .232) ** 2 * .036, np.cos(a) * r * .95 - .01), (0, rng.uniform(0, 180), 0)))
f.add('sprinkles', same(SP), 'sprinkle', 'head', line=.45, contact=.3)

# ---- colors
f.coat('berry', '#ff86ae', shade='#c03a7e', hi='#ffe0ea', shine=.30, light=1., dots=.8, grime=0, scuff=0, crease=.5); f.coat('mint', '#8fe8c0', shade='#3a9a98', hi='#eafff2', shine=.30, light=1., dots=.8, grime=0, scuff=0, crease=.5); f.coat('vanilla', '#fff0c0', shade='#c99ac0', hi='#ffffff', shine=.45, light=.8, dots=.7, grime=0, scuff=0, crease=.4); f.coat('under', '#b48ab8', shade='#6a4a8a', light=0, grime=0, scuff=0)
f.coat('sauce', '#6a2a1a', shade='#2e1018', hi='#ffc890', shine=.95, light=.7, grime=0, scuff=0, crease=.3); f.coat('hollow', '#1c0f2a', shade='#0c0716', light=0, dots=0, grime=0, scuff=0, crease=0); f.coat('maw', '#d8261c', shade='#5a0c24', light=0, glow=.55, dots=.5, grime=0, scuff=0, crease=0, ao=.6); f.coat('cherry', '#ff3a1a', shade='#e01a1a', hi='#ffd080', shine=.9, glow=.9, light=.6, dots=0, ao=0, grime=0, scuff=0)
f.coat('waffle', '#e8a04a', shade='#a0501e', hi='#ffdc98', shine=.12, light=.9, grime=0, scuff=.1); f.coat('wafer', '#f0b860', shade='#b0602a', shine=.15, light=.6, grime=0, scuff=0); f.coat('pupil', '#7ff4ff', shade='#2ac8f0', hi='#ffffff', shine=.6, glow=1., light=0, dots=0, ao=0, grime=0, scuff=0); f.coat('sprinkle', '#ffffff', shade='#c0b0d0', shine=.4, light=.4, grime=0, scuff=0)


@f.under
def flavors(t):
    x, y, z = t.P.T; b, m, v = t.at('berry'), t.at('mint'), t.at('vanilla'); n = t.noise(7, 2, 2)
    t.fill(b * ss(.60, .66, n), '#ffa8c6'); t.fill(b * ss(.72, .75, t.noise(24, 1, 5)), '#e8386a'); t.fill(b * ss(.80, .82, t.noise(24, 1, 5)), '#b81c50')                                  # fruit
    t.fill(m * ss(.60, .66, n), '#b4f4d8'); t.fill(m * ss(.73, .755, t.noise(21, 1, 8)), '#4a2018')                                                                                        # chips
    t.fill(v * ss(.80, .83, t.noise(70, 1, 4)), '#a87848'); k = np.sin(np.arctan2(x, z) * 7 + 3 * t.noise(5, 2, 9)); h = np.hypot(x, z) < .34; e = .30 + .12 * np.sin(np.arctan2(x, z) * 3.5 + 1) + .05 * t.noise(8, 2, 6); t.fill(v * h * t.edge((.62 - k) * .03) * t.edge(e - .02 - y), '#e06a9a'); t.fill(v * h * t.edge((.70 - k) * .03) * t.edge(e - y), '#ff9cc0'); k2 = np.sin(np.arctan2(x, z) * 7 + 3 * t.noise(5, 2, 9) + 2.6); e2 = .38 + .06 * np.sin(np.arctan2(x, z) * 5); t.fill(v * h * t.edge((.70 - k2) * .03) * t.edge(e2 - .02 - y), '#4ab8a0'); t.fill(v * h * t.edge((.77 - k2) * .03) * t.edge(e2 - y), '#98ecc8')          # the scoops above run into it
    w = t.at('waffle'); a = np.arctan2(x - .03 * ss(1.25, 1.6, y), z + .015 + .15 * ss(1.22, 1.6, y) ** 1.6); h = np.maximum(1.62 - y, .02); p_, q_ = a / TAU * 10 + np.log(h) * 2.6, a / TAU * 10 - np.log(h) * 2.6; hr = np.hypot(x, z + .03); e = np.minimum(np.abs(np.mod(p_, 1) - .5), np.abs(np.mod(q_, 1) - .5)); up = (y > 1.202)
    t.fill(w * up * ss(.17, .10, e), '#a85a20'); t.fill(w * up * ss(.075, .045, e), '#ffcf80'); _ = hr
    t.fill(w * ~up * t.line(np.mod(a / TAU * 34, 1) - .5, .16) * (y > 1.157) * (y < 1.196) * .0, '#a85a20')
    q = t.at('wafer'); d = np.array([.115, .33, -.065]); d /= np.linalg.norm(d); L = t.P - (.150, 1.10, -.10); s = L @ d; o = np.cross(d, (0, 0, 1.)); an = np.arctan2(L @ o, L @ np.cross(d, o)); t.fill(q * ss(.32, .38, np.abs(np.mod(an / TAU * 2 + s * 14, 1) - .5)) * (s < .345), '#6a2a1a')
    t.fill(t.at('maw') * ss(.15, .05, z), '#ff8a2a')


@f.over
def print_(t):
    c = t.at('sprinkle'); i = np.floor((np.arctan2(t.P[:, 0], t.P[:, 2]) + np.pi) / TAU * 11 * 1.7).astype(int) % 5
    for k, col in enumerate(['#ff4a3a', '#3ad0f0', '#ffe03a', '#ffffff', '#7ae05a']): t.fill(c * (i == k) * .92, col)
    for s in (-1, 1): t.stroke([(s * .045, 1.075, .235), (s * .095, 1.112, .215), (s * .165, 1.085, .17)], .0085, INK, taper=(.6, .4), on='berry', depth=8)                              # sad brows in ink
    t.stroke([(-.105, MY + .040, .25), (-.050, MY + .062, .27), (.050, MY + .062, .27), (.105, MY + .040, .25)], .005, '#c03a7e', taper=(.4, .4), on='berry', depth=8)


# ---- rig helpers
V3 = lambda *v: np.array(v, float)                                                                                                # noqa: E731
IL, IR = V3(-.40, .60, .27), V3(.42, .55, .25)


def arms(p, L, R, pitch=(0, 0)):
    q = p.c[p.sk.i('body'), 6]
    if q > 1.12: p.size('armL', q ** -1.1).size('armR', q ** -1.1)
    for S_, s, h, a in (('L', -1, L, pitch[0]), ('R', 1, R, pitch[1])): p.ik('arm' + S_, 'fore' + S_, 'hand' + S_, p.where('body', h), (s * .9, -.5, -.4), flat=False); p.rot('hand' + S_, a)
    return p


def mouth(p, k, wide=1., cherry=0.):
    """0: the small o of a sob; 1: the whole howl."""
    p.move('jaw', y=-.200 * k, z=.030 * k).size('jaw', 1 + .55 * k * wide, 1 + .25 * k, 1 + .10 * k).move('cherry', y=-.045 * k, z=.02 * k).size('cherry', .8 + .7 * k).move('dent', y=-.02 * k, z=-.20 * min(1., k * 1.4)); p.rot('cherry', 0, 0, cherry); return p


def drift(p, u, a=1.):
    for k in range(6): p.rot('d%d' % k, 9 * a * wave(u, 1, k / 6), 0, 9 * a * wave(u, 1, k / 6 + .25)).size('d%d' % k, 1, 1 + .10 * a * wave(u, 1, k * .37), 1)
    return p


SW = [(['hem', 'hem1'], 1.8, .35), (['hat', 'hat1'], 4.2, .5, .32)]; noball = lambda p: vanish(p, 'ball')                            # noqa: E731


def idle(p, t, u):
    noball(p); p.move('root', y=.035 + .035 * wave(u, 1)); drift(p, u); mouth(p, .10 + .06 * wave(u, 2)); p.rot('head', 4 + 3 * wave(u, 1, .2), 0, 5 * wave(u, 1, .1)).rot('body', 0, 0, -3 * wave(u, 1, .05)).squash('body', 1 + .025 * wave(u, 1, .35)); p.size('eyeL', 1 - .75 * bump(u, .5, .58)).size('eyeR', 1 - .75 * bump(u, .5, .58)); p.rot('hem', 0, 8 * wave(u, 1, .2))
    arms(p, IL + (0, .025 * wave(u, 1, -.1), 0), IR + (0, .025 * wave(u, 1, .1), 0), (10 * wave(u, 1), 10 * wave(u, 1, .2)))


f.clip('idle', 2.0, loop=True, fn=idle, follow=SW)


def glide(p, t, u):
    """Leans into it, hem behind, both hands ahead."""
    noball(p); p.move('root', y=.030 + .030 * wave(u, 1)); drift(p, u, .8); mouth(p, .18 + .08 * wave(u, 2)); p.rot('body', 15, 0, 4 * wave(u)).rot('head', -10, 0, -6 * wave(u, 1, .1)).rot('hem', 14 + 5 * wave(u, 1, .3)).rot('hem1', 20 + 8 * wave(u, 1, .15)); p.squash('body', 1 + .02 * wave(u, 2))
    arms(p, V3(-.27, .72, .34 + .02 * wave(u)), V3(.27, .70, .35 + .02 * wave(u, 1, .4)), (-30 + 14 * wave(u), -30 + 14 * wave(u, 1, .4)))


f.clip('move', 1.2, loop=True, fn=glide, follow=SW)


def plop(p, t, u):
    """Falls the way it died: cone up. Splats. Gets up again, offended."""
    noball(p); k = float(key(t, (0, 0.), (.26, 1., 'in'))); q = float(key(t, (.26, 0.), (.32, 1., 'out'), (.52, .85), (.86, 0., 'back'))); p.move('root', y=1.5 * (1 - k)); st = 1.12 - .12 * k if t < .26 else 1.; p.move('body', y=-.44 * q).size('body', st ** -.5 * (1 + .75 * q), st * (1 - .74 * q), st ** -.5 * (1 + .75 * q)).size('head', 1 / (1 + .60 * q), 1 / (1 - .60 * q), 1 / (1 + .60 * q)).move('head', y=-.02 * q)
    mouth(p, .5 * bump(t, .5, 1.05)); drift(p, u * 2, .6); p.rot('head', 0, 0, 8 * bump(t, .3, .55)); arms(p, IL + V3(-.02, .20, -.10) * max(1 - ramp(t, .2, .3), 0) + V3(0, -.05, 0) * q, IR + V3(.02, .20, -.10) * max(1 - ramp(t, .2, .3), 0) + V3(0, -.05, 0) * q)


f.clip('spawn', 1.1, fn=plop, events=dict(land=.26), follow=SW)


def dent(p, t, u): q = bump(t, -.05, .25) * (t > 0); noball(p); mouth(p, .10 + .5 * q); p.rot('body', -12 * q).rot('head', -14 * q, 10 * q).size('head', 1 + .14 * q, 1 - .16 * q, 1 - .10 * q).size('eyeL', 1 + .5 * q).size('eyeR', 1 + .5 * q); arms(p, IL + V3(-.02, .12, -.10) * q, IR + V3(.02, .12, -.10) * q)


f.clip('hurt', .25, fn=dent)


def soft(p, t, u):
    """Too warm: it sags to one side and has to be collected again."""
    noball(p); s = wave(u); p.move('root', y=.01).size('body', 1.12 + .03 * wave(u, 2), .84 - .04 * wave(u, 2), 1.12 + .03 * wave(u, 2)).move('body', y=-.05); p.rot('body', 7 * wave(u, 1, .25), 0, 9 * s).rot('head', 10 * wave(u, 1, .2) + 4, 0, 14 * wave(u, 1, -.08)); drift(p, u, 1.5); mouth(p, .30 + .06 * wave(u, 2), .8, 20 * s)
    for S_, a in (('L', 0), ('R', .5)): p.move('eye' + S_, .020 * wave(u, 2, a), .024 * wave(u, 2, a + .25))
    arms(p, V3(-.36, .42, .16), V3(.36, .42, .16), (20 * s, -20 * s))


f.clip('stun', 1.6, loop=True, fn=soft, follow=SW)


def boo(p, t, u):
    """Peekaboo, with hands that do not cover anything any more."""
    noball(p); k = ramp(t, 0, .22) * ramp(t, .60, .50); b = float(key(t, (.52, 0.), (.66, 1., 'back'), (.95, 1.), (1.25, 0.))); p.move('root', y=.03 + .08 * b).rot('head', 14 * k - 10 * b).rot('body', 6 * k - 6 * b).squash('body', 1 - .08 * k + .14 * b); mouth(p, .05 + .75 * b, 1.25); p.size('eyeL', 1 + .7 * b).size('eyeR', 1 + .7 * b); drift(p, u * 2, 1 + b)
    arms(p, IL * (1 - k - b) + V3(-.10, .98, .33) * k + V3(-.56, .98, .16) * b, IR * (1 - k - b) + V3(.10, .98, .33) * k + V3(.56, .98, .16) * b, (-70 * k - 40 * b, -70 * k - 40 * b))


f.clip('taunt', 1.25, fn=boo, follow=SW)


def splat(p, t, u, thin=1., late=0.):
    """What every dropped cone comes to. thin: how flat; late: how slowly it runs."""
    noball(p); a = bump(t, 0, .22 + late); h = float(key(t, (.10, 0.), (.38 + late * 2, 1., 'in' if late == 0 else 'ease'))); w = ramp(t, .36 + late, .8 + late * 2); q = h; p.move('root', y=.04 * (1 - h)); mouth(p, .7 * a + .25 * (1 - h) + .12 * h); p.rot('head', -10 * a)
    p.move('body', y=-(.62 - .060 * thin) * q).size('body', 1 + (.75 + .35 * w) * q, 1 - (.86 + .06 * (1 - thin) * 0 + .05 * w * (1 - thin) + .03 * thin * w) * q, 1 + (.75 + .35 * w) * q); g = 1 + (.75 + .35 * w) * q; v = 1 - (.86 + .05 * w * (1 - thin) + .03 * thin * w) * q; fl = ramp(t, .30 + late, .55 + late * 2) * (.42 if thin < .8 else .74)
    p.size('head', 1.12 / g ** (1 - .35 * fl), 1 / v * (1 - fl), 1.12 / g ** (1 - .35 * fl)).move('head', y=.0); hs = 1.12 * g ** (.35 * fl); p.size('hat', 1 / hs, 1 / max(1 - fl, .05), 1 / hs).rot('hat', 9 * w, 0, 17 * w); p.move('eyeL', -.02 * h, -.03 * h).move('eyeR', .02 * h, .01 * h).size('eyeL', 1 - .85 * w).size('eyeR', 1 - .85 * w); [p.size('d%d' % k, 1 + .5 * h, .3 + .7 * (1 - h), 1 + .5 * h) for k in range(6)]
    arms(p, IL * (1 - h) + V3(-.42, .55, .20) * h + V3(0, .3, 0) * a, IR * (1 - h) + V3(.42, .52, .16) * h + V3(0, .3, 0) * a)


f.clip('die', 1.3, fn=lambda p, t, u: splat(p, t, u, .3), events=dict(land=.38), follow=SW[1:]); f.clip('melt', 1.4, fn=lambda p, t, u: splat(p, t, u, 1., .12), events=dict(land=.62), follow=SW[1:])


def phase(p, t, u):
    """Thin as mist: a long thread of ice cream that fits through any crack. The last picture is held."""
    noball(p); k = float(key(t, (0, 0.), (.22, 1., 'back'))); s = np.sin(t * 9); p.move('root', y=.03).size('body', 1 - .68 * k, 1 + .34 * k, 1 - .68 * k).size('head', 1 + .25 * k, 1, 1 + .25 * k); p.rot('body', 0, 40 * k * (t < 9) * 0 + 6 * s * k, 5 * s * k).rot('hem', 10 * k, 30 * k, -9 * s * k).rot('hem1', 14 * k, 40 * k, -12 * s * k).rot('head', -6 * k, 0, -6 * s * k); mouth(p, .3 * k + .1, .6); p.size('eyeL', 1 + .5 * k).size('eyeR', 1 + .5 * k); drift(p, t * .8, 1 + k)
    arms(p, IL * (1 - k) + V3(-.30, 1.05, .10) * k, IR * (1 - k) + V3(.30, 1.05, .10) * k, (-60 * k, -60 * k))


f.clip('phase', .8, fn=phase, follow=SW)


# ---- a scoop in the face
def chew(p, t, u, hold=None):
    """It gathers one up inside: cheeks like a trumpet player, then you can see the thing."""
    t = t if hold is None else hold; k = ramp(t, .02, .26); g = float(key(t, (.18, .01), (.46, 1.06, 'back'))); tr = np.sin(t * 56) * ramp(t, .44, .48) * ramp(t, .64, .56); p.move('root', y=.02); p.rot('body', -13 * k).rot('head', -4 * k + 1.5 * tr).size('head', 1 + .20 * k, 1 - .02 * k, 1 + .13 * k).squash('body', 1 - .07 * k); mouth(p, .10 + .26 * k, 1.5); p.move('cherry', z=-.10 * k); p.c[p.sk.i('ball'), 6:] = g; p.move('ball', y=-.030 * k, z=.045 * g); p.size('eyeL', 1 - .45 * k).size('eyeR', 1 - .45 * k); drift(p, u, .8)
    return IL * (1 - k) + V3(-.56, .86, .02) * k, IR * (1 - k) + V3(.56, .86, .02) * k, (-50 * k, -50 * k), k


f.clip('tell_scoop', .65, fn=lambda p, t, u: arms(p, *chew(p, t, u)[:3]), follow=SW)


def spit(p, t, u):
    g = ramp(t, .10, 0); s = float(key(t, (0, 0.), (.09, 1., 'snap'), (.22, 1.), (.55, 0.))); e = ramp(t, .1, .5)
    if t < .10:
        L, R, a, _ = chew(p, 0, 0, .65); p.rot('body', 34 * s).rot('head', 6 * s).move('ball', z=.40 * s ** 2, y=.02 * s); arms(p, L * g + V3(-.46, .66, -.16) * (1 - g), R * g + V3(.46, .66, -.16) * (1 - g), a); return
    noball(p); p.move('root', y=.02).rot('body', 21 * s).rot('head', 2 * s).move('body', z=.06 * s); mouth(p, .10 + .34 * s, .5); p.size('head', 1 - .06 * s, 1 + .03 * s, 1 + .10 * s); w = 1 - e; arms(p, IL * e + V3(-.46, .66, -.16) * w, IR * e + V3(.46, .66, -.16) * w, (-50 * w, -50 * w)); drift(p, u, .8)


f.clip('do_scoop', .75, fn=spit, events=dict(fire=.08), follow=SW)


# ---- the howl: hands to its cheeks, twice as tall as it was; then all of it at once
TL, TR = V3(-.255, .90, .20), V3(.255, .90, .20)


def inhale(p, t, u, hold=None):
    t = t if hold is None else hold; k = float(key(t, (0, 0.), (.34, 1., 'back'))); tr = np.sin(t * 50) * ramp(t, .40, .46) * ramp(t, .76, .68); noball(p); p.move('root', y=.02 + .05 * k); p.size('body', 1 - .15 * k, 1 + .20 * k, 1 - .15 * k).size('head', 1 + .10 * k, 1 + .02 * k, 1 + .10 * k).rot('body', -12 * k, 0, 1.2 * tr).rot('head', -8 * k, 0, 2 * tr); mouth(p, .10 + .55 * k, .55, 8 * tr); p.size('eyeL', 1 + .8 * k).size('eyeR', 1 + .8 * k); drift(p, u, 1 + k); return k


f.clip('tell_howl', .8, fn=lambda p, t, u: (lambda k: arms(p, IL * (1 - k) + TL * k, IR * (1 - k) + TR * k, (-80 * k, -80 * k)))(inhale(p, t, u)), follow=SW)


def howl(p, t, u):
    noball(p); s = float(key(t, (0, 0.), (.10, 1., 'snap'), (.78, 1.), (1.15, 0.))); g = ramp(t, .09, 0); tr = np.sin(t * 74) * s * ramp(t, .04, .1); p.move('root', y=.07 * g + .03 * s); p.size('body', 1 - .15 * g + .10 * s, 1 + .20 * g - .02 * s, 1 - .15 * g + .10 * s).size('head', 1 + .10 * g + .12 * s, 1 + .02 * g + .02 * s, 1 + .10 * g + .12 * s).rot('body', -12 * g + 22 * s, 0, 1.4 * tr).rot('head', -8 * g - 10 * s, 0, 2.2 * tr)
    mouth(p, .10 + .55 * g + 1.05 * s + .05 * tr, .55 * g + 1.0 * s, 16 * tr); p.size('eyeL', 1 + .8 * g - .55 * s).size('eyeR', 1 + .8 * g - .55 * s); drift(p, u * 3, 1 + s); p.rot('hem', 18 * s).rot('hem1', 22 * s); w = max(0., 1 - g - s); arms(p, TL * g + IL * w + V3(-.58, .78, -.10 + .02 * tr) * s, TR * g + IR * w + V3(.58, .78, -.10 - .02 * tr) * s, (-80 * g - 50 * s, -80 * g - 50 * s))


f.clip('do_howl', 1.15, fn=howl, events=dict(strike=.10), follow=SW)

f.hit('head', 'sphere', .285, (0, .175, 0)); f.hit('jaw', 'sphere', .125, (0, -.06, .13), 'weak', when='open'); f.hit('body', 'capsule', (.25, .62), (0, -.06, 0)); f.hit('hem1', 'box', (.52, .34, .50), (0, -.12, 0)); f.hit('hat', 'capsule', (.13, .42), (.01, .19, -.05)); f.hit('foreL', 'capsule', (.085, .34), (-.05, -.09, .06)); f.hit('foreR', 'capsule', (.085, .34), (.05, -.09, .06))
f.point('mouth', 'head', (0, MY - .03, .30), model=True); f.point('cherry', 'cherry', (0, MY + .01, .125), model=True)

if __name__ == '__main__': f.main()

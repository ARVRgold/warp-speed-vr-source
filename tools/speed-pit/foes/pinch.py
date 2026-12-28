"""PINCH: a blue lobster who works the door. Velvet rope for a belt, an earpiece, his mother on one claw. The shell is closed in front and open at the back like a hospital gown. Proud of: the front. Hit: nothing, unless you are behind him."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))                                                    # noqa: E401,E702
from _f2b import *                                                                                                                # noqa: F401,F403

f = Foe('pinch', 'PINCH', 'You are not on the list. You are on the menu.', floor=2, size=1.9, radius=.55, height=1.9, tex=2048, pen=.0074, accent='#ff5a2a', stats=dict(hp=310, speed=1.7), stride=.78, stance='body rx3', aim='head', aimLimit=(35, 20), outline=1.2, pitch=7)
f.bone('root', None, (0, 0, 0)); f.bone('hips', 'root', (0, .66, -.05)); f.bone('body', 'hips', (0, .86, -.02)); f.bone('head', 'body', (0, 1.38, .06)); f.bone('jaw', 'head', (0, 1.44, .04))
TL = V3((0, .64, -.22), (0, .575, -.42), (0, .45, -.61), (0, .305, -.77), (0, .19, -.93), (0, .11, -1.32))
for i in range(5): f.bone('tail%d' % i if i < 4 else 'fan', ('tail%d' % (i - 1)) if i else 'hips', TL[i])
SH, EL, WR = V3(-.43, 1.22, .02), V3(-.74, .98, .06), V3(-.66, .92, .44)
LEGS = {}
for s, S_ in ((-1, 'L'), (1, 'R')):
    m = V3(-s, 1, 1); f.bone('stalk' + S_, 'head', (s * .105, 1.58, .16)); f.bone('ant0' + S_, 'head', (s * .17, 1.535, .21)); f.bone('ant1' + S_, 'ant0' + S_, (s * .40, 1.86, .08))
    f.bone('arm' + S_, 'body', SH * m); f.bone('fore' + S_, 'arm' + S_, EL * m); f.bone('claw' + S_, 'fore' + S_, WR * m); f.bone('pin' + S_, 'claw' + S_, (s * .55, .92, .84))
    for k, (h, n, a) in enumerate((((-.19, .66, .08), (-.46, .56, .20), (-.50, .0, .34)), ((-.21, .65, -.16), (-.50, .55, -.24), (-.56, .0, -.34)))): f.bone('leg%d%s' % (k, S_), 'hips', V3(*h) * m); f.bone('shin%d%s' % (k, S_), 'leg%d%s' % (k, S_), V3(*n) * m); LEGS['%d%s' % (k, S_)] = V3(*a) * m

# ---- the body: closed in front, open at the back
S = Sculpt(res=.0125, zone='shell', bone='body'); S.add(ell((0, 1.10, .0), (.445, .335, .320))).add(ell((0, .84, -.03), (.300, .24, .255)), .09).add(ell((0, .66, -.06), (.255, .16, .235)), .06).add(ell((0, 1.335, .03), (.270, .13, .215)), .07)
S.pair(ell((-.40, 1.235, .0), (.155, .140, .175), (0, 0, 20)), .035).add(ell((0, 1.52, .085), (.222, .158, .235)), .045, 'shell', 'head').add(ell((0, 1.60, .215), (.185, .048, .095), (-8, 0, 0)), .03, 'shell', 'head').add(ell((0, 1.415, .185), (.215, .078, .180)), .022, 'shell', 'jaw').add(cone((0, 1.585, .28), (0, 1.665, .52), .046, .008), .03, 'shell', 'head')
S.cut(extrude((0, 1.468, .28), [(-.185, -.030), (-.10, .004), (0, .016), (.10, .004), (.185, -.030), (.10, -.014), (0, -.004), (-.10, -.014)], .20, .010), .006, 'maw', 'head')
S.cut(ell((0, 1.06, -.40), (.205, .36, .20)), .02, 'flesh', 'body').add(tube([(0, 1.36, -.20), (0, 1.16, -.235), (0, .96, -.215), (0, .78, -.215)], [.05, .066, .06, .05], 14), .06, 'flesh', 'body')
for y in (.755, .885, 1.005): S.groove(plane((0, 1, -.10), y), .014, .010)
S.groove(plane((0, 1, .35), 1.30), .012, .010)
S.disp(lambda P: .010 * np.abs(np.sin(P[:, 0] * 9.5)) * ss(.98, .9, P[:, 1]) * (P[:, 2] > 0))
f.sculpt('trunk', S, tris=3500, weights=lambda V: (lambda h, j, k: dict(jaw=j, head=(1 - j) * h, body=(1 - j) * (1 - h) * k, hips=(1 - j) * (1 - h) * (1 - k)))(ss(1.33, 1.45, V[:, 1]), ss(.06, .14, V[:, 2]) * ss(1.462, 1.446, V[:, 1] + .9 * V[:, 0] ** 2) * ss(1.325, 1.36, V[:, 1]), ss(.70, .86, V[:, 1])))
f.add('tusks', merge(*[horn((x, 1.435 - .5 * x * x, .345 - 1.6 * x * x), (x * 1.12, 1.435 + h, .372 - 1.6 * x * x), r, (0, 0, .012), 6, 4, .8) for x, h, r in ((-.125, .105, .028), (.125, .105, .028), (-.060, .055, .021), (.060, .055, .021), (0, .042, .019))]), 'tooth', 'jaw', line=.8, contact=.5)
f.add('stalkL', pipe([(-.090, 1.565, .145), (-.110, 1.64, .165), (-.122, 1.695, .180)], [.048, .040, .046], 7, 4, cap='flat'), 'shell', 'stalkL', line=.8); f.mirror('stalkL')
f.eye('eyeL', (-.126, 1.735, .190), .084, 'stalkL', deg=(4, -6, 0), white='#fff0c0', iris='#ff5a1e', pupil=.36, irisr=.56, lid='#2b5bd0', lidopen=28, lidtilt=-22, glow=.2, dens=1.4, n=14, veins=5)
f.add('antL', pipe([(-.150, 1.525, .19), (-.215, 1.560, .255), (-.31, 1.73, .23), (-.40, 1.90, .07), (-.51, 1.97, -.18), (-.63, 1.91, -.48), (-.74, 1.77, -.72)], [.032, .027, .021, .017, .014, .010, .004], 5, 14, cap='flat'), 'red', Chain(['ant0L', 'ant1L'], (-.74, 1.77, -.72), .9), line=.6); f.mirror('antL')
f.add('ear', merge(globe((-.222, 1.555, .10), (.024, .045, .045), 9, 6).zoned('plum'), spring((-.232, 1.525, .085), (-.225, 1.33, -.13), .022, .0075, 7, 4, 42).zoned('plum')), 'plum', 'head', line=.4, contact=.3)

# ---- arms and claws: a crusher and a cutter, both along +Z, the inner finger moves
f.add('armL', pipe([SH + (.07, .02, .0), SH, (SH + EL) / 2, EL], [.105, .112, .100, .082], 9, 5), 'shell', 'armL', line=.9, contact=.6); f.add('foreL', merge(pipe([EL + (-.01, .02, -.05), EL, (EL + WR) / 2, WR + (0, 0, -.02)], [.080, .108, .105, .078], 9, 5), *[horn(EL + a, EL + b, .040, (0, 0, 0), 6, 3) for a, b in (((-.07, .05, -.02), (-.20, .13, -.08)), ((-.09, -.02, .11), (-.21, .02, .10)))]), 'shell', 'foreL', line=.9, contact=.6); f.mirror('armL', 'foreL')


def claw(s, w, h, l, teeth_, name):
    """w half width, h half thickness, l length of the fingers; s = -1 left."""
    m = V3(-s, 1, 1); c = WR * m; X = lambda x, y, z: c + V3(x * -s, y, z)                                                         # noqa: E731  x > 0 = toward the middle
    P = Sculpt(res=.0125, zone='claw', bone='claw' + ('L' if s < 0 else 'R')); P.add(cone(X(0, 0, -.02), X(0, 0, .08), .080, .100)).add(ell(X(-.02, 0, .25), (w, h, .235)), .05).add(cone(X(-.10, 0, .38), X(-.135, 0, .38 + l * .50), w * .56, w * .42), .06).add(cone(X(-.135, 0, .38 + l * .50), X(-.035, 0, .38 + l), w * .42, .022), .05)
    for z, r in teeth_: P.add(ball(X(-.135 + w * .40 - .02, 0, .38 + z), r), .012, 'tooth')
    for z in (.10, .24): P.add(cone(X(-w * .80, 0, z), X(-w * 1.30, .02, z - .02), .045, .010), .02)
    f.sculpt('palm' + name, P, tris=950, weights='claw' + name)
    Q = Sculpt(res=.0125, zone='claw', bone='pin' + name); Q.add(ell(X(.115, 0, .41), (w * .46, h * .72, .10))).add(cone(X(.120, 0, .42), X(.165, 0, .42 + l * .46), w * .44, w * .34), .04).add(cone(X(.165, 0, .42 + l * .46), X(.055, 0, .38 + l * .94), w * .34, .020), .05)
    for z, r in teeth_: P2 = X(.150 - w * .34 + .02, 0, .43 + z * .95); Q.add(ball(P2, r * .9), .012, 'tooth')
    f.sculpt('finger' + name, Q, tris=520, weights='pin' + name, contact=.5)


claw(-1, .235, .150, .46, ((.10, .050), (.19, .056), (.28, .046)), 'L'); claw(1, .195, .125, .56, ((.08, .032), (.15, .036), (.22, .036), (.29, .034), (.36, .030)), 'R')

# ---- legs, tail, fan
for k in (0, 1):
    n = '%dL' % k; h, kn, a = f.sk.pos('leg' + n), f.sk.pos('shin' + n), LEGS[n]
    f.add('leg' + n, pipe([h + (.06, .01, 0), (h + kn) / 2 + (0, .02, 0), kn], [.070, .072, .056], 7, 4), 'shell', 'leg' + n, line=.9, contact=.6); f.add('shin' + n, pipe([kn + (.02, .01, 0), kn * .7 + a * .3 + (-.03, 0, 0), kn * .3 + a * .7 + (-.02, 0, 0), a], [.052, .060, .040, .012], 7, 6), 'shin', 'shin' + n, line=.9, contact=.6); f.mirror('leg' + n, 'shin' + n)
S = Sculpt(res=.0125, zone='shell', bone='tail0'); C = [(TL[i] + TL[i + 1]) / 2 for i in range(4)]; R = [.215, .190, .165, .138]
S.add(tube([tuple(q) for q in TL[:5]], [.16, .15, .13, .11, .08], 20), 0, 'flesh')
for i in range(4): d = TL[i + 1] - TL[i]; a = np.degrees(np.arctan2(-d[1], -d[2])); S.add(ell(C[i] + (0, .012, 0), (R[i], R[i] * .82, .098), (-a, 0, 0)), .008)
for i in range(4): S.pair(cone(C[i] + (-R[i] * .85, -.02, 0), C[i] + (-R[i] * 1.12, -R[i] * .75, -.05), .045, .010), .02)
f.sculpt('tail', S, tris=1250, weights=Chain(['tail0', 'tail1', 'tail2', 'tail3'], tuple(TL[4]), .55))
FAN = [(-.0, 1.), (-28, .98), (28, .98), (-58, .86), (58, .86)]
f.add('fan', same([plate([(-.030, .0), (.030, .0), (.085, .16), (.098, .27), (.060, .35), (0, .372), (-.060, .35), (-.098, .27), (-.085, .16)], .026, .009).at((0, .175 - .004 * abs(a) / 28, -.93), R=rot((0, a, 0)) @ rot((-104 + 4 * (a == 0), 0, 0)), scale=k) for a, k in FAN]), 'fan', 'fan', line=.9)

# ---- the rope
RP = [(np.sin(a) * .312, .775 - .050 * np.cos(a) ** 2 * (np.cos(a) > 0) + .02 * np.cos(a), np.cos(a) * .285 - .035) for a in np.linspace(.20, TAU - .20, 22)]
f.add('rope', pipe(RP, .040, 7, 26, cap='flat'), 'rope', 'hips', line=.8, contact=.7)
f.add('hooks', merge(*[turned([(0, -.045), (.048, -.045), (.056, -.02), (.050, .02), (.032, .045), (0, .048)], 10).at(RP[i], R=look(V3(*RP[i]) - V3(*RP[j]))) for i, j in ((0, 1), (-1, -2))], ring((0, .748, .262), .052, .013, 12, 5, (90, 0, 0)), ring((.0, .690, .270), .036, .012, 10, 5, (90, 0, 0))), 'gold', 'hips', line=.8, contact=.5)

f.coat('shell', '#2f72ea', shade='#1d1c7c', hi='#b8f0ff', rim='#38c8d8', shine=.30, dots=.9, scuff=.15, grime=.15, ao=.9); f.coat('claw', '#3a80f4', shade='#1f1f86', hi='#c8f4ff', rim='#38c8d8', shine=.32, dots=.9, scuff=.15, grime=0, ao=.6); f.coat('tooth', '#fff0cc', shade='#d08a4a', shine=.3, scuff=0, grime=0, ao=.6); f.coat('flesh', '#ff8052', shade='#c42a4a', hi='#ffe0b0', glow=.38, shine=.25, scuff=0, grime=0, ao=.35, crease=.4)
f.coat('maw', '#4a0a2a', shade='#200414', light=0, scuff=0, grime=0); f.coat('red', '#ff5a2a', shade='#a81a3e', hi='#ffd08a', scuff=0, grime=0, ao=.5); f.coat('plum', '#2c2040', shade='#120a20', hi='#a890e0', shine=.4, scuff=0, grime=0); f.coat('shin', '#2a5ad0', shade='#1a1868', hi='#9adcff', scuff=.2, grime=.3); f.coat('fan', '#3f8af6', shade='#24208c', hi='#c8f4ff', scuff=.1, grime=.2); f.coat('rope', '#d81a44', shade='#640a34', hi='#ff8aa0', scuff=0, grime=0, dots=.9); f.coat('gold', '#ffcf34', shade='#b8601a', hi='#fffbd0', shine=.55, scuff=0, grime=0)
for s in 'LR': f.coat('lid' + s, '#2b5bd0', shade='#1a1a70', hi='#a8e4ff', shine=.2, scuff=0, grime=0)


@f.under
def pattern(t):
    x, y, z = t.P.T; s = t.at('shell'); front = ss(-.02, .10, z) * (np.abs(x) < .5); belly = s * t.edge(np.hypot(x / .245, (y - .93) / .40) * .2 - .2) * (z > .05) * (y < 1.29); t.fill(belly, '#74b4ff'); n = t.noise(7, 3, 2); t.fill(s * ss(.62, .645, n) * (1 - belly), '#2460d8'); t.fill(s * ss(.70, .72, t.noise(16, 2, 9)) * (1 - belly), '#5aa4ff'); _ = front
    c = t.at('claw'); w = np.abs(z - WR[2]); t.fill(c * ss(.62, .645, n), '#2c68e0'); t.fill(c * ss(.70, .72, t.noise(16, 2, 9)), '#66b0ff'); e = .66 + .03 * np.sin(x * 40) - w; t.fill(c * t.edge(e), '#ff7a3a'); t.fill(c * t.edge(e + .07), '#ffd08a')
    k = t.at('shin'); t.fill(k * t.edge(y - .17 - .015 * np.sin(np.arctan2(x, z) * 6)), '#ff7a3a'); q = t.at('fan'); r = np.hypot(x, z + .93); t.fill(q * t.edge(.275 - r + .012 * np.sin(np.arctan2(x, -z - .93) * 22)), '#ff7a3a'); t.fill(q * t.edge(.325 - r), '#ffd08a'); g = t.at('flesh'); t.fill(g * ss(.56, .585, t.noise(11, 2, 6)), '#ffa066')
    a = np.arctan2(x, z + .035); p = t.at('rope'); t.fill(p * t.bands(a * .30 + (y - .77) * 1.1, .052, .20, .0), '#8a0e3c')


def heart(cv, c, r, color, line=2.4): cv.shape([(c[0], c[1] - r), (c[0] - r * .95, c[1] + r * .1), (c[0] - r * .55, c[1] + r * .85), (c[0], c[1] + r * .45), (c[0] + r * .55, c[1] + r * .85), (c[0] + r * .95, c[1] + r * .1)], color, line)         # noqa: E302,E704


INKC = '#170c4a'


def tatL(cv):                                                                                                                   # heart, whisk and rolling pin crossed behind, a ribbon with nothing on it
    for d in (-1, 1): cv.brush([(-34 * d, -34), (34 * d, 36)], 5.2, INKC, taper=(0, 0), smooth=False); cv.brush([(-34 * d, -34), (34 * d, 36)], 2.8, '#ffe2a8', taper=(0, 0), smooth=False)
    cv.put(cv.mask(ellipse((33, 35), 9, 6, 45)), INKC); cv.put(cv.mask(ellipse((33, 35), 6.4, 3.6, 45)), '#ffe2a8'); [cv.brush([(-28, 30), (-34 + 5 * i, 42), (-43 + 6 * i, 44 - 5 * i), (-30, 30)], 1.5, INKC) for i in range(3)]
    heart(cv, (0, 4), 26, '#ff3a3a', 3.); cv.put(cv.mask(ellipse((-11, 14), 5, 3, 35)), '#ffd0b0'); cv.shape([(-42, -8), (-30, -2), (0, -8), (30, -2), (42, -8), (36, -14), (42, -22), (28, -15), (0, -21), (-28, -15), (-42, -22), (-36, -14)], '#fff0cc', 2.4, smooth=False); [cv.brush([(-22 + 11 * i, -10 - abs(i - 2)), (-18 + 11 * i, -14 - abs(i - 2))], 1.2, INKC) for i in range(5)]


def tatR(cv):                                                                                                                   # a swallow of sorts: a flying fish knife through a star
    cv.put(cv.mask(star((0, 0), 20, 44, 5, jitter=0, deg=18)), INKC); cv.put(cv.mask(star((0, 0), 15, 36, 5, jitter=0, deg=18)), '#ffcf34'); cv.shape([(-6, -46), (6, -46), (5, -8), (-5, -8)], '#ff3a3a', 2.6, smooth=False); cv.shape([(-12, -8), (12, -8), (12, -2), (-12, -2)], '#ffe2a8', 2.2, smooth=False); cv.shape([(-7, -2), (7, -2), (10, 22), (0, 48), (-6, 24)], '#e8f6ff', 2.6); cv.brush([(-1, 2), (0, 32)], 1.4, INKC)


@f.over
def drawings(t):
    for s, fn, w, z in ((-1, tatL, .33, .245), (1, tatR, .30, .245)):
        for d in (-1, 1): t.decal((s * (.66 + .02), .92 + d * .14, .44 + z), (0, d, 0), w, fn, up=(0, 0, 1), on='claw', depth=.12, ppm=9)
    for s in (-1, 1):
        t.stroke([(s * .30, 1.27, .235), (s * .40, 1.16, .22), (s * .425, 1.04, .15)], .011, '#e2fbff', on='shell', depth=6); t.stroke([(s * .14, 1.62, .27), (s * .19, 1.58, .22), (s * .205, 1.52, .20)], .008, '#e2fbff', on='shell', depth=6)
        for i in range(4): t.stroke([(s * .10, 1.38 - .012 * i, .345 - .01 * i), (s * (.16 + .01 * i), 1.385 - .016 * i, .31 - .012 * i)], .0035, on='shell', depth=6) if i % 2 == 0 else None
        for i, yy in enumerate((1.20, 1.09, .98, .87)): t.stroke([(s * .15, yy + .05, -.24), (s * .07, yy + .008, -.24), (0, yy, -.24)], .0065, '#a81e46', on='flesh', depth=9)
    for yy in (1.24, 1.02):                                                                                                      # two bows keep the gown shut, in theory
        t.stroke([(-.22, yy + .02, -.28), (-.10, yy - .01, -.20), (0, yy, -.18), (.10, yy - .01, -.20), (.22, yy + .02, -.28)], .010, '#fff0cc', on='flesh', depth=10, taper=(0, 0))
        t.decal((0, yy, -.25), (0, 0, -1), .20, lambda cv: (cv.shape([(0, 0), (-30, 20), (-40, 2), (-26, -12)], '#fff0cc', 3), cv.shape([(0, 0), (30, 20), (40, 2), (26, -12)], '#fff0cc', 3), cv.brush([(-2, 0), (-14, -30)], 4, '#fff0cc'), cv.brush([(2, 0), (16, -28)], 4, '#fff0cc'), cv.put(cv.mask(ellipse((0, 0), 8, 7))), cv.put(cv.mask(ellipse((0, 0), 5.4, 4.6)), '#ffd08a')), on='flesh', depth=.14)
    t.spots(26, .008, '#142064', on='shell', seed=4); t.spots(14, .008, '#142064', on='claw', seed=6)


# ---- moves
SW = [(['ant0L', 'ant1L', 'ant0R', 'ant1R'], 2.2, .2, .8), (['tail1', 'tail2', 'tail3'], 2., .3, .6), (['stalkL', 'stalkR'], 4., .25, .7)]
UPC = ((-.53, .76, .44), (-.05, 1, .34), (.10, .34, -1))                                                                             # wrist, where the tips point, where the claw's top looks: held up in front


def one(p, n, w, d, up, a=0.):
    """Arm n: wrist at w, claw points along d, its top looks to up, opened by a degrees. Numbers for the left, mirrored for the right."""
    s = -1 if n == 'L' else 1; m = V3(-s, 1, 1); d = V3(*d) * m; d = d / np.linalg.norm(d); p.ik('arm' + n, 'fore' + n, 'claw' + n, V3(*w) * m, tuple(V3(-1, -.35, -.25) * m), flat=False); p.face('claw' + n, turnto((0, 0, 1), (0, 1, 0), d, V3(*up) * m)); p.rot('pin' + n, 0, -s * a - s * 4, 0); return p


def mixc(a, b, k): return [lerp(x, y, k) for x, y in zip(a, b)]


def legs(p, d=None, lift=0.):
    for n, a in LEGS.items(): p.ik('leg' + n, 'shin' + n, a, a + V3(*(d or {}).get(n, (0, 0, 0))), (np.sign(a[0]) * .8, 1, .0))
    return p


def lids(p, a, b=None): p.rot('lidL', a); p.rot('lidR', a if b is None else b); return p


def idle(p, t, u):                                                                                                              # breathes through his neck, looks over the line, listens to the earpiece
    p.move('hips', y=-.02 + .010 * wave(u)); p.rot('hips', 0, 3 * wave(u)); p.squash('body', 1 + .014 * wave(u, 1, .1)); lk = key(u, (0, 0), (.12, 24, 'ease'), (.36, 24), (.50, -20, 'ease'), (.78, -20), (.95, 0, 'ease'), (1, 0)); p.rot('head', 2 * wave(u, 2), lk, 0); p.rot('jaw', 2 + 2 * wave(u, 2)); lids(p, 80 * bump(u, .42, .48)); [p.rot('tail%d' % i, 0, 5 * wave(u, 1, -.1 * i)) for i in range(4)]; legs(p); sn = 22 * (bump(u, .55, .62) + bump(u, .64, .71)); w = .012 * wave(u, 1, .2); one(p, 'L', V3(*UPC[0]) + (0, w, 0), UPC[1], UPC[2], 5); one(p, 'R', V3(*UPC[0]) + (-.02, w - .03, .02), UPC[1], UPC[2], 5 + sn)


f.clip('idle', 2.4, loop=True, fn=idle, follow=SW)


def walk(p, t, u):
    d = {}
    for n, ph in (('0L', 0.), ('1R', .06), ('0R', .5), ('1L', .56)): z, y, on = stride(u, .78, .15, .60, ph); d[n] = (0, y, z)
    s = wave(u, 1, .1); p.move('hips', y=-.05 + .018 * wave(u, 2), x=.035 * s); p.rot('hips', 4, 7 * s, -5 * s); p.rot('body', 3, -5 * s, 2 * s); p.rot('head', -4, -3 * s, 0); [p.rot('tail%d' % i, 0, 9 * wave(u, 1, .3 - .12 * i)) for i in range(4)]; legs(p, d); w = .035 * wave(u, 2, .1); one(p, 'L', V3(*UPC[0]) + (0, w, .03 * s), UPC[1], UPC[2], 8 + 6 * wave(u, 2)); one(p, 'R', V3(*UPC[0]) + (0, w, -.03 * s), UPC[1], UPC[2], 8 - 6 * wave(u, 2))


f.clip('move', .66, loop=True, fn=walk, events=[(.02, 'step'), (.35, 'step')], follow=SW)


def spawn(p, t, u):                                                                                                              # two claws come out of the floor, get a grip, the rest follows
    y = key(t, (0, -2.4), (.22, -1.05, 'out'), (.42, -1.10), (.76, .10, 'out'), (.92, 0, 'in')); g = key(t, (.20, 0), (.40, 1), (.62, 1), (.95, 0)); p.move('root', y=y); p.rot('hips', 10 * g); p.move('hips', y=-.02 - .10 * bump(t, .88, 1.1)); p.rot('head', -16 * g); legs(p, {n: (-a[0] * .5 * min(-y, 1), y, -a[2] * .4 * min(-y, 1)) for n, a in LEGS.items()} if y < 0 else None); a = 26 * abs(np.sin(t * TAU * 5)) * (t < .4)
    for n in 'LR': q = mixc((V3(*UPC[0]) + (0, y, 0), UPC[1], UPC[2]), ((-.62, .20, .42), (.1, -.35, 1), (0, 1, .35)), g); one(p, n, q[0], q[1], q[2], a + 5)
    lids(p, -8)


f.clip('spawn', 1.15, fn=spawn, events=[(.02, 'open'), (.92, 'land')], follow=SW, floor=None)


def hurt(p, t, u): k = hit(u); p.move('hips', y=-.02 - .03 * k, z=-.04 * k); p.rot('body', -9 * k, 6 * k); p.rot('head', 12 * k, 0, 8 * k); p.rot('jaw', 14 * k); lids(p, 46 * k); legs(p); [one(p, n, V3(*UPC[0]) + (.06 * k, .10 * k, -.03 * k), UPC[1], UPC[2], 5) for n in 'LR']            # noqa: E302,E704


f.clip('hurt', .25, fn=hurt)
FL = ((-.44, .50, .60), (.10, -1, .50), (0, .45, 1))                                                                             # claws planted in the floor


def stun(p, t, u):                                                                                                               # stuck: pulls, pulls again, looks at them
    pull = bump(u, .05, .30) + bump(u, .40, .65); p.move('hips', y=-.13 + .05 * pull, z=-.03 - .07 * pull); p.rot('hips', 14 - 9 * pull); p.rot('body', 16 - 10 * pull, 0, 5 * wave(u)); p.rot('head', -8 + 16 * pull, 14 * wave(u, 1, .3), 7 * wave(u, 1, .1)); p.rot('jaw', 8 + 12 * pull); lids(p, 30 - 38 * pull, 16 - 24 * pull); legs(p); [one(p, n, V3(*FL[0]) + (0, .02 * pull, 0), FL[1], FL[2], 2) for n in 'LR']; [p.rot('stalk' + n, 0, 0, 12 * wave(u, 2, h)) for n, h in (('L', 0), ('R', .3))]; [p.rot('tail%d' % i, -5 * pull) for i in range(4)]


f.clip('stun', 1.6, loop=True, fn=stun, follow=SW, floor=None)


def taunt(p, t, u):                                                                                                               # I am watching you
    a = key(t, (0, 0), (.22, 1, 'back'), (.52, 1), (.72, 0)); b = key(t, (.52, 0), (.72, 1, 'back'), (1.08, 1), (1.35, 0)); o = max(1 - a - b, 0); p.move('hips', y=-.02); p.rot('body', -4 * a + 9 * b, 8 * b); p.rot('head', 8 * a - 4 * b, -6 * a - 8 * b, 5 * a); p.rot('jaw', 10 * b); lids(p, -10 * a + 26 * b, -10 * a + 10 * b); legs(p); one(p, 'L', V3(*UPC[0]) + (-.05, -.14 * max(a, b), -.02), UPC[1], UPC[2], 5); q = [V3(*x) * a + V3(*y) * b + V3(*z) * o for x, y, z in zip(((-.52, 1.18, .72), (.52, .62, -.80), (.2, -.9, -.4)), ((-.34, 1.22, .74), (.04, .02, 1), (0, 1, .1)), UPC)]; one(p, 'R', q[0], q[1], q[2], 14 * max(a, b) + 5)


f.clip('taunt', 1.4, fn=taunt, follow=SW)
G1, G2 = ((-.265, .97, .50), (.0, 1, .10), (0, .10, -1)), ((-.20, .95, .56), (.02, 1, .06), (0, .06, -1))


def guard(p, t, u): p.move('hips', y=-.10 + .008 * wave(u)); p.rot('hips', 6); p.rot('body', 9 + 1.2 * wave(u)); p.rot('head', 2, 3 * wave(u), 0); lids(p, 14); legs(p, {n: (a[0] * .12, 0, a[2] * .10) for n, a in LEGS.items()}); [one(p, n, V3(*G1[0]) + (0, .008 * wave(u, 1, .2), 0), G1[1], G1[2], 0) for n in 'LR']                                   # noqa: E302,E704


f.clip('guard', 1.6, loop=True, fn=guard, follow=SW)
# clamp: both arms wide, both doors open, then shut
OP, SHUT = ((-.92, 1.10, .22), (-.40, .55, 1), (.0, 1, -.40)), ((-.30, 1.02, .74), (.30, .06, 1), (0, 1, 0))


def tell_clamp(p, t, u): k = key(t, (0, 0), (.14, -.10), (.48, 1, 'back'), (.80, 1)); s = tremble(t, .46, .54, .80); K = max(k, 0); p.move('hips', y=-.02 - .07 * K, z=-.10 * k); p.rot('hips', -4 * K); p.rot('body', -12 * k); p.rot('head', 8 * K, 0, 2 * s); p.rot('jaw', 24 * K); lids(p, -8 * K); legs(p, {n: (a[0] * .10 * K, 0, a[2] * .15 * K) for n, a in LEGS.items()}); q = mixc(UPC, OP, k); [one(p, n, q[0] + (0, .012 * s, 0), q[1], q[2], 5 + 34 * K) for n in 'LR']; [p.rot('tail%d' % i, 8 * K) for i in range(4)]                                                                 # noqa: E302,E704


def do_clamp(p, t, u):
    k = key(t, (0, 1), (.14, 0, 'in')); c = key(t, (.02, 0), (.14, 1, 'in'), (.56, 1), (.95, 0)); o = max(1 - k - c, 0); r = np.sin(t * 70) * np.exp(-max(t - .14, 0) * 14) * (t > .13); p.move('hips', y=-.02 - .07 * k - .08 * c, z=-.10 * k + .16 * c); p.rot('hips', -4 * k + 9 * c); p.rot('body', -12 * k + 15 * c); p.rot('head', 8 * k - 14 * c, 0, 3 * r); p.rot('jaw', 24 * k + 6 * c); lids(p, -8 * k + 20 * c); legs(p, {n: (a[0] * .10 * max(k, c), 0, a[2] * .15 * max(k, c)) for n, a in LEGS.items()}); q = [V3(*x) * k + V3(*y) * c + V3(*z) * o for x, y, z in zip(OP, SHUT, UPC)]; [p.rot('tail%d' % i, 8 * k) for i in range(4)]; [one(p, n, q[0] + (.02 * r, 0, 0), q[1], q[2], 5 + 34 * key(t, (0, 1), (.10, 1.1), (.15, 0, 'in'))) for n in 'LR']


f.clip('tell_clamp', .80, fn=tell_clamp, follow=SW); f.clip('do_clamp', 1.0, fn=do_clamp, events=[(.14, 'strike')], follow=SW)


def hold(p, t, u):                                                                                                               # has you: shakes, squeezes, enjoys it
    s, q = wave(u, 3), abs(wave(u, 2)); p.move('hips', y=-.10 + .012 * s, z=.10); p.rot('hips', 6, 3 * wave(u)); p.rot('body', 6 + 3 * s, 4 * wave(u, 1, .1), 3 * wave(u, 3, .2)); p.rot('head', -10, 0, 5 * wave(u, 1, .2)); p.rot('jaw', 14 + 8 * q); lids(p, 18, 4); legs(p, {n: (a[0] * .10, 0, a[2] * .15) for n, a in LEGS.items()}); [one(p, n, V3(*SHUT[0]) + (-.05 + .03 * q, .02 * s, 0), SHUT[1], SHUT[2], 12 - 8 * q) for n in 'LR']


f.clip('hold', 1.0, loop=True, fn=hold, follow=SW)
# snap: the cutter, straight from the shoulder
SB, SF = ((-.66, 1.26, -.06), (.05, .30, 1), (0, 1, -.3)), ((-.12, 1.14, .98), (.10, -.02, 1), (0, 1, 0))


def tell_snap(p, t, u): k = key(t, (0, 0), (.12, -.10), (.40, 1, 'back'), (.62, 1)); s = tremble(t, .38, .46, .62); K = max(k, 0); p.move('hips', y=-.02 - .04 * K, z=-.07 * k); p.rot('hips', 0, 14 * k); p.rot('body', -5 * k, 20 * k); p.rot('head', 2, -30 * k); p.rot('jaw', 16 * K); lids(p, -4 * K); legs(p); q = mixc(UPC, SB, k); one(p, 'R', q[0] + (0, .01 * s, 0), q[1], q[2], 5 + 42 * K); one(p, 'L', V3(*UPC[0]) + (.10 * k, 0, .10 * k), UPC[1], UPC[2], 5)                   # noqa: E302,E704


def do_snap(p, t, u):
    k = key(t, (0, 1), (.12, 0, 'in')); c = key(t, (.02, 0), (.12, 1, 'in'), (.30, 1), (.75, 0)); o = max(1 - k - c, 0); p.move('hips', y=-.02 - .04 * k - .06 * c, z=-.07 * k + .20 * c); p.rot('hips', 3 * c, 14 * k - 16 * c); p.rot('body', -5 * k + 10 * c, 20 * k - 22 * c); p.rot('head', 2 - 6 * c, -30 * k + 34 * c); p.rot('jaw', 16 * k + 8 * c); lids(p, 18 * c); legs(p, {n: (0, .06 * bump(t, .01, .13) if n in ('0L', '1L') else 0, .16 * c if n in ('0L', '1L') else 0) for n in LEGS}); q = [V3(*x) * k + V3(*y) * c + V3(*z) * o for x, y, z in zip(SB, SF, UPC)]; one(p, 'R', q[0], q[1], q[2], 5 + 42 * key(t, (0, 1), (.09, 1.05), (.13, 0, 'in')) + 14 * bump(t, .34, .46)); one(p, 'L', V3(*UPC[0]) + (.10 * k - .10 * c, 0, .10 * k - .14 * c), UPC[1], UPC[2], 5)


f.clip('tell_snap', .62, fn=tell_snap, follow=SW); f.clip('do_snap', .80, fn=do_snap, events=[(.12, 'strike')], follow=SW)


# flick: the tail goes under him, then all of it at once
def curl(p, a): [p.rot('tail%d' % i, x * a) for i, x in enumerate((-16, -34, -40, -42))]; p.rot('fan', -46 * a); return p


def tell_flick(p, t, u): k = key(t, (0, 0), (.10, -.10), (.38, 1, 'back'), (.60, 1)); s = tremble(t, .36, .44, .60); K = max(k, 0); p.move('hips', y=-.02 - .16 * K + .006 * s, z=.04 * k); p.rot('hips', 20 * k); p.rot('body', 14 * k); p.rot('head', -24 * k, 0, 2 * s); lids(p, -10 * K); p.rot('jaw', 10 * K); curl(p, -.55 * K); legs(p, {n: (a[0] * .20 * K, 0, a[2] * .1 * K) for n, a in LEGS.items()}); q = mixc(UPC, ((-.66, .90, .40), (-.35, .6, .8), (0, .8, -.6)), k); [one(p, n, q[0], q[1], q[2], 5 + 26 * K) for n in 'LR']                    # noqa: E302,E704


def do_flick(p, t, u):
    k = key(t, (0, 1), (.10, 0, 'in')); c = key(t, (.02, 0), (.10, 1, 'in'), (.46, .9), (.66, 0, 'in')); o = max(1 - k - c, 0); l = .10 * bump(t, .60, .82); p.move('hips', y=-.02 - .16 * k + .10 * c - l, z=.04 * k - .06 * c); p.rot('hips', 20 * k - 24 * c); p.rot('body', 14 * k + 20 * c); p.rot('head', -24 * k - 8 * c); p.rot('jaw', 10 * k + 16 * c); lids(p, -10 * k + 24 * c); curl(p, -.55 * k + 1.15 * c - .12 * bump(t, .62, .85)); legs(p, {n: (a[0] * (.20 * k - .15 * c), .26 * c, a[2] * .1 * k + .20 * c) for n, a in LEGS.items()}); q = [V3(*x) * k + V3(*y) * c + V3(*z) * o for x, y, z in zip(((-.66, .90, .40), (-.35, .6, .8), (0, .8, -.6)), ((-.46, .98, .74), (.0, .15, 1), (0, 1, -.1)), UPC)]; [one(p, n, q[0], q[1], q[2], 5 + 26 * k) for n in 'LR']


f.clip('tell_flick', .60, fn=tell_flick, follow=SW[:1] + SW[2:]); f.clip('do_flick', .90, fn=do_flick, events=[(.06, 'step'), (.10, 'strike'), (.66, 'land')], follow=SW[:1] + SW[2:], floor=None)


def die(p, t, u):                                                                                                                # on his back, where it is soft. Legs in the air, claws last
    a = key(t, (0, 0), (.16, 10), (.62, -86, 'in'), (.72, -78, 'out'), (.82, -86, 'in')); b = np.clip(-a / 86, 0, 1); st = bump(t, .02, .34); p.rot('hips', a); p.move('hips', y=-.02 - .285 * b, z=.02 * b - .10 * st); p.rot('head', -12 * b + 10 * st); p.rot('jaw', 26 * b); lids(p, key(t, (.5, 10), (.9, -10), (1.05, 100)), key(t, (.5, 10), (.95, -10), (1.15, 90))); curl(p, -.10 * b); p.rot('tail0', -62 * b); p.rot('fan', 16 * b); [p.rot('ant0' + n, 58 * b) for n in 'LR']; G, T = p.world(); i = p.sk.i('hips')
    tw = np.sin(t * TAU * 6) * bump(t, .7, 1.3) * .05
    for n, q in LEGS.items(): s = np.sign(q[0]); up = V3(s * .26, .72 + tw * (1 if n in ('0L', '1R') else -1), (.20 if n[0] == '0' else -.10)); p.ik('leg' + n, 'shin' + n, q, lerp(q + (0, 0, -.12 * st), up, b), (s, .3, 0))
    for n in 'LR': q = mixc(UPC, ((-.80, .19, -.42), (-.55, .02, -.65) if n == 'L' else (-.8, .02, -.1), (0, 1, 0)), ramp(t, .28, .80 if n == 'L' else .95)); q[0] = q[0] + (0, .50 * bump(t, .25, .80 if n == 'L' else .95), 0); one(p, n, q[0], q[1], q[2], 8 + 20 * bump(t, .7, 1.1))


f.clip('die', 1.35, fn=die, events=dict(fall=.30, land=.62, claw=.95), follow=SW[:1], floor=None)

f.hit('body', 'box', (.86, .72, .30), (0, .24, .13), 'armor'); f.hit('clawL', 'box', (.52, .34, .84), (0, 0, .36), 'armor'); f.hit('clawR', 'box', (.46, .30, .92), (0, 0, .40), 'armor'); f.hit('body', 'sphere', .33, (0, .20, -.10), 'weak'); f.hit('tail1', 'sphere', .25, (0, .0, -.06), 'weak'); f.hit('tail3', 'sphere', .24, (0, -.04, -.14), 'weak'); f.hit('head', 'sphere', .27, (0, .16, .10)); f.hit('hips', 'sphere', .30, (0, -.12, .02))
f.point('mouth', 'body', (0, 1.02, 1.24), model=True); f.point('clawL', 'clawL', (-.60, .92, 1.10), model=True); f.point('clawR', 'clawR', (.60, .92, 1.20), model=True)

if __name__ == '__main__': f.main()

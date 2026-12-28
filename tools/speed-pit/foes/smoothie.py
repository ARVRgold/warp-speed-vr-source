"""SMOOTHIE OPERATOR: a blender on a tripod who thinks he is a ladies' man. Shades on the jar, a gold chain round the motor, a porkpie lid with a straw. Proud of: the chain. Hit: the glass, and he feels every crack."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))                                                    # noqa: E401,E702
from _f2b import *                                                                                                                # noqa: F401,F403

f = Foe('smoothie', 'SMOOTHIE OPERATOR', 'Everyone gets drawn to him. Eventually.', floor=2, size=2.3, radius=.55, height=2.3, tex=2048, pen=.0078, accent='#ff5a2a', stats=dict(hp=600, speed=1.5), stride=.95, stance='jar rz-3 rx-3', aim='jar', aimLimit=(30, 14), outline=1.2, pitch=7)
f.bone('root', None, (0, 0, 0)); f.bone('hips', 'root', (0, .84, 0)); f.bone('jar', 'hips', (0, 1.17, 0)); f.bone('lid', 'jar', (0, 2.04, -.31)); f.bone('straw', 'lid', (.10, 2.17, .02)); f.bone('straw1', 'straw', (.17, 2.40, .03)); f.bone('blades', 'jar', (0, 1.74, 0))
f.bone('shades', 'jar', (0, 1.66, .30)); f.bone('lips', 'jar', (0, 1.385, .25))
FEET = {}
for n, h, k, a in (('L', (-.21, .80, .15), (-.46, .54, .33), (-.50, .055, .44)), ('R', (.21, .80, .15), (.46, .54, .33), (.50, .055, .44)), ('B', (0, .80, -.22), (0, .56, -.54), (0, .055, -.64))):
    h, k, a = V3(*h), V3(*k), V3(*a); FEET[n] = a; f.bone('leg' + n, 'hips', h, k - h); f.bone('shin' + n, 'leg' + n, k, a - k); f.bone('foot' + n, 'shin' + n, a, a - k)
CO = [V3(-.16, .92, -.27), V3(-.26, .78, -.42), V3(-.34, .55, -.50), V3(-.40, .32, -.50)]
for i in range(3): f.bone('cord%d' % i, 'cord%d' % (i - 1) if i else 'hips', CO[i])
JR = lambda y: np.interp(y, [1.17, 1.24, 1.60, 2.02], [.235, .250, .296, .342])                                                  # noqa: E731  radius of the jar

# ---- motor
S = Sculpt(res=.014, zone='enamel', bone='hips'); S.add(box((0, .955, 0), (.335, .165, .285), .10)).add(ell((0, .80, 0), (.30, .075, .26)), .05, 'steel').add(cyl((0, 1.135, 0), .245, .09, .02), .035, 'steel').disp(lambda P: -.055 * ss(.86, 1.12, P[:, 1]) * (P[:, 1] < 1.125))
S.groove(plane((0, 1, 0), .885), .008, .008)
f.sculpt('motor', S, tris=2300, weights='hips')
f.add('dial', merge(turned([(0, -.02), (.100, -.02), (.106, .006), (.092, .020), (0, .024)], 18).zoned('gold'), turned([(0, .02), (.062, .02), (.055, .052), (.044, .060), (0, .062)], 14).zoned('cream')).at((0, .955, .278), (82, 0, 0)), 'gold', 'hips', line=.9)
f.add('buttons', merge(*[rounded((.066, .050, .034), .010, (-8, 0, 0), (x, .955 + dy, .272)).zoned(z) for x, dy, z in ((-.235, .03, 'red'), (-.165, .03, 'cream'), (.165, .03, 'cream'), (.235, .03, 'yellow'), (-.235, -.032, 'cream'), (-.165, -.032, 'yellow'), (.165, -.032, 'red'), (.235, -.032, 'cream'))]), 'cream', 'hips', line=.8)

# ---- jar, handle, blades
f.add('jar', turned([(0, 1.165), (.225, 1.165), (.240, 1.185), (.250, 1.24), (.268, 1.38), (.285, 1.52), (.304, 1.67), (.322, 1.83), (.340, 1.985), (.362, 2.005), (.362, 2.035), (.340, 2.045), (.318, 2.03), (.300, 1.90), (.278, 1.72), (.262, 1.66), (.10, 1.63), (0, 1.625)], 28, zones=['rim', 'rim', 'rim', 'glass', 'glass', 'glass', 'glass', 'glass', 'rim', 'rim', 'rim', 'rim', 'inside', 'inside', 'inside', 'soup', 'soup']), 'glass', 'jar', dens=1.15)
f.add('handle', pipe([(.300, 1.93, -.02), (.42, 1.97, -.03), (.56, 1.90, -.04), (.595, 1.72, -.04), (.52, 1.54, -.03), (.40, 1.43, -.02), (.255, 1.42, -.01)], [.052, .050, .052, .054, .050, .046, .050], 9, 18, flat=.75), 'plum', 'jar')
f.add('blades', merge(turned([(0, 1.66), (.050, 1.66), (.046, 1.78), (.030, 1.82), (0, 1.83)], 10), *[plate([(.02, -.030), (.13, -.052), (.245, -.012), (.215, .030), (.10, .036), (.02, .028)], .012, .005).at((0, 1.775 + .012 * (i % 2), 0), R=rot((0, 90 * i, 0)) @ rot((90 + 14, 0, 0)) @ rot((0, -22 * (1 - 2 * (i % 2)), 0))) for i in range(4)]), 'blade', 'blades', line=.8, contact=0)

# ---- lid: a porkpie with a straw
f.add('lid', turned([(0, 2.03), (.30, 2.03), (.425, 2.018), (.440, 2.040), (.425, 2.062), (.312, 2.075), (.300, 2.110), (.300, 2.135), (.288, 2.215), (.262, 2.240), (.215, 2.232), (.180, 2.205), (0, 2.198)], 26, zones=['plum', 'plum', 'plum', 'plum', 'plum', 'band', 'band', 'plum', 'plum', 'plum', 'plum', 'plum']), 'plum', 'lid')
f.add('straw', pipe([(.09, 2.13, .02), (.13, 2.28, .025), (.165, 2.40, .03), (.185, 2.435, .035), (.225, 2.450, .05), (.345, 2.465, .085)], .024, 7, 11, cap='flat'), 'straw', Chain(['straw', 'straw1'], (.36, 2.47, .09), .7), line=.9, wobble=.2)

# ---- face: eyes behind the glass, shades, lips that pour
f.eye('eyeL', (-.108, 1.745, .262), .088, 'jar', deg=(-5, -16, 0), iris='#7a4a1e', pupil=.42, irisr=.56, lid='#f0508a', lidopen=8, lidtilt=-9, glow=.15, dens=1.4, n=14, veins=0)
LENS = [(-.100, .040), (-.060, .062), (.030, .064), (.092, .046), (.100, .0), (.080, -.052), (.030, -.082), (-.030, -.078), (-.080, -.040)]; LO = path(np.array(LENS) * 100, True, 1.4) / 100; LO = LO[::max(1, len(LO) // 20)]; SM_, SD = V3(-.122, 1.612, .318), (-7, -21, 0)
f.add('lensL', merge(plate(LO, .016, .004, at=SM_, deg=SD, dome=.014).zoned('lens'), pipe([SM_ + rot(SD) @ V3(x, y, .003) for x, y in LO], .0125, 5, len(LO), closed=True).zoned('gold')), 'lens', 'shades', line=.9, contact=.4); f.mirror('lensL')
f.add('frame', merge(pipe([(-.030, 1.640, .345), (0, 1.652, .352), (.030, 1.640, .345)], .012, 5, 5), *[pipe([(s * .215, 1.648, .275), (s * .285, 1.665, .16), (s * .318, 1.690, .02), (s * .316, 1.70, -.10)], [.013, .012, .012, .009], 5, 7) for s in (-1, 1)]), 'gold', 'shades', line=.8, contact=.3)
S = Sculpt(res=.0085, zone='lips', bone='lips'); S.add(ell((0, 1.372, .290), (.100, .040, .058))).add(ell((-.045, 1.418, .288), (.062, .036, .054), (0, 0, 14)), .012).add(ell((.045, 1.418, .288), (.062, .036, .054), (0, 0, -14)), .012).cut(cone((0, 1.396, .26), (0, 1.396, .40), .026, .036), .008, 'maw', 'lips')
f.sculpt('lips', S, tris=420, weights='lips', dens=1.3, wobble=.3)

# ---- chain and medal
CH = [(np.sin(a) * .375, 1.062 - .040 * np.cos(a / 2) ** 8, np.cos(a) * .325 + .012 * np.cos(a)) for a in np.linspace(-2.3, 2.3, 23)]
f.add('chain', links(CH, .042, .0125, n=4, k=6), 'gold', 'hips', line=.22, contact=0, dens=1.)

# ---- legs and cord
for n in ('L', 'B'):
    h, k, a = (f.sk.pos(b + n) for b in ('leg', 'shin', 'foot')); d, e = (k - h) / np.linalg.norm(k - h), (a - k) / np.linalg.norm(a - k)
    f.add('leg' + n, merge(pipe([h - d * .06, h, k], [.052, .050, .046], 8, 4), turned([(0, -.045), (.066, -.045), (.074, -.02), (.074, .02), (.066, .045), (0, .045)], 10).at(k - d * .03, R=look(d)).zoned('gold')), 'steel', 'leg' + n, line=.9)
    f.add('shin' + n, merge(pipe([k - e * .03, k + e * .10, a - e * .02], [.036, .034, .032], 8, 4), turned([(0, -.03), (.046, -.03), (.052, 0), (.046, .03), (0, .03)], 9).at(k + e * .16, R=look(e)).zoned('gold')), 'steel', 'shin' + n, line=.9)
    f.add('foot' + n, turned([(0, -.055), (.085, -.055), (.094, -.035), (.080, .0), (.050, .035), (.040, .075), (0, .078)], 12).at(a), 'plum', 'foot' + n, line=.9)
f.mirror('legL', 'shinL', 'footL')
f.add('cord', pipe([CO[0] + (.03, .02, .03), CO[0], *CO[1:], CO[3] + (-.02, -.05, .03)], .021, 6, 12, cap='flat'), 'plum', Chain(['cord0', 'cord1', 'cord2'], tuple(CO[3] + (0, -.1, 0)), .8), line=.8); PL = CO[3] + (-.02, -.05, .03)
f.add('plug', merge(rounded((.092, .100, .062), .022, (0, 0, 0), PL + (0, -.045, 0)).zoned('plum'), *[rounded((.014, .060, .022), .005, (0, 0, 0), PL + (x, -.12, 0)).zoned('steel') for x in (-.024, .024)]), 'plum', 'cord2', line=.8)

f.coat('glass', '#ff6a86', shade='#b01a5e', hi='#ffd8d0', rim='#ffb0a0', shine=.7, glow=.10, dots=.6, solid=.2, scuff=0, grime=0, ao=.35, crease=.3, light=.5); f.coat('rim', '#cdeef0', shade='#5a9ab8', hi='#ffffff', shine=.7, scuff=0, grime=0, ao=.6); f.coat('inside', '#d83a68', shade='#7a1048', hi='#ffb0c0', shine=.3, glow=.2, scuff=0, grime=0, ao=.5, crease=0); f.coat('soup', '#ff4a70', shade='#8a1450', shine=.5, glow=.3, scuff=0, grime=0, ao=.3, crease=0)
f.coat('enamel', '#1fa79c', shade='#0e4a68', hi='#b8fff0', rim='#4ad8c0', shine=.35, scuff=.35, grime=.2); f.coat('steel', '#b9c8d2', shade='#4e5a80', hi='#ffffff', shine=.5, scuff=.2, grime=.2); f.coat('blade', '#e2edf2', shade='#6a7aa0', hi='#ffffff', shine=.6, scuff=0, grime=0, ao=.4); f.coat('gold', '#ffcf34', shade='#b8601a', hi='#fffbd0', shine=.55, scuff=0, grime=0)
f.coat('plum', '#4b3266', shade='#1f1136', hi='#c0a8ff', shine=.3, scuff=.2, grime=.1); f.coat('band', '#f2401f', shade='#8c1234', hi='#ff9a70', scuff=0, grime=0); f.coat('red', '#f2401f', shade='#8c1234', hi='#ff9a70', shine=.4, scuff=0, grime=0); f.coat('yellow', '#ffcf34', shade='#c0701a', shine=.4, scuff=0, grime=0); f.coat('cream', '#fff3d8', shade='#c09a7a', shine=.35, scuff=0, grime=0)
f.coat('lens', '#3a1a5a', shade='#180a30', hi='#ff8ad0', shine=.7, scuff=0, grime=0, ao=.3); f.coat('lips', '#ff3a4e', shade='#94103e', hi='#ffd0c8', shine=.6, scuff=0, grime=0, ao=.5); f.coat('maw', '#4a0a2a', shade='#200414', light=0, scuff=0, grime=0); f.coat('straw', '#fffaf0', shade='#c9a8c8', scuff=0, grime=0)
for s in 'LR': f.coat('lid' + s, '#ff7a94', shade='#c02a6a', hi='#ffe0d8', shine=.4, scuff=0, grime=0)
PINK, DEEP = '#ff6a86', '#7a0f46'


def ins(cv, pts, color, k, line=2., smooth=True, tone=None):
    """Fruit in the glass: tinted by the drink, outlined in berry red instead of ink."""
    P = cv.world(path(pts, True) if smooth else np.asarray(pts, float)); c = hexc(mix(color, PINK, k)); M = cv.mask(P, world=True); cv.put(cv.contour(P, line, .22, 1.), hexc(mix(DEEP, PINK, k * .5))); cv.put(M, c)
    if tone: cv.shape(pts, c, 0, tone=hexc(mix(tone, PINK, k)), smooth=smooth, depth=.6)


def berry(cv, k):
    ins(cv, [(0, -40), (-22, -18), (-34, 12), (-22, 28), (0, 24), (22, 28), (34, 12), (22, -18)], '#ff1a2e', k, 3., tone='#a00a3a'); d = hexc(mix('#ffe27a', PINK, k)); [cv.put(cv.mask(ellipse(q, 2.2, 3.4)), d) for q in ((-14, 12), (4, 14), (18, 10), (-20, -2), (-4, -2), (12, -4), (-10, -16), (4, -18), (0, -30))]
    ins(cv, star((0, 26), 7, 25, 6, jitter=.1, squash=.55), '#4fb52a', k * .8, 2., smooth=False)


def banana(cv, k): ins(cv, ellipse((0, 0), 34, 31), '#ffe68a', k, 3.); cv.put(cv.mask(ellipse((0, 0), 26, 23)), hexc(mix('#fff6d0', PINK, k))); [cv.put(cv.mask(ellipse((8 * np.cos(a), 7 * np.sin(a)), 4, 2.4, np.degrees(a))), hexc(mix('#8a5a2a', PINK, k))) for a in np.arange(3) * TAU / 3 + .4]          # noqa: E302,E704


def kiwi(cv, k): ins(cv, ellipse((0, 0), 36, 34), '#8a5a2a', k, 3.); cv.put(cv.mask(ellipse((0, 0), 31, 29)), hexc(mix('#7fd62c', PINK, k * .8))); cv.put(cv.mask(ellipse((0, 0), 10, 9)), hexc(mix('#f6ffd0', PINK, k))); [cv.put(cv.mask(ellipse((18 * np.cos(a), 17 * np.sin(a)), 3.8, 1.8, np.degrees(a))), hexc(mix(INK, PINK, k * .5))) for a in np.arange(12) * TAU / 12]     # noqa: E302,E704


def orange(cv, k):
    ins(cv, ellipse((0, 0), 38, 38), '#ff8a14', k, 3.); cv.put(cv.mask(ellipse((0, 0), 32, 32)), hexc(mix('#fff0c0', PINK, k)))
    for a in np.arange(8) * TAU / 8: q = [(5 * np.cos(a), 5 * np.sin(a)), (28 * np.cos(a - .30), 28 * np.sin(a - .30)), (30 * np.cos(a), 30 * np.sin(a)), (28 * np.cos(a + .30), 28 * np.sin(a + .30))]; cv.put(cv.mask(path(q, True)), hexc(mix('#ffa01e', PINK, k)))


def blue(cv, k): ins(cv, ellipse((0, 0), 30, 29), '#4a4ad0', k, 3., tone='#1c1a70'); ins(cv, star((4, 8), 5, 12, 5, jitter=0), '#2a2a90', k, 1.2, smooth=False); cv.put(cv.mask(ellipse((-11, 13), 5, 3, 35)), '#ffffff')      # noqa: E302,E704


FRUIT = [(-.62, 1.40, berry, .150, 18, .10), (.60, 1.33, kiwi, .125, 0, .12), (-.30, 1.29, blue, .070, 0, .15), (.98, 1.54, orange, .165, 12, .15), (-1.05, 1.60, banana, .130, 0, .15), (.28, 1.265, blue, .060, 0, .3), (-1.15, 1.34, orange, .120, 20, .35), (1.35, 1.33, berry, .110, -30, .35), (1.55, 1.66, blue, .075, 0, .1), (-1.62, 1.50, kiwi, .150, 0, .15), (2.05, 1.44, banana, .150, 0, .2),
         (2.62, 1.62, berry, .170, 22, .1), (-2.10, 1.70, berry, .125, -24, .3), (-2.45, 1.38, orange, .170, 0, .2), (3.0, 1.35, kiwi, .120, 0, .3), (-2.85, 1.66, blue, .080, 0, .1), (.0, 1.86, blue, .055, 0, .1), (-.78, 1.80, kiwi, .105, 0, .25), (.80, 1.83, berry, .095, 30, .3)]


@f.under
def pattern(t):
    x, y, z = t.P.T; a = np.arctan2(x, z); g = t.at('glass'); top = 1.872 + .016 * np.sin(a * 3 + .6) + .008 * np.sin(a * 7); s = a * .30 - (y - 1.2) * .55 + .03 * np.sin(y * 13 + a)
    t.fill(g * t.bands(s, .235, .40, .012), '#ff8f98'); t.fill(g * t.bands(s + .09, .235, .16, .010), '#ffc0b4'); t.fill(g * t.bands(s + .16, .235, .22, .010), '#f03f74')
    for an, yy, fn, w, deg, k in FRUIT: r = JR(yy); t.decal((np.sin(an) * r, yy, np.cos(an) * r), (np.sin(an), -.12, np.cos(an)), w * 1.35, lambda cv, fn=fn, k=k, deg=deg: _tilt(cv, fn, k, deg), on='glass', depth=.10, ppm=7)
    t.fill(g * t.edge(top - .030 - y), '#ffd9d2'); t.fill(g * t.edge(top - y), '#c4ecf0'); t.fill(g * t.line(y - top - .001, .0045), '#a01450'); t.fill(g * t.line(y - top - .062 - .02 * np.cos(a), .004) * (y > top), '#7ab8cc')
    rng = np.random.default_rng(8)
    for i in range(46): an, yy, r_ = rng.uniform(-np.pi, np.pi), rng.uniform(1.25, 1.84), rng.uniform(.006, .016); d = np.hypot((a - an) * JR(yy), y - yy); t.fill(g * t.edge(d - r_), '#ffe4dc'); t.fill(g * t.line(d - r_, .002), '#b01a5e')
    i = t.at('inside', 'soup'); r = np.hypot(x, z); t.fill(i * t.bands(a * .16 + y * .9 + r * .8, .1676, .30, .0), '#ff7a90'); t.fill(i * t.bands(a * .16 + y * .9 + r * .8 + .05, .1676, .10, .0), '#ffd0c8')
    st = t.at('straw'); t.fill(st * t.bands(y * .8 + x * .9, .055, .48, .0), '#f2401f'); e = t.at('enamel'); t.fill(e * t.edge(np.abs(y - .868) - .0) * 0, INK); t.fill(e * t.edge(y - .885), '#fff3d8'); t.fill(e * t.line(y - 1.078, .010) * (np.abs(x) < 2), '#fff3d8')


def _tilt(cv, fn, k, deg):
    with cv.at((0, 0), .95, deg): fn(cv, k)


def cracks(t, seeds, n, w):
    """Cracks in the glass: stars of white splinter lines with an ink shadow."""
    x, y, z = t.P.T; a = np.arctan2(x, z)
    for j, (an, yy, R, hole) in enumerate(seeds):
        rng = np.random.default_rng(j + 3); P = lambda u, v: (np.sin(an + u / JR(v)) * JR(v), v, np.cos(an + u / JR(v)) * JR(v))                          # noqa: E731
        for i in range(n):
            b = TAU * (i + rng.uniform(-.25, .25)) / n; L = R * rng.uniform(.55, 1.1); q = [(0, yy)]; ang = b
            for s in np.linspace(.2, 1, 5): ang = b + rng.uniform(-.35, .35); q.append((L * s * np.cos(ang), np.clip(yy + L * s * np.sin(ang), 1.21, 1.97)))
            Q = [P(u, v) for u, v in q]; t.stroke(Q, w * 1.7, INK, on='glass', depth=4, taper=(0, .7), smooth=False); t.stroke([(c[0], c[1] + w * .6, c[2]) for c in Q], w, '#ffffff', on='glass', depth=6, taper=(0, .7), smooth=False)
        for rr in (.35, .62): c = [P(R * rr * np.cos(b) * (1 + .12 * np.sin(5 * b)), np.clip(yy + R * rr * np.sin(b), 1.21, 1.97)) for b in np.linspace(.3, 4.2, 9)]; t.stroke(c, w * .8, '#ffffff', on='glass', depth=5, smooth=False)
        if hole:
            h = np.arctan2(y - yy, (a - an) * JR(yy)); d = np.hypot((a - an) * JR(yy), y - yy) - hole * (1 + .30 * np.sign(np.sin(h * 3.5)) * np.abs(np.sin(h * 3.5)) ** .6); g = t.at('glass'); t.fill(g * t.edge(d - .012), '#eafcff'); t.fill(g * t.edge(d), '#3a0626'); dr = np.abs((a - an) * JR(yy) - .012 * np.sin(y * 22)) - .020 * ss(1.18, yy, y) - .008; t.fill(g * t.edge(np.maximum(dr, y - yy + hole * .5)), '#ffd0c8'); t.fill(g * t.line(np.maximum(dr, y - yy + hole * .5), .004), INK)


@f.over
def drawings(t):
    x, y, z = t.P.T; a = np.arctan2(x, z); g = t.at('glass'); W = '#ffffff'
    for an, w in ((-.95, .055), (.72, .022), (2.2, .050), (-2.7, .030)): c = (a - an) * JR(y); t.fill(g * t.edge(np.maximum(np.abs(c) - w * (.65 + .35 * ss(1.3, 1.9, y)), np.abs(y - 1.66) - .27)) * (np.abs(y - 1.52) > .018), W); t.fill(g * t.edge(np.maximum(np.abs(c - w * 1.8) - w * .22, np.abs(y - 1.70) - .20)), W)
    for i in range(7): t.fill(g * t.edge(np.maximum(np.abs(a + 1.75) * JR(y) - (.040 if i % 2 else .062), np.abs(y - 1.36 - i * .075) - .0055)), INK)                      # marks for people who follow recipes
    t.fill(t.at('glass') * t.edge(1.228 - y) * 0, W)
    if f.variant == 'crack1': cracks(t, [(.42, 1.52, .20, 0), (-1.6, 1.70, .15, 0), (2.6, 1.50, .18, 0)], 8, .0050)
    if f.variant == 'crack2': cracks(t, [(.55, 1.50, .28, .050), (-.62, 1.42, .22, 0), (-1.7, 1.66, .24, .040), (2.6, 1.55, .28, .055), (1.5, 1.80, .16, 0), (-2.6, 1.40, .20, 0), (.15, 1.86, .14, 0)], 9, .0056)
    for s in (-1, 1): t.decal((s * .122, 1.612, .335), (s * .36, .1, 1), .20, lambda cv: (cv.put(cv.mask(path([(-26, 24), (-6, 26), (-22, -14), (-32, -4)], True)), '#ff9ad8'), cv.put(cv.mask(path([(2, 26), (9, 26), (-9, -20), (-15, -17)], True)), '#ff9ad8'), cv.screen(cv.mask(ellipse((0, -30), 46, 22)), .45, '#a03ac0')), on='lens', depth=.06)
    t.decal((0, .955, .335), (0, .1, 1), .125, lambda cv: (cv.brush([(0, 4), (0, 40)], 6, INK, taper=(0, 0)), [cv.brush([(44 * np.sin(b), 44 * np.cos(b)), (49 * np.sin(b), 49 * np.cos(b))], 3, INK, taper=(0, 0)) for b in np.linspace(-2.3, 2.3, 8)]), on='dial', depth=.05)
    for s in (-1, 1): t.stroke([(s * .10, 1.012, .30), (s * .28, 1.008, .27), (s * .315, 1.0, .20)], .005, '#eafff8', on='enamel', depth=8); t.stroke([(s * .335, 1.04, .1), (s * .340, .95, .14), (s * .335, .92, .1)], .012, '#eafff8', on='enamel', depth=5)
    for s in (-1, 1): t.stroke([(s * .015, 1.447, .335), (s * .05, 1.452, .33), (s * .085, 1.435, .315)], .006, '#ffffff', on='lips', depth=6)
    t.stroke([(-.04, 1.350, .345), (.02, 1.345, .35)], .007, '#ffffff', on='lips', depth=6); t.decal((.075, 1.33, .28), (.25, 0, 1), .022, lambda cv: cv.put(cv.mask(ellipse((0, 0), 40))), on='glass', depth=.05)          # the beauty spot


def same_coats(c): pass


if '--draft' not in sys.argv: f.skin('crack1')(same_coats); f.skin('crack2')(same_coats)


# ---- moves
SW = [(['straw', 'straw1'], 3.4, .2, .8), (['cord1', 'cord2'], 1.7, .25, .8), ('shades', 7., .35, .3)]


def legs(p, d=None, flat=True, G=None, skip=''):
    for n, a in FEET.items():
        if n in skip: continue
        q = a + V3(*(d or {}).get(n, (0, 0, 0))); out = V3(a[0], .55, a[2] * (1. if n == 'B' else .7)); p.ik('leg' + n, 'shin' + n, 'foot' + n, q, tuple(out / np.linalg.norm(out)), flat=flat)
    return p


def lids(p, a, b=None): p.rot('lidL', a); p.rot('lidR', a if b is None else b); return p


def look_(p, x, y): p.rot('eyeL', x, y); p.rot('eyeR', x, y); return p


def idle(p, t, u):                                                                                                               # slow song: the hips draw a lying eight
    s, c = wave(u), wave(u, 2); p.move('hips', x=.055 * s, y=-.030 + .018 * wave(u, 2, .25), z=.02 * c); p.rot('hips', 1.5 * c, 7 * s, -4 * s); p.rot('jar', 0, -9 * s, 6 * wave(u, 1, .92)); p.rot('lid', -3 - 3 * wave(u, 2)); legs(p, dict(R=(0, .05 * max(0, wave(u, 4)) * (u > .5), 0))); look_(p, 6, 12 * wave(u, 1, .1)); lids(p, 6 + 70 * bump(u, .42, .48)); p.size('lips', 1 + .06 * wave(u, 2), 1 - .06 * wave(u, 2), 1 + .10 * bump(u, .7, .9)); p.move('shades', y=-.004 * c)


f.clip('idle', 2.4, loop=True, fn=idle, follow=SW)


def walk(p, t, u):                                                                                                               # three legs, one after the other, as if there were music
    d = {}
    for n, ph in (('L', 0.), ('B', .333), ('R', .667)): z, y, on = stride(u, .95, .16, .70, ph); d[n] = (0, y, z)
    s = wave(u, 1, .1); p.move('hips', x=.05 * s, y=-.095 + .02 * wave(u, 3)); p.rot('hips', 4 + 1.5 * wave(u, 3, .2), 9 * s, -6 * s); p.rot('jar', -5, -10 * s, 9 * wave(u, 1, .95)); p.rot('lid', -4 - 4 * wave(u, 3)); legs(p, d); lids(p, 10); look_(p, 4, 8 * s)


f.clip('move', .85, loop=True, fn=walk, events=[(.02, 'step'), (.30, 'step'), (.58, 'step')], follow=SW)


def spawn(p, t, u):                                                                                                              # falls from the shelf folded up, opens like an umbrella stand
    y = key(t, (0, 1.6), (.26, 0, 'in')); k = key(t, (.26, 0), (.34, 0), (.66, 1.10, 'out'), (.80, 1)); g = key(t, (0, .05), (.10, 1)); p.size('root', g); p.move('root', y=y); p.move('hips', y=-.52 * (1 - k) - .03 * k - .05 * bump(t, .24, .36)); p.rot('hips', 0, key(t, (0, -90), (.8, 0, 'out'))); G = 1 - k; d = {n: (-a[0] * .55 * G, y + .02 * G, -a[2] * .55 * G) for n, a in FEET.items()}; legs(p, d); p.rot('jar', 8 * bump(t, .24, .5) - 6 * bump(t, .6, .9)); p.rot('lid', -50 * bump(t, .26, .60)); p.move('shades', y=.18 * bump(t, .28, .70), z=.05 * bump(t, .28, .7)); lids(p, key(t, (.3, 50), (.9, 6)), key(t, (.3, 50), (.9, 6)))


f.clip('spawn', 1.15, fn=spawn, events=[(.26, 'land'), (.66, 'open')], follow=SW, floor=None)


def hurt(p, t, u): k = hit(u); p.move('hips', y=-.03 - .04 * k, z=-.06 * k); p.rot('hips', -6 * k, 5 * k); p.rot('jar', -14 * k, 0, 9 * k); p.rot('lid', -26 * k); p.move('shades', y=.05 * k, z=.03 * k); p.rot('shades', 0, 0, 14 * k); lids(p, -16 * k, 40 * k); p.size('lips', 1 + .3 * k, 1 + .5 * k, 1); legs(p)       # noqa: E302,E704


f.clip('hurt', .25, fn=hurt)


def stun(p, t, u):                                                                                                               # overheated: lid ajar, shades on the lip, knees soft
    p.move('hips', x=.04 * wave(u), y=-.16 + .012 * wave(u, 4)); p.rot('hips', 6 + 3 * wave(u, 1, .2), 0, 5 * wave(u)); p.rot('jar', 12 + 6 * wave(u, 1, .1), 0, 9 * wave(u, 1, .3)); p.rot('lid', -24 - 8 * wave(u, 4)); p.move('shades', y=-.135, z=.012); p.rot('shades', 12, 0, -14 + 3 * wave(u)); p.rot('blades', 0, 360 * u); legs(p, dict(L=(-.06, 0, .03), R=(.06, 0, .03), B=(0, 0, -.06))); p.size('lips', 1.05, 1.25 + .1 * wave(u, 2), 1)
    for n, h in (('L', 0.), ('R', .5)): p.rot('eye' + n, 26 * wave(u, 2, h), 26 * wave(u, 2, h + .25)); p.rot('lid' + n, 14 if n == 'L' else -8)


f.clip('stun', 1.8, loop=True, fn=stun, follow=SW[:3])


def taunt(p, t, u):                                                                                                              # looks over the shades, wiggles, blows a kiss
    k = key(t, (0, 0), (.25, 1, 'back'), (1.0, 1), (1.3, 0)); s = np.sin(t * TAU * 2.4) * k; z = bump(t, .72, 1.06); p.move('hips', x=.05 * s, y=-.03 - .05 * k + .02 * abs(s), z=.05 * k); p.rot('hips', 7 * k, 12 * s, -7 * s); p.rot('jar', 8 * k + 8 * z, -14 * s, 9 * s); p.rot('lid', -7 * k - 16 * z); p.move('shades', y=-.045 * k, z=.006 * k); lids(p, -8 * k, -8 * k + 90 * bump(t, .42, .60)); look_(p, -4 * k, 0); p.size('lips', 1 - .25 * z, 1 - .1 * z, 1 + .9 * z); p.move('lips', z=.03 * z); legs(p)


f.clip('taunt', 1.4, fn=taunt, events=[(.88, 'kiss')], follow=SW)


# vortex: lid up, bends down to you, and you look into the knives
def bow(p, k, s=0.): p.move('hips', y=-.03 - .15 * k, z=-.10 * k); p.rot('hips', 12 * k + .6 * s, 1. * s, 0); p.rot('jar', 76 * k + 1.2 * s, 0, 1.5 * s); p.rot('lid', -128 * k + 3 * s); legs(p, dict(L=(-.12 * k, 0, .14 * k), R=(.12 * k, 0, .14 * k), B=(0, 0, -.20 * k))); p.move('shades', y=.03 * k, z=.01 * k); return p                 # noqa: E302,E704


def tell_vortex(p, t, u):
    a = key(t, (0, 0), (.30, 1, 'back'), (.46, 1), (.66, 0)); k = key(t, (.42, 0), (.78, 1, 'back'), (1.0, 1)); s = tremble(t, .74, .82, 1.0, 10); bow(p, k, 2 * s); p.rot('jar', -16 * a); p.rot('hips', -5 * a); p.move('hips', y=.05 * a); p.rot('lid', -30 * bump(t, .1, .6)); p.rot('blades', 0, key(t, (0, 0), (.5, 90, 'in'), (1.0, 720, 'lin'))); lids(p, -10 * a); legs(p, dict(L=(-.12 * k, 0, .14 * k), R=(.12 * k, 0, .14 * k), B=(0, 0, -.20 * k)))


def do_vortex(p, t, u): bow(p, 1, wave(u, 6) * .9 + wave(u) * 1.0); p.rot('blades', 0, 1440 * u); p.size('blades', 1 + .06 * wave(u, 3), 1, 1 + .06 * wave(u, 3))                          # noqa: E302,E704


f.clip('tell_vortex', 1.0, fn=tell_vortex, events=[(.12, 'open')], follow=SW[:3]); f.clip('do_vortex', .6, loop=True, fn=do_vortex, events=[(.0, 'strike'), (.3, 'strike')], follow=SW[1:2])


# spit: shaken, not stirred, five fruits
def tell_spit(p, t, u): k = key(t, (0, 0), (.16, 1, 'back'), (.75, 1)); sh = np.sin(t * TAU * 6.5) * ramp(t, .10, .18) * (1 - ramp(t, .56, .75)); p.move('hips', y=-.03 + .05 * k + .02 * abs(sh), z=-.07 * k); p.rot('hips', -9 * k, 0, 5 * sh); p.rot('jar', -17 * k, 0, 15 * sh); p.rot('lid', -12 * abs(sh)); p.size('lips', 1 + .55 * k, 1 + .55 * k, 1 + .9 * k); p.move('lips', z=.05 * k); lids(p, 46 * k); p.rot('blades', 0, 500 * u); legs(p)       # noqa: E302,E704


FIRE = [.10, .24, .38, .52, .66]


def do_spit(p, t, u):
    k = key(t, (0, 1), (.10, 0, 'in')); c = key(t, (.03, 0), (.10, 1, 'in'), (.70, 1), (1.0, 0)); q = sum(np.exp(-(t - x) * 16) for x in FIRE if t >= x - 1e-6); q = min(q, 1); i = sum(t > x + .04 for x in FIRE); o = 1 - max(k, c); p.move('hips', y=-.03 + .05 * k - .05 * c + .03 * q, z=-.07 * k + .04 * c - .05 * q); p.rot('hips', -9 * k + 7 * c - 5 * q, 0, 0); p.rot('jar', -17 * k + 7 * c - 8 * q, (np.clip(i, 0, 4) - 2) * 7 * c, 0); w = 1 + .55 * k + .25 * c + .45 * q; p.size('lips', w, w, 1 + .9 * k + .3 * c + .6 * q); p.move('lips', z=.05 * k + .02 * c); p.rot('lid', -14 * q); lids(p, 46 * k + 10 * c + 30 * q); p.rot('blades', 0, 900 * u); legs(p); _ = o


f.clip('tell_spit', .75, fn=tell_spit, follow=SW); f.clip('do_spit', 1.05, fn=do_spit, events=[(x, 'fire') for x in FIRE], follow=SW)


# leg: leans back and stabs with a telescope leg
def kick(p, target, ext):
    p.ik('legR', 'shinR', 'footR', target, (.6, .7, .2), flat=False); p.size('shinR', 1, ext, 1); p.size('footR', 1, 1 / ext, 1)


def tell_leg(p, t, u): k = key(t, (0, 0), (.13, -.12), (.42, 1, 'back'), (.65, 1)); s = tremble(t, .42, .50, .65); p.move('hips', x=-.09 * k, y=-.03 + .02 * k, z=-.12 * k); p.rot('hips', -13 * k, -8 * k, -8 * k); p.rot('jar', -8 * k, 10 * k, -4 * k); p.move('shades', y=-.02 * k); lids(p, -6 * k); legs(p, dict(L=(-.04 * k, 0, 0)), skip='R'); kick(p, lerp(FEET['R'], (.46, .92 + .012 * s, .52), k), 1.)                  # noqa: E302,E704


def do_leg(p, t, u):
    k = key(t, (0, 1), (.12, 0, 'in')); c = key(t, (.03, 0), (.12, 1, 'in'), (.30, 1), (.70, 0)); o = max(1 - k - c, 0); p.move('hips', x=-.09 * k - .04 * c, y=-.03 + .02 * k - .07 * c, z=-.12 * k + .16 * c); p.rot('hips', -13 * k - 9 * c, -8 * k + 12 * c, -8 * k - 5 * c); p.rot('jar', -8 * k + 14 * c, 10 * k - 12 * c, -4 * k); p.rot('lid', -16 * bump(t, .1, .4)); lids(p, -6 * k + 20 * c); legs(p, dict(L=(-.04 * max(k, c), 0, .06 * c)), skip='R'); kick(p, V3(.46, .92, .52) * k + V3(.22, .82, 1.02) * c + (FEET['R'] + (0, .12 * bump(t, .4, .8), 0)) * o, 1 + 1.05 * c)


f.clip('tell_leg', .65, fn=tell_leg, follow=SW); f.clip('do_leg', .80, fn=do_leg, events=[(.12, 'strike'), (.72, 'step')], follow=SW)


def die(p, t, u):                                                                                                               # runs dry: shakes, the legs give way in three directions, the hat comes down last
    sh = np.sin(t * TAU * 9) * bump(t, 0, .55); k = key(t, (.40, 0), (.72, 1, 'in')); b = bump(t, .72, .88) * .06; f_ = key(t, (.72, 0), (1.06, 1, 'in'), (1.14, .95, 'out'), (1.22, 1)); p.move('hips', y=-.03 - .625 * k + b + .03 * abs(sh)); p.rot('hips', 0, 0, 3 * sh); p.rot('jar', -10 * bump(t, .1, .5), 0, 9 * sh); p.rot('jar', 4 * k, 0, -78 * f_); p.move('jar', x=.15 * f_, y=.03 * f_); p.rot('blades', 0, 1500 * u); lids(p, -14 + 100 * ramp(t, .9, 1.2)); p.move('shades', y=-.10 * k, z=.03 * k); p.rot('shades', 0, 0, 20 * k)
    legs(p, dict(L=(-.42 * k, .01 * k, .22 * k), R=(.42 * k, .01 * k, .22 * k), B=(0, .01 * k, -.44 * k)), flat=True); h = key(t, (.44, 0), (.80, .52, 'out'), (1.22, 0, 'in')); m = ramp(t, .44, 1.22)
    if t > .42: w = p.where('lid'); q = lerp(w, (-.42, .02, .42), m); put(p, 'lid', q + (0, h + .0, 0), (0, 320 * m, 24 * np.sin(m * 7) * (1 - m)))


f.clip('die', 1.4, fn=die, events=dict(fall=.42, land=.72, crash=1.06, hat=1.22), follow=SW[:3], floor=None)

f.hit('hips', 'box', (.72, .42, .64), (0, .12, 0), 'armor'); f.hit('jar', 'capsule', (.33, .92), (0, .46, 0), 'weak'); f.hit('lid', 'sphere', .34, (0, .05, .31)); f.hit('footL', 'sphere', .20, (0, .08, 0)); f.hit('footR', 'sphere', .20, (0, .08, 0)); f.hit('footB', 'sphere', .20, (0, .08, 0)); f.hit('shinL', 'sphere', .16, (0, 0, 0)); f.hit('shinR', 'sphere', .16, (0, 0, 0))
f.point('mouth', 'lips', (0, 1.396, .36), model=True); f.point('blades', 'jar', (0, 2.04, 0), model=True); f.point('dial', 'hips', (0, .955, .34), model=True)

if __name__ == '__main__': f.main()

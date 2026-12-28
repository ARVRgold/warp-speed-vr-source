"""FRYING PAN: pig iron. The owner looks at the pig, the foes look at what is behind the pig."""
from _prop import *                                                                                                               # noqa: F401,F403
import numpy as np

f = Prop('pan', 'FRYING PAN', 'Real pig iron.', kind='hand', floor=2, size=.70, height=.70, radius=.18, need='clang', light=(-.35, .60, -.72), two=2, pen=.0017, accent='#ff7a9c', outline=.72, pitch=6.5, open_=.8, fps=40,
         show=dict(eye=dict(fov=74, target=(.07, .03, .55)), close=dict(yaw=197, pitch=10, zoom=1.45, at=(0, .44, 0)), more=[dict(yaw=25, pitch=8, zoom=1.2), dict(clip='clang', t=.05, yaw=200, pitch=10, zoom=1.2), dict(yaw=250, pitch=20, zoom=1.2), dict(eyes=1, side=-1, fov=74, target=(-.07, .03, .55))]))
C = A(0, .42, 0)
f.bone('root', None, (0, 0, 0)); f.bone('disk', 'root', (0, .25, 0)); f.bone('face', 'disk', (0, .42, -.004)); f.bone('snout', 'face', (0, .402, -.030)); f.bone('jaw', 'face', (0, .372, -.012)); f.bone('tail', 'disk', (0, .415, .028)); f.bone('tail1', 'tail', (0, .415, .055))
for s, n in ((-1, 'L'), (1, 'R')): f.bone('ear' + n, 'face', (s * .098, .530, -.010)); f.bone('ear1' + n, 'ear' + n, (s * .140, .585, -.020))


def dent(a, y): return 1 - .045 * np.exp(-(np.mod(a - 2.75 + np.pi, TAU) - np.pi) ** 2 / .035) * (y > -.018) - .028 * np.exp(-(np.mod(a - 5.5 + np.pi, TAU) - np.pi) ** 2 / .02) * (y > -.018)


f.add('pan', turned([(0, -.030), (.060, -.030), (.118, -.029), (.138, -.022), (.160, .008), (.1715, .021), (.1760, .027), (.1735, .033), (.1660, .031), (.1555, .014), (.1340, -.012), (.114, -.018), (0, -.018)], 36, at=C, axis=(0, 0, -1), shape=dent, zones=['base', 'base', 'base', 'iron', 'iron', 'rim', 'rim', 'rim', 'well', 'well', 'well', 'well']), 'iron', 'disk', line=1.1)
f.add('neck', pipe([(0, .085, .004), (0, .17, .006), (0, .232, .012), (0, .262, .020)], [.0125, .0130, .0150, .0120], 10, 9, flat=[1.25, 1.35, 2.0, 3.2], up=(0, 0, 1)), 'iron', 'root', line=.9)
f.add('rivets', same([turned([(0, 0), (.0088, .0005), (.0080, .0042), (.0040, .0065), (0, .0070)], 9, at=(x, y, z), axis=(0, .1, -1)) for x, y, z in ((-.0145, .2440, -.0075), (.0145, .2440, -.0075), (0, .2130, -.0085))]), 'brass', 'root', line=.6)
f.add('grip', turned([(0, -.078), (.0140, -.077), (.0185, -.066), (.0170, -.048), (.0195, -.026), (.0185, -.002), (.0200, .022), (.0185, .046), (.0205, .066), (.0195, .084), (.0140, .092), (0, .093)], 14), 'cloth', 'root', line=.8, dens=1.25)
f.add('ring', ring((0, -.094, 0), .0165, .0052, 16, 6, deg=(90, 0, 0)), 'iron', 'root', line=.7)
f.add('knot', merge(*[horn((.004 * s, .0880, -.016), (.030 * s, .0600 - .012 * (s > 0), -.040), .0105, (.006 * s, .012, -.004), 6, 5, .5) for s in (-1, 1)], globe((0, .087, -.0185), (.0085, .0075, .0065), 8, 5)), 'cloth', 'root', wobble=lambda V: .5 * ss(.080, .055, V[:, 1]), line=.6)

# ---- the pig: pressed out of the bottom, with ears that did not fit in the pan
S = Sculpt(res=.0042, zone='pig', bone='face')
S.add(ell((0, .428, .004), (.128, .118, .030))).add(ell((0, .378, -.006), (.078, .050, .030)), .02)
S.pair(ell((-.074, .390, -.014), (.044, .040, .026)), .02).pair(ell((-.050, .5010, -.024), (.044, .0165, .021), (0, 0, -17)), .010)
S.add(cyl((0, .402, -.036), .0465, .046, .010, (90, 0, 0), r2=.040), .014, 'snout', 'snout').welt(torus((0, .402, -.0585), .0385, .004, (90, 0, 0)), .0035, .0050)
S.pair(ell((-.0165, .4040, -.0610), (.0098, .0145, .0130), (0, 0, 10)), .003, 'hole', 'snout', op=1)
S.add(ell((0, .3390, -.0160), (.050, .0165, .0190)), .006, 'pig', 'jaw').cut(tube([(-.082, .3780, -.040), (-.052, .3580, -.044), (0, .3520, -.044), (.052, .3580, -.044), (.082, .3780, -.040)], .0085), .003, 'hole', 'face')
S.cut(box((0, .42, .062), (.20, .20, .050)))
S.groove(tube([(-.034, .4560, -.032), (0, .4500, -.040), (.034, .4560, -.032)], .003), .0025, .003).groove(tube([(-.026, .4700, -.026), (0, .4650, -.034), (.026, .4700, -.026)], .003), .0025, .003)
f.sculpt('pig', S, tris=1900, weights=Soft(.016), dens=1.25)
f.eye('eyeL', (-.0490, .4670, -.0230), .0255, 'face', deg=(4, 186, 0), iris='#ffd21f', pupil=.30, irisr=.62, white='#fff6df', lid='#e04a78', lidopen=30, lidtilt=20, low='#c93a6a', lowopen=34, glow=.35, veins=4, dens=1.5, n=14)
f.add('tuskL', horn((-.0520, .3540, -.0420), (-.0800, .4180, -.0560), .0115, (-.014, -.006, -.010), 8, 7, power=.7), 'bone', 'jaw', line=.7, contact=.6); f.mirror('tuskL') if False else f.add('tuskR', horn((.0520, .3540, -.0420), (.0740, .3960, -.0540), .0115, (.012, -.006, -.008), 8, 6, power=.6), 'bone', 'jaw', line=.7, contact=.6)
f.add('teeth', teeth([(-.034, .3480, -.0400), (0, .3440, -.0420), (.034, .3480, -.0400)], 5, .0130, (0, 1, -.1), .0052, jitter=.25, k=5, shrink=0, skip=(3,)), 'bone', 'jaw', line=.6, contact=.6)


def ear(u, v, s=1):                                                                                                               # a leaf rolled forward at the tip
    w = (u - .5) * 2; t = v; r = .050 * np.sin(np.pi * np.clip(.16 + .84 * t, 0, 1)) ** .62 * (1 - .55 * t ** 3); a = A(-.102, .536, -.002); d = A(-.42, .88, -.05); d = d / np.linalg.norm(d); sd = A(.88, .42, .0); q = a + d * (.128 * t)[:, None] + sd * (w * r)[:, None]; q[:, 2] += .016 * (w ** 2) * np.sign(1) * -1 + -.060 * np.clip(t - .55, 0, 1) ** 1.4 * 1.6; q[:, 1] -= .040 * np.clip(t - .62, 0, 1) ** 1.2 * 1.8; return q


f.add('earL', sheet(ear, 6, 7, .009, zones=('earin', 'pig')), 'pig', Chain(['earL', 'ear1L'], (-.150, .625, -.050)), line=.9, dens=1.1); f.mirror('earL')
f.add('earring', ring((.150, .5640, -.0100), .0150, .0030, 14, 5, deg=(70, 20, 60)), 'brass', 'earR', line=.6)
f.add('tail', pipe([(0, .418, .024), (.004, .424, .038), (.020, .418, .047), (.014, .398, .054), (-.010, .400, .062), (-.012, .424, .069), (.008, .432, .077), (.018, .420, .084)], [.0100, .0085, .0075, .0070, .0065, .0060, .0050, .0040], 7, 22), 'pig', Chain(['tail', 'tail1'], (0, .415, .085)), wobble=lambda V: ss(.03, .08, V[:, 2]), line=.7, dens=1.2)

# ---- colors
f.coat('iron', '#43509a', shade='#231d52', hi='#93a6ff', rim='#23d3d6', shine=.35, scuff=.45); f.coat('rim', '#5f73c8', shade='#2c2a6e', hi='#cfe0ff', shine=.7, scuff=.6); f.coat('well', '#ffc21f', shade='#c4540f', hi='#ffe98a', light=.5, shine=.12, scuff=.3); f.coat('base', '#3f4790', shade='#241c55', hi='#8a96f0', shine=.10, scuff=.7, light=.4)
f.coat('pig', '#ff7597', shade='#b8245f', hi='#ffd0d4', shine=.22, scuff=.15); f.coat('snout', '#ff97a8', shade='#cc3a68', hi='#ffe3dc', shine=.45); f.coat('hole', '#5c0c34', light=0); f.coat('earin', '#c93a6a', shade='#7a1648', light=0); f.coat('bone', '#fff3d6', shade='#d08a3a', shine=.6); f.coat('brass', '#ffc933', shade='#a4520f', shine=.8); f.coat('cloth', '#fff0dc', shade='#c9708a', shine=0)


@f.under
def pattern(t):
    a = np.arctan2(t.P[:, 0], t.P[:, 2]); m = t.at('cloth'); y = t.P[:, 1]; u = a * .0185; k = t.bands(u, .0290, .5); v = t.bands(y, .0145 * 2, .5); t.fill(m * np.clip(k + v, 0, 1), '#ff8d6b'); t.fill(m * k * v, '#e02b38')       # gingham
    r = np.hypot(t.P[:, 0], t.P[:, 1] - .42); b = t.at('base') * (t.N[:, 2] > .5); t.fill(b * t.edge(r - .083 - .006 * np.sin(4 * np.arctan2(t.P[:, 0], t.P[:, 1]))), '#ff7597'); [t.fill(b * t.line(r - q, .0011), '#231d52') for q in (.094, .102, .110)]
    w = t.at('well'); n = t.noise(26, 3, 4); t.fill(w * ss(.60, .63, n), '#ff7a1f'); t.fill(w * ss(.70, .73, n), '#c23a10')                                              # burnt sauce at the wall


def behind(cv):
    cv.brush([(0, 34), (1, 10), (0, -14), (-1, -30)], [1.2, 2.2, 2.0, 1.0], '#b8245f', taper=(.4, .4)); cv.brush([(-30, -16), (-18, -28), (-3, -26)], 1.8, '#b8245f'); cv.brush([(30, -16), (18, -28), (3, -26)], 1.8, '#b8245f')
    for s in (-1, 1): cv.put(cv.mask(ellipse((s * 19, 8), 6.5, 5.0)), '#ffa0b4')
    cv.brush([(18, 22), (24, 18), (26, 11)], 1.6, '#ffe3dc'); cv.shape([(-34, 4, 1), (-20, 12, 1), (-17, 6, 1), (-31, -2, 1)], '#ffe0a8', 1.4, tone='#c98a4a', smooth=False)
    for i in range(3): cv.put(cv.mask(ellipse((-28 + 3.2 * i, 3 + 1.8 * i), .8)))


@f.over
def drawings(t):
    t.decal((0, .42, .03), (0, 0, 1), .19, behind, on='base', depth=.03, ppm=10)
    for s in (-1, 1):
        t.stroke([(s * .012, .4930, -.034), (s * .009, .4780, -.036)], .0026, on='pig'); t.stroke([(s * .086, .4050, -.030), (s * .092, .3900, -.028), (s * .088, .3750, -.026)], .0022, on='pig')
        for i in range(3): t.stroke([(s * (.066 + .008 * i), .4120 - .010 * i, -.036), (s * (.0665 + .008 * i), .4112 - .010 * i, -.036)], .0020, '#b8245f', on='pig', taper=(0, 0))
        t.stroke([(s * .104, .5400, -.02), (s * .118, .5720, -.03), (s * .122, .5950, -.04)], .0022, '#7a1648', on='earin')
    t.stitch([(.028, .5200, -.022), (.046, .5330, -.018), (.068, .5360, -.012)], color='#fff0dc', w=.0016, on='pig', cross=False)
    for x, y, d in ((-.12, .30, 40), (.13, .52, -30), (.02, .285, 80)): t.stroke([(x, y, -.0), (x + .02 * np.cos(np.radians(d)), y + .02 * np.sin(np.radians(d)), 0)], .0016, '#aab8ff')


# ---- moves
LIDS = 'lid* rx-14'
f.clip('idle', 2.8, loop=True, fn=lambda p, t, u: p.add(LIDS).rot('snout', 5 * bump(u, .30, .36) - 5 * bump(u, .36, .42) + 5 * bump(u, .42, .48)).size('snout', 1 + .05 * wave(u, 2)).rot('jaw', 2 * wave(u)).rot('lidL', -62 * bump(u, .62, .69)).rot('lidR', -62 * bump(u, .62, .69)).rot('eyeL', 0, 14 * bump(u, .05, .30) - 16 * bump(u, .72, .95)).rot('eyeR', 0, 14 * bump(u, .05, .30) - 16 * bump(u, .72, .95)).rot('earL', -22 * bump(u, .14, .20) - 14 * bump(u, .20, .26)).rot('earR', -26 * bump(u, .80, .87)), follow=[(['tail', 'tail1'], 3., .2)])


def clang(p, t, u):
    k = np.exp(-t * 9); q = np.sin(t * 70); p.add(LIDS); p.rot('disk', 5 * k * q, 0, 3 * k * np.sin(t * 55)); p.size('face', 1 + .10 * k * np.cos(t * 60), 1 + .08 * k * np.cos(t * 60), 1 - .45 * bump(t, -.05, .12) + .2 * bump(t, .12, .26)); p.size('snout', 1 + .30 * bump(t, -.04, .14), None, 1 - .55 * bump(t, -.04, .14) + .35 * bump(t, .14, .30))
    s = key(t, (0, -50), (.22, -58), (.32, 14, 'out'), (.45, 0)); p.rot('lidL', s); p.rot('lidR', s); s = key(t, (0, 40), (.22, 36), (.32, 0)); p.rot('lowL', s); p.rot('lowR', s); p.rot('jaw', key(t, (0, -24), (.10, 8), (.24, -16), (.45, 0))); a = 46 * np.exp(-t * 6) * np.sin(t * 34 + .9); p.rot('earL', a); p.rot('earR', a * .9); p.rot('ear1L', a * .7); p.rot('ear1R', a * .7); p.rot('tail', 60 * np.exp(-t * 6) * np.sin(t * 40)); p.size('tail', 1, 1, 1 + .8 * np.exp(-t * 8) * np.cos(t * 50))


f.clip('clang', .45, fn=clang, events=dict(strike=.01))
f.point('face', 'disk', C, model=True)

if __name__ == '__main__': f.main()

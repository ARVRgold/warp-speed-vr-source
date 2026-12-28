"""THE AXE: a solid-body guitar held by the neck. The body is a horned head that bites its own neck; the fretboard is its tongue."""
from _prop import *                                                                                                               # noqa: F401,F403
import numpy as np

f = Prop('axe', 'THE AXE', 'Six strings, two horns, no manners.', kind='hand', floor=1, size=1.42, height=1.42, radius=.25, need='slam', light=(-.35, .60, -.72), two=2, pen=.0021, accent='#ff2f4e', outline=.85, pitch=6.5, open_=.85, fps=40,
         show=dict(eye=dict(fov=84, target=(.05, .05, .55)), close=dict(yaw=196, pitch=6, zoom=2.1, at=(0, .60, 0)), more=[dict(yaw=0, pitch=5, zoom=2.0, at=(0, .62, 0)), dict(yaw=235, pitch=10, zoom=2.0, at=(0, .60, 0)), dict(yaw=200, pitch=5, zoom=2.6, at=(0, -.15, 0)), dict(clip='slam', t=.06, yaw=190, pitch=5, zoom=1.9, at=(0, .62, 0))]))
f.bone('root', None, (0, 0, 0)); f.bone('body', 'root', (0, .34, 0)); f.bone('jaw', 'body', (0, .44, 0)); f.bone('brow', 'body', (0, .66, -.03)); f.bone('hum', 'root', (0, .14, -.036)); f.bone('cable', 'body', (.165, .47, .002)); f.bone('cable1', 'cable', (.215, .38, .010))

# ---- the body: a slab with a carved front
half = [(0, .318, 1), (.046, .330), (.090, .352), (.150, .318), (.186, .300, 1), (.196, .372), (.172, .440), (.150, .500), (.158, .560), (.196, .640), (.204, .705), (.176, .762), (.110, .790), (.045, .782), (0, .772, 1)]
H = path(half, step=.006)[:, :2]; OUTL = np.vstack([H, (H * (-1, 1))[::-1][1:-1]])
S = Sculpt(res=.0056, zone='red', bone='body')
S.add(extrude((0, 0, .002), OUTL[::3], .021, .014)).add(ell((0, .600, -.008), (.150, .130, .034)), .02).add(ell((0, .520, -.016), (.074, .070, .036)), .025)
S.pair(ell((-.082, .668, -.034), (.076, .024, .026), (0, 0, -19)), .012, 'red', 'brow').pair(ell((-.128, .500, -.012), (.036, .054, .026), (0, 0, 14)), .02)
S.cut(ell((0, .402, -.034), (.112, .066, .034)), .008, 'mouth').pair(ell((-.084, .588, -.050), (.048, .036, .026)), .008, 'socket', op=1)
f.sculpt('body', S, tris=1860, weights=Soft(.03), line=1.)
f.eye('eyeL', (-.084, .588, -.030), .0385, 'body', deg=(2, 186, 0), iris='#ffe03a', pupil=.62, irisr=.80, slit=.30, white='#fff1c4', lid='#c4143c', lidopen=34, lidtilt=22, low='#8f0f3c', lowopen=36, glow=.55, veins=5, dens=1.5, n=11)

# ---- horns: one proud, one broken and taped
hr = lambda t: .040 * (1 - t) ** .72 + .002                                                                                      # noqa: E731
hl = spline([(-.165, .738, .002), (-.232, .762, -.004), (-.292, .832, -.012), (-.290, .925, -.020), (-.232, .992, -.026)], 30); f.add('hornL', pipe(hl, hr(np.linspace(0, 1, 30)) * (1 + .06 * np.sin(np.arange(30) * 2.1)), 9, 13, up=(0, 0, 1)), 'horn', 'body', dens=1.)
hb = hl[:20] * (-1, 1, 1); f.add('hornR', pipe(hb, hr(np.linspace(0, 1, 30))[:20] * (1 + .06 * np.sin(np.arange(20) * 2.1)), 9, 9, up=(0, 0, 1), cap='flat'), 'horn', 'body'); f.add('splints', merge(*[horn(hb[-1] + (dx, -.006, dz), hb[-1] + (dx * 1.3, .020 + .012 * (i % 2), dz * 1.2), .0085, n=4, rows=3) for i, (dx, dz) in enumerate(((-.012, .004), (.002, -.010), (.012, .006)))]), 'horn', 'body', line=.6)
f.add('cuffs', same([turned([(.0395, -.013), (.0455, -.011), (.0455, .011), (.0395, .013), (.030, .013), (.030, -.013), (.0395, -.013)], 10, at=q, axis=d) for q, d in ((hl[3], hl[5] - hl[1]), (hl[3] * (-1, 1, 1), (hl[5] - hl[1]) * (-1, 1, 1)))]), 'steel', 'body', line=.8)

# ---- neck = tongue
f.add('neck', pipe([(0, .390, .002), (0, .330, .004), (0, .10, .004), (0, -.10, .004), (0, -.262, .004), (0, -.30, .008)], [.0275, .0262, .0245, .0235, .0225, .0210], 12, 7, flat=.80, up=(1, 0, 0)), 'maple', 'root', line=.9)
f.add('board', merge(plate([(-.0245, -.268), (.0245, -.268), (.0300, .400), (.0265, .438), (.0120, .458), (-.0120, .458), (-.0265, .438), (-.0300, .400)], .011, .0030, at=(0, 0, -.0205)).zoned('board'), rounded((.050, .0085, .0125), .002, at=(0, -.272, -.0225)).zoned('bone')), 'board', 'root', line=.8)
ys = -.268 + (.72 * (1 - 2. ** (-np.arange(1, 25) / 12.))) * 1.30; ys = ys[ys < .39]
f.add('frets', same([wire([(-.0250, y, -.0262), (.0250, y, -.0262)], .0020, 4, 2) for y in ys]), 'steel', 'root', line=.25, contact=.4)
sx = np.linspace(-.0172, .0172, 6); f.add('strings', same([pipe([(x * 1.02, -.275, -.0305), (x * 1.10, -.05, -.0318), (x * 1.2, .16, -.0325), (x * 1.3, .40, -.0420), (x * 1.42, .530, -.0690), (x * 1.5, .690, -.0600)], .00115, 3, 9, cap='flat', smooth=False) for x in sx]), 'string', lambda V: dict(hum=ss(-.27, .05, V[:, 1]) * ss(.45, .22, V[:, 1]), root=1 - ss(-.27, .05, V[:, 1]) * ss(.45, .22, V[:, 1])), line=.14, contact=0, wobble=lambda V: 0 * V[:, 0])

f.add('bolts', merge(plate([(-.030, .312), (.030, .312), (.034, .350), (.026, .392), (0, .404), (-.026, .392), (-.034, .350)], .008, .0025, at=(0, 0, .0275)).zoned('steel'), same([turned([(0, 0), (.0060, 0), (.0050, .0035), (0, .0045)], 6, at=(x, y, .0310), axis=(0, 0, 1)) for x, y in ((-.019, .330), (.019, .330), (-.014, .380), (.014, .380))]).zoned('brass')), 'steel', 'body', line=.7)

# ---- the bite
f.add('teethup', teeth([(-.088, .4320, -.030), (-.060, .4540, -.0450), (0, .4660, -.0500), (.060, .4540, -.0450), (.088, .4320, -.030)], 8, [.036, .064, .040, .030, .030, .040, .064, .036], (0, -1, -.12), .0115, jitter=.08, k=5, shrink=0), 'bone', 'body', line=.75, contact=.7)
f.add('teethlow', teeth([(-.090, .3680, -.020), (-.062, .3460, -.026), (-.036, .3380, -.028)], 3, [.026, .046, .030], (.12, 1, -.12), .0105, jitter=.05, k=5, shrink=0), 'bone', 'jaw', line=.75, contact=.7); f.add('teethlowr', teeth([(.036, .3380, -.028), (.062, .3460, -.026), (.090, .3680, -.020)], 3, [.030, .046, .026], (-.12, 1, -.12), .0105, jitter=.05, k=5, shrink=0), 'bone', 'jaw', line=.75, contact=.7)
f.add('gums', pipe([(-.094, .420, -.026), (-.062, .456, -.040), (0, .470, -.046), (.062, .456, -.040), (.094, .420, -.026)], .0110, 6, 11), 'gum', 'body', line=.6)

# ---- hardware
f.add('pickup', merge(rounded((.090, .040, .022), .006, at=(0, .530, -.0545)).zoned('steel'), same([turned([(0, 0), (.0042, 0), (.0036, .0034), (0, .0040)], 5, at=(x * 1.42, .530, -.0650), axis=(0, 0, -1)) for x in sx]).zoned('brass')), 'steel', 'body', line=.7)
f.add('bridge', merge(rounded((.112, .022, .020), .007, at=(0, .692, -.0510)).zoned('steel'), *[rounded((.0085, .016, .010), .0025, at=(x * 1.5, .690, -.0610)).zoned('brass') for x in sx], *[turned([(0, 0), (.0105, 0), (.0090, .012), (0, .0140)], 7, at=(s * .062, .692, -.0440), axis=(0, 0, -1)).zoned('brass') for s in (-1, 1)]), 'steel', 'body', line=.65)
f.add('knobs', same([turned([(0, 0), (.0170, 0), (.0180, .004), (.0150, .0155), (.0120, .0185), (0, .0185)], 12, at=q, axis=(0, .05, -1), shape=lambda a, y: 1 + .05 * np.sign(np.sin(a * 6))) for q in ((.132, .458, -.026), (.150, .408, -.0215))]), 'brass', 'body', line=.75)
f.add('cable', merge(turned([(0, 0), (.0110, 0), (.0110, .012), (.0060, .034), (0, .034)], 7, at=(.160, .474, .002), axis=(1, -.35, 0)).zoned('steel'), pipe([(.186, .464, .002), (.212, .446, .004), (.226, .400, .008), (.212, .352, .014), (.222, .312, .010), (.236, .296, .004)], .0056, 5, 10).zoned('cable'), *[horn((.236, .296, .004), (.236 + dx, .276, .004 + dz), .0022, n=3, rows=3).zoned('brass') for dx, dz in ((.016, 0), (.006, .010), (.004, -.010))]), 'cable', Chain(['body', 'cable', 'cable1'], (.236, .296, .004)), wobble=lambda V: .9 * ss(.46, .32, V[:, 1]), line=.6)

# ---- the headstock: the devil's other end
HS = path([(0, -.278, 1), (.026, -.282), (.034, -.330), (.040, -.372), (.082, -.372, 1), (.050, -.420), (0, -.492, 1)], step=.012)[:, :2]; HS = np.vstack([HS, (HS * (-1, 1))[::-1][1:-1]])
f.add('head', plate(HS, .020, .0045, at=(0, 0, .006), dome=.0), 'red', 'root', line=.9)
f.add('posts', same([turned([(0, 0), (.0062, 0), (.0072, .0145), (0, .0160)], 6, at=(s * (.0165 + .003 * i), -.312 - .029 * i, -.0035), axis=(0, 0, -1)) for i in range(3) for s in (-1, 1)]), 'steel', 'root', line=.5)
f.add('pegs', same([merge(pipe([(s * .026, -.312 - .029 * i, .008), (s * (.050 + .006 * i), -.312 - .029 * i, .008)], .0032, 4, 2, cap='flat'), globe((s * (.058 + .006 * i), -.312 - .029 * i, .008), (.0100, .0078, .0046), 7, 4)) for i in range(3) for s in (-1, 1)]), 'brass', 'root', line=.6)

# ---- colors
f.coat('red', '#e3123f', shade='#6d0a3e', hi='#ff8a7a', rim='#ff7a1f', shine=.35, scuff=.35); f.coat('mouth', '#3d0626', light=0, ao=.6); f.coat('socket', '#4a0830', light=0, line=.8); f.coat('gum', '#ff5f8a', shade='#a3124e', shine=.6); f.coat('horn', '#ffe9c2', shade='#c0662e', hi='#fffaf0', shine=.35, scuff=.3); f.coat('bone', '#fff6e0', shade='#d99a4a', shine=.55)
f.coat('maple', '#ffb84a', shade='#b8531c', hi='#ffe6a8', shine=.35, scuff=.3); f.coat('board', '#3a1f52', shade='#1c0c30', hi='#7f58b0', shine=.12, light=.4); f.coat('steel', '#c4e6ea', shade='#3f6f92', shine=.85); f.coat('string', '#eaf6ff', shade='#8fb0c8', shine=.8, line=0, glow=.25); f.coat('brass', '#ffd23a', shade='#a8520f', shine=.8); f.coat('cable', '#20c9b7', shade='#0b5f74', shine=.4);
from scipy.spatial import cKDTree
DD = cKDTree(OUTL)


@f.under
def lacquer(t):
    m = t.at('red') * (t.P[:, 1] > 0); d, _ = DD.query(t.P[:, :2], workers=4); face = np.abs(t.N[:, 2]); P = t.P; n = .030 * (t.noise(9, 2, 3) - .5)
    r = np.arctan2(P[:, 0], P[:, 1] - .56); lick = .026 + .032 * np.abs(np.sin(r * 5.5 + 5 * n * 12)) ** 1.6 + n; back = P[:, 2] > .002
    t.fill(m * back * t.edge(d - lick - .024), '#ff7a1f'); t.fill(m * back * t.edge(d - lick - .010), '#ffd23a'); t.fill(m * ~back * t.edge(d - .55 * lick - .010) * (P[:, 1] > .47), '#ff5a1f'); t.fill(m * ~back * t.edge(d - .55 * lick) * (P[:, 1] > .47), '#ffc02a')
    t.fill(m * (face < .62), '#2a0f38'); t.fill(m * t.line(d - .0125, .0032) * (face > .5), '#fff3d6'); h = t.at('red') * (P[:, 1] < 0); t.fill(h * (face < .6), '#2a0f38')
    b = t.at('board'); t.fill(b * t.edge(-(P[:, 1] - .372 - .010 * np.sin(P[:, 0] * 190))), '#ff5f8a')                             # the last frets are tongue
    for i, y in enumerate((ys[:-1] + ys[1:])[[1, 3, 5, 7, 10, 13]] / 2 if len(ys) > 14 else []): t.fill(b * t.edge(np.abs(P[:, 0]) * 1. + np.abs(P[:, 1] - y) * .8 - .0095), '#fff3d6')


def back(cv):
    """The side the foes see: an eye on fire."""
    cv.put(cv.mask(star((0, 0), 46, 27, 13, 7, jitter=.35)), '#ffd23a'); cv.put(cv.mask(star((0, 0), 40, 25, 13, 7, jitter=.35)), '#ff7a1f'); M = cv.shape([(-34, 0, 1), (-17, 15), (3, 19), (20, 14), (35, 1, 1), (18, -13), (0, -17), (-18, -12)], '#fff6e0', 2.0, tone='#e0a070', depth=.5)
    with cv.inside(M):
        for i in range(9): a = np.radians(i * 40 + 12); cv.brush([(np.cos(a) * 33, np.sin(a) * 18), (np.cos(a + .1) * 24, np.sin(a + .1) * 13), (np.cos(a) * 16, np.sin(a) * 11)], .7, '#e3123f', taper=(0, .8))
        cv.put(cv.mask(ellipse((0, 1), 16.5))); cv.put(cv.mask(ellipse((0, 1), 14.6)), '#20c9b7'); cv.rays((0, 1), 8.5, 14.6, 16, 5, '#0b5f74', seed=4); cv.put(cv.mask(ellipse((0, 1), 4.6, 12.5))); cv.put(cv.mask(ellipse((-5.5, 7), 3.4, 2.8)), '#ffffff'); cv.put(cv.mask(ellipse((5, -5), 1.5)), '#ffffff')
    cv.brush([(-38, 9), (-20, 24), (4, 28), (26, 21), (39, 8)], [1.2, 3.2, 3.6, 2.6, 1.], taper=(.2, .3)); cv.brush([(-26, -14), (0, -22), (26, -14)], 1.5)
    for x in (-22, -8, 7, 21): cv.brush([(x, 25), (x * 1.25, 37)], 2.0, taper=(0, .8))


@f.over
def drawings(t):
    t.decal((0, .565, .03), (0, 0, 1), .335, back, on='red', depth=.035, ppm=9)
    for s in (-1, 1):
        for i in range(3): t.stroke([(s * .012 * (i + .3), .640 + .013 * i, -.044), (s * (.010 + .013 * i), .622 + .006 * i, -.047)], .0030, on='red')
        for i in range(4): t.stroke([(s * (.105 + .010 * i), .5350 - .016 * i, -.036), (s * (.140 + .006 * i), .5200 - .017 * i, -.026)], .0024, '#6d0a3e', on='red')
        t.stroke([(s * .046, .508, -.050), (s * .070, .484, -.040), (s * .108, .456, -.030)], .0032, on='red')
    for hs in (hl, hb):
        for k in range(7, len(hs) - 1, 3):
            d = hs[k + 1] - hs[k - 1]; d = d / np.linalg.norm(d); a = np.linspace(0, TAU, 14); e1 = np.cross(d, (0, 0, 1)); e1 /= np.linalg.norm(e1); e2 = np.cross(d, e1); rr = hr(k / 29.); t.stroke(hs[k] + rr * (np.cos(a)[:, None] * e1 + np.sin(a)[:, None] * e2), .0016 + .02 * rr, '#c0662e', on='horn', taper=(0, 0))
    t.stroke([(-.012, .742, -.03), (.004, .728, -.034), (-.004, .718, -.036), (.016, .700, -.036)], .0020, on='red'); t.stitch([(.062, .730, -.028), (.094, .742, -.024), (.122, .736, -.02)], color='#fff3d6', w=.0020, on='red', cross=True)
    for y in np.linspace(-.24, .28, 9): t.stroke([(-.012, y, .024), (.002, y + .012, .025), (.014, y + .004, .023)], .0014, '#b8531c', on='maple')
    t.decal((0, -.430, -.004), (0, 0, -1), .050, lambda cv: cv.put(cv.mask(star((0, 0), 34, 13, 5, 1, jitter=0, deg=90)), '#ffd23a'), on='red')


# ---- moves
f.clip('idle', 2.4, loop=True, fn=lambda p, t, u: p.add('lid* rx-10').rot('jaw', 1.5 * wave(u)).rot('lidL', -64 * bump(u, .55, .63)).rot('lidR', -64 * bump(u, .55, .63)).rot('eyeL', 0, 14 * wave(u)).rot('eyeR', 0, 14 * wave(u)).rot('cable', 0, 0, 5 * wave(u)).rot('cable1', 0, 0, 8 * wave(u, 1, .2)))
f.clip('slam', .7, fn=lambda p, t, u: p.add('lid* rx-10').move('hum', x=.011 * np.exp(-t * 5) * np.sin(t * 120), z=.004 * np.exp(-t * 5) * np.sin(t * 97)).rot('lidL', key(t, (0, 40), (.35, 40), (.7, 0))).rot('lidR', key(t, (0, 40), (.35, 40), (.7, 0))).size('eyeL', 1 + .30 * np.exp(-t * 5)).size('eyeR', 1 + .30 * np.exp(-t * 5)).move('jaw', y=-.026 * bump(t, -.10, .5)).move('brow', y=.022 * bump(t, -.1, .55)).size('body', 1 + .05 * np.exp(-t * 9) * np.cos(t * 60), 1 - .06 * np.exp(-t * 9) * np.cos(t * 60), 1).rot('cable', 0, 0, 40 * np.exp(-t * 4) * np.sin(t * 22)).rot('cable1', 0, 0, 40 * np.exp(-t * 4) * np.sin(t * 22 - .8)), events=dict(strike=.01))
f.point('tip', 'body', (0, .95, 0), model=True); f.point('face', 'body', (0, .56, -.05), model=True)

if __name__ == '__main__': f.main()

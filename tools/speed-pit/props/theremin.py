"""THEREMIN: a lightning bug the size of a mouse that sits on the fist, looks at its owner and cannot wait. Two horns for antennas, a tube for a behind."""
from _prop import *                                                                                                               # noqa: F401,F403
import numpy as np

f = Prop('theremin', 'THEREMIN GLOVES', 'Hands apart: a choir. Hands together: a sentence.', kind='hand', floor=0, size=.30, height=.30, radius=.12, light=(-.25, .70, -.66), pen=.0011, accent='#b8ff2a', outline=.6, pitch=5.5, open_=.8,
         show=dict(eye=dict(fov=52, target=(.13, -.09, .48)), close=dict(yaw=192, pitch=8, zoom=1.15, at=(0, .125, 0)), more=[dict(yaw=60, pitch=18, zoom=1.2), dict(yaw=300, pitch=30, zoom=1.2), dict(yaw=180, pitch=60, zoom=1.2), dict(yaw=20, pitch=4, zoom=1.2)], strip=(195, 10)))
f.bone('root', None, (0, 0, 0)); f.bone('body', 'root', (0, .080, .010)); f.bone('head', 'body', (0, .098, -.022)); f.bone('jaw', 'head', (0, .0880, -.030)); f.bone('bulb', 'body', (0, .100, .036))
for s, n in ((-1, 'L'), (1, 'R')): f.bone('ant' + n, 'head', (s * .0165, .130, -.014)); f.bone('ant1' + n, 'ant' + n, (s * .046, .190, -.004)); f.bone('wing' + n, 'body', (s * .022, .108, .014))
# ---- the rod in the fist, the clamp on top of it
f.add('rod', turned([(0, -.060), (.0120, -.060), (.0160, -.055), (.0160, -.046), (.0125, -.042), (.0125, .046), (.0230, .050), (.0250, .056), (.0230, .062), (0, .062)], 14, zones=['chrome'] * 4 + ['grip'] + ['chrome'] * 4), 'grip', 'root', line=.7)
# ---- body: thorax, a head with cheeks, the glowing tube behind it
S = Sculpt(.0022, 'skin', 'body'); S.add(ell((0, .0800, .0100), (.0300, .0230, .0320))); S.add(ell((0, .1020, -.0220), (.0360, .0290, .0290), (6, 0, 0)), .008, None, 'head'); S.pair(ell((-.0240, .0920, -.0330), (.0150, .0125, .0150)), .008, None, 'head'); S.pair(ell((-.0165, .1280, -.0160), (.0100, .0095, .0100)), .008, None, 'head')
S.cut(ell((0, .0860, -.0520), (.0230, .0098, .0170), (-6, 0, 0)), .003, 'mouth', 'head')
f.sculpt('body', S, 1600, Soft(.010), wobble=.10, dens=1.25)
f.add('teethU', teeth([(-.0205, .0925, -.0440), (-.011, .0925, -.0500), (0, .0920, -.0520), (.011, .0925, -.0500), (.0205, .0925, -.0440)], 7, [.007, .010, .0085, .010, .007], (0, -1, 0), .0034, jitter=.1, k=5, shrink=0), 'bone', 'head', line=.5, contact=.15)
f.add('teethD', teeth([(-.0170, .0785, -.0440), (0, .0770, -.0510), (.0170, .0785, -.0440)], 5, [.006, .008, .006], (0, 1, 0), .0032, jitter=.1, k=5, shrink=0, skip=(2,)), 'bone', 'jaw', line=.5, contact=.15)
f.eye('eyeL', (-.0185, .1140, -.0400), .0170, 'head', deg=(-4, 190, 0), flat=.70, iris='#ff3fa8', pupil=.36, irisr=.66, white='#fbffe8', lid='#8a4af0', lidopen=20, lidtilt=20, glow=.5, veins=4, n=14, dens=1.45); f.get('eyeL').contact = 0; f.coats_['eyeL'].shine = .30; f.deepen(1.08, 'lidL')
rib = lambda a, y: 1. + 0 * a                                                                                                    # noqa: E731
f.add('bulb', turned([(0, 0), (.0225, 0), (.0250, .004), (.0275, .010), (.0262, .0125), (.0290, .018), (.0302, .024), (.0288, .0268), (.0305, .032), (.0300, .039), (.0282, .0415), (.0280, .047), (.0215, .057), (.0110, .0630), (0, .0650)], 18, at=(0, .0960, .0280), axis=(0, .42, 1)), 'glow', 'bulb', line=.8, wobble=.15, dens=1.2)
f.add('ringB', ring((0, .0970, .0290), .0262, .0044, 18, 5, deg=(67, 0, 0)), 'chrome', 'bulb', line=.6, contact=.5)
# ---- antennas: two rods with coils and a ball
for q, r, nm, z in (([(-.0165, .128, -.014), (-.030, .160, -.010), (-.046, .190, -.004), (-.052, .222, .004), (-.050, .246, .010)], [.0052, .0040, .0034, .0030, .0028], 'antL', 'chrome'),): f.add(nm, pipe(q, r, 8, 13), z, lambda V: dict(ant1L=ss(.175, .200, V[:, 1]), antL=1 - ss(.175, .200, V[:, 1])), line=.7)
f.mirror('antL')
f.add('coilL', spring((-.0315, .1640, -.0092), (-.0500, .2060, 0), .0078, .0019, 5, 4, 32), 'copper', lambda V: dict(ant1L=ss(.175, .200, V[:, 1]), antL=1 - ss(.175, .200, V[:, 1])), line=.5, contact=.4, dens=.9); f.mirror('coilL')
f.add('ballL', globe((-.0495, .2560, .0125), .0142, 14, 9), 'orb', 'ant1L', line=.8, dens=1.2); f.mirror('ballL')
f.add('cupL', turned([(0, 0), (.0085, 0), (.0105, .003), (.0085, .0070), (0, .0070)], 10, at=(-.0502, .2380, .0076), axis=(.04, 1, .27)), 'copper', 'ant1L', line=.5, contact=.5); f.mirror('cupL')
# ---- wings of tin foil, six legs that will not let go
f.add('wingL', plate(path([(0, 0, 1), (-.022, .014), (-.052, .022), (-.076, .014), (-.080, .002), (-.062, -.006), (-.070, -.018), (-.046, -.022), (-.020, -.014)], step=.006)[:, :2], .0032, .0012).at((-.0200, .1050, .0200), (62, 24, 24)), 'wing', 'wingL', line=.7, contact=.4); f.mirror('wingL')
for i, (y0, z0, z1, y1) in enumerate(((.082, -.006, -.030, .006), (.078, .012, .012, -.014), (.076, .028, .044, .004))):
    f.add('leg%dL' % i, pipe([(-.022, y0, z0), (-.043, y0 + .002, z0 + (z1 - z0) * .3), (-.0540, .046, z0 + (z1 - z0) * .7), (-.0500, .020, z1), (-.0455, y1 + .004, z1)], [.0062, .0056, .0054, .0044, .0024], 6, 9), 'skin', 'root' if i else 'root', line=.6, wobble=.05, contact=.4); f.mirror('leg%dL' % i)
    f.add('knee%dL' % i, globe((-.0545, .0475, z0 + (z1 - z0) * .7), (.0074, .0074, .0074), 8, 6), 'chrome', 'root', line=.5, contact=.3); f.mirror('knee%dL' % i)

f.coat('skin', '#7a3cf0', shade='#36128c', hi='#d8a8ff', shine=.22, scuff=.1, crease=.6); f.coat('mouth', '#3a0640', shade='#1c0326', light=0); f.coat('bone', '#fbfff0', shade='#c8d890', shine=.6, ao=.4); f.coat('glow', '#b8ff2a', shade='#3fc84a', hi='#fbffd0', shine=.45, glow=.75, ao=.2, crease=.4); f.coat('chrome', '#c8dcf4', shade='#4a5ab8', hi='#ffffff', shine=.85); f.coat('grip', '#2f2466', shade='#160f3a', shine=.1); f.coat('copper', '#ff9a3c', shade='#a5371c', hi='#ffe0b0', shine=.7)
f.coat('orb', '#8df4ff', shade='#2a7af0', hi='#ffffff', shine=.9, glow=.55, ao=.2); f.coat('wing', '#a8fff0', shade='#38b8d8', hi='#ffffff', shine=.30, glow=.25)


@f.under
def hide(t):
    P = t.P; s = t.at('body'); b = s * t.edge(np.hypot(P[:, 0] / .030, (P[:, 1] - .083) / .017) * .02 - .020) * (P[:, 2] < -.028); t.fill(b, '#c49aff')      # a pale muzzle round the mouth
    n = t.noise(80, 2, 5); t.fill(s * (n > .68) * (P[:, 2] > -.03), '#5a22c8'); a = np.arctan2(P[:, 0], P[:, 1] - .10); u = (P[:, 1] - .096) * .387 + (P[:, 2] - .028) * .922
    g = t.at('glow'); t.fill(g * t.edge(np.abs(np.mod(u - .0115, .0147) - .0) - .0014), '#2f9c4a'); z = np.abs(np.mod(a * 5 / np.pi, 2) - 1) * .006; t.fill(g * t.line(u - .0185 - z, .0012), '#f8ffd0'); t.fill(g * t.line(u - .0335 - z, .0012), '#f8ffd0')
    for k in range(3): l = t.at('leg%dL' % k); t.fill(l * t.bands(P[:, 1], .012, .35, .1), '#b8ff2a')
    w = t.at('wing'); t.fill(w * (t.noise(60, 2, 9) > .62), '#d8fffa')


@f.over
def ink(t):
    for s in (-1, 1):
        t.stroke([(s * .006, .1290, -.046), (s * .018, .1360, -.040), (s * .032, .1330, -.030)], .0026, on='body', depth=.02, taper=(.1, .4))
        t.stroke([(s * .0240, .0880, -.0500), (s * .0300, .0940, -.0430), (s * .0290, .1000, -.0410)], .0012, on='body', depth=.02); t.stroke([(s * .020, .105, .024), (s * .046, .116, .030), (s * .074, .122, .020)], .0008, '#1f7ab0', on='wing', depth=.03); t.stroke([(s * .030, .108, .030), (s * .052, .104, .044)], .0008, '#1f7ab0', on='wing', depth=.03)
        t.stroke([(s * .012, .067, -.040), (s * .020, .070, -.038)], .0010, on='body', depth=.02)
    t.spots(10, .0024, '#b8ff2a', on='body', seed=8)


def buzz(p, t, u):
    p.rot('body', 2 * wave(u, 2), 0, 2.5 * wave(u, 1)).rot('head', 3 * wave(u, 2, .2), 7 * key(u, (0, 0), (.30, 0), (.36, 1), (.55, 1), (.62, -1), (.80, -1), (.88, 0), (1, 0)), 8 * key(u, (0, 0), (.30, 0), (.36, 1), (.55, 1), (.62, -1), (.80, -1), (.88, 0), (1, 0))).rot('jaw', 4 + 4 * wave(u, 3)); p.size('bulb', 1 + .07 * wave(u, 2) + .03 * wave(u, 6))
    for n, s in (('L', -1), ('R', 1)): p.rot('ant' + n, 5 * wave(u, 1, .1 * s), 0, s * 5 * wave(u, 2)).rot('ant1' + n, 7 * wave(u, 2, -.12), 0, s * 9 * wave(u, 2, -.14)).rot('wing' + n, 0, 0, s * (6 * wave(u, 1) + 30 * (bump(u, .10, .13) + bump(u, .13, .16) + bump(u, .16, .19) + bump(u, .66, .69) + bump(u, .69, .72)))).rot('lid' + n, 80 * bump(u, .22, .29) + 14 * bump(u, .36, .55)).rot('eye' + n, 6 * wave(u, 1), 0, 0)


f.clip('idle', 3., loop=True, fn=buzz)
f.point('tip', 'head', (0, .256, .012), model=True)
if __name__ == '__main__': f.main()

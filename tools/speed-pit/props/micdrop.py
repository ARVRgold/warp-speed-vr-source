"""MIC DROP, two things: `micdrop` is the handle, a cobra that swallowed a cable reel; `michead` is the fat old microphone at the end of the cable, all grille, grin and spikes."""
import sys
from _prop import *                                                                                                               # noqa: F401,F403
import numpy as np
ID = sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith('-') else 'micdrop'


def handle():
    f = Prop('micdrop', 'MIC DROP', 'Say it, then let go.', kind='hand', floor=0, size=.30, height=.30, radius=.09, light=(-.35, .60, -.72), pen=.0012, accent='#22d3ff', outline=.6, pitch=5.5, open_=.8,
             show=dict(eye=dict(fov=52, target=(.13, -.13, .46)), close=dict(yaw=205, pitch=14, zoom=1.35, at=(0, .09, 0)), more=[dict(yaw=60, pitch=14, zoom=1.3, at=(0, .07, 0)), dict(yaw=300, pitch=20, zoom=1.3, at=(0, .07, 0)), dict(yaw=180, pitch=50, zoom=1.3, at=(0, .07, 0)), dict(yaw=0, pitch=6, zoom=1.2)], strip=(215, 12)))
    f.bone('root', None, (0, 0, 0)); f.bone('drum', 'root', (0, .0920, 0)); f.bone('crank', 'drum', (.058, .0920, 0)); f.bone('head', 'root', (0, .150, -.010)); f.bone('jaw', 'head', (0, .1520, -.010)); f.bone('tongue', 'jaw', (0, .150, -.045)); f.bone('tail', 'root', (0, -.066, 0)); f.bone('tail1', 'tail', (.010, -.090, -.012))
    # ---- grip: a snake skin sleeve with a brass foot, his rattle below it
    f.add('grip', turned([(0, -.062), (.0165, -.062), (.0195, -.054), (.0205, -.036), (.0190, -.016), (.0205, .004), (.0190, .024), (.0205, .040), (.0195, .050), (0, .050)], 16, scale=(.90, 1, 1.08)), 'grip', 'root', line=.8, dens=1.1)
    f.add('ferrule', turned([(0, .044), (.0235, .044), (.0265, .049), (.0265, .056), (.0225, .061), (0, .061)], 16), 'brass', 'root', line=.7, contact=.5)
    f.add('rattle', [turned([(0, -.007), (r * .7, -.007), (r, -.002), (r, .003), (r * .72, .008), (0, .008)], 12, at=(x, y, z), axis=(-.35 * k * .3, 1, .25 * k * .3)) for k, (x, y, z, r) in enumerate(((0, -.0700, 0, .0185), (.003, -.0830, -.003, .0160), (.008, -.0950, -.008, .0135), (.014, -.1060, -.013, .0105), (.020, -.1150, -.018, .0072)))], 'rattle', lambda V: dict(root=ss(-.078, -.070, V[:, 1]), tail=(1 - ss(-.078, -.070, V[:, 1])) * ss(-.094, -.086, V[:, 1]), tail1=1 - ss(-.094, -.086, V[:, 1])), line=.7, contact=.5)
    # ---- the reel between two cheeks: hub caps with a spiral, cable in coils
    side = turned([(0, -.0040), (.0400, -.0040), (.0450, -.0052), (.0475, -.0022), (.0475, .0022), (.0450, .0052), (.0330, .0040), (.0150, .0075), (0, .0085)], 22, axis=(1, 0, 0))
    f.add('discR', side.at((.0320, .0920, 0)), 'disc', 'drum', line=.8, dens=1.1); f.add('discL', side.flip().at((-.0320, .0920, 0)), 'disc', 'drum', line=.8, dens=1.1)
    f.add('coil', [ring((x, .0920, 0), R, .0056, 20, 6, deg=(0, 0, 90)) for x, R in ((-.0220, .0340), (-.0110, .0365), (0, .0350), (.0110, .0370), (.0220, .0345))], 'cable', 'drum', line=.7, contact=.6, dens=.8)
    f.add('yoke', [plate(path([(-.018, 0, 1), (-.020, .030), (-.010, .046), (0, .050), (.010, .046), (.020, .030), (.018, 0, 1)], step=.007)[:, :2], .0060, .0018).at((s * .0430, .0500, 0), (0, 90, 0)) for s in (-1, 1)] + [rounded((.092, .0100, .0400), .003, at=(0, .0545, 0))], 'yoke', 'root', line=.8, contact=.5)
    f.add('crank', [wire([(.046, .0920, 0), (.060, .0920, 0), (.064, .0980, .006), (.064, .1130, .020)], .0040, 6, 9, cap='round'), pipe([(.062, .1130, .020), (.090, .1130, .020)], [.0070, .0090, .0070], 9, 5)], 'crank', 'drum', line=.7, contact=.4)
    # ---- the cobra's head on top of the yoke, looking back at its owner; the cable runs out of its mouth ring
    S = Sculpt(.0023, 'skin', 'head'); S.add(ell((0, .1620, -.0160), (.0300, .0190, .0360), (-8, 0, 0))); S.add(ell((0, .1590, -.0420), (.0205, .0130, .0200), (-4, 0, 0)), .010); S.pair(ell((-.0190, .1740, -.0220), (.0145, .0125, .0150)), .007); S.add(cone((0, .1600, .006), (0, .1330, .0270), .0220, .0150), .010); S.pair(ell((-.0085, .1660, -.0580), (.0042, .0036, .0046)), .004)
    S.cut(box((0, .1520, -.0460), (.05, .0045, .0360), .002), .003, 'mouth'); f.sculpt('head', S, 1150, 'head', wobble=.10, dens=1.2)
    f.add('hood', sheet(lambda u, v: np.stack([(u - .5) * 2 * (.022 + .034 * np.sin(np.pi * np.clip(v * .92 + .08, 0, 1)) ** .8), .1720 - .066 * v, .0180 + .012 * v - .030 * (2 * u - 1) ** 2 * np.sin(np.pi * v * .9 + .3)], 1), 10, 7, .0050, zones=('hoodF', 'hoodB')), 'hoodF', 'head', line=.8, wobble=.2, dens=1.1)
    J = Sculpt(.0023, 'belly', 'jaw'); J.add(ell((0, .1440, -.0300), (.0205, .0075, .0300), (-4, 0, 0))); f.sculpt('jaw', J, 260, 'jaw', dens=1.1, contact=.4)
    f.add('fangs', [horn((s * .0125, .1570, -.0540), (s * .0118, .1370, -.0590), .0040, (0, 0, -.003), 6, 5) for s in (-1, 1)] + [horn((s * x, .1560, z), (s * x, .1480, z - .001), .0030, (0, 0, 0), 5, 4) for s in (-1, 1) for x, z in ((.0175, -.0440), (.0045, -.0590), (.0195, -.0330))], 'bone', 'head', line=.5, contact=.2)
    f.add('tongue', pipe([(0, .1490, -.034), (0, .1500, -.060), (0, .1440, -.082), (0, .1340, -.092)], [.0046, .0044, .0040, .0034], 6, 7, flat=.5, up=(1, 0, 0)), 'tongue', 'tongue', line=.5, wobble=.4, contact=.2); f.add('fork', [horn((s * .001, .1350, -.0915), (s * .0085, .1210, -.0960), .0034, (s * .001, 0, -.002), 5, 4) for s in (-1, 1)], 'tongue', 'tongue', line=.5, wobble=.4, contact=.2)
    f.eye('eyeL', (-.0195, .1765, -.0275), .0138, 'head', deg=(-2, 196, 0), flat=.90, iris='#ffb81f', pupil=.44, irisr=.70, slit=.34, white='#f4ffe0', lid='#1fa8c8', lidopen=16, lidtilt=22, glow=.5, veins=3, n=13, dens=1.5); f.get('eyeL').contact = 0; f.coats_['eyeL'].shine = .35; f.coats_['lidL'].shine = .08
    f.add('guide', ring((0, .1200, 0), .0135, .0040, 14, 6), 'brass', 'root', line=.6, contact=.4); f.add('stalk', [pipe([(s * .040, .098, 0), (s * .030, .112, 0), (s * .015, .120, 0)], [.0050, .0044, .0040], 6, 5) for s in (-1, 1)], 'brass', 'root', line=.6, contact=.4)

    f.coat('grip', '#1fc0d8', shade='#154a9c', hi='#b8fff4', shine=.10, scuff=.2); f.coat('brass', '#ffc933', shade='#a4520f', shine=.8); f.coat('rattle', '#ffe2a0', shade='#c8743a', hi='#fffbe0', shine=.3); f.coat('disc', '#ff3f8c', shade='#8c0f5a', hi='#ffc4dc', shine=.25, scuff=.4); f.coat('cable', '#3a2c5c', shade='#170f30', hi='#a890e8', shine=.06); f.coat('yoke', '#ffa21f', shade='#b8461c', hi='#ffe69a', shine=.35, scuff=.6); f.coat('crank', '#d4e0ee', shade='#5a62a8', shine=.7)
    f.coat('skin', '#22c4e0', shade='#164aa8', hi='#c4fff4', shine=.22, scuff=.05, crease=.6); f.coat('belly', '#ffe9a8', shade='#e0954a', shine=.2); f.coat('mouth', '#d81f6a', shade='#6a0a3c', light=0); f.coat('bone', '#fffdf0', shade='#e6b46a', shine=.7, ao=.4); f.coat('tongue', '#ff3f6a', shade='#a80f3c', shine=.5); f.coat('hoodF', '#22c4e0', shade='#164aa8', hi='#c4fff4', shine=.08); f.coat('hoodB', '#ffe9a8', shade='#e0954a', hi='#fffbe0', shine=.08)

    @f.under
    def hide(t):
        P = t.P; a = np.arctan2(P[:, 0], P[:, 2]); m = t.at('grip'); n = 8; u = a * n / TAU; v = P[:, 1] / .0125; d = np.maximum(np.abs(np.mod(u + v, 1) - .5), np.abs(np.mod(u - v, 1) - .5)) * 1.55                      # diamonds
        t.fill(m * (d > .62), '#0f6ab8'); t.fill(m * (d < .16), '#ffe04a'); r = np.hypot(P[:, 1] - .092, P[:, 2]); b = np.arctan2(P[:, 1] - .092, P[:, 2]); q = t.at('disc'); w = np.mod(b / TAU * 3 + r / .030, 1); t.fill(q * (w < .5) * (r < .041) * (r > .010), '#ffe04a'); t.fill(q * t.edge(r - .0105), '#22d3ff'); t.fill(q * t.line(r - .0412, .0009), '#5a0a3c')
        s = t.at('skin'); x, y, z = P.T; w = z + .5 * np.abs(x) + .001 * np.sin(x * 300); t.fill(s * (z > -.040) * t.bands(w, .0145, .36, .12), '#0f6ab8'); t.fill(s * (t.noise(120, 1, 3) > .86), '#ffe04a')
        for k in ('hoodF', 'hoodB'): h = t.at(k); t.fill(h * t.edge(.0050 - (.056 - np.abs(x)) * .6 - .004) , '#0f6ab8')
        c = t.at('cable'); t.fill(c * t.bands(b * .034 + P[:, 0], .0135, .30, .05), '#8d6af0')

    def eyespot(cv):
        """The mark on the hood: two spectacles and a grin, what a snake charmer sees last."""
        for s in (-1, 1): cv.put(cv.mask(ellipse((s * 22, 8), 19)), INK); cv.put(cv.mask(ellipse((s * 22, 8), 15)), '#ff3f8c'); cv.put(cv.mask(ellipse((s * 22, 8), 7.5)), '#fff04a'); cv.put(cv.mask(ellipse((s * 22, 8), 3)), INK)
        cv.brush([(-34, -20), (-16, -32), (0, -28), (16, -32), (34, -20)], 5, INK, taper=(.3, .3)); [cv.tooth((k, -28), (k, -40), 7) for k in (-14, 14)]

    @f.over
    def ink(t):
        for z in ('hoodF', 'hoodB'): t.decal((0, .1380, .024), (0, 0, 1 if z == 'hoodB' else -1), .092, eyespot, on='hood', depth=.03)
        for s in (-1, 1): t.stroke([(s * .006, .1755, -.040), (s * .016, .1860, -.036), (s * .030, .1830, -.022)], .0024, on='skin', depth=.02, taper=(.1, .4)); t.stroke([(s * .021, .1590, -.044), (s * .028, .1580, -.028), (s * .029, .1620, -.018)], .0011, on='skin', depth=.02)
        for a in range(5): b = a / 5 * TAU; t.stroke([(s * .038, .092 + .0435 * np.cos(b + j), .0435 * np.sin(b + j)) for s in (1,) for j in (0, .25, .5)], .0009, '#ffc4dc', on='disc', depth=.02)
        t.stroke([(-.030, .058, -.022), (-.012, .056, -.022), (.006, .058, -.022)], .0009, '#ffe69a', on='yoke'); t.stitch([(-.034, .0545, -.022), (.034, .0545, -.022)], color='#fff3cf', w=.0008, on='yoke')

    f.clip('idle', 3.2, loop=True, fn=lambda p, t, u: p.rot('head', 3 * wave(u, 2), 9 * wave(u, 1), 6 * wave(u, 1, .2)).rot('jaw', -7 - 6 * wave(u, 1, .3)).rot('tongue', 14 * wave(u, 4) * bump(u, .05, .55), 0, 10 * wave(u, 5) * bump(u, .05, .55)).size('tongue', 1, 1, 1 - .55 * bump(u, .55, 1.)).rot('drum', 5 * wave(u, 1, .1)).rot('tail', 6 * wave(u, 2), 0, 9 * wave(u, 1)).rot('tail1', 0, 0, 16 * wave(u, 12) * bump(u, .55, .95)).rot('lidL', 78 * bump(u, .30, .37)).rot('lidR', 78 * bump(u, .30, .37)).rot('eyeL', 0, 12 * wave(u, 1, .5)).rot('eyeR', 0, 12 * wave(u, 1, .5)))
    f.point('cable', 'root', (0, .12, 0), model=True); return f


def ball():
    f = Prop('michead', 'MIC DROP', '', kind='thing', floor=0, size=.24, height=.24, radius=.12, tris=(1500, 7000), light=(-.40, .60, -.70), pen=.0014, accent='#ff3f8c', outline=.7, pitch=5.5, open_=.85, two=2,
             show=dict(views=((0, 6), (40, 14), (90, 6), (180, 8)), close=dict(yaw=25, pitch=14, zoom=1.1), close2=dict(yaw=-50, pitch=-25, zoom=1.1), far=4, lift=1.2, strip=(20, 8)))
    f.bone('root', None, (0, 0, 0)); f.bone('skull', 'root', (0, 0, 0)); f.bone('jaw', 'root', (0, -.012, 0))
    # ---- three ribbed bands like an old stage microphone: brow, cheeks, jaw
    E = lambda x, y, z, k=2.6: (np.abs(x / .074) ** k + np.abs(z / .056) ** k) ** (1 / k)                                         # noqa: E731
    shell = lambda prof, n=28: turned(prof, n, shape=lambda a, y: (np.abs(np.cos(a)) ** 2.7 + np.abs(np.sin(a)) ** 2.7) ** (-1 / 2.7) * (1 + .028 * np.sign(np.sin(a * 14 + .01))), scale=(1, 1, .78))     # noqa: E731
    f.add('top', shell([(0, .012), (.0660, .012), (.0700, .018), (.0705, .040), (.0660, .060), (.0560, .078), (.0400, .091), (.0200, .097), (0, .098)]), 'chrome', 'skull', line=.8, dens=1.05)
    f.add('chin', shell([(0, -.092), (.0230, -.091), (.0420, -.084), (.0560, -.070), (.0640, -.052), (.0670, -.040), (.0640, -.034), (0, -.034)]), 'chrome', 'jaw', line=.8, dens=1.05)
    f.add('throat', shell([(0, -.040), (.0560, -.040), (.0580, -.010), (.0560, .018), (0, .018)], 20), 'mouth', 'root', line=.4)
    f.add('brow', ring((0, .0125, 0), .0690, .0060, 24, 6).at(scale=(1.03, 1, .80)), 'gold', 'skull', line=.7, contact=.5); f.add('rim', ring((0, -.0340, 0), .0665, .0060, 24, 6).at(scale=(1.03, 1, .80)), 'gold', 'jaw', line=.7, contact=.5)
    f.add('rib', pipe([(0, .020, -.0600), (0, .062, -.0530), (0, .1000, -.0200), (0, .1030, 0), (0, .1000, .0200), (0, .062, .0530), (0, .020, .0600)], [.0075] * 7, 7, 15, flat=1.5, up=(1, 0, 0)), 'gold', 'skull', line=.7, contact=.5)
    # ---- teeth between the bands all the way round, eyes on both faces, spikes everywhere else
    c = np.linspace(0, TAU, 25); el = lambda r, y: [(np.cos(q) * r * 1.0 * (np.abs(np.cos(q)) ** 2.7 + np.abs(np.sin(q)) ** 2.7) ** (-1 / 2.7), y, np.sin(q) * r * .78 * (np.abs(np.cos(q)) ** 2.7 + np.abs(np.sin(q)) ** 2.7) ** (-1 / 2.7)) for q in c]   # noqa: E731
    f.add('teethU', teeth(el(.0640, .0100), 18, .0230, (0, -1, 0), .0078, jitter=.18, k=5, shrink=0, seed=2), 'bone', 'skull', line=.6, contact=.2); f.add('teethD', teeth(el(.0610, -.0320), 16, .0200, (0, 1, 0), .0074, jitter=.18, k=5, shrink=0, seed=5), 'bone', 'jaw', line=.6, contact=.2)
    f.eye('eyeL', (-.0330, .0420, .0520), .0210, 'skull', deg=(-4, -8, 0), flat=.60, iris='#ff3f8c', pupil=.34, irisr=.62, white='#fffbe0', lid='#6a4af0', lidopen=20, lidtilt=-22, glow=.6, veins=5, n=13, dens=1.4); f.get('eyeL').contact = 0; f.coats_['eyeL'].shine = .35; f.deepen(1.12, 'lidL'); f.coats_['lidL'].shine = .05
    for q in ('eyeL', 'lidL', 'eyeR', 'lidR'): src = f.get(q); r, x = (src.share, src.xf) if src.share is not None else (src, None); T = lambda m, x=x: (x(m) if x else m).at(deg=(0, 180, 0)); z = f._copy(r, 'z' + q, T, src.flip); z.weights = 'b' + q; b0 = f.sk.pos(q); f.bone('b' + q, 'skull', b0 * (-1, 1, -1))   # noqa: E731
    f.turned = {'zeyeR', 'zlidR'}
    sp = [((-.0740, .040, 0), (-1, .25, 0)), ((.0740, .040, 0), (1, .25, 0)), ((-.0480, .0820, 0), (-.7, .9, 0)), ((.0480, .0820, 0), (.7, .9, 0)), ((-.0690, -.0560, 0), (-1, -.5, 0)), ((.0690, -.0560, 0), (1, -.5, 0)), ((-.0300, -.0860, 0), (-.4, -1, 0)), ((.0300, -.0860, 0), (.4, -1, 0)), ((0, -.0780, .0360), (0, -.8, .8)), ((0, -.0780, -.0360), (0, -.8, -.8))]
    f.add('spikes', same([horn(np.array(a) * .93, np.array(a) + np.array(d) / np.linalg.norm(d) * .034, .0125, (0, 0, 0), 8, 5, power=.9) for a, d in sp]), 'spike', lambda V: dict(jaw=1. * (V[:, 1] < -.02), skull=1. * (V[:, 1] >= -.02)), line=.7, contact=.4)
    f.add('plug', turned([(0, .096), (.0190, .096), (.0205, .104), (.0150, .108), (.0150, .116), (.0170, .119), (.0125, .126), (.0085, .140), (.0070, .150), (0, .150)], 12, zones=['gold'] * 6 + ['rubber'] * 3), 'gold', 'skull', line=.7, contact=.4)
    f.coat('chrome', '#b4c8e8', shade='#4a4cb0', hi='#ffffff', shine=.35, scuff=.5); f.coat('mouth', '#7a0f4a', shade='#2c0420', light=0); f.coat('gold', '#ffb81f', shade='#b0461c', hi='#fff0a8', shine=.6, scuff=.4); f.coat('bone', '#fffbe8', shade='#e0a860', shine=.5, ao=.4); f.coat('spike', '#ff3f8c', shade='#8a1070', hi='#ffd0e4', shine=.5); f.coat('rubber', '#3a2c5c', shade='#170f30', shine=.2)

    @f.under
    def grille(t):
        P = t.P; m = t.at('chrome'); a = np.arctan2(P[:, 2] / .78, P[:, 0]); g = np.abs(np.mod(a * 14 / TAU + .001, 1) - .5); t.fill(m * (g > .30) * (np.hypot(P[:, 0], P[:, 2]) > .024), '#5a4ac0'); r = t.at('rib', 'brow', 'rim'); t.fill(t.at('rib') * t.line(P[:, 0], .0014), '#fff0a8')
        t.fill(m * t.bands(P[:, 1], .0155, .16, .05), '#dbe8ff')

    @f.over
    def ink(t):
        for s in (-1, 1):
            for z in (-1, 1): t.stroke([(s * .010, .0540, z * .062), (s * .034, .0690, z * .058), (s * .060, .0640, z * .042)], .0036, on='top', depth=.02, taper=(.1, .4)); t.stroke([(s * .066, -.0480, z * .030), (s * .052, -.0600, z * .044), (s * .038, -.0560, z * .052)], .0018, on='chin', depth=.02)
        t.stroke([(-.0640, .030, .040), (-.050, .052, .048), (-.058, .060, .040), (-.046, .080, .030)], .0018, on='top', depth=.02)
        for a, b in sp: t.stroke([np.array(a) + A(.004, .004, z * .008) for z in (-1, 0, 1)], .001, '#ffd0e4', on='spikes', depth=.01)

    f.clip('idle', 1.6, loop=True, fn=lambda p, t, u: p.move('jaw', y=-.006 - .006 * wave(u, 2)).rot('skull', 0, 0, 2.5 * wave(u, 1)).rot('jaw', 0, 0, -3 * wave(u, 1)) and [p.rot(k + 'eye' + n, 8 * wave(u, 1, .2), 14 * wave(u, 1), 0).rot(k + 'lid' + n, 70 * bump(u, .40, .55)) for n in 'LR' for k in ('', 'b')])
    f.point('cable', 'skull', (0, .12, 0), model=True); return f


if __name__ == '__main__': dict(micdrop=handle, michead=ball)[ID]().main()

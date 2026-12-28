"""HOT SAUCE: a small dragon that lives on the bottle, hugs it, and lets nobody else squeeze it. Its chameleon eyes watch the owner until there is something to burn."""
from _prop import *                                                                                                               # noqa: F401,F403
import numpy as np

f = Prop('hotsauce', 'HOT SAUCE', 'One squeeze and everybody cries.', kind='hand', floor=0, size=.42, height=.42, radius=.09, need='squeeze ease', light=(-.35, .55, -.75), pen=.0012, accent='#ff5a1f', outline=.6, pitch=5.5, open_=.8,
         show=dict(eye=dict(fov=52, target=(.13, -.07, .48)), close=dict(yaw=205, pitch=-6, zoom=1.7, at=(0, .20, 0)), more=[dict(yaw=60, pitch=8, zoom=1.7, at=(0, .20, 0)), dict(yaw=180, pitch=-10, zoom=1.2), dict(yaw=60, pitch=8, zoom=1.7, at=(0, .20, 0), clip='squeeze', t=1.), dict(yaw=270, pitch=4, zoom=1.2, clip='squeeze', t=1.), dict(eyes=1, clip='squeeze', t=1., fov=52, target=(.13, -.07, .48))], strip=(240, 4)))
f.bone('root', None, (0, 0, 0)); f.bone('waist', 'root', (0, 0, 0)); f.bone('head', 'root', (0, .165, -.004)); f.bone('jaw', 'head', (0, .2440, -.016)); f.bone('tongue', 'jaw', (.004, .2500, .022)); f.bone('tongue1', 'tongue', (.012, .2440, .060)); f.bone('mane', 'head', (0, .285, -.050))
for s, n in ((-1, 'L'), (1, 'R')): f.bone('cheek' + n, 'head', (s * .026, .2500, -.004)); f.bone('tur' + n, 'head', (s * .0235, .2900, -.024)); f.bone('ear' + n, 'head', (s * .033, .2560, -.032)); f.bone('horn' + n, 'head', (s * .015, .300, -.040))
f.bone('tail', 'root', (.032, -.078, -.010)); f.bone('tail1', 'tail', (.056, -.088, -.032))
# ---- bottle: a waist for the hand, shoulders for the label
f.add('glass', turned([(0, -.099), (.0265, -.099), (.0315, -.094), (.0325, -.082), (.0290, -.062), (.0245, -.046), (.0230, -.030), (.0226, -.010), (.0226, .010), (.0230, .030), (.0250, .046), (.0330, .062), (.0375, .078), (.0380, .100), (.0330, .121), (.0215, .136), (.0180, .146), (0, .146)], 20), 'glass', lambda V: dict(waist=ss(.062, .036, np.abs(V[:, 1])), root=1 - ss(.062, .036, np.abs(V[:, 1]))), line=1., dens=1.1)
f.add('foot', turned([(0, -.108), (.0300, -.108), (.0345, -.104), (.0345, -.093), (.0310, -.089), (0, -.089)], 18), 'rubber', 'root', line=.7, contact=.5)
f.add('collar', turned([(0, .138), (.0225, .138), (.0245, .143), (.0235, .152), (.0205, .157), (0, .157)], 16, shape=lambda a, y: 1 + .035 * np.sign(np.sin(a * 8))), 'brass', 'root', line=.7, contact=.5)
# ---- the head: neck, skull, long upper jaw; the lower one apart
S = Sculpt(.0023, 'skin', 'head'); S.add(cone((0, .150, 0), (0, .225, -.020), .0205, .0250)); S.add(ell((0, .2620, -.022), (.0345, .0330, .0340)), .014); S.add(ell((0, .2750, .018), (.0265, .0150, .0400), (4, 0, 0)), .014); S.pair(ell((-.0120, .2880, .0480), (.0075, .0062, .0085)), .006)
S.pair(ell((-.0235, .2890, -.0245), (.0175, .0140, .0175)), .008); S.pair(ell((-.0270, .2500, -.0030), (.0125, .0135, .0170)), .010, None, 'cheekL'); S.cut(box((0, .2570, .0400), (.06, .0052, .0520), .003), .004, 'mouth')
f.sculpt('head', S, 1500, Soft(.012), wobble=.12, dens=1.25)
J = Sculpt(.0023, 'belly', 'jaw'); J.add(ell((0, .2395, .0160), (.0240, .0100, .0360), (4, 0, 0))); J.cut(box((0, .2540, .020), (.05, .0070, .06)), .003, 'mouth'); f.sculpt('jaw', J, 380, 'jaw', wobble=.12, dens=1.2, contact=.4)
f.add('teethU', teeth([(-.0240, .2660, .002), (-.0225, .2655, .030), (-.012, .2650, .0530), (0, .2650, .0580), (.012, .2650, .0530), (.0225, .2655, .030), (.0240, .2660, .002)], 12, [.009, .012, .017, .010, .010, .017, .012, .009], (0, -1, 0), .0038, jitter=.12, k=5, shrink=0), 'bone', 'head', line=.5, contact=.2)
f.add('teethD', teeth([(-.0215, .2455, .004), (-.0190, .2455, .032), (0, .2455, .0500), (.0190, .2455, .032), (.0215, .2455, .004)], 9, [.008, .011, .014, .011, .008], (0, 1, 0), .0036, jitter=.12, k=5, shrink=0, skip=(5,)), 'bone', 'jaw', line=.5, contact=.2)
f.add('nozzle', turned([(0, -.02), (.0088, -.02), (.0088, .012), (.0104, .014), (.0104, .020), (.0062, .020), (.0062, .008), (0, .008)], 12, at=(0, .2585, .004), axis=(0, 0, 1), zones=['brass'] * 5 + ['dark'] * 2), 'brass', 'head', line=.5, contact=.3)
f.add('tongue', pipe([(.004, .2500, .010), (.007, .2510, .036), (.012, .2470, .060), (.017, .2300, .070), (.019, .2130, .067)], [.0070, .0085, .0085, .0070, .0036], 7, 9, flat=.42, up=(1, 0, 0)), 'tongue', Chain(['tongue', 'tongue1'], (.019, .213, .067)), line=.6, wobble=.4, contact=.2)
f.eye('eyeL', (-.0245, .2935, -.0300), .0175, 'turL', deg=(8, 188, 0), flat=.95, iris='#ffd21f', pupil=.40, irisr=.66, slit=.38, white='#fff8dc', lid='#2fae4a', lidopen=16, lidtilt=20, glow=.4, veins=4, n=14, dens=1.4); f.get('eyeL').contact = 0; f.coats_['eyeL'].shine = .35
# ---- chili horns with their own green caps, a mane of flames, ears
f.add('hornL', pipe([(-.0150, .3030, -.040), (-.0200, .3230, -.046), (-.0330, .3400, -.050), (-.0500, .3480, -.046), (-.0660, .3440, -.040)], [.0098, .0110, .0092, .0060, .0014], 8, 9), 'chili', 'hornL', line=.8, contact=.5); f.mirror('hornL')
f.add('calyxL', turned([(0, 0), (.0110, 0), (.0135, .004), (.0115, .009), (0, .012)], 10, at=(-.0140, .2970, -.0385), axis=(-.2, 1, -.25), shape=lambda a, y: 1 + .10 * np.cos(a * 5)), 'leaf', 'hornL', line=.5, contact=.4); f.mirror('calyxL')
f.add('mane', [horn((0, y, z), (0, y + dy, z - L), r, (0, -.006, 0), 6, 5, .55, up=(1, 0, 0)) for y, z, dy, L, r in ((.296, -.044, .034, .022, .0100), (.272, -.052, .024, .034, .0110), (.246, -.050, .016, .034, .0105), (.220, -.042, .010, .030, .0095), (.196, -.034, .006, .024, .0080), (.174, -.026, .003, .018, .0066))], 'flame', lambda V: dict(mane=ss(.20, .28, V[:, 1]), head=1 - ss(.20, .28, V[:, 1])), line=.7, contact=.5)
f.add('earL', plate(path([(.004, -.010, 1), (-.030, -.022, 1), (-.024, -.006), (-.044, .004, 1), (-.028, .010), (-.040, .030, 1), (-.016, .020), (.004, .012, 1)], step=.006)[:, :2], .0050, .0016).at((-.0325, .2560, -.0310), (0, 28, 0)), 'fin', 'earL', line=.7, contact=.4); f.mirror('earL')
# ---- arms that hug the bottle, a tail that holds the foot of it
f.add('armL', pipe([(-.016, .164, -.010), (-.034, .150, -.014), (-.0410, .126, -.022), (-.0330, .108, -.0300)], [.0085, .0078, .0070, .0078], 7, 8), 'skin', 'root', line=.7, contact=.6); f.mirror('armL')
f.add('clawL', [horn((-.0320 + .0065 * k, .1080 - .002 * abs(k - 1), -.0320 - .0020 * k), (-.0275 + .0085 * k, .0930 + .004 * abs(k - 1), -.0345 - .0020 * k), .0042, (0, 0, -.003), 5, 4) for k in range(3)], 'bone', 'root', line=.5, contact=.2); f.mirror('clawL')
a = np.linspace(-.35 * np.pi, 1.86 * np.pi, 16); r = np.linspace(.0370, .0350, 16); t_ = [(np.sin(q) * R_, -.079 + .012 * k / 15 - .010, np.cos(q) * R_) for k, (q, R_) in enumerate(zip(a[::-1], r))]
f.add('tail', pipe([(.066, -.090, -.052), (.050, -.090, -.036), (.0400, -.085, -.018)] + [(np.sin(q) * .0385, -.080 + .0022 * k, np.cos(q) * .0385) for k, q in enumerate(np.linspace(.50 * np.pi, -1.30 * np.pi, 9))], [.0040, .0060, .0072] + [.0078] * 7 + [.006, .003], 7, 26), 'skin', lambda V: dict(tail1=ss(.046, .060, V[:, 0]), tail=ss(.038, .046, V[:, 0]) * (1 - ss(.046, .060, V[:, 0])), root=1 - ss(.038, .046, V[:, 0])), line=.7, contact=.4)
f.add('tip', plate(path([(-.008, 0, 1), (-.013, .014), (-.004, .012), (-.002, .034, 1), (.008, .018), (.014, .022, 1), (.012, .006), (.006, -.003, 1)], step=.005)[:, :2], .0080, .0028).at((.070, -.092, -.056), (0, 40, -62)), 'flame', 'tail1', line=.7, contact=.3)

f.coat('glass', '#ff5a1c', shade='#b01a2c', hi='#ffd27a', shine=.30, scuff=.15, crease=.4, light=.6); f.coat('rubber', '#4a2a78', shade='#1f1040', hi='#9c78e0', shine=.2); f.coat('brass', '#ffc933', shade='#a4520f', shine=.8); f.coat('dark', '#3a0a14', shine=0, light=0)
f.coat('skin', '#46c84e', shade='#0f7a5c', hi='#d8ff8a', shine=.18, scuff=.1, crease=.6); f.coat('belly', '#ffe08a', shade='#d88a3a', hi='#fff8d0', shine=.2); f.coat('mouth', '#a8124a', shade='#4a0a2c', light=0, shine=.1); f.coat('bone', '#fffaea', shade='#e6b46a', shine=.6, ao=.5); f.coat('tongue', '#ff5fa0', shade='#b01a5a', hi='#ffd0e4', shine=.6)
f.coat('chili', '#f0241c', shade='#8a0f34', hi='#ffc0a0', rim='#ff9a3a', shine=.85, scuff=.05); f.coat('leaf', '#2f9c3a', shade='#125a3a', hi='#b8f078', shine=.2); f.coat('flame', '#ff8a1f', shade='#d8301c', hi='#fff08a', shine=.15, glow=.35); f.coat('fin', '#ff8a1f', shade='#d8301c', hi='#fff08a', shine=.12, glow=.15)


@f.under
def pattern(t):
    P = t.P; x, y, z = P.T; m = t.at('glass'); w = .003 * np.sin(np.arctan2(x, z) * 3 + 1); t.fill(m * t.edge(-(y - .112 - w)), '#ffb84a'); t.fill(m * t.line(y - .112 - w, .0011), '#ffd27a')                 # the level of the sauce
    s = t.at('skin'); n = t.noise(75, 2, 4); fr = z - .004 * np.sin(y * 200); front = s * (y > .16) * (y < .235) * t.edge(-(fr - .006)); t.fill(front, '#a4e65a'); t.fill(front * t.bands(y, .0095, .16, .1), '#1f9c5c')       # belly plates of the neck
    st = s * (z < .012) * (y > .162) * (y < .262); v = y + .55 * np.abs(x) + .0022 * np.sin(x * 260); t.fill(st * t.edge(np.abs(x) - .0275) * t.edge(-(np.abs(x) - .0065)) * t.bands(v, .0168, .34, .15), '#167a4e')       # stripes that run down from the mane
    t.fill(s * (n > .74) * (z > .0), '#1f9c5c'); fl = t.noise(210, 1, 9); t.fill(m * (fl > .87) * (y < .108), '#8c0f22'); t.fill(m * (t.noise(190, 1, 12) > .90) * (y < .108), '#ffc23a')      # flakes and seeds in the sauce
    q = t.at('flame'); c = np.clip((-z - .055) / .03, 0, 1); t.fill(q * (y > .1) * t.edge(-(-z - .072 - .004 * n)), '#ffe04a')


def label(cv):
    """A skull that has tasted it."""
    cv.shape([(-44, -40, 1), (-47, 0), (-43, 40, 1), (0, 44), (43, 40, 1), (47, 0), (44, -40, 1), (0, -36)], '#fff3cf', 2.6, tone='#e8b070')
    cv.shape([(-28, -8), (-34, 10), (-24, 8), (-26, 32, 1), (-12, 18), (-4, 40, 1), (6, 20), (18, 36, 1), (20, 14), (32, 16, 1), (28, -8), (0, -28)], '#ff8a1f', 1.8, tone='#e0301c')
    cv.shape([(-18, 2), (-13, 15), (0, 19), (13, 15), (18, 2), (14, -9), (9, -12, 1), (8, -24, 1), (0, -26), (-8, -24, 1), (-9, -12, 1), (-14, -9)], '#ffffff', 1.8, tone='#ffb0a0')
    for s in (-1, 1): cv.shape([(s * 3, 0), (s * 6, 8), (s * 13, 6), (s * 13, -2), (s * 7, -5)], INK, .8); cv.put(cv.mask(ellipse((s * 8, 1), 2.4)), '#ff3a1c'); cv.shape([(s * 40, -8), (s * 33, -18), (s * 38, -30), (s * 26, -34, 1), (s * 28, -22), (s * 34, -8)], '#f0241c', 1.2)
    cv.shape([(-2.5, -6, 1), (0, -1), (2.5, -6, 1)], INK, .6); [cv.brush([(k, -14), (k, -24)], 1.1) for k in (-4, 0, 4)]


@f.over
def ink(t):
    t.decal((0, .087, -.0375), (0, 0, -1), .064, label, on='glass', depth=.030)
    for x0, y0, rr in ((-.021, .058, .0030), (.027, .060, .0022), (.012, -.066, .0040), (-.014, -.056, .0028), (.004, -.050, .0020), (-.022, -.070, .0020), (-.030, .098, .0024)):                                     # bubbles
        q = np.hypot(t.P[:, 0] - x0, t.P[:, 1] - y0); m = t.at('glass') * (np.abs(t.P[:, 2]) > .006); t.fill(m * t.edge(q - rr), '#ffb84a'); t.fill(m * t.line(q - rr, .0005), '#ffe9a0'); t.fill(m * t.edge(np.hypot(t.P[:, 0] - x0 + rr * .35, t.P[:, 1] - y0 - rr * .35) - rr * .28), '#ffffff')
    for s in (-1, 1): t.stroke([(s * .0300, .084, -.0235), (s * .0310, .070, -.0200), (s * .0260, .056, -.0160)], .0016, '#ffe9c0', on='glass', depth=.02); t.stroke([(s * .024, -.060, -.018), (s * .0265, -.080, -.018)], .0015, '#ffe9c0', on='glass', depth=.02)
    for s in (-1, 1):
        t.stroke([(s * .009, .291, .058), (s * .014, .294, .052), (s * .016, .290, .045)], .0016, on='skin', depth=.012); t.stroke([(s * .024, .278, .030), (s * .030, .270, .008), (s * .032, .262, -.004)], .0010, on='skin', depth=.012)
        for k in range(3): t.stroke([(s * (.030 - .002 * k), .232 - .013 * k, -.030 + .004 * k), (s * (.028 - .002 * k), .226 - .013 * k, -.020 + .004 * k)], .0009, '#0f7a5c', on='skin', depth=.02)
        t.stroke([(s * .036, .257, -.030), (s * .060, .264, -.044)], .0009, '#d8301c', on='fin', depth=.02); t.stroke([(s * .036, .252, -.030), (s * .052, .242, -.040)], .0009, '#d8301c', on='fin', depth=.02); t.stroke([(s * .036, .262, -.030), (s * .058, .280, -.043)], .0009, '#d8301c', on='fin', depth=.02)
        t.stroke([(s * .026, .334, -.040), (s * .044, .346, -.040), (s * .056, .347, -.036)], .0012, '#ffd8c0', on='chili', depth=.02)
    t.stroke([(.006, .254, .012), (.009, .254, .036), (.014, .249, .060), (.019, .230, .076)], .0011, '#b01a5a', on='tongue', depth=.02); t.spots(9, .0030, '#ffe04a', on='skin', seed=5)


def alive(p, u, k=1.):
    """The dragon at rest: it sways, blinks one eye after the other and looks at the hand that holds it."""
    p.rot('head', 2 * wave(u, 1) * k, 5 * wave(u, 1, .3) * k, 3 * wave(u, 1, .1) * k).rot('jaw', (3 + 3 * wave(u, 2)) * k).rot('mane', 5 * wave(u, 2, .2) * k).rot('tail', 0, 14 * wave(u, 1, .4) * k).rot('tail1', 0, 22 * wave(u, 1, .25) * k)
    g = key(u, (0, 0), (.28, 0), (.33, 1), (.50, 1), (.55, -.7), (.72, -.7), (.78, 0), (1, 0)) * k
    for n, s in (('L', -1), ('R', 1)): p.rot('ear' + n, 0, s * (10 * wave(u, 2, .1) + 22 * bump(u, .80, .90)) * k, 0).rot('eye' + n, 7 * g, 22 * g, 0).rot('lid' + n, 78 * bump(u, *((.12, .20) if s < 0 else (.60, .68))) * k).rot('tongue', 5 * wave(u, 2) * k).rot('tongue1', 9 * wave(u, 2, -.2) * k)


def fire(p, t, k):
    """k = 0 rest, 1 = pouring: waist in, mouth wide, cheeks full, eyes on the target."""
    b = np.sin(t * 46) * k; c = np.sin(t * 24) * k; p.size('waist', 1 - .20 * k - .02 * c, 1, 1 - .20 * k - .02 * c).rot('head', -4 * k + .8 * b, 1.5 * c, 1.2 * b).rot('jaw', 24 * k + 2 * b).rot('mane', 16 * k + 5 * c).rot('tongue', 8 * k, 14 * k, 0).rot('tongue1', 20 * k + 10 * c, 10 * k, 0).size('mane', 1, 1 + .22 * k + .06 * c, 1 + .30 * k + .08 * c)
    for n, s in (('L', -1), ('R', 1)): p.rot('tur' + n, 0, s * 176 * k, 0).size('cheek' + n, 1 + .42 * k + .08 * c, 1 + .30 * k, 1 + .30 * k + .08 * c).rot('ear' + n, 0, s * (34 * k + 5 * b), s * 14 * k).rot('horn' + n, 0, 0, s * -12 * k).rot('lid' + n, -10 * k)
    p.rot('tail1', 0, 24 * k, 0)


f.clip('idle', 3., loop=True, fn=lambda p, t, u: alive(p, u))
f.clip('squeeze', 4.6, fn=lambda p, t, u: fire(p, t, key(t, (0, 0), (.20, 1, 'back'), (4.6, 1))))
f.clip('ease', 6.4, fn=lambda p, t, u: (fire(p, 0, key(t, (0, 1), (.32, 0, 'back'), (6.4, 0))), alive(p, (max(t - .4, 0) / 3.) % 1., float(ss(.4, .9, t)))))
f.point('mouth', 'head', (0, .26, .02), model=True)
if __name__ == '__main__': f.main()

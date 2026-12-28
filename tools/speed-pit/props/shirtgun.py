"""T-SHIRT CANNON: a dryer that eats laundry at the back and spits it out at the front. Through the round window its owner sees tomorrow's shirts go round, and two eyes that live among them."""
from _prop import *                                                                                                               # noqa: F401,F403
import numpy as np

f = Prop('shirtgun', 'T-SHIRT CANNON', 'One size hits all.', kind='hand', floor=0, size=.74, height=.74, radius=.20, need='pump fire', light=(-.42, .66, -.62), pen=.0014, accent='#ff66c0', outline=.65, pitch=5.5, open_=.85,
         show=dict(eye=dict(fov=60, target=(.12, -.10, .55), at=(.17, -.20, .40), deg=(14, -6, 0)), close=dict(yaw=205, pitch=16, zoom=2.4, at=(0, .11, -.02)), more=[dict(yaw=25, pitch=10, zoom=2.2, at=(0, .06, .50)), dict(yaw=270, pitch=14, zoom=1.25), dict(yaw=300, pitch=50, zoom=1.2), dict(yaw=270, pitch=8, zoom=1.25, clip='fire', t=.10), dict(yaw=270, pitch=8, zoom=1.25, clip='pump', t=.20)], strip=(250, 16)))
Y, B = .124, .050                                                                                                                 # height of the drum's and of the barrel's middle
f.bone('root', None, (0, 0, 0)); f.bone('drum', 'root', (0, Y, -.01)); f.bone('wash', 'drum', (0, Y, -.075)); f.bone('eyes', 'drum', (0, Y, -.080)); f.bone('gun', 'root', (0, B, .16)); f.bone('hose', 'root', (0, .105, .112)); f.bone('pump', 'gun', (0, B, .42)); f.bone('lips', 'gun', (0, B, .565)); f.bone('sock', 'gun', (-.052, .066, .27)); f.bone('sock1', 'sock', (-.057, .020, .27))
Z = dict(axis=(0, 0, 1)); to = lambda m: m.at(deg=(0, 90, 0))                                                                     # noqa: E731
# ---- the drum: enamel, a chrome window, laundry behind it
f.add('drum', turned([(.0440, -.0800), (.0575, -.0930), (.0600, -.0850), (.0610, -.0700), (.0610, -.0260), (.0590, -.0210), (.0590, -.0140), (.0610, -.0090), (.0610, .0350), (.0590, .0500), (.0480, .0640), (.0380, .0700), (0, .0700)], 26, at=(0, Y, 0), zones=['chrome'] + ['enamel'] * 11, **Z), 'enamel', 'drum', line=.9, dens=1.05)
f.add('window', turned([(0, -.0800), (.0440, -.0800), (.0440, -.0660), (0, -.0660)], 24, at=(0, Y, 0), **Z), 'wash', 'wash', line=.5, dens=1.5, contact=.3)
f.add('bezel', ring((0, Y, -.0915), .0520, .0072, 24, 6, deg=(90, 0, 0)), 'chrome', 'drum', line=.7, contact=.4)
f.add('hinge', [rounded((.018, .026, .016), .004, at=(.0600, Y, -.088)), rounded((.012, .034, .012), .004, at=(-.0590, Y, -.098))], 'brass', 'drum', line=.6, contact=.4)
f.eye('eyeL', (-.0180, Y + .0060, -.0830), .0165, 'eyes', deg=(2, 184, 0), flat=.75, iris='#8dff2a', pupil=.36, irisr=.62, white='#fffbe8', lid='#6a3af0', lidopen=18, lidtilt=14, glow=.7, veins=4, n=14, dens=1.5); f.get('eyeL').contact = 0; f.coats_['eyeL'].shine = .35; f.coats_['lidL'].shine = .08; f.deepen(1.08, 'lidL')
f.add('dial', [turned([(0, 0), (.0125, 0), (.0135, .003), (.0110, .009), (0, .010)], 14, at=(x, Y + y, -.050 + z), axis=(x, y, 0)) for x, y, z in ((-.0425, .0425, 0), (0, .0605, 0))], 'knob', 'drum', line=.6, contact=.5)
f.add('feet', [turned([(0, 0), (.0095, 0), (.0110, .004), (.0070, .010), (0, .010)], 10, at=(s * .0420, Y + .0430, .030), axis=(s, 1, 0)) for s in (-1, 1)], 'rubber', 'drum', line=.5, contact=.5)
# ---- the gullet: a tin hose from the drum into the barrel
k = 19; HOSE = [(0, Y, .062), (0, Y - .004, .090), (0, .092, .120), (0, .060, .132), (0, B, .160)]; HL = np.linalg.norm(np.diff(foekit.spline(HOSE, 60), axis=0), axis=1).sum(); f.add('hose', pipe(HOSE, [.0385 if i % 2 else .0315 for i in range(k)], 14, k, cap='flat'), 'tin', lambda V: dict(zip(('drum', 'hose', 'gun'), (lambda s: (np.clip(1 - 2 * s, 0, 1), 1 - np.abs(2 * s - 1), np.clip(2 * s - 1, 0, 1)))(ss(.066, .150, V[:, 2] - .35 * (V[:, 1] - .09))))), line=.8, dens=.9)
# ---- the barrel, its lips and what sticks in the throat
f.add('barrel', turned([(0, .134), (.0420, .134), (.0530, .140), (.0550, .152), (.0520, .165), (.0455, .172), (.0445, .240), (.0445, .500), (.0480, .520), (.0550, .548), (.0590, .572), (.0480, .576), (.0420, .560), (.0400, .500), (0, .500)], 24, at=(0, B, 0), zones=['violet'] * 5 + ['barrel'] * 5 + ['mouth'] * 4, **Z), 'barrel', 'gun', line=.9, dens=1.05)
w = np.linspace(0, TAU, 25)[:-1]; f.add('lips', pipe(np.stack([np.sin(w) * (.0540 + .0030 * np.cos(2 * w)), B + np.cos(w) * (.0520 - .0045 * np.exp(-(np.minimum(w, TAU - w) / .30) ** 2)), .5740 + .0040 * np.cos(2 * w)], 1), .0125, 8, 26, closed=True, up=(0, 0, 1)), 'lip', 'lips', line=.8, wobble=.25, contact=.5)
c = np.linspace(0, TAU, 25); f.add('teeth', teeth([(np.sin(q) * .0450, B + np.cos(q) * .0440, .5800) for q in c], 13, .0185, [(-np.sin(q), -np.cos(q), .42) for q in c], .0072, jitter=.22, k=5, shrink=0, seed=4), 'bone', 'lips', line=.6, contact=.2)
f.add('roll', turned([(0, .515), (.0345, .515), (.0360, .535), (.0330, .551), (.0200, .556), (0, .553)], 16, at=(0, B, 0), **Z), 'shirt', 'gun', line=.6, contact=.6)
# ---- pump: the sleeve of a sweater with a rolled cuff, and a handle under it
f.add('sleeve', turned([(0, .350), (.0490, .350), (.0560, .355), (.0575, .364), (.0530, .372), (.0515, .392), (.0545, .410), (.0520, .428), (.0545, .446), (.0515, .464), (.0570, .474), (.0585, .484), (.0550, .493), (.0490, .496), (0, .496)], 24, at=(0, B, 0), zones=['cuff'] * 4 + ['knit'] * 6 + ['cuff'] * 4, **Z), 'knit', 'pump', line=.8, contact=.4, wobble=.1)
f.add('knob', turned([(0, -.044), (.0150, -.042), (.0190, -.034), (.0165, -.020), (.0175, -.006), (.0210, .004), (0, .004)], 14, at=(0, 0, .420)), 'violet', 'pump', line=.7, contact=.5)
# ---- frame, grip, knuckle bow, trigger, gas bottle
O = path([(.080, .056, 1), (.086, .072), (.060, .082), (-.040, .082), (-.110, .052), (-.170, .020), (-.166, -.002), (-.120, .004), (-.070, .036), (-.030, .052)], step=.012)[:, :2]; f.add('frame', to(plate(O, .0300, .0050)), 'violet', 'root', line=.8, contact=.5)
f.add('grip', turned([(0, -.078), (.0150, -.078), (.0195, -.071), (.0205, -.056), (.0185, -.040), (.0205, -.026), (.0185, -.010), (.0205, .006), (.0185, .022), (.0205, .038), (.0195, .056), (0, .058)], 14, scale=(.84, 1, 1.10)), 'rubber', 'root', line=.8)
f.add('bow', pipe([(0, -.070, .014), (0, -.071, .052), (0, -.048, .084), (0, -.014, .106), (0, .010, .132)], [.0066, .0058, .0058, .0060, .0070], 7, 11, flat=1.7, up=(1, 0, 0)), 'brass', 'root', line=.7, contact=.4)
f.add('bottle', turned([(0, .170), (.0090, .170), (.0090, .180), (.0175, .188), (.0205, .200), (.0205, .300), (.0165, .314), (0, .318)], 14, at=(0, -.0195, 0), zones=['brass'] * 2 + ['gas'] * 5, **Z), 'gas', 'gun', line=.7, contact=.5); f.add('strap', [ring((0, -.0195, z), .0208, .0032, 14, 5, deg=(90, 0, 0)) for z in (.216, .284)], 'chrome', 'gun', line=.5, contact=.4)
# ---- what hangs on it: pegs, a sock that dries, buttons
peg = lambda R, at: [rounded((.0105, .0075, .0520), .0022, at=(0, .0045, 0), deg=(5, 0, 0)).at(at, R=R), rounded((.0105, .0075, .0520), .0022, at=(0, .0135, 0), deg=(-5, 0, 0)).at(at, R=R)]   # noqa: E731
f.add('peg', peg(rot((0, 0, 62)), (-.0410, .0700, .272)), 'wood', 'gun', line=.6, contact=.5)
f.add('sock', pipe([(-.0520, .0780, .270), (-.0560, .0500, .270), (-.0575, .0180, .268), (-.0580, -.0060, .272), (-.0580, -.0160, .296), (-.0580, -.0170, .322)], [.0170, .0165, .0160, .0170, .0150, .0100], 9, 14, flat=.42, up=(0, 0, 1)), 'sock', Chain(['sock', 'sock1'], (-.058, -.017, .32)), line=.7, wobble=.5, contact=.4)
f.add('button', same([turned([(0, 0), (.0100, 0), (.0110, .0024), (.0085, .0044), (.0070, .0034), (0, .0034)], 12, at=(0, B + .0440, z)) for z in (.196, .226, .310, .336)]), 'button', 'gun', line=.5, contact=.4)

f.coat('enamel', '#28c8c8', shade='#1a5cb0', hi='#d0fff4', shine=.12, scuff=.5); f.coat('chrome', '#c8d8f0', shade='#5058b0', hi='#ffffff', shine=.8, scuff=.3); f.coat('wash', '#3a1a70', shade='#1c0a44', shine=0, light=0, ao=.35, glow=.35, crease=0); f.coat('brass', '#ffc02a', shade='#b0501c', hi='#fff0a8', shine=.7); f.coat('knob', '#ff4f9c', shade='#9c1560', hi='#ffd0e4', shine=.4); f.coat('rubber', '#4a2f96', shade='#1f1250', hi='#a890f0', shine=.12)
f.coat('tin', '#c4cfe4', shade='#5a5cae', hi='#ffffff', shine=.45, scuff=.3, crease=1.); f.coat('barrel', '#ffd22a', shade='#e0641c', hi='#fffac0', shine=.10, scuff=.5); f.coat('violet', '#6a3af0', shade='#30128c', hi='#c8b0ff', shine=.15, scuff=.4); f.coat('mouth', '#8a0f4a', shade='#3a0426', light=0); f.coat('lip', '#ff3f7c', shade='#a80f4a', hi='#ffd0dc', shine=.6, scuff=0); f.coat('bone', '#fffbe8', shade='#e6b46a', shine=.6, ao=.4); f.coat('shirt', '#5af0ff', shade='#2a7ad8', shine=.03, glow=.2)
f.coat('knit', '#ff5fb0', shade='#a81a78', hi='#ffd8f0', shine=0, scuff=0); f.coat('cuff', '#fff4e0', shade='#d88ab8', shine=0, scuff=0); f.coat('gas', '#ff4a2a', shade='#9c1238', hi='#ffc8a0', shine=.5, scuff=.5); f.coat('wood', '#ffb45a', shade='#b0541c', shine=.05); f.coat('sock', '#8df03a', shade='#1f9c5a', hi='#eaffc0', shine=0, scuff=0); f.coat('button', '#fff4e0', shade='#c890c8', shine=.5)


def laundry(cv):
    """What goes round behind the window."""
    cv.put(cv.mask(ellipse((0, 0), 50)), '#24104e')
    for k, (c, d) in enumerate((('#ff4f9c', '#a81a78'), ('#ffd22a', '#e0641c'), ('#5af0ff', '#2a7ad8'), ('#ff7a2a', '#a81f2a'), ('#8df03a', '#1f9c5a'), ('#fff4e0', '#b48ad8'))):
        with cv.at((0, 0), 1, 60 * k): cv.shape([(4, 12), (-6, 26), (-20, 32), (-26, 43), (-6, 47), (12, 44), (22, 36), (20, 22), (12, 14)], c, 2.2, tone=d); cv.brush([(0, 22), (-6, 32), (-16, 40)], 1.3); cv.brush([(10, 22), (8, 34), (2, 42)], 1.1); k % 2 and [cv.brush([(12 - 9 * j, 18 + 5 * j), (18 - 9 * j, 30 + 5 * j)], 1.8, d) for j in (0, 1, 2)]
    cv.put(cv.mask(ellipse((0, 0), 13)), '#24104e')


def glare(cv):
    """A painted eye on the side of the barrel, as pilots had it."""
    cv.shape([(-42, 8), (-10, 26), (24, 22), (44, -2, 1), (20, -20), (-16, -18)], '#fffbe8', 3.2, tone='#c8b0e8'); cv.put(cv.mask(ellipse((10, 0), 15)), INK); cv.put(cv.mask(ellipse((10, 0), 11.5)), '#ff2f6a'); cv.put(cv.mask(ellipse((12, -1), 5.5)), INK); cv.put(cv.mask(ellipse((5, 5), 3.4)), '#ffffff')
    cv.brush([(-48, 14), (-14, 36), (26, 33), (48, 8)], 6.5, INK, taper=(.2, .1))


def hot(cv):
    cv.shape([(-20, -22), (-28, 0), (-16, 4), (-14, 26, 1), (0, 12), (10, 32, 1), (18, 8), (27, 4, 1), (22, -20), (0, -32)], '#ffd22a', 2.6, tone='#ff7a1a'); cv.shape([(-9, -20), (-10, -6), (0, 8, 1), (9, -6), (9, -20), (0, -25)], '#fff6c0', 1.4)


@f.under
def cloth(t):
    P = t.P; x, y, z = P.T; m = t.at('barrel'); a = np.arctan2(x, y - B); g = m * (z > .172) * (z < .520); t.fill(g * t.bands(z + .020 * a, .046, .30, .06), '#ff8a1f'); t.fill(m * t.edge(np.abs(z - .535) - .006), '#6a3af0')
    k = t.at('knit'); t.fill(k * t.bands(z, .0240, .42, .04), '#8a2fe0'); u = np.mod(a * .055 / .0075, 1) - .5; v = np.mod(z / .0060 + 1.1 * np.abs(u), 1); t.fill(k * (v < .26), '#c02a8a'); q = t.at('cuff'); t.fill(q * (np.abs(np.mod(a * .055 / .0085, 1) - .5) < .14), '#e8b0d0')
    s = t.at('sock'); t.fill(s * t.bands(y + .3 * z, .0190, .42, .05), '#fff4e0'); t.fill(s * t.edge(-(z - .305)), '#ff4f9c'); t.fill(t.at('enamel') * t.edge(np.abs(z - .000) - .0050), '#fff4e0')
    n = t.at('tin'); s_ = t.along(HOSE)[0]; d_ = np.abs(np.mod(s_ / (HL / 9) + .5, 1) - .5) * HL / 9; t.fill(n * t.edge(d_ - .0030), '#8a94cc'); t.fill(n * t.edge(d_ - .0014), '#3a2f7a'); r = t.at('rubber'); t.fill(r * (y < .06) * t.bands(y + .3 * x, .0100, .22, .04), '#2c1a68')


@f.over
def ink(t):
    t.decal((0, Y, -.080), (0, 0, -1), .090, laundry, on='window', depth=.012)
    for s in (-1, 1): t.decal((s * .0480, B + .0120, .5300 - .010), (s * .92, .38, 0), .066, glare, on='barrel', depth=.035, flip=s < 0); t.stroke([(s * .046, B - .010, .185), (s * .044, B - .008, .205), (s * .046, B - .014, .222)], .0014, on='barrel', depth=.02)
    t.decal((-.0205, -.0190, .250), (-1, .1, 0), .040, hot, on='bottle', depth=.02); t.decal((.0205, -.0190, .250), (1, .1, 0), .040, hot, on='bottle', depth=.02)
    for a in (-.9, -.5, .55, .95): t.stroke([(np.sin(a) * .061, Y + np.cos(a) * .061, z) for z in (.030, .018)], .0016, on='drum', depth=.02)
    t.stitch([(-.0600, Y - .020, -.046), (-.0590, Y + .016, -.046)], color='#fff4e0', w=.0010, on='drum', cross=True)
    q = np.linspace(-1.2, .5, 9); t.stroke([(np.sin(a) * .0350, Y + np.cos(a) * .0350, -.081) for a in q], .0032, '#e8f4ff', on='window', depth=.012, taper=(.5, .5)); t.stroke([(np.sin(a) * .0390, Y + np.cos(a) * .0390, -.081) for a in np.linspace(2.2, 2.9, 6)], .0018, '#c8b0ff', on='window', depth=.012, taper=(.5, .5))
    for r0 in (.010, .018, .026): t.stroke([(np.sin(a) * (r0 + .0012 * a), B + np.cos(a) * (r0 + .0012 * a), .556) for a in np.linspace(0, 6.0, 20)], .0012, on='roll', depth=.03)
    for z in (.196, .226, .310, .336): t.stroke([(-.003, B + .050, z - .003), (.003, B + .050, z + .003)], .0012, '#8a2fe0', on='button', depth=.02); t.stroke([(.003, B + .050, z - .003), (-.003, B + .050, z + .003)], .0012, '#8a2fe0', on='button', depth=.02)


SW = [(['sock', 'sock1'], 2.6, .25)]


def turn(p, t, u):
    p.rot('wash', 0, 0, 360 * u).size('drum', 1 + .012 * wave(u, 2)).size('lips', 1 + .02 * wave(u, 2, .3)).rot('sock', 3 * wave(u, 1), 0, 4 * wave(u, 2)).rot('sock1', 5 * wave(u, 1, -.15), 0, 5 * wave(u, 2, -.15))
    g = key(u, (0, 0), (.20, 0), (.24, -1), (.42, -1), (.47, 1), (.66, 1), (.71, 0), (1, 0)); p.move('eyes', y=.003 * wave(u, 1), x=.003 * g)
    for n, s in (('L', -1), ('R', 1)): p.rot('eye' + n, 4 * wave(u, 1), 24 * g, 0).rot('lid' + n, 80 * (bump(u, .10, .15) + bump(u, .80, .85)))


def pump(p, t, u):
    k = key(t, (0, 0), (.16, 1, 'out'), (.24, 1), (.40, 0, 'in'), (.60, 0)); p.move('pump', z=-.085 * k).rot('wash', 0, 0, 360 * ramp(u, 0, 1)).size('hose', 1 + .55 * bump(t, .16, .44), 1 + .55 * bump(t, .16, .44), 1 + .25 * bump(t, .16, .44)).size('drum', 1 + .09 * bump(t, .02, .22), 1 + .09 * bump(t, .02, .22), 1).size('gun', 1 + .05 * bump(t, .34, .54), 1 + .05 * bump(t, .34, .54), 1)
    for n in 'LR': p.rot('lid' + n, 60 * bump(t, .04, .40)).size('eye' + n, 1 + .15 * bump(t, .36, .60))


def fire(p, t, u):
    k = key(t, (0, 0), (.05, 1, 'out'), (.42, 0, 'ease'), (.70, 0)); w = np.sin(t * 55) * np.exp(-t * 9); p.move('gun', z=-.042 * k).move('hose', z=-.022 * k).rot('gun', -5 * k).move('drum', z=-.012 * k).size('hose', 1 + .25 * k, 1 + .25 * k, 1 - .2 * k).size('lips', 1 + .42 * k + .10 * w, 1 + .42 * k + .10 * w, 1 + .30 * k).size('drum', 1 - .08 * k + .04 * w, 1 - .08 * k + .04 * w, 1).rot('wash', 0, 0, -360 * ramp(u, 0, 1))
    for n in 'LR': p.rot('lid' + n, key(t, (0, 0), (.04, 95), (.16, 95), (.30, -25), (.5, -10), (.70, 0))).size('eye' + n, 1 + .22 * bump(t, .18, .6))


f.clip('idle', 4., loop=True, fn=turn); f.clip('pump', .6, fn=pump, follow=SW, events=[(.16, 'back'), (.40, 'shut')]); f.clip('fire', .7, fn=fire, follow=SW, events=[(.02, 'fire')])
f.point('muzzle', 'gun', (0, .05, .55), model=True); f.point('pump', 'pump', (0, .02, .42), model=True)
if __name__ == '__main__': f.main()

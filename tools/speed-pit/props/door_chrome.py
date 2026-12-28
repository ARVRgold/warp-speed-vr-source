"""DOOR of floor 3: black glass, chrome lips, one finger. Quiet, please. door_glass = the same in white."""
from _prop import *                                                                                                               # noqa: F401,F403
import numpy as np

ID = next((a for a in sys.argv[1:] if not a.startswith('-')), 'door_chrome'); W = ID == 'door_glass'
f = Prop(ID, 'QUIET DOOR', 'It heard you.', kind='door', floor=3, size=2.6, height=2.6, radius=1.2, wide=2.4, need='open shut', light=(-.35, .75, .62), pen=.0080, accent='#a8ff1f', outline=1., pitch=6, open_=.6, weld=[('leafL', 'leafLh'), ('leafR', 'leafRh'), ('zleafL', 'zleafLh'), ('zleafR', 'zleafRh')],
         show=dict(views=((0, 2), (32, 8), (90, 4), (180, 2)), close=dict(yaw=12, pitch=4, zoom=1.5, at=(0, 1.45, 0)), close2=dict(yaw=-40, pitch=12, zoom=1.8, at=(0, .85, 0)), far=7, strip=(18, 5), stripbox=((-1.35, 0, -.1), (1.35, 2.7, .1))))
f.bone('root', None, (0, 0, 0)); f.bone('leafL', 'root', (-.6, 1.3, 0)); f.bone('leafR', 'root', (.6, 1.3, 0)); f.bone('hand', 'leafL', (0, .40, .06)); f.bone('mouthL', 'leafL', (-.10, 1.12, .05)); f.bone('mouthR', 'leafR', (.10, 1.12, .05))


def leaf(s): g = lambda u, v: np.stack([s * .003 + (u * 1.197 if s > 0 else (u - 1) * 1.197), v * 2.6, 0 * u + .034], 1); return shells(sheet(g, 3, 6, .012, zones=('glass', 'hid')), 'glass', 'hid')   # noqa: E731


for n, s in (('leafL', -1), ('leafR', 1)): q, h = leaf(s); f.add(n, q, 'glass', n, line=.9); f.add(n + 'h', h, 'hid', n, dens=.10, line=.9)
f.add('frameL', merge(*[rounded((.050, 2.53, .040), .012, at=(x, 1.30, .046)) for x in (-1.160, -.034)], *[rounded((1.08, .050, .040), .012, at=(-.597, y, .044)) for y in (.055, 2.545)]), 'chrome', 'leafL', line=.8, dens=.8); f.mirror('frameL')
f.add('neonL', merge(wire([(-1.085, .16, .046), (-1.085, 2.44, .046)], .016, 5, 2), wire([(-.95, 2.475, .046), (-.16, 2.475, .046)], .012, 5, 2)), 'neon', 'leafL', line=.4, contact=.3, dens=.7); f.mirror('neonL')
# ---- the face: asleep, or so it says
f.eye('eyeL', (-.52, 1.82, .046), .215, 'leafL', deg=(3, 5, 0), flat=.40, iris='#a8ff1f', pupil=.60, irisr=.62, slit=.30, white='#ffffff', lid='#a08cff' if not W else '#4a3a8c', lidopen=-16, glow=.7, veins=3, n=10, dens=1.2); f.deepen(1.18, 'lidL')
la = np.radians(np.linspace(-150, -30, 6)); f.add('lashL', same([horn((-.52 + np.cos(a) * .205, 1.775 + np.sin(a) * .090, .125 - .05 * np.abs(np.cos(a))), (-.52 + np.cos(a) * .325, 1.775 + np.sin(a) * (.240 + .02 * (i % 2)), .130 - .04 * np.abs(np.cos(a))), .017, (0, .030, .012), n=4, rows=3) for i, a in enumerate(la)]), 'ink', 'lidL', line=.35, contact=0); f.mirror('lashL')
f.add('browL', pipe([(-.86, 2.15, .046), (-.66, 2.265, .062), (-.42, 2.265, .066), (-.21, 2.17, .056)], [.010, .024, .030, .016], 5, 7, flat=.7, up=(0, 0, 1)), 'chrome', 'leafL', line=.7); f.mirror('browL')
f.add('noseL', pipe([(-.150, 1.440, .046), (-.105, 1.395, .070), (-.030, 1.375, .080)], [.016, .034, .022], 6, 5, up=(0, 0, 1)), 'chrome', 'leafL', line=.7); f.mirror('noseL')
f.add('lipUL', pipe([(-.002, 1.165, .070), (-.060, 1.180, .084), (-.150, 1.208, .088), (-.270, 1.170, .076), (-.400, 1.105, .056), (-.455, 1.085, .046)], [.046, .056, .066, .054, .026, .010], 8, 10, flat=1.1, up=(0, 0, 1), cap='flat'), 'lips', 'mouthL', line=.85); f.mirror('lipUL')
f.add('lipLL', pipe([(-.002, 1.040, .076), (-.120, 1.032, .092), (-.250, 1.046, .080), (-.380, 1.082, .056), (-.440, 1.092, .046)], [.074, .078, .062, .028, .010], 8, 9, flat=.9, up=(0, 0, 1), cap='flat'), 'lips', 'mouthL', line=.85); f.mirror('lipLL')
S = Sculpt(res=.0135, zone='hand', bone='hand')                                                                                    # the hand on the left leaf, its finger across the gap
S.add(tube([(-.004, .58, .092), (-.002, .82, .100), (.004, 1.02, .152), (.008, 1.180, .164), (.010, 1.290, .158)], [.072, .070, .064, .060, .046])).add(ell((-.010, .46, .078), (.200, .170, .066)), .04)
for i, (x, y) in enumerate(((.105, .570), (.165, .480), (.175, .375))): S.add(tube([(x - .02, y + .05, .070), (x + .035, y + .035, .115), (x - .010, y - .035, .128), (x - .090, y - .035, .118)], .046), .008)
S.add(tube([(-.180, .42, .085), (-.150, .55, .118), (-.045, .60, .150), (.050, .570, .150)], [.056, .052, .046, .036]), .012).add(tube([(-.02, .33, .070), (-.03, .235, .066)], .105), .03).cut(box((0, .5, -.04), (.5, .8, .075)))
S.add(box((-.030, .165, .072), (.170, .062, .052), .022), .0, 'cuff').add(ell((.010, 1.268, .206), (.030, .050, .014), (-6, 0, 0)), .004, 'nail')
f.sculpt('hand', S, tris=900, weights='hand', dens=1.15)
f.both(dict(leafL='leafR', leafR='leafL', mouthL='mouthR', mouthR='mouthL'))

# ---- colors
f.coat('glass', '#2b1a56' if not W else '#eef0ff', shade='#160b34' if not W else '#a89ce0', hi='#7a5cff', light=.15, shine=.35, scuff=.05, grime=.1, dots=.5); f.coat('hid', '#160b34', light=0, line=0); f.coat('chrome', '#dbe6f8' if not W else '#33256c', shade='#6a5cc0' if not W else '#160b34', hi='#ffffff', shine=.9, scuff=.05, grime=0); f.coat('neon', '#b4ff3a', shade='#58c020', glow=1., light=0, scuff=0, grime=0, ao=0, crease=0)
f.coat('lips', '#e8ecff' if not W else '#3b2a78', shade='#7a5cff' if not W else '#160b34', hi='#ffffff', shine=.9, scuff=0, grime=0, ao=.5); f.coat('hand', '#dfe8ff' if not W else '#3b2a78', shade='#7a62e0' if not W else '#160b34', hi='#ffffff', rim='#a8ff1f', shine=.7, scuff=.03, grime=0, ao=.6); f.coat('cuff', '#a8ff1f', shade='#3f9c1f', shine=.4, grime=0); f.coat('nail', '#a8ff1f', shade='#3f9c1f', shine=.8, grime=0); f.coat('ink', '#e8ecff' if not W else '#160b34', shade='#8f7cf0' if not W else '#160b34', shine=.5, grime=0, scuff=0)


@f.under
def mirror(t):
    x, y = t.P[:, 0], t.P[:, 1]; m = t.at('glass') * (t.P[:, 2] > 0); q = x * .62 + y; A_, B_ = ('#3d2a7c', '#523aa6') if not W else ('#ffffff', '#d4d0ff')
    t.fill(m * t.edge(np.abs(np.mod(q + .35, 1.9) - .95) - .16), A_); t.fill(m * t.edge(np.abs(np.mod(q + .02, 1.9) - .95) - .045), B_); t.dots(m, np.clip(.62 - y * .55, 0, .6), '#7a3cff' if not W else '#b8a8ff')
    d = np.hypot(np.abs(x) - .52, (y - 1.82) * 1.05); t.fill(m * t.edge(np.abs(d - .335) - .010) * (y < 1.80), '#b4ff3a' if not W else '#7a3cff')                # neon under the eyes
    t.fill(m * t.edge(np.hypot(np.abs(x) - .80, y - 1.36) - .105), '#7a3cff' if not W else '#ff8ac8'); 
    for k, a in enumerate((.74, .82, .90)): v = .012 + .045 * np.abs(np.sin(a * 40 + 1)) * (k + 1) / 2; t.fill(m * t.edge(np.maximum(np.abs(np.abs(x) - a) - .013, np.abs(y - .60) - v * 1.6)), '#b4ff3a' if not W else '#7a3cff')   # what it hears: next to nothing


@f.over
def ink(t):
    f.painted_lid(t, 'eyeL', -.24, .55, '#7f66e8' if not W else '#33256c', sag=.22)
    t.stroke([(-.105, .615, .16), (-.03, .640, .17), (.040, .622, .16)], .006, on='hand', depth=.05)
    for y in (.985, .945): t.stroke([(-.040, y, .19), (.0, y - .008, .20), (.044, y, .19)], .0055, on='hand', depth=.05)
    for s in (-1, 1): t.stroke([(s * .07, 1.225, .14), (s * .20, 1.232, .13)], .007, '#ffffff', on='lips'); t.stroke([(s * .10, 1.065, .17), (s * .24, 1.075, .14)], .010, '#ffffff', on='lips')
    for a, b in (((.30, .30, .05), (.62, .48, .05)), ((.36, .26, .05), (.54, .36, .05))): t.stroke([a, b], .0045, '#a894ff', on='glass')


# ---- moves
def peek(p, a, b, look=0.):
    f.ways(p, 'lidL', (-46 * a, 0, 0)); f.ways(p, 'lidR', (-46 * b, 0, 0))
    for n in 'LR': f.ways(p, 'eye' + n, (0, 14 * look, 0))


def idle(p, t, u): a = ss(.42, .45, u) * (1 - ss(.74, .77, u)); peek(p, .62 * a, 0, key(u, (0, 0), (.50, 0), (.54, -1), (.62, -1), (.66, 1), (.76, 1), (1, 0))); f.ways(p, 'hand', (0, 0, 1.2 * wave(u, 2))); f.ways(p, 'mouthL', size=1 + .012 * wave(u, 2)); f.ways(p, 'mouthR', size=1 + .012 * wave(u, 2))


def slide(p, k): p.move('leafL', x=-1.56 * k); p.move('leafR', x=1.56 * k)


def opening(p, t, u): slide(p, key(t, (0, 0), (.08, -.008, 'out'), (.46, 1.01, 'ease'), (.60, 1, 'ease'))); peek(p, ss(0, .07, t), ss(.02, .09, t))


def slam(p, t, u): slide(p, key(t, (0, 1), (.20, 0, 'in'), (.25, .022, 'out'), (.30, 0, 'in'), (.40, 0))); a = ss(.18, .20, t); peek(p, .62 + .5 * a * (1 - ss(.24, .38, t)), a * (1 - ss(.26, .38, t))); f.ways(p, 'hand', (0, 0, 8 * np.sin((t - .2) * 30) * a * (1 - ss(.24, .40, t))))


f.clip('idle', 6., loop=True, fn=idle, floor=None); f.clip('open', .6, fn=opening, floor=None); f.clip('shut', .4, fn=slam, floor=None, events=dict(strike=.2))
if __name__ == '__main__': f.main()

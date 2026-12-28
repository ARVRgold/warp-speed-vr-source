"""DOOR of floor 2: the head waiter. Two sliding leaves with portholes for eyes, a service bell for a nose and a tuxedo that has seen soup.
door_tile = door_steel; door_swing (dining hall), door_freezer, door_lift are the same waiter in other clothes."""
from _prop import *                                                                                                               # noqa: F401,F403
import numpy as np

ID = next((a for a in sys.argv[1:] if not a.startswith('-')), 'door_tile')
#            enamel, its shade, light, pinstripe | jacket, shade, light | tie, its shade | lids | iris | moustache, shade | metal of the rims
LOOK = dict(door_tile=('#e8412b', '#8c1238', '#ff9d6b', '#fff0cf', '#3b2a6b', '#1b1140', '#7d64c8', '#22b8b0', '#0c5a78', '#c42a2a', '#ffd21f', '#4a2c78', '#1d0f3c', '#ffc933'),
            door_swing=('#f0a81c', '#a3480f', '#ffe38a', '#8c1238', '#8c1238', '#4a0830', '#e8506a', '#fff0cf', '#c98a4a', '#d98312', '#22d3c6', '#5c1a1a', '#2a0818', '#fff0cf'),
            door_freezer=('#58d0ea', '#1c5f9c', '#dcfbff', '#ffffff', '#2a5fa8', '#152f6a', '#8fd0ff', '#ff5a7a', '#a01f4a', '#2f9fc8', '#ff8a1f', '#f4feff', '#7fc4e4', '#cfe3e8'),
            door_lift=('#2c9c86', '#11485c', '#9ff0cf', '#ffc933', '#5c2a3c', '#2c1024', '#c8708a', '#ffc933', '#a4520f', '#1f7a6c', '#ff7a1f', '#e8412b', '#7a1030', '#ffc933'))
C = LOOK.get(ID, LOOK['door_tile']); COLD = ID == 'door_freezer'
f = Prop(ID, 'KITCHEN DOOR', 'No shoes, no service, no survivors.', kind='door', floor=2, size=2.6, height=2.6, radius=1.2, wide=2.4, need='open shut', light=(-.35, .75, .62), pen=.0085, accent='#ffd21f', outline=1., pitch=6, open_=.6, weld=[('leafL', 'leafLh'), ('leafR', 'leafRh'), ('zleafL', 'zleafLh'), ('zleafR', 'zleafRh')],
         show=dict(views=((0, 2), (32, 8), (90, 4), (180, 2)), close=dict(yaw=12, pitch=4, zoom=1.5, at=(0, 1.55, 0)), close2=dict(yaw=-40, pitch=12, zoom=1.7, at=(0, 1.0, 0)), far=7, strip=(18, 5), stripbox=((-1.35, 0, -.1), (1.35, 2.7, .1))))
f.bone('root', None, (0, 0, 0)); f.bone('leafL', 'root', (-.6, 1.3, 0)); f.bone('leafR', 'root', (.6, 1.3, 0)); f.bone('tacheL', 'leafL', (-.03, 1.36, .07)); f.bone('tacheR', 'leafR', (.03, 1.36, .07)); f.bone('browL', 'leafL', (-.45, 2.16, .06)); f.bone('browR', 'leafR', (.45, 2.16, .06)); f.bone('nose', 'leafL', (0, 1.53, .05)); f.bone('tieL', 'leafL', (-.02, .93, .06)); f.bone('tieR', 'leafR', (.02, .93, .06)); f.bone('chain', 'leafR', (.72, 1.74, .08))


def leaf(s):
    def g(u, v):
        x = s * .003 + (u * 1.197 if s > 0 else (u - 1) * 1.197); y = v * 2.6; z = 0 * x + .040
        for cx, cy, r, d in ((-.86, .50, .22, -.034), (.94, 1.30, .18, -.030), (.70, .28, .20, .024), (-.98, 1.45, .16, .022)): z = z + d * np.exp(-((x - cx) ** 2 + (y - cy) ** 2) / r ** 2 * 1.5)
        return np.stack([x, y, z - .006], 1)
    return shells(sheet(g, 4, 9, .012, zones=('door', 'hid')), 'door', 'hid')


for n, s in (('leafL', -1), ('leafR', 1)): q, h = leaf(s); f.add(n, q, 'door', n, line=.9); f.add(n + 'h', h, 'hid', n, dens=.10, line=.9)
# ---- eyes
R = .235
f.add('rimL', turned([(R * .99, -.030), (R * 1.24, -.026), (R * 1.25, .020), (R * 1.14, .040), (R * .97, .034), (R * .92, .012)], 13, at=(-.47, 1.80, .046), axis=(0, 0, 1)), 'metal', 'leafL', line=.85); f.mirror('rimL')
f.add('glassL', turned([(0, .006), (R * .98, .006), (R * .98, -.01), (0, -.01)][::-1], 13, at=(-.47, 1.80, .046), axis=(0, 0, 1)), 'glass', 'leafL', line=0, dens=.8); f.mirror('glassL')
f.add('boltsL', same([turned([(0, 0), (.019, 0), (.013, .012), (0, .015)], 5, at=(-.47 + np.cos(a) * R * 1.12, 1.80 + np.sin(a) * R * 1.12, .078), axis=(0, 0, 1)) for a in np.radians(np.arange(6) * 60 + 30)]), 'steel', 'leafL', line=.4, contact=.4); f.mirror('boltsL')
f.eye('eyeL', (-.47, 1.795, .058), .192, 'leafL', deg=(4, 6, 0), flat=.46, iris=C[10], pupil=.40, irisr=.56, white='#fff6df', lid=C[9], lidopen=12, lidtilt=-7, glow=.5, veins=4, n=10, dens=1.2); f.deepen(1.18, 'lidL')
f.add('browL', pipe([(-.76, 2.08, .055), (-.62, 2.20, .070), (-.40, 2.235, .078), (-.20, 2.155, .070)], [.012, .030, .034, .020], 6, 6, flat=1.7, up=(0, 0, 1)), 'hair', 'browL', line=.85); f.mirror('browL')
# ---- nose: the bell of the counter; moustache; a few teeth under it
f.add('nose', merge(turned([(.150, 0), (.152, .012), (.132, .020), (.128, .040), (.112, .070), (.070, .096), (.030, .106), (0, .107)], 12, at=(0, 1.53, .040), axis=(0, 0, 1)).zoned('metal'), globe((0, 1.53, .152), .022, 7, 5).zoned('steel')), 'metal', 'nose', line=.85)
f.add('tacheL', pipe([(-.012, 1.350, .074), (-.13, 1.325, .098), (-.30, 1.285, .100), (-.48, 1.325, .090), (-.63, 1.450, .078), (-.645, 1.570, .070), (-.565, 1.615, .066), (-.520, 1.560, .064)], [.036, .060, .062, .046, .030, .022, .018, .010], 6, 14, flat=1.65, up=(0, 0, 1)), 'hair', Chain(['tacheL'], (-.6, 1.5, .07)), line=.9); f.mirror('tacheL')
f.add('teethL', same([rounded((.078, .125, .040), .016, at=(-.043 - .084 * i, 1.165 + .010 * i * i * .8, .052)) for i in range(4)]), 'bone', 'leafL', line=.7, contact=.5); f.mirror('teethL')
f.add('lipL', pipe([(-.004, 1.085, .050), (-.16, 1.090, .054), (-.31, 1.125, .050), (-.385, 1.180, .044)], [.036, .038, .030, .016], 6, 6, flat=.7, up=(0, 0, 1)), 'lip', 'leafL', line=.8); f.mirror('lipL')
# ---- the suit
f.add('tieL', pipe([(-.02, .905, .062), (-.10, .905, .070), (-.24, .905, .070), (-.285, .905, .060)], [.030, .044, .056, .040], 7, 5, flat=[1.3, 1.9, 3.1, 3.3], up=(0, 0, 1), cap='flat'), 'tie', 'tieL', line=.85); f.mirror('tieL'); f.add('knot', rounded((.115, .150, .090), .034, at=(0, .905, .070)), 'tie', 'tieL', line=.8)
f.add('buttons', same([turned([(0, 0), (.036, 0), (.034, .016), (.022, .020), (0, .016)], 9, at=(-.075, y, .044), axis=(0, 0, 1)) for y in (.665, .460)]), 'metal', 'leafL', line=.6)
f.add('kickL', plate([(-1.17, .03), (-.03, .03), (-.03, .235), (-1.17, .235)], .014, .005, at=(0, 0, .046)), 'steel', 'leafL', line=.7, dens=.9); f.mirror('kickL')
f.add('chain', pipe([(.735, 1.690, .084), (.850, 1.52, .074), (.905, 1.25, .064), (.860, 1.00, .060), (.760, .84, .056)], .013, 5, 12, cap='flat'), 'metal', Chain(['chain'], (.86, 1., .06)), line=.6)
if COLD: f.add('ice', same([horn((x, y + .03, .050), (x, y - L, .066), r, n=5, rows=3, power=.7) for x, y, L, r in ((-1.08, 2.56, .26, .055), (-.90, 2.57, .40, .065), (-.13, 2.57, .28, .055), (.30, 2.57, .18, .05), (.98, 2.57, .44, .068), (.80, 2.57, .22, .05))]), 'ice', lambda V: dict(leafL=(V[:, 0] < 0) * 1., leafR=(V[:, 0] >= 0) * 1.), line=.8)
f.both(dict(leafL='leafR', leafR='leafL'))

# ---- colors
f.coat('door', C[0], shade=C[1], hi=C[2], shine=.12, scuff=.35, grime=.35); f.coat('hid', C[1], light=0, line=0); f.coat('metal', C[13], shade='#a4520f' if C[13] == '#ffc933' else '#7a6a8c', shine=.7, grime=0); f.coat('steel', '#bfe0e6', shade='#4a78a0', hi='#ffffff', shine=.35, scuff=.7, grime=.4); f.coat('glass', '#1a1038', shade='#0e0824', light=0, line=0); f.coat('hair', C[11], shade=C[12], hi='#b48cf0' if not COLD else '#ffffff', shine=.35, scuff=0, grime=0)
f.coat('bone', '#fff4d8', shade='#e0a860', shine=.45, scuff=.1, grime=0, solid=.3, ao=.4); f.coat('lip', '#ff6a5e' if not COLD else '#7a8cff', shade='#9c1230' if not COLD else '#3a3a9c', shine=.4, grime=0); f.coat('tie', C[7], shade=C[8], shine=.25, scuff=0, grime=0); f.coat('ice', '#d8fbff', shade='#58b8e0', hi='#ffffff', shine=.8, grime=0)


@f.under
def suit(t):
    x, y = t.P[:, 0], t.P[:, 1]; m = t.at('door') * (t.P[:, 2] > 0); a = np.abs(x); w = .012 * (t.noise(3, 2, 5) - .5)
    e = np.minimum(np.minimum(a, 1.2 - a), np.minimum(2.6 - y, 9)); t.fill(m * (y > 1.0) * t.line(e - .075, .010), C[3]); t.fill(m * (y > 1.0) * t.line(e - .105, .004), C[3])
    j = m * t.edge(y - (1.03 - .10 * a + w)); t.fill(j, C[4]); v = .10 + (y - .24) * .42                                               # jacket, white shirt between the lapels
    t.fill(j * t.edge(a - v), '#fff6e4'); t.fill(j * t.edge(a - v) * t.line(np.mod(a, .085) - .0425, .0035), '#c9b6d8')
    for q, c in ((.17, C[12]), (.155, C[6]), (.0, None)):
        if c: t.fill(j * t.edge(np.maximum(v - a, a - v - q * np.clip((y - .22) / .5, 0, 1) - .02)), c)                              # lapels
    t.fill(m * t.edge(np.maximum(np.abs(y - 1.165) - .085 + .25 * a ** 2, a - .40)), '#3a0626')
    r = t.noise(5, 3, 12); d = np.hypot(x - .62, (y - .66) * .8); t.fill(j * t.edge(d - .13 - .10 * (r - .5)), '#ff7a1f'); t.fill(j * t.edge(d - .085 - .10 * (r - .5)), '#ffb52e')     # soup of the day
    t.fill(t.at('tie') * t.edge(np.hypot(np.mod(x * 1. + .0275 * (np.floor(y / .055) % 2), .055) - .0275, np.mod(y, .055) - .0275) - .011), '#fff6e4')
    if COLD: g = t.noise(4, 4, 3); q = np.minimum(np.minimum(1.2 - a, 2.6 - y), y); t.fill(m * t.edge(q - .16 - .34 * (g - .45)), '#c8f6ff'); t.fill(m * t.edge(q - .08 - .30 * (g - .45)), '#ffffff')


@f.over
def ink(t):
    f.painted_lid(t, 'eyeL', -.42, .62, C[9])
    for s in (-1, 1):
        t.stroke([(s * .30, 1.99, .05), (s * .36, 2.05, .05)], .006, on='door'); t.stroke([(s * .78, 1.62, .05), (s * .82, 1.52, .05), (s * .80, 1.44, .05)], .006, C[1], on='door')
        t.fill(t.at('glass') * t.edge(np.abs((t.P[:, 0] - s * .47) * .8 + (t.P[:, 1] - 1.98)) - .02) * (t.P[:, 0] * s > 0), '#5a4a9c')
    for k in (-.4, 0., .4): t.stroke([(-.04, 1.355 + .05 * k, .14), (-.20, 1.300 + .10 * k, .17), (-.36, 1.290 + .11 * k, .16), (-.54, 1.370 + .08 * k, .14), (-.63, 1.47 + .02 * k, .11)], .0055, C[12] if k else '#b48cf0', on='hair')
    t.stroke([(-.70, 2.13, .13), (-.52, 2.21, .14), (-.34, 2.215, .14)], .006, '#b48cf0' if not COLD else '#7fc4e4', on='hair')
    for a, b in (((.50, .10, .06), (.86, .17, .06)), ((.20, .15, .06), (.36, .08, .06)), ((.98, .20, .06), (1.10, .09, .06))): t.stroke([a, b], .006, '#ffffff', on='steel'); t.stroke([(-q * (i == 0) + q * (i == 0) - q if i == 0 else q, y, z) for i, (q, y, z) in enumerate((a, b))][:1] + [(-b[0], b[1], b[2])], .006, '#ffffff', on='steel')
    for p, q in (((-1.10, 1.30, .05), (-.94, 1.20, .05)), ((1.04, 2.36, .05), (.86, 2.46, .05)), ((-.30, 2.42, .05), (-.16, 2.36, .05)), ((-1.02, .74, .05), (-.86, .66, .05))): t.stroke([p, q], .0065, C[2], on='door')
    for i in range(5): h = (.86 + .035 * i, 1.16 + .03 * np.sin(i * 1.5) + (i == 4) * -.07); t.stroke([(h[0], h[1] - .05, .05), (h[0] + .004 * (i - 2), h[1] + .035, .05)], .017, C[1], on='door', taper=(0, 0))
    t.decal((.93, 1.08, .05), (0, 0, 1), .16, lambda cv: cv.put(cv.mask(ellipse((0, 6), 38, 30)), C[1]), on='door')                     # somebody was dragged out


# ---- moves
def idle(p, t, u):
    look = key(u, (0, 0), (.22, 0), (.27, -1), (.45, -1), (.50, 1), (.80, 1), (.86, 0), (1, 0)); b = 34 * bump(u, .12, .18) + 34 * bump(u, .62, .67)
    for n in 'LR': f.ways(p, 'eye' + n, (0, 13 * look, 0)); f.ways(p, 'lid' + n, (b, 0, 0))
    f.ways(p, 'browR', move=(0, .055 * ramp(u, .26, .30) * (1 - ramp(u, .84, .90)), 0)); a = 5 * bump(u, .50, .58) * np.sin(u * 160); f.ways(p, 'tacheL', (0, 0, -a)); f.ways(p, 'tacheR', (0, 0, a)); f.ways(p, 'chain', (0, 0, 2.5 * wave(u, 3)))


def slide(p, k): p.move('leafL', x=-1.40 * k); p.move('leafR', x=1.40 * k)


def jolt(p, a, up=1):
    for n, s in (('L', -1), ('R', 1)): f.ways(p, 'tache' + n, (0, 0, s * 16 * a * up)); f.ways(p, 'brow' + n, move=(0, .07 * a, 0)); f.ways(p, 'lid' + n, (-34 * a, 0, 0)); f.ways(p, 'tie' + n, (0, 0, s * 12 * a))


def opening(p, t, u): slide(p, key(t, (0, 0), (.08, -.012, 'out'), (.46, 1.02, 'ease'), (.60, 1, 'ease'))); jolt(p, ss(0, .10, t)); f.ways(p, 'chain', (0, 0, 30 * ss(.08, .30, t)))


def slam(p, t, u): slide(p, key(t, (0, 1), (.20, 0, 'in'), (.25, .030, 'out'), (.30, 0, 'in'), (.40, 0))); a = ss(.17, .20, t) * (1 - ss(.24, .40, t)); jolt(p, a, -1); f.ways(p, 'nose', (0, 0, 0), size=1 + .22 * a); f.ways(p, 'chain', (0, 0, -30 * (1 - ss(.1, .2, t)) + 22 * a)); [p.size('leaf' + n, 1 - .02 * a, 1, 1) for n in 'LR']


f.clip('idle', 6., loop=True, fn=idle, floor=None); f.clip('open', .6, fn=opening, floor=None); f.clip('shut', .4, fn=slam, floor=None, events=dict(strike=.2))
if __name__ == '__main__': f.main()

"""DOOR of floor 1: a tin roller door that somebody painted a mouth on. It learned to use it. Opens like jaws: the top goes up, the bottom goes down."""
from _prop import *                                                                                                               # noqa: F401,F403
import numpy as np

ID = next((a for a in sys.argv[1:] if not a.startswith('-')), 'door_tin')
f = Prop(ID, 'TIN DOOR', 'It bites after closing time.', kind='door', floor=0 if ID == 'door' else 1, size=2.6, height=2.6, radius=1.2, wide=2.4, need='open shut', two=None, light=(-.35, .75, .62), pen=.0085, accent='#ff3f9a', outline=1., pitch=6, open_=.6, weld=[('top', 'toph'), ('bottom', 'bottomh'), ('ztop', 'ztoph'), ('zbottom', 'zbottomh')],
         show=dict(views=((0, 2), (32, 8), (90, 4), (180, 2)), close=dict(yaw=12, pitch=4, zoom=1.5, at=(0, 1.55, 0)), close2=dict(yaw=-40, pitch=12, zoom=1.7, at=(-.2, 1.2, 0)), far=7, strip=(18, 5), stripbox=((-1.25, 0, -.1), (1.25, 2.7, .1))))
f.bone('root', None, (0, 0, 0)); f.bone('up', 'root', (0, 1.9, 0)); f.bone('low', 'root', (0, .6, 0)); f.bone('nose', 'up', (0, 1.90, .06)); f.bone('browA', 'up', (-.52, 2.24, .07)); f.bone('browB', 'up', (.52, 2.24, .07))
SPLIT, H, SL = 1.17, 2.6, .13
mw = 1.02
lipU = lambda x: SPLIT + .10 + .33 * np.sqrt(np.clip(1 - (x / mw) ** 2, 0, 1)) - .07 * np.exp(-(x / .16) ** 2)                      # noqa: E731
lipL = lambda x: SPLIT + .10 - .56 * np.sqrt(np.clip(1 - (x / mw) ** 2, 0, 1))                                                    # noqa: E731
inside = lambda x, y, g=0.: (np.abs(x) < mw - g) & (y < lipU(x) - g) & (y > lipL(x) + g)                                          # noqa: E731


def tin(x, y):
    """How far the sheet stands out: slats, dents from both sides, a hollow behind the teeth."""
    z = .030 + .016 * np.abs(np.sin(np.pi * y / SL)) ** .8; k = np.clip((np.minimum(lipU(x) - y, y - lipL(x))) / .07, 0, 1) * (np.abs(x) < mw); z = z * (1 - k) + .010 * k
    for cx, cy, r, d in ((.80, .40, .20, -.045), (-.95, 1.72, .17, .035), (.98, 1.60, .16, -.035), (-.62, .24, .15, .030), (.05, 2.42, .20, -.030)): z = z + d * np.exp(-((x - cx) ** 2 + (y - cy) ** 2) / r ** 2 * 1.6)
    return np.clip(z, .006, .09)


def leaf(y0, y1):
    n = int(round((y1 - y0) / (SL / 2)))

    def g(u, v): x = (u - .5) * 2.4; y = y0 + v * (y1 - y0); return np.stack([x, y, tin(x, y) - .006], 1)
    return shells(sheet(g, 7, n, .012, zones=('tin', 'hid')), 'tin', 'hid')


for n, y0, y1, b in (('top', SPLIT, H, 'up'), ('bottom', 0, SPLIT, 'low')): q, h = leaf(y0, y1); f.add(n, q, 'tin', b, line=.9); f.add(n + 'h', h, 'hid', b, dens=.10, line=.9)
xs = np.linspace(-mw + .003, mw - .003, 15); xs = np.sin(np.linspace(-1, 1, 15) * np.pi / 2) * (mw - .003)
yS = SPLIT + .004
upx = xs[np.array([lipU(x) for x in xs]) > yS]
f.add('lipU', pipe(np.stack([xs, np.maximum(lipU(xs), yS), 0 * xs + .050], 1), .052, 6, 13, flat=.75, up=(0, 0, 1)), 'lip', 'up', line=.9)
xl = np.array([x for x in np.linspace(-mw, mw, 41) if lipL(x) < SPLIT - .03]); xl = np.linspace(xl[0], xl[-1], 13)
f.add('lipL', pipe(np.stack([xl, lipL(xl), 0 * xl + .050], 1), .058, 6, 12, flat=.75, up=(0, 0, 1)), 'lip', 'low', line=.9)
tx = np.linspace(-.86, .86, 8); ty = np.linspace(-.74, .74, 7)
f.add('teethU', same([horn((x, lipU(x) + .01, .040), (x * .97, lipU(x) - L, .056), .100, (.03 * np.sign(x), 0, .012), 5, 4, .40, power=.62, up=(1, 0, 0)) for x, L in zip(tx, (.27, .43, .34, .40, .22, .42, .47, .25))]), 'bone', 'up', line=.85, contact=.25)
f.add('teethL', same([horn((x, lipL(x) - .01, .046), (x * 1.0, lipL(x) + L, .066), .098, (.02 * np.sign(x), 0, .012), 5, 4, .40, power=.62, up=(1, 0, 0)) for x, L in zip(ty, (.30, .40, .36, .20, .44, .38, .28))]), 'bone', 'low', line=.85, contact=.8)
f.add('gold', horn((tx[4] + .0, lipU(tx[4]) + .01, .046), (tx[4] * .97, lipU(tx[4]) - .345, .064), .104, (.0, 0, .012), 5, 4, .42, power=.62, up=(1, 0, 0)), 'brass', 'up', line=.85, contact=.25)

# ---- eyes: hub caps with somebody behind them
for n, x, y, r in (('eyeA', -.52, 1.98, .190), ('eyeB', .53, 1.95, .150)):
    f.add('cap' + n[-1], turned([(r * 1.30, -.030), (r * 1.34, .010), (r * 1.22, .042), (r * 1.06, .046), (r * .98, .020), (0, .018)], 14, at=(x, y, .046), axis=(0, 0, 1)), 'chrome', 'up', line=.8, dens=.9)
    f.eye(n, (x, y, .066), r, 'up', deg=(2, -4 * np.sign(x), 0), flat=.34, iris='#c6ff2a', pupil=.36, irisr=.60, white='#fff3cf', lid='#20808c', lidopen=48, lidtilt=0, glow=.55, veins=6, both=False, n=10, dens=1.25)
f.add('browA', pipe([(-.86, 2.36, .055), (-.66, 2.335, .075), (-.44, 2.235, .085), (-.20, 2.13, .075)], [.036, .042, .044, .036], 6, 6, up=(0, 0, 1)), 'pipe', 'browA', line=.85)
f.add('browB', pipe([(.84, 2.27, .055), (.66, 2.285, .075), (.44, 2.215, .085), (.22, 2.11, .075)], [.032, .040, .042, .036], 6, 6, up=(0, 0, 1)), 'pipe', 'browB', line=.85)
# ---- nose: a padlock
f.add('hasp', merge(rounded((.17, .10, .03), .010, at=(0, 1.915, .052)).zoned('chrome'), *[turned([(0, 0), (.016, 0), (.010, .012), (0, .014)], 6, at=(s * .058, 1.915, .066), axis=(0, 0, 1)).zoned('brass') for s in (-1, 1)]), 'chrome', 'up', line=.7)
f.add('nose', merge(pipe([(-.062, 1.76, .078), (-.064, 1.85, .078), (-.035, 1.905, .080), (.035, 1.905, .080), (.064, 1.85, .078), (.062, 1.76, .078)], .016, 5, 9, cap='flat').zoned('chrome'), rounded((.225, .185, .070), .022, at=(0, 1.700, .080)).zoned('brass')), 'brass', 'nose', line=.9, dens=1.2)
# ---- hardware
f.add('bumper', pipe([(-1.18, .040, .052), (1.18, .040, .052)], .040, 6, 2, cap='flat'), 'rubber', 'low', line=.7, dens=.7)
f.add('rail', rounded((2.38, .075, .055), .014, at=(0, 2.555, .045)), 'pipe', 'up', line=.8, dens=.7)
f.add('patch', merge(plate([(.66, .30), (1.08, .34), (1.05, .62), (.70, .60)], .012, .004, at=(0, 0, .060)).zoned('patch'), *[turned([(0, 0), (.016, 0), (.011, .010), (0, .013)], 5, at=(x, y, .066), axis=(0, 0, 1)).zoned('chrome') for x, y in ((.70, .335), (1.04, .375), (1.015, .585), (.735, .565))]), 'patch', 'low', line=.7)
f.both()

# ---- colors
f.coat('tin', '#3fb6b4', shade='#17527c', hi='#b8f5e6', rim='#ffb02a', shine=.10, scuff=.55, grime=.55, crease=.8, dots=.9); f.coat('lip', '#ff3f9a', shade='#9c0f5c', hi='#ffc0da', shine=.55, scuff=.2, grime=0); f.coat('bone', '#fff4d8', shade='#e9b566', hi='#ffffff', shine=.45, scuff=.1, grime=0, solid=.25, ao=.5); f.coat('brass', '#ffc62e', shade='#a84f10', shine=.7, grime=0)
f.coat('chrome', '#cfe3e8', shade='#4a6c9a', shine=.8, grime=0); f.coat('pipe', '#f2701f', shade='#8c2418', hi='#ffc27a', shine=.3, scuff=.6); f.coat('rubber', '#3a2a52', shade='#1a1030', shine=.1); f.coat('hid', '#17406a', light=0, line=0); f.coat('patch', '#e8a51e', shade='#9a4a12', hi='#ffe08a', scuff=.6, shine=.1)


@f.under
def paint(t):
    x, y = t.P[:, 0], t.P[:, 1]; m = t.at('tin') * (t.P[:, 2] > 0); n = .05 * (t.noise(4, 3, 5) - .5)
    d = np.where(np.abs(x) < mw, np.maximum(y - lipU(x), lipL(x) - y), .2)                                                          # < 0 inside the mouth
    r = t.noise(3.1, 4, 9) + .12 * ss(.9, 1.2, np.abs(x)); sl = np.mod(y / SL, 1); t.fill(m * ss(.58, .60, r + .30 * np.exp(-y / .25)), '#d9691c'); t.fill(m * ss(.70, .72, r + .30 * np.exp(-y / .25)), '#8f3216')
    t.fill(m * t.edge((np.minimum(sl, 1 - sl) - .055) * SL), '#17406a'); t.fill(m * t.edge(np.abs(sl - .30) * SL - .012), '#8fe6d8'); t.dots(m * (sl > .5), np.clip((sl - .55) * 1.3, 0, .55), '#1f7f98')
    h = t.edge(y - .25 - .3 * n); t.fill(m * h, '#ffc21f'); t.fill(m * h * t.bands(x + y, .30, .5), '#3a1c50')                       # hazard stripes, long ignored
    t.fill(m * t.edge(d - .115 - n), '#ffd0e2'); t.fill(m * t.edge(d - .085 - n), '#ff3f9a')
    for i, (cx, w, L) in enumerate(((-.70, .020, .30), (-.33, .016, .20), (.12, .022, .34), (.47, .015, .16), (.78, .018, .26))):
        y0 = lipL(cx) - .06; b = y0 - L; t.fill(m * t.edge(np.maximum(np.abs(x - cx) - w * (1 + .5 * ss(b + .10, b, y)), np.maximum(y - y0, b - y))), '#ff3f9a')
    t.fill(m * t.edge(d), '#4a0a3c'); t.fill(m * t.edge(d + .10 + n), '#25062a')
    q = np.hypot((x - .02) / .46, (y - .74) / .20); t.fill(m * t.edge((q - 1) * .2) * t.edge(d + .02), '#c21860')                    # a tongue, somewhere back there


def scribble(cv):
    cv.brush([(-30, 6), (-10, 22), (14, 20), (30, 2), (20, -20), (-6, -26), (-26, -14), (-31, 6)], 3.2, '#c6ff2a', taper=(.1, .1)); cv.brush([(-12, 6), (-10, -2)], 3.4, '#c6ff2a'); cv.brush([(10, 7), (12, -1)], 3.4, '#c6ff2a'); cv.brush([(-14, -11), (0, -17), (15, -9)], 3., '#c6ff2a')


@f.over
def ink(t):
    for x, y, r in ((-.98, 1.42, .020), (-.90, 1.52, .015), (1.02, 2.30, .018), (.93, 2.38, .015), (-1.05, .52, .018)):                                 # holes with bright bent rims
        t.decal((x, y, .05), (0, 0, 1), r * 5, lambda cv: (cv.put(cv.mask(star((0, 0), 40, 26, 9, 3, jitter=.4)), '#d8fff2'), cv.put(cv.mask(ellipse((0, 0), 19, 18)))), on='tin')
    t.decal((-.93, .62, .05), (0, 0, 1), .30, scribble, on='tin')
    for a, b in (((.62, .22, .05), (.95, .29, .05)), ((-.30, .33, .05), (-.52, .45, .05)), ((-.26, .30, .05), (-.44, .40, .05)), ((.90, 1.78, .05), (1.12, 1.90, .05)), ((-1.14, 2.30, .05), (-.96, 2.44, .05))): t.stroke([a, b], .0070, '#e6fff4', on='tin')
    t.decal((0, 1.690, .116), (0, 0, 1), .19, lambda cv: (cv.put(cv.mask(ellipse((-17, 4), 10, 13))), cv.put(cv.mask(ellipse((17, 4), 10, 13))), cv.brush([(-34, -30), (0, -38), (34, -30)], 2.5, taper=(.3, .3)), cv.brush([(-36, 30), (-20, 36)], 3, '#fff3c0')), on='brass')
    for (x, y) in list(zip(tx, lipU(tx)))[::2]: t.stroke([(x - .03, y - .06, .07), (x - .035, y - .15, .075)], .0045, '#d08a34', on='bone', taper=(.1, .8))


# ---- moves
def idle(p, t, u):
    look = key(u, (0, 0), (.30, 0), (.36, 1, 'ease'), (.58, 1), (.64, -1, 'ease'), (.90, -1), (1, 0, 'ease'))
    for n, lid, b in (('eyeA', 'lidA', 0), ('eyeB', 'lidB', .02)): f.ways(p, n, (0, 16 * look, 0)); f.ways(p, lid, (62 * bump(u, .14 + b, .20 + b) + 62 * bump(u, .70 + b, .76 + b), 0, 0))
    f.ways(p, 'nose', (0, 0, 2.5 * wave(u, 2)))


def gape(p, k, r=0.):                                                                                                             # k 0..1 how far open
    p.move('up', y=1.66 * k + r); p.move('low', y=-1.44 * k)


def wide(p, a, tilt):
    for n in ('eyeA', 'eyeB'): f.ways(p, n, size=1 + .16 * a)
    for n in ('lidA', 'lidB'): f.ways(p, n, (-26 * a, 0, 0))
    f.ways(p, 'browA', (0, 0, -tilt), (0, .05 * a, 0)); f.ways(p, 'browB', (0, 0, tilt), (0, .05 * a, 0))


def opening(p, t, u): gape(p, key(t, (0, 0), (.09, -.022, 'out'), (.46, 1.03, 'ease'), (.60, 1, 'ease')), 0); wide(p, ss(0, .12, t), 9 * ss(0, .12, t)); f.ways(p, 'nose', (0, 0, 20 * np.sin(t * 24) * ss(0, .1, t) * (1 - ss(.4, .6, t))))


def slam(p, t, u): gape(p, key(t, (0, 1), (.20, 0, 'in'), (.25, .035, 'out'), (.31, 0, 'in'), (.40, 0)), .0); a = ss(.18, .20, t) * (1 - ss(.24, .40, t)); wide(p, -.8 * a, -12 * a); f.ways(p, 'nose', (0, 0, 26 * np.sin((t - .2) * 34) * ss(.2, .23, t) * (1 - ss(.26, .40, t)))); p.size('up', 1, 1 - .03 * a, 1); p.size('low', 1, 1 - .04 * a, 1)


f.clip('idle', 6., loop=True, fn=idle, floor=None); f.clip('open', .6, fn=opening, floor=None); f.clip('shut', .4, fn=slam, floor=None, events=dict(strike=.2))
if __name__ == '__main__': f.main()

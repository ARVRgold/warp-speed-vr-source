"""MOP TOP: a wet mop that has cleaned up after everybody for years and was never thanked. Sulks under its own hair, sloshes along in two buckets, a scrubbing brush for a lower jaw.
When it has had enough it whirls: the face stays on you, the ropes stand out like a saw blade of dirty water. Afterwards it is dizzy and sorry. In its hair hangs the twin of ODD SOCK."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))                                   # noqa: E401,E702
from foekit import *                                                                                                              # noqa: F401,F403
import numpy as np

f = Foe('moptop', 'MOP TOP', 'Wipes the floor with you.', floor=1, size=1.7, radius=.46, height=1.7, tex=1024, pen=.0068, accent='#4fc8ff', stats=dict(hp=180, speed=1.9), stride=1., aim='head', aimLimit=(45, 20), outline=1.1, pitch=6)
f.bone('root', None, (0, 0, 0)); f.bone('body', 'root', (0, .42, 0)); f.bone('head', 'body', (0, .82, 0)); f.bone('jaw', 'head', (0, .70, .06)); f.bone('nose', 'head', (0, .86, .27)); f.bone('drip', 'nose', (0, .755, .375)); f.bone('mop', 'head', (0, 1.18, 0)); f.bone('stick', 'mop', (0, 1.24, 0)); f.bone('stick1', 'stick', (.01, 1.47, 0)); f.bone('footL', 'root', (-.215, .17, .03)); f.bone('footR', 'root', (.215, .17, .03))

# ---- the ropes: eight tufts of three round the crown, the front one is a short fringe. One tuft = bones sK0 (crown to shoulder), sK1, sK2
AZ = np.arange(8) * 45.
def on(a, r, y): a = np.radians(a); return np.array([np.sin(a) * r, y, np.cos(a) * r])                                            # noqa: E302,E704


for k in range(8):
    f.bone('s%d0' % k, 'mop', on(AZ[k], .12, 1.20)); f.bone('s%d1' % k, 's%d0' % k, on(AZ[k], .33, 1.05) if k else on(0, .31, 1.12))
    if k: f.bone('s%d2' % k, 's%d1' % k, on(AZ[k], .41, .70))

ROPE = dict(A=([(0, 1.215, .06), (.01, 1.215, .17), (0, 1.13, .29), (-.02, .98, .365), (.01, .80, .40), (-.015, .60, .425), (.02, .42, .43), (.05, .285, .44)], [.030, .044, .050, .050, .050, .052, .056, .034]),
            B=([(0, 1.19, .06), (-.01, 1.19, .16), (.01, 1.10, .27), (.03, .95, .33), (0, .76, .355), (.02, .58, .37), (-.01, .46, .375), (-.05, .37, .36)], [.030, .044, .052, .052, .050, .052, .052, .030]),
            C=([(0, 1.225, .06), (0, 1.225, .18), (-.01, 1.14, .30), (.015, 1.0, .385), (-.02, .82, .415), (.01, .62, .435), (.04, .48, .455), (.02, .36, .49)], [.028, .042, .048, .050, .050, .050, .054, .032]))
LAY = {z: [(42.5 + 13.75 * i, int(np.clip(round((42.5 + 13.75 * i) / 45.), 1, 7))) for i in range(j, 21, 3)] for j, z in enumerate('ACB')}                       # azimuth and tuft of every rope; the face stays free


def tuft(z):
    def w(V):
        a = np.degrees(np.arctan2(V[:, 0], V[:, 2])) % 360; q = np.array([x for x, _ in LAY[z]]); k = np.array([x for _, x in LAY[z]])[np.abs((a[:, None] - q + 180) % 360 - 180).argmin(1)]; y = V[:, 1]; r = np.hypot(V[:, 0], V[:, 2]); a1 = ss(1.11, .97, y); a2 = ss(.80, .60, y); m = ss(.10, .06, r) * (y > 1.1); W = {'mop': m}
        for q in range(1, 8): h = (k == q) * (1 - m); W['s%d0' % q] = h * (1 - a1); W['s%d1' % q] = h * a1 * (1 - a2); W['s%d2' % q] = h * a1 * a2
        return W
    return w


for z, (pts, r) in ROPE.items(): f.add('rope' + z, same([pipe(pts, r, 5, 8).at(deg=(0, a, 0)) for a, _ in LAY[z]]), 'rope', tuft(z), wobble=lambda V: .5 * ss(1., .4, V[:, 1]), line=.9, contact=.12)
FR = [(-34, 1.00, .365, .040), (-17, 1.055, .385, .042), (0, 1.075, .375, .038), (17, 1.04, .395, .042), (34, .985, .375, .042)]                                   # the fringe: azimuth, end height, end radius, thickness
FP = [[on(a * .5, .07, 1.205), on(a * .8, .20, 1.215), on(a, .31, 1.15), on(a + 2 * (i % 2), (rr + .35) / 2, (1.15 + y) / 2), on(a * 1.05, rr, y)] for i, (a, y, rr, w) in enumerate(FR)]
f.add('fringe', [pipe(p, [.028, w, w * 1.12, w * 1.12, w * .55], 5, 6) for p, (_, _, _, w) in zip(FP, FR)], 'rope', lambda V: (lambda m, t: dict(mop=m, s00=(1 - m) * (1 - t), s01=(1 - m) * t))(ss(.10, .06, np.hypot(V[:, 0], V[:, 2])), ss(1.17, 1.08, V[:, 1])), wobble=.4, line=.9, contact=.12)

# ---- what lives underneath
S = Sculpt(res=.0135, zone='skin', bone='head')
S.add(ell((0, .60, 0), (.235, .28, .215)), .02, 'skin', 'body').add(ell((0, .92, .02), (.255, .27, .235)), .12).add(ell((0, .90, .12), (.215, .20, .145)), .06)
S.add(ell((0, .655, .165), (.185, .070, .115)), .035, 'skin', 'jaw')
S.cut(extrude((0, .735, .25), [(-.150, -.030), (-.095, .018), (0, .036), (.095, .018), (.150, -.030), (.10, -.020), (0, -.008), (-.10, -.020)], .12, .010), .012, 'mouth')
S.add(cone((0, .895, .24), (0, .825, .335), .045, .064), .020, 'nose', 'nose').add(ell((0, .800, .355), (.062, .058, .056)), .03, 'nose', 'nose')
S.disp(lambda P: .006 * (noise(P, 9, 2, 3) - .5))
f.sculpt('body', S, tris=1000, weights=Soft(.07), wobble=.15, maxedge=.16)
f.add('brush', rounded((.31, .058, .115), .014, at=(0, .672, .262), deg=(-10, 0, 0)), 'wood', 'jaw', line=.9)
tf = [(x, z) for z, n in ((.292, 7), (.240, 6)) for x in np.linspace(-.125, .125, n)]; rng = np.random.default_rng(3)
f.add('bristles', same([turned([(0, 0), (.016, .002), (.024, .062), (.012, .078), (0, .076)], 5).at(deg=(0, rng.uniform(0, 70), 0)).at((x, .690, z), deg=(rng.uniform(-10, 14), 0, -x * 70 + rng.uniform(-8, 8))) for x, z in tf]), 'bristle', 'jaw', line=.7, contact=.4)
f.eye('eyeL', (-.108, .945, .225), .100, 'head', deg=(-2, -9, 0), iris='#ffb21a', pupil=.34, irisr=.60, lid='#6a58c0', lidopen=20, lidtilt=-16, low='#6a58c0', lowopen=34, glow=.45, veins=4, n=10)
f.add('dripT', turned([(0, -.052), (.022, -.044), (.030, -.024), (.020, .004), (.006, .026), (0, .030)], 7).at((0, .755, .375)), 'water', 'drip', line=.6, contact=0)

# ---- stick, clamp, buckets
f.add('clamp', turned([(0, 1.150), (.105, 1.150), (.150, 1.172), (.156, 1.205), (.120, 1.245), (.060, 1.268), (.046, 1.335), (0, 1.335)], 12), 'clamp', 'mop', line=.9); f.add('wing', same([rounded((.075, .050, .022), .008, at=(s * .072, 1.305, 0), deg=(0, 0, s * 18)) for s in (-1, 1)]), 'steel', 'mop', line=.6)
f.add('stick', pipe([(0, 1.30, 0), (.008, 1.42, 0), (.002, 1.54, -.004), (0, 1.655, 0)], .0265, 7, 7), 'stick', Chain(['stick', 'stick1'], (0, 1.68, 0))); f.add('cap', turned([(0, 1.625), (.034, 1.625), (.037, 1.645), (.030, 1.690), (0, 1.702)], 8), 'clamp', 'stick1', line=.7); f.add('hang', ring((0, 1.715, 0), .030, .0075, 9, 4, (90, 0, 0)), 'steel', 'stick1', line=.6)
BK = turned([(0, .004), (.120, 0), (.132, .012), (.160, .215), (.182, .222), (.184, .246), (.168, .254), (.156, .240), (.150, .205), (0, .205)], 15, zones=['pail', 'pail', 'pail', 'lip', 'lip', 'lip', 'lip', 'pail', 'water'])
f.add('pailL', BK.at((-.215, 0, .03)), 'pail', 'footL', line=.9); f.mirror('pailL')
f.add('handleL', pipe([(-.215 + .183 * np.cos(q), .222 - .115 * np.sin(q), .03 + .150 * np.sin(q) + .012) for q in np.linspace(0, np.pi, 6)], .0095, 4, 9, cap='flat'), 'steel', 'footL', line=.7); f.mirror('handleL')
f.add('legL', pipe([(-.10, .46, .0), (-.17, .34, .02), (-.215, .18, .03)], [.085, .070, .062], 7, 5, cap='flat'), 'skin', lambda V: dict(body=ss(.24, .42, V[:, 1]), footL=1 - ss(.24, .42, V[:, 1]))); f.mirror('legL')

# the lost twin of ODD SOCK, stuck in the hair
SK = [(.300, .800, .345), (.318, .70, .375), (.326, .615, .385), (.345, .565, .400), (.395, .540, .400)]
f.add('sock', pipe(SK, [.040, .038, .040, .044, .034], 6, 8, flat=.62, up=(.6, 0, -.8)), 'sock', 's11', wobble=.6, line=.8)

# ---- the blade of water, folded away unless it whirls

def claw(u, v):                                                                                                                   # a hooked wave: thin at the back, tall, then a sharp point that runs ahead
    q = np.radians(4 + 80 * u); h = (.03 + .30 * u ** 1.2) * ss(1.0, .72, u) + .004; r = .98 + .40 * u ** 1.6 + .10 * (v - .5) * u; y = 1.165 + (v - .42) * h + .05 * u ** 2; return np.stack([np.sin(q) * r, y, np.cos(q) * r], 1)


for k in range(4): f.bone('spray%d' % k, 'mop', (0, 1.05, 0))
CL = sheet(claw, 9, 3, .026)
f.add('spray', same([CL.at(deg=(0, 90 * k, 0)) for k in range(4)]), 'foam', lambda V: (lambda k: {'spray%d' % j: (k == j) * 1. for j in range(4)})((np.floor(np.degrees(np.arctan2(V[:, 0], V[:, 2])) % 360 / 90.0001).astype(int)) % 4), line=.9, wobble=.5, contact=0, dens=.6)

# ---- colors
f.coat('rope', '#eaf2ff', shade='#7f8fe0', hi='#ffffff', scuff=0, grime=.0, dots=.9, ao=.75, crease=.5); f.coat('skin', '#5a48ac', shade='#241a5c', hi='#a898f0', scuff=0, grime=0, ao=.8); f.coat('nose', '#8f6fe0', shade='#4a2f9a', hi='#e0d0ff', shine=.35, scuff=0, grime=0); f.coat('mouth', '#2a0f3a', shade='#12061c', light=0, scuff=0, grime=0)
f.coat('wood', '#ffa83a', shade='#b3521a', scuff=.5, grime=0); f.coat('bristle', '#f4fbff', shade='#a8b8e0', light=0, scuff=0, grime=0, ao=.15, crease=0, glow=.15); f.coat('clamp', '#ff6a1f', shade='#a82a2a', hi='#ffc890', shine=.25, scuff=.5); f.coat('steel', '#cdd6e6', shade='#66709a', shine=.6, scuff=.3); f.coat('stick', '#4fc8ff', shade='#2a5cb8', shine=.2, scuff=.7)
f.coat('pail', '#ff6a1f', shade='#a82a2a', hi='#ffc890', shine=.12, scuff=.7, grime=.7); f.coat('lip', '#ffc890', shade='#c2602a', scuff=.5, grime=0); f.coat('water', '#4fc8ff', shade='#2a6cd0', hi='#ffffff', shine=.5, glow=.2, scuff=0, grime=0, ao=0, crease=0); f.coat('foam', '#4fc8ff', shade='#2f7fe0', light=0, glow=.45, scuff=0, grime=0, ao=0, crease=0); f.coat('sock', '#f6e6c2', shade='#c08a78', scuff=0, grime=0, ao=.3)
for q in ('lidL', 'lidR', 'lowL', 'lowR'): f.coat(q, '#6a58c0', shade='#33248a', hi='#b8a8ff', ao=0, crease=0, light=.4, shine=.2, scuff=0, grime=0)
for q in 'LR': f.get('eye' + q).contact = 0
for q in ('eyeL', 'eyeR'):
    if q in f.coats_: e = f.coats_[q]; e.ao = 0; e.crease = 0; e.light = 0; e.dots = 0; e.shine = .3


def laid(P, pts):                                                                                                                 # length along a rope that hangs in the plane x = 0, and the angle round it
    from scipy.spatial import cKDTree
    q = spline(np.asarray(pts, float), 60); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; k = np.clip(cKDTree(q).query(P)[1], 1, 58); d = q[k + 1] - q[k - 1]; d /= np.linalg.norm(d, axis=1, keepdims=True); v = P - q[k]; n = np.cross(d, (1., 0, 0)); return s[k] + (v * d).sum(1), np.arctan2(v[:, 0], (v * n).sum(1))


@f.under
def twist(t):                                                                                                                     # every rope is laid: slanted lines round it; the ends are soaked
    wet = t.at('rope') * t.edge(t.P[:, 1] - .47 - .05 * np.sin(np.arctan2(t.P[:, 0], t.P[:, 2]) * 9)); t.fill(wet, '#a9bde8')
    for z, (pts, r) in ROPE.items():
        m = np.flatnonzero(t.at('rope' + z) > 0); w = m[t.P[m, 1] < .9]; a = np.degrees(np.arctan2(t.P[w, 0].mean(), t.P[w, 2].mean())); a = min((x for x, _ in LAY[z]), key=lambda x: abs((x - a + 180) % 360 - 180))      # which copy carries the paint
        L, g = laid(t.P[m] @ rot((0, a, 0)), pts); k = np.zeros(len(t.P)); k[m] = np.clip(.5 + (.0048 - np.abs((np.mod((L + g / TAU * .12) / .060, 1) - .5) * .060 * .8)) / (t.texel if np.isscalar(t.texel) else t.texel[m]), 0, 1); t.fill(k, '#5566c8')
    m = t.at('fringe')
    A_ = np.degrees(np.arctan2(t.P[:, 0], t.P[:, 2]))
    for p, (a, *_) in zip(FP, FR): L, d, g = t.along(p); t.fill(m * (d < .062) * (np.abs(A_ - a) < 9.5) * t.line((np.mod((L + g / TAU * .12) / .060, 1) - .5) * .060 * .8, .0045), '#4a58b8')
    k = t.at('stick'); t.fill(k * t.bands(t.P[:, 1] + .03 * np.arctan2(t.P[:, 0], t.P[:, 2]) / np.pi, .10, .34), '#fff4de')
    L, d, g = t.along(SK); w = t.at('sock'); t.fill(w * t.bands(L, .062, .5), '#ff3f8e'); t.fill(w * t.edge(np.abs(L - .235) - .032), '#ffb21a'); t.fill(w * (L > .315), '#ffb21a'); t.fill(w * t.edge(L - .018), '#ffb21a')
    # the spray: white crest outside, a second line of foam
    u = np.clip((np.mod(np.degrees(np.arctan2(t.P[:, 0], t.P[:, 2])), 90) - 4) / 80., 0, 1); h = (.03 + .30 * u ** 1.2) * ss(1.0, .72, u) + .004; v = (t.P[:, 1] - 1.165 - .05 * u ** 2) / h + .42; fo = t.at('foam'); t.fill(fo * t.edge((.72 + .07 * np.sin(u * 42) - v) * h), '#f4fdff'); t.fill(fo * t.line((v - .38 - .06 * np.sin(u * 30 + 1)) * h, .009) * (u > .3) * (u < .86), '#c8f2ff'); t.fill(fo * t.edge((u - .22) * .5) * 1., '#c8f2ff')


@f.over
def print_(t):
    P = t.P
    for name, at, R, r, flat, *_ in t.foe.eyes: L = (P - at) @ R / (1, 1, flat * 1.04); t.fill(t.at('skin') * t.edge(np.linalg.norm(L, axis=1) - r * 1.10 - .008), INK)
    for s in (-1, 1):                                                                                                             # bags under the eyes, a sad crease round the mouth, freckles of mildew
        t.stroke([(s * .045, .835, .27), (s * .115, .812, .255), (s * .185, .850, .20)], [.002, .0055, .002], on='skin'); t.stroke([(s * .165, .765, .225), (s * .178, .715, .215), (s * .168, .675, .21)], [.002, .006, .002], on='skin')
        for x, y, z, w in ((.160, .790, .22, .010), (.135, .775, .235, .007), (.180, .800, .20, .006)): t.fill(t.at('skin') * t.edge(np.linalg.norm(P - [s * x, y, z], axis=1) - w - .008), '#8fdcc8')
    w = t.at('wood'); t.fill(w * t.line(P[:, 1] - .664 - .004 * np.sin(P[:, 0] * 50), .0022) * (t.N[:, 2] > .5), '#b3521a'); t.fill(w * t.line(P[:, 1] - .680 + .003 * np.sin(P[:, 0] * 38 + 1), .0018) * (t.N[:, 2] > .5), '#b3521a')
    t.stroke([(-.03, .85, .325), (-.026, .815, .385)], [.004, .010, .004], '#f4ecff', on='nose')
    # pails: a printed wave, a dent, a drip running over the rim
    b = t.at('pail') * (P[:, 1] > .02) * (P[:, 1] < .212); a = np.arctan2(P[:, 0] + .215, P[:, 2] - .03); y = P[:, 1]; t.fill(b * t.edge(np.abs(y - .115 - .012 * np.sin(a * 6)) - .024), INK); t.fill(b * t.edge(np.abs(y - .115 - .012 * np.sin(a * 6)) - .019), '#fff4de'); t.fill(b * t.edge(np.abs(y - .115 - .012 * np.sin(a * 6)) - .007), '#4fc8ff')
    for a0, y1, w_ in ((.35, .135, .012), (-.5, .17, .009), (2.2, .10, .012), (-2.4, .15, .010)):
        q = [(-.215 + np.sin(a0) * rr, yy, .03 + np.cos(a0) * rr) for yy, rr in ((.252, .176), (.22, .178), ((.21 + y1) / 2, .158), (y1, .150))]; t.stroke(q, [w_ + .005] * 3 + [w_ + .008], INK, taper=(0, 0), on=('pail', 'lip')); t.stroke(q, [w_] * 3 + [w_ + .003], '#7fdcff', taper=(0, 0), on=('pail', 'lip'))


# ---- moves
f.stance = 'spray0 s.01; spray1 s.01; spray2 s.01; spray3 s.01'
S1 = ['s%d1' % k for k in range(1, 8)]; S2 = ['s%d2' % k for k in range(1, 8)]
SW = [(S1 + ['s01'], 1.7, .22, .75), (S2, 2.1, .20, .85), (['stick', 'stick1'], 4., .2, .6), (['drip'], 3.5, .3)]


def hair(p, l0=0., l1=0., l2=0., lag=0., k=None, long=1.):                                                                        # lifts the tufts outward like an umbrella (degrees per joint), lag bends them round the axis
    for q in range(8) if k is None else k:
        Y = rot((0, AZ[q], 0))
        for j, d in enumerate((l0, l1, l2) if q else (l0, l1 * .75)): p.turn('s%d%d' % (q, j), Y @ rot((0, lag * (1 if j else .6), 0)) @ rot((-d, 0, 0)) @ Y.T)
        if long != 1: p.size('s%d1' % q, 1, long, 1)
        if q == 0 and long != 1: p.size('s01', 1, 1 + 1.6 * (long - 1) / .22, 1)


def lids(p, up, low=0.): [p.rot(q, up) for q in ('lidL', 'lidR')]; [p.rot(q, low) for q in ('lowL', 'lowR')]                       # noqa: E302,E704


def drop(p, u, a=.35): k = np.clip((u - a) / .45, 0, 1); g = np.clip((u - a - .45) / (.55 - a if a < .5 else .2), 0, 1); p.size('drip', max(.05, k) if u >= a else .05); p.move('drip', y=-.75 * g * g) if g > 0 else None                                                                            # noqa: E302,E704


def idle(p, t, u):
    p.squash('body', 1 + .035 * wave(u, 1)); p.rot('body', 2, 0, 3 * wave(u, 1, .25)); p.rot('head', 3 + 3 * wave(u, 1, .1), 7 * wave(u, 1, .3), -3 * wave(u, 1, .2)); p.rot('jaw', 3 * wave(u, 2)); lids(p, 6 + 60 * bump(u, .52, .60)); p.rot('nose', 3 * wave(u, 2, .2)); drop(p, u)
    p.rot('footL', -9 * bump(u, .1, .3), 0, 0); [p.rot(q, 0, 14 * key(u, (0, 0), (.15, 1, 'ease'), (.40, 1), (.5, -.6, 'ease'), (.8, -.6), (1, 0, 'ease'))) for q in ('eyeL', 'eyeR')]


f.clip('idle', 2.4, loop=True, fn=idle, follow=SW)


def slosh(p, t, u):                                                                                                               # heavy pails full of water: heave, plonk, slop over
    for b, ph, s in (('footL', 0., -1), ('footR', .5, 1)): z, y, on_ = stride(u, 1., .17, .58, ph); w = (u + ph) % 1; p.move(b, z=z, y=y, x=s * .02); p.rot(b, 0 if on_ else 24 * np.sin(TAU * (w - .58) / .42), 0, s * 7 * (not on_) * np.sin(np.pi * (w - .58) / .42))
    s = np.cos(TAU * (u - .29)); p.move('body', x=-.06 * s, y=.035 * abs(np.sin(TAU * (u - .29))) - .015); p.rot('body', 9, -10 * wave(u, 1), 9 * s); p.squash('body', 1 - .06 * np.cos(2 * TAU * (u - .06))); p.rot('head', 2, 8 * wave(u, 1, .08), -11 * np.cos(TAU * (u - .37))); p.rot('jaw', 5 * wave(u, 2)); p.rot('stick', 0, 0, -6 * np.cos(TAU * (u - .42))); lids(p, 2); p.size('drip', .5)


f.clip('move', .58, loop=True, fn=slosh, events=[(.01, 'step'), (.30, 'step')], follow=SW)


def spawn(p, t, u):                                                                                                               # a puddle of ropes on the floor; it rises, heavy with water, and shakes itself like a dog
    k = key(t, (0, 0), (.12, .06), (.42, 1.12, 'out'), (.54, .94, 'ease'), (.64, 1, 'ease')); p.move('body', y=-.30 * (1 - k)); p.size('body', 1 + .30 * (1 - k), .22 + .78 * k, 1 + .30 * (1 - k)); p.size('mop', 1, 1 + .4 * (1 - k), 1); hair(p, 14 * (1 - k), 44 * (1 - k), 22 * (1 - k)); g = ramp(t, .56, .64) * ramp(t, 1.12, .98)
    p.rot('head', 8 * g, 46 * g * np.sin((t - .56) * 34), 0); p.rot('body', 4 * g, -14 * g * np.sin((t - .56) * 34), 0); lids(p, 62 * (1 - ramp(t, .30, .5)) + 40 * g, 20 * g); p.rot('jaw', 10 * g); p.size('drip', .3); [p.move(b, y=.06 * bump(t, .0, .14)) for b in ('footL', 'footR')]


f.clip('spawn', 1.2, fn=spawn, events=[(.14, 'land'), (.60, 'shake')], follow=SW)
f.clip('hurt', .25, fn=lambda p, t, u: (p.squash('body', 1 - .16 * bump(u, 0, .9)), p.rot('body', -12 * bump(u, 0, 1)), p.rot('head', -16 * bump(u, 0, 1), 0, 9 * bump(u, 0, 1)), p.rot('jaw', 16 * bump(u, 0, 1)), lids(p, 60 * bump(u, 0, 1), 20 * bump(u, 0, 1)), p.rot('nose', -20 * bump(u, 0, .7)), p.size('drip', .3)), follow=SW)


def stun(p, t, u):                                                                                                                # the room turns, the mop does not: head circles, pails crossed, ropes wound round the neck
    p.move('footL', x=.13, z=.10).move('footR', x=-.10, z=-.06).rot('footL', 0, 14, 0).rot('footR', 0, -12, 0); p.move('body', x=.05 * wave(u, 1), z=.04 * wave(u, 1, .25)); p.rot('body', 11 * wave(u, 1, .25), 0, -13 * wave(u, 1)); p.rot('head', 14 * wave(u, 1, .12), 0, -16 * wave(u, 1, .87)); p.rot('jaw', 13 + 4 * wave(u, 2)); p.rot('nose', 0, 0, 12 * wave(u, 1, .7)); hair(p, 0, 3, 6, 15)
    p.rot('stick', 16 * wave(u, 1, .05), 0, -16 * wave(u, 1, .8)); p.rot('stick1', 22 * wave(u, 1, 0), 0, -22 * wave(u, 1, .75)); p.rot('eyeL', 32 * wave(u, 2), 32 * wave(u, 2, .25)); p.rot('eyeR', 32 * wave(u, 2, .5), 32 * wave(u, 2, .75)); p.rot('lidL', 30); p.rot('lidR', -8); p.size('drip', .9)


f.clip('stun', 1.8, loop=True, fn=stun, follow=SW)


def taunt(p, t, u):                                                                                                               # wrings itself out in front of you: twists up like a rag, then a long wet sigh
    k = key(t, (0, 0), (.45, 1, 'ease'), (.72, 1.08), (.86, -.25, 'back'), (1.02, 0, 'ease')); p.turn('mop', rot((0, 150 * k, 0))); hair(p, 0, -13 * k, -9 * k, 26 * k); p.rot('body', 0, -26 * k, 0); p.rot('head', -8 * k, 20 * k, 0); p.squash('body', 1 + .09 * k); lids(p, 46 * max(k, 0), 22 * max(k, 0)); s = bump(t, .92, 1.4); p.rot('head', 12 * s); p.rot('jaw', 12 * s); p.squash('body', 1 - .08 * s); p.size('drip', 1.2 * ramp(t, .3, .7) + .05); p.move('drip', y=-.8 * ramp(t, .74, .98) ** 2)


f.clip('taunt', 1.45, fn=taunt, events=[(.80, 'splash')], follow=SW)


def die(p, t, u):                                                                                                                 # one last half turn, then the water runs out of it: a flat wet star of ropes, the stick falls last
    k = key(t, (0, 0), (.16, -.10, 'out'), (.52, 1, 'in'), (.62, .92, 'out'), (.72, 1, 'ease')); o = max(0, k); p.turn('mop', rot((0, 200 * ramp(t, 0, .5), 0))); up = bump(t, .02, .50); hair(p, 26 * up + 12 * o, 50 * up + 62 * o, 6 * up + 14 * o, -14 * up); p.move('body', y=-.33 * o); p.size('body', 1 + .30 * o, 1 - .78 * o, 1 + .30 * o)
    p.rot('head', 0, 0, 10 * bump(t, 0, .5)); lids(p, 90 * ramp(t, .15, .5), 30 * ramp(t, .15, .5)); f_ = key(t, (.58, 0), (.98, 1, 'in'), (1.06, .93, 'out'), (1.14, 1, 'in')); p.size('stick', 1, 1 + 3.2 * o, 1); p.rot('stick', 0, 0, 86 * f_); p.size('drip', .05); p.rot('footL', 0, 0, 80 * key(t, (.40, 0), (.72, 1, 'in'))); p.move('footL', x=-.22 * ramp(t, .4, .72), y=0); p.rot('footR', -12 * o, 0, -10 * o); p.move('footR', x=.12 * o)


f.clip('die', 1.35, fn=die, events=[(.52, 'fall'), (.98, 'fall')], follow=[(['stick1'], 4., .2)])
# tell: winds itself up against the turn, ropes rise like a hem, one bucket digs in


def wind(p, k, tr=0., t=0., h=True):
    p.turn('mop', rot((0, -360 * k, 0))); hair(p, 16 * k, 46 * k, 12 * k, 26 * k, long=1 + .08 * k) if h else None; p.rot('body', 9 * k, -30 * k, 5 * k); p.rot('head', 2 * k + 1.2 * tr * np.sin(t * 58), 30 * k, -4 * k); p.move('body', y=-.10 * k); p.squash('body', 1 - .13 * k); p.move('footL', x=-.09 * k, z=.10 * k); p.move('footR', x=.09 * k, z=-.12 * k); p.rot('footR', 0, 18 * k, 0); p.rot('jaw', -6 * k + 5 * tr * np.sin(t * 58)); lids(p, 22 * k, 26 * k); p.size('drip', .05)


f.clip('tell_whirl', .9, fn=lambda p, t, u: wind(p, key(t, (0, 0), (.14, -.10, 'ease'), (.60, 1, 'ease'), (.9, 1)), ramp(t, .58, .64) * ramp(t, .88, .78), t), events=[(.12, 'splash')], follow=SW[2:3])


def blade(p, k, yaw, u, sp=1., h=True):                                                                                                 # k = 0..1 spread. The face stays on you, everything above it turns
    p.turn('mop', rot((0, yaw, 0))); hair(p, 29 * k, 60 * k, 4 * k, -13 * k, long=1 + .22 * k) if h else None; [p.size('spray%d' % j, max(1., 100 * sp * (1 + .07 * np.sin(TAU * (2 * u + j * .25)))), max(1., 100 * sp), max(1., 100 * sp * (1 + .07 * np.sin(TAU * (2 * u + j * .25))))) for j in range(4)]
    p.rot('body', 8 * k + 6 * k * wave(u, 1), 0, 6 * k * wave(u, 1, .25)); p.rot('head', -4 * k - 5 * k * wave(u, 1), 0, -5 * k * wave(u, 1, .25)); p.squash('body', 1 + .05 * k); p.rot('jaw', 10 * k + 5 * k * wave(u, 4)); lids(p, 12 * k, 22 * k); p.rot('stick1', 7 * k, 0, 7 * k); p.size('drip', .05)
    for b, s in (('footL', -1), ('footR', 1)): p.move(b, x=s * .07 * k, y=.035 * k * max(0, s * wave(u, 1)), z=s * .07 * k * wave(u, 1, .25)); p.rot(b, 0, 0, s * 9 * k * max(0, s * wave(u, 1)))


f.clip('whirl', .45, loop=True, fn=lambda p, t, u: blade(p, 1., 360 * u, u), events=[(.01, 'splash')], follow=())


def do_whirl(p, t, u):                                                                                                            # one blow of it: unwinds in a single turn and swings out
    k = key(t, (0, 0), (.16, 1, 'out'), (.62, 1), (.88, 0, 'ease')); w = max(0., 1 - t / .10); yaw = key(t, (0, 0), (.10, 60, 'in'), (.60, 780, 'lin'), (.95, 1080, 'out'))
    if w > 0: wind(p, w, h=False)
    q = np.clip(k, 0, 1); blade(p, q, yaw, t / .45, ramp(t, .10, .18) * ramp(t, .74, .60), w <= 0)
    if w > 0: hair(p, 16 * w + 29 * (1 - w), 46 * w + 60 * (1 - w), 12 * w + 5 * (1 - w), 26 * w - 13 * (1 - w), long=1 + .08 * w + .22 * (1 - w))


f.clip('do_whirl', 1., fn=do_whirl, events=[(.16, 'strike'), (.18, 'splash')], follow=SW[2:3])

f.hit('head', 'sphere', .40, (0, .10, 0)); f.hit('body', 'sphere', .44, (0, .10, 0)); f.hit('mop', 'box', (2.2, .30, 2.2), (0, -.12, 0), 'armor', 'whirl'); f.hit('stick', 'capsule', (.06, .46), (0, .22, 0)); f.hit('footL', 'sphere', .21, (0, -.05, 0)); f.hit('footR', 'sphere', .21, (0, -.05, 0))
f.point('mouth', 'head', (0, .73, .32), model=True); f.point('mop', 'mop', (0, 0, 0))

if __name__ == '__main__': f.main()

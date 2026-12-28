"""THE OFF SWITCH, second body: the whole menu unfolded. A bar with five sockets for a foot, two shelves of switches for a belly, six panels for wings, a loading ring for a halo, and two cursor arrows for hands, held politely fingertip to fingertip.
Pink bare face = open, hit it now. The bones glow1..glow5 (the shine of a socket with a cable in it) are lit in EVERY clip: the brain hides them until the cable is in.
Every arm is four bones laid along points, each stretched to fit; an arm pose is (three points after the shoulder, where the arrow points, where its flat side looks), written for the right side (x > 0) and mirrored."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))                                                    # noqa: E401,E702
from _off import *                                                                                                                # noqa: F401,F403
from _f1b import short, curve, put

manyhits()
f = Foe('offopen', 'THE OFF SWITCH', 'Are you sure? Are you sure?', floor=FLOOR, size=20., radius=13., height=20., tex=2048, pen=.052, accent='#7dffcf', stats=dict(hp=9000, speed=0.), stride=0., aim='head', aimLimit=(22, 14), outline=4.6, pitch=5, ground=False)
HC = V3(0, 13.4, 2.8); C = HC + (0, 0, 1.09); SX = (8., 4., 0., -4., -8.); SY, SZ = 2.2, 3.70; SHY = V3(7.0, 6.3, 2.0); AL = 2.0; SG = dict(L=-1, R=1)
GF = 3.2; FAR = 1.6                                                                                                                         # knobs float this far off in the bind pose, or their shadow would stay on the rail when they slide
f.bone('root', None, (0, 0, 0)); f.bone('t1', 'root', (0, 4.9, 1.7)); f.bone('t2', 't1', (0, 7.7, 1.7)); f.bone('neck', 't2', (0, 8.9, 2.6)); f.bone('ring', 't2', (0, HC[1], 1.32)); f.bone('ring2', 'ring', (0, HC[1], 1.32)); f.bone('head', 't2', tuple(HC)); F = Face(f, C, 4 / 3., dens=1.25, lean=True)
for i, x in enumerate(SX): f.bone('glow%d' % (i + 1), 'root', (x, SY, SZ + GF))
for i, x in enumerate((4.3, 0., -4.3)): f.bone('tog%d' % (i + 1), 't1', (x - .85, 6.3, 3.36 + FAR))
f.bone('slider', 't2', (-2.6, 8.55, 3.2 + FAR)); f.bone('paper', 'head', (0, 9.85, 2.8))


def rpoly(P, r, n=4):
    """A polygon with round corners."""
    P = np.asarray(P, float); out = []
    for a, b, c in zip(np.roll(P, 1, 0), P, np.roll(P, -1, 0)):
        u, v = (a - b) / np.linalg.norm(a - b), (c - b) / np.linalg.norm(c - b); k = min(r, .45 * np.linalg.norm(a - b), .45 * np.linalg.norm(c - b)); q = np.linspace(0, 1, n)[:, None]; out.append((b + u * k) * (1 - q) ** 2 + b * 2 * q * (1 - q) + (b + v * k) * q ** 2)
    return np.concatenate(out)


def brick(w, h, d, r, b, at, n=5, steps=3):
    """A box with round corners (r) seen from the front and a rolled edge (b): full sizes."""
    from foekit_mesh import solid, Mesh
    O = rpoly([(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)], r, n); N = len(O); q = np.roll(O, -1, 0) - np.roll(O, 1, 0); nr = np.stack([q[:, 1], -q[:, 0]], 1); nr /= np.linalg.norm(nr, axis=1, keepdims=True); a = np.linspace(0, np.pi / 2, steps + 1); L = []
    for s in (-1, 1): [L.append(np.c_[O - nr * b * (1 - np.sin(x)), np.full(N, s * (d / 2 - b + b * np.cos(x)))]) for x in (a if s < 0 else a[::-1])]
    V = np.concatenate(L + [[[0, 0, -d / 2], [0, 0, d / 2]]]); j = np.arange(N); jn = (j + 1) % N; F_ = []
    for k in range(len(L) - 1): F_ += [np.stack([k * N + j, k * N + jn, (k + 1) * N + jn], 1), np.stack([k * N + j, (k + 1) * N + jn, (k + 1) * N + j], 1)]
    e = (len(L) - 1) * N; F_ += [np.stack([jn, j, np.full(N, len(V) - 2)], 1), np.stack([e + j, e + jn, np.full(N, len(V) - 1)], 1)]; return solid(Mesh(V, np.concatenate(F_), V[:, :2])).at(at)


# ---- the foot: a bar with five sockets, each a sleepy face in the color of its cable
f.add('base', brick(21.4, 4.95, 3.40, .95, .50, (0, 2.57, 1.70)), 'shell', 'root', contact=.4, dens=.8)
f.add('plinth', rounded((22.3, .75, 3.9), .25, at=(0, .38, 1.95)), 'lilac', 'root', line=1., contact=.4, dens=.6); f.add('gap', merge(rounded((13.2, 1.2, 2.5), .1, at=(0, 5.1, 1.7))), 'dark', 'root', line=.6, contact=0, dens=.3); f.add('gap2', rounded((9.2, 1.2, 2.3), .1, at=(0, 7.9, 1.7)), 'dark', 't1', line=.6, contact=0, dens=.3)
for i, x in enumerate(SX):
    Z_ = dict(axis=(0, 0, 1)); f.add('plate%d' % i, merge(plate(rpoly([(-1.72, -1.62), (1.72, -1.62), (1.72, 2.52), (-1.72, 2.52)], .6), .30, .07, at=(x, SY, 3.46)), closed([(.44, -.08), (.86, -.08), (.94, .06), (.90, .22), (.76, .30), (.56, .26), (.44, .14)], 16, at=(x, SY, SZ - .06), **Z_).zoned('lilac')), 'sock%d' % i, 'root', line=.9, contact=.5, dens=1.); f.add('hole%d' % i, turned([(0, -.02), (.50, -.02), (.50, .04), (.44, .07), (0, .05)], 14, at=(x, SY, SZ - .02), **Z_), 'void', 'root', line=.4, contact=0, dens=.5)
    e = [merge(globe((x + s * .56, SY + 1.18, SZ - .02), (.36, .40, .17), 10, 6).zoned('white'), globe((x + s * .52, SY + 1.15, SZ + .10), (.20, .24, .09), 8, 4).zoned('void')) for s in (-1, 1)]
    f.add('glow%d' % (i + 1), merge(ring((x, SY, SZ + .10), .74, .21, 14, 5, (90, 0, 0)), *e, *[horn(V3(x, SY, SZ - .02) + 1.02 * V3(np.sin(a), np.cos(a), 0), V3(x, SY, SZ + .10) + (1.72 if j % 2 else 1.46) * V3(np.sin(a), np.cos(a), 0), .24, n=4, rows=2, flat=.7) for j, a in enumerate(np.radians((72, 106, 143, 180, 217, 254, 288)))]), 'lit%d' % (i + 1), 'glow%d' % (i + 1), line=.7, contact=0, dens=.55); f.get('glow%d' % (i + 1)).mesh = f.get('glow%d' % (i + 1)).mesh.at((0, 0, GF))

# ---- the belly: a shelf with three switches, a shelf with a slider
f.add('shelf1', brick(14., 2.60, 3.04, .85, .42, (0, 6.40, 1.7)), 'shell', 't1', contact=.4, dens=.85); f.add('shelf2', brick(9.8, 1.94, 2.68, .70, .38, (0, 8.65, 1.7)), 'shell', 't2', contact=.4, dens=.85)
pill = lambda x, y, a, b, n=8: [(x + np.sign(c) * (a - b) + b * np.cos(t), y + b * np.sin(t)) for c, ts in ((1, np.linspace(-90, 90, n)), (-1, np.linspace(90, 270, n))) for t in np.radians(ts)]                    # noqa: E731
for i, x in enumerate((4.3, 0., -4.3)):
    f.add('track%d' % i, merge(plate(pill(x, 6.3, 1.72, .84), .22, .06, at=(0, 0, 3.24)), pipe([(q[0], q[1], 3.30) for q in pill(x, 6.3, 1.80, .92, 5)], .13, 5, 18, closed=True).zoned('lilac')), 'track', 't1', line=.8, contact=.3); f.add('tog%d' % (i + 1), turned([(0, 0), (.70, 0), (.74, .10), (.74, .34), (.62, .50), (.34, .54), (0, .46)], 14, at=(x - .85, 6.3, 3.32 + FAR), axis=(0, 0, 1)), 'shell', 'tog%d' % (i + 1), line=.9, contact=0)
f.add('rail', rounded((8.0, .34, .26), .08, at=(0, 8.55, 3.06)), 'dark', 't2', line=.7, contact=.3); f.add('slider', rounded((.95, 1.05, .56), .16, at=(-2.6, 8.55, 3.26 + FAR)), 'coral', 'slider', line=.9, contact=0)

# ---- the head on its bellows, a slot for paper in the chin
BW = [(.90 if i % 2 else 1.14, i / 10) for i in range(11)]; NL = 2.5; f.add('neck', turned([(0, 0)] + [(r, y * NL) for r, y in BW] + [(0, NL)], 11, at=(0, 8.9, 2.6), edge=50), 'hose', 'neck', line=.8, contact=0, dens=.45)
S = Sculpt(res=.08, zone='shell', bone='head'); S.add(box(tuple(HC), (3.97, 3.97, 1.12), .98)); S.cut(cyl((0, HC[1], C[2] + .07), 3.33, 1.2, .07, (90, 0, 0)), .08); f.sculpt('box', S, tris=1250, weights='head', contact=.4)
f.add('screws', merge(*[merge(turned([(0, 0), (.33, 0), (.33, .07), (.22, .15), (0, .16)], 10, at=(x, HC[1] + y, 3.78), axis=(np.sign(x) * .25, np.sign(y) * .25, 1)), rounded((.40, .08, .07), .02, deg=(0, 0, 38 * np.sign(x * y))).at(pos=(x + .04 * np.sign(x), HC[1] + y + .04 * np.sign(y), 3.94)).zoned('dark')) for x in (-3.17, 3.17) for y in (-3.17, 3.17)]), 'brass', 'head', line=.7, contact=.3)
f.add('slot', rounded((3.4, .22, .70), .08, at=(0, 9.48, 2.8)), 'dark', 'head', line=.7, contact=0); f.add('paper', sheet(lambda u, v: np.stack([(u - .5) * 2.7, 9.80 + 2.7 * v, 2.8 + .07 * np.sin(v * 6)], 1), 3, 7, .05, zones=('page', 'page')), 'page', 'paper', line=.7, contact=0, dens=.9)

# ---- halo: twelve pieces that chase each other, a smaller ring of eight hides behind the head
seg = lambda r0, r1, n, w, z, t: merge(*[rounded((w, r1 - r0, t), .10 if w > .8 else .08, at=(np.sin(a) * (r0 + r1) / 2, HC[1] + np.cos(a) * (r0 + r1) / 2, z), deg=(0, 0, -np.degrees(a)), taper=1.25) for a in np.arange(n) / n * TAU])                            # noqa: E731
f.add('ring', seg(5.05, 6.60, 12, 1.35, 1.32, .42), 'seg', 'ring', line=.9, contact=0, dens=.6); f.add('ring2', seg(2.35, 3.75, 8, 1.05, 1.32, .36), 'seg', 'ring2', line=.9, contact=0, dens=.6)

# ---- wings: six panels in a fan
WP = V3(4.3, 9.9, 0); WA = (50., 21., -7.); WZ = (.42, .66, .90); KIND = dict(L=('clock', 'quiet', 'moon'), R=('bell', 'sun', 'lock')); WING = {}
for k, g in SG.items():
    for i, (a, z) in enumerate(zip(WA, WZ)):
        o = (V3(g * WP[0], WP[1], z)); deg = 90 - g * (90 - a); d = V3(np.cos(np.radians(deg)), np.sin(np.radians(deg)), 0); b = 'wing%s%d' % (k, i); f.bone(b, 't2', tuple(o), axis=tuple(d)); f.add(b, merge(plate(rpoly([(1.2, -.85), (9.3, -1.95), (9.3, 1.95), (1.2, .85)], .75), .20, .06), plate(rpoly([(1.9, -.55), (8.85, -1.50), (8.85, 1.50), (1.9, .55)], .5), .05, .015, at=(0, 0, .115)).zoned('ink')).at(tuple(o), (0, 0, deg)), 'shell', b, line=.9, contact=.2, dens=.7); WING[b] = (o, d, KIND[k][i])

# ---- arms: a ribbed hose, a cuff, a cursor arrow
ARM = {k: ['arm%s%d' % (k, i) for i in range(4)] for k in 'LR'}; AR = [(5.4, 0), (.85, 2.25), (1.45, .74), (.10, .74), (.10, -.74), (1.45, -.74), (.85, -2.25)]
for k, g in SG.items():
    for i, b in enumerate(ARM[k]): f.bone(b, 'root', (g * (SHY[0] + AL * i), SHY[1], SHY[2]), axis=(g, 0, 0))
    w = SHY + (4 * AL, 0, 0); w[0] *= g; f.bone('hand' + k, 'root', tuple(w), axis=(g, 0, 0)); nr = 31; f.add('arm' + k, pipe([(g * (SHY[0] - .5), SHY[1], SHY[2]), w], [.60 if j % 2 else .44 for j in range(nr)], 7, nr, smooth=False), 'hose', Chain(ARM[k], tuple(w), .9), line=.9, contact=0, dens=.45)
    f.add('shoulder' + k, globe((g * 7.0, SHY[1], SHY[2]), (.62, .95, .95), 14, 8), 'lilac', 't1', line=.9, contact=.4, dens=.6); f.add('hand' + k, merge(plate(rpoly(AR, .42, 3), .84, .11).at((0, 0, 0), (0, 0, 0 if g > 0 else 180)).at(tuple(w)), turned([(0, -.38), (.84, -.38), (.98, -.18), (.98, .20), (.84, .40), (0, .40)], 14, at=tuple(w), axis=(g, 0, 0)).zoned('lilac')), 'arrow', 'hand' + k, line=1.2, contact=.3, dens=1.1)

f.coat('shell', CREAM, shade='#a878b8', hi='#ffffff', shine=.3, dots=.6, **N0); f.coat('dark', '#33207a', shade='#150c44', hi='#9a88f0', shine=.3, ao=.2, **N0); f.coat('brass', '#ffb62e', shade='#a0402a', hi='#fff0b0', shine=.7, **N0); f.coat('coral', CORAL, shade='#a0284a', hi='#ffe0c0', shine=.4, ao=0, **N0); f.coat('page', '#f4fbff', shade='#9aa8e0', hi='#ffffff', light=0, ao=0, crease=0, dots=.2, **N0)
f.coat('hose', '#8f7cf0', shade='#2c1a86', hi='#e8e0ff', shine=.4, ao=.2, **N0); f.coat('arrow', '#ffffff', shade='#a8a0f0', hi='#ffffff', shine=.3, ao=.1, dots=.5, line=1., glow=.35, **N0); f.coat('void', '#140a3c', shade='#0a0524', light=0, ao=0, crease=0, dots=0, **N0); f.coat('white', '#ffffff', shade='#ffffff', glow=.9, light=0, ao=0, crease=0, dots=0, solid=0, **N0)
f.coat('ink', NAVY, shade='#0a0c34', hi='#5a6ae0', glow=.45, light=0, ao=0, crease=0, dots=.2, solid=0, **N0); f.coat('seg', LILAC, shade='#3a2aa0', hi='#ffffff', glow=.7, light=.2, ao=0, crease=0, dots=.2, solid=0, **N0); f.coat('track', MINT, shade='#1c8a7a', hi='#ffffff', glow=.45, light=.2, ao=0, crease=0, dots=.2, **N0)
for i, c in enumerate(SOCK): f.coat('sock%d' % i, c, shade=mix(rgb(c), rgb('#200a5a'), .62), hi='#ffffff', shine=.35, dots=.5, **N0); f.coat('lit%d' % (i + 1), mix(rgb(c), rgb('#ffffff'), .30), shade=rgb(c), hi='#ffffff', glow=1., light=0, ao=0, crease=0, dots=0, solid=0, line=0, **N0)
SIGN = ([[(-.075, -.03), (-.045, .03), (-.015, -.03), (.015, .03), (.045, -.03), (.075, .03)]], [[(-.05 + .045 * i + .022 * np.cos(a), .05 * np.sin(a)) for a in np.linspace(-1.2, 1.2, 7)] for i in range(3)], [[(.02, .06), (.02, -.02), (0, -.05), (-.035, -.05), (-.055, -.02), (-.05, .01)]], [[(.02, .06), (-.03, .0), (.025, .0), (-.02, -.06)]], [[(-.05, -.05), (-.05, .05)], [(0, -.05), (0, .02)], [(.05, -.05), (.05, .05)]])   # the same five signs as on the cables


@f.under
def pattern(t):
    P = t.P; m = t.at('shell'); r = np.hypot(P[:, 0], P[:, 1] - HC[1]); t.fill(m * (np.abs(r - 4.02) < .07) * (P[:, 2] > 3.5), '#ffc08a'); b = m * (P[:, 1] < 4.9) * (P[:, 2] > 2.9); t.fill(b * (np.abs(np.mod(P[:, 0] + 2, 4) - 2) > 1.86) * (np.abs(P[:, 1] - 2.6) < 1.7), '#e8c8d8')
    s1 = m * (P[:, 2] > 2.95); t.fill(s1 * t.line(np.abs(P[:, 1] - 6.3) - 1.12, .05) * (np.abs(P[:, 0]) < 6.3) * (P[:, 1] > 5.1) * (P[:, 1] < 7.6), '#ffc08a')


@f.over
def drawings(t):
    F.paint(t); P = t.P; vx = -P[:, 0]                                                                                             # vx grows to the right for the one who looks at him
    for b, (o, d, kind) in WING.items():
        q = P - o; u = q @ d; v = q @ V3(-d[1], d[0], 0); m = t.at('ink') * (np.abs(P[:, 2] - o[2] - .125) < .06) * (u > 1.5) * (np.sign(P[:, 0]) == np.sign(o[0])); t.fill(m, NAVY); t.fill(m * (np.hypot(np.mod(u, .4) - .2, np.mod(v, .4) - .2) < .06), '#262c78'); c = o + d * 7.0; t.fill(m * t.edge(icon(kind, (vx + c[0]) / 1.22, (P[:, 1] - c[1]) / 1.22) * 1.22), MINT)
        for j in range(5): w = .26 + .11 * j; t.fill(m * (rect(u, v, 2.6 + .62 * j, 0, .15, w) < 0), '#4a56c8')
    m = t.at('seg'); a = np.mod(np.arctan2(P[:, 0], P[:, 1] - HC[1]) / TAU, 1); r = np.hypot(P[:, 0], P[:, 1] - HC[1])
    for lo, hi, n in ((4.6, 9, 12), (0, 4.6, 8)):
        k = np.mod(np.round(a * n), n) / (n - 1.); w = m * (r > lo) * (r <= hi)
        for c0, c1, x0, x1 in (('#3a2c9c', '#8f7cf0', 0, .55), ('#8f7cf0', MINT, .55, 1.)): z = w * (k >= x0 - 1e-6) * (k <= x1 + 1e-6); q = np.clip((k - x0) / (x1 - x0), 0, 1)[:, None]; t.rgb += ((rgb(c0) * (1 - q) + rgb(c1) * q) - t.rgb) * (z)[:, None]
    for i, x in enumerate(SX):
        m = t.at('sock%d' % i) * (P[:, 2] > 3.5); X, Y = vx + x, P[:, 1]; dk = mix(rgb(SOCK[i]), rgb('#140440'), .72); t.fill(m * t.line(np.abs(np.hypot((np.abs(X) - .56) / 1.0, (Y - 3.52) / .75) - .34) + 9 * (Y > 3.48), .08), dk); t.fill(m * t.line(rect(X, Y, 0, 2.65, 1.48, 1.83), .035), '#ffffff')
        d = np.full(len(P), 9.)
        for L in SIGN[i]:
            for q, w in zip(L[:-1], L[1:]): q, w = V3(*q) * V3(6.8, 5.2), V3(*w) * V3(6.8, 5.2); e = w - q; u, v = X, Y - 4.08; h = np.clip(((u - q[0]) * e[0] + (v - q[1]) * e[1]) / max(e @ e, 1e-9), 0, 1); d = np.minimum(d, np.hypot(u - q[0] - h * e[0], v - q[1] - h * e[1]))
        t.fill(m * t.edge(d - .09), '#fff2d0')
    m = t.at('track')
    for x in (4.3, 0., -4.3): X, Y = vx + x, P[:, 1] - 6.3; w = m * (np.abs(X) < 1.9); t.fill(w * (X > 0), CORAL); t.fill(w * (X <= 0), MINT); t.fill(w * (rect(X, Y, -.85, 0, .10, .38) < 0), '#0c5a5a'); t.fill(w * t.line(np.hypot(X - .85, Y) - .30, .09), '#7a1238')
    m = t.at('shell') * (P[:, 2] > 2.75) * (np.abs(P[:, 1] - 8.65) < .95); [t.fill(m * (rect(vx, P[:, 1], -4.3 + .62 * j, 9.17, .19, .05 + .012 * j) < 0), mix(rgb(MINT), rgb('#2a1a8a'), .55)) for j in range(15)]
    m = t.at('lilac') * (P[:, 1] < .76) * (P[:, 2] > 3.6); [t.fill(m * t.line(P[:, 1] - .38 - o - .035 * np.sin(vx * 9 + o * 40), .028) * (np.mod(vx * .5 + o * 3, 1) < .86) * (np.abs(vx) < 10.4), '#3a2a9a') for o in (-.13, .13)]                                                    # the terms, very small
    m = t.at('page'); x, y = vx, P[:, 1]; [(t.fill(m * t.line(rect(x, y, .88, c, .19, .19), .045), '#3a4ac8'), t.fill(m * t.line(y - c - .045 * np.sin(x * 11), .045) * (np.abs(x + .28) < .74), '#3a4ac8')) for c in (10.25, 10.85, 11.45)]; t.fill(m * (rect(x, y, -.60, 12.05, .48, .16) < 0), CORAL)


# ---- arm poses: points after the shoulder, direction of the arrow, side its flat front looks to
A_ = lambda e, h, w, d, n=(0, 0, 1): np.array([e, h, w, d, n], float)                                                             # noqa: E731
STEEP = A_((10.9, 6.5, 3.8), (9.7, 5.9, 6.2), (4.0, 5.3, 6.0), (-.52, .85, 0), (.15, .1, 1)); OPENP = A_((11.0, 6.0, 4.2), (13.4, 5.2, 6.4), (13.6, 7.2, 8.0), (.30, .95, .1)); BACK = A_((11.8, 7.8, 3.2), (12.6, 10.0, 4.6), (9.8, 12.0, 5.4), (-.12, .93, .34), (.05, -.34, .94)); COCK = A_((12.4, 8.6, 1.6), (13.4, 11.6, 1.8), (10.4, 13.6, 3.4), (-.26, .30, .92), (.0, -.92, .30))
POKE = A_((7.2, 5.0, 8.4), (5.0, 2.9, 14.2), (3.0, 1.9, 18.8), (0, -.05, 1), (.45, .9, 0)); POKEUP = A_((7.6, 7.2, 8.0), (5.6, 8.4, 14.0), (3.4, 9.4, 18.5), (0, .22, .97), (.45, .9, -.2)); WIDE = A_((12.0, 8.4, 3.0), (17.0, 10.4, 6.5), (18.4, 10.8, 11.6), (.10, .42, .90), (-1, 0, 0)); CLAP = A_((9.6, 7.0, 8.0), (6.6, 7.2, 14.4), (.55, 6.9, 18.7), (0, .46, .89), (-1, 0, 0))
SHH = A_((10.4, 5.4, 5.0), (7.0, 5.6, 8.6), (.9, 6.9, 6.9), (-.16, .98, -.10)); EAR = A_((10.6, 6.6, 3.2), (10.2, 8.8, 4.0), (5.9, 10.4, 3.6), (-.18, .98, .05), (1, 0, .25)); LIMP = A_((9.8, 3.6, 5.6), (12.2, 1.4, 8.6), (11.4, 1.0, 11.6), (-.15, -.06, 1), (0, 1, .1)); CHEEK = A_((10.6, 6.4, 5.0), (9.4, 7.2, 8.0), (5.0, 8.0, 7.2), (-.30, .95, -.12), (.35, .1, 1)); HANDSUP = A_((11.4, 7.2, 3.4), (12.4, 9.8, 5.0), (10.0, 12.0, 6.6), (.12, .99, .1)); TOYOU = A_((10.8, 5.6, 5.0), (9.8, 5.8, 9.4), (6.0, 7.6, 11.4), (-.10, .97, .22))


def arm(p, k, a, grow=1.):
    """Lays one arm: a = pose (points, arrow, flat side), grow 0..1 pulls it into the shoulder."""
    g = SG[k]; m = V3(g, 1, 1); S = p.where('t1', SHY * m); Q = curve([S, a[0] * m, a[1] * m, a[2] * m], 5); Q = S + (Q - S) * grow; d0 = V3(g, 0, 0); R = np.eye(3)
    for i, b in enumerate(ARM[k]): v = Q[i + 1] - Q[i]; n = max(np.linalg.norm(v), 1e-3); R = short(R @ d0, v) @ R; p.move(b, *(Q[i] - p.sk.pos(b))); p.turn(b, R); p.size(b, max(grow, .02) ** .5, n / AL, max(grow, .02) ** .5)
    d = a[3] * m; d = d / np.linalg.norm(d); n = a[4] * m; n = n - d * (n @ d); n = n / np.linalg.norm(n); n0 = V3(0, 0, 1); b = 'hand' + k; p.move(b, *(Q[4] - p.sk.pos(b))); p.turn(b, np.stack([d, n, np.cross(n, d)], 1) @ np.stack([d0, n0, np.cross(n0, d0)], 1).T); p.size(b, max(grow, .001)); return p


def off(a, x=0., y=0., z=0., d=(0, 0, 0)): b = a.copy(); b[1] += np.array([x, y, z]) * .5; b[2] += (x, y, z); b[3] = b[3] / np.linalg.norm(b[3]) + d; return b      # noqa: E302   a little to the side of a pose
def mx(a, b, k): return a + (b - a) * k                                                                                             # noqa: E302


def pose(p, x=0., y=0., z=0., yaw=0., nod=0., tilt=0., lean=0., sway=0., up=0., wing=0., flap=0., wq=1., halo=0., hs=1., shield=0., tog=(0, 0, 0), slide=0., paper=0., q=1., bez=1., big=1., L=STEEP, R=STEEP, gl=None, gk=1., gone=1., **k):
    """x y z = head away from its place; lean + = forward, sway + = to its left; wing + = the fan rises (degrees), flap + = tips come forward; halo = angle of the ring, shield 0..1 = the rings come in front of the face; tog 0 on .. 1 off; gone 1..0 pulls the arms in."""
    p.move('t1', y=.35 * up); p.rot('t1', lean, 0, sway); p.move('t2', y=.45 * up); p.rot('t2', lean * .5, 0, sway * .6); p.move('head', x, y, z); p.rot('head', nod - lean * 1.2, yaw, tilt - sway * 1.2); p.size('head', big * q ** -.5, big * q, big); F.mood(p, **k); p.size('bezel', bez, bez, 1 + (bez - 1) * .4)
    a = p.where('t2', (0, 8.9, 2.6)); b = p.where('head', (0, 11.4, 2.75)); p.face('neck', short((0, 1, 0), b - a)); p.size('neck', 1, np.linalg.norm(b - a) / NL, 1)
    s = shield; a = np.radians(halo); e = np.radians(15 * s); p.turn('ring', np.array([[1, 0, 0], [0, np.cos(e), -np.sin(e)], [0, np.sin(e), np.cos(e)]]) @ np.array([[np.cos(a), np.sin(a), 0], [-np.sin(a), np.cos(a), 0], [0, 0, 1]])); p.rot('ring2', 0, 0, 2.5 * halo); p.size('ring', hs * (1 - .10 * s)); p.move('ring', y=-1.0 * s, z=4.9 * s); p.move('ring2', z=.9 * s)
    for g, s_ in SG.items():
        for i in range(3): p.rot('wing%s%d' % (g, i), 0, -s_ * flap * (1 - .15 * i), s_ * wing * (1.15, 1., .85)[i]); p.size('wing%s%d' % (g, i), 1, wq, 1)
    [p.move('tog%d' % (i + 1), x=1.70 * v, z=-FAR) for i, v in enumerate(tog)]; p.move('slider', x=5.2 * slide, z=-FAR); p.move('paper', y=-3.05 * paper); p.size('paper', 1, 1 if paper > .02 else .5, 1); arm(p, 'L', L, gone); arm(p, 'R', R, gone); [(p.move('glow%d' % (i + 1), z=-GF), p.size('glow%d' % (i + 1), gk if gl is None or i != gl[0] else gl[1])) for i in range(5)]; return p


BL = lambda u, *c: sum(bump(u, q, q + .04) for q in c)                                                                              # noqa: E731   blinks
tick = lambda u, n=12: (np.floor(u * n) + ss(.55, 1, np.mod(u * n, 1))) * 360 / n                                                   # noqa: E731   the ring goes piece by piece


def tap(a, k): return off(a, 0, -.35 * k, 0, (.16 * k, 0, 0))                                                                       # fingertips part and meet


def idle(p, t, u): s = wave(u, 2); b = .10 * wave(u, 2, .1); pose(p, x=.25 * wave(u), y=.12 * s, yaw=6 * wave(u, 1, .05), tilt=1.5 * wave(u, 1, .3), up=.3 + .3 * s, wing=2.5 * wave(u, 2, -.1), flap=7 + 5 * wave(u, 2, -.2), halo=tick(u), slide=.35 + .25 * wave(u, 1, .4), look=(1.1 * np.sign(wave(u)) * abs(wave(u)) ** .4, .3), blink=BL(u, .22, .72, .78), lamp=.12, L=tap(off(STEEP, 0, b), 1.2 * bump(u, .40, .50) + 1.2 * bump(u, .52, .62)), R=tap(off(STEEP, 0, b), 1.2 * bump(u, .40, .50) + 1.2 * bump(u, .52, .62)))      # noqa: E302,E702


for n in ('idle', 'move'): f.clip(n, 4.8, loop=True, fn=idle)


def talk(p, t, u):
    b = abs(wave(u, 5)) * (1 - .8 * bump(u, .42, .56)) * (1 - .8 * bump(u, .90, 1.0)); w = wave(u); pose(p, x=.3 * w, y=.12 * wave(u, 2), z=.8, yaw=7 * w, nod=3 + 2 * wave(u, 2, .2), tilt=4 * wave(u, 1, .3), up=.3, wing=2 * wave(u, 2), flap=8 + 3 * wave(u, 2, .2), halo=14 * w, slide=.35, look=(.7 * w, .1), blink=BL(u, .47, .93), lamp=.12, beat=2.2 * b - .6, mouth=(0, .4 * b), grin=1.02 - .06 * b, L=off(OPENP, -2.0, .8 * wave(u, 1, .1), 0, (.18 * w, 0, 0)), R=off(OPENP, -2.0, .8 * wave(u, 1, .45), 0, (.18 * wave(u, 1, .35), 0, 0))); p.rot('mouth', 9 * wave(u, 5))


f.clip('talk', 1.6, loop=True, fn=talk)
f.clip('happy', 2.0, loop=True, fn=lambda p, t, u: pose(p, y=.35 * abs(wave(u, 2)), z=.6, tilt=8 * wave(u), yaw=5 * wave(u, 1, .25), sway=2.5 * wave(u), up=.4 + .5 * wave(u, 4), wing=7 + 6 * wave(u, 4), flap=10, halo=30 * wave(u), slide=.5 + .4 * wave(u), q=1 + .02 * wave(u, 4), open=0, happy=1, wide=1.08, lamp=.12, grin=1.10 + .03 * wave(u, 4), L=off(CHEEK, .6, .5 * wave(u, 4), 0, (.12 * wave(u, 2), 0, 0)), R=off(CHEEK, .6, .5 * wave(u, 4), 0, (.12 * wave(u, 2), 0, 0))))
f.clip('think', 2.0, loop=True, fn=lambda p, t, u: pose(p, z=2.2, y=-.5 + .1 * wave(u, 2), tilt=-10 + 2.5 * wave(u), nod=5 + 1.5 * wave(u, 1, .3), yaw=6 * wave(u, 1, .1), up=.2, wing=-4 + 2 * wave(u, 2), flap=16, halo=360 * u, slide=.5 + .5 * wave(u), open=0, load=1, wide=1.1, turn=2 * u, bare=1, lamp=.12, grin=.72, mouth=(.8 * wave(u), 0), L=LIMP * V3(1, 1, 1) + np.array([[0, 1, 0], [0, 1.6, -1], [0, 2.4, -2], [0, 0, 0], [0, 0, 0]]), R=off(CHEEK, .4 * wave(u, 2) + .6, -2.4, 0, (.22 * wave(u, 4), 0, 0))))


def sorry(p, u): pose(p, z=1.4, y=-.5, nod=9 + 2 * wave(u, 1, .2), yaw=8 * wave(u, 2) * (1 - bump(u, .55, 1.0)), tilt=5 * wave(u, 1, .1), lean=3, wing=-9 + 1.5 * wave(u, 2), flap=14, halo=12 * wave(u), slide=.2, look=(0, -.9 + 1.6 * bump(u, .55, .95)), blink=BL(u, .30, .52) + .10, wide=1.14, lamp=.05, grin=.56, mouth=(0, -.8), lid=.62, brow=24, L=off(STEEP, -.9, .5 + .25 * wave(u, 2), .8, (.42, 0, 0)), R=off(STEEP, -.9, .5 + .25 * wave(u, 2), .8, (.42, 0, 0)))      # noqa: E302


f.clip('sorry', 2.4, loop=True, fn=lambda p, t, u: sorry(p, u))


# ---- the blows
def tellpoke(k, up=0.):                                                                                                            # the arrow goes back beside the head, wobbles, the eyes go to the target; the other hand holds itself politely
    def fn(p, t, u):
        g = SG[k]; a = key(t, (0, 0), (.38, 1, 'back'), (.8, 1)); c = key(t, (0, 0), (.45, 0), (.72, 1, 'ease'), (.8, 1)); w = .10 * tremor(t, .30, .95, 9); A = mx(mx(STEEP, BACK, a), COCK, c); A = off(A, 0, .5 * w, 0, (w, w, 0)); B = off(STEEP, .6 * a, -.3 * a); pose(p, x=g * .4 * a, z=.5 * a - .5 * c, yaw=-g * 7 * a, nod=3 * a - 5 * up * a, tilt=-g * 4 * a, sway=-g * 2 * a - g * c, wing=5 * a, flap=8 + 10 * a, halo=30 * a, slide=.35 + .4 * a, look=(-g * .5 * a, (.9 if up else -.5) * a), lid=.55 * a, brow=-9 * a, uneven=-g * .22 * a, lamp=.12, grin=1 + .04 * a, L=A if k == 'L' else B, R=A if k == 'R' else B)
    return fn


def poke(k, T=POKE, up=0.):
    def fn(p, t, u):
        g = SG[k]; a = key(t, (0, 0), (.07, -.06, 'out'), (.22, 1.0, 'in'), (.34, .965, 'out'), (.42, 1.0), (.52, 1.), (.88, 0, 'ease'), (1., 0)); hot = t < .52; A = mx(COCK, T, a) if hot else mx(STEEP, T, a); A = off(A, 0, .25 * np.sin(t * 60) * np.exp(-14 * max(t - .22, 0)) * (t > .22)); B = off(STEEP, .6 * max(a, 0), -.3 * max(a, 0)); a = max(a, 0)
        pose(p, x=-g * .8 * a + g * .4 * (1 - a) * hot, z=2.0 * a, y=-.4 * a, yaw=g * 9 * a, nod=(8 - 11 * up) * a, tilt=g * 5 * a, sway=g * 3.5 * a - g * 3 * (1 - a) * hot, lean=2 * a, wing=5 - 13 * a if hot else -8 * a, flap=18 - 6 * a if hot else 8 + 4 * a, halo=30 + 60 * ss(.1, .3, t) if hot else 90 * a, slide=.75 if hot else .35 + .4 * a, look=(0, (.9 if up else -.5)), lid=.55 * a, brow=-12 * a, wide=1 + .08 * a, lamp=.12, grin=1 + .10 * bump(t, .18, .5), L=A if k == 'L' else B, R=A if k == 'R' else B)
    return fn


for k in 'LR': f.clip('tellpoke' + k, .8, fn=tellpoke(k)); f.clip('poke' + k, 1.0, fn=poke(k), events=dict(strike=.22)); f.clip('tellpokeup' + k, .8, fn=tellpoke(k, 1.)); f.clip('pokeup' + k, 1.0, fn=poke(k, POKEUP, 1.), events=dict(strike=.22))


def floor_(a, y=1.2, r=20.7, k=1.):
    """Left arm along the floor at angle a (degrees, 0 = straight ahead, - = its left); given for the mirrored side."""
    a = np.radians(a); T = V3(-np.sin(a) * r, y, np.cos(a) * r); S = V3(SHY[0], 0, SHY[2]); q = [S + (T - S) * w for w in (.30, .62)]; q[0][1] = 2.7 + 1.0 * (1 - k); q[1][1] = y + .15; return np.array([q[0], q[1], T, (-np.sin(a), 0, np.cos(a)), (0, 1, 0)])


SW0 = floor_(-78, 1.6, 16.6, .4)
f.clip('tellsweep', 1.0, fn=lambda p, t, u: (lambda a, c: pose(p, x=-.9 * a, z=.6 * a, y=-.2 * a, yaw=22 * a, nod=9 * a, tilt=6 * a, sway=4 * a, wing=4 * a, flap=8 + 6 * a, halo=-30 * a, slide=.35 - .35 * a, look=(-.9 * a, -.8 * a), lid=.5 * a, brow=-8 * a, lamp=.12, grin=1 + .04 * a, L=off(mx(mx(STEEP, WIDE, min(2 * a, 1) if a < .5 else 1), SW0, max(2 * a - 1, 0)), 0, .14 * tremor(t, .5, 1.15, 9), -1.2 * c), R=off(STEEP, .5 * a, .6 * a)))(key(t, (0, 0), (.62, 1, 'ease'), (1., 1)), ss(.70, .98, t)))


def sweep(p, t, u):
    a = key(t, (0, -78), (.12, -82, 'out'), (.88, 64, 'ease'), (1.0, 67, 'out'), (1.6, 67)); b = ss(1.0, 1.52, t); r = key(t, (0, 16.0), (.22, 20.7, 'out'), (1.6, 20.7)); o = 1 - b; k = np.sin(np.radians(a)); A = floor_(a, 1.2 + .4 * (1 - ss(0, .2, t)), r, .4 + .6 * ss(0, .2, t)); pose(p, x=(.9 * k) * o, z=1.6 * o, y=-.5 * o, yaw=-30 * k * o, nod=11 * o, tilt=-7 * k * o, sway=-4.5 * k * o, lean=1.5 * o, wing=(4 - 10 * bump(t, .1, 1.0)) * o, flap=8 + 6 * o, halo=(-30 + 150 * ss(.1, .9, t)) if o > .5 else 120 * o, slide=.35 * b + ss(.1, .9, t) * o, look=(.9 * k * o, -.8 * o), lid=.5 * o, brow=-10 * o, wide=1 + .06 * o, lamp=.12, grin=1 + .06 * o, L=mx(A, off(OPENP, 0, 2 * bump(b, 0, 1)), min(2 * b, 1)) if b < .5 else mx(OPENP, STEEP, 2 * b - 1), R=off(STEEP, .5 * o, .6 * o))


f.clip('sweep', 1.6, fn=sweep, events=dict(strike=.50))
f.clip('tellclap', .9, fn=lambda p, t, u: (lambda a, c: pose(p, z=-.3 * a, y=.5 * a, nod=-5 * a, up=.3 + .7 * a, wing=10 * a, flap=8 - 6 * a, halo=30 * a, slide=.35 + .4 * a, look=(0, .3 * a), wide=1 + .10 * a, lid=.35 * a, brow=-12 * a, lamp=.12, grin=1 + .08 * a, L=off(mx(STEEP, WIDE, a), .8 * c, .22 * tremor(t, .4, 1.05, 9), -1.0 * c), R=off(mx(STEEP, WIDE, a), .8 * c, .22 * tremor(t, .4, 1.05, 9), -1.0 * c)))(key(t, (0, 0), (.50, 1, 'back'), (.9, 1)), ss(.6, .88, t)))


def clap(p, t, u):
    a = key(t, (0, -.06), (.08, -.12, 'out'), (.30, 1.0, 'in'), (.40, .93, 'out'), (.50, 1), (.66, 1), (1.18, 0), (1.3, 0)); hot = t < .66; k = max(a, 0); base = WIDE if hot else STEEP; A = off(mx(base, CLAP, a), .8 * max(1 - 4 * t, 0) * hot + .5 * bump(t, .30, .48), 0, -1.0 * max(1 - 4 * t, 0) * hot)
    pose(p, z=2.2 * k - .3 * (1 - k) * hot, y=(-.3 * k + .5 * (1 - k)) if hot else -.3 * k, nod=(8 * k - 5 * (1 - k)) if hot else 8 * k, lean=3.5 * k, up=1 - .7 * k if hot else .3, wing=(10 - 22 * k) if hot else -12 * k, flap=2 + 22 * k if hot else 8 + 16 * k, halo=30 + 60 * k if hot else 90 * k, slide=.75 if hot else .35 + .4 * k, q=1 - .05 * bump(t, .28, .44), bez=1 + .06 * bump(t, .28, .5), wide=1.1, lid=.35 * k, brow=-12 * k, blink=.9 * bump(t, .27, .40), lamp=.12, grin=1.08, L=A, R=A)


f.clip('clap', 1.3, fn=clap, events=dict(strike=.30, shock=.32))

# ---- three forms out of the chin
f.clip('tellform', .8, fn=lambda p, t, u: (lambda a: pose(p, z=1.0 * a, y=.4 * a, nod=-6 * a, tilt=2 * tremor(t, .15, .7, 8), up=.3 * a, wing=4 * a, flap=8, halo=30 * a, slide=.35, open=1 - ss(.30, .38, t), happy=ss(.30, .38, t), wide=1.06, paper=key(t, (0, 0), (.16, 0), (.30, .35), (.36, .35), (.50, .70), (.56, .70), (.70, 1.0), (.8, 1)), lamp=.12, grin=1.05, L=mx(STEEP, off(OPENP, -1.5), a), R=mx(STEEP, off(OPENP, -1.5), a)))(ss(0, .4, t)), events=dict(clack=.30))


def form(p, t, u):
    F3 = (.25, .50, .75); n = sum(t >= q - 1e-6 for q in F3); k = sum(bump(t, q - .12, q + .16) for q in F3); b = ss(.85, 1.15, t); o = 1 - b; pp = 1.0 if t < .25 else 0. if n == 3 else ss(F3[n - 1] + .06, F3[n] - .06, t); y = (0, 11, -11, 0)[min(n, 3)]; pose(p, z=(1.0 + 1.6 * k) * o, y=.4 * o, yaw=(y + 0) * bump(t, .20, .85) ** .5, nod=(-6 + 18 * k) * o, up=.3, wing=(4 - 9 * k) * o, flap=8 + 8 * k, halo=30 * n + 0 if o > .5 else 90 * o, slide=.35, open=ss(.92, 1.0, t), happy=1 - ss(.92, 1.0, t), wide=1.06, paper=pp, lamp=.12, grin=1.05 + .06 * k, L=mx(STEEP, off(OPENP, -1.5 - .8 * k, .6 * k), o), R=mx(STEEP, off(OPENP, -1.5 - .8 * k, .6 * k), o))


f.clip('form', 1.2, fn=form, events=[(.25, 'fire'), (.50, 'fire'), (.75, 'fire')])


# ---- the dark beam: the head comes far out, looks stern, turns
def beampose(p, a, yaw, u=0.): pose(p, z=5.2 * a, y=-2.2 * a, yaw=yaw, nod=11 * a, tilt=-.05 * yaw, lean=2.5 * a, up=.3, wing=8 * a, flap=8 + 14 * a, halo=360 * u, slide=.35 - .35 * a, tog=(a, a, a), wide=1 + .14 * a, thin=.2 * a, lid=.95 * a, brow=-15 * a, lamp=.12, grin=1 - .12 * a, bez=1 + .06 * a + .02 * wave(u, 6) * a, L=mx(STEEP, off(OPENP, 0, .3 * wave(u, 2)), a), R=mx(STEEP, off(OPENP, 0, .3 * wave(u, 2)), a))      # noqa: E302


f.clip('tellbeam', .9, fn=lambda p, t, u: beampose(p, key(t, (0, 0), (.12, -.06, 'out'), (.45, 1.04, 'back'), (.9, 1)), -56 * key(t, (0, 0), (.35, 0), (.85, 1, 'ease'), (.9, 1)))); f.clip('beam', 2.4, loop=True, fn=lambda p, t, u: beampose(p, 1., -56 * np.cos(TAU * u), u)); f.clip('beamoff', .5, fn=lambda p, t, u: beampose(p, 1 - ss(.05, .46, t), -56 * (1 - ss(0, .42, t))))

# ---- the ring in front: loading, please wait; then it breaks and the face is bare
f.clip('shield', 1.2, loop=True, fn=lambda p, t, u: pose(p, z=-.3, y=.1 * wave(u), nod=2, up=.2, wing=-16 + 2 * wave(u, 2), flap=26, halo=360 * u, hs=1 + .02 * wave(u, 2), shield=1., slide=.5 + .5 * wave(u), thin=.1, lid=.55, brow=-3, look=(.8 * wave(u), 0), lamp=.12, grin=1.04, L=off(STEEP, 0, .3 + .1 * wave(u, 2)), R=off(STEEP, 0, .3 + .1 * wave(u, 2))))


def openpose(p, u, a=1., j=0.): s = wave(u, 2); pose(p, z=5.4 * a, y=(-4.6 + .22 * s) * a, nod=(-6 + 3 * s) * a, tilt=(9 * wave(u) + j) * a, yaw=5 * wave(u, 1, .2) * a, lean=7 * a, sway=2 * wave(u) * a, wing=(-24 + 2 * s) * a, flap=14 * a + 8 * (1 - a), halo=(8 * wave(u, 1, .2) - 24) * a, hs=1 - .06 * a, slide=.5 + .5 * wave(u, 2) * a, tog=(a, .5 * a + .5 * wave(u, 1) * a, a), look=(1.6 * np.sin(TAU * u) * a, 1.3 * np.cos(TAU * u) * a), wide=1 + .10 * a, lid=.70 * a, uneven=.45 * wave(u, 2) * a, brow=14 * a, bare=a, flip=(.5 + .25 * s) * a, lamp=(.5 + .3 * s) * a + .12 * (1 - a), grin=1 - .1 * a, L=mx(STEEP, off(LIMP, 0, 0, .3 * s), a), R=mx(STEEP, off(LIMP, 0, 0, -.3 * s), a))      # noqa: E302


def shieldoff(p, t, u):
    b = key(t, (0, 0), (.10, 0), (.60, 1, 'ease')); openpose(p, 0., b, 14 * tremor(t, .08, .6, 9)); s = key(t, (0, 1), (.10, 1.10, 'out'), (.34, 0, 'in'), (.6, 0)); p.size('ring', (1 + .28 * bump(t, .08, .30)) * (1 - .12 * s)); p.move('ring', y=-1.0 * s, z=4.9 * s); p.move('ring2', z=.9 * s); a = np.radians(40 * np.sin(TAU * 7 * t) * np.exp(-6 * t)); p.turn('ring', np.array([[np.cos(a), np.sin(a), 0], [-np.sin(a), np.cos(a), 0], [0, 0, 1]]))


f.clip('shieldoff', .6, fn=shieldoff, events=dict(crack=.10)); f.clip('open', 2.0, loop=True, fn=lambda p, t, u: openpose(p, u)); f.clip('stun', 1.6, loop=True, fn=lambda p, t, u: openpose(p, u))


# ---- the click
def warn(p, t, u): a = key(t, (0, .12), (.12, .0), (.34, 2.0, 'out'), (.45, 1.85)); l = ss(.30, .38, t) * (1 + .16 * np.sin(TAU * 4 * t)); w = ss(.05, .35, t); r = 2.0 * np.sin(TAU * 4 * t) * ss(.4, .6, t); pose(p, z=.8 * w, y=.4 * w, nod=9 * w, tilt=r, up=.3 + .7 * w, wing=8 * w + r, flap=8 - 4 * w, halo=30 * w, slide=.35 + .65 * w, look=(0, 1.9 * bump(t, .12, .62)), blink=bump(t, .10, .18), thin=.3 * ss(.60, .74, t), lid=1.12 * ss(.58, .74, t), brow=-3 * ss(.6, .74, t), lamp=a, lit=l, grin=1 + .08 * w, L=mx(STEEP, off(HANDSUP, 0, .2 * r), w), R=mx(STEEP, off(HANDSUP, 0, .2 * r), w))      # noqa: E302


def click(p, t, u):
    k = key(t, (0, 0), (.30, -.16, 'out'), (.40, 1.10, 'in'), (.48, .96), (.55, 1), (.80, 1), (.92, -.05, 'in'), (1., 0)); r = np.sin(TAU * 9 * t) * np.exp(-8 * max(t - .40, 0)) * (t > .40); o = key(t, (0, .8), (.30, 1.2, 'out'), (.40, .3, 'in'), (1., 0, 'ease')); c = key(t, (0, 0), (.30, -.12, 'out'), (.40, 1, 'in'), (.62, 1), (1., 1)); b = ss(.62, .98, t); g = lambda q: float(np.clip(key(t, (0, 0), (.36 + q, 0), (.42 + q, 1, 'in'), (.80 + q, 1), (.90 + q, 0), (1., 0)), 0, 1))                          # noqa: E731
    A = mx(mx(HANDSUP, off(STEEP, 1.5, 1.2, 1.2, (.45, 0, 0)), c), STEEP, b); pose(p, z=o, y=.4 * (1 - c) - .5 * bump(t, .36, .6), nod=9 * (1 - b) - 12 * bump(t, .1, .4) + 7 * bump(t, .38, .62), tilt=3 * r, q=1 - .06 * bump(t, .37, .55), up=1 - .9 * bump(t, .30, .75), wing=8 * (1 - ss(.36, .42, t)) - 12 * bump(t, .36, .95) + 3 * r, flap=4 + 4 * b + 14 * bump(t, .36, .9), halo=30 + 60 * ss(.36, .5, t), slide=1 - ss(.36, .44, t) + .35 * b, tog=(g(0), g(.03), g(.06)), thin=.3 * (1 - ss(.84, .94, t)), lid=(1.12 + .3 * bump(t, .36, .90)) * (1 - ss(.84, .94, t)), brow=-3 - 9 * bump(t, .36, .90), lamp=1.85 - 1.73 * ss(.42, .62, t), lit=(t < .43) * (1 + .16 * np.sin(TAU * 4 * t)), flip=k, grin=1.08 + .10 * bump(t, .36, .60), bez=1 + .05 * bump(t, .38, .55), L=A, R=A)


f.clip('warn', 1.0, fn=warn, events=dict(clack=.34)); f.clip('click', 1.0, fn=click, events=dict(click=.40))
f.clip('mute', 2.0, loop=True, fn=lambda p, t, u: pose(p, z=.5, y=-.1 + .08 * wave(u), tilt=-6 + 1.5 * wave(u), nod=3, up=.1 + .1 * wave(u), wing=-10 + 1.5 * wave(u), flap=20, halo=0, slide=0., tog=(1, 1, 1), lid=1.45, brow=4, thin=.2, lamp=.10, grin=.80, mouth=(0, -.2), L=off(EAR, 0, .15 * wave(u)), R=off(SHH, 0, .25 * wave(u, 2), 0, (.05 * wave(u, 2), 0, 0))))


# ---- the last act: polite panic, five plugs, the chord, and it hums along
def sure(p, t, u): y = wave(u, 4) * (1 - .8 * bump(u, .44, .60)) * (1 - .8 * bump(u, .92, 1.0)); w = wave(u, 4, .2); pose(p, z=2.4 + .3 * wave(u, 2), y=-.6, yaw=15 * y, nod=6 + 3 * bump(u, .4, .6), tilt=4 * wave(u), lean=2, up=.3 + .3 * abs(wave(u, 2)), wing=5 * wave(u, 4), flap=14 + 5 * wave(u, 4, .2), halo=45 * wave(u), slide=.5 + .5 * wave(u, 4), tog=(max(0, wave(u, 2)), max(0, wave(u, 2, .33)), max(0, wave(u, 2, .66))), look=(-.5 * y, -.7), wide=1.18, lid=.35, brow=20, blink=BL(u, .48), lamp=.3 + .2 * w, grin=.70 + .05 * w, beat=1.2 * wave(u, 4), L=off(TOYOU, 2.0 + .6 * w, 1.0, 0, (.34 * w, 0, 0)), R=off(TOYOU, 2.0 - .6 * w, 1.0, 0, (-.34 * w, 0, 0)))      # noqa: E302


f.clip('sure', 1.6, loop=True, fn=sure)


def plugged(n):
    def fn(p, t, u):                                                                                                              # a jolt from that socket; each time the smile that follows is a little less polite and a little more real
        x = SX[n] / 8.; j = bump(t, .10, .46); r = tremor(t, .08, .62, 10); w = ss(.02, .10, t) * (1 - ss(.66, .88, t)); g = key(t, (0, 0), (.09, 0), (.17, 1.45, 'out'), (.32, .92), (.45, 1.05), (.6, 1), (.9, 1)); m = n / 4.
        pose(p, x=-.7 * x * w, y=.8 * j - .3 * w, z=.9 * w, yaw=20 * x * w, nod=15 * w - 13 * j, tilt=5 * x * w + 5 * r, lean=-3 * j, sway=3 * x * w, up=.3 + .8 * j, wing=16 * j + 3 * r, flap=8 + 12 * j, halo=90 * ss(.1, .6, t), hs=1 + .10 * j, slide=.35 + .6 * j, tog=tuple(.5 * abs(r) + .3 * j for _ in range(3)), look=(1.7 * x * w, -1.5 * w), wide=1 + .26 * j + .06 * w, lid=.5 * w * (1 - m) * (1 - j), brow=22 * w * (1 - m), blink=bump(t, .60, .70), open=1 - (n >= 3) * ss(.62, .70, t) * (1 - ss(.80, .88, t)), happy=(n >= 3) * ss(.62, .70, t) * (1 - ss(.80, .88, t)), bez=1 + .05 * j, lamp=.12 + .5 * j, flip=.28 * abs(r), grin=1 - .34 * w * (1 - m) + .14 * m * w, gl=(n, max(g, .001)), gk=1 + .10 * j, L=mx(STEEP, off(HANDSUP, .5 * r, 1.2 * j), w), R=mx(STEEP, off(HANDSUP, -.5 * r, 1.2 * j), w))
    return fn


for i in range(5): f.clip('plugged%d' % (i + 1), .9, fn=plugged(i), events=dict(clack=.10))
f.clip('full', 1.2, loop=True, fn=lambda p, t, u: (lambda r, b: pose(p, x=.10 * r, y=.25 + .3 * b, z=.4, nod=-4, tilt=2.2 * r, up=.6 + .5 * b, wing=9 + 4 * r + 4 * b, flap=6 + 4 * b, halo=360 * u, hs=1.03 + .05 * b, slide=.5 + .5 * wave(u, 3), tog=(.5 + .5 * wave(u, 3), .5 + .5 * wave(u, 3, .33), .5 + .5 * wave(u, 3, .66)), look=(0, .3), wide=1.22 + .06 * b, brow=0, lamp=.8 + .2 * r, lit=.75 + .2 * r, bez=1.02 + .03 * b, flip=.08 * r + .08, grin=.86 + .05 * r, gk=1.10 + .12 * b, L=off(CHEEK, .8 + .1 * r, .4 * b, 0, (.05 * r, 0, 0)), R=off(CHEEK, .8 - .1 * r, .4 * b, 0, (-.05 * r, 0, 0))))(wave(u, 9), abs(wave(u, 1.5) if False else wave(u, 2))))


def humpose(p, u, a=1.): w = wave(u); b = abs(wave(u, 2)); pose(p, x=.8 * w, y=-.15 + .35 * b, z=.8, tilt=11 * w, yaw=6 * wave(u, 1, .2), sway=4 * w, up=.3 + .5 * b, wing=4 + 6 * b + 0 * w, flap=8 + 8 * (1 - b), halo=60 * wave(u, 1, .1), hs=1 + .03 * b, slide=.5 + .45 * w, tog=(0, 0, 0), open=0, happy=1, wide=1.10, lamp=.45 + .25 * b, lit=.55 + .35 * b, grin=1.12 + .05 * b, mouth=(0, .3), beat=.8 * b, gk=1 + .12 * b, L=off(HANDSUP, 1.0 + 1.6 * w, -1.2 + .8 * b, 1.0, (.45 * w, 0, 0)), R=off(HANDSUP, 1.0 - 1.6 * w, -1.2 + .8 * b, 1.0, (-.45 * w, 0, 0)))      # noqa: E302


f.clip('hum', 2.0, loop=True, fn=lambda p, t, u: humpose(p, u))


def chord(p, t, u):
    if t > 3.2:                                                                                                                   # the last part is already the humming: ends where hum* begins
        return humpose(p, (t - 4.0) / 2.0 % 1.)
    g = ss(0, .55, t) * (1 - ss(.72, .80, t)); h = key(t, (0, 0), (.80, 0), (.90, 1, 'out'), (1.5, .80), (2.1, .25), (2.6, 0)); r = tremor(t, .80, 2.3, 12) ; q = tremor(t, .15, .95, 14); e = ss(2.35, 2.6, t); s = ss(2.5, 3.2, t); uu = ((t - 4.0) / 2.0) % 1.; w = wave(uu) * s; b = abs(wave(uu, 2)) * s; T = t < 2.35
    A = mx(off(TOYOU, 0, .4 * q), off(WIDE, 0, 3.5, -7), h) if t < 1.5 else mx(HANDSUP, off(WIDE, 0, 3.5, -7), h); A[3] = A[3] + (.16 * r, 0, 0); B = off(HANDSUP, 1.0 + 1.6 * w, -1.2 + .8 * b, 1.0, (.45 * w, 0, 0)); D = off(HANDSUP, 1.0 - 1.6 * w, -1.2 + .8 * b, 1.0, (-.45 * w, 0, 0)); L, R = (mx(A, B, s), mx(A, D, s))
    pose(p, x=.12 * q + .8 * w, y=-.5 * g + 1.4 * h + s * (-.15 + .35 * b), z=-.5 * g - .6 * h + .8 * s, nod=5 * g - 17 * h, tilt=2 * q + 7 * r + 11 * w, yaw=6 * wave(uu, 1, .2) * s, lean=2 * g - 6 * h, sway=4 * w + 1.5 * r, up=1.2 * h + s * (.3 + .5 * b) + .3 * (1 - s), wing=-8 * g + 24 * h + 5 * r + s * (4 + 6 * b), flap=8 + 14 * g - 12 * h + s * 8 * (1 - b), halo=-40 * g + (900 * ss(.8, 2.6, t) if t < 2.6 else 180.) * (1 - ss(2.6, 3.2, t)) + 60 * wave(uu, 1, .1) * s, hs=1 - .05 * g + .16 * h + .03 * b * s, slide=.5 + .5 * np.sin(TAU * 3 * t) * h + .45 * w, tog=tuple(float(np.clip(.5 + .5 * np.sin(TAU * 3.2 * t + i * 2), 0, 1)) * min(1, h * 1.5) for i in range(3)), look=(1.5 * np.sin(TAU * 1.6 * t) * h, .2), wide=1.12 + .08 * g + .16 * h, lid=.6 * bump(t, 1.5, 2.4), brow=12 * bump(t, 1.5, 2.4), blink=bump(t, 2.10, 2.22) + ss(2.28, 2.38, t) * (1 - e), open=1. if T else 0., happy=0. if T else 1., bez=1 - .04 * g + .14 * h + .03 * r, flip=key(t, (0, .1), (.78, .1), (.90, 1.1, 'in'), (1.7, 1.0), (1.86, -.1, 'in'), (1.95, 0), (4, 0)) + .10 * r, lamp=.8 + .3 * h - .35 * s + .25 * b * s, lit=.8 * g + 1.3 * h + s * (.55 + .35 * b), grin=.86 + .20 * h + .26 * s + .05 * b * s, mouth=(0, .3 * s), beat=.8 * b * s, gk=1 + .25 * g * abs(np.sin(TAU * 4 * t)) + .5 * h + .12 * b * s, L=L, R=R)


for n in ('chord', 'die'): f.clip(n, 4.0, fn=chord, events=dict(fire=.80))


def fold(p, t, u):                                                                                                                 # it folds itself up, panel by panel, contented; what is left hangs small where the face was
    a = ss(.15, .95, t); b = ss(.75, 1.55, t); c = ss(1.35, 2.35, t); hum = 1 - ss(0, .5, t)
    humlike = dict(open=0, happy=1, wide=1.10, grin=1.12, mouth=(0, .3)); pose(p, y=-.15 * hum, z=.8 * hum, tilt=3 * np.sin(TAU * .9 * t) * (1 - c), up=.3 * hum, wing=4 * hum + 62 * a, flap=16 * hum, wq=max(1 - 1.0 * b, .02), halo=360 * ss(.3, 1.6, t), hs=max(1 - .95 * b, .02), slide=.5, lamp=.45 + .3 * c, lit=.55 * (1 - c), gk=max(1 - c, .001), L=mx(off(HANDSUP, 1.0, -1.2, 1.0), STEEP, a), R=mx(off(HANDSUP, 1.0, -1.2, 1.0), STEEP, a), gone=max(1 - ss(.9, 1.5, t), .001), **humlike)
    k = 1 - .97 * c; o = V3(0, HC[1], 1.6); tk = 1 - .6 * ss(1.2, 1.9, t); W = lerp(1., .15, c) * (1 + .22 * bump(t, 2.36, 2.62)); p.size('root', k); p.move('root', *((1 - k) * o)); p.size('t1', tk); p.size('neck', max(1 - 4 * c, .001)); p.size('head', W / (k * tk)); put(p, 'head', (0, HC[1] - .15 * hum - .25 * c, lerp(HC[2] + .8 * hum, 1.0, c)))                  # everything shrinks into the back of the head, the head into a box as big as a door bell


f.clip('fold', 3.0, fn=fold, events=dict(clack=2.4), floor=None)

# ---- the rest
f.clip('hurt', .25, fn=lambda p, t, u: (p.move('head', z=-.25 * hit(u)), p.rot('head', -4 * hit(u), 0, 3 * hit(u)), [p.size('eye' + k, 1 + .1 * hit(u), 1 - .8 * hit(u), 1) for k in 'LR'], p.rot('mouth', 24 * hit(u)), p.size('ring', 1 + .04 * hit(u))))
f.clip('taunt', 1.6, fn=lambda p, t, u: (lambda w, s: pose(p, z=1.6 * w, y=-.3 * w, yaw=-6 * s * w, tilt=5 * w, nod=6 * w, wing=4 * w, flap=8 + 4 * w, halo=30 * w, slide=.35, look=(-.3 * w, -.4 * w), lid=.7 * w, brow=-3 * w, uneven=.3 * w, lamp=.12, grin=1 + .08 * w, L=off(STEEP, .8 * w, -.2 * w), R=off(mx(STEEP, TOYOU, w), .5 * s * w, 1.0 * w, 0, (.42 * s * w, 0, 0))))(ss(.05, .35, t) * (1 - ss(1.25, 1.55, t)), np.sin(TAU * 2.6 * t)))


def spawn(p, t, u):                                                                                                               # starts as the open box with the head where the first body had it, then grows a foot, wings, arms
    a = key(t, (0, 0), (.15, 0), (.62, 1.05, 'out'), (.72, 1), (2.2, 1)); b = [key(t, (0, 0), (.55 + .16 * i, 0), (.95 + .16 * i, 1.08, 'out'), (1.10 + .16 * i, 1), (3, 1)) for i in range(3)]; c = key(t, (0, .001), (1.05, .001), (1.42, 1.10, 'out'), (1.56, 1), (2.2, 1)); s = ss(1.55, 2.1, t); h = 1 - ss(.2, .8, t); j = bump(t, .60, .85)
    pose(p, z=4.4 * h, y=.5 * j, nod=-4 * j, tilt=3 * tremor(t, .1, .7, 9), up=.3 * s, wing=0, flap=8 * s, halo=360 * ss(.7, 1.9, t), hs=max(key(t, (0, .001), (.75, .001), (1.15, 1.08, 'out'), (1.30, 1), (3, 1)), .001), slide=.35 * s, look=(0, .4 * h), lid=1.0 * (1 - ss(1.5, 1.7, t)), brow=-13 * (1 - ss(1.5, 1.7, t)), blink=bump(t, 1.62, 1.74), lamp=.12 + .88 * (1 - ss(.9, 1.3, t)), lit=1 - ss(.7, .8, t), grin=1.08 - .08 * s, L=mx(off(WIDE, 0, 1, -3), STEEP, s), R=mx(off(WIDE, 0, 1, -3), STEEP, s), gone=c)
    for k, g in SG.items(): [p.size('wing%s%d' % (k, i), max(min(b[2 - i], 1) ** .5, .001), max(b[2 - i], .001), max(min(b[2 - i], 1), .001)) for i in range(3)]
    d = max(a, .02); p.size('t1', .75 + .25 * d, d, .75 + .25 * d); i_ = 1 / d; p.move('t1', y=8.0 * (1 - d)); n = p.where('head')                                                    # the shelves come out below the head, which stays where it was
    p.size('head', 1 / (.75 + .25 * d), i_, 1 / (.75 + .25 * d)); q = p.where('head'); p.move('head', y=(HC[1] + .5 * j - q[1]) / d); p.size('ring', 1, i_, 1); w = 4.4 * (1 - key(t, (0, 0), (.06, 0), (.34, 1.04, 'out'), (.44, 1), (3, 1))); p.move('root', z=-w); p.move('t1', z=w)                 # the foot slides out of the wall


f.clip('spawn', 2.2, fn=spawn, events=[(.15, 'crack'), (.62, 'land'), (.95, 'clack'), (1.11, 'clack'), (1.27, 'clack'), (1.42, 'open')])

f.hit('head', 'sphere', 3.2, tuple(C - (0, 0, 2.55) - HC), 'weak', 'open'); f.hit('head', 'box', (8.1, 8.1, 2.4), (0, 0, .0), 'body'); f.hit('ring', 'box', (9.6, 9.6, .7), (0, 0, 0), 'body'); f.hit('root', 'box', (22.2, 4.9, 3.6), (0, 2.45, 1.8), 'body'); f.hit('t1', 'box', (14.2, 2.9, 3.4), (0, 1.4, 0), 'body'); f.hit('t2', 'box', (10, 2.1, 3.0), (0, .95, 0), 'body')
for k in 'LR':
    f.hit('hand' + k, 'box', (4.2, 5.6, 1.1), (0, 2.6, 0), 'body'); [f.hit(b, 'capsule', (.6, 3.0), (0, 1.0, 0), 'body') for b in ARM[k][1:3]]; [f.hit('wing%s%d' % (k, i), 'box', (3.4, 8.2, .4), (0, 5.3, 0), 'body') for i in range(3)]
f.point('mouth', 'head', tuple(F.M + (0, 0, .6)), model=True); f.point('face', 'head', tuple(C + (0, 0, .8)), model=True); f.point('lamp', 'lamp', tuple(f.sk.pos('lamp') + (0, .7, .5)), model=True); f.point('ring', 'ring', (0, 0, .4))
for k in 'LR': f.point('hand' + k, 'hand' + k, (0, 5.2, 0))
for i, x in enumerate(SX): f.point('socket%d' % (i + 1), 'root', (x, SY, SZ + .15), model=True)
if __name__ == '__main__': f.main()

"""LOCKJAW: a school locker that eats what you leave in it. Shut it is the most honest locker in the row; open it is one eye on the hat shelf, coat-hanger teeth and
a tongue with no manners. Proud of the pin-up inside its door (a fridge). Rocks along like a fridge being moved. Hit: slams itself shut and squints through the slits."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))                                   # noqa: E401,E702
from foekit import *                                                                                                              # noqa: F401,F403
import numpy as np

DX = .62                                                                                                                          # in the bind pose the door stands beside the case, so that the inside is painted in the open; the stance puts it back
f = Foe('lockjaw', 'LOCKJAW', 'What goes in stays in. What goes near goes in.', floor=1, size=2.0, radius=.42, height=2.0, tex=1024, pen=.0075, accent='#ff4f9a', stats=dict(hp=130, speed=1.7), stride=.84, stance='door x-%.2f' % DX, aim='eye', aimLimit=(38, 24), outline=1.1, pitch=6)
HY, HX, HZ = 1.02, .240, .235                                                                                                     # hinge line
f.bone('root', None, (0, 0, 0)); f.bone('body', 'root', (0, .02, 0)); f.bone('gut', 'body', (0, .80, 0)); f.bone('head', 'body', (0, HY, 0)); f.bone('door', 'body', (HX + DX, HY, HZ)); f.bone('doortop', 'door', (HX + DX, HY, HZ)); f.bone('shoe', 'body', (.07, .20, .02))
TZ, TL, NT = -.14, .19, 7
for k in range(NT): f.bone('t%d' % k, 't%d' % (k - 1) if k else 'body', (0, .60, TZ + k * TL))
UP = lambda y: ss(HY - .22, HY + .20, y)                                                                                          # noqa: E731
case = lambda V: (lambda u, g: dict(gut=g, head=(1 - g) * u, body=(1 - g) * (1 - u)))(UP(V[:, 1]), .85 * ss(.25, .60, V[:, 1]) * ss(1.45, 1.05, V[:, 1]))                                       # noqa: E731

# ---- the case: tin box, a mouth from the sill to the hat shelf, the hat shelf above it
S = Sculpt(res=.0115, zone='tin', bone='body')
S.add(box((0, 1.045, -.015), (.250, .955, .235), .012)).add(box((0, .052, -.02), (.236, .050, .212), .006), 0, 'plinth').cut(box((0, .815, .07), (.205, .675, .245), .035), .006, 'throat').cut(box((0, 1.750, .05), (.205, .180, .225), .02), .006, 'attic')
S.disp(lambda P: .012 * (noise(P, 5.5, 1, 3) - .5) * ss(.16, .05, P[:, 2]) * ss(.05, .2, P[:, 1]))
for y in (.42, .80, 1.18, 1.56): S.groove(box((0, y, -.05), (.4, .010, .185), .008), .006, .007)
f.sculpt('case', S, tris=1500, weights=case, maxedge=.26)

# ---- the door, exactly like the doors on the wall: slits, label, handle
def panel(xs, ys, holes, z0, z1, b=.006):
    """A flat tin door on a grid with rectangular holes: closed, shared points, rims turned over by b."""
    nx, ny = len(xs), len(ys); X, Y = np.meshgrid(xs, ys, indexing='ij'); rim = np.zeros((nx, ny), bool); rim[[0, -1]] = True; rim[:, [0, -1]] = True; Z = np.where(rim, b, 0.); V = np.concatenate([np.stack([X, Y, z1 - Z], -1).reshape(-1, 3), np.stack([X, Y, z0 + Z], -1).reshape(-1, 3)]); g = np.arange(nx * ny).reshape(nx, ny); n = nx * ny; F, zo = [], []
    solid_ = lambda i, j: 0 <= i < nx - 1 and 0 <= j < ny - 1 and not any(x0 < (xs[i] + xs[i + 1]) / 2 < x1 and y0 < (ys[j] + ys[j + 1]) / 2 < y1 for x0, x1, y0, y1 in holes)                  # noqa: E731
    for i in range(nx - 1):
        for j in range(ny - 1):
            if not solid_(i, j): continue
            a, b_, c, d = g[i, j], g[i + 1, j], g[i + 1, j + 1], g[i, j + 1]; F += [(a, b_, c), (a, c, d), (n + a, n + c, n + b_), (n + a, n + d, n + c)]; zo += ['door'] * 2 + ['inside'] * 2
            for (p, q), (k, l) in (((a, b_), (i, j - 1)), ((b_, c), (i + 1, j)), ((c, d), (i, j + 1)), ((d, a), (i - 1, j))):
                if not solid_(k, l): F += [(p, n + p, n + q), (p, n + q, q)]; zo += ['door'] * 2
    x0, x1, y0, y1 = xs[0], xs[-1], ys[0], ys[-1]; L = [[(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z), (x0, y0, z)] for z in (z0 + b, z1 - b)]; return solid(Mesh(V, F, None, L, zo))


HOLES = [(-.126, .126, y - .0160, y + .0160) for y in (1.80, 1.73, 1.66, .32, .25)]; YS = sorted([.09, .098, .62, .84, .96, 1.08, 1.20, 1.42, 1.977, 1.985] + [y for h in HOLES for y in h[2:]])
half = lambda V: dict(doortop=UP(V[:, 1]), door=1 - UP(V[:, 1]))                                                                    # noqa: E731
f.add('door', panel([-.2375, -.230, -.126, .126, .230, .2375], YS, HOLES, HZ - .0145, HZ + .0145).at((DX, 0, 0)), 'door', half, contact=0, dens=1.15)
f.add('plate', rounded((.168, .104, .012), .004, at=(DX, 1.490, HZ + .0165)), 'label', 'doortop', line=.6, contact=.6); f.add('grip', merge(rounded((.056, .172, .016), .005, at=(DX - .176, 1.060, HZ + .019)).zoned('handle'), rounded((.030, .120, .010), .004, at=(DX - .176, 1.056, HZ + .025)).zoned('slot')), 'handle', half, line=.6, contact=.6)
f.add('hooks', same([horn((DX - .196, y, HZ - .006), (DX - .150, y + .030, HZ - .125), .024, (-.022, -.020, -.02), 6, 5) for y in np.linspace(.27, 1.40, 7)]), 'brass', half, line=.8, contact=.7)

# ---- coat hangers, pulled into fangs. The upper row hangs on its rail, the lower row has been bent up
def hanger(w, h, r=.0105, hook=.055):
    a = [(-w, 0, 0), (-w * 1.02, -.012, 0), (-w * .50, -h * .50, .010), (-.007, -h * .985, .012), (0, -h, .012), (.007, -h * .985, .012), (w * .50, -h * .50, .010), (w * 1.02, -.012, 0), (w, 0, 0), (w * .42, .020, 0), (0, .030, 0), (-w * .42, .020, 0)]
    return merge(pipe(a, r, 5, 14, closed=True), pipe([(0, .028, 0), (0, .050, 0), (.020, .068, 0), (.012, hook + .042, 0), (-.012, hook + .036, 0)], r * .8, 4, 6, cap='flat'))


f.add('rail', pipe([(-.205, 1.418, .105), (.205, 1.418, .105)], .013, 7, 2, cap='flat', smooth=False), 'steel', 'head', line=.7)
f.add('fangsU', same([hanger(w, h).at((x, 1.340, .105 + .012 * (i % 2)), (0, ry, rz)) for i, (x, w, h, ry, rz) in enumerate(((-.150, .047, .30, 14, 3), (-.052, .047, .215, -8, -3), (.048, .047, .235, 10, 2), (.150, .047, .32, -12, -4)))]), 'hanger', 'head', line=.8, contact=.6)
f.add('fangsD', same([hanger(.046, h).at((x, .165, .125 - .010 * (i % 2)), (4, ry, 180 + rz)) for i, (x, h, ry, rz) in enumerate(((-.152, .275, 12, -2), (-.052, .170, -8, 3), (.050, .190, 6, -3), (.152, .255, -10, 3)))]), 'hanger', 'body', line=.8, contact=.6)
f.add('gumU', pipe([(-.200, 1.475, .150), (-.10, 1.462, .172), (0, 1.468, .176), (.10, 1.460, .172), (.200, 1.475, .150)], .036, 8, 9, cap='flat'), 'gum', 'head', line=.8); f.add('gumD', pipe([(-.200, .145, .150), (-.10, .158, .172), (0, .150, .176), (.10, .160, .172), (.200, .145, .150)], .034, 8, 9, cap='flat'), 'gum', 'body', line=.8)

# ---- tongue, eye, and a sneaker nobody came back for
f.add('tongue', pipe([(0, .60, TZ - .03), (0, .605, .10), (0, .60, .40), (0, .60, .75), (0, .60, 1.02), (0, .60, 1.17)], [.085, .110, .120, .118, .108, .062], 10, 17, flat=.34, up=(1, 0, 0)), 'tongue', Chain(['t%d' % k for k in range(NT)], (0, .60, TZ + NT * TL)), wobble=.25, line=.9, contact=0)
f.eye('eye', (0, 1.735, .085), .128, 'head', iris='#ffd21f', pupil=.34, irisr=.66, flat=.85, lid='#4f2459', lidopen=34, low='#4f2459', lowopen=30, veins=9, glow=.85, n=16, dens=1.4)
f.coats_['eye'].ao = 0; f.coats_['eye'].light = 0
S = Sculpt(res=.007, zone='shoe', bone='shoe')
S.add(cone((.02, .235, -.085), (.095, .200, .075), .050, .040)).add(cone((.005, .235, -.10), (-.005, .305, -.115), .046, .043), .03).cut(cyl((-.008, .345, -.118), .032, .12), .006, 'dark').add(ell((.105, .192, .098), (.046, .034, .046)), .02, 'cap').add(cone((.018, .180, -.095), (.105, .160, .095), .050, .046), 0, 'cap').cut(box((.06, .085, 0), (.3, .058, .3)), .006, 'cap')
f.sculpt('shoe', S, tris=330, weights='shoe', dens=.9)

# ---- colors. The front must match the honest doors: flat pale blue, thin lines, no wear
TIN, TSH = '#7fa9ba', '#3c6a96'
f.coat('tin', TIN, shade=TSH, hi='#c4e4ec', dots=.8, shine=.10, scuff=.25, grime=.5); f.coat('door', TIN, shade=TSH, hi='#c4e4ec', dots=.6, shine=.05, scuff=0, grime=0, light=0, ao=.35); f.coat('plinth', '#3a2a52', shade='#1a1128', light=0)
f.coat('label', '#eef4f2', shade='#a9bcc8', light=0, scuff=0, grime=0); f.coat('handle', '#6f8590', shade='#39465e', light=.3, scuff=0, grime=0); f.coat('slot', '#39465e', light=0, scuff=0, grime=0); f.coat('inside', '#5f8fae', shade='#2f5686', dots=.7, light=0, ao=.3, scuff=0, grime=0);
f.coat('throat', '#c22463', shade='#5d0f3e', light=0, dots=1., ao=.75, crease=0, glow=.22, scuff=0, grime=0); f.coat('attic', '#241634', shade='#120a1c', light=0, ao=.6, crease=0, scuff=0, grime=0); f.coat('gum', '#ff7fae', shade='#b02a68', shine=.6, ao=.3, glow=.15, scuff=0, grime=0)
f.coat('hanger', '#fff1cf', shade='#d59a5a', shine=.45, light=.8, ao=.35, glow=.18, scuff=0, grime=0); f.coat('steel', '#c9ced6', shade='#565a70', shine=.8); f.coat('brass', '#ffc93a', shade='#a85a14', shine=.7, ao=.4, scuff=0, grime=0)
f.coat('tongue', '#ff4f9a', shade='#a8185e', hi='#ffc0da', shine=.55, light=.9, ao=0, glow=.22, scuff=0, grime=0); f.coat('lid', '#4f2459', shade='#2a1038', shine=.25, light=.5, ao=.3, scuff=0, grime=0); f.coat('low', '#4f2459', shade='#2a1038', shine=.2, ao=.3, scuff=0, grime=0)
f.coat('shoe', '#ffb21f', shade='#a8501a', ao=.5); f.coat('cap', '#fff1d6', shade='#c08a7a', ao=.5); f.coat('dark', '#2a1420', light=0)


@f.under
def base(t):
    x, y, z = t.P.T; t.fill(t.at('throat') * t.bands(z * .5 + y + .015 * np.sin(x * 26), .115, .36, .006), '#8f164e')                # ribs of the gullet
    t.fill(t.at('inside') * t.bands(x + y, .16, .5), '#6f9fba')


@f.over
def print_(t):
    D = lambda q: [(a + DX, b, HZ + .015) for a, b in q]; F = (0, 0, 1.)                                                           # noqa: E731
    x, y = t.P[:, 0] - DX, t.P[:, 1]; bar = lambda x0, y0, x1, y1, w: t.edge(np.hypot(x - np.clip(x, x0, x1), y - np.clip(y, y0, y1)) - w)                                              # noqa: E731
    fr = t.at('door') * (t.N[:, 2] > .3); t.fill(fr * bar(.190, 1.30, .190, 1.92, .0068), '#cfe9f0'); t.fill(fr * bar(-.212, .13, -.212, .80, .0058), '#4c7592')
    for h in (1.80, 1.73, 1.66, .32, .25): t.fill(t.at('door', 'inside') * bar(-.121, h, .121, h, .0205), INK)
    q = np.radians(np.linspace(150, 380, 14)); t.stroke(D(np.c_[-.0 - .10 * np.cos(q), .75 + .13 * np.sin(q)]), [.002, .008, .002], on='door', face=F)
    B = (0, 0, -1.); at = lambda a, b: (a + DX, b, HZ - .015)                                                                      # inside of the door, seen from behind   # noqa: E731

    def tape(cv, c, a, s=1., col='#ff4f9a'):
        with cv.at(c, s, a): cv.shape([(-13, -5, 1), (-11, -2, 1), (-13, 1, 1), (-11, 5, 1), (12, 5, 1), (13, 1, 1), (11, -2, 1), (13, -5, 1)], col, 1.2, smooth=False)

    def pinup(cv):                                                                                                                # its great love: a fridge on a beach
        P_ = cv.shape([(-40, -62, 1), (40, -60, 1), (41, 62, 1), (-39, 60, 1)], '#ffd21f', 2.6, smooth=False)
        with cv.inside(P_):
            cv.put(cv.mask(ellipse((0, 8), 40, 44)), '#ff8a3a'); [cv.brush([(0, 8), (90 * np.cos(a), 8 + 90 * np.sin(a))], [1, 5], '#fff0a8', taper=(0, 0)) for a in np.arange(14) / 14 * TAU]; cv.put(cv.mask(np.array([(-60, -70), (60, -70), (60, -34), (-60, -38)], float)), '#36c6b4'); cv.brush([(-50, -44), (-20, -40), (10, -46), (50, -42)], 1.6, '#e8fff4')
            with cv.at((0, 0), 1, -7):
                cv.shape([(-19, -46, 1), (19, -46, 1), (20, 40), (14, 45), (-14, 45), (-20, 40)], '#fff6e6', 2.6, tone='#c9a0c0'); cv.brush([(-19, 14), (19, 14)], 1.6); cv.brush([(12, 20), (12, 34)], 2.2); cv.brush([(12, -8), (12, 8)], 2.2)
                [cv.shape([(s * 7 - 4, 26), (s * 7, 31), (s * 7 + 4, 26)], '#2a1420', 1.) for s in (-1, 0)]; cv.shape([(-9, 4), (-3, 7), (0, 5), (3, 7), (9, 4), (4, -3), (-4, -3)], '#ff2f6e', 1.4)
                [cv.brush([(s * 9, -46), (s * 11, -57)], 2.4, taper=(0, 0)) for s in (-1, 1)]
        tape(cv, (-36, 58), 40); tape(cv, (37, 57), -38); tape(cv, (36, -58), 42)
    t.decal(at(.030, 1.17), B, (.32, .46), pinup, on='inside', depth=.03)

    def hearts(cv):
        for c, s, a in (((-28, 10), 1., 14), ((8, -8), .7, -10), ((32, 16), .5, 20)):
            with cv.at(c, s, a): cv.shape([(0, -20, 1), (-19, 2), (-16, 16), (-6, 17), (0, 9, 1), (6, 17), (16, 16), (19, 2)], '#ff2f6e', 2.4, tone='#a80f4c')
    t.decal(at(.03, .70), B, .28, hearts, on='inside', depth=.03)
    # tongue: a groove, buds, and a wet line
    t.stroke([(0, .64, .0), (.008, .642, .45), (-.006, .640, .85), (0, .636, 1.06)], .0085, '#8f1250', on='tongue', face=(0, 1, 0)); t.stroke([(-.055, .636, .15), (-.062, .636, .6), (-.050, .632, 1.0)], [.004, .009, .003], '#ffd6e6', on='tongue', face=(0, 1, 0))
    rng = np.random.default_rng(3); up = t.at('tongue') * (t.N[:, 1] > .35)
    q = np.c_[rng.uniform(-.09, .09, 60), np.full(60, .638), rng.uniform(.0, 1.1, 60)]; q = q[np.abs(q[:, 0]) > .02]; t.flush(); t.fill(t.cover(q, rng.uniform(.004, .0075, len(q))) * up, '#c92a72')

    # outside of the case, where the row cannot see it: tape, stickers, tallies, the paper on its back
    def cross(cv):
        for a in (38, -34):
            with cv.at((0, 0), 1, a): cv.shape([(-46, -9, 1), (-41, -4, 1), (-46, 1, 1), (-42, 5, 1), (-46, 10, 1), (46, 9, 1), (42, 4, 1), (46, -1, 1), (41, -5, 1), (46, -10, 1)], '#ff4f9a', 2.2, tone='#a31560', depth=.4, smooth=False); cv.brush([(-34, 4), (30, 5)], .9, '#ffc4dc')

    def bolt(cv): cv.put(cv.mask(ellipse((0, 0), 46))); cv.put(cv.mask(ellipse((0, 0), 41)), '#ffc21f'); cv.shape([(-10, 32, 1), (16, 32, 1), (4, 7, 1), (22, 7, 1), (-14, -34, 1), (-4, -4, 1), (-22, -4, 1)], '#2a1f3a', 1.5, smooth=False); cv.screen(cv.mask(ellipse((0, 0), 41)), lambda u, v: np.clip(-v / 60 - .1, 0, .6), '#d2641a')
    def eyes(cv): cv.shape([(-42, -20), (-36, 20), (0, 34), (38, 18), (42, -18), (0, -34)], '#b4d334', 2.6, tone='#5c7d14'); [cv.shape(ellipse((s * 15, 6), 11, 13), '#fff6df', 1.8) for s in (-1, 1)]; [cv.put(cv.mask(ellipse((s * 15 + 3, 4), 4.5, 6))) for s in (-1, 1)]; cv.brush([(-20, -14), (0, -22), (22, -12)], 2.4)
    t.decal((-.25, 1.36, -.06), (-1, 0, 0), .26, bolt, on='tin'); t.decal((-.25, .64, .06), (-1, 0, 0), .28, cross, on='tin'); t.decal((.25, 1.02, -.04), (1, 0, 0), .30, cross, on='tin', up=(0, 1, .3)); t.decal((.25, 1.40, .04), (1, 0, 0), .24, eyes, on='tin', up=(0, 1, -.2))
    for s, z0, y0, n in ((-1, -.17, .98, 5), (1, -.15, .60, 5)):
        for i in range(n): t.stroke([(s * .25, y0 + .10 + .008 * (i % 2), z0 + .035 * i), (s * .25, y0, z0 + .035 * i + .006)] if i < 4 else [(s * .25, y0 + .015, z0 - .03), (s * .25, y0 + .085, z0 + .135)], .0055, '#ffd9e6', on='tin')

    def paper(cv):                                                                                                                # somebody taped a wish to its back: a boot, please
        cv.shape([(-40, -44, 1), (38, -46, 1), (42, 40, 1), (-37, 45, 1)], '#fff6df', 2.4, tone='#d8b48a', depth=.2, smooth=False); cv.shape([(-18, 28, 1), (4, 30, 1), (6, 0), (26, -10), (30, -24, 1), (-20, -24, 1)], '#d8481c', 2.2, tone='#7a1a1a'); cv.brush([(-22, -28), (32, -28)], 3.4)
        [cv.brush([(-30 - 0 * k, -4 + 12 * k), (-22, -4 + 12 * k)], 1.6) for k in range(3)]; tape(cv, (0, 42), 4, 1.2)
    t.decal((0, 1.34, -.25), (0, 0, -1), .32, paper, on='tin', up=(.10, 1, 0))
    for y in (.20, .62, 1.0, 1.72, 1.90):
        for x in (-.20, .20): t.stroke([(x - .004, y, -.25), (x + .004, y, -.25)], .011, '#cfe9f0', on='tin', taper=(0, 0), face=(0, 0, -1)); t.stroke([(x - .004, y - .006, -.25), (x + .005, y - .008, -.25)], .005, on='tin', taper=(0, 0), face=(0, 0, -1))
    for x, y in ((-.10, .52), (.09, .40), (.02, .80)): t.stroke([(x, y, -.25), (x + .03, y - .10, -.25), (x + .02, y - .22, -.25)], [.006, .010, .003], '#c2541c', on='tin', face=(0, 0, -1))


# ---- moves
HV = np.array([HX, 0, HZ])


def gate(p, a, rx=0., rz=0., ry=0.):
    """Door angle a (0 shut) while the tin bends in the middle by rx, ry, rz: the door's upper half bends along."""
    R, D = rot((rx, ry, rz)), rot((0, a, 0)); p.rot('head', rx, ry, rz); p.rot('door', 0, a, 0); p.turn('doortop', D.T @ R @ D); p.move('doortop', *(D.T @ ((R - np.eye(3)) @ HV))); return p


def lick(p, L, rx, ry=(), z=0., s=1.):
    """Tongue: L = length of a link (1 = as built), rx = droop per link, ry = to the side per link."""
    p.move('t0', z=z); p.size('t0', s)
    for k in range(NT): p.rot('t%d' % k, np.interp(k, np.linspace(0, NT - 1, len(rx)), rx), np.interp(k, np.linspace(0, NT - 1, len(ry)), ry) if len(ry) else 0.); (p.move('t%d' % k, z=TL * (L - 1)) if k else None)
    return p


def mixl(a, b, w): return tuple(np.asarray(x, float) + (np.asarray(y, float) - np.asarray(x, float)) * w for x, y in zip(a, b))


HOME = (.17, [0, 0, 0, 0, 0, 0, 0], [0] * 7, .0, .72)                                                                              # rolled up behind the teeth
LOLL = (.66, [2, 4, 16, 40, 32, 4, -24], [-5, -8, -4, 0, 5, 6, 3], .07, 1.)                                                   # hanging out of the gap
FLAT = (.92, [6, 4, 10, 34, 40, 10, -40], [0, 0, 0, 0, 0, 0, 0], .04, 1.)                                                        # out over the sill, down to the floor
UPC = (.62, [-30, -24, -20, -16, 10, 40, 60], [0] * 7, .02, 1.)                                                                    # raised to strike
SHOT = (1.62, [0, -4, 0, 2, 2, 0, -8], [0] * 7, .05, 1.)                                                                           # full reach
def tongue(p, a, b=None, w=0.): return lick(p, *(mixl(a, b, w) if b is not None else a))                                          # noqa: E302


AJAR = 82.


def idle(p, t, u):
    gate(p, AJAR + 5 * wave(u, 1) + 9 * bump(u, .60, .72) - 14 * bump(u, .70, .80), 2.2 * wave(u, 1, .1), 2.5 * wave(u, 1, .3)); p.squash('gut', 1 + .02 * wave(u, 1, .15)); L = list(LOLL); L[2] = np.array(LOLL[2]) + 9 * np.array([0, 0, 0, 1, 1.4, 1.8, 2.0]) * wave(u, 1, .35); tongue(p, L); p.rot('eye', 4, 15 * wave(u, 1), 0); b = 60 * bump(u, .72, .82); p.rot('lid', 12 + b); p.rot('low', -8 - b * .4)


f.clip('idle', 2., loop=True, fn=idle)


def rock(p, t, u, amp=1.):
    """A fridge being walked: down on one lower edge, swing round it, hop to the other."""
    s = np.cos(TAU * (u - .14)); w = (u * 2) % 1.; hop = np.sin(np.pi * np.clip((w - .62) / .38, 0, 1)); yaw = 15 * np.cos(TAU * (u - .02)); p.rot('root', 0, yaw, 0); p.move('root', y=.085 * hop, z=hopz(w, .42, 0., .62) - .236 * np.sin(np.radians(yaw)) * np.clip(s * 3, -1, 1)); p.rot('body', 5 * hop - 2, 0, 9 * s); return s, w, hop


def move(p, t, u):
    s, w, hop = rock(p, t, u); gate(p, AJAR + 12 + 16 * np.sin(TAU * (u * 2 + .10)), -4 + 6 * np.sin(TAU * (u * 2 + .2)), -7 * np.cos(TAU * (u - .26))); L = list(LOLL); L[2] = np.array(LOLL[2]) + 16 * np.array([0, 0, 0, 1, 1.4, 1.8, 2.]) * wave(u, 2, .35); tongue(p, L); p.rot('eye', 3, 6 * wave(u, 1)); p.squash('gut', 1 + .05 * np.sin(TAU * (u * 2 + .3))); p.rot('lid', 4)


f.clip('move', .56, loop=True, fn=move, events=[(.01, 'step'), (.29, 'step')])


def shutidle(p, t, u):
    o = bump(u, .58, .92); gate(p, .9 * max(0, wave(u, 2))); p.size('gut', 1 + .012 * wave(u, 2), 1, 1 + .012 * wave(u, 2)); tongue(p, HOME); e = ramp(u, .58, .64) * (1 - ramp(u, .86, .92)); p.rot('lid', 58 - 40 * e); p.rot('low', -42 + 24 * e); p.rot('eye', 0, key(u, (.62, 0), (.68, -16, 'out'), (.74, -16), (.80, 16, 'out'), (.85, 16), (.92, 0)))


f.clip('shutidle', 4., loop=True, fn=shutidle)


def peek(p, t, u):
    gate(p, 1.2 * bump(u, .1, .9)); tongue(p, HOME); e = ramp(t, .05, .2) * (1 - ramp(t, 1.15, 1.35)); p.rot('lid', 58 - 62 * e); p.rot('low', -42 + 40 * e); x = key(t, (.15, 0), (.40, -1, 'out'), (.62, -1), (.95, 1, 'ease'), (1.12, 1), (1.35, 0)); p.move('eye', x=.036 * x); p.move('lid', x=.036 * x); p.move('low', x=.036 * x); p.rot('eye', 0, 14 * x)


f.clip('peek', 1.4, fn=peek)


def spawn(p, t, u):
    a = key(t, (0, 0), (.30, 0), (.42, 9, 'out'), (.52, 0, 'in'), (.62, 118, 'back'), (.82, 96), (1.2, AJAR)); sh = np.sin(t * 95) * bump(t, .12, .55); gate(p, a, key(t, (.5, 0), (.62, -10, 'out'), (.86, 9), (1.2, 0)), 2.2 * sh); p.rot('body', 0, 0, 1.6 * sh); p.move('root', y=.26 * bump(t, .52, .84), z=0); p.squash('body', key(t, (.50, 1), (.56, .94), (.66, 1.08), (.84, 1.), (.90, .90, 'out'), (1.05, 1.03), (1.2, 1)))
    e = ramp(t, .06, .14); p.rot('lid', 58 - 72 * e + 26 * ramp(t, .9, 1.2)); p.rot('low', -42 + 44 * e - 10 * ramp(t, .9, 1.2)); tongue(p, HOME, UPC, key(t, (.54, 0), (.68, 1, 'back'))) if t < .80 else tongue(p, UPC, LOLL, ramp(t, .80, 1.15))


f.clip('spawn', 1.2, fn=spawn, events=dict(open=.55, land=.85))


def hurt(p, t, u):
    k = bump(u, -.12, 1.); gate(p, key(t, (0, AJAR), (.06, 0, 'out'), (.14, 2), (.25, AJAR)), -11 * k, 7 * k); p.rot('body', -7 * k, 0, 4 * k); p.size('gut', 1 - .20 * k, 1, 1 - .10 * k); tongue(p, LOLL, HOME, key(t, (0, 0), (.05, 1, 'out'), (.12, 1), (.25, 0))); p.rot('lid', 12 + 52 * k); p.rot('low', -8 - 34 * k)


f.clip('hurt', .25, fn=hurt, events=dict(shut=.05))


def stun(p, t, u):
    gate(p, 104 + 22 * wave(u, 1), 7 * wave(u, 1, .3), 10 * wave(u, 1, .55)); p.rot('body', 5 * wave(u, 1, .25), 0, 6 * wave(u, 1)); L = list(FLAT); L[2] = 14 * np.array([0, .2, .5, .8, 1, 1, 1]) * wave(u, 1, .3); L[1] = np.array(FLAT[1]) + 5 * wave(u, 1, .1); tongue(p, L); p.rot('eye', 26 * wave(u, 2), 30 * wave(u, 2, .25)); p.rot('lid', 20 + 10 * wave(u, 1)); p.rot('low', 6)


f.clip('stun', 1.8, loop=True, fn=stun)


def pant(p, t, u):                                                                                                                # out of breath with the mouth wide open: hit it now
    b = wave(u, 2); gate(p, 100 + 9 * b, 9 + 4 * b, 2 * wave(u, 1)); p.rot('body', 4 + 1.5 * b); p.squash('gut', 1 - .05 * b); L = list(FLAT); L[1] = np.array(FLAT[1]) + 7 * b * np.array([0, 0, 0, 1, 1, 1, 1]); tongue(p, L); p.rot('lid', 32 + 6 * b); p.rot('low', -12); p.rot('eye', 10, 8 * wave(u, 1))


f.clip('pant', 1.2, loop=True, fn=pant)


def taunt(p, t, u):                                                                                                               # laughs with the door
    k = ramp(t, 0, .2) * (1 - ramp(t, 1.1, 1.35)); c = np.sin(TAU * (t - .15) / .21); gate(p, AJAR + k * (26 + 30 * c), -9 * k + 4 * k * c, 5 * k * np.sin(TAU * t / .42)); p.rot('body', -5 * k); p.move('root', y=.03 * k * max(0, c)); p.squash('gut', 1 + .06 * k * c); L = mixl(LOLL, UPC, k); L[1][3:] += 22 * k * np.sin(TAU * (t / .21 + .2)); tongue(p, L); p.rot('lid', 12 + 22 * k); p.rot('low', -8 - 18 * k); p.rot('eye', 4 + 4 * k)


f.clip('taunt', 1.35, fn=taunt, events=[(.20, 'open'), (.31, 'shut'), (.52, 'shut'), (.73, 'shut'), (.94, 'shut')])


def die(p, t, u):
    a = key(t, (0, AJAR), (.12, 120, 'back'), (.55, 100), (.92, 28, 'in'), (1.06, 58, 'out'), (1.22, 34, 'in'), (1.4, 40)); gate(p, a, key(t, (0, 0), (.15, 12, 'out'), (.55, -9), (.92, -5), (1.0, 0)), key(t, (0, 0), (.2, 8), (.5, 0))); p.rot('body', key(t, (0, 0), (.16, 9, 'out'), (.34, 4), (.88, -90, 'in'), (.98, -84, 'out'), (1.08, -90, 'in')), 0, key(t, (0, 0), (.2, 6), (.45, -3), (.8, 0)))
    p.move('root', y=.02 * bump(t, .88, 1.08), z=key(t, (.34, 0), (.88, .55, 'in'))); p.squash('gut', key(t, (.86, 1), (.94, .92, 'out'), (1.2, 1))); L = mixl(LOLL, FLAT, ramp(t, 0, .15)) if t < .5 else mixl(FLAT, (.80, [-4, -8, 10, 46, 52, 16, 6], [-20, -22, -14, 0, 0, 0, 0], .06, 1.), ramp(t, .6, 1.)); tongue(p, L); p.rot('eye', 10 * wave(u, 3), 24 * wave(u, 3, .25)); p.rot('lid', key(t, (0, 12), (.1, -20), (.9, 0), (1.2, 78))); p.rot('low', key(t, (0, -8), (.1, 6), (.9, 0), (1.2, -46)))


f.clip('die', 1.4, fn=die, events=dict(open=.08, fall=.45, land=.88))


def rear(p, k, tr=0.): gate(p, AJAR + (128 - AJAR) * k + 3 * tr, -15 * k, 1.5 * tr); p.rot('body', -13 * k, 0, 1.2 * tr); p.squash('body', 1 + .07 * k); p.rot('lid', 12 - 40 * k); p.rot('low', -8 + 18 * k); p.rot('eye', 16 * k); p.size('eye', 1 + .22 * k); p.size('lid', 1 + .22 * k); p.size('low', 1 + .22 * k)  # noqa: E302,E704


def tell_bite(p, t, u):
    k = key(t, (0, 0), (.10, -.16, 'out'), (.36, 1, 'back')); rear(p, k, np.sin(t * 62) * ramp(t, .36, .5) * (1 - ramp(t, .52, .66))); tongue(p, LOLL, UPC, np.clip(k, 0, 1.1))


f.clip('tell_bite', .7, fn=tell_bite, events=dict(open=.16))


def do_bite(p, t, u):
    k = key(t, (0, 1), (.12, 0, 'snap')); g = key(t, (0, 0), (.13, 1, 'snap'), (.26, 1), (.62, 0)); a = key(t, (0, 128), (.13, 96, 'out'), (.20, 80), (.30, 0, 'in'), (.40, 0), (.62, 34, 'back'), (.85, AJAR)); gate(p, a, -15 * k + 13 * g, 0); p.rot('body', -13 * k + 24 * g); p.move('root', z=.42 * g, y=.10 * bump(t, .02, .22)); p.squash('body', 1 + .07 * k + .05 * bump(t, 0, .2) - .06 * bump(t, .26, .46))
    p.rot('lid', key(t, (0, -28), (.24, -28), (.30, 40, 'out'), (.6, 12))); p.rot('low', key(t, (0, 10), (.24, 10), (.30, -26, 'out'), (.6, -8))); s = 1 + .22 * key(t, (0, 1), (.4, 0)); [p.size(b, s) for b in ('eye', 'lid', 'low')]; p.rot('eye', 16 * k - 14 * g)
    q = key(t, (0, 0), (.13, 1, 'snap')); L = mixl(UPC, SHOT, q) if t < .17 else mixl(SHOT, HOME, key(t, (.17, 0), (.29, 1, 'ease'))) if t < .45 else mixl(HOME, LOLL, ramp(t, .5, .8)); L[1][0] -= 20 * g * (t < .45); tongue(p, L)


f.clip('do_bite', .85, fn=do_bite, events=dict(strike=.14, shut=.30, land=.24))


def chew(p, k, t, tr):
    c = np.sin(t * 34) * k; gate(p, AJAR * (1 - k) + 2.5 * max(0, c), -11 * k, 2 * tr); p.rot('body', -9 * k, 0, 3 * c * (1 - tr)); p.size('gut', 1 + k * (.40 + .06 * tr), 1 - .10 * k, 1 + .22 * k); p.squash('body', 1 - .06 * k); p.rot('lid', 12 + 34 * k); p.rot('low', -8 - 26 * k); p.rot('eye', -4 * k); [p.move(b, y=.0) for b in ('eye',)]


def tell_spit(p, t, u): k = key(t, (0, 0), (.42, 1, 'back')); chew(p, k, t, np.sin(t * 70) * ramp(t, .4, .5) * (1 - ramp(t, .6, .72))); tongue(p, LOLL, HOME, np.clip(key(t, (0, 0), (.15, 1)), 0, 1)); p.size('shoe', 1 - .9 * ramp(t, .1, .3))  # noqa: E302,E704


f.clip('tell_spit', .75, fn=tell_spit, events=dict(shut=.12))


def do_spit(p, t, u):
    k = key(t, (0, 1), (.08, 0, 'snap')); g = key(t, (0, 0), (.09, 1, 'snap'), (.24, .8), (.6, 0)); gate(p, key(t, (0, 0), (.08, 112, 'out'), (.30, 124), (.48, 60), (.8, AJAR)), -11 * k + 17 * g); p.rot('body', -9 * k + 13 * g); p.move('root', z=.16 * g); p.size('gut', 1 + .40 * k - .20 * g, 1 - .10 * k, 1 + .22 * k - .1 * g); p.squash('body', 1 - .06 * k + .05 * g); tongue(p, HOME, (1.0, [-6, -6, 10, 26, 30, -20, -30], [0] * 7, .05, 1.), g) if t < .3 else tongue(p, (1.0, [-6, -6, 10, 26, 30, -20, -30], [0] * 7, .05, 1.), LOLL, ramp(t, .3, .75)); p.rot('lid', 12 + 34 * k - 26 * g); p.rot('low', -8 - 26 * k + 12 * g); p.size('shoe', .1 + .9 * ramp(t, .55, .8))


f.clip('do_spit', .8, fn=do_spit, events=dict(open=.05, fire=.09))

# ---- hits and points
f.hit('door', 'box', (.50, 1.94, .11), (-.24, .02, 0), 'armor'); f.hit('body', 'box', (.52, 2.02, .44), (0, 1.0, -.04)); f.hit('t4', 'sphere', .22, (0, 0, .0), 'weak', 'open'); f.hit('t2', 'sphere', .22, (0, 0, 0), 'weak', 'open'); f.hit('t6', 'sphere', .20, (0, 0, .05), 'weak', 'open'); f.hit('eye', 'sphere', .15, (0, 0, .02), 'weak', 'open'); f.hit('gut', 'box', (.44, 1.30, .20), (0, 0, .15), 'soft', 'open')
f.point('mouth', 'body', (0, .85, .26), model=True); f.point('tongue', 't6', (0, 0, .15)); f.point('eye', 'eye', (0, 0, .12))

if __name__ == '__main__': f.main()

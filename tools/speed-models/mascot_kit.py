"""Warp Speed 0.3.0 mascots: wardrobe, faces and print-shop paint shared by the 31 outfits that replace the models of 0.1 and 0.2.

Every mascot is the creature drawn in tools/speed-outfits/faces.py, sculpted with the boss kit (boss_kit.py, boss_base.py) and painted
like the rest of the game: flat inks, halftone shadows, ink lines, a pattern down the limbs and the creature's face on back and chest.
A surface says what it is through its data: col (a palette name), pat (limb pattern), glow, metal, line (ink along its edges), print.
Axes: metres, +x right, +z front (limbs: front is -z, y runs toward the hand or foot)."""
import sys, os
import numpy as np
from boss_base import *
from boss_base import _edge
import boss_kit as B
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'speed-outfits'))
B.LOD = .62
INK, PAPER = col('#17111C'), col('#F1E7D0')
ident = lambda k: float(sum(map(ord, k)) % 97)

# ------------------------------------------------------------------ bodies
YS = [.86, .93, 1.02, 1.12, 1.22, 1.32, 1.40, 1.46, 1.50]
def _body(w, f, b): return Loft(YS, np.array([.166, .168, .156, .160, .180, .194, .194, .174, .120]) * w, np.array([.108, .110, .106, .116, .130, .132, .118, .094, .074]) * f, np.array([.112, .115, .110, .115, .124, .128, .122, .106, .084]) * b, 2.5, -.004)
BODY = dict(slim=_body(.90, .92, .94), mid=_body(1, 1, 1), heavy=_body(1.17, 1.26, 1.10))
def grow(T, o): return Loft(T.ys, T.W + o, T.F + o, T.B + o, float(T.e), T.cz)
D = lambda col='main', **k: dict(col=col, **k)

def front(T, x, y, off=0.):
    w, f, e = np.interp(y, T.ys, T.W), np.interp(y, T.ys, T.F), float(T.e); z = f * (1 - min(abs(x) / w, .97) ** e) ** (1 / e); return V3(x, y, z + off + np.interp(y, T.ys, T.cz))

def shirt(T, c='shirt', pr=True, y0=.86): return [T.sweep('Jacket', 'cloth', nu=44, nv=28, mod=lambda th, q: .004 * fold(th, .9 + .6 * q, 6, 1.3, 3), data=D(c, print='chest' if pr else None, ts=1.25))]
def closed(T, c='main', y0=.93, off=.012, puff=0, back=True, **k):
    G = grow(T, off); y = lambda q: y0 + (1.50 - y0) * q
    m = (lambda th, q: puff * (np.abs(np.sin(PI * q * 6.0)) ** .55 - .5)) if puff else (lambda th, q: .006 * fold(th, y(q), 6, 1.3, 5))
    out = [G.sweep('Jacket', 'cloth', nu=48, nv=44 if puff else 30, y0=y0, mod=m, data=D(c, print='back' if back == 'only' else 'both' if back else 'chest', ts=1.35, **k))]
    out.append(strap(lambda t: G.surf(2 * PI * t, y0 + .012 + 0 * t, .006), radial, .020, .006, 'Jacket', 'band', ring=True, nu=8, nv=44, data=D('trim2'))); return out
def opened(T, c='main', gap=.44, y0=.94, off=.016, lapel='trim2', hem=None, zipper=True, **k):
    out = [T.wrap(PI / 2 - gap, PI / 2 + gap - 2 * PI, y0, 1.475, off, 'Jacket', 'cloth', h=.005, nu=72, nv=26, relief=lambda s, t: .006 * fold(2 * PI * s, .94 + .5 * t, 6, 1.4, 7), t0=hem or 0., data=D(c, print='back', two=False, ts=1.35, **k))]
    for sd in (-1, 1):
        if lapel: out.append(T.wrap(PI / 2 + sd * (gap - .06), PI / 2 + sd * (gap + .46), 1.16, 1.475, off + .008, 'Jacket', 'flat', h=.004, s1=lambda v: .10 + .90 * v ** .8, nu=14, nv=14, data=D(lapel, line=.004)))
        if zipper: out.append(strap([T.surf(PI / 2 + sd * gap, y, off + .004) for y in np.linspace(y0 + .01, 1.45, 9)], radial, .006, .004, 'Jacket', 'zip', nv=20, nu=8, data=D('metal', metal=1.)))
    return out
def bib(T, c='main'):
    out = [T.wrap(PI / 2 + .62, PI / 2 - .62, .93, 1.325, .014, 'Jacket', 'cloth', h=.005, nu=30, nv=22, dome=lambda s, v: .008, data=D(c, print='bib', line=.005, ts=1.3))]
    for sd in (-1, 1):
        out.append(strap([front(T, sd * .085, 1.30, .020), front(T, sd * .100, 1.40, .018), T.surf(.62 if sd > 0 else PI - .62, 1.487, .016), V3(sd * .085, 1.44, -.128), V3(sd * .035, 1.22, -.150), V3(-sd * .05, .97, -.138)], lambda P: P * [1, .6, 1] - [0, .72, 0], .017, .004, 'Jacket', 'flat', nv=34, nu=8, data=D(c, line=.0)))
        p = front(T, sd * .085, 1.302, .026); out.append(lathe(p, (0, 0, 1), [(0, .002), (0, .017), (.004, .017), (.006, .012), (.006, .001)], 'Jacket', 'pin', nu=14, data=D('metal', metal=1.)))
    return out
def tails(c='main', y1=.46, gap=.50, w=1.0, flare=.10, n=1, hem=.10, lining='trim', seed=3, **k):
    """coat skirts that hang from the belt; n > 1 cuts them into panels"""
    H = Loft([y1, .70, .86, .95], [.168 * w + flare, .182 * w + flare * .45, .178 * w, .176 * w], [.12 + flare, .125 + flare * .4, .122, .120], [.13 + flare, .135 + flare * .4, .128, .126], 2.3, -.004); out = []
    for i in range(n):
        a, b = PI / 2 - gap - (2 * PI - 2 * gap) * i / n, PI / 2 - gap - (2 * PI - 2 * gap) * (i + .985) / n
        out.append(H.wrap(a, b, .945, y1, .012, 'Belt', 'cloth', h=.004, nu=max(14, 56 // n), nv=20, t1=ragged(max(5, 25 // n), hem, seed + i), relief=lambda s, t: .020 * np.clip(t, 0, 1) * (pleat(s, t, max(3, 13 // n), seed) - .5), data=D(c, two=True, inside=lining, line=.004, **k)))
    return out
def collar(c='trim2', h=.10, r=(.082, .128), gap=.5, part='Jacket', rag=0., lean=.0, y=1.462, line=.004, **k):
    a = lambda s: PI / 2 + gap + (2 * PI - 2 * gap) * s; R = lambda t: r[0] + (r[1] - r[0]) * t
    return [Sheet(lambda s, t: np.stack([R(t) * 1.12 * np.cos(a(s)), y + h * t + lean * t * np.sin(a(s)), R(t) * np.sin(a(s)) - .008], -1), .006, part, 'flat', t1=ragged(15, rag, 4) if rag else 1., nu=36, nv=10, flip=-1, data=D(c, two=True, line=line, **k))]
def hooddown(c='main'): return [tube(lambda t: V3(0, 1.485, -.030) + np.stack([.128 * np.cos(PI + PI * A_(t)), -.018 * np.sin(PI * A_(t)), .115 * np.sin(PI + PI * A_(t))], -1), A=interp([0, .5, 1], [.026, .052, .026]), Bp=interp([0, .5, 1], [.024, .040, .024]), nu=16, nv=26, ref=(0, 1, 0), part='Jacket', tag='cloth', mod=lambda th, q: .005 * fold(th, q * .3, 9, 1.6, 9), data=D(c))]
def cords(T, c='paper'): return [tube(polyline([front(T, s * .035, 1.462, .020), front(T, s * .045, 1.40, .034), front(T, s * .040, 1.31 - .02 * s, .030)], 2), A=.0050, nu=6, nv=12, part='Jacket', tag='flat', data=D(c)) for s in (-1, 1)]
def pocket(T, c='main'): return [T.wrap(PI / 2 + .62, PI / 2 - .62, .975, 1.095, .030, 'Jacket', 'flat', h=.004, s0=lambda v: .16 * v, s1=lambda v: 1 - .16 * v, nu=22, nv=9, dome=lambda s, v: .012, data=D(c, line=.004))]
def pads(c='trim', r=(.082, .050, .082), y=1.455, x=.196, spikes=3, sc='metal', L=.07, rows=1, metal=0., **k):
    out = []
    for sd in (-1, 1):
        ax = nrm3(V3(sd * .55, 1, 0)); out.append(ellipsoid((sd * x, y, -.004), r[0], r[1], r[2], axis=ax, nu=20, nv=12, part='Jacket', tag='flat', data=D(c, metal=metal, **k)))
        for j in range(rows):
            for i in range(spikes):
                f = (i - (spikes - 1) / 2) * .62; d = nrm3(V3(sd * (.75 + .3 * j), 1 - .45 * j, 1.35 * f)); out.append(spike(V3(sd * x, y, -.004) + d * r[1] * 1.05, d, L, .015, 'Jacket', 'flat', nu=8, data=D(sc, metal=1. if sc == 'metal' else 0.)))
    return out
def chain_(T, c='metal'): return []
def badge(T, c='accent', x=.085, y=1.365, r=.026): p = front(T, x, y, .020); return [lathe(p, nrm3(V3(x * 2.2, .05, 1)), [(0, .002), (0, r), (.005, r), (.008, r * .7), (.009, .001)], 'ChestPlate', 'badge', nu=18, data=D(c, ts=1.8))]
def hips(c='legs', belt='trim', buckle='metal', w=1., studs=True):
    H = Loft([.76, .80, .86, .93, .975], np.array([.07, .14, .176, .180, .176]) * w, np.array([.08, .110, .120, .120, .116]) * (.5 + .5 * w), np.array([.09, .125, .132, .130, .124]) * (.5 + .5 * w), 2.4, -.004)
    out = [H.sweep('Belt', 'cloth', cap=(.02, .01), capfrac=(.12, .06), nu=40, nv=16, mod=lambda th, q: .004 * fold(th, .76 + .2 * q, 8, 1.4, 15), data=D(c))]
    if belt: out.append(strap(lambda t: H.surf(2 * PI * t, .930 + 0 * t, .010), radial, .023, .006, 'Belt', 'belt', ring=True, nu=8, nv=44, data=D(belt, studs=studs)))
    if buckle: out.append(lathe(H.surf(PI / 2, .930, .014), (0, 0, 1), [(0, .002), (0, .036), (.006, .038), (.012, .034), (.013, .026), (.010, .024), (.010, .001)], 'Belt', 'buckle', nu=26, data=D(buckle, metal=1. if buckle == 'metal' else 0., ts=1.7)))
    return out
def pouch(c='trim2', a=.12, y=.862, s=(.056, .120, .095), w=1.):
    H = Loft([.76, .95], [.18 * w, .18 * w], [.12, .12], [.13, .13], 2.4, 0); return [box(H.surf(a, y, .034), s, rot((0, 1, 0), -np.degrees(a) + 6), 'Belt', 'flat', ex=5, nu=16, nv=9, data=D(c, flap=True))]

# ------------------------------------------------------------------ limbs (right side; mirrored by finish())
def arms(c='main', c2=None, up=(.066, .070, .066, .060), lo=(.063, .066, .054, .045), cuff='trim2', pat=None, puff=0., f=.006, cw=.40, cr=.060):
    m = (lambda n: lambda th, y, q: puff * (np.abs(np.sin(PI * q * n)) ** .55 - .4)) if puff else (lambda n: lambda th, y, q: f * fold(th, y, 8, 1.4, n)); c2 = c2 or c
    out = [limb('RUpperArm', up, tag='cloth', folds=m(3), nv=26 if puff else 20, data=D(c, pat=pat)), limb('RForearm', lo, tag='cloth', folds=m(3), nv=24 if puff else 18, data=D(c2, pat=pat))]
    if cuff: out.append(limb_wrap('RForearm', lambda t: cr - .005 * t, 0, 2 * PI, .06, .06 + cw, 'flat', h=.004, nu=26, nv=8, pv=6, flip=1, data=D(cuff, line=.004)))
    return out
def legs(c='legs', c2=None, th=(.092, .096, .088, .076), sh=(.074, .078, .070, .064), pat=None, f=.008, knee=None, puff=0., kr=.086):
    m = (lambda n: lambda a, y, q: puff * (np.abs(np.sin(PI * q * n)) ** .55 - .4)) if puff else (lambda n: lambda a, y, q: f * fold(a, y, 5.5, 1.4, n)); c2 = c2 or c
    out = [limb('RThigh', th, tag='cloth', folds=m(4), nu=30, nv=28 if puff else 22, data=D(c, pat=pat)), limb('RShin', sh, tag='cloth', folds=m(4), nu=30, nv=28 if puff else 22, data=D(c2, pat=pat))]
    if knee: out.append(limb_wrap('RShin', lambda t: kr + 0 * t, PI * .14, PI * .86, -.50, -.10, 'flat', h=.005, nu=18, nv=12, pv=4, pu=6, flip=1, dome=lambda s, v: .016 * np.sin(PI * v), data=D(knee, line=.005)))
    return out
def boots(c='boot', sole='sole', width=1.25, chunky=1.25, shaft=.15, curl=0., heel=0., toe=0., s=.018, toecap='trim', cuff=None, laces='paper'):
    out = boot(width, chunky, shaft, toe, .044 * min(1.2, width), heel, sole=s, curl=curl, nu=24, bands=((.80, 1., .004, 'boot_cap', 0),) if toecap else ())
    for q in out: q.data = dict(q.data or {}, col=sole if q.tag.endswith('sole') else toecap if q.tag == 'boot_cap' else c, lace=laces if q.tag == 'boot_shaft' else None)
    if cuff:
        o = V3(.13, .08 + shaft, .0); out.append(strap(lambda t: o + np.stack([.066 * width * np.cos(2 * PI * A_(t)), 0 * A_(t), .070 * np.sin(2 * PI * A_(t))], -1), radial, .020, .008, 'RBoot', 'flat', ring=True, nu=8, nv=26, data=D(cuff)))
    return out
def ring(part, y, r, c, w=.010, h=.006, **k): L = LIMB[part[1:]][1]; return strap(lambda t: np.stack([r * np.cos(2 * PI * A_(t)), 0 * A_(t) + y * L, r * np.sin(2 * PI * A_(t))], -1), radial, w, h, part, 'flat', ring=True, nu=8, nv=24, data=D(c, **k))
def leaf(p, d, n, L, W, part, c, curl=0., tip=1., nu=9, nv=9, h=.003, **k):
    """a feather, fin, leaf or flame: starts at p, runs along d, its face looks along n"""
    p, d = A_(p, float), nrm3(A_(d, float)); n = nrm3(A_(n, float) - d * (A_(n, float) @ d)); e = np.cross(d, n); prof = lambda t: np.sin(PI * np.clip(.16 + .84 * np.clip(t, 0, 1) ** (.80 * tip), 0, 1)) ** .75 + .03
    k.setdefault('line', .0035); return Sheet(lambda s, t: p + d * L * A_(t)[..., None] + n * (curl * L * A_(t) ** 2)[..., None] + e * ((A_(s) - .5) * W * prof(t))[..., None], h, part, 'flat', nu=nu, nv=nv, data=D(c, two=False, **k))
def feathers(part, c, rows=((-.30, 5, .11), (.02, 5, .10)), W=.050, r=.062, span=(-.9, .9), c2=None, curl=.25):
    out = []; L0 = LIMB[part[1:]][1]
    for j, (y, n, L) in enumerate(rows):
        for i in range(n): a = span[0] + (span[1] - span[0]) * (i + .5) / n; d = limb_dir(a); out.append(leaf(limb_pt(part, a, y, r), V3(d[0] * .42, 1, d[2] * .42), d, L, W, part, c2 if c2 and (i + j) % 2 else c, curl, nu=8, nv=7))
    return out
def tuft(points, L, r, part, c, seed=0, **k):
    g = np.random.default_rng(seed); return [spike(p, nrm3(A_(d) + g.normal(0, .12, 3)), L * g.uniform(.8, 1.2), r, part, 'flat', nu=6, nv=3, data=D(c, **k)) for p, d in points]
def tail(pts, A, c, pat=None, nv=44, **k): return [tube(polyline(pts, 3), A=interp(np.linspace(0, 1, len(A)), A), nu=16, nv=nv, part='Belt', tag='tail', data=D(c, pat=pat, **k))]

# ------------------------------------------------------------------ heads
class Head(Loft):
    """rows like Loft; at(x, y) is the point on the front, with its normal. mouth = dict(w, y, s1, s2): corners at height y, lips hang s1 / s2 below."""
    mouth = None
    def at(self, x, y, off=0.):
        g = lambda X, Y: np.interp(Y, self.ys, self.F) * max(1e-6, 1 - min(abs(X) / np.interp(Y, self.ys, self.W), .985) ** float(self.e)) ** (1 / float(self.e)) + np.interp(Y, self.ys, self.cz)
        e = .004; n = nrm3(V3(-(g(x + e, y) - g(x - e, y)) / 2 / e, -(g(x, y + e) - g(x, y - e)) / 2 / e, 1)); return V3(x, y, g(x, y)) + n * off, n
    def lip(self, x, k): m = self.mouth; return m['y'] - m[k] * (1 - np.clip(np.abs(A_(x)) / (m['w'] / 2), 0, 1) ** 2)
    def inside(self, x, y, soft=.003):
        if not self.mouth: return np.zeros(np.shape(x))
        return smooth(-soft, soft, self.lip(x, 's1') - y) * smooth(-soft, soft, y - self.lip(x, 's2')) * (np.abs(x) < self.mouth['w'] / 2)
    def skin(self, c='a', nu=60, nv=48, relief=None, tag='skin', deep=.022, **k):
        y0, y1 = self.ys[0], self.ys[-1]
        def mod(th, q):
            y = y0 + (y1 - y0) * q; cx, sz = superellipse(th, float(self.e)); o = -deep * self.inside(np.interp(y, self.ys, self.W) * cx, y, .008) * (sz > 0); return o + (relief(th, y) if relief else 0)
        return [self.sweep('AvatarHead', tag, cap=(.004, .004), capfrac=(.03, .03), nu=nu, nv=nv, mod=mod, data=D(c, head=self, ts=1.7, **k))]
    def teeth(self, n=7, L=.05, r=.014, c='paper', low=True, up=True, big=(1., .55), lean=.18, flat=1.):
        out = []; w = self.mouth['w']
        for k, sgn, on, m, sh in (('s1', -1, up, n, .5), ('s2', 1, low, n - 1, .5)):
            if not on: continue
            for i in range(m):
                x = -w / 2 + w * (i + sh) / m; q = 1 - abs(x) / (w / 2); P, N = self.at(x, float(self.lip(x, k)), -.002); LL = L * (big[1] + (big[0] - big[1]) * q) * (1 if sgn < 0 else .82)
                room = abs(float(self.lip(x, 's1') - self.lip(x, 's2'))); LL = min(LL, room * .80); d = nrm3(V3(0, sgn, 0) + N * lean); out.append(cone(P - d * r * .4, P + d * LL, r, .0008, flat=flat, nu=8, nv=4, part='AvatarHead', tag='flat', data=D(c, tooth=True)))
        return out
def ball(cy, ry, W, F, Bk=None, p=2.2, n=15, cz=0., shape=None, e=2.1):
    a = np.linspace(-PI / 2, PI / 2, n); t = np.linspace(0, 1, n); r = np.maximum(np.abs(np.cos(a)) ** (2 / p), .10); t = (np.sin(a) + 1) / 2; m = np.ones(n) if shape is None else np.array([shape(q) for q in t]); return Head(cy + ry * np.sin(a), W * r * m, F * r * m, (Bk or F) * r * m, e, cz)
def neck(c='ink', r=.056): return [Loft([1.40, 1.50, 1.60], [r + .012, r, r + .006], [r + .010, r, r + .006], [r + .012, r, r + .006], 2., -.010).sweep('AvatarHead', 'flat', nu=20, nv=6, data=D(c))]
def eye(H, x, y, r, ball_='paper', pupil='ink', kind='dot', look=(0., 0., 1.), sunk=.30, rim='ink', glow=.22, size=.46, both=True, pt=None):
    out = []
    for sd in ((-1, 1) if both else (1,)):
        P, N = pt(sd) if pt else H.at(sd * x, y); c = P - N * r * sunk; l = nrm3(V3(look[0] * sd, look[1], look[2]) + N * .35)
        out.append(ellipsoid(c, r, r, r, axis=(0, 1, 0), nu=22, nv=16, part='AvatarHead', tag='eye', data=dict(col=ball_, pupil=pupil, kind=kind, c=c, look=l, r=r, glow=glow, size=size, ts=2.4)))
        if rim:
            q = P + N * r * (.10 - .0 * sunk); R = r * np.sqrt(max(.05, 1 - (sunk + .10) ** 2)) + .001; e1 = nrm3(np.cross([0, 1., 0], N)); e2 = np.cross(N, e1)
            out.append(tube(lambda t, q=q, e1=e1, e2=e2, R=R: q + e1 * (R * np.cos(2 * PI * A_(t)))[..., None] + e2 * (R * np.sin(2 * PI * A_(t)))[..., None], A=max(.0045, r * .15), ring=True, ref=N, nu=8, nv=26, part='AvatarHead', tag='flat', data=D(rim)))
    return out
def brow(H, x, y, w=.085, tilt=18, h=.022, d=.020, c='ink', off=.012, both=True):
    out = []
    for sd in ((-1, 1) if both else (1,)):
        P, N = H.at(sd * x, y, off); e2 = nrm3(V3(0, 1, 0) - N * N[1]); e1 = np.cross(e2, N); a = np.radians(tilt * sd); X = e1 * np.cos(a) + e2 * np.sin(a); Y = np.cross(N, X); out.append(box(P, (h, d, w), np.stack([Y, N, X], 1), 'AvatarHead', 'flat', ex=5., nu=10, nv=8, data=D(c)))
    return out
def horn(p, pts, r, c, part='AvatarHead', flat=1., nu=12, nv=16, tip=.10, **k):
    p = A_(p, float); P = [p] + [p + A_(q, float) for q in pts]; return tube(polyline(P, 2), A=interp([0, .6, 1], [r, r * .62, r * tip]), Bp=interp([0, .6, 1], [r * flat, r * .62 * flat, r * tip * flat]), nu=nu, nv=nv, part=part, tag='flat', data=D(c, **k))
def pair(f): return [q for sd in (-1, 1) for q in (lambda r: r if isinstance(r, list) else [r])(f(sd))]
def flame(p, L, W, part='AvatarHead', c='fire', d=(0, 1, 0), n=5, glow=.55):
    """a flame of crossed leaves"""
    out = []
    for i in range(n): a = PI * i / n; out.append(leaf(A_(p, float), A_(d, float) + .10 * V3(np.sin(a * 5), 0, np.cos(a * 3)), V3(np.cos(a), 0, np.sin(a)), L * (1 if i % 2 == 0 else .78), W, part, c, .06 * (-1) ** i, tip=1.35, grad=True, glow=glow, line=0.))
    return out
def finish(S, R): return S + mirrored(R)

# ------------------------------------------------------------------ paint
def halftone(u, v, cell, tone, soft=.10):
    a, b = (u + v) * .7071 / cell, (u - v) * .7071 / cell; d = np.hypot(a - np.floor(a) - .5, b - np.floor(b) - .5); r = np.sqrt(np.clip(tone, 0, 1)) * .74; return smooth(r + soft, r - soft, d) * (tone > .02)
H01 = lambda q: np.clip(q + .5, 0, 1)
def plane(P, N): x, y, z = np.abs(N[..., 0]), np.abs(N[..., 1]), np.abs(N[..., 2]); return np.where((x > z) & (x > y), P[..., 2], P[..., 0]), np.where((y > x) & (y > z), P[..., 2], P[..., 1])
FACE = {}
def face_art(name, inks):
    if name not in FACE:
        from faces import face_print; FACE[name] = face_print(dict(name=name, face=list(inks)), 1024).astype(np.float32) / 255
    return FACE[name]
def stamp(c, art, cx, cy, w, m, flip=1, sq=.92):
    from scipy.ndimage import map_coordinates
    px, py = (c.x * flip - cx) / w + .5, .5 - (c.y - cy) / (w * sq); ok = (m > 0) & (px > 0) & (px < 1) & (py > 0) & (py < 1)
    if not ok.any(): return
    s = np.zeros(c.x.shape + (4,)); s[ok] = np.stack([map_coordinates(art[..., i], [py[ok] * 1023, px[ok] * 1023], order=1) for i in range(4)], 1); a = s[..., 3:]; c.albedo = c.albedo * (1 - a) + s[..., :3] * a; c.smooth = c.smooth * (1 - a[..., 0]) + .30 * a[..., 0]; c.height += a[..., 0] * .0006
def pattern(kind, a, y, seed=0):
    """0..1 mask on a limb: a = angle round it, y = metres along it"""
    H = lambda q, k=60: np.clip(q * k + .5, 0, 1); near = np.minimum(np.abs(a), PI - np.abs(a))
    if kind == 'stripes': return H(np.sin(y * 74 + np.sin(a * 2) * .9) - .15, 12)
    if kind == 'tiger': return H(np.sin(y * 70 + 2.6 * np.abs(np.sin(a * .5 + .4))) - .05 - 1.0 * np.abs(np.cos(a * .5 + .4)) ** 2, 10)
    if kind == 'checker': return H(np.sin(y * 46) * np.sin(a * 3), 14)
    if kind == 'scales': r = np.floor(y / .044); cx = np.mod(a / (2 * PI) * 7 + .5 * np.mod(r, 2), 1) - .5; cy = np.mod(y / .044, 1); return H(.075 - np.abs(np.hypot(cx * 1.05, cy) - .74), 16)
    if kind == 'bolts': q = np.mod(y * 6.4 + .30 * np.floor(np.mod(a * 1.5, 2)), 1); t = np.abs(np.mod(a * 1.5, 1) - .5); return H(.17 - np.abs(q - .5 + (t - .25) * 1.0), 26)
    if kind == 'flames': return H(y - .02 + .10 * np.abs(np.mod(a * 1.27, 1) * 2 - 1) ** 1.5 * (1 + .4 * np.sin(np.floor(a * 1.27) * 5)), 130)
    if kind == 'rings': return H(np.sin(y * 66) - .05, 12)
    if kind == 'dots': r = np.floor(y / .052); cx = np.mod(a / (2 * PI) * 6 + .5 * np.mod(r, 2), 1) - .5; cy = np.mod(y / .052, 1) - .5; return H(.27 - np.hypot(cx, cy), 14)
    if kind == 'bones': t = np.clip(np.abs(y) / .16, 0, 1); w = .34 + .42 * smooth(.62, .92, t); f = np.abs(np.mod(a + PI / 2 + PI, 2 * PI) - PI); return H(w - f, 14) * H(1.02 - t, 60)
    if kind == 'plaid':       # thin and thick lines both ways, darker where they cross
        ln = lambda q: np.maximum(H(.20 - np.abs(q - .5), 14) * .55, H(.030 - np.abs(q - .84), 26)); u, w = ln(np.mod(a * 1.273, 1)), ln(np.mod(y / .085, 1)); return np.clip(1 - (1 - u) * (1 - w), 0, 1)
    if kind == 'wood': return H(np.sin(a * 9 + 1.6 * np.sin(y * 9 + a * 2)) - .80, 7) * .55
    return np.zeros(np.shape(y))

def paint_with(PAL, name, inks, detail=None, pcol='pat'):
    get = lambda k: PAL[k] if k in PAL else dict(ink=INK, paper=PAPER, hot=col('#F0461D'), metal=V3(.80, .80, .84))[k]
    def paint(c):
        d = c.data; k = d.get('col', 'main'); base = get('b' if k == 'fire' else k); n = c.n(14, 3, 3); c.put(c.ones, tx(A_(base)) * (.95 + .10 * n[..., None]), 0., .34); limb_ = c.part[1:] in LIMB
        if d.get('metal'): c.metal[:] = .55 * d['metal']; c.smooth[:] = .62
        if k == 'fire': g = np.clip(getattr(c, 'v01', c.v), 0, 1); e = c.n(30, 2, 4) * .16 - .08; q1, q2 = smooth(.16, .34, g + e)[..., None], smooth(.56, .74, g + e)[..., None]; c.albedo = (A_(get('c')) * (1 - q1) + A_(get('b')) * q1) * (1 - q2) + A_(get('hot')) * q2
        if d.get('inside') and hasattr(c, 'front'): c.put(~c.front, get(d['inside']))
        if d.get('pat'):
            a = np.arctan2(c.z, c.x * (c.side or 1)) if limb_ else c.u * 2 * PI; y = c.y if limb_ else c.vv; c.put(pattern(d['pat'], a, y), get(pcol))
        if c.tag == 'skin' and d['head'].mouth:
            H, m = d['head'], d['head'].mouth; f = c.z > np.interp(c.y, H.ys, H.cz); i = H.inside(c.x, c.y) * f; o = np.clip(H.inside(c.x * .93, c.y, .012) + H.inside(c.x * .93, c.y + .009, .003) + H.inside(c.x * .93, c.y - .009, .003), 0, 1) * f; c.put(smooth(.2, .5, o), INK, 0, .5)
            if m.get('glow'):       # a fire inside: tongues of yellow and orange in front of the red
                t = np.clip((c.y - m['y'] + m['s2']) / max(1e-6, m['s2'] - m['s1']), 0, 1); w = np.sin(c.x * 95) * .16 + np.sin(c.x * 41 + 2) * .16; c.put(i, get('hot')); c.put(i * H01((.72 + w - t) * 9), get('b')); c.put(i * H01((.36 + w * .8 - t) * 9), get('c')); c.emis += c.albedo * (i * .85)[..., None]
            else: c.put(i, col('#2B0A18'), 0, .6); tg = i * smooth(.0, .004, .32 * (m['s2'] - m['s1']) - np.hypot(c.x * .55, c.y - H.lip(0, 's2') - .004)); c.put(tg, get(m.get('tongue', 'tongue')), 0, .6)
        if detail: detail(c, get)
        if c.tag == 'eye':
            q = nrm3(c.P - d['c']); L = A_(d['look']); e1 = nrm3(np.cross([0, 1., 0], L)); e2 = np.cross(L, e1); a, b, f = q @ e1, q @ e2, q @ L; s = d['size']; pc = get(d['pupil'])
            if d['kind'] == 'record':
                r = np.hypot(a, b); c.put(c.ones, INK, 0, .62); c.put((np.mod(r * 9, 1) < .22) * (r > .45), V3(.27, .24, .33)); c.put((r < .42) * (f > 0), get(d['col'])); c.emis += A_(get(d['col'])) * ((r < .42) * (f > 0) * .35)[..., None]; c.put((r < .09) * (f > 0), INK)
            elif d['kind'] == 'compound': r = halftone(a * 1.0, b, .19, .42 * c.ones); c.put(r, A_(get(d['col'])) * .45); c.emis += A_(get(d['col'])) * .10
            else:
                r = np.hypot(a / (.40 if d['kind'] == 'slit' else 1), b / (1.5 if d['kind'] == 'slit' else 1)); c.emis += A_(get(d['col'])) * (d['glow'] * (f > 0))[..., None]; m = smooth(s + .03, s - .03, r) * (f > 0)
                if d['kind'] == 'iris': i = smooth(s * 1.75 + .02, s * 1.75 - .02, np.hypot(a, b)) * (f > 0); c.put(i, get(pcol)); c.put(i * smooth(s * 1.62, s * 1.70, np.hypot(a, b)), INK); c.emis = c.emis * (1 - i[..., None]) + A_(get(pcol)) * (i * .35)[..., None]
                c.put(m, pc, 0, .7); c.emis *= (1 - m)[..., None]
            hl = smooth(.17, .13, np.hypot(a + .30, b - .34)) * (f > 0); c.put(hl, V3(1, 1, 1), 0, .5); c.emis += (hl * .3)[..., None]; c.smooth[:] = .72
        if d.get('print') and name:
            art = face_art(name, inks); f, bk = c.N[..., 2] > .10, c.N[..., 2] < -.10
            if d['print'] in ('chest', 'both'): stamp(c, art, 0, 1.262, .30, f * 1.)
            if d['print'] == 'bib': stamp(c, art, 0, 1.165, .20, f * 1.)
            if d['print'] in ('back', 'both'): stamp(c, art, 0, 1.235, .345, bk * 1., -1)
        if c.tag == 'badge': stamp_badge(c, get)
        if c.tag == 'belt' and d.get('studs'): w = c.s.metric_dims[0] / 2; q = np.hypot(np.mod(c.vv, .036) - .018, np.mod(c.uu, w) - w / 2); c.put(q < .0075, V3(.86, .84, .80), .5, .6, h=.0015); c.put((q >= .0075) * (q < .0095), INK)
        if c.tag == 'buckle': r = np.hypot(c.x, c.y - .930); c.put((r < .024), INK); c.put(np.abs(r - .029) < .0015, INK); z = np.abs(np.mod(c.x * 1.0 - np.sign(c.y - .930) * .006, 9) - 0) if False else np.abs(c.x + .004 - np.where(c.y > .930, .008, 0) + (c.y - .930) * .55); c.put((z < .0055) * (r < .019), get('accent')); c.emis += A_(get('accent')) * ((z < .0055) * (r < .019) * .3)[..., None]
        if d.get('flap'): c.put(np.abs(c.y - .885) < .003, INK, h=-.001); c.put(np.hypot(c.y - .872, 0) < 0, INK)
        if d.get('lace'): x, y = c.x - .13 * np.sign(c.side or 1) * (1 if True else 0), c.y; f = (c.N[..., 2] > .45); z = np.minimum(np.abs(np.mod(y, .030) - .015 - .35 * x), np.abs(np.mod(y, .030) - .015 + .35 * x)); c.put(f * (np.abs(x) < .030) * (z < .0034) * (y > .10), get(d['lace']), h=.001)
        if c.tag == 'boot_sole': c.put(np.mod(c.z, .034) < .007, A_(get(k)) * .55, h=-.003)
        if c.tag == 'boot_foot' or c.tag == 'boot_cap': pass
        ln = d.get('line')
        if ln and hasattr(c, 's01'): e = border(c); c.put(smooth(ln + .0008, ln - .0008, e), INK, 0, .4)
        glow = d.get('glow', 0.)
        if glow: c.emis += c.albedo * glow
        # ink: halftone shadows where the body turns from the light, a line in the deepest creases, a paper glint on worn edges
        lit = np.clip(c.key * .85 + .18 * c.occ, 0, 1.2); tone = np.clip(.80 - 1.02 * lit, 0, .72) + np.clip(.55 - c.occ, 0, .5) * .5; u, v = plane(c.W, c.NW); sh = halftone(u, v, .0125 if c.part != 'AvatarHead' else .0105, tone * (1 - .8 * min(1, glow * 2)))
        dark = c.albedo * V3(.42, .32, .50) + V3(.02, 0, .04); em = np.clip(c.emis.max(-1) * 3, 0, 1); c.put(sh * (.88 - .26 * c.albedo.min(-1)) * (1 - em), dark); c.smooth *= (1 - .5 * sh)
        c.put(smooth(.16, .06, c.occ) * .8 * (1 - em), INK); c.put(smooth(60, 160, c.edge) * smooth(.52, .60, c.n(60, 3, 9)) * .55 * (1 - em), c.albedo * .4 + PAPER * .6)
    return paint
def stamp_badge(c, get): r = np.hypot(c.x - .085, c.y - 1.365); c.put(np.abs(r - .020) < .0016, INK); c.put((np.abs((c.x - .085) * 1.0) + np.abs(c.y - 1.365)) < .011, INK)

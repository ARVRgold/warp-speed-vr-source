"""NB3 pilot: N-space surfaces fitted to the turnaround silhouettes (front / side / back part masks).

Every surface is a punk_kitlib Sweep built in N-space metres (see nb3_source). Each carries:
  part   - the game part it is exported into (Jacket, Belt, LThigh, ...)
  data['labels'] - NB3 part labels its texture may be projected from
  data['texscale'] - atlas density weight
Part-local export transforms live in nb3_export.
"""
import numpy as np
from scipy import ndimage as ndi
import nb3_source as N
import punk_kitlib as K
from punk_kitlib import Sweep, loft_y, tube, cone, ellipsoid, polyline, axis_frame, line_center, interp, const

S = N.S
PI = np.pi


def Y(row): return (N.Y0 - np.asarray(row, float)) * S
def ROW(y): return N.Y0 - np.asarray(y, float) / S
def XF(col): return (N.CX_FRONT - np.asarray(col, float)) * S
def XB(col): return (np.asarray(col, float) - N.CX_BACK) * S
def ZS(col): return (N.CZ_SIDE - np.asarray(col, float)) * S


# ------------------------------------------------------------------ landmarks (N-space metres, avatar right side)
# measured in LOG.md "landmarks"; left side mirrors x.
SHOULDER = np.array([.202, Y(760), -.040])
ELBOW = np.array([.292, Y(1180), -.060])
WRIST = np.array([.367, Y(1480), .030])
HIP = np.array([.108, Y(1650), .005])
KNEE = np.array([.139, Y(2190), .000])
ANKLE = np.array([.171, .070, -.050])
HIP_Y, SHOULDER_Y = HIP[1], SHOULDER[1]
HEAD_Z = ZS((2484 + 2923) / 2)          # helmet centre in the side view at the eye row


def side(p, s):
    p = np.array(p, float); p[0] *= s; return p


# ------------------------------------------------------------------ silhouette sampling
_ids = None


def ids():
    global _ids
    if _ids is None: _ids = N.clean_ids()
    return _ids


def row_runs(view, labels, row, join=6):
    c0, c1 = N.THIRDS[{'front': 0, 'side': 1, 'back': 2}[view]]
    m = np.isin(ids()[int(round(row)), c0:c1], [N.L[l] for l in labels])
    if join: m = ndi.binary_closing(m, np.ones(join * 2 + 1, bool))
    return [(a + c0, b + c0) for a, b in N.runs(m)]


def run_through(view, labels, row, col, join=6, window=None):
    """the run containing col (or nearest to it), clipped to window=(lo, hi)."""
    rr = row_runs(view, labels, row, join)
    if not rr: return None
    best = min(rr, key=lambda r: 0 if r[0] <= col <= r[1] else min(abs(r[0] - col), abs(r[1] - col)))
    a, b = best
    if window: a, b = max(a, window[0]), min(b, window[1])
    return a, b


def smooth_profile(rows, vals, sigma=2.0):
    vals = np.asarray(vals, float); ok = np.isfinite(vals)
    if ok.sum() < 2: return vals
    vals = np.interp(np.arange(len(vals)), np.nonzero(ok)[0], vals[ok])
    vals = ndi.median_filter(vals, 5, mode='nearest')
    return ndi.gaussian_filter1d(vals, sigma, mode='nearest')


def profile_fn(ys, vals):
    """callable of t in [0,1] for a loft spanning ys[0] -> ys[-1]."""
    ys = np.asarray(ys, float); t = (ys - ys[0]) / (ys[-1] - ys[0])
    o = np.argsort(t)
    return interp(t[o], np.asarray(vals, float)[o])


def tagged(s, labels, texscale=1.0, **data):
    s.data.update(labels=list(labels), texscale=texscale, **data)
    return s


# ------------------------------------------------------------------ head
def helmet():
    rows = np.arange(176, 556, 6)
    xl, xr, zf, zb = [], [], [], []
    for r in rows:
        f = run_through('front', ['helmet'], r, N.CX_FRONT)
        s_ = run_through('side', ['helmet'], r, 2700)
        b = run_through('back', ['helmet'], r, N.CX_BACK)
        if f is None or s_ is None: xl.append(np.nan); xr.append(np.nan); zf.append(np.nan); zb.append(np.nan); continue
        w = (f[1] - f[0]) / 2 * S
        if b is not None: w = .5 * w + .5 * (b[1] - b[0]) / 2 * S
        xl.append(-w); xr.append(w); zf.append(ZS(s_[0])); zb.append(ZS(s_[1]))
    A = smooth_profile(rows, xr, 1.5)
    Zf = smooth_profile(rows, zf, 1.5); Zb = smooth_profile(rows, zb, 1.5)
    # the open lower rim: below the back rim (row ~500) only the chin bar remains
    cz = (Zf + Zb) / 2; Bp = (Zf - Zb) / 2
    ys = Y(rows)
    s = loft_y(ys[-1], ys[0], dict(A=profile_fn(ys[::-1], A[::-1]), Bp=profile_fn(ys[::-1], Bp[::-1]),
                                  Bn=profile_fn(ys[::-1], Bp[::-1]), ex=const(2.15)),
               cz=profile_fn(ys[::-1], cz[::-1]), cap=(.012, .019), capfrac=(.06, .16), nu=64, nv=44, tag='helmet',
               part='AvatarHead')
    return tagged(s, ['helmet'], 2.2)


def neck():
    y0, y1 = Y(705), Y(470)
    s = loft_y(y0, y1, dict(A=const(.062), Bp=const(.056), Bn=const(.060), ex=const(2.2)), cz=HEAD_Z - .03,
               cap=(.01, .01), capfrac=(.1, .1), nu=28, nv=10, tag='neck', part='AvatarHead')
    return tagged(s, ['skin', 'jacket'], .8)


# ------------------------------------------------------------------ torso (Jacket)
TORSO_ROWS = np.arange(612, 1476, 8)


def torso_cap(r):
    return float(np.interp(r, [600, 700, 950, 1100, 1110], [.215, .21, .21, .185, .26]))


def torso_profiles():
    hw, zf, zb = [], [], []
    for r in TORSO_ROWS:
        cap = torso_cap(r)
        if r < 690:  # collar and shoulder slope: union with the jetpack straps, no arms yet
            f = run_through('front', ['jacket', 'jetpack', 'skin'], r, N.CX_FRONT, join=40)
        else:
            f = run_through('front', ['jacket', 'jetpack', 'belt'], r, N.CX_FRONT, join=8)
        h = np.nan if f is None else min(cap, (f[1] - f[0]) / 2 * S)
        hw.append(h)
        rr = [x for x in row_runs('side', ['jacket', 'jetpack', 'belt'], r, join=12) if x[1] > 2440]
        fr = min(a for a, b in rr) if rr else np.nan
        c0 = N.THIRDS[1][0]
        m = np.isin(ids()[r, c0:2982], [N.L['jacket'], N.L['jetpack']])
        bk = c0 + np.nonzero(m)[0].max() if m.any() else np.nan
        zf.append(ZS(fr)); zb.append(ZS(bk))
    return smooth_profile(TORSO_ROWS, hw, 1.5), smooth_profile(TORSO_ROWS, zf, 1.5), smooth_profile(TORSO_ROWS, zb, 1.5)


def torso():
    hw, zf, zb = torso_profiles()
    ys = Y(TORSO_ROWS)[::-1]; hw = hw[::-1]; zf = zf[::-1]; zb = zb[::-1]
    cz = (zf + zb) / 2; bd = (zf - zb) / 2
    s = loft_y(ys[0], ys[-1], dict(A=profile_fn(ys, hw), Bp=profile_fn(ys, bd), Bn=profile_fn(ys, bd), ex=const(2.5)),
               cz=profile_fn(ys, cz), cap=(.02, .03), capfrac=(.04, .08), nu=72, nv=60, tag='torso', part='Jacket')
    return tagged(s, ['jacket', 'jetpack', 'belt', 'skin'], 1.25)


# ------------------------------------------------------------------ jetpack (Jacket)
def jetpack():
    out = []
    zb_back = ZS(2960)
    for sd in (-1, 1):
        x = sd * .100
        # tank: cylinder with domed ends, rows 650-1060
        t = loft_y(Y(1065), Y(655), dict(A=const(.052), Bp=const(.050), Bn=const(.050), ex=const(2.0)), cx=x,
                   cz=zb_back - .058, cap=(.012, .03), capfrac=(.08, .2), nu=28, nv=18, tag='tank', part='Jacket')
        out.append(tagged(t, ['jetpack'], 1.3))
        # exhaust bell, rows 1060-1300
        b = loft_y(Y(1300), Y(1055), dict(A=interp([0, .55, .8, 1], [.055, .043, .034, .036]),
                                          Bp=interp([0, .55, .8, 1], [.055, .043, .034, .036]),
                                          ex=const(2.0)), cx=x, cz=zb_back - .060, cap=(.004, .004), capfrac=(.05, .05),
                   nu=28, nv=12, tag='bell', part='Jacket')
        out.append(tagged(b, ['jetpack'], 1.1))
        # hose: tank top over the shoulder to the front strap
        hose = polyline([[x * .9, Y(650), zb_back - .06], [x * 1.25, Y(600), zb_back - .02], [x * 1.55, Y(610), -.05],
                         [sd * .17, Y(660), .03]], 2)
        out.append(tagged(tube(hose, A=.011, nu=8, nv=26, tag='hose', part='Jacket'), ['jetpack', 'jacket'], .6))
    # centre control box between the tanks
    box = loft_y(Y(1135), Y(660), dict(A=const(.046), Bp=const(.030), Bn=const(.030), ex=const(5.)), cz=zb_back - .040,
                 cap=(.004, .004), capfrac=(.04, .04), nu=24, nv=12, tag='jbox', part='Jacket')
    out.append(tagged(box, ['jetpack'], 1.2))
    return out


def chest_straps():
    """the jetpack harness on the chest (front view: right strap cols ~700-790, left ~1290-1330)."""
    out = []
    hw, zf, zb = torso_profiles()
    ys = Y(TORSO_ROWS)
    def front_z(y, x):
        # torso surface z at (x, y)
        i = np.clip(np.searchsorted(-ys, -y), 0, len(ys) - 1)
        A = hw[i]; F = (zf[i] - zb[i]) / 2; c = (zf[i] + zb[i]) / 2
        u = np.clip(abs(x) / max(A, 1e-3), 0, .999)
        return c + F * (1 - u ** 2.5) ** (1 / 2.5)
    for sd in (-1, 1):
        pts = []
        for r, col in ((650, 735), (720, 745), (850, 750), (1000, 745), (1150, 742), (1210, 742)):
            x = abs(XF(col)) * sd
            y = Y(r); pts.append([x, y, front_z(y, x) + .006])
        s = tube(polyline(pts, 2), A=.026, Bp=.007, ref=lambda t: np.array([0, 0, 1.]), ex=4., nu=12, nv=32,
                 tag='strap', part='ChestPlate', side=sd)
        out.append(tagged(s, ['jetpack', 'jacket'], 1.0))
    return out


# ------------------------------------------------------------------ pelvis (Belt)
def pelvis():
    rows = np.arange(1430, 1806, 8)
    hw, zf, zb = [], [], []
    for r in rows:
        f = run_through('front', ['trousers', 'belt', 'jacket'], r, N.CX_FRONT, join=10, window=(N.CX_FRONT - 290, N.CX_FRONT + 290))
        hw.append(np.nan if f is None else (f[1] - f[0]) / 2 * S)
        rr = row_runs('side', ['trousers', 'belt', 'jacket'], r, join=20)
        rr = [x for x in rr if x[1] > 2450]
        zf.append(ZS(min(a for a, b in rr)) if rr else np.nan); zb.append(ZS(max(b for a, b in rr)) if rr else np.nan)
    hw = smooth_profile(rows, hw, 2); zf = smooth_profile(rows, zf, 2); zb = smooth_profile(rows, zb, 2)
    hw = np.minimum(hw, .185)
    zb = np.maximum(zb, -.15)
    ys = Y(rows)[::-1]; hw = hw[::-1]; zf = zf[::-1]; zb = zb[::-1]
    s = loft_y(ys[0], ys[-1], dict(A=profile_fn(ys, hw), Bp=profile_fn(ys, (zf - zb) / 2), ex=const(2.4)),
               cz=profile_fn(ys, (zf + zb) / 2), cap=(.03, .01), capfrac=(.14, .05), nu=64, nv=28, tag='pelvis', part='Belt')
    return tagged(s, ['trousers', 'belt'], 1.1)


def sash_tail():
    """long tartan tail on the avatar's left hip (front view image-right, rows 1480-2000)."""
    pts = [[-.200, Y(1470), .000], [-.215, Y(1650), -.015], [-.225, Y(1820), -.025], [-.232, Y(2000), -.030]]
    s = tube(polyline(pts, 2), A=interp([0, .5, 1], [.055, .062, .05]), Bp=const(.010), ref=lambda t: np.array([1., 0, 0]),
             ex=3.0, nu=14, nv=26, tag='sash', part='Belt')
    return tagged(s, ['belt'], 1.0)


def holster():
    """thigh holster/pouch on the avatar's right hip (front view cols 600-700, rows 1500-1900)."""
    s = loft_y(Y(1890), Y(1520), dict(A=const(.032), Bp=const(.042), ex=const(4.)), cx=.236, cz=-.005,
               cap=(.008, .008), capfrac=(.08, .08), nu=20, nv=12, tag='holster', part='Belt')
    p = loft_y(Y(1600), Y(1450), dict(A=const(.030), Bp=const(.045), ex=const(4.)), cx=-.236, cz=.015,
               cap=(.006, .006), capfrac=(.08, .08), nu=20, nv=10, tag='pouch', part='Belt')
    return [tagged(s, ['belt'], 1.0), tagged(p, ['belt'], 1.0)]


# ------------------------------------------------------------------ limbs (built along their NB3 axes)
def limb_axis(a, b):
    along = (b - a) / np.linalg.norm(b - a)
    lat = np.array([1., 0, 0]) - along * along[0]; lat /= np.linalg.norm(lat)
    back = np.cross(lat, along)           # local +z (front is -z)
    return along, lat, back


def limb_sweep(a, b, t0, t1, wfun, dfun, part, tag, labels, ex=2.1, nu=32, nv=28, texscale=1.0, zoff=None):
    """tube along a->b for t in [t0, t1]; wfun/dfun give half-width (lateral) and half-depth (front/back) in metres."""
    along, lat, back = limb_axis(a, b)
    L = np.linalg.norm(b - a)
    def center(t):
        t = np.asarray(t, float); tt = t0 + (t1 - t0) * t
        c = a + np.asarray(tt)[..., None] * (b - a)
        if zoff is not None: c = c - back * zoff(tt)[..., None]
        return c
    def frame(t):
        sh = np.shape(t) + (3,)
        return np.broadcast_to(along, sh), np.broadcast_to(lat, sh), np.broadcast_to(-back, sh)
    tt = lambda t: t0 + (t1 - t0) * np.asarray(t, float)
    s = Sweep(center, frame, A=lambda t: wfun(tt(t)), Bp=lambda t: dfun(tt(t)), Bn=lambda t: dfun(tt(t)),
              ex=const(ex), cap=(.012, .012), capfrac=(.1, .1), nu=nu, nv=nv, tag=tag, part=part)
    s.data['axis'] = (a, b)
    return tagged(s, labels, texscale)


def measured_width(view, labels, a, b, ts, sd, join=6):
    """perpendicular silhouette width of a limb in the front view, sampled at fractions ts along a->b."""
    out = []
    d = b - a
    ang = np.arctan2(abs(d[0]), abs(d[1]))
    for t in ts:
        p = a + t * d
        col = N.CX_FRONT - p[0] / S; row = ROW(p[1])
        r = run_through(view, labels, row, col, join)
        out.append(np.nan if r is None else (r[1] - r[0]) * S * np.cos(ang) / 2)
    return np.array(out)


def arm(sd):
    pre = 'L' if sd < 0 else 'R'
    S_, E_, W_ = side(SHOULDER, sd), side(ELBOW, sd), side(WRIST, sd)
    # half widths (metres) along the sleeve, from the front-view measurements (LOG.md)
    up_w = interp([-.15, 0, .3, .7, 1.0, 1.15], [.056, .056, .056, .059, .061, .060])
    fo_w = interp([-.15, 0, .3, .6, .85, 1.0, 1.08], [.061, .061, .058, .053, .048, .045, .044])
    up = limb_sweep(S_, E_, .12, .95, up_w, lambda t: up_w(t) * .92, pre + 'UpperArm', 'upper', ['jacket'], nu=28, nv=24, texscale=1.1)
    fo = limb_sweep(E_, W_, .06, 1.0, fo_w, lambda t: fo_w(t) * .9, pre + 'Forearm', 'fore', ['jacket'], nu=28, nv=24, texscale=1.1)
    return [up, fo]


def leg(sd):
    pre = 'L' if sd < 0 else 'R'
    H_, K_, A_ = side(HIP, sd), side(KNEE, sd), side(ANKLE, sd)
    lab = ['trousers', 'belt']
    th_w = interp([0, .2, .5, .8, 1.0, 1.1], [.090, .094, .088, .080, .074, .074])
    th_d = interp([0, .2, .5, .8, 1.0, 1.1], [.088, .086, .080, .074, .070, .070])
    sh_w = interp([-.1, 0, .25, .5, .62, .7, .85, 1.0, 1.05], [.072, .072, .074, .074, .066, .054, .052, .053, .053])
    sh_d = interp([-.1, 0, .25, .5, .62, .7, .85, 1.0, 1.05], [.070, .070, .072, .070, .066, .060, .062, .064, .064])
    th = limb_sweep(H_, K_, -.08, 1.06, th_w, th_d, pre + 'Thigh', 'thigh', lab, nu=32, nv=24, texscale=.95)
    sh = limb_sweep(K_, A_, -.06, 1.02, sh_w, sh_d, pre + 'Shin', 'shin', lab + ['boots'], nu=32, nv=34, texscale=1.0)
    # knee pad shell on the shin's upper end (front of the knee)
    along, lat, back = limb_axis(K_, A_)
    c = K_ + along * .02 - back * .055
    pad = ellipsoid(c, .062, .085, .034, axis=-along, e1=lat, nu=22, nv=14, tag='kneepad', part=pre + 'Shin')
    return [th, sh, tagged(pad, ['trousers', 'belt'], 1.2)]


def boot(sd):
    pre = 'L' if sd < 0 else 'R'
    ax = side(ANKLE, sd)
    zs = np.array([-.140, -.10, -.05, 0., .05, .10, .14, .175])
    t = (zs - zs[0]) / (zs[-1] - zs[0])
    top = np.array([.11, .125, .13, .12, .085, .062, .052, .040])
    bot = np.array([.0, .0, .0, .0, .0, .0, .003, .012])
    half_w = np.array([.048, .054, .056, .058, .062, .060, .052, .036])
    def center(tt):
        tt = np.asarray(tt, float); z = zs[0] + (zs[-1] - zs[0]) * tt
        return np.stack([np.full_like(z, ax[0]), (np.interp(tt, t, top) + np.interp(tt, t, bot)) / 2, ax[2] + .045 + z], -1)
    s = Sweep(center, axis_frame([0, 0, 1], [1, 0, 0]), interp(t, half_w), interp(t, (top - bot) / 2), ex=const(3.2),
              cap=(.012, .02), capfrac=(.08, .12), nu=40, nv=24, tag='boot', part=pre + 'Boot')
    return [tagged(s, ['boots', 'trousers'], 1.0)]


def build_all():
    S_ = [helmet(), neck(), torso()] + jetpack() + chest_straps() + [pelvis(), sash_tail()] + holster()
    for sd in (-1, 1):
        S_ += arm(sd) + leg(sd) + boot(sd)
    return S_

#!/usr/bin/env python3
"""SPEED Wave 3D, weapon skin Suite A: five punk-rock painted skins on the hand-built "fine" pipeline.

    mk18 RIOT      blackened forged receiver, riveted skull relief plaques, skull-bolts, crimson-taped handguard
    rfb  PHANTOM   midnight-steel bullpup shell, violet/volt recessed racing vents, chevron-skull relief, bronze
    ump  ANARCHY   lightning-skull relief plates, crimson paracord grips, distressed steel rails, riveted magazine
    mp5  STATIC    etched gunmetal receiver, corrugated forend wrap, crimson/volt hazard band, static-wave plates
    mp9  VOLT      speed-stripe reliefs (#C8FF00 / #FF1E56), perforated heat shroud, distressed steel receiver

Each gun starts from the engine-proven mechanical geometry of its fine model in ~/ashfall/tools/gunskins/fine (our own
procedural solids: correct part slots, magazine, bolt and well, rest offsets 0). On top of it this script builds new
punk geometry that conforms to the gun's real surface (a ray probe of the triangles): bevelled relief plaques, domed
rivets, skull-bolts and wrap bands, and paints every chart with new materials. No text anywhere (author's rule).

Outputs (Assets/StreamingAssets/PlayableR23/WeaponSkins/ of the SPEED project), per skin:
    <gun>-<skin>.skinbin, <gun>-<skin>-albedo.png, <gun>-<skin>-surface.png, <gun>-<skin>.r26t, <gun>-<skin>-proxy.r26t
    (+ .meta with deterministic GUIDs). index.json is NOT touched: the entries go to tools/speed-weapons/suite_a_index.json.

    python build_punk_suite_a.py --work DIR                    # bake 2048 px, 2x supersampled, install, contact sheet
    python build_punk_suite_a.py --work DIR --fast --no-install --guns mk18   # quick look (1024 px, 1x)
Needs numpy, scipy, pillow, moderngl (headless EGL).
"""
import argparse, json, os, sys, time, uuid
import numpy as np
from PIL import Image

GUNSKINS = '/home/you/ashfall/tools/gunskins'
sys.path.insert(0, GUNSKINS)
from scipy.interpolate import RectBivariateSpline  # noqa: E402
from fine import kit, atlas, bake, export, texpack, view, shade  # noqa: E402
from fine import engrave as E  # noqa: E402
from fine.noise import value, fbm, cells, smoothstep, mix, srgb  # noqa: E402
from fine.paint_dt11 import edge_wear, crevice, scratches, sd_polygon  # noqa: E402
from fine.skinsb2_shapes import ring_wall  # noqa: E402
from fine import mk18_b2_model, rfb_b2_model, ump_model, mp5_model, mp9_model  # noqa: E402
from fine.r231_smg_geometry import Model as SmgModel, finish as smg_finish, muzzle as smg_muzzle, pin as smg_pin, rail as smg_rail, sectioned as smg_sectioned, vertical_mag as smg_vertical_mag, well as smg_well  # noqa: E402

SPEED = '/home/you/ashfall/speed'
DEST = SPEED + '/Assets/StreamingAssets/PlayableR23/WeaponSkins/'
HERE = os.path.dirname(os.path.abspath(__file__))
INDEX_OUT = os.path.join(HERE, 'suite_a_index.json')
SHEET = SPEED + '/deliverables/wave3d-previews/suite-a-guns.png'
META = 'fileFormatVersion: 2\nguid: %s\nDefaultImporter:\n  externalObjects: {}\n  userData: \n  assetBundleName: \n  assetBundleVariant: \n'

CRIMSON, VOLT, VIOLET = '#FF1E56', '#C8FF00', '#7A2CFF'
F32 = np.float32


# ====================================================================================== geometry helpers
class Probe:
    """Ray probe of a gun's triangles (mm): the outermost surface coordinate along an axis at a point."""

    def __init__(self, charts, parts):
        tri = [c.P[c.T] * 1000 for c in charts if c.part in parts and len(c.T)]
        t = np.vstack(tri); self.a, self.b, self.c = t[:, 0], t[:, 1], t[:, 2]
        self.lo = np.minimum(np.minimum(self.a, self.b), self.c); self.hi = np.maximum(np.maximum(self.a, self.b), self.c)

    def extreme(self, axis, u, v, sign):
        """axis 0/1/2; (u, v) are the other two coordinates in increasing axis order. sign>0: max, else min. NaN if no hit."""
        o = [i for i in range(3) if i != axis]
        m = (self.lo[:, o[0]] <= u) & (self.hi[:, o[0]] >= u) & (self.lo[:, o[1]] <= v) & (self.hi[:, o[1]] >= v)
        if not m.any(): return np.nan
        A, B, C = self.a[m], self.b[m], self.c[m]
        x0, y0, x1, y1, x2, y2 = A[:, o[0]], A[:, o[1]], B[:, o[0]], B[:, o[1]], C[:, o[0]], C[:, o[1]]
        det = (y1 - y2) * (x0 - x2) + (x2 - x1) * (y0 - y2); ok = np.abs(det) > 1e-10; d = np.where(ok, det, 1)
        l0 = ((y1 - y2) * (u - x2) + (x2 - x1) * (v - y2)) / d; l1 = ((y2 - y0) * (u - x2) + (x0 - x2) * (v - y2)) / d; l2 = 1 - l0 - l1
        ins = ok & (l0 >= -1e-6) & (l1 >= -1e-6) & (l2 >= -1e-6)
        if not ins.any(): return np.nan
        val = (l0 * A[:, axis] + l1 * B[:, axis] + l2 * C[:, axis])[ins]
        return float(val.max() if sign > 0 else val.min())


def _oriented(build, test):
    """Builds a chart with flip=False; rebuilds flipped when its normals disagree with `test(chart)` (a +/- score)."""
    c = build(False)
    return build(True) if test(c) < 0 else c


def _squircle(u, v, n=7.0):
    """Maps the square [-1,1]^2 onto a superellipse (rounded rectangle) of the same half sizes."""
    m = np.maximum(np.abs(u), np.abs(v)); m1 = np.maximum(m, 1e-9); qu, qv = u / m1, v / m1
    s = np.where(m > 1e-6, (np.maximum(np.abs(qu) ** n + np.abs(qv) ** n, 1e-12)) ** (-1.0 / n), 1.0)
    return u * s, v * s, m


def plaque(charts, probe, name, side, z0, z1, y0, y1, part, group, motif, t=1.9, bevel=1.4, density=2.6, log=print):
    """Bevelled relief plaque that follows the gun's side surface (x as a function of y, z), with its own rim wall."""
    zs = np.linspace(z0 - 1.5, z1 + 1.5, int((z1 - z0 + 3) / 2.2) + 2); ys = np.linspace(y0 - 1.5, y1 + 1.5, int((y1 - y0 + 3) / 2.2) + 2)
    Xg = np.array([[probe.extreme(0, y, z, side) for z in zs] for y in ys])
    if not np.isfinite(Xg).all(): raise ValueError('%s: surface probe missed (%d of %d)' % (name, (~np.isfinite(Xg)).sum(), Xg.size))
    spread = float(np.ptp(side * Xg)); top = float((side * Xg).max())
    if spread < 1.0:
        base = lambda y, z: np.full(np.shape(y), side * top)  # noqa: E731
    else:  # follow the curve; smooth so steps do not ripple, then lift so nothing pokes through
        spl = RectBivariateSpline(ys, zs, Xg, kx=3, ky=3, s=Xg.size * .05)
        lift = float(np.max(side * (Xg - spl(ys, zs))))
        base = lambda y, z: spl.ev(y, z) + side * max(lift, 0) + side * .15  # noqa: E731
    log('  plaque %-24s side %+d  surface spread %.2f mm' % (name, side, spread))
    hz, hy, cz, cy = (z1 - z0) / 2, (y1 - y0) / 2, (z1 + z0) / 2, (y1 + y0) / 2
    edge_mm = min(hz, hy)

    def f_top(U, V):
        a, b, m = _squircle(U, V); z = cz + a * hz; y = cy + b * hy
        d = (1 - m) * edge_mm; prof = .42 + .58 * smoothstep(0, bevel, d)
        return np.stack([base(y, z) + side * t * prof, y, z], -1)
    ring = np.r_[-1, -1 + np.array([.25, .55, 1.0]) * bevel / edge_mm, np.linspace(-1, 1, 23)[1:-1], 1 - np.array([1.0, .55, .25]) * bevel / edge_mm, 1]
    us = np.unique(np.clip(ring * 1.0, -1, 1)); vs = us.copy()
    tags = dict(kind='plaque', z0=z0, z1=z1, y0=y0, y1=y1, side=side, motif=motif)
    top_chart = _oriented(lambda fl: kit.surface(name + '.face', f_top, us, vs, part, 'plaque', group, density=density, flip=fl, tags=tags),
                          lambda c: side * c.N[:, 0].sum())
    charts.append(top_chart)
    # Rim: the outline of the squircle from inside the gun up to the bevel foot.
    th = np.linspace(0, 2 * np.pi, 97)[:-1]; qu, qv = np.cos(th), np.sin(th); mm = np.maximum(np.abs(qu), np.abs(qv)); qu, qv = qu / mm, qv / mm
    a, b, _ = _squircle(qu, qv); z = cz + a * hz; y = cy + b * hy; bx = base(y, z)
    lo = np.c_[bx - side * .9, y, z]; hi = np.c_[bx + side * t * .42, y, z]
    ring_wall(charts, name + '.rim', lo, hi, part, 'plaque_rim', group, .9)
    charts[-1].tags = dict(tags, kind='plaque_rim')
    return top_chart


def dome(charts, probe, name, side, z, y, r, h, part, group, material, density=1.0, kind='rivet', x0=None, sink=.5, fine=False):
    """Domed rivet / skull-bolt on a side surface, its rim sunk into the surface below it."""
    if x0 is None:
        pts = [probe.extreme(0, y + dy, z + dz, side) for dy, dz in ((0, 0), (r * .8, 0), (-r * .8, 0), (0, r * .8), (0, -r * .8))]
        pts = [p for p in pts if np.isfinite(p)]
        if not pts: raise ValueError('dome %s: no surface' % name)
        x0 = side * max(side * p for p in pts)

    def f(U, V):
        a = V * 2 * np.pi; Uc = np.clip(U, 0, 1); rr = r * np.cos(Uc * np.pi / 2) ** .8; hh = h * np.sin(Uc * np.pi / 2)
        return np.stack([x0 + side * (hh - sink * (1 - U)), y + rr * np.sin(a), z + rr * np.cos(a)], -1)
    us = np.array([0, .12, .3, .5, .68, .82, .93, 1.0]) if fine else np.array([0, .2, .45, .7, .88, 1.0])
    vs = np.linspace(0, 1, 33 if fine else 17)
    tags = dict(kind=kind, z=z, y=y, r=r, side=side)
    charts.append(_oriented(lambda fl: kit.surface(name, f, us, vs, part, material, group, density=density, wrap_v=True, flip=fl, tags=tags),
                            lambda c: side * c.N[:, 0].sum()))


def _rr_point(t, hw, hh, r, o):
    """Rounded rectangle perimeter at parameter t in [0,1) (CCW from +x), offset outward by o; each segment keeps its
    share of t at every offset so offset loops line up."""
    t = np.mod(np.asarray(t, float), 1.0); o = np.broadcast_to(np.asarray(o, float), t.shape)
    r = min(r, hw - .01, hh - .01); sx, sy = hw - r, hh - r
    L = np.array([sy, np.pi * r / 2, 2 * sx, np.pi * r / 2, 2 * sy, np.pi * r / 2, 2 * sx, np.pi * r / 2, sy]); cum = np.r_[0, np.cumsum(L)] / L.sum()
    k = np.clip(np.searchsorted(cum, t, side='right') - 1, 0, 8); s = (t - cum[k]) / (L[k] / L.sum()); R = r + o
    corner = {1: (sx, sy, 0.0), 3: (-sx, sy, .5 * np.pi), 5: (-sx, -sy, np.pi), 7: (sx, -sy, 1.5 * np.pi)}
    x = np.zeros_like(t); y = np.zeros_like(t)
    for kk, (cx, cy, a0) in corner.items():
        ang = a0 + s * np.pi / 2; x = np.where(k == kk, cx + R * np.cos(ang), x); y = np.where(k == kk, cy + R * np.sin(ang), y)
    x = np.where(k == 0, hw + o, x); y = np.where(k == 0, s * sy, y)
    x = np.where(k == 2, sx - s * 2 * sx, x); y = np.where(k == 2, hh + o, y)
    x = np.where(k == 4, -hw - o, x); y = np.where(k == 4, sy - s * 2 * sy, y)
    x = np.where(k == 6, -sx + s * 2 * sx, x); y = np.where(k == 6, -hh - o, y)
    x = np.where(k == 8, hw + o, x); y = np.where(k == 8, -sy + s * sy, y)
    return x, y


def envelope(probe, axis, a, n=13):
    """Rounded-rect cross-section envelope of the gun at axial position a. axis 'z': section in (x, y); 'y': (x, z).
    Returns (cx, cy, hw, hh): centre and half sizes of the section in its two section coordinates."""
    if axis == 'z':
        ylo, yhi = [], []
        xr = [probe.extreme(0, y, a, 1) for y in np.linspace(-300, 300, 241)]
        xl = [probe.extreme(0, y, a, -1) for y in np.linspace(-300, 300, 241)]
        ys = np.linspace(-300, 300, 241)[np.isfinite(xr)]
        for x in np.linspace(-40, 40, 81):
            ylo.append(probe.extreme(1, x, a, -1)); yhi.append(probe.extreme(1, x, a, 1))
        xr, xl = np.nanmax(xr), np.nanmin(xl); y0, y1 = np.nanmin(ylo), np.nanmax(yhi)
        return (xr + xl) / 2, (y0 + y1) / 2, (xr - xl) / 2, (y1 - y0) / 2
    zs = np.linspace(-500, 700, 1201)
    xr = np.array([probe.extreme(0, a, z, 1) for z in zs]); xl = np.array([probe.extreme(0, a, z, -1) for z in zs])
    zlo, zhi = [], []
    for x in np.linspace(-30, 30, 61):
        zlo.append(probe.extreme(2, x, a, -1)); zhi.append(probe.extreme(2, x, a, 1))
    X1, X0, z0, z1 = np.nanmax(xr), np.nanmin(xl), np.nanmin(zlo), np.nanmax(zhi)
    return (X1 + X0) / 2, (z0 + z1) / 2, (X1 - X0) / 2, (z1 - z0) / 2


def band(charts, probe, name, axis, a0, a1, part, group, material, th=1.3, clear=.35, radius=5.0, density=.95, nv=72):
    """Closed wrap band (tape, strap, painted collar) around the gun between axial positions a0 < a1."""
    e0, e1 = envelope(probe, axis, a0 + .6), envelope(probe, axis, a1 - .6)
    hw, hh = max(e0[2], e1[2]) + clear, max(e0[3], e1[3]) + clear  # one section shape; its centre follows the gun

    def cen(a):
        w = np.clip((np.asarray(a, float) - a0) / (a1 - a0), 0, 1)
        return e0[0] * (1 - w) + e1[0] * w, e0[1] * (1 - w) + e1[1] * w

    def point(a, t, o):
        cx, cy = cen(a); x, y = _rr_point(t, hw, hh, radius, o)
        p, q = cx + x, cy + y; a = np.broadcast_to(a, np.shape(p))
        return np.stack([p, q, a], -1) if axis == 'z' else np.stack([p, a, q], -1)
    ax = 2 if axis == 'z' else 1
    tags = dict(kind='band', axis=axis, a0=a0, a1=a1)
    vs = np.linspace(0, 1, nv + 1); ch = .45  # chamfer
    # outer face: u across the band with chamfered lift
    def f_out(U, V):
        a = a0 + U * (a1 - a0); d = np.minimum(U, 1 - U) * (a1 - a0); lift = th * (.55 + .45 * smoothstep(0, ch, d))
        return point(a, V, lift)
    def radial_score(c):
        P = c.P * 1000; ccx, ccy = cen(P[:, ax])
        rad = (P[:, 0] - ccx, (P[:, 1] if axis == 'z' else P[:, 2]) - ccy)
        n2 = (c.N[:, 0], c.N[:, 1] if axis == 'z' else c.N[:, 2])
        return float((rad[0] * n2[0] + rad[1] * n2[1]).sum())
    us = np.r_[0, .08, .18, np.linspace(.3, .7, 3), .82, .92, 1]
    charts.append(_oriented(lambda fl: kit.surface(name + '.outer', f_out, us, vs, part, material, group, density=density, wrap_v=True, flip=fl, tags=tags), radial_score))
    charts.append(_oriented(lambda fl: kit.surface(name + '.inner', lambda U, V: point(a0 + U * (a1 - a0), V, 0 * U), [0, .5, 1], vs, part, material, group,
                                                   density=.35, wrap_v=True, flip=fl, tags=tags), lambda c: -radial_score(c)))
    for end, a, sgn in (('rear', a0, -1), ('front', a1, 1)):
        def f_end(U, V, a=a): return point(a + 0 * U, V, U * th * .55)
        charts.append(_oriented(lambda fl, f_end=f_end, end=end: kit.surface('%s.%s' % (name, end), f_end, [0, 1], vs, part, material, group, density=.6,
                                                                       wrap_v=True, flip=fl, tags=tags),
                                lambda c, sgn=sgn: sgn * c.N[:, ax].sum()))


# ====================================================================================== relief motifs (no text)
def _box(X, Y, cx, cy, hw, hh, r=0.0):
    qx = np.abs(X - cx) - (hw - r); qy = np.abs(Y - cy) - (hh - r)
    return np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0) - r
def _circ(X, Y, cx, cy, r): return np.hypot(X - cx, Y - cy) - r
def _raise(cv, sdf): cv.inside = np.maximum(cv.inside, (-sdf).astype(F32))
def _carve(cv, sdf): cv.inside = np.minimum(cv.inside, sdf.astype(F32))
def _inlay(cv, sdf): cv.gold = np.maximum(cv.gold, np.clip(.5 - sdf * cv.ppm / 1.2, 0, 1).astype(F32))
def _xf(pts, cx, cy, s, ang=0.0, flip=1):
    p = np.asarray(pts, F32) * (flip, 1); c, si = np.cos(ang), np.sin(ang)
    return np.stack([cx + s * (p[:, 0] * c - p[:, 1] * si), cy + s * (p[:, 0] * si + p[:, 1] * c)], 1)

BOLT_SHAPE = [(-.16, 1), (.36, 1), (.08, .2), (.44, .2), (-.32, -1), (-.04, -.14), (-.38, -.14)]
def bolt(cv, cx, cy, s, ang=0.0, inlay=True):
    X, Y = cv.grid(); sd = sd_polygon(X, Y, _xf(BOLT_SHAPE, cx, cy, s, ang)); _raise(cv, sd)
    if inlay: _inlay(cv, sd + .35)

def star(cv, cx, cy, r, inlay=False, ang=np.pi / 2):
    X, Y = cv.grid(); k = np.arange(10); rad = np.where(k % 2 == 0, r, .42 * r); a = ang + k * np.pi / 5
    sd = sd_polygon(X, Y, np.stack([cx + rad * np.cos(a), cy + rad * np.sin(a)], 1)); _raise(cv, sd)
    if inlay: _inlay(cv, sd + .3)

def skull(cv, cx, cy, s, eyes=True):
    X, Y = cv.grid()
    head = np.minimum(_circ(X, Y, cx, cy + .16 * s, s), _box(X, Y, cx, cy - .62 * s, .6 * s, .42 * s, .2 * s))
    notch = np.minimum(_circ(X, Y, cx - .98 * s, cy - .5 * s, .34 * s), _circ(X, Y, cx + .98 * s, cy - .5 * s, .34 * s))
    _raise(cv, np.maximum(head, -notch))
    sockets = np.minimum(_circ(X, Y, cx - .38 * s, cy - .02 * s, .27 * s), _circ(X, Y, cx + .38 * s, cy - .02 * s, .27 * s))
    nose = sd_polygon(X, Y, np.array([(cx, cy - .2 * s), (cx - .13 * s, cy - .44 * s), (cx + .13 * s, cy - .44 * s)], F32))
    _carve(cv, np.minimum(sockets, nose))
    if eyes: _inlay(cv, sockets + .05 * s)
    w = max(.11, .035 * s)
    for k in (-1.5, -.5, .5, 1.5): cv.line([(cx + k * .21 * s, cy - 1.0 * s), (cx + k * .21 * s, cy - .68 * s)], w, 'cut')
    cv.line([(cx - .46 * s, cy - .82 * s), (cx + .46 * s, cy - .82 * s)], w * .9, 'cut')

def chevron(cv, cx, cy, w, h, half):
    cv.stroke(np.array([(cx - w, cy + h), (cx, cy), (cx + w, cy + h)], F32), [half, half * 1.1, half])

def frame(cv, w, h, inset=1.3, half=.42, beads=True):
    p = E.rect_path(inset, inset, w - inset, h - inset, r=2.2, n=6); cv.stroke(np.vstack([p, p[:1]]), half)
    q = E.rect_path(inset + 1.5, inset + 1.5, w - inset - 1.5, h - inset - 1.5, r=1.4, n=6); cv.line(np.vstack([q, q[:1]]), .1, 'cut')
    X, Y = cv.grid(); cv.fill(_box(X, Y, w / 2, h / 2, w / 2 - inset - 1.6, h / 2 - inset - 1.6, 1.2) < 0, 'panel')
    if beads:
        for x0, y0 in ((inset + 4.2, inset + 4.2), (w - inset - 4.2, inset + 4.2), (inset + 4.2, h - inset - 4.2), (w - inset - 4.2, h - inset - 4.2)):
            cv.dot((x0, y0), 1.9)  # seats for the rivets (rivet domes sit on them)

def zigzag(cv, x0, x1, y, amp, period, half, jitter=0.0, seed=0):
    rng = np.random.default_rng(seed); xs = np.arange(x0, x1 + 1e-6, period / 2); ys = y + amp * np.where(np.arange(len(xs)) % 2 == 0, 1, -1) * (1 + jitter * rng.uniform(-1, 1, len(xs)))
    cv.stroke(np.stack([xs, ys], 1), half)

def speed_lines(cv, x0, y0, n, length, gap, half, ang=0.0):
    for k in range(n):
        L = length * (1 - .18 * k); a = np.array([x0, y0 + k * gap]); d = np.array([np.cos(ang), np.sin(ang)])
        cv.stroke(np.array([a, a + d * L], F32), [half, half * .35])

def scatter_studs(cv, pts, r):
    for p in pts: cv.dot(p, r)

def fill_studs(cv, r_min=.9, r_max=2.1, limit=70, seed=5):
    """Filler ornament, as an engraver grows leaves into bare ground: wherever the ground is still wider than
    r_min, set a star or a pyramid stud into it, largest gaps first, so the plate reads dense and hand-cut."""
    from scipy.ndimage import distance_transform_edt
    X, Y = cv.grid(); rng = np.random.default_rng(seed)
    for i in range(limit):
        bare = (cv.panel > .5) & (cv.inside < -.55)
        d = distance_transform_edt(bare) / cv.ppm; r = float(d.max())
        if r < r_min + .55: break
        iy, ix = np.unravel_index(np.argmax(d), d.shape); cx, cy = float(X[iy, ix]), float(Y[iy, ix]); rr = min(r - .55, r_max)
        if rr > 1.3 and i % 2 == 0: star(cv, cx, cy, rr, ang=rng.uniform(0, 2 * np.pi))
        else:
            sq = np.array([(cx + rr * .75 * np.cos(a), cy + rr * .75 * np.sin(a)) for a in np.pi / 4 + np.arange(4) * np.pi / 2], F32)
            _raise(cv, sd_polygon(X, Y, sq)); cv.line(np.array([sq[0], sq[2]]), .06, 'cut'); cv.line(np.array([sq[1], sq[3]]), .06, 'cut')


_CANVAS = {}
def motif_canvas(motif, w, h, mirror):
    key = (motif, round(w, 2), round(h, 2), mirror)
    if key in _CANVAS: return _CANVAS[key]
    cv = E.Canvas(w, h, ppm=14.0); frame(cv, w, h); cx, cy = w / 2, h / 2
    if motif == 'riot_skull':          # MK18 left: skull over crossed lightning, stars, chevron wings
        bolt(cv, cx - 9, cy - 1, 15, ang=.62); bolt(cv, cx + 9, cy - 1, 15, ang=-.62)
        skull(cv, cx, cy + 1.5, 9.5)
        for s in (-1, 1):
            star(cv, cx + s * (w * .34), cy + 6, 3.6, inlay=True)
            for k in range(3): chevron(cv, cx + s * (w * .34), cy - 4 - k * 4.2, 5.2, -2.6 * 1, .55)
    elif motif == 'riot_bolt':         # MK18 right: big lightning bolt with speed lines and a skull badge
        bolt(cv, cx + 6, cy, 17, ang=-.35); skull(cv, w * .2, cy + 1, 7.0)
        speed_lines(cv, w * .52, cy - 9, 4, w * .36, 4.6, .55, ang=0.0)
        star(cv, w * .84, cy + 10, 3.0, inlay=True)
    elif motif == 'phantom':           # RFB butt: skull flanked by stacked chevrons, speed lines, star studs
        skull(cv, cx, cy + 2, 12.5)
        for s in (-1, 1):
            for k in range(4):  # chevrons pointing away from the skull
                zc = cx + s * (w * .22 + k * 6.4)
                cv.stroke(np.array([(zc, cy + 11), (zc + s * 6, cy), (zc, cy - 11)], F32), [.75, .85, .75])
            speed_lines(cv, cx + s * 12 if s > 0 else cx - w * .44, cy - 17, 2, w * .3, 3.6, .5)
            star(cv, cx + s * w * .43, cy + 16, 2.7, inlay=True)
    elif motif == 'anarchy_strip':     # UMP: frieze of skulls and lightning bolts
        n = max(3, int(round((w - 8) / 22))); xs = np.linspace(9, w - 9, n)
        for i, x in enumerate(xs):
            if i % 2 == 0: skull(cv, x, cy + .8, h * .27)
            else: bolt(cv, x, cy, h * .36, ang=.25 * (1 if i % 4 == 1 else -1))
        for x in (xs[:-1] + xs[1:]) / 2: star(cv, x, cy + h * .3, 1.4)
    elif motif == 'anarchy_badge':     # UMP rear: skull between two bolts
        skull(cv, cx, cy + .8, h * .28); bolt(cv, cx - w * .3, cy, h * .36, ang=.3); bolt(cv, cx + w * .3, cy, h * .36, ang=-.3)
    elif motif == 'static_wave':       # MP5: oscilloscope static with a bolt through it
        for k, (y, amp) in enumerate(((cy - 7, 2.6), (cy, 4.2), (cy + 7, 2.6))):
            zigzag(cv, 4.5, w - 4.5, y, amp, 6.5 - k, .5, jitter=.35, seed=11 + k)
        bolt(cv, cx, cy, h * .42, ang=-.4); star(cv, w * .14, cy + 8, 2.4, inlay=True); star(cv, w * .86, cy - 8, 2.4, inlay=True)
    elif motif == 'volt_skull':        # MP9: skull wearing a lightning crown
        skull(cv, cx, cy - 1.5, h * .24)
        for k, a in enumerate((-.7, 0, .7)): bolt(cv, cx + np.sin(a) * h * .3, cy + h * .3, h * .17, ang=-a)
    else:
        raise KeyError(motif)
    fill_studs(cv, seed=len(motif))
    cv.layers()
    _CANVAS[key] = cv
    return cv


# ====================================================================================== materials
def _xyz(ctx): return ctx.P[..., 0], ctx.P[..., 1], ctx.P[..., 2]
def _full(ctx, c): return np.broadcast_to(np.asarray(c, F32), ctx.P.shape).astype(F32)

def blackened(ctx, tint='#1b1c1f', seed=1, wear_amt=1.0, hammer=.05):
    """Blackened forged steel: a dark dielectric finish with hammer-forge dimples and rubbed-through bright edges."""
    p = ctx.P; x, y, z = _xyz(ctx)
    cloud = fbm(p * .07, 4, seed=seed); grain = value(p * 3.3, seed + 2)
    d, _, _ = cells(np.stack([z * .34 + x * .2, y * .34 + x * .13], -1), seed=seed + 3, jitter=.85); dimple = smoothstep(.0, .62, d)
    col = srgb(tint) * (.74 + .4 * cloud + .1 * grain)[..., None]
    wear = edge_wear(ctx, .07, .19, seed=seed + 4) * wear_amt; sc = scratches(p, .7, seed + 5) * wear_amt
    col = mix(col, srgb('#8e9298'), np.clip(wear * .9 + sc * .55, 0, 1))
    dirt = crevice(ctx); col = col * (1 - .4 * dirt)[..., None]
    smooth = .26 + .1 * cloud + .38 * wear + .2 * sc - .08 * dirt
    return col, smooth, hammer * (dimple - .5) + .01 * (grain - .5) - .012 * sc

def gunmetal(ctx, tone=(.27, .28, .30), seed=20, wear_amt=1.0, polish=.5):
    """Bare distressed steel (metal): brushed along the bore, scratched, dark in the corners, bright on the edges."""
    p = ctx.P; x, y, z = _xyz(ctx)
    brush = value(np.stack([x * 5.5, y * 5.5, z * .22], -1), seed); cloud = fbm(p * .1, 3, seed=seed + 1)
    col = np.asarray(tone, F32) * (.72 + .36 * cloud + .16 * brush)[..., None]
    wear = edge_wear(ctx, .07, .19, seed=seed + 2) * wear_amt; sc = scratches(p, .9, seed + 3) * wear_amt
    col = mix(col, np.array([.62, .62, .62], F32), np.clip(wear * .8 + sc * .6, 0, 1))
    dirt = crevice(ctx); col = mix(col, np.array([.05, .045, .04], F32), dirt * .55)
    return col, polish + .12 * brush + .2 * wear - .25 * dirt, .008 * (brush - .5) - .01 * sc

def chrome(ctx, seed=30):
    col, s, h = gunmetal(ctx, (.56, .57, .58), seed, .4, .78); return col, s, h

def rivet(ctx, tone=(.6, .6, .61), seed=31):
    p = ctx.P; n = fbm(p * .5, 3, seed=seed); col = np.asarray(tone, F32) * (.8 + .3 * n)[..., None]
    dirt = crevice(ctx); col = mix(col, np.array([.06, .05, .045], F32), dirt * .6)
    return col, .74 + .1 * n - .3 * dirt, np.zeros(p.shape[:2], F32)

def bronze(ctx, seed=40):
    p = ctx.P; n = fbm(p * .12, 3, seed=seed); brush = value(np.stack([p[..., 0] * 5, p[..., 1] * 5, p[..., 2] * .3], -1), seed + 1)
    col = srgb('#b07a45') * (.74 + .3 * n + .12 * brush)[..., None]
    patina = smoothstep(.55, .75, fbm(p * .3, 3, seed=seed + 2)) * .5 + crevice(ctx) * .6
    col = mix(col, srgb('#3a2f22'), np.clip(patina, 0, .85)); wear = edge_wear(ctx, .07, .2, seed=seed + 3)
    col = mix(col, srgb('#e7b77a'), wear * .7)
    return col, .55 + .12 * brush + .25 * wear - .25 * patina, .006 * (brush - .5)

def polymer(ctx, tint='#17181a', seed=50, stipple=.06):
    """Textured polymer: fine pebble stipple, mould sheen, scuffed grey on the edges."""
    p = ctx.P; x, y, z = _xyz(ctx)
    near, _, _ = cells(np.stack([z + .4 * x, y - .3 * x], -1) * 1.6, seed=seed, jitter=.9); peb = smoothstep(.2, .7, near)
    drag = fbm(p * np.array((.6, .3, .1), F32), 3, seed=seed + 1)
    col = srgb(tint) * (.86 + .24 * drag - .1 * peb)[..., None]
    wear = edge_wear(ctx, .08, .22, seed=seed + 2); col = mix(col, srgb('#5d6066'), wear * .45)
    col = col * (1 - .3 * crevice(ctx))[..., None]
    return col, .3 + .08 * drag - .08 * peb + .12 * wear, -stipple * peb

def rubber(ctx, seed=60):
    p = ctx.P; n = fbm(p * .5, 3, seed=seed); col = _full(ctx, srgb('#131314')) * (.85 + .3 * n)[..., None]
    return col, .18 + .06 * n, .02 * (value(p * 2.5, seed + 1) - .5)

def paint(ctx, hexcol, seed=70, chip=.55, gloss=.52, under='#1b1c1f'):
    """Hard paint/enamel over steel (dielectric): chips and edge wear expose the dark metal beneath."""
    p = ctx.P; n = fbm(p * .09, 3, seed=seed); orange = value(p * 1.7, seed + 1)
    col = srgb(hexcol) * (.86 + .22 * n)[..., None]
    chips = smoothstep(.66, .7, fbm(p * .42, 4, seed=seed + 2)) * chip; wear = edge_wear(ctx, .06, .17, seed=seed + 3)
    gone = np.clip(chips + wear * chip * 1.4, 0, 1)
    col = mix(col, srgb(under), gone); col = mix(col, srgb('#8e9298'), wear * gone * .6)
    col = col * (1 - .35 * crevice(ctx))[..., None]
    return col, gloss + .06 * orange - .22 * gone, -.035 * gone + .006 * (orange - .5)

def cavity(ctx):
    return _full(ctx, (.012, .012, .013)), np.full(ctx.P.shape[:2], .2, F32), np.zeros(ctx.P.shape[:2], F32)

def brass(ctx, tone=(.62, .46, .26)):
    n = fbm(ctx.P * .3, 3, seed=80); return np.asarray(tone, F32) * (.85 + .25 * n)[..., None] * np.ones_like(ctx.P), .74 + .08 * n, np.zeros(ctx.P.shape[:2], F32)

def tape(ctx, hexcol=CRIMSON, seed=90):
    """Cloth gaffer tape wrapped round a band: woven threads, spiral overlap ridges, grime, frayed edges."""
    S, T = ctx.S, ctx.T  # S across the band (mm), T around it (mm)
    weave = (.5 + .5 * np.sin(S * 2 * np.pi / .55)) * (.5 + .5 * np.sin(T * 2 * np.pi / .55))
    lap = np.mod(T * .5 + S * 1.0, 11.0); ridge = smoothstep(.0, .5, lap) * smoothstep(1.6, .6, lap)
    p = ctx.P; n = fbm(p * .2, 3, seed=seed); grime = smoothstep(.45, .8, fbm(p * .08, 3, seed=seed + 1))
    col = srgb(hexcol) * (.66 + .2 * n + .1 * weave)[..., None]; col = mix(col, srgb('#2a1416'), grime * .5)
    col = col * (1 - .3 * ridge)[..., None]; col = col * (1 - .35 * crevice(ctx))[..., None]
    wear = edge_wear(ctx, .06, .18, seed=seed + 2); col = mix(col, srgb('#3a2a2c'), wear * .45)
    return col, .22 + .08 * weave - .06 * grime, .025 * weave + .09 * ridge

def hazard_mix(ctx, col, sm, h, mask, c1, c2, period=7.0, chip=.5, seed=100, relief=.03):
    """Diagonal two-colour hazard stripes painted over `mask`, chipped at the edges."""
    x, y, z = _xyz(ctx); along = np.where(np.abs(ctx.N[..., 0]) >= np.abs(ctx.N[..., 2]), z, x * np.sign(ctx.N[..., 2] + 1e-6))
    s = np.mod((y + along) / period, 1.0); stripe = smoothstep(.47, .53, s) * smoothstep(1.0, .97, s) + smoothstep(.03, 0, s)
    pc = mix(srgb(c1), srgb(c2), stripe); n = fbm(ctx.P * .09, 3, seed=seed); pc = pc * (.86 + .22 * n)[..., None]
    gone = np.clip(smoothstep(.67, .71, fbm(ctx.P * .4, 4, seed=seed + 1)) * chip + edge_wear(ctx, .06, .17, seed=seed + 2) * chip * 1.5, 0, 1)
    m = mask * (1 - gone)
    return mix(col, pc, m), mix(sm, .5 + .05 * n, m), h + relief * m

def volt_paint(ctx, hexcol=VOLT, seed=110):
    col, s, h = paint(ctx, hexcol, seed, chip=.35, gloss=.62); return col, s, h


# ---------------------------------------------------------------------------------------- relief plaques & bolts
PLAQUE_STYLES = {  # raised = polished metal, ground = enamel, inlay = accent enamel in sockets / on bolts
    'mk18': dict(plate=(.09, .09, .095), ground=CRIMSON, raised=(.62, .62, .63), inlay=VOLT, rim=(.08, .08, .085)),
    'rfb': dict(plate=(.34, .22, .11), ground=VIOLET, raised=(.80, .58, .33), inlay=VOLT, rim=(.30, .2, .1)),
    'ump': dict(plate=(.10, .10, .105), ground='#16171a', raised=(.60, .61, .62), inlay=VOLT, rim=(.09, .09, .095)),
    'mp5': dict(plate=(.12, .125, .135), ground='#0d0e10', raised=(.58, .59, .60), inlay=CRIMSON, rim=(.11, .115, .12)),
    'mp9': dict(plate=(.11, .11, .115), ground=CRIMSON, raised=(.60, .61, .62), inlay=VOLT, rim=(.1, .1, .105)),
}

def plaque_face(ctx, st):
    tg = ctx.chart.tags; x, y, z = _xyz(ctx); w, hgt = tg['z1'] - tg['z0'], tg['y1'] - tg['y0']
    u = (z - tg['z0']) if tg['side'] > 0 else (tg['z1'] - z); v = y - tg['y0']
    cv = motif_canvas(tg['motif'], w, hgt, tg['side'] < 0); relief, cut, gold, ground = cv.at(u, v)
    p = ctx.P; brush = value(np.stack([z * .3, y * 4.0, x], -1), 801) - .5; stip = .6 * value(p * 2.8, 802) + .4 * value(p * 6.0, 803)
    plate = np.asarray(st['plate'], F32) * (.92 + .16 * brush)[..., None]
    gcol = srgb(st['ground']) if isinstance(st['ground'], str) else np.asarray(st['ground'], F32)
    gcol = gcol * (.62 + .5 * stip)[..., None]
    alb = mix(plate, gcol, ground * .96)
    raised = np.asarray(st['raised'], F32) * (.92 + .2 * brush)[..., None]
    alb = mix(alb, raised, relief * .94)
    alb = mix(alb, srgb(st['inlay']) * 1.0, gold)
    alb = mix(alb, np.array([.02, .02, .02], F32), cut * .85)
    wear = edge_wear(ctx, .06, .16, seed=805); alb = mix(alb, np.array([.6, .6, .6], F32), wear * .5 * (1 - relief))
    alb = alb * (1 - .3 * crevice(ctx))[..., None]
    sm = .52 + .08 * brush; sm = mix(sm, .32 + .1 * stip, ground); sm = mix(sm, .84, relief); sm = mix(sm, .7, gold); sm = mix(sm, .2, cut)
    h = -.22 * ground + .2 * relief - .13 * cut + .03 * ground * (stip - .5) + .01 * gold
    return alb, sm, h

def plaque_rim(ctx, st):
    p = ctx.P; n = fbm(p * .3, 3, seed=811); alb = np.asarray(st['rim'], F32) * (.85 + .3 * n)[..., None] * np.ones_like(p)
    wear = edge_wear(ctx, .05, .15, seed=812); alb = mix(alb, np.array([.62, .62, .62], F32), wear * .75)
    return alb, .5 + .3 * wear, np.zeros(p.shape[:2], F32)

def skull_bolt(ctx, accent=VOLT):
    """Domed bolt head forged as a skull: polished crown, enamel-filled sockets, cut teeth."""
    tg = ctx.chart.tags; x, y, z = _xyz(ctx); r = tg['r']
    u = (z - tg['z']) / r * (1 if tg['side'] > 0 else -1); v = (y - tg['y']) / r
    sock = np.minimum(np.hypot(u - .36, v - .08) - .25, np.hypot(u + .36, v - .08) - .25)
    nose = sd_polygon(u, v, np.array([(0, -.12), (-.11, -.34), (.11, -.34)], F32))
    teeth = (np.abs(np.mod(u * 5 + .5, 1) - .5) < .07) & (v < -.48) & (v > -.78) & (np.abs(u) < .42)
    jawline = (np.abs(v + .48) < .035) & (np.abs(u) < .45)
    hole = smoothstep(.02, -.02, np.minimum(sock, nose)); line = (teeth | jawline).astype(F32)
    col, sm, h = rivet(ctx, (.66, .65, .62))
    col = mix(col, np.array([.02, .02, .02], F32), np.maximum(hole, line * .9)); col = mix(col, srgb(accent), smoothstep(.0, -.06, sock))
    return col, mix(sm, .3, hole), -.25 * hole - .1 * line


def metallic_of(material):
    return float(material in {'gunmetal', 'gunmetal_dark', 'chrome', 'rivet', 'skullbolt', 'bronze', 'plaque', 'plaque_rim', 'brass',
                              'copper', 'etched', 'shroud', 'sight'})


# ====================================================================================== the five guns
def _theme_parts(charts, part):
    return {c.group for c in charts if c.part == part}.pop()


def _remap(charts, mapping, overrides=()):
    for c in charts:
        for pred, mat in overrides:
            if pred(c): c.material = mat; break
        else:
            c.material = mapping.get(c.material, c.material)


def _corner_rivets(charts, probe, name, pl, part, group, inset=4.2, r=1.75, h=1.25, material='rivet', mids=False):
    tg = pl.tags; s = tg['side']
    pts = [(tg['z0'] + inset, tg['y0'] + inset), (tg['z1'] - inset, tg['y0'] + inset), (tg['z0'] + inset, tg['y1'] - inset), (tg['z1'] - inset, tg['y1'] - inset)]
    if mids: pts += [((tg['z0'] + tg['z1']) / 2, tg['y0'] + inset * .62), ((tg['z0'] + tg['z1']) / 2, tg['y1'] - inset * .62)]
    P = pl.P * 1000
    for i, (z, y) in enumerate(pts):
        near = np.argmin((P[:, 1] - y) ** 2 + (P[:, 2] - z) ** 2); x0 = P[near, 0]
        dome(charts, probe, '%s.rivet%d' % (name, i), s, z, y, r, h, part, group, material, x0=x0 - s * .1, sink=.35)


def build_mk18(log=print):
    m = mk18_b2_model; charts = m.build(); body, mag = 'mk18#0', 'mk18#6'
    _remap(charts, {'anodize': 'blackened', 'lower': 'blackened', 'control': 'crimson', 'ceramic': 'rail', 'vent': 'vent',
                    'muzzle': 'gunmetal', 'tube': 'gunmetal_dark', 'bare': 'gunmetal', 'pin': 'rivet', 'carrier': 'chrome',
                    'stock': 'stock', 'grip': 'grip', 'rubber': 'rubber', 'magazine': 'mag'},
           [(lambda c: c.name.startswith('charging-latch-grip'), 'crimson')])
    pb, pm = Probe(charts, [body]), Probe(charts, [mag]); g, gm = 'body', 'magazine'
    for side, z0, z1, y0, y1, motif in ((-1, 130, 203, 33, 80, 'riot_skull'), (1, -86, -4, 35, 76, 'riot_bolt')):
        pl = plaque(charts, pb, 'riot-plaque.%+d' % side, side, z0, z1, y0, y1, body, g, motif, log=log)
        _corner_rivets(charts, pb, 'riot-plaque.%+d' % side, pl, body, g, mids=True)
    for side in (-1, 1):
        dome(charts, pb, 'skull-bolt.%+d' % side, side, -66, 15, 5.6, 2.9, body, g, 'skullbolt', density=1.6, kind='skullbolt', fine=True)
    for i, (a0, a1) in enumerate(((296, 318), (456, 478))):
        band(charts, pb, 'handguard-tape.%d' % i, 'z', a0, a1, body, g, 'tape', th=1.15, radius=7.0)
    band(charts, pm, 'mag-tape', 'y', -114, -98, mag, gm, 'tape', th=1.1, radius=4.0)
    band(charts, pm, 'mag-volt-band', 'y', -176, -168, mag, gm, 'voltband', th=.9, radius=4.0)
    return m, charts


def paint_mk18(ctx):
    mat = ctx.chart.material; x, y, z = _xyz(ctx); st = PLAQUE_STYLES['mk18']
    if mat == 'blackened': return blackened(ctx, '#1a1b1e', 1)
    if mat == 'rail':
        col, sm, h = blackened(ctx, '#202125', 2, wear_amt=1.4)
        side = smoothstep(.5, .8, np.abs(ctx.N[..., 0]))  # hazard chevrons on the rail flanks near the muzzle
        return hazard_mix(ctx, col, sm, h, smoothstep(505, 509, z) * side, CRIMSON, '#121214', 6.0, seed=101)
    if mat == 'vent':  # vent spine plates: black with a volt trim line round each heat window
        col, sm, h = blackened(ctx, '#1d1e22', 3)
        trim = np.abs(np.mod(z - 266 + 13, 26) - 13); trim = smoothstep(10.4, 9.6, trim) * smoothstep(8.4, 9.2, trim) * smoothstep(50, 53, y) * smoothstep(70, 67, y)
        return mix(col, srgb(VOLT), trim * .9), mix(sm, .6, trim), h + .03 * trim
    if mat == 'crimson': return paint(ctx, CRIMSON, 71, chip=.5)
    if mat == 'gunmetal': return gunmetal(ctx)
    if mat == 'gunmetal_dark': return gunmetal(ctx, (.1, .1, .105), 21)
    if mat == 'chrome': return chrome(ctx)
    if mat == 'rivet': return rivet(ctx)
    if mat == 'skullbolt': return skull_bolt(ctx, VOLT)
    if mat == 'stock':
        col, sm, h = polymer(ctx, '#18191b', 51)
        sidef = smoothstep(.5, .8, np.abs(ctx.N[..., 0]))
        return hazard_mix(ctx, col, sm, h, sidef * smoothstep(-352, -348, z) * smoothstep(-300, -304, z), VOLT, '#121214', 7.0, seed=102)
    if mat == 'grip': return polymer(ctx, '#151617', 52, stipple=.12)
    if mat == 'rubber': return rubber(ctx)
    if mat == 'mag':
        col, sm, h = blackened(ctx, '#202125', 4, hammer=.02)
        return hazard_mix(ctx, col, sm, h, smoothstep(-194, -198, y), CRIMSON, '#121214', 7.5, seed=103)
    if mat == 'tape': return tape(ctx, CRIMSON, 91)
    if mat == 'voltband': return volt_paint(ctx)
    if mat == 'plaque': return plaque_face(ctx, st)
    if mat == 'plaque_rim': return plaque_rim(ctx, st)
    if mat == 'cavity': return cavity(ctx)
    if mat == 'brass': return brass(ctx)
    if mat == 'copper': return brass(ctx, (.6, .34, .22))
    raise KeyError(mat)


def build_rfb(log=print):
    m = rfb_b2_model; charts = m.build(); body, mag = 'rfb#0', 'rfb#1'
    _remap(charts, {'chassis': 'midnight', 'collar': 'bronze', 'metal': 'gunmetal', 'pin': 'rivet', 'resin': 'crimson',
                    'upper': 'midnight_steel', 'forearm': 'vent_insert', 'grip': 'grip', 'rubber': 'rubber', 'barrel': 'gunmetal_dark',
                    'magazine': 'mag', 'handle': 'crimson'},
           [(lambda c: c.name.startswith('forward-vent') and c.name.endswith('floor'), 'glow')])
    pb, pm = Probe(charts, [body]), Probe(charts, [mag]); g, gm = 'body', 'magazine'
    for side in (-1, 1):
        pl = plaque(charts, pb, 'phantom-plaque.%+d' % side, side, -436, -334, 4, 58, body, g, 'phantom', log=log)
        _corner_rivets(charts, pb, 'phantom-plaque.%+d' % side, pl, body, g, material='bronze', mids=True)
    band(charts, pm, 'mag-tape', 'y', -122, -108, mag, gm, 'tape', th=1.1, radius=4.0)
    band(charts, pm, 'mag-bronze', 'y', -165, -158, mag, gm, 'bronze', th=1.0, radius=4.0)
    return m, charts


def _rfb_vents(ctx):
    """Recessed angled racing vents on the bullpup flanks: 0 outside, 1 inside, plus the lip ring."""
    x, y, z = _xyz(ctx); best = np.full(y.shape, 1e3, F32)
    for k in range(4):
        z0 = -318 + k * 21; poly = np.array([(z0, 28), (z0 + 10, 28), (z0 + 30, 78), (z0 + 20, 78)], F32)
        best = np.minimum(best, sd_polygon(z, y, poly))
    side = smoothstep(.6, .85, np.abs(ctx.N[..., 0]))
    return smoothstep(.25, -.25, best) * side, smoothstep(.9, .3, np.abs(best)) * side, best

def paint_rfb(ctx):
    mat = ctx.chart.material; x, y, z = _xyz(ctx); st = PLAQUE_STYLES['rfb']
    if mat in ('midnight', 'midnight_steel'):
        p = ctx.P; n = fbm(p * .06, 4, seed=201); flake = smoothstep(.9, .97, value(p * 9.0, 202))
        col = srgb('#141a2e') * (.75 + .4 * n)[..., None]; col = mix(col, srgb('#4b4f8a'), flake * .55)
        wear = edge_wear(ctx, .07, .18, seed=203) * (1.3 if mat == 'midnight_steel' else 1.0); sc = scratches(p, .5, 204)
        col = mix(col, srgb('#9a9ca6'), np.clip(wear * .85 + sc * .45, 0, 1)); col = col * (1 - .35 * crevice(ctx))[..., None]
        sm = .66 + .06 * n + .1 * flake - .3 * sc; h = .004 * (flake - .5) - .01 * sc
        if mat == 'midnight':
            inside, lip, _ = _rfb_vents(ctx)
            glow = mix(srgb(VIOLET), srgb(VOLT), smoothstep(30, 76, y))
            col = mix(col, glow * 1.0, inside); col = mix(col, srgb('#c9b06e'), lip * (1 - inside) * .55)
            sm = mix(sm, .7, inside); h = h - .55 * inside
            side = smoothstep(.6, .85, np.abs(ctx.N[..., 0]))  # pin-stripes along the upper flank
            pin1 = smoothstep(.9, .5, np.abs(y - 86)); pin2 = smoothstep(1.7, 1.2, np.abs(y - 82))
            stripes = side * smoothstep(-470, -466, z) * smoothstep(30, 26, z)
            col = mix(col, srgb(VOLT), pin1 * stripes); col = mix(col, srgb(VIOLET), pin2 * stripes)
            h = h + .02 * (pin1 + pin2) * stripes
        return col, sm, h
    if mat == 'vent_insert':  # forearm plates: violet anodised steel framing the vents
        col, sm, h = paint(ctx, '#2a1450', 211, chip=.4, gloss=.6); return col, sm, h
    if mat == 'glow':
        g = mix(srgb(VIOLET), srgb(VOLT), smoothstep(60, 78, y)); return _full(ctx, g), np.full(y.shape, .7, F32), np.zeros(y.shape, F32)
    if mat == 'crimson': return paint(ctx, CRIMSON, 212, chip=.6)
    if mat == 'bronze': return bronze(ctx)
    if mat == 'gunmetal': return gunmetal(ctx, seed=213)
    if mat == 'gunmetal_dark': return gunmetal(ctx, (.1, .1, .11), 214)
    if mat == 'rivet': return rivet(ctx)
    if mat == 'grip': return polymer(ctx, '#121522', 215, stipple=.12)
    if mat == 'rubber': return rubber(ctx)
    if mat == 'mag':
        col, sm, h = blackened(ctx, '#151a28', 216, hammer=.02)
        return hazard_mix(ctx, col, sm, h, smoothstep(-174, -178, y) * smoothstep(-199, -196, y), VIOLET, '#0c0e16', 6.5, seed=217)
    if mat == 'tape': return tape(ctx, CRIMSON, 218)
    if mat == 'plaque': return plaque_face(ctx, st)
    if mat == 'plaque_rim': return plaque_rim(ctx, st)
    if mat == 'cavity': return cavity(ctx)
    if mat == 'brass': return brass(ctx)
    if mat == 'copper': return brass(ctx, (.6, .34, .22))
    raise KeyError(mat)


def build_ump(log=print):
    m = ump_model; charts = m.build(); body, mag = 'ump#0', 'ump#1'
    _remap(charts, {'nightcoat': 'blackened', 'phosphate': 'gunmetal', 'darksteel': 'gunmetal_dark', 'cutsteel': 'chrome',
                    'polymer': 'poly', 'grip': 'paracord', 'accent': 'volt', 'magpoly': 'mag', 'rubber': 'rubber', 'satin': 'chrome'},
           [(lambda c: c.name.startswith('sight.'), 'sight')])
    pb, pm = Probe(charts, [body]), Probe(charts, [mag]); g, gm = _theme_parts(charts, body), _theme_parts(charts, mag)
    for side, z0, z1, motif in ((1, 152, 272, 'anarchy_strip'), (-1, 124, 272, 'anarchy_strip'), (1, -72, 30, 'anarchy_badge'), (-1, -72, -6, 'anarchy_badge')):
        pl = plaque(charts, pb, 'anarchy-plaque.%+d.%d' % (side, z0), side, z0, z1, 40, 62, body, g, motif, t=1.7, log=log)
        _corner_rivets(charts, pb, 'anarchy-plaque.%+d.%d' % (side, z0), pl, body, g, inset=3.6, r=1.55, h=1.1)
    band(charts, pm, 'mag-tape', 'y', -246, -230, mag, gm, 'tape', th=1.1, radius=4.0)
    band(charts, pm, 'mag-volt-band', 'y', -150, -143, mag, gm, 'voltband', th=.9, radius=4.0)
    for side in (-1, 1):  # riveted magazine: two columns of rivets down each side
        for y in (-105, -125, -170, -190, -210):
            zl, zh = pm.extreme(2, 0, y, -1), pm.extreme(2, 0, y, 1)
            for zz in (zl + 7.5, zh - 7.5):
                dome(charts, pm, 'mag-rivet.%+d.%d.%d' % (side, -y, int(zz > (zl + zh) / 2)), side, zz, y, 1.6, 1.1, mag, gm, 'rivet')
    return m, charts


def paracord(ctx, base=CRIMSON, tracer='#111111', seed=300):
    """Cobra-weave paracord: rows of pillowed knots, fibre twist, a black tracer strand."""
    x, y, z = _xyz(ctx); w_side = np.abs(ctx.N[..., 0]) >= np.abs(ctx.N[..., 2]); v = np.where(w_side, z, x)
    row = np.floor(y / 3.6); fy = np.mod(y / 3.6, 1.0); fv = np.mod(v / 6.4 + .5 * row, 1.0)
    knot = (1 - (2 * fy - 1) ** 2) ** .6 * (1 - (2 * fv - 1) ** 2) ** .5
    fibre = value(np.stack([v * 3.0 - y * 3.0, y * .5, x * .2], -1), seed); tr = (np.mod(row, 5) == 0).astype(F32)
    col = mix(srgb(base), srgb(tracer), tr * .85) * (.62 + .3 * knot + .14 * fibre)[..., None]
    col = col * (1 - .35 * crevice(ctx))[..., None]; grime = smoothstep(.5, .85, fbm(ctx.P * .1, 3, seed=seed + 1)); col = mix(col, srgb('#2b1b1d'), grime * .35)
    return col, .2 + .1 * knot, .34 * knot + .03 * fibre

def paint_ump(ctx):
    mat = ctx.chart.material; x, y, z = _xyz(ctx); st = PLAQUE_STYLES['ump']
    if mat == 'blackened': return blackened(ctx, '#1b1c20', 301, wear_amt=1.25)
    if mat == 'gunmetal': return gunmetal(ctx, (.24, .245, .26), 302, wear_amt=1.5)
    if mat == 'gunmetal_dark': return gunmetal(ctx, (.1, .1, .105), 303)
    if mat == 'chrome': return chrome(ctx)
    if mat == 'sight':
        col, sm, h = gunmetal(ctx, (.1, .1, .105), 304); top = ctx.chart.P[:, 1].max() * 1000
        dot = smoothstep(top - 5.5, top - 4.5, y); return mix(col, srgb(VOLT), dot), mix(sm, .62, dot), h
    if mat == 'poly':
        col, sm, h = polymer(ctx, '#17181b', 305)
        side = smoothstep(.55, .8, np.abs(ctx.N[..., 0]))  # crimson slash across the stock
        slash = smoothstep(2.2, 1.6, np.abs((z + 300) * .45 - (y - 30))) * side * smoothstep(-420, -410, z) * smoothstep(-180, -190, z)
        return mix(col, srgb(CRIMSON) * .8, slash), sm, h + .02 * slash
    if mat == 'paracord': return paracord(ctx)
    if mat == 'volt' or mat == 'voltband': return volt_paint(ctx)
    if mat == 'mag':
        col, sm, h = blackened(ctx, '#1f2024', 306, hammer=.02)
        return hazard_mix(ctx, col, sm, h, smoothstep(-268, -272, y), VOLT, '#121214', 7.0, seed=307)
    if mat == 'tape': return tape(ctx, CRIMSON, 308)
    if mat == 'rubber': return rubber(ctx)
    if mat == 'rivet': return rivet(ctx)
    if mat == 'plaque': return plaque_face(ctx, st)
    if mat == 'plaque_rim': return plaque_rim(ctx, st)
    if mat == 'cavity': return cavity(ctx)
    if mat == 'brass': return brass(ctx)
    if mat == 'copper': return brass(ctx, (.6, .34, .22))
    raise KeyError(mat)


def _build_mp5_tactical_base():
    """Redesigned HK MP5A3 Tactical silhouette (same 7 slots & exact VR grip/mag/barrel/bolt datums as mp5_model)."""
    RECEIVER, RETIRED_SIGHT, FOREARM, BARREL, FURNITURE, MAG, BOLT = range(7)
    m = SmgModel('mp5')

    # --- 1. Crisp stamped-steel HK MP5 upper receiver + tubular upper spine + claw rail ---
    def stamping(z, a):
        gate = np.clip((z + 52) / 22, 0, 1) * np.clip((218 - z) / 26, 0, 1)
        return -np.sign(np.cos(a)) * 3.0 * np.exp(-((np.sin(a) + .18) / .11) ** 2) * gate

    smg_sectioned(m, 'receiver.stamping', [
        (-68, 0, 56, 25, 36), (-56, 0, 56, 28, 39), (150, 0, 56, 28, 39),
        (216, 0, 56, 28, 39), (242, 0, 56, 27, 37), (250, 0, 56, 24, 33),
    ], RECEIVER, 'bluecoat', power=.42, wall=3.8,
       windows=((104, 192, -16, 18), (0, 114, 162, 194)), scallop=stamping, detail=1.15)
    # Iconic HK cylindrical upper spine hugging top of stamped receiver
    m.round('receiver.top_tube', [(-68, 15.5), (-60, 17.5), (244, 17.5), (252, 15.5)],
            (0, 84, 0), RECEIVER, 'bluecoat', 'frame', axis='z', n=24)
    # Internal dark shadow wall so ejection port and charging slot never show light through
    smg_sectioned(m, 'receiver.chamber_wall', [
        (-10, 0, 58, 3, 24), (4, 0, 58, 4, 28), (186, 0, 58, 4, 28), (200, 0, 54, 3, 18),
    ], RECEIVER, 'cavity', power=.52, detail=.45)
    # Low-profile claw-mount Picatinny rail along top of receiver (clears reflex foot at y=104)
    smg_rail(m, 'receiver.rail', -44, 212, 95, RECEIVER)
    # Machined rear end-cap housing with side rail guide sleeves
    smg_sectioned(m, 'receiver.endcap', [
        (-92, 0, 52, 27, 38), (-84, 0, 52, 31, 42), (-68, 0, 52, 31, 42), (-62, 0, 52, 29, 40),
    ], RECEIVER, 'phosphate', power=.38, detail=.95)
    for sign, tag in ((-1, 'L'), (1, 'R')):
        smg_sectioned(m, f'receiver.rail_channel.{tag}', [
            (-92, sign * 29.5, 50, 5.5, 10.5), (-82, sign * 30.5, 50, 6.0, 11.0),
            (-58, sign * 30.5, 50, 6.0, 11.0), (-50, sign * 28.5, 50, 4.5, 9.0),
        ], RECEIVER, 'darksteel', power=.38, detail=.8)
    for y, z in ((40, -76), (34, -44), (28, 38), (30, 208)):
        smg_pin(m, f'receiver.pin{z}', y, z, -31, 31, 3.6, RECEIVER, 'phosphate', 'frame')

    # --- 2. Bolt carrier & charging handle (exact animation datums preserved) ---
    smg_sectioned(m, 'action.carrier', [
        (98, 17, 62, 5.5, 10), (105, 18, 62, 7.0, 14),
        (184, 18, 62, 7.0, 14), (192, 17, 62, 5.5, 11),
    ], BOLT, 'cutsteel', 'bolt', power=.46)
    m.round('charge.stem', [(-52, 4.0), (-46, 4.8), (-28, 4.5), (-22, 4.0)],
            (0, 62, 100), BOLT, 'cutsteel', 'bolt', axis='x', n=18)
    m.loft('charge.paddle', [
        (-56, 62, 100, 10, 18, 3.5), (-52, 62, 100, 12, 24, 4.5),
        (-45, 62, 100, 12, 24, 4.5), (-42, 62, 100, 10, 19, 3.5),
    ], BOLT, 'phosphate', 'bolt', axis='x', steps=6, points=4)

    # --- 3. Iconic HK MP5 cocking tube, hooded circular front sight, tactical vented handguard ---
    # Cylindrical upper cocking tube running from receiver to front sight tower
    m.round('forend.cocking_tube', [
        (244, 15.5), (254, 14.5), (506, 14.5), (518, 15.8), (528, 15.8), (533, 13.5),
    ], (0, 84, 0), FOREARM, 'bluecoat', 'frame', axis='z', n=24)
    # Forward HK slap charging handle knob on left side of cocking tube (iconic MP5 silhouette)
    m.round('forend.slap_stem', [(-28, 4.5), (-22, 5.2), (-12, 5.0)],
            (0, 88, 434), FOREARM, 'darksteel', 'frame', axis='x', n=16)
    m.round('forend.slap_knob', [(-38, 6.2), (-35, 8.2), (-24, 8.2), (-21, 6.5)],
            (0, 91, 442), FOREARM, 'oxidebronze', 'frame', axis='x', n=18)
    # Front sight tower / triple-frame gas block linking barrel (y=45) and cocking tube (y=84)
    smg_sectioned(m, 'forend.sight_tower', [
        (500, 0, 74, 15, 36), (506, 0, 76, 17, 38), (522, 0, 76, 17, 38), (528, 0, 74, 14, 34),
    ], FOREARM, 'darksteel', power=.42, detail=.9)
    # Iconic HK circular hooded front sight ring (open steel ring around glowing volt post)
    ring_n = 16
    ring_ang = np.linspace(0, 2 * np.pi, ring_n, endpoint=False)
    for idx in range(ring_n):
        a0, a1 = ring_ang[idx], ring_ang[(idx + 1) % ring_n]
        r_in, r_out = 11.0, 14.8
        cy = 118.0
        quad = [
            (r_in * np.cos(a0), cy + r_in * np.sin(a0)),
            (r_out * np.cos(a0), cy + r_out * np.sin(a0)),
            (r_out * np.cos(a1), cy + r_out * np.sin(a1)),
            (r_in * np.cos(a1), cy + r_in * np.sin(a1)),
        ]
        m.plate(f'forend.hood_seg{idx}', quad, FOREARM, 'darksteel', 'frame',
                axis='z', depths=(504, 524), density=.48)
    m.box('forend.sight_post', (0, 112.5, 514), (3.2, 13.0, 5.5), 0.7, FOREARM, 'volt_sight', 'frame')
    # Sleek beveled tactical MP5 handguard with 4 recessed side cooling vents
    fg_vents = [(z, z + 24, a, b) for z in (296, 336, 376, 416) for a, b in ((-24, 14), (166, 204))]
    smg_sectioned(m, 'forend.taper', [
        (244, 0, 38, 25, 30), (256, 0, 38, 27.5, 33), (336, 0, 37, 27.5, 32),
        (438, 0, 38, 25.5, 29), (492, 0, 41, 23, 25), (506, 0, 44, 19.5, 21),
    ], FOREARM, 'forend', power=.38, wall=4.0, windows=fg_vents, detail=.92)
    # Dark inner handguard liner behind vents so cooling slots show deep shadow
    smg_sectioned(m, 'forend.vent_liner', [
        (284, 0, 38, 19, 21), (456, 0, 39, 17.5, 19),
    ], FOREARM, 'cavity', power=.46, detail=.45)
    # Underside tactical rail + compact angled handstop
    m.box('forend.under_rail', (0, 3.5, 375), (21, 7, 190), 1.6, FOREARM, 'phosphate', 'frame')
    for idx, z in enumerate(range(292, 462, 18)):
        m.box(f'forend.under_lug{idx}', (0, -0.5, z), (23, 4.5, 8.5), 0.9, FOREARM, 'darksteel', 'frame')
    smg_sectioned(m, 'forend.handstop', [
        (-22, 468, 0, 10, 9), (-12, 464, 0, 14, 11), (4, 456, 0, 19, 12),
    ], FOREARM, 'graphite', axis='y', power=.42, detail=.8)

    # --- 4. Heavy barrel + MP5 tri-lug + mean slotted tactical compensator ---
    smg_muzzle(m, 'chamber_and_barrel', 45, [
        (195, 12), (206, 14), (222, 12.5), (508, 12.5), (524, 15.5), (542, 15.5),
        (545, 13.0), (566, 13.0), (570, 17.5), (615, 17.5), (620, 14.5),
    ], 6.0, BARREL)
    for i, a in enumerate(np.linspace(0, 2 * np.pi, 3, endpoint=False)):
        radial = np.array([np.cos(a), np.sin(a)])
        tangent = np.array([-radial[1], radial[0]])
        contour = [r * radial + t * tangent + (0, 45) for r, t in
                   ((12.5, -5), (17.5, -4), (19.5, -2.5), (19.5, 2.5), (17.5, 4), (12.5, 5))]
        m.plate(f'barrel.lug{i}', contour, BARREL, 'phosphate', 'frame',
                axis='z', depths=(546, 558), density=.72)
    # Tactical compensator side gas-port collars
    for z in (582, 600):
        m.box(f'barrel.comp_rib{z}', (0, 45, z), (37, 25, 6), 1.4, BARREL, 'darksteel', 'frame')

    # --- 5. Iconic HK MP5A3 collapsible twin-rail stock + crisp SEF lower + grip ---
    for sign, tag in ((-1, 'L'), (1, 'R')):
        smg_sectioned(m, f'stock.rail.{tag}', [
            (-436, sign * 29.0, 50, 4.6, 8.0), (-420, sign * 29.0, 50, 4.8, 8.2),
            (-90, sign * 29.0, 50, 4.8, 8.2), (-78, sign * 29.0, 50, 4.4, 7.6),
        ], FURNITURE, 'darksteel', power=.36, detail=.88)
        # Sleek lower angled bracing strut from rail into lower buttpad heel
        smg_sectioned(m, f'stock.brace.{tag}', [
            (-436, sign * 21.0, -48, 5.0, 7.5), (-408, sign * 25.0, -14, 4.5, 7.0),
            (-366, sign * 28.0, 42, 4.5, 7.0),
        ], FURNITURE, 'phosphate', power=.40, detail=.78)
    # Crisp MP5A3 buttstock bridge & angled tactical buttframe (straight horizontal upper line!)
    smg_sectioned(m, 'stock.bridge', [
        (-446, 0, 50, 29, 20), (-436, 0, 50, 32.5, 22), (-420, 0, 50, 32.5, 22), (-414, 0, 50, 29, 19),
    ], FURNITURE, 'graphite', power=.38, detail=.9)
    smg_sectioned(m, 'stock.comb', [
        (-448, 0, -4, 21, 70), (-442, 0, -4, 24, 74), (-428, 0, -4, 24, 74), (-422, 0, -4, 20, 68),
    ], FURNITURE, 'graphite', power=.40, detail=.92)
    smg_sectioned(m, 'stock.pad', [
        (-458, 0, -4, 21, 70), (-454, 0, -4, 25, 75), (-444, 0, -4, 25, 75),
    ], FURNITURE, 'rubber', power=.42, detail=.88)

    # Crisp SEF lower trigger housing (mating cleanly with receiver bottom)
    smg_sectioned(m, 'lower.trigger_pack', [
        (-66, 0, 8, 22, 18), (-50, 0, 4, 25.5, 22),
        (58, 0, 2, 25.5, 22), (120, 0, 2, 24.5, 22), (160, 0, 4, 23, 21),
    ], FURNITURE, 'graphite', power=.42, detail=.96)
    # Exact VR grip position & angle preserved, sharper tactical facets
    smg_sectioned(m, 'grip.backstrap', [
        (-199, -47, 0, 28, 19), (-190, -44, 0, 33, 22), (-156, -29, 0, 33, 22),
        (-116, -14, 0, 31, 21), (-75, 0, 0, 28, 20), (-41, 13, 0, 30, 22), (-8, 12, 0, 37, 24),
    ], FURNITURE, 'checkered', axis='y', power=.48, detail=1.40)
    m.box('grip.basecap', (0, -200, -47), (42, 8, 62), 2.0, FURNITURE, 'phosphate', 'frame')
    m.bow('trigger.bow', [(-15, 43), (-47, 62), (-84, 75), (-96, 105), (-89, 137), (-58, 158), (-30, 159)],
          7.0, 22, FURNITURE, 'graphite', 'frame')
    m.bow('trigger.curved', [(-19, 98), (-35, 91), (-55, 94), (-71, 105)],
          5.2, 8, FURNITURE, 'phosphate', 'frame')
    smg_pin(m, 'selector', -4, 52, -28, 28, 6.4, FURNITURE, 'cutsteel', 'frame')
    for s, tag in ((-1, 'L'), (1, 'R')):
        m.box(f'selector.lever.{tag}', (s * 28, -6, 43), (7, 7.5, 23), 2.2, FURNITURE, 'oxidebronze', 'frame')

    # --- 6. Flared HK magwell + iconic curved 30-round 9mm MP5 magazine ---
    smg_well(m, 'magwell',
             [(-61, 212, -2.5, 84, 52, 6), (-55, 211, -2.5, 88, 56, 6),
              (-28, 205, -2.5, 85, 54, 6), (22, 201, -2.5, 82, 50, 7)],
             [(-61, 212, -2.5, 72, 42, 5), (-44, 208, -2.5, 71, 42, 5), (-28, 205, -2.5, 69, 42, 5)],
             -28, 'bluecoat')
    smg_vertical_mag(m, MAG, [
        (-270, 294, -2.5, 68, 37, 5), (-252, 282, -2.5, 67, 36, 5),
        (-206, 257, -2.5, 67, 36, 5), (-165, 240, -2.5, 66, 36, 5),
        (-122, 228, -2.5, 65, 36, 5), (-82, 217, -2.5, 64, 35, 5),
        (-61, 212, -2.5, 63, 35, 5), (-42, 208, -2.5, 60, 34, 5),
    ], 'magoxide', -39, (183, 234), 13)
    # Flared stamped magazine baseplate + HK paddle mag release
    m.box('mag.baseplate', (-2.5, -272, 295), (42, 9, 73), 2.0, MAG, 'phosphate', 'mag')
    smg_pin(m, 'mag.catch', -31, 168, -28, 28, 4.6, RECEIVER, 'darksteel', 'frame')
    m.box('mag.paddle', (0, -45, 161), (13, 26, 11), 2.2, RECEIVER, 'oxidebronze', 'frame')

    return smg_finish(m)


def build_mp5(log=print):
    m = mp5_model; charts = _build_mp5_tactical_base(); body, mag = 'mp5#0', 'mp5#5'
    _remap(charts, {'bluecoat': 'etched', 'phosphate': 'gunmetal', 'cutsteel': 'chrome', 'graphite': 'poly', 'rubber': 'rubber',
                    'forend': 'corrugated', 'checkered': 'grip', 'oxidebronze': 'crimson', 'magoxide': 'mag', 'darksteel': 'gunmetal_dark',
                    'satin': 'chrome', 'cavity': 'cavity', 'volt_sight': 'voltband'})
    pb, pm = Probe(charts, [body]), Probe(charts, [mag]); g, gm = _theme_parts(charts, body), _theme_parts(charts, mag)
    pf = Probe(charts, ['mp5#2'])
    for side, z0, z1, y0, y1 in ((1, 6, 96, 40, 68), (-1, 122, 232, 40, 68)):
        pl = plaque(charts, pb, 'static-plaque.%+d' % side, side, z0, z1, y0, y1, body, g, 'static_wave', log=log)
        _corner_rivets(charts, pb, 'static-plaque.%+d' % side, pl, body, g)
    band(charts, pf, 'forend-hazard', 'z', 254, 268, 'mp5#2', _theme_parts(charts, 'mp5#2'), 'hazardband', th=1.0, radius=7.0)
    band(charts, pm, 'mag-volt-band', 'y', -124, -116, mag, gm, 'voltband', th=.9, radius=4.0)
    band(charts, pm, 'mag-tape', 'y', -206, -192, mag, gm, 'tape', th=1.1, radius=4.0)
    return m, charts


def paint_mp5(ctx):
    mat = ctx.chart.material; x, y, z = _xyz(ctx); st = PLAQUE_STYLES['mp5']
    if mat == 'etched':  # dark blued gunmetal, acid-etched with static waves (frosted, slightly recessed)
        col, sm, h = gunmetal(ctx, (.075, .08, .09), 401, wear_amt=1.2, polish=.62)
        wave = np.zeros(y.shape, F32)
        for k, (y0, per, amp) in enumerate(((36, 9, 2.5), (60, 7, 3.2), (93, 11, 2.2))):
            tri = np.abs(np.mod((z + 13 * k) / per, 1) - .5) * 4 - 1; d = np.abs(y - y0 - amp * tri)
            wave = np.maximum(wave, smoothstep(.75, .35, d))
        wave = wave * smoothstep(.5, .8, np.abs(ctx.N[..., 0]))
        return mix(col, np.array([.3, .31, .33], F32), wave * .8), mix(sm, .3, wave), h - .05 * wave
    if mat == 'gunmetal': return gunmetal(ctx, (.25, .26, .27), 402, wear_amt=1.4)
    if mat == 'gunmetal_dark': return gunmetal(ctx, (.1, .1, .105), 403)
    if mat == 'chrome': return chrome(ctx)
    if mat == 'poly':  # buttstock frame: crimson + volt tactical accent stripe
        col, sm, h = polymer(ctx, '#161719', 404)
        side = smoothstep(.55, .8, np.abs(ctx.N[..., 0])) * smoothstep(-452, -445, z) * smoothstep(-414, -420, z)
        red = smoothstep(14.0, 12.0, np.abs(y - 12)) * side
        volt = smoothstep(3.0, 2.0, np.abs(y - 31)) * side
        col = mix(col, srgb(CRIMSON) * .88, red); col = mix(col, srgb(VOLT), volt)
        return col, mix(sm, .5, np.clip(red + volt, 0, 1)), h + .03 * np.clip(red + volt, 0, 1)
    if mat == 'grip':
        col, sm, h = polymer(ctx, '#141416', 405, stipple=.14)
        side = smoothstep(.5, .8, np.abs(ctx.N[..., 0])); band_ = smoothstep(-150, -146, y) * smoothstep(-120, -124, y) * side
        return mix(col, srgb(CRIMSON) * .85, band_), sm, h
    if mat == 'corrugated':  # rubberised corrugated wrap over the forend
        rib = .5 + .5 * np.cos(2 * np.pi * z / 3.4); zone = smoothstep(284, 288, z) * smoothstep(500, 496, z)
        col, sm, h = polymer(ctx, '#151517', 406, stipple=.03)
        dust = (1 - rib) * zone * smoothstep(.4, .7, fbm(ctx.P * .12, 3, seed=407))
        col = mix(col, srgb('#5b5852'), dust * .5); col = col * (1 - .25 * (1 - rib) * zone)[..., None]
        return col, sm + .12 * rib * zone, h + .45 * rib * zone
    if mat == 'hazardband':
        col, sm, h = paint(ctx, '#121214', 408, chip=.3)
        return hazard_mix(ctx, col, sm, h, np.ones(y.shape, F32), CRIMSON, VOLT, 6.0, chip=.45, seed=409, relief=.0)
    if mat == 'crimson': return paint(ctx, CRIMSON, 410)
    if mat == 'mag':
        col, sm, h = blackened(ctx, '#1c1d21', 411, hammer=.02)
        return hazard_mix(ctx, col, sm, h, smoothstep(-242, -246, y), CRIMSON, '#121214', 6.5, seed=412)
    if mat == 'voltband': return volt_paint(ctx)
    if mat == 'tape': return tape(ctx, CRIMSON, 413)
    if mat == 'rubber': return rubber(ctx)
    if mat == 'rivet': return rivet(ctx)
    if mat == 'plaque': return plaque_face(ctx, st)
    if mat == 'plaque_rim': return plaque_rim(ctx, st)
    if mat == 'cavity': return cavity(ctx)
    if mat == 'brass': return brass(ctx)
    if mat == 'copper': return brass(ctx, (.6, .34, .22))
    raise KeyError(mat)


def build_mp9(log=print):
    m = mp9_model; charts = m.build(); body, mag = 'mp9#0', 'mp9#1'
    _remap(charts, {'coat': 'speedcoat', 'oxide': 'gunmetal_dark', 'polymer': 'poly', 'rubber': 'rubber', 'inlay': 'volt',
                    'liner': 'cavity_steel', 'steel': 'gunmetal', 'magsteel': 'mag', 'titanium': 'chrome'},
           [(lambda c: c.name == 'suppressor.core', 'shroud'), (lambda c: c.name.startswith('sight.'), 'sight')])
    pb, pm = Probe(charts, [body]), Probe(charts, [mag]); g, gm = _theme_parts(charts, body), _theme_parts(charts, mag)
    for side in (-1, 1):
        pl = plaque(charts, pb, 'volt-plaque.%+d' % side, side, -78, -28, 34, 65, body, g, 'volt_skull', log=log)
        _corner_rivets(charts, pb, 'volt-plaque.%+d' % side, pl, body, g, inset=3.8, r=1.6, h=1.15)
    band(charts, pm, 'mag-volt-band', 'y', -152, -144, mag, gm, 'voltband', th=.9, radius=3.5)
    band(charts, pm, 'mag-tape', 'y', -198, -184, mag, gm, 'tape', th=1.1, radius=3.5)
    return m, charts


def paint_mp9(ctx):
    mat = ctx.chart.material; x, y, z = _xyz(ctx); st = PLAQUE_STYLES['mp9']
    if mat == 'speedcoat':  # distressed blackened receiver with raised angled speed stripes
        col, sm, h = blackened(ctx, '#1c1d21', 501, wear_amt=1.3)
        w = z + .85 * y; side = smoothstep(.5, .8, np.abs(ctx.N[..., 0])) * smoothstep(-20, -14, z)
        def stripe(a, b):
            return smoothstep(a - .4, a + .4, w) * smoothstep(b + .4, b - .4, w)
        red = stripe(118, 140) * side; v1 = stripe(146, 154) * side; v2 = stripe(160, 164) * side; v3 = stripe(-6, 4) * side
        chips = smoothstep(.66, .7, fbm(ctx.P * .45, 4, seed=502)); ew = edge_wear(ctx, .06, .17, seed=503)
        keep = 1 - np.clip(chips * .6 + ew, 0, 1)
        col = mix(col, srgb(CRIMSON), red * keep); col = mix(col, srgb(VOLT), np.clip(v1 + v2 + v3, 0, 1) * keep)
        any_ = np.clip(red + v1 + v2 + v3, 0, 1)
        return col, mix(sm, .58, any_ * keep), h + .14 * any_
    if mat == 'shroud':  # perforated heat shroud: staggered round vents, heat-blued between them
        a = np.arctan2(y - 45, x); arc = a * 23.0
        row = np.floor((z - 290) / 5.2); fz = np.mod((z - 290) / 5.2, 1.0) - .5; fa = np.mod(arc / 5.2 + .5 * row, 1.0) - .5
        hole = smoothstep(.36, .3, np.hypot(fz, fa)) * smoothstep(296, 300, z) * smoothstep(394, 390, z)
        col, sm, h = gunmetal(ctx, (.16, .165, .18), 504, polish=.55)
        heat = smoothstep(300, 360, z) * smoothstep(392, 370, z) * .35; col = mix(col, np.array([.18, .12, .28], F32), heat)
        col = mix(col, np.array([.008, .008, .009], F32), hole); col = mix(col, srgb(VOLT) * .5, hole * smoothstep(.3, .1, np.hypot(fz, fa)) * .3)
        return col, mix(sm, .2, hole), h - .5 * hole
    if mat == 'sight':
        col, sm, h = gunmetal(ctx, (.1, .1, .105), 505); top = ctx.chart.P[:, 1].max() * 1000
        dot = smoothstep(top - 4.0, top - 3.0, y); return mix(col, srgb(VOLT), dot), mix(sm, .62, dot), h
    if mat == 'gunmetal': return gunmetal(ctx, (.26, .27, .28), 506, wear_amt=1.4)
    if mat == 'gunmetal_dark': return gunmetal(ctx, (.1, .1, .108), 507, wear_amt=1.3)
    if mat == 'cavity_steel': return gunmetal(ctx, (.05, .05, .055), 508, wear_amt=.3, polish=.4)
    if mat == 'chrome': return chrome(ctx)
    if mat == 'poly':
        col, sm, h = polymer(ctx, '#151619', 509)
        stripe = smoothstep(1.4, .9, np.abs(y + 2 - .4 * (z - 100) * 0)) * smoothstep(.5, .8, np.abs(ctx.N[..., 0]))
        return mix(col, srgb(CRIMSON) * .85, stripe), sm, h
    if mat == 'volt' or mat == 'voltband': return volt_paint(ctx)
    if mat == 'mag':
        col, sm, h = blackened(ctx, '#1d1e22', 510, hammer=.02)
        return hazard_mix(ctx, col, sm, h, smoothstep(-201, -205, y), VOLT, '#121214', 6.0, seed=511)
    if mat == 'tape': return tape(ctx, CRIMSON, 512)
    if mat == 'rubber': return rubber(ctx)
    if mat == 'rivet': return rivet(ctx)
    if mat == 'plaque': return plaque_face(ctx, st)
    if mat == 'plaque_rim': return plaque_rim(ctx, st)
    if mat == 'cavity': return cavity(ctx)
    if mat == 'brass': return brass(ctx)
    if mat == 'copper': return brass(ctx, (.6, .34, .22))
    raise KeyError(mat)


GUNS = {  # profile: (skin id, label, builder, painter, bolt travel for the state preview mm, bolt parts)
    'mk18': ('riot', 'RIOT', build_mk18, paint_mk18, 60, ('mk18#7',)),
    'rfb': ('phantom', 'PHANTOM', build_rfb, paint_rfb, 45, ('rfb#2',)),
    'ump': ('anarchy', 'ANARCHY', build_ump, paint_ump, 38, ('ump#2',)),
    'mp5': ('static', 'STATIC', build_mp5, paint_mp5, 40, ('mp5#6',)),
    'mp9': ('volt', 'VOLT', build_mp9, paint_mp9, 40, ('mp9#2',)),
}
MAG_PART = {'mk18': 'mk18#6', 'rfb': 'rfb#1', 'ump': 'ump#1', 'mp5': 'mp5#5', 'mp9': 'mp9#1'}


def build_gun(profile, log=print):
    skin, label, builder, painter, travel, bolts = GUNS[profile]
    model, charts = builder(log=log)
    seen = {}
    for c in charts:  # some base models reuse a name for mirrored pieces; keep every name unique
        k = seen.get(c.name, 0); seen[c.name] = k + 1
        if k: c.name = '%s~%d' % (c.name, k)
    bad = kit.validate(charts)
    if bad: raise ValueError('%s: %s' % (profile, bad[:8]))
    for c in charts: c.metallic = metallic_of(c.material)
    return model, charts


# ====================================================================================== bake, install, preview
def _guid(name): return uuid.uuid5(uuid.NAMESPACE_URL, 'ashfall-speed/weaponskins/' + name).hex


def bake_gun(profile, work, size, ss, log=print):
    skin = GUNS[profile][0]; painter = GUNS[profile][3]
    model, charts = build_gun(profile, log)
    scale, used = atlas.pack(charts, size)
    groups = sorted({c.group for c in charts})
    ao = [(lambda c, g=g: c.group == g, lambda c, g=g: c.group == g) for g in groups]
    def paint_fn(ctx):
        col, sm, h = painter(ctx)
        shape = ctx.P.shape[:2]
        return dict(albedo=np.broadcast_to(np.asarray(col, F32), shape + (3,)).astype(F32), smooth=np.clip(np.broadcast_to(np.asarray(sm, F32), shape), .04, .95),
                    height=np.broadcast_to(np.asarray(h, F32), shape) * .001, metallic=metallic_of(ctx.chart.material))
    d = os.path.join(work, '%s-%s-%d-ss%d' % (profile, skin, size, ss)); os.makedirs(d, exist_ok=True); t0 = time.time()
    res = bake.bake(charts, paint_fn, size=size, ss=ss, cache_dir=os.path.join(d, 'cache'), ao_groups=ao, log=lambda *a: None)
    bake.save(res, os.path.join(d, 'albedo.png'), os.path.join(d, 'surface.png'))
    for c in charts: c.metallic = metallic_of(c.material)
    info = dict(profile=profile, skin=skin, charts=len(charts), triangles=int(sum(len(c.T) for c in charts)), vertices=int(sum(len(c.P) for c in charts)),
                atlas_px_per_mm=round(scale / 1000, 3), atlas_fill=round(used, 3), bake_seconds=round(time.time() - t0, 1), dir=d)
    log(json.dumps(info))
    return model, charts, d, info


def install_gun(profile, model, charts, bake_dir, dest=DEST, log=print):
    skin, label = GUNS[profile][0], GUNS[profile][1]
    index = json.load(open(os.path.join(dest, 'index.json'))); row = [r for r in index['profiles'] if r['id'] == profile][0]
    for art in row['arts']:  # the slots this skin replaces must sit at the offsets the game uses
        for part in art['parts']:
            off = export.slot_offset(model.ART_OFFSET, art['name'], part['index'])
            assert np.allclose(part['offset'], off), ('offset differs from index', art['name'], part)
    slot_meshes = export.slots(charts, model.EMPTY_SLOTS, model.ART_OFFSET)
    base = '%s-%s' % (profile, skin)
    names = dict(file=base + '.skinbin', albedo=base + '-albedo.png', surface=base + '-surface.png', astc=base + '.r26t', proxy=base + '-proxy.r26t')
    staged = []; tmp = lambda n: os.path.join(dest, n + '.tmp')  # noqa: E731
    stats = export.write_skinbin(tmp(names['file']), slot_meshes); staged.append(names['file'])
    for key, src in (('albedo', 'albedo.png'), ('surface', 'surface.png')):
        Image.open(os.path.join(bake_dir, src)).save(tmp(names[key]), format='PNG', optimize=True); staged.append(names[key])
    entry = dict(id=skin, label=label, file=names['file'], albedo=names['albedo'], surface=names['surface'])
    if texpack.available():
        a_png, s_png = tmp(names['albedo']), tmp(names['surface'])
        open(tmp(names['astc']), 'wb').write(texpack.astc_record(a_png, 'albedo') + texpack.astc_record(s_png, 'surface'))
        open(tmp(names['proxy']), 'wb').write(texpack.proxy_record(a_png, 'albedo') + texpack.proxy_record(s_png, 'surface'))
        staged += [names['astc'], names['proxy']]
        entry.update(astc=names['astc'], proxy=names['proxy'], crc=[texpack.crc32_file(a_png), texpack.crc32_file(s_png)])
    else:
        log('WARNING: astcenc missing, no .r26t files')
    for n in staged:
        os.replace(tmp(n), os.path.join(dest, n))
        meta = os.path.join(dest, n + '.meta')
        if not os.path.exists(meta): open(meta, 'w', newline='\n').write(META % _guid(n))
    sizes = {n: os.path.getsize(os.path.join(dest, n)) for n in staged}
    per_slot = {'%s#%d' % k: dict(vertices=int(len(v['P'])), triangles=int(len(v['T']))) for k, v in sorted(slot_meshes.items())}
    return entry, dict(stats, bytes=sizes, slots=per_slot)


def _shifted(c, dz=0.0, dy=0.0):
    import copy
    d = copy.copy(c); d.P = c.P + np.array([0, dy, dz]) * .001
    return d


def render_gun(profile, charts, bake_dir, tile=(640, 360)):
    sh = shade.Shader(os.path.join(bake_dir, 'albedo.png'), os.path.join(bake_dir, 'surface.png'))
    sh.light_dir = np.array([.45, .72, .35]); sh.light_color = np.array([1.0, .97, .92]) * 2.2
    sh.fill_dir = np.array([-.65, .3, -.5]); sh.fill_color = np.array([.6, .68, .78]) * .75
    P = np.vstack([c.P for c in charts]); lo, hi = P.min(0), P.max(0); c0 = (lo + hi) / 2; L = hi[2] - lo[2]
    bg = (.30, .32, .36); imgs, labels = [], []
    def shot(lbl, eye, tgt, fov=30, cs=charts):
        imgs.append(view.render(cs, tuple(eye), tuple(tgt), size=tile, fov=fov, mode='pbr', background=bg, supersample=2, shader=sh)); labels.append(lbl)
    shot('right side', (L * 1.3, c0[1] + .02, c0[2]), c0)
    shot('left side', (-L * 1.3, c0[1] + .02, c0[2]), c0)
    shot('three-quarter', (L * .8, c0[1] + L * .38, c0[2] + L * .75), c0)
    pl = [c for c in charts if c.material == 'plaque']
    for sd, nm in ((1, 'right'), (-1, 'left')):
        mine = [c for c in pl if c.tags['side'] == sd]
        if not mine: continue
        big = max(mine, key=lambda c: c.area); tg = big.tags; tz, ty = (tg['z0'] + tg['z1']) / 2000, (tg['y0'] + tg['y1']) / 2000
        span = max(tg['z1'] - tg['z0'], (tg['y1'] - tg['y0']) * 1.8) / 1000
        shot('%s relief plaque' % nm, (sd * span * 2.2, ty + .012, tz + sd * span * .25), (big.P[:, 0].mean(), ty, tz), fov=30)
    travel, bolts = GUNS[profile][4], GUNS[profile][5]; mag = MAG_PART[profile]
    moved = [(_shifted(c, dy=-110) if c.part == mag else _shifted(c, dz=-travel) if c.part in bolts else c) for c in charts]
    shot('reload: magazine out, bolt back', (L * 1.6, c0[1] - .05, c0[2] + L * .55), (c0[0], c0[1] - .06, c0[2]), cs=moved)
    return imgs, labels


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--work', default=os.environ.get('SPEED_WEAPONS_WORK', '/tmp/speed-weapons-suite-a'))
    ap.add_argument('--guns', default='mk18,rfb,ump,mp5,mp9')
    ap.add_argument('--fast', action='store_true', help='1024 px, 1x supersampling (look only)')
    ap.add_argument('--no-install', action='store_true')
    ap.add_argument('--sheet', default=None, help='contact sheet path (default: deliverables/wave3d-previews/suite-a-guns.png when installing)')
    a = ap.parse_args()
    size, ss = (1024, 1) if a.fast else (2048, 2)
    guns = a.guns.split(','); rows, labels, report = [], [], {}
    entries = {}
    if os.path.exists(INDEX_OUT) and not a.no_install:
        prev = json.load(open(INDEX_OUT)); entries = {p['id']: p for p in prev.get('profiles', [])}
    for g in guns:
        print('==', g, GUNS[g][1])
        model, charts, d, info = bake_gun(g, a.work, size, ss)
        imgs, lbls = render_gun(g, charts, d); rows += imgs; labels += ['%s %s: %s' % (g.upper(), GUNS[g][1], l) for l in lbls]
        if not a.no_install:
            entry, stats = install_gun(g, model, charts, d)
            entries[g] = dict(id=g, skins=[entry], triangles=stats['triangles'], vertices=stats['vertices'], slots=stats['slots'], bytes=stats['bytes'],
                              atlas_px_per_mm=info['atlas_px_per_mm'], texture_size=size)
            print(json.dumps(dict(profile=g, entry=entry, triangles=stats['triangles'])))
    if not a.no_install:
        out = dict(version=1, suite='A', wave='3D', note=('Skin entries for WeaponSkins/index.json: append each "skins" entry to the '
                   'profile row with the same id (rows keep their arts/offsets; these entries carry their own per-skin "file"). '
                   'triangles/vertices/slots/bytes/atlas_px_per_mm/texture_size are audit fields, not index fields.'),
                   profiles=[entries[k] for k in ('mk18', 'rfb', 'ump', 'mp5', 'mp9') if k in entries])
        json.dump(out, open(INDEX_OUT, 'w', newline='\n'), indent=1)
    sheet = a.sheet or (SHEET if not a.no_install else os.path.join(a.work, 'suite-a-preview.png'))
    os.makedirs(os.path.dirname(sheet), exist_ok=True)
    view.sheet(rows, 6, labels).save(sheet); print('sheet', sheet)


if __name__ == '__main__':
    main()

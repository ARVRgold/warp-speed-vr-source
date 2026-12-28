"""Vehicle-scale helpers on top of the fine gun-skin kit (tools/gunskins/fine/kit.py).

All builder inputs are millimetres in Unity model space (x right, y up, z forward, left-handed); charts store metres.
Every helper returns a list of charts. Normals point outward (front faces), checked by kit.validate.
"""
import sys
import numpy as np

sys.path.insert(0, '/home/you/ashfall/tools/gunskins')
from fine import kit  # noqa: E402


def unit(v):
    v = np.asarray(v, float)
    return v / np.maximum(1e-12, np.linalg.norm(v, axis=-1, keepdims=True))


def chaikin(points, n=2):
    pts = np.asarray(points, float)
    for _ in range(n):
        q = [pts[0]]
        for a, b in zip(pts[:-1], pts[1:]):
            q += [.75 * a + .25 * b, .25 * a + .75 * b]
        q.append(pts[-1])
        pts = np.asarray(q)
    return pts


def resample(points, step):
    pts = np.asarray(points, float)
    d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))])
    n = max(2, int(np.ceil(d[-1] / step)) + 1)
    x = np.linspace(0, d[-1], n)
    return np.stack([np.interp(x, d, pts[:, k]) for k in range(3)], 1)


def rmf(path, ref=(0, 1, 0)):
    """Rotation-minimising frame (double reflection) along a sampled path: tangent, n1, n2 per point."""
    P = np.asarray(path, float)
    T = np.gradient(P, axis=0)
    T = unit(T)
    ref = np.asarray(ref, float)
    if abs(T[0] @ unit(ref)) > .95:
        ref = np.array([1.0, 0, 0]) if abs(T[0][0]) < .9 else np.array([0, 0, 1.0])
    n1 = [unit(np.cross(ref, T[0]))]
    for i in range(len(P) - 1):
        v1 = P[i + 1] - P[i]
        c1 = v1 @ v1
        if c1 < 1e-12:
            n1.append(n1[-1]); continue
        rL = n1[-1] - (2 / c1) * (v1 @ n1[-1]) * v1
        tL = T[i] - (2 / c1) * (v1 @ T[i]) * v1
        v2 = T[i + 1] - tL
        c2 = v2 @ v2
        r = rL - (2 / c2) * (v2 @ rL) * v2 if c2 > 1e-12 else rL
        n1.append(unit(r))
    n1 = np.asarray(n1)
    n2 = np.cross(T, n1)
    return T, n1, n2


def _orient(f, us, vs, centre_fn):
    """True when cross(du, dv) points toward the section centre (so the chart must be flipped)."""
    U, V = np.meshgrid(us, vs[:-1], indexing='ij')
    P = f(U, V)
    du = f(U + 1e-3, V) - f(U - 1e-3, V)
    dv = f(U, V + 1e-3) - f(U, V - 1e-3)
    n = np.cross(du, dv)
    return bool((n * (P - centre_fn(U))).sum() < 0)


def pipe(name, points, r, part, material, group, nseg=12, step=None, smooth=2, density=1.0, caps=True,
         r1=None, ref=(0, 1, 0), tags=None):
    """Round tube of radius r (mm) along a polyline (Chaikin-smoothed). r1 tapers to the end radius."""
    pts = chaikin(points, smooth) if smooth else np.asarray(points, float)
    if step:
        pts = resample(pts, step)
    T, n1, n2 = rmf(pts, ref)
    k = np.arange(len(pts), dtype=float)
    rr = np.linspace(r, r if r1 is None else r1, len(pts))

    def at(U, arr):
        return np.stack([np.interp(U, k, arr[:, i]) for i in range(arr.shape[1])], -1)

    def centre(U):
        return at(U, pts)

    def f(U, V):
        a = 2 * np.pi * V
        rad = np.interp(U, k, rr)[..., None]
        return centre(U) + rad * (np.cos(a)[..., None] * unit(at(U, n1)) + np.sin(a)[..., None] * unit(at(U, n2)))

    vs = np.linspace(0, 1, nseg + 1)
    flip = _orient(f, k, vs, centre)
    out = [kit.surface(name, f, k, vs, part, material, group, flip=flip, density=density, wrap_v=True, tags=tags)]
    if caps:
        out.append(kit.disc(name + '.cap0', pts[0], -T[0], rr[0], part, material, group, n=nseg, density=density))
        out.append(kit.disc(name + '.cap1', pts[-1], T[-1], rr[-1], part, material, group, n=nseg, density=density))
    return out


def loft(name, stations, part, material, group, nseg=32, density=1.0, axis=None, caps=(True, True), tags=None,
         seam=-90.0):
    """Superellipse sections lofted along an axis frame.

    stations: rows (s, cx, cy, a, b, e[, bl]) in mm: position along the axis, section centre offset (along ex, ey),
    half width a (ex), half height b (ey; bl = lower half height when given), superellipse exponent e (2 = ellipse).
    axis: (origin, ex, ey, ez) basis; default Unity model axes with the loft along +z.
    """
    S = np.asarray([list(s) + ([s[4]] if len(s) == 6 else []) for s in stations], float)
    origin, ex, ey, ez = (np.zeros(3), np.array([1.0, 0, 0]), np.array([0, 1.0, 0]), np.array([0, 0, 1.0])) if axis is None else [np.asarray(v, float) for v in axis]
    k = np.arange(len(S), dtype=float)

    def col(U, j):
        return np.interp(U, k, S[:, j])

    def section(U):
        return origin + col(U, 0)[..., None] * ez + col(U, 1)[..., None] * ex + col(U, 2)[..., None] * ey

    def f(U, V):
        t = np.radians(seam) + 2 * np.pi * V
        e = col(U, 5)
        c, s = np.cos(t), np.sin(t)
        x = np.sign(c) * np.abs(c) ** (2 / e) * col(U, 3)
        hb = np.where(s >= 0, col(U, 4), col(U, 6))
        y = np.sign(s) * np.abs(s) ** (2 / e) * hb
        return section(U) + x[..., None] * ex + y[..., None] * ey

    us = k
    vs = np.linspace(0, 1, nseg + 1)
    flip = _orient(f, us, vs, section)
    out = [kit.surface(name, f, us, vs, part, material, group, flip=flip, density=density, wrap_v=True, tags=tags)]
    for end, want in ((0, caps[0]), (len(S) - 1, caps[1])):
        if not want or S[end, 3] < 1 or S[end, 4] < 1:
            continue
        ring = f(np.full(nseg, float(end)), np.linspace(0, 1, nseg, endpoint=False))
        c = section(np.array(float(end)))
        normal = -ez if end == 0 else ez
        es = unit(ex); et = unit(np.cross(normal, es))
        loop = np.stack([(ring - c) @ es, (ring - c) @ et], 1)
        if (loop[:, 0] * np.roll(loop[:, 1], -1) - np.roll(loop[:, 0], -1) * loop[:, 1]).sum() < 0:
            loop = loop[::-1]
        out.append(kit.planar(name + ('.rear' if end == 0 else '.front'), c, es, et, loop, part, material, group, density=density))
    return out


def plate(name, origin, ea, eb, outline, t0, t1, part, material, group, density=1.0, rim=None, holes=(), tags=None):
    """Extruded flat plate: outline in (ea, eb) mm, thickness from t0 to t1 along cross(ea, eb). Both faces."""
    return kit.prism(name, origin, ea, eb, np.asarray(outline, float), t0, t1, part, material, group, cap0=True, cap1=True,
                     density=density, rim_material=rim, holes=holes, tags=tags)


def box(name, centre, size, part, material, group, r=6, rot=None, density=1.0, rim=None):
    """Rounded-corner box: size (x, y, z) mm about centre, optional 3x3 rotation."""
    R = np.eye(3) if rot is None else np.asarray(rot, float)
    ea, eb, ez = R[:, 0], R[:, 1], R[:, 2]
    # prism extrudes along cross(ea, eb) = +z for a left-handed basis in numpy terms: check orientation
    n = np.cross(ea, eb)
    if n @ ez < 0:
        eb = -eb
    outline = kit.rrect(size[0], size[1], r, 3)
    return kit.prism(name, np.asarray(centre, float), ea, eb, outline, -size[2] / 2, size[2] / 2, part, material, group,
                     cap0=True, cap1=True, density=density, rim_material=rim)


def lathe_axis(name, profile, centre, axis, part, material, group, nseg=32, density=1.0, inward=False, tags=None,
               crisp=.5):
    """Surface of revolution: profile rows (h, r) mm along `axis` through `centre`."""
    proto = kit.lathe(name, np.asarray(profile, float), 0.0, part, material, group, nseg=nseg, inward=inward,
                      density=density, tags=tags, crisp=crisp)
    a = unit(np.asarray(axis, float))
    side = unit(np.cross([0, 1.0, 0] if abs(a[1]) < .9 else [1.0, 0, 0], a))
    up = np.cross(a, side)
    M = np.stack([side, up, a], 1)   # local x, y, z -> world
    proto.P = proto.P @ M.T + np.asarray(centre, float) * kit.MM
    proto.N = proto.N @ M.T
    return [proto]


def rot_x(deg):
    a = np.radians(deg); c, s = np.cos(a), np.sin(a)
    return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])


def rot_y(deg):
    a = np.radians(deg); c, s = np.cos(a), np.sin(a)
    return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])


def rot_z(deg):
    a = np.radians(deg); c, s = np.cos(a), np.sin(a)
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])


def moved(chart, R=None, t_mm=(0, 0, 0), name=None):
    """Copy of a chart rotated by R (3x3, proper rotation) then translated by t (mm). Keeps its atlas fields, so a
    moved copy of a baked chart samples the same texels (used to place instanced parts in previews and builds)."""
    import copy
    c = copy.copy(chart)
    R = np.eye(3) if R is None else np.asarray(R, float)
    assert np.linalg.det(R) > 0, 'moved() takes proper rotations only; build mirrored parts with side=-1'
    t = np.asarray(t_mm, float) * kit.MM
    c.P = chart.P @ R.T + t
    c.N = chart.N @ R.T
    if chart.plane is not None:
        o, es, et, outer, holes = chart.plane
        c.plane = (R @ o + t, R @ es, R @ et, outer, holes)
    if name:
        c.name = name
    return c

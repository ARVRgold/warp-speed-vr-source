"""Small geometry helpers for items (millimetres in, fine.kit charts out). Unity model space: x right, y up, z forward."""
import numpy as np
from fine import kit
from speedfine import shapes as S

TAU = 2 * np.pi
Y = (0, 1, 0)


def rev(charts, name, profile_yr, part, material, prep=0, nseg=48, inward=False, density=1.0, origin=(0, 0, 0), axis=Y, ref=(1, 0, 0), crisp=.02):
    """Surface of revolution about +y (profile (y, r) mm, bottom to top)."""
    return S.revolve(charts, name, profile_yr, origin, axis, part, material, 'item', ref=ref, nseg=nseg, inward=inward, density=density,
                     tags={'prep': prep}, crisp=crisp)


def cyl_patch(charts, name, r, y0, y1, a0, a1, part, material, prep=0, nu=24, nv=8, density=1.0, rfun=None):
    """Patch of a y-axis cylinder at radius r between angles a0..a1 (radians; x = cos a * r, z = -sin a * r, the
    convention of R23BananaPeelGeometry) and heights y0..y1 mm. Faces outward."""
    def f(U, V):
        a = a0 + (a1 - a0) * V; y = y0 + (y1 - y0) * U; rr = r if rfun is None else rfun(y, a)
        return np.stack([np.cos(a) * rr, y, -np.sin(a) * rr], -1)
    c = kit.surface(name, f, np.linspace(0, 1, nu + 1), np.linspace(0, 1, nv + 1), part, material, 'item', outward=('dir', (0, 0, 0)), density=density, tags={'prep': prep})
    # orient outward from the axis
    radial = c.P * 1000 * np.array([1, 0, 1])
    if (c.N * radial).sum() < 0:
        c = kit.surface(name, f, np.linspace(0, 1, nu + 1), np.linspace(0, 1, nv + 1), part, material, 'item', flip=True, density=density, tags={'prep': prep})
    charts.append(c); return c


def frames(pts):
    """Parallel-transport frames along a polyline (n,3)."""
    t = np.gradient(pts, axis=0); t /= np.linalg.norm(t, axis=1, keepdims=True)
    ref = np.array([0, 1., 0]) if abs(t[0][1]) < .9 else np.array([1., 0, 0])
    n = np.cross(t[0], ref); n /= np.linalg.norm(n); ns = [n]
    for i in range(1, len(pts)):
        n = ns[-1] - t[i] * (ns[-1] @ t[i]); n /= np.linalg.norm(n); ns.append(n)
    ns = np.array(ns); bs = np.cross(t, ns)
    return t, ns, bs


def resample(pts, step=1.0):
    pts = np.asarray(pts, float); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))]
    s = np.linspace(0, d[-1], max(4, int(d[-1] / step) + 1))
    return np.stack([np.interp(s, d, pts[:, k]) for k in range(3)], 1)


def tube(charts, name, pts, r, part, material, prep=0, nseg=10, density=1.0, step=1.0):
    """Round wire along a polyline (mm). Open ends (hide them in other parts or keep them tiny)."""
    P = resample(pts, step); t, n, b = frames(P); k = np.arange(len(P), dtype=float)
    rr = np.interp(np.linspace(0, 1, len(P)), np.linspace(0, 1, len(r)), np.asarray(r, float)) if np.ndim(r) else np.full(len(P), float(r))

    def f(U, V):
        i = np.clip(U, 0, len(P) - 1); i0 = np.floor(i).astype(int); i1 = np.minimum(i0 + 1, len(P) - 1); w = (i - i0)[..., None]
        c = P[i0] * (1 - w) + P[i1] * w; nn = n[i0] * (1 - w) + n[i1] * w; bb = b[i0] * (1 - w) + b[i1] * w
        rad = (rr[i0] * (1 - w[..., 0]) + rr[i1] * w[..., 0])[..., None]; a = V[..., None] * TAU
        return c + rad * (np.cos(a) * nn + np.sin(a) * bb)
    c = kit.surface(name, f, k, np.linspace(0, 1, nseg + 1), part, material, 'item', flip=False, density=density, wrap_v=True, tags={'prep': prep})
    # outward test
    i = np.clip(np.round(np.linspace(0, len(P) - 1, len(c.P) // (nseg + 1))).astype(int), 0, len(P) - 1)
    cen = np.repeat(P[i], nseg + 1, axis=0)[:len(c.P)] * .001
    if (c.N * (c.P - cen)).sum() < 0:
        c = kit.surface(name, f, k, np.linspace(0, 1, nseg + 1), part, material, 'item', flip=True, density=density, wrap_v=True, tags={'prep': prep})
    charts.append(c); return c


def sphere(charts, name, center, r, part, material, prep=0, nseg=20, density=1.0):
    prof = [(-r + 1e-3, 0)] + [(r * np.sin(a), r * np.cos(a)) for a in np.linspace(-np.pi / 2 + .15, np.pi / 2 - .15, 9)] + [(r - 1e-3, 0)]
    return rev(charts, name, prof, part, material, prep, nseg=nseg, density=density, origin=center, crisp=.001)


def box(charts, name, center, half, part, material, prep=0, density=1.0, r=1.5):
    """Rounded box as a loft of superellipse sections along y (r unused beyond shaping)."""
    cx, cy, cz = center; hx, hy, hz = half

    def section(v, t):
        x, z = S.superellipse(t, hx, hz, 8.0); y = cy - hy + 2 * hy * np.asarray(v, float)
        return np.stack([cx + x, np.broadcast_to(y, np.shape(x)), cz - z], -1)
    return S.loft(charts, name, section, np.linspace(0, 1, 3), part, material, 'item', nu=40, density=density, tags={'prep': prep})


def safety_pin(charts, name, origin, along, side, normal, length, part, material='pin', prep=0, wire=1.5):
    """An oversized safety pin lying on a surface: origin = coil end centre (mm), along = direction to the clasp,
    side = direction across the pin (the two legs), normal = outward. Two legs, a coil and a folded clasp head."""
    o = np.asarray(origin, float); a = np.asarray(along, float); a /= np.linalg.norm(a); s = np.asarray(side, float); s /= np.linalg.norm(s)
    nrm = np.asarray(normal, float); nrm /= np.linalg.norm(nrm); gap = 7.0
    P = lambda u, v, h=0.0: o + a * u + s * v + nrm * h  # noqa: E731
    # leg 1 (shaft, ends in the clasp) and leg 2 (point) joined by a 1.5-turn coil at u = 0
    coil = [P(-1 - gap / 2 * np.sin(q), gap / 2 * np.cos(q), 2.0 + 1.3 * q / (3 * np.pi)) for q in np.linspace(0, 3 * np.pi, 48)]
    shaft = [P(-1, gap / 2, 2.0), P(length * .5, gap / 2, 2.6), P(length - 6, gap / 2, 2.6)]
    point = [P(-1, -gap / 2, 3.3), P(length * .5, -gap / 2 + .6, 2.4), P(length - 5, -gap / 2 + 1.5, 2.6)]
    tube(charts, name + '.shaft', np.array(shaft), wire, part, material, prep)
    tube(charts, name + '.point', np.array(point), np.linspace(wire, wire * .45, 3), part, material, prep)
    tube(charts, name + '.coil', np.array(coil), wire, part, material, prep)
    # clasp head: a folded plate as a flattened box
    cen = P(length - 4, 0, 2.6); hx = 7.5; hz = 1.9

    def section(v, t):
        x, y = S.superellipse(t, hx, gap / 2 + 2.8, 3.0); v = np.asarray(v, float)
        return cen + np.asarray(x)[..., None] * a + np.asarray(y)[..., None] * s + (-hz + 2 * hz * v)[..., None] * nrm
    S.loft(charts, name + '.clasp', section, np.linspace(0, 1, 3), part, material, 'item', nu=32, tags={'prep': prep})


def rot(yaw=0.0, pitch=0.0, roll=0.0):
    """Rotation matrix (columns = local x, y, z axes in item space) from yaw about y, then pitch about x, roll about z (rad)."""
    cy, sy, cp, sp, cr, sr = np.cos(yaw), np.sin(yaw), np.cos(pitch), np.sin(pitch), np.cos(roll), np.sin(roll)
    Ry = np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]]); Rx = np.array([[1, 0, 0], [0, cp, -sp], [0, sp, cp]]); Rz = np.array([[cr, -sr, 0], [sr, cr, 0], [0, 0, 1]])
    return Ry @ Rx @ Rz


def obox(charts, name, center, half, R, part, material, prep=0, density=1.0, n=8.0, cap_material=None):
    """Oriented rounded box: half extents in local axes, R columns = local axes. Lofted along local y. Tags carry
    centre/axes/half so paint can work in box-local millimetres."""
    c = np.asarray(center, float); R = np.asarray(R, float); hx, hy, hz = half

    def section(v, t):
        x, z = S.superellipse(t, hx, hz, n); y = -hy + 2 * hy * np.asarray(v, float)
        L = np.stack([x, np.broadcast_to(y, np.shape(x)), -z], -1)
        return c + L @ R.T
    start = len(charts)
    S.loft(charts, name, section, np.linspace(0, 1, 3), part, material, 'item', nu=48, density=density,
           tags={'prep': prep, 'center': c, 'R': R, 'half': np.asarray(half, float)}, cap_material=cap_material)
    return charts[start:]


def band(charts, name, loop_yz, x0, width, part, material, prep=0, offset=1.0, density=1.0):
    """A strap of tape round a bundle: closed polygon loop in the yz plane (mm, counter-clockwise seen from +x),
    pushed `offset` mm outward, swept from x0 - width/2 to x0 + width/2."""
    L = np.asarray(loop_yz, float); L = np.vstack([L, L[:1]])
    seg = np.linalg.norm(np.diff(L, axis=0), axis=1); s = np.r_[0, np.cumsum(seg)] / seg.sum()
    cen = L[:-1].mean(0)

    def section(v, t):
        t = np.asarray(t, float) % 1.0
        y = np.interp(t, s, L[:, 0]); z = np.interp(t, s, L[:, 1])
        d = np.stack([y - cen[0], z - cen[1]], -1); d /= np.maximum(np.linalg.norm(d, axis=-1, keepdims=True), 1e-6)
        x = x0 - width / 2 + width * np.asarray(v, float)
        return np.stack([np.broadcast_to(x, np.shape(y)), y + d[..., 0] * offset, z + d[..., 1] * offset], -1)
    start = len(charts)
    S.loft(charts, name, section, np.linspace(0, 1, 4), part, material, 'item', nu=96, density=density, cap0=False, cap1=False, tags={'prep': prep})
    return charts[start:]

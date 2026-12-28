"""Hard-surface builders for hand-modelled guns, on top of `fine.kit` charts (all inputs in millimetres).

The workhorse is `plate`: a 2D outline (with rounded corners from `fillet_loop`) extruded between two depths, every
edge rolled by a round or chamfered bevel, with through-holes and blind pockets that get their own walls, bevels and
floors. Receivers, stocks, triggers, rails, studs' bases and handles are plates; tubes and pins are `revolve`s;
grips and magazines are `loft`s; the slotted handguard is a `polytube`.

Conventions: Unity model space, left-handed, x right, y up, z forward. A plate's depth axis is n = cross(ea, eb):
its cap at d1 faces +n, its cap at d0 faces -n. Outlines are counter-clockwise in (a, b); holes any winding.
"""
import numpy as np
from fine import kit

TAU = 2 * np.pi


def _u(v):
    v = np.asarray(v, float); return v / np.maximum(1e-12, np.linalg.norm(v, axis=-1, keepdims=True))


def area2(loop):
    loop = np.asarray(loop, float); return float((loop[:, 0] * np.roll(loop[:, 1], -1) - np.roll(loop[:, 0], -1) * loop[:, 1]).sum())


def ccw(loop):
    loop = np.asarray(loop, float); return loop if area2(loop) > 0 else loop[::-1].copy()


def fillet_loop(pts, r, seg=2.0, min_arc=2):
    """Closed polygon -> dense loop with every corner rounded. r: one radius or one per corner (0 keeps a corner).
    seg: target arc segment length in mm. A radius is shrunk where the neighbouring edges are too short for it."""
    pts = np.asarray(pts, float); m = len(pts); rs = np.broadcast_to(np.asarray(r, float), (m,)).copy(); out = []
    for i in range(m):
        p0, p1, p2 = pts[i - 1], pts[i], pts[(i + 1) % m]
        l0, l1 = np.linalg.norm(p1 - p0), np.linalg.norm(p2 - p1); d0, d1 = (p1 - p0) / l0, (p2 - p1) / l1
        turn = np.arccos(np.clip(d0 @ d1, -1, 1)); ri = rs[i]
        if ri <= 0 or turn < 1e-4: out.append(p1); continue
        t = min(ri * np.tan(turn / 2), .495 * l0, .495 * l1); ri = t / np.tan(turn / 2)
        a = p1 - d0 * t; cr = d0[0] * d1[1] - d0[1] * d1[0]
        nl = np.array([-d0[1], d0[0]]) if cr > 0 else np.array([d0[1], -d0[0]]); c = a + nl * ri
        a0 = np.arctan2(*(a - c)[::-1]); k = max(min_arc, int(np.ceil(turn * ri / seg)))
        ang = a0 + np.sign(cr) * turn * np.linspace(0, 1, k + 1)
        out += list(np.stack([c[0] + ri * np.cos(ang), c[1] + ri * np.sin(ang)], 1))
    return kit.dedupe(np.array(out), 1e-4)


def densify(loop, step):
    """Adds points along long straight edges (keeps texel->surface mapping and bevel normals well behaved)."""
    loop = np.asarray(loop, float); out = []
    for i in range(len(loop)):
        a, b = loop[i], loop[(i + 1) % len(loop)]; n = max(1, int(np.ceil(np.linalg.norm(b - a) / step)))
        out += [a + (b - a) * k / n for k in range(n)]
    return np.array(out)


def vertex_normals(loop):
    """Outward unit normals of a CCW loop at its vertices (mitred so an offset keeps edges parallel)."""
    e = np.roll(loop, -1, 0) - loop; e = _u(e); n_e = np.stack([e[:, 1], -e[:, 0]], 1)   # right normal of each edge
    n_prev = np.roll(n_e, 1, 0); s = n_prev + n_e; d = 1 + (n_prev * n_e).sum(1)
    return s / np.maximum(d, .2)[:, None]


def offset(loop, d):
    """CCW loop offset outward by d (negative = inward)."""
    return loop + vertex_normals(loop) * d


def _profile(depth0, depth1, b0, b1, kind='round', ns=3):
    """Rim cross-section from the top cap edge (d1) down to the bottom cap edge (d0): [(inset, depth)]."""
    out = []
    def arc(b, top):
        if b <= 0: return [(0.0, depth1 if top else depth0)]
        if kind == 'chamfer': th = np.array([0, np.pi / 2])
        else: th = np.linspace(0, np.pi / 2, ns + 1)
        pts = [(b - b * np.sin(t), (depth1 - b + b * np.cos(t)) if top else (depth0 + b - b * np.cos(t))) for t in th]
        return pts if top else pts[::-1]
    out += arc(b1, True)
    if depth1 - b1 - (depth0 + b0) > 1e-3: pass
    out += arc(b0, False)
    return np.array(out, float)


def _split_runs(loop, max_len):
    """Unwrapped index runs [i0, ..., i1] (i1 may equal len(loop): the first point again) of at most max_len mm."""
    n = len(loop); seg = np.linalg.norm(np.roll(loop, -1, 0) - loop, axis=1); total = seg.sum()
    k = max(1, int(np.ceil(total / max_len))); target = total / k; runs = []; start = 0; acc = 0
    for i in range(n):
        acc += seg[i]
        if acc >= target and len(runs) < k - 1 and i + 1 - start >= 2:
            runs.append(list(range(start, i + 2))); start = i + 1; acc = 0
    if n + 1 - start >= 2 or not runs: runs.append(list(range(start, n + 1)))   # else the last run already ends at n
    return runs


def ring_surface(name, loop, frame, prof, part, material, group, outward_sign=1.0, density=1.0, max_len=260, tags=None, crisp_sides=False):
    """The rim around one loop: loop (n,2) in plate coords, prof [(inset, depth)], frame (origin, ea, eb, n).
    outward_sign +1 for an outer loop (CCW), -1 for a hole (its outward side is towards the hole's middle)."""
    origin, ea, eb, nn = frame; loop = np.asarray(loop, float)
    loop = ccw(loop); n = len(loop)
    vn = vertex_normals(loop) * (1.0 if outward_sign > 0 else -1.0)   # away from the material
    charts = []
    k_prof = np.arange(len(prof), dtype=float)
    for ri, run in enumerate(_split_runs(loop, max_len)):
        idx = [j % n for j in run]; pts = loop[idx]; nrm = vn[idx]; kk = np.arange(len(pts), dtype=float)

        def f(U, V, pts=pts, nrm=nrm, kk=kk):
            a = np.interp(U, kk, pts[:, 0]); b = np.interp(U, kk, pts[:, 1])
            na = np.interp(U, kk, nrm[:, 0]); nb = np.interp(U, kk, nrm[:, 1])
            ins = np.interp(V, k_prof, prof[:, 0]); dep = np.interp(V, k_prof, prof[:, 1])
            aa = a - na * ins; bb = b - nb * ins
            return origin + aa[..., None] * ea + bb[..., None] * eb + dep[..., None] * nn
        c = kit.surface('%s.%d' % (name, ri), f, kk, k_prof, part, material, group, flip=False, density=density, tags=tags)
        # orient: normals point to the outward side (away from material)
        N = c.N.reshape(len(kk), len(k_prof), 3)[:, len(k_prof) // 2]
        out_dir = nrm[:, :1] * ea + nrm[:, 1:2] * eb
        if (N * out_dir).sum() < 0:
            c = kit.surface('%s.%d' % (name, ri), f, kk, k_prof, part, material, group, flip=True, density=density, tags=tags)
        charts.append(c)
    return charts


def plate(charts, name, origin, ea, eb, outline, d0, d1, part, material, group, b0=1.0, b1=1.0, kind='round', ns=3,
          holes=(), density=1.0, rim_material=None, cap0=True, cap1=True, cap_material=None, tags=None, max_len=260,
          rim_density=None):
    """Bevelled plate. outline: CCW (n,2) dense loop in (a, b) mm. holes: list of dicts
        loop: (n,2) loop;  through: True (default) cuts both caps;  side: +1 / -1 (blind pocket in the d1 / d0 cap);
        depth: pocket depth mm;  floor: True puts a floor at the pocket bottom;  b: rim bevel of the hole (default 0.5);
        material / wall_material / floor_material: paint of the pocket;  density.
    Returns the list of charts it added."""
    origin = np.asarray(origin, float); ea = _u(ea); eb = _u(eb); nn = _u(np.cross(ea, eb)); frame = (origin, ea, eb, nn)
    outline = ccw(outline); start = len(charts); tags = dict(tags or {})
    hs = [dict(h) for h in holes]
    for h in hs: h['loop'] = ccw(np.asarray(h['loop'], float)); h.setdefault('through', 'side' not in h); h.setdefault('b', .5)
    # caps: outline inset by the edge bevel, holes grown by their bevel
    def cap_holes(side):
        out = []
        for h in hs:
            if h['through'] or h.get('side') == side: out.append(offset(h['loop'], h['b']))
        return out
    cm = cap_material or material
    for bb in (b0, b1):
        if bb > 0:
            o = offset(outline, -bb); e0 = np.roll(outline, -1, 0) - outline; e1 = np.roll(o, -1, 0) - o; bad = np.where((e0 * e1).sum(1) < 0)[0]
            if len(bad): raise ValueError('plate %s: a convex corner near %s (mm) is tighter than the %.1f mm bevel' % (name, outline[bad[0]].round(1).tolist(), bb))
    if cap1: charts.append(kit.planar(name + '.c1', origin + nn * d1, ea, eb, offset(outline, -b1), part, cm, group, holes=cap_holes(+1), density=density, tags=tags))
    if cap0:
        o = offset(outline, -b0); charts.append(kit.planar(name + '.c0', origin + nn * d0, eb, ea, o[:, ::-1], part, cm, group, holes=[h[:, ::-1] for h in cap_holes(-1)], density=density, tags=tags))
    prof = _profile(d0, d1, b0, b1, kind, ns)
    charts += ring_surface(name + '.rim', outline, frame, prof, part, rim_material or material, group, 1.0, rim_density or density, max_len, tags)
    for k, h in enumerate(hs):
        hb = h['b']; hm = h.get('wall_material', h.get('material', rim_material or material)); hd = h.get('density', density)
        if h['through']: hp = _profile(d0, d1, hb, hb, kind, 2)
        elif h['side'] > 0: hp = _profile(d1 - h['depth'], d1, 0.0, hb, kind, 2)
        else: hp = _profile(d0, d0 + h['depth'], hb, 0.0, kind, 2)
        charts += ring_surface('%s.h%d' % (name, k), h['loop'], frame, hp, part, hm, group, -1.0, hd, max_len, tags)
        if not h['through'] and h.get('floor', True):
            fm = h.get('floor_material', hm)
            if h['side'] > 0: charts.append(kit.planar('%s.h%d.floor' % (name, k), origin + nn * (d1 - h['depth']), ea, eb, h['loop'], part, fm, group, density=hd, tags=tags))
            else: charts.append(kit.planar('%s.h%d.floor' % (name, k), origin + nn * (d0 + h['depth']), eb, ea, h['loop'][:, ::-1], part, fm, group, density=hd, tags=tags))
    return charts[start:]


def rrect_loop(w, h, r, cx=0.0, cy=0.0, seg=1.5):
    """Rounded rectangle (CCW) of full size w x h centred at (cx, cy)."""
    pts = np.array([(cx + w / 2, cy - h / 2), (cx + w / 2, cy + h / 2), (cx - w / 2, cy + h / 2), (cx - w / 2, cy - h / 2)])
    return fillet_loop(pts, min(r, w / 2 - 1e-3, h / 2 - 1e-3), seg)


def slot_loop(length, width, cx, cy, angle_deg=0.0, seg=1.0):
    """Stadium (rounded slot) loop, long axis at angle from +a."""
    r = width / 2; L = max(length - width, 0); th = np.linspace(-np.pi / 2, np.pi / 2, max(6, int(np.pi * r / seg)) + 1)
    right = np.stack([L / 2 + r * np.cos(th), r * np.sin(th)], 1); left = np.stack([-L / 2 - r * np.cos(th), -r * np.sin(th)], 1)
    p = np.vstack([right, left]); a = np.radians(angle_deg); R = np.array([[np.cos(a), -np.sin(a)], [np.sin(a), np.cos(a)]])
    return kit.dedupe(p @ R.T + [cx, cy], 1e-4)


def circle_loop(r, cx=0.0, cy=0.0, n=None, seg=1.2):
    n = n or max(10, int(np.ceil(TAU * r / seg))); a = np.linspace(0, TAU, n, endpoint=False)
    return np.stack([cx + r * np.cos(a), cy + r * np.sin(a)], 1)


# --------------------------------------------------------------------------------------------- turned parts
def revolve(charts, name, profile, origin, axis, part, material, group, ref=None, nseg=28, inward=False, density=1.0, tags=None, crisp=0.02,
            a0=0.0, a1=TAU):
    """Surface of revolution about any axis. profile: (n,2) of (s along the axis from origin, r) mm. Kinks become two
    rows `crisp` apart (crisp edges). ref: a vector not parallel to the axis that fixes where the seam is."""
    origin = np.asarray(origin, float); ax = _u(axis); ref = np.asarray(ref if ref is not None else ((0, 1, 0) if abs(ax[1]) < .9 else (1, 0, 0)), float)
    e1 = _u(ref - ax * (ref @ ax)); e2 = np.cross(ax, e1)
    prof = np.asarray(profile, float); pts = [prof[0]]
    for i in range(1, len(prof) - 1):
        a, b, c = prof[i - 1], prof[i], prof[i + 1]; d0 = _u(b - a); d1 = _u(c - b)
        if (d0 * d1).sum() < .95: pts += [b - d0 * crisp, b + d1 * crisp]
        else: pts.append(b)
    pts.append(prof[-1]); pts = np.array(pts); k = np.arange(len(pts), dtype=float); full = abs(a1 - a0 - TAU) < 1e-6

    def f(U, V):
        s = np.interp(U, k, pts[:, 0]); r = np.interp(U, k, pts[:, 1]); a = a0 + V * (a1 - a0)
        return origin + s[..., None] * ax + (r * np.cos(a))[..., None] * e1 + (r * np.sin(a))[..., None] * e2
    vs = np.linspace(0, 1, nseg + 1)
    c = kit.surface(name, f, k, vs, part, material, group, flip=False, density=density, wrap_v=full, tags=tags)
    P = c.P * 1000 - origin; radial = P - (P @ ax)[:, None] * ax
    want = -1 if inward else 1
    if np.sign((c.N * radial).sum()) != want:
        c = kit.surface(name, f, k, vs, part, material, group, flip=True, density=density, wrap_v=full, tags=tags)
    charts.append(c); return c


def disc(charts, name, center, normal, r, part, material, group, r_in=0.0, density=1.0, tags=None, n=None):
    c = kit.disc(name, center, normal, r, part, material, group, r_in=r_in, n=n or max(16, int(TAU * r / 1.5)), density=density, tags=tags)
    charts.append(c); return c


# --------------------------------------------------------------------------------------------- lofts
def loft(charts, name, section, stations, part, material, group, nu=48, density=1.0, cap0=True, cap1=True, tags=None, cap_material=None,
         max_len=260, wrap=True):
    """Closed tube through sections. section(v, t) -> (..., 3) points mm for station parameter v in [0,1] and loop
    parameter t in [0,1) (counter-clockwise looking along the stations). stations: increasing v samples.
    The tube is cut into charts of at most max_len mm around the loop; the end caps are flat fans."""
    vs = np.asarray(stations, float); ts = np.linspace(0, 1, nu + 1); start = len(charts)
    # split the loop parameter by arc length at the widest station
    probe = section(np.full_like(ts, vs[len(vs) // 2]), ts); seg = np.linalg.norm(np.diff(probe, axis=0), axis=1); total = seg.sum()
    k = max(1, int(np.ceil(total / max_len))); cut = np.searchsorted(np.cumsum(seg) / total, np.linspace(0, 1, k + 1)[1:-1]) if k > 1 else []
    bounds = [0] + [int(c) + 1 for c in cut] + [nu]
    for j in range(len(bounds) - 1):
        tt = ts[bounds[j]:bounds[j + 1] + 1]
        f = lambda U, V, tt=tt: section(U, V)  # noqa: E731
        c = kit.surface('%s.s%d' % (name, j), f, vs, tt, part, material, group, flip=False, density=density, tags=tags)
        P = c.P * 1000; cen = np.array([section(np.array([v]), np.linspace(0, 1, 13)[:-1]).mean(0) for v in np.clip(vs, 0, 1)])
        # outward test: compare normal with direction from the station centroid
        grid = P.reshape(len(vs), len(tt), 3); N = c.N.reshape(len(vs), len(tt), 3)
        if (N * (grid - cen[:, None, :])).sum() < 0:
            c = kit.surface('%s.s%d' % (name, j), f, vs, tt, part, material, group, flip=True, density=density, tags=tags)
        charts.append(c)
    for v, nm, on in ((vs[0], 'cap0', cap0), (vs[-1], 'cap1', cap1)):
        if not on: continue
        ring = section(np.full(nu, v), ts[:-1]); cen = ring.mean(0)
        nrm = _u(np.cross(ring[nu // 4] - ring[0], ring[nu // 2] - ring[0]))
        es = _u(ring[0] - cen); et = np.cross(nrm, es)
        loc = np.stack([(ring - cen) @ es, (ring - cen) @ et], 1)
        ch = kit.planar('%s.%s' % (name, nm), cen, es, et, loc, part, cap_material or material, group, density=density, tags=tags)
        outward = (cen - section(np.array([.5]), np.linspace(0, 1, 13)[:-1]).mean(0))
        if (ch.N[0] @ outward) < 0:
            ch = kit.planar('%s.%s' % (name, nm), cen, et, es, loc[:, ::-1], part, cap_material or material, group, density=density, tags=tags)
        charts.append(ch)
    return charts[start:]


def superellipse(t, a, b, n=4.0):
    """Point on a superellipse |x/a|^n + |y/b|^n = 1 at loop parameter t in [0,1) (counter-clockwise from +x)."""
    th = t * TAU; c, s = np.cos(th), np.sin(th)
    return a * np.sign(c) * np.abs(c) ** (2 / n), b * np.sign(s) * np.abs(s) ** (2 / n)


# --------------------------------------------------------------------------------------------- slotted polygon tube
def polytube(charts, name, poly, r_fillet, z0, z1, wall, part, mat_out, mat_in, group, face_holes=None, density=1.0, in_density=.3,
             end_bevel=1.5, cap0=True, cap1=True, tags=None, max_len=260):
    """A tube along +z whose section is the convex CCW polygon `poly` (x, y) with rounded corners, `wall` thick,
    open at both ends with annular caps whose outer edge is chamfered by end_bevel. face_holes {face index: [loops
    in face coords (s from the face's first tangent point along the edge, t = z)]} cut slots through the wall.
    Face i runs from corner i to corner i+1."""
    poly = np.asarray(poly, float); m = len(poly); start = len(charts); tags = dict(tags or {}); face_holes = face_holes or {}
    zA, zB = z0 + end_bevel, z1 - end_bevel
    # corner fillet centres and tangent points
    cen = []; tp = []
    for i in range(m):
        p0, p1, p2 = poly[i - 1], poly[i], poly[(i + 1) % m]; d0, d1 = _u(p1 - p0), _u(p2 - p1); turn = np.arccos(np.clip(d0 @ d1, -1, 1))
        t = r_fillet * np.tan(turn / 2); a = p1 - d0 * t; b = p1 + d1 * t; nl = np.array([-d0[1], d0[0]]); cen.append(a + nl * r_fillet); tp.append((a, b))
    loop = fillet_loop(poly, r_fillet, seg=1.5)
    for i in range(m):
        A = tp[i][1]; B = tp[(i + 1) % m][0]; e = B - A; L = np.linalg.norm(e); e2 = e / L
        es = np.array([e2[0], e2[1], 0.0]); et = np.array([0, 0, 1.0]); org = np.array([A[0], A[1], zA])
        holes = [np.asarray(h, float) - [0, zA] for h in face_holes.get(i, [])]
        rect = np.array([(0, 0), (L, 0), (L, zB - zA), (0, zB - zA)])
        charts.append(kit.planar('%s.f%d' % (name, i), org, es, et, rect, part, mat_out, group, holes=holes, density=density, tags=dict(tags, face=i)))
        n_out = np.cross(es, et)
        for k, h in enumerate(face_holes.get(i, [])):
            h = np.asarray(h, float); hh = ccw(h); kk = np.arange(len(hh) + 1, dtype=float); pts = np.vstack([hh, hh[:1]])

            def f(U, V, pts=pts, kk=kk, A=A, es=es, n_out=n_out):
                s = np.interp(U, kk, pts[:, 0]); t = np.interp(U, kk, pts[:, 1])
                base = np.array([A[0], A[1], 0.0]) + s[..., None] * es + t[..., None] * np.array([0, 0, 1.0])
                return base - (V * wall)[..., None] * n_out
            c = kit.surface('%s.f%d.slot%d' % (name, i, k), f, kk, np.array([0.0, 1.0]), part, mat_out, group, flip=False, density=density, tags=dict(tags, face=i))
            ctr = np.array([A[0], A[1], 0]) + h[:, 0].mean() * es + h[:, 1].mean() * np.array([0, 0, 1.0])
            Pm = c.P * 1000; rel = Pm - ctr; rel -= (rel @ n_out)[:, None] * n_out
            if (c.N * rel).sum() > 0:  # wall normals must point into the slot (towards its middle)
                c = kit.surface('%s.f%d.slot%d' % (name, i, k), f, kk, np.array([0.0, 1.0]), part, mat_out, group, flip=True, density=density, tags=dict(tags, face=i))
            charts.append(c)
    for i in range(m):  # fillet strips
        c0 = cen[i]; a, b = tp[i]; th0 = np.arctan2(*(a - c0)[::-1]); th1 = np.arctan2(*(b - c0)[::-1])
        if th1 < th0: th1 += TAU
        ths = np.linspace(th0, th1, 5)
        f = lambda U, V, c0=c0: np.stack([c0[0] + r_fillet * np.cos(U), c0[1] + r_fillet * np.sin(U), V], -1)  # noqa: E731
        c = kit.surface('%s.r%d' % (name, i), f, ths, np.array([zA, zB]), part, mat_out, group, flip=False, density=density, tags=tags)
        if (c.N[:, :2] * (c.P[:, :2] * 1000 - c0)).sum() < 0:
            c = kit.surface('%s.r%d' % (name, i), f, ths, np.array([zA, zB]), part, mat_out, group, flip=True, density=density, tags=tags)
        charts.append(c)
    inner = offset(ccw(loop), -wall); mid = poly.mean(0)
    kk = np.arange(len(inner) + 1, dtype=float); pts = np.vstack([inner, inner[:1]])
    f = lambda U, V: np.stack([np.interp(U, kk, pts[:, 0]), np.interp(U, kk, pts[:, 1]), V], -1)  # noqa: E731
    for j, run in enumerate(_split_runs(inner, max_len)):
        uu = np.asarray(run, float)
        c = kit.surface('%s.in%d' % (name, j), f, uu, np.array([z0, z1]), part, mat_in, group, flip=False, density=in_density, tags=tags)
        if (c.N[:, :2] * (c.P[:, :2] * 1000 - mid)).sum() > 0:   # inward, towards the tube's middle
            c = kit.surface('%s.in%d' % (name, j), f, uu, np.array([z0, z1]), part, mat_in, group, flip=True, density=in_density, tags=tags)
        charts.append(c)
    frame_end = lambda z: (np.array([0, 0, z], float), np.array([1.0, 0, 0]), np.array([0, 1.0, 0]), np.array([0, 0, 1.0]))  # noqa: E731
    for z, zz, on, nm in ((z1, zB, cap1, 'front'), (z0, zA, cap0, 'rear')):
        if not on: continue
        top = z == z1; ou = loop; inn = inner
        if top: charts.append(kit.planar('%s.%s' % (name, nm), (0, 0, z), (1, 0, 0), (0, 1, 0), offset(ou, -end_bevel), part, mat_out, group, holes=[inn], density=density, tags=tags))
        else: charts.append(kit.planar('%s.%s' % (name, nm), (0, 0, z), (0, 1, 0), (1, 0, 0), offset(ou, -end_bevel)[:, ::-1], part, mat_out, group, holes=[inn[:, ::-1]], density=density, tags=tags))
        prof = np.array([(end_bevel, z), (0.0, zz)]) if top else np.array([(0.0, zz), (end_bevel, z)])
        charts += ring_surface('%s.%sbevel' % (name, nm), loop, frame_end(0), prof, part, mat_out, group, 1.0, density, max_len, tags)
    return charts[start:]


# --------------------------------------------------------------------------------------------- solid z extrusion with face pockets
def _corners(poly, radii):
    """Per corner: (tangent point before, tangent point after, centre, radius, turn sign +1 left / -1 right)."""
    poly = np.asarray(poly, float); m = len(poly); rs = np.broadcast_to(np.asarray(radii, float), (m,)); out = []
    for i in range(m):
        p0, p1, p2 = poly[i - 1], poly[i], poly[(i + 1) % m]; d0, d1 = _u(p1 - p0), _u(p2 - p1)
        turn = np.arccos(np.clip(d0 @ d1, -1, 1)); cr = d0[0] * d1[1] - d0[1] * d1[0]; sg = 1.0 if cr >= 0 else -1.0
        r = rs[i]
        if r <= 0 or turn < 1e-4: out.append((p1, p1, p1, 0.0, sg, 0.0)); continue
        t = min(r * np.tan(turn / 2), .495 * np.linalg.norm(p1 - p0), .495 * np.linalg.norm(p2 - p1)); r = t / np.tan(turn / 2)
        a = p1 - d0 * t; b = p1 + d1 * t; nl = np.array([-d0[1], d0[0]]) * sg; out.append((a, b, a + nl * r, r, sg, turn))
    return out


def zsolid(charts, name, poly, radii, z0, z1, part, material, group, face_holes=None, density=1.0, b0=1.0, b1=1.0, kind='round', ns=3,
           tags=None, max_len=260, cap0=True, cap1=True, face_material=None, face_density=None):
    """Solid extrusion along +z of a CCW section `poly` (x, y) with rounded corners, both ends bevelled. Every flat
    face is its own planar chart and may carry pockets: face_holes {face i: [dict(loop=(n,2) in (s, z) with s from
    the face's start along its edge, depth=mm, floor=True, b=.5, material=, floor_material=)]}. Face i runs from
    corner i to corner i+1. face_material / face_density: {face i: value} overrides."""
    poly = ccw(poly); m = len(poly); cs = _corners(poly, radii); start = len(charts); tags = dict(tags or {}); face_holes = face_holes or {}
    face_material = face_material or {}; face_density = face_density or {}
    zA, zB = z0 + b0, z1 - b1; Z = np.array([0, 0, 1.0])
    for i in range(m):
        A = cs[i][1]; B = cs[(i + 1) % m][0]; e = B - A; L = np.linalg.norm(e)
        if L < 1e-3: continue
        es = np.array([e[0] / L, e[1] / L, 0.0]); n_out = np.cross(es, Z); org = np.array([A[0], A[1], 0.0])
        fm = face_material.get(i, material); fd = face_density.get(i, density); ft = dict(tags, face=i)
        hl = [dict(h) for h in face_holes.get(i, [])]
        for h in hl: h['loop'] = ccw(np.asarray(h['loop'], float)); h.setdefault('b', .5)
        rect = np.array([(0, zA), (L, zA), (L, zB), (0, zB)])
        charts.append(kit.planar('%s.f%d' % (name, i), org, es, Z, rect, part, fm, group, holes=[offset(h['loop'], h['b']) for h in hl], density=fd, tags=ft))
        frame = (org, es, Z, n_out)
        for k, h in enumerate(hl):
            hm = h.get('material', fm); hp = _profile(-h['depth'], 0.0, 0.0, h['b'], kind, 2)
            charts += ring_surface('%s.f%d.p%d' % (name, i, k), h['loop'], frame, hp, part, hm, group, -1.0, h.get('density', fd), max_len, ft)
            if h.get('floor', True):
                charts.append(kit.planar('%s.f%d.p%d.floor' % (name, i, k), org - n_out * h['depth'], es, Z, h['loop'], part, h.get('floor_material', hm), group, density=h.get('density', fd), tags=ft))
    for i, (a, b, c0, r, sg, turn) in enumerate(cs):
        if r <= 0: continue
        th0 = np.arctan2(*(a - c0)[::-1]); ths = th0 + sg * np.linspace(0, turn, max(3, int(np.ceil(turn * r / 1.5)) + 1))
        f = lambda U, V, c0=c0, r=r: np.stack([c0[0] + r * np.cos(U), c0[1] + r * np.sin(U), V], -1)  # noqa: E731
        ch = kit.surface('%s.r%d' % (name, i), f, ths, np.array([zA, zB]), part, face_material.get(i, material), group, flip=False, density=density, tags=tags)
        want = sg  # convex corner: normal away from the centre; concave: towards it
        if np.sign((ch.N[:, :2] * (ch.P[:, :2] * 1000 - c0)).sum()) != want:
            ch = kit.surface('%s.r%d' % (name, i), f, ths, np.array([zA, zB]), part, face_material.get(i, material), group, flip=True, density=density, tags=tags)
        charts.append(ch)
    loop = fillet_loop(poly, radii, seg=1.5)
    fr = (np.zeros(3), np.array([1.0, 0, 0]), np.array([0, 1.0, 0]), Z)
    if cap1:
        charts.append(kit.planar(name + '.end1', (0, 0, z1), (1, 0, 0), (0, 1, 0), offset(loop, -b1), part, material, group, density=density, tags=tags))
        if b1 > 0: charts += ring_surface(name + '.bev1', loop, fr, _profile(zB, z1, 0.0, b1, kind, ns), part, material, group, 1.0, density, max_len, tags)
    if cap0:
        charts.append(kit.planar(name + '.end0', (0, 0, z0), (0, 1, 0), (1, 0, 0), offset(loop, -b0)[:, ::-1], part, material, group, density=density, tags=tags))
        if b0 > 0: charts += ring_surface(name + '.bev0', loop, fr, _profile(z0, zA, b0, 0.0, kind, ns), part, material, group, 1.0, density, max_len, tags)
    return charts[start:]


# --------------------------------------------------------------------------------------------- axis-aligned plate shorthands
def xplate(charts, name, outline_zy, x0, x1, part, material, group, b_left=1.0, b_right=1.0, left=(), right=(), through=(), **kw):
    """Plate between x0 < x1 with an outline in (z, y). left / right: pockets in the x0 / x1 face (dicts without
    'side'); through: hole loops (z, y) or dicts."""
    holes = [dict(h, side=+1) for h in left] + [dict(h, side=-1) for h in right] + [h if isinstance(h, dict) else dict(loop=h) for h in through]
    return plate(charts, name, (0, 0, 0), (0, 0, 1), (0, 1, 0), outline_zy, -x1, -x0, part, material, group, b0=b_right, b1=b_left, holes=holes, **kw)


def yplate(charts, name, outline_zx, y0, y1, part, material, group, b_bottom=1.0, b_top=1.0, top=(), bottom=(), through=(), **kw):
    holes = [dict(h, side=+1) for h in top] + [dict(h, side=-1) for h in bottom] + [h if isinstance(h, dict) else dict(loop=h) for h in through]
    return plate(charts, name, (0, 0, 0), (0, 0, 1), (1, 0, 0), outline_zx, y0, y1, part, material, group, b0=b_bottom, b1=b_top, holes=holes, **kw)


def zplate(charts, name, outline_xy, z0, z1, part, material, group, b_rear=1.0, b_front=1.0, front=(), rear=(), through=(), **kw):
    holes = [dict(h, side=+1) for h in front] + [dict(h, side=-1) for h in rear] + [h if isinstance(h, dict) else dict(loop=h) for h in through]
    return plate(charts, name, (0, 0, 0), (1, 0, 0), (0, 1, 0), outline_xy, z0, z1, part, material, group, b0=b_rear, b1=b_front, holes=holes, **kw)


def pyramid(charts, name, base_center, up, side, size, height, part, material, group, density=1.0, tags=None, sink=.6):
    """Four-sided pyramid stud: square base `size` mm, apex `height` above the base along `up`, one base edge along
    `side`. The base is sunk `sink` mm into the surface below (no visible underside)."""
    up = _u(up); sd = _u(np.asarray(side, float) - up * (np.asarray(side, float) @ up)); fw = np.cross(up, sd)
    c = np.asarray(base_center, float) - up * sink; h = size / 2
    corners = [c + sd * h + fw * h, c - sd * h + fw * h, c - sd * h - fw * h, c + sd * h - fw * h]; apex = c + up * (height + sink)
    out = []
    # a short vertical skirt then the four faces (each its own planar chart: crisp edges)
    for k in range(4):
        p, q = corners[k], corners[(k + 1) % 4]; mid = (p + q) / 2; out_dir = _u(mid - c)
        es = _u(q - p); et = _u(apex - (p + q) / 2); nrm = np.cross(es, et)
        if nrm @ out_dir < 0: es = -es; p, q = q, p
        et = apex - p; L = np.linalg.norm(q - p)
        # local 2D coords in the face plane
        e1 = _u(q - p); e2 = _u(et - e1 * (et @ e1)); tri = np.array([(0, 0), (L, 0), ((apex - p) @ e1, (apex - p) @ e2)])
        ch = kit.planar('%s.%d' % (name, k), p, e1, e2, tri, part, material, group, density=density, tags=tags)
        if ch.N[0] @ out_dir < 0: ch = kit.planar('%s.%d' % (name, k), p, e2, e1, tri[:, ::-1], part, material, group, density=density, tags=tags)
        out.append(ch)
    charts += out; return out

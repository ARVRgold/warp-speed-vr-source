"""Original exterior game mesh for HELLMOUTH, in the shipped SMAW art frame (one body slot, smaw#0).

The launch tube runs along +z on the bore axis (0, 45). Its front end is a beast's head whose open jaw is the tube
mouth: the rocket is fed noseward into it (SourceExplosiveMechanics.cs:124-138), so the gullet keeps a clear
50 mm bore and every fang tip stays outside BORE_CLEAR. Slots 1-5 of the source art are empty.
"""

import numpy as np
from scipy.interpolate import PchipInterpolator

from . import common as C, shapes as S, smaw_datums as D

BODY = 'smaw#0'
ART_OFFSET = {('smaw', j): (0, 0, 0) for j in range(6)}
EMPTY_SLOTS = ['smaw#%d' % i for i in range(1, 6)]
BY = D.BORE_Y
AXIS = (0, BY, 0)
R = 52.0                    # tube outer radius
BORE_R = 50.0               # gullet and bore radius (the offered rocket's ogive is 43)
REAR, FRONT = -34.0, 840.0
BANDS = ((40, 60, 57.0), (330, 352, 56.5), (668, 694, 59.0))
CHAINS = (96.0, 652.0)      # chain wrap centres (z)
PANELS_Z = ((112, 318), (364, 636))   # side relief panels between chain, band and chain
TOPSTRIP_Z = ((112, 292), (420, 636))  # top strips (the sight sits on band 2)
PANEL_TH = (-8.0, 60.0)     # degrees above the side horizon covered by the side panels
HEAD_Z0 = 684.0
TOP_Z, CHIN_Z, GAPE_Z = 834.0, 826.0, 796.0   # front edge of the upper jaw, lower jaw and mouth corners
MOUTH = (60.0, 72.0, 62.0)  # mouth half width, up, down (superellipse about the bore)
GULLET_Z = 784.0
THROAT_Z = 600.0
GRIP_Z = 530.0
HOUSING_Z = (468.0, 602.0)
SPOTTER_Z = (340.0, 612.0)
SIGHT_Z = (300.0, 404.0)

DENSITY = (
    ('tube-a', 1.30), ('tube-b', 1.30), ('head', 1.35), ('lip', 1.25), ('fang', 1.05), ('gullet', 1.0),
    ('spotter', 1.10), ('housing', 1.15), ('grip', 1.0), ('band', 1.0), ('chain', .62), ('venturi', .95),
    ('sight', .85), ('rest', .95), ('', .9),
)


# ----------------------------------------------------------------------------------------- head shape
_HZ = np.array([684, 700, 718, 740, 765, 790, 810, 840.])
_HW = np.array([56, 61, 70, 78.5, 83, 85, 84.5, 83.])
_HU = np.array([56, 60.5, 70, 80, 87, 91, 91.5, 89.])
_HD = np.array([56, 59.5, 65, 71, 76, 79, 80, 78.])
_hw, _hu, _hd = (PchipInterpolator(_HZ, a) for a in (_HW, _HU, _HD))


def _bump(th, z, th0, z0, sth, sz):
    d = np.angle(np.exp(1j * (th - th0)))
    return np.exp(-(d / sth) ** 2 - ((z - z0) / sz) ** 2)


def head_relief(th, z):
    """Radial offset (mm) of the beast features: brows, eye sockets, snout ridge, jaw crease, cheeks, chin."""
    out = np.zeros(np.broadcast(th, z).shape)
    for side in (1, -1):
        c = np.pi / 2 - side * np.radians(44)       # brows sit 44 degrees either side of the top
        e = np.pi / 2 - side * np.radians(68)       # eyes lower on the flank
        cheek = np.pi / 2 - side * np.radians(112)
        out += 14.0 * _bump(th, z, c, 770, .28, 24) * (1 - .4 * _bump(th, z, c, 800, .2, 10))
        out -= 11.0 * _bump(th, z, e, 776, .16, 14)
        out += 5.0 * _bump(th, z, cheek, 772, .35, 34)
        out -= 4.2 * _bump(th, z, np.pi / 2 - side * np.pi / 2, 800, .09, 36)   # jaw hinge crease
    out += 4.5 * _bump(th, z, np.pi / 2, 802, .16, 30)       # snout ridge
    out -= 2.0 * _bump(th, z, np.pi / 2, 760, .10, 14)       # brow valley
    out += 4.0 * _bump(th, z, -np.pi / 2, 794, .45, 30)      # chin
    fade = np.clip((z - 696) / 30, 0, 1) ** 2
    return out * fade


def head_point(th, z, grow=0.0):
    """Point on the head skin at loop angle th (0 = +x, pi/2 = up) and station z, mm."""
    th, z = np.broadcast_arrays(np.asarray(th, float), np.asarray(z, float))
    c, s = np.cos(th), np.sin(th); n = 2.5
    sx = np.sign(c) * np.abs(c) ** (2 / n); sy = np.sign(s) * np.abs(s) ** (2 / n)
    w = _hw(z); h = np.where(s >= 0, _hu(z), _hd(z))
    x = w * sx; y = h * sy
    rr = np.hypot(x, y); k = (rr + head_relief(th, z) + grow) / np.maximum(rr, 1e-6)
    return np.stack((x * k, BY + y * k, z), -1)


def mouth_loop(n=160, grow=0.0):  # kept for the paint's flat previews
    th = np.linspace(0, 2 * np.pi, n, endpoint=False); c, s = np.cos(th), np.sin(th); e = 2.15
    w, up, dn = MOUTH
    x = (w + grow) * np.sign(c) * np.abs(c) ** (2 / e)
    y = np.where(s >= 0, up + grow, dn + grow) * np.sign(s) * np.abs(s) ** (2 / e)
    # a curled upper lip: the arch dips a little at the centre between the canines
    y = y - 5.0 * np.exp(-((th - np.pi / 2) / .22) ** 2)
    return np.column_stack((x, BY + y))


def mouth_radius(th):
    loop = mouth_loop(720); a = np.arctan2(loop[:, 1] - BY, loop[:, 0]); r = np.hypot(loop[:, 0], loop[:, 1] - BY)
    o = np.argsort(a)
    return np.interp(np.angle(np.exp(1j * np.asarray(th))), a[o], r[o], period=2 * np.pi)


# ----------------------------------------------------------------------------------------- builders
def tube(charts):
    S.revolve(charts, 'venturi', [(REAR, 60.5), (REAR + 2.5, 66), (REAR + 8, 67.5), (REAR + 15, 65), (0, 59.5),
                                  (22, 55), (41, 53.4)], AXIS, (0, 0, 1), BODY, 'venturi', 'body', nseg=64)
    S.revolve(charts, 'venturi-in', [(REAR, 60.5), (REAR + 4, 56), (-12, 49.5), (8, 46), (22, 45)], AXIS, (0, 0, 1),
              BODY, 'venturi-in', 'body', nseg=48, inward=True, density=.45)
    S.disc(charts, 'venturi-floor', (0, BY, 22), (0, 0, -1), 45.2, BODY, 'soot', 'body', n=48, density=.3)
    S.revolve(charts, 'tube-a', [(58, R), (332, R)], AXIS, (0, 0, 1), BODY, 'tube', 'body', nseg=72)
    S.revolve(charts, 'tube-b', [(350, R), (672, R)], AXIS, (0, 0, 1), BODY, 'tube', 'body', nseg=72)
    for k, (z0, z1, r) in enumerate(BANDS):
        b = 1.6
        S.revolve(charts, 'band%d' % k, [(z0, R - .4), (z0, r - b), (z0 + b * .3, r - b * .3), (z0 + b, r),
                                         (z1 - b, r), (z1 - b * .3, r - b * .3), (z1, r - b), (z1, R - .4)],
                  AXIS, (0, 0, 1), BODY, 'band', 'body', nseg=72)


def front_z(t):
    """Front edge (z) of the jaw at loop parameter t (radians, 0 = +x): the upper jaw overhangs, the lower jaw is a
    little shorter, and the mouth corners (the gape) are set far back so the side view reads as an open jaw."""
    s = np.sin(t)
    return GAPE_Z + (TOP_Z - GAPE_Z) * np.clip(s, 0, 1) ** 1.25 + (CHIN_Z - GAPE_Z) * np.clip(-s, 0, 1) ** 1.25


def mouth_point(t, grow=0.0):
    c, s = np.cos(t), np.sin(t); e = 2.15; w, up, dn = MOUTH
    x = (w + grow) * np.sign(c) * np.abs(c) ** (2 / e)
    y = np.where(s >= 0, up + grow, dn + grow) * np.sign(s) * np.abs(s) ** (2 / e)
    y = y - 5.0 * np.exp(-(np.angle(np.exp(1j * (t - np.pi / 2))) / .22) ** 2)
    return np.stack((x, BY + y), -1)


def lip_point(t, u):
    """Rolled lip from the head skin's front edge (u = 0) over the front to the mouth edge (u = 1)."""
    t, u = np.broadcast_arrays(np.asarray(t, float), np.asarray(u, float))
    ze = front_z(t)
    o = head_point(t, ze)[..., :2]; m = mouth_point(t)
    w = (1 - np.cos(np.pi * u)) / 2
    xy = o + (m - o) * w[..., None]
    width = np.linalg.norm(o - m, axis=-1)
    z = ze - 2.0 * w + np.minimum(.42 * width, 11.0) * np.abs(np.sin(np.pi * u)) ** .8
    return np.concatenate((xy, z[..., None]), -1)


def _orient(c, f, us, vs, name, material, inward):
    P = c.P * 1000; radial = P - np.array([0, BY, 0]); radial[:, 2] = 0
    if ((c.N * radial).sum() < 0) != inward:
        c = C.kit.surface(name, f, us, vs, BODY, material, 'body', wrap_v=True, flip=True)
    return c


def head(charts):
    ts = np.linspace(0, 1, 145)
    us = np.r_[np.linspace(0, .12, 3), np.linspace(.17, 1, 22)]
    T = lambda V: -np.pi / 2 + V * 2 * np.pi  # noqa: E731  seam under the chin
    f = lambda U, V: head_point(T(V), HEAD_Z0 + U * (front_z(T(V)) - HEAD_Z0))  # noqa: E731
    c = C.kit.surface('head', f, us, ts, BODY, 'head', 'body', wrap_v=True, flip=False)
    charts.append(_orient(c, f, us, ts, 'head', 'head', False))
    g = lambda U, V: lip_point(T(V), U)  # noqa: E731
    lu = np.linspace(0, 1, 11)
    c = C.kit.surface('lip', g, lu, ts, BODY, 'lip', 'body', wrap_v=True, flip=False)
    # the lip's outward side faces forward at its crest
    mid = len(lu) // 2; N = c.N.reshape(len(lu), len(ts), 3)[mid]
    if N[:, 2].sum() < 0:
        c = C.kit.surface('lip', g, lu, ts, BODY, 'lip', 'body', wrap_v=True, flip=True)
    charts.append(c)
    gullet(charts, ts, T)
    fangs(charts)


def gullet(charts, ts, T):
    """Funnel from the mouth edge down to the bore, then the bore back to a glowing floor."""
    def f(U, V):
        t = T(V); m = mouth_point(t); ze = front_z(t) - 2.0
        k = np.clip(U, 0, 1) ** 1.2
        cx, cy = BORE_R * np.cos(t), BY + BORE_R * np.sin(t)
        z = ze + (GULLET_Z - ze) * U
        return np.stack((m[..., 0] + (cx - m[..., 0]) * k, m[..., 1] + (cy - m[..., 1]) * k, z), -1)
    us = np.linspace(0, 1, 10)
    c = C.kit.surface('gullet-funnel', f, us, ts, BODY, 'gullet', 'body', wrap_v=True, flip=False)
    charts.append(_orient(c, f, us, ts, 'gullet-funnel', 'gullet', True))
    S.revolve(charts, 'gullet-bore', [(THROAT_Z, BORE_R), (GULLET_Z, BORE_R)], AXIS, (0, 0, 1), BODY, 'gullet', 'body',
              nseg=64, inward=True, density=.75, ref=(0, -1, 0))
    S.disc(charts, 'gullet-floor', (0, BY, THROAT_Z), (0, 0, 1), BORE_R + .2, BODY, 'throat', 'body', n=64, density=.6)


FANGS = (  # (loop angle deg, base radius mm, forward reach mm, inward fraction, name)
    (63, 9.0, 17, .95, 'f-canine-r'), (117, 9.0, 17, .95, 'f-canine-l'), (81, 5.6, 9, .8, 'f-inc-r'),
    (99, 5.6, 9, .8, 'f-inc-l'), (40, 6.2, 11, .85, 'f-upper-r'), (140, 6.2, 11, .85, 'f-upper-l'),
    (18, 4.6, 7, .7, 'f-gape-ur'), (162, 4.6, 7, .7, 'f-gape-ul'),
    (-65, 8.0, 15, .95, 'f-lcanine-r'), (-115, 8.0, 15, .95, 'f-lcanine-l'), (-90, 4.8, 7, .7, 'f-chin'),
    (-40, 5.4, 9, .8, 'f-lower-r'), (-140, 5.4, 9, .8, 'f-lower-l'), (-16, 4.2, 6, .7, 'f-gape-lr'), (-164, 4.2, 6, .7, 'f-gape-ll'),
)


def fang_spine(angle, reach, inward):
    t = np.radians(angle)
    base = lip_point(t, .80) - np.array([0, 0, 3.0])
    u = np.array([base[0], base[1] - BY, 0.]); rb = np.linalg.norm(u); u /= rb
    tip_r = max(D.BORE_CLEAR + 4.5, rb - inward * 30)
    tip = np.array([0, BY, base[2] + 3.0 + reach]) + u * tip_r
    ctrl = np.array([0, BY, base[2] + 3.0 + reach * 1.1]) + u * (rb - 1.5)
    return base, ctrl, tip, u


def fangs(charts):
    for angle, r0, reach, inward, name in FANGS:
        base, ctrl, tip, u = fang_spine(angle, reach, inward)
        side = np.cross(u, (0, 0, 1.))

        def spine(U, base=base, ctrl=ctrl, tip=tip):
            U = np.asarray(U)[..., None]
            return (1 - U) ** 2 * base + 2 * U * (1 - U) * ctrl + U ** 2 * tip

        def f(U, V, r0=r0, spine=spine, side=side):
            p = spine(U); d = spine(U + 1e-3) - spine(U - 1e-3); d /= np.linalg.norm(d, axis=-1, keepdims=True)
            e1 = np.cross(d, side); e1 /= np.linalg.norm(e1, axis=-1, keepdims=True); e2 = np.cross(d, e1)
            r = (r0 * np.clip(1 - U, 0, 1) ** .8 + .3)[..., None]
            a = (V * 2 * np.pi)[..., None]
            return p + r * (np.cos(a) * e1 + .80 * np.sin(a) * e2)
        us = np.r_[np.linspace(0, .88, 8), .95, 1.0]; vs = np.linspace(0, 1, 11)
        c = C.kit.surface(name, f, us, vs, BODY, 'fang', 'body', wrap_v=True, flip=False)
        P = c.P.reshape(len(us), len(vs), 3) * 1000; ctr = spine(us)[:, None, :]
        if (c.N.reshape(len(us), len(vs), 3) * (P - ctr)).sum() < 0:
            c = C.kit.surface(name, f, us, vs, BODY, 'fang', 'body', wrap_v=True, flip=True)
        c.tags = dict(angle=angle)
        charts.append(c)


def chain(charts, z, n=26, name='chain'):
    ls, rc, rw = 8.0, 5.3, 2.5
    for k in range(n):
        phi = 2 * np.pi * (k + .5 * (z > 300)) / n
        radial = np.array([np.cos(phi), np.sin(phi), 0.]); tang = np.array([-np.sin(phi), np.cos(phi), 0.])
        standing = k % 2 == 1
        across = radial if standing else np.array([0, 0, 1.])
        rad = R + (rc + rw - .4 if standing else rw - .3)
        ctr = np.array([0, BY, z]) + radial * rad

        def path(U):
            # stadium centre line: U in [0, 1)
            per = 2 * ls + 2 * np.pi * rc; s = (U % 1) * per
            a = np.empty_like(s); b = np.empty_like(s); na = np.empty_like(s); nb = np.empty_like(s)
            q1 = s < ls; q2 = (s >= ls) & (s < ls + np.pi * rc); q3 = (s >= ls + np.pi * rc) & (s < 2 * ls + np.pi * rc); q4 = s >= 2 * ls + np.pi * rc
            a[q1] = -ls / 2 + s[q1]; b[q1] = -rc; na[q1] = 0; nb[q1] = -1
            t = (s[q2] - ls) / rc - np.pi / 2; a[q2] = ls / 2 + rc * np.cos(t); b[q2] = rc * np.sin(t); na[q2] = np.cos(t); nb[q2] = np.sin(t)
            a[q3] = ls / 2 - (s[q3] - ls - np.pi * rc); b[q3] = rc; na[q3] = 0; nb[q3] = 1
            t = (s[q4] - 2 * ls - np.pi * rc) / rc + np.pi / 2; a[q4] = -ls / 2 + rc * np.cos(t); b[q4] = rc * np.sin(t); na[q4] = np.cos(t); nb[q4] = np.sin(t)
            return a, b, na, nb

        def f(U, V, ctr=ctr, tang=tang, across=across):
            a, b, na, nb = path(U)
            pn = np.cross(tang, across)
            ring = a[..., None] * tang + b[..., None] * across
            nrm = na[..., None] * tang + nb[..., None] * across
            ang = (V * 2 * np.pi)[..., None]
            return ctr + ring + rw * (np.cos(ang) * nrm + np.sin(ang) * pn)
        us = np.linspace(0, 1, 19); vs = np.linspace(0, 1, 7)
        c = C.kit.surface('%s.%d' % (name, k), f, us, vs, BODY, 'chain', 'chain', wrap_v=True, flip=False)
        a, b, _, _ = path(us)
        P = c.P.reshape(len(us), len(vs), 3) * 1000
        cen = (ctr + a[:, None] * tang + b[:, None] * across)[:, None, :]
        if (c.N.reshape(len(us), len(vs), 3) * (P - cen)).sum() < 0:
            c = C.kit.surface('%s.%d' % (name, k), f, us, vs, BODY, 'chain', 'chain', wrap_v=True, flip=True)
        charts.append(c)


def lower(charts):
    z0, z1 = HOUSING_Z
    housing = S.fillet_loop([(z0, -1), (z1, -1), (z1, -24), (z1 - 16, -37), (z0 + 10, -37), (z0, -26)], [0, 0, 6, 9, 9, 6])
    S.xplate(charts, 'housing', housing, -18, 18, BODY, 'housing', 'body', b_left=2.2, b_right=2.2)
    guard = S.fillet_loop([(542, -33), (598, -33), (599, -50), (585, -72), (544, -72)], [0, 3, 10, 7, 0])
    hole = S.fillet_loop([(553, -38), (591, -38), (591, -50), (580, -64), (553, -64)], [2, 2, 7, 5, 3])
    S.xplate(charts, 'guard', guard, -5.5, 5.5, BODY, 'iron', 'body', through=[dict(loop=hole, b=.9)], b_left=1.2, b_right=1.2)
    trigger = S.fillet_loop([(565, -34), (573, -34), (574, -46), (580, -58), (576, -60), (569, -50)], [1, 1, 4, 1.5, 2, 4])
    S.xplate(charts, 'trigger', trigger, -3.6, 3.6, BODY, 'steel', 'body', b_left=.8, b_right=.8)
    for side in (-1, 1):
        pin(charts, 'housing-pin-a', side, 18, -12, 484, 3.6, 'steel')
        pin(charts, 'housing-pin-b', side, 18, -12, 586, 3.6, 'steel')
    # shoulder rest under the tube
    rest = S.fillet_loop([(238, -2), (352, -2), (352, -20), (334, -38), (256, -42), (238, -28)], [0, 0, 8, 14, 14, 8])
    S.xplate(charts, 'rest', rest, -23, 23, BODY, 'rest', 'body', b_left=3.2, b_right=3.2)


def pin(charts, name, side, x, y, z, radius, finish):
    origin = (side * x, y, z); normal = (side, 0, 0)
    S.revolve(charts, name, [(-1.0, radius * 1.02), (.6, radius), (1.8, radius * .7)], origin, normal, BODY, finish, 'details',
              nseg=12, density=.85)
    S.disc(charts, name + '-face', (side * (x + 1.8), y, z), normal, radius * .7, BODY, finish, 'details', n=12, density=.85)


def grip(charts):
    ys = np.array([-2., -20, -40, -60, -80, -100, -114, -121])
    hz = np.array([21, 21, 20.5, 21.5, 21, 20, 19, 17.])
    hx = np.array([15, 15, 15.5, 16, 15.8, 15.2, 14.5, 13.])
    st = np.linspace(0, 1, len(ys))

    def section(v, t):
        v, t = np.broadcast_arrays(v, t)
        y = np.interp(v, st, ys); zc = GRIP_Z - .085 * (y + 60)
        x, z = S.superellipse(t + .25, np.interp(v, st, hx), np.interp(v, st, hz), n=2.6)
        return np.stack((x, y, zc + z), -1)
    S.loft(charts, 'grip', section, st, BODY, 'grip', 'body', nu=40, cap0=False)
    S.revolve(charts, 'grip-ferrule', [(-.5, 19.5), (3.5, 19.5), (5.5, 17.5)], (0, -125.5, GRIP_Z - .085 * -65.5),
              (0, 1, 0), BODY, 'iron', 'body', nseg=36, ref=(0, 0, 1))
    S.disc(charts, 'grip-butt', (0, -126, GRIP_Z - .085 * -66), (0, -1, 0), 19.5, BODY, 'iron', 'body', n=36)


def spotter(charts):
    z0, z1 = SPOTTER_Z
    poly = [(36, 3), (78, 3), (86, 10), (86, 30), (79, 37), (48, 37)]
    S.zsolid(charts, 'spotter', poly, [0, 5, 4, 4, 5, 0], z0, z1, BODY, 'spotter', 'body', b0=2.0, b1=2.0)
    S.revolve(charts, 'spotter-barrel', [(z1 - 2, 8.5), (z1 + 6, 8.5), (z1 + 8, 7), (z1 + 26, 6.2), (z1 + 28, 7.4),
                                         (z1 + 34, 7.4), (z1 + 35, 6.6)], (70, 20, 0), (0, 0, 1), BODY, 'steel', 'body', nseg=24)
    S.disc(charts, 'spotter-crown', (70, 20, z1 + 35), (0, 0, 1), 6.6, BODY, 'soot', 'body', n=24)
    S.revolve(charts, 'spotter-knob', [(-1, 7.5), (6, 7.5), (8, 6)], (86, 20, z0 + 30), (1, 0, 0), BODY, 'steel', 'details', nseg=16)
    S.disc(charts, 'spotter-knob-face', (94, 20, z0 + 30), (1, 0, 0), 6, BODY, 'steel', 'details', n=16)


def sight(charts):
    z0, z1 = SIGHT_Z
    mount = S.fillet_loop([(322, 82), (346, 82), (350, 104), (318, 104)], [2, 2, 3, 3])
    S.xplate(charts, 'sight-mount', mount, -37, -19, BODY, 'iron', 'body', b_left=1.4, b_right=1.4)
    c = (-28, 118, 0)
    S.revolve(charts, 'sight-body', [(z0, 14.5), (z0 + 3, 16.5), (z0 + 16, 16.5), (z0 + 19, 13.5), (z1 - 22, 13.5),
                                     (z1 - 19, 16.5), (z1 - 2, 16.8), (z1, 15.2)], c, (0, 0, 1), BODY, 'sight', 'body', nseg=40)
    S.disc(charts, 'sight-glass-r', (-28, 118, z0 + 4), (0, 0, -1), 13.5, BODY, 'glass', 'details', n=40)
    S.disc(charts, 'sight-glass-f', (-28, 118, z1 - 4), (0, 0, 1), 13.5, BODY, 'glass', 'details', n=40)
    S.revolve(charts, 'sight-hood-r', [(z0, 14.5), (z0 + 4, 14.5)], c, (0, 0, 1), BODY, 'soot', 'body', nseg=40, inward=True, density=.5)
    S.revolve(charts, 'sight-hood-f', [(z1 - 4, 15.2), (z1, 15.2)], c, (0, 0, 1), BODY, 'soot', 'body', nseg=40, inward=True, density=.5)


def build():
    charts = []
    tube(charts); head(charts)
    for z in CHAINS: chain(charts, z, name='chain-%d' % int(z))
    lower(charts); grip(charts); spotter(charts); sight(charts)
    for chart in charts:
        if chart.density >= .8:
            chart.density *= next(value for prefix, value in DENSITY if chart.name.startswith(prefix))
    errors = C.kit.validate(charts)
    if errors:
        raise ValueError(errors)
    return charts

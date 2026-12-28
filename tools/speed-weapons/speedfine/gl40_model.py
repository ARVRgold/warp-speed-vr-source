"""CALLIOPE (gl40): an original break-open grenade launcher for Warp Speed, built as separate solids in model millimetres
(modelScales 1: model mm = world mm). Datums: gl40_datums.py. Log: ~/ashfall/campaign/speed/v030/guns/LOG.md.

A steam organ you can shoulder: a riveted iron boiler for a receiver (steam dome, weighted safety valve, pressure gauge, handwheel),
a carved and lacquered organ-case stock, a ring of eight brass steam whistles round the barrel, each a different length, and a
phonograph-petal horn for a muzzle. The barrel group tips muzzle-down about a pin in the frame's fork.

Slots (gl40.json parts Body, Barrel, Barrel/Drum, Magazine, Bolt; all authored in model space, ART_OFFSET 0):
  gl40#0 Body         boiler, frame, fork, guard, trigger, grip, stock, dome, valve, gauge, handwheel, rear sight
  gl40#1 Barrel       chamber, hinge lump, barrel tube, leather sleeve, collars, stays, horn, front sight
  gl40#2 Barrel/Drum  the whistle ring: ratchet plate, steam manifold, eight whistles (turns with the barrel; can spin about the bore)
  gl40#3 Magazine     one 40 mm round (bounds centre = D.MAG_HOME)
  gl40#4 Bolt         the breech ring and its top hook (tips with the barrel)
"""
import numpy as np
from scipy.interpolate import PchipInterpolator
from fine import kit
from . import shapes as S
from . import gl40_datums as D
from . import drum12_model as DM
from .mk18_model import sweep3

BODY, BARREL, DRUM, MAG, BOLT = ('gl40#%d' % i for i in range(5))
SLOTS = (BODY, BARREL, DRUM, MAG, BOLT)
ART_OFFSET = {'gl40': (0, 0, 0)}
EMPTY_SLOTS = []
BY = D.BORE_Y
TAU = 2 * np.pi
AXIS = (0.0, BY, 0.0)
Z = (0, 0, 1)


def F(pts, r, seg=1.5): return S.fillet_loop(np.asarray(pts, float), r, seg)


def _u(v): v = np.asarray(v, float); return v / np.linalg.norm(v)


def rev(charts, name, profile, origin, axis, part, material, group, ref=None, nseg=28, inward=False, density=1.0, tags=None, kink=.95):
    """shapes.revolve with free crisp edges: a kink sharper than acos(kink) gets two coincident rows (kit drops the empty
    triangles between them), a softer one shades smooth."""
    origin = np.asarray(origin, float); ax = _u(axis); ref = np.asarray(ref if ref is not None else ((0, 1, 0) if abs(ax[1]) < .9 else (1, 0, 0)), float)
    e1 = _u(ref - ax * (ref @ ax)); e2 = np.cross(ax, e1); prof = np.asarray(profile, float); pts = [prof[0]]
    for i in range(1, len(prof) - 1):
        d0, d1 = _u(prof[i] - prof[i - 1]), _u(prof[i + 1] - prof[i]); pts += [prof[i]] * (2 if d0 @ d1 < kink else 1)
    pts = np.array(pts + [prof[-1]]); k = np.arange(len(pts), dtype=float)

    def f(U, V):
        s = np.interp(U, k, pts[:, 0]); r = np.interp(U, k, pts[:, 1]); a = V * TAU
        return origin + s[..., None] * ax + (r * np.cos(a))[..., None] * e1 + (r * np.sin(a))[..., None] * e2
    vs = np.linspace(0, 1, nseg + 1)
    for flip in (False, True):
        c = kit.surface(name, f, k, vs, part, material, group, flip=flip, density=density, wrap_v=True, tags=tags)
        P = c.P * 1000 - origin; radial = P - (P @ ax)[:, None] * ax
        if ((c.N * radial).sum() > 0) != inward: break
    charts.append(c); return c


def rod(ch, name, path, r, part, material, group, n=10, density=.6, caps=True):
    path = np.asarray(path, float); th = np.linspace(0, TAU, n + 1)[:-1]; sec = np.stack([r * np.cos(th), r * np.sin(th)], 1)
    ch.append(sweep3(name, path, np.vstack([sec, sec[:1]]), part, material, group, density=density))
    if caps:
        for k, (p, t) in enumerate(((path[0], path[0] - path[1]), (path[-1], path[-1] - path[-2]))):
            S.disc(ch, '%s.cap%d' % (name, k), p, _u(t), r, part, material, group, n=n, density=density)


def torus(ch, name, center, axis, R, r, part, material, group, nR=32, nr=10, density=.6):
    t = np.linspace(-np.pi, np.pi, nr + 1)
    return rev(ch, name, np.stack([r * np.sin(t), R - r * np.cos(t)], 1), center, axis, part, material, group, nseg=nR, density=density)


def rivet(ch, name, p, n, part, r=2.3, h=1.5, material='rivet', group='rivet', nseg=8, density=.4):
    rev(ch, name, [(-.4, r), (h * .45, r * .93), (h * .85, r * .55), (h, 0.0)], p, n, part, material, group, nseg=nseg, density=density, kink=.2)


# ============================================================================================ boiler (receiver)
BOIL_R = 33.0
BOIL_Z = (-100.0, 104.0)
BANDS = ((-64.0, -54.0), (8.0, 16.0))
FLANGE_Z = (93.0, 107.0)


def boiler(ch):
    g = 'body'; R = BOIL_R
    prof = [(-100.0, 0.0), (-99.0, 11.0), (-94.5, 21.0), (-87.0, 28.0), (-78.0, 32.0), (-70.0, R), (FLANGE_Z[0], R)]
    rev(ch, 'boiler', prof, AXIS, Z, BODY, 'iron', g, nseg=48, density=1.0, ref=(0, -1, 0), kink=.8)
    for k, (a, b) in enumerate(BANDS):
        rev(ch, 'band.%d' % k, [(a, R - .5), (a, R + 1.2), (a + .8, R + 2.0), (b - .8, R + 2.0), (b, R + 1.2), (b, R - .5)], AXIS, Z, BODY, 'brass', g, nseg=48,
                  density=.9, ref=(0, -1, 0))
    a, b = FLANGE_Z
    rev(ch, 'flange', [(a, R - .5), (a, R + 3.4), (a + 1.2, R + 4.6), (b - 1.2, R + 4.6), (b, R + 3.4), (b, 12.0)], AXIS, Z, BODY, 'brass', g, nseg=48, density=.9,
              ref=(0, -1, 0))
    S.disc(ch, 'breechface', (0, BY, b), Z, 12.2, BODY, 'steel', g, density=.8)
    rev(ch, 'pinhole', [(0.0, 3.4), (.8, 3.2), (1.4, 0.0)], (0, BY, b), Z, BODY, 'steel', g, nseg=10, density=.5)
    # rivet rows: either side of each band and round the flange (skipping the underside, hidden by the frame)
    for k, z in enumerate((-70.0, -48.0, 2.0, 22.0, 86.0)):
        for j, ang in enumerate(np.radians(np.arange(-45.0, 226.0, 27.0))):
            n = np.array([np.cos(ang), np.sin(ang), 0.0]); rivet(ch, 'rv.%d.%d' % (k, j), np.array([0, BY, z]) + n * (R - .1), n, BODY)
    # steam dome on top, carrying the rear sight
    dz = -20.0
    rev(ch, 'dome', [(58.0, 19.0), (64.5, 19.0), (66.0, 18.0), (67.5, 15.5), (78.0, 15.0), (81.5, 14.2), (84.6, 12.2), (87.0, 9.4), (88.6, 6.4), (89.0, 5.2), (91.0, 5.2), (91.0, 0.0)],
              (0, 0, dz), (0, 1, 0), BODY, 'brass', g, nseg=28, density=1.0, kink=.8)
    # weighted-lever safety valve ahead of it
    rev(ch, 'sv.post', [(60.0, 7.0), (65.0, 7.0), (66.0, 4.6), (74.0, 4.6)], (0, 0, 54.0), (0, 1, 0), BODY, 'brass', g, nseg=16, density=.6)
    S.xplate(ch, 'sv.arm', F([(47.0, 73.0), (91.0, 76.0), (91.0, 79.0), (47.0, 78.5)], [2.0, 1.2, 1.2, 2.0], 1.0), -2.2, 2.2, BODY, 'steel', g, b_left=.6, b_right=.6, density=.7)
    t = np.linspace(-np.pi / 2, np.pi / 2, 9)
    rev(ch, 'sv.weight', [(7.5 * np.sin(a), 7.5 * np.cos(a)) for a in t], (0, 77.0, 86.0), Z, BODY, 'iron', g, nseg=16, density=.7)
    # pressure gauge on the left flank (a needle and a red sector; no numerals)
    gx, gy, gz = -BOIL_R, 38.0, 52.0
    rev(ch, 'gauge', [(-6.0, 8.0), (3.0, 8.0), (3.5, 15.0), (4.5, 17.0), (10.5, 17.0), (12.0, 15.8), (12.0, 13.6), (10.4, 13.2)], (gx, gy, gz), (-1, 0, 0), BODY,
              'brass', g, nseg=28, density=.9)
    S.disc(ch, 'gauge.face', (gx - 10.4, gy, gz), (-1, 0, 0), 13.4, BODY, 'gauge', g, density=1.8)
    # blow-off handwheel on the right flank
    rev(ch, 'hw.stem', [(-4.0, 7.5), (3.0, 7.5), (4.0, 4.0), (15.0, 4.0), (16.0, 6.0), (20.0, 6.0), (21.5, 3.0), (21.5, 0.0)], (-gx, gy, gz), (1, 0, 0), BODY, 'brass', g,
              nseg=16, density=.6)
    torus(ch, 'hw.rim', (-gx + 17.5, gy, gz), (1, 0, 0), 17.0, 2.6, BODY, 'redpaint', g, nR=28, nr=8, density=.8)
    for k in range(4):
        a = np.pi / 4 + k * np.pi / 2; d = np.array([0, np.sin(a), np.cos(a)]); c = np.array([-gx + 17.5, gy, gz])
        rod(ch, 'hw.spoke%d' % k, [c + d * 4.0, c + d * 10.0, c + d * 16.0], 1.9, BODY, 'redpaint', g, n=8, density=.6, caps=False)


def rear_sight(ch):
    sy, zr = D.SIGHT_Y, D.REAR_SIGHT[2]; nr = 3.4; nc = sy + nr
    arc = [(nr * np.cos(t), nc + nr * np.sin(t)) for t in np.linspace(0, -np.pi, 11)]
    leaf = [(-6.0, 88.5), (6.0, 88.5), (11.5, sy - 4.0), (11.5, sy + 5.0), (9.5, sy + 7.0), (nr, sy + 7.0)] + arc + [(-nr, sy + 7.0), (-9.5, sy + 7.0), (-11.5, sy + 5.0), (-11.5, sy - 4.0)]
    S.zplate(ch, 'rs.leaf', S.fillet_loop(np.asarray(leaf, float), [0, 0, 3.0, 1.0, 1.0, .6] + [0.0] * len(arc) + [.6, 1.0, 1.0, 3.0], .8), zr - 2.0, zr + 2.0, BODY, 'brass', 'body',
             b_rear=.5, b_front=.5, density=.9)


# ============================================================================================ frame, fork, guard, trigger, grip
def frame(ch):
    g = 'body'; y0 = -8.0
    out = F([(-70.0, 3.0), (-70.0, y0 + 3.0), (-64.0, y0), (84.0, y0), (98.0, -22.0), (106.0, -22.0), (106.0, 3.0)], [0, 3.0, 4.0, 8.0, 5.0, 0, 0])
    S.xplate(ch, 'frame', out, -17.5, 17.5, BODY, 'steel', g, b_left=2.0, b_right=2.0, density=.8)
    pz, py = D.PIVOT[2], D.PIVOT[1]; R = 11.8
    nose = [(pz + R * np.cos(t), py + R * np.sin(t)) for t in np.radians(np.linspace(-90, 90, 11))]
    arm = F([(100.0, -21.8)] + nose + [(100.0, 1.4)], [0] + [0] * len(nose) + [0])
    for nm, x0, x1 in (('r', 10.8, 17.5), ('l', -17.5, -10.8)):
        S.xplate(ch, 'fork.' + nm, arm, x0, x1, BODY, 'steel', g, b_left=1.4, b_right=1.4, density=.8)
    S.xplate(ch, 'fork.floor', F([(100.0, -21.0), (146.0, -21.0), (146.0, -17.0), (100.0, -17.0)], [0, 1.5, 1.5, 0]), -11.0, 11.0, BODY, 'steel', g, b_left=0.0, b_right=0.0, density=.4)
    for sx in (1, -1):
        rev(ch, 'pivot%+d' % sx, [(17.0, 8.0), (18.8, 8.0), (20.0, 7.0), (20.0, 4.2), (22.6, 3.8), (23.4, 2.4), (23.6, 0.0)], (0, py, pz), (sx, 0, 0), BODY, 'brass', g, nseg=20, density=.8)
        for k, zc in enumerate((-50.0, 26.0)):
            rivet(ch, 'fpin%d%+d' % (k, sx), (sx * 17.4, -3.0, zc), (sx, 0, 0), BODY, r=3.2, h=1.6, nseg=10)
    # a cast brass guard with a curled front foot, and a hooked trigger
    guard = F([(14.0, y0 + 2.0), (86.0, y0 + 2.0), (87.0, -16.0), (78.0, -50.0), (68.0, -59.0), (28.0, -59.0), (11.0, -44.0)], [0, 0, 6.0, 10.0, 9.0, 13.0, 8.0])
    ghole = F([(23.0, y0 - 3.0), (76.0, y0 - 3.0), (69.0, -46.0), (62.0, -51.5), (33.0, -51.5), (20.0, -39.0)], [2.5, 6.0, 7.0, 6.0, 9.0, 6.0])
    S.xplate(ch, 'guard', guard, -6.5, 6.5, BODY, 'brass', g, b_left=2.2, b_right=2.2, through=[dict(loop=ghole, b=1.6)], density=1.0)
    trig = F([(40.0, y0 + .5), (49.0, y0 + .5), (52.0, -18.0), (51.5, -33.0), (55.0, -40.0), (51.0, -43.5), (45.0, -39.0), (44.5, -22.0), (41.0, -12.0)],
             [1.0, 1.0, 5.0, 5.0, 2.0, 2.0, 5.0, 4.0, 3.0])
    S.xplate(ch, 'trigger', trig, -3.6, 3.6, BODY, 'steel', g, b_left=.9, b_right=.9, density=1.0)


GRIP_Y = DM.GRIP_Y


def grip(ch):
    y0, y1 = GRIP_Y

    def sec(V, T):
        y = y0 + V * (y1 - y0); a, z = DM._grip_sec(y, T)
        swell = 1 + .05 * np.exp(-((y + 26.0) / 10.0) ** 2); return np.stack([a * swell, y + 0 * a, z], -1)
    vs = np.r_[np.linspace(0, .95, 20), np.linspace(.95, 1.0, 5)[1:]]
    S.loft(ch, 'grip', sec, vs, BODY, 'griplacq', 'grip', nu=32, density=1.2, cap0=False, cap1=False)
    t = np.linspace(0, 1, 49)[:-1]; a, z = DM._grip_sec(y1, t); loop = S.ccw(np.stack([a, z], 1)); c = loop.mean(0); loop = (loop - c) * 1.08 + c
    S.plate(ch, 'gripcap', (0, y1, 0), (1, 0, 0), (0, 0, 1), loop, -1.0, 3.5, BODY, 'brass', 'body', b0=0.0, b1=1.3, cap0=False, density=.7)


# ============================================================================================ stock: a carved, lacquered organ-case console
STOCK = np.array([  # z, top, bottom, half width
    [-72.0, 49.0, 4.0, 15.5], [-100.0, 49.5, 3.0, 15.5], [-126.0, 51.0, -3.0, 16.0], [-160.0, 54.0, -16.0, 17.0], [-205.0, 57.5, -36.0, 18.5],
    [-250.0, 59.5, -53.0, 19.5], [-290.0, 60.5, -63.0, 20.0], [-316.0, 61.0, -66.0, 20.0]])
BUTT_Z = (-326.0, -315.5)
_st = [PchipInterpolator(STOCK[::-1, 0], STOCK[::-1, i]) for i in (1, 2, 3)]
VOLUTE = dict(z=-122.0, y=-7.0, r=16.0, hw=17.6)


def stock_sec(z, T, grow=1.0):
    top, bot, hw = (f(z) for f in _st); cy = (top + bot) / 2; hb = (top - bot) / 2
    a, b = S.superellipse(T, hw * grow, hb * grow, 3.6); return a, cy + b


def stock(ch):
    zs = np.linspace(STOCK[-1, 0], STOCK[0, 0], 24)

    def sec(V, T):
        z = np.interp(V, np.linspace(0, 1, len(zs)), zs); a, y = stock_sec(z, T); return np.stack([a, y, z + 0 * a], -1)
    S.loft(ch, 'stock', sec, np.linspace(0, 1, len(zs)), BODY, 'lacquer', 'stock', nu=56, density=1.6, cap0=False, cap1=False, max_len=200)

    def butt(V, T):
        z = BUTT_Z[0] + V * (BUTT_Z[1] - BUTT_Z[0]); k = 1.035 - .05 * (1 - np.sqrt(1 - (1 - V) ** 2 * .98)); a, y = stock_sec(STOCK[-1, 0], T); cy = float(_st[0](-316.0) + _st[1](-316.0)) / 2
        return np.stack([a * k, cy + (y - cy) * k, z + 0 * a], -1)
    S.loft(ch, 'butt', butt, np.linspace(0, 1, 6), BODY, 'brass', 'body', nu=56, density=.7, cap0=True, cap1=False)
    # the console volute under the wrist: a carved scroll, its eye proud on both flanks
    v = VOLUTE; hw, r = v['hw'], v['r']
    rev(ch, 'volute', [(-hw, 0.0), (-hw, 4.6), (-hw + 1.6, 6.0), (-hw + 2.4, 6.4), (-hw + 2.4, r - 2.6), (-hw + 3.0, r - 1.0), (-hw + 5.0, r), (hw - 5.0, r), (hw - 3.0, r - 1.0),
                              (hw - 2.4, r - 2.6), (hw - 2.4, 6.4), (hw - 1.6, 6.0), (hw, 4.6), (hw, 0.0)], (0, v['y'], v['z']), (1, 0, 0), BODY, 'scroll', 'stock', nseg=36, density=1.5,
              ref=(0, 1, 0))
    # a brass steam pipe off the boiler's crown, along the comb, into the butt plate
    ph = np.array([(0, 58.0, -58.0), (0, 63.0, -64.0), (0, 66.2, -74.0), (0, 67.0, -90.0), (0, 67.8, -150.0), (0, 69.0, -230.0), (0, 69.0, -290.0), (0, 67.5, -302.0), (0, 62.0, -311.0), (0, 56.0, -314.0)], float)
    rod(ch, 'comb.pipe', ph, 5.4, BODY, 'brass', 'body', n=12, density=.9)
    for k, z in enumerate((-92.0, -190.0, -284.0)):
        rev(ch, 'comb.union%d' % k, [(-5.0, 5.0), (-5.0, 7.2), (-4.0, 7.8), (4.0, 7.8), (5.0, 7.2), (5.0, 5.0)], (0, float(np.interp(z, ph[::-1, 2], ph[::-1, 1])), z), Z, BODY, 'brass', 'body', nseg=12,
                  density=.7)


# ============================================================================================ barrel group
CHAMBER_R = 27.0
CHAMBER_Z = (124.0, 192.0)
BREECH_Z = 111.0
BORE_R = 20.6
TUBE_R = 23.0
COLLARS = ((302.0, 312.0, 28.2), (412.0, 432.0, 28.6), (468.0, 478.0, 27.4))
SLEEVE_Z = (312.0, 412.0)
HORN_Z = (478.0, 620.0)
PETALS = 8


def horn_base(z):
    k = np.clip((z - HORN_Z[0]) / (HORN_Z[1] - HORN_Z[0]), 0, 1); return 23.2 + 23.0 * k ** 2.3, k


def horn_petal(th):
    return np.abs(np.cos(PETALS * th / 2)) ** .75       # 1 on a petal's spine, 0 in the fold between two petals


def horn_point(z, th, inset=0.0):
    b, k = horn_base(z); p = horn_petal(th)
    r = b * (1 + .105 * k ** 1.1 * (p - .6)) - inset
    zz = z - 7.5 * k ** 3 * (1 - p)                     # the folds end short of the petal tips: a scalloped mouth
    return np.stack([r * np.sin(th), BY + r * np.cos(th), zz], -1)


def horn(ch):
    zs = np.r_[np.linspace(HORN_Z[0], 560.0, 7), np.linspace(560.0, HORN_Z[1], 9)[1:]]; th = np.linspace(0, TAU, 8 * PETALS + 1)
    f = lambda U, V: horn_point(U, V)  # noqa: E731
    fi = lambda U, V: horn_point(U, V, 1.8)  # noqa: E731
    for nm, fn, mat, want, dens in (('horn', f, 'petal', 1, 1.5), ('horn.in', fi, 'hornin', -1, .8)):
        zz = zs if nm == 'horn' else zs[4:]
        c = kit.surface(nm, fn, zz, th, BARREL, mat, 'horn', flip=False, density=dens, wrap_v=True)
        P = c.P * 1000 - [0, BY, 0]; P[:, 2] = 0
        if np.sign((c.N * P).sum()) != want: c = kit.surface(nm, fn, zz, th, BARREL, mat, 'horn', flip=True, density=dens, wrap_v=True)
        ch.append(c)
    # rolled lip along the scalloped rim
    tt = np.linspace(0, TAU, 8 * PETALS + 1); mid = horn_point(np.full_like(tt, HORN_Z[1]), tt, .9); mid[:, 2] -= 1.9
    sec_t = np.linspace(0, TAU, 9); cen = np.array([0, BY, 0])

    def lip(U, V):
        p = np.stack([np.interp(U, tt, mid[:, i]) for i in range(3)], -1); rad = np.stack([np.sin(U), np.cos(U), 0 * U], -1)
        return p + rad * (1.9 * np.cos(V))[..., None] + np.array([0, 0, 1.0]) * (1.9 * np.sin(V))[..., None]
    c = kit.surface('horn.lip', lip, tt, sec_t, BARREL, 'brass', 'horn', flip=False, density=.9)
    ctr = np.repeat(mid, len(sec_t), axis=0)
    if (c.N * (c.P * 1000 - ctr)).sum() < 0: c = kit.surface('horn.lip', lip, tt, sec_t, BARREL, 'brass', 'horn', flip=True, density=.9)
    ch.append(c)
    z_in = float(zs[4])
    rev(ch, 'bore.f', [(z_in - 34.0, BORE_R - .4), (z_in, float(horn_base(z_in)[0]) - 1.8)], AXIS, Z, BARREL, 'dark', 'horn', nseg=32, inward=True, density=.3)
    S.disc(ch, 'bore.fend', (0, BY, z_in - 34.0), Z, BORE_R - .4, BARREL, 'dark', 'horn', density=.2)


def barrel(ch):
    g = 'barrel'; z0, z1 = CHAMBER_Z
    rev(ch, 'chamber', [(z0 - 1.0, CHAMBER_R), (z1 - 1.5, CHAMBER_R), (z1, CHAMBER_R - 1.5), (z1, TUBE_R - 1.0)], AXIS, Z, BARREL, 'iron', g, nseg=40, density=.9, ref=(0, -1, 0))
    rev(ch, 'chamber.in', [(BREECH_Z, BORE_R), (207.0, BORE_R)], AXIS, Z, BARREL, 'bore', g, nseg=32, inward=True, density=.35)
    S.disc(ch, 'chamber.end', (0, BY, 207.0), (0, 0, -1), BORE_R, BARREL, 'dark', g, density=.2)
    # the hinge lump: a tongue under the chamber, round about the pin
    pz, py = D.PIVOT[2], D.PIVOT[1]; R = 10.6
    arc = [(pz + R * np.cos(t), py + R * np.sin(t)) for t in np.radians(np.linspace(180, 360, 15))]
    lump = F(arc + [(pz + 18.0, 8.0), (pz - 26.0, 8.0), (pz - 24.0, 2.0)], [0] * len(arc) + [0, 0, 3.0])
    S.xplate(ch, 'lump', lump, -10.2, 10.2, BARREL, 'steel', g, b_left=.8, b_right=.8, density=.6)
    rev(ch, 'tube', [(z1 - 1.0, TUBE_R), (HORN_Z[0] + 1.0, TUBE_R)], AXIS, Z, BARREL, 'iron', g, nseg=36, density=.7, ref=(0, -1, 0))
    for k, (a, b, r) in enumerate(COLLARS):
        mid = (a + b) / 2
        rev(ch, 'collar.%d' % k, [(a, TUBE_R - .5), (a, r - 1.2), (a + 1.4, r), (mid - 1.6, r), (mid, r - 1.3), (mid + 1.6, r), (b - 1.4, r), (b, r - 1.2), (b, TUBE_R - .5)], AXIS, Z, BARREL,
                  'brass', g, nseg=40, density=.9, ref=(0, -1, 0))

    def sleeve(V, T):
        z = SLEEVE_Z[0] + V * (SLEEVE_Z[1] - SLEEVE_Z[0]); th = T * TAU; r = 25.6 + 1.5 * np.clip(np.sin(np.pi * V), 0, 1) ** .6 + .25 * np.sin(5 * th + 9 * V)
        return np.stack([r * np.sin(th), BY + r * np.cos(th), z + 0 * th], -1)
    S.loft(ch, 'sleeve', sleeve, np.linspace(0, 1, 14), BARREL, 'leather', 'sleeve', nu=40, density=1.5, cap0=False, cap1=False)
    for k in range(4):                                  # cylinder stays between the front collars
        a = np.pi / 4 + k * np.pi / 2; d = np.array([np.cos(a), np.sin(a), 0.0]); c = np.array([0, BY, 0]) + d * 26.0
        rod(ch, 'stay%d' % k, [c + [0, 0, 428.0], c + [0, 0, 450.0], c + [0, 0, 472.0]], 2.6, BARREL, 'brass', g, n=8, density=.6, caps=False)
    # front sight: a braced post off the front collar with a round bead
    zf = D.FRONT_SIGHT[2]; sy = D.SIGHT_Y; top = BY + COLLARS[1][2] - 1.0
    S.xplate(ch, 'fs.post', F([(zf - 9.0, top), (zf + 9.0, top), (zf + 2.6, top + 16.0), (zf + 1.7, sy - 4.0), (zf - 1.7, sy - 4.0), (zf - 2.6, top + 16.0)], [0, 0, 8.0, .8, .8, 8.0], 1.2), -2.4, 2.4, BARREL, 'brass', g,
             b_left=.8, b_right=.8, density=.8)
    br = 3.0; t = np.linspace(-np.pi / 2, np.pi / 2, 9)
    rev(ch, 'fs.bead', [(br * np.sin(a), br * np.cos(a)) for a in t], (0, sy - br, zf), (0, 1, 0), BARREL, 'bead', g, nseg=14, density=.8)


# ============================================================================================ the whistle ring (Barrel/Drum)
RING_R = 44.0
PIPE_R = 13.0
PIPE_LEN = (62.0, 46.0, 57.0, 37.0, 52.0, 32.0, 42.0, 27.0)   # bell lengths round the ring: a chord, not a staircase
PIPE_Z = 229.0


def whistle_angle(k): return np.pi / 2 + k * TAU / D.DRUM_N


def drum(ch):
    g = 'drum'
    # ratchet plate: eight rounded teeth, one per whistle
    n = 72; a = np.linspace(0, TAU, n, endpoint=False); r = 45.0 + 6.5 * np.abs(np.cos(4 * (a - np.pi / 2))) ** .6
    S.zplate(ch, 'ratchet', S.ccw(np.stack([r * np.cos(a), BY + r * np.sin(a)], 1)), 193.0, 199.0, DRUM, 'steel', g, b_rear=.9, b_front=.9, density=.7, ns=1,
             through=[dict(loop=S.circle_loop(TUBE_R + .3, 0.0, BY, n=28), b=0.0)])
    torus(ch, 'manifold', (0, BY, 205.0), Z, RING_R - 2.0, 7.4, DRUM, 'brass', g, nR=48, nr=8, density=.9)
    for k in range(D.DRUM_N):
        an = whistle_angle(k); c = np.array([RING_R * np.cos(an), BY + RING_R * np.sin(an), 0.0]); zt = PIPE_Z + PIPE_LEN[k]; R = PIPE_R
        cup = [(203.0, 4.2), (213.0, 4.2), (214.0, 7.0), (216.0, 11.0), (219.0, 12.6), (222.6, 12.6), (223.2, 11.8), (223.2, 9.0)]
        rev(ch, 'w%d.cup' % k, cup, c, Z, DRUM, 'brass', g, nseg=16, density=.9, ref=(np.cos(an), np.sin(an), 0))
        rev(ch, 'w%d.gap' % k, [(223.0, 9.2), (PIPE_Z + .5, 9.2)], c, Z, DRUM, 'dark', g, nseg=10, density=.4)
        bell = [(PIPE_Z, 9.0), (PIPE_Z, R - .8), (PIPE_Z + .8, R), (PIPE_Z + 4.0, R), (PIPE_Z + 4.6, R - .8), (zt - 4.0, R - .8), (zt - 3.4, R + .1), (zt - 1.0, R + .1), (zt + 2.4, R - 2.2), (zt + 5.0, R - 5.6),
                (zt + 6.4, 4.4), (zt + 9.4, 4.4), (zt + 11.0, 0.0)]
        rev(ch, 'w%d.bell' % k, bell, c, Z, DRUM, 'pipe', g, nseg=18, density=1.2, kink=.8, ref=(-np.cos(an), -np.sin(an), 0), tags=dict(whistle=k))


# ============================================================================================ one 40 mm round (Magazine) and the breech ring (Bolt)
def magazine(ch):
    prof = [(115.0, 0.0), (115.0, 7.2), (116.0, 8.4), (124.0, 8.4), (124.0, 19.0), (124.6, 20.0), (127.0, 20.0), (127.6, 18.6), (130.0, 18.6), (131.0, 19.6), (174.0, 19.6), (175.0, 20.0), (179.0, 20.0),
            (180.0, 19.4), (185.0, 18.9), (191.0, 16.6), (196.0, 13.0), (200.4, 8.6), (203.4, 4.6), (205.0, 1.6), (205.0, 0.0)]
    rev(ch, 'round', prof, AXIS, Z, MAG, 'round', 'mag', nseg=36, density=1.5, ref=(1, 0, 0))


def breech(ch):
    g = 'action'; R = 30.4
    rev(ch, 'breech', [(BREECH_Z, BORE_R), (BREECH_Z, R - 1.2), (BREECH_Z + 1.2, R), (CHAMBER_Z[0] - 1.2, R), (CHAMBER_Z[0], R - 1.2), (CHAMBER_Z[0], CHAMBER_R - .5)], AXIS, Z, BOLT, 'brass', g, nseg=40,
              density=1.0, ref=(0, -1, 0))
    hook = F([(96.0, BY + 38.6), (110.6, BY + 38.6), (110.6, BY + 27.5), (124.0, BY + 27.5), (124.0, BY + 36.0), (119.0, BY + 43.5), (100.0, BY + 44.5), (92.0, BY + 48.0), (89.0, BY + 45.0)],
             [1.5, 0, 0, 0, 5.0, 5.0, 4.0, 1.5, 2.0])
    S.xplate(ch, 'hook', hook, -7.5, 7.5, BOLT, 'steel', g, b_left=1.2, b_right=1.2, density=.9)


# ============================================================================================ texel budget and build
def _n(*prefixes): return lambda c: c.name.startswith(prefixes)


DENSITY = [
    (_n('boiler'), 1.15), (_n('rv'), .3), (_n('band', 'flange'), .8), (_n('breechface', 'pinhole'), .5), (_n('dome'), .9), (_n('gauge.face'), 3.2), (_n('gauge'), .9), (_n('hw', 'sv'), .7),
    (_n('rs.', 'fs.'), .8), (_n('fork.floor'), .3), (_n('frame', 'fork'), .75), (_n('fpin', 'pivot'), .5), (_n('guard', 'trigger'), .85), (_n('gripcap'), .6), (_n('grip'), 1.2),
    (_n('stock'), 2.1), (_n('volute'), 1.5), (_n('butt'), .6), (_n('comb'), .8),
    (_n('chamber.in', 'chamber.end', 'bore'), .25), (_n('chamber'), .8), (_n('lump'), .5), (_n('tube'), .6), (_n('collar', 'stay'), .8), (_n('sleeve'), 1.4),
    (_n('horn.in'), .9), (_n('horn.lip'), .8), (_n('horn'), 1.6),
    (_n('ratchet.h'), .3), (_n('ratchet'), .6), (_n('manifold'), .8), (_n('w0', 'w1', 'w2', 'w3', 'w4', 'w5', 'w6', 'w7'), 1.05),
    (_n('round'), 1.4), (_n('breech', 'hook'), .8),
]


def build():
    ch = []
    boiler(ch); rear_sight(ch); frame(ch); grip(ch); stock(ch); barrel(ch); horn(ch); drum(ch); magazine(ch); breech(ch)
    seen = {}
    for c in ch:
        k = seen.get(c.name, 0); seen[c.name] = k + 1
        if k: c.name = '%s~%d' % (c.name, k)
    for c in ch:
        for pred, dens in DENSITY:
            if pred(c): c.density = dens; break
    bad = kit.validate(ch)
    if bad: raise ValueError('inside-out or empty charts: %s' % bad[:12])
    mag = np.vstack([c.P for c in ch if c.part == MAG]) * 1000; centre = (mag.min(0) + mag.max(0)) / 2
    assert np.linalg.norm(centre - D.MAG_HOME) < .05, ('round bounds centre off the seat', centre, D.MAG_HOME)
    return ch

"""DUAL UZIS COTTONMOUTH: an original compact machine pistol for Warp Speed's `uzis` (a pair; one mesh serves both
hands), built as clean separate solids (millimetres, model space). Design: ~/ashfall/campaign/speed/weapons/uzis/
DESIGN.md. Datums: uzis_datums.py.

Slots (the game's dual-uzis.json parts Body, Magazine; nothing moves relative to the gun):
  body  (dual-uzis#0)  the coffin-section receiver (port, knob slot), sight rib and sights, the studded rear cap with
                       its sling ring and padlock, the lower frame with the hooked trigger guard, trigger and controls,
                       the grip with its magazine well, the perforated shroud with the barrel, the ported compensator
  mag   (dual-uzis#1)  the straight magazine, seated in the grip (top hidden)
"""
import numpy as np
from fine import kit
from . import shapes as S
from . import uzis_datums as D
from .mk18_model import sweep3

BODY, MAG = 'dual-uzis#0', 'dual-uzis#1'
ART_OFFSET = {'dual-uzis': (0, 0, 0)}
EMPTY_SLOTS = []
GROUPS = ('body', 'mag')

BORE_Y = D.BORE_Y
MUZZLE_Z = D.MUZZLE[2]


def F(pts, r, seg=1.5):
    return S.fillet_loop(np.asarray(pts, float), r, seg)


def _u(v): v = np.asarray(v, float); return v / np.linalg.norm(v)


def smoothstep(a, b, x):
    t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


# ============================================================================================ receiver (coffin chamfers)
# v2 (2026-12-13 proportions pass, author: "the proportions are a bit off"): the v1 receiver (z -112..250, y 24..92)
# was short and low against the source-sized grip and left a 210 mm stick of shroud and compensator in front (35% of
# the length). v2 runs the receiver further both ways and raises it 8 mm; the stub is 124 mm. Grip, magazine, trigger
# and every gameplay datum are unchanged (the hand, muzzle and spin pivot come from C#).
REAR, FRONT = -45.0, 86.0      # v2 shifts of the rear and front ends against v1
REC_Z = (-112.0 + REAR, 250.0 + FRONT)
REC_BOT, REC_TOP, RHW = 24.0, 100.0, 23.0
NOSE_TOP = 78.0
REC_BEV = 6.0                  # a 45 deg coffin chamfer round every edge of both flanks
STEP_Z = (160.0 + FRONT - 10.0, 190.0 + FRONT - 14.0)   # where the top steps down into the nose
# side profile (z, y): sloped rear top, a long flat top, a step down into a lower nose round the barrel
REC_PROFILE = [(REC_Z[0], REC_BOT), (REC_Z[1], REC_BOT), (REC_Z[1], NOSE_TOP), (STEP_Z[1], NOSE_TOP), (STEP_Z[0], REC_TOP), (REC_Z[0] + 22.0, REC_TOP),
               (REC_Z[0], REC_TOP - 22.0)]
REC_PROFILE_R = [7.0, 7.0, 8.0, 14.0, 14.0, 10.0, 9.0]
PORT = dict(z=(96.0, 156.0), y=(52.0, 80.0))
SLOT = dict(z=(132.0, 200.0), y=(62.0, 72.0))
KNOB_Z, KNOB_Y = 190.0, 67.0
CAP_Z = (REC_Z[0] - 15.0, REC_Z[0] + 3.0)


def flank_x(y, sgn=1):
    return sgn * RHW


def receiver(ch):
    """The receiver: flat flanks (the paint's canvas) with a 45 deg coffin chamfer all round, a sloped rear top, a
    long flat top and a step down into a lower nose round the barrel; the ejection port in the right flank, the knob
    slot in the left; a studded end cap at the rear."""
    g = 'body'; cy = lambda lo, hi: (lo + hi) / 2  # noqa: E731
    port = S.rrect_loop(PORT['z'][1] - PORT['z'][0], PORT['y'][1] - PORT['y'][0], 3.0, cx=cy(*PORT['z']), cy=cy(*PORT['y']))
    slot = S.rrect_loop(SLOT['z'][1] - SLOT['z'][0], SLOT['y'][1] - SLOT['y'][0], 4.5, cx=cy(*SLOT['z']), cy=cy(*SLOT['y']))
    S.xplate(ch, 'rec', F(REC_PROFILE, REC_PROFILE_R), -RHW, RHW, BODY, 'rec', g, b_left=REC_BEV, b_right=REC_BEV, kind='chamfer',
             right=[dict(loop=port, depth=15.0, b=1.2, material='rec_in', floor_material='carrier')],
             left=[dict(loop=slot, depth=9.0, b=1.0, material='rec_in', floor_material='cavity')], density=1.0)
    # the rear end cap: a chamfered collar over the rear end with pyramid studs on its back face
    c0, c1 = CAP_Z
    S.xplate(ch, 'cap', F([(c0, 21.0), (c1, 21.0), (c1, REC_TOP - 14.0), (c0, REC_TOP - 26.0)], [4.5, 4.5, 4.5, 4.5]), -RHW - 1.8, RHW + 1.8, BODY, 'steel_dark', g,
             b_left=3.5, b_right=3.5, kind='chamfer', density=1.0)
    for k, (x, y) in enumerate(((-13.0, 58.0), (0.0, 59.5), (13.0, 58.0))):          # one row (a 2 x 2 block over the ring read as a face)
        S.revolve(ch, 'stud.%d' % k, [(-.5, 0), (-.5, 4.6), (.6, 4.6), (1.6, 3.9), (6.8, .4), (7.0, 0)], (x, y, c0), (0, 0, -1), BODY, 'stud', g, nseg=16, density=.9)
    # takedown pins through the receiver's lower flanks
    for z in (REC_Z[0] + 16.0, REC_Z[1] - 14.0):
        for sgn in (1, -1):
            S.revolve(ch, 'pin.%d%+d' % (int(z), sgn), [(-.6, 0), (-.6, 3.2), (.5, 3.2), (1.0, 2.6), (1.0, 0)], (sgn * RHW, 33.0, z), (sgn, 0, 0), BODY, 'steel', g,
                      nseg=12, density=1.0)
    # charging knob in the left slot (static: the game never racks the uzis)
    S.revolve(ch, 'knob', [(0, 0), (0, 4.4), (12.0, 4.4), (13.5, 6.2), (16.0, 8.8), (23.5, 8.8), (25.5, 7.2), (26.5, 0)], (-RHW + 8.0, KNOB_Y, KNOB_Z), (-1, 0, 0),
              BODY, 'steel', g, nseg=24, density=1.3)


def sights(ch):
    """A low rib along the flat top with a protected rear sight on it, and a tall protected front sight tower on the
    nose (two ears round a post), the post level with the rear notch."""
    g = 'body'; fz = FRONT
    r0 = REC_Z[0] + 26.0; z0 = r0 - 2.0; s0 = STEP_Z[0] - 4.0
    S.xplate(ch, 'rib', F([(z0, REC_TOP - 2.0), (s0, REC_TOP - 2.0), (s0, REC_TOP + 5.0), (z0, REC_TOP + 5.0)], [0, 0, 1.5, 1.5]), -6.0, 6.0, BODY, 'steel_dark', g,
             b_left=.9, b_right=.9, density=.9)
    for sgn in (1, -1):
        x0, x1 = sorted((sgn * 4.0, sgn * 9.5))
        S.xplate(ch, 'rsight.ear%+d' % sgn, F([(r0 - 2.0, REC_TOP - 2.0), (r0 + 22.0, REC_TOP - 2.0), (r0 + 19.0, REC_TOP + 16.0), (r0 + 10.0, REC_TOP + 20.0), (r0 + 1.0, REC_TOP + 16.0)],
                                                  [0, 0, 3.0, 4.0, 3.0]),
                 x0, x1, BODY, 'steel_dark', g, b_left=1.0, b_right=1.0, density=1.0)
        x0, x1 = sorted((sgn * 3.5, sgn * 8.5))
        S.xplate(ch, 'fsight.ear%+d' % sgn, F([(fz + 222.0, NOSE_TOP + 6.0), (fz + 248.0, NOSE_TOP + 6.0), (fz + 246.0, NOSE_TOP + 34.0), (fz + 237.0, NOSE_TOP + 40.0),
                                                  (fz + 226.0, NOSE_TOP + 34.0)], [0, 0, 3.0, 4.0, 3.0]),
                 x0, x1, BODY, 'steel_dark', g, b_left=.9, b_right=.9, density=1.0)
    S.xplate(ch, 'rsight.block', F([(r0, REC_TOP - 2.0), (r0 + 18.0, REC_TOP - 2.0), (r0 + 17.0, REC_TOP + 11.5), (r0 + 1.0, REC_TOP + 11.5)], [0, 0, 1.5, 1.5]), -4.2, 4.2,
             BODY, 'steel_dark', g,
             b_left=.8, b_right=.8, density=1.0)
    S.xplate(ch, 'fsight.base', F([(fz + 218.0, NOSE_TOP - 2.0), (fz + 250.0, NOSE_TOP - 2.0), (fz + 250.0, NOSE_TOP + 8.0), (fz + 221.0, NOSE_TOP + 8.0)], [0, 0, 2.5, 2.5]),
             -10.5, 10.5, BODY, 'steel_dark', g,
             b_left=1.5, b_right=1.5, kind='chamfer', density=.9)
    S.xplate(ch, 'fsight.post', F([(fz + 232.0, NOSE_TOP + 6.0), (fz + 240.0, NOSE_TOP + 6.0), (fz + 238.5, REC_TOP + 12.0), (fz + 233.5, REC_TOP + 12.0)], [0, 0, 1.0, 1.0]),
             -1.8, 1.8, BODY, 'bone', g,
             b_left=.5, b_right=.5, density=1.2)


def padlock(ch):
    """A sling lug on the cap's back, a ring through it and a padlock hanging from the ring."""
    g = 'body'; dz = REAR; zc = -134.5 + dz; RR, rw, sr, sw = 7.5, 1.7, 7.5, 2.4
    S.xplate(ch, 'lug', F([(-141.0 + dz, 24.0), (-126.0 + dz, 24.0), (-126.0 + dz, 42.0), (-134.0 + dz, 43.0), (-142.0 + dz, 34.0)], [0, 0, 0, 4.0, 4.0]), -3.5, 3.5,
             BODY, 'steel_dark', g, b_left=.8, b_right=.8, through=[dict(loop=S.circle_loop(3.6, zc, 32.0), b=.5)], density=.8)
    sec = np.stack([np.cos(np.linspace(0, 2 * np.pi, 9)[:-1]), np.sin(np.linspace(0, 2 * np.pi, 9)[:-1])], 1)
    t = np.linspace(0, 2 * np.pi, 41)
    ring = np.stack([np.sin(t) * RR, 32.0 - RR + np.cos(t) * RR, np.full_like(t, zc)], 1)   # in the x-y plane, its top through the lug hole
    ch.append(sweep3('ring', ring, sec * rw, BODY, 'steel', g, density=.5))
    top = 32.0 - 2 * RR + rw + sw + .4; a = np.linspace(0, np.pi, 17)    # the shackle's top passes inside the ring's bottom wire
    arc = np.stack([np.zeros_like(a), top - sr + np.sin(a) * sr, zc - np.cos(a) * sr], 1)
    path = np.vstack([[[0, top - sr - 11.0, zc - sr]], arc, [[0, top - sr - 11.0, zc + sr]]])
    ch.append(sweep3('shackle', path, sec * sw, BODY, 'steel', g, density=.5))
    yb = top - sr - 9.0
    body = F([(zc - 13.5, yb - 23.0), (zc + 13.5, yb - 23.0), (zc + 13.5, yb), (zc - 13.5, yb)], [6.0, 6.0, 3.0, 3.0])
    S.xplate(ch, 'lock', body, -7.0, 7.0, BODY, 'brass', g, b_left=2.0, b_right=2.0, density=1.0)


# ============================================================================================ lower frame, controls
FRAME_HW = 18.0
FRAME_TOP = 26.0
GUARD_HOLE = [(33.0, -2.0), (120.0, -2.0), (127.0, -14.0), (124.0, -38.0), (113.0, -51.0), (45.0, -51.0), (33.0, -40.0)]


def lower(ch):
    """One lower frame: a beavertail over the web of the hand, the grip's top, a big rounded trigger guard with a
    finger hook at its front, and the strip under the receiver."""
    g = 'body'
    fe = REC_Z[1] - 46.0                      # the frame's front end, under the receiver's nose
    out = F([(-86.0, FRAME_TOP), (fe, FRAME_TOP), (fe, 14.0), (fe - 14.0, 6.0), (147.0, 2.0), (141.0, -8.0), (138.0, -38.0), (131.0, -54.0), (128.0, -71.0),
             (117.0, -72.0), (108.0, -62.0), (42.0, -62.0), (26.0, -55.0), (20.0, -44.0), (20.0, -8.0), (-58.0, -8.0), (-74.0, -6.0), (-88.0, 4.0), (-93.0, 15.0)],
            [0, 0, 4.0, 8.0, 6.0, 8.0, 10.0, 0, 5.0, 4.0, 8.0, 10.0, 8.0, 0, 0, 10.0, 12.0, 8.0, 5.0])
    hole = F(GUARD_HOLE, [6.0, 7.0, 6.0, 12.0, 9.0, 8.0, 7.0])
    S.xplate(ch, 'frame', out, -FRAME_HW, FRAME_HW, BODY, 'frame', g, b_left=2.4, b_right=2.4, through=[dict(loop=hole, b=2.0)], density=1.0)
    trig = F([(50.0, 2.0), (62.0, 2.0), (63.0, -10.0), (62.5, -22.0), (60.0, -32.0), (56.0, -36.5), (52.5, -34.0), (54.5, -22.0), (54.0, -10.0), (51.0, -3.0)],
             [1.2, 1.2, 5.0, 6.0, 3.0, 2.0, 2.0, 5.0, 4.0, 2.0])
    S.xplate(ch, 'trigger', trig, -3.4, 3.4, BODY, 'frame', g, b_left=1.0, b_right=1.0, density=1.4)
    # selector on the left above the grip: a round boss and a short lever pointing back and down
    S.revolve(ch, 'selector', [(0, 0), (0, 6.5), (1.2, 6.5), (2.6, 5.2), (2.6, 0)], (-FRAME_HW + .4, 13.0, -34.0), (-1, 0, 0), BODY, 'steel', g, nseg=22, density=1.2)
    S.xplate(ch, 'selector.lever', F([(-36.0, 15.5), (-34.0, 10.0), (-52.0, 3.0), (-55.0, 7.0)], [1.5, 1.5, 2.5, 2.5]), -FRAME_HW - 3.4, -FRAME_HW - 1.6, BODY, 'steel', g,
             b_left=.6, b_right=.6, density=1.2)
    # magazine release: round buttons on both sides of the grip's top behind the guard
    for sgn in (1, -1):
        S.revolve(ch, 'release%+d' % sgn, [(0, 0), (0, 5.0), (1.4, 5.0), (2.4, 4.0), (2.4, 0)], (sgn * (FRAME_HW - .4), -1.0, 14.0), (sgn, 0, 0), BODY, 'steel', g,
                  nseg=18, density=1.2)
        for z, y in ((-62.0, 15.0), (fe - 22.0, 16.0), (100.0, 14.0)):
            S.revolve(ch, 'pin.f%d%+d' % (int(z), sgn), [(-.6, 0), (-.6, 2.8), (.5, 2.8), (.9, 2.2), (.9, 0)], (sgn * FRAME_HW, y, z), (sgn, 0, 0), BODY, 'steel', g,
                      nseg=12, density=1.0)


# ============================================================================================ grip
GRIP_Y = (6.0, -165.0)
MAG_HW, MAG_HD = 11.5, 25.0
MAG_ZC = D.SRC_MAG_CENTER[2]
WELL_C = 1.5
PANEL_X = 23.2


def grip_front(y):
    y = np.asarray(y, float)
    return 24.0 + 1.5 * np.exp(-((y + 95) / 40) ** 2) + 3.5 * smoothstep(-148, -165, y) ** 2 - 2.0 * smoothstep(-20, 6, y)


def grip_back(y):
    y = np.asarray(y, float)
    return -62.0 - 7.5 * np.exp(-((y + 66) / 34) ** 2) + 6.0 * smoothstep(-28, 6, y) - 3.5 * smoothstep(-145, -165, y) ** 1.5


def grip_halfw(y):
    y = np.asarray(y, float); return 18.5 + .8 * np.exp(-((y + 75) / 40) ** 2) + 2.2 * smoothstep(-148, -165, y)


def _grip_sec(y, T):
    zb, zf = grip_back(y), grip_front(y); zc = (zb + zf) / 2; hd = (zf - zb) / 2
    e = np.clip((y - GRIP_Y[1]) / 4.0, 0, 1); sh = 1 - .06 * (1 - np.sqrt(1 - (1 - e) ** 2))
    a, b = S.superellipse(T, grip_halfw(y), hd, 3.0)
    return a * sh, zc + b * sh


def _well_loop(extra=WELL_C, r=5.0):
    return S.rrect_loop(2 * (MAG_HW + extra), 2 * (MAG_HD + extra), r, cx=0.0, cy=float(MAG_ZC), seg=1.2)


def grip(ch):
    """A deep near-vertical grip round the magazine (the source's envelope: the fist was posed on it): a palm swell
    on the backstrap, a slight belly on the front strap, a flared heel and toe; the magazine well opens in its base."""
    y0, y1 = GRIP_Y

    def sec(V, T):
        y = y0 + V * (y1 - y0); a, z = _grip_sec(y, T)
        return np.stack([a, y + 0 * a, z], -1)
    vs = np.r_[np.linspace(0, .95, 24), np.linspace(.95, 1.0, 5)[1:]]
    S.loft(ch, 'grip', sec, vs, BODY, 'frame', 'body', nu=44, density=1.1, cap0=False, cap1=False)
    t = np.linspace(0, 1, 89)[:-1]; a, z = _grip_sec(y1, t); outer = np.stack([a, z], 1)
    ch.append(kit.planar('grip.base', (0, y1, 0), (1, 0, 0), (0, 0, 1), S.ccw(outer), BODY, 'frame', 'body', holes=[_well_loop()], density=.8))
    ys = np.linspace(y1, -20.0, 6); base = _well_loop(); base = np.vstack([base, base[:1]]); kk = np.arange(len(base), dtype=float)

    def wf(U, V):
        y = np.interp(U, np.arange(len(ys), dtype=float), ys); P = np.zeros(U.shape + (3,))
        P[..., 0] = np.interp(V, kk, base[:, 0]); P[..., 1] = y; P[..., 2] = np.interp(V, kk, base[:, 1]); return P
    c = kit.surface('well', wf, np.arange(len(ys), dtype=float), kk, BODY, 'cavity', 'body', flip=False, density=.2)
    ctr = np.stack([np.zeros(len(c.P)), c.P[:, 1] * 1000, np.full(len(c.P), MAG_ZC)], 1)
    if (c.N * (c.P * 1000 - ctr)).sum() > 0:
        c = kit.surface('well', wf, np.arange(len(ys), dtype=float), kk, BODY, 'cavity', 'body', flip=True, density=.2)
    ch.append(c)
    # grip panels: flat brown slabs with rounded edges on both sides, leaving a steel front strap and backstrap
    ys = np.linspace(-10.0, -152.0, 14); back = np.stack([grip_back(ys) + 6.5, ys], 1); front = np.stack([grip_front(ys[::-1]) - 6.0, ys[::-1]], 1)
    pts = np.vstack([back, front]); rad = np.zeros(len(pts)); rad[[0, len(ys) - 1, len(ys), -1]] = 7.0
    out = S.fillet_loop(pts, rad, 1.5)
    for sgn in (1, -1):
        x0, x1 = (14.0, PANEL_X) if sgn > 0 else (-PANEL_X, -14.0)
        S.xplate(ch, 'gpanel%+d' % sgn, out, x0, x1, BODY, 'grip', 'body', b_left=3.2 if sgn < 0 else 0.0, b_right=3.2 if sgn > 0 else 0.0, ns=3,
                 cap0=(sgn > 0), cap1=(sgn < 0), density=1.15)
        zc = float((grip_back(-82.0) + grip_front(-82.0)) / 2)
        S.revolve(ch, 'gscrew%+d' % sgn, [(-.8, 0), (-.8, 4.4), (.4, 4.4), (1.0, 3.6), (1.2, 0)], (sgn * PANEL_X, -82.0, zc), (sgn, 0, 0),
                  BODY, 'steel', 'body', nseg=14, density=1.0)


# ============================================================================================ shroud, barrel, compensator
SHROUD_Z = (REC_Z[1] - 2.0, 402.0)
COMP_Z = (400.0, MUZZLE_Z)


def _octagon(apothem, cy):
    R = apothem / np.cos(np.pi / 8); a = np.pi / 8 + np.arange(8) * np.pi / 4
    return np.stack([R * np.cos(a), cy + R * np.sin(a)], 1)


def _face_len(apothem, r):
    return 2 * apothem * np.tan(np.pi / 8) - 2 * r * np.tan(np.pi / 8)


def shroud(ch):
    """A perforated octagonal barrel shroud (round vents on the sides and upper diagonals, staggered), the barrel
    inside, then a short octagonal compensator with round ports on its sides and top."""
    g = 'body'; ap, r = 19.0, 2.4; L = _face_len(ap, r); z0, z1 = SHROUD_Z
    holes = {}
    for f, phase in ((7, 0.0), (3, 0.0), (0, .5), (2, .5)):        # 7 right, 3 left, 0 / 2 upper diagonals
        zs = z0 + 16.0 + (np.arange(6) + phase) * 21.0
        holes[f] = [S.circle_loop(4.0, L / 2, z, seg=.9) for z in zs if z < z1 - 12.0]
    S.polytube(ch, 'shroud', _octagon(ap, BORE_Y), r, z0, z1, 2.2, BODY, 'shroud', 'cavity', g, face_holes=holes, density=1.0, in_density=.25, end_bevel=1.2)
    S.revolve(ch, 'barrel', [(REC_Z[1] - 4.0, 8.0), (COMP_Z[1] - 8.0, 8.0)], (0, BORE_Y, 0), (0, 0, 1), BODY, 'steel_dark', g, nseg=20, density=.5)
    ap2, r2 = 14.0, 2.0; L2 = _face_len(ap2, r2); c0, c1 = COMP_Z
    ch_holes = {7: [S.circle_loop(3.3, L2 / 2, z, seg=.8) for z in (c0 + 16.0, c0 + 31.0, c0 + 46.0)],
                3: [S.circle_loop(3.3, L2 / 2, z, seg=.8) for z in (c0 + 16.0, c0 + 31.0, c0 + 46.0)],
                1: [S.circle_loop(3.0, L2 / 2, z, seg=.8) for z in (c0 + 23.0, c0 + 41.0)]}
    S.polytube(ch, 'comp', _octagon(ap2, BORE_Y), r2, c0, c1, 2.6, BODY, 'comp', 'cavity', g, face_holes=ch_holes, density=1.0, in_density=.3, end_bevel=1.4)
    S.disc(ch, 'comp.baffle', (0, BORE_Y, c1 - 9.0), (0, 0, 1), 11.6, BODY, 'steel_dark', g, r_in=5.0, density=.5)
    S.disc(ch, 'comp.bore', (0, BORE_Y, c1 - 9.2), (0, 0, 1), 5.2, BODY, 'cavity', g, density=.3)
    # a collar where the shroud meets the receiver's front
    S.revolve(ch, 'collar', [(REC_Z[1] - 1.0, 0), (REC_Z[1] - 1.0, 23.5), (REC_Z[1] + 6.0, 23.5), (REC_Z[1] + 8.0, 21.6), (REC_Z[1] + 8.0, 0)], (0, BORE_Y, 0), (0, 0, 1),
              BODY, 'steel_dark', g, nseg=32, density=.8)


# ============================================================================================ magazine (dual-uzis#1)
MAG_TOP = 8.0
MAG_BASE_T = 8.0
BASE_OVER = (2.2, 3.0, 3.0)


def mag_bottom_y():
    return 2 * D.SRC_MAG_CENTER[1] - MAG_TOP


def magazine(ch):
    g = 'mag'; y_bot = mag_bottom_y(); y_hide = GRIP_Y[1] + 12.0

    def make(name, ya, yb, density, n, keys=None, cap0=False):
        def sec(V, T):
            y = ya + V * (yb - ya)
            a, b = S.superellipse(T, MAG_HW, MAG_HD, 4.5)
            band = .9 * np.clip((y_bot + MAG_BASE_T + 14.0 - y) / 2.0, 0, 1)
            a = a * (1 + band / MAG_HW); b = b * (1 + band / MAG_HD)
            return np.stack([a, y + 0 * a, MAG_ZC + b], -1)
        vs = np.linspace(0, 1, n)
        if keys is not None: vs = np.unique(np.r_[vs, [(k - ya) / (yb - ya) for k in keys if ya > k > yb]])
        return S.loft(ch, name, sec, vs, MAG, 'mag', g, nu=40, density=density, cap0=cap0, cap1=False, cap_material='mag')
    make('mag.top', MAG_TOP, y_hide, .1, 3, cap0=True)
    keys = [y_bot + MAG_BASE_T + 14.0 - d for d in (0, .5, 1.0, 1.5, 2.0)]
    make('mag.body', y_hide, y_bot + MAG_BASE_T - 1.0, 1.0, 14, keys)
    ox, orr, of = BASE_OVER
    base = F([(MAG_ZC - MAG_HD - orr, y_bot), (MAG_ZC + MAG_HD + of, y_bot), (MAG_ZC + MAG_HD + of, y_bot + MAG_BASE_T), (MAG_ZC - MAG_HD - orr, y_bot + MAG_BASE_T)],
             [3.0, 3.0, 2.0, 2.0])
    S.xplate(ch, 'mag.base', base, -MAG_HW - ox, MAG_HW + ox, MAG, 'magbase', g, b_left=1.8, b_right=1.8, density=1.3)


def slot_anchors(charts):
    """{slot: [model mm]}: keep the magazine's bounds centre on the source's (y, z) and x = 0 (pickups and copies draw
    slot #1 where it is modelled; the length sets y, the symmetric overhangs set z, an anchor fixes any residue)."""
    P = np.vstack([c.P for c in charts if c.part == MAG]) * 1000; lo, hi = P.min(0), P.max(0)
    home = np.array([0.0, D.SRC_MAG_CENTER[1], D.SRC_MAG_CENTER[2]]); a = home.copy(); need = False
    for i in (0, 1, 2):
        if abs((lo[i] + hi[i]) / 2 - home[i]) < 1e-3: continue
        need = True
        if (lo[i] + hi[i]) / 2 > home[i]: a[i] = 2 * home[i] - hi[i]
        else: a[i] = 2 * home[i] - lo[i]
    return {('dual-uzis', 1): [tuple(a)]} if need else {}


# ============================================================================================ texel budget
def _n(*prefixes): return lambda c: c.name.startswith(prefixes)


DENSITY = [
    (_n('well', 'mag.top', 'frame.c', 'shroud.in', 'comp.in', 'comp.bore', 'comp.baffle'), .12),
    (_n('rec.h'), .5), (_n('rec.c'), 1.7), (_n('rec.rim'), 1.25), (_n('rec'), .8),
    (_n('cap'), .9), (_n('stud'), .7), (_n('knob'), 1.2),
    (_n('grip.s'), .9), (_n('grip'), .8), (_n('gpanel'), 1.15), (_n('frame'), 1.0), (_n('mag.body'), .9), (_n('mag.base'), 1.2),
    (_n('rib', 'rsight', 'fsight'), .9), (_n('shroud'), 1.0), (_n('comp'), .9), (_n('barrel'), .35), (_n('collar'), .8),
    (_n('lug', 'ring', 'shackle'), .5), (_n('lock'), .9),
]


# ============================================================================================ build
def build():
    ch = []
    receiver(ch); sights(ch); padlock(ch); lower(ch); grip(ch); shroud(ch); magazine(ch)
    seen = {}
    for c in ch:
        k = seen.get(c.name, 0); seen[c.name] = k + 1
        if k: c.name = '%s~%d' % (c.name, k)
    for c in ch:
        for pred, dens in DENSITY:
            if pred(c): c.density = dens; break
    bad = kit.validate(ch)
    if bad: raise ValueError('inside-out or empty charts: %s' % bad[:12])
    return ch

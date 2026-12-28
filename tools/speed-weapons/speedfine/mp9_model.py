"""MP9 WIDOW: an original MP9-class compact SMG for Warp Speed, built as clean separate solids (millimetres, model
space). Design: ~/ashfall/campaign/speed/weapons/mp9/DESIGN.md. Datums: mp9_datums.py.

Slots (the game's mp9.json parts Body, Magazine, Bolt, SourceRetainedSuppressor):
  body    (mp9#0)  the boxy receiver (port, charging slot, nose), top rail, the lower frame (trigger guard running into
                   the forward-raked foregrip), the pistol grip with its magazine well, controls, the extended skeleton
                   stock with its barbed wire
  mag     (mp9#1)  the complete straight magazine (the game copies it into the offered and held magazine)
  bolt    (mp9#2)  bolt seen in the right port, the operating arm in the left slot, stem and knob: moves back with
                   BoltTravel (rack), so the port opens on the chamber and the top round
  supp    (mp9#3)  barrel stub and the suppressor with its crown (static)
"""
import numpy as np
from fine import kit
from . import shapes as S
from . import mp9_datums as D
from .mk18_model import sweep3

BODY, MAG, BOLT, SUPP = 'mp9#0', 'mp9#1', 'mp9#2', 'mp9#3'
ART_OFFSET = {'mp9': (0, 0, 0)}
EMPTY_SLOTS = []
GROUPS = ('body', 'mag', 'bolt')

BORE_Y = D.BORE_Y
MUZZLE_Z = D.MUZZLE[2]


def F(pts, r, seg=1.5):
    return S.fillet_loop(np.asarray(pts, float), r, seg)


def _u(v): v = np.asarray(v, float); return v / np.linalg.norm(v)


def smoothstep(a, b, x):
    t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


# ============================================================================================ magazine axis
# straight and vertical through the game's magazine home: the source's feed axis is (0, -1, 0)
MAG_T = 0.0
MAG_HW, MAG_HD = 11.0, 23.3          # body half width (x) and half depth (z): the source magazine is x +-10.9, z 14.6..61.3
MAG_DZ = MAG_HD
WELL_C = 1.5


def mag_zc(y):
    return D.MAG_HOME[2] + MAG_T * (np.asarray(y, float) - D.MAG_HOME[1])


# ============================================================================================ receiver
REC_Z = (-97.0, 238.0)
REC_BOT, REC_TOP, RHW = 8.0, 78.5, 21.0
STEP_Y = 25.0                       # upper receiver (+-21) over a narrower lower skirt (+-19): a shadow line along the flank
SKIRT_HW = 19.0
PORT = dict(z=(30.0, 86.0), y=(30.0, 56.0))
SLOT = dict(z=(2.0, 112.0), y=(59.0, 69.0))
RAIL_BASE, RAIL_TOP = 78.0, 82.2     # the reflex foot's bottom is y 82.25
RAIL_Z = (-74.0, 222.0)
NOSE_Z = (238.0, 262.0)
# side profile (z, y) of the upper receiver: sloped rear end plate, flat top under the rail, the top front tapering
REC_PROFILE = [(-97.0, STEP_Y - 2.0), (238.0, STEP_Y - 2.0), (238.0, 70.0), (226.0, REC_TOP), (-78.0, REC_TOP), (-97.0, 58.0)]
REC_PROFILE_R = [5.0, 5.0, 6.0, 10.0, 12.0, 8.0]


def receiver(ch):
    """The receiver: an upper with flat flanks (the paint's canvas), rounded long edges, a sloped rear end plate and a
    tapering top front, the ejection port on the right and the charging slot on the left; a narrower lower skirt under
    it (the step reads as upper / lower receiver); an octagonal coffin-chamfered nose in front."""
    g = 'body'
    cy = lambda lo, hi: (lo + hi) / 2  # noqa: E731
    port = S.rrect_loop(PORT['z'][1] - PORT['z'][0], PORT['y'][1] - PORT['y'][0], 3.0, cx=cy(*PORT['z']), cy=cy(*PORT['y']))
    slot = S.rrect_loop(SLOT['z'][1] - SLOT['z'][0], SLOT['y'][1] - SLOT['y'][0], 4.5, cx=cy(*SLOT['z']), cy=cy(*SLOT['y']))
    S.xplate(ch, 'rec', F(REC_PROFILE, REC_PROFILE_R), -RHW, RHW, BODY, 'rec', g, b_left=3.5, b_right=3.5, ns=4,
             right=[dict(loop=port, depth=RHW, b=1.2, material='rec_in', floor_material='cavity')],
             left=[dict(loop=slot, depth=12.0, b=1.0, material='rec_in', floor_material='cavity')], density=1.0)
    skirt = F([(-95.0, REC_BOT), (236.0, REC_BOT), (236.0, STEP_Y + 3.0), (-95.0, STEP_Y + 3.0)], [4.0, 4.0, 0, 0])
    S.xplate(ch, 'skirt', skirt, -SKIRT_HW, SKIRT_HW, BODY, 'rec', g, b_left=2.2, b_right=2.2, density=1.0)
    nose = [(9.0, 15.0), (15.5, 21.5), (15.5, 62.0), (9.0, 69.0), (-9.0, 69.0), (-15.5, 62.0), (-15.5, 21.5), (-9.0, 15.0)]
    S.zsolid(ch, 'nose', nose, [3.0] * 8, NOSE_Z[0] - 4.0, NOSE_Z[1], BODY, 'rec', g, b0=0.0, b1=2.8, cap0=False, density=1.0)
    # chamber mouth on the port's front wall (seen with the bolt back)
    zf = PORT['z'][1]
    S.disc(ch, 'chamber.face', (0, BORE_Y, zf - .3), (0, 0, -1), 9.5, BODY, 'steel_in', g, r_in=5.4, density=.8)
    S.disc(ch, 'chamber.bore', (0, BORE_Y, zf - .35), (0, 0, -1), 5.5, BODY, 'cavity', g, density=.4)
    # takedown pins through the skirt (proud heads both sides)
    for z, y in ((-74.0, 16.5), (218.0, 16.5)):
        for sgn in (1, -1):
            S.revolve(ch, 'pin.%d%+d' % (int(z), sgn), [(-.6, 0), (-.6, 3.4), (.5, 3.4), (1.0, 2.8), (1.0, 0)], (sgn * SKIRT_HW, y, z), (sgn, 0, 0), BODY, 'steel', g,
                      nseg=14, density=1.0)


def comb_loop(z0, z1, base, top, pitch=10.0, slot=5.2, depth=2.4, end=3.0):
    """Picatinny comb outline in (z, h): a solid strip from h = base to top - depth with teeth to h = top."""
    teeth = []; z = z1 - end
    while z - (pitch - slot) >= z0 + end - 1e-6: teeth.append((z - (pitch - slot), z)); z -= pitch
    pts = [(z0, base), (z1, base), (z1, top - depth)]
    for a, b in teeth:
        pts += [(b, top - depth), (b, top), (a, top), (a, top - depth)]
    pts += [(z0, top - depth)]
    return S.fillet_loop(np.array(pts, float), .9, seg=.5)


def rails(ch):
    S.xplate(ch, 'rail.top', comb_loop(RAIL_Z[0], RAIL_Z[1], RAIL_BASE - 1.0, RAIL_TOP), -10.5, 10.5, BODY, 'rail', 'body', b_left=.7, b_right=.7,
             kind='chamfer', density=1.0)


# ============================================================================================ lower frame, controls
FRAME_HW = 15.0
GUARD_HOLE = [(74.0, 3.0), (140.0, 3.0), (147.0, -8.0), (139.0, -23.0), (127.0, -25.5), (80.0, -25.5), (73.0, -18.0)]


def lower(ch):
    """One lower frame: a tang over the web of the hand, the grip's top, a big trigger guard whose front runs down
    into the foregrip, and the strip under the receiver to the nose."""
    g = 'body'
    out = F([(-17.0, 10.0), (240.0, 10.0), (240.0, 3.0), (229.0, -3.0), (180.0, -3.0), (163.0, -12.0), (151.0, -30.0), (132.0, -35.0), (84.0, -35.0),
             (70.0, -29.0), (64.0, -8.0), (-4.0, -8.0), (-17.0, 1.0)], [0, 0, 4.0, 6.0, 8.0, 10.0, 12.0, 10.0, 10.0, 8.0, 6.0, 0, 5.0])
    hole = F(GUARD_HOLE, [5.0, 6.0, 7.0, 8.0, 7.0, 7.0, 6.0])
    S.xplate(ch, 'frame', out, -FRAME_HW, FRAME_HW, BODY, 'poly', g, b_left=2.4, b_right=2.4, through=[dict(loop=hole, b=2.0)], density=1.05)
    # trigger: a curved blade, tip forward
    trig = F([(84.0, 4.0), (95.0, 4.0), (97.5, -8.0), (97.0, -16.0), (94.0, -21.0), (90.0, -21.5), (89.0, -15.0), (88.0, -6.0), (85.0, -1.0)],
             [1.2, 1.2, 5.0, 5.0, 2.5, 2.0, 2.0, 4.0, 2.0])
    S.xplate(ch, 'trigger', trig, -3.2, 3.2, BODY, 'red', g, b_left=1.0, b_right=1.0, density=1.6)
    # cross-bolt safety above the trigger, proud on both sides
    S.revolve(ch, 'safety', [(-FRAME_HW - 2.2, 0), (-FRAME_HW - 2.2, 3.4), (-FRAME_HW - 1.4, 4.2), (FRAME_HW + 1.4, 4.2), (FRAME_HW + 2.2, 3.4), (FRAME_HW + 2.2, 0)],
              (0, 5.0, 104.0), (1, 0, 0), BODY, 'steel_dark', g, nseg=18, density=1.3)
    # magazine release: a paddle behind the guard on both sides of the frame, just above the grip's front
    for sgn in (1, -1):
        x0, x1 = sorted((sgn * (FRAME_HW - .4), sgn * (FRAME_HW + 2.6)))
        S.xplate(ch, 'release%+d' % sgn, F([(56.0, -2.0), (70.0, -2.0), (68.0, 6.0), (57.0, 6.0)], [1.5, 2.5, 2.0, 1.5]), x0, x1, BODY, 'red', g,
                 b_left=.8, b_right=.8, density=1.3)
    for sgn in (1, -1):
        for z, y in ((40.0, 2.0), (160.0, 2.0)):
            S.revolve(ch, 'pin.f%d%+d' % (int(z), sgn), [(-.6, 0), (-.6, 2.8), (.5, 2.8), (.9, 2.2), (.9, 0)], (sgn * FRAME_HW, y, z), (sgn, 0, 0), BODY, 'steel', g,
                      nseg=12, density=1.0)


# ============================================================================================ grip
GRIP_Y = (9.0, -112.0)
FINGER_Y = (-34.0, -58.0, -82.0)


def grip_front(y):
    y = np.asarray(y, float); ridges = sum(np.exp(-((y - yk) / 5.5) ** 2) for yk in FINGER_Y)
    return mag_zc(y) + MAG_DZ + WELL_C + 3.4 + 1.8 * ridges + 3.0 * smoothstep(-100, -112, y) ** 2


def grip_back(y):
    y = np.asarray(y, float)
    return 1.0 - 2.2 * np.exp(-((y + 60) / 26) ** 2) - 13.0 * smoothstep(-16, 9, y) - 4.0 * smoothstep(-94, -112, y) ** 1.5


def grip_halfw(y):
    y = np.asarray(y, float); return 15.5 + .9 * np.exp(-((y + 62) / 32) ** 2) + 1.2 * smoothstep(-98, -112, y)


def _grip_sec(y, T, roll=True):
    y1 = GRIP_Y[1]; zb, zf = grip_back(y), grip_front(y); zc = (zb + zf) / 2; hd = (zf - zb) / 2
    sh = 1.0
    if roll:
        e = np.clip((y - y1) / 4.0, 0, 1); sh = 1 - .08 * (1 - np.sqrt(1 - (1 - e) ** 2))
    a, b = S.superellipse(T, grip_halfw(y), hd, 3.4)
    return a * sh, zc + b * sh


def _well_loop(y, extra=WELL_C, r=5.0):
    return S.rrect_loop(2 * (MAG_HW + extra), 2 * (MAG_DZ + extra), r, cx=0.0, cy=float(mag_zc(y)), seg=1.2)


def grip(ch):
    """Chunky near-vertical grip round the magazine: a palm swell, three soft finger ridges on the front strap, the
    backstrap sweeping back at the top into the tang, a flared heel; the magazine well opens in its base."""
    y0, y1 = GRIP_Y

    def sec(V, T):
        y = y0 + V * (y1 - y0); a, z = _grip_sec(y, T)
        return np.stack([a, y + 0 * a, z], -1)
    vs = np.r_[np.linspace(0, .95, 28), np.linspace(.95, 1.0, 5)[1:]]
    S.loft(ch, 'grip', sec, vs, BODY, 'grip', 'body', nu=40, density=1.2, cap0=False, cap1=False)
    t = np.linspace(0, 1, 81)[:-1]; a, z = _grip_sec(y1, t); outer = np.stack([a, z], 1)
    ch.append(kit.planar('grip.base', (0, y1, 0), (1, 0, 0), (0, 0, 1), S.ccw(outer), BODY, 'poly', 'body', holes=[_well_loop(y1)], density=1.0))
    ys = np.linspace(y1, REC_BOT + 4.0, 8); base = _well_loop(0.0); base = np.vstack([base, base[:1]]); kk = np.arange(len(base), dtype=float)

    def wf(U, V):
        y = np.interp(U, np.arange(len(ys), dtype=float), ys); P = np.zeros(U.shape + (3,))
        P[..., 0] = np.interp(V, kk, base[:, 0]); P[..., 1] = y; P[..., 2] = np.interp(V, kk, base[:, 1]); return P
    c = kit.surface('well', wf, np.arange(len(ys), dtype=float), kk, BODY, 'poly_in', 'body', flip=False, density=.3)
    ctr = np.stack([np.zeros(len(c.P)), c.P[:, 1] * 1000, mag_zc(c.P[:, 1] * 1000)], 1)
    if (c.N * (c.P * 1000 - ctr)).sum() > 0:
        c = kit.surface('well', wf, np.arange(len(ys), dtype=float), kk, BODY, 'poly_in', 'body', flip=True, density=.3)
    ch.append(c)


# ============================================================================================ foregrip
FG_Y = (1.0, -108.0)
FG_RAKE = .14                  # z per mm of drop (bottom forward, ~8 degrees)
FG_GROOVES = (-40.0, -64.0, -88.0)


def fg_zc(y):
    return D.SUPPORT[2] + FG_RAKE * (D.SUPPORT[1] - np.asarray(y, float))


def _fg_sec(y, T):
    y = np.asarray(y, float); hd = 21.0 + 2.5 * smoothstep(-96, -108, y) + 2.0 * smoothstep(-12, 1, y)
    hw = 13.2 + .6 * np.exp(-((y + 60) / 30) ** 2) + 1.6 * smoothstep(-97, -108, y)
    a, b = S.superellipse(T, hw, hd, 3.2)
    groove = sum(np.exp(-((y - yk) / 5.0) ** 2) for yk in FG_GROOVES)
    b = np.where(b < 0, b * (1 - .08 * groove), b)               # finger grooves on the rear face
    e = np.clip((y - FG_Y[1]) / 4.0, 0, 1); sh = 1 - .08 * (1 - np.sqrt(1 - (1 - e) ** 2))
    return a * sh, fg_zc(y) + b * sh


def foregrip(ch):
    y0, y1 = FG_Y

    def sec(V, T):
        y = y0 + V * (y1 - y0); a, z = _fg_sec(y, T); return np.stack([a, y + 0 * a, z], -1)
    vs = np.r_[np.linspace(0, .95, 26), np.linspace(.95, 1.0, 5)[1:]]
    S.loft(ch, 'fgrip', sec, vs, BODY, 'grip', 'body', nu=36, density=1.1, cap0=False, cap1=True, cap_material='poly')


# ============================================================================================ stock
ARM_Y = (28.0, 50.0)
ARM_HW = 6.5
BUTT_Z = -398.0
ARM_Z = (-112.0, -360.0)


def stock(ch):
    """An extended skeleton stock: a hinge block on the receiver's rear end, a flat arm with lightening slots, and a
    shaped butt (comb sloping down to the heel, a waisted front edge, a hooked toe) with a rubber pad."""
    g = 'body'
    hinge = [(11.0, 24.0), (13.0, 27.0), (13.0, 54.0), (10.0, 57.0), (-10.0, 57.0), (-13.0, 54.0), (-13.0, 27.0), (-11.0, 24.0)]
    S.zsolid(ch, 'hinge', hinge, [2.0] * 8, -116.0, REC_Z[0] + 3.0, BODY, 'poly', g, b0=1.9, b1=0.0, cap1=False, density=1.0)
    S.revolve(ch, 'hinge.pin', [(-1.0, 0), (-1.0, 5.0), (1.0, 5.0), (1.6, 4.2), (1.6, 0)], (0, 57.0, -106.0), (0, 1, 0), BODY, 'steel', g, nseg=16, density=1.0)
    z0, z1 = ARM_Z; ya, yb = ARM_Y
    arm = F([(z0, ya), (z0, yb), (z1, yb), (z1, ya)], [0, 0, 3.5, 3.5])
    holes = [dict(loop=S.slot_loop(46.0, 10.0, zc, (ya + yb) / 2, 0.0), b=1.2) for zc in (-160.0, -216.0, -272.0, -328.0)]
    S.xplate(ch, 'stockarm', arm, -ARM_HW, ARM_HW, BODY, 'poly', g, b_left=2.2, b_right=2.2, through=holes, density=1.0)
    butt = F([(-350.0, ya - 6.0), (-350.0, yb + 4.0), (-362.0, 60.0), (BUTT_Z, 54.0), (BUTT_Z, -94.0), (-390.0, -101.0), (-377.0, -100.0), (-371.0, -84.0),
              (-374.0, -40.0), (-364.0, 6.0)], [0, 6.0, 10.0, 6.0, 6.0, 5.0, 5.0, 10.0, 40.0, 26.0])
    S.xplate(ch, 'butt', butt, -14.0, 14.0, BODY, 'poly', g, b_left=4.5, b_right=4.5, ns=4, density=1.0)
    pad = F([(BUTT_Z + 1.5, 53.5), (BUTT_Z - 9.0, 52.0), (BUTT_Z - 9.0, -93.0), (BUTT_Z + 1.5, -94.5)], [0, 4.0, 4.0, 0])
    S.xplate(ch, 'buttpad', pad, -14.5, 14.5, BODY, 'rubber', g, b_left=3.0, b_right=3.0, density=.8)


WIRE_Z = (-140.0, -338.0)


def barbed_wire(ch):
    """Two twisted strands of wire wound round the stock arm in an open helix, with a four-point barb every ~36 mm."""
    g = 'body'; yc = (ARM_Y[0] + ARM_Y[1]) / 2; z0, z1 = WIRE_Z; turns = 4.0; ra, rb = ARM_HW + 1.6, (ARM_Y[1] - ARM_Y[0]) / 2 + 1.6
    n = 240; t = np.linspace(0, 1, n)
    sec = np.stack([np.cos(np.linspace(0, 2 * np.pi, 7)[:-1]), np.sin(np.linspace(0, 2 * np.pi, 7)[:-1])], 1)
    th = 2 * np.pi * turns * t
    for k, ph in enumerate((0.0, np.pi)):
        tw = 1.0 * np.stack([np.cos(th * 6 + ph), np.sin(th * 6 + ph)], 1)        # the two strands twist round each other
        x = np.cos(th) * (ra + tw[:, 0]); y = yc + np.sin(th) * (rb + tw[:, 0]); z = z0 + (z1 - z0) * t + tw[:, 1]
        ch.append(sweep3('wire.%d' % k, np.stack([x, y, z], 1), sec * .95, BODY, 'wire', g, density=.5))
    for j, tb in enumerate(np.linspace(.07, .93, 6)):
        th_ = 2 * np.pi * turns * tb; c = np.array([np.cos(th_) * ra, yc + np.sin(th_) * rb, z0 + (z1 - z0) * tb])
        out = _u([np.cos(th_), np.sin(th_), 0.0])
        for d in (_u(out + np.array([0, 0, .9])), _u(out - np.array([0, 0, .9]))):
            path = np.vstack([c - d * 7.0 + (2 * d) * 7.0 * s for s in np.linspace(0, 1, 5)])
            r = np.array([.9, 1.0, 1.0, 1.0, .9])
            ch.append(sweep3('barb.%d.%d' % (j, int(d[2] > 0)), path, sec * .85, BODY, 'wire', g, density=.5))


# ============================================================================================ suppressor (mp9#3)
SUPP_Z = (262.0, MUZZLE_Z)
SUPP_R = 21.5


def suppressor(ch):
    g = 'body'; z0, z1 = SUPP_Z
    S.revolve(ch, 'barrel', [(NOSE_Z[1] - 3.0, 9.0), (z0 + 2.0, 9.0)], (0, BORE_Y, 0), (0, 0, 1), SUPP, 'steel_dark', g, nseg=24, density=1.0)
    prof = [(z0, 0), (z0, 12.0), (z0 + 1.5, 13.5), (z0 + 6.0, 13.5), (z0 + 8.0, SUPP_R - 1.5), (z0 + 10.0, SUPP_R), (z0 + 20.0, SUPP_R), (z0 + 21.0, SUPP_R - 1.2),
            (z0 + 24.0, SUPP_R - 1.2), (z0 + 25.0, SUPP_R), (z1 - 22.0, SUPP_R), (z1 - 21.0, SUPP_R - 1.2), (z1 - 18.0, SUPP_R - 1.2), (z1 - 17.0, SUPP_R),
            (z1 - 2.0, SUPP_R), (z1, SUPP_R - 2.0), (z1, 7.5), (z1 - 3.0, 5.6)]
    S.revolve(ch, 'supp', prof, (0, BORE_Y, 0), (0, 0, 1), SUPP, 'supp', g, nseg=40, density=1.0)
    S.disc(ch, 'supp.bore', (0, BORE_Y, z1 - 3.0), (0, 0, 1), 5.8, SUPP, 'cavity', g, density=.4)
    # crown: six short teeth round the front face
    for k in range(6):
        a = np.pi / 6 + k * np.pi / 3; c = np.array([np.cos(a), np.sin(a)]) * (SUPP_R - 5.0)
        S.pyramid(ch, 'crown.%d' % k, (c[0], BORE_Y + c[1], z1), (0, 0, 1), (np.cos(a), np.sin(a), 0), 6.0, 5.0, SUPP, 'supp', g, density=.8)


# ============================================================================================ magazine (mp9#1)
MAG_TOP = 16.0
MAG_BASE_T = 9.0
ROUND_Y, ROUND_R = 21.5, 5.0
BASE_OVER = (2.4, 3.2, 3.2)       # base plate overhang: x, rear, front (equal: the bounds stay centred on the home)


def _mag_frame(y):
    y = np.asarray(y, float); c = np.stack([np.zeros_like(y), y, mag_zc(y)], -1)
    t = _u((0.0, -1.0, -MAG_T)); n = _u((0.0, -MAG_T, 1.0))
    return c, np.broadcast_to(t, c.shape), np.broadcast_to(n, c.shape)


def mag_bottom_y():
    return 2 * D.MAG_HOME[1] - (ROUND_Y + ROUND_R) + MAG_BASE_T + .02


def magazine(ch):
    y_bot = mag_bottom_y()
    for _ in range(4):
        tmp = []; _magazine(tmp, y_bot)
        P = np.vstack([c.P for c in tmp]) * 1000; err = (P[:, 1].min() + P[:, 1].max()) / 2 - D.MAG_HOME[1]
        if abs(err) < .005: break
        y_bot -= 2 * err
    ch += tmp


def _magazine(ch, y_bot):
    g = 'mag'; y_hide = REC_BOT - 4.0

    def make(name, ya, yb, density, n, keys=None):
        def sec(V, T):
            y = ya + V * (yb - ya); c, t, nn = _mag_frame(y)
            a, b = S.superellipse(T, MAG_HW, MAG_HD, 4.5)
            band = .9 * np.clip((y_bot + 18.0 - y) / 2.0, 0, 1)
            a = a * (1 + band / MAG_HW); b = b * (1 + band / MAG_HD)     # scaled, not offset by sign(): sign(0) opens the loft's seam
            return c + a[..., None] * np.array([1.0, 0, 0]) + b[..., None] * nn
        vs = np.linspace(0, 1, n)
        if keys is not None: vs = np.unique(np.r_[vs, [(k - ya) / (yb - ya) for k in keys if ya > k > yb]])
        return S.loft(ch, name, sec, vs, MAG, 'mag', g, nu=44, density=density, cap0=(name == 'mag.top'), cap1=False, cap_material='follower')
    make('mag.top', MAG_TOP, y_hide, .15, 4)
    keys = [y_bot + 18.0 - d for d in (0, .5, 1.0, 1.5, 2.0)]
    make('mag.body', y_hide, y_bot, 1.0, 26, keys)
    c, t, n = _mag_frame(np.array(y_bot)); c = c + t * -1.0
    ox, orr, of = BASE_OVER
    base = F([(-MAG_HD - orr, -MAG_BASE_T), (MAG_HD + of, -MAG_BASE_T), (MAG_HD + of, 1.0), (-MAG_HD - orr, 1.0)], [3.5, 3.5, 2.4, 2.4])
    S.plate(ch, 'mag.base', c, n, -t, base, -MAG_HW - ox, MAG_HW + ox, MAG, 'red', g, b0=2.0, b1=2.0, density=1.4)
    zc = float(mag_zc(MAG_TOP))
    for sgn in (1, -1):
        x0, x1 = (4.5, 11.0) if sgn > 0 else (-11.0, -4.5)
        S.xplate(ch, 'mag.lip%+d' % sgn, F([(zc - 21.0, MAG_TOP - 2.0), (zc + 21.0, MAG_TOP - 2.0), (zc + 17.0, MAG_TOP + 7.0), (zc - 19.0, MAG_TOP + 7.0)], [1, 2, 1.5, 1]),
                 x0, x1, MAG, 'lips', g, b_left=.5, b_right=.5, density=.8)
    z0 = zc - 17.0
    S.revolve(ch, 'round.case', [(z0, 0), (z0, 4.5), (z0 + .9, ROUND_R), (z0 + 1.8, 4.6), (z0 + 2.4, ROUND_R), (z0 + 19.0, 4.9), (z0 + 19.4, 4.7)], (0, ROUND_Y, 0), (0, 0, 1),
              MAG, 'brass', g, nseg=18, density=1.0)
    S.revolve(ch, 'round.bullet', [(z0 + 19.4, 4.7), (z0 + 22.0, 4.6), (z0 + 26.0, 3.4), (z0 + 28.4, 1.6), (z0 + 29.0, 0)], (0, ROUND_Y, 0), (0, 0, 1), MAG, 'copper', g,
              nseg=18, density=1.0)


def slot_anchors(charts):
    """{slot: [model mm]}: the game holds and seats a loose skin magazine by its mesh bounds centre. The length sets the
    height centre (mag_bottom_y); one never-drawn point fixes any residue in depth and side."""
    P = np.vstack([c.P for c in charts if c.part == MAG]) * 1000; lo, hi = P.min(0), P.max(0); home = np.array(D.MAG_HOME)
    a = np.array(home, float)
    for i in (0, 2):
        if abs((lo[i] + hi[i]) / 2 - home[i]) < 1e-4: continue
        if (lo[i] + hi[i]) / 2 > home[i]: a[i] = 2 * home[i] - hi[i]; assert a[i] <= lo[i], ('anchor', i, a, lo, hi)
        else: a[i] = 2 * home[i] - lo[i]; assert a[i] >= hi[i], ('anchor', i, a, lo, hi)
    assert lo[1] <= a[1] <= hi[1]
    return {('mp9', 1): [tuple(a)]}


# ============================================================================================ bolt group (mp9#2)
BOLT_Z = (-2.0, 86.0)
BOLT_X = (-12.0, 17.0)
BOLT_Y = (29.0, 57.0)


def bolt_group(ch):
    g = 'bolt'; cx, cy, cz = D.CHARGING
    body = F([(BOLT_Z[0], BOLT_Y[0]), (BOLT_Z[1], BOLT_Y[0]), (BOLT_Z[1], BOLT_Y[1]), (BOLT_Z[0], BOLT_Y[1])], 2.5)
    # a plain carrier face in the port (grooves with ends in the window read as a letter beside the extractor)
    S.xplate(ch, 'bolt', body, BOLT_X[0], BOLT_X[1], BOLT, 'carrier', g, b_left=.8, b_right=1.0, density=.9)
    S.xplate(ch, 'extractor', F([(BOLT_Z[1] - 22.0, BORE_Y - 4.0), (BOLT_Z[1] + .2, BORE_Y - 4.0), (BOLT_Z[1] + .2, BORE_Y), (BOLT_Z[1] - 22.0, BORE_Y)], 1.0),
             BOLT_X[1] - .8, BOLT_X[1] + .4, BOLT, 'steel', g, b_left=.3, b_right=.4, density=1.0)
    # operating arm inside the left charging slot and the stem out to the knob; at full pull the arm (z -30..18) is inside
    S.xplate(ch, 'oparm', F([(60.0, 59.8), (cz + 8.0, 59.8), (cz + 8.0, 68.2), (60.0, 68.2)], 2.0), -RHW + 3.0, -RHW + 11.0, BOLT, 'steel_dark', g,
             b_left=.6, b_right=.6, density=.8)
    S.xplate(ch, 'knob.stem', S.rrect_loop(9.0, 8.0, 2.4, cz, cy), -34.0, -RHW + 6.0, BOLT, 'steel_dark', g, b_left=.6, b_right=.6, density=1.0)
    x0 = cx + 13.0
    S.revolve(ch, 'knob', [(0, 0), (0, 4.6), (1.6, 5.4), (4.0, 7.8), (6.5, 8.4), (19.5, 8.4), (23.0, 7.6), (25.4, 5.2), (26.0, 0)],
              (x0, cy, cz), (-1, 0, 0), BOLT, 'red', g, nseg=28, density=1.6)


# ============================================================================================ texel budget
def _n(*prefixes): return lambda c: c.name.startswith(prefixes)


DENSITY = [
    (_n('frame.c', 'well', 'mag.top', 'hinge.end'), .1),
    (_n('rec.h'), .35),
    (_n('rec.c'), 1.5), (_n('rec.rim', 'nose'), 1.15), (_n('skirt.c'), 1.0), (_n('skirt'), .6),
    (_n('rec'), 1.0),
    (_n('grip'), 1.1), (_n('fgrip'), 1.0), (_n('mag.body'), .9), (_n('mag.base'), 1.2), (_n('frame'), 1.0),
    (_n('bolt', 'oparm', 'extractor'), .7), (_n('buttpad'), .5), (_n('knob'), 1.5), (_n('rail'), .8),
    (_n('stockarm'), .8), (_n('butt'), .9), (_n('wire', 'barb'), .35), (_n('supp'), .8), (_n('crown'), .6), (_n('barrel'), .4),
]


# ============================================================================================ build
def build():
    ch = []
    receiver(ch); rails(ch); lower(ch); grip(ch); foregrip(ch); stock(ch); barbed_wire(ch); suppressor(ch); magazine(ch); bolt_group(ch)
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

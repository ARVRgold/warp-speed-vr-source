"""PX4 WITCHMOTH: an original compact hammer-fired pistol in the PX4 class for Warp Speed, built as clean separate
solids (millimetres, model space). Design: ~/ashfall/campaign/speed/weapons/px4/DESIGN.md. Datums: px4_datums.py.

Slots (the game's px4.json parts Body, Magazine, Slide):
  body   (px4#0)  frame (dust cover, rail, beavertail), trigger guard, grip with the magazine well, trigger, hammer,
                  slide stop, magazine release, takedown lever, pins; barrel with its chamber hood and crown, guide rod
                  (static: when the slide moves they show in front of it)
  mag    (px4#1)  the complete magazine (the game copies it into the offered and held magazine)
  slide  (px4#2)  slide with ejection port and rear serrations, rear and front sights, decocker levers: moves back
                  with BoltTravel (rack, up to 90 mm) and SlideTravel (35 mm kick per shot)
"""
import numpy as np
from scipy.interpolate import PchipInterpolator
from fine import kit
from . import shapes as S
from . import px4_datums as D

BODY, MAG, SLIDE = 'px4#0', 'px4#1', 'px4#2'
ART_OFFSET = {'px4': (0, 0, 0)}
EMPTY_SLOTS = []
GROUPS = ('body', 'mag', 'slide')

BORE_Y = D.BORE_Y
MUZZLE_Z = D.MUZZLE[2]


def F(pts, r, seg=1.2):
    return S.fillet_loop(np.asarray(pts, float), r, seg)


def _u(v): v = np.asarray(v, float); return v / np.linalg.norm(v)


def smoothstep(a, b, x):
    t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


# ============================================================================================ magazine axis
# straight, leaning back MAG_T (bottom toward the rear), through the game's magazine home: the source's own feed axis
# (0, -.9655, -.2605) = 15.1 degrees, so the offered magazine slides in on the line the game already uses
MAG_T = .2605 / .9655
MAG_COS = 1 / np.sqrt(1 + MAG_T ** 2)
MAG_HW, MAG_HD = 15.0, 23.5          # magazine body half width (x) and half depth (perpendicular to its axis)
MAG_DZ = MAG_HD / MAG_COS            # half depth of a horizontal slice (z)
WELL_C = 1.5


def mag_zc(y):
    return D.MAG_HOME[2] + MAG_T * (np.asarray(y, float) - D.MAG_HOME[1])


# ============================================================================================ slide (px4#2)
SL_Z = (28.0, 287.0)
SL_BOT, SL_TOP, SL_HW = 19.0, 72.0, 23.0
SL_B = 6.0
LEDGE_Y = 50.0                           # two tiers: the full-width lower slide to the ledge, a narrower upper tier above
UP_HW, UP_FRONT, UP_SHIFT = 20.6, 286.2, 1.5
SLOPE = ((31.0, 34.0), (66.0, 72.0))     # the sloped rear: from the rear face's top to the top flat
PORT = dict(z=(116.0, 160.0), y=(51.5, 65.0))
PORT_FLOOR_X = -6.0
REAR_SIGHT_Z = (64.0, 80.0)
FRONT_SIGHT_Z = (248.0, 262.0)
NOSE_CH = 4.0                            # the lower tier's nose: a chamfer under the muzzle end
NOTCH_HW = 2.5                           # rear notch half width (front post half width 2.3: light gaps both sides)
POST_HW = 2.3


def slope_y(z):
    (z0, y0), (z1, y1) = SLOPE; return y0 + (np.asarray(z, float) - z0) * (y1 - y0) / (z1 - z0)


def lower_outline():
    zl = float(slope_y_inv(LEDGE_Y))
    return F([(SL_Z[0], SL_BOT), (SL_Z[1] - NOSE_CH, SL_BOT), (SL_Z[1], SL_BOT + NOSE_CH), (SL_Z[1], LEDGE_Y), (zl, LEDGE_Y), SLOPE[0]], [0, 3.2, 3.2, 0, 0, 7.0])


def upper_outline():
    """The upper tier: its sloped rear 1.5 mm forward of the lower tier's (no shared faces), the top flat, a chamfered nose."""
    y0 = 40.0; z0 = float(slope_y_inv(y0)) + UP_SHIFT; zt = SLOPE[1][0] + UP_SHIFT
    return F([(z0, y0), (UP_FRONT, y0), (UP_FRONT, 64.0), (UP_FRONT - 6.0, SL_TOP), (zt, SL_TOP)], [0, 0, 0, 0, 16.0])


def slope_y_inv(y):
    (z0, y0), (z1, y1) = SLOPE; return z0 + (np.asarray(y, float) - y0) * (z1 - z0) / (y1 - y0)


def serration_loops():
    """Rear serrations on the lower tier: grooves parallel to the sloped rear."""
    (z0, y0), (z1, y1) = SLOPE; a = np.arctan2(y1 - y0, z1 - z0); loops = []
    ybot, ytop = 26.0, 45.5; L = (ytop - ybot) / np.sin(a)
    for k in range(7):
        zb = 34.0 + 4.6 * k        # where the groove's centre line meets y = ybot
        cz = zb + (ytop - ybot) / 2 / np.tan(a); cy = (ytop + ybot) / 2
        loops.append(S.slot_loop(L, 2.4, cz, cy, np.degrees(a), seg=.6))
    return loops


def slide(ch):
    g = 'slide'
    cy = lambda lo, hi: (lo + hi) / 2  # noqa: E731
    ser = [dict(loop=l, depth=1.6, b=.4, material='slide') for l in serration_loops()]
    S.xplate(ch, 'slide.lo', lower_outline(), -SL_HW, SL_HW, SLIDE, 'slide', g, b_left=2.5, b_right=2.5, ns=3, left=ser, right=ser, density=1.0)
    port = S.rrect_loop(PORT['z'][1] - PORT['z'][0], PORT['y'][1] - PORT['y'][0], 3.0, cx=cy(*PORT['z']), cy=cy(*PORT['y']))
    S.xplate(ch, 'slide.up', upper_outline(), -UP_HW, UP_HW, SLIDE, 'slide', g, b_left=SL_B, b_right=SL_B, ns=4,
             right=[dict(loop=port, depth=UP_HW - PORT_FLOOR_X, b=.9, material='slide_in', floor_material='cavity', density=.6)], density=1.0)
    # rear sight: a dovetailed base, two blades and the notch floor exactly on the game's rear sight line (y 83)
    z0, z1 = REAR_SIGHT_Z
    S.xplate(ch, 'rs.base', F([(z0 - 1.0, SL_TOP - 1.5), (z1 + 1.0, SL_TOP - 1.5), (z1 + 1.0, SL_TOP + 3.0), (z0 - 1.0, SL_TOP + 3.0)], [0, 0, 0, 0]),
             -11.0, 11.0, SLIDE, 'sight', g, b_left=1.0, b_right=1.0, kind='chamfer', density=1.2)
    blade = F([(z0, SL_TOP), (z1, SL_TOP), (z1, 84.0), (z1 - 4.0, 87.0), (z0 + 2.0, 87.0), (z0, 85.0)], [0, 0, 2.0, 1.5, 1.2, 1.2])
    for sgn, nm in ((1, 'r'), (-1, 'l')):
        x0, x1 = sorted((sgn * NOTCH_HW, sgn * 9.5))
        S.xplate(ch, 'rs.%s' % nm, blade, x0, x1, SLIDE, 'sight', g, b_left=.6, b_right=.6, density=1.3)
    S.xplate(ch, 'rs.notch', F([(z0, SL_TOP), (z1, SL_TOP), (z1, D.REAR_SIGHT[1]), (z0, D.REAR_SIGHT[1])], 0), -NOTCH_HW - .3, NOTCH_HW + .3, SLIDE, 'sight', g,
             b_left=.0, b_right=.0, density=1.0)
    # front sight: a ramped post whose top is exactly on the game's front sight line; base in a dovetail
    f0, f1 = FRONT_SIGHT_Z; ft = float(D.sight_y((f0 + f1) / 2))
    S.xplate(ch, 'fs.base', F([(f0 - 3.0, SL_TOP - 1.5), (f1 + 3.0, SL_TOP - 1.5), (f1 + 1.0, SL_TOP + 2.5), (f0 - 1.0, SL_TOP + 2.5)], 0), -6.0, 6.0, SLIDE, 'sight', g,
             b_left=.8, b_right=.8, kind='chamfer', density=1.2)
    S.xplate(ch, 'fs', F([(f0, SL_TOP), (f1, SL_TOP), (f1 - 4.0, ft), (f0 + 1.0, ft)], [0, 0, 1.2, .8]), -POST_HW, POST_HW, SLIDE, 'sight', g,
             b_left=.5, b_right=.5, density=1.6)
    # decocker levers on both rear flanks: a hub at the top and a paddle swept down and back
    lever = F([(81.0, 54.0), (81.0, 61.0), (75.0, 63.0), (60.5, 58.0), (58.5, 54.5), (62.0, 52.5)], [3.4, 3.4, 2.6, 2.0, 1.6, 2.2], seg=.8)
    for sgn, nm in ((1, 'r'), (-1, 'l')):
        x0, x1 = sorted((sgn * (UP_HW - 1.6), sgn * (UP_HW + 2.6)))
        S.xplate(ch, 'lever.%s' % nm, lever, x0, x1, SLIDE, 'oldbrass', g, b_left=.9, b_right=.9, density=1.4)


# ============================================================================================ frame, guard, controls
FR_HW = 20.5
FR_BOT = -14.0
FR_FRONT = 282.0
# the web under the beavertail, from its rounded tip down to where it meets the grip's backstrap (z, y): the grip's
# back curve (_BK) continues it below y -12, so the backstrap flows into the tail with no corner
TAIL_WEB = [(9.6, 2.5), (10.8, -1.2), (13.6, -4.6), (17.5, -7.6), (22.0, -10.3), (26.5, -12.6), (31.0, -14.0)]


def frame(ch):
    g = 'body'
    # the tail: a short beavertail whose underside is the web, one smooth curve with the grip's backstrap (TAIL_WEB)
    out = F([(40.0, FR_BOT), (FR_FRONT - 6.0, FR_BOT), (FR_FRONT, FR_BOT + 6.0), (FR_FRONT, SL_BOT), (22.0, SL_BOT), (13.0, 14.5), (9.5, 6.0)]
            + TAIL_WEB, [0, 0, 0, 0, 0, 6.0, 3.5] + [0] * len(TAIL_WEB))
    # a recessed panel on each side of the dust cover: breaks the frame slab
    panel = F([(224.0, -8.0), (272.0, -8.0), (275.0, -4.0), (275.0, 13.0), (232.0, 13.0), (219.0, 2.0)], [2.5, 2.5, 2.0, 2.5, 4.0, 3.0], seg=.8)
    pk = [dict(loop=panel, depth=1.0, b=.5, material='frame')]
    S.xplate(ch, 'frame', out, -FR_HW, FR_HW, BODY, 'frame', g, b_left=3.0, b_right=3.0, left=pk, right=pk, density=1.0)
    # accessory rail under the dust cover
    S.plate(ch, 'rail', (0, 0, 0), (0, 0, 1), (0, -1, 0), comb(232.0, 278.0, -FR_BOT - 1.0, -FR_BOT + 5.5), -10.5, 10.5, BODY, 'frame', g,
            b0=.8, b1=.8, kind='chamfer', density=.9)
    # trigger guard: squared front, rounded bottom; its rear runs into the grip's front strap
    gout = F([(140.0, FR_BOT + 4.0), (240.0, FR_BOT + 4.0), (240.0, -24.0), (233.0, -58.0), (216.0, -68.0), (156.0, -68.0), (141.0, -61.0)],
             [0, 0, 5.0, 12.0, 10.0, 12.0, 0])
    gin = F([(151.0, FR_BOT - 1.5), (226.0, FR_BOT - 1.5), (228.5, -26.0), (222.0, -51.0), (208.0, -58.0), (160.0, -58.0), (150.0, -50.0)],
            [3.0, 4.0, 6.0, 9.0, 8.0, 9.0, 6.0])
    S.xplate(ch, 'guard', gout, -8.0, 8.0, BODY, 'frame', g, b_left=2.6, b_right=2.6, through=[dict(loop=gin, b=2.0)], density=1.0)
    # trigger: a curved blade, pivoting in the frame above the opening
    trig = F([(178.0, FR_BOT + 1.0), (191.0, FR_BOT + 1.0), (197.0, -24.0), (199.0, -36.0), (196.0, -47.0), (191.0, -50.0), (189.0, -44.0), (190.5, -31.0),
              (187.0, -20.0), (180.5, -15.0)], [0, 0, 7.0, 7.0, 2.5, 1.8, 2.0, 7.0, 5.0, 2.0], seg=.8)
    S.xplate(ch, 'trigger', trig, -3.0, 3.0, BODY, 'oldbrass', g, b_left=1.0, b_right=1.0, density=1.6)
    # ring hammer behind the slide's sloped rear
    ham = F([(15.0, 6.0), (27.0, 6.0), (28.5, 24.0), (26.5, 35.0), (22.5, 42.0), (16.5, 45.0), (11.0, 41.5), (11.5, 30.0)], [0, 0, 6.0, 7.0, 4.0, 4.0, 3.5, 6.0])
    S.xplate(ch, 'hammer', ham, -3.6, 3.6, BODY, 'oldbrass', g, b_left=1.0, b_right=1.0, through=[dict(loop=S.circle_loop(3.0, 18.5, 36.5, seg=.6), b=.6)], density=1.5)
    # slide stop (left), its thumb pad toward the grip
    stop = F([(116.0, 6.0), (126.0, 4.0), (132.0, 10.0), (170.0, 11.0), (176.0, 14.0), (172.0, 17.5), (126.0, 17.5), (115.0, 13.0)],
             [2.0, 3.0, 4.0, 2.0, 2.5, 1.5, 3.0, 3.0], seg=.8)
    S.xplate(ch, 'stop', stop, -FR_HW - 2.6, -FR_HW + .8, BODY, 'steel_dark', g, b_left=.8, b_right=.4, density=1.2)
    # takedown lever (both sides) and pins
    td = F([(198.0, 2.0), (214.0, 2.0), (214.0, 12.0), (198.0, 12.0)], [4.0, 4.0, 4.0, 4.0])
    for sgn, nm in ((1, 'r'), (-1, 'l')):
        x0, x1 = sorted((sgn * (FR_HW - .8), sgn * (FR_HW + 1.8)))
        S.xplate(ch, 'takedown.%s' % nm, td, x0, x1, BODY, 'steel_dark', g, b_left=.6, b_right=.6, density=1.1)
        for k, (pz, py) in enumerate(((176.0, -5.5), (21.0, 12.0), (150.0, 6.0))):
            if sgn < 0 and k == 2: continue        # the slide stop's pin head is on the left lever
            S.revolve(ch, 'pin.%s%d' % (nm, k), [(-.6, 0), (-.6, 2.6), (.4, 2.6), (.8, 2.0), (.8, 0)], (sgn * FR_HW, py, pz), (sgn, 0, 0), BODY, 'steel_dark', g,
                      nseg=12, density=1.0)


def comb(z0, z1, base, top, pitch=10.0, slot=5.0, depth=3.0, end=4.0):
    """Rail comb outline in (z, h): a solid strip from h = base to top - depth with teeth to h = top."""
    teeth = []; z = z1 - end
    while z - (pitch - slot) >= z0 + end - 1e-6: teeth.append((z - (pitch - slot), z)); z -= pitch
    pts = [(z0, base), (z1, base), (z1, top - depth)]
    for a, b in teeth: pts += [(b, top - depth), (b, top), (a, top), (a, top - depth)]
    pts += [(z0, top - depth)]
    return S.fillet_loop(np.array(pts, float), .9, seg=.5)


# ============================================================================================ grip
GRIP_Y = (-12.0, -140.0)
_BK = PchipInterpolator([-140, -132, -120, -100, -83, -70, -60, -50, -42, -33, -24, -17, -12], [15.5, 16.0, 19.0, 25.0, 33.0, 39.5, 44.5, 47.0, 47.4, 45.3, 40.0, 34.2, 28.8])
_FR = PchipInterpolator([-140, -120, -100, -83, -68, -55, -12], [118.0, 121.5, 126.5, 131.5, 138.0, 145.0, 146.0])
_HW = PchipInterpolator([-140, -120, -80, -40, -24, -12], [25.0, 25.5, 25.5, 25.0, 23.0, 19.0])


def grip_back(y): return _BK(np.asarray(y, float))


def grip_front(y): return _FR(np.asarray(y, float))


def grip_halfw(y): return _HW(np.asarray(y, float))


def _grip_sec(y, T, roll=True):
    y1 = GRIP_Y[1]; zb, zf = grip_back(y), grip_front(y); zc = (zb + zf) / 2; hd = (zf - zb) / 2
    sh = 1.0
    if roll:
        e = np.clip((y - y1) / 4.0, 0, 1); sh = 1 - .08 * (1 - np.sqrt(1 - (1 - e) ** 2))
    a, b = S.superellipse(T, grip_halfw(y), hd, 3.0)
    return a * sh, zc + b * sh


def _well_loop(y, extra=WELL_C, r=6.0):
    return S.rrect_loop(2 * (MAG_HW + extra), 2 * (MAG_DZ + extra), r, cx=0.0, cy=float(mag_zc(y)), seg=1.2)


def grip(ch):
    """The raked grip: a beavertail web at the top (under the frame), the backstrap raked back to the heel, a straight
    front strap; the magazine well opens in its base."""
    y0, y1 = GRIP_Y

    def sec(V, T):
        y = y0 + V * (y1 - y0); a, z = _grip_sec(y, T)
        return np.stack([a, y + 0 * a, z], -1)
    vs = np.r_[np.linspace(0, .95, 26), np.linspace(.95, 1.0, 6)[1:]]
    S.loft(ch, 'grip', sec, vs, BODY, 'grip', 'body', nu=44, density=1.0, cap0=False, cap1=False)
    t = np.linspace(0, 1, 89)[:-1]; a, z = _grip_sec(y1, t); outer = np.stack([a, z], 1)
    ch.append(kit.planar('grip.base', (0, y1, 0), (1, 0, 0), (0, 0, 1), S.ccw(outer), BODY, 'frame', 'body', holes=[_well_loop(y1)], density=1.0))
    ys = np.linspace(y1, FR_BOT - 4.0, 8); m = len(_well_loop(0.0)); kk = np.arange(m + 1, dtype=float)

    def wf(U, V):
        y = np.interp(U, np.arange(len(ys), dtype=float), ys); P = np.zeros(U.shape + (3,))
        base = _well_loop(0.0); base = np.vstack([base, base[:1]])
        x = np.interp(V, kk, base[:, 0]); dz = np.interp(V, kk, base[:, 1]) - float(mag_zc(0.0))
        P[..., 0] = x; P[..., 1] = y; P[..., 2] = mag_zc(y) + dz; return P
    c = kit.surface('well', wf, np.arange(len(ys), dtype=float), kk, BODY, 'frame_in', 'body', flip=False, density=.3)
    ctr = np.stack([np.zeros(len(c.P)), c.P[:, 1] * 1000, mag_zc(c.P[:, 1] * 1000)], 1)
    if (c.N * (c.P * 1000 - ctr)).sum() > 0:
        c = kit.surface('well', wf, np.arange(len(ys), dtype=float), kk, BODY, 'frame_in', 'body', flip=True, density=.3)
    ch.append(c)
    # magazine release: a round button on the left behind the guard
    yb, zb_ = -36.0, 128.0; zc = (grip_back(yb) + grip_front(yb)) / 2; hd = (grip_front(yb) - grip_back(yb)) / 2
    xb = -float(grip_halfw(yb)) * (1 - abs((zb_ - zc) / hd) ** 3) ** (1 / 3) + .6
    S.revolve(ch, 'release', [(-.6, 0), (-.6, 5.0), (1.8, 5.0), (2.6, 4.2), (2.6, 0)], (xb, yb, zb_), (-1, 0, 0), BODY, 'steel_dark', 'body', nseg=18, density=1.2)


# ============================================================================================ barrel group (body)
HOOD = dict(x=11.0, y=(33.0, 59.0), z=(64.0, 170.0))
ROD_Y = 27.0


def barrel(ch):
    g = 'body'; zc = SL_Z[1]
    S.revolve(ch, 'barrel', [(HOOD['z'][1] - 4.0, 8.6), (zc + .6, 8.6), (zc + 1.6, 8.3), (MUZZLE_Z, 7.6), (MUZZLE_Z, 4.9), (MUZZLE_Z - 1.0, 4.4)], (0, BORE_Y, 0), (0, 0, 1),
              BODY, 'barrel', g, nseg=28, density=1.0)
    S.disc(ch, 'barrel.bore', (0, BORE_Y, MUZZLE_Z - 1.0), (0, 0, 1), 4.6, BODY, 'cavity', g, density=.4)
    hood = [(HOOD['x'], HOOD['y'][0]), (HOOD['x'], HOOD['y'][1]), (-HOOD['x'], HOOD['y'][1]), (-HOOD['x'], HOOD['y'][0])]
    S.zsolid(ch, 'hood', hood, [2.0, 3.0, 3.0, 2.0], HOOD['z'][0], HOOD['z'][1], BODY, 'barrel', g, b0=1.5, b1=1.5, density=1.0)
    S.revolve(ch, 'rod', [(176.0, 0), (176.0, 4.0), (zc - 2.0, 4.0), (zc - 2.0, 5.2), (zc + 1.2, 5.2), (zc + 1.6, 4.6), (zc + 1.6, 0)], (0, ROD_Y, 0), (0, 0, 1),
              BODY, 'steel_dark', g, nseg=18, density=.9)


# ============================================================================================ magazine (px4#1)
ROUND_R = 5.0
ROUND_Y0 = 12.4                 # first guess: the game holds the magazine by its bounds centre; magazine() solves it exactly
PLATE_TOP = GRIP_Y[1] - .6      # the brass base plate sits flat just under the grip base
PLATE_T = 9.4
PLATE_Z0, PLATE_LIP, PLATE_HW = 42.0, 6.0, 25.6


def plate_outline():
    """(z, x) outline: the grip base's front curve pushed 6 mm forward into a finger lip, straight sides, a square
    rounded rear at z 42 (the grip heel stays bare, as on the source)."""
    y = GRIP_Y[1]; zb, zf = float(grip_back(y)), float(grip_front(y)); zc = (zb + zf) / 2; hd = (zf - zb) / 2 + .8 + PLATE_LIP
    t = np.linspace(-.25, .25, 61); xs, zs = S.superellipse(t, hd, PLATE_HW, 3.0)     # t from -90 to +90 deg: the front half
    front = np.stack([zc + xs, zs], 1)                                                   # (z, x), x from -HW to +HW
    r = 4.5
    rear = [(PLATE_Z0 + r - r * np.sin(a), PLATE_HW - r + r * np.cos(a)) for a in np.linspace(0, np.pi / 2, 7)]
    rear += [(z, -x) for z, x in rear[::-1]]
    loop = np.vstack([front, np.array(rear)])
    return S.ccw(kit.dedupe(loop, 1e-4))


def _mag_sec(y, T, grow=0.0):
    """Horizontal magazine section at height y: a squarish superellipse centred on the feed axis."""
    a, b = S.superellipse(T, MAG_HW + grow, MAG_DZ + grow, 4.5)
    return a, mag_zc(y) + b


def magazine(ch):
    ry = ROUND_Y0
    for _ in range(8):
        tmp = []; _magazine(tmp, ry)
        P = np.vstack([c.P for c in tmp]) * 1000; err = (P[:, 1].min() + P[:, 1].max()) / 2 - D.MAG_HOME[1]
        if abs(err) < .002: break
        ry -= 2 * err
    ch += tmp


def _magazine(ch, round_y):
    g = 'mag'; y_hide = FR_BOT - 6.0; mag_top = round_y - 4.4; y_bot = PLATE_TOP - PLATE_T + 2.0   # the body ends inside the plate

    def make(name, ya, yb, density, n, keys=None, cap0=False):
        def sec(V, T):
            y = ya + V * (yb - ya); band = .8 * np.clip((PLATE_TOP + 14.0 - y) / 2.0, 0, 1)
            a, z = _mag_sec(y, T, band)
            return np.stack([a, y + 0 * a, z], -1)
        vs = np.linspace(0, 1, n)
        if keys is not None: vs = np.unique(np.r_[vs, [(k - ya) / (yb - ya) for k in keys if ya > k > yb]])
        return S.loft(ch, name, sec, vs, MAG, 'mag', g, nu=40, density=density, cap0=cap0, cap1=False, cap_material='follower')
    make('mag.top', mag_top, y_hide, .12, 4, cap0=True)
    keys = [PLATE_TOP + 14.0 - d for d in (0, .5, 1.0, 1.5, 2.0)]
    make('mag.body', y_hide, y_bot, 1.0, 20, keys)
    S.yplate(ch, 'mag.base', plate_outline(), PLATE_TOP - PLATE_T, PLATE_TOP, MAG, 'oldbrass', g, b_bottom=2.2, b_top=1.0, density=1.4)
    zc = float(mag_zc(mag_top))
    for sgn in (1, -1):
        x0, x1 = (4.0, 10.5) if sgn > 0 else (-10.5, -4.0)
        S.xplate(ch, 'mag.lip%+d' % sgn, F([(zc - 19.0, mag_top - 2.0), (zc + 19.0, mag_top - 2.0), (zc + 15.0, mag_top + 6.5), (zc - 17.0, mag_top + 6.5)], [1, 2, 1.5, 1]),
                 x0, x1, MAG, 'lips', g, b_left=.5, b_right=.5, density=.6)
    z0 = zc - 15.0
    S.revolve(ch, 'round.case', [(z0, 0), (z0, 4.4), (z0 + .8, ROUND_R), (z0 + 1.6, 4.5), (z0 + 2.2, ROUND_R), (z0 + 19.0, 4.9), (z0 + 19.4, 4.7)], (0, round_y, 0), (0, 0, 1),
              MAG, 'casing', g, nseg=18, density=.8)
    S.revolve(ch, 'round.bullet', [(z0 + 19.4, 4.7), (z0 + 22.0, 4.6), (z0 + 26.5, 3.3), (z0 + 28.6, 1.5), (z0 + 29.0, 0)], (0, round_y, 0), (0, 0, 1), MAG, 'bullet', g,
              nseg=18, density=.8)


def slot_anchors(charts):
    """{slot: [model mm]}: the game holds and seats a loose skin magazine by its mesh bounds centre. The height centre
    is solved in magazine() (the round's height); one never-drawn point fixes depth and side."""
    P = np.vstack([c.P for c in charts if c.part == MAG]) * 1000; lo, hi = P.min(0), P.max(0); home = np.array(D.MAG_HOME)
    a = np.array(home, float)
    for i in (0, 2):
        if abs((lo[i] + hi[i]) / 2 - home[i]) < 1e-4: continue
        if (lo[i] + hi[i]) / 2 > home[i]: a[i] = 2 * home[i] - hi[i]; assert a[i] <= lo[i], ('anchor', i, a, lo, hi)
        else: a[i] = 2 * home[i] - lo[i]; assert a[i] >= hi[i], ('anchor', i, a, lo, hi)
    assert lo[1] <= a[1] <= hi[1]
    return {('px4', 1): [tuple(a)]}


# ============================================================================================ texel budget
def _n(*prefixes): return lambda c: c.name.startswith(prefixes)


DENSITY = [
    (_n('well', 'mag.top', 'mag.lip', 'round', 'hood.end', 'rs.notch'), .15),
    (_n('slide.up.h'), .6), (_n('slide.lo.h'), 1.0),
    (_n('slide.up.c', 'slide.up.rim', 'slide.lo.c', 'slide.lo.rim'), 2.2), (_n('slide'), 1.2),
    (_n('fs', 'rs'), 1.6), (_n('lever'), 1.4),
    (_n('frame'), 1.0), (_n('guard'), 1.0), (_n('grip.base'), .6), (_n('grip'), .9),
    (_n('mag.body'), .9), (_n('mag.base'), 1.3), (_n('trigger', 'hammer'), 1.4),
    (_n('barrel', 'rod'), .8), (_n('hood'), .7), (_n('rail'), .7), (_n('stop', 'takedown', 'pin', 'release'), .9),
]


# ============================================================================================ build
def build():
    ch = []
    slide(ch); frame(ch); grip(ch); barrel(ch); magazine(ch)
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

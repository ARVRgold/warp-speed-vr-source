"""HEADSTONE (hand50): an original heavy .50 semi-auto hand cannon. Model millimetres (modelScales .55).

Slots: hand50#0 Body (wrought-iron frame, barrel, guard, hammer finial, controls), hand50#1 Body (slate grip panels),
hand50#2 Slide (the marble slab slide with its sights), hand50#3 Magazine (chunky magazine with a gate-cap base plate).
All authored in model space (ART_OFFSET 0), as the base art.
"""
import numpy as np
from scipy.interpolate import PchipInterpolator

from . import common as C, hand50_datums as D, shapes as S

FRAME, SLATE, SLIDE, MAG = SLOTS = ('hand50#0', 'hand50#1', 'hand50#2', 'hand50#3')
BODY = FRAME
ART_OFFSET = {'hand50': (0, 0, 0)}
EMPTY_SLOTS = []

# ---------------------------------------------------------------- stations
SLIDE_Z = (-12.0, 522.0)          # rear face .. front face
SLIDE_Y = (24.0, 112.0)
SLIDE_HW = 26.0
TOP_HW = 21.0
SHOULDER_Y = 102.0
FRONT_PLATE = 508.0               # the nose plate (with the barrel hole) runs 508..522
FRAME_TOP = 22.0
FRAME_HW = 22.0
DUST_FRONT = 516.0
BARREL_R = 15.0
PORT = dict(z=(104.0, 166.0), y=(64.0, 97.0))
PANEL = dict(z=(176.0, 501.0), y=(32.0, 99.0), r=7.0, depth=1.3)
SERR = dict(z0=6.0, pitch=8.6, n=9, y=(37.0, 96.0), w=4.2, slant=14.0, depth=1.6)
REAR_SIGHT_Z = (10.0, 36.0)
FRONT_SIGHT_Z = (486.0, 508.0)
NOTCH_HALF = 5.2
POST_HALF = 3.4
GRIP_BOTTOM = -212.0
MAG_TOP = 16.0                    # shell top (round 1 value, from the -236 bottom); fixed, the anchor keeps the centre
MAG_BOTTOM = -244.0              # drop-finial tip (round 2: plate 3.4 mm thicker, finial 1.4x)
PLATE = dict(z=(-63.0, 77.0), hw=28.0, y=(-227.0, -212.6), r=(16.0, 10.0))  # on the grip footprint z -60..74, x +-25, 3 mm flare
MAG_HW, MAG_HD = 16.5, 48.0
WELL_CLEARANCE = 2.0
MAG_SLOPE = D.MAG_SLOPE
HAMMER_BASE, HAMMER_TILT = (-15.0, 15.0), 13.0

DENSITY = (
    ('slide.f1', 1.9), ('slide.f5', 1.9), ('slide.f1.p', 1.9), ('slide.f5.p', 1.9), ('slide.f3', 1.3), ('slide.f', 1.0),
    ('scale.', 1.7), ('frame.core', 1.25), ('hammer', 1.3), ('guard', 1.0), ('mag.heel', 1.2), ('mag.finial', 1.4),
    ('barrel', .8), ('rod', .4), ('well.', .3), ('mag.shell', .8), ('slide.end0', .9), ('nose', 1.0),
)


def rounded(points, radii=3.0, seg=1.4):
    return S.fillet_loop(points, radii, seg=seg)


def mag_center(y):
    return D.MAG_HOME[2] + MAG_SLOPE * (np.asarray(y) - D.MAG_HOME[1])


def magazine_section(y, clearance=0.0):
    return S.rrect_loop(2 * (MAG_HW + clearance), 2 * (MAG_HD + clearance), 6.5 + clearance,
                        cx=D.MAG_HOME[0], cy=float(mag_center(y)), seg=1.5)


# ---------------------------------------------------------------- slide
SLIDE_POLY = [(-SLIDE_HW, SLIDE_Y[0]), (SLIDE_HW, SLIDE_Y[0]), (SLIDE_HW, SHOULDER_Y), (TOP_HW, SLIDE_Y[1]),
              (-TOP_HW, SLIDE_Y[1]), (-SLIDE_HW, SHOULDER_Y)]
SLIDE_RADII = [2.6, 2.6, 4.0, 4.0, 4.0, 4.0]


def _face_frame(i):
    """(A, unit edge direction) of zsolid face i of the slide section: face coords s = (p - A) . e."""
    cs = S._corners(S.ccw(np.asarray(SLIDE_POLY, float)), SLIDE_RADII)
    A = cs[i][1]; B = cs[(i + 1) % len(cs)][0]; e = (B - A) / np.linalg.norm(B - A); return A, e


def side_s(face, y):
    """Face-coordinate s of height y on the slide's right (1) or left (5) flat."""
    A, e = _face_frame(face); return (y - A[1]) / e[1]


def _zy_to_face(face, loop_zy):
    loop_zy = np.asarray(loop_zy, float); return np.stack([side_s(face, loop_zy[:, 1]), loop_zy[:, 0]], 1)


def panel_loop():
    z0, z1 = PANEL['z']; y0, y1 = PANEL['y']
    return S.rrect_loop(z1 - z0, y1 - y0, PANEL['r'], (z0 + z1) / 2, (y0 + y1) / 2, seg=1.2)


def serration_loops():
    out = []
    for i in range(SERR['n']):
        zc = SERR['z0'] + SERR['pitch'] * i + SERR['w'] / 2
        y0, y1 = SERR['y']; L = (y1 - y0) / np.cos(np.radians(SERR['slant']))
        loop = S.slot_loop(L, SERR['w'], zc, (y0 + y1) / 2, 90 - SERR['slant'], seg=1.0)   # leaning back toward the muzzle
        out.append(loop)
    return out


def port_loop():
    (z0, z1), (y0, y1) = PORT['z'], PORT['y']
    return rounded([(z0, y0 + 6), (z0 + 8, y0), (z1, y0), (z1, y1), (z0 + 6, y1), (z0, y1 - 6)], [2.5, 3, 3, 3, 3, 2.5])


def slide(charts):
    holes = {}
    for face in (1, 5):
        hl = [dict(loop=_zy_to_face(face, l), depth=SERR['depth'] + 2.4, b=.7, material='serration', density=.9) for l in serration_loops()]
        hl.append(dict(loop=_zy_to_face(face, panel_loop()), depth=PANEL['depth'], b=.9, material='marble', floor_material='panel', density=1.9))
        if face == 1:
            hl.append(dict(loop=_zy_to_face(face, port_loop()), depth=6.5, b=.8, material='port', floor_material='port', density=.8))
        holes[face] = hl
    S.zsolid(charts, 'slide', SLIDE_POLY, SLIDE_RADII, SLIDE_Z[0], FRONT_PLATE, SLIDE, 'marble', 'slide',
             face_holes=holes, b0=2.2, b1=0.0, cap1=False, face_material={0: 'marble_under'}, face_density={0: .35})
    nose = S.fillet_loop(SLIDE_POLY, SLIDE_RADII, seg=1.5)
    S.zplate(charts, 'nose', nose, FRONT_PLATE, SLIDE_Z[1], SLIDE, 'marble', 'slide', b_rear=0.0, b_front=2.0,
             through=[dict(loop=S.circle_loop(BARREL_R + 1.6, 0, D.BORE_Y, n=40), b=.8, material='bore')], cap0=False)
    sights(charts)


def sights(charts):
    a, b = REAR_SIGHT_Z; top = D.REAR_SIGHT[1]; floor = top - 6.0
    base = rounded([(-17, a), (17, a), (16, b - 6), (12, b + 4), (-12, b + 4), (-16, b - 6)], 4.0)
    S.yplate(charts, 'sight.base', base[:, ::-1], SLIDE_Y[1] - .6, floor - 2.0, SLIDE, 'iron', 'slide', b_bottom=.6, b_top=1.6)
    ear = rounded([(a + 1, floor - 4), (a + 1, top), (a + 7, top + .2), (b, floor - 1), (b + 2, floor - 4.5)], [1.6, 1.4, 2.2, 2.4, 1.6])
    for sign in (-1, 1):
        x0, x1 = sorted((sign * NOTCH_HALF, sign * 14.5))
        S.xplate(charts, 'sight.ear%+d' % sign, ear, x0, x1, SLIDE, 'iron', 'slide', b_left=.7, b_right=.7)
    a, b = FRONT_SIGHT_Z; top = float(D.sight_y(b - 8))
    shoe = S.rrect_loop(b - a + 8, 16, 3, (a + b) / 2, 0)
    S.yplate(charts, 'sight.shoe', shoe, SLIDE_Y[1] - .6, SLIDE_Y[1] + 3.0, SLIDE, 'iron', 'slide', b_bottom=.6, b_top=.9)
    post = rounded([(a, SLIDE_Y[1] + 2), (a + 2, top - 2.5), (a + 6, top), (b - 3, top), (b, SLIDE_Y[1] + 2.5)], [1.8, 1.3, 1.1, 1.6, 1.8])
    S.xplate(charts, 'sight.post', post, -POST_HALF, POST_HALF, SLIDE, 'iron', 'slide', b_left=.6, b_right=.6)


# ---------------------------------------------------------------- frame
FRAME_OUTLINE = [(-62, -8), (-48, 6), (-30, 15), (-18, FRAME_TOP), (DUST_FRONT - 6, FRAME_TOP), (DUST_FRONT, 14),
                 (DUST_FRONT, -14), (DUST_FRONT - 10, -24), (310, -24), (300, -16), (168, -14), (152, -30), (124, -48),
                 (40, -42), (14, -28), (-16, -20), (-46, -20)]
FRAME_RADII = [6, 5, 5, 2.0, 4, 3, 5, 6, 6, 5, 6, 7, 8, 8, 6, 6, 6]
GUARD = [(126, -70), (134, -30), (148, -16), (300, -16), (310, -26), (310, -84), (300, -94), (156, -94)]
GUARD_HOLE = [(149, -80), (151, -36), (161, -26), (290, -26), (298, -32), (298, -78), (290, -84), (166, -84)]
SCROLL_PANEL = dict(z=(318.0, 504.0), y=(-19.0, 17.0))       # the dust-cover flank the iron scrollwork covers


def frame(charts):
    S.xplate(charts, 'frame.core', rounded(FRAME_OUTLINE, FRAME_RADII), -FRAME_HW, FRAME_HW, FRAME, 'iron', 'body',
             b_left=2.2, b_right=2.2)
    S.xplate(charts, 'guard', rounded(GUARD, [8, 9, 7, 5, 6, 7, 8, 9]), -13.0, 13.0, FRAME, 'iron', 'body',
             b_left=2.6, b_right=2.6, through=[dict(loop=rounded(GUARD_HOLE, [6, 7, 6, 4, 4, 5, 5, 6]), b=1.8, material='iron')])
    trigger = rounded([(150, -16), (176, -16), (177, -28), (169, -38), (168, -50), (174, -63), (166, -66), (155, -57), (151, -40)],
                      [3, 3, 4, 4, 4, 2.2, 2.4, 4, 4])
    S.xplate(charts, 'trigger', trigger, -6.5, 6.5, FRAME, 'iron_bright', 'body', b_left=1.4, b_right=1.4)
    hammer(charts)
    # barrel (shows ahead of the slide when it travels), crowned at the muzzle datum; guide rod under it
    S.revolve(charts, 'barrel', [(120, 0), (120, BARREL_R), (D.MUZZLE[2] - 2.5, BARREL_R), (D.MUZZLE[2], BARREL_R - 2.2),
                                 (D.MUZZLE[2], 8.2), (D.MUZZLE[2] - 5, 7.0), (D.MUZZLE[2] - 5, 0)],
              (0, D.BORE_Y, 0), (0, 0, 1), FRAME, 'steel', 'body', nseg=36)
    S.revolve(charts, 'rod', [(300, 0), (300, 6.0), (DUST_FRONT + 3, 6.0), (DUST_FRONT + 4.5, 4.6), (DUST_FRONT + 4.5, 0)],
              (0, 37.0, 0), (0, 0, 1), FRAME, 'steel', 'body', nseg=16)
    # controls: slide release paddle (left), magazine button (left), takedown pin heads
    paddle = rounded([(104, 6), (112, 17), (196, 17), (206, 10), (198, 3), (120, 1)], 2.6)
    S.xplate(charts, 'control.paddle', paddle, -FRAME_HW - 4.5, -FRAME_HW + .5, FRAME, 'iron_bright', 'body', b_left=1.2, b_right=.6)
    S.revolve(charts, 'control.button', [(0, 7.2), (3.2, 7.2), (4.6, 5.8), (4.6, 0)], (-21.0, -36, 130), (-1, 0, 0), FRAME, 'iron_bright', 'body', nseg=20)
    for x, side in ((FRAME_HW - .3, 1), (-FRAME_HW + .3, -1)):
        S.revolve(charts, 'control.pin', [(0, 5.0), (1.2, 5.0), (2.2, 3.8), (2.2, 0)], (x, 2.0, 250), (side, 0, 0), FRAME, 'iron_bright', 'body', nseg=16)


def _hammer_xy(a, b):
    t = np.radians(HAMMER_TILT); ax = np.array([-np.sin(t), np.cos(t)]); nx = np.array([np.cos(t), np.sin(t)])
    return np.asarray(HAMMER_BASE) + a * ax + b * nx


def hammer_outline():
    """A cemetery-gate spear finial: square-ish shaft, a ring collar, a spear head with a pointed tip and two barbs."""
    half = [(0, 5.0), (20, 5.0), (21, 8.0), (26, 8.0), (27.5, 3.8), (31, 3.8), (36, 8.6), (41, 9.6), (47, 6.6), (56, 0.0)]
    right = [(a, b) for a, b in half]; left = [(a, -b) for a, b in half[:-1]][::-1]
    pts = np.array([_hammer_xy(a, b) for a, b in right + left])
    return pts


def hammer(charts):
    S.xplate(charts, 'hammer', rounded(hammer_outline(), [1.6, 1.0, 1.1, 1.1, 1.0, 1.0, 1.4, 2.0, 1.2, 1.1, 1.2, 2.0, 1.4, 1.0, 1.0, 1.1, 1.1, 1.0, 1.6],
                                       seg=.8), -6.2, 6.2, FRAME, 'iron_finial', 'body', b_left=.8, b_right=.8)
    c = _hammer_xy(23.5, 0)
    S.revolve(charts, 'hammer.ring', [(-8.6, 0), (-8.6, 4.4), (-7.6, 5.6), (7.6, 5.6), (8.6, 4.4), (8.6, 0)], (0, c[1], c[0]), (1, 0, 0),
              FRAME, 'iron_finial', 'body', nseg=20)


# ---------------------------------------------------------------- grip
_GRIP_Y = [GRIP_BOTTOM, -205, -182, -146, -104, -76, -54, -34, -19, -7, 8, 15]
_BACK = PchipInterpolator(_GRIP_Y, [-60, -61, -51, -39, -22, -13, -7, -12, -20, -29, -11, -8])
_FRONT = PchipInterpolator(_GRIP_Y, [74, 78, 85, 96, 110, 119, 131, 139, 143, 150, 153, 153])
_WIDTH = PchipInterpolator(_GRIP_Y, [25.0, 25.6, 25.8, 26.0, 26.2, 26.2, 25.8, 25.4, 24.4, 23.2, 20.0, 18.8])
GRIP_PANEL = [(-50, -192), (25, -10), (52, 4), (104, -4), (118, -18), (96, -78), (64, -200), (-32, -205)]
SCREWS = ((74, -24), (-14, -184))


def grip(charts):
    def section(v, t):
        y = GRIP_BOTTOM + v * (15 - GRIP_BOTTOM)
        back, front = _BACK(y), _FRONT(y)
        x, dz = S.superellipse(t, _WIDTH(y), (front - back) / 2, 4.8)
        return np.stack([x, y + np.zeros_like(x), (front + back) / 2 + dz], -1)

    S.loft(charts, 'grip.frame', section, np.linspace(0, 1, 25), FRAME, 'iron', 'body', nu=48, cap0=False, cap1=False)
    outline = section(np.zeros(48), np.arange(48) / 48)[:, [0, 2]]
    opening = magazine_section(GRIP_BOTTOM, WELL_CLEARANCE)
    charts.append(C.kit.planar('grip.heel', (0, GRIP_BOTTOM, 0), (1, 0, 0), (0, 0, 1), outline, FRAME, 'iron', 'body',
                               holes=[opening], density=1.0))
    loop = np.vstack([opening, opening[:1]]); keys = np.arange(len(loop), dtype=float)

    def well(y, u):
        x = np.interp(u, keys, loop[:, 0]); z = np.interp(u, keys, loop[:, 1]) + MAG_SLOPE * (y - GRIP_BOTTOM)
        return np.stack([x, y, z], -1)
    ys = np.array([GRIP_BOTTOM, -172, -101, -27, 14])
    chart = C.kit.surface('well.wall', well, ys, keys, FRAME, 'cavity', 'body', density=.3)
    mm = chart.P * 1000; delta = np.stack([mm[:, 0], np.zeros(len(mm)), mm[:, 2] - mag_center(mm[:, 1])], -1)
    if (chart.N * delta).sum() > 0:
        chart = C.kit.surface('well.wall', well, ys, keys, FRAME, 'cavity', 'body', flip=True, density=.3)
    charts.append(chart)
    panel = rounded(GRIP_PANEL, [8, 12, 12, 10, 10, 11, 10, 10])
    for sign in (-1, 1):
        x0, x1 = sorted((sign * 20.5, sign * 31.0))
        bevel = (3.6, 1.2) if sign < 0 else (1.2, 3.6)
        S.xplate(charts, 'scale.%+d' % sign, panel, x0, x1, SLATE, 'slate', 'slate', b_left=bevel[0], b_right=bevel[1], ns=4)
        for z, y in SCREWS:
            S.revolve(charts, 'grip.stud%+d' % sign, [(0, 5.4), (.9, 5.8), (1.8, 4.8), (2.0, 0)], (31.0 * sign, y, z), (sign, 0, 0),
                      FRAME, 'iron_bright', 'body', nseg=18, density=1.3)


# ---------------------------------------------------------------- magazine
def mag_extent():
    """Bounds of the magazine shell: the base plate is sized so the whole magazine's bounds centre is the home."""
    hi = float(mag_center(MAG_TOP) + MAG_HD)
    return 2 * D.MAG_HOME[2] - hi, hi


def magazine(charts):
    loop = magazine_section(0.0); loop = np.vstack([loop, loop[:1]]); keys = np.arange(len(loop), dtype=float)

    def shell(y, u):
        x = np.interp(u, keys, loop[:, 0]); z = np.interp(u, keys, loop[:, 1]) + MAG_SLOPE * y
        return np.stack([x, y, z], -1)
    ys = np.array([GRIP_BOTTOM + 1.0, -190, -150, -100, -50, -5, MAG_TOP])
    chart = C.kit.surface('mag.shell', shell, ys, keys, MAG, 'magsteel', 'mag')
    mm = chart.P * 1000; delta = np.stack([mm[:, 0], np.zeros(len(mm)), mm[:, 2] - mag_center(mm[:, 1])], -1)
    if (chart.N * delta).sum() < 0:
        chart = C.kit.surface('mag.shell', shell, ys, keys, MAG, 'magsteel', 'mag', flip=True)
    charts.append(chart)
    lid_c = np.array([mag_center(MAG_TOP), D.MAG_HOME[0]])
    top_loop = (magazine_section(MAG_TOP)[:, ::-1] - lid_c) * (.95, .96) + lid_c
    S.yplate(charts, 'mag.lid', top_loop, MAG_TOP - 3, MAG_TOP, MAG, 'magsteel', 'mag', b_bottom=.5, b_top=.75, cap0=False,
             top=[dict(loop=S.rrect_loop(56, 20, 7, mag_center(MAG_TOP) + 6, D.MAG_HOME[0]), depth=2.6, b=.9, material='brass',
                       floor_material='brass')])
    # heavy base plate on the grip footprint (round 2: was the full sloped-magazine length, a "ruler"): rounded front and
    # rear, chamfered under-edge, rubbed black iron
    (z0, z1), (yb, yt) = PLATE['z'], PLATE['y']; zc = (z0 + z1) / 2; rf, rr = PLATE['r']
    hw = PLATE['hw']; plate = rounded([(z1, -hw), (z1, hw), (z0, hw), (z0, -hw)], [rf, rf, rr, rr], seg=1.2)   # (z, x), CCW
    S.yplate(charts, 'mag.heel', plate, yb, yt, MAG, 'iron_plate', 'mag', b_bottom=3.4, b_top=1.6, ns=4)
    # under it a cemetery-gate drop finial: a collar, a turned bulb, a ring and a spear point (to MAG_BOTTOM)
    tip = yb + .4 - MAG_BOTTOM
    S.revolve(charts, 'mag.finial', [(-.8, 0), (-.8, 19.0), (1.6, 19.0), (2.8, 15.5), (4.0, 9.5), (6.8, 14.5), (9.6, 10.0),
                                     (10.8, 5.6), (11.8, 7.8), (12.9, 5.8), (tip, 0)],
              (0, yb + .4, zc), (0, -1, 0), MAG, 'iron_finial', 'mag', ref=(0, 0, 1), nseg=32, density=1.4)


def mag_anchor(charts):
    """One never-drawn point that puts the magazine's mesh bounds centre on the game's magazine home (the game holds and
    seats a loose skin magazine by its bounds centre; GUN-PROCEDURE 'A curved magazine moves the hold point'). The short
    plate and the longer finial leave the bounds low and behind the home; the point sits above-front of the lid."""
    P = np.vstack([c.P for c in charts if c.part == MAG]) * 1000; lo, hi = P.min(0), P.max(0); home = np.array(D.MAG_HOME)
    a = np.array([home[0], 2 * home[1] - lo[1], 2 * home[2] - lo[2]])
    assert a[1] >= hi[1] and a[2] >= hi[2], ('anchor would not set the bounds', a, lo, hi)
    return tuple(a)


def slot_anchors(charts):
    return {('hand50', 3): [mag_anchor(charts)]}


def build():
    charts = []
    slide(charts); frame(charts); grip(charts); magazine(charts)
    seen = {}
    for chart in charts:
        n = seen.get(chart.name, 0); seen[chart.name] = n + 1
        if n: chart.name += '~%d' % n
        for prefix, density in DENSITY:
            if chart.name.startswith(prefix): chart.density = density; break
    errors = C.kit.validate(charts)
    if errors: raise ValueError('\n'.join(errors))
    return charts

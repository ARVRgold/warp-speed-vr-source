"""SHATTERGLASS's original game mesh. Coordinates are in model millimetres."""

import numpy as np
from scipy.interpolate import PchipInterpolator

from . import common as C, m1911_datums as D, shapes as S

BODY, SLIDE, MAG = ('1911#0', '1911#1', '1911#2')
ART_OFFSET = {'1911': (0, 0, 0)}
EMPTY_SLOTS = []
GROUPS = ('body', 'slide', 'mag')
SLIDE_SPAN = (-5.0, 418.0)
SLIDE_FLOOR = 21.0
FRAME_TOP = 19.4
REAR_SIGHT_Z = (15.0, 43.0)
FRONT_SIGHT_Z = (365.0, 391.0)
NOTCH_HALF = 4.9
POST_HALF = 3.3
NOTCH_Y = 100.5
GRIP_BOTTOM = -208.5
MAG_BOTTOM = -218.0
MAG_TOP = 2 * D.MAG_HOME[1] - MAG_BOTTOM
MAG_HW, MAG_HD = 15.2, 44.0
WELL_CLEARANCE = 2.0
MAG_SLOPE = 0.369737454 / 0.929136274
GRIP_PANEL = [(-48, -188), (26, -9), (49, 4), (98, -4),
              (110, -16), (89, -76), (56, -197), (-30, -202)]
SCREWS = ((69, -22), (-16, -179))
SIDE_PANEL = [(160, 34), (175, 29), (370, 29), (397, 36),
              (392, 62), (368, 70), (177, 70), (163, 61)]
FRAME_INSET = [(252, -9), (267, -2), (369, -2), (384, 5),
               (374, -12), (357, -16), (268, -16)]

# Chart multipliers preserve extra texels on the engraved faces and wood.
DENSITY = (
    ('cheek.', 1.8), ('crown.', 1.45), ('scale.', 1.8), ('front.', 1.10),
    ('frame.core.c', 1.45), ('underlug.', 1.45),
    ('rear.', .70), ('well.', .30), ('mag.shell', .87), ('insert.', .58),
)


def rounded(points, radii=3.0):
    return S.fillet_loop(points, radii, seg=1.4)


def mag_center(y):
    return D.MAG_HOME[2] + MAG_SLOPE * (np.asarray(y) - D.MAG_HOME[1])


def magazine_section(y, clearance=0.0):
    return S.rrect_loop(2 * (MAG_HW + clearance), 2 * (MAG_HD + clearance),
                        6.0 + clearance, cx=D.MAG_HOME[0], cy=float(mag_center(y)), seg=1.5)


def slide(charts):
    # Broad flat cheek faces sit below a rolled crown. The side recess and
    # racking cuts are blind cosmetic pockets in the moving art.
    cheek = rounded([(-5, 25), (-2, 55), (16, 76), (400, 76),
                     (415, 67), (416, 31), (407, 21), (2, 21)],
                    [3.5, 3.6, 5.5, 7, 4.5, 4.5, 5, 2.6])
    rear_cuts = [
        dict(loop=S.slot_loop(34, 2.48, 22 + 5.8 * i, 48.5, 63, seg=1.2),
             depth=.74, b=.36, wall_material='serration', floor_material='serration', density=.73)
        for i in range(12)
    ]
    port = dict(loop=rounded([(101, 51), (114, 45), (145, 45),
                              (157, 55), (152, 68), (106, 68)], [2.6, 3.4, 3.4, 4, 4, 3]),
                b=.9, depth=3.8, wall_material='rubbing', floor_material='port', density=1.35)
    S.xplate(charts, 'cheek.left', cheek, -22.0, -16.2, SLIDE, 'ornament', 'slide',
             b_left=2.1, b_right=.7, left=rear_cuts, rim_material='crown')
    S.xplate(charts, 'cheek.right', cheek, 16.2, 22.0, SLIDE, 'ornament', 'slide',
             b_left=.7, b_right=2.1, right=[*rear_cuts, port], rim_material='crown')
    section = [(-21.4, 73.6), (21.4, 73.6), (16.2, 82.2), (8, 86.7),
               (-8, 86.7), (-16.2, 82.2)]
    S.zsolid(charts, 'crown', section, [3.4, 3.4, 3.7, 4.2, 4.2, 3.7],
             14, 413, SLIDE, 'crown', 'slide', b0=1.5, b1=1.6, ns=4)
    nose = rounded([(-19.5, 24), (19.5, 24), (20.0, 65),
                    (14, 79), (6, 84), (-6, 84), (-14, 79), (-20, 65)],
                   [4, 4, 4, 4, 4, 4, 4, 4])
    S.zplate(charts, 'front', nose, 403, SLIDE_SPAN[1], SLIDE, 'blued', 'slide',
             b_rear=1.0, b_front=2.0,
             through=[dict(loop=S.circle_loop(13.8, 0, D.MUZZLE[1], n=40), b=.7,
                           material='rubbing', density=.8)])
    rear = rounded([(-19, 25), (19, 25), (18.7, 61), (15, 76),
                    (-15, 76), (-18.7, 61)], [3.2, 3.2, 3.2, 4, 4, 3.2])
    S.zplate(charts, 'rear', rear, -3, 16, SLIDE, 'crown', 'slide',
             b_rear=2.0, b_front=1.0)
    sights(charts)


def sights(charts):
    a, b = REAR_SIGHT_Z
    floor = NOTCH_Y
    rear_base = rounded([(-16.5, a), (16.5, a), (15, b-6), (11, b+5),
                         (-11, b+5), (-15, b-6)], 4.0)
    # yplate surface axes are (z, x).
    S.yplate(charts, 'sight.base', rear_base[:, ::-1], 84.5, floor,
             SLIDE, 'sight', 'slide', b_bottom=1.0, b_top=2.4)
    ear = rounded([(a+1, floor-6), (a+1, floor+8.8), (a+8, floor+9.6),
                   (b, floor-1), (b+2, floor-5.5)], [1.8, 1.7, 2.4, 2.5, 1.7])
    for sign in (-1, 1):
        x0, x1 = sorted((sign * NOTCH_HALF, sign * 14.0))
        S.xplate(charts, f'sight.ear{sign}', ear, x0, x1, SLIDE, 'sight', 'slide',
                 b_left=.75, b_right=.75)
        S.disc(charts, f'sight.dot{sign}', (sign * 9.7, floor+4.5, a+0.92), (0, 0, -1),
               1.9, SLIDE, 'ivory', 'slide', n=16)
    a, b = FRONT_SIGHT_Z
    top = float(D.sight_y(b))
    shoe = S.rrect_loop(b-a+10, 17, 3, (a+b)/2, 0)
    S.yplate(charts, 'sight.shoe', shoe, 85.2, 90.0, SLIDE, 'sight', 'slide',
             b_bottom=.8, b_top=.9)
    post = rounded([(a, 87.5), (a+1, top-2.1), (a+4, top), (a+12, top),
                    (b, 88.5)], [1.9, 1.3, 1.1, 1.8, 2.1])
    S.xplate(charts, 'sight.post', post, -POST_HALF, POST_HALF,
             SLIDE, 'sight', 'slide', b_left=.65, b_right=.65)
    S.disc(charts, 'sight.frontDot', (0, top-6, a+.10), (0, 0, -1),
           1.65, SLIDE, 'ember', 'slide', n=16)


def frame(charts):
    outline = rounded([(-30, -3), (-12, 8), (-7, FRAME_TOP), (398, FRAME_TOP),
                       (407, 11), (399, -8), (375, -21), (263, -21),
                       (245, -11), (157, -12), (143, -28), (113, -43),
                       (37, -39), (13, -25), (-15, -17), (-29, -12)],
                      [5, 4.6, 2.0, 5, 5, 5, 8, 7, 4, 7, 6, 8, 8, 7, 5, 5])
    S.xplate(charts, 'frame.core', outline, -18.7, 18.7, BODY, 'blued', 'body',
             b_left=2.0, b_right=2.0)
    inset = rounded(FRAME_INSET, [3, 3, 3, 2, 3, 4, 3])
    for sign in (-1, 1):
        x0, x1 = sorted((17.5 * sign, 19.4 * sign))
        S.xplate(charts, f'underlug.{sign}', inset, x0, x1, BODY, 'gunmetal', 'body',
                 b_left=.65, b_right=.65)
    outline = rounded([(114, -66), (130, -27), (144, -11), (245, -5),
                       (251, -14), (240, -36), (235, -55), (218, -71),
                       (193, -75), (146, -75)], [7, 9, 7, 7, 5, 10, 11, 10, 9, 8])
    hole = rounded([(151, -58), (154, -33), (165, -22), (211, -20),
                    (232, -25), (227, -47), (215, -60), (189, -65), (164, -65)],
                   [8, 8, 8, 7, 8, 10, 8, 7, 7])
    S.xplate(charts, 'guard', outline, -12.7, 12.7, BODY, 'blued', 'body',
             b_left=2.6, b_right=2.6, through=[dict(loop=hole, b=1.6, material='gunmetal')])
    trigger = rounded([(150, -14), (175, -14), (176, -26), (166, -36), (165, -46),
                       (171, -58), (164, -61), (154, -53), (151, -38)],
                      [3, 3, 4, 4, 4, 2.2, 2.4, 4, 4])
    S.xplate(charts, 'trigger', trigger, -6.5, 6.5, BODY, 'bronze', 'body',
             b_left=1.4, b_right=1.4)
    tang = rounded([(-36, -4), (-32, 12), (-25, 18), (-16, 16),
                    (-9, 9), (-18, 0), (-27, -8)], 4.1)
    S.xplate(charts, 'hammer.shroud', tang, -7.5, 7.5, BODY, 'gunmetal', 'body',
             b_left=2.2, b_right=2.2)
    latch = rounded([(36, 8), (46, 15), (75, 14), (91, 10),
                     (86, 5), (51, 3), (40, 1)], 2.8)
    S.xplate(charts, 'thumb.latch', latch, -24.7, -17.8, BODY, 'bronze', 'body',
             b_left=1.2, b_right=.75)
    stop = rounded([(117, -9), (122, 2), (176, 9), (193, 7),
                    (196, 1), (174, -4), (128, -12)], 2.5)
    S.xplate(charts, 'thumb.stop', stop, -23.4, -17.9, BODY, 'gunmetal', 'body',
             b_left=1.2, b_right=.8)
    for x, y, z, radius, side in ((-17.9, -35, 125, 6.4, -1), (18.2, 0, 193, 4.0, 1)):
        S.revolve(charts, 'control', [(0, radius), (3, radius), (4.3, radius-1.25), (4.3, 0)],
                  (x, y, z), (side, 0, 0), BODY, 'gunmetal', 'body', nseg=20)


_GRIP_Y = [GRIP_BOTTOM, -202, -180, -145, -103, -75, -53, -34, -19, -7, 8, 15]
_BACK = PchipInterpolator(_GRIP_Y, [-58, -59, -50, -38, -21, -12, -6, -11, -19, -28, -10, -7])
_FRONT = PchipInterpolator(_GRIP_Y, [66, 70, 77, 88, 103, 112, 125, 133, 137, 144, 147, 147])
_WIDTH = PchipInterpolator(_GRIP_Y, [23.4, 24.0, 24.2, 24.5, 24.8, 24.8, 24.4, 24, 23, 22, 19, 17.8])


def grip(charts):
    def section(v, t):
        y = GRIP_BOTTOM + v * (15 - GRIP_BOTTOM)
        back, front = _BACK(y), _FRONT(y)
        x, dz = S.superellipse(t, _WIDTH(y), (front-back)/2, 4.8)
        return np.stack([x, y + np.zeros_like(x), (front+back)/2 + dz], -1)

    S.loft(charts, 'grip.frame', section, np.linspace(0, 1, 27), BODY, 'blued', 'body',
           nu=48, cap0=False, cap1=False)
    outline = section(np.zeros(48), np.arange(48)/48)[:, [0, 2]]
    opening = magazine_section(GRIP_BOTTOM, WELL_CLEARANCE)
    charts.append(C.kit.planar('grip.heel', (0, GRIP_BOTTOM, 0), (1, 0, 0), (0, 0, 1),
                               outline, BODY, 'gunmetal', 'body', holes=[opening], density=1.0))
    loop = np.vstack([opening, opening[:1]])
    keys = np.arange(len(loop), dtype=float)

    def well(y, u):
        x = np.interp(u, keys, loop[:, 0])
        z = np.interp(u, keys, loop[:, 1]) + MAG_SLOPE * (y - GRIP_BOTTOM)
        return np.stack([x, y, z], -1)

    chart = C.kit.surface('well.wall', well, np.array([GRIP_BOTTOM, -172, -101, -27, 14]),
                          keys, BODY, 'cavity', 'body', density=.36)
    mm = chart.P * 1000
    delta = np.stack([mm[:, 0], np.zeros(len(mm)), mm[:, 2] - mag_center(mm[:, 1])], -1)
    if (chart.N * delta).sum() > 0:
        chart = C.kit.surface('well.wall', well, np.array([GRIP_BOTTOM, -172, -101, -27, 14]),
                              keys, BODY, 'cavity', 'body', flip=True, density=.36)
    charts.append(chart)

    panel = rounded(GRIP_PANEL, [7, 12, 12, 10, 10, 11, 10, 10])
    for sign in (-1, 1):
        x0, x1 = sorted((sign * 20.0, sign * 29.2))
        bevel = (3.9, 1.2) if sign < 0 else (1.2, 3.9)
        S.xplate(charts, f'scale.{sign}', panel, x0, x1, BODY, 'wood', 'body',
                 b_left=bevel[0], b_right=bevel[1], ns=5, density=1.6)
        for z, y in SCREWS:
            S.revolve(charts, f'grip.stud{sign}', [(0, 5.1), (.82, 5.5), (1.65, 4.6), (1.8, 0)],
                      (29.0 * sign, y, z), (sign, 0, 0), BODY, 'stud', 'body', nseg=20, density=1.4)


def nose_insert(charts):
    # A capped, shallow display recess centered on the game's muzzle cue.
    origin = (0, D.MUZZLE[1], 0)
    S.revolve(charts, 'insert.outer', [(104, 0), (104, 11.1), (398, 11.1), (405, 12.25),
                                      (417.6, 12.25), (419.9, 11.4), (420, 8.55),
                                      (417.8, 7.35), (414, 7.35)],
              origin, (0, 0, 1), BODY, 'rubbing', 'body', nseg=44, density=.8)
    S.disc(charts, 'insert.back', (0, D.MUZZLE[1], 414), (0, 0, 1),
           7.45, BODY, 'cavity', 'body', n=44, density=.5)


def magazine(charts):
    loop = magazine_section(0.0)
    loop = np.vstack([loop, loop[:1]])
    keys = np.arange(len(loop), dtype=float)

    def shell(y, u):
        x = np.interp(u, keys, loop[:, 0])
        z = np.interp(u, keys, loop[:, 1]) + MAG_SLOPE * y
        return np.stack([x, y, z], -1)

    ys = np.array([-211, -190, -156, -108, -57, -13, MAG_TOP])
    chart = C.kit.surface('mag.shell', shell, ys, keys, MAG, 'magsteel', 'mag')
    mm = chart.P * 1000
    delta = np.stack([mm[:, 0], np.zeros(len(mm)), mm[:, 2]-mag_center(mm[:, 1])], -1)
    if (chart.N * delta).sum() < 0:
        chart = C.kit.surface('mag.shell', shell, ys, keys, MAG, 'magsteel', 'mag', flip=True)
    charts.append(chart)
    lid_center = np.array([mag_center(MAG_TOP), D.MAG_HOME[0]])
    top_loop = (magazine_section(MAG_TOP)[:, ::-1] - lid_center) * (.95, .96) + lid_center
    S.yplate(charts, 'mag.lid', top_loop, MAG_TOP-3, MAG_TOP, MAG, 'magsteel', 'mag',
             b_bottom=.5, b_top=.75, cap0=False,
             top=[dict(loop=S.rrect_loop(55, 18, 7, mag_center(MAG_TOP)+5, D.MAG_HOME[0]),
                       depth=2.4, b=.9, material='cavity', floor_material='gunmetal')])
    hi = float(mag_center(MAG_TOP) + MAG_HD)
    z0 = 2 * D.MAG_HOME[2] - hi
    z1 = 45.4
    base = S.rrect_loop(z1-z0, 42, 8.5, (z0+z1)/2, D.MAG_HOME[0])
    S.yplate(charts, 'mag.heel', base, MAG_BOTTOM, -209.35, MAG, 'bronze', 'mag',
             b_bottom=2.0, b_top=1.2, density=1.1)


def build():
    charts = []
    slide(charts)
    frame(charts)
    grip(charts)
    nose_insert(charts)
    magazine(charts)
    seen = {}
    for chart in charts:
        count = seen.get(chart.name, 0)
        seen[chart.name] = count + 1
        if count:
            chart.name += f'~{count}'
        for prefix, density in DENSITY:
            if chart.name.startswith(prefix):
                chart.density = density
                break
    errors = C.kit.validate(charts)
    if errors:
        raise ValueError('\n'.join(errors))
    return charts

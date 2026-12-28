"""Original exterior game mesh for LAMPREY, in the shipped RFB art frames (all slot offsets zero).

Model mm, +x right, +y up, +z toward the muzzle. World = model x 0.8.
"""

import numpy as np

from . import common as C, shapes as S, rfb_datums as D

BODY, MAG, BOLT = 'rfb#0', 'rfb#1', 'rfb#2'
ART_OFFSET = {('rfb', j): (0, 0, 0) for j in range(3)}
EMPTY_SLOTS = ()

SHELL_X = 26.
SHELL_TOP = 84.
SHELL_FRONT = 132.
COVER = (64., 87.)          # top cover y span over the shell, a stepped spine above the charging slot
COVER_X = 28.
HG = (126., 368.)          # handguard z span
HG_X = 31.
HG_BOTTOM, HG_TOP = -10., 85.
RAIL = (-40., 362.)
RAIL_TOP = 98.
NOTCH = (-281., -157., 12.)  # well notch z0, z1 and ceiling y
WELL = (-286.9, -150.9, -40., 14.)
WELL_X = 28.5
MAG_Z = D.MAG_HOME[2]
MAG_X0 = D.MAG_HOME[0]
MAG_TOP = 6.
MAG_BOTTOM = 2*D.MAG_HOME[1] - MAG_TOP
MAG_HALF = (14.5, 50.)       # body half width x, half length z
FLOOR_HALF = (16.5, 53.)
HOLE_HALF = (17.0, 52.5)
SLOT = (-10., 122., 47., 63.)  # charging slot z0, z1, y0, y1 on the right face
SLOT_DEPTH = 7.
KNOB = (50., 73.5, 9.5)        # x0, x1, radius
CARRIER = (84., 116.)


def fillet(points, radius, step=2.0):
    return S.fillet_loop(points, radius, seg=step)


def shell_outline():
    z0, z1, ceil = NOTCH
    pts = [(-470, -60), (-372, -67), (-322, -61), (-296, -37), (z0, -36), (z0, ceil), (z1, ceil),
           (z1, -36), (-134, -13), (-104, -8), (SHELL_FRONT, -8), (SHELL_FRONT, SHELL_TOP),
           (-436, SHELL_TOP), (-470, 72)]
    radii = [7, 40, 22, 9, 6, 0, 0, 6, 14, 12, 6, 6, 26, 7]
    return fillet(pts, radii)


def pin(charts, name, side, x, y, z, radius, material='steel', part=BODY):
    S.revolve(charts, name, [(-1.2, radius*1.03), (.5, radius), (1.5, radius*.74)],
              (side*x, y, z), (side, 0, 0), part, material, 'details', nseg=14, density=.8)
    S.disc(charts, name+'-face', (side*(x+1.5), y, z), (side, 0, 0), radius*.74, part, material, 'details', n=14,
           density=.8)


def shell(charts):
    z0, z1, y0, y1 = SLOT
    slot = S.rrect_loop(z1-z0, y1-y0, 6.0, cx=(z0+z1)/2, cy=(y0+y1)/2)
    S.xplate(charts, 'shell', shell_outline(), -SHELL_X, SHELL_X, BODY, 'metal', 'body',
             b_left=4.5, b_right=4.5, ns=4,
             right=[dict(loop=slot, depth=SLOT_DEPTH, b=1.0, wall_material='cavity', floor_material='cavity',
                         density=.5)])
    cover = fillet([(-462, COVER[0]), (HG[0], COVER[0]), (HG[0], COVER[1]), (-446, COVER[1]), (-462, 80)],
                   [4, 3.2, 3.2, 14, 4])
    S.xplate(charts, 'cover', cover, -COVER_X, COVER_X, BODY, 'metal', 'body', b_left=3.0, b_right=3.0, ns=4)
    pad = S.rrect_loop(2*(SHELL_X+1.5), 146, 11, cy=7.5)
    S.zplate(charts, 'butt-pad', pad, -484, -469, BODY, 'rubber', 'body', b_rear=3.6, b_front=1.2, ns=4)
    for side in (-1, 1):
        pin(charts, 'stock-pin', side, SHELL_X, 50, -460, 3.4)
        pin(charts, 'cover-pin', side, COVER_X, 76, -451, 3.0, 'bronze')
        pin(charts, 'well-pin', side, SHELL_X, 32, -138, 4.2, 'bronze')
        pin(charts, 'front-pin', side, SHELL_X, 10, 117, 3.8)


def handguard(charts):
    section = [(-25, HG_BOTTOM), (25, HG_BOTTOM), (HG_X, -1), (HG_X, 72), (25, HG_TOP),
               (-25, HG_TOP), (-HG_X, 72), (-HG_X, -1)]
    S.zsolid(charts, 'handguard', section, 4.5, HG[0], HG[1], BODY, 'metal', 'body', b0=2.0, b1=3.0,
             face_density={2: 1.0, 6: 1.0})
    for side in (-1, 1):
        pin(charts, 'guard-pin', side, HG_X, 78, 136, 3.2, 'bronze')
        pin(charts, 'nose-pin', side, HG_X, 8, 352, 3.6)


def rail(charts):
    z0, z1 = RAIL
    base = S.rrect_loop(z1-z0, 30, 5, cx=(z0+z1)/2)
    S.yplate(charts, 'rail-base', base, COVER[1]-1, 92.0, BODY, 'rail', 'body', b_bottom=.4, b_top=1.4)
    top = S.rrect_loop(z1-z0-6, 22, 4, cx=(z0+z1)/2)
    S.yplate(charts, 'rail-top', top, 91.0, RAIL_TOP, BODY, 'rail', 'body', b_bottom=.4, b_top=1.2)


def barrel(charts):
    axis, center = (0, 0, 1), (0, D.MUZZLE[1], 0)
    z = D.MUZZLE[2]
    S.revolve(charts, 'barrel', [(364, 0), (364, 15.5), (383, 15.5), (386, 10.2), (468, 10.2), (470, 13.8),
                                  (492, 13.8), (495, 10.2), (544, 10.2), (547, 13.2), (z-3, 13.2), (z, 11.2)],
              center, axis, BODY, 'barrel', 'body', nseg=32)
    S.disc(charts, 'crown-face', (0, D.MUZZLE[1], z), axis, 11.2, BODY, 'barrel', 'body', r_in=5.6, n=32)
    S.revolve(charts, 'crown-sink', [(z-14, 5.0), (z-.01, 5.6)], center, axis, BODY, 'cavity', 'body',
              nseg=24, inward=True, density=.4)
    S.disc(charts, 'crown-shadow', (0, D.MUZZLE[1], z-14), axis, 5.0, BODY, 'cavity', 'body', n=24, density=.4)


def lower(charts):
    grip = fillet([(-78, -150), (-30, -168), (-16, -152), (-4, -96), (16, -2), (-54, -2), (-58, -40),
                   (-70, -100)], [12, 10, 14, 30, 6, 6, 22, 30])
    S.xplate(charts, 'grip', grip, -17, 17, BODY, 'bone', 'body', b_left=4.2, b_right=4.2, ns=4)
    guard = fillet([(4, -2), (128, -2), (128, -14), (116, -58), (102, -71), (24, -73), (8, -62), (3, -30)],
                   [4, 4, 6, 12, 12, 12, 10, 6])
    opening = fillet([(20, -13), (112, -13), (104, -50), (94, -59), (32, -61), (21, -50)], [4, 5, 9, 9, 9, 6])
    S.xplate(charts, 'guard', guard, -11, 11, BODY, 'metal', 'body', b_left=2.6, b_right=2.6,
             through=[dict(loop=opening, b=1.6)])
    trigger = fillet([(30, -10), (42, -10), (42, -22), (49, -40), (47, -47), (40, -45), (33, -31), (30, -20)],
                     [2, 2, 4, 3, 2.2, 3, 5, 4])
    S.xplate(charts, 'trigger', trigger, -4.5, 4.5, BODY, 'steel', 'body', b_left=1.0, b_right=1.0)
    for side in (-1, 1):
        pin(charts, 'selector', side, SHELL_X, 14, -30, 5.2, 'bronze')
    z0, z1, y0, y1 = WELL
    outer = S.rrect_loop(z1-z0, 2*WELL_X, 9, cx=(z0+z1)/2)
    hole = S.rrect_loop(2*HOLE_HALF[1], 2*HOLE_HALF[0], 5, cx=MAG_Z, cy=MAG_X0)
    S.yplate(charts, 'well', outer, y0, y1, BODY, 'well', 'body', b_bottom=2.2, b_top=.6, ns=4,
             through=[dict(loop=hole, b=1.0, wall_material='cavity', density=.5)])
    catch = fillet([(-150, -34), (-138, -30), (-134, -20), (-146, -14)], 2.5)
    S.xplate(charts, 'catch', catch, -9, 9, BODY, 'bronze', 'details', b_left=.8, b_right=.8)


def magazine(charts):
    body = S.rrect_loop(2*MAG_HALF[1], 2*MAG_HALF[0], 4.5, cx=MAG_Z, cy=MAG_X0)
    S.yplate(charts, 'magazine', body, MAG_BOTTOM+5.5, MAG_TOP, MAG, 'magazine', 'mag',
             b_bottom=.5, b_top=1.6, ns=4)
    floor = S.rrect_loop(2*FLOOR_HALF[1], 2*FLOOR_HALF[0], 6, cx=MAG_Z, cy=MAG_X0)
    S.yplate(charts, 'floorplate', floor, MAG_BOTTOM, MAG_BOTTOM+6.5, MAG, 'bronze', 'mag',
             b_bottom=2.0, b_top=1.2, ns=4)


def bolt(charts):
    _, y, z = D.CHARGING
    carrier = S.rrect_loop(CARRIER[1]-CARRIER[0], 13, 3.5, cx=(CARRIER[0]+CARRIER[1])/2, cy=y)
    x_floor = SHELL_X - SLOT_DEPTH
    S.xplate(charts, 'carrier', carrier, x_floor+.4, x_floor+3.4, BOLT, 'steel', 'bolt', b_left=.6, b_right=.9)
    stem = S.rrect_loop(15, 9, 3.2, cx=z, cy=y)
    S.xplate(charts, 'stem', stem, x_floor+3., KNOB[0]+1, BOLT, 'steel', 'bolt', b_left=.6, b_right=.6)
    x0, x1, r = KNOB
    S.revolve(charts, 'knob', [(0, 5.6), (2.5, r*.86), (8, r), (17, r*.97), (x1-x0-1.5, r*.80), (x1-x0, r*.62)],
              (x0, y, z), (1, 0, 0), BOLT, 'knob', 'bolt', nseg=26)
    S.disc(charts, 'knob-face', (x1, y, z), (1, 0, 0), r*.62, BOLT, 'knob', 'bolt', n=26)


def slot_anchors(_charts):
    return {}


DENSITY = (
    ('shell.c', 1.30), ('cover.c', 1.15), ('handguard.f2', 1.35), ('handguard.f6', 1.35), ('well.rim', 1.25),
    ('magazine.rim', 1.15), ('grip.c', 1.05), ('shell.rim', 1.0), ('rail', .7), ('barrel', .75),
    ('butt-pad', .7), ('handguard.f0', .7), ('handguard.end', .6), ('handguard.bev', .7), ('', 1.0),
)


def build():
    charts = []
    for group in (shell, handguard, rail, barrel, lower, magazine, bolt):
        group(charts)
    for chart in charts:
        if chart.density >= .7:
            chart.density *= next(v for prefix, v in DENSITY if chart.name.startswith(prefix))
    errors = C.kit.validate(charts)
    if errors:
        raise ValueError(errors)
    return charts

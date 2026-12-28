"""Original exterior game mesh for RATKING, in the shipped TEC-9 art frames."""

import numpy as np

from . import common as C, shapes as S, tec9_datums as D

BODY, MAG, BOLT = 'tec9#0', 'tec9#1', 'tec9#2'
ART_OFFSET = {('tec9', j): (0, 0, 0) for j in range(3)}
EMPTY_SLOTS = ()
WELL_TOP, WELL_HEEL = 13., -68.
WELL_X, WELL_Z = 16.7, 30.7
MAG_Z = D.MAG_HOME[2]
MAG_BOTTOM, MAG_TOP = -255.752734, 2.809235
PORT = (152., 227.)
TRACK = (90., 204.)
CARRIER_X = 20.0
CARRIER_SPAN = (141.0, 218.0)

# Receiver and shroud are rounded eight-sided sections with rolled shoulders.
RECEIVER = [(-16, 9), (16, 9), (26, 21), (26, 77),
            (15, 86), (-15, 86), (-26, 77), (-26, 21)]
SHROUD = [(-14, 17), (14, 17), (25, 28), (25, 64),
          (15, 77), (-15, 77), (-25, 64), (-25, 28)]
DENSITY = (
    ('receiver.f2', 1.28), ('receiver.f6', 1.28), ('receiver.f4', 1.24),
    ('well.rim', 1.25), ('shroud.f', 1.14), ('wood', 1.06),
    ('magazine', .94), ('carrier', .68), ('', .95),
)


def fillet(points, radius, step=2.1):
    return S.fillet_loop(points, radius, seg=step)


def face_origin(poly, face, fillet_radius):
    corner = S._corners(np.asarray(poly, float), np.full(len(poly), fillet_radius))[face]
    return corner[1]


def receiver(charts):
    left_y = face_origin(RECEIVER, 6, 3.0)[1]
    right_y = face_origin(RECEIVER, 2, 3.0)[1]
    slot = S.rrect_loop(12.8, TRACK[1]-TRACK[0], 5.3, cx=left_y-D.CHARGING[1], cy=np.mean(TRACK))
    # The right-side opening is a shadowed detail above the lower scroll panel.
    port = S.rrect_loop(13.0, PORT[1]-PORT[0], 5.5, cx=64.0-right_y, cy=np.mean(PORT))
    S.polytube(charts, 'receiver', RECEIVER, 3., -12, 271, 3.0, BODY, 'receiver', 'black', 'body',
               face_holes={2: [port], 6: [slot]}, in_density=.38, end_bevel=1.35)
    cap = [(x*1.025, 45 + (y-45)*1.025) for x, y in RECEIVER]
    S.zsolid(charts, 'rear-cap', cap, 3.3, -27, -11.5, BODY, 'rear', 'body', b0=2, b1=1.1)
    collar = [(x*1.07, 45 + (y-45)*1.045) for x, y in RECEIVER]
    S.polytube(charts, 'collar', collar, 3.3, 253, 276, 4.0, BODY, 'black', 'black', 'body',
               in_density=.36, end_bevel=1.2)
    for side in (-1, 1):
        pin(charts, 'rear-plug', side, 25.15, 30, -17, 4.5, 'brass')
        pin(charts, 'trunnion-pin', side, 27, 34, 263, 4.1, 'steel')


def shroud(charts):
    holes = {2: [], 6: []}
    for k, (z, radius, y) in enumerate(((284, 4.9, 36), (305, 5.5, 37), (329, 5.5, 36),
                                        (353, 5.1, 35), (375, 4.6, 35), (390, 3.5, 37))):
        for face in holes:
            start_y = face_origin(SHROUD, face, 3.0)[1]
            side_sign = 1 if face == 2 else -1
            delta = 1.2 * (k % 2) if face == 6 else 0.
            holes[face].append(S.circle_loop(radius, side_sign*(y+delta-start_y), z, n=18))
    for face in (3, 5):
        holes[face] = [S.circle_loop(r, 6.5, z, n=16) for z, r in ((302, 4.2), (332, 4.8), (362, 4.2), (387, 3.3))]
    S.polytube(charts, 'shroud', SHROUD, 3.0, 271, 403, 2.8, BODY, 'shroud', 'black', 'body',
               face_holes=holes, in_density=.50, end_bevel=1.25)
    center = (0, 45, 0)
    axis = (0, 0, 1)
    S.revolve(charts, 'inner-shadow', [(260, 12.7), (397, 12.7)], center, axis, BODY, 'black', 'body',
              nseg=25, density=.35)
    S.revolve(charts, 'crown', [(394, 13.2), (400, 13.2), (402, 17.2), (406, 17.2),
                                (408, 15.1), (416, 15.1), (420, 12.1)], center, axis, BODY, 'steel', 'body', nseg=36)
    S.disc(charts, "shroud-end-ring", (0, 45, 399.2), axis, 21.4, BODY, "black", "body", r_in=13.2, n=36)
    S.disc(charts, 'crown-face', (0, 45, 420), axis, 12.1, BODY, 'steel', 'body', r_in=7.6, n=36)
    S.revolve(charts, 'crown-sink', [(411, 6.9), (419.99, 7.6)], center, axis, BODY, 'black', 'body',
              nseg=36, inward=True, density=.5)
    S.disc(charts, 'crown-shadow', (0, 45, 411), axis, 6.9, BODY, 'black', 'body', n=36, density=.5)


def pin(charts, name, side, x, y, z, radius, finish, part=BODY):
    origin = (side*x, y, z)
    normal = (side, 0, 0)
    S.revolve(charts, name, [(-1.0, radius*1.02), (.6, radius), (1.6, radius*.72)],
              origin, normal, part, finish, 'details', nseg=16, density=.85)
    S.disc(charts, name+'-face', (side*(x+1.6), y, z), normal, radius*.72,
           part, finish, 'details', n=16, density=.85)


def lower(charts):
    spine = fillet([(-18, 14), (174, 14), (175, -4), (158, -15), (110, -12), (81, -16),
                    (28, -11), (-10, -7)], 5)
    S.xplate(charts, 'lower-spine', spine, -24.0, 23.5, BODY, 'black', 'body', b_left=1.6, b_right=1.6)
    guard = fillet([(91, 4), (173, 7), (181, -43), (172, -55), (98, -57), (87, -47)], 9)
    opening = fillet([(101, -6), (163, -6), (169, -39), (163, -47), (104, -48), (97, -42)], 6)
    S.xplate(charts, 'guard', guard, -10.2, 10.2, BODY, 'black', 'body', through=[dict(loop=opening, b=1.0)],
             b_left=1.25, b_right=1.25)
    trigger = fillet([(118, 3), (130, 3), (128, -14), (135, -28), (146, -34),
                      (144, -40), (132, -37), (122, -30), (116, -19)], [3, 3, 5, 7, 2.6, 2.5, 3, 6, 7])
    S.xplate(charts, 'trigger', trigger, -5.8, 5.8, BODY, 'steel', 'body', b_left=.88, b_right=.88)

    inner = S.rrect_loop(2*WELL_Z, 2*WELL_X, 5.0, cx=MAG_Z)
    outer = S.rrect_loop(81, 54, 8, cx=MAG_Z)
    rim = S.rrect_loop(86, 58, 7.5, cx=MAG_Z)
    S.yplate(charts, 'well', outer, WELL_HEEL+7.4, WELL_TOP, BODY, 'well', 'body',
             through=[dict(loop=inner, b=.65, material='black', density=.52)], b_bottom=.82, b_top=1.55)
    S.yplate(charts, 'well-rim', rim, WELL_HEEL, WELL_HEEL+7.4, BODY, 'steel', 'body',
             through=[dict(loop=inner, b=.5, material='black', density=.52)], b_bottom=1.1, b_top=1.1)
    for side in (-1, 1):
        pin(charts, 'release', side, 20.5, -22, 168, 5.3, 'brass')
    paddle = fillet([(162, -10), (169, -13), (166, -34), (159, -37), (156, -32)], 3)
    S.xplate(charts, 'catch-paddle', paddle, -14, 14, BODY, 'brass', 'details', b_left=.9, b_right=.9)


def grip(charts):
    spine = fillet([(0, 3), (110, 1), (98, -29), (69, -113), (59, -153.2),
                    (-29, -147), (-19, -117), (11, -53), (20, -20)], 10)
    S.xplate(charts, 'grip-spine', spine, -18.4, 18.4, BODY, 'black', 'body', b_left=3.6, b_right=3.6)
    for side in (-1, 1):
        bite = [(-17, -110), (-10, -103), (-8, -95), (2, -73)] if side == 1 else [(-16, -104), (-9, -95), (1, -78)]
        wood = fillet([(24, -10), (98, -10), (91, -32), (66, -110), (54, -143),
                       (39, -147), (-20, -142), (-25, -136), *bite, (18, -43)], 6.0)
        xl, xr = sorted((17 * side, 23.0 * side))
        S.xplate(charts, 'wood-right' if side == 1 else 'wood-left', wood, xl, xr, BODY, 'wood', 'body',
                 b_left=2.0, b_right=2.0, density=1.10)
        pin(charts, 'grip-stud-upper', side, 23, -26, 65, 4.2, 'brass')
        pin(charts, 'grip-stud-lower', side, 23, -130, 18, 3.9, 'steel')


def sights(charts):
    rear = fillet([(-22, 77), (22, 77), (17, 113), (8, 113), (6, 105),
                   (-6, 105), (-8, 113), (-17, 113)], [4, 4, 3, 2, 1.4, 1.4, 2, 3])
    S.zplate(charts, 'rear-sight', rear, 9, 23, BODY, 'black', 'body', b_front=.65, b_rear=.65)
    front = fillet([(246, 81), (281, 79), (273, 93), (267, 109.4), (261, 109.4), (255, 95)], 2.2)
    S.xplate(charts, 'front-sight', front, -3.2, 3.2, BODY, 'steel', 'body', b_left=.44, b_right=.44)
    S.disc(charts, 'sight-inset', (0, 105.9, 259.52), (0, .38, -.925), 1.95, BODY, 'sight', 'details', n=20)


def magazine(charts):
    heights = [MAG_BOTTOM, -253.3, -246.3, -244.2, -238, -76, -63, -3, MAG_TOP]
    widths = [12.8, 14.65, 14.65, 13.6, 13.6, 13.6, 13.8, 13.8, 12.5]
    depths = [25.4, 29.2267, 29.2267, 27.2, 27.2, 27.2, 27.2, 27.2, 25.5]
    stations = np.arange(len(heights)) / (len(heights)-1)

    def section(t, angle):
        t, angle = np.broadcast_arrays(t, angle)
        # Put the atlas seam on the narrow edge, clear of the flank relief.
        x, z = S.superellipse(angle + .25, np.interp(t, stations, widths),
                              np.interp(t, stations, depths), n=8.)
        return np.stack((D.MAG_HOME[0]+x, np.interp(t, stations, heights), MAG_Z+z), -1)

    S.loft(charts, 'magazine', section, stations, MAG, 'magazine', 'mag', nu=40, density=.94)


def bolt(charts):
    z0, z1 = CARRIER_SPAN
    core = fillet([(z0, 47), (z1-10, 47), (z1, 57), (z1, 73), (z0, 73)], 4.5)
    S.xplate(charts, 'carrier', core, -CARRIER_X, CARRIER_X, BOLT, 'steel', 'bolt', b_left=1.3, b_right=1.3)
    _, y, z = D.CHARGING
    mount = S.rrect_loop(13.8, 10.1, 4.5, cx=z, cy=y)
    S.xplate(charts, 'bolt-shuttle', mount, -29.3, -19.2, BOLT, 'steel', 'bolt', b_left=.85, b_right=.85)
    S.revolve(charts, 'bolt-knob', [(26, 4.7), (29.3, 6.6), (34.9, 7.6), (38.4, 7.2), (40.0, 5.4)],
              (0, y, z), (-1, 0, 0), BOLT, 'brass', 'bolt', nseg=24)
    S.disc(charts, 'bolt-knob-face', (-40.0, y, z), (-1, 0, 0), 5.4, BOLT, 'brass', 'bolt', n=24)


def build():
    charts = []
    for group in (receiver, shroud, lower, grip, sights, magazine, bolt):
        group(charts)
    for chart in charts:
        if chart.density >= .8:
            chart.density *= next(value for prefix, value in DENSITY if chart.name.startswith(prefix))
    errors = C.kit.validate(charts)
    if errors:
        raise ValueError(errors)
    return charts

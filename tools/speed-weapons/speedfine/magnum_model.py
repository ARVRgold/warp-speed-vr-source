"""GALLOWS: an original long-barrel, full-lug, seven-shot swing-out revolver in Warp Speed's magnum art frames.

Body art `magnum#0` carries the frame and everything fixed; `magnum-cylinder#0` carries the drum, crane arm, journal
and ejector rod, which the game turns 89 degrees about the crane line (0, -7.5) when the cylinder opens. The source
LiveRound and Primer parts (cylinder slots 2-3, 5-16) are kept by leaving them out of the skinbin; the source
recesses, flutes and rims (slots 1, 4, 17) are emptied because the new drum supplies its own.
"""

import numpy as np

from . import common as C, shapes as S, magnum_datums as D

BODY, DRUM = 'magnum#0', 'magnum-cylinder#0'
ART_OFFSET = {'magnum': (0, 0, 0), 'magnum-cylinder': (0, 0, 0)}
EMPTY_SLOTS = ('magnum-cylinder#1', 'magnum-cylinder#4', 'magnum-cylinder#17')

AY = D.AXIS_Y
CY = D.CRANE[1]
SHIELD_Z = 76.6            # recoil shield face, just behind the kept round heads (z 76.7)
DRUM_Z0, DRUM_Z1 = 81.3, 137.0
DRUM_R = 28.5
CHAMBER_HOLE = 4.9
FLUTE_DEPTH = 4.0
FLUTE_Z = (92.0, 127.0)
WINDOW = (74.0, 141.5, 13.0, 75.5)   # z0, z1, y0, y1 (the rear wall hides behind the shield boss)
BARREL_Z = (150.0, 391.6)
MUZZLE_Z = D.MUZZLE[2]
ROPE_BANDS = ((88.5, 94.5), (124.5, 130.5))   # drum rope bands (z ranges)

# Frame side outline (z, y); grip frame and timber; panel arch.
FRAME = [(0, 8), (6, 28), (11, 46), (16, 62), (23, 72), (33, 79), (164, 79), (164, 30), (160, 6), (153, -3),
         (140, -4), (58, -4), (44, -8), (26, -6), (8, 0)]
GRIP_FRAME = [(-33, -84), (-27, -92), (12, -93), (19, -85), (26, -66), (34, -44), (43, -24), (54, -8),
              (40, 6), (8, 30), (-2, 10), (-12, -16), (-24, -50)]
WOOD = [(-29, -82), (-23, -89), (9, -90), (16, -84), (23, -65), (31, -44), (38, -28), (44, -16),
        (38, -10), (24, -8), (8, -1), (-1, 7), (-9, -14), (-20, -46)]
PANEL = [(18, 2), (62, 2), (62, 50), (58, 60), (50, 68), (40, 73), (30, 68), (22, 60), (18, 50)]
PANEL_X = 15.0
MEDALLION = (6.0, -32.0, 8.5, 11.0)    # z, y, semi-axes

DENSITY = (
    ('panel', 2.7), ('barrel', 1.9), ('lug', 1.1), ('medallion', 2.6),
    ('drum.outer', 1.55), ('rib', 1.6), ('strap', 1.45), ('wood', 1.25), ('hammer', 1.2),
    ('frame', 1.05), ('grip-frame', .9),
    ('guard', 1.0), ('trigger', 1.0), ('shield', 1.0), ('drum.face', .95), ('', .9),
)


def fillet(points, radius, seg=1.6):
    return S.fillet_loop(points, radius, seg=seg)


def face_start(poly, radii, face):
    corners = S._corners(np.asarray(poly, float), np.broadcast_to(np.asarray(radii, float), (len(poly),)))
    a = corners[face][1]
    b = corners[(face + 1) % len(poly)][0]
    return a, b


def pin(charts, name, side, x, y, z, radius, finish, part=BODY, density=.9):
    origin = (side * x, y, z)
    normal = (side, 0, 0)
    S.revolve(charts, name, [(-1.0, radius * 1.03), (.5, radius), (1.4, radius * .74)],
              origin, normal, part, finish, 'details', nseg=16, density=density)
    S.disc(charts, name + '-face', (side * (x + 1.4), y, z), normal, radius * .74, part, finish, 'details',
           n=16, density=density)


# ----------------------------------------------------------------------------------------------------- body
def frame(charts):
    window = fillet([(WINDOW[0], WINDOW[2]), (WINDOW[1], WINDOW[2]), (WINDOW[1], WINDOW[3]), (WINDOW[0], WINDOW[3])], 3.5)
    S.xplate(charts, 'frame', fillet(FRAME, [3, 6, 6, 6, 5, 4, 2, 3, 6, 4, 2, 6, 8, 8, 6]), -15, 15, BODY, 'frame', 'body',
             b_left=1.8, b_right=1.8, through=[dict(loop=window, b=.8, material='wall', density=.45)])
    S.xplate(charts, 'grip-frame', fillet(GRIP_FRAME, [6, 4, 4, 8, 8, 8, 8, 6, 8, 10, 10, 10, 10]), -12.5, 12.5,
             BODY, 'frame', 'body', b_left=3.6, b_right=3.6)
    # Recoil shield boss behind the drum: round where the round heads sit.
    shield = fillet([(-24, 28), (-17, 13), (-9, 9.5), (9, 9.5), (17, 13), (24, 28), (25.2, 52), (21, 69),
                     (12, 77), (-12, 77), (-21, 69), (-25.2, 52)], [6, 6, 4, 4, 6, 6, 8, 8, 5, 5, 8, 8])
    S.zplate(charts, 'shield', shield, 61.0, SHIELD_Z, BODY, 'frame', 'body', b_rear=3.2, b_front=.7)
    # Top strap over the window, stepped narrower than the frame.
    strap = fillet([(26, 72), (34, 86), (42, 88), (164, 88), (166, 82), (164, 75)], [3, 4, 3, 2.5, 2.5, 2.5])
    S.xplate(charts, 'strap', strap, -11, 11, BODY, 'strap', 'body', b_left=1.5, b_right=1.5)
    for side in (-1, 1):
        sx = sorted((side * (PANEL_X - .2), side * (PANEL_X + 1.1)))
        S.xplate(charts, 'panel-' + ('right' if side > 0 else 'left'), fillet(PANEL, [3, 3, 3, 4, 4, 2, 4, 4, 3]),
                 sx[0], sx[1], BODY, 'panel', 'body', b_left=.45, b_right=.45)
        pin(charts, 'screw-front', side, 15.0, 6.0, 69.0, 3.2, 'steel')
        pin(charts, 'screw-strap', side, 15.0, 74.0, 152.0, 2.6, 'steel')
    # Crane knuckle on the swing line and a left-side crane latch.
    S.revolve(charts, 'knuckle', [(142.0, 5.4), (142.6, 6.3), (151.2, 6.3), (152.0, 5.4)], (0, CY, 0), (0, 0, 1),
              BODY, 'steel', 'details', nseg=24, density=.8)
    S.disc(charts, 'knuckle-front', (0, CY, 152.0), (0, 0, 1), 5.4, BODY, 'steel', 'details', n=24, density=.8)
    latch = fillet([(145, 3), (157, 3), (158, 11), (146, 13)], 2.2)
    S.xplate(charts, 'latch', latch, -17.6, -14.6, BODY, 'steel', 'details', b_left=.9, b_right=.3)


def barrel(charts):
    """Round barrel on the bore line over a full ejector lug whose belly rises toward the muzzle, with a solid rib."""
    c = (0, D.MUZZLE[1], 0)
    S.revolve(charts, 'barrel', [(BARREL_Z[0], 12.8), (BARREL_Z[0] + 8, 12.6), (378.5, 11.7), (379.6, 12.5),
                                 (390.6, 12.5), (MUZZLE_Z, 11.4)], c, (0, 0, 1), BODY, 'barrel', 'body', nseg=48)
    lug = fillet([(146, 31), (178, 31), (384, 45.5), (390.4, 50), (390.4, 60), (146, 60)], [2.5, 30, 6, 3, 2.5, 2.5])
    S.xplate(charts, 'lug', lug, -10.2, 10.2, BODY, 'lug', 'body', b_left=1.7, b_right=1.7)
    rib = fillet([(150, 74), (388.5, 74), (391.2, 77), (391.2, 84.4), (388, 85.6), (155, 85.6), (150, 84)],
                 [1, 1, 1.2, 1.2, 1, 1, 1])
    S.xplate(charts, 'rib', rib, -4.2, 4.2, BODY, 'rib', 'body', b_left=.8, b_right=.8)
    front = fillet([(351, 83), (372, 83), (372, 98.5), (369, 101.4), (362, 101.4)], [1, 1, 1, 1, 3])
    S.xplate(charts, 'front-sight', front, -1.9, 1.9, BODY, 'steel', 'details', b_left=.45, b_right=.45)
    # Crown and bore on the muzzle datum.
    S.disc(charts, 'crown-face', (0, D.MUZZLE[1], MUZZLE_Z), (0, 0, 1), 11.4, BODY, 'steel', 'details', r_in=4.7, n=40)
    S.revolve(charts, 'bore', [(MUZZLE_Z - 9, 4.7), (MUZZLE_Z, 4.7)], c, (0, 0, 1), BODY, 'bore', 'details',
              nseg=24, inward=True, density=.3)
    S.disc(charts, 'bore-floor', (0, D.MUZZLE[1], MUZZLE_Z - 9), (0, 0, 1), 4.7, BODY, 'bore', 'details', n=24,
           density=.3)


def lockwork(charts):
    hammer = fillet([(12, 56), (28, 56), (33, 70), (30, 80), (20, 88), (8, 95), (-2, 97.5), (-5, 94), (4, 86), (12, 76)],
                    [1, 3, 4, 5, 6, 4, 2, 2, 4, 4])
    S.xplate(charts, 'hammer', hammer, -4.2, 4.2, BODY, 'hammer', 'body', b_left=.9, b_right=.9)
    trigger = fillet([(100, -1), (108, -1), (109, -11), (114, -22), (116.5, -27.5), (112, -28.5), (105, -18), (101, -9)],
                     [1, 1, 5, 6, 1.6, 2, 5, 3])
    S.xplate(charts, 'trigger', trigger, -3.2, 3.2, BODY, 'steel', 'body', b_left=.8, b_right=.8)
    guard = fillet([(56, -3), (62, -28), (74, -42), (96, -48), (118, -44), (132, -30), (140, -3)], [2, 10, 12, 14, 12, 10, 2])
    opening = fillet([(66, -6), (71, -26), (82, -36), (98, -40), (114, -36), (124, -24), (128, -6)], [2, 8, 10, 12, 10, 8, 2])
    S.xplate(charts, 'guard', guard, -4.6, 4.6, BODY, 'frame', 'body', through=[dict(loop=opening, b=.9)],
             b_left=1.3, b_right=1.3)
    rear = [(-6.5, 84), (6.5, 84), (6.5, 97), (5.2, 99), (1.7, 99), (1.7, 94.5), (-1.7, 94.5), (-1.7, 99),
            (-5.2, 99), (-6.5, 97)]
    S.zplate(charts, 'rear-sight', fillet(rear, [0, 0, 1, 1, .8, .5, .5, .8, 1, 1], seg=.8), 22, 34, BODY, 'steel',
             'details', b_rear=.5, b_front=.5)


def grip(charts):
    for side in (-1, 1):
        xl, xr = sorted((10.5 * side, 18.5 * side))
        name = 'wood-right' if side > 0 else 'wood-left'
        S.xplate(charts, name, fillet(WOOD, [5, 5, 6, 8, 10, 10, 8, 4, 4, 6, 6, 6, 10, 10]), xl, xr, BODY, 'wood', 'body',
                 b_left=3.0 if side < 0 else .6, b_right=3.0 if side > 0 else .6)
        z, y, a, b = MEDALLION
        t = np.linspace(0, 2 * np.pi, 56, endpoint=False)
        oval = np.stack((z + a * np.cos(t), y + b * np.sin(t)), -1)
        ml, mr = sorted((17.9 * side, 18.85 * side))
        S.xplate(charts, 'medallion-' + ('right' if side > 0 else 'left'), oval, ml, mr, BODY, 'inlay', 'body',
                 b_left=.35, b_right=.35)
        pin(charts, 'grip-screw', side, 18.3, -64.0, -2.0, 2.4, 'steel')


# ----------------------------------------------------------------------------------------------------- cylinder
def drum(charts):
    rows = np.array([DRUM_Z0, 82.0, 82.7, 83.6, 84.6, 87.0, 88.5, 91.5, 94.5, 97.0, 100.5, 105, 110, 115, 119.5,
                     122.5, 124.5, 127.5, 130.5, 133.0, 134.2, 135.4, 136.3, DRUM_Z1])
    zs = [DRUM_Z0, 82.0, 83.3, 85.0, 133.0, 134.8, 136.2, DRUM_Z1]
    rs = [26.4, 27.6, 28.3, DRUM_R, DRUM_R, 28.0, 27.2, 26.3]

    def radius(u, a):
        r = np.interp(u, zs, rs)
        end = np.clip((u - FLUTE_Z[0]) / 6.5, 0, 1) * np.clip((FLUTE_Z[1] - u) / 6.5, 0, 1)
        end = end * end * (3 - 2 * end)
        scallop = np.maximum(0, -np.cos(7 * a)) ** 1.6
        return r - FLUTE_DEPTH * end * scallop

    def form(u, a):
        r = radius(u, a)
        return np.stack((np.cos(a) * r, AY + np.sin(a) * r, u), -1)

    # Seams sit in the bottoms of two flutes (odd multiples of pi/7), never on a land or the side centreline.
    angles = np.pi / 7 + np.linspace(0, 2 * np.pi, 7 * 18 + 1)
    for half in range(2):
        a = angles[:55] if half == 0 else angles[54:]
        c = C.kit.surface('drum.outer%d' % half, form, rows, a, DRUM, 'drum', 'drum', flip=False, density=1.0)
        radial = c.P * 1000 * [1, 1, 0] - [0, AY, 0]
        if (c.N * radial).sum() < 0:
            c = C.kit.surface('drum.outer%d' % half, form, rows, a, DRUM, 'drum', 'drum', flip=True, density=1.0)
        charts.append(c)
    holes = [S.circle_loop(CHAMBER_HOLE, x, y - AY, n=20) for x, y in D.CHAMBERS]
    rim = np.array([(np.cos(t) * 26.3, np.sin(t) * 26.3) for t in np.linspace(0, 2 * np.pi, 112, endpoint=False)])
    # Front face looks along +z: plane axes x, y. Rear face looks along -z: plane axes y, x.
    charts.append(C.kit.planar('drum.face-front', (0, AY, DRUM_Z1), (1, 0, 0), (0, 1, 0), rim, DRUM, 'drumface', 'drum',
                               holes=holes, density=1.0))
    rear_rim = np.array([(np.cos(t) * 26.4, np.sin(t) * 26.4) for t in np.linspace(0, 2 * np.pi, 112, endpoint=False)])
    charts.append(C.kit.planar('drum.face-rear', (0, AY, DRUM_Z0), (0, 1, 0), (1, 0, 0), rear_rim, DRUM, 'drumface', 'drum',
                               holes=[h[:, ::-1] for h in holes], density=1.0))
    for k, (x, y) in enumerate(D.CHAMBERS):
        for end, (z0, z1, nz) in (('rear', (DRUM_Z0, DRUM_Z0 + 8, -1)), ('front', (DRUM_Z1 - 8, DRUM_Z1, 1))):
            S.revolve(charts, 'chamber-%s%d' % (end, k), [(z0, CHAMBER_HOLE), (z1, CHAMBER_HOLE)], (x, y, 0), (0, 0, 1),
                      DRUM, 'bore', 'drum', nseg=14, inward=True, density=.22)
            floor = z1 if nz < 0 else z0
            S.disc(charts, 'chamber-%s%d-floor' % (end, k), (x, y, floor), (0, 0, -nz), CHAMBER_HOLE, DRUM, 'bore', 'drum',
                   n=14, density=.22)
    # Crane arm, journal on the crane line, ejector rod on the drum axis.
    arm = S.rrect_loop(13.0, AY - CY + 13.0, 6.0, cx=0, cy=(AY + CY) / 2)
    S.zplate(charts, 'crane-arm', arm, 137.3, 141.4, DRUM, 'crane', 'drum', b_rear=.5, b_front=.6, density=.7)
    S.revolve(charts, 'journal', [(137.2, 6.0), (142.0, 6.0)], (0, CY, 0), (0, 0, 1), DRUM, 'crane', 'drum', nseg=20,
              density=.6)
    S.revolve(charts, 'ejector-rod', [(141.0, 3.0), (176.0, 3.0), (176.6, 4.4), (185.4, 4.4), (186.2, 3.6)],
              (0, AY, 0), (0, 0, 1), DRUM, 'rod', 'drum', nseg=16, density=.55)
    S.disc(charts, 'ejector-head', (0, AY, 186.2), (0, 0, 1), 3.6, DRUM, 'rod', 'drum', n=16, density=.55)


def swatch(charts):
    """A hidden brass disc inside the lower frame bar: previews draw the kept source rounds with its texel."""
    S.disc(charts, 'swatch-brass', (0, 4.0, 108.0), (0, 1, 0), 2.5, BODY, 'swatch', 'details', n=12, density=.8)


def build():
    charts = []
    for group in (frame, barrel, lockwork, grip, drum, swatch):
        group(charts)
    for chart in charts:
        if chart.density >= .8:
            chart.density *= next(value for prefix, value in DENSITY if chart.name.startswith(prefix))
    errors = C.kit.validate(charts)
    if errors:
        raise ValueError(errors)
    return charts

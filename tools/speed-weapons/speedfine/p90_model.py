"""SPORE's three-slot bullpup art. All authored dimensions are model mm."""

import numpy as np
from . import common as C
from . import p90_datums as D
from . import shapes as S

BODY, MAG, BOLT = ('p90#0', 'p90#1', 'p90#2')
ART_OFFSET = {'p90': (0., 0., 0.)}
EMPTY_SLOTS = []
GROUPS = ('body', 'mag', 'bolt')

FLOOR_Y = 30.35
MAG_HALF_Y = 23.71438779
MAG_Z = (-320.64920664, 121.54531228)
MAG_Y = (D.MAG_HOME[1] - MAG_HALF_Y, D.MAG_HOME[1] + MAG_HALF_Y)
SLOT_Z = (-6., 116.)
SLOT_Y = (55.5, 72.5)
SHUTTLE_X = (-66., -34.)
STOP_Z = 123.
WING_Y = 178.86817455

CHEEK_POINTS = [(-468., -69.), (-439., -91.), (-323., -94.), (-252., -80.),
                (-223., -56.), (-241., -20.), (-298., 11.), (-432., 10.), (-472., -12.)]
CHEEK_RADII = [11., 13., 35., 18., 13., 14., 24., 16., 12.]
ESCUTCHEON_POINTS = [(-48., 113.), (-26., 101.), (107., 101.), (147., 112.),
                      (140., 130.), (-24., 130.)]
ESCUTCHEON_RADII = [5., 6., 13., 9., 5., 9.]


def rounded(points, radii, step=2.4):
    return S.fillet_loop(points, radii, seg=step)


def fixings(charts, x, locations, prefix, r=4.3):
    for side in (-1, 1):
        for i, (z, y) in enumerate(locations):
            profile = [(-.7, 0), (-.7, r), (.23, r), (.8, r-.7), (.95, .7), (.95, 0)]
            S.revolve(charts, f'{prefix}.{side}.{i}', profile, (side*x, y, z), (side, 0, 0),
                      BODY, 'pin', 'body', nseg=12)


def frame(charts):
    outline = rounded(
        [(-488, -85), (-477, -100), (-332, -105), (-232, -129), (-203, -137),
         (-151, -136), (-103, -120), (-61, -101), (-26, -95), (0, -108), (15, -119),
         (49, -120), (86, -110), (109, -88), (126, -55), (155, -50), (177, -49),
         (187, -31), (187, 24), (159, FLOOR_Y), (-460, FLOOR_Y), (-488, 16)],
        [13, 13, 27, 22, 18, 24, 22, 19, 20, 12, 12, 19, 19, 18, 17, 18, 11, 13, 10, 13, 14, 16],
    )
    rear_window = rounded([(-228, -28), (-199, 4), (-155, 13), (-114, 6), (-93, -15),
                           (-91, -32), (-117, -57), (-169, -82), (-213, -79), (-234, -60)],
                          [24, 21, 18, 19, 16, 16, 19, 23, 21, 18])
    fore_window = rounded([(-46, -34), (-31, -11), (-8, 3), (39, 4), (70, -7),
                          (83, -28), (81, -51), (65, -73), (37, -82), (13, -72), (-9, -62), (-36, -55)],
                         [16, 17, 20, 21, 19, 17, 14, 17, 16, 15, 14, 13])
    palm = rounded([(-81,-38),(-71,-31),(-57,-36),(-54,-54),(-62,-75),
                    (-76,-90),(-87,-90),(-92,-82),(-90,-61)],
                   [4, 4, 4, 6, 7, 6, 4, 5, 6])
    thumb_recess = dict(loop=palm, depth=1.6, b=1.2, floor_material='grip', wall_material='polymer')
    S.xplate(charts, 'frame', outline, -29.5, 29.5, BODY, 'polymer', 'body',
             b_left=7.2, b_right=7.2, rim_material='polymer', ns=4,
             left=[thumb_recess], right=[thumb_recess],
             through=[dict(loop=rear_window, b=5.1, wall_material='grip'),
                      dict(loop=fore_window, b=4.6, wall_material='grip')])
    trigger = rounded([(-62, 1), (-46, 3), (-28, -13), (-17, -30), (-18, -43), (-27, -46),
                       (-31, -37), (-32, -26), (-45, -11)], [3, 4, 6, 5, 4, 4, 3, 5, 5])
    S.xplate(charts, 'trigger', trigger, -6.2, 6.2, BODY, 'steel', 'body', b_left=1.25, b_right=1.25)
    # Ribbed contact scales on the removable cheek of the support bow.
    grip = rounded([(51, -106), (79, -99), (101, -79), (112, -49), (109, -30),
                    (93, -48), (86, -72), (66, -92)], [5, 8, 9, 9, 6, 8, 8, 5])
    for sign in (-1, 1):
        xx = sorted((sign*25., sign*33.))
        S.xplate(charts, f'support.{sign}', grip, *xx, BODY, 'grip', 'body', b_left=1.6, b_right=1.6)
    fixings(charts, 29.5, ((-71, -21), (-68, -76), (132, -33)), 'fastener')
    # Concave belly hatch below the rear of the feed cassette.
    hatch = rounded([(-319,-80),(-280,-91),(-247,-91),(-235,-83),(-255,-70),(-309,-67)],
                    [3, 7, 6, 4, 7, 4])
    S.yplate(charts, 'belly.hatch', S.rrect_loop(74, 42, 8, -310, 0), -110., -102.,
             BODY, 'darksteel', 'body', b_bottom=1.8, b_top=.6, density=.65)
    for side in (-1,1):
        xx = sorted((side*28.5, side*31.))
        S.xplate(charts, f'belly.seam.{side}', hatch, *xx, BODY, 'polymer', 'body',
                 b_left=.9, b_right=.9)


def cheek_outline():
    outline = rounded(CHEEK_POINTS, CHEEK_RADII)
    centre = outline.mean(0)
    return centre + .88*(outline - centre)


def bridge_badge_outline():
    return rounded(ESCUTCHEON_POINTS, ESCUTCHEON_RADII)


def stock(charts):
    # A through grip hole stays in the inner frame. The cheek stops aft of the hole.
    outer = rounded([(-491,-83),(-473,-102),(-343,-107),(-250,-99),(-224,-88),(-207,-68),
                     (-222,-40),(-241,-12),(-275,17),(-296,27),(-465,27),(-489,14)],
                    [10, 14, 22, 16, 13, 10, 13, 16, 14, 10, 14, 10])
    pocket = dict(loop=cheek_outline(), depth=2.0, b=.85, floor=False, wall_material='darksteel')
    for side in (-1,1):
        inner_x, outer_x = side*26., side*42.
        xx = sorted((inner_x, outer_x))
        S.xplate(charts, f'stock.{side}', outer, *xx, BODY, 'stock', 'body',
                 b_left=5 if side < 0 else 2.5, b_right=5 if side > 0 else 2.5,
                 left=[pocket] if side<0 else [], right=[pocket] if side>0 else [], ns=4)
        xx = sorted((side*39.6, side*41.2))
        panel = S.xplate(charts, f'cheek.panel.{side}', cheek_outline(), *xx, BODY, 'portrait', 'body',
                         b_left=.55, b_right=.55, rim_material='brass', density=1.2)
        panel[0 if side>0 else 1].material = 'stock'
        panel[0 if side>0 else 1].density = .42
    for name, z0, z1, hw, hh, b, material in [
        ('heel.spacer', -494., -475., 42., 62.7, 1.7, 'darksteel'),
        ('heel.pad', -507., -491., 43., 64., 3.5, 'rubber'),
    ]:
        S.zplate(charts, name, S.rrect_loop(2*hw, 2*hh, 13., 0., -35.), z0, z1,
                 BODY, material, 'body', b_rear=b, b_front=b, ns=4)
    fixings(charts, 42., ((-471,-78),(-275,-88)), 'stock.pin', 3.6)


def receiver(charts):
    # Lowered magazine floor and two narrow lips. The broad rear of the cassette remains fully exposed.
    for side in (-1,1):
        lip = rounded([(-324,24),(-313,38),(-188,39),(-174,36),(-30,35),(3,40),(122,38),
                       (137,28)], [3,6,5,3,4,5,4,4])
        xx = sorted((side*36.5, side*42.))
        S.xplate(charts, f'bed.lip.{side}', lip, *xx, BODY, 'darksteel', 'body', b_left=.9, b_right=.9)
        # Leave the rail open through the wall so the small mirrorable stem can slide in it.
        rail = rounded([(-21,25),(-18,69),(-10,81),(110,88),(127,82),(137,67),(140,34),(124,25)],
                       [6, 7, 7, 12, 9, 7, 9, 8])
        channel = S.rrect_loop(np.ptp(SLOT_Z),np.ptp(SLOT_Y),4.5,np.mean(SLOT_Z),np.mean(SLOT_Y))
        xx = sorted((side*35.5, side*41.8))
        S.xplate(charts, f'charge.guide.{side}', rail, *xx, BODY, 'steel', 'body',
                 b_left=2.1, b_right=2.1, through=[dict(loop=channel,b=.8,wall_material='cavity')])
        # Sheet metal pylon has an integral foot and angled shoulder. It leaves the cassette sides visible.
        stanchion = rounded([(-66, 23),(-51, 63),(-42, 103),(-47, 128),(-20, 137),
                             (-6, 118),(-18, 86),(-22, 56),(-18, 28)], [7,12,10,9,9,7,9,13,8])
        xx = sorted((side*40.4, side*47.))
        S.xplate(charts, f'saddle.rear.{side}', stanchion, *xx, BODY, 'darksteel', 'body', b_left=2., b_right=2.)
        nose = rounded([(124,25),(128,80),(129,113),(146,136),(162,129),(174,111),
                        (174,46),(185,24),(163,15),(143,14)], [5,6,9,10,9,8,12,6,8,6])
        xx = sorted((side*29., side*42.5))
        recess = dict(loop=rounded([(136,56),(136,96),(144,108),(155,108),(164,93),(164,56),(157,47),(143,47)],
                                   [5,6,6,6,7,6,5,5]), b=.95, depth=1.65, floor_material="saddlepanel")
        S.xplate(charts, f'saddle.front.{side}', nose, *xx, BODY, 'darksteel', 'body', b_left=2.7, b_right=2.7,
                 left=[recess] if side<0 else [], right=[recess] if side>0 else [])
        xx = sorted((side*9.8, side*12.8))
        panel = S.xplate(charts, f'bridge.panel.{side}', bridge_badge_outline(), *xx,
                         BODY, 'etch', 'body', b_left=.72, b_right=.72, rim_material='brass', density=1.1)
        panel[0 if side>0 else 1].material = 'darksteel'
        panel[0 if side>0 else 1].density = .5
    S.yplate(charts, 'bed', S.rrect_loop(442, 71, 7, -99.5, 0), 25., FLOOR_Y, BODY, 'darksteel',
             'body', b_bottom=1.2, b_top=1.2, density=.55)
    shoe = S.rrect_loop(438., 83., 10., -98., 0.)
    S.yplate(charts, "bed.shoe", shoe, 23.5, 28.9, BODY, "darksteel", "body", b_bottom=1.65, b_top=1.45)
    # The front stop wraps the seated tip of the cassette and tapers into the nose.
    S.zplate(charts, 'feed.stop', S.rrect_loop(66, 60, 8, 0, 57.), STOP_Z, 140., BODY, 'darksteel',
             'body', b_rear=2.2, b_front=3.2, density=.65)
    spine = rounded([(-56,119),(-32,101),(86,99),(145,111),(181,124),(167,142),(-43,142)],
                    [7,11,12,13,12,9,8])
    S.xplate(charts, 'bridge.spine', spine, -11., 11., BODY, 'darksteel', 'body', b_left=2.1, b_right=2.1)
    # Two cross-member saddles attach the elevated spine to its open side pylons.
    for i,(z,w,y) in enumerate(((-32., 43., 133.), (148., 44., 124.))):
        S.yplate(charts, f'saddle.cross.{i}', S.rrect_loop(26, 2*w, 5, z, 0),
                 y-6, y+4, BODY, 'darksteel', 'body', b_bottom=2., b_top=2.)
    # Three irregular recessed faces on either side of the nose collar.
    shell = S.rrect_loop(63, 69, 12, 0, 19)
    bore_recess = S.circle_loop(11.6, 0, D.MUZZLE[1], n=28)
    S.zplate(charts, 'nose.block', shell, 159., 196., BODY, 'steel', 'body', b_rear=3., b_front=4.,
             through=[dict(loop=bore_recess,b=1.0,wall_material='cavity')])
    fixings(charts, 42.5, ((143, 83), (151, 38)), 'nose.pin', 4.6)


def sights(charts):
    # A rear ring and front bead sit on the unchanged feedback line.
    ry, rz = D.REAR_SIGHT[1:]
    halo = S.rrect_loop(32., 36., 9., 0, 157.)
    aperture = S.circle_loop(5.6, 0., ry, n=30)
    S.zplate(charts, 'rear.aperture', halo, rz-5, rz+4, BODY, 'steel', 'body', b_rear=1.45, b_front=1.45,
             through=[dict(loop=aperture,b=.75,wall_material='cavity')], density=1.25)
    for side in (-1,1):
        xx = sorted((side*14., side*22.5))
        profile = rounded([(12,140),(16,170),(21,WING_Y),(32,WING_Y),(41,165),(43,140)],
                          [3.5,5,4.5,5,5,3.5])
        S.xplate(charts, f'rear.wing.{side}', profile, *xx, BODY, 'steel', 'body', b_left=1.6, b_right=1.6)
    fz=174.
    S.yplate(charts, "front.sight.foot", S.rrect_loop(34.,42.5,4.,171.,0.),
             134.5, 141.3, BODY, "steel", "body", b_bottom=2., b_top=1.5)
    fy=D.sight_height(fz)
    post = rounded([(-3.8,132.),(3.8,132.),(2.1,fy-1.8),(-2.1,fy-1.8)], [1.1,1.1,1.1,1.1])
    S.zplate(charts, 'front.post', post, fz-3, fz+3, BODY, 'steel', 'body', b_rear=.7, b_front=.7)
    S.revolve(charts, 'front.bead', [(-2,0),(-2,2.1),(2,2.1),(2,0)], (0, fy, fz),
              (0,0,1), BODY, 'bead', 'body', nseg=16)
    for side in (-1,1):
        xx = sorted((side*11., side*19.6))
        hood = rounded([(157,133),(163,157),(169,170),(176,172),(182,167),(189,140)],
                       [4,4,3,2.8,4,4])
        S.xplate(charts, f'front.wing.{side}', hood, *xx, BODY, 'steel', 'body', b_left=1.55, b_right=1.55)


def muzzle(charts):
    x, y, z = D.MUZZLE
    # Closed sweep around the visible muzzle and a deep, unlit cavity for the offline camera.
    profile = [(181,0),(181,11.2),(194,11.2),(196,14.5),(209,14.5),(212,12.2),
               (218,12.2),(220,16.7),(225,18.5),(238,18.5),(z-2,17.2),(z,14.7),
               (z,8.8),(z-2.2,6.5),(z-33.,6.5),(z-33.,0)]
    S.revolve(charts, 'muzzle', profile, (x,y,0), (0,0,1), BODY, 'steel', 'body', nseg=32)


def magazine(charts):
    z0, z1 = MAG_Z
    # Broad scalloped rear with a long taper and a compact seat end. The bounds remain centred at the tracked grip.
    outline = rounded([(z0,-13),(z0+11,-29),(z0+32,-36.2),(z0+67,-34.2),(-189,-30.5),
                       (-34,-30.4),(72,-29.4),(102,-26.8),(z1-3.2,-18),(z1-3.2,18),(102,26.8),(72,29.4),
                       (-34,30.4),(-189,30.5),(z0+67,34.2),(z0+32,36.2),(z0+11,29),(z0,13)],
                      [9,11,12,14,20,45,16,12,9,9,12,16,45,20,14,12,11,9])
    thumb = S.rrect_loop(27.,40.,8.,-292.,0.)
    S.yplate(charts, 'magazine', outline, MAG_Y[0], MAG_Y[1]-1.65, MAG, 'cassette', 'mag',
             b_bottom=5.2, b_top=6.9, ns=4, density=1.1,
             top=[dict(loop=thumb, b=1.25, depth=1.8, floor_material='magcap')])
    heel_loop = rounded([(z0+72,-17),(z0+108,-24),(-184,-22),(-112,-23),(-54,-15),
                         (-47,4),(-68,14),(-151,22),(z0+108,25),(z0+72,15)],
                        [7,8,10,12,12,6,7,13,8,7])
    S.yplate(charts, 'mag.reinforcement', heel_loop, 76.7, MAG_Y[1], MAG, 'cassetterelief', 'mag',
             b_bottom=.65, b_top=.8, rim_material='magcap')
    tip = S.rrect_loop(z1-77.,52.,8.,(77.+z1)/2,0)
    S.yplate(charts, 'mag.seat.end', tip, MAG_Y[0]+.2, MAG_Y[1]-.9, MAG, 'magcap', 'mag',
             b_bottom=3., b_top=3., ns=4)
    for i,z in enumerate((83., 95., 108.)):
        S.yplate(charts, f'mag.stop.{i}', S.rrect_loop(5.,34.+2*i,2.,z,0), 77.17,
                 MAG_Y[1]-.27, MAG, 'cassetterelief', 'mag', b_bottom=.3, b_top=.55)


def shuttle(charts):
    x0,x1 = SHUTTLE_X
    stem = S.rrect_loop(14.,8.4,2.3,100,64)
    S.xplate(charts, 'shuttle.stem', stem, -45., x1, BOLT, 'steel', 'bolt', b_left=.8, b_right=.8)
    shape = rounded([(88,60),(91,56.7),(105,56.7),(112,60),(112,68),
                     (108,71.3),(95,71.3),(88,68)], [2,2,2.5,2,2,2,2.5,2])
    S.xplate(charts, 'shuttle.paddle', shape, x0, -43.5, BOLT, 'control', 'bolt',
             b_left=1.65, b_right=1.65, ns=4)
    for i,z in enumerate((94.,100.,106.)):
        detail = S.slot_loop(8.6,1.8,z,64,angle_deg=69.+5*i)
        S.xplate(charts, f'shuttle.ridge.{i}', detail, x0, x0+1.4, BOLT, 'control', 'bolt',
                 b_left=.35, b_right=.35)


def slot_anchors(_charts):
    # Rotuma's source has a sub-micron x offset and tapered extremities. Author the
    # bounds once with interior-y degenerate points so the exported grip uses the exact seat.
    x = D.MAG_HOME[0]
    y = D.MAG_HOME[1]
    return {('p90', 1): [(x-37.501, y, MAG_Z[0]), (x+37.501, y, MAG_Z[1])]}


DENSITY = [
    (lambda c: c.name.startswith(('frame.h', 'bed.', 'nose.block.h', 'heel.spacer')), .64),
    (lambda c: c.name.startswith(('cheek.panel', 'bridge.panel')), 1.24),
    (lambda c: c.material in ('pin','cavity','bead'), .65),
]


def build():
    charts = []
    frame(charts)
    stock(charts)
    receiver(charts)
    sights(charts)
    muzzle(charts)
    magazine(charts)
    shuttle(charts)
    for chart in charts:
        for applies, density in DENSITY:
            if applies(chart):
                chart.density *= density
                break
    C.kit.validate(charts)
    return charts

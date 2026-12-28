"""Warp Speed ULTRALIGHT ("gyro-gondola moth"): original procedural model, millimetres, Unity model space.

Origin = the rig root while riding (ground contact under the seated head); the seated eye is at EYE.
Slots (each its own mesh and transform at runtime):
  gondola   stable, yaw-only frame around the player (keel, floor, side panels, roll cage, seat, battery, skids, ball)
  frame     banks and pitches about HUB (spine, arms, gimbal collar, moth wings, tail); built in model space
  duct      one ducted rotor pod, instanced 4x, tilts about its own x axis; built about its centre
  rotor     one three-blade rotor, instanced 4x, spins about y; built about its hub
  turret    chin gun pod, yaw/pitch about its pivot; built about the pivot, barrels along +z
  glow, ductglow, frameglow   emissive lamps (drawn with an emissive material), same frames as gondola/duct/frame
"""
import numpy as np

from vkit import kit, pipe, loft, plate, box, lathe_axis, rot_x, rot_y, rot_z, unit

EYE = (0, 1430, 0)
# Dash fuel-cell centres (mm, gondola space), drawn by the game: 8 cells, 40 mm pitch, on the dash top tilted -32 deg.
CELLS = [(-140 + i * 40, 1028, 632) for i in range(8)]
HUB = (0, 1950, -50)
TURRET = (0, 205, 985)
DUCTS = [(-1450, 1950, 1250), (1450, 1950, 1250), (-1450, 1950, -1500), (1450, 1950, -1500)]
ROTOR_IN_DUCT = (0, 62, 0)
DUCT_LAMPS = 4

# Moth wing outline (outward x, z) mm. Near the body it keeps clear of the duct footprints (circles of 625 mm about
# x 1450, z 1250 / -1500) so the pods can tilt; outboard of them it flares into a forewing and a hindwing lobe.
WING = [(120, 560), (600, 600), (900, 590), (1200, 560), (1500, 540), (1800, 565), (2050, 700), (2250, 950),
        (2520, 1230), (2830, 1370), (3030, 1250), (3150, 950), (3110, 560), (2990, 230), (3040, 40), (2900, -170),
        (2760, -300), (2880, -560), (3030, -930), (2990, -1350), (2780, -1700), (2470, -1950), (2330, -1780),
        (2210, -1560), (2150, -1330), (2030, -1050), (1900, -960), (1790, -890), (1640, -900), (1500, -840),
        (1330, -880), (1180, -850), (980, -870), (800, -800), (600, -820), (380, -740), (120, -690)]
VEIN_ENDS = [(2830, 1330), (3120, 900), (3000, 150), (2900, -260), (3010, -950), (2780, -1660), (2420, -1900),
             (2160, -1380), (1800, -880), (1330, -860), (800, -790)]

OFFSETS = {'gondola': (0, 0, 0), 'glow': (0, 0, 0), 'frame': HUB, 'frameglow': HUB,
           'duct': (0, 0, 0), 'ductglow': (0, 0, 0), 'rotor': (0, 0, 0), 'turret': (0, 0, 0)}


def build():
    charts = []
    add = charts.extend

    def G(slot):
        return dict(part=slot + '#0', group=slot)

    # ------------------------------------------------------------------ gondola (stable frame)
    g = G('gondola')
    # Keel pod: a canoe belly under the floor, beaked nose.
    keel = [(-575, 0, 330, 40, 40, 2.0, 40),
            (-540, 0, 318, 170, 110, 2.4, 150),
            (-470, 0, 300, 300, 145, 2.8, 205),
            (-300, 0, 288, 405, 150, 3.2, 228),
            (0, 0, 282, 432, 150, 3.4, 232),
            (420, 0, 290, 422, 148, 3.2, 222),
            (720, 0, 318, 360, 128, 2.8, 186),
            (950, 0, 346, 238, 98, 2.4, 128),
            (1110, 0, 384, 110, 54, 2.1, 62),
            (1185, 0, 402, 1.5, 1.2, 2.0, 1.2)]
    add(loft('keel', keel, material='bone', nseg=40, density=1.0, caps=(True, False), **g))
    # Tread floor (thickness up), cut to the keel's plan.
    floor = [(-470, -400), (-470, 400), (600, 412), (960, 262), (1090, 0), (960, -262), (600, -412)]
    add(plate('floor', (0, 432, 0), (0, 0, 1), (1, 0, 0), floor, 0, 14, material='tread', density=1.1, **g))
    for s in (-1, 1):
        # Drilled side panels (both faces), raked front.
        outline = [(-455, 440), (790, 440), (905, 615), (650, 870), (210, 912), (-300, 912), (-455, 830)]
        holes = [kit.arc(z, y, 52, 0, 360, 20)[:-1] for z, y in ((-150, 640), (130, 640), (410, 640))]
        lo, hi = sorted((-s * 434, -s * 416))
        add(plate('panel%+d' % s, (0, 0, 0), (0, 0, 1), (0, 1, 0), outline, lo, hi, material='bone', density=1.2,
                  holes=holes, **g))
        # Armrest rail on the panel's top edge and rivet heads along the lower edge.
        add(pipe('armrest%+d' % s, [(s * 425, 912, -300), (s * 425, 914, 210), (s * 425, 872, 650)], 24,
                 material='cage', nseg=12, **g))
        # Roll cage: rear legs and A-pillars meet under the gimbal ball.
        add(pipe('rearleg%+d' % s, [(s * 392, 448, -446), (s * 386, 1080, -458), (s * 318, 1590, -360),
                                    (s * 150, 1760, -170), (s * 30, 1792, -70)], 30, material='cage', nseg=14, step=45, **g))
        add(pipe('pillar%+d' % s, [(s * 392, 878, 652), (s * 330, 1240, 610), (s * 210, 1620, 360),
                                   (s * 80, 1772, 80), (s * 20, 1792, -30)], 26, material='cage', nseg=14, step=45, **g))
        add(pipe('nosebar%+d' % s, [(s * 392, 878, 652), (s * 270, 590, 930), (s * 40, 436, 1120)], 22,
                 material='cage', nseg=12, step=40, **g))
        add(pipe('waist%+d' % s, [(s * 386, 1080, -458), (s * 380, 1040, 120), (s * 392, 878, 652)], 20,
                 material='cage', nseg=12, step=50, **g))
        # Skids with upturned toes, struts into the keel.
        add(pipe('skid%+d' % s, [(s * 565, 70, -690), (s * 565, 30, -520), (s * 565, 28, 700), (s * 565, 70, 930),
                                 (s * 565, 190, 1015)], 27, material='rust', nseg=12, step=45, **g))
        for z0, z1 in ((-380, -330), (520, 470)):
            add(pipe('strut%+d%d' % (s, z0), [(s * 565, 40, z0), (s * 470, 105, (z0 + z1) / 2), (s * 330, 170, z1)], 20,
                     material='rust', nseg=10, smooth=1, **g))
        # Seat bolsters.
        add(box('bolster%+d' % s, (s * 235, 760, -70), (70, 130, 400), material='seat', r=26, rot=rot_z(s * -10), **g))
        add(box('backbolster%+d' % s, (s * 228, 1010, -350), (70, 420, 110), material='seat', r=26,
                rot=rot_x(-14) @ rot_y(s * 12), **g))
    add(pipe('dashbar', [(-392, 878, 652), (0, 958, 706), (392, 878, 652)], 26, material='cage', nseg=14, step=40, **g))
    add(pipe('rearbar', [(-386, 1080, -458), (0, 1110, -470), (386, 1080, -458)], 24, material='cage', nseg=12, step=40, **g))
    add(pipe('footbar', [(-250, 520, 880), (250, 520, 880)], 18, material='steel', nseg=10, smooth=0, **g))
    # Racing seat: pan, raked back, headrest.
    add(box('seatpan', (0, 648, -60), (440, 70, 460), material='seat', r=28, rot=rot_x(-6), **g))
    add(box('seatback', (0, 990, -362), (430, 560, 80), material='seat', r=30, rot=rot_x(-14), **g))
    add(box('headrest', (0, 1335, -440), (280, 170, 100), material='seat', r=34, rot=rot_x(-14), **g))
    add(box('seatshell', (0, 980, -415), (470, 640, 30), material='soot', r=14, rot=rot_x(-14), **g))
    # Battery pack behind the seat with ribs.
    add(box('battery', (0, 860, -575), (430, 500, 150), material='soot', r=12, **g))
    for i in range(5):
        add(box('rib%d' % i, (0, 640 + i * 105, -655), (450, 26, 22), material='steel', r=4, **g))
    # Dash pod and the gimbal ball the frame swings on.
    add(box('dash', (0, 992, 655), (360, 84, 130), material='soot', r=18, rot=rot_x(-32), **g))
    add(lathe_axis('ball', [(-176, .5), (-150, 90), (-90, 150), (0, 176), (90, 150), (150, 90), (176, .5)],
                   HUB, (0, 1, 0), material='steel', nseg=28, **g))
    add(lathe_axis('balltop', [(-60, .5), (-60, 52), (60, 52), (60, .5)], (0, 1765, -50), (0, 1, 0),
                   material='gunmetal', nseg=18, **g))

    # ------------------------------------------------------------------ gondola lamps
    l = G('glow')
    # The dash's eight fuel cells are runtime cubes (CELLS, top of file) so the game can drain them one by one.
    for x in (-150, 0, 150):
        add(box('pack%d' % x, (x, 980, -652), (90, 46, 10), material='glow', r=4, **l))

    # ------------------------------------------------------------------ turret (pivot at origin, barrels +z)
    t = G('turret')
    add(lathe_axis('turretball', [(-128, .5), (-110, 66), (-60, 112), (0, 128), (60, 112), (110, 66), (128, .5)],
                   (0, 0, 0), (0, 1, 0), material='gunmetal', nseg=24, **t))
    add(pipe('turretstem', [(0, 110, -10), (0, 240, -10)], 46, material='steel', nseg=14, smooth=0, **t))
    for s in (-1, 1):
        barrel = [(0, 34), (110, 34), (122, 28), (470, 24), (480, 31), (590, 31), (600, 22), (640, 22)]
        add(lathe_axis('barrel%+d' % s, barrel, (s * 64, -12, 60), (0, 0, 1), material='steel', nseg=14, **t))
        add(box('brakeslot%+d' % s, (s * 64, 10, 540), (40, 10, 70), material='gunmetal', r=3, **t))
    add(box('feed', (0, -12, 110), (90, 70, 180), material='gunmetal', r=10, **t))
    add(box('shroud', (0, 22, 260), (200, 22, 260), material='soot', r=8, **t))

    # ------------------------------------------------------------------ frame (banks/pitches about HUB)
    f = G('frame')
    spine = [(-2420, 0, 1985, 14, 14, 2.0),
             (-2300, 0, 1980, 40, 40, 2.4),
             (-1500, 0, 1964, 70, 62, 3.4),
             (-350, 0, 1952, 92, 76, 3.8),
             (500, 0, 1950, 88, 72, 3.8),
             (1250, 0, 1952, 66, 56, 3.2),
             (1480, 0, 1958, 28, 26, 2.4),
             (1560, 0, 1962, 6, 6, 2.0)]
    add(loft('spine', spine, material='soot', nseg=28, **f))
    # Gimbal collar: a ring around the ball, carried by the frame.
    add(lathe_axis('collar', [(-48, 182), (-48, 226), (-30, 240), (30, 240), (48, 226), (48, 182), (-48, 182)],
                   HUB, (0, 1, 0), material='gunmetal', nseg=36, **f))
    for zc in (1250, -1500):
        arm = [(-835, 0, 0, 52, 44, 4.0), (-700, 0, 0, 58, 48, 4.0), (0, 0, 0, 64, 52, 4.0),
               (700, 0, 0, 58, 48, 4.0), (835, 0, 0, 52, 44, 4.0)]
        add(loft('arm%d' % zc, arm, material='soot', nseg=24, axis=((0, 1950, zc), (0, 0, 1), (0, 1, 0), (1, 0, 0)), **f))
        for s in (-1, 1):
            # Fork cheek and axle stub into the duct wall.
            add(box('fork%+d%d' % (s, zc), (s * 812, 1950, zc), (30, 210, 150), material='soot', r=10, **f))
            add(lathe_axis('axle%+d%d' % (s, zc), [(0, 46), (70, 46), (78, 38), (78, .5)], (s * 800, 1950, zc),
                           (s, 0, 0), material='steel', nseg=16, **f))
    # Spine spikes (punk dorsal row).
    for z in (-1900, -1350, -800, 350, 900):
        add(lathe_axis('spike%d' % z, [(0, 30), (12, 30), (120, .5)], (0, 2018, z), (0, 1, .25), material='bone', nseg=12, **f))
    # Moth wings: tattered forewing + hindwing membrane, leading-edge spar and veins, slight dihedral.
    for s in (-1, 1):
        wing = np.array(WING, float)
        dihedral = rot_z(s * 7)
        ex = dihedral @ np.array([s * 1.0, 0, 0]); ez = np.array([0, 0, 1.0])
        root = np.array([0, 1885, 0])
        # Outline in (out along ex, z): plate extrudes along cross(ea, eb); choose order so thickness is +y-ish.
        ea, eb = (ez, ex) if s > 0 else (ex, ez)
        pts = wing[:, ::-1] if s > 0 else wing
        add(plate('wing%+d' % s, root, ea, eb, pts, -5, 5, material='membrane', density=.85, **f))
        spar = [root + ex * x + ez * z + np.array([0, 18, 0]) for x, z in
                ((90, 520), (700, 565), (1500, 505), (1950, 600), (2300, 950), (2620, 1240), (2860, 1300))]
        add(pipe('spar%+d' % s, spar, 30, material='soot', nseg=12, step=60, r1=14, **f))
        for k, (x, z) in enumerate(VEIN_ENDS):
            start = root + ex * 150 + ez * (-60) + np.array([0, 9, 0])
            mid = root + ex * (x * .55) + ez * (z * .5 + 40) + np.array([0, 16, 0])
            end = root + ex * (x * .97) + ez * (z * .97) + np.array([0, 9, 0])
            add(pipe('vein%+d%d' % (s, k), [start, mid, end], 11, material='vein', nseg=8, step=80, r1=5, **f))
    # V tail fins with a forked moth tail.
    for s in (-1, 1):
        fin = [(0, 0), (520, 20), (700, 230), (610, 520), (430, 400), (260, 470), (120, 220)]
        R = rot_z(s * -38)
        ea = R @ np.array([0, 0, -1.0]); eb = R @ np.array([0, 1.0, 0])
        if s < 0:
            ea, eb = eb, ea
            fin = [(y, x) for x, y in fin]
        add(plate('fin%+d' % s, (0, 1975, -1880), ea, eb, fin, -6, 6, material='bone', density=.9, **f))

    # ------------------------------------------------------------------ frame lamps
    fl = G('frameglow')
    for s in (-1, 1):
        add(box('wingtip%+d' % s, rot_z(s * 7) @ np.array([s * 2930, 0, 0]) + np.array([0, 1903, 1270]), (70, 22, 40),
                material='glowpink', r=6, **fl))
    add(box('tailtip', (0, 1990, -2380), (30, 30, 60), material='glowpink', r=8, **fl))

    # ------------------------------------------------------------------ duct (centre at origin, axis +y)
    d = G('duct')
    ring = [(-128, 546), (-128, 606), (-112, 622), (70, 624), (104, 606), (124, 574), (122, 552), (100, 541), (-128, 546)]
    add(lathe_axis('ductring', ring, (0, 0, 0), (0, 1, 0), material='duct', nseg=48, density=1.0, **d))
    add(lathe_axis('nacelle', [(-238, .5), (-214, 46), (-170, 86), (-80, 104), (30, 100), (52, 84), (54, .5)],
                   (0, 0, 0), (0, 1, 0), material='duct', nseg=24, **d))
    for k in range(3):
        a = k * 120 + 90
        R = rot_y(a)
        add(box('stator%d' % k, R @ np.array([320, -70, 0]), (450, 70, 22), material='soot', r=6, rot=R, **d))
    for a in (45, 135):
        R = rot_y(a)
        p0 = R @ np.array([-548, 132, 0]); p1 = R @ np.array([548, 132, 0])
        add(pipe('guard%d' % a, [p0, (0, 140, 0), p1], 9, material='steel', nseg=8, smooth=0, **d))
    dl = G('ductglow')
    for k in range(DUCT_LAMPS):
        R = rot_y(k * 90 + 45)
        add(box('lamp%d' % k, R @ np.array([0, 4, 627]), (60, 36, 12), material='glow', r=5, rot=R, **dl))

    # ------------------------------------------------------------------ rotor (hub at origin, spins about y)
    r = G('rotor')
    add(lathe_axis('spinner', [(0, 74), (24, 70), (52, 44), (64, .5)], (0, 0, 0), (0, 1, 0), material='steel', nseg=20, **r))
    for k in range(3):
        blade = [(70, -62), (300, -48), (470, -40), (518, -18), (522, 18), (470, 34), (300, 42), (70, 58)]
        R = rot_y(k * 120) @ rot_x(14)
        add(plate('blade%d' % k, (0, 12, 0), R @ np.array([1.0, 0, 0]), R @ np.array([0, 0, 1.0]), blade, -5, 5,
                  material='blade', density=.8, **r))
    return charts


MATERIAL_COLORS = {
    'bone': (.85, .80, .69), 'tread': (.45, .47, .48), 'cage': (.85, .18, .47), 'rust': (.45, .25, .15),
    'seat': (.30, .12, .14), 'soot': (.16, .16, .18), 'steel': (.62, .65, .66), 'gunmetal': (.27, .30, .32),
    'membrane': (.78, .73, .60), 'vein': (.18, .15, .13), 'duct': (.20, .20, .23), 'blade': (.10, .10, .11),
    'glow': (.78, 1.0, .23), 'glowpink': (1.0, .25, .6),
}


def instance(charts, ducts_tilt=0.0, turret_yaw=0.0, turret_pitch=0.0, rotor_angle=0.0, frame_pitch=0.0, frame_bank=0.0):
    """Place the instanced slots in model space for previews (same transforms the runtime applies)."""
    from vkit import moved
    out = []
    F = rot_x(-frame_pitch) @ rot_z(-frame_bank)   # nose-down pitch is negative degrees here
    hub = np.array(HUB, float)
    for c in charts:
        slot = c.part.split('#')[0]
        if slot in ('gondola', 'glow'):
            out.append(c)
        elif slot in ('frame', 'frameglow'):
            P0 = c.P * 1000 - hub
            m = moved(c, F, (0, 0, 0)); m.P = (P0 @ F.T + hub) * kit.MM
            if c.plane is not None:
                o, es, et, outer, holes = c.plane
                m.plane = (((o * 1000 - hub) @ F.T + hub) * kit.MM, F @ es, F @ et, outer, holes)
            out.append(m)
        elif slot == 'turret':
            R = rot_y(turret_yaw) @ rot_x(-turret_pitch)
            out.append(moved(c, R, TURRET))
    for i, centre in enumerate(DUCTS):
        Rd = rot_x(ducts_tilt)
        for c in charts:
            slot = c.part.split('#')[0]
            if slot not in ('duct', 'ductglow', 'rotor'):
                continue
            if slot == 'rotor':
                R = Rd @ rot_y(rotor_angle + i * 37)
                t = Rd @ np.array(ROTOR_IN_DUCT, float)
            else:
                R = Rd; t = np.zeros(3)
            m = moved(c, R, (0, 0, 0)); m.P = (c.P * 1000 @ R.T + t) * kit.MM
            # duct centres ride on the frame
            m.P = ((m.P * 1000 + np.array(centre) - hub) @ F.T + hub) * kit.MM
            m.N = m.N @ F.T
            if c.plane is not None:
                o, es, et, outer, holes = c.plane
                o2 = ((R @ (o * 1000) + t) + np.array(centre) - hub) @ F.T + hub
                m.plane = (o2 * kit.MM, F @ (R @ es), F @ (R @ et), outer, holes)
            m.name = '%s.i%d' % (c.name, i)
            out.append(m)
    return out

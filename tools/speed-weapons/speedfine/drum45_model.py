"""BONESAW (drum45): an original drum-fed submachine gun for Warp Speed, built as separate solids in model millimetres
(modelScales 1: model mm = world mm). Design: ~/ashfall/campaign/speed/weapons/drum45/DESIGN.md. Datums: drum45_datums.py.

Slots (drum45.json parts Body, Body, Body, Magazine, Bolt; all authored in model space, ART_OFFSET 0):
  drum45#0 steel     receiver (tile flats), top rib and sights, shroud and fins, relief panels, lower, well collar, guard,
                     trigger, stock frame, butt plate, fore-grip mount, caps
  drum45#1 bakelite  pistol grip and vertical fore-grip
  drum45#2 brass     the scale-weight stock end cap and the panel screws
  drum45#3 Magazine  the drum: end-grain block faces in a dented steel band, and its feed neck (bounds centre = D.MAG_HOME)
  drum45#4 Bolt      the brass scale-weight charging knob, its stem and the bolt; moves back by BoltTravel (0..90)
"""
import numpy as np
from fine import kit
from . import shapes as S
from . import drum45_datums as D
from .mk18_model import sweep3

STEEL, BAKE, BRASS, MAG, BOLT = ('drum45#%d' % i for i in range(5))
SLOTS = (STEEL, BAKE, BRASS, MAG, BOLT)
ART_OFFSET = {'drum45': (0, 0, 0)}
EMPTY_SLOTS = []
BORE_Y = D.BORE_Y
MUZZLE_Z = D.MUZZLE[2]


def F(pts, r, seg=1.5):
    return S.fillet_loop(np.asarray(pts, float), r, seg)


def _u(v): v = np.asarray(v, float); return v / np.linalg.norm(v)


def smoothstep(a, b, x):
    t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


def dome(ch, name, center, normal, part, r=2.4, h=1.2, nseg=10, material='brass', group='brass', density=.5):
    prof = [(-.5, r), (0.0, r), (h * .55, r * .78), (h, 0.0)]
    S.revolve(ch, name, prof, center, normal, part, material, group, nseg=nseg, density=density, crisp=0.0 if nseg <= 8 else .02)


# ============================================================================================ receiver (steel, tile flats)
REC_Z = (-64.0, 200.0)
RHW = 22.0
REC_TOP, REC_BOT = 84.0, 6.0
REC_POLY = [(RHW, 10.0), (RHW, 78.0), (16.0, REC_TOP), (-16.0, REC_TOP), (-RHW, 78.0), (-RHW, 10.0), (-18.0, REC_BOT), (18.0, REC_BOT)]
REC_R = 3.0
REC_WALL = 3.5
INNER_POLY = [(18.5, 12.0), (18.5, 76.5), (14.0, 80.5), (-14.0, 80.5), (-18.5, 76.5), (-18.5, 12.0), (-15.5, 9.5), (15.5, 9.5)]
PORT = dict(z=(118.0, 178.0), y=(46.0, 72.0))          # ejection port, right flank
CSLOT = dict(z=(88.0, 196.0), y=(59.0, 69.0))           # charging slot, left flank (stem travels 90 mm in it)
FRONT_WALL = (192.0, 199.6)
REAR_WALL = (-63.6, -57.0)


def face_frames(poly=REC_POLY, r=REC_R):
    poly = np.asarray(poly, float); m = len(poly); tp = []
    for i in range(m):
        p0, p1, p2 = poly[i - 1], poly[i], poly[(i + 1) % m]; d0, d1 = _u(p1 - p0), _u(p2 - p1); turn = np.arccos(np.clip(d0 @ d1, -1, 1))
        t = r * np.tan(turn / 2); tp.append((p1 - d0 * t, p1 + d1 * t))
    out = []
    for i in range(m):
        A = tp[i][1]; B = tp[(i + 1) % m][0]; e = B - A; L = np.linalg.norm(e); out.append((A, e / L, L))
    return out


def _hole(face, xy0, xy1, z0, z1, r):
    A, e, L = face_frames()[face]
    s0, s1 = sorted([(np.asarray(xy0) - A) @ e, (np.asarray(xy1) - A) @ e])
    assert s0 > .6 and s1 < L - .6, ('hole off face', face, s0, s1, L)
    return S.rrect_loop(s1 - s0, z1 - z0, r, cx=(s0 + s1) / 2, cy=(z0 + z1) / 2)


def receiver(ch):
    g = 'steel'
    holes = {0: [_hole(0, (RHW, PORT['y'][0]), (RHW, PORT['y'][1]), *PORT['z'], 4.0)],
             4: [_hole(4, (-RHW, CSLOT['y'][1]), (-RHW, CSLOT['y'][0]), *CSLOT['z'], 4.5)]}
    S.polytube(ch, 'rec', REC_POLY, REC_R, REC_Z[0], REC_Z[1], REC_WALL, STEEL, 'rec', 'rec_in', g, face_holes=holes, density=1.0,
               in_density=.2, end_bevel=1.4)
    S.zsolid(ch, 'wall.f', INNER_POLY, 2.0, FRONT_WALL[0], FRONT_WALL[1], STEEL, 'rec_in', g, b0=0.0, b1=0.0, density=.2)
    S.zsolid(ch, 'wall.r', INNER_POLY, 2.0, REAR_WALL[0], REAR_WALL[1], STEEL, 'rec_in', g, b0=0.0, b1=0.0, density=.2)
    # end plates close both ends of the box (rear: the stock frame bolts on; front: the shroud comes out of it)
    endp = S.ccw(S.offset(S.ccw(F(REC_POLY, REC_R, 1.0)), -.3))
    S.zplate(ch, 'endplate.r', endp, REC_Z[0] - 3.4, REC_Z[0] + .6, STEEL, 'steel', g, b_rear=1.2, b_front=0.0, density=.5)
    S.zplate(ch, 'endplate.f', endp, REC_Z[1] - .6, REC_Z[1] + 2.4, STEEL, 'steel', g, b_rear=0.0, b_front=1.0, density=.5)
    S.disc(ch, 'chamber', (0, BORE_Y, FRONT_WALL[0] - .05), (0, 0, -1), 6.0, STEEL, 'cavity', g, density=.2)
    S.disc(ch, 'chamber.ring', (0, BORE_Y, FRONT_WALL[0] - .04), (0, 0, -1), 9.5, STEEL, 'steel_dark', g, r_in=6.0, density=.2)
    # a fat round in the feed lips, seen through the open port
    S.revolve(ch, 'round', [(150.0, 0), (150.0, 5.6), (151.0, 6.0), (166.0, 6.0), (172.0, 4.2), (176.0, 0.0)], (0, 30.0, 0), (0, 0, 1), STEEL, 'shellbrass', g,
              nseg=14, density=.3)


RIB = dict(z=(-58.0, 192.0), hw=5.0, y=(REC_TOP - 1.0, REC_TOP + 3.0))


def sights(ch):
    g = 'steel'; (z0, z1), hw, (y0, y1) = RIB['z'], RIB['hw'], RIB['y']
    S.xplate(ch, 'rib', F([(z0, y0), (z1, y0), (z1, y1 - 1.0), (z1 - 2.0, y1), (z0 + 2.0, y1), (z0, y1 - 1.0)], [0, 0, .8, .8, .8, .8]), -hw, hw,
             STEEL, 'steel_dark', g, b_left=.5, b_right=.5, density=.6)
    # rear: a squat block with a U notch whose floor is the sight line
    rz = D.REAR_SIGHT[2]; top = D.SIGHT_Y + 3.5
    out = F([(rz - 7.0, y1 - .5), (rz + 7.0, y1 - .5), (rz + 5.0, top), (rz - 6.0, top)], [0, 0, 1.5, 1.5])
    S.xplate(ch, 'rsight.r', out, 2.2, 10.0, STEEL, 'steel_dark', g, b_left=.4, b_right=.8, density=.6)
    S.xplate(ch, 'rsight.l', out, -10.0, -2.2, STEEL, 'steel_dark', g, b_left=.8, b_right=.4, density=.6)
    S.xplate(ch, 'rsight.base', F([(rz - 7.0, y1 - .5), (rz + 7.0, y1 - .5), (rz + 7.0, D.SIGHT_Y), (rz - 7.0, D.SIGHT_Y)], [0, 0, .6, .6]), -2.4, 2.4,
             STEEL, 'steel_dark', g, b_left=.3, b_right=.3, density=.5)


# ============================================================================================ shroud, fins, barrel (steel)
SHROUD_Z = (198.0, 350.0)
SH_POLY = [(20.0, 28.0), (20.0, 62.0), (14.0, 68.0), (-14.0, 68.0), (-20.0, 62.0), (-20.0, 28.0), (-14.0, 22.0), (14.0, 22.0)]
FIN_POLY = [(26.0, 27.0), (26.0, 63.0), (17.5, 73.5), (-17.5, 73.5), (-26.0, 63.0), (-26.0, 27.0), (-17.5, 16.5), (17.5, 16.5)]
FIN_ZS = np.arange(306.0, 347.0, 6.6)
FIN_T = 2.6


def shroud(ch):
    g = 'steel'
    S.zsolid(ch, 'shroud', SH_POLY, [3.0] * 8, SHROUD_Z[0], SHROUD_Z[1], STEEL, 'shroud', g, b0=0.0, b1=1.6, density=1.0)
    for k, z in enumerate(FIN_ZS):
        S.zplate(ch, 'fin.%d' % k, S.ccw(F(FIN_POLY, [3.5] * 8, 1.2)), z, z + FIN_T, STEEL, 'fin', g, b_rear=.7, b_front=.7, density=.5)
    # the barrel stub and a stepped crown beyond the shroud, with a dark bore
    S.revolve(ch, 'muzzle', [(SHROUD_Z[1] - 1.0, 10.5), (MUZZLE_Z - 6.0, 10.5), (MUZZLE_Z - 5.0, 11.5), (MUZZLE_Z - 1.0, 11.5), (MUZZLE_Z, 10.5),
                             (MUZZLE_Z, 6.0)], (0, BORE_Y, 0), (0, 0, 1), STEEL, 'steel_dark', g, nseg=24, density=.7)
    S.revolve(ch, 'bore', [(MUZZLE_Z - 24.0, 6.0), (MUZZLE_Z, 6.0)], (0, BORE_Y, 0), (0, 0, 1), STEEL, 'cavity', g, nseg=16, inward=True, density=.2)
    S.disc(ch, 'bore.end', (0, BORE_Y, MUZZLE_Z - 24.0), (0, 0, 1), 6.0, STEEL, 'cavity', g, density=.2)
    # front sight: a hooded post standing on the shroud nose behind the last fin
    fz = D.FRONT_SIGHT[2]
    S.xplate(ch, 'fsight.post', F([(fz - 2.0, 65.0), (fz + 2.0, 65.0), (fz + 2.0, D.SIGHT_Y - .6), (fz + 1.0, D.SIGHT_Y), (fz - 1.0, D.SIGHT_Y),
                                   (fz - 2.0, D.SIGHT_Y - .6)], [0, 0, .3, .3, .3, .3]), -1.6, 1.6, STEEL, 'steel_dark', g, b_left=.3, b_right=.3, density=.6)
    hood = F([(fz - 6.0, 66.0), (fz + 6.0, 66.0), (fz + 6.0, D.SIGHT_Y + 2.5), (fz + 3.0, D.SIGHT_Y + 5.0), (fz - 3.0, D.SIGHT_Y + 5.0), (fz - 6.0, D.SIGHT_Y + 2.5)],
             [0, 0, 2.5, 2.0, 2.0, 2.5])
    for sgn in (1, -1):
        xa, xb = sorted((sgn * 5.5, sgn * 8.5))
        S.xplate(ch, 'fsight.ear%+d' % sgn, hood, xa, xb, STEEL, 'steel_dark', g, b_left=.5, b_right=.5, density=.5)


# ============================================================================================ relief panels (steel, raised)
# Receiver panels: coffin-free plain rounded rectangles with cut corners, both flanks, raised 1.8 mm off the tile.
PANEL_R = dict(z=(-54.0, 82.0), y=(14.0, 74.0))     # both flanks: ahead of it the port (right) and the charging slot (left)
PANEL_X = (RHW - .4, RHW + 1.8)
SH_PANEL = dict(z=(206.0, 298.0), y=(31.5, 58.5))
SH_PANEL_X = (19.6, 21.4)


def panel_outline(z0, z1, y0, y1, notch=7.0):
    """A shop sign-board outline: a rectangle whose four corners are notched inward (rounded), in (z, y)."""
    n = notch
    pts = [(z0 + n, y0), (z1 - n, y0), (z1 - n, y0 + n * .5), (z1 - n * .5, y0 + n * .5), (z1 - n * .5, y0 + n), (z1, y0 + n), (z1, y1 - n),
           (z1 - n * .5, y1 - n), (z1 - n * .5, y1 - n * .5), (z1 - n, y1 - n * .5), (z1 - n, y1), (z0 + n, y1), (z0 + n, y1 - n * .5),
           (z0 + n * .5, y1 - n * .5), (z0 + n * .5, y1 - n), (z0, y1 - n), (z0, y0 + n), (z0 + n * .5, y0 + n), (z0 + n * .5, y0 + n * .5),
           (z0 + n, y0 + n * .5)]
    return pts


def rec_panel_outline():
    (z0, z1), (y0, y1) = PANEL_R['z'], PANEL_R['y']
    return F(panel_outline(z0, z1, y0, y1, 8.0), 1.6, 1.0)


def sh_panel_outline():
    (z0, z1), (y0, y1) = SH_PANEL['z'], SH_PANEL['y']
    return F(panel_outline(z0, z1, y0, y1, 5.0), .9, 1.0)


def panels(ch):
    g = 'panel'
    out = rec_panel_outline()
    # the right panel stops short of the ejection port; the left one runs under the charging slot
    S.xplate(ch, 'panel.r', out, PANEL_X[0], PANEL_X[1], STEEL, 'panel', g, b_left=0.0, b_right=.7, density=1.0)
    S.xplate(ch, 'panel.l', out, -PANEL_X[1], -PANEL_X[0], STEEL, 'panel', g, b_left=.7, b_right=0.0, density=1.0)
    so = sh_panel_outline()
    S.xplate(ch, 'shpanel.r', so, SH_PANEL_X[0], SH_PANEL_X[1], STEEL, 'panel', g, b_left=0.0, b_right=.6, density=1.0)
    S.xplate(ch, 'shpanel.l', so, -SH_PANEL_X[1], -SH_PANEL_X[0], STEEL, 'panel', g, b_left=.6, b_right=0.0, density=1.0)
    (z0, z1), (y0, y1) = PANEL_R['z'], PANEL_R['y']
    for side in (1, -1):
        for k, (z, y) in enumerate(((z0 + 3.6, y0 + 3.6), (z0 + 3.6, y1 - 3.6), (z1 - 3.6, y0 + 3.6), (z1 - 3.6, y1 - 3.6))):
            dome(ch, 'screw.%d%+d' % (k, side), (side * (PANEL_X[1] - .3), y, z), (side, 0, 0), BRASS, r=2.3, h=1.1, nseg=12)


# ============================================================================================ lower, well collar, guard, trigger (steel)
HOUSING = dict(z=(-62.0, 118.0), y=(-6.0, REC_BOT + 1.0), hw=15.0)
COLLAR = dict(z=(130.0, 182.0), y=(-10.0, REC_BOT + 1.0), hw=20.0)
NECK = dict(z=(D.DRUM_C[2] - 14.0, D.DRUM_C[2] + 14.0), hw=12.0, y=(-14.0, D.NECK_TOP))


def lower(ch):
    (z0, z1), (y0, y1), hw = HOUSING['z'], HOUSING['y'], HOUSING['hw']
    out = F([(z0, y1), (z1, y1), (z1, y0 + 3.0), (z1 - 3.0, y0), (z0 + 3.0, y0), (z0, y0 + 3.0)], [0, 0, 3.0, 3.0, 3.0, 3.0])
    S.xplate(ch, 'housing', out, -hw, hw, STEEL, 'steel', 'steel', b_left=1.4, b_right=1.4, density=.8)
    (c0, c1), (cy0, cy1), chw = COLLAR['z'], COLLAR['y'], COLLAR['hw']
    hole = S.rrect_loop(2 * NECK['hw'] + 1.2, NECK['z'][1] - NECK['z'][0] + 1.2, 3.0, cx=0.0, cy=D.DRUM_C[2])
    outl = S.rrect_loop(2 * chw, c1 - c0, 5.0, cx=0.0, cy=(c0 + c1) / 2)
    # yplate outline is (z, x): swap the rounded rects
    S.yplate(ch, 'collar', outl[:, ::-1], cy0, cy1, STEEL, 'steel', 'steel', b_bottom=1.2, b_top=0.0, through=[dict(loop=hole[:, ::-1], b=.6)], density=.9)
    guard = F([(26.0, y0 + 2.0), (100.0, y0 + 2.0), (100.0, -12.0), (88.0, -52.0), (80.0, -57.0), (34.0, -57.0), (22.0, -44.0)], [0, 0, 5.0, 8.0, 6.0, 10.0, 6.0])
    ghole = F([(34.0, y0 - 3.0), (90.0, y0 - 3.0), (80.0, -47.0), (40.0, -48.0), (31.0, -38.0)], [2.5, 6.0, 7.0, 8.0, 4.0])
    S.xplate(ch, 'guard', guard, -5.5, 5.5, STEEL, 'steel', 'steel', b_left=1.6, b_right=1.6, through=[dict(loop=ghole, b=1.2)], density=1.0)
    trig = F([(50.0, y0 + .5), (58.0, y0 + .5), (61.0, -18.0), (60.0, -32.0), (56.0, -38.0), (52.5, -36.0), (54.0, -22.0), (51.0, -12.0)],
             [1.0, 1.0, 5.0, 4.0, 2.0, 2.0, 4.0, 3.0])
    S.xplate(ch, 'trigger', trig, -3.4, 3.4, STEEL, 'steel', 'steel', b_left=.8, b_right=.8, density=1.2)
    for k, zc in enumerate((-40.0, 40.0, 104.0)):
        for sgn in (1, -1):
            S.revolve(ch, 'pin.%d%+d' % (k, sgn), [(0, 0), (0, 3.2), (.5, 3.2), (1.1, 2.4), (1.5, 1.0), (1.6, 0)], (sgn * (hw - .4), 0.0, zc), (sgn, 0, 0),
                      STEEL, 'steel', 'steel', nseg=12, density=.5)


# ============================================================================================ grip and fore-grip (bakelite)
GRIP_Y = (4.0, -128.0)


def grip_back(y):
    y = np.asarray(y, float)
    return D.GLOVE[2] - 1.5 + .36 * (y - D.GLOVE[1]) - 2.0 * np.exp(-((y + 60) / 24) ** 2) + 1.97


def grip_front(y):
    y = np.asarray(y, float)
    # three finger swells on the front strap and a flared heel
    sw = sum(2.6 * np.exp(-((y - c) / 7.0) ** 2) for c in (-30.0, -58.0, -86.0))
    return grip_back(y) + 41.0 + sw - 2.0 + 3.5 * smoothstep(-112.0, -128.0, y)


def grip_halfw(y):
    y = np.asarray(y, float); return 14.0 + 1.6 * np.exp(-((y + 62) / 28) ** 2) + 2.0 * smoothstep(-112.0, -128.0, y)


def _grip_sec(y, T, back, front, halfw, y_end):
    zb, zf = back(y), front(y); zc = (zb + zf) / 2; hd = (zf - zb) / 2
    e = np.clip((y - y_end) / 4.0, 0, 1); sh = 1 - .07 * (1 - np.sqrt(1 - (1 - e) ** 2))
    a, b = S.superellipse(T, halfw(y), hd, 2.6)
    return a * sh, zc + b * sh


def _vgrip(ch, name, y0, y1, back, front, halfw, part, cap_name):
    def sec(V, T):
        y = y0 + V * (y1 - y0); a, z = _grip_sec(y, T, back, front, halfw, y1); return np.stack([a, y + 0 * a, z], -1)
    vs = np.r_[np.linspace(0, .95, 22), np.linspace(.95, 1.0, 5)[1:]]
    S.loft(ch, name, sec, vs, part, 'bakelite', 'bakelite', nu=40, density=1.0, cap0=False, cap1=False)
    t = np.linspace(0, 1, 49)[:-1]; a, z = _grip_sec(y1, t, back, front, halfw, y1)
    loop = S.ccw(np.stack([a, z], 1)); c = loop.mean(0); loop = (loop - c) * 1.06 + c
    S.plate(ch, cap_name, (0, y1, 0), (1, 0, 0), (0, 0, 1), loop, -1.0, 3.5, STEEL, 'steel', 'steel', b0=0.0, b1=1.3, cap0=False, density=.6)


def grip(ch):
    _vgrip(ch, 'grip', GRIP_Y[0], GRIP_Y[1], grip_back, grip_front, grip_halfw, BAKE, 'gripcap')


FGRIP_Y = (18.0, -98.0)


def fgrip_back(y):
    y = np.asarray(y, float); return D.SUPPORT[2] - 1.5 + .10 * (y - D.SUPPORT[1]) - 1.5 * np.exp(-((y + 48) / 22) ** 2) + 1.47


def fgrip_front(y):
    y = np.asarray(y, float)
    sw = sum(2.2 * np.exp(-((y - c) / 7.0) ** 2) for c in (-22.0, -48.0, -74.0))
    return fgrip_back(y) + 36.0 + sw - 1.5 + 3.0 * smoothstep(-84.0, -98.0, y)


def fgrip_halfw(y):
    y = np.asarray(y, float); return 13.5 + 1.0 * np.exp(-((y + 45) / 26) ** 2) + 1.8 * smoothstep(-84.0, -98.0, y)


FG_MOUNT = dict(z=(250.0, 304.0), y=(14.0, 23.5), hw=11.0)


def foregrip(ch):
    (z0, z1), (y0, y1), hw = FG_MOUNT['z'], FG_MOUNT['y'], FG_MOUNT['hw']
    S.xplate(ch, 'fgmount', F([(z0, y1), (z1, y1), (z1 - 6.0, y0), (z0 + 6.0, y0)], [0, 0, 3.0, 3.0]), -hw, hw, STEEL, 'steel', 'steel',
             b_left=1.0, b_right=1.0, density=.7)
    _vgrip(ch, 'fgrip', FGRIP_Y[0], FGRIP_Y[1], fgrip_back, fgrip_front, fgrip_halfw, BAKE, 'fgripcap')


# ============================================================================================ stock: skeletal frame, butt, brass weight cap
BUTT_Z = (-268.0, -256.0)
BUTT_Y = (-58.0, 80.0)
ROD_R = 5.5


def _rod(ch, name, pts, r=ROD_R, n=14):
    from scipy.interpolate import CubicSpline
    p = np.asarray(pts, float); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    path = CubicSpline(s, p, axis=0, bc_type='natural')(np.linspace(0, s[-1], max(6, int(s[-1] * .25))))
    th = np.linspace(0, 2 * np.pi, n + 1)[:-1]; sec = np.stack([r * np.cos(th), r * np.sin(th)], 1)
    ch.append(sweep3(name, path, sec, STEEL, 'frame', 'frame', density=.7))


def stock(ch):
    zb = BUTT_Z[1] + 1.0
    _rod(ch, 'rod.top', [(0, 70.0, REC_Z[0] + 2.0), (0, 70.0, -120.0), (0, 69.0, -200.0), (0, 66.0, zb)])
    _rod(ch, 'rod.bot', [(0, 12.0, REC_Z[0] + 2.0), (0, 4.0, -110.0), (0, -22.0, -190.0), (0, -44.0, zb)])
    _rod(ch, 'rod.mid', [(0, 70.0, -138.0), (0, 24.0, -172.0), (0, -27.0, -204.0)], r=4.0, n=12)
    # butt plate (steel), its rear face rounded over, then the brass scale-weight end cap
    (y0, y1) = BUTT_Y
    out = F([(-21.0, y0), (21.0, y0), (21.0, y1), (-21.0, y1)], [8.0, 8.0, 14.0, 14.0], 1.2)
    S.zplate(ch, 'butt', S.ccw(out), BUTT_Z[0], BUTT_Z[1], STEEL, 'frame', 'frame', b_rear=2.4, b_front=1.2, density=.8)
    c = (0.0, 12.0, BUTT_Z[0])
    prof = [(-.6, 24.0), (0.0, 24.0), (.8, 25.0), (6.5, 25.0), (7.6, 23.6), (8.4, 15.0), (9.2, 13.5), (12.5, 13.0), (13.6, 11.6), (14.4, 6.0), (15.6, 5.2),
            (17.8, 5.2), (18.8, 4.0), (19.3, 0.0)]
    S.revolve(ch, 'weight', prof, c, (0, 0, -1), BRASS, 'brass_weight', 'brass', nseg=36, density=1.0)


# ============================================================================================ the drum (Magazine)
DRUM_C = np.array(D.DRUM_C, float)
DRUM_R, DRUM_HW = D.DRUM_R, D.DRUM_HW
FACE_X = DRUM_HW - 1.6
FACE_R = DRUM_R - 6.6


def drum(ch):
    g = 'drum'; hw, R = DRUM_HW, DRUM_R
    prof = [(-FACE_X, FACE_R), (-hw, FACE_R), (-hw, R - 1.0), (-hw + .8, R), (-hw + 3.6, R), (-hw + 4.4, R - 1.4), (hw - 4.4, R - 1.4), (hw - 3.6, R),
            (hw - .8, R), (hw, R - 1.0), (hw, FACE_R), (FACE_X, FACE_R)]
    S.revolve(ch, 'band', prof, DRUM_C, (1, 0, 0), MAG, 'band', g, nseg=72, density=1.0, ref=(0, 1, 0))
    for sgn in (1, -1):
        S.disc(ch, 'face%+d' % sgn, (sgn * FACE_X, DRUM_C[1], DRUM_C[2]), (sgn, 0, 0), FACE_R + .05, MAG, 'endgrain', g, n=96, density=1.0)
    # the feed neck rising into the well, with a strap saddle riveted to the band
    (z0, z1), nhw, (y0, y1) = NECK['z'], NECK['hw'], NECK['y']
    S.yplate(ch, 'neck', S.rrect_loop(z1 - z0, 2 * nhw, 2.5, cx=(z0 + z1) / 2, cy=0.0), y0, y1, MAG, 'neck', g, b_bottom=0.0, b_top=.8, density=.8)
    for sgn in (1, -1):
        for k, dz in enumerate((-9.0, 9.0)):
            p = DRUM_C + np.array([sgn * (hw - 2.0), 0, 0]) + np.array([0, np.cos(np.radians(dz * 2)) * R, np.sin(np.radians(dz * 2)) * R])
            n = _u(p - np.array([p[0], DRUM_C[1], DRUM_C[2]]))
            dome(ch, 'rivet.%d%+d' % (k, sgn), p, n, MAG, r=1.6, h=.9, nseg=8, material='band', group=g, density=.4)


# ============================================================================================ the charging knob and bolt (Bolt slot)
KNOB_S0 = RHW + 8.0                          # the knob's base, mm out from the centre line (left)
KNOB_LEN = 19.0


def bolt(ch):
    g = 'action'; cz, cy = D.CHARGING[2], D.CHARGING[1]
    # bolt block inside the receiver: fills the port at rest
    S.zsolid(ch, 'bolt', [(10.5, 34.0), (10.5, 74.0), (-10.5, 74.0), (-10.5, 34.0)], [3.0] * 4, 98.0, 190.0, BOLT, 'boltsteel', g, b0=1.0, b1=1.0, density=.5,
             face_holes={0: [dict(loop=S.rrect_loop(7.0, 44.0, 2.2, cx=24.0, cy=150.0), depth=2.0, b=.4)]})
    # stem from the bolt out through the left slot
    S.revolve(ch, 'stem', [(10.0, 4.2), (RHW + 7.0, 4.2), (RHW + 7.0, 6.2), (RHW + 8.5, 6.2)], (0.0, cy, cz), (-1, 0, 0), BOLT, 'steel', g, nseg=14,
              density=.5)
    # brass bell-shaped scale weight: base, waist, bell, collar, ring knob (axis along -x)
    s0 = KNOB_S0
    prof = [(s0 - .5, 9.4), (s0, 9.4), (s0 + 1.0, 10.2), (s0 + 3.2, 10.2), (s0 + 4.0, 9.0), (s0 + 5.0, 7.6), (s0 + 7.0, 7.2), (s0 + 9.0, 8.4),
            (s0 + 11.0, 8.2), (s0 + 12.5, 6.2), (s0 + 13.4, 3.6), (s0 + 14.0, 3.0), (s0 + 15.0, 4.2), (s0 + 17.0, 4.4), (s0 + 18.4, 3.2), (s0 + 19.0, 0.0)]
    S.revolve(ch, 'knob', prof, (0.0, cy, cz), (-1, 0, 0), BOLT, 'brass_weight', 'brass', nseg=28, density=1.0)


# ============================================================================================ texel budget and build
def _n(*prefixes): return lambda c: c.name.startswith(prefixes)


DENSITY = [
    (_n('rec.in', 'wall', 'chamber', 'round', 'bolt.', 'bore', 'neck.c0'), .2),
    (_n('panel.r.c0', 'panel.l.c1', 'shpanel.r.c0', 'shpanel.l.c1'), 2.6), (_n('panel.r.c1', 'panel.l.c0', 'shpanel.r.c1', 'shpanel.l.c0'), .1),
    (_n('panel', 'shpanel'), .9), (_n('screw'), .5),
    (_n('rec.f0', 'rec.f4'), 1.3), (_n('rec.f2'), 1.2), (_n('rec'), .9), (_n('rib', 'rsight', 'fsight'), .6), (_n('endplate'), .5),
    (_n('shroud'), 1.0), (_n('fin'), .45), (_n('muzzle'), .7),
    (_n('housing', 'collar'), .8), (_n('guard', 'trigger'), .9), (_n('pin'), .4),
    (_n('gripcap', 'fgripcap', 'fgmount'), .6), (_n('grip', 'fgrip'), 1.4),
    (_n('rod'), .6), (_n('butt'), .7), (_n('weight'), 1.2),
    (_n('face'), 1.9), (_n('band'), 1.2), (_n('neck'), .6), (_n('rivet'), .4),
    (_n('stem'), .6), (_n('knob'), 1.3), (_n('bolt'), .5),
]


def build():
    ch = []
    receiver(ch); sights(ch); shroud(ch); panels(ch); lower(ch); grip(ch); foregrip(ch); stock(ch); drum(ch); bolt(ch)
    seen = {}
    for c in ch:
        k = seen.get(c.name, 0); seen[c.name] = k + 1
        if k: c.name = '%s~%d' % (c.name, k)
    for c in ch:
        for pred, dens in DENSITY:
            if pred(c): c.density = dens; break
    bad = kit.validate(ch)
    if bad: raise ValueError('inside-out or empty charts: %s' % bad[:12])
    mag = np.vstack([c.P for c in ch if c.part == MAG]) * 1000
    centre = (mag.min(0) + mag.max(0)) / 2
    assert np.linalg.norm(centre - D.MAG_HOME) < .05, ('magazine bounds centre off the seat', centre, D.MAG_HOME)
    return ch

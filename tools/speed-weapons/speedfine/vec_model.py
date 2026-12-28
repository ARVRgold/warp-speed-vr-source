"""SKITTER (vec): an original compact, boxy submachine gun for Warp Speed, built as separate solids in model millimetres
(modelScales 1: model mm = world mm). Design: ~/ashfall/campaign/speed/weapons/vec/DESIGN.md. Datums: vec_datums.py.

A skate-punk's gun built round a broken skateboard: a tall steel slab receiver whose flanks are clad in two snapped
pieces of a maple deck (cheeks, the old graphic outward), with a third deck piece on top wrapped in griptape and a short
flat-top rail stub, a squared barrel shroud, the magazine well set forward in an angled chin ahead of a near-vertical
pistol grip, a stubby vertical fore-grip, and a folding skeleton stock that ends in the deck's kicktail.

Slots (vec.json parts Body, Body, Body, Magazine, Bolt; all authored in model space, ART_OFFSET 0):
  vec#0 steel   receiver core, end plates, lower trigger housing, well walls and lip, guard, trigger, rail stub, sights,
                shroud, muzzle, fore-grip mount, hinge, stock frame, deck bolts
  vec#1 deck    the three deck pieces: flank cheeks, top deck (griptape), the kicktail butt
  vec#2 grip    the taped pistol grip and the taped fore-grip
  vec#3 Magazine  the sticker-bombed box magazine and its half skate-wheel base (bounds centre = D.MAG_HOME)
  vec#4 Bolt    the bolt and the skate-truck kingpin charging handle (stem, cup washers, bushing, nut, kingpin tip);
                moves back by BoltTravel (0..90)
"""
import numpy as np
from fine import kit
from . import shapes as S
from . import vec_datums as D
from .mk18_model import sweep3

STEEL, DECK, GRIP, MAG, BOLT = ('vec#%d' % i for i in range(5))
SLOTS = (STEEL, DECK, GRIP, MAG, BOLT)
ART_OFFSET = {'vec': (0, 0, 0)}
EMPTY_SLOTS = []
BORE_Y = D.BORE_Y
MUZZLE_Z = D.MUZZLE[2]


def F(pts, r, seg=1.5):
    return S.fillet_loop(np.asarray(pts, float), r, seg)


def _u(v): v = np.asarray(v, float); return v / np.linalg.norm(v)


def smoothstep(a, b, x):
    t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


def dome(ch, name, center, normal, part, r=2.4, h=1.2, nseg=10, material='steel', group='steel', density=.5):
    prof = [(-.5, r), (0.0, r), (h * .55, r * .78), (h, 0.0)]
    S.revolve(ch, name, prof, center, normal, part, material, group, nseg=nseg, density=density, crisp=0.0 if nseg <= 8 else .02)


# ============================================================================================ receiver core (steel)
REC_Z = (-64.0, 178.0)
RHW = 21.0
REC_TOP, REC_BOT = 90.0, 12.0
REC_POLY = [(RHW, 16.0), (RHW, 86.0), (17.0, REC_TOP), (-17.0, REC_TOP), (-RHW, 86.0), (-RHW, 16.0), (-17.0, REC_BOT), (17.0, REC_BOT)]
REC_R = 3.8
REC_WALL = 3.5
INNER_POLY = [(17.5, 18.0), (17.5, 84.0), (14.0, 86.5), (-14.0, 86.5), (-17.5, 84.0), (-17.5, 18.0), (-14.0, 15.5), (14.0, 15.5)]
PORT = dict(z=(112.0, 160.0), y=(46.0, 72.0))           # ejection port, right flank
CSLOT = dict(z=(54.0, 162.0), y=(D.CHARGING[1] - 6.0, D.CHARGING[1] + 6.0))    # charging slot, left flank (stem travels 90 mm)
FRONT_WALL = (172.0, 177.6)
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
             4: [_hole(4, (-RHW, CSLOT['y'][1]), (-RHW, CSLOT['y'][0]), *CSLOT['z'], 5.0)]}
    S.polytube(ch, 'rec', REC_POLY, REC_R, REC_Z[0], REC_Z[1], REC_WALL, STEEL, 'rec', 'rec_in', g, face_holes=holes, density=.4,
               in_density=.15, end_bevel=1.4)
    S.zsolid(ch, 'wall.f', INNER_POLY, 2.0, FRONT_WALL[0], FRONT_WALL[1], STEEL, 'rec_in', g, b0=0.0, b1=0.0, density=.15)
    S.zsolid(ch, 'wall.r', INNER_POLY, 2.0, REAR_WALL[0], REAR_WALL[1], STEEL, 'rec_in', g, b0=0.0, b1=0.0, density=.15)
    endp = S.ccw(S.offset(S.ccw(F(REC_POLY, REC_R, 1.0)), -.3))
    S.zplate(ch, 'endplate.r', endp, REC_Z[0] - 3.0, REC_Z[0] + .6, STEEL, 'steel', g, b_rear=1.0, b_front=0.0, density=.5)
    S.zplate(ch, 'endplate.f', endp, REC_Z[1] - .6, REC_Z[1] + 2.0, STEEL, 'steel', g, b_rear=0.0, b_front=.9, density=.5)
    S.disc(ch, 'chamber', (0, BORE_Y, FRONT_WALL[0] - .05), (0, 0, -1), 5.0, STEEL, 'cavity', g, density=.15)
    S.disc(ch, 'chamber.ring', (0, BORE_Y, FRONT_WALL[0] - .04), (0, 0, -1), 8.5, STEEL, 'steel_dark', g, r_in=5.0, density=.15)
    S.revolve(ch, 'round', [(128.0, 0), (128.0, 4.6), (129.0, 4.9), (148.0, 4.9), (153.0, 3.6), (157.0, 0.0)], (0, 34.0, 0), (0, 0, 1), STEEL,
              'shellbrass', g, nseg=12, density=.3)


# ============================================================================================ lower: trigger housing, well, guard, trigger
HOUSING = dict(z=(-60.0, 74.0), y=(-6.0, 14.0), hw=15.0)
WELL = dict(z=(87.0, 125.0), hw=14.6)                     # the opening the magazine (z 88..124, x +-12.5) rises through
LOW_Y = (-42.0, 14.0)
LOW_Z0 = 70.0
CHIN = (130.0, 176.0)                                     # the angled chin: from (130, -42) up to (176, 14)
WALL_X = (WELL['hw'], RHW)
LIP = dict(z=(82.0, 131.0), hw=18.5, y=(-47.0, -41.0))


def low_outline(z0=LOW_Z0, z1=None):
    """The lower's side outline (z, y): rear wall at z0, flat bottom, the chin angled up to the receiver's front."""
    y0, y1 = LOW_Y; c0, c1 = CHIN
    return [(z0, y1), (z0, y0 + 4.0), (z0 + 4.0, y0), (c0, y0), (c1, y1)]


def chin_y(z):
    """y of the chin face at z (the cheek and the well's front fill follow it)."""
    (c0, c1), (y0, y1) = CHIN, LOW_Y; return y0 + (np.asarray(z, float) - c0) * (y1 - y0) / (c1 - c0)


def lower(ch):
    g = 'steel'
    (z0, z1), (y0, y1), hw = HOUSING['z'], HOUSING['y'], HOUSING['hw']
    out = F([(z0, y1), (z1, y1), (z1, y0), (z0 + 3.0, y0), (z0, y0 + 3.0)], [0, 0, 0, 3.0, 3.0])
    S.xplate(ch, 'housing', out, -hw, hw, STEEL, 'steel', g, b_left=1.2, b_right=1.2, density=.6)
    lo = F(low_outline(), [0, 4.0, 4.0, 6.0, 0])
    S.xplate(ch, 'lwall.r', lo, WALL_X[0], WALL_X[1], STEEL, 'steel', g, b_left=0.0, b_right=.8, density=.3)
    S.xplate(ch, 'lwall.l', lo, -WALL_X[1], -WALL_X[0], STEEL, 'steel', g, b_left=.8, b_right=0.0, density=.3)
    (w0, w1), (c0, c1) = WELL['z'], CHIN
    S.xplate(ch, 'lfill.r', F([(LOW_Z0, y1), (LOW_Z0, y0 + 4.0), (LOW_Z0 + 4.0, y0), (w0, y0), (w0, y1)], [0, 4.0, 4.0, 0, 0]), -WALL_X[0] - .1,
             WALL_X[0] + .1, STEEL, 'steel', g, b_left=0.0, b_right=0.0, density=.3)
    S.xplate(ch, 'lfill.f', F([(w1, y1), (w1, y0), (c0, y0), (c1, y1)], [0, 0, 6.0, 0]), -WALL_X[0] - .1, WALL_X[0] + .1, STEEL, 'steel', g,
             b_left=0.0, b_right=0.0, density=.3)
    # the flared well lip under the chin
    (l0, l1), lhw, (ly0, ly1) = LIP['z'], LIP['hw'], LIP['y']
    outl = S.rrect_loop(2 * lhw, l1 - l0, 5.0, cx=0.0, cy=(l0 + l1) / 2)
    hole = S.rrect_loop(2 * WELL['hw'] - .2, w1 - w0 - .2, 2.5, cx=0.0, cy=(w0 + w1) / 2)
    S.yplate(ch, 'lip', outl[:, ::-1], ly0, ly1, STEEL, 'steel', g, b_bottom=1.6, b_top=.4, through=[dict(loop=hole[:, ::-1], b=1.0)], density=.7)
    guard = F([(20.0, y0 + 2.0), (74.0, y0 + 2.0), (74.0, -14.0), (66.0, -46.0), (58.0, -51.0), (30.0, -51.0), (18.0, -40.0)], [0, 0, 5.0, 7.0, 6.0, 9.0, 6.0])
    ghole = F([(28.0, y0 - 3.0), (66.0, y0 - 3.0), (59.0, -42.0), (34.0, -43.0), (26.0, -34.0)], [2.5, 5.0, 6.0, 7.0, 4.0])
    S.xplate(ch, 'guard', guard, -5.0, 5.0, STEEL, 'steel', g, b_left=1.5, b_right=1.5, through=[dict(loop=ghole, b=1.1)], density=.8)
    trig = F([(40.0, y0 + .5), (48.0, y0 + .5), (51.0, -17.0), (50.0, -30.0), (46.0, -36.0), (42.5, -34.0), (44.0, -21.0), (41.0, -12.0)],
             [1.0, 1.0, 5.0, 4.0, 2.0, 2.0, 4.0, 3.0])
    S.xplate(ch, 'trigger', trig, -3.4, 3.4, STEEL, 'steel', g, b_left=.8, b_right=.8, density=1.0)
    for k, zc in enumerate((-40.0, 30.0)):
        for sgn in (1, -1):
            S.revolve(ch, 'pin.%d%+d' % (k, sgn), [(0, 0), (0, 3.0), (.5, 3.0), (1.1, 2.2), (1.4, 0)], (sgn * (hw - .4), 4.0, zc), (sgn, 0, 0),
                      STEEL, 'steel', g, nseg=12, density=.4)


# ============================================================================================ the deck pieces (cheeks, top, butt)
CHEEK_X = (RHW, RHW + 6.0)
CHEEK_TOP = REC_TOP
# The snapped rear end of the cheeks: a splintered break running down the rear of the receiver.
CHEEK_JAG = [(-49.0, CHEEK_TOP), (-54.0, 81.0), (-50.5, 73.0), (-57.5, 63.0), (-53.0, 53.0), (-60.0, 43.0), (-55.5, 34.0), (-61.5, 25.0), (-57.0, 16.0)]


def cheek_outline():
    pts = CHEEK_JAG + [(64.0, 16.0), (64.0, -36.0), (68.0, -40.0), (CHIN[0] + .4, -40.0), (CHIN[1] - 2.0, chin_y(CHIN[1] - 2.0) + 2.0),
                       (CHIN[1] - 2.0, 84.0), (CHIN[1] - 7.0, CHEEK_TOP)]
    r = [3.0] + [2.4] * (len(CHEEK_JAG) - 2) + [2.0, 0.0, 4.0, 4.0, 6.0, 3.0, 4.0, 5.0]
    return F(pts, r, 1.0)


DECK_T = 6.0                    # deck ply stack thickness
TOP = dict(z=(-60.0, 176.5), hw=RHW + 6.5, y=(CHEEK_TOP, CHEEK_TOP + DECK_T))
BUTT_Z = (-262.0, -256.0 + 0.0)
BUTT_OUT = [(-24.0, -44.0), (-12.0, -50.0), (-6.0, -44.5), (4.0, -51.0), (12.0, -45.0), (24.0, -49.0), (24.0, 70.0), (-24.0, 70.0)]


def deck(ch):
    g = 'deck'
    co = cheek_outline()
    hole_r = S.rrect_loop(PORT['z'][1] - PORT['z'][0] + 1.0, PORT['y'][1] - PORT['y'][0] + 1.0, 4.5, cx=sum(PORT['z']) / 2, cy=sum(PORT['y']) / 2)
    hole_l = S.rrect_loop(CSLOT['z'][1] - CSLOT['z'][0] + 1.0, CSLOT['y'][1] - CSLOT['y'][0] + 1.0, 5.5, cx=sum(CSLOT['z']) / 2, cy=sum(CSLOT['y']) / 2)
    S.xplate(ch, 'cheek.r', co, CHEEK_X[0], CHEEK_X[1], DECK, 'deck', g, b_left=0.0, b_right=1.6, through=[dict(loop=hole_r, b=.8)], density=1.0)
    S.xplate(ch, 'cheek.l', co, -CHEEK_X[1], -CHEEK_X[0], DECK, 'deck', g, b_left=1.6, b_right=0.0, through=[dict(loop=hole_l, b=.8)], density=1.0)
    # top deck: a rounded kicktail at the rear, griptape on top
    (z0, z1), hw, (y0, y1) = TOP['z'], TOP['hw'], TOP['y']
    top = F([(z0, -hw), (z1, -hw), (z1, hw), (z0, hw)], [16.0, 5.0, 5.0, 16.0], 1.2)
    S.yplate(ch, 'top', top, y0, y1, DECK, 'deck', g, b_bottom=.8, b_top=1.8, density=1.0)
    # the kicktail butt: the board's other snapped piece, griptape on the shoulder face
    S.zplate(ch, 'butt', S.ccw(F(BUTT_OUT, [3.0, 2.8, 2.8, 2.8, 2.8, 3.0, 12.0, 12.0], 1.0)), BUTT_Z[0], BUTT_Z[1], DECK, 'deck', g,
             b_rear=1.5, b_front=1.0, density=.9)


def deck_bolts(ch):
    """Truck-mount bolt heads through the cheeks (four in the old truck pattern, two at the rear) and on the top deck."""
    out = []
    for side in (1, -1):
        for k, (z, y) in enumerate(((-26.0, 30.0), (-26.0, 76.0), (12.0, 30.0), (12.0, 76.0), (86.0, 2.0), (148.0, 84.0) if side < 0 else (100.0, 84.0))):
            dome(ch, 'dbolt.%d%+d' % (k, side), (side * (CHEEK_X[1] - .3), y, z), (side, 0, 0), STEEL, r=3.0, h=1.3, nseg=12, material='bolt',
                 group='bolt', density=.6)
            out.append((z, y))
    for k, z in enumerate((-50.0, 168.0)):
        for sgn in (1, -1):
            dome(ch, 'tbolt.%d%+d' % (k, sgn), (sgn * 18.0, TOP['y'][1] - .3, z), (0, 1, 0), STEEL, r=2.8, h=1.1, nseg=12, material='bolt', group='bolt',
                 density=.5)
    return out


# ============================================================================================ rail stub and sights (steel)
RAIL = dict(z=(-44.0, 62.0), hw=10.6, y=(TOP['y'][1] - .4, TOP['y'][1] + 6.0))
RAIL_SLOTS = (-16.0, 6.0, 28.0, 50.0)


def sights(ch):
    g = 'steel'; (z0, z1), hw, (y0, y1) = RAIL['z'], RAIL['hw'], RAIL['y']
    outl = S.rrect_loop(z1 - z0, 2 * hw, 1.6, cx=(z0 + z1) / 2, cy=0.0)
    slots = [dict(loop=S.rrect_loop(4.2, 2 * hw - 5.0, 1.0, cx=z, cy=0.0), depth=2.4, b=.3) for z in RAIL_SLOTS]
    S.yplate(ch, 'rail', outl, y0, y1, STEEL, 'steel_dark', g, b_bottom=0.0, b_top=.8, top=slots, density=.7)
    rz = D.REAR_SIGHT[2]; top = D.SIGHT_Y + 4.0
    out = F([(rz - 6.5, y1 - .5), (rz + 6.5, y1 - .5), (rz + 4.5, top), (rz - 5.5, top)], [0, 0, 1.4, 1.4])
    S.xplate(ch, 'rsight.r', out, 2.0, 9.0, STEEL, 'steel_dark', g, b_left=.4, b_right=.8, density=.5)
    S.xplate(ch, 'rsight.l', out, -9.0, -2.0, STEEL, 'steel_dark', g, b_left=.8, b_right=.4, density=.5)
    S.xplate(ch, 'rsight.base', F([(rz - 6.5, y1 - .5), (rz + 6.5, y1 - .5), (rz + 6.5, D.SIGHT_Y), (rz - 6.5, D.SIGHT_Y)], [0, 0, .6, .6]), -2.2, 2.2,
             STEEL, 'steel_dark', g, b_left=.3, b_right=.3, density=.4)
    fz = D.FRONT_SIGHT[2]; fy0 = TOP['y'][1] - .4
    S.xplate(ch, 'fsight.base', F([(fz - 8.0, fy0), (fz + 6.0, fy0), (fz + 4.0, fy0 + 5.0), (fz - 6.0, fy0 + 5.0)], [0, 0, 1.5, 1.5]), -6.0, 6.0,
             STEEL, 'steel_dark', g, b_left=.6, b_right=.6, density=.5)
    S.xplate(ch, 'fsight.post', F([(fz - 2.0, fy0 + 4.0), (fz + 2.0, fy0 + 4.0), (fz + 2.0, D.SIGHT_Y - .6), (fz + 1.0, D.SIGHT_Y), (fz - 1.0, D.SIGHT_Y),
                                   (fz - 2.0, D.SIGHT_Y - .6)], [0, 0, .3, .3, .3, .3]), -1.5, 1.5, STEEL, 'steel_dark', g, b_left=.3, b_right=.3, density=.5)
    hood = F([(fz - 5.0, fy0 + 4.0), (fz + 5.0, fy0 + 4.0), (fz + 5.0, D.SIGHT_Y + 2.0), (fz + 2.5, D.SIGHT_Y + 4.5), (fz - 2.5, D.SIGHT_Y + 4.5),
              (fz - 5.0, D.SIGHT_Y + 2.0)], [0, 0, 2.2, 1.8, 1.8, 2.2])
    for sgn in (1, -1):
        xa, xb = sorted((sgn * 5.0, sgn * 7.6))
        S.xplate(ch, 'fsight.ear%+d' % sgn, hood, xa, xb, STEEL, 'steel_dark', g, b_left=.4, b_right=.4, density=.5)


# ============================================================================================ shroud, muzzle, fore-grip
SHROUD_Z = (177.0, 262.0)
SH_POLY = [(15.0, 31.0), (15.0, 59.0), (11.0, 63.0), (-11.0, 63.0), (-15.0, 59.0), (-15.0, 31.0), (-11.0, 27.0), (11.0, 27.0)]
SH_R = [2.5] * 8
VENT_Z = (196.0, 222.0, 248.0)


def _zface(poly, radii, i):
    cs = S._corners(S.ccw(poly), radii); A = cs[i][1]; B = cs[(i + 1) % len(cs)][0]; return A, B, np.linalg.norm(B - A)


def shroud(ch):
    g = 'steel'
    holes = {}
    for face in (0, 2, 4):
        _, _, L = _zface(SH_POLY, SH_R, face)
        holes[face] = [dict(loop=S.slot_loop(18.0, 6.0 if face != 2 else 5.0, L / 2, z, 90), depth=2.2, b=.5, floor_material='cavity') for z in VENT_Z]
    S.zsolid(ch, 'shroud', SH_POLY, SH_R, SHROUD_Z[0], SHROUD_Z[1], STEEL, 'shroud', g, b0=0.0, b1=1.5, face_holes=holes, density=.8)
    S.revolve(ch, 'muzzle', [(SHROUD_Z[1] - 1.0, 9.5), (MUZZLE_Z - 12.0, 9.5), (MUZZLE_Z - 11.0, 11.0), (MUZZLE_Z - 1.2, 11.0), (MUZZLE_Z, 9.8),
                             (MUZZLE_Z, 5.5)], (0, BORE_Y, 0), (0, 0, 1), STEEL, 'steel_dark', g, nseg=8, density=.6, ref=(1, 1, 0))
    S.revolve(ch, 'bore', [(MUZZLE_Z - 22.0, 5.5), (MUZZLE_Z, 5.5)], (0, BORE_Y, 0), (0, 0, 1), STEEL, 'cavity', g, nseg=14, inward=True, density=.15)
    S.disc(ch, 'bore.end', (0, BORE_Y, MUZZLE_Z - 22.0), (0, 0, 1), 5.5, STEEL, 'cavity', g, density=.15)


FG_MOUNT = dict(z=(194.0, 240.0), y=(19.0, 27.5), hw=10.5)
FGRIP_Y = (22.0, -72.0)


def fgrip_back(y):
    y = np.asarray(y, float); return D.SUPPORT[2] - 1.5 + .08 * (y - D.SUPPORT[1]) - 1.2 * np.exp(-((y + 26) / 20) ** 2) + 1.17


def fgrip_front(y):
    y = np.asarray(y, float)
    return fgrip_back(y) + 33.0 + 1.4 * np.exp(-((y + 8) / 12.0) ** 2) + 3.0 * smoothstep(-60.0, -72.0, y)


def fgrip_halfw(y):
    y = np.asarray(y, float); return 13.0 + .8 * np.exp(-((y + 26) / 24) ** 2) + 1.6 * smoothstep(-60.0, -72.0, y)


# ============================================================================================ pistol grip (tape-wrapped)
GRIP_Y = (4.0, -122.0)


def grip_back(y):
    y = np.asarray(y, float)
    return D.GLOVE[2] - 1.5 + .21 * (y - D.GLOVE[1]) - 1.8 * np.exp(-((y + 60) / 24) ** 2) + 1.74


def grip_front(y):
    y = np.asarray(y, float)
    sw = 1.8 * np.exp(-((y + 38.0) / 9.0) ** 2) + 1.4 * np.exp(-((y + 70.0) / 10.0) ** 2)
    return grip_back(y) + 38.0 + sw + 3.0 * smoothstep(-108.0, -122.0, y)


def grip_halfw(y):
    y = np.asarray(y, float); return 14.0 + 1.4 * np.exp(-((y + 62) / 28) ** 2) + 1.8 * smoothstep(-108.0, -122.0, y)


def _grip_sec(y, T, back, front, halfw, y_end):
    zb, zf = back(y), front(y); zc = (zb + zf) / 2; hd = (zf - zb) / 2
    e = np.clip((y - y_end) / 4.0, 0, 1); sh = 1 - .07 * (1 - np.sqrt(1 - (1 - e) ** 2))
    a, b = S.superellipse(T, halfw(y), hd, 2.6)
    return a * sh, zc + b * sh


def _vgrip(ch, name, y0, y1, back, front, halfw, part, cap_name, nv=20):
    def sec(V, T):
        y = y0 + V * (y1 - y0); a, z = _grip_sec(y, T, back, front, halfw, y1); return np.stack([a, y + 0 * a, z], -1)
    vs = np.r_[np.linspace(0, .95, nv), np.linspace(.95, 1.0, 5)[1:]]
    S.loft(ch, name, sec, vs, part, 'tape', 'grip', nu=36, density=1.0, cap0=False, cap1=False)
    t = np.linspace(0, 1, 37)[:-1]; a, z = _grip_sec(y1, t, back, front, halfw, y1)
    loop = S.ccw(np.stack([a, z], 1)); c = loop.mean(0); loop = (loop - c) * 1.06 + c
    S.plate(ch, cap_name, (0, y1, 0), (1, 0, 0), (0, 0, 1), loop, -1.0, 3.2, STEEL, 'steel', 'steel', b0=0.0, b1=1.2, cap0=False, density=.5)


def grips(ch):
    _vgrip(ch, 'grip', GRIP_Y[0], GRIP_Y[1], grip_back, grip_front, grip_halfw, GRIP, 'gripcap')
    (z0, z1), (y0, y1), hw = FG_MOUNT['z'], FG_MOUNT['y'], FG_MOUNT['hw']
    S.xplate(ch, 'fgmount', F([(z0, y1), (z1, y1), (z1 - 5.0, y0), (z0 + 5.0, y0)], [0, 0, 2.5, 2.5]), -hw, hw, STEEL, 'steel', 'steel',
             b_left=.9, b_right=.9, density=.5)
    _vgrip(ch, 'fgrip', FGRIP_Y[0], FGRIP_Y[1], fgrip_back, fgrip_front, fgrip_halfw, GRIP, 'fgripcap', nv=16)


# ============================================================================================ folding skeleton stock
HINGE = dict(x=17.5, z=-71.0, r=5.5, ys=((16.0, 34.0), (38.0, 56.0), (60.0, 84.0)))
ROD_R = 5.4


def _rod(ch, name, pts, r=ROD_R, n=12):
    from scipy.interpolate import CubicSpline
    p = np.asarray(pts, float); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    path = CubicSpline(s, p, axis=0, bc_type='natural')(np.linspace(0, s[-1], max(6, int(s[-1] * .2))))
    th = np.linspace(0, 2 * np.pi, n + 1)[:-1]; sec = np.stack([r * np.cos(th), r * np.sin(th)], 1)
    ch.append(sweep3(name, path, sec, STEEL, 'frame', 'frame', density=.5))


def stock(ch):
    g = 'frame'
    # hinge block bolted to the rear end plate, knuckles on the right (the stock folds along the right flank)
    S.zplate(ch, 'hblock', S.ccw(F([(-16.0, 14.0), (16.0, 14.0), (16.0, 86.0), (-16.0, 86.0)], [3.0] * 4, 1.0)), -76.0, REC_Z[0] - 2.8, STEEL, 'frame', g,
             b_rear=1.0, b_front=0.0, density=.4)
    for k, (y0, y1) in enumerate(HINGE['ys']):
        S.revolve(ch, 'knuckle.%d' % k, [(y0, 0.0), (y0, HINGE['r'] - .8), (y0 + .8, HINGE['r']), (y1 - .8, HINGE['r']), (y1, HINGE['r'] - .8), (y1, 0.0)],
                  (HINGE['x'], 0.0, HINGE['z']), (0, 1, 0), STEEL, 'steel', g, nseg=14, density=.4)
    zb = BUTT_Z[1] + 1.0
    _rod(ch, 'rod.top', [(0, 74.0, -74.0), (0, 74.0, -130.0), (0, 70.0, -200.0), (0, 62.0, zb)])
    _rod(ch, 'rod.bot', [(0, 20.0, -74.0), (0, 12.0, -120.0), (0, -14.0, -190.0), (0, -34.0, zb)])
    _rod(ch, 'rod.mid', [(0, 74.0, -150.0), (0, 28.0, -180.0), (0, -20.0, -208.0)], r=3.6, n=10)


# ============================================================================================ the magazine (sticker-bombed box, skate-wheel base)
MAG_Z = D.MAG_Z
MAG_HW = D.MAG_HW
MAG_TOP, MAG_BOT = D.MAG_TOP, D.MAG_BOT
MAG_C = (MAG_Z[0] + MAG_Z[1]) / 2
WHEEL_R = D.WHEEL_R
WHEEL_HW = 15.0


def magazine(ch):
    g = 'mag'
    outl = S.rrect_loop(MAG_Z[1] - MAG_Z[0], 2 * MAG_HW, 3.0, cx=MAG_C, cy=0.0, seg=1.0)
    S.yplate(ch, 'mag', outl, MAG_BOT, MAG_TOP, MAG, 'magbox', g, b_bottom=0.0, b_top=1.0, density=1.0)
    # the half skate wheel: urethane tyre, hub rings recessed into both faces, half bearings in the middle (axis along x)
    c = (0.0, MAG_BOT, MAG_C); R = WHEEL_R; hw = WHEEL_HW
    prof = [(-hw + 1.5, 16.5), (-hw, 17.5), (-hw, R - 3.4), (-hw + 1.2, R - 1.2), (-hw + 4.0, R - .2), (0.0, R), (hw - 4.0, R - .2), (hw - 1.2, R - 1.2),
            (hw, R - 3.4), (hw, 17.5), (hw - 1.5, 16.5)]
    S.revolve(ch, 'wheel', prof, c, (1, 0, 0), MAG, 'urethane', g, nseg=24, density=1.0, ref=(0, 0, 1), a0=0.0, a1=np.pi)
    for sgn in (1, -1):
        hub = [(sgn * (hw - 1.5), 16.5), (sgn * (hw - 1.5), 11.0), (sgn * (hw - 2.6), 10.0), (sgn * (hw - 3.4), 10.0)]
        S.revolve(ch, 'hub%+d' % sgn, hub, c, (1, 0, 0), MAG, 'hub', g, nseg=18, density=.6, ref=(0, 0, 1), a0=0.0, a1=np.pi)
        t = np.linspace(0, np.pi, 19)
        semi = np.stack([10.05 * np.cos(t), -10.05 * np.sin(t)], 1)            # (z, y) half disc below the axis
        o = np.array([sgn * (hw - 3.4), c[1], c[2]])
        if sgn > 0: ch.append(kit.planar('bearing%+d' % sgn, o, (0, 1, 0), (0, 0, 1), S.ccw(semi[:, ::-1]), MAG, 'bearing', g, density=.6))
        else: ch.append(kit.planar('bearing%+d' % sgn, o, (0, 0, 1), (0, 1, 0), S.ccw(semi), MAG, 'bearing', g, density=.6))
    # the flat cut face of the half wheel, under the box (seen from above beside the box)
    cap = S.rrect_loop(2 * (R - .3), 2 * (hw - .2), 2.5, cx=0.0, cy=0.0)
    ch.append(kit.planar('wheel.cut', (0.0, MAG_BOT + .02, MAG_C), (0, 0, 1), (1, 0, 0), S.ccw(cap), MAG, 'hub', g,
                         holes=[], density=.25))


# ============================================================================================ the bolt and the kingpin charging handle (Bolt slot)
KP = dict(s0=RHW + 6.0 + 1.0)            # the assembly starts 1 mm outside the left cheek


def bolt(ch):
    g = 'action'; cz, cy = D.CHARGING[2], D.CHARGING[1]
    S.zsolid(ch, 'bolt', [(10.0, 36.0), (10.0, 74.0), (-10.0, 74.0), (-10.0, 36.0)], [2.5] * 4, 96.0, 170.0, BOLT, 'boltsteel', g, b0=1.0, b1=1.0,
             density=.4, face_holes={0: [dict(loop=S.rrect_loop(6.0, 40.0, 2.0, cx=19.0, cy=138.0), depth=1.8, b=.4)]})
    s0 = KP['s0']
    S.revolve(ch, 'stem', [(9.0, 4.2), (s0 + .5, 4.2)], (0.0, cy, cz), (-1, 0, 0), BOLT, 'steel', g, nseg=12, density=.4)
    # cup washer, urethane bushing, cup washer, hex nut, the kingpin's threaded tip (axis along -x)
    S.revolve(ch, 'kp.washer0', [(s0 - .3, 4.2), (s0, 10.0), (s0 + .6, 11.0), (s0 + 2.4, 11.0), (s0 + 2.6, 10.2), (s0 + 2.6, 4.2)],
              (0.0, cy, cz), (-1, 0, 0), BOLT, 'washer', g, nseg=24, density=.6)
    b0, b1 = s0 + 2.6, s0 + 14.0
    S.revolve(ch, 'kp.bushing', [(b0 - .2, 7.0), (b0, 8.6), (b0 + 1.2, 9.6), (b1 - 1.2, 9.2), (b1, 8.2), (b1 + .2, 6.8)],
              (0.0, cy, cz), (-1, 0, 0), BOLT, 'bushing', g, nseg=24, density=.9)
    S.revolve(ch, 'kp.washer1', [(b1, 4.2), (b1, 10.2), (b1 + .4, 11.0), (b1 + 2.2, 11.0), (b1 + 2.6, 10.0), (b1 + 2.6, 4.2)],
              (0.0, cy, cz), (-1, 0, 0), BOLT, 'washer', g, nseg=24, density=.6)
    n0, n1 = b1 + 2.6, b1 + 11.0
    hexl = np.array([(np.cos(a) * 10.4, np.sin(a) * 10.4) for a in np.radians(np.arange(6) * 60.0 + 30.0)])   # (z, y), flats top and bottom
    S.plate(ch, 'kp.nut', (0.0, cy, cz), (0, 0, 1), (0, 1, 0), F(hexl, 1.4, .8), n0, n1, BOLT, 'nut', g, b0=.6, b1=1.0, kind='chamfer', density=.8)
    S.revolve(ch, 'kp.pin', [(n1 - .5, 4.6), (n1 + 3.6, 4.6), (n1 + 4.6, 3.8), (n1 + 5.0, 0.0)], (0.0, cy, cz), (-1, 0, 0), BOLT, 'kingpin', g,
              nseg=14, density=.6)


# ============================================================================================ texel budget and build
def _n(*prefixes): return lambda c: c.name.startswith(prefixes)


DENSITY = [
    (_n('rec.in', 'wall', 'chamber', 'round', 'bolt.', 'bore', 'lfill', 'hblock.c1', 'endplate.r'), .12),
    (_n('rec.f'), .35), (_n('rec'), .3),
    (_n('cheek.r.c0', 'cheek.l.c1'), 2.6), (_n('cheek.r.c1', 'cheek.l.c0'), .06), (_n('cheek'), 1.5),
    (_n('top.c1'), 1.9), (_n('top.c0'), .06), (_n('top'), 1.5),
    (_n('butt.c0'), 1.2), (_n('butt'), 1.0),
    (_n('dbolt', 'tbolt'), .5),
    (_n('lwall'), .3), (_n('lip'), .8), (_n('housing'), .7), (_n('guard', 'trigger'), .8), (_n('pin'), .3),
    (_n('rail'), .8), (_n('rsight', 'fsight'), .5),
    (_n('shroud'), .9), (_n('muzzle'), .6),
    (_n('gripcap', 'fgripcap', 'fgmount'), .5), (_n('grip', 'fgrip'), 1.5),
    (_n('rod'), .5), (_n('knuckle'), .4), (_n('hblock'), .4),
    (_n('mag.rim'), 2.4), (_n('mag.c0'), .4), (_n('mag.c1'), .1), (_n('wheel.cut'), .3), (_n('wheel'), 1.6), (_n('hub'), .8), (_n('bearing'), .6),
    (_n('stem'), .4), (_n('kp.bushing'), 1.3), (_n('kp'), 1.0), (_n('bolt'), .4),
]


def build():
    ch = []
    receiver(ch); lower(ch); deck(ch); deck_bolts(ch); sights(ch); shroud(ch); grips(ch); stock(ch); magazine(ch); bolt(ch)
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

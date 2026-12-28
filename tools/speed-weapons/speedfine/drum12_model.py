"""MOSHPIT (drum12): an original compact full-auto drum shotgun for Warp Speed, built as separate solids in model millimetres
(modelScales 1: model mm = world mm). Design: ~/ashfall/campaign/speed/weapons/drum12/DESIGN.md. Datums: drum12_datums.py.

Slots (drum12.json parts Body, Body, Body, Magazine, Bolt; all authored in model space, ART_OFFSET 0):
  drum12#0 body      receiver box, stock, rib and sights, lower, guard, trigger, well collar, barrel, heat shield, fore-end, muzzle
  drum12#1 soft      pistol grip, coiled instrument cable, studded leather belts
  drum12#2 hardware  cabinet corner protectors, jack plug, belt studs, rivets, buckles
  drum12#3 Magazine  the drum: a studded leather belt round a speaker, and on each face a circle pit in cast pewter: ten dancers with
                     their boots on the rim and their fists to the cone, more heads packed in behind them
  drum12#4 Bolt      the amp-knob charging handle, its stem and the bolt; moves back by BoltTravel (0..90)
"""
import numpy as np
from fine import kit
from . import shapes as S
from . import drum12_datums as D
from .mk18_model import sweep3

BODY, SOFT, HARD, MAG, BOLT = ('drum12#%d' % i for i in range(5))
SLOTS = (BODY, SOFT, HARD, MAG, BOLT)
ART_OFFSET = {'drum12': (0, 0, 0)}
EMPTY_SLOTS = []
BORE_Y = D.BORE_Y
MUZZLE_Z = D.MUZZLE[2]


def F(pts, r, seg=1.5):
    return S.fillet_loop(np.asarray(pts, float), r, seg)


def _u(v): v = np.asarray(v, float); return v / np.linalg.norm(v)


def smoothstep(a, b, x):
    t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


def closed(sec):
    """sweep3 leaves the strip between the last and first section points open unless the loop is closed explicitly."""
    return np.vstack([sec, sec[:1]])


def dome(ch, name, center, normal, part, r=2.4, h=1.2, nseg=10, material='stud', group='hard', density=.4):
    prof = [(-.5, r), (0.0, r), (h * .55, r * .78), (h, 0.0)]
    S.revolve(ch, name, prof, center, normal, part, material, group, nseg=nseg, density=density, crisp=0.0 if nseg <= 8 else .02)


# ============================================================================================ receiver (deep tolex box)
REC_Z = (-72.0, 234.0)
RHW = D.RHW
REC_TOP, REC_BOT = 94.0, 0.0
REC_POLY = [(RHW, 6.0), (RHW, 88.0), (RHW - 6.0, REC_TOP), (-RHW + 6.0, REC_TOP), (-RHW, 88.0), (-RHW, 6.0), (-RHW + 6.0, REC_BOT), (RHW - 6.0, REC_BOT)]
REC_R = 3.0
REC_WALL = 3.5
INNER_POLY = [(21.0, 8.0), (21.0, 86.0), (17.0, 90.0), (-17.0, 90.0), (-21.0, 86.0), (-21.0, 8.0), (-17.0, 4.0), (17.0, 4.0)]
PORT = dict(z=(122.0, 190.0), y=(48.0, 80.0))           # ejection port, right flank
CSLOT = dict(z=(96.0, 207.0), y=(63.0, 77.0))           # charging slot, left flank (stem travels 90 mm in it)
WELL = dict(z=(D.DRUM_C[2] - 18.0, D.DRUM_C[2] + 18.0), hw=14.5)
FRONT_WALL = (224.0, 230.0)
REAR_WALL = (-68.0, -62.0)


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
    g = 'body'
    holes = {0: [_hole(0, (RHW, PORT['y'][0]), (RHW, PORT['y'][1]), *PORT['z'], 4.0)],
             4: [_hole(4, (-RHW, CSLOT['y'][1]), (-RHW, CSLOT['y'][0]), *CSLOT['z'], 5.0)],
             6: [_hole(6, (-WELL['hw'], 0), (WELL['hw'], 0), *WELL['z'], 3.0)]}
    S.polytube(ch, 'rec', REC_POLY, REC_R, REC_Z[0], REC_Z[1], REC_WALL, BODY, 'tolex', 'rec_in', g, face_holes=holes, density=1.0,
               in_density=.2, end_bevel=1.2)
    S.zsolid(ch, 'wall.f', INNER_POLY, 2.0, FRONT_WALL[0], FRONT_WALL[1], BODY, 'rec_in', g, b0=0.0, b1=0.0, density=.15)
    S.zsolid(ch, 'wall.r', INNER_POLY, 2.0, REAR_WALL[0], REAR_WALL[1], BODY, 'rec_in', g, b0=0.0, b1=0.0, density=.15)
    # plywood end panels close both ends of the box (the cabinet's raw edge shows round them)
    endp = S.ccw(S.offset(S.ccw(F(REC_POLY, REC_R, 3.5)), -.3))
    S.zplate(ch, 'endplate.r', endp, REC_Z[0] - 3.0, REC_Z[0] + .6, BODY, 'ply', g, b_rear=1.2, b_front=0.0, density=.6)
    S.zplate(ch, 'endplate.f', endp, REC_Z[1] - .6, REC_Z[1] + 2.4, BODY, 'ply', g, b_rear=0.0, b_front=1.0, density=.5,
             through=[dict(loop=S.circle_loop(16.0, 0.0, BORE_Y, n=28), b=.6)])
    # a machined steel frame round the ejection port
    pz0, pz1 = PORT['z']; py0, py1 = PORT['y']; pc = ((pz0 + pz1) / 2, (py0 + py1) / 2)
    S.xplate(ch, 'portframe', S.rrect_loop(pz1 - pz0 + 9.0, py1 - py0 + 9.0, 7.0, cx=pc[0], cy=pc[1], seg=2.5), RHW - .3, RHW + 1.4, BODY, 'portframe', g,
             b_left=.0, b_right=.5, ns=2, cap1=False, through=[dict(loop=S.rrect_loop(pz1 - pz0, py1 - py0, 4.0, cx=pc[0], cy=pc[1], seg=1.5), b=.35)], density=1.1)
    # a fat shell in the feed path under the bolt, seen through the open port
    S.revolve(ch, 'shell', [(126.0, 0), (126.0, 9.6), (127.2, 10.4), (139.0, 10.4), (139.4, 9.8), (186.0, 9.8), (187.0, 8.8), (187.0, 0.0)],
              (0, 36.0, 0), (0, 0, 1), BODY, 'shell', g, nseg=16, density=.35)


# ============================================================================================ vent rib and open sights
RIB = dict(z=(-62.0, 406.0), hw=7.0, y=(96.5, 102.5))
RIB_POSTS = (-40.0, 30.0, 100.0, 170.0, 230.0, 276.0, 324.0, 372.0, 400.0)
SHROUD_HALF = 26.0


def sights(ch):
    g = 'body'; (z0, z1), hw, (y0, y1) = RIB['z'], RIB['hw'], RIB['y']
    S.xplate(ch, 'rib', F([(z0, y0), (z1, y0), (z1, y1 - 1.0), (z1 - 2.0, y1), (z0 + 2.0, y1), (z0, y1 - 1.0)], [0, 0, .8, .8, .8, .8]), -hw, hw,
             BODY, 'rib', g, b_left=.5, b_right=.5, density=.7)
    for k, z in enumerate(RIB_POSTS):
        base = REC_TOP - 1.0 if z < REC_Z[1] else BORE_Y + SHROUD_HALF - 1.0
        if z >= 398.0: base = BORE_Y + 22.0
        S.xplate(ch, 'post.%d' % k, F([(z - 8.5, base), (z + 8.5, base), (z + 5.5, y0 + .4), (z - 5.5, y0 + .4)], [0, 0, 1.6, 1.6], 3.0), -6.0, 6.0,
                 BODY, 'rib', g, b_left=.6, b_right=.6, density=.5, ns=2)
    # rear: a ghost ring on two protective ears
    rz = D.REAR_SIGHT[2]; c = (0.0, D.SIGHT_Y, rz)
    S.revolve(ch, 'ring.out', [(-2.5, 8.5), (2.5, 8.5)], (0.0, D.SIGHT_Y, rz), (0, 0, 1), BODY, 'sight', g, nseg=20, density=.6)
    S.revolve(ch, 'ring.in', [(-2.5, 3.6), (2.5, 3.6)], (0.0, D.SIGHT_Y, rz), (0, 0, 1), BODY, 'sight', g, nseg=12, inward=True, density=.4)
    S.disc(ch, 'ring.back', (0.0, D.SIGHT_Y, rz - 2.5), (0, 0, -1), 8.5, BODY, 'sight', g, r_in=3.6, density=.6)
    S.disc(ch, 'ring.front', (0.0, D.SIGHT_Y, rz + 2.5), (0, 0, 1), 8.5, BODY, 'sight', g, r_in=3.6, density=.5)
    S.xplate(ch, 'ring.base', F([(rz - 7.0, y1 - .5), (rz + 7.0, y1 - .5), (rz + 4.5, y1 + 3.5), (rz - 4.5, y1 + 3.5)], [0, 0, 1.0, 1.0]),
             -4.0, 4.0, BODY, 'sight', g, b_left=.4, b_right=.4, density=.5)
    ear = F([(rz - 7.0, y1 - .5), (rz + 7.0, y1 - .5), (rz + 5.0, D.SIGHT_Y + 11.0), (rz - 1.0, D.SIGHT_Y + 13.0), (rz - 6.0, D.SIGHT_Y + 9.0)], [0, 0, 3.0, 3.0, 3.0])
    for sgn in (1, -1):
        xa, xb = sorted((sgn * 10.0, sgn * 13.5))
        S.xplate(ch, 'ring.ear%+d' % sgn, ear, xa, xb, BODY, 'sight', g, b_left=.7, b_right=.7, density=.5)
    # front: a squat post with a round bead on top
    fz = D.FRONT_SIGHT[2]
    S.xplate(ch, 'bead.post', F([(fz - 4.0, y1 - .5), (fz + 4.0, y1 - .5), (fz + 1.6, D.SIGHT_Y - 1.2), (fz - 1.6, D.SIGHT_Y - 1.2)], [0, 0, .6, .6]),
             -2.0, 2.0, BODY, 'sight', g, b_left=.4, b_right=.4, density=.5)
    th = np.linspace(-np.pi / 2, np.pi / 2, 7)
    S.revolve(ch, 'bead', np.stack([2.3 * np.sin(th), 2.3 * np.cos(th)], 1), (0.0, D.SIGHT_Y, fz), (0, 1, 0), HARD, 'bead', 'hard', nseg=10, density=.4)


# ============================================================================================ barrel, heat shield, fore-end, muzzle
BARREL_R = 15.0
SHROUD_Z = (236.0, 398.0)
H = SHROUD_HALF
SH_POLY = [(H, BORE_Y - 11.0), (H, BORE_Y + 11.0), (11.0, BORE_Y + H), (-11.0, BORE_Y + H), (-H, BORE_Y + 11.0), (-H, BORE_Y - 11.0),
           (-11.0, BORE_Y - H), (11.0, BORE_Y - H)]
SH_R = 3.0
HOLE_ZS = np.arange(250.0, 392.0, 17.5)
FORE = dict(z=(240.0, 372.0), y=(-6.0, 37.0), hw=27.0)
RAIL = dict(r=5.5, x=26.0, y=-3.5)
MUZ = dict(z=(398.0, MUZZLE_Z), half=23.0)


def _shroud_holes():
    fr = face_frames(SH_POLY, SH_R); out = {}
    for face in (0, 1, 2, 3, 4):
        A, e, L = fr[face]; zs = HOLE_ZS + (8.75 if face in (1, 3) else 0.0)
        out[face] = [S.circle_loop(4.2, L / 2, z, n=12) for z in zs if z < SHROUD_Z[1] - 9 and z > SHROUD_Z[0] + 8]
    return out


def front(ch):
    g = 'body'
    S.revolve(ch, 'barrel', [(REC_Z[1] - 8.0, BARREL_R), (MUZ['z'][0] + 2.0, BARREL_R)], (0, BORE_Y, 0), (0, 0, 1), BODY, 'barrel', g, nseg=28, density=.45)
    S.polytube(ch, 'shroud', SH_POLY, SH_R, SHROUD_Z[0], SHROUD_Z[1], 2.0, BODY, 'galv', 'galv_in', g, face_holes=_shroud_holes(), density=1.0,
               in_density=.25, end_bevel=1.0)
    # the fore-end: a crowd-barrier panel box with two tube rails along its lower edges and tube end caps
    (z0, z1), (y0, y1), hw = FORE['z'], FORE['y'], FORE['hw']
    out = F([(z0, y1), (z0, y0 + 6.0), (z0 + 8.0, y0), (z1 - 8.0, y0), (z1, y0 + 6.0), (z1, y1)], [0, 4.0, 6.0, 6.0, 4.0, 0])
    S.xplate(ch, 'fore', out, -hw, hw, BODY, 'galv', g, b_left=2.2, b_right=2.2, density=1.0,
             left=[dict(loop=S.rrect_loop(96.0, 18.0, 5.0, cx=(z0 + z1) / 2, cy=16.0), depth=2.4, b=1.2)],
             right=[dict(loop=S.rrect_loop(96.0, 18.0, 5.0, cx=(z0 + z1) / 2, cy=16.0), depth=2.4, b=1.2)])
    for sgn in (1, -1):
        S.revolve(ch, 'rail%+d' % sgn, [(z0 - 6.0, 0.0), (z0 - 5.0, 3.0), (z0 - 3.0, RAIL['r'] - .3), (z0 - 1.5, RAIL['r']), (z1 + 1.5, RAIL['r']),
                                        (z1 + 3.0, RAIL['r'] - .3), (z1 + 5.0, 3.0), (z1 + 6.0, 0.0)], (sgn * RAIL['x'], RAIL['y'], 0), (0, 0, 1), BODY, 'galv', g,
                  nseg=16, density=.8)
        for k, z in enumerate((z0 + 10.0, (z0 + z1) / 2, z1 - 10.0)):
            S.revolve(ch, 'clamp.%d%+d' % (k, sgn), [(-4.0, RAIL['r'] + 1.0), (4.0, RAIL['r'] + 1.0)], (sgn * RAIL['x'], RAIL['y'], z), (0, 0, 1), BODY, 'galv', g,
                      nseg=16, density=.5)
    # stubby squared muzzle block with side and top ports, the bore dark inside
    hz = MUZ['half']; m0, m1 = MUZ['z']
    sq = [(hz, BORE_Y - hz), (hz, BORE_Y + hz), (-hz, BORE_Y + hz), (-hz, BORE_Y - hz)]
    ports = {}
    for face in (0, 1, 2):
        Lf = 2 * hz - 2 * 5.0
        ports[face] = [dict(loop=S.rrect_loop(Lf * .52, 6.0, 2.6, cx=Lf / 2, cy=z), depth=5.0, b=.6, material='port', floor_material='cavity')
                       for z in (m0 + 10.0, m0 + 21.0)]
    S.zsolid(ch, 'muzzle', sq, [5.0] * 4, m0, m1, BODY, 'muzzle', g, face_holes=ports, b0=1.0, b1=1.8, density=1.0)
    S.revolve(ch, 'bore', [(m1 - 30.0, 11.0), (m1 + .01, 11.0)], (0, BORE_Y, 0), (0, 0, 1), BODY, 'cavity', g, nseg=20, inward=True, density=.15)
    S.disc(ch, 'bore.end', (0, BORE_Y, m1 - 30.0), (0, 0, 1), 11.0, BODY, 'cavity', g, density=.15)


# ============================================================================================ lower, well collar, guard, trigger
HOUSING = dict(z=(-66.0, 70.0), y=(-8.0, REC_BOT + 1.5), hw=18.0)
COLLAR = dict(z=(138.0, 186.0), y=(-6.0, REC_BOT + 1.0), hw=22.0)
NECK = dict(z=(D.DRUM_C[2] - 15.0, D.DRUM_C[2] + 15.0), hw=12.5, y=(-13.0, D.NECK_TOP))


def lower(ch):
    g = 'body'; (z0, z1), (y0, y1), hw = HOUSING['z'], HOUSING['y'], HOUSING['hw']
    out = F([(z0, y1), (z1, y1), (z1, y0 + 3.0), (z1 - 3.0, y0), (z0 + 3.0, y0), (z0, y0 + 3.0)], [0, 0, 3.0, 3.0, 3.0, 3.0])
    S.xplate(ch, 'housing', out, -hw, hw, BODY, 'steel', g, b_left=1.4, b_right=1.4, density=.8)
    (c0, c1), (cy0, cy1), chw = COLLAR['z'], COLLAR['y'], COLLAR['hw']
    hole = S.rrect_loop(2 * NECK['hw'] + 1.2, NECK['z'][1] - NECK['z'][0] + 1.2, 3.0, cx=0.0, cy=D.DRUM_C[2])
    outl = S.rrect_loop(2 * chw, c1 - c0, 5.0, cx=0.0, cy=(c0 + c1) / 2)
    S.yplate(ch, 'collar', outl[:, ::-1], cy0, cy1, BODY, 'steel', g, b_bottom=1.2, b_top=0.0, through=[dict(loop=hole[:, ::-1], b=.6)], density=.8)
    guard = F([(14.0, y0 + 2.0), (86.0, y0 + 2.0), (86.0, -14.0), (76.0, -52.0), (68.0, -58.0), (26.0, -58.0), (12.0, -44.0)], [0, 0, 5.0, 8.0, 6.0, 10.0, 6.0])
    ghole = F([(24.0, y0 - 3.0), (76.0, y0 - 3.0), (68.0, -48.0), (31.0, -49.0), (22.0, -38.0)], [2.5, 6.0, 7.0, 8.0, 4.0])
    S.xplate(ch, 'guard', guard, -6.0, 6.0, BODY, 'steel', g, b_left=1.8, b_right=1.8, through=[dict(loop=ghole, b=1.3)], density=1.0)
    trig = F([(40.0, y0 + .5), (49.0, y0 + .5), (52.0, -18.0), (51.0, -33.0), (47.0, -39.0), (43.5, -37.0), (45.0, -22.0), (41.0, -12.0)],
             [1.0, 1.0, 5.0, 4.0, 2.0, 2.0, 4.0, 3.0])
    S.xplate(ch, 'trigger', trig, -3.6, 3.6, BODY, 'steel', g, b_left=.8, b_right=.8, density=1.0)
    for k, zc in enumerate((-48.0, 30.0)):
        for sgn in (1, -1):
            S.revolve(ch, 'pin.%d%+d' % (k, sgn), [(0, 0), (0, 3.4), (.5, 3.4), (1.1, 2.6), (1.5, 1.0), (1.6, 0)], (sgn * (hw - .4), -2.0, zc), (sgn, 0, 0),
                      HARD, 'stud', 'hard', nseg=8, density=.4)


# ============================================================================================ pistol grip, coiled cable, jack plug
GRIP_Y = (2.0, -128.0)


def grip_back(y):
    y = np.asarray(y, float)
    return D.GLOVE[2] - 1.5 + .36 * (y - D.GLOVE[1]) - 2.0 * np.exp(-((y + 60) / 24) ** 2) + 1.97


def grip_front(y):
    y = np.asarray(y, float)
    return grip_back(y) + 40.0 + 1.5 * np.exp(-((y + 60) / 30) ** 2) + 3.5 * smoothstep(-112.0, -128.0, y)


def grip_halfw(y):
    y = np.asarray(y, float); return 14.0 + 1.4 * np.exp(-((y + 62) / 28) ** 2) + 2.0 * smoothstep(-112.0, -128.0, y)


def _grip_sec(y, T, back=grip_back, front=grip_front, halfw=grip_halfw, y_end=GRIP_Y[1]):
    zb, zf = back(y), front(y); zc = (zb + zf) / 2; hd = (zf - zb) / 2
    e = np.clip((y - y_end) / 4.0, 0, 1); sh = 1 - .07 * (1 - np.sqrt(1 - (1 - e) ** 2))
    a, b = S.superellipse(T, halfw(y), hd, 2.6)
    return a * sh, zc + b * sh


def grip(ch):
    y0, y1 = GRIP_Y

    def sec(V, T):
        y = y0 + V * (y1 - y0); a, z = _grip_sec(y, T); return np.stack([a, y + 0 * a, z], -1)
    vs = np.r_[np.linspace(0, .95, 20), np.linspace(.95, 1.0, 5)[1:]]
    S.loft(ch, 'grip', sec, vs, SOFT, 'rubber', 'soft', nu=28, density=.9, cap0=False, cap1=False)
    t = np.linspace(0, 1, 49)[:-1]; a, z = _grip_sec(y1, t)
    loop = S.ccw(np.stack([a, z], 1)); c = loop.mean(0); loop = (loop - c) * 1.06 + c
    S.plate(ch, 'gripcap', (0, y1, 0), (1, 0, 0), (0, 0, 1), loop, -1.0, 3.5, BODY, 'steel', 'body', b0=0.0, b1=1.3, cap0=False, density=.6)


CABLE = dict(r=3.3, y=(-14.0, -104.0), turns=9.5, lift=.3)


def cable_path(n_per_turn=11):
    """The coiled instrument cable: a helix wound down the grip, lying on its surface."""
    (ya, yb), turns = CABLE['y'], CABLE['turns']; n = int(turns * n_per_turn) + 1
    u = np.linspace(0, 1, n); y = ya + u * (yb - ya); T = (turns * u + .62) % 1.0
    eps = 1e-3; a0, z0 = _grip_sec(y, T); a1, z1 = _grip_sec(y, (T + eps) % 1.0)
    tx, tz = a1 - a0, z1 - z0; nx, nz = tz, -tx; ln = np.hypot(nx, nz); nx, nz = nx / ln, nz / ln
    zc = (grip_back(y) + grip_front(y)) / 2
    flip = np.sign(nx * a0 + nz * (z0 - zc)); nx, nz = nx * flip, nz * flip
    off = CABLE['r'] + CABLE['lift']
    return np.stack([a0 + nx * off, y, z0 + nz * off], 1)


def cable(ch):
    th = np.linspace(0, 2 * np.pi, 7)[:-1]; sec = np.stack([CABLE['r'] * np.cos(th), CABLE['r'] * np.sin(th)], 1)
    ch.append(sweep3('cable', cable_path(), closed(sec), SOFT, 'cable', 'soft', density=.9))
    pth = np.asarray(cable_path(), float)          # cap both cable ends (sweep3 leaves them open: no see-through holes)
    for k, (p, t) in enumerate(((pth[0], pth[0] - pth[1]), (pth[-1], pth[-1] - pth[-2]))):
        S.disc(ch, 'cable.cap%d' % k, p, _u(t), CABLE['r'] + .15, SOFT, 'cable', 'soft', n=12)
    # the cable's end runs down the front strap to a jack plug tucked under the last wraps, tip up
    yb = -124.0; ya = -92.0; zf = float(grip_front(yb)) + 2.5; zt = float(grip_front(ya)) + 3.0
    axis = _u((0, ya - yb, zt - zf))
    prof = [(-6.0, 0.0), (-6.0, 2.4), (-2.0, 3.4), (0.0, 5.6), (1.0, 6.2), (22.0, 6.2), (23.0, 5.4), (24.0, 4.2), (26.0, 4.2), (27.0, 3.2),
            (38.0, 3.2), (38.6, 2.6), (39.4, 3.1), (40.6, 3.1), (41.2, 2.4), (43.2, 1.2), (43.8, 0.0)]
    S.revolve(ch, 'plug', prof, (0.0, yb, zf), axis, HARD, 'plug', 'hard', nseg=10, density=.8)


# ============================================================================================ stock: straight-line tolex box, belts, pad
STOCK = dict(z=(-364.0, REC_Z[0] - 2.0), hw=19.0, top=86.0, top_butt=80.0, toe=-34.0)
BUTT = dict(z=(-378.0, -363.0))


def stock_outline():
    z0, z1 = STOCK['z']
    return F([(z1, 8.0), (z1, STOCK['top']), (z0, STOCK['top_butt']), (z0, STOCK['toe']), (z0 + 55.0, -30.0), (-170.0, -6.0), (-110.0, 8.0)],
             [0, 0, 5.0, 5.0, 22.0, 40.0, 14.0])


def stock_bottom(z):
    return np.interp(z, [STOCK['z'][0], STOCK['z'][0] + 55.0, -170.0, -110.0, STOCK['z'][1]], [STOCK['toe'], -30.0, -6.0, 8.0, 8.0])


def stock_top(z):
    return np.interp(z, [STOCK['z'][0], STOCK['z'][1]], [STOCK['top_butt'], STOCK['top']])


# a pressed-steel speaker-cabinet handle dish on each flank, its folding handle lying in the cup
DISH = dict(zc=-298.0, yc=33.0, L=86.0, H=34.0, r=12.0, depth=7.5, tube=3.0, pivot_y=8.0, bar_y=-8.0)
# the studded belt runs on a slant up the flank towards the wrist; one row of big pyramid studs, unevenly spaced
BELT = dict(p0=(-236.0, 8.0), p1=(-96.0, 62.0), w=22.0, x=(STOCK['hw'] - .4, STOCK['hw'] + 2.4))
STUD_T = (14.0, 30.5, 45.0, 61.5, 76.0, 93.0, 107.5, 123.0)
MISSING = {(1, 2), (1, 6), (-1, 4)}                      # (side, index): studs torn out, their holes left


def belt_frame():
    p0, p1 = np.asarray(BELT['p0']), np.asarray(BELT['p1']); u = _u(p1 - p0); n = np.array([-u[1], u[0]])
    return p0, p1, u, n


def belt_studs(sgn):
    p0, p1, u, n = belt_frame()
    return [(tuple(p0 + u * t), (sgn, k) in MISSING) for k, t in enumerate(STUD_T)]


def _rot_loop(loop, c, u):
    loop = np.asarray(loop, float) - c; n = np.array([-u[1], u[0]]); return c + loop[:, :1] * u + loop[:, 1:] * n


def stock(ch):
    g = 'body'; z0, z1 = STOCK['z']; hw = STOCK['hw']; d = DISH
    cup = S.rrect_loop(d['L'], d['H'], d['r'], cx=d['zc'], cy=d['yc'], seg=4.0)
    pocket = dict(loop=cup, depth=d['depth'], b=.4, wall_material='dish', floor_material='dish', density=1.0)
    S.xplate(ch, 'stock', stock_outline(), -hw, hw, BODY, 'tolex', g, b_left=3.0, b_right=3.0, density=1.0, left=[pocket], right=[pocket])
    # rubber cabinet-foot butt pad: a flat base and a stepped foot behind it
    base = S.ccw(F([(-hw - 1.0, STOCK['toe'] - 3.0), (hw + 1.0, STOCK['toe'] - 3.0), (hw + 1.0, STOCK['top_butt'] + 3.0), (-hw - 1.0, STOCK['top_butt'] + 3.0)],
                   [6.0] * 4, 2.0))
    S.zplate(ch, 'pad', base, -371.0, BUTT['z'][1], BODY, 'pad', g, b_rear=1.2, b_front=.6, density=.7)
    foot = S.ccw(F([(-hw + 4.0, STOCK['toe'] + 4.0), (hw - 4.0, STOCK['toe'] + 4.0), (hw - 4.0, STOCK['top_butt'] - 4.0), (-hw + 4.0, STOCK['top_butt'] - 4.0)],
                   [9.0] * 4, 2.0))
    S.zplate(ch, 'foot', foot, BUTT['z'][0], -370.5, BODY, 'pad', g, b_rear=3.2, b_front=0.0, density=.7)
    for sgn in (1, -1):
        # the dish flange standing on the tolex round the cup
        rim = S.rrect_loop(d['L'] + 11.0, d['H'] + 11.0, d['r'] + 5.5, cx=d['zc'], cy=d['yc'], seg=4.5)
        xa, xb = (hw - .3, hw + 1.3) if sgn > 0 else (-hw - 1.3, -hw + .3)
        S.xplate(ch, 'dishrim%+d' % sgn, rim, xa, xb, HARD, 'dish', 'hard', b_left=0.0 if sgn > 0 else .5, b_right=.5 if sgn > 0 else 0.0, ns=2,
                 through=[dict(loop=cup, b=.4)], density=.9, cap1=sgn < 0, cap0=sgn > 0)
        for k, zz in enumerate((d['zc'] - d['L'] / 2 - 2.8, d['zc'] + d['L'] / 2 + 2.8)):
            dome(ch, 'dishrivet.%d%+d' % (k, sgn), (sgn * (hw + 1.2), d['yc'], zz), (sgn, 0, 0), HARD, r=1.9, h=1.0, nseg=8, material='dish')
        # the folding handle: a U of round bar hanging from pins in the cup's end walls
        xh = sgn * (hw - d['depth'] + d['tube'] + 1.0); zl, zr = d['zc'] - d['L'] / 2 + 9.0, d['zc'] + d['L'] / 2 - 9.0
        yt, yb, R = d['yc'] + d['pivot_y'], d['yc'] + d['bar_y'], 6.0
        pts = [(zl, yt), (zl, yb + R)]
        for a in np.linspace(np.pi, 1.5 * np.pi, 6)[1:]: pts.append((zl + R + R * np.cos(a), yb + R + R * np.sin(a)))
        pts.append((zr - R, yb))
        for a in np.linspace(1.5 * np.pi, 2 * np.pi, 6)[1:]: pts.append((zr - R + R * np.cos(a), yb + R + R * np.sin(a)))
        pts.append((zr, yt))
        path = np.array([(xh, y, z) for z, y in pts])
        th = np.linspace(0, 2 * np.pi, 9)[:-1]; sec = closed(np.stack([d['tube'] * np.cos(th), d['tube'] * np.sin(th)], 1))
        ch.append(sweep3('handle%+d' % sgn, path, sec, HARD, 'handle', 'hard', density=.8))
        for k, zz in enumerate((zl, zr)):
            S.disc(ch, 'handle.cap%d%+d' % (k, sgn), (xh, yt, zz), (0, 1, 0), d['tube'] + .1, HARD, 'handle', 'hard', n=10)
            wall = d['zc'] - d['L'] / 2 if k == 0 else d['zc'] + d['L'] / 2
            S.revolve(ch, 'handle.pin%d%+d' % (k, sgn), [(0.0, 2.2), (abs(wall - zz) + .8, 2.2)], (xh, yt - 1.5, zz), (0, 0, 1 if k else -1), HARD, 'dish', 'hard',
                      nseg=10, density=.4)
        # the belt on a slant, riveted at both ends, its buckle at the wrist end
        p0, p1, u, n = belt_frame(); w = BELT['w']; (bx0, bx1) = BELT['x']
        strap = F([tuple(p0 - n * w / 2), tuple(p1 - n * w / 2), tuple(p1 + n * w / 2), tuple(p0 + n * w / 2)], [3.0] * 4, 1.0)
        xa, xb = (bx0, bx1) if sgn > 0 else (-bx1, -bx0)
        S.xplate(ch, 'belt%+d' % sgn, strap, xa, xb, SOFT, 'leather', 'soft', b_left=.8, b_right=.8, density=1.5)
        xs = sgn * bx1
        for k, (c, missing) in enumerate(belt_studs(sgn)):
            if missing: continue
            S.pyramid(ch, 'stud.%d%+d' % (k, sgn), (xs, c[1], c[0]), (sgn, 0, 0), (0, u[1], u[0]), 10.5, 4.6, HARD, 'stud', 'hard', density=.6, sink=.4)
        for k, t in enumerate((5.0, np.linalg.norm(p1 - p0) - 24.0)):
            c = p0 + u * t; dome(ch, 'rivet.%d%+d' % (k, sgn), (xs - sgn * .3, c[1], c[0]), (sgn, 0, 0), HARD, r=3.0, h=1.5, nseg=10)
        bc = p1 - u * 11.0
        bf = _rot_loop(S.rrect_loop(18.0, w + 8.0, 3.0, cx=bc[0], cy=bc[1], seg=2.5), bc, u); bhole = _rot_loop(S.rrect_loop(10.0, w + 1.0, 2.0, cx=bc[0], cy=bc[1], seg=2.5), bc, u)
        bxa, bxb = (bx1 - .4, bx1 + 2.4) if sgn > 0 else (-bx1 - 2.4, -bx1 + .4)
        S.xplate(ch, 'buckle%+d' % sgn, S.ccw(bf), bxa, bxb, HARD, 'stud', 'hard', b_left=.6, b_right=.6, through=[dict(loop=S.ccw(bhole), b=.5)], density=.6)


# ============================================================================================ cabinet corner protectors (steel)
CORNER = 15.0


def _corner(ch, name, p, s):
    """A cabinet corner cap over the box corner at p; s = outward signs (sx, sy, sz). It stands 1.4 mm proud of each face."""
    c = np.asarray(p, float) - np.asarray(s, float) * (CORNER / 2 - 1.4)
    h = CORNER / 2; sx, sy, sz = s
    poly = [(c[0] - h, c[1] - h), (c[0] + h, c[1] - h), (c[0] + h, c[1] + h), (c[0] - h, c[1] + h)]
    # the round on the corner's own edge (the one away from the box) is big, the others small
    rr = [1.2] * 4
    idx = {(-1, -1): 0, (1, -1): 1, (1, 1): 2, (-1, 1): 3}[(int(sx), int(sy))]; rr[idx] = 4.5
    S.zsolid(ch, name, poly, rr, c[2] - h, c[2] + h, HARD, 'corner', 'hard', b0=1.2 if sz < 0 else .6, b1=1.2 if sz > 0 else .6, density=.6, ns=2)
    dome(ch, name + '.dome', (c[0] + sx * (h - .1), c[1], c[2]), (sx, 0, 0), HARD, r=2.6, h=1.4, nseg=8, material='corner')


def corners(ch):
    for sx in (1, -1):
        for sy, y in ((1, REC_TOP), (-1, REC_BOT)):
            for sz, z in ((-1, REC_Z[0] - 3.0), (1, REC_Z[1] + 2.4)):
                if sy < 0 and sz > 0: continue                  # bottom front: under the fore-end shoulder, left bare
                _corner(ch, 'corner.%+d%+d%+d' % (sx, sy, sz), (sx * RHW, y, z), (sx, sy, sz))
        _corner(ch, 'heel%+d' % sx, (sx * STOCK['hw'], STOCK['top_butt'], STOCK['z'][0]), (sx, 1, -1))


# ============================================================================================ the drum (Magazine): a circle pit round a speaker
DRUM_C = np.array(D.DRUM_C, float)
DRUM_R, DRUM_HW = D.DRUM_R, D.DRUM_HW
BELT_R = DRUM_R - 3.9                       # the leather belt; its studs reach DRUM_R
LIP_R, FLOOR_R, FLOOR_D = 64.0, 34.5, 6.5   # the rim the boots stand on, the pit floor's inner edge, the floor's depth below the rim
CAP_R = 10.5


def cone_profile(hw=DRUM_HW):
    """(s along the face normal from the drum centre, r): pit floor, raised speaker ring, foam roll, cone, dust cap."""
    f = hw - FLOOR_D; roll = [(f + 3.2 + 2.2 * np.sin(t), 28.9 + 2.5 * np.cos(t)) for t in np.linspace(0, np.pi, 5)]
    cone = [(f + 2.2, 26.0), (f - 5.5, 17.5), (f - 9.0, CAP_R)]; cap = [(f - 9.0 + 7.0 * np.sin(t), CAP_R * np.cos(t)) for t in np.linspace(0, np.pi / 2, 4)[1:]]
    return [(f, LIP_R - 1.2), (f, FLOOR_R), (f + 3.2, FLOOR_R - .8)] + roll + cone + cap


def limb(name, pts, radii, n=6, flat=None, part=MAG, material='pewter', density=1.1, tags=None):
    """A closed round limb of changing thickness along pts (mm); flat = (direction, factor) squashes it."""
    path = np.asarray(pts, float); R = np.asarray(radii, float); tan = np.gradient(path, axis=0); tan /= np.linalg.norm(tan, axis=1, keepdims=True)
    n0 = np.cross(tan[0], [1.0, 0, 0]); n0 = n0 / np.linalg.norm(n0) if np.linalg.norm(n0) > 1e-3 else np.array([0, 1.0, 0]); N = [n0]
    for i in range(1, len(path)): v = N[-1] - tan[i] * (N[-1] @ tan[i]); N.append(v / np.linalg.norm(v))
    N = np.array(N); B = np.cross(tan, N); k = np.arange(len(path), dtype=float); th = np.linspace(0, 1, n + 1); fd = None if flat is None else _u(flat[0])

    def f(U, V):
        l = lambda a: np.stack([np.interp(U, k, a[:, i]) for i in range(3)], -1)  # noqa: E731
        a = V * 2 * np.pi; off = (l(N) * np.cos(a)[..., None] + l(B) * np.sin(a)[..., None]) * np.interp(U, k, R)[..., None]
        if fd is not None: off = off - fd * (off @ fd)[..., None] * (1 - flat[1])
        return l(path) + off
    c = kit.surface(name, f, k, th, part, material, 'pit', flip=False, density=density, wrap_v=True, tags=tags)
    if (c.N * (c.P * 1000 - np.repeat(path, n + 1, 0))).sum() < 0: c = kit.surface(name, f, k, th, part, material, 'pit', flip=True, density=density, wrap_v=True, tags=tags)
    return c


# Dancers: a across, h from the rim toward the speaker, d out of the face (mm). hips, neck, head, two legs (knee, ankle, toe direction),
# two arms (elbow, fist), hair.
POSES = (
    dict(ang=18.0, hips=(0, 11.5, 3.6), neck=(.6, 20.0, 4.6), head=(.8, 24.2, 5.6), legs=(((3.6, 7.0, 5.2), (4.2, 2.6, 4.0), 1), ((-3.4, 7.0, 4.2), (-5.0, 2.6, 3.6), -1)), arms=(((7.4, 21.6, 5.0), (6.6, 29.2, 5.6)), ((-6.2, 23.0, 4.6), (-5.4, 30.6, 5.0))), hair='hawk'),
    dict(ang=54.0, hips=(1.2, 13.8, 4.4), neck=(-1.8, 21.4, 5.2), head=(-3.0, 25.4, 6.0), legs=(((6.6, 13.6, 6.6), (11.2, 9.0, 6.2), 1), ((-1.6, 8.6, 4.8), (-5.0, 5.0, 4.4), -1)), arms=(((4.6, 23.6, 5.4), (8.8, 28.6, 6.0)), ((-8.4, 20.6, 5.2), (-12.6, 25.0, 5.6))), hair='spikes'),
    dict(ang=90.0, hips=(-1.4, 11.0, 3.6), neck=(2.8, 18.4, 5.0), head=(5.6, 21.6, 6.2), legs=(((-4.6, 7.8, 5.4), (-7.6, 2.6, 4.2), -1), ((2.6, 7.0, 4.6), (3.0, 2.6, 4.0), 1)), arms=(((-1.4, 23.6, 5.0), (-3.6, 30.6, 5.8)), ((8.6, 15.4, 5.6), (12.0, 19.6, 6.2))), hair='long'),
    dict(ang=126.0, hips=(0, 11.6, 3.8), neck=(-.6, 20.2, 4.8), head=(-.8, 24.6, 5.8), legs=(((4.8, 8.8, 6.6), (7.4, 3.4, 5.4), 1), ((-2.8, 7.0, 4.2), (-3.4, 2.6, 3.8), -1)), arms=(((7.6, 20.0, 5.2), (12.8, 24.2, 5.4)), ((-6.6, 22.6, 5.0), (-5.0, 30.2, 5.8))), hair='bald'),
    dict(ang=162.0, hips=(0, 11.2, 3.6), neck=(0, 19.8, 4.8), head=(0, 23.8, 5.8), legs=(((4.6, 7.2, 5.0), (6.4, 2.6, 4.0), 1), ((-4.6, 7.2, 5.0), (-6.4, 2.6, 4.0), -1)), arms=(((5.8, 24.0, 5.2), (1.9, 30.4, 6.2)), ((-5.8, 24.0, 5.2), (-1.7, 30.9, 6.0))), hair='hawk'),
)


def pit(ch, sgn):
    """One face's dancers. The right and left halves mirror each other (the game reads the feed axis from slices of the drum)."""
    x0 = DRUM_HW - FLOOR_D; add = lambda *a, **k: ch.append(limb(*a, **k))  # noqa: E731
    for mir in (1, -1):
        for q, p in enumerate(POSES):
            t = np.radians(p['ang']) * mir; er = np.array([0, np.cos(t), np.sin(t)]); et = np.array([0, -np.sin(t), np.cos(t)]) * mir; ex = np.array([sgn, 0.0, 0.0]); nm = 'pit%+d.%d%s' % (sgn, q, 'r' if mir > 0 else 'l')
            W = lambda v, er=er, et=et, ex=ex: DRUM_C + ex * (x0 + v[2]) + er * (LIP_R - 1.4 - v[1]) + et * v[0]  # noqa: E731
            hp, nk, hd = (np.array(p[k], float) for k in ('hips', 'neck', 'head')); up = _u(nk - hp); sd = _u(np.array([up[1], -up[0], 0.0])); sh = nk - up * 1.7
            add(nm + '.torso', [W(hp - up * 2.2), W(hp), W((hp * .45 + sh * .55)), W(sh), W(nk + up * .6)], [1.0, 4.1, 4.2, 5.6, 2.0], 7, flat=(ex, .74), tags=dict(kind=q, c=W((hp + nk) / 2), up=er * -up[1] + et * up[0]))
            hdir = _u(hd - nk); hd = hd + (0, 0, .8); add(nm + '.head', [W(hd - hdir * 3.9), W(hd - hdir * 2.3), W(hd + hdir * .4), W(hd + hdir * 2.9), W(hd + hdir * 3.9)], [1.3, 2.9, 3.7, 2.6, .3], 7, density=1.5, tags=dict(face=q, c=W(hd), up=er * -hdir[1] + et * hdir[0]))
            for i, (kn, an, toe) in enumerate(p['legs']):
                kn, an = np.array(kn, float), np.array(an, float); s = 1 if i == 0 else -1; hj = hp + sd * 1.5 * s; fd = _u(an - kn); td = _u(np.array([toe * 1.0, 0, .35]) - fd * (np.array([toe * 1.0, 0, .35]) @ fd))
                add(nm + '.leg%d' % i, [W(hj), W(kn), W(an + fd * .8)], [3.1, 2.6, 2.3], 5)
                sole = an + fd * 1.5; add(nm + '.boot%d' % i, [W(sole - td * 2.7), W(sole - td * 2.0), W(sole + td * 1.0), W(sole + td * 4.0), W(sole + td * 5.4)], [.7, 2.5, 2.5, 2.5, .7], 5)
            for i, (el, fi) in enumerate(p['arms']):
                el, fi = np.array(el, float), np.array(fi, float); s = 1 if i == 0 else -1; u = _u(fi - el)
                add(nm + '.arm%d' % i, [W(sh + sd * 3.6 * s), W(el), W(fi - u * 1.8), W(fi - u * .2), W(fi + u * 1.9), W(fi + u * 2.6)], [2.2, 1.95, 1.5, 2.5, 2.3, .4], 5)
            back = _u(np.array([0, 0, 1.0])); fan = {'hawk': np.linspace(-75, 60, 5), 'spikes': np.linspace(-60, 60, 5), 'long': (0,), 'bald': ()}[p['hair']]
            if p['hair'] == 'hawk':                                                              # a mohawk fin over the skull
                a = np.radians(fan); r = 3.8; add(nm + '.hair', [W(hd + (hdir * np.cos(k) + back * np.sin(k)) * r) for k in a], [.6, 2.6, 3.4, 2.6, .6], 4, flat=(ex * 0 + (W(hd + sd) - W(hd)), .32))
            elif p['hair'] == 'spikes':
                for j, k in enumerate((-55, 0, 55)): v = hdir * np.cos(np.radians(k)) + sd * np.sin(np.radians(k)); add(nm + '.hair%d' % j, [W(hd + v * 2.4), W(hd + v * 7.0)], [1.9, .1], 4)
            elif p['hair'] == 'long': add(nm + '.hair', [W(hd - sd * 3.0 + hdir * 1.4), W(hd - sd * .5 + hdir * 2.7 + back * .2), W(hd + sd * 2.9 + hdir * 2.0 + back * .2), W(hd + sd * 6.0 - hdir * .6), W(hd + sd * 8.6 - hdir * 4.4)], [.8, 2.9, 3.2, 2.4, .2], 5)
            # the row behind: a head and a raised fist in the gap to the next dancer
            t2 = np.radians(p['ang'] + 18.0) * mir; 
            if p['ang'] + 18 > 179 and mir < 0: continue
            er2 = np.array([0, np.cos(t2), np.sin(t2)]); et2 = np.array([0, -np.sin(t2), np.cos(t2)]) * mir; W2 = lambda v, er=er2, et=et2, ex=ex: DRUM_C + ex * (x0 + v[2]) + er * (LIP_R - 1.4 - v[1]) + et * v[0]  # noqa: E731
            z = (0.0, 1.2, -.8, .6, 0.0)[q]; add(nm + '.bhead', [W2((0, 13.0 + z, 1.2)), W2((0, 15.0 + z, 1.6)), W2((0, 17.4 + z, 1.8)), W2((0, 19.6 + z, 1.7)), W2((0, 20.4 + z, 1.6))], [5.2, 2.7, 3.5, 2.4, .2], 6, density=1.3, tags=dict(face=q + 5, c=W2((0, 17.4 + z, 1.8)), up=-er2))
            if p['ang'] + 18 < 179: add(nm + '.barm', [W2((4.6, 12.0, 1.6)), W2((5.6, 21.0 + z, 2.2)), W2((5.5, 23.0 + z, 2.4)), W2((5.4, 25.2 + z, 2.4)), W2((5.4, 26.0 + z, 2.4))], [1.9, 1.5, 2.4, 2.2, .3], 5)


def drum(ch):
    from .gl40_model import rev                  # (gl40_model imports this module at load time)
    g = 'drum'; hw = DRUM_HW
    rev(ch, 'belt.band', [(-hw, LIP_R), (-hw, BELT_R - 1.4), (-hw + 1.4, BELT_R), (hw - 1.4, BELT_R), (hw, BELT_R - 1.4), (hw, LIP_R)], DRUM_C, (1, 0, 0), MAG, 'beltring', g, ref=(0, 1, 0), nseg=48, density=1.0, kink=.8)
    for sgn in (1, -1): rev(ch, 'belt.lip%+d' % sgn, [(hw - FLOOR_D, LIP_R - 1.6), (hw - 1.0, LIP_R - 1.0), (hw, LIP_R)], DRUM_C, (sgn, 0, 0), MAG, 'beltring', g, ref=(0, 1, 0), nseg=48, inward=True, density=.6, kink=.5)
    n = 22
    for row, x in enumerate((-20.5, 0.0, 20.5)):                                               # pyramid studs, the middle row staggered
        for k in range(n):
            t = 2 * np.pi * (k + .5 * (row == 0 or row == 2) + (0 if n % 2 == 0 else 0)) / n; e = np.array([0, np.cos(t), np.sin(t)])
            if t < .28 or t > 2 * np.pi - .28: continue                                           # the feed neck stands here
            S.pyramid(ch, 'dstud%d.%d' % (row, k), tuple(DRUM_C + (x, 0, 0) + e * BELT_R), tuple(e), (1, 0, 0), 11.0, DRUM_R - BELT_R, MAG, 'stud', g, density=.5, sink=.5)
    for sgn in (1, -1):
        rev(ch, 'cone%+d' % sgn, cone_profile(), DRUM_C, (sgn, 0, 0), MAG, 'cone', g, ref=(0, 1, 0), nseg=30, density=1.5, kink=.8)
        pit(ch, sgn)
    (z0, z1), nhw, (y0, y1) = NECK['z'], NECK['hw'], NECK['y']
    S.yplate(ch, 'neck', S.rrect_loop(z1 - z0, 2 * nhw, 2.5, cx=(z0 + z1) / 2, cy=0.0), y0, y1, MAG, 'neck', g, b_bottom=0.0, b_top=.8, density=.6)


# ============================================================================================ charging handle (amp knob) and bolt (Bolt slot)
KNOB_S0 = RHW + 6.0
KNOB_LEN = 22.0


def bolt(ch):
    g = 'action'; cz, cy = D.CHARGING[2], D.CHARGING[1]
    S.zsolid(ch, 'bolt', [(11.0, 62.0), (11.0, 86.0), (-11.0, 86.0), (-11.0, 62.0)], [2.0] * 4, 112.0, 222.0, BOLT, 'boltsteel', g, b0=1.0, b1=1.0, density=.5,
             face_holes={0: [dict(loop=S.rrect_loop(4.0, 70.0, 1.6, cx=12.0, cy=158.0), depth=1.6, b=.3)]})
    S.zsolid(ch, 'bolthead', [(10.0, 40.0), (10.0, 62.5), (-10.0, 62.5), (-10.0, 40.0)], [3.0] * 4, 112.0, 178.0, BOLT, 'boltsteel', g, b0=.8, b1=1.0, density=.5,
             face_holes={0: [dict(loop=S.rrect_loop(3.2, 20.0, 1.2, cx=8.0, cy=158.0), depth=1.8, b=.3)]})
    S.revolve(ch, 'stem', [(10.0, 4.5), (KNOB_S0 + 1.0, 4.5), (KNOB_S0 + 1.0, 6.5), (KNOB_S0 + 2.0, 6.5)], (0.0, cy, cz), (-1, 0, 0), BOLT, 'steel', g, nseg=14,
              density=.5)
    # a big skirted amp knob: skirt, fluted body (flutes in the paint), domed cap
    s0 = KNOB_S0
    prof = [(s0 + 1.5, 7.0), (s0 + 2.0, 12.6), (s0 + 3.0, 13.4), (s0 + 5.4, 13.4), (s0 + 6.2, 11.6), (s0 + 7.0, 10.6), (s0 + 18.5, 10.0), (s0 + 20.0, 9.0),
            (s0 + 21.4, 6.5), (s0 + 22.0, 0.0)]
    S.revolve(ch, 'knob', prof, (0.0, cy, cz), (-1, 0, 0), BOLT, 'knob', g, nseg=20, density=1.2)


# ============================================================================================ texel budget and build
def _n(*prefixes): return lambda c: c.name.startswith(prefixes)


DENSITY = [
    (_n('bolt.f0', 'bolt.r0', 'bolt.r1', 'bolthead.f0', 'bolthead.end1', 'bolthead.r0', 'bolthead.r1'), 1.6), (_n('portframe'), 1.2), (_n('bolt.f2'), 1.2),
    (_n('rec.in', 'wall', 'bore', 'neck.c0', 'shroud.in'), .2), (_n('shell'), .5), (_n('bolt.', 'bolthead.'), .5),
    (_n('shroud.f5', 'shroud.f6', 'shroud.f7', 'shroud.r5', 'shroud.r6', 'shroud.r7'), .25), (_n('barrel'), .45),
    (_n('rec.f0.slot', 'rec.f4.slot'), .9), (_n('rec.f0', 'rec.f4'), 2.1), (_n('rec.f2'), 1.1), (_n('rec.f6'), .5), (_n('rec'), 1.0), (_n('endplate'), .6),
    (_n('rib', 'post'), .6), (_n('ring', 'bead'), .6),
    (_n('shroud'), 1.05), (_n('fore'), 1.1), (_n('rail', 'clamp'), .7), (_n('muzzle'), 1.0),
    (_n('housing', 'collar'), .7), (_n('guard', 'trigger'), .85), (_n('pin'), .4),
    (_n('gripcap'), .6), (_n('grip'), .8), (_n('cable', 'strain'), .9), (_n('plug'), .9),
    (_n('stock.h'), .9), (_n('stock.c0', 'stock.c1'), 1.3), (_n('stock'), 1.0), (_n('pad', 'foot'), .6), (_n('dishrim', 'handle', 'dishrivet'), .8),
    (_n('belt.band'), 1.0), (_n('belt'), 1.5), (_n('stud', 'rivet', 'buckle'), .5),
    (_n('corner', 'heel'), .7),
    (_n('cone'), 1.3), (_n('dstud'), .5), (_n('pit'), 1.15), (_n('neck'), .6),
    (_n('stem'), .6), (_n('knob'), 1.3), (_n('bolt'), .5),
]


def build():
    ch = []
    receiver(ch); sights(ch); front(ch); lower(ch); grip(ch); cable(ch); stock(ch); corners(ch); drum(ch); bolt(ch)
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

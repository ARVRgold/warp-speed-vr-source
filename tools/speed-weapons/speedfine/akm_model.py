"""AKM VIGIL: an original 7.62 rifle for SPEED's `akm` slot, built as clean separate solids (millimetres, model space).

Design: ~/ashfall/campaign/speed/weapons/akm/DESIGN.md. Datums: akm_datums.py. Three rigid groups:
  body  (akm#0)  receiver, cover, rivets, pins, selector, guard, trigger, paddle, grip, stock, butt plate, handguards,
                 gas tube and block, sights, barrel, cleaning rod, bell brake
  mag   (akm#1)  the complete curved magazine (the game copies it into the offered and held magazine)
  bolt  (akm#2)  charging knob and stem, carrier, bolt head (moves back with the game's BoltTravel)
"""
import numpy as np
from fine import kit
from . import shapes as S
from . import akm_datums as D

BODY, MAG, BOLT = 'akm#0', 'akm#1', 'akm#2'
ART_OFFSET = {'akm': (0, 0, 0)}
EMPTY_SLOTS = []
GROUPS = ('body', 'mag', 'bolt')

BORE_Y = D.BORE_Y
REC_Z = (-62.0, 230.0)
REC_HALF = 19.5
REC_BOT = 8.0
COVER_LIP = 70.5
OPEN_Z = (113.0, 206.0)          # magazine opening in the receiver floor
OPEN_HALF = 16.0
KNOB = (48.0, 62.0, 214.0)       # turned knob: axis x, outer face x 53.8
SLOT_PORT = [(106, 56), (225, 56), (225, 67), (206, 67), (206, 70), (132, 70), (132, 67), (106, 67)]   # (z, y): slot + port, one opening
SLOT_PORT_R = [2.5, 2.5, 2.5, 1.5, 2.5, 2.5, 1.5, 2.5]
# coffin cartouche on each flank (z, y): foot at the rear, shoulders, head toward the muzzle
COFFIN = [(-42.0, 28.5), (66.0, 18.0), (100.0, 24.5), (100.0, 48.5), (66.0, 55.0), (-42.0, 44.5)]
COFFIN_R = [3.0, 4.0, 3.0, 3.0, 4.0, 3.0]
WAX_TOP = 95.5
MUZZLE_Z = D.MUZZLE[2]


def F(pts, r, seg=1.5):
    return S.fillet_loop(np.asarray(pts, float), r, seg)


def _face_frame(sec, radii, face):
    """(start point, unit edge direction) of a zsolid face, for converting (z, y) art into the face's (s, z)."""
    cs = S._corners(S.ccw(np.array(sec, float)), radii); a = cs[face][1]; b = cs[(face + 1) % len(cs)][0]
    e = (b - a) / np.linalg.norm(b - a); return a, e


def _to_face(loop_zy, a, e):
    """(z, y) points on a vertical side face -> (s, z) face coordinates."""
    loop_zy = np.asarray(loop_zy, float); s = (loop_zy[:, 1] - a[1]) * e[1]; return np.stack([s, loop_zy[:, 0]], 1)


# ============================================================================================ receiver
REC_SEC = [(REC_HALF, REC_BOT), (REC_HALF, 74.0), (15.0, 88.0), (8.0, 93.0), (-8.0, 93.0), (-15.0, 88.0), (-REC_HALF, 74.0), (-REC_HALF, REC_BOT)]
REC_R = [1.5, 1.0, 6.0, 5.0, 5.0, 6.0, 1.0, 1.5]


def receiver(ch):
    g = 'body'
    aR, eR = _face_frame(REC_SEC, REC_R, 0); aL, eL = _face_frame(REC_SEC, REC_R, 6); aB, eB = _face_frame(REC_SEC, REC_R, 7)
    port = _to_face(F(SLOT_PORT, SLOT_PORT_R, 1.0), aR, eR)
    coffin = F(COFFIN, COFFIN_R, 1.2)
    cof_r = _to_face(coffin, aR, eR); cof_l = _to_face(coffin, aL, eL)
    # bottom face runs from x -19.5 to +19.5 (s = x - aB.x): the magazine opening
    opening = S.rrect_loop(2 * OPEN_HALF, OPEN_Z[1] - OPEN_Z[0], 3.0, cx=0 - aB[0] * eB[0], cy=(OPEN_Z[0] + OPEN_Z[1]) / 2)
    S.zsolid(ch, 'rec', REC_SEC, REC_R, REC_Z[0], REC_Z[1], BODY, 'rec', g, b0=.9, b1=.9,
             face_holes={0: [dict(loop=port, depth=30.0, b=.9, material='rec_in', floor_material='cavity'),
                             dict(loop=cof_r, depth=.9, b=.45, floor_material='engr', density=3.2)],
                         6: [dict(loop=cof_l, depth=.9, b=.45, floor_material='engr', density=3.2)],
                         7: [dict(loop=opening, depth=34.0, b=1.0, material='rec_in', floor_material='cavity')]},
             face_density={0: 1.4, 6: 1.4, 7: .7, 3: .9}, density=1.0)
    # top cover: a pressed shell over the receiver top with a lip at y 70.5 and two pressed grooves on its shoulders
    cov = [(20.5, COVER_LIP), (20.5, 76.0), (15.6, 90.6), (8.4, 95.5), (-8.4, 95.5), (-15.6, 90.6), (-20.5, 76.0), (-20.5, COVER_LIP)]
    cr = [.8, 3.0, 6.0, 5.0, 5.0, 6.0, 3.0, .8]
    groove = lambda f: [dict(loop=S.rrect_loop(3.2, 200.0, 1.5, cx=_face_len(cov, cr, f) / 2, cy=84.0), depth=.8, b=.4)]  # noqa: E731
    S.zsolid(ch, 'cover', cov, cr, -58.0, 200.0, BODY, 'rec', g, b0=.7, b1=.7, face_holes={1: groove(1), 5: groove(5)}, density=1.0,
             face_density={7: .15})
    # cover latch button at the rear
    S.revolve(ch, 'latch', [(0, 0), (0, 6.5), (-5.0, 6.5), (-6.2, 5.0), (-6.4, 0)], (0, 80.0, -57.0), (0, 0, 1), BODY, 'steel_dark', g, nseg=20, density=1.0)
    # chamber mouth on the front wall of the port pocket
    S.disc(ch, 'chamber.face', (0, BORE_Y, 229.6), (0, 0, -1), 8.0, BODY, 'rec_in', g, r_in=4.2, density=.4)
    # rivets: front trunnion triangle, rear trunnion pair; trigger and hammer pins
    for sgn in (1, -1):
        for k, (z, y, r) in enumerate(((204.0, 16.0, 3.2), (218.0, 27.0, 3.2), (204.0, 38.0, 3.2), (-54.0, 22.0, 3.0), (-54.0, 50.0, 3.0))):
            rivet(ch, 'rivet%+d.%d' % (sgn, k), sgn, z, y, r)
        for k, (z, y) in enumerate(((20.0, 13.5), (46.0, 13.5))):
            S.revolve(ch, 'pin%+d.%d' % (sgn, k), [(-.6, 0), (-.6, 3.0), (.6, 3.0), (1.0, 2.4), (1.0, 0)], (sgn * REC_HALF, y, z), (sgn, 0, 0), BODY, 'steel', g,
                      nseg=14, density=1.0)
    # selector lever (right): a long pressed lever from a pivot boss at the rear, a finger tab at the front
    lever = F([(-53, 58), (-40, 58.5), (74, 62.5), (81, 55), (90, 53), (93, 58), (88, 68.5), (-40, 70), (-53, 70)], [5, 8, 3, 3, 3, 3, 3, 8, 5])
    S.xplate(ch, 'selector', lever, REC_HALF - .3, REC_HALF + 2.2, BODY, 'steel_dark', g, b_left=0, b_right=.8, density=1.2)
    S.revolve(ch, 'selector.boss', [(0, 0), (0, 6.2), (1.4, 6.2), (2.2, 5.2), (2.6, 0)], (REC_HALF + 2.0, 64.0, -46.5), (1, 0, 0), BODY, 'steel_dark', g, nseg=24, density=1.2)


def _face_len(sec, radii, face):
    cs = S._corners(S.ccw(np.array(sec, float)), radii); a = cs[face][1]; b = cs[(face + 1) % len(cs)][0]; return float(np.linalg.norm(b - a))


def rivet(ch, name, sgn, z, y, r):
    S.revolve(ch, name, [(-.6, 0), (-.6, r), (.25, r), (.9, .78 * r), (1.35, .42 * r), (1.5, 0)], (sgn * REC_HALF, y, z), (sgn, 0, 0), BODY, 'rivet', 'body',
              nseg=14, density=1.0)


# ============================================================================================ lower group
def lower(ch):
    g = 'body'
    guard = F([(0, 9), (6, -28), (16, -33), (88, -33), (98, -26), (100, 9)], [2, 8, 5, 6, 3, 2])
    ghole = F([(12, 4), (16, -24), (22, -27.5), (82, -27.5), (90, -22), (92, 4)], [2, 5, 3, 4, 2, 2])
    S.xplate(ch, 'guard', guard, -5.5, 5.5, BODY, 'steel_dark', g, b_left=1.4, b_right=1.4, through=[dict(loop=ghole, b=1.0)], density=1.1)
    trig = F([(36, 9), (46, 9), (49, -4), (48, -15), (44, -23), (40, -21.5), (42.5, -12), (40.5, -2)], [1.5, 1.5, 6, 6, 2.5, 2, 6, 4])
    S.xplate(ch, 'trigger', trig, -3.0, 3.0, BODY, 'steel_dark', g, b_left=1.0, b_right=1.0, density=1.3)
    paddle = F([(101.5, 9), (112, 9), (113, -4), (110, -19), (104, -21), (101.5, -9)], [1.5, 1.5, 3, 4, 3, 3])
    S.xplate(ch, 'paddle', paddle, -8.5, 8.5, BODY, 'gilt', g, b_left=1.0, b_right=1.0, density=1.4,
             right=[dict(loop=S.rrect_loop(4.0, 13.0, 1.5, 107.0, -9.0), depth=.7, b=.35)], left=[dict(loop=S.rrect_loop(4.0, 13.0, 1.5, 107.0, -9.0), depth=.7, b=.35)])


def grip_back(y): return -42.0 + .27 * (y + 10.0)
def grip_front(y): return -2.0 + .24 * (y + 20.0)


GRIP_Y = (10.0, -118.0)


def grip(ch):
    y0, y1 = GRIP_Y
    def halfw(y): return 13.6 + 2.2 * np.exp(-((y + 72) / 28) ** 2) + 1.4 * np.clip((-106 - y) / 12, 0, 1) ** 1.5
    def sec(V, T):
        y = y0 + V * (y1 - y0); zb, zf = grip_back(y), grip_front(y)
        swell = 2.2 * np.exp(-((y + 66) / 26) ** 2)                               # palm swell on the back
        ridge = 3.2 * np.exp(-((y + 47) / 7.5) ** 2) + 1.2 * np.clip((-108 - y) / 10, 0, 1)   # finger ridge, flared heel
        zf = zf + ridge
        zc = (zb - swell + zf) / 2; hd = (zf - zb + swell) / 2
        a, b = S.superellipse(T, halfw(y), hd, 2.6)
        return np.stack([a, y + 0 * a, zc + b], -1)
    vs = np.r_[np.linspace(0, .06, 3)[:-1], np.linspace(.06, 1.0, 30)]
    S.loft(ch, 'grip', sec, vs, BODY, 'wood', 'body', nu=40, density=1.15, cap0=False, cap1=False)
    # steel cap under the grip: the bottom section grown 1.2 mm
    T = np.linspace(0, 1, 40, endpoint=False); y = y1; zb, zf = grip_back(y), grip_front(y); zc = (zb + zf) / 2
    a, b = S.superellipse(T, halfw(y) + 1.2, (zf - zb) / 2 + 1.2, 2.6)
    S.yplate(ch, 'gripcap', np.stack([zc + b, a], 1), y1 - 5.5, y1 + .4, BODY, 'steel_dark', 'body', b_bottom=1.6, b_top=.4, density=1.0)


# ============================================================================================ stock
STOCK_OUT = [(-52, 4), (-52, 74), (-120, 42), (-162, 37), (-214, 52), (-350, 50), (-350, -60), (-162, -15), (-112, -7)]
STOCK_R = [7, 7, 26, 30, 30, 9, 9, 40, 30]


def stock(ch):
    g = 'body'
    S.xplate(ch, 'stock', F(STOCK_OUT, STOCK_R), -19.0, 19.0, BODY, 'wood', g, b_left=5.5, b_right=5.5, density=1.25, rim_density=.9)
    S.xplate(ch, 'buttplate', F([(-349, -63), (-349, 53), (-361, 53), (-361, -63)], [3, 3, 6, 6]), -20.5, 20.5, BODY, 'steel_dark', g,
             b_left=2.0, b_right=2.0, density=.8)
    # rear sling swivel under the toe line (left side), a loop of steel wire
    t = np.linspace(0, 2 * np.pi, 40); path = np.stack([-19.0 - 1.0 + 0 * t, -46 + 7 * np.sin(t), -300 + 11 * np.cos(t)], 1)
    path[:, 0] = -21.5
    sec = np.stack([1.5 * np.cos(np.linspace(0, 2 * np.pi, 9)), 1.5 * np.sin(np.linspace(0, 2 * np.pi, 9))], 1)
    from .mk18_model import sweep3
    ch.append(sweep3('swivel', path, sec, BODY, 'steel_dark', g))
    S.xplate(ch, 'swivel.base', F([(-312, -52), (-288, -52), (-288, -40), (-312, -40)], 4), -22.0, -18.5, BODY, 'steel_dark', g, b_left=.8, b_right=0, density=1.0)


# ============================================================================================ fore-end, barrel, sights, muzzle
HG_Z = (234.0, 440.0)


def handguards(ch):
    g = 'body'
    z0, z1 = HG_Z
    def halfw(z):
        return 22.0 + 3.0 * np.exp(-((z - 330) / 60) ** 2) - 1.5 * np.clip((z - 410) / 30, 0, 1)
    def bot(z): return 6.0 + 5.0 * (1 - np.clip((z - z0) / 22, 0, 1)) ** 2 + 11.0 * np.clip((z - 392) / (z1 - 392), 0, 1) ** 1.6
    def sec(V, T):
        z = z0 + V * (z1 - z0); top = 60.0; bo = bot(z); a, b = S.superellipse(T, halfw(z), (top - bo) / 2, 2.8)
        return np.stack([a, (top + bo) / 2 + b, z + 0 * a], -1)
    vs = np.linspace(0, 1, 30)
    S.loft(ch, 'hg', sec, vs, BODY, 'wood', g, nu=44, density=1.3, cap0=True, cap1=True)
    # steel ferrules at both ends of the lower handguard
    for nm, za, zb in (('ferrule.r', 228.0, 236.0), ('ferrule.f', 437.0, 449.0)):
        S.zsolid(ch, nm, [(23.5, 4.5), (23.5, 50.0), (17.0, 62.0), (-17.0, 62.0), (-23.5, 50.0), (-23.5, 4.5)], [3, 8, 4, 4, 8, 3], za, zb, BODY, 'steel_dark', g,
                 b0=1.0, b1=1.0, density=.8)
    # upper handguard over the gas tube with three vent pockets each side
    usec = [(17.0, 61.0), (17.0, 83.0), (10.0, 95.0), (-10.0, 95.0), (-17.0, 83.0), (-17.0, 61.0)]; ur = [3.0, 6.0, 7.0, 7.0, 6.0, 3.0]
    aR, eR = _face_frame(usec, ur, 0); aL, eL = _face_frame(usec, ur, 4)
    vent = lambda a, e: [dict(loop=_to_face(S.slot_loop(30.0, 8.0, z, 72.5, 0), a, e), depth=4.0, b=.8, floor_material='cavity') for z in (308.0, 356.0, 404.0)]  # noqa: E731
    S.zsolid(ch, 'uhg', usec, ur, 270.0, 444.0, BODY, 'wood', g, b0=2.5, b1=2.5, face_holes={0: vent(aR, eR), 4: vent(aL, eL)}, density=1.1, face_density={5: .2})
    S.revolve(ch, 'gastube', [(262, 0), (262, 9.5), (452, 9.5), (452, 0)], (0, 78.0, 0), (0, 0, 1), BODY, 'steel_dark', g, nseg=24, density=.3)
    # rear sight block and leaf on the receiver front
    rs = [(12.0, 58.0), (12.0, 95.0), (8.0, 102.0), (-8.0, 102.0), (-12.0, 95.0), (-12.0, 58.0)]
    S.zsolid(ch, 'rsight', rs, [2, 3, 3, 3, 3, 2], 226.0, 268.0, BODY, 'rec', g, b0=1.2, b1=1.2, density=2.4)
    leaf = F([(232, 100), (292, 100), (292, 104.5), (240, 109), (232, 109)], [1.5, 1.5, 1.5, 3, 1.5])
    S.xplate(ch, 'rsight.leaf', leaf, -7.0, 7.0, BODY, 'steel_dark', g, b_left=.8, b_right=.8, density=1.1)
    # gas block with a front sling loop on the left
    gb = [(12.0, 31.0), (12.0, 84.0), (8.0, 91.0), (-8.0, 91.0), (-12.0, 84.0), (-12.0, 31.0)]
    S.zsolid(ch, 'gasblock', gb, [3, 4, 5, 5, 4, 3], 449.0, 482.0, BODY, 'rec', g, b0=1.5, b1=1.5, density=2.4)
    # barrel
    S.revolve(ch, 'barrel.hidden', [(228, 0), (228, 10.5), (452, 10.5), (452, 9.2)], (0, BORE_Y, 0), (0, 0, 1), BODY, 'barrel', g, nseg=24, density=.2)
    S.revolve(ch, 'barrel', [(480, 9.2), (652, 8.6), (702, 8.4), (702, 0)], (0, BORE_Y, 0), (0, 0, 1), BODY, 'barrel', g, nseg=28, density=.9)
    # cleaning rod under the barrel, T head under the front sight
    S.revolve(ch, 'rod', [(482, 0), (482, 2.8), (690, 2.8), (690, 0)], (0, 27.0, 0), (0, 0, 1), BODY, 'steel', g, nseg=10, density=.6)
    S.revolve(ch, 'rod.head', [(688, 0), (688, 5.2), (696, 5.2), (697, 4.2), (697, 0)], (0, 27.0, 0), (0, 0, 1), BODY, 'steel', g, nseg=14, density=.8)
    # front sight block with a hooded post
    fs = [(10.0, 22.0), (10.5, 52.0), (7.0, 60.0), (-7.0, 60.0), (-10.5, 52.0), (-10.0, 22.0)]
    S.zsolid(ch, 'fsight', fs, [5, 4, 3, 3, 4, 5], 652.0, 700.0, BODY, 'rec', g, b0=1.2, b1=1.2, density=2.4)
    # a round hood (a halo) on a neck, the post standing inside it
    S.zplate(ch, 'fsight.neck', F([(-6.5, 57), (6.5, 57), (5.0, 76), (-5.0, 76)], [1.5, 1.5, 2, 2]), 664.0, 690.0, BODY, 'rec', g, b_rear=1.0, b_front=1.0, density=1.0)
    hood = S.circle_loop(13.0, 0.0, 88.0, seg=1.0); inner = S.circle_loop(10.0, 0.0, 88.0, seg=1.0)
    S.zplate(ch, 'fsight.hood', hood, 667.0, 685.0, BODY, 'rec', g, b_rear=1.0, b_front=1.0, through=[dict(loop=inner, b=.8)], density=1.2)
    S.xplate(ch, 'fsight.post', F([(672, 70), (681, 70), (679.5, 96), (673.5, 96)], [1, 1, 1, 1]), -1.6, 1.6, BODY, 'steel_dark', g, b_left=.5, b_right=.5, density=1.1)
    bell(ch)


def bell(ch):
    """A small flared funeral-bell brake: collar, bead ring, waist, the flared bell with a rolled lip, dark bore inside."""
    g = 'body'
    prof = [(700, 9.0), (700, 11.2), (705, 11.2), (706.5, 12.3), (708, 11.2), (710, 10.6), (713, 12.6), (716, 13.8), (719, 13.9), (722, 13.2), (727, 12.8),
            (733, 13.3), (740, 14.6), (747, 16.4), (752, 18.2), (755, 19.4), (757.5, 19.6), (759.5, 19.0), (760, 17.8), (759.6, 15.4), (756, 14.4), (748, 12.6),
            (738, 10.2), (726, 7.6), (718, 6.0)]
    S.revolve(ch, 'bell', prof, (0, BORE_Y, 0), (0, 0, 1), BODY, 'bronze', g, nseg=40, density=1.2, crisp=.05)
    S.disc(ch, 'bell.bore', (0, BORE_Y, 716.0), (0, 0, 1), 6.2, BODY, 'cavity', g, density=.3)


# ============================================================================================ magazine (akm#1)
MAG_U = 230.0
MAG_TOP_Y = 39.2


def mag_zc(u): return 155.0 + .08 * u + .00115 * u * u
def mag_dz(u): return .08 + .0023 * u


def mag_frame(u):
    """Centre point and the forward normal (in the y-z plane) of the magazine section at drop u."""
    c = np.stack([np.zeros_like(u), MAG_TOP_Y - u, mag_zc(u)], -1); d = mag_dz(u)
    nrm = np.stack([np.zeros_like(u), d, np.ones_like(u)], -1) / np.sqrt(1 + d * d)[..., None]
    return c, nrm


def magazine(ch):
    g = 'mag'
    def halfw(u): return 13.4 + 1.0 * np.clip(u / 120, 0, 1)
    def halfd(u): return 31.0 + 3.5 * np.clip(u / MAG_U, 0, 1)
    def sec(V, T):
        u = V * MAG_U; a, b = S.superellipse(T, halfw(u), halfd(u), 5.0)
        # two pressed ribs down each flank
        rib = sum(.9 * np.exp(-((b - b0) / 2.4) ** 2) for b0 in (-12.0, 12.0)) * smoothish(u)
        a = a + np.sign(a) * rib * (np.abs(a) > .7 * halfw(u))
        c, n = mag_frame(u + 0 * a)
        return c + a[..., None] * np.array([1.0, 0, 0]) + b[..., None] * n
    vs = np.linspace(0, 1, 36)
    S.loft(ch, 'mag.body', sec, vs, MAG, 'magsteel', g, nu=60, density=1.0, cap0=True, cap1=False, cap_material='follower')
    # base plate, perpendicular to the curve at the bottom, with a lip forward
    c, n = mag_frame(np.array(MAG_U)); t = np.array([0, -1.0, mag_dz(MAG_U)]); t /= np.linalg.norm(t)
    hd = halfd(MAG_U); outline = F([(-16.2, -hd - 1.5), (16.2, -hd - 1.5), (16.2, hd + 5.5), (-16.2, hd + 5.5)], [3, 3, 4, 4])
    S.plate(ch, 'mag.base', c, (1, 0, 0), n, outline, -1.0, 6.0, MAG, 'gilt', g, b0=1.0, b1=2.2, density=1.1)
    # rock-in lug at the front of the top, latch lug at the rear
    S.xplate(ch, 'mag.lugf', F([(184.5, 29), (194.5, 30), (195.5, 39.5), (184.5, 40.5)], [1, 1.5, 1.5, 1]), -6.0, 6.0, MAG, 'magsteel', g, b_left=.8, b_right=.8, density=1.0)
    S.xplate(ch, 'mag.lugr', F([(117.0, 17), (127.0, 17), (127.0, 30), (117.0, 30)], [1.5, 1, 1, 1.5]), -8.0, 8.0, MAG, 'magsteel', g, b_left=.8, b_right=.8, density=1.0)
    # feed lips and the top round (7.62 x 39 case, copper-jacketed bullet)
    for sgn in (1, -1):
        x0, x1 = (8.5, 13.6) if sgn > 0 else (-13.6, -8.5)
        S.xplate(ch, 'mag.lip%+d' % sgn, F([(128, 37.5), (178, 37.5), (172, 44.5), (132, 44.5)], [1, 2, 2, 1.5]), x0, x1, MAG, 'lips', g, b_left=.6, b_right=.6, density=1.0)
    y_r = 41.0
    S.revolve(ch, 'round.case', [(130, 0), (130, 4.6), (131.2, 5.6), (133.5, 5.6), (134.5, 5.0), (136, 5.65), (158, 5.3), (164, 4.1), (169, 4.05)], (0, y_r, 0), (0, 0, 1),
              MAG, 'brass', g, nseg=24, density=1.0)
    S.revolve(ch, 'round.bullet', [(169, 4.05), (172, 4.0), (179, 3.4), (184, 2.2), (187, .6), (187.4, 0)], (0, y_r, 0), (0, 0, 1), MAG, 'copper', g, nseg=24, density=1.0)


def smoothish(u): return np.clip((u - 10) / 18, 0, 1) * np.clip((MAG_U - 6 - u) / 14, 0, 1)


def slot_anchors(charts):
    """One never-drawn anchor point that puts the magazine mesh's bounds centre on the game's magazine home."""
    P = np.vstack([c.P for c in charts if c.part == MAG]) * 1000; lo, hi = P.min(0), P.max(0); home = np.array(D.MAG_HOME)
    a = (lo + hi) / 2
    for k in (1, 2):
        if (lo[k] + hi[k]) / 2 > home[k]: a[k] = 2 * home[k] - hi[k]
        else: a[k] = 2 * home[k] - lo[k]
    a[0] = 0.0
    # keep the anchor's y inside the mesh y range when only z needs it
    return {('akm', 1): [a]}


# ============================================================================================ charging handle and carrier (akm#2)
def bolt_group(ch):
    g = 'bolt'; kx, ky, kz = KNOB
    S.revolve(ch, 'knob', [(31.0, 0), (31.0, 4.0), (37.0, 4.0), (40.5, 5.2), (45.0, 7.0), (49.5, 7.6), (52.4, 6.6), (53.6, 4.2), (53.8, 0)], (0, ky, kz), (1, 0, 0),
              BOLT, 'gilt', g, nseg=24, density=1.6)
    S.xplate(ch, 'knob.stem', F([(kz - 5, ky - 3.8), (kz + 5, ky - 3.8), (kz + 5, ky + 3.8), (kz - 5, ky + 3.8)], 1.5), 10.0, 32.0, BOLT, 'carrier', g,
             b_left=.5, b_right=.5, density=1.0)
    carrier = F([(60, 56.5), (232, 56.5), (232, 71), (60, 71)], 2.5)
    S.xplate(ch, 'carrier', carrier, -8.0, 14.0, BOLT, 'carrier', g, b_left=.8, b_right=1.2, density=1.0,
             right=[dict(loop=S.rrect_loop(70, 4.0, 1.8, 170, 63.5), depth=1.4, b=.4, floor_material='carrier_dark')])
    S.revolve(ch, 'bolthead', [(196, 0), (196, 9.0), (236, 9.0), (238, 7.0), (238, 0)], (0, 50.0, 0), (0, 0, 1), BOLT, 'carrier', g, nseg=24, density=.8)


# ============================================================================================ texel budget
def _n(*prefixes): return lambda c: c.name.startswith(prefixes)


DENSITY = [
    (_n('rec.f0.p1.floor', 'rec.f6.p0.floor'), 3.4),
    (_n('rec.f7.p0', 'rec.f0.p0'), .3), (_n('cover.f7'), .15),
    (_n('rec.f0', 'rec.f6'), 1.4), (_n('cover'), 1.25),
    (_n('barrel.hidden', 'gastube', 'bolthead', 'chamber'), .2), (_n('stock.c0', 'stock.c1'), 1.9), (_n('stock'), 1.0),
    (_n('hg.cap'), .3), (_n('hg'), 1.6), (_n('uhg'), 1.2), (_n('grip'), 1.15), (_n('mag.body'), 1.0), (_n('knob'), 1.6),
]


# ============================================================================================ build
def build():
    ch = []
    receiver(ch); lower(ch); grip(ch); stock(ch); handguards(ch); magazine(ch); bolt_group(ch)
    seen = {}
    for c in ch:
        k = seen.get(c.name, 0); seen[c.name] = k + 1
        if k: c.name = '%s~%d' % (c.name, k)
    for c in ch:
        for pred, dens in DENSITY:
            if pred(c): c.density = dens; break
    bad = kit.validate(ch)
    if bad: raise ValueError('inside-out or empty charts: %s' % bad[:12])
    return ch

"""SPR SWARM: an original AR-pattern designated marksman rifle for SPEED, built as clean solids (model mm).

Design: ~/ashfall/campaign/speed/weapons/spr/DESIGN.md. Datums: spr_datums.py. Rigid groups:
  body  (spr#0)  upper, rail, port, forward assist, lower, well, guard, trigger, controls, grip, receiver ring, stock,
                 pad, handguard, barrel, suppressor, folded bipod
  mag   (spr#5)  the complete magazine (the game copies it into the offered and held magazine)
  bolt  (spr#6)  AR T-charging handle, stem and bolt carrier (moves back with the game's BoltTravel)
Slots spr#1..#4 are emptied so the source body never shows. The spr-scope art is deliberately absent from the
skinbin: the game keeps its own scope, mounts and glass (see spr_datums.py).
"""
import numpy as np
from fine import kit
from . import shapes as S
from . import spr_datums as D

BODY, MAG, BOLT = 'spr#0', 'spr#5', 'spr#6'
ART_OFFSET = {'spr': (0, 0, 0), 'spr-scope': (0, 0, 0)}
EMPTY_SLOTS = ['spr#%d' % i for i in range(1, 5)]
GROUPS = ('body', 'mag', 'bolt')

BORE_Y = D.BORE_Y
RAIL_BASE, RAIL_MID, RAIL_TOP = 61.5, 65.2, D.SCOPE_MOUNT_FOOT_Y
UPPER_TOP = 61.5
PARTING = 23.5
UP_HALF = 20.5
LOW_HALF = 19.5
WELL_HALF = 14.4
WELL_Z = (70.5, 131.5)
UPPER_Z = (-45.0, 150.0)
HG_Z = (150.0, 470.0)
CAN_Z = (524.0, D.MUZZLE[2])
CAN_R = 18.5
STOCK_Z = (-210.0, -69.0)
PAD_Z = -222.0
PORT_Z = (22.0, 68.0)
CARRIER_Z = (-40.0, 66.0)
MAG_X = D.MAG_HOME[0]
MAG_TOP, MAG_BOT = 25.1, -143.7
MAG_ZTOP = 100.0
# Engraved panel pockets (z0, z1, y0, y1) per face; the paint draws a canvas on each floor.
UP_PANEL_L = (-38.0, 144.0, 27.5, 51.5)
UP_PANEL_RA = (-38.0, 16.0, 27.5, 51.5)
UP_PANEL_RB = (74.0, 144.0, 27.5, 51.5)
LOW_PANEL = (74.0, 142.0, -40.0, 17.0)
HG_PANEL = (160.0, 462.0, 13.5, 51.5)


def F(pts, r, seg=1.5):
    return S.fillet_loop(np.asarray(pts, float), r, seg)


def face_start(sec, radii, face):
    return S._corners(S.ccw(np.array(sec, float)), radii)[face][1]


# ============================================================================================ upper receiver
UPPER_SEC = [(UP_HALF, PARTING), (UP_HALF, 56), (16, UPPER_TOP), (-16, UPPER_TOP), (-UP_HALF, 56), (-UP_HALF, PARTING)]
UPPER_R = [1.6, 2.4, 2.4, 2.4, 2.4, 1.6]


def upper(ch):
    g = 'body'
    r0 = face_start(UPPER_SEC, UPPER_R, 0)[1]; l0 = face_start(UPPER_SEC, UPPER_R, 4)[1]
    s_r = lambda y: y - r0      # noqa: E731  face 0 (right) runs up from its start
    s_l = lambda y: l0 - y      # noqa: E731  face 4 (left) runs down
    def pocket(panel, sfun, name):
        z0, z1, y0, y1 = panel
        loop = S.rrect_loop(y1 - y0, z1 - z0, 5.0, cx=(sfun(y0) + sfun(y1)) / 2, cy=(z0 + z1) / 2)
        return dict(loop=loop, depth=.9, b=.6, floor_material='panel', tag=name)
    port = S.rrect_loop(17.0, PORT_Z[1] - PORT_Z[0], 4.0, cx=s_r(43.5), cy=np.mean(PORT_Z))
    S.zsolid(ch, 'upper', UPPER_SEC, UPPER_R, UPPER_Z[0], UPPER_Z[1], BODY, 'metal', g, b0=1.6, b1=1.0,
             face_holes={0: [dict(loop=port, depth=20.0, b=.9, material='metal_in', floor_material='cavity'),
                             pocket(UP_PANEL_RA, s_r, 'ra'), pocket(UP_PANEL_RB, s_r, 'rb')],
                         4: [pocket(UP_PANEL_L, s_l, 'l')]},
             face_density={0: 1.4, 4: 1.4, 1: .8, 2: .6, 3: .8, 5: .4}, density=1.0)
    rail(ch, 'rail', 18.0, HG_Z[1] - 2.0)
    # brass deflector behind the port, forward assist button
    S.xplate(ch, 'deflector', F([(4, 50), (16, 47), (16, 59), (8, 59)], [2.5, 2.5, 2.5, 3]), UP_HALF - 1, UP_HALF + 5.0, BODY, 'metal', g,
             b_left=0, b_right=1.6, density=1.0)
    S.zsolid(ch, 'fa.boss', [(UP_HALF - 1, 38), (UP_HALF + 5, 40), (UP_HALF + 5, 53), (UP_HALF - 1, 55)], 1.2, -36.0, -14.0, BODY, 'metal', g,
             b0=1.0, b1=1.0, density=.9)
    S.revolve(ch, 'fa.button', [(0, 0), (0, 5.2), (11, 5.2), (12.2, 4.4), (12.2, 0)], (UP_HALF + 2.0, 46.5, -36.0), (0, 0, -1), BODY, 'steel', g,
              nseg=18, density=.9)
    # chamber mouth on the front wall of the port cavity (seen when the handle is racked)
    S.disc(ch, 'chamber.face', (0, BORE_Y, PORT_Z[1] + 4.5), (0, 0, -1), 8.0, BODY, 'steel', g, r_in=4.6, density=.6)
    S.disc(ch, 'chamber.bore', (0, BORE_Y, PORT_Z[1] + 4.45), (0, 0, -1), 4.7, BODY, 'cavity', g, density=.4)
    # receiver ring and castle nut: low enough that the racked handle stem passes over them
    S.revolve(ch, 'ring', [(-56.5, 12.0), (-56.5, 15.6), (-55.5, 16.8), (UPPER_Z[0] - .2, 16.8), (UPPER_Z[0] - .2, 12.0)], (0, BORE_Y, 0), (0, 0, 1),
              BODY, 'metal', g, nseg=36, density=.8)
    S.revolve(ch, 'castlenut', [(-67.0, 12.0), (-67.0, 16.0), (-66.2, 17.0), (-57.8, 17.0), (-57.0, 16.0), (-57.0, 12.0)], (0, BORE_Y, 0), (0, 0, 1),
              BODY, 'steel', g, nseg=32, density=.8)


def rail(ch, name, z0, z1, pitch=10.0, tooth=5.2):
    zs = []; z = z1
    while z - tooth > z0 + 1:
        zs.append((z - tooth, z)); z -= pitch
    top = []
    for k, (a, b) in enumerate(zs):
        top += [(b, RAIL_TOP), (a, RAIL_TOP)]
        nxt = zs[k + 1][1] if k + 1 < len(zs) else None
        if nxt is not None: top += [(a, RAIL_MID), (nxt, RAIL_MID)]
    if zs[-1][0] > z0 + .5: top += [(zs[-1][0], RAIL_MID), (z0, RAIL_MID)]
    loop = S.fillet_loop(np.array([(z0, RAIL_BASE), (z1, RAIL_BASE)] + top, float), .6, seg=.6)
    S.xplate(ch, name, loop, -10.6, 10.6, BODY, 'rail', 'body', b_left=.6, b_right=.6, kind='chamfer', density=.55, max_len=240)


# ============================================================================================ lower receiver
LOWER_SIDE = [(150, PARTING), (-50, PARTING), (-58, 17), (-64, 4), (-52, -6), (-30, -13), (-6, -17), (64, -17), (67, -46), (146, -46), (152, -28)]
LOWER_R = [3.2, 3.2, 6, 7, 9, 10, 4, 3, 3.4, 3.4, 4]


def lower(ch):
    g = 'body'; side = F(LOWER_SIDE, LOWER_R)
    z0, z1, y0, y1 = LOW_PANEL
    well_panel = F([(z0, y0), (z1, y0), (z1, y1), (z0, y1)], 6)
    for sgn, nm in ((1, 'right'), (-1, 'left')):
        x0, x1 = (WELL_HALF, LOW_HALF) if sgn > 0 else (-LOW_HALF, -WELL_HALF)
        pocket = [dict(loop=well_panel, depth=.8, b=.55, floor_material='panel')]
        kw = dict(right=pocket) if sgn > 0 else dict(left=pocket)
        S.xplate(ch, 'lower.%s' % nm, side, x0, x1, BODY, 'metal', g, b_left=2.2 if sgn < 0 else .4, b_right=2.2 if sgn > 0 else .4,
                 density=1.3, rim_density=.9, **kw)
    for c in ch:
        if c.name in ('lower.right.c1', 'lower.left.c0'): c.material = 'metal_in'; c.density = .3
    core = F([(WELL_Z[0], PARTING), (-50, PARTING), (-58, 17), (-64, 4), (-52, -6), (-30, -13), (-6, -17), (64, -17), (67, -46), (WELL_Z[0], -46)],
             [0, 3.2, 6, 7, 9, 10, 4, 3, 0, 0])
    S.xplate(ch, 'lower.core', core, -WELL_HALF - .05, WELL_HALF + .05, BODY, 'metal', g, b_left=0, b_right=0, cap0=False, cap1=False, density=.45)
    for c in ch:
        if c.name.startswith('lower.core.rim'): c.material = 'metal'
    S.xplate(ch, 'lower.wellfront', F([(WELL_Z[1], -46), (150.5, -46), (150.5, PARTING), (WELL_Z[1], PARTING)], [0, 0, 0, 0]), -WELL_HALF - .05,
             WELL_HALF + .05, BODY, 'metal', g, b_left=0, b_right=0, cap0=False, cap1=False, density=.3)
    lip_out = F([(61, -24.0), (140, -24.0), (140, 24.0), (61, 24.0)], [8, 5, 5, 8])
    lip_in = S.rrect_loop(WELL_Z[1] - WELL_Z[0], 2 * WELL_HALF, 3, cx=np.mean(WELL_Z), cy=0)
    S.yplate(ch, 'lower.lip', lip_out, -55.0, -44.0, BODY, 'metal', g, b_bottom=1.5, b_top=4.0, kind='chamfer', through=[dict(loop=lip_in, b=1.4)],
             density=1.0)
    for c in ch:
        if c.name.startswith('lower.lip.h0'): c.material = 'metal_in'
    guard = F([(14, -12), (17, -44), (29, -53), (60, -53), (68, -44), (68, -12)], [3, 9, 5, 6, 3, 3])
    ghole = F([(24, -19), (26, -40), (34, -46), (56, -46), (61, -40), (61, -19)], [2, 6, 3, 5, 3, 2])
    S.xplate(ch, 'guard', guard, -6.5, 6.5, BODY, 'metal', g, b_left=1.8, b_right=1.8, through=[dict(loop=ghole, b=1.2)], density=1.0)
    trig = F([(33, -14), (40, -14), (42, -24), (44, -33), (42, -41), (38.5, -43.5), (36.5, -41.5), (38, -33), (36, -24)], [1.4, 1.4, 5, 7, 5, 2, 1.5, 5, 3])
    S.xplate(ch, 'trigger', trig, -3.0, 3.0, BODY, 'steel', g, b_left=1.0, b_right=1.0, density=1.2)
    for nm, z, y, r in (('pin.rear', -44.0, 13.0, 4.0), ('pin.front', 142.0, 14.0, 4.0), ('pin.trigger', 37.0, -2.0, 2.8), ('pin.hammer', 12.0, 4.0, 2.8)):
        for sgn in (1, -1):
            S.revolve(ch, '%s.%+d' % (nm, sgn), [(-.6, 0), (-.6, r), (.7, r), (1.2, r * .8), (1.2, 0)], (sgn * LOW_HALF, y, z), (sgn, 0, 0), BODY, 'steel', g,
                      nseg=16, density=1.0)
    S.xplate(ch, 'selector.l', F([(-12, 3), (-4, -2), (16, 1), (17, 6), (-2, 15), (-12, 13)], [4, 4, 3, 3, 5, 5]), -LOW_HALF - 2.8, -LOW_HALF + .3, BODY,
             'steel', g, b_left=.9, b_right=0, density=1.2)
    S.xplate(ch, 'selector.r', F([(-11, 3), (0, 1), (2, 10), (-10, 13)], [4, 3, 3, 4]), LOW_HALF - .3, LOW_HALF + 2.0, BODY, 'steel', g, b_left=0, b_right=.8,
             density=1.2)
    S.xplate(ch, 'boltcatch', F([(60, 6), (70, 7), (72, 20), (62, 19)], [2.5, 2.5, 3, 2.5]), -LOW_HALF - 2.2, -LOW_HALF + .3, BODY, 'steel', g,
             b_left=.8, b_right=0, density=1.2)
    S.revolve(ch, 'magcatch.boss', [(-1, 0), (-1, 7.5), (.8, 7.5), (1.3, 6.8), (1.3, 0)], (LOW_HALF, 4.0, 64.0), (1, 0, 0), BODY, 'metal', g, nseg=24,
              density=1.0)
    S.revolve(ch, 'magcatch', [(0, 0), (0, 5.0), (3.6, 5.0), (4.3, 4.2), (4.3, 0)], (LOW_HALF, 4.0, 64.0), (1, 0, 0), BODY, 'brass', g, nseg=22,
              density=1.0)


# ============================================================================================ pistol grip
def grip(ch):
    y0, y1 = -6.0, -100.0
    def back(y): return -16.0 + .55 * (y + 20)
    def front(y):
        base = back(y) + 36.0 + .05 * (y + 20)
        return base + 3.0 * np.exp(-((y + 44) / 6.0) ** 2) - 2.2 * np.exp(-((y + 33) / 7) ** 2) - 1.8 * np.exp(-((y + 66) / 10) ** 2)
    def halfw(y): return 14.2 + 1.6 * np.exp(-((y + 62) / 26) ** 2) + .6 * np.clip((-88 - y) / 10, 0, 1)
    def sec(V, T):
        y = y0 + V * (y1 - y0); zb, zf = back(y), front(y); zc = (zb + zf) / 2; hd = (zf - zb) / 2
        a, b = S.superellipse(T, halfw(y), hd, 2.6)
        return np.stack([a, y + 0 * a, zc + b], -1)
    vs = np.r_[np.linspace(0, .08, 3)[:-1], np.linspace(.08, .97, 26), [.985, 1.0]]
    S.loft(ch, 'grip', sec, vs, BODY, 'grip', 'body', nu=36, density=1.0, cap0=False)


# ============================================================================================ stock
def stock_profile(z):
    t = np.clip((STOCK_Z[1] - z) / (STOCK_Z[1] - STOCK_Z[0]), 0, 1)
    top = 61.0 - 1.5 * t
    bot = 27.0 - 10.0 * t - 81.0 * t ** 2.2
    hw = 17.0 + 3.2 * t
    return top, bot, hw


def stock(ch):
    g = 'body'
    S.revolve(ch, 'tube', [(-75.0, 14.6), (-67.0, 14.6), (-67.0, 0)], (0, BORE_Y, 0), (0, 0, 1), BODY, 'steel', g, nseg=24, density=.3)
    S.revolve(ch, 'endplate', [(-69.5, 12.0), (-69.5, 16.9), (-67.0, 16.9), (-67.0, 12.0)], (0, BORE_Y, 0), (0, 0, 1), BODY, 'steel', g, nseg=32, density=.7)
    def sec(V, T):
        z = STOCK_Z[1] + V * (STOCK_Z[0] - STOCK_Z[1]); top, bot, hw = stock_profile(z)
        a, b = S.superellipse(T, hw, (top - bot) / 2, 2.7)
        return np.stack([a, (top + bot) / 2 + b, z + 0 * a], -1)
    vs = np.linspace(0, 1, 30)
    S.loft(ch, 'stock', sec, vs, BODY, 'stock', g, nu=40, density=1.15)
    top, bot, hw = stock_profile(STOCK_Z[0])
    pad = F([(PAD_Z, bot - 1.5), (STOCK_Z[0] + 1.5, bot), (STOCK_Z[0] + 1.5, top), (PAD_Z, top + .5)], [5.5, 4.5, 4.5, 5.5])
    S.xplate(ch, 'buttpad', pad, -hw - .4, hw + .4, BODY, 'rubber', g, b_left=2.8, b_right=2.8, density=.5)


# ============================================================================================ handguard, barrel, suppressor, bipod
HG_SEC = [(17, 2), (25, 10), (25, 55), (19.5, UPPER_TOP), (-19.5, UPPER_TOP), (-25, 55), (-25, 10), (-17, 2)]
HG_R = [3.0, 3.0, 3.0, 2.4, 2.4, 3.0, 3.0, 3.0]


def handguard(ch):
    g = 'body'
    r1 = face_start(HG_SEC, HG_R, 1)[1]; l5 = face_start(HG_SEC, HG_R, 5)[1]
    z0, z1, y0, y1 = HG_PANEL
    pan_r = dict(loop=S.rrect_loop(y1 - y0, z1 - z0, 6.0, cx=(y0 + y1) / 2 - r1, cy=(z0 + z1) / 2), depth=1.0, b=.6, floor_material='panel')
    pan_l = dict(loop=S.rrect_loop(y1 - y0, z1 - z0, 6.0, cx=l5 - (y0 + y1) / 2, cy=(z0 + z1) / 2), depth=1.0, b=.6, floor_material='panel')
    cham = np.linalg.norm(np.subtract(HG_SEC[1], HG_SEC[0])) - 2 * HG_R[0] * .414
    vents = [dict(loop=S.slot_loop(48.0, 4.6, cham / 2, z, 90), depth=4.0, b=.5, material='metal_in', floor_material='cavity')
             for z in (196.0, 262.0, 328.0, 394.0)]
    S.zsolid(ch, 'hg', HG_SEC, HG_R, HG_Z[0], HG_Z[1], BODY, 'metal', g, b0=1.2, b1=2.0,
             face_holes={1: [pan_r], 5: [pan_l], 0: vents, 6: vents},
             face_density={1: 1.0, 5: 1.0, 0: .7, 6: .7, 7: .55, 2: .5, 4: .5, 3: .4}, density=.8)
    # barrel nut collar behind the handguard, front cap ring
    S.revolve(ch, 'hg.collar', [(HG_Z[0] - 2.0, 16.0), (HG_Z[0] - 2.0, 18.5), (HG_Z[0] + .5, 18.5), (HG_Z[0] + .5, 16.0)], (0, BORE_Y, 0), (0, 0, 1), BODY,
              'steel', g, nseg=28, density=.5)
    S.revolve(ch, 'hg.cap', [(HG_Z[1] - .5, 0), (HG_Z[1] - .5, 14.0), (HG_Z[1] + 2.5, 14.0), (HG_Z[1] + 3.5, 12.0), (HG_Z[1] + 3.5, 0)], (0, BORE_Y, 0),
              (0, 0, 1), BODY, 'steel', g, nseg=28, density=.5)
    S.revolve(ch, 'barrel', [(HG_Z[1] + 3.0, 9.5), (CAN_Z[0] + 2.0, 9.5), (CAN_Z[0] + 2.0, 0)], (0, BORE_Y, 0), (0, 0, 1), BODY, 'barrel', g, nseg=24,
              density=.7)
    suppressor(ch); bipod(ch)


def suppressor(ch):
    g = 'body'; za, zb = CAN_Z; R = CAN_R
    S.revolve(ch, 'can.rear', [(za, 0), (za, 13.0), (za + 2.0, 15.5), (za + 4.0, R - .6), (za + 9.0, R - .6), (za + 10.0, R - 1.6), (za + 12.0, R - 1.6),
                               (za + 13.0, R)], (0, BORE_Y, 0), (0, 0, 1), BODY, 'steel', g, nseg=36, density=.7)
    S.revolve(ch, 'can', [(za + 13.0, R), (zb - 6.0, R)], (0, BORE_Y, 0), (0, 0, 1), BODY, 'can', g, nseg=48, density=1.0, ref=(0, -1, 0))
    S.revolve(ch, 'can.front', [(zb - 6.0, R), (zb - 3.5, R - .4), (zb - 1.0, R - 2.0), (zb, R - 3.6), (zb, 6.5)], (0, BORE_Y, 0), (0, 0, 1), BODY, 'steel', g,
              nseg=48, density=.7)
    S.revolve(ch, 'can.bore', [(zb, 6.5), (zb - 5.0, 5.4)], (0, BORE_Y, 0), (0, 0, 1), BODY, 'cavity', g, nseg=24, inward=True, density=.3)
    S.disc(ch, 'can.boreend', (0, BORE_Y, zb - 5.0), (0, 0, 1), 5.4, BODY, 'cavity', g, density=.3)


def bipod(ch):
    """A Harris-pattern bipod folded forward under the barrel: clamp on the handguard's sling stud, legs to z ~602."""
    g = 'body'
    S.yplate(ch, 'bipod.clamp', F([(438, -12), (462, -12), (462, 12), (438, 12)], 3.0), -6.0, 2.6, BODY, 'bipod', g, b_bottom=1.4, b_top=.4, density=.7)
    S.revolve(ch, 'bipod.axle', [(-15.5, 0), (-15.5, 3.4), (15.5, 3.4), (15.5, 0)], (0, -2.0, 450.0), (1, 0, 0), BODY, 'steel', g, nseg=14, density=.5)
    for sgn in (1, -1):
        a = np.array([sgn * 11.0, -2.0, 450.0]); b = np.array([sgn * 10.0, 14.0, 604.0]); d = (b - a) / np.linalg.norm(b - a); L = np.linalg.norm(b - a)
        S.revolve(ch, 'bipod.leg%+d' % sgn, [(-4.5, 0), (-4.5, 5.0), (4.5, 5.0), (6.0, 3.9), (L * .62, 3.9), (L * .62 + 1.5, 4.6), (L * .62 + 6.0, 4.6),
                                              (L * .62 + 7.0, 3.0), (L - 5.0, 3.0), (L - 3.5, 4.6), (L, 4.6), (L, 0)], tuple(a), tuple(d), BODY, 'bipod', g,
                  nseg=12, density=.6)
    S.revolve(ch, 'bipod.spring', [(0, 1.2), (60, 1.2)], (0, 1.0, 454.0), (0, .1, 1), BODY, 'steel', g, nseg=8, density=.3)


# ============================================================================================ magazine (spr#5)
def mag_zc(y):
    return MAG_ZTOP + .0028 * np.maximum(0.0, -55.0 - y) ** 2


def magazine(ch):
    g = 'mag'; y_body0, y_body1 = MAG_TOP - 3.5, -135.5
    def halfw(y):
        rib = sum(.7 * np.exp(-((y - yc) / 2.4) ** 2) for yc in (-112.0, -124.0))
        return 12.0 + .35 * np.clip((-20 - y) / 60, 0, 1) + rib
    def halfd(y): return 27.0 + .4 * np.clip((-40 - y) / 80, 0, 1)
    def sec(V, T):
        y = y_body0 + V * (y_body1 - y_body0); a, b = S.superellipse(T, halfw(y), halfd(y), 7.0)
        return np.stack([MAG_X + a, y + 0 * a, mag_zc(y) + b], -1)
    vs = np.unique(np.r_[np.linspace(0, 1, 40), [(yc - y_body0) / (y_body1 - y_body0) + d for yc in (-112.0, -124.0) for d in (-.012, 0, .012)]])
    S.loft(ch, 'mag.body', sec, vs, MAG, 'mag', g, nu=48, density=1.0, cap0=True, cap1=False, cap_material='follower')
    zc = mag_zc(MAG_BOT); slope = .0028 * 2 * (-55 - MAG_BOT)
    base = F([(zc - 30, y_body1 + 2), (zc + 31, y_body1 + 2), (zc + 33.5, MAG_BOT + 3.5), (zc + 30, MAG_BOT), (zc - 29, MAG_BOT), (zc - 31.5, MAG_BOT + 3.5)],
             [2, 2, 2.5, 2.5, 2.5, 2.5])
    S.xplate(ch, 'mag.base', base, MAG_X - 14.4, MAG_X + 14.4, MAG, 'brass', g, b_left=2.0, b_right=2.0, density=.9)
    del slope
    for sgn in (1, -1):
        x0, x1 = (7.2, 12.0) if sgn > 0 else (-12.0, -7.2)
        S.xplate(ch, 'mag.lip%+d' % sgn, F([(77, MAG_TOP - 4.5), (124, MAG_TOP - 4.5), (119, MAG_TOP - .8), (80, MAG_TOP - .8)], [1, 1.5, 1.5, 1]),
                 MAG_X + x0, MAG_X + x1, MAG, 'lips', g, b_left=.6, b_right=.6, density=.8)
    y_r = MAG_TOP - 4.6
    S.revolve(ch, 'round.case', [(76.5, 0), (76.5, 4.0), (77.5, 4.5), (79.3, 4.5), (80.3, 4.0), (81.5, 4.6), (107.5, 4.4), (111.5, 3.0), (115.5, 2.95)],
              (MAG_X, y_r, 0), (0, 0, 1), MAG, 'brasscase', g, nseg=20, density=.8)
    S.revolve(ch, 'round.bullet', [(115.5, 2.95), (118.5, 2.95), (123.5, 2.4), (127.5, 1.2), (129.9, .3), (130.3, 0)], (MAG_X, y_r, 0), (0, 0, 1), MAG,
              'copper', g, nseg=20, density=.8)


def slot_anchors(charts):
    """{slot: [model mm]}: the game seats a loose skin magazine by its mesh bounds centre; one never-drawn point puts
    that centre on the home in x and z (y is set by the magazine's own length, top 25.1, bottom -143.7)."""
    P = np.vstack([c.P for c in charts if c.part == MAG]) * 1000; lo, hi = P.min(0), P.max(0); home = np.array(D.MAG_HOME)
    a = np.array(home, float)
    for i in (0, 2):
        if abs((lo[i] + hi[i]) / 2 - home[i]) < 1e-4: continue
        if (lo[i] + hi[i]) / 2 > home[i]: a[i] = 2 * home[i] - hi[i]; assert a[i] <= lo[i], ('anchor', i, a, lo, hi)
        else: a[i] = 2 * home[i] - lo[i]; assert a[i] >= hi[i], ('anchor', i, a, lo, hi)
    assert lo[1] <= a[1] <= hi[1]
    return {('spr', 5): [tuple(a)]}


# ============================================================================================ charging handle and carrier (spr#6)
T_Z = (-39.0, -27.5)


def bolt_group(ch):
    g = 'bolt'
    t_sec = [(-19.0, 63.2), (19.0, 63.2), (19.0, 69.0), (15.0, 73.6), (-15.0, 73.6), (-19.0, 69.0)]
    S.zsolid(ch, 'handle.t', t_sec, [1.6, 1.6, 2.0, 2.0, 2.0, 1.6], T_Z[0], T_Z[1], BOLT, 'brass', g, b0=1.4, b1=1.0, density=1.2)
    S.zsolid(ch, 'handle.stem', [(-5.0, 62.3), (5.0, 62.3), (5.0, 69.6), (-5.0, 69.6)], .8, T_Z[1] - .5, 16.0, BOLT, 'steel', g, b0=0, b1=.6, density=.8)
    S.xplate(ch, 'handle.latch', F([(-38.0, 70.0), (-25.0, 70.0), (-24.0, 73.0), (-37.0, 74.6)], [1, 1, 1, 1]), -19.0, -12.0, BOLT, 'steel', g,
             b_left=.5, b_right=.5, density=.8)
    carrier = F([(CARRIER_Z[0], 34.5), (CARRIER_Z[1] - 6, 34.5), (CARRIER_Z[1] - 6, 55.0), (CARRIER_Z[0], 55.0)], 3.0)
    S.xplate(ch, 'carrier', carrier, -11.0, 11.5, BOLT, 'carrier', g, b_left=1.0, b_right=1.2, density=.9,
             right=[dict(loop=S.rrect_loop(70, 3.2, 1.5, 20, 41), depth=1.2, b=.35, floor_material='carrier_dark'),
                    dict(loop=S.rrect_loop(70, 3.2, 1.5, 20, 49), depth=1.2, b=.35, floor_material='carrier_dark')])
    S.revolve(ch, 'bolthead', [(CARRIER_Z[1] - 6.5, 0), (CARRIER_Z[1] - 6.5, 8.0), (CARRIER_Z[1] - .8, 8.0), (CARRIER_Z[1], 7.2), (CARRIER_Z[1], 0)],
              (0, BORE_Y, 0), (0, 0, 1), BOLT, 'carrier', g, nseg=20, density=.8)


# ============================================================================================ texel budget (first match wins)
def _n(*prefixes): return lambda c: c.name.startswith(prefixes)


def _panel(c): return c.material == 'panel'


DENSITY = [
    (_panel, 2.3),
    (_n('lower.right.c1', 'lower.left.c0', 'lower.core', 'lower.wellfront'), .25),
    (_n('lower.right', 'lower.left'), 1.1),
    (_n('can'), 1.55), (_n('stock'), 1.0), (_n('grip'), .95), (_n('mag.body'), 1.05), (_n('mag.base'), .8),
    (_n('carrier', 'bolthead', 'handle.stem'), .45), (_n('handle'), 1.1), (_n('buttpad'), .45), (_n('tube'), .15),
]


def build():
    ch = []
    upper(ch); lower(ch); grip(ch); stock(ch); handguard(ch); magazine(ch); bolt_group(ch)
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

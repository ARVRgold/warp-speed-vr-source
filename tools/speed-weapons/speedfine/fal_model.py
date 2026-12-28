"""FAL WICKER: an original battle rifle for Warp Speed's `fal` slot (model millimetres).

Design: ~/ashfall/campaign/speed/weapons/fal/DESIGN.md. Datums: fal_datums.py. Three rigid groups:
  body (fal#0)  receiver, lower, guard, trigger, grip, stock, butt plate, handguard, straw bands, gas block, sights,
                barrel, flash hider
  mag  (fal#1)  the box magazine (the game copies it into the offered and held magazine)
  bolt (fal#2)  carrier and the top T-handle (moves back with the game's BoltTravel)
"""
import numpy as np
from fine import kit
from . import shapes as S
from . import fal_datums as D

BODY, MAG, BOLT = 'fal#0', 'fal#1', 'fal#2'
ART_OFFSET = {'fal': (0, 0, 0)}
EMPTY_SLOTS = []

BORE_Y = D.BORE_Y
REC_Z = (-95.0, 226.0)
REC_HALF = 17.0
REC_BOT, REC_TOP = 14.0, 76.0
MAG_Z = D.MAG_HOME[2]
MAG_X = D.MAG_HOME[0]
MAG_HW, MAG_HD = 11.8, 42.0
MAG_BOT, MAG_TOP = -126.95, 55.0
WELL_HW, WELL_HD = 14.3, 44.5
WELL_Y = (-8.0, REC_BOT)
PORT = (112.0, 202.0, 46.0, 64.0)          # z0, z1, y0, y1 on the right flank
SLOT = (58.0, 168.0, 3.6)                  # handle slot on the top: z0, z1, half width
STEM_HALF = (2.4, 4.0)                     # stem half sizes x, z
CARRIER_Z = (104.0, 222.0)
GRIP_Y = (4.0, -104.6)
GRIP_CAP = 4.0
HG_Z = (232.0, 470.0)
HG_Y = (19.0, 73.0)
STOCK_Z = (-357.0, -92.0)
BANDS_HG = ((292.0, 308.0), (402.0, 418.0))
BANDS_STOCK = ((-142.0, -126.0), (-318.0, -302.0))
# relief panels on the flanks, (z, y) outlines
PANEL_L = [(-82, 20), (214, 20), (214, 60), (-82, 60)]
PANEL_R = [(-82, 20), (214, 20), (214, 40), (104, 40), (98, 46), (98, 60), (-82, 60)]
MUZZLE_Z = D.MUZZLE[2]


def F(pts, r, seg=1.5):
    return S.fillet_loop(np.asarray(pts, float), r, seg)


def _face_frame(sec, radii, face):
    cs = S._corners(S.ccw(np.array(sec, float)), radii); a = cs[face][1]; b = cs[(face + 1) % len(cs)][0]
    e = (b - a) / np.linalg.norm(b - a); return a, e


def _to_face(loop_zy, a, e):
    """(z, y) points on a vertical side face -> (s, z) face coordinates."""
    loop_zy = np.asarray(loop_zy, float); s = (loop_zy[:, 1] - a[1]) * e[1]; return np.stack([s, loop_zy[:, 0]], 1)


def _to_top(loop_zx, a, e):
    """(z, x) points on a horizontal top face -> (s, z)."""
    loop_zx = np.asarray(loop_zx, float); s = (loop_zx[:, 1] - a[0]) * e[0]; return np.stack([s, loop_zx[:, 0]], 1)


# ============================================================================================ receiver
REC_SEC = [(REC_HALF, REC_BOT), (REC_HALF, 66.0), (12.0, REC_TOP), (-12.0, REC_TOP), (-REC_HALF, 66.0), (-REC_HALF, REC_BOT)]
REC_R = [1.0, 4.0, 4.0, 4.0, 4.0, 1.0]


def receiver(ch):
    g = 'body'
    aR, eR = _face_frame(REC_SEC, REC_R, 0); aL, eL = _face_frame(REC_SEC, REC_R, 4)
    aT, eT = _face_frame(REC_SEC, REC_R, 2); aB, eB = _face_frame(REC_SEC, REC_R, 5)
    z0, z1, y0, y1 = PORT
    port = _to_face(F([(z0, y0), (z1, y0), (z1, y1), (z0, y1)], [3, 3, 3, 3], 1.0), aR, eR)
    pr = _to_face(F(PANEL_R, [4, 4, 4, 3, 3, 4, 4], 1.0), aR, eR)
    pl = _to_face(F(PANEL_L, 4, 1.0), aL, eL)
    slot = _to_top(F([(SLOT[0], -SLOT[2]), (SLOT[1], -SLOT[2]), (SLOT[1], SLOT[2]), (SLOT[0], SLOT[2])], 3.0, .8), aT, eT)
    opening = S.rrect_loop(2 * WELL_HW, 2 * WELL_HD, 4.0, cx=(0 - aB[0]) * eB[0], cy=MAG_Z)
    S.zsolid(ch, 'rec', REC_SEC, REC_R, REC_Z[0], REC_Z[1], BODY, 'rec', g, b0=1.2, b1=1.2,
             face_holes={0: [dict(loop=port, depth=24.0, b=.9, material='rec_in', floor_material='cavity', density=.4),
                             dict(loop=pr, depth=.8, b=.4, floor_material='panel', density=1.0)],
                         4: [dict(loop=pl, depth=.8, b=.4, floor_material='panel', density=1.0)],
                         2: [dict(loop=slot, depth=12.0, b=.6, material='rec_in', floor_material='cavity', density=.4)],
                         5: [dict(loop=opening, depth=30.0, b=.8, material='rec_in', floor_material='cavity', density=.3)]},
             density=1.0)
    # rear cap: a rounded plug with the takedown lever, and the peep sight standing on it
    cap = [(x * 1.03, 45 + (y - 45) * 1.03) for x, y in REC_SEC]
    S.zsolid(ch, 'reccap', cap, [2.5, 4.5, 4.5, 4.5, 4.5, 2.5], -103.0, -95.0, BODY, 'steel', g, b0=1.6, b1=.4, density=.8)
    S.zsolid(ch, 'peep', [(9.0, 70.0), (9.0, 88.0), (6.0, 93.0), (-6.0, 93.0), (-9.0, 88.0), (-9.0, 70.0)], [1, 2.5, 2, 2, 2.5, 1],
             -90.0, -76.0, BODY, 'steel', g, b0=.8, b1=.8, density=1.0,
             face_holes={})
    S.zplate(ch, 'peep.ring', S.circle_loop(5.5, 0, 88.0, seg=.9), -84.0, -80.0, BODY, 'steel', g, b_rear=.6, b_front=.6,
             through=[dict(loop=S.circle_loop(2.0, 0, 88.0, seg=.6), b=.4)], density=1.0)
    for sgn in (1, -1):
        for k, (z, y, r) in enumerate(((-86.0, 24.0, 3.2), (220.0, 24.0, 3.2), (220.0, 52.0, 3.2), (-86.0, 52.0, 3.2))):
            rivet(ch, 'rivet%+d.%d' % (sgn, k), sgn, z, y, r)
    # takedown lever on the left, a short tab
    # takedown lever on the left of the trigger housing, below the relief panel
    lever = F([(-90, 5), (-62, 5), (-55, 3), (-51, 8), (-59, 12.5), (-90, 12.5)], [2, 3, 1.5, 2, 3, 2])
    S.xplate(ch, 'takedown', lever, -14.5 - 2.4, -14.5 + .3, BODY, 'steel', g, b_left=.7, b_right=0, density=1.0)
    # chamber face at the front wall of the port
    S.disc(ch, 'chamber.face', (0, BORE_Y, PORT[1] - .3), (0, 0, -1), 7.5, BODY, 'rec_in', g, r_in=4.0, density=.3)


def rivet(ch, name, sgn, z, y, r):
    S.revolve(ch, name, [(-.6, 0), (-.6, r), (.25, r), (.9, .78 * r), (1.35, .42 * r), (1.5, 0)], (sgn * REC_HALF, y, z), (sgn, 0, 0), BODY, 'steel', 'body',
              nseg=12, density=1.0)


# ============================================================================================ lower
def lower(ch):
    g = 'body'
    housing = F([(-92, REC_BOT + .5), (WELL_Z0 - 2, REC_BOT + .5), (WELL_Z0 - 2, -6), (106, -9), (-6, -9), (-30, 0), (-92, 4)],
                [2.5, 2.5, 3, 4, 5, 8, 4])
    S.xplate(ch, 'housing', housing, -14.5, 14.5, BODY, 'steel', g, b_left=1.6, b_right=1.6, density=.9)
    guard = F([(14, -3), (19, -32), (29, -40), (94, -40), (104, -31), (107, -3)], [2, 9, 6, 7, 5, 2])
    ghole = F([(24, -11), (28, -28), (35, -34), (88, -34), (97, -28), (99, -11)], [2, 6, 4, 5, 3, 2])
    S.xplate(ch, 'guard', guard, -6.0, 6.0, BODY, 'steel', g, b_left=1.3, b_right=1.3, through=[dict(loop=ghole, b=.9)], density=1.0)
    trig = F([(56, -7), (66, -7), (69, -18), (67, -28), (62, -33), (59, -31), (61.5, -20), (59, -11)], [1.5, 1.5, 6, 6, 2.5, 2, 6, 4])
    S.xplate(ch, 'trigger', trig, -3.0, 3.0, BODY, 'steel', g, b_left=.9, b_right=.9, density=1.2)
    paddle = F([(108.5, -8), (117, -8), (118.5, -20), (115, -30), (110, -31), (108.5, -18)], [1.2, 1.2, 3, 3, 2, 2])
    S.xplate(ch, 'paddle', paddle, -9.0, 9.0, BODY, 'brass', g, b_left=.9, b_right=.9, density=1.2)
    # magazine well: a collar round the magazine below the receiver
    inner = S.rrect_loop(2 * WELL_HD, 2 * WELL_HW, 4.0, cx=MAG_Z)
    outer = S.rrect_loop(2 * WELL_HD + 7.0, 2 * WELL_HW + 7.0, 6.0, cx=MAG_Z)
    S.yplate(ch, 'well', outer, WELL_Y[0], WELL_Y[1] + .2, BODY, 'steel', g, b_bottom=1.4, b_top=0.0,
             through=[dict(loop=inner, b=.6, material='rec_in', density=.4)], density=1.0)
    # selector on the left: a lever with a round boss
    # selector on the left of the trigger housing, below the relief panel
    sel = F([(-26, 2), (4, 5), (8, 9), (4, 12), (-26, 9)], [3, 2, 2, 2, 3])
    S.xplate(ch, 'selector', sel, -14.5 - 2.0, -14.5 + .3, BODY, 'brass', g, b_left=.6, b_right=0, density=1.2)
    S.revolve(ch, 'selector.boss', [(0, 0), (0, 5.0), (1.2, 5.0), (2.0, 4.0), (2.4, 0)], (-14.5 - 1.8, 5.5, -26.0), (-1, 0, 0), BODY, 'brass', g,
              nseg=20, density=1.2)


WELL_Z0 = MAG_Z - WELL_HD - 3.5


# ============================================================================================ grip
def grip_back(y): return -29.0 + .27 * (y + 10.0)
def grip_front(y): return 11.0 + .24 * (y + 20.0)


def grip(ch):
    y0, y1 = GRIP_Y
    def halfw(y): return 14.0 + 2.0 * np.exp(-((y + 66) / 28) ** 2) + 1.2 * np.clip((-94 - y) / 10, 0, 1) ** 1.5
    def sec(V, T):
        y = y0 + V * (y1 - y0); zb, zf = grip_back(y), grip_front(y)
        swell = 2.2 * np.exp(-((y + 62) / 26) ** 2)
        ridge = 3.0 * np.exp(-((y + 40) / 7.5) ** 2) + 1.2 * np.clip((-96 - y) / 9, 0, 1)
        zf = zf + ridge
        zc = (zb - swell + zf) / 2; hd = (zf - zb + swell) / 2
        a, b = S.superellipse(T + .25, halfw(y), hd, 2.6)
        return np.stack([a, y + 0 * a, zc + b], -1)
    vs = np.r_[np.linspace(0, .06, 3)[:-1], np.linspace(.06, 1.0, 26)]
    S.loft(ch, 'grip', sec, vs, BODY, 'wood', 'body', nu=40, density=1.0, cap0=False, cap1=False)
    T = np.linspace(0, 1, 40, endpoint=False); y = y1; zb, zf = grip_back(y), grip_front(y) + 1.2; zc = (zb + zf) / 2
    a, b = S.superellipse(T, halfw(y) + 1.0, (zf - zb) / 2 + 1.0, 2.6)
    S.yplate(ch, 'gripcap', np.stack([zc + b, a], 1), y1 - GRIP_CAP, y1 + .4, BODY, 'steel', 'body', b_bottom=1.4, b_top=.3, density=.9)


# ============================================================================================ stock
def stock_top(z): return 71.0 - 6.0 * (STOCK_Z[1] - z) / (STOCK_Z[1] - STOCK_Z[0])
def stock_bot(z):
    t = np.clip((STOCK_Z[1] - z) / (STOCK_Z[1] - STOCK_Z[0]), 0, 1)
    return 12.0 - 104.0 * t ** 1.45
def stock_hw(z):
    t = np.clip((STOCK_Z[1] - z) / (STOCK_Z[1] - STOCK_Z[0]), 0, 1)
    return 15.2 + 4.8 * np.clip(t * 1.3, 0, 1) ** .8


def stock_section(z, T, grow=0.0):
    top, bot, hw = stock_top(z), stock_bot(z), stock_hw(z)
    a, b = S.superellipse(T + .25, hw + grow, (top - bot) / 2 + grow, 2.7)
    return np.stack([a, (top + bot) / 2 + b, z + 0 * a], -1)


def stock(ch):
    g = 'body'; z0, z1 = STOCK_Z
    sec = lambda V, T: stock_section(z0 + V * (z1 - z0), T)  # noqa: E731
    S.loft(ch, 'stock', sec, np.linspace(0, 1, 24), BODY, 'wood', g, nu=52, density=1.0, cap0=False, cap1=True, cap_material='wood_end')
    bp = lambda V, T: stock_section(np.full_like(V, z0), T, 1.2) + np.stack([0 * V, 0 * V, -10.0 * (1 - V)], -1)  # noqa: E731
    S.loft(ch, 'buttplate', bp, np.linspace(0, 1, 3), BODY, 'steel', g, nu=52, density=.7, cap0=True, cap1=False)
    for k, (za, zb) in enumerate(BANDS_STOCK):
        band(ch, 'sband%d' % k, stock_section, za, zb)


def band(ch, name, section, za, zb, grow=1.8):
    """A woven straw wrap: a short loft over the part, its edges rolled down onto the wood."""
    def sec(V, T):
        V = np.asarray(V, float); roll = .3 + .7 * np.sqrt(np.clip(1 - (2 * V - 1) ** 2, 0, 1))
        return section(za + V * (zb - za), T, grow * roll)
    S.loft(ch, name, sec, np.linspace(0, 1, 9), BODY, 'straw', 'body', nu=52, density=1.1, cap0=False, cap1=False)


# ============================================================================================ fore-end, barrel, sights, muzzle
def hg_section(z, T, grow=0.0):
    z0, z1 = HG_Z
    hw = 22.5 + 1.0 * np.exp(-((z - 350) / 90) ** 2) - 2.5 * np.clip((z - 440) / 30, 0, 1)
    bot = HG_Y[0] + 4.0 * (1 - np.clip((z - z0) / 18, 0, 1)) ** 2 + 6.0 * np.clip((z - 430) / 40, 0, 1) ** 1.5
    top = HG_Y[1] - 2.0 * np.clip((z - 440) / 30, 0, 1)
    a, b = S.superellipse(T + .25, hw + grow, (top - bot) / 2 + grow, 2.9)
    return np.stack([a, (top + bot) / 2 + b, z + 0 * a], -1)


def handguard(ch):
    g = 'body'; z0, z1 = HG_Z
    S.loft(ch, 'hg', lambda V, T: hg_section(z0 + V * (z1 - z0), T), np.linspace(0, 1, 26), BODY, 'wood', g, nu=52, density=1.0,
           cap0=True, cap1=True, cap_material='wood_end')
    for k, (za, zb) in enumerate(BANDS_HG):
        band(ch, 'hband%d' % k, hg_section, za, zb)
    for nm, za, zb in (('ferrule.r', 225.0, 233.0), ('ferrule.f', 469.0, 476.0)):
        S.zsolid(ch, nm, [(20.0, 17.0), (20.0, 66.0), (13.0, 75.0), (-13.0, 75.0), (-20.0, 66.0), (-20.0, 17.0)], [4, 7, 5, 5, 7, 4], za, zb, BODY, 'steel', g,
                 b0=1.0, b1=1.0, density=.7)
    # gas block with the front sight ears and a post
    gb = [(13.0, 28.0), (13.0, 70.0), (9.0, 78.0), (-9.0, 78.0), (-13.0, 70.0), (-13.0, 28.0)]
    S.zsolid(ch, 'gasblock', gb, [4, 4, 4, 4, 4, 4], 476.0, 522.0, BODY, 'steel', g, b0=1.4, b1=1.4, density=1.2)
    for sgn in (1, -1):
        ear = F([(492, 76), (514, 76), (512, 97), (505, 99), (494, 90)], [1.5, 1.5, 2, 2, 3])
        x0, x1 = (5.0, 8.5) if sgn > 0 else (-8.5, -5.0)
        S.xplate(ch, 'fsight.ear%+d' % sgn, ear, x0, x1, BODY, 'steel', g, b_left=.6, b_right=.6, density=1.0)
    S.xplate(ch, 'fsight.post', F([(500, 77), (507, 77), (505.5, 94), (501.5, 94)], 1.0), -1.5, 1.5, BODY, 'steel', g, b_left=.5, b_right=.5, density=1.0)
    # gas plug: a round knob at the front of the block, over the barrel
    S.revolve(ch, 'gasplug', [(521, 0), (521, 7.0), (528, 7.0), (529.5, 5.8), (530, 0)], (0, 64.0, 0), (0, 0, 1), BODY, 'steel', g, nseg=20, density=1.0)
    S.revolve(ch, 'barrel.hidden', [(226, 0), (226, 10.5), (476, 10.5), (476, 0)], (0, BORE_Y, 0), (0, 0, 1), BODY, 'barrel', g, nseg=20, density=.15)
    S.revolve(ch, 'barrel', [(521, 10.0), (560, 9.6), (690, 9.0), (700, 9.0), (700, 0)], (0, BORE_Y, 0), (0, 0, 1), BODY, 'barrel', g, nseg=28, density=.8)
    flash_hider(ch)


def flash_hider(ch):
    g = 'body'
    oct_ = [(12.5 * np.cos(a), BORE_Y + 12.5 * np.sin(a)) for a in np.radians(np.arange(8) * 45 + 22.5)]
    fil = 3.0
    face = 2 * 12.5 * np.sin(np.radians(22.5)) - 2 * fil * np.tan(np.radians(22.5))
    holes = {f: [S.slot_loop(34.0, 3.4, face / 2, 733.0, 90.0, seg=.7)] for f in range(8) if f != 5}
    S.polytube(ch, 'fh', oct_, fil, 698.0, 757.0, 2.6, BODY, 'barrel', 'cavity', g, face_holes=holes, density=1.0, in_density=.3, end_bevel=.8)
    S.revolve(ch, 'fh.crown', [(757.0, 12.6), (759.2, 12.0), (760.0, 10.8)], (0, BORE_Y, 0), (0, 0, 1), BODY, 'barrel', g, nseg=32, density=1.0)
    S.disc(ch, 'fh.face', (0, BORE_Y, MUZZLE_Z), (0, 0, 1), 10.8, BODY, 'barrel', g, r_in=6.0, n=32, density=1.0)
    S.revolve(ch, 'fh.bore', [(712.0, 6.0), (759.99, 6.0)], (0, BORE_Y, 0), (0, 0, 1), BODY, 'cavity', g, nseg=24, inward=True, density=.3)
    S.disc(ch, 'fh.bore.end', (0, BORE_Y, 712.0), (0, 0, 1), 6.0, BODY, 'cavity', g, n=24, density=.3)


# ============================================================================================ magazine (fal#1)
def magazine(ch):
    g = 'mag'
    body_top = 47.0
    def sec(V, T):
        y = MAG_BOT + 7.0 + V * (body_top - MAG_BOT - 7.0)
        a, b = S.superellipse(T + .25, MAG_HW, MAG_HD, 6.0)
        # a pressed rib down each flank
        rib = .9 * np.exp(-((b - 0.0) / 5.0) ** 2) * (np.abs(a) > .8 * MAG_HW)
        a = a + np.sign(a) * rib * np.clip((-14 - y) / 8, 0, 1) * np.clip((y - MAG_BOT - 16) / 8, 0, 1)
        return np.stack([MAG_X + a, y + 0 * a, MAG_Z + b], -1)
    S.loft(ch, 'mag.body', sec, np.linspace(0, 1, 22), MAG, 'magazine', g, nu=56, density=1.0, cap0=False, cap1=True, cap_material='follower')
    base = S.rrect_loop(2 * MAG_HD + 4.0, 2 * MAG_HW + 3.0, 5.0, cx=MAG_Z, cy=MAG_X)
    S.yplate(ch, 'mag.base', base, MAG_BOT, MAG_BOT + 7.2, MAG, 'magbase', g, b_bottom=1.6, b_top=1.0, density=1.0)
    for sgn in (1, -1):
        x0, x1 = (MAG_X + 7.5, MAG_X + 12.0) if sgn > 0 else (MAG_X - 12.0, MAG_X - 7.5)
        S.xplate(ch, 'mag.lip%+d' % sgn, F([(MAG_Z - 32, 46.5), (MAG_Z + 22, 46.5), (MAG_Z + 16, 52.0), (MAG_Z - 28, 52.0)], [1, 2, 2, 1.5]),
                 x0, x1, MAG, 'magazine', g, b_left=.5, b_right=.5, density=.8)
    y_r = 48.6
    zr = MAG_Z - 34.0
    S.revolve(ch, 'round.case', [(zr, 0), (zr, 5.0), (zr + 1.2, 6.0), (zr + 3.5, 6.0), (zr + 4.5, 5.4), (zr + 6.0, 6.0), (zr + 40, 5.6),
                                 (zr + 45, 4.2), (zr + 51, 4.1)], (MAG_X, y_r, 0), (0, 0, 1), MAG, 'brass', g, nseg=20, density=.9)
    S.revolve(ch, 'round.bullet', [(zr + 51, 4.1), (zr + 55, 4.0), (zr + 62, 3.3), (zr + 67, 2.0), (zr + 69.5, .5), (zr + 70, 0)], (MAG_X, y_r, 0), (0, 0, 1),
              MAG, 'copper', g, nseg=20, density=.9)


def slot_anchors(charts):
    """A never-drawn anchor that puts the magazine mesh's bounds centre on the game's magazine home."""
    P = np.vstack([c.P for c in charts if c.part == MAG]) * 1000; lo, hi = P.min(0), P.max(0); home = np.array(D.MAG_HOME)
    a = (lo + hi) / 2
    for k in (0, 1, 2):
        if abs((lo[k] + hi[k]) / 2 - home[k]) < 1e-3: continue
        a[k] = 2 * home[k] - hi[k] if (lo[k] + hi[k]) / 2 > home[k] else 2 * home[k] - lo[k]
    return {('fal', 1): [a]}


# ============================================================================================ carrier and T-handle (fal#2)
def bolt_group(ch):
    g = 'bolt'; _, ky, kz = D.CHARGING
    z0, z1 = CARRIER_Z
    carrier = F([(z0, 50.0), (z1 - 8, 50.0), (z1, 56.0), (z1, 69.0), (z0, 69.0)], [2.5, 3, 2.5, 2.5, 2.5])
    S.xplate(ch, 'carrier', carrier, -11.0, 13.2, BOLT, 'carrier', g, b_left=.8, b_right=1.0, density=.7,
             right=[dict(loop=S.rrect_loop(60, 4.0, 1.8, 165, 59.0), depth=1.2, b=.35, floor_material='carrier_dark')])
    sx, sz = STEM_HALF
    S.zsolid(ch, 'stem', [(sx, 66.0), (sx, 84.0), (-sx, 84.0), (-sx, 66.0)], [.6, 1.0, 1.0, .6], kz - sz, kz + sz, BOLT, 'handle', g,
             b0=.6, b1=.6, density=1.0)
    # the crossbar: a turned bar across the top, swelling to two grip knobs
    prof = [(-17.0, 0), (-17.0, 3.2), (-16.0, 4.6), (-12.5, 5.2), (-9.0, 4.4), (-6.0, 3.6), (6.0, 3.6), (9.0, 4.4), (12.5, 5.2), (16.0, 4.6),
            (17.0, 3.2), (17.0, 0)]
    S.revolve(ch, 'tbar', prof, (0, 87.5, kz), (1, 0, 0), BOLT, 'handle', g, nseg=20, density=1.3)


# ============================================================================================ texel budget
def _n(*prefixes): return lambda c: c.name.startswith(prefixes)


DENSITY = [
    (_n('rec.f0.p1.floor', 'rec.f4.p0.floor'), 3.0),
    (_n('rec.f0.p0', 'rec.f2.p0', 'rec.f5.p0', 'chamber', 'barrel.hidden', 'fh.bore'), .25),
    (_n('rec.f5'), .45), (_n('rec.f0', 'rec.f4'), 1.25), (_n('rec'), 1.0),
    (_n('mag.body'), 1.7), (_n('mag'), .9), (_n('round'), .6),
    (_n('stock.s'), 1.25), (_n('hg.s'), 1.25), (_n('grip'), 1.1),
    (_n('hband', 'sband'), 1.4), (_n('carrier'), .5), (_n('stem', 'tbar'), 1.2),
    (_n('gasblock', 'fh', 'barrel'), 1.1),
]


def build():
    ch = []
    receiver(ch); lower(ch); grip(ch); stock(ch); handguard(ch); magazine(ch); bolt_group(ch)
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

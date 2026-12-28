"""M60 DEADFAIR: an original belt-fed machine gun for Warp Speed's `m60` slot (model millimetres, model scale 1).

Design: ~/ashfall/campaign/speed/weapons/m60/DESIGN.md. Datums: m60_datums.py. Four moving groups, each in the
game's own node (R24M60View.cs):
  body   m60-main#0   receiver (hollow: two walls, floor, top straps, feed tray), trigger group, grip, stock,
                      handguard, heat shroud, carry handle, barrel, gas tube, bipod, sights, flash hider
  cover  m60-main#8   the hinged feed cover (turns 1.35 rad about x at COVER_HOME when open)
  knob   m60-main#10  the charging knob (pulled back 110 mm); symmetric about its node so the left-handed copy,
                      which the game only moves to -x without mirroring, still reads right
  box    m60-donor#0  the ammo box (seated at BOX_HOME; offered 315 mm lower; held at the support hand)
The source belt (m60-donor#7-10) is kept: the game animates its eight rounds. Its rest is R24M60View.BeltHome's
default branch, so the feed tray and the box mouth are placed under those rounds.
"""
import numpy as np
from fine import kit
from . import shapes as S
from . import m60_datums as D

BODY, COVER, KNOB, BOX = 'm60-main#0', 'm60-main#8', 'm60-main#10', 'm60-donor#0'
ART_OFFSET = {
    'm60-main': (0, 0, 0), 'm60-donor': D.BOX_HOME, KNOB: D.HANDLE_HOME,
    **{'m60-main#%d' % i: D.COVER_HOME for i in (7, 8, 9)},
    **{'m60-donor#%d' % i: (76.2, 25.4, -19.05) for i in (7, 8, 9, 10)},   # index offsets of the kept source belt
}
EMPTY_SLOTS = ['m60-main#%d' % i for i in (1, 2, 3, 4, 5, 6, 7, 9)] + ['m60-donor#%d' % i for i in range(1, 7)]

BORE_Y = 40.0
REC_Z = (-305.0, 175.0)
REC_X, WALL = 26.0, 4.0
REC_BOT, REC_TOP = -14.0, 72.0
PORT_Z = (-54.0, 58.0)               # feed ports (both walls) and open top under the cover
TRAY_Y = 50.0
SLOT_Z = (-36.0, 110.0)              # charging slot through both walls
SLOT_Y, SLOT_H = D.HANDLE_HOME[1], 11.0
LID_Z = (-236.0, 92.0)
LID_Y = (73.2, 89.0)
LID_X = 27.0
PANEL_REAR = (-292.0, -64.0, 15.0, 66.0)    # z0, z1, y0, y1 relief panels in both walls
PANEL_FRONT = (114.0, 169.0, 15.0, 66.0)
PANEL_MID = (-46.0, 50.0, 22.0, 45.0)
LID_PANEL = (-214.0, 36.0, 15.5)              # z0, z1, half width on the lid top
STOCK_Z = (-480.0, -305.0)
HG_Z = (178.0, 470.0)
HG_CY, HG_HH, HG_HW = 31.0, 41.0, 31.0
SHROUD_Z = (190.0, 458.0)
BOX_X = (-238.0, -80.0)
BOX_Y = (-80.0, 18.0)
BOX_Z = (-50.0, 54.0)
BOX_PANEL = (-42.0, 46.0, -72.0, 10.0)        # z0, z1, y0, y1 on the outer (-x) face
MUZZLE_Z = D.MUZZLE[2]
TRIGGER_Z = (38.0, 51.0)


def F(pts, r, seg=1.5):
    return S.fillet_loop(np.asarray(pts, float), r, seg)


def rect(z0, z1, y0, y1, r, seg=1.2):
    return F([(z0, y0), (z1, y0), (z1, y1), (z0, y1)], r, seg)


def _face_frame(sec, radii, face):
    cs = S._corners(S.ccw(np.array(sec, float)), radii); a = cs[face][1]; b = cs[(face + 1) % len(cs)][0]
    e = (b - a) / np.linalg.norm(b - a); return a, e


def _to_top(loop_zx, a, e):
    loop_zx = np.asarray(loop_zx, float); s = (loop_zx[:, 1] - a[0]) * e[0]; return np.stack([s, loop_zx[:, 0]], 1)


# ============================================================================================ receiver (body)
def wall_outline():
    z0, z1 = REC_Z; p0, p1 = PORT_Z
    return F([(z0, REC_BOT), (z1, REC_BOT), (z1, REC_TOP), (p1, REC_TOP), (p1, TRAY_Y), (p0, TRAY_Y), (p0, REC_TOP), (z0, REC_TOP)],
             [2.0, 2.0, 2.0, 2.5, 4.0, 4.0, 2.5, 2.0])


def receiver(ch):
    g = 'body'
    out = wall_outline()
    slot = S.slot_loop(SLOT_Z[1] - SLOT_Z[0], SLOT_H, (SLOT_Z[0] + SLOT_Z[1]) / 2, SLOT_Y, 0, seg=1.0)
    pr = rect(*PANEL_REAR, 4.0); pf = rect(*PANEL_FRONT, 4.0); pm = rect(*PANEL_MID, 3.5)
    for side, (x0, x1) in (('r', (REC_X - WALL, REC_X)), ('l', (-REC_X, -REC_X + WALL))):
        pockets = [dict(loop=pr, depth=.9, b=.45, floor_material='panel_%s' % side, density=1.0),
                   dict(loop=pf, depth=.9, b=.45, floor_material='panel_%s' % side, density=1.0),
                   dict(loop=pm, depth=.9, b=.45, floor_material='panel_%s' % side, density=1.0)]
        kw = dict(right=pockets) if side == 'r' else dict(left=pockets)
        S.xplate(ch, 'wall.%s' % side, out, x0, x1, BODY, 'rec', g, b_left=1.0 if side == 'l' else .4, b_right=1.0 if side == 'r' else .4,
                 through=[dict(loop=slot, b=.6, material='rec_in', density=.4)], density=1.0, **kw)
    xi = REC_X - WALL + .3
    S.yplate(ch, 'floor', rect(REC_Z[0] + 1, REC_Z[1] - 1, -xi, xi, 1.0), REC_BOT, REC_BOT + 4, BODY, 'rec', g, b_bottom=0, b_top=0, density=.3)
    for nm, za, zb in (('top.rear', REC_Z[0] + 1, PORT_Z[0]), ('top.front', PORT_Z[1], REC_Z[1] - 1)):
        S.yplate(ch, nm, rect(za, zb, -xi, xi, 1.0), REC_TOP - 4.5, REC_TOP, BODY, 'rec', g, b_bottom=0, b_top=.8, density=.8)
    # feed tray under the belt, with a raised cartridge guide each side of the round's path and a pawl
    S.yplate(ch, 'tray', rect(PORT_Z[0] + .5, PORT_Z[1] - .5, -xi, xi, 1.0), TRAY_Y - 5, TRAY_Y, BODY, 'tray', g, b_bottom=0, b_top=.8, density=.7)
    for k, z in enumerate((-50.0, 52.0)):
        S.xplate(ch, 'tray.guide%d' % k, F([(z - 2.5, TRAY_Y - 1), (z + 2.5, TRAY_Y - 1), (z + 2.5, TRAY_Y + 7), (z - 2.5, TRAY_Y + 9)], [.5, .5, 1, 1]),
                 -xi, xi, BODY, 'tray', g, b_left=.5, b_right=.5, density=.5)
    # bolt block seen through the charging slots
    S.zsolid(ch, 'bolt', [(14.0, -9.0), (14.0, 19.0), (-14.0, 19.0), (-14.0, -9.0)], [2, 2, 2, 2], SLOT_Z[0] - 4, SLOT_Z[1] + 2, BODY, 'bolt', g,
             b0=1.0, b1=1.0, density=.35)
    # end plates
    S.zplate(ch, 'endplate.rear', rect(-REC_X + .6, REC_X - .6, REC_BOT + .6, REC_TOP - .6, 3.0), REC_Z[0] - 4, REC_Z[0] + .5, BODY, 'rec', g,
             b_rear=1.2, b_front=0, density=.4)
    S.zplate(ch, 'endplate.front', rect(-REC_X + .6, REC_X - .6, REC_BOT + .6, REC_TOP - .6, 3.0), REC_Z[1] - .5, REC_Z[1] + 3.5, BODY, 'rec', g,
             b_rear=0, b_front=1.2, density=.4)
    # hinge pins and rivets (brass), set irregularly so they never read as a row
    for sgn in (1, -1):
        S.revolve(ch, 'hingepin%+d' % sgn, [(-.6, 0), (-.6, 6.0), (.8, 6.0), (2.0, 4.8), (2.6, 0)], (sgn * REC_X, D.COVER_HOME[1], D.COVER_HOME[2]),
                  (sgn, 0, 0), BODY, 'brass', g, nseg=18, density=1.0)
        for k, (z, y, r) in enumerate(((-299.0, 4.0, 3.0), (-226.0, 70.0 - 66.0 + 4.0, 2.6), (-121.0, 7.5, 2.8), (-73.0, 3.5, 2.6),
                                       (-12.0, 15.5, 2.8), (37.0, 16.0, 2.6), (121.0, 5.0, 2.8), (168.0, 3.0, 3.0))):
            S.revolve(ch, 'rivet%+d.%d' % (sgn, k), [(-.6, 0), (-.6, r), (.25, r), (.9, .78 * r), (1.35, .42 * r), (1.5, 0)], (sgn * REC_X, y, z), (sgn, 0, 0),
                      BODY, 'brass', g, nseg=12, density=1.0)
    # rear sight behind the cover: a base block and a leaf with an aperture
    S.yplate(ch, 'rsight.base', rect(-292, -258, -11, 11, 3.0), REC_TOP - .5, REC_TOP + 5, BODY, 'steel', g, b_bottom=0, b_top=1.0, density=1.0)
    leaf = F([(-282, REC_TOP + 4), (-268, REC_TOP + 4), (-270, 99), (-273, 103), (-277, 103), (-280, 99)], [1, 1, 2, 2, 2, 2])
    S.xplate(ch, 'rsight.leaf', leaf, -3.0, 3.0, BODY, 'steel', g, b_left=.6, b_right=.6, through=[dict(loop=S.circle_loop(2.0, -275, 95, seg=.6), b=.4)],
             density=1.0)
    for sgn in (1, -1):
        ear = F([(-290, REC_TOP + 4), (-262, REC_TOP + 4), (-266, 94), (-282, 96)], [1, 1, 3, 3])
        x0, x1 = (6.0, 10.0) if sgn > 0 else (-10.0, -6.0)
        S.xplate(ch, 'rsight.ear%+d' % sgn, ear, x0, x1, BODY, 'steel', g, b_left=.7, b_right=.7, density=.9)


# ============================================================================================ trigger group, grip
def grip_back(y): return -15.0 + .36 * (y + 40.0)
def grip_front(y): return 28.0 + .36 * (y + 40.0)


GRIP_Y = (-26.0, -150.0)


def lower(ch):
    g = 'body'
    housing = F([(-104, REC_BOT + 1), (92, REC_BOT + 1), (92, -22), (84, -31), (-20, -33), (-60, -31), (-98, -24)], [2, 2, 4, 6, 10, 12, 6])
    S.xplate(ch, 'housing', housing, -18.0, 18.0, BODY, 'rec', g, b_left=1.6, b_right=1.6, density=.8)
    guard = F([(18, -26), (22, -55), (34, -64), (80, -62), (90, -50), (88, -26)], [2, 9, 7, 8, 6, 2])
    ghole = F([(27, -29), (30, -51), (38, -57), (74, -56), (82, -47), (81, -29)], [2, 6, 4, 6, 4, 2])
    S.xplate(ch, 'guard', guard, -6.0, 6.0, BODY, 'brass', g, b_left=1.3, b_right=1.3, through=[dict(loop=ghole, b=.9)], density=1.0)
    trig = F([(38, -23), (48, -23), (51, -34), (49, -44), (44, -49), (41, -47), (43.5, -36), (41, -27)], [1.5, 1.5, 6, 6, 2.5, 2, 6, 4])
    S.xplate(ch, 'trigger', trig, -3.0, 3.0, BODY, 'steel', g, b_left=.9, b_right=.9, density=1.2)
    # safety: a cross-bolt button each side above the guard
    for sgn in (1, -1):
        S.revolve(ch, 'safety%+d' % sgn, [(-.5, 0), (-.5, 4.2), (2.2, 4.2), (3.0, 3.4), (3.4, 0)], (sgn * 18.0, -22.0, 14.0), (sgn, 0, 0),
                  BODY, 'brass', g, nseg=16, density=1.0)


def grip(ch):
    y0, y1 = GRIP_Y
    def halfw(y): return 14.5 + 1.8 * np.exp(-((y + 92) / 26) ** 2)
    def sec(V, T):
        y = y0 + V * (y1 - y0); zb, zf = grip_back(y), grip_front(y)
        swell = 2.4 * np.exp(-((y + 88) / 24) ** 2)
        ridge = 2.6 * np.exp(-((y + 62) / 7.5) ** 2) + 2.6 * np.exp(-((y + 86) / 7.5) ** 2) + 1.4 * np.clip((-136 - y) / 9, 0, 1)
        zf = zf + ridge
        zc = (zb - swell + zf) / 2; hd = (zf - zb + swell) / 2
        a, b = S.superellipse(T + .25, halfw(y), hd, 2.5)
        return np.stack([a, y + 0 * a, zc + b], -1)
    vs = np.linspace(0, 1, 24)
    S.loft(ch, 'grip', sec, vs, BODY, 'grip', 'body', nu=36, density=1.0, cap0=False, cap1=False)
    T = np.linspace(0, 1, 36, endpoint=False); y = y1; zb, zf = grip_back(y), grip_front(y) + 1.4; zc = (zb + zf) / 2
    a, b = S.superellipse(T, halfw(y) + 1.0, (zf - zb) / 2 + 1.0, 2.5)
    S.yplate(ch, 'gripcap', np.stack([zc + b, a], 1), y1 - 4.5, y1 + .4, BODY, 'brass', 'body', b_bottom=1.4, b_top=.3, density=.9)


# ============================================================================================ stock
def stock_top(t): return 69.0 - 9.0 * t
def stock_bot(t): return -11.0 - 92.0 * t ** 1.35
def stock_hw(t): return 21.0 + 3.0 * np.clip(t * 1.4, 0, 1) ** .8


def stock_section(z, T, grow=0.0):
    t = np.clip((STOCK_Z[1] - z) / (STOCK_Z[1] - STOCK_Z[0]), 0, 1)
    top, bot, hw = stock_top(t), stock_bot(t), stock_hw(t)
    a, b = S.superellipse(T + .25, hw + grow, (top - bot) / 2 + grow, 3.2)
    return np.stack([a, (top + bot) / 2 + b, z + 0 * a], -1)


def stock(ch):
    g = 'body'; z0, z1 = STOCK_Z
    S.loft(ch, 'stock', lambda V, T: stock_section(z0 + V * (z1 - z0), T), np.linspace(0, 1, 20), BODY, 'enamel', g, nu=48, density=1.0,
           cap0=False, cap1=True, cap_material='rec')
    bp = lambda V, T: stock_section(np.full_like(V, z0), T, .8) + np.stack([0 * V, 0 * V, -11.0 * (1 - V)], -1)  # noqa: E731
    S.loft(ch, 'buttpad', bp, np.linspace(0, 1, 4), BODY, 'rubber', g, nu=48, density=.7, cap0=True, cap1=False)
    # a brass collar where the stock meets the receiver
    S.loft(ch, 'stockcollar', lambda V, T: stock_section(z1 - 10 + V * 10, T, 1.4 * (.4 + .6 * np.sqrt(np.clip(1 - (2 * V - 1) ** 2, 0, 1)))),
           np.linspace(0, 1, 5), BODY, 'brass', g, nu=48, density=1.0, cap0=False, cap1=False)


# ============================================================================================ fore-end
def hg_section(z, T, grow=0.0):
    z0, z1 = HG_Z
    taper = np.clip((z - (z1 - 36)) / 36, 0, 1) ** 1.6
    hw = HG_HW - 7 * taper; hh = HG_HH - 9 * taper; cy = HG_CY + 5 * taper
    a, b = S.superellipse(T + .25, hw + grow, hh + grow, 2.35)
    return np.stack([a, cy + b, z + 0 * a], -1)


def handguard(ch):
    g = 'body'; z0, z1 = HG_Z
    S.loft(ch, 'hg', lambda V, T: hg_section(z0 + V * (z1 - z0), T), np.linspace(0, 1, 24), BODY, 'enamel', g, nu=56, density=1.0,
           cap0=True, cap1=True, cap_material='rec')
    for k, (za, zb) in enumerate(((178.0, 190.0), (458.0, 470.5))):
        def sec(V, T, za=za, zb=zb):
            V = np.asarray(V, float); roll = .35 + .65 * np.sqrt(np.clip(1 - (2 * V - 1) ** 2, 0, 1))
            return hg_section(za + V * (zb - za), T, 1.6 * roll)
        S.loft(ch, 'ferrule%d' % k, sec, np.linspace(0, 1, 6), BODY, 'brass', g, nu=56, density=1.0, cap0=False, cap1=False)
    # heat shroud over the top half: a crescent shell standing 3 mm proud of the handguard
    def shroud(V, T):
        z = SHROUD_Z[0] + V * (SHROUD_Z[1] - SHROUD_Z[0]); T = np.asarray(T, float)
        a0, a1 = np.radians(18), np.radians(162)
        outer = T < .5; u = np.where(outer, T / .5, (1 - T) / .5)
        ang = a0 + u * (a1 - a0)
        r_out = 3.4 * np.sin(ang) ** .6 + .6
        p_out = hg_section(z, (ang / (2 * np.pi) - .25) % 1.0, 0.0)
        nrm = np.stack([np.cos(ang), np.sin(ang) * HG_HW / HG_HH], -1); nrm /= np.linalg.norm(nrm, axis=-1, keepdims=True)
        grow = np.where(outer, r_out, -2.5)
        return p_out + np.stack([nrm[..., 0] * grow, nrm[..., 1] * grow, 0 * grow], -1)
    S.loft(ch, 'shroud', shroud, np.linspace(0, 1, 22), BODY, 'shroud', g, nu=64, density=1.0, cap0=True, cap1=True, cap_material='rec')
    # carry handle standing on the shroud
    outer = F([(226, 70), (244, 70), (262, 104), (300, 104), (318, 70), (336, 70), (322, 116), (240, 116)], [2, 3, 6, 6, 3, 2, 8, 8])
    S.xplate(ch, 'carry', outer, -5.0, 5.0, BODY, 'steel', g, b_left=1.2, b_right=1.2, density=.9)
    S.revolve(ch, 'carry.sleeve', [(254, 0), (254, 7.4), (256, 8.6), (306, 8.6), (308, 7.4), (308, 0)], (0, 111.0, 0), (0, 0, 1), BODY, 'grip', g,
              nseg=20, density=1.0)


def barrel(ch):
    g = 'body'
    S.revolve(ch, 'barrel.hidden', [(176, 0), (176, 12.0), (462, 12.0)], (0, BORE_Y, 0), (0, 0, 1), BODY, 'barrel', g, nseg=16, density=.12)
    S.revolve(ch, 'barrel', [(462, 12.8), (520, 12.6), (760, 12.0), (775, 12.0), (855, 11.2), (855.01, 0)], (0, BORE_Y, 0), (0, 0, 1), BODY,
              'barrel', g, nseg=28, density=.8)
    # gas cylinder under the barrel and the block that ties both
    S.revolve(ch, 'gastube', [(466, 0), (466, 8.0), (470, 9.0), (742, 9.0)], (0, 12.0, 0), (0, 0, 1), BODY, 'steel', g, nseg=20, density=.8)
    S.zsolid(ch, 'gasblock', [(15.0, 1.0), (15.0, 55.0), (-15.0, 55.0), (-15.0, 1.0)], [6, 9, 9, 6], 742.0, 772.0, BODY, 'steel', g,
             b0=1.4, b1=1.4, density=1.0)
    S.revolve(ch, 'gasplug', [(772, 0), (772, 7.0), (781, 7.0), (782.5, 5.8), (783, 0)], (0, 12.0, 0), (0, 0, 1), BODY, 'brass', g, nseg=18, density=1.0)
    # front sight: a barrel band and a blade with ears
    S.revolve(ch, 'fsight.band', [(796, 12.0), (797, 15.2), (818, 15.2), (819, 12.0)], (0, BORE_Y, 0), (0, 0, 1), BODY, 'steel', g, nseg=24, density=1.0)
    S.xplate(ch, 'fsight.post', F([(800, 52), (815, 52), (812, 86), (806, 88), (802, 84)], [1, 1, 2, 2, 2]), -2.0, 2.0, BODY, 'steel', g,
             b_left=.6, b_right=.6, density=1.0)
    for sgn in (1, -1):
        x0, x1 = (5.0, 8.5) if sgn > 0 else (-8.5, -5.0)
        S.xplate(ch, 'fsight.ear%+d' % sgn, F([(799, 52), (817, 52), (814, 82), (806, 84)], [1, 1, 2, 3]), x0, x1, BODY, 'steel', g,
                 b_left=.6, b_right=.6, density=.9)
    flash_hider(ch)


def flash_hider(ch):
    g = 'body'; R = 14.0; z0, z1 = 852.0, 907.0
    poly = [(R * np.cos(a), BORE_Y + R * np.sin(a)) for a in np.radians(np.arange(6) * 60 + 30)]
    fil = 3.0; face = 2 * R * np.sin(np.radians(30)) - 2 * fil * np.tan(np.radians(30))
    lengths = {0: 30.0, 1: 34.0, 2: 31.0, 3: 0, 4: 33.0, 5: 29.0}
    holes = {f: [S.slot_loop(L, 3.6, face / 2, z1 - 6 - L / 2, 90.0, seg=.7)] for f, L in lengths.items() if L}
    S.polytube(ch, 'fh', poly, fil, z0, z1, 2.8, BODY, 'barrel', 'cavity', g, face_holes=holes, density=1.0, in_density=.3, end_bevel=.8)
    S.revolve(ch, 'fh.crown', [(z1, 11.9), (z1 + 2.2, 11.4), (MUZZLE_Z, 10.6)], (0, BORE_Y, 0), (0, 0, 1), BODY, 'barrel', g, nseg=36, density=1.0)
    S.disc(ch, 'fh.face', (0, BORE_Y, MUZZLE_Z), (0, 0, 1), 10.6, BODY, 'barrel', g, r_in=6.5, n=36, density=1.0)
    S.revolve(ch, 'fh.bore', [(z0 + 4, 6.5), (MUZZLE_Z - .01, 6.5)], (0, BORE_Y, 0), (0, 0, 1), BODY, 'cavity', g, nseg=24, inward=True, density=.3)
    S.disc(ch, 'fh.bore.end', (0, BORE_Y, z0 + 4), (0, 0, 1), 6.5, BODY, 'cavity', g, n=24, density=.3)


def bipod(ch):
    g = 'body'
    S.zsolid(ch, 'bipod.yoke', [(20.0, -4.0), (20.0, 22.0), (-20.0, 22.0), (-20.0, -4.0)], [5, 8, 8, 5], 716.0, 740.0, BODY, 'steel', g,
             b0=1.2, b1=1.2, density=1.0)
    for sgn in (1, -1):
        cx = sgn * 15.0
        S.revolve(ch, 'bipod.pin%+d' % sgn, [(-.5, 0), (-.5, 5.0), (1.0, 5.0), (2.0, 4.0), (2.4, 0)], (sgn * 20.0, 8.0, 728.0), (sgn, 0, 0), BODY, 'brass', g,
                  nseg=16, density=1.0)
        S.zsolid(ch, 'bipod.leg%+d' % sgn, [(cx + 4.0, -12.0), (cx + 4.0, -2.0), (cx - 4.0, -2.0), (cx - 4.0, -12.0)], [2.5, 2.5, 2.5, 2.5], 520.0, 722.0,
                 BODY, 'steel', g, b0=1.2, b1=1.2, density=.8)
        S.zsolid(ch, 'bipod.collar%+d' % sgn, [(cx + 5.4, -13.4), (cx + 5.4, -.6), (cx - 5.4, -.6), (cx - 5.4, -13.4)], [3, 3, 3, 3], 612.0, 626.0,
                 BODY, 'brass', g, b0=1.0, b1=1.0, density=1.0)
        foot = F([(496, -16), (532, -16), (536, -9), (530, -3), (500, -4), (492, -9)], [3, 3, 3, 3, 3, 3])
        x0, x1 = (cx - 6.5, cx + 6.5)
        S.xplate(ch, 'bipod.foot%+d' % sgn, foot, x0, x1, BODY, 'steel', g, b_left=1.2, b_right=1.2, density=.8)


# ============================================================================================ feed cover (m60-main#8)
LID_SEC = [(LID_X, LID_Y[0]), (LID_X, 82.0), (20.0, LID_Y[1]), (-20.0, LID_Y[1]), (-LID_X, 82.0), (-LID_X, LID_Y[0])]
LID_R = [2.6, 4.0, 5.0, 5.0, 4.0, 2.6]


def cover(ch):
    g = 'cover'
    aT, eT = _face_frame(LID_SEC, LID_R, 2)
    z0, z1, hw = LID_PANEL
    panel = _to_top(F([(z0, -hw), (z1, -hw), (z1, hw), (z0, hw)], 5.0, 1.0), aT, eT)
    S.zsolid(ch, 'lid', LID_SEC, LID_R, LID_Z[0], LID_Z[1], COVER, 'cover', g, b0=1.5, b1=1.5,
             face_holes={2: [dict(loop=panel, depth=.9, b=.45, floor_material='panel_c', density=1.0)]},
             face_material={5: 'rec_in'}, face_density={5: .25}, density=1.0)
    # rear latch the hand lifts (the game's cover grab is above it), brass
    S.zsolid(ch, 'latch', [(12.0, 86.0), (12.0, 94.0), (8.0, 98.0), (-8.0, 98.0), (-12.0, 94.0), (-12.0, 86.0)], [1.8, 2, 3, 3, 2, 1.8],
             LID_Z[0] - 3.0, LID_Z[0] + 22.0, COVER, 'brass', g, b0=1.2, b1=1.0, density=1.0)
    # two pressed stiffening ribs along the lid sides
    for sgn in (1, -1):
        x0, x1 = (LID_X - .4, LID_X + 1.4) if sgn > 0 else (-LID_X - 1.4, -LID_X + .4)
        S.xplate(ch, 'lid.rib%+d' % sgn, rect(LID_Z[0] + 30, LID_Z[1] - 18, 76.0, 80.0, 1.9), x0, x1, COVER, 'cover', g, b_left=.5, b_right=.5, density=.6)


# ============================================================================================ charging knob (m60-main#10)
def knob(ch):
    g = 'knob'; hx, hy, hz = D.HANDLE_HOME
    half = 26.8
    prof = [(-half, 0), (-half, 3.6), (-half + 1.2, 4.6), (-10.5, 4.6), (-10.0, 7.8), (-8.5, 9.0), (-4.0, 8.2), (0.0, 9.0), (4.0, 8.2),
            (8.5, 9.0), (10.0, 7.8), (10.5, 4.6), (half - 1.2, 4.6), (half, 3.6), (half, 0)]
    S.revolve(ch, 'knob', prof, (hx, hy, hz), (1, 0, 0), KNOB, 'knob', g, nseg=20, density=1.3)


# ============================================================================================ ammo box (m60-donor#0)
def box(ch):
    g = 'box'
    z0, z1 = BOX_Z; y0, y1 = BOX_Y; x0, x1 = BOX_X
    out = rect(z0, z1, y0, y1, 6.0)
    pz0, pz1, py0, py1 = BOX_PANEL
    S.xplate(ch, 'box', out, x0, x1, BOX, 'box', g, b_left=2.0, b_right=2.0,
             left=[dict(loop=rect(pz0, pz1, py0, py1, 5.0), depth=1.0, b=.5, floor_material='panel_b', density=1.0)], density=1.0)
    # lid with a hinge barrel on the outer edge, a feed mouth lip at the gun side and a flat bail
    S.yplate(ch, 'box.lid', rect(z0 - 3, z1 + 3, x0 - 3, x1 + 3, 3.0), y1 - .5, y1 + 5.0, BOX, 'box', g, b_bottom=.6, b_top=1.4, density=.8)
    S.revolve(ch, 'box.hinge', [(z0 - 2, 0), (z0 - 2, 3.2), (z1 + 2, 3.2), (z1 + 2, 0)], (x0 - 2.5, y1 + 2.5, 0), (0, 0, 1), BOX, 'brass', g,
              nseg=12, density=.8)
    S.yplate(ch, 'box.mouth', rect(z0 + 1, z1 - 1, x1 - 16, x1 - 1, 2.0), y1 + 4.5, y1 + 9.5, BOX, 'brass', g, b_bottom=0, b_top=1.0, density=.8)
    for k, x in enumerate((-196.0, -128.0)):
        S.revolve(ch, 'box.bailpin%d' % k, [(-.5, 0), (-.5, 4.0), (2.5, 4.0), (3.5, 0)], (x, y1 + 4.5, 2.0), (0, 1, 0), BOX, 'brass', g, nseg=12, density=.8)
    S.revolve(ch, 'box.bail', [(-196.0, 0), (-196.0, 2.4), (-128.0, 2.4), (-128.0, 0)], (0, y1 + 7.0, 2.0), (1, 0, 0), BOX, 'brass', g, nseg=10, density=.8)
    # latch on the front face and corner straps
    S.zplate(ch, 'box.latch', F([(-176, -14), (-150, -14), (-150, 8), (-176, 8)], 3.0), z1 - .4, z1 + 3.0, BOX, 'brass', g, b_rear=0, b_front=1.0,
             density=1.0)
    # mounting tongue reaching to the receiver wall, above the charging slot
    S.yplate(ch, 'box.tongue', rect(-24, 30, x1 - 2, -REC_X - .2, 2.0), 12.5, 19.0, BOX, 'steel', g, b_bottom=.8, b_top=.8, density=.6)


# ============================================================================================ texel budget
def _n(*prefixes): return lambda c: c.name.startswith(prefixes)


DENSITY = [
    (lambda c: c.material.startswith('panel_'), 3.2),
    (lambda c: c.name.startswith('lid.f2'), 2.4),
    (_n('floor', 'bolt', 'barrel.hidden', 'fh.bore', 'endplate', 'tray', 'top.'), .3),
    (lambda c: c.name.startswith('wall') and c.material == 'rec_in', .25),
    (_n('wall.r.c1', 'wall.l.c0'), .3),        # inner faces of the walls
    (_n('wall'), 1.3),
    (_n('box.f', 'box.c'), 1.0), (_n('box'), .75),
    (_n('lid.f5'), .25), (_n('lid'), 1.3), (_n('latch'), 1.0),
    (_n('stock.s'), 1.35), (_n('hg.s'), 1.35), (_n('shroud.s'), 1.6), (_n('grip'), 1.1),
    (_n('housing'), .8), (_n('knob'), 1.2),
    (_n('barrel', 'gastube', 'bipod'), .7),
]


def build():
    ch = []
    receiver(ch); lower(ch); grip(ch); stock(ch); handguard(ch); barrel(ch); bipod(ch); cover(ch); knob(ch); box(ch)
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

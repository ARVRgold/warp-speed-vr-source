"""MP5 BANSHEE: an original roller-delayed 9 mm SMG in the MP5 family for SPEED, built as clean separate solids
(millimetres, model space). Design: ~/ashfall/campaign/speed/weapons/mp5/DESIGN.md. Datums: mp5_datums.py.

Three rigid groups:
  body  (mp5#0)  receiver with its pressed channels, port and charging slot, claw mount, drum and hooded sights,
                 cocking tube, handguard and its tartan wrap, barrel nose, trigger housing, grip, guard, trigger,
                 controls, magazine housing, A2-style stock, leather sleeve, laces, studs, safety pin
  mag   (mp5#5)  the complete magazine (the game copies it into the offered and held magazine)
  bolt  (mp5#6)  paddle handle and stem, bolt carrier and bolt head (moves back with the game's BoltTravel)
Slots mp5#1..#4 are emptied so the source body never shows through.

v3 (W2b shape pass): the receiver carries the hand-to-bore height (y 6 to 96, pressed ribs, deflector, a collar into
the tube) and the trigger housing is short; a slim tapered handguard hangs under a separate, clear cocking tube;
the magazine curves below the game's magazine home and `slot_anchors` keeps its bounds centre on that home; grip at
22/23 degrees pivoted at the glove's height; A2-style stock. "As built" numbers: DESIGN.md. v2 source: work/mp5_model.v2.py.
"""
import numpy as np
from fine import kit
from . import shapes as S
from . import mp5_datums as D
from .mk18_model import sweep3

BODY, MAG, BOLT = 'mp5#0', 'mp5#5', 'mp5#6'
ART_OFFSET = {'mp5': (0, 0, 0)}
EMPTY_SLOTS = ['mp5#%d' % i for i in range(1, 5)]
GROUPS = ('body', 'mag', 'bolt')

BORE_Y = D.BORE_Y
REC_HALF = 21.0          # receiver sides
REC_BOT = 6.0            # receiver lower edge (v3: down from 24 so the receiver, not the trigger housing, carries the height)
REC_TOP = 96.0           # crown
REC_Z = (-76.0, 250.0)
CROWN_R = 20.6                         # crown half-round (a hair under the half width so the top face survives)
CROWN_C = REC_TOP - CROWN_R
CHAN_Y = (57.0, 73.0)    # pressed channel on both sides
RIB_Y = (15.0, 24.0)     # the lower pressed rib (an indent) on both sides
PORT = dict(z=(172.0, 240.0), y=(28.6, 53.0))
SLOT = dict(z=(-1.0, 109.0), y=(59.0, 69.0))
TUBE_Y, TUBE_R, TUBE_Z = 81.0, 12.5, (246.0, 552.0)
HG_Z = (256.0, 478.0)    # v3: ends 44 mm short of the front sight block, so the barrel and the tube show between
WRAP_Z = (298.0, 450.0)  # the tartan band
RAIL_TOP = D.OPTIC_FOOT['y'][0]      # 103.9: the code reflex's foot sits on it
SIGHT_Y = 111.0
MUZZLE_Z = D.MUZZLE[2]


def F(pts, r, seg=1.5):
    return S.fillet_loop(np.asarray(pts, float), r, seg)


def _u(v): v = np.asarray(v, float); return v / np.linalg.norm(v)


# ============================================================================================ magazine centreline
# z = 212 + 0.15 d + 0.000388 d^2 with d = 25 - y: leans 8.5 degrees in the well; passes through the game's magazine
# home (z 243.4 at y -125.65). v3: below the home (and so below the game's feed-axis slices at 56% and 83% of the
# magazine's height, y -109 and -21, R24MagazineClearance.DownwardAxis) an extra K e^2 (e = y_home - y) bends the
# lower half forward to about 40 degrees at the base: the MP5's banana curve, with the insertion axis unchanged.
MZ0, MZ1, MZ2 = 212.0, .15, (243.4360492 - 212.0 - .15 * 150.6524375) / 150.6524375 ** 2
MAG_CURVE_Y, MAG_CURVE_K = D.MAG_HOME[1], .00155     # the bend starts at the magazine home's height (y -125.65)


def mag_zc(y):
    y = np.asarray(y, float); d = 25.0 - y; e = np.clip(MAG_CURVE_Y - y, 0, None)
    return MZ0 + MZ1 * d + MZ2 * d * d + MAG_CURVE_K * e * e


def mag_slope(y):
    """dz/d(-y) of the centreline."""
    y = np.asarray(y, float); d = 25.0 - y; e = np.clip(MAG_CURVE_Y - y, 0, None); return MZ1 + 2 * MZ2 * d + 2 * MAG_CURVE_K * e


# ============================================================================================ receiver
def receiver(ch):
    """Stamped receiver: tall flat sides under a half-round crown, two pressed indents along each side (the long upper
    channel and a narrow lower rib), the port on the right with a brass-deflector bump behind it, the charging slot in
    the left channel's floor, an end cap at the back and a collar that rolls the crown down into the cocking tube."""
    g = 'body'
    sec = [(REC_HALF, REC_BOT), (REC_HALF, REC_TOP), (-REC_HALF, REC_TOP), (-REC_HALF, REC_BOT)]
    radii = [2.2, CROWN_R, CROWN_R, 2.2]
    cs = S._corners(S.ccw(np.array(sec, float)), radii)

    def face_s(face, y):     # s on a vertical side face for a given y (face 0 runs up the right side, face 2 down the left)
        a = cs[face][1]; return abs(y - a[1])
    cy = lambda lo, hi: (lo + hi) / 2  # noqa: E731
    port = S.rrect_loop(PORT['y'][1] - PORT['y'][0], PORT['z'][1] - PORT['z'][0], 3.0, cx=face_s(0, cy(*PORT['y'])), cy=cy(*PORT['z']))
    chan_r = S.rrect_loop(CHAN_Y[1] - CHAN_Y[0], 288.0, 7.0, cx=face_s(0, cy(*CHAN_Y)), cy=82.0)          # z -62..226
    rib = lambda face: S.rrect_loop(RIB_Y[1] - RIB_Y[0], 290.0, 4.4, cx=face_s(face, cy(*RIB_Y)), cy=87.0)  # noqa: E731  z -58..232
    # left channel: its floor is a separate plate so the charging slot (with the HK slap notch rising at its rear)
    # can be cut into it
    chan_l = S.rrect_loop(CHAN_Y[1] - CHAN_Y[0], 288.0, 7.0, cx=face_s(2, cy(*CHAN_Y)), cy=82.0)
    S.zsolid(ch, 'rec', sec, radii, REC_Z[0], REC_Z[1], BODY, 'paint', g, b0=1.4, b1=2.0,
             face_holes={0: [dict(loop=port, depth=40.0, b=1.0, material='paint_in', floor_material='cavity'),
                             dict(loop=chan_r, depth=1.4, b=1.1), dict(loop=rib(0), depth=1.2, b=.9)],
                         2: [dict(loop=chan_l, depth=1.4, b=1.1, floor=False), dict(loop=rib(2), depth=1.2, b=.9)]},
             face_material={3: 'paint_in'}, face_density={0: 1.4, 2: 1.4, 3: .2}, density=1.0)
    z0, z1 = SLOT['z']; yb, yt = SLOT['y']
    slot = F([(z0 + 10.0, yt), (z1, yt), (z1, yb), (z0, yb), (z0, 71.6), (z0 + 10.0, 71.6)], [0, 4.0, 4.0, 3.0, 2.6, 2.6], seg=.8)
    floor_x = -REC_HALF + 1.4
    S.xplate(ch, 'chanfloor.l', S.rrect_loop(288.0, CHAN_Y[1] - CHAN_Y[0], 7.0, cx=82.0, cy=cy(*CHAN_Y)), floor_x, floor_x + 10.0, BODY, 'paint', g,
             b_left=0, b_right=0, left=[dict(loop=slot, depth=9.0, b=.8, material='paint_in', floor_material='cavity')], density=1.35)
    # chamber mouth on the front wall of the port tunnel (seen with the bolt back)
    S.disc(ch, 'chamber.face', (0, BORE_Y, PORT['z'][1] - .4), (0, 0, -1), 9.6, BODY, 'steel_in', g, r_in=5.4, density=.8)
    S.disc(ch, 'chamber.bore', (0, BORE_Y, PORT['z'][1] - .45), (0, 0, -1), 5.5, BODY, 'cavity', g, density=.4)
    # brass deflector: a rounded pressed bump just behind the port
    S.xplate(ch, 'deflector', F([(148.0, 33.0), (167.0, 33.0), (169.0, 52.0), (158.0, 54.0)], [3.0, 3.0, 4.0, 5.0]), REC_HALF - .6, REC_HALF + 3.6, BODY, 'paint', g,
             b_left=0, b_right=1.9, density=1.2)
    # end cap (stock mount) behind the receiver
    cap = [(REC_HALF + 1.2, REC_BOT - 2.0), (REC_HALF + 1.2, REC_TOP + 1.2), (-REC_HALF - 1.2, REC_TOP + 1.2), (-REC_HALF - 1.2, REC_BOT - 2.0)]
    S.zsolid(ch, 'endcap', cap, [1.4, CROWN_R + 1.2, CROWN_R + 1.2, 1.4], -88.0, -73.0, BODY, 'paint', g, b0=.8, b1=1.2, density=.9)
    # collar: the crown rolls down into the cocking tube (a circle easing from the crown's round to the tube's)

    def col(V, T):
        s = V * V * (3 - 2 * V); r = CROWN_R - .3 + (TUBE_R + .5 - CROWN_R + .3) * s; yc = CROWN_C + (TUBE_Y - CROWN_C) * s
        z = 243.0 + V * 21.0; th = T * S.TAU
        return np.stack([r * np.cos(th), yc + r * np.sin(th), z + 0 * th], -1)
    S.loft(ch, 'collar', col, np.linspace(0, 1, 11), BODY, 'paint', g, nu=40, density=1.0, cap0=False, cap1=False)
    # a buffer pin through the receiver behind the port; the housing pins are in lower()
    for sgn in (1, -1):
        S.revolve(ch, 'pin.mid.%+d' % sgn, [(-.6, 0), (-.6, 3.0), (.7, 3.0), (1.2, 2.3), (1.2, 0)], (sgn * REC_HALF, 36.0, 128.0), (sgn, 0, 0), BODY, 'steel', g, nseg=12, density=1.1)


def claw_mount(ch):
    """HK-style claw mount: an arched saddle on the crown, four claws gripping the crown's flanks, a cross lever on the
    right, a low rail on top (its top carries the code reflex's foot)."""
    g = 'body'; z0, z1 = 60.0, 168.0
    ro, ri = CROWN_R + 3.4, CROWN_R - .3; c = CROWN_C
    th = np.radians(np.linspace(22, 158, 17))
    outer = np.stack([ro * np.cos(th), c + ro * np.sin(th)], 1); inner = np.stack([ri * np.cos(th[::-1]), c + ri * np.sin(th[::-1])], 1)
    sec = np.vstack([outer, inner]); radii = np.zeros(len(sec)); radii[[0, len(outer) - 1, len(outer), len(sec) - 1]] = .6
    S.zsolid(ch, 'claw.saddle', sec, radii, z0, z1, BODY, 'steel', g, b0=.5, b1=.5, density=1.0)
    # rail on top: a comb with 10 mm pitch, teeth to RAIL_TOP
    pts = [(z0 + 4, c + ro - 3.0), (z1 - 4, c + ro - 3.0)]; top = []; z = z1 - 6.0; zs = []
    while z - 5.2 > z0 + 6: zs.append((z - 5.2, z)); z -= 10.0
    for k, (a, b) in enumerate(zs):
        top += [(b, RAIL_TOP), (a, RAIL_TOP)]
        if k + 1 < len(zs): top += [(a, RAIL_TOP - 2.6), (zs[k + 1][1], RAIL_TOP - 2.6)]
    top = [(z1 - 4, RAIL_TOP - 2.6)] + top + [(zs[-1][0], RAIL_TOP - 2.6), (z0 + 4, RAIL_TOP - 2.6)]
    loop = S.fillet_loop(np.array(pts + top, float), .6, seg=.5)
    S.xplate(ch, 'claw.rail', loop, -8.0, 8.0, BODY, 'rail', g, b_left=.6, b_right=.6, kind='chamfer', density=1.0)
    # claws: hooked feet over the crown's flanks at the saddle's ends
    for sgn in (1, -1):
        for zc in (z0 + 9.0, z1 - 9.0):
            a = np.radians(22.0); p = np.array([sgn * (ro - .8) * np.cos(a), c + (ro - .8) * np.sin(a)])
            claw = F([(zc - 6.5, p[1] + 3.0), (zc + 6.5, p[1] + 3.0), (zc + 5.5, p[1] - 6.0), (zc - 5.5, p[1] - 6.0)], [1.2, 1.2, 2.0, 2.0])
            x0, x1 = (p[0] - 1.2, p[0] + 2.4) if sgn > 0 else (p[0] - 2.4, p[0] + 1.2)
            S.xplate(ch, 'claw.foot%+d.%d' % (sgn, zc), claw, x0, x1, BODY, 'steel', g, b_left=.7, b_right=.7, density=1.2)
    # locking lever on the right flank and its cross bolt
    S.revolve(ch, 'claw.bolt', [(-1, 0), (-1, 4.2), (ro * 2 + 2, 4.2), (ro * 2 + 2, 0)], (-ro - 1.0, c + 8.0, z1 - 20.0), (1, 0, 0), BODY, 'steel', g, nseg=12, density=.8)
    lever = F([(z1 - 27.0, c + 2.0), (z1 - 13.0, c + 2.0), (z1 - 14.5, c + 14.0), (z1 - 55.0, c + 12.0), (z1 - 56.0, c + 6.5), (z1 - 27.0, c + 4.0)], [2, 3, 3, 3, 3, 2])
    S.xplate(ch, 'claw.lever', lever, ro + .2, ro + 3.2, BODY, 'steel', g, b_left=0, b_right=1.0, density=1.2)


def drum_sight(ch):
    """HK-style rotary drum on a raised, stepped base at the back of the crown: big enough to read in the side view,
    its top (y 123) under the code reflex's window (y 129)."""
    g = 'body'; zc = -46.0; y0 = REC_TOP + 6.5; rd = 15.0
    base = F([(-80, CROWN_C + 12.0), (-10, CROWN_C + 12.0), (-16, REC_TOP + 2.5), (-24, y0 + .8), (-70, y0 + .8), (-76, REC_TOP + 2.5)], [3, 3, 4, 3, 3, 4])
    S.xplate(ch, 'drum.base', base, -16.0, 16.0, BODY, 'paint', g, b_left=2.0, b_right=2.0, density=1.1)
    # drum: vertical axis, flanged and knurled rims, four apertures (one dark hole fore and aft)
    S.revolve(ch, 'drum', [(0, 0), (0, rd - 1.6), (.7, rd), (2.8, rd), (3.3, rd - .9), (17.2, rd - .9), (17.7, rd), (19.8, rd), (20.5, rd - 1.6), (20.5, 0)],
              (0, y0, zc), (0, 1, 0), BODY, 'drum', g, nseg=32, density=1.3)
    rr = rd - .9; ya = y0 + 10.25
    for k, dz in enumerate((-1, 1)):
        S.disc(ch, 'drum.hole%d' % k, (0, ya, zc + dz * (rr + .05)), (0, 0, dz), 2.1, BODY, 'cavity', g, density=.8)
        S.disc(ch, 'drum.ring%d' % k, (0, ya, zc + dz * (rr + .02)), (0, 0, dz), 3.8, BODY, 'steel', g, r_in=2.1, density=.8)
    for k, ang in enumerate((90, -90)):     # the side apertures (smaller), a slightly different style
        a = np.radians(ang); d = np.array([np.sin(a), 0, np.cos(a)])
        S.disc(ch, 'drum.side%d' % k, np.array([0, ya + 2.0, zc]) + d * (rr + .05), d, 1.5, BODY, 'cavity', g, density=.6)
    S.revolve(ch, 'drum.screw', [(-1, 0), (-1, 3.2), (3.8, 3.2), (3.8, 0)], (16.0, y0 - 6.0, zc), (1, 0, 0), BODY, 'steel', g, nseg=12, density=1.0)


def front_end(ch):
    g = 'body'
    S.revolve(ch, 'tube', [(TUBE_Z[0], 0), (TUBE_Z[0], TUBE_R), (TUBE_Z[1] - 1.2, TUBE_R), (TUBE_Z[1], TUBE_R - 1.2), (TUBE_Z[1], 0)],
              (0, TUBE_Y, 0), (0, 0, 1), BODY, 'paint', g, nseg=36, density=1.0)
    S.revolve(ch, 'tube.cap', [(TUBE_Z[1] - .5, 8.6), (TUBE_Z[1] + 4.5, 8.6), (TUBE_Z[1] + 5.5, 7.4), (TUBE_Z[1] + 5.5, 0)], (0, TUBE_Y, 0), (0, 0, 1), BODY, 'steel', g, nseg=20, density=.9)
    # front sight block clamping tube and barrel, with the hood ring on a neck
    blk = [(14.5, 30.0), (14.5, 96.0), (-14.5, 96.0), (-14.5, 30.0)]
    S.zsolid(ch, 'fsb', blk, [5.0, 8.0, 8.0, 5.0], 522.0, 556.0, BODY, 'paint', g, b0=1.8, b1=1.8, density=1.1)
    S.xplate(ch, 'fsb.neck', F([(527, 92), (553, 92), (550, SIGHT_Y - 11.6), (530, SIGHT_Y - 11.6)], [1, 1, 3, 3]), -6.5, 6.5, BODY, 'paint', g, b_left=1.2, b_right=1.2, density=1.0)
    S.revolve(ch, 'fsb.hood', [(527.0, 10.6), (527.0, 12.6), (528.2, 13.2), (550.8, 13.2), (552.0, 12.6), (552.0, 10.6)], (0, SIGHT_Y, 0), (0, 0, 1), BODY, 'paint', g, nseg=30, density=1.2)
    S.revolve(ch, 'fsb.hood_in', [(552.0, 10.6), (527.0, 10.6)], (0, SIGHT_Y, 0), (0, 0, 1), BODY, 'paint_in', g, nseg=24, density=.6, inward=True)
    S.xplate(ch, 'fsb.post', F([(536.0, SIGHT_Y - 11.5), (543.0, SIGHT_Y - 11.5), (541.0, SIGHT_Y + .4), (538.0, SIGHT_Y + .4)], [.3, .3, .6, .6]), -1.0, 1.0, BODY, 'steel', g,
             b_left=.3, b_right=.3, density=1.0)
    # a sling loop on the block's left
    S.revolve(ch, 'fsb.loop', [(-.5, 0), (-.5, 3.2), (4.0, 3.2), (4.0, 0)], (-14.5, 60.0, 539.0), (-1, 0, 0), BODY, 'steel', g, nseg=12, density=.8)
    # barrel: hidden under the handguard, bare between the handguard and the sight block, then the nose with three
    # lugs and a thread cap
    S.revolve(ch, 'barrel.hidden', [(PORT['z'][1] - .5, 0), (PORT['z'][1] - .5, 9.4), (HG_Z[1] - 6.0, 9.4)], (0, BORE_Y, 0), (0, 0, 1), BODY, 'barrel', g, nseg=16, density=.12)
    S.revolve(ch, 'barrel.mid', [(HG_Z[1] - 8.0, 9.4), (523.0, 9.4)], (0, BORE_Y, 0), (0, 0, 1), BODY, 'barrel', g, nseg=28, density=.9)
    S.revolve(ch, 'barrel', [(554, 10.3), (566, 10.3), (566, 9.6), (601, 9.6)], (0, BORE_Y, 0), (0, 0, 1), BODY, 'barrel', g, nseg=28, density=1.0)
    for k in range(3):
        a = np.radians(90 + 120 * k); u = np.array([np.cos(a), np.sin(a), 0]); w = np.array([-np.sin(a), np.cos(a), 0])
        S.plate(ch, 'barrel.lug%d' % k, (0, BORE_Y, 0), w, (0, 0, 1), F([(-3.6, 567.0), (3.6, 567.0), (3.6, 587.0), (-3.6, 587.0)], [1.0, 1.4, 1.4, 1.0]), 8.6, 13.4, BODY, 'barrel', g,
                b0=.3, b1=1.0, density=1.0)
    S.revolve(ch, 'muzzle.cap', [(599.5, 9.6), (600.5, 11.6), (617.6, 11.6), (MUZZLE_Z, 9.8), (MUZZLE_Z, 6.4), (611.0, 4.6)], (0, BORE_Y, 0), (0, 0, 1), BODY, 'muzzle', g, nseg=30, density=1.1)
    S.disc(ch, 'muzzle.bore', (0, BORE_Y, 611.0), (0, 0, 1), 4.7, BODY, 'cavity', g, density=.4)


# ============================================================================================ handguard
def _hg_section(z, extra=0.0):
    """Handguard section at z: (y bottom, y top, half width). Slim MP5 handguard: a lip at the rear where it meets the
    receiver, then it narrows forward and its bottom line rises; the top tucks under the cocking tube."""
    t = np.clip((z - HG_Z[0]) / (HG_Z[1] - HG_Z[0]), 0, 1)
    lip = np.clip((z - HG_Z[0] - 7.0) / 9.0, 0, 1); lip = 1 - lip * lip * (3 - 2 * lip)       # 1 for the first 7 mm, gone by 16 mm
    bot = 3.0 + 12.0 * t ** 1.15 - 3.6 * lip
    hw = 16.6 - 2.0 * t + 2.8 * lip
    return bot - extra, 71.0 + extra * .2, hw + extra


def handguard(ch):
    g = 'body'

    def make(name, z0, z1, extra, material, density, end_round=2.2, cap=True, n_mid=24, nu=36, nose_round=7.0, nose=.16):
        def sec(V, T):
            z = z0 + V * (z1 - z0)
            bot, top, hw = _hg_section(z, extra)
            er = max(end_round, 1e-6); e0 = np.clip((z - z0) / er, 0, 1); e1 = np.clip((z1 - z) / max(nose_round, 1e-6), 0, 1)
            shrink = (1 - .085 * (1 - np.sqrt(1 - (1 - e0) ** 2))) * (1 - nose * (1 - np.sqrt(1 - (1 - e1) ** 2))) if end_round else 1.0
            yc = (bot + top) / 2; hh = (top - bot) / 2
            a, b = S.superellipse(T, hw, hh, 2.5)
            sn = np.clip(b / hh, -1, 1)
            a = a * (1 - .74 * np.clip(sn, 0, 1) ** 1.45) * (1 - .3 * np.clip(-sn, 0, 1) ** 1.5)    # narrow shoulders tucked under the tube, a round belly below
            return np.stack([a * shrink, yc + b * shrink, z + 0 * a], -1)
        n_end = 3 if end_round else 0
        lipv = np.linspace(0, 18.0 / (z1 - z0), 6) if name == 'hg' else []
        vs = np.unique(np.r_[np.linspace(0, end_round / (z1 - z0), n_end + 1), lipv, np.linspace(0, 1, n_mid), 1 - np.linspace(0, nose_round / (z1 - z0), 5 if end_round else 0)])
        return S.loft(ch, name, sec, vs, BODY, material, g, nu=nu, density=density, cap0=cap, cap1=cap)
    make('hg', HG_Z[0], HG_Z[1], 0.0, 'polymer', 1.1)
    for c in ch:
        if c.name.startswith('hg.cap'): c.material = 'polymer'
    # the tartan band, wound over the middle (frayed at its ends: paint)
    make('wrap', WRAP_Z[0], WRAP_Z[1], 1.3, 'tartan', 1.6, end_round=0.0, n_mid=20)


# ============================================================================================ trigger housing, grip, controls
# v3: the housing hangs from the receiver's new lower edge (y 6) and is 60 mm tall instead of 80; its tail runs back
# over the web of the hand and tucks under the stock's nose
HOUSING = [(178, 8), (178, -38), (164, -52), (-30, -52), (-58, -42), (-82, -24), (-96, -2), (-97, 8)]
HOUSING_R = [0, 10, 8, 6, 12, 14, 8, 0]
HOUSING_HALF = 19.5
PANEL = [(44, -45), (142, -45), (144, -7), (36, -7)]          # the recessed side panel over the trigger (painted tartan)
PANEL_R = [5, 6, 5, 5]


def lower(ch):
    g = 'body'; out = F(HOUSING, HOUSING_R)
    panel = F(PANEL, PANEL_R)
    for sgn, nm in ((1, 'right'), (-1, 'left')):
        x0, x1 = (0.0, HOUSING_HALF) if sgn > 0 else (-HOUSING_HALF, 0.0)
        pocket = [dict(loop=panel, depth=.9, b=.7, floor_material='polymer')]
        kw = dict(right=pocket) if sgn > 0 else dict(left=pocket)
        S.xplate(ch, 'housing.%s' % nm, out, x0, x1, BODY, 'polymer', g, b_left=2.6 if sgn < 0 else 0, b_right=2.6 if sgn > 0 else 0,
                 density=1.4, rim_density=1.0, **kw)
    for c in ch:
        if c.name in ('housing.right.c1', 'housing.left.c0'): c.material = 'paint_in'; c.density = .05     # the centre plane, hidden
    # trigger guard (integral in the real thing; its own solid here) and the trigger
    # broad guard loop: its rear leg merges into the grip's front strap, its front sweeps up into the housing's front
    gf = lambda y: float(grip_front(y))  # noqa: E731
    guard = F([(156, -46), (148, -100), (130, -117), (40, -117), (gf(-108) - 9.0, -108), (gf(-50) - 11.0, -46)], [3, 14, 10, 10, 8, 3])
    ghole = F([(138, -54), (134, -97), (123, -107), (44, -107), (gf(-100) + 1.5, -100), (gf(-56) + 1.0, -54)], [3, 9, 6, 8, 5, 3])
    S.xplate(ch, 'guard', guard, -10.5, 10.5, BODY, 'polymer', g, b_left=2.6, b_right=2.6, through=[dict(loop=ghole, b=1.8)], density=1.2)
    trig = F([(55, -50), (66, -50), (70, -64), (73, -80), (71, -93), (66, -100), (61, -98), (63, -85), (60, -68)], [1.6, 1.6, 6, 10, 6, 2.5, 2, 6, 4])
    S.xplate(ch, 'trigger', trig, -3.4, 3.4, BODY, 'red', g, b_left=1.2, b_right=1.2, density=1.5)
    # selector: hub and a long lever pointing back and up (left); a stub on the right
    hub = (-26.0, -20.0)
    S.revolve(ch, 'selector.hub', [(-.4, 0), (-.4, 8.0), (2.0, 8.0), (2.8, 7.0), (2.8, 0)], (-HOUSING_HALF, hub[1], hub[0]), (-1, 0, 0), BODY, 'steel_dark', g, nseg=20, density=1.4)
    lever = S.slot_loop(44.0, 9.0, hub[0] - 16.0, hub[1] + 8.0, 153.4, seg=.8)     # a long flat lever from the hub, pointing back and up
    S.xplate(ch, 'selector.lever', lever, -HOUSING_HALF - 5.2, -HOUSING_HALF - 2.6, BODY, 'steel_dark', g, b_left=1.1, b_right=.4, density=1.5)
    S.revolve(ch, 'selector.r', [(-.4, 0), (-.4, 6.0), (2.2, 6.0), (2.8, 5.0), (2.8, 0)], (HOUSING_HALF, hub[1], hub[0]), (1, 0, 0), BODY, 'steel_dark', g, nseg=18, density=1.2)
    # paddle magazine release behind the well (red: a reload touch point)
    S.xplate(ch, 'release', F([(160, -44), (171, -44), (177, -66), (180, -78), (172, -79), (165, -62)], [1.5, 1.5, 3, 2.5, 2.5, 3]), -8.0, 8.0, BODY, 'red', g, b_left=1.6, b_right=1.6, density=1.3)
    # the housing's two push pins: rear under the stock's nose, front behind the well
    for nm, z, y in (('pin.rear', -84.0, -6.0), ('pin.front', 166.0, -4.0)):
        for sgn in (1, -1):
            S.revolve(ch, '%s.%+d' % (nm, sgn), [(-.6, 0), (-.6, 4.0), (.7, 4.0), (1.2, 3.1), (1.2, 0)], (sgn * HOUSING_HALF, y, z), (sgn, 0, 0), BODY, 'steel', g, nseg=12, density=1.1)


GRIP_Y = (-40.0, -212.0)
GRIP_PIVOT = (-150.0, -87.7, 4.24)     # y, back z, front z at the glove's height: the v2 grip there, unchanged
GRIP_BACK_T, GRIP_FRONT_T = np.tan(np.radians(22.0)), np.tan(np.radians(23.0))


def grip_back(y):
    """Backstrap z at height y: 22 degrees (v2 26), a palm swell, a flared heel at the base."""
    y = np.asarray(y, float); yp, zb, _ = GRIP_PIVOT
    return zb + GRIP_BACK_T * (y - yp) - 5.0 * np.exp(-((y + 135) / 30) ** 2) + 2.0 * np.exp(-((y + 70) / 14) ** 2) - 4.4 * np.clip((-192 - y) / 20, 0, 1) ** 2


def grip_front(y):
    """Front strap z at height y: 23 degrees (v2 27), a slight swell under the middle finger, a toe at the base."""
    y = np.asarray(y, float); yp, _, zf = GRIP_PIVOT
    return zf + GRIP_FRONT_T * (y - yp) + 2.2 * np.exp(-((y + 128) / 20) ** 2) + 3.4 * np.clip((-196 - y) / 16, 0, 1) ** 2


def grip_halfw(y):
    y = np.asarray(y, float); return 17.6 + 2.8 * np.exp(-((y + 132) / 38) ** 2) + 2.8 * np.clip((-190 - y) / 22, 0, 1) ** 1.5


def grip(ch):
    """Raked pistol grip with a palm swell and a flared base: rounded horizontal sections from inside the housing
    (y -40) to the base (y -212), the base edge rolled. Its tape wrap is paint."""
    y0, y1 = GRIP_Y

    def sec(V, T):
        y = y0 + V * (y1 - y0); zb, zf = grip_back(y), grip_front(y); zc = (zb + zf) / 2; hd = (zf - zb) / 2
        e = np.clip((y - y1) / 5.0, 0, 1); sh = 1 - .1 * (1 - np.sqrt(1 - (1 - e) ** 2))      # the base edge rolls in over its last 5 mm
        a, b = S.superellipse(T, grip_halfw(y), hd, 2.25)
        return np.stack([a * sh, y + 0 * a, zc + b * sh], -1)
    vs = np.r_[np.linspace(0, .94, 22), np.linspace(.94, 1.0, 6)[1:]]
    S.loft(ch, 'grip', sec, vs, BODY, 'tape', 'body', nu=36, density=1.2, cap0=False, cap_material='polymer')


MH_Y = (REC_BOT + 4.0, -58.0)     # magazine housing: top (inside the receiver) and the lip
MH_WALL, MH_CLEAR = 4.0, (18.6, 27.2)


def mh_rear(y): return mag_zc(y) - MH_CLEAR[1] - MH_WALL


def mh_front(y): return mag_zc(y) + MH_CLEAR[1] + MH_WALL


def mag_housing(ch):
    """The magazine housing under the receiver's front, leaning with the magazine: two side walls with a pressed
    panel, front and rear walls whose inner faces follow the magazine, a flared lip."""
    g = 'body'; yt, yb = MH_Y; clear_x, clear_z = MH_CLEAR

    def inner(side, y): return mag_zc(y) + side * clear_z
    ys = np.linspace(yb, yt, 9)
    front_wall = np.array([(inner(1, y), y) for y in ys] + [(mh_front(yt), yt), (mh_front(yb), yb)])
    rear_wall = np.array([(inner(-1, y), y) for y in ys[::-1]] + [(mh_rear(yb), yb), (mh_rear(yt), yt)])
    S.xplate(ch, 'mh.front', S.ccw(front_wall), -clear_x - .1, clear_x + .1, BODY, 'paint', g, b_left=0, b_right=0, density=.6)
    S.xplate(ch, 'mh.rear', S.ccw(rear_wall), -clear_x - .1, clear_x + .1, BODY, 'paint', g, b_left=0, b_right=0, density=.5)
    for c in ch:
        if c.name.startswith(('mh.front.c', 'mh.rear.c')): c.material = 'paint_in'; c.density = .05
    side = F([(mh_rear(yt), yt), (mh_rear(yb), yb), (mh_front(yb), yb), (mh_front(yt), yt)], [0, 2.5, 2.5, 0])
    pa, pb = yb + 10.0, -10.0
    panel = F([(mh_rear(pa) + 9, pa), (mh_front(pa) - 9, pa), (mh_front(pb) - 9, pb), (mh_rear(pb) + 9, pb)], 5.0)
    for sgn, nm in ((1, 'right'), (-1, 'left')):
        x0, x1 = (clear_x, REC_HALF - .2) if sgn > 0 else (-REC_HALF + .2, -clear_x)
        pocket = [dict(loop=panel, depth=1.0, b=.9)]
        kw = dict(right=pocket) if sgn > 0 else dict(left=pocket)
        S.xplate(ch, 'mh.%s' % nm, side, x0, x1, BODY, 'paint', g, b_left=1.6 if sgn < 0 else 0, b_right=1.6 if sgn > 0 else 0, density=1.3, rim_density=.9, **kw)
    for c in ch:
        if c.name in ('mh.right.c1', 'mh.left.c0'): c.material = 'paint_in'; c.density = .3
    # flared lip: a ring around the opening at the bottom, chamfered outward
    zc_b = mag_zc(yb)
    lip_out = F([(mh_rear(yb) - 2.5, -REC_HALF - 3.5), (mh_front(yb) + 4.0, -REC_HALF - 3.5), (mh_front(yb) + 4.0, REC_HALF + 3.5), (mh_rear(yb) - 2.5, REC_HALF + 3.5)], [4, 5, 5, 4])
    lip_in = S.rrect_loop(2 * clear_z + 2.4, 2 * clear_x + 2.4, 4.0, cx=zc_b, cy=0)
    S.yplate(ch, 'mh.lip', lip_out, yb - 6.0, yb + 2.0, BODY, 'paint', g, b_bottom=1.2, b_top=2.2, kind='chamfer', through=[dict(loop=lip_in, b=1.2)], density=1.1)
    for c in ch:
        if c.name.startswith('mh.lip.h0'): c.material = 'paint_in'
    # push button on the right of the housing, near its top
    S.revolve(ch, 'button.boss', [(-1, 0), (-1, 7.0), (.8, 7.0), (1.4, 6.2), (1.4, 0)], (REC_HALF - .2, -1.0, 214.0), (1, 0, 0), BODY, 'paint', g, nseg=20, density=1.3)
    S.revolve(ch, 'button', [(0, 0), (0, 4.6), (2.8, 4.6), (3.6, 3.8), (3.6, 0)], (REC_HALF - .2, -1.0, 214.0), (1, 0, 0), BODY, 'red', g, nseg=18, density=1.3)


# ============================================================================================ stock
# v3, A2 shape: the comb continues the crown and drops 9 mm to the heel; the lower line leaves the receiver level and
# eases into one straight run to the toe; round sections that swell toward the butt; heel and toe rolled; a proud
# rubber pad with a slightly domed back.
STOCK_Z = (-86.0, -436.0)
STOCK_FRONT_BOT = REC_BOT - 2.0


def stock_params(z, extra=0.0):
    """Fixed stock section at z: (y bottom, y top, half width, top half-height, top exponent, bottom exponent).
    The top half is a superellipse sitting on the widest line; at the receiver it is a half round (matches the crown),
    toward the butt it flattens a little."""
    z = np.asarray(z, float); d = STOCK_Z[0] - z; q = np.clip(d / 260.0, 0, 1); q = q * q * (3 - 2 * q)
    top = 95.5 - .032 * np.clip(d, 0, None) + 1.0 * np.exp(-((z + 300) / 80) ** 2)        # the comb, dropping 11 mm to the heel
    dd = np.clip(-92.0 - z, 0, None)
    waist = 7.0 * np.sin(np.pi * np.clip(dd / 344.0, 0, 1)) ** 1.3                          # the lower line bows up: a waist, a flare to the butt
    bot = np.where(z < -92.0, STOCK_FRONT_BOT - .283 * (dd - 28.0 * (1 - np.exp(-dd / 28.0))) + waist, STOCK_FRONT_BOT + (z + 92.0) * .2)
    # heel and toe: the top and the bottom roll in over the last 24 / 18 mm
    zb = STOCK_Z[1]; h = np.clip((zb + 24.0 - z) / 24.0, 0, 1); t_ = np.clip((zb + 18.0 - z) / 18.0, 0, 1)
    top = top - 5.0 * (1 - np.sqrt(1 - h * h)); bot = bot + 4.0 * (1 - np.sqrt(1 - t_ * t_))
    hw = 21.0 + 4.0 * np.clip(d / 230.0, 0, 1) ** .8 - .6 * np.clip((d - 300) / 50, 0, 1)
    ht = hw * (1 - .3 * q)
    return bot - extra, top + extra, hw + extra, ht + extra, 2.0 + .8 * q, 2.9


def stock_section(z, extra=0.0):
    bot, top, hw, _, _, _ = stock_params(z, extra); return bot, top, hw


def two_half(T, hw, ht, hb, ntop, nbot):
    """Closed section: a superellipse top half (hw x ht) on a superellipse bottom half (hw x hb), both meeting at the
    widest line (y = 0 here). Returns (x, y)."""
    a1, b1 = S.superellipse(T, hw, ht, ntop); a2, b2 = S.superellipse(T, hw, hb, nbot)
    upper = np.sin(np.asarray(T) * S.TAU) >= 0
    return np.where(upper, a1, a2), np.where(upper, b1, b2)


def stock_x(z, y, extra=0.0):
    """Half width of the stock surface at (z, y) (for parts that sit on its flanks)."""
    bot, top, hw, ht, nt, nb = stock_params(z, extra); ym = top - ht
    if y >= ym: return float(hw * max(0.0, 1 - ((y - ym) / ht) ** nt) ** (1 / nt))
    return float(hw * max(0.0, 1 - ((ym - y) / (ym - bot)) ** nb) ** (1 / nb))


def stock(ch):
    g = 'body'

    def sec_at(z, T, extra, shrink=1.0):
        bot, top, hw, ht, nt, nb = stock_params(z, extra); ym = top - ht
        a, b = two_half(T, hw, ht, ym - bot, nt, nb); yc = (top + bot) / 2
        return np.stack([a * shrink, yc + (ym + b - yc) * shrink, z + 0 * a], -1)

    def make(name, z0, z1, extra, material, density, n=24, cap0=True, cap1=True, nu=44, tail=()):
        def sec(V, T): return sec_at(z0 + V * (z1 - z0), T, extra)
        vs = np.unique(np.r_[np.linspace(0, 1, n), tail])
        return S.loft(ch, name, sec, vs, BODY, material, g, nu=nu, density=density, cap0=cap0, cap1=cap1)
    # the polymer shows only in front of and behind the leather sleeve: two pieces, their inner ends hidden in it
    make('stock', STOCK_Z[0], -164.0, 0.0, 'polymer', 1.0, n=12, cap0=False)
    make('stock.b', -372.0, STOCK_Z[1], 0.0, 'polymer', 1.0, n=12, tail=1 - np.array([24, 18, 12, 8, 5, 2.5, 1]) / (-372.0 - STOCK_Z[1]))

    def pad(V, T):      # rubber butt pad: proud of the stock, its back domed a little and rolled at the edge
        V, T = np.broadcast_arrays(np.asarray(V, float), np.asarray(T, float))
        sh = 1 - .08 * (1 - np.sqrt(np.clip(1 - np.clip((V - .62) / .38, 0, 1) ** 2, 0, 1)))
        p = sec_at(np.full_like(np.asarray(V, float), STOCK_Z[1]), T, 1.4, sh)
        bot, top, _ = stock_section(STOCK_Z[1], 1.4); yr = (p[..., 1] - (top + bot) / 2) / ((top - bot) / 2)
        dome = 1.8 * (1 - np.clip(yr, -1, 1) ** 2) * np.clip((V - .5) / .5, 0, 1)
        return p + np.stack([0 * V, 0 * V, 1.0 - V * 13.5 - dome], -1)
    S.loft(ch, 'buttpad', pad, np.r_[np.linspace(0, .62, 3), np.linspace(.62, 1, 6)[1:]], BODY, 'rubber', g, nu=44, density=.7, cap0=False, cap1=True)
    # the leather sleeve over the middle, laced underneath
    make('sleeve', -158.0, -378.0, 1.7, 'leather', 1.35, n=26)
    sleeve_details(ch)


def sleeve_details(ch):
    g = 'body'; z_lace = np.linspace(-182.0, -354.0, 8)
    eye = []
    for k, z in enumerate(z_lace):
        bot, top, hw = stock_section(z, 1.7)
        for sgn in (1, -1):
            # eyelets on the underside, either side of the seam, normal pointing down and out
            nrm = _u((sgn * .35, -1.0, 0.0)); p = np.array([sgn * 7.5, bot + .9, z])
            S.revolve(ch, 'eyelet%+d.%d' % (sgn, k), [(-.4, 3.5), (.5, 3.5), (.95, 2.6), (.5, 1.6), (-.2, 1.4), (-.2, 0)], p, nrm, BODY, 'eyelet', g, nseg=8, density=.9)
            eye.append((sgn, z, p))
    # cross laces: from each eyelet to the opposite one a step back, plus the straight bar across the first
    r = 1.15; sec = np.stack([r * np.cos(np.linspace(0, 2 * np.pi, 7)), r * np.sin(np.linspace(0, 2 * np.pi, 7))], 1)
    for k in range(len(z_lace) - 1):
        for sgn in (1, -1):
            bot0, _, _ = stock_section(z_lace[k], 1.7); bot1, _, _ = stock_section(z_lace[k + 1], 1.7)
            a = np.array([sgn * 7.5, bot0 - .4, z_lace[k]]); b = np.array([-sgn * 7.5, bot1 - .4, z_lace[k + 1]])
            t = np.linspace(0, 1, 10)[:, None]; path = a * (1 - t) + b * t; path[:, 1] -= 1.6 * np.sin(np.pi * t[:, 0]) + (.9 if sgn > 0 else 0)
            ch.append(sweep3('lace%+d.%d' % (sgn, k), path, sec, BODY, 'lace', g, density=.9))
    bot0, _, _ = stock_section(z_lace[0], 1.7); t = np.linspace(0, 1, 10)[:, None]
    path = np.array([7.5, bot0 - .4, z_lace[0]]) * (1 - t) + np.array([-7.5, bot0 - .4, z_lace[0]]) * t; path[:, 1] -= 1.2 * np.sin(np.pi * t[:, 0])
    ch.append(sweep3('lace.bar', path, sec, BODY, 'lace', g, density=.9))
    # pyramid studs along the sleeve's crown, dome rivets along its lower flanks
    for k, z in enumerate(np.linspace(-176.0, -360.0, 9)):
        bot, top, hw = stock_section(z, 1.7)
        S.pyramid(ch, 'stud.top%d' % k, (0, top - .3, z), (0, 1, 0), (1, 0, 0), 8.0, 4.6, BODY, 'stud', g, density=1.2)
    for sgn in (1, -1):
        for k, z in enumerate(np.linspace(-180.0, -356.0, 6)):
            bot, top, hw = stock_section(z, 1.7); y = bot + 13.0; x = stock_x(z, y, 1.7)
            S.revolve(ch, 'rivet%+d.%d' % (sgn, k), [(-.6, 0), (-.6, 3.4), (.4, 3.4), (1.3, 2.7), (1.9, 1.4), (2.1, 0)], (sgn * (x - .45), y, z), (sgn, 0, 0), BODY, 'stud', g, nseg=10, density=1.1)
    # a big safety pin through the sleeve's rear upper corner
    safety_pin(ch, z=-370.0)


def safety_pin(ch, z, r_wire=1.25, length=74.0, gap=9.0):
    """A big steel safety pin pinned through the sleeve on the left flank near the butt: the clasp at the rear, the
    coil at the front, the lower leg dipping under the leather for a stitch-length in its middle."""
    g = 'body'; bot, top, hw = stock_section(z, 1.7); y_hi = top - 15.0; y_lo = y_hi - gap
    za, zb = z, z + length; sec = np.stack([r_wire * np.cos(np.linspace(0, 2 * np.pi, 8)), r_wire * np.sin(np.linspace(0, 2 * np.pi, 8))], 1)
    def surf_x(zz, yy, off): return -(stock_x(zz, yy, 1.7) + off)
    zz = np.linspace(za + 3.0, zb - 3.0, 24)
    hi = np.stack([[surf_x(q, y_hi, r_wire + .15) for q in zz], np.full_like(zz, y_hi), zz], 1)
    dip = np.clip(1 - np.abs((zz - (za + zb) / 2) / (length * .2)) ** 2, 0, 1)
    lo = np.stack([[surf_x(q, y_lo, r_wire + .15 - 3.2 * d) for q, d in zip(zz, dip)], np.full_like(zz, y_lo), zz], 1)
    ch.append(sweep3('spin.leg1', hi, sec, BODY, 'pinsteel', g)); ch.append(sweep3('spin.leg2', lo, sec, BODY, 'pinsteel', g))
    t = np.linspace(np.pi / 2, -np.pi / 2 - 2 * np.pi, 40); rc = gap / 2; cy = (y_hi + y_lo) / 2
    path = np.stack([np.zeros_like(t), cy + rc * np.sin(t), zb - 3.0 + rc * np.cos(t)], 1)
    path[:, 0] = [surf_x(q, y, r_wire + .15) - .9 * k / len(t) for k, (q, y) in enumerate(zip(path[:, 2], path[:, 1]))]
    ch.append(sweep3('spin.coil', path, sec, BODY, 'pinsteel', g))
    xs = surf_x(za, cy, 0.0)
    S.xplate(ch, 'spin.clasp', F([(za - 6.0, y_lo - 3.2), (za + 6.5, y_lo - 3.2), (za + 6.5, y_hi + 3.2), (za - 6.0, y_hi + 3.2)], 2.6), xs - 4.2, xs + .4, BODY, 'pinsteel', g,
             b_left=1.6, b_right=0, density=1.0)


# ============================================================================================ magazine (mp5#5)
MAG_TOP, MAG_BOT = 27.0, -263.7     # v3: 5.5 mm shorter, so the lowest corner (y -286.2) puts the bounds' height centre on the home


def slot_anchors(charts):
    """{slot: [model mm]} datum anchors for common.install_skin: the game holds and seats a loose skin magazine by its
    mesh bounds centre (R26WeaponSkins.Apply, R24MagazineClearance.Seat), and the game's magazine home is the source
    magazine's bounds centre. One invisible point behind and left of the magazine puts this magazine's bounds centre
    back on the home in x and z (the curve moved it 25 mm forward); y is already there by the magazine's length."""
    P = np.vstack([c.P for c in charts if c.part == MAG]) * 1000; lo, hi = P.min(0), P.max(0); home = np.array(D.MAG_HOME)
    a = np.array([2 * home[0] - hi[0], home[1], 2 * home[2] - hi[2]])
    assert a[0] <= lo[0] and a[2] <= lo[2] and lo[1] <= a[1] <= hi[1], ('anchor would not set the bounds', a, lo, hi)
    return {('mp5', 5): [tuple(a)]}


def _mag_frame(y):
    """Centreline point, unit tangent (downward along the magazine) and the forward normal at height y."""
    y = np.asarray(y, float); c = np.stack([np.zeros_like(y), y, mag_zc(y)], -1)
    t = np.stack([np.zeros_like(y), -np.ones_like(y), mag_slope(y)], -1); t /= np.linalg.norm(t, axis=-1, keepdims=True)
    n = np.stack([np.zeros_like(y), t[..., 2], -t[..., 1]], -1)       # perpendicular to t in the y-z plane, pointing forward
    return c, t, n


def magazine(ch):
    g = 'mag'
    hw0, hd0 = 16.6, 25.0

    def rib(b):       # two pressed ribs along each flank, at depth positions -7 and +8 mm
        return .95 * np.exp(-((b + 7.0) / 2.0) ** 2) + .95 * np.exp(-((b - 8.0) / 2.0) ** 2)

    def sec(V, T):
        y = MAG_TOP + V * (MAG_BOT - MAG_TOP); c, t, n = _mag_frame(y)
        a, b = S.superellipse(T, hw0, hd0, 7.0)
        side = np.abs(a) / hw0; a = a + np.sign(a) * rib(b) * side ** 6 * np.clip((MAG_TOP - 14 - y) / 10, 0, 1)
        return c + a[..., None] * np.array([1.0, 0, 0]) + b[..., None] * n
    vs = np.linspace(0, 1, 38)
    S.loft(ch, 'mag.body', sec, vs, MAG, 'magsteel', g, nu=48, density=1.05, cap0=True, cap1=False, cap_material='follower')
    # base plate (red: a reload touch point), square to the curve at the bottom
    c, t, n = _mag_frame(np.array(MAG_BOT)); c = c + t * -1.0
    base = F([(-hd0 - 2.6, -9.5), (hd0 + 4.2, -9.5), (hd0 + 4.2, .8), (-hd0 - 2.6, .8)], [3.5, 3.5, 2.6, 2.6])
    S.plate(ch, 'mag.base', c, n, -t, base, -hw0 - 1.6, hw0 + 1.6, MAG, 'red', g, b0=1.8, b1=1.8, density=1.2)
    # feed lips (steel) and the top round
    for sgn in (1, -1):
        x0, x1 = (6.4, 15.2) if sgn > 0 else (-15.2, -6.4)
        zc = mag_zc(MAG_TOP)
        S.xplate(ch, 'mag.lip%+d' % sgn, F([(zc - 24.0, MAG_TOP - 2.0), (zc + 24.0, MAG_TOP - 2.0), (zc + 19.0, MAG_TOP + 6.4), (zc - 21.0, MAG_TOP + 6.4)], [1, 2, 2, 1.5]), x0, x1, MAG, 'lips', g,
                 b_left=.7, b_right=.7, density=1.2)
    y_r = 28.0; z0 = mag_zc(MAG_TOP) - 20.0
    S.revolve(ch, 'round.case', [(z0, 0), (z0, 6.2), (z0 + 1.2, 6.9), (z0 + 2.6, 6.6), (z0 + 3.4, 6.9), (z0 + 27.5, 6.6), (z0 + 28.0, 6.3)], (0, y_r, 0), (0, 0, 1), MAG, 'brass', g, nseg=22, density=1.1)
    S.revolve(ch, 'round.bullet', [(z0 + 28.0, 6.2), (z0 + 32.0, 6.1), (z0 + 38.0, 4.6), (z0 + 42.0, 2.0), (z0 + 43.0, 0)], (0, y_r, 0), (0, 0, 1), MAG, 'copper', g, nseg=22, density=1.1)


# ============================================================================================ handle and carrier (mp5#6)
def bolt_group(ch):
    g = 'bolt'; cz, cy = D.CHARGING[2], D.CHARGING[1]
    # HK paddle: a flat blade standing off the receiver, a thumb dish on its outer face
    paddle = F([(cz - 11.0, cy - 6.5), (cz + 11.0, cy - 6.5), (cz + 12.5, cy + 1.0), (cz + 9.5, cy + 6.5), (cz - 9.5, cy + 6.5), (cz - 12.0, cy + 1.0)], [3.5, 3.5, 4, 4, 4, 3.5])
    dish = [dict(loop=S.rrect_loop(12.0, 4.6, 2.3, cz + .5, cy), depth=.8, b=.5)]
    S.xplate(ch, 'paddle', paddle, -58.0, -33.0, BOLT, 'red', g, b_left=2.6, b_right=1.4, density=1.6, left=dish)
    S.xplate(ch, 'paddle.stem', F([(cz - 4.0, cy - 3.5), (cz + 4.0, cy - 3.5), (cz + 4.0, cy + 3.5), (cz - 4.0, cy + 3.5)], 1.6), -34.0, -17.0, BOLT, 'steel', g,
             b_left=.5, b_right=.5, density=1.0)
    zf = PORT['z'][1] - 1.0      # bolt face at rest closes the chamber
    carrier = F([(56.0, 39.0), (zf - 18.0, 39.0), (zf - 18.0, 80.0), (56.0, 80.0)], 3.0)
    flutes = [dict(loop=S.rrect_loop(100.0, 3.4, 1.6, 150.0, yy), depth=1.3, b=.4, floor_material='carrier_dark') for yy in (48.0, 70.0)]
    S.xplate(ch, 'carrier', carrier, -17.5, 17.5, BOLT, 'carrier', g, b_left=1.0, b_right=1.2, density=1.0, right=flutes, left=[dict(f) for f in flutes])
    S.revolve(ch, 'bolthead', [(zf - 18.5, 0), (zf - 18.5, 9.6), (zf - 1.2, 9.6), (zf - .4, 8.9), (zf, 7.0), (zf, 0)], (0, BORE_Y, 0), (0, 0, 1), BOLT, 'carrier', g, nseg=28, density=1.0)
    # locking roller and extractor on the right of the head
    S.revolve(ch, 'roller', [(-.4, 0), (-.4, 3.6), (3.4, 3.6), (3.4, 0)], (8.6, BORE_Y + 1.0, zf - 11.0), (1, 0, 0), BOLT, 'steel', g, nseg=16, density=1.0)
    S.xplate(ch, 'extractor', F([(zf - 16.0, BORE_Y + 3.0), (zf + .2, BORE_Y + 3.0), (zf + .2, BORE_Y + 8.0), (zf - 16.0, BORE_Y + 8.0)], 1.0), 8.0, 11.0, BOLT, 'steel', g,
             b_left=.3, b_right=.6, density=1.0)


# ============================================================================================ texel budget
def _n(*prefixes): return lambda c: c.name.startswith(prefixes)


DENSITY = [
    (_n('rec.f3', 'housing.right.c1', 'housing.left.c0', 'mh.front.c', 'mh.rear.c', 'stock.cap1', 'stock.b.cap'), .05),
    (_n('barrel.hidden'), .12),
    (_n('chanfloor.l.c1', 'chanfloor.l.rim'), .05), (_n('chanfloor.l.h0'), .6), (_n('chanfloor.l'), 1.35),
    (_n('rec.f0.p0', 'rec.f2.p0'), .45),
    (_n('rec.f0', 'rec.f2'), 1.35), (_n('rec.f1', 'rec.r1', 'rec.r2'), 1.15),
    (_n('sleeve.s'), 1.75), (_n('stock.s'), 1.0), (_n('stock.cap', 'sleeve.cap'), .5),
    (_n('wrap.s'), 1.3), (_n('wrap.cap'), .6), (_n('hg.s'), 1.0), (_n('hg.cap'), .5),
    (_n('grip'), 1.2), (_n('mag.body'), 1.0), (_n('mag.base'), 1.1), (_n('housing', 'guard'), 1.0),
    (_n('carrier', 'bolthead'), .8), (_n('buttpad'), .55), (_n('paddle'), 1.6),
    (_n('lace', 'eyelet'), .8), (_n('tube'), .9),
]


# ============================================================================================ build
def build():
    ch = []
    receiver(ch); claw_mount(ch); drum_sight(ch); front_end(ch); handguard(ch); lower(ch); grip(ch); mag_housing(ch); stock(ch); magazine(ch); bolt_group(ch)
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

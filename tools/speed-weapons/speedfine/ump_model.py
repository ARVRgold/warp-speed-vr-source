"""UMP CARRION: an original UMP-class .45 submachine gun for SPEED, built as clean separate solids (millimetres,
model space). Design: ~/ashfall/campaign/speed/weapons/ump/DESIGN.md. Datums: ump_datums.py.

Slots (the game's ump.json parts Body, Magazine, Bolt, SourceChargingSlot, SourceCarrier):
  body     (ump#0)  polymer receiver (flat sides, a step along the top cover, port, charging slot, handguard panels),
                    top and handguard rails, iron sights, barrel, trigger housing, guard, grip, controls, magazine well,
                    side-folding skeleton stock with its burlap wrap and twine, hinge, butt pad
  mag      (ump#1)  the complete straight magazine (the game copies it into the offered and held magazine)
  bolt     (ump#2)  charging knob and stem in the left slot, and the bolt head seen in the front of the port: moves
                    back with BoltTravel (rack), so the port opens on the chamber and the top round
  (ump#3)           empty: the source's charging-slot strip
  carrier  (ump#4)  the bolt carrier seen in the rear of the port: moves back with CarrierTravel on every shot
"""
import numpy as np
from fine import kit
from . import shapes as S
from . import ump_datums as D
from .mk18_model import sweep3

BODY, MAG, BOLT, CARRIER = 'ump#0', 'ump#1', 'ump#2', 'ump#4'
ART_OFFSET = {'ump': (0, 0, 0)}
EMPTY_SLOTS = ['ump#3']
GROUPS = ('body', 'mag', 'bolt', 'carrier')

BORE_Y = D.BORE_Y
MUZZLE_Z = D.MUZZLE[2]
REC_Z = (-98.0, 412.0)
REC_BOT, REC_TOP = 4.0, 112.0
LH, UH = 24.5, 26.0                    # half widths: lower body, top cover (a step along each side)
STEP_Y = (62.0, 64.5)
PORT = dict(z=(150.0, 211.0), y=(27.0, 59.0))
SLOT = dict(z=(37.0, 152.0), y=(83.2, 95.0))
HG_PANEL = dict(z=(242.0, 404.0), y=(13.0, 55.0))
RAIL_TOP = 121.5


def F(pts, r, seg=1.5):
    return S.fillet_loop(np.asarray(pts, float), r, seg)


def _u(v): v = np.asarray(v, float); return v / np.linalg.norm(v)


# ============================================================================================ magazine centreline
# straight, leaning forward MAG_T (bottom forward), through the game's magazine home
MAG_T = np.tan(np.radians(9.0))


def mag_zc(y):
    return D.MAG_HOME[2] + MAG_T * (D.MAG_HOME[1] - np.asarray(y, float))


# ============================================================================================ receiver
SEC = [(LH, REC_BOT), (LH, STEP_Y[0]), (UH, STEP_Y[1]), (UH, REC_TOP), (-UH, REC_TOP), (-UH, STEP_Y[1]), (-LH, STEP_Y[0]), (-LH, REC_BOT)]
SEC_R = [3.0, 0.0, 3.0, 5.0, 5.0, 3.0, 0.0, 3.0]   # the two concave step corners stay sharp (zsolid concave fillets come out inside-out)


def receiver(ch):
    """The one-piece polymer receiver: a long flat-sided box with a straight top, a step along each side where the top
    cover begins, the port on the right, the charging slot in the left top cover, a recessed panel on each side of the
    handguard (the side rails sit in them) and a dark well opening underneath."""
    g = 'body'
    cs = S._corners(S.ccw(np.array(SEC, float)), SEC_R)
    def s_of(face, v, axis=1): return abs(v - cs[face][1][axis])
    cy = lambda lo, hi: (lo + hi) / 2  # noqa: E731
    port = S.rrect_loop(PORT['y'][1] - PORT['y'][0], PORT['z'][1] - PORT['z'][0], 3.0, cx=s_of(0, cy(*PORT['y'])), cy=cy(*PORT['z']))
    panel = lambda face: S.rrect_loop(HG_PANEL['y'][1] - HG_PANEL['y'][0], HG_PANEL['z'][1] - HG_PANEL['z'][0], 6.0,  # noqa: E731
                                      cx=s_of(face, cy(*HG_PANEL['y'])), cy=cy(*HG_PANEL['z']))
    slot = S.rrect_loop(SLOT['y'][1] - SLOT['y'][0], SLOT['z'][1] - SLOT['z'][0], 5.0, cx=s_of(4, cy(*SLOT['y'])), cy=cy(*SLOT['z']))
    # the well opening on the bottom face (s = x from the face start), leaning with the magazine: its section at y 4
    zc = float(mag_zc(REC_BOT)); well = S.rrect_loop(2 * (MAG_HW + 1.6), 2 * (MAG_HD + 2.2) / np.cos(np.arctan(MAG_T)), 4.0, cx=s_of(7, 0.0, 0), cy=zc)
    S.zsolid(ch, 'rec', SEC, SEC_R, REC_Z[0], REC_Z[1], BODY, 'poly', g, b0=1.2, b1=2.4,
             face_holes={0: [dict(loop=port, depth=LH, b=1.2, material='poly_in', floor_material='cavity'), dict(loop=panel(0), depth=1.2, b=.9)],
                         6: [dict(loop=panel(6), depth=1.2, b=.9)],
                         4: [dict(loop=slot, depth=14.0, b=1.0, material='poly_in', floor_material='cavity')],
                         7: [dict(loop=well, depth=26.0, b=1.0, material='cavity', floor_material='cavity')]},
             density=1.0)
    # chamber mouth on the port's front wall (seen when the bolt is back)
    zf = PORT['z'][1]
    S.disc(ch, 'chamber.face', (0, BORE_Y, zf - .3), (0, 0, -1), 10.5, BODY, 'steel_in', g, r_in=6.6, density=.8)
    S.disc(ch, 'chamber.bore', (0, BORE_Y, zf - .35), (0, 0, -1), 6.7, BODY, 'cavity', g, density=.4)
    # brass deflector bump behind the port, and the receiver pins
    S.xplate(ch, 'deflector', F([(128.0, 40.0), (146.0, 40.0), (147.0, 60.0), (136.0, 61.0)], [3.0, 3.0, 4.0, 5.0]), LH - .6, LH + 3.4, BODY, 'poly', g,
             b_left=0, b_right=1.8, density=1.1)
    for sgn in (1, -1):
        for nm, z, y in (('pin.r', -78.0, 34.0), ('pin.f', 228.0, 30.0)):
            x0 = sgn * LH
            S.revolve(ch, '%s%+d' % (nm, sgn), [(-.6, 0), (-.6, 3.6), (.6, 3.6), (1.1, 2.8), (1.1, 0)], (x0, y, z), (sgn, 0, 0), BODY, 'steel', g, nseg=12, density=1.0)


def comb_loop(z0, z1, base, top, pitch=13.9, slot=7.4, depth=3.6, end=4.0):
    """Picatinny comb outline in (z, h): a solid strip from h = base to top - depth with teeth to h = top."""
    teeth = []; z = z1 - end
    while z - (pitch - slot) >= z0 + end - 1e-6: teeth.append((z - (pitch - slot), z)); z -= pitch
    pts = [(z0, base), (z1, base), (z1, top - depth)]
    for a, b in teeth:
        pts += [(b, top - depth), (b, top), (a, top), (a, top - depth)]
    pts += [(z0, top - depth)]
    return S.fillet_loop(np.array(pts, float), 1.1, seg=.5)


def rails(ch):
    g = 'body'
    # top rail between the sights, on a narrower spine
    S.xplate(ch, 'rail.top', comb_loop(-6.0, 364.0, REC_TOP - 1.0, RAIL_TOP), -14.8, 14.8, BODY, 'rail', g, b_left=.8, b_right=.8, kind='chamfer', density=1.0)
    # short side rails in the handguard panels, and one underneath
    floor = LH - 1.2
    for sgn, nm in ((1, 'r'), (-1, 'l')):
        loop = comb_loop(300.0, 398.0, floor - .5, floor + 8.2)
        S.plate(ch, 'rail.%s' % nm, (0, 37.0, 0), (0, 0, 1), (sgn, 0, 0), loop, -9.5, 9.5, BODY, 'rail', g, b0=.7, b1=.7, kind='chamfer', density=1.0)
    S.plate(ch, 'rail.b', (0, 0, 0), (0, 0, 1), (0, -1, 0), comb_loop(296.0, 398.0, -REC_BOT - .5, -REC_BOT + 9.0), -10.6, 10.6, BODY, 'rail', g,
            b0=.7, b1=.7, kind='chamfer', density=1.0)


def sights(ch):
    g = 'body'; rz, ry = D.REAR_SIGHT[2], D.REAR_SIGHT[1]
    # rear: a block on the top, two protective wings, an aperture plate between them (its hole is the game's rear reference)
    S.xplate(ch, 'rs.base', F([(-56.0, REC_TOP - 1.0), (-6.0, REC_TOP - 1.0), (-10.0, 127.0), (-50.0, 127.0)], [0, 0, 4.0, 4.0]), -14.0, 14.0, BODY, 'poly', g,
             b_left=1.6, b_right=1.6, density=1.1)
    for sgn in (1, -1):
        x0, x1 = (8.6, 12.8) if sgn > 0 else (-12.8, -8.6)
        S.xplate(ch, 'rs.wing%+d' % sgn, F([(-48.0, 124.0), (-12.0, 124.0), (-16.0, 146.0), (-23.0, 153.0), (-37.0, 153.0), (-44.0, 146.0)], [0, 0, 6.0, 4.0, 4.0, 6.0]),
                 x0, x1, BODY, 'poly', g, b_left=1.0, b_right=1.0, density=1.2)
    S.zplate(ch, 'rs.aperture', F([(-8.7, 125.0), (8.7, 125.0), (8.7, 149.0), (-8.7, 149.0)], [0, 0, 3.0, 3.0]), rz - 2.2, rz + 2.2, BODY, 'steel_dark', g,
             b_rear=.6, b_front=.6, through=[dict(loop=S.circle_loop(2.5, 0.0, ry, seg=.6), b=.5)], density=1.4)
    # front: a raked tower on the receiver's front end carrying the hood ring and the post (tip = the front reference)
    fz, fy = D.FRONT_SIGHT[2], D.FRONT_SIGHT[1]; hy = 140.0
    S.xplate(ch, 'fs.tower', F([(362.0, REC_TOP - 1.0), (411.0, REC_TOP - 1.0), (410.0, 128.0), (403.0, 131.5), (383.0, 131.5), (372.0, 124.0)], [0, 0, 4.0, 3.0, 3.0, 8.0]),
             -9.0, 9.0, BODY, 'poly', g, b_left=1.8, b_right=1.8, density=1.1)
    S.revolve(ch, 'fs.hood', [(383.0, 8.4), (383.0, 10.6), (384.2, 11.4), (402.8, 11.4), (404.0, 10.6), (404.0, 8.4)], (0, hy, 0), (0, 0, 1), BODY, 'poly', g, nseg=30, density=1.2)
    S.revolve(ch, 'fs.hood_in', [(404.0, 8.4), (383.0, 8.4)], (0, hy, 0), (0, 0, 1), BODY, 'poly_in', g, nseg=24, density=.5, inward=True)
    S.xplate(ch, 'fs.post', F([(fz - 3.6, hy - 9.0), (fz + 3.6, hy - 9.0), (fz + 1.6, fy), (fz - 1.6, fy)], [0, 0, .4, .4]), -1.3, 1.3, BODY, 'steel_dark', g,
             b_left=.3, b_right=.3, density=1.4)


def front_end(ch):
    g = 'body'; z0 = REC_Z[1]
    S.revolve(ch, 'barrel.nut', [(z0 - 2.0, 13.8), (z0 + 10.8, 13.8), (z0 + 12.0, 12.6), (z0 + 12.0, 0)], (0, BORE_Y, 0), (0, 0, 1), BODY, 'steel_dark', g, nseg=30, density=1.1)
    S.revolve(ch, 'barrel', [(z0 + 11.0, 9.6), (446.5, 9.6)], (0, BORE_Y, 0), (0, 0, 1), BODY, 'barrel', g, nseg=28, density=1.0)
    S.revolve(ch, 'muzzle.cap', [(446.0, 9.6), (447.0, 11.2), (458.6, 11.2), (MUZZLE_Z, 9.8), (MUZZLE_Z, 6.2), (454.0, 5.2)], (0, BORE_Y, 0), (0, 0, 1), BODY, 'muzzle', g,
              nseg=30, density=1.2)
    S.disc(ch, 'muzzle.bore', (0, BORE_Y, 454.0), (0, 0, 1), 5.3, BODY, 'cavity', g, density=.4)


# ============================================================================================ lower: housing, guard, grip, controls
GRIP_Y = (2.0, -152.0)
GRIP_BACK = (-92.0, -78.0, .445)        # (y, z, dz per -dy): backstrap through the glove's height
GRIP_FRONT = (-92.0, -15.0, .40)
FINGER_Y = (-77.0, -104.0, -131.0)      # ridges between the fingers on the front strap


def grip_back(y):
    y = np.asarray(y, float); y0, z0, k = GRIP_BACK
    return z0 + k * (y - y0) - 3.0 * np.exp(-((y + 106) / 26) ** 2) - 4.0 * np.clip((-138 - y) / 14, 0, 1) ** 2 - 6.0 * np.clip((y + 14) / 16, 0, 1) ** 2


def grip_front(y):
    y = np.asarray(y, float); y0, z0, k = GRIP_FRONT
    ridges = sum(np.exp(-((y - yk) / 6.5) ** 2) for yk in FINGER_Y)
    return z0 + k * (y - y0) + 3.0 * ridges + 3.0 * np.clip((-140 - y) / 12, 0, 1) ** 2


def grip_halfw(y):
    y = np.asarray(y, float); return 16.4 + 1.8 * np.exp(-((y + 100) / 35) ** 2) + 2.0 * np.clip((-138 - y) / 14, 0, 1) ** 1.5


GUARD_HOLE_Y = (-10.0, -50.0)
GUARD_BOT = -61.0
GUARD_BLOCK = 40.0      # the solid block between the guard opening's front edge and the well's rear face (z)
HOUSING_HALF = 20.0


def lower(ch):
    g = 'body'
    gf = lambda y: float(grip_front(y))  # noqa: E731
    gb = lambda y: float(grip_back(y))   # noqa: E731
    mw_rear = lambda y: float(mag_zc(y)) - MW_REAR_OFF  # noqa: E731
    # housing band above the guard, with the beavertail tail running back to the stock hinge
    house = F([(mw_rear(6.0) + 1.0, 6.0), (mw_rear(-8.0) + 1.0, -8.0), (gf(-8.0) + 2.0, -8.0), (gb(-14.0) + 4.0, -14.0), (-58.0, -6.0), (-84.0, -1.0), (-100.0, 0.0),
               (-100.0, 12.0)], [0, 3.0, 0, 0, 10.0, 12.0, 2.6, 0])
    S.xplate(ch, 'housing', house, -HOUSING_HALF, HOUSING_HALF, BODY, 'poly', g, b_left=2.2, b_right=2.2, density=1.1)
    # the big integral guard: its front leg runs down the well's rear wall, its bottom bar back into the grip's front strap
    yt, yb = GUARD_HOLE_Y
    guard = F([(mw_rear(-2.0) + 2.0, -2.0), (mw_rear(-40.0) + 2.0, -40.0), (mw_rear(GUARD_BOT) - 6.0, GUARD_BOT), (gf(-58.0) + 8.0, GUARD_BOT),
               (gf(-46.0) - 4.0, -46.0), (gf(-2.0) - 6.0, -2.0)], [0, 4.0, 11.0, 8.0, 4.0, 0])
    hole = F([(mw_rear(yt) - GUARD_BLOCK, yt), (mw_rear(yb) - GUARD_BLOCK, yb), (gf(yb) + 6.0, yb), (gf(yt) + 2.0, yt)], [3.0, 9.0, 8.0, 3.0])
    S.xplate(ch, 'guard', guard, -11.5, 11.5, BODY, 'poly', g, b_left=2.6, b_right=2.6, through=[dict(loop=hole, b=2.0)], density=1.1)
    # trigger (oxblood): curved blade, its tip forward
    trig = F([(39.0, -6.0), (51.0, -6.0), (54.0, -18.0), (55.5, -32.0), (53.5, -43.0), (49.0, -46.0), (46.5, -42.0), (47.5, -31.0), (45.0, -18.0)],
             [1.4, 1.4, 6.0, 8.0, 3.0, 2.0, 2.5, 6.0, 4.0])
    S.xplate(ch, 'trigger', trig, -3.3, 3.3, BODY, 'red', g, b_left=1.1, b_right=1.1, density=1.5)
    # paddle magazine release hanging from the block between the guard opening and the well: a broad dark paddle
    # the trigger finger pushes forward, its face dished; it must not read as a second trigger
    rz = mw_rear(-8.0) - GUARD_BLOCK + 1.0
    S.xplate(ch, 'release', F([(rz - 9.0, -6.0), (rz, -6.0), (rz, -24.0), (rz - 2.5, -29.0), (rz - 9.5, -27.5), (rz - 8.0, -17.0)], [1.4, 0, 0, 3.0, 3.0, 6.0]),
             -9.0, 9.0, BODY, 'steel_dark', g, b_left=1.0, b_right=1.0, density=1.2)
    # selector: a hub on each side above the grip, a long lever on the left pointing back and up
    hub = (-8.0, -1.0)
    S.revolve(ch, 'selector.hub', [(-.4, 0), (-.4, 7.0), (5.6, 7.0), (6.6, 6.0), (6.6, 0)], (-HOUSING_HALF, hub[1], hub[0]), (-1, 0, 0), BODY, 'steel_dark', g, nseg=20, density=1.3)
    S.xplate(ch, 'selector.lever', S.slot_loop(34.0, 8.0, hub[0] - 12.0, hub[1] + 5.0, 157.0, seg=.8), -LH - 4.1, -LH - 1.3, BODY, 'steel_dark', g,
             b_left=1.0, b_right=.4, density=1.4)
    S.revolve(ch, 'selector.r', [(-.4, 0), (-.4, 5.6), (2.2, 5.6), (2.8, 4.8), (2.8, 0)], (HOUSING_HALF, hub[1], hub[0]), (1, 0, 0), BODY, 'steel_dark', g, nseg=16, density=1.1)
    # the housing's push pins
    for nm, z in (('pin.hr', -70.0), ('pin.hf', mw_rear(-2.0) - 8.0)):
        for sgn in (1, -1):
            S.revolve(ch, '%s%+d' % (nm, sgn), [(-.6, 0), (-.6, 3.4), (.6, 3.4), (1.1, 2.6), (1.1, 0)], (sgn * HOUSING_HALF, -1.0, z), (sgn, 0, 0), BODY, 'steel', g, nseg=12, density=1.0)


def grip(ch):
    """Raked pistol grip with three finger ridges on the front strap, a palm swell, a flared base: rounded sections
    from inside the housing to the base, the base edge rolled."""
    y0, y1 = GRIP_Y

    def sec(V, T):
        y = y0 + V * (y1 - y0); zb, zf = grip_back(y), grip_front(y); zc = (zb + zf) / 2; hd = (zf - zb) / 2
        e = np.clip((y - y1) / 5.0, 0, 1); sh = 1 - .1 * (1 - np.sqrt(1 - (1 - e) ** 2))
        a, b = S.superellipse(T, grip_halfw(y), hd, 2.3)
        return np.stack([a * sh, y + 0 * a, zc + b * sh], -1)
    vs = np.r_[np.linspace(0, .95, 30), np.linspace(.95, 1.0, 6)[1:]]
    S.loft(ch, 'grip', sec, vs, BODY, 'grip', 'body', nu=36, density=1.2, cap0=False, cap_material='poly')


# ============================================================================================ magazine well
MAG_HW, MAG_HD = 18.5, 26.0          # magazine body half width (x) and half depth (perpendicular to its axis)
MW_CLEAR, MW_WALL = (1.6, 2.2), 4.5
MW_Y = (REC_BOT + 3.0, -54.0)
MW_REAR_OFF = (MAG_HD + MW_CLEAR[1]) / np.cos(np.arctan(MAG_T)) + MW_WALL     # z from the centreline to the well's outer rear face


def mag_well(ch):
    g = 'body'; yt, yb = MW_Y; k = 1 / np.cos(np.arctan(MAG_T)); cz = (MAG_HD + MW_CLEAR[1]) * k; cx = MAG_HW + MW_CLEAR[0]

    def inner(side, y): return float(mag_zc(y)) + side * cz
    def outer(side, y): return float(mag_zc(y)) + side * (cz + MW_WALL)
    ys = np.linspace(yb, yt, 7)
    front = np.array([(inner(1, y), y) for y in ys] + [(outer(1, yt), yt), (outer(1, yb), yb)])
    rear = np.array([(inner(-1, y), y) for y in ys[::-1]] + [(outer(-1, yb), yb), (outer(-1, yt), yt)])
    S.xplate(ch, 'mw.front', S.ccw(front), -cx - .1, cx + .1, BODY, 'poly', g, b_left=0, b_right=0, density=.6)
    S.xplate(ch, 'mw.rear', S.ccw(rear), -cx - .1, cx + .1, BODY, 'poly', g, b_left=0, b_right=0, density=.4)
    for c in ch:
        if c.name.startswith(('mw.front.c', 'mw.rear.c')): c.material = 'poly_in'; c.density = .05
    side = F([(outer(-1, yt), yt), (outer(-1, yb), yb), (outer(1, yb), yb), (outer(1, yt), yt)], [0, 2.5, 2.5, 0])
    for sgn, nm in ((1, 'right'), (-1, 'left')):
        x0, x1 = (cx, LH) if sgn > 0 else (-LH, -cx)
        S.xplate(ch, 'mw.%s' % nm, side, x0, x1, BODY, 'poly', g, b_left=1.8 if sgn < 0 else 0, b_right=1.8 if sgn > 0 else 0, density=1.2, rim_density=.9)
    for c in ch:
        if c.name in ('mw.right.c1', 'mw.left.c0'): c.material = 'poly_in'; c.density = .3
    # flared lip round the opening, chamfered outward
    zb = float(mag_zc(yb))
    lip_out = F([(outer(-1, yb) - 3.0, -LH - 2.5), (outer(1, yb) + 3.0, -LH - 2.5), (outer(1, yb) + 3.0, LH + 2.5), (outer(-1, yb) - 3.0, LH + 2.5)], [4, 5, 5, 4])
    lip_in = S.rrect_loop(2 * cz + 2.0, 2 * cx + 2.0, 4.0, cx=zb, cy=0)
    S.yplate(ch, 'mw.lip', lip_out, yb - 6.5, yb + 2.0, BODY, 'poly', g, b_bottom=1.4, b_top=2.4, kind='chamfer', through=[dict(loop=lip_in, b=1.2)], density=1.1)
    for c in ch:
        if c.name.startswith('mw.lip.h0'): c.material = 'poly_in'


# ============================================================================================ stock
HINGE_Z = (-118.0, -96.0)
STOCK_T = 11.0          # half thickness of the frame
BUTT_Z = -442.0


def stock_top(z):      # the top bar's upper and lower edges (y) at z
    z = np.asarray(z, float); return 110.0 + .0212 * (z + 112.0), 88.0 + .0212 * (z + 112.0)


def lower_bar_top(z):  # the lower bar's upper edge
    return 52.0 + .268 * (np.asarray(z, float) + 112.0)


WRAP_Z = (-150.0, -304.0)


def stock(ch):
    """Side-folding skeleton stock: a hinge block on the receiver's end, a frame of two bars and a diagonal brace (a bevelled
    polymer plate with two through openings), a rubber pad; the top bar wrapped in burlap and bound with twine."""
    g = 'body'
    hs = [(LH - 1.5, 10.0), (LH - 1.5, REC_TOP - 1.0), (-LH + 1.5, REC_TOP - 1.0), (-LH + 1.5, 10.0)]
    S.zsolid(ch, 'hinge', hs, [3.0, 5.0, 5.0, 3.0], HINGE_Z[0], HINGE_Z[1], BODY, 'poly', g, b0=1.6, b1=.8, density=1.0)
    tt = lambda z: float(stock_top(z)[0]); tb = lambda z: float(stock_top(z)[1]); lb = lambda z: float(lower_bar_top(z))  # noqa: E731
    out = F([(-112.0, 110.0), (BUTT_Z, tt(BUTT_Z)), (BUTT_Z, -48.0), (-418.0, -48.0), (-112.0, 34.0)], [0, 8.0, 6.0, 6.0, 0])
    h1 = F([(-134.0, tb(-134.0)), (-134.0, lb(-134.0)), (-262.0, lb(-262.0)), (-318.0, tb(-318.0))], [6.0, 6.0, 8.0, 6.0])
    h2 = F([(-290.0, lb(-290.0)), (BUTT_Z + 22.0, lb(BUTT_Z + 22.0)), (BUTT_Z + 22.0, tb(BUTT_Z + 22.0)), (-346.0, tb(-346.0))], [8.0, 6.0, 6.0, 6.0])
    S.xplate(ch, 'stock', out, -STOCK_T, STOCK_T, BODY, 'poly', g, b_left=4.0, b_right=4.0, through=[dict(loop=h1, b=3.0), dict(loop=h2, b=3.0)], density=1.0)
    pad = F([(BUTT_Z + 1.5, tt(BUTT_Z) + 1.0), (BUTT_Z - 11.0, tt(BUTT_Z)), (BUTT_Z - 11.5, -49.0), (BUTT_Z + 1.5, -50.0)], [0, 4.0, 4.0, 0])
    S.xplate(ch, 'buttpad', pad, -STOCK_T - 1.5, STOCK_T + 1.5, BODY, 'rubber', g, b_left=2.6, b_right=2.6, density=.8)
    # hinge knuckles on the right (the stock folds to the right), a latch button on the left
    S.revolve(ch, 'hinge.pin', [(16.0, 0), (16.0, 5.6), (17.0, 6.4), (101.0, 6.4), (102.0, 5.6), (102.0, 0)], (LH - 3.0, 0, -110.0), (0, 1, 0), BODY, 'steel_dark', g, nseg=18, density=1.0)
    S.revolve(ch, 'latch', [(-.4, 0), (-.4, 6.0), (2.4, 6.0), (3.2, 5.0), (3.2, 0)], (-LH + 1.5, 60.0, -107.0), (-1, 0, 0), BODY, 'steel_dark', g, nseg=18, density=1.2)
    # burlap round the top bar
    z0, z1 = WRAP_Z

    def wsec(V, T, extra=1.7):
        z = z0 + V * (z1 - z0); top, bot = stock_top(z); yc = (top + bot) / 2; hh = (top - bot) / 2 + extra; hw = STOCK_T + extra
        a, b = S.superellipse(T, hw, hh, 3.4)
        return np.stack([a, yc + b, z + 0 * a], -1)
    S.loft(ch, 'burlap', wsec, np.linspace(0, 1, 18), BODY, 'burlap', g, nu=40, density=1.6, cap0=True, cap1=True)
    # twine bindings: three turns near each end, one in the middle
    r = 1.0; sec = np.stack([r * np.cos(np.linspace(0, 2 * np.pi, 7)), r * np.sin(np.linspace(0, 2 * np.pi, 7))], 1)
    for k, z in enumerate((z0 - 4.0, z0 - 6.6, z0 - 9.2, (z0 + z1) / 2 + 1.3, (z0 + z1) / 2 - 1.3, z1 + 9.0, z1 + 6.4, z1 + 3.8)):
        t = np.linspace(0, 1, 29)[:-1]; p = wsec(np.full(t.shape, (z - z0) / (z1 - z0)), t, extra=1.7 + r * .8)
        p = np.vstack([p, p[:1]]); ch.append(sweep3('twine.%d' % k, p, sec, BODY, 'twine', g, density=.9))


# ============================================================================================ magazine (ump#1)
MAG_TOP = 19.0              # top of the body (the follower; the lips rise from here and hold the top round)
MAG_BASE_T = 9.0           # base plate thickness along the axis


def _mag_frame(y):
    y = np.asarray(y, float); c = np.stack([np.zeros_like(y), y, mag_zc(y)], -1)
    t = _u((0.0, -1.0, MAG_T)); n = _u((0.0, MAG_T, 1.0))
    return c, np.broadcast_to(t, c.shape), np.broadcast_to(n, c.shape)


def mag_bottom_y():
    """Body bottom (y on the centreline) that puts the magazine's bounds height centre on the game's magazine home:
    the lowest point is the base plate's rear lower corner."""
    th = np.arctan(MAG_T); top = ROUND_Y + ROUND_R
    lowest = 2 * D.MAG_HOME[1] - top
    return lowest + MAG_BASE_T * np.cos(th) + (MAG_HD + BASE_OVER[1]) * np.sin(th) + .02


ROUND_Y, ROUND_R = 26.0, 8.3
BASE_OVER = (2.6, 4.0, 3.0)     # base plate overhang: x, rear, front


def magazine(ch):
    """Builds the magazine twice: the second time with the body's bottom moved so the lowest point puts the bounds'
    height centre exactly on the game's magazine home (the base plate's rounded rear corner sets the lowest point)."""
    y_bot = mag_bottom_y()
    for _ in range(3):
        tmp = []; _magazine(tmp, y_bot)
        P = np.vstack([c.P for c in tmp]) * 1000; err = (P[:, 1].min() + P[:, 1].max()) / 2 - D.MAG_HOME[1]
        if abs(err) < .005: break
        y_bot -= 2 * err
    ch += tmp


def _magazine(ch, y_bot):
    g = 'mag'; y_hide = REC_BOT - 6.0

    def rib(a, b):            # two raised ribs along each flank
        return 1.35 * np.exp(-((b + 10.0) / 2.6) ** 4) + 1.35 * np.exp(-((b - 10.0) / 2.6) ** 4)

    def make(name, ya, yb, density, n, keys=None):
        def sec(V, T):
            y = ya + V * (yb - ya); c, t, nn = _mag_frame(y)
            a, b = S.superellipse(T, MAG_HW, MAG_HD, 6.0)
            side = np.abs(a) / MAG_HW; ramp = np.clip((y_hide - 4 - y) / 8, 0, 1) * np.clip((y - y_bot - 30.0) / 6, 0, 1)
            a = a + np.sign(a) * rib(a, b) * side ** 8 * ramp
            band = 1.1 * np.clip((y_bot + 24.0 - y) / 2.5, 0, 1)        # a bumper band above the base plate
            a = a + np.sign(a) * band; b = b + np.sign(b) * band
            return c + a[..., None] * np.array([1.0, 0, 0]) + b[..., None] * nn
        vs = np.linspace(0, 1, n)
        if keys is not None: vs = np.unique(np.r_[vs, [(k - ya) / (yb - ya) for k in keys if ya > k > yb]])
        return S.loft(ch, name, sec, vs, MAG, 'mag', g, nu=48, density=density, cap0=(name == 'mag.top'), cap1=False, cap_material='follower')
    make('mag.top', MAG_TOP, y_hide, .15, 4)        # inside the receiver: never seen with the magazine seated
    keys = [y_hide - 4.0 - d for d in (0, 2, 4, 6, 8)] + [y_bot + 30.0 + d for d in (0, 2, 4, 6)] + [y_bot + 24.0 - d for d in (0, .4, .8, 1.2, 1.7, 2.1, 2.5)]
    make('mag.body', y_hide, y_bot, 1.0, 34, keys)
    # base plate (oxblood), square to the magazine, overhanging at the front for a finger
    c, t, n = _mag_frame(np.array(y_bot)); c = c + t * -1.0
    ox, orr, of = BASE_OVER
    base = F([(-MAG_HD - orr, -MAG_BASE_T), (MAG_HD + of, -MAG_BASE_T), (MAG_HD + of, 1.0), (-MAG_HD - orr, 1.0)], [3.5, 3.5, 2.4, 2.4])
    S.plate(ch, 'mag.base', c, n, -t, base, -MAG_HW - ox, MAG_HW + ox, MAG, 'red', g, b0=1.8, b1=1.8, density=1.2)
    # feed lips and the top round
    zc = float(mag_zc(MAG_TOP))
    for sgn in (1, -1):
        x0, x1 = (7.0, 16.0) if sgn > 0 else (-16.0, -7.0)
        S.xplate(ch, 'mag.lip%+d' % sgn, F([(zc - 24.0, MAG_TOP - 2.0), (zc + 24.0, MAG_TOP - 2.0), (zc + 19.0, MAG_TOP + 11.0), (zc - 21.0, MAG_TOP + 11.0)], [1, 2, 1.5, 1]),
                 x0, x1, MAG, 'lips', g, b_left=.6, b_right=.6, density=.8)
    z0 = PORT['z'][1] - 45.0
    S.revolve(ch, 'round.case', [(z0, 0), (z0, 7.6), (z0 + 1.2, ROUND_R), (z0 + 2.4, 7.9), (z0 + 3.2, ROUND_R), (z0 + 30.0, 8.1), (z0 + 30.5, 7.9)], (0, ROUND_Y, 0), (0, 0, 1),
              MAG, 'brass', g, nseg=22, density=1.0)
    S.revolve(ch, 'round.bullet', [(z0 + 30.5, 7.8), (z0 + 34.0, 7.7), (z0 + 39.5, 5.8), (z0 + 42.5, 2.6), (z0 + 43.2, 0)], (0, ROUND_Y, 0), (0, 0, 1), MAG, 'copper', g,
              nseg=22, density=1.0)


def slot_anchors(charts):
    """{slot: [model mm]}: the game holds and seats a loose skin magazine by its mesh bounds centre (R26WeaponSkins.Apply,
    R24MagazineClearance.Seat). The height centre is set by the magazine's length (mag_bottom_y); one never-drawn point
    at the home's height fixes the depth (z) and side (x) centre."""
    P = np.vstack([c.P for c in charts if c.part == MAG]) * 1000; lo, hi = P.min(0), P.max(0); home = np.array(D.MAG_HOME)
    a = np.array(home, float)
    for i in (0, 2):
        if (lo[i] + hi[i]) / 2 > home[i]: a[i] = 2 * home[i] - hi[i]; assert a[i] <= lo[i], ('anchor', i, a, lo, hi)
        else: a[i] = 2 * home[i] - lo[i]; assert a[i] >= hi[i], ('anchor', i, a, lo, hi)
    assert lo[1] <= a[1] <= hi[1]
    return {('ump', 1): [tuple(a)]}


# ============================================================================================ charging knob, bolt head (ump#2), carrier (ump#4)
def bolt_group(ch):
    g = 'bolt'; cx, cy, cz = D.CHARGING
    S.xplate(ch, 'knob.stem', S.rrect_loop(12.0, 8.0, 2.4, cz, cy), -53.0, -14.0, BOLT, 'steel_dark', g, b_left=.6, b_right=.6, density=1.0)
    x0 = cx + 12.2                                       # the knob spans x0 to x0 - 24.6: centred on the game's charging point
    S.revolve(ch, 'knob', [(0, 0), (0, 4.6), (2.6, 4.6), (6.0, 8.6), (9.5, 10.6), (13.5, 11.2), (19.0, 10.8), (22.6, 8.6), (24.2, 4.4), (24.6, 0)],
              (x0, cy, cz), (-1, 0, 0), BOLT, 'red', g, nseg=28, density=1.6)
    zf = PORT['z'][1] - .5
    head = F([(92.0, 35.0), (zf, 35.0), (zf, 57.0), (92.0, 57.0)], 2.5)
    S.xplate(ch, 'bolthead', head, -16.0, 19.0, BOLT, 'carrier', g, b_left=.8, b_right=1.0, density=.9,
             right=[dict(loop=S.rrect_loop(70.0, 3.2, 1.5, zf - 40.0, yy), depth=1.1, b=.4, floor_material='carrier_dark') for yy in (41.0, 51.0)])
    S.xplate(ch, 'extractor', F([(zf - 22.0, BORE_Y + 4.0), (zf + .2, BORE_Y + 4.0), (zf + .2, BORE_Y + 9.0), (zf - 22.0, BORE_Y + 9.0)], 1.0), 18.6, 20.4, BOLT, 'steel', g,
             b_left=.3, b_right=.5, density=1.0)
    gc = 'carrier'
    car = F([(90.0, 35.5), (170.0, 35.5), (170.0, 59.5), (90.0, 59.5)], 2.5)
    S.xplate(ch, 'carrier', car, -15.0, 20.2, CARRIER, 'carrier', gc, b_left=.8, b_right=1.4, density=.9,
             right=[dict(loop=S.rrect_loop(20.0, 4.0, 1.8, 158.0, 46.0), depth=1.3, b=.4, floor_material='carrier_dark')])


# ============================================================================================ texel budget
def _n(*prefixes): return lambda c: c.name.startswith(prefixes)


DENSITY = [
    (_n('rec.end0', 'housing.c', 'mw.front.c', 'mw.rear.c', 'hinge.end1'), .05),
    (_n('rec.f7.p0', 'mag.top'), .1),
    (_n('rec.f0', 'rec.f2', 'rec.f4', 'rec.f6'), 1.25), (_n('rec.f3'), 1.1),
    (_n('stock.c'), 1.1), (_n('stock'), 1.0), (_n('burlap'), 1.5), (_n('twine'), .8),
    (_n('grip'), 1.25), (_n('mag.body'), 1.05), (_n('mag.base'), 1.1), (_n('guard'), 1.05),
    (_n('bolthead', 'carrier'), .7), (_n('buttpad'), .6), (_n('knob'), 1.5), (_n('rail'), .9),
]


# ============================================================================================ build
def build():
    ch = []
    receiver(ch); rails(ch); sights(ch); front_end(ch); lower(ch); grip(ch); mag_well(ch); stock(ch); magazine(ch); bolt_group(ch)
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

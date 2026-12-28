"""PALLBEARER (pump12): an original pump-action shotgun for Warp Speed, built as separate solids in model millimetres.
Design: ~/ashfall/campaign/speed/weapons/pump12/DESIGN.md. Datums: pump12_datums.py.

Slots (pump12.json parts Body, Body, Body, Magazine, Bolt; all authored in model space, ART_OFFSET 0):
  pump12#0 steel   receiver, front and rear walls, nose collar, barrel, rib, fixed tube, saddle clamp, trigger housing, pins
  pump12#1 lacquer stock and pistol grip
  pump12#2 brass   escutcheon plates, stock cartouches, trigger guard, trigger, butt plate, grip cap, stock studs, bead
  pump12#3 Magazine: the detachable front tube with its ferrule and finial cap (bounds centre = the seat, D.MAG_HOME)
  pump12#4 Bolt    fore-end, its bails, lugs and studs, the action bars and the bolt; moves back by BoltTravel (0..90)
"""
import numpy as np
from fine import kit
from . import shapes as S
from . import pump12_datums as D
from .mk18_model import sweep3

STEEL, WOOD, BRASS, MAG, BOLT = ('pump12#%d' % i for i in range(5))
SLOTS = (STEEL, WOOD, BRASS, MAG, BOLT)
ART_OFFSET = {'pump12': (0, 0, 0)}
EMPTY_SLOTS = []
BORE_Y, TUBE_Y = D.BORE_Y, D.TUBE_Y
MUZZLE_Z = D.MUZZLE[2]


def F(pts, r, seg=1.5):
    return S.fillet_loop(np.asarray(pts, float), r, seg)


def _u(v): v = np.asarray(v, float); return v / np.linalg.norm(v)


def smoothstep(a, b, x):
    t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


def stud(ch, name, center, normal, part, r=2.5, h=1.9, nseg=10, material='brass', group=None, density=.7):
    """A domed upholstery stud (or rosette lug) sunk .5 mm into the surface below."""
    prof = [(-.5, r), (0.0, r), (h * .5, r * .8), (h, 0.0)]
    S.revolve(ch, name, prof, center, normal, part, material, group or part.split('#')[0], nseg=nseg, density=density, crisp=0.0 if nseg <= 8 else .02)


# ============================================================================================ receiver (steel)
REC_Z = (-70.0, 168.0)
RHW = 21.5
REC_POLY = [(RHW, 28.0), (RHW, 92.0), (13.0, 101.0), (-13.0, 101.0), (-RHW, 92.0), (-RHW, 28.0), (-16.0, 22.0), (16.0, 22.0)]
REC_R = 4.0
REC_WALL = 3.5
REC_TOP, REC_BOT = 101.0, 22.0
INNER_POLY = [(18.0, 29.5), (18.0, 90.5), (11.5, 97.5), (-11.5, 97.5), (-18.0, 90.5), (-18.0, 29.5), (-14.5, 25.5), (14.5, 25.5)]
PORT = dict(z=(74.0, 150.0), y=(60.0, 88.0))        # ejection port, right flank
LPORT = dict(z=(84.0, 152.0), x=(-11.0, 11.0))      # loading port, bottom
FRONT_WALL = (160.0, 168.0)
REAR_WALL = (-70.0, -62.0)


def face_frames(poly=REC_POLY, r=REC_R):
    """Per polytube face: (A = first tangent point, unit edge direction e, length L) in (x, y)."""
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
    holes = {0: [_hole(0, (RHW, PORT['y'][0]), (RHW, PORT['y'][1]), *PORT['z'], 5.0)],
             6: [_hole(6, (LPORT['x'][0], REC_BOT), (LPORT['x'][1], REC_BOT), *LPORT['z'], 5.0)]}
    S.polytube(ch, 'rec', REC_POLY, REC_R, REC_Z[0], REC_Z[1], REC_WALL, STEEL, 'rec', 'rec_in', g, face_holes=holes, density=1.0,
               in_density=.2, end_bevel=1.5)
    # closed walls inside both ends, the chamber mouth on the front wall's rear face
    S.zsolid(ch, 'wall.f', INNER_POLY, 2.0, FRONT_WALL[0], FRONT_WALL[1] - .4, STEEL, 'rec_in', g, b0=0.0, b1=0.0, density=.2)
    S.zsolid(ch, 'wall.r', INNER_POLY, 2.0, REAR_WALL[0] + .4, REAR_WALL[1], STEEL, 'rec_in', g, b0=0.0, b1=0.0, density=.2)
    S.disc(ch, 'chamber', (0, BORE_Y, FRONT_WALL[0] - .05), (0, 0, -1), 10.0, STEEL, 'cavity', g, density=.2)
    S.disc(ch, 'chamber.ring', (0, BORE_Y, FRONT_WALL[0] - .04), (0, 0, -1), 13.5, STEEL, 'steel_dark', g, r_in=10.0, density=.2)
    # the lifter, seen through the loading port and the open ejection port
    S.yplate(ch, 'lifter', S.rrect_loop(70.0, 20.0, 3.0, cx=118.0, cy=0.0), 30.0, 33.0, STEEL, 'steel_dark', g, b_bottom=.5, b_top=.8, density=.25)
    S.revolve(ch, 'shell.hull', [(92.0, 0), (92.0, 9.6), (93.0, 10.4), (150.0, 10.4), (151.5, 8.8), (151.5, 0)], (0, 44.0, 0), (0, 0, 1), STEEL, 'hull', g,
              nseg=16, density=.4)
    S.revolve(ch, 'shell.head', [(90.0, 0), (90.0, 10.2), (90.8, 11.2), (92.4, 11.2), (93.0, 10.6), (104.0, 10.6), (104.0, 10.4)], (0, 44.0, 0), (0, 0, 1),
              STEEL, 'shellbrass', g, nseg=16, density=.4)
    # sight groove strip along the top flat
    S.xplate(ch, 'topstrip', F([(-56.0, REC_TOP - 1.0), (160.0, REC_TOP - 1.0), (160.0, REC_TOP + 1.4), (-56.0, REC_TOP + 1.4)], .9), -6.5, 6.5, STEEL,
             'steel_dark', g, b_left=.6, b_right=.6, density=.7)


# escutcheon plates (brass): coffin-breastplate outlines, raised 1.6 mm, clear of the port
PLATE_X = (RHW - .4, RHW + 1.6)
PLATE_Y = (33.0, 89.0)
PLATE_L = [(-56.0, 44.0), (-46.0, 33.0), (150.0, 33.0), (160.0, 44.0), (160.0, 78.0), (150.0, 89.0), (-46.0, 89.0), (-56.0, 78.0)]
PLATE_R = [(-56.0, 44.0), (-46.0, 33.0), (150.0, 33.0), (160.0, 41.0), (160.0, 49.0), (154.0, 55.0), (68.0, 55.0), (66.0, 78.0), (56.0, 89.0),
           (-46.0, 89.0), (-56.0, 78.0)]
PLATE_R_RADII = [3.0, 3.0, 3.0, 3.0, 3.0, 3.0, 4.0, 3.0, 3.0, 3.0, 3.0]


def plates(ch):
    g = 'brass'
    S.xplate(ch, 'plate.r', F(PLATE_R, PLATE_R_RADII), PLATE_X[0], PLATE_X[1], BRASS, 'plate', g, b_left=0.0, b_right=.8, density=1.0)
    S.xplate(ch, 'plate.l', F(PLATE_L, 3.0), -PLATE_X[1], -PLATE_X[0], BRASS, 'plate', g, b_left=.8, b_right=0.0, density=1.0)
    # domed screws at the plate corners
    for side, pts in ((1, ((-49.0, 40.0), (-49.0, 82.0), (152.0, 40.0), (58.0, 82.0))), (-1, ((-49.0, 40.0), (-49.0, 82.0), (153.0, 40.0), (153.0, 82.0)))):
        for k, (z, y) in enumerate(pts):
            stud(ch, 'screw.%d%+d' % (k, side), (side * (PLATE_X[1] - .3), y, z), (side, 0, 0), BRASS, r=2.6, h=1.3, nseg=12, group='brass')


def nose(ch):
    """Steel collar at the receiver front round the barrel and the fixed tube."""
    g = 'steel'; ra, rb = 15.5, 17.5
    sec = [(ra, BORE_Y), (ra * .7071, BORE_Y + ra * .7071), (0, BORE_Y + ra), (-ra * .7071, BORE_Y + ra * .7071), (-ra, BORE_Y), (-rb, TUBE_Y),
           (-rb * .7071, TUBE_Y - rb * .7071), (0, TUBE_Y - rb), (rb * .7071, TUBE_Y - rb * .7071), (rb, TUBE_Y)]
    S.zsolid(ch, 'nose', sec, [4.0, 7.0, 7.0, 7.0, 4.0, 4.0, 7.0, 7.0, 7.0, 4.0], REC_Z[1] - 4.0, 182.0, STEEL, 'steel_dark', g, b0=0.0, b1=2.0, density=.8)


HOUSING = dict(z=(-62.0, 76.0), y=(16.0, REC_BOT + 4.0), hw=15.0)


def trigger_group(ch):
    """Steel trigger housing under the receiver, brass guard and trigger (the UNDERTOW hand pose), domed pins."""
    (z0, z1), (y0, y1), hw = HOUSING['z'], HOUSING['y'], HOUSING['hw']
    out = F([(z0, y1), (z1, y1), (z1, y0 + 4.0), (z1 - 6.0, y0), (z0 + 30.0, y0), (z0 + 8.0, y0 + 3.0), (z0, y0 + 5.5)], [0, 0, 4.0, 4.0, 10.0, 5.0, 2.5])
    S.xplate(ch, 'housing', out, -hw, hw, STEEL, 'rec', 'steel', b_left=1.6, b_right=1.6, density=.9)
    guard = F([(-6.0, y0 + 6.0), (74.0, y0 + 6.0), (74.0, 10.0), (64.0, -6.0), (8.0, -8.5), (-6.0, 2.0)], [0, 0, 6.0, 9.0, 12.0, 6.0])
    hole = F([(2.0, y0 + .5), (64.0, y0 + .5), (58.0, -.5), (12.0, -2.5), (3.0, 4.0)], [3.0, 6.0, 7.0, 9.0, 4.0])
    S.xplate(ch, 'guard', guard, -6.0, 6.0, BRASS, 'brass', 'brass', b_left=1.8, b_right=1.8, through=[dict(loop=hole, b=1.4)], density=1.1)
    trig = F([(13.0, y0 + .5), (21.0, y0 + .5), (23.5, 8.0), (22.5, 0.0), (19.5, -3.5), (16.5, -2.0), (17.5, 6.0), (15.0, 12.0)],
             [1.0, 1.0, 5.0, 4.0, 2.0, 2.0, 4.0, 3.0])
    S.xplate(ch, 'trigger', trig, -3.2, 3.2, BRASS, 'brass', 'brass', b_left=.8, b_right=.8, density=1.3)
    for k, zc in enumerate((-44.0, 62.0)):
        for sgn in (1, -1):
            S.revolve(ch, 'pin.%d%+d' % (k, sgn), [(0, 0), (0, 3.6), (.6, 3.6), (1.3, 2.8), (1.8, 1.1), (1.9, 0)], (sgn * (hw - .4), 19.5, zc), (sgn, 0, 0),
                      STEEL, 'steel', 'steel', nseg=14)


# ============================================================================================ barrel, rib, bead, tubes, clamp (steel)
BARREL_R = 12.0
TUBE_R = 14.0
FIXED_TUBE_Z = (160.0, 486.0)
CLAMP_Z = (662.0, 680.0)
RIB = dict(z=(186.0, 762.0), y=(BORE_Y + BARREL_R - 2.5, BORE_Y + BARREL_R + 3.5), hw=4.0)
BEAD = (0.0, RIB['y'][1] + 2.2, 754.0)


def barrel(ch):
    g = 'steel'
    S.revolve(ch, 'barrel', [(FRONT_WALL[1] - 1.0, 13.6), (204.0, 13.6), (210.0, 12.6), (216.0, BARREL_R + .3), (744.0, BARREL_R), (746.0, 12.9), (768.5, 12.9),
                             (MUZZLE_Z, 12.0), (MUZZLE_Z, 9.6)], (0, BORE_Y, 0), (0, 0, 1), STEEL, 'barrel', g, nseg=32)
    S.revolve(ch, 'bore', [(MUZZLE_Z - 30.0, 9.6), (MUZZLE_Z, 9.6)], (0, BORE_Y, 0), (0, 0, 1), STEEL, 'cavity', g, nseg=24, inward=True, density=.3)
    S.disc(ch, 'bore.end', (0, BORE_Y, MUZZLE_Z - 30.0), (0, 0, 1), 9.6, STEEL, 'cavity', g, density=.2)
    (z0, z1), (y0, y1), hw = RIB['z'], RIB['y'], RIB['hw']
    S.xplate(ch, 'rib', F([(z0, y0), (z1, y0), (z1, y1 - 1.0), (z1 - 3.0, y1), (z0 + 4.0, y1), (z0, y1 - 2.0)], [0, 0, 1.0, 1.0, 2.0, 1.0]), -hw, hw,
             STEEL, 'steel_dark', g, b_left=.6, b_right=.6, density=.8)
    S.revolve(ch, 'bead', [(-.6, 2.0), (0.0, 2.2), (1.4, 2.6), (2.8, 2.3), (3.9, 1.3), (4.4, 0.0)], (0, y1 - .4, BEAD[2]), (0, 1, 0), BRASS, 'brass', 'brass',
              nseg=16, density=.8)
    # fixed magazine tube inside the fore-end, its collar facing the detachable front tube
    t0, t1 = FIXED_TUBE_Z
    S.revolve(ch, 'tube', [(t0, TUBE_R), (t1 - 8.0, TUBE_R)], (0, TUBE_Y, 0), (0, 0, 1), STEEL, 'tube', g, nseg=28)
    S.revolve(ch, 'collar', [(t1 - 8.0, TUBE_R - .2), (t1 - 8.0, 15.6), (t1 - 7.0, 16.2), (t1 - .8, 16.2), (t1, 15.4), (t1, 10.0)], (0, TUBE_Y, 0), (0, 0, 1),
              STEEL, 'steel_dark', g, nseg=28)
    S.disc(ch, 'collar.mouth', (0, TUBE_Y, t1 - .05), (0, 0, 1), 10.05, STEEL, 'cavity', g, density=.2)
    # saddle clamp: a band round the barrel and an open-bottomed yoke hugging the front tube's top half
    c0, c1 = CLAMP_Z
    S.revolve(ch, 'clamp.band', [(c0, BARREL_R - .2), (c0, 15.0), (c0 + 1.2, 15.8), (c1 - 1.2, 15.8), (c1, 15.0), (c1, BARREL_R - .2)], (0, BORE_Y, 0), (0, 0, 1),
              STEEL, 'steel_dark', g, nseg=28)
    ri = TUBE_R + .5; arc = [(ri * np.cos(a), TUBE_Y + ri * np.sin(a)) for a in np.linspace(np.pi, 0, 19)]
    yoke = np.array([(18.5, TUBE_Y), (18.5, 66.0), (12.0, 72.0), (-12.0, 72.0), (-18.5, 66.0), (-18.5, TUBE_Y)] + arc, float)
    loop = S.ccw(S.fillet_loop(yoke, np.r_[[0, 3.0, 3.0, 3.0, 3.0, 0], np.zeros(len(arc))], seg=1.2))
    S.zplate(ch, 'clamp.yoke', loop, c0 + 1.0, c1 - 1.0, STEEL, 'steel_dark', g, b_rear=.8, b_front=.8, density=.8)


# ============================================================================================ stock and grip (lacquer, brass)
# Round 2: a real shotgun stock, lofted along z. Side line: a slim wrist behind the receiver, a dip for the thumb, a
# scooped comb nose rising to a straight comb, a rounded heel, a down-pitched butt with a pointed toe, and a belly that
# sweeps up behind the pistol grip. Section: flat coffin-board flanks (a faint swell), a well-rounded comb, a rounded belly.
STOCK_FRONT = -64.0
BUTT_Z = -428.0               # the heel
PITCH = 9.0                   # the toe sits this far behind the heel
STOCK_BULGE = .6              # flank swell at mid height, mm
_TOPK = [(-64, 97.0), (-80, 96.0), (-105, 90.5), (-140, 85.0), (-165, 85.6), (-185, 89.6), (-205, 95.2), (-228, 96.6), (-300, 96.0), (-390, 93.8),
         (-416, 93.0), (-428, 91.2)]
_BOTK = [(-64, 17.0), (-82, 18.0), (-105, 16.5), (-140, 6.0), (-200, -18.0), (-300, -55.0), (-390, -86.0), (-428, -97.0)]
_HWK = [(-64, 19.0), (-90, 17.0), (-125, 15.5), (-160, 16.5), (-210, 19.8), (-245, 21.0), (-428, 21.0)]
STOCK_HW = 21.0


def _pchip(knots):
    from scipy.interpolate import PchipInterpolator
    k = sorted(knots); return PchipInterpolator([p[0] for p in k], [p[1] for p in k], extrapolate=True)


stock_top, stock_bot, stock_hw = _pchip(_TOPK), _pchip(_BOTK), _pchip(_HWK)
_SEG = np.array([0, .22, .32, .40, .50, .72, .82, .90, 1.0])   # right flank, comb arcs + flat, left flank, belly arcs + flat


def stock_section(zl, T):
    """Stock surface point at the unsheared station z `zl` and loop parameter T (CCW seen from behind, T 0 = foot of the
    right flank). Near the butt the section is sheared back by PITCH toward the toe."""
    zl = np.asarray(zl, float); T = np.mod(np.asarray(T, float), 1.0); zl, T = np.broadcast_arrays(zl, T)
    hw, yt, yb = stock_hw(zl), stock_top(zl), stock_bot(zl); rt, rb = .8 * hw, .55 * hw
    x = np.zeros_like(T); y = np.zeros_like(T)
    k = np.clip(np.searchsorted(_SEG, T, side='right') - 1, 0, 7); s = (T - _SEG[k]) / (_SEG[k + 1] - _SEG[k])
    f0, f1 = yb + rb, yt - rt
    bul = STOCK_BULGE * (1 - (2 * s - 1) ** 2)
    for kk, (xx, yy) in enumerate((
            (hw + bul, f0 + s * (f1 - f0)),
            (hw - rt + rt * np.cos(s * np.pi / 2), f1 + rt * np.sin(s * np.pi / 2)),
            ((hw - rt) * (1 - 2 * s), yt + 0 * s),
            (-(hw - rt) + rt * np.cos(np.pi / 2 + s * np.pi / 2), f1 + rt * np.sin(np.pi / 2 + s * np.pi / 2)),
            (-hw - bul, f1 + s * (f0 - f1)),
            (-(hw - rb) + rb * np.cos(np.pi + s * np.pi / 2), f0 + rb * np.sin(np.pi + s * np.pi / 2)),
            (-(hw - rb) * (1 - 2 * s), yb + 0 * s),
            ((hw - rb) + rb * np.cos(1.5 * np.pi + s * np.pi / 2), f0 + rb * np.sin(1.5 * np.pi + s * np.pi / 2)))):
        m = k == kk; x[m] = xx[m]; y[m] = yy[m]
    w = smoothstep(BUTT_Z + 44.0, BUTT_Z, zl)
    z = zl - PITCH * (yt - y) / (yt - yb) * w
    return np.stack([x, y, z], -1)


def flank_x(z, y):
    """|x| of the stock flank at (z, y) (unsheared region, z > BUTT_Z + 44)."""
    hw, yt, yb = stock_hw(z), stock_top(z), stock_bot(z); rt, rb = .8 * hw, .55 * hw
    s = np.clip((np.asarray(y, float) - (yb + rb)) / ((yt - rt) - (yb + rb)), 0, 1)
    return hw + STOCK_BULGE * (1 - (2 * s - 1) ** 2)


# The coffin lid on each flank: a six-sided coffin outline (head toward the butt, shoulders, a long taper to the foot by the
# wrist) as a sunken bevel line in the lacquer, edged outside with domed upholstery studs. CCW in (z, y).
COFFIN = [(-410.0, -37.0), (-350.0, -50.0), (-188.0, 15.0), (-188.0, 63.0), (-350.0, 67.0), (-410.0, 31.0)]
COFFIN_R = 4.0
STUD_OFF, STUD_PITCH = 5.6, 9.6


def coffin_outline():
    return S.ccw(F(COFFIN, COFFIN_R, 1.0))


def stock_studs(ch):
    """Domed brass upholstery studs round the coffin lid, a stud on every corner, both flanks."""
    poly = S.ccw(np.asarray(COFFIN, float)); out = S.offset(poly, STUD_OFF); pts = []
    for i in range(len(out)):
        a, b = out[i], out[(i + 1) % len(out)]; n = max(1, int(round(np.linalg.norm(b - a) / STUD_PITCH)))
        pts += [tuple(a + (b - a) * j / n) for j in range(n)]
    k = 0
    for side in (1, -1):
        for z, y in pts:
            stud(ch, 'sstud.%d' % k, (side * float(flank_x(z, y)), y, z), (side, 0, 0), BRASS, r=2.5, h=1.9, nseg=8, group='brass', density=.55); k += 1
    return len(pts) * 2


# The cartouche: a raised cast-brass coffin-lid inlay, a pointed oval with a lobe above and below, on the lid's long axis.
CART_C = (-296.0, 18.0)
CART_ANG = np.degrees(np.arctan2(39.0 - (-3.0), -188.0 - (-410.0)))     # along the coffin's axis (foot end up)
CART_A, CART_B = 62.0, 34.0          # half length to the points, half height
CART_RISE = 1.5


def cartouche_local(n=48):
    """The outline in its own frame (u along the axis toward the muzzle, v up), CCW, mm: a full oval drawn to a small
    blunted point at each end, like a coffin breastplate."""
    x = np.sin(np.linspace(-np.pi / 2, np.pi / 2, n))
    g = (1 - x * x) ** .62
    top = np.stack([x * CART_A, CART_B * g], 1)[::-1]; bot = np.stack([x * CART_A, -CART_B * g], 1)
    loop = np.vstack([bot[:-1], top[:-1]])
    return F(loop, np.where(np.abs(loop[:, 0]) > CART_A - .5, 3.0, 0.0), .8)


def cart_to_model(uv):
    a = np.radians(CART_ANG); c, s = np.cos(a), np.sin(a); uv = np.asarray(uv, float)
    return np.stack([CART_C[0] + c * uv[..., 0] - s * uv[..., 1], CART_C[1] + s * uv[..., 0] + c * uv[..., 1]], -1)


def model_to_cart(z, y):
    a = np.radians(CART_ANG); c, s = np.cos(a), np.sin(a); dz, dy = np.asarray(z) - CART_C[0], np.asarray(y) - CART_C[1]
    return c * dz + s * dy, -s * dz + c * dy


def cartouche_xs():
    """(x0, x1) of the right cartouche: sunk .4 mm into the flank swell, raised CART_RISE above it."""
    zy = cart_to_model(cartouche_local()); fx = flank_x(zy[:, 0], zy[:, 1])
    return float(fx.min()) - .4, float(flank_x(*CART_C)) + CART_RISE


def cartouche(ch):
    loop = S.ccw(cart_to_model(cartouche_local())); x0, x1 = cartouche_xs()
    S.xplate(ch, 'cart.r', loop, x0, x1, BRASS, 'cartouche', 'brass', b_left=0.0, b_right=.7, density=1.0)
    S.xplate(ch, 'cart.l', loop, -x1, -x0, BRASS, 'cartouche', 'brass', b_left=.7, b_right=0.0, density=1.0)


STOCK_ZS = np.r_[STOCK_FRONT, -66.0, np.arange(-70.0, -384.0, -7.0), np.linspace(-384.0, BUTT_Z, 12)]


def stock(ch):
    z0, z1 = STOCK_ZS[0], STOCK_ZS[-1]

    def sec(V, T):
        return stock_section(z0 + V * (z1 - z0), T)
    S.loft(ch, 'stock', sec, (STOCK_ZS - z0) / (z1 - z0), WOOD, 'lacquer', 'wood', nu=72, density=1.0, cap0=True, cap1=True, max_len=230)
    # brass butt plate in the pitched butt plane, its edge rolled .6 mm proud of the wood, two domed screws
    heel = np.array([0.0, float(stock_top(BUTT_Z)), BUTT_Z]); toe = np.array([0.0, float(stock_bot(BUTT_Z)), BUTT_Z - PITCH])
    eb = _u(heel - toe); ea = np.array([1.0, 0, 0]); nn = np.cross(ea, eb); org = (heel + toe) / 2
    ring = stock_section(np.full(120, BUTT_Z), np.linspace(0, 1, 120, endpoint=False))
    loop = S.ccw(np.stack([(ring - org) @ ea, (ring - org) @ eb], 1)); loop = S.offset(loop, .6)
    S.plate(ch, 'buttplate', org, ea, eb, loop, -6.0, .8, BRASS, 'brass', 'brass', b0=1.8, b1=0.0, ns=3, density=.7, cap1=False)
    for k, sb in enumerate((-58.0, 52.0)):
        c = org + eb * sb + nn * -6.0
        stud(ch, 'bscrew.%d' % k, c, -nn, BRASS, r=3.0, h=1.2, nseg=12, group='brass', density=.6)
    stock_studs(ch)
    cartouche(ch)


GRIP_Y = (18.0, -105.0)


def grip_back(y):
    y = np.asarray(y, float)
    return D.GLOVE[2] - 1.5 + .40 * (y - D.GLOVE[1]) - 1.5 * np.exp(-((y + 62) / 22) ** 2)


def grip_front(y):
    y = np.asarray(y, float)
    return grip_back(y) + 44.0 + 2.5 * np.exp(-((y + 68) / 18) ** 2) - 3.0 * np.exp(-((y + 38) / 10) ** 2) + 4.0 * smoothstep(-92.0, -105.0, y)


def grip_halfw(y):
    y = np.asarray(y, float); return 14.5 + 1.4 * np.exp(-((y + 62) / 26) ** 2) + 2.2 * smoothstep(-90.0, -105.0, y)


def _grip_sec(y, T):
    zb, zf = grip_back(y), grip_front(y); zc = (zb + zf) / 2; hd = (zf - zb) / 2
    e = np.clip((y - GRIP_Y[1]) / 4.0, 0, 1); sh = 1 - .07 * (1 - np.sqrt(1 - (1 - e) ** 2))
    a, b = S.superellipse(T, grip_halfw(y), hd, 2.8)
    return a * sh, zc + b * sh


def grip(ch):
    y0, y1 = GRIP_Y

    def sec(V, T):
        y = y0 + V * (y1 - y0); a, z = _grip_sec(y, T); return np.stack([a, y + 0 * a, z], -1)
    vs = np.r_[np.linspace(0, .95, 22), np.linspace(.95, 1.0, 5)[1:]]
    S.loft(ch, 'grip', sec, vs, WOOD, 'lacquer', 'wood', nu=40, density=1.0, cap0=False, cap1=False)
    t = np.linspace(0, 1, 61)[:-1]; a, z = _grip_sec(y1, t)
    loop = S.ccw(np.stack([a, z], 1)); c = loop.mean(0); loop = (loop - c) * 1.05 + c
    S.plate(ch, 'gripcap', (0, y1, 0), (1, 0, 0), (0, 0, 1), loop, -1.0, 4.5, BRASS, 'brass', 'brass', b0=0.0, b1=1.6, cap0=False, density=.8)


# ============================================================================================ fore-end, bails, action bars, bolt (Bolt slot)
FORE_Z = (274.0, 474.0)
FORE_TOP = 66.0
FORE_HW = 25.0
FORE_N = 3.0


def fore_hw(z):
    z = np.asarray(z, float); z0, z1 = FORE_Z
    return FORE_HW + 1.6 * np.exp(-((z - z0 - 9) / 7) ** 2) + 1.6 * np.exp(-((z - z1 + 9) / 7) ** 2) - 1.2 * smoothstep(z0 + 24, z0, z) - 1.2 * smoothstep(z1 - 24, z1, z)


def fore_bot(z):
    z = np.asarray(z, float); z0, z1 = FORE_Z
    return 6.0 - 2.5 * np.exp(-((z - 362) / 60) ** 2) - 3.0 * np.exp(-((z - z0 - 9) / 7) ** 2) - 3.0 * np.exp(-((z - z1 + 9) / 7) ** 2) \
        + 10.0 * smoothstep(z0 + 22, z0, z) + 12.0 * smoothstep(z1 - 26, z1, z)


def _fore_ends(z):
    z0, z1 = FORE_Z; e = np.clip(np.minimum((z - z0) / 3.0, (z1 - z) / 3.0), 0, 1); return 1 - .08 * (1 - np.sqrt(1 - (1 - e) ** 2))


def fore_point(z, T):
    """A point on the fore-end surface (z, loop parameter T)."""
    z = np.asarray(z, float); bot = fore_bot(z); yc = (FORE_TOP + bot) / 2; hh = (FORE_TOP - bot) / 2
    a, b = S.superellipse(T, fore_hw(z), hh, FORE_N); sh = _fore_ends(z)
    return np.stack([a * sh, yc + b * (sh * .5 + .5), z + 0 * a], -1)


def fore_normal(z, T, d=1e-3):
    p = fore_point(z, T); pt = fore_point(z, T + d) - fore_point(z, T - d); pz = fore_point(z + .5, T) - fore_point(z - .5, T)
    n = np.cross(pz, pt); n /= np.linalg.norm(n, axis=-1, keepdims=True)
    z = np.asarray(z, float); cen = np.stack([0 * z, (FORE_TOP + fore_bot(z)) / 2 + 0 * z, z], -1)
    return n * np.where((n * (p - cen)).sum(-1) > 0, 1.0, -1.0)[..., None]


def fore(ch):
    z0, z1 = FORE_Z

    def sec(V, T):
        return fore_point(z0 + V * (z1 - z0), T)
    vs = np.r_[np.linspace(0, .05, 6), np.linspace(.05, .95, 30)[1:-1], np.linspace(.95, 1, 6)]
    S.loft(ch, 'fore', sec, vs, BOLT, 'lacquer', 'fore', nu=56, density=1.0, cap0=True, cap1=True)


BAIL_Z = (322.0, 362.0, 402.0)
BAIL_T = (.07, .41)          # loop parameter range on the right flank (T 0 = +x at mid height); left = .5 + ...


def bail_radius(u):
    """Bar radius along a bail (u -1..1): a turned coffin-handle bar with a central knop between two collar rings, so the
    handle reads as cast hardware and never as a plain stroke."""
    u = np.asarray(u, float)
    return 3.4 + 1.5 * np.exp(-(u / .13) ** 2) + .75 * np.exp(-((np.abs(u) - .27) / .045) ** 2)


def sweep_var(name, path, radius, nsec, part, material, group, density=.8):
    """sweep3 with a circular section whose radius varies along the path (radius: one value per path point)."""
    path = np.asarray(path, float); tan = np.gradient(path, axis=0); tan /= np.linalg.norm(tan, axis=1, keepdims=True)
    n0 = np.cross(tan[0], [0, 0, 1.0]); n0 = n0 / np.linalg.norm(n0) if np.linalg.norm(n0) > 1e-6 else np.array([1.0, 0, 0]); N = [n0]
    for i in range(1, len(path)):
        v = N[-1] - tan[i] * (N[-1] @ tan[i]); N.append(v / np.linalg.norm(v))
    N = np.array(N); B = np.cross(tan, N); k = np.arange(len(path), dtype=float); th = np.linspace(0, 2 * np.pi, nsec + 1)
    j = np.arange(nsec + 1, dtype=float)

    def f(U, V):
        c = np.stack([np.interp(U, k, path[:, i]) for i in range(3)], -1); nn = np.stack([np.interp(U, k, N[:, i]) for i in range(3)], -1)
        bb = np.stack([np.interp(U, k, B[:, i]) for i in range(3)], -1); r = np.interp(U, k, radius)[..., None]; a = np.interp(V, j, th)
        return c + r * (nn * np.cos(a)[..., None] + bb * np.sin(a)[..., None])
    c = kit.surface(name, f, k, j, part, material, group, flip=False, density=density, wrap_v=True)
    cen = np.stack([np.interp(np.repeat(k, len(j)), k, path[:, i]) for i in range(3)], -1) * .001
    if (c.N * (c.P - cen)).sum() < 0: c = kit.surface(name, f, k, j, part, material, group, flip=True, density=density, wrap_v=True)
    return c


def bails(ch):
    """Three swing-bail coffin handles per flank, hung vertically as the fore-end's grip ribs: a bowed, turned brass bar
    (central knop, two collar rings) between two rosette lugs."""
    for side in (1, -1):
        for k, z in enumerate(BAIL_Z):
            ts = np.linspace(-.13, .13, 41) + (0 if side > 0 else .5)
            P = fore_point(np.full_like(ts, z), ts); N = fore_normal(np.full_like(ts, z), ts)
            u = np.linspace(-1, 1, len(ts)); bow = 4.4 + 3.6 * (1 - u * u)
            path = P + N * bow[:, None]
            # the bar ends sit on the lugs (lug top 3.4 mm, bar underside 1.0 mm off the wood)
            ch.append(sweep_var('bail.%d%+d' % (k, side), path, bail_radius(u), 12, BOLT, 'brass', 'brass', density=.9))
            for j, t in enumerate((ts[0], ts[-1])):
                p = fore_point(z, t); n = fore_normal(z, t)
                stud(ch, 'lug.%d%d%+d' % (k, j, side), p, n, BOLT, r=6.2, h=3.4, nseg=16, group='brass', density=.8)


def fore_studs(ch):
    """Brass upholstery studs along both top shoulders of the fore-end and round its two flanges."""
    n = 0
    for side in (1, -1):
        t = .16 if side > 0 else .34
        for z in np.arange(FORE_Z[0] + 22.0, FORE_Z[1] - 21.0, 9.0):
            p = fore_point(z, t); nn = fore_normal(z, t)
            stud(ch, 'fstud.%d' % n, p, nn, BOLT, r=2.3, h=1.7, nseg=8, group='brass', density=.55); n += 1
    return n


BAR = dict(x=(15.2, 18.2), y=(42.0, 52.0), z=(118.0, 300.0))
BOLT_BLOCK = dict(x=10.0, y=(62.0, 94.0), z=(70.0, FRONT_WALL[0] - .6))


def action(ch):
    (x0, x1), (y0, y1), (z0, z1) = BAR['x'], BAR['y'], BAR['z']
    out = F([(z0, y0), (z1, y0), (z1, y1), (z0, y1)], 1.2)
    for side in (1, -1):
        xa, xb = sorted((side * x0, side * x1))
        S.xplate(ch, 'bar%+d' % side, out, xa, xb, BOLT, 'steel', 'action', b_left=.5, b_right=.5, density=.7)
    bx, (by0, by1), (bz0, bz1) = BOLT_BLOCK['x'], BOLT_BLOCK['y'], BOLT_BLOCK['z']
    sec = [(bx, by0), (bx, by1), (-bx, by1), (-bx, by0)]
    S.zsolid(ch, 'bolt', sec, [3.0, 3.0, 3.0, 3.0], bz0, bz1, BOLT, 'boltsteel', 'action', b0=1.2, b1=1.2, density=.6,
             face_holes={0: [dict(loop=S.rrect_loop(7.0, 52.0, 2.4, cx=(by1 - by0) - 11.0, cy=112.0), depth=2.0, b=.4)]})
    S.revolve(ch, 'bolt.extractor', [(0, 0), (0, 3.0), (.6, 3.0), (1.4, 2.0), (1.6, 0)], (bx - .3, 70.0, 140.0), (1, 0, 0), BOLT, 'steel', 'action', nseg=12,
              density=.5)


# ============================================================================================ the detachable front tube (Magazine)
def magazine(ch):
    z0, z1 = D.MAG_Z; g = 'mag'
    S.revolve(ch, 'mag.tube', [(z0 + 8.0, 14.2), (z1 - 27.0, 14.2)], (0, TUBE_Y, 0), (0, 0, 1), MAG, 'tube', g, nseg=28, density=.9)
    S.revolve(ch, 'mag.ferrule', [(z0, 10.0), (z0, 15.6), (z0 + 1.0, 16.6), (z0 + 8.0, 16.6), (z0 + 10.0, 14.8), (z0 + 10.0, 14.0)], (0, TUBE_Y, 0), (0, 0, 1),
              MAG, 'brass', g, nseg=28, density=.9)
    S.disc(ch, 'mag.mouth', (0, TUBE_Y, z0 + .05), (0, 0, -1), 10.05, MAG, 'cavity', g, density=.2)
    # coffin finial: a collar, a waist, a bulb and a short point
    zc = z1 - 29.0
    S.revolve(ch, 'mag.finial', [(zc, 13.9), (zc, 15.8), (zc + 1.2, 16.6), (zc + 4.5, 16.6), (zc + 6.0, 14.6), (zc + 8.5, 13.0), (zc + 12.0, 15.2),
                                 (zc + 16.0, 17.0), (zc + 19.5, 15.6), (zc + 22.5, 11.0), (zc + 25.0, 6.0), (zc + 27.5, 2.6), (z1, 0.0)],
              (0, TUBE_Y, 0), (0, 0, 1), MAG, 'brass', g, nseg=32, density=1.0)


# ============================================================================================ texel budget and build
def _n(*prefixes): return lambda c: c.name.startswith(prefixes)


DENSITY = [
    (_n('rec.in', 'wall', 'chamber', 'lifter', 'shell', 'bolt.', 'collar.mouth', 'mag.mouth', 'bore'), .2),
    (_n('plate.r.c0', 'plate.l.c1'), 2.4), (_n('plate.r.c1', 'plate.l.c0'), .12), (_n('plate'), .9), (_n('screw'), .5), (_n('cart.r.c0', 'cart.l.c1'), 2.4), (_n('cart'), .5),
    (_n('rec.f0', 'rec.f4'), .7), (_n('rec.f2'), 1.5), (_n('rec.f1', 'rec.f3'), 1.1), (_n('rec'), .8), (_n('topstrip'), .6),
    (_n('housing'), .8), (_n('guard', 'trigger'), 1.1), (_n('pin'), .5), (_n('nose'), .8),
    (_n('barrel'), 1.0), (_n('rib'), .8), (_n('bead'), .8), (_n('tube'), .6), (_n('collar'), .8), (_n('clamp'), .9),
    (_n('stock.cap'), .15), (_n('stock'), 1.2), (_n('buttplate'), .7), (_n('bscrew'), .5), (_n('sstud', 'fstud'), .45), (_n('grip'), 1.0),
    (_n('gripcap'), .6), (_n('fore'), 1.3), (_n('bail'), .9), (_n('lug'), .8), (_n('bar'), .6), (_n('bolt'), .55),
    (_n('mag.tube'), .9), (_n('mag.ferrule'), .9), (_n('mag.finial'), 1.1),
]


def build():
    ch = []
    receiver(ch); plates(ch); nose(ch); trigger_group(ch); barrel(ch); stock(ch); grip(ch); fore(ch); bails(ch); fore_studs(ch); action(ch); magazine(ch)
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

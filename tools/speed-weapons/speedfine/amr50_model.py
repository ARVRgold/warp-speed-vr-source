"""WRECKER (amr50): an original heavy anti-materiel rifle for Warp Speed, built as separate solids in model millimetres
(modelScales 1: model mm = world mm). Design: ~/ashfall/campaign/speed/weapons/amr50/DESIGN.md. Datums: amr50_datums.py.

The last car standing in a dead county fair's demolition derby, cut up and welded into a rifle: a tall slab receiver of
re-hammered body steel with a welded patch panel on each flank, a long body-steel shroud round a fat barrel, a length of
bumper bar hung under the shroud as the fore-end grip, a big welded multi-port brake ending in a cut exhaust tip, a short
5-round box magazine in a welded well ahead of a steering-wheel-rubber pistol grip, a box-beam comb over a bent tow-hook
loop as the butt frame, a slab of tyre as the recoil pad, a gear-shift knob as the charging handle, tall ghost-ring irons,
and a sling loop with a prize rosette wired to it.

Slots (amr50.json parts Body, Body, Body, Magazine, Bolt; all authored in model space, ART_OFFSET 0):
  amr50#0 paint   painted body steel: receiver shell and flank patches, end plates, shroud, stock beam
  amr50#1 steel   bare / dark steel: lower housing, well, guard, trigger, barrel, brake, exhaust tip, sights, tow-hook loop,
                  butt plate, bumper bar and its tabs, sling loop, weld beads
  amr50#2 soft    steering-wheel rubber grip, tyre pad, prize rosette
  amr50#3 Magazine  the dented box magazine with its welded strap and base plate (bounds centre = D.MAG_HOME)
  amr50#4 Bolt    the bolt and the gear-knob charging handle; moves back by BoltTravel (0..90)
"""
import numpy as np
from scipy.interpolate import CubicSpline
from fine import kit
from . import shapes as S
from . import amr50_datums as D
from .mk18_model import sweep3

PAINT, STEEL, SOFT, MAG, BOLT = ('amr50#%d' % i for i in range(5))
SLOTS = (PAINT, STEEL, SOFT, MAG, BOLT)
ART_OFFSET = {'amr50': (0, 0, 0)}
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


def weld_ring(ch, name, center, axis, R, r=2.2, nseg=36, part=None, density=.6):
    """A bead of weld round a joint: a squashed torus about `axis`."""
    prof = [(-r, R), (-r * .6, R + r * .75), (0.0, R + r), (r * .6, R + r * .75), (r, R)]
    S.revolve(ch, name, prof, center, axis, part or STEEL, 'weld', 'steel', nseg=nseg, density=density, crisp=0.0)


def _rod(ch, name, pts, r, part, material, group, n=14, density=.5, step=.2):
    p = np.asarray(pts, float); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    path = CubicSpline(s, p, axis=0, bc_type='natural')(np.linspace(0, s[-1], max(6, int(s[-1] * step))))
    th = np.linspace(0, 2 * np.pi, n + 1)[:-1]; sec = np.stack([r * np.cos(th), r * np.sin(th)], 1)
    ch.append(sweep3(name, path, sec, part, material, group, density=density)); return path


# ============================================================================================ receiver (painted body steel)
REC_Z = (-110.0, 290.0)
RHW = 31.0                                                                          # r2 heft: 54 -> 62 wide, 92 -> 112 tall
REC_TOP, REC_BOT = 124.0, 12.0
REC_POLY = [(RHW, 18.0), (RHW, 116.0), (25.0, REC_TOP), (-25.0, REC_TOP), (-RHW, 116.0), (-RHW, 18.0), (-25.0, REC_BOT), (25.0, REC_BOT)]
REC_R = 4.0
REC_WALL = 3.5
INNER_POLY = [(27.0, 20.0), (27.0, 114.0), (23.0, 120.0), (-23.0, 120.0), (-27.0, 114.0), (-27.0, 20.0), (-23.0, 15.6), (23.0, 15.6)]
PORT = dict(z=(152.0, 252.0), y=(44.0, 94.0))                                      # ejection port, right flank: shows the bolt face and breech
CSLOT = dict(z=(D.CHARGING[2] - D.MAX_TRAVEL - 10.0, D.CHARGING[2] + 10.0), y=(D.CHARGING[1] - 6.5, D.CHARGING[1] + 6.5))   # left flank
FRONT_WALL = (282.0, 288.0)
PATCH = dict(z=(-96.0, 96.0), y=(24.0, 110.0), t=1.6)                               # hammered patch panel welded on each flank
ROUNDEL = dict(z=-2.0, y=67.0, r=37.0)
COVER = dict(z=(-18.0, 272.0), poly=[(23.0, 123.0), (23.0, 127.0), (17.0, 133.0), (-17.0, 133.0), (-23.0, 127.0), (-23.0, 123.0)])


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
    g = 'paint'
    holes = {0: [_hole(0, (RHW, PORT['y'][0]), (RHW, PORT['y'][1]), *PORT['z'], 5.0)],
             4: [_hole(4, (-RHW, CSLOT['y'][1]), (-RHW, CSLOT['y'][0]), *CSLOT['z'], 6.0)]}
    S.polytube(ch, 'rec', REC_POLY, REC_R, REC_Z[0], REC_Z[1], REC_WALL, PAINT, 'body', 'rec_in', g, face_holes=holes, density=.4,
               in_density=.12, end_bevel=1.5)
    S.zsolid(ch, 'wall.f', INNER_POLY, 2.0, FRONT_WALL[0], FRONT_WALL[1], STEEL, 'rec_in', g, b0=0.0, b1=0.0, density=.12)
    endp = S.ccw(S.offset(S.ccw(F(REC_POLY, REC_R, 1.0)), -.3))
    S.zplate(ch, 'endplate.r', endp, REC_Z[0] - 4.0, REC_Z[0] + .6, PAINT, 'body', g, b_rear=1.4, b_front=0.0, density=.5)
    S.zplate(ch, 'endplate.f', endp, REC_Z[1] - .6, REC_Z[1] + 3.0, PAINT, 'body', g, b_rear=0.0, b_front=1.2, density=.5)
    S.disc(ch, 'chamber', (0, BORE_Y, FRONT_WALL[0] - .05), (0, 0, -1), 8.0, STEEL, 'cavity', g, density=.12)
    # hammered patch panels on both flanks (the roundel is painted on them)
    (z0, z1), (y0, y1), t = PATCH['z'], PATCH['y'], PATCH['t']
    out = F([(z0, y0 + 6.0), (z0 + 8.0, y0), (z1 - 4.0, y0 + 2.0), (z1, y0 + 9.0), (z1 - 3.0, y1 - 3.0), (z1 - 12.0, y1), (z0 + 5.0, y1 - 1.0), (z0 - 1.0, y1 - 10.0)],
          [3.0, 4.0, 5.0, 4.0, 3.0, 4.0, 5.0, 3.0], 1.2)
    S.xplate(ch, 'patch.r', out, RHW - .2, RHW + t, PAINT, 'body', g, b_left=0.0, b_right=.9, density=1.0)
    S.xplate(ch, 'patch.l', out, -RHW - t, -RHW + .2, PAINT, 'body', g, b_left=.9, b_right=0.0, density=1.0)
    # the top cover: a stepped roof panel welded on top (car-body shoulder), the top roundel is painted on it
    S.zsolid(ch, 'cover', COVER['poly'], [0.0, 3.0, 3.0, 3.0, 3.0, 0.0], COVER['z'][0], COVER['z'][1], PAINT, 'body', g, b0=2.0, b1=2.5, density=.8)
    # the breech, seen through the ejection port ahead of the bolt face
    S.revolve(ch, 'breech', [(246.0, 9.0), (246.0, 21.0), (FRONT_WALL[0] + .5, 21.0)], (0, BORE_Y, 0), (0, 0, 1), STEEL, 'boltsteel', g, nseg=24, density=.6, ref=(1, 1, 0))
    S.disc(ch, 'breech.bore', (0, BORE_Y, 245.95), (0, 0, -1), 9.0, STEEL, 'cavity', g, density=.2)


# ============================================================================================ lower: trigger housing, well, guard, trigger
HOUSING = dict(z=(-46.0, 86.0), y=(-10.0, 12.5), hw=17.0)
WELL = dict(z=(84.0, 190.0), hw=(19.6, 25.5), y=(-26.0, 12.5))
LIP = dict(z=(80.0, 194.0), hw=28.0, y=(-31.0, -25.6))


def lower(ch):
    g = 'steel'
    (z0, z1), (y0, y1), hw = HOUSING['z'], HOUSING['y'], HOUSING['hw']
    out = F([(z0, y1), (z1, y1), (z1, y0), (z0 + 4.0, y0), (z0, y0 + 4.0)], [0, 0, 0, 4.0, 4.0])
    S.xplate(ch, 'housing', out, -hw, hw, STEEL, 'steel', g, b_left=1.4, b_right=1.4, density=.6)
    (w0, w1), (x0, x1), (wy0, wy1) = WELL['z'], WELL['hw'], WELL['y']
    wo = F([(w0, wy1), (w0, wy0 + 3.0), (w0 + 3.0, wy0), (w1 - 3.0, wy0), (w1, wy0 + 3.0), (w1, wy1)], [0, 2.0, 2.0, 2.0, 2.0, 0])
    S.xplate(ch, 'well.r', wo, x0, x1, STEEL, 'steel', g, b_left=0.0, b_right=1.0, density=.6)
    S.xplate(ch, 'well.l', wo, -x1, -x0, STEEL, 'steel', g, b_left=1.0, b_right=0.0, density=.6)
    ep = S.ccw(np.array([(-x0, wy0), (x0, wy0), (x0, wy1), (-x0, wy1)], float))
    S.zplate(ch, 'well.f', ep, D.MAG_Z[1] + .8, w1, STEEL, 'steel', g, b_rear=0.0, b_front=.8, density=.4)
    S.zplate(ch, 'well.b', ep, w0, D.MAG_Z[0] - .8, STEEL, 'steel', g, b_rear=.8, b_front=0.0, density=.3)
    (l0, l1), lhw, (ly0, ly1) = LIP['z'], LIP['hw'], LIP['y']
    outl = S.rrect_loop(2 * lhw, l1 - l0, 5.0, cx=0.0, cy=(l0 + l1) / 2)
    hole = S.rrect_loop(2 * x0, D.MAG_Z[1] - D.MAG_Z[0] + 4.0, 2.5, cx=0.0, cy=(D.MAG_Z[0] + D.MAG_Z[1]) / 2)
    S.yplate(ch, 'lip', outl[:, ::-1], ly0, ly1, STEEL, 'steel', g, b_bottom=1.8, b_top=.4, through=[dict(loop=hole[:, ::-1], b=1.0)], density=.7)
    guard = F([(26.0, y0 + 2.0), (84.0, y0 + 2.0), (84.0, -18.0), (76.0, -50.0), (68.0, -56.0), (38.0, -56.0), (26.0, -44.0)], [0, 0, 6.0, 8.0, 7.0, 10.0, 7.0])
    ghole = F([(34.0, y0 - 3.0), (76.0, y0 - 3.0), (68.0, -46.0), (42.0, -47.0), (34.0, -38.0)], [3.0, 6.0, 7.0, 8.0, 5.0])
    S.xplate(ch, 'guard', guard, -6.0, 6.0, STEEL, 'steel', g, b_left=1.8, b_right=1.8, through=[dict(loop=ghole, b=1.2)], density=.8)
    trig = F([(48.0, y0 + .5), (57.0, y0 + .5), (60.0, -19.0), (59.0, -33.0), (54.0, -40.0), (50.5, -38.0), (52.0, -24.0), (49.0, -14.0)],
             [1.0, 1.0, 5.0, 4.0, 2.0, 2.0, 4.0, 3.0])
    S.xplate(ch, 'trigger', trig, -3.8, 3.8, STEEL, 'steel', g, b_left=.9, b_right=.9, density=1.0)
    for k, zc in enumerate((-30.0, 40.0)):
        for sgn in (1, -1):
            S.revolve(ch, 'pin.%d%+d' % (k, sgn), [(0, 0), (0, 3.4), (.5, 3.4), (1.2, 2.4), (1.5, 0)], (sgn * (hw - .4), 2.0, zc), (sgn, 0, 0),
                      STEEL, 'steel', g, nseg=12, density=.4)


# ============================================================================================ barrel, shroud, bumper fore-end
SH_Z = (290.0, 578.0)
SH_POLY = [(26.0, 38.0), (26.0, 96.0), (20.0, 102.0), (-20.0, 102.0), (-26.0, 96.0), (-26.0, 38.0), (-20.0, 32.0), (20.0, 32.0)]   # r2: 54 -> 70 tall
SH_R = 3.5
BARREL_R = 24.5                                                                      # r2: visible barrel 33 -> 49 mm
BARREL_IN_R = 20.0
BRAKE_Z = (884.0, 1030.0)


def barrel(ch):
    g = 'steel'
    S.revolve(ch, 'barrel', [(276.0, 0.0), (276.0, 21.0), (292.0, 21.0), (322.0, 21.0), (326.0, BARREL_IN_R), (574.0, BARREL_IN_R), (580.0, BARREL_R + 2.5),
                             (594.0, BARREL_R + 2.5), (598.0, BARREL_R), (846.0, BARREL_R - .4), (850.0, BARREL_R - 2.5), (BRAKE_Z[0] + 1.0, BARREL_R - 2.5)],
              (0, BORE_Y, 0), (0, 0, 1), STEEL, 'barrel', g, nseg=32, density=.5, ref=(1, 1, 0))
    weld_ring(ch, 'weld.nut', (0, BORE_Y, 292.0 + 0.0), (0, 0, 1), 21.0, 1.6, nseg=32)
    weld_ring(ch, 'weld.collar', (0, BORE_Y, 596.5), (0, 0, 1), BARREL_R + .2, 1.8, nseg=40)


def shroud(ch):
    g = 'paint'
    S.polytube(ch, 'shroud', SH_POLY, SH_R, SH_Z[0], SH_Z[1], 2.5, PAINT, 'body', 'rec_in', g, density=.6, in_density=.08, end_bevel=1.3)


BUMP_SEC_W, BUMP_SEC_H = 42.0, 32.0
BUMP_Y = 16.0
BUMP_Z = (306.0, 512.0)
WEB_Z = (328.0, 402.0)


def bumper_path():
    """The bumper bar's centre line: straight under the shroud, its front end curling up into the shroud like a bumper's
    wrap-round corner."""
    z0, z1 = BUMP_Z; R = 30.0
    straight = np.stack([np.zeros(28), np.full(28, BUMP_Y), np.linspace(z0, z1, 28)], 1)
    a = np.linspace(0, np.pi / 2, 12)[1:]
    bend = np.stack([np.zeros_like(a), BUMP_Y + R * (1 - np.cos(a)), z1 + R * np.sin(a)], 1)
    up = np.array([[0.0, BUMP_Y + R + 6.0, z1 + R]])
    return np.vstack([straight, bend, up])


def bumper_sec(n=40):
    t = np.linspace(0, 1, n, endpoint=False)
    a, b = S.superellipse(t, BUMP_SEC_W / 2, BUMP_SEC_H / 2, 3.2)
    b = np.where(b > 0, b * .92, b)              # flatter top (it hangs under the shroud), fuller belly
    return np.stack([a, b], 1)


def bumper(ch):
    g = 'steel'; path = bumper_path(); sec = bumper_sec()
    ch.append(sweep3('bumper', path, sec, STEEL, 'chrome', g, density=1.0))
    z0 = BUMP_Z[0]
    loop = S.ccw(sec * .995)
    ch.append(kit.planar('bumper.cap', (0, BUMP_Y, z0), (0, 1, 0), (1, 0, 0), S.ccw(sec[:, ::-1] * .995), STEEL, 'chrome', g, density=.6))
    for k, zc in enumerate((322.0, 480.0)):
        S.xplate(ch, 'tab.%d' % k, F([(zc - 9.0, BUMP_Y + 13.0), (zc + 9.0, BUMP_Y + 13.0), (zc + 7.0, SH_POLY[7][1] + 2.5), (zc - 7.0, SH_POLY[7][1] + 2.5)],
                                     [0, 0, 1.0, 1.0]), -5.0, 5.0, STEEL, 'steel', g, b_left=.8, b_right=.8, density=.6)
    return loop


# ============================================================================================ muzzle brake (welded exhaust tip)
BR_POLY = [(41.0, -25.0), (41.0, 25.0), (29.0, 37.0), (-29.0, 37.0), (-41.0, 25.0), (-41.0, -25.0), (-29.0, -37.0), (29.0, -37.0)]   # r2: 82 x 74
PORTS_Z = (912.0, 954.0, 998.0)
TIP_R = 30.0


def brake(ch):
    g = 'steel'; z0, z1 = BRAKE_Z
    poly = [(x, y + BORE_Y) for x, y in BR_POLY]; cs = S._corners(S.ccw(poly), [4.5] * 8)
    holes = {}
    for face in (0, 4):
        A = cs[face][1]; B = cs[(face + 1) % 8][0]; L = np.linalg.norm(B - A)
        holes[face] = [dict(loop=S.slot_loop(38.0, (17.0, 23.0, 16.0)[k], L / 2, z, 0), depth=9.0, b=.8, floor_material='soot') for k, z in enumerate(PORTS_Z)]
    for face in (2,):
        A = cs[face][1]; B = cs[(face + 1) % 8][0]; L = np.linalg.norm(B - A)
        holes[face] = [dict(loop=S.slot_loop(22.0, 10.0, L / 2, z, 0), depth=8.0, b=.6, floor_material='soot') for z in (921.0, 983.0)]
    S.zsolid(ch, 'brake', poly, [4.5] * 8, z0, z1, STEEL, 'brake', g, b0=1.5, b1=1.0, face_holes=holes, density=1.1)
    # the cut exhaust tip: a rolled-edge tube welded to the brake's face
    t0 = z1 - 2.0
    S.revolve(ch, 'tip', [(t0, TIP_R - 2.0), (t0 + 2.0, TIP_R), (MUZZLE_Z - 4.0, TIP_R + .6), (MUZZLE_Z - 1.5, TIP_R + 2.0), (MUZZLE_Z, TIP_R + 1.0),
                         (MUZZLE_Z, TIP_R - 1.6), (MUZZLE_Z - 2.0, TIP_R - 2.6), (t0 + 6.0, TIP_R - 2.6)], (0, BORE_Y, 0), (0, 0, 1), STEEL, 'tip', g,
              nseg=32, density=1.0, ref=(1, 1, 0))
    S.disc(ch, 'tip.baffle', (0, BORE_Y, t0 + 6.0), (0, 0, 1), TIP_R - 2.6, STEEL, 'soot', g, r_in=9.5, density=.5)
    S.revolve(ch, 'bore', [(t0 + 6.0, 9.5), (MUZZLE_Z, 9.5)], (0, BORE_Y, 0), (0, 0, 1), STEEL, 'cavity', g, nseg=16, inward=True, density=.15)
    S.revolve(ch, 'bore.lip', [(MUZZLE_Z, 9.5), (MUZZLE_Z, 11.0)], (0, BORE_Y, 0), (0, 0, 1), STEEL, 'soot', g, nseg=16, density=.2)
    weld_ring(ch, 'weld.brake', (0, BORE_Y, z0 - .2), (0, 0, 1), BARREL_R - 2.3, 2.0, nseg=32)
    weld_ring(ch, 'weld.tip', (0, BORE_Y, t0 + 2.4), (0, 0, 1), TIP_R, 2.0, nseg=36)


# ============================================================================================ sights (tall ghost ring, hooded post)
def sights(ch):
    g = 'steel'
    rz = D.REAR_SIGHT[2]; sy = D.SIGHT_Y
    S.yplate(ch, 'rs.base', S.rrect_loop(40.0, 40.0, 4.0, cx=rz, cy=0.0), REC_TOP - .5, REC_TOP + 5.0, STEEL, 'steel', g, b_bottom=0.0, b_top=1.0, density=.6)
    ring_out = S.circle_loop(15.0, 0.0, sy, n=40); ring_in = S.circle_loop(9.5, 0.0, sy, n=32)
    S.zplate(ch, 'rs.ring', S.ccw(ring_out), rz - 3.0, rz + 3.0, STEEL, 'steel', g, b_rear=.8, b_front=.8, through=[dict(loop=ring_in, b=.6)], density=1.0)
    S.xplate(ch, 'rs.stem', F([(rz - 9.0, REC_TOP + 4.5), (rz + 9.0, REC_TOP + 4.5), (rz + 3.0, sy - 13.0), (rz - 3.0, sy - 13.0)], [0, 0, 1.5, 1.5]),
             -4.0, 4.0, STEEL, 'steel', g, b_left=.6, b_right=.6, density=.6)
    wing = F([(rz - 14.0, REC_TOP + 4.5), (rz + 12.0, REC_TOP + 4.5), (rz + 6.0, sy + 14.0), (rz - 6.0, sy + 16.0)], [0, 0, 3.0, 3.0])
    for sgn in (1, -1):
        xa, xb = sorted((sgn * 17.0, sgn * 21.0))
        S.xplate(ch, 'rs.wing%+d' % sgn, wing, xa, xb, STEEL, 'steel', g, b_left=.6, b_right=.6, density=.6)
    fz = D.FRONT_SIGHT[2]; fy0 = SH_POLY[2][1] - .5
    S.xplate(ch, 'fs.base', F([(fz - 16.0, fy0), (fz + 14.0, fy0), (fz + 9.0, fy0 + 22.0), (fz - 11.0, fy0 + 22.0)], [0, 0, 2.5, 2.5]), -11.0, 11.0,
             STEEL, 'steel', g, b_left=.8, b_right=.8, density=.6)
    fy0 = fy0 + 15.0
    S.xplate(ch, 'fs.post', F([(fz - 2.4, fy0 + 6.0), (fz + 2.4, fy0 + 6.0), (fz + 2.4, sy - .8), (fz + 1.2, sy), (fz - 1.2, sy), (fz - 2.4, sy - .8)],
                              [0, 0, .3, .3, .3, .3]), -1.8, 1.8, STEEL, 'steel', g, b_left=.3, b_right=.3, density=.8)
    hood = F([(fz - 7.0, fy0 + 6.0), (fz + 7.0, fy0 + 6.0), (fz + 7.0, sy + 3.0), (fz + 3.0, sy + 7.0), (fz - 3.0, sy + 7.0), (fz - 7.0, sy + 3.0)],
             [0, 0, 2.6, 2.2, 2.2, 2.6])
    for sgn in (1, -1):
        xa, xb = sorted((sgn * 7.0, sgn * 10.0))
        S.xplate(ch, 'fs.ear%+d' % sgn, hood, xa, xb, STEEL, 'steel', g, b_left=.5, b_right=.5, density=.6)


# ============================================================================================ pistol grip (steering-wheel rubber)
GRIP_Y = (6.0, -128.0)


def grip_back(y):
    y = np.asarray(y, float)
    return D.GLOVE[2] - 1.5 + .22 * (y - D.GLOVE[1]) - 1.8 * np.exp(-((y + 62) / 26) ** 2) + 1.74


def grip_front(y):
    y = np.asarray(y, float)
    sw = 2.4 * np.exp(-((y + 40.0) / 8.0) ** 2) + 2.4 * np.exp(-((y + 70.0) / 8.0) ** 2) + 2.0 * np.exp(-((y + 99.0) / 8.0) ** 2)
    return grip_back(y) + 41.0 + sw + 3.5 * smoothstep(-112.0, -128.0, y)


def grip_halfw(y):
    y = np.asarray(y, float); return 15.5 + 1.6 * np.exp(-((y + 64) / 28) ** 2) + 2.0 * smoothstep(-112.0, -128.0, y)


def _grip_sec(y, T, back, front, halfw, y_end):
    zb, zf = back(y), front(y); zc = (zb + zf) / 2; hd = (zf - zb) / 2
    e = np.clip((y - y_end) / 4.0, 0, 1); sh = 1 - .07 * (1 - np.sqrt(1 - (1 - e) ** 2))
    a, b = S.superellipse(T, halfw(y), hd, 2.6)
    return a * sh, zc + b * sh


def grip(ch):
    y0, y1 = GRIP_Y

    def sec(V, T):
        y = y0 + V * (y1 - y0); a, z = _grip_sec(y, T, grip_back, grip_front, grip_halfw, y1); return np.stack([a, y + 0 * a, z], -1)
    vs = np.r_[np.linspace(0, .95, 26), np.linspace(.95, 1.0, 5)[1:]]
    S.loft(ch, 'grip', sec, vs, SOFT, 'rubber', 'grip', nu=36, density=1.0, cap0=False, cap1=False)
    t = np.linspace(0, 1, 37)[:-1]; a, z = _grip_sec(y1, t, grip_back, grip_front, grip_halfw, y1)
    loop = S.ccw(np.stack([a, z], 1)); c = loop.mean(0); loop = (loop - c) * 1.06 + c
    S.plate(ch, 'gripcap', (0, y1, 0), (1, 0, 0), (0, 0, 1), loop, -1.0, 3.6, STEEL, 'steel', 'steel', b0=0.0, b1=1.3, cap0=False, density=.5)


# ============================================================================================ stock: box-beam comb, tow-hook loop, butt plate, tyre pad
BEAM_Z = (-318.0, REC_Z[0] - 3.5)
BEAM_POLY = [(20.0, 72.0), (20.0, 110.0), (15.0, 116.0), (-15.0, 116.0), (-20.0, 110.0), (-20.0, 72.0), (-15.0, 68.0), (15.0, 68.0)]
HOOK_R = 8.5
BUTT_Z = (-326.0, -318.0)
PAD_Z = (-358.0, -326.0)
PAD = dict(hw=27.0, y=(-92.0, 110.0))
HOOK_PTS = [(0, 22.0, -98.0), (0, 10.0, -140.0), (0, -20.0, -196.0), (0, -50.0, -248.0), (0, -66.0, -280.0), (0, -60.0, -300.0),
            (0, -30.0, -308.0), (0, 20.0, -308.0), (0, 50.0, -304.0), (0, 80.0, -296.0)]
SLING = dict(c=(-23.0, 62.0, -206.0), R=9.0, r=2.6)
ROSETTE = dict(c=(-16.0, 26.0, -206.0), R=30.0)


def stock(ch):
    g = 'frame'
    S.zsolid(ch, 'beam', BEAM_POLY, [3.0, 3.0, 4.0, 4.0, 3.0, 3.0, 4.0, 4.0], BEAM_Z[0], BEAM_Z[1], PAINT, 'body', 'paint', b0=0.0, b1=0.0, density=1.0)
    _rod(ch, 'hook', HOOK_PTS, HOOK_R, STEEL, 'forged', g, n=16, density=.7)
    bp = S.ccw(S.rrect_loop(2 * (PAD['hw'] - 4.0), PAD['y'][1] - PAD['y'][0] - 8.0, 10.0, cx=0.0, cy=(PAD['y'][0] + PAD['y'][1]) / 2))
    S.zplate(ch, 'buttplate', bp, BUTT_Z[0], BUTT_Z[1], STEEL, 'steel', g, b_rear=0.0, b_front=1.2, density=.5)
    pad = S.ccw(F([(PAD['hw'], PAD['y'][0] + 6.0), (PAD['hw'] + 1.0, PAD['y'][1] - 14.0), (PAD['hw'] - 6.0, PAD['y'][1]), (-PAD['hw'] + 6.0, PAD['y'][1]),
                   (-PAD['hw'] - 1.0, PAD['y'][1] - 14.0), (-PAD['hw'], PAD['y'][0] + 6.0), (-PAD['hw'] + 8.0, PAD['y'][0]), (PAD['hw'] - 8.0, PAD['y'][0])],
                  [6.0, 10.0, 10.0, 10.0, 10.0, 6.0, 8.0, 8.0], 1.5))
    S.zplate(ch, 'pad', pad, PAD_Z[0], PAD_Z[1], SOFT, 'tyre', 'soft', b_rear=3.0, b_front=1.5, density=1.0)
    weld_ring(ch, 'weld.hook', (0, HOOK_PTS[0][1], REC_Z[0] - 4.0), (0, 0, 1), HOOK_R + .4, 1.8, nseg=24)
    # sling loop on a welded tab under the beam's left edge; a prize rosette wired to it
    cx, cy, cz = SLING['c']
    S.xplate(ch, 'sling.tab', F([(cz - 10.0, 69.0), (cz + 10.0, 69.0), (cz + 6.0, cy + 2.0), (cz - 6.0, cy + 2.0)], [0, 0, 2.0, 2.0]), -23.5, -19.8,
             STEEL, 'steel', g, b_left=.5, b_right=.5, density=.6)
    S.revolve(ch, 'sling.loop', [(-SLING['r'], SLING['R']), (-SLING['r'] * .7, SLING['R'] + SLING['r'] * .7), (0, SLING['R'] + SLING['r']),
                                 (SLING['r'] * .7, SLING['R'] + SLING['r'] * .7), (SLING['r'], SLING['R']), (SLING['r'] * .7, SLING['R'] - SLING['r'] * .7),
                                 (0, SLING['R'] - SLING['r']), (-SLING['r'] * .7, SLING['R'] - SLING['r'] * .7), (-SLING['r'], SLING['R'])],
              (cx - 3.0, cy - 6.0, cz), (1, 0, 0), STEEL, 'steel', g, nseg=20, density=.5, crisp=0.0)
    rc = np.array(ROSETTE['c']); R = ROSETTE['R']
    prof = [(0.0, 0.0), (0.0, R - 1.0), (.8, R), (2.6, R - .6), (3.0, 15.5), (3.6, 14.2), (5.6, 11.0), (6.8, 5.0), (7.1, 0.0)]
    S.revolve(ch, 'rosette', prof, rc, (-1, 0, 0), SOFT, 'rosette', 'soft', nseg=48, density=1.6, ref=(0, 1, 0))
    for k, (ang, ln) in enumerate(((-14.0, 62.0), (11.0, 54.0))):
        a = np.radians(ang); d = np.array([np.sin(a), -np.cos(a)]); p = np.array([-np.cos(a), -np.sin(a)])
        top = np.array([rc[2], rc[1]]) + d * 18.0; bot = top + d * ln; w = 8.5
        tail = [top + p * w, top - p * w, bot - p * w, bot + d * -9.0, bot + p * w]
        S.xplate(ch, 'ribbon.%d' % k, F(tail, [1.0, 1.0, .6, .6, .6], .8), rc[0] + .6 + k * 1.3, rc[0] + 1.8 + k * 1.3, SOFT, 'ribbon', 'soft',
                 b_left=.3, b_right=.3, density=1.4)


# ============================================================================================ the magazine (dented box, welded strap, base plate)
MAG_Z = D.MAG_Z
MAG_HW = D.MAG_HW
MAG_C = (MAG_Z[0] + MAG_Z[1]) / 2
MAG_LEN = MAG_Z[1] - MAG_Z[0]
STRAP_Y = (-60.0, -47.0)


def magazine(ch):
    g = 'mag'
    box = S.rrect_loop(MAG_LEN, 2 * MAG_HW, 3.0, cx=MAG_C, cy=0.0, seg=1.0)
    S.yplate(ch, 'mag', box, D.MAG_BOT + 4.0, D.MAG_TOP, MAG, 'magbox', g, b_bottom=0.0, b_top=1.2, density=1.0)
    base = S.rrect_loop(MAG_LEN + 4.0, 2 * MAG_HW + 4.0, 4.0, cx=MAG_C, cy=0.0, seg=1.0)
    S.yplate(ch, 'magbase', base, D.MAG_BOT, D.MAG_BOT + 4.2, MAG, 'magsteel', g, b_bottom=1.2, b_top=.8, density=.9)
    strap = S.rrect_loop(MAG_LEN + 3.0, 2 * MAG_HW + 3.0, 4.0, cx=MAG_C, cy=0.0, seg=1.0)
    inner = S.rrect_loop(MAG_LEN - .4, 2 * MAG_HW - .4, 3.0, cx=MAG_C, cy=0.0, seg=1.0)
    S.yplate(ch, 'strap', strap, *STRAP_Y, MAG, 'magsteel', g, b_bottom=.6, b_top=.6, through=[dict(loop=inner, b=0.0)], density=1.0)


# ============================================================================================ the bolt and the gear-knob charging handle (Bolt slot)
def bolt(ch):
    g = 'action'; cz, cy = D.CHARGING[2], D.CHARGING[1]
    S.zsolid(ch, 'bolt', [(17.0, 76.0), (17.0, 108.0), (-17.0, 108.0), (-17.0, 76.0)], [3.0] * 4, 100.0, 232.0, BOLT, 'boltsteel', g, b0=1.2, b1=1.2,
             density=.5, face_holes={0: [dict(loop=S.rrect_loop(5.0, 90.0, 2.0, cx=16.0, cy=166.0), depth=1.5, b=.4)]})       # carrier, milled rail groove
    S.revolve(ch, 'bhead', [(118.0, 0.0), (118.0, 15.0), (234.0, 15.0), (236.0, 14.0), (238.0, 12.0)], (0, BORE_Y, 0), (0, 0, 1), BOLT, 'boltsteel', g,
              nseg=28, density=.8, ref=(1, 1, 0))                                                           # the round bolt body under the carrier
    S.disc(ch, 'bhead.face', (0, BORE_Y, 238.0), (0, 0, 1), 12.0, BOLT, 'boltface', g, density=1.0)
    S.zsolid(ch, 'bhead.claw', [(15.5, 56.0), (19.0, 56.0), (19.0, 66.0), (15.5, 66.0)], [.8] * 4, 214.0, 240.0, BOLT, 'boltsteel', g, b0=.4, b1=.6, density=.6)   # extractor
    x_face = -17.0; s_out = -D.CHARGING[0] - 12.0                       # stem from the bolt's left face out to under the ball
    S.revolve(ch, 'stem', [(-x_face - 1.0, 5.0), (s_out + 2.0, 5.0)], (0.0, cy, cz), (-1, 0, 0), BOLT, 'shift', g, nseg=14, density=.5)
    S.revolve(ch, 'kp.collar', [(s_out - 8.0, 5.0), (s_out - 7.6, 7.6), (s_out - 1.0, 7.6), (s_out, 6.0), (s_out + .5, 5.0)], (0.0, cy, cz), (-1, 0, 0), BOLT,
              'shift', g, nseg=16, density=.6)
    R = 13.5; c = (D.CHARGING[0], cy, cz)
    t = np.linspace(-np.pi / 2, np.pi / 2, 15)
    prof = [(R * np.sin(a), R * np.cos(a)) for a in t]
    S.revolve(ch, 'kp.ball', prof, c, (-1, 0, 0), BOLT, 'knob', g, nseg=28, density=1.2, crisp=0.0)


# ============================================================================================ texel budget and build
def _n(*prefixes): return lambda c: c.name.startswith(prefixes)


DENSITY = [
    (_n('rec.in', 'wall', 'chamber', 'bolt.c', 'bore', 'shroud.in', 'endplate.f.c0', 'endplate.r.c1'), .1),
    (_n('rec.f0', 'rec.f4'), 1.3), (_n('rec.f2'), 1.0), (_n('rec.f6'), .3), (_n('rec'), .7),
    (_n('patch.r.c0', 'patch.l.c1'), 1.6), (_n('patch'), .8),
    (_n('endplate'), .5),
    (_n('shroud.f0', 'shroud.f4', 'shroud.f2'), 1.1), (_n('shroud.f6'), .5), (_n('shroud'), .7),
    (_n('housing'), 1.0), (_n('well'), .9),   # r3: was .6/.7 (soft at close range) (_n('lip'), .7), (_n('guard', 'trigger'), .7), (_n('pin'), .3),
    (_n('barrel'), .5), (_n('weld'), .5),
    (_n('bumper'), 1.4), (_n('tab'), .5),
    (_n('brake.f', 'brake.r'), 1.3), (_n('brake'), 1.0), (_n('tip.baffle'), .5), (_n('tip'), 1.2),
    (_n('rs.', 'fs.'), .7),
    (_n('gripcap'), .5), (_n('grip'), 1.3),
    (_n('beam.f0', 'beam.f4', 'beam.f2'), 1.0), (_n('beam'), .6),
    (_n('hook'), .8), (_n('buttplate'), .4),
    (_n('pad.c0'), 1.2), (_n('pad.c1'), .1), (_n('pad'), 1.0),
    (_n('sling'), .5), (_n('rosette'), 1.8), (_n('ribbon'), 1.4),
    (_n('mag.c0'), .3), (_n('mag.c1'), .1), (_n('mag'), 1.2), (_n('magbase'), .6), (_n('strap'), .9),
    (_n('stem', 'kp.collar'), .6), (_n('kp.ball'), 1.2), (_n('bolt.f0'), 1.2), (_n('bhead'), 1.0), (_n('breech'), .8), (_n('bolt'), .5), (_n('cover'), .9),
]


def build():
    ch = []
    receiver(ch); lower(ch); barrel(ch); shroud(ch); bumper(ch); brake(ch); sights(ch); grip(ch); stock(ch); magazine(ch); bolt(ch)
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

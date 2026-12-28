"""M1014 UNDERTOW: an original semi-automatic combat shotgun for Warp Speed, built as clean separate solids
(millimetres, model space). Design: ~/ashfall/campaign/speed/weapons/m1014/DESIGN.md. Datums: m1014_datums.py.

Slots (the game's m1014.json parts Body.0..Body.6 and m1014-bolt.json Bolt.0):
  metal (m1014#0)       receiver with port, handle slots and loading port, rail, trigger housing, guard, trigger, pins,
                        loading mouth, barrel, choke, magazine tube and cap, tentacle band, front sight, lifter and shell
  wood  (m1014#1)       buttstock, pad, spacer, pistol grip and cap, fore-end
  m1014#2..#6           empty (hide the source parts)
  bolt  (m1014-bolt#0)  carrier, bolt head, extractor, stem and knob; authored in model space (ART_OFFSET (60, 45, 100));
                        moves back by BoltTravel (0..100) and the shot kick (0..38); mirrored about x 60 -> -60 for left hands
"""
import numpy as np
from fine import kit
from . import shapes as S
from . import m1014_datums as D
from .mk18_model import sweep3
from .mp9_model import comb_loop

METAL, WOOD, BOLT = 'm1014#0', 'm1014#1', 'm1014-bolt#0'
ART_OFFSET = {'m1014': (0, 0, 0), 'm1014-bolt': D.HANDLE}
EMPTY_SLOTS = ['m1014#%d' % i for i in range(2, 7)]
GROUPS = ('metal', 'wood', 'bolt')

BORE_Y = D.BORE_Y
MUZZLE_Z = D.MUZZLE[2]
TUBE_Y = 47.0


def F(pts, r, seg=1.5):
    return S.fillet_loop(np.asarray(pts, float), r, seg)


def _u(v): v = np.asarray(v, float); return v / np.linalg.norm(v)


def smoothstep(a, b, x):
    t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


# ============================================================================================ receiver
REC_Z = (-72.0, 236.0)
RHW = 22.0
REC_POLY = [(22.0, 31.0), (22.0, 89.0), (14.0, 96.0), (-14.0, 96.0), (-22.0, 89.0), (-22.0, 31.0), (-18.0, 27.0), (18.0, 27.0)]
REC_R = 5.0
REC_WALL = 4.0
REC_TOP, REC_BOT = 96.0, 27.0
SLOT = dict(z=(-12.0, 112.0), y=(38.0, 52.0))       # handle slot, both flanks
PORT = dict(z=(122.0, 200.0), y=(60.0, 84.0))       # ejection port, right flank
LPORT = dict(z=(134.0, 206.0), x=(-14.0, 14.0))     # loading port, bottom
BREECH_Z = 204.0
BOLT_FACE_Z = 203.0
RAIL_Z = (40.0, 228.0)
RAIL_TOP = 99.2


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
    """A rounded-rect hole on polytube face `face` spanning model (x, y) xy0..xy1 along the face and z0..z1."""
    A, e, L = face_frames()[face]
    s0, s1 = sorted([(np.asarray(xy0) - A) @ e, (np.asarray(xy1) - A) @ e])
    assert s0 > .6 and s1 < L - .6, ('hole off face', face, s0, s1, L)
    return S.rrect_loop(s1 - s0, z1 - z0, r, cx=(s0 + s1) / 2, cy=(z0 + z1) / 2)


def receiver(ch):
    """Hollow slab-sided box: flat flanks (the engraving panels), handle slots in both flanks, the ejection port in the
    right one and the loading port in the bottom."""
    g = 'metal'; (sz0, sz1), (sy0, sy1) = SLOT['z'], SLOT['y']
    holes = {0: [_hole(0, (RHW, sy0), (RHW, sy1), sz0, sz1, 5.5), _hole(0, (RHW, PORT['y'][0]), (RHW, PORT['y'][1]), *PORT['z'], 5.0)],
             4: [_hole(4, (-RHW, sy0), (-RHW, sy1), sz0, sz1, 5.5)],
             6: [_hole(6, (LPORT['x'][0], REC_BOT), (LPORT['x'][1], REC_BOT), *LPORT['z'], 5.0)]}
    S.polytube(ch, 'rec', REC_POLY, REC_R, REC_Z[0], REC_Z[1], REC_WALL, METAL, 'rec', 'rec_in', g, face_holes=holes, density=1.0,
               in_density=.2, end_bevel=1.5)
    S.xplate(ch, 'rail', comb_loop(RAIL_Z[0], RAIL_Z[1], REC_TOP - 2.5, RAIL_TOP), -10.5, 10.5, METAL, 'rail', g, b_left=.7, b_right=.7,
             kind='chamfer', density=.8)
    # breech face of the barrel inside the receiver, with the chamber mouth
    S.disc(ch, 'breech', (0, BORE_Y, BREECH_Z), (0, 0, -1), 13.0, METAL, 'steel_dark', g, r_in=9.6, density=.3)
    S.disc(ch, 'chamber.mouth', (0, BORE_Y, BREECH_Z + 3.0), (0, 0, -1), 9.7, METAL, 'cavity', g, density=.2)
    # the lifter and the next shell on it (seen through the port with the bolt back)
    S.yplate(ch, 'lifter', S.rrect_loop(80.0, 24.0, 3.0, cx=158.0, cy=0.0), 47.0, 50.0, METAL, 'steel_dark', g, b_bottom=.5, b_top=.8, density=.3)
    S.revolve(ch, 'shell.hull', [(120.0, 0), (120.0, 9.8), (121.0, 10.6), (182.0, 10.6), (183.5, 9.0), (183.5, 0)], (0, 61.0, 0), (0, 0, 1), METAL, 'hull', g, nseg=20,
              density=.5)
    S.revolve(ch, 'shell.head', [(118.0, 0), (118.0, 10.4), (118.8, 11.4), (120.5, 11.4), (121.2, 10.8), (134.0, 10.8), (134.0, 10.6)], (0, 61.0, 0), (0, 0, 1),
              METAL, 'brass', g, nseg=20, density=.6)


PLATE_X = (RHW - .4, RHW + 1.2)
PLATE_R = [(-62.0, 35.0), (-17.0, 35.0), (-17.0, 55.5), (116.0, 55.5), (116.0, 86.0), (-62.0, 86.0)]
PLATE_R2 = [(122.0, 35.0), (226.0, 35.0), (226.0, 86.0), (206.0, 86.0), (206.0, 57.0), (122.0, 57.0)]     # under and ahead of the port
PLATE_R2_RADII = [4.0, 6.0, 6.0, 4.0, 3.0, 4.0]
PLATE_L = [(-62.0, 35.0), (-17.0, 35.0), (-17.0, 55.5), (118.0, 55.5), (118.0, 35.0), (226.0, 35.0), (226.0, 86.0), (-62.0, 86.0)]


def side_plates(ch):
    """Raised steel side plates on both flanks (the engraved panels), clear of the handle slots and the port."""
    g = 'metal'
    S.xplate(ch, 'plate.r', F(PLATE_R, [6.0, 4.0, 3.0, 4.0, 12.0, 6.0]), PLATE_X[0], PLATE_X[1], METAL, 'plate', g, b_left=0.0, b_right=.7, density=1.0)
    S.xplate(ch, 'plate.r2', F(PLATE_R2, PLATE_R2_RADII), PLATE_X[0], PLATE_X[1], METAL, 'plate', g, b_left=0.0, b_right=.7, density=1.0)
    S.xplate(ch, 'plate.l', F(PLATE_L, [6.0, 4.0, 3.0, 4.0, 3.0, 4.0, 12.0, 6.0]), -PLATE_X[1], -PLATE_X[0], METAL, 'plate', g, b_left=.7, b_right=0.0, density=1.0)


def nose(ch):
    """Steel collar at the receiver front round the barrel and the tube."""
    g = 'metal'; ra, rb = 15.0, 17.0
    sec = [(ra, BORE_Y), (ra * .7071, BORE_Y + ra * .7071), (0, BORE_Y + ra), (-ra * .7071, BORE_Y + ra * .7071), (-ra, BORE_Y), (-rb, TUBE_Y),
           (-rb * .7071, TUBE_Y - rb * .7071), (0, TUBE_Y - rb), (rb * .7071, TUBE_Y - rb * .7071), (rb, TUBE_Y)]
    S.zsolid(ch, 'nose', sec, [4.0, 7.0, 7.0, 7.0, 4.0, 4.0, 7.0, 7.0, 7.0, 4.0], REC_Z[1] - 1.0, REC_Z[1] + 13.0, METAL, 'steel_dark', g, b0=0.0, b1=2.0, density=.8)


def loading_mouth(ch):
    """A flared steel mouth under the loading port: the shell pack is pushed up into it."""
    g = 'metal'; z0, z1 = LPORT['z']
    out = S.rrect_loop(z1 - z0 + 20.0, 2 * RHW - 2.0, 7.0, cx=(z0 + z1) / 2, cy=0.0)
    hole = S.rrect_loop(z1 - z0, LPORT['x'][1] - LPORT['x'][0], 5.0, cx=(z0 + z1) / 2, cy=0.0)
    S.yplate(ch, 'mouth', out, 15.0, REC_BOT + .5, METAL, 'steel_dark', g, b_bottom=2.4, b_top=0.0, through=[dict(loop=hole, b=4.5)], density=.8, cap1=False)


HOUSING = dict(z=(-72.0, 80.0), y=(16.0, REC_BOT + .5), hw=16.0)


def trigger_group(ch):
    """Trigger housing under the receiver, steel guard loop, a curved trigger and two domed cross pins."""
    g = 'metal'; (z0, z1), (y0, y1), hw = HOUSING['z'], HOUSING['y'], HOUSING['hw']
    out = F([(z0, y1), (z1, y1), (z1, y0 + 4.0), (z1 - 6.0, y0), (z0 + 30.0, y0), (z0 + 8.0, y0 + 3.0), (z0, y0 + 7.0)], [0, 0, 4.0, 4.0, 10.0, 6.0, 3.0])
    S.xplate(ch, 'housing', out, -hw, hw, METAL, 'rec', g, b_left=1.6, b_right=1.6, density=1.0)
    guard = F([(-6.0, y0 + 6.0), (74.0, y0 + 6.0), (74.0, 10.0), (64.0, -6.0), (8.0, -8.5), (-6.0, 2.0)], [0, 0, 6.0, 9.0, 12.0, 6.0])
    hole = F([(2.0, y0 + .5), (64.0, y0 + .5), (58.0, -.5), (12.0, -2.5), (3.0, 4.0)], [3.0, 6.0, 7.0, 9.0, 4.0])
    S.xplate(ch, 'guard', guard, -6.0, 6.0, METAL, 'bronze', g, b_left=1.8, b_right=1.8, through=[dict(loop=hole, b=1.4)], density=1.0)
    trig = F([(13.0, y0 + .5), (21.0, y0 + .5), (23.5, 8.0), (22.5, 0.0), (19.5, -3.5), (16.5, -2.0), (17.5, 6.0), (15.0, 12.0)],
             [1.0, 1.0, 5.0, 4.0, 2.0, 2.0, 4.0, 3.0])
    S.xplate(ch, 'trigger', trig, -3.2, 3.2, METAL, 'bronze', g, b_left=.8, b_right=.8, density=1.4)
    for k, (zc, yc) in enumerate(((-48.0, 21.5), (58.0, 21.5))):
        for sgn in (1, -1):
            S.revolve(ch, 'pin.%d%+d' % (k, sgn), [(0, 0), (0, 3.8), (.6, 3.8), (1.4, 3.0), (1.9, 1.2), (2.0, 0)], (sgn * (hw - .4), yc, zc), (sgn, 0, 0),
                      METAL, 'steel', g, nseg=16)
    # receiver cross pins over the handle slot (domed heads on both flanks)
    for k, (zc, yc) in enumerate(((-50.0, 70.0), (216.0, 47.0))):
        for sgn in (1, -1):
            S.revolve(ch, 'rpin.%d%+d' % (k, sgn), [(0, 0), (0, 4.4), (.7, 4.4), (1.6, 3.4), (2.1, 1.4), (2.2, 0)], (sgn * (PLATE_X[1] - .4), yc, zc), (sgn, 0, 0),
                      METAL, 'steel', g, nseg=16)


# ============================================================================================ barrel, tube, choke, sight
BARREL_R = 12.0
CHOKE_Z = (738.0, MUZZLE_Z)
TUBE_R = 14.0
TUBE_Z = (REC_Z[1] - 2.0, 688.0)
CAP_Z = (688.0, 726.0)


def barrel(ch):
    g = 'metal'
    S.revolve(ch, 'barrel', [(BREECH_Z, 10.4), (BREECH_Z, 14.0), (248.0, 14.0), (252.0, 13.0), (258.0, BARREL_R + .4), (CHOKE_Z[0], BARREL_R)],
              (0, BORE_Y, 0), (0, 0, 1), METAL, 'barrel', g, nseg=32)
    # ported octagonal choke
    z0, z1 = CHOKE_Z; R = 14.2
    ang = np.radians(22.5 + 45 * np.arange(8)); poly = np.stack([R * np.cos(ang), BORE_Y + R * np.sin(ang)], 1)
    L = 2 * R * np.sin(np.radians(22.5)); r = 2.0; t = r * np.tan(np.radians(22.5)); flat = L - 2 * t
    ports = [dict(loop=S.rrect_loop(flat - 3.4, 7.0, 2.4, cx=flat / 2, cy=zc), depth=8.0, b=.5, floor_material='cavity') for zc in (747.0, 759.0)]
    S.zsolid(ch, 'choke', poly, r, z0, z1, METAL, 'steel_dark', g, face_holes={k: ports for k in (0, 1, 2, 7)}, b0=1.2, b1=1.4, density=1.0)
    S.disc(ch, 'choke.bore', (0, BORE_Y, z1 + .05), (0, 0, 1), 9.2, METAL, 'cavity', g, density=.3)
    # magazine tube and its cap with a sling loop
    S.revolve(ch, 'tube', [(TUBE_Z[0], TUBE_R), (TUBE_Z[1], TUBE_R)], (0, TUBE_Y, 0), (0, 0, 1), METAL, 'tube', g, nseg=32)
    c0, c1 = CAP_Z
    S.revolve(ch, 'cap', [(c0, TUBE_R - .5), (c0, TUBE_R + 1.6), (c0 + 1.2, TUBE_R + 2.6), (c0 + 24.0, TUBE_R + 2.6), (c0 + 25.0, TUBE_R + 1.4),
                          (c0 + 27.0, TUBE_R + 1.4), (c0 + 28.0, TUBE_R + 2.2), (c1 - 4.0, TUBE_R + 2.2), (c1 - .6, TUBE_R - 2.0), (c1, 6.0), (c1, 0)],
              (0, TUBE_Y, 0), (0, 0, 1), METAL, 'bronze', g, nseg=36)
    # sling loop hanging from the cap: a ring round the x axis
    rc, R0 = 2.2, 8.0; th = np.linspace(0, 2 * np.pi, 13)
    prof = np.stack([rc * np.cos(th), R0 + rc * np.sin(th)], 1)
    S.revolve(ch, 'sling', prof, (0, TUBE_Y - TUBE_R - 11.0, c0 + 12.0), (1, 0, 0), METAL, 'steel_dark', g, nseg=24, crisp=0.0)
    S.xplate(ch, 'sling.lug', F([(c0 + 5.0, TUBE_Y - 10.0), (c0 + 19.0, TUBE_Y - 10.0), (c0 + 17.0, TUBE_Y - TUBE_R - 6.0), (c0 + 7.0, TUBE_Y - TUBE_R - 6.0)], 1.5),
             -3.0, 3.0, METAL, 'bronze', g, b_left=.8, b_right=.8, density=.8)
    # front sight: a ramp and a blade
    ramp = F([(708.0, BORE_Y + 8.0), (736.0, BORE_Y + 8.0), (736.0, BORE_Y + 17.0), (728.0, BORE_Y + 18.0), (716.0, BORE_Y + 13.5)], [0, 0, 1.5, 3.0, 4.0])
    S.xplate(ch, 'ramp', ramp, -4.5, 4.5, METAL, 'steel_dark', g, b_left=1.0, b_right=1.0, density=.9)
    blade = F([(724.0, BORE_Y + 16.0), (733.0, BORE_Y + 16.0), (733.0, BORE_Y + 24.0), (729.0, BORE_Y + 25.0)], [0, 0, .8, 1.5])
    S.xplate(ch, 'blade', blade, -1.6, 1.6, METAL, 'steel', g, b_left=.4, b_right=.4, density=1.0)


# ============================================================================================ tentacle band
BAND_Z = (548.0, 566.0)


def _stadium(ra, rb, n=400):
    """Closed (x, y) polyline round barrel (radius ra at BORE_Y) and tube (radius rb at TUBE_Y), counter-clockwise from
    under the tube; with its outward normals and cumulative arc length."""
    a1 = np.linspace(-np.pi / 2, 0, n // 4, endpoint=False); pts = [np.stack([rb * np.cos(a1), TUBE_Y + rb * np.sin(a1)], 1)]
    pts.append(np.stack([np.linspace(rb, ra, n // 8, endpoint=False), np.linspace(TUBE_Y, BORE_Y, n // 8, endpoint=False)], 1))
    a2 = np.linspace(0, np.pi, n // 4, endpoint=False); pts.append(np.stack([ra * np.cos(a2), BORE_Y + ra * np.sin(a2)], 1))
    pts.append(np.stack([np.linspace(-ra, -rb, n // 8, endpoint=False), np.linspace(BORE_Y, TUBE_Y, n // 8, endpoint=False)], 1))
    a3 = np.linspace(np.pi, 1.5 * np.pi, n // 4, endpoint=False); pts.append(np.stack([rb * np.cos(a3), TUBE_Y + rb * np.sin(a3)], 1))
    P = np.vstack(pts); P = np.vstack([P, P[:1]]); d = np.gradient(P, axis=0); nrm = np.stack([d[:, 1], -d[:, 0]], 1)
    nrm /= np.linalg.norm(nrm, axis=1, keepdims=True); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    return P, nrm, s


TENT_Z = (564.0, 676.0)
TENT_TURNS = 2.5


def tentacle_path():
    """Centre line and radius of the tentacle: wound round barrel and tube from the band, then a curl off the barrel top."""
    P, nrm, s = _stadium(BARREL_R, TUBE_R); L = s[-1]
    n = 120; u = np.linspace(0, 1, n); rad = 1.9 + 5.4 * (1 - u) ** .85
    q = np.mod(u * TENT_TURNS * L, L); xy = np.stack([np.interp(q, s, P[:, 0]), np.interp(q, s, P[:, 1])], 1)
    nn = np.stack([np.interp(q, s, nrm[:, 0]), np.interp(q, s, nrm[:, 1])], 1); nn /= np.linalg.norm(nn, axis=1, keepdims=True)
    xy = xy + nn * (rad * .8)[:, None]; zz = TENT_Z[0] + (TENT_Z[1] - TENT_Z[0]) * u
    path = np.stack([xy[:, 0], xy[:, 1], zz], 1)
    m = 34; c = np.linspace(0, 1, m)[1:]; a = 1.8 * np.pi * c; R = 9.0 * (1 - .62 * c); tip = path[-1]; ctr = tip + np.array([0, 9.0, 0])
    curl = np.stack([tip[0] + 0 * c, ctr[1] - R * np.cos(a), tip[2] + 2.0 * c + R * np.sin(a)], 1)
    return np.vstack([path, curl]), np.r_[rad, rad[-1] * (1 - .45 * c)]


def tentacle(ch):
    """A cast bronze band clamping barrel and tube, with a tentacle growing out of it that winds forward round both
    and curls off the barrel top in a tight scroll."""
    g = 'metal'; z0, z1 = BAND_Z
    ra, rb = BARREL_R + 3.0, TUBE_R + 3.0
    band = [(ra, BORE_Y), (ra * .7071, BORE_Y + ra * .7071), (0, BORE_Y + ra), (-ra * .7071, BORE_Y + ra * .7071), (-ra, BORE_Y), (-rb, TUBE_Y),
            (-rb * .7071, TUBE_Y - rb * .7071), (0, TUBE_Y - rb), (rb * .7071, TUBE_Y - rb * .7071), (rb, TUBE_Y)]
    S.zsolid(ch, 'band', band, [4.0, 6.0, 6.0, 6.0, 4.0, 4.0, 6.0, 6.0, 6.0, 4.0], z0, z1, METAL, 'bronze', g, b0=1.6, b1=1.6, density=1.0)
    path, rads = tentacle_path()
    T = np.gradient(path, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True)
    n0 = np.cross(T[0], (0, 0, 1.0)); n0 = n0 / np.linalg.norm(n0) if np.linalg.norm(n0) > 1e-6 else np.array([1.0, 0, 0]); N = [n0]
    for i in range(1, len(path)):
        v = N[-1] - T[i] * (N[-1] @ T[i]); N.append(v / np.linalg.norm(v))
    N = np.array(N); B = np.cross(T, N); kk = np.arange(len(path), dtype=float)

    def section(V, Tt):
        i = V * (len(path) - 1)
        c = np.stack([np.interp(i, kk, path[:, j]) for j in range(3)], -1)
        nn = np.stack([np.interp(i, kk, N[:, j]) for j in range(3)], -1); bb = np.stack([np.interp(i, kk, B[:, j]) for j in range(3)], -1)
        r = np.interp(i, kk, rads); th = 2 * np.pi * Tt
        return c + (r * np.cos(th))[..., None] * nn + (r * np.sin(th))[..., None] * bb
    S.loft(ch, 'tentacle', section, np.linspace(0, 1, len(path)), METAL, 'bronze', g, nu=16, density=1.0, cap0=False, cap1=True)


# ============================================================================================ furniture (m1014#1)
STOCK_HW = 21.0
STOCK_B = 7.0
BUTT_Z = -428.0
STOCK_FRONT = -66.0
COMB_Y = 86.0
STOCK_OUTLINE = [
    (STOCK_FRONT, 93.0), (-140.0, 89.0), (-300.0, 86.0), (BUTT_Z + 8.0, 84.0), (BUTT_Z, 80.0),
    (BUTT_Z, -94.0), (BUTT_Z + 12.0, -100.0), (-330.0, -72.0), (-230.0, -36.0), (-150.0, -8.0), (-110.0, -2.0), (-48.0, -6.0),
    (-48.0, 14.0), (STOCK_FRONT, 20.0)]
STOCK_R = [9.0, 60.0, 80.0, 9.0, 9.0,
           9.0, 10.0, 80.0, 80.0, 50.0, 40.0, 9.0,
           9.0, 9.0]


def stock_outline():
    return F(STOCK_OUTLINE, STOCK_R, 2.0)


def stock(ch):
    g = 'wood'
    S.xplate(ch, 'stock', stock_outline(), -STOCK_HW, STOCK_HW, WOOD, 'wood', g, b_left=STOCK_B, b_right=STOCK_B, ns=4, density=1.0, max_len=220)
    pad = F([(BUTT_Z + 1.0, -93.5), (BUTT_Z + 1.0, 79.5), (BUTT_Z - 15.0, 81.0), (BUTT_Z - 17.0, -96.0)], [0, 0, 6.0, 6.0])
    S.xplate(ch, 'buttpad', pad, -STOCK_HW - .6, STOCK_HW + .6, WOOD, 'rubber', g, b_left=5.0, b_right=5.0, ns=3, density=.6)
    sp = F([(BUTT_Z + 2.5, -94.0), (BUTT_Z + 2.5, 79.5), (BUTT_Z - 1.5, 79.8), (BUTT_Z - 1.5, -94.3)], 1.2)
    S.xplate(ch, 'spacer', sp, -STOCK_HW + 1.0, STOCK_HW - 1.0, WOOD, 'spacer', g, b_left=.6, b_right=.6, density=.5)
    # sling stud under the toe line
    S.revolve(ch, 'stud.r', [(0, 0), (0, 5.0), (2.5, 5.0), (3.0, 3.6), (8.0, 3.6), (9.0, 4.8), (12.0, 4.8), (12.5, 0)], (0, -84.0, -370.0), _u((0, -1, -.42)),
              WOOD, 'steel_dark', 'wood', nseg=14)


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
    vs = np.r_[np.linspace(0, .95, 24), np.linspace(.95, 1.0, 5)[1:]]
    S.loft(ch, 'grip', sec, vs, WOOD, 'wood', 'wood', nu=44, density=1.0, cap0=False, cap1=False)
    t = np.linspace(0, 1, 61)[:-1]; a, z = _grip_sec(y1, t)
    loop = S.ccw(np.stack([a, z], 1)); c = loop.mean(0); loop = (loop - c) * 1.05 + c
    S.plate(ch, 'gripcap', (0, y1, 0), (1, 0, 0), (0, 0, 1), loop, -1.0, 4.5, WOOD, 'bronze', 'wood', b0=0.0, b1=1.6, cap0=False, density=.8)


FORE_Z = (244.0, 486.0)
FORE_Y = (6.0, 72.0)
FORE_HW = 25.0


def fore_hw(z):
    z = np.asarray(z, float); return FORE_HW - 2.0 * smoothstep(FORE_Z[0] + 40, FORE_Z[0], z) - 3.5 * smoothstep(FORE_Z[1] - 50, FORE_Z[1], z)


def fore_bot(z):
    z = np.asarray(z, float)
    return FORE_Y[0] + 14.0 * smoothstep(FORE_Z[0] + 34, FORE_Z[0], z) + 20.0 * smoothstep(FORE_Z[1] - 70, FORE_Z[1], z) ** 1.4 \
        - 3.0 * np.exp(-((z - 300) / 40) ** 2) - 3.0 * np.exp(-((z - 420) / 40) ** 2)


def fore(ch):
    """Deep fore-end round the tube: belly dips under the fingers, rounded nose that rises to the tube."""
    z0, z1 = FORE_Z; top = FORE_Y[1]

    def sec(V, T):
        z = z0 + V * (z1 - z0); bot = fore_bot(z); yc = (top + bot) / 2; hh = (top - bot) / 2
        a, b = S.superellipse(T, fore_hw(z), hh, 3.0)
        e = np.clip(np.minimum((z - z0) / 3.0, (z1 - z) / 3.0), 0, 1); sh = 1 - .1 * (1 - np.sqrt(1 - (1 - e) ** 2))
        return np.stack([a * sh, yc + b * (sh * .5 + .5), z + 0 * a], -1)
    vs = np.r_[np.linspace(0, .04, 5), np.linspace(.04, .96, 26)[1:-1], np.linspace(.96, 1, 5)]
    S.loft(ch, 'fore', sec, vs, WOOD, 'wood', 'wood', nu=52, density=1.0, cap0=True, cap1=True)


# ============================================================================================ bolt group (m1014-bolt#0, model space at rest)
CARRIER = dict(x=12.0, y=(36.0, 90.0), z=(52.0, 190.0))
KNOB_X = (47.0, 73.0)


def bolt_group(ch):
    g = 'bolt'; hx, hy, hz = D.HANDLE; (y0, y1), (z0, z1), cw = CARRIER['y'], CARRIER['z'], CARRIER['x']
    sec = [(cw, y0), (cw, y1), (-cw, y1), (-cw, y0)]
    S.zsolid(ch, 'carrier', sec, [3.0, 3.0, 3.0, 3.0], z0, z1, BOLT, 'boltsteel', g, b0=1.5, b1=1.5, density=.7,
             face_holes={0: [dict(loop=S.rrect_loop(6.0, 40.0, 2.0, cx=(y1 - y0) - 14.0, cy=150.0), depth=1.6, b=.4)]})
    S.revolve(ch, 'bolthead', [(z1 - 1.0, 9.5), (BOLT_FACE_Z - 1.0, 9.5), (BOLT_FACE_Z, 8.5), (BOLT_FACE_Z, 0)], (0, BORE_Y, 0), (0, 0, 1), BOLT, 'boltsteel', g,
              nseg=24)
    S.xplate(ch, 'extractor', F([(BOLT_FACE_Z - 22.0, BORE_Y - 2.5), (BOLT_FACE_Z + .3, BORE_Y - 2.5), (BOLT_FACE_Z + .3, BORE_Y + 2.5),
                                 (BOLT_FACE_Z - 22.0, BORE_Y + 2.5)], 1.0), 8.0, 10.2, BOLT, 'steel_dark', g, b_left=.3, b_right=.4, density=.6)
    # stem: out of the carrier's right side, through the slot to the knob
    S.revolve(ch, 'stem', [(cw - 1.0, 7.5), (cw + 1.5, 7.5), (cw + 4.0, 5.5), (KNOB_X[0] + 1.0, 5.5), (KNOB_X[0] + 1.0, 0)], (0, hy, hz), (1, 0, 0),
              BOLT, 'steel_dark', g, nseg=20, ref=(0, 1, 0))
    # the knob: a heavy bronze bulb with a collar (bounds centre exactly on the handle datum)
    k0, k1 = KNOB_X
    prof = [(0, 0), (0, 7.0), (1.2, 8.2), (4.0, 8.2), (5.0, 7.4), (6.5, 7.6), (10.0, 10.2), (15.0, 11.0), (20.0, 10.4), (23.2, 8.4), (25.0, 5.8), (25.8, 3.0),
            (k1 - k0, 0)]
    S.revolve(ch, 'knob', prof, (k0, hy, hz), (1, 0, 0), BOLT, 'bronze', g, nseg=36, ref=(0, 1, 0))


# ============================================================================================ texel budget
def _n(*prefixes): return lambda c: c.name.startswith(prefixes)


DENSITY = [
    (_n('rec.in', 'chamber', 'breech', 'lifter', 'shell', 'carrier.end0', 'mouth.h'), .2),
    (_n('plate.r.c0', 'plate.r2.c0', 'plate.l.c1'), 2.3), (_n('plate.r.c1', 'plate.r2.c1', 'plate.l.c0'), .15), (_n('plate'), .9), (_n('rec.f0', 'rec.f4'), 1.1), (_n('rec.f2'), 1.9), (_n('rec.f1', 'rec.f3'), 1.4), (_n('rec'), .9), (_n('rail'), .55), (_n('housing'), .9), (_n('guard', 'trigger'), 1.1), (_n('pin', 'rpin'), .6),
    (_n('mouth'), .6), (_n('barrel'), 1.1), (_n('choke'), .8), (_n('tube'), .55), (_n('cap'), .9), (_n('sling'), .5), (_n('ramp', 'blade'), .7),
    (_n('band'), 1.0), (_n('tentacle'), 1.1),
    (_n('stock.c'), 1.35), (_n('stock'), .9), (_n('buttpad', 'spacer'), .45), (_n('stud'), .4), (_n('grip'), .9), (_n('gripcap'), .6), (_n('fore'), 1.2),
    (_n('carrier'), .5), (_n('bolthead', 'extractor'), .5), (_n('stem'), .7), (_n('knob'), 1.3),
]


# ============================================================================================ build
def build():
    ch = []
    receiver(ch); side_plates(ch); nose(ch); loading_mouth(ch); trigger_group(ch); barrel(ch); tentacle(ch); stock(ch); grip(ch); fore(ch); bolt_group(ch)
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

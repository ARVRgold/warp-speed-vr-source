"""DOUBLETAP (hyper2): an original compact 2-round-burst carbine for Warp Speed, built as separate solids in model
millimetres (modelScales 1: model mm = world mm). Design: ~/ashfall/campaign/speed/weapons/hyper2/DESIGN.md. Datums:
hyper2_datums.py.

A punk drummer's gun built like a battered drum kit: a stubby, heavy-shouldered angular upper and a short octagonal
handguard wrapped like drum shells, each held between chrome hoops by tension rods and lugs; a pair of drumsticks laid
in the handguard flanks; a snare-drum red-dot hood (square shell, hoops, lugs) as the strong top silhouette; a straight
magazine wrapped in drum-head film with a chrome hoop for a base; a buffer tube with a gaffer-taped stock sleeve ending
in a cut-down kick-drum hoop with a felt strip as the butt; a drum key for the charging handle; a squat two-port muzzle.

Slots (hyper2.json parts Body, Body, Body, Magazine, Bolt; all authored in model space, ART_OFFSET 0):
  hyper2#0 wrap    sparkle-wrapped shells: upper receiver, handguard, sight hood
  hyper2#1 metal   chrome hoops, lugs, rods and rail; black steel lower, well, guard, trigger, barrel, muzzle, buffer tube,
                   stock strut, sight base
  hyper2#2 soft    pistol grip (polymer with drumstick-wood panels), drumsticks, kick-drum hoop, felt, gaffer-taped sleeve
  hyper2#3 Magazine  the straight box in drum-head film, chrome hoop base (bounds centre = D.MAG_HOME)
  hyper2#4 Bolt    the bolt carrier and the drum-key charging handle; moves back by BoltTravel (0..90)
"""
import numpy as np
from fine import kit
from . import shapes as S
from . import hyper2_datums as D
from .mk18_model import sweep3

WRAP, METAL, SOFT, MAG, BOLT = ('hyper2#%d' % i for i in range(5))
SLOTS = (WRAP, METAL, SOFT, MAG, BOLT)
ART_OFFSET = {'hyper2': (0, 0, 0)}
EMPTY_SLOTS = []
BORE_Y = D.BORE_Y
MUZZLE_Z = D.MUZZLE[2]


def F(pts, r, seg=1.5):
    return S.fillet_loop(np.asarray(pts, float), r, seg)


def _u(v): v = np.asarray(v, float); return v / np.linalg.norm(v)


def smoothstep(a, b, x):
    t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


def rod(ch, name, p0, p1, r, part, material, group, nseg=10, density=.5):
    p0 = np.asarray(p0, float); p1 = np.asarray(p1, float); L = np.linalg.norm(p1 - p0)
    S.revolve(ch, name, [(0.0, r), (L, r)], p0, p1 - p0, part, material, group, nseg=nseg, density=density)


def ring(ch, name, outline, hole, z0, z1, part, material, group, b=.8, density=.8):
    """A flat hoop round z: outer outline (x, y) and a through hole."""
    S.zplate(ch, name, S.ccw(outline), z0, z1, part, material, group, b_rear=b, b_front=b, through=[dict(loop=hole, b=.4)], density=density)


# ============================================================================================ upper receiver (sparkle-wrapped shell)
REC_Z = (-70.0, 236.0)
UP_POLY = [(23.0, 20.0), (28.0, 44.0), (28.0, 82.0), (17.0, 97.0), (-17.0, 97.0), (-28.0, 82.0), (-28.0, 44.0), (-23.0, 20.0)]
UP_R = 4.5
UP_WALL = 3.5
PORT = dict(z=(108.0, 190.0), y=(52.0, 78.0))                                       # ejection port, right flank (face 1)
CSLOT = dict(z=(D.CHARGING[2] - D.MAX_TRAVEL - 10.0, D.CHARGING[2] + 10.0), y=(D.CHARGING[1] - 6.0, D.CHARGING[1] + 6.0))   # left flank (face 5)
FRONT_WALL = (226.0, 232.0)
RAIL = dict(z=(-62.0, 226.0), hw=10.0, y=(96.5, 103.0))


def face_frames(poly=UP_POLY, r=UP_R):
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


def up_outline(grow=0.0, seg=1.0):
    return S.ccw(S.offset(S.ccw(F(UP_POLY, UP_R, seg)), grow))


def receiver(ch):
    g = 'wrap'
    holes = {1: [_hole(1, (28.0, PORT['y'][0]), (28.0, PORT['y'][1]), *PORT['z'], 4.0)],
             5: [_hole(5, (-28.0, CSLOT['y'][1]), (-28.0, CSLOT['y'][0]), *CSLOT['z'], 5.5)]}
    S.polytube(ch, 'rec', UP_POLY, UP_R, REC_Z[0], REC_Z[1], UP_WALL, WRAP, 'shell', 'rec_in', g, face_holes=holes, density=.4,
               in_density=.1, end_bevel=1.2)
    inner = S.ccw(S.offset(up_outline(), -UP_WALL + .05))
    S.zplate(ch, 'wall.f', inner, FRONT_WALL[0], FRONT_WALL[1], METAL, 'rec_in', g, b_rear=0.0, b_front=0.0, density=.1)
    S.disc(ch, 'chamber', (0, BORE_Y, FRONT_WALL[0] - .05), (0, 0, -1), 7.0, METAL, 'cavity', g, density=.1)
    S.zplate(ch, 'endcap', inner, REC_Z[0] + 2.0, REC_Z[0] + 6.0, METAL, 'steel', g, b_rear=0.0, b_front=0.0, density=.4)
    # chrome hoops at both ends of the shell (flanged, with a bead), the rear one the buffer-tube collar
    outer = up_outline(3.2, 2.5); hole = up_outline(-1.0, 2.5)
    ring(ch, 'hoop.rr', outer, hole, REC_Z[0] - 5.0, REC_Z[0] + 4.0, METAL, 'chrome', 'metal', b=1.2)
    ring(ch, 'hoop.rf', outer, hole, REC_Z[1] - 8.0, REC_Z[1], METAL, 'chrome', 'metal', b=1.2)
    # top rail: a long chrome tube-lug bar
    (z0, z1), hw, (y0, y1) = RAIL['z'], RAIL['hw'], RAIL['y']
    S.zsolid(ch, 'rail', [(hw, y0), (hw, y1 - 2.0), (hw - 3.0, y1), (-hw + 3.0, y1), (-hw, y1 - 2.0), (-hw, y0)], [0, 1.5, 2.0, 2.0, 1.5, 0],
             z0, z1, METAL, 'chrome', 'metal', b0=1.5, b1=1.5, density=.7)
    # lugs on the flanks (rear half) with tension rods back to the rear hoop
    for sgn in (1, -1):
        lug(ch, 'lug.r%+d' % sgn, sgn, 28.0, 71.0, (-44.0, -6.0))
        lug(ch, 'lug.rl%+d' % sgn, sgn, 28.0, 54.0, (-44.0, -6.0), small=True)
        lug(ch, 'lug.f%+d' % sgn, sgn, 28.0, 64.0 if sgn > 0 else 54.0, (198.0, 218.0), small=True)
        rod(ch, 'trod.f%+d' % sgn, (sgn * 31.5, 64.0 if sgn > 0 else 54.0, 216.0), (sgn * 31.5, 64.0 if sgn > 0 else 54.0, REC_Z[1] - 8.0), 2.3, METAL, 'chrome', 'metal', nseg=8)
        for k, (yy, z1r) in enumerate(((71.0, -41.0), (54.0, -41.0))):
            rod(ch, 'trod.r%+d.%d' % (sgn, k), (sgn * 31.5, yy, REC_Z[0] + 4.0), (sgn * 31.5, yy, z1r), 2.3, METAL, 'chrome', 'metal', nseg=8, density=.5)
            S.zsolid(ch, 'trod.r%+d.%d.head' % (sgn, k), [(sgn * 31.5 + 3.4, yy - 3.4), (sgn * 31.5 + 3.4, yy + 3.4), (sgn * 31.5 - 3.4, yy + 3.4), (sgn * 31.5 - 3.4, yy - 3.4)],
                     [.8] * 4, REC_Z[0] + 4.0, REC_Z[0] + 10.0, METAL, 'chrome', 'metal', b0=.5, b1=.6, density=.5)


def lug(ch, name, sgn, x_face, yc, zr, small=False):
    """A chrome drum lug on a vertical flank (x = sgn * x_face): a rounded beavertail block standing off the shell."""
    h = 9.0 if small else 13.0; t = 6.0
    z0, z1 = zr
    out = F([(z0, yc - h * .55), (z1, yc - h * .7), (z1 + 4.0, yc), (z1, yc + h * .7), (z0, yc + h * .55), (z0 - 4.0, yc)], [3.0, 4.0, 5.0, 4.0, 3.0, 5.0])
    xa, xb = sorted((sgn * (x_face - .5), sgn * (x_face + t)))
    S.xplate(ch, name, out, xa, xb, METAL, 'chrome', 'metal', b_left=1.6 if sgn < 0 else .0, b_right=1.6 if sgn > 0 else .0, density=.8)


# ============================================================================================ lower: trigger housing, well, guard, trigger
HOUSING = dict(z=(-44.0, 86.0), y=(-14.0, 21.0), hw=20.0)
WELL = dict(z=(82.0, 158.0), hw=(14.3, 19.5), y=(-30.0, 21.0))
LIP = dict(z=(78.0, 162.0), hw=21.5, y=(-35.0, -29.6))


def lower(ch):
    g = 'metal'
    (z0, z1), (y0, y1), hw = HOUSING['z'], HOUSING['y'], HOUSING['hw']
    out = F([(z0, y1), (z1, y1), (z1, y0), (z0 + 4.0, y0), (z0, y0 + 4.0)], [0, 0, 0, 4.0, 4.0])
    S.xplate(ch, 'housing', out, -hw, hw, METAL, 'steel', g, b_left=1.6, b_right=1.6, density=.6)
    (w0, w1), (x0, x1), (wy0, wy1) = WELL['z'], WELL['hw'], WELL['y']
    wo = F([(w0, wy1), (w0, wy0 + 3.0), (w0 + 3.0, wy0), (w1 - 3.0, wy0), (w1, wy0 + 6.0), (w1 + 2.0, wy1)], [0, 2.0, 2.0, 3.0, 3.0, 0])
    S.xplate(ch, 'well.r', wo, x0, x1, METAL, 'steel', g, b_left=0.0, b_right=1.2, density=.6)
    S.xplate(ch, 'well.l', wo, -x1, -x0, METAL, 'steel', g, b_left=1.2, b_right=0.0, density=.6)
    ep = S.ccw(np.array([(-x0, wy0), (x0, wy0), (x0, wy1), (-x0, wy1)], float))
    S.zplate(ch, 'well.f', ep, D.MAG_Z[1] + .8, w1, METAL, 'steel', g, b_rear=0.0, b_front=.8, density=.4)
    S.zplate(ch, 'well.b', ep, w0, D.MAG_Z[0] - .8, METAL, 'steel', g, b_rear=.8, b_front=0.0, density=.3)
    (l0, l1), lhw, (ly0, ly1) = LIP['z'], LIP['hw'], LIP['y']
    outl = S.rrect_loop(2 * lhw, l1 - l0, 5.0, cx=0.0, cy=(l0 + l1) / 2)
    hole = S.rrect_loop(2 * x0, D.MAG_Z[1] - D.MAG_Z[0] + 4.0, 2.5, cx=0.0, cy=(D.MAG_Z[0] + D.MAG_Z[1]) / 2)
    S.yplate(ch, 'lip', outl[:, ::-1], ly0, ly1, METAL, 'steel', g, b_bottom=1.8, b_top=.4, through=[dict(loop=hole[:, ::-1], b=1.0)], density=.7)
    guard = F([(22.0, y0 + 2.0), (82.0, y0 + 2.0), (82.0, -20.0), (74.0, -48.0), (66.0, -54.0), (36.0, -54.0), (22.0, -42.0)], [0, 0, 6.0, 8.0, 7.0, 10.0, 7.0])
    ghole = F([(31.0, y0 - 3.0), (74.0, y0 - 3.0), (66.0, -44.0), (40.0, -45.0), (31.0, -36.0)], [3.0, 6.0, 7.0, 8.0, 5.0])
    S.xplate(ch, 'guard', guard, -6.5, 6.5, METAL, 'steel', g, b_left=2.0, b_right=2.0, through=[dict(loop=ghole, b=1.4)], density=.8)
    trig = F([(46.0, y0 + .5), (55.0, y0 + .5), (58.0, -21.0), (57.0, -35.0), (52.0, -42.0), (48.5, -40.0), (50.0, -26.0), (47.0, -16.0)],
             [1.0, 1.0, 5.0, 4.0, 2.0, 2.0, 4.0, 3.0])
    S.xplate(ch, 'trigger', trig, -3.8, 3.8, METAL, 'chrome', g, b_left=.9, b_right=.9, density=1.0)
    for k, zc in enumerate((-28.0, 38.0)):
        for sgn in (1, -1):
            S.revolve(ch, 'pin.%d%+d' % (k, sgn), [(0, 0), (0, 3.4), (.5, 3.4), (1.2, 2.4), (1.5, 0)], (sgn * (hw - .4), 4.0, zc), (sgn, 0, 0),
                      METAL, 'chrome', g, nseg=10, density=.4)


# ============================================================================================ handguard (drum shell), hoops, lugs, sticks
HG_Z = (238.0, 438.0)
HG_POLY = [(28.0, 38.0), (28.0, 62.0), (12.0, 79.0), (-12.0, 79.0), (-28.0, 62.0), (-28.0, 38.0), (-12.0, 21.0), (12.0, 21.0)]
HG_R = 5.0
HG_WALL = 3.0
STICK = dict(x=32.0, y=BORE_Y, z=(250.0, 424.0), r=6.6)
DIAG_FACES = (1, 3, 5, 7)       # in HG_POLY, faces from corner i to i+1: 1, 3, 5, 7 are the diagonals
LUG_Z = (318.0, 362.0)


def hg_outline(grow=0.0, seg=1.0):
    return S.ccw(S.offset(S.ccw(F(HG_POLY, HG_R, seg)), grow))


def handguard(ch):
    g = 'wrap'
    S.polytube(ch, 'hg', HG_POLY, HG_R, HG_Z[0], HG_Z[1], HG_WALL, WRAP, 'shell', 'rec_in', g, density=.8, in_density=.08, end_bevel=1.0)
    outer = hg_outline(3.6, 2.5); hole = hg_outline(-1.2, 2.5)
    ring(ch, 'hoop.hr', outer, hole, HG_Z[0], HG_Z[0] + 8.0, METAL, 'chrome', 'metal', b=1.2)
    ring(ch, 'hoop.hf', outer, hole, HG_Z[1] - 6.0, HG_Z[1] + 4.0, METAL, 'chrome', 'metal', b=1.2)
    # front hoop's claw hooks and the four tension rods to the double-ended lugs on the diagonals
    cs = S._corners(S.ccw(HG_POLY), [HG_R] * 8)
    for f in DIAG_FACES:
        A = cs[f][1]; B = cs[(f + 1) % 8][0]; mid = (A + B) / 2; e = _u(B - A); n = np.array([e[1], -e[0]])   # outward normal of a CCW face
        # lug: a beavertail block standing off the diagonal face
        prof = F([(LUG_Z[0], -6.0), (LUG_Z[1], -6.0), (LUG_Z[1] + 4.0, 0.0), (LUG_Z[1], 6.0), (LUG_Z[0], 6.0), (LUG_Z[0] - 4.0, 0.0)], [3.0, 3.0, 4.0, 3.0, 3.0, 4.0])
        S.plate(ch, 'lug.h%d' % f, (mid[0], mid[1], 0.0), (e[0], e[1], 0), (0, 0, 1), prof[:, ::-1], -.6, 6.5, METAL, 'chrome', 'metal',
                b0=0.0, b1=1.8, density=.8)
        rc = mid + n * 5.2
        rod(ch, 'trod.hf%d' % f, (rc[0], rc[1], HG_Z[1] - 4.0), (rc[0], rc[1], LUG_Z[1] - 2.0), 2.3, METAL, 'chrome', 'metal', nseg=8)
        rod(ch, 'trod.hr%d' % f, (rc[0], rc[1], HG_Z[0] + 4.0), (rc[0], rc[1], LUG_Z[0] + 2.0), 2.3, METAL, 'chrome', 'metal', nseg=8)
        for z0, z1, nm in ((HG_Z[1] - 4.0, HG_Z[1] - 12.0, 'f'), (HG_Z[0] + 4.0, HG_Z[0] + 12.0, 'r')):   # square tension-rod heads / claws on the hoops
            za, zb = sorted((z0, z1))
            sq = [(rc[0] + 3.6, rc[1] - 3.6), (rc[0] + 3.6, rc[1] + 3.6), (rc[0] - 3.6, rc[1] + 3.6), (rc[0] - 3.6, rc[1] - 3.6)]
            S.zsolid(ch, 'claw.%s%d' % (nm, f), sq, [.8] * 4, za, zb, METAL, 'chrome', 'metal', b0=.5, b1=.5, density=.5)
    # the pair of drumsticks laid in the flanks (butt to the rear, tapered tip and bead to the front)
    for sgn in (1, -1):
        drumstick(ch, 'stick%+d' % sgn, sgn)


def stick_profile():
    z0, z1 = STICK['z']; r = STICK['r']
    taper0 = z1 - 62.0
    prof = [(0.0, 0.0), (0.0, r - 1.2), (1.2, r), (taper0 - z0, r)]
    for t in np.linspace(0, 1, 7)[1:]:
        prof.append((taper0 - z0 + t * 44.0, r - (r - 2.4) * t ** 1.4))
    # the acorn bead
    bz = taper0 - z0 + 44.0
    for a in np.linspace(-1.0, 1.0, 9):
        prof.append((bz + 9.0 + a * 8.0, 3.8 * np.sqrt(max(0.0, 1 - a * a)) + (2.4 if a < -.8 else 0.0)))
    prof[-1] = (prof[-1][0], 0.0)
    return np.array(prof)


def drumstick(ch, name, sgn):
    S.revolve(ch, name, stick_profile(), (sgn * STICK['x'], STICK['y'], STICK['z'][0]), (0, 0, 1), SOFT, 'stick', 'soft', nseg=14, density=1.2, ref=(sgn, 0, 0))


# ============================================================================================ barrel and the two-port muzzle
BARREL_R = 12.0
MZ_Z = (476.0, MUZZLE_Z)
MZ_R = 19.0
MZ_SEAT = (490.0, 528.0)    # felt washer at the rear of the brake body, second felt at its front


def barrel(ch):
    g = 'metal'
    S.revolve(ch, 'barrel', [(FRONT_WALL[1], 0.0), (FRONT_WALL[1], 15.0), (FRONT_WALL[1] + 10.0, 15.0), (FRONT_WALL[1] + 14.0, BARREL_R + 1.0),
                              (HG_Z[1] + 10.0, BARREL_R + 1.0), (HG_Z[1] + 14.0, BARREL_R), (MZ_Z[0] + 1.0, BARREL_R)],
              (0, BORE_Y, 0), (0, 0, 1), METAL, 'barrel', g, nseg=20, density=.4, ref=(1, 1, 0))
    z0, z1 = MZ_Z
    # a cymbal-stand top made into a brake: chrome sleeve, felt washer, the ported brake body (the cymbal seat), a second
    # felt, then the wing nut whose hub is the muzzle face and whose two wings stand up and down
    S.revolve(ch, 'muzzle.sleeve', [(z0 - 6.0, BARREL_R - .5), (z0 - 6.0, 14.5), (z0 - 4.5, 15.5), (MZ_SEAT[0], 15.5)],
              (0, BORE_Y, 0), (0, 0, 1), METAL, 'chrome', g, nseg=24, density=.8, ref=(1, 1, 0))
    for k, (a, b, r) in enumerate(((MZ_SEAT[0], MZ_SEAT[0] + 7.0, 24.0), (MZ_SEAT[1], MZ_SEAT[1] + 4.5, 21.0))):
        S.revolve(ch, 'muzzle.felt%d' % k, [(a, 14.0), (a, r - 1.5), (a + 1.2, r), (b - 1.2, r), (b, r - 1.5), (b, 12.0)],
                  (0, BORE_Y, 0), (0, 0, 1), METAL, 'mfelt', g, nseg=28, density=.7, ref=(1, 1, 0))
    za, zb = MZ_SEAT[0] + 7.0, MZ_SEAT[1]
    S.revolve(ch, 'muzzle', [(za, 14.0), (za, MZ_R - 2.0), (za + 2.0, MZ_R), (zb - 2.0, MZ_R), (zb, MZ_R - 2.0), (zb, 14.0)],
              (0, BORE_Y, 0), (0, 0, 1), METAL, 'muzzle', g, nseg=28, density=1.0, ref=(1, 1, 0))
    zh = MZ_SEAT[1] + 4.5
    S.revolve(ch, 'muzzle.hub', [(zh, 13.0), (zh + 1.0, 12.5), (z1 - 1.5, 12.5), (z1, 11.0), (z1, 7.0)],
              (0, BORE_Y, 0), (0, 0, 1), METAL, 'wing', g, nseg=16, density=.8, ref=(1, 1, 0))
    for sgn in (1, -1):   # the wings: thin lobes in the y-z plane, leaning back a little
        wing = F([(zh + .5, BORE_Y + sgn * 9.0), (z1 - 1.0, BORE_Y + sgn * 9.0), (z1 - 3.0, BORE_Y + sgn * 24.0), (z1 - 7.0, BORE_Y + sgn * 33.0),
                  (zh - 2.0, BORE_Y + sgn * 34.0), (zh - 6.0, BORE_Y + sgn * 27.0), (zh - 3.0, BORE_Y + sgn * 16.0)], [0, 0, 3.0, 4.5, 4.5, 4.0, 3.0])
        S.xplate(ch, 'muzzle.wing%+d' % sgn, S.ccw(wing), -2.4, 2.4, METAL, 'wing', g, b_left=1.0, b_right=1.0, density=.9)
    # the two big round ports each side (the double kick) are painted dark recesses (hyper2_paint.muzzle_paint)


# ============================================================================================ red dot: the snare-drum hood
HOOD_Z = (64.0, 124.0)
HOOD_HALF = 23.0
HOOD_POLY = [(HOOD_HALF, D.SIGHT_Y - HOOD_HALF), (HOOD_HALF, D.SIGHT_Y + HOOD_HALF), (-HOOD_HALF, D.SIGHT_Y + HOOD_HALF), (-HOOD_HALF, D.SIGHT_Y - HOOD_HALF)]
HOOD_R = 9.0
HOOD_WALL = 5.0


def hood_outline(grow=0.0, seg=1.0):
    return S.ccw(S.offset(S.ccw(F(HOOD_POLY, HOOD_R, seg)), grow))


def sight(ch):
    g = 'wrap'
    S.polytube(ch, 'hood', HOOD_POLY, HOOD_R, HOOD_Z[0], HOOD_Z[1], HOOD_WALL, WRAP, 'shell', 'hood_in', g, density=1.0, in_density=.35, end_bevel=.8)
    outer = hood_outline(2.6, 2.2); hole = hood_outline(-HOOD_WALL - .6, 2.2)
    ring(ch, 'hoop.sr', outer, hole, HOOD_Z[0] - 3.0, HOOD_Z[0] + 3.5, METAL, 'chrome', 'metal', b=1.0)
    ring(ch, 'hoop.sf', outer, hole, HOOD_Z[1] - 3.5, HOOD_Z[1] + 3.0, METAL, 'chrome', 'metal', b=1.0)
    # mount: a clamp block on the rail and a riser under the hood
    y_rail = RAIL['y'][1]; yb = D.SIGHT_Y - HOOD_HALF
    S.zsolid(ch, 'mount', [(16.0, RAIL['y'][0] + 1.0), (16.0, yb + 1.5), (-16.0, yb + 1.5), (-16.0, RAIL['y'][0] + 1.0)], [0, 2.5, 2.5, 0], 72.0, 116.0,
             METAL, 'steel', 'metal', b0=1.2, b1=1.2, density=.7)
    for sgn in (1, -1):    # clamp knob on the right, plain screw head on the left
        if sgn > 0:
            S.revolve(ch, 'mount.knob', [(0, 0), (0, 7.0), (1.0, 7.6), (6.0, 7.6), (7.0, 6.0), (7.4, 0)], (16.0, RAIL['y'][0] + 6.0, 94.0), (1, 0, 0),
                      METAL, 'chrome', 'metal', nseg=12, density=.6)
        else:
            S.revolve(ch, 'mount.screw', [(0, 0), (0, 4.5), (1.4, 4.5), (2.0, 0)], (-16.0, RAIL['y'][0] + 6.0, 94.0), (-1, 0, 0), METAL, 'chrome', 'metal', nseg=10, density=.5)
    # a lug on each hood flank with short rods to both hoops
    for sgn in (1, -1):
        out = F([(84.0, D.SIGHT_Y - 5.0), (104.0, D.SIGHT_Y - 5.0), (107.0, D.SIGHT_Y), (104.0, D.SIGHT_Y + 5.0), (84.0, D.SIGHT_Y + 5.0), (81.0, D.SIGHT_Y)], [2.0, 2.0, 2.5, 2.0, 2.0, 2.5])
        xa, xb = sorted((sgn * (HOOD_HALF - .5), sgn * (HOOD_HALF + 5.0)))
        S.xplate(ch, 'lug.s%+d' % sgn, out, xa, xb, METAL, 'chrome', 'metal', b_left=1.2 if sgn < 0 else 0.0, b_right=1.2 if sgn > 0 else 0.0, density=.8)
        for k, (za, zb) in enumerate(((HOOD_Z[0] + 3.5, 84.0), (104.0, HOOD_Z[1] - 3.5))):
            rod(ch, 'trod.s%+d.%d' % (sgn, k), (sgn * (HOOD_HALF + 2.6), D.SIGHT_Y, za), (sgn * (HOOD_HALF + 2.6), D.SIGHT_Y, zb), 1.7, METAL, 'chrome', 'metal', nseg=8)


# ============================================================================================ pistol grip (polymer with drumstick-wood panels)
GRIP_Y = (14.0, -122.0)


def grip_back(y):
    y = np.asarray(y, float)
    return D.GLOVE[2] - 1.5 + .25 * (y - D.GLOVE[1]) - 1.8 * np.exp(-((y + 62) / 26) ** 2) + 1.74


def grip_front(y):
    y = np.asarray(y, float)
    sw = 2.2 * np.exp(-((y + 38.0) / 8.0) ** 2) + 2.2 * np.exp(-((y + 66.0) / 8.0) ** 2) + 1.8 * np.exp(-((y + 93.0) / 8.0) ** 2)
    return grip_back(y) + 38.0 + sw + 3.0 * smoothstep(-108.0, -122.0, y)


def grip_halfw(y):
    y = np.asarray(y, float); return 14.5 + 1.4 * np.exp(-((y + 62) / 28) ** 2) + 1.8 * smoothstep(-108.0, -122.0, y)


def _grip_sec(y, T, y_end):
    zb, zf = grip_back(y), grip_front(y); zc = (zb + zf) / 2; hd = (zf - zb) / 2
    e = np.clip((y - y_end) / 4.0, 0, 1); sh = 1 - .07 * (1 - np.sqrt(1 - (1 - e) ** 2))
    a, b = S.superellipse(T, grip_halfw(y), hd, 2.6)
    return a * sh, zc + b * sh


def grip(ch):
    y0, y1 = GRIP_Y

    def sec(V, T):
        y = y0 + V * (y1 - y0); a, z = _grip_sec(y, T, y1); return np.stack([a, y + 0 * a, z], -1)
    vs = np.r_[np.linspace(0, .95, 24), np.linspace(.95, 1.0, 5)[1:]]
    S.loft(ch, 'grip', sec, vs, SOFT, 'grip', 'grip', nu=36, density=1.0, cap0=False, cap1=False)
    t = np.linspace(0, 1, 37)[:-1]; a, z = _grip_sec(y1, t, y1)
    loop = S.ccw(np.stack([a, z], 1)); c = loop.mean(0); loop = (loop - c) * 1.06 + c
    S.plate(ch, 'gripcap', (0, y1, 0), (1, 0, 0), (0, 0, 1), loop, -1.0, 3.6, METAL, 'chrome', 'metal', b0=0.0, b1=1.3, cap0=False, density=.5)


# ============================================================================================ stock: buffer tube, taped sleeve, kick-drum hoop butt
TUBE = dict(y=58.0, r=15.0, z=(-238.0, REC_Z[0] + 2.0))
SLEEVE = dict(z=(-252.0, -104.0))
SLEEVE_POLY = [(19.0, 42.0), (19.0, 78.0), (14.0, 86.0), (-14.0, 86.0), (-19.0, 78.0), (-19.0, 42.0), (-13.0, 36.0), (13.0, 36.0)]
HOOP = dict(cy=22.0, cz=-80.0, R=179.0, y=(-50.0, 96.0), t=32.0, hw=23.0)   # butt face at R + t/2 = 195 as before
FELT_T = 3.0
CLAW_Y = (22.0, -12.0)


def hoop_path(R, n=26):
    y = np.linspace(HOOP['y'][0], HOOP['y'][1], n)
    z = HOOP['cz'] - np.sqrt(R ** 2 - (y - HOOP['cy']) ** 2)
    return np.stack([np.zeros_like(y), y, z], 1)


def hoop_sec(n=28, hw=HOOP['hw'], ht=HOOP['t'] / 2, e=4.0):
    t = np.linspace(0, 1, n, endpoint=False); a, b = S.superellipse(t, hw, ht, e); return np.stack([a, b], 1)


def closed(sec):
    """sweep3 (kit.surface wrap_v) leaves the strip between the last and first section points open unless the loop is
    closed explicitly; on the hoop that strip lay on the side face and read as a slot through it."""
    return np.vstack([sec, sec[:1]])


def stock(ch):
    g = 'soft'
    S.revolve(ch, 'tube', [(TUBE['z'][0], 0.0), (TUBE['z'][0], TUBE['r'] - 1.5), (TUBE['z'][0] + 1.5, TUBE['r']), (TUBE['z'][1], TUBE['r'])],
              (0, TUBE['y'], 0), (0, 0, 1), METAL, 'steel', 'metal', nseg=24, density=.3)
    S.zsolid(ch, 'sleeve', SLEEVE_POLY, [3.0, 4.0, 5.0, 5.0, 4.0, 3.0, 4.0, 4.0], SLEEVE['z'][0], SLEEVE['z'][1], SOFT, 'gaffer', g, b0=0.0, b1=2.0, density=1.0)
    path = hoop_path(HOOP['R'])
    ch.append(sweep3('khoop', path, closed(hoop_sec()), SOFT, 'hoopwood', g, density=1.2))
    for k, (p, sgn) in enumerate(((path[0], -1), (path[-1], 1))):   # end caps of the cut hoop
        tan = _u(path[1] - path[0]) if k == 0 else _u(path[-1] - path[-2])
        es = np.array([1.0, 0, 0]); et = np.cross(tan, es); loop = hoop_sec(n=28) * .995
        c = kit.planar('khoop.cut%d' % k, p, es, et, S.ccw(loop), SOFT, 'hoopcut', g, density=1.0)
        if c.N[0] @ (tan if k else -tan) < 0: c = kit.planar('khoop.cut%d' % k, p, et, es, S.ccw(loop)[:, ::-1], SOFT, 'hoopcut', g, density=1.0)
        ch.append(c)
    fp = hoop_path(HOOP['R'] + HOOP['t'] / 2 + FELT_T / 2 - .4, n=24)[1:-1]
    ch.append(sweep3('felt', fp, closed(hoop_sec(n=20, hw=HOOP['hw'] - 3.5, ht=FELT_T / 2, e=3.0)), SOFT, 'felt', g, density=1.0))
    # two bass-drum claws hooked round the hoop, each with a stub of its tension rod and a square nut
    for k, yc in enumerate(CLAW_Y):
        zc = HOOP['cz'] - np.sqrt(HOOP['R'] ** 2 - (yc - HOOP['cy']) ** 2); zf, zr = zc + HOOP['t'] / 2, zc - HOOP['t'] / 2
        claw = F([(zr + 3.0, yc - 6.0), (zr + 3.0, yc + 6.0), (zf + 4.0, yc + 8.0), (zf + 13.0, yc + 4.5), (zf + 13.0, yc - 4.5), (zf + 4.0, yc - 8.0)],
                 [1.0, 1.0, 3.0, 2.0, 2.0, 3.0])
        S.xplate(ch, 'kclaw%d' % k, S.ccw(claw), -HOOP['hw'] - 2.5, HOOP['hw'] + 2.5, METAL, 'chrome', 'metal', b_left=1.0, b_right=1.0, density=.8)
        rod(ch, 'kclaw%d.rod' % k, (0.0, yc, zf + 12.0), (0.0, yc, zf + 34.0), 3.4, METAL, 'chrome', 'metal', nseg=10, density=.4)
        S.zsolid(ch, 'kclaw%d.nut' % k, [(5.0, yc - 5.0), (5.0, yc + 5.0), (-5.0, yc + 5.0), (-5.0, yc - 5.0)], [1.0] * 4, zf + 22.0, zf + 29.0,
                 METAL, 'chrome', 'metal', b0=.6, b1=.6, density=.4)
    # the strut from the sleeve's front foot down to the hoop's lower end (steel), taped at the joint
    p0 = np.array([0.0, 40.0, SLEEVE['z'][1] - 4.0]); p1 = hoop_path(HOOP['R'])[2] + np.array([0, 0, HOOP['t'] / 2 - 1.0])
    rod(ch, 'strut', p0, p1, 7.5, METAL, 'steel', 'metal', nseg=12, density=.6)


# ============================================================================================ the magazine (drum-head film, chrome hoop base)
MAG_Z = D.MAG_Z
MAG_HW = D.MAG_HW
MAG_C = (MAG_Z[0] + MAG_Z[1]) / 2
MAG_LEN = MAG_Z[1] - MAG_Z[0]
BASE_H = 7.0


def magazine(ch):
    g = 'mag'
    box = S.rrect_loop(MAG_LEN, 2 * MAG_HW, 3.0, cx=MAG_C, cy=0.0, seg=1.0)
    S.yplate(ch, 'mag', box, D.MAG_BOT + BASE_H - 1.0, D.MAG_TOP, MAG, 'film', g, b_bottom=0.0, b_top=1.2, density=1.0)
    base = S.rrect_loop(MAG_LEN + 6.0, 2 * MAG_HW + 6.0, 5.0, cx=MAG_C, cy=0.0, seg=1.0)
    S.yplate(ch, 'magbase', base, D.MAG_BOT, D.MAG_BOT + BASE_H, MAG, 'chrome', g, b_bottom=1.6, b_top=1.2, density=.9)


# ============================================================================================ bolt carrier and the drum-key charging handle (Bolt slot)
CARRIER_Z = (108.0, 222.0)


def bolt(ch):
    g = 'action'; cz, cy = D.CHARGING[2], D.CHARGING[1]
    S.zsolid(ch, 'bolt', [(16.0, 48.0), (16.0, 88.0), (-16.0, 88.0), (-16.0, 48.0)], [3.0] * 4, CARRIER_Z[0], CARRIER_Z[1], BOLT, 'boltsteel', g, b0=1.2, b1=1.2,
             density=.5, face_holes={0: [dict(loop=S.rrect_loop(8.0, 50.0, 2.5, cx=20.0, cy=150.0), depth=2.0, b=.5)]})
    # stem out of the left face through the slot, the key's square socket barrel, then the T bow
    S.revolve(ch, 'stem', [(15.0, 4.2), (36.0, 4.2)], (0.0, cy, cz), (-1, 0, 0), BOLT, 'keysteel', g, nseg=10, density=.5)
    S.revolve(ch, 'key.barrel', [(34.0, 0.0), (34.0, 6.0), (35.0, 7.0), (47.0, 7.0), (48.0, 6.0), (49.5, 5.4)], (0.0, cy, cz), (-1, 0, 0), BOLT, 'key', g,
              nseg=4, density=.8, ref=(0, 1, 1), crisp=.02)
    # bow outline in (x, y): neck from the barrel, then a wide T wing centred on Charging
    xc = D.CHARGING[0]
    bow = F([(-48.5, cy - 4.0), (xc + 4.0, cy - 4.0), (xc + 4.5, cy - 20.0), (xc - 5.0, cy - 21.0), (xc - 5.5, cy + 21.0), (xc + 4.5, cy + 20.0), (xc + 4.0, cy + 4.0),
             (-48.5, cy + 4.0)], [0, 2.0, 3.5, 4.0, 4.0, 3.5, 2.0, 0])
    S.zplate(ch, 'key.bow', S.ccw(bow), cz - 3.2, cz + 3.2, BOLT, 'key', g, b_rear=1.2, b_front=1.2, density=1.2)


# ============================================================================================ texel budget and build
def _n(*prefixes): return lambda c: c.name.startswith(prefixes)


DENSITY = [
    (_n('rec.in', 'wall', 'chamber', 'bore', 'hg.in', 'hood.in'), .1), (_n('bolt.f0', 'bolt.f1', 'bolt.f2', 'bolt.f3'), .9), (_n('bolt.'), .3),
    (_n('rec.f1', 'rec.f5'), 1.5), (_n('rec.f3'), 1.3), (_n('rec.f2', 'rec.f4'), 1.1), (_n('rec.f7'), .3), (_n('rec'), .9),
    (_n('hg.f0', 'hg.f4'), 1.2), (_n('hg.f2'), 1.3), (_n('hg.f6'), .6), (_n('hg'), 1.0),
    (_n('hood.f'), 1.5), (_n('hood'), 1.0),
    (_n('hoop'), .7), (_n('rail'), .8), (_n('lug'), .7), (_n('trod', 'claw'), .4), (_n('mount'), .6),
    (_n('housing'), 1.0), (_n('well'), 1.2), (_n('lip'), .8), (_n('guard', 'trigger'), .9), (_n('pin'), .3),
    (_n('barrel'), .4), (_n('muzzle.wing'), 1.0), (_n('muzzle.felt'), .7), (_n('muzzle'), .9), (_n('kclaw'), .7),
    (_n('stick'), 1.6),
    (_n('gripcap'), .4), (_n('grip'), 1.3),
    (_n('tube'), .4), (_n('sleeve'), 1.0), (_n('khoop.cut'), .6), (_n('khoop'), 1.3), (_n('felt'), 1.1), (_n('strut'), .5),
    (_n('mag.c0'), .3), (_n('mag.c1'), .1), (_n('mag'), 1.6), (_n('magbase'), .8),
    (_n('stem'), .5), (_n('key'), 1.4),
]


def build():
    ch = []
    receiver(ch); lower(ch); handguard(ch); barrel(ch); sight(ch); grip(ch); stock(ch); magazine(ch); bolt(ch)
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

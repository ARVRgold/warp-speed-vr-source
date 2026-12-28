"""MK18 BONEYARD: an original short 5.56 carbine for SPEED, built as clean separate solids (millimetres, model space).

Design: ~/ashfall/campaign/speed/weapons/mk18/DESIGN.md. Datums: mk18_datums.py. Three rigid groups:
  body  (mk18#0)  upper, rails, port, dust cover, deflector, lower, well, guard, trigger, grip, tube, stock, studs,
                  safety pin, handguard, gas parts, barrel, flash hider
  mag   (mk18#6)  the complete magazine (the game copies it into the offered and held magazine)
  bolt  (mk18#7)  side-charger knob and stem, bolt carrier and bolt head (moves back with the game's BoltTravel)
Slots mk18#1..#5 are emptied so the source body never shows through.
"""
import numpy as np
from fine import kit
from . import shapes as S
from . import mk18_datums as D

BODY, MAG, BOLT = 'mk18#0', 'mk18#6', 'mk18#7'
ART_OFFSET = {'mk18': (0, 0, 0)}
EMPTY_SLOTS = ['mk18#%d' % i for i in range(1, 6)]
GROUPS = ('body', 'mag', 'bolt')

BORE_Y = D.BORE_Y
RAIL_TOP = 87.4
UPPER_TOP = 79.0
PARTING = 23.5
UP_HALF = 24.0
LOW_HALF = 21.5
WELL_HALF = 16.5
WELL_Z = (124.0, 214.0)
HG_Z = (224.0, 556.0)
MUZZLE_Z = D.MUZZLE[2]


def F(pts, r, seg=1.5):
    return S.fillet_loop(np.asarray(pts, float), r, seg)


# ============================================================================================ upper receiver
def upper(ch):
    g = 'body'
    sec = [(UP_HALF, PARTING), (UP_HALF, 72), (18, UPPER_TOP), (-18, UPPER_TOP), (-UP_HALF, 72), (-UP_HALF, PARTING)]
    radii = [1.6, 2.6, 2.6, 2.6, 2.6, 1.6]
    # face 0 = right side (x +24) from y 23.5 up; face 4 = left side from y 72 down. s runs along each face's edge.
    cs = S._corners(S.ccw(np.array(sec, float)), radii)
    def face_s(face, y):   # s coordinate on a vertical side face for a given y
        a = cs[face][1]; return abs(y - a[1])
    port = S.rrect_loop(25.0, 92.0, 5.0, cx=face_s(0, 49.5), cy=154.0)          # y 37..62, z 108..200
    relief_r = S.rrect_loop(35.0, 124.0, 6.0, cx=face_s(0, 48.5), cy=16.0)       # y 31..66, z -46..78 (billet relief behind the port)
    slot = S.rrect_loop(13.0, 118.0, 4.0, cx=face_s(4, 63.0), cy=55.0)          # y 56.5..69.5, z -4..114
    flute_l = S.rrect_loop(20.0, 250.0, 6.0, cx=face_s(4, 40.0), cy=82.0)        # y 30..50, z -43..207 (long flute under the charger)
    S.zsolid(ch, 'upper', sec, radii, -58.0, 222.0, BODY, 'anod', g, b0=1.8, b1=1.4,
             face_holes={0: [dict(loop=port, depth=38.0, b=1.0, material='anod_in', floor_material='cavity'),
                             dict(loop=relief_r, depth=1.3, b=.8)],
                         4: [dict(loop=slot, depth=10.0, b=.9, material='anod_in', floor_material='cavity'),
                             dict(loop=flute_l, depth=1.3, b=.8)]},
             face_density={0: 1.5, 4: 1.5, 1: 1.0, 2: 1.0, 3: 1.0, 5: .55}, density=1.0)
    # top rail, cut as a comb: base 78.5..82.6, teeth to 87.4, 13 mm pitch
    rail(ch, 'rail.upper', -54.0, 219.0)
    # brass deflector: a raked wedge behind the port
    S.xplate(ch, 'deflector', F([(84, 60), (104, 56), (104, 73), (93, 73)], [3, 3, 3, 4]), UP_HALF - 1, UP_HALF + 7.0, BODY, 'anod', g,
             b_left=0, b_right=2.0, density=1.3)
    # chamber mouth on the front wall of the port cavity (seen when the bolt is back)
    S.disc(ch, 'chamber.face', (0, BORE_Y, 199.8), (0, 0, -1), 7.6, BODY, 'steel_in', g, r_in=4.6, density=.8)
    S.disc(ch, 'chamber.bore', (0, BORE_Y, 199.75), (0, 0, -1), 4.7, BODY, 'cavity', g, density=.5)
    # receiver ring: the boss the buffer tube screws into, behind the upper
    S.revolve(ch, 'ring', [(-71.5, 15.6), (-71.5, 18.6), (-70, 20.6), (-58, 20.6), (-58, 15.6)], (0, BORE_Y, 0), (0, 0, 1), BODY, 'anod', g, nseg=40, density=1.0)


def rail(ch, name, z0, z1, pitch=13.0, tooth=7.6, density=1.0):
    pts = [(z0, 78.5), (z1, 78.5)]
    # teeth from the front back
    zs = []
    z = z1
    while z - tooth > z0 + 1:
        zs.append((z - tooth, z)); z -= pitch
    top = []
    for k, (a, b) in enumerate(zs):
        top += [(b, RAIL_TOP), (a, RAIL_TOP)]
        nxt = zs[k + 1][1] if k + 1 < len(zs) else None
        if nxt is not None: top += [(a, 82.6), (nxt, 82.6)]
    if zs[-1][0] > z0 + .5: top += [(zs[-1][0], 82.6), (z0, 82.6)]
    loop = np.array(pts + top, float)
    loop = S.fillet_loop(loop, .7, seg=.6)
    S.xplate(ch, name, loop, -13.5, 13.5, BODY, 'rail', 'body', b_left=.6, b_right=.6, kind='chamfer', density=density, max_len=240)


# ============================================================================================ lower receiver
LOWER_SIDE = [(224, 23.5), (-58, 23.5), (-72, 18), (-82, 2), (-62, -8), (-30, -18), (-4, -24), (116, -24), (119, -62), (216, -62), (224, -44)]
LOWER_R = [3.2, 3.2, 6, 7, 10, 12, 4, 3, 3.4, 3.4, 4]


def lower(ch):
    g = 'body'; side = F(LOWER_SIDE, LOWER_R)
    skull_panel = F([(130, -52), (206, -52), (208, -5), (128, -5)], 7)
    for sgn, nm in ((1, 'right'), (-1, 'left')):
        x0, x1 = (WELL_HALF, LOW_HALF) if sgn > 0 else (-LOW_HALF, -WELL_HALF)
        pocket = [dict(loop=skull_panel, depth=.9, b=.6, floor_material='anod')]
        kw = dict(right=pocket) if sgn > 0 else dict(left=pocket)
        S.xplate(ch, 'lower.%s' % nm, side, x0, x1, BODY, 'anod', g, b_left=2.4 if sgn < 0 else .4, b_right=2.4 if sgn > 0 else .4,
                 density=1.6, rim_density=1.0, **kw)
    # the inner faces of the side skins line the well: dark
    for c in ch:
        if c.name in ('lower.right.c1', 'lower.left.c0'): c.material = 'anod_in'; c.density = .35
    core = F([(WELL_Z[0], 23.5), (-58, 23.5), (-72, 18), (-82, 2), (-62, -8), (-30, -18), (-4, -24), (116, -24), (119, -62), (WELL_Z[0], -62)],
             [0, 3.2, 6, 7, 10, 12, 4, 3, 0, 0])
    S.xplate(ch, 'lower.core', core, -WELL_HALF - .05, WELL_HALF + .05, BODY, 'anod', g, b_left=0, b_right=0, cap0=False, cap1=False, density=.5)
    for c in ch:
        if c.name.startswith('lower.core.rim'): c.material = 'anod'
    S.xplate(ch, 'lower.wellfront', F([(WELL_Z[1], -62), (224.5, -62), (224.5, 23.5), (WELL_Z[1], 23.5)], [0, 0, 0, 0]), -WELL_HALF - .05, WELL_HALF + .05,
             BODY, 'anod', g, b_left=0, b_right=0, cap0=False, cap1=False, density=.35)
    # flared well lip
    lip_out = F([(113, -27.5), (229, -27.5), (229, 27.5), (113, 27.5)], [9, 6, 6, 9])
    lip_in = S.rrect_loop(WELL_Z[1] - WELL_Z[0], 2 * WELL_HALF, 3, cx=(WELL_Z[0] + WELL_Z[1]) / 2, cy=0)
    S.yplate(ch, 'lower.lip', lip_out, -68.0, -56.0, BODY, 'anod', g, b_bottom=1.6, b_top=5.0, kind='chamfer', through=[dict(loop=lip_in, b=1.6)], density=1.1)
    for c in ch:
        if c.name.startswith('lower.lip.h0'): c.material = 'anod_in'
    # integral trigger guard
    guard = F([(36, -12), (40, -60), (58, -69), (112, -69), (124, -60), (124, -12)], [3, 10, 6, 8, 4, 3])
    ghole = F([(47, -21), (51, -54), (63, -60.5), (108, -60.5), (115, -54), (115, -21)], [2, 7, 4, 6, 3, 2])
    S.xplate(ch, 'guard', guard, -7.0, 7.0, BODY, 'anod', g, b_left=2.0, b_right=2.0, through=[dict(loop=ghole, b=1.4)], density=1.2)
    # trigger blade (pink)
    trig = F([(57, -14), (66, -14), (69, -27), (71, -40), (69, -52), (65, -57), (61, -55), (63, -44), (62, -30)], [1.6, 1.6, 6, 9, 6, 2.5, 2, 6, 4])
    S.xplate(ch, 'trigger', trig, -3.2, 3.2, BODY, 'pink', g, b_left=1.1, b_right=1.1, density=1.4)
    # pins: rear takedown, front pivot, trigger, hammer (heads both sides)
    for nm, z, y, r in (('pin.rear', -50.0, 11.0, 4.4), ('pin.front', 216.0, 13.0, 4.4), ('pin.trigger', 62.0, 2.0, 3.0), ('pin.hammer', 30.0, 5.0, 3.0)):
        for sgn in (1, -1):
            x = sgn * LOW_HALF
            S.revolve(ch, '%s.%+d' % (nm, sgn), [(-.6, 0), (-.6, r), (.7, r), (1.25, r * .8), (1.25, 0)], (x, y, z), (sgn, 0, 0), BODY, 'steel', g, nseg=20, density=1.2)
    # selector: hub and a lever pointing forward (left), small stub (right)
    S.xplate(ch, 'selector.l', F([(-6, 1), (2, -4), (24, -1), (25, 4), (6, 15), (-6, 13)], [5, 4, 3, 3, 6, 6]), -LOW_HALF - 3.0, -LOW_HALF + .3, BODY, 'control', g,
             b_left=1.0, b_right=0, density=1.4)
    S.xplate(ch, 'selector.r', F([(-5, 2), (8, 0), (10, 10), (-4, 14)], [4, 3, 3, 4]), LOW_HALF - .3, LOW_HALF + 2.2, BODY, 'control', g, b_left=0, b_right=.9, density=1.4)
    # bolt catch (left) and magazine catch with its fence (right, pink button)
    S.xplate(ch, 'boltcatch', F([(106, 2), (124, 4), (127, 20), (110, 19)], [3, 3, 4, 3]), -LOW_HALF - 2.4, -LOW_HALF + .3, BODY, 'control', g, b_left=.9, b_right=0, density=1.4)
    S.revolve(ch, 'magcatch.boss', [(-1, 0), (-1, 9.0), (.8, 9.0), (1.4, 8.2), (1.4, 0)], (LOW_HALF, 9.0, 140.0), (1, 0, 0), BODY, 'anod', g, nseg=32, density=1.4)
    S.revolve(ch, 'magcatch', [(0, 0), (0, 5.8), (4.0, 5.8), (4.8, 4.8), (4.8, 0)], (LOW_HALF, 9.0, 140.0), (1, 0, 0), BODY, 'pink', g, nseg=28, density=1.4)


# ============================================================================================ pistol grip
def grip(ch):
    """Raked grip: horizontal superellipse sections from inside the lower (y -6) to the base (y -152)."""
    y0, y1 = -6.0, -152.0
    def back(y): return -27.0 + .515 * (y + 20)          # backstrap, 27 degrees
    def front(y):
        base = 10.0 + .30 * (y + 30)
        shelf = 4.2 * np.exp(-((y + 68) / 6.5) ** 2) - 2.5 * np.exp(-((y + 50) / 9) ** 2) - 2.0 * np.exp(-((y + 92) / 12) ** 2)
        return base + shelf
    def halfw(y): return 17.2 + 2.4 * np.exp(-((y + 95) / 38) ** 2) + .8 * (y < -140) * np.clip((-140 - y) / 12, 0, 1)
    def sec(V, T):
        y = y0 + V * (y1 - y0); zb, zf = back(y), front(y); zc = (zb + zf) / 2; hd = (zf - zb) / 2
        a, b = S.superellipse(T, halfw(y), hd, 2.7)
        return np.stack([a, y + 0 * a, zc + b], -1)
    vs = np.r_[np.linspace(0, .08, 3)[:-1], np.linspace(.08, .97, 34), [.985, 1.0]]
    S.loft(ch, 'grip', sec, vs, BODY, 'grip', 'body', nu=40, density=1.15, cap0=False)


# ============================================================================================ buffer tube and stock
def stock(ch):
    g = 'body'
    S.revolve(ch, 'tube.hidden', [(-345, 0), (-345, 15.5), (-118, 15.5)], (0, BORE_Y, 0), (0, 0, 1), BODY, 'tube', g, nseg=24, density=.1)
    S.revolve(ch, 'tube', [(-118, 15.5), (-90, 15.5), (-90, 17.5), (-60, 17.5), (-60, 0)], (0, BORE_Y, 0), (0, 0, 1), BODY, 'tube', g, nseg=36, density=.8)
    S.revolve(ch, 'castlenut', [(-86, 15.6), (-86, 20.5), (-84.8, 21.5), (-75.2, 21.5), (-74, 20.5), (-74, 15.6)], (0, BORE_Y, 0), (0, 0, 1), BODY, 'steel_dark', g, nseg=36, density=.9)
    S.revolve(ch, 'endplate', [(-74, 15.6), (-74, 23.5), (-71, 23.5), (-71, 15.6)], (0, BORE_Y, 0), (0, 0, 1), BODY, 'steel_dark', g, nseg=36, density=.8)
    out = F([(-114, 36), (-114, 67), (-358, 70), (-371, 68), (-371, -92), (-356, -97), (-152, 25), (-128, 31)], [7, 7, 10, 7, 7, 8, 14, 7])
    # skeleton cut: its lower edge runs parallel to the stock's toe line, leaving a 22 mm strut
    hole = F([(-338, -60.5), (-338, 21), (-201, 21)], [12, 9, 11])
    pierce = S.circle_loop(3.6, -262.0, -27.0)
    cheek = [dict(loop=S.slot_loop(120, 16, -265.0, 45.0, 0), depth=2.0, b=.8)]
    S.xplate(ch, 'stock', out, -19.0, 19.0, BODY, 'stock', g, b_left=5.0, b_right=5.0, through=[dict(loop=hole, b=3.5), dict(loop=pierce, b=.8)],
             left=cheek, right=cheek, density=1.25, rim_density=.9)
    # rubber pad
    S.xplate(ch, 'buttpad', F([(-382, -97), (-369.5, -95), (-369.5, 68), (-382, 70)], [4.5, 4.5, 4.5, 4.5]), -20.5, 20.5, BODY, 'rubber', g, b_left=3.5, b_right=3.5, density=.9)
    # pyramid studs along the cheek spine (top face of the stock: y from 67 at the front to 70 at the back)
    for k, z in enumerate(np.linspace(-150, -330, 7)):
        y = 67 + (70 - 67) * (-114 - z) / (358 - 114)
        S.pyramid(ch, 'stud.top%d' % k, (0, y, z), (0, 1, 0), (1, 0, 0), 9.0, 5.0, BODY, 'stud', g, density=1.2)
    for sgn in (1, -1):   # two on each flank by the butt
        for k, y in enumerate((50.0, 30.0)):
            S.pyramid(ch, 'stud.side%+d.%d' % (sgn, k), (sgn * 19.0, y, -352.0), (sgn, 0, 0), (0, 1, 0), 7.5, 4.0, BODY, 'stud', g, density=1.2)
    safety_pin(ch)


def safety_pin(ch, z=-262.0, y_hole=-27.0, gap=20.0, r_wire=1.45):
    """A big steel safety pin pierced through the stock's strut: one leg through the hole, the other under the strut,
    the coil on the right, the clasp head on the left."""
    g = 'body'; ylo = y_hole - gap
    # leg through the hole (pin point side), leg under the strut, both along x
    xL, xR, rc = -31.0, 28.0, gap / 2
    S.revolve(ch, 'pin.leg1', [(0, 0), (0, r_wire), (xR - xL, r_wire), (xR - xL, 0)], (xL, y_hole, z), (1, 0, 0), BODY, 'pinsteel', g, nseg=10, density=.8)
    S.revolve(ch, 'pin.leg2', [(0, 0), (0, r_wire), (xR - xL, r_wire), (xR - xL, 0)], (xL, ylo, z), (1, 0, 0), BODY, 'pinsteel', g, nseg=10, density=.8)
    # coil: a loop and a half at the right end, a torus sweep in the x-y plane
    t = np.linspace(-np.pi / 2, np.pi / 2 + 2 * np.pi, 60)
    cy = (y_hole + ylo) / 2; path = np.stack([xR + rc * .9 * np.cos(t) * 0 + rc * np.cos(t), cy + rc * np.sin(t), z + np.linspace(-2.2, 2.2, len(t))], 1)
    path[:, 0] = xR + rc * np.cos(t)
    sec = np.stack([r_wire * np.cos(np.linspace(0, 2 * np.pi, 10)), r_wire * np.sin(np.linspace(0, 2 * np.pi, 10))], 1)
    ch.append(sweep3('pin.coil', path, sec, BODY, 'pinsteel', g))
    # clasp head: a folded steel cap over the left ends of both legs
    S.xplate(ch, 'pin.clasp', F([(z - 4.2, ylo - 3.2), (z + 4.2, ylo - 3.2), (z + 4.2, y_hole + 3.4), (z - 4.2, y_hole + 3.4)], 2.4), xL - 7, xL + 6, BODY, 'pinsteel', g,
             b_left=1.6, b_right=1.0, density=1.0)


def sweep3(name, path, sec, part, material, group, density=.8):
    """Tube of section `sec` (m,2) along a 3D path with a rotation-minimising frame."""
    path = np.asarray(path, float); tan = np.gradient(path, axis=0); tan /= np.linalg.norm(tan, axis=1, keepdims=True)
    n0 = np.cross(tan[0], [0, 0, 1.0]); n0 = n0 / np.linalg.norm(n0) if np.linalg.norm(n0) > 1e-6 else np.array([1.0, 0, 0]); N = [n0]
    for i in range(1, len(path)):
        v = N[-1] - tan[i] * (N[-1] @ tan[i]); N.append(v / np.linalg.norm(v))
    N = np.array(N); B = np.cross(tan, N); k = np.arange(len(path), dtype=float); j = np.arange(len(sec), dtype=float)
    def f(U, V):
        c = np.stack([np.interp(U, k, path[:, i]) for i in range(3)], -1); nn = np.stack([np.interp(U, k, N[:, i]) for i in range(3)], -1); bb = np.stack([np.interp(U, k, B[:, i]) for i in range(3)], -1)
        a = np.interp(V, j, sec[:, 0]); b = np.interp(V, j, sec[:, 1]); return c + nn * a[..., None] + bb * b[..., None]
    c = kit.surface(name, f, k, j, part, material, group, flip=False, density=density, wrap_v=True)
    cen = np.stack([np.interp(np.repeat(k, len(j)), k, path[:, i]) for i in range(3)], -1) * .001
    if (c.N * (c.P - cen)).sum() < 0: c = kit.surface(name, f, k, j, part, material, group, flip=True, density=density, wrap_v=True)
    return c


# ============================================================================================ handguard, barrel, muzzle
HG_POLY = [(18, 10), (30, 22), (30, 67), (19, 79), (-19, 79), (-30, 67), (-30, 22), (-18, 10)]


def handguard(ch):
    g = 'body'; z0, z1 = HG_Z
    side_slots = [S.slot_loop(44, 10.5, 20.6, z, 90) for z in (262, 314, 366, 418, 470, 522)]
    bottom_slots = [S.slot_loop(32, 8.5, 16.6, z, 90) for z in (288, 340, 392, 444, 496)]
    diag_slots = [S.slot_loop(20, 6.5, 6.9, z, 90) for z in (288, 340, 392, 444, 496)]
    vents = [S.circle_loop(3.0, 6.5, z, n=14) for z in np.arange(250, 545, 26)]
    S.polytube(ch, 'hg', HG_POLY, 3.5, z0, z1, 3.2, BODY, 'anod', 'anod_in', g,
               face_holes={1: side_slots, 5: side_slots, 7: bottom_slots, 0: diag_slots, 6: diag_slots, 2: vents, 4: vents},
               density=1.3, in_density=.25, end_bevel=2.6)
    for c in ch:
        if c.name.startswith('hg.') and ('.f0' in c.name or '.f6' in c.name or '.f7' in c.name or '.f2' in c.name or '.f4' in c.name): c.density = min(c.density, .9)
    rail(ch, 'rail.hg', z0 + 3, z1 - 3)
    # hand stop under the nose
    S.xplate(ch, 'handstop', F([(496, 11), (538, 11), (536, 1), (522, -5), (512, -4)], [3, 3, 4, 5, 6]), -9.0, 9.0, BODY, 'anod', g, b_left=2.2, b_right=2.2, density=1.1)
    # handguard clamp screws on the rear lower diagonals
    for sgn in (1, -1):
        for z in (236.0, 246.0):
            d = np.array([sgn * .707, -.707, 0]); p = np.array([sgn * 24.0, 16.0, z]) + d * 1.2
            S.revolve(ch, 'hg.screw%+d.%d' % (sgn, z), [(-.8, 0), (-.8, 3.1), (.6, 3.1), (1.0, 2.6), (1.0, 0)], p, d, BODY, 'steel_dark', g, nseg=16, density=1.0)
    # gas block and tube, seen through the slots
    S.zsolid(ch, 'gasblock', [(11, 34), (11, 60), (-11, 60), (-11, 34)], 2.5, 448.0, 476.0, BODY, 'steel_dark', g, b0=1, b1=1, density=.5)
    S.revolve(ch, 'gastube', [(0, 0), (0, 2.6), (228, 2.6), (228, 0)], (0, 63.0, 224.0), (0, 0, 1), BODY, 'steel_dark', g, nseg=10, density=.3)
    # barrel
    S.revolve(ch, 'barrel.hidden', [(205, 0), (205, 9.8), (226, 9.8), (226, 8.7), (552, 8.7)], (0, BORE_Y, 0), (0, 0, 1), BODY, 'barrel', g, nseg=24, density=.22)
    S.revolve(ch, 'barrel', [(552, 8.7), (629, 8.7), (629, 0)], (0, BORE_Y, 0), (0, 0, 1), BODY, 'barrel', g, nseg=32, density=.9)
    flash_hider(ch)


def flash_hider(ch):
    g = 'body'; zb = 624.0
    S.revolve(ch, 'fh.body', [(zb, 8.7), (zb + 2, 11.8), (634, 11.8), (635, 10.9), (637, 11.8), (643, 11.8), (644, 10.9), (646, 11.8), (651.5, 11.8), (651.5, 6.4), (640, 6.4)],
              (0, BORE_Y, 0), (0, 0, 1), BODY, 'muzzle', g, nseg=32, density=1.1)
    S.disc(ch, 'fh.boreend', (0, BORE_Y, 640.0), (0, 0, -1), 6.5, BODY, 'cavity', g, density=.4)
    for k in range(4):
        phi = np.radians(45 + 90 * k); u = np.array([np.cos(phi), np.sin(phi), 0]); w = np.array([-np.sin(phi), np.cos(phi), 0])
        outline = F([(-4.6, 648), (4.6, 648), (4.6, MUZZLE_Z + 2.5), (-4.6, MUZZLE_Z - 9.0)], [1.5, 1.5, 1.5, 1.5])
        S.plate(ch, 'fh.tine%d' % k, (0, BORE_Y, 0), w, (0, 0, 1), outline, 6.6, 12.0, BODY, 'muzzle', g, b0=.4, b1=1.1, density=1.1)


# ============================================================================================ magazine (mk18#6)
MAG_TOP, MAG_BOT = 19.5, -204.0


def mag_zc(y):
    return 170.0 + .0007 * np.maximum(0.0, -40.0 - y) ** 2


def magazine(ch):
    g = 'mag'
    def halfw(y):
        rib = sum(.85 * np.exp(-((y - yc) / 2.6) ** 2) for yc in np.arange(-92, -190, -16.5))
        return 14.6 + .6 * np.clip((-60 - y) / 40, 0, 1) + rib
    def halfd(y): return 41.5 + .5 * np.clip((-60 - y) / 60, 0, 1)
    def sec(V, T):
        y = MAG_TOP + V * (MAG_BOT - MAG_TOP); a, b = S.superellipse(T, halfw(y), halfd(y), 6.0)
        return np.stack([a, y + 0 * a, mag_zc(y) + b], -1)
    vs = np.unique(np.r_[np.linspace(0, 1, 70), [(-92 - k * 16.5 - MAG_TOP) / (MAG_BOT - MAG_TOP) + d for k in range(6) for d in (-.012, 0, .012)]])
    vs = vs[(vs >= 0) & (vs <= 1)]
    S.loft(ch, 'mag.body', sec, vs, MAG, 'polymer', g, nu=64, density=1.05, cap0=True, cap1=False, cap_material='follower')
    # baseplate (pink), following the curve's slope at the bottom
    zc = mag_zc(MAG_BOT); base = F([(zc - 45, MAG_BOT + 2), (zc + 47, MAG_BOT + 2), (zc + 51, MAG_BOT - 6), (zc + 47, MAG_BOT - 15), (zc - 45, MAG_BOT - 15), (zc - 48, MAG_BOT - 6)], [3, 3, 4, 4, 4, 4])
    S.xplate(ch, 'mag.base', base, -17.6, 17.6, MAG, 'pink', g, b_left=2.6, b_right=2.6, density=1.2,
             right=[dict(loop=S.rrect_loop(56, 5.5, 2.5, zc + 2, MAG_BOT - 6.5), depth=.9, b=.5)], left=[dict(loop=S.rrect_loop(56, 5.5, 2.5, zc + 2, MAG_BOT - 6.5), depth=.9, b=.5)])
    # feed lips (steel) and the top round
    for sgn in (1, -1):
        x0, x1 = (9.0, 14.6) if sgn > 0 else (-14.6, -9.0)
        S.xplate(ch, 'mag.lip%+d' % sgn, F([(131, MAG_TOP - 1.5), (196, MAG_TOP - 1.5), (190, 26.5), (134, 26.5)], [1, 2, 2, 1.5]), x0, x1, MAG, 'lips', g,
                 b_left=.7, b_right=.7, density=1.2)
    y_r = 24.0
    S.revolve(ch, 'round.case', [(132.5, 0), (132.5, 4.3), (133.5, 4.8), (135.5, 4.8), (136.5, 4.3), (138, 4.95), (171, 4.75), (176, 3.25), (181, 3.2)], (0, y_r, 0), (0, 0, 1), MAG, 'brass', g, nseg=28, density=1.1)
    S.revolve(ch, 'round.bullet', [(181, 3.2), (186, 3.2), (194, 2.6), (201, 1.5), (204.5, .4), (205, 0)], (0, y_r, 0), (0, 0, 1), MAG, 'copper', g, nseg=28, density=1.1)


# ============================================================================================ charging handle and carrier (mk18#7)
def bolt_group(ch):
    g = 'bolt'; cz, cy = D.CHARGING[2], D.CHARGING[1]
    knob = F([(cz - 11.5, cy - 8.5), (cz + 11.5, cy - 8.5), (cz + 12.5, cy + 8.5), (cz - 12.5, cy + 8.5)], [5, 5, 6, 6])
    grooves = [dict(loop=S.slot_loop(9, 1.8, cz + dz, cy, 90), depth=.9, b=.35) for dz in (-6, -2, 2, 6)]
    S.xplate(ch, 'knob', knob, -55.0, -31.0, BOLT, 'pink', g, b_left=3.2, b_right=1.2, density=1.5, left=grooves)
    S.xplate(ch, 'knob.stem', F([(cz - 6, cy - 3.6), (cz + 6, cy - 3.6), (cz + 6, cy + 3.6), (cz - 6, cy + 3.6)], 2.0), -32.0, -12.0, BOLT, 'steel', g, b_left=.6, b_right=.6, density=1.0)
    carrier = F([(40, 35.5), (207, 35.5), (207, 62.5), (40, 62.5)], 3.0)
    S.xplate(ch, 'carrier', carrier, -12.0, 13.5, BOLT, 'carrier', g, b_left=1.0, b_right=1.4, density=1.1,
             right=[dict(loop=S.rrect_loop(128, 3.6, 1.7, 130, 43), depth=1.4, b=.4, floor_material='carrier_dark'),
                    dict(loop=S.rrect_loop(128, 3.6, 1.7, 130, 55), depth=1.4, b=.4, floor_material='carrier_dark')])
    S.revolve(ch, 'bolthead', [(206, 0), (206, 8.6), (216, 8.6), (216.8, 8.0), (217.5, 6.0), (217.5, 0)], (0, BORE_Y, 0), (0, 0, 1), BOLT, 'carrier', g, nseg=24, density=1.0)


# ============================================================================================ texel budget
# One 2048 atlas holds the whole gun, so texels go where the paint is and where eyes land: the skull and web panels,
# the ribcage flanks, the stock, the pink touch points. Faces hidden under rails, inside the handguard and stock, and
# the walls of deep pockets get little. First match wins.
def _n(*prefixes): return lambda c: c.name.startswith(prefixes)


DENSITY = [
    (_n('lower.left.h0.floor', 'lower.right.h0.floor'), 2.6),
    (_n('lower.right.c1', 'lower.left.c0', 'lower.core', 'lower.wellfront'), .3),
    (_n('lower.right', 'lower.left'), 1.35),
    (_n('hg.f1', 'hg.f5'), 1.75), (_n('hg.f0', 'hg.f6'), 1.35), (_n('hg.f3', 'upper.f2'), .45), (_n('hg.in'), .18),
    (_n('upper.f0.p0', 'upper.f4.p0'), .4), (_n('upper.f0', 'upper.f4'), 1.25), (_n('upper.f1', 'upper.f3'), 1.0),
    (_n('gasblock', 'gastube'), .2), (_n('mag.base'), 1.0), (_n('carrier', 'bolthead'), .8), (_n('buttpad'), .55),
    (_n('knob'), 1.6), (_n('stock.c0', 'stock.c1'), 1.3), (_n('stock.rim'), .8), (_n('mag.body'), .95), (_n('grip'), 1.0),
]


# ============================================================================================ build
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

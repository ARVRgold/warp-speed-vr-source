"""HANGMAN (lever): an original lever-action rhythm rifle for Warp Speed, built as separate solids in model millimetres
(modelScales 1: model mm = world mm). Design: ~/ashfall/campaign/speed/weapons/lever/DESIGN.md. Datums: lever_datums.py.

Rebuilt for 0.3.0 around the gallows frame: the stock is a beam, a post and a brace in weathered timber with iron straps and
square bolts, and a small cracked bell hangs in the opening. Rope lashes the wrist and the fore-end, wraps the grip of the big
rear-hinged lever, and ends cut on the sling ring. Brass receiver with an engraved plate (a headsman's hood and two crows), a
browned octagonal barrel over a full-length tube magazine, open irons. There is no noose, on purpose. The support hand pulls the
rope grip ("sally" in the code) straight back, the game's rack gesture, and the lever swings back about its rear hinge pin.

Slots (lever.json parts Body, Body, Body, Magazine, Bolt, Bolt/Lever; all authored in model space, ART_OFFSET 0):
  lever#0 wood    gallows-frame stock and fore-end
  lever#1 metal   receiver walls and core, bronze side plates, hinge lugs and pin, trigger, tangs, barrel, bands, nose cap,
                  sights, butt plate, sling eye
  lever#2 soft    the cut rope end on the sling ring
  lever#3 Magazine  the detachable front length of the tube with its bell-crown cap (bounds centre = D.MAG_HOME)
  lever#4 Bolt    the bolt on top and the clapper hammer spur: slides back BoltTravel x D.BOLT_RATIO (R27LeverAction)
  lever#5 Bolt/Lever  the lever, its sally and the hemp whippings: turns about D.PIVOT by up to D.MAX_ANGLE (R27LeverAction)
"""
import numpy as np
from scipy.interpolate import PchipInterpolator
from fine import kit
from . import shapes as S
from . import lever_datums as D
from .gl40_model import rev, rod, torus

WOOD, METAL, SOFT, MAG, BOLT, LEVER = ('lever#%d' % i for i in range(6))
SLOTS = (WOOD, METAL, SOFT, MAG, BOLT, LEVER)
ART_OFFSET = {'lever': (0, 0, 0)}
EMPTY_SLOTS = []
BORE_Y = D.BORE_Y
MUZZLE_Z = D.MUZZLE[2]


def F(pts, r, seg=1.5):
    return S.fillet_loop(np.asarray(pts, float), r, seg)


def _u(v): v = np.asarray(v, float); return v / np.linalg.norm(v)


def closed(sec): return np.vstack([sec, sec[:1]])


def tube3(ch, name, path, r, part, material, group, n=8, density=.6, caps=True):
    rod(ch, name, path, r, part, material, group, n=n, density=density, caps=caps)


def crisp(rows):
    """Loft stations with a crisp edge at every row: each inner row twice (kit drops the empty triangles between them)."""
    return [r for i, r in enumerate(rows) for _ in range(1 if i in (0, len(rows) - 1) else 2)]


def ring_band(ch, name, sec, rows, part, material, group, nu=32, density=.7):
    """A strap round a section: rows of (z, grow in mm); sec(z, T, grow_mm) -> x, y arrays."""
    rows = crisp(rows); zz = np.array([r[0] for r in rows], float); gg = np.array([r[1] for r in rows], float); k = np.arange(len(rows), dtype=float)

    def f(U, V):
        z = np.interp(U, k, zz); g = np.interp(U, k, gg); a, y = sec(z, V, g); return np.stack([a, y, z + 0 * a], -1)
    ts = np.linspace(0, 1, nu + 1); c = kit.surface(name, f, k, ts, part, material, group, flip=False, density=density, wrap_v=True)
    P = c.P * 1000; cen = np.array([0.0, P[:, 1].mean(), P[:, 2].mean()])
    if (c.N * (P - cen) * (1, 1, 0)).sum() < 0: c = kit.surface(name, f, k, ts, part, material, group, flip=True, density=density, wrap_v=True)
    ch.append(c); return c


def hull_loop(points, r, n=26):
    """Taut rope centre line round the points: their hull pushed out by r, resampled to n points from the bottom, going round by the right."""
    from scipy.spatial import ConvexHull
    p = np.asarray(points, float); t = np.linspace(0, 2 * np.pi, 17)[:-1]; q = (p[:, None] + r * np.stack([np.cos(t), np.sin(t)], 1)[None]).reshape(-1, 2)
    h = q[ConvexHull(q).vertices]; lo = h[:, 1].min(); h = np.vstack([h, [[0.0, lo]]]); h = h[ConvexHull(h + 1e-9 * np.random.default_rng(1).normal(size=h.shape)).vertices] if False else h
    c = h.mean(0); ang = np.mod(np.arctan2(h[:, 0] - c[0], -(h[:, 1] - c[1])), 2 * np.pi); ang[-1] = 0.0; o = np.argsort(ang); h = h[o]; h = np.vstack([h, h[:1]])
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(h, axis=0), axis=1))]; u = np.linspace(0, s[-1], n + 1)[:-1]
    return np.stack([np.interp(u, s, h[:, 0]), np.interp(u, s, h[:, 1])], 1)


def lash(ch, name, loop0, loop1, z0, z1, turns, r, part, group, sides=6, density=1.0):
    """A rope lashing: `turns` turns of one rope wound from z0 to z1 round a section that changes from loop0 to loop1."""
    n = len(loop0); m = int(turns * n) + 1; k = np.arange(m) / n; f = k / turns; j = np.arange(m) % n
    xy = loop0[j] * (1 - f)[:, None] + loop1[j] * f[:, None]; path = np.c_[xy, z0 + (z1 - z0) * f]
    c0 = xy.mean(0)                                                                     # tuck both ends in under the turns
    for i in range(4): path[i, :2] += (c0 - path[i, :2]) * .34 * (4 - i) / 4; path[-1 - i, :2] += (c0 - path[-1 - i, :2]) * .34 * (4 - i) / 4
    cut = np.arange(0, m, 2 * n) if turns > 2 else np.array([0]); cut = [int(c) for c in cut if c < m - 2] + [m - 1]        # a chart for every two turns
    for q in range(len(cut) - 1): rod(ch, '%s.t%d' % (name, q), path[cut[q]:cut[q + 1] + 1], r, part, 'rope', group, n=sides + 1, density=density, caps=False)
    for e, (p, t) in enumerate(((path[0], path[0] - path[1]), (path[-1], path[-1] - path[-2]))): S.disc(ch, '%s.end%d' % (name, e), p, _u(t), r, part, 'rope', group, n=sides, density=density)


def bolt_head(ch, name, z, y, x, side, part=None, size=8.4, ang=20.0, group='iron'):
    """A square forged bolt head on a round washer, on a flank at |x|."""
    part = part or METAL
    rev(ch, name + '.w', [(-.3, size * .82), (.8, size * .80), (1.1, size * .70), (1.1, 0.0)], (side * x, y, z), (side, 0, 0), part, 'iron', group, nseg=12, density=.55)
    a = np.radians(ang + 45 + 90 * np.arange(4)); h = size * .5 * np.sqrt(2); lp = np.stack([z + h * np.cos(a), y + h * np.sin(a)], 1)
    x0, x1 = sorted((side * (x + .8), side * (x + 4.4))); S.xplate(ch, name + '.h', lp, x0, x1, part, 'iron', group, b_left=1.0 if side < 0 else 0.0, b_right=1.0 if side > 0 else 0.0, density=.55)


# ============================================================================================ receiver
REC_Z = (-40.0, 150.0)
REC_BOT, REC_TOP = -1.0, 70.0
WALL_X = (9.0, 17.0)                       # each wall from the bolt channel out to its outer face
CHANNEL_FLOOR = 32.0                       # the bolt rides on the core top between the walls
WALL = [(-40.0, REC_BOT), (150.0, REC_BOT), (150.0, 66.0), (146.0, REC_TOP), (-14.0, REC_TOP), (-40.0, 42.0)]
PLATE = [(-31.0, 5.0), (135.0, 5.0), (135.0, 63.0), (-7.0, 63.0), (-31.0, 40.0)]
PLATE_T = 2.2                              # the bronze side plate stands proud of the wall
SCREWS = ((-23.0, 13.0, 30), (127.5, 12.5, 75), (127.5, 55.5, 10), (0.0, 55.5, 120))        # z, y, slot angle
LUG = dict(z=(-44.0, -17.0), x=(6.9, 10.6))
TRIGGER = [(4.0, REC_BOT + .5), (15.0, REC_BOT + .5), (14.0, -10.0), (16.5, -21.0), (13.5, -26.0), (9.5, -22.5), (7.0, -11.0)]


def receiver(ch):
    g = 'body'
    wall = F(WALL, [3.0, 3.0, 3.0, 3.0, 8.0, 5.0])
    for side, (x0, x1) in (('r', WALL_X), ('l', (-WALL_X[1], -WALL_X[0]))):
        outer_left = side == 'l'
        S.xplate(ch, 'wall.' + side, wall, x0, x1, METAL, 'steel', g, b_left=1.6 if outer_left else .6, b_right=.6 if outer_left else 1.6, density=1.0)
    # the core under the channel and the chamber block that closes the channel's front
    core = F([(-40.0, REC_BOT), (140.0, REC_BOT), (140.0, CHANNEL_FLOOR), (-40.0, CHANNEL_FLOOR)], [0, 0, 0, 0])
    S.xplate(ch, 'core', core, -WALL_X[0] - .2, WALL_X[0] + .2, METAL, 'steel', g, b_left=0.0, b_right=0.0, density=.35)
    blk = F([(138.0, CHANNEL_FLOOR - 1.0), (150.0, CHANNEL_FLOOR - 1.0), (150.0, 66.0), (146.0, REC_TOP), (138.0, REC_TOP)], [0, 0, 2.0, 2.0, 0])
    S.xplate(ch, 'chamber', blk, -WALL_X[0] - .2, WALL_X[0] + .2, METAL, 'steel', g, b_left=0.0, b_right=0.0, density=.6)
    # strong cast-bronze side plates, proud of each wall
    plate = F(PLATE, [7.0, 7.0, 7.0, 12.0, 7.0], 1.2)
    S.xplate(ch, 'plate.r', plate, WALL_X[1] - .2, WALL_X[1] + PLATE_T, METAL, 'bronze', 'plate', b_left=0.0, b_right=1.0, density=1.0)
    S.xplate(ch, 'plate.l', plate, -WALL_X[1] - PLATE_T, -WALL_X[1] + .2, METAL, 'bronze', 'plate', b_left=1.0, b_right=0.0, density=1.0)
    for side in (1, -1):                       # slotted screws at the plate's corners
        for z, y, a in SCREWS:
            rev(ch, 'screw', [(-.2, 4.2), (.5, 4.2), (1.1, 3.4), (1.3, 0.0)], (side * (WALL_X[1] + PLATE_T - .2), y, z), (side, 0, 0), METAL, 'bronze', 'plate', nseg=12, density=1.4, kink=.8)
    # the lower tang: two lugs that carry the lever's rear hinge pin, the pin heads, and the trigger between them
    pz, py = D.PIVOT[2], D.PIVOT[1]
    lug = F([(LUG['z'][0], REC_BOT + .5), (LUG['z'][1], REC_BOT + .5), (LUG['z'][1], py - 4.0), (pz + 2.0, py - 11.0), (pz - 8.0, py - 10.0)], [0, 0, 5.0, 6.0, 5.0])
    for x0, x1 in (LUG['x'], (-LUG['x'][1], -LUG['x'][0])):
        S.xplate(ch, 'lug', lug, x0, x1, METAL, 'steel', g, b_left=.8, b_right=.8, density=.7)
    for sx in (1, -1):
        S.revolve(ch, 'pin', [(LUG['x'][1] - .4, 0.0), (LUG['x'][1] - .4, 4.6), (LUG['x'][1] + .6, 4.4), (LUG['x'][1] + 1.6, 3.2), (LUG['x'][1] + 1.9, 0.0)],
                  (0, py, pz), (sx, 0, 0), METAL, 'steel', g, nseg=16, density=.5)
    S.xplate(ch, 'trigger', F(TRIGGER, [0, 0, 3.0, 2.0, 1.6, 2.0, 3.0], 1.0), -3.0, 3.0, METAL, 'steel', g, b_left=1.0, b_right=1.0, density=.6)
    # upper tang strap on the wrist top behind the receiver (the bolt slides back over it)
    S.yplate(ch, 'tang', S.rrect_loop(56.0, 14.0, 6.0, cx=-66.0, cy=0.0), 28.5, CHANNEL_FLOOR - .6, METAL, 'steel', g, b_bottom=0.0, b_top=.6, density=.6)


# ============================================================================================ barrel, bands, sights
BARREL_Z = (150.0, MUZZLE_Z)
BARREL_A = 12.0                             # apothem of the octagon (24 mm across flats)
BAND_Z = (584.0, 597.0)


def octagon(apothem, cy=0.0):
    R = apothem / np.cos(np.pi / 8); a = np.pi / 8 + np.arange(8) * np.pi / 4
    return [(R * np.cos(t), cy + R * np.sin(t)) for t in a]


def barrel(ch):
    g = 'body'
    S.zsolid(ch, 'barrel', octagon(BARREL_A, BORE_Y), 1.4, BARREL_Z[0], BARREL_Z[1], METAL, 'barrel', g, b0=0.0, b1=1.0, density=.6)
    S.disc(ch, 'bore', (0, BORE_Y, MUZZLE_Z + .03), (0, 0, 1), 5.4, METAL, 'dark', g, density=.3)
    # the barrel band at the muzzle: it wraps the barrel and hooks over the tube's top (open below, so the tube clips up into it)
    ty, tr = D.TUBE_Y, D.TUBE_R + .6
    arc = [(tr * np.cos(t), ty + tr * np.sin(t)) for t in np.linspace(np.pi, 0, 13)]
    poly = [(15.0, ty - 5.0), (15.5, 56.0), (9.0, 64.5), (-9.0, 64.5), (-15.5, 56.0), (-15.0, ty - 5.0), (-tr, ty - 5.0)] + arc + [(tr, ty - 5.0)]
    radii = [2.0, 3.0, 3.0, 3.0, 3.0, 2.0, 0.0] + [0.0] * len(arc) + [0.0]
    S.zsolid(ch, 'band', poly, radii, BAND_Z[0], BAND_Z[1], METAL, 'steel', g, b0=.8, b1=.8, density=.8)
    S.revolve(ch, 'collar', [(417.0, D.TUBE_R - 1.0), (417.0, D.TUBE_R + .8), (424.0, D.TUBE_R + .8), (425.0, D.TUBE_R - .2), (425.0, D.TUBE_R - 3.0)],
              (0, D.TUBE_Y, 0), (0, 0, 1), METAL, 'steel', g, nseg=20, density=.5)


def sights(ch):
    g = 'body'; top = BORE_Y + BARREL_A; sy = D.SIGHT_Y
    # rear: a base block on the top flat and a leaf with a round-bottomed U notch (notch bottom = the sight line)
    S.xplate(ch, 'rs.base', F([(172.0, top - 2.0), (196.0, top - 2.0), (194.0, top + 4.0), (176.0, top + 4.0)], [0, 0, 1.5, 1.5]), -6.5, 6.5, METAL, 'steel', g,
             b_left=.8, b_right=.8, density=.7)
    nr = 3.2; nc = sy + nr
    arc = [(nr * np.cos(t), nc + nr * np.sin(t)) for t in np.linspace(0, -np.pi, 11)]
    leaf = [(-11.0, top), (11.0, top), (11.0, sy + 4.5), (9.5, sy + 6.0), (nr, sy + 6.0)] + arc + [(-nr, sy + 6.0), (-9.5, sy + 6.0), (-11.0, sy + 4.5)]
    lr = [1.0, 1.0, 1.0, 1.0, .6] + [0.0] * len(arc) + [.6, 1.0, 1.0]
    zr = D.REAR_SIGHT[2]
    S.zplate(ch, 'rs.leaf', S.fillet_loop(np.asarray(leaf, float), lr, .8), zr - 2.0, zr + 2.0, METAL, 'steel', g, b_rear=.5, b_front=.5, density=.9)
    # front: a ramp on the barrel, a blade, and a bronze bead whose top is the sight line
    zf = D.FRONT_SIGHT[2]
    S.xplate(ch, 'fs.ramp', F([(zf - 18.0, top - 2.0), (zf + 8.0, top - 2.0), (zf + 8.0, top + 4.0), (zf + 2.0, top + 7.5), (zf - 12.0, top + 2.5)], [0, 0, 1.5, 2.0, 3.0]),
             -4.5, 4.5, METAL, 'steel', g, b_left=.8, b_right=.8, density=.7)
    S.xplate(ch, 'fs.blade', F([(zf - 6.0, top + 2.0), (zf + 5.0, top + 2.0), (zf + 5.0, sy - 5.5), (zf + 1.5, sy - 2.6), (zf - 3.0, sy - 3.0), (zf - 6.0, sy - 8.0)],
             [0, 0, 1.0, 1.0, 1.0, 1.5], .8), -1.8, 1.8, METAL, 'steel', g, b_left=.5, b_right=.5, density=.8)
    br = 2.6; t = np.linspace(-np.pi / 2, np.pi / 2, 9)
    S.revolve(ch, 'fs.bead', [(br * np.sin(a), br * np.cos(a)) for a in t], (0, sy - br, zf), (0, 1, 0), METAL, 'bronze', g, nseg=14, density=.8, crisp=0.0)


# ============================================================================================ gallows timber: fore-end beam and frame stock
FORE_Z = (150.0, 404.0)
NOSE_Z = (404.0, 418.0)


def _fore_sec(z, T, grow=0.0):
    """The fore-end beam: squared timber at the receiver, its corners worn round where the hand holds it."""
    k = np.clip((z - FORE_Z[0]) / (FORE_Z[1] - FORE_Z[0]), 0, 1)
    hw = 17.0 - 1.4 * k; bot = 4.0 + 2.0 * k ** 2; top = 46.0
    cy = (top + bot) / 2; hb = (top - bot) / 2; n = 5.0 - 2.0 * np.clip((z - 290.0) / 40.0, 0, 1)
    a, b = S.superellipse(T, hw + grow, hb + grow, n)
    return a, cy + b


def fore(ch):
    zs = np.r_[150.0, 185.0, 220.0, 255.0, 290.0, 303.0, 317.0, 330.0, 355.0, 380.0, 404.0]

    def sec(V, T):
        z = np.interp(V, np.linspace(0, 1, len(zs)), zs); a, y = _fore_sec(z, T); return np.stack([a, y, z + 0 * a], -1)
    S.loft(ch, 'fore', sec, np.linspace(0, 1, len(zs)), WOOD, 'timber', 'wood', nu=36, density=1.0, cap0=False, cap1=False)
    ring_band(ch, 'nose', lambda z, T, g: _fore_sec(np.minimum(z, FORE_Z[1]), T, g), [(404.0, -.5), (404.0, .9), (405.0, 1.5), (416.5, 1.5), (418.0, .2), (418.0, -9.0)], METAL, 'iron', 'body', nu=32, density=.6)
    ring_band(ch, 'fband', _fore_sec, [(268.0, -.4), (268.0, 1.4), (269.0, 2.0), (282.0, 2.0), (283.0, 1.4), (283.0, -.4)], METAL, 'iron', 'body', nu=32, density=.7)
    for sd in (1, -1): bolt_head(ch, 'fbolt', 275.5, 24.0, 18.2, sd, ang=12.0 if sd > 0 else 33.0, size=7.6)
    # the rope that lashes barrel and beam together ahead of the receiver
    t = np.linspace(0, 1, 49)[:-1]; oc = np.array(octagon(BARREL_A, BORE_Y)); R = 3.1
    lp = [hull_loop(np.vstack([np.stack(_fore_sec(np.full(48, z), t), 1), oc]), R * .93, 34) for z in (206.0, 238.0)]
    lash(ch, 'flash', lp[0], lp[1], 208.0, 208.0 + 5 * 6.0, 5, R, SOFT, 'soft')


# The stock is a gallows on its side: the beam (comb and wrist), the post (butt) and the diagonal brace, with the bell hung in the frame.
STOCK = np.array([  # the beam: z, top, bottom, half width
    [-40.0, 30.0, -1.0, 15.0], [-70.0, 30.0, -4.0, 14.0], [-96.0, 31.0, -9.0, 14.0], [-122.0, 36.5, -9.5, 15.2],
    [-146.0, 42.0, -2.0, 16.6], [-172.0, 45.5, 6.0, 17.2], [-210.0, 46.0, 9.5, 17.4], [-334.0, 45.0, 9.5, 17.6]])
BUTT_Z = (-345.0, -334.0)
POST = dict(z=(-334.0, -304.0), y=(-106.0, 45.0), hw=17.9)
BRACE = dict(a=(-116.0, -9.5), b=(-306.0, -95.5), t=27.0, hw=16.2)       # lower edge from a to b, t mm thick above it
_st = [PchipInterpolator(STOCK[::-1, 0], STOCK[::-1, i]) for i in (1, 2, 3)]


def brace_low(z): (z0, y0), (z1, y1) = BRACE['a'], BRACE['b']; return y0 + (z - z0) * (y1 - y0) / (z1 - z0)


def brace_dir(): d = np.subtract(BRACE['b'], BRACE['a']); d = d / np.linalg.norm(d); return d, np.array([d[1], -d[0]])      # along (to the butt), up across


def belly(z):
    """The stock's lowest wood at z: the wrist, then the brace, then the post's foot."""
    z = np.asarray(z, float); b = _st[1](np.clip(z, -334.0, -40.0)); b = np.where(z < BRACE['a'][0], np.minimum(b, brace_low(z)), b); return np.where(z < POST['z'][1], POST['y'][0], b)


def stock_sec(z, T, grow=0.0):
    top, bot, hw = (f(np.clip(z, -334.0, -40.0)) for f in _st)
    n = 2.5 + 4.0 * np.clip((-z - 100.0) / 60.0, 0, 1); cy = (top + bot) / 2; hb = (top - bot) / 2
    a, b = S.superellipse(T, hw + grow, hb + grow, n)
    return a, cy + b


BELL = dict(z=-272.0, top=3.0, h=38.0, R=17.5)
BELL_PROF = [(0.0, 0.0), (.6, 5.6), (2.6, 8.6), (6.0, 10.0), (12.0, 10.6), (19.0, 11.4), (25.0, 12.7), (30.5, 14.9), (34.5, 17.0), (36.6, 17.5), (38.0, 16.6)]


def bell(ch):
    """The execution bell, hung from the beam on a forged staple; a rope stub tails off the clapper."""
    z, y0 = BELL['z'], BELL['top']; g = 'bell'
    rev(ch, 'bell.out', BELL_PROF, (0, y0, z), (0, -1, 0), METAL, 'bell', g, ref=(1, 0, 0), nseg=26, density=1.5, kink=.75)
    rev(ch, 'bell.in', [(38.0, 16.6), (36.0, 14.6), (30.0, 12.6), (20.0, 9.6), (8.0, 8.6), (4.0, 0.0)], (0, y0, z), (0, -1, 0), METAL, 'bellin', g, nseg=18, inward=True, density=.6)
    torus(ch, 'bell.ring', (0, y0 + 3.6, z), (1, 0, 0), 3.9, 1.5, METAL, 'bell', g, nR=16, nr=6, density=.6)
    u = np.linspace(0, np.pi, 9); st = np.stack([5.2 * np.cos(u), y0 + 4.6 - 3.6 * np.sin(u), z + 0 * u], 1); st = np.vstack([[5.2, 12.0, z], st, [-5.2, 12.0, z]])
    rod(ch, 'staple', st, 1.5, METAL, 'iron', g, n=6, density=.5, caps=False)
    rod(ch, 'clap.rod', [(0, y0 - 6.0, z), (0, y0 - 22.0, z), (0, y0 - 38.0, z)], 1.3, METAL, 'iron', g, n=6, density=.4, caps=False)
    t = np.linspace(-np.pi / 2, np.pi / 2, 8); rev(ch, 'clap.ball', [(4.6 * np.sin(q), 4.6 * np.cos(q)) for q in t], (0, y0 - 39.5, z), (0, -1, 0), METAL, 'iron', g, nseg=12, density=.6, kink=-1)


def _bar(cz, cy, L, w, ang, tip=5.0):
    """A forged strap outline in (z, y): a bar with spade ends, turned by ang degrees."""
    h, q = L / 2, w / 2; o = np.array([(-h, 0), (-h + tip, -q * 1.35), (-h + 2.2 * tip, -q * .8), (h - 2.2 * tip, -q * .8), (h - tip, -q * 1.35), (h, 0), (h - tip, q * 1.35), (h - 2.2 * tip, q * .8), (-h + 2.2 * tip, q * .8), (-h + tip, q * 1.35)])
    a = np.radians(ang); o = o @ np.array([[np.cos(a), np.sin(a)], [-np.sin(a), np.cos(a)]]) + (cz, cy); return S.fillet_loop(S.ccw(o), 1.6, 1.4)


def _strap_c(): d, up = brace_dir(); return np.array(BRACE['b']) + up * BRACE['t'] * .5 - d * 26.0, d


STAINS = [(-319.0, 28.0), (-254.0, 28.0), (-319.0, -36.0)] + [tuple(_strap_c()[0] + _strap_c()[1] * k) for k in (28.0, -26.0)]      # the stock's bolts, z and y


def strap_outlines():
    q, d = _strap_c(); return [_bar(-286.0, 28.0, 92.0, 12.0, 0.0), _bar(-319.0, -8.0, 84.0, 12.0, 90.0), _bar(q[0], q[1], 84.0, 12.0, np.degrees(np.arctan2(d[1], d[0])))]


def stock(ch):
    zs = np.r_[-334.0, -290.0, -250.0, -210.0, -190.0, -172.0, -158.0, -146.0, -134.0, -122.0, -108.0, -96.0, -84.0, -70.0, -55.0, -40.0]

    def sec(V, T):
        z = np.interp(V, np.linspace(0, 1, len(zs)), zs); a, y = stock_sec(z, T); return np.stack([a, y, z + 0 * a], -1)
    S.loft(ch, 'beam', sec, np.linspace(0, 1, len(zs)), WOOD, 'timber', 'wood', nu=40, density=1.0, cap0=False, cap1=False)
    # the post, let into the beam's end, and the brace, housed in both
    z0, z1 = POST['z']; y0, y1 = POST['y']
    S.xplate(ch, 'post', F([(z0, y0), (z1 - 6.0, y0), (z1, y0 + 8.0), (z1, y1 - 1.5), (z0, y1 - 1.5)], [0, 3.6, 3.6, 0, 0]), -POST['hw'], POST['hw'], WOOD, 'timber', 'wood', b_left=3.2, b_right=3.2, density=1.0)
    d, up = brace_dir(); a = np.array(BRACE['a'], float); b = np.array(BRACE['b'], float); t = BRACE['t']; b2 = b + d * 14.0
    S.xplate(ch, 'brace', F([a, b2, b2 + up * t, a + up * t + d * 22.0], [0, 0, 0, 0]), -BRACE['hw'], BRACE['hw'], WOOD, 'timber', 'wood', b_left=3.0, b_right=3.0, density=1.0)
    # brass butt plate
    S.zplate(ch, 'butt', S.rrect_loop(2 * POST['hw'] + 1.6, y1 - y0 + 1.4, 6.0, 0.0, (y0 + y1) / 2 - .3), BUTT_Z[0], BUTT_Z[1] + .3, METAL, 'bronze', 'body', b_rear=2.6, b_front=.4, density=.7)
    # forged straps over the joints, with square bolts
    for sd in (1, -1):
        for nm, lp, x in zip(('strap.a', 'strap.b', 'strap.c'), strap_outlines(), (17.8, 18.0, 17.5)):
            xs = sorted((sd * (x - .3), sd * (x + 1.7))); S.xplate(ch, nm, lp, xs[0], xs[1], METAL, 'iron', 'iron', b_left=.7 if sd < 0 else 0.0, b_right=.7 if sd > 0 else 0.0, density=.75)
        for i, (z, y) in enumerate(STAINS): bolt_head(ch, 'sbolt%d' % i, z, y, (19.4, 19.4, 19.6, 19.1, 19.1)[i], sd, ang=(17 + 37 * i + 20 * sd) % 90, size=8.4)
    # the wrist lashing: rope over beam and brace where they part
    T = np.linspace(0, 1, 49)[:-1]; R = 3.1; lp = []
    for z in (-124.0, -152.0):
        lo = brace_low(z); br = [(sx * (BRACE['hw'] - 2.0), lo + dy) for sx in (1, -1) for dy in (0.0, 22.0)] + [(sx * BRACE['hw'], lo + dy) for sx in (1, -1) for dy in (3.0, 20.0)]
        lp.append(hull_loop(np.vstack([np.stack(stock_sec(np.full(48, z), T), 1), br]), R * .93, 34))
    lash(ch, 'wlash', lp[0], lp[1], -124.0, -124.0 - 5 * 6.1, 5, R, SOFT, 'soft')
    bell(ch)


# ============================================================================================ sling ring and the cut rope
SLING = dict(z=-203.0, R=8.0, r=2.2)
LOWEST = -111.0                              # the offered magazine hangs from the lowest Body point: D.OFFER_DROP was measured with this


def sling(ch):
    z = SLING['z']; yb = float(belly(z)); R, r = SLING['R'], SLING['r']; cy = yb - R - 2.0
    rev(ch, 'eye.post', [(-3.0, 5.4), (1.6, 5.0), (2.4, 3.6), (4.6, 2.8), (5.2, 0.0)], (0, yb + 1.0, z), (0, -1, 0), METAL, 'iron', 'iron', nseg=12, density=.4)
    torus(ch, 'eye.ring', (0, cy, z), (1, 0, 0), R, r, METAL, 'iron', 'iron', nR=20, nr=8, density=.5)
    # a rope end hitched on the ring: three turns, then the tail, whipped and cut off square
    rr = 2.9; n = 12; th = np.arange(3 * n + 1) / n * 2 * np.pi; ry = cy - R
    p = np.stack([-5.6 + 11.2 * th / th[-1], ry + (r + rr) * np.cos(th), z + (r + rr) * np.sin(th)], 1); rod(ch, 'hitch', p, rr, SOFT, 'rope', 'soft', n=6, density=1.1)
    top = ry - r - rr; yy = np.linspace(top, LOWEST, 7); f = (yy - top) / (LOWEST - top)
    rod(ch, 'tail', np.stack([1.2 * np.sin(2.6 * f), yy, z - 5.0 * f ** 1.6], 1), rr * 1.12, SOFT, 'rope', 'soft', n=8, density=1.2)
    c = np.stack([1.2 * np.sin(2.6 * .62), top + (LOWEST - top) * .62, z - 5.0 * .62 ** 1.6]); rev(ch, 'tail.whip', [(-4.0, 3.2), (-3.6, 4.1), (3.6, 4.1), (4.0, 3.2)], c, (.06, -1, -.2), SOFT, 'twine', 'soft', nseg=12, density=1.6)


# ============================================================================================ the magazine: front tube and bell-crown cap
def magazine(ch):
    g = 'mag'; ty, tr = D.TUBE_Y, D.TUBE_R; z0, z1 = D.MAG_Z
    S.revolve(ch, 'mag.tube', [(z0, 0.0), (z0, tr - 1.2), (z0 + 1.2, tr), (598.0, tr)], (0, ty, 0), (0, 0, 1), MAG, 'tube', g, nseg=24, density=.9, ref=(1, 0, 0))
    crown = [(597.5, tr - .3), (598.0, tr + .6), (600.0, D.CAP_R - .4), (602.5, D.CAP_R), (606.0, D.CAP_R - .4), (609.0, 11.4), (611.5, 9.6),
             (613.5, 7.2), (615.0, 4.6), (z1, 1.6), (z1, 0.0)]
    S.revolve(ch, 'mag.crown', crown, (0, ty, 0), (0, 0, 1), MAG, 'crown', g, nseg=28, density=1.6, ref=(1, 0, 0), crisp=0.0)


# ============================================================================================ the bolt and the clapper hammer spur (Bolt)
BOLT_Z = (-16.0, 137.0)


def bolt(ch):
    g = 'action'; hx = WALL_X[0] - .4
    S.zsolid(ch, 'bolt', [(hx, CHANNEL_FLOOR + .5), (hx, 66.0), (5.0, REC_TOP), (-5.0, REC_TOP), (-hx, 66.0), (-hx, CHANNEL_FLOOR + .5)],
             [2.0, 3.0, 3.0, 3.0, 3.0, 2.0], BOLT_Z[0], BOLT_Z[1], BOLT, 'bolt', g, b0=1.0, b1=1.0, density=.8)
    spur = F([(-14.0, 60.0), (-4.0, 60.0), (-4.0, 66.0), (-11.0, REC_TOP + .5), (-24.0, 73.0), (-27.5, 70.5), (-24.0, 67.5), (-15.0, 66.5)],
             [0, 0, 1.0, 3.0, 2.0, 1.5, 2.0, 3.0], 1.0)
    S.xplate(ch, 'spur', spur, -2.8, 2.8, BOLT, 'hammer', g, b_left=1.0, b_right=1.0, density=1.0)
    br = 3.7; t = np.linspace(-np.pi / 2, np.pi / 2, 9)
    S.revolve(ch, 'spur.ball', [(br * np.sin(a), br * np.cos(a)) for a in t], (0, 71.0, -28.0), (0, 0, -1), BOLT, 'hammer', g, nseg=14, density=.9, crisp=0.0)


# ============================================================================================ the lever, its sally and hemp whippings (Bolt/Lever)
LEVER_X = 6.5
SALLY = dict(z=(-6.0, 52.0), y=-98.0, r=11.0)
RING_HOLE = dict(cz=25.0, cy=-68.0, length=108.0, width=48.0)
WEB_HOLE = dict(cz=41.0, cy=-20.0, r=4.4)


def lever_outline():
    pz, py = D.PIVOT[2], D.PIVOT[1]; rh = 9.0
    arc = [(pz + rh * np.cos(t), py + rh * np.sin(t)) for t in np.radians(np.linspace(85, 180, 7))]
    pts = arc + [(-41.0, -104.0), (91.0, -104.0), (91.0, -50.0), (58.0, -30.0), (46.0, -2.5), (30.0, -2.5), (30.0, -32.0), (-13.0, -32.0), (-13.0, -2.5)]
    radii = [0.0] * len(arc) + [35.0, 35.0, 18.0, 16.0, 5.0, 4.0, 7.0, 7.0, 4.0]
    return S.fillet_loop(np.asarray(pts, float), radii, 1.2)


LEVER_LOOP = lever_outline()


def lever(ch):
    g = 'lever'
    hole = S.slot_loop(RING_HOLE['length'], RING_HOLE['width'], RING_HOLE['cz'], RING_HOLE['cy'], 0.0, seg=1.2)
    web = S.circle_loop(WEB_HOLE['r'], WEB_HOLE['cz'], WEB_HOLE['cy'], seg=1.2)       # a rope-guide eye through the front web
    S.xplate(ch, 'lever', lever_outline(), -LEVER_X, LEVER_X, LEVER, 'lever', g, b_left=3.0, b_right=3.0, density=1.0,
             through=[dict(loop=hole, b=2.6), dict(loop=web, b=1.6)])
    # the grip: hemp rope wound round the ring's bottom bar (its bounds centre is where the hand closes), twine whipping at each end
    z0, z1 = SALLY['z']; yc = SALLY['y']; rr = 3.0; R = SALLY['r'] - rr; turns = 9; n = 14; th = np.arange(turns * n + 1) / n * 2 * np.pi
    zz = z0 + rr + (z1 - z0 - 2 * rr) * th / th[-1]; rod(ch, 'sally', np.stack([R * np.sin(th), yc + R * np.cos(th), zz], 1), rr, LEVER, 'rope', g, n=6, density=1.0)
    for nm, za, zb in (('whip.r', z0 - 5.5, z0 + 4.8), ('whip.f', z1 - 4.8, z1 + 5.5)):
        rev(ch, nm, [(za, 7.0), (za + .4, 10.8), (za + 1.4, 11.5), (zb - 1.4, 11.5), (zb - .4, 10.8), (zb, 7.0)], (0, yc, 0), (0, 0, 1), LEVER, 'twine', g, nseg=18, density=1.4, ref=(1, 0, 0), kink=.8)


# ============================================================================================ texel budget and build
def _n(*prefixes): return lambda c: c.name.startswith(prefixes)


DENSITY = [
    (_n('core', 'chamber.c', 'bore'), .25), (_n('chamber'), .5),
    (_n('wall.r.c0', 'wall.l.c1'), .2),                       # the walls' inner (channel) faces
    (_n('wall'), .9),
    (_n('plate.r.c0', 'plate.l.c1'), 2.3), (_n('plate'), .6),  # the bronze side plates' outer faces carry the method lines and the bell
    (_n('lug', 'pin', 'trigger', 'tang'), .6),
    (_n('barrel.f1', 'barrel.f0', 'barrel.f2'), .75), (_n('barrel'), .55), (_n('band', 'collar'), .7), (_n('nose'), .7),
    (_n('rs.', 'fs.'), .8),
    (_n('fore'), 1.1), (_n('beam'), 1.1), (_n('post', 'brace'), 1.05), (_n('butt'), .7),
    (_n('bell.out'), 1.5), (_n('bell.in', 'clap', 'staple'), .5), (_n('strap', 'sbolt', 'fbolt', 'fband'), .8), (_n('screw'), 1.3),
    (_n('wlash', 'flash', 'hitch', 'tail'), 1.0), (_n('eye'), .4),
    (_n('mag.crown'), 1.6), (_n('mag'), .9),
    (_n('spur'), 1.1), (_n('bolt'), .8),
    (_n('sally'), 1.0), (_n('whip'), 1.4), (_n('lever'), 1.05),
]


def build():
    ch = []
    receiver(ch); barrel(ch); sights(ch); fore(ch); stock(ch); sling(ch); magazine(ch); bolt(ch); lever(ch)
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

"""CX4 HOWL: an original CX4-class pistol-calibre carbine for Warp Speed, built as clean separate solids (millimetres,
model space). Design: ~/ashfall/campaign/speed/weapons/cx4/DESIGN.md. Datums: cx4_datums.py.

Slots (the game's cx4.json parts Body, Magazine, SourceBarrelExtension, Bolt):
  body    (cx4#0)  the long smooth upper (receiver and forend in one moulding: port, charging slot, side panels), top,
                   side and bottom rails, sight ears, trigger housing and guard, the pistol grip with its magazine well,
                   the one-piece thumbhole stock (comb, butt, lower bar) with its wool wrap, butt pad, controls
  mag     (cx4#1)  the complete straight pistol magazine (the game copies it into the offered and held magazine)
  barrel  (cx4#2)  barrel nut, barrel and muzzle device out of the forend's nose (static)
  bolt    (cx4#3)  charging knob and stem in the left slot, the operating arm behind it and the bolt seen in the
                   right port: moves back with BoltTravel (rack), so the port opens on the chamber and the top round
"""
import numpy as np
from fine import kit
from . import shapes as S
from . import cx4_datums as D
from .mk18_model import sweep3

BODY, MAG, BARREL, BOLT = 'cx4#0', 'cx4#1', 'cx4#2', 'cx4#3'
ART_OFFSET = {'cx4': (0, 0, 0)}
EMPTY_SLOTS = []
GROUPS = ('body', 'mag', 'bolt')

BORE_Y = D.BORE_Y
MUZZLE_Z = D.MUZZLE[2]


def F(pts, r, seg=1.5):
    return S.fillet_loop(np.asarray(pts, float), r, seg)


def _u(v): v = np.asarray(v, float); return v / np.linalg.norm(v)


def smoothstep(a, b, x):
    t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


# ============================================================================================ magazine axis
# straight, leaning back MAG_T (bottom toward the stock), through the game's magazine home: the source's own feed
# axis (0, -.978, -.209) = 12.0 degrees, so the offered magazine slides in on the line the game already uses
MAG_T = .2133
MAG_COS = 1 / np.sqrt(1 + MAG_T ** 2)
MAG_HW, MAG_HD = 11.0, 21.0          # magazine body half width (x) and half depth (perpendicular to its axis)
MAG_DZ = MAG_HD / MAG_COS            # half depth of a horizontal slice (z)
WELL_C = 1.5                         # clearance round the magazine in the well


def mag_zc(y):
    return D.MAG_HOME[2] + MAG_T * (np.asarray(y, float) - D.MAG_HOME[1])


# ============================================================================================ the upper
# two tones: a polymer SHELL (receiver sides and forend in one moulding, y 12..56) and the dark aluminium receiver
# TUBE riding on it (y 50..88) with the top rail and the charging slot; the stock's comb flows back from the tube
UP_Z = (-45.0, 478.0)
UP_BOT, UP_TOP, UHW = 12.0, 56.0, 22.0
SEC = [(17.0, UP_BOT), (UHW, 19.0), (UHW, 52.0), (19.0, UP_TOP), (-19.0, UP_TOP), (-UHW, 52.0), (-UHW, 19.0), (-17.0, UP_BOT)]
SEC_R = [4.0, 4.0, 4.0, 4.0, 4.0, 4.0, 4.0, 4.0]
TUBE_Z = (-62.0, 476.0)
TUBE_BOT, TUBE_TOP, THW = 50.0, 88.0, 17.5
TUBE = [(THW, TUBE_BOT), (THW, 79.0), (11.0, TUBE_TOP), (-11.0, TUBE_TOP), (-THW, 79.0), (-THW, TUBE_BOT)]
TUBE_R = [5.5, 6.0, 5.5, 5.5, 6.0, 5.5]
PORT = dict(z=(4.0, 60.0), y=(26.0, 49.0))
SLOT = dict(z=(-2.0, 110.0), y=(58.0, 70.0))
PANEL = dict(z=(178.0, 458.0), y=(27.0, 47.0))
RAIL_TOP = 96.5
RAIL_Z = (-38.0, 262.0)


def _face_s(poly, radii, face, v, axis=1):
    """Distance along zsolid face `face` (from its start tangent point) of coordinate v on `axis`."""
    cs = S._corners(S.ccw(np.array(poly, float)), radii); return abs(v - cs[face][1][axis])


def upper(ch):
    """The long smooth upper. Shell: receiver sides and forend in one polymer moulding with rounded long edges, the
    ejection port on the right, a long recessed panel on each side of the forend (the side rails sit at its front),
    the magazine well's top opening underneath. Tube: the dark receiver riding on the shell from the stock's comb to
    the nose, its left side slotted for the charging knob, the top rail on it."""
    g = 'body'
    cy = lambda lo, hi: (lo + hi) / 2  # noqa: E731
    port = S.rrect_loop(PORT['y'][1] - PORT['y'][0], PORT['z'][1] - PORT['z'][0], 3.0, cx=_face_s(SEC, SEC_R, 1, cy(*PORT['y'])), cy=cy(*PORT['z']))
    panel = lambda face: S.rrect_loop(PANEL['y'][1] - PANEL['y'][0], PANEL['z'][1] - PANEL['z'][0], 8.0,  # noqa: E731
                                      cx=_face_s(SEC, SEC_R, face, cy(*PANEL['y'])), cy=cy(*PANEL['z']))
    zc = float(mag_zc(UP_BOT)); well = S.rrect_loop(2 * (MAG_HW + WELL_C), 2 * (MAG_DZ + WELL_C) + 6.0, 5.0, cx=_face_s(SEC, SEC_R, 7, 0.0, 0), cy=zc - 2.0)
    S.zsolid(ch, 'up', SEC, SEC_R, UP_Z[0], UP_Z[1], BODY, 'poly', g, b0=3.5, b1=3.5,
             face_holes={1: [dict(loop=port, depth=UHW, b=1.2, material='poly_in', floor_material='cavity'), dict(loop=panel(1), depth=1.4, b=1.0)],
                         5: [dict(loop=panel(5), depth=1.4, b=1.0)],
                         7: [dict(loop=well, depth=20.0, b=.8, material='poly_in', floor_material='cavity')]},
             density=1.0)
    slot = S.rrect_loop(SLOT['y'][1] - SLOT['y'][0], SLOT['z'][1] - SLOT['z'][0], 5.5, cx=_face_s(TUBE, TUBE_R, 4, cy(*SLOT['y'])), cy=cy(*SLOT['z']))
    S.zsolid(ch, 'tube', TUBE, TUBE_R, TUBE_Z[0], TUBE_Z[1], BODY, 'alu', g, b0=5.0, b1=3.0,
             face_holes={4: [dict(loop=slot, depth=11.5, b=1.0, material='alu_in', floor_material='cavity')]}, density=1.0)
    # the nose: a slightly smaller moulded cap that rounds the forend off round the barrel nut
    nose = [(13.0, 15.0), (19.0, 21.0), (19.0, 49.0), (16.0, 53.0), (-16.0, 53.0), (-19.0, 49.0), (-19.0, 21.0), (-13.0, 15.0)]
    S.zsolid(ch, 'nose', nose, [4.5, 4.5, 4.5, 4.5, 4.5, 4.5, 4.5, 4.5], UP_Z[1] - 4.0, UP_Z[1] + 9.0, BODY, 'poly', g, b0=0.0, b1=4.0, cap0=False, density=1.0)
    # chamber mouth on the port's front wall (seen with the bolt back)
    zf = PORT['z'][1]
    S.disc(ch, 'chamber.face', (0, BORE_Y, zf - .3), (0, 0, -1), 9.5, BODY, 'steel_in', g, r_in=5.4, density=.8)
    S.disc(ch, 'chamber.bore', (0, BORE_Y, zf - .35), (0, 0, -1), 5.5, BODY, 'cavity', g, density=.4)
    # case deflector bump behind the port
    S.xplate(ch, 'deflector', F([(-24.0, 30.0), (-6.0, 30.0), (-4.0, 49.0), (-14.0, 51.0)], [3.0, 3.0, 4.0, 5.0]), UHW - .6, UHW + 3.2, BODY, 'poly', g,
             b_left=0, b_right=1.6, density=1.1)


def comb_loop(z0, z1, base, top, pitch=11.7, slot=6.2, depth=3.0, end=3.5):
    """Picatinny comb outline in (z, h): a solid strip from h = base to top - depth with teeth to h = top."""
    teeth = []; z = z1 - end
    while z - (pitch - slot) >= z0 + end - 1e-6: teeth.append((z - (pitch - slot), z)); z -= pitch
    pts = [(z0, base), (z1, base), (z1, top - depth)]
    for a, b in teeth:
        pts += [(b, top - depth), (b, top), (a, top), (a, top - depth)]
    pts += [(z0, top - depth)]
    return S.fillet_loop(np.array(pts, float), 1.1, seg=.5)


SIDE_RAIL_Y = 37.0


def rails(ch):
    g = 'body'
    S.xplate(ch, 'rail.top', comb_loop(RAIL_Z[0], RAIL_Z[1], TUBE_TOP - 1.0, RAIL_TOP), -12.3, 12.3, BODY, 'rail', g, b_left=.8, b_right=.8, kind='chamfer', density=1.0)
    floor = UHW - 1.4
    for sgn, nm in ((1, 'r'), (-1, 'l')):
        loop = comb_loop(392.0, 452.0, floor - .5, floor + 7.0)
        S.plate(ch, 'rail.%s' % nm, (0, SIDE_RAIL_Y, 0), (0, 0, 1), (sgn, 0, 0), loop, -7.5, 7.5, BODY, 'rail', g, b0=.7, b1=.7, kind='chamfer', density=1.0)
    S.plate(ch, 'rail.b', (0, 0, 0), (0, 0, 1), (0, -1, 0), comb_loop(342.0, 452.0, -UP_BOT - .5, -UP_BOT + 8.5), -11.0, 11.0, BODY, 'rail', g,
            b0=.7, b1=.7, kind='chamfer', density=1.0)


# fork sights: a tapered post whose top splits into two prongs that cradle the game's luminous ring / dot from below
PRONG_X = (6.5, 12.5)           # prong inner / outer |x|: under the ring (r 16), clear of the sight line at x 0
PRONG_TOP = 141.0               # rear ring bottom 144, dot quad bottom 142.4


def _fork(ch, name, z0, z1, base_y, base_hw, split_y, material, top_len, b=1.0):
    """Side-view tapered post from base_y (z0..z1 long) to split_y, then two prongs to PRONG_TOP top_len long."""
    g = 'body'; zc = (z0 + z1) / 2; hl = (z1 - z0) / 2; tl = top_len / 2
    post = F([(z0, base_y), (z1, base_y), (zc + tl + 3.0, split_y + 4.0), (zc - tl - 3.0, split_y + 4.0)], [1.0, 1.0, 3.0, 3.0])
    S.xplate(ch, name, post, -base_hw, base_hw, BODY, material, g, b_left=b, b_right=b, density=1.1)
    prong = F([(zc - tl - 2.0, split_y), (zc + tl + 2.0, split_y), (zc + tl, PRONG_TOP - 2.0), (zc + tl - 2.5, PRONG_TOP), (zc - tl + 2.5, PRONG_TOP),
               (zc - tl, PRONG_TOP - 2.0)], [0, 0, 1.6, 1.4, 1.4, 1.6], seg=.8)
    for sgn, nm in ((1, 'r'), (-1, 'l')):
        x0, x1 = sorted((sgn * PRONG_X[0], sgn * PRONG_X[1]))
        S.xplate(ch, '%s.%s' % (name, nm), prong, x0, x1, BODY, material, g, b_left=.8, b_right=.8, density=1.1)


def sights(ch):
    """Fork sights for the game's floating ring sight: a rail-clamped rear post and a front post on the tube's nose,
    each splitting into two prongs that cradle the runtime ring (rear) and R5 dot (front) from just below. The rings
    and dot are drawn by the runtime; the prongs stay outside the sight window."""
    rz = D.RING_REAR[2]; fz = D.DOT[2]
    _fork(ch, 'rs', rz - 16.0, rz + 16.0, RAIL_TOP - 4.0, 13.0, 124.0, 'steel_dark', 10.0)
    _fork(ch, 'fs', fz - 22.0, fz + 14.0, TUBE_TOP - 4.0, 12.5, 122.0, 'alu', 9.0)


def barrel(ch):
    g = 'body'; z0 = UP_Z[1] + 9.0
    S.revolve(ch, 'barrel.nut', [(z0 - 4.0, 15.5), (z0 + 9.0, 15.5), (z0 + 10.5, 14.0), (z0 + 10.5, 0)], (0, BORE_Y, 0), (0, 0, 1), BARREL, 'steel_dark', g, nseg=30, density=1.1)
    S.revolve(ch, 'barrel', [(z0 + 9.0, 9.4), (592.0, 9.4)], (0, BORE_Y, 0), (0, 0, 1), BARREL, 'barrel', g, nseg=28, density=1.0)
    S.revolve(ch, 'muzzle', [(591.0, 9.4), (592.2, 12.0), (618.6, 12.0), (MUZZLE_Z, 10.8), (MUZZLE_Z, 6.4), (612.0, 5.7)], (0, BORE_Y, 0), (0, 0, 1), BARREL, 'muzzle', g,
              nseg=30, density=1.2)
    S.disc(ch, 'muzzle.bore', (0, BORE_Y, 612.0), (0, 0, 1), 5.8, BARREL, 'cavity', g, density=.4)


# ============================================================================================ grip
GRIP_Y = (18.0, -152.0)
FINGER_Y = (-72.0, -100.0, -128.0)


def grip_front(y):
    y = np.asarray(y, float); ridges = sum(np.exp(-((y - yk) / 6.5) ** 2) for yk in FINGER_Y)
    return mag_zc(y) + MAG_DZ + WELL_C + 8.5 + 2.6 * ridges + 2.5 * np.clip((-140 - y) / 12, 0, 1) ** 2


def grip_back(y):
    y = np.asarray(y, float)
    return (mag_zc(y) - MAG_DZ - WELL_C - 24.0 - 3.0 * np.exp(-((y + 75) / 30) ** 2) - 14.0 * smoothstep(-108, -150, y) ** 1.6
            - 8.0 * smoothstep(-8, 16, y))


def grip_halfw(y):
    y = np.asarray(y, float); return 18.4 + 1.0 * np.exp(-((y + 75) / 35) ** 2) + 1.6 * smoothstep(-122, -152, y)


def _grip_sec(y, T, roll=True):
    y1 = GRIP_Y[1]; zb, zf = grip_back(y), grip_front(y); zc = (zb + zf) / 2; hd = (zf - zb) / 2
    sh = 1.0
    if roll:
        e = np.clip((y - y1) / 5.0, 0, 1); sh = 1 - .1 * (1 - np.sqrt(1 - (1 - e) ** 2))
    a, b = S.superellipse(T, grip_halfw(y), hd, 3.2 + .8 * smoothstep(-90, -50, y))
    return a * sh, zc + b * sh


def _well_loop(y, n=48, extra=WELL_C, r=6.0):
    """Horizontal slice (x, z) of the magazine well at height y: a rounded rectangle round the tilted magazine."""
    loop = S.rrect_loop(2 * (MAG_HW + extra), 2 * (MAG_DZ + extra), r, cx=0.0, cy=float(mag_zc(y)), seg=1.2)
    return loop


def grip(ch):
    """Pistol grip raked back with the magazine: three finger ridges on the front strap, a palm swell, a deep
    backstrap that sweeps back at its heel into the stock's lower bar; the magazine well opens in its base."""
    y0, y1 = GRIP_Y

    def sec(V, T):
        y = y0 + V * (y1 - y0); a, z = _grip_sec(y, T)
        return np.stack([a, y + 0 * a, z], -1)
    vs = np.r_[np.linspace(0, .95, 30), np.linspace(.95, 1.0, 6)[1:]]
    S.loft(ch, 'grip', sec, vs, BODY, 'grip', 'body', nu=40, density=1.2, cap0=False, cap1=False)
    # the base: an annulus between the rolled outer edge and the well opening
    t = np.linspace(0, 1, 81)[:-1]; a, z = _grip_sec(y1, t); outer = np.stack([a, z], 1)
    hole = _well_loop(y1)
    ch.append(kit.planar('grip.base', (0, y1, 0), (1, 0, 0), (0, 0, 1), S.ccw(outer), BODY, 'poly', 'body', holes=[hole], density=1.0))
    # the well's walls, from the base up into the receiver's well pocket (inward normals)
    ys = np.linspace(y1, UP_BOT + 6.0, 10); m = len(_well_loop(0.0)); kk = np.arange(m + 1, dtype=float)

    def wf(U, V):
        y = np.interp(U, np.arange(len(ys), dtype=float), ys); P = np.zeros(U.shape + (3,))
        base = _well_loop(0.0); base = np.vstack([base, base[:1]])
        x = np.interp(V, kk, base[:, 0]); dz = np.interp(V, kk, base[:, 1]) - float(mag_zc(0.0))
        P[..., 0] = x; P[..., 1] = y; P[..., 2] = mag_zc(y) + dz; return P
    c = kit.surface('well', wf, np.arange(len(ys), dtype=float), kk, BODY, 'poly_in', 'body', flip=False, density=.35)
    ctr = np.stack([np.zeros(len(c.P)), c.P[:, 1] * 1000, mag_zc(c.P[:, 1] * 1000)], 1)
    if (c.N * (c.P * 1000 - ctr)).sum() > 0:
        c = kit.surface('well', wf, np.arange(len(ys), dtype=float), kk, BODY, 'poly_in', 'body', flip=True, density=.35)
    ch.append(c)


# ============================================================================================ trigger housing, guard, controls
HOUSE_HW = 15.0
GUARD_HOLE = dict(y=(-4.0, -46.0), front=112.0)
GUARD_BOT = -59.0


def lower(ch):
    g = 'body'
    gf = lambda y: float(grip_front(y))  # noqa: E731
    yt, yb = GUARD_HOLE['y']
    house = F([(gf(18.0) - 6.0, 20.0), (196.0, 20.0), (170.0, 13.0), (146.0, 0.0), (132.0, -22.0), (127.0, -46.0), (110.0, GUARD_BOT + 2.0), (gf(GUARD_BOT) - 6.0, GUARD_BOT),
               (gf(-30.0) - 6.0, -30.0)], [0, 0, 30.0, 20.0, 14.0, 16.0, 14.0, 3.0, 0])
    hole = F([(gf(yt) + 6.0, yt), (GUARD_HOLE['front'] + 4.0, yt), (GUARD_HOLE['front'], -22.0), (GUARD_HOLE['front'] - 8.0, yb), (gf(yb) + 6.0, yb)], [4.0, 6.0, 14.0, 11.0, 7.0])
    S.xplate(ch, 'house', house, -HOUSE_HW, HOUSE_HW, BODY, 'poly', g, b_left=2.6, b_right=2.6, through=[dict(loop=hole, b=2.2)], density=1.1)
    # trigger: a curved blade, its tip forward
    trig = F([(61.0, 2.0), (72.0, 2.0), (74.5, -12.0), (74.0, -26.0), (71.0, -37.0), (66.5, -38.0), (65.0, -30.0), (65.5, -16.0), (62.0, -6.0)],
             [1.4, 1.4, 6.0, 8.0, 3.0, 2.0, 2.5, 6.0, 4.0])
    S.xplate(ch, 'trigger', trig, -3.3, 3.3, BODY, 'silver', g, b_left=1.1, b_right=1.1, density=1.6)
    # cross-bolt safety through the housing above the trigger, proud on both sides
    S.revolve(ch, 'safety', [(-HOUSE_HW - 2.6, 0), (-HOUSE_HW - 2.6, 3.8), (-HOUSE_HW - 1.8, 4.7), (HOUSE_HW + 1.8, 4.7), (HOUSE_HW + 2.6, 3.8), (HOUSE_HW + 2.6, 0)],
              (0, 6.0, 88.0), (1, 0, 0), BODY, 'silver', g, nseg=20, density=1.4)
    # magazine release: a ribbed round button on the left of the housing behind the guard
    S.revolve(ch, 'release', [(-.4, 0), (-.4, 5.4), (2.2, 5.4), (3.0, 4.6), (3.0, 0)], (-HOUSE_HW, 6.0, gf(6.0) - 2.0), (-1, 0, 0), BODY, 'steel_dark', g, nseg=18, density=1.3)
    # housing pins
    for sgn in (1, -1):
        S.revolve(ch, 'pin.h%+d' % sgn, [(-.6, 0), (-.6, 3.2), (.6, 3.2), (1.0, 2.5), (1.0, 0)], (sgn * HOUSE_HW, 4.0, 150.0), (sgn, 0, 0), BODY, 'steel', g, nseg=12, density=1.0)


# ============================================================================================ stock
STOCK_T = 18.0
BUTT_Z = -452.0
COMB = (76.0, 68.0)      # comb top behind the tube's rear end (z -66) and at the heel; a 4 mm swoop between
COMB_Z0 = -66.0
TOE = -84.0
BAR_T = 24.0


NOSE_Y = 89.0            # the comb's nose rises round the tube's rear end (tube top 88): the tube plugs into the stock
STOCK_B = 8.5


def comb_y(z):
    z = np.asarray(z, float); t = np.clip((COMB_Z0 - z) / (COMB_Z0 - BUTT_Z), 0, 1)
    base = COMB[0] + (COMB[1] - COMB[0]) * t - 4.0 * np.sin(np.pi * t)
    return base + (NOSE_Y - COMB[0]) * smoothstep(-150.0, -70.0, z)


BAR_Z = (-300.0, -92.0)            # the lower bar's open length (the wool wrap sits on it)


def bar_bot(z):
    z = np.asarray(z, float); t = (z - BUTT_Z) / (-60.0 - BUTT_Z)
    return TOE - 2.0 + (-148.0 - TOE + 2.0) * t - 7.0 * np.sin(np.pi * np.clip(t, 0, 1)) ** 1.5


def bar_top(z):
    z = np.asarray(z, float); t = np.clip((z - BUTT_Z) / (-60.0 - BUTT_Z), 0, 1)
    return bar_bot(z) + BAR_T - 4.0 * np.sin(np.pi * t)      # slimmest mid-way: 20


def stock(ch):
    """The one-piece thumbhole stock: a comb that takes over from the receiver tube's rear end and swoops gently to
    the heel, a big triangular thumbhole reaching nearly to the butt, a slim lower bar from the toe forward into the
    grip's heel; a rubber pad on the butt. Its front tongue runs into the shell (hidden) and covers the bolt's tail
    at full pull."""
    g = 'body'
    combs = [(float(z), float(comb_y(z))) for z in np.linspace(-70.0, BUTT_Z + 24.0, 28)]
    bots = [(float(z), float(bar_bot(z))) for z in np.linspace(-410.0, -70.0, 16)]
    tops = [(float(z), float(bar_top(z))) for z in np.linspace(-70.0, -326.0, 12)]
    pts = ([(-40.0, 54.0), (-48.0, 57.0), (-55.0, NOSE_Y)] + combs + [(BUTT_Z, float(comb_y(BUTT_Z))), (BUTT_Z, TOE)] + bots
           + [(-36.0, float(bar_bot(-36.0))), (-36.0, float(bar_top(-36.0)))] + tops + [(-402.0, -50.0), (-300.0, -4.0), (-150.0, 17.0), (-40.0, 22.0)])
    rad = ([0, 4.0, 10.0] + [0] * len(combs) + [12.0, 12.0] + [0] * len(bots) + [11.0, 11.0] + [0] * len(tops) + [24.0, 150.0, 150.0, 0])
    S.xplate(ch, 'stock', F(pts, rad), -STOCK_T, STOCK_T, BODY, 'poly', g, b_left=STOCK_B, b_right=STOCK_B, ns=4, density=1.0)
    yt = float(comb_y(BUTT_Z))
    pad = F([(BUTT_Z + 1.5, yt + .5), (BUTT_Z - 15.0, yt - 1.0), (BUTT_Z - 15.5, TOE + 1.0), (BUTT_Z + 1.5, TOE - 1.0)], [0, 5.0, 5.0, 0])
    S.xplate(ch, 'buttpad', pad, -STOCK_T - 1.0, STOCK_T + 1.0, BODY, 'rubber', g, b_left=3.0, b_right=3.0, density=.8)
    S.xplate(ch, 'spacer', F([(BUTT_Z + 2.0, yt + .2), (BUTT_Z - 2.5, yt + .2), (BUTT_Z - 2.5, TOE - .2), (BUTT_Z + 2.0, TOE - .2)], [0, 1.2, 1.2, 0]),
             -STOCK_T - .4, STOCK_T + .4, BODY, 'steel_dark', g, b_left=.6, b_right=.6, density=.8)


WRAP_Z = (-272.0, -118.0)       # red wool wound round the lower bar
STUD_Z = tuple(-136.0 - 25.0 * k for k in range(7))


def wrap_t(V):
    """Wool thickness along the wrap (0..1): 2.4 mm, bunched to 3.6 at the tied ends, rolled off at the very ends."""
    V = np.asarray(V, float); e = np.minimum(V, 1 - V)
    return 2.4 + 1.2 * np.exp(-(e / .06) ** 2) - 2.0 * smoothstep(.018, 0.0, e)


def wrap_sec(V, T):
    z = WRAP_Z[0] + np.asarray(V, float) * (WRAP_Z[1] - WRAP_Z[0]); t = wrap_t(V)
    yc = (bar_bot(z) + bar_top(z)) / 2; hh = (bar_top(z) - bar_bot(z)) / 2
    a, b = S.superellipse(T, STOCK_T + t, hh + t, 3.0)
    return np.stack([a, yc + b, z + 0 * a], -1)


def wool(ch):
    """A strip of red wool wound round the stock's lower bar (the paint draws the turns), bunched and tied at both
    ends; a row of silver pyramid studs along each flank of the comb."""
    vs = np.r_[np.linspace(0, .06, 7), np.linspace(.08, .92, 22), np.linspace(.94, 1.0, 7)]
    S.loft(ch, 'wrap', wrap_sec, vs, BODY, 'wool', 'body', nu=44, density=1.0)
    for sgn, nm in ((1, 'r'), (-1, 'l')):
        for k, z in enumerate(STUD_Z):
            S.pyramid(ch, 'stud.%s%d' % (nm, k), (sgn * STOCK_T, float(comb_y(z)) - 17.0, z), (sgn, 0, 0), (0, 0, 1), 6.5, 3.6, BODY, 'silver', 'body',
                      density=.8)


# ============================================================================================ magazine (cx4#1)
MAG_TOP = 16.0              # top of the body (the follower; the lips rise from here and hold the top round)
MAG_BASE_T = 9.0
ROUND_Y, ROUND_R = 24.0, 5.6
BASE_OVER = (2.4, 3.0, 3.6)     # base plate overhang: x, rear, front


def _mag_frame(y):
    y = np.asarray(y, float); c = np.stack([np.zeros_like(y), y, mag_zc(y)], -1)
    t = _u((0.0, -1.0, -MAG_T)); n = _u((0.0, -MAG_T, 1.0))
    return c, np.broadcast_to(t, c.shape), np.broadcast_to(n, c.shape)


def mag_bottom_y():
    th = np.arctan(MAG_T); top = ROUND_Y + ROUND_R
    lowest = 2 * D.MAG_HOME[1] - top
    return lowest + MAG_BASE_T * np.cos(th) + (MAG_HD + BASE_OVER[2]) * np.sin(th) + .02


def magazine(ch):
    y_bot = mag_bottom_y()
    for _ in range(4):
        tmp = []; _magazine(tmp, y_bot)
        P = np.vstack([c.P for c in tmp]) * 1000; err = (P[:, 1].min() + P[:, 1].max()) / 2 - D.MAG_HOME[1]
        if abs(err) < .005: break
        y_bot -= 2 * err
    ch += tmp


def _magazine(ch, y_bot):
    g = 'mag'; y_hide = UP_BOT - 4.0

    def make(name, ya, yb, density, n, keys=None):
        def sec(V, T):
            y = ya + V * (yb - ya); c, t, nn = _mag_frame(y)
            a, b = S.superellipse(T, MAG_HW, MAG_HD, 4.5)
            b = b + 1.6 * np.clip(-b / MAG_HD, 0, 1) ** 6 * 0      # (spine placeholder)
            band = .9 * np.clip((y_bot + 20.0 - y) / 2.0, 0, 1)
            a = a * (1 + band / MAG_HW); b = b * (1 + band / MAG_HD)     # scaled, not offset by sign(): sign(0) opened the loft's seam
            return c + a[..., None] * np.array([1.0, 0, 0]) + b[..., None] * nn
        vs = np.linspace(0, 1, n)
        if keys is not None: vs = np.unique(np.r_[vs, [(k - ya) / (yb - ya) for k in keys if ya > k > yb]])
        return S.loft(ch, name, sec, vs, MAG, 'mag', g, nu=48, density=density, cap0=(name == 'mag.top'), cap1=False, cap_material='follower')
    make('mag.top', MAG_TOP, y_hide, .15, 4)
    keys = [y_bot + 20.0 - d for d in (0, .5, 1.0, 1.5, 2.0)]
    make('mag.body', y_hide, y_bot, 1.0, 30, keys)
    c, t, n = _mag_frame(np.array(y_bot)); c = c + t * -1.0
    ox, orr, of = BASE_OVER
    base = F([(-MAG_HD - orr, -MAG_BASE_T), (MAG_HD + of, -MAG_BASE_T), (MAG_HD + of, 1.0), (-MAG_HD - orr, 1.0)], [3.5, 4.0, 2.4, 2.4])
    S.plate(ch, 'mag.base', c, n, -t, base, -MAG_HW - ox, MAG_HW + ox, MAG, 'silver', g, b0=2.0, b1=2.0, density=1.4)
    zc = float(mag_zc(MAG_TOP))
    for sgn in (1, -1):
        x0, x1 = (4.5, 11.0) if sgn > 0 else (-11.0, -4.5)
        S.xplate(ch, 'mag.lip%+d' % sgn, F([(zc - 20.0, MAG_TOP - 2.0), (zc + 20.0, MAG_TOP - 2.0), (zc + 16.0, MAG_TOP + 7.5), (zc - 18.0, MAG_TOP + 7.5)], [1, 2, 1.5, 1]),
                 x0, x1, MAG, 'lips', g, b_left=.5, b_right=.5, density=.8)
    z0 = zc - 17.0
    S.revolve(ch, 'round.case', [(z0, 0), (z0, 4.9), (z0 + .9, ROUND_R), (z0 + 1.8, 5.0), (z0 + 2.4, ROUND_R), (z0 + 22.0, 5.5), (z0 + 22.4, 5.3)], (0, ROUND_Y, 0), (0, 0, 1),
              MAG, 'brass', g, nseg=20, density=1.0)
    S.revolve(ch, 'round.bullet', [(z0 + 22.4, 5.3), (z0 + 25.0, 5.2), (z0 + 30.0, 3.8), (z0 + 32.4, 1.7), (z0 + 33.0, 0)], (0, ROUND_Y, 0), (0, 0, 1), MAG, 'silver', g,
              nseg=20, density=1.0)


def slot_anchors(charts):
    """{slot: [model mm]}: the game holds and seats a loose skin magazine by its mesh bounds centre. The height centre
    is set by the magazine's length (mag_bottom_y); one never-drawn point at the home's height fixes depth and side."""
    P = np.vstack([c.P for c in charts if c.part == MAG]) * 1000; lo, hi = P.min(0), P.max(0); home = np.array(D.MAG_HOME)
    a = np.array(home, float)
    for i in (0, 2):
        if abs((lo[i] + hi[i]) / 2 - home[i]) < 1e-4: continue
        if (lo[i] + hi[i]) / 2 > home[i]: a[i] = 2 * home[i] - hi[i]; assert a[i] <= lo[i], ('anchor', i, a, lo, hi)
        else: a[i] = 2 * home[i] - lo[i]; assert a[i] >= hi[i], ('anchor', i, a, lo, hi)
    assert lo[1] <= a[1] <= hi[1]
    return {('cx4', 1): [tuple(a)]}


# ============================================================================================ bolt group (cx4#3)
BOLT_Z = (-2.0, 62.0)
BOLT_X = (-12.0, 17.0)          # inside the stock's +-18 when racked fully back (z -92..-28)


def bolt_group(ch):
    g = 'bolt'; cx, cy, cz = D.CHARGING
    # the bolt, filling the port at rest (its face recessed 5 mm inside the shell's right side)
    body = F([(BOLT_Z[0], 27.0), (BOLT_Z[1], 27.0), (BOLT_Z[1], 48.0), (BOLT_Z[0], 48.0)], 2.5)
    zc = (BOLT_Z[0] + BOLT_Z[1]) / 2 + 2.0
    S.xplate(ch, 'bolt', body, BOLT_X[0], BOLT_X[1], BOLT, 'carrier', g, b_left=.8, b_right=1.0, density=.9,
             right=[dict(loop=S.rrect_loop(48.0, 3.0, 1.4, zc, yy), depth=1.0, b=.4, floor_material='carrier_dark') for yy in (32.0, 38.5)])
    S.xplate(ch, 'extractor', F([(BOLT_Z[1] - 20.0, BORE_Y - 4.0), (BOLT_Z[1] + .2, BORE_Y - 4.0), (BOLT_Z[1] + .2, BORE_Y), (BOLT_Z[1] - 20.0, BORE_Y)], 1.0),
             BOLT_X[1] - .8, BOLT_X[1] + .4, BOLT, 'steel', g, b_left=.3, b_right=.4, density=1.0)
    # operating arm inside the tube's charging slot and the stem out to the knob; at full pull the arm's tail (z -30)
    # stays inside the tube (rear end z -62)
    S.xplate(ch, 'arm', F([(60.0, 59.0), (cz + 8.0, 59.0), (cz + 8.0, 69.0), (60.0, 69.0)], 2.0), -16.5, -8.5, BOLT, 'steel_dark', g,
             b_left=.6, b_right=.6, density=.8)
    S.xplate(ch, 'knob.stem', S.rrect_loop(9.0, 8.0, 2.4, cz, cy), -34.0, -12.0, BOLT, 'steel_dark', g, b_left=.6, b_right=.6, density=1.0)
    x0 = cx + 13.0
    S.revolve(ch, 'knob', [(0, 0), (0, 4.6), (1.6, 5.4), (4.0, 7.8), (6.5, 8.4), (19.5, 8.4), (23.0, 7.6), (25.4, 5.2), (26.0, 0)],
              (x0, cy, cz), (-1, 0, 0), BOLT, 'silver', g, nseg=28, density=1.6)


# ============================================================================================ texel budget
def _n(*prefixes): return lambda c: c.name.startswith(prefixes)


DENSITY = [
    (_n('up.end0', 'nose.end0', 'house.c', 'well', 'mag.top'), .1),
    (_n('up.f7.p0'), .1),
    (_n('up.f1', 'up.f5'), 1.25),
    (_n('stock.c'), 1.25), (_n('stock'), 1.0),
    (_n('grip'), 1.2), (_n('mag.body'), 1.0), (_n('mag.base'), 1.3), (_n('house'), 1.05),
    (_n('bolt', 'arm', 'extractor'), .7), (_n('buttpad', 'spacer'), .6), (_n('knob'), 1.6), (_n('rail'), .9),
    (_n('wrap.cap'), .3), (_n('wrap'), 1.1), (_n('stud'), .8), (_n('tube.end0'), .4),
]


# ============================================================================================ build
def build():
    ch = []
    upper(ch); rails(ch); sights(ch); barrel(ch); lower(ch); grip(ch); stock(ch); wool(ch); magazine(ch); bolt_group(ch)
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

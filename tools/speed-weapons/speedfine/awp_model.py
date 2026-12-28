"""AWP STRIX: an original bolt-action precision rifle for Warp Speed, built as clean separate solids (millimetres,
model space). Design: ~/ashfall/campaign/speed/weapons/awp/DESIGN.md. Datums: awp_datums.py.

Slots (the game's awp.json parts Body, Body, Magazine, Bolt and awp-chamber.json SourceRetainedBrassChamber):
  body    (awp#0)  the wooden sporter stock (butt, comb, wrist, open pistol grip, long fore-end), pad, leather cheek
                   riser with studs, the slab-sided receiver with its port and handle slot, rail, bottom metal (guard,
                   magazine well), trigger, release, barrel, octagonal brake, sling studs
  scope   (awp#1)  the scope and its two rings (axis y 109, eyepiece z -58, objective front z 283: fixed datums)
  mag     (awp#2)  the short box magazine with its top round (copied into the offered and held magazines)
  bolt    (awp#3)  bolt body, shroud, swept stem and pear knob: moves straight back by BoltTravel (0..115)
  chamber (awp-chamber#0)  the brass case head in the chamber mouth (static; seen with the bolt open)
"""
import numpy as np
from fine import kit
from . import shapes as S
from . import awp_datums as D
from .mk18_model import sweep3
from .mp9_model import comb_loop

BODY, SCOPE, MAG, BOLT, CHAMB = 'awp#0', 'awp#1', 'awp#2', 'awp#3', 'awp-chamber#0'
ART_OFFSET = {'awp': (0, 0, 0), 'awp-chamber': (0, 0, 0)}
EMPTY_SLOTS = []
GROUPS = ('body', 'scope', 'mag', 'bolt', 'chamber')

BORE_Y = D.BORE_Y
MUZZLE_Z = D.MUZZLE[2]


def F(pts, r, seg=1.5):
    return S.fillet_loop(np.asarray(pts, float), r, seg)


def _u(v): v = np.asarray(v, float); return v / np.linalg.norm(v)


def smoothstep(a, b, x):
    t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


# ============================================================================================ receiver
REC_Z = (-40.0, 235.0)
RHW = 16.0
REC_POLY = [(16.0, 35.0), (16.0, 57.0), (9.0, 64.0), (-9.0, 64.0), (-16.0, 57.0), (-16.0, 35.0), (-9.0, 30.0), (9.0, 30.0)]
REC_R = 5.0
REC_WALL = 4.5
SLOT = dict(z=(-32.0, 99.0), y=(42.0, 53.0))         # bolt handle slot in the right face
PORT = dict(z=(110.0, 172.0), y=(40.0, 53.0))        # ejection port in the right face
BOLT_FACE_Z = 172.0
BREECH_Z = 179.0


def _face_start_y():
    """y of the right face's first tangent point (polytube face 0 runs from corner 0 to corner 1)."""
    p0, p1, p2 = np.array(REC_POLY[-1]), np.array(REC_POLY[0]), np.array(REC_POLY[1])
    d0, d1 = _u(p1 - p0), _u(p2 - p1); turn = np.arccos(np.clip(d0 @ d1, -1, 1))
    return REC_POLY[0][1] + REC_R * np.tan(turn / 2)


def receiver(ch):
    """A slab-sided octagonal action: the flat right face carries the bolt handle slot and the ejection port ahead of
    it; the breech face of the barrel inside; a scope rail on the flat top."""
    g = 'body'; s0 = _face_start_y()
    holes = []
    for box, r in ((SLOT, 5.5), (PORT, 4.0)):
        (za, zb), (ya, yb) = box['z'], box['y']
        holes.append(S.rrect_loop(yb - ya, zb - za, r, cx=(ya + yb) / 2 - s0, cy=(za + zb) / 2))
    S.polytube(ch, 'rec', REC_POLY, REC_R, REC_Z[0], REC_Z[1], REC_WALL, BODY, 'rec', 'rec_in', g, face_holes={0: holes}, density=1.0,
               in_density=.25, end_bevel=1.5)
    S.xplate(ch, 'rail', comb_loop(-30.0, 225.0, 62.0, 71.0), -9.5, 9.5, BODY, 'rail', g, b_left=.7, b_right=.7, kind='chamfer', density=.8)
    # recoil lug under the front ring and a tang screw head behind the guard (seen from below)
    S.revolve(ch, 'tangscrew', [(0, 0), (0, 4.2), (.8, 4.6), (2.0, 4.6), (2.4, 0)], (0, -6.0, -8.0), (0, -1, 0), BODY, 'steel', g, nseg=14)
    S.xplate(ch, 'release', F([(-30.0, 44.0), (-6.0, 45.0), (-6.0, 52.0), (-30.0, 53.0)], 2.0), -RHW - 2.2, -RHW + .5, BODY, 'steel_dark', g,
             b_left=.6, b_right=.6, density=1.0)
    S.revolve(ch, 'frontscrew', [(0, 0), (0, 4.2), (.8, 4.6), (2.0, 4.6), (2.4, 0)], (0, -6.0, 170.0), (0, -1, 0), BODY, 'steel', g, nseg=14)


def barrel(ch):
    """Barrel from the breech (inside the receiver) to the brake, floating free over the fore-end: a straight shank,
    then a long taper. The breech face shows round the brass in the chamber when the bolt is open."""
    g = 'body'
    S.revolve(ch, 'barrel.shank', [(BREECH_Z, 7.6), (BREECH_Z, 13.5), (258.0, 13.5)], (0, BORE_Y, 0), (0, 0, 1), BODY, 'barrel', g, nseg=28)
    # an octagonal barrel tapering to the brake (flats right / left / top / bottom like the brake's)
    z0, z1 = 254.0, BRAKE_Z[0] + 4.0; c8 = np.cos(np.pi / 8)

    def sec(V, T):
        z = z0 + V * (z1 - z0); R = (13.6 - 2.5 * V) * c8; th = 2 * np.pi * T
        r = R / np.cos(np.mod(th + np.pi / 8, np.pi / 4) - np.pi / 8)
        return np.stack([r * np.cos(th), BORE_Y + r * np.sin(th), z + 0 * th], -1)
    S.loft(ch, 'barrel.oct', sec, np.linspace(0, 1, 7), BODY, 'barrel', g, nu=48, density=1.0, cap0=False, cap1=False)
    for name, za, zb, r in (('collar.f', 249.0, 259.0, 15.4), ('collar.r', REC_Z[1] - 1.0, 247.0, 17.6)):
        S.revolve(ch, name, [(za, 13.0), (za, r - 1.0), (za + 1.0, r), (zb - 1.0, r), (zb, r - 1.0), (zb, 13.0)], (0, BORE_Y, 0), (0, 0, 1), BODY, 'steel_dark', g, nseg=32)
    S.disc(ch, 'chamber.mouth', (0, BORE_Y, BREECH_Z + .3), (0, 0, -1), 7.7, BODY, 'cavity', g, density=.3)


BRAKE_Z = (935.0, MUZZLE_Z)
BRAKE_R = 17.0


def brake(ch):
    """A heavy octagonal brake with two big ports in each side flat and a short toothed crown."""
    g = 'body'; z0, z1 = BRAKE_Z
    ang = np.radians(22.5 + 45 * np.arange(8)); poly = np.stack([BRAKE_R * np.cos(ang), BORE_Y + BRAKE_R * np.sin(ang)], 1)
    L = 2 * BRAKE_R * np.sin(np.radians(22.5)); r = 2.0; t = r * np.tan(np.radians(22.5)); flat = L - 2 * t
    ports = [dict(loop=S.rrect_loop(flat - 3.0, 15.0, 3.0, cx=flat / 2, cy=zc), depth=11.0, b=.6, floor_material='cavity') for zc in (953.0, 978.0)]
    S.zsolid(ch, 'brake', poly, r, z0, z1, BODY, 'brake', g, face_holes={7: ports, 3: ports}, b0=1.5, b1=1.6, density=1.0)
    S.disc(ch, 'brake.bore', (0, BORE_Y, z1 + .05), (0, 0, 1), 6.5, BODY, 'cavity', g, density=.3)
    for k in range(4):
        a = np.radians(45 + 90 * k); c = np.array([np.cos(a), np.sin(a)]) * (BRAKE_R - 4.5)
        S.pyramid(ch, 'crown.%d' % k, (c[0], BORE_Y + c[1], z1), (0, 0, 1), (np.cos(a), np.sin(a), 0), 6.0, 4.0, BODY, 'brake', g, density=.7)


# ============================================================================================ stock
STOCK_HW = 21.0
STOCK_B = 7.0
WRIST_TOP = 30.5
COMB_Y = 66.0
BUTT_Z = -365.0
FORE_TIP = 472.0
WELL = dict(z=(58.0, 154.0), inner_z=(61.5, 150.5), inner_x=17.5, y=(-15.0, 10.0))
STOCK_OUTLINE = [
    (BUTT_Z, -97.0), (-346.0, -101.0), (-318.0, -93.0), (-262.0, -72.0), (-206.0, -50.0), (-150.0, -35.0), (-104.0, -29.0), (-62.0, -34.0),
    (-42.0, -10.0), (-18.0, -5.0),
    (WELL['z'][0], -7.0), (WELL['z'][0], WELL['y'][1]), (WELL['z'][1], WELL['y'][1]), (WELL['z'][1], -10.0),
    (240.0, -9.0), (420.0, -5.0), (455.0, -9.0), (FORE_TIP + 4.0, 0.0), (FORE_TIP + 5.0, 18.0), (FORE_TIP - 6.0, 27.5), (440.0, 30.0), (246.0, 30.5),
    (224.0, 33.0), (-30.0, 33.0),
    (-62.0, WRIST_TOP), (-207.0, WRIST_TOP), (-255.0, COMB_Y), (BUTT_Z, COMB_Y)]
STOCK_R = [9.0, 9.0, 30.0, 60.0, 60.0, 50.0, 30.0, 9.0,
           10.0, 10.0,
           9.0, 0.0, 0.0, 9.0,
           20.0, 30.0, 12.0, 9.0, 9.0, 9.0, 30.0, 14.0,
           14.0, 18.0,
           18.0, 26.0, 26.0, 9.0]


def stock_outline():
    return F(STOCK_OUTLINE, STOCK_R, 2.0)


def stock(ch):
    """The wooden stock as one rounded slab: straight comb, scooped rise from the wrist, belly line into the grip,
    action bedded on top, a notch for the magazine well, a long fore-end with a rounded tip. Flat flanks are the
    painting's canvas; 7 mm rolled edges."""
    g = 'body'
    S.xplate(ch, 'stock', stock_outline(), -STOCK_HW, STOCK_HW, BODY, 'wood', g, b_left=STOCK_B, b_right=STOCK_B, ns=4, density=1.0, max_len=220)
    # butt pad and a bone spacer
    pad = F([(BUTT_Z + 1.0, -96.0), (BUTT_Z + 1.0, COMB_Y - .5), (BUTT_Z - 14.0, COMB_Y + 1.0), (BUTT_Z - 16.0, -99.0)], [0, 0, 6.0, 6.0])
    S.xplate(ch, 'buttpad', pad, -STOCK_HW - .6, STOCK_HW + .6, BODY, 'rubber', g, b_left=5.0, b_right=5.0, ns=3, density=.6)
    sp = F([(BUTT_Z + 2.5, -96.5), (BUTT_Z + 2.5, COMB_Y - .5), (BUTT_Z - 1.5, COMB_Y - .2), (BUTT_Z - 1.5, -96.8)], 1.2)
    S.xplate(ch, 'spacer', sp, -STOCK_HW + 1.0, STOCK_HW - 1.0, BODY, 'spacer', g, b_left=.6, b_right=.6, density=.5)
    # sling studs: under the fore-end and the butt's belly
    for name, p, n in (('stud.f', (0, -6.0, 435.0), (0, -1, 0)), ('stud.r', (0, -86.0, -300.0), _u((0, -1, -.35)))):
        S.revolve(ch, name, [(0, 0), (0, 5.0), (2.5, 5.0), (3.0, 3.6), (8.0, 3.6), (9.0, 4.8), (12.0, 4.8), (12.5, 0)], p, n, BODY, 'steel_dark', g, nseg=14)


RISER_Z = (-345.0, -252.0)
RISER_Y = (62.0, 75.0)


def riser(ch):
    """A black leather cheek riser on the comb, studded on both flanks."""
    g = 'body'; (z0, z1), (y0, y1) = RISER_Z, RISER_Y
    S.xplate(ch, 'riser', F([(z0, y0), (z1, y0), (z1 - 4.0, y1), (z0 + 3.0, y1)], [0, 0, 5.0, 5.0]), -19.0, 19.0, BODY, 'leather', g,
             b_left=4.2, b_right=4.2, ns=3, density=.9)
    for sgn in (1, -1):
        for zc in (-332.0, -308.0, -284.0, -264.0):
            S.pyramid(ch, 'rstud.%d%+d' % (int(-zc), sgn), (sgn * 18.4, 68.5, zc), (sgn, 0, 0), (0, 1, 0), 6.0, 3.6, BODY, 'stud', g, density=.8, sink=.8)


GRIP_Y = (2.0, -106.5)


def grip_back(y):
    y = np.asarray(y, float)
    return D.GLOVE[2] + .26 * (y - D.GLOVE[1]) - 1.5 * np.exp(-((y + 62) / 22) ** 2) + 6.0 * smoothstep(-18.0, 2.0, y)


def grip_front(y):
    y = np.asarray(y, float)
    return grip_back(y) + 44.0 + 2.5 * np.exp(-((y + 68) / 18) ** 2) - 3.0 * np.exp(-((y + 40) / 10) ** 2) + 4.0 * smoothstep(-93.0, -106.5, y)


def grip_halfw(y):
    y = np.asarray(y, float); return 15.0 + 1.2 * np.exp(-((y + 62) / 26) ** 2) + 2.2 * smoothstep(-91.0, -106.5, y) + 6.0 * smoothstep(-30.0, -6.0, y)


def _grip_sec(y, T):
    zb, zf = grip_back(y), grip_front(y); zc = (zb + zf) / 2; hd = (zf - zb) / 2
    e = np.clip((y - GRIP_Y[1]) / 4.0, 0, 1); sh = 1 - .07 * (1 - np.sqrt(1 - (1 - e) ** 2))
    a, b = S.superellipse(T, grip_halfw(y), hd, 2.8)
    return a * sh, zc + b * sh


def grip(ch):
    """An open, slightly raked pistol grip under the wrist (the glove's backstrap at z -63 at y -57), a palm swell and a
    flared black cap."""
    y0, y1 = GRIP_Y

    def sec(V, T):
        y = y0 + V * (y1 - y0); a, z = _grip_sec(y, T); return np.stack([a, y + 0 * a, z], -1)
    vs = np.r_[np.linspace(0, .95, 26), np.linspace(.95, 1.0, 5)[1:]]
    S.loft(ch, 'grip', sec, vs, BODY, 'wood', 'body', nu=44, density=1.0, cap0=False, cap1=False)
    t = np.linspace(0, 1, 61)[:-1]; a, z = _grip_sec(y1, t)
    loop = S.ccw(np.stack([a, z], 1)); c = loop.mean(0); loop = (loop - c) * 1.05 + c
    # plate normal (x cross z) is -y: depth d runs downward from y1
    S.plate(ch, 'gripcap', (0, y1, 0), (1, 0, 0), (0, 0, 1), loop, -1.0, 4.5, BODY, 'horn', 'body', b0=0.0, b1=1.6, cap0=False, density=.8)


def bottom_metal(ch):
    """Steel trigger guard loop, trigger, magazine release paddle and the magazine well frame."""
    g = 'body'
    out = F([(-24.0, -1.0), (50.0, -1.0), (50.0, -12.0), (40.0, -48.0), (-6.0, -50.0), (-22.0, -40.0)], [0, 0, 4.0, 10.0, 12.0, 8.0])
    hole = F([(-16.0, -6.5), (42.0, -6.5), (35.0, -41.5), (-3.0, -43.0), (-15.0, -33.0)], [3.0, 6.0, 8.0, 9.0, 6.0])
    S.xplate(ch, 'guard', out, -5.5, 5.5, BODY, 'steel_dark', g, b_left=1.6, b_right=1.6, through=[dict(loop=hole, b=1.2)], density=1.0)
    trig = F([(8.0, -4.0), (16.0, -4.0), (18.0, -14.0), (17.5, -25.0), (15.5, -33.5), (9.5, -33.5), (11.5, -22.0), (10.5, -12.0)],
             [1.0, 1.0, 5.0, 5.0, 2.5, 2.5, 3.0, 3.0])
    S.xplate(ch, 'trigger', trig, -3.0, 3.0, BODY, 'brass', g, b_left=.7, b_right=.7, density=1.4)
    rel = F([(51.0, -8.0), (57.0, -8.0), (60.0, -20.0), (55.0, -22.0)], [1.0, 1.5, 2.0, 1.5])
    S.xplate(ch, 'release', rel, -6.0, 6.0, BODY, 'brass', g, b_left=1.0, b_right=1.0, density=1.2)
    (z0, z1), (iz0, iz1), ix = WELL['z'], WELL['inner_z'], WELL['inner_x']
    S.yplate(ch, 'well', F([(z0, -STOCK_HW + 1.2), (z1, -STOCK_HW + 1.2), (z1, STOCK_HW - 1.2), (z0, STOCK_HW - 1.2)], 3.0), WELL['y'][0], WELL['y'][1] + 1.0,
             BODY, 'steel_dark', g, b_bottom=1.2, b_top=0.0, through=[dict(loop=S.rrect_loop(iz1 - iz0, 2 * ix, 2.5, cx=(iz0 + iz1) / 2, cy=0.0), b=.8)],
             density=1.0, cap1=False)
    ch.append(kit.planar('well.ceiling', (0, WELL['y'][1] - .3, 0), (1, 0, 0), (0, 0, 1),
                         S.ccw(S.rrect_loop(2 * ix + 1, iz1 - iz0 + 1, 2.5, cx=0.0, cy=(iz0 + iz1) / 2)), BODY, 'cavity', g, density=.2))


# ============================================================================================ scope (awp#1)
SC_Y = D.SCOPE_AXIS_Y
SC_REAR, SC_FRONT = -58.0, 283.0
TUBE_R = 15.2
OBJ_R = 29.0
LENS_Z = 279.5
RINGS_Z = (35.0, 160.0)
SADDLE_Z = (78.0, 132.0)
TURRET_Z = 105.0


def scope(ch):
    g = 'scope'; o = (0, SC_Y, 0); ax = (0, 0, 1)
    S.revolve(ch, 'eyecup', [(SC_REAR + 6.0, 17.0), (SC_REAR, 17.0), (SC_REAR, 20.5), (SC_REAR + 1.5, 21.8), (SC_REAR + 13.0, 21.8), (SC_REAR + 14.0, 21.0)],
              o, ax, SCOPE, 'rubber', g, nseg=36)
    prof = [(SC_REAR + 14.0, 21.0), (-24.0, 21.0), (-22.5, 21.6), (-17.0, 21.6), (-16.0, 20.4), (-9.0, TUBE_R + .3), (-6.0, TUBE_R), (172.0, TUBE_R),
            (180.0, 16.2), (210.0, OBJ_R - 1.0), (214.0, OBJ_R), (263.0, OBJ_R), (264.0, OBJ_R + .6), (280.5, OBJ_R + .6), (SC_FRONT, OBJ_R - .4),
            (SC_FRONT, 26.6), (LENS_Z, 26.6)]
    S.revolve(ch, 'scopebody', prof, o, ax, SCOPE, 'scope', g, nseg=40)
    S.disc(ch, 'lens.obj', (0, SC_Y, LENS_Z), (0, 0, 1), 26.6, SCOPE, 'glass', g, density=.6)
    S.disc(ch, 'lens.eye', (0, SC_Y, SC_REAR + 6.0), (0, 0, -1), 17.0, SCOPE, 'glass', g, density=.6)
    # turret saddle and three plain turrets (no marks: knurling and grooves only)
    sad = [(18.0, SC_Y - 11.0), (18.0, SC_Y + 11.0), (12.0, SC_Y + 17.0), (-12.0, SC_Y + 17.0), (-18.0, SC_Y + 11.0), (-18.0, SC_Y - 11.0), (-12.0, SC_Y - 15.5),
           (12.0, SC_Y - 15.5)]
    S.zsolid(ch, 'saddle', sad, 3.0, SADDLE_Z[0], SADDLE_Z[1], SCOPE, 'scope', g, b0=2.5, b1=2.5, density=1.0)
    tur = [(0, 0), (0, 11.0), (4.0, 11.0), (4.5, 12.8), (9.5, 12.8), (10.2, 12.0), (10.9, 12.8), (17.5, 12.8), (18.5, 12.0), (19.0, 8.0), (19.4, 0)]
    S.revolve(ch, 'turret.top', tur, (0, SC_Y + 16.0, TURRET_Z), (0, 1, 0), SCOPE, 'scope', g, nseg=32, ref=(1, 0, 0))
    S.revolve(ch, 'turret.right', [(0, 0), (0, 10.0), (3.5, 10.0), (4.0, 11.4), (14.5, 11.4), (15.5, 10.6), (16.0, 0)], (17.0, SC_Y, TURRET_Z), (1, 0, 0),
              SCOPE, 'scope', g, nseg=28)
    S.revolve(ch, 'turret.left', [(0, 0), (0, 12.0), (2.0, 12.0), (2.5, 15.5), (9.5, 15.5), (10.2, 14.6), (10.6, 0)], (-17.0, SC_Y, TURRET_Z), (-1, 0, 0),
              SCOPE, 'scope', g, nseg=32)
    for zc in RINGS_Z:
        S.revolve(ch, 'ring.%d' % zc, [(zc - 7.5, TUBE_R - .2), (zc - 7.5, 19.0), (zc - 6.3, 20.2), (zc + 6.3, 20.2), (zc + 7.5, 19.0), (zc + 7.5, TUBE_R - .2)],
                  o, ax, SCOPE, 'ringsteel', g, nseg=32)
        base = F([(zc - 7.5, 70.0), (zc + 7.5, 70.0), (zc + 7.5, 92.0), (zc - 7.5, 92.0)], [2.0, 2.0, 0, 0])
        S.xplate(ch, 'ringbase.%d' % zc, base, -11.0, 11.0, SCOPE, 'ringsteel', g, b_left=1.6, b_right=1.6, density=.9)
        S.revolve(ch, 'ringnut.%d' % zc, [(0, 0), (0, 5.2), (4.0, 5.2), (4.6, 0)], (10.6, 75.0, zc), (1, 0, 0), SCOPE, 'steel', g, nseg=6, ref=(0, 1, 0))
        for sgn in (1, -1):
            S.revolve(ch, 'ringscrew.%d%+d' % (zc, sgn), [(0, 0), (0, 2.6), (1.6, 2.6), (2.0, 0)], (sgn * 14.0, SC_Y + 14.2, zc), _u((sgn, 1, 0)), SCOPE, 'steel', g,
                      nseg=10)


# ============================================================================================ magazine (awp#2)
MAG_HW = 16.0
MAG_Z = (63.0, 149.0)
MAG_BASE = (-61.6, -53.6)
MAG_TOP = 26.0
ROUND_Y, ROUND_R = 29.8, 6.2
BASE_OVER = 1.5


def magazine(ch):
    g = 'mag'; (z0, z1) = MAG_Z
    body = S.rrect_loop(z1 - z0, 2 * MAG_HW, 4.0, cx=(z0 + z1) / 2, cy=0.0)
    S.yplate(ch, 'mag.body', body, MAG_BASE[1] - 1.0, -6.0, MAG, 'mag', g, b_bottom=0.0, b_top=0.0, cap0=False, cap1=False, density=1.0)
    S.yplate(ch, 'mag.top', body, -6.0, MAG_TOP, MAG, 'mag', g, b_bottom=0.0, b_top=.8, cap0=False, density=.12)
    base = S.rrect_loop(z1 - z0 + 2 * BASE_OVER, 2 * (MAG_HW + BASE_OVER), 5.0, cx=(z0 + z1) / 2, cy=0.0)
    S.yplate(ch, 'mag.base', base, MAG_BASE[0], MAG_BASE[1], MAG, 'brasspaint', g, b_bottom=2.2, b_top=1.2, density=1.3)
    zc = (z0 + z1) / 2
    for sgn in (1, -1):
        x0, x1 = (8.0, 15.0) if sgn > 0 else (-15.0, -8.0)
        S.xplate(ch, 'mag.lip%+d' % sgn, F([(z0 + 6.0, MAG_TOP - 1.0), (z1 - 18.0, MAG_TOP - 1.0), (z1 - 24.0, MAG_TOP + 8.0), (z0 + 10.0, MAG_TOP + 8.0)], [1, 2, 1.5, 1]),
                 x0, x1, MAG, 'lips', g, b_left=.5, b_right=.5, density=.6)
    a = z0 + 4.0
    S.revolve(ch, 'round.case', [(a, 0), (a, 5.8), (a + 1.2, ROUND_R), (a + 2.4, 5.4), (a + 3.4, ROUND_R), (a + 50.0, 6.0), (a + 56.0, 4.4), (a + 60.0, 4.3)],
              (0, ROUND_Y, 0), (0, 0, 1), MAG, 'brass', g, nseg=20)
    S.revolve(ch, 'round.bullet', [(a + 60.0, 4.3), (a + 66.0, 4.2), (a + 74.0, 2.8), (a + 79.0, .9), (a + 79.6, 0)], (0, ROUND_Y, 0), (0, 0, 1), MAG, 'copper', g, nseg=20)


def slot_anchors(charts):
    """{slot: [model mm]}: the game holds and seats a loose skin magazine by its mesh bounds centre; one never-drawn
    point puts that centre on the home in x and z (y is set by the magazine's own length)."""
    P = np.vstack([c.P for c in charts if c.part == MAG]) * 1000; lo, hi = P.min(0), P.max(0); home = np.array(D.MAG_HOME)
    a = np.array(home, float)
    for i in (0, 2):
        if abs((lo[i] + hi[i]) / 2 - home[i]) < 1e-4: continue
        if (lo[i] + hi[i]) / 2 > home[i]: a[i] = 2 * home[i] - hi[i]; assert a[i] <= lo[i], ('anchor', i, a, lo, hi)
        else: a[i] = 2 * home[i] - lo[i]; assert a[i] >= hi[i], ('anchor', i, a, lo, hi)
    assert lo[1] <= a[1] <= hi[1]
    return {('awp', 2): [tuple(a)]}


# ============================================================================================ bolt group (awp#3)
STEM_ROOT = (6.0, 47.0, 93.0)


SHROUD_PROF = [(REC_Z[0] + 1.0, 11.5), (REC_Z[0], 12.8), (REC_Z[0] - 4.0, 13.0), (REC_Z[0] - 20.0, 13.0), (REC_Z[0] - 23.0, 12.0),
               (REC_Z[0] - 26.0, 8.5), (REC_Z[0] - 27.0, 4.0), (REC_Z[0] - 27.0, 0)]


def bolt_bottom(z):
    """Lowest y of the bolt group (rest position) at z: the body (r 9) and the shroud's turned profile."""
    if REC_Z[0] <= z <= BOLT_FACE_Z: return BORE_Y - 9.0
    p = np.array(SHROUD_PROF[::-1])
    if p[0, 0] <= z <= p[-1, 0]: return BORE_Y - float(np.interp(z, p[:, 0], p[:, 1]))
    return 1e9


def bolt_group(ch):
    g = 'bolt'; kx, ky, kz = D.BOLT_HANDLE
    S.revolve(ch, 'bolt.body', [(REC_Z[0] - 1.0, 9.0), (BOLT_FACE_Z - 1.2, 9.0), (BOLT_FACE_Z, 7.8), (BOLT_FACE_Z, 0)], (0, BORE_Y, 0), (0, 0, 1),
              BOLT, 'boltsteel', g, nseg=24)
    S.xplate(ch, 'extractor', F([(BOLT_FACE_Z - 26.0, BORE_Y - 2.5), (BOLT_FACE_Z + .3, BORE_Y - 2.5), (BOLT_FACE_Z + .3, BORE_Y + 2.5),
                                 (BOLT_FACE_Z - 26.0, BORE_Y + 2.5)], 1.0), 7.6, 9.6, BOLT, 'steel_dark', g, b_left=.3, b_right=.4, density=.8)
    S.revolve(ch, 'shroud', SHROUD_PROF, (0, BORE_Y, 0), (0, 0, 1), BOLT, 'steel_dark', g, nseg=28)
    # the stem: out of the bolt, swept back and a little down to the knob
    p = np.array([STEM_ROOT, (24.0, 47.0, 91.0), (44.0, 46.0, 84.0), (kx - 13.0, ky + .5, kz + 4.5)], float)
    t = np.linspace(0, 1, 14)[:, None]; path = (1 - t) ** 3 * p[0] + 3 * (1 - t) ** 2 * t * p[1] + 3 * (1 - t) * t * t * p[2] + t ** 3 * p[3]
    th = np.linspace(0, 2 * np.pi, 13)[:-1]; sec = np.stack([np.cos(th), np.sin(th)], 1)
    rr = np.interp(np.linspace(0, 1, 14), [0, .3, 1], [5.6, 4.4, 4.0])
    ch.append(sweep3('knob.stem', path, sec * 4.6, BOLT, 'steel_dark', g, density=.8))
    S.revolve(ch, 'knob', [(0, 0), (0, 4.6), (1.5, 6.8), (5.0, 9.0), (11.0, 10.4), (17.5, 10.0), (21.8, 7.6), (24.0, 0)], (kx - 12.0, ky, kz), (1, 0, 0),
              BOLT, 'brass', g, nseg=28)


def chamber(ch):
    """The brass case head standing in the chamber mouth (slot awp-chamber#0, static)."""
    g = 'chamber'
    S.revolve(ch, 'case.head', [(BOLT_FACE_Z + .6, 0), (BOLT_FACE_Z + .6, 2.6), (BOLT_FACE_Z + .6, 7.0), (BOLT_FACE_Z + 1.8, 7.2), (BOLT_FACE_Z + 3.0, 6.1),
                                (BOLT_FACE_Z + 4.0, 6.1), (BOLT_FACE_Z + 5.0, 7.2), (BREECH_Z + 2.0, 7.4)], (0, BORE_Y, 0), (0, 0, 1), CHAMB, 'brass', g, nseg=24)
    S.disc(ch, 'case.primer', (0, BORE_Y, BOLT_FACE_Z + .55), (0, 0, -1), 2.6, CHAMB, 'primer', g, density=1.0)


# ============================================================================================ texel budget
def _n(*prefixes): return lambda c: c.name.startswith(prefixes)


DENSITY = [
    (_n('rec.in', 'rec.f0.slot', 'well.c', 'mag.top', 'bolt.body', 'chamber', 'well.ceiling'), .2),
    (_n('stock.c'), 1.25), (_n('stock'), 1.0), (_n('grip'), 1.0), (_n('gripcap'), .6),
    (_n('rec'), .9), (_n('rail'), .6), (_n('barrel'), .6), (_n('brake'), .8), (_n('crown'), .5),
    (_n('buttpad', 'spacer'), .5), (_n('riser'), .9), (_n('rstud'), .6), (_n('stud'), .5),
    (_n('guard', 'well'), .8), (_n('trigger', 'release'), 1.2),
    (_n('eyecup'), .7), (_n('scopebody'), .75), (_n('saddle', 'turret'), .9), (_n('ring'), .7), (_n('lens'), .4),
    (_n('mag.body'), .9), (_n('mag.base'), 1.2), (_n('mag.lip'), .4), (_n('round'), .5),
    (_n('shroud'), .9), (_n('knob'), 1.4), (_n('extractor'), .5), (_n('case'), .8),
]


# ============================================================================================ build
def build():
    ch = []
    receiver(ch); barrel(ch); brake(ch); stock(ch); riser(ch); grip(ch); bottom_metal(ch); scope(ch); magazine(ch); bolt_group(ch); chamber(ch)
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

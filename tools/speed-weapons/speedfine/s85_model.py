"""S85 MARSHLIGHT: an original long-action bolt rifle for Warp Speed, built as clean separate solids (millimetres,
model space; world = model x 1.12). Design: ~/ashfall/campaign/speed/weapons/s85/DESIGN.md. Datums: s85_datums.py.

Slots (the game's s85.json parts: Body #0..#12, Magazine #13, Bolt #14, Bolt #15):
  body   (s85#0)   bog-oak sporter stock with a Monte Carlo comb, pistol grip and long fore-end; butt pad; the tall
                   octagonal receiver (handle slot and loading port on the right); low sight bases under the game's
                   floating rings; bottom metal (guard, trigger, deep magazine box); barrel; lantern brake; studs
  round  (s85#13)  the loose round (offered, held and loaded by hand; hidden in the magazine box when seated)
  bolt   (s85#14)  bolt body and the flat-sided rear shroud: moves straight back by BoltTravel (0..90)
  handle (s85#15)  the stem and the root-burl knob, rooted on the Charging datum: moves with the bolt
Slots #1..#12 are empty.
"""
import numpy as np
from fine import kit
from . import shapes as S
from . import s85_datums as D
from .mk18_model import sweep3

BODY, ROUND, BOLT, HANDLE = 's85#0', 's85#13', 's85#14', 's85#15'
ART_OFFSET = {'s85': (0, 0, 0)}
EMPTY_SLOTS = ['s85#%d' % i for i in range(1, 13)]
GROUPS = ('body', 'round', 'bolt')

BORE_Y = D.BORE_Y
MUZZLE_Z = D.MUZZLE[2]


def F(pts, r, seg=1.5):
    return S.fillet_loop(np.asarray(pts, float), r, seg)


def _u(v): v = np.asarray(v, float); return v / np.linalg.norm(v)


# ============================================================================================ receiver
REC_Z = (55.0, 300.0)
RHW = 15.0
REC_POLY = [(15.0, 8.0), (15.0, 57.0), (11.5, 63.0), (5.5, 66.5), (-5.5, 66.5), (-11.5, 63.0), (-15.0, 57.0), (-15.0, 8.0), (-10.0, 3.0), (10.0, 3.0)]
# r3: the receiver runs deeper into the stock so each flank shows y ~13..57 above the wood: room for big relief panels
REC_R = 5.0
REC_WALL = 4.5
SLOT = dict(z=(84.0, 197.0), y=(43.0, 54.0))         # handle slot in the right face (stem at z 184 -> 94)
PORT = dict(z=(206.0, 283.0), y=(37.0, 54.0))        # loading / ejection port in the right face
BOLT_FACE_Z = 283.0
BREECH_Z = 288.0


def _face_start_y(poly=REC_POLY, r=REC_R):
    p0, p1, p2 = np.array(poly[-1]), np.array(poly[0]), np.array(poly[1])
    d0, d1 = _u(p1 - p0), _u(p2 - p1); turn = np.arccos(np.clip(d0 @ d1, -1, 1))
    return poly[0][1] + r * np.tan(turn / 2)


def receiver(ch):
    g = 'body'; s0 = _face_start_y()
    holes = []
    for box, r in ((SLOT, 5.5), (PORT, 5.0)):
        (za, zb), (ya, yb) = box['z'], box['y']
        holes.append(S.rrect_loop(yb - ya, zb - za, r, cx=(ya + yb) / 2 - s0, cy=(za + zb) / 2))
    S.polytube(ch, 'rec', REC_POLY, REC_R, REC_Z[0], REC_Z[1], REC_WALL, BODY, 'rec', 'rec_in', g, face_holes={0: holes}, density=1.0,
               in_density=.25, end_bevel=1.6)
    # a rear sight base on the receiver bridge and a recoil-lug screw seen from below
    base = F([(71.0, 65.0), (97.0, 65.0), (95.0, 71.5), (73.0, 71.5)], [0, 0, 2.0, 2.0])
    S.xplate(ch, 'rbase', base, -8.0, 8.0, BODY, 'steel_dark', g, b_left=1.0, b_right=1.0, density=.9)
    # straps that break the long box: a rear bridge band and a front ring band (proud of the receiver by 1.2 mm)
    big = [(x * (1 + 1.3 / 15.0), BORE_Y + (y - BORE_Y) * (1 + 1.3 / 22.0)) for x, y in REC_POLY]
    for nm, z0, z1 in (('strap.r', REC_Z[0] - 1.0, 68.0), ('strap.f', 287.0, REC_Z[1] + 1.0)):
        S.zsolid(ch, nm, big, REC_R + 1.0, z0, z1, BODY, 'steel_dark', g, b0=1.0, b1=1.0, density=.8)
    S.revolve(ch, 'rbase.screw', [(0, 0), (0, 2.8), (1.0, 2.8), (1.4, 0)], (0, 71.5, 84.0), (0, 1, 0), BODY, "steel", g, nseg=12)


def barrel(ch):
    """A round barrel from the breech to the lantern brake, floating free over the fore-end; a front sight base
    collar under the game's front ring."""
    g = 'body'
    prof = [(BREECH_Z, 7.6), (BREECH_Z, 14.0), (345.0, 14.0), (360.0, 13.0), (BRAKE_Z[0] + 3.0, 9.6)]
    # ref (1,0,0): angle 0 is +x, pi/2 is +y. Upper half (visible) and lower half (over the fore-end) as two charts.
    S.revolve(ch, 'barrel.hi', prof, (0, BORE_Y, 0), (0, 0, 1), BODY, 'barrel', g, ref=(1, 0, 0), nseg=14, a0=0.0, a1=np.pi)
    S.revolve(ch, 'barrel.lo', prof, (0, BORE_Y, 0), (0, 0, 1), BODY, 'barrel', g, ref=(1, 0, 0), nseg=14, a0=np.pi, a1=2 * np.pi)
    S.revolve(ch, 'collar.r', [(REC_Z[1] - 1.0, 13.8), (REC_Z[1] - 1.0, 16.0), (REC_Z[1], 17.0), (308.0, 17.0), (309.0, 16.0), (309.0, 13.8)],
              (0, BORE_Y, 0), (0, 0, 1), BODY, 'steel_dark', g, nseg=32)
    fb = F([(312.0, 56.0), (334.0, 56.0), (331.0, 66.0), (315.0, 66.0)], [0, 0, 2.5, 2.5])
    S.xplate(ch, 'fbase', fb, -6.5, 6.5, BODY, 'steel_dark', g, b_left=1.0, b_right=1.0, density=.9)
    S.revolve(ch, 'fband', [(311.0, 13.6), (311.0, 15.2), (312.0, 16.0), (334.0, 16.0), (335.0, 15.2), (335.0, 13.4)], (0, BORE_Y, 0), (0, 0, 1),
              BODY, 'steel_dark', g, nseg=32)
    S.disc(ch, 'chamber.mouth', (0, BORE_Y, BREECH_Z + .3), (0, 0, -1), 7.7, BODY, 'cavity', g, density=.3)


BRAKE_Z = (708.0, MUZZLE_Z)
BRAKE_R = 14.5


def brake(ch):
    """A lantern brake: an octagonal cage with tall windows in its side flats (dim marsh-light inside) and a domed cap."""
    g = 'body'; z0, z1 = BRAKE_Z
    ang = np.radians(22.5 + 45 * np.arange(8)); poly = np.stack([BRAKE_R * np.cos(ang), BORE_Y + BRAKE_R * np.sin(ang)], 1)
    L = 2 * BRAKE_R * np.sin(np.radians(22.5)); r = 1.6; t = r * np.tan(np.radians(22.5)); flat = L - 2 * t
    win = [dict(loop=S.rrect_loop(flat - 3.4, 30.0, 2.4, cx=flat / 2, cy=(z0 + z1) / 2 + 1.0), depth=8.0, b=.6, floor_material='lantern_glow')]
    S.zsolid(ch, 'brake', poly, r, z0, z1, BODY, 'brake', g, face_holes={k: win for k in (0, 2, 3, 4, 6, 7)}, b0=1.4, b1=1.6, density=1.0)
    S.disc(ch, 'brake.bore', (0, BORE_Y, z1 + .05), (0, 0, 1), 5.5, BODY, 'cavity', g, density=.3)
    S.revolve(ch, 'brake.ring', [(z0 - 6.0, 9.4), (z0 - 6.0, 11.5), (z0 - 5.0, 12.4), (z0, 12.4), (z0, 9.4)], (0, BORE_Y, 0), (0, 0, 1), BODY, 'brake', g, nseg=28)


# ============================================================================================ stock
def _ss(e0, e1, x):
    t = np.clip((np.asarray(x, float) - e0) / (e1 - e0), 0, 1); return t * t * (3 - 2 * t)


BUTT_Z = -412.0
FORE_TIP = 528.0
NOSE = 17.0                     # the fore-end ends in a rounded dome this long
BOX = dict(z=(96.0, 168.0), y=(-36.0, -9.0), x=15.0)
SEC_N = 2.5                     # superellipse exponent of the stock sections: full flanks, rolled edges
# r3 sculpted stock (one lofted surface, LUTHIER-style): side elevation and half widths per station
#   z, low (belly / grip / fore-end underside), high (comb / wrist / fore-end top), half width low, half width high
STATIONS = np.array([
    (-412, -132.0, 37.0, 17.0, 14.0), (-405, -130.5, 38.6, 18.6, 15.4), (-390, -125.0, 39.8, 19.6, 16.4),
    (-340, -108.0, 41.0, 20.5, 17.0), (-290, -92.0, 40.6, 20.6, 17.0), (-245, -80.5, 38.8, 20.2, 16.6),
    (-212, -73.5, 35.2, 19.6, 16.0), (-192, -71.0, 31.8, 19.0, 15.4),                     # belly rising into the throat
    (-180, -72.5, 29.6, 18.6, 15.0), (-170, -77.5, 28.0, 18.4, 14.6), (-161, -86.0, 26.6, 18.4, 14.2),
    (-153, -95.5, 25.6, 18.6, 14.0), (-145, -102.5, 24.8, 18.9, 14.0), (-135, -106.4, 24.2, 19.1, 14.0),   # grip back, palm
    (-124, -107.2, 23.9, 19.1, 14.0), (-114, -105.0, 23.7, 18.9, 14.0), (-106, -98.5, 23.6, 18.5, 14.0),    # grip bottom
    (-99, -88.5, 23.5, 18.0, 14.0), (-90, -74.0, 23.5, 17.4, 14.4), (-76, -55.0, 23.8, 17.0, 15.2),         # grip front
    (-60, -36.0, 24.2, 17.0, 16.0), (-42, -21.5, 24.8, 17.6, 17.0), (-22, -13.0, 25.3, 18.6, 18.0),
    (0, -10.0, 25.5, 19.5, 19.0), (28, -9.6, 25.0, 20.0, 19.4), (55, -10.0, 19.5, 20.4, 19.6), (80, -10.0, 16.0, 20.5, 19.6),
    (170, -10.2, 16.0, 20.8, 19.8), (215, -10.8, 16.0, 21.2, 20.0), (265, -10.2, 16.4, 20.8, 19.8),         # support swell
    (292, -9.8, 18.0, 20.4, 19.4), (306, -9.2, 26.0, 20.0, 19.0), (322, -8.8, 32.6, 19.6, 18.6),
    (380, -9.4, 33.6, 20.2, 19.0), (440, -8.4, 33.6, 19.6, 18.4), (478, -5.0, 33.2, 18.4, 17.2),            # fore-end swell
    (506, 0.5, 32.2, 16.6, 15.6), (FORE_TIP, 6.0, 30.6, 14.8, 14.0)])
from scipy.interpolate import PchipInterpolator  # noqa: E402
ELEV = PchipInterpolator(STATIONS[:, 0], STATIONS[:, 1:], axis=0)


def stock_top(z): return ELEV(np.asarray(z, float))[..., 1]
def stock_low(z): return ELEV(np.asarray(z, float))[..., 0]


def stock_point(z, th):
    """Surface point of the stock at station z (mm) and loop angle th (0 = right flank, pi/2 = top)."""
    z = np.asarray(z, float); th = np.asarray(th, float)
    low, high, wl, wh = np.moveaxis(ELEV(z), -1, 0)
    c, s = np.cos(th), np.sin(th); e = 2.0 / SEC_N
    cs = np.sign(c) * np.abs(c) ** e; sn = np.sign(s) * np.abs(s) ** e
    yk = (1 + sn) / 2
    w = wl + (wh - wl) * _ss(.2, .95, yk)
    # a raised cheek piece on the left of the comb (defined edges), a palm swell on both sides of the grip
    cheek = _ss(-384, -362, z) * _ss(-218, -242, z) * _ss(.46, .58, yk) * _ss(.93, .84, yk)
    palm = np.exp(-((z + 126) / 24) ** 2) * np.exp(-((yk - .2) / .17) ** 2)
    w = w + np.where(c < 0, 4.2 * cheek, 0) + palm * np.where(c > 0, 3.0, 2.2)
    x = cs * w; y = low + (high - low) * yk
    # a rounded dome at the fore-end tip
    t = np.clip((z - (FORE_TIP - NOSE)) / NOSE, 0, 1); f = np.sqrt(np.clip(1 - t * t, 0, 1))
    mid = (low + high) / 2; x = x * f; y = mid + (y - mid) * f
    zz = z + 0 * x
    return np.stack([x, y, zz], -1)


# loop angle ranges (deg) for the charts: flanks dense, top and underside lighter
STOCK_ARCS = [(-25, 25, 'R'), (25, 70, 'RT'), (70, 110, 'T'), (110, 155, 'LT'), (155, 205, 'L'), (205, 250, 'LB'), (250, 290, 'B'), (290, 335, 'RB')]
STOCK_ZONES = [(BUTT_Z, -300.0), (-300.0, -192.0), (-192.0, -96.0), (-96.0, 50.0), (50.0, 175.0), (175.0, 300.0), (300.0, 420.0), (420.0, FORE_TIP)]


def _stations(z0, z1):
    zs = [z0]
    while zs[-1] < z1 - 1e-6:
        z = zs[-1]
        d = 3.0 if -200 < z < -40 else (2.2 if z > FORE_TIP - NOSE - 1 else 6.0)
        zs.append(min(z1, z + d))
    return np.unique(np.r_[zs, STATIONS[(STATIONS[:, 0] > z0) & (STATIONS[:, 0] < z1), 0]])


def stock(ch):
    """The bog-oak stock as one sculpted, lofted surface: a rounded Monte Carlo comb with a raised left cheek piece, a
    full curved pistol grip with a palm swell flowing into the wrist, a smooth belly line to the toe, the action
    inletted (the receiver flanks show above the wood), and a fore-end that swells a little and ends in a rounded dome."""
    g = 'body'
    for k, (z0, z1) in enumerate(STOCK_ZONES):
        us = _stations(z0, z1)
        for a0, a1, tag in STOCK_ARCS:
            vs = np.radians(np.linspace(a0, a1, 7))
            ch.append(kit.surface('stock.%s.%d' % (tag, k), stock_point, us, vs, BODY, 'wood', g, outward=None, flip=True, density=1.0))
    # orientation: flip so normals point away from the section centre
    for c in ch:
        if not c.name.startswith('stock.'): continue
        P = c.P * 1000; low, high = stock_low(P[:, 2]), stock_top(P[:, 2]); cen = np.stack([0 * P[:, 0], (low + high) / 2, P[:, 2]], 1)
        if (c.N * (P - cen)).sum() < 0:
            c.N = -c.N; c.T = c.T[:, [0, 2, 1]]
    # rubber butt pad: the butt section, grown a little, rolled at its rear edge
    def pad(V, T):
        V = np.asarray(V, float); base = stock_point(np.full_like(T, BUTT_Z), T); low, high = stock_low(BUTT_Z), stock_top(BUTT_Z)
        cen = np.array([0, (low + high) / 2]); d = base[..., :2] - cen; r = np.linalg.norm(d, axis=-1, keepdims=True)
        roll = 4.0 * (1 - np.sqrt(np.clip(1 - ((V - .55) / .45).clip(0, 1) ** 2, 0, 1)))
        xy = base[..., :2] + d / np.maximum(r, 1e-6) * (.7 - roll)[..., None]
        z = BUTT_Z + 1.0 - 17.0 * V
        return np.stack([xy[..., 0], xy[..., 1], z + 0 * xy[..., 0]], -1)
    S.loft(ch, 'buttpad', lambda V, T: pad(V, T * 2 * np.pi), np.r_[0, .3, .55, .7, .82, .91, .97, 1.0], BODY, 'rubber', g, nu=64, density=.5, cap0=False, cap1=True)
    for name, z in (('stud.f', 462.0), ('stud.r', -318.0)):
        n = (0, -1, 0) if z > 0 else _u((0, -1, -.28))
        S.revolve(ch, name, [(0, 0), (0, 5.0), (2.5, 5.0), (3.0, 3.6), (8.0, 3.6), (9.0, 4.8), (12.0, 4.8), (12.5, 0)], (0, float(stock_low(z)) + 2.0, z), n,
                  BODY, 'steel_dark', g, nseg=14)


def bottom_metal(ch):
    """Steel trigger guard loop (one piece with the magazine box's front tang), trigger, and the deep magazine box with
    a hinged floorplate and a latch."""
    g = 'body'
    out = F([(-30.0, -2.0), (BOX['z'][0] + 2.0, -2.0), (BOX['z'][0] + 2.0, -12.0), (62.0, -14.0), (40.0, -48.0), (-2.0, -52.0), (-24.0, -40.0)],
            [0, 0, 4.0, 10.0, 12.0, 12.0, 8.0])
    hole = F([(-18.0, -7.5), (50.0, -7.5), (36.0, -42.0), (2.0, -45.5), (-14.0, -35.0)], [3.0, 8.0, 9.0, 9.0, 6.0])
    S.xplate(ch, 'guard', out, -5.5, 5.5, BODY, 'steel_dark', g, b_left=1.6, b_right=1.6, through=[dict(loop=hole, b=1.2)], density=1.0)
    trig = F([(10.0, -5.0), (19.0, -5.0), (21.0, -15.0), (20.0, -27.0), (17.5, -36.0), (11.5, -36.0), (13.5, -24.0), (12.5, -13.0)],
             [1.0, 1.0, 5.0, 5.0, 2.5, 2.5, 3.0, 3.0])
    S.xplate(ch, 'trigger', trig, -3.0, 3.0, BODY, 'bronze', g, b_left=.7, b_right=.7, density=1.4)
    (z0, z1), (y0, y1), hx = BOX['z'], BOX['y'], BOX['x']
    S.xplate(ch, 'box', F([(z0, y0 + 2.0), (z1 - 6.0, y0 + 2.0), (z1, y0 + 8.0), (z1, 2.0), (z0, 2.0)], [3.0, 5.0, 5.0, 0, 0]), -hx, hx, BODY, 'box', g,
             b_left=2.0, b_right=2.0, density=1.0)
    S.yplate(ch, 'floorplate', F([(z0 - 2.0, -hx - 1.0), (z1 - 7.0, -hx - 1.0), (z1 - 7.0, hx + 1.0), (z0 - 2.0, hx + 1.0)], 4.0), y0 - 1.2, y0 + 2.4,
             BODY, 'box', g, b_bottom=1.2, b_top=.4, density=1.0)
    S.xplate(ch, 'latch', F([(z1 - 12.0, y0 + 1.0), (z1 - 2.0, y0 + 4.0), (z1 - 4.0, y0 + 9.0), (z1 - 13.0, y0 + 6.0)], 1.2), -4.0, 4.0, BODY, 'bronze', g,
             b_left=.6, b_right=.6, density=1.0)


# ============================================================================================ round (s85#13)
ROUND_R = 5.7


def round_(ch):
    """One long rimless round, bounds centre on the magazine home (it is held, offered and loaded by that centre)."""
    g = 'round'; L = 62.0; a = D.MAG_HOME[2] - (L - .05) / 2; y = D.MAG_HOME[1]   # the primer disc sits .05 behind the case head
    S.revolve(ch, 'round.case', [(a, 0), (a, 5.2), (a + .8, ROUND_R), (a + 2.0, ROUND_R), (a + 2.6, 4.8), (a + 3.6, 4.8), (a + 4.4, ROUND_R),
                                 (a + 40.0, 5.5), (a + 44.0, 3.9), (a + 47.0, 3.8)], (0, y, 0), (0, 0, 1), ROUND, 'brass', g, nseg=20)
    S.revolve(ch, 'round.bullet', [(a + 47.0, 3.8), (a + 52.0, 3.7), (a + 58.0, 2.4), (a + 61.6, .8), (a + L, 0)], (0, y, 0), (0, 0, 1), ROUND, 'copper', g, nseg=20)
    S.disc(ch, 'round.primer', (0, y, a - .05), (0, 0, -1), 2.0, ROUND, 'primer', g, density=.8)


def slot_anchors(charts):
    """The round's bounds centre is the home already (x 0, y on the axis, z centred); nothing to anchor."""
    return {}


# ============================================================================================ bolt group (s85#14, #15)
SHROUD_Z = (12.0, 54.0)
SHROUD_POLY = [(12.5, 33.5), (12.5, 53.0), (7.0, 59.5), (-7.0, 59.5), (-12.5, 53.0), (-12.5, 33.5), (-7.0, 30.5), (7.0, 30.5)]
BOLT_R = 8.5
STEM_ROOT = (4.0, 51.5, D.CHARGING[2])
KNOB_C = (41.0, 35.0, 176.0)


def bolt_bottom(z):
    """Lowest y of the bolt group at rest at model z (body r 8.5, shroud bottom 30.5)."""
    if SHROUD_Z[0] <= z <= SHROUD_Z[1]: return 30.5
    if SHROUD_Z[1] < z <= BOLT_FACE_Z: return BORE_Y - BOLT_R
    return 1e9


def bolt_group(ch):
    g = 'bolt'
    S.revolve(ch, 'bolt.body', [(SHROUD_Z[1] - 2.0, BOLT_R), (BOLT_FACE_Z - 1.2, BOLT_R), (BOLT_FACE_Z, 7.4), (BOLT_FACE_Z, 0)], (0, BORE_Y, 0), (0, 0, 1),
              BOLT, 'boltsteel', g, nseg=24)
    # locking-lug collar at the handle root
    S.revolve(ch, 'bolt.collar', [(D.CHARGING[2] - 9.0, BOLT_R - .2), (D.CHARGING[2] - 8.0, 9.8), (D.CHARGING[2] + 8.0, 9.8), (D.CHARGING[2] + 9.0, BOLT_R - .2)],
              (0, BORE_Y, 0), (0, 0, 1), BOLT, 'steel_dark', g, nseg=24)
    S.xplate(ch, 'extractor', F([(BOLT_FACE_Z - 30.0, BORE_Y - 2.4), (BOLT_FACE_Z + .2, BORE_Y - 2.4), (BOLT_FACE_Z + .2, BORE_Y + 2.4),
                                 (BOLT_FACE_Z - 30.0, BORE_Y + 2.4)], 1.0), 7.2, 9.4, BOLT, 'steel_dark', g, b_left=.3, b_right=.4, density=.6)
    S.zsolid(ch, 'shroud', SHROUD_POLY, 3.0, SHROUD_Z[0], SHROUD_Z[1], BOLT, 'shroud', g, b0=2.4, b1=1.2, density=1.0)
    # cocking-piece knob behind the shroud
    S.revolve(ch, 'cocker', [(SHROUD_Z[0] + .5, 0), (SHROUD_Z[0] + .5, 6.5), (SHROUD_Z[0] - 4.0, 6.5), (SHROUD_Z[0] - 6.5, 5.0), (SHROUD_Z[0] - 7.5, 0)],
              (0, BORE_Y, 0), (0, 0, 1), BOLT, 'steel_dark', g, nseg=20)
    # the handle (slot 15): stem out of the collar's top-right, swept down and a little back to a root-burl knob
    p = np.array([STEM_ROOT, (16.0, 49.5, 184.0), (30.0, 44.0, 181.0), (KNOB_C[0] - 7.0, KNOB_C[1] + 6.0, KNOB_C[2] + 2.0)], float)
    t = np.linspace(0, 1, 14)[:, None]; path = (1 - t) ** 3 * p[0] + 3 * (1 - t) ** 2 * t * p[1] + 3 * (1 - t) * t * t * p[2] + t ** 3 * p[3]
    th = np.linspace(0, 2 * np.pi, 13)[:-1]; sec = np.stack([np.cos(th), np.sin(th)], 1)
    ch.append(sweep3('knob.stem', path, sec * 4.4, HANDLE, 'steel_dark', 'bolt', density=.8))
    d = _u(np.array(KNOB_C) - p[2])

    def knob(u, v):
        s, c = np.sin(u), np.cos(u)
        rr = 10.0 * s * (1 + .10 * np.sin(3 * v) * s) * (1 - .25 * (1 - c) / 2)
        e1 = _u(np.cross(d, (0, 0, 1))); e2 = np.cross(d, e1)
        return np.array(KNOB_C) + (-c * 12.0)[..., None] * d + (rr * np.cos(v))[..., None] * e1 + (rr * np.sin(v))[..., None] * e2
    ch.append(kit.surface('knob', knob, np.linspace(.02, np.pi - .02, 17), np.linspace(0, 2 * np.pi, 29), HANDLE, 'burl', 'bolt',
                          outward=('away', KNOB_C), wrap_v=True, density=1.2))


# ============================================================================================ texel budget
def _n(*prefixes): return lambda c: c.name.startswith(prefixes)


DENSITY = [
    # hidden: inside the receiver, the receiver bottom and its strap bottoms inside the wood, the bolt body, the bores
    (_n('rec.in', 'rec.f0.slot', 'bolt.body', 'chamber', 'brake.bore'), .25),
    (_n('rec.f7', 'rec.f8', 'rec.f9', 'rec.r7', 'rec.r8', 'rec.r9', 'rec.r0'), .12),
    (_n('strap.r.f7', 'strap.r.f8', 'strap.r.f9', 'strap.f.f7', 'strap.f.f8', 'strap.f.f9', 'strap.r.r7', 'strap.r.r8', 'strap.r.r9', 'strap.r.r0',
        'strap.f.r7', 'strap.f.r8', 'strap.f.r9', 'strap.f.r0'), .12),
    (_n('rec.f0', 'rec.f6'), 2.2), (_n('rec'), 1.75),
    (_n('shroud.f0', 'shroud.f4'), 2.2), (_n('shroud'), 1.1),
    # stock: flanks carry the carving; the top under the receiver is hidden; underside lighter
    (_n('stock.T.4', 'stock.T.5'), .12),
    (_n('stock.R.', 'stock.L.', 'stock.RB.', 'stock.LB.'), 1.75), (_n('stock'), 1.6),
    (_n('buttpad'), .35),
    (_n('barrel.lo'), .25), (_n('barrel'), .55), (_n('rbase'), 1.2), (_n('collar', 'fband', 'fbase'), .7), (_n('strap'), .75), (_n('brake'), .75),
    (_n('guard'), .7), (_n('trigger', 'latch'), .9), (_n('box.c'), 2.2), (_n('box'), 1.75), (_n('floorplate'), .8), (_n('stud'), .35),
    (_n('round'), .6), (_n('knob'), 1.2), (_n('cocker', 'extractor'), .45), (_n('bolt.collar'), .7),
]


def build():
    ch = []
    receiver(ch); barrel(ch); brake(ch); stock(ch); bottom_metal(ch); round_(ch); bolt_group(ch)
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

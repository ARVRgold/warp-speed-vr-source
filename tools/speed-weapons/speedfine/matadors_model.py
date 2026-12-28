"""MATADORS DOLLHOUSE: an original sawn-off double-barrel coach pistol for Warp Speed's `matadors` (a pair; one mesh
serves both hands, unmirrored), built as clean separate solids (millimetres, model space). Design:
~/ashfall/campaign/speed/weapons/matadors/DESIGN.md. Datums: matadors_datums.py.

One slot (the game's dual-matadors.json part Body; nothing moves relative to the gun):
  body (dual-matadors#0)  two side-by-side barrels with open bores, top and bottom ribs and a bead; a boxlock action
                          with fences, porcelain cameos in silver bezels, hinge and hammer pins; twin exposed hammers
                          and a top lever; double triggers in a rounded guard; a walnut pistol-grip stock with a silver
                          grip cap; a walnut splinter fore-end
"""
import numpy as np
from fine import kit
from . import shapes as S
from . import matadors_datums as D

BODY = 'dual-matadors#0'
ART_OFFSET = {'dual-matadors': (0, 0, 0)}
EMPTY_SLOTS = []
GROUPS = ('body',)


def F(pts, r, seg=1.5):
    return S.fillet_loop(np.asarray(pts, float), r, seg)


def smoothstep(a, b, x):
    t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


# ============================================================================================ barrels
BX, BY = 18.5, D.SECRET[0][1]          # barrel centres x +-18.5, y 69.4 (the game's bore labels sit inside)
BR0, BR1 = 16.0, 15.0                  # outer radius at the breech and the muzzle
BORE_R = 10.0
BZ0, BZ1 = 24.0, D.MUZZLE[2]           # breech face, muzzle
BAND_B, BAND_M = (25.0, 38.0), (341.0, 358.0)   # silver lace bands round the barrels


def barrel_r(z):
    return BR0 + (BR1 - BR0) * np.clip((np.asarray(z, float) - BZ0) / (BZ1 - BZ0), 0, 1)


def barrels(ch):
    g = 'body'
    for sgn in (1, -1):
        o = (sgn * BX, BY, 0.0); tag = 'r' if sgn > 0 else 'l'
        S.revolve(ch, 'barrel.%s' % tag, [(BZ0 - 1.0, BR0), (BZ1 - 2.2, BR1), (BZ1 - .6, BR1 - .5), (BZ1, BR1 - 1.6)], o, (0, 0, 1), BODY, 'barrel', g,
                  nseg=44, density=1.0)
        S.disc(ch, 'muzzle.%s' % tag, (sgn * BX, BY, BZ1), (0, 0, 1), BR1 - 1.6, BODY, 'barrel', g, r_in=BORE_R + .6, density=1.0)
        S.revolve(ch, 'crown.%s' % tag, [(BZ1, BORE_R + .6), (BZ1 - .7, BORE_R)], o, (0, 0, 1), BODY, 'barrel', g, nseg=44, inward=True, density=1.0)
        S.revolve(ch, 'bore.%s' % tag, [(BZ1 - .7, BORE_R), (BZ1 - 60.0, BORE_R)], o, (0, 0, 1), BODY, 'cavity', g, nseg=24, inward=True, density=.2)
        S.disc(ch, 'boreend.%s' % tag, (sgn * BX, BY, BZ1 - 60.0), (0, 0, 1), BORE_R + .1, BODY, 'cavity', g, density=.1)
    # top rib: a raised sighting rib between the barrels, lower at the muzzle; an ivory bead near the muzzle
    S.xplate(ch, 'rib', F([(BZ0, 74.0), (BZ1 - 2.0, 74.0), (BZ1 - 2.0, 86.6), (BZ0, 88.4)], [0, 0, 1.0, 1.0]), -4.6, 4.6, BODY, 'barrel', g,
             b_left=1.0, b_right=1.0, density=.9)
    S.xplate(ch, 'brib', F([(BZ0, 50.5), (BZ1 - 3.0, 50.5), (BZ1 - 3.0, 62.0), (BZ0, 62.0)], [0, 1.0, 0, 0]), -4.4, 4.4, BODY, 'barrel', g,
             b_left=.8, b_right=.8, density=.6)
    # tarnished silver bands round each barrel at the breech and the muzzle (lace relief painted on them)
    for sgn in (1, -1):
        for nm, (z0, z1) in (('bandb', BAND_B), ('bandm', BAND_M)):
            r0, r1 = float(barrel_r(z0)), float(barrel_r(z1))
            S.revolve(ch, '%s.%s' % (nm, 'r' if sgn > 0 else 'l'), [(z0, r0 - .2), (z0 + .35, r0 + .45), (z0 + .8, r0 + .7), (z1 - .8, r1 + .7), (z1 - .35, r1 + .45), (z1, r1 - .2)],
                      (sgn * BX, BY, 0.0), (0, 0, 1), BODY, 'silver', g, nseg=44, density=1.0)
    S.revolve(ch, 'bead', [(-2.7, 0), (-2.4, 1.3), (-1.3, 2.4), (0, 2.7), (1.3, 2.4), (2.4, 1.3), (2.7, 0)], (0, 88.6, BZ1 - 12.0), (0, 1, 0), BODY, 'porcelain', g,
              nseg=16, density=1.2)
    S.xplate(ch, 'beadbase', F([(BZ1 - 16.0, 85.8), (BZ1 - 8.0, 85.8), (BZ1 - 9.0, 88.8), (BZ1 - 15.0, 88.8)], [0, 0, .8, .8]), -2.4, 2.4, BODY, 'silver', g,
             b_left=.5, b_right=.5, density=1.0)


# ============================================================================================ action
RHW = 32.0                     # receiver half width (flat flanks: the cameo canvas)
REC_BEV = 3.0
REC_PROFILE = [(-26.0, 12.0), (94.0, 12.0), (106.0, 28.0), (104.5, 49.0), (97.0, 55.0), (24.0, 55.0), (24.0, 84.0), (14.0, 90.0), (-14.0, 92.0),
               (-28.0, 84.0)]
REC_R = [7.0, 12.0, 10.0, 5.0, 5.0, 2.0, 5.0, 10.0, 8.0, 6.0]
CAMEO = dict(z=-2.0, y=50.0, a=15.5, b=21.0, ring=3.6)       # porcelain oval semi axes (z, y) and bezel width, on the standing breech
PANEL = dict(z0=27.0, z1=88.0, y0=16.0, y1=51.0, r=5.0)  # the action-bar relief panel (paint), the sleeping doll inside it
PCAM = dict(u=-14.0, y=33.5, a=10.5, b=7.75, ring=2.4)    # the sleeping doll's head lying in the panel: u from the panel centre
                                                          # toward the muzzle on the right flank, toward the grip on the left
FCAM = dict(z=172.0, y=34.0, a=12.5, b=16.5, ring=3.0)    # the fore-end face medallion
CAMEO_X = (RHW - 1.0, RHW + 1.9)
BEZEL_X = (RHW - 1.0, RHW + 1.3)


def oval(cz, cy, a, b, seg=1.0):
    n = max(24, int(np.ceil(2 * np.pi * max(a, b) / seg))); t = np.linspace(0, 2 * np.pi, n, endpoint=False)
    return np.stack([cz + a * np.cos(t), cy + b * np.sin(t)], 1)


def pcam_z(sgn):
    zm = (PANEL['z0'] + PANEL['z1']) / 2; return zm + sgn * PCAM['u']


def action(ch):
    g = 'body'
    S.xplate(ch, 'rec', F(REC_PROFILE, REC_R), -RHW, RHW, BODY, 'rec', g, b_left=REC_BEV, b_right=REC_BEV, density=1.0)
    # fences: rounded domes round each barrel's breech, standing proud of the breech
    for sgn in (1, -1):
        prof = [(BZ0 - 15.0 + 15.0 * (1 - np.cos(a)), (BR0 + .6) * np.sin(a)) for a in np.linspace(0, np.pi / 2, 9)] + [(BZ0 + 1.0, BR0 + .6)]
        S.revolve(ch, 'fence.%s' % ('r' if sgn > 0 else 'l'), prof, (sgn * BX, BY, 0.0), (0, 0, 1), BODY, 'rec', g, nseg=40, density=1.0)
    # cameos: a raised porcelain oval in a silver bezel on each flank
    c = CAMEO
    for sgn in (1, -1):
        tag = 'r' if sgn > 0 else 'l'
        outer = oval(c['z'], c['y'], c['a'] + c['ring'], c['b'] + c['ring']); inner = oval(c['z'], c['y'], c['a'] + .2, c['b'] + .2)
        x0, x1 = BEZEL_X if sgn > 0 else (-BEZEL_X[1], -BEZEL_X[0])
        S.xplate(ch, 'bezel.%s' % tag, outer, x0, x1, BODY, 'silver', g, b_left=.9 if sgn < 0 else 0.0, b_right=.9 if sgn > 0 else 0.0,
                 cap0=sgn > 0, cap1=sgn < 0, through=[dict(loop=inner, b=.3)], density=1.6)
        x0, x1 = CAMEO_X if sgn > 0 else (-CAMEO_X[1], -CAMEO_X[0])
        S.xplate(ch, 'cameo.%s' % tag, oval(c['z'], c['y'], c['a'], c['b'], .8), x0, x1, BODY, 'porcelain', g, b_left=1.6 if sgn < 0 else 0.0,
                 b_right=1.6 if sgn > 0 else 0.0, cap0=sgn > 0, cap1=sgn < 0, ns=4, density=2.6)
        # the sleeping doll's head in the action-bar panel: a raised porcelain oval (lying) in a beaded silver bezel
        p = PCAM; zc = pcam_z(sgn)
        outer = oval(zc, p['y'], p['a'] + p['ring'], p['b'] + p['ring'], 1.3); inner = oval(zc, p['y'], p['a'] + .2, p['b'] + .2, 1.3)
        x0, x1 = (RHW - 1.0, RHW + 1.0) if sgn > 0 else (-RHW - 1.0, -RHW + 1.0)
        S.xplate(ch, 'pbezel.%s' % tag, outer, x0, x1, BODY, 'silver', g, b_left=.7 if sgn < 0 else 0.0, b_right=.7 if sgn > 0 else 0.0,
                 cap0=sgn > 0, cap1=sgn < 0, through=[dict(loop=inner, b=.25)], density=1.6)
        x0, x1 = (RHW - 1.0, RHW + 1.6) if sgn > 0 else (-RHW - 1.6, -RHW + 1.0)
        S.xplate(ch, 'pcameo.%s' % tag, oval(zc, p['y'], p['a'], p['b'], .7), x0, x1, BODY, 'porcelain', g, b_left=1.2 if sgn < 0 else 0.0,
                 b_right=1.2 if sgn > 0 else 0.0, cap0=sgn > 0, cap1=sgn < 0, ns=4, density=2.6)
        # hinge pin at the knuckle, hammer pivots, trigger pin
        for nm, (z, y, r) in (('hinge', (95.0, 30.0, 6.0)), ('hpin', (-6.0, 83.5, 3.6)), ('tpin', (44.0, 18.0, 3.0))):
            S.revolve(ch, '%s.%s' % (nm, tag), [(-.8, 0), (-.8, r), (.3, r), (1.0, r - .8), (1.2, 0)], (sgn * RHW, y, z), (sgn, 0, 0), BODY, 'silver', g,
                      nseg=20 if r > 4 else 14, density=1.2)


def hammers(ch):
    """Twin exposed hammers with long spurs curling back over the tang; a short top lever between them."""
    g = 'body'
    out = F([(-16.0, 82.0), (-2.0, 82.0), (6.0, 93.0), (5.0, 101.0), (-2.0, 103.0), (-10.0, 101.0), (-19.0, 109.0), (-27.0, 113.5), (-31.0, 110.5),
             (-25.0, 104.0), (-19.0, 94.0)], [3.0, 3.0, 2.5, 2.5, 3.0, 4.0, 4.0, 3.0, 2.5, 5.0, 4.0])
    for sgn in (1, -1):
        x0, x1 = sorted((sgn * 8.0, sgn * 15.0))
        S.xplate(ch, 'hammer.%s' % ('r' if sgn > 0 else 'l'), out, x0, x1, BODY, 'silver', g, b_left=1.2, b_right=1.2, density=1.5)
    lever = F([(-34.0, 87.0), (-6.0, 89.0), (-6.0, 94.5), (-30.0, 94.0), (-38.0, 91.5)], [2.0, 1.5, 1.5, 2.5, 2.0])
    S.xplate(ch, 'lever', lever, -4.0, 4.0, BODY, 'silver', g, b_left=1.0, b_right=1.0, density=1.2)


def lower(ch):
    g = 'body'
    out = F([(4.0, 14.0), (92.0, 14.0), (93.0, 2.0), (86.0, -22.0), (72.0, -40.0), (42.0, -45.0), (16.0, -38.0), (4.0, -18.0)],
            [0, 0, 6.0, 14.0, 12.0, 14.0, 12.0, 6.0])
    hole = F([(14.0, 9.0), (83.0, 9.0), (80.0, -15.0), (68.0, -33.0), (43.0, -37.5), (22.0, -31.0), (13.0, -15.0)], [4.0, 6.0, 10.0, 10.0, 12.0, 10.0, 5.0])
    S.xplate(ch, 'guard', out, -4.4, 4.4, BODY, 'silver', g, b_left=1.6, b_right=1.6, through=[dict(loop=hole, b=1.4)], density=1.2)
    for nm, dz, dy in (('trig.rear', 0.0, 0.0), ('trig.front', 22.0, 2.5)):
        t = F([(36.0 + dz, 13.0), (44.5 + dz, 13.0), (45.5 + dz, 0.0), (43.5 + dz, -13.0 + dy), (38.5 + dz, -25.5 + dy), (34.0 + dz, -26.5 + dy),
               (36.0 + dz, -14.0 + dy), (37.0 + dz, -1.0)], [0, 0, 5.0, 6.0, 3.0, 2.0, 5.0, 4.0])
        S.xplate(ch, nm, t, -3.2, 3.2, BODY, 'silver', g, b_left=1.0, b_right=1.0, density=1.4)


# ============================================================================================ grip (walnut pistol-grip stock)
GRIP_Y = (84.0, -114.0)
# backstrap: a rounded hump curving down from the tang into the frame, the web at the glove, a palm swell below it, then the
# heel flaring back into a rounded butt; front strap: a finger swell and the toe flaring forward
_GB = ([84.0, 80.0, 70.0, 56.0, 40.0, 24.0, 8.0, -8.0, -24.0, -40.0, -56.0, -72.0, -86.0, -98.0, -106.0, -111.0, -114.0],
       [-30.0, -39.0, -51.0, -64.0, -77.0, -88.0, -95.0, -100.5, -107.5, -115.5, -122.0, -126.5, -129.5, -133.0, -136.0, -138.0, -139.0])
_GF = ([84.0, 14.0, 6.0, -8.0, -24.0, -40.0, -56.0, -72.0, -88.0, -100.0, -108.0, -114.0],
       [-20.0, -18.0, -20.0, -28.0, -34.5, -42.5, -52.0, -60.0, -66.0, -69.0, -68.0, -66.5])
_GW = ([84.0, 40.0, 0.0, -8.0, -30.0, -48.0, -70.0, -90.0, -104.0, -114.0], [19.0, 20.5, 21.5, 21.7, 23.0, 24.2, 23.4, 23.8, 25.2, 26.0])


def grip_back(y): return np.interp(-np.asarray(y, float), -np.array(_GB[0]), _GB[1])
def grip_front(y): return np.interp(-np.asarray(y, float), -np.array(_GF[0]), _GF[1])
def grip_halfw(y): return np.interp(-np.asarray(y, float), -np.array(_GW[0]), _GW[1])


def _grip_sec(y, T):
    zb, zf = grip_back(y), grip_front(y); zc = (zb + zf) / 2; hd = (zf - zb) / 2
    a, b = S.superellipse(T, grip_halfw(y), hd, 2.7)
    e = smoothstep(GRIP_Y[0] - 6.0, GRIP_Y[0], y); k = 1 - .25 * e ** 2       # the wrist's top rolls in under the tang
    u = np.clip((GRIP_Y[1] + 7.0 - y) / 7.0, 0, 1); k = k * (1 - .1 * (1 - np.sqrt(1 - u * u)))   # the butt rounds in to the cap
    return a * k, zc + b * k


def grip(ch):
    y0, y1 = GRIP_Y

    def sec(V, T):
        y = y0 + V * (y1 - y0); a, z = _grip_sec(y, T + .25)            # the chart seam runs down the front strap
        return np.stack([a, y + 0 * a, z], -1)
    vs = np.r_[np.linspace(0, .06, 5), np.linspace(.06, 1.0, 48)[1:]]
    S.loft(ch, 'grip', sec, vs, BODY, 'wood', 'body', nu=60, density=1.0, cap0=True, cap1=False)
    # a larger tarnished-silver butt cap, proud of the wood all round with a rounded lower edge
    t = np.linspace(0, 1, 73)[:-1]; a, z = _grip_sec(y1, t); base = np.stack([z, a], 1)
    cap = S.offset(S.ccw(base), 3.2)
    S.yplate(ch, 'gcap', S.fillet_loop(cap[::3], 6.0, 1.2), y1 - 8.5, y1 + 3.0, BODY, 'silver', 'body', b_bottom=3.6, b_top=0.0, cap1=False, ns=5, density=1.1)


# ============================================================================================ fore-end (walnut)
FE_Z = (104.0, 262.0)
FE_TOP = 58.0


def fe_bot(z):
    z = np.asarray(z, float); return 10.0 + 22.0 * smoothstep(205.0, FE_Z[1], z) ** 1.2 + 13.0 * smoothstep(140.0, FE_Z[0], z)


def fe_halfw(z):
    z = np.asarray(z, float); return 29.0 - 3.0 * smoothstep(210.0, FE_Z[1], z)


def _fe_sec(z, T, n=5.0):
    yb = fe_bot(z); hb = (FE_TOP - yb) / 2; yc = (FE_TOP + yb) / 2
    a, b = S.superellipse(T, fe_halfw(z), hb, n)
    tip = smoothstep(FE_Z[1] - 9.0, FE_Z[1], z); r = np.sqrt(np.clip(1 - tip ** 2, 0, 1)) * .55 + .45 * (1 - tip)   # rounded nose
    r = np.where(z >= FE_Z[1] - 9.0, np.sqrt(np.clip(1 - ((z - (FE_Z[1] - 9.0)) / 9.6) ** 2, .02, 1)), 1.0)
    return a * r, yc + b * r


def fe_surface_x(z, y):
    """x of the fore-end's flank at (z, y) (for paint placement)."""
    yb = fe_bot(z); hb = (FE_TOP - yb) / 2; yc = (FE_TOP + yb) / 2; t = np.clip(np.abs((y - yc) / hb), 0, 1)
    return fe_halfw(z) * (1 - t ** 5) ** .2


def foreend(ch):
    def sec(V, T):
        z = FE_Z[0] + V * (FE_Z[1] - FE_Z[0]); a, y = _fe_sec(z, T + .75)       # the chart seam runs along the underside
        return np.stack([a, y, z + 0 * a], -1)
    vs = np.r_[np.linspace(0, .9, 26), np.linspace(.9, 1.0, 7)[1:]]
    S.loft(ch, 'fe', sec, vs, BODY, 'wood', 'body', nu=56, density=1.0, cap0=True, cap1=True)
    # the fore-end face: a raised porcelain oval in a beaded silver bezel on each side, like the action cameo
    f = FCAM
    for sgn in (1, -1):
        tag = 'r' if sgn > 0 else 'l'
        outer = oval(f['z'], f['y'], f['a'] + f['ring'], f['b'] + f['ring'], 1.5); inner = oval(f['z'], f['y'], f['a'] + .2, f['b'] + .2, 1.5)
        x0, x1 = (26.0, 30.6) if sgn > 0 else (-30.6, -26.0)
        S.xplate(ch, 'fbezel.%s' % tag, outer, x0, x1, BODY, 'silver', 'body', b_left=.9 if sgn < 0 else 0.0, b_right=.9 if sgn > 0 else 0.0,
                 cap0=sgn > 0, cap1=sgn < 0, through=[dict(loop=inner, b=.3)], density=1.6)
        x0, x1 = (26.0, 31.3) if sgn > 0 else (-31.3, -26.0)
        S.xplate(ch, 'fcameo.%s' % tag, oval(f['z'], f['y'], f['a'], f['b'], .8), x0, x1, BODY, 'porcelain', 'body', b_left=1.4 if sgn < 0 else 0.0,
                 b_right=1.4 if sgn > 0 else 0.0, cap0=sgn > 0, cap1=sgn < 0, ns=4, density=2.6)


# ============================================================================================ texel budget
def _n(*prefixes): return lambda c: c.name.startswith(prefixes)


DENSITY = [
    (_n('bore', 'boreend', 'brib'), .15), (_n('rec.c'), 1.35), (_n('rec'), 1.0), (_n('fence'), 1.0),
    (_n('cameo', 'pcameo', 'fcameo'), 2.8), (_n('bezel', 'pbezel', 'fbezel'), 1.6), (_n('bandb', 'bandm'), 1.5), (_n('hinge', 'hpin', 'tpin'), 1.0),
    (_n('barrel'), 1.25), (_n('muzzle', 'crown'), .8), (_n('rib'), .9), (_n('bead'), 1.2),
    (_n('hammer'), 1.4), (_n('lever'), 1.0), (_n('guard'), 1.1), (_n('trig'), 1.1),
    (_n('grip.cap'), .5), (_n('grip'), 1.25), (_n('gcap'), 1.0), (_n('fe.cap0'), .3), (_n('fe'), 1.25),
]


def build():
    ch = []
    barrels(ch); action(ch); hammers(ch); lower(ch); grip(ch); foreend(ch)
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

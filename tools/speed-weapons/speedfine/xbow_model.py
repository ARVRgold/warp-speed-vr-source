"""NIGHTJAR (xbow): an original heavy sniper crossbow for Warp Speed, built as separate solids in model millimetres
(modelScales 1: model mm = world mm). Design: ~/ashfall/campaign/speed/weapons/xbow/DESIGN.md. Datums: xbow_datums.py.

A night poacher built it from the wreck of a drowned boathouse: the stock and tiller are one tarred oar loom (a round shaft
flattened on top for the deck), the lower strut and pistol grip pegged to it make a skeleton stock; the fore-end keeps the
oar's leather sleeve and button. Two bronze rubbing strips are the rail with the flight groove between them. v0.3.0: the riser
is the boathouse figurehead, a carved nightjar's head, flat-crowned and huge-eyed, its gape wide open under the bolt, with a
bronze rowlock on its crown as the bolt rest; the limbs are its wings, a slim horn arm each under fifteen long flight feathers
and two rows of coverts, swept back over the string and tipped with bronze nock ferrules. A horn cleat on two bronze arms is
the cocking stirrup; a bronze latch box holds the string; a T-bar slide on the tiller flanks cocks it; an old brass spyglass
draw-tube with a leather wrap is the scope.

Slots (xbow.json parts Body, Body, Body, Magazine, Bolt, StringRest, StringDrawn; all in model space, ART_OFFSET 0):
  xbow#0 wood     the tarred oar loom (tiller + stock beam), pistol grip, lower strut, butt block
  xbow#1 bronze   rails, rowlock, latch box and claws, scope posts and rings, track plates, trigger and guard,
                  stirrup arms and cleat, limb clamps and tip ferrules, butt plate, roves
  xbow#2 soft     the head and wings, the spyglass, leather sleeve and button, lens glass
  xbow#3 Magazine the loaded bolt: shaft, nock, three vanes, bodkin head (bounds centre = D.MAG_HOME)
  xbow#4 Bolt     the T-bar cocking slide (crossbar, two knobs, carriage plates); moves back by BoltTravel (0..90)
  xbow#5 StringRest   the braced string, straight between the tip nocks (shown until cocked)
  xbow#6 StringDrawn  the drawn string, a V from the tip nocks to the latch (scaled in z by R27XbowString)
"""
import numpy as np
from scipy.interpolate import CubicSpline
from fine import kit
from . import shapes as S
from . import xbow_datums as D
from .mk18_model import sweep3
from .gl40_model import rev
from scipy.interpolate import PchipInterpolator

WOOD, BRONZE, SOFT, MAG, BOLT, SREST, SDRAWN = ('xbow#%d' % i for i in range(7))
SLOTS = (WOOD, BRONZE, SOFT, MAG, BOLT, SREST, SDRAWN)
ART_OFFSET = {'xbow': (0, 0, 0)}
EMPTY_SLOTS = []
BORE_Y = D.BORE_Y


def F(pts, r, seg=1.5):
    return S.fillet_loop(np.asarray(pts, float), r, seg)


def _u(v): v = np.asarray(v, float); return v / np.linalg.norm(v)


def smoothstep(a, b, x):
    t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


def dome(ch, name, center, normal, part, r=2.4, h=1.2, nseg=10, material='bronze', group='bronze', density=.5):
    prof = [(-.5, r), (0.0, r), (h * .55, r * .78), (h, 0.0)]
    S.revolve(ch, name, prof, center, normal, part, material, group, nseg=nseg, density=density, crisp=0.0 if nseg <= 8 else .02)


def rod(ch, name, pts, r, part, material, group, n=14, density=.5, step=.25, sec=None):
    p = np.asarray(pts, float); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    path = CubicSpline(s, p, axis=0, bc_type='natural')(np.linspace(0, s[-1], max(6, int(s[-1] * step))))
    if sec is None:
        th = np.linspace(0, 2 * np.pi, n + 1)[:-1]; sec = np.stack([r * np.cos(th), r * np.sin(th)], 1)
    ch.append(sweep3(name, path, np.vstack([sec, sec[:1]]), part, material, group, density=density)); return path


# ============================================================================================ the oar loom (tiller and stock beam)
LOOM_Z = (-312.0, 482.0)
TILLER_HW = 24.0


def loom_top(z):
    z = np.asarray(z, float)
    return D.LOOM_TOP + 36.0 * smoothstep(-16.0, -128.0, z) - 3.0 * smoothstep(-200.0, -312.0, z)


def loom_bot(z):
    z = np.asarray(z, float)
    return 0.0 + 22.0 * smoothstep(-36.0, -132.0, z) - 2.0 * np.exp(-((z - 372.0) / 70.0) ** 2) + 4.0 * smoothstep(440.0, 482.0, z)


def loom_hw(z):
    z = np.asarray(z, float)
    return TILLER_HW - 2.5 * smoothstep(-10.0, -90.0, z) + 1.2 * np.exp(-((z - 372.0) / 80.0) ** 2)


def loom_sec(z, t, grow=0.0):
    top, bot, hw = loom_top(z), loom_bot(z), loom_hw(z)
    yc = (top + bot) / 2; hh = (top - bot) / 2
    n = 2.4 + .7 * smoothstep(-110.0, -20.0, z)
    a, b = S.superellipse(t, hw + grow, hh + grow, n)
    return a, yc + b


def loom(ch):
    """Two charts, split under the latch box, so the stock beam's painting gets more texels than the tiller."""
    for nm, zs in (('loom.stock', np.r_[np.linspace(LOOM_Z[0], -230, 4), np.linspace(-215, -12, 11)]), ('loom.tiller', np.r_[-12.0, np.linspace(20, 280, 6), np.linspace(300, 450, 6), LOOM_Z[1]])):
        z0, z1 = zs[0], zs[-1]

        def sec(V, T, z0=z0, z1=z1):
            z = z0 + V * (z1 - z0); a, y = loom_sec(z, T); return np.stack([a, y, z + 0 * a], -1)
        S.loft(ch, nm, sec, (zs - z0) / (z1 - z0), WOOD, 'tar', 'wood', nu=36, density=1.0, cap0=False, cap1=False)


SLEEVE_Z = (318.0, 438.0)
BUTTON_Z = (438.0, 452.0)


def sleeve(ch):
    """The oar's leather sleeve (the support hand's grip) and the leather button in front of it."""
    for name, (za, zb), grow, mat, nz in (('sleeve', SLEEVE_Z, 2.4, 'leather', 9), ('button', BUTTON_Z, 6.5, 'leather', 2)):
        def sec(V, T, za=za, zb=zb, grow=grow):
            z = za + V * (zb - za); e = np.minimum(V, 1 - V) * (zb - za)
            g = grow * np.sqrt(np.clip(e / 2.2, 0, 1)) if name == 'sleeve' else grow * np.clip(1 - (2 * V - 1) ** 6, 0, 1) ** .5
            a, y = loom_sec(z, T, g); return np.stack([a, y, z + 0 * a], -1)
        vs = np.r_[0, np.linspace(.015, .05, 2), np.linspace(.1, .9, nz), np.linspace(.95, .985, 2), 1]
        S.loft(ch, name, sec, vs, SOFT, mat, 'soft', nu=32, density=1.0, cap0=False, cap1=False)


# ============================================================================================ pistol grip, strut, butt (skeleton stock)
GRIP_Y = (6.0, -128.0)


def grip_back(y):
    y = np.asarray(y, float)
    return D.GLOVE[2] - 1.5 + .22 * (y - D.GLOVE[1]) - 1.8 * np.exp(-((y + 62) / 26) ** 2) + 1.74


def grip_front(y):
    y = np.asarray(y, float)
    sw = 2.0 * np.exp(-((y + 42.0) / 9.0) ** 2) + 2.0 * np.exp(-((y + 74.0) / 9.0) ** 2)
    return grip_back(y) + 42.0 + sw + 3.0 * smoothstep(-112.0, -128.0, y)


def grip_halfw(y):
    y = np.asarray(y, float); return 15.5 + 1.8 * np.exp(-((y + 64) / 28) ** 2) + 1.5 * smoothstep(-112.0, -128.0, y)


def grip(ch):
    y0, y1 = GRIP_Y

    def sec(V, T):
        y = y0 + V * (y1 - y0); zb, zf = grip_back(y), grip_front(y); zc = (zb + zf) / 2; hd = (zf - zb) / 2
        e = np.clip((y - y1) / 5.0, 0, 1); sh = 1 - .08 * (1 - np.sqrt(1 - (1 - e) ** 2))
        a, b = S.superellipse(T, grip_halfw(y), hd, 2.4)
        return np.stack([a * sh, y + 0 * a, zc + b * sh], -1)
    vs = np.r_[np.linspace(0, .95, 22), np.linspace(.95, 1.0, 5)[1:]]
    S.loft(ch, 'grip', sec, vs, WOOD, 'tar', 'wood', nu=36, density=1.1, cap0=False, cap1=True)


STRUT_PTS = [(0, -100.0, -30.0), (0, -106.0, -80.0), (0, -100.0, -150.0), (0, -90.0, -225.0), (0, -82.0, -300.0)]
BUTT_Z = (-322.0, -292.0)
BUTTPLATE_Z = (-331.0, -322.0)


def stock(ch):
    t = np.linspace(0, 1, 25)[:-1]; a, b = S.superellipse(t, 16.0, 13.0, 2.4)
    rod(ch, 'strut', STRUT_PTS, 0, WOOD, 'tar', 'wood', density=1.0, step=.07, sec=np.stack([a, b], 1))
    # butt block joining the loom and the strut
    out = F([(BUTT_Z[0], -96.0), (BUTT_Z[1] - 6.0, -94.0), (BUTT_Z[1] + 6.0, -70.0), (BUTT_Z[1] + 4.0, -58.0), (BUTT_Z[1] - 4.0, 20.0),
             (BUTT_Z[1] + 6.0, 40.0), (BUTT_Z[1] + 6.0, 66.0), (BUTT_Z[0] + 4.0, 73.0), (BUTT_Z[0], 66.0)], [6.0, 12.0, 8.0, 14.0, 16.0, 6.0, 8.0, 6.0, 4.0], 1.5)
    S.xplate(ch, 'butt', out, -22.5, 22.5, WOOD, 'tar', 'wood', b_left=4.0, b_right=4.0, density=1.0)
    bp = F([(-21.0, -99.0), (21.0, -99.0), (22.0, 64.0), (14.0, 72.0), (-14.0, 72.0), (-22.0, 64.0)], [8.0, 8.0, 6.0, 6.0, 6.0, 6.0], 1.5)
    S.zplate(ch, 'buttplate', S.ccw(bp), BUTTPLATE_Z[0], BUTTPLATE_Z[1] + .6, BRONZE, 'bronze', 'bronze', b_rear=1.6, b_front=0.0, density=.7)
    for k, (z, y) in enumerate(((-306.0, -70.0), (-306.0, 46.0), (-300.0, -12.0))):
        for sgn in (1, -1):
            dome(ch, 'rove.%d%+d' % (k, sgn), (sgn * 22.3, y, z), (sgn, 0, 0), BRONZE, r=3.6, h=1.6, nseg=12)
    for k, y in enumerate((-78.0, 30.0)):
        dome(ch, 'bpscrew.%d' % k, (0.0, y, BUTTPLATE_Z[0] + .2), (0, 0, -1), BRONZE, r=3.2, h=1.0, nseg=12)
    # wooden pegs where the grip meets the loom and the strut (tarred end grain)
    for k, (y, z) in enumerate(((12.0, -20.0), (-104.0, -50.0))):
        for sgn in (1, -1):
            hw = loom_hw(z) if k == 0 else 15.9
            dome(ch, 'peg.%d%+d' % (k, sgn), (sgn * (hw - .6), y, z), (sgn, 0, 0), WOOD, r=4.2, h=1.0, nseg=12, material='peg', group='wood')


# ============================================================================================ deck: rails, latch box, trigger
RAIL_Z = (42.0, 470.0)
RAIL_X = (3.4, 12.0)
LATCH_Z = (-24.0, 33.0)
LATCH_POLY = [(20.0, 30.0), (20.0, 58.0), (14.0, 66.0), (-14.0, 66.0), (-20.0, 58.0), (-20.0, 30.0)]


def deck(ch):
    g = 'bronze'
    for sgn in (1, -1):
        xa, xb = sorted((sgn * RAIL_X[0], sgn * RAIL_X[1]))
        out = S.rrect_loop(RAIL_Z[1] - RAIL_Z[0], xb - xa, 4.0, cx=(RAIL_Z[0] + RAIL_Z[1]) / 2, cy=(xa + xb) / 2)
        S.yplate(ch, 'rail%+d' % sgn, out, 32.0, D.DECK_Y, BRONZE, 'bronze', g, b_bottom=0.0, b_top=2.0, density=.8)
        for k, z in enumerate((100.0, 300.0)):
            dome(ch, 'railnail.%d%+d' % (k, sgn), (sgn * (RAIL_X[0] + RAIL_X[1]) / 2, D.DECK_Y - .3, z), (0, 1, 0), BRONZE, r=2.2, h=.7, nseg=8)
    S.zsolid(ch, 'latch', LATCH_POLY, [0.0, 5.0, 4.0, 4.0, 5.0, 0.0], LATCH_Z[0], LATCH_Z[1], BRONZE, 'bronze', g, b0=2.0, b1=1.6, density=.9)
    # the claws that hold the drawn string at the latch
    for sgn in (1, -1):
        xa, xb = sorted((sgn * 5.4, sgn * 10.4))  # flank the nock (r 4.8) with .6 mm air
        S.xplate(ch, 'claw%+d' % sgn, F([(LATCH_Z[1] - 4.0, 46.0), (LATCH_Z[1] + 9.5, 46.5), (LATCH_Z[1] + 11.0, 50.0), (LATCH_Z[1] + 8.0, 54.0), (LATCH_Z[1] - 4.0, 56.0)],
                                         [0, 1.2, 1.5, 2.0, 0]), xa, xb, BRONZE, 'bronze', g, b_left=.5, b_right=.5, density=.8)
    S.disc(ch, 'latch.slot', (0.0, D.DECK_Y + 2.0, LATCH_Z[1] + .05), (0, 0, 1), 3.4, BRONZE, 'cavity', g, density=.3)
    # trigger and guard under the tiller
    y0 = 1.0
    guard = F([(26.0, y0), (84.0, y0), (84.0, -18.0), (76.0, -50.0), (68.0, -56.0), (38.0, -56.0), (26.0, -44.0)], [0, 0, 6.0, 8.0, 7.0, 10.0, 7.0])
    ghole = F([(34.0, y0 - 5.0), (76.0, y0 - 5.0), (68.0, -46.0), (42.0, -47.0), (34.0, -38.0)], [3.0, 6.0, 7.0, 8.0, 5.0])
    S.xplate(ch, 'guard', guard, -6.0, 6.0, BRONZE, 'bronze', g, b_left=1.8, b_right=1.8, through=[dict(loop=ghole, b=1.2)], density=.8)
    trig = F([(48.0, y0 - 3.0), (57.0, y0 - 3.0), (60.0, -19.0), (59.0, -33.0), (54.0, -40.0), (50.5, -38.0), (52.0, -24.0), (49.0, -14.0)],
             [1.0, 1.0, 5.0, 4.0, 2.0, 2.0, 4.0, 3.0])
    S.xplate(ch, 'trigger', trig, -3.6, 3.6, BRONZE, 'bronze', g, b_left=.9, b_right=.9, density=1.0)


# ============================================================================================ cocking track (Body) and slide (Bolt)
TRACK_Z = (D.CHARGING[2] - D.MAX_TRAVEL - 18.0, D.CHARGING[2] + 24.0)
TRACK_Y = (11.0, 29.0)
SLOT_Y = (D.CHARGING[1] - 5.6, D.CHARGING[1] + 5.6)


def track(ch):
    g = 'bronze'
    out = F([(TRACK_Z[0], TRACK_Y[0]), (TRACK_Z[1], TRACK_Y[0]), (TRACK_Z[1], TRACK_Y[1]), (TRACK_Z[0], TRACK_Y[1])], [5.0] * 4)
    slot = S.slot_loop(TRACK_Z[1] - TRACK_Z[0] - 14.0, SLOT_Y[1] - SLOT_Y[0], (TRACK_Z[0] + TRACK_Z[1]) / 2, D.CHARGING[1])
    for sgn in (1, -1):
        xa, xb = sorted((sgn * 22.6, sgn * 25.6))
        S.xplate(ch, 'track%+d' % sgn, out, xa, xb, BRONZE, 'bronze', g, b_left=.8 if sgn < 0 else 0.0, b_right=.8 if sgn > 0 else 0.0,
                 through=[dict(loop=slot, b=.6)], density=.9)
        for k, z in enumerate((TRACK_Z[0] + 7.0, TRACK_Z[1] - 7.0)):
            for yy in (TRACK_Y[0] + 4.5, TRACK_Y[1] - 4.5):
                dome(ch, 'trackscrew.%d%d%+d' % (k, int(yy), sgn), (sgn * 25.5, yy, z), (sgn, 0, 0), BRONZE, r=2.0, h=.8, nseg=8)
    for sgn in (1, -1):   # the dark slot floor seen through the track
        S.xplate(ch, 'track.floor%+d' % sgn, S.rrect_loop(TRACK_Z[1] - TRACK_Z[0] - 10.0, SLOT_Y[1] - SLOT_Y[0] + 2.0, 3.0, cx=(TRACK_Z[0] + TRACK_Z[1]) / 2, cy=D.CHARGING[1]),
                 *sorted((sgn * 21.8, sgn * 22.8)), BRONZE, 'cavity', g, b_left=0.0, b_right=0.0, density=.2)


KNOB_R = 11.0


def slide(ch):
    g = 'slide'; cx, cy, cz = -D.CHARGING[0], D.CHARGING[1], D.CHARGING[2]
    S.revolve(ch, 'bar', [(-cx + 8.0, 4.4), (cx - 8.0, 4.4)], (0.0, cy, cz), (1, 0, 0), BOLT, 'bronze', g, nseg=14, density=.6)
    for sgn in (1, -1):
        xa, xb = sorted((sgn * 25.8, sgn * 29.4))
        S.xplate(ch, 'carriage%+d' % sgn, F([(cz - 14.0, cy - 11.0), (cz + 14.0, cy - 11.0), (cz + 14.0, cy + 11.0), (cz - 14.0, cy + 11.0)], [4.0] * 4),
                 xa, xb, BOLT, 'bronze', g, b_left=.8, b_right=.8, density=.9)
        a0 = -np.arccos(4.8 / KNOB_R); t = np.linspace(a0, np.pi / 2, 13)
        prof = [(29.0, 4.8)] + [(cx + KNOB_R * np.sin(a) * .92, KNOB_R * np.cos(a)) for a in t]
        S.revolve(ch, 'knob%+d' % sgn, prof, (0.0, cy, cz), (sgn, 0, 0), BOLT, 'knob', g, nseg=24, density=1.0, crisp=0.0)


# ============================================================================================ rowlock, stirrup
ROWLOCK_Z = (513.0, 531.0)


def fittings(ch):
    g = 'bronze'
    # the rowlock (bolt rest): a U fork standing in the riser channel, its throat round the shaft
    ri = D.SHAFT_R + 1.0; rcy = D.DECK_Y + ri                        # the throat's bottom sits on the deck line
    arc = [(ri * np.cos(a), rcy + ri * np.sin(a)) for a in np.linspace(0, -np.pi, 17)]
    outer_r = [(-12.0, 40.0), (12.0, 40.0), (12.5, 57.0), (13.4, 62.5), (11.0, 66.5), (7.5, 66.0), (ri, 60.0)]
    outer_l = [(-ri, 60.0), (-7.5, 66.0), (-11.0, 66.5), (-13.4, 62.5), (-12.5, 57.0)]
    pts = outer_r + arc + outer_l
    rad = [1.5, 1.5, 3.0, 2.0, 2.0, 2.0, 1.0] + [0.0] * len(arc) + [1.0, 2.0, 2.0, 2.0, 3.0]
    loop = S.ccw(kit.dedupe(F(pts, rad, .8), 1e-3))
    S.zplate(ch, 'rowlock', loop, ROWLOCK_Z[0], ROWLOCK_Z[1], BRONZE, 'bronze', g, b_rear=.8, b_front=.8, density=1.0)
    # stirrup: two bronze arms forward and down to a horn cleat (the foot bar)
    for sgn in (1, -1):
        rod(ch, 'stirrup%+d' % sgn, [(sgn * 36.0, -6.0, 498.0), (sgn * 50.0, -14.0, 545.0), (sgn * 53.0, -15.0, 620.0), (sgn * 50.0, -14.0, 692.0)], 5.2,
            BRONZE, 'bronze', g, n=12, density=.7, step=.09)
    t = np.linspace(0, 1, 17)[:-1]; a, b = S.superellipse(t, 6.5, 8.0, 2.4)
    rod(ch, 'cleat', [(-72.0, -2.0, 700.0), (-62.0, -13.0, 698.0), (-44.0, -18.0, 697.0), (0.0, -19.5, 697.0), (44.0, -18.0, 697.0), (62.0, -13.0, 698.0),
                      (72.0, -2.0, 700.0)], 0, BRONZE, 'bronze', g, density=.9, step=.1, sec=np.stack([a, b], 1))
    for sgn in (1, -1):
        S.revolve(ch, 'cleat.end%+d' % sgn, [(-1.6, 8.1), (.8, 7.4), (2.6, 4.6), (3.4, 0.0)], (sgn * 72.0, -2.0, 700.0), _u((sgn * 10.0, 11.0, 2.0)),
                  BRONZE, 'bronze', g, nseg=14, density=.6, crisp=0.0)
        S.revolve(ch, 'cleat.foot%+d' % sgn, [(-6.0, 0.0), (-6.0, 8.5), (6.0, 8.5), (6.0, 0.0)], (sgn * 50.0, -16.0, 695.0), (0, 0, 1), BRONZE, 'bronze', g, nseg=16, density=.6)


# ============================================================================================ limbs (two laminated oar blades each)
LIMB_PTS = np.array([(17.0, 507.0), (40.0, 506.0), (100.0, 494.0), (170.0, 472.0), (235.0, 446.0), (282.0, 424.0), (310.0, 412.0), (326.0, 410.0), (338.0, 416.0)])
LIMB_Y = D.STRING_Y


def limb_frame(sgn, n=64):
    p = LIMB_PTS; d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    sp = CubicSpline(d / d[-1], p, axis=0, bc_type='natural')
    s = np.linspace(0, 1, n); c = sp(s); tng = sp(s, 1); tng /= np.linalg.norm(tng, axis=1, keepdims=True)
    nrm = np.stack([-tng[:, 1], tng[:, 0]], 1)                 # rotate +90: points to +z (the front face) along the limb
    c3 = np.stack([sgn * c[:, 0], np.full(n, LIMB_Y), c[:, 1]], 1)
    n3 = np.stack([sgn * nrm[:, 0], np.zeros(n), nrm[:, 1]], 1)
    t3 = np.stack([sgn * tng[:, 0], np.zeros(n), tng[:, 1]], 1)
    return s, c3, n3, t3, d[-1]


def limb_hh(s):
    s = np.asarray(s, float); return 15.0 - 5.5 * smoothstep(.1, .9, s) - 1.5 * smoothstep(.9, 1.0, s)


def limb_th(s): return 14.0 - 6.0 * smoothstep(.05, .9, s)


def limb_at(x):
    """The arm's centre line z at |x|."""
    p = LIMB_PTS; return float(np.interp(x, p[:, 0], p[:, 1]))


def feather(ch, name, root, tip, w, lat, hump=2.0, tilt=1.0, th=.9, bend=0.0, blunt=.3, nu=10, group='limb', under=True, tags=None):
    """One feather: a thin cambered vane from root to tip (3-D points, mm), half width w along the unit vector lat, its outer edge
    `tilt` mm higher so each feather shingles over the next one out. blunt: the length share taken by the rounded tip."""
    root, tip, lat = (np.asarray(v, float) for v in (root, tip, lat))

    def width(t):
        t = np.clip(t, 0, 1); base = .5 + .5 * smoothstep(0, .3, t); k = np.clip((t - 1 + blunt) / blunt, 0, 1); return w * base * np.sqrt(np.clip(1 - k ** 2.2, 0, 1))

    def f(U, V, side):
        W = width(U); c = root + (tip - root) * U[..., None] + lat * (bend * np.sin(np.pi * np.clip(U, 0, 1)))[..., None]
        fat = (1 - V * V) * np.clip((1 - U) * 6, 0, 1); ridge = np.clip(1 - np.abs(V) / .45, 0, 1) * .4 if side > 0 else 0
        y = hump * np.sin(np.pi * np.clip(U, 0, 1)) + tilt * V * W / w - .9 * V * V * W / w + side * (th if side > 0 else th * .5) * fat + ridge * fat
        return c + lat * (V * W)[..., None] + np.array([0, 1.0, 0]) * y[..., None]
    ts = np.r_[np.linspace(0, 1 - blunt, nu - 4), 1 - blunt * np.array([.72, .45, .2, .05])]
    for nm, side, vs in (('top', 1, [-1, -.45, 0, .45, 1]), ('under', -1, [-1, 0, 1])):
        if side < 0 and not under: continue
        for flip in (False, True):
            c = kit.surface('%s.%s' % (name, nm), lambda U, V: f(U, V, side), ts, vs, SOFT, 'feather', group, flip=flip, density=1.0, tags=tags)
            if c.N[:, 1].sum() * side > 0: break
        ch.append(c)


N_FLIGHT = 15
FLIGHT_X = np.linspace(72.0, 268.0, N_FLIGHT)
FLIGHT_TIP = np.array([(78, 398), (92, 392), (107, 387), (122, 382), (139, 377), (157, 371), (177, 364), (198, 356), (221, 348), (245, 341), (270, 335), (294, 332), (316, 334), (335, 342), (351, 356)], float)
FLIGHT_W = np.interp(np.arange(N_FLIGHT), [0, 6, 14], [13.5, 13.0, 9.0])
COVERTS = ((15, 50.0, 36.0, 10.5, 3.6, 0.0), (17, 27.0, 19.0, 9.0, 5.2, 5.0))      # count, length in / out, half width, rise, root offset ahead of the arm


def flight_dir(x):
    """Unit direction (x, z) of the flight feathers at span x, so the coverts lie along them."""
    d = np.array([np.interp(x, FLIGHT_X, FLIGHT_TIP[:, 0]) - x, np.interp(x, FLIGHT_X, FLIGHT_TIP[:, 1]) - limb_at(x)]); return d / np.linalg.norm(d)


def wings(ch):
    g = 'limb'
    for sgn in (1, -1):
        s0, C, Nn, Tt, L = limb_frame(sgn); cs = CubicSpline(s0, C, axis=0); ns = CubicSpline(s0, Nn, axis=0)

        def sec(V, T):
            c = cs(V); n = ns(V); n = n / np.linalg.norm(n, axis=-1, keepdims=True); a, b = S.superellipse(T, limb_th(V) / 2, limb_hh(V), 2.6)
            return c + n * a[..., None] + np.array([0, 1.0, 0]) * b[..., None]
        S.loft(ch, 'limb%+d' % sgn, sec, np.r_[np.linspace(0, .9, 14), .96, 1.0], SOFT, 'limb', g, nu=20, density=1.0, cap0=True, cap1=True)

        def fsec(V, T):
            q = .9 + V * .1; cc = cs(q); nn = ns(q); nn = nn / np.linalg.norm(nn, axis=-1, keepdims=True); a, b = S.superellipse(T, limb_th(q) / 2 + 1.4, limb_hh(q) + 1.4, 2.6)
            return cc + nn * a[..., None] + np.array([0, 1.0, 0]) * b[..., None]
        S.loft(ch, 'ferrule%+d' % sgn, fsec, np.linspace(0, 1, 6), BRONZE, 'bronze', 'bronze', nu=20, density=.8, cap0=True, cap1=True)
        mir = np.array([sgn, 1.0, 1.0])
        for i in range(N_FLIGHT):
            x = FLIGHT_X[i]; z = limb_at(x); s = (x - 40.0) / 298.0; y0 = LIMB_Y + limb_hh(s) * .72; tx, tz = FLIGHT_TIP[i]
            root = np.array([x, y0, z - 1.0]); tip = np.array([tx, 52.2 + .8 * (i > 8), tz]); d = tip - root; lat = _u([-d[2], 0, d[0]]); lat = lat if lat[0] > 0 else -lat
            feather(ch, 'wing.f%d%+d' % (i, sgn), root * mir, tip * mir, FLIGHT_W[i], lat * mir, hump=2.4, bend=-3.0 * (i / 14.0), blunt=.26 + .14 * (i > 8), nu=10, tags=dict(kind='flight', i=i, sgn=sgn))
        for r, (n_, l0, l1, w, up, ahead) in enumerate(COVERTS):
            for i in range(n_):
                x = np.interp(i + .5 * (r % 2), [0, n_ - 1], [(60.0, 34.0)[r], 284.0 - 10 * r]); s = (x - 40.0) / 298.0; dx, dz = flight_dir(min(x, 268.0)); ln = np.interp(i, [0, n_ - 1], [l0, l1]); hh = limb_hh(s)
                root = np.array([x - dx * ahead, LIMB_Y + hh * (.94 if r == 0 else .62) + (1.6 if r == 0 else 2.2), limb_at(x) - dz * ahead])
                tip = np.array([x + dx * (ln - ahead), LIMB_Y + hh * .72 + up, limb_at(x) + dz * (ln - ahead)]); lat = np.array([-dz, 0, dx]); lat = lat if lat[0] > 0 else -lat
                feather(ch, 'wing.c%d_%d%+d' % (r, i, sgn), root * mir, tip * mir, w * np.interp(i, [0, n_ - 1], [1.0, .8]), lat * mir, hump=2.2 + 2.2 * r, tilt=.8, th=1.0, blunt=.42, nu=6, under=False,
                        tags=dict(kind='covert%d' % r, i=i, sgn=sgn))


def mantle(ch):
    """Scapulars: a fan of round feathers from the nape over the shoulders, tying the head to the wings and the tiller."""
    for sgn in (1, -1):
        mir = np.array([sgn, 1.0, 1.0])
        for r, (n_, za, zb, ln, up) in enumerate(((5, 474.0, 482.0, 46.0, 0.0), (5, 490.0, 498.0, 36.0, 3.0))):
            for i in range(n_):
                u = (i + .5 * r) / (n_ - .5); x = 19.0 + 31.0 * u; z = za + (zb - za) * u; ang = np.radians(4.0 + 24.0 * u); d = np.array([np.sin(ang), 0, -np.cos(ang)]); lat = np.array([np.cos(ang), 0, np.sin(ang)])
                root = np.array([x, 38.5 + 1.2 * r, z]); tip = root + d * ln + [0, 1.5 + up, 0]
                feather(ch, 'wing.m%d_%d%+d' % (r, i, sgn), root * mir, tip * mir, 9.5, lat * mir, hump=4.0 + r, tilt=.8, th=1.0, blunt=.42, nu=6, under=False, tags=dict(kind='mantle', i=i, sgn=sgn))


# ============================================================================================ the figurehead: a nightjar's head, gape open
HEAD = np.array([  # z, half width, top, bottom
    [458.0, 27.0, 40.0, -3.0], [472.0, 39.0, 41.0, -7.0], [490.0, 48.5, 41.5, -8.5], [508.0, 53.0, 41.5, -6.0], [526.0, 53.0, 41.0, 4.5], [542.0, 47.5, 39.0, 10.5], [558.0, 37.0, 37.2, 14.0],
    [572.0, 23.5, 35.0, 17.0], [583.0, 11.5, 32.4, 18.6], [591.0, 6.0, 28.4, 15.5], [597.0, 2.6, 21.5, 11.0]])
JAW = np.array([[486.0, 40.0, 2.0, -12.0], [508.0, 48.5, 2.5, -16.0], [526.0, 47.5, -1.5, -19.0], [544.0, 39.0, -6.5, -20.5], [559.0, 26.5, -10.5, -20.0], [571.0, 13.0, -13.5, -19.0], [579.0, 4.0, -15.5, -18.0]])
EYE_AT = (48.5, 27.5, 532.5)
EYE_N = (.80, .34, .50)


def head(ch):
    def loft(name, tab, n, nv, mat):
        fs = [PchipInterpolator(tab[:, 0], tab[:, k]) for k in (1, 2, 3)]; z0, z1 = tab[0, 0], tab[-1, 0]

        def sec(V, T):
            z = z0 + V * (z1 - z0); hw, top, bot = (f(z) for f in fs); a, b = S.superellipse(T, hw, (top - bot) / 2, n); return np.stack([a, (top + bot) / 2 + b, z + 0 * a], -1)
        S.loft(ch, name, sec, np.linspace(0, 1, nv), SOFT, mat, 'head', nu=36, density=1.3, cap0=False, cap1=True, max_len=400)
    loft('head', HEAD, 2.7, 24, 'plumage'); loft('jaw', JAW, 2.5, 13, 'plumage')
    for sgn in (1, -1):
        p = np.array(EYE_AT) * [sgn, 1, 1]; n = _u(np.array(EYE_N) * [sgn, 1, 1])
        rev(ch, 'eyering%+d' % sgn, [(-9.0, 15.0), (1.0, 15.0), (3.4, 13.6), (3.8, 12.2), (2.4, 11.2)], p, n, SOFT, 'eyering', 'head', nseg=24, density=1.2, kink=.6)
        rev(ch, 'eye%+d' % sgn, [(1.6, 11.6), (4.6, 10.2), (6.9, 7.4), (8.2, 3.8), (8.6, 0.0)], p, n, SOFT, 'eye', 'head', nseg=20, density=1.4, kink=.2)
        t = np.linspace(0, 1, 9)[:-1]; a, b = S.superellipse(t, 4.6, 3.4, 2.0)               # a heavy brow over the eye: the glare
        rod(ch, 'brow%+d' % sgn, [(sgn * 40.0, 37.0, 506.0), (sgn * 49.5, 42.5, 520.0), (sgn * 53.0, 41.0, 534.0), (sgn * 48.0, 35.5, 549.0), (sgn * 38.0, 29.5, 560.0)], 0, SOFT, 'brow', 'head', density=1.0, step=.13, sec=np.stack([a, b], 1))
        for k in range(6):                                           # rictal bristles fanning off the gape
            u = k / 5.0; b = np.array([sgn * (44.0 - 24.0 * u), 9.0 + 6.0 * u, 540.0 + 29.0 * u]); d = _u([sgn * (.85 - .5 * u), -.12 - .3 * (k % 2), .55 + .5 * u]); L = 31.0 - 5.0 * u
            rod(ch, 'bristle%d%+d' % (k, sgn), [b, b + d * L * .5 + [0, -1.0, 0], b + d * L + [0, -6.0, 0]], .75, SOFT, 'bristle', 'head', n=4, density=.4, step=.12)


# ============================================================================================ the spyglass scope
def scope(ch):
    g = 'scope'; o = (0.0, D.SCOPE_Y, 0.0); z0, z1 = D.SCOPE_Z
    prof = [(z0, 15.2), (z0 + 1.5, 16.6), (z0 + 12.0, 16.6), (z0 + 14.0, 13.6), (-12.0, 13.6), (-12.0, 16.4), (-4.0, 16.4), (-4.0, 15.6),
            (40.0, 15.6), (40.0, 18.6), (48.0, 18.6), (48.0, 17.6), (150.0, 17.6), (166.0, 20.6), (z1 - 6.0, 22.4), (z1, 22.4)]
    rev(ch, 'scope', prof, o, (0, 0, 1), SOFT, 'brass', g, nseg=30, density=1.0, ref=(0, 1, 0))
    # the lens recesses (inner lips facing in), the lenses (opaque tinted glass: read as glass, never see-through)
    rev(ch, 'scope.ocl', [(z0 + 2.4, 11.0), (z0, 11.6), (z0, 15.2)], o, (0, 0, 1), SOFT, 'brass', g, nseg=30, density=.6, ref=(0, 1, 0), inward=True)
    S.disc(ch, 'lens.ocular', (0.0, D.SCOPE_Y, z0 + 2.4), (0, 0, -1), 11.0, SOFT, 'glass', g, density=1.4)
    rev(ch, 'scope.obj', [(z1 - 3.0, 19.0), (z1, 19.6), (z1, 22.4)], o, (0, 0, 1), SOFT, 'brass', g, nseg=30, density=.6, ref=(0, 1, 0), inward=True)
    S.disc(ch, 'lens.objective', (0.0, D.SCOPE_Y, z1 - 3.0), (0, 0, 1), 19.0, SOFT, 'glass', g, density=1.4)
    # leather wrap on the main barrel, with rolled edges
    rev(ch, 'wrap', [(62.0, 17.5), (63.0, 18.9), (64.5, 19.4), (132.5, 19.4), (134.0, 18.9), (135.0, 17.5)], o, (0, 0, 1), SOFT, 'leather', g,
              nseg=30, density=1.2, ref=(0, 1, 0))
    # two bronze ring clamps on posts
    for k, (zc, r_in, post_bot) in enumerate(((-50.0, 13.6, float(loom_top(-50.0)) - 2.0), (16.0, 15.6, LATCH_POLY[2][1] - 1.0))):
        r_out = r_in + 3.6
        rev(ch, 'ring%d' % k, [(zc - 6.0, r_in + .1), (zc - 6.0, r_out - .8), (zc - 5.2, r_out), (zc + 5.2, r_out), (zc + 6.0, r_out - .8), (zc + 6.0, r_in + .1)],
                  o, (0, 0, 1), BRONZE, 'bronze', 'bronze', nseg=28, density=.8, ref=(0, 1, 0))
        top = D.SCOPE_Y - r_out + 1.0
        S.xplate(ch, 'post%d' % k, F([(zc - 10.0, post_bot), (zc + 10.0, post_bot), (zc + 6.0, top), (zc - 6.0, top)], [0, 0, 2.0, 2.0]), -6.0, 6.0,
                 BRONZE, 'bronze', 'bronze', b_left=1.0, b_right=1.0, density=.7)
        rev(ch, 'ringscrew%d' % k, [(-1.0, 3.2), (r_out + 3.4 - 0.0, 3.2), (r_out + 4.6, 2.2), (r_out + 5.0, 0.0)], (0.0, D.SCOPE_Y, zc), (1, 0, 0),
                  BRONZE, 'bronze', 'bronze', nseg=10, density=.4)


# ============================================================================================ the bolt (Magazine slot)
VANE = [(54.0, D.SHAFT_R - .5), (122.0, D.SHAFT_R - .5), (116.0, 7.6), (98.0, D.VANE_H - 1.0), (70.0, D.VANE_H), (57.0, 11.0)]


def bolt(ch):
    g = 'mag'; o = (0.0, D.BORE_Y, 0.0); r = D.SHAFT_R
    S.revolve(ch, 'nock', [(D.NOCK_Z, 0.0), (D.NOCK_Z, 3.6), (D.NOCK_Z + 1.2, 4.8), (D.NOCK_Z + 12.0, 4.8), (D.NOCK_Z + 13.0, r)], o, (0, 0, 1), MAG, 'nock', g,
              nseg=16, density=1.0, ref=(0, 1, 0))
    S.revolve(ch, 'shaft', [(D.NOCK_Z + 13.0, r), (498.0, r)], o, (0, 0, 1), MAG, 'shaft', g, nseg=14, density=1.0, ref=(0, 1, 0))
    S.revolve(ch, 'socket', [(498.0, r), (498.5, 5.3), (511.0, 5.3), (511.5, 4.9)], o, (0, 0, 1), MAG, 'iron', g, nseg=14, density=.8, ref=(0, 1, 0))
    S.revolve(ch, 'head', [(511.5, 4.9), (513.0, 6.4), (D.TIP_Z, 0.0)], o, (0, 0, 1), MAG, 'iron', g, nseg=4, density=1.0, ref=(1, 1, 0), crisp=0.0)
    for k, ang in enumerate((180.0, 60.0, -60.0)):
        a = np.radians(ang); rad = np.array([np.sin(a), np.cos(a), 0.0])
        out = F(VANE, [0, 2.0, 4.0, 8.0, 10.0, 3.0], .9)
        S.plate(ch, 'vane%d' % k, o, (0, 0, 1), rad, S.ccw(out), -.65, .65, MAG, 'vane', g, b0=.25, b1=.25, density=1.3)


# ============================================================================================ the strings
def _string(ch, name, pts, part, serve_mid, serve_half=38.0):
    """A cord along a polyline with a lighter served section round `serve_mid` (arc length mm)."""
    p = np.asarray(pts, float); seg = np.linalg.norm(np.diff(p, axis=0), axis=1); s = np.r_[0, np.cumsum(seg)]
    n = max(6, int(s[-1] / 16.0)); ss = np.unique(np.r_[np.linspace(0, s[-1], n), s, serve_mid - serve_half, serve_mid + serve_half])
    path = np.stack([np.interp(ss, s, p[:, i]) for i in range(3)], 1)
    th = np.linspace(0, 2 * np.pi, 7)[:-1]
    for nm, (a, b), rr, mat in (('cord0', (0, serve_mid - serve_half), D.STRING_R, 'string'), ('serve', (serve_mid - serve_half, serve_mid + serve_half), D.STRING_R + .5, 'serving'),
                                ('cord1', (serve_mid + serve_half, s[-1]), D.STRING_R, 'string')):
        m = (ss >= a - 1e-6) & (ss <= b + 1e-6); sec = np.stack([rr * np.cos(th), rr * np.sin(th)], 1)
        ch.append(sweep3('%s.%s' % (name, nm), path[m], np.vstack([sec, sec[:1]]), part, mat, 'string', density=1.2))


def strings(ch):
    tx, ty, tz = D.TIP_NOCK
    _string(ch, 'srest', [(-tx, ty, tz), (tx, ty, tz)], SREST, tx)
    # the drawn V: tip -> latch -> tip, rounded round the nock
    ap = np.array([0.0, ty, D.LATCH_Z]); L = np.hypot(tx, tz - D.LATCH_Z)
    d = np.array([tx, 0, tz - D.LATCH_Z]) / L
    A = ap + np.array([-d[0], 0, d[2]]) * 7.0; B = ap + d * 7.0
    bez = [(1 - u) ** 2 * A + 2 * u * (1 - u) * ap + u * u * B for u in np.linspace(0, 1, 9)]
    pts = [(-tx, ty, tz)] + bez + [(tx, ty, tz)]
    _string(ch, 'sdrawn', pts, SDRAWN, L + 0.0)


# ============================================================================================ texel budget and build
def _n(*prefixes): return lambda c: c.name.startswith(prefixes)


DENSITY = [
    (_n('loom.stock'), 1.9), (_n('loom'), .8), (_n('grip'), .9), (_n('strut'), .75), (_n('butt.c'), .9), (_n('butt'), .7), (_n('buttplate'), .5), (_n('peg', 'rove', 'bpscrew'), .4),
    (_n('sleeve'), 1.2), (_n('button'), 1.0),
    (_n('rail'), .9), (_n('latch.slot'), .2), (_n('latch'), 1.0), (_n('claw'), .6), (_n('guard'), .8), (_n('trigger'), .7),
    (_n('track.floor'), .15), (_n('track'), .8),
    (_n('head'), 1.5), (_n('jaw'), 1.3), (_n('eye'), 1.8), (_n('bristle'), .3), (_n('brow'), 1.2), (_n('rowlock'), 1.2), (_n('stirrup'), .7), (_n('cleat'), 1.0),
    (_n('limb'), .9), (lambda c: c.name.startswith('wing.') and '.under' in c.name, .75), (_n('wing.f'), 1.35), (_n('wing.'), 1.35), (_n('ferrule'), .9),
    (_n('scope.ocl', 'scope.obj'), .5), (_n('scope'), 1.2), (_n('lens'), 1.6), (_n('wrap'), 1.2), (_n('ring', 'post'), .8),
    (_n('vane'), 1.3), (_n('shaft'), .9), (_n('nock', 'socket', 'head'), 1.0),
    (_n('bar'), .5), (_n('carriage'), .8), (_n('knob'), 1.0),
    (_n('srest', 'sdrawn'), .9),
]


def build():
    ch = []
    loom(ch); sleeve(ch); grip(ch); stock(ch); deck(ch); track(ch); slide(ch); fittings(ch); head(ch); wings(ch); mantle(ch); scope(ch); bolt(ch); strings(ch)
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
    assert np.linalg.norm(centre - D.MAG_HOME) < .05, ('bolt bounds centre off the seat', centre, D.MAG_HOME)
    return ch

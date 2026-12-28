"""HANGMAN (lever) driver: a new gun, so it writes the base art as well as the painted skin (from amr50.py).

    cd ~/ashfall/speed/tools/speed-weapons
    PY=/home/you/miniconda3/envs/gunskins/bin/python
    $PY -m speedfine.lever greybox OUT_DIR      # ortho views with datums and the S85 stand-in ghost, 3/4s, lever / magazine states
    $PY -m speedfine.lever stats                # triangles, bounds per slot, datum, feed axis, lever sweep and reach checks
    $PY -m speedfine.lever look 2048 1 OUT_DIR  # look-dev bake (work/bake-2048-ss1) + views and close-ups
    $PY -m speedfine.lever baseart              # lever.json / .meshbin / .meta into HandsWeapons (flat-colour base art)
    $PY -m speedfine.lever index                # add the lever profile row to WeaponSkins/index.json (once; backup first)
    $PY -m speedfine.lever final                # 2048 px ss2 bake, back up index.json, install HANGMAN as lever's default
    $PY -m speedfine.lever evidence             # renders of the INSTALLED skin, lever states, distance, compare sheets
"""
import copy, fcntl, json, os, shutil, struct, sys, time, uuid
import numpy as np
from PIL import Image
from . import common as C
from . import lever_datums as D
from . import lever_model as M
from .mk18 import ghost_edges
from .cx4 import _plane_cut
from .mp5 import feed_axis

PROFILE, SKIN_ID, SKIN_LABEL = 'lever', 'hangman', 'HANGMAN'
CAMPAIGN = '/home/you/ashfall/campaign/speed/weapons/lever'
WORK = CAMPAIGN + '/work'
EVID = CAMPAIGN + '/evidence'
GREY = dict(timber=(.42, .38, .33), iron=(.12, .12, .13), rope=(.66, .56, .40), twine=(.45, .12, .10), bell=(.62, .46, .22), bellin=(.25, .18, .10), oak=(.36, .22, .12), steel=(.30, .27, .24), dark=(.06, .06, .06), bronze=(.55, .38, .18), barrel=(.28, .25, .22), lever=(.32, .30, .28),
            sally=(.70, .30, .28), hemp=(.62, .52, .34), leather=(.10, .08, .07), tube=(.30, .27, .24), crown=(.60, .42, .20), bolt=(.45, .44, .42),
            hammer=(.38, .36, .34), src=(.55, .55, .58), src_mag=(.75, .55, .35))
BG = (.36, .38, .42)
PBR_BG = (.30, .32, .36)
FULL = ((0, -20, 147), 530)
TGT_34 = (0, 0, 140)
EYE_34 = (1100, 480, 950)
EYE_34RL = (-1100, 520, -500)
SHOOTER = ((-100, 230, -520), (0, 70, 200))
SIGHT = ((0, D.SIGHT_Y + .6, -320), (0, D.SIGHT_Y, D.FRONT_SIGHT[2]))
WORLD_SCALE = dict(lever=1.0, s85=1.12, akm=.945)
WOOD, METAL, SOFT, MAG, BOLT, LEVER = M.SLOTS
SRC = 's85'
SRC_SCALE = 1.12
SRC_GLOVE = np.array([0.0, -57.0 + 76.2 / 1.12, -25.0 - 50.8 / 1.12])   # the S85 fit lever borrows on stand-in art (model units)
GUN_LEN = 986.0


def pts(ch, parts=None):
    return np.vstack([c.P for c in ch if parts is None or c.part in parts]) * 1000


def named(ch, *prefixes):
    return [c for c in ch if c.name.startswith(prefixes)]


# ------------------------------------------------------------------------------------------------ the lever action poses
def posed(charts, travel_mm, keep=None):
    """Copies with the bolt slid back travel x BOLT_RATIO and the lever turned about the pivot (R27LeverAction replayed)."""
    a = D.angle_at(travel_mm); out = []
    th = np.radians(a); Rm = np.array([[1, 0, 0], [0, np.cos(th), -np.sin(th)], [0, np.sin(th), np.cos(th)]])   # (x, y, z): y' = y c - z s, z' = y s + z c
    for c in charts:
        if c.part == BOLT:
            d = copy.copy(c); d.P = c.P + np.array([0, 0, -travel_mm * D.BOLT_RATIO]) * .001; out.append(d)
        elif c.part == LEVER and a:
            d = copy.copy(c); d.P = D.lever_rot(c.P * 1000, a) * .001; d.N = c.N @ Rm.T
            if getattr(c, 'T4', None) is not None:
                T4 = np.array(c.T4, float); T4[:, :3] = T4[:, :3] @ Rm.T; d.T4 = T4
            out.append(d)
        else: out.append(c)
    if keep is not None: keep.extend(out)
    return out


def _inside(p, loop):
    """Even-odd point-in-polygon (numpy), p (n,2), loop (m,2)."""
    x, y = p[:, 0][:, None], p[:, 1][:, None]
    a = loop; b = np.roll(loop, -1, 0)
    cond = (a[None, :, 1] > y) != (b[None, :, 1] > y)
    xi = a[None, :, 0] + (y - a[None, :, 1]) * (b[None, :, 0] - a[None, :, 0]) / np.where(np.abs(b[None, :, 1] - a[None, :, 1]) < 1e-12, 1e-12, b[None, :, 1] - a[None, :, 1])
    return ((x < xi) & cond).sum(1) % 2 == 1


def lever_region(angle):
    """The lever plate's side outline (z, y) and its ring hole, turned by angle."""
    out = M.lever_outline(); hole = S_hole()
    def rot(l):
        p = np.c_[np.zeros(len(l)), l[:, 1], l[:, 0]]; q = D.lever_rot(p, angle); return np.c_[q[:, 2], q[:, 1]]
    return rot(out), rot(hole)


def S_hole():
    from . import shapes as S
    h = M.RING_HOLE; return S.slot_loop(h['length'], h['width'], h['cz'], h['cy'], 0.0, seg=1.2)


def lever_sweep_check(log=print):
    """Through the throw (0..MAX_ANGLE) nothing fixed may sit inside the lever plate's outline: the trigger, the receiver's
    bottom, the wrist's bottom line (all within the plate's x range)."""
    trig = M.F(M.TRIGGER, [0, 0, 3.0, 2.0, 1.6, 2.0, 3.0], 1.0)
    rz = np.linspace(M.REC_Z[0], M.REC_Z[1], 240); recb = np.c_[rz, np.full_like(rz, M.REC_BOT)]
    keep = np.linalg.norm(recb - [D.PIVOT[2], D.PIVOT[1]], axis=1) > 9.3; recb = recb[keep]
    wz = np.linspace(-150.0, M.REC_Z[0], 120); wrist = np.c_[wz, M.belly(wz)]
    worst = []
    for a in np.linspace(0, D.MAX_ANGLE, 22):
        out, hole = lever_region(a)
        hits = {}
        for nm, P in (('trigger', trig), ('receiver bottom', recb), ('wrist bottom', wrist)):
            m = _inside(P, out) & ~_inside(P, hole); hits[nm] = int(m.sum())
        # clearance margins: lowest lever top vs receiver bottom, trigger-to-lever distance
        d_tr = np.min(np.linalg.norm(trig[:, None, :] - out[None, :, :], axis=2))
        worst.append((a, hits, d_tr))
    bad = [w for w in worst if any(w[1].values())]
    log('lever sweep 0..%.0f deg: collisions %s; closest trigger-to-lever-edge %.1f mm (at %.0f deg)' % (
        D.MAX_ANGLE, bad[:3] if bad else 'none', min(w[2] for w in worst), min(worst, key=lambda w: w[2])[0]))
    return not bad


def offer_seat(ch):
    """R24MagazineClearance.Offer replayed in model mm: the offered magazine's centre below the seat."""
    seat = np.asarray(D.MAG_HOME, float); edge = -np.inf
    for slot in (WOOD, METAL, SOFT):
        P = pts(ch, {slot}); lo, hi = P.min(0), P.max(0); c = (lo + hi) / 2; e = (hi - lo) / 2
        edge = max(edge, (seat[1] - c[1]) + e[1])
    m = pts(ch, {MAG}); near = -(m.max(0) - m.min(0))[1] / 2
    travel = D.INSERT[1] - D.OFFER[1]
    dist = max(120.0, max(travel, edge - near + 35.0))
    return seat - np.array([0, dist, 0]), dict(edge=edge, near=near, distance=dist)


def check(ch, log=print):
    tris = sum(len(c.T) for c in ch); log('triangles %d (cap 35,000)' % tris); assert tris <= 35000
    for s in M.SLOTS:
        P = pts(ch, {s}); log('%s  %6d tris  x %6.1f..%5.1f  y %6.1f..%5.1f  z %6.1f..%6.1f' % (s, sum(len(c.T) for c in ch if c.part == s), *np.ravel(np.c_[P.min(0), P.max(0)])))
    m = pts(ch, {MAG}); centre = (m.min(0) + m.max(0)) / 2
    axis = feed_axis([c for c in ch if c.part == MAG])
    log('magazine bounds centre %s (seat %s) off %.3f mm; height %.1f mm (< 35: the game feeds it straight down; slice axis would be %s)' % (
        centre.round(2), D.MAG_HOME, np.linalg.norm(centre - D.MAG_HOME), np.ptp(m[:, 1]), np.round(axis, 4)))
    assert np.linalg.norm(centre - D.MAG_HOME) < .05
    assert np.ptp(m[:, 1]) < 35.0      # R24MagazineClearance.DownwardAxis: a magazine under 35 mm tall goes straight down (the slice axis is ignored)
    body = pts(ch, {WOOD, METAL, SOFT}); n_in = 0
    for (z0, z1, hw) in ((D.MAG_Z[0], 598.0, D.TUBE_R), (598.0, D.MAG_Z[1], D.CAP_R)):   # under the round tube's top at each x
        top = D.TUBE_Y + np.sqrt(np.maximum(0, hw * hw - body[:, 0] ** 2))
        sel = body[(np.abs(body[:, 0]) < hw - .2) & (body[:, 2] > z0 + .2) & (body[:, 2] < z1 - .2) & (body[:, 1] < top - .2)]; n_in += len(sel)
    log('body points inside the tube\'s straight-up path (tube x+-%.0f z %.0f..598, cap x+-%.0f z 598..%.0f): %d' % (D.TUBE_R, D.MAG_Z[0], D.CAP_R, D.MAG_Z[1], n_in)); assert not n_in
    offer, info = offer_seat(ch)
    log('offered tube centre %s (body edge %.1f, half height %.1f, drop %.1f mm); logical offer %s' % (offer.round(1), info['edge'], -info['near'], info['distance'], D.OFFER))
    assert abs(offer[1] - D.OFFER[1]) < .5, ('set D.OFFER_DROP to', info['distance'])
    for hand in (0, 1):
        approach = np.array([(2 * hand - 1) * 40.0, -12.0, -4.0])
        at_offer = np.asarray(D.OFFER) + approach; at_seat = np.asarray(D.INSERT) + approach
        ok = D.reach_ok(at_offer, D.OFFER, D.OFFER_REACH) and D.reach_ok(at_seat, D.INSERT, D.INSERT_REACH + D.SEAT_ALLOWANCE) and at_seat[1] - at_offer[1] >= D.INSERT_RISE
        racks = [D.reach_ok(np.asarray(D.CHARGING) + approach * .5 - (0, 0, t), np.asarray(D.CHARGING) - (0, 0, t), D.CHARGE_REACH) for t in (0, D.CYCLE, D.MAX_TRAVEL)]
        log('%s hand: offer grab + insert %s; rack grab at rest / 75 / 90 mm %s' % (('left', 'right')[hand], ok, racks)); assert ok and all(racks)
    sal = pts(named(ch, 'sally')); sc = (sal.min(0) + sal.max(0)) / 2
    log('sally centre %s (Charging %s) off %.2f mm; sally %.0f x %.0f mm' % (sc.round(2), D.CHARGING, np.linalg.norm(sc - D.CHARGING), np.ptp(sal[:, 2]), np.ptp(sal[:, 1])))
    assert np.linalg.norm(sc - D.CHARGING) < 1.0
    for t in (D.CYCLE, D.MAX_TRAVEL):
        a = D.angle_at(t); q = D.lever_rot(D.CHARGING, a)
        log('pull %.0f mm -> lever %.1f deg: sally centre moves to %s (back %.1f, down %.1f; the hand moved back %.0f)' % (
            t, a, q.round(1), D.CHARGING[2] - q[2], D.CHARGING[1] - q[1], t))
    assert lever_sweep_check(log)
    hole = M.RING_HOLE
    log('ring opening %.0f x %.0f mm (a gloved hand); lever pivot %s; lever x +-%.1f between lugs x +-%.1f' % (hole['length'], hole['width'], D.PIVOT, M.LEVER_X, M.LUG['x'][0]))
    bolt = pts(named(ch, 'bolt')); slide = D.MAX_TRAVEL * D.BOLT_RATIO
    log('bolt z %.1f..%.1f -> %.1f..%.1f at full throw (%.0f mm slide); bolt bottom y %.1f vs tang top %.1f / wrist top %.1f' % (
        bolt[:, 2].min(), bolt[:, 2].max(), bolt[:, 2].min() - slide, bolt[:, 2].max() - slide, slide, bolt[:, 1].min(), M.CHANNEL_FLOOR - .6, float(M._st[0](bolt[:, 2].min() - slide))))
    assert bolt[:, 1].min() > M.CHANNEL_FLOOR - .6 and bolt[:, 1].min() > M._st[0](bolt[:, 2].min() - slide)
    wz = D.GLOVE[2]; top, bot, hw = (float(f(wz)) for f in M._st)
    log('wrist at the glove z %.1f: y %.1f..%.1f, half width %.1f (glove contact y %.1f, pitched %.0f deg)' % (wz, bot, top, hw, D.GLOVE[1], D.GLOVE_PITCH)); assert bot < D.GLOVE[1] < top
    fe = named(ch, 'fore'); q = _plane_cut(fe, 2, D.SUPPORT[2]); q2 = q[np.abs(q[:, 0]) < 2]
    log('fore-end at the support z %.1f: belly y %.1f (support y %.1f -> %.1f mm above the fist anchor; pump12 28.5, AWP ~31), width %.1f' % (
        D.SUPPORT[2], q2[:, 1].min(), D.SUPPORT[1], q2[:, 1].min() - D.SUPPORT[1], np.ptp(q[:, 0])))
    allP = pts(ch); steel = pts(ch, {METAL})
    front = steel[np.hypot(steel[:, 0], steel[:, 1] - D.BORE_Y) < 12][:, 2].max()
    near = allP[(allP[:, 2] > D.MUZZLE[2] + .5) & (np.hypot(allP[:, 0], allP[:, 1] - D.BORE_Y) < 30)]
    log('muzzle face z %.2f (datum %.1f); points ahead near the bore: %d; overall x %.1f..%.1f y %.1f..%.1f z %.1f..%.1f (length %.0f mm)' % (
        front, D.MUZZLE[2], len(near), *np.ravel(np.c_[allP.min(0), allP.max(0)]), np.ptp(allP[:, 2])))
    assert abs(front - D.MUZZLE[2]) < .05 and not len(near)
    leaf = pts(named(ch, 'rs.leaf.rim')); lz = leaf[np.abs(leaf[:, 0]) < .3]; lz = lz[lz[:, 1] >= lz[:, 1].max() - 1.0] if len(lz) else lz; bead = pts(named(ch, 'fs.bead'))
    # the notch's narrowest line runs mid-thickness (its faces are bevelled .5 mm lower): the line the eye looks through
    notch = lz[np.abs(lz[:, 1] - D.SIGHT_Y) < 1.0][:, 1].max() if len(lz) else np.nan
    log('sight line y %.1f: rear notch bottom y %.2f at z %.1f; front bead top y %.2f at z %.1f' % (D.SIGHT_Y, notch, D.REAR_SIGHT[2], bead[:, 1].max(), D.FRONT_SIGHT[2]))
    assert abs(bead[:, 1].max() - D.SIGHT_Y) < .05 and abs(notch - D.SIGHT_Y) < .05
    blk = allP[(allP[:, 2] > D.REAR_SIGHT[2] + 4) & (allP[:, 2] < D.FRONT_SIGHT[2] - 8) & (np.abs(allP[:, 0]) < 6) & (np.abs(allP[:, 1] - D.SIGHT_Y) < 6)]
    log('points within 6 mm of the sight line between the sights: %d' % len(blk)); assert not len(blk)
    behind = allP[(allP[:, 2] < D.REAR_SIGHT[2] - 4) & (allP[:, 2] > -60) & (np.abs(allP[:, 0]) < 4) & (allP[:, 1] > D.SIGHT_Y - 1.0)]
    log('points behind the rear sight that rise into the eye line (y > %.0f): %d' % (D.SIGHT_Y - 1, len(behind))); assert not len(behind)


# ------------------------------------------------------------------------------------------------ renders
def stand_in():
    """The S85 source art at world scale, translated so its glove contact lands on lever's."""
    out = []; shift = (np.asarray(D.GLOVE) - SRC_GLOVE * SRC_SCALE) * .001
    for c in C.source_charts(SRC):
        d = copy.copy(c); d.P = c.P * SRC_SCALE + shift; out.append(d)
    return out


def render_view(ch, src, name, tgt, half, size, datums=True, ghost=True):
    cam = C.Ortho(name, tgt, half, size)
    img = cam.render(ch, mode='material', colors=GREY, cull=True, supersample=2, background=BG)
    if ghost:
        e = ghost_edges(cam, src, size); a = np.asarray(img).copy(); a[e > 0] = (0, 230, 255); img = Image.fromarray(a)
    if datums: C.overlay_datums(img, cam, D.datum_list(), grid=50 if half > 150 else 10)
    return img, cam


def offered(ch):
    seat_offer, _ = offer_seat(ch)
    body = [c for c in ch if c.part != MAG]
    return body + C.moved([c for c in ch if c.part == MAG], {MAG}, dy=seat_offer[1] - D.MAG_HOME[1]), body


def greybox(out):
    os.makedirs(out, exist_ok=True); t0 = time.time()
    ch = M.build(); src = stand_in(); keep = []
    print('charts %d, triangles %d' % (len(ch), sum(len(c.T) for c in ch)))
    for name in ('right', 'left', 'top', 'bottom'):
        img, _ = render_view(ch, src, name, FULL[0], FULL[1], (2600, 1200) if name in ('right', 'left') else (2600, 600))
        C.caption(img, 'HANGMAN greybox, %s (cyan: the S85 stand-in at world scale, glove aligned; marks: gameplay datums)' % name); img.save(os.path.join(out, 'gb-%s.png' % name))
    for name in ('front', 'rear'):
        img, _ = render_view(ch, src, name, (0, -10, 0), 150, (900, 1100)); C.caption(img, 'greybox, %s' % name); img.save(os.path.join(out, 'gb-%s.png' % name))
    for name, tgt, half, tag in (('right', (0, 20, 50), 170, 'rec-r'), ('left', (0, 20, 50), 170, 'rec-l'), ('right', (0, -10, -200), 170, 'stock-r'),
                                 ('right', (0, -50, 20), 110, 'lever-r'), ('right', (0, 40, 450), 200, 'fore-r'), ('right', (0, 50, 600), 70, 'muzzle-r')):
        img, _ = render_view(ch, src, name, tgt, half, (1600, 1100), datums=False, ghost=False)
        C.caption(img, 'greybox close-up, %s' % tag); img.save(os.path.join(out, 'gb-zoom-%s.png' % tag))
    for tag, eye, tgt in (('34-fr', EYE_34, TGT_34), ('34-rl', EYE_34RL, TGT_34), ('34-lever', (380, -260, 260), (0, -60, 20)), ('34-muzzle', (300, 160, 800), (0, 40, 590)),
                          ('34-stock', (-420, 120, -460), (0, 0, -220))):
        q = C.persp(ch, eye, tgt, size=(1800, 1200), fov=34 if tag in ('34-fr', '34-rl') else 30, mode='material', colors=GREY, background=BG)
        C.caption(q, 'greybox, three-quarter %s' % tag); q.save(os.path.join(out, 'gb-%s.png' % tag))
    q = C.persp(ch, SHOOTER[0], SHOOTER[1], size=(1800, 1200), fov=50, mode='material', colors=GREY, background=BG)
    C.caption(q, 'greybox, shooter\'s eye'); q.save(os.path.join(out, 'gb-shooter.png'))
    q = C.persp(ch, SIGHT[0], SIGHT[1], size=(1400, 1100), fov=22, mode='material', colors=GREY, background=BG)
    C.caption(q, 'greybox, sight picture'); q.save(os.path.join(out, 'gb-sight.png'))
    states = []
    off, body = offered(ch)
    for tag, chs in (('lever closed', ch), ('pull 37 mm (mid-throw)', posed(ch, 37.0, keep)), ('pull 75 mm (cycles)', posed(ch, D.CYCLE, keep)),
                     ('pull 90 mm (open, bolt back)', posed(ch, D.MAX_TRAVEL, keep)), ('magazine out', body), ('magazine offered (game position)', off)):
        for name in ('right', 'left'):
            img, _ = render_view(chs, src, name, (0, -40, 160), 400, (1300, 900), datums=False, ghost=False)
            C.caption(img, '%s, %s' % (tag, name)); states.append(img)
    C.grid_sheet(states, 2, title='HANGMAN greybox lever and magazine states').save(os.path.join(out, 'gb-reload-states.png'))
    check(ch)
    print('wrote', out, '%.1fs' % (time.time() - t0))


def stats():
    ch = M.build(); groups = {}
    for c in ch: k = c.name.split('.')[0].split('~')[0]; groups[k] = groups.get(k, 0) + len(c.T)
    print('triangles by prefix:', sorted(groups.items(), key=lambda kv: -kv[1])[:20])
    check(ch)


def do_bake(size=1024, ss=1, log=print):
    from . import lever_paint as PT
    ch = M.build(); t0 = time.time()
    scale, used = C.atlas.pack(ch, size)
    d = os.path.join(WORK, 'bake-%d-ss%d' % (size, ss)); os.makedirs(d, exist_ok=True)
    res = C.bake.bake(ch, PT.paint, size=size, ss=ss, cache_dir=os.path.join(WORK, 'cache'), ao_groups=PT.AO_GROUPS, log=log)
    C.bake.save(res, os.path.join(d, 'albedo.png'), os.path.join(d, 'surface.png'))
    for c in ch: c.metallic = PT.metallic(c)
    log('baked %d px ss%d: %.2f px/mm (world %.2f), atlas fill %.2f, coverage %.2f, %.0fs -> %s' % (size, ss, scale / 1000, scale / 1000 / D.SCALE, used,
        res['coverage'], time.time() - t0, d))
    return ch, d


CLOSEUPS = [('rec-r', (330, 60, 100), (19, 34, 52), 34), ('rec-l', (-330, 60, 100), (-19, 34, 52), 34),
            ('bell-r', (200, 40, 50), (19, 34, 50), 24), ('bell-l', (-200, 40, 50), (-19, 34, 50), 24),
            ('lever-r', (300, -120, 120), (0, -60, 25), 32), ('lever-l', (-300, -120, 120), (0, -60, 25), 32), ('sally', (180, -150, 60), (0, -98, 23), 26),
            ('stock-r', (420, 30, -120), (14, -5, -210), 36), ('stock-l', (-420, 30, -120), (-14, -5, -210), 36), ('wrist', (260, 60, -20), (10, 15, -70), 28),
            ('fore-r', (330, 10, 420), (14, 25, 300), 32), ('muzzle', (220, 120, 720), (0, 40, 600), 28), ('crown', (120, -40, 700), (0, 27, 605), 22),
            ('muffle', (200, -120, -170), (0, -95, -228), 26), ('top', (-100, 380, -60), (0, 60, 100), 34), ('sight', (140, 160, 40), (0, 72, 184), 22),
            ('butt', (-260, 40, -560), (0, -30, -340), 30)]


def pbr_views(ch, d, out, tag):
    os.makedirs(out, exist_ok=True); sh = C.pbr_shader(os.path.join(d, 'albedo.png'), os.path.join(d, 'surface.png'))
    kw = dict(mode='pbr', shader=sh, background=PBR_BG, supersample=2)
    for name, tgt, half, size in (('right', FULL[0], FULL[1], (2600, 1200)), ('left', FULL[0], FULL[1], (2600, 1200)), ('top', FULL[0], FULL[1], (2600, 600)),
                                  ('right', (0, 20, 50), 170, (1600, 1100)), ('left', (0, 20, 50), 170, (1600, 1100))):
        C.Ortho(name, tgt, half, size).render(ch, **kw).save(os.path.join(out, '%s-%s-%d.png' % (tag, name, half)))
    C.persp(ch, EYE_34, TGT_34, size=(2200, 1500), fov=34, **kw).save(os.path.join(out, '%s-34.png' % tag))
    C.persp(ch, SHOOTER[0], SHOOTER[1], size=(2000, 1300), fov=50, **kw).save(os.path.join(out, '%s-shooter.png' % tag))
    for key, eye, tgt, fov in CLOSEUPS:
        C.persp(ch, eye, tgt, size=(1800, 1240), fov=fov, **kw).save(os.path.join(out, '%s-z-%s.png' % (tag, key)))
    _distance_sheet(ch, sh, os.path.join(out, '%s-distance.png' % tag), 'HANGMAN at game distance (look bake)')


def _distance_sheet(ch, sh, path, title):
    """Side and three-quarter views resampled to the pixels a Quest 3 gives the ~1 m gun (about 25 px/degree) at 1.5, 3, 6 and 10 m."""
    kw = dict(mode='pbr', shader=sh, background=PBR_BG, supersample=2)
    W, H = 2600, 1200; gun_px = GUN_LEN / (2 * FULL[1]) * W
    tiles = []
    views = [('right', C.Ortho('right', FULL[0], FULL[1], (W, H)).render(ch, **kw)), ('left', C.Ortho('left', FULL[0], FULL[1], (W, H)).render(ch, **kw)),
             ('three-quarter', C.persp(ch, EYE_34, TGT_34, size=(W, H), fov=34, **kw))]
    for name, big in views:
        for metres in (1.5, 3, 6, 10):
            px = 2 * np.degrees(np.arctan(GUN_LEN / 1000 / 2 / metres)) * 25.0; k = px / gun_px
            small = big.resize((max(1, round(W * k)), max(1, round(H * k))), Image.LANCZOS)
            up = max(1, int(600 / small.width)); img = small.resize((small.width * up, small.height * up), Image.NEAREST)
            canvas = Image.new('RGB', (max(700, img.width + 20), 440), tuple(int(c * 255) for c in PBR_BG)); canvas.paste(img, ((canvas.width - img.width) // 2, (440 - img.height) // 2))
            C.caption(canvas, '%s at %g m (gun %d px, shown %dx)' % (name, metres, round(px), up), 15); tiles.append(canvas)
    C.grid_sheet(tiles, 4, title=title).save(path)


# ------------------------------------------------------------------------------------------------ base art (HandsWeapons)
BASE_PARTS = ['Body', 'Body', 'Body', 'Magazine', 'Bolt', 'Bolt/Lever']
BASE_MATS = [  # dark oak, browned steel, black leather (flat colours; the painted skin is the default look)
    dict(color=[.20, .12, .07, 1], metallic=0, roughness=.6), dict(color=[.16, .13, .11, 1], metallic=.5, roughness=.5),
    dict(color=[.05, .04, .035, 1], metallic=0, roughness=.65)]
BASE_MAT_OF_PART = [0, 1, 2, 1, 1, 1]
META_TEXT = 'fileFormatVersion: 2\r\nguid: %s\r\n'


def base_meshes(ch):
    out = {}
    for i, s in enumerate(M.SLOTS):
        P, N, T, n = [], [], [], 0
        for c in ch:
            if c.part != s or not len(c.T): continue
            P.append(c.P); N.append(c.N); T.append(c.T + n); n += len(c.P)
        out[i] = (np.vstack(P), np.vstack(N), np.vstack(T))
    return out


def baseart(log=print):
    ch = M.build(); meshes = base_meshes(ch)
    blob = bytearray(struct.pack('<iI', 0x5232334d, len(M.SLOTS)))
    for i in range(len(M.SLOTS)):
        P, N, T = meshes[i]
        v = np.zeros((len(P), 8), '<f4'); v[:, :3] = P; v[:, 3:6] = N
        idx = T.astype('<i4').ravel()
        blob += struct.pack('<iii', len(v), len(idx), BASE_MAT_OF_PART[i]) + v.tobytes() + idx.tobytes()
    mats = [dict(m, doubleSided=False, alphaMode='OPAQUE', baseColor='', normal='', metallicMap='', occlusion='') for m in BASE_MATS]
    manifest = json.dumps(dict(materials=mats, parts=BASE_PARTS))
    for name, data in (('lever.meshbin', bytes(blob)), ('lever.json', manifest.encode())):
        path = os.path.join(C.HW, name); tmp = path + '.tmp'; open(tmp, 'wb').write(data); os.replace(tmp, path)
        meta = path + '.meta'
        if not os.path.exists(meta): open(meta, 'w', newline='').write(META_TEXT % uuid.uuid5(uuid.NAMESPACE_URL, 'ashfall-speed/handsweapons/' + name).hex)
        log('%s %d bytes' % (path, len(data)))
    back = C.read_meshbin('lever')
    for (name, P, T), i in zip(back, range(len(M.SLOTS))):
        wp, _, wt = meshes[i]
        assert np.allclose(P * .001, wp, atol=1e-6) and np.array_equal(T, wt), name
    m = back[3][1]
    log('read back %d parts %s, %d triangles; magazine bounds centre %s mm' % (len(back), [b[0] for b in back], sum(len(b[2]) for b in back),
        ((m.min(0) + m.max(0)) / 2).round(3)))


# ------------------------------------------------------------------------------------------------ index row and install
def index_row():
    parts = [dict(index=i, part=p, offset=[0.0, 0.0, 0.0]) for i, p in enumerate(BASE_PARTS)]
    return dict(id=PROFILE, pack='AssaultLever', packColor=[0.25098039215686274, 0.20784313725490197, 0.2], arts=[dict(name='lever', parts=parts)], turns=[], skins=[])


def add_index_row(log=print):
    """Appends the lever profile (no skins yet) after the last profile, byte-exact for every other row, under the lock."""
    path = os.path.join(C.DEST, 'index.json')
    with open(C.INDEX_LOCK, 'w') as lk:
        fcntl.flock(lk, fcntl.LOCK_EX)
        text = open(path).read(); index = json.loads(text)
        if any(p['id'] == PROFILE for p in index['profiles']): log('lever row already present'); return
        bdir = os.path.join(CAMPAIGN, 'backup'); os.makedirs(bdir, exist_ok=True)
        shutil.copy2(path, os.path.join(bdir, 'index.json.%s.bak' % time.strftime('%Y%m%d_%H%M')))
        end = text.rindex(']'); close = text.rindex('}', 0, end)
        indent = '  '
        row = json.dumps(index_row(), indent=1).replace('\n', '\n' + indent)
        text2 = text[:close + 1] + ',\n' + indent + row + text[close + 1:]
        new = json.loads(text2)
        assert new['profiles'][:-1] == index['profiles'] and new['profiles'][-1] == index_row() and {k: v for k, v in new.items() if k != 'profiles'} == {k: v for k, v in index.items() if k != 'profiles'}
        t = path + '.tmp'; open(t, 'w', newline='\n').write(text2); os.replace(t, path)
    log('index.json: lever row added (%d -> %d bytes)' % (len(text), len(text2)))


def final(log=print):
    ch, d = do_bake(2048, 2, log)
    bdir = os.path.join(CAMPAIGN, 'backup'); os.makedirs(bdir, exist_ok=True)
    shutil.copy2(os.path.join(C.DEST, 'index.json'), os.path.join(bdir, 'index.json.%s.bak' % time.strftime('%Y%m%d_%H%M')))
    entry, st = C.install_skin(PROFILE, M, ch, d, SKIN_ID, SKIN_LABEL, first=True, log=log)
    log('installed %s: %d triangles, %d vertices, slots %s' % (entry['file'], st['triangles'], st['vertices'], st['slots']))
    readback(log)
    return ch, d


def readback(log=print):
    index = json.load(open(os.path.join(C.DEST, 'index.json'))); row = [p for p in index['profiles'] if p['id'] == PROFILE][0]
    entry = row['skins'][0]; assert (entry['id'], entry['label']) == (SKIN_ID, SKIN_LABEL)
    for k, suf in (('file', '.skinbin'), ('albedo', '-albedo.png'), ('surface', '-surface.png'), ('astc', '.r26t'), ('proxy', '-proxy.r26t')):
        name = entry[k]; assert name == 'lever-hangman' + suf, name
        meta = open(os.path.join(C.DEST, name + '.meta')).read(); assert 'guid: %s' % C._guid(name) in meta, name
    slots = C.read_skinbin(os.path.join(C.DEST, entry['file']))
    assert set(slots) == {('lever', i) for i in range(6)}, sorted(slots)
    for k, s in sorted(slots.items()):
        assert len(s['T']) and s['T'].max() < len(s['P']) and np.isfinite(s['P']).all() and s['UV'].min() >= 0 and s['UV'].max() <= 1, k
    for field, crc in zip(('albedo', 'surface'), entry['crc']):
        p = os.path.join(C.DEST, entry[field])
        with Image.open(p) as im: assert im.size == (2048, 2048), im.size
        assert C.texpack.crc32_file(p) == crc
    for key, size in (('astc', 2048), ('proxy', 64)):
        recs = C.texpack.read(os.path.join(C.DEST, entry[key])); assert len(recs) == 2 and all(r['width'] == size for r in recs) and [r['crc'] for r in recs] == entry['crc']
    m = slots[('lever', 3)]['P'] * 1000; mc = (m.min(0) + m.max(0)) / 2
    log('readback OK: %s, %d slots (%s triangles), 2048 px PNGs with matching CRCs, ASTC + proxy records; installed magazine bounds centre %s' % (
        entry['file'], len(slots), sum(len(s['T']) for s in slots.values()), mc.round(3)))
    assert np.linalg.norm(mc - D.MAG_HOME) < .05
    return entry


def _shot(charts, sh, cam=None, eye=None, tgt=None, size=(1600, 1000), fov=30):
    kw = dict(mode='pbr', shader=sh, background=PBR_BG, supersample=2)
    C.prime(sh, charts)
    if cam is not None: return cam.render(charts, **kw)
    return C.persp(charts, eye, tgt, size=size, fov=fov, **kw)


def _raw_posed(ch, travel):
    """Installed RawCharts posed like the game: part names are 'lever#4' (bolt) and 'lever#5' (lever)."""
    out = []
    for c in posed(ch, travel):
        out.append(c)
    return out


def evidence(log=print):
    ch, sh = C.installed_skin(PROFILE, SKIN_ID); out = EVID; os.makedirs(out, exist_ok=True); t0 = time.time()

    def save(img, name, cap):
        C.caption(img, cap); path = os.path.join(out, name); img.save(path); log(path); return img
    big = (3000, 1380)
    save(_shot(ch, sh, C.Ortho('right', FULL[0], FULL[1], big)), 'hangman-right.png', 'LEVER HANGMAN, right side (installed skin, read back from WeaponSkins)')
    save(_shot(ch, sh, C.Ortho('left', FULL[0], FULL[1], big)), 'hangman-left.png', 'HANGMAN, left side')
    save(_shot(ch, sh, C.Ortho('top', FULL[0], FULL[1], (3000, 700))), 'hangman-top.png', 'HANGMAN, top')
    save(_shot(ch, sh, eye=EYE_34, tgt=TGT_34, size=(2400, 1600), fov=34), 'hangman-34.png', 'HANGMAN, three-quarter front right')
    save(_shot(ch, sh, eye=EYE_34RL, tgt=TGT_34, size=(2400, 1600), fov=34), 'hangman-34-rear-left.png', 'HANGMAN, three-quarter rear left')
    save(_shot(ch, sh, eye=SHOOTER[0], tgt=SHOOTER[1], size=(2400, 1500), fov=50), 'hangman-shooter.png', 'HANGMAN, the shooter\'s view (behind and above, left)')
    save(_shot(ch, sh, eye=SIGHT[0], tgt=SIGHT[1], size=(1800, 1400), fov=22), 'hangman-sightpicture.png', 'sight picture: U-notch leaf to the bronze bead')
    save(_shot(ch, sh, C.Ortho('right', (0, 30, 55), 120, (2200, 1300))), 'hangman-receiver-right.png', 'close-up, right bronze plate: method lines and the tenor bell')
    save(_shot(ch, sh, C.Ortho('left', (0, 30, 55), 120, (2200, 1300))), 'hangman-receiver-left.png', 'close-up, left bronze plate')
    save(_shot(ch, sh, C.Ortho('right', (0, -5, -200), 160, (2200, 1300))), 'hangman-stock-right.png', 'close-up, gallows-frame stock, right')
    save(_shot(ch, sh, C.Ortho('right', (0, -60, 25), 85, (2000, 1300))), 'hangman-lever-right.png', 'close-up, the rope-wrapped lever loop, right')
    for key, eye, tgt, fov in CLOSEUPS:
        save(_shot(ch, sh, eye=eye, tgt=tgt, size=(1800, 1240), fov=fov), 'hangman-z-%s.png' % key, 'close-up: %s' % key)
    tiles = []; keep = []
    off, body = offered(ch)
    for tag, travel in (('lever closed (at rest)', 0.0), ('mid-throw: pull 37 mm, lever %.0f deg' % D.angle_at(37.0), 37.0),
                        ('pull 75 mm: the action cycles (lever %.0f deg)' % D.angle_at(D.CYCLE), D.CYCLE), ('open: pull 90 mm, lever %.0f deg, bolt back %.0f mm' % (D.MAX_ANGLE, D.MAX_TRAVEL * D.BOLT_RATIO), D.MAX_TRAVEL)):
        cs = posed(ch, travel, keep)
        for view_name in ('right', 'left'):
            img = _shot(cs, sh, C.Ortho(view_name, (0, -10, 60), 260, (1300, 900))); C.caption(img, '%s, %s' % (tag, view_name)); tiles.append(img)
    img = _shot(body, sh, C.Ortho('right', (0, -40, 380), 330, (1300, 900))); C.caption(img, 'magazine out: the front tube length is off'); tiles.append(img)
    img = _shot(off, sh, C.Ortho('right', (0, -60, 380), 330, (1300, 900))); C.caption(img, 'magazine offered where the game puts it (straight below the seat)'); tiles.append(img)
    mid = [c for c in body] + C.moved([c for c in ch if c.part == MAG], {MAG}, dy=-40.0)
    img = _shot(mid, sh, eye=(380, -240, 700), tgt=(0, 10, 520), size=(1300, 900), fov=34); C.caption(img, 'magazine insert: the tube pushed straight up into the band'); tiles.append(img)
    img = _shot(ch, sh, eye=(380, -160, 760), tgt=(0, 25, 520), size=(1300, 900), fov=34); C.caption(img, 'magazine inserted (seated under the barrel)'); tiles.append(img)
    C.grid_sheet(tiles, 2, title='HANGMAN lever and magazine states (installed skin)').save(os.path.join(out, 'hangman-reload-states.png'))
    log(os.path.join(out, 'hangman-reload-states.png'))
    _distance_sheet(ch, sh, os.path.join(out, 'hangman-distance.png'), 'HANGMAN at game distance (installed skin, Quest 3 pixels)')
    log(os.path.join(out, 'hangman-distance.png'))
    check(M.build(), log)
    compare(ch, sh, log)
    log('evidence %.0fs' % (time.time() - t0))


def compare(ch, sh, log=print):
    rows = [('LEVER HANGMAN (new gun)', ch, sh, 'lever')]
    for gun, skin, label in (('s85', 'marshlight', 'S85 MARSHLIGHT (default skin; lever\'s stand-in art)'), ('akm', 'vigil', 'AKM VIGIL (default skin)')):
        r, rs = C.installed_skin(gun, skin); rows.append((label, r, rs, gun))
    tiles = []; closes = []
    ext = []
    for _, cs, _, g in rows:
        P = np.vstack([c.P for c in cs]) * 1000 * WORLD_SCALE[g]; ext.append(np.ptp(P, 0))
    half_world = max(e[2] for e in ext) * .53; H = int(2400 * max(e[1] for e in ext) / (2 * half_world) * 1.15)
    for label, cs, shd, gun in rows:
        P = np.vstack([c.P for c in cs]) * 1000; lo, hi = P.min(0), P.max(0); ctr = (lo + hi) / 2; k = WORLD_SCALE[gun]
        img = _shot(cs, shd, C.Ortho('right', (0, ctr[1], ctr[2]), half_world / k, (2400, H))); C.caption(img, '%s, right side, same world scale' % label); tiles.append(img)
        tgt = (0, ctr[1], lo[2] + (hi[2] - lo[2]) * .4)
        img = _shot(cs, shd, eye=(np.array(tgt) + np.array([700, 220, 520]) / k), tgt=tgt, size=(1100, 820), fov=34); C.caption(img, label + ', three-quarter'); closes.append(img)
    C.grid_sheet(tiles, 1, title='Same lights, same world scale').save(os.path.join(EVID, 'compare-side.png')); log(os.path.join(EVID, 'compare-side.png'))
    C.grid_sheet(closes, 3, title='Three-quarter views, same lights').save(os.path.join(EVID, 'compare-closeups.png')); log(os.path.join(EVID, 'compare-closeups.png'))


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'greybox': greybox(sys.argv[2])
    elif cmd == 'stats': stats()
    elif cmd == 'baseart': baseart()
    elif cmd == 'index': add_index_row()
    elif cmd == 'final': final()
    elif cmd == 'readback': readback()
    elif cmd == 'evidence': evidence()
    elif cmd == 'look':
        size, ss = int(sys.argv[2]), int(sys.argv[3]); ch, d = do_bake(size, ss); pbr_views(ch, d, sys.argv[4], 'look')
    else: raise SystemExit(__doc__)

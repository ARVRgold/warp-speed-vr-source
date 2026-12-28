"""NIGHTJAR (xbow) driver: a new gun, so it writes the base art as well as the painted skin (from amr50.py).

    cd ~/ashfall/speed/tools/speed-weapons
    PY=/home/you/miniconda3/envs/gunskins/bin/python
    $PY -m speedfine.xbow greybox OUT_DIR      # ortho views with datums and the P90 stand-in ghost (world scale, glove aligned), 3/4s, states
    $PY -m speedfine.xbow stats                # triangles, bounds per slot, datum, top-feed and reach checks
    $PY -m speedfine.xbow look 2048 1 OUT_DIR  # look-dev bake (work/bake-2048-ss1) + views and close-ups
    $PY -m speedfine.xbow baseart              # xbow.json / .meshbin / .meta into HandsWeapons (flat-colour base art)
    $PY -m speedfine.xbow index                # add the xbow profile row to WeaponSkins/index.json (once; backup first)
    $PY -m speedfine.xbow final                # 2048 px ss2 bake, back up index.json, install NIGHTJAR as xbow's default
    $PY -m speedfine.xbow evidence             # renders of the INSTALLED skin, string/bolt states, distance, compare sheets
"""
import copy, fcntl, json, os, shutil, struct, sys, time, uuid
import numpy as np
from PIL import Image
from . import common as C
from . import xbow_datums as D
from . import xbow_model as M
from .mk18 import ghost_edges
from .cx4 import _plane_cut

PROFILE, SKIN_ID, SKIN_LABEL = 'xbow', 'nightjar', 'NIGHTJAR'
CAMPAIGN = '/home/you/ashfall/campaign/speed/weapons/xbow'
WORK = CAMPAIGN + '/work'
EVID = CAMPAIGN + '/evidence'
GREY = dict(feather=(.46, .30, .18), plumage=(.40, .27, .17), eyering=(.75, .62, .40), eye=(.05, .04, .04), bristle=(.12, .10, .08), tar=(.30, .22, .16), peg=(.45, .36, .25), leather=(.36, .24, .14), bronze=(.42, .50, .36), cavity=(.03, .03, .03), knob=(.55, .45, .30),
            limb=(.62, .52, .36), brass=(.62, .52, .24), glass=(.10, .16, .20), nock=(.70, .66, .55), shaft=(.55, .42, .28), iron=(.30, .31, .33),
            vane=(.80, .78, .70), string=(.16, .14, .12), serving=(.62, .58, .48), src=(.55, .55, .58), src_mag=(.75, .55, .35))
BG = (.36, .38, .42)
PBR_BG = (.30, .32, .36)
FULL = ((0, 0, 188), 560)
TGT_34 = (0, 20, 200)
EYE_34 = (1250, 560, 1250)
EYE_34RL = (-1250, 620, -820)
SHOOTER = ((-110, 230, -520), (0, 70, 320))
SIGHT = (D.EYE, (0, D.SCOPE_Y, D.SCOPE_Z[1]))
WORLD_SCALE = dict(xbow=1.0, p90=.72, awp=1.0)
WOOD, BRONZE, SOFT, MAG, BOLT, SREST, SDRAWN = M.SLOTS
BODY = (WOOD, BRONZE, SOFT)
SRC, SRC_SCALE = 'p90', .72
SRC_GLOVE = np.array([0.0, -57.0, -25.0])
GUN_LEN = 1040.0


def pts(ch, parts=None):
    return np.vstack([c.P for c in ch if parts is None or c.part in parts]) * 1000


def named(ch, *prefixes):
    return [c for c in ch if c.name.startswith(prefixes)]


# ------------------------------------------------------------------------------------------------ the string presenter
def draw_fraction(phase, travel):
    """R27XbowString replayed: 1 when Ready, the cocking fraction in NeedsRack, 0 otherwise."""
    return 1.0 if phase == 'ready' else float(np.clip(travel / D.MAX_TRAVEL, 0, 1)) if phase == 'needsrack' else 0.0


def present(ch, phase, travel=0.0, offered=False):
    """The charts the game shows: phase 'ready' (cocked + loaded), 'needsrack' (bolt seated, slide back `travel` mm),
    'needsmag' (shot: no bolt, string at rest; `offered` puts the loose bolt where the game offers it)."""
    f = draw_fraction(phase, travel); drawn = f > .02
    zmax = pts(ch, {SDRAWN})[:, 2].max() * .001
    out = []
    for c in ch:
        if c.part == SREST and drawn: continue
        if c.part == SDRAWN:
            if not drawn: continue
            d = copy.copy(c); d.P = c.P.copy(); d.P[:, 2] = c.P[:, 2] * f + (1 - f) * zmax; out.append(d); continue
        if c.part == MAG and phase == 'needsmag':
            if offered:
                seat, _ = offer_seat(ch); d = copy.copy(c); d.P = c.P + (seat - np.asarray(D.MAG_HOME)) * .001; out.append(d)
            continue
        if c.part == BOLT and phase == 'needsrack':
            d = copy.copy(c); d.P = c.P - np.array([0, 0, travel]) * .001; out.append(d); continue
        out.append(c)
    return out


# ------------------------------------------------------------------------------------------------ geometry checks
def offer_seat(ch):
    """R24MagazineClearance.Offer (top feed) replayed in model mm: the offered bolt behind and above its seat."""
    seat = np.asarray(D.MAG_HOME, float); edge = -np.inf
    for slot in BODY:
        P = pts(ch, {slot}); lo, hi = P.min(0), P.max(0); c = (lo + hi) / 2; e = (hi - lo) / 2
        edge = max(edge, (c[1] - seat[1]) + e[1])
    m = pts(ch, {MAG}); near = -(m.max(0) - m.min(0))[1] / 2
    travel = np.asarray(D.OFFER) - np.asarray(D.INSERT)
    dist = max(travel[1], edge - near + D.OFFER_GAP)
    return seat + np.array([0, dist, min(0.0, travel[2])]), dict(edge=edge, near=near, distance=dist, computed=edge - near + D.OFFER_GAP)


def check(ch, log=print):
    tris = sum(len(c.T) for c in ch); log('triangles %d (cap 35,000)' % tris); assert tris <= 35000
    for s in M.SLOTS:
        P = pts(ch, {s}); log('%s  %6d tris  x %6.1f..%5.1f  y %6.1f..%5.1f  z %6.1f..%6.1f' % (s, sum(len(c.T) for c in ch if c.part == s), *np.ravel(np.c_[P.min(0), P.max(0)])))
    m = pts(ch, {MAG}); centre = (m.min(0) + m.max(0)) / 2
    log('loaded bolt bounds centre %s (seat %s) off %.3f mm; tip z %.2f (muzzle %.1f)' % (centre.round(2), D.MAG_HOME, np.linalg.norm(centre - D.MAG_HOME), m[:, 2].max(), D.MUZZLE[2]))
    assert np.linalg.norm(centre - D.MAG_HOME) < .05 and abs(m[:, 2].max() - D.MUZZLE[2]) < .05
    offer, info = offer_seat(ch)
    log('offered bolt centre %s (body top %.1f above the seat, bolt half height %.1f, rise %.1f, computed clearance %.1f); logical offer %s' % (
        offer.round(1), info['edge'], -info['near'], info['distance'], info['computed'], D.OFFER))
    assert np.linalg.norm(offer - np.asarray(D.OFFER)) < .5 and D.OFFER_RISE >= info['computed']
    body = pts(ch, set(BODY)); mo = m + (offer - D.MAG_HOME)
    lo, hi = mo.min(0) - 2, mo.max(0) + 2
    inside = body[np.all((body > lo) & (body < hi), axis=1)]
    log('body points inside the offered bolt\'s box (+2 mm): %d' % len(inside)); assert not len(inside)
    for hand in (0, 1):   # 0 = left-handed player (right support hand), 1 = right-handed player (left support hand)
        side = 1 if hand == 0 else -1
        approach = np.array([side * 30.0, 10.0, -20.0])
        at_offer = np.asarray(D.OFFER) + approach; at_seat = np.asarray(D.INSERT) + approach
        ok = (D.reach_ok(at_offer, D.OFFER, D.TOPFEED_REACH) and D.reach_ok(at_seat, D.INSERT, D.TOPFEED_REACH + D.SEAT_ALLOWANCE)
              and (at_seat[2] - at_offer[2]) >= D.INSERT_PUSH)
        cp = np.asarray(D.charging_point(hand == 0)); grab = cp + np.array([side * 12.0, 6.0, 0.0])
        rack = D.reach_ok(grab, cp, D.CHARGE_REACH)
        knob = pts(named(ch, 'knob%+d' % (1 if cp[0] > 0 else -1)))
        kc = np.array([(knob[:, 0].min() + knob[:, 0].max()) / 2, (knob[:, 1].min() + knob[:, 1].max()) / 2, (knob[:, 2].min() + knob[:, 2].max()) / 2])
        log('%s-handed player: bolt grab + push %.0f mm forward into the seat %s; rack grab at %s (knob centre %s, off %.1f mm) %s' % (
            ('left', 'right')[hand], at_seat[2] - at_offer[2], ok, cp, kc.round(1), np.linalg.norm(kc - cp), rack))
        assert ok and rack and np.linalg.norm(kc - cp) < 6.0
    car = pts(named(ch, 'carriage', 'knob', 'bar'))
    log('cocking slide z %.1f..%.1f at rest, %.1f..%.1f at 90 mm; track z %.1f..%.1f' % (car[:, 2].min(), car[:, 2].max(), car[:, 2].min() - 90,
        car[:, 2].max() - 90, *M.TRACK_Z))
    assert car[:, 2].min() - D.MAX_TRAVEL >= M.TRACK_Z[0] - 1 and car[:, 2].max() <= M.TRACK_Z[1] + 1
    gr = named(ch, 'grip')
    q = _plane_cut(gr, 1, D.GLOVE[1]); q = q[np.abs(q[:, 0]) < 1.5]
    log('backstrap at the glove height y %.1f: z %.1f (glove contact z %.1f)' % (D.GLOVE[1], q[:, 2].min(), D.GLOVE[2]))
    sl = named(ch, 'sleeve', 'loom')
    q = _plane_cut(sl, 2, D.SUPPORT[2]); q2 = q[np.abs(q[:, 0]) < 2]
    log('fore-end at the support z %.1f: y %.1f..%.1f, x %.1f..%.1f (belly %.1f mm above the fist anchor; AWP ~31, amr50 ~30)' % (
        D.SUPPORT[2], q2[:, 1].min(), q2[:, 1].max(), q[:, 0].min(), q[:, 0].max(), q2[:, 1].min() - D.GLOVE_SUPPORT[1]))
    sz = pts(named(ch, 'sleeve')); log('leather sleeve z %.1f..%.1f (support %.1f)' % (sz[:, 2].min(), sz[:, 2].max(), D.SUPPORT[2]))
    assert sz[:, 2].min() < D.SUPPORT[2] - 30 and sz[:, 2].max() > D.SUPPORT[2] + 30
    allP = pts([c for c in ch if c.part != SDRAWN])
    near = allP[(allP[:, 2] > D.MUZZLE[2] + .5) & (np.hypot(allP[:, 0], allP[:, 1] - D.BORE_Y) < 8)]
    log('points ahead of the bolt tip within 8 mm of the bore line: %d; overall x %.1f..%.1f y %.1f..%.1f z %.1f..%.1f (length %.0f, span %.0f mm)' % (
        len(near), *np.ravel(np.c_[allP.min(0), allP.max(0)]), np.ptp(allP[:, 2]), np.ptp(allP[:, 0])))
    assert not len(near)
    bp = pts([c for c in ch if c.part in BODY]); bore_blk = bp[(bp[:, 2] > D.LATCH_Z + 2) & (bp[:, 2] < D.TIP_Z) & (np.hypot(bp[:, 0], bp[:, 1] - D.BORE_Y) < D.SHAFT_R - .3)]
    log('body points inside the bolt shaft\'s path (latch .. tip): %d' % len(bore_blk)); assert not len(bore_blk)
    dr = pts(ch, {SDRAWN}); rs = pts(ch, {SREST}); lb = pts(named(ch, 'limb'))
    log('drawn string apex z %.1f (latch %.1f); rest string z %.1f..%.1f; limb bellies z %.1f..%.1f; tips x +-%.1f' % (
        dr[:, 2].min(), D.LATCH_Z, rs[:, 2].min(), rs[:, 2].max(), lb[:, 2].min(), lb[:, 2].max(), lb[:, 0].max()))
    assert abs(dr[:, 2].min() - D.LATCH_Z) < 6
    eye = np.asarray(D.EYE) * .001; mz = np.asarray(D.MUZZLE) * .001
    aimed = D.sniper_aimed(eye, (0, 0, 1), np.asarray(D.GLOVE) * .001, np.asarray(D.SUPPORT) * .001 + (0, .01, 0), mz, (0, 0, 1))
    log('R26SniperPosture.Aimed with the eye at the spyglass ocular %s: %s (bore line %.1f mm below the eye)' % (D.EYE, aimed, D.EYE[1] - D.BORE_Y))
    assert aimed
    sc = pts(named(ch, 'scope')); lens = named(ch, 'lens')
    log('spyglass y %.1f..%.1f z %.1f..%.1f; %d lens discs (material glass, opaque tinted)' % (sc[:, 1].min(), sc[:, 1].max(), sc[:, 2].min(), sc[:, 2].max(), len(lens)))
    assert len(lens) == 2 and all(c.material == 'glass' for c in lens)


# ------------------------------------------------------------------------------------------------ renders
def stand_in():
    """The P90 stand-in art at its .72 world scale, translated so its glove contact lands on xbow's."""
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


STATES = [('cocked and loaded (Ready)', 'ready', 0.0, False), ('shot: string at rest, bolt gone (NeedsMagazine)', 'needsmag', 0.0, False),
          ('bolt offered where the game puts it', 'needsmag', 0.0, True), ('bolt placed, slide forward (NeedsRack 0 mm)', 'needsrack', 0.0, False),
          ('cocking: slide back 45 mm', 'needsrack', 45.0, False), ('slide back 75 mm: cocks (HandlePull)', 'needsrack', 75.0, False)]


def greybox(out):
    os.makedirs(out, exist_ok=True); t0 = time.time()
    ch = M.build(); src = stand_in(); ready = present(ch, 'ready')
    print('charts %d, triangles %d' % (len(ch), sum(len(c.T) for c in ch)))
    for name in ('right', 'left', 'top', 'bottom'):
        img, _ = render_view(ready, src, name, FULL[0], FULL[1], (2600, 1100) if name in ('right', 'left') else (2600, 1700))
        C.caption(img, 'NIGHTJAR greybox, %s, cocked (cyan: the P90 stand-in at world scale .72, glove aligned; marks: gameplay datums)' % name)
        img.save(os.path.join(out, 'gb-%s.png' % name))
    for name in ('front', 'rear'):
        img, _ = render_view(ready, src, name, (0, 0, 0), 370, (1500, 800)); C.caption(img, 'greybox, %s' % name); img.save(os.path.join(out, 'gb-%s.png' % name))
    for name, tgt, half, tag in (('right', (0, 30, 40), 200, 'latch-r'), ('left', (0, 30, 240), 200, 'track-l'), ('right', (0, -20, -250), 130, 'stock-r'),
                                 ('right', (0, -50, 0), 110, 'grip-r'), ('right', (0, 20, 560), 180, 'riser-r'), ('top', (0, 0, 520), 200, 'riser-t'),
                                 ('top', (250, 0, 420), 120, 'tip-t'), ('right', (0, 105, 48), 150, 'scope-r')):
        img, _ = render_view(ready, src, name, tgt, half, (1600, 1100), datums=False, ghost=False)
        C.caption(img, 'greybox close-up, %s' % tag); img.save(os.path.join(out, 'gb-zoom-%s.png' % tag))
    for tag, eye, tgt in (('34-fr', EYE_34, TGT_34), ('34-rl', EYE_34RL, TGT_34), ('34-riser', (380, 260, 900), (0, 30, 560)),
                          ('34-knob', (-380, 160, 420), (-40, 30, 240)), ('34-stock', (-420, 140, -520), (0, 0, -240)), ('34-tip', (520, 200, 650), (300, 45, 410))):
        q = C.persp(ready, eye, tgt, size=(1800, 1200), fov=34 if tag in ('34-fr', '34-rl') else 30, mode='material', colors=GREY, background=BG)
        C.caption(q, 'greybox, three-quarter %s' % tag); q.save(os.path.join(out, 'gb-%s.png' % tag))
    q = C.persp(ready, SHOOTER[0], SHOOTER[1], size=(1800, 1200), fov=50, mode='material', colors=GREY, background=BG)
    C.caption(q, 'greybox, shooter\'s eye'); q.save(os.path.join(out, 'gb-shooter.png'))
    q = C.persp(ready, SIGHT[0], SIGHT[1], size=(1400, 1100), fov=30, mode='material', colors=GREY, background=BG)
    C.caption(q, 'greybox, eye at the spyglass'); q.save(os.path.join(out, 'gb-sight.png'))
    tiles = []
    for tag, phase, travel, off in STATES:
        img, _ = render_view(present(ch, phase, travel, off), src, 'top', (0, 0, 220), 420, (1300, 1000), datums=False, ghost=False)
        C.caption(img, tag + ', top'); tiles.append(img)
    C.grid_sheet(tiles, 3, title='NIGHTJAR greybox string and bolt states (top)').save(os.path.join(out, 'gb-states-top.png'))
    tiles = []
    for tag, phase, travel, off in STATES:
        img, _ = render_view(present(ch, phase, travel, off), src, 'right', (0, 60, 150), 380, (1300, 800), datums=False, ghost=False)
        C.caption(img, tag + ', right'); tiles.append(img)
    C.grid_sheet(tiles, 3, title='NIGHTJAR greybox string and bolt states (right)').save(os.path.join(out, 'gb-states-right.png'))
    check(ch)
    print('wrote', out, '%.1fs' % (time.time() - t0))


def stats():
    ch = M.build(); groups = {}
    for c in ch: k = c.name.split('.')[0].split('~')[0]; groups[k] = groups.get(k, 0) + len(c.T)
    print('triangles by prefix:', sorted(groups.items(), key=lambda kv: -kv[1])[:20])
    check(ch)


def do_bake(size=1024, ss=1, log=print):
    from . import xbow_paint as PT
    ch = M.build(); t0 = time.time()
    scale, used = C.atlas.pack(ch, size)
    d = os.path.join(WORK, 'bake-%d-ss%d' % (size, ss)); os.makedirs(d, exist_ok=True)
    res = C.bake.bake(ch, PT.paint, size=size, ss=ss, cache_dir=os.path.join(WORK, 'cache'), ao_groups=PT.AO_GROUPS, log=log)
    C.bake.save(res, os.path.join(d, 'albedo.png'), os.path.join(d, 'surface.png'))
    for c in ch: c.metallic = PT.metallic(c)
    log('baked %d px ss%d: %.2f px/mm, atlas fill %.2f, coverage %.2f, %.0fs -> %s' % (size, ss, scale / 1000, used, res['coverage'], time.time() - t0, d))
    return ch, d


CLOSEUPS = [('head', (250, 150, 800), (10, 20, 530), 30), ('head-front', (60, 40, 900), (0, 15, 540), 26), ('head-side', (420, 40, 560), (0, 15, 535), 26), ('wing', (260, 420, 250), (190, 50, 430), 34), ('wings-top', (0, 760, 250), (0, 40, 440), 50),
            ('stock-r', (420, 40, -120), (14, -10, -200), 30), ('stock-l', (-420, 40, -120), (-14, -10, -200), 30),
            ('grip', (300, -80, 140), (0, -60, -10), 30), ('latch', (260, 180, -60), (0, 50, 30), 26),
            ('track-l', (-300, 80, 360), (-30, 25, 220), 28), ('track-r', (300, 80, 360), (30, 25, 220), 28),
            ('fore-r', (340, -40, 520), (20, -5, 380), 30), ('riser', (300, 180, 760), (0, 40, 520), 28), ('rowlock', (140, 130, 640), (0, 50, 522), 20),
            ('stirrup', (280, 60, 900), (0, -10, 680), 28), ('limb-r', (380, 260, 640), (200, 45, 460), 28), ('limb-l', (-380, 260, 640), (-200, 45, 460), 28),
            ('tip-r', (420, 140, 560), (318, 45, 410), 20), ('tip-l', (-420, 140, 560), (-318, 45, 410), 20), ('limb-under', (220, -240, 560), (180, 40, 460), 30),
            ('scope', (220, 200, -40), (0, 108, 40), 28), ('ocular', (90, 150, -260), (0, 108, -82), 18), ('objective', (100, 160, 340), (0, 108, 178), 18),
            ('bolt', (160, 140, 300), (0, 47, 300), 26), ('butt', (-200, 60, -560), (0, -10, -320), 26)]


def pbr_views(ch, d, out, tag):
    os.makedirs(out, exist_ok=True); sh = C.pbr_shader(os.path.join(d, 'albedo.png'), os.path.join(d, 'surface.png'))
    kw = dict(mode='pbr', shader=sh, background=PBR_BG, supersample=2); rd = present(ch, 'ready')
    for name, tgt, half, size in (('right', FULL[0], FULL[1], (2600, 1100)), ('left', FULL[0], FULL[1], (2600, 1100)), ('top', FULL[0], FULL[1], (2600, 1700)),
                                  ('right', (0, -10, -180), 200, (1600, 1100)), ('left', (0, -10, -180), 200, (1600, 1100))):
        C.Ortho(name, tgt, half, size).render(rd, **kw).save(os.path.join(out, '%s-%s-%d.png' % (tag, name, half)))
    C.persp(rd, EYE_34, TGT_34, size=(2200, 1500), fov=34, **kw).save(os.path.join(out, '%s-34.png' % tag))
    C.persp(rd, SHOOTER[0], SHOOTER[1], size=(2000, 1300), fov=50, **kw).save(os.path.join(out, '%s-shooter.png' % tag))
    for key, eye, tgt, fov in CLOSEUPS:
        C.persp(rd, eye, tgt, size=(1800, 1240), fov=fov, **kw).save(os.path.join(out, '%s-z-%s.png' % (tag, key)))
    _distance_sheet(rd, sh, os.path.join(out, '%s-distance.png' % tag), 'NIGHTJAR at game distance (look bake)')


def _distance_sheet(ch, sh, path, title):
    """Side, top and three-quarter views resampled to the pixels a Quest 3 gives the 1.04 m crossbow (about 25 px/degree) at 1.5, 3, 6 and 10 m."""
    kw = dict(mode='pbr', shader=sh, background=PBR_BG, supersample=2)
    W, H = 2600, 1100; gun_px = GUN_LEN / (2 * FULL[1]) * W
    tiles = []
    views = [('right', C.Ortho('right', FULL[0], FULL[1], (W, H)).render(ch, **kw)), ('top', C.Ortho('top', FULL[0], FULL[1], (W, 1700)).render(ch, **kw)),
             ('three-quarter', C.persp(ch, EYE_34, TGT_34, size=(W, H), fov=34, **kw))]
    for name, big in views:
        for metres in (1.5, 3, 6, 10):
            px = 2 * np.degrees(np.arctan(GUN_LEN / 1000 / 2 / metres)) * 25.0; k = px / gun_px
            small = big.resize((max(1, round(big.width * k)), max(1, round(big.height * k))), Image.LANCZOS)
            up = max(1, int(600 / small.width)); img = small.resize((small.width * up, small.height * up), Image.NEAREST)
            canvas = Image.new('RGB', (max(700, img.width + 20), max(440, img.height + 40)), tuple(int(c * 255) for c in PBR_BG))
            canvas.paste(img, ((canvas.width - img.width) // 2, (canvas.height - img.height) // 2))
            C.caption(canvas, '%s at %g m (gun %d px, shown %dx)' % (name, metres, round(px), up), 15); tiles.append(canvas)
    C.grid_sheet(tiles, 4, title=title).save(path)


# ------------------------------------------------------------------------------------------------ base art (HandsWeapons)
BASE_PARTS = ['Body', 'Body', 'Body', 'Magazine', 'Bolt', 'StringRest', 'StringDrawn']
BASE_MATS = [  # tarred wood, green bronze, buff limbs/brass, dark cord (flat colours; the painted skin is the default look)
    dict(color=[.07, .06, .05, 1], metallic=0, roughness=.75), dict(color=[.26, .30, .20, 1], metallic=.6, roughness=.5),
    dict(color=[.42, .34, .22, 1], metallic=0, roughness=.65), dict(color=[.10, .09, .08, 1], metallic=0, roughness=.8)]
BASE_MAT_OF_PART = [0, 1, 2, 2, 1, 3, 3]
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
    for name, data in (('xbow.meshbin', bytes(blob)), ('xbow.json', manifest.encode())):
        path = os.path.join(C.HW, name); tmp = path + '.tmp'; open(tmp, 'wb').write(data); os.replace(tmp, path)
        meta = path + '.meta'
        if not os.path.exists(meta): open(meta, 'w', newline='').write(META_TEXT % uuid.uuid5(uuid.NAMESPACE_URL, 'ashfall-speed/handsweapons/' + name).hex)
        log('%s %d bytes' % (path, len(data)))
    back = C.read_meshbin('xbow')
    for (name, P, T), i in zip(back, range(len(M.SLOTS))):
        wp, _, wt = meshes[i]
        assert np.allclose(P * .001, wp, atol=1e-6) and np.array_equal(T, wt), name
    m = back[3][1]
    log('read back %d parts %s, %d triangles; bolt bounds centre %s mm' % (len(back), [b[0] for b in back], sum(len(b[2]) for b in back),
        ((m.min(0) + m.max(0)) / 2).round(3)))


# ------------------------------------------------------------------------------------------------ index row and install
def index_row():
    parts = [dict(index=i, part=p, offset=[0.0, 0.0, 0.0]) for i, p in enumerate(BASE_PARTS)]
    return dict(id=PROFILE, pack='SniperXbow', packColor=[0.25098039215686274, 0.20784313725490197, 0.2], arts=[dict(name='xbow', parts=parts)], turns=[], skins=[])


def add_index_row(log=print):
    """Appends the xbow profile (no skins yet) after the last profile, byte-exact for every other row, under the lock."""
    path = os.path.join(C.DEST, 'index.json')
    with open(C.INDEX_LOCK, 'w') as lk:
        fcntl.flock(lk, fcntl.LOCK_EX)
        text = open(path).read(); index = json.loads(text)
        if any(p['id'] == PROFILE for p in index['profiles']): log('xbow row already present'); return
        bdir = os.path.join(CAMPAIGN, 'backup'); os.makedirs(bdir, exist_ok=True)
        shutil.copy2(path, os.path.join(bdir, 'index.json.%s.bak' % time.strftime('%Y%m%d_%H%M')))
        end = text.rindex(']'); close = text.rindex('}', 0, end)
        indent = '  '
        row = json.dumps(index_row(), indent=1).replace('\n', '\n' + indent)
        text2 = text[:close + 1] + ',\n' + indent + row + text[close + 1:]
        new = json.loads(text2)
        assert new['profiles'][:-1] == index['profiles'] and new['profiles'][-1] == index_row() and {k: v for k, v in new.items() if k != 'profiles'} == {k: v for k, v in index.items() if k != 'profiles'}
        t = path + '.tmp'; open(t, 'w', newline='\n').write(text2); os.replace(t, path)
    log('index.json: xbow row added (%d -> %d bytes)' % (len(text), len(text2)))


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
        name = entry[k]; assert name == 'xbow-nightjar' + suf, name
        meta = open(os.path.join(C.DEST, name + '.meta')).read(); assert 'guid: %s' % C._guid(name) in meta, name
    slots = C.read_skinbin(os.path.join(C.DEST, entry['file']))
    assert set(slots) == {('xbow', i) for i in range(len(M.SLOTS))}, sorted(slots)
    for k, s in sorted(slots.items()):
        assert len(s['T']) and s['T'].max() < len(s['P']) and np.isfinite(s['P']).all() and s['UV'].min() >= 0 and s['UV'].max() <= 1, k
    for field, crc in zip(('albedo', 'surface'), entry['crc']):
        p = os.path.join(C.DEST, entry[field])
        with Image.open(p) as im: assert im.size == (2048, 2048), im.size
        assert C.texpack.crc32_file(p) == crc
    for key, size in (('astc', 2048), ('proxy', 64)):
        recs = C.texpack.read(os.path.join(C.DEST, entry[key])); assert len(recs) == 2 and all(r['width'] == size for r in recs) and [r['crc'] for r in recs] == entry['crc']
    m = slots[('xbow', 3)]['P'] * 1000; mc = (m.min(0) + m.max(0)) / 2
    log('readback OK: %s, %d slots (%s triangles), 2048 px PNGs with matching CRCs, ASTC + proxy records; installed bolt bounds centre %s' % (
        entry['file'], len(slots), sum(len(s['T']) for s in slots.values()), mc.round(3)))
    assert np.linalg.norm(mc - D.MAG_HOME) < .05
    return entry


def _shot(charts, sh, cam=None, eye=None, tgt=None, size=(1600, 1000), fov=30):
    kw = dict(mode='pbr', shader=sh, background=PBR_BG, supersample=2)
    C.prime(sh, charts)
    if cam is not None: return cam.render(charts, **kw)
    return C.persp(charts, eye, tgt, size=size, fov=fov, **kw)


def evidence(log=print):
    ch, sh = C.installed_skin(PROFILE, SKIN_ID); out = EVID; os.makedirs(out, exist_ok=True); t0 = time.time()
    rd = present(ch, 'ready')

    def save(img, name, cap):
        C.caption(img, cap); path = os.path.join(out, name); img.save(path); log(path); return img
    big = (3000, 1270)
    save(_shot(rd, sh, C.Ortho('right', FULL[0], FULL[1], big)), 'nightjar-right.png', 'XBOW NIGHTJAR, right side, cocked (installed skin, read back from WeaponSkins)')
    save(_shot(rd, sh, C.Ortho('left', FULL[0], FULL[1], big)), 'nightjar-left.png', 'NIGHTJAR, left side')
    save(_shot(rd, sh, C.Ortho('top', FULL[0], FULL[1], (3000, 1960))), 'nightjar-top.png', 'NIGHTJAR, top')
    save(_shot(rd, sh, eye=EYE_34, tgt=TGT_34, size=(2400, 1600), fov=34), 'nightjar-34.png', 'NIGHTJAR, three-quarter front right')
    save(_shot(rd, sh, eye=EYE_34RL, tgt=TGT_34, size=(2400, 1600), fov=34), 'nightjar-34-rear-left.png', 'NIGHTJAR, three-quarter rear left')
    save(_shot(rd, sh, eye=SHOOTER[0], tgt=SHOOTER[1], size=(2400, 1500), fov=50), 'nightjar-shooter.png', 'NIGHTJAR, the shooter\'s view')
    save(_shot(rd, sh, eye=SIGHT[0], tgt=SIGHT[1], size=(1800, 1400), fov=30), 'nightjar-sightpicture.png',
         'eye at the spyglass (the lens is tinted glass; in game the overlay crosshair aims)')
    save(_shot(rd, sh, C.Ortho('right', (0, 0, -200), 190, (2200, 1300))), 'nightjar-stock-right.png', 'close-up, stock right: emblem side')
    save(_shot(rd, sh, C.Ortho('left', (0, 0, -200), 190, (2200, 1300))), 'nightjar-stock-left.png', 'close-up, stock left: emblem side')
    for key, eye, tgt, fov in CLOSEUPS:
        save(_shot(rd, sh, eye=eye, tgt=tgt, size=(1800, 1240), fov=fov), 'nightjar-z-%s.png' % key, 'close-up: %s' % key)
    for view, nm in (('top', 'top'), ('right', 'right')):
        tiles = []
        for tag, phase, travel, off in STATES:
            img = _shot(present(ch, phase, travel, off), sh, C.Ortho(view, (0, 0, 220) if view == 'top' else (0, 60, 150), 420 if view == 'top' else 380,
                        (1300, 1000) if view == 'top' else (1300, 800)))
            C.caption(img, '%s, %s' % (tag, view)); tiles.append(img)
        p = os.path.join(out, 'nightjar-states-%s.png' % nm)
        C.grid_sheet(tiles, 3, title='NIGHTJAR string and bolt states (installed skin): %s' % nm).save(p); log(p)
    tiles = []
    for tag, phase, travel, off, eye, tgt in (('bolt offered behind and above the seat', 'needsmag', 0, True, (420, 380, -60), (0, 110, 230)),
                                              ('bolt placed on the rail (string at rest)', 'needsrack', 0, False, (300, 220, 120), (0, 45, 300)),
                                              ('slide back 75 mm: string drawn to the latch', 'needsrack', 75, False, (-320, 200, 80), (-20, 40, 200)),
                                              ('cocked and loaded', 'ready', 0, False, (300, 220, 120), (0, 45, 300))):
        img = _shot(present(ch, phase, travel, off), sh, eye=eye, tgt=tgt, size=(1300, 900), fov=34); C.caption(img, tag); tiles.append(img)
    loose = [c for c in ch if c.part == MAG]
    img = _shot(loose, sh, eye=(200, 120, 420), tgt=(0, 47, 290), size=(1300, 900), fov=40); C.caption(img, 'the loose bolt'); tiles.append(img)
    p = os.path.join(out, 'nightjar-reload-34.png'); C.grid_sheet(tiles, 2, title='NIGHTJAR reload, three-quarter').save(p); log(p)
    _distance_sheet(rd, sh, os.path.join(out, 'nightjar-distance.png'), 'NIGHTJAR at game distance (installed skin, Quest 3 pixels)')
    log(os.path.join(out, 'nightjar-distance.png'))
    check(M.build(), log)
    compare(rd, sh, log)
    log('evidence %.0fs' % (time.time() - t0))


def compare(ch, sh, log=print):
    rows = [('XBOW NIGHTJAR (new gun)', ch, sh, 'xbow')]
    for gun, skin, label in (('awp', 'strix', 'AWP STRIX (default skin)'), ('p90', 'spore', 'P90 SPORE (default skin; xbow\'s stand-in art)')):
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

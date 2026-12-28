"""DOUBLETAP (hyper2) driver: a new gun, so it writes the base art as well as the painted skin (copied from vec.py).

    cd ~/ashfall/speed/tools/speed-weapons
    PY=/home/you/miniconda3/envs/gunskins/bin/python
    $PY -m speedfine.hyper2 greybox OUT_DIR      # ortho views with datums and the MK18 stand-in ghost (world scale, glove aligned), 3/4s, reload states
    $PY -m speedfine.hyper2 stats                # triangles, bounds per slot, datum, feed axis and reach checks
    $PY -m speedfine.hyper2 look 2048 1 OUT_DIR  # look-dev bake (work/bake-2048-ss1) + views and close-ups
    $PY -m speedfine.hyper2 baseart              # hyper2.json / .meshbin / .meta into HandsWeapons (flat-colour base art)
    $PY -m speedfine.hyper2 index                # add the hyper2 profile row to WeaponSkins/index.json (once; backup first)
    $PY -m speedfine.hyper2 final                # 2048 px ss2 bake, back up index.json, install DOUBLETAP as hyper2's default
    $PY -m speedfine.hyper2 evidence             # renders of the INSTALLED skin, reload states, distance, compare sheets
"""
import copy, fcntl, json, os, shutil, struct, sys, time, uuid
import numpy as np
from PIL import Image
from . import common as C
from . import hyper2_datums as D
from . import hyper2_model as M
from .mk18 import ghost_edges
from .cx4 import _plane_cut
from .mp5 import feed_axis

PROFILE, SKIN_ID, SKIN_LABEL = 'hyper2', 'doubletap', 'DOUBLETAP'
CAMPAIGN = '/home/you/ashfall/campaign/speed/weapons/hyper2'
WORK = CAMPAIGN + '/work'
EVID = CAMPAIGN + '/evidence'
GREY = dict(shell=(.42, .12, .14), rec_in=(.12, .12, .13), hood_in=(.10, .10, .11), cavity=(.03, .03, .03), steel=(.20, .21, .22),
            chrome=(.74, .76, .78), barrel=(.18, .18, .20), muzzle=(.24, .24, .26), soot=(.06, .06, .06), stick=(.72, .58, .40),
            grip=(.09, .09, .10), gaffer=(.38, .38, .37), hoopwood=(.50, .34, .20), hoopcut=(.62, .46, .30), felt=(.30, .28, .26), mfelt=(.35, .08, .09), wing=(.62, .63, .65),
            film=(.86, .84, .78), boltsteel=(.45, .45, .47), keysteel=(.40, .40, .42), key=(.62, .64, .66),
            src=(.55, .55, .58), src_mag=(.75, .55, .35))
BG = (.36, .38, .42)
PBR_BG = (.30, .32, .36)
FULL = ((0, 0, 128), 440)
TGT_34 = (0, 0, 130)
EYE_34 = (950, 420, 800)
EYE_34RL = (-950, 450, -450)
SHOOTER = ((-90, 240, -420), (0, 100, 150))
SIGHT = ((0, D.SIGHT_Y + .5, -260), (0, D.SIGHT_Y, D.WINDOW_CENTER[2]))
WORLD_SCALE = dict(hyper2=1.0, mk18=.92, akm=.945)
WRAP, METAL, SOFT, MAG, BOLT = M.SLOTS
SRC = 'mk18'
SRC_SCALE = .92
SRC_GLOVE = np.array([0.0, -57.0, -25.0]) + np.array([0.0, -12.7, -12.7]) / .92   # mk18 grip fit offset (R23WeaponPoseMath)
GUN_LEN = 840.0


def pts(ch, parts=None):
    return np.vstack([c.P for c in ch if parts is None or c.part in parts]) * 1000


def named(ch, *prefixes):
    return [c for c in ch if c.name.startswith(prefixes)]


# ------------------------------------------------------------------------------------------------ geometry checks
def offer_seat(ch):
    """R24MagazineClearance.Offer replayed in model mm: the offered magazine's centre below the seat."""
    seat = np.asarray(D.MAG_HOME, float); edge = -np.inf
    for slot in (WRAP, METAL, SOFT):
        P = pts(ch, {slot}); lo, hi = P.min(0), P.max(0); c = (lo + hi) / 2; e = (hi - lo) / 2
        edge = max(edge, (seat[1] - c[1]) + e[1])
    m = pts(ch, {MAG}); near = -(m.max(0) - m.min(0))[1] / 2
    travel = D.INSERT[1] - D.OFFER[1]
    dist = max(120.0, max(travel, edge - near + 35.0))
    return seat - np.array([0, dist, 0]), dict(edge=edge, near=near, distance=dist)


def check(ch, log=print):
    tris = sum(len(c.T) for c in ch); log('triangles %d (cap 40,000)' % tris); assert tris <= 40000
    for s in M.SLOTS:
        P = pts(ch, {s}); log('%s  %6d tris  x %6.1f..%5.1f  y %6.1f..%5.1f  z %6.1f..%6.1f' % (s, sum(len(c.T) for c in ch if c.part == s), *np.ravel(np.c_[P.min(0), P.max(0)])))
    m = pts(ch, {MAG}); centre = (m.min(0) + m.max(0)) / 2
    axis = feed_axis([c for c in ch if c.part == MAG])
    log('magazine bounds centre %s (seat %s) off %.3f mm; height %.1f mm; feed axis (DownwardAxis replayed) %s' % (
        centre.round(2), D.MAG_HOME, np.linalg.norm(centre - D.MAG_HOME), np.ptp(m[:, 1]), np.round(axis, 4)))
    assert np.linalg.norm(centre - D.MAG_HOME) < .05 and abs(axis[0]) < 1e-3 and abs(axis[2]) < 1e-3
    body = pts(ch, {WRAP, METAL, SOFT}); box = pts(named(ch, 'mag.'))   # the box that rises into the well (the base stays below the lip)
    lo, hi = box.min(0), box.max(0)
    sel = body[(np.abs(body[:, 0]) < hi[0] - .2) & (body[:, 2] > lo[2] + .2) & (body[:, 2] < hi[2] - .2) & (body[:, 1] < hi[1] - .2)]
    log('body points inside the magazine\'s straight-up path: %d (box x %.1f..%.1f z %.1f..%.1f, top %.1f; well x +-%.1f z %s)' % (
        len(sel), lo[0], hi[0], lo[2], hi[2], hi[1], M.WELL['hw'][0], M.WELL['z'])); assert not len(sel)
    offer, info = offer_seat(ch)
    log('offered magazine centre %s (body edge %.1f, magazine half height %.1f, drop %.1f mm); logical offer %s' % (
        offer.round(1), info['edge'], -info['near'], info['distance'], D.OFFER))
    assert abs(offer[1] - D.OFFER[1]) < .5, ('set D.OFFER_DROP to', info['distance'])
    for hand in (0, 1):
        approach = np.array([(2 * hand - 1) * 40.0, -12.0, -4.0])
        at_offer = np.asarray(D.OFFER) + approach; at_seat = np.asarray(D.INSERT) + approach
        ok = D.reach_ok(at_offer, D.OFFER, D.OFFER_REACH) and D.reach_ok(at_seat, D.INSERT, D.INSERT_REACH + D.SEAT_ALLOWANCE) and at_seat[1] - at_offer[1] >= D.INSERT_RISE
        racks = [D.reach_ok(np.asarray(D.CHARGING) + approach * .5 - (0, 0, t), np.asarray(D.CHARGING) - (0, 0, t), D.CHARGE_REACH) for t in (0, D.CYCLE, D.MAX_TRAVEL)]
        log('%s hand: offer grab + insert %s; rack grab at rest / 75 / 90 mm %s' % (('left', 'right')[hand], ok, racks)); assert ok and all(racks)
    bow = pts(named(ch, 'key.bow')); wing = bow[bow[:, 0] < D.CHARGING[0] + 4.6]; kc = (wing.min(0) + wing.max(0)) / 2
    log('drum-key bow wing centre %s (Charging %s) off %.2f mm; key reaches x %.1f' % (kc.round(2), D.CHARGING, np.linalg.norm(kc - D.CHARGING), bow[:, 0].min()))
    assert np.linalg.norm(kc - D.CHARGING) < 1.5
    stem = pts(named(ch, 'stem')); bolt = pts(named(ch, 'bolt'))
    sz = (stem[:, 2].min(), stem[:, 2].max())
    log('stem z %.1f..%.1f at rest, %.1f..%.1f at 90 mm, slot z %s; carrier z %.1f..%.1f -> %.1f..%.1f at 90 mm (receiver rear %.1f)' % (
        *sz, sz[0] - 90, sz[1] - 90, M.CSLOT['z'], bolt[:, 2].min(), bolt[:, 2].max(), bolt[:, 2].min() - 90, bolt[:, 2].max() - 90, M.REC_Z[0]))
    assert sz[0] - 90 > M.CSLOT['z'][0] and sz[1] < M.CSLOT['z'][1] and bolt[:, 2].min() - 90 > M.REC_Z[0] + 4
    key = pts(named(ch, 'key.'))
    log('key inner face x %.1f vs receiver left face x -28 (lugs stand to -34 at z<0)' % key[:, 0].max()); assert key[:, 0].max() < -28 - 5
    gr = named(ch, 'grip.')
    q = _plane_cut(gr, 1, D.GLOVE[1]); q = q[np.abs(q[:, 0]) < 1.5]
    log('backstrap at the glove height y %.1f: z %.1f (glove contact z %.1f)' % (D.GLOVE[1], q[:, 2].min(), D.GLOVE[2]))
    hg = named(ch, 'hg.f', 'hg.r')
    q = _plane_cut(hg, 2, D.SUPPORT[2]); q2 = q[np.abs(q[:, 0]) < 2]
    log('handguard at the support z %.1f: y %.1f..%.1f x %.1f..%.1f (support y %.1f -> belly %.1f mm above the fist anchor; MK18 BONEYARD ~35, amr50 27)' % (
        D.SUPPORT[2], q2[:, 1].min(), q2[:, 1].max(), q[:, 0].min(), q[:, 0].max(), D.SUPPORT[1], q2[:, 1].min() - D.SUPPORT[1]))
    bz = pts(hg)
    log('handguard z %.1f..%.1f (support %.1f); magazine front z %.1f -> palm room %.1f mm' % (bz[:, 2].min(), bz[:, 2].max(), D.SUPPORT[2],
        m[:, 2].max(), bz[:, 2].min() - m[:, 2].max()))
    assert bz[:, 2].min() < D.SUPPORT[2] - 30 and bz[:, 2].max() > D.SUPPORT[2] + 30
    trig = pts(named(ch, 'trigger'))
    log('trigger z %.1f..%.1f y %.1f..%.1f' % (trig[:, 2].min(), trig[:, 2].max(), trig[:, 1].min(), trig[:, 1].max()))
    allP = pts(ch); metal = pts(named(ch, 'muzzle', 'bore'))
    front = metal[:, 2].max()
    near = allP[(allP[:, 2] > D.MUZZLE[2] + .5) & (np.hypot(allP[:, 0], allP[:, 1] - D.BORE_Y) < 30)]
    log('muzzle face z %.2f (datum %.1f); points ahead of the muzzle near the bore: %d; overall x %.1f..%.1f y %.1f..%.1f z %.1f..%.1f (length %.0f mm)' % (
        front, D.MUZZLE[2], len(near), *np.ravel(np.c_[allP.min(0), allP.max(0)]), np.ptp(allP[:, 2])))
    assert abs(front - D.MUZZLE[2]) < .05 and not len(near)
    # the red dot: nothing inside the hood's clear opening in front of / behind the glass; the window's edges hide in the hood walls
    wc = np.asarray(D.WINDOW_CENTER); hw, hh = D.WINDOW_SIZE[0] / 2, D.WINDOW_SIZE[1] / 2
    blk = allP[(allP[:, 2] > -260) & (allP[:, 2] < 700) & (np.abs(allP[:, 0]) < 14) & (np.abs(allP[:, 1] - D.SIGHT_Y) < 14) &
               ~((allP[:, 2] > M.HOOD_Z[0] - 4) & (allP[:, 2] < M.HOOD_Z[1] + 4) & (np.maximum(np.abs(allP[:, 0]), np.abs(allP[:, 1] - D.SIGHT_Y)) > 17.5))]
    log('points within 14 mm of the sight line y %.1f (eye z -260 to 700, hood walls excepted): %d' % (D.SIGHT_Y, len(blk))); assert not len(blk)
    def rsq(px, py, half, rad):     # signed distance to a rounded square (half size, corner radius): < 0 inside
        qx, qy = abs(px) - half + rad, abs(py) - half + rad
        return np.hypot(max(qx, 0), max(qy, 0)) + min(max(qx, qy), 0) - rad
    edge_pts = [(hw, 0), (0, hh), (hw, hh)]
    inner = [rsq(x, y, M.HOOD_HALF - M.HOOD_WALL, M.HOOD_R - M.HOOD_WALL) for x, y in edge_pts]
    outer = [rsq(x, y, M.HOOD_HALF, M.HOOD_R) for x, y in edge_pts]
    log('glass quad %.0f x %.0f mm at z %.1f: its edge mid / corner points sit %s mm outside the hood\'s clear opening and %s mm inside its outer skin' % (
        2 * hw, 2 * hh, wc[2], np.round(inner, 2), np.round(-np.array(outer), 2)))
    assert min(inner) > 0 and max(outer) < 0 and M.HOOD_Z[0] < wc[2] < M.HOOD_Z[1]


# ------------------------------------------------------------------------------------------------ renders
def stand_in():
    """The MK18 source art at world scale, translated so its glove contact lands on hyper2's (where the hand is)."""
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
    ch = M.build(); src = stand_in()
    print('charts %d, triangles %d' % (len(ch), sum(len(c.T) for c in ch)))
    for name in ('right', 'left', 'top', 'bottom'):
        img, _ = render_view(ch, src, name, FULL[0], FULL[1], (2600, 1200) if name in ('right', 'left') else (2600, 600))
        C.caption(img, 'DOUBLETAP greybox, %s (cyan: the MK18 stand-in at world scale, glove aligned; marks: gameplay datums)' % name); img.save(os.path.join(out, 'gb-%s.png' % name))
    for name in ('front', 'rear'):
        img, _ = render_view(ch, src, name, (0, 0, 0), 170, (900, 1100)); C.caption(img, 'greybox, %s' % name); img.save(os.path.join(out, 'gb-%s.png' % name))
    for name, tgt, half, tag in (('right', (0, 50, 80), 170, 'rec-r'), ('left', (0, 50, 80), 170, 'rec-l'), ('right', (0, 20, -220), 130, 'stock-r'),
                                 ('right', (0, -40, 40), 110, 'grip-r'), ('right', (0, 50, 330), 130, 'fore-r'), ('right', (0, 50, 500), 70, 'muzzle-r'),
                                 ('right', (0, 120, 94), 60, 'sight-r'), ('front', (0, 128, 0), 40, 'sight-f')):
        img, _ = render_view(ch, src, name, tgt, half, (1600, 1100), datums=False, ghost=False)
        C.caption(img, 'greybox close-up, %s' % tag); img.save(os.path.join(out, 'gb-zoom-%s.png' % tag))
    for tag, eye, tgt in (('34-fr', EYE_34, TGT_34), ('34-rl', EYE_34RL, TGT_34), ('34-mag', (320, -260, 380), (0, -60, 120)), ('34-muzzle', (260, 160, 760), (0, 50, 470)),
                          ('34-key', (-340, 200, 380), (-45, 70, 160)), ('34-stock', (-380, 120, -460), (0, 20, -230)), ('34-sight', (180, 250, 300), (0, 125, 94))):
        q = C.persp(ch, eye, tgt, size=(1800, 1200), fov=34 if tag in ('34-fr', '34-rl') else 30, mode='material', colors=GREY, background=BG)
        C.caption(q, 'greybox, three-quarter %s' % tag); q.save(os.path.join(out, 'gb-%s.png' % tag))
    q = C.persp(ch, SHOOTER[0], SHOOTER[1], size=(1800, 1200), fov=50, mode='material', colors=GREY, background=BG)
    C.caption(q, 'greybox, shooter\'s eye'); q.save(os.path.join(out, 'gb-shooter.png'))
    q = C.persp(ch, SIGHT[0], SIGHT[1], size=(1400, 1100), fov=24, mode='material', colors=GREY, background=BG)
    C.caption(q, 'greybox, sight picture'); q.save(os.path.join(out, 'gb-sight.png'))
    states = []
    off, body = offered(ch)
    for tag, chs in (('bolt back 75 mm (cycles)', C.moved(ch, {BOLT}, dz=-D.CYCLE)), ('bolt back 90 mm (full)', C.moved(ch, {BOLT}, dz=-D.MAX_TRAVEL)),
                     ('magazine out', body), ('magazine offered (game position)', off)):
        for name in ('right', 'left'):
            img, _ = render_view(chs, src, name, (0, -60, 130), 460, (1300, 900), datums=False, ghost=False)
            C.caption(img, '%s, %s' % (tag, name)); states.append(img)
    C.grid_sheet(states, 2, title='DOUBLETAP greybox reload states').save(os.path.join(out, 'gb-reload-states.png'))
    check(ch)
    print('wrote', out, '%.1fs' % (time.time() - t0))


def stats():
    ch = M.build(); groups = {}
    for c in ch: k = c.name.split('.')[0].split('~')[0]; groups[k] = groups.get(k, 0) + len(c.T)
    print('triangles by prefix:', sorted(groups.items(), key=lambda kv: -kv[1])[:20])
    check(ch)


def do_bake(size=1024, ss=1, log=print):
    from . import hyper2_paint as PT
    ch = M.build(); t0 = time.time()
    scale, used = C.atlas.pack(ch, size)
    d = os.path.join(WORK, 'bake-%d-ss%d' % (size, ss)); os.makedirs(d, exist_ok=True)
    res = C.bake.bake(ch, PT.paint, size=size, ss=ss, cache_dir=os.path.join(WORK, 'cache'), ao_groups=PT.AO_GROUPS, log=log)
    C.bake.save(res, os.path.join(d, 'albedo.png'), os.path.join(d, 'surface.png'))
    for c in ch: c.metallic = PT.metallic(c)
    log('baked %d px ss%d: %.2f px/mm (world %.2f), atlas fill %.2f, coverage %.2f, %.0fs -> %s' % (size, ss, scale / 1000, scale / 1000 / D.SCALE, used,
        res['coverage'], time.time() - t0, d))
    return ch, d


CLOSEUPS = [('rec-r', (330, 90, 160), (28, 60, 80), 34), ('rec-l', (-330, 90, 160), (-28, 60, 80), 34),
            ('fore-r', (300, 40, 420), (28, 50, 320), 32), ('fore-l', (-300, 40, 420), (-28, 50, 320), 32),
            ('mag-r', (260, -120, 260), (14, -60, 120), 32), ('mag-l', (-260, -120, 260), (-14, -60, 120), 32),
            ('muzzle', (200, 120, 640), (0, 50, 500), 26), ('grip', (240, -70, 120), (0, -55, -10), 30), ('key', (-220, 130, 290), (-50, 72, 165), 26),
            ('stock-l', (-330, 60, -120), (-10, 20, -220), 34), ('stock-r', (330, 60, -120), (10, 20, -220), 34), ('butt', (-200, 60, -520), (0, 20, -265), 30),
            ('top', (-90, 330, -40), (0, 100, 150), 34), ('sight', (160, 220, 10), (0, 125, 94), 26), ('hood-front', (90, 170, 300), (0, 128, 124), 24)]


def pbr_views(ch, d, out, tag):
    os.makedirs(out, exist_ok=True); sh = C.pbr_shader(os.path.join(d, 'albedo.png'), os.path.join(d, 'surface.png'))
    kw = dict(mode='pbr', shader=sh, background=PBR_BG, supersample=2)
    for name, tgt, half, size in (('right', FULL[0], FULL[1], (2600, 1200)), ('left', FULL[0], FULL[1], (2600, 1200)), ('top', FULL[0], FULL[1], (2600, 600)),
                                  ('right', (0, 40, 80), 220, (1600, 1100)), ('left', (0, 40, 80), 220, (1600, 1100))):
        C.Ortho(name, tgt, half, size).render(ch, **kw).save(os.path.join(out, '%s-%s-%d.png' % (tag, name, half)))
    C.persp(ch, EYE_34, TGT_34, size=(2200, 1500), fov=34, **kw).save(os.path.join(out, '%s-34.png' % tag))
    C.persp(ch, SHOOTER[0], SHOOTER[1], size=(2000, 1300), fov=50, **kw).save(os.path.join(out, '%s-shooter.png' % tag))
    for key, eye, tgt, fov in CLOSEUPS:
        C.persp(ch, eye, tgt, size=(1800, 1240), fov=fov, **kw).save(os.path.join(out, '%s-z-%s.png' % (tag, key)))
    _distance_sheet(ch, sh, os.path.join(out, '%s-distance.png' % tag), 'DOUBLETAP at game distance (look bake)')


def _distance_sheet(ch, sh, path, title):
    """Side and three-quarter views resampled to the pixels a Quest 3 gives the 1.42 m gun (about 25 px/degree) at 1.5, 3, 6 and 10 m."""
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
BASE_PARTS = ['Body', 'Body', 'Body', 'Magazine', 'Bolt']
BASE_MATS = [  # oxblood shell lacquer, chrome-grey metal, black soft goods (flat colours; the painted skin is the default look)
    dict(color=[.26, .05, .06, 1], metallic=0, roughness=.45), dict(color=[.45, .46, .48, 1], metallic=.7, roughness=.35),
    dict(color=[.06, .055, .05, 1], metallic=0, roughness=.6)]
BASE_MAT_OF_PART = [0, 1, 2, 1, 1]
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
    for name, data in (('hyper2.meshbin', bytes(blob)), ('hyper2.json', manifest.encode())):
        path = os.path.join(C.HW, name); tmp = path + '.tmp'; open(tmp, 'wb').write(data); os.replace(tmp, path)
        meta = path + '.meta'
        if not os.path.exists(meta): open(meta, 'w', newline='').write(META_TEXT % uuid.uuid5(uuid.NAMESPACE_URL, 'ashfall-speed/handsweapons/' + name).hex)
        log('%s %d bytes' % (path, len(data)))
    back = C.read_meshbin('hyper2')
    for (name, P, T), i in zip(back, range(len(M.SLOTS))):
        wp, _, wt = meshes[i]
        assert np.allclose(P * .001, wp, atol=1e-6) and np.array_equal(T, wt), name
    m = back[3][1]
    log('read back %d parts %s, %d triangles; magazine bounds centre %s mm' % (len(back), [b[0] for b in back], sum(len(b[2]) for b in back),
        ((m.min(0) + m.max(0)) / 2).round(3)))


# ------------------------------------------------------------------------------------------------ index row and install
def index_row():
    parts = [dict(index=i, part=p, offset=[0.0, 0.0, 0.0]) for i, p in enumerate(BASE_PARTS)]
    return dict(id=PROFILE, pack='AssaultHyper2', packColor=[0.25098039215686274, 0.20784313725490197, 0.2], arts=[dict(name='hyper2', parts=parts)], turns=[], skins=[])


def add_index_row(log=print):
    """Appends the hyper2 profile (no skins yet) after the last profile, byte-exact for every other row, under the lock."""
    path = os.path.join(C.DEST, 'index.json')
    with open(C.INDEX_LOCK, 'w') as lk:
        fcntl.flock(lk, fcntl.LOCK_EX)
        text = open(path).read(); index = json.loads(text)
        if any(p['id'] == PROFILE for p in index['profiles']): log('hyper2 row already present'); return
        bdir = os.path.join(CAMPAIGN, 'backup'); os.makedirs(bdir, exist_ok=True)
        shutil.copy2(path, os.path.join(bdir, 'index.json.%s.bak' % time.strftime('%Y%m%d_%H%M')))
        end = text.rindex(']'); close = text.rindex('}', 0, end)
        indent = '  '
        row = json.dumps(index_row(), indent=1).replace('\n', '\n' + indent)
        text2 = text[:close + 1] + ',\n' + indent + row + text[close + 1:]
        new = json.loads(text2)
        assert new['profiles'][:-1] == index['profiles'] and new['profiles'][-1] == index_row() and {k: v for k, v in new.items() if k != 'profiles'} == {k: v for k, v in index.items() if k != 'profiles'}
        t = path + '.tmp'; open(t, 'w', newline='\n').write(text2); os.replace(t, path)
    log('index.json: hyper2 row added (%d -> %d bytes)' % (len(text), len(text2)))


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
        name = entry[k]; assert name == 'hyper2-doubletap' + suf, name
        meta = open(os.path.join(C.DEST, name + '.meta')).read(); assert 'guid: %s' % C._guid(name) in meta, name
    slots = C.read_skinbin(os.path.join(C.DEST, entry['file']))
    assert set(slots) == {('hyper2', i) for i in range(5)}, sorted(slots)
    for k, s in sorted(slots.items()):
        assert len(s['T']) and s['T'].max() < len(s['P']) and np.isfinite(s['P']).all() and s['UV'].min() >= 0 and s['UV'].max() <= 1, k
    for field, crc in zip(('albedo', 'surface'), entry['crc']):
        p = os.path.join(C.DEST, entry[field])
        with Image.open(p) as im: assert im.size == (2048, 2048), im.size
        assert C.texpack.crc32_file(p) == crc
    for key, size in (('astc', 2048), ('proxy', 64)):
        recs = C.texpack.read(os.path.join(C.DEST, entry[key])); assert len(recs) == 2 and all(r['width'] == size for r in recs) and [r['crc'] for r in recs] == entry['crc']
    m = slots[('hyper2', 3)]['P'] * 1000; mc = (m.min(0) + m.max(0)) / 2
    log('readback OK: %s, %d slots (%s triangles), 2048 px PNGs with matching CRCs, ASTC + proxy records; installed magazine bounds centre %s' % (
        entry['file'], len(slots), sum(len(s['T']) for s in slots.values()), mc.round(3)))
    assert np.linalg.norm(mc - D.MAG_HOME) < .05
    return entry


GLASS_TINT = np.array([.40, .58, .70]); GLASS_ALPHA = .17; SHEEN = np.array([.85, .92, 1.0]); DOT = np.array([1.0, .19, .045])


def glass_shade(u, v, vx, vy, cos_view):
    """R27ReflexGlass.shader's fragment, in numpy: u, v in [0, 1] over the quad, (vx, vy) the view ray's object-space x/y,
    cos_view = |cos| of the angle between the ray and the glass normal. Returns (rgb, alpha)."""
    fres = (1 - cos_view) ** 4
    s = (u + .55 * v) + .35 * vx - .25 * vy
    band = np.exp(-((s - .62) / .09) ** 2) * .22 + np.exp(-((s - .86) / .025) ** 2) * .14
    a = np.clip(GLASS_ALPHA + .35 * fres + band, 0, .6)
    w = np.clip((band + .35 * fres) / np.maximum(a, 1e-6), 0, 1)
    rgb = GLASS_TINT * (1 - w)[..., None] + SHEEN * w[..., None]
    return rgb, a


def glass_overlay(img, eye_mm, tgt_mm, fov):
    """Composites the red-dot glass and dot onto a persp() render: per pixel, the eye ray through the window plane
    (WINDOW_CENTER, facing +z) inside the hood's clear opening, shaded with glass_shade; the dot where the eye ray to the
    bore's 180 m target crosses the plane (R23ReflexReticle: within .7 mm)."""
    a = np.asarray(img).astype(np.float32) / 255; H, W = a.shape[:2]
    eye = np.asarray(eye_mm, float); f = np.asarray(tgt_mm, float) - eye; f /= np.linalg.norm(f)
    r = np.cross((0, 1.0, 0), f); r /= np.linalg.norm(r); up = np.cross(f, r); t = 1 / np.tan(np.radians(fov) / 2)
    xs = ((np.arange(W) + .5) / W * 2 - 1) * (W / H) / t; ys = (1 - (np.arange(H) + .5) / H * 2) / t
    X, Y = np.meshgrid(xs, ys); d = X[..., None] * r + Y[..., None] * up + f; d /= np.linalg.norm(d, axis=-1, keepdims=True)
    wc = np.asarray(D.WINDOW_CENTER, float); hw, hh = D.WINDOW_SIZE[0] / 2, D.WINDOW_SIZE[1] / 2
    k = (wc[2] - eye[2]) / d[..., 2]; hit = eye + d * k[..., None]
    k0 = (M.HOOD_Z[0] - eye[2]) / d[..., 2]; rear = eye + d * k0[..., None]
    lip = M.HOOD_HALF - M.HOOD_WALL - .6
    inside = (k > 0) & (np.abs(hit[..., 0] - wc[0]) < lip) & (np.abs(hit[..., 1] - wc[1]) < lip) & (np.abs(rear[..., 0]) < lip) & (np.abs(rear[..., 1] - wc[1]) < lip)
    u = (hit[..., 0] - wc[0] + hw) / (2 * hw); v = (hit[..., 1] - wc[1] + hh) / (2 * hh)
    rgb, al = glass_shade(u, v, d[..., 0], d[..., 1], np.abs(d[..., 2]))
    al = al * inside
    a = a * (1 - al[..., None]) + rgb * al[..., None]
    target = np.array([0, D.BORE_Y, D.MUZZLE[2]]) + np.array([0, 0, 180000.0]); ray = target - eye
    pdot = eye + ray * (wc[2] - eye[2]) / ray[2]
    dot = inside & (np.hypot(hit[..., 0] - pdot[0], hit[..., 1] - pdot[1]) < .7)
    a[dot] = DOT
    img.paste(Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)))
    return img


def _shot(charts, sh, cam=None, eye=None, tgt=None, size=(1600, 1000), fov=30):
    kw = dict(mode='pbr', shader=sh, background=PBR_BG, supersample=2)
    C.prime(sh, charts)
    if cam is not None: return cam.render(charts, **kw)
    return C.persp(charts, eye, tgt, size=size, fov=fov, **kw)


def evidence(log=print):
    ch, sh = C.installed_skin(PROFILE, SKIN_ID); out = EVID; os.makedirs(out, exist_ok=True); t0 = time.time()

    def save(img, name, cap):
        C.caption(img, cap); path = os.path.join(out, name); img.save(path); log(path); return img
    big = (3000, 1380)
    save(_shot(ch, sh, C.Ortho('right', FULL[0], FULL[1], big)), 'doubletap-right.png', 'HYPER2 DOUBLETAP, right side (installed skin, read back from WeaponSkins)')
    save(_shot(ch, sh, C.Ortho('left', FULL[0], FULL[1], big)), 'doubletap-left.png', 'DOUBLETAP, left side')
    save(_shot(ch, sh, C.Ortho('top', FULL[0], FULL[1], (3000, 700))), 'doubletap-top.png', 'DOUBLETAP, top')
    save(_shot(ch, sh, eye=EYE_34, tgt=TGT_34, size=(2400, 1600), fov=34), 'doubletap-34.png', 'DOUBLETAP, three-quarter front right')
    save(_shot(ch, sh, eye=EYE_34RL, tgt=TGT_34, size=(2400, 1600), fov=34), 'doubletap-34-rear-left.png', 'DOUBLETAP, three-quarter rear left')
    save(_shot(ch, sh, eye=SHOOTER[0], tgt=SHOOTER[1], size=(2400, 1500), fov=50), 'doubletap-shooter.png', 'DOUBLETAP, the shooter\'s view (behind and above, left)')
    img = _shot(ch, sh, eye=SIGHT[0], tgt=SIGHT[1], size=(1800, 1400), fov=22); glass_overlay(img, SIGHT[0], SIGHT[1], fov=22)
    save(img, 'doubletap-sightpicture.png', 'sight picture through the snare-drum red dot (glass and dot composited with the in-game shader math)')
    save(_shot(ch, sh, C.Ortho('right', (0, 50, 90), 170, (2200, 1300))), 'doubletap-receiver-right.png', 'close-up, receiver right: sparkle wrap, lugs, hoops, port')
    save(_shot(ch, sh, C.Ortho('left', (0, 50, 90), 170, (2200, 1300))), 'doubletap-receiver-left.png', 'close-up, receiver left: sparkle wrap, lugs, drum key')
    save(_shot(ch, sh, C.Ortho('right', (0, 50, 330), 130, (2200, 1300))), 'doubletap-handguard-right.png', 'close-up, handguard right: drum shell, hoops, rods, drumstick')
    save(_shot(ch, sh, C.Ortho('right', (0, -60, 120), 110, (1600, 1600))), 'doubletap-mag-right.png', 'close-up, magazine right: drum-head film, double-kick emblem')
    for key, eye, tgt, fov in CLOSEUPS:
        save(_shot(ch, sh, eye=eye, tgt=tgt, size=(1800, 1240), fov=fov), 'doubletap-z-%s.png' % key, 'close-up: %s' % key)
    tiles = []
    off, body = offered(ch)
    for tag, cs in (('at rest (bolt forward)', ch), ('bolt back 75 mm: the action cycles', C.moved(ch, {BOLT}, dz=-D.CYCLE)),
                    ('bolt back 90 mm (full travel)', C.moved(ch, {BOLT}, dz=-D.MAX_TRAVEL)), ('magazine out (ejected)', body)):
        for view_name in ('right', 'left'):
            img = _shot(cs, sh, C.Ortho(view_name, (0, -10, 130), 440, (1300, 900))); C.caption(img, '%s, %s' % (tag, view_name)); tiles.append(img)
    img = _shot(off, sh, C.Ortho('right', (0, -90, 130), 460, (1300, 900))); C.caption(img, 'magazine offered where the game puts it (straight below the seat)'); tiles.append(img)
    mid = [c for c in body] + C.moved([c for c in ch if c.part == MAG], {MAG}, dy=-50.0)
    img = _shot(mid, sh, eye=(320, -260, 380), tgt=(0, -60, 120), size=(1300, 900), fov=34); C.caption(img, 'magazine insert: pushed straight up into the well'); tiles.append(img)
    img = _shot(C.moved(ch, {BOLT}, dz=-D.MAX_TRAVEL), sh, eye=(-300, 160, 260), tgt=(-40, 70, 110), size=(1300, 900), fov=30)
    C.caption(img, 'bolt back 90 mm: drum key at the rear of its slot, left'); tiles.append(img)
    loose = [c for c in ch if c.part == MAG]
    img = _shot(loose, sh, eye=(300, 40, 380), tgt=(0, -61, 120), size=(1300, 900), fov=34); C.caption(img, 'the loose magazine'); tiles.append(img)
    C.grid_sheet(tiles, 2, title='DOUBLETAP bolt and magazine states (installed skin)').save(os.path.join(out, 'doubletap-reload-states.png'))
    log(os.path.join(out, 'doubletap-reload-states.png'))
    _distance_sheet(ch, sh, os.path.join(out, 'doubletap-distance.png'), 'DOUBLETAP at game distance (installed skin, Quest 3 pixels)')
    log(os.path.join(out, 'doubletap-distance.png'))
    check(M.build(), log)
    compare(ch, sh, log)
    log('evidence %.0fs' % (time.time() - t0))


def compare(ch, sh, log=print):
    rows = [('HYPER2 DOUBLETAP (new gun)', ch, sh, 'hyper2')]
    for gun, skin, label in (('mk18', 'boneyard', 'MK18 BONEYARD (default skin; hyper2\'s stand-in art)'), ('akm', 'vigil', 'AKM VIGIL (default skin)')):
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

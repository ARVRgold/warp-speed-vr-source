"""WRECKER (amr50) driver: a new gun, so it writes the base art as well as the painted skin (copied from vec.py).

    cd ~/ashfall/speed/tools/speed-weapons
    PY=/home/you/miniconda3/envs/gunskins/bin/python
    $PY -m speedfine.amr50 greybox OUT_DIR      # ortho views with datums and the FAL stand-in ghost (world scale, glove aligned), 3/4s, reload states
    $PY -m speedfine.amr50 stats                # triangles, bounds per slot, datum, feed axis and reach checks
    $PY -m speedfine.amr50 look 2048 1 OUT_DIR  # look-dev bake (work/bake-2048-ss1) + views and close-ups
    $PY -m speedfine.amr50 baseart              # amr50.json / .meshbin / .meta into HandsWeapons (flat-colour base art)
    $PY -m speedfine.amr50 index                # add the amr50 profile row to WeaponSkins/index.json (once; backup first)
    $PY -m speedfine.amr50 final                # 2048 px ss2 bake, back up index.json, install WRECKER as amr50's default
    $PY -m speedfine.amr50 evidence             # renders of the INSTALLED skin, reload states, distance, compare sheets
"""
import copy, fcntl, json, os, shutil, struct, sys, time, uuid
import numpy as np
from PIL import Image
from . import common as C
from . import amr50_datums as D
from . import amr50_model as M
from .mk18 import ghost_edges
from .cx4 import _plane_cut
from .mp5 import feed_axis

PROFILE, SKIN_ID, SKIN_LABEL = 'amr50', 'wrecker', 'WRECKER'
CAMPAIGN = '/home/you/ashfall/campaign/speed/weapons/amr50'
WORK = CAMPAIGN + '/work'
EVID = CAMPAIGN + '/evidence'
GREY = dict(body=(.55, .30, .25), rec_in=(.12, .12, .13), cavity=(.03, .03, .03), steel=(.30, .31, .33), weld=(.42, .40, .36),
            barrel=(.20, .20, .22), chrome=(.70, .72, .74), brake=(.26, .27, .30), soot=(.06, .06, .06), tip=(.36, .32, .40),
            rubber=(.10, .10, .11), forged=(.24, .22, .20), tyre=(.08, .08, .08), rosette=(.75, .45, .55), ribbon=(.70, .55, .60),
            magbox=(.50, .50, .52), magsteel=(.40, .40, .42), boltsteel=(.50, .50, .52), shift=(.40, .40, .42), knob=(.12, .12, .12),
            src=(.55, .55, .58), src_mag=(.75, .55, .35))
BG = (.36, .38, .42)
PBR_BG = (.30, .32, .36)
FULL = ((0, -10, 351), 730)
TGT_34 = (0, -10, 330)
EYE_34 = (1500, 640, 1250)
EYE_34RL = (-1500, 700, -700)
SHOOTER = ((-120, 260, -560), (0, 80, 200))
SIGHT = ((0, D.SIGHT_Y + 1.0, -300), (0, D.SIGHT_Y, D.FRONT_SIGHT[2]))
WORLD_SCALE = dict(amr50=1.0, fal=1.037875, awp=1.0)
PAINT, STEEL, SOFT, MAG, BOLT = M.SLOTS
SRC = 'fal'
SRC_SCALE = 1.037875
SRC_GLOVE = np.array([0.0, -57.0, -25.0])
GUN_LEN = 1418.0


def pts(ch, parts=None):
    return np.vstack([c.P for c in ch if parts is None or c.part in parts]) * 1000


def named(ch, *prefixes):
    return [c for c in ch if c.name.startswith(prefixes)]


# ------------------------------------------------------------------------------------------------ geometry checks
def offer_seat(ch):
    """R24MagazineClearance.Offer replayed in model mm: the offered magazine's centre below the seat."""
    seat = np.asarray(D.MAG_HOME, float); edge = -np.inf
    for slot in (PAINT, STEEL, SOFT):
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
    body = pts(ch, {PAINT, STEEL, SOFT}); box = pts(named(ch, 'mag.'))   # the box that rises into the well (strap and base stay below the lip)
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
    knob = pts(named(ch, 'kp.ball')); kc = (knob.min(0) + knob.max(0)) / 2
    log('gear knob ball centre %s (Charging %s) off %.2f mm; reaches x %.1f' % (kc.round(2), D.CHARGING, np.linalg.norm(kc - D.CHARGING), knob[:, 0].min()))
    assert np.linalg.norm(kc - D.CHARGING) < 1.0
    stem = pts(named(ch, 'stem')); bolt = pts(named(ch, 'bolt'))
    sz = (stem[:, 2].min(), stem[:, 2].max())
    log('stem z %.1f..%.1f at rest, %.1f..%.1f at 90 mm, slot z %s; bolt z %.1f..%.1f -> %.1f..%.1f at 90 mm (receiver rear %.1f)' % (
        *sz, sz[0] - 90, sz[1] - 90, M.CSLOT['z'], bolt[:, 2].min(), bolt[:, 2].max(), bolt[:, 2].min() - 90, bolt[:, 2].max() - 90, M.REC_Z[0]))
    assert sz[0] - 90 > M.CSLOT['z'][0] and sz[1] < M.CSLOT['z'][1] and bolt[:, 2].min() - 90 > M.REC_Z[0] + 4
    coll = pts(named(ch, 'kp.collar'))
    log('handle inner face x %.1f vs receiver / patch left face x %.1f' % (max(knob[:, 0].max(), coll[:, 0].max()), -M.RHW)); assert knob[:, 0].max() < -M.RHW - 5
    gr = named(ch, 'grip.')
    q = _plane_cut(gr, 1, D.GLOVE[1]); q = q[np.abs(q[:, 0]) < 1.5]
    log('backstrap at the glove height y %.1f: z %.1f (glove contact z %.1f)' % (D.GLOVE[1], q[:, 2].min(), D.GLOVE[2]))
    bp = named(ch, 'bumper')
    q = _plane_cut(bp, 2, D.SUPPORT[2]); q2 = q[np.abs(q[:, 0]) < 2]
    log('bumper fore-end at the support z %.1f: y %.1f..%.1f x %.1f..%.1f (support y %.1f -> belly %.1f mm above the fist anchor; pump12 28.5, AWP ~31)' % (
        D.SUPPORT[2], q2[:, 1].min(), q2[:, 1].max(), q[:, 0].min(), q[:, 0].max(), D.SUPPORT[1], q2[:, 1].min() - D.SUPPORT[1]))
    bz = pts(bp)
    log('bumper z %.1f..%.1f (support %.1f; webbing %s); magazine front z %.1f -> palm room %.1f mm' % (bz[:, 2].min(), bz[:, 2].max(), D.SUPPORT[2], M.WEB_Z,
        m[:, 2].max(), bz[:, 2].min() - m[:, 2].max()))
    assert bz[:, 2].min() < D.SUPPORT[2] - 30 and bz[:, 2].max() > D.SUPPORT[2] + 30
    trig = pts(named(ch, 'trigger'))
    log('trigger z %.1f..%.1f y %.1f..%.1f' % (trig[:, 2].min(), trig[:, 2].max(), trig[:, 1].min(), trig[:, 1].max()))
    allP = pts(ch); steel = pts(ch, {STEEL})
    front = steel[np.hypot(steel[:, 0], steel[:, 1] - D.BORE_Y) < 11.2][:, 2].max()
    near = allP[(allP[:, 2] > D.MUZZLE[2] + .5) & (np.hypot(allP[:, 0], allP[:, 1] - D.BORE_Y) < 30)]
    log('muzzle face z %.2f (datum %.1f); points ahead of the muzzle near the bore: %d; overall x %.1f..%.1f y %.1f..%.1f z %.1f..%.1f (length %.0f mm)' % (
        front, D.MUZZLE[2], len(near), *np.ravel(np.c_[allP.min(0), allP.max(0)]), np.ptp(allP[:, 2])))
    assert abs(front - D.MUZZLE[2]) < .05 and not len(near)
    ring = pts(named(ch, 'rs.ring')); post = pts(named(ch, 'fs.post'))
    ry = ring[np.abs(ring[:, 0]) < 1.0]; inner = ry[np.abs(ry[:, 1] - D.SIGHT_Y) < 12][:, 1]
    log('sight line y %.1f: ghost ring centre (%.2f, %.2f), aperture y %.1f..%.1f; front post tip y %.2f at z %.1f' % (
        D.SIGHT_Y, (ring[:, 0].min() + ring[:, 0].max()) / 2, (ring[:, 1].min() + ring[:, 1].max()) / 2, D.SIGHT_Y - 9.5, D.SIGHT_Y + 9.5, post[:, 1].max(),
        (post[:, 2].min() + post[:, 2].max()) / 2))
    assert abs(post[:, 1].max() - D.SIGHT_Y) < .05 and abs((ring[:, 1].min() + ring[:, 1].max()) / 2 - D.SIGHT_Y) < .05
    blk = allP[(allP[:, 2] > D.REAR_SIGHT[2] + 6) & (allP[:, 2] < D.FRONT_SIGHT[2] - 10) & (np.abs(allP[:, 0]) < 6) & (np.abs(allP[:, 1] - D.SIGHT_Y) < 6)]
    log('points within 6 mm of the sight line between the sights: %d' % len(blk)); assert not len(blk)


# ------------------------------------------------------------------------------------------------ renders
def stand_in():
    """The FAL source art at world scale, translated so its glove contact lands on amr50's (where the hand is)."""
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
        C.caption(img, 'WRECKER greybox, %s (cyan: the FAL stand-in at world scale, glove aligned; marks: gameplay datums)' % name); img.save(os.path.join(out, 'gb-%s.png' % name))
    for name in ('front', 'rear'):
        img, _ = render_view(ch, src, name, (0, 0, 0), 170, (900, 1100)); C.caption(img, 'greybox, %s' % name); img.save(os.path.join(out, 'gb-%s.png' % name))
    for name, tgt, half, tag in (('right', (0, 40, 80), 220, 'rec-r'), ('left', (0, 40, 80), 220, 'rec-l'), ('right', (0, 10, -240), 140, 'stock-r'),
                                 ('right', (0, -40, 60), 120, 'grip-r'), ('right', (0, 40, 440), 170, 'fore-r'), ('right', (0, 60, 980), 110, 'brake-r'),
                                 ('top', (0, 0, 980), 110, 'brake-t')):
        img, _ = render_view(ch, src, name, tgt, half, (1600, 1100), datums=False, ghost=False)
        C.caption(img, 'greybox close-up, %s' % tag); img.save(os.path.join(out, 'gb-zoom-%s.png' % tag))
    for tag, eye, tgt in (('34-fr', EYE_34, TGT_34), ('34-rl', EYE_34RL, TGT_34), ('34-mag', (420, -300, 480), (0, -60, 137)), ('34-brake', (320, 200, 1250), (0, 60, 980)),
                          ('34-knob', (-420, 220, 420), (-40, 70, 180)), ('34-stock', (-420, 120, -500), (0, 10, -250))):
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
            img, _ = render_view(chs, src, name, (0, -60, 100), 330, (1300, 900), datums=False, ghost=False)
            C.caption(img, '%s, %s' % (tag, name)); states.append(img)
    C.grid_sheet(states, 2, title='WRECKER greybox reload states').save(os.path.join(out, 'gb-reload-states.png'))
    check(ch)
    print('wrote', out, '%.1fs' % (time.time() - t0))


def stats():
    ch = M.build(); groups = {}
    for c in ch: k = c.name.split('.')[0].split('~')[0]; groups[k] = groups.get(k, 0) + len(c.T)
    print('triangles by prefix:', sorted(groups.items(), key=lambda kv: -kv[1])[:20])
    check(ch)


def do_bake(size=1024, ss=1, log=print):
    from . import amr50_paint as PT
    ch = M.build(); t0 = time.time()
    scale, used = C.atlas.pack(ch, size)
    d = os.path.join(WORK, 'bake-%d-ss%d' % (size, ss)); os.makedirs(d, exist_ok=True)
    res = C.bake.bake(ch, PT.paint, size=size, ss=ss, cache_dir=os.path.join(WORK, 'cache'), ao_groups=PT.AO_GROUPS, log=log)
    C.bake.save(res, os.path.join(d, 'albedo.png'), os.path.join(d, 'surface.png'))
    for c in ch: c.metallic = PT.metallic(c)
    log('baked %d px ss%d: %.2f px/mm (world %.2f), atlas fill %.2f, coverage %.2f, %.0fs -> %s' % (size, ss, scale / 1000, scale / 1000 / D.SCALE, used,
        res['coverage'], time.time() - t0, d))
    return ch, d


CLOSEUPS = [('rec-r', (420, 90, 120), (28, 50, 40), 34), ('rec-l', (-420, 90, 120), (-28, 50, 40), 34),
            ('roundel-r', (300, 60, 0), (28, 59, -2), 22), ('roundel-l', (-300, 60, 0), (-28, 59, -2), 22),
            ('fore-r', (380, 20, 520), (20, 40, 420), 32), ('fore-l', (-380, 20, 520), (-20, 40, 420), 32),
            ('bumper', (260, -140, 470), (0, 18, 370), 30), ('brake', (300, 160, 1200), (0, 60, 975), 26), ('brake-l', (-300, 40, 900), (-20, 60, 975), 26),
            ('mag', (320, -160, 300), (15, -45, 137), 30), ('grip', (300, -80, 140), (0, -60, -5), 30), ('knob', (-260, 140, 330), (-45, 76, 210), 24),
            ('stock-l', (-420, 40, -150), (-10, 10, -250), 34), ('stock-r', (420, 40, -150), (10, 10, -250), 34), ('pad', (-250, 60, -600), (0, 10, -350), 30),
            ('rosette', (-240, 40, -120), (-14, 30, -206), 22), ('top', (-120, 420, -100), (0, 100, 200), 34), ('sight', (200, 220, -180), (0, 125, -46), 26)]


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
    _distance_sheet(ch, sh, os.path.join(out, '%s-distance.png' % tag), 'WRECKER at game distance (look bake)')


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
BASE_MATS = [  # oxide-red body paint, dark steel, black rubber (flat colours; the painted skin is the default look)
    dict(color=[.38, .14, .10, 1], metallic=0, roughness=.7), dict(color=[.12, .12, .13, 1], metallic=.5, roughness=.55),
    dict(color=[.04, .04, .045, 1], metallic=0, roughness=.6)]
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
    for name, data in (('amr50.meshbin', bytes(blob)), ('amr50.json', manifest.encode())):
        path = os.path.join(C.HW, name); tmp = path + '.tmp'; open(tmp, 'wb').write(data); os.replace(tmp, path)
        meta = path + '.meta'
        if not os.path.exists(meta): open(meta, 'w', newline='').write(META_TEXT % uuid.uuid5(uuid.NAMESPACE_URL, 'ashfall-speed/handsweapons/' + name).hex)
        log('%s %d bytes' % (path, len(data)))
    back = C.read_meshbin('amr50')
    for (name, P, T), i in zip(back, range(len(M.SLOTS))):
        wp, _, wt = meshes[i]
        assert np.allclose(P * .001, wp, atol=1e-6) and np.array_equal(T, wt), name
    m = back[3][1]
    log('read back %d parts %s, %d triangles; magazine bounds centre %s mm' % (len(back), [b[0] for b in back], sum(len(b[2]) for b in back),
        ((m.min(0) + m.max(0)) / 2).round(3)))


# ------------------------------------------------------------------------------------------------ index row and install
def index_row():
    parts = [dict(index=i, part=p, offset=[0.0, 0.0, 0.0]) for i, p in enumerate(BASE_PARTS)]
    return dict(id=PROFILE, pack='SniperAmr50', packColor=[0.25098039215686274, 0.20784313725490197, 0.2], arts=[dict(name='amr50', parts=parts)], turns=[], skins=[])


def add_index_row(log=print):
    """Appends the amr50 profile (no skins yet) after the last profile, byte-exact for every other row, under the lock."""
    path = os.path.join(C.DEST, 'index.json')
    with open(C.INDEX_LOCK, 'w') as lk:
        fcntl.flock(lk, fcntl.LOCK_EX)
        text = open(path).read(); index = json.loads(text)
        if any(p['id'] == PROFILE for p in index['profiles']): log('amr50 row already present'); return
        bdir = os.path.join(CAMPAIGN, 'backup'); os.makedirs(bdir, exist_ok=True)
        shutil.copy2(path, os.path.join(bdir, 'index.json.%s.bak' % time.strftime('%Y%m%d_%H%M')))
        end = text.rindex(']'); close = text.rindex('}', 0, end)
        indent = '  '
        row = json.dumps(index_row(), indent=1).replace('\n', '\n' + indent)
        text2 = text[:close + 1] + ',\n' + indent + row + text[close + 1:]
        new = json.loads(text2)
        assert new['profiles'][:-1] == index['profiles'] and new['profiles'][-1] == index_row() and {k: v for k, v in new.items() if k != 'profiles'} == {k: v for k, v in index.items() if k != 'profiles'}
        t = path + '.tmp'; open(t, 'w', newline='\n').write(text2); os.replace(t, path)
    log('index.json: amr50 row added (%d -> %d bytes)' % (len(text), len(text2)))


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
        name = entry[k]; assert name == 'amr50-wrecker' + suf, name
        meta = open(os.path.join(C.DEST, name + '.meta')).read(); assert 'guid: %s' % C._guid(name) in meta, name
    slots = C.read_skinbin(os.path.join(C.DEST, entry['file']))
    assert set(slots) == {('amr50', i) for i in range(5)}, sorted(slots)
    for k, s in sorted(slots.items()):
        assert len(s['T']) and s['T'].max() < len(s['P']) and np.isfinite(s['P']).all() and s['UV'].min() >= 0 and s['UV'].max() <= 1, k
    for field, crc in zip(('albedo', 'surface'), entry['crc']):
        p = os.path.join(C.DEST, entry[field])
        with Image.open(p) as im: assert im.size == (2048, 2048), im.size
        assert C.texpack.crc32_file(p) == crc
    for key, size in (('astc', 2048), ('proxy', 64)):
        recs = C.texpack.read(os.path.join(C.DEST, entry[key])); assert len(recs) == 2 and all(r['width'] == size for r in recs) and [r['crc'] for r in recs] == entry['crc']
    m = slots[('amr50', 3)]['P'] * 1000; mc = (m.min(0) + m.max(0)) / 2
    log('readback OK: %s, %d slots (%s triangles), 2048 px PNGs with matching CRCs, ASTC + proxy records; installed magazine bounds centre %s' % (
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

    def save(img, name, cap):
        C.caption(img, cap); path = os.path.join(out, name); img.save(path); log(path); return img
    big = (3000, 1380)
    save(_shot(ch, sh, C.Ortho('right', FULL[0], FULL[1], big)), 'wrecker-right.png', 'AMR50 WRECKER, right side (installed skin, read back from WeaponSkins)')
    save(_shot(ch, sh, C.Ortho('left', FULL[0], FULL[1], big)), 'wrecker-left.png', 'WRECKER, left side')
    save(_shot(ch, sh, C.Ortho('top', FULL[0], FULL[1], (3000, 700))), 'wrecker-top.png', 'WRECKER, top')
    save(_shot(ch, sh, eye=EYE_34, tgt=TGT_34, size=(2400, 1600), fov=34), 'wrecker-34.png', 'WRECKER, three-quarter front right')
    save(_shot(ch, sh, eye=EYE_34RL, tgt=TGT_34, size=(2400, 1600), fov=34), 'wrecker-34-rear-left.png', 'WRECKER, three-quarter rear left')
    save(_shot(ch, sh, eye=SHOOTER[0], tgt=SHOOTER[1], size=(2400, 1500), fov=50), 'wrecker-shooter.png', 'WRECKER, the shooter\'s view (behind and above, left)')
    save(_shot(ch, sh, eye=SIGHT[0], tgt=SIGHT[1], size=(1800, 1400), fov=22), 'wrecker-sightpicture.png', 'sight picture: ghost ring to the hooded front post')
    save(_shot(ch, sh, C.Ortho('right', (0, 45, 60), 200, (2200, 1300))), 'wrecker-receiver-right.png', 'close-up, receiver right: roundel, scrapes, welds')
    save(_shot(ch, sh, C.Ortho('left', (0, 45, 60), 200, (2200, 1300))), 'wrecker-receiver-left.png', 'close-up, receiver left: roundel, scrapes, gear-knob handle')
    save(_shot(ch, sh, C.Ortho('right', (0, 50, 980), 100, (1800, 1100))), 'wrecker-brake-right.png', 'close-up, the welded exhaust-tip muzzle brake')
    for key, eye, tgt, fov in CLOSEUPS:
        save(_shot(ch, sh, eye=eye, tgt=tgt, size=(1800, 1240), fov=fov), 'wrecker-z-%s.png' % key, 'close-up: %s' % key)
    tiles = []
    off, body = offered(ch)
    for tag, cs in (('at rest (bolt forward)', ch), ('bolt back 75 mm: the action cycles', C.moved(ch, {BOLT}, dz=-D.CYCLE)),
                    ('bolt back 90 mm (full travel)', C.moved(ch, {BOLT}, dz=-D.MAX_TRAVEL)), ('magazine out (ejected)', body)):
        for view_name in ('right', 'left'):
            img = _shot(cs, sh, C.Ortho(view_name, (0, -40, 60), 330, (1300, 900))); C.caption(img, '%s, %s' % (tag, view_name)); tiles.append(img)
    img = _shot(off, sh, C.Ortho('right', (0, -110, 60), 360, (1300, 900))); C.caption(img, 'magazine offered where the game puts it (straight below the seat)'); tiles.append(img)
    mid = [c for c in body] + C.moved([c for c in ch if c.part == MAG], {MAG}, dy=-50.0)
    img = _shot(mid, sh, eye=(420, -300, 480), tgt=(0, -60, 137), size=(1300, 900), fov=34); C.caption(img, 'magazine insert: pushed straight up into the well'); tiles.append(img)
    img = _shot(C.moved(ch, {BOLT}, dz=-D.MAX_TRAVEL), sh, eye=(-360, 180, 300), tgt=(-35, 70, 140), size=(1300, 900), fov=30)
    C.caption(img, 'bolt back 90 mm: gear knob at the rear of its slot, left'); tiles.append(img)
    loose = [c for c in ch if c.part == MAG]
    img = _shot(loose, sh, eye=(330, 40, 420), tgt=(0, -43, 137), size=(1300, 900), fov=34); C.caption(img, 'the loose magazine'); tiles.append(img)
    C.grid_sheet(tiles, 2, title='WRECKER bolt and magazine states (installed skin)').save(os.path.join(out, 'wrecker-reload-states.png'))
    log(os.path.join(out, 'wrecker-reload-states.png'))
    _distance_sheet(ch, sh, os.path.join(out, 'wrecker-distance.png'), 'WRECKER at game distance (installed skin, Quest 3 pixels)')
    log(os.path.join(out, 'wrecker-distance.png'))
    check(M.build(), log)
    compare(ch, sh, log)
    log('evidence %.0fs' % (time.time() - t0))


def compare(ch, sh, log=print):
    rows = [('AMR50 WRECKER (new gun)', ch, sh, 'amr50')]
    for gun, skin, label in (('awp', 'strix', 'AWP STRIX (default skin)'), ('fal', 'wicker', 'FAL WICKER (default skin; amr50\'s stand-in art)')):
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

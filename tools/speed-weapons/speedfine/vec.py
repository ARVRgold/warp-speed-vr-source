"""SKITTER (vec) driver: a new gun, so it writes the base art as well as the painted skin.

    cd ~/ashfall/speed/tools/speed-weapons
    PY=/home/you/miniconda3/envs/gunskins/bin/python
    $PY -m speedfine.vec greybox OUT_DIR      # ortho views with datums and the MP9 stand-in ghost (world scale, glove aligned), 3/4s, reload states
    $PY -m speedfine.vec stats                # triangles, bounds per slot, datum, feed axis and reach checks
    $PY -m speedfine.vec look 2048 1 OUT_DIR  # look-dev bake (work/bake-2048-ss1) + views and close-ups
    $PY -m speedfine.vec baseart              # vec.json / .meshbin / .meta into HandsWeapons (flat-colour base art)
    $PY -m speedfine.vec index                # add the vec profile row to WeaponSkins/index.json (once; backup first)
    $PY -m speedfine.vec final                # 2048 px ss2 bake, back up index.json, install SKITTER as vec's default
    $PY -m speedfine.vec evidence             # renders of the INSTALLED skin, reload states, distance, compare sheets
"""
import copy, fcntl, json, os, shutil, struct, sys, time, uuid
import numpy as np
from PIL import Image
from . import common as C
from . import vec_datums as D
from . import vec_model as M
from .mk18 import ghost_edges
from .cx4 import _plane_cut
from .mp5 import feed_axis

PROFILE, SKIN_ID, SKIN_LABEL = 'vec', 'skitter', 'SKITTER'
CAMPAIGN = '/home/you/ashfall/campaign/speed/weapons/vec'
WORK = CAMPAIGN + '/work'
EVID = CAMPAIGN + '/evidence'
GREY = dict(rec=(.30, .31, .33), rec_in=(.12, .12, .13), cavity=(.03, .03, .03), steel=(.30, .31, .33), steel_dark=(.22, .22, .24),
            shroud=(.26, .27, .29), frame=(.28, .29, .31), deck=(.80, .70, .52), bolt=(.55, .55, .57), tape=(.12, .12, .13),
            magbox=(.70, .40, .55), urethane=(.88, .86, .74), hub=(.20, .55, .62), bearing=(.6, .6, .62), washer=(.62, .62, .64),
            bushing=(.85, .80, .20), nut=(.66, .66, .68), kingpin=(.56, .56, .58),
            boltsteel=(.50, .50, .52), shellbrass=(.75, .58, .25), src=(.55, .55, .58), src_mag=(.75, .55, .35))
BG = (.36, .38, .42)
PBR_BG = (.30, .32, .36)
FULL = ((0, -30, 10), 300)
TGT_34 = (0, -20, 20)
EYE_34 = (820, 340, 640)
EYE_34RL = (-820, 380, -340)
SHOOTER = ((-110, 240, -380), (0, 60, 120))
SIGHT = ((0, D.SIGHT_Y + 2.0, -300), (0, D.SIGHT_Y, D.FRONT_SIGHT[2]))
WORLD_SCALE = dict(vec=1.0, mp9=1.0, mp5=.684)
STEEL, DECK, GRIP, MAG, BOLT = M.SLOTS
SRC = 'mp9'
SRC_SCALE = 1.0
SRC_GLOVE = np.array([0.0, -57.0, -5.95])


def pts(ch, parts=None):
    return np.vstack([c.P for c in ch if parts is None or c.part in parts]) * 1000


# ------------------------------------------------------------------------------------------------ geometry checks
def offer_seat(ch):
    """R24MagazineClearance.Offer replayed in model mm: the offered magazine's centre below the seat."""
    seat = np.asarray(D.MAG_HOME, float); edge = -np.inf
    for slot in (STEEL, DECK, GRIP):
        P = pts(ch, {slot}); lo, hi = P.min(0), P.max(0); c = (lo + hi) / 2; e = (hi - lo) / 2
        edge = max(edge, (seat[1] - c[1]) + e[1])
    m = pts(ch, {MAG}); near = -(m.max(0) - m.min(0))[1] / 2
    travel = D.INSERT[1] - D.OFFER[1]
    dist = max(120.0, max(travel, edge - near + 35.0))
    return seat - np.array([0, dist, 0]), dict(edge=edge, near=near, distance=dist)


def check(ch, log=print):
    tris = sum(len(c.T) for c in ch); log('triangles %d (cap 35,000)' % tris); assert tris <= 35000
    for s in M.SLOTS:
        P = pts(ch, {s}); log('%s  %6d tris  x %6.1f..%5.1f  y %6.1f..%5.1f  z %6.1f..%5.1f' % (s, sum(len(c.T) for c in ch if c.part == s), *np.ravel(np.c_[P.min(0), P.max(0)])))
    m = pts(ch, {MAG}); centre = (m.min(0) + m.max(0)) / 2
    axis = feed_axis([c for c in ch if c.part == MAG])
    log('magazine bounds centre %s (seat %s) off %.3f mm; height %.1f mm; feed axis (DownwardAxis replayed) %s' % (
        centre.round(2), D.MAG_HOME, np.linalg.norm(centre - D.MAG_HOME), np.ptp(m[:, 1]), np.round(axis, 4)))
    assert np.linalg.norm(centre - D.MAG_HOME) < .05 and abs(axis[0]) < 1e-3 and abs(axis[2]) < 1e-3
    # nothing of the body inside the magazine's straight-up path (its footprint, below its seated top)
    body = pts(ch, {STEEL, DECK, GRIP}); box = pts([c for c in ch if c.name.startswith('mag')])
    lo, hi = box.min(0), box.max(0)
    sel = body[(np.abs(body[:, 0]) < hi[0] - .2) & (body[:, 2] > lo[2] + .2) & (body[:, 2] < hi[2] - .2) & (body[:, 1] < hi[1] - .2)]
    log('body points inside the magazine box\'s straight-up path: %d (box x %.1f..%.1f z %.1f..%.1f, top %.1f; well x +-%.1f z %s)' % (
        len(sel), lo[0], hi[0], lo[2], hi[2], hi[1], M.WELL['hw'], M.WELL['z'])); assert not len(sel)
    wheel = pts([c for c in ch if c.name.startswith(('wheel', 'hub', 'bearing'))])
    log('half wheel x %.1f..%.1f z %.1f..%.1f, top %.1f (well lip bottom %.1f: the wheel never reaches the well)' % (
        wheel[:, 0].min(), wheel[:, 0].max(), wheel[:, 2].min(), wheel[:, 2].max(), wheel[:, 1].max(), M.LIP['y'][0]))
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
    knob = pts([c for c in ch if c.name.startswith('kp.')]); kc = (knob.min(0) + knob.max(0)) / 2
    log('kingpin handle bounds centre %s (Charging %s) off %.2f mm; reaches x %.1f' % (kc.round(2), D.CHARGING, np.linalg.norm(kc - D.CHARGING), knob[:, 0].min()))
    assert np.linalg.norm(kc - D.CHARGING) < 1.0
    stem = pts([c for c in ch if c.name.startswith('stem')]); bolt = pts([c for c in ch if c.name.startswith('bolt')])
    sz = (stem[:, 2].min(), stem[:, 2].max())
    log('stem z %.1f..%.1f at rest, %.1f..%.1f at 90 mm, slot z %s; bolt z %.1f..%.1f -> %.1f..%.1f at 90 mm (rear wall %.1f)' % (
        *sz, sz[0] - 90, sz[1] - 90, M.CSLOT['z'], bolt[:, 2].min(), bolt[:, 2].max(), bolt[:, 2].min() - 90, bolt[:, 2].max() - 90, M.REAR_WALL[1]))
    assert sz[0] - 90 > M.CSLOT['z'][0] and sz[1] < M.CSLOT['z'][1] and bolt[:, 2].min() - 90 > M.REAR_WALL[1]
    # the handle clears the cheek at full travel
    log('handle inner face x %.1f vs cheek outer x %.1f' % (knob[:, 0].max(), -M.CHEEK_X[1])); assert knob[:, 0].max() < -M.CHEEK_X[1] + .01
    gr = [c for c in ch if c.part == GRIP]
    q = _plane_cut([c for c in gr if c.name.startswith('grip')], 1, D.GLOVE[1]); q = q[np.abs(q[:, 0]) < 1.5]
    log('backstrap at the glove height y %.1f: z %.1f (glove contact z %.1f)' % (D.GLOVE[1], q[:, 2].min(), D.GLOVE[2]))
    q = _plane_cut([c for c in gr if c.name.startswith('fgrip')], 1, D.SUPPORT[1]); q = q[np.abs(q[:, 0]) < 1.5]
    log('fore-grip at the support height y %.1f: z %.1f..%.1f (support z %.1f)' % (D.SUPPORT[1], q[:, 2].min(), q[:, 2].max(), D.SUPPORT[2]))
    mag = pts(ch, {MAG}); fg = pts([c for c in gr if c.name.startswith('fgrip')]); gp = pts([c for c in gr if c.name.startswith('grip')])
    log('magazine front z %.1f vs fore-grip rear z %.1f (palm room %.1f mm); grip front z %.1f vs magazine rear z %.1f' % (
        mag[:, 2].max(), fg[:, 2].min(), fg[:, 2].min() - mag[:, 2].max(), gp[:, 2].max(), mag[:, 2].min()))
    trig = pts([c for c in ch if c.name.startswith('trigger')])
    log('trigger z %.1f..%.1f y %.1f..%.1f' % (trig[:, 2].min(), trig[:, 2].max(), trig[:, 1].min(), trig[:, 1].max()))
    allP = pts(ch); steel = pts(ch, {STEEL})
    front = steel[np.hypot(steel[:, 0], steel[:, 1] - D.BORE_Y) < 11.2][:, 2].max()
    near = allP[(allP[:, 2] > D.MUZZLE[2] + .5) & (np.hypot(allP[:, 0], allP[:, 1] - D.BORE_Y) < 12)]
    log('muzzle face z %.2f (datum %.1f); points ahead of the muzzle near the bore: %d; overall x %.1f..%.1f y %.1f..%.1f z %.1f..%.1f (length %.0f mm)' % (
        front, D.MUZZLE[2], len(near), *np.ravel(np.c_[allP.min(0), allP.max(0)]), np.ptp(allP[:, 2])))
    assert abs(front - D.MUZZLE[2]) < .05 and not len(near)
    rs = pts([c for c in ch if c.name.startswith('rsight.base')]); fs = pts([c for c in ch if c.name.startswith('fsight.post')])
    log('sight line y %.1f: rear notch floor %.2f, front post top %.2f' % (D.SIGHT_Y, rs[:, 1].max(), fs[:, 1].max()))
    blk = allP[(allP[:, 2] > D.REAR_SIGHT[2] + 8) & (allP[:, 2] < D.FRONT_SIGHT[2] - 8) & (np.abs(allP[:, 0]) < 3) & (allP[:, 1] > D.SIGHT_Y - 1)]
    log('points within 1 mm of the sight line between the sights: %d' % len(blk))


# ------------------------------------------------------------------------------------------------ renders
def stand_in():
    """The MP9 source art at world scale, translated so its glove contact lands on vec's (where the hand is)."""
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
        img, _ = render_view(ch, src, name, FULL[0], FULL[1], (2200, 1300) if name in ('right', 'left') else (2200, 700))
        C.caption(img, 'SKITTER greybox, %s (cyan: the MP9 stand-in at world scale, glove aligned; marks: gameplay datums)' % name); img.save(os.path.join(out, 'gb-%s.png' % name))
    for name in ('front', 'rear'):
        img, _ = render_view(ch, src, name, (0, -20, 0), 160, (900, 1100)); C.caption(img, 'greybox, %s' % name); img.save(os.path.join(out, 'gb-%s.png' % name))
    for name, tgt, half, tag in (('right', (0, 40, 60), 140, 'rec-r'), ('left', (0, 40, 60), 140, 'rec-l'), ('right', (0, 10, -170), 110, 'stock-r'),
                                 ('right', (0, -50, 40), 110, 'grip-r'), ('right', (0, -100, 106), 100, 'mag-r'), ('right', (0, 20, 220), 90, 'front-r')):
        img, _ = render_view(ch, src, name, tgt, half, (1600, 1100), datums=False, ghost=False)
        C.caption(img, 'greybox close-up, %s' % tag); img.save(os.path.join(out, 'gb-zoom-%s.png' % tag))
    for tag, eye, tgt in (('34-fr', EYE_34, TGT_34), ('34-rl', EYE_34RL, TGT_34), ('34-mag', (380, -300, 420), (0, -90, 106)), ('34-front', (300, 140, 620), (0, 40, 200)),
                          ('34-knob', (-360, 200, 380), (-30, 60, 120))):
        q = C.persp(ch, eye, tgt, size=(1800, 1200), fov=34, mode='material', colors=GREY, background=BG)
        C.caption(q, 'greybox, three-quarter %s' % tag); q.save(os.path.join(out, 'gb-%s.png' % tag))
    q = C.persp(ch, SHOOTER[0], SHOOTER[1], size=(1800, 1200), fov=50, mode='material', colors=GREY, background=BG)
    C.caption(q, 'greybox, shooter\'s eye'); q.save(os.path.join(out, 'gb-shooter.png'))
    states = []
    off, body = offered(ch)
    for tag, chs in (('bolt back 75 mm (cycles)', C.moved(ch, {BOLT}, dz=-D.CYCLE)), ('bolt back 90 mm (full)', C.moved(ch, {BOLT}, dz=-D.MAX_TRAVEL)),
                     ('magazine out', body), ('magazine offered (game position)', off)):
        for name in ('right', 'left'):
            img, _ = render_view(chs, src, name, (0, -100, 20), 330, (1300, 900), datums=False, ghost=False)
            C.caption(img, '%s, %s' % (tag, name)); states.append(img)
    C.grid_sheet(states, 2, title='SKITTER greybox reload states').save(os.path.join(out, 'gb-reload-states.png'))
    check(ch)
    print('wrote', out, '%.1fs' % (time.time() - t0))


def stats():
    ch = M.build(); groups = {}
    for c in ch: k = c.name.split('.')[0].split('~')[0]; groups[k] = groups.get(k, 0) + len(c.T)
    print('triangles by prefix:', sorted(groups.items(), key=lambda kv: -kv[1])[:20])
    check(ch)


def do_bake(size=1024, ss=1, log=print):
    from . import vec_paint as PT
    ch = M.build(); t0 = time.time()
    scale, used = C.atlas.pack(ch, size)
    d = os.path.join(WORK, 'bake-%d-ss%d' % (size, ss)); os.makedirs(d, exist_ok=True)
    res = C.bake.bake(ch, PT.paint, size=size, ss=ss, cache_dir=os.path.join(WORK, 'cache'), ao_groups=PT.AO_GROUPS, log=log)
    C.bake.save(res, os.path.join(d, 'albedo.png'), os.path.join(d, 'surface.png'))
    for c in ch: c.metallic = PT.metallic(c)
    log('baked %d px ss%d: %.2f px/mm (world %.2f), atlas fill %.2f, coverage %.2f, %.0fs -> %s' % (size, ss, scale / 1000, scale / 1000 / D.SCALE, used,
        res['coverage'], time.time() - t0, d))
    return ch, d


CLOSEUPS = [('deck-r', (300, 60, 150), (27, 30, 60), 34), ('deck-l', (-300, 60, 150), (-27, 30, 60), 34),
            ('mag-r', (300, -120, 260), (12, -80, 106), 32), ('mag-l', (-300, -120, 260), (-12, -80, 106), 32), ('wheel', (240, -260, 200), (10, -160, 106), 28),
            ('grip', (240, -80, 120), (0, -60, -10), 32), ('fgrip', (220, -60, 380), (0, -20, 216), 30), ('knob', (-220, 120, 280), (-40, 66, 152), 22),
            ('top', (-100, 320, -150), (0, 96, 60), 36), ('stock', (300, 60, -120), (0, 10, -190), 36), ('break', (220, 90, -200), (24, 52, -56), 24),
            ('front', (240, 120, 420), (10, 40, 220), 28)]


def pbr_views(ch, d, out, tag):
    os.makedirs(out, exist_ok=True); sh = C.pbr_shader(os.path.join(d, 'albedo.png'), os.path.join(d, 'surface.png'))
    kw = dict(mode='pbr', shader=sh, background=PBR_BG, supersample=2)
    for name, tgt, half, size in (('right', FULL[0], FULL[1], (2400, 1400)), ('left', FULL[0], FULL[1], (2400, 1400)), ('top', FULL[0], FULL[1], (2400, 700)),
                                  ('right', (0, 30, 60), 125, (1600, 1100)), ('left', (0, 30, 60), 125, (1600, 1100)), ('right', (0, -80, 106), 100, (1000, 1300))):
        C.Ortho(name, tgt, half, size).render(ch, **kw).save(os.path.join(out, '%s-%s-%d.png' % (tag, name, half)))
    C.persp(ch, EYE_34, TGT_34, size=(2200, 1500), fov=34, **kw).save(os.path.join(out, '%s-34.png' % tag))
    C.persp(ch, SHOOTER[0], SHOOTER[1], size=(2000, 1300), fov=50, **kw).save(os.path.join(out, '%s-shooter.png' % tag))
    for key, eye, tgt, fov in CLOSEUPS:
        C.persp(ch, eye, tgt, size=(1800, 1240), fov=fov, **kw).save(os.path.join(out, '%s-z-%s.png' % (tag, key)))
    _distance_sheet(ch, sh, os.path.join(out, '%s-distance.png' % tag), 'SKITTER at game distance (look bake)')


GUN_LEN = 542.0


def _distance_sheet(ch, sh, path, title):
    """Side and three-quarter views resampled to the pixels a Quest 3 gives the .54 m gun (about 25 px/degree) at 1.5, 3, 6 and 10 m."""
    kw = dict(mode='pbr', shader=sh, background=PBR_BG, supersample=2)
    W, H = 2400, 1400; gun_px = GUN_LEN / (2 * FULL[1]) * W
    tiles = []
    views = [('right', C.Ortho('right', FULL[0], FULL[1], (W, H)).render(ch, **kw)), ('left', C.Ortho('left', FULL[0], FULL[1], (W, H)).render(ch, **kw)),
             ('three-quarter', C.persp(ch, EYE_34, TGT_34, size=(W, H), fov=34, **kw))]
    for name, big in views:
        for metres in (1.5, 3, 6, 10):
            px = 2 * np.degrees(np.arctan(GUN_LEN / 1000 / 2 / metres)) * 25.0; k = px / gun_px
            small = big.resize((max(1, round(W * k)), max(1, round(H * k))), Image.LANCZOS)
            up = max(1, int(600 / small.width)); img = small.resize((small.width * up, small.height * up), Image.NEAREST)
            canvas = Image.new('RGB', (700, 440), tuple(int(c * 255) for c in PBR_BG)); canvas.paste(img, ((700 - img.width) // 2, (440 - img.height) // 2))
            C.caption(canvas, '%s at %g m (gun %d px, shown %dx)' % (name, metres, round(px), up), 15); tiles.append(canvas)
    C.grid_sheet(tiles, 4, title=title).save(path)


# ------------------------------------------------------------------------------------------------ base art (HandsWeapons)
BASE_PARTS = ['Body', 'Body', 'Body', 'Magazine', 'Bolt']
BASE_MATS = [  # steel, maple deck, black tape (flat colours; the painted skin is the default look)
    dict(color=[.12, .12, .13, 1], metallic=.5, roughness=.55), dict(color=[.55, .42, .26, 1], metallic=0, roughness=.6),
    dict(color=[.04, .04, .045, 1], metallic=0, roughness=.4)]
BASE_MAT_OF_PART = [0, 1, 2, 0, 0]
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
    for name, data in (('vec.meshbin', bytes(blob)), ('vec.json', manifest.encode())):
        path = os.path.join(C.HW, name); tmp = path + '.tmp'; open(tmp, 'wb').write(data); os.replace(tmp, path)
        meta = path + '.meta'
        if not os.path.exists(meta): open(meta, 'w', newline='').write(META_TEXT % uuid.uuid5(uuid.NAMESPACE_URL, 'ashfall-speed/handsweapons/' + name).hex)
        log('%s %d bytes' % (path, len(data)))
    back = C.read_meshbin('vec')
    for (name, P, T), i in zip(back, range(len(M.SLOTS))):
        wp, _, wt = meshes[i]
        assert np.allclose(P * .001, wp, atol=1e-6) and np.array_equal(T, wt), name
    m = back[3][1]
    log('read back %d parts %s, %d triangles; magazine bounds centre %s mm' % (len(back), [b[0] for b in back], sum(len(b[2]) for b in back),
        ((m.min(0) + m.max(0)) / 2).round(3)))


# ------------------------------------------------------------------------------------------------ index row and install
def index_row():
    parts = [dict(index=i, part=p, offset=[0.0, 0.0, 0.0]) for i, p in enumerate(BASE_PARTS)]
    return dict(id=PROFILE, pack='SMGVec', packColor=[0.25098039215686274, 0.20784313725490197, 0.2], arts=[dict(name='vec', parts=parts)], turns=[], skins=[])


def add_index_row(log=print):
    """Appends the vec profile (no skins yet) after the last profile, byte-exact for every other row, under the lock."""
    path = os.path.join(C.DEST, 'index.json')
    with open(C.INDEX_LOCK, 'w') as lk:
        fcntl.flock(lk, fcntl.LOCK_EX)
        text = open(path).read(); index = json.loads(text)
        if any(p['id'] == PROFILE for p in index['profiles']): log('vec row already present'); return
        bdir = os.path.join(CAMPAIGN, 'backup'); os.makedirs(bdir, exist_ok=True)
        shutil.copy2(path, os.path.join(bdir, 'index.json.%s.bak' % time.strftime('%Y%m%d_%H%M')))
        end = text.rindex(']'); close = text.rindex('}', 0, end)
        indent = '  '
        row = json.dumps(index_row(), indent=1).replace('\n', '\n' + indent)
        text2 = text[:close + 1] + ',\n' + indent + row + text[close + 1:]
        new = json.loads(text2)
        assert new['profiles'][:-1] == index['profiles'] and new['profiles'][-1] == index_row() and {k: v for k, v in new.items() if k != 'profiles'} == {k: v for k, v in index.items() if k != 'profiles'}
        t = path + '.tmp'; open(t, 'w', newline='\n').write(text2); os.replace(t, path)
    log('index.json: vec row added (%d -> %d bytes)' % (len(text), len(text2)))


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
        name = entry[k]; assert name == 'vec-skitter' + suf, name
        meta = open(os.path.join(C.DEST, name + '.meta')).read(); assert 'guid: %s' % C._guid(name) in meta, name
    slots = C.read_skinbin(os.path.join(C.DEST, entry['file']))
    assert set(slots) == {('vec', i) for i in range(5)}, sorted(slots)
    for k, s in sorted(slots.items()):
        assert len(s['T']) and s['T'].max() < len(s['P']) and np.isfinite(s['P']).all() and s['UV'].min() >= 0 and s['UV'].max() <= 1, k
    for field, crc in zip(('albedo', 'surface'), entry['crc']):
        p = os.path.join(C.DEST, entry[field])
        with Image.open(p) as im: assert im.size == (2048, 2048), im.size
        assert C.texpack.crc32_file(p) == crc
    for key, size in (('astc', 2048), ('proxy', 64)):
        recs = C.texpack.read(os.path.join(C.DEST, entry[key])); assert len(recs) == 2 and all(r['width'] == size for r in recs) and [r['crc'] for r in recs] == entry['crc']
    m = slots[('vec', 3)]['P'] * 1000; mc = (m.min(0) + m.max(0)) / 2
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
    big = (2800, 1630)
    save(_shot(ch, sh, C.Ortho('right', FULL[0], FULL[1], big)), 'skitter-right.png', 'VEC SKITTER, right side (installed skin, read back from WeaponSkins)')
    save(_shot(ch, sh, C.Ortho('left', FULL[0], FULL[1], big)), 'skitter-left.png', 'SKITTER, left side')
    save(_shot(ch, sh, C.Ortho('top', FULL[0], FULL[1], (2800, 800))), 'skitter-top.png', 'SKITTER, top')
    save(_shot(ch, sh, eye=EYE_34, tgt=TGT_34, size=(2400, 1600), fov=34), 'skitter-34.png', 'SKITTER, three-quarter front right')
    save(_shot(ch, sh, eye=EYE_34RL, tgt=TGT_34, size=(2400, 1600), fov=34), 'skitter-34-rear-left.png', 'SKITTER, three-quarter rear left')
    save(_shot(ch, sh, eye=SHOOTER[0], tgt=SHOOTER[1], size=(2400, 1500), fov=50), 'skitter-shooter.png', 'SKITTER, the shooter\'s view (behind and above, left)')
    save(_shot(ch, sh, eye=SIGHT[0], tgt=SIGHT[1], size=(1800, 1400), fov=22), 'skitter-sightpicture.png', 'sight picture: rear notch to the hooded front post')
    save(_shot(ch, sh, C.Ortho('right', (0, 26, 60), 125, (2000, 1300))), 'skitter-deck-right.png', 'close-up, right deck cheek: the old graphic, ground off by grinds')
    save(_shot(ch, sh, C.Ortho('left', (0, 26, 60), 125, (2000, 1300))), 'skitter-deck-left.png', 'close-up, left deck cheek')
    save(_shot(ch, sh, C.Ortho('right', (0, -76, 106), 100, (1100, 1500))), 'skitter-mag-right.png', 'close-up, the sticker-bombed magazine, right side')
    save(_shot(ch, sh, C.Ortho('left', (0, -76, 106), 100, (1100, 1500))), 'skitter-mag-left.png', 'close-up, the sticker-bombed magazine, left side')
    for key, eye, tgt, fov in CLOSEUPS:
        save(_shot(ch, sh, eye=eye, tgt=tgt, size=(1800, 1240), fov=fov), 'skitter-z-%s.png' % key, 'close-up: %s' % key)
    tiles = []
    off, body = offered(ch)
    for tag, cs in (('at rest (bolt forward)', ch), ('bolt back 75 mm: the action cycles', C.moved(ch, {BOLT}, dz=-D.CYCLE)),
                    ('bolt back 90 mm (full travel)', C.moved(ch, {BOLT}, dz=-D.MAX_TRAVEL)), ('magazine out (ejected)', body)):
        for view_name in ('right', 'left'):
            img = _shot(cs, sh, C.Ortho(view_name, (0, -70, 10), 330, (1300, 900))); C.caption(img, '%s, %s' % (tag, view_name)); tiles.append(img)
    img = _shot(off, sh, C.Ortho('right', (0, -150, 10), 360, (1300, 900))); C.caption(img, 'magazine offered where the game puts it (straight below the seat)'); tiles.append(img)
    mid = [c for c in body] + C.moved([c for c in ch if c.part == MAG], {MAG}, dy=-50.0)
    img = _shot(mid, sh, eye=(380, -300, 420), tgt=(0, -90, 106), size=(1300, 900), fov=34); C.caption(img, 'magazine insert: pushed straight up into the well'); tiles.append(img)
    img = _shot(C.moved(ch, {BOLT}, dz=-D.MAX_TRAVEL), sh, eye=(-300, 160, 260), tgt=(-30, 62, 100), size=(1300, 900), fov=30)
    C.caption(img, 'bolt back 90 mm: kingpin handle at the rear of its slot, left'); tiles.append(img)
    loose = [c for c in ch if c.part == MAG]
    img = _shot(loose, sh, eye=(330, 40, 380), tgt=(0, -80, 106), size=(1300, 900), fov=34); C.caption(img, 'the loose magazine'); tiles.append(img)
    C.grid_sheet(tiles, 2, title='SKITTER bolt and magazine states (installed skin)').save(os.path.join(out, 'skitter-reload-states.png'))
    log(os.path.join(out, 'skitter-reload-states.png'))
    _distance_sheet(ch, sh, os.path.join(out, 'skitter-distance.png'), 'SKITTER at game distance (installed skin, Quest 3 pixels)')
    log(os.path.join(out, 'skitter-distance.png'))
    check(M.build(), log)
    compare(ch, sh, log)
    log('evidence %.0fs' % (time.time() - t0))


def compare(ch, sh, log=print):
    rows = [('VEC SKITTER (new gun)', ch, sh, 'vec')]
    for gun, skin, label in (('mp9', 'widow', 'MP9 WIDOW (default skin; vec\'s stand-in art)'), ('mp5', 'banshee', 'MP5 BANSHEE (default skin)')):
        r, rs = C.installed_skin(gun, skin); rows.append((label, r, rs, gun))
    tiles = []; closes = []
    ext = []
    for _, cs, _, g in rows:
        P = np.vstack([c.P for c in cs]) * 1000 * WORLD_SCALE[g]; ext.append(np.ptp(P, 0))
    half_world = max(e[2] for e in ext) * .56; H = int(2200 * max(e[1] for e in ext) / (2 * half_world) * 1.15)
    for label, cs, shd, gun in rows:
        P = np.vstack([c.P for c in cs]) * 1000; lo, hi = P.min(0), P.max(0); ctr = (lo + hi) / 2; k = WORLD_SCALE[gun]
        img = _shot(cs, shd, C.Ortho('right', (0, ctr[1], ctr[2]), half_world / k, (2200, H))); C.caption(img, '%s, right side, same world scale' % label); tiles.append(img)
        tgt = (0, ctr[1], lo[2] + (hi[2] - lo[2]) * .45)
        img = _shot(cs, shd, eye=(np.array(tgt) + np.array([480, 140, 360]) / k), tgt=tgt, size=(1100, 820), fov=34); C.caption(img, label + ', three-quarter'); closes.append(img)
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

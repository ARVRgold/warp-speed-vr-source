"""PALLBEARER (pump12) driver: a new gun, so it writes the base art as well as the painted skin.

    cd ~/ashfall/speed/tools/speed-weapons
    PY=/home/you/miniconda3/envs/gunskins/bin/python
    $PY -m speedfine.pump12 greybox OUT_DIR      # ortho views with datums and the stand-in (M1014) ghost, close-ups, 3/4s, reload states
    $PY -m speedfine.pump12 gbcompare OUT_DIR    # grey box beside UNDERTOW and the M1014 source art at one scale
    $PY -m speedfine.pump12 stats                # triangles, bounds per slot, datum and reach checks
    $PY -m speedfine.pump12 look 2048 1 OUT_DIR  # look-dev bake (work/bake-2048-ss1) + views and close-ups
    $PY -m speedfine.pump12 baseart              # pump12.json / .meshbin / .meta into HandsWeapons (flat-colour base art)
    $PY -m speedfine.pump12 index                # add the pump12 profile row to WeaponSkins/index.json (once; backup first)
    $PY -m speedfine.pump12 final                # 2048 px ss2 bake, back up index.json, install PALLBEARER as pump12's default
    $PY -m speedfine.pump12 evidence             # renders of the INSTALLED skin, reload states, distance, compare sheets
"""
import copy, fcntl, json, os, struct, sys, time, uuid
import numpy as np
from PIL import Image
from . import common as C
from . import pump12_datums as D
from . import pump12_model as M
from .mk18 import ghost_edges
from .cx4 import _plane_cut

PROFILE, SKIN_ID, SKIN_LABEL = 'pump12', 'pallbearer', 'PALLBEARER'
CAMPAIGN = '/home/you/ashfall/campaign/speed/weapons/pump12'
WORK = CAMPAIGN + '/work'
EVID = CAMPAIGN + '/evidence'
GREY = dict(rec=(.30, .31, .33), rec_in=(.12, .12, .13), cavity=(.03, .03, .03), steel=(.62, .62, .64), steel_dark=(.25, .25, .27),
            lacquer=(.10, .10, .11), brass=(.78, .60, .28), plate=(.72, .56, .27), barrel=(.22, .22, .24), tube=(.26, .26, .28), boltsteel=(.55, .55, .57),
            hull=(.40, .10, .12), shellbrass=(.75, .58, .25), src=(.55, .55, .58), src_mag=(.75, .55, .35))
BG = (.36, .38, .42)
PBR_BG = (.30, .32, .36)
FULL = ((0, 0, 170), 640)
TGT_34 = (0, 10, 170)
EYE_34 = (1300, 520, 900)
EYE_34RL = (-1300, 560, -520)
SHOOTER = ((-140, 230, -380), (0, 80, 250))
SIGHT = ((0, 104, -330), (0, 99.5, 754))
WORLD_SCALE = dict(pump12=1.0, m1014=1.0, dt11=1.6)
STEEL, WOOD, BRASS, MAG, BOLT = M.SLOTS


# ------------------------------------------------------------------------------------------------ geometry checks
def pts(ch, parts=None):
    return np.vstack([c.P for c in ch if parts is None or c.part in parts]) * 1000


def offer_seat(ch):
    """R24MagazineClearance.Offer replayed in model mm: the offered magazine's centre below the seat."""
    seat = np.asarray(D.MAG_HOME, float)
    edge = -np.inf
    for slot in (STEEL, WOOD, BRASS):           # every Body/ part's bounds, projected on -y from the seat
        P = pts(ch, {slot}); lo, hi = P.min(0), P.max(0); c = (lo + hi) / 2; e = (hi - lo) / 2
        edge = max(edge, (seat[1] - c[1]) + e[1])
    m = pts(ch, {MAG}); near = -(m.max(0) - m.min(0))[1] / 2
    travel = D.INSERT[1] - D.OFFER[1]
    dist = max(travel, edge - near + 35.0); dist = max(120.0, dist)
    return seat - np.array([0, dist, 0]), dict(edge=edge, near=near, distance=dist)


def check(ch, log=print):
    out = {}
    tris = sum(len(c.T) for c in ch); log('triangles %d (cap 50,000)' % tris); assert tris <= 50000
    for s in M.SLOTS:
        P = pts(ch, {s}); log('%s  %6d tris  x %6.1f..%5.1f  y %6.1f..%5.1f  z %6.1f..%5.1f' % (s, sum(len(c.T) for c in ch if c.part == s), *np.ravel(np.c_[P.min(0), P.max(0)])))
    m = pts(ch, {MAG}); centre = (m.min(0) + m.max(0)) / 2; hgt = np.ptp(m[:, 1])
    log('magazine bounds centre %s (seat %s) off %.3f mm; height %.1f mm (< 35: straight-down feed axis)' % (centre.round(2), D.MAG_HOME, np.linalg.norm(centre - D.MAG_HOME), hgt))
    assert np.linalg.norm(centre - D.MAG_HOME) < .05 and hgt < 35
    # nothing of the body in the magazine's straight-up path below its seat (x within the magazine radius, z in its span)
    body = pts(ch, {STEEL, WOOD, BRASS}); z0, z1 = D.MAG_Z
    sel = body[(body[:, 2] > z0 - .5) & (body[:, 2] < z1 + .5) & (body[:, 1] < D.TUBE_Y + 3)]
    r_at = lambda z: np.where((z < z0 + 10) | (z > z1 - 29), 17.0, 14.2)  # noqa: E731
    gap = np.abs(sel[:, 0]) - r_at(sel[:, 2]) if len(sel) else np.array([np.inf])
    log('body points in the magazine path below the tube axis: %d, smallest side gap %.2f mm (clamp arms)' % (len(sel), gap.min())); assert gap.min() > 0
    offer, info = offer_seat(ch)
    log('offered magazine centre %s (body edge %.1f, magazine half height %.1f, drop %.1f mm); hand rise to the seat %.1f mm (>= %.0f)' % (
        offer.round(1), info['edge'], -info['near'], info['distance'], D.MAG_HOME[1] - offer[1], D.INSERT_RISE))
    for hand in (0, 1):
        approach = np.array([(2 * hand - 1) * 32.0, -12.0, -4.0])
        at_offer = np.asarray(D.OFFER) + approach; at_seat = np.asarray(D.INSERT) + approach
        ok = D.reach_ok(at_offer, D.OFFER, D.OFFER_REACH) and D.reach_ok(at_seat, D.INSERT, D.INSERT_REACH + D.SEAT_ALLOWANCE) and at_seat[1] - at_offer[1] >= D.INSERT_RISE
        racks = [D.reach_ok(np.asarray(D.CHARGING) + approach * .5 - (0, 0, t), np.asarray(D.CHARGING) - (0, 0, t), D.CHARGE_REACH) for t in (0, D.CYCLE, D.MAX_TRAVEL)]
        log('%s hand: offer grab + insert %s; rack grab at rest / 75 / 90 mm %s' % (('left', 'right')[hand], ok, racks)); assert ok and all(racks)
    fore = [c for c in ch if c.part == BOLT and c.name.startswith('fore')]
    q = _plane_cut(fore, 2, D.SUPPORT[2]); q = q[np.abs(q[:, 0]) < 3]
    belly = q[:, 1].min(); log('fore-end at the support z %.0f: y %.1f..%.1f -> belly %.1f mm above the support fist (y %.0f; UNDERTOW 30.4)' % (
        D.SUPPORT[2], belly, q[:, 1].max(), belly - D.SUPPORT[1], D.SUPPORT[1]))
    fz = pts(fore)[:, 2]; nose_front = pts([c for c in ch if c.name.startswith('nose')])[:, 2].max()
    log('fore-end z %.1f..%.1f at rest; rear at 75 mm %.1f, at 90 mm %.1f vs nose collar front %.1f -> clear %.1f mm' % (
        fz.min(), fz.max(), fz.min() - D.CYCLE, fz.min() - D.MAX_TRAVEL, nose_front, fz.min() - D.MAX_TRAVEL - nose_front)); assert fz.min() - D.MAX_TRAVEL > nose_front
    covers = fz.min() - D.MAX_TRAVEL < D.SUPPORT[2] - D.MAX_TRAVEL - 40 and fz.max() > D.SUPPORT[2] + 40
    log('fore-end covers the support point +-40 mm at rest and at full travel: %s' % covers); assert covers
    bolt = pts([c for c in ch if c.name.startswith('bolt')])
    log('bolt z %.1f..%.1f at rest, %.1f..%.1f at 90 mm (receiver rear wall %.0f, port %s)' % (bolt[:, 2].min(), bolt[:, 2].max(), bolt[:, 2].min() - 90,
        bolt[:, 2].max() - 90, M.REAR_WALL[1], M.PORT['z'])); assert bolt[:, 2].min() - 90 > M.REAR_WALL[1]
    bars = pts([c for c in ch if c.name.startswith(('bar+', 'bar-'))])
    log('action bars z %.1f..%.1f at rest, %.1f..%.1f at 90 mm' % (bars[:, 2].min(), bars[:, 2].max(), bars[:, 2].min() - 90, bars[:, 2].max() - 90))
    wood = [c for c in ch if c.part == WOOD]
    q = _plane_cut(wood, 1, D.GLOVE[1]); q = q[(np.abs(q[:, 0]) < 1.5) & (q[:, 2] < 0) & (q[:, 2] > -120)]
    log('backstrap at the glove height y %.1f: z %.1f (glove contact z %.1f)' % (D.GLOVE[1], q[:, 2].min(), D.GLOVE[2]))
    allP = pts(ch); steel = pts(ch, {STEEL})
    front = steel[np.hypot(steel[:, 0], steel[:, 1] - D.BORE_Y) < 13.5][:, 2].max()
    near = allP[(allP[:, 2] > D.MUZZLE[2] + .5) & (np.hypot(allP[:, 0], allP[:, 1] - D.BORE_Y) < 13)]
    log('muzzle face z %.2f (datum %.1f); points ahead of the muzzle near the bore: %d; overall z %.1f..%.1f, y %.1f..%.1f' % (
        front, D.MUZZLE[2], len(near), allP[:, 2].min(), allP[:, 2].max(), allP[:, 1].min(), allP[:, 1].max())); assert abs(front - D.MUZZLE[2]) < .05 and not len(near)
    bead = pts([c for c in ch if c.name.startswith('bead')]); rec_top = M.REC_TOP + 1.4
    log('sight line: receiver top strip y %.1f at the rear, bead top y %.1f at z %.0f (bore y %.0f)' % (rec_top, bead[:, 1].max(), M.BEAD[2], D.BORE_Y))
    return out


# ------------------------------------------------------------------------------------------------ renders
def stand_in():
    return C.source_charts('m1014')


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
        img, _ = render_view(ch, src, name, FULL[0], FULL[1], (2400, 1000) if name in ('right', 'left') else (2400, 560))
        C.caption(img, 'PALLBEARER greybox, %s (cyan: the M1014 stand-in outline; marks: gameplay datums)' % name); img.save(os.path.join(out, 'gb-%s.png' % name))
    for name in ('front', 'rear'):
        img, _ = render_view(ch, src, name, (0, 0, 0), 150, (900, 1100)); C.caption(img, 'greybox, %s' % name); img.save(os.path.join(out, 'gb-%s.png' % name))
    for name, tgt, half, tag in (('right', (0, 40, 60), 170, 'action-r'), ('left', (0, 40, 60), 170, 'action-l'), ('right', (0, -5, -250), 200, 'butt-r'),
                                 ('right', (0, -30, -20), 120, 'grip-r'), ('right', (0, 35, 370), 140, 'fore-r'), ('right', (0, 55, 650), 130, 'front-r')):
        img, _ = render_view(ch, src, name, tgt, half, (1600, 1100), datums=False, ghost=False)
        C.caption(img, 'greybox close-up, %s' % tag); img.save(os.path.join(out, 'gb-zoom-%s.png' % tag))
    for tag, eye, tgt in (('34-fr', EYE_34, TGT_34), ('34-rl', EYE_34RL, TGT_34), ('34-fore', (380, 160, 560), (0, 40, 360)), ('34-front', (300, 120, 900), (0, 55, 640)),
                          ('34-below', (380, -420, 380), (0, 0, 200))):
        q = C.persp(ch, eye, tgt, size=(1800, 1200), fov=34, mode='material', colors=GREY, background=BG)
        C.caption(q, 'greybox, three-quarter %s' % tag); q.save(os.path.join(out, 'gb-%s.png' % tag))
    q = C.persp(ch, SHOOTER[0], SHOOTER[1], size=(1800, 1200), fov=50, mode='material', colors=GREY, background=BG)
    C.caption(q, 'greybox, shooter\'s eye'); q.save(os.path.join(out, 'gb-shooter.png'))
    states = []
    off, body = offered(ch)
    for tag, chs in (('fore-end back 75 mm (cycles)', C.moved(ch, {BOLT}, dz=-D.CYCLE)), ('fore-end back 90 mm (full stroke)', C.moved(ch, {BOLT}, dz=-D.MAX_TRAVEL)),
                     ('magazine out', body), ('magazine offered (game position)', off)):
        for name in ('right', 'left'):
            img, _ = render_view(chs, src, name, (0, -10, 330), 450, (1300, 800), datums=False, ghost=False)
            C.caption(img, '%s, %s' % (tag, name)); states.append(img)
    C.grid_sheet(states, 2, title='PALLBEARER greybox reload states').save(os.path.join(out, 'gb-reload-states.png'))
    check(ch)
    print('wrote', out, '%.1fs' % (time.time() - t0))


def gbcompare(out):
    os.makedirs(out, exist_ok=True); ch = M.build(); tiles = []
    r, rs = C.installed_skin('m1014', 'undertow')
    rows = [('PALLBEARER grey box', ch, dict(mode='material', colors=GREY)), ('M1014 UNDERTOW (installed)', r, dict(mode='pbr', shader=rs)),
            ('M1014 source art (pump12\'s stand-in today)', stand_in(), dict(mode='material', colors=GREY))]
    for label, cs, kw in rows:
        cam = C.Ortho('right', FULL[0], FULL[1], (2200, 900)); img = cam.render(cs, cull=False, supersample=2, background=BG, **kw)
        C.caption(img, label + ', right side, same scale'); tiles.append(img)
    C.grid_sheet(tiles, 1, title='pump12 shape: grey box vs UNDERTOW and the stand-in').save(os.path.join(out, 'gb-compare.png'))


def stats():
    ch = M.build()
    groups = {}
    for c in ch: k = c.name.split('.')[0].split('~')[0]; groups[k] = groups.get(k, 0) + len(c.T)
    print('triangles by prefix:', sorted(groups.items(), key=lambda kv: -kv[1])[:20])
    check(ch)


def do_bake(size=1024, ss=1, log=print):
    from . import pump12_paint as PT
    ch = M.build(); t0 = time.time()
    scale, used = C.atlas.pack(ch, size)
    d = os.path.join(WORK, 'bake-%d-ss%d' % (size, ss)); os.makedirs(d, exist_ok=True)
    res = C.bake.bake(ch, PT.paint, size=size, ss=ss, cache_dir=os.path.join(WORK, 'cache'), ao_groups=PT.AO_GROUPS, log=log)
    C.bake.save(res, os.path.join(d, 'albedo.png'), os.path.join(d, 'surface.png'))
    for c in ch: c.metallic = PT.metallic(c)
    log('baked %d px ss%d: %.2f px/mm (world %.2f), atlas fill %.2f, coverage %.2f, %.0fs -> %s' % (size, ss, scale / 1000, scale / 1000 / D.SCALE, used,
        res['coverage'], time.time() - t0, d))
    return ch, d


CLOSEUPS = [('plate-r', (330, 110, 200), (21, 60, 50), 30), ('plate-l', (-330, 110, 200), (-21, 60, 50), 30),
            ('fore', (300, -40, 520), (0, 35, 370), 30), ('bails', (240, 40, 380), (24, 34, 362), 26), ('stock', (380, 60, -120), (21, 0, -260), 34),
            ('grip', (260, -60, 120), (0, -40, -30), 34), ('front', (220, 110, 820), (0, 55, 660), 28), ('butt', (-260, 60, -620), (0, -5, -420), 30),
            ('port', (260, 150, 260), (15, 70, 110), 26), ('top', (-100, 320, -200), (0, 80, 40), 40)]


def pbr_views(ch, d, out, tag):
    os.makedirs(out, exist_ok=True); sh = C.pbr_shader(os.path.join(d, 'albedo.png'), os.path.join(d, 'surface.png'))
    kw = dict(mode='pbr', shader=sh, background=PBR_BG, supersample=2)
    for name, tgt, half, size in (('right', FULL[0], FULL[1], (2400, 1000)), ('left', FULL[0], FULL[1], (2400, 1000)), ('top', FULL[0], FULL[1], (2400, 560)),
                                  ('right', (0, 60, 50), 120, (1600, 900)), ('left', (0, 60, 50), 120, (1600, 900))):
        C.Ortho(name, tgt, half, size).render(ch, **kw).save(os.path.join(out, '%s-%s-%d.png' % (tag, name, half)))
    C.persp(ch, EYE_34, TGT_34, size=(2200, 1300), fov=34, **kw).save(os.path.join(out, '%s-34.png' % tag))
    C.persp(ch, SHOOTER[0], SHOOTER[1], size=(2000, 1300), fov=50, **kw).save(os.path.join(out, '%s-shooter.png' % tag))
    for key, eye, tgt, fov in CLOSEUPS:
        C.persp(ch, eye, tgt, size=(1800, 1240), fov=fov, **kw).save(os.path.join(out, '%s-z-%s.png' % (tag, key)))
    _distance_sheet(ch, sh, os.path.join(out, '%s-distance.png' % tag), 'PALLBEARER at game distance (look bake)')


GUN_LEN = 1201.0


def _distance_sheet(ch, sh, path, title):
    """Side and three-quarter views resampled to the pixels a Quest 3 gives the 1.2 m gun (about 25 px/degree) at 1.5, 3, 6 and 10 m."""
    kw = dict(mode='pbr', shader=sh, background=PBR_BG, supersample=2)
    W, H = 2400, 1000; gun_px = GUN_LEN / (2 * FULL[1]) * W
    tiles = []
    views = [('right', C.Ortho('right', FULL[0], FULL[1], (W, H)).render(ch, **kw)), ('left', C.Ortho('left', FULL[0], FULL[1], (W, H)).render(ch, **kw)),
             ('three-quarter', C.persp(ch, EYE_34, TGT_34, size=(W, H), fov=30, **kw))]
    for name, big in views:
        for metres in (1.5, 3, 6, 10):
            px = 2 * np.degrees(np.arctan(GUN_LEN / 1000 / 2 / metres)) * 25.0; k = px / gun_px
            small = big.resize((max(1, round(W * k)), max(1, round(H * k))), Image.LANCZOS)
            up = max(1, int(700 / small.width)); img = small.resize((small.width * up, small.height * up), Image.NEAREST)
            canvas = Image.new('RGB', (760, 360), tuple(int(c * 255) for c in PBR_BG)); canvas.paste(img, ((760 - img.width) // 2, (360 - img.height) // 2))
            C.caption(canvas, '%s at %g m (gun %d px, shown %dx)' % (name, metres, round(px), up), 15); tiles.append(canvas)
    C.grid_sheet(tiles, 4, title=title).save(path)


# ------------------------------------------------------------------------------------------------ base art (HandsWeapons)
BASE_PARTS = ['Body', 'Body', 'Body', 'Magazine', 'Bolt']
BASE_MATS = [  # steel, lacquer, brass (flat colours; the painted skin is the default look)
    dict(color=[.16, .17, .18, 1], metallic=.7, roughness=.45), dict(color=[.035, .033, .036, 1], metallic=0, roughness=.3),
    dict(color=[.55, .42, .20, 1], metallic=.85, roughness=.45)]
BASE_MAT_OF_PART = [0, 1, 2, 0, 1]
META_TEXT = 'fileFormatVersion: 2\r\nguid: %s\r\n'


def base_meshes(ch):
    """{slot index: (P m, N, T)} straight from the charts (the base art carries no UVs: flat colours only)."""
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
    for name, data in (('pump12.meshbin', bytes(blob)), ('pump12.json', manifest.encode())):
        path = os.path.join(C.HW, name); tmp = path + '.tmp'; open(tmp, 'wb').write(data); os.replace(tmp, path)
        meta = path + '.meta'
        if not os.path.exists(meta): open(meta, 'w', newline='').write(META_TEXT % uuid.uuid5(uuid.NAMESPACE_URL, 'ashfall-speed/handsweapons/' + name).hex)
        log('%s %d bytes' % (path, len(data)))
    back = C.read_meshbin('pump12')
    for (name, P, T), i in zip(back, range(len(M.SLOTS))):
        wp, _, wt = meshes[i]
        assert np.allclose(P * .001, wp, atol=1e-6) and np.array_equal(T, wt), name
    m = back[3][1]
    log('read back %d parts %s, %d triangles; magazine bounds centre %s mm' % (len(back), [b[0] for b in back], sum(len(b[2]) for b in back),
        ((m.min(0) + m.max(0)) / 2).round(3)))


# ------------------------------------------------------------------------------------------------ index row and install
def index_row():
    parts = [dict(index=i, part=p, offset=[0.0, 0.0, 0.0]) for i, p in enumerate(BASE_PARTS)]
    return dict(id=PROFILE, pack='ShotgunPump12', packColor=[0.25098039215686274, 0.20784313725490197, 0.2], arts=[dict(name='pump12', parts=parts)], turns=[], skins=[])


def add_index_row(log=print):
    """Inserts the pump12 profile (no skins yet) after the last profile, byte-exact for every other row, under the lock."""
    import shutil
    path = os.path.join(C.DEST, 'index.json')
    with open(C.INDEX_LOCK, 'w') as lk:
        fcntl.flock(lk, fcntl.LOCK_EX)
        text = open(path).read(); index = json.loads(text)
        if any(p['id'] == PROFILE for p in index['profiles']): log('pump12 row already present'); return
        bdir = os.path.join(CAMPAIGN, 'backup'); os.makedirs(bdir, exist_ok=True)
        shutil.copy2(path, os.path.join(bdir, 'index.json.%s.bak' % time.strftime('%Y%m%d_%H%M')))
        end = text.rindex(']'); close = text.rindex('}', 0, end)        # the last profile's closing brace
        indent = '  '
        row = json.dumps(index_row(), indent=1).replace('\n', '\n' + indent)
        text2 = text[:close + 1] + ',\n' + indent + row + text[close + 1:]
        new = json.loads(text2)
        assert new['profiles'][:-1] == index['profiles'] and new['profiles'][-1] == index_row() and {k: v for k, v in new.items() if k != 'profiles'} == {k: v for k, v in index.items() if k != 'profiles'}
        t = path + '.tmp'; open(t, 'w', newline='\n').write(text2); os.replace(t, path)
    log('index.json: pump12 row added (%d -> %d bytes)' % (len(text), len(text2)))


def final(log=print):
    import shutil
    ch, d = do_bake(2048, 2, log)
    bdir = os.path.join(CAMPAIGN, 'backup'); os.makedirs(bdir, exist_ok=True)
    shutil.copy2(os.path.join(C.DEST, 'index.json'), os.path.join(bdir, 'index.json.%s.bak' % time.strftime('%Y%m%d_%H%M')))
    entry, st = C.install_skin(PROFILE, M, ch, d, SKIN_ID, SKIN_LABEL, first=True, log=log)
    log('installed %s: %d triangles, %d vertices, slots %s' % (entry['file'], st['triangles'], st['vertices'], st['slots']))
    readback(log)
    return ch, d


def readback(log=print):
    """Reads the installed files back: index entry, metas, skinbin slots, PNG sizes and CRCs, ASTC and proxy records."""
    index = json.load(open(os.path.join(C.DEST, 'index.json'))); row = [p for p in index['profiles'] if p['id'] == PROFILE][0]
    entry = row['skins'][0]; assert (entry['id'], entry['label']) == (SKIN_ID, SKIN_LABEL)
    for k, suf in (('file', '.skinbin'), ('albedo', '-albedo.png'), ('surface', '-surface.png'), ('astc', '.r26t'), ('proxy', '-proxy.r26t')):
        name = entry[k]; assert name == 'pump12-pallbearer' + suf, name
        meta = open(os.path.join(C.DEST, name + '.meta')).read(); assert 'guid: %s' % C._guid(name) in meta, name
    slots = C.read_skinbin(os.path.join(C.DEST, entry['file']))
    assert set(slots) == {('pump12', i) for i in range(5)}, sorted(slots)
    for k, s in sorted(slots.items()):
        assert len(s['T']) and s['T'].max() < len(s['P']) and np.isfinite(s['P']).all() and s['UV'].min() >= 0 and s['UV'].max() <= 1, k
    for field, crc in zip(('albedo', 'surface'), entry['crc']):
        p = os.path.join(C.DEST, entry[field])
        with Image.open(p) as im: assert im.size == (2048, 2048), im.size
        assert C.texpack.crc32_file(p) == crc
    for key, size in (('astc', 2048), ('proxy', 64)):
        recs = C.texpack.read(os.path.join(C.DEST, entry[key])); assert len(recs) == 2 and all(r['width'] == size for r in recs) and [r['crc'] for r in recs] == entry['crc']
    log('readback OK: %s, %d slots (%s triangles), 2048 px PNGs with matching CRCs, ASTC + proxy records' % (
        entry['file'], len(slots), sum(len(s['T']) for s in slots.values())))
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
    big = (2800, 1170)
    save(_shot(ch, sh, C.Ortho('right', FULL[0], FULL[1], big)), 'pallbearer-right.png', 'PUMP12 PALLBEARER, right side (installed skin, read back from WeaponSkins)')
    save(_shot(ch, sh, C.Ortho('left', FULL[0], FULL[1], big)), 'pallbearer-left.png', 'PALLBEARER, left side')
    save(_shot(ch, sh, C.Ortho('top', FULL[0], FULL[1], (2800, 650))), 'pallbearer-top.png', 'PALLBEARER, top')
    save(_shot(ch, sh, eye=EYE_34, tgt=TGT_34, size=(2400, 1500), fov=34), 'pallbearer-34.png', 'PALLBEARER, three-quarter front right')
    save(_shot(ch, sh, eye=EYE_34RL, tgt=TGT_34, size=(2400, 1500), fov=34), 'pallbearer-34-rear-left.png', 'PALLBEARER, three-quarter rear left')
    save(_shot(ch, sh, eye=SHOOTER[0], tgt=SHOOTER[1], size=(2400, 1500), fov=50), 'pallbearer-shooter.png', 'PALLBEARER, the shooter\'s view (behind and above, left)')
    save(_shot(ch, sh, eye=SIGHT[0], tgt=SIGHT[1], size=(1800, 1400), fov=22), 'pallbearer-sightpicture.png', 'sight picture along the rib to the brass bead')
    save(_shot(ch, sh, C.Ortho('right', (0, 60, 50), 120, (2000, 1120))), 'pallbearer-relief-right.png', 'relief close-up, right escutcheon plate (1:1 at 8 px/mm)')
    save(_shot(ch, sh, C.Ortho('left', (0, 60, 50), 120, (2000, 1120))), 'pallbearer-relief-left.png', 'relief close-up, left escutcheon plate')
    save(_shot(ch, sh, C.Ortho('right', (0, 0, -250), 200, (1800, 1240))), 'pallbearer-stock-right.png', 'stock, right: comb, wrist, pitched butt; coffin lid edged with studs; brass cartouche')
    save(_shot(ch, sh, C.Ortho('left', (0, 0, -250), 200, (1800, 1240))), 'pallbearer-stock-left.png', 'stock, left')
    save(_shot(ch, sh, C.Ortho('right', (0, M.CART_C[1], M.CART_C[0]), 75, (1800, 1000))), 'pallbearer-cartouche.png',
         'stock cartouche, right (1:1 at 12 px/mm): lilies and thorned briar, rubbed bright, blank of any inscription')
    save(_shot(ch, sh, C.Ortho('right', (0, 35, 374), 110, (1800, 1000))), 'pallbearer-fore-briar.png', 'fore-end, right: carved briar winding under the turned coffin handles')
    for key, eye, tgt, fov in CLOSEUPS:
        save(_shot(ch, sh, eye=eye, tgt=tgt, size=(1800, 1240), fov=fov), 'pallbearer-z-%s.png' % key, 'close-up: %s' % key)
    tiles = []
    off, body = offered(ch)
    for tag, cs in (('at rest (fore-end forward)', ch), ('fore-end back 75 mm: the action cycles', C.moved(ch, {BOLT}, dz=-D.CYCLE)),
                    ('fore-end back 90 mm (full stroke)', C.moved(ch, {BOLT}, dz=-D.MAX_TRAVEL)), ('magazine out (ejected)', body)):
        for view_name in ('right', 'left'):
            img = _shot(cs, sh, C.Ortho(view_name, (0, 0, 330), 460, (1300, 760))); C.caption(img, '%s, %s' % (tag, view_name)); tiles.append(img)
    img = _shot(off, sh, C.Ortho('right', (0, -40, 400), 480, (1300, 760))); C.caption(img, 'magazine offered where the game puts it (straight below the seat)'); tiles.append(img)
    mid = [c for c in body] + C.moved([c for c in ch if c.part == MAG], {MAG}, dy=-55.0)
    img = _shot(mid, sh, eye=(320, -160, 820), tgt=(0, 20, 600), size=(1300, 760), fov=30); C.caption(img, 'shell insert: the front tube pushed up into the clamp'); tiles.append(img)
    img = _shot(C.moved(ch, {BOLT}, dz=-D.MAX_TRAVEL), sh, eye=(260, 150, 300), tgt=(10, 65, 130), size=(1300, 760), fov=30)
    C.caption(img, 'fore-end back 90 mm: open port, shell on the lifter'); tiles.append(img)
    loose = [c for c in ch if c.part == MAG]
    img = _shot(loose, sh, eye=(260, 90, 760), tgt=(0, 47, 608), size=(1300, 760), fov=34); C.caption(img, 'the loose front tube (magazine)'); tiles.append(img)
    C.grid_sheet(tiles, 2, title='PALLBEARER pump stroke and reload states (installed skin)').save(os.path.join(out, 'pallbearer-reload-states.png'))
    log(os.path.join(out, 'pallbearer-reload-states.png'))
    _distance_sheet(ch, sh, os.path.join(out, 'pallbearer-distance.png'), 'PALLBEARER at game distance (installed skin, Quest 3 pixels)')
    log(os.path.join(out, 'pallbearer-distance.png'))
    check(M.build(), log)       # geometry checks on the built model (installed charts carry slot names only)
    compare(ch, sh, log)
    log('evidence %.0fs' % (time.time() - t0))


def compare(ch, sh, log=print):
    rows = [('PUMP12 PALLBEARER (new gun)', ch, sh, 'pump12')]
    for gun, skin, label in (('m1014', 'undertow', 'M1014 UNDERTOW (the stand-in it replaces)'), ('dt11', 'heirloom', 'DT-11 Heirloom (reference)')):
        r, rs = C.installed_skin(gun, skin); rows.append((label, r, rs, gun))
    tiles = []; closes = []
    half_world = max(np.ptp(np.vstack([c.P for c in cs])[:, 2]) * 1000 * WORLD_SCALE[g] for _, cs, _, g in rows) * .53
    for label, cs, shd, gun in rows:
        P = np.vstack([c.P for c in cs]) * 1000; lo, hi = P.min(0), P.max(0); ctr = (lo + hi) / 2; k = WORLD_SCALE[gun]
        img = _shot(cs, shd, C.Ortho('right', (0, ctr[1], ctr[2]), half_world / k, (2200, 720))); C.caption(img, '%s, right side, same world scale' % label); tiles.append(img)
        tgt = {'pump12': (0, 40, 60), 'm1014': (0, 40, 60)}.get(gun, (0, ctr[1], lo[2] + (hi[2] - lo[2]) * .3))
        img = _shot(cs, shd, eye=(np.array(tgt) + np.array([420, 120, 300]) / k), tgt=tgt, size=(1100, 820), fov=30); C.caption(img, label + ', three-quarter close-up'); closes.append(img)
    C.grid_sheet(tiles, 1, title='Same lights, same world scale').save(os.path.join(EVID, 'compare-side.png')); log(os.path.join(EVID, 'compare-side.png'))
    C.grid_sheet(closes, 3, title='Close-ups, same lights').save(os.path.join(EVID, 'compare-closeups.png')); log(os.path.join(EVID, 'compare-closeups.png'))


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'greybox': greybox(sys.argv[2])
    elif cmd == 'gbcompare': gbcompare(sys.argv[2])
    elif cmd == 'stats': stats()
    elif cmd == 'baseart': baseart()
    elif cmd == 'index': add_index_row()
    elif cmd == 'final': final()
    elif cmd == 'readback': readback()
    elif cmd == 'evidence': evidence()
    elif cmd == 'look':
        size, ss = int(sys.argv[2]), int(sys.argv[3]); ch, d = do_bake(size, ss); pbr_views(ch, d, sys.argv[4], 'look')
    else: raise SystemExit(__doc__)

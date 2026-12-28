"""CALLIOPE (gl40) driver: a new gun, so it writes the base art as well as the painted skin (from lever.py).

    cd ~/ashfall/speed/tools/speed-weapons
    PY=/home/you/miniconda3/envs/gunskins/bin/python
    $PY -m speedfine.gl40 greybox OUT_DIR      # ortho views with datums, 3/4s, break-open and round states
    $PY -m speedfine.gl40 stats                # triangles, bounds per slot, datum, feed axis, swing and reach checks
    $PY -m speedfine.gl40 look 2048 1 OUT_DIR  # look-dev bake (work/bake-2048-ss1) + views and close-ups
    $PY -m speedfine.gl40 baseart              # gl40.json / .meshbin / .meta into HandsWeapons (flat-color base art)
    $PY -m speedfine.gl40 index                # add the gl40 profile row to WeaponSkins/index.json (once; backup first)
    $PY -m speedfine.gl40 final                # 2048 px ss2 bake, back up index.json, install CALLIOPE as gl40's default
    $PY -m speedfine.gl40 evidence             # renders of the INSTALLED skin, break-open states, distance, compare sheets
"""
import copy, fcntl, json, os, shutil, struct, sys, time, uuid
import numpy as np
from PIL import Image
from . import common as C
from . import gl40_datums as D
from . import gl40_model as M
from .cx4 import _plane_cut
from .mp5 import feed_axis

PROFILE, SKIN_ID, SKIN_LABEL = 'gl40', 'calliope', 'CALLIOPE'
CAMPAIGN = '/home/you/ashfall/campaign/speed/weapons/gl40'
WORK = CAMPAIGN + '/work'
EVID = CAMPAIGN + '/evidence'
GREY = dict(iron=(.13, .13, .14), brass=(.72, .52, .22), pipe=(.80, .60, .28), steel=(.40, .40, .42), rivet=(.60, .44, .20), gauge=(.86, .82, .70), redpaint=(.55, .08, .07),
            griplacq=(.38, .06, .06), lacquer=(.50, .08, .07), scroll=(.62, .42, .14), petal=(.62, .12, .10), hornin=(.66, .48, .20), leather=(.16, .10, .07),
            bore=(.10, .10, .11), dark=(.02, .02, .02), bead=(.90, .86, .74), round=(.74, .55, .25))
BG = (.36, .38, .42)
PBR_BG = (.30, .32, .36)
FULL = ((0, -10, 147), 520)
TGT_34 = (0, 0, 150)
EYE_34 = (1050, 470, 1000)
EYE_34RL = (-1100, 520, -500)
SHOOTER = ((-110, 250, -540), (0, 60, 200))
SIGHT = ((0, D.SIGHT_Y + .6, -340), (0, D.SIGHT_Y, D.FRONT_SIGHT[2]))
WORLD_SCALE = dict(gl40=1.0, smaw=1.6, pump12=1.0, awp=1.0)
BODY, BARREL, DRUM, MAG, BOLT = M.SLOTS
MOVING = (BARREL, DRUM, MAG, BOLT)
GUN_LEN = 948.0


def pts(ch, parts=None):
    return np.vstack([c.P for c in ch if parts is None or c.part in parts]) * 1000


def named(ch, *prefixes):
    return [c for c in ch if c.name.startswith(prefixes)]


# ------------------------------------------------------------------------------------------------ the break action poses
def posed(charts, deg, keep=None, spin=0.0):
    """Copies with everything but the body tipped by deg about the pivot (R27HandsWeapons.PresentGl40Break replayed); spin turns
    the whistle ring about the bore first."""
    out = []; a, b = np.radians(deg), np.radians(spin)
    Rt = np.array([[1, 0, 0], [0, np.cos(a), -np.sin(a)], [0, np.sin(a), np.cos(a)]]); Rs = np.array([[np.cos(b), -np.sin(b), 0], [np.sin(b), np.cos(b), 0], [0, 0, 1]])
    for c in charts:
        if c.part not in MOVING or (not deg and not spin): out.append(c); continue
        R = Rt; P = c.P * 1000
        if c.part == DRUM and spin: P = (P - [0, D.BORE_Y, 0]) @ Rs.T + [0, D.BORE_Y, 0]; R = Rt @ Rs
        d = copy.copy(c); d.P = D.tip(P, deg) * .001; d.N = c.N @ R.T
        if getattr(c, 'T4', None) is not None:
            T4 = np.array(c.T4, float); T4[:, :3] = T4[:, :3] @ R.T; d.T4 = T4
        out.append(d)
    if keep is not None: keep.extend(out)
    return out


def offer_seat(ch):
    """R24MagazineClearance.Offer replayed in model mm: the offered round's centre below the seat."""
    seat = np.asarray(D.MAG_HOME, float); edge = -np.inf
    for slot in (BODY,):
        P = pts(ch, {slot}); lo, hi = P.min(0), P.max(0); c = (lo + hi) / 2; e = (hi - lo) / 2
        edge = max(edge, (seat[1] - c[1]) + e[1])
    m = pts(ch, {MAG}); near = -(m.max(0) - m.min(0))[1] / 2
    travel = D.INSERT[1] - D.OFFER[1]
    dist = max(120.0, max(travel, edge - near + 35.0))
    return seat - np.array([0, dist, 0]), dict(edge=edge, near=near, distance=dist)


def swing_check(ch, log=print):
    """Through 0..OPEN_DEG no barrel, ring or breech vertex may enter a fixed solid: the boiler (a cylinder), the frame and fork
    plates, the guard, or the glove of the grip hand."""
    ok = True
    solids = [('boiler', lambda p: (p[:, 2] < M.FLANGE_Z[1] - .05) & (np.hypot(p[:, 0], p[:, 1] - D.BORE_Y) < M.BOIL_R + 4.5)),
              ('frame', lambda p: (np.abs(p[:, 0]) < 17.5) & (p[:, 1] < 2) & (p[:, 1] > -22) & (p[:, 2] < 105.5) & (p[:, 2] > -70)),
              ('fork arms', lambda p: (np.abs(p[:, 0]) < 17.4) & (np.abs(p[:, 0]) > 10.85) & (p[:, 2] > 100) & ((p[:, 2] < D.PIVOT[2]) & (np.abs(p[:, 1] - D.PIVOT[1]) < 11.6) | (np.hypot(p[:, 2] - D.PIVOT[2], p[:, 1] - D.PIVOT[1]) < 11.6))),
              ('fork floor', lambda p: (np.abs(p[:, 0]) < 11) & (p[:, 2] > 100) & (p[:, 2] < 146) & (p[:, 1] > -21) & (p[:, 1] < -17)),
              ('guard', lambda p: (np.abs(p[:, 0]) < 6.5) & (p[:, 1] < -8) & (p[:, 1] > -59) & (p[:, 2] < 86) & (p[:, 2] > 12))]
    for deg in np.linspace(0, D.OPEN_DEG, 15):
        for part in (BARREL, DRUM, BOLT):
            for c in ch:
                if c.part != part or c.name.startswith(('hook', 'lump')) and deg == 0: continue
                p = D.tip(c.P * 1000, deg)
                for nm, f in solids:
                    n = int(f(p).sum())
                    if n: ok = False; log('  swing %4.1f deg: %d vertices of %s inside the %s' % (deg, n, c.name, nm))
    log('barrel swing 0..%.0f deg against boiler, frame, fork, floor and guard: %s' % (D.OPEN_DEG, 'clear' if ok else 'COLLIDES')); return ok


def check(ch, log=print):
    tris = sum(len(c.T) for c in ch); log('triangles %d (cap 35,000)' % tris); assert tris <= 35000
    for s in M.SLOTS:
        P = pts(ch, {s}); log('%s  %6d tris  x %6.1f..%5.1f  y %6.1f..%5.1f  z %6.1f..%6.1f' % (s, sum(len(c.T) for c in ch if c.part == s), *np.ravel(np.c_[P.min(0), P.max(0)])))
    m = pts(ch, {MAG}); centre = (m.min(0) + m.max(0)) / 2; axis = feed_axis([c for c in ch if c.part == MAG])
    log('round bounds centre %s (seat %s) off %.3f mm; height %.1f mm; feed axis %s' % (centre.round(2), D.MAG_HOME, np.linalg.norm(centre - D.MAG_HOME), np.ptp(m[:, 1]), np.round(axis, 4)))
    assert np.linalg.norm(centre - D.MAG_HOME) < .05 and abs(axis[0]) < .01 and abs(axis[2]) < .03
    rad = np.hypot(m[:, 0], m[:, 1] - D.BORE_Y).max(); log('round radius %.1f in a chamber of %.1f; rear %.1f, breech face %.1f' % (rad, M.BORE_R, m[:, 2].min(), M.FLANGE_Z[1])); assert rad < M.BORE_R and m[:, 2].min() > M.FLANGE_Z[1]
    offer, info = offer_seat(ch); travel = D.INSERT[1] - D.OFFER[1]
    log('offered round centre %s (drop %.1f mm; the logical offer is %.0f mm down; body edge %.1f)' % (offer.round(1), info['distance'], travel, info['edge']))
    assert abs(info['distance'] - travel) < .5, 'the body reaches so low that the game would show the round below its logical offer'
    for hand in (0, 1):
        approach = np.array([(2 * hand - 1) * 40.0, -12.0, -4.0]); at_offer = np.asarray(D.OFFER) + approach; at_seat = np.asarray(D.INSERT) + approach
        ok = D.reach_ok(at_offer, D.OFFER, D.OFFER_REACH) and D.reach_ok(at_seat, D.INSERT, D.INSERT_REACH + D.SEAT_ALLOWANCE) and np.linalg.norm(at_seat - at_offer) >= D.CARRY_MIN
        opened = D.tip(D.CHARGING, D.OPEN_DEG); grabs = [D.reach_ok(np.asarray(D.CHARGING) + approach * .5, D.CHARGING, D.CHARGE_REACH), D.reach_ok(opened + approach * .5, D.CHARGING, D.CHARGE_REACH)]
        log('%s hand: offer grab + insert %s; barrel grab closed / tipped %s' % (('left', 'right')[hand], ok, grabs)); assert ok and all(grabs)
    q = D.tip(D.CHARGING, D.OPEN_DEG); mz = D.tip(D.MUZZLE, D.OPEN_DEG)
    log('open %.0f deg: the hand point moves to %s (down %.0f mm), muzzle to %s' % (D.OPEN_DEG, q.round(1), D.CHARGING[1] - q[1], mz.round(1)))
    br = D.tip(pts(named(ch, 'breech')), D.OPEN_DEG); log('open breech ring centre %s: %.0f mm above the boiler top' % (br.mean(0).round(1), br[:, 1].mean() - D.BORE_Y - M.BOIL_R))
    assert swing_check(ch, log)
    allP = pts(ch); fwd = allP[:, 2].max(); near = allP[(allP[:, 2] > D.MUZZLE[2] + .1)]
    log('muzzle: horn tips z %.2f (datum %.1f), points ahead %d; overall x %.1f..%.1f y %.1f..%.1f z %.1f..%.1f (length %.0f mm)' % (fwd, D.MUZZLE[2], len(near), *np.ravel(np.c_[allP.min(0), allP.max(0)]), np.ptp(allP[:, 2])))
    assert abs(fwd - D.MUZZLE[2]) < .3 and not len(near)
    sl = named(ch, 'sleeve'); qz = _plane_cut(sl, 2, D.SUPPORT[2]); q2 = qz[np.abs(qz[:, 0]) < 3]
    log('sleeve at the support z %.0f: belly y %.1f (%.1f mm above the fist anchor; pump12 28.5), width %.1f' % (D.SUPPORT[2], q2[:, 1].min(), q2[:, 1].min() - D.SUPPORT[1], np.ptp(qz[:, 0])))
    ring = pts(ch, {DRUM}); log('ring lowest y %.1f, front z %.1f (sleeve from %.0f): %.0f mm of clear tube for the hand' % (ring[:, 1].min(), ring[:, 2].max(), M.SLEEVE_Z[0], D.SUPPORT[2] - ring[:, 2].max()))
    leaf = pts(named(ch, 'rs.leaf')); lz = leaf[(np.abs(leaf[:, 0]) < .5) & (leaf[:, 1] > 95)]; bead = pts(named(ch, 'fs.bead')); notch = lz[:, 1].max() if len(lz) else np.nan
    log('sight line y %.1f: rear notch y %.2f at z %.1f; front bead top y %.2f at z %.1f' % (D.SIGHT_Y, notch, D.REAR_SIGHT[2], bead[:, 1].max(), D.FRONT_SIGHT[2]))
    assert abs(bead[:, 1].max() - D.SIGHT_Y) < .05 and abs(notch - D.SIGHT_Y) < .6
    blk = allP[(allP[:, 2] > D.REAR_SIGHT[2] + 4) & (allP[:, 2] < D.FRONT_SIGHT[2] - 8) & (np.abs(allP[:, 0]) < 10) & (allP[:, 1] > D.SIGHT_Y - 5)]
    log('points within 5 mm under the sight line between the sights: %d %s' % (len(blk), blk.max(0).round(1) if len(blk) else '')); assert not len(blk)


# ------------------------------------------------------------------------------------------------ renders
def render_view(ch, name, tgt, half, size, datums=True):
    cam = C.Ortho(name, tgt, half, size)
    img = cam.render(ch, mode='material', colors=GREY, cull=True, supersample=2, background=BG)
    if datums: C.overlay_datums(img, cam, D.datum_list(), grid=50 if half > 150 else 10)
    return img, cam


def offered(ch):
    seat_offer, _ = offer_seat(ch)
    body = posed([c for c in ch if c.part != MAG], D.OPEN_DEG)
    return body + C.moved([c for c in ch if c.part == MAG], {MAG}, dy=seat_offer[1] - D.MAG_HOME[1]), body


def greybox(out):
    os.makedirs(out, exist_ok=True); t0 = time.time(); ch = M.build(); keep = []
    print('charts %d, triangles %d' % (len(ch), sum(len(c.T) for c in ch)))
    for name in ('right', 'left', 'top', 'bottom'):
        img, _ = render_view(ch, name, FULL[0], FULL[1], (2600, 1000) if name in ('right', 'left') else (2600, 600))
        C.caption(img, 'CALLIOPE greybox, %s (marks: gameplay datums)' % name); img.save(os.path.join(out, 'gb-%s.png' % name))
    for name in ('front', 'rear'):
        img, _ = render_view(ch, name, (0, 0, 0), 140, (1000, 1100)); C.caption(img, 'greybox, %s' % name); img.save(os.path.join(out, 'gb-%s.png' % name))
    for tag, eye, tgt, fov in (('34-fr', EYE_34, TGT_34, 34), ('34-rl', EYE_34RL, TGT_34, 34), ('34-ring', (420, 200, 520), (0, 25, 200), 34), ('34-horn', (260, 160, 900), (0, 30, 560), 30),
                               ('34-boiler', (-380, 200, 260), (0, 20, 0), 34), ('34-stock', (-420, 120, -460), (0, 0, -180), 34), ('shooter', SHOOTER[0], SHOOTER[1], 50), ('sight', SIGHT[0], SIGHT[1], 24)):
        q = C.persp(ch, eye, tgt, size=(1800, 1200), fov=fov, mode='material', colors=GREY, background=BG); C.caption(q, 'greybox, %s' % tag); q.save(os.path.join(out, 'gb-%s.png' % tag))
    states = []; off, body = offered(ch)
    for tag, chs in (('closed', ch), ('half open', posed(ch, D.OPEN_DEG / 2, keep)), ('open, spent round still in', posed(ch, D.OPEN_DEG, keep)), ('open, round offered (game position)', off)):
        for name in ('right', 'left'):
            img, _ = render_view(chs, name, (0, -60, 160), 420, (1300, 900), datums=False); C.caption(img, '%s, %s' % (tag, name)); states.append(img)
    C.grid_sheet(states, 2, title='CALLIOPE greybox break-open and round states').save(os.path.join(out, 'gb-reload-states.png'))
    check(ch); print('wrote', out, '%.1fs' % (time.time() - t0))


def stats():
    ch = M.build(); groups = {}
    for c in ch: k = c.name.split('.')[0].split('~')[0]; groups[k] = groups.get(k, 0) + len(c.T)
    print('triangles by prefix:', sorted(groups.items(), key=lambda kv: -kv[1])[:20])
    check(ch)


def do_bake(size=1024, ss=1, log=print):
    from . import gl40_paint as PT
    ch = M.build(); t0 = time.time()
    scale, used = C.atlas.pack(ch, size)
    d = os.path.join(WORK, 'bake-%d-ss%d' % (size, ss)); os.makedirs(d, exist_ok=True)
    res = C.bake.bake(ch, PT.paint, size=size, ss=ss, cache_dir=os.path.join(WORK, 'cache'), ao_groups=PT.AO_GROUPS, log=log)
    C.bake.save(res, os.path.join(d, 'albedo.png'), os.path.join(d, 'surface.png'))
    for c in ch: c.metallic = PT.metallic(c)
    log('baked %d px ss%d: %.2f px/mm (world %.2f), atlas fill %.2f, coverage %.2f, %.0fs -> %s' % (size, ss, scale / 1000, scale / 1000 / D.SCALE, used,
        res['coverage'], time.time() - t0, d))
    return ch, d


CLOSEUPS = [('ring', (330, 170, 430), (0, 30, 225), 30), ('ring-l', (-330, 150, 430), (0, 30, 225), 30), ('ring-rear', (260, 160, -20), (0, 40, 200), 34), ('horn', (230, 130, 860), (0, 30, 570), 26),
            ('horn-side', (330, 60, 560), (0, 30, 550), 28), ('boiler-r', (330, 90, 60), (10, 32, 10), 32), ('boiler-l', (-330, 90, 60), (-10, 32, 10), 32), ('gauge', (-190, 60, 80), (-40, 38, 52), 24),
            ('dome', (170, 190, -150), (0, 70, 10), 30), ('stock-r', (430, 20, -170), (14, 2, -200), 34), ('stock-l', (-430, 20, -170), (-14, 2, -200), 34), ('grip', (260, -40, 60), (0, -50, 10), 34),
            ('volute', (230, 0, -90), (14, -5, -120), 26), ('sleeve', (260, 60, 440), (0, 30, 370), 28), ('butt', (-260, 60, -560), (0, 0, -290), 30), ('top', (-60, 420, 60), (0, 50, 130), 40)]


def pbr_views(ch, d, out, tag):
    os.makedirs(out, exist_ok=True); sh = C.pbr_shader(os.path.join(d, 'albedo.png'), os.path.join(d, 'surface.png'))
    kw = dict(mode='pbr', shader=sh, background=PBR_BG, supersample=2)
    for name, tgt, half, size in (('right', FULL[0], FULL[1], (2600, 1000)), ('left', FULL[0], FULL[1], (2600, 1200)), ('top', FULL[0], FULL[1], (2600, 600)),
                                  ('right', (0, 20, 190), 150, (1800, 1200)), ('left', (0, 20, 0), 150, (1800, 1200))):
        C.Ortho(name, tgt, half, size).render(ch, **kw).save(os.path.join(out, '%s-%s-%d.png' % (tag, name, half)))
    C.persp(ch, EYE_34, TGT_34, size=(2200, 1500), fov=34, **kw).save(os.path.join(out, '%s-34.png' % tag))
    C.persp(ch, SHOOTER[0], SHOOTER[1], size=(2000, 1300), fov=50, **kw).save(os.path.join(out, '%s-shooter.png' % tag))
    for key, eye, tgt, fov in CLOSEUPS:
        C.persp(ch, eye, tgt, size=(1800, 1240), fov=fov, **kw).save(os.path.join(out, '%s-z-%s.png' % (tag, key)))
    _distance_sheet(ch, sh, os.path.join(out, '%s-distance.png' % tag), 'CALLIOPE at game distance (look bake)')


def _distance_sheet(ch, sh, path, title):
    """Side and three-quarter views resampled to the pixels a Quest 3 gives the 0.95 m gun (about 25 px/degree) at 1.5, 3, 6 and 10 m."""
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
BASE_PARTS = ['Body', 'Barrel', 'Barrel/Drum', 'Magazine', 'Bolt']
BASE_MATS = [  # black iron, brass, dark steel (flat colors; the painted skin is the default look)
    dict(color=[.05, .05, .055, 1], metallic=.3, roughness=.5), dict(color=[.62, .42, .16, 1], metallic=.8, roughness=.35),
    dict(color=[.20, .20, .21, 1], metallic=.6, roughness=.4)]
BASE_MAT_OF_PART = [0, 0, 1, 1, 1]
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
    for name, data in (('gl40.meshbin', bytes(blob)), ('gl40.json', manifest.encode())):
        path = os.path.join(C.HW, name); tmp = path + '.tmp'; open(tmp, 'wb').write(data); os.replace(tmp, path)
        meta = path + '.meta'
        if not os.path.exists(meta): open(meta, 'w', newline='').write(META_TEXT % uuid.uuid5(uuid.NAMESPACE_URL, 'ashfall-speed/handsweapons/' + name).hex)
        log('%s %d bytes' % (path, len(data)))
    back = C.read_meshbin('gl40')
    for (name, P, T), i in zip(back, range(len(M.SLOTS))):
        wp, _, wt = meshes[i]
        assert np.allclose(P * .001, wp, atol=1e-6) and np.array_equal(T, wt), name
    m = back[3][1]
    log('read back %d parts %s, %d triangles; magazine bounds centre %s mm' % (len(back), [b[0] for b in back], sum(len(b[2]) for b in back),
        ((m.min(0) + m.max(0)) / 2).round(3)))


# ------------------------------------------------------------------------------------------------ index row and install
def index_row():
    parts = [dict(index=i, part=p, offset=[0.0, 0.0, 0.0]) for i, p in enumerate(BASE_PARTS)]
    return dict(id=PROFILE, pack='RocketLauncherGL40', packColor=[0.25098039215686274, 0.20784313725490197, 0.2], arts=[dict(name='gl40', parts=parts)], turns=[], skins=[])


def add_index_row(log=print):
    """Appends the gl40 profile (no skins yet) after the last profile, byte-exact for every other row, under the lock."""
    path = os.path.join(C.DEST, 'index.json')
    with open(C.INDEX_LOCK, 'w') as lk:
        fcntl.flock(lk, fcntl.LOCK_EX)
        text = open(path).read(); index = json.loads(text)
        if any(p['id'] == PROFILE for p in index['profiles']): log('gl40 row already present'); return
        bdir = os.path.join(CAMPAIGN, 'backup'); os.makedirs(bdir, exist_ok=True)
        shutil.copy2(path, os.path.join(bdir, 'index.json.%s.bak' % time.strftime('%Y%m%d_%H%M')))
        end = text.rindex(']'); close = text.rindex('}', 0, end)
        indent = '  '
        row = json.dumps(index_row(), indent=1).replace('\n', '\n' + indent)
        text2 = text[:close + 1] + ',\n' + indent + row + text[close + 1:]
        new = json.loads(text2)
        assert new['profiles'][:-1] == index['profiles'] and new['profiles'][-1] == index_row() and {k: v for k, v in new.items() if k != 'profiles'} == {k: v for k, v in index.items() if k != 'profiles'}
        t = path + '.tmp'; open(t, 'w', newline='\n').write(text2); os.replace(t, path)
    log('index.json: gl40 row added (%d -> %d bytes)' % (len(text), len(text2)))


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
        name = entry[k]; assert name == 'gl40-calliope' + suf, name
        meta = open(os.path.join(C.DEST, name + '.meta')).read(); assert 'guid: %s' % C._guid(name) in meta, name
    slots = C.read_skinbin(os.path.join(C.DEST, entry['file']))
    assert set(slots) == {('gl40', i) for i in range(5)}, sorted(slots)
    for k, s in sorted(slots.items()):
        assert len(s['T']) and s['T'].max() < len(s['P']) and np.isfinite(s['P']).all() and s['UV'].min() >= 0 and s['UV'].max() <= 1, k
    for field, crc in zip(('albedo', 'surface'), entry['crc']):
        p = os.path.join(C.DEST, entry[field])
        with Image.open(p) as im: assert im.size == (2048, 2048), im.size
        assert C.texpack.crc32_file(p) == crc
    for key, size in (('astc', 2048), ('proxy', 64)):
        recs = C.texpack.read(os.path.join(C.DEST, entry[key])); assert len(recs) == 2 and all(r['width'] == size for r in recs) and [r['crc'] for r in recs] == entry['crc']
    m = slots[('gl40', 3)]['P'] * 1000; mc = (m.min(0) + m.max(0)) / 2
    log('readback OK: %s, %d slots (%s triangles), 2048 px PNGs with matching CRCs, ASTC + proxy records; installed round bounds centre %s' % (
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
    big = (3000, 1150)
    for v in ('right', 'left'): save(_shot(ch, sh, C.Ortho(v, FULL[0], FULL[1], big)), 'calliope-%s.png' % v, 'GL40 CALLIOPE, %s side (installed skin, read back from WeaponSkins)' % v)
    save(_shot(ch, sh, C.Ortho('top', FULL[0], FULL[1], (3000, 700))), 'calliope-top.png', 'CALLIOPE, top')
    save(_shot(ch, sh, eye=EYE_34, tgt=TGT_34, size=(2400, 1600), fov=34), 'calliope-34.png', 'CALLIOPE, three-quarter front right')
    save(_shot(ch, sh, eye=EYE_34RL, tgt=TGT_34, size=(2400, 1600), fov=34), 'calliope-34-rear-left.png', 'CALLIOPE, three-quarter rear left')
    save(_shot(ch, sh, eye=SHOOTER[0], tgt=SHOOTER[1], size=(2400, 1500), fov=50), 'calliope-shooter.png', 'CALLIOPE, the shooter\'s view (behind and above, left)')
    save(_shot(ch, sh, eye=SIGHT[0], tgt=SIGHT[1], size=(1800, 1400), fov=24), 'calliope-sightpicture.png', 'sight picture: U-notch leaf on the steam dome to the front bead')
    for key, eye, tgt, fov in CLOSEUPS: save(_shot(ch, sh, eye=eye, tgt=tgt, size=(1800, 1240), fov=fov), 'calliope-z-%s.png' % key, 'close-up: %s' % key)
    tiles = []; keep = []; off, body = offered(ch)
    for tag, cs in (('closed', ch), ('half open, %.0f deg' % (D.OPEN_DEG / 2), posed(ch, D.OPEN_DEG / 2, keep)), ('open, %.0f deg, round in' % D.OPEN_DEG, posed(ch, D.OPEN_DEG, keep)), ('open and empty', body),
                    ('round offered where the game puts it', off), ('closed, ring turned one half notch (proposed spin)', posed(ch, 0.0, keep, spin=D.DRUM_STEP / 2))):
        for v in ('right', 'left'):
            img = _shot(cs, sh, C.Ortho(v, (0, -60, 170), 420, (1300, 900))); C.caption(img, '%s, %s' % (tag, v)); tiles.append(img)
    img = _shot(body, sh, eye=(230, 330, -180), tgt=(0, 60, 140), size=(1300, 900), fov=34); C.caption(img, 'the open breech from the shooter\'s side'); tiles.append(img)
    img = _shot(posed(ch, D.OPEN_DEG, keep), sh, eye=(230, 330, -180), tgt=(0, 60, 140), size=(1300, 900), fov=34); C.caption(img, 'the round seated in the open breech'); tiles.append(img)
    C.grid_sheet(tiles, 2, title='CALLIOPE break-open and round states (installed skin)').save(os.path.join(out, 'calliope-reload-states.png')); log(os.path.join(out, 'calliope-reload-states.png'))
    _distance_sheet(ch, sh, os.path.join(out, 'calliope-distance.png'), 'CALLIOPE at game distance (installed skin, Quest 3 pixels)'); log(os.path.join(out, 'calliope-distance.png'))
    check(M.build(), log); compare(ch, sh, log); log('evidence %.0fs' % (time.time() - t0))


def compare(ch, sh, log=print):
    rows = [('GL40 CALLIOPE (new gun)', ch, sh, 'gl40')]
    for gun, skin, label in (('smaw', 'hellmouth', 'SMAW HELLMOUTH (gl40\'s stand-in art today)'), ('pump12', 'pallbearer', 'PUMP12 PALLBEARER (best shipped brass)'), ('awp', 'strix', 'AWP STRIX')):
        r, rs = C.installed_skin(gun, skin); rows.append((label, r, rs, gun))
    tiles = []; closes = []
    ext = []
    for _, cs, _, g in rows:
        P = np.vstack([c.P for c in cs]) * 1000 * WORLD_SCALE[g]; ext.append(np.ptp(P, 0))
    half_world = max(e[2] for e in ext) * .53; H = int(2400 * max(e[1] for e in ext) / (2 * half_world) * 1.15)
    for label, cs, shd, gun in rows:
        P = np.vstack([c.P for c in cs]) * 1000; lo, hi = P.min(0), P.max(0); ctr = (lo + hi) / 2; k = WORLD_SCALE.get(gun, 1.0)
        img = _shot(cs, shd, C.Ortho('right', (0, ctr[1], ctr[2]), half_world / k, (2400, H))); C.caption(img, '%s, right side, same world scale' % label); tiles.append(img)
        tgt = (0, ctr[1], lo[2] + (hi[2] - lo[2]) * .4)
        img = _shot(cs, shd, eye=(np.array(tgt) + np.array([700, 220, 520]) / k), tgt=tgt, size=(1100, 820), fov=34); C.caption(img, label + ', three-quarter'); closes.append(img)
    C.grid_sheet(tiles, 1, title='Same lights, same world scale').save(os.path.join(EVID, 'compare-side.png')); log(os.path.join(EVID, 'compare-side.png'))
    C.grid_sheet(closes, 2, title='Three-quarter views, same lights').save(os.path.join(EVID, 'compare-closeups.png')); log(os.path.join(EVID, 'compare-closeups.png'))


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

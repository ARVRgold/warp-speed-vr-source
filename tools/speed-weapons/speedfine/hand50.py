"""HEADSTONE (hand50) driver: a new gun, so it writes the base art as well as the painted skin.

    cd ~/ashfall/speed/tools/speed-weapons
    PY=/home/you/miniconda3/envs/gunskins/bin/python
    $PY -m speedfine.hand50 greybox OUT      # ortho views with the 1911 ghost + datums, 3/4s, reload states, dual pair, compare
    $PY -m speedfine.hand50 stats            # triangles, bounds, datum, reach, clearance checks
    $PY -m speedfine.hand50 look 2048 1 OUT  # look-dev bake (work/bake-2048-ss1) + views
    $PY -m speedfine.hand50 baseart          # hand50.json / .meshbin / .meta into HandsWeapons (flat colours)
    $PY -m speedfine.hand50 index            # add the hand50 profile row to WeaponSkins/index.json (once; backup first)
    $PY -m speedfine.hand50 final            # 2048 px ss2 bake, back up index.json, install HEADSTONE as hand50's default
    $PY -m speedfine.hand50 readback
    $PY -m speedfine.hand50 evidence         # renders of the INSTALLED skin
"""
import fcntl, json, os, shutil, struct, sys, time, uuid
import numpy as np
from PIL import Image
from . import common as C
from . import hand50_datums as D
from . import hand50_model as M
from .mk18 import ghost_edges
from .px4 import _plane_cut, feed_axis

PROFILE, SKIN_ID, LABEL = 'hand50', 'headstone', 'HEADSTONE'
CAMPAIGN = '/home/you/ashfall/campaign/speed/weapons/hand50'
WORK = CAMPAIGN + '/work'
EVID = CAMPAIGN + '/evidence'
GREY = dict(marble=(.74, .73, .70), marble_under=(.5, .5, .5), panel=(.80, .79, .75), serration=(.45, .45, .44), port=(.12, .12, .12),
            bore=(.05, .05, .05), iron=(.17, .17, .18), iron_bright=(.32, .32, .33), iron_finial=(.24, .24, .25), steel=(.38, .39, .41),
            slate=(.20, .22, .24), cavity=(.04, .04, .04), magsteel=(.30, .30, .32), brass=(.6, .5, .3),
            src=(.55, .55, .58), src_mag=(.60, .53, .43))
BG = (.28, .30, .34)
FULL = ((0, -55, 233), 330)
FRONT_QUARTER = ((620, 240, 760), (0, -50, 233), 40)
REAR_QUARTER = ((-560, 250, -420), (0, -50, 220), 40)
SHOOTER = ((-110, 200, -560), (0, 40, 230), 36)
WORLD = dict(hand50=D.SCALE, **{'1911': .55}, magnum=.84)
FRAME, SLATE, SLIDE, MAG = M.SLOTS


def pts(ch, parts=None):
    return np.vstack([c.P for c in ch if parts is None or c.part in parts]) * 1000


def mag_pts(ch):
    """Magazine points as the game's mesh bounds see them: the authored charts plus the never-drawn bounds anchor
    (install_skin and baseart add it to the mesh; installed RawCharts already carry it)."""
    P = pts(ch, {MAG})
    if any(getattr(c, 'name', '').startswith('mag.') for c in ch):
        P = np.vstack([P, M.slot_anchors(ch)[('hand50', 3)]])
    return P


# ------------------------------------------------------------------------------------------------ checks
def offer_pose(ch):
    """R24MagazineClearance.Offer on the aligned bottom-feed mesh envelope (as m1911._offer_pose)."""
    body = pts(ch, {FRAME, SLATE}); mag = mag_pts(ch)
    near, base = mag[:, 1].max(), body[:, 1].min()
    gap = max(D.INSERT[1] - D.OFFER[1], near - base + 35.0 / D.SCALE, 120.0 / D.SCALE)
    axis = feed_axis([c for c in ch if c.part == MAG])
    return np.asarray(D.MAG_HOME) + axis * (gap / -axis[1]), axis


def check(ch, log=print):
    tris = sum(len(c.T) for c in ch); log('triangles %d (cap 40,000)' % tris); assert 0 < tris <= 40000
    for s in M.SLOTS:
        P = pts(ch, {s}); log('%s %6d tris  bounds %s .. %s' % (s, sum(len(c.T) for c in ch if c.part == s), P.min(0).round(1), P.max(0).round(1)))
    mag = mag_pts(ch); centre = (mag.min(0) + mag.max(0)) / 2; err = np.linalg.norm(centre - D.MAG_HOME)
    src = C.source_charts('1911')
    axis = feed_axis([c for c in ch if c.part == MAG]); legacy = feed_axis([c for c in src if c.part == '1911#2'])
    log('magazine bounds centre %s (home %s) off %.4f mm; feed axis %s (1911 %s)' % (centre.round(3), D.MAG_HOME, err, axis.round(5), legacy.round(5)))
    assert err < .05 and np.linalg.norm(axis - legacy) < .003
    for y in (-205, -184, -145, -103, -58, -10, 10):
        well = M.magazine_section(y, M.WELL_CLEARANCE); p = _plane_cut(ch, 1, y, {MAG})[:, [0, 2]]
        lo, hi = well.min(0), well.max(0); margin = min((p - lo).min(), (hi - p).min()); assert margin > 1.6, (y, margin)
        g = _plane_cut(ch, 1, y, {FRAME})[:, [0, 2]]; g = g[(np.abs(g[:, 0]) > 10) & (g[:, 1] > lo[1] - 30) & (g[:, 1] < hi[1] + 30)]
        wall = np.abs(g[:, 0]).max() - (M.MAG_HW + M.WELL_CLEARANCE)
        assert wall > 4, (y, wall)
    log('magazine well: >= 1.6 mm clearance at seven cross-sections; grip side walls >= 4 mm')
    slide = pts(ch, {SLIDE}); grab = np.asarray(D.CHARGING)
    sec = _plane_cut(ch, 2, grab[2], {SLIDE}); assert sec[:, 1].min() < grab[1] < sec[:, 1].max()
    for mm in (0, D.KICK, D.CYCLE, D.MAX_TRAVEL):
        assert D.reach_ok(grab - (0, 0, mm), grab, D.CHARGE_REACH)
        log('slide %g mm back: z %.1f..%.1f; grab z %.1f; dust cover front %.0f; barrel crown %.0f' % (mm, slide[:, 2].min() - mm, slide[:, 2].max() - mm,
            grab[2] - mm, M.DUST_FRONT, D.MUZZLE[2]))
    frame = pts(ch, {FRAME}); under = frame[(frame[:, 1] < M.SLIDE_Y[0]) & (np.abs(frame[:, 0]) > 16)]
    gap = slide[:, 1].min() - under[:, 1].max(); log('frame-to-slide gap %.2f mm' % gap); assert gap > 1.2
    xcut = _plane_cut(ch, 0, .01, {SLIDE}); ear = _plane_cut(ch, 0, 9.0, {SLIDE})
    for cut, (lo, hi), height in ((ear, M.REAR_SIGHT_Z, D.REAR_SIGHT[1]), (xcut, (M.FRONT_SIGHT_Z[0] + 4, M.FRONT_SIGHT_Z[1] - 4), D.FRONT_SIGHT[1])):
        top = cut[(cut[:, 2] > lo) & (cut[:, 2] < hi)][:, 1].max(); log('sight top z %g..%g: y %.2f (reference %.2f)' % (lo, hi, top, height))
        assert abs(top - height) < 1.0
    notch = xcut[(xcut[:, 2] > M.REAR_SIGHT_Z[0] + 2) & (xcut[:, 2] < M.REAR_SIGHT_Z[1])][:, 1].max()
    between = xcut[(xcut[:, 2] > M.REAR_SIGHT_Z[1] + 7) & (xcut[:, 2] < M.FRONT_SIGHT_Z[0] - 7)]
    clear = np.min(D.sight_y(between[:, 2]) - between[:, 1]); log('sight line clears the slide top by %.1f mm; notch floor at the centre y %.1f' % (clear, notch))
    assert clear > 10
    allP = pts(ch); steel = pts([c for c in ch if c.name.startswith('barrel')])
    front = steel[:, 2].max(); near = allP[(allP[:, 2] > D.MUZZLE[2] + .5)]
    log('muzzle crown z %.2f (datum %.1f); points ahead of it: %d' % (front, D.MUZZLE[2], len(near))); assert abs(front - D.MUZZLE[2]) < .05 and not len(near)
    offer, _ = offer_pose(ch); body = pts(ch, {FRAME, SLATE})
    log('offered magazine centre %s (drop %.1f model mm = %.1f world mm along the feed axis)' % (offer.round(1), np.linalg.norm(offer - D.MAG_HOME),
        np.linalg.norm(offer - D.MAG_HOME) * D.SCALE))
    assert offer[1] + mag[:, 1].max() - centre[1] < body[:, 1].min()
    src_grip = _plane_cut(src, 1, D.GLOVE[1], {'1911#0'}); new_grip = _plane_cut(ch, 1, D.GLOVE[1], {FRAME, SLATE})
    dz = new_grip[:, 2].min() - src_grip[:, 2].min()
    log('backstrap at the glove height y %.1f: z %.1f (1911 %.1f, glove %.1f) -> %.1f mm off the 1911' % (D.GLOVE[1], new_grip[:, 2].min(), src_grip[:, 2].min(), D.GLOVE[2], dz))
    assert abs(dz) < 5
    for hand in (0, 1):
        angle = np.radians(-12 if hand == 0 else 12); co, si = np.cos(angle), np.sin(angle)
        R = np.array([[co, 0, si], [0, 1, 0], [-si, 0, co]]); origin = np.array([-.14 if hand == 0 else .14, 1.3, .33])

        def replay(point, visual=(0., 0., 0.)):
            world = origin + R @ (np.asarray(point) * D.SCALE / 1000); return (R.T @ (world - origin)) * (1000 / D.SCALE) - visual
        ok = (D.reach_ok(replay(offer, offer - D.OFFER), D.OFFER, D.OFFER_REACH) and D.reach_ok(replay(D.INSERT), D.INSERT, D.INSERT_REACH)
              and D.reach_ok(replay(grab), D.CHARGING, D.CHARGE_REACH) and D.INSERT[1] - D.OFFER[1] >= D.INSERT_RISE)
        sup = np.asarray(D.SUPPORT[1 - hand]); side = abs(sup[0]) - np.abs(new_grip[:, 0]).max()
        log('%s hand primary: offer, insert, grab reach %s; cupping hand %.1f mm outside the grip side' % (('left', 'right')[hand], ok, side))
        assert ok and 0 < side < 12
    return tris


# ------------------------------------------------------------------------------------------------ renders
def _render(charts, shader, camera=None, pose=None, size=(1600, 1110), bg=BG):
    kw = dict(background=bg, supersample=2)
    if shader is None: kw.update(mode='material', colors=GREY)
    else: C.prime(shader, charts); kw.update(mode='pbr', shader=shader)
    if camera is not None: return camera.render(charts, **kw)
    eye, target, fov = pose; return C.persp(charts, eye, target, size=size, fov=fov, **kw)


def _save(img, path, caption=None):
    if caption: C.caption(img, caption)
    img.save(path); print(path); return img


def reload_sheet(ch, sh, path, title):
    tiles = []; loose = [c for c in ch if c.part == MAG]; body = [c for c in ch if c.part != MAG]
    for cap, cur in (('At rest', ch), ('Shot kick, slide 35 mm back', C.moved(ch, {SLIDE}, dz=-D.KICK)),
                     ('Rack: slide 75 mm back (cycles)', C.moved(ch, {SLIDE}, dz=-D.CYCLE)), ('Full travel: slide 90 mm back', C.moved(ch, {SLIDE}, dz=-D.MAX_TRAVEL)),
                     ('Magazine out', body)):
        for d in ('right', 'left'):
            tiles.append(C.caption(_render(cur, sh, camera=C.Ortho(d, (0, -50, 220), 360, (1000, 700))), '%s, %s' % (cap, d)))
    offer, _ = offer_pose(ch); off = offer - D.MAG_HOME
    offered = body + C.moved(loose, {MAG}, dz=off[2], dy=off[1], dx=off[0])
    P = pts(offered); ctr = (P.min(0) + P.max(0)) / 2
    tiles.append(C.caption(_render(offered, sh, camera=C.Ortho('right', ctr, 560, (1000, 700))), 'Magazine offered where the game puts it'))
    half = body + C.moved(loose, {MAG}, dz=-.45 * MAG_RISE() * M.MAG_SLOPE, dy=-.45 * MAG_RISE())
    tiles.append(C.caption(_render(half, sh, pose=((330, -330, 360), (0, -150, 40), 38), size=(1000, 700)), 'Magazine inserting (halfway up the well)'))
    tiles.append(C.caption(_render(body, sh, pose=((300, -470, 260), (0, -170, 10), 36), size=(1000, 700)), 'Magazine out: the empty well'))
    tiles.append(C.caption(_render(loose, sh, pose=((560, -170, 420), (0, -110, 41), 40), size=(1000, 700)), 'Loose magazine, gate-cap base plate'))
    _save(C.grid_sheet(tiles, 2, title=title), path)


def MAG_RISE(): return 120.0


def pair_view(ch, sh, path, title):
    parts = set(M.SLOTS)
    left = C.moved(ch, parts, dx=-170, dy=15, dz=-25); right = C.moved(ch, parts, dx=170, dy=-15, dz=20)
    _save(_render(left + right, sh, pose=((-330, 360, -760), (0, -30, 230), 46), size=(1700, 1100)), path, title)


def distance_sheet(ch, sh, path, title):
    tiles = []; width, height = 1450, 930
    mm = (D.MUZZLE[2] - pts(ch)[:, 2].min()) * D.SCALE
    for side in ('right', 'left'):
        frame = _render(ch, sh, camera=C.Ortho(side, FULL[0], FULL[1], (width, height)))
        for meters in (1.5, 3.0, 6.0):
            px = 50 * np.degrees(np.arctan(mm / 2000 / meters)); ratio = px / (width * mm / (2 * FULL[1] * D.SCALE))
            sample = frame.resize((max(1, round(width * ratio)), max(1, round(height * ratio))), Image.Resampling.LANCZOS)
            step = max(1, int(550 / sample.width)); scaled = sample.resize((sample.width * step, sample.height * step), Image.Resampling.NEAREST)
            canvas = Image.new('RGB', (555, 380), tuple(int(v * 255) for v in BG)); canvas.paste(scaled, ((555 - scaled.width) // 2, (380 - scaled.height) // 2))
            C.caption(canvas, '%s at %g m (gun %d px, shown %dx)' % (side, meters, round(px), step), 15); tiles.append(canvas)
    _save(C.grid_sheet(tiles, 3, title=title), path)


def compare(ch, sh, out, ours_label):
    rows = [(ours_label, ch, sh, 'hand50')]
    for gun, skin, label in (('1911', 'shatterglass', '1911 SHATTERGLASS (default skin; hand50\'s stand-in art)'), ('magnum', 'gallows', 'MAGNUM GALLOWS (default skin)')):
        r, rs = C.installed_skin(gun, skin); rows.append((label, r, rs, gun))
    world_half = max(np.ptp(pts(cs)[:, 2]) * WORLD[g] for _, cs, _, g in rows) * .56
    tiles, closes = [], []
    for label, cs, shd, gun in rows:
        P = pts(cs); ctr = (P.min(0) + P.max(0)) / 2; k = WORLD[gun]
        tiles.append(C.caption(_render(cs, shd, camera=C.Ortho('right', ctr, world_half / k, (1700, 900))), label + ', right side, same world scale'))
        tgt = np.array([0, ctr[1] + .25 * (P.max(0)[1] - ctr[1]), P.min(0)[2] + .55 * np.ptp(P[:, 2])])
        closes.append(C.caption(_render(cs, shd, pose=(tgt + np.array([330, 110, 240]) * .55 / k, tgt, 30), size=(1100, 820)), label))
    _save(C.grid_sheet(tiles, 1, title='Same lights, same world scale'), os.path.join(out, 'compare-side.png'))
    _save(C.grid_sheet(closes, 3, title='Three-quarter close-ups, same lights and world scale'), os.path.join(out, 'compare-closeups.png'))


def greybox(out):
    os.makedirs(out, exist_ok=True); ch = M.build(); src = C.source_charts('1911')
    for d in ('right', 'left', 'top', 'bottom', 'front', 'rear'):
        cam = C.Ortho(d, (0, -55, 0), 200, (920, 1170)) if d in ('front', 'rear') else C.Ortho(d, (0, -60, 233), 360, (1700, 1200) if d in ('right', 'left') else (1700, 700))
        img = _render(ch, None, camera=cam); a = np.asarray(img).copy(); a[ghost_edges(cam, src, cam.size) > 0] = (0, 230, 255); img = Image.fromarray(a)
        C.overlay_datums(img, cam, D.datum_list(), grid=50); _save(img, os.path.join(out, 'gb-datums-%s.png' % d), 'HEADSTONE greybox, %s (cyan: the 1911 stand-in)' % d)
    for name, pose in (('34', FRONT_QUARTER), ('34-rear-left', REAR_QUARTER), ('shooter', SHOOTER), ('below', ((420, -520, 420), (0, -90, 150), 40))):
        _save(_render(ch, None, pose=pose), os.path.join(out, 'gb-%s.png' % name), 'greybox, %s' % name)
    for name, d, tgt, half in (('slide-r', 'right', (0, 66, 260), 280), ('slide-l', 'left', (0, 66, 260), 280), ('grip-r', 'right', (0, -100, 40), 150),
                               ('hammer', 'right', (0, 30, -30), 60), ('front', 'right', (0, 40, 470), 80)):
        _save(_render(ch, None, camera=C.Ortho(d, tgt, half, (1500, 900))), os.path.join(out, 'gb-zoom-%s.png' % name), 'greybox close-up, %s' % name)
    reload_sheet(ch, None, os.path.join(out, 'gb-reload-states.png'), 'HEADSTONE greybox slide and magazine states')
    pair_view(ch, None, os.path.join(out, 'gb-pair.png'), 'Dual wield: two copies of the same unmirrored mesh')
    cam = C.Ortho('right', FULL[0], 360, (1300, 900)); prev, psh = C.installed_skin('1911', 'shatterglass')
    tiles = [C.caption(_render(ch, None, camera=cam), 'HEADSTONE grey box'), C.caption(_render(src, None, camera=cam), '1911 source art (stand-in today)'),
             C.caption(_render(prev, psh, camera=cam), '1911 SHATTERGLASS')]
    _save(C.grid_sheet(tiles, 3, title='hand50 vs the 1911 at one scale (both modelScales .55)'), os.path.join(out, 'gb-compare.png'))
    check(ch)


# ------------------------------------------------------------------------------------------------ bake
def do_bake(size, ss, log=print):
    from . import hand50_paint as PT
    ch = M.build(); t0 = time.time(); scale, used = C.atlas.pack(ch, size)
    d = os.path.join(WORK, 'bake-%d-ss%d' % (size, ss)); os.makedirs(d, exist_ok=True)
    res = C.bake.bake(ch, PT.paint, size=size, ss=ss, cache_dir=os.path.join(WORK, 'cache'), ao_groups=PT.AO_GROUPS, log=log)
    C.bake.save(res, os.path.join(d, 'albedo.png'), os.path.join(d, 'surface.png'))
    log('baked %d px ss%d: %.2f px/model mm (%.2f px/world mm), atlas fill %.2f, coverage %.2f, %.0fs -> %s' % (size, ss, scale / 1000, scale / 1000 / D.SCALE,
        used, res['coverage'], time.time() - t0, d))
    return ch, d


def views(ch, sh, out, tag):
    os.makedirs(out, exist_ok=True)
    for d in ('right', 'left', 'top'):
        size = (2000, 1340) if d != 'top' else (2000, 760)
        _save(_render(ch, sh, camera=C.Ortho(d, FULL[0] if d != 'top' else (0, 0, 233), FULL[1], size)), os.path.join(out, '%s-%s.png' % (tag, d)), '%s, %s' % (LABEL, d))
    for name, pose in (('34', FRONT_QUARTER), ('34-rear-left', REAR_QUARTER), ('shooter', SHOOTER)):
        _save(_render(ch, sh, pose=pose, size=(2000, 1340)), os.path.join(out, '%s-%s.png' % (tag, name)), '%s, %s' % (LABEL, name))
    for d in ('right', 'left'):
        _save(_render(ch, sh, camera=C.Ortho(d, (0, 66, 300), 230, (2200, 900))), os.path.join(out, '%s-relief-%s.png' % (tag, d)),
              'relief close-up, %s slide flat (about 4.8 px per model mm)' % d)
    for name, d, tgt, half, size in (('grip-r', 'right', (0, -100, 35), 135, (1200, 1300)), ('grip-l', 'left', (0, -100, 35), 135, (1200, 1300)),
                                     ('hourglass-r', 'right', (0, 66, 262), 75, (1500, 1000)), ('willow-r', 'right', (0, 66, 420), 95, (1600, 1000)),
                                     ('dustcover-r', 'right', (0, -5, 410), 110, (1800, 900)), ('hammer', 'right', (0, 30, -30), 55, (1100, 1100)),
                                     ('top', 'top', (0, 0, 240), 300, (2200, 600))):
        _save(_render(ch, sh, camera=C.Ortho(d, tgt, half, size)), os.path.join(out, '%s-z-%s.png' % (tag, name)), name)
    _save(_render(ch, sh, pose=((260, -380, 260), (0, -200, 10), 34), size=(1200, 1000)), os.path.join(out, '%s-z-baseplate.png' % tag), 'magazine base plate')
    eye = (0, float(D.sight_y(-600)), -600); aim = (0, float(D.sight_y(498)), 498)
    _save(_render(ch, sh, pose=(eye, aim, 16), size=(1300, 900)), os.path.join(out, '%s-sightpicture.png' % tag), 'sight picture on the game sight line')


def look(size, ss, out):
    ch, d = do_bake(size, ss); sh = C.pbr_shader(os.path.join(d, 'albedo.png'), os.path.join(d, 'surface.png'))
    views(ch, sh, out, 'look'); distance_sheet(ch, sh, os.path.join(out, 'look-distance.png'), 'HEADSTONE at game distance (look bake)')


# ------------------------------------------------------------------------------------------------ base art
BASE_PARTS = ['Body', 'Body', 'Slide', 'Magazine']
BASE_MATS = [dict(color=[.05, .05, .055, 1], metallic=.55, roughness=.6),   # wrought iron
             dict(color=[.11, .12, .13, 1], metallic=0, roughness=.7),      # slate
             dict(color=[.62, .61, .58, 1], metallic=0, roughness=.65)]     # marble
BASE_MAT_OF_PART = [0, 1, 2, 0]
META_TEXT = 'fileFormatVersion: 2\r\nguid: %s\r\n'


def baseart(log=print):
    ch = M.build(); blob = bytearray(struct.pack('<iI', 0x5232334d, len(M.SLOTS))); meshes = {}
    for i, s in enumerate(M.SLOTS):
        P, N, T, n = [], [], [], 0
        for c in ch:
            if c.part != s or not len(c.T): continue
            P.append(c.P); N.append(c.N); T.append(c.T + n); n += len(c.P)
        P, N, T = np.vstack(P), np.vstack(N), np.vstack(T)
        for a in M.slot_anchors(ch).get(('hand50', i), []):        # never-drawn bounds anchor (degenerate triangle)
            q = np.asarray(a, float) * .001; k = len(P); P = np.vstack([P, [q] * 3]); N = np.vstack([N, [[0, 1, 0]] * 3]); T = np.vstack([T, [[k, k + 1, k + 2]]])
        meshes[i] = (P, T)
        v = np.zeros((len(P), 8), '<f4'); v[:, :3] = P; v[:, 3:6] = N; idx = T.astype('<i4').ravel()
        blob += struct.pack('<iii', len(v), len(idx), BASE_MAT_OF_PART[i]) + v.tobytes() + idx.tobytes()
    mats = [dict(m, doubleSided=False, alphaMode='OPAQUE', baseColor='', normal='', metallicMap='', occlusion='') for m in BASE_MATS]
    manifest = json.dumps(dict(materials=mats, parts=BASE_PARTS))
    for name, data in (('hand50.meshbin', bytes(blob)), ('hand50.json', manifest.encode())):
        path = os.path.join(C.HW, name); tmp = path + '.tmp'; open(tmp, 'wb').write(data); os.replace(tmp, path)
        meta = path + '.meta'
        if not os.path.exists(meta): open(meta, 'w', newline='').write(META_TEXT % uuid.uuid4().hex)
        log('%s %d bytes' % (path, len(data)))
    back = C.read_meshbin('hand50')
    for (name, P, T), i in zip(back, range(len(M.SLOTS))):
        wp, wt = meshes[i]; assert np.allclose(P * .001, wp, atol=1e-6) and np.array_equal(T, wt), name
    m = back[3][1]
    log('read back %d parts %s, %d triangles; magazine bounds centre %s mm' % (len(back), [b[0] for b in back], sum(len(b[2]) for b in back),
        ((m.min(0) + m.max(0)) / 2).round(3)))


# ------------------------------------------------------------------------------------------------ index + install
def index_row():
    parts = [dict(index=i, part=p, offset=[0.0, 0.0, 0.0]) for i, p in enumerate(BASE_PARTS)]
    return dict(id=PROFILE, pack='PistolHand50', packColor=[0.25098039215686274, 0.20784313725490197, 0.2], arts=[dict(name='hand50', parts=parts)], turns=[], skins=[])


def add_index_row(log=print):
    path = os.path.join(C.DEST, 'index.json')
    with open(C.INDEX_LOCK, 'w') as lk:
        fcntl.flock(lk, fcntl.LOCK_EX)
        text = open(path).read(); index = json.loads(text)
        if any(p['id'] == PROFILE for p in index['profiles']): log('hand50 row already present'); return
        bdir = os.path.join(CAMPAIGN, 'backup'); os.makedirs(bdir, exist_ok=True)
        shutil.copy2(path, os.path.join(bdir, 'index.json.%s.bak' % time.strftime('%Y%m%d_%H%M')))
        end = text.rindex(']'); close = text.rindex('}', 0, end); indent = '  '
        row = json.dumps(index_row(), indent=1).replace('\n', '\n' + indent)
        text2 = text[:close + 1] + ',\n' + indent + row + text[close + 1:]
        new = json.loads(text2)
        assert new['profiles'][:-1] == index['profiles'] and new['profiles'][-1] == index_row()
        assert {k: v for k, v in new.items() if k != 'profiles'} == {k: v for k, v in index.items() if k != 'profiles'}
        t = path + '.tmp'; open(t, 'w', newline='\n').write(text2); os.replace(t, path)
    log('index.json: hand50 row added (%d -> %d bytes)' % (len(text), len(text2)))


def final(log=print):
    ch, d = do_bake(2048, 2, log)
    bdir = os.path.join(CAMPAIGN, 'backup'); os.makedirs(bdir, exist_ok=True)
    shutil.copy2(os.path.join(C.DEST, 'index.json'), os.path.join(bdir, 'index.json.%s.bak' % time.strftime('%Y%m%d_%H%M')))
    entry, st = C.install_skin(PROFILE, M, ch, d, SKIN_ID, LABEL, first=True, log=log)
    log('installed %s: %d triangles, %d vertices' % (entry['file'], st['triangles'], st['vertices']))
    readback(log)


def readback(log=print):
    index = json.load(open(os.path.join(C.DEST, 'index.json'))); row = [p for p in index['profiles'] if p['id'] == PROFILE][0]
    entry = row['skins'][0]; assert (entry['id'], entry['label']) == (SKIN_ID, LABEL)
    for k, suf in (('file', '.skinbin'), ('albedo', '-albedo.png'), ('surface', '-surface.png'), ('astc', '.r26t'), ('proxy', '-proxy.r26t')):
        name = entry[k]; assert name == 'hand50-headstone' + suf, name
        assert 'guid: %s' % C._guid(name) in open(os.path.join(C.DEST, name + '.meta')).read(), name
    slots = C.read_skinbin(os.path.join(C.DEST, entry['file'])); assert set(slots) == {('hand50', i) for i in range(4)}, sorted(slots)
    for k, s in sorted(slots.items()):
        assert len(s['T']) and s['T'].max() < len(s['P']) and np.isfinite(s['P']).all() and s['UV'].min() >= 0 and s['UV'].max() <= 1, k
    for field, crc in zip(('albedo', 'surface'), entry['crc']):
        p = os.path.join(C.DEST, entry[field])
        with Image.open(p) as im: assert im.size == (2048, 2048), im.size
        assert C.texpack.crc32_file(p) == crc
    for key, size in (('astc', 2048), ('proxy', 64)):
        recs = C.texpack.read(os.path.join(C.DEST, entry[key])); assert len(recs) == 2 and all(r['width'] == size for r in recs) and [r['crc'] for r in recs] == entry['crc']
    ch, _ = C.installed_skin(PROFILE, SKIN_ID)
    mag = pts([c for c in ch if c.part == 'hand50#3']); ctr = (mag.min(0) + mag.max(0)) / 2
    log('readback OK: %s, %d slots (%d triangles), 2048 px PNGs with matching CRCs, ASTC + proxy records; installed magazine bounds centre %s' % (
        entry['file'], len(slots), sum(len(s['T']) for s in slots.values()), ctr.round(3)))
    assert np.linalg.norm(ctr - D.MAG_HOME) < .05
    return entry


def evidence(log=print):
    ch, sh = C.installed_skin(PROFILE, SKIN_ID)
    for c in ch: c.part = c.name           # RawChart parts are 'hand50#i' already
    os.makedirs(EVID, exist_ok=True); t0 = time.time(); tag = 'headstone'
    views(ch, sh, EVID, tag)
    reload_sheet(ch, sh, os.path.join(EVID, '%s-reload-states.png' % tag), 'HEADSTONE slide and magazine states (installed skin)')
    pair_view(ch, sh, os.path.join(EVID, '%s-pair.png' % tag), 'HEADSTONE dual wield: two copies of the same unmirrored mesh (installed skin)')
    distance_sheet(ch, sh, os.path.join(EVID, '%s-distance.png' % tag), 'HEADSTONE at game distance (installed skin, Quest 3 pixels)')
    compare(ch, sh, EVID, 'HAND50 HEADSTONE (new gun)')
    check(M.build(), log)
    log('evidence %.0fs' % (time.time() - t0))


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'greybox': greybox(sys.argv[2])
    elif cmd == 'stats': check(M.build())
    elif cmd == 'baseart': baseart()
    elif cmd == 'index': add_index_row()
    elif cmd == 'final': final()
    elif cmd == 'readback': readback()
    elif cmd == 'evidence': evidence()
    elif cmd == 'look': look(int(sys.argv[2]), int(sys.argv[3]), sys.argv[4])
    else: raise SystemExit(__doc__)

"""S85 MARSHLIGHT driver.

    cd ~/ashfall/speed/tools/speed-weapons
    PY=/home/you/miniconda3/envs/gunskins/bin/python
    $PY -m speedfine.s85 greybox OUT_DIR        # ortho views with datums and the source ghost, close-ups, 3/4s, reload states
    $PY -m speedfine.s85 gbcompare OUT_DIR      # grey box beside LUTHIER and the source at one scale
    $PY -m speedfine.s85 stats                  # chart / triangle counts, bounding boxes, datum checks
    $PY -m speedfine.s85 look 2048 1 OUT_DIR    # look-dev bake (work/bake-2048-ss1) + views and close-ups
    $PY -m speedfine.s85 distance 2048 1 OUT    # the gun in Quest 3 pixels at 3 / 6 / 10 m
    $PY -m speedfine.s85 final                  # 2048 px ss2 bake, back up index.json, install MARSHLIGHT into SPEED WeaponSkins
    $PY -m speedfine.s85 evidence               # renders of the INSTALLED skin, reload states, distance and comparison sheets
"""
import os, sys, time
import numpy as np
from PIL import Image
from . import common as C
from . import s85_datums as D
from . import s85_model as M
from .mk18 import ghost_edges
from .cx4 import _plane_cut

GREY = dict(rec=(.30, .31, .33), rec_in=(.12, .12, .13), cavity=(.03, .03, .03), steel=(.62, .62, .64), steel_dark=(.25, .25, .27),
            wood=(.22, .26, .40), rubber=(.08, .08, .08), barrel=(.20, .20, .22), brake=(.18, .18, .19), lantern_glow=(.40, .70, .45),
            box=(.28, .28, .30), bronze=(.62, .45, .25), brass=(.80, .62, .25), copper=(.72, .42, .28), primer=(.75, .55, .35),
            boltsteel=(.62, .62, .64), shroud=(.34, .35, .37), burl=(.35, .22, .15))
BG = (.36, .38, .42)
WORK = '/home/you/ashfall/campaign/speed/weapons/s85/work'
EVID = '/home/you/ashfall/campaign/speed/weapons/s85/evidence'
SKIN_ID, SKIN_LABEL = 'marshlight', 'MARSHLIGHT'
FULL = ((0, -20, 170), 620)            # whole-gun ortho target and half width (model mm)
TGT_34 = (0, -10, 160)
EYE_34 = (1000, 400, 820)
EYE_34RL = (-1000, 420, -330)
SHOOTER = ((-140, 190, -400), (0, 70, 180))
WORLD_SCALE = dict(s85=1.12, awp=1.0, dt11=1.6)
BOLT, HANDLE, ROUND = M.BOLT, M.HANDLE, M.ROUND
MOVING = {BOLT, HANDLE}


def sight_overlay(img, cam):
    """The game's floating ring-dot sight (drawn by SourceCatalog5Optics, not part of the skin) as magenta marks."""
    return C.overlay_datums(img, cam, [d for d in D.datum_list() if d[0] in ('rear ring', 'front ring', 'front dot')], grid=0, label=False)


def render_view(ch, src, name, tgt, half, size, datums=True, ghost=True):
    cam = C.Ortho(name, tgt, half, size)
    img = cam.render(ch, mode='material', colors=GREY, cull=True, supersample=2, background=BG)
    if ghost:
        e = ghost_edges(cam, src, size); a = np.asarray(img).copy(); a[e > 0] = (0, 230, 255); img = Image.fromarray(a)
    if datums: C.overlay_datums(img, cam, D.datum_list(), grid=50 if half > 150 else 10)
    return img, cam


def greybox(out):
    os.makedirs(out, exist_ok=True); t0 = time.time()
    ch = M.build(); src = C.source_charts('s85')
    print('charts %d, triangles %d, build %.1fs' % (len(ch), sum(len(c.T) for c in ch), time.time() - t0))
    for name in ('right', 'left', 'top', 'bottom'):
        img, _ = render_view(ch, src, name, FULL[0], FULL[1], (2400, 1000) if name in ('right', 'left') else (2400, 560))
        C.caption(img, 'S85 MARSHLIGHT greybox, %s (cyan: the game\'s source art outline; marks: gameplay datums)' % name)
        img.save(os.path.join(out, 'gb-%s.png' % name))
    for name in ('right', 'left'):
        img, cam = render_view(ch, src, name, FULL[0], FULL[1], (2400, 1000), datums=False, ghost=False); sight_overlay(img, cam)
        C.caption(img, 'S85 MARSHLIGHT greybox, %s, clean (magenta: the game\'s floating sight)' % name); img.save(os.path.join(out, 'gb-%s-clean.png' % name))
    for name in ('front', 'rear'):
        img, _ = render_view(ch, src, name, (0, 0, 0), 150, (900, 1100))
        C.caption(img, 'greybox, %s' % name); img.save(os.path.join(out, 'gb-%s.png' % name))
    for name, tgt, half, tag in (('right', (0, 30, 170), 160, 'action-r'), ('left', (0, 30, 170), 160, 'action-l'), ('right', (0, -40, -300), 160, 'butt-r'),
                                 ('right', (0, -40, -60), 120, 'grip-r'), ('right', (0, 40, 730), 70, 'brake-r'), ('right', (0, 10, 420), 130, 'fore-r')):
        img, _ = render_view(ch, src, name, tgt, half, (1600, 1100), datums=False, ghost=False)
        C.caption(img, 'greybox close-up, %s' % tag); img.save(os.path.join(out, 'gb-zoom-%s.png' % tag))
    for tag, eye, tgt in (('34-fr', EYE_34, TGT_34), ('34-rl', EYE_34RL, TGT_34), ('34-action', (380, 200, 420), (0, 40, 160)),
                          ('34-below', (380, -420, 420), (0, -30, 100))):
        q = C.persp(ch, eye, tgt, size=(1800, 1200), fov=34, mode='material', colors=GREY, background=BG)
        C.caption(q, 'greybox, three-quarter %s' % tag); q.save(os.path.join(out, 'gb-%s.png' % tag))
    q = C.persp(ch, SHOOTER[0], SHOOTER[1], size=(1800, 1200), fov=50, mode='material', colors=GREY, background=BG)
    C.caption(q, 'greybox, shooter\'s eye (behind and above, left)'); q.save(os.path.join(out, 'gb-shooter.png'))
    states = []
    for tag, chs in (('bolt back 45 mm', C.moved(ch, MOVING, dz=-45.0)), ('bolt back 90 mm (cycles at 75)', C.moved(ch, MOVING, dz=-D.BOLT_TRAVEL_MAX))):
        for name in ('right', 'left'):
            img, _ = render_view(chs, src, name, (0, 10, 100), 230, (1300, 900), datums=False, ghost=False)
            C.caption(img, '%s, %s' % (tag, name)); states.append(img)
    C.grid_sheet(states, 2, title='S85 greybox reload states').save(os.path.join(out, 'gb-reload-states.png'))
    print('wrote', out, '%.1fs' % (time.time() - t0))


def gbcompare(out):
    os.makedirs(out, exist_ok=True); ch = M.build()
    old, osh = C.installed_skin('s85', 'luthier'); src = C.source_charts('s85')
    tiles = []
    for label, cs, kw in (('MARSHLIGHT grey box', ch, dict(mode='material', colors=GREY)), ('LUTHIER / HEARTWOOD (current default)', old, dict(mode='pbr', shader=osh)),
                          ('game source art', src, dict(mode='material', colors=dict(src=(.55, .55, .58), src_mag=(.75, .55, .35))))):
        if kw.get('shader') is not None: C.prime(kw['shader'], cs)
        cam = C.Ortho('right', FULL[0], FULL[1], (2200, 900)); img = cam.render(cs, cull=False, supersample=2, background=BG, **kw)
        sight_overlay(img, cam); C.caption(img, label + ', right side, same scale'); tiles.append(img)
    C.grid_sheet(tiles, 1, title='S85 shape: new grey box vs the current model and the source').save(os.path.join(out, 'gb-compare.png'))


def stats():
    ch = M.build()
    by = {}
    for c in ch: by.setdefault(c.part, []).append(c)
    for p, cs in sorted(by.items()):
        P = np.vstack([c.P for c in cs]) * 1000
        print('%-8s charts %4d tris %7d  x %7.1f..%6.1f  y %7.1f..%6.1f  z %7.1f..%6.1f' % (p, len(cs), sum(len(c.T) for c in cs), P[:, 0].min(), P[:, 0].max(),
              P[:, 1].min(), P[:, 1].max(), P[:, 2].min(), P[:, 2].max()))
    print('total triangles', sum(len(c.T) for c in ch))
    groups = {}
    for c in ch: k = c.name.split('.')[0].split('~')[0]; groups[k] = groups.get(k, 0) + len(c.T)
    print('triangles by prefix:', sorted(groups.items(), key=lambda kv: -kv[1])[:25])
    check(ch)


def check(ch, log=print):
    """Datum arithmetic on a chart list (built or installed)."""
    def pts(pred): return np.vstack([c.P for c in ch if pred(c)]) * 1000
    hd = pts(lambda c: c.part == HANDLE); bolt = pts(lambda c: c.part == BOLT)
    near = hd[np.linalg.norm(hd - D.CHARGING, axis=1) < 12]
    knob = hd[hd[:, 0] > 30]; kc = (knob.min(0) + knob.max(0)) / 2
    log('handle: %d stem points within 12 mm of the Charging datum %s (closest %.1f mm); knob centre %s; reach at rest: datum %s knob %s; at 90 mm knob %s' % (
        len(near), np.round(D.CHARGING, 1), np.linalg.norm(hd - D.CHARGING, axis=1).min(), kc.round(1), D.reach_ok(D.CHARGING), D.reach_ok(kc),
        D.reach_ok(kc - [0, 0, 90])))
    wall = hd[(np.abs(hd[:, 0] - M.RHW) < 1.5)]
    log('stem through the right wall (x %.0f): z %.1f..%.1f y %.1f..%.1f at rest, z %.1f..%.1f at 90 mm; slot z %.0f..%.0f y %.0f..%.0f' % (
        M.RHW, wall[:, 2].min(), wall[:, 2].max(), wall[:, 1].min(), wall[:, 1].max(), wall[:, 2].min() - 90, wall[:, 2].max() - 90,
        M.SLOT['z'][0], M.SLOT['z'][1], M.SLOT['y'][0], M.SLOT['y'][1]))
    log('bolt group z %.1f..%.1f at rest -> %.1f..%.1f at 90 mm (face %.0f; port z %.0f..%.0f)' % (bolt[:, 2].min(), bolt[:, 2].max(), bolt[:, 2].min() - 90,
        bolt[:, 2].max() - 90, M.BOLT_FACE_Z, M.PORT['z'][0], M.PORT['z'][1]))
    if not isinstance(ch[0], C.RawChart):
        stockP = np.vstack([c.P for c in ch if c.name.startswith('stock.')]) * 1000; gap = (1e9, 0)
        for zb in np.arange(bolt[:, 2].min() - 90, M.REC_Z[0], 1.0):
            top = stockP[(np.abs(stockP[:, 2] - zb) < 1.6) & (np.abs(stockP[:, 0]) < 13), 1]
            if len(top): gap = min(gap, (M.bolt_bottom(zb + 90) - top.max(), zb))
        log('open bolt (90 mm) over the stock top: smallest clearance %.1f mm at z %.0f' % gap)
    r = pts(lambda c: c.part == ROUND); lo, hi = r.min(0), r.max(0)
    log('round bbox %s .. %s, bounds centre %s, home %s' % (lo.round(2), hi.round(2), ((lo + hi) / 2).round(3), np.round(D.MAG_HOME, 3)))
    body = [c for c in ch if c.part == M.BODY]; bodyP = np.vstack([c.P for c in body]) * 1000
    q = _plane_cut(body, 2, D.MAG_HOME[2]); q = q[np.abs(q[:, 0]) < 16]
    log('seated round inside the magazine box: body at z %.0f spans y %.1f..%.1f below the action; round y %.1f..%.1f' % (D.MAG_HOME[2], q[q[:, 1] < 0][:, 1].min(),
        q[q[:, 1] < 0][:, 1].max(), lo[1], hi[1]))
    log('lowest body point y %.1f (source -149.7); body z %.1f..%.1f (source -424.5..760)' % (bodyP[:, 1].min(), bodyP[:, 2].min(), bodyP[:, 2].max()))
    q = _plane_cut(body, 1, D.GLOVE[1]); q = q[(np.abs(q[:, 0]) < 20) & (q[:, 2] < -20) & (q[:, 2] > -200)]
    log('wrist at the glove height y %.1f: z %.1f..%.1f (glove contact z %.1f)' % (D.GLOVE[1], q[:, 2].min(), q[:, 2].max(), D.GLOVE[2]))
    q = _plane_cut(body, 2, D.SUPPORT[2]); q = q[(np.abs(q[:, 0]) < 20)]
    q = q[q[:, 1] < 30]
    log('fore-end at the support z %.0f: y %.1f..%.1f (support y %.1f)' % (D.SUPPORT[2], q[:, 1].min(), q[:, 1].max(), D.SUPPORT[1]))
    # nothing of the gun may stand in the sight line (rear ring centre -> front dot), nor inside the rings
    allP = np.vstack([c.P for c in ch]) * 1000
    sl = D.sight_line_y(allP[:, 2]); inz = (allP[:, 2] > D.REAR_RING[2] - 30) & (allP[:, 2] < D.FRONT_DOT[2] + 5)
    log('highest point under the sight span: y %.1f; sight line y %.1f..%.1f; closest approach %.1f mm' % (allP[inz, 1].max(), D.FRONT_DOT[1], D.REAR_RING[1],
        (sl[inz] - allP[inz, 1]).min()))
    trig = pts(lambda c: c.name.startswith('trigger')) if not isinstance(ch[0], C.RawChart) else None
    if trig is not None: log('trigger z %.1f..%.1f y %.1f..%.1f (source z 5.6..29.7, y -42.3..-10.8)' % (trig[:, 2].min(), trig[:, 2].max(), trig[:, 1].min(), trig[:, 1].max()))
    log('muzzle: brake front z %.1f (datum %.1f) on the bore y %.1f' % (bodyP[np.abs(bodyP[:, 0]) < 6][:, 2].max(), D.MUZZLE[2], D.BORE_Y))


def do_bake(size=1024, ss=1, log=print):
    from . import s85_paint as PT
    ch = M.build(); t0 = time.time()
    scale, used = C.atlas.pack(ch, size)
    d = os.path.join(WORK, 'bake-%d-ss%d' % (size, ss)); os.makedirs(d, exist_ok=True)
    res = C.bake.bake(ch, PT.paint, size=size, ss=ss, cache_dir=os.path.join(WORK, 'cache'), ao_groups=PT.AO_GROUPS, log=log)
    C.bake.save(res, os.path.join(d, 'albedo.png'), os.path.join(d, 'surface.png'))
    for c in ch: c.metallic = PT.metallic(c)
    log('baked %d px ss%d: %.2f px/mm (%.2f px per world mm), atlas fill %.2f, coverage %.2f, %.0fs -> %s' % (size, ss, scale / 1000, scale / 1000 / D.SCALE, used,
        res['coverage'], time.time() - t0, d))
    return ch, d


PBR_BG = (.30, .32, .36)
CLOSEUPS = [('rec-r', (330, 90, 300), (15, 38, 170), 30), ('rec-l', (-330, 90, 300), (-15, 38, 170), 30),
            ('shroud-r', (200, 110, 90), (12, 45, 33), 24), ('shroud-l', (-200, 110, 90), (-12, 45, 33), 24),
            ('knob', (180, 120, 260), (30, 45, 180), 26), ('grip', (260, -60, 60), (0, -50, -80), 34), ('butt-r', (420, 40, -170), (19, -40, -300), 34),
            ('butt-l', (-420, 40, -170), (-19, -40, -300), 34), ('fore', (320, -40, 560), (0, 10, 420), 30), ('brake', (160, 110, 840), (0, 45, 735), 26),
            ('box', (240, -200, 220), (0, -25, 120), 30), ('top', (-100, 320, -100), (0, 50, 120), 40)]


def pbr_views(ch, d, out, tag):
    os.makedirs(out, exist_ok=True); sh = C.pbr_shader(os.path.join(d, 'albedo.png'), os.path.join(d, 'surface.png'))
    kw = dict(mode='pbr', shader=sh, background=PBR_BG, supersample=2)
    for name, tgt, half, size in (('right', FULL[0], FULL[1], (2400, 1000)), ('left', FULL[0], FULL[1], (2400, 1000)), ('top', FULL[0], FULL[1], (2400, 560)),
                                  ('right', (0, 30, 170), 160, (1600, 1100)), ('left', (0, 30, 170), 160, (1600, 1100)),
                                  ('right', (0, -40, -280), 180, (1600, 1100)), ('left', (0, -40, -280), 180, (1600, 1100))):
        cam = C.Ortho(name, tgt, half, size); img = cam.render(ch, **kw); img.save(os.path.join(out, '%s-%s-%d.png' % (tag, name, half)))
    C.persp(ch, EYE_34, TGT_34, size=(2200, 1300), fov=34, **kw).save(os.path.join(out, '%s-34.png' % tag))
    C.persp(ch, SHOOTER[0], SHOOTER[1], size=(2000, 1300), fov=50, **kw).save(os.path.join(out, '%s-shooter.png' % tag))
    for key, eye, tgt, fov in CLOSEUPS:
        C.persp(ch, eye, tgt, size=(1800, 1240), fov=fov, **kw).save(os.path.join(out, '%s-z-%s.png' % (tag, key)))


GUN_LEN = 1190.0 * D.SCALE


def _distance_sheet(ch, sh, path, title):
    """The gun in the headset: side views and a three-quarter view resampled to the pixels a Quest 3 gives it (about
    25 px per degree; the gun is 1.33 m long in the world) at 3, 6 and 10 m, shown blown up."""
    kw = dict(mode='pbr', shader=sh, background=PBR_BG, supersample=2)
    W, H = 2400, 1000; gun_px = 1190.0 / (2 * FULL[1]) * W
    tiles = []
    views = [('right', C.Ortho('right', FULL[0], FULL[1], (W, H)).render(ch, **kw)), ('left', C.Ortho('left', FULL[0], FULL[1], (W, H)).render(ch, **kw)),
             ('three-quarter', C.persp(ch, EYE_34, TGT_34, size=(W, H), fov=30, **kw))]
    for name, big in views:
        for metres in (1.5, 3, 6):
            px = 2 * np.degrees(np.arctan(GUN_LEN / 1000 / 2 / metres)) * 25.0; k = px / gun_px
            small = big.resize((max(1, round(W * k)), max(1, round(H * k))), Image.LANCZOS)
            up = max(1, int(760 / small.width)); img = small.resize((small.width * up, small.height * up), Image.NEAREST) if up > 1 else small
            if img.width > 760: img = img.resize((760, round(img.height * 760 / img.width)), Image.LANCZOS)
            canvas = Image.new('RGB', (760, 360), tuple(int(c * 255) for c in PBR_BG)); canvas.paste(img, ((760 - img.width) // 2, (360 - img.height) // 2))
            C.caption(canvas, '%s at %.1f m (gun %d px, shown %dx)' % (name, metres, round(px), up), 15); tiles.append(canvas)
    C.grid_sheet(tiles, 3, title=title).save(path)


def distance(d, out, tag='look'):
    from . import s85_paint as PT
    ch = M.build(); C.atlas.pack(ch, int(os.path.basename(d).split('-')[1]))
    for c in ch: c.metallic = PT.metallic(c)
    sh = C.pbr_shader(os.path.join(d, 'albedo.png'), os.path.join(d, 'surface.png'))
    _distance_sheet(ch, sh, os.path.join(out, '%s-distance.png' % tag), 'S85 MARSHLIGHT at game distance (Quest 3 pixels)')


def final(log=print):
    """2048 px, 2x supersampled bake, then install into SPEED WeaponSkins (first in the s85 skins list = default)."""
    import shutil
    ch, d = do_bake(2048, 2, log)
    bdir = os.path.join(os.path.dirname(EVID), 'backup'); os.makedirs(bdir, exist_ok=True)
    stamp = time.strftime('%Y%m%d_%H%M'); src = os.path.join(C.DEST, 'index.json')
    shutil.copy2(src, os.path.join(bdir, 'index.json.%s.bak' % stamp))   # not beside it: StreamingAssets ships every file
    entry, stats_ = C.install_skin('s85', M, ch, d, SKIN_ID, SKIN_LABEL, first=True, log=log)
    log('installed %s: %d triangles, %d vertices, slots %s' % (entry['file'], stats_['triangles'], stats_['vertices'], stats_['slots']))
    return ch, d


def _shot(charts, sh, cam=None, eye=None, tgt=None, size=(1600, 1000), fov=30):
    kw = dict(mode='pbr', shader=sh, background=PBR_BG, supersample=2)
    C.prime(sh, charts)
    if cam is not None: return cam.render(charts, **kw)
    return C.persp(charts, eye, tgt, size=size, fov=fov, **kw)


def evidence(log=print):
    """Renders of the INSTALLED skin (read back from WeaponSkins/): the per-round set."""
    ch, sh = C.installed_skin('s85', SKIN_ID); out = EVID; os.makedirs(out, exist_ok=True); t0 = time.time()

    def save(img, name, cap):
        C.caption(img, cap); path = os.path.join(out, name); img.save(path); log(path); return img
    big = (2800, 1170)
    save(_shot(ch, sh, C.Ortho('right', FULL[0], FULL[1], big)), 'marshlight-right.png', 'S85 MARSHLIGHT, right side (installed skin, read back from WeaponSkins)')
    save(_shot(ch, sh, C.Ortho('left', FULL[0], FULL[1], big)), 'marshlight-left.png', 'S85 MARSHLIGHT, left side')
    save(_shot(ch, sh, eye=EYE_34, tgt=TGT_34, size=(2400, 1500), fov=34), 'marshlight-34.png', 'S85 MARSHLIGHT, three-quarter front right')
    save(_shot(ch, sh, eye=SHOOTER[0], tgt=SHOOTER[1], size=(2400, 1500), fov=50), 'marshlight-shooter.png', 'S85 MARSHLIGHT, the shooter\'s view')
    for key in ('rec-r', 'rec-l', 'shroud-r', 'shroud-l', 'butt-r', 'butt-l'):
        _, eye, tgt, fov = [c for c in CLOSEUPS if c[0] == key][0]
        save(_shot(ch, sh, eye=eye, tgt=tgt, size=(1800, 1240), fov=fov), 'marshlight-z-%s.png' % key, 'relief close-up: %s' % key)
    tiles = []
    for tag, dz, rnd in (('at rest (round hidden: seated)', 0, False), ('bolt back 45 mm', 45.0, False), ('bolt back 90 mm (cycles at 75)', D.BOLT_TRAVEL_MAX, False)):
        cs = C.moved(ch, MOVING, dz=-dz); cs = [c for c in cs if rnd or c.part != ROUND]
        for view_name in ('right', 'left'):
            img = _shot(cs, sh, C.Ortho(view_name, (0, 10, 110), 230, (1300, 900))); C.caption(img, '%s, %s' % (tag, view_name)); tiles.append(img)
    loose = C.moved([c for c in ch if c.part == ROUND], {ROUND}, dy=D.LOAD_TARGET[1] - D.MAG_HOME[1] + 40)
    img = _shot(C.moved([c for c in ch if c.part != ROUND], MOVING, dz=-D.BOLT_TRAVEL_MAX) + loose, sh, eye=(300, 200, 330), tgt=(0, 50, 190), size=(1300, 900), fov=34)
    C.caption(img, 'loading: bolt open, the loose round held over the port'); tiles.append(img)
    img = _shot([c for c in ch if c.part == ROUND], sh, eye=(120, 40, 200), tgt=D.MAG_HOME, size=(1300, 900), fov=30)
    C.caption(img, 'the loose round (slot 13), as held / offered'); tiles.append(img)
    C.grid_sheet(tiles, 2, title='S85 MARSHLIGHT reload states (installed skin)').save(os.path.join(out, 'marshlight-reload-states.png'))
    log(os.path.join(out, 'marshlight-reload-states.png'))
    _distance_sheet(ch, sh, os.path.join(out, 'marshlight-distance.png'), 'S85 MARSHLIGHT at game distance (installed skin, Quest 3 pixels)')
    log(os.path.join(out, 'marshlight-distance.png'))
    check(ch, log)
    compare(ch, sh, log)
    log('evidence %.0fs' % (time.time() - t0))


def compare(ch, sh, log=print):
    """MARSHLIGHT next to LUTHIER (HEARTWOOD, previous default) and DT-11 Heirloom: same lights, background and WORLD scale."""
    rows = [('S85 MARSHLIGHT (new model and paint)', ch, sh, 's85')]
    for gun, skin, label in (('s85', 'luthier', 'S85 LUTHIER / HEARTWOOD (previous default)'), ('dt11', 'heirloom', 'DT-11 Heirloom (reference)')):
        r, rs = C.installed_skin(gun, skin); rows.append((label, r, rs, gun))
    tiles = []; closes = []
    lengths = [np.ptp(np.vstack([c.P for c in cs])[:, 2]) * 1000 * WORLD_SCALE[gun] for _, cs, _, gun in rows]
    half_world = max(lengths) * .53
    for label, cs, shd, gun in rows:
        P = np.vstack([c.P for c in cs]) * 1000; lo, hi = P.min(0), P.max(0); ctr = (lo + hi) / 2
        k = WORLD_SCALE[gun]; img = _shot(cs, shd, C.Ortho('right', (0, ctr[1], ctr[2]), half_world / k, (2200, 760)))
        C.caption(img, '%s, right side, same world scale' % label); tiles.append(img)
        tgt = {'s85': (0, 20, 120)}.get(gun, (0, ctr[1], lo[2] + (hi[2] - lo[2]) * .3))
        img = _shot(cs, shd, eye=(np.array(tgt) + np.array([400, 130, 260]) / k), tgt=tgt, size=(1100, 820), fov=30); C.caption(img, label + ', three-quarter close-up'); closes.append(img)
    C.grid_sheet(tiles, 1, title='Same lights, same world scale').save(os.path.join(EVID, 'compare-side.png')); log(os.path.join(EVID, 'compare-side.png'))
    C.grid_sheet(closes, 3, title='Close-ups, same lights').save(os.path.join(EVID, 'compare-closeups.png')); log(os.path.join(EVID, 'compare-closeups.png'))


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'greybox': greybox(sys.argv[2])
    elif cmd == 'gbcompare': gbcompare(sys.argv[2])
    elif cmd == 'stats': stats()
    elif cmd == 'final': final()
    elif cmd == 'evidence': evidence()
    elif cmd == 'distance': distance(os.path.join(WORK, 'bake-%s-ss%s' % (sys.argv[2], sys.argv[3])), sys.argv[4], sys.argv[5] if len(sys.argv) > 5 else 'look')
    elif cmd == 'look':
        size, ss = int(sys.argv[2]), int(sys.argv[3]); ch, d = do_bake(size, ss); pbr_views(ch, d, sys.argv[4], 'look')
    else: raise SystemExit(__doc__)

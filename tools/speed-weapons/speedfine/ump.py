"""UMP CARRION driver.

    cd ~/ashfall/speed/tools/speed-weapons
    PY=/home/you/miniconda3/envs/gunskins/bin/python
    $PY -m speedfine.ump greybox OUT_DIR        # ortho views with datums and the source ghost, close-ups, 3/4s, reload states
    $PY -m speedfine.ump stats                  # chart / triangle counts, bounding boxes, datum checks
    $PY -m speedfine.ump look 2048 1 OUT_DIR    # look-dev bake (work/bake-2048-ss1) + views and close-ups
    $PY -m speedfine.ump final                  # 2048 px ss2 bake, back up index.json, install CARRION into SPEED WeaponSkins
    $PY -m speedfine.ump evidence               # renders of the INSTALLED skin, reload states, comparison sheets
    $PY -m speedfine.ump distance 2048 1 OUT [TAG]          # game-distance sheet (3 / 6 / 10 m) from a look bake
    $PY -m speedfine.ump distance-installed OUT.png [TAG]   # the same from the installed skin
"""
import os, sys, time
import numpy as np
from PIL import Image
from . import common as C
from . import ump_datums as D
from . import ump_model as M
from .mk18 import ghost_edges

GREY = dict(poly=(.44, .45, .43), poly_in=(.13, .13, .14), cavity=(.04, .04, .04), rail=(.24, .24, .25), steel=(.62, .62, .64), steel_in=(.45, .45, .47),
            steel_dark=(.25, .25, .27), barrel=(.23, .23, .24), muzzle=(.28, .28, .30), grip=(.38, .39, .37), red=(.55, .08, .08), mag=(.17, .17, .18),
            follower=(.42, .42, .42), lips=(.30, .30, .31), brass=(.80, .62, .25), copper=(.72, .40, .25), carrier=(.56, .56, .58), carrier_dark=(.20, .20, .21),
            burlap=(.55, .45, .30), twine=(.70, .62, .45), rubber=(.08, .08, .08))
BG = (.36, .38, .42)
WORK = '/home/you/ashfall/campaign/speed/weapons/ump/work'
EVID = '/home/you/ashfall/campaign/speed/weapons/ump'
SKIN_ID, SKIN_LABEL = 'carrion', 'CARRION'
TGT_34, TGT_34RL = (0, -60, 0), (0, -60, 0)
EYE_34 = (1150, 560, 1050)          # whole gun, three-quarter front right
EYE_34RL = (-1150, 560, -1000)      # whole gun, three-quarter rear left
WORLD_SCALE = dict(ump=.7182, mp5=.684, mk18=.92, dt11=1.6)    # R23HandsWeapons.modelScales


def render_view(ch, src, name, tgt, half, size, datums=True, ghost=True):
    cam = C.Ortho(name, tgt, half, size)
    img = cam.render(ch, mode='material', colors=GREY, cull=True, supersample=2, background=BG)
    if ghost:
        e = ghost_edges(cam, src, size); a = np.asarray(img).copy(); a[e > 0] = (0, 230, 255); img = Image.fromarray(a)
    if datums: C.overlay_datums(img, cam, D.datum_list(), grid=50 if half > 150 else 10)
    return img, cam


def greybox(out):
    os.makedirs(out, exist_ok=True); t0 = time.time()
    ch = M.build(); src = C.source_charts('ump')
    print('charts %d, triangles %d, build %.1fs' % (len(ch), sum(len(c.T) for c in ch), time.time() - t0))
    for name in ('right', 'left', 'top', 'bottom'):
        img, _ = render_view(ch, src, name, (0, -90, 0), 500, (1800, 1000))
        C.caption(img, 'CARRION greybox, %s (cyan: the game\'s source art outline; marks: gameplay datums)' % name)
        img.save(os.path.join(out, 'gb-%s.png' % name))
    for name in ('front', 'rear'):
        img, _ = render_view(ch, src, name, (0, -90, 0), 240, (900, 900))
        C.caption(img, 'greybox, %s' % name); img.save(os.path.join(out, 'gb-%s.png' % name))
    for name, tgt, half, tag in (('right', (0, 20, 120), 170, 'receiver-r'), ('left', (0, 20, 120), 170, 'receiver-l'), ('right', (0, 60, 360), 110, 'front-r'),
                                 ('right', (0, 20, -280), 190, 'stock-r'), ('right', (0, -70, 30), 120, 'grip-r'), ('left', (0, 110, -20), 90, 'rearsight-l')):
        img, _ = render_view(ch, src, name, tgt, half, (1600, 1100), datums=False, ghost=False)
        C.caption(img, 'greybox close-up, %s' % tag); img.save(os.path.join(out, 'gb-zoom-%s.png' % tag))
    for tag, eye, tgt in (('34-fr', EYE_34, TGT_34), ('34-rl', EYE_34RL, TGT_34RL), ('34-fr-near', (520, 260, 600), (0, -30, 60)), ('34-rl-near', (-580, 260, -420), (0, -30, 20))):
        q = C.persp(ch, eye, tgt, size=(1800, 1100), fov=34, mode='material', colors=GREY, background=BG)
        C.caption(q, 'greybox, three-quarter %s' % tag); q.save(os.path.join(out, 'gb-%s.png' % tag))
    q = C.persp(ch, (-240, 330, -380), (0, 90, 80), size=(1800, 1100), fov=42, mode='material', colors=GREY, background=BG)
    C.caption(q, 'greybox, shooter\'s eye (behind and above, left)'); q.save(os.path.join(out, 'gb-shooter.png'))
    states = []
    for tag, chs in (('bolt back 75 mm (cycles)', C.moved(ch, {M.BOLT}, dz=-D.BOLT_CYCLE)), ('bolt back 90 mm (full)', C.moved(ch, {M.BOLT}, dz=-D.BOLT_TRAVEL_MAX)),
                     ('carrier recoil 38 mm (firing)', C.moved(ch, {M.CARRIER}, dz=-D.CARRIER_TRAVEL_MAX)), ('magazine out', [c for c in ch if c.part != M.MAG])):
        for name in ('right', 'left'):
            img, _ = render_view(chs, src, name, (0, -20, 110), 220, (1100, 900), datums=False, ghost=False)
            C.caption(img, '%s, %s' % (tag, name)); states.append(img)
    C.grid_sheet(states, 2, title='UMP CARRION greybox reload states').save(os.path.join(out, 'gb-reload-states.png'))
    print('wrote', out, '%.1fs' % (time.time() - t0))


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
    if any(getattr(c, 'name', '').startswith('knob') for c in ch):
        knob = pts(lambda c: c.part == M.BOLT and c.name.startswith('knob') and not c.name.startswith('knob.stem'))
    else:   # installed skin (unnamed slot meshes): the knob is the bolt slot's geometry outboard of the stem's end
        bolt = pts(lambda c: c.part == M.BOLT); xs = bolt[:, 0].min(); knob = bolt[bolt[:, 0] < xs + 2 * (D.CHARGING[0] - xs)]
        log('installed bolt slot: %d points, knob from x %.2f to %.2f' % (len(bolt), knob[:, 0].min(), knob[:, 0].max()))
    if len(knob):
        kc = (knob.min(0) + knob.max(0)) / 2
        log('knob centre %s (charging datum %s), off by %.2f mm; reach ok at rest: %s, at 90 mm: %s' % (kc.round(2), np.round(D.CHARGING, 2), np.linalg.norm(kc - D.CHARGING),
            D.reach_ok(kc, D.CHARGING, .18), D.reach_ok(kc - [0, 0, D.BOLT_TRAVEL_MAX], D.CHARGING, .18)))
    mag = [c for c in ch if c.part == M.MAG]; magP = pts(lambda c: c.part == M.MAG)
    lo, hi = magP.min(0), magP.max(0)
    log('mag bbox %s .. %s, bounds centre %s, home %s' % (lo.round(2), hi.round(2), ((lo + hi) / 2).round(3), np.round(D.MAG_HOME, 3)))
    if hasattr(M, 'slot_anchors') and not isinstance(mag[0], C.RawChart):
        anc = np.array(M.slot_anchors(ch)[('ump', 1)]); allp = np.vstack([magP, anc])
        log('mag anchor %s -> bounds centre with anchor %s' % (anc.round(3).tolist(), ((allp.min(0) + allp.max(0)) / 2).round(3)))
    log('feed axis (R24MagazineClearance.DownwardAxis replayed): %s; design axis %s' % (np.round(feed_axis(mag), 4), np.round(M._u((0, -1, M.MAG_T)), 4)))
    body = pts(lambda c: c.part == M.BODY)
    log('lowest body point y %.1f (source -151.9)' % body[:, 1].min())
    near = body[(np.abs(body[:, 2] - D.SUPPORT[2]) < 3) & (np.abs(body[:, 0]) < 12)]
    log('lowest body point at the support z: y %.1f (support y %.1f)' % (near[:, 1].min(), D.SUPPORT[1]))
    # the sight line: where the body's surface crosses the centre plane x = 0, between the aperture and the post
    cut = []
    for c in ch:
        if c.part != M.BODY: continue
        P = np.asarray(c.P, float) * 1000
        for e in range(3):
            a, b = P[c.T[:, e]], P[c.T[:, (e + 1) % 3]]; m = (a[:, 0] < 0) != (b[:, 0] < 0)
            t = -a[m, 0] / (b[m, 0] - a[m, 0]); cut.append(a[m] + (b[m] - a[m]) * t[:, None])
    cut = np.vstack(cut); cut = cut[(cut[:, 2] > D.REAR_SIGHT[2] + 12) & (cut[:, 2] < D.FRONT_SIGHT[2] - 14)]   # outside the aperture ring and the hood
    gap = D.sight_y(cut[:, 2]) - cut[:, 1]; i = np.argmin(gap)
    log('sight line clearance on the centre plane: %.1f mm at z %.1f (body y %.1f under line y %.1f)' % (gap[i], cut[i, 2], cut[i, 1], D.sight_y(cut[i, 2])))


def feed_axis(mag_charts):
    """R24MagazineClearance.DownwardAxis on the magazine mesh: the centres of the cross-sections at 56% and 83% of
    its height give the straight feed axis."""
    P = []; T = []; n = 0
    for c in mag_charts: P.append(np.asarray(c.P, float)); T.append(np.asarray(c.T) + n); n += len(c.P)
    P = np.vstack(P); T = np.vstack(T); lo, hi = P[:, 1].min(), P[:, 1].max()

    def centre(h):
        pts = []
        for e in range(3):
            a, b = P[T[:, e]], P[T[:, (e + 1) % 3]]; m = (a[:, 1] < h) != (b[:, 1] < h)
            t = (h - a[m, 1]) / (b[m, 1] - a[m, 1]); pts.append(a[m] + (b[m] - a[m]) * t[:, None])
        pts = np.vstack(pts); return (pts.min(0) + pts.max(0)) / 2
    low, high = centre(lo + .56 * (hi - lo)), centre(lo + .83 * (hi - lo)); d = low - high; s = max(1e-4, -d[1])
    v = np.array([np.clip(d[0] / s, -.45, .45), -1.0, np.clip(d[2] / s, -.72, .72)]); return v / np.linalg.norm(v)


def do_bake(size=1024, ss=1, log=print):
    from . import ump_paint as PT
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
CLOSEUPS = [('crow-r', (210, 70, 140), (24, 70, 60), 34), ('crow-l', (-210, 70, 140), (-24, 70, 60), 34),
            ('receiver-l', (-200, 140, 230), (-20, 70, 100), 30), ('port', (190, 90, 300), (15, 45, 180), 26),
            ('burlap', (-150, 170, -120), (0, 95, -230), 30), ('stock', (180, 40, -170), (0, 40, -300), 36), ('grip', (160, -60, 80), (0, -80, -30), 32),
            ('mag', (170, -180, 350), (10, -200, 230), 32), ('muzzle', (150, 150, 600), (0, 80, 400), 26), ('sights', (-90, 200, -150), (0, 130, 40), 40)]


def pbr_views(ch, d, out, tag):
    os.makedirs(out, exist_ok=True); sh = C.pbr_shader(os.path.join(d, 'albedo.png'), os.path.join(d, 'surface.png'))
    kw = dict(mode='pbr', shader=sh, background=PBR_BG, supersample=2)
    for name, tgt, half, size in (('right', (0, -90, 0), 500, (2000, 1100)), ('left', (0, -90, 0), 500, (2000, 1100)), ('top', (0, 0, 0), 500, (2000, 700)),
                                  ('right', (0, 20, 110), 170, (1600, 1100)), ('left', (0, 20, 110), 170, (1600, 1100))):
        cam = C.Ortho(name, tgt, half, size); img = cam.render(ch, **kw); img.save(os.path.join(out, '%s-%s-%d.png' % (tag, name, half)))
    C.persp(ch, (520, 260, 600), (0, -30, 60), size=(2000, 1200), fov=34, **kw).save(os.path.join(out, '%s-34.png' % tag))
    C.persp(ch, (-580, 260, -420), (0, -30, 20), size=(2000, 1200), fov=34, **kw).save(os.path.join(out, '%s-34rl.png' % tag))
    C.persp(ch, (-240, 330, -380), (0, 90, 80), size=(2000, 1200), fov=42, **kw).save(os.path.join(out, '%s-shooter.png' % tag))
    for key, eye, tgt, fov in CLOSEUPS:
        C.persp(ch, eye, tgt, size=(1800, 1240), fov=fov, **kw).save(os.path.join(out, '%s-z-%s.png' % (tag, key)))


FULL = ((0, -90, 3), 500)          # whole-gun ortho target and half width (model mm)
GUN_Z = (-453.5, 460.0)            # butt pad to muzzle (model mm)


def distance_sheet(ch, sh, path, title):
    """The gun as another player sees it in the headset: both side views rendered large, then resampled to the pixels
    the UMP covers on a Quest 3 (about 25 px per degree) at 3, 6 and 10 m. Its world length is (GUN_Z span) x the
    model scale, .656 m, so 312, 156 and 94 px. Each is shown again blown up 3x with nearest-neighbour."""
    L = (GUN_Z[1] - GUN_Z[0]) * D.SCALE / 1000.0; tiles = []
    for name in ('right', 'left'):
        big = _shot(ch, sh, C.Ortho(name, FULL[0], FULL[1], (2000, 1100)))
        gun_px = (GUN_Z[1] - GUN_Z[0]) / (2 * FULL[1]) * 2000
        for metres in (3, 6, 10):
            px = 2 * np.degrees(np.arctan(L / 2 / metres)) * 25.0; k = px / gun_px
            small = big.resize((max(1, round(2000 * k)), max(1, round(1100 * k))), Image.LANCZOS)
            img = small.resize((small.width * 3, small.height * 3), Image.NEAREST)
            canvas = Image.new('RGB', (1440, 760), tuple(int(c * 255) for c in PBR_BG)); canvas.paste(img, ((1440 - img.width) // 2, (760 - img.height) // 2))
            C.caption(canvas, '%s side at %d m (gun %d px long in the headset, shown 3x)' % (name, metres, round(px))); tiles.append(canvas)
    C.grid_sheet(tiles, 3, title=title).save(path); return path


def distance(d, out, tag='look'):
    """distance_sheet for a look-dev bake of the current model and paint."""
    from . import ump_paint as PT
    ch = M.build(); C.atlas.pack(ch, int(os.path.basename(d).split('-')[1]))
    for c in ch: c.metallic = PT.metallic(c)
    sh = C.pbr_shader(os.path.join(d, 'albedo.png'), os.path.join(d, 'surface.png'))
    return distance_sheet(ch, sh, os.path.join(out, '%s-distance.png' % tag), 'UMP CARRION at game distance (%s)' % tag)


def final(log=print):
    """2048 px, 2x supersampled bake, then install into SPEED WeaponSkins (first in the ump skins list)."""
    import shutil
    ch, d = do_bake(2048, 2, log)
    bdir = os.path.join(EVID, 'backup'); os.makedirs(bdir, exist_ok=True)
    stamp = time.strftime('%Y%m%d_%H%M'); src = os.path.join(C.DEST, 'index.json')
    shutil.copy2(src, os.path.join(bdir, 'index.json.%s.bak' % stamp))   # not beside it: StreamingAssets ships every file
    entry, stats_ = C.install_skin('ump', M, ch, d, SKIN_ID, SKIN_LABEL, first=True, log=log)
    log('installed %s: %d triangles, %d vertices, slots %s' % (entry['file'], stats_['triangles'], stats_['vertices'], stats_['slots']))
    return ch, d


def _shot(charts, sh, cam=None, eye=None, tgt=None, size=(1600, 1000), fov=30):
    kw = dict(mode='pbr', shader=sh, background=PBR_BG, supersample=2)
    C.prime(sh, charts)
    if cam is not None: return cam.render(charts, **kw)
    return C.persp(charts, eye, tgt, size=size, fov=fov, **kw)


def evidence(log=print):
    """Renders of the INSTALLED skin (read back from WeaponSkins/), reload states and the comparison sheets."""
    ch, sh = C.installed_skin('ump', SKIN_ID); out = EVID; t0 = time.time()

    def save(img, name, cap):
        C.caption(img, cap); path = os.path.join(out, name); img.save(path); log(path); return img
    big = (2400, 1320)
    save(_shot(ch, sh, C.Ortho('right', (0, -90, 0), 500, big)), 'carrion-right.png', 'UMP CARRION, right side (installed skin, read back from WeaponSkins)')
    save(_shot(ch, sh, C.Ortho('left', (0, -90, 0), 500, big)), 'carrion-left.png', 'UMP CARRION, left side')
    save(_shot(ch, sh, C.Ortho('top', (0, 0, 0), 500, (2400, 800))), 'carrion-top.png', 'UMP CARRION, top')
    save(_shot(ch, sh, eye=(520, 260, 600), tgt=(0, -30, 60), size=(2400, 1400), fov=34), 'carrion-34.png', 'UMP CARRION, three-quarter front right')
    save(_shot(ch, sh, eye=(-580, 260, -420), tgt=(0, -30, 20), size=(2400, 1400), fov=34), 'carrion-34-rear-left.png', 'UMP CARRION, three-quarter rear left')
    save(_shot(ch, sh, eye=(-240, 330, -380), tgt=(0, 90, 80), size=(2400, 1400), fov=42), 'carrion-shooter.png', 'UMP CARRION, the shooter\'s view (behind and above, left)')
    save(_shot(ch, sh, C.Ortho('right', (0, 20, 110), 170, (1800, 1240))), 'carrion-receiver-right.png', 'receiver, right: port with carrier and bolt, crow, handguard rail')
    save(_shot(ch, sh, C.Ortho('left', (0, 20, 110), 170, (1800, 1240))), 'carrion-receiver-left.png', 'receiver, left: oxblood charging knob in its slot, selector, crow')
    for key, eye, tgt, fov in CLOSEUPS:
        save(_shot(ch, sh, eye=eye, tgt=tgt, size=(1800, 1240), fov=fov), 'carrion-z-%s.png' % key, 'close-up: %s' % key)
    tiles = []
    for tag, dz, cz, mag in (('at rest', 0, 0, True), ('bolt back 75 mm: the action cycles', D.BOLT_CYCLE, 0, True), ('bolt back 90 mm: full travel', D.BOLT_TRAVEL_MAX, 0, True),
                             ('firing: carrier back 38 mm', 0, D.CARRIER_TRAVEL_MAX, True), ('magazine out (slot 1 hidden)', 0, 0, False)):
        cs = C.moved(C.moved(ch, {'ump#2'}, dz=-dz), {'ump#4'}, dz=-cz); cs = [c for c in cs if mag or c.part != 'ump#1']
        for view_name in ('right', 'left'):
            img = _shot(cs, sh, C.Ortho(view_name, (0, -40, 110), 210, (1100, 860))); C.caption(img, '%s, %s' % (tag, view_name)); tiles.append(img)
    loose = C.moved([c for c in ch if c.part == 'ump#1'], {'ump#1'}, dy=-160, dz=60)
    img = _shot([c for c in ch if c.part != 'ump#1'] + loose, sh, eye=(380, -440, 460), tgt=(0, -120, 200), size=(1100, 860), fov=40)
    C.caption(img, 'magazine out: the well from below, the loose magazine'); tiles.append(img)
    img = _shot(C.moved(ch, {'ump#2'}, dz=-D.BOLT_TRAVEL_MAX), sh, eye=(230, 120, 330), tgt=(10, 45, 185), size=(1100, 860), fov=30)
    C.caption(img, 'bolt back 90 mm: open port, chamber and top round'); tiles.append(img)
    C.grid_sheet(tiles, 2, title='UMP CARRION reload states (installed skin)').save(os.path.join(out, 'carrion-reload-states.png')); log(os.path.join(out, 'carrion-reload-states.png'))
    check(ch, log)
    compare(ch, sh, log)
    log('evidence %.0fs' % (time.time() - t0))


def compare(ch, sh, log=print):
    """CARRION next to UMP ANARCHY, MP5 BANSHEE and DT-11 Heirloom: same lights, background and WORLD scale."""
    rows = [('UMP CARRION (new model and paint)', ch, sh, 'ump')]
    for gun, skin, label in (('ump', 'anarchy', 'UMP ANARCHY (previous default)'), ('mp5', 'banshee', 'MP5 BANSHEE (W2)'), ('dt11', 'heirloom', 'DT-11 Heirloom (the bar)')):
        r, rs = C.installed_skin(gun, skin); rows.append((label, r, rs, gun))
    tiles = []; closes = []
    lengths = [np.ptp(np.vstack([c.P for c in cs])[:, 2]) * 1000 * WORLD_SCALE[gun] for _, cs, _, gun in rows]
    half_world = max(lengths) * .53
    for label, cs, shd, gun in rows:
        P = np.vstack([c.P for c in cs]) * 1000; lo, hi = P.min(0), P.max(0); ctr = (lo + hi) / 2
        k = WORLD_SCALE[gun]; img = _shot(cs, shd, C.Ortho('right', (0, ctr[1], ctr[2]), half_world / k, (2000, 700)))
        C.caption(img, '%s, right side, same world scale' % label); tiles.append(img)
        tgt = {'ump': (0, 30, 60), 'mp5': (0, 20, 60)}.get(gun, (0, ctr[1], lo[2] + (hi[2] - lo[2]) * .38))
        img = _shot(cs, shd, eye=(np.array(tgt) + np.array([420, 120, 300]) / k), tgt=tgt, size=(1100, 820), fov=30); C.caption(img, label + ', three-quarter close-up'); closes.append(img)
    C.grid_sheet(tiles, 1, title='Same lights, same world scale').save(os.path.join(EVID, 'compare-side.png')); log(os.path.join(EVID, 'compare-side.png'))
    C.grid_sheet(closes, 2, title='Close-ups, same lights').save(os.path.join(EVID, 'compare-closeups.png')); log(os.path.join(EVID, 'compare-closeups.png'))


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'greybox': greybox(sys.argv[2])
    elif cmd == 'stats': stats()
    elif cmd == 'final': final()
    elif cmd == 'evidence': evidence()
    elif cmd == 'distance': print(distance(os.path.join(WORK, 'bake-%s-ss%s' % (sys.argv[2], sys.argv[3])), sys.argv[4], sys.argv[5] if len(sys.argv) > 5 else 'look'))
    elif cmd == 'distance-installed':
        ch, sh = C.installed_skin('ump', SKIN_ID); print(distance_sheet(ch, sh, sys.argv[2], 'UMP CARRION at game distance (%s)' % (sys.argv[3] if len(sys.argv) > 3 else 'installed')))
    elif cmd == 'look':
        size, ss = int(sys.argv[2]), int(sys.argv[3]); ch, d = do_bake(size, ss); pbr_views(ch, d, sys.argv[4], 'look')
    else: raise SystemExit(__doc__)

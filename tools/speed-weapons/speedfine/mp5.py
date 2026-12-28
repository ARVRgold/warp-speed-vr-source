"""MP5 BANSHEE driver.

    cd ~/ashfall/speed/tools/speed-weapons
    PY=/home/you/miniconda3/envs/gunskins/bin/python
    $PY -m speedfine.mp5 greybox OUT_DIR        # 6 ortho views + close-ups + 3/4 + reload states, datums and source ghost
    $PY -m speedfine.mp5 stats                  # chart / triangle counts, bounding boxes, reach checks
    $PY -m speedfine.mp5 look 2048 1 OUT_DIR    # look-dev bake (work/bake-2048-ss1) + views and paint close-ups
    $PY -m speedfine.mp5 final                  # 2048 px ss2 bake, back up index.json, install BANSHEE into SPEED WeaponSkins
    $PY -m speedfine.mp5 evidence               # renders of the INSTALLED skin, reload states, comparison sheets
"""
import os, sys, time
import numpy as np
from PIL import Image
from . import common as C
from . import mp5_datums as D
from . import mp5_model as M
from .mk18 import ghost_edges

GREY = dict(paint=(.34, .35, .37), paint_in=(.13, .13, .14), cavity=(.04, .04, .04), rail=(.62, .62, .64), steel=(.62, .62, .64), steel_in=(.45, .45, .47),
            steel_dark=(.25, .25, .27), drum=(.66, .66, .68), barrel=(.23, .23, .24), muzzle=(.28, .28, .30), polymer=(.21, .21, .22), tape=(.16, .16, .17),
            red=(.85, .12, .12), tartan=(.62, .16, .16), leather=(.11, .10, .10), rubber=(.08, .08, .08), stud=(.80, .80, .82), eyelet=(.70, .70, .72),
            lace=(.70, .08, .08), pinsteel=(.74, .74, .76), magsteel=(.27, .28, .30), follower=(.42, .42, .42), lips=(.52, .52, .54), brass=(.80, .62, .25),
            copper=(.72, .40, .25), carrier=(.56, .56, .58), carrier_dark=(.20, .20, .21))
BG = (.36, .38, .42)
WORK = '/home/you/ashfall/campaign/speed/weapons/mp5/work'
EVID = '/home/you/ashfall/campaign/speed/weapons/mp5'
SKIN_ID, SKIN_LABEL = 'banshee', 'BANSHEE'
WORLD_SCALE = dict(mp5=.684, mk18=.92, dt11=1.6)    # R23HandsWeapons.modelScales: world size = model size x scale


def render_view(ch, src, name, tgt, half, size, datums=True, ghost=True):
    cam = C.Ortho(name, tgt, half, size)
    img = cam.render(ch, mode='material', colors=GREY, cull=True, supersample=2, background=BG)
    if ghost:
        e = ghost_edges(cam, src, size); a = np.asarray(img).copy(); a[e > 0] = (0, 230, 255); img = Image.fromarray(a)
    if datums: C.overlay_datums(img, cam, D.datum_list(), grid=50 if half > 150 else 10)
    return img, cam


def greybox(out):
    os.makedirs(out, exist_ok=True); t0 = time.time()
    ch = M.build(); src = C.source_charts('mp5')
    print('charts %d, triangles %d, build %.1fs' % (len(ch), sum(len(c.T) for c in ch), time.time() - t0))
    P = np.vstack([c.P for c in ch]) * 1000; lo, hi = P.min(0), P.max(0); ctr = (lo + hi) / 2; L = hi[2] - lo[2]
    for name in ('right', 'left', 'top', 'bottom'):
        img, _ = render_view(ch, src, name, ctr, L * .54, (1800, 900))
        C.caption(img, 'BANSHEE greybox, %s (cyan: the game\'s source art outline; marks: gameplay datums)' % name)
        img.save(os.path.join(out, 'gb-%s.png' % name))
    for name in ('front', 'rear'):
        img, _ = render_view(ch, src, name, (0, -50, 0), 175, (820, 820))
        C.caption(img, 'greybox, %s' % name); img.save(os.path.join(out, 'gb-%s.png' % name))
    for name, tgt, half, tag in (('right', (0, -20, 90), 190, 'receiver-r'), ('left', (0, -20, 90), 190, 'receiver-l'), ('right', (0, 50, 470), 130, 'front-r'),
                                 ('right', (0, -10, -270), 190, 'stock-r'), ('right', (0, -130, 0), 120, 'grip-r')):
        img, _ = render_view(ch, src, name, tgt, half, (1600, 1100), datums=False, ghost=False)
        C.caption(img, 'greybox close-up, %s' % tag); img.save(os.path.join(out, 'gb-zoom-%s.png' % tag))
    q = C.persp(ch, (560, 300, 640), (0, -10, 120), size=(1800, 1100), fov=32, mode='material', colors=GREY, background=BG)
    C.caption(q, 'greybox, three-quarter front right'); q.save(os.path.join(out, 'gb-34-fr.png'))
    q = C.persp(ch, (-600, 300, -420), (0, -10, 80), size=(1800, 1100), fov=32, mode='material', colors=GREY, background=BG)
    C.caption(q, 'greybox, three-quarter rear left'); q.save(os.path.join(out, 'gb-34-rl.png'))
    q = C.persp(ch, (-260, 330, -330), (0, 80, 60), size=(1800, 1100), fov=40, mode='material', colors=GREY, background=BG)
    C.caption(q, 'greybox, shooter\'s eye (behind and above, left)'); q.save(os.path.join(out, 'gb-shooter.png'))
    states = []
    for tag, chs in (('bolt back 75 mm (cycles)', C.moved(ch, {M.BOLT}, dz=-D.BOLT_CYCLE)), ('bolt back 90 mm (full)', C.moved(ch, {M.BOLT}, dz=-D.BOLT_TRAVEL_MAX)),
                     ('magazine out', [c for c in ch if c.part != M.MAG])):
        for name in ('right', 'left'):
            img, _ = render_view(chs, src, name, (0, -30, 120), 230, (1100, 900), datums=False, ghost=False)
            C.caption(img, '%s, %s' % (tag, name)); states.append(img)
    C.grid_sheet(states, 2, title='MP5 BANSHEE greybox reload states').save(os.path.join(out, 'gb-reload-states.png'))
    print('wrote', out, '%.1fs' % (time.time() - t0))


def load_v2():
    """The installed v2 model source (work/mp5_model.v2.py) as a module, for side-by-sides."""
    import importlib.util
    spec = importlib.util.spec_from_file_location('speedfine.mp5_model_v2', os.path.join(WORK, 'mp5_model.v2.py'))
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m


def gbcompare(out):
    """Grey-box gate: v2 (installed) and the current model in the same views at the same scale, source ghost on."""
    os.makedirs(out, exist_ok=True); src = C.source_charts('mp5'); old = load_v2().build(); new = M.build()
    tiles = []
    for tag, ch in (('v2 (installed BANSHEE)', old), ('v3 (shape pass)', new)):
        img, _ = render_view(ch, src, 'right', (0, -60, 85), 575, (1900, 950), datums=True)
        C.caption(img, '%s, right side (cyan: source outline)' % tag); tiles.append(img)
    C.grid_sheet(tiles, 1, title='MP5 grey-box, v2 above, v3 below, same scale').save(os.path.join(out, 'gbcmp-side.png'))
    tiles = []
    for tag, ch in (('v2', old), ('v3', new)):
        for name in ('front', 'rear'):
            img, _ = render_view(ch, src, name, (0, -60, 0), 175, (700, 700), datums=False, ghost=False); C.caption(img, '%s %s' % (tag, name)); tiles.append(img)
    C.grid_sheet(tiles, 4, title='front and rear').save(os.path.join(out, 'gbcmp-ends.png'))
    tiles = []
    for tag, ch in (('v2', old), ('v3', new)):
        q = C.persp(ch, (560, 300, 640), (0, -10, 120), size=(1300, 800), fov=32, mode='material', colors=GREY, background=BG); C.caption(q, '%s three-quarter front right' % tag); tiles.append(q)
        q = C.persp(ch, (-600, 300, -420), (0, -10, 80), size=(1300, 800), fov=32, mode='material', colors=GREY, background=BG); C.caption(q, '%s three-quarter rear left' % tag); tiles.append(q)
    C.grid_sheet(tiles, 2, title='three-quarters').save(os.path.join(out, 'gbcmp-34.png'))
    print('wrote', out)


def stats():
    ch = M.build()
    by = {}
    for c in ch: by.setdefault(c.part, []).append(c)
    for p, cs in sorted(by.items()):
        P = np.vstack([c.P for c in cs]) * 1000
        print('%-8s charts %4d tris %7d  x %7.1f..%6.1f  y %7.1f..%6.1f  z %7.1f..%6.1f' % (p, len(cs), sum(len(c.T) for c in cs), P[:, 0].min(), P[:, 0].max(),
              P[:, 1].min(), P[:, 1].max(), P[:, 2].min(), P[:, 2].max()))
    groups = {}
    for c in ch: groups[c.name.split('.')[0].split('~')[0]] = groups.get(c.name.split('.')[0].split('~')[0], 0) + len(c.T)
    print('triangles by prefix:', sorted(groups.items(), key=lambda kv: -kv[1])[:25])
    knob = np.vstack([c.P for c in ch if c.name.startswith('paddle') and not c.name.startswith('paddle.stem')]) * 1000; kc = (knob.min(0) + knob.max(0)) / 2
    print('paddle centre', kc.round(1), 'bbox', knob.min(0).round(1), knob.max(0).round(1), 'handle reach ok:', D.reach_ok(kc, D.CHARGING, .18))
    magP = np.vstack([c.P for c in ch if c.part == M.MAG]) * 1000
    print('mag bbox', magP.min(0).round(1), magP.max(0).round(1), 'home', D.MAG_HOME, 'centreline at home y:', round(float(M.mag_zc(D.MAG_HOME[1])), 2))
    print('feed axis (R24MagazineClearance.DownwardAxis replayed): %s' % np.round(feed_axis([c for c in ch if c.part == M.MAG]), 4))
    anc = np.array(M.slot_anchors(ch)[('mp5', 5)]); allp = np.vstack([magP, anc])
    print('mag anchor', anc.round(2).tolist(), '-> bounds centre with anchor', ((allp.min(0) + allp.max(0)) / 2).round(2), 'home', np.round(D.MAG_HOME, 2))
    body = np.vstack([c.P for c in ch if c.part == M.BODY]) * 1000
    print('lowest body point y %.1f (source -221.9)' % body[:, 1].min())
    sup = D.SUPPORT; hg = np.vstack([c.P for c in ch if c.name.startswith('hg.s')]) * 1000; near = hg[np.abs(hg[:, 2] - sup[2]) < 3]
    print('handguard bottom at the support z: %.1f (support y %.1f)' % (near[:, 1].min(), sup[1]))


def feed_axis(mag_charts):
    """R24MagazineClearance.DownwardAxis on the magazine mesh: the centres of the cross-sections at 56% and 83% of
    its height (bounding box of every triangle edge crossing that height) give the straight feed axis."""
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
    """Build, pack, bake. Returns (charts, bake_dir)."""
    from . import mp5_paint as PT
    ch = M.build(); t0 = time.time()
    scale, used = C.atlas.pack(ch, size)
    d = os.path.join(WORK, 'bake-%d-ss%d' % (size, ss)); os.makedirs(d, exist_ok=True)
    res = C.bake.bake(ch, PT.paint, size=size, ss=ss, cache_dir=os.path.join(WORK, 'cache'), ao_groups=PT.AO_GROUPS, log=log)
    C.bake.save(res, os.path.join(d, 'albedo.png'), os.path.join(d, 'surface.png'))
    for c in ch: c.metallic = PT.metallic(c)
    log('baked %d px ss%d: %.2f px/mm, atlas fill %.2f, coverage %.2f, %.0fs -> %s' % (size, ss, scale / 1000, used, res['coverage'], time.time() - t0, d))
    return ch, d


PBR_BG = (.30, .32, .36)
CLOSEUPS = [('banshee', (-120, 60, -110), (-25, 20, -270), 34), ('banshee-r', (130, 60, -110), (25, 20, -270), 34),
            ('receiver', (-170, 150, 210), (-15, 55, 80), 30), ('port', (190, 90, 320), (15, 40, 190), 26),
            ('wrap', (170, -40, 520), (20, 30, 390), 30), ('grip', (150, -120, 60), (0, -130, -40), 32), ('mag', (160, -150, 380), (10, -150, 260), 32),
            ('muzzle', (140, 110, 760), (0, 70, 560), 26)]


def pbr_views(ch, d, out, tag):
    """The look-dev set: right, left, top, three-quarters, receiver and paint close-ups."""
    os.makedirs(out, exist_ok=True); sh = C.pbr_shader(os.path.join(d, 'albedo.png'), os.path.join(d, 'surface.png'))
    kw = dict(mode='pbr', shader=sh, background=PBR_BG, supersample=2)
    for name, tgt, half, size in (('right', (0, -60, 90), 560, (2000, 1000)), ('left', (0, -60, 90), 560, (2000, 1000)), ('top', (0, 0, 90), 560, (2000, 700)),
                                  ('right', (0, 0, 90), 170, (1600, 1100)), ('left', (0, 0, 90), 170, (1600, 1100)), ('left', (0, 0, -270), 175, (1600, 1100))):
        cam = C.Ortho(name, tgt, half, size); img = cam.render(ch, **kw); img.save(os.path.join(out, '%s-%s-%d.png' % (tag, name, half)))
    C.persp(ch, (560, 300, 640), (0, -15, 120), size=(2000, 1200), fov=32, **kw).save(os.path.join(out, '%s-34.png' % tag))
    C.persp(ch, (-600, 280, -420), (0, -15, 80), size=(2000, 1200), fov=34, **kw).save(os.path.join(out, '%s-34rl.png' % tag))
    for key, eye, tgt, fov in CLOSEUPS:
        C.persp(ch, eye, tgt, size=(1800, 1240), fov=fov, **kw).save(os.path.join(out, '%s-z-%s.png' % (tag, key)))


def final(log=print):
    """2048 px, 2x supersampled bake, then install into SPEED WeaponSkins (first in the mp5 skins list)."""
    import shutil
    ch, d = do_bake(2048, 2, log)
    bdir = os.path.join(EVID, 'backup'); os.makedirs(bdir, exist_ok=True)
    stamp = time.strftime('%Y%m%d_%H%M'); src = os.path.join(C.DEST, 'index.json')
    shutil.copy2(src, os.path.join(bdir, 'index.json.%s.bak' % stamp))   # not beside it: StreamingAssets ships every file
    entry, stats_ = C.install_skin('mp5', M, ch, d, SKIN_ID, SKIN_LABEL, first=True, log=log)
    log('installed %s: %d triangles, %d vertices, slots %s' % (entry['file'], stats_['triangles'], stats_['vertices'], stats_['slots']))
    return ch, d


def _shot(charts, sh, cam=None, eye=None, tgt=None, size=(1600, 1000), fov=30):
    kw = dict(mode='pbr', shader=sh, background=PBR_BG, supersample=2)
    C.prime(sh, charts)
    if cam is not None: return cam.render(charts, **kw)
    return C.persp(charts, eye, tgt, size=size, fov=fov, **kw)


def evidence(log=print):
    """Renders of the INSTALLED skin (read back from WeaponSkins/), reload states and the comparison sheets."""
    ch, sh = C.installed_skin('mp5', SKIN_ID); out = EVID; t0 = time.time()

    def save(img, name, cap):
        C.caption(img, cap); path = os.path.join(out, name); img.save(path); log(path); return img
    big = (2400, 1250)
    save(_shot(ch, sh, C.Ortho('right', (0, -60, 90), 560, big)), 'banshee-right.png', 'MP5 BANSHEE, right side (installed skin, read back from WeaponSkins)')
    save(_shot(ch, sh, C.Ortho('left', (0, -60, 90), 560, big)), 'banshee-left.png', 'MP5 BANSHEE, left side')
    save(_shot(ch, sh, C.Ortho('top', (0, 0, 90), 560, (2400, 800))), 'banshee-top.png', 'MP5 BANSHEE, top')
    save(_shot(ch, sh, eye=(560, 300, 640), tgt=(0, -15, 120), size=(2400, 1400), fov=32), 'banshee-34.png', 'MP5 BANSHEE, three-quarter front right')
    save(_shot(ch, sh, eye=(-600, 280, -420), tgt=(0, -15, 80), size=(2400, 1400), fov=34), 'banshee-34-rear-left.png', 'MP5 BANSHEE, three-quarter rear left')
    save(_shot(ch, sh, eye=(-260, 330, -330), tgt=(0, 80, 60), size=(2400, 1400), fov=40), 'banshee-shooter.png', 'MP5 BANSHEE, the shooter\'s view (behind and above, left)')
    save(_shot(ch, sh, C.Ortho('right', (0, 0, 90), 170, (1800, 1240))), 'banshee-receiver-right.png', 'receiver, right: port and bolt, claw mount, drum sight, magazine housing')
    save(_shot(ch, sh, C.Ortho('left', (0, 0, 90), 170, (1800, 1240))), 'banshee-receiver-left.png', 'receiver, left: red paddle handle in its slot (HK slap notch), selector')
    for key, eye, tgt, fov in CLOSEUPS:
        save(_shot(ch, sh, eye=eye, tgt=tgt, size=(1800, 1240), fov=fov), 'banshee-z-%s.png' % key, 'close-up: %s' % key)
    tiles = []
    for tag, dz, mag in (('at rest', 0, True), ('bolt back 75 mm: the action cycles', D.BOLT_CYCLE, True), ('bolt back 90 mm: full travel', D.BOLT_TRAVEL_MAX, True),
                         ('magazine out (slot 5 hidden)', 0, False)):
        cs = C.moved(ch, {'mp5#6'}, dz=-dz); cs = [c for c in cs if mag or c.part != 'mp5#5']
        for view_name in ('right', 'left'):
            img = _shot(cs, sh, C.Ortho(view_name, (0, -40, 110), 210, (1100, 860))); C.caption(img, '%s, %s' % (tag, view_name)); tiles.append(img)
    loose = C.moved([c for c in ch if c.part == 'mp5#5'], {'mp5#5'}, dy=-150, dz=70)
    img = _shot([c for c in ch if c.part != 'mp5#5'] + loose, sh, eye=(380, -420, 480), tgt=(0, -110, 230), size=(1100, 860), fov=40)
    C.caption(img, 'magazine out: the well from below, the loose magazine'); tiles.append(img)
    img = _shot(C.moved(ch, {'mp5#6'}, dz=-D.BOLT_TRAVEL_MAX), sh, eye=(230, 120, 330), tgt=(10, 40, 200), size=(1100, 860), fov=30)
    C.caption(img, 'bolt back 90 mm: open port, chamber and top round'); tiles.append(img)
    C.grid_sheet(tiles, 2, title='MP5 BANSHEE reload states (installed skin)').save(os.path.join(out, 'banshee-reload-states.png')); log(os.path.join(out, 'banshee-reload-states.png'))
    compare(ch, sh, log)
    log('evidence %.0fs' % (time.time() - t0))


def compare(ch, sh, log=print):
    """BANSHEE next to MP5 STATIC, MK18 BONEYARD and DT-11 Heirloom: same lights, background and WORLD scale."""
    rows = [('MP5 BANSHEE (new model and paint)', ch, sh, 'mp5')]
    for gun, skin, label in (('mp5', 'static', 'MP5 STATIC (previous default)'), ('mk18', 'boneyard', 'MK18 BONEYARD (W1 pilot)'), ('dt11', 'heirloom', 'DT-11 Heirloom (the bar)')):
        r, rs = C.installed_skin(gun, skin); rows.append((label, r, rs, gun))
    tiles = []; closes = []
    lengths = [np.ptp(np.vstack([c.P for c in cs])[:, 2]) * 1000 * WORLD_SCALE[gun] for _, cs, _, gun in rows]
    half_world = max(lengths) * .53       # every gun fits; one world mm is the same number of pixels in each row
    for label, cs, shd, gun in rows:
        P = np.vstack([c.P for c in cs]) * 1000; lo, hi = P.min(0), P.max(0); ctr = (lo + hi) / 2
        k = WORLD_SCALE[gun]; img = _shot(cs, shd, C.Ortho('right', (0, ctr[1], ctr[2]), half_world / k, (2000, 700)))
        C.caption(img, '%s, right side, same world scale' % label); tiles.append(img)
        tgt = {'mp5': (0, 20, 60), 'mk18': (0, -5, 85)}.get(gun, (0, ctr[1], lo[2] + (hi[2] - lo[2]) * .38))
        img = _shot(cs, shd, eye=(np.array(tgt) + np.array([420, 120, 300]) / k), tgt=tgt, size=(1100, 820), fov=30); C.caption(img, label + ', three-quarter close-up'); closes.append(img)
    C.grid_sheet(tiles, 1, title='Same lights, same world scale').save(os.path.join(EVID, 'compare-side.png')); log(os.path.join(EVID, 'compare-side.png'))
    C.grid_sheet(closes, 2, title='Close-ups, same lights').save(os.path.join(EVID, 'compare-closeups.png')); log(os.path.join(EVID, 'compare-closeups.png'))


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'greybox': greybox(sys.argv[2])
    elif cmd == 'stats': stats()
    elif cmd == 'gbcompare': gbcompare(sys.argv[2])
    elif cmd == 'final': final()
    elif cmd == 'evidence': evidence()
    elif cmd == 'look':   # fast look-dev bake + views: look SIZE SS OUT
        size, ss = int(sys.argv[2]), int(sys.argv[3]); ch, d = do_bake(size, ss); pbr_views(ch, d, sys.argv[4], 'look')
    else: raise SystemExit(__doc__)

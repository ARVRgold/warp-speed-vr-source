"""MK18 BONEYARD driver.

    cd ~/ashfall/speed/tools/speed-weapons
    PY=/home/you/miniconda3/envs/gunskins/bin/python
    $PY -m speedfine.mk18 greybox OUT_DIR        # 6 ortho views + 3/4 + reload states, datums and source ghost
    $PY -m speedfine.mk18 stats                  # chart / triangle counts, bounding boxes, reach checks
    $PY -m speedfine.mk18 look 2048 1 OUT_DIR    # look-dev bake (work/bake-2048-ss1) + views and paint close-ups
    $PY -m speedfine.mk18 final                  # 2048 px ss2 bake, back up index.json, install BONEYARD into SPEED WeaponSkins
    $PY -m speedfine.mk18 evidence               # renders of the INSTALLED skin, reload states, comparison with RIOT and Heirloom
"""
import os, sys, time
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from . import common as C
from . import mk18_datums as D
from . import mk18_model as M

GREY = dict(anod=(.34, .35, .37), anod_in=(.13, .13, .14), cavity=(.04, .04, .04), rail=(.30, .31, .33), cover=(.40, .41, .44), steel=(.62, .62, .64),
            steel_in=(.45, .45, .47), steel_dark=(.25, .25, .27), control=(.30, .30, .34), pink=(.95, .30, .60), grip=(.22, .22, .23), tube=(.31, .31, .33),
            stock=(.80, .76, .66), rubber=(.10, .10, .10), stud=(.78, .78, .80), pinsteel=(.72, .72, .74), barrel=(.23, .23, .24), muzzle=(.28, .28, .30),
            polymer=(.19, .19, .20), follower=(.42, .42, .42), lips=(.52, .52, .54), brass=(.80, .62, .25), copper=(.72, .40, .25), carrier=(.56, .56, .58),
            carrier_dark=(.20, .20, .21))
BG = (.36, .38, .42)
GHOST_BG = (1.0, 0.0, 1.0)


def ghost_edges(cam, src, size):
    """Silhouette edge of the game's source art in this view (cyan), to compare proportions."""
    im = cam.render(src, mode='material', colors=dict(src=(0, 0, 0), src_mag=(0, 0, 0)), cull=False, supersample=1, background=GHOST_BG)
    a = np.asarray(im).astype(int); mask = ~((a[..., 0] > 200) & (a[..., 1] < 60) & (a[..., 2] > 200))
    m = Image.fromarray((mask * 255).astype(np.uint8)); er = m.filter(ImageFilter.MinFilter(3))
    return np.asarray(m) ^ np.asarray(er)


def render_view(ch, src, name, tgt, half, size, datums=True, ghost=True):
    cam = C.Ortho(name, tgt, half, size)
    img = cam.render(ch, mode='material', colors=GREY, cull=True, supersample=2, background=BG)
    if ghost:
        e = ghost_edges(cam, src, size); a = np.asarray(img).copy(); a[e > 0] = (0, 230, 255); img = Image.fromarray(a)
    if datums: C.overlay_datums(img, cam, D.datum_list(), grid=50 if half > 150 else 10)
    return img, cam


def greybox(out):
    os.makedirs(out, exist_ok=True); t0 = time.time()
    ch = M.build(); src = C.source_charts('mk18')
    print('charts %d, triangles %d, build %.1fs' % (len(ch), sum(len(c.T) for c in ch), time.time() - t0))
    P = np.vstack([c.P for c in ch]) * 1000; lo, hi = P.min(0), P.max(0); ctr = (lo + hi) / 2; L = hi[2] - lo[2]
    shots = []
    for name in ('right', 'left', 'top', 'bottom'):
        img, _ = render_view(ch, src, name, ctr, L * .54, (1800, 820))
        C.caption(img, 'BONEYARD greybox, %s (cyan: the game\'s source art outline; boxes: gameplay datums)' % name)
        img.save(os.path.join(out, 'gb-%s.png' % name)); shots.append(img)
    for name in ('front', 'rear'):
        img, _ = render_view(ch, src, name, (0, -40, 0), 170, (820, 820))
        C.caption(img, 'greybox, %s' % name); img.save(os.path.join(out, 'gb-%s.png' % name))
    # clean (no overlays) right side at 1:1-ish detail for judging shapes
    for name, tgt, half, tag in (('right', (0, 0, 80), 200, 'receiver-r'), ('left', (0, 0, 80), 200, 'receiver-l'), ('right', (0, 30, 470), 150, 'front-r'),
                                 ('right', (0, 0, -250), 160, 'stock-r')):
        img, _ = render_view(ch, src, name, tgt, half, (1600, 1100), datums=False, ghost=False)
        C.caption(img, 'greybox close-up, %s' % tag); img.save(os.path.join(out, 'gb-zoom-%s.png' % tag))
    q = C.persp(ch, (620, 360, 720), (0, -10, 160), size=(1800, 1100), fov=30, mode='material', colors=GREY, background=BG)
    C.caption(q, 'greybox, three-quarter front right'); q.save(os.path.join(out, 'gb-34-fr.png'))
    q = C.persp(ch, (-640, 300, -420), (0, -10, 120), size=(1800, 1100), fov=30, mode='material', colors=GREY, background=BG)
    C.caption(q, 'greybox, three-quarter rear left'); q.save(os.path.join(out, 'gb-34-rl.png'))
    # reload states: bolt back to the cycle point and to full travel; magazine out
    states = []
    for tag, chs in (('bolt back 75 mm (cycles)', C.moved(ch, {M.BOLT}, dz=-D.BOLT_CYCLE)), ('bolt back 90 mm (full)', C.moved(ch, {M.BOLT}, dz=-D.BOLT_TRAVEL_MAX)),
                     ('magazine out', [c for c in ch if c.part != M.MAG])):
        for name in ('right', 'left'):
            img, _ = render_view(chs, src, name, (0, -20, 90), 220, (1100, 900), datums=False, ghost=False)
            C.caption(img, '%s, %s' % (tag, name)); states.append(img)
    C.grid_sheet(states, 2, title='MK18 BONEYARD greybox reload states').save(os.path.join(out, 'gb-reload-states.png'))
    print('wrote', out, '%.1fs' % (time.time() - t0))


def stats():
    ch = M.build()
    by = {}
    for c in ch: by.setdefault(c.part, []).append(c)
    for p, cs in sorted(by.items()):
        P = np.vstack([c.P for c in cs]) * 1000
        print('%-8s charts %4d tris %7d  x %7.1f..%6.1f  y %7.1f..%6.1f  z %7.1f..%6.1f' % (p, len(cs), sum(len(c.T) for c in cs), P[:, 0].min(), P[:, 0].max(),
              P[:, 1].min(), P[:, 1].max(), P[:, 2].min(), P[:, 2].max()))
    knob = np.vstack([c.P for c in ch if c.name.startswith('knob')]) * 1000; kc = (knob.min(0) + knob.max(0)) / 2
    print('knob centre', kc.round(1), 'handle reach ok:', D.reach_ok(kc, D.CHARGING, .18))
    magP = np.vstack([c.P for c in ch if c.part == M.MAG]) * 1000
    print('mag bbox', magP.min(0).round(1), magP.max(0).round(1), 'home', D.MAG_HOME)


WORK = '/home/you/ashfall/campaign/speed/weapons/mk18/work'


def do_bake(size=1024, ss=1, log=print):
    """Build, pack, bake. Returns (charts, bake_dir)."""
    from . import mk18_paint as PT
    ch = M.build(); t0 = time.time()
    scale, used = C.atlas.pack(ch, size)
    d = os.path.join(WORK, 'bake-%d-ss%d' % (size, ss)); os.makedirs(d, exist_ok=True)
    res = C.bake.bake(ch, PT.paint, size=size, ss=ss, cache_dir=os.path.join(WORK, 'cache'), ao_groups=PT.AO_GROUPS, log=log)
    C.bake.save(res, os.path.join(d, 'albedo.png'), os.path.join(d, 'surface.png'))
    for c in ch: c.metallic = PT.metallic(c)
    log('baked %d px ss%d: %.2f px/mm, atlas fill %.2f, coverage %.2f, %.0fs -> %s' % (size, ss, scale / 1000, used, res['coverage'], time.time() - t0, d))
    return ch, d


PBR_BG = (.30, .32, .36)


def pbr_views(ch, d, out, tag):
    """The look-dev set: right, left, three-quarter, receiver and paint close-ups."""
    os.makedirs(out, exist_ok=True); sh = C.pbr_shader(os.path.join(d, 'albedo.png'), os.path.join(d, 'surface.png'))
    kw = dict(mode='pbr', shader=sh, background=PBR_BG, supersample=2)
    shots = {}
    for name, tgt, half, size in (('right', (0, -40, 150), 560, (2000, 1000)), ('left', (0, -40, 150), 560, (2000, 1000)), ('top', (0, 0, 150), 560, (2000, 700)),
                                  ('right', (0, -5, 90), 165, (1600, 1100)), ('left', (0, -5, 90), 165, (1600, 1100)), ('right', (0, 40, 390), 175, (1600, 1000)),
                                  ('left', (0, 0, -250), 150, (1600, 1100))):
        cam = C.Ortho(name, tgt, half, size); img = cam.render(ch, **kw)
        key = '%s-%d' % (name, half); img.save(os.path.join(out, '%s-%s.png' % (tag, key))); shots[key] = img
    q = C.persp(ch, (640, 330, 760), (0, -15, 160), size=(2000, 1200), fov=30, **kw); q.save(os.path.join(out, '%s-34.png' % tag)); shots['34'] = q
    q = C.persp(ch, (-600, 260, -380), (0, -15, 120), size=(2000, 1200), fov=34, **kw); q.save(os.path.join(out, '%s-34rl.png' % tag)); shots['34rl'] = q
    for key, eye, tgt, fov in CLOSEUPS:
        q = C.persp(ch, eye, tgt, size=(1800, 1240), fov=fov, **kw); q.save(os.path.join(out, '%s-z-%s.png' % (tag, key))); shots['z-' + key] = q
    return shots


CLOSEUPS = [('skull', (-150, -10, 230), (-20, -26, 168), 26), ('web', (150, -5, 230), (20, -26, 168), 26), ('ribs', (260, 120, 470), (25, 35, 390), 30),
            ('stock', (-330, 140, -170), (-10, 0, -255), 30), ('muzzle', (160, 90, 820), (0, 45, 640), 26)]


EVID = '/home/you/ashfall/campaign/speed/weapons/mk18'
SKIN_ID, SKIN_LABEL = 'boneyard', 'BONEYARD'
WORLD_SCALE = dict(mk18=.92, dt11=1.6)    # R23HandsWeapons.modelScales: world size = model size x scale


def final(log=print):
    """2048 px, 2x supersampled bake, then install into SPEED WeaponSkins (first in the mk18 skins list)."""
    import shutil
    ch, d = do_bake(2048, 2, log)
    bdir = os.path.join(EVID, 'backup'); os.makedirs(bdir, exist_ok=True)
    stamp = time.strftime('%Y%m%d_%H%M'); src = os.path.join(C.DEST, 'index.json')
    shutil.copy2(src, os.path.join(bdir, 'index.json.%s.bak' % stamp))   # not beside it: StreamingAssets ships every file
    entry, stats = C.install_skin('mk18', M, ch, d, SKIN_ID, SKIN_LABEL, first=True, log=log)
    log('installed %s: %d triangles, %d vertices, slots %s' % (entry['file'], stats['triangles'], stats['vertices'], stats['slots']))
    return ch, d


def _shot(charts, sh, cam=None, eye=None, tgt=None, size=(1600, 1000), fov=30):
    kw = dict(mode='pbr', shader=sh, background=PBR_BG, supersample=2)
    C.prime(sh, charts)
    if cam is not None: return cam.render(charts, **kw)
    return C.persp(charts, eye, tgt, size=size, fov=fov, **kw)


def evidence(log=print):
    """Renders of the INSTALLED skin (read back from WeaponSkins/), reload states and the comparison sheets."""
    ch, sh = C.installed_skin('mk18', SKIN_ID); out = EVID; t0 = time.time()
    def save(img, name, cap):
        C.caption(img, cap); path = os.path.join(out, name); img.save(path); log(path); return img
    big = (2400, 1150)
    save(_shot(ch, sh, C.Ortho('right', (0, -40, 155), 560, big)), 'boneyard-right.png', 'MK18 BONEYARD, right side (installed skin, read back from WeaponSkins)')
    save(_shot(ch, sh, C.Ortho('left', (0, -40, 155), 560, big)), 'boneyard-left.png', 'MK18 BONEYARD, left side')
    save(_shot(ch, sh, C.Ortho('top', (0, 0, 155), 560, (2400, 800))), 'boneyard-top.png', 'MK18 BONEYARD, top')
    save(_shot(ch, sh, eye=(640, 330, 760), tgt=(0, -15, 160), size=(2400, 1400)), 'boneyard-34.png', 'MK18 BONEYARD, three-quarter front right')
    save(_shot(ch, sh, eye=(-640, 280, -420), tgt=(0, -15, 140), size=(2400, 1400), fov=32), 'boneyard-34-rear-left.png', 'MK18 BONEYARD, three-quarter rear left')
    save(_shot(ch, sh, C.Ortho('right', (0, -5, 85), 165, (1800, 1240))), 'boneyard-receiver-right.png', 'receiver, right: poured bone-white drips, ejection port and carrier, web and spider, pink mag catch')
    save(_shot(ch, sh, C.Ortho('left', (0, -5, 85), 165, (1800, 1240))), 'boneyard-receiver-left.png', 'receiver, left: pink side-charger knob in its slot, painted backbone in the flute, skull and crossbones')
    save(_shot(ch, sh, eye=(-150, -10, 230), tgt=(-20, -26, 168), size=(1800, 1240), fov=26), 'boneyard-paint-skull.png', 'paint close-up: hand-brushed skull, crossed bones, pink eyes and drips')
    save(_shot(ch, sh, eye=(150, -5, 230), tgt=(20, -26, 168), size=(1800, 1240), fov=26), 'boneyard-paint-web.png', 'paint close-up: spider web and pink spider on the right well panel')
    save(_shot(ch, sh, eye=(260, 120, 470), tgt=(25, 35, 390), size=(1800, 1240), fov=30), 'boneyard-paint-ribs.png', 'paint close-up: ribs rising from a backbone on the handguard (brush strokes, painted shading)')
    save(_shot(ch, sh, eye=(-330, 140, -170), tgt=(-10, 0, -255), size=(1800, 1240), fov=30), 'boneyard-paint-stock.png', 'paint close-up: bone stock, black flames with a pink pinstripe, studs, safety pin')
    save(_shot(ch, sh, eye=(160, 90, 820), tgt=(0, 45, 640), size=(1800, 1240), fov=26), 'boneyard-muzzle.png', 'close-up: fanged flash hider, soot and heat')
    # reload states (the game moves slot 7 back by BoltTravel and hides slot 6 while the magazine is out)
    tiles = []
    for tag, dz, mag in (('at rest', 0, True), ('bolt back 75 mm: the action cycles', D.BOLT_CYCLE, True), ('bolt back 90 mm: full travel', D.BOLT_TRAVEL_MAX, True),
                         ('magazine out (slot 6 hidden)', 0, False)):
        cs = C.moved(ch, {'mk18#7'}, dz=-dz); cs = [c for c in cs if mag or c.part != 'mk18#6']
        for view_name in ('right', 'left'):
            img = _shot(cs, sh, C.Ortho(view_name, (0, -10, 95), 175, (1100, 820))); C.caption(img, '%s, %s' % (tag, view_name)); tiles.append(img)
    loose = C.moved([c for c in ch if c.part == 'mk18#6'], {'mk18#6'}, dy=-60, dz=40)
    img = _shot([c for c in ch if c.part != 'mk18#6'] + loose, sh, eye=(420, -260, 420), tgt=(0, -70, 150), size=(1100, 820), fov=34)
    C.caption(img, 'magazine out: the well from below, the loose magazine'); tiles.append(img)
    img = _shot(C.moved(ch, {'mk18#7'}, dz=-D.BOLT_TRAVEL_MAX), sh, eye=(260, 140, 330), tgt=(10, 45, 150), size=(1100, 820), fov=30)
    C.caption(img, 'bolt back 90 mm: open port, chamber'); tiles.append(img)
    C.grid_sheet(tiles, 2, title='MK18 BONEYARD reload states (installed skin)').save(os.path.join(out, 'boneyard-reload-states.png')); log(os.path.join(out, 'boneyard-reload-states.png'))
    compare(ch, sh, log)
    log('evidence %.0fs' % (time.time() - t0))


def compare(ch, sh, log=print):
    """BONEYARD next to MK18 RIOT and DT-11 Heirloom: same lights, same background, same WORLD scale (model mm x scale)."""
    rows = [('MK18 BONEYARD (new model and paint)', ch, sh, 'mk18'), ]
    r, rs = C.installed_skin('mk18', 'riot'); rows.append(('MK18 RIOT (previous skin)', r, rs, 'mk18'))
    h, hs = C.installed_skin('dt11', 'heirloom'); rows.append(('DT-11 Heirloom (the bar)', h, hs, 'dt11'))
    tiles = []; closes = []
    lengths = [np.ptp(np.vstack([c.P for c in cs])[:, 2]) * 1000 * WORLD_SCALE[gun] for _, cs, _, gun in rows]
    half_world = max(lengths) * .53       # every gun fits; one world mm is the same number of pixels in each row
    for label, cs, shd, gun in rows:
        P = np.vstack([c.P for c in cs]) * 1000; lo, hi = P.min(0), P.max(0); ctr = (lo + hi) / 2
        k = WORLD_SCALE[gun]; img = _shot(cs, shd, C.Ortho('right', (0, ctr[1], ctr[2]), half_world / k, (2000, 760)))
        C.caption(img, '%s, right side, same world scale' % label); tiles.append(img)
        # receiver close-up at the same world mm per pixel
        tgt = (0, -5, 85) if gun == 'mk18' else (0, ctr[1], lo[2] + (hi[2] - lo[2]) * .38)
        img = _shot(cs, shd, eye=(np.array(tgt) + np.array([420, 120, 300]) / k), tgt=tgt, size=(1100, 820), fov=30); C.caption(img, label + ', three-quarter close-up'); closes.append(img)
    C.grid_sheet(tiles, 1, title='Same lights, same world scale').save(os.path.join(EVID, 'compare-side.png')); log(os.path.join(EVID, 'compare-side.png'))
    C.grid_sheet(closes, 3, title='Close-ups, same lights').save(os.path.join(EVID, 'compare-closeups.png')); log(os.path.join(EVID, 'compare-closeups.png'))


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'greybox': greybox(sys.argv[2])
    elif cmd == 'stats': stats()
    elif cmd == 'final': final()
    elif cmd == 'evidence': evidence()
    elif cmd == 'look':   # fast look-dev bake + views: look SIZE SS OUT
        size, ss = int(sys.argv[2]), int(sys.argv[3]); ch, d = do_bake(size, ss); pbr_views(ch, d, sys.argv[4], 'look')
    else: raise SystemExit(__doc__)

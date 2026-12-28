"""MATADORS DOLLHOUSE driver.

    cd ~/ashfall/speed/tools/speed-weapons
    PY=/home/you/miniconda3/envs/gunskins/bin/python
    $PY -m speedfine.matadors greybox OUT_DIR        # ortho views with datums and the source ghost, close-ups, 3/4s, the pair
    $PY -m speedfine.matadors stats                  # chart / triangle counts, bounding boxes, datum checks
    $PY -m speedfine.matadors look 2048 1 OUT_DIR    # look-dev bake (work/bake-2048-ss1) + views and close-ups
    $PY -m speedfine.matadors distance 2048 1 OUT    # the gun in Quest 3 pixels at 1.5 / 3 / 6 m
    $PY -m speedfine.matadors final                  # 2048 px ss2 bake, back up index.json, install DOLLHOUSE
    $PY -m speedfine.matadors evidence               # renders of the INSTALLED skin, the pair, comparison sheets

The matadors are a pair drawn with ONE unmirrored mesh in both hands (matadors_datums.py): reviews render both flanks.
"""
import os, sys, time
import numpy as np
from PIL import Image
from . import common as C
from . import matadors_datums as D
from . import matadors_model as M
from .mk18 import ghost_edges
from .cx4 import _plane_cut
from .uzis import _rot_x

GREY = dict(rec=(.36, .37, .39), barrel=(.30, .31, .33), cavity=(.04, .04, .04), silver=(.70, .70, .72), porcelain=(.92, .90, .84),
            wood=(.34, .22, .14))
BG = (.36, .38, .42)
WORK = '/home/you/ashfall/campaign/speed/weapons/matadors/work'
EVID = '/home/you/ashfall/campaign/speed/weapons/matadors/evidence'
SKIN_ID, SKIN_LABEL = 'dollhouse', 'DOLLHOUSE'
FULL = ((0, -5, 118), 280)
TGT_34 = (0, 0, 110)
EYE_34 = (640, 300, 700)
EYE_34RL = (-640, 330, -420)
SHOOTER = ((-130, 260, -420), (0, 60, 140))
PAIR_DX = 230.0
PAIR_EYE = ((0, 330, -620), (0, 40, 200))
WORLD_SCALE = dict(matadors=.9, uzis=.65436, dt11=1.6, m1014=1.0)
ALL = {M.BODY}


def render_view(ch, src, name, tgt, half, size, datums=True, ghost=True):
    cam = C.Ortho(name, tgt, half, size)
    img = cam.render(ch, mode='material', colors=GREY, cull=True, supersample=2, background=BG)
    if ghost:
        e = ghost_edges(cam, src, size); a = np.asarray(img).copy(); a[e > 0] = (0, 230, 255); img = Image.fromarray(a)
    if datums: C.overlay_datums(img, cam, D.datum_list(), grid=50 if half > 150 else 10)
    return img, cam


def pair(ch):
    return C.moved(ch, ALL, dx=-PAIR_DX) + C.moved(ch, ALL, dx=PAIR_DX)


def ruedo():
    return C.installed_skin('matadors', 'ruedo')


def greybox(out):
    os.makedirs(out, exist_ok=True); t0 = time.time()
    ch = M.build(); src, _ = ruedo()
    print('charts %d, triangles %d, build %.1fs' % (len(ch), sum(len(c.T) for c in ch), time.time() - t0))
    for name in ('right', 'left', 'top', 'bottom'):
        img, _ = render_view(ch, src, name, FULL[0], FULL[1], (2000, 1300) if name in ('right', 'left') else (2000, 700))
        C.caption(img, 'MATADORS DOLLHOUSE greybox, %s (cyan: RUEDO outline, the fit the game was tuned to; marks: gameplay datums)' % name)
        img.save(os.path.join(out, 'gb-%s.png' % name))
    for name in ('front', 'rear'):
        img, _ = render_view(ch, src, name, (0, 0, 0), 150, (900, 1100))
        C.caption(img, 'greybox, %s' % name); img.save(os.path.join(out, 'gb-%s.png' % name))
    for name, tgt, half, tag in (('right', (0, 45, 40), 110, 'action-r'), ('left', (0, 45, 40), 110, 'action-l'), ('right', (0, 60, 310), 90, 'muzzle-r'),
                                 ('right', (0, -40, -70), 110, 'grip-r')):
        img, _ = render_view(ch, src, name, tgt, half, (1600, 1100), datums=False, ghost=False)
        C.caption(img, 'greybox close-up, %s' % tag); img.save(os.path.join(out, 'gb-zoom-%s.png' % tag))
    for tag, eye, tgt in (('34-fr', EYE_34, TGT_34), ('34-rl', EYE_34RL, TGT_34), ('34-fr-near', (330, 160, 420), (0, 50, 120)), ('34-muzzle', (160, 120, 620), (0, 60, 330))):
        q = C.persp(ch, eye, tgt, size=(1800, 1200), fov=34, mode='material', colors=GREY, background=BG)
        C.caption(q, 'greybox, three-quarter %s' % tag); q.save(os.path.join(out, 'gb-%s.png' % tag))
    q = C.persp(ch, SHOOTER[0], SHOOTER[1], size=(1800, 1200), fov=44, mode='material', colors=GREY, background=BG)
    C.caption(q, 'greybox, shooter\'s eye'); q.save(os.path.join(out, 'gb-shooter.png'))
    q = C.persp(pair(ch), PAIR_EYE[0], PAIR_EYE[1], size=(1800, 1200), fov=50, mode='material', colors=GREY, background=BG)
    C.caption(q, 'greybox, the pair'); q.save(os.path.join(out, 'gb-pair.png'))
    # same-scale compare with RUEDO
    so, ssh = ruedo(); tiles = []
    for label, cs, kw in (('DOLLHOUSE grey box', ch, dict(mode='material', colors=GREY)), ('RUEDO (current default)', so, dict(mode='pbr', shader=ssh))):
        cam = C.Ortho('right', FULL[0], FULL[1], (1800, 1150)); img = cam.render(cs, cull=False, supersample=2, background=BG, **kw)
        C.caption(img, label + ', right side, same scale'); tiles.append(img)
    C.grid_sheet(tiles, 1, title='MATADORS shape: new grey box vs RUEDO').save(os.path.join(out, 'gb-compare.png'))
    print('wrote', out, '%.1fs' % (time.time() - t0))


def stats():
    ch = M.build()
    P = np.vstack([c.P for c in ch]) * 1000
    print('charts %d triangles %d  x %.1f..%.1f y %.1f..%.1f z %.1f..%.1f' % (len(ch), sum(len(c.T) for c in ch), *np.ravel(list(zip(P.min(0), P.max(0))))))
    groups = {}
    for c in ch: k = c.name.split('.')[0].split('~')[0]; groups[k] = groups.get(k, 0) + len(c.T)
    print('triangles by prefix:', sorted(groups.items(), key=lambda kv: -kv[1]))
    check(ch)


def check(ch, log=print):
    body = [c for c in ch if c.part == M.BODY]; P = np.vstack([c.P for c in body]) * 1000
    q = _plane_cut(body, 1, D.GLOVE[1]); q = q[(np.abs(q[:, 0]) < 2.0) & (q[:, 2] < -10) & (q[:, 2] > -160)]
    log('grip at the glove height y %.2f: back z %.1f, front z %.1f (glove contact z %.2f; RUEDO back about -100..-105)' % (D.GLOVE[1], q[:, 2].min(), q[:, 2].max(), D.GLOVE[2]))
    q = _plane_cut(body, 1, D.GLOVE[1]); q = q[(q[:, 2] < -15) & (q[:, 2] > -160)]
    log('grip width at the glove height: x %.1f..%.1f (RUEDO +-21)' % (q[:, 0].min(), q[:, 0].max()))
    log('right-side clearance to the up-flick cue (x %.1f): widest right point x %.1f; left %.1f' % (D.ARROW['x'] - D.ARROW['hw'], P[:, 0].max(), P[:, 0].min()))
    log('spin radius about the pivot: %.0f mm; z %.1f..%.1f, y %.1f..%.1f' % (D.spin_clear(P), P[:, 2].min(), P[:, 2].max(), P[:, 1].min(), P[:, 1].max()))
    q = _plane_cut(body, 2, D.MUZZLE[2] - 1.0); near = q[np.hypot(q[:, 0], q[:, 1] - D.BORE_Y) < 6.0]
    log('points within 6 mm of the muzzle datum 1 mm behind it (must be 0): %d' % len(near))
    q = _plane_cut(body, 2, D.FLASH[2]); near = q[np.hypot(q[:, 0], q[:, 1] - D.FLASH[1]) < 4.0]
    log('points within 4 mm of the flash anchor (must be 0): %d' % len(near))
    for s in D.SECRET:
        q = _plane_cut([c for c in body if not c.name.startswith(('bore', 'boreend'))], 2, s[2]); d = np.hypot(q[:, 0] - s[0], q[:, 1] - s[1])
        bx = np.sign(s[0]) * M.BX
        log('bore label %s: %.1f mm off the bore axis (bore r %.1f); nearest solid surface in its plane %.1f mm away' % (s, np.hypot(s[0] - bx, s[1] - M.BY), M.BORE_R, d.min()))


def do_bake(size=1024, ss=1, log=print):
    from . import matadors_paint as PT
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
CLOSEUPS = [('face-r', (200, 40, 60), (32, 34, 52), 24), ('face-l', (-200, 40, 60), (-32, 34, 52), 24),
            ('action-r', (330, 120, 160), (20, 45, 40), 34), ('action-l', (-330, 120, 160), (-20, 45, 40), 34),
            ('fe-r', (260, 0, 260), (26, 40, 185), 26), ('barrel-r', (260, 160, 380), (20, 70, 230), 30), ('hammers', (160, 230, -180), (0, 95, -10), 30),
            ('grip-r', (300, -60, -40), (10, -40, -85), 34), ('grip-l', (-300, -60, -40), (-10, -40, -85), 34), ('muzzle', (120, 110, 560), (0, 65, 360), 26)]


def pbr_views(ch, d, out, tag):
    os.makedirs(out, exist_ok=True); sh = C.pbr_shader(os.path.join(d, 'albedo.png'), os.path.join(d, 'surface.png'))
    kw = dict(mode='pbr', shader=sh, background=PBR_BG, supersample=2)
    for name, tgt, half, size in (('right', FULL[0], FULL[1], (2000, 1300)), ('left', FULL[0], FULL[1], (2000, 1300)), ('top', (0, 0, 118), 280, (2000, 700)),
                                  ('right', (0, 45, 40), 100, (1600, 1100)), ('left', (0, 45, 40), 100, (1600, 1100))):
        cam = C.Ortho(name, tgt, half, size); img = cam.render(ch, **kw); img.save(os.path.join(out, '%s-%s-%d.png' % (tag, name, half)))
    C.persp(ch, EYE_34, TGT_34, size=(2000, 1300), fov=34, **kw).save(os.path.join(out, '%s-34.png' % tag))
    C.persp(ch, EYE_34RL, TGT_34, size=(2000, 1300), fov=34, **kw).save(os.path.join(out, '%s-34rl.png' % tag))
    C.persp(ch, SHOOTER[0], SHOOTER[1], size=(2000, 1300), fov=44, **kw).save(os.path.join(out, '%s-shooter.png' % tag))
    for key, eye, tgt, fov in CLOSEUPS:
        C.persp(ch, eye, tgt, size=(1800, 1240), fov=fov, **kw).save(os.path.join(out, '%s-z-%s.png' % (tag, key)))


def _distance_sheet(ch, sh, path, title):
    kw = dict(mode='pbr', shader=sh, background=PBR_BG, supersample=2)
    W, H = 2000, 1300; P = np.vstack([c.P for c in ch]) * 1000; length_model = np.ptp(P[:, 2]); length = length_model * D.SCALE
    gun_px = length_model / (2 * FULL[1]) * W
    tiles = []
    views = [('right', C.Ortho('right', FULL[0], FULL[1], (W, H)).render(ch, **kw)), ('left', C.Ortho('left', FULL[0], FULL[1], (W, H)).render(ch, **kw)),
             ('three-quarter', C.persp(ch, EYE_34, TGT_34, size=(W, H), fov=30, **kw))]
    for name, big in views:
        for metres in (1.5, 3, 6):
            px = 2 * np.degrees(np.arctan(length / 1000 / 2 / metres)) * 25.0; k = px / gun_px
            small = big.resize((max(1, round(W * k)), max(1, round(H * k))), Image.LANCZOS)
            up = max(1, int(580 / small.width)); img = small.resize((small.width * up, small.height * up), Image.NEAREST)
            canvas = Image.new('RGB', (640, 400), tuple(int(c * 255) for c in PBR_BG)); canvas.paste(img, ((640 - img.width) // 2, (400 - img.height) // 2))
            C.caption(canvas, '%s at %.1f m (gun %d px, shown %dx)' % (name, metres, round(px), up), 15); tiles.append(canvas)
    C.grid_sheet(tiles, 3, title=title).save(path)


def distance(d, out, tag='look'):
    from . import matadors_paint as PT
    ch = M.build(); C.atlas.pack(ch, int(os.path.basename(d).split('-')[1]))
    for c in ch: c.metallic = PT.metallic(c)
    sh = C.pbr_shader(os.path.join(d, 'albedo.png'), os.path.join(d, 'surface.png'))
    _distance_sheet(ch, sh, os.path.join(out, '%s-distance.png' % tag), 'MATADORS DOLLHOUSE at game distance (Quest 3 pixels)')


def final(log=print):
    import shutil
    ch, d = do_bake(2048, 2, log)
    bdir = '/home/you/ashfall/campaign/speed/weapons/matadors/backup'; os.makedirs(bdir, exist_ok=True)
    stamp = time.strftime('%Y%m%d_%H%M'); src = os.path.join(C.DEST, 'index.json')
    shutil.copy2(src, os.path.join(bdir, 'index.json.%s.bak' % stamp))
    entry, stats_ = C.install_skin(D.PROFILE, M, ch, d, SKIN_ID, SKIN_LABEL, first=True, log=log)
    log('installed %s: %d triangles, %d vertices, slots %s' % (entry['file'], stats_['triangles'], stats_['vertices'], stats_['slots']))
    return ch, d


def _shot(charts, sh, cam=None, eye=None, tgt=None, size=(1600, 1000), fov=30):
    kw = dict(mode='pbr', shader=sh, background=PBR_BG, supersample=2)
    C.prime(sh, charts)
    if cam is not None: return cam.render(charts, **kw)
    return C.persp(charts, eye, tgt, size=size, fov=fov, **kw)


def evidence(log=print, full=True):
    """Renders of the INSTALLED skin (read back from WeaponSkins/): the per-round set, plus the full set at install."""
    ch, sh = C.installed_skin(D.PROFILE, SKIN_ID); out = EVID; os.makedirs(out, exist_ok=True); t0 = time.time()

    def save(img, name, cap):
        C.caption(img, cap); path = os.path.join(out, name); img.save(path); log(path); return img
    big = (2400, 1560)
    save(_shot(ch, sh, eye=EYE_34, tgt=TGT_34, size=big, fov=34), 'dollhouse-34.png', 'MATADORS DOLLHOUSE, three-quarter front right (installed skin, read back)')
    save(_shot(ch, sh, C.Ortho('right', (0, 45, 40), 100, (1800, 1240))), 'dollhouse-relief-right.png', 'action, right: cameo, lace and stitched relief')
    save(_shot(ch, sh, C.Ortho('left', (0, 45, 40), 100, (1800, 1240))), 'dollhouse-relief-left.png', 'action, left: the chipped face')
    if full:
        save(_shot(ch, sh, C.Ortho('right', FULL[0], FULL[1], big)), 'dollhouse-right.png', 'MATADORS DOLLHOUSE, right side')
        save(_shot(ch, sh, C.Ortho('left', FULL[0], FULL[1], big)), 'dollhouse-left.png', 'MATADORS DOLLHOUSE, left side')
        save(_shot(ch, sh, C.Ortho('top', (0, 0, 118), 280, (2400, 840))), 'dollhouse-top.png', 'MATADORS DOLLHOUSE, top')
        save(_shot(ch, sh, eye=EYE_34RL, tgt=TGT_34, size=big, fov=34), 'dollhouse-34-rear-left.png', 'three-quarter rear left')
        save(_shot(ch, sh, eye=SHOOTER[0], tgt=SHOOTER[1], size=big, fov=44), 'dollhouse-shooter.png', 'the shooter\'s view')
        save(_shot(pair(ch), sh, eye=PAIR_EYE[0], tgt=PAIR_EYE[1], size=big, fov=50), 'dollhouse-pair.png', 'the pair as held (same unmirrored mesh in both hands)')
        for key, eye, tgt, fov in CLOSEUPS:
            save(_shot(ch, sh, eye=eye, tgt=tgt, size=(1800, 1240), fov=fov), 'dollhouse-z-%s.png' % key, 'close-up: %s' % key)
    flick_sheet(ch, sh, os.path.join(out, 'dollhouse-reload-states.png')); log(os.path.join(out, 'dollhouse-reload-states.png'))
    _distance_sheet(ch, sh, os.path.join(out, 'dollhouse-distance.png'), 'MATADORS DOLLHOUSE at game distance (installed skin, Quest 3 pixels)')
    log(os.path.join(out, 'dollhouse-distance.png'))
    check(ch, log)
    compare(ch, sh, log)
    log('evidence %.0fs' % (time.time() - t0))


def flick_sheet(ch, sh, path):
    tiles = []
    for deg in (0, -60, -120, -180, -240, -300):
        cs = _rot_x(ch, deg, D.SPIN_PIVOT); img = _shot(cs, sh, C.Ortho('right', (0, -40, 90), 480, (1000, 760))); C.caption(img, 'up flick %d deg (right)' % deg); tiles.append(img)
    for view_name in ('right', 'left'):
        img = _shot(ch, sh, C.Ortho(view_name, (0, -30, -40), 120, (1000, 760))); C.caption(img, 'grip, guard and triggers, %s' % view_name); tiles.append(img)
    C.grid_sheet(tiles, 2, title='MATADORS DOLLHOUSE reload: the up flick (installed skin; nothing moves on the gun)').save(path)


def compare(ch, sh, log=print):
    rows = [('MATADORS DOLLHOUSE (new model and paint)', ch, sh, 'matadors')]
    for gun, skin, label in (('matadors', 'ruedo', 'MATADORS RUEDO (previous default)'), ('dt11', 'heirloom', 'DT-11 Heirloom (reference)')):
        r, rs = C.installed_skin(gun, skin); rows.append((label, r, rs, gun))
    tiles = []; closes = []
    lengths = [np.ptp(np.vstack([c.P for c in cs])[:, 2]) * 1000 * WORLD_SCALE[gun] for _, cs, _, gun in rows]
    half_world = max(lengths) * .53
    for label, cs, shd, gun in rows:
        P = np.vstack([c.P for c in cs]) * 1000; lo, hi = P.min(0), P.max(0); ctr = (lo + hi) / 2
        k = WORLD_SCALE[gun]; img = _shot(cs, shd, C.Ortho('right', (0, ctr[1], ctr[2]), half_world / k, (2000, 760)))
        C.caption(img, '%s, right side, same world scale' % label); tiles.append(img)
        tgt = {'matadors': (0, 40, 40)}.get(gun, (0, ctr[1], lo[2] + (hi[2] - lo[2]) * .38))
        img = _shot(cs, shd, eye=(np.array(tgt) + np.array([330, 100, 230]) / k), tgt=tgt, size=(1100, 820), fov=30); C.caption(img, label + ', three-quarter close-up'); closes.append(img)
    C.grid_sheet(tiles, 1, title='Same lights, same world scale').save(os.path.join(EVID, 'compare-side.png')); log(os.path.join(EVID, 'compare-side.png'))
    C.grid_sheet(closes, 3, title='Close-ups, same lights').save(os.path.join(EVID, 'compare-closeups.png')); log(os.path.join(EVID, 'compare-closeups.png'))


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'greybox': greybox(sys.argv[2])
    elif cmd == 'stats': stats()
    elif cmd == 'final': final()
    elif cmd == 'evidence': evidence(full=len(sys.argv) < 3 or sys.argv[2] != 'round')
    elif cmd == 'distance': distance(os.path.join(WORK, 'bake-%s-ss%s' % (sys.argv[2], sys.argv[3])), sys.argv[4], sys.argv[5] if len(sys.argv) > 5 else 'look')
    elif cmd == 'look':
        size, ss = int(sys.argv[2]), int(sys.argv[3]); ch, d = do_bake(size, ss); pbr_views(ch, d, sys.argv[4], 'look')
    else: raise SystemExit(__doc__)

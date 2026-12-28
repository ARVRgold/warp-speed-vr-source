"""DUAL UZIS COTTONMOUTH driver.

    cd ~/ashfall/speed/tools/speed-weapons
    PY=/home/you/miniconda3/envs/gunskins/bin/python
    $PY -m speedfine.uzis greybox OUT_DIR        # ortho views with datums and the source ghost, close-ups, 3/4s, the pair
    $PY -m speedfine.uzis gbcompare OUT_DIR      # grey box beside SALTLINE and the source at one scale
    $PY -m speedfine.uzis stats                  # chart / triangle counts, bounding boxes, datum checks
    $PY -m speedfine.uzis look 2048 1 OUT_DIR    # look-dev bake (work/bake-2048-ss1) + views and close-ups
    $PY -m speedfine.uzis distance 2048 1 OUT    # the gun in Quest 3 pixels at 1.5 / 3 / 6 m
    $PY -m speedfine.uzis final                  # 2048 px ss2 bake, back up index.json, install COTTONMOUTH into SPEED WeaponSkins
    $PY -m speedfine.uzis evidence               # renders of the INSTALLED skin, the pair, comparison sheets

The uzis are a pair drawn with ONE unmirrored mesh in both hands (see uzis_datums.py): every review renders both
flanks and the pair as the shooter sees it.
"""
import os, sys, time
import numpy as np
from PIL import Image
from . import common as C
from . import uzis_datums as D
from . import uzis_model as M
from .mk18 import ghost_edges
from .cx4 import feed_axis, _plane_cut

GREY = dict(rec=(.62, .52, .26), rec_in=(.13, .14, .14), cavity=(.04, .04, .04), carrier=(.30, .30, .31), steel=(.62, .62, .64), steel_dark=(.25, .25, .27),
            stud=(.70, .70, .72), frame=(.22, .22, .23), grip=(.28, .22, .18), mag=(.20, .21, .24), magbase=(.62, .52, .26), bone=(.85, .82, .72),
            shroud=(.24, .24, .25), comp=(.20, .20, .21), brass=(.78, .62, .28))
BG = (.36, .38, .42)
WORK = '/home/you/ashfall/campaign/speed/weapons/uzis/work'
EVID = '/home/you/ashfall/campaign/speed/weapons/uzis'
SKIN_ID, SKIN_LABEL = 'cottonmouth', 'COTTONMOUTH'
FULL = ((0, -60, 165), 330)          # whole-gun ortho target and half width (model mm)
TGT_34 = (0, -40, 150)
EYE_34 = (720, 330, 760)             # three-quarter front right
EYE_34RL = (-720, 360, -520)         # three-quarter rear left
SHOOTER = ((-150, 260, -400), (0, 60, 120))    # behind and above, a little left
PAIR_DX = 300.0                      # pair views: guns this far either side of the centre line (model mm; ~0.2 m world)
PAIR_EYE = ((0, 330, -620), (0, 40, 200))
WORLD_SCALE = dict(uzis=.65436, mp9=1.0, cx4=.855, ump=.7182, mp5=.684, mk18=.92, px4=.7, dt11=1.6)
MAG = M.MAG
ALL = {M.BODY, M.MAG}


def render_view(ch, src, name, tgt, half, size, datums=True, ghost=True):
    cam = C.Ortho(name, tgt, half, size)
    img = cam.render(ch, mode='material', colors=GREY, cull=True, supersample=2, background=BG)
    if ghost:
        e = ghost_edges(cam, src, size); a = np.asarray(img).copy(); a[e > 0] = (0, 230, 255); img = Image.fromarray(a)
    if datums: C.overlay_datums(img, cam, D.datum_list(), grid=50 if half > 150 else 10)
    return img, cam


def pair(ch):
    """Both guns as the game holds them: the same unmirrored mesh in each hand, either side of the centre line."""
    return C.moved(ch, ALL, dx=-PAIR_DX) + C.moved(ch, ALL, dx=PAIR_DX)


def greybox(out):
    os.makedirs(out, exist_ok=True); t0 = time.time()
    ch = M.build(); src = C.source_charts(D.MODEL)
    print('charts %d, triangles %d, build %.1fs' % (len(ch), sum(len(c.T) for c in ch), time.time() - t0))
    for name in ('right', 'left', 'top', 'bottom'):
        img, _ = render_view(ch, src, name, FULL[0], FULL[1], (2000, 1300) if name in ('right', 'left') else (2000, 600))
        C.caption(img, 'UZIS COTTONMOUTH greybox, %s (cyan: the game\'s source art outline; marks: gameplay datums)' % name)
        img.save(os.path.join(out, 'gb-%s.png' % name))
    for name in ('right', 'left'):
        img, _ = render_view(ch, src, name, FULL[0], FULL[1], (2000, 1300), datums=False, ghost=False)
        C.caption(img, 'UZIS greybox, %s, clean' % name); img.save(os.path.join(out, 'gb-%s-clean.png' % name))
    for name in ('front', 'rear'):
        img, _ = render_view(ch, src, name, (0, -60, 0), 160, (900, 1200))
        C.caption(img, 'greybox, %s' % name); img.save(os.path.join(out, 'gb-%s.png' % name))
        img, _ = render_view(ch, src, name, (0, -60, 0), 160, (900, 1200), datums=False, ghost=False)
        C.caption(img, 'greybox, %s, clean' % name); img.save(os.path.join(out, 'gb-%s-clean.png' % name))
    for name, tgt, half, tag in (('right', (0, 55, 70), 190, 'receiver-r'), ('left', (0, 55, 70), 190, 'receiver-l'), ('right', (0, 45, 370), 110, 'front-r'),
                                 ('right', (0, 40, -100), 70, 'rear-r'), ('right', (0, -70, 40), 130, 'lower-r'), ('left', (0, -70, 40), 130, 'lower-l')):
        img, _ = render_view(ch, src, name, tgt, half, (1600, 1100), datums=False, ghost=False)
        C.caption(img, 'greybox close-up, %s' % tag); img.save(os.path.join(out, 'gb-zoom-%s.png' % tag))
    for tag, eye, tgt in (('34-fr', EYE_34, TGT_34), ('34-rl', EYE_34RL, TGT_34), ('34-fr-near', (380, 180, 500), (0, 40, 200)),
                          ('34-rl-near', (-300, 200, -300), (0, 30, -60)), ('34-below', (380, -420, 320), (0, -80, 60))):
        q = C.persp(ch, eye, tgt, size=(1800, 1200), fov=34, mode='material', colors=GREY, background=BG)
        C.caption(q, 'greybox, three-quarter %s' % tag); q.save(os.path.join(out, 'gb-%s.png' % tag))
    q = C.persp(ch, SHOOTER[0], SHOOTER[1], size=(1800, 1200), fov=44, mode='material', colors=GREY, background=BG)
    C.caption(q, 'greybox, shooter\'s eye (behind and above, left)'); q.save(os.path.join(out, 'gb-shooter.png'))
    q = C.persp(pair(ch), PAIR_EYE[0], PAIR_EYE[1], size=(1800, 1200), fov=50, mode='material', colors=GREY, background=BG)
    C.caption(q, 'greybox, the pair from the shooter\'s eye (same mesh in both hands)'); q.save(os.path.join(out, 'gb-pair.png'))
    print('wrote', out, '%.1fs' % (time.time() - t0))


def gbcompare(out):
    os.makedirs(out, exist_ok=True); ch = M.build()
    so, ssh = C.installed_skin('uzis', 'saltline'); src = C.source_charts(D.MODEL)
    tiles = []
    for label, cs, kw in (('COTTONMOUTH grey box', ch, dict(mode='material', colors=GREY)), ('SALTLINE (current default, source geometry)', so, dict(mode='pbr', shader=ssh)),
                          ('game source art', src, dict(mode='material', colors=dict(src=(.55, .55, .58), src_mag=(.75, .55, .35))))):
        cam = C.Ortho('right', FULL[0], FULL[1], (1800, 1150)); img = cam.render(cs, cull=False, supersample=2, background=BG, **kw)
        C.caption(img, label + ', right side, same scale'); tiles.append(img)
    C.grid_sheet(tiles, 1, title='UZIS shape: new grey box vs the current look and the source').save(os.path.join(out, 'gb-compare.png'))


def stats():
    ch = M.build()
    by = {}
    for c in ch: by.setdefault(c.part, []).append(c)
    for p, cs in sorted(by.items()):
        P = np.vstack([c.P for c in cs]) * 1000
        print('%-12s charts %4d tris %7d  x %7.1f..%6.1f  y %7.1f..%6.1f  z %7.1f..%6.1f' % (p, len(cs), sum(len(c.T) for c in cs), P[:, 0].min(), P[:, 0].max(),
              P[:, 1].min(), P[:, 1].max(), P[:, 2].min(), P[:, 2].max()))
    print('total triangles', sum(len(c.T) for c in ch))
    groups = {}
    for c in ch: k = c.name.split('.')[0].split('~')[0]; groups[k] = groups.get(k, 0) + len(c.T)
    print('triangles by prefix:', sorted(groups.items(), key=lambda kv: -kv[1])[:25])
    check(ch)


def check(ch, log=print):
    """Datum arithmetic on a chart list (built or installed)."""
    def pts(pred): return np.vstack([c.P for c in ch if pred(c)]) * 1000
    body = pts(lambda c: c.part == M.BODY); magP = pts(lambda c: c.part == MAG); allP = np.vstack([body, magP])
    lo, hi = magP.min(0), magP.max(0)
    log('mag bbox %s .. %s, bounds centre %s (source centre %s; x kept 0)' % (lo.round(2), hi.round(2), ((lo + hi) / 2).round(3), np.round(D.SRC_MAG_CENTER, 3)))
    mag = [c for c in ch if c.part == MAG]
    if not isinstance(mag[0], C.RawChart):
        anc = M.slot_anchors(ch).get(('dual-uzis', 1), [])
        if anc:
            allm = np.vstack([magP, np.array(anc)]); log('mag anchor %s -> bounds centre with anchor %s' % (np.round(anc, 3).tolist(), ((allm.min(0) + allm.max(0)) / 2).round(3)))
    log('feed axis (R24MagazineClearance replayed): %s; source (0, -1, 0)' % np.round(feed_axis(mag), 4))
    log('lowest body point y %.1f (source -172.7), magazine base y %.1f (source -241.0)' % (body[:, 1].min(), magP[:, 1].min()))
    q = _plane_cut([c for c in ch if c.part == M.BODY], 1, D.GLOVE[1]); q = q[(np.abs(q[:, 0]) < 1.5) & (q[:, 2] < 60) & (q[:, 2] > -120)]
    log('grip at the glove height y %.1f: back z %.1f, front z %.1f (glove contact z %.1f; source back -72 (safety -75), front 22.7)' % (D.GLOVE[1], q[:, 2].min(), q[:, 2].max(), D.GLOVE[2]))
    q = _plane_cut([c for c in ch if c.part == M.BODY], 1, -57.0); q = q[(q[:, 2] < 25) & (q[:, 2] > -80)]
    log('grip width at the glove height: x %.1f..%.1f (source +-27)' % (q[:, 0].min(), q[:, 0].max()))
    # magazine inside the grip walls
    for y in (-40.0, -100.0, -150.0):
        g = _plane_cut([c for c in ch if c.part == M.BODY and getattr(c, 'name', 'grip').startswith(('grip', 'raw', 'dual'))], 1, y)
        g = g[(g[:, 2] < 60) & (g[:, 2] > -100) & (np.abs(g[:, 0]) < 30)]
        mm = _plane_cut(mag, 1, y)
        if len(g) and len(mm):
            log('  y %5.0f: grip z %.1f..%.1f x +-%.1f | magazine z %.1f..%.1f x +-%.1f' % (y, g[:, 2].min(), g[:, 2].max(), np.abs(g[:, 0]).max(), mm[:, 2].min(), mm[:, 2].max(), np.abs(mm[:, 0]).max()))
    log('right-side clearance to the up-flick cue (x %.1f): widest right point x %.1f; left -%.1f' % (D.ARROW['x'] - D.ARROW['hw'], allP[:, 0].max(), -allP[:, 0].min()))
    log('spin radius about the pivot: %.0f mm (muzzle %.0f); rear end z %.1f, muzzle-end z %.1f (muzzle %.1f)'
        % (D.spin_clear(allP), np.hypot(D.MUZZLE[1] - D.SPIN_PIVOT[1], D.MUZZLE[2] - D.SPIN_PIVOT[2]), allP[:, 2].min(), allP[:, 2].max(), D.MUZZLE[2]))
    q = _plane_cut([c for c in ch if c.part == M.BODY], 2, D.MUZZLE[2] - 1.0)
    q = q[np.hypot(q[:, 0], q[:, 1] - D.BORE_Y) < 6.0]
    log('points within 6 mm of the bore 1 mm behind the muzzle (must be 0: the shot leaves clear): %d' % len(q))


def do_bake(size=1024, ss=1, log=print):
    from . import uzis_paint as PT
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
CLOSEUPS = [('snake-r', (300, 110, 240), (23, 55, 80), 40), ('snake-l', (-300, 110, 240), (-23, 55, 80), 40),
            ('head-r', (200, 80, 330), (23, 58, 170), 30), ('head-l', (-200, 80, 330), (-23, 58, 170), 30),
            ('port', (200, 90, 160), (20, 60, 94), 26), ('rear', (180, 150, -330), (0, 50, -120), 34), ('grip', (240, -80, 120), (0, -80, -20), 36),
            ('guard', (230, -40, 200), (0, -30, 90), 32), ('mag', (200, -260, 100), (0, -200, -8), 30), ('muzzle', (170, 120, 560), (0, 45, 400), 30),
            ('top', (-110, 300, -150), (0, 90, 70), 36)]


def pbr_views(ch, d, out, tag):
    os.makedirs(out, exist_ok=True); sh = C.pbr_shader(os.path.join(d, 'albedo.png'), os.path.join(d, 'surface.png'))
    kw = dict(mode='pbr', shader=sh, background=PBR_BG, supersample=2)
    for name, tgt, half, size in (('right', FULL[0], FULL[1], (2000, 1300)), ('left', FULL[0], FULL[1], (2000, 1300)), ('top', (0, 0, 165), 330, (2000, 600)),
                                  ('right', (0, 55, 70), 190, (1600, 1100)), ('left', (0, 55, 70), 190, (1600, 1100))):
        cam = C.Ortho(name, tgt, half, size); img = cam.render(ch, **kw); img.save(os.path.join(out, '%s-%s-%d.png' % (tag, name, half)))
    C.persp(ch, EYE_34, TGT_34, size=(2000, 1300), fov=34, **kw).save(os.path.join(out, '%s-34.png' % tag))
    C.persp(ch, EYE_34RL, TGT_34, size=(2000, 1300), fov=34, **kw).save(os.path.join(out, '%s-34rl.png' % tag))
    C.persp(ch, SHOOTER[0], SHOOTER[1], size=(2000, 1300), fov=44, **kw).save(os.path.join(out, '%s-shooter.png' % tag))
    C.persp(pair(ch), PAIR_EYE[0], PAIR_EYE[1], size=(2000, 1300), fov=50, **kw).save(os.path.join(out, '%s-pair.png' % tag))
    for key, eye, tgt, fov in CLOSEUPS:
        C.persp(ch, eye, tgt, size=(1800, 1240), fov=fov, **kw).save(os.path.join(out, '%s-z-%s.png' % (tag, key)))


def _distance_sheet(ch, sh, path, title):
    """The gun in the headset: side views and the pair rendered large, then resampled to the pixels the gun covers on
    a Quest 3 (about 25 px per degree; the gun is ~0.39 m long in the world) at 1.5, 3 and 6 m."""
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
    from . import uzis_paint as PT
    ch = M.build(); C.atlas.pack(ch, int(os.path.basename(d).split('-')[1]))
    for c in ch: c.metallic = PT.metallic(c)
    sh = C.pbr_shader(os.path.join(d, 'albedo.png'), os.path.join(d, 'surface.png'))
    _distance_sheet(ch, sh, os.path.join(out, '%s-distance.png' % tag), 'UZIS COTTONMOUTH at game distance (Quest 3 pixels)')


def final(log=print):
    """2048 px, 2x supersampled bake, then install into SPEED WeaponSkins (first in the uzis skins list)."""
    import shutil
    ch, d = do_bake(2048, 2, log)
    bdir = os.path.join(EVID, 'backup'); os.makedirs(bdir, exist_ok=True)
    stamp = time.strftime('%Y%m%d_%H%M'); src = os.path.join(C.DEST, 'index.json')
    shutil.copy2(src, os.path.join(bdir, 'index.json.%s.bak' % stamp))   # not beside it: StreamingAssets ships every file
    entry, stats_ = C.install_skin(D.PROFILE, M, ch, d, SKIN_ID, SKIN_LABEL, first=True, log=log)
    log('installed %s: %d triangles, %d vertices, slots %s' % (entry['file'], stats_['triangles'], stats_['vertices'], stats_['slots']))
    return ch, d


def _shot(charts, sh, cam=None, eye=None, tgt=None, size=(1600, 1000), fov=30):
    kw = dict(mode='pbr', shader=sh, background=PBR_BG, supersample=2)
    C.prime(sh, charts)
    if cam is not None: return cam.render(charts, **kw)
    return C.persp(charts, eye, tgt, size=size, fov=fov, **kw)


def evidence(log=print):
    """Renders of the INSTALLED skin (read back from WeaponSkins/), the pair, the flick, distance and comparison sheets."""
    ch, sh = C.installed_skin(D.PROFILE, SKIN_ID); out = EVID; t0 = time.time()

    def save(img, name, cap):
        C.caption(img, cap); path = os.path.join(out, name); img.save(path); log(path); return img
    big = (2400, 1560)
    save(_shot(ch, sh, C.Ortho('right', FULL[0], FULL[1], big)), 'cottonmouth-right.png', 'UZIS COTTONMOUTH, right side (installed skin, read back from WeaponSkins)')
    save(_shot(ch, sh, C.Ortho('left', FULL[0], FULL[1], big)), 'cottonmouth-left.png', 'UZIS COTTONMOUTH, left side')
    save(_shot(ch, sh, C.Ortho('top', (0, 0, 165), 330, (2400, 720))), 'cottonmouth-top.png', 'UZIS COTTONMOUTH, top')
    save(_shot(ch, sh, eye=EYE_34, tgt=TGT_34, size=(2400, 1560), fov=34), 'cottonmouth-34.png', 'UZIS COTTONMOUTH, three-quarter front right')
    save(_shot(ch, sh, eye=EYE_34RL, tgt=TGT_34, size=(2400, 1560), fov=34), 'cottonmouth-34-rear-left.png', 'UZIS COTTONMOUTH, three-quarter rear left')
    save(_shot(ch, sh, eye=SHOOTER[0], tgt=SHOOTER[1], size=(2400, 1560), fov=44), 'cottonmouth-shooter.png', 'UZIS COTTONMOUTH, the shooter\'s view (behind and above, left)')
    save(_shot(pair(ch), sh, eye=PAIR_EYE[0], tgt=PAIR_EYE[1], size=(2400, 1560), fov=50), 'cottonmouth-pair.png',
         'the pair as held: the same unmirrored mesh in both hands (left gun shows its right flank inboard)')
    save(_shot(ch, sh, eye=(0, 104, -420), tgt=(0, 102, 400), size=(1800, 1240), fov=30), 'cottonmouth-sightpicture.png',
         'sight picture: the eye on the sight line behind the rear sight (the game aims with a code-drawn laser and reticle)')
    save(_shot(ch, sh, C.Ortho('right', (0, 55, 70), 190, (1800, 1240))), 'cottonmouth-receiver-right.png', 'receiver, right: the cottonmouth and the port')
    save(_shot(ch, sh, C.Ortho('left', (0, 55, 70), 190, (1800, 1240))), 'cottonmouth-receiver-left.png', 'receiver, left: the cottonmouth and the knob slot')
    for key, eye, tgt, fov in CLOSEUPS:
        save(_shot(ch, sh, eye=eye, tgt=tgt, size=(1800, 1240), fov=fov), 'cottonmouth-z-%s.png' % key, 'close-up: %s' % key)
    flick_sheet(ch, sh, os.path.join(out, 'cottonmouth-reload-states.png')); log(os.path.join(out, 'cottonmouth-reload-states.png'))
    _distance_sheet(ch, sh, os.path.join(out, 'cottonmouth-distance.png'), 'UZIS COTTONMOUTH at game distance (installed skin, Quest 3 pixels)')
    log(os.path.join(out, 'cottonmouth-distance.png'))
    check(ch, log)
    compare(ch, sh, log)
    log('evidence %.0fs' % (time.time() - t0))


def _rot_x(charts, deg, pivot):
    """Copies turned about x through `pivot` (mm): the up-flick reload turns the whole gun this way."""
    import copy
    a = np.radians(deg); R = np.array([[1, 0, 0], [0, np.cos(a), -np.sin(a)], [0, np.sin(a), np.cos(a)]]); p = np.asarray(pivot, float) * .001
    out = []
    for c in charts:
        d = copy.copy(c); d.P = (c.P - p) @ R.T + p; d.N = c.N @ R.T
        if getattr(c, 'T4', None) is not None: d.T4 = np.hstack([c.T4[:, :3] @ R.T, c.T4[:, 3:]])
        out.append(d)
    return out


def flick_sheet(ch, sh, path):
    """The reload: the up flick spins the whole gun one turn about x through the spin pivot; the magazine stays."""
    tiles = []
    for deg in (0, -60, -120, -180, -240, -300):
        cs = _rot_x(ch, deg, D.SPIN_PIVOT); img = _shot(cs, sh, C.Ortho('right', (0, -40, 60), 560, (1000, 760))); C.caption(img, 'up flick %d deg (right)' % deg); tiles.append(img)
    for view_name in ('right', 'left'):
        img = _shot(ch, sh, C.Ortho(view_name, (0, -110, -10), 150, (1000, 760))); C.caption(img, 'grip and seated magazine, %s' % view_name); tiles.append(img)
    C.grid_sheet(tiles, 2, title='UZIS COTTONMOUTH reload: the up flick (installed skin)').save(path)


def compare(ch, sh, log=print):
    """COTTONMOUTH next to SALTLINE (the previous default), MP9 WIDOW and DT-11 Heirloom: same lights and WORLD scale."""
    rows = [('UZIS COTTONMOUTH (new model and paint)', ch, sh, 'uzis')]
    for gun, skin, label in (('uzis', 'saltline', 'UZIS SALTLINE (previous default)'), ('mp9', 'widow', 'MP9 WIDOW (W6)'), ('dt11', 'heirloom', 'DT-11 Heirloom (the bar)')):
        r, rs = C.installed_skin(gun, skin); rows.append((label, r, rs, gun))
    tiles = []; closes = []
    lengths = [np.ptp(np.vstack([c.P for c in cs])[:, 2]) * 1000 * WORLD_SCALE[gun] for _, cs, _, gun in rows]
    half_world = max(lengths) * .53
    for label, cs, shd, gun in rows:
        P = np.vstack([c.P for c in cs]) * 1000; lo, hi = P.min(0), P.max(0); ctr = (lo + hi) / 2
        k = WORLD_SCALE[gun]; img = _shot(cs, shd, C.Ortho('right', (0, ctr[1], ctr[2]), half_world / k, (2000, 760)))
        C.caption(img, '%s, right side, same world scale' % label); tiles.append(img)
        tgt = {'uzis': (0, 30, 80), 'mp9': (0, 30, 90)}.get(gun, (0, ctr[1], lo[2] + (hi[2] - lo[2]) * .38))
        img = _shot(cs, shd, eye=(np.array(tgt) + np.array([420, 120, 300]) / k), tgt=tgt, size=(1100, 820), fov=30); C.caption(img, label + ', three-quarter close-up'); closes.append(img)
    C.grid_sheet(tiles, 1, title='Same lights, same world scale').save(os.path.join(EVID, 'compare-side.png')); log(os.path.join(EVID, 'compare-side.png'))
    C.grid_sheet(closes, 2, title='Close-ups, same lights').save(os.path.join(EVID, 'compare-closeups.png')); log(os.path.join(EVID, 'compare-closeups.png'))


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

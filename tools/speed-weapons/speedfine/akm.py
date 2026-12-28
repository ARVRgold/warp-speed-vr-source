"""AKM VIGIL driver.

    cd ~/ashfall/speed/tools/speed-weapons
    PY=/home/you/miniconda3/envs/gunskins/bin/python
    $PY -m speedfine.akm greybox OUT_DIR        # ortho views with datums and the source ghost, close-ups, 3/4s, reload states
    $PY -m speedfine.akm gbcompare OUT_DIR      # grey box beside EMBERLINE and the source at one scale
    $PY -m speedfine.akm stats                  # chart / triangle counts, bounding boxes, datum checks
    $PY -m speedfine.akm look 2048 1 OUT_DIR    # look-dev bake (work/bake-2048-ss1) + views and close-ups
    $PY -m speedfine.akm distance 2048 1 OUT    # the gun in Quest 3 pixels at 3 / 6 / 10 m
    $PY -m speedfine.akm final                  # 2048 px ss2 bake, back up index.json, install VIGIL into SPEED WeaponSkins
    $PY -m speedfine.akm evidence               # renders of the INSTALLED skin, reload states, comparison sheets
"""
import os, sys, time
import numpy as np
from PIL import Image
from . import common as C
from . import akm_datums as D
from . import akm_model as M
from .mk18 import ghost_edges
from .cx4 import _plane_cut

GREY = dict(rec=(.30, .31, .33), rec_in=(.12, .12, .13), cavity=(.03, .03, .03), engr=(.62, .60, .55), steel=(.62, .62, .64), steel_dark=(.25, .25, .27),
            rivet=(.40, .40, .42), wood=(.30, .20, .13), gilt=(.80, .62, .25), barrel=(.20, .20, .22), bronze=(.45, .32, .20), magsteel=(.18, .18, .19),
            follower=(.30, .30, .30), lips=(.30, .30, .31), brass=(.80, .62, .25), copper=(.72, .42, .28), carrier=(.62, .62, .64), carrier_dark=(.3, .3, .3))
BG = (.36, .38, .42)
WORK = '/home/you/ashfall/campaign/speed/weapons/akm/work'
EVID = '/home/you/ashfall/campaign/speed/weapons/akm'
SKIN_ID, SKIN_LABEL = 'vigil', 'VIGIL'
FULL = ((0, -40, 200), 600)            # whole-gun ortho target and half width (model mm)
TGT_34 = (0, 0, 200)
EYE_34 = (1300, 520, 900)
EYE_34RL = (-1300, 560, -450)
SHOOTER = ((-140, 230, -420), (0, 70, 200))     # behind and above, a little left
SIGHT = ((0, D.RING_REAR[1], -260), (0, D.FRONT_BEAD[1] - 20, 605))
WORLD_SCALE = dict(akm=.945, awp=1.0, mk18=.92, dt11=1.6)
BOLT, MAG = M.BOLT, M.MAG


def render_view(ch, src, name, tgt, half, size, datums=True, ghost=True):
    cam = C.Ortho(name, tgt, half, size)
    img = cam.render(ch, mode='material', colors=GREY, cull=True, supersample=2, background=BG)
    if ghost:
        e = ghost_edges(cam, src, size); a = np.asarray(img).copy(); a[e > 0] = (0, 230, 255); img = Image.fromarray(a)
    if datums: C.overlay_datums(img, cam, D.datum_list(), grid=50 if half > 150 else 10)
    return img, cam


def greybox(out):
    os.makedirs(out, exist_ok=True); t0 = time.time()
    ch = M.build(); src = C.source_charts('akm')
    print('charts %d, triangles %d, build %.1fs' % (len(ch), sum(len(c.T) for c in ch), time.time() - t0))
    for name in ('right', 'left', 'top', 'bottom'):
        img, _ = render_view(ch, src, name, FULL[0], FULL[1], (2400, 1100) if name in ('right', 'left') else (2400, 560))
        C.caption(img, 'AKM VIGIL greybox, %s (cyan: the game\'s source art outline; marks: gameplay datums)' % name)
        img.save(os.path.join(out, 'gb-%s.png' % name))
    for name in ('right', 'left'):
        img, _ = render_view(ch, src, name, FULL[0], FULL[1], (2400, 1100), datums=False, ghost=False)
        C.caption(img, 'AKM VIGIL greybox, %s, clean' % name); img.save(os.path.join(out, 'gb-%s-clean.png' % name))
    for name in ('front', 'rear'):
        img, _ = render_view(ch, src, name, (0, 0, 0), 150, (900, 1100))
        C.caption(img, 'greybox, %s' % name); img.save(os.path.join(out, 'gb-%s.png' % name))
    for name, tgt, half, tag in (('right', (0, 30, 90), 170, 'rec-r'), ('left', (0, 30, 90), 170, 'rec-l'), ('right', (0, 0, -230), 160, 'butt-r'),
                                 ('right', (0, -50, -20), 110, 'grip-r'), ('right', (0, 50, 350), 150, 'fore-r'), ('right', (0, 60, 700), 90, 'muzzle-r'),
                                 ('right', (0, -80, 200), 160, 'mag-r')):
        img, _ = render_view(ch, src, name, tgt, half, (1600, 1100), datums=False, ghost=False)
        C.caption(img, 'greybox close-up, %s' % tag); img.save(os.path.join(out, 'gb-zoom-%s.png' % tag))
    for tag, eye, tgt in (('34-fr', EYE_34, TGT_34), ('34-rl', EYE_34RL, TGT_34), ('34-rec', (380, 200, 330), (0, 40, 120)),
                          ('34-rl-near', (-380, 240, -300), (0, 40, -60)), ('34-below', (380, -420, 380), (0, -40, 150)), ('34-muzzle', (220, 140, 880), (0, 50, 680))):
        q = C.persp(ch, eye, tgt, size=(1800, 1200), fov=34, mode='material', colors=GREY, background=BG)
        C.caption(q, 'greybox, three-quarter %s' % tag); q.save(os.path.join(out, 'gb-%s.png' % tag))
    q = C.persp(ch, SHOOTER[0], SHOOTER[1], size=(1800, 1200), fov=50, mode='material', colors=GREY, background=BG)
    C.caption(q, 'greybox, shooter\'s eye (behind and above, left)'); q.save(os.path.join(out, 'gb-shooter.png'))
    states = []
    for tag, chs in (('handle back 57 mm (cycles)', C.moved(ch, {BOLT}, dz=-D.BOLT_CYCLE)), ('handle back 90 mm', C.moved(ch, {BOLT}, dz=-D.BOLT_TRAVEL_MAX)),
                     ('magazine out', [c for c in ch if c.part != MAG])):
        for name in ('right', 'left'):
            img, _ = render_view(chs, src, name, (0, -30, 130), 240, (1300, 900), datums=False, ghost=False)
            C.caption(img, '%s, %s' % (tag, name)); states.append(img)
    C.grid_sheet(states, 2, title='AKM VIGIL greybox reload states').save(os.path.join(out, 'gb-reload-states.png'))
    print('wrote', out, '%.1fs' % (time.time() - t0))


def gbcompare(out):
    os.makedirs(out, exist_ok=True); ch = M.build()
    emb, esh = C.installed_skin('akm', 'emberline'); src = C.source_charts('akm')
    tiles = []
    for label, cs, kw in (('VIGIL grey box', ch, dict(mode='material', colors=GREY)), ('EMBERLINE (current default)', emb, dict(mode='pbr', shader=esh)),
                          ('game source art', src, dict(mode='material', colors=dict(src=(.55, .55, .58), src_mag=(.75, .55, .35))))):
        cam = C.Ortho('right', FULL[0], FULL[1], (2200, 1000)); img = cam.render(cs, cull=False, supersample=2, background=BG, **kw)
        C.caption(img, label + ', right side, same scale'); tiles.append(img)
    C.grid_sheet(tiles, 1, title='AKM shape: new grey box vs the current model and the source').save(os.path.join(out, 'gb-compare.png'))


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


def feed_axis_pts(P, T):
    """R24MagazineClearance.DownwardAxis on a mesh (P mm incl. anchor vertices for the bounds)."""
    lo, hi = P[:, 1].min(), P[:, 1].max()

    def centre(h):
        pts = []
        for e in range(3):
            a, b = P[T[:, e]], P[T[:, (e + 1) % 3]]; m = (a[:, 1] < h) != (b[:, 1] < h)
            t = (h - a[m, 1]) / (b[m, 1] - a[m, 1]); pts.append(a[m] + (b[m] - a[m]) * t[:, None])
        pts = np.vstack(pts); return (pts.min(0) + pts.max(0)) / 2
    low, high = centre(lo + .56 * (hi - lo)), centre(lo + .83 * (hi - lo)); d = low - high; s = max(1e-4, -d[1])
    v = np.array([np.clip(d[0] / s, -.45, .45), -1.0, np.clip(d[2] / s, -.72, .72)]); return v / np.linalg.norm(v)


def _mesh(charts):
    P = []; T = []; n = 0
    for c in charts: P.append(np.asarray(c.P, float) * 1000); T.append(np.asarray(c.T) + n); n += len(c.P)
    return np.vstack(P), np.vstack(T)


def check(ch, log=print, anchors=None):
    """Datum arithmetic on a chart list (built or installed)."""
    def pts(pred): return np.vstack([c.P for c in ch if pred(c)]) * 1000
    bolt = pts(lambda c: c.part == BOLT)
    kc, n = D.knob_of(bolt)
    log('charge grip (R243AkmChargeGrip replayed): %d vertices within 9 mm of x %.1f, knob %s; source charging %s (%.1f mm away); 2nd-most lateral bolt part x %.1f' % (
        n, np.abs(bolt[:, 0]).max(), kc.round(2), np.round(D.CHARGING, 1), np.linalg.norm(kc - D.CHARGING), bolt[bolt[:, 0] < 40, 0].max()))
    log('rack reach from the knob: ok %s; knob at 90 mm z %.1f; reach of the source point from the knob ok %s' % (D.reach_ok(kc, kc, .10), kc[2] - 90,
        D.reach_ok(D.CHARGING, kc, .10)))
    stem = bolt[(bolt[:, 0] > 15) & (bolt[:, 0] < 33)]
    log('stem through the right wall: z %.1f..%.1f y %.1f..%.1f at rest, z %.1f..%.1f at 90 mm; slot z 106..225 y 56..67' % (stem[:, 2].min(), stem[:, 2].max(),
        stem[:, 1].min(), stem[:, 1].max(), stem[:, 2].min() - 90, stem[:, 2].max() - 90))
    car = bolt[bolt[:, 0] < 15]
    log('carrier + bolt head: x %.1f..%.1f y %.1f..%.1f z %.1f..%.1f (front at 90 mm: %.1f)' % (car[:, 0].min(), car[:, 0].max(), car[:, 1].min(), car[:, 1].max(),
        car[:, 2].min(), car[:, 2].max(), car[:, 2].max() - 90))
    mag = [c for c in ch if c.part == MAG]; P, T = _mesh(mag); lo, hi = P.min(0), P.max(0)
    if anchors is None and not isinstance(mag[0], C.RawChart): anchors = M.slot_anchors(ch)[('akm', 1)]
    allp = np.vstack([P] + ([np.array(anchors)] if anchors is not None else []))
    blo, bhi = allp.min(0), allp.max(0)
    log('mag mesh %s .. %s; bounds centre (with anchor) %s, home %s, off %.3f mm' % (lo.round(1), hi.round(1), ((blo + bhi) / 2).round(3), np.round(D.MAG_HOME, 3),
        np.linalg.norm((blo + bhi) / 2 - D.MAG_HOME)))
    ax = feed_axis_pts(allp if anchors is None else np.vstack([P, np.array(anchors)]), T)
    src = [c for c in C.source_charts('akm') if c.part.endswith('#1')]; sP, sT = _mesh(src)
    log('feed axis %s; source %s; angle between %.2f deg' % (ax.round(4), feed_axis_pts(sP, sT).round(4), np.degrees(np.arccos(np.clip(ax @ feed_axis_pts(sP, sT), -1, 1)))))
    # insertion sweep: every magazine point above the receiver floor, moved down the feed axis to the floor plane, must be inside the opening
    up = P[P[:, 1] > M.REC_BOT]; k = (up[:, 1] - M.REC_BOT) / -ax[1]; at = up + ax * k[:, None]
    log('insertion sweep at the floor y %.0f: z %.1f..%.1f, x %.1f..%.1f; opening z %.0f..%.0f, x +-%.0f' % (M.REC_BOT, at[:, 2].min(), at[:, 2].max(), at[:, 0].min(),
        at[:, 0].max(), M.OPEN_Z[0], M.OPEN_Z[1], M.OPEN_HALF))
    seated = P[(P[:, 1] > M.REC_BOT - .5) & (P[:, 1] < M.REC_BOT + .5)]
    log('seated section at the floor: z %.1f..%.1f x %.1f..%.1f' % (seated[:, 2].min(), seated[:, 2].max(), seated[:, 0].min(), seated[:, 0].max()))
    body = [c for c in ch if c.part == M.BODY]; bodyP = np.vstack([c.P for c in body]) * 1000
    log('lowest body point y %.1f (source -125); highest y %.1f; highest from z 0..605: %.1f (ring line y ~160, ring bottoms 145)' % (bodyP[:, 1].min(), bodyP[:, 1].max(),
        bodyP[(bodyP[:, 2] > 0) & (bodyP[:, 2] < 605), 1].max()))
    q = _plane_cut(body, 1, D.GLOVE[1]); q = q[(np.abs(q[:, 0]) < 1.5) & (q[:, 2] < 0) & (q[:, 2] > -120)]
    log('grip at the glove height y %.1f: z %.1f..%.1f (glove contact z %.1f)' % (D.GLOVE[1], q[:, 2].min(), q[:, 2].max(), D.GLOVE[2]))
    q = _plane_cut(body, 2, D.SUPPORT[2]); q = q[(np.abs(q[:, 0]) < 30)]
    log('fore-end at the support z %.0f: y %.1f..%.1f, x %.1f..%.1f (support %s)' % (D.SUPPORT[2], q[:, 1].min(), q[:, 1].max(), q[:, 0].min(), q[:, 0].max(), D.SUPPORT))
    log('muzzle: max z %.1f (datum %.1f); mag home in seat: %s' % (bodyP[:, 2].max(), D.MUZZLE[2], D.mag_in_seat(D.MAG_HOME)))


def do_bake(size=1024, ss=1, log=print):
    from . import akm_paint as PT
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
CLOSEUPS = [('candle-r', (380, 40, -60), (19, 0, -260), 32), ('candle-l', (-380, 40, -60), (-19, 0, -260), 32),
            ('rec-r', (300, 140, 160), (19, 40, 40), 30), ('rec-l', (-300, 140, 160), (-19, 40, 40), 30), ('knob', (200, 140, 330), (45, 60, 200), 26),
            ('grip', (240, -60, 120), (0, -50, -20), 34), ('mag', (240, -200, 330), (0, -80, 200), 34), ('fore', (300, -20, 500), (0, 40, 340), 32),
            ('muzzle', (170, 120, 860), (0, 50, 700), 28), ('top', (-90, 300, -120), (0, 80, 100), 40), ('sight', (160, 200, 140), (0, 90, 250), 28)]


def pbr_views(ch, d, out, tag):
    os.makedirs(out, exist_ok=True); sh = C.pbr_shader(os.path.join(d, 'albedo.png'), os.path.join(d, 'surface.png'))
    kw = dict(mode='pbr', shader=sh, background=PBR_BG, supersample=2)
    for name, tgt, half, size in (('right', FULL[0], FULL[1], (2400, 1100)), ('left', FULL[0], FULL[1], (2400, 1100)), ('top', FULL[0], FULL[1], (2400, 560)),
                                  ('right', (0, 0, -220), 170, (1600, 1100)), ('left', (0, 0, -220), 170, (1600, 1100)), ('right', (0, 30, 80), 170, (1600, 1100)),
                                  ('left', (0, 30, 80), 170, (1600, 1100))):
        cam = C.Ortho(name, tgt, half, size); img = cam.render(ch, **kw); img.save(os.path.join(out, '%s-%s-%d-%d.png' % (tag, name, half, tgt[2])))
    C.persp(ch, EYE_34, TGT_34, size=(2200, 1300), fov=34, **kw).save(os.path.join(out, '%s-34.png' % tag))
    C.persp(ch, EYE_34RL, TGT_34, size=(2200, 1300), fov=34, **kw).save(os.path.join(out, '%s-34rl.png' % tag))
    C.persp(ch, SHOOTER[0], SHOOTER[1], size=(2000, 1300), fov=50, **kw).save(os.path.join(out, '%s-shooter.png' % tag))
    for key, eye, tgt, fov in CLOSEUPS:
        C.persp(ch, eye, tgt, size=(1800, 1240), fov=fov, **kw).save(os.path.join(out, '%s-z-%s.png' % (tag, key)))


GUN_LEN = 1121.0 * D.SCALE


def _distance_sheet(ch, sh, path, title):
    """Side and three-quarter views resampled to the pixels a Quest 3 gives the gun (about 25 px per degree) at 3, 6, 10 m."""
    kw = dict(mode='pbr', shader=sh, background=PBR_BG, supersample=2)
    W, H = 2400, 1100; gun_px = 1121.0 / (2 * FULL[1]) * W
    tiles = []
    views = [('right', C.Ortho('right', FULL[0], FULL[1], (W, H)).render(ch, **kw)), ('left', C.Ortho('left', FULL[0], FULL[1], (W, H)).render(ch, **kw)),
             ('three-quarter', C.persp(ch, EYE_34, TGT_34, size=(W, H), fov=30, **kw))]
    for name, big in views:
        for metres in (3, 6, 10):
            px = 2 * np.degrees(np.arctan(GUN_LEN / 1000 / 2 / metres)) * 25.0; k = px / gun_px
            small = big.resize((max(1, round(W * k)), max(1, round(H * k))), Image.LANCZOS)
            up = max(1, int(700 / small.width)); img = small.resize((small.width * up, small.height * up), Image.NEAREST)
            canvas = Image.new('RGB', (760, 380), tuple(int(c * 255) for c in PBR_BG)); canvas.paste(img, ((760 - img.width) // 2, (380 - img.height) // 2))
            C.caption(canvas, '%s at %d m (gun %d px, shown %dx)' % (name, metres, round(px), up), 15); tiles.append(canvas)
    C.grid_sheet(tiles, 3, title=title).save(path)


def distance(d, out, tag='look'):
    from . import akm_paint as PT
    ch = M.build(); C.atlas.pack(ch, int(os.path.basename(d).split('-')[1]))
    for c in ch: c.metallic = PT.metallic(c)
    sh = C.pbr_shader(os.path.join(d, 'albedo.png'), os.path.join(d, 'surface.png'))
    _distance_sheet(ch, sh, os.path.join(out, '%s-distance.png' % tag), 'AKM VIGIL at game distance (Quest 3 pixels)')


def final(log=print):
    """2048 px, 2x supersampled bake, then install into SPEED WeaponSkins (first in the akm skins list)."""
    import shutil
    ch, d = do_bake(2048, 2, log)
    bdir = os.path.join(EVID, 'backup'); os.makedirs(bdir, exist_ok=True)
    stamp = time.strftime('%Y%m%d_%H%M'); src = os.path.join(C.DEST, 'index.json')
    shutil.copy2(src, os.path.join(bdir, 'index.json.%s.bak' % stamp))   # not beside it: StreamingAssets ships every file
    entry, stats_ = C.install_skin('akm', M, ch, d, SKIN_ID, SKIN_LABEL, first=True, log=log)
    log('installed %s: %d triangles, %d vertices, slots %s' % (entry['file'], stats_['triangles'], stats_['vertices'], stats_['slots']))
    return ch, d


def _shot(charts, sh, cam=None, eye=None, tgt=None, size=(1600, 1000), fov=30):
    kw = dict(mode='pbr', shader=sh, background=PBR_BG, supersample=2)
    C.prime(sh, charts)
    if cam is not None: return cam.render(charts, **kw)
    return C.persp(charts, eye, tgt, size=size, fov=fov, **kw)


def evidence(log=print):
    """Renders of the INSTALLED skin (read back from WeaponSkins/), reload states, distance and comparison sheets."""
    ch, sh = C.installed_skin('akm', SKIN_ID); out = EVID; t0 = time.time()

    def save(img, name, cap):
        C.caption(img, cap); path = os.path.join(out, name); img.save(path); log(path); return img
    big = (2800, 1280)
    save(_shot(ch, sh, C.Ortho('right', FULL[0], FULL[1], big)), 'vigil-right.png', 'AKM VIGIL, right side (installed skin, read back from WeaponSkins)')
    save(_shot(ch, sh, C.Ortho('left', FULL[0], FULL[1], big)), 'vigil-left.png', 'AKM VIGIL, left side')
    save(_shot(ch, sh, C.Ortho('top', FULL[0], FULL[1], (2800, 650))), 'vigil-top.png', 'AKM VIGIL, top')
    save(_shot(ch, sh, eye=EYE_34, tgt=TGT_34, size=(2400, 1500), fov=34), 'vigil-34.png', 'AKM VIGIL, three-quarter front right')
    save(_shot(ch, sh, eye=EYE_34RL, tgt=TGT_34, size=(2400, 1500), fov=34), 'vigil-34-rear-left.png', 'AKM VIGIL, three-quarter rear left')
    save(_shot(ch, sh, eye=SHOOTER[0], tgt=SHOOTER[1], size=(2400, 1500), fov=50), 'vigil-shooter.png', 'AKM VIGIL, the shooter\'s view (behind and above, left)')
    save(_shot(ch, sh, eye=SIGHT[0], tgt=SIGHT[1], size=(1800, 1300), fov=36), 'vigil-sightpicture.png',
         'sight picture: eye on the game\'s ring line (the game draws the luminous rings and bead itself)')
    save(_shot(ch, sh, C.Ortho('right', (0, 0, -220), 170, (1800, 1240))), 'vigil-butt-right.png', 'butt, right: the candle')
    save(_shot(ch, sh, C.Ortho('left', (0, 0, -220), 170, (1800, 1240))), 'vigil-butt-left.png', 'butt, left: the candle')
    save(_shot(ch, sh, C.Ortho('right', (0, 30, 80), 170, (1800, 1240))), 'vigil-receiver-right.png', 'receiver, right: cartouche, selector, knob, port')
    save(_shot(ch, sh, C.Ortho('left', (0, 30, 80), 170, (1800, 1240))), 'vigil-receiver-left.png', 'receiver, left: cartouche')
    for key, eye, tgt, fov in CLOSEUPS:
        save(_shot(ch, sh, eye=eye, tgt=tgt, size=(1800, 1240), fov=fov), 'vigil-z-%s.png' % key, 'close-up: %s' % key)
    tiles = []
    for tag, dz, mag in (('at rest', 0, True), ('handle back 57 mm: the action cycles', D.BOLT_CYCLE, True), ('handle back 90 mm (full travel)', D.BOLT_TRAVEL_MAX, True),
                         ('magazine out (slot 1 hidden)', 0, False)):
        cs = C.moved(ch, {BOLT}, dz=-dz); cs = [c for c in cs if mag or c.part != MAG]
        for view_name in ('right', 'left'):
            img = _shot(cs, sh, C.Ortho(view_name, (0, -30, 130), 240, (1300, 900))); C.caption(img, '%s, %s' % (tag, view_name)); tiles.append(img)
    loose = C.moved([c for c in ch if c.part == MAG], {MAG}, dy=-190, dz=-30)
    img = _shot([c for c in ch if c.part != MAG] + loose, sh, eye=(380, -480, 420), tgt=(0, -130, 180), size=(1300, 900), fov=44)
    C.caption(img, 'magazine out: the opening from below, the loose magazine'); tiles.append(img)
    img = _shot(C.moved(ch, {BOLT}, dz=-D.BOLT_TRAVEL_MAX), sh, eye=(260, 160, 330), tgt=(10, 60, 170), size=(1300, 900), fov=30)
    C.caption(img, 'handle back 90 mm: open port'); tiles.append(img)
    C.grid_sheet(tiles, 2, title='AKM VIGIL reload states (installed skin)').save(os.path.join(out, 'vigil-reload-states.png')); log(os.path.join(out, 'vigil-reload-states.png'))
    _distance_sheet(ch, sh, os.path.join(out, 'vigil-distance.png'), 'AKM VIGIL at game distance (installed skin, Quest 3 pixels)')
    log(os.path.join(out, 'vigil-distance.png'))
    import json
    row = [r for r in json.load(open(os.path.join(C.DEST, 'index.json')))['profiles'] if r['id'] == 'akm'][0]
    meshes = C.read_skinbin(os.path.join(C.DEST, row['skins'][0]['file']))
    m = meshes[('akm', 1)]; mp = m['P'] * 1000
    log('installed magazine slot: %d vertices (incl. anchor), bounds centre %s (home %s)' % (len(mp), ((mp.min(0) + mp.max(0)) / 2).round(3), np.round(D.MAG_HOME, 3)))
    check(ch, log, anchors=np.zeros((0, 3)))
    compare(ch, sh, log)
    log('evidence %.0fs' % (time.time() - t0))


def compare(ch, sh, log=print):
    """VIGIL next to EMBERLINE (previous default), MK18 BONEYARD and DT-11 Heirloom: same lights, background and WORLD scale."""
    rows = [('AKM VIGIL (new model and paint)', ch, sh, 'akm')]
    for gun, skin, label in (('akm', 'emberline', 'AKM EMBERLINE (previous default)'), ('mk18', 'boneyard', 'MK18 BONEYARD (W1)'), ('dt11', 'heirloom', 'DT-11 Heirloom (the bar)')):
        r, rs = C.installed_skin(gun, skin); rows.append((label, r, rs, gun))
    tiles = []; closes = []
    lengths = [np.ptp(np.vstack([c.P for c in cs])[:, 2]) * 1000 * WORLD_SCALE[gun] for _, cs, _, gun in rows]
    half_world = max(lengths) * .53
    for label, cs, shd, gun in rows:
        P = np.vstack([c.P for c in cs]) * 1000; lo, hi = P.min(0), P.max(0); ctr = (lo + hi) / 2
        k = WORLD_SCALE[gun]; img = _shot(cs, shd, C.Ortho('right', (0, ctr[1], ctr[2]), half_world / k, (2200, 760)))
        C.caption(img, '%s, right side, same world scale' % label); tiles.append(img)
        tgt = {'akm': (0, 30, 40), 'mk18': (0, 20, 60)}.get(gun, (0, ctr[1], lo[2] + (hi[2] - lo[2]) * .3))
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

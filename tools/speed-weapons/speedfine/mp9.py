"""MP9 WIDOW driver.

    cd ~/ashfall/speed/tools/speed-weapons
    PY=/home/you/miniconda3/envs/gunskins/bin/python
    $PY -m speedfine.mp9 greybox OUT_DIR        # ortho views with datums and the source ghost, close-ups, 3/4s, reload states
    $PY -m speedfine.mp9 gbcompare OUT_DIR      # grey box beside VOLT and the source at one scale
    $PY -m speedfine.mp9 stats                  # chart / triangle counts, bounding boxes, datum checks
    $PY -m speedfine.mp9 look 2048 1 OUT_DIR    # look-dev bake (work/bake-2048-ss1) + views and close-ups
    $PY -m speedfine.mp9 distance 2048 1 OUT    # the gun in Quest 3 pixels at 1.5 / 3 / 6 m
    $PY -m speedfine.mp9 final                  # 2048 px ss2 bake, back up index.json, install WIDOW into SPEED WeaponSkins
    $PY -m speedfine.mp9 evidence               # renders of the INSTALLED skin, reload states, comparison sheets
"""
import os, sys, time
import numpy as np
from PIL import Image, ImageDraw
from . import common as C
from . import mp9_datums as D
from . import mp9_model as M
from .mk18 import ghost_edges
from .cx4 import feed_axis, _plane_cut, _centre_cut

GREY = dict(rec=(.45, .55, .50), rec_in=(.13, .14, .14), cavity=(.04, .04, .04), rail=(.24, .24, .25), steel=(.62, .62, .64), steel_in=(.45, .45, .47),
            steel_dark=(.25, .25, .27), poly=(.22, .22, .23), poly_in=(.10, .10, .11), grip=(.30, .30, .31), red=(.62, .08, .07), mag=(.20, .21, .24),
            follower=(.42, .42, .42), lips=(.30, .30, .31), brass=(.80, .62, .25), copper=(.72, .42, .28), carrier=(.56, .56, .58), carrier_dark=(.20, .20, .21),
            rubber=(.08, .08, .08), wire=(.55, .55, .57), supp=(.18, .18, .19))
BG = (.36, .38, .42)
WORK = '/home/you/ashfall/campaign/speed/weapons/mp9/work'
EVID = '/home/you/ashfall/campaign/speed/weapons/mp9'
SKIN_ID, SKIN_LABEL = 'widow', 'WIDOW'
FULL = ((0, -60, 10), 440)           # whole-gun ortho target and half width (model mm)
TGT_34 = (0, -30, 20)
EYE_34 = (900, 420, 850)             # whole gun, three-quarter front right
EYE_34RL = (-900, 440, -760)         # whole gun, three-quarter rear left
SHOOTER = ((-190, 290, -420), (0, 70, 120))    # behind and above, a little left: what the shooter sees most
WORLD_SCALE = dict(mp9=1.0, cx4=.855, ump=.7182, mp5=.684, mk18=.92, px4=.7, dt11=1.6)
BOLT, MAG = M.BOLT, M.MAG


def sight_overlay(img, cam):
    """The code-built reflex optic's window, base and foot boxes (R23ReflexOptic.Initialize) where the game puts them."""
    d = ImageDraw.Draw(img, 'RGBA')
    for name, p, col, hs in D.datum_list():
        if not name.startswith('optic'): continue
        c = np.asarray(p, float); hs = np.asarray(hs, float)
        corners = np.array([[sx, sy, sz] for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)]) * hs + c
        pts = np.array([cam.px(q) for q in corners]); d.rectangle([pts[:, 0].min(), pts[:, 1].min(), pts[:, 0].max(), pts[:, 1].max()], outline=col + (255,), width=2)
    return img


def render_view(ch, src, name, tgt, half, size, datums=True, ghost=True, optic=True):
    cam = C.Ortho(name, tgt, half, size)
    img = cam.render(ch, mode='material', colors=GREY, cull=True, supersample=2, background=BG)
    if ghost:
        e = ghost_edges(cam, src, size); a = np.asarray(img).copy(); a[e > 0] = (0, 230, 255); img = Image.fromarray(a)
    if datums: C.overlay_datums(img, cam, D.datum_list(), grid=50 if half > 150 else 10)
    elif optic: sight_overlay(img, cam)
    return img, cam


def greybox(out):
    os.makedirs(out, exist_ok=True); t0 = time.time()
    ch = M.build(); src = C.source_charts('mp9')
    print('charts %d, triangles %d, build %.1fs' % (len(ch), sum(len(c.T) for c in ch), time.time() - t0))
    for name in ('right', 'left', 'top', 'bottom'):
        img, _ = render_view(ch, src, name, FULL[0], FULL[1], (2000, 1100) if name in ('right', 'left') else (2000, 600))
        C.caption(img, 'MP9 WIDOW greybox, %s (cyan: the game\'s source art outline; marks: gameplay datums)' % name)
        img.save(os.path.join(out, 'gb-%s.png' % name))
    for name in ('right', 'left'):
        img, _ = render_view(ch, src, name, FULL[0], FULL[1], (2000, 1100), datums=False, ghost=False)
        C.caption(img, 'MP9 WIDOW greybox, %s, clean (magenta: the runtime reflex window and mount boxes)' % name); img.save(os.path.join(out, 'gb-%s-clean.png' % name))
    for name in ('front', 'rear'):
        img, _ = render_view(ch, src, name, (0, -50, 0), 190, (900, 1200))
        C.caption(img, 'greybox, %s' % name); img.save(os.path.join(out, 'gb-%s.png' % name))
        img, _ = render_view(ch, src, name, (0, -50, 0), 190, (900, 1200), datums=False, ghost=False, optic=False)
        C.caption(img, 'greybox, %s, clean' % name); img.save(os.path.join(out, 'gb-%s-clean.png' % name))
    for name, tgt, half, tag in (('right', (0, 30, 70), 180, 'receiver-r'), ('left', (0, 30, 70), 180, 'receiver-l'), ('right', (0, 30, 300), 140, 'front-r'),
                                 ('right', (0, -30, -260), 170, 'stock-r'), ('right', (0, -55, 90), 130, 'lower-r'), ('left', (0, -55, 90), 130, 'lower-l')):
        img, _ = render_view(ch, src, name, tgt, half, (1600, 1100), datums=False, ghost=False, optic=False)
        C.caption(img, 'greybox close-up, %s' % tag); img.save(os.path.join(out, 'gb-zoom-%s.png' % tag))
    for tag, eye, tgt in (('34-fr', EYE_34, TGT_34), ('34-rl', EYE_34RL, TGT_34), ('34-fr-near', (420, 200, 480), (0, 0, 120)),
                          ('34-rl-near', (-420, 240, -260), (0, 20, 20)), ('34-below', (420, -480, 380), (0, -60, 80))):
        q = C.persp(ch, eye, tgt, size=(1800, 1200), fov=34, mode='material', colors=GREY, background=BG)
        C.caption(q, 'greybox, three-quarter %s' % tag); q.save(os.path.join(out, 'gb-%s.png' % tag))
    q = C.persp(ch, SHOOTER[0], SHOOTER[1], size=(1800, 1200), fov=44, mode='material', colors=GREY, background=BG)
    C.caption(q, 'greybox, shooter\'s eye (behind and above, left)'); q.save(os.path.join(out, 'gb-shooter.png'))
    states = []
    for tag, chs in (('bolt back 75 mm (cycles)', C.moved(ch, {BOLT}, dz=-D.BOLT_CYCLE)), ('bolt back 90 mm (full)', C.moved(ch, {BOLT}, dz=-D.BOLT_TRAVEL_MAX)),
                     ('magazine out', [c for c in ch if c.part != MAG])):
        for name in ('right', 'left'):
            img, _ = render_view(chs, src, name, (0, -50, 60), 200, (1100, 900), datums=False, ghost=False, optic=False)
            C.caption(img, '%s, %s' % (tag, name)); states.append(img)
    C.grid_sheet(states, 2, title='MP9 WIDOW greybox reload states').save(os.path.join(out, 'gb-reload-states.png'))
    print('wrote', out, '%.1fs' % (time.time() - t0))


def gbcompare(out):
    """The grey box beside VOLT's model and the source at one scale."""
    os.makedirs(out, exist_ok=True); ch = M.build()
    vo, vsh = C.installed_skin('mp9', 'volt'); src = C.source_charts('mp9')
    tiles = []
    for label, cs, kw in (('WIDOW grey box', ch, dict(mode='material', colors=GREY)), ('VOLT (current default)', vo, dict(mode='pbr', shader=vsh)),
                          ('game source art', src, dict(mode='material', colors=dict(src=(.55, .55, .58), src_mag=(.75, .55, .35))))):
        cam = C.Ortho('right', FULL[0], FULL[1], (1800, 1000)); img = cam.render(cs, cull=False, supersample=2, background=BG, **kw)
        sight_overlay(img, cam); C.caption(img, label + ', right side, same scale'); tiles.append(img)
    C.grid_sheet(tiles, 1, title='MP9 shape: new grey box vs the current model and the source').save(os.path.join(out, 'gb-compare.png'))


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
        knob = pts(lambda c: c.part == BOLT and c.name.startswith('knob') and not c.name.startswith('knob.stem'))
    else:   # installed skin (unnamed slot meshes): the knob is the bolt slot's geometry outboard of the stem's end (x < -34)
        bolt = pts(lambda c: c.part == BOLT); knob = bolt[bolt[:, 0] < -34.0]
        log('installed bolt slot: %d points, knob from x %.2f to %.2f' % (len(bolt), knob[:, 0].min(), knob[:, 0].max()))
    kc = (knob.min(0) + knob.max(0)) / 2
    log('knob centre %s (charging datum %s), off by %.2f mm; reach ok at rest: %s, at 90 mm: %s' % (kc.round(2), np.round(D.CHARGING, 2), np.linalg.norm(kc - D.CHARGING),
        D.reach_ok(kc, D.CHARGING, .18), D.reach_ok(kc - [0, 0, D.BOLT_TRAVEL_MAX], D.CHARGING, .18)))
    stem_z = kc[2] - D.BOLT_TRAVEL_MAX
    log('stem at full travel: z %.1f..%.1f (slot z %.1f..%.1f)' % (stem_z - 4.5, stem_z + 4.5, M.SLOT['z'][0], M.SLOT['z'][1]))
    bo = pts(lambda c: c.part == BOLT and not (getattr(c, 'name', 'knob').startswith('knob')))
    bo = bo[bo[:, 0] > -RHW_IN()] if len(bo) else bo
    log('bolt (inside parts) z %.1f..%.1f at rest -> %.1f..%.1f at 90 mm (receiver rear end z %.1f), x %.1f..%.1f (receiver +-%.1f)'
        % (bo[:, 2].min(), bo[:, 2].max(), bo[:, 2].min() - 90, bo[:, 2].max() - 90, M.REC_Z[0], bo[:, 0].min(), bo[:, 0].max(), M.RHW))
    mag = [c for c in ch if c.part == MAG]; magP = pts(lambda c: c.part == MAG)
    lo, hi = magP.min(0), magP.max(0)
    log('mag bbox %s .. %s, bounds centre %s, home %s' % (lo.round(2), hi.round(2), ((lo + hi) / 2).round(3), np.round(D.MAG_HOME, 3)))
    if not isinstance(mag[0], C.RawChart):
        anc = np.array(M.slot_anchors(ch)[('mp9', 1)]); allp = np.vstack([magP, anc])
        log('mag anchor %s -> bounds centre with anchor %s' % (anc.round(3).tolist(), ((allp.min(0) + allp.max(0)) / 2).round(3)))
    fa = feed_axis(mag)
    log('feed axis (R24MagazineClearance.DownwardAxis replayed): %s; source (0, -1, 0)' % np.round(fa, 4))
    body = pts(lambda c: c.part == M.BODY)
    log('lowest body point y %.1f (source -113.2)' % body[:, 1].min())
    q = _plane_cut(ch, 1, D.GLOVE[1]); q = q[(np.abs(q[:, 0]) < 1.5) & (q[:, 2] < 20) & (q[:, 2] > -40)]
    log('backstrap at the glove height y %.1f: z %.1f (glove contact z %.1f; source backstrap z 0.6)' % (D.GLOVE[1], q[:, 2].min(), D.GLOVE[2]))
    q = _plane_cut(ch, 1, D.SUPPORT[1]); q = q[(np.abs(q[:, 0]) < 1.5) & (q[:, 2] > 150) & (q[:, 2] < 260)]
    log('foregrip at the support height y %.1f: z %.1f..%.1f (support z %.1f; source 175..223)' % (D.SUPPORT[1], q[:, 2].min(), q[:, 2].max(), D.SUPPORT[2]))
    # reflex optic: nothing in the window or the mount's volume; the rail top under the foot
    ob, of = D.OPTIC_BASE, D.OPTIC_FOOT; wx, wy = D.OPTIC_WINDOW_HALF; wc = D.OPTIC_WINDOW_CENTER
    allP = np.vstack([c.P for c in ch]) * 1000
    inwin = allP[(np.abs(allP[:, 0]) < wx + 2) & (np.abs(allP[:, 1] - wc[1]) < wy + 2) & (allP[:, 2] > of['z'][0] - 60)]
    log('points in front of / round the optic window (|x| < %.1f, y %.1f..%.1f): %d' % (wx + 2, wc[1] - wy - 2, wc[1] + wy + 2, len(inwin)))
    q = np.vstack([_plane_cut(ch, 2, z) for z in np.linspace(of['z'][0] + 1, of['z'][1] - 1, 7)]); q = q[np.abs(q[:, 0]) < of['x']]
    log('highest point under the optic foot (z %.1f..%.1f, |x| < %.1f): y %.2f (foot bottom y %.2f)' % (of['z'][0], of['z'][1], of['x'], q[:, 1].max(), of['y'][0]))
    # the eye-to-window line: from 400 mm behind the window along the bore direction at the window centre height
    cut = np.vstack([_centre_cut(ch, p) for p in (M.BODY, M.SUPP, BOLT)]); cut = cut[cut[:, 2] > -400]
    log('highest centre-plane point of the gun: y %.1f (window bottom y %.1f)' % (cut[:, 1].max(), wc[1] - wy))


def RHW_IN(): return M.RHW + .01


def do_bake(size=1024, ss=1, log=print):
    from . import mp9_paint as PT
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
CLOSEUPS = [('widow-r', (300, 90, 330), (21, 42, 150), 34), ('widow-l', (-300, 90, 330), (-21, 42, 150), 34),
            ('receiver-l', (-240, 140, 120), (-20, 50, 40), 32), ('port', (210, 90, 150), (18, 44, 58), 26),
            ('rear-r', (230, 120, -120), (15, 40, -60), 30), ('grip', (220, -60, 140), (0, -60, 30), 34), ('fgrip', (220, -60, 330), (0, -55, 200), 32),
            ('mag', (200, -230, 140), (0, -170, 40), 30), ('muzzle', (180, 140, 560), (0, 50, 380), 28), ('stock', (200, 120, -160), (0, 20, -260), 36),
            ('top', (-120, 300, -140), (0, 80, 60), 34)]


def pbr_views(ch, d, out, tag):
    os.makedirs(out, exist_ok=True); sh = C.pbr_shader(os.path.join(d, 'albedo.png'), os.path.join(d, 'surface.png'))
    kw = dict(mode='pbr', shader=sh, background=PBR_BG, supersample=2)
    for name, tgt, half, size in (('right', FULL[0], FULL[1], (2000, 1100)), ('left', FULL[0], FULL[1], (2000, 1100)), ('top', (0, 0, 10), 440, (2000, 600)),
                                  ('right', (0, 30, 80), 170, (1600, 1100)), ('left', (0, 30, 80), 170, (1600, 1100))):
        cam = C.Ortho(name, tgt, half, size); img = cam.render(ch, **kw); img.save(os.path.join(out, '%s-%s-%d.png' % (tag, name, half)))
    C.persp(ch, EYE_34, TGT_34, size=(2000, 1300), fov=34, **kw).save(os.path.join(out, '%s-34.png' % tag))
    C.persp(ch, EYE_34RL, TGT_34, size=(2000, 1300), fov=34, **kw).save(os.path.join(out, '%s-34rl.png' % tag))
    C.persp(ch, SHOOTER[0], SHOOTER[1], size=(2000, 1300), fov=44, **kw).save(os.path.join(out, '%s-shooter.png' % tag))
    for key, eye, tgt, fov in CLOSEUPS:
        C.persp(ch, eye, tgt, size=(1800, 1240), fov=fov, **kw).save(os.path.join(out, '%s-z-%s.png' % (tag, key)))


def _distance_sheet(ch, sh, path, title):
    """The gun in the headset: side views and a three-quarter view rendered large, then resampled to the pixels the gun
    covers on a Quest 3 (about 25 px per degree; the gun is ~0.82 m long in the world) at 1.5, 3 and 6 m, shown again
    blown up with nearest-neighbour."""
    kw = dict(mode='pbr', shader=sh, background=PBR_BG, supersample=2)
    W, H = 2000, 1100; length = 818.0; gun_px = length / (2 * FULL[1]) * W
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
    from . import mp9_paint as PT
    ch = M.build(); C.atlas.pack(ch, int(os.path.basename(d).split('-')[1]))
    for c in ch: c.metallic = PT.metallic(c)
    sh = C.pbr_shader(os.path.join(d, 'albedo.png'), os.path.join(d, 'surface.png'))
    _distance_sheet(ch, sh, os.path.join(out, '%s-distance.png' % tag), 'MP9 WIDOW at game distance (Quest 3 pixels)')


def final(log=print):
    """2048 px, 2x supersampled bake, then install into SPEED WeaponSkins (first in the mp9 skins list)."""
    import shutil
    ch, d = do_bake(2048, 2, log)
    bdir = os.path.join(EVID, 'backup'); os.makedirs(bdir, exist_ok=True)
    stamp = time.strftime('%Y%m%d_%H%M'); src = os.path.join(C.DEST, 'index.json')
    shutil.copy2(src, os.path.join(bdir, 'index.json.%s.bak' % stamp))   # not beside it: StreamingAssets ships every file
    entry, stats_ = C.install_skin('mp9', M, ch, d, SKIN_ID, SKIN_LABEL, first=True, log=log)
    log('installed %s: %d triangles, %d vertices, slots %s' % (entry['file'], stats_['triangles'], stats_['vertices'], stats_['slots']))
    return ch, d


def _shot(charts, sh, cam=None, eye=None, tgt=None, size=(1600, 1000), fov=30):
    kw = dict(mode='pbr', shader=sh, background=PBR_BG, supersample=2)
    C.prime(sh, charts)
    if cam is not None: return cam.render(charts, **kw)
    return C.persp(charts, eye, tgt, size=size, fov=fov, **kw)


def evidence(log=print):
    """Renders of the INSTALLED skin (read back from WeaponSkins/), reload states, distance and comparison sheets."""
    ch, sh = C.installed_skin('mp9', SKIN_ID); out = EVID; t0 = time.time()

    def save(img, name, cap):
        C.caption(img, cap); path = os.path.join(out, name); img.save(path); log(path); return img
    big = (2400, 1320)
    save(_shot(ch, sh, C.Ortho('right', FULL[0], FULL[1], big)), 'widow-right.png', 'MP9 WIDOW, right side (installed skin, read back from WeaponSkins)')
    save(_shot(ch, sh, C.Ortho('left', FULL[0], FULL[1], big)), 'widow-left.png', 'MP9 WIDOW, left side')
    save(_shot(ch, sh, C.Ortho('top', (0, 0, 10), 440, (2400, 720))), 'widow-top.png', 'MP9 WIDOW, top')
    save(_shot(ch, sh, eye=EYE_34, tgt=TGT_34, size=(2400, 1560), fov=34), 'widow-34.png', 'MP9 WIDOW, three-quarter front right')
    save(_shot(ch, sh, eye=EYE_34RL, tgt=TGT_34, size=(2400, 1560), fov=34), 'widow-34-rear-left.png', 'MP9 WIDOW, three-quarter rear left')
    save(_shot(ch, sh, eye=SHOOTER[0], tgt=SHOOTER[1], size=(2400, 1560), fov=44), 'widow-shooter.png', 'MP9 WIDOW, the shooter\'s view (behind and above, left)')
    save(_shot(ch, sh, eye=(0, D.OPTIC_WINDOW_CENTER[1], -330), tgt=(0, D.OPTIC_WINDOW_CENTER[1] - 6, 420), size=(1800, 1240), fov=34), 'widow-sightpicture.png',
         'sight picture: eye on the reflex window\'s centre line 430 mm behind it (the window and housing are drawn by the game)')
    save(_shot(ch, sh, C.Ortho('right', (0, 30, 80), 170, (1800, 1240))), 'widow-receiver-right.png', 'receiver, right: the widow, the web, the port with the bolt')
    save(_shot(ch, sh, C.Ortho('left', (0, 30, 80), 170, (1800, 1240))), 'widow-receiver-left.png', 'receiver, left: the widow, the web, the red knob in its slot')
    for key, eye, tgt, fov in CLOSEUPS:
        save(_shot(ch, sh, eye=eye, tgt=tgt, size=(1800, 1240), fov=fov), 'widow-z-%s.png' % key, 'close-up: %s' % key)
    tiles = []
    for tag, dz, mag in (('at rest', 0, True), ('bolt back 75 mm: the action cycles', D.BOLT_CYCLE, True), ('bolt back 90 mm: full travel', D.BOLT_TRAVEL_MAX, True),
                         ('magazine out (slot 1 hidden)', 0, False)):
        cs = C.moved(ch, {BOLT}, dz=-dz); cs = [c for c in cs if mag or c.part != MAG]
        for view_name in ('right', 'left'):
            img = _shot(cs, sh, C.Ortho(view_name, (0, -50, 60), 210, (1100, 860))); C.caption(img, '%s, %s' % (tag, view_name)); tiles.append(img)
    loose = C.moved([c for c in ch if c.part == MAG], {MAG}, dy=-170, dz=-20)
    img = _shot([c for c in ch if c.part != MAG] + loose, sh, eye=(380, -460, 300), tgt=(0, -170, 40), size=(1100, 860), fov=42)
    C.caption(img, 'magazine out: the well from below, the loose magazine'); tiles.append(img)
    img = _shot(C.moved(ch, {BOLT}, dz=-D.BOLT_TRAVEL_MAX), sh, eye=(230, 120, 200), tgt=(10, 42, 60), size=(1100, 860), fov=30)
    C.caption(img, 'bolt back 90 mm: open port, chamber and top round'); tiles.append(img)
    C.grid_sheet(tiles, 2, title='MP9 WIDOW reload states (installed skin)').save(os.path.join(out, 'widow-reload-states.png')); log(os.path.join(out, 'widow-reload-states.png'))
    _distance_sheet(ch, sh, os.path.join(out, 'widow-distance.png'), 'MP9 WIDOW at game distance (installed skin, Quest 3 pixels)')
    log(os.path.join(out, 'widow-distance.png'))
    check(ch, log)
    compare(ch, sh, log)
    log('evidence %.0fs' % (time.time() - t0))


def compare(ch, sh, log=print):
    """WIDOW next to MP9 VOLT, PX4 WITCHMOTH and DT-11 Heirloom: same lights, background and WORLD scale."""
    rows = [('MP9 WIDOW (new model and paint)', ch, sh, 'mp9')]
    for gun, skin, label in (('mp9', 'volt', 'MP9 VOLT (previous default)'), ('cx4', 'howl', 'CX4 HOWL (W4)'), ('dt11', 'heirloom', 'DT-11 Heirloom (the bar)')):
        r, rs = C.installed_skin(gun, skin); rows.append((label, r, rs, gun))
    tiles = []; closes = []
    lengths = [np.ptp(np.vstack([c.P for c in cs])[:, 2]) * 1000 * WORLD_SCALE[gun] for _, cs, _, gun in rows]
    half_world = max(lengths) * .53
    for label, cs, shd, gun in rows:
        P = np.vstack([c.P for c in cs]) * 1000; lo, hi = P.min(0), P.max(0); ctr = (lo + hi) / 2
        k = WORLD_SCALE[gun]; img = _shot(cs, shd, C.Ortho('right', (0, ctr[1], ctr[2]), half_world / k, (2000, 760)))
        C.caption(img, '%s, right side, same world scale' % label); tiles.append(img)
        tgt = {'mp9': (0, 30, 90), 'cx4': (0, 20, 20)}.get(gun, (0, ctr[1], lo[2] + (hi[2] - lo[2]) * .38))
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

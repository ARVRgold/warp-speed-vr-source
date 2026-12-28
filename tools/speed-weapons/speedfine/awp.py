"""AWP STRIX driver.

    cd ~/ashfall/speed/tools/speed-weapons
    PY=/home/you/miniconda3/envs/gunskins/bin/python
    $PY -m speedfine.awp greybox OUT_DIR        # ortho views with datums and the source ghost, close-ups, 3/4s, reload states
    $PY -m speedfine.awp gbcompare OUT_DIR      # grey box beside ISOBAR and the source at one scale
    $PY -m speedfine.awp stats                  # chart / triangle counts, bounding boxes, datum checks
    $PY -m speedfine.awp look 2048 1 OUT_DIR    # look-dev bake (work/bake-2048-ss1) + views and close-ups
    $PY -m speedfine.awp distance 2048 1 OUT    # the gun in Quest 3 pixels at 3 / 6 / 10 m
    $PY -m speedfine.awp final                  # 2048 px ss2 bake, back up index.json, install STRIX into SPEED WeaponSkins
    $PY -m speedfine.awp evidence               # renders of the INSTALLED skin, reload states, comparison sheets
"""
import os, sys, time
import numpy as np
from PIL import Image
from . import common as C
from . import awp_datums as D
from . import awp_model as M
from .mk18 import ghost_edges
from .cx4 import feed_axis, _plane_cut, _centre_cut

GREY = dict(rec=(.30, .31, .33), rec_in=(.12, .12, .13), cavity=(.03, .03, .03), rail=(.24, .24, .25), steel=(.62, .62, .64), steel_dark=(.25, .25, .27),
            wood=(.22, .26, .40), rubber=(.08, .08, .08), spacer=(.85, .82, .72), leather=(.10, .09, .08), stud=(.75, .75, .76), horn=(.06, .06, .06),
            brass=(.80, .62, .25), brasspaint=(.70, .55, .25), barrel=(.20, .20, .22), brake=(.18, .18, .19), scope=(.14, .14, .15), ringsteel=(.20, .20, .21),
            glass=(.10, .16, .20), mag=(.16, .16, .17), lips=(.30, .30, .31), copper=(.72, .42, .28), boltsteel=(.62, .62, .64), primer=(.75, .55, .35))
BG = (.36, .38, .42)
WORK = '/home/you/ashfall/campaign/speed/weapons/awp/work'
EVID = '/home/you/ashfall/campaign/speed/weapons/awp'
SKIN_ID, SKIN_LABEL = 'strix', 'STRIX'
FULL = ((0, 10, 315), 720)            # whole-gun ortho target and half width (model mm)
TGT_34 = (0, 10, 320)
EYE_34 = (1500, 600, 1000)
EYE_34RL = (-1500, 620, -500)
SHOOTER = ((-150, 200, -420), (0, 80, 200))     # behind and above, a little left
SCOPE_EYE = ((0, D.SCOPE_AXIS_Y, -150), (0, D.SCOPE_AXIS_Y, 300))
WORLD_SCALE = dict(awp=1.0, mp9=1.0, cx4=.855, ump=.7182, mp5=.684, mk18=.92, px4=.7, dt11=1.6)
BOLT, MAG, SCOPE = M.BOLT, M.MAG, M.SCOPE


def render_view(ch, src, name, tgt, half, size, datums=True, ghost=True):
    cam = C.Ortho(name, tgt, half, size)
    img = cam.render(ch, mode='material', colors=GREY, cull=True, supersample=2, background=BG)
    if ghost:
        e = ghost_edges(cam, src, size); a = np.asarray(img).copy(); a[e > 0] = (0, 230, 255); img = Image.fromarray(a)
    if datums: C.overlay_datums(img, cam, D.datum_list(), grid=50 if half > 150 else 10)
    return img, cam


def greybox(out):
    os.makedirs(out, exist_ok=True); t0 = time.time()
    ch = M.build(); src = C.source_charts('awp')
    print('charts %d, triangles %d, build %.1fs' % (len(ch), sum(len(c.T) for c in ch), time.time() - t0))
    for name in ('right', 'left', 'top', 'bottom'):
        img, _ = render_view(ch, src, name, FULL[0], FULL[1], (2400, 1000) if name in ('right', 'left') else (2400, 560))
        C.caption(img, 'AWP STRIX greybox, %s (cyan: the game\'s source art outline; marks: gameplay datums)' % name)
        img.save(os.path.join(out, 'gb-%s.png' % name))
    for name in ('right', 'left'):
        img, _ = render_view(ch, src, name, FULL[0], FULL[1], (2400, 1000), datums=False, ghost=False)
        C.caption(img, 'AWP STRIX greybox, %s, clean' % name); img.save(os.path.join(out, 'gb-%s-clean.png' % name))
    for name in ('front', 'rear'):
        img, _ = render_view(ch, src, name, (0, 10, 0), 150, (900, 1100))
        C.caption(img, 'greybox, %s' % name); img.save(os.path.join(out, 'gb-%s.png' % name))
    for name, tgt, half, tag in (('right', (0, 30, 60), 190, 'action-r'), ('left', (0, 30, 60), 190, 'action-l'), ('right', (0, 0, -260), 180, 'butt-r'),
                                 ('right', (0, -40, -20), 140, 'grip-r'), ('right', (0, 100, 110), 200, 'scope-r'), ('right', (0, 20, 940), 120, 'brake-r'),
                                 ('right', (0, 10, 400), 140, 'fore-r')):
        img, _ = render_view(ch, src, name, tgt, half, (1600, 1100), datums=False, ghost=False)
        C.caption(img, 'greybox close-up, %s' % tag); img.save(os.path.join(out, 'gb-zoom-%s.png' % tag))
    for tag, eye, tgt in (('34-fr', EYE_34, TGT_34), ('34-rl', EYE_34RL, TGT_34), ('34-action', (420, 220, 380), (0, 40, 60)),
                          ('34-rl-near', (-420, 260, -420), (0, 40, -120)), ('34-below', (420, -480, 400), (0, -30, 80))):
        q = C.persp(ch, eye, tgt, size=(1800, 1200), fov=34, mode='material', colors=GREY, background=BG)
        C.caption(q, 'greybox, three-quarter %s' % tag); q.save(os.path.join(out, 'gb-%s.png' % tag))
    q = C.persp(ch, SHOOTER[0], SHOOTER[1], size=(1800, 1200), fov=50, mode='material', colors=GREY, background=BG)
    C.caption(q, 'greybox, shooter\'s eye (behind and above, left)'); q.save(os.path.join(out, 'gb-shooter.png'))
    q = C.persp(ch, SCOPE_EYE[0], SCOPE_EYE[1], size=(1400, 1200), fov=40, mode='material', colors=GREY, background=BG)
    C.caption(q, 'greybox, scope eye (on the scope axis, 90 mm behind the eyepiece)'); q.save(os.path.join(out, 'gb-scope-eye.png'))
    states = []
    for tag, chs in (('bolt back 60 mm', C.moved(ch, {BOLT}, dz=-60.0)), ('bolt back 115 mm (cycles)', C.moved(ch, {BOLT}, dz=-D.BOLT_TRAVEL_MAX)),
                     ('magazine out', [c for c in ch if c.part != MAG])):
        for name in ('right', 'left'):
            img, _ = render_view(chs, src, name, (0, 0, 20), 260, (1300, 900), datums=False, ghost=False)
            C.caption(img, '%s, %s' % (tag, name)); states.append(img)
    C.grid_sheet(states, 2, title='AWP STRIX greybox reload states').save(os.path.join(out, 'gb-reload-states.png'))
    print('wrote', out, '%.1fs' % (time.time() - t0))


def gbcompare(out):
    os.makedirs(out, exist_ok=True); ch = M.build()
    iso, ish = C.installed_skin('awp', 'isobar'); src = C.source_charts('awp')
    tiles = []
    for label, cs, kw in (('STRIX grey box', ch, dict(mode='material', colors=GREY)), ('ISOBAR (current default)', iso, dict(mode='pbr', shader=ish)),
                          ('game source art', src, dict(mode='material', colors=dict(src=(.55, .55, .58), src_mag=(.75, .55, .35))))):
        cam = C.Ortho('right', FULL[0], FULL[1], (2200, 900)); img = cam.render(cs, cull=False, supersample=2, background=BG, **kw)
        C.caption(img, label + ', right side, same scale'); tiles.append(img)
    C.grid_sheet(tiles, 1, title='AWP shape: new grey box vs the current model and the source').save(os.path.join(out, 'gb-compare.png'))


def stats():
    ch = M.build()
    by = {}
    for c in ch: by.setdefault(c.part, []).append(c)
    for p, cs in sorted(by.items()):
        P = np.vstack([c.P for c in cs]) * 1000
        print('%-14s charts %4d tris %7d  x %7.1f..%6.1f  y %7.1f..%6.1f  z %7.1f..%6.1f' % (p, len(cs), sum(len(c.T) for c in cs), P[:, 0].min(), P[:, 0].max(),
              P[:, 1].min(), P[:, 1].max(), P[:, 2].min(), P[:, 2].max()))
    print('total triangles', sum(len(c.T) for c in ch))
    groups = {}
    for c in ch: k = c.name.split('.')[0].split('~')[0]; groups[k] = groups.get(k, 0) + len(c.T)
    print('triangles by prefix:', sorted(groups.items(), key=lambda kv: -kv[1])[:25])
    check(ch)


def check(ch, log=print):
    """Datum arithmetic on a chart list (built or installed)."""
    def pts(pred): return np.vstack([c.P for c in ch if pred(c)]) * 1000
    bolt = pts(lambda c: c.part == BOLT); knob = bolt[bolt[:, 0] > 59.9]
    kc = (knob.min(0) + knob.max(0)) / 2
    log('knob x %.2f..%.2f, centre %s (bolt datum %s), off by %.2f mm; AwpBoltReach at rest %s, at 115 mm %s' % (knob[:, 0].min(), knob[:, 0].max(), kc.round(2),
        np.round(D.BOLT_HANDLE, 2), np.linalg.norm(kc - D.BOLT_HANDLE), D.bolt_reach_ok(kc), D.bolt_reach_ok(kc - [0, 0, D.BOLT_TRAVEL_MAX])))
    wall = bolt[(np.abs(bolt[:, 0] - M.RHW) < 1.2) & (bolt[:, 1] > 38) & (bolt[:, 1] < 56)]
    log('stem through the right wall (x %.0f): z %.1f..%.1f at rest, %.1f..%.1f at 115 mm; slot z %.1f..%.1f, y %.1f..%.1f (stem y %.1f..%.1f)' % (
        M.RHW, wall[:, 2].min(), wall[:, 2].max(), wall[:, 2].min() - 115, wall[:, 2].max() - 115, M.SLOT['z'][0], M.SLOT['z'][1], M.SLOT['y'][0], M.SLOT['y'][1],
        wall[:, 1].min(), wall[:, 1].max()))
    inner = bolt[bolt[:, 0] < 14]
    log('bolt body + shroud: z %.1f..%.1f at rest -> %.1f..%.1f at 115 mm, y %.1f..%.1f' % (inner[:, 2].min(), inner[:, 2].max(), inner[:, 2].min() - 115,
        inner[:, 2].max() - 115, inner[:, 1].min(), inner[:, 1].max()))
    body = [c for c in ch if c.part == M.BODY]
    # open bolt over the stock: the stock outline's top (densified) against the bolt group's lowest line (its turned profiles)
    ol = M.S.densify(M.stock_outline(), 1.0); zlo, zhi = inner[:, 2].min() - 115, M.REC_Z[0]; gap = (1e9, 0)
    for zb in np.arange(zlo, zhi, 1.0):
        top = ol[(np.abs(ol[:, 0] - zb) < .8) & (ol[:, 1] < 45), 1]
        if len(top): gap = min(gap, (M.bolt_bottom(zb + 115) - top.max(), zb))
    log('open bolt (115 mm) over the stock top, z %.0f..%.0f: smallest clearance %.1f mm at z %.0f' % (zlo, zhi, gap[0], gap[1]))
    mag = [c for c in ch if c.part == MAG]; magP = pts(lambda c: c.part == MAG); lo, hi = magP.min(0), magP.max(0)
    log('mag bbox %s .. %s, bounds centre %s, home %s' % (lo.round(2), hi.round(2), ((lo + hi) / 2).round(3), np.round(D.MAG_HOME, 3)))
    if not isinstance(mag[0], C.RawChart):
        anc = np.array(M.slot_anchors(ch)[('awp', 2)]); allp = np.vstack([magP, anc])
        log('mag anchor %s -> bounds centre with anchor %s' % (anc.round(3).tolist(), ((allp.min(0) + allp.max(0)) / 2).round(3)))
    log('feed axis (R24MagazineClearance.DownwardAxis replayed): %s; source (0, -1, 0)' % np.round(feed_axis(mag), 4))
    bodyP = np.vstack([c.P for c in body]) * 1000
    log('lowest body point y %.1f (source -111.8)' % bodyP[:, 1].min())
    q = _plane_cut(body, 1, D.GLOVE[1]); q = q[(np.abs(q[:, 0]) < 1.5) & (q[:, 2] < 0) & (q[:, 2] > -120)]
    log('backstrap at the glove height y %.1f: z %.1f (glove contact z %.1f)' % (D.GLOVE[1], q[:, 2].min(), D.GLOVE[2]))
    q = _plane_cut(body, 2, D.SUPPORT[2]); q = q[(np.abs(q[:, 0]) < 16) & (q[:, 1] < 30.5)]
    log('fore-end at the support z %.0f: y %.1f..%.1f (support y %.1f)' % (D.SUPPORT[2], q[:, 1].min(), q[:, 1].max(), D.SUPPORT[1]))
    sc = pts(lambda c: c.part == SCOPE)
    log('scope: z %.1f..%.1f, y %.1f..%.1f; glint quad at z %.0f (in front of the objective rim: %s)' % (sc[:, 2].min(), sc[:, 2].max(), sc[:, 1].min(), sc[:, 1].max(),
        D.GLINT[2], sc[:, 2].max() < D.GLINT[2]))
    front = sc[sc[:, 2] > sc[:, 2].max() - .5]
    r = np.hypot(front[:, 0], front[:, 1] - D.SCOPE_AXIS_Y)
    log('objective front face: axis offset %.2f mm, radius %.1f..%.1f (source lens r 26.9 about y 109)' % (np.hypot(front[:, 0].mean(), front[:, 1].mean() - D.SCOPE_AXIS_Y),
        r.min(), r.max()))
    allP = np.vstack([c.P for c in ch]) * 1000
    log('muzzle: brake front z %.1f (datum %.1f); max z %.1f' % (bodyP[np.abs(bodyP[:, 0]) < 7][:, 2].max(), D.MUZZLE[2], allP[:, 2].max()))


def do_bake(size=1024, ss=1, log=print):
    from . import awp_paint as PT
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
CLOSEUPS = [('owl-r', (420, 40, -40), (21, -10, -280), 30), ('owl-l', (-420, 40, -40), (-21, -10, -280), 30),
            ('action-r', (300, 160, 220), (16, 45, 60), 30), ('action-l', (-300, 160, 220), (-16, 45, 60), 30), ('knob', (200, 140, 160), (60, 45, 60), 26),
            ('grip', (260, -60, 120), (0, -50, -20), 34), ('mag', (240, -200, 260), (0, -30, 100), 30), ('fore', (300, -40, 560), (0, 10, 380), 30),
            ('brake', (180, 120, 1120), (0, 47, 960), 26), ('scope', (300, 220, 260), (0, 110, 110), 34), ('riser', (220, 200, -120), (0, 60, -290), 32),
            ('top', (-100, 320, -260), (0, 60, 0), 40)]


def pbr_views(ch, d, out, tag):
    os.makedirs(out, exist_ok=True); sh = C.pbr_shader(os.path.join(d, 'albedo.png'), os.path.join(d, 'surface.png'))
    kw = dict(mode='pbr', shader=sh, background=PBR_BG, supersample=2)
    for name, tgt, half, size in (('right', FULL[0], FULL[1], (2400, 1000)), ('left', FULL[0], FULL[1], (2400, 1000)), ('top', FULL[0], FULL[1], (2400, 560)),
                                  ('right', (0, 0, -200), 220, (1600, 1100)), ('left', (0, 0, -200), 220, (1600, 1100))):
        cam = C.Ortho(name, tgt, half, size); img = cam.render(ch, **kw); img.save(os.path.join(out, '%s-%s-%d.png' % (tag, name, half)))
    C.persp(ch, EYE_34, TGT_34, size=(2200, 1300), fov=34, **kw).save(os.path.join(out, '%s-34.png' % tag))
    C.persp(ch, EYE_34RL, TGT_34, size=(2200, 1300), fov=34, **kw).save(os.path.join(out, '%s-34rl.png' % tag))
    C.persp(ch, SHOOTER[0], SHOOTER[1], size=(2000, 1300), fov=50, **kw).save(os.path.join(out, '%s-shooter.png' % tag))
    for key, eye, tgt, fov in CLOSEUPS:
        C.persp(ch, eye, tgt, size=(1800, 1240), fov=fov, **kw).save(os.path.join(out, '%s-z-%s.png' % (tag, key)))


GUN_LEN = 1395.0


def _distance_sheet(ch, sh, path, title):
    """The gun in the headset: side views and a three-quarter view rendered large, then resampled to the pixels a
    Quest 3 gives it (about 25 px per degree; the gun is 1.39 m long) at 3, 6 and 10 m, shown blown up."""
    kw = dict(mode='pbr', shader=sh, background=PBR_BG, supersample=2)
    W, H = 2400, 1000; gun_px = GUN_LEN / (2 * FULL[1]) * W
    tiles = []
    views = [('right', C.Ortho('right', FULL[0], FULL[1], (W, H)).render(ch, **kw)), ('left', C.Ortho('left', FULL[0], FULL[1], (W, H)).render(ch, **kw)),
             ('three-quarter', C.persp(ch, EYE_34, TGT_34, size=(W, H), fov=30, **kw))]
    for name, big in views:
        for metres in (3, 6, 10):
            px = 2 * np.degrees(np.arctan(GUN_LEN / 1000 / 2 / metres)) * 25.0; k = px / gun_px
            small = big.resize((max(1, round(W * k)), max(1, round(H * k))), Image.LANCZOS)
            up = max(1, int(700 / small.width)); img = small.resize((small.width * up, small.height * up), Image.NEAREST)
            canvas = Image.new('RGB', (760, 360), tuple(int(c * 255) for c in PBR_BG)); canvas.paste(img, ((760 - img.width) // 2, (360 - img.height) // 2))
            C.caption(canvas, '%s at %d m (gun %d px, shown %dx)' % (name, metres, round(px), up), 15); tiles.append(canvas)
    C.grid_sheet(tiles, 3, title=title).save(path)


def distance(d, out, tag='look'):
    from . import awp_paint as PT
    ch = M.build(); C.atlas.pack(ch, int(os.path.basename(d).split('-')[1]))
    for c in ch: c.metallic = PT.metallic(c)
    sh = C.pbr_shader(os.path.join(d, 'albedo.png'), os.path.join(d, 'surface.png'))
    _distance_sheet(ch, sh, os.path.join(out, '%s-distance.png' % tag), 'AWP STRIX at game distance (Quest 3 pixels)')


def final(log=print):
    """2048 px, 2x supersampled bake, then install into SPEED WeaponSkins (first in the awp skins list)."""
    import shutil
    ch, d = do_bake(2048, 2, log)
    bdir = os.path.join(EVID, 'backup'); os.makedirs(bdir, exist_ok=True)
    stamp = time.strftime('%Y%m%d_%H%M'); src = os.path.join(C.DEST, 'index.json')
    shutil.copy2(src, os.path.join(bdir, 'index.json.%s.bak' % stamp))   # not beside it: StreamingAssets ships every file
    entry, stats_ = C.install_skin('awp', M, ch, d, SKIN_ID, SKIN_LABEL, first=True, log=log)
    log('installed %s: %d triangles, %d vertices, slots %s' % (entry['file'], stats_['triangles'], stats_['vertices'], stats_['slots']))
    return ch, d


def _shot(charts, sh, cam=None, eye=None, tgt=None, size=(1600, 1000), fov=30):
    kw = dict(mode='pbr', shader=sh, background=PBR_BG, supersample=2)
    C.prime(sh, charts)
    if cam is not None: return cam.render(charts, **kw)
    return C.persp(charts, eye, tgt, size=size, fov=fov, **kw)


def evidence(log=print):
    """Renders of the INSTALLED skin (read back from WeaponSkins/), reload states, distance and comparison sheets."""
    ch, sh = C.installed_skin('awp', SKIN_ID); out = EVID; t0 = time.time()

    def save(img, name, cap):
        C.caption(img, cap); path = os.path.join(out, name); img.save(path); log(path); return img
    big = (2800, 1170)
    save(_shot(ch, sh, C.Ortho('right', FULL[0], FULL[1], big)), 'strix-right.png', 'AWP STRIX, right side (installed skin, read back from WeaponSkins)')
    save(_shot(ch, sh, C.Ortho('left', FULL[0], FULL[1], big)), 'strix-left.png', 'AWP STRIX, left side')
    save(_shot(ch, sh, C.Ortho('top', FULL[0], FULL[1], (2800, 650))), 'strix-top.png', 'AWP STRIX, top')
    save(_shot(ch, sh, eye=EYE_34, tgt=TGT_34, size=(2400, 1500), fov=34), 'strix-34.png', 'AWP STRIX, three-quarter front right')
    save(_shot(ch, sh, eye=EYE_34RL, tgt=TGT_34, size=(2400, 1500), fov=34), 'strix-34-rear-left.png', 'AWP STRIX, three-quarter rear left')
    save(_shot(ch, sh, eye=SHOOTER[0], tgt=SHOOTER[1], size=(2400, 1500), fov=50), 'strix-shooter.png', 'AWP STRIX, the shooter\'s view (behind and above, left)')
    save(_shot(ch, sh, eye=SCOPE_EYE[0], tgt=SCOPE_EYE[1], size=(1800, 1400), fov=40), 'strix-scope-eye.png',
         'scope eye: on the scope axis 90 mm behind the eyepiece (the game draws the scope picture itself)')
    save(_shot(ch, sh, C.Ortho('right', (0, 0, -200), 220, (1800, 1240))), 'strix-butt-right.png', 'butt, right: the owl')
    save(_shot(ch, sh, C.Ortho('left', (0, 0, -200), 220, (1800, 1240))), 'strix-butt-left.png', 'butt, left: the owl')
    save(_shot(ch, sh, C.Ortho('right', (0, 40, 70), 190, (1800, 1240))), 'strix-action-right.png', 'action, right: bolt handle, port')
    for key, eye, tgt, fov in CLOSEUPS:
        save(_shot(ch, sh, eye=eye, tgt=tgt, size=(1800, 1240), fov=fov), 'strix-z-%s.png' % key, 'close-up: %s' % key)
    tiles = []
    for tag, dz, mag in (('at rest', 0, True), ('bolt back 60 mm', 60.0, True), ('bolt back 115 mm: the action cycles', D.BOLT_TRAVEL_MAX, True),
                         ('magazine out (slot 2 hidden)', 0, False)):
        cs = C.moved(ch, {BOLT}, dz=-dz); cs = [c for c in cs if mag or c.part != MAG]
        for view_name in ('right', 'left'):
            img = _shot(cs, sh, C.Ortho(view_name, (0, 0, 20), 260, (1300, 900))); C.caption(img, '%s, %s' % (tag, view_name)); tiles.append(img)
    loose = C.moved([c for c in ch if c.part == MAG], {MAG}, dy=-170, dz=-20)
    img = _shot([c for c in ch if c.part != MAG] + loose, sh, eye=(380, -480, 380), tgt=(0, -120, 100), size=(1300, 900), fov=42)
    C.caption(img, 'magazine out: the well from below, the loose magazine'); tiles.append(img)
    img = _shot(C.moved(ch, {BOLT}, dz=-D.BOLT_TRAVEL_MAX), sh, eye=(260, 170, 260), tgt=(10, 45, 110), size=(1300, 900), fov=30)
    C.caption(img, 'bolt back 115 mm: open port, brass in the chamber'); tiles.append(img)
    C.grid_sheet(tiles, 2, title='AWP STRIX reload states (installed skin)').save(os.path.join(out, 'strix-reload-states.png')); log(os.path.join(out, 'strix-reload-states.png'))
    _distance_sheet(ch, sh, os.path.join(out, 'strix-distance.png'), 'AWP STRIX at game distance (installed skin, Quest 3 pixels)')
    log(os.path.join(out, 'strix-distance.png'))
    check(ch, log)
    compare(ch, sh, log)
    log('evidence %.0fs' % (time.time() - t0))


def compare(ch, sh, log=print):
    """STRIX next to AWP ISOBAR (previous default), CX4 HOWL and DT-11 Heirloom: same lights, background and WORLD scale."""
    rows = [('AWP STRIX (new model and paint)', ch, sh, 'awp')]
    for gun, skin, label in (('awp', 'isobar', 'AWP ISOBAR (previous default)'), ('cx4', 'howl', 'CX4 HOWL (W4)'), ('dt11', 'heirloom', 'DT-11 Heirloom (the bar)')):
        r, rs = C.installed_skin(gun, skin); rows.append((label, r, rs, gun))
    tiles = []; closes = []
    lengths = [np.ptp(np.vstack([c.P for c in cs])[:, 2]) * 1000 * WORLD_SCALE[gun] for _, cs, _, gun in rows]
    half_world = max(lengths) * .53
    for label, cs, shd, gun in rows:
        P = np.vstack([c.P for c in cs]) * 1000; lo, hi = P.min(0), P.max(0); ctr = (lo + hi) / 2
        k = WORLD_SCALE[gun]; img = _shot(cs, shd, C.Ortho('right', (0, ctr[1], ctr[2]), half_world / k, (2200, 720)))
        C.caption(img, '%s, right side, same world scale' % label); tiles.append(img)
        tgt = {'awp': (0, 10, -150), 'cx4': (0, 20, 20)}.get(gun, (0, ctr[1], lo[2] + (hi[2] - lo[2]) * .3))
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

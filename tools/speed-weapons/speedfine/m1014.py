"""M1014 UNDERTOW driver.

    cd ~/ashfall/speed/tools/speed-weapons
    PY=/home/you/miniconda3/envs/gunskins/bin/python
    $PY -m speedfine.m1014 greybox OUT_DIR        # ortho views with datums and the source ghost, close-ups, 3/4s, reload states
    $PY -m speedfine.m1014 gbcompare OUT_DIR      # grey box beside CINDER, PLAGUE DOCTOR and the source at one scale
    $PY -m speedfine.m1014 stats                  # chart / triangle counts, bounding boxes, datum checks
    $PY -m speedfine.m1014 look 2048 1 OUT_DIR    # look-dev bake (work/bake-2048-ss1) + views and close-ups
    $PY -m speedfine.m1014 distance 2048 1 OUT    # the gun in Quest 3 pixels at 3 / 6 / 10 m
    $PY -m speedfine.m1014 final                  # 2048 px ss2 bake, back up index.json, install UNDERTOW into SPEED WeaponSkins
    $PY -m speedfine.m1014 evidence               # renders of the INSTALLED skin, reload states, comparison sheets
"""
import os, sys, time
import numpy as np
from PIL import Image
from . import common as C
from . import m1014_datums as D
from . import m1014_model as M
from .mk18 import ghost_edges
from .cx4 import _plane_cut

GREY = dict(rec=(.30, .31, .33), rec_in=(.12, .12, .13), cavity=(.03, .03, .03), rail=(.24, .24, .25), steel=(.62, .62, .64), steel_dark=(.25, .25, .27),
            wood=(.22, .30, .26), rubber=(.08, .08, .08), spacer=(.85, .82, .72), bronze=(.62, .44, .24), barrel=(.20, .20, .22), tube=(.24, .24, .26),
            boltsteel=(.62, .62, .64), brass=(.80, .62, .25), hull=(.45, .12, .10), plate=(.36, .37, .39))
BG = (.36, .38, .42)
WORK = '/home/you/ashfall/campaign/speed/weapons/m1014/work'
EVID = '/home/you/ashfall/campaign/speed/weapons/m1014'
SKIN_ID, SKIN_LABEL = 'undertow', 'UNDERTOW'
FULL = ((0, 0, 170), 640)            # whole-gun ortho target and half width (model mm)
TGT_34 = (0, 10, 170)
EYE_34 = (1300, 520, 900)
EYE_34RL = (-1300, 560, -520)
SHOOTER = ((-140, 230, -380), (0, 80, 250))     # behind and above, a little left
SIGHT = ((0, 139, -330), (0, 139, 400))          # through the reflex window line
WORLD_SCALE = dict(m1014=1.0, awp=1.0, mp9=1.0, cx4=.855, ump=.7182, mp5=.684, mk18=.92, px4=.7, dt11=1.6)
BOLT, METAL, WOOD = M.BOLT, M.METAL, M.WOOD


def render_view(ch, src, name, tgt, half, size, datums=True, ghost=True):
    cam = C.Ortho(name, tgt, half, size)
    img = cam.render(ch, mode='material', colors=GREY, cull=True, supersample=2, background=BG)
    if ghost:
        e = ghost_edges(cam, src, size); a = np.asarray(img).copy(); a[e > 0] = (0, 230, 255); img = Image.fromarray(a)
    if datums: C.overlay_datums(img, cam, D.datum_list(), grid=50 if half > 150 else 10)
    return img, cam


def optic_charts():
    """The game's generated reflex housing (R23ReflexOptic.Initialize, mount .139) as grey boxes, for the views."""
    from fine import kit
    out = []; w = .039 * np.sqrt(2); h = .035 * np.sqrt(2); half = h / 2; mount = np.array([0, .139, .10])
    boxes = [((w + .012, .012, .068), (0, -half - .009, .014)), ((.034, .008, .052), (0, -half - .019, .014))]
    for side in (-1, 1):
        boxes += [((w + .006, .003, .028), (0, side * (half + .0015), .0112)), ((.003, h, .028), (side * (w * .5 + .0015), 0, .0112))]
    for k, (size, pos) in enumerate(boxes):
        c = mount + np.array(pos); s = np.array(size) / 2 * 1000; c = c * 1000
        loop = S_rrect(s[2] * 2, s[1] * 2, c[2], c[1])
        from . import shapes as S
        S.xplate(out, 'optic%d' % k, loop, c[0] - s[0], c[0] + s[0], 'optic#0', 'optic', 'optic', b_left=.3, b_right=.3, density=.1)
    return out


def S_rrect(w, h, cz, cy):
    from . import shapes as S
    return S.rrect_loop(w, h, min(.8, h / 3), cx=cz, cy=cy)


def greybox(out):
    os.makedirs(out, exist_ok=True); t0 = time.time()
    ch = M.build(); src = C.source_charts('m1014'); opt = optic_charts(); GREY['optic'] = (.10, .11, .12)
    print('charts %d, triangles %d, build %.1fs' % (len(ch), sum(len(c.T) for c in ch), time.time() - t0))
    for name in ('right', 'left', 'top', 'bottom'):
        img, _ = render_view(ch, src, name, FULL[0], FULL[1], (2400, 1000) if name in ('right', 'left') else (2400, 560))
        C.caption(img, 'M1014 UNDERTOW greybox, %s (cyan: the game\'s source art outline; marks: gameplay datums)' % name)
        img.save(os.path.join(out, 'gb-%s.png' % name))
    for name in ('right', 'left'):
        img, _ = render_view(ch + opt, src, name, FULL[0], FULL[1], (2400, 1000), datums=False, ghost=False)
        C.caption(img, 'M1014 UNDERTOW greybox, %s, clean (with the game\'s reflex housing)' % name); img.save(os.path.join(out, 'gb-%s-clean.png' % name))
    for name in ('front', 'rear'):
        img, _ = render_view(ch, src, name, (0, 0, 0), 150, (900, 1100))
        C.caption(img, 'greybox, %s' % name); img.save(os.path.join(out, 'gb-%s.png' % name))
    for name, tgt, half, tag in (('right', (0, 40, 70), 170, 'action-r'), ('left', (0, 40, 70), 170, 'action-l'), ('right', (0, -10, -250), 200, 'butt-r'),
                                 ('right', (0, -30, -20), 120, 'grip-r'), ('right', (0, 50, 610), 130, 'tentacle-r'), ('right', (0, 60, 720), 80, 'muzzle-r'),
                                 ('right', (0, 40, 365), 140, 'fore-r'), ('bottom', (0, 0, 170), 110, 'mouth-b')):
        img, _ = render_view(ch, src, name, tgt, half, (1600, 1100), datums=False, ghost=False)
        C.caption(img, 'greybox close-up, %s' % tag); img.save(os.path.join(out, 'gb-zoom-%s.png' % tag))
    for tag, eye, tgt in (('34-fr', EYE_34, TGT_34), ('34-rl', EYE_34RL, TGT_34), ('34-action', (380, 200, 330), (0, 50, 80)),
                          ('34-tentacle', (260, 150, 760), (0, 60, 600)), ('34-below', (380, -420, 380), (0, 0, 120))):
        q = C.persp(ch + opt, eye, tgt, size=(1800, 1200), fov=34, mode='material', colors=GREY, background=BG)
        C.caption(q, 'greybox, three-quarter %s' % tag); q.save(os.path.join(out, 'gb-%s.png' % tag))
    q = C.persp(ch + opt, SHOOTER[0], SHOOTER[1], size=(1800, 1200), fov=50, mode='material', colors=GREY, background=BG)
    C.caption(q, 'greybox, shooter\'s eye (behind and above, left)'); q.save(os.path.join(out, 'gb-shooter.png'))
    states = []
    for tag, chs in (('handle back 38 mm (shot kick)', C.moved(ch, {BOLT}, dz=-D.SHOT_KICK)), ('handle back 100 mm (full pull)', C.moved(ch, {BOLT}, dz=-D.BOLT_TRAVEL_MAX))):
        for name in ('right', 'left'):
            img, _ = render_view(chs, src, name, (0, 30, 80), 200, (1300, 900), datums=False, ghost=False)
            C.caption(img, '%s, %s' % (tag, name)); states.append(img)
    C.grid_sheet(states, 2, title='M1014 UNDERTOW greybox reload states').save(os.path.join(out, 'gb-reload-states.png'))
    print('wrote', out, '%.1fs' % (time.time() - t0))


def gbcompare(out):
    os.makedirs(out, exist_ok=True); ch = M.build()
    tiles = []
    rows = [('UNDERTOW grey box', ch, dict(mode='material', colors=GREY))]
    for skin, label in (('cinder', 'CINDER (current default)'), ('plague', 'PLAGUE DOCTOR')):
        r, rs = C.installed_skin('m1014', skin); rows.append((label, r, dict(mode='pbr', shader=rs)))
    rows.append(('game source art', C.source_charts('m1014'), dict(mode='material', colors=dict(src=(.55, .55, .58), src_mag=(.75, .55, .35)))))
    for label, cs, kw in rows:
        cam = C.Ortho('right', FULL[0], FULL[1], (2200, 900)); img = cam.render(cs, cull=False, supersample=2, background=BG, **kw)
        C.caption(img, label + ', right side, same scale'); tiles.append(img)
    C.grid_sheet(tiles, 1, title='M1014 shape: new grey box vs the current skins and the source').save(os.path.join(out, 'gb-compare.png'))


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
    bolt = pts(lambda c: c.part == BOLT); knob = bolt[bolt[:, 0] > M.KNOB_X[0] - .1]
    kc = (knob.min(0) + knob.max(0)) / 2; H = np.array(D.HANDLE)
    log('knob x %.2f..%.2f, bounds centre %s (handle datum %s), off by %.2f mm; Reach(.115) at rest %s, after 100 mm pull from the knob %s' % (
        knob[:, 0].min(), knob[:, 0].max(), kc.round(2), H, np.linalg.norm(kc - H), D.reach_ok(kc, H, .115), D.reach_ok(kc - [0, 0, 100], H - [0, 0, 100], .115)))
    stem = bolt[(bolt[:, 0] > M.CARRIER['x'] + 3.5) & (bolt[:, 0] < M.KNOB_X[0] - .1)]
    sz, sy = M.SLOT['z'], M.SLOT['y']
    log('stem (x > carrier + 3.5) vs the slot at the right wall (x %.0f): z %.1f..%.1f y %.1f..%.1f at rest; %.1f..%.1f at 100 mm; slot z %.0f..%.0f y %.0f..%.0f -> clear %s' % (
        M.RHW, stem[:, 2].min(), stem[:, 2].max(), stem[:, 1].min(), stem[:, 1].max(), stem[:, 2].min() - 100, stem[:, 2].max() - 100, sz[0], sz[1], sy[0], sy[1],
        stem[:, 1].min() > sy[0] and stem[:, 1].max() < sy[1] and stem[:, 2].min() - 100 > sz[0] and stem[:, 2].max() < sz[1]))
    inner = bolt[np.abs(bolt[:, 0]) < M.RHW - M.REC_WALL]
    log('carrier + head: x %.1f..%.1f y %.1f..%.1f z %.1f..%.1f at rest -> z %.1f..%.1f at 100 mm (receiver inner x +-%.0f y %.0f..%.0f, rear z %.0f)' % (
        inner[:, 0].min(), inner[:, 0].max(), inner[:, 1].min(), inner[:, 1].max(), inner[:, 2].min(), inner[:, 2].max(), inner[:, 2].min() - 100, inner[:, 2].max() - 100,
        M.RHW - M.REC_WALL, M.REC_BOT + M.REC_WALL, M.REC_TOP - M.REC_WALL, M.REC_Z[0]))
    mirror = bolt.copy(); mirror[:, 0] = 2 * 0 - mirror[:, 0]   # node at x -60 with scale -1: model x -> -x
    km = mirror[mirror[:, 0] < -M.KNOB_X[0] + .1]
    log('left-handed mirror: knob centre x %.2f (datum -60); carrier x %.1f..%.1f' % ((km[:, 0].min() + km[:, 0].max()) / 2,
        mirror[np.abs(mirror[:, 0]) < 14][:, 0].min(), mirror[np.abs(mirror[:, 0]) < 14][:, 0].max()))
    metal = [c for c in ch if c.part == METAL]; wood = [c for c in ch if c.part == WOOD]; body = metal + wood
    mP = np.vstack([c.P for c in metal]) * 1000; wP = np.vstack([c.P for c in wood]) * 1000
    lp = M.LPORT; pk = D.pack_at_socket()
    log('loading port x %.1f..%.1f z %.0f..%.0f; pack at the socket x %.1f..%.1f z %.0f..%.0f top y %.1f; mouth bottom y %.1f' % (
        lp['x'][0], lp['x'][1], lp['z'][0], lp['z'][1], pk['x'][0], pk['x'][1], pk['z'][0], pk['z'][1], pk['y'][1],
        mP[(np.abs(mP[:, 0]) < M.RHW) & (mP[:, 2] > lp['z'][0] - 12) & (mP[:, 2] < lp['z'][1] + 12) & (mP[:, 1] < M.REC_BOT)][:, 1].min()))
    # by position, so it also works on installed (unnamed) charts: the rail is the only metal above the receiver top there
    rail = mP[(np.abs(mP[:, 0]) <= 10.6) & (mP[:, 1] > M.REC_TOP + .5) & (mP[:, 2] > M.RAIL_Z[0] - 1) & (mP[:, 2] < M.RAIL_Z[1] + 1)]
    ob = D.OPTIC_BASE
    log('rail top y %.2f (optic base bottom %.2f, foot %.2f..%.2f); rail z %.0f..%.0f covers the base z %.0f..%.0f' % (rail[:, 1].max(), ob['y'][0],
        D.OPTIC_FOOT['y'][0], D.OPTIC_FOOT['y'][1], rail[:, 2].min(), rail[:, 2].max(), ob['z'][0], ob['z'][1]))
    q = _plane_cut(wood, 1, D.GLOVE[1]); q = q[(np.abs(q[:, 0]) < 1.5) & (q[:, 2] < 0) & (q[:, 2] > -120)]
    log('backstrap at the glove height y %.1f: z %.1f (glove contact z %.1f)' % (D.GLOVE[1], q[:, 2].min(), D.GLOVE[2]))
    q = _plane_cut(wood, 2, D.SUPPORT[2]); q = q[np.abs(q[:, 0]) < 3]
    log('fore-end at the support z %.0f: y %.1f..%.1f (support y %.1f -> %.1f mm below the belly)' % (D.SUPPORT[2], q[:, 1].min(), q[:, 1].max(), D.SUPPORT[1],
        q[:, 1].min() - D.SUPPORT[1]))
    allP = np.vstack([c.P for c in ch]) * 1000
    log('muzzle: choke front z %.1f (datum %.1f) round y %.1f; max z %.1f; body lowest y %.1f (source -113.3), rearmost z %.1f (source -436.1)' % (
        mP[np.abs(mP[:, 0]) < 9.5][:, 2].max(), D.MUZZLE[2], D.BORE_Y, allP[:, 2].max(), np.vstack([mP, wP])[:, 1].min(), np.vstack([mP, wP])[:, 2].min()))
    # bore clear: nothing of the body in front of the muzzle on the bore axis
    near = allP[(allP[:, 2] > D.MUZZLE[2] + .5) & (np.hypot(allP[:, 0], allP[:, 1] - D.BORE_Y) < 12)]
    log('points ahead of the muzzle within 12 mm of the bore axis: %d' % len(near))


def do_bake(size=1024, ss=1, log=print):
    from . import m1014_paint as PT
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
CLOSEUPS = [('kraken-r', (420, 20, -60), (21, -10, -290), 32), ('kraken-l', (-420, 20, -60), (-21, -10, -290), 32),
            ('engrave-r', (300, 120, 190), (22, 60, 80), 30), ('engrave-l', (-300, 120, 190), (-22, 60, 80), 30), ('knob', (200, 110, 190), (50, 45, 100), 26),
            ('grip', (260, -60, 120), (0, -40, -30), 34), ('mouth', (240, -220, 300), (0, 10, 170), 30), ('fore', (300, -40, 520), (0, 35, 370), 30),
            ('tentacle', (200, 120, 720), (0, 60, 600), 30), ('muzzle', (160, 110, 860), (0, 70, 740), 26), ('top', (-100, 320, -200), (0, 80, 40), 40)]


def pbr_views(ch, d, out, tag):
    os.makedirs(out, exist_ok=True); sh = C.pbr_shader(os.path.join(d, 'albedo.png'), os.path.join(d, 'surface.png'))
    kw = dict(mode='pbr', shader=sh, background=PBR_BG, supersample=2)
    for name, tgt, half, size in (('right', FULL[0], FULL[1], (2400, 1000)), ('left', FULL[0], FULL[1], (2400, 1000)), ('top', FULL[0], FULL[1], (2400, 560)),
                                  ('right', (0, -5, -250), 200, (1600, 1100)), ('left', (0, -5, -250), 200, (1600, 1100)),
                                  ('right', (0, 45, 80), 170, (1600, 1100)), ('left', (0, 45, 80), 170, (1600, 1100))):
        cam = C.Ortho(name, tgt, half, size); img = cam.render(ch, **kw); img.save(os.path.join(out, '%s-%s-%d.png' % (tag, name, half)))
    C.persp(ch, EYE_34, TGT_34, size=(2200, 1300), fov=34, **kw).save(os.path.join(out, '%s-34.png' % tag))
    C.persp(ch, EYE_34RL, TGT_34, size=(2200, 1300), fov=34, **kw).save(os.path.join(out, '%s-34rl.png' % tag))
    C.persp(ch, SHOOTER[0], SHOOTER[1], size=(2000, 1300), fov=50, **kw).save(os.path.join(out, '%s-shooter.png' % tag))
    for key, eye, tgt, fov in CLOSEUPS:
        C.persp(ch, eye, tgt, size=(1800, 1240), fov=fov, **kw).save(os.path.join(out, '%s-z-%s.png' % (tag, key)))


GUN_LEN = 1215.0


def _distance_sheet(ch, sh, path, title):
    """The gun in the headset: side views and a three-quarter view rendered large, then resampled to the pixels a
    Quest 3 gives it (about 25 px per degree; the gun is 1.2 m long) at 3, 6 and 10 m, shown blown up."""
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
    from . import m1014_paint as PT
    ch = M.build(); C.atlas.pack(ch, int(os.path.basename(d).split('-')[1]))
    for c in ch: c.metallic = PT.metallic(c)
    sh = C.pbr_shader(os.path.join(d, 'albedo.png'), os.path.join(d, 'surface.png'))
    _distance_sheet(ch, sh, os.path.join(out, '%s-distance.png' % tag), 'M1014 UNDERTOW at game distance (Quest 3 pixels)')


def final(log=print):
    """2048 px, 2x supersampled bake, then install into SPEED WeaponSkins (first in the m1014 skins list)."""
    import shutil
    ch, d = do_bake(2048, 2, log)
    bdir = os.path.join(EVID, 'backup'); os.makedirs(bdir, exist_ok=True)
    stamp = time.strftime('%Y%m%d_%H%M'); src = os.path.join(C.DEST, 'index.json')
    shutil.copy2(src, os.path.join(bdir, 'index.json.%s.bak' % stamp))   # not beside it: StreamingAssets ships every file
    entry, stats_ = C.install_skin('m1014', M, ch, d, SKIN_ID, SKIN_LABEL, first=True, log=log)
    log('installed %s: %d triangles, %d vertices, slots %s' % (entry['file'], stats_['triangles'], stats_['vertices'], stats_['slots']))
    return ch, d


def _shot(charts, sh, cam=None, eye=None, tgt=None, size=(1600, 1000), fov=30):
    kw = dict(mode='pbr', shader=sh, background=PBR_BG, supersample=2)
    C.prime(sh, charts)
    if cam is not None: return cam.render(charts, **kw)
    return C.persp(charts, eye, tgt, size=size, fov=fov, **kw)


def evidence(log=print):
    """Renders of the INSTALLED skin (read back from WeaponSkins/), reload states, distance and comparison sheets."""
    ch, sh = C.installed_skin('m1014', SKIN_ID); out = EVID; t0 = time.time()
    opt = optic_charts(); GREY['optic'] = (.10, .11, .12)

    def save(img, name, cap):
        C.caption(img, cap); path = os.path.join(out, name); img.save(path); log(path); return img
    big = (2800, 1170)
    save(_shot(ch, sh, C.Ortho('right', FULL[0], FULL[1], big)), 'undertow-right.png', 'M1014 UNDERTOW, right side (installed skin, read back from WeaponSkins)')
    save(_shot(ch, sh, C.Ortho('left', FULL[0], FULL[1], big)), 'undertow-left.png', 'M1014 UNDERTOW, left side')
    save(_shot(ch, sh, C.Ortho('top', FULL[0], FULL[1], (2800, 650))), 'undertow-top.png', 'M1014 UNDERTOW, top')
    save(_shot(ch, sh, eye=EYE_34, tgt=TGT_34, size=(2400, 1500), fov=34), 'undertow-34.png', 'M1014 UNDERTOW, three-quarter front right')
    save(_shot(ch, sh, eye=EYE_34RL, tgt=TGT_34, size=(2400, 1500), fov=34), 'undertow-34-rear-left.png', 'M1014 UNDERTOW, three-quarter rear left')
    save(_shot(ch, sh, eye=SHOOTER[0], tgt=SHOOTER[1], size=(2400, 1500), fov=50), 'undertow-shooter.png', 'M1014 UNDERTOW, the shooter\'s view (behind and above, left; the game adds its reflex sight)')
    save(_shot(ch, sh, eye=SIGHT[0], tgt=SIGHT[1], size=(1800, 1400), fov=40), 'undertow-sightpicture.png',
         'sight picture: eye on the reflex window line (y 139); the game draws the reflex housing itself')
    save(_shot(ch, sh, C.Ortho('right', (0, -5, -250), 200, (1800, 1240))), 'undertow-butt-right.png', 'butt, right: the kraken')
    save(_shot(ch, sh, C.Ortho('left', (0, -5, -250), 200, (1800, 1240))), 'undertow-butt-left.png', 'butt, left: the kraken')
    save(_shot(ch, sh, C.Ortho('right', (0, 45, 80), 170, (1800, 1240))), 'undertow-receiver-right.png', 'receiver, right: engraving, port, handle')
    save(_shot(ch, sh, C.Ortho('left', (0, 45, 80), 170, (1800, 1240))), 'undertow-receiver-left.png', 'receiver, left: engraving, handle slot')
    for key, eye, tgt, fov in CLOSEUPS:
        save(_shot(ch, sh, eye=eye, tgt=tgt, size=(1800, 1240), fov=fov), 'undertow-z-%s.png' % key, 'close-up: %s' % key)
    tiles = []
    for tag, dz in (('at rest', 0), ('shot kick 38 mm', D.SHOT_KICK), ('handle back 85 mm: the action cycles', D.BOLT_CYCLE), ('handle back 100 mm (full pull)', D.BOLT_TRAVEL_MAX)):
        cs = C.moved(ch, {BOLT}, dz=-dz)
        for view_name in ('right', 'left'):
            img = _shot(cs, sh, C.Ortho(view_name, (0, 30, 80), 200, (1300, 900))); C.caption(img, '%s, %s' % (tag, view_name)); tiles.append(img)
    img = _shot(C.moved(ch, {BOLT}, dz=-D.BOLT_TRAVEL_MAX), sh, eye=(260, 150, 330), tgt=(10, 65, 160), size=(1300, 900), fov=30)
    C.caption(img, 'handle back 100 mm: open port, shell on the lifter'); tiles.append(img)
    img = _shot(ch, sh, eye=(300, -420, 330), tgt=(0, 10, 170), size=(1300, 900), fov=34)
    C.caption(img, 'loading port from below (the six-shell pack is pushed up here)'); tiles.append(img)
    # left-handed: the bolt node at x -60 with x scale -1 (model x -> -x)
    lefty = []
    for c in ch:
        if c.part == BOLT:
            import copy
            d = copy.copy(c); d.P = c.P * np.array([-1, 1, 1]); d.N = c.N * np.array([-1, 1, 1]); d.T = c.T[:, ::-1]; lefty.append(d)
        else: lefty.append(c)
    img = _shot(lefty, sh, C.Ortho('left', (0, 30, 80), 200, (1300, 900))); C.caption(img, 'left-handed player: handle mirrored to the left slot'); tiles.append(img)
    img = _shot(C.moved(lefty, {BOLT}, dz=-D.BOLT_TRAVEL_MAX), sh, C.Ortho('left', (0, 30, 80), 200, (1300, 900)))
    C.caption(img, 'left-handed, handle back 100 mm'); tiles.append(img)
    C.grid_sheet(tiles, 2, title='M1014 UNDERTOW reload states (installed skin)').save(os.path.join(out, 'undertow-reload-states.png'))
    log(os.path.join(out, 'undertow-reload-states.png'))
    _distance_sheet(ch, sh, os.path.join(out, 'undertow-distance.png'), 'M1014 UNDERTOW at game distance (installed skin, Quest 3 pixels)')
    log(os.path.join(out, 'undertow-distance.png'))
    check(ch, log)
    compare(ch, sh, log)
    log('evidence %.0fs' % (time.time() - t0))


def compare(ch, sh, log=print):
    """UNDERTOW next to M1014 CINDER (previous default), PLAGUE DOCTOR and DT-11 Heirloom: same lights, background and WORLD scale."""
    rows = [('M1014 UNDERTOW (new model and paint)', ch, sh, 'm1014')]
    for gun, skin, label in (('m1014', 'cinder', 'M1014 CINDER (previous default)'), ('m1014', 'plague', 'M1014 PLAGUE DOCTOR'), ('dt11', 'heirloom', 'DT-11 Heirloom (the bar)')):
        r, rs = C.installed_skin(gun, skin); rows.append((label, r, rs, gun))
    tiles = []; closes = []
    lengths = [np.ptp(np.vstack([c.P for c in cs])[:, 2]) * 1000 * WORLD_SCALE[gun] for _, cs, _, gun in rows]
    half_world = max(lengths) * .53
    for label, cs, shd, gun in rows:
        P = np.vstack([c.P for c in cs]) * 1000; lo, hi = P.min(0), P.max(0); ctr = (lo + hi) / 2
        k = WORLD_SCALE[gun]; img = _shot(cs, shd, C.Ortho('right', (0, ctr[1], ctr[2]), half_world / k, (2200, 720)))
        C.caption(img, '%s, right side, same world scale' % label); tiles.append(img)
        tgt = {'m1014': (0, 40, 60)}.get(gun, (0, ctr[1], lo[2] + (hi[2] - lo[2]) * .3))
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

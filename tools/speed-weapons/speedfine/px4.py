"""PX4 WITCHMOTH driver.

    cd ~/ashfall/speed/tools/speed-weapons
    PY=/home/you/miniconda3/envs/gunskins/bin/python
    $PY -m speedfine.px4 greybox OUT_DIR        # ortho views with datums and the source ghost, close-ups, 3/4s, slide states
    $PY -m speedfine.px4 gbcompare OUT_DIR      # grey box under SQUALL and the source at one scale
    $PY -m speedfine.px4 stats                  # chart / triangle counts, bounding boxes, datum checks
    $PY -m speedfine.px4 look 2048 1 OUT_DIR    # look-dev bake (work/bake-2048-ss1) + views and close-ups
    $PY -m speedfine.px4 distance 2048 1 OUT    # the gun at arm's length and at 1.5 / 3 / 6 m in Quest 3 pixels
    $PY -m speedfine.px4 final                  # 2048 px ss2 bake, back up index.json, install WITCHMOTH into SPEED WeaponSkins
    $PY -m speedfine.px4 evidence               # renders of the INSTALLED skin, reload states, comparison sheets
"""
import os, sys, time
import numpy as np
from PIL import Image, ImageDraw
from . import common as C
from . import px4_datums as D
from . import px4_model as M
from .mk18 import ghost_edges

GREY = dict(slide=(.42, .36, .46), slide_in=(.13, .12, .14), cavity=(.04, .04, .04), sight=(.16, .16, .17), oldbrass=(.72, .56, .28), frame=(.22, .22, .23),
            frame_in=(.10, .10, .11), grip=(.30, .30, .31), steel_dark=(.25, .25, .27), barrel=(.55, .55, .57), mag=(.20, .21, .24), follower=(.42, .42, .42),
            lips=(.30, .30, .31), casing=(.80, .62, .25), bullet=(.60, .45, .30))
BG = (.36, .38, .42)
WORK = '/home/you/ashfall/campaign/speed/weapons/px4/work'
EVID = '/home/you/ashfall/campaign/speed/weapons/px4'
SKIN_ID, SKIN_LABEL = 'witchmoth', 'WITCHMOTH'
FULL = ((0, -30, 150), 185)          # whole-gun ortho target and half width (model mm): y -157..97 at 1900x1300
TGT_34 = (0, -35, 140)
EYE_34 = (520, 260, 640)             # whole gun, three-quarter front right
EYE_34RL = (-520, 280, -300)         # whole gun, three-quarter rear left
SHOOTER = ((-70, 260, -330), (0, 60, 170))     # behind and above, a little left: what the shooter sees most
WORLD_SCALE = dict(px4=.7, cx4=.855, ump=.7182, mp5=.684, mk18=.92, dt11=1.6)


def sight_overlay(img, cam):
    """The game's iron-sight references and the line between them."""
    d = ImageDraw.Draw(img, 'RGBA'); col = (255, 60, 220, 255)
    a = cam.px(D.REAR_SIGHT); b = cam.px(D.FRONT_SIGHT); d.line([a, b], fill=(255, 60, 220, 160), width=1)
    for p in (a, b): d.ellipse([p[0] - 3, p[1] - 3, p[0] + 3, p[1] + 3], outline=col, width=2)
    return img


def render_view(ch, src, name, tgt, half, size, datums=True, ghost=True, sights=True):
    cam = C.Ortho(name, tgt, half, size)
    img = cam.render(ch, mode='material', colors=GREY, cull=True, supersample=2, background=BG)
    if ghost:
        e = ghost_edges(cam, src, size); a = np.asarray(img).copy(); a[e > 0] = (0, 230, 255); img = Image.fromarray(a)
    if datums: C.overlay_datums(img, cam, D.datum_list(), grid=50 if half > 150 else 10)
    elif sights: sight_overlay(img, cam)
    return img, cam


def greybox(out):
    os.makedirs(out, exist_ok=True); t0 = time.time()
    ch = M.build(); src = C.source_charts('px4')
    print('charts %d, triangles %d, build %.1fs' % (len(ch), sum(len(c.T) for c in ch), time.time() - t0))
    for name in ('right', 'left', 'top', 'bottom'):
        img, _ = render_view(ch, src, name, FULL[0], FULL[1], (1900, 1300) if name in ('right', 'left') else (1900, 700))
        C.caption(img, 'PX4 WITCHMOTH greybox, %s (cyan: the game\'s source art outline; marks: gameplay datums)' % name)
        img.save(os.path.join(out, 'gb-%s.png' % name))
    for name in ('right', 'left'):
        img, _ = render_view(ch, src, name, FULL[0], FULL[1], (1900, 1300), datums=False, ghost=False)
        C.caption(img, 'PX4 WITCHMOTH greybox, %s, clean (magenta: the game\'s sight line)' % name); img.save(os.path.join(out, 'gb-%s-clean.png' % name))
    for name in ('front', 'rear'):
        img, _ = render_view(ch, src, name, (0, -40, 0), 130, (900, 1200))
        C.caption(img, 'greybox, %s' % name); img.save(os.path.join(out, 'gb-%s.png' % name))
        img, _ = render_view(ch, src, name, (0, -40, 0), 130, (900, 1200), datums=False, ghost=False, sights=False)
        C.caption(img, 'greybox, %s, clean' % name); img.save(os.path.join(out, 'gb-%s-clean.png' % name))
    for name, tgt, half, tag in (('right', (0, 40, 80), 70, 'rear-r'), ('left', (0, 40, 80), 70, 'rear-l'), ('right', (0, 30, 230), 75, 'front-r'),
                                 ('right', (0, -40, 180), 70, 'guard-r'), ('right', (0, -90, 70), 80, 'grip-r')):
        img, _ = render_view(ch, src, name, tgt, half, (1600, 1100), datums=False, ghost=False, sights=False)
        C.caption(img, 'greybox close-up, %s' % tag); img.save(os.path.join(out, 'gb-zoom-%s.png' % tag))
    for tag, eye, tgt in (('34-fr', EYE_34, TGT_34), ('34-rl', EYE_34RL, TGT_34), ('34-fr-near', (300, 180, 380), (0, 20, 150)),
                          ('34-rl-near', (-300, 200, -120), (0, 20, 80)), ('34-below', (380, -420, 300), (0, -70, 100))):
        q = C.persp(ch, eye, tgt, size=(1800, 1200), fov=34, mode='material', colors=GREY, background=BG)
        C.caption(q, 'greybox, three-quarter %s' % tag); q.save(os.path.join(out, 'gb-%s.png' % tag))
    q = C.persp(ch, SHOOTER[0], SHOOTER[1], size=(1800, 1200), fov=40, mode='material', colors=GREY, background=BG)
    C.caption(q, 'greybox, shooter\'s eye (behind and above)'); q.save(os.path.join(out, 'gb-shooter.png'))
    q = C.persp(ch, (0, D.REAR_SIGHT[1], -380), (0, D.FRONT_SIGHT[1], 245), size=(1400, 1000), fov=22, mode='material', colors=GREY, background=BG)
    C.caption(q, 'greybox, sight picture (eye on the game\'s sight line, 380 mm behind)'); q.save(os.path.join(out, 'gb-sightpicture.png'))
    states = []
    for tag, chs in (('slide back 35 mm (per-shot kick)', C.moved(ch, {M.SLIDE}, dz=-D.SLIDE_KICK)), ('slide back 75 mm (rack completes)', C.moved(ch, {M.SLIDE}, dz=-D.BOLT_CYCLE)),
                     ('slide back 90 mm (full)', C.moved(ch, {M.SLIDE}, dz=-D.BOLT_TRAVEL_MAX)), ('magazine out', [c for c in ch if c.part != M.MAG])):
        for name in ('right', 'left'):
            img, _ = render_view(chs, src, name, (0, -40, 120), 200, (1100, 900), datums=False, ghost=False, sights=False)
            C.caption(img, '%s, %s' % (tag, name)); states.append(img)
    C.grid_sheet(states, 2, title='PX4 WITCHMOTH greybox reload states').save(os.path.join(out, 'gb-reload-states.png'))
    print('wrote', out, '%.1fs' % (time.time() - t0))


def gbcompare(out):
    """The current grey box beside SQUALL's model and the source at one scale."""
    os.makedirs(out, exist_ok=True); ch = M.build()
    sq, ssh = C.installed_skin('px4', 'squall'); src = C.source_charts('px4')
    tiles = []
    for label, cs, kw in (('WITCHMOTH grey box', ch, dict(mode='material', colors=GREY)), ('SQUALL (current skin)', sq, dict(mode='pbr', shader=ssh)),
                          ('game source art', src, dict(mode='material', colors=dict(src=(.55, .55, .58), src_mag=(.75, .55, .35))))):
        cam = C.Ortho('right', FULL[0], FULL[1], (1300, 1000)); img = cam.render(cs, cull=False, supersample=2, background=BG, **kw)
        sight_overlay(img, cam); C.caption(img, label + ', right side, same scale'); tiles.append(img)
    C.grid_sheet(tiles, 3, title='PX4 shape: new grey box vs the current model and the source').save(os.path.join(out, 'gb-compare.png'))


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


def _plane_cut(ch, axis, v, parts=None):
    """Points where every triangle edge crosses the plane P[axis] = v (model mm)."""
    cut = [np.zeros((0, 3))]
    for c in ch:
        if parts is not None and c.part not in parts: continue
        P = np.asarray(c.P, float) * 1000
        for e in range(3):
            a, b = P[c.T[:, e]], P[c.T[:, (e + 1) % 3]]; m = (a[:, axis] < v) != (b[:, axis] < v)
            t = (v - a[m, axis]) / (b[m, axis] - a[m, axis]); cut.append(a[m] + (b[m] - a[m]) * t[:, None])
    return np.vstack(cut)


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


def check(ch, log=print):
    """Datum arithmetic on a chart list (built or installed)."""
    def pts(pred): return np.vstack([c.P for c in ch if pred(c)]) * 1000
    sl = pts(lambda c: c.part == M.SLIDE); slo, shi = sl.min(0), sl.max(0)
    log('slide bbox %s .. %s' % (slo.round(1), shi.round(1)))
    q = _plane_cut(ch, 2, D.CHARGING[2], {M.SLIDE}); q = q[np.abs(q[:, 0]) < 20.0]
    log('charging (slide grab) %s: slide section at its z spans y %.1f..%.1f; reach ok at rest %s; grab point at full travel z %.1f inside slide z %.1f..%.1f: %s'
        % (np.round(D.CHARGING, 1), q[:, 1].min(), q[:, 1].max(), D.reach_ok(D.CHARGING, D.CHARGING, .18), D.CHARGING[2] - D.BOLT_TRAVEL_MAX,
           slo[2] - D.BOLT_TRAVEL_MAX, shi[2] - D.BOLT_TRAVEL_MAX, bool(slo[2] - D.BOLT_TRAVEL_MAX < D.CHARGING[2] - D.BOLT_TRAVEL_MAX < shi[2] - D.BOLT_TRAVEL_MAX)))
    mag = [c for c in ch if c.part == M.MAG]; magP = pts(lambda c: c.part == M.MAG)
    lo, hi = magP.min(0), magP.max(0)
    log('mag bbox %s .. %s, bounds centre %s, home %s' % (lo.round(2), hi.round(2), ((lo + hi) / 2).round(3), np.round(D.MAG_HOME, 3)))
    if not isinstance(mag[0], C.RawChart):
        anc = np.array(M.slot_anchors(ch)[('px4', 1)]); allp = np.vstack([magP, anc])
        log('mag anchor %s -> bounds centre with anchor %s' % (anc.round(3).tolist(), ((allp.min(0) + allp.max(0)) / 2).round(3)))
    fa = feed_axis(mag)
    log('feed axis (R24MagazineClearance.DownwardAxis replayed): %s; design %s; source (0, -.9655, -.2605)' % (np.round(fa, 4), np.round(M._u((0, -1, -M.MAG_T)), 4)))
    body = pts(lambda c: c.part == M.BODY)
    log('lowest body point y %.1f (source -146.7)' % body[:, 1].min())
    q = _plane_cut(ch, 1, D.GLOVE[1], {M.BODY}); q = q[(np.abs(q[:, 0]) < 1.5) & (q[:, 2] < 80)]
    log('backstrap at the glove contact height y %.1f: z %.1f (glove contact z %.1f; source backstrap z 32.7)' % (D.GLOVE[1], q[:, 2].min(), D.GLOVE[2]))
    # sights: notch floor and post top on the game's line; nothing else of the gun above the line between them
    cut = np.vstack([_plane_cut(ch, 0, dx, {M.SLIDE, M.BODY}) for dx in (-.01, .01)])
    for nm, (z0, z1), ref in (('rear notch floor', M.REAR_SIGHT_Z, D.REAR_SIGHT), ('front post top', M.FRONT_SIGHT_Z, D.FRONT_SIGHT)):
        s = cut[(cut[:, 2] > z0 + 2) & (cut[:, 2] < z1 - 2)]
        log('%s: y %.2f on the centre plane (game line there y %.2f)' % (nm, s[:, 1].max(), float(D.sight_y((z0 + z1) / 2))))
    rest = cut[(cut[:, 2] > D.REAR_SIGHT[2]) & (cut[:, 2] < D.FRONT_SIGHT[2] + 20)]
    rest = rest[~(((rest[:, 2] > M.REAR_SIGHT_Z[0] - 1) & (rest[:, 2] < M.REAR_SIGHT_Z[1] + 1)) | ((rest[:, 2] > M.FRONT_SIGHT_Z[0] - 4) & (rest[:, 2] < M.FRONT_SIGHT_Z[1] + 4)))]
    gap = D.sight_y(rest[:, 2]) - rest[:, 1]; i = np.argmin(gap)
    log('sight line clearance on the centre plane (outside the sights): %.1f mm at z %.1f' % (gap[i], rest[i, 2]))
    ham = [c for c in ch if getattr(c, 'name', '').startswith('hammer')]
    if ham:
        H = np.vstack([c.P for c in ham]) * 1000
        for s in (D.SLIDE_KICK, D.BOLT_TRAVEL_MAX):
            log('hammer bbox z %.1f..%.1f y %.1f..%.1f vs slide back %d mm: z %.1f..%.1f y %.1f..%.1f (hammer inside the slide\'s span: %s)'
                % (H[:, 2].min(), H[:, 2].max(), H[:, 1].min(), H[:, 1].max(), s, slo[2] - s, shi[2] - s, slo[1], shi[1], bool(H[:, 2].min() > slo[2] - s)))
    trig = [c for c in ch if getattr(c, 'name', '').startswith('trigger')]
    if trig:
        T = np.vstack([c.P for c in trig]) * 1000; log('trigger z %.1f..%.1f y %.1f..%.1f (source ~165..195, -5..-50)' % (T[:, 2].min(), T[:, 2].max(), T[:, 1].min(), T[:, 1].max()))
    log('insert seat test at the magazine home: %s; at Insert: %s' % (D.mag_in_seat(D.MAG_HOME), D.mag_in_seat(D.INSERT)))


def do_bake(size=1024, ss=1, log=print):
    from . import px4_paint as PT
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
CLOSEUPS = [('moth-r', (260, 120, 260), (14, 48, 160), 34), ('moth-l', (-260, 120, 260), (-14, 48, 160), 34), ('moth-top', (90, 330, 120), (0, 60, 165), 34),
            ('rear-r', (200, 120, 0), (10, 45, 60), 30), ('port', (210, 110, 210), (15, 52, 138), 24), ('front', (170, 110, 400), (0, 40, 260), 28),
            ('grip', (240, -60, 160), (0, -80, 80), 34), ('mag', (200, -200, 170), (0, -150, 70), 28), ('sights', (-60, 200, -140), (0, 80, 140), 30)]


def pbr_views(ch, d, out, tag):
    os.makedirs(out, exist_ok=True); sh = C.pbr_shader(os.path.join(d, 'albedo.png'), os.path.join(d, 'surface.png'))
    kw = dict(mode='pbr', shader=sh, background=PBR_BG, supersample=2)
    for name, tgt, half, size in (('right', FULL[0], FULL[1], (2000, 1370)), ('left', FULL[0], FULL[1], (2000, 1370)), ('top', (0, 0, 150), 165, (2000, 700))):
        cam = C.Ortho(name, tgt, half, size); img = cam.render(ch, **kw); img.save(os.path.join(out, '%s-%s.png' % (tag, name)))
    C.persp(ch, EYE_34, TGT_34, size=(2000, 1300), fov=34, **kw).save(os.path.join(out, '%s-34.png' % tag))
    C.persp(ch, EYE_34RL, TGT_34, size=(2000, 1300), fov=34, **kw).save(os.path.join(out, '%s-34rl.png' % tag))
    C.persp(ch, SHOOTER[0], SHOOTER[1], size=(2000, 1300), fov=40, **kw).save(os.path.join(out, '%s-shooter.png' % tag))
    for key, eye, tgt, fov in CLOSEUPS:
        C.persp(ch, eye, tgt, size=(1800, 1240), fov=fov, **kw).save(os.path.join(out, '%s-z-%s.png' % (tag, key)))


def _distance_sheet(ch, sh, path, title):
    """The gun as the player and other players see it in the headset: side views and a three-quarter view rendered
    large, then resampled to the pixels the gun covers on a Quest 3 (about 25 px per degree) at 1.5, 3 and 6 m (the
    gun is ~0.2 m long in the world: ~190, ~94 and ~47 px), each shown again blown up with nearest-neighbour."""
    kw = dict(mode='pbr', shader=sh, background=PBR_BG, supersample=2)
    W, H = 2000, 1370; gun_px = (290 - 8) / (2 * FULL[1]) * W
    tiles = []
    views = [('right', C.Ortho('right', FULL[0], FULL[1], (W, H)).render(ch, **kw)), ('left', C.Ortho('left', FULL[0], FULL[1], (W, H)).render(ch, **kw)),
             ('three-quarter', C.persp(ch, EYE_34, TGT_34, size=(W, H), fov=24, **kw))]
    for name, big in views:
        for metres in (1.5, 3, 6):
            px = 2 * np.degrees(np.arctan(.197 / 2 / metres)) * 25.0; k = px / gun_px
            small = big.resize((max(1, round(W * k)), max(1, round(H * k))), Image.LANCZOS)
            up = max(1, int(560 / small.width)); img = small.resize((small.width * up, small.height * up), Image.NEAREST)
            canvas = Image.new('RGB', (600, 440), tuple(int(c * 255) for c in PBR_BG)); canvas.paste(img, ((600 - img.width) // 2, (440 - img.height) // 2))
            C.caption(canvas, '%s at %.1f m (gun %d px, shown %dx)' % (name, metres, round(px), up), 15); tiles.append(canvas)
    C.grid_sheet(tiles, 3, title=title).save(path)


def distance(d, out, tag='look'):
    from . import px4_paint as PT
    ch = M.build(); C.atlas.pack(ch, int(os.path.basename(d).split('-')[1]))
    for c in ch: c.metallic = PT.metallic(c)
    sh = C.pbr_shader(os.path.join(d, 'albedo.png'), os.path.join(d, 'surface.png'))
    _distance_sheet(ch, sh, os.path.join(out, '%s-distance.png' % tag), 'PX4 WITCHMOTH at game distance (Quest 3 pixels)')


def final(log=print):
    """2048 px, 2x supersampled bake, then install into SPEED WeaponSkins (first in the px4 skins list)."""
    import shutil
    ch, d = do_bake(2048, 2, log)
    bdir = os.path.join(EVID, 'backup'); os.makedirs(bdir, exist_ok=True)
    stamp = time.strftime('%Y%m%d_%H%M'); src = os.path.join(C.DEST, 'index.json')
    shutil.copy2(src, os.path.join(bdir, 'index.json.%s.bak' % stamp))   # not beside it: StreamingAssets ships every file
    entry, stats_ = C.install_skin('px4', M, ch, d, SKIN_ID, SKIN_LABEL, first=True, log=log)
    log('installed %s: %d triangles, %d vertices, slots %s' % (entry['file'], stats_['triangles'], stats_['vertices'], stats_['slots']))
    return ch, d


def _shot(charts, sh, cam=None, eye=None, tgt=None, size=(1600, 1000), fov=30):
    kw = dict(mode='pbr', shader=sh, background=PBR_BG, supersample=2)
    C.prime(sh, charts)
    if cam is not None: return cam.render(charts, **kw)
    return C.persp(charts, eye, tgt, size=size, fov=fov, **kw)


def evidence(log=print):
    """Renders of the INSTALLED skin (read back from WeaponSkins/), reload states, distance and comparison sheets."""
    ch, sh = C.installed_skin('px4', SKIN_ID); out = EVID; t0 = time.time()

    def save(img, name, cap):
        C.caption(img, cap); path = os.path.join(out, name); img.save(path); log(path); return img
    big = (2400, 1640)
    save(_shot(ch, sh, C.Ortho('right', FULL[0], FULL[1], big)), 'witchmoth-right.png', 'PX4 WITCHMOTH, right side (installed skin, read back from WeaponSkins)')
    save(_shot(ch, sh, C.Ortho('left', FULL[0], FULL[1], big)), 'witchmoth-left.png', 'PX4 WITCHMOTH, left side')
    save(_shot(ch, sh, C.Ortho('top', (0, 0, 150), 165, (2400, 840))), 'witchmoth-top.png', 'PX4 WITCHMOTH, top')
    save(_shot(ch, sh, eye=EYE_34, tgt=TGT_34, size=(2400, 1560), fov=34), 'witchmoth-34.png', 'PX4 WITCHMOTH, three-quarter front right')
    save(_shot(ch, sh, eye=EYE_34RL, tgt=TGT_34, size=(2400, 1560), fov=34), 'witchmoth-34-rear-left.png', 'PX4 WITCHMOTH, three-quarter rear left')
    save(_shot(ch, sh, eye=SHOOTER[0], tgt=SHOOTER[1], size=(2400, 1560), fov=40), 'witchmoth-shooter.png', 'PX4 WITCHMOTH, the shooter\'s view (behind and above)')
    save(_shot(ch, sh, eye=(0, D.REAR_SIGHT[1], -380), tgt=(0, D.FRONT_SIGHT[1], 245), size=(1800, 1240), fov=22), 'witchmoth-sightpicture.png',
         'sight picture: eye on the game\'s sight line 380 mm behind the rear sight')
    for key, eye, tgt, fov in CLOSEUPS:
        save(_shot(ch, sh, eye=eye, tgt=tgt, size=(1800, 1240), fov=fov), 'witchmoth-z-%s.png' % key, 'close-up: %s' % key)
    tiles = []
    for tag, dz, mag in (('at rest', 0, True), ('slide back 35 mm: per-shot kick', D.SLIDE_KICK, True), ('slide back 75 mm: rack completes', D.BOLT_CYCLE, True),
                         ('slide back 90 mm: full travel', D.BOLT_TRAVEL_MAX, True), ('magazine out (slot 1 hidden)', 0, False)):
        cs = C.moved(ch, {M.SLIDE}, dz=-dz); cs = [c for c in cs if mag or c.part != M.MAG]
        for view_name in ('right', 'left'):
            img = _shot(cs, sh, C.Ortho(view_name, (0, -40, 120), 200, (1100, 900))); C.caption(img, '%s, %s' % (tag, view_name)); tiles.append(img)
    loose = C.moved([c for c in ch if c.part == M.MAG], {M.MAG}, dy=-150, dz=-10)
    img = _shot([c for c in ch if c.part != M.MAG] + loose, sh, eye=(330, -430, 330), tgt=(0, -150, 70), size=(1100, 900), fov=42)
    C.caption(img, 'magazine out: the well from below, the loose magazine'); tiles.append(img)
    img = _shot(C.moved(ch, {M.SLIDE}, dz=-D.BOLT_TRAVEL_MAX), sh, eye=(240, 160, 200), tgt=(0, 35, 110), size=(1100, 900), fov=34)
    C.caption(img, 'slide back 90 mm: barrel, rod and dust cover in front of the slide'); tiles.append(img)
    C.grid_sheet(tiles, 2, title='PX4 WITCHMOTH reload states (installed skin)').save(os.path.join(out, 'witchmoth-reload-states.png'))
    log(os.path.join(out, 'witchmoth-reload-states.png'))
    _distance_sheet(ch, sh, os.path.join(out, 'witchmoth-distance.png'), 'PX4 WITCHMOTH at game distance (installed skin, Quest 3 pixels)')
    log(os.path.join(out, 'witchmoth-distance.png'))
    check(ch, log)
    compare(ch, sh, log)
    log('evidence %.0fs' % (time.time() - t0))


def compare(ch, sh, log=print):
    """WITCHMOTH next to PX4 SQUALL, CX4 HOWL and DT-11 Heirloom: same lights, background and WORLD scale."""
    rows = [('PX4 WITCHMOTH (new model and paint)', ch, sh, 'px4')]
    for gun, skin, label in (('px4', 'squall', 'PX4 SQUALL (previous default)'), ('cx4', 'howl', 'CX4 HOWL (W4)'), ('dt11', 'heirloom', 'DT-11 Heirloom (the bar)')):
        r, rs = C.installed_skin(gun, skin); rows.append((label, r, rs, gun))
    tiles = []; closes = []
    for label, cs, shd, gun in rows:
        P = np.vstack([c.P for c in cs]) * 1000; lo, hi = P.min(0), P.max(0); ctr = (lo + hi) / 2
        k = WORLD_SCALE[gun]; half_world = 140.0 if gun == 'px4' else (hi[2] - lo[2]) * k * .53
        img = _shot(cs, shd, C.Ortho('right', (0, ctr[1], ctr[2]), half_world / k, (1400, 1000)))
        C.caption(img, '%s, right side%s' % (label, ', same world scale' if gun == 'px4' else ', whole gun')); tiles.append(img)
        tgt = {'px4': (0, 30, 150), 'cx4': (0, 20, 20)}.get(gun, (0, ctr[1], lo[2] + (hi[2] - lo[2]) * .38))
        img = _shot(cs, shd, eye=(np.array(tgt) + np.array([300, 100, 220]) / k), tgt=tgt, size=(1100, 820), fov=30); C.caption(img, label + ', three-quarter close-up'); closes.append(img)
    C.grid_sheet(tiles, 2, title='Same lights (PX4 pair at the same world scale)').save(os.path.join(EVID, 'compare-side.png')); log(os.path.join(EVID, 'compare-side.png'))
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

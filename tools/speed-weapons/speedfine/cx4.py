"""CX4 HOWL driver.

    cd ~/ashfall/speed/tools/speed-weapons
    PY=/home/you/miniconda3/envs/gunskins/bin/python
    $PY -m speedfine.cx4 greybox OUT_DIR        # ortho views with datums and the source ghost, close-ups, 3/4s, reload states
    $PY -m speedfine.cx4 stats                  # chart / triangle counts, bounding boxes, datum checks
    $PY -m speedfine.cx4 look 2048 1 OUT_DIR    # look-dev bake (work/bake-2048-ss1) + views and close-ups
    $PY -m speedfine.cx4 final                  # 2048 px ss2 bake, back up index.json, install HOWL into SPEED WeaponSkins
    $PY -m speedfine.cx4 evidence               # renders of the INSTALLED skin, reload states, comparison sheets
"""
import os, sys, time
import numpy as np
from PIL import Image, ImageDraw
from . import common as C
from . import cx4_datums as D
from . import cx4_model as M
from .mk18 import ghost_edges

GREY = dict(poly=(.40, .43, .50), poly_in=(.13, .13, .14), cavity=(.04, .04, .04), rail=(.24, .24, .25), steel=(.62, .62, .64), steel_in=(.45, .45, .47),
            steel_dark=(.25, .25, .27), barrel=(.23, .23, .24), muzzle=(.28, .28, .30), grip=(.36, .39, .45), silver=(.80, .80, .82), mag=(.20, .21, .24),
            follower=(.42, .42, .42), lips=(.30, .30, .31), brass=(.80, .62, .25), carrier=(.56, .56, .58), carrier_dark=(.20, .20, .21),
            wool=(.55, .10, .10), rubber=(.08, .08, .08), alu=(.20, .21, .23), alu_in=(.10, .10, .11))
BG = (.36, .38, .42)
WORK = '/home/you/ashfall/campaign/speed/weapons/cx4/work'
EVID = '/home/you/ashfall/campaign/speed/weapons/cx4'
SKIN_ID, SKIN_LABEL = 'howl', 'HOWL'
TGT_34 = (0, -40, 60)
EYE_34 = (1250, 560, 1150)          # whole gun, three-quarter front right
EYE_34RL = (-1250, 560, -1050)      # whole gun, three-quarter rear left
WORLD_SCALE = dict(cx4=.855, ump=.7182, mp5=.684, mk18=.92, dt11=1.6)    # R23HandsWeapons.modelScales
FULL = ((0, -60, 70), 590)          # whole-gun ortho target and half width


def sight_overlay(img, cam):
    """The runtime's rings and dot (R23ReflexOptic.InitializeCx4Rings) drawn where the game puts them."""
    d = ImageDraw.Draw(img, 'RGBA'); col = (255, 60, 220, 255)
    for (x, y, z), r in ((D.RING_REAR, D.RING_REAR_R), (D.RING_MID, D.RING_MID_R)):
        n = 64; a = np.linspace(0, 2 * np.pi, n + 1); pts = [cam.px((x + r * np.cos(t), y + r * np.sin(t), z)) for t in a]
        d.line(pts, fill=col, width=2)
    x, y, z = D.DOT; h = D.DOT_HALF
    pts = [cam.px(p) for p in ((x - h, y - h, z), (x + h, y - h, z), (x + h, y + h, z), (x - h, y + h, z), (x - h, y - h, z))]
    d.line(pts, fill=(255, 120, 60, 255), width=2); cx_, cy_ = cam.px(D.DOT); d.ellipse([cx_ - 4, cy_ - 4, cx_ + 4, cy_ + 4], fill=(255, 40, 40, 255))
    return img


def render_view(ch, src, name, tgt, half, size, datums=True, ghost=True, rings=True):
    cam = C.Ortho(name, tgt, half, size)
    img = cam.render(ch, mode='material', colors=GREY, cull=True, supersample=2, background=BG)
    if ghost:
        e = ghost_edges(cam, src, size); a = np.asarray(img).copy(); a[e > 0] = (0, 230, 255); img = Image.fromarray(a)
    if datums: C.overlay_datums(img, cam, D.datum_list(), grid=50 if half > 150 else 10)
    elif rings: sight_overlay(img, cam)
    return img, cam


def greybox(out):
    os.makedirs(out, exist_ok=True); t0 = time.time()
    ch = M.build(); src = C.source_charts('cx4')
    print('charts %d, triangles %d, build %.1fs' % (len(ch), sum(len(c.T) for c in ch), time.time() - t0))
    for name in ('right', 'left', 'top', 'bottom'):
        img, _ = render_view(ch, src, name, FULL[0], FULL[1], (1900, 1000))
        C.caption(img, 'CX4 HOWL greybox, %s (cyan: the game\'s source art outline; marks: gameplay datums)' % name)
        img.save(os.path.join(out, 'gb-%s.png' % name))
    for name in ('right', 'left'):
        img, _ = render_view(ch, src, name, FULL[0], FULL[1], (1900, 1000), datums=False, ghost=False)
        C.caption(img, 'CX4 HOWL greybox, %s, clean (magenta: the runtime\'s rings and dot)' % name); img.save(os.path.join(out, 'gb-%s-clean.png' % name))
    for name in ('front', 'rear'):
        img, _ = render_view(ch, src, name, (0, -40, 0), 240, (900, 1000))
        C.caption(img, 'greybox, %s' % name); img.save(os.path.join(out, 'gb-%s.png' % name))
        img, _ = render_view(ch, src, name, (0, -40, 0), 240, (900, 1000), datums=False, ghost=False)
        C.caption(img, 'greybox, %s, clean' % name); img.save(os.path.join(out, 'gb-%s-clean.png' % name))
    for name, tgt, half, tag in (('right', (0, 30, 60), 170, 'receiver-r'), ('left', (0, 30, 60), 170, 'receiver-l'), ('right', (0, 60, 400), 120, 'front-r'),
                                 ('right', (0, 0, -300), 200, 'stock-r'), ('right', (0, -70, 10), 120, 'grip-r'), ('left', (0, 120, 10), 70, 'rearsight-l')):
        img, _ = render_view(ch, src, name, tgt, half, (1600, 1100), datums=False, ghost=False)
        C.caption(img, 'greybox close-up, %s' % tag); img.save(os.path.join(out, 'gb-zoom-%s.png' % tag))
    for tag, eye, tgt in (('34-fr', EYE_34, TGT_34), ('34-rl', EYE_34RL, TGT_34), ('34-fr-near', (520, 260, 600), (0, -30, 60)), ('34-rl-near', (-580, 260, -420), (0, -30, 20)),
                          ('34-below', (500, -520, 450), (0, -60, 40))):
        q = C.persp(ch, eye, tgt, size=(1800, 1100), fov=34, mode='material', colors=GREY, background=BG)
        C.caption(q, 'greybox, three-quarter %s' % tag); q.save(os.path.join(out, 'gb-%s.png' % tag))
    q = C.persp(ch, (-240, 330, -420), (0, 100, 120), size=(1800, 1100), fov=42, mode='material', colors=GREY, background=BG)
    C.caption(q, 'greybox, shooter\'s eye (behind and above, left)'); q.save(os.path.join(out, 'gb-shooter.png'))
    states = []
    for tag, chs in (('bolt back 75 mm (cycles)', C.moved(ch, {M.BOLT}, dz=-D.BOLT_CYCLE)), ('bolt back 90 mm (full)', C.moved(ch, {M.BOLT}, dz=-D.BOLT_TRAVEL_MAX)),
                     ('magazine out', [c for c in ch if c.part != M.MAG])):
        for name in ('right', 'left'):
            img, _ = render_view(chs, src, name, (0, -20, 40), 200, (1100, 900), datums=False, ghost=False, rings=False)
            C.caption(img, '%s, %s' % (tag, name)); states.append(img)
    C.grid_sheet(states, 2, title='CX4 HOWL greybox reload states').save(os.path.join(out, 'gb-reload-states.png'))
    print('wrote', out, '%.1fs' % (time.time() - t0))


def gbcompare(out, prev_dir=None):
    """The current grey box under the pelagic skin's model at one scale (side and three-quarter)."""
    os.makedirs(out, exist_ok=True); ch = M.build()
    pel, psh = C.installed_skin('cx4', 'pelagic')
    tiles = []
    for label, cs, kw in (('HOWL grey box', ch, dict(mode='material', colors=GREY)), ('PELAGIC (current skin)', pel, dict(mode='pbr', shader=psh))):
        cam = C.Ortho('right', FULL[0], FULL[1], (1700, 900)); img = cam.render(cs, cull=True, supersample=2, background=BG, **kw)
        sight_overlay(img, cam); C.caption(img, label + ', right side, same scale'); tiles.append(img)
    C.grid_sheet(tiles, 1, title='CX4 shape: new grey box vs the current model').save(os.path.join(out, 'gb-compare.png'))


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


def _centre_cut(ch, part):
    cut = []
    for c in ch:
        if c.part != part: continue
        P = np.asarray(c.P, float) * 1000
        for e in range(3):
            a, b = P[c.T[:, e]], P[c.T[:, (e + 1) % 3]]; m = (a[:, 0] < 0) != (b[:, 0] < 0)
            t = -a[m, 0] / (b[m, 0] - a[m, 0]); cut.append(a[m] + (b[m] - a[m]) * t[:, None])
    return np.vstack(cut)


def check(ch, log=print):
    """Datum arithmetic on a chart list (built or installed)."""
    def pts(pred): return np.vstack([c.P for c in ch if pred(c)]) * 1000
    if any(getattr(c, 'name', '').startswith('knob') for c in ch):
        knob = pts(lambda c: c.part == M.BOLT and c.name.startswith('knob') and not c.name.startswith('knob.stem'))
    else:   # installed skin (unnamed slot meshes): the knob is the bolt slot's geometry outboard of the stem's end (x < -32)
        bolt = pts(lambda c: c.part == M.BOLT); knob = bolt[bolt[:, 0] < -32.5]
        log('installed bolt slot: %d points, knob from x %.2f to %.2f' % (len(bolt), knob[:, 0].min(), knob[:, 0].max()))
    kc = (knob.min(0) + knob.max(0)) / 2
    log('knob centre %s (charging datum %s), off by %.2f mm; reach ok at rest: %s, at 90 mm: %s' % (kc.round(2), np.round(D.CHARGING, 2), np.linalg.norm(kc - D.CHARGING),
        D.reach_ok(kc, D.CHARGING, .18), D.reach_ok(kc - [0, 0, D.BOLT_TRAVEL_MAX], D.CHARGING, .18)))
    stem_z = kc[2] - D.BOLT_TRAVEL_MAX
    log('stem at full travel: z %.1f (slot z %.1f..%.1f, stem half 4.5)' % (stem_z, M.SLOT['z'][0], M.SLOT['z'][1]))
    mag = [c for c in ch if c.part == M.MAG]; magP = pts(lambda c: c.part == M.MAG)
    lo, hi = magP.min(0), magP.max(0)
    log('mag bbox %s .. %s, bounds centre %s, home %s' % (lo.round(2), hi.round(2), ((lo + hi) / 2).round(3), np.round(D.MAG_HOME, 3)))
    if not isinstance(mag[0], C.RawChart):
        anc = np.array(M.slot_anchors(ch)[('cx4', 1)]); allp = np.vstack([magP, anc])
        log('mag anchor %s -> bounds centre with anchor %s' % (anc.round(3).tolist(), ((allp.min(0) + allp.max(0)) / 2).round(3)))
    fa = feed_axis(mag)
    log('feed axis (R24MagazineClearance.DownwardAxis replayed): %s; design axis %s; source (0, -.978, -.2086)' % (np.round(fa, 4), np.round(M._u((0, -1, -M.MAG_T)), 4)))
    body = pts(lambda c: c.part == M.BODY)
    log('lowest body point y %.1f (source -190.4 incl. its vertical foregrip; source grip base ~-145)' % body[:, 1].min())
    near = body[(np.abs(body[:, 2] - D.SUPPORT[2]) < 3) & (np.abs(body[:, 0]) < 12)]
    log('lowest body point at the support z: y %.1f (support y %.1f)' % (near[:, 1].min(), D.SUPPORT[1]))
    # sight window: nothing on the centre plane may reach the sight line between the rear ring and the dot, nothing
    # inside the rings' discs, nothing in the dot quad
    allP = np.vstack([c.P for c in ch]) * 1000
    cut = np.vstack([_centre_cut(ch, p) for p in (M.BODY, M.BARREL, M.BOLT)])
    cut = cut[(cut[:, 2] > D.REAR_SIGHT[2]) & (cut[:, 2] < D.FRONT_SIGHT[2])]
    gap = D.sight_y(cut[:, 2]) - cut[:, 1]; i = np.argmin(gap)
    log('sight line clearance on the centre plane: %.1f mm at z %.1f (body y %.1f under line y %.1f)' % (gap[i], cut[i, 2], cut[i, 1], D.sight_y(cut[i, 2])))
    # rings and dot: cut every triangle with the ring's / dot's z plane (and +-2 mm) and measure the section's nearest
    # approach (a plate has vertices only at its outline, so a vertex test misses faces crossing the plane)
    for nm, (x, y, z), r in (('rear ring', D.RING_REAR, D.RING_REAR_R + .4), ('mid ring', D.RING_MID, D.RING_MID_R + .3)):
        q = np.vstack([_plane_cut(ch, 2, z + dz) for dz in (-2.0, 0.0, 2.0)]); d = np.hypot(q[:, 0] - x, q[:, 1] - y)
        log('%s: plane cut at z %.1f+-2: nearest section point %.1f mm from its centre (ring outer radius %.1f): clear %s' % (nm, z, d.min() if len(d) else 1e9, r,
            bool(len(d) == 0 or d.min() > r)))
    q = np.vstack([_plane_cut(ch, 2, D.DOT[2] + dz) for dz in (-2.0, 0.0, 2.0)])
    inq = q[(np.abs(q[:, 0]) < D.DOT_HALF) & (np.abs(q[:, 1] - D.DOT[1]) < D.DOT_HALF)]
    under = q[np.abs(q[:, 0]) < D.DOT_HALF]; top = under[:, 1].max() if len(under) else -1e9
    log('dot quad (x +-17, y %.1f..%.1f) plane cut at z %.0f+-2: %d section points inside; highest point under the quad y %.1f (clearance %.1f)'
        % (D.DOT[1] - 17, D.DOT[1] + 17, D.DOT[2], len(inq), top, D.DOT[1] - 17 - top))


def _plane_cut(ch, axis, v):
    """Points where every triangle edge crosses the plane P[axis] = v (model mm)."""
    cut = [np.zeros((0, 3))]
    for c in ch:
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


def do_bake(size=1024, ss=1, log=print):
    from . import cx4_paint as PT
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
CLOSEUPS = [('moon-r', (260, 40, -230), (20, 10, -350), 36), ('moon-l', (-260, 40, -230), (-20, 10, -350), 36),
            ('claws-r', (240, 120, 420), (22, 55, 300), 34), ('claws-l', (-240, 120, 420), (-22, 55, 300), 34),
            ('receiver-l', (-200, 140, 180), (-20, 60, 60), 32), ('port', (190, 90, 120), (15, 45, 30), 26),
            ('wool', (170, -40, -60), (0, -100, -170), 32), ('grip', (170, -60, 110), (0, -80, -10), 34),
            ('mag', (170, -200, 120), (0, -220, -30), 30), ('muzzle', (160, 150, 700), (0, 70, 520), 28), ('sights', (-120, 230, -200), (0, 130, 60), 40)]


def pbr_views(ch, d, out, tag):
    os.makedirs(out, exist_ok=True); sh = C.pbr_shader(os.path.join(d, 'albedo.png'), os.path.join(d, 'surface.png'))
    kw = dict(mode='pbr', shader=sh, background=PBR_BG, supersample=2)
    for name, tgt, half, size in (('right', FULL[0], FULL[1], (2000, 1050)), ('left', FULL[0], FULL[1], (2000, 1050)), ('top', (0, 0, 70), 590, (2000, 700)),
                                  ('right', (0, 30, 60), 170, (1600, 1100)), ('left', (0, 30, 60), 170, (1600, 1100))):
        cam = C.Ortho(name, tgt, half, size); img = cam.render(ch, **kw); img.save(os.path.join(out, '%s-%s-%d.png' % (tag, name, half)))
    C.persp(ch, EYE_34, TGT_34, size=(2000, 1200), fov=34, **kw).save(os.path.join(out, '%s-34.png' % tag))
    C.persp(ch, EYE_34RL, TGT_34, size=(2000, 1200), fov=34, **kw).save(os.path.join(out, '%s-34rl.png' % tag))
    C.persp(ch, (-240, 330, -420), (0, 100, 120), size=(2000, 1200), fov=42, **kw).save(os.path.join(out, '%s-shooter.png' % tag))
    for key, eye, tgt, fov in CLOSEUPS:
        C.persp(ch, eye, tgt, size=(1800, 1240), fov=fov, **kw).save(os.path.join(out, '%s-z-%s.png' % (tag, key)))


def distance(d, out, tag='look'):
    """The gun as another player sees it in the headset: side views and a three-quarter view rendered large, then
    resampled to the pixels the gun covers on a Quest 3 (about 25 px per degree) at 3, 6 and 10 m (a ~1 m world-length
    gun covers ~19, ~10 and ~6 degrees), each shown again blown up 3x with nearest-neighbour so the pixels can be judged."""
    from . import cx4_paint as PT
    ch = M.build(); C.atlas.pack(ch, int(os.path.basename(d).split('-')[1]))
    for c in ch: c.metallic = PT.metallic(c)
    sh = C.pbr_shader(os.path.join(d, 'albedo.png'), os.path.join(d, 'surface.png'))
    kw = dict(mode='pbr', shader=sh, background=PBR_BG, supersample=2)
    tiles = []
    for name in ('right', 'left'):
        big = C.Ortho(name, FULL[0], FULL[1], (2000, 1050)).render(ch, **kw)
        for metres, px in ((3, 475), (6, 240), (10, 145)):
            small = big.resize((px, round(px * 1050 / 2000)), Image.LANCZOS)
            img = small.resize((small.width * 3, small.height * 3), Image.NEAREST)
            canvas = Image.new('RGB', (1440, 760), tuple(int(c * 255) for c in PBR_BG)); canvas.paste(img, ((1440 - img.width) // 2, (760 - img.height) // 2))
            C.caption(canvas, '%s side at %d m (%d px wide in the headset, shown 3x)' % (name, metres, px)); tiles.append(canvas)
    C.grid_sheet(tiles, 3, title='CX4 HOWL at game distance').save(os.path.join(out, '%s-distance.png' % tag))


def final(log=print):
    """2048 px, 2x supersampled bake, then install into SPEED WeaponSkins (first in the cx4 skins list)."""
    import shutil
    ch, d = do_bake(2048, 2, log)
    bdir = os.path.join(EVID, 'backup'); os.makedirs(bdir, exist_ok=True)
    stamp = time.strftime('%Y%m%d_%H%M'); src = os.path.join(C.DEST, 'index.json')
    shutil.copy2(src, os.path.join(bdir, 'index.json.%s.bak' % stamp))   # not beside it: StreamingAssets ships every file
    entry, stats_ = C.install_skin('cx4', M, ch, d, SKIN_ID, SKIN_LABEL, first=True, log=log)
    log('installed %s: %d triangles, %d vertices, slots %s' % (entry['file'], stats_['triangles'], stats_['vertices'], stats_['slots']))
    return ch, d


def _shot(charts, sh, cam=None, eye=None, tgt=None, size=(1600, 1000), fov=30):
    kw = dict(mode='pbr', shader=sh, background=PBR_BG, supersample=2)
    C.prime(sh, charts)
    if cam is not None: return cam.render(charts, **kw)
    return C.persp(charts, eye, tgt, size=size, fov=fov, **kw)


def evidence(log=print):
    """Renders of the INSTALLED skin (read back from WeaponSkins/), reload states and the comparison sheets."""
    ch, sh = C.installed_skin('cx4', SKIN_ID); out = EVID; t0 = time.time()

    def save(img, name, cap):
        C.caption(img, cap); path = os.path.join(out, name); img.save(path); log(path); return img
    big = (2400, 1260)
    save(_shot(ch, sh, C.Ortho('right', FULL[0], FULL[1], big)), 'howl-right.png', 'CX4 HOWL, right side (installed skin, read back from WeaponSkins)')
    save(_shot(ch, sh, C.Ortho('left', FULL[0], FULL[1], big)), 'howl-left.png', 'CX4 HOWL, left side')
    save(_shot(ch, sh, C.Ortho('top', (0, 0, 70), 590, (2400, 800))), 'howl-top.png', 'CX4 HOWL, top')
    save(_shot(ch, sh, eye=EYE_34, tgt=TGT_34, size=(2400, 1400), fov=34), 'howl-34.png', 'CX4 HOWL, three-quarter front right')
    save(_shot(ch, sh, eye=EYE_34RL, tgt=TGT_34, size=(2400, 1400), fov=34), 'howl-34-rear-left.png', 'CX4 HOWL, three-quarter rear left')
    img = _shot(ch, sh, eye=(-240, 330, -420), tgt=(0, 100, 120), size=(2400, 1400), fov=42)
    cam_note = 'CX4 HOWL, the shooter\'s view (behind and above, left)'
    save(img, 'howl-shooter.png', cam_note)
    save(_shot(ch, sh, C.Ortho('right', (0, 30, 60), 170, (1800, 1240))), 'howl-receiver-right.png', 'receiver, right: port with the bolt, claw gouges, silver safety and trigger')
    save(_shot(ch, sh, C.Ortho('left', (0, 30, 60), 170, (1800, 1240))), 'howl-receiver-left.png', 'receiver, left: silver charging knob in its slot')
    for key, eye, tgt, fov in CLOSEUPS:
        save(_shot(ch, sh, eye=eye, tgt=tgt, size=(1800, 1240), fov=fov), 'howl-z-%s.png' % key, 'close-up: %s' % key)
    tiles = []
    for tag, dz, mag in (('at rest', 0, True), ('bolt back 75 mm: the action cycles', D.BOLT_CYCLE, True), ('bolt back 90 mm: full travel', D.BOLT_TRAVEL_MAX, True),
                         ('magazine out (slot 1 hidden)', 0, False)):
        cs = C.moved(ch, {'cx4#3'}, dz=-dz); cs = [c for c in cs if mag or c.part != 'cx4#1']
        for view_name in ('right', 'left'):
            img = _shot(cs, sh, C.Ortho(view_name, (0, -40, 40), 210, (1100, 860))); C.caption(img, '%s, %s' % (tag, view_name)); tiles.append(img)
    loose = C.moved([c for c in ch if c.part == 'cx4#1'], {'cx4#1'}, dy=-170, dz=-20)
    img = _shot([c for c in ch if c.part != 'cx4#1'] + loose, sh, eye=(380, -460, 260), tgt=(0, -170, -20), size=(1100, 860), fov=42)
    C.caption(img, 'magazine out: the well from below, the loose magazine'); tiles.append(img)
    img = _shot(C.moved(ch, {'cx4#3'}, dz=-D.BOLT_TRAVEL_MAX), sh, eye=(230, 120, 140), tgt=(10, 40, 30), size=(1100, 860), fov=30)
    C.caption(img, 'bolt back 90 mm: open port, chamber and top round'); tiles.append(img)
    C.grid_sheet(tiles, 2, title='CX4 HOWL reload states (installed skin)').save(os.path.join(out, 'howl-reload-states.png')); log(os.path.join(out, 'howl-reload-states.png'))
    check(ch, log)
    compare(ch, sh, log)
    log('evidence %.0fs' % (time.time() - t0))


def compare(ch, sh, log=print):
    """HOWL next to CX4 PELAGIC, MP5 BANSHEE and DT-11 Heirloom: same lights, background and WORLD scale."""
    rows = [('CX4 HOWL (new model and paint)', ch, sh, 'cx4')]
    for gun, skin, label in (('cx4', 'pelagic', 'CX4 PELAGIC (previous default)'), ('mp5', 'banshee', 'MP5 BANSHEE (W2)'), ('dt11', 'heirloom', 'DT-11 Heirloom (the bar)')):
        r, rs = C.installed_skin(gun, skin); rows.append((label, r, rs, gun))
    tiles = []; closes = []
    lengths = [np.ptp(np.vstack([c.P for c in cs])[:, 2]) * 1000 * WORLD_SCALE[gun] for _, cs, _, gun in rows]
    half_world = max(lengths) * .53
    for label, cs, shd, gun in rows:
        P = np.vstack([c.P for c in cs]) * 1000; lo, hi = P.min(0), P.max(0); ctr = (lo + hi) / 2
        k = WORLD_SCALE[gun]; img = _shot(cs, shd, C.Ortho('right', (0, ctr[1], ctr[2]), half_world / k, (2000, 700)))
        C.caption(img, '%s, right side, same world scale' % label); tiles.append(img)
        tgt = {'cx4': (0, 20, 20), 'mp5': (0, 20, 60)}.get(gun, (0, ctr[1], lo[2] + (hi[2] - lo[2]) * .38))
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

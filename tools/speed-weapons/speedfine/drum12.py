"""MOSHPIT (drum12) driver: a new gun, so it writes the base art as well as the painted skin.

    cd ~/ashfall/speed/tools/speed-weapons
    PY=/home/you/miniconda3/envs/gunskins/bin/python
    $PY -m speedfine.drum12 greybox OUT_DIR      # ortho views with datums and the M1014 stand-in ghost (glove aligned), 3/4s, reload states
    $PY -m speedfine.drum12 stats                # triangles, bounds per slot, datum, feed axis and reach checks
    $PY -m speedfine.drum12 look 2048 1 OUT_DIR  # look-dev bake (work/bake-2048-ss1) + views and close-ups
    $PY -m speedfine.drum12 baseart              # drum12.json / .meshbin / .meta into HandsWeapons (flat-colour base art)
    $PY -m speedfine.drum12 index                # add the drum12 profile row to WeaponSkins/index.json (once; backup first)
    $PY -m speedfine.drum12 final                # 2048 px ss2 bake, back up index.json, install MOSHPIT as drum12's default
    $PY -m speedfine.drum12 evidence             # renders of the INSTALLED skin, reload states, distance, compare sheets
"""
import copy, fcntl, json, os, shutil, struct, sys, time, uuid
import numpy as np
from PIL import Image
from . import common as C
from . import drum12_datums as D
from . import drum12_model as M
from .mk18 import ghost_edges
from .cx4 import _plane_cut
from .mp5 import feed_axis

PROFILE, SKIN_ID, SKIN_LABEL = 'drum12', 'moshpit', 'MOSHPIT'
CAMPAIGN = '/home/you/ashfall/campaign/speed/weapons/drum12'
WORK = CAMPAIGN + '/work'
EVID = CAMPAIGN + '/evidence'
GREY = dict(pewter=(.62, .63, .66), beltring=(.16, .10, .09), tolex=(.16, .16, .17), rec_in=(.12, .12, .13), cavity=(.03, .03, .03), ply=(.62, .50, .34), rib=(.30, .31, .33), sight=(.26, .26, .28),
            bead=(.85, .85, .80), barrel=(.22, .22, .24), galv=(.66, .67, .68), galv_in=(.30, .30, .31), muzzle=(.28, .28, .30), port=(.20, .20, .21),
            steel=(.30, .31, .33), rubber=(.10, .10, .10), cable=(.05, .05, .06), plug=(.80, .80, .78), pad=(.08, .08, .08), leather=(.36, .10, .09),
            stud=(.78, .78, .74), corner=(.72, .72, .70), cab=(.14, .14, .15), cone=(.66, .56, .40), grille=(.45, .46, .48), neck=(.35, .36, .38),
            boltsteel=(.50, .50, .52), knob=(.12, .12, .12), shell=(.62, .14, .12), src=(.55, .55, .58), src_mag=(.75, .55, .35))
BG = (.36, .38, .42)
PBR_BG = (.30, .32, .36)
FULL = ((0, -15, 27), 450)
TGT_34 = (0, -15, 20)
EYE_34 = (1150, 480, 950)
EYE_34RL = (-1150, 520, -480)
SHOOTER = ((-130, 250, -460), (0, 70, 200))
SIGHT = ((0, D.SIGHT_Y + .5, -230), (0, D.SIGHT_Y, D.FRONT_SIGHT[2]))
WORLD_SCALE = dict(drum12=1.0, m1014=1.0, pump12=1.0)
BODY, SOFT, HARD, MAG, BOLT = M.SLOTS
M1014_GLOVE = np.array([0.0, -18.9, -63.1])


def pts(ch, parts=None):
    return np.vstack([c.P for c in ch if parts is None or c.part in parts]) * 1000


# ------------------------------------------------------------------------------------------------ geometry checks
def offer_seat(ch):
    """R24MagazineClearance.Offer replayed in model mm: the offered magazine's centre below the seat."""
    seat = np.asarray(D.MAG_HOME, float); edge = -np.inf
    for slot in (BODY, SOFT, HARD):
        P = pts(ch, {slot}); lo, hi = P.min(0), P.max(0); c = (lo + hi) / 2; e = (hi - lo) / 2
        edge = max(edge, (seat[1] - c[1]) + e[1])
    m = pts(ch, {MAG}); near = -(m.max(0) - m.min(0))[1] / 2
    travel = D.INSERT[1] - D.OFFER[1]
    dist = max(120.0, max(travel, edge - near + 35.0))
    return seat - np.array([0, dist, 0]), dict(edge=edge, near=near, distance=dist)


def check(ch, log=print):
    tris = sum(len(c.T) for c in ch); log('triangles %d (cap 35,000)' % tris); assert tris <= 35000
    for s_ in M.SLOTS:
        P = pts(ch, {s_}); log('%s  %6d tris  x %6.1f..%5.1f  y %6.1f..%5.1f  z %6.1f..%5.1f' % (s_, sum(len(c.T) for c in ch if c.part == s_), *np.ravel(np.c_[P.min(0), P.max(0)])))
    m = pts(ch, {MAG}); centre = (m.min(0) + m.max(0)) / 2
    axis = feed_axis([c for c in ch if c.part == MAG])
    log('magazine bounds centre %s (seat %s) off %.3f mm; height %.1f mm; feed axis (DownwardAxis replayed) %s' % (
        centre.round(2), D.MAG_HOME, np.linalg.norm(centre - D.MAG_HOME), np.ptp(m[:, 1]), np.round(axis, 4)))
    assert np.linalg.norm(centre - D.MAG_HOME) < .05 and abs(axis[0]) < 1e-3 and abs(axis[2]) < 1e-3
    body = pts(ch, {BODY, SOFT, HARD}); cz = D.DRUM_C[2]; xw = np.abs(m[:, 0]).max() + .5
    band = body[(np.abs(body[:, 0]) < xw) & (np.abs(body[:, 2] - cz) < D.DRUM_R + .5)]
    top = D.DRUM_C[1] + np.sqrt(np.maximum(0, (D.DRUM_R + .5) ** 2 - (band[:, 2] - cz) ** 2))
    sel = band[band[:, 1] < top - .3]
    clear = (band[:, 1] - top).min() if len(band) else np.inf
    log("body points under the seated drum's upper arc (its straight-up path): %d; smallest clearance %.2f mm" % (len(sel), clear)); assert not len(sel)
    offer, info = offer_seat(ch)
    log('offered drum centre %s (body edge %.1f, drum half height %.1f, drop %.1f mm); logical offer %s' % (
        offer.round(1), info['edge'], -info['near'], info['distance'], D.OFFER))
    assert abs(offer[1] - D.OFFER[1]) < .5, ('set D.OFFER to', offer)
    for hand in (0, 1):
        approach = np.array([(2 * hand - 1) * 40.0, -12.0, -4.0])
        at_offer = np.asarray(D.OFFER) + approach; at_seat = np.asarray(D.INSERT) + approach
        ok = D.reach_ok(at_offer, D.OFFER, D.OFFER_REACH) and D.reach_ok(at_seat, D.INSERT, D.INSERT_REACH + D.SEAT_ALLOWANCE) and at_seat[1] - at_offer[1] >= D.INSERT_RISE
        racks = [D.reach_ok(np.asarray(D.CHARGING) + approach * .5 - (0, 0, t), np.asarray(D.CHARGING) - (0, 0, t), D.CHARGE_REACH) for t in (0, D.CYCLE, D.MAX_TRAVEL)]
        log('%s hand: offer grab + insert %s; rack grab at rest / 75 / 90 mm %s' % (('left', 'right')[hand], ok, racks)); assert ok and all(racks)
    knob = pts([c for c in ch if c.name.startswith('knob')]); kc = (knob.min(0) + knob.max(0)) / 2
    log('knob bounds centre %s (Charging %s) off %.2f mm' % (kc.round(2), D.CHARGING, np.linalg.norm(kc - D.CHARGING))); assert np.linalg.norm(kc - D.CHARGING) < 1.0
    stem = pts([c for c in ch if c.name.startswith('stem')]); bolt = pts([c for c in ch if c.name.startswith('bolt')])
    sz = (stem[:, 2].min(), stem[:, 2].max())
    log('stem z %.1f..%.1f at rest, %.1f..%.1f at 90 mm, slot z %s; bolt z %.1f..%.1f -> %.1f..%.1f at 90 mm (rear wall %.1f)' % (
        *sz, sz[0] - 90, sz[1] - 90, M.CSLOT['z'], bolt[:, 2].min(), bolt[:, 2].max(), bolt[:, 2].min() - 90, bolt[:, 2].max() - 90, M.REAR_WALL[1]))
    assert sz[0] - 90 > M.CSLOT['z'][0] and sz[1] < M.CSLOT['z'][1] and bolt[:, 2].min() - 90 > M.REAR_WALL[1]
    soft = [c for c in ch if c.part == SOFT]
    q = _plane_cut([c for c in soft if c.name.startswith('grip')], 1, D.GLOVE[1]); q = q[np.abs(q[:, 0]) < 1.5]
    log('backstrap at the glove height y %.1f: z %.1f (glove contact z %.1f)' % (D.GLOVE[1], q[:, 2].min(), D.GLOVE[2]))
    fore = [c for c in ch if c.name.startswith(('fore', 'rail'))]
    q = _plane_cut(fore, 2, D.SUPPORT[2]); belly = q[:, 1].min()
    log('fore-end at the support z %.0f: y %.1f..%.1f -> belly %.1f mm above the support point (y %.0f; PALLBEARER 28.5, UNDERTOW 30.4)' % (
        D.SUPPORT[2], belly, q[:, 1].max(), belly - D.SUPPORT[1], D.SUPPORT[1]))
    fz = pts(fore)[:, 2]; drum = pts(ch, {MAG})
    log('fore-end z %.1f..%.1f (support z %.0f +-45 inside: %s); drum front z %.1f -> palm room behind the fist %.1f mm' % (
        fz.min(), fz.max(), D.SUPPORT[2], fz.min() < D.SUPPORT[2] - 45 and fz.max() > D.SUPPORT[2] + 45, drum[:, 2].max(), D.SUPPORT[2] - 45 - drum[:, 2].max()))
    guard = pts([c for c in ch if c.name.startswith('guard')])
    log('guard front z %.1f; drum rear z %.1f' % (guard[:, 2].max(), drum[:, 2].min()))
    allP = pts(ch)
    front = allP[:, 2].max()
    near = allP[(allP[:, 2] > D.MUZZLE[2] + .01) & (np.hypot(allP[:, 0], allP[:, 1] - D.BORE_Y) < 12)]
    bore = pts([c for c in ch if c.name.startswith('bore')]); br = np.hypot(bore[:, 0], bore[:, 1] - D.BORE_Y)
    log('muzzle face z %.2f (datum %.1f), bore r %.1f centred on y %.1f; points ahead of the muzzle near the bore: %d; overall x %.1f..%.1f y %.1f..%.1f z %.1f..%.1f (length %.0f mm)' % (
        front, D.MUZZLE[2], br.max(), (bore[:, 1].min() + bore[:, 1].max()) / 2, len(near), *np.ravel(np.c_[allP.min(0), allP.max(0)]), np.ptp(allP[:, 2])))
    assert abs(front - D.MUZZLE[2]) < .05 and not len(near)
    ring = pts([c for c in ch if c.name.startswith('ring.in')]); bead = pts([c for c in ch if c.name.startswith('bead') and not c.name.startswith('bead.post')])
    log('sight line y %.1f: ghost-ring aperture centre y %.2f (r %.1f), bead centre y %.2f' % (D.SIGHT_Y, (ring[:, 1].min() + ring[:, 1].max()) / 2,
        (ring[:, 1].max() - ring[:, 1].min()) / 2, (bead[:, 1].min() + bead[:, 1].max()) / 2))
    blk = allP[(allP[:, 2] > D.REAR_SIGHT[2] + 8) & (allP[:, 2] < D.FRONT_SIGHT[2] - 6) & (np.abs(allP[:, 0]) < 3) & (allP[:, 1] > D.SIGHT_Y - 2.5)]
    log('points within 2.5 mm of the sight line between the sights: %d' % len(blk)); assert not len(blk)


# ------------------------------------------------------------------------------------------------ renders
def stand_in():
    """The M1014 source art (scale 1), translated so its glove contact lands on drum12's (where the hand is)."""
    out = []; shift = (np.asarray(D.GLOVE) - M1014_GLOVE) * .001
    for c in C.source_charts('m1014'):
        d = copy.copy(c); d.P = c.P + shift; out.append(d)
    return out


def render_view(ch, src, name, tgt, half, size, datums=True, ghost=True):
    cam = C.Ortho(name, tgt, half, size)
    img = cam.render(ch, mode='material', colors=GREY, cull=True, supersample=2, background=BG)
    if ghost:
        e = ghost_edges(cam, src, size); a = np.asarray(img).copy(); a[e > 0] = (0, 230, 255); img = Image.fromarray(a)
    if datums: C.overlay_datums(img, cam, D.datum_list(), grid=50 if half > 150 else 10)
    return img, cam


def offered(ch):
    seat_offer, _ = offer_seat(ch)
    body = [c for c in ch if c.part != MAG]
    return body + C.moved([c for c in ch if c.part == MAG], {MAG}, dy=seat_offer[1] - D.MAG_HOME[1]), body


def greybox(out):
    os.makedirs(out, exist_ok=True); t0 = time.time()
    ch = M.build(); src = stand_in()
    print('charts %d, triangles %d' % (len(ch), sum(len(c.T) for c in ch)))
    for name in ('right', 'left', 'top', 'bottom'):
        img, _ = render_view(ch, src, name, FULL[0], FULL[1], (2200, 1300) if name in ('right', 'left') else (2200, 700))
        C.caption(img, 'MOSHPIT greybox, %s (cyan: the M1014 stand-in outline, glove aligned; marks: gameplay datums)' % name); img.save(os.path.join(out, 'gb-%s.png' % name))
    for name in ('front', 'rear'):
        img, _ = render_view(ch, src, name, (0, -15, 0), 180, (900, 1100)); C.caption(img, 'greybox, %s' % name); img.save(os.path.join(out, 'gb-%s.png' % name))
    for name, tgt, half, tag in (('right', (0, 45, 80), 170, 'rec-r'), ('left', (0, 45, 80), 170, 'rec-l'), ('right', (0, 20, -225), 165, 'stock-r'),
                                 ('right', (0, -60, 0), 90, 'grip-r'), ('right', (0, -80, 162), 90, 'drum-r'), ('right', (0, 30, 340), 110, 'front-r')):
        img, _ = render_view(ch, src, name, tgt, half, (1600, 1100), datums=False, ghost=False)
        C.caption(img, 'greybox close-up, %s' % tag); img.save(os.path.join(out, 'gb-zoom-%s.png' % tag))
    for tag, eye, tgt in (('34-fr', EYE_34, TGT_34), ('34-rl', EYE_34RL, TGT_34), ('34-drum', (480, -240, 520), (0, -80, 162)), ('34-front', (340, 160, 760), (0, 40, 340)),
                          ('34-below', (420, -560, 300), (0, -50, 100))):
        q = C.persp(ch, eye, tgt, size=(1800, 1200), fov=34, mode='material', colors=GREY, background=BG)
        C.caption(q, 'greybox, three-quarter %s' % tag); q.save(os.path.join(out, 'gb-%s.png' % tag))
    q = C.persp(ch, SHOOTER[0], SHOOTER[1], size=(1800, 1200), fov=50, mode='material', colors=GREY, background=BG)
    C.caption(q, 'greybox, shooter\'s eye'); q.save(os.path.join(out, 'gb-shooter.png'))
    states = []
    off, body = offered(ch)
    for tag, chs in (('bolt back 75 mm (cycles)', C.moved(ch, {BOLT}, dz=-D.CYCLE)), ('bolt back 90 mm (full)', C.moved(ch, {BOLT}, dz=-D.MAX_TRAVEL)),
                     ('drum out', body), ('drum offered (game position)', off)):
        for name in ('right', 'left'):
            img, _ = render_view(chs, src, name, (0, -90, 0), 480, (1300, 900), datums=False, ghost=False)
            C.caption(img, '%s, %s' % (tag, name)); states.append(img)
    C.grid_sheet(states, 2, title='MOSHPIT greybox reload states').save(os.path.join(out, 'gb-reload-states.png'))
    check(ch)
    print('wrote', out, '%.1fs' % (time.time() - t0))


def stats():
    ch = M.build(); groups = {}
    for c in ch: k = c.name.split('.')[0].split('~')[0]; groups[k] = groups.get(k, 0) + len(c.T)
    print('triangles by prefix:', sorted(groups.items(), key=lambda kv: -kv[1])[:20])
    check(ch)


def do_bake(size=1024, ss=1, log=print):
    from . import drum12_paint as PT
    ch = M.build(); t0 = time.time()
    scale, used = C.atlas.pack(ch, size)
    d = os.path.join(WORK, 'bake-%d-ss%d' % (size, ss)); os.makedirs(d, exist_ok=True)
    res = C.bake.bake(ch, PT.paint, size=size, ss=ss, cache_dir=os.path.join(WORK, 'cache'), ao_groups=PT.AO_GROUPS, log=log)
    C.bake.save(res, os.path.join(d, 'albedo.png'), os.path.join(d, 'surface.png'))
    for c in ch: c.metallic = PT.metallic(c)
    log('baked %d px ss%d: %.2f px/mm (world %.2f), atlas fill %.2f, coverage %.2f, %.0fs -> %s' % (size, ss, scale / 1000, scale / 1000 / D.SCALE, used,
        res['coverage'], time.time() - t0, d))
    return ch, d


CLOSEUPS = [('rec-r', (360, 140, 220), (25, 48, 70), 32), ('rec-l', (-360, 140, 220), (-25, 48, 70), 32),
            ('drum-r', (360, -40, 360), (36, -80, 162), 34), ('drum-l', (-360, -40, 360), (-36, -80, 162), 34),
            ('shroud', (260, 150, 480), (20, 50, 320), 30), ('fore', (260, -90, 420), (20, 10, 310), 30), ('muzzle', (200, 120, 560), (0, 50, 415), 26),
            ('grip', (240, -90, 120), (0, -60, -10), 32), ('knob', (-240, 140, 300), (-40, 70, 196), 24), ('stock-r', (360, 80, -120), (19, 30, -230), 40),
            ('stock-l', (-360, 80, -120), (-19, 30, -230), 40), ('port', (260, 160, 320), (20, 60, 156), 26), ('top', (-110, 340, -170), (0, 90, 80), 40)]


def pbr_views(ch, d, out, tag):
    os.makedirs(out, exist_ok=True); sh = C.pbr_shader(os.path.join(d, 'albedo.png'), os.path.join(d, 'surface.png'))
    kw = dict(mode='pbr', shader=sh, background=PBR_BG, supersample=2)
    for name, tgt, half, size in (('right', FULL[0], FULL[1], (2400, 1400)), ('left', FULL[0], FULL[1], (2400, 1400)), ('top', FULL[0], FULL[1], (2400, 700)),
                                  ('right', (0, 47, 80), 160, (1600, 1000)), ('left', (0, 47, 80), 160, (1600, 1000)), ('right', (0, -80, 162), 82, (1400, 1300))):
        C.Ortho(name, tgt, half, size).render(ch, **kw).save(os.path.join(out, '%s-%s-%d.png' % (tag, name, half)))
    C.persp(ch, EYE_34, TGT_34, size=(2200, 1500), fov=34, **kw).save(os.path.join(out, '%s-34.png' % tag))
    C.persp(ch, SHOOTER[0], SHOOTER[1], size=(2000, 1300), fov=50, **kw).save(os.path.join(out, '%s-shooter.png' % tag))
    for key, eye, tgt, fov in CLOSEUPS:
        C.persp(ch, eye, tgt, size=(1800, 1240), fov=fov, **kw).save(os.path.join(out, '%s-z-%s.png' % (tag, key)))
    _distance_sheet(ch, sh, os.path.join(out, '%s-distance.png' % tag), 'MOSHPIT at game distance (look bake)')


GUN_LEN = 810.0


def _distance_sheet(ch, sh, path, title):
    """Side and three-quarter views resampled to the pixels a Quest 3 gives the .87 m gun (about 25 px/degree) at 1.5, 3, 6 and 10 m."""
    kw = dict(mode='pbr', shader=sh, background=PBR_BG, supersample=2)
    W, H = 2400, 1400; gun_px = GUN_LEN / (2 * FULL[1]) * W
    tiles = []
    views = [('right', C.Ortho('right', FULL[0], FULL[1], (W, H)).render(ch, **kw)), ('left', C.Ortho('left', FULL[0], FULL[1], (W, H)).render(ch, **kw)),
             ('three-quarter', C.persp(ch, EYE_34, TGT_34, size=(W, H), fov=34, **kw))]
    for name, big in views:
        for metres in (1.5, 3, 6, 10):
            px = 2 * np.degrees(np.arctan(GUN_LEN / 1000 / 2 / metres)) * 25.0; k = px / gun_px
            small = big.resize((max(1, round(W * k)), max(1, round(H * k))), Image.LANCZOS)
            up = max(1, int(600 / small.width)); img = small.resize((small.width * up, small.height * up), Image.NEAREST)
            canvas = Image.new('RGB', (700, 440), tuple(int(c * 255) for c in PBR_BG)); canvas.paste(img, ((700 - img.width) // 2, (440 - img.height) // 2))
            C.caption(canvas, '%s at %g m (gun %d px, shown %dx)' % (name, metres, round(px), up), 15); tiles.append(canvas)
    C.grid_sheet(tiles, 4, title=title).save(path)


# ------------------------------------------------------------------------------------------------ base art (HandsWeapons)
BASE_PARTS = ['Body', 'Body', 'Body', 'Magazine', 'Bolt']
BASE_MATS = [  # black tolex/steel, rubber/leather, nickel hardware (flat colours; the painted skin is the default look)
    dict(color=[.06, .06, .065, 1], metallic=0, roughness=.7), dict(color=[.12, .04, .035, 1], metallic=0, roughness=.55),
    dict(color=[.62, .62, .60, 1], metallic=.85, roughness=.4)]
BASE_MAT_OF_PART = [0, 1, 2, 2, 0]
META_TEXT = 'fileFormatVersion: 2\r\nguid: %s\r\n'


def base_meshes(ch):
    out = {}
    for i, s in enumerate(M.SLOTS):
        P, N, T, n = [], [], [], 0
        for c in ch:
            if c.part != s or not len(c.T): continue
            P.append(c.P); N.append(c.N); T.append(c.T + n); n += len(c.P)
        out[i] = (np.vstack(P), np.vstack(N), np.vstack(T))
    return out


def baseart(log=print):
    ch = M.build(); meshes = base_meshes(ch)
    blob = bytearray(struct.pack('<iI', 0x5232334d, len(M.SLOTS)))
    for i in range(len(M.SLOTS)):
        P, N, T = meshes[i]
        v = np.zeros((len(P), 8), '<f4'); v[:, :3] = P; v[:, 3:6] = N
        idx = T.astype('<i4').ravel()
        blob += struct.pack('<iii', len(v), len(idx), BASE_MAT_OF_PART[i]) + v.tobytes() + idx.tobytes()
    mats = [dict(m, doubleSided=False, alphaMode='OPAQUE', baseColor='', normal='', metallicMap='', occlusion='') for m in BASE_MATS]
    manifest = json.dumps(dict(materials=mats, parts=BASE_PARTS))
    for name, data in (('drum12.meshbin', bytes(blob)), ('drum12.json', manifest.encode())):
        path = os.path.join(C.HW, name); tmp = path + '.tmp'; open(tmp, 'wb').write(data); os.replace(tmp, path)
        meta = path + '.meta'
        if not os.path.exists(meta): open(meta, 'w', newline='').write(META_TEXT % uuid.uuid5(uuid.NAMESPACE_URL, 'ashfall-speed/handsweapons/' + name).hex)
        log('%s %d bytes' % (path, len(data)))
    back = C.read_meshbin('drum12')
    for (name, P, T), i in zip(back, range(len(M.SLOTS))):
        wp, _, wt = meshes[i]
        assert np.allclose(P * .001, wp, atol=1e-6) and np.array_equal(T, wt), name
    m = back[3][1]
    log('read back %d parts %s, %d triangles; magazine bounds centre %s mm' % (len(back), [b[0] for b in back], sum(len(b[2]) for b in back),
        ((m.min(0) + m.max(0)) / 2).round(3)))


# ------------------------------------------------------------------------------------------------ index row and install
def index_row():
    parts = [dict(index=i, part=p, offset=[0.0, 0.0, 0.0]) for i, p in enumerate(BASE_PARTS)]
    return dict(id=PROFILE, pack='ShotgunDrum12', packColor=[0.25098039215686274, 0.20784313725490197, 0.2], arts=[dict(name='drum12', parts=parts)], turns=[], skins=[])


def add_index_row(log=print):
    """Appends the drum12 profile (no skins yet) after the last profile, byte-exact for every other row, under the lock."""
    path = os.path.join(C.DEST, 'index.json')
    with open(C.INDEX_LOCK, 'w') as lk:
        fcntl.flock(lk, fcntl.LOCK_EX)
        text = open(path).read(); index = json.loads(text)
        if any(p['id'] == PROFILE for p in index['profiles']): log('drum12 row already present'); return
        bdir = os.path.join(CAMPAIGN, 'backup'); os.makedirs(bdir, exist_ok=True)
        shutil.copy2(path, os.path.join(bdir, 'index.json.%s.bak' % time.strftime('%Y%m%d_%H%M')))
        end = text.rindex(']'); close = text.rindex('}', 0, end)
        indent = '  '
        row = json.dumps(index_row(), indent=1).replace('\n', '\n' + indent)
        text2 = text[:close + 1] + ',\n' + indent + row + text[close + 1:]
        new = json.loads(text2)
        assert new['profiles'][:-1] == index['profiles'] and new['profiles'][-1] == index_row() and {k: v for k, v in new.items() if k != 'profiles'} == {k: v for k, v in index.items() if k != 'profiles'}
        t = path + '.tmp'; open(t, 'w', newline='\n').write(text2); os.replace(t, path)
    log('index.json: drum12 row added (%d -> %d bytes)' % (len(text), len(text2)))


def final(log=print):
    ch, d = do_bake(2048, 2, log)
    bdir = os.path.join(CAMPAIGN, 'backup'); os.makedirs(bdir, exist_ok=True)
    shutil.copy2(os.path.join(C.DEST, 'index.json'), os.path.join(bdir, 'index.json.%s.bak' % time.strftime('%Y%m%d_%H%M')))
    entry, st = C.install_skin(PROFILE, M, ch, d, SKIN_ID, SKIN_LABEL, first=True, log=log)
    log('installed %s: %d triangles, %d vertices, slots %s' % (entry['file'], st['triangles'], st['vertices'], st['slots']))
    readback(log)
    return ch, d


def readback(log=print):
    index = json.load(open(os.path.join(C.DEST, 'index.json'))); row = [p for p in index['profiles'] if p['id'] == PROFILE][0]
    entry = row['skins'][0]; assert (entry['id'], entry['label']) == (SKIN_ID, SKIN_LABEL)
    for k, suf in (('file', '.skinbin'), ('albedo', '-albedo.png'), ('surface', '-surface.png'), ('astc', '.r26t'), ('proxy', '-proxy.r26t')):
        name = entry[k]; assert name == 'drum12-moshpit' + suf, name
        meta = open(os.path.join(C.DEST, name + '.meta')).read(); assert 'guid: %s' % C._guid(name) in meta, name
    slots = C.read_skinbin(os.path.join(C.DEST, entry['file']))
    assert set(slots) == {('drum12', i) for i in range(5)}, sorted(slots)
    for k, s in sorted(slots.items()):
        assert len(s['T']) and s['T'].max() < len(s['P']) and np.isfinite(s['P']).all() and s['UV'].min() >= 0 and s['UV'].max() <= 1, k
    for field, crc in zip(('albedo', 'surface'), entry['crc']):
        p = os.path.join(C.DEST, entry[field])
        with Image.open(p) as im: assert im.size == (2048, 2048), im.size
        assert C.texpack.crc32_file(p) == crc
    for key, size in (('astc', 2048), ('proxy', 64)):
        recs = C.texpack.read(os.path.join(C.DEST, entry[key])); assert len(recs) == 2 and all(r['width'] == size for r in recs) and [r['crc'] for r in recs] == entry['crc']
    m = slots[('drum12', 3)]['P'] * 1000; mc = (m.min(0) + m.max(0)) / 2
    log('readback OK: %s, %d slots (%s triangles), 2048 px PNGs with matching CRCs, ASTC + proxy records; installed drum bounds centre %s' % (
        entry['file'], len(slots), sum(len(s['T']) for s in slots.values()), mc.round(3)))
    assert np.linalg.norm(mc - D.MAG_HOME) < .05
    return entry


def _shot(charts, sh, cam=None, eye=None, tgt=None, size=(1600, 1000), fov=30):
    kw = dict(mode='pbr', shader=sh, background=PBR_BG, supersample=2)
    C.prime(sh, charts)
    if cam is not None: return cam.render(charts, **kw)
    return C.persp(charts, eye, tgt, size=size, fov=fov, **kw)


def evidence(log=print):
    ch, sh = C.installed_skin(PROFILE, SKIN_ID); out = EVID; os.makedirs(out, exist_ok=True); t0 = time.time()

    def save(img, name, cap):
        C.caption(img, cap); path = os.path.join(out, name); img.save(path); log(path); return img
    big = (2800, 1500)
    save(_shot(ch, sh, C.Ortho('right', FULL[0], FULL[1], big)), 'moshpit-right.png', 'DRUM12 MOSHPIT, right side (installed skin, read back from WeaponSkins)')
    save(_shot(ch, sh, C.Ortho('left', FULL[0], FULL[1], big)), 'moshpit-left.png', 'MOSHPIT, left side')
    save(_shot(ch, sh, C.Ortho('top', FULL[0], FULL[1], (2800, 700))), 'moshpit-top.png', 'MOSHPIT, top')
    save(_shot(ch, sh, eye=EYE_34, tgt=TGT_34, size=(2400, 1600), fov=34), 'moshpit-34.png', 'MOSHPIT, three-quarter front right')
    save(_shot(ch, sh, eye=EYE_34RL, tgt=TGT_34, size=(2400, 1600), fov=34), 'moshpit-34-rear-left.png', 'MOSHPIT, three-quarter rear left')
    save(_shot(ch, sh, eye=SHOOTER[0], tgt=SHOOTER[1], size=(2400, 1500), fov=50), 'moshpit-shooter.png', "MOSHPIT, the shooter's view (behind and above, left)")
    save(_shot(ch, sh, eye=SIGHT[0], tgt=SIGHT[1], size=(1800, 1400), fov=22), 'moshpit-sightpicture.png', 'sight picture: ghost ring to the front bead along the vent rib')
    save(_shot(ch, sh, C.Ortho('right', (0, 47, 80), 165, (2200, 1250))), 'moshpit-receiver-right.png', 'receiver, right: tolex, the crowd-surfer print, port, corner protectors')
    save(_shot(ch, sh, C.Ortho('left', (0, 47, 80), 165, (2200, 1250))), 'moshpit-receiver-left.png', 'receiver, left: tolex, the crowd-surfer print, amp-knob charging handle')
    save(_shot(ch, sh, C.Ortho('right', (0, -80, 162), 82, (1600, 1500))), 'moshpit-drum-right.png', 'the drum, right face: the pit, dancers and boots in relief around the speaker')
    save(_shot(ch, sh, C.Ortho('left', (0, -80, 162), 82, (1600, 1500))), 'moshpit-drum-left.png', 'the drum, left face')
    save(_shot(ch, sh, C.Ortho('right', (0, 30, 335), 105, (2000, 1250))), 'moshpit-barrier-right.png', 'heat shield and fore-end: galvanised crowd-barrier steel, right')
    save(_shot(ch, sh, C.Ortho('left', (0, 30, 335), 105, (2000, 1250))), 'moshpit-barrier-left.png', 'heat shield and fore-end, left')
    save(_shot(ch, sh, C.Ortho('right', (0, 22, -225), 165, (2200, 1250))), 'moshpit-stock-right.png', 'stock, right: tapered tolex stock, cabinet-handle dish, slanted studded belt, cabinet-foot pad')
    save(_shot(ch, sh, C.Ortho('left', (0, 22, -225), 165, (2200, 1250))), 'moshpit-stock-left.png', 'stock, left: handle dish, belt, safety-pinned tear')
    for key, eye, tgt, fov in CLOSEUPS:
        save(_shot(ch, sh, eye=eye, tgt=tgt, size=(1800, 1240), fov=fov), 'moshpit-z-%s.png' % key, 'close-up: %s' % key)
    tiles = []
    off, body = offered(ch)
    for tag, cs in (('at rest (bolt forward)', ch), ('bolt back 75 mm: the action cycles', C.moved(ch, {BOLT}, dz=-D.CYCLE)),
                    ('bolt back 90 mm (full travel)', C.moved(ch, {BOLT}, dz=-D.MAX_TRAVEL)), ('drum out (ejected)', body)):
        for view_name in ('right', 'left'):
            img = _shot(cs, sh, C.Ortho(view_name, (0, -40, 0), 470, (1300, 800))); C.caption(img, '%s, %s' % (tag, view_name)); tiles.append(img)
    img = _shot(off, sh, C.Ortho('right', (0, -120, 0), 490, (1300, 800))); C.caption(img, 'drum offered where the game puts it (straight below the seat)'); tiles.append(img)
    mid = [c for c in body] + C.moved([c for c in ch if c.part == MAG], {MAG}, dy=-45.0)
    img = _shot(mid, sh, eye=(480, -240, 520), tgt=(0, -100, 162), size=(1300, 800), fov=34); C.caption(img, 'drum insert: pushed straight up, neck into the well'); tiles.append(img)
    img = _shot(C.moved(ch, {BOLT}, dz=-D.MAX_TRAVEL), sh, eye=(-320, 170, 300), tgt=(-30, 66, 140), size=(1300, 800), fov=30)
    C.caption(img, 'bolt back 90 mm: the amp knob at the rear of its slot, left'); tiles.append(img)
    loose = [c for c in ch if c.part == MAG]
    img = _shot(loose, sh, eye=(360, 40, 440), tgt=(0, -73, 162), size=(1300, 800), fov=34); C.caption(img, 'the loose drum (magazine)'); tiles.append(img)
    C.grid_sheet(tiles, 2, title='MOSHPIT bolt and drum states (installed skin)').save(os.path.join(out, 'moshpit-reload-states.png'))
    log(os.path.join(out, 'moshpit-reload-states.png'))
    _distance_sheet(ch, sh, os.path.join(out, 'moshpit-distance.png'), 'MOSHPIT at game distance (installed skin, Quest 3 pixels)')
    log(os.path.join(out, 'moshpit-distance.png'))
    check(M.build(), log)
    compare(ch, sh, log)
    log('evidence %.0fs' % (time.time() - t0))


def compare(ch, sh, log=print):
    rows = [('DRUM12 MOSHPIT (new gun)', ch, sh, 'drum12')]
    for gun, skin, label in (('m1014', 'undertow', "M1014 UNDERTOW (default skin; drum12's stand-in art)"), ('pump12', 'pallbearer', 'PUMP12 PALLBEARER (default skin, the other pellet gun)')):
        r, rs = C.installed_skin(gun, skin); rows.append((label, r, rs, gun))
    tiles = []; closes = []
    ext = []
    for _, cs, _, g in rows:
        P = np.vstack([c.P for c in cs]) * 1000 * WORLD_SCALE[g]; ext.append(np.ptp(P, 0))
    half_world = max(e[2] for e in ext) * .53; H = int(2200 * max(e[1] for e in ext) / (2 * half_world) * 1.12)
    for label, cs, shd, gun in rows:
        P = np.vstack([c.P for c in cs]) * 1000; lo, hi = P.min(0), P.max(0); ctr = (lo + hi) / 2; k = WORLD_SCALE[gun]
        img = _shot(cs, shd, C.Ortho('right', (0, ctr[1], ctr[2]), half_world / k, (2200, H))); C.caption(img, '%s, right side, same world scale' % label); tiles.append(img)
        tgt = {'drum12': (0, 10, 60), 'm1014': (0, 40, 60), 'pump12': (0, 40, 60)}[gun]
        img = _shot(cs, shd, eye=(np.array(tgt) + np.array([520, 160, 400]) / k), tgt=tgt, size=(1100, 820), fov=34); C.caption(img, label + ', three-quarter'); closes.append(img)
    C.grid_sheet(tiles, 1, title='Same lights, same world scale').save(os.path.join(EVID, 'compare-side.png')); log(os.path.join(EVID, 'compare-side.png'))
    C.grid_sheet(closes, 3, title='Three-quarter views, same lights').save(os.path.join(EVID, 'compare-closeups.png')); log(os.path.join(EVID, 'compare-closeups.png'))


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'greybox': greybox(sys.argv[2])
    elif cmd == 'stats': stats()
    elif cmd == 'baseart': baseart()
    elif cmd == 'index': add_index_row()
    elif cmd == 'final': final()
    elif cmd == 'readback': readback()
    elif cmd == 'evidence': evidence()
    elif cmd == 'look':
        size, ss = int(sys.argv[2]), int(sys.argv[3]); ch, d = do_bake(size, ss); pbr_views(ch, d, sys.argv[4], 'look')
    else: raise SystemExit(__doc__)

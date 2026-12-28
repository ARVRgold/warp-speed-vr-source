"""Build, review and install the M60 DEADFAIR skin for Warp Speed.

    cd ~/ashfall/speed/tools/speed-weapons
    $PY -m speedfine.m60 greybox OUT | stats | look SIZE SS OUT | final | evidence | verify
"""

import argparse
import copy
import fcntl
import hashlib
import json
import os
import shutil
import time
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
from PIL import Image

from . import common as C, m60_datums as D, m60_model as M
from .mk18 import ghost_edges

PROFILE, KEY, LABEL = 'm60', 'deadfair', 'DEADFAIR'
OLD = 'timberline'
CAMPAIGN = Path('/home/you/ashfall/campaign/speed/weapons/m60')
WORK, EVIDENCE = CAMPAIGN / 'work', CAMPAIGN / 'evidence'
DEST = Path(C.DEST)
SUFFIXES = dict(file='.skinbin', albedo='-albedo.png', surface='-surface.png', astc='.r26t', proxy='-proxy.r26t')
BG = (.28, .30, .34)
CENTER = (0, -20, 210)
HALF = 720
COLORS = dict(rec=(.30, .31, .33), rec_in=(.12, .12, .13), cavity=(.03, .03, .03), bolt=(.2, .2, .21), tray=(.45, .45, .46),
              panel_r=(.62, .58, .50), panel_l=(.62, .58, .50), panel_c=(.62, .58, .50), panel_b=(.62, .58, .50),
              steel=(.36, .37, .39), brass=(.63, .53, .31), enamel=(.55, .22, .20), shroud=(.40, .40, .42), grip=(.25, .18, .14),
              rubber=(.12, .12, .12), barrel=(.22, .22, .24), cover=(.33, .34, .36), knob=(.60, .50, .32), box=(.32, .34, .30),
              src=(.52, .53, .56), src_mag=(.70, .55, .30))
PARTS = (M.BODY, M.COVER, M.KNOB, M.BOX)


def save(image, out, name, label=None):
    out.mkdir(parents=True, exist_ok=True)
    if label:
        C.caption(image, label)
    path = out / (name + '.png')
    image.save(path)
    print(path)


def render(charts, shader, camera=None, pose=None, size=(1536, 1080)):
    kw = dict(background=BG, supersample=2)
    if shader is None:
        kw.update(mode='material', colors=COLORS, cull=False)
    else:
        C.prime(shader, charts)
        kw.update(mode='pbr', shader=shader)
    if camera:
        return camera.render(charts, **kw)
    eye, target, fov = pose
    return C.persp(charts, eye, target, size=size, fov=fov, **kw)


def points(charts, part=None):
    return np.vstack([c.P for c in charts if part is None or c.part == part]) * 1000


# ------------------------------------------------------------------------------------------------ source art and poses
def source(belt_only=False, belt_dx=0.0):
    """The game's own M60 art in the model frame (cover, knob, box and belt at their nodes); the belt at the default
    skin's BeltHome (the branch DEADFAIR takes), slid belt_dx mm along x."""
    out = []
    home = np.array(D.BELT_HOME) + (belt_dx, 0, 0)
    arts = (('m60-donor', lambda n: D.BOX_HOME if n.startswith('Magazine') else home),) if belt_only else (
        ('m60-main', lambda n: {'Cover': D.COVER_HOME, 'Bolt': D.HANDLE_HOME}.get(n.split('/')[0], (0, 0, 0))),
        ('m60-donor', lambda n: D.BOX_HOME if n.startswith('Magazine') else home))
    for art, offset in arts:
        for ch in C.source_charts(art):
            if belt_only and not ch.name.startswith('Belt'):
                continue
            ch.P = ch.P + np.asarray(offset(ch.name), float) * .001
            ch.material = 'src_mag' if ch.name.startswith('Belt') else 'src'
            out.append(ch)
    return out


def turned(charts, part, angle):
    """Copies with `part` turned about the cover hinge by `angle` radians (Unity Euler x), as R24M60View.Present."""
    c, s = np.cos(angle), np.sin(angle); R = np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
    h = np.asarray(D.COVER_HOME) * .001; out = []
    for ch in charts:
        if ch.part != part:
            out.append(ch); continue
        d = copy.copy(ch); d.P = (ch.P - h) @ R.T + h; d.N = ch.N @ R.T
        if getattr(ch, 'T4', None) is not None and ch.T4.ndim == 2:
            T4 = ch.T4.copy(); T4[:, :3] = ch.T4[:, :3] @ R.T; d.T4 = T4
        out.append(d)
    return out


def states(charts):
    box = {M.BOX}
    return (
        ('Ready', charts),
        ('Cover open (CoverOpen)', turned(charts, M.COVER, D.COVER_OPEN)),
        ('Box pulled down 90 mm', C.moved(turned(charts, M.COVER, D.COVER_OPEN), box, dy=-D.BOX_PULL)),
        ('Box offered 315 mm low', C.moved(turned(charts, M.COVER, D.COVER_OPEN), box, dy=-315.0)),
        ('Box seated, cover half shut', turned(charts, M.COVER, D.COVER_OPEN * .5)),
        ('Knob pulled 110 mm', C.moved(charts, {M.KNOB}, dz=-D.CHARGE_TRAVEL)),
    )


# ------------------------------------------------------------------------------------------------ views
def views(charts, shader, out, tag):
    for side in ('right', 'left', 'top', 'bottom'):
        horizontal = side in ('top', 'bottom')
        cam = C.Ortho(side, (0, 0, CENTER[2]) if horizontal else CENTER, HALF, (1900, 620) if horizontal else (1900, 900))
        save(render(charts, shader, camera=cam), out, f'{tag}-{side}')
    for name, pose in (
        ('34', ((900, 420, 1150), (0, -10, 200), 40)),
        ('34-rear-left', ((-900, 420, -800), (0, -10, 120), 40)),
        ('shooter', ((-120, 260, -820), (0, 40, 120), 40)),
    ):
        save(render(charts, shader, pose=pose), out, f'{tag}-{name}')
    for name, direction, target, half, size in (
        ('right-relief', 'right', (0, 28, -90), 215, (1700, 640)),
        ('left-relief', 'left', (0, 28, -90), 215, (1700, 640)),
        ('cover-relief', 'top', (0, 0, -80), 180, (1700, 420)),
        ('box-relief', 'left', (0, -30, 2), 110, (1100, 1000)),
        ('fore-end', 'right', (0, 30, 340), 190, (1600, 720)),
        ('grip', 'right', (0, -70, -10), 110, (1000, 1000)),
    ):
        cam = C.Ortho(direction, target, half, size)
        save(render(charts, shader, camera=cam), out, f'{tag}-{name}')


def reload_views(charts, shader, out, tag):
    tiles = []
    for title, current in states(charts):
        for side, pose in (('left', ((-760, 330, 330), (-60, 10, 0), 42)), ('right', ((760, 330, 330), (0, 10, 0), 42))):
            tiles.append(C.caption(render(current, shader, pose=pose, size=(920, 640)), f'{title} · {side}'))
    save(C.grid_sheet(tiles, 2, title=f'{LABEL} · reload states (belt is the kept source art, not drawn in PBR)'), out, f'{tag}-reload-states')


def greybox(out):
    charts = M.build()
    src = source()
    belt = source(belt_only=True)
    for side in ('right', 'left', 'top', 'bottom', 'front', 'rear'):
        end = side in ('front', 'rear')
        target = (0, 0, 0) if end else (0, -10, CENTER[2])
        cam = C.Ortho(side, target, 300 if end else HALF, (1100, 1100) if end else (2000, 900))
        img = render(charts + belt, None, camera=cam)
        pixels = np.asarray(img).copy()
        pixels[ghost_edges(cam, src, cam.size) > 0] = (0, 230, 255)
        img = Image.fromarray(pixels)
        C.overlay_datums(img, cam, D.datum_list(), grid=25 if end else 50)
        save(img, out, f'gb-datums-{side}', f'{side} · cyan source silhouette · belt at default BeltHome')
    cam = C.Ortho('right', (0, 20, -60), 260, (1800, 1000))
    img = render(charts + belt, None, camera=cam); C.overlay_datums(img, cam, D.datum_list(), grid=25)
    save(img, out, 'gb-receiver-right', 'receiver right with datums')
    views(charts + belt, None, out, 'gb')
    tiles = []
    for title, current in states(charts):
        cur = current + (source(True, -D.BELT_FEED) if 'Box' in title and 'seated' not in title else belt)
        if 'offered' in title or 'pulled down' in title:
            cur = current
        for side, pose in (('left', ((-760, 330, 330), (-60, 10, 0), 42)), ('right', ((760, 330, 330), (0, 10, 0), 42))):
            tiles.append(C.caption(render(cur, None, pose=pose, size=(920, 640)), f'{title} · {side}'))
    save(C.grid_sheet(tiles, 2, title='greybox reload states (belt: source art)'), out, 'gb-reload-states')
    old, shader = C.installed_skin(PROFILE, OLD)
    cam = C.Ortho('right', CENTER, HALF, (1300, 620))
    tiles = [C.caption(render(cs, sh, camera=cam), name) for name, cs, sh in
             ((LABEL, charts + belt, None), ('Source art', src, None), (OLD.upper(), old, shader))]
    save(C.grid_sheet(tiles, 1, title='M60 · side silhouettes at equal scale'), out, 'gb-compare')
    check(charts)


# ------------------------------------------------------------------------------------------------ checks
def _box_slab(P, lo, hi):
    return np.all((P >= lo) & (P <= hi), axis=1)


def check(charts):
    count = sum(len(c.T) for c in charts)
    assert 0 < count <= 50_000, count
    assert all(np.isfinite(c.P).all() and np.isfinite(c.N).all() for c in charts)
    print(f'{count:,} triangles')
    for slot in PARTS:
        v = points(charts, slot)
        print(f'{slot} · {sum(len(c.T) for c in charts if c.part == slot):,} triangles · {v.min(0).round(1)} to {v.max(0).round(1)}')
    body, lid, knob, box = (points(charts, p) for p in PARTS)
    # belt (source rounds at the default BeltHome): tray under it, walls open where it crosses, box top below it
    belt = np.vstack([c.P for c in source(belt_only=True)]) * 1000
    over_tray = belt[np.abs(belt[:, 0]) < M.REC_X - M.WALL]
    assert over_tray[:, 1].min() > M.TRAY_Y - .01, over_tray[:, 1].min()
    assert over_tray[:, 1].max() < M.LID_Y[0], over_tray[:, 1].max()
    zin = (belt[:, 2] > M.PORT_Z[0]) & (belt[:, 2] < M.PORT_Z[1])
    assert zin.all(), (belt[:, 2].min(), belt[:, 2].max())
    walls = belt[(np.abs(belt[:, 0]) > M.REC_X - M.WALL - .5) & (np.abs(belt[:, 0]) < M.REC_X + 1.5)]
    print(f'Belt · {len(belt)} vertices · z {belt[:, 2].min():.1f} to {belt[:, 2].max():.1f} (port {M.PORT_Z}) · over tray y '
          f'{over_tray[:, 1].min():.1f} to {over_tray[:, 1].max():.1f} (tray {M.TRAY_Y}, lid {M.LID_Y[0]}) · at the wall y {walls[:, 1].min():.1f}+')
    box_top = box[(box[:, 0] < M.BOX_X[1] + 1)][:, 1].max()
    for dx in (0.0, -D.BELT_FEED):
        b = belt + (dx, 0, 0)
        over = b[(b[:, 0] > box[:, 0].min()) & (b[:, 0] < box[:, 0].max())]
        if len(over):
            under = box[(box[:, 0] > over[:, 0].min() - 3) & (box[:, 0] < over[:, 0].max() + 3)][:, 1].max()
            assert over[:, 1].min() > under, (dx, over[:, 1].min(), under)
            print(f'Belt slid {dx:+.0f} mm · lowest belt y {over[:, 1].min():.1f} over the box (box top there {under:.1f})')
    print(f'Box top {box_top:.1f}')
    # knob: in the slot at rest and pulled, symmetric about its node (left-handed copy)
    hx, hy, hz = D.HANDLE_HOME
    for travel in (0.0, D.CHARGE_TRAVEL):
        k = knob - (0, 0, travel)
        stem = k[(k[:, 0] > M.REC_X - M.WALL - 4.5) & (k[:, 0] < M.REC_X + 7.0)]
        r = np.hypot(stem[:, 1] - hy, stem[:, 2] - (hz - travel)).max()
        assert r < M.SLOT_H / 2 - .4, r
        assert M.SLOT_Z[0] + M.SLOT_H / 2 < (hz - travel) - r and (hz - travel) + r < M.SLOT_Z[1] - M.SLOT_H / 2 + .01, travel
        assert D.reach_ok((hx, hy, hz - travel), D.HANDLE_HOME, D.RELOAD_REACH)
    assert abs((knob[:, 0].min() + knob[:, 0].max()) / 2 - hx) < .05
    print(f'Knob · stem radius in slot {r:.2f} mm (slot half {M.SLOT_H / 2}) · symmetric about x {hx:.2f}')
    # cover: the grab sits over the latch; open lid clears the box and the belt column
    g = D.grab('Ready'); near = np.linalg.norm(lid - g, axis=1).min()
    print(f'Cover grab · nearest lid point {near:.1f} mm from the game grab (reach {D.RELOAD_REACH:.0f})')
    assert near < 60
    opened = points(turned(charts, M.COVER, D.COVER_OPEN), M.COVER)
    above = opened[(opened[:, 2] > belt[:, 2].min()) & (opened[:, 2] < belt[:, 2].max())]
    print(f'Cover open · lid y {opened[:, 1].min():.1f} to {opened[:, 1].max():.1f}, z {opened[:, 2].min():.1f} to {opened[:, 2].max():.1f} · '
          f'{len(above)} lid points over the belt z span')
    assert not len(above) or above[:, 1].min() > belt[:, 1].max()
    # box near its grab points
    for stage in ('CoverOpen', 'HoldingBox'):
        g = D.grab(stage); dist = np.linalg.norm(box - g, axis=1).min()
        print(f'Box grab {stage} · nearest box point {dist:.1f} mm')
        assert dist < 70
    # grip holds the firing glove; support glove under the handguard
    gp = D.PRIMARY_GRIP; sl = body[np.abs(body[:, 1] - gp[1]) < 1.0]
    sl = sl[(sl[:, 2] > -80) & (sl[:, 2] < 40) & (np.abs(sl[:, 0]) < 20)]
    assert sl[:, 2].min() < gp[2] < sl[:, 2].max(), (sl[:, 2].min(), sl[:, 2].max())
    print(f'Grip slice at the glove · z {sl[:, 2].min():.1f} to {sl[:, 2].max():.1f} (glove z {gp[2]:.1f})')
    fg = D.FOREGRIP; bottom = float(M.hg_section(np.array(fg[2]), np.array(.5))[1])
    print(f'Handguard bottom at the support datum · y {bottom:.1f} (datum y {fg[1]:.1f}, {bottom - fg[1]:.1f} mm above)')
    for stage, left in (('NeedsFeed', False), ('NeedsFeed', True), ('Ready', False)):
        assert D.reach_ok(D.grab(stage, left), D.grab(stage, left), D.RELOAD_REACH)
    muzzle = np.asarray(D.MUZZLE)
    crown = body[np.abs(body[:, 2] - muzzle[2]) < .02]
    assert body[:, 2].max() < muzzle[2] + .02 and len(crown)
    assert np.linalg.norm((crown.max(0) + crown.min(0)) / 2 - muzzle) < .12
    print('Muzzle centre passes')


# ------------------------------------------------------------------------------------------------ bake, distance, compare
def bake_maps(size, ss):
    from . import m60_paint as paint
    ch = M.build()
    start = time.monotonic()
    density, fill = C.atlas.pack(ch, size)
    out = WORK / f'bake-{size}-ss{ss}'
    out.mkdir(parents=True, exist_ok=True)
    result = C.bake.bake(ch, paint.paint, size=size, ss=ss, cache_dir=str(WORK / 'cache'), ao_groups=paint.AO_GROUPS)
    C.bake.save(result, out / 'albedo.png', out / 'surface.png')
    print(f'{size} px · {ss}x · {density / 1000:.2f} px/model mm (= world mm) · fill {fill:.2%} · coverage {result["coverage"]:.2%} · '
          f'{time.monotonic() - start:.1f}s')
    return ch, out


def distance(charts, shader, out, tag):
    tiles = []
    width, height = 1900, 900
    span = np.ptp(points(charts)[:, 2])
    for side in ('right', 'left'):
        frame = render(charts, shader, camera=C.Ortho(side, CENTER, HALF, (width, height)))
        for meters in (1.5, 3.0, 6.0):
            px = 25 * np.degrees(2 * np.arctan(span * D.SCALE / (2000 * meters)))
            ratio = px / (width * span / (2 * HALF))
            sample = frame.resize((max(1, round(width * ratio)), max(1, round(height * ratio))), Image.Resampling.LANCZOS)
            canvas = Image.new('RGB', (700, 360), tuple(int(c * 255) for c in BG))
            canvas.paste(sample, ((canvas.width - sample.width) // 2, (canvas.height - sample.height) // 2))
            C.caption(canvas, f'{side} · {meters:g} m · {px:.0f} px', 17)
            tiles.append(canvas)
    save(C.grid_sheet(tiles, 3, title='Quest 3 distance estimate · 25 px/degree · sampled pixels shown 1:1'), out, f'{tag}-distance')


def comparisons(charts, shader, out):
    old, old_sh = C.installed_skin(PROFILE, OLD)
    reference, ref_sh = C.installed_skin('dt11', 'heirloom')
    rows = [(LABEL, charts, shader, D.SCALE, (0, 25, -80)), (OLD.upper(), old, old_sh, D.SCALE, (0, 25, -80)),
            ('DT-11 HEIRLOOM', reference, ref_sh, 1.6, (0, 14, 81))]
    half = max(np.ptp(points(cs)[:, 2]) * scale / 2 for _, cs, _, scale, _ in rows) * 1.05
    whole, detail = [], []
    for name, cs, sh, scale, target in rows:
        p = points(cs); center = (p.min(0) + p.max(0)) / 2
        whole.append(C.caption(render(cs, sh, camera=C.Ortho('right', center, half / scale, (1900, 560))), name))
        detail.append(C.caption(render(cs, sh, camera=C.Ortho('right', target, 180 / scale, (1500, 700))), name))
    save(C.grid_sheet(whole, 1, title='Whole profiles · same lighting and world scale'), out, 'compare-side')
    save(C.grid_sheet(detail, 1, title='Receiver details · same lighting and world scale'), out, 'compare-closeups')
    tiles = []
    for side in ('right', 'left'):
        for name, cs, sh, _, _ in rows[:2]:
            tiles.append(C.caption(render(cs, sh, camera=C.Ortho(side, CENTER, HALF, (1300, 620))), f'{name} · {side}'))
    save(C.grid_sheet(tiles, 2, title='M60 defaults · same lighting and world scale'), out, 'compare-timberline')


def look(size, ss, out):
    ch, maps = bake_maps(size, ss)
    shader = C.pbr_shader(str(maps / 'albedo.png'), str(maps / 'surface.png'))
    views(ch, shader, out, KEY)
    reload_views(ch, shader, out, KEY)
    distance(ch, shader, out, KEY)
    comparisons(ch, shader, out)


# ------------------------------------------------------------------------------------------------ install
def row(text):
    return next(p for p in json.loads(text)['profiles'] if p['id'] == PROFILE)


def readback(dest, decode=False):
    entry = row((dest / 'index.json').read_bytes())['skins'][0]
    assert (entry['id'], entry['label']) == (KEY, LABEL)
    assert any(s['id'] == OLD for s in row((dest / 'index.json').read_bytes())['skins'][1:])
    for field, suffix in SUFFIXES.items():
        name = entry[field]
        assert name == f'{PROFILE}-{KEY}{suffix}'
        assert f'guid: {C._guid(name)}' in (dest / (name + '.meta')).read_text()
    slots = C.read_skinbin(dest / entry['file'])
    want = {('m60-main', i) for i in range(11)} | {('m60-donor', i) for i in range(7)}
    assert set(slots) == want, sorted(set(slots) ^ want)
    for key, slot in slots.items():
        filled = key in {('m60-main', 0), ('m60-main', 8), ('m60-main', 10), ('m60-donor', 0)}
        assert bool(len(slot['T'])) == filled, key
        if filled:
            assert slot['T'].min() >= 0 and slot['T'].max() < len(slot['P'])
            assert all(np.isfinite(slot[k]).all() for k in ('P', 'N', 'T4', 'UV'))
            assert np.min(slot['UV']) >= 0 and np.max(slot['UV']) <= 1
    charts, shader = C.installed_skin(PROFILE, KEY, dest=dest)
    check(charts)
    pngs = [str(dest / entry[field]) for field in ('albedo', 'surface')]
    for path, crc in zip(pngs, entry['crc'], strict=True):
        with Image.open(path) as img:
            assert img.size == (2048, 2048) and img.mode == 'RGBA'
            img.verify()
        assert C.texpack.crc32_file(path) == crc
    for key, size, fmt, blocks in (('astc', 2048, C.texpack.FMT_ASTC, ((6, 6), (5, 5))), ('proxy', 64, C.texpack.FMT_RGBA32, ((1, 1), (1, 1)))):
        path = str(dest / entry[key])
        records = C.texpack.read(path)
        assert len(records) == 2
        for kind, rec in enumerate(records):
            assert (rec['width'], rec['height'], rec['format'], rec['block']) == (size, size, fmt, blocks[kind])
            assert (rec['kind'], rec['linear'], rec['crc']) == (kind, bool(kind), entry['crc'][kind])
            assert len(rec['levels']) == size.bit_length() and rec['levels'][-1][:2] == (1, 1)
        if decode:
            print(json.dumps(C.texpack.verify(*pngs, path, levels_checked={0, 5, 11} if key == 'astc' else None)))
        print(f'{key} · two {size}x{size} mip chains and matching CRCs')
    if decode:
        for field in SUFFIXES:
            path = dest / entry[field]
            print(f'{hashlib.sha256(path.read_bytes()).hexdigest()}  {path.name}')
    return charts, shader, entry


def publish(staged, entry):
    """Publish the staged family and insert only its object at the top of the m60 skins list."""
    index = DEST / 'index.json'
    assets = [entry[field] + suffix for field in SUFFIXES for suffix in ('', '.meta')]
    anchor = b'"id": "m60"'
    with open(C.INDEX_LOCK, 'w') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        original = index.read_bytes()
        before = row(original)
        skin_index = original.index(b'"skins": [', original.index(anchor))
        start = original.index(b'    {', skin_index)
        existing = [skin for skin in before['skins'] if skin['id'] == KEY]
        encoded = json.dumps(entry, indent=1).replace('\n', '\n    ').encode()
        if existing:
            assert len(existing) == 1 and before['skins'][0] == existing[0]
            old = json.dumps(existing[0], indent=1).replace('\n', '\n    ').encode()
            assert original[start + 4:start + 4 + len(old)] == old
            updated = original[:start + 4] + encoded + original[start + 4 + len(old):]
        else:
            inserted = b'    ' + encoded + b',\n'
            updated = original[:start] + inserted + original[start:]
            assert updated[:start] + updated[start + len(inserted):] == original
        expected = dict(before, skins=[entry] + [s for s in before['skins'] if s['id'] != KEY])
        base = json.loads(original)
        assert json.loads(updated) == dict(base, profiles=[expected if p['id'] == PROFILE else p for p in base['profiles']])
        backup = CAMPAIGN / 'backup'
        backup.mkdir(exist_ok=True)
        dup = backup / time.strftime('index.json.%Y%m%d_%H%M.bak')
        with dup.open('xb') as handle:
            handle.write(original)
        for name in assets:
            assert (staged / name).is_file()
            os.replace(staged / name, DEST / name)
        temp = DEST / 'index.json.deadfair.tmp'
        temp.write_bytes(updated)
        os.replace(temp, index)
        assert index.read_bytes() == updated and row(index.read_bytes()) == expected
        print(f'Index backup and exact byte verification · {dup}')


def final():
    ch, maps = bake_maps(2048, 2)
    check(ch)
    with TemporaryDirectory(dir=WORK, prefix='staged-deadfair-') as folder:
        stage = Path(folder)
        shutil.copyfile(DEST / 'index.json', stage / 'index.json')
        lock = C.INDEX_LOCK
        entry, _ = C.install_skin(PROFILE, M, ch, str(maps), KEY, LABEL, first=True, dest=str(stage))
        assert C.INDEX_LOCK == lock
        readback(stage)
        publish(stage, entry)
    assert readback(DEST, decode=True)[2] == entry


def evidence():
    ch, shader, _ = readback(DEST)
    views(ch, shader, EVIDENCE, KEY)
    reload_views(ch, shader, EVIDENCE, KEY)
    distance(ch, shader, EVIDENCE, KEY)
    comparisons(ch, shader, EVIDENCE)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest='command', required=True)
    for key in ('stats', 'final', 'evidence', 'verify'):
        commands.add_parser(key)
    commands.add_parser('greybox').add_argument('out', type=Path)
    commands.add_parser('preview').add_argument('out', type=Path)
    test = commands.add_parser('look')
    test.add_argument('size', type=int)
    test.add_argument('ss', type=int)
    test.add_argument('out', type=Path)
    args = parser.parse_args()
    if args.command == 'stats':
        check(M.build())
    elif args.command == 'greybox':
        greybox(args.out)
    elif args.command == 'preview':
        from . import m60_paint as paint
        paint.preview(args.out)
    elif args.command == 'look':
        look(args.size, args.ss, args.out)
    elif args.command == 'final':
        final()
    elif args.command == 'verify':
        readback(DEST, decode=True)
    else:
        evidence()


if __name__ == '__main__':
    main()

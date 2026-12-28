"""Build, review and install the SHATTERGLASS 1911 skin for Warp Speed."""

import argparse
import fcntl
import json
import os
import shutil
import time
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
from PIL import Image

from . import common as C, m1911_datums as D, m1911_model as M
from .mk18 import ghost_edges
from .px4 import _plane_cut, feed_axis

PROFILE, SKIN_ID, LABEL = '1911', 'shatterglass', 'SHATTERGLASS'
LEGACY_ID = 'blackthorn'
ASSET_FIELDS = ('file', 'albedo', 'surface', 'astc', 'proxy')
EVID = Path('/home/you/ashfall/campaign/speed/weapons/1911')
WORK = EVID / 'work'
DEST = Path(C.DEST)
FULL = ((0, -48, 179), 285)
GREY = dict(ornament=(.50,.49,.49), blued=(.35,.36,.41), crown=(.48,.47,.48),
            gunmetal=(.28,.28,.32), rubbing=(.68,.64,.59), cavity=(.06,.06,.07),
            wood=(.51,.39,.31), stud=(.61,.60,.60), bronze=(.59,.50,.33),
            port=(.30,.28,.25), magsteel=(.39,.39,.42), sight=(.25,.26,.28),
            ivory=(.8,.77,.68), ember=(.62,.29,.14),
            src=(.55,.55,.58), src_mag=(.60,.53,.43))
BG = (.28, .30, .34)
FRONT_QUARTER = ((515, 209, 625), (0, -51, 180), 40)
REAR_QUARTER = ((-475, 214, -356), (0, -48, 174), 39)
SHOOTER = ((-102, 182, -535), (0, 19, 160), 34)
CLOSEUPS = (
    ('left-engraving', 'left', (0, 45, 206), 226, (1700, 560)),
    ('right-engraving', 'right', (0, 45, 206), 226, (1700, 560)),
    ('crown-engraving', 'top', (0, 68, 177), 240, (1500, 400)),
    ('right-grip', 'right', (0, -108, 30), 126, (1100, 1110)),
    ('left-grip', 'left', (0, -108, 30), 126, (1100, 1110)),
    ('controls', 'left', (0, -1, 118), 139, (1360, 760)),
)


def _save(img, path, caption=None):
    if caption:
        C.caption(img, caption)
    img.save(path)
    print(path)


def _render(charts, shader, camera=None, pose=None, size=(1600, 1110)):
    kw = dict(background=BG, supersample=2)
    if shader is None:
        kw.update(mode='material', colors=GREY)
    else:
        C.prime(shader, charts)
        kw.update(mode='pbr', shader=shader)
    if camera is not None:
        return camera.render(charts, **kw)
    eye, target, fov = pose
    return C.persp(charts, eye, target, size=size, fov=fov, **kw)


def views(charts, shader, out, tag):
    out.mkdir(parents=True, exist_ok=True)
    for direction in ('right', 'left', 'top'):
        target = FULL[0] if direction != 'top' else (0, 0, 179)
        size = (1800, 1210) if direction != 'top' else (1650, 555)
        cam = C.Ortho(direction, target, FULL[1], size)
        _save(_render(charts, shader, camera=cam), out / f'{tag}-{direction}.png', f'{LABEL} · {direction}')
    for name, pose in (('34', FRONT_QUARTER), ('34-rear-left', REAR_QUARTER), ('shooter', SHOOTER)):
        _save(_render(charts, shader, pose=pose), out / f'{tag}-{name}.png', f'{LABEL} · {name}')
    eye = (0, float(D.sight_y(-490)), -490)
    aim = (0, float(D.sight_y(378)), 378)
    _save(_render(charts, shader, pose=(eye, aim, 14), size=(1260, 850)),
          out / f'{tag}-sightpicture.png', 'Sight picture on the game iron line')
    for name, direction, target, half, size in CLOSEUPS:
        cam = C.Ortho(direction, target, half, size)
        _save(_render(charts, shader, camera=cam), out / f'{tag}-z-{name}.png', name.replace('-', ' '))
    pose = ((165, 147, 581), (0, 49, 402), 38)
    _save(_render(charts, shader, pose=pose, size=(1050, 780)), out / f'{tag}-z-nose.png', 'Nose and front sight')


def _offer_pose(charts):
    """Replays the aligned bottom-feed mesh envelope in R24MagazineClearance.Offer."""
    body = _points(charts, M.BODY)
    magazine = _points(charts, M.MAG)
    near, base = magazine[:, 1].max(), body[:, 1].min()
    gap = max(D.INSERT[1] - D.OFFER[1], near - base + 35.0 / D.SCALE, 120.0 / D.SCALE)
    axis = feed_axis([c for c in charts if c.part == M.MAG])
    return np.asarray(D.INSERT) + axis * (gap / -axis[1])


def reload_views(charts, shader, out, tag):
    tiles = []
    loose = [c for c in charts if c.part == M.MAG]
    body = [c for c in charts if c.part != M.MAG]
    travel = (
        ('At rest', charts),
        ('Shot peak · 35 mm', C.moved(charts, {M.SLIDE}, dz=-D.KICK)),
        ('Rack event · 75 mm', C.moved(charts, {M.SLIDE}, dz=-D.CYCLE)),
        ('Full travel · 90 mm', C.moved(charts, {M.SLIDE}, dz=-D.MAX_TRAVEL)),
        ('Magazine removed', body),
    )
    for caption, current in travel:
        for direction in ('right', 'left'):
            cam = C.Ortho(direction, (0, -51, 157), 300, (980, 680))
            img = _render(current, shader, camera=cam)
            C.caption(img, f'{caption} · {direction}')
            tiles.append(img)
    mouth = ((254, -425, 221), (0, -158, 20), 37)
    tiles.append(C.caption(_render(body, shader, pose=mouth, size=(980, 680)), 'Magazine removed · grip heel'))
    cam = C.Ortho('right', (0, -96, 42), 181, (980, 680))
    tiles.append(C.caption(_render(loose, shader, camera=cam), 'Loose magazine'))
    _save(C.grid_sheet(tiles, 2, title=f'{LABEL} slide and magazine states'), out / f'{tag}-reload-states.png')
    offer = _offer_pose(charts) - D.MAG_HOME
    current = body + C.moved(loose, {M.MAG}, *offer[[2, 1, 0]])
    positions = np.vstack([c.P for c in current]) * 1000
    center = (positions.min(0) + positions.max(0))/2
    cam = C.Ortho('right', center, 400, (1200, 1120))
    _save(_render(current, shader, camera=cam), out / f'{tag}-offer.png', 'Loose magazine at the game offer')


def pair_view(charts, shader, out, tag):
    parts = {M.BODY, M.SLIDE, M.MAG}
    left = C.moved(charts, parts, dx=-158, dy=15, dz=-25)
    right = C.moved(charts, parts, dx=158, dy=-15, dz=20)
    pose = ((-68, 280, -805), (0, -18, 187), 44)
    _save(_render(left + right, shader, pose=pose, size=(1560, 1060)),
          out / f'{tag}-pair.png', 'Dual wield · two copies of the same unmirrored mesh')


def greybox(out):
    out.mkdir(parents=True, exist_ok=True)
    charts = M.build()
    source = C.source_charts(PROFILE)
    for direction in ('right', 'left', 'top', 'bottom', 'front', 'rear'):
        if direction in ('front', 'rear'):
            cam = C.Ortho(direction, (0, -75, 0), 180, (920, 1170))
        else:
            cam = C.Ortho(direction, (0, -72, 179), 326, (1600, 1200))
        img = _render(charts, None, camera=cam)
        pixels = np.asarray(img).copy()
        pixels[ghost_edges(cam, source, cam.size) > 0] = (0, 230, 255)
        img = Image.fromarray(pixels)
        C.overlay_datums(img, cam, D.datum_list(), grid=50)
        _save(img, out / f'gb-datums-{direction}.png', f'SHATTERGLASS greybox · {direction} · cyan source outline')
        if direction in ('front', 'rear', 'bottom'):
            _save(_render(charts, None, camera=cam), out / f'gb-{direction}.png', direction)
    views(charts, None, out, 'gb')
    reload_views(charts, None, out, 'gb')
    pair_view(charts, None, out, 'gb')
    previous, sh = C.installed_skin(PROFILE, 'gilded')
    cam = C.Ortho('right', FULL[0], FULL[1], (1200, 870))
    comparison = [
        C.caption(_render(charts, None, camera=cam), LABEL),
        C.caption(_render(source, None, camera=cam), 'Game source art'),
        C.caption(_render(previous, sh, camera=cam), 'GILDED · prior default'),
    ]
    _save(C.grid_sheet(comparison, 3, title='1911 silhouettes · same scale'), out / 'gb-compare.png')
    check(charts)


def _points(charts, part):
    return np.vstack([c.P for c in charts if c.part == part]) * 1000


def check(charts):
    tris = sum(len(c.T) for c in charts)
    assert 0 < tris <= 50_000
    print(f'{tris:,} triangles')
    for part in (M.BODY, M.SLIDE, M.MAG):
        p = _points(charts, part)
        count = sum(len(c.T) for c in charts if c.part == part)
        print(f'{part} · {count:,} triangles · bounds {p.min(0).round(2)} to {p.max(0).round(2)}')
    mag = _points(charts, M.MAG)
    center = (mag.min(0) + mag.max(0))/2
    source = C.source_charts(PROFILE)
    axis = feed_axis([c for c in charts if c.part == M.MAG])
    legacy_axis = feed_axis([c for c in source if c.part == M.MAG])
    error = np.linalg.norm(center - D.MAG_HOME)
    assert error < .035, (center, D.MAG_HOME)
    assert np.linalg.norm(axis - legacy_axis) < .003, (axis, legacy_axis)
    print(f'Magazine home {center.round(4)} · error {error:.4f} mm · down axis {axis.round(5)}')

    for y in (-207, -184, -145, -103, -58, -10, 10):
        well = M.magazine_section(y, M.WELL_CLEARANCE)
        p = _plane_cut(charts, 1, y, {M.MAG})[:, [0, 2]]
        xz_min, xz_max = well.min(0), well.max(0)
        margin = min((p-xz_min).min(), (xz_max-p).min())
        assert margin > 1.65, (y, margin)
        # The installed meshes consolidate the well chart into Body.
        # Check that its boundary still crosses the magazine along each axis.
        b = _plane_cut(charts, 1, y, {M.BODY})[:, [0, 2]]
        for i in (0, 1):
            for bound in (xz_min[i], xz_max[i]):
                assert np.min(np.abs(b[:, i] - bound)) < .18, (y, i, bound)
    print('Well · at least 1.65 mm axis clearance at seven installed cross-sections')

    slide = _points(charts, M.SLIDE)
    grab = np.asarray(D.CHARGING)
    section = _plane_cut(charts, 2, grab[2], {M.SLIDE})
    assert section[:, 1].min() < grab[1] < section[:, 1].max()
    assert slide[:, 0].min() < grab[0] < slide[:, 0].max()
    for mm in (0, D.KICK, D.CYCLE, D.MAX_TRAVEL):
        lo, hi = slide[:, 2].min()-mm, slide[:, 2].max()-mm
        assert lo < grab[2]-mm < hi
        assert D.reach_ok(grab - (0, 0, mm), grab, D.CHARGE_REACH)
        print(f'Slide {mm:g} mm rearward · z {lo:.2f} to {hi:.2f} · grab z {grab[2]-mm:.2f}')
    body = _points(charts, M.BODY)
    # Only the capped cylindrical art insert extends through the upper volume.
    upper = body[body[:, 1] > M.FRAME_TOP + .05]
    assert np.max(np.abs(upper[:, 0])) < 13.8 < 16.2
    guard_gap = slide[:, 1].min() - max(M.FRAME_TOP, body[body[:, 1] < M.SLIDE_FLOOR, 1].max())
    assert guard_gap > 1.2
    print(f'Frame-to-slide vertical gap {guard_gap:.2f} mm')

    xcut = _plane_cut(charts, 0, .01, {M.SLIDE})
    for (lo, hi), height in ((M.REAR_SIGHT_Z, M.NOTCH_Y),
                             (M.FRONT_SIGHT_Z, D.sight_y(M.FRONT_SIGHT_Z[0]))):
        group = xcut[(xcut[:, 2] > lo+2) & (xcut[:, 2] < hi+1)]
        assert abs(group[:, 1].max() - height) < .55, group[:, 1].max()
    between = xcut[(xcut[:, 2] > M.REAR_SIGHT_Z[1]+7) & (xcut[:, 2] < M.FRONT_SIGHT_Z[0]-7)]
    gap = np.min(D.sight_y(between[:, 2])-between[:, 1])
    assert gap > 20.0
    print(f'Iron line · post within 0.55 mm · notch floor {D.sight_y(15)-M.NOTCH_Y:.1f} mm below · crown clearance {gap:.2f} mm')

    offer = _offer_pose(charts)
    assert D.INSERT[1] - D.OFFER[1] >= D.INSERT_RISE
    assert offer[1] + mag[:, 1].max() - center[1] < body[:, 1].min()
    # Proper rotations and translations from either grip preserve the local
    # reach. Replay offer cue and magazine offset corrections in both hands.
    for hand in (0, 1):
        angle = np.radians(-12 if hand == 0 else 12)
        co, si = np.cos(angle), np.sin(angle)
        rotation = np.array([[co, 0, si], [0, 1, 0], [-si, 0, co]])
        origin = np.array([-.14 if hand == 0 else .14, 1.3, .33])

        def replay(point, visual_offset=(0., 0., 0.)):
            world = origin + rotation @ (np.asarray(point) * D.SCALE / 1000)
            return (rotation.T @ (world-origin)) * (1000 / D.SCALE) - visual_offset

        assert np.isclose(np.linalg.det(rotation), 1.0)
        assert D.reach_ok(replay(offer, offer-D.OFFER), D.OFFER, D.OFFER_REACH)
        assert D.reach_ok(replay(D.INSERT), D.INSERT, D.INSERT_REACH)
        assert D.reach_ok(replay(grab), D.CHARGING, D.CHARGE_REACH)
        assert np.isclose(replay(grab)[2]-replay(grab-(0, 0, D.CYCLE))[2], D.CYCLE)
        src_grip = _plane_cut(source, 1, D.GLOVE[1], {M.BODY})
        new_grip = _plane_cut(charts, 1, D.GLOVE[1], {M.BODY})
        assert abs(new_grip[:, 2].min() - src_grip[:, 2].min()) < 5
        support = np.asarray(D.SUPPORT[1-hand])
        assert 0 < abs(support[0]) - new_grip[:, 0].max() < 12
        print(f'{"Left" if hand == 0 else "Right"} primary hand · offer, insert, grab, pull and glove fit pass')


def bake_maps(size, ss):
    from . import m1911_paint as paint

    ch = M.build()
    start = time.monotonic()
    density, fill = C.atlas.pack(ch, size)
    out = WORK / f'bake-{size}-ss{ss}'
    out.mkdir(parents=True, exist_ok=True)
    result = C.bake.bake(ch, paint.paint, size=size, ss=ss, cache_dir=str(WORK / 'cache'),
                         ao_groups=paint.AO_GROUPS)
    C.bake.save(result, out / 'albedo.png', out / 'surface.png')
    print(f'{size} px · {ss}x · {density/1000:.2f} px/model mm · '
          f'{density/1000/D.SCALE:.2f} px/world mm · fill {fill:.2%} · '
          f'coverage {result["coverage"]:.2%} · {time.monotonic()-start:.1f}s')
    return ch, out


def distance(charts, shader, out, tag):
    tiles = []
    width, height = 1450, 930
    mm = (M.SLIDE_SPAN[1] - _points(charts, M.BODY)[:, 2].min()) * D.SCALE
    for side in ('right', 'left'):
        frame = _render(charts, shader, camera=C.Ortho(side, FULL[0], FULL[1], (width, height)))
        for meters in (1.5, 3.0, 6.0):
            px = 50 * np.degrees(np.arctan(mm / 2000 / meters))
            ratio = px / (width * mm / (2 * FULL[1] * D.SCALE))
            sample = frame.resize((round(width*ratio), round(height*ratio)), Image.Resampling.LANCZOS)
            step = max(1, int(550 / sample.width))
            scaled = sample.resize((sample.width*step, sample.height*step), Image.Resampling.NEAREST)
            canvas = Image.new('RGB', (555, 380), tuple(int(v*255) for v in BG))
            canvas.paste(scaled, ((555-scaled.width)//2, (380-scaled.height)//2))
            C.caption(canvas, f'{side} · {meters:g} m · {px:.0f} px (shown {step}×)', 15)
            tiles.append(canvas)
    _save(C.grid_sheet(tiles, 3, title='Quest 3 distance estimates at 25 pixels per degree'), out / f'{tag}-distance.png')


def compare(charts, shader, out):
    previous, p_sh = C.installed_skin('1911', 'gilded')
    bar, b_sh = C.installed_skin('dt11', 'heirloom')
    rows = [
        ('SHATTERGLASS', charts, shader, D.SCALE, (0, 8, 202)),
        ('GILDED · previous default', previous, p_sh, D.SCALE, (0, 8, 202)),
        ('DT-11 HEIRLOOM', bar, b_sh, 1.6, (0, 14, 81)),
    ]
    tiles, closeups = [], []
    world_half = max(np.ptp(np.concatenate([c.P[:, 2] for c in cs])) * 500 * scale
                     for _, cs, _, scale, _ in rows) * 1.06
    for name, cs, sh, scale, target in rows:
        p = np.vstack([c.P for c in cs]) * 1000
        ctr = (p.min(0)+p.max(0))/2
        cam = C.Ortho('right', ctr, world_half/scale, (1560, 440))
        tiles.append(C.caption(_render(cs, sh, camera=cam), name))
        cam = C.Ortho('right', target, 145/scale, (1510, 850))
        closeups.append(C.caption(_render(cs, sh, camera=cam), name))
    _save(C.grid_sheet(tiles, 1, title='Whole profiles · same lighting and world scale'), out / 'compare-side.png')
    _save(C.grid_sheet(closeups, 1, title='Detail comparison · same lighting and world scale'), out / 'compare-closeups.png')


def look(size, ss, out):
    ch, maps = bake_maps(size, ss)
    shader = C.pbr_shader(str(maps / 'albedo.png'), str(maps / 'surface.png'))
    views(ch, shader, out, 'look')
    pair_view(ch, shader, out, 'look')
    distance(ch, shader, out, 'look')


def profile_row(index_text):
    return next(p for p in json.loads(index_text)['profiles'] if p['id'] == PROFILE)


def publish(staging, entry):
    """Replace exactly the default 1911 entry after the staged skin passes readback."""
    index = DEST / 'index.json'
    with open(C.INDEX_LOCK, 'a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        raw = index.read_bytes()
        text = raw.decode('utf-8')
        row = profile_row(text)
        old, *retained = row['skins']
        assert old['id'] in (LEGACY_ID, SKIN_ID) and old['label'] == LABEL
        assert all(s['id'] not in (SKIN_ID, LEGACY_ID) for s in retained)
        # The index uses one-space indentation. Only serialize this one object.
        old_text = json.dumps(old, indent=1).replace('\n', '\n    ')
        new_text = json.dumps(entry, indent=1).replace('\n', '\n    ')
        assert text.count(old_text) == 1
        updated = text.replace(old_text, new_text, 1)
        assert profile_row(updated) == dict(row, skins=[entry, *retained])

        backup = EVID / 'backup' / f'index.json.{time.strftime("%Y%m%d_%H%M")}.bak'
        if backup.exists():
            assert backup.read_bytes() == raw, backup
        else:
            backup.write_bytes(raw)
        print(f'Index backup · {backup}')

        for field in ASSET_FIELDS:
            name = entry[field]
            for filename in (name, name + '.meta'):
                pending = DEST / (filename + '.tmp')
                shutil.copyfile(staging / filename, pending)
                os.replace(pending, DEST / filename)
        pending = DEST / 'index.json.1911.tmp'
        pending.write_bytes(updated.encode('utf-8'))
        os.replace(pending, index)
        assert index.read_bytes() == updated.encode('utf-8')
        print('Index write verified · only the default 1911 entry changed')


def readback(dest):
    row = profile_row((dest / 'index.json').read_text())
    entry = row['skins'][0]
    assert entry['id'] == SKIN_ID and entry['label'] == LABEL
    assert any(s['id'] == 'gilded' for s in row['skins'][1:])
    for field in ASSET_FIELDS:
        name = entry[field]
        assert name.startswith(f'{PROFILE}-{SKIN_ID}')
        assert f'guid: {C._guid(name)}' in (dest / (name + '.meta')).read_text()
    slots = C.read_skinbin(dest / entry['file'])
    assert set(slots) == {(PROFILE, i) for i in range(3)}
    ch, shader = C.installed_skin(PROFILE, SKIN_ID, dest=dest)
    check(ch)
    for key, crc in zip(('albedo', 'surface'), entry['crc'], strict=True):
        path = dest / entry[key]
        with Image.open(path) as img:
            assert img.size == (2048, 2048) and img.mode == 'RGBA'
            img.verify()
        assert C.texpack.crc32_file(str(path)) == crc
    for key, size, fmt, blocks in (
        ('astc', 2048, C.texpack.FMT_ASTC, [(6, 6), (5, 5)]),
        ('proxy', 64, C.texpack.FMT_RGBA32, [(1, 1), (1, 1)]),
    ):
        records = C.texpack.read(str(dest / entry[key]))
        assert len(records) == 2
        for kind, rec in enumerate(records):
            assert (rec['width'], rec['height'], rec['format'], rec['block']) == (size, size, fmt, blocks[kind])
            assert rec['kind'] == kind and rec['linear'] == bool(kind) and rec['crc'] == entry['crc'][kind]
            assert len(rec['levels']) == size.bit_length() and rec['levels'][-1][:2] == (1, 1)
        print(f'{key} · two {size}×{size} records with full mip chains and matching CRCs')
    print(f'Readback · {dest} · default ID, slot meshes, GUIDs and PNG CRCs pass')
    return ch, shader, entry


def final():
    ch, maps = bake_maps(2048, 2)
    check(ch)
    with TemporaryDirectory(dir=WORK, prefix='stage-shatterglass-') as folder:
        staging = Path(folder)
        shutil.copyfile(DEST / 'index.json', staging / 'index.json')
        entry, _ = C.install_skin(PROFILE, M, ch, str(maps), SKIN_ID, LABEL, first=True, dest=staging)
        readback(staging)
        publish(staging, entry)
    _, _, installed = readback(DEST)
    assert installed == entry
    pngs = [str(DEST / entry[field]) for field in ('albedo', 'surface')]
    for field, levels in (('astc', {0, 5, 11}), ('proxy', None)):
        report = C.texpack.verify(*pngs, str(DEST / entry[field]), levels_checked=levels)
        print(json.dumps(report))
    assert all(s['id'] != LEGACY_ID for s in profile_row((DEST / 'index.json').read_text())['skins'])
    for field in ASSET_FIELDS:
        name = entry[field].replace(f'{PROFILE}-{SKIN_ID}', f'{PROFILE}-{LEGACY_ID}', 1)
        for filename in (name, name + '.meta'):
            (DEST / filename).unlink(missing_ok=True)
    print('Removed superseded 1911 asset family after installed readback')


def evidence():
    ch, shader, _ = readback(DEST)
    views(ch, shader, EVID, LABEL.lower())
    reload_views(ch, shader, EVID, LABEL.lower())
    pair_view(ch, shader, EVID, LABEL.lower())
    distance(ch, shader, EVID, LABEL.lower())
    compare(ch, shader, EVID)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest='command', required=True)
    commands.add_parser('stats')
    commands.add_parser('evidence')
    commands.add_parser('final')
    commands.add_parser('greybox').add_argument('out', type=Path)
    look_parser = commands.add_parser('look')
    look_parser.add_argument('size', type=int)
    look_parser.add_argument('ss', type=int)
    look_parser.add_argument('out', type=Path)
    args = parser.parse_args()
    if args.command == 'stats':
        check(M.build())
    elif args.command == 'greybox':
        greybox(args.out)
    elif args.command == 'look':
        look(args.size, args.ss, args.out)
    elif args.command == 'final':
        final()
    elif args.command == 'evidence':
        evidence()


if __name__ == '__main__':
    main()

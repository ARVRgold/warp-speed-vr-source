"""Build, review and install the RATKING skin for Warp Speed."""

import argparse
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

from . import common as C, tec9_datums as D, tec9_model as M
from .mk18 import ghost_edges
from .px4 import _plane_cut, feed_axis

PROFILE, KEY, LABEL = 'tec9', 'ratking', 'RATKING'
CAMPAIGN = Path('/home/you/ashfall/campaign/speed/weapons/tec9')
WORK, EVIDENCE = CAMPAIGN / 'work', CAMPAIGN / 'evidence'
DEST = Path(C.DEST)
SUFFIXES = dict(file='.skinbin', albedo='-albedo.png', surface='-surface.png',
                astc='.r26t', proxy='-proxy.r26t')
BG = (.28, .30, .34)
CENTER = (0, -70, 196)
HALF = 260
COLORS = dict(receiver=(.46,.47,.50), shroud=(.42,.44,.46), black=(.24,.25,.28), rear=(.26,.27,.30),
              steel=(.58,.58,.60), well=(.34,.36,.37), wood=(.50,.34,.30),
              brass=(.63,.53,.31), sight=(.72,.62,.49), magazine=(.45,.46,.47),
              src=(.52,.53,.56), src_mag=(.62,.51,.38))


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


def offer_position(charts):
    mag = [c for c in charts if c.part == M.MAG]
    axis = feed_axis(mag)
    edge = points(charts, M.BODY)[:, 1].min()
    near = points(mag)[:, 1].max()
    gap = max(D.INSERT[1]-D.OFFER[1], near-edge+35/D.SCALE, 120/D.SCALE)
    return np.asarray(D.INSERT) + axis * (gap / -axis[1])


def views(charts, shader, out, tag):
    for side in ('right', 'left', 'top', 'bottom'):
        horizontal = side in ('top', 'bottom')
        target = (0, 0, CENTER[2]) if horizontal else CENTER
        size = (1730, 510) if horizontal else (1770, 1370)
        cam = C.Ortho(side, target, HALF, size)
        save(render(charts, shader, camera=cam), out, f'{tag}-{side}')
    for name, pose in (
        ('34', ((480, 243, 642), (0, -57, 183), 43)),
        ('34-rear-left', ((-491, 235, -336), (0, -60, 181), 43)),
        ('shooter', ((-104, 201, -489), (0, 13, 162), 36)),
    ):
        save(render(charts, shader, pose=pose), out, f'{tag}-{name}')
    for name, direction, target, half, size in (
        ('right-relief', 'right', (0, 39, 132), 153, (1650, 620)),
        ('left-relief', 'left', (0, 39, 132), 153, (1650, 620)),
        ('right-shroud-well', 'right', (0, 2, 283), 144, (1550, 910)),
        ('left-shroud-well', 'left', (0, 2, 283), 144, (1550, 910)),
        ('grip', 'right', (0, -77, 41), 97, (1080, 1010)),
        ('left-grip', 'left', (0, -77, 41), 97, (1080, 1010)),
        ('magazine', 'right', (0, -150, M.MAG_Z), 69, (720, 1180)),
    ):
        cam = C.Ortho(direction, target, half, size)
        save(render(charts, shader, camera=cam), out, f'{tag}-{name}')
    eye = (0, float(D.sight_y(-480)), -480)
    aim = (0, float(D.sight_y(410)), 410)
    save(render(charts, shader, pose=(eye, aim, 10), size=(1220, 780)),
         out, f'{tag}-sightpicture')


def reload_views(charts, shader, out, tag):
    mag = [c for c in charts if c.part == M.MAG]
    body = [c for c in charts if c.part != M.MAG]
    tiles = []
    states = (
        ('At rest', charts),
        ('Cycle event · 75 mm', C.moved(charts, {M.BOLT}, dz=-D.CYCLE)),
        ('Full rack · 90 mm', C.moved(charts, {M.BOLT}, dz=-D.MAX_TRAVEL)),
        ('Magazine removed', body),
    )
    for title, current in states:
        for side in ('left', 'right'):
            cam = C.Ortho(side, CENTER, HALF, (920, 715))
            tiles.append(C.caption(render(current, shader, camera=cam), f'{title} · {side}'))
    offset = offer_position(charts) - D.MAG_HOME
    offered = body + C.moved(mag, {M.MAG}, *offset[[2, 1, 0]])
    cam = C.Ortho('left', (0, -210, 194), 474, (920, 715))
    pose = ((172, -48, -109), (0, -120, M.MAG_Z), 49)
    tiles.extend([
        C.caption(render(offered, shader, camera=cam), 'Game magazine offer'),
        C.caption(render(mag, shader, pose=pose, size=(920, 715)), 'Loose magazine'),
    ])
    save(C.grid_sheet(tiles, 2, title='RATKING · reload states'), out, f'{tag}-reload-states')


def greybox(out):
    charts = M.build()
    source = C.source_charts(PROFILE)
    for side in ('right', 'left', 'top', 'bottom', 'front', 'rear'):
        end = side in ('front', 'rear')
        target = (0, -72, 0) if end else (0, -80, CENTER[2])
        cam = C.Ortho(side, target, 150 if end else 277, (1040, 1390) if end else (1690, 1340))
        img = render(charts, None, camera=cam)
        pixels = np.asarray(img).copy()
        pixels[ghost_edges(cam, source, cam.size) > 0] = (0, 230, 255)
        img = Image.fromarray(pixels)
        C.overlay_datums(img, cam, D.datum_list(), grid=25 if end else 50)
        save(img, out, f'gb-datums-{side}', f'{side} · cyan source silhouette')
        if side in ('front', 'rear', 'bottom'):
            save(render(charts, None, camera=cam), out, f'gb-{side}')
    views(charts, None, out, 'gb')
    reload_views(charts, None, out, 'gb')
    old, shader = C.installed_skin(PROFILE, 'cinder')
    cam = C.Ortho('right', CENTER, HALF, (880, 690))
    tiles = [C.caption(render(cs, sh, camera=cam), name) for name, cs, sh in
             (('RATKING', charts, None), ('Source art', source, None), ('CINDER', old, shader))]
    save(C.grid_sheet(tiles, 3, title='TEC-9 · side silhouettes at equal scale'), out, 'gb-compare')
    check(charts)


def check(charts):
    count = sum(len(c.T) for c in charts)
    assert 0 < count <= 50_000
    assert all(np.isfinite(c.P).all() and np.isfinite(c.N).all() for c in charts)
    print(f'{count:,} triangles')
    for slot in (M.BODY, M.MAG, M.BOLT):
        vertices = points(charts, slot)
        print(f'{slot} · {sum(len(c.T) for c in charts if c.part == slot):,} triangles · '
              f'{vertices.min(0).round(3)} to {vertices.max(0).round(3)}')
    mag = [c for c in charts if c.part == M.MAG]
    xyz = points(mag)
    center = (xyz.min(0) + xyz.max(0)) / 2
    assert np.linalg.norm(center-D.MAG_HOME) < .03, center
    assert np.allclose(feed_axis(mag), (0, -1, 0), atol=.0005)
    print(f'Magazine centre {center.round(5)} mm · down axis {feed_axis(mag).round(6)}')
    margins = []
    for y in (-66, -60, -45, -25, -10, 0, 2):
        p = _plane_cut(charts, 1, y, {M.MAG})
        b = _plane_cut(charts, 1, y, {M.BODY})
        rounded_corner = np.abs(p[:, [0, 2]] - (0, M.MAG_Z)) - (M.WELL_X - 5, M.WELL_Z - 5)
        clearance = 5 - (np.linalg.norm(np.maximum(rounded_corner, 0), axis=1) +
                         np.minimum(rounded_corner.max(axis=1), 0)).max()
        margins.append(clearance)
        for axis, a, bound in ((0, 0, M.WELL_X), (2, M.MAG_Z, M.WELL_Z)):
            for side in (-1, 1):
                assert np.min(np.abs(b[:, axis]-(a+side*bound))) < .5, (y, axis)
    assert min(margins) > 2, margins
    print(f'Magazine well · {min(margins):.2f} model mm minimum rounded-section clearance at seven slices')
    bolt = points(charts, M.BOLT)
    track = _plane_cut(charts, 0, -26, {M.BODY})
    track = track[(track[:, 2] > M.TRACK[0]-.25) & (track[:, 2] < M.TRACK[1]+.25)
                  & (abs(track[:, 1] - D.CHARGING[1]) < 6.5)]
    assert len(track) and np.allclose((track[:, 2].min(), track[:, 2].max()), M.TRACK, atol=.4)
    for travel in (0, D.CYCLE, D.MAX_TRAVEL):
        grab = np.asarray(D.CHARGING) - (0, 0, travel)
        pin = bolt[bolt[:, 0] < -26.2]
        z = pin[:, 2] - travel
        assert M.TRACK[0] <= z.min() < grab[2] < z.max() <= M.TRACK[1]
        assert -27 < M.CARRIER_SPAN[0]-travel < M.CARRIER_SPAN[1]-travel < 253
        print(f'Rack {travel:g} · knob Z {z.min():.2f} to {z.max():.2f} · grab Z {grab[2]:.2f}')
    source = C.source_charts(PROFILE)
    offered = offer_position(charts)
    assert np.linalg.norm(offered-offer_position(source)) < 1.0, offered
    for hand, cup in D.SUPPORT.items():
        grip_slice = _plane_cut(charts, 1, D.GLOVE[1], {M.BODY})
        near = grip_slice[grip_slice[:, 2] < 100]
        cup_slice = _plane_cut(charts, 1, cup[1], {M.BODY})
        cup_near = cup_slice[cup_slice[:, 2] < 100]
        assert near[:, 2].min() < D.GLOVE[2] < near[:, 2].max()
        assert cup_near[:, 2].min() < cup[2] < cup_near[:, 2].max()
        assert 0 < abs(cup[0])-np.abs(cup_near[:, 0]).max() < 10
        # ReloadClaims.cs maps the rendered offer back to the logical offer.
        # Here the controller approaches from the same side as the support cup.
        approach = np.array([(2*hand-1)*32., -12., -4.])
        hand_at_offer = offered + approach
        corrected_offer = hand_at_offer - (offered - D.OFFER)
        hand_at_seat = np.asarray(D.INSERT) + approach
        assert D.reach_ok(corrected_offer, D.OFFER, D.OFFER_REACH)
        assert D.reach_ok(hand_at_seat, D.INSERT, D.INSERT_REACH + D.SEAT_ALLOWANCE)
        assert hand_at_seat[1] - corrected_offer[1] >= D.INSERT_RISE
        for travel in (0, D.CYCLE, D.MAX_TRAVEL):
            grab = np.asarray(D.CHARGING) - (0, 0, travel)
            assert D.reach_ok(grab, D.CHARGING, D.CHARGE_REACH)
        print(f'Hand {hand} · shared rack, grip and side-specific cup pass · offer Y {offered[1]:.2f}')
    cut = _plane_cut(charts, 0, 0., {M.BODY})
    lane = cut[(cut[:, 2] > 24) & (cut[:, 2] < 246)]
    assert np.all(lane[:, 1] < D.sight_y(lane[:, 2]) - 4)
    muzzle = np.asarray(D.MUZZLE)
    p = points(charts)
    crown = p[abs(p[:, 2] - muzzle[2]) < .02]
    assert p[:, 2].max() < muzzle[2] + .02 and len(crown)
    assert np.linalg.norm((crown.max(0)+crown.min(0))/2-muzzle) < .12
    print('Centre-plane sight lane and muzzle centre pass')


def bake_maps(size, ss):
    from . import tec9_paint as paint

    ch = M.build()
    start = time.monotonic()
    density, fill = C.atlas.pack(ch, size)
    out = WORK / f'bake-{size}-ss{ss}'
    out.mkdir(parents=True, exist_ok=True)
    result = C.bake.bake(ch, paint.paint, size=size, ss=ss, cache_dir=str(WORK / 'cache'),
                         ao_groups=paint.AO_GROUPS)
    C.bake.save(result, out / 'albedo.png', out / 'surface.png')
    print(f'{size} px · {ss}× · {density/1000:.2f} px/model mm · {density/1000/D.SCALE:.2f} px/world mm · '
          f'fill {fill:.2%} · coverage {result["coverage"]:.2%} · {time.monotonic()-start:.1f}s')
    return ch, out


def distance(charts, shader, out, tag):
    tiles = []
    width, height = 1390, 1090
    span = np.ptp(points(charts)[:, 2])
    for side in ('right', 'left'):
        frame = render(charts, shader, camera=C.Ortho(side, CENTER, HALF, (width, height)))
        for meters in (1.5, 3.0, 6.0):
            px = 50 * np.degrees(np.arctan(span * D.SCALE / (2000 * meters)))
            ratio = px / (width * span / (2 * HALF))
            sample = frame.resize((round(width*ratio), round(height*ratio)), Image.Resampling.LANCZOS)
            canvas = Image.new('RGB', (490, 410), tuple(int(c*255) for c in BG))
            canvas.paste(sample, ((canvas.width-sample.width)//2, (canvas.height-sample.height)//2))
            C.caption(canvas, f'{side} · {meters:g} m · {px:.0f} px', 17)
            tiles.append(canvas)
    save(C.grid_sheet(tiles, 3, title='Quest 3 distance estimate · 25 px/degree · sampled pixels shown 1:1'),
         out, f'{tag}-distance')


def comparisons(charts, shader, out):
    old, old_sh = C.installed_skin(PROFILE, 'cinder')
    reference, ref_sh = C.installed_skin('dt11', 'heirloom')
    rows = [
        (LABEL, charts, shader, D.SCALE, (0, 25, 147)),
        ('CINDER', old, old_sh, D.SCALE, (0, 25, 147)),
        ('DT-11 HEIRLOOM', reference, ref_sh, 1.6, (0, 14, 81)),
    ]
    half = max(np.ptp(points(cs)[:, 2])*scale/2 for _, cs, _, scale, _ in rows)*1.065
    whole, detail = [], []
    for name, cs, sh, scale, target in rows:
        p = points(cs)
        center = (p.min(0)+p.max(0))/2
        cam = C.Ortho('right', center, half/scale, (1620, 460))
        whole.append(C.caption(render(cs, sh, camera=cam), name))
        cam = C.Ortho('right', target, 144/scale, (1450, 720))
        detail.append(C.caption(render(cs, sh, camera=cam), name))
    save(C.grid_sheet(whole, 1, title='Whole profiles · same lighting and world scale'), out, 'compare-side')
    save(C.grid_sheet(detail, 1, title='Receiver details · same lighting and world scale'), out, 'compare-closeups')
    tiles = []
    for side in ('right', 'left'):
        for name, cs, sh, _, _ in rows[:2]:
            cam = C.Ortho(side, CENTER, HALF, (920, 730))
            tiles.append(C.caption(render(cs, sh, camera=cam), f'{name} · {side}'))
    save(C.grid_sheet(tiles, 2, title='TEC-9 defaults · same lighting and world scale'), out, 'compare-cinder')


def look(size, ss, out):
    ch, maps = bake_maps(size, ss)
    shader = C.pbr_shader(str(maps / 'albedo.png'), str(maps / 'surface.png'))
    views(ch, shader, out, KEY)
    distance(ch, shader, out, KEY)
    comparisons(ch, shader, out)


def row(text):
    return next(p for p in json.loads(text)['profiles'] if p['id'] == PROFILE)


def readback(dest, decode=False):
    entry = row((dest / 'index.json').read_bytes())['skins'][0]
    assert (entry['id'], entry['label']) == (KEY, LABEL)
    assert any(s['id'] == 'cinder' for s in row((dest / 'index.json').read_bytes())['skins'][1:])
    for field, suffix in SUFFIXES.items():
        name = entry[field]
        assert name == f'{PROFILE}-{KEY}{suffix}'
        assert f'guid: {C._guid(name)}' in (dest / (name + '.meta')).read_text()
    slots = C.read_skinbin(dest / entry['file'])
    assert set(slots) == {(PROFILE, i) for i in range(3)}
    for slot in slots.values():
        assert len(slot['T']) and slot['T'].min() >= 0 and slot['T'].max() < len(slot['P'])
        assert all(np.isfinite(slot[key]).all() for key in ('P', 'N', 'T4', 'UV'))
        assert np.min(slot['UV']) >= 0 and np.max(slot['UV']) <= 1
    charts, shader = C.installed_skin(PROFILE, KEY, dest=dest)
    check(charts)
    pngs = [str(dest / entry[field]) for field in ('albedo', 'surface')]
    for path, crc in zip(pngs, entry['crc'], strict=True):
        with Image.open(path) as img:
            assert img.size == (2048, 2048) and img.mode == 'RGBA'
            img.verify()
        assert C.texpack.crc32_file(path) == crc
    for key, size, fmt, blocks in (
        ('astc', 2048, C.texpack.FMT_ASTC, ((6, 6), (5, 5))),
        ('proxy', 64, C.texpack.FMT_RGBA32, ((1, 1), (1, 1))),
    ):
        path = str(dest / entry[key])
        records = C.texpack.read(path)
        assert len(records) == 2
        for kind, rec in enumerate(records):
            assert (rec['width'], rec['height'], rec['format'], rec['block']) == (size, size, fmt, blocks[kind])
            assert (rec['kind'], rec['linear'], rec['crc']) == (kind, bool(kind), entry['crc'][kind])
            assert len(rec['levels']) == size.bit_length() and rec['levels'][-1][:2] == (1, 1)
        if decode:
            print(json.dumps(C.texpack.verify(*pngs, path, levels_checked={0, 5, 11} if key == 'astc' else None)))
        print(f'{key} · two {size}×{size} mip chains and matching CRCs')
    if decode:
        for field in SUFFIXES:
            path = dest / entry[field]
            print(f'{hashlib.sha256(path.read_bytes()).hexdigest()}  {path.name}')
    return charts, shader, entry


def publish(staged, entry):
    """Publish the staged family and insert only its object in the shared index."""
    index = DEST / 'index.json'
    assets = [entry[field] + suffix for field in SUFFIXES for suffix in ('', '.meta')]
    anchor = b'"id": "tec9"'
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
            assert original[start+4:start+4+len(old)] == old
            updated = original[:start+4] + encoded + original[start+4+len(old):]
        else:
            inserted = b'    ' + encoded + b',\n'
            updated = original[:start] + inserted + original[start:]
            assert updated[:start] + updated[start+len(inserted):] == original
        expected = dict(before, skins=[entry]+[s for s in before['skins'] if s['id'] != KEY])
        base = json.loads(original)
        assert json.loads(updated) == dict(base, profiles=[expected if p['id'] == PROFILE else p for p in base['profiles']])
        backup = CAMPAIGN / 'backup'
        backup.mkdir(exist_ok=True)
        copy = backup / time.strftime('index.json.%Y%m%d_%H%M.bak')
        with copy.open('xb') as handle:
            handle.write(original)
        for name in assets:
            assert (staged / name).is_file()
            os.replace(staged / name, DEST / name)
        temp = DEST / 'index.json.ratking.tmp'
        temp.write_bytes(updated)
        os.replace(temp, index)
        assert index.read_bytes() == updated and row(index.read_bytes()) == expected
        print(f'Index backup and exact byte verification · {copy}')


def final():
    ch, maps = bake_maps(2048, 2)
    check(ch)
    with TemporaryDirectory(dir=WORK, prefix='staged-ratking-') as folder:
        stage = Path(folder)
        shutil.copyfile(DEST / 'index.json', stage / 'index.json')
        entry, _ = C.install_skin(PROFILE, M, ch, str(maps), KEY, LABEL, first=True, dest=stage)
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
    test = commands.add_parser('look')
    test.add_argument('size', type=int)
    test.add_argument('ss', type=int)
    test.add_argument('out', type=Path)
    args = parser.parse_args()
    if args.command == 'stats':
        check(M.build())
    elif args.command == 'greybox':
        greybox(args.out)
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

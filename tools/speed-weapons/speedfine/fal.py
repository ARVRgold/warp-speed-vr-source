"""Build, review and install the WICKER skin (FAL) for Warp Speed.

    cd ~/ashfall/speed/tools/speed-weapons; PY=/home/you/miniconda3/envs/gunskins/bin/python
    $PY -m speedfine.fal stats | greybox OUT | look 2048 1 OUT | final | evidence | verify
"""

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

from . import common as C, fal_datums as D, fal_model as M
from .mk18 import ghost_edges
from .px4 import _plane_cut, feed_axis

PROFILE, KEY, LABEL = 'fal', 'wicker', 'WICKER'
OLD, OLD_LABEL = 'meridian', 'MERIDIAN'
CAMPAIGN = Path('/home/you/ashfall/campaign/speed/weapons/fal')
WORK, EVIDENCE = CAMPAIGN / 'work', CAMPAIGN / 'evidence'
DEST = Path(C.DEST)
SUFFIXES = dict(file='.skinbin', albedo='-albedo.png', surface='-surface.png',
                astc='.r26t', proxy='-proxy.r26t')
BG = (.28, .30, .34)
CENTER = (0, -20, 196)
HALF = 600
COLORS = dict(rec=(.40,.41,.43), rec_in=(.12,.12,.13), cavity=(.03,.03,.03), panel=(.60,.58,.52), steel=(.30,.31,.33),
              wood=(.36,.24,.16), wood_end=(.28,.19,.13), straw=(.72,.60,.36), brass=(.63,.53,.31), barrel=(.22,.22,.24),
              magazine=(.34,.35,.37), magbase=(.30,.30,.31), follower=(.3,.3,.3), copper=(.72,.42,.28),
              carrier=(.58,.58,.60), carrier_dark=(.3,.3,.3), handle=(.62,.50,.30),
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
        size = (2200, 560) if horizontal else (2200, 1000)
        cam = C.Ortho(side, target, HALF, size)
        save(render(charts, shader, camera=cam), out, f'{tag}-{side}')
    for name, pose in (
        ('34', ((1050, 320, 620), (0, -10, 230), 42)),
        ('34-rear-left', ((-800, 300, -450), (0, -10, 170), 40)),
        ('shooter', ((-120, 230, -560), (0, 50, 160), 42)),
    ):
        save(render(charts, shader, pose=pose), out, f'{tag}-{name}')
    for name, direction, target, half, size in (
        ('right-relief', 'right', (0, 40, 66), 160, (1700, 560)),
        ('left-relief', 'left', (0, 40, 66), 160, (1700, 560)),
        ('magazine', 'right', (0, -45, M.MAG_Z), 92, (820, 1200)),
        ('left-magazine', 'left', (0, -45, M.MAG_Z), 92, (820, 1200)),
        ('grip', 'right', (0, -45, 10), 100, (1100, 1100)),
        ('stock', 'right', (0, -10, -225), 150, (1600, 1150)),
        ('handguard', 'right', (0, 45, 380), 160, (1700, 700)),
        ('muzzle', 'right', (0, 55, 640), 130, (1600, 700)),
    ):
        cam = C.Ortho(direction, target, half, size)
        save(render(charts, shader, camera=cam), out, f'{tag}-{name}')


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
            cam = C.Ortho(side, (0, 20, 90), 230, (960, 560))
            tiles.append(C.caption(render(current, shader, camera=cam), f'{title} · {side}'))
    offset = offer_position(charts) - D.MAG_HOME
    offered = body + C.moved(mag, {M.MAG}, *offset[[2, 1, 0]])
    cam = C.Ortho('left', (0, -200, 140), 440, (960, 560))
    pose = ((260, -10, 0), (0, -40, M.MAG_Z), 45)
    tiles.extend([
        C.caption(render(offered, shader, camera=cam), 'Game magazine offer'),
        C.caption(render(mag, shader, pose=pose, size=(960, 560)), 'Loose magazine'),
    ])
    save(C.grid_sheet(tiles, 2, title=f'{LABEL} · reload states'), out, f'{tag}-reload-states')


def greybox(out):
    charts = M.build()
    source = C.source_charts(PROFILE)
    for side in ('right', 'left', 'top', 'bottom', 'front', 'rear'):
        end = side in ('front', 'rear')
        target = (0, -10, 0) if end else (0, -20, CENTER[2])
        cam = C.Ortho(side, target, 150 if end else 620, (1040, 1390) if end else (2300, 1150))
        img = render(charts, None, camera=cam)
        pixels = np.asarray(img).copy()
        pixels[ghost_edges(cam, source, cam.size) > 0] = (0, 230, 255)
        img = Image.fromarray(pixels)
        C.overlay_datums(img, cam, D.datum_list(), grid=25 if end else 50)
        save(img, out, f'gb-datums-{side}', f'{side} · cyan source silhouette')
    views(charts, None, out, 'gb')
    reload_views(charts, None, out, 'gb')
    old, shader = C.installed_skin(PROFILE, OLD)
    cam = C.Ortho('right', CENTER, HALF, (1500, 700))
    tiles = [C.caption(render(cs, sh, camera=cam), name) for name, cs, sh in
             ((LABEL, charts, None), ('Source art', source, None), (OLD_LABEL, old, shader))]
    save(C.grid_sheet(tiles, 1, title='FAL · side silhouettes at equal scale'), out, 'gb-compare')
    check(charts)


def mag_points(charts):
    mag = [c for c in charts if c.part == M.MAG]
    xyz = points(mag)
    if not isinstance(mag[0], C.RawChart):
        xyz = np.vstack([xyz, M.slot_anchors(charts)[('fal', 1)]])
    return mag, xyz


def check(charts):
    count = sum(len(c.T) for c in charts)
    assert 0 < count <= 50_000
    assert all(np.isfinite(c.P).all() and np.isfinite(c.N).all() for c in charts)
    print(f'{count:,} triangles')
    for slot in (M.BODY, M.MAG, M.BOLT):
        vertices = points(charts, slot)
        print(f'{slot} · {sum(len(c.T) for c in charts if c.part == slot):,} triangles · '
              f'{vertices.min(0).round(3)} to {vertices.max(0).round(3)}')
    mag, xyz = mag_points(charts)
    center = (xyz.min(0) + xyz.max(0)) / 2
    assert np.linalg.norm(center-D.MAG_HOME) < .03, center
    axis = feed_axis(mag)
    assert np.allclose(axis, (0, -1, 0), atol=.001), axis
    print(f'Magazine bounds centre {center.round(4)} mm (home {np.round(D.MAG_HOME, 4)}) · down axis {axis.round(6)}')
    margins = []
    for y in (-6, -2, 4, 10, 18, 26, 36):
        p = _plane_cut(charts, 1, y, {M.MAG})
        b = _plane_cut(charts, 1, y, {M.BODY})
        corner = np.abs(p[:, [0, 2]] - (M.MAG_X, M.MAG_Z)) - (M.WELL_HW - 4, M.WELL_HD - 4)
        clearance = 4 - (np.linalg.norm(np.maximum(corner, 0), axis=1) + np.minimum(corner.max(axis=1), 0)).max()
        margins.append(clearance)
        for ax, a, bound in ((0, 0, M.WELL_HW), (2, M.MAG_Z, M.WELL_HD)):
            for side in (-1, 1):
                assert np.min(np.abs(b[:, ax]-(a+side*bound))) < .5, (y, ax, side)
    assert min(margins) > 2, margins
    print(f'Magazine well · {min(margins):.2f} model mm minimum rounded-section clearance at seven slices')
    bolt = points(charts, M.BOLT)
    stem = bolt[(bolt[:, 1] > M.REC_TOP - 4) & (bolt[:, 1] < 84.5) & (np.abs(bolt[:, 0]) < M.STEM_HALF[0] + .1)]
    carrier = bolt[bolt[:, 1] < 70]
    for travel in (0, D.CYCLE, D.MAX_TRAVEL):
        z = stem[:, 2] - travel
        assert M.SLOT[0] + 2 < z.min() < z.max() < M.SLOT[1] - 2, (travel, z.min(), z.max())
        cz = carrier[:, 2] - travel
        assert M.REC_Z[0] < cz.min() and cz.max() < M.REC_Z[1], travel
        grab = np.asarray(D.CHARGING) - (0, 0, travel)
        knob = bolt[bolt[:, 1] > 80].mean(0) - (0, 0, travel)
        assert D.reach_ok(knob, grab, D.CHARGE_REACH)
        print(f'Rack {travel:g} · stem Z {z.min():.2f} to {z.max():.2f} in slot {M.SLOT[:2]} · carrier Z {cz.min():.1f} to {cz.max():.1f}'
              f' · handle {np.linalg.norm(knob - grab):.1f} mm from the grab')
    source = C.source_charts(PROFILE)
    offered = offer_position(charts)
    assert np.linalg.norm(offered-offer_position(source)) < 1.0, (offered, offer_position(source))
    for hand in (0, 1):
        approach = np.array([(2*hand-1)*32., -12., -4.])
        hand_at_offer = offered + approach
        corrected_offer = hand_at_offer - (offered - D.OFFER)
        hand_at_seat = np.asarray(D.INSERT) + approach
        assert D.reach_ok(corrected_offer, D.OFFER, D.OFFER_REACH)
        assert D.reach_ok(hand_at_seat, D.INSERT, D.INSERT_REACH + D.SEAT_ALLOWANCE)
        assert hand_at_seat[1] - corrected_offer[1] >= D.INSERT_RISE
        for travel in (0, D.CYCLE, D.MAX_TRAVEL):
            assert D.reach_ok(np.asarray(D.CHARGING) + (approach[0] * .5, 10, -travel), D.CHARGING, D.CHARGE_REACH)
    print(f'Both hands · offer, seat and rack reach pass · offer Y {offered[1]:.2f} (source {offer_position(source)[1]:.2f})')
    grip_slice = _plane_cut(charts, 1, D.GLOVE[1], {M.BODY})
    near = grip_slice[(grip_slice[:, 2] < 60) & (grip_slice[:, 2] > -100)]
    assert near[:, 2].min() < D.GLOVE[2] < near[:, 2].max()
    print(f'Firing glove Z {D.GLOVE[2]} inside the grip slice Z {near[:, 2].min():.1f} to {near[:, 2].max():.1f}')
    hg = _plane_cut(charts, 2, D.SUPPORT[2], {M.BODY})
    hg = hg[np.abs(hg[:, 0]) < 30]
    assert hg[:, 1].min() < D.SUPPORT[1] < hg[:, 1].max()
    print(f'Support Y {D.SUPPORT[1]} inside the handguard section Y {hg[:, 1].min():.1f} to {hg[:, 1].max():.1f}, '
          f'X {hg[:, 0].min():.1f} to {hg[:, 0].max():.1f}')
    cut = _plane_cut(charts, 0, 0., {M.BODY, M.BOLT})
    lane = cut[(cut[:, 2] > D.REAR_SIGHT[2]) & (cut[:, 2] < D.FRONT_SIGHT[2])]
    assert np.all(lane[:, 1] < D.sight_y(lane[:, 2]) - 30)
    muzzle = np.asarray(D.MUZZLE)
    p = points(charts)
    crown = p[abs(p[:, 2] - muzzle[2]) < .02]
    assert p[:, 2].max() < muzzle[2] + .02 and len(crown)
    assert np.linalg.norm((crown.max(0)+crown.min(0))/2-muzzle) < .12
    body = points(charts, M.BODY)
    print(f'Sight lane clear by {np.min(D.sight_y(lane[:, 2]) - lane[:, 1]):.1f} mm · muzzle crown centred · body bottom Y {body[:, 1].min():.2f}')


def bake_maps(size, ss):
    from . import fal_paint as paint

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
    width, height = 2200, 1000
    span = np.ptp(points(charts)[:, 2])
    frames = {side: render(charts, shader, camera=C.Ortho(side, CENTER, HALF, (width, height))) for side in ('right', 'left')}
    tiles = []
    for meters in (1.5, 3.0, 6.0):
        for side in ('right', 'left'):
            px = 50 * np.degrees(np.arctan(span * D.SCALE / (2000 * meters)))
            ratio = px / (width * span / (2 * HALF))
            sample = frames[side].resize((round(width*ratio), round(height*ratio)), Image.Resampling.LANCZOS)
            canvas = Image.new('RGB', (1120, 540), tuple(int(c*255) for c in BG))
            canvas.paste(sample, ((canvas.width-sample.width)//2, (canvas.height-sample.height)//2))
            C.caption(canvas, f'{side} · {meters:g} m · {px:.0f} px', 17)
            tiles.append(canvas)
    save(C.grid_sheet(tiles, 2, title='Quest 3 distance estimate · 25 px/degree · sampled pixels shown 1:1'),
         out, f'{tag}-distance')


def comparisons(charts, shader, out):
    old, old_sh = C.installed_skin(PROFILE, OLD)
    reference, ref_sh = C.installed_skin('dt11', 'heirloom')
    rows = [
        (LABEL, charts, shader, D.SCALE, (0, 30, 70)),
        (OLD_LABEL, old, old_sh, D.SCALE, (0, 30, 70)),
        ('DT-11 HEIRLOOM', reference, ref_sh, 1.6, (0, 14, 81)),
    ]
    half = max(np.ptp(points(cs)[:, 2])*scale/2 for _, cs, _, scale, _ in rows)*1.065
    whole, detail = [], []
    for name, cs, sh, scale, target in rows:
        p = points(cs)
        center = (p.min(0)+p.max(0))/2
        cam = C.Ortho('right', center, half/scale, (2000, 560))
        whole.append(C.caption(render(cs, sh, camera=cam), name))
        cam = C.Ortho('right', target, 144/scale, (1450, 720))
        detail.append(C.caption(render(cs, sh, camera=cam), name))
    save(C.grid_sheet(whole, 1, title='Whole profiles · same lighting and world scale'), out, 'compare-side')
    save(C.grid_sheet(detail, 1, title='Receiver details · same lighting and world scale'), out, 'compare-closeups')
    tiles = []
    for side in ('right', 'left'):
        for name, cs, sh, _, _ in rows[:2]:
            cam = C.Ortho(side, CENTER, HALF, (1300, 620))
            tiles.append(C.caption(render(cs, sh, camera=cam), f'{name} · {side}'))
    save(C.grid_sheet(tiles, 2, title='FAL defaults · same lighting and world scale'), out, 'compare-meridian')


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
    assert any(s['id'] == OLD for s in row((dest / 'index.json').read_bytes())['skins'][1:])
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
    """Publish the staged files and replace only the fal row of the shared index (every other byte kept)."""
    index = DEST / 'index.json'
    assets = [entry[field] + suffix for field in SUFFIXES for suffix in ('', '.meta')]
    with open(C.INDEX_LOCK, 'w') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        original = index.read_bytes()
        text = original.decode()
        before = row(original)
        expected = dict(before, skins=[entry]+[s for s in before['skins'] if s['id'] != KEY])
        updated = C._replace_row(text, PROFILE, expected).encode()
        assert C._replace_row(updated.decode(), PROFILE, before).encode() == original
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
        temp = DEST / 'index.json.wicker.tmp'
        temp.write_bytes(updated)
        os.replace(temp, index)
        assert index.read_bytes() == updated and row(index.read_bytes()) == expected
        print(f'Index backup and exact byte verification · {copy}')


def final():
    ch, maps = bake_maps(2048, 2)
    check(ch)
    with TemporaryDirectory(dir=WORK, prefix='staged-wicker-') as folder:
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

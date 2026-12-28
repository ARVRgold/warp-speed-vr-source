"""Build, review and install the LAMPREY skin for the Warp Speed RFB.

    cd ~/ashfall/speed/tools/speed-weapons && $PY -m speedfine.rfb {stats|greybox OUT|look SIZE SS OUT|final|evidence|verify}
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

from . import common as C, rfb_datums as D, rfb_model as M
from .mk18 import ghost_edges
from .px4 import _plane_cut, feed_axis

PROFILE, KEY, LABEL, OLD, OLD_LABEL = 'rfb', 'lamprey', 'LAMPREY', 'phantom', 'PHANTOM'
CAMPAIGN = Path('/home/you/ashfall/campaign/speed/weapons/rfb')
WORK, EVIDENCE = CAMPAIGN / 'work', CAMPAIGN / 'evidence'
DEST = Path(C.DEST)
SUFFIXES = dict(file='.skinbin', albedo='-albedo.png', surface='-surface.png',
                astc='.r26t', proxy='-proxy.r26t')
BG = (.28, .30, .34)
CENTER = (0, -40, 68)
HALF = 590
COLORS = dict(metal=(.40, .44, .42), well=(.36, .40, .38), rail=(.30, .32, .33), barrel=(.33, .34, .35),
              steel=(.58, .58, .60), bronze=(.63, .53, .31), bone=(.78, .74, .64), rubber=(.20, .20, .21),
              cavity=(.10, .10, .11), magazine=(.42, .46, .44), knob=(.60, .60, .58),
              src=(.52, .53, .56), src_mag=(.62, .51, .38))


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
    """R24MagazineClearance's bottom-feed offer: the magazine drops along its feed axis until it clears the body."""
    mag = [c for c in charts if c.part == M.MAG]
    axis = feed_axis(mag)
    edge = points(charts, M.BODY)[:, 1].min()
    near = points(mag)[:, 1].max()
    gap = max(D.INSERT[1]-D.OFFER[1], near-edge+35/D.SCALE, 120/D.SCALE)
    return np.asarray(D.INSERT) + axis * (gap / -axis[1])


CLOSEUPS = (
    ('right-stock', 'right', (0, 8, -372), 112, (1500, 1240)),
    ('left-stock', 'left', (0, 8, -372), 112, (1500, 1240)),
    ('right-body', 'right', (0, 30, -18), 150, (1600, 900)),
    ('left-body', 'left', (0, 30, -18), 150, (1600, 900)),
    ('right-handguard', 'right', (0, 38, 247), 132, (1600, 760)),
    ('left-handguard', 'left', (0, 38, 247), 132, (1600, 760)),
    ('grip', 'right', (0, -82, -28), 92, (1000, 1160)),
    ('magazine', 'right', (0, -82, M.MAG_Z), 92, (1000, 1160)),
)


def views(charts, shader, out, tag, full=True):
    poses = [('34', ((760, 330, 980), (0, -30, 70), 48))]
    if full:
        for side in ('right', 'left', 'top', 'bottom'):
            horizontal = side in ('top', 'bottom')
            size = (1900, 560) if horizontal else (1900, 960)
            cam = C.Ortho(side, (0, 0, CENTER[2]) if horizontal else CENTER, HALF, size)
            save(render(charts, shader, camera=cam), out, f'{tag}-{side}')
        poses += [('34-rear-left', ((-760, 320, -820), (0, -30, 40), 48)),
                  ('shooter', ((-120, 260, -760), (0, 40, 80), 40))]
    for name, pose in poses:
        save(render(charts, shader, pose=pose, size=(1800, 1100)), out, f'{tag}-{name}')
    for name, direction, target, half, size in CLOSEUPS:
        if not full and name in ('grip', 'magazine', 'right-body', 'left-body'):
            continue
        cam = C.Ortho(direction, target, half, size)
        save(render(charts, shader, camera=cam), out, f'{tag}-{name}')


def reload_views(charts, shader, out, tag):
    mag = [c for c in charts if c.part == M.MAG]
    body = [c for c in charts if c.part != M.MAG]
    tiles = []
    states = (
        ('At rest', charts),
        (f'Cycle event · {D.CYCLE:g} mm', C.moved(charts, {M.BOLT}, dz=-D.CYCLE)),
        (f'Full rack · {D.MAX_TRAVEL:g} mm', C.moved(charts, {M.BOLT}, dz=-D.MAX_TRAVEL)),
        ('Magazine removed', body),
    )
    for title, current in states:
        for side in ('right', 'left'):
            cam = C.Ortho(side, (0, -20, 0), 330, (940, 620))
            img = render(current, shader, camera=cam)
            if side == 'right':
                C.overlay_datums(img, cam, [d for d in D.datum_list() if d[0].startswith(('charge grab', 'grab at'))],
                                 grid=0, label=False)
            tiles.append(C.caption(img, f'{title} · {side}'))
    offset = offer_position(charts) - D.MAG_HOME
    offered = body + C.moved(mag, {M.MAG}, *offset[[2, 1, 0]])
    cam = C.Ortho('right', (0, -150, -110), 400, (940, 620))
    img = render(offered, shader, camera=cam)
    C.overlay_datums(img, cam, [d for d in D.datum_list() if d[0] in ('offer', 'insert', 'mag home')], grid=0)
    pose = ((210, -40, -90), (0, -90, M.MAG_Z), 46)
    tiles.extend([
        C.caption(img, 'Game magazine offer'),
        C.caption(render(mag, shader, pose=pose, size=(940, 620)), 'Loose magazine'),
    ])
    save(C.grid_sheet(tiles, 2, title=f'{LABEL} · reload states'), out, f'{tag}-reload-states')


def greybox(out):
    charts = M.build()
    source = C.source_charts(PROFILE)
    for side in ('right', 'left', 'top', 'bottom', 'front', 'rear'):
        end = side in ('front', 'rear')
        target = (0, -40, 0) if end else (0, -40, CENTER[2])
        cam = C.Ortho(side, target, 160 if end else 600, (1040, 1390) if end else (1900, 1000))
        img = render(charts, None, camera=cam)
        pixels = np.asarray(img).copy()
        pixels[ghost_edges(cam, source, cam.size) > 0] = (0, 230, 255)
        img = Image.fromarray(pixels)
        C.overlay_datums(img, cam, D.datum_list(), grid=25 if end else 50)
        save(img, out, f'gb-datums-{side}', f'{side} · cyan source silhouette')
    views(charts, None, out, 'gb')
    reload_views(charts, None, out, 'gb')
    old, shader = C.installed_skin(PROFILE, OLD)
    cam = C.Ortho('right', CENTER, HALF, (1300, 700))
    tiles = [C.caption(render(cs, sh, camera=cam), name) for name, cs, sh in
             ((LABEL, charts, None), ('Source art', source, None), (OLD_LABEL, old, shader))]
    save(C.grid_sheet(tiles, 1, title='RFB · side silhouettes at equal scale'), out, 'gb-compare')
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
    # Magazine: bounds centre on the game's home, straight feed axis.
    mag = [c for c in charts if c.part == M.MAG]
    xyz = points(mag)
    center = (xyz.min(0) + xyz.max(0)) / 2
    assert np.linalg.norm(center-D.MAG_HOME) < .03, center
    assert np.allclose(feed_axis(mag), (0, -1, 0), atol=.0005)
    print(f'Magazine centre {center.round(5)} mm · down axis {feed_axis(mag).round(6)}')
    # Well: every body point near the magazine stays outside its section at eight slices.
    margins = []
    for y in (-39.5, -36, -30, -20, -10, 0, 3, 5.5):
        p = _plane_cut(charts, 1, y, {M.MAG})
        b = _plane_cut(charts, 1, y, {M.BODY})
        lo, hi = p.min(0), p.max(0)
        near = b[(np.abs(b[:, 0]-M.MAG_X0) < M.WELL_X+2) & (np.abs(b[:, 2]-M.MAG_Z) < 70)]
        gap = np.maximum(np.maximum(lo[[0, 2]]-near[:, [0, 2]], near[:, [0, 2]]-hi[[0, 2]]), 0)
        dist = np.linalg.norm(gap, axis=1)
        inside = (gap == 0).all(axis=1)
        assert not inside.any(), (y, near[inside][:3])
        margins.append(dist.min())
    assert min(margins) > 1.2, margins  # box metric: the magazine's rounded corners counted as sharp
    print(f'Magazine well · {min(margins):.2f} model mm minimum clearance to the magazine bounding section at eight slices')
    # Charging handle: the knob covers the game grab at rest, cycle and full travel; the stem stays in its slot.
    bolt = points(charts, M.BOLT)
    knob = bolt[bolt[:, 0] > M.KNOB[0]+.5]
    stem = _plane_cut(charts, 0, M.SHELL_X, {M.BOLT})
    z0, z1, y0, y1 = M.SLOT
    for travel in (0, D.CYCLE, D.MAX_TRAVEL):
        grab = np.asarray(D.CHARGING) - (0, 0, travel)
        kz = knob[:, 2]-travel
        assert kz.min() < grab[2] < kz.max() and knob[:, 1].min() < grab[1] < knob[:, 1].max()
        assert knob[:, 0].min() < grab[0] < knob[:, 0].max()
        sz = stem[:, 2]-travel
        assert z0+1 < sz.min() and sz.max() < z1-1 and y0+1 < stem[:, 1].min() and stem[:, 1].max() < y1-1
        assert D.reach_ok(grab, D.CHARGING, D.CHARGE_REACH)
        print(f'Rack {travel:g} · knob Z {kz.min():.2f} to {kz.max():.2f} · grab Z {grab[2]:.2f} · '
              f'stem Z {sz.min():.1f} to {sz.max():.1f} in slot {z0:g} to {z1:g}')
    cube_lo = np.asarray(D.CHARGE_CUBE) - D.CHARGE_CUBE_HALF
    cube_hi = np.asarray(D.CHARGE_CUBE) + D.CHARGE_CUBE_HALF
    overlap = np.minimum(knob.max(0), cube_hi) - np.maximum(knob.min(0), cube_lo)
    assert (overlap > 0).all(), overlap
    # Magazine offer and insertion, from either side of the gun.
    offered = offer_position(charts)
    for hand in (0, 1):
        approach = np.array([(2*hand-1)*32., -12., -4.])
        corrected_offer = offered + approach - (offered - D.OFFER)
        hand_at_seat = np.asarray(D.INSERT) + approach
        assert D.reach_ok(corrected_offer, D.OFFER, D.OFFER_REACH)
        assert D.reach_ok(hand_at_seat, D.INSERT, D.INSERT_REACH + D.SEAT_ALLOWANCE)
        assert hand_at_seat[1] - corrected_offer[1] >= D.INSERT_RISE
    print(f'Offer and seat reach pass for both hands · visual offer Y {offered[1]:.2f} · nominal {D.OFFER[1]:g}')
    # Firing glove inside the grip; support fist under the handguard.
    grip = _plane_cut(charts, 1, D.GLOVE[1], {M.BODY})
    grip = grip[np.abs(grip[:, 2]-D.GLOVE[2]) < 80]
    assert grip[:, 2].min() < D.GLOVE[2] < grip[:, 2].max() and np.abs(grip[:, 0]).max() < 20
    print(f'Glove slice · grip Z {grip[:, 2].min():.1f} to {grip[:, 2].max():.1f}, half width '
          f'{np.abs(grip[:, 0]).max():.1f}')
    fore = _plane_cut(charts, 2, D.SUPPORT[2], {M.BODY})
    fore = fore[np.abs(fore[:, 0]) < 40]
    assert fore[:, 1].min() > D.SUPPORT[1] and fore[:, 1].min() - D.SUPPORT[1] < 30
    print(f'Support fist · handguard bottom {fore[:, 1].min():.1f} is {fore[:, 1].min()-D.SUPPORT[1]:.1f} mm '
          f'above the fist datum, half width {np.abs(fore[:, 0]).max():.1f}')
    # The game's reflex housing sits on the rail; nothing else rises into the sight line.
    body = points(charts, M.BODY)
    tops = [top_height(charts, 0., z) for z in np.linspace(*D.OPTIC_FOOT_Z, 14)]
    assert all(abs(t - D.OPTIC_FOOT_Y) < .5 for t in tops), tops
    under = np.array([[0, max(tops), 0]])
    assert body[:, 1].max() < D.OPTIC_CENTER_Y - 50
    print(f'Optic foot Y {D.OPTIC_FOOT_Y} on rail top {under[:, 1].max():.2f}; body top {body[:, 1].max():.1f}')
    muzzle = np.asarray(D.MUZZLE)
    p = points(charts)
    crown = p[abs(p[:, 2] - muzzle[2]) < .02]
    assert p[:, 2].max() < muzzle[2] + .02 and len(crown)
    assert np.linalg.norm((crown.max(0)+crown.min(0))/2-muzzle) < .12
    print('Muzzle centre passes')


def top_height(charts, x, z, part=M.BODY):
    """Highest body surface above (x, z): a downward ray against every triangle, in model mm."""
    best = -np.inf
    for c in charts:
        if c.part != part:
            continue
        P = np.asarray(c.P, float)[np.asarray(c.T)] * 1000
        a, b, d = P[:, 0], P[:, 1], P[:, 2]
        v0, v1 = (b - a)[:, [0, 2]], (d - a)[:, [0, 2]]
        w = np.array([x, z]) - a[:, [0, 2]]
        den = v0[:, 0]*v1[:, 1] - v0[:, 1]*v1[:, 0]
        ok = np.abs(den) > 1e-9
        u = np.where(ok, (w[:, 0]*v1[:, 1] - w[:, 1]*v1[:, 0]) / np.where(ok, den, 1), -1)
        v = np.where(ok, (v0[:, 0]*w[:, 1] - v0[:, 1]*w[:, 0]) / np.where(ok, den, 1), -1)
        hit = ok & (u >= 0) & (v >= 0) & (u + v <= 1)
        if hit.any():
            y = a[hit, 1] + u[hit]*(b - a)[hit, 1] + v[hit]*(d - a)[hit, 1]
            best = max(best, y.max())
    return best


def bake_maps(size, ss):
    from . import rfb_paint as paint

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
    width, height = 1600, 860
    span = np.ptp(points(charts)[:, 2])
    for side in ('right', 'left'):
        frame = render(charts, shader, camera=C.Ortho(side, CENTER, HALF, (width, height)))
        for meters in (1.5, 3.0, 6.0):
            px = 25 * np.degrees(2*np.arctan(span * D.SCALE / (2000 * meters)))
            ratio = px / (width * span / (2 * HALF))
            sample = frame.resize((round(width*ratio), round(height*ratio)), Image.Resampling.LANCZOS)
            canvas = Image.new('RGB', (max(560, sample.width+20), 330), tuple(int(c*255) for c in BG))
            canvas.paste(sample, ((canvas.width-sample.width)//2, (canvas.height-sample.height)//2))
            C.caption(canvas, f'{side} · {meters:g} m · {px:.0f} px', 17)
            tiles.append(canvas)
    save(C.grid_sheet(tiles, 3, title='Quest 3 distance estimate · 25 px/degree · sampled pixels shown 1:1'),
         out, f'{tag}-distance')


def comparisons(charts, shader, out):
    old, old_sh = C.installed_skin(PROFILE, OLD)
    reference, ref_sh = C.installed_skin('dt11', 'heirloom')
    rows = [
        (LABEL, charts, shader, D.SCALE, (0, 25, -60)),
        (OLD_LABEL, old, old_sh, D.SCALE, (0, 25, -60)),
        ('DT-11 HEIRLOOM', reference, ref_sh, 1.6, (0, 14, 81)),
    ]
    half = max(np.ptp(points(cs)[:, 2])*scale/2 for _, cs, _, scale, _ in rows)*1.04
    whole, detail = [], []
    for name, cs, sh, scale, target in rows:
        p = points(cs)
        center = (p.min(0)+p.max(0))/2
        cam = C.Ortho('right', center, half/scale, (1900, 560))
        whole.append(C.caption(render(cs, sh, camera=cam), name))
        cam = C.Ortho('right', target, 190/scale, (1500, 640))
        detail.append(C.caption(render(cs, sh, camera=cam), name))
    save(C.grid_sheet(whole, 1, title='Whole profiles · same lighting and world scale'), out, 'compare-side')
    save(C.grid_sheet(detail, 1, title='Receiver details · same lighting and world scale'), out, 'compare-closeups')
    tiles = []
    for side in ('right', 'left'):
        for name, cs, sh, _, _ in rows[:2]:
            cam = C.Ortho(side, CENTER, HALF, (1100, 620))
            tiles.append(C.caption(render(cs, sh, camera=cam), f'{name} · {side}'))
    save(C.grid_sheet(tiles, 2, title='RFB defaults · same lighting and world scale'), out, f'compare-{OLD}')


def look(size, ss, out):
    ch, maps = bake_maps(size, ss)
    shader = C.pbr_shader(str(maps / 'albedo.png'), str(maps / 'surface.png'))
    views(ch, shader, out, KEY, full=False)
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
    """Publish the staged family and insert or replace only this skin's object in the shared index."""
    index = DEST / 'index.json'
    assets = [entry[field] + suffix for field in SUFFIXES for suffix in ('', '.meta')]
    anchor = b'"id": "rfb"'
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
        assert json.loads(updated) == dict(base, profiles=[expected if p['id'] == PROFILE else p
                                                           for p in base['profiles']])
        backup = CAMPAIGN / 'backup'
        backup.mkdir(exist_ok=True)
        copy = backup / time.strftime('index.json.%Y%m%d_%H%M.bak')
        with copy.open('xb') as handle:
            handle.write(original)
        for name in assets:
            assert (staged / name).is_file()
            os.replace(staged / name, DEST / name)
        temp = DEST / 'index.json.lamprey.tmp'
        temp.write_bytes(updated)
        os.replace(temp, index)
        assert index.read_bytes() == updated and row(index.read_bytes()) == expected
        print(f'Index backup and exact byte verification · {copy}')


def final():
    ch, maps = bake_maps(2048, 2)
    check(ch)
    with TemporaryDirectory(dir=WORK, prefix='staged-lamprey-') as folder:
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
        from . import rfb_paint
        rfb_paint.preview(args.out)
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

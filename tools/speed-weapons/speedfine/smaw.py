"""Build, review and install the HELLMOUTH skin for the Warp Speed SMAW.

    cd ~/ashfall/speed/tools/speed-weapons && $PY -m speedfine.smaw {stats|greybox OUT|look SIZE SS OUT|final|evidence|verify}
"""

import argparse
import hashlib
import json
import shutil
import time
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
from PIL import Image

from . import common as C, smaw_datums as D, smaw_model as M
from .mk18 import ghost_edges
from .px4 import _plane_cut

PROFILE, KEY, LABEL = 'smaw', 'hellmouth', 'HELLMOUTH'
OLD = 'plague'
CAMPAIGN = Path('/home/you/ashfall/campaign/speed/weapons/smaw')
WORK, EVIDENCE = CAMPAIGN / 'work', CAMPAIGN / 'evidence'
DEST = Path(C.DEST)
SUFFIXES = dict(file='.skinbin', albedo='-albedo.png', surface='-surface.png', astc='.r26t', proxy='-proxy.r26t')
BG = (.28, .30, .34)
CENTER = (0, 5, 400)
HALF = 470
KEYC = (1., 0., 1.)
COLORS = dict(tube=(.36, .36, .38), band=(.50, .47, .44), venturi=(.40, .40, .42), head=(.44, .42, .40), lip=(.62, .40, .30),
              fang=(.82, .80, .74), gullet=(.75, .35, .15), throat=(.95, .62, .25), chain=(.55, .52, .48),
              housing=(.40, .41, .43), iron=(.30, .30, .32), steel=(.58, .58, .60), rest=(.38, .37, .36),
              grip=(.42, .30, .25), spotter=(.44, .45, .47), sight=(.40, .40, .42), glass=(.15, .2, .25),
              soot=(.1, .1, .1), **{'venturi-in': (.2, .2, .2)}, src=(.52, .53, .56), src_mag=(.62, .51, .38))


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


def points(charts):
    return np.vstack([c.P for c in charts]) * 1000


def rocket(dz=0.0):
    """The game's offered rocket (smaw-round, round scale 1, a child of the model) at the offer point moved dz."""
    out = C.source_charts('smaw-round')
    for c in out:
        c.P = c.P + (np.asarray(D.OFFER) + (0, 0, dz)) * .001; c.material = 'src'
    return out


def with_rocket(charts, shader, rk, camera=None, pose=None, size=(1536, 1080)):
    """Painted gun with the flat-shaded game rocket composited in, depth-correct (one flat pass decides coverage)."""
    base = render(charts, shader, camera=camera, pose=pose, size=size)
    if shader is None:
        return render(list(charts) + rk, None, camera=camera, pose=pose, size=size)
    cols = dict(COLORS, raw=KEYC, src=(.30, .55, .55))
    kw = dict(background=KEYC, supersample=2, mode='material', colors=cols, cull=False)
    flat = camera.render(list(charts) + rk, **kw) if camera else C.persp(list(charts) + rk, pose[0], pose[1], size=size, fov=pose[2], **kw)
    a = np.asarray(flat).astype(int); b = np.asarray(base).copy()
    m = (a[..., 1] > a[..., 0] + 12) & (a[..., 2] > a[..., 0] + 12)      # teal rocket pixels only (gun and background are magenta)
    b[m] = a[m]
    return Image.fromarray(b)


SHOTS = (
    ('34', ((760, 330, 1420), (0, 30, 470), 40)),
    ('34-rear-left', ((-820, 330, -520), (0, 20, 380), 40)),
    ('shooter', ((-170, 260, -330), (0, 70, 520), 44)),
    ('maw', ((210, 150, 1330), (0, 45, 800), 30)),
    ('head-34', ((420, 210, 1120), (0, 40, 740), 30)),
)


def views(charts, shader, out, tag):
    for side in ('right', 'left', 'top', 'bottom'):
        horizontal = side in ('top', 'bottom')
        target = (0, 0, CENTER[2]) if horizontal else CENTER
        size = (1800, 560) if horizontal else (1800, 900)
        save(render(charts, shader, camera=C.Ortho(side, target, HALF, size)), out, f'{tag}-{side}')
    for name, pose in SHOTS:
        save(render(charts, shader, pose=pose), out, f'{tag}-{name}')
    for name, direction, target, half, size in (
        ('right-relief', 'right', (0, 50, 380), 280, (1800, 760)),
        ('left-relief', 'left', (0, 50, 380), 280, (1800, 760)),
        ('right-head', 'right', (0, 40, 740), 130, (1300, 1000)),
        ('grip', 'right', (0, -40, 540), 110, (1100, 1000)),
    ):
        save(render(charts, shader, camera=C.Ortho(direction, target, half, size)), out, f'{tag}-{name}')


def reload_views(charts, shader, out, tag):
    tiles = []
    pose = ((520, 200, 1400), (0, 30, 820), 34)
    for title, dz in (('Loaded · at rest', None), ('Empty · game rocket at the offer point', 0.0),
                      ('Push-in · rocket 85 mm into the jaw', -85.0), ('Empty · rear offer point', D.REAR_OFFER[2] - D.OFFER[2])):
        rk = [] if dz is None else rocket(dz)
        cam = C.Ortho('right', (0, 30, 790), 260, (920, 640))
        tiles.append(C.caption(with_rocket(charts, shader, rk, camera=cam), f'{title} · right'))
        tiles.append(C.caption(with_rocket(charts, shader, rk, pose=pose, size=(920, 640)), f'{title} · 3/4'))
    cam = C.Ortho('front', (0, 30, 0), 150, (920, 640))
    tiles.append(C.caption(with_rocket(charts, shader, rocket(0.0), camera=cam), 'Front · rocket in the mouth, fangs clear'))
    tiles.append(C.caption(render(charts, shader, camera=cam), 'Front · empty jaw'))
    save(C.grid_sheet(tiles, 2, title='HELLMOUTH · reload states (game rocket flat-shaded teal)'), out, f'{tag}-reload-states')


def greybox(out):
    charts = M.build()
    source = C.source_charts(PROFILE)
    for side in ('right', 'left', 'top', 'bottom', 'front', 'rear'):
        end = side in ('front', 'rear')
        target = (0, 0, 0) if end else (0, 0, CENTER[2])
        cam = C.Ortho(side, target, 170 if end else 480, (1000, 1000) if end else (1800, 900))
        img = render(charts, None, camera=cam)
        pixels = np.asarray(img).copy()
        pixels[ghost_edges(cam, source, cam.size) > 0] = (0, 230, 255)
        img = Image.fromarray(pixels)
        C.overlay_datums(img, cam, D.datum_list(), grid=25 if end else 50)
        save(img, out, f'gb-datums-{side}', f'{side} · cyan source silhouette')
    views(charts, None, out, 'gb')
    reload_views(charts, None, out, 'gb')
    old, shader = C.installed_skin(PROFILE, OLD)
    cam = C.Ortho('right', CENTER, HALF, (1100, 560))
    tiles = [C.caption(render(cs, sh, camera=cam), name) for name, cs, sh in
             (('HELLMOUTH grey-box', charts, None), ('Source art', source, None), ('PLAGUE', old, shader))]
    save(C.grid_sheet(tiles, 1, title='SMAW · side silhouettes at equal scale'), out, 'gb-compare')
    check(charts)


def bore_blockers(charts, z_from=700.0, radius=D.BORE_CLEAR):
    """Triangles of ours that a line parallel to the bore inside `radius` would hit in front of z_from."""
    rng = np.random.default_rng(1)
    r = radius * np.sqrt(rng.uniform(0, 1, 600)); a = rng.uniform(0, 2 * np.pi, 600)
    q = np.column_stack((r * np.cos(a), D.BORE_Y + r * np.sin(a)))
    q = np.vstack([q, [(0, D.BORE_Y)], np.column_stack((radius * np.cos(np.linspace(0, 6.28, 72)), D.BORE_Y + radius * np.sin(np.linspace(0, 6.28, 72))))])
    hits = []
    for c in charts:
        P = c.P * 1000; T = c.T
        tri = P[T]; keep = tri[:, :, 2].max(1) > z_from
        if not keep.any():
            continue
        tri = tri[keep]
        a2, b2, c2 = tri[:, 0, :2], tri[:, 1, :2], tri[:, 2, :2]
        v0 = c2 - a2; v1 = b2 - a2
        d00 = (v0 * v0).sum(1); d01 = (v0 * v1).sum(1); d11 = (v1 * v1).sum(1); den = d00 * d11 - d01 * d01
        ok = np.abs(den) > 1e-9
        for p in q:
            v2 = p - a2; d02 = (v0 * v2).sum(1); d12 = (v1 * v2).sum(1)
            u = np.where(ok, (d11 * d02 - d01 * d12) / np.where(ok, den, 1), -1); v = np.where(ok, (d00 * d12 - d01 * d02) / np.where(ok, den, 1), -1)
            inside = ok & (u >= -1e-6) & (v >= -1e-6) & (u + v <= 1 + 1e-6)
            if inside.any():
                zz = (tri[inside, 0, 2] + u[inside] * (tri[inside, 2, 2] - tri[inside, 0, 2]) + v[inside] * (tri[inside, 1, 2] - tri[inside, 0, 2]))
                if (zz > z_from).any():
                    hits.append((c.name, tuple(np.round(p, 1)), float(zz.max())))
    return hits


def check(charts):
    count = sum(len(c.T) for c in charts)
    assert 0 < count <= 50_000, count
    assert all(np.isfinite(c.P).all() and np.isfinite(c.N).all() for c in charts)
    p = points(charts)
    print(f'{count:,} triangles · bounds {p.min(0).round(1)} to {p.max(0).round(1)}')
    by = {}
    for c in charts:
        k = c.name.split('.')[0].split('-')[0]
        by[k] = by.get(k, 0) + len(c.T)
    print('  ' + ' · '.join(f'{k} {v:,}' for k, v in sorted(by.items(), key=lambda kv: -kv[1])))
    # 1. the rocket path: nothing of ours inside BORE_CLEAR in front of z 700 (the push-in window starts at 750)
    hits = bore_blockers(charts)
    assert not hits, hits[:5]
    near = p[(p[:, 2] > 700)]
    rad = np.hypot(near[:, 0], near[:, 1] - D.BORE_Y)
    print(f'Bore clear: no surface inside r {D.BORE_CLEAR:g} mm in front of z 700 (closest vertex r {rad.min():.2f} mm); '
          f'offered rocket r {D.ROCKET_R:g}')
    # 2. the muzzle datum sits in the open mouth, in front of the gullet and level with the fang tips
    front = p[np.hypot(p[:, 0], p[:, 1] - D.BORE_Y) < 90]
    assert front[:, 2].max() <= D.MUZZLE[2] + 15, front[:, 2].max()
    print(f'Muzzle z {D.MUZZLE[2]:g}: frontmost surface within 90 mm of the bore z {front[:, 2].max():.1f}; jaw front edge z {M.TOP_Z:g} (top) / {M.GAPE_Z:g} (gape)')
    # 3. grip: glove contact and grip datum inside the grip section
    for name, pt in (('glove', D.GLOVE), ('grip', D.GRIP)):
        cut = _plane_cut(charts, 1, pt[1])
        cut = cut[(np.abs(cut[:, 0]) < 40) & (cut[:, 2] > 450) & (cut[:, 2] < 620)]
        assert cut[:, 2].min() < pt[2] < cut[:, 2].max() and cut[:, 0].min() < 0 < cut[:, 0].max(), (name, cut.min(0), cut.max(0))
        print(f'{name} {np.round(pt, 1)} inside the grip section: z {cut[:, 2].min():.1f}..{cut[:, 2].max():.1f}, '
              f'x {cut[:, 0].min():.1f}..{cut[:, 0].max():.1f}')
    # 4. reload reach replay: a hand on the offered rocket's body reaches the offer and the rear offer
    for label, hand in (('rocket nose half', (0, D.BORE_Y + 40, D.OFFER[2] + 60)), ('rocket body', (0, D.BORE_Y - 40, D.OFFER[2])),
                        ('rocket tail at the lips', (45, D.BORE_Y, D.OFFER[2] - 110))):
        ok = D.reach_ok(hand, D.OFFER) or D.reach_ok(hand, D.REAR_OFFER)
        assert ok, label
    print('Reach: grabs on the offered rocket (front half, body, tail at the lips) fall inside the 0.18 m offer spheres')
    return count


def bake_maps(size, ss):
    from . import smaw_paint as paint
    ch = M.build()
    start = time.monotonic()
    density, fill = C.atlas.pack(ch, size)
    out = WORK / f'bake-{size}-ss{ss}'
    out.mkdir(parents=True, exist_ok=True)
    result = C.bake.bake(ch, paint.paint, size=size, ss=ss, cache_dir=str(WORK / 'cache'), ao_groups=paint.AO_GROUPS)
    C.bake.save(result, out / 'albedo.png', out / 'surface.png')
    print(f'{size} px · {ss}x · {density / 1000:.2f} px/model mm · {density / 1000 / D.SCALE:.2f} px/world mm · '
          f'fill {fill:.2%} · coverage {result["coverage"]:.2%} · {time.monotonic() - start:.1f}s')
    return ch, out


def distance(charts, shader, out, tag):
    tiles = []
    width, height = 1800, 900
    span = np.ptp(points(charts)[:, 2])
    for side in ('right', 'left'):
        frame = render(charts, shader, camera=C.Ortho(side, CENTER, HALF, (width, height)))
        for meters in (1.5, 3.0, 6.0):
            px = 25 * np.degrees(2 * np.arctan(span * D.SCALE / (2000 * meters)))
            ratio = px / (width * span / (2 * HALF))
            sample = frame.resize((round(width * ratio), round(height * ratio)), Image.Resampling.LANCZOS)
            canvas = Image.new('RGB', (820, 430), tuple(int(c * 255) for c in BG))
            canvas.paste(sample, ((canvas.width - sample.width) // 2, (canvas.height - sample.height) // 2))
            C.caption(canvas, f'{side} · {meters:g} m · {px:.0f} px', 17)
            tiles.append(canvas)
    save(C.grid_sheet(tiles, 3, title='Quest 3 distance estimate · 25 px/degree · sampled pixels shown 1:1'), out, f'{tag}-distance')


def comparisons(charts, shader, out):
    old, old_sh = C.installed_skin(PROFILE, OLD)
    reference, ref_sh = C.installed_skin('dt11', 'heirloom')
    rows = [(LABEL, charts, shader, D.SCALE, (0, 40, 700)), ('PLAGUE', old, old_sh, D.SCALE, (0, 40, 700)),
            ('DT-11 HEIRLOOM', reference, ref_sh, 1.6, (0, 14, 81))]
    half = max(np.ptp(points(cs)[:, 2]) * scale / 2 for _, cs, _, scale, _ in rows) * 1.06
    whole, detail = [], []
    for name, cs, sh, scale, target in rows:
        p = points(cs); center = (p.min(0) + p.max(0)) / 2
        whole.append(C.caption(render(cs, sh, camera=C.Ortho('right', center, half / scale, (1700, 520))), name))
        detail.append(C.caption(render(cs, sh, camera=C.Ortho('right', target, 200 / scale, (1450, 760))), name))
    save(C.grid_sheet(whole, 1, title='Whole profiles · same lighting and world scale'), out, 'compare-side')
    save(C.grid_sheet(detail, 1, title='Details · same lighting and world scale'), out, 'compare-closeups')
    tiles = []
    for name, cs, sh in ((LABEL, charts, shader), ('PLAGUE', old, old_sh)):
        for view, pose in (('3/4', SHOTS[0][1]), ('shooter', SHOTS[2][1])):
            tiles.append(C.caption(render(cs, sh, pose=pose, size=(1100, 760)), f'{name} · {view}'))
    save(C.grid_sheet(tiles, 2, title='SMAW defaults · same lighting and scale'), out, 'compare-plague')


def look(size, ss, out):
    ch, maps = bake_maps(size, ss)
    shader = C.pbr_shader(str(maps / 'albedo.png'), str(maps / 'surface.png'))
    views(ch, shader, out, KEY)
    distance(ch, shader, out, KEY)
    comparisons(ch, shader, out)
    reload_views(ch, shader, out, KEY)


def row(text):
    return next(p for p in json.loads(text)['profiles'] if p['id'] == PROFILE)


def readback(dest, decode=False):
    entry = row((dest / 'index.json').read_bytes())['skins'][0]
    assert (entry['id'], entry['label']) == (KEY, LABEL), entry
    assert any(s['id'] == OLD for s in row((dest / 'index.json').read_bytes())['skins'][1:])
    for field, suffix in SUFFIXES.items():
        name = entry[field]
        assert name == f'{PROFILE}-{KEY}{suffix}'
        assert f'guid: {C._guid(name)}' in (dest / (name + '.meta')).read_text()
    slots = C.read_skinbin(dest / entry['file'])
    assert set(slots) == {(PROFILE, i) for i in range(6)}, set(slots)
    assert len(slots[(PROFILE, 0)]['T']) and all(len(slots[(PROFILE, i)]['T']) == 0 for i in range(1, 6))
    s0 = slots[(PROFILE, 0)]
    assert s0['T'].min() >= 0 and s0['T'].max() < len(s0['P'])
    assert all(np.isfinite(s0[key]).all() for key in ('P', 'N', 'T4', 'UV'))
    assert np.min(s0['UV']) >= 0 and np.max(s0['UV']) <= 1
    charts, shader = C.installed_skin(PROFILE, KEY, dest=dest)
    check(charts)
    pngs = [str(dest / entry[field]) for field in ('albedo', 'surface')]
    for path, crc in zip(pngs, entry['crc'], strict=True):
        with Image.open(path) as img:
            assert img.size == (2048, 2048) and img.mode == 'RGBA'
            img.verify()
        assert C.texpack.crc32_file(path) == crc
    for key, size, fmt, blocks in (('astc', 2048, C.texpack.FMT_ASTC, ((6, 6), (5, 5))), ('proxy', 64, C.texpack.FMT_RGBA32, ((1, 1), (1, 1)))):
        path = str(dest / entry[key]); records = C.texpack.read(path)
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
    """Publish the staged files and insert only this skin's object at the head of the smaw skins list."""
    import fcntl, os
    index = DEST / 'index.json'
    assets = [entry[field] + suffix for field in SUFFIXES for suffix in ('', '.meta')]
    anchor = b'"id": "smaw"'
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
        copy = backup / time.strftime('index.json.%Y%m%d_%H%M.bak')
        with copy.open('xb') as handle:
            handle.write(original)
        for name in assets:
            assert (staged / name).is_file()
            os.replace(staged / name, DEST / name)
        temp = DEST / 'index.json.hellmouth.tmp'
        temp.write_bytes(updated)
        os.replace(temp, index)
        assert index.read_bytes() == updated and row(index.read_bytes()) == expected
        print(f'Index backup and exact byte verification · {copy}')


def final():
    ch, maps = bake_maps(2048, 2)
    check(ch)
    with TemporaryDirectory(dir=WORK, prefix='staged-hellmouth-') as folder:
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

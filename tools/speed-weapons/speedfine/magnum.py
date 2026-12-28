"""Build, review and install the GALLOWS skin for Warp Speed's magnum.

    cd ~/ashfall/speed/tools/speed-weapons
    $PY -m speedfine.magnum stats | greybox OUT | look SIZE SS OUT | final | evidence | verify
"""

import argparse
import copy
import hashlib
import json
import time
from pathlib import Path

import numpy as np
from PIL import Image

from . import common as C, magnum_datums as D, magnum_model as M
from .mk18 import ghost_edges
from .px4 import _plane_cut

PROFILE, KEY, LABEL, OLD = 'magnum', 'gallows', 'GALLOWS', 'vesper'
CAMPAIGN = Path('/home/you/ashfall/campaign/speed/weapons/magnum')
WORK, EVIDENCE = CAMPAIGN / 'work', CAMPAIGN / 'evidence'
DEST = Path(C.DEST)
SUFFIXES = dict(file='.skinbin', albedo='-albedo.png', surface='-surface.png', astc='.r26t', proxy='-proxy.r26t')
BG = (.28, .30, .34)
CENTER = (0, 2, 180)
HALF = 238
COLORS = dict(frame=(.40, .42, .45), strap=(.44, .46, .49), panel=(.66, .64, .58), barrel=(.42, .44, .47),
              lantern=(.62, .56, .44), lug=(.40, .42, .45), rib=(.55, .55, .52), wall=(.22, .23, .25), steel=(.58, .58, .60),
              hammer=(.50, .50, .52), wood=(.36, .26, .22), inlay=(.25, .18, .16), wallx=(.2, .2, .2), drum=(.47, .49, .52),
              drumface=(.40, .41, .43), bore=(.08, .08, .09), crane=(.52, .52, .54), rod=(.56, .56, .58),
              swatch=(.7, .55, .3), src=(.70, .58, .34), src_mag=(.70, .58, .34))
_ALIVE = []   # keep swung copies alive: the offline shader caches meshes by id()


def save(image, out, name, label=None):
    out.mkdir(parents=True, exist_ok=True)
    if label:
        C.caption(image, label)
    path = out / (name + '.png')
    image.save(path)
    print(path)


def points(charts, part=None):
    return np.vstack([c.P for c in charts if part is None or c.part == part]) * 1000


def is_drum(c):
    return c.part.startswith('magnum-cylinder')


# ------------------------------------------------------------------------------------------- kept source rounds
def source_rounds(swatch_uv=None):
    """The game's kept LiveRound / Primer parts (cylinder slots 2-3, 5-16) for previews."""
    parts = [c for c in C.source_charts('magnum-cylinder') if c.name.startswith('LiveRound')]
    if swatch_uv is None:
        return parts
    out = []
    for c in parts:
        n = len(c.P)
        d = dict(P=c.P, N=c.N, T4=np.tile([1., 0, 0, 1], (n, 1)), UV=np.tile(swatch_uv, (n, 1)),
                 M=np.full(n, .85), T=c.T)
        out.append(C.RawChart(c.name, d, c.part))
    return out


def swatch_uv(charts):
    """UV of the hidden brass swatch, from built charts (atlas packed) or installed raw slots."""
    for c in charts:
        if getattr(c, 'name', '') == 'swatch-brass':
            return C.atlas.uv(c).mean(0)
    body = next(c for c in charts if c.part == M.BODY)
    near = np.linalg.norm(body.P * 1000 - (0, 4.0, 108.0), axis=1) < 2.6
    return body.UV[near].mean(0)


def with_rounds(charts, shader, empty=False):
    if empty:
        return list(charts)
    return list(charts) + source_rounds(None if shader is None else swatch_uv(charts))


def swung(charts, left):
    """The cylinder art turned open about the crane line, as R26WeaponSkins draws it."""
    out = []
    for c in charts:
        if not is_drum(c):
            out.append(c)
            continue
        d = copy.copy(c)
        d.P = D.swung(c.P * 1000, left) * .001
        d.N = D.swung(c.N, left) - D.swung(np.zeros((1, 3)), left)   # rotation only
        _ALIVE.append(d)
        out.append(d)
    return out


# ------------------------------------------------------------------------------------------- render helpers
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


def views(charts, shader, out, tag, full=True):
    loaded = with_rounds(charts, shader)
    for side in ('right', 'left', 'top', 'bottom'):
        if not full and side in ('top', 'bottom'):
            continue
        horizontal = side in ('top', 'bottom')
        cam = C.Ortho(side, (0, 0, CENTER[2]) if horizontal else CENTER, HALF, (1760, 560) if horizontal else (1760, 1160))
        save(render(loaded, shader, camera=cam), out, f'{tag}-{side}')
    poses = [('34', ((420, 210, 640), (0, 5, 180), 36))]
    if full:
        poses += [('34-rear-left', ((-470, 230, -300), (0, 0, 170), 40)),
                  ('shooter', ((-100, 200, -470), (0, 40, 160), 36))]
    for name, pose in poses:
        save(render(loaded, shader, pose=pose), out, f'{tag}-{name}')
    closeups = [('right-relief', 'right', (0, 30, 58), 74, (1500, 1050)),
                ('left-relief', 'left', (0, 30, 58), 74, (1500, 1050))]
    if full:
        closeups += [('right-barrel', 'right', (0, 57, 276), 122, (1700, 640)),
                     ('left-barrel', 'left', (0, 57, 276), 122, (1700, 640)),
                     ('grip', 'right', (0, -42, 8), 62, (1000, 1150)),
                     ('left-grip', 'left', (0, -42, 8), 62, (1000, 1150)),
                     ('drum', 'right', (0, 45, 110), 50, (1200, 1000))]
    for name, direction, target, half, size in closeups:
        save(render(loaded, shader, camera=C.Ortho(direction, target, half, size)), out, f'{tag}-{name}')


def reload_views(charts, shader, out, tag):
    tiles = []
    states = (('Closed, loaded', None, False, 'right'),
              ('Open (right hand): swing 89° about the crane', False, False, 'front'),
              ('Open (right hand), 3/4', False, False, 'persp'),
              ('Open (left hand)', True, False, 'front'),
              ('Closed, chambers empty', None, True, 'rear'),
              ('Open, empty: chambers and ejector rod', False, True, 'persp-left'))
    for title, hand, empty, mode in states:
        current = with_rounds(charts, shader, empty)
        if hand is not None:
            current = swung(current, hand)
        if mode == 'persp':
            img = render(current, shader, pose=((-420, 260, 360), (-25, 20, 140), 40), size=(920, 715))
        elif mode == 'persp-left':
            img = render(current, shader, pose=((-380, 90, -260), (-40, 10, 120), 34), size=(920, 715))
        elif mode in ('front', 'rear'):
            img = render(current, shader, camera=C.Ortho(mode, (-20, 10, 0), 120, (920, 715)))
        else:
            img = render(current, shader, camera=C.Ortho(mode, CENTER, HALF, (920, 715)))
        tiles.append(C.caption(img, title))
    save(C.grid_sheet(tiles, 2, title='GALLOWS · reload states (the game keeps its own offered rounds)'), out,
         f'{tag}-reload-states')


def distance(charts, shader, out, tag):
    tiles = []
    width, height = 1390, 1000
    loaded = with_rounds(charts, shader)
    span = np.ptp(points(charts)[:, 2])
    for side in ('right', 'left'):
        frame = render(loaded, shader, camera=C.Ortho(side, CENTER, HALF, (width, height)))
        for meters in (1.5, 3.0, 6.0):
            px = 25 * np.degrees(2 * np.arctan(span * D.SCALE / (2000 * meters)))
            ratio = px / (width * span / (2 * HALF))
            sample = frame.resize((round(width * ratio), round(height * ratio)), Image.Resampling.LANCZOS)
            canvas = Image.new('RGB', (520, 400), tuple(int(c * 255) for c in BG))
            canvas.paste(sample, ((canvas.width - sample.width) // 2, (canvas.height - sample.height) // 2))
            C.caption(canvas, f'{side} · {meters:g} m · {px:.0f} px', 17)
            tiles.append(canvas)
    save(C.grid_sheet(tiles, 3, title='Quest 3 distance estimate · 25 px/degree · sampled pixels shown 1:1'),
         out, f'{tag}-distance')


def comparisons(charts, shader, out):
    old, old_sh = C.installed_skin(PROFILE, OLD)
    reference, ref_sh = C.installed_skin('dt11', 'heirloom')
    rows = [(LABEL, with_rounds(charts, shader), shader, D.SCALE, (0, 30, 70)),
            ('VESPER (previous default)', old, old_sh, D.SCALE, (0, 30, 70)),
            ('DT-11 HEIRLOOM (reference)', reference, ref_sh, 1.6, (0, 14, 81))]
    half = max(np.ptp(points(cs)[:, 2]) * scale / 2 for _, cs, _, scale, _ in rows) * 1.06
    whole, detail = [], []
    for name, cs, sh, scale, target in rows:
        p = points(cs)
        center = (p.min(0) + p.max(0)) / 2
        whole.append(C.caption(render(cs, sh, camera=C.Ortho('right', center, half / scale, (1620, 520))), name))
        detail.append(C.caption(render(cs, sh, camera=C.Ortho('right', target, 120 / scale, (1450, 820))), name))
    save(C.grid_sheet(whole, 1, title='Whole profiles · same lighting and world scale'), out, 'compare-side')
    save(C.grid_sheet(detail, 1, title='Frame details · same lighting and world scale'), out, 'compare-closeups')
    tiles = []
    for side in ('right', 'left'):
        for name, cs, sh, _, _ in rows[:2]:
            tiles.append(C.caption(render(cs, sh, camera=C.Ortho(side, CENTER, HALF, (920, 640))), f'{name} · {side}'))
    save(C.grid_sheet(tiles, 2, title='Magnum defaults · same lighting and world scale'), out, 'compare-vesper')


# ------------------------------------------------------------------------------------------- grey box
def greybox(out):
    charts = M.build()
    source = C.source_charts('magnum') + C.source_charts('magnum-cylinder')
    for side in ('right', 'left', 'top', 'front', 'rear'):
        end = side in ('front', 'rear')
        cam = C.Ortho(side, (0, 5, 0) if end else (0, 0, CENTER[2]) if side == 'top' else CENTER,
                      120 if end else HALF, (1000, 1000) if end else (1760, 1160 if side != 'top' else 600))
        img = render(with_rounds(charts, None), None, camera=cam)
        pixels = np.asarray(img).copy()
        pixels[ghost_edges(cam, source, cam.size) > 0] = (0, 230, 255)
        img = Image.fromarray(pixels)
        C.overlay_datums(img, cam, D.datum_list(), grid=25 if end else 50)
        save(img, out, f'gb-datums-{side}', f'{side} · cyan source silhouette')
    views(charts, None, out, 'gb', full=False)
    reload_views(charts, None, out, 'gb')
    old, shader = C.installed_skin(PROFILE, OLD)
    cam = C.Ortho('right', CENTER, HALF, (880, 620))
    tiles = [C.caption(render(cs, sh, camera=cam), name) for name, cs, sh in
             (('GALLOWS', with_rounds(charts, None), None), ('Source art', source, None), ('VESPER', old, shader))]
    save(C.grid_sheet(tiles, 3, title='Magnum · side silhouettes at equal scale'), out, 'gb-compare')
    check(charts)


# ------------------------------------------------------------------------------------------- checks
def _slice(charts, axis, value, parts, tol=.6):
    p = points([c for c in charts if c.part in parts])
    return p[np.abs(p[:, axis] - value) < tol]


def check(charts):
    count = sum(len(c.T) for c in charts)
    assert 0 < count <= 50_000, count
    assert all(np.isfinite(c.P).all() and np.isfinite(c.N).all() for c in charts)
    print(f'{count:,} triangles')
    for slot in (M.BODY, M.DRUM):
        v = points(charts, slot)
        print(f'{slot} · {sum(len(c.T) for c in charts if c.part == slot):,} triangles · {v.min(0).round(2)} to {v.max(0).round(2)}')
    body, drum = points(charts, M.BODY), points(charts, M.DRUM)
    # Muzzle: the crown ends on the datum, centred on the bore.
    assert abs(body[:, 2].max() - D.MUZZLE[2]) < .02, body[:, 2].max()
    crown = body[np.abs(body[:, 2] - D.MUZZLE[2]) < .02]
    assert np.linalg.norm((crown.min(0) + crown.max(0)) / 2 - D.MUZZLE) < .15
    # Sight lane on the centre plane and the ring sight overhead.
    lane = _slice(charts, 0, 0., {M.BODY}, tol=.5)
    lane = lane[(lane[:, 2] > 36) & (lane[:, 2] < 380)]
    assert np.all(lane[:, 1] < D.sight_y(lane[:, 2]) - 2), lane[:, 1].max()
    over = body[(body[:, 2] > D.RING_Z[0] - 40) & (body[:, 2] < D.RING_Z[1] + 40)]
    assert over[:, 1].max() < D.RING_Y - 15, over[:, 1].max()
    print(f'Muzzle on datum · sight lane clear · ring sight clearance {D.RING_Y - over[:, 1].max():.1f} mm')
    # Rounds sit between the shield face and the drum's rear face.
    rounds = np.vstack([c.P for c in source_rounds()]) * 1000
    rear = drum[np.abs(drum[:, 0]) < 27][:, 2].min()
    zone = body[(np.hypot(body[:, 0], body[:, 1] - D.AXIS_Y) < 27) & (body[:, 2] < 90)]
    assert zone[:, 2].max() < rounds[:, 2].min() and rear > rounds[:, 2].max(), (zone[:, 2].max(), rear)
    print(f'Round heads {rounds[:, 2].min():.2f} to {rounds[:, 2].max():.2f} between shield {zone[:, 2].max():.2f} and drum face {rear:.2f}')
    # Chamber holes over the kept rounds.
    for k, (x, y) in enumerate(D.CHAMBERS):
        rk = np.vstack([c.P for c in source_rounds() if c.name.startswith('LiveRound%d' % k)]) * 1000
        centre = (rk.min(0) + rk.max(0)) / 2
        assert np.hypot(centre[0] - x, centre[1] - y) < .3, (k, centre, x, y)
    print('Seven chamber holes centred on the kept rounds')
    # Swing: open drum clear of the frame, reachable from the load point, both hands.
    for left in (False, True):
        opened = points(swung(charts, left), M.DRUM)
        shell = opened[np.hypot(*(D.swung(np.array([0, D.AXIS_Y, 0.]), left)[:2] - opened[:, :2]).T) > 21]
        shell = shell[shell[:, 2] < 136.9]
        assert np.abs(shell[:, 0]).min() > 21, np.abs(shell[:, 0]).min()
        centre = D.swung(np.array([0, D.AXIS_Y, 110.]), left)
        assert D.reach_ok(centre, D.load_point(left)) and D.reach_ok(centre + (0, 0, D.LOAD_PUSH), D.load_point(left))
        print(f'{"Left" if left else "Right"} hand · open drum centre {centre.round(1)} · nearest drum x {np.abs(shell[:, 0]).min():.1f} · reach ok')
    # Grip: the glove sits inside the grip's fore-aft span; support art below the guard, outside the body.
    g = _plane_cut(charts, 1, D.GLOVE[1], {M.BODY})
    g = g[g[:, 2] < 60]
    assert g[:, 2].min() < D.GLOVE[2] < g[:, 2].max(), (g[:, 2].min(), g[:, 2].max())
    under = body[(np.abs(body[:, 2] - D.SUPPORT_ART[2]) < 12) & (np.abs(body[:, 0]) < 8)][:, 1].min()
    assert D.SUPPORT_ART[1] < under < D.SUPPORT_ART[1] + 30, under
    print(f'Glove z {D.GLOVE[2]:.1f} inside grip {g[:, 2].min():.1f} to {g[:, 2].max():.1f} · support art {under - D.SUPPORT_ART[1]:.1f} mm under the guard')


# ------------------------------------------------------------------------------------------- bake and install
def bake_maps(size, ss):
    from . import magnum_paint as paint

    ch = M.build()
    start = time.monotonic()
    density, fill = C.atlas.pack(ch, size)
    for c in ch:
        c.metallic = paint.metallic(c)
    out = WORK / f'bake-{size}-ss{ss}'
    out.mkdir(parents=True, exist_ok=True)
    result = C.bake.bake(ch, paint.paint, size=size, ss=ss, cache_dir=str(WORK / 'cache'), ao_groups=paint.AO_GROUPS)
    C.bake.save(result, out / 'albedo.png', out / 'surface.png')
    print(f'{size} px · {ss}× · {density / 1000:.2f} px/model mm · {density / 1000 / D.SCALE:.2f} px/world mm · '
          f'fill {fill:.2%} · coverage {result["coverage"]:.2%} · {time.monotonic() - start:.1f}s')
    return ch, out


def look(size, ss, out):
    ch, maps = bake_maps(size, ss)
    shader = C.pbr_shader(str(maps / 'albedo.png'), str(maps / 'surface.png'))
    views(ch, shader, out, KEY, full=False)
    distance(ch, shader, out, KEY)
    comparisons(ch, shader, out)


def row(text):
    return next(p for p in json.loads(text)['profiles'] if p['id'] == PROFILE)


def readback(dest, decode=False):
    r = row((dest / 'index.json').read_bytes())
    entry = r['skins'][0]
    assert (entry['id'], entry['label']) == (KEY, LABEL), entry
    ids = [s['id'] for s in r['skins']]
    assert ids[:3] == [KEY, 'vesper', 'plague'], ids
    assert r['file'] == 'magnum.skinbin' and r['swings'][0]['point'] == [0.0, -0.0075, 0.0]
    for field, suffix in SUFFIXES.items():
        name = entry[field]
        assert name == f'{PROFILE}-{KEY}{suffix}'
        assert f'guid: {C._guid(name)}' in (dest / (name + '.meta')).read_text()
    slots = C.read_skinbin(dest / entry['file'])
    want = {('magnum', 0), ('magnum-cylinder', 0), ('magnum-cylinder', 1), ('magnum-cylinder', 4), ('magnum-cylinder', 17)}
    assert set(slots) == want, sorted(slots)
    for key, slot in slots.items():
        if key in (('magnum-cylinder', 1), ('magnum-cylinder', 4), ('magnum-cylinder', 17)):
            assert len(slot['P']) == 0 and len(slot['T']) == 0
            continue
        assert len(slot['T']) and slot['T'].min() >= 0 and slot['T'].max() < len(slot['P'])
        assert all(np.isfinite(slot[k]).all() for k in ('P', 'N', 'T4', 'UV'))
        assert np.min(slot['UV']) >= 0 and np.max(slot['UV']) <= 1
    charts, shader = C.installed_skin(PROFILE, KEY, dest=dest)
    check(charts)
    pngs = [str(dest / entry[f]) for f in ('albedo', 'surface')]
    for path, crc in zip(pngs, entry['crc'], strict=True):
        with Image.open(path) as img:
            assert img.size == (2048, 2048) and img.mode == 'RGBA'
            img.verify()
        assert C.texpack.crc32_file(path) == crc
    for key, size, fmt, blocks in (('astc', 2048, C.texpack.FMT_ASTC, ((6, 6), (5, 5))),
                                   ('proxy', 64, C.texpack.FMT_RGBA32, ((1, 1), (1, 1)))):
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


def final():
    ch, maps = bake_maps(2048, 2)
    check(ch)
    index = DEST / 'index.json'
    (CAMPAIGN / 'backup').mkdir(exist_ok=True)
    before = index.read_bytes()
    copy_path = CAMPAIGN / 'backup' / time.strftime('index.json.%Y%m%d_%H%M.bak')
    copy_path.write_bytes(before)
    print(f'index backup {copy_path}')
    entry, stats = C.install_skin(PROFILE, M, ch, str(maps), KEY, LABEL, first=True)
    print(json.dumps(stats['slots']))
    after = json.loads(index.read_bytes())
    base = json.loads(before)
    for p_old, p_new in zip(base['profiles'], after['profiles'], strict=True):
        if p_old['id'] != PROFILE:
            assert p_old == p_new, p_old['id']
    readback(DEST, decode=True)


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
        from . import magnum_paint
        magnum_paint.preview(args.out)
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

"""Build, review and install the SPR SWARM skin for Warp Speed.

    cd ~/ashfall/speed/tools/speed-weapons && $PY -m speedfine.spr {stats|greybox OUT|look SIZE SS OUT|final|evidence|verify}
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

from . import common as C, spr_datums as D, spr_model as M
from .mk18 import ghost_edges
from .px4 import _plane_cut, feed_axis

PROFILE, KEY, LABEL = 'spr', 'swarm', 'SWARM'
OLD = 'surveyor'
CAMPAIGN = Path('/home/you/ashfall/campaign/speed/weapons/spr')
WORK, EVIDENCE = CAMPAIGN / 'work', CAMPAIGN / 'evidence'
DEST = Path(C.DEST)
SUFFIXES = dict(file='.skinbin', albedo='-albedo.png', surface='-surface.png', astc='.r26t', proxy='-proxy.r26t')
BG = (.28, .30, .34)
CENTER = (0, -20, 234)
HALF = 485
COLORS = dict(metal=(.40, .41, .43), metal_in=(.2, .2, .22), cavity=(.1, .1, .1), panel=(.58, .55, .48), rail=(.34, .35, .37),
              steel=(.58, .58, .60), brass=(.63, .53, .31), stock=(.70, .64, .52), grip=(.66, .60, .49), rubber=(.15, .15, .15),
              can=(.48, .47, .45), barrel=(.45, .45, .46), bipod=(.3, .31, .32), mag=(.42, .42, .44), follower=(.3, .3, .3),
              lips=(.5, .5, .5), brasscase=(.7, .55, .3), copper=(.7, .4, .3), carrier=(.55, .55, .57), carrier_dark=(.3, .3, .3),
              src=(.52, .53, .56), src_mag=(.62, .51, .38), scope=(.16, .16, .17))


# ------------------------------------------------------------------------------------------------ the game's own scope
class ScopeChart(C.RawChart):
    pass


_scope = []


def scope_charts():
    """The source spr-scope art (kept by the game under every skin) as drawable charts in model space."""
    if _scope: return _scope
    for k, (name, P, T) in enumerate(C.read_meshbin('spr-scope')):
        a, b, c = P[T[:, 0]], P[T[:, 1]], P[T[:, 2]]; fn = np.cross(b - a, c - a); N = np.zeros_like(P)
        for i in range(3): np.add.at(N, T[:, i], fn)
        N /= np.maximum(1e-9, np.linalg.norm(N, axis=1, keepdims=True))
        d = dict(P=P * .001, N=N, T4=np.tile([1.0, 0, 0, 1], (len(P), 1)), UV=np.full((len(P), 2), .5), M=np.full(len(P), .35), T=T)
        ch = ScopeChart('scope.%s' % name, d, 'spr-scope#%d' % k); ch.material = 'scope'
        if 'Glass' in name: d['M'][:] = .9
        _scope.append(ch)
    return _scope


class Combo:
    """Draws the gun with its painted maps and the kept source scope with a plain dark finish in one frame."""

    def __init__(self, gun):
        self.gun = gun
        alb = np.zeros((4, 4, 4), np.uint8); alb[..., :3] = (38, 39, 41); alb[..., 3] = 255
        srf = np.zeros((4, 4, 4), np.uint8); srf[..., :3] = (128, 128, 255); srf[..., 3] = 95
        self.scope = C.pbr_shader(alb, srf)
        self.scope.light_dir, self.scope.light_color = gun.light_dir, gun.light_color
        self.scope.fill_dir, self.scope.fill_color = gun.fill_dir, gun.fill_color

    def draw(self, c, charts, *args):
        self.gun.draw(c, [x for x in charts if not isinstance(x, ScopeChart)], *args)
        self.scope.draw(c, [x for x in charts if isinstance(x, ScopeChart)], *args)


def save(image, out, name, label=None):
    out.mkdir(parents=True, exist_ok=True)
    if label: C.caption(image, label)
    path = out / (name + '.png'); image.save(path); print(path)


def render(charts, shader, camera=None, pose=None, size=(1536, 1080), scope=True):
    kw = dict(background=BG, supersample=2)
    if scope: charts = list(charts) + scope_charts()
    if shader is None:
        kw.update(mode='material', colors=COLORS, cull=False)
    else:
        combo = shader if isinstance(shader, Combo) else Combo(shader)
        C.prime(combo.gun, [c for c in charts if not isinstance(c, ScopeChart)]); C.prime(combo.scope, [c for c in charts if isinstance(c, ScopeChart)])
        kw.update(mode='pbr', shader=combo)
    if camera: return camera.render(charts, **kw)
    eye, target, fov = pose
    return C.persp(charts, eye, target, size=size, fov=fov, **kw)


def points(charts, part=None):
    return np.vstack([c.P for c in charts if part is None or c.part == part]) * 1000


def views(charts, shader, out, tag):
    for side in ('right', 'left', 'top', 'bottom'):
        horizontal = side in ('top', 'bottom')
        cam = C.Ortho(side, (0, 0, CENTER[2]) if horizontal else CENTER, HALF, (1900, 560) if horizontal else (1900, 1000))
        save(render(charts, shader, camera=cam), out, f'{tag}-{side}')
    for name, pose in (('34', ((640, 300, 820), (0, -10, 230), 44)), ('34-rear-left', ((-640, 280, -420), (0, -10, 220), 44)),
                       ('shooter', ((-150, 240, -560), (0, 40, 120), 40))):
        save(render(charts, shader, pose=pose), out, f'{tag}-{name}')
    for name, direction, target, half, size in (
            ('right-receiver', 'right', (0, 5, 50), 125, (1700, 1150)), ('left-receiver', 'left', (0, 5, 50), 125, (1700, 1150)),
            ('right-handguard', 'right', (0, 32, 312), 165, (1800, 620)), ('left-handguard', 'left', (0, 32, 312), 165, (1800, 620)),
            ('can', 'right', (0, 30, 590), 110, (1500, 700)), ('stock', 'right', (0, 0, -140), 100, (1300, 1050)),
            ('left-stock', 'left', (0, 0, -140), 100, (1300, 1050)), ('magazine', 'right', (0, -62, 116), 92, (900, 1250))):
        save(render(charts, shader, camera=C.Ortho(direction, target, half, size)), out, f'{tag}-{name}')


def reload_views(charts, shader, out, tag):
    mag = [c for c in charts if c.part == M.MAG]; body = [c for c in charts if c.part != M.MAG]; tiles = []
    for title, current in (('At rest', charts), ('Cycle point 75 mm', C.moved(charts, {M.BOLT}, dz=-D.BOLT_CYCLE)),
                           ('Full rack 90 mm', C.moved(charts, {M.BOLT}, dz=-D.BOLT_TRAVEL_MAX)), ('Magazine out', body)):
        for side in ('left', 'right'):
            cam = C.Ortho(side, (0, 20, 0), 190, (920, 640))
            tiles.append(C.caption(render(current, shader, camera=cam), f'{title} · {side}'))
    off = np.asarray(D.OFFER) - np.asarray(D.MAG_HOME)
    offered = body + C.moved(mag, {M.MAG}, dz=off[2], dy=off[1], dx=off[0])
    tiles.append(C.caption(render(offered, shader, camera=C.Ortho('left', (0, -110, 120), 260, (920, 640))), 'Magazine at the game offer point'))
    tiles.append(C.caption(render(mag, shader, pose=((260, -10, 0), (0, -60, 116), 42), size=(920, 640), scope=False), 'Loose magazine'))
    save(C.grid_sheet(tiles, 2, title='SWARM · reload states (handle slides back with the game BoltTravel)'), out, f'{tag}-reload-states')


def greybox(out):
    charts = M.build(); source = C.source_charts(PROFILE)
    for side in ('right', 'left', 'top', 'bottom', 'front', 'rear'):
        end = side in ('front', 'rear')
        cam = C.Ortho(side, (0, -20, 0) if end else (0, -10, CENTER[2]), 150 if end else 490, (1000, 1100) if end else (1900, 1000))
        img = render(charts, None, camera=cam); px = np.asarray(img).copy(); px[ghost_edges(cam, source, cam.size) > 0] = (0, 230, 255)
        img = Image.fromarray(px); C.overlay_datums(img, cam, D.datum_list(), grid=25 if end else 50)
        save(img, out, f'gb-datums-{side}', f'{side} · cyan = source silhouette · scope is the game\'s own (kept)')
    for name, direction, target, half, size in (('rear', 'right', (0, 20, 0), 140, (1500, 1100)), ('front', 'right', (0, 20, 420), 300, (1800, 700))):
        cam = C.Ortho(direction, target, half, size); img = render(charts, None, camera=cam); C.overlay_datums(img, cam, D.datum_list(), grid=10)
        save(img, out, f'gb-close-{name}')
    for name, pose in (('34', ((640, 300, 820), (0, -10, 230), 44)), ('34-rear-left', ((-640, 280, -420), (0, -10, 220), 44))):
        save(render(charts, None, pose=pose), out, f'gb-{name}')
    reload_views(charts, None, out, 'gb')
    old, sh = C.installed_skin(PROFILE, OLD)
    cam = C.Ortho('right', CENTER, HALF, (1500, 790))
    tiles = [C.caption(render(cs, s, camera=cam), n) for n, cs, s in (('SWARM grey box', charts, None), ('Source art', source, None), ('SURVEYOR', old, sh))]
    save(C.grid_sheet(tiles, 1, title='SPR · side silhouettes at equal scale'), out, 'gb-compare')
    check(charts)


def check(charts, anchored=False):
    count = sum(len(c.T) for c in charts)
    assert 0 < count <= 50_000, count
    assert all(np.isfinite(c.P).all() and np.isfinite(c.N).all() for c in charts)
    print(f'{count:,} triangles')
    for slot in (M.BODY, M.MAG, M.BOLT):
        v = points(charts, slot)
        print(f'{slot} · {sum(len(c.T) for c in charts if c.part == slot):,} triangles · {v.min(0).round(2)} to {v.max(0).round(2)}')
    mag = [c for c in charts if c.part == M.MAG]; xyz = points(mag)
    if not anchored:
        xyz = np.vstack([xyz] + [np.asarray(p, float)[None] for p in M.slot_anchors(charts)[('spr', 5)]])
    centre = (xyz.min(0) + xyz.max(0)) / 2
    assert np.linalg.norm(centre - D.MAG_HOME) < .05, centre
    axis = feed_axis(mag)
    assert np.allclose(axis, (0, -1, 0), atol=.0005), axis
    print(f'Magazine bounds centre {centre.round(3)} (home {np.round(D.MAG_HOME, 3)}) · feed axis {axis.round(5)}')
    margins = []
    for y in (-44, -35, -20, -5, 10, 20):
        p = _plane_cut(charts, 1, y, {M.MAG})
        margins.append(min(WELL - np.abs(p[:, 0]).max() for WELL in (M.WELL_HALF,)))
        margins.append(min(p[:, 2].min() - M.WELL_Z[0], M.WELL_Z[1] - p[:, 2].max()))
    assert min(margins) > 1.0, margins
    print(f'Magazine in well · {min(margins):.2f} mm minimum clearance at six slices')
    bolt = points(charts, M.BOLT); body = [c for c in charts if c.part == M.BODY]
    handle = bolt[bolt[:, 1] > 60]
    for travel in (0, D.BOLT_CYCLE, D.BOLT_TRAVEL_MAX):
        h = handle - (0, 0, travel); lo, hi = h.min(0), h.max(0)
        grab = np.asarray(D.CHARGING) - (0, 0, travel)
        assert np.all(lo <= grab) and np.all(grab <= hi), (travel, lo, hi, grab)
        assert D.reach_ok(grab, D.CHARGING, D.CHARGE_REACH)
        print(f'Rack {travel:g} · handle box z {lo[2]:.1f}..{hi[2]:.1f} y {lo[1]:.1f}..{hi[1]:.1f} covers the grab point')
    lane = points(body); lane = lane[(np.abs(lane[:, 0]) < 19.2) & (lane[:, 2] > -132) & (lane[:, 2] < 16.5)]
    assert lane[:, 1].max() < handle[:, 1].min(), (lane[:, 1].max(), handle[:, 1].min())
    print(f'Handle path clear · body top {lane[:, 1].max():.2f} under handle bottom {handle[:, 1].min():.2f} over z -132..16')
    rail = points(body); rail = rail[(np.abs(rail[:, 0]) < 11) & (rail[:, 1] > D.SCOPE_MOUNT_FOOT_Y - .05)]
    assert rail[:, 2].min() < D.SCOPE_MOUNT_Z[0] and rail[:, 2].max() > D.SCOPE_MOUNT_Z[1]
    tall = points(body); tall = tall[(tall[:, 2] > -25) & (tall[:, 2] < 272) & (np.abs(tall[:, 0]) < 35)]
    assert tall[:, 1].max() <= D.SCOPE_MOUNT_FOOT_Y + .05, tall[:, 1].max()
    print(f'Rail top y {rail[:, 1].max():.2f} under the kept scope mounts (foot {D.SCOPE_MOUNT_FOOT_Y}) over z {rail[:, 2].min():.0f}..{rail[:, 2].max():.0f}')
    grip = _plane_cut(charts, 1, D.GLOVE[1], {M.BODY}); grip = grip[np.abs(grip[:, 2]) < 80]
    assert grip[:, 2].min() < D.GLOVE[2] < grip[:, 2].max()
    hg = points(body); belly = hg[(np.abs(hg[:, 2] - D.SUPPORT[2]) < 20) & (np.abs(hg[:, 0]) < 26)][:, 1].min()
    print(f'Glove z {D.GLOVE[2]} inside grip section z {grip[:, 2].min():.1f}..{grip[:, 2].max():.1f} · handguard belly y {belly:.1f}, '
          f'{belly - D.SUPPORT[1]:.1f} mm above the support fist centre')
    off = np.asarray(D.OFFER); ins = np.asarray(D.INSERT)
    for hand in (0, 1):
        approach = np.array([(2 * hand - 1) * 32., -12., -4.])
        assert D.reach_ok(off + approach, D.OFFER, D.OFFER_REACH) and D.reach_ok(ins + approach, D.INSERT, D.INSERT_REACH + D.SEAT_ALLOWANCE)
    assert ins[1] - off[1] >= D.INSERT_RISE
    lowest = points(body)[:, 1].min(); mag_off = points(mag)[:, 1].max() + off[1] - D.MAG_HOME[1]
    print(f'Offer/insert reach pass both hands · offered magazine top y {mag_off:.1f} vs body lowest {lowest:.1f}')
    p = points(charts); crown = p[np.abs(p[:, 2] - D.MUZZLE[2]) < .02]
    assert p[:, 2].max() < D.MUZZLE[2] + .02 and len(crown) and np.linalg.norm((crown.max(0) + crown.min(0)) / 2 - D.MUZZLE) < .12
    print('Muzzle crown centred on the muzzle datum')


def bake_maps(size, ss):
    from . import spr_paint as paint
    ch = M.build(); start = time.monotonic()
    density, fill = C.atlas.pack(ch, size)
    out = WORK / f'bake-{size}-ss{ss}'; out.mkdir(parents=True, exist_ok=True)
    result = C.bake.bake(ch, paint.paint, size=size, ss=ss, cache_dir=str(WORK / 'cache'), ao_groups=paint.AO_GROUPS)
    C.bake.save(result, out / 'albedo.png', out / 'surface.png')
    print(f'{size} px · {ss}x · {density / 1000:.2f} px/model mm · {density / 1000 / D.SCALE:.2f} px/world mm · fill {fill:.2%} · '
          f'coverage {result["coverage"]:.2%} · {time.monotonic() - start:.1f}s')
    return ch, out


def distance(charts, shader, out, tag):
    tiles = []; width, height = 1900, 1000; span = np.ptp(points(charts)[:, 2])
    for side in ('right', 'left'):
        frame = render(charts, shader, camera=C.Ortho(side, CENTER, HALF, (width, height)))
        for meters in (3.0, 6.0, 10.0):
            px = 50 * np.degrees(np.arctan(span * D.SCALE / (2000 * meters)))
            ratio = px / (width * span / (2 * HALF))
            sample = frame.resize((max(1, round(width * ratio)), max(1, round(height * ratio))), Image.Resampling.LANCZOS)
            canvas = Image.new('RGB', (560, 340), tuple(int(c * 255) for c in BG))
            canvas.paste(sample, ((canvas.width - sample.width) // 2, (canvas.height - sample.height) // 2 + 10))
            C.caption(canvas, f'{side} · {meters:g} m · {px:.0f} px', 17); tiles.append(canvas)
    save(C.grid_sheet(tiles, 3, title='Quest 3 distance estimate · 25 px/degree · sampled pixels shown 1:1'), out, f'{tag}-distance')


def comparisons(charts, shader, out):
    old, old_sh = C.installed_skin(PROFILE, OLD)
    ref, ref_sh = C.installed_skin('dt11', 'heirloom')
    rows = [(LABEL, charts, shader, D.SCALE, (0, 20, 60), True), ('SURVEYOR (BRIAR)', old, old_sh, D.SCALE, (0, 20, 60), True),
            ('DT-11 HEIRLOOM', ref, ref_sh, 1.6, (0, 14, 81), False)]
    half = max(np.ptp(points(cs)[:, 2]) * s / 2 for _, cs, _, s, _, _ in rows) * 1.06
    whole, detail = [], []
    for name, cs, sh, scale, target, sc in rows:
        p = points(cs); centre = (p.min(0) + p.max(0)) / 2
        whole.append(C.caption(render(cs, sh, camera=C.Ortho('right', centre, half / scale, (1800, 560)), scope=sc), name))
        detail.append(C.caption(render(cs, sh, camera=C.Ortho('right', target, 190 / scale, (1500, 760)), scope=sc), name))
    save(C.grid_sheet(whole, 1, title='Whole profiles · same lighting and world scale'), out, 'compare-side')
    save(C.grid_sheet(detail, 1, title='Receiver details · same lighting and world scale'), out, 'compare-closeups')
    tiles = []
    for side in ('right', 'left'):
        for name, cs, sh, _, _, _ in rows[:2]:
            tiles.append(C.caption(render(cs, sh, camera=C.Ortho(side, CENTER, HALF, (1300, 690))), f'{name} · {side}'))
    save(C.grid_sheet(tiles, 2, title='SPR default skins · same lighting and scale'), out, 'compare-surveyor')


def look(size, ss, out):
    ch, maps = bake_maps(size, ss)
    shader = C.pbr_shader(str(maps / 'albedo.png'), str(maps / 'surface.png'))
    views(ch, shader, out, KEY); distance(ch, shader, out, KEY); comparisons(ch, shader, out)


def row(text):
    return next(p for p in json.loads(text)['profiles'] if p['id'] == PROFILE)


def readback(dest, decode=False):
    entry = row((dest / 'index.json').read_bytes())['skins'][0]
    assert (entry['id'], entry['label']) == (KEY, LABEL)
    others = [s['id'] for s in row((dest / 'index.json').read_bytes())['skins'][1:]]
    assert 'surveyor' in others and 'plague' in others, others
    for field, suffix in SUFFIXES.items():
        name = entry[field]; assert name == f'{PROFILE}-{KEY}{suffix}'
        assert f'guid: {C._guid(name)}' in (dest / (name + '.meta')).read_text()
    slots = C.read_skinbin(dest / entry['file'])
    assert set(slots) == {(PROFILE, i) for i in range(7)}, sorted(slots)
    for (art, i), slot in slots.items():
        if i in (1, 2, 3, 4): assert len(slot['T']) == 0; continue
        assert len(slot['T']) and slot['T'].min() >= 0 and slot['T'].max() < len(slot['P'])
        assert all(np.isfinite(slot[k]).all() for k in ('P', 'N', 'T4', 'UV')) and np.min(slot['UV']) >= 0 and np.max(slot['UV']) <= 1
    charts, shader = C.installed_skin(PROFILE, KEY, dest=dest)
    check(charts, anchored=True)
    pngs = [str(dest / entry[f]) for f in ('albedo', 'surface')]
    for path, crc in zip(pngs, entry['crc'], strict=True):
        with Image.open(path) as img:
            assert img.size == (2048, 2048) and img.mode == 'RGBA'; img.verify()
        assert C.texpack.crc32_file(path) == crc
    for key, size, fmt, blocks in (('astc', 2048, C.texpack.FMT_ASTC, ((6, 6), (5, 5))), ('proxy', 64, C.texpack.FMT_RGBA32, ((1, 1), (1, 1)))):
        path = str(dest / entry[key]); records = C.texpack.read(path); assert len(records) == 2
        for kind, rec in enumerate(records):
            assert (rec['width'], rec['height'], rec['format'], rec['block']) == (size, size, fmt, blocks[kind])
            assert (rec['kind'], rec['linear'], rec['crc']) == (kind, bool(kind), entry['crc'][kind])
            assert len(rec['levels']) == size.bit_length() and rec['levels'][-1][:2] == (1, 1)
        if decode: print(json.dumps(C.texpack.verify(*pngs, path, levels_checked={0, 5, 11} if key == 'astc' else None)))
        print(f'{key} · two {size}x{size} mip chains and matching CRCs')
    if decode:
        for field in SUFFIXES:
            path = dest / entry[field]; print(f'{hashlib.sha256(path.read_bytes()).hexdigest()}  {path.name}')
    return charts, shader, entry


def publish(staged, entry):
    """Publish the staged family and insert (or replace) only this skin's object in the shared index, byte-exact."""
    index = DEST / 'index.json'
    assets = [entry[f] + sfx for f in SUFFIXES for sfx in ('', '.meta')]
    anchor = b'"id": "%s"' % PROFILE.encode()
    with open(C.INDEX_LOCK, 'w') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        original = index.read_bytes(); before = row(original)
        skin_index = original.index(b'"skins": [', original.index(anchor)); start = original.index(b'    {', skin_index)
        existing = [s for s in before['skins'] if s['id'] == KEY]
        encoded = json.dumps(entry, indent=1).replace('\n', '\n    ').encode()
        if existing:
            assert len(existing) == 1 and before['skins'][0] == existing[0]
            old = json.dumps(existing[0], indent=1).replace('\n', '\n    ').encode()
            assert original[start + 4:start + 4 + len(old)] == old
            updated = original[:start + 4] + encoded + original[start + 4 + len(old):]
        else:
            inserted = b'    ' + encoded + b',\n'; updated = original[:start] + inserted + original[start:]
            assert updated[:start] + updated[start + len(inserted):] == original
        expected = dict(before, skins=[entry] + [s for s in before['skins'] if s['id'] != KEY])
        base = json.loads(original)
        assert json.loads(updated) == dict(base, profiles=[expected if p['id'] == PROFILE else p for p in base['profiles']])
        backup = CAMPAIGN / 'backup'; backup.mkdir(exist_ok=True)
        copy = backup / time.strftime('index.json.%Y%m%d_%H%M.bak')
        if copy.exists(): copy = backup / time.strftime('index.json.%Y%m%d_%H%M%S.bak')
        with copy.open('xb') as handle: handle.write(original)
        for name in assets:
            assert (staged / name).is_file(); os.replace(staged / name, DEST / name)
        temp = DEST / 'index.json.swarm.tmp'; temp.write_bytes(updated); os.replace(temp, index)
        assert index.read_bytes() == updated and row(index.read_bytes()) == expected
        json.loads(index.read_bytes())
        print(f'Index backup and exact byte verification · {copy}')


def final():
    ch, maps = bake_maps(2048, 2); check(ch)
    with TemporaryDirectory(dir=WORK, prefix='staged-swarm-') as folder:
        stage = Path(folder); shutil.copyfile(DEST / 'index.json', stage / 'index.json')
        entry, _ = C.install_skin(PROFILE, M, ch, str(maps), KEY, LABEL, first=True, dest=stage)
        readback(stage); publish(stage, entry)
    assert readback(DEST, decode=True)[2] == entry


def evidence():
    ch, shader, _ = readback(DEST)
    views(ch, shader, EVIDENCE, KEY); reload_views(ch, shader, EVIDENCE, KEY); distance(ch, shader, EVIDENCE, KEY); comparisons(ch, shader, EVIDENCE)


def main():
    parser = argparse.ArgumentParser(description=__doc__); commands = parser.add_subparsers(dest='command', required=True)
    for key in ('stats', 'final', 'evidence', 'verify'): commands.add_parser(key)
    commands.add_parser('greybox').add_argument('out', type=Path)
    t = commands.add_parser('look'); t.add_argument('size', type=int); t.add_argument('ss', type=int); t.add_argument('out', type=Path)
    a = parser.parse_args()
    if a.command == 'stats': check(M.build())
    elif a.command == 'greybox': greybox(a.out)
    elif a.command == 'look': look(a.size, a.ss, a.out)
    elif a.command == 'final': final()
    elif a.command == 'verify': readback(DEST, decode=True)
    else: evidence()


if __name__ == '__main__':
    main()

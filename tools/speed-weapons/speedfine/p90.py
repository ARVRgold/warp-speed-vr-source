"""SPORE production driver. Run from tools/speed-weapons in the capped gunskins environment."""

import argparse
import fcntl
import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory
import time

import numpy as np
from PIL import Image
from . import common as C
from . import p90_datums as D
from . import p90_model as M
from .mk18 import ghost_edges

ROOT = Path('/home/you/ashfall/campaign/speed/weapons/p90')
WORK = ROOT / 'work'
EVIDENCE = ROOT / 'evidence' / 'spore-repaint'
SKIN, LABEL = 'spore', 'SPORE'
PREVIOUS_SKIN = 'briar'
ASSET_FIELDS = ('file', 'albedo', 'surface', 'astc', 'proxy')
CENTER, HALF = (0, 19, -132), 413.
GREY = dict(polymer=(.38,.39,.41), stock=(.31,.33,.35), grip=(.22,.23,.25),
            portrait=(.50,.46,.42), saddlepanel=(.40,.41,.43), steel=(.51,.53,.54), darksteel=(.28,.29,.31),
            pin=(.43,.44,.45), brass=(.46,.42,.37), cavity=(.09,.10,.11), rubber=(.19,.20,.21),
            etch=(.49,.47,.44), cassette=(.45,.48,.49), cassetterelief=(.55,.53,.48),
            magcap=(.31,.33,.34), control=(.51,.47,.42), bead=(.65,.61,.51))
BG = (.28,.30,.34)
ORTHO = [
    ('right', CENTER, HALF, (1920, 960)), ('left', CENTER, HALF, (1920, 960)),
    ('top', (0,0,-132), HALF, (1920, 660)), ('bottom', (0,0,-132), HALF, (1920, 660)),
    ('front', (0,22,0), 135, (920, 1180)), ('rear', (0,22,0), 135, (920, 1180)),
]
PERSPECTIVES = [
    ('three-quarter', (705, 302, 526), (0, 14, -127), 36, (1920, 1200)),
    ('rear-three-quarter', (-550, 270, -864), (0, 18, -135), 38, (1920, 1200)),
    ('shooter', (-149, 254, -595), (0, 63, -2), 45, (1920, 1200)),
    ('sight-picture', (0, D.sight_height(-387), -387), (0, D.sight_height(360), 360), 20, (1440, 1080)),
]
DETAILS = [
    ('cheek-right', (374, 91, -190), (31, -42, -367), 39, (1560, 1030)),
    ('cheek-left', (-375, 55, -460), (-32, -42, -345), 39, (1560, 1030)),
    ('receiver-right', (352, 117, 12), (8, 66, 65), 43, (1800, 1160)),
    ('receiver-left', (-352, 121, 26), (-8, 66, 65), 43, (1800, 1160)),
    ('controls', (-291, 115, 213), (-32, 57, 47), 34, (1560, 1030)),
    ('top-magazine', (81, 432, -249), (0, 72, -126), 54, (1560, 1030)),
    ('guard', (266, -90, 91), (13, -52, -14), 52, (1560, 1030)),
]


def show(charts, view, kw):
    if 'shader' in kw:
        C.prime(kw['shader'], charts)
    if len(view)==4:
        return C.Ortho(*view).render(charts, **kw)
    _, eye, target, fov, size = view
    return C.persp(charts, eye, target, size=size, fov=fov, **kw)


def points(charts, part):
    return 1000*np.concatenate([c.P for c in charts if c.part == part])


def bounds(p):
    return p.min(0), p.max(0)


def sides_at(charts, point):
    """Intersect a model-space lateral line with the presented surfaces."""
    hits = []
    for chart in charts:
        tri = chart.P[chart.T] * 1000
        a = tri[:,0,1:]
        edge1 = tri[:,1,1:] - a
        edge2 = tri[:,2,1:] - a
        good = np.abs(edge1[:,0]*edge2[:,1]-edge1[:,1]*edge2[:,0])>1e-8
        tri, a, edge1, edge2 = tri[good], a[good], edge1[good], edge2[good]
        delta = point[1:] - a
        det = edge1[:,0]*edge2[:,1]-edge1[:,1]*edge2[:,0]
        u = (delta[:,0]*edge2[:,1]-delta[:,1]*edge2[:,0])/det
        v = (edge1[:,0]*delta[:,1]-edge1[:,1]*delta[:,0])/det
        keep = (u>=0)&(v>=0)&(u+v<=1)
        x0 = tri[:,0,0]
        x = x0+u*(tri[:,1,0]-x0)+v*(tri[:,2,0]-x0)
        hits.extend(x[keep])
    return np.asarray(hits)


def reload_frames(charts):
    body = [c for c in charts if c.part != M.MAG]
    magazine = [c for c in charts if c.part == M.MAG]
    offer = D.magazine_offer(points(charts, M.BODY)[:,1].max(), points(charts,M.MAG)[:,1].min())
    delta = offer - np.asarray(D.MAG_HOME)
    offered = C.moved(magazine, {M.MAG}, dx=delta[0], dy=delta[1], dz=delta[2])
    entering = C.moved(magazine, {M.MAG}, dy=6., dz=delta[2]*.42)
    return [
        ('Seated, right-primary controls', charts, ('left', CENTER, HALF, (1320,720))),
        ('Seated, left-primary controls', C.moved(charts, {M.BOLT}, dx=D.CHARGE_MIRROR),
         ('right', CENTER, HALF, (1320,720))),
        ('Cycle point, 75 mm back', C.moved(charts, {M.BOLT}, dz=-D.BOLT_CYCLE),
         ('left', (0,44,58), 160, (1320,720))),
        ('Full travel, 90 mm back and mirrored', C.moved(charts, {M.BOLT}, dx=D.CHARGE_MIRROR, dz=-D.BOLT_TRAVEL_MAX),
         ('right', (0,44,58), 160, (1320,720))),
        ('Top seat with magazine removed', body,
         ('3/4', (322, 497, -316), (0, 40, -112), 64, (1320,720))),
        ('Loose magazine, offer position', body + offered,
         ('right', (0,72,-159), 463, (1320,720))),
        ('Hand guides the magazine forward', body + entering,
         ('3/4', (-631, 440, -502), (0, 45, -165), 55, (1320,720))),
        ('Loose magazine, top and seat end', magazine,
         ('3/4', (299, 280, 276), (0, 60, -111), 47, (1320,720))),
    ]


def reload_sheet(charts, out, kw, label):
    tiles = []
    for caption, cs, view in reload_frames(charts):
        tile = show(cs, view, kw)
        C.caption(tile, caption)
        tiles.append(tile)
    C.grid_sheet(tiles, 2, title=label).save(out)


def greybox(out):
    out.mkdir(parents=True, exist_ok=True)
    charts, source = M.build(), C.source_charts('p90')
    kw = dict(mode='material', colors=GREY, cull=True, background=BG, supersample=2)
    for name, target, half, size in ORTHO:
        cam = C.Ortho(name, target, half, size)
        pixels = np.asarray(cam.render(charts, **kw)).copy()
        pixels[ghost_edges(cam, source, size)>0] = (0,230,255)
        img = Image.fromarray(pixels)
        C.overlay_datums(img, cam, D.datum_list(), grid=50 if half>150 else 25)
        C.caption(img, 'SPORE grey box. Cyan shows the shipped source silhouette.')
        img.save(out / f'gb-{name}.png')
    for view in PERSPECTIVES + DETAILS:
        show(charts, view, kw).save(out / f'gb-{view[0]}.png')
    reload_sheet(charts, out/'gb-reload-states.png', kw, 'SPORE grey box reload')
    old, shader = C.installed_skin('p90','plague')
    side = ORTHO[0]
    images = [show(charts, side, kw), show(old, side, dict(mode='pbr', shader=shader, background=BG, supersample=2)),
              show(source, side, dict(mode='material', colors={'src':(.46,.46,.49),'src_mag':(.50,.45,.39)},
                                      cull=False, background=BG, supersample=2))]
    for image, title in zip(images, ('SPORE grey box','Plague Doctor','Shipped source mesh')):
        C.caption(image, title)
    C.grid_sheet(images, 1, title='p90 silhouettes at matching scale').save(out/'gb-compare.png')


def check(charts):
    for part in (M.BODY, M.MAG, M.BOLT):
        lo, hi = bounds(points(charts, part))
        n = sum(len(c.T) for c in charts if c.part == part)
        print(f'{part}: {n:,} triangles, bounds {lo.round(4)} to {hi.round(4)} mm')
    n = sum(len(c.T) for c in charts)
    assert n <= 50_000, n
    print(f'{n:,} total triangles')

    mag = points(charts, M.MAG)
    mag_visual = mag
    if not isinstance(charts[0], C.RawChart):
        mag = np.vstack([mag, M.slot_anchors(charts)[('p90',1)]])
    else:
        slot = next(c for c in charts if c.part == M.MAG)
        tris = slot.T[(slot.T[:,0] != slot.T[:,1]) | (slot.T[:,1] != slot.T[:,2])]
        v = slot.P[tris]
        area = np.linalg.norm(np.cross(v[:,1]-v[:,0],v[:,2]-v[:,0]),axis=1)
        mag_visual = v[area>1e-12].reshape(-1,3)*1000
    lo,hi=bounds(mag)
    home=(lo+hi)*.5
    assert np.linalg.norm(home-D.MAG_HOME)<.01, home
    assert abs(lo[1]-M.MAG_Y[0])<.01 and abs(hi[1]-M.MAG_Y[1])<.01
    assert abs(lo[2]-M.MAG_Z[0])<.01 and abs(hi[2]-M.MAG_Z[1])<.01
    assert np.max(np.abs(mag_visual[mag_visual[:,2]>M.SLOT_Z[0],0])) < abs(M.SHUTTLE_X[1])
    top = points(charts,M.BODY)[:,1].max()
    offer = D.magazine_offer(top, lo[1])
    source_lo = C.read_meshbin('p90')[1][1][:,1].min()
    source_top = C.read_meshbin('p90')[0][1][:,1].max()
    assert np.linalg.norm(offer-D.magazine_offer(source_top,source_lo))<.01, offer
    assert (offer[1] + lo[1] - D.MAG_HOME[1] - top)*D.SCALE >= 35. - .01
    translated_offer = offer - (offer - np.asarray(D.OFFER))
    assert D.reach_ok(translated_offer, D.OFFER, D.OFFER_RADIUS)
    assert home[2]-offer[2]>=D.INSERT_TRAVEL and D.reach_ok(home,D.INSERT,D.INSERT_RADIUS)
    print(f'Magazine seat {home.round(4)} mm, live offer {offer.round(4)} mm, forward push {(home[2]-offer[2]):.3f} mm')
    shuttle = points(charts,M.BOLT)
    # Through the guide wall only the narrow stem is present. The paddle stays outboard.
    stem = shuttle[shuttle[:,0]>-42.]
    slo,shi=bounds(stem)
    assert slo[2]-D.BOLT_TRAVEL_MAX > M.SLOT_Z[0] and shi[2]<M.SLOT_Z[1]
    assert slo[1] > M.SLOT_Y[0] and shi[1]<M.SLOT_Y[1]
    for shift in (0., D.CHARGE_MIRROR):
        contact = np.asarray(D.CHARGING) + [shift,0,0]
        blo,bhi = bounds(shuttle+[shift,0,0])
        assert np.max(np.abs((blo+bhi)/2-contact))<.03
        for pull in (0.,D.BOLT_CYCLE,D.BOLT_TRAVEL_MAX):
            assert D.reach_ok(contact-[0,0,pull], contact, D.RACK_RADIUS)
    print(f'Both hands: rack reach 0 / 75 / 90 mm, stem at limit {slo[2]-D.BOLT_TRAVEL_MAX:.2f} to {shi[2]-D.BOLT_TRAVEL_MAX:.2f} mm')
    from .cx4 import _plane_cut
    body = [c for c in charts if c.part == M.BODY]
    for label, point in (('Primary', D.GLOVE), ('Support', D.SUPPORT)):
        contacts = sides_at(body, np.asarray(point))
        assert len(contacts)>=2 and contacts.min()<-17 and contacts.max()>17, (label, contacts)
        print(f'{label} glove contact spans x {contacts.min():.2f} to {contacts.max():.2f} mm')
    xy = _plane_cut(body, 0, 0)
    bridge = xy[((xy[:,2]<19.8)|(xy[:,2]>30.2)) & ((xy[:,2]<169)|(xy[:,2]>178))]
    assert (D.sight_height(bridge[:,2])-bridge[:,1]).min()>8
    mz = _plane_cut(body, 2, D.MUZZLE[2]-.25)
    r = np.linalg.norm(mz[:,:2]-D.MUZZLE[:2],axis=1).min()
    assert r>5
    print(f'Sight lane clear through bridge. Visual crown cavity radius {r:.2f} mm near muzzle datum.')


def do_bake(size, ss):
    from . import p90_paint as paint
    charts=M.build()
    scale, filled = C.atlas.pack(charts,size)
    out=WORK/f'repaint-bake-{size}-ss{ss}'
    out.mkdir(parents=True, exist_ok=True)
    baked=C.bake.bake(charts,paint.paint,size=size,ss=ss,cache_dir=str(WORK/'cache'),ao_groups=paint.AO_GROUPS)
    C.bake.save(baked,str(out/'albedo.png'),str(out/'surface.png'))
    for chart in charts:
        chart.metallic=paint.metallic(chart)
    print(f'{size} px at ss{ss}, {scale/1000/D.SCALE:.2f} px per world mm, atlas fill {filled:.2%}')
    return charts,out


def shader_for(directory):
    return C.pbr_shader(str(directory/'albedo.png'), str(directory/'surface.png'))


def painted_views(charts, shader, out):
    out.mkdir(parents=True, exist_ok=True)
    kw = dict(mode='pbr', shader=shader, background=BG, supersample=2)
    for view in ORTHO + PERSPECTIVES + DETAILS:
        show(charts, view, kw).save(out / f'spore-{view[0]}.png')
    reload_sheet(charts, out/'spore-reload-states.png', kw, 'SPORE reload states')


def distance_sheet(charts, shader, out):
    kw = dict(mode='pbr', shader=shader, background=BG, supersample=2)
    imgs = [show(charts, view, kw) for view in ORTHO[:2]]
    _, eye, target, fov, size = PERSPECTIVES[0]
    imgs.append(C.persp(charts, eye, target, size=size, fov=fov, ortho_half=HALF*.001, **kw))
    world_frame_width = 2 * HALF * D.SCALE / 1000
    tiles = []
    for name,img in zip(('Right','Left','Three-quarter'),imgs):
        arr = np.asarray(img).astype(np.int16)
        ys, xs = np.where(np.max(np.abs(arr - arr[0,0]), axis=2) > 12)
        frame_pixels = img.width
        img = img.crop((xs.min() - 8, ys.min() - 8, xs.max() + 9, ys.max() + 9))
        for meters in (1.5,3,6,10):
            scale = np.degrees(2 * np.arctan(world_frame_width / (2 * meters))) * 25 / frame_pixels
            small = img.resize((round(img.width * scale), round(img.height * scale)), Image.Resampling.LANCZOS)
            panel = Image.new('RGB', (560, 280), tuple(arr[0,0]))
            panel.paste(small, ((560 - small.width)//2, 28 + (252 - small.height)//2))
            C.caption(panel, f'{name}, {meters:g} m, {round((np.ptp(xs) + 1) * scale)} px', 17)
            tiles.append(panel)
    C.grid_sheet(tiles, 4, title='Quest 3 distance estimate at actual pixel size, 25 px per degree').save(out)


def compare(charts, shader, out):
    old, old_shader=C.installed_skin('p90','plague')
    ref, ref_shader=C.installed_skin('dt11','heirloom')
    rows=[('SPORE',charts,shader,D.SCALE),('Plague Doctor',old,old_shader,D.SCALE),('DT-11 Heirloom',ref,ref_shader,1.6)]
    limits=[bounds(1000*np.vstack([c.P for c in cs])) for _,cs,_,_ in rows]
    half=max((hi[2]-lo[2])*scale for (_,_,_,scale),(lo,hi) in zip(rows,limits))*.54
    sides,closeups,receivers=[],[],[]
    for i,((label,cs,sh,scale),(lo,hi)) in enumerate(zip(rows,limits)):
        ctr=(lo+hi)/2
        kw=dict(mode='pbr',shader=sh,background=BG,supersample=2)
        tile=show(cs, ('right',ctr,half/scale,(1920,630)),kw)
        C.caption(tile,label); sides.append(tile)
        target=(0,-37,-351) if i<2 else (0,25,30)
        eye=np.asarray(target)+np.array([240,99,124])/scale
        detail=show(cs,('detail',eye,target,50.,(1400,930)),kw)
        C.caption(detail,label); closeups.append(detail)
        target = (0, 76, 66) if i < 2 else (0, 25, 82)
        eye = np.asarray(target) + np.array([186, 45, 36]) / scale
        detail = show(cs, ('detail', eye, target, 50., (1400,930)), kw)
        C.caption(detail, label); receivers.append(detail)
    C.grid_sheet(sides,1,title='Side views at the same world scale').save(out/'compare-side.png')
    C.grid_sheet(closeups,3,title='Finish close-ups at the same world scale').save(out/'compare-closeups.png')
    C.grid_sheet(receivers,3,title='Receiver close-ups at the same world scale').save(out/'compare-receivers.png')
    p90_sides = []
    for label, cs, sh, _ in rows[:2]:
        tile = show(cs, ('right', CENTER, HALF, (1920, 900)),
                    dict(mode='pbr', shader=sh, background=BG, supersample=2))
        C.caption(tile, label)
        p90_sides.append(tile)
    C.grid_sheet(p90_sides, 1, title='SPORE and Plague Doctor at the same world scale').save(out/'compare-plague-doctor.png')


def p90_row(index):
    return next(row for row in index['profiles'] if row['id'] == 'p90')


def final():
    charts, directory = do_bake(2048, 2)
    check(charts)
    dest = Path(C.DEST)
    index_path = dest / 'index.json'
    # Use the normal exporter on a staging copy so the live index never lists both keys.
    with TemporaryDirectory(dir=WORK, prefix='spore-install-') as staging:
        stage = Path(staging)
        (stage / 'index.json').write_bytes(index_path.read_bytes())
        entry, stats = C.install_skin('p90', M, charts, str(directory), SKIN, LABEL, dest=staging)
        verify_files(stage, entry)
        with open(C.INDEX_LOCK, 'w') as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)
            source = index_path.read_bytes()
            index = json.loads(source)
            skins = p90_row(index)['skins']
            previous = skins[0]
            assert previous['id'] in (PREVIOUS_SKIN, SKIN), previous
            assert all(skin['id'] not in (PREVIOUS_SKIN, SKIN) for skin in skins[1:])
            same_geometry(dest / previous['file'], stage / entry['file'])

            updated = C._replace_row(source.decode('utf-8'), previous['id'], entry).encode('utf-8')
            skins[0] = entry
            assert json.loads(updated) == index
            assert C._replace_row(updated.decode('utf-8'), SKIN, previous).encode('utf-8') == source
            backup = ROOT / 'backup' / f'index.json.{time.strftime("%Y%m%d_%H%M")}.bak'
            with backup.open('xb') as output:
                output.write(source)

            for field in ASSET_FIELDS:
                name = entry[field]
                meta = name + '.meta'
                if previous['id'] == PREVIOUS_SKIN:
                    assert (stage / meta).read_bytes() != (dest / (previous[field] + '.meta')).read_bytes()
                os.replace(stage / name, dest / name)
                os.replace(stage / meta, dest / meta)
            C.texpack.write_atomic(str(index_path), updated)
            assert index_path.read_bytes() == updated
            print(f'Published {SKIN}; only its index entry changed. Backup: {backup}')
        print(stats)


def evidence(out):
    charts,shader=C.installed_skin('p90',SKIN)
    check(charts)
    painted_views(charts,shader,out)
    distance_sheet(charts,shader,out/'spore-distance.png')
    compare(charts,shader,out)


def same_geometry(previous, current):
    old, new = C.read_skinbin(previous), C.read_skinbin(current)
    assert old.keys() == new.keys()
    for slot, mesh in old.items():
        for field in ('P', 'N', 'T4', 'UV', 'T'):
            assert np.array_equal(mesh[field], new[slot][field]), (slot, field)
    print('All three slots match the prior mesh positions, normals, tangents, UVs and indices exactly.')


def verify_files(dest, skin):
    meshes = C.read_skinbin(dest/skin['file'])
    assert set(meshes)=={('p90',i) for i in range(3)}
    assert all(np.isfinite(mesh['P']).all() and np.isfinite(mesh['UV']).all() for mesh in meshes.values())
    check([C.RawChart(f'{art}#{i}',mesh,f'{art}#{i}') for (art,i),mesh in meshes.items()])

    maps = [dest/skin[key] for key in ('albedo','surface')]
    for path in maps:
        with Image.open(path) as image:
            assert image.size==(2048,2048) and image.mode=='RGBA'
            image.verify()
    assert skin['crc']==[C.texpack.crc32_file(path) for path in maps]
    for key, size, fmt, mips in (('astc',2048,C.texpack.FMT_ASTC,12),('proxy',64,C.texpack.FMT_RGBA32,7)):
        records = C.texpack.read(dest/skin[key])
        assert len(records)==2
        for i, record in enumerate(records):
            assert (record['kind'],record['crc'],record['width'],record['height'])==(i,skin['crc'][i],size,size)
            assert (record['format'],record['mips'],record['linear'])==(fmt,mips,bool(i))
            assert record['block']==(C.texpack.BLOCKS[('albedo','surface')[i]] if key=='astc' else (1,1))
        print(f'{key}: both {size} x {size} maps, {mips} mips, CRCs match the installed PNGs')
    for key in ASSET_FIELDS:
        meta = dest/(skin[key]+'.meta')
        assert f'guid: {C._guid(skin[key])}\n' in meta.read_text()


def verify():
    dest = Path(C.DEST)
    row = p90_row(json.loads((dest/'index.json').read_bytes()))
    baseline = p90_row(json.loads(min((ROOT/'backup').glob('index.json.*.bak')).read_bytes()))
    assert row['skins'][0]['id'] == SKIN
    assert row['skins'][1:] == baseline['skins']
    assert dict(row, skins=baseline['skins']) == baseline
    skin = row['skins'][0]
    verify_files(dest, skin)
    for key in ('astc', 'proxy'):
        report = C.texpack.verify(dest / skin['albedo'], dest / skin['surface'],
                                  dest / skin[key], levels_checked=(0, 2, 6))
        print(json.dumps(report))
    print('p90 skin order:', [s['id'] for s in row['skins']])


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('command', choices=('greybox','stats','look','final','evidence','verify'))
    parser.add_argument('out', type=Path, nargs='?')
    args=parser.parse_args()
    if args.command=='greybox':
        greybox(args.out or ROOT/'greybox')
    elif args.command=='stats':
        check(M.build())
    elif args.command=='look':
        charts,directory=do_bake(2048,1)
        out=args.out or WORK/'repaint-look'
        shader=shader_for(directory)
        painted_views(charts,shader,out)
        distance_sheet(charts,shader,out/'spore-distance.png')
        compare(charts,shader,out)
    elif args.command=='final':
        final()
    elif args.command=='evidence':
        evidence(args.out or EVIDENCE)
    else:
        verify()


if __name__=='__main__':
    main()

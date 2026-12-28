"""Warp Speed 0.2.0 items: the painted-item pipeline shared by every builder in this folder.

charts (fine.kit / speedfine.shapes, millimetres in, metres out)  ->  atlas.pack  ->  bake.bake(paint)  ->
write_fine(): the consumable/supply meshbin with FineMagic (read by Consumables/V020FineItems.cs), the PNGs embedded.

Part grouping: chart.part is the game part name; chart.tags['prep'] is the preparation (0 body, 1 Cap hidden once
opened, 2 shown once opened). Metal is per chart (paint returns 'metallic').
Run with /home/you/miniconda3/envs/gunskins/bin/python under systemd-run (MemoryMax 8G).
"""
import io, json, os, shutil, struct, sys, time
import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path: sys.path.insert(0, HERE)
SPEEDFINE = '/home/you/ashfall/speed/tools/speed-weapons'
if SPEEDFINE not in sys.path: sys.path.insert(0, SPEEDFINE)
import itemio  # noqa: E402  (puts fine on the path)
from fine import atlas, bake, export, kit, view, shade, noise  # noqa: E402,F401
from speedfine import shapes as S  # noqa: E402,F401
from speedfine import common as C  # noqa: E402,F401

FINE_MAGIC = 0x52323346
WORK = '/home/you/ashfall/campaign/speed/v020/assets/work'
EVID = '/home/you/ashfall/campaign/speed/v020/assets/evidence'
BACKUP = '/home/you/ashfall/campaign/speed/v020/assets/backup'
os.makedirs(WORK, exist_ok=True); os.makedirs(EVID, exist_ok=True); os.makedirs(BACKUP, exist_ok=True)
STAMP = time.strftime('%Y%m%d_%H%M')


def srgb(h): return noise.srgb(h)


def prep_of(c): return int(c.tags.get('prep', 0)) if c.tags else 0


def bake_item(name, charts, paint, size=1024, ss=2, ao_groups=None, log=print):
    """Packs and bakes; returns (result, albedo_png, surface_png) with the PNGs saved in WORK/name/."""
    d = os.path.join(WORK, name); os.makedirs(d, exist_ok=True)
    kit.validate(charts) if hasattr(kit, 'validate') else None
    atlas.pack(charts, size=size, gutter=4)
    if ao_groups is None: ao_groups = ((lambda c: True, lambda c: True),)
    res = bake.bake(charts, paint, size=size, ss=ss, cache_dir=d, ao_groups=ao_groups, wear_groups=lambda c: c.part, log=log)
    a = os.path.join(d, 'albedo.png'); s = os.path.join(d, 'surface.png'); bake.save(res, a, s)
    return res, a, s


def write_fine(path_noext, manifest, charts, albedo_png, surface_png, backup=True):
    """Writes <path>.meshbin (FineMagic) and <path>.json. Backs up the old pair to BACKUP first (outside StreamingAssets)."""
    if backup:
        for ext in ('.meshbin', '.json'):
            src = path_noext + ext
            if os.path.exists(src):
                dst = os.path.join(BACKUP, os.path.basename(path_noext) + '.' + STAMP + ext + '.bak')
                if not os.path.exists(dst): shutil.copy2(src, dst)
    groups = {}
    for c in charts:
        if not len(c.T): continue
        groups.setdefault((c.part, prep_of(c)), []).append(c)
    out = [struct.pack('<iI', FINE_MAGIC, len(groups))]; tris = 0; verts = 0
    for (part, prep), cs in groups.items():
        Ps, Ns, T4s, UVs, Ms, Ts = [], [], [], [], [], []; base = 0
        for c in cs:
            P, N, T4, UV, M, T = export.mesh_arrays(c)
            Ps.append(P); Ns.append(N); T4s.append(T4); UVs.append(UV); Ms.append(M); Ts.append(T + base); base += len(P)
        P = np.vstack(Ps); N = np.vstack(Ns); T4 = np.vstack(T4s); UV = np.vstack(UVs); M = np.concatenate(Ms); T = np.vstack(Ts).reshape(-1)
        assert len(P) < 65000, (part, len(P))
        nb = part.encode()
        out.append(struct.pack('<i', len(nb)) + nb + struct.pack('<iii', len(P), len(T), prep))
        out.append(np.hstack([P, N, T4, UV, M[:, None]]).astype('<f4').tobytes()); out.append(T.astype('<i4').tobytes())
        tris += len(T) // 3; verts += len(P)
    for png in (albedo_png, surface_png):
        b = open(png, 'rb').read(); out.append(struct.pack('<i', len(b)) + b)
    man = dict(manifest); man.setdefault('materials', []); man['fine'] = True
    tmp = path_noext + '.meshbin.tmp'; open(tmp, 'wb').write(b''.join(out)); os.replace(tmp, path_noext + '.meshbin')
    tmp = path_noext + '.json.tmp'; open(tmp, 'w', newline='\n').write(json.dumps(man, indent=2) + '\n'); os.replace(tmp, path_noext + '.json')
    return dict(parts=len(groups), triangles=tris, vertices=verts, bytes=os.path.getsize(path_noext + '.meshbin'))


def read_fine(path_noext):
    """Charts (RawChart) + albedo/surface images from an installed fine item (to verify what the game will read)."""
    b = open(path_noext + '.meshbin', 'rb').read(); magic, count = struct.unpack_from('<iI', b, 0); assert magic == FINE_MAGIC
    off = 8; charts = []
    for _ in range(count):
        ln, = struct.unpack_from('<i', b, off); off += 4; name = b[off:off + ln].decode(); off += ln
        nv, nt, prep = struct.unpack_from('<iii', b, off); off += 12
        d = np.frombuffer(b, '<f4', nv * 13, off).reshape(nv, 13).astype(np.float64); off += nv * 52
        T = np.frombuffer(b, '<i4', nt, off).reshape(-1, 3).astype(np.int64); off += nt * 4
        rc = C.RawChart(name, dict(P=d[:, :3], N=d[:, 3:6], T4=d[:, 6:10], UV=d[:, 10:12], M=d[:, 12], T=T), name)
        rc.tags = {'prep': prep}; charts.append(rc)
    imgs = []
    for _ in range(2):
        ln, = struct.unpack_from('<i', b, off); off += 4; imgs.append(Image.open(io.BytesIO(b[off:off + ln])).convert('RGBA')); off += ln
    assert off == len(b)
    return charts, imgs[0], imgs[1]


def shader_for(albedo, surface):
    sh = C.pbr_shader(albedo, surface)
    return sh


def render_pbr(charts, sh, eye, target, size=(800, 800), fov=30, bg=(.30, .32, .36), up=(0, 1, 0), hide_prep=(2,)):
    vis = [c for c in charts if prep_of(c) not in hide_prep]
    C.prime(sh, vis)
    return view.render(vis, tuple(eye), tuple(target), size=size, fov=fov, mode='pbr', shader=sh, background=bg, cull=False, up=up)


def views(charts, sh, center, radius, label, bg=(.30, .32, .36), hide_prep=(2,)):
    """1:1 hand view (0.45 m), three-quarter turntable views and a 6 m view at Quest 3 angular resolution (~25 px/deg).
    Returns dict of PIL images."""
    c = np.asarray(center, float); out = {}
    for k, az in enumerate((35, 155, 275)):
        a = np.radians(az); d = np.array([np.sin(a), .45, -np.cos(a)]); d /= np.linalg.norm(d)
        out['turn%d' % k] = render_pbr(charts, sh, c + d * .45, c, size=(700, 700), fov=2 * np.degrees(np.arctan(radius * 1.25 / .45)), bg=bg, hide_prep=hide_prep)
    d = np.array([.5, .25, -.83]); d /= np.linalg.norm(d)
    # 6 m: 400 px across 16 degrees = 25 px/deg (Quest 3 is about 25 px/deg at centre)
    out['6m'] = render_pbr(charts, sh, c + d * 6.0, c, size=(400, 400), fov=16, bg=bg, hide_prep=hide_prep)
    # 1:1 at arm's length: 0.45 m, 60 degrees at 25 px/deg = 1500 px; crop the middle 700 px
    big = render_pbr(charts, sh, c + d * .45, c, size=(1500, 1500), fov=60, bg=bg, hide_prep=hide_prep)
    out['hand1to1'] = big.crop((400, 400, 1100, 1100))
    return out


def old_views(path_noext, center, radius, bg=(.30, .32, .36)):
    man, parts = itemio.read_item(path_noext)
    ch, col = itemio.charts_of(man, parts)
    c = np.asarray(center, float); out = {}
    d = np.array([.5, .25, -.83]); d /= np.linalg.norm(d)
    out['6m'] = itemio.render(ch, col, tuple(c + d * 6.0), tuple(c), size=(400, 400), fov=16, bg=bg)
    a = np.radians(35); e = np.array([np.sin(a), .45, -np.cos(a)]); e /= np.linalg.norm(e)
    out['turn0'] = itemio.render(ch, col, tuple(c + e * .45), tuple(c), size=(700, 700), fov=2 * np.degrees(np.arctan(radius * 1.25 / .45)), bg=bg)
    return out


def label(img, text, size=20):
    img = img.copy(); C.caption(img, text, size); return img


def compare_sheet(name, old, new, title, path):
    """old/new: dicts from old_views/views. One row old, one row new; 6 m views shown at 1:1 pixels."""
    W = 700; tiles = []
    def pad(im, w=W, h=W):
        o = Image.new('RGB', (w, h), (20, 20, 22)); o.paste(im, ((w - im.size[0]) // 2, (h - im.size[1]) // 2)); return o
    row1 = [label(pad(old['turn0']), 'OLD %s  (arm\'s length)' % name), label(pad(old['6m']), 'OLD at 6 m (1:1 px, ~25 px/deg)')]
    row2 = [label(pad(new['turn0']), 'NEW (arm\'s length)'), label(pad(new['6m']), 'NEW at 6 m (1:1 px)')]
    sheet = C.grid_sheet(row1 + row2 + [label(pad(new['turn1']), 'NEW turn'), label(pad(new['hand1to1']), 'NEW 1:1 at 0.45 m')], 2, title=title)
    sheet.save(path); return path

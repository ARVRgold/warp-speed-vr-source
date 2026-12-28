"""What every SPEED hand-built gun shares: paths, the in-game source mesh, datum overlays, offline renders, install.

Model space is Unity's: x right, y up, z forward (muzzle), left-handed; metres in files, millimetres in builders.
Run everything with the `gunskins` conda env: /home/you/miniconda3/envs/gunskins/bin/python (numpy, scipy, pillow,
moderngl; headless EGL on the GPU).
"""
import fcntl, json, os, struct, sys, time, uuid
import numpy as np
from PIL import Image, ImageDraw, ImageFont

GUNSKINS = '/home/you/ashfall/tools/gunskins'
if GUNSKINS not in sys.path: sys.path.insert(0, GUNSKINS)
from fine import kit, view, shade, atlas, bake, export, texpack  # noqa: E402

SPEED = '/home/you/ashfall/speed'
STREAM = SPEED + '/Assets/StreamingAssets/PlayableR23/'
HW = STREAM + 'HandsWeapons/'
DEST = STREAM + 'WeaponSkins/'
INDEX_LOCK = '/home/you/ashfall/campaign/skins-index.lock'
META = 'fileFormatVersion: 2\nguid: %s\nDefaultImporter:\n  externalObjects: {}\n  userData: \n  assetBundleName: \n  assetBundleVariant: \n'
GENERIC_IDS = {'original', 'classic', 'factory', 'woodland', 'desert', 'arctic', 'crimson', 'steel', 'gold'}
BG = (.30, .32, .36)


# ------------------------------------------------------------------------------------------------ source mesh
def read_meshbin(name, directory=HW):
    """The game's own art for a gun: [(part name, P mm (n,3), T (m,3))], parts in slot order."""
    manifest = json.load(open(directory + name + '.json'))
    b = open(directory + name + '.meshbin', 'rb').read()
    magic, count = struct.unpack_from('<iI', b, 0); assert magic == 0x5232334d, name
    off = 8; out = []; names = manifest.get('parts') or []
    for p in range(count):
        nv, nt, mi = struct.unpack_from('<iii', b, off); off += 12
        data = np.frombuffer(b, dtype='<f4', count=nv * 8, offset=off).reshape(nv, 8); off += nv * 32
        idx = np.frombuffer(b, dtype='<i4', count=nt, offset=off).reshape(-1, 3); off += nt * 4
        out.append(('%s/%d' % (names[p] if p < len(names) else name, p), data[:, :3].astype(np.float64) * 1000, idx.astype(np.int64)))
    return out


def source_charts(name, directory=HW):
    """The source art as charts (flat review colours, no UVs) so `view.render` can draw it next to ours."""
    charts = []
    for k, (pname, P, T) in enumerate(read_meshbin(name, directory)):
        a, b, c = P[T[:, 0]], P[T[:, 1]], P[T[:, 2]]; fn = np.cross(b - a, c - a)
        N = np.zeros_like(P)
        for i in range(3): np.add.at(N, T[:, i], fn)
        N /= np.maximum(1e-9, np.linalg.norm(N, axis=1, keepdims=True))
        ch = kit.Chart(pname, P * .001, N, np.zeros((len(P), 2)), T, '%s#%d' % (name, k), 'src_mag' if pname.startswith('Magazine') else 'src', 'src')
        charts.append(ch)
    return charts


# ------------------------------------------------------------------------------------------------ cameras
VIEWS = {  # name: (eye direction from the target, up vector). Screen right is +z (muzzle) for right/top/bottom.
    'right': ((1, 0, 0), (0, 1, 0)), 'left': ((-1, 0, 0), (0, 1, 0)), 'top': ((0, 1, 0), (-1, 0, 0)),
    'bottom': ((0, -1, 0), (1, 0, 0)), 'front': ((0, 0, 1), (0, 1, 0)), 'rear': ((0, 0, -1), (0, 1, 0)),
}


class Ortho:
    """An orthographic camera in model space with a projector for overlays. target and half in mm."""

    def __init__(self, view_name, target_mm, half_mm, size=(1600, 700)):
        d, up = VIEWS[view_name]; self.d = np.asarray(d, float); self.up = np.asarray(up, float)
        self.target = np.asarray(target_mm, float); self.half = float(half_mm); self.size = size
        f = -self.d; r = np.cross(self.up, f); self.r = r / np.linalg.norm(r); self.u = np.cross(f, self.r)

    def eye_target(self):
        t = self.target * .001; return tuple(t + self.d * 2.0), tuple(t)

    def render(self, charts, **kw):
        eye, tgt = self.eye_target()
        return view.render(charts, eye, tgt, size=self.size, ortho_half=self.half * .001, up=tuple(self.up), **kw)

    def px(self, p_mm):
        p = np.asarray(p_mm, float) - self.target; W, H = self.size
        x = W / 2 + (p @ self.r) / self.half * W / 2; y = H / 2 - (p @ self.u) / (self.half * H / W) * H / 2
        return x, y

    def mm_per_px(self):
        return 2 * self.half / self.size[0]


def font(size=14):
    for f in ('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', '/usr/share/fonts/TTF/DejaVuSans.ttf'):
        if os.path.exists(f): return ImageFont.truetype(f, size)
    return ImageFont.load_default()


def overlay_datums(img, cam, datums, grid=50, label=True):
    """Draws a millimetre grid and the gun's gameplay datums. datums: [(label, (x, y, z) mm, colour, radius mm or box)]."""
    d = ImageDraw.Draw(img, 'RGBA'); W, H = img.size; f = font(13)
    if grid:
        lo = cam.target - cam.half * 1.2; hi = cam.target + cam.half * 1.2
        for axis_vec in (cam.r, cam.u):
            ax = int(np.argmax(np.abs(axis_vec)))
            for v in np.arange(np.floor(lo[ax] / grid) * grid, hi[ax] + grid, grid):
                p0 = cam.target.copy(); p0[ax] = v; x, y = cam.px(p0)
                col = (255, 255, 255, 70 if v % (grid * 2) == 0 else 30)
                if axis_vec is cam.r: d.line([(x, 0), (x, H)], fill=col)
                else: d.line([(0, y), (W, y)], fill=col)
                if v % (grid * 2) == 0:
                    if axis_vec is cam.r: d.text((x + 2, H - 16), '%d' % v, fill=(255, 255, 255, 140), font=f)
                    else: d.text((2, y + 1), '%d' % v, fill=(255, 255, 255, 140), font=f)
    for item in datums:
        name, p, col, shape = item
        if isinstance(shape, (tuple, list)):  # box half sizes (mm)
            c = np.asarray(p, float); hs = np.asarray(shape, float)
            corners = np.array([[sx, sy, sz] for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)]) * hs + c
            pts = np.array([cam.px(q) for q in corners]); d.rectangle([pts[:, 0].min(), pts[:, 1].min(), pts[:, 0].max(), pts[:, 1].max()], outline=col + (255,), width=2)
            x, y = cam.px(c)
        else:
            x, y = cam.px(p); r = shape / cam.mm_per_px() if shape else 5
            d.ellipse([x - r, y - r, x + r, y + r], outline=col + (230,), width=2); d.line([(x - 6, y), (x + 6, y)], fill=col + (255,), width=2); d.line([(x, y - 6), (x, y + 6)], fill=col + (255,), width=2)
        if label: d.text((x + 7, y - 17), name, fill=col + (255,), font=f)
    return img


def caption(img, text, size=18):
    d = ImageDraw.Draw(img, 'RGBA'); f = font(size); d.rectangle([0, 0, img.size[0], size + 10], fill=(0, 0, 0, 150)); d.text((8, 4), text, fill=(240, 240, 240, 255), font=f)
    return img


def grid_sheet(images, cols, pad=6, bg=(20, 20, 22), title=None, title_size=26):
    w = max(i.size[0] for i in images); h = max(i.size[1] for i in images); rows = (len(images) + cols - 1) // cols
    top = title_size + 16 if title else 0
    out = Image.new('RGB', (cols * (w + pad) + pad, rows * (h + pad) + pad + top), bg)
    if title: ImageDraw.Draw(out).text((pad + 4, 6), title, fill=(240, 240, 240), font=font(title_size))
    for k, im in enumerate(images):
        out.paste(im, (pad + (k % cols) * (w + pad), top + pad + (k // cols) * (h + pad)))
    return out


# ------------------------------------------------------------------------------------------------ pbr preview
def pbr_shader(albedo_png, surface_png, rig='studio'):
    """The game shader port (fine/shade.py) with SPEED's review light: warm key from the upper right front, cool fill."""
    sh = shade.Shader(albedo_png, surface_png)
    sh.light_dir = np.array([.45, .72, .35]); sh.light_color = np.array([1.0, .97, .92]) * 2.2
    sh.fill_dir = np.array([-.65, .3, -.5]); sh.fill_color = np.array([.6, .68, .78]) * .75
    return sh


def persp(charts, eye_mm, target_mm, size=(1200, 700), fov=28, **kw):
    return view.render(charts, tuple(np.asarray(eye_mm, float) * .001), tuple(np.asarray(target_mm, float) * .001), size=size, fov=fov, **kw)


def moved(charts, parts, dz=0.0, dy=0.0, dx=0.0):
    """Copies of the charts with the ones in `parts` translated (mm): reload states for previews."""
    import copy
    out = []
    for c in charts:
        if c.part in parts:
            d = copy.copy(c); d.P = c.P + np.array([dx, dy, dz]) * .001; out.append(d)
        else: out.append(c)
    return out


# ------------------------------------------------------------------------------------------------ install into SPEED
def _guid(name): return uuid.uuid5(uuid.NAMESPACE_URL, 'ashfall-speed/weaponskins/' + name).hex


def install_skin(profile, model, charts, bake_dir, skin_id, label, first=True, dest=DEST, log=print):
    """Installs one painted skin into SPEED with its OWN skinbin (`<gun>-<skin>.skinbin`, the per-skin `file` of the
    index entry), so other skins of the same gun keep their geometry. Writes each file beside its target and renames
    it into place; then, under the skins-index lock, inserts or replaces only this skin's entry in the gun's
    `skins` list (first in the list = the gun's default when `first`), editing index.json bytes in place so no other
    row changes. Returns (entry, stats)."""
    assert skin_id not in GENERIC_IDS and skin_id == skin_id.lower() and skin_id.isalnum(), skin_id
    index_path = os.path.join(dest, 'index.json')

    def row_of(index):
        rows = [r for r in index['profiles'] if r['id'] == profile]; assert rows, 'no index row for ' + profile
        for art in rows[0]['arts']:  # every slot this skin fills must sit at the offset the game uses
            for part in art['parts']:
                off = export.slot_offset(model.ART_OFFSET, art['name'], part['index'])
                assert np.allclose(part['offset'], off), ('offset differs from the index', art['name'], part, list(off))
        return rows[0]
    row_of(json.load(open(index_path)))

    slot_meshes = export.slots(charts, model.EMPTY_SLOTS, model.ART_OFFSET)
    add_anchors(slot_meshes, model.slot_anchors(charts) if hasattr(model, 'slot_anchors') else {}, model.ART_OFFSET)
    base = '%s-%s' % (profile, skin_id)
    names = dict(file=base + '.skinbin', albedo=base + '-albedo.png', surface=base + '-surface.png', astc=base + '.r26t', proxy=base + '-proxy.r26t')
    tmp = lambda n: os.path.join(dest, n + '.tmp')  # noqa: E731
    staged = []
    stats = export.write_skinbin(tmp(names['file']), slot_meshes); staged.append(names['file'])
    for key, src in (('albedo', 'albedo.png'), ('surface', 'surface.png')):
        Image.open(os.path.join(bake_dir, src)).save(tmp(names[key]), format='PNG', optimize=True); staged.append(names[key])
    entry = dict(id=skin_id, label=label, file=names['file'], albedo=names['albedo'], surface=names['surface'])
    assert texpack.available(), 'astcenc missing (%s): the Quest would decode PNGs' % texpack.ASTCENC
    a_png, s_png = tmp(names['albedo']), tmp(names['surface'])
    open(tmp(names['astc']), 'wb').write(texpack.astc_record(a_png, 'albedo') + texpack.astc_record(s_png, 'surface'))
    open(tmp(names['proxy']), 'wb').write(texpack.proxy_record(a_png, 'albedo') + texpack.proxy_record(s_png, 'surface'))
    staged += [names['astc'], names['proxy']]
    entry.update(astc=names['astc'], proxy=names['proxy'], crc=[texpack.crc32_file(a_png), texpack.crc32_file(s_png)])
    for n in staged:
        os.replace(tmp(n), os.path.join(dest, n))
        meta = os.path.join(dest, n + '.meta')
        if not os.path.exists(meta): open(meta, 'w', newline='\n').write(META % _guid(n))
    with open(INDEX_LOCK, 'w') as lk:
        fcntl.flock(lk, fcntl.LOCK_EX)
        text = open(index_path).read(); index = json.loads(text); row = row_of(index)
        skins = [s for s in row.get('skins', []) if s['id'] != skin_id]
        skins = [entry] + skins if first else skins + [entry]
        new_row = dict(row); new_row['skins'] = skins
        text2 = _replace_row(text, profile, new_row)
        assert json.loads(text2)['profiles'] == [new_row if r['id'] == profile else r for r in index['profiles']], 'index edit changed another row'
        t = index_path + '.tmp'; open(t, 'w', newline='\n').write(text2); os.replace(t, index_path)
    sizes = {n: os.path.getsize(os.path.join(dest, n)) for n in staged}
    per_slot = {'%s#%d' % k: dict(vertices=int(len(v['P'])), triangles=int(len(v['T']))) for k, v in sorted(slot_meshes.items())}
    log(json.dumps(dict(profile=profile, entry=entry, triangles=stats['triangles'], vertices=stats['vertices'], bytes=sizes)))
    return entry, dict(stats, bytes=sizes, slots=per_slot)


def add_anchors(slot_meshes, anchors, art_offset_mm):
    """Datum anchors: one degenerate (zero-area, never drawn) triangle per point (model mm) added to a slot mesh, so
    the mesh bounds the game reads (Unity RecalculateBounds) reach that point. The MP5 uses one to put its curved
    magazine's bounds centre on the game's magazine home, which is the source magazine's bounds centre: the game
    holds a loose skin magazine by its bounds centre (R26WeaponSkins.Apply) and seats it there."""
    for key, pts in anchors.items():
        d = slot_meshes[key]; off = export.slot_offset(art_offset_mm, key[0], key[1])
        for p in pts:
            n = len(d['P']); q = np.asarray(p, float) * .001 - off      # slot_offset is in metres
            d['P'] = np.vstack([d['P'], [q, q, q]]); d['N'] = np.vstack([d['N'], [[0, 1, 0]] * 3]); d['T4'] = np.vstack([d['T4'], [[1, 0, 0, 1]] * 3])
            d['UV'] = np.vstack([d['UV'], [d['UV'][0]] * 3]); d['M'] = np.concatenate([d['M'], [0, 0, 0]]); d['T'] = np.vstack([d['T'], [[n, n + 1, n + 2]]])
    return slot_meshes


def _replace_row(text, profile, new_row):
    """Replaces one profile object in index.json's text, keeping every other byte. The file is json.dump(indent=1)."""
    key = '"id": "%s"' % profile; i = text.index(key)
    start = text.rindex('{', 0, i); depth = 0; j = start
    while True:
        ch = text[j]
        if ch == '"':  # skip strings
            j += 1
            while text[j] != '"': j += 2 if text[j] == '\\' else 1
        elif ch == '{': depth += 1
        elif ch == '}':
            depth -= 1
            if depth == 0: break
        j += 1
    line_start = text.rindex('\n', 0, start) + 1; indent = text[line_start:start]
    dumped = json.dumps(new_row, indent=1).replace('\n', '\n' + indent)
    return text[:start] + dumped + text[j + 1:]


# ------------------------------------------------------------------------------------------------ installed skins
def read_skinbin(path):
    """Version 2 skinbin -> {(art, index): dict(P m, N, T4, UV, M 0..1, T)} in each slot's own frame."""
    b = open(path, 'rb').read(); magic, version, count = struct.unpack_from('<4sii', b, 0); assert magic == b'R26S' and version == 2, path
    off = 12; out = {}
    dt = np.dtype([('p', '<f4', 3), ('n', '<f4', 3), ('t', '<f4', 4), ('uv', '<f4', 2), ('m', 'u1', 4)])
    for _ in range(count):
        ln, = struct.unpack_from('<i', b, off); off += 4; art = b[off:off + ln].decode(); off += ln
        index, nv, ni = struct.unpack_from('<iii', b, off); off += 12
        v = np.frombuffer(b, dtype=dt, count=nv, offset=off); off += nv * dt.itemsize
        T = np.frombuffer(b, dtype='<i4', count=ni, offset=off).reshape(-1, 3).astype(np.int64); off += ni * 4
        out[(art, index)] = dict(P=v['p'].astype(np.float64), N=v['n'].astype(np.float64), T4=v['t'].astype(np.float64), UV=v['uv'].astype(np.float64), M=v['m'][:, 0] / 255.0, T=T)
    assert off == len(b), path
    return out


class RawChart:
    """An installed slot mesh that the offline PBR shader can draw (its arrays are already final)."""

    def __init__(self, name, d, part, offset_m=(0, 0, 0)):
        self.name = name; self.material = 'raw'; self.group = 'raw'; self.part = part
        self.P = d['P'] + np.asarray(offset_m, float); self.N = d['N']; self.T4 = d['T4']; self.UV = d['UV']; self.M = d['M']; self.T = d['T']


def prime(shader, charts):
    """Uploads RawCharts into the shader's buffer cache (shade.Shader.draw would otherwise ask the atlas for UVs)."""
    c = view.ctx()
    keep = shader.__dict__.setdefault('_alive', [])   # the cache is keyed by id(): a freed copy's id gets reused by the next copy, which would then draw the old mesh
    for ch in charts:
        if isinstance(ch, RawChart) and id(ch) not in shader.cache and len(ch.T):
            keep.append(ch)
            data = np.hstack([ch.P, ch.N, ch.T4, ch.UV, ch.M[:, None]]).astype('f4')
            vbo = c.buffer(data.tobytes()); ibo = c.buffer(ch.T.astype('i4').tobytes())
            shader.cache[id(ch)] = c.vertex_array(shader.prog, [(vbo, '3f 3f 4f 2f 1f', 'in_pos', 'in_nrm', 'in_tan', 'in_uv', 'in_metal')], ibo)
    return charts


def installed_skin(profile, skin_id, dest=DEST, code_rest=None):
    """(raw charts, shader) for a skin already in WeaponSkins/: its own .skinbin (per-skin `file`) or the gun's.
    code_rest: {(art, index): offset mm} for code-built slots authored in model space (none needed: mk18#7 is model space)."""
    index = json.load(open(os.path.join(dest, 'index.json'))); row = [r for r in index['profiles'] if r['id'] == profile][0]
    skin = [s for s in row['skins'] if s['id'] == skin_id][0]
    path = os.path.join(dest, skin.get('file') or row['file']); meshes = read_skinbin(path)
    offs = {}
    for art in row['arts']:
        for part in art['parts']: offs[(art['name'], part['index'])] = part['offset']
    charts = [RawChart('%s#%d' % k, d, '%s#%d' % k, offs.get(k, (0, 0, 0))) for k, d in sorted(meshes.items()) if len(d['T'])]
    sh = pbr_shader(os.path.join(dest, skin['albedo']), os.path.join(dest, skin['surface']))
    return prime(sh, charts), sh

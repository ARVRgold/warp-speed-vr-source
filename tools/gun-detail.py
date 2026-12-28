#!/usr/bin/env python3
"""Simpler versions of every gun, blade, grenade, snack and ammo box for when it is small on screen: writes the detail.bin beside the models (0.5.2, read by HandsWeapons/V052GunDetail.cs).

A version is a shorter list of triangles over the same vertices; the full model is not touched. For every part of every gun:
  1. tools/meshoptimizer (MIT, Arseny Kapoulkine) makes candidates with different error limits and weights;
  2. each candidate and the full part are drawn with their paint from eight sides, at the size of the headset's pixels, and compared: from which
     distance do the two look the same?
  3. the few versions that save the most from 3 to 40 m are kept, with the line by which the engine picks one (Mesh LOD), never too early.
The engine's own generator (MeshLodUtility) was tried first: it closed the hole in a rifle's stock, and its rule kept 22,000 triangles of a
pistol up to 40 m. "No point moves by more than a pixel" was tried too: thin barrels went missing at 20 m.

  /home/you/miniconda3/envs/pit/bin/python tools/gun-detail.py [--of guns|blades|grenades|snacks|supplies] [--out file] [--only text] [--show]
The guns take about 5 minutes on all cores, the others less than one. Run it again when a .skinbin or .meshbin changes (release-check.py
compares the checksums), then the check: V052GunLods.Run in the editor.
"""
import argparse, ctypes, glob, json, math, os, struct, subprocess, tempfile, zlib
os.environ.setdefault('OMP_NUM_THREADS', '1'); os.environ.setdefault('OPENBLAS_NUM_THREADS', '1')
from concurrent.futures import ProcessPoolExecutor
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(os.path.dirname(HERE), 'Assets/StreamingAssets/PlayableR23/WeaponSkins/')
HEIGHT, FOV = 1760, 96                                                               # one eye of a Quest 3 at the size the game draws
PIXEL = 2 * math.tan(math.radians(FOV / 2)) / HEIGHT                                 # its size one meter away, in m
GRID = .001                                                                          # a ray every millimeter: three to a pixel at the nearest distance
DISTANCES = [2.5, 3.2, 4, 5, 6.3, 8, 10, 12.5, 16, 20, 25, 32, 40, 60, 90, 130, 200]
NEAR_GRID = .0004; NEAR = [1, 1.25, 1.6, 2] + DISTANCES                              # the same for small things, which get simple sooner
SIDES = [(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (1, .6, .5), (-1, .6, -.5), (.4, .5, -1)]
LIMIT = (.10, .08)                                                                   # outline, color: the most that three by three pixels may differ, of 1
ERRORS = (.0003, .0006, .0012, .0025, .005, .010, .02); WEIGHTS = (0, .02, .1)       # candidates: m, how much a turned surface counts


THINGS = {                                                                           # --of: folder, models in it (.meshbin); the guns come from WeaponSkins/*.skinbin
    'blades': ('HandsWeapons', 'katana excalibur cyberblade knife scorch'),            # not the inked ones (axe, records, shirtgun): their hard light edges move
    'grenades': ('Explosives', 'frag shieldgrenade'),                                  # not the zone: its red core shows through the cage, and parts are compared alone
    'snacks': ('Consumables', 'banana shaker soda'),
    'supplies': ('Consumables/Supplies', 'backpack builds pistol rifle shells smg sniper')}


def things(of):
    """The same for the other models: key -> vertices, normals, places in the picture, triangles; the files; key -> picture or color; the parts drawn from both sides"""
    folder = os.path.dirname(ROOT[:-1]) + '/' + THINGS[of][0] + '/'; out = {}; files = []; looks = {}; both = set()
    for name in THINGS[of][1].split():
        b = open(folder + name + '.meshbin', 'rb').read(); files.append((name + '.meshbin', zlib.crc32(b))); magic, n = struct.unpack_from('<ii', b, 0); q = 8; mine = []; fine = magic == 0x52323346; assert fine or magic == 0x5232334d, name
        surfaces = [] if fine else json.load(open(folder + name + '.json'))['materials']; wide = 13 if fine else 8
        for i in range(n):
            if fine: q += 4 + struct.unpack_from('<i', b, q)[0]
            nv, ni, mi = struct.unpack_from('<iii', b, q); q += 12; raw = np.frombuffer(b, '<f4', nv * wide, q).reshape(nv, wide); q += nv * wide * 4; t = np.frombuffer(b, '<i4', ni, q).reshape(-1, 3); q += ni * 4; at = 10 if fine else 6
            key = '%s#%d' % (name, i); out[key] = raw[:, :3].copy(), raw[:, 3:6].copy(), raw[:, at:at + 2].copy(), t; mine.append(key)
            if fine: both.add(key); continue
            m = surfaces[mi]; looks[key] = folder + m['baseColor'] if m.get('baseColor') else tuple((m.get('color') or [.55] * 3)[:3])
            if m.get('doubleSided'): both.add(key)
        if fine: k = struct.unpack_from('<i', b, q)[0]; looks.update((key, b[q + 4:q + 4 + k]) for key in mine)
        else: assert q == len(b), name
    return out, files, looks, both


def picture(look):
    import io
    from PIL import Image
    if isinstance(look, tuple): return np.broadcast_to(np.array(look, np.float32), (1024, 1024, 3))
    return np.asarray(Image.open(io.BytesIO(look) if isinstance(look, bytes) else look).convert('RGB').resize((1024, 1024), Image.BOX), np.float32) / 255


def models():
    """key -> vertices, normals, places in the picture, triangles; and the files with their checksums"""
    names = {}; out = {}; files = []
    for g in json.load(open(ROOT + 'index.json'))['profiles']:
        if g.get('file'): names[g['file']] = ''
        for s in g.get('skins') or []:
            if s.get('file') and s['file'] != g.get('file'): names[s['file']] = s['id']
    for path in sorted(glob.glob(ROOT + '*.skinbin')):
        b = open(path, 'rb').read(); assert b[:4] == b'R26S' and struct.unpack_from('<i', b, 4)[0] == 2, path; n = struct.unpack_from('<i', b, 8)[0]; q = 12; skin = names[os.path.basename(path)]; files.append((os.path.basename(path), zlib.crc32(b)))
        for _ in range(n):
            k = struct.unpack_from('<i', b, q)[0]; q += 4; art = b[q:q + k].decode(); q += k; part, nv, ni = struct.unpack_from('<iii', b, q); q += 12; raw = np.frombuffer(b, np.uint8, nv * 52, q).reshape(nv, 52); q += nv * 52
            t = np.frombuffer(b, '<i4', ni, q).reshape(-1, 3); q += ni * 4; out[(skin + '|' if skin else '') + art + '#%d' % part] = tuple(raw[:, x:y].copy().view('<f4') for x, y in ((0, 12), (12, 24), (40, 48))) + (t,)
        assert q == len(b), path
    return out, files


def paint(key):
    """The picture this part wears, small, as numbers from 0 to 1 (none: gray)"""
    from PIL import Image
    skin, art = key.split('|') if '|' in key else ('', key)
    for g in json.load(open(ROOT + 'index.json'))['profiles']:
        if art.split('#')[0] not in [a['name'] for a in g.get('arts') or []]: continue
        for x in g.get('skins') or []:
            if x.get('albedo') and (x['id'] == skin or not skin and x.get('file') in (None, '', g.get('file'))) and os.path.exists(ROOT + x['albedo']): return np.asarray(Image.open(ROOT + x['albedo']).convert('RGB').resize((1024, 1024), Image.BOX), np.float32) / 255
    return None


def simplify(lib, v, nrm, t, error, weight):
    vv = np.ascontiguousarray(v.astype(np.float32)); nn = np.ascontiguousarray(nrm.astype(np.float32)); tt = t.astype(np.uint32).ravel(); out = np.zeros(tt.size, np.uint32); extent = float((v.max(0) - v.min(0)).max()); w = np.full(3, weight, np.float32)
    P = lambda a, c: a.ctypes.data_as(ctypes.POINTER(c)); U, F, Z = ctypes.c_uint, ctypes.c_float, ctypes.c_size_t
    n = lib.meshopt_simplifyWithAttributes(P(out, U), P(tt, U), Z(tt.size), P(vv, F), Z(len(v)), Z(12), P(nn, F), Z(12), P(w, F), Z(3), None, Z(0), F(error / extent), U(8), None)      # 8: loose pieces below the limit may go
    return out[:n].reshape(-1, 3).astype(np.int64)


def seen(v, nrm, uv, t, skin, side, box, GRID=GRID, both=False):
    """The part from one side: whether each ray meets it, and its color there"""
    from embreex.mesh_construction import TriangleMesh
    from embreex.rtcore_scene import EmbreeScene
    d = -np.array(side, float); d /= np.linalg.norm(d); up = np.array([0, 1, 0]) if abs(d[1]) < .9 else np.array([0, 0, 1]); x = np.cross(up, d); x /= np.linalg.norm(x); y = np.cross(d, x)
    lo, hi = box; c = np.array([[a, b, e] for a in (lo[0], hi[0]) for b in (lo[1], hi[1]) for e in (lo[2], hi[2])]); px, py, pd = c @ x, c @ y, c @ d; w = int((px.max() - px.min()) / GRID) + 2; h = int((py.max() - py.min()) / GRID) + 2
    gx, gy = np.meshgrid(px.min() + (np.arange(w) + .5) * GRID, py.min() + (np.arange(h) + .5) * GRID); at = (gx.ravel()[:, None] * x + gy.ravel()[:, None] * y + (pd.min() - .01) * d).astype(np.float32); color = np.full((len(at), 3), .5, np.float32)
    if len(t) == 0: return np.concatenate([np.zeros((h, w, 1), np.float32), color.reshape(h, w, 3)], 2)
    p = v[t]; cn = np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]); front = np.sign(np.sum(cn * nrm[t].sum(1))) * (cn @ d) < 0        # the game does not draw back sides
    if both: front[:] = True
    scene = EmbreeScene(); mesh = TriangleMesh(scene, p.astype(np.float32)); ray = np.repeat(d[None].astype(np.float32), len(at), 0); hit = scene.run(at, ray, output=True); tri, a, b, far = hit['primID'].copy(), hit['u'].copy(), hit['v'].copy(), hit['tfar'].copy()
    for _ in range(12):
        again = np.flatnonzero((tri >= 0) & ~front[tri])
        if not len(again): break
        start = at[again] + (far[again, None] + 2e-5) * d.astype(np.float32); hit = scene.run(start, ray[again], output=True); tri[again], a[again], b[again] = hit['primID'], hit['u'], hit['v']; far[again] += 2e-5 + np.where(hit['primID'] >= 0, hit['tfar'], 0)
    on = (tri >= 0) & front[tri]
    if on.any():
        a, b = a[on][:, None], b[on][:, None]; f = t[tri[on]]; n = nrm[f[:, 0]] * (1 - a - b) + nrm[f[:, 1]] * a + nrm[f[:, 2]] * b; n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-6); q = uv[f[:, 0]] * (1 - a - b) + uv[f[:, 1]] * a + uv[f[:, 2]] * b
        light = .4 + .45 * np.clip(n @ np.array([.3, .85, .43]), 0, 1) + .25 * np.clip(-(n @ d), 0, 1); base = np.full((len(f), 3), .55, np.float32) if skin is None else skin[np.clip(((1 - q[:, 1] % 1) * 1024).astype(int), 0, 1023), np.clip((q[:, 0] % 1 * 1024).astype(int), 0, 1023)]; color[on] = base * light[:, None]
    return np.concatenate([on.reshape(h, w, 1).astype(np.float32), color.reshape(h, w, 3)], 2)


def part(job):
    """key, its size, and the useful versions: (distance in m from which it looks the same, triangles)"""
    from scipy.ndimage import uniform_filter
    key, v, nrm, uv, full, so, look, both = job; small = look is not None; GRID, DISTANCES = (NEAR_GRID, NEAR) if small else (globals()['GRID'], globals()['DISTANCES']); lib = ctypes.CDLL(so); lib.meshopt_simplifyWithAttributes.restype = ctypes.c_size_t; used = np.unique(full); box = v[used].min(0), v[used].max(0); skin = picture(look) if small else paint(key)
    tries = [x for w in WEIGHTS for e in ERRORS for x in [simplify(lib, v, nrm, full, e, w)] if len(x) < .85 * len(full)]; ok = np.ones((len(tries), len(DISTANCES)), bool)
    for side in SIDES:
        was = seen(v, nrm, uv, full, skin, side, box, GRID, both)
        for k, t in enumerate(tries):
            if not ok[k, -1]: continue
            diff = seen(v, nrm, uv, t, skin, side, box, GRID, both) - was
            for j in range(len(DISTANCES) - 1, -1, -1):                              # from far to near; the nearest one that still passes counts
                if not ok[k, j]: break
                n = max(1, int(round(DISTANCES[j] * PIXEL / GRID))); pad = 2 * n; q = np.pad(diff, ((pad, pad + (-diff.shape[0]) % n), (pad, pad + (-diff.shape[1]) % n), (0, 0))); q = q.reshape(q.shape[0] // n, n, q.shape[1] // n, n, 4).mean((1, 3)); q = np.abs(uniform_filter(q, (3, 3, 1), mode='constant'))
                worst = np.sort(np.stack([q[..., 0].ravel() / LIMIT[0], q[..., 1:].max(2).ravel() / LIMIT[1]]), 1); drop = min(int(.002 * q[..., 0].size), 6)
                if worst[:, -1 - drop].max() >= 1: ok[k, :j + 1] = False; break
    found = sorted(((DISTANCES[int(np.argmax(o))], len(t), k) for k, (t, o) in enumerate(zip(tries, ok)) if o[-1]), key=lambda x: (x[0], x[1])); keep = []
    for far, n, k in found:
        if n and (not keep or n < .9 * len(keep[-1][1])):                            # farther away only with fewer triangles
            if keep and keep[-1][0] == far: keep.pop()
            keep.append((far, tries[k]))
    return key, float(np.linalg.norm(box[1] - box[0])), keep[:11]


AT = [3, 4, 5, 6.5, 8, 10, 12, 16, 20, 25, 30, 40]


def choose(size, full, versions):
    """The engine takes version floor(slope * log2(size of a pixel / size of the part) + bias). Which versions to keep, and the line."""
    start = [math.log2(far * PIXEL / size) for far, _ in versions]; slope = np.arange(.3, 4.01, .1); at = np.log2(np.array(AT) * PIXEL / size); best = None
    for mask in range(1, 1 << len(versions)):
        keep = [k for k in range(len(versions)) if mask >> k & 1]; bias = np.min([n + 1 - slope * start[k] for n, k in enumerate(keep)], axis=0) - 1e-3; level = np.clip(np.floor(slope[:, None] * at + bias[:, None]), 0, len(keep)).astype(int)
        drawn = np.array([full] + [len(versions[k][1]) for k in keep])[level].sum(1) + .002 * full * len(keep); k = int(drawn.argmin())
        if best is None or drawn[k] < best[0]: best = (drawn[k], float(slope[k]), float(bias[k]), [versions[x] for x in keep])
    return best[1:]


if __name__ == '__main__':
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); a.add_argument('--of', default='guns', choices=['guns', *THINGS]); a.add_argument('--out'); a.add_argument('--only', default=''); a.add_argument('--show', action='store_true'); a.add_argument('--jobs', type=int, default=16); o = a.parse_args(); looks = {}; both = set()
    if o.of == 'guns': full, files = models()
    else: full, files, looks, both = things(o.of); AT[:0] = [1, 1.5, 2]
    o.out = o.out or (ROOT if o.of == 'guns' else os.path.dirname(ROOT[:-1]) + '/' + THINGS[o.of][0] + '/') + 'detail.bin'
    with tempfile.TemporaryDirectory() as tmp:
        so = tmp + '/meshopt.so'; subprocess.run(['g++', '-O2', '-shared', '-fPIC', '-o', so, HERE + '/meshoptimizer/simplifier.cpp', HERE + '/meshoptimizer/allocator.cpp'], check=True)
        jobs = sorted(((k, v, n, u, t, so, looks.get(k), k in both) for k, (v, n, u, t) in full.items() if len(t) >= 64 and o.only in k), key=lambda j: -len(j[4]))
        with ProcessPoolExecutor(o.jobs) as pool: got = list(pool.map(part, jobs))
    rows = []
    for key, size, versions in got:
        if versions: slope, bias, keep = choose(size, len(full[key][3]), versions); rows.append((key, size, slope, bias, keep))
    rows.sort(); out = bytearray(struct.pack('<iii', 0x44323552, 1, len(files))); word = lambda s: bytes([len(s)]) + s.encode()
    for name, crc in files: out += word(name) + struct.pack('<I', crc)
    out += struct.pack('<i', len(rows))
    for key, size, slope, bias, keep in rows: out += word(key) + struct.pack('<iiffB%di' % len(keep), len(full[key][0]), full[key][3].size, slope, bias, len(keep), *(t.size for _, t in keep))
    out += bytes(-len(out) % 4)
    for key, size, slope, bias, keep in rows: out += b''.join(t.astype('<u4' if len(full[key][0]) > 65000 else '<u2').tobytes() for _, t in keep); out += bytes(-len(out) % 4)
    open(o.out, 'wb').write(out); every = sum(len(t) for k, (_, _, _, t) in full.items() if o.only in k); print('%s: %d of %d parts have simpler versions, %d versions, %d KB' % (o.out, len(rows), len(full), sum(len(r[4]) for r in rows), len(out) / 1024))
    line = []
    for far in AT:
        n = every
        for key, size, slope, bias, keep in rows:
            k = min(len(keep), int(max(0, math.log2(far * PIXEL / size) * slope + bias)))
            if k: assert far >= keep[k - 1][0] * .999, (key, far, k); n += len(keep[k - 1][1]) - len(full[key][3])
        line.append(n / every)
    print('meters away          ' + ' '.join('%5.1f' % x for x in AT) + '\ntriangles left, %    ' + ' '.join('%5.1f' % (100 * x) for x in line))
    if o.show:
        for key, size, slope, bias, keep in rows: print('%-32s %.2f m %6d: %s' % (key, size, len(full[key][3]), ' '.join('%d from %g m' % (len(t), far) for far, t in keep)))

"""0.4.1: finds, in every painted gun's 2048 atlas, three clean square patches for the sight housing (R41SightHousing.cs):
paint (the gun's own pattern), bright (its loudest plain color), dark (its quiet metal or cloth). Prints a C# table and draws a sheet.
  python sight_patches.py <sheet.jpg>"""
import json, struct, sys, os
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd
D = '/home/you/ashfall/speed/Assets/StreamingAssets/PlayableR23/WeaponSkins/'
GUNS = 'mk18 m1014 mp5 mp9 rfb akm cx4 fal s85 magnum'.split()
N = 512


def meshes(path):
    b = open(path, 'rb').read(); assert b[:4] == b'R26S'; ver, n = struct.unpack_from('<ii', b, 4); o = 12
    for _ in range(n):
        l, = struct.unpack_from('<i', b, o); o += 4; art = b[o:o + l].decode(); o += l; part, v, i = struct.unpack_from('<iii', b, o); o += 12
        step = 52 if ver == 2 else 44
        raw = np.frombuffer(b, np.uint8, v * step, o).reshape(v, step); o += v * step
        tri = np.frombuffer(b, '<i4', i, o).reshape(-1, 3); o += 4 * i
        if ver == 2 and v and i: yield art, part, raw[:, 40:48].copy().view('<f4').reshape(-1, 2), tri


def charts(path):
    ids = Image.new('I', (N, N), 0); dr = ImageDraw.Draw(ids); k = 0
    for art, part, uv, tri in meshes(path):
        # islands: triangles joined by equal uv corners
        key, inv = np.unique(np.round(uv * 8192).astype(np.int64) @ np.array([1 << 20, 1]), return_inverse=True); t = inv[tri]
        up = np.arange(len(key))
        def root(x):
            while up[x] != x: up[x] = up[up[x]]; x = up[x]
            return x
        for a, b, c in t:
            a, b, c = root(a), root(b), root(c); up[b] = a; up[root(c)] = root(a)
        names = {}
        for (a, b, c), q in zip(t, uv[tri]):
            r = root(a); names.setdefault(r, k + 1 + len(names)); dr.polygon([(x * N, (1 - y) * N) for x, y in q], fill=names[r])
        k += len(names)
    return np.array(ids)


def find(path, img, S, score, used):
    im = charts_cache[path]; half = S // 2
    lo = nd.minimum_filter(im, S); hi = nd.maximum_filter(im, S); ok = (lo == hi) & (lo > 0); ok[:half + 1] = ok[-half - 1:] = False; ok[:, :half + 1] = ok[:, -half - 1:] = False
    if not ok.any(): return None
    s = np.where(ok, score(S), -9)
    y, x = np.unravel_index(np.argmax(s), s.shape); return (x, y, S, float(s[y, x]))


charts_cache = {}
idx = {r['id']: r for r in json.load(open(D + 'index.json'))['profiles']}; rows = []; out = []
for g in GUNS:
    for s in idx[g]['skins']:
        path = D + (s.get('file') or idx[g]['file'])
        if path not in charts_cache: charts_cache[path] = charts(path)
        im = np.asarray(Image.open(D + s['albedo']).convert('RGB').resize((N, N), Image.BOX)).astype(np.float32) / 255
        mx, mn = im.max(2), im.min(2); sat = mx - mn
        mean = lambda a, S: nd.uniform_filter(a, S); std = lambda a, S: np.sqrt(np.maximum(0, nd.uniform_filter(a * a, S) - nd.uniform_filter(a, S) ** 2))
        got = {}
        for name, sizes, f in (
                ('paint', (56, 48, 40, 32, 24), lambda S: mean(sat, S) * 1.2 + mean(mx, S) * .4 + 1.3 * std(mx, S) + .8 * std(sat, S)),
                ('bright', (20, 16, 12, 9), lambda S: mean(sat, S) + .5 * mean(mx, S) - 2.2 * std(mx, S) - 1.5 * std(sat, S)),
                ('dark', (20, 16, 12, 9), lambda S: -abs(mean(mx, S) - .2) - .9 * mean(sat, S) - 1.2 * std(mx, S))):
            best = [p for p in (find(path, im, S, f, None) for S in sizes) if p]
            got[name] = max(best, key=lambda p: p[3] + p[2] * .012)[:3]
        rows.append((g, s['id'], D + s['albedo'], got))
        q = lambda n: '{:.4f}f,{:.4f}f,{:.4f}f'.format((got[n][0] + .5) / N, 1 - (got[n][1] + .5) / N, (got[n][2] - 2) / 2 / N)
        out.append('{"%s|%s",new[]{%s,%s,%s}},' % (g, s['id'], q('paint'), q('bright'), q('dark')))
print('\n'.join(out))
T = 150; sheet = Image.new('RGB', (6 * (3 * T + 10), -(-len(rows) // 6) * (T + 14))); d = ImageDraw.Draw(sheet)
for i, (g, s, a, got) in enumerate(rows):
    im = Image.open(a).convert('RGB'); x0, y0 = i % 6 * (3 * T + 10), i // 6 * (T + 14); d.text((x0, y0 + 1), g + ' ' + s + ' ' + str([got[n][2] for n in got]), fill='white')
    for j, n in enumerate(('paint', 'bright', 'dark')):
        x, y, S = got[n]; r = 2048 // N; sheet.paste(im.crop(((x - S // 2) * r, (y - S // 2) * r, (x + S // 2) * r, (y + S // 2) * r)).resize((T, T)), (x0 + j * T, y0 + 14))
sheet.save(sys.argv[1], quality=88)

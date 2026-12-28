#!/usr/bin/env python3
"""Which piece of an arena or track is drawn after which (0.5.2).

Posters, road paint and lit windows lie a little in front of a floor or wall. From far away both round to the same depth, and then the piece drawn last wins.
Until 0.5.1 that was luck (the order of the materials in memory). This writes an order into map.json as "chunkOrder"; R23PlayableMap draws in that order
(256 less, so that everything else comes after the arena).

Whole pieces can only be ordered whole, so for every two pieces it counts how many pixels would be wrong with the one or the other last, from where players
really are (along the line of a track; spawns, pads and the air above them in an arena), and settles the dearest pair first.

  /home/you/miniconda3/envs/pit/bin/python tools/map-order.py [--check | --dry] [folder of a map ...]     default: every arena and every track; --dry writes nothing

0.5.5: on tracks it looked from wrong places (the line is a flat list of numbers) and took everything that moves for something in the middle of the map.
"""
import sys, os, glob, json, struct, zlib, collections
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); S = ROOT + '/Assets/StreamingAssets/PlayableR23/'
FAR, SAME = 2.5, .00005     # pieces up to 2.5 m apart are looked at (one depth step 1300 m away); closer than 0.05 mm is the same place
STEP = 1 / (.04 * 2 ** 24)  # one depth step d metres away is d * d * STEP: near plane 4 cm, 24 bits
PIXEL = (.04 * np.pi / 180) ** 2; LEAST = .01  # 25 pixels per degree; pairs that cost less than a hundredth of a pixel per place are left alone

def homes(folder):
    """what moves on a track is built around its own middle: where each such piece really is (turn, place)"""
    f = folder + '/track.json'; out = {}
    if not os.path.exists(f): return out
    t = json.load(open(f)); line = np.array(t['line'], float).reshape(-1, 3); way = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(np.vstack([line, line[:1]]), axis=0), axis=1))]); still = np.eye(3)
    def turn(q): x, y, z, w = q; return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])
    def on(s): return line[min(len(line) - 1, int(np.searchsorted(way, s)))]
    for part in (t.get('movers') or []) + [q for h in t.get('hazards') or [] for q in h.get('parts') or []]:
        for c in part.get('chunks') or []: out[c] = (turn(part.get('rot') or (0, 0, 0, 1)), np.array(part['pivot'], float))
    for row in t.get('fields') or []:
        for c in row.get('chunks') or []: out[c] = (still, np.array(row['at'], float))
    for c in t.get('gateChunks') or []: out[c] = (still, on((t.get('gates') or [0])[0]))
    for c in t.get('goldChunks') or []: out[c] = (still, on(t['golds'][0]['s'] if t.get('golds') else 0))
    return out

def read(folder):
    raw = open(folder + '/geometry.bytes', 'rb').read(); m = json.load(open(folder + '/map.json')); magic, n = struct.unpack_from('<ii', raw, 0); at = 8; out = []; home = homes(folder)
    assert magic == 0x52323357 and n == m['chunks'], folder
    for c in range(n):
        mat, flags, visible, nv, ni = struct.unpack_from('<5i', raw, at); at += 20; wide = 18 if m['version'] == 2 else 12
        v = np.frombuffer(raw, '<f4', nv * wide, at).reshape(nv, wide); at += nv * wide * 4; i = np.frombuffer(raw, '<i4', ni, at).reshape(-1, 3); at += ni * 4
        w = v[:, :3].astype(np.float64)
        if c in home: w = w @ home[c][0].T + home[c][1]
        if visible: out.append((c, mat, w, i))
    assert at == len(raw), folder; return m, out, zlib.crc32(raw)

def places(folder, m):
    """where players look from, about a hundred points"""
    t = folder + '/track.json'
    if os.path.exists(t): p = np.array(json.load(open(t))['line'], float).reshape(-1, 3); return p[np.linspace(0, len(p) - 1, min(96, len(p))).astype(int)]
    out = []
    def walk(x):
        if isinstance(x, dict):
            if isinstance(x.get('position'), list) and len(x['position']) == 3: out.append(x['position'])
            for v in x.values(): walk(v)
        elif isinstance(x, list):
            for v in x: walk(v)
    walk(json.load(open(folder + '/gameplay.json'))); p = np.array(out, float); assert len(p) > 8, folder; rng = np.random.default_rng(52); p = p[rng.permutation(len(p))[:84]]
    p[:, 1] += np.tile([1.7, 1.7, 1.7, 14, 45], 17)[:len(p)]; c, r = p.mean(0), np.abs(p - p.mean(0)).max(0)  # on foot, with the jetpack, on wings
    a = np.arange(12) * np.pi / 6; ring = lambda wide, high: np.stack([c[0] + np.sin(a) * r[0] * wide, np.full(12, p[:, 1].max() + high), c[2] + np.cos(a) * r[2] * wide], 1); return np.concatenate([p, ring(1.2, 60), ring(1.8, 200)])  # gliding in

def order(folder):
    from embreex import rtcore_scene as rtcs; from embreex.mesh_construction import TriangleMesh
    m, chunks, crc = read(folder); solid = [x for x in chunks if m['materials'][x[1]].get('transparency', 0) not in (1, 4)]; eyes = places(folder, m)
    front = np.zeros(m['chunks'], bool); back = np.zeros(m['chunks'], bool)  # from which side a piece can be seen
    for c, k, _, _ in solid: cull = m['materials'][k].get('cull', 0); front[c] = cull != 1; back[c] = cull != 0
    T = np.concatenate([v[i] for _, _, v, i in solid]); C = np.concatenate([np.full(len(i), c) for c, _, _, i in solid]); g = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); area = np.linalg.norm(g, axis=1) / 2
    keep = area > 1e-6; T, C, g, area = T[keep], C[keep], g[keep], area[keep]; g /= np.linalg.norm(g, axis=1)[:, None]
    # points on every triangle: the more area the more points, at least three, at most 60
    k = np.clip(np.ceil(area / .25), 3, 60).astype(int); of = np.repeat(np.arange(len(T)), k); rng = np.random.default_rng(52); a = np.sqrt(rng.random(len(of))) * .98 + .005; b = rng.random(len(of)) * .98 + .01
    w = np.stack([1 - a, a * (1 - b), a * b], 1); P = np.einsum('ij,ijk->ik', w, T[of]); N = g[of]; share = (area / k)[of]; n = m['chunks']; cost = np.zeros(n * n)  # cost[A * n + B]: wrong pixels if A is not drawn after B
    scene = rtcs.EmbreeScene(); TriangleMesh(scene, T.astype(np.float32)); start = np.full(len(P), FAR); live = np.arange(len(P))
    for _ in range(60): # from 2.5 m in front of the surface to 2.5 m behind it, piece by piece
        if not len(live): break
        o = (P[live] + N[live] * start[live][:, None]).astype(np.float32); r = scene.run(o, (-N[live]).astype(np.float32), dists=(start[live] + FAR).astype(np.float32), output=True)
        prim = r['primID']; hit = prim >= 0; who = live[hit]; tri = prim[hit]; h = start[who] - r['tfar'][hit]; same = (g[tri] * N[who]).sum(1); good = (C[tri] != C[of[who]]) & (np.abs(same) > .8) & (np.abs(h) > SAME)
        W, A, B, up, turn = who[good], C[of[who]][good], C[tri][good], h[good], same[good] > 0  # up: how far B lies in front of A
        for e in eyes:
            v = e - P[W]; dd = (v * v).sum(1); cos = (v * N[W]).sum(1) / np.sqrt(dd); tie = 1 - np.abs(up) / np.maximum(np.abs(cos), 1e-3) / (dd * STEP); f = cos > 0
            ok = (tie > 0) & np.where(f, front[A], back[A]) & np.where(f == turn, front[B], back[B]); px = share[W] * np.abs(cos) / dd * tie / PIXEL
            last = np.where((up > 0) == f, B * n + A, A * n + B); cost += np.bincount(last[ok], px[ok], n * n)
        start[who] = h - .00004; live = who[start[who] > -FAR]
    cost = cost.reshape(n, n) / len(eyes); net = cost - cost.T; edges = sorted(((net[a, b], (int(a), int(b))) for a, b in zip(*np.nonzero(net > LEAST))), key=lambda x: (-x[0], x[1])); below = collections.defaultdict(set)
    def reaches(a, b): # a comes (over others) after b
        seen, todo = set(), [a]
        while todo:
            x = todo.pop()
            if x == b: return True
            if x not in seen: seen.add(x); todo += below[x]
        return False
    for _, (A, B) in edges:
        if not reaches(B, A): below[A].add(B)
    level = {}
    def lev(c):
        if c not in level: level[c] = 1 + max((lev(b) for b in below[c]), default=-1)
        return level[c]
    # shift single pieces as long as that lowers the number of wrong pixels
    line = sorted(range(n), key=lambda c: (lev(c) if c in below else 0, c)); touched = [c for c in range(n) if (np.abs(net[c]) > LEAST).any()]
    for _ in range(200):
        moved = 0
        for c in touched:
            at = line.index(c); rest = line[:at] + line[at + 1:]; s = np.concatenate([[0], np.cumsum(cost[rest, c] - cost[c, rest])])  # s[q]: wrong pixels with c in place q, less those with c first (whatever comes before c is wrong where it should lie on c)
            q = int(s.argmin())
            if s[q] < s[at] - 1e-6: line = rest[:q] + [c] + rest[q:]; moved += 1
        if not moved: break
    spot = np.empty(n, int); spot[line] = np.arange(n); below = collections.defaultdict(set); level = {}
    for a, b in zip(*np.nonzero(net > LEAST)):
        if spot[a] > spot[b]: below[int(a)].add(int(b))
    row = [int(lev(c)) if c in below else 0 for c in range(n)]; assert max(row) < 256, folder; R = np.array(row); above = R[:, None] > R[None]; level_ = R[:, None] == R[None]
    was = np.array(m['chunkOrder']) if len(m.get('chunkOrder', [])) == n else None; before = '' if was is None else 'was %.1f, ' % (cost[(was[:, None] > was[None]).T].sum() + cost[was[:, None] == was[None]].sum() / 2)
    return m, row, crc, before + 'pieces %3d, moved %3d, layers %2d; wrong pixels per place: %6.0f at worst, %6.0f by luck, %6.1f in this order, %6.1f cannot be helped' % (n, sum(x > 0 for x in row), max(row), np.maximum(cost, cost.T).sum() / 2, cost.sum() / 2, cost[above.T].sum() + cost[level_].sum() / 2, np.minimum(cost, cost.T).sum() / 2)

if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if a not in ('--check', '--dry')]; bad = 0
    for f in args or sorted(glob.glob(S + 'Maps/forge-*/')) + sorted(glob.glob(S + 'Tracks/*/')):
        f = f.rstrip('/')
        if not os.path.exists(f + '/geometry.bytes'): continue
        if '--check' in sys.argv:
            m = json.load(open(f + '/map.json')); ok = m.get('chunkOrderOf') == zlib.crc32(open(f + '/geometry.bytes', 'rb').read()) and len(m.get('chunkOrder', [])) == m['chunks']; bad += not ok; print('ok  ' if ok else 'OLD ', os.path.basename(f)); continue
        m, row, crc, said = order(f); text = open(f + '/map.json', encoding='utf-8', newline='').read(); print('%-22s %s' % (os.path.basename(f), said))
        if '--dry' in sys.argv: continue
        if 'chunkOrder' in m: # written before: take the old one out, the rest of the file stays byte for byte
            at = text.rindex(', "chunkOrder"'); end = text.rstrip().rindex('}'); text = text[:at] + text[end:]
        end = text.rstrip().rindex('}'); head = text[:end].rstrip(); new = head + ', "chunkOrder": ' + json.dumps(row) + ', "chunkOrderOf": %d' % crc + text[end:]
        want = dict(m); want['chunkOrder'] = row; want['chunkOrderOf'] = crc; assert json.loads(new) == want, f; open(f + '/map.json', 'w', encoding='utf-8', newline='').write(new)
    sys.exit(1 if bad else 0)

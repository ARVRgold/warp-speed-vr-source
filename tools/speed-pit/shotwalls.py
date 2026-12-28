#!/usr/bin/env python3
"""What a shot hits in a level (0.5.5). The solids of a level are plain boxes; round, bent and open things (pedestals, rails, tubas, drums) fill their box badly, so shots stopped in the air beside them.
Finds those boxes the way airwalls.py does and writes the triangles one really sees there into Floors/<slug>/shots.bytes. The game lets bullets pass the box and stops them at the triangles (PitFloor.Shots); feet, foes and hooks keep the box.
  /home/you/miniconda3/envs/pit/bin/python tools/speed-pit/shotwalls.py [slug ...] [--install]
File: u32 'SHOT' 0x544F4853, u32 count, then for each: u32 number of the box in map.json, u32 V, u32 I, V x 3f (map space), I x u16."""
import sys, os, json, math, struct, hashlib
import numpy as np
sys.argv_ = sys.argv; HERE = os.path.dirname(os.path.abspath(__file__)); F = os.path.dirname(os.path.dirname(HERE)) + '/Assets/StreamingAssets/PlayableR23/Pit/'
src = open(HERE + '/airwalls.py').read().rsplit('\nmain()', 1)[0]; ns = {'__file__': HERE + '/airwalls.py'}; exec(compile(src, 'airwalls', 'exec'), ns); read, box, scene, cast, ALL = (ns[k] for k in ('read', 'box', 'scene', 'cast', 'ALL'))
KEEP = ('glass',)          # a pane one can see through still stops a shot
PROPS = {'trophystand': (.85, 90.)}   # solids whose picture is a prop, not a part of the level: size, turn


def prop(name):
    b = open(F + 'Props/%s/foe.bytes' % name, 'rb').read(); _, _, V, I, B, C, _ = struct.unpack_from('<7I', b, 0); v = np.frombuffer(b, np.uint8, V * 44, 28).reshape(V, 44); P = v[:, :12].copy().view('<f4').astype(float); i = np.frombuffer(b, '<u4', I, 28 + V * 44).reshape(-1, 3); return P[i]


def rot(b, P, back=False):
    if 'rotation' not in b: return P
    x, y, z, w = b['rotation']; q = np.array([x, y, z]) * (-1 if back else 1); return P + 2 * np.cross(q, np.cross(q, P) + w * P)


def loose(slug, m, tris, d):
    """numbers of the boxes that stop shots clearly before the picture"""
    n = 1400; k = np.arange(n) + .5; y = 1 - 2 * k / n; ph = k * math.pi * (3 - 5 ** .5); r = np.sqrt(1 - y * y); D = np.stack([r * np.cos(ph), y, r * np.sin(ph)], 1); D = D[D[:, 1] > -.8]
    R = {r['id']: r for r in d['rooms']}; at = [i for i, b in enumerate(m['boxes']) if b['sourceLayer'] == 1]; S = scene(np.concatenate([box(m['boxes'][i]) for i in at])); hits = np.zeros(len(at)); bad = np.zeros(len(at)); far = np.zeros(len(at))
    V = scene(np.concatenate([t for t in tris.values() if len(t)]))        # everything there is: only the shape of things counts here, not what is drawn from where
    for id, room in R.items():
        marks = d['marks'].get(id) or {}; P = [(p[0], p[1] + h, p[2]) for nm, p in marks.items() if nm.rstrip('0123456789') in ('start', 'foe', 'item', 'cover', 'exit', 'high', 'trigger', 'deck') for h in (1.0, 1.6, 3.2)]
        if not P: continue
        P = np.array(P); inside = np.zeros(len(P), bool)
        for q in room['boxes']: inside |= ((P > np.array(q[:3]) - .1) & (P < np.array(q[3:]) + .1)).all(1)
        P = P[inside]
        if not len(P): continue
        O = np.repeat(P, len(D), 0); W = np.tile(D, (len(P), 1)); ts, i = cast(S, O, W, 70.); tv, _ = cast(V, O, W, 90.); ok = ts < 69; b = i[ok] // 12; gap = (tv - ts)[ok]; near = ts[ok] < 45
        np.add.at(hits, b, 1); e = (gap > .3) & near; np.add.at(bad, b[e], 1); np.add.at(far, b[e], np.minimum(gap[e], 6))
    return [(at[j], hits[j], bad[j], far[j] / max(1, bad[j])) for j in range(len(at)) if bad[j] >= 12 and bad[j] > .10 * hits[j]]


def cut(T, h):
    """the parts of the triangles that lie within +-h"""
    whole = (np.abs(T) <= h + 1e-6).all((1, 2)); out = [T[whole]]
    for t in T[~whole]:
        P = list(t)
        for a in range(3):
            for g in (1, -1):
                Q = []
                for k in range(len(P)):
                    p, n = P[k], P[(k + 1) % len(P)]; dp, dn = h[a] - g * p[a], h[a] - g * n[a]
                    if dp >= 0: Q.append(p)
                    if (dp >= 0) != (dn >= 0): Q.append(p + (n - p) * (dp / (dp - dn)))
                P = Q
                if len(P) < 3: break
            if len(P) < 3: break
        for k in range(1, len(P) - 1):
            x = np.array([P[0], P[k], P[k + 1]])
            if np.linalg.norm(np.cross(x[1] - x[0], x[2] - x[0])) > 1e-4: out.append(x[None])
    return np.concatenate(out)


def main():
    slugs = [a for a in sys.argv[1:] if not a.startswith('--')] or ALL; install = '--install' in sys.argv; total = 0
    for slug in slugs:
        m, tris = read(slug); d = json.load(open(F + 'Floors/' + slug + '/pit.json')); clear = {c for c in tris if False}; T = np.concatenate([tris[c] for c in sorted(tris) if c not in clear]); lo, hi = T.min(1), T.max(1); rows = []; none = []; kinds = {}
        for i, h, b, g in loose(slug, m, tris, d):
            q = m['boxes'][i]; name = q['name']; what = name.split(' ')[-1]
            if name.startswith(KEEP): continue
            c, s = np.array(q['center'], float), np.array(q['size'], float) / 2
            if what in PROPS:
                k, turn = PROPS[what]; a = math.radians(turn); X = prop(what) * k; foot = c - [0, s[1], 0]; t = np.stack([X[..., 0] * math.cos(a) + X[..., 2] * math.sin(a), X[..., 1], -X[..., 0] * math.sin(a) + X[..., 2] * math.cos(a)], -1) + foot
            else:
                B = box(q); a, b_ = B.min((0, 1)) - .12, B.max((0, 1)) + .12; t = T[((hi > a) & (lo < b_)).all(1)]
                if len(t): L = rot(q, t - c, back=True); a, b_ = L.min(1), L.max(1); t = t[((b_ > -s - .1) & (a < s + .1)).all(1)]
                # walls and floors that only pass by have their own boxes: whatever reaches far out of this one is cut off at its edge
                if len(t): t = cut(rot(q, t - c, back=True), s + min(1.5, max(.4, s.min()))); t = rot(q, t) + c
            if not len(t): none.append((name, [round(v, 1) for v in q['center']], [round(v, 1) for v in q['size']], int(b))); continue
            U, inv = np.unique(np.round(t.reshape(-1, 3), 3), axis=0, return_inverse=True); I = inv.reshape(-1, 3); I = I[(I[:, 0] != I[:, 1]) & (I[:, 1] != I[:, 2]) & (I[:, 0] != I[:, 2])]; I = np.unique(I, axis=0)
            if len(U) > 65000 or len(I) > 9000: print('  too many triangles, kept as a box:', name, q['center'], len(I)); continue
            rows.append((i, U, I)); e = kinds.setdefault(name, [0, 0, 0]); e[0] += 1; e[1] += len(I); e[2] = max(e[2], round(g, 1))
        out = struct.pack('<II', 0x544F4853, len(rows))
        for i, U, I in rows: out += struct.pack('<III', i, len(U), I.size) + U.astype('<f4').tobytes() + I.astype('<u2').tobytes()
        n = sum(len(I) for _, _, I in rows); total += n; print('%s: %d of %d boxes, %d triangles, %d kB' % (slug, len(rows), len(m['boxes']), n, len(out) // 1024))
        print('   ', ', '.join('%s x%d (%d tris, %.1f m)' % (k, *v) for k, v in sorted(kinds.items(), key=lambda x: -x[1][1])[:14]))
        for q in none: print('    nothing to see in:', *q)
        if install:
            p = F + 'Floors/' + slug + '/shots.bytes'; open(p, 'wb').write(out); open(p + '.meta', 'w').write('fileFormatVersion: 2\nguid: %s\nDefaultImporter:\n  externalObjects: {}\n  userData: \n  assetBundleName: \n  assetBundleVariant: \n' % hashlib.md5(('Pit/Floors/%s/shots.bytes' % slug).encode()).hexdigest())
    print('all levels:', total, 'triangles')


main()

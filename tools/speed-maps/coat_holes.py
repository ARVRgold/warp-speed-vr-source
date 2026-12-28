#!/usr/bin/env python3
"""coat_holes.py <old map folder> <new map folder> [places.json ...] [--rays N, 1500 from every place]: looks for walls that got lost. From every place (spawns, loot, stations, the shots in the json files, a grid on
the floors) rays go out in all directions through both maps; reported are the spots where one saw the front of something before and now looks through it."""
import json
import sys

import numpy as np

sys.path.insert(0, "/home/you/ashfall/tools/mapforge")
from mapforge.mapdata import MapData                                         # noqa: E402
from mapforge.raycast import BVH                                             # noqa: E402


def drawn(path):
    d = MapData(path); two = np.array([m.get("cull") == 2 for m in d.materials])
    see = np.array([m.get("transparency") == 1 for m in d.materials]); k = ~see[d.tri_mat]; bad = ~np.isfinite(np.concatenate([d.P, d.N, d.UV, d.C], 1)).all(1)
    if bad.any():
        print("  %s: %d corners are not numbers" % (path, bad.sum()))
    T = d.P[d.I[k]].astype(np.float32); return T, two[d.tri_mat[k]], BVH(T), [d.materials[m]["name"] for m in d.tri_mat[k]]


def look(B, O, D):
    """Distance to the first face that shows its front."""
    T, two, bvh, names = B; what = np.full(len(O), -1); O = O.astype(float).copy(); far = np.zeros(len(O)); todo = np.arange(len(O)); out = np.full(len(O), 999.0); n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])
    for _ in range(12):
        t, tri, *_x = bvh.intersect(O[todo], D[todo], 200.0); hit = tri >= 0; todo, t, tri = todo[hit], t[hit], tri[hit]; front = two[tri] | ((n[tri] * D[todo]).sum(1) * SIDE < 0); far[todo] += t; out[todo[front]] = far[todo[front]]; what[todo[front]] = tri[front]; O[todo] += D[todo] * (t + 0.004)[:, None]; far[todo] += 0.004; todo = todo[~front]
        if not len(todo):
            break
    return out, what


SIDE = 1.0
if __name__ == "__main__":
    RAYS = int(sys.argv.pop(sys.argv.index("--rays") + 1)) if "--rays" in sys.argv else 1500; sys.argv = [a for a in sys.argv if a != "--rays"]
    A, B = drawn(sys.argv[1]), drawn(sys.argv[2]); d = json.load(open(sys.argv[2] + "/gameplay.json")); man = json.load(open(sys.argv[2] + "/map.json")); P = []

    def find(q):
        if isinstance(q, dict):
            if isinstance(q.get("position"), list) and len(q["position"]) == 3:
                P.append(np.array(q["position"], float) + [0, 1.6, 0])
            [find(v) for v in q.values()]
        elif isinstance(q, list):
            [find(v) for v in q]
    find(d); find(man); [P.append(np.array(q["position"], float)) for f in sys.argv[3:] for q in json.load(open(f))["shots"]]; P = np.unique(np.round(P, 1), axis=0); r = np.random.default_rng(5); n = RAYS
    a, _ = look(A, P[:40].repeat(200, 0), (lambda q: q / np.linalg.norm(q, axis=1, keepdims=True))(r.normal(size=(len(P[:40]) * 200, 3))))
    if (a > 900).mean() > 0.6:
        SIDE = -1.0
    D = r.normal(size=(len(P) * n, 3)); D /= np.linalg.norm(D, axis=1, keepdims=True); O = P.repeat(n, 0); (a, wa), (b, wb) = look(A, O, D), look(B, O, D); lost = np.flatnonzero((b > a + 1.2) & (a > 0.4)); H = O[lost] + D[lost] * a[lost, None]; print("%d places, %d rays, %d now reach more than 1.2 m farther (%.2f %%)" % (len(P), len(O), len(lost), 100 * len(lost) / len(O)))
    was = np.array(A[3])[wa[lost]]; print("  by material: " + ", ".join("%s %d" % (m, (was == m).sum()) for m in sorted(set(was.tolist()), key=lambda m: -(was == m).sum())))
    key, k, cnt = np.unique(np.round(H / 3).astype(int), axis=0, return_index=True, return_counts=True)
    for i in np.argsort(-cnt)[:40]:
        j = lost[k[i]]; print("  %4d rays near %-14s from %-20s %5.1f m %-24s now %5.1f %s" % (cnt[i], (key[i] * 3).tolist(), np.round(O[j], 1).tolist(), a[j], A[3][wa[j]], b[j], B[3][wb[j]] if wb[j] >= 0 else "SKY"))

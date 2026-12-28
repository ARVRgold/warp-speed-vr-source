"""pitkit_nav - measures a built floor the way the game's PitNav.cs does and says whether foes and players find their way.

    python3 pitkit_nav.py <folder with map.json, geometry.bytes, pit.json>

Copied rules (Speed/Pit/PitNav.cs): cells of 0.5 m inside the boxes of the rooms, a ray down from the box's ceiling, ONE hit per collider
(Unity gives no more), fronts only, room for a head (1.35 m) and shoulders (a ball of 0.24 m at 0.75 m), steps up to 0.46 m, two storeys."""
import json
import os
import struct
import sys

import numpy as np

CELL, CLIMB, TALL = 0.5, 0.46, 1.35
STEP = ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1))


def colliders(d):
    """[triangles (n,3,3)] per mesh collider the feet can touch, and the boxes (center, size, rotation matrix)."""
    m = json.load(open(os.path.join(d, "map.json"))); raw = open(os.path.join(d, "geometry.bytes"), "rb").read(); _, n = struct.unpack_from("<ii", raw, 0); at = 8; meshes, boxes = [], []
    for i in range(n):
        _, flags, _, nv, ni = struct.unpack_from("<5i", raw, at); at += 20; V = np.frombuffer(raw, np.float32, nv * 18, at).reshape(nv, 18)[:, :3]; at += nv * 72; I = np.frombuffer(raw, np.int32, ni, at).reshape(-1, 3); at += ni * 4
        if flags and not m["chunkSourceLayers"][i] & 28 or flags and m["chunkSourceLayers"][i] & 1:
            meshes.append(V[I].astype(float))
    for b in m["boxes"]:
        if b.get("sourceLayer", 1) & 1 or not b.get("sourceLayer", 1) & 28:
            x, y, z, w = b.get("rotation") or (0, 0, 0, 1); boxes.append((np.array(b["center"], float), np.array(b["size"], float), np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])))
    return meshes, boxes


def mesh_hits(T, P, reach):
    """First front face under every point of P (height, normal y), NaN where there is none."""
    y, ny = np.full(len(P), -np.inf), np.zeros(len(P)); N = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); up = N[:, 1] > 1e-9                         # clockwise fronts in Unity: N points out of the front here
    order = np.argsort(P[:, 0]); xs = P[order, 0]
    for t, n in zip(T[up], N[up]):
        a, b = np.searchsorted(xs, (t[:, 0].min(), t[:, 0].max())); q = order[a:b]; q = q[(P[q, 2] >= t[:, 2].min()) & (P[q, 2] <= t[:, 2].max())]
        if not len(q):
            continue
        e = lambda i, j: (t[j, 2] - t[i, 2]) * (P[q, 0] - t[i, 0]) - (t[j, 0] - t[i, 0]) * (P[q, 2] - t[i, 2])                                          # noqa: E731
        w = np.stack([e(0, 1), e(1, 2), e(2, 0)]); q = q[(w >= -1e-9).all(0) | (w <= 1e-9).all(0)]
        h = t[0, 1] - (n[0] * (P[q, 0] - t[0, 0]) + n[2] * (P[q, 2] - t[0, 2])) / n[1]; ok = (h < P[q, 1]) & (h > P[q, 1] - reach[q]) & (h > y[q]); y[q[ok]] = h[ok]; ny[q[ok]] = n[1] / np.linalg.norm(n)
    return y, ny


def ball_touches(meshes, boxes, C, r):
    """Which balls (centers C, radius r) touch a triangle or a box."""
    hit = np.zeros(len(C), bool); order = np.argsort(C[:, 0]); xs = C[order, 0]

    def near(lo, hi):
        a, b = np.searchsorted(xs, (lo[0] - r, hi[0] + r)); q = order[a:b]; return q[((C[q, 1:] >= lo[1:] - r) & (C[q, 1:] <= hi[1:] + r)).all(1) & ~hit[q]]
    for c, s, R in boxes:
        e = abs(R) @ s / 2; q = near(c - e, c + e)
        if len(q):
            v = abs((C[q] - c) @ R) - s / 2; hit[q] |= (np.maximum(v, 0) ** 2).sum(1) < r * r
    for t in np.concatenate(meshes) if meshes else ():
        q = near(t.min(0), t.max(0))
        if not len(q):
            continue
        p = C[q]; a, u, v = t[0], t[1] - t[0], t[2] - t[0]; n = np.cross(u, v); nn = n @ n
        if nn < 1e-14:
            continue
        w = p - a; g = (np.cross(u, w) @ n) / nn; b = (np.cross(w, v) @ n) / nn; inside = (g >= 0) & (b >= 0) & (g + b <= 1); d2 = np.where(inside, (w @ n) ** 2 / nn, np.inf)
        for i, j in ((0, 1), (1, 2), (2, 0)):
            l = t[j] - t[i]; s = np.clip(((p - t[i]) @ l) / max(l @ l, 1e-12), 0, 1); d2 = np.minimum(d2, ((p - t[i] - s[:, None] * l) ** 2).sum(1))
        hit[q] |= d2 < r * r
    return hit


class Nav:
    def __init__(self, d):
        self.pit = p = json.load(open(os.path.join(d, "pit.json"))); meshes, boxes = colliders(d); B = [(i, b) for i, r in enumerate(p["rooms"]) for b in r["boxes"]]; lo = np.min([b[:3] for _, b in B], 0); hi = np.max([b[3:] for _, b in B], 0)
        self.o = o = lo - [CELL, 0, CELL]; self.wide, self.deep = W, H = [int(np.ceil((hi[a] - lo[a]) / CELL)) + 3 for a in (0, 2)]; self.room = np.full((W, H), -1); top, size = np.zeros((W, H)), np.zeros((W, H)); X, Z = np.meshgrid(o[0] + (np.arange(W) + .5) * CELL, o[2] + (np.arange(H) + .5) * CELL, indexing="ij")
        for i, b in B:
            q = (self.room < 0) & (X >= b[0]) & (X <= b[3]) & (Z >= b[2]) & (Z <= b[5]); self.room[q] = i; top[q] = b[4]; size[q] = b[4] - b[1]
        c = np.argwhere(self.room >= 0); P = np.stack([X[c[:, 0], c[:, 1]], top[c[:, 0], c[:, 1]] - .05, Z[c[:, 0], c[:, 1]]], 1); reach = size[c[:, 0], c[:, 1]] + 1.5; Y, N = [], []
        for T in meshes:
            y, n = mesh_hits(T, P, reach); Y.append(y); N.append(n)
        for q, s, R in boxes:                                                # slab test in the box's own frame, down; none when the ray starts inside
            e = abs(R) @ s / 2; k = np.flatnonzero((abs(P[:, 0] - q[0]) <= e[0]) & (abs(P[:, 2] - q[2]) <= e[2]) & (P[:, 1] > q[1] - e[1])); y, n = np.full(len(P), -np.inf), np.zeros(len(P))
            if len(k):
                a = (P[k] - q) @ R; f = -R[1]; f = np.where(abs(f) < 1e-12, 1e-12, f); t0, t1 = (-s / 2 - a) / f, (s / 2 - a) / f; into = np.minimum(t0, t1); ax = into.argmax(1); t = into.max(1); ok = (t <= np.maximum(t0, t1).min(1)) & (t > 0) & (t < reach[k]); y[k[ok]] = P[k[ok], 1] - t[ok]; n[k[ok]] = -np.sign(f)[ax[ok]] * R[1][ax[ok]]
            if np.isfinite(y).any():
                Y.append(y); N.append(n)
        Y, N = np.array(Y), np.array(N); order = np.argsort(-Y, axis=0); Y = np.take_along_axis(Y, order, 0); N = np.take_along_axis(N, order, 0); deep = int(np.isfinite(Y).sum(0).max()); above = P[:, 1] + 1.05; low, high = np.full(len(P), np.nan), np.full(len(P), np.nan); self.no = {}
        for l in range(deep):
            y = Y[l]; ok = np.isfinite(y); fit = ok & (above - np.where(ok, y, 0) >= TALL) & (N[l] > .72); w = np.flatnonzero(fit); fit[w] = ~ball_touches(meshes, boxes, np.stack([P[w, 0], y[w] + .75, P[w, 2]], 1), .24); high = np.where(fit & np.isnan(high), y, high); low = np.where(fit, y, low); above = np.where(ok, y, above)
        self.h = np.full((W, H, 2), np.nan); self.h[c[:, 0], c[:, 1], 0] = low; two = high - low > CLIMB; self.h[c[two, 0], c[two, 1], 1] = high[two]; self.nodes = int((~np.isnan(self.h)).sum())

    def next(self, n, d):
        x, z = n[0] + STEP[d][0], n[1] + STEP[d][1]
        if 0 <= x < self.wide and 0 <= z < self.deep:
            for k in (0, 1):
                if abs(self.h[x, z, k] - self.h[n]) <= CLIMB:
                    return x, z, k

    def node(self, at, reach=1.3):
        x, z = int((at[0] - self.o[0]) // CELL), int((at[2] - self.o[2]) // CELL); e = [(abs(self.h[x, z, k] - at[1]), k) for k in (0, 1) if abs(self.h[x, z, k] - at[1]) <= reach]; return (x, z, min(e)[1]) if e else None

    def flood(self, seed):
        seen, todo = {seed}, [seed]
        while todo:
            n = todo.pop()
            for d in range(8):
                q = self.next(n, d)
                if q is None or q in seen or d >= 4 and (self.next(n, 0 if STEP[d][0] > 0 else 1) is None or self.next(n, 2 if STEP[d][1] > 0 else 3) is None):
                    continue
                seen.add(q); todo.append(q)
        return seen


FLOOR = ("start", "foe", "item", "exit", "cover", "crowd", "boss", "bear", "sucker", "light")


def check(d, out):
    """out(ok, what, say). True when all rooms hang together for the game."""
    v = Nav(d); p = v.pit; first = p["rooms"][0]["id"]; s = v.node(p["marks"][first]["start1"]); ids = [r["id"] for r in p["rooms"]]
    if s is None:
        out(False, "the game's foes find their way (PitNav)", "nothing to stand on at the start"); return False
    on = v.flood(s)
    alone = [q for q in ids if p["doors"] and not any(q in (e["a"], e["b"]) for e in p["doors"])]
    for q in alone:                                                          # a room without a door (floor 3, the sky: the story brings you there) is walked from its own start; its boss stands in a crater
        own = v.node(p["marks"][q]["start1"]); on |= v.flood(own) if own else set()
    R = np.zeros(v.h.shape, bool); R[tuple(np.array(list(on)).T)] = True; have = ~np.isnan(v.h); share = [R[v.room == i].sum() / max(1, have[v.room == i].sum()) for i in range(len(ids))]; lost = [q for q, f in zip(ids, share) if f < .5]; bad = []
    for q in ids:
        for n, m in p["marks"][q].items():
            if n.rstrip("0123456789") in FLOOR and not (n == "boss" and ("arm1" in p["marks"][q] or q in alone)):        # a boss with arms stands in a solid pot and never walks (floor 2, room 13)
                g = v.node(m)
                if g is None or g not in on:
                    x, z = (int((m[a] - v.o[a]) // CELL) for a in (0, 2)); near = [(i, j, k) for i in range(x - 2, x + 3) for j in range(z - 2, z + 3) for k in (0, 1) if (i, j, k) in on and -.7 < m[1] - v.h[i, j, k] < (1.6 if n.startswith("item") else .7)]   # an item may lie on a shelf
                    if not near:
                        bad.append("%s %s (%.1f, %.1f, %.1f)" % (q, n, *m[:3]))
    out(not lost and not bad, "the game's foes find their way (PitNav)", ("cut off: " + ", ".join(lost) + "; " if lost else "") + ("marks out of reach: " + ", ".join(bad) if bad else "") or "%d places to stand; joined to the start: %s" % (v.nodes, " ".join("%s %.0f%%" % (q, 100 * f) for q, f in zip(ids, share)))); v.on = R; return not lost and not bad


if __name__ == "__main__":
    sys.exit(not check(sys.argv[1], lambda ok, a, b="": print("  %s  %s  %s" % ("PASS" if ok else "FAIL", a, b))))

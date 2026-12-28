"""pitkit_run - from a described floor to an installed one: marks, checks, light, files, pictures.

    python3 build_floorN.py [--plan] [--fast] [--only=04,05] [--shots=04,05-b] [--no-preview] [--install]
      --plan     shell, props, marks, checks and plan.png; no light, no files (seconds)
      --only     light and pictures for these rooms only (the others stay flat): for looking at one room; never installed
      --fast     coarse light, half-size pictures
      --install  copy into the game (refused if a check fails)
Always start it through  floors/bake.sh  (one bake at a time, 6 GB, 4 threads)."""
import hashlib
import json
import math
import os
import shutil
import subprocess
import sys
import time

import numpy as np

import roomkit as rk
from roomkit import mf, unit, smoothstep, rgb
from mapforge.mapdata import _box_tris
from mapforge.raycast import BVH

DOWN, UP = np.array([0, -1.0, 0]), np.array([0, 1.0, 0])
LUM = np.array([0.30, 0.55, 0.15])


def cast(bvh, O, D, far):
    O = np.atleast_2d(np.asarray(O, float)); D = np.broadcast_to(np.asarray(D, float), O.shape); t, tri, _, _ = bvh.intersect(O, D, far); return np.where(np.asarray(tri) >= 0, t, far), np.asarray(tri)


def ring_clear(bvh, P, r, heights, n=10):
    """How far a body of radius r at floor points P is from everything (0..r, meters) at the given heights."""
    best = np.full(len(P), float(r)); a = np.arange(n) * 2 * math.pi / n
    for h in heights:
        for q in a:
            t, _ = cast(bvh, P + [0, h, 0], [math.cos(q), 0, math.sin(q)], r); best = np.minimum(best, t)
    return best


# =============================================================================================== marks
def resolve_marks(k):
    """Puts every mark on its floor and looks whether somebody fits there."""
    bvh = k.bvh; bad = []; n = 0; free = lambda nm: nm.rstrip("0123456789") in ("start", "foe", "item", "exit", "cover", "crowd", "boss", "bear", "sucker", "kit", "lift", "junk", "cart", "rat", "gate", "alcove")                         # noqa: E731
    for key in k.order:
        r = k.rooms[key]
        for nm, m in r.marks.items():
            n += 1; x, z = m["x"], m["z"]
            if m["y"] is None:
                y0 = r.y + (m["up"] if m["up"] is not None else float(r.ground(x, z)) + 1.0); t, tri = cast(bvh, [(x, y0, z)], DOWN, 12.0)
                if tri[0] < 0:
                    bad.append("%s %s: no floor at (%.1f, %.1f)" % (key, nm, x, z)); m["at"] = (x, r.y, z); continue
                m["at"] = (x, y0 - float(t[0]), z)
            else:
                m["at"] = (x, m["y"], z)
            if not rk_inside(r, x, z) and not m["loose"] and m["y"] is None and nm.rstrip("0123456789") not in ("alcove", "locker"):
                bad.append("%s %s: outside its room (%.1f, %.1f)" % (key, nm, x, z))
            if m["loose"] or m["y"] is not None or not free(nm):
                continue
            P = np.array([m["at"]]); need = 0.30 if not nm.startswith(("boss", "bear")) else 1.2; got = ring_clear(bvh, P, need + 0.05, (0.45, 1.0, 1.6))[0]; t, _ = cast(bvh, P + [0, 0.3, 0], UP, 20); head = float(t[0]) + 0.3
            if got < need:
                bad.append("%s %s: only %.2f m free around (%.1f, %.1f)" % (key, nm, got, x, z))
            if head < 1.9:
                bad.append("%s %s: headroom %.2f m at (%.1f, %.1f)" % (key, nm, head, x, z))
        for q in ["start%d" % (i + 1) for i in range(4)] + ["foe%d" % (i + 1) for i in range(4)] + ["item1", "item2", "item3", "exit"]:
            if q not in r.marks:
                bad.append("%s: no mark %s" % (key, q))
    return n, bad


def rk_inside(r, x, z):
    from pitkit import inside
    return bool(inside(r.poly, np.array([x]), np.array([z]))[0])


# =============================================================================================== can you walk it
def walk(k, body=0.30, step=0.30):
    """Floods the whole floor from the first start, on foot (step up 0.45 m). Returns the points, their room, which were reached, and headroom."""
    bvh = k.bvh; P, own = [], []; from_, to_ = [], []
    for i, key in enumerate(k.order):
        r = k.rooms[key]; g = lambda a, b: np.arange(math.floor(a / step), math.ceil(b / step) + 1) * step                                     # noqa: E731
        X, Z = np.meshgrid(g(r.lo[0] - 0.3, r.hi[0] + 0.3), g(r.lo[1] - 0.3, r.hi[1] + 0.3), indexing="ij"); X, Z = X.ravel(), Z.ravel(); from pitkit import inside, edge_distance; q = inside(r.poly, X, Z) & (edge_distance(r.poly, X, Z) > 0.05)   # never a point inside a wall
        for d in k.doors:
            if key in (d["a"], d["b"]):
                f = d["f"]; u, v = (X - d["at"][0]) * f[0] + (Z - d["at"][2]) * f[1], (X - d["at"][0]) * f[1] - (Z - d["at"][2]) * f[0]; q |= (np.abs(u) < max(0.5, d["deep"] + 0.1)) & (np.abs(v) < d["w"] / 2 - 0.05) & ((u < 0.01) if key == d["a"] else (u >= 0.01))
        X, Z = X[q], Z[q]; y = np.full(len(X), r.y + float(r.roof(X, Z).max()) - 0.05) if len(X) else X; top = r.y + r.roof(X, Z) - 0.06; y = np.where(inside(r.poly, X, Z), top, r.y + 1.9); live = np.ones(len(X), bool)
        for d in k.doors:
            if key in (d["a"], d["b"]):
                near = np.hypot(X - d["at"][0], Z - d["at"][2]) < d["w"]; y = np.where(near & (~inside(r.poly, X, Z) | (edge_distance(r.poly, X, Z) < 0.05)), d["at"][1] + d["h"] - 0.1, y)
        for _ in range(4):                                                   # every floor above another
            j = np.flatnonzero(live)
            if not len(j):
                break
            t, tri = cast(bvh, np.stack([X[j], y[j], Z[j]], 1), DOWN, 30.0); ok = tri >= 0; live[j[~ok]] = False; j, t, tri = j[ok], t[ok], tri[ok]; T = k.solid[tri]; n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); n = np.abs(n[:, 1]) / np.maximum(np.linalg.norm(n, axis=1), 1e-9); yy = y[j] - t; good = n > 0.62; P += [np.stack([X[j[good]], yy[good], Z[j[good]]], 1)]; own += [np.full(good.sum(), i)]; y[j] = yy - 0.25; live[j] = y[j] > r.y - 6
    P = np.concatenate(P); own = np.concatenate(own); t, _ = cast(bvh, P + [0, 0.12, 0], UP, 20.0); head = t + 0.12; ok = head > 1.75; P, own, head = P[ok], own[ok], head[ok]; clear = ring_clear(bvh, P, body, (0.50, 1.0, 1.6), 12) > body - 0.02; P, own, head = P[clear], own[clear], head[clear]
    ix = np.round(P[:, [0, 2]] / step).astype(np.int64); cells = {}
    for i, (a, b) in enumerate(ix):
        cells.setdefault((int(a), int(b)), []).append(i)
    A, B = [], []
    for (a, b), v in cells.items():
        for da, db in ((1, 0), (0, 1), (1, 1), (1, -1)):
            for j in cells.get((a + da, b + db), ()):
                for i in v:
                    if abs(P[i, 1] - P[j, 1]) <= 0.45:
                        A.append(i); B.append(j)
    A, B = np.array(A), np.array(B); O = P[A] + [0, 0.62, 0]; D = P[B] + [0, 0.62, 0] - O; L = np.linalg.norm(D, axis=1); free = ~np.asarray(bvh.occluded(O, D / L[:, None], L)); A, B = A[free], B[free]
    reach = np.zeros(len(P), bool); s = np.array(k.rooms[k.order[0]].marks["start1"]["at"]); reach[np.argmin(((P - s) ** 2).sum(1))] = True
    while True:
        n = reach.sum(); reach[B[reach[A]]] = True; reach[A[reach[B]]] = True
        if reach.sum() == n:
            break
    return P, own, reach, head


def check_walk(k, out):
    ok = True
    for body, nm in ((0.30, "a body 0.6 m wide"), (0.60, "two side by side (1.2 m)")):
        P, own, reach, head = walk(k, body); lost = [key for i, key in enumerate(k.order) if not reach[own == i].any()]; part = [reach[own == i].mean() if (own == i).any() else 0 for i in range(len(k.order))]; out(not lost, "every room can be reached by %s" % nm, "lost: " + ", ".join(lost) if lost else "share of the floor reached: " + " ".join("%s %.0f%%" % (q, 100 * p) for q, p in zip(k.order, part))); ok &= not lost
        if body < 0.4:
            bad = []; R = P[reach]
            for key in k.order:
                for m_, m in k.rooms[key].marks.items():
                    if m["y"] is None and not m["loose"] and m_.rstrip("0123456789") not in ("alcove", "locker") and np.linalg.norm(R - np.array(m["at"]), axis=1).min() > 0.75:
                        bad.append(key + " " + m_)
            out(not bad, "every floor mark can be reached on foot", ", ".join(bad) or "all"); ok &= not bad; low = head[reach] < 2.0; out(low.mean() < 0.06, "headroom", "%.1f%% of the floor is under 2.0 m, lowest %.2f m" % (100 * low.mean(), head[reach].min())); k.walked = (P, own, reach)
    return ok


# =============================================================================================== is it closed
def check_sealed(k, out, h=0.4):
    """Closes the doors and floods the air of each room: a body must not get out."""
    T = [k.solid] + [_box_tris(b).astype(np.float32) for b in k.s.boxes if b.get("sourceLayer", 1) != 1]; bad = []
    for d in k.doors + [dict(at=(w["at"][0], w["at"][1], w["at"][2]), f=(math.sin(math.radians(w["yaw"])), math.cos(math.radians(w["yaw"]))), w=w["w"], h=w["h"]) for w in k.windows]:
        f = np.array([d["f"][0], 0, d["f"][1]]); s = np.array([f[2], 0, -f[0]]) * (d["w"] / 2 + 0.3); c = np.array(d["at"]) - [0, 0.3, 0]; u = np.array([0, d["h"] + 0.6, 0]); q = [c - s, c + s, c + s + u, c - s + u]; T.append(np.float32([[q[0], q[1], q[2]], [q[0], q[2], q[3]]]))
    bvh = BVH(np.concatenate(T).astype(np.float32))
    for key in k.order:
        r = k.rooms[key]; far = 1.4 + max([0.25] + [w["depth"] for w in r.openings]); deep = max([0] + [p["depth"] for p in r.pits]); high = max([0] + [p["depth"] for p in r.lids]); C = np.array(r.poly); top = float(r.roof(C[:, 0], C[:, 1]).max())
        lo = np.array([r.lo[0] - far, r.y - 1.5 - deep + min(0, float(r.ground(C[:, 0], C[:, 1]).min())), r.lo[1] - far]); hi = np.array([r.hi[0] + far, r.y + max(top, r.h) + high + 1.5, r.hi[1] + far]); a = [np.arange(l + o, g, h) for l, g, o in zip(lo, hi, (0.013, 0.057, 0.131))]; P = np.stack(np.meshgrid(*a, indexing="ij"), -1); way = []   # odd offsets: no ray may run inside a wall
        for ax in range(3):
            q = [slice(None)] * 3; q[ax] = slice(0, -1); O = P[tuple(q)].reshape(-1, 3); d = np.zeros(3); d[ax] = 1.0; D = np.tile(d, (len(O), 1)); way.append((~(np.asarray(bvh.occluded(O, D, h)) | np.asarray(bvh.occluded(O + d * h, -D, h)))).reshape(P[tuple(q)].shape[:3]))
        s = np.array(r.marks["start1"]["at"]) + [0, 1.1, 0]; on = np.zeros(P.shape[:3], bool); on[tuple(int(np.argmin(abs(a[i] - s[i]))) for i in range(3))] = True
        while True:
            n = on.sum()
            for ax in range(3):
                l, g = [slice(None)] * 3, [slice(None)] * 3; l[ax], g[ax] = slice(0, -1), slice(1, None); l, g = tuple(l), tuple(g); on[g] |= on[l] & way[ax]; on[l] |= on[g] & way[ax]
            if on.sum() == n:
                break
        rim = np.ones(on.shape, bool); rim[1:-1, 1:-1, 1:-1] = False; o = P[on & rim]
        if len(o):                                                           # where did it slip through? the first flooded cells outside the outline
            from pitkit import inside, edge_distance
            q = P[on]; away = edge_distance(r.poly, q[:, 0], q[:, 2]); e = q[~inside(r.poly, q[:, 0], q[:, 2]) & (away > 0.1) & (away < 0.8)]; ops = [(*(r.edge(w["edge"])[0] + r.edge(w["edge"])[1] * w["u"]), w["w"]) for w in r.openings]
            e = np.array([v for v in e if all(math.hypot(v[0] - a, v[2] - b) > w_ / 2 + 0.7 for a, b, w_ in ops)]) if len(e) else e; hole = e if len(e) else q[(q[:, 1] > r.y + r.h) | (q[:, 1] < r.y - 1)]; hole = hole if len(hole) else o; hole = hole[np.argsort(np.linalg.norm(hole - s, axis=1))]; bad.append("%s near (%.1f, %.1f, %.1f)" % (key, *hole[0]))
    out(not bad, "nobody gets out of a room", ", ".join(bad) or "sealed for a body 0.4 m wide, doors shut"); return not bad


def stand_points(k, key, step=1.6):
    P, own, reach = k.walked; i = k.order.index(key); q = P[(own == i) & reach]; k_ = np.round(q / [step, 1.0, step]).astype(np.int64); _, j = np.unique(k_, axis=0, return_index=True); return q[j]


def check_slits(k, out, n=700):
    """Looks around from everywhere: every ray must end on the front of something."""
    vis = [it for it in k.s.items if it.visible and k.s.mats[it.mat].name not in {k.mat[q].name for q in ("beam", "decal", "cloth")}]; T = np.concatenate([it.mesh.P[it.mesh.I] for it in vis]).astype(np.float32); bvh = k.eye = BVH(T); g = np.random.default_rng(1); D = rk.unit_rows(g.normal(size=(n, 3))); sky, back_, seen = [], [], 0; N = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]).astype(float); name = np.concatenate([np.full(it.mesh.nt, j) for j, it in enumerate(vis)]); two = np.concatenate([np.full(it.mesh.nt, it.mat == k.mat["glow"].id if hasattr(k.mat["glow"], "id") else k.s.mats[it.mat] is k.mat["glow"]) for it in vis])
    for key in k.order:
        S = stand_points(k, key, 2.2); S = S[:60]; O = np.repeat(S + [0, 1.6, 0], n, 0); d = np.tile(D, (len(S), 1)); t, tri = cast(bvh, O, d, 200.0); miss = tri < 0; q = np.maximum(tri, 0); back = ~miss & ((N[q] * d).sum(1) > 0) & (np.linalg.norm(N[q], axis=1) > 1e-6) & ~two[q]; seen += len(O)
        for w, bad, few in ((np.flatnonzero(miss), sky, 0), (np.flatnonzero(back), back_, 0.002 * len(O))):
            if len(w) > few:
                c = O[w] + d[w] * np.minimum(t[w], 30)[:, None]; _, j, cnt = np.unique(np.round(c / 0.6).astype(int), axis=0, return_index=True, return_counts=True); q = int(np.argmax(cnt)); i = w[j[q]]; bad.append("%s %s seen %d times, most at (%.1f, %.1f, %.1f)" % (key, "sky" if miss[i] else "back of " + k.s.mats[vis[name[tri[i]]].mat].name, len(w), *c[j[q]]))
    out(not sky, "no slits to the sky", "; ".join(sky) or "%d looks" % seen); out(not back_, "no backs of walls and things", "; ".join(back_) or "under 2 in 1000 looks everywhere"); return not sky and not back_


def find_see(k):
    """Which rooms can be seen from which, all doors open."""
    from pitkit import inside
    g = np.random.default_rng(3); aim = {}
    for key in k.order:
        r = k.rooms[key]; X, Z = g.uniform(r.lo[0], r.hi[0], 900), g.uniform(r.lo[1], r.hi[1], 900); q = inside(r.poly, X, Z); X, Z = X[q], Z[q]; lo, hi = r.ground(X, Z), r.roof(X, Z); q = hi - lo > 0.3; X, Z, lo, hi = X[q], Z[q], lo[q], hi[q]; aim[key] = np.stack([X, r.y + lo + 0.05 + g.random(len(X)) ** 1.2 * (hi - lo - 0.1), Z], 1)[:420]
    for a in k.order:
        S = stand_points(k, a, 1.8) + [0, 1.65, 0]; S = np.concatenate([S, S + [0, 0.5, 0]]); q = k.rooms[a]; S[:, 1] = np.minimum(S[:, 1], q.y + q.roof(S[:, 0], S[:, 2]) - 0.15)
        for b in k.order:
            if a == b:
                continue
            O = np.repeat(S, len(aim[b]), 0); Q = np.tile(aim[b], (len(S), 1)); j = np.linalg.norm(Q - O, axis=1) < 90; O, Q = O[j], Q[j]
            if len(O) > 60000:
                j = g.choice(len(O), 60000, False); O, Q = O[j], Q[j]
            d = Q - O; L = np.linalg.norm(d, axis=1)
            if len(O) and (~np.asarray(k.eye.occluded(O, d / L[:, None], L - 0.02))).any():
                k.rooms[a].see.add(b)
    for a in k.order:                                                        # what is seen one way is seen the other way
        for b in k.rooms[a].see:
            k.rooms[b].see.add(a)


# =============================================================================================== light
def lift(m, by=0.06):
    """Where the light of each corner is measured: a little toward the middle of its faces, so that corners at walls and edges are not black."""
    P = m.P.astype(float); I = m.I; v = P[I].mean(1)[:, None] - P[I]; v /= np.maximum(np.linalg.norm(v, axis=2, keepdims=True), 1e-9); d, n = np.zeros_like(P), np.zeros(len(P)); np.add.at(d, I.ravel(), v.reshape(-1, 3)); np.add.at(n, I.ravel(), 1.0); q = np.linalg.norm(d, axis=1) / np.maximum(n, 1); return d / np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-9) * (by * smoothstep(0.15, 0.5, q))[:, None]


def edge_errors(k, it, bake, min_len):
    m = it.mesh; P, N, I = m.P.astype(float), m.N.astype(float), m.I.astype(np.int64); e = np.sort(np.concatenate([I[:, [0, 1]], I[:, [1, 2]], I[:, [2, 0]]]), 1); u, inv = np.unique(e, axis=0, return_inverse=True); a, b = u[:, 0], u[:, 1]; L = np.linalg.norm(P[a] - P[b], axis=1); err = np.zeros(len(u)); c = np.flatnonzero(L > min_len)
    if len(c):
        off = lift(m); E = bake.direct(P + off, N); Nm = (N[a] + N[b])[c]; Nm /= np.maximum(np.linalg.norm(Nm, axis=1, keepdims=True), 1e-9); Em = bake.direct((P[a] + P[b])[c] / 2 + (off[a] + off[b])[c] / 2, Nm); err[c] = np.abs(np.minimum(Em, 1.2) - np.minimum((E[a] + E[b])[c] / 2, 1.2)).max(1) * np.minimum(L[c], 2.0)
    return u, inv.reshape(-1).reshape(3, -1).T, err


def bake_light(k, only=None, fast=False):
    """Lamps, two bounces, fine shadow edges, every room with its own darkness."""
    t0 = time.time(); lit = k.lit_items(); room = lambda it: k.room_of[id(it)]; want = {k.rooms[q].i for q in only} if only else set(range(len(k.order))); lamps = k.lamps                                                            # noqa: E731
    if only:
        lo = [np.array([k.rooms[q].lo[0], -99, k.rooms[q].lo[1]]) for q in only]; hi = [np.array([k.rooms[q].hi[0], 99, k.rooms[q].hi[1]]) for q in only]; k.lamps = [l for l in lamps if any((l[0] > a - 6).all() and (l[0] < b + 6).all() for a, b in zip(lo, hi))]
    near = [it for it in lit if not only or any((it.mesh.P.min(0) < b + 1).all() and (it.mesh.P.max(0) > a - 1).all() for a, b in zip(lo, hi))]; bake = rk.Bake(k, near); bake.solve(); print("  bake: %d triangles, %d lamps, bounces %.1f s" % (len(bake.T), len(k.lamps), time.time() - t0)); work = [it for it in lit if room(it) in want]
    used = {}
    for it in k.s.items:
        if it.visible:
            used[room(it)] = used.get(room(it), 0) + it.mesh.nt
    for q in range(1 if fast else 3):
        n0 = n1 = 0
        for i in sorted(want):
            its = [it for it in work if id(it) in k.shell and room(it) == i]; E = [edge_errors(k, it, bake, (0.8, 0.5, 0.33)[q]) for it in its]
            if not E:
                continue
            every = np.sort(np.concatenate([e[2] for e in E]))[::-1]; left = max(0, k.room_tris - used[i]); n = int(left / 2.2 / ((1 if fast else 3) - q)); tol = max(0.045, float(every[min(n, len(every) - 1)])) if n > 0 else 1e9
            for it, (u, inv, err) in zip(its, E):
                n0 += it.mesh.nt; id_ = it.mesh.nt
                if (err > tol).any():
                    it.mesh = rk.split_edges(it.mesh, u, inv, err > tol)
                used[i] += it.mesh.nt - id_; n1 += it.mesh.nt
        print("    refine round %d: %d -> %d shell triangles, %.1f s" % (q + 1, n0, n1, time.time() - t0))
    P = np.concatenate([it.mesh.P + lift(it.mesh) for it in work]); N = np.concatenate([it.mesh.N for it in work]).astype(float); N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9); own = np.concatenate([np.full(it.mesh.nv, room(it)) for it in work]); key = np.concatenate([np.round(P * 12), np.round(N * 3), own[:, None]], 1).astype(np.int64); _, idx, inv = np.unique(key, axis=0, return_index=True, return_inverse=True); inv = inv.reshape(-1); p, n = P[idx], N[idx]
    amb = np.array([k.rooms[q].amb for q in k.order]); E = k.gain[0] * bake.direct(p, n) + k.gain[1] * bake.gather(p, n, 24 if fast else 64, 1) + amb[own[idx]] * (0.85 + 0.30 * n[:, 1:2]); E = k.grade(E); V = (E / k.env_light(n))[inv]; at = 0
    for it in work:
        nv = it.mesh.nv; it.mesh.C[:, :3] = (it.mesh.C[:, :3] * V[at:at + nv]).astype(np.float32); at += nv
    for it in lit:
        if room(it) not in want:
            nn = it.mesh.N / np.maximum(np.linalg.norm(it.mesh.N, axis=1, keepdims=True), 1e-9); it.mesh.C[:, :3] *= np.float32(0.5 / k.env_light(nn.astype(float)))
    print("  bake: %d light samples, %.1f s in all" % (len(idx), time.time() - t0)); k.lamps = lamps; return bake


def probes(k, bake, cell=2.5):
    """Light in the air for foes and hands: the mean of the three brightest of six directions, as the eye sees it (gamma)."""
    from pitkit import inside
    lo = np.array([min(r.lo[0] for r in k.rooms.values()), min(r.y + min(0, float(r.ground(*np.array(r.poly).T).min())) for r in k.rooms.values()), min(r.lo[1] for r in k.rooms.values())]); hi = np.array([max(r.hi[0] for r in k.rooms.values()), max(r.y + r.h for r in k.rooms.values()), max(r.hi[1] for r in k.rooms.values())]); size = np.ceil((hi - lo) / cell).astype(int); C = np.stack(np.meshgrid(*[lo[i] + (np.arange(size[i]) + 0.5) * cell for i in range(3)], indexing="ij"), -1).reshape(-1, 3); out = np.zeros((len(C), 3)); w = np.zeros(len(C)); D6 = np.concatenate([np.eye(3), -np.eye(3)])

    def light(P, r):
        E = np.stack([k.grade(k.gain[0] * bake.direct(P, np.tile(d, (len(P), 1))) + k.gain[1] * bake.gather(P, np.tile(d, (len(P), 1)), 16, 2) + r.amb) for d in D6], 1); o = np.argsort(-(E @ LUM), 1)[:, :3]; return np.take_along_axis(E, o[..., None], 1).mean(1)
    stat = {}
    for key in k.order:
        r = k.rooms[key]
        for off in ((0, 0, 0), (0.7, 0.2, 0.7), (-0.7, -0.4, 0.7), (0.7, -0.4, -0.7), (-0.7, 0.2, -0.7)):
            Q = C + off; q = inside(r.poly, Q[:, 0], Q[:, 2]); q[q] &= (Q[q, 1] > r.y + r.ground(Q[q, 0], Q[q, 2]) + 0.05) & (Q[q, 1] < r.y + r.roof(Q[q, 0], Q[q, 2]) - 0.05); j = np.flatnonzero(q)
            if len(j):
                out[j] += light(Q[j], r); w[j] += 1
        S = stand_points(k, key, 1.6) + [0, 1.2, 0]; E = light(S, r); m = E.max(1); stat[key] = (E.mean(0), float(m.mean()), float(np.quantile(m, 0.03)), float(m.max()), S[np.argmin(m)] - [0, 1.2, 0]); r.shine = stat[key]
    have = w > 0; out[have] /= w[have][:, None]; G = out.reshape(*size, 3); H = have.reshape(size)
    while not H.all():                                                       # cells in walls take the light of their neighbors
        s, n = np.zeros_like(G), np.zeros(H.shape)
        for ax in range(3):
            for d in (1, -1):
                q = np.roll(H, d, ax).copy(); e = [slice(None)] * 3; e[ax] = 0 if d == 1 else -1; q[tuple(e)] = False; s += np.roll(G, d, ax) * q[..., None]; n += q
        new = ~H & (n > 0); G[new] = s[new] / n[new][:, None]; H |= new
    return (np.clip(G, 0, 1) * 255 + 0.5).astype(np.uint8), lo, size, stat


# =============================================================================================== files
def meta(path, folder=False):
    """The .meta next to a file under Assets; its guid is the md5 of the path, so it never changes. An existing one stays."""
    rel = os.path.relpath(path, os.path.join(rk.SPEED, "Assets"))
    if not os.path.exists(path + ".meta"):
        open(path + ".meta", "w").write("fileFormatVersion: 2\nguid: %s\n%sDefaultImporter:\n  externalObjects: {}\n  userData: \n  assetBundleName: \n  assetBundleVariant: \n" % (hashlib.md5(rel.encode()).hexdigest(), "folderAsset: yes\n" if folder else ""))


def install(k):
    import forge_install
    from pitkit import PIT
    base = os.path.join(PIT, "Floors"); dest = os.path.join(base, k.floor_slug); os.makedirs(dest, exist_ok=True); [meta(p, True) for p in (PIT, base, dest)]; new = set(os.listdir(k.out))
    for f in os.listdir(dest):                                               # leftovers of an older build of this floor
        if f.removesuffix(".meta") not in new:
            os.remove(os.path.join(dest, f))
    for f in sorted(new):
        shutil.copyfile(os.path.join(k.out, f), os.path.join(dest, f + ".tmp~")); os.replace(os.path.join(dest, f + ".tmp~"), os.path.join(dest, f)); meta(os.path.join(dest, f))
    print("installed %s  manifest %s" % (dest, forge_install.seal(dest)))


def files(k, gameplay=None):
    """map.json, geometry.bytes, textures, gameplay.json, pit.json."""
    s = k.s
    for it in s.items:
        it.vis_range = 1000.0 + k.room_of[id(it)] if it.visible else 0.0
    first = k.rooms[k.order[0]]; lo = np.min([r.lo for r in k.rooms.values()], 0) - 1; hi = np.max([r.hi for r in k.rooms.values()], 0) + 1; y0 = min(r.y + min([0.0] + [-p["depth"] for p in r.pits]) for r in k.rooms.values()) - 12; y1 = max(r.y + r.h for r in k.rooms.values()) + 8
    s.bounds(lo[0], lo[1], hi[0], hi[1]); s.map_bounds = ((lo[0] - 20, y0, lo[1] - 20), (hi[0] + 20, y1, hi[1] + 20)); s.kill_floor(y0); s.camera_far(200); m = first.marks["start1"]; p = (m["at"][0], m["at"][1] + 0.05, m["at"][2]); s.warmup(p, m["yaw"]); s.spawn(p, m["yaw"])
    pano = os.path.join(k.stage, k.sky_file); from PIL import Image; Image.new("RGB", (512, 256), (13, 9, 17)).save(pano, quality=90)
    e = s.env; e.sky(mode="panorama", panorama=k.sky_file, sunGlow=0.0, energy=1.0, yaw=0.0, zenith=(0.05, 0.035, 0.065), horizon=(0.05, 0.035, 0.065), nadir=(0.05, 0.035, 0.065), clouds=0.0); e.sun(azimuth=200.0, elevation=55.0, color=(1.0, 0.9, 0.8), intensity=0.0, shadows=False, shadowStrength=0.0); e.ambient(sky=k.amb["sky"], equator=k.amb["equator"], ground=k.amb["ground"], intensity=1.0); e.fog(density=0.0, color=(0.05, 0.04, 0.07), enabled=False); e.reflections(0.3); e.data["reflections"]["probe"] = [float(v) for v in (p[0], p[1] + 2, p[2])]; e.light_pool(max=6, distance=30)
    keep = s.validate; s.validate = lambda: ([], []); out = s.build(k.out, cell=-1); s.validate = keep; shutil.copyfile(pano, os.path.join(out, k.sky_file)); mp = os.path.join(out, "map.json"); man = json.load(open(mp)); drop, used = set(), set()
    for r in man["materials"]:                                               # baked light: no roughness, metal and occlusion maps
        if r["name"] in k.trim_maps:
            for q in ("roughnessMap", "metallicMap", "occlusionMap"):
                drop.add(r[q]); r[q] = ""
            r["roughness"] = 0.9; r["metallic"] = 0.0
        if not r["uvTriplanar"]:
            r["uvOffset"] = [0, round(1 - r["uvScale"][1], 6), 0]
        used |= {r[q] for q in ("color", "normal", "roughnessMap", "metallicMap", "occlusionMap", "emissionMap")}
    rows = {q["name"]: q for q in man["materials"]}
    if "cloth" in rows and "trim" in rows and rows["cloth"]["color"] != rows["trim"]["color"]:          # one skin, one texture in memory
        drop.add(rows["cloth"]["color"]); used.discard(rows["cloth"]["color"]); rows["cloth"]["color"] = rows["trim"]["color"]
    where = [q for q in man if isinstance(man[q], list) and any(isinstance(v, (int, float)) and v >= 1000 for v in man[q])] + ["forge." + q for q in man.get("forge", {}) if isinstance(man["forge"][q], list) and any(isinstance(v, (int, float)) and v >= 1000 for v in man["forge"][q])]; assert len(where) == 1, where
    box, name = (man["forge"], where[0][6:]) if where[0].startswith("forge.") else (man, where[0]); rng = box[name]; chunks = {q: [] for q in range(len(k.order))}
    for i, v in enumerate(rng):
        if v >= 1000:
            chunks[int(round(v - 1000))].append(i)
    box[name] = [0.0 if v >= 1000 else v for v in rng]; json.dump(man, open(mp, "w"), separators=(",", ":")); [os.remove(os.path.join(out, f)) for f in drop - used - {""} if os.path.exists(os.path.join(out, f))]
    gp = os.path.join(out, "gameplay.json"); play = json.load(open(gp)); play["closeQuarters"] = dict(cell=2.5, origin=[0, 0, 0], heat=1.35, speedKill=14, warp=0.35); play.update(gameplay or {}); json.dump(play, open(gp, "w"), indent=1); return out, chunks


def pit_json(k, out, chunks, bake):
    G, lo, size, stat = probes(k, bake); G.transpose(2, 1, 0, 3).tofile(os.path.join(out, "probes.bytes")); R = lambda v, n=3: [round(float(q), n) for q in v]; rooms = []                              # noqa: E731
    for key in k.order:
        r = k.rooms[key]; q = np.array(r.poly); g0 = float(min(0, r.ground(q[:, 0], q[:, 1]).min())); flat = r.boxes or [(r.lo[0], r.lo[1], r.hi[0], r.hi[1])]; c = np.clip(stat[key][0], 0, None) ** 2.2; c = c / max(c.max(), 1e-6)
        niches = []
        for o in r.openings:                                                 # walk-in niches count as part of the room
            if not o["door"] and o.get("back") is not None and o["w"] >= 1.0 and o["h"] >= 1.6 and o["depth"] >= 0.6:
                e, d, L, n = r.edge(o["edge"]); m = e + d * o["u"]; Q = np.array([m + d * v * o["w"] / 2 + n * u for v in (-1, 1) for u in (0.1, -o["depth"])]); niches.append(R((Q[:, 0].min(), o["y"], Q[:, 1].min(), Q[:, 0].max(), o["y"] + o["h"], Q[:, 1].max()), 2))
        for d in k.doors:                                                    # the threshold between the two walls belongs to the room you come from: without it nobody finds the way through a door
            if d["a"] == key:
                a, f = np.array(d["at"], float), d["f"]; Q = np.array([(a[0] + f[0] * u + f[1] * v * d["w"] / 2, a[2] + f[1] * u - f[0] * v * d["w"] / 2) for u in (-d["deep"] - 0.05, d["deep"] + 0.05) for v in (-1, 1)]); niches.append(R((Q[:, 0].min(), a[1], Q[:, 1].min(), Q[:, 0].max(), a[1] + d["h"], Q[:, 1].max()), 2))
        rooms.append(dict(id=key, name=r.name, boxes=[R((b[0], r.y + g0, b[1], b[2], r.y + r.h, b[3]), 2) for b in flat] + niches, chunks=chunks[r.i], see=sorted(r.see), light=R(c), level=round(stat[key][1], 3)))
    doc = dict(version=1, slug=k.floor_slug, title=k.title, rooms=rooms, doors=[dict(id=d["id"], a=d["a"], b=d["b"], at=R(d["at"]), yaw=d["yaw"], w=d["w"], h=d["h"], kind=d["kind"]) for d in k.doors], marks={key: {n: R((*m["at"], m["yaw"])) for n, m in k.rooms[key].marks.items()} for key in k.order}, probes=dict(file="probes.bytes", cell=2.5, origin=R(lo), size=[int(v) for v in size]))
    json.dump(doc, open(os.path.join(out, "pit.json"), "w"), separators=(",", ":")); assert os.path.getsize(os.path.join(out, "probes.bytes")) == 3 * int(np.prod(size)); return doc, stat


def draw_plan(k, path):
    import matplotlib
    matplotlib.use("Agg"); import matplotlib.pyplot as plt
    lo = np.min([r.lo for r in k.rooms.values()], 0) - 2; hi = np.max([r.hi for r in k.rooms.values()], 0) + 2; w = 24.0; fig, ax = plt.subplots(figsize=(w, w * (hi[1] - lo[1]) / (hi[0] - lo[0]))); ax.set_facecolor("#15101c"); fig.patch.set_facecolor("#15101c")
    for b in k.s.boxes:                                                      # solid things
        if b.get("name", "").split(" ")[0] in ("wall", "slab"):
            continue
        T = _box_tris(b); c = T.reshape(-1, 3); q = c[c[:, 1] > c[:, 1].max() - 0.05][:, [0, 2]]
        if len(q) >= 3:
            o = np.argsort(np.arctan2(*(q - q.mean(0)).T)); ax.fill(*q[o].T, color="#6a5a7a", alpha=0.45, lw=0, zorder=2)
    for r in k.rooms.values():
        ax.fill(*np.array(r.poly).T, facecolor=r.light, alpha=0.25, edgecolor="white", lw=1.6, zorder=1); ax.text(r.lo[0] + 0.3, r.hi[1] - 0.3, "%s %s" % (r.key, r.name), color="white", fontsize=11, va="top", weight="bold", zorder=6)
        for p in r.pits:
            ax.fill(*np.array(p["poly"]).T, facecolor="black", edgecolor="#ff3d94", zorder=2)
        for n, m in r.marks.items():
            c = {"start": "#7dff9a", "foe": "#ff5a4a", "item": "#ffe14a", "exit": "#ffffff", "high": "#ff9ad0", "pick": "#00e5ff"}.get(n.rstrip("0123456789"), "#ffb23a"); a = math.radians(m["yaw"]); ax.plot(m["x"], m["z"], "o", color=c, ms=4, zorder=5); ax.plot([m["x"], m["x"] + 0.7 * math.sin(a)], [m["z"], m["z"] + 0.7 * math.cos(a)], color=c, lw=1, zorder=5); ax.text(m["x"] + 0.12, m["z"] + 0.12, n, color=c, fontsize=5, zorder=6)
    for d in k.doors:
        s = np.array([d["f"][1], -d["f"][0]]) * d["w"] / 2; c = np.array([d["at"][0], d["at"][2]]); ax.plot(*np.array([c - s, c + s]).T, color="#ff3d94", lw=5, zorder=4)
    for d in k.windows:
        a = math.radians(d["yaw"]); s = np.array([math.cos(a), -math.sin(a)]) * d["w"] / 2; c = np.array([d["at"][0], d["at"][2]]); ax.plot(*np.array([c - s, c + s]).T, color="#5aa9ff", lw=5, zorder=4)
    ax.set_xlim(lo[0], hi[0]); ax.set_ylim(lo[1], hi[1]); ax.set_aspect("equal"); ax.tick_params(colors="white"); ax.set_xticks(np.arange(math.ceil(lo[0] / 5) * 5, hi[0], 5)); ax.set_yticks(np.arange(math.ceil(lo[1] / 5) * 5, hi[1], 5)); ax.grid(color="white", alpha=0.10); fig.tight_layout(); fig.savefig(path, dpi=80); plt.close(fig)


# =============================================================================================== pictures
def draw(k, shots, scale, jobs=4):
    os.makedirs(k.previews, exist_ok=True); json.dump(dict(shots=shots, scale=scale, jobs=jobs), open(os.path.join(k.stage, "shots.json"), "w")); env = dict(os.environ, OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1"); kids = [subprocess.Popen([sys.executable, k.script, "--draw=%d" % q], env=env) for q in range(min(jobs, len(shots)))]
    if any([p.wait() for p in kids]):
        print("  A PICTURE PROCESS FAILED")


def draw_part(k, q):
    from PIL import Image
    todo = json.load(open(os.path.join(k.stage, "shots.json"))); lk = rk.Look(k)
    for sh in todo["shots"][q::todo["jobs"]]:
        Image.fromarray((lk.render(sh, int(sh["width"] * todo["scale"]), int(sh["height"] * todo["scale"])) * 255 + 0.5).astype(np.uint8)).save(os.path.join(k.previews, sh["name"] + ".png"))


def contact(k, names, path, cols=2, w=960):
    from PIL import Image
    ims = [Image.open(os.path.join(k.previews, n + ".png")).convert("RGB") for n in names if os.path.exists(os.path.join(k.previews, n + ".png"))]
    if ims:
        h = int(w * ims[0].height / ims[0].width); rows = -(-len(ims) // cols); S = Image.new("RGB", (w * cols, h * rows)); [S.paste(im.resize((w, h), Image.LANCZOS), ((i % cols) * w, (i // cols) * h)) for i, im in enumerate(ims)]; S.save(path, quality=90)


# =============================================================================================== all of it
def run(k, plan, assemble, views, gameplay=None):
    for a in sys.argv:
        if a.startswith("--draw="):
            return draw_part(k, int(a[7:]))
    arg = lambda n: next((a.split("=", 1)[1].split(",") for a in sys.argv if a.startswith(n + "=")), None)                                                                       # noqa: E731
    fast, only, t0 = "--fast" in sys.argv, arg("--only"), time.time(); os.makedirs(k.stage, exist_ok=True); plan(k)
    for r in k.rooms.values():
        r.amb = np.clip(rgb(r.amb[0]) * r.amb[1], 0, 1) if isinstance(r.amb, tuple) else rgb(r.light) * r.amb
    k.build_shell(); assemble(k); k.M = None; k.flush(); views(k); k.solid = k.solid_tris(); k.bvh = BVH(k.solid); lines, good = [], [True]; print("built %d triangles, %d boxes, %d lamps, %.1f s" % (sum(it.mesh.nt for it in k.s.items if it.visible), len(k.s.boxes), len(k.lamps), time.time() - t0))

    def out(ok, what, say=""):
        lines.append("%s  %-46s %s" % ("PASS" if ok else "FAIL", what, say)); print("  " + lines[-1]); good[0] &= bool(ok)
    n, bad = resolve_marks(k); out(not bad, "%d marks stand well" % n, "; ".join(bad)); thin = [d["id"] for d in k.doors if d["w"] < 2.0 or d["h"] < 2.2]; out(not thin, "doors at least 2.0 x 2.2 m", ", ".join(thin)); lost = [b for a, b in zip(k.order[:-1], k.order[1:]) if not any((d["a"], d["b"]) == (a, b) for d in k.doors)]; out(not lost, "doors lead through the rooms in order", ", ".join(lost)); draw_plan(k, os.path.join(k.evidence, "plan.png")); check_walk(k, out); check_sealed(k, out); check_slits(k, out); find_see(k); print("checked, %.1f s" % (time.time() - t0))
    if "--plan" in sys.argv:
        table(k, lines); open(os.path.join(k.evidence, "checks.txt"), "w").write("\n".join(lines) + "\n"); return
    k.settle(rounds=2 if fast or only else 4); k.tidy(); bake = bake_light(k, only, fast); k.lean_colliders(); d, chunks = files(k, gameplay); doc, stat = pit_json(k, d, chunks, bake); import forge_install, pitkit_nav
    pitkit_nav.check(d, out)
    errors, warns = forge_install.validate(d); errors = [e for e in errors if not e.startswith(("gameplay spawns.", "gameplay loot."))]   # rules for matches: a crawl has one spawn and no loot
    out(not errors, "the game's loader takes it (forge_install.validate)", "; ".join(errors)); [print("  note:", w) for w in warns if "vis" not in w]
    dark = ["%s %.2f, darkest at (%.1f, %.1f, %.1f)" % (q, stat[q][2], *stat[q][4]) for q in k.order if stat[q][2] < (0.15 if k.rooms[q].level < 0.25 else 0.25) and (not only or q in only)]; out(not dark or fast, "a foe stands out in the darkest corner", ", ".join(dark)); table(k, lines, chunks, out, stat)
    from PIL import Image
    tex = sum(int(np.prod(Image.open(os.path.join(d, f)).size)) * 4 * 1.333 for f in os.listdir(d) if f.endswith((".png", ".jpg")) and f != "preview.jpg") / 1048576; tris = sum(it.mesh.nt for it in k.s.items if it.visible); out(tex <= 90 and tris <= 600000 and len(json.load(open(os.path.join(d, "map.json")))["materials"]) <= 30, "whole floor", "%d triangles, %d materials, %.0f MB textures, %.1f MB geometry" % (tris, len(json.load(open(os.path.join(d, "map.json")))["materials"]), tex, os.path.getsize(os.path.join(d, "geometry.bytes")) / 1048576)); open(os.path.join(k.evidence, "checks.txt"), "w").write("\n".join(lines) + "\n"); print("files ready, %.1f s" % (time.time() - t0))
    if "--install" in sys.argv:
        if not good[0] or fast or only:
            print("NOT INSTALLED: " + ("a check failed" if not good[0] else "--fast and --only builds stay out of the game"))
        else:
            cover = os.path.join(k.previews, "%s.png" % k.cover); [Image.open(c).convert("RGB").resize((512, 288), Image.LANCZOS).save(os.path.join(d, "preview.jpg"), quality=88) for c in (cover,) if os.path.exists(c)]; install(k)
    if "--no-preview" not in sys.argv:
        pickd = arg("--shots") or only; todo = [q for q in k.shots_ if not pickd or any(q["name"].startswith(o) for o in pickd)]; draw(k, todo, 0.5 if fast else 0.75); contact(k, [q["name"] for q in todo], os.path.join(k.evidence, "sheet.jpg")); print("%d pictures, %.1f s" % (len(todo), time.time() - t0))


def table(k, lines, chunks=None, out=None, stat=None):
    """Triangles and draw calls: each room alone, and with everything it can see."""
    tri = {q: 0 for q in range(len(k.order))}
    for it in k.s.items:
        if it.visible:
            tri[k.room_of[id(it)]] += it.mesh.nt
    calls = {q: len(chunks[q]) if chunks else len({it.mat for it in k.s.items if it.visible and k.room_of[id(it)] == q}) for q in tri}; bad = []; rows = []
    for key in k.order:
        r = k.rooms[key]; v = [r.i] + [k.rooms[q].i for q in r.see]; a, b = sum(tri[q] for q in v), sum(calls[q] for q in v); over = a > 90000 or b > 60; bad += [key] if over else []; rows.append("    %s %-13s %6d tris %3d draws | with %-16s %6d tris %3d draws%s%s" % (key, r.name, tri[r.i], calls[r.i], ",".join(sorted(r.see)), a, b, "  <-- over" if over else "", "" if not stat else "   light mean %.2f dark %.2f" % stat[key][1:3]))
    (out or (lambda ok, w, s="": (lines.append("%s  %s %s" % ("PASS" if ok else "note", w, s)), print("  " + lines[-1]))))(not bad, "views within 90,000 triangles and 60 draw calls", ", ".join(bad)); lines += rows; print("\n".join(rows))

"""Checks of THE GREEN ROOM that roomkit does not have: sight lines over 25 m with the moon in each of its places, the moon's way, starts out of
each other's sight (over all floors, body and head). build_green_room.py --sight"""
import math

import numpy as np


def box(lo, hi):
    lo, hi = np.asarray(lo, float), np.asarray(hi, float); v = np.array([[(lo, hi)[(q >> a) & 1][a] for a in range(3)] for q in range(8)]); f = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    return np.float32([[v[a], v[b], v[c]] for q in f for a, b, c in ((q[0], q[1], q[2]), (q[0], q[2], q[3]))])


def moon_tris(mod, x, y):
    """The crescent as a player's eye meets it: hull, two horns."""
    m = mod.MOON; h, t, b, a = m["half"], m["thick"], m["below"], m["above"]
    return np.concatenate([box((x - h * 0.8, y - b, -t), (x + h * 0.8, y, t)), box((x - h, y - b * 0.55, -t), (x - h * 0.72, y + a, t)), box((x + h * 0.72, y - b * 0.55, -t), (x + h, y + a, t))])


def way(mod, n=61):
    """Deck places along both legs (x, y): the same rule as SpeedMoon.cs."""
    m = mod.MOON; out = []
    for leg in ("west", "east"):
        for t in np.linspace(0, 1, n):
            out.append((leg, t, *place(mod, leg, t)))
    return out


def place(mod, leg, t):
    m = mod.MOON; a, b = m[leg], m["top"]; s = t * t * t * (t * (6 * t - 15) + 10); y = a[1] + (b[1] - a[1]) * s
    lo, hi = m["turn_" + leg]; q = min(max((y - lo) / (hi - lo), 0.0), 1.0); q = q * q * (3 - 2 * q); return a[0] + (b[0] - a[0]) * q, y


def sight(k, plan, assemble, mod):
    from mapforge.raycast import BVH
    plan(k); k.build_shell(); assemble(k); k.flush(); see = np.concatenate([it.mesh.P[it.mesh.I] for it in k.s.items if it.visible and k.s.mats[it.mat].name != "beam"]).astype(np.float32)      # light in the dust hides nobody
    T = np.concatenate([see, k.solid_tris()])
    bvh = BVH(T); eye = []
    for sp in k.spaces.values():
        for L, cells in sp.cells.items():
            if (L, sp.key) in k.voids:
                continue
            for i, j in cells:
                p = np.array([k.gx + (i + 0.5) * k.cell, k.levels[L] + 1.6, k.gz + (j + 0.5) * k.cell]); t, tri, _, _ = bvh.intersect(p[None].astype(np.float32), np.float32([[0, -1, 0]]), 3.0)
                if tri[0] >= 0 and 1.2 < t[0] < 1.75:
                    eye.append((sp.key, L, p))
    P = np.array([e[2] for e in eye], np.float32); n = len(P); I, J = np.triu_indices(n, 1); D = P[J] - P[I]; d = np.linalg.norm(D, axis=1); report = ["%d standing places, one per 2.5 m cell; pairs of eyes that see each other" % n]
    free = ~bvh.occluded(P[I], D / d[:, None], d - 0.05); I, J, D, d = I[free], J[free], D[free], d[free]
    for name, at in (("no moon", None), ("moon west", mod.MOON["west"]), ("moon up", mod.MOON["top"]), ("moon east", mod.MOON["east"])):
        ok = np.ones(len(d), bool) if at is None else ~BVH(moon_tris(mod, *at)).occluded(P[I], D / d[:, None], d - 0.05)
        far = ok & (d > 25); flat = far & (np.abs(D[:, 1]) < 1); k_ = int(np.argmax(np.where(ok, d, 0))); a, b = eye[I[k_]], eye[J[k_]]
        report.append("%-10s %6d pairs, mean %4.1f m, over 25 m: %4d (%.2f%%), %d of them on one floor; longest %.1f m: %s %s -> %s %s" % (name, ok.sum(), d[ok].mean(), far.sum(), 100 * far.sum() / ok.sum(), flat.sum(), d[k_], a[0], np.round(a[2], 1).tolist(), b[0], np.round(b[2], 1).tolist()))
    far = d > 25; np.savez("/tmp/gr_far.npz", A=P[I[far]], B=P[J[far]])
    who = {}
    for i, j, v in zip(I, J, d):
        if v > 25:
            q = tuple(sorted(("%s/%d" % (eye[i][0], eye[i][1]), "%s/%d" % (eye[j][0], eye[j][1])))); who[q] = max(who.get(q, (0, 0))[0] + 1, 1), max(who.get(q, (0, 0))[1], float(v))
    report += ["   %-12s %-12s %3d pairs, up to %.1f m" % (*q, *v) for q, v in sorted(who.items(), key=lambda w: -w[1][0])[:16]]
    # how exposed is each room: from how many other places is a standing player seen
    seen = {}
    for i, j in zip(I, J):
        for q in (i, j):
            seen.setdefault((eye[q][0], eye[q][1]), []).append(q)
    cnt = {}
    for e in eye:
        cnt[(e[0], e[1])] = cnt.get((e[0], e[1]), 0) + 1
    report.append("seen from (mean places per standing place): " + ", ".join("%s/%d %.0f" % (*q, len(v) / cnt[q]) for q, v in sorted(seen.items(), key=lambda w: -len(w[1]) / cnt[w[0]])))
    # the moon's way: nothing solid or drawn may stand in it
    worst, hit = 99.0, []
    from mapforge.raycast import BVH as B
    for leg, t, x, y in way(mod):
        m = mod.MOON; lo, hi = np.array([x - m["half"] - 0.08, y - m["below"] - 0.08, -m["thick"] - 0.08]), np.array([x + m["half"] + 0.08, y + m["above"] + 0.08, m["thick"] + 0.08]); a, b = T.min(1), T.max(1); near = T[((a < hi) & (b > lo)).all(1)]
        if len(near):
            c = near.mean(1); hit.append("%s t=%.2f moon at (%.1f, %.1f): %d triangles, e.g. near %s" % (leg, t, x, y, len(near), np.round(c[0], 1).tolist()))
    report += ["moon's way: %s" % ("free on both legs" if not hit else "NOT FREE at %d of %d places" % (len(hit), len(way(mod))))] + ["   " + h for h in hit[:8]]
    step = [(math.hypot(b[2] - a[2], b[3] - a[3])) / (mod.MOON["ride"] / 60.0) for a, b in zip(way(mod), way(mod)[1:]) if a[0] == b[0]]; report.append("moon's speed: at most %.1f m/s over %.0f s" % (max(step), mod.MOON["ride"]))
    text = "\n".join(report); print(text); open(k.evidence + "/sight.txt", "w").write(text + "\n"); return report

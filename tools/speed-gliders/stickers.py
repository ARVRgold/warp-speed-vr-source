"""Flat places for the band's stickers on the wings of the four gliders (table in Speed/SpeedGliderStickers.cs), as tools/speed-models/glider_stickers.py
does it, for steeper wings and for parts with a frame of their own (umbrellas: places are in the umbrella's frame, which is where the stickers hang).
    /home/you/miniconda3/envs/pit/bin/python stickers.py [id ...]"""
import json, sys
import numpy as np
from gliderkit import read_bytes
STAGE = '/home/you/ashfall/campaign/speed/v040/gliders/kits'; NEW = ['flight_case', 'silver_service', 'umbrella_riot', 'loud_web']


def heights(p, t, xs, zs, top):
    H = np.full((len(xs), len(zs)), -np.inf if top else np.inf)
    for a, b, c in p[t]:
        i0, i1 = np.searchsorted(xs, min(a[0], b[0], c[0])), np.searchsorted(xs, max(a[0], b[0], c[0]), 'right'); j0, j1 = np.searchsorted(zs, min(a[2], b[2], c[2])), np.searchsorted(zs, max(a[2], b[2], c[2]), 'right')
        if i0 >= i1 or j0 >= j1: continue
        X, Z = np.meshgrid(xs[i0:i1], zs[j0:j1], indexing='ij'); den = (b[2] - c[2]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[2] - c[2])
        if abs(den) < 1e-12: continue
        u = ((b[2] - c[2]) * (X - c[0]) + (c[0] - b[0]) * (Z - c[2])) / den; v = ((c[2] - a[2]) * (X - c[0]) + (a[0] - c[0]) * (Z - c[2])) / den; w = 1 - u - v
        y = np.where((u >= -1e-6) & (v >= -1e-6) & (w >= -1e-6), u * a[1] + v * b[1] + w * c[1], np.nan); q = H[i0:i1, j0:j1]; H[i0:i1, j0:j1] = np.fmax(q, y) if top else np.fmin(q, y)
    H[~np.isfinite(H)] = np.nan; return H


def fit(H, xs, zs, st, i, j, r, top, tol):
    n = int(r / st)
    if i < n or j < n or i >= len(xs) - n or j >= len(zs) - n: return None
    q = H[i - n:i + n + 1, j - n:j + n + 1]; g = np.mgrid[-n:n + 1, -n:n + 1] * st; m = (g ** 2).sum(0) <= r * r; y = q[m]
    if np.isnan(y).mean() > .02: return None
    ok = ~np.isnan(y); A = np.c_[g[0][m][ok], g[1][m][ok], np.ones(ok.sum())]; k, *_ = np.linalg.lstsq(A, y[ok], rcond=None); off = y[ok] - A @ k
    if np.quantile(np.abs(off), .95) > tol: return None
    nrm = np.array([-k[0], 1, -k[1]]); nrm /= np.linalg.norm(nrm); lift = off.max() if top else -off.min()
    return None if nrm[1] < .55 or lift > .035 else (r, xs[i], k[2] + (lift if top else -lift), zs[j], *(nrm if top else -nrm))


if __name__ == '__main__':
    for kind in sys.argv[1:] or NEW:
        parts = read_bytes('%s/%s/%s.bytes' % (STAGE, kind, kind)); get = lambda n: (np.asarray(parts[n][0], float)[:, :3], np.asarray(parts[n][-1]).reshape(-1, 3))   # noqa: E731
        p, t = get('RWing'); lo, hi = p.min(0), p.max(0); st = .015; xs, zs = np.arange(lo[0], hi[0], st), np.arange(lo[2], hi[2], st); out = []
        print('// %s: wing x %.2f..%.2f y %.2f..%.2f z %.2f..%.2f' % (kind, lo[0], hi[0], lo[1], hi[1], lo[2], hi[2]))
        for top in (False, True):
            H = heights(p, t, xs, zs, top); cand = []
            for r in (.13, .115, .10, .085, .07):
                for i in range(0, len(xs), 2):
                    for j in range(0, len(zs), 2):
                        c = fit(H, xs, zs, st, i, j, r, top, .012)
                        if c: cand.append(c)
            pick = []
            for c in sorted(cand, key=lambda c: (-c[0], -c[3] if not top else c[3])):
                if all(np.hypot(c[1] - d[1], c[3] - d[3]) > (c[0] + d[0]) * 1.02 for d in pick): pick.append(c)
                if len(pick) == 3: break
            out += pick; print('   ', 'top' if top else 'under', len(pick), len(cand))
        print('            { "%s", new[] { %s } },' % (kind, ', '.join('S(%.3gf, %.3ff, %.3ff, %.3ff, %.2ff, %.2ff, %.2ff)' % c for c in out)))

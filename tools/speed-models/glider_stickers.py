"""Where the band's stickers sit on the baked gliders (Speed/SpeedGliderStickers.cs holds the table this prints).
For each right wing: three flat places on the underside (the pilot looks at those) and three on top (friends behind you see those).
    /home/you/miniconda3/envs/warp_art/bin/python glider_stickers.py"""
import struct, sys, os
import numpy as np
ROOT = os.path.abspath(os.path.dirname(os.path.abspath(__file__)) + '/../../Assets/Ashfall/Integration/Playable/Speed/Resources/SpeedGliders')
KINDS = ['switchblade', 'sledgehammer', 'baton', 'amp_stack', 'mic_stand']

def load(path):
    d = open(path, 'rb').read(); o = 0; out = {}
    magic, ver, n = struct.unpack_from('<3i', d, o); o = 12
    for _ in range(n):
        l, = struct.unpack_from('<i', d, o); o += 4; name = d[o:o + l].decode(); o += l + 4
        v, i = struct.unpack_from('<2i', d, o); o += 8
        p = np.frombuffer(d, '<f4', v * 13, o).reshape(v, 13)[:, :3].astype(float); o += v * 52
        t = np.frombuffer(d, '<i4', i, o).reshape(-1, 3); o += i * 4; out[name] = (p, t)
    return out

def heights(p, t, xs, zs, top):
    """First surface met by a vertical ray, from above (top) or below."""
    H = np.full((len(xs), len(zs)), -np.inf if top else np.inf)
    for a, b, c in p[t]:
        x0, x1 = min(a[0], b[0], c[0]), max(a[0], b[0], c[0]); z0, z1 = min(a[2], b[2], c[2]), max(a[2], b[2], c[2])
        i0, i1 = np.searchsorted(xs, x0), np.searchsorted(xs, x1, 'right'); j0, j1 = np.searchsorted(zs, z0), np.searchsorted(zs, z1, 'right')
        if i0 >= i1 or j0 >= j1: continue
        X, Z = np.meshgrid(xs[i0:i1], zs[j0:j1], indexing='ij'); den = (b[2] - c[2]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[2] - c[2])
        if abs(den) < 1e-12: continue
        u = ((b[2] - c[2]) * (X - c[0]) + (c[0] - b[0]) * (Z - c[2])) / den; v = ((c[2] - a[2]) * (X - c[0]) + (a[0] - c[0]) * (Z - c[2])) / den; w = 1 - u - v
        y = np.where((u >= -1e-6) & (v >= -1e-6) & (w >= -1e-6), u * a[1] + v * b[1] + w * c[1], np.nan); q = H[i0:i1, j0:j1]
        H[i0:i1, j0:j1] = np.fmax(q, y) if top else np.fmin(q, y)
    H[~np.isfinite(H)] = np.nan; return H

for kind in KINDS:
    p, t = load(ROOT + '/' + kind + '.bytes')['RWing']; lo, hi = p.min(0), p.max(0); st = .015; xs, zs = np.arange(lo[0], hi[0], st), np.arange(lo[2], hi[2], st)
    print('// %s: wing x %.2f..%.2f y %.2f..%.2f z %.2f..%.2f' % (kind, lo[0], hi[0], lo[1], hi[1], lo[2], hi[2]))
    for top in (False, True):
        H = heights(p, t, xs, zs, top); cand = []
        for r in (.13, .115, .10, .085, .07, .055):
            n = int(r / st)
            for i in range(n, len(xs) - n, 2):
                for j in range(n, len(zs) - n, 2):
                    q = H[i - n:i + n + 1, j - n:j + n + 1]; g = np.mgrid[-n:n + 1, -n:n + 1] * st; m = (g ** 2).sum(0) <= r * r; y = q[m]
                    if np.isnan(y).mean() > .02: continue
                    ok = ~np.isnan(y); A = np.c_[g[0][m][ok], g[1][m][ok], np.ones(ok.sum())]; k, *_ = np.linalg.lstsq(A, y[ok], rcond=None); e = np.abs(A @ k - y[ok])
                    if np.quantile(e, .95) > .012: continue
                    off = (y[ok] - A @ k); lift = off.max() if top else -off.min(); nrm = np.array([-k[0], 1, -k[1]]); nrm /= np.linalg.norm(nrm)
                    if nrm[1] < .75: continue
                    cand.append((r, xs[i], k[2] + (lift if top else -lift), zs[j], *(nrm if top else -nrm)))
        pick = []
        for c in sorted(cand, key=lambda c: (-c[0], -c[3] if not top else c[3])):
            if all(np.hypot(c[1] - d[1], c[3] - d[3]) > (c[0] + d[0]) * 1.02 for d in pick): pick.append(c)
            if len(pick) == 3: break
        print('  %s' % ('top ' if top else 'under'), ' '.join('r=%.3f (%.3ff, %.3ff, %.3ff) n(%.2f %.2f %.2f)' % c for c in pick), len(cand))

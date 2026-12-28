"""foekit_pack: packs the charts of xatlas tighter than xatlas does. Charts are placed one by one, largest first, in 8 turns, at the lowest free
place, found with a correlation of bitmaps (FFT) on a coarse grid."""
import numpy as np
from scipy.fft import irfft2, rfft2
from scipy.ndimage import binary_dilation, maximum_filter


def charts(F, n):
    """Connected pieces of an index list: piece number per vertex."""
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    e = np.concatenate([F[:, :2], F[:, 1:]]); return connected_components(coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), (n, n)), False)[1]


def _mask(p, F, cell, pad):
    """Bitmap of a chart (cells it touches, grown by pad cells)."""
    from foekit_paint import _raster
    w, h = np.ceil(p.max(0) / cell).astype(int) + 1; t = np.full((max(w, h) + 2,) * 2, -1, np.int32); b = np.zeros(t.shape + (3,), np.float32); _raster(p / cell, F, t.shape[1], t.shape[0], t, b); m = t[:h, :w] >= 0; m = np.pad(m, pad); return binary_dilation(m, np.ones((3, 3), bool), pad) if pad else m


def pack(uv, F, W, pad=3, G=256, turns=8, target=.97):
    """uv in texels at any scale -> (uv placed inside W x W, scale). F = triangles over uv."""
    lab = charts(F, len(uv)); k = lab.max() + 1; fl = lab[F[:, 0]]; a = np.abs(np.cross(uv[F[:, 1]] - uv[F[:, 0]], uv[F[:, 2]] - uv[F[:, 0]])) / 2 if False else np.abs((uv[F[:, 1], 0] - uv[F[:, 0], 0]) * (uv[F[:, 2], 1] - uv[F[:, 0], 1]) - (uv[F[:, 2], 0] - uv[F[:, 0], 0]) * (uv[F[:, 1], 1] - uv[F[:, 0], 1])) / 2; ar = np.bincount(fl, a, k)
    order = np.argsort(-np.array([np.ptp(uv[lab == i], axis=0).max() if (lab == i).any() else 0 for i in range(k)]) - ar ** .5 * .5); V = [np.flatnonzero(lab == i) for i in range(k)]; T = []
    for i in range(k): m = np.full(len(uv), -1); m[V[i]] = np.arange(len(V[i])); T.append(m[F[fl == i]])
    best = None; lo, hi = None, None; s = np.sqrt(.80 * W * W / ar.sum()); cell = W / G

    def go(s):
        occ = np.zeros((G, G), np.float32); out = np.zeros_like(uv); top = 0; dirty = True; O = None
        for i in order:
            q0 = uv[V[i]] * s; pick = None
            if dirty: O = rfft2(occ); dirty = False
            c0 = q0.mean(0); small = np.ptp(q0, axis=0).max() < 10 * cell
            for r in range(2 if small else turns):
                an = np.pi / 2 * r / (1 if small else 2); R = np.array([[np.cos(an), -np.sin(an)], [np.sin(an), np.cos(an)]]); q = (q0 - c0) @ R.T; mn = q.min(0); q = q - mn; m = _mask(q, T[i], cell, 0); h, w = m.shape
                if h > G or w > G: continue
                K = np.zeros((G, G), np.float32); K[:h, :w] = m; C = irfft2(O * np.conj(rfft2(K)), (G, G))[:G - h + 1, :G - w + 1]; free = C < .5
                if not free.any(): continue
                ys = np.flatnonzero(free.any(1))[:3]
                for y in ys[:1]:
                    x = int(np.argmax(free[y])); sc = max(y + h, top) * 3 + y + .25 * h
                    if pick is None or sc < pick[0]: pick = sc, x, y, q, m
            if pick is None: return None
            _, x, y, q, m = pick; h, w = m.shape; g = np.zeros((G, G), bool); g[y:y + h, x:x + w] = m; occ = np.maximum(occ, maximum_filter(g, 3).astype(np.float32)) if pad > cell * .75 else np.maximum(occ, g.astype(np.float32)); dirty = True; top = max(top, y + h); out[V[i]] = q + [x * cell, y * cell]
        return out
    for _ in range(8):
        r = go(s)
        if r is not None: best = r, s; lo = s
        else: hi = s
        if lo and hi and hi / lo < 1.02: break
        s = np.sqrt(lo * hi) if lo and hi else s * (1.05 if r is not None else .95)
    if best is None: raise ValueError('charts do not fit')
    return np.clip(best[0], 0, W), best[1]

"""OXBLOOD ACE gloves: the NB3 pilot wears fingerless leather gloves (cut halfway down the first finger bone, thumb
bare from its first joint). The shared glove meshes keep one UV layout for every kit, so the glove maps from
build_punk_characters.glove_maps are repainted: texels whose mesh point lies within a finger's bare length of its
tip become skin (flat normal, soft dielectric), with a darker leather hem at the cut.

Fingertips are found on the shared preview glove meshes (preview-menu-left/right.meshbin) as the five geodesic
extremes from the wrist; every vertex belongs to the finger whose tip is geodesically nearest.
"""
import os, struct
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra

APPEAR = '/home/you/ashfall/speed/Assets/StreamingAssets/PlayableR23/Appearance'
SKIN = np.array([.58, .40, .32])          # NB3 hands, de-lit a little (source median .38/.25/.20 under studio shade)
BARE = (.046, .060, .064, .060, .046)     # bare length from the tip, metres: thumb, index, middle, ring, pinky
HEM = .006                                 # leather hem width at the cut
SKIN_SMOOTH = .36


def load_mesh(path):
    b = open(path, 'rb').read(); o = 8
    nv, ni, _ = struct.unpack_from('<iii', b, o); o += 12
    v = np.frombuffer(b, np.float32, nv * 8, o).reshape(nv, 8); o += nv * 32
    t = np.frombuffer(b, np.int32, ni, o).reshape(-1, 3)
    return v[:, :3].astype(float), v[:, 6:8].astype(float), t


def finger_distance(p, t):
    """per vertex: (distance to its finger's tip, finger index 0 thumb .. 4 pinky)."""
    key = np.round(p / 2e-4).astype(np.int64)
    _, wid, inv = np.unique(key, axis=0, return_index=True, return_inverse=True); inv = inv.ravel()
    P = p[wid]
    e = inv[np.concatenate([t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]])]; e = e[e[:, 0] != e[:, 1]]
    L = np.linalg.norm(P[e[:, 0]] - P[e[:, 1]], axis=1)
    G = coo_matrix((np.r_[L, L], (np.r_[e[:, 0], e[:, 1]], np.r_[e[:, 1], e[:, 0]])), shape=(len(P),) * 2).tocsr()
    wrist = np.nonzero(P[:, 2] < P[:, 2].min() + .012)[0]
    Dw = dijkstra(G, indices=wrist, min_only=True)
    nb = [[] for _ in P]
    for a, c in e: nb[a].append(c); nb[c].append(a)
    cand = [i for i in range(len(P)) if Dw[i] > .08 and all(Dw[i] >= Dw[j] for j in nb[i])]
    # merge duplicate maxima into five tips, order thumb (most lateral, shortest) .. pinky
    tips = []
    for i in sorted(cand, key=lambda i: -Dw[i]):
        if all(np.linalg.norm(P[i] - P[j]) > .015 for j in tips): tips.append(i)
    assert len(tips) == 5, f'expected 5 fingertips, found {len(tips)}'
    thumb = min(tips, key=lambda i: P[i, 2])
    rest = sorted([i for i in tips if i != thumb], key=lambda i: np.linalg.norm(P[i, :2] - P[thumb, :2]))
    tips = [thumb] + rest
    _, _, src = dijkstra(G, indices=tips, min_only=True, return_predecessors=True)
    finger = np.array([tips.index(s) for s in src])
    d = np.linalg.norm(P - P[np.array(tips)][finger], axis=1)
    return d[inv], finger[inv]


def raster(uv, t, val, size):
    """barycentric raster of a per-vertex scalar into the atlas; returns (value, covered)."""
    out = np.zeros((size, size)); cov = np.zeros((size, size), bool)
    X = uv[:, 0] * size; Y = (1 - uv[:, 1]) * size
    for tri in t:
        x, y = X[tri], Y[tri]
        x0, x1 = int(max(0, np.floor(x.min()))), int(min(size - 1, np.ceil(x.max())))
        y0, y1 = int(max(0, np.floor(y.min()))), int(min(size - 1, np.ceil(y.max())))
        if x1 < x0 or y1 < y0: continue
        gx, gy = np.meshgrid(np.arange(x0, x1 + 1) + .5, np.arange(y0, y1 + 1) + .5)
        den = (y[1] - y[2]) * (x[0] - x[2]) + (x[2] - x[1]) * (y[0] - y[2])
        if abs(den) < 1e-12: continue
        a = ((y[1] - y[2]) * (gx - x[2]) + (x[2] - x[1]) * (gy - y[2])) / den
        b = ((y[2] - y[0]) * (gx - x[2]) + (x[0] - x[2]) * (gy - y[2])) / den
        c = 1 - a - b
        m = (a >= -.02) & (b >= -.02) & (c >= -.02)
        v = a * val[tri[0]] + b * val[tri[1]] + c * val[tri[2]]
        sl = (slice(y0, y1 + 1), slice(x0, x1 + 1))
        out[sl] = np.where(m, v, out[sl]); cov[sl] |= m
    return out, cov


def bare_maps(size):
    """(skin weight, hem weight) in the glove atlas for both hands."""
    skin = np.zeros((size, size)); hem = np.zeros((size, size)); cov = np.zeros((size, size), bool)
    for side in ('left', 'right'):
        p, uv, t = load_mesh(os.path.join(APPEAR, f'preview-menu-{side}.meshbin'))
        d, f = finger_distance(p, t)
        margin = np.array(BARE)[f] - d                     # >0 bare
        v, c = raster(uv, t, margin, size)
        skin = np.where(c, np.clip(v / .002 + .5, 0, 1), skin)
        hem = np.where(c, np.clip(1 - np.abs(v + HEM / 2) / (HEM / 2), 0, 1), hem)
        cov |= c
    # carry the paint into the UV gutters so mips do not bleed leather into the fingers
    idx = ndi.distance_transform_edt(~cov, return_distances=False, return_indices=True)
    return skin[idx[0], idx[1]], hem[idx[0], idx[1]]


def paint(outdir, kit):
    def rd(ch):
        return np.asarray(Image.open(os.path.join(outdir, f'{kit}-glove-{ch}.png')).convert('RGBA')).astype(float) / 255
    base = rd('baseColor'); size = base.shape[0]
    skin, hem = bare_maps(size)
    lum = base[..., :3] @ np.array([.3, .59, .11])
    grain = np.clip(.97 + (lum - ndi.gaussian_filter(lum, 6)) * .3, .9, 1.04)[..., None]
    col = base[..., :3] * (1 - .45 * hem[..., None])
    col = col * (1 - skin[..., None]) + SKIN * grain * skin[..., None]
    base[..., :3] = col
    nrm = rd('normal'); flat = np.array([.5, .5, 1.])
    nrm[..., :3] = nrm[..., :3] * (1 - skin[..., None]) + flat * skin[..., None]
    met = rd('metallic')
    met[..., 0] *= 1 - skin; met[..., 3] = met[..., 3] * (1 - skin) + SKIN_SMOOTH * skin
    occ = rd('occlusion')
    occ[..., :3] = occ[..., :3] * (1 - skin[..., None]) + np.maximum(occ[..., :3], .9) * skin[..., None]
    for ch, a in (('baseColor', base), ('normal', nrm), ('metallic', met), ('occlusion', occ)):
        Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8), 'RGBA').save(
            os.path.join(outdir, f'{kit}-glove-{ch}.png'), optimize=True)
    return float(skin.mean())

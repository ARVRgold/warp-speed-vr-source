"""MIDNIGHT MONSTERS geometry: any installed skin read back as paintable texels (0.3.1).

The new skins keep the default skin's mesh: same slots, vertices, normals and anchors, so nothing about grips, reloads or sights can
change. Only its UV islands are repacked, so the faces a player sees get the texels. Every texel then knows its model position (mm),
normal, slot, island, occlusion, convexity, old metalness and the old skin's color, relief and gloss there (for the quiet parts).
Works from the installed `.skinbin` alone: the same code for all 32 guns. Cached in the lane's work folder (75 MB per gun).
"""
import json, os, time
import numpy as np
from PIL import Image
from scipy.ndimage import distance_transform_edt, gaussian_filter
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

from . import common as C
from fine import export, texel, view

LANE = '/home/you/ashfall/campaign/speed/v031/guns/'
WORK = LANE + 'work/'
SIZE = 2048
GUTTER = 3
VERSION = 6


def index_row(gun): return [r for r in json.load(open(C.DEST + 'index.json'))['profiles'] if r['id'] == gun][0]


def guns(): return [r['id'] for r in json.load(open(C.DEST + 'index.json'))['profiles']]


def load(gun, skin=None):
    """(index entry, [((art, part), dict P N T4 UV M T off)]) of a skin; off (m) puts a slot in model space."""
    row = index_row(gun); s = row['skins'][0] if skin is None else [x for x in row['skins'] if x['id'] == skin][0]
    meshes = C.read_skinbin(os.path.join(C.DEST, s.get('file') or row['file'])); offs = {(a['name'], p['index']): p['offset'] for a in row['arts'] for p in a['parts']}
    return s, [(k, dict(d, off=np.asarray(offs.get(k, (0, 0, 0)), float))) for k, d in sorted(meshes.items())]


def islands(d):
    """UV island label per triangle and per vertex of one slot mesh (charts never share vertices, so mesh connectivity is enough)."""
    n = len(d['P']); T = d['T']
    if not len(T): return np.zeros(0, int), np.full(n, -1)
    i = np.r_[T[:, 0], T[:, 1]]; j = np.r_[T[:, 1], T[:, 2]]
    lab = connected_components(coo_matrix((np.ones(len(i), np.int32), (i, j)), shape=(n, n)), directed=False)[1]
    return lab[T[:, 0]], lab


# ------------------------------------------------------------------------------------------------ packing
def _fit(w, h, size):
    """MaxRects, best short side, in numpy. w, h integer arrays (gutter included). Returns (x, y, turned) or None."""
    order = np.lexsort((-np.minimum(w, h), -np.maximum(w, h))); free = np.array([[0, 0, size, size]]); out = np.zeros((len(w), 3), int)
    for i in order:
        best = None
        for a, b, rot in ((w[i], h[i], 0), (h[i], w[i], 1)):
            dw, dh = free[:, 2] - a, free[:, 3] - b; ok = (dw >= 0) & (dh >= 0)
            if not ok.any(): continue
            s = np.where(ok, np.minimum(dw, dh) * 8192 + np.maximum(dw, dh), 1 << 40); k = int(np.argmin(s))
            if best is None or s[k] < best[0]: best = (s[k], free[k, 0], free[k, 1], a, b, rot)
        if best is None: return None
        _, x, y, a, b, rot = best; out[i] = x, y, rot
        fx, fy, fw, fh = free.T; hit = (x < fx + fw) & (x + a > fx) & (y < fy + fh) & (y + b > fy); H = free[hit]; new = [free[~hit]]
        if len(H):
            hx, hy, hw, hh = H.T
            for m, r in ((x > hx, (hx, hy, x - hx, hh)), (x + a < hx + hw, (np.full_like(hx, x + a), hy, hx + hw - x - a, hh)), (y > hy, (hx, hy, hw, y - hy)), (y + b < hy + hh, (hx, np.full_like(hy, y + b), hw, hy + hh - y - b))):
                new.append(np.stack(r, 1)[m])
        F = np.unique(np.vstack(new), axis=0); F = F[(F[:, 2] > 5) & (F[:, 3] > 5)]
        x0, y0, x1, y1 = F[:, 0], F[:, 1], F[:, 0] + F[:, 2], F[:, 1] + F[:, 3]
        inside = (x0[:, None] >= x0) & (y0[:, None] >= y0) & (x1[:, None] <= x1) & (y1[:, None] <= y1); np.fill_diagonal(inside, False); free = F[~inside.any(1)]
    return out


def visibility(rects, tris):
    """Mean sky visibility of each island against the whole assembled gun (0 hidden, 1 open), from random surface points."""
    side = 512; n = side * side; rng = np.random.default_rng(7); A = np.concatenate([t['area'] for t in tris]); isl = np.concatenate([t['isl'] for t in tris]); V = np.concatenate([t['V'] for t in tris]); Nn = np.concatenate([t['N'] for t in tris])
    ia = np.bincount(isl, A, len(rects)); p = A * (ia[isl] ** -.6); pick = rng.choice(len(A), n, p=p / p.sum()); r1 = np.sqrt(rng.random(n)); r2 = rng.random(n); w = np.stack([1 - r1, r1 * (1 - r2), r1 * r2], 1)[..., None]
    pos = (V[pick] * w).sum(1).astype(np.float32); nrm = (Nn[pick] * w).sum(1); nrm = (nrm / np.maximum(np.linalg.norm(nrm, axis=1, keepdims=True), 1e-9)).astype(np.float32)

    class All: P = V.reshape(-1, 3); T = np.arange(len(P)).reshape(-1, 3)
    ao = texel.ambient_occlusion([All], pos.reshape(side, side, 3), nrm.reshape(side, side, 3), np.zeros((side, side), int), [0], [0], directions=96, depth_size=2048).ravel()
    c = np.bincount(isl[pick], minlength=len(rects)); return np.where(c > 0, np.bincount(isl[pick], ao, len(rects)) / np.maximum(c, 1), .5)


def repack(slots, density=()):
    """New UVs for every slot: islands scaled by how much of them can be seen, packed to fill the atlas. density: extra
    [(function(mean P mm, mean N, slot key) -> factor)] rules from an art file. Returns (uv list, px per mm of the main faces)."""
    rects = []; tris = []; owner = []
    for si, (k, d) in enumerate(slots):
        if not len(d['T']): continue
        P = d['P'] + d['off']; T = d['T']; t, lab = islands(d); a, b, c = P[T[:, 0]], P[T[:, 1]], P[T[:, 2]]; cr = np.cross(b - a, c - a); A = np.linalg.norm(cr, axis=1) / 2; U = d['UV'] * SIZE
        e1, e2 = U[T[:, 1]] - U[T[:, 0]], U[T[:, 2]] - U[T[:, 0]]; ua = np.abs(e1[:, 0] * e2[:, 1] - e1[:, 1] * e2[:, 0]) / 2; base = len(rects); ids = np.unique(t); remap = np.full(lab.max() + 1, -1)
        for j in ids:
            m = t == j
            if A[m].sum() < 1e-10 or ua[m].sum() < 1e-4: continue                                  # datum anchors: never drawn
            v = np.unique(T[m]); lo, hi = U[v].min(0), U[v].max(0); remap[j] = len(rects)
            rects.append(dict(slot=si, verts=v, lo=lo, size=hi - lo, ppm=np.sqrt(ua[m].sum() / A[m].sum()), P=(P[v].mean(0)) * 1000, N=(cr[m].sum(0) / max(1e-12, 2 * A[m].sum())), area=A[m].sum()))
        g = remap[t] >= 0; tris.append(dict(area=A[g], isl=remap[t][g], V=np.stack([a, b, c], 1)[g], N=d['N'][T][g])); assert len(rects) > base
    vis = visibility(rects, tris); want = np.zeros(len(rects))
    for i, r in enumerate(rects):
        t = np.clip((vis[i] - .10) / .30, 0, 1); w = .22 + .78 * t * t * (3 - 2 * t)                 # hidden faces keep a fifth of the density
        if r['N'][1] < -.7: w *= .7                                                              # undersides
        if abs(r['N'][2]) > .8: w *= .8
        for f in density: w *= f(r['P'], r['N'], slots[r['slot']][0])
        want[i] = w * 1000 / r['ppm']                                                            # new px per old px, for one px/mm
    S = np.array([r['size'] for r in rects]); lo, hi = .4, 12.0; best = None
    for _ in range(11):
        mid = np.sqrt(lo * hi); k = np.minimum(want * mid, (SIZE - 2 * GUTTER - 1) / S.max(1))              # a very long face shrinks alone, not the whole gun
        wh = np.maximum(3, np.ceil(S * k[:, None])).astype(int) + 2 * GUTTER; pl = _fit(wh[:, 0], wh[:, 1], SIZE)
        if pl is None: hi = mid
        else: lo = mid; best = (mid, pl, k)
        if hi / lo < 1.008: break
    scale, pl, k = best; uvs = [np.zeros((len(d['P']), 2)) for _, d in slots]
    for i, r in enumerate(rects):
        d = slots[r['slot']][1]; q = (d['UV'][r['verts']] * SIZE - r['lo']) * k[i]
        if pl[i, 2]: q = q[:, ::-1]
        uvs[r['slot']][r['verts']] = (q + pl[i, :2] + GUTTER) / SIZE
    return uvs, scale


# ------------------------------------------------------------------------------------------------ texels
_VS = """#version 330
in vec2 uv; in vec3 p; in vec3 n; in vec2 old; in vec2 extra; out vec3 vp; out vec3 vn; out vec2 vo; flat out vec2 ve;
void main(){ vp = p; vn = n; vo = old; ve = extra; gl_Position = vec4(uv * 2.0 - 1.0, 0.0, 1.0); }"""
_FS = """#version 330
in vec3 vp; in vec3 vn; in vec2 vo; flat in vec2 ve; layout(location=0) out vec4 a; layout(location=1) out vec4 b; layout(location=2) out vec4 c;
void main(){ a = vec4(vp, 1.0); b = vec4(vn, ve.x); c = vec4(vo, ve.y, 1.0); }"""


def raster(slots, uvs):
    """Atlas images (rows v up): position mm, normal, old UV, slot, island."""
    c = view.ctx(); prog = view.program('monster-uv', _VS, _FS); tex = [c.texture((SIZE, SIZE), 4, dtype='f4') for _ in range(3)]; fbo = c.framebuffer(tex); fbo.use(); c.viewport = (0, 0, SIZE, SIZE); fbo.clear(); c.disable(c.DEPTH_TEST | c.CULL_FACE | c.BLEND)
    base = 0
    for si, (k, d) in enumerate(slots):
        if not len(d['T']): continue
        t, lab = islands(d); T = d['T']; P = (d['P'] + d['off']) * 1000; v = T.ravel(); e = np.stack([np.full(len(v), si), np.repeat(t + base, 3)], 1); base += int(lab.max()) + 1
        data = np.hstack([uvs[si][v], P[v], d['N'][v], d['UV'][v], e]).astype('f4'); vb = c.buffer(data.tobytes()); c.vertex_array(prog, [(vb, '2f 3f 3f 2f 2f', 'uv', 'p', 'n', 'old', 'extra')]).render(); vb.release()
    a, b, o = (np.frombuffer(t.read(), 'f4').reshape(SIZE, SIZE, 4).copy() for t in tex); fbo.release(); [t.release() for t in tex]
    return a, b, o


class Texels:
    """n valid texels: idx (flat atlas index), P mm, N, slot, isl, ao, cvx, metal, old (rgb linear), old_nrm (slopes), old_smooth."""


def _old_maps(entry):
    a = np.asarray(Image.open(C.DEST + entry['albedo']).convert('RGBA'))[::-1]; s = np.asarray(Image.open(C.DEST + entry['surface']).convert('RGBA'))[::-1]; return a, s


def _sample(img, uv):
    from scipy.ndimage import map_coordinates
    h, w = img.shape[:2]; return np.stack([map_coordinates(img[..., k].astype(np.float32), [uv[:, 1] * h - .5, uv[:, 0] * w - .5], order=1, mode='nearest') for k in range(img.shape[2])], -1)


def texels(gun, skin=None, density=(), tag='', log=print, fresh=False):
    """(Texels, slots with new UV and tangents, index entry of the base skin). Cached."""
    entry, slots = load(gun, skin); path = WORK + 'geo/%s%s-%s-v%d.npz' % (gun, tag, entry['id'], VERSION); os.makedirs(WORK + 'geo', exist_ok=True); t0 = time.time()
    if os.path.exists(path) and not fresh:
        z = np.load(path); uvs = [z['uv%d' % i] for i in range(len(slots))]
    else:
        uvs, scale = repack(slots, density); t1 = time.time(); a, b, o = raster(slots, uvs); ok = a[..., 3] > 0; slot = np.where(ok, b[..., 3], -1).round().astype(int); isl = np.where(ok, o[..., 2], -1).round().astype(np.int32)

        class Ch:
            def __init__(s, d): s.P = d['P'] + d['off']; s.T = d['T']; s.N = d['N']
        live = [Ch(d) for _, d in slots]; pos = a[..., :3] / 1000; nrm = b[..., :3] / np.maximum(np.linalg.norm(b[..., :3], axis=-1, keepdims=True), 1e-9); used = [i for i, c in enumerate(live) if len(c.T)]
        ao = np.ones((SIZE, SIZE), np.float32)
        for i in used:
            r = texel.ambient_occlusion(live, pos, nrm, slot, [i], [i], directions=128, depth_size=3072); ao[slot == i] = r[slot == i]
        t2 = time.time(); cvx = texel.convexity(live, pos, nrm, slot, {i: [i] for i in used}, radius=.0011, density=2.2e6, k=14); t3 = time.time()
        idx = np.flatnonzero(ok); oa, os_ = _old_maps(entry); ouv = o[..., :2].reshape(-1, 2)[idx]; ca = _sample(oa, ouv); cs = _sample(os_, ouv); lo, hi = a[ok][:, :3].min(0), a[ok][:, :3].max(0)
        z = dict(idx=idx.astype(np.int32), P=np.round((a.reshape(-1, 4)[idx, :3] - lo) / (hi - lo) * 65535).astype(np.uint16), lo=lo, hi=hi, N=np.round(nrm.reshape(-1, 3)[idx] * 32000).astype(np.int16), slot=slot.ravel()[idx].astype(np.uint8), isl=isl.ravel()[idx],
                 ao=np.round(ao.ravel()[idx] * 255).astype(np.uint8), cvx=np.round(np.clip(cvx.ravel()[idx], -1, 1) * 32000).astype(np.int16), old=np.round(ca).astype(np.uint8), olds=np.round(cs).astype(np.uint8), scale=scale)
        for i, u in enumerate(uvs): z['uv%d' % i] = u
        np.savez(path + '.tmp.npz', **z); os.replace(path + '.tmp.npz', path); log('%s: %d islands at %.2f px/mm, fill %.2f; pack %.1fs, occlusion %.1fs, convexity %.1fs' % (gun, len(np.unique(z['isl'])), scale, len(idx) / SIZE ** 2, t1 - t0, t2 - t1, t3 - t2))
    x = Texels(); x.gun = gun; x.idx = z['idx'].astype(np.int64); x.P = (z['P'].astype(np.float32) / 65535 * (z['hi'] - z['lo']) + z['lo']).astype(np.float32); n = z['N'].astype(np.float32); x.N = n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1)
    x.slot = z['slot']; x.isl = z['isl']; x.ao = z['ao'].astype(np.float32) / 255; x.cvx = z['cvx'].astype(np.float32) / 32000; x.scale = float(z['scale']); x.lo, x.hi = z['lo'], z['hi']
    from fine.noise import srgb
    lut = srgb(np.arange(256, dtype=np.float32) / 255); x.old = lut[z['old'][:, :3]]; x.old_smooth = z['olds'][:, 3].astype(np.float32) / 255; nt = z['olds'][:, :3].astype(np.float32) / 127.5 - 1; x.old_slope = np.clip(-nt[:, :2] / np.maximum(nt[:, 2:], .2), -2, 2)
    x.keys = [k for k, _ in slots]; out = []; metal = np.zeros(1 << 16, np.float32); base = 0
    for i, (k, d) in enumerate(slots):
        d = dict(d, UV=uvs[i])
        if len(d['T']):
            t, lab = islands(d); turned = _turned(d['UV'], slots[i][1]['UV'], d['T'], t); d['T4'] = export.tangents(d['P'], d['N'], d['UV'], d['T']); m = np.zeros(lab.max() + 1); np.maximum.at(m, lab, d['M']); metal[base:base + len(m)] = m; d['label'] = lab + base; tt = np.zeros(lab.max() + 1, bool); tt[t] = turned
            sel = x.slot == i; sw = tt[x.isl[sel] - base]; s = x.old_slope[sel]; s[sw] = s[sw][:, ::-1]; x.old_slope[sel] = s; base += int(lab.max()) + 1
        out.append((k, d))
    x.metal = metal[x.isl]; x.islands = base; log('%s texels %.1fs' % (gun, time.time() - t0))
    return x, out, entry


def _turned(new, old, T, t):
    """True per triangle where the island was laid down on its side (u and v swapped)."""
    a = lambda U: np.sign((U[T[:, 1], 0] - U[T[:, 0], 0]) * (U[T[:, 2], 1] - U[T[:, 0], 1]) - (U[T[:, 1], 1] - U[T[:, 0], 1]) * (U[T[:, 2], 0] - U[T[:, 0], 0]))  # noqa: E731
    return a(new) * a(old) < 0


def fill(img, ok, pixels=12):
    """Gutter bleed: nearest valid texel, so mip maps stay clean."""
    d, (iy, ix) = distance_transform_edt(~ok, return_indices=True); far = d > pixels; out = img[iy, ix]; out[far] = img[far]; return out

"""NB3 pilot: multi-view projection bake of the turnaround onto the N-space surfaces' atlas.

For every atlas texel: its N-space point and normal are projected into the front, back, side and mirrored side
(right flank) views; a sample counts when the point is visible there (depth test against an orthographic render of
the whole model) and the view's part label at that pixel is one the surface accepts (else the nearest accepted
pixel within a few px). Samples blend by facing**2. Colour from 01-turnaround, detail normals from 03 (high-passed,
re-expressed in the texel's tangent frame), metal/rough from 04.
"""
import numpy as np
from scipy import ndimage as ndi
import nb3_source as N
import nb3_gl as G
import punk_kitlib as K

VIEWS = ('front', 'back', 'side', 'rside')
THIRD = {'front': 0, 'back': 2, 'side': 1, 'rside': 1}
VIEW_WEIGHT = {'front': 1.0, 'back': 1.0, 'side': 1.0, 'rside': .55}
SNAP_PX = 14
DETAIL_SIGMA = 14.0
OCCLUDE_PX = 41        # conservative visibility: anything this close in the view and 4 cm nearer hides the texel
OCCLUDE_M = .04
FILL_SIGMA = 5.0
ERODE_PX = 4            # sample only well inside each label: silhouette pixels carry background/rim light
MIN_FACING = .2        # grazing samples stretch edge pixels into streaks; leave those to the fill


def cam_to_n(view, n):
    """decoded camera-space normals (x image-right, y up, z toward camera) -> N-space."""
    x, y, z = n[..., 0], n[..., 1], n[..., 2]
    if view == 'front': return np.stack([-x, y, z], -1)
    if view == 'back': return np.stack([x, y, -z], -1)
    if view == 'side': return np.stack([-z, y, -x], -1)
    if view == 'rside': return np.stack([z, y, -x], -1)
    raise ValueError(view)


class Sources:
    def __init__(self):
        self.ids = N.clean_ids()
        self.alb = N.load_rgb('01-turnaround.jpg')
        self.mat = N.load_rgb('04-material.jpg')[..., :2]
        n = np.asarray(N.decoded_normals(), np.float32)
        fg = (self.ids > 0).astype(np.float32)
        # mask-aware low-pass of the normals; detail = n - lowpass
        num = np.stack([ndi.gaussian_filter(n[..., k] * fg, DETAIL_SIGMA) for k in range(3)], -1)
        den = ndi.gaussian_filter(fg, DETAIL_SIGMA)[..., None]
        low = num / np.maximum(den, 1e-4)
        self.detail = ((n - low) * fg[..., None]).astype(np.float16)
        self.ncam = n.astype(np.float16)
        del n, num, den, low
        self.snap = {}

    def snap_index(self, third, labels):
        key = (third, tuple(sorted(labels)))
        if key not in self.snap:
            c0, c1 = N.THIRDS[third]
            ok = np.isin(self.ids[:, c0:c1], [N.L[l] for l in labels])
            e = ndi.binary_erosion(ok, iterations=ERODE_PX)
            ok = e if e.any() else ok
            d, (ri, ci) = ndi.distance_transform_edt(~ok, return_indices=True)
            self.snap[key] = (d.astype(np.float16), ri.astype(np.int16), (ci + c0).astype(np.int16))
        return self.snap[key]


def bilinear(img, col, row):
    h, w = img.shape[:2]
    c = np.clip(col - .5, 0, w - 1.001); r = np.clip(row - .5, 0, h - 1.001)
    c0 = np.floor(c).astype(np.int32); r0 = np.floor(r).astype(np.int32); fc = (c - c0)[..., None]; fr = (r - r0)[..., None]
    a = img[r0, c0].astype(np.float32); b = img[r0, c0 + 1].astype(np.float32)
    cc = img[r0 + 1, c0].astype(np.float32); d = img[r0 + 1, c0 + 1].astype(np.float32)
    return (a * (1 - fc) + b * fc) * (1 - fr) + (cc * (1 - fc) + d * fc) * fr


def depth_maps(surfs):
    import nb3_qa
    P, T, I = nb3_qa.all_mesh(surfs)
    out = {}
    for v in VIEWS:
        d, sid, c0 = G.render(v, P, T, I)
        dm = ndi.minimum_filter(np.where(np.isfinite(d), d, 1e3).astype(np.float32), OCCLUDE_PX)
        out[v] = (d, dm, c0)
    return out


def bake(surfs, tex, src=None, detail_gain=1.0):
    src = src or Sources()
    zb = depth_maps(surfs)
    base = np.zeros((tex, tex, 3), np.float32); base[:] = (.08, .07, .07)
    nrm = np.zeros((tex, tex, 3), np.float32); nrm[:] = (.5, .5, 1.)
    mr = np.zeros((tex, tex, 2), np.float32); mr[:] = (0, .7)
    cover = np.zeros((tex, tex), bool)
    stats = []
    for si, s in enumerate(surfs):
        x0, y0, w, h = s.rect; pad = K.PAD
        cols = np.arange(w) + .5 - pad; rows = np.arange(h) + .5 - pad
        U, V = np.meshgrid(np.clip(cols / (w - 2 * pad), 0, 1), np.clip(rows / (h - 2 * pad), 0, 1))
        P = s(U, V)
        dPu = np.gradient(P, axis=1); dPv = np.gradient(P, axis=0)
        Ng = s.sign * np.cross(dPv, dPu)
        nl = np.linalg.norm(Ng, axis=-1, keepdims=True)
        Ng = np.where(nl > 1e-12, Ng / np.maximum(nl, 1e-12), np.array([0, 1., 0]))
        labels = s.data['labels']; mlabels = s.data.get('mirror_labels', labels)
        acc_c = np.zeros(U.shape + (3,), np.float32); acc_d = np.zeros(U.shape + (3,), np.float32)
        acc_m = np.zeros(U.shape + (2,), np.float32); acc_w = np.zeros(U.shape, np.float32)
        for v in VIEWS:
            third = THIRD[v]; c0, c1 = N.THIRDS[third]
            col, row = N.proj('side' if v == 'rside' else v, P)
            dep = N.depth(v, P)
            d, dm, dc0 = zb[v]
            ci = np.clip(np.floor(col - dc0).astype(np.int32), 0, d.shape[1] - 1)
            ri = np.clip(np.floor(row).astype(np.int32), 0, d.shape[0] - 1)
            vis = (dep <= d[ri, ci] + .012) & (dep <= dm[ri, ci] + OCCLUDE_M)
            facing = np.clip((Ng * N.VIEW_DIR[v]).sum(-1), 0, 1)
            facing = np.where(facing < MIN_FACING, 0, facing)
            labs = mlabels if v == 'rside' else labels
            dist, sr, sc = src.snap_index(third, labs)
            li = np.clip(np.floor(col - c0).astype(np.int32), 0, c1 - c0 - 1)
            dd = dist[ri, li].astype(np.float32)
            scol = np.where(dd > 0, sc[ri, li] + .5, col); srow = np.where(dd > 0, sr[ri, li] + .5, row)
            ok = (dd <= SNAP_PX) & (col >= c0) & (col < c1)
            wv = VIEW_WEIGHT[v] * facing ** 2 * vis * ok * np.where(dd > 0, .6, 1.)
            if not (wv > 0).any(): continue
            colr = bilinear(src.alb, scol, srow)
            det = cam_to_n(v, bilinear(src.detail, scol, srow))
            mat = bilinear(src.mat, scol, srow)
            acc_c += colr * wv[..., None]; acc_d += det * wv[..., None]; acc_m += mat * wv[..., None]; acc_w += wv
        # fallback for texels no view sees (inner legs, under the arms, under the sash): fill from the nearest
        # baked texel of the same surface in atlas space (u wraps around the sweep), softened so it reads as
        # plain cloth instead of streaks, a little darker like the folds it stands for
        miss = acc_w < 1e-4
        if miss.any() and (~miss).any():
            wsum0 = np.maximum(acc_w, 1e-6)[..., None]
            c_ok = acc_c / wsum0; m_ok = acc_m / wsum0
            t3 = lambda a: np.concatenate([a, a, a], 1)
            mm = t3(miss)
            idx = ndi.distance_transform_edt(mm, return_distances=False, return_indices=True)
            fill_c = t3(c_ok)[idx[0], idx[1]]; fill_m = t3(m_ok)[idx[0], idx[1]]
            soft = lambda a: np.stack([ndi.gaussian_filter(a[..., k], FILL_SIGMA, mode='nearest') for k in range(a.shape[-1])], -1)
            fill_c = soft(fill_c)[:, w:2 * w]; fill_m = soft(fill_m)[:, w:2 * w]
            acc_c[miss] = fill_c[miss] * .72; acc_m[miss] = fill_m[miss]; acc_d[miss] = 0; acc_w[miss] = 1
            # unseen caps facing up or down (the pelvis top a wearer sees when looking straight down through the
            # torso cut, soles, tank ends): the atlas fill converges radially there, so use plain dark cloth
            flat = miss & (np.abs(Ng[..., 1]) > .75)
            if flat.any():
                acc_c[flat] = np.median(c_ok[~miss], axis=0) * .45
        wsum = np.maximum(acc_w, 1e-6)[..., None]
        colr = acc_c / wsum; det = acc_d / wsum * detail_gain; mat = acc_m / wsum
        # tangent frame (Unity: tangent along +u, bitangent along +v_tex = -rows)
        T = dPu - Ng * (dPu * Ng).sum(-1, keepdims=True)
        T /= np.maximum(np.linalg.norm(T, axis=-1, keepdims=True), 1e-12)
        B = np.cross(Ng, T)
        sgn = np.sign((B * -dPv).sum(-1, keepdims=True)); sgn[sgn == 0] = 1
        B = B * sgn
        n = Ng + det
        n /= np.maximum(np.linalg.norm(n, axis=-1, keepdims=True), 1e-6)
        nts = np.stack([(n * T).sum(-1), (n * B).sum(-1), (n * Ng).sum(-1)], -1)
        nts[..., 2] = np.maximum(nts[..., 2], .2)
        nts /= np.linalg.norm(nts, axis=-1, keepdims=True)
        sl = (slice(y0, y0 + h), slice(x0, x0 + w))
        base[sl] = np.clip(colr, 0, 1); nrm[sl] = nts * .5 + .5; mr[sl] = np.clip(mat, 0, 1); cover[sl] = True
        stats.append((s.part, s.tag, float(miss.mean())))
    # fill the unused atlas with the nearest baked texel (mip bleed)
    idx = ndi.distance_transform_edt(~cover, return_distances=False, return_indices=True)
    base = base[idx[0], idx[1]]; nrm = nrm[idx[0], idx[1]]; mr = mr[idx[0], idx[1]]
    return base, nrm, mr, stats

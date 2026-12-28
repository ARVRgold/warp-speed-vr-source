#!/usr/bin/env python3
"""Software preview renderer for PlayableR23 appearance kits (.meshbin + json + PBR pngs).

Poses every part with the same preview-podium transforms as R23PlayerAppearance.PresentPreview
(arms hang in a relaxed pose fitted like R26AvatarJointMath.FitSegment), then rasterises with a
numpy z-buffer: base colour * (ambient + lambert * occlusion) + emission. Used to check new kits.
"""
import json, os, struct, sys
import numpy as np
from PIL import Image

APPEARANCE = os.path.join(os.path.dirname(__file__), '..', '..', 'Assets', 'StreamingAssets', 'PlayableR23', 'Appearance')


def read_meshbin(path):
    b = open(path, 'rb').read(); o = 0
    magic, count = struct.unpack_from('<ii', b, o); o += 8
    compact = magic == 0x52323450
    assert compact or magic == 0x52323341, hex(magic)
    parts = []
    for _ in range(count):
        L, = struct.unpack_from('<i', b, o); o += 4
        name = b[o:o + L].decode(); o += L
        nv, nt, mi = struct.unpack_from('<iii', b, o); o += 12
        if compact:
            dt = np.dtype([('p', '<i2', 3), ('n', 'i1', 3), ('uv', '<u2', 2)])
            a = np.frombuffer(b, dt, nv, o); o += nv * dt.itemsize
            pos = a['p'] / 4096.; nrm = a['n'].astype(float); uv = a['uv'] / 65535.
            idx = np.frombuffer(b, '<u2', nt, o).astype(np.int64); o += nt * 2
        else:
            a = np.frombuffer(b, '<f4', nv * 8, o).reshape(nv, 8); o += nv * 32
            pos = a[:, :3].astype(float); nrm = a[:, 3:6].astype(float); uv = a[:, 6:8].astype(float)
            idx = np.frombuffer(b, '<i4', nt, o).astype(np.int64); o += nt * 4
        nrm = nrm / np.maximum(1e-9, np.linalg.norm(nrm, axis=1, keepdims=True))
        parts.append(dict(name=name, mi=mi, pos=pos, nrm=nrm, uv=uv, idx=idx.reshape(-1, 3)))
    assert o == len(b), 'trailing data'
    return parts


# ---- Unity rotation helpers (matrices whose columns are the local axes in world space)
def look_rotation(f, u):
    f = np.asarray(f, float); f = f / np.linalg.norm(f)
    x = np.cross(u, f); x /= np.linalg.norm(x)
    y = np.cross(f, x)
    return np.stack([x, y, f], 1)


def from_to(a, b):
    a = np.asarray(a, float) / np.linalg.norm(a); b = np.asarray(b, float) / np.linalg.norm(b)
    v = np.cross(a, b); c = float(np.dot(a, b))
    if c < -0.999999:
        axis = np.cross(a, [1, 0, 0])
        if np.linalg.norm(axis) < 1e-6: axis = np.cross(a, [0, 0, 1])
        axis /= np.linalg.norm(axis)
        return 2 * np.outer(axis, axis) - np.eye(3)
    vx = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]])
    return np.eye(3) + vx + vx @ vx / (1 + c)


def span(pos):
    lo, hi = pos[:, 1].min(), pos[:, 1].max()
    a = pos[pos[:, 1] <= lo + .003]; b = pos[pos[:, 1] >= hi - .003]
    f = (a.min(0) + a.max(0)) / 2; t = (b.min(0) + b.max(0)) / 2; f[1] = lo; t[1] = hi
    return f, t


def fit_segment(lf, lt, frm, to, diameter):
    delta = lt - lf; off = np.asarray(to, float) - frm; dist = max(.001, np.linalg.norm(off))
    width = min(diameter, dist * .5 / max(1e-4, np.hypot(delta[0], delta[2])))
    radial = (delta[0] ** 2 + delta[2] ** 2) * width * width
    scale = np.array([width, np.sqrt(max(1e-8, dist * dist - radial)) / max(1e-4, delta[1]), width])
    R = from_to(delta * scale, off)
    at = frm - R @ (lf * scale)
    return at, R, scale


def pose_kit(kit_id, root=APPEARANCE, arms='hang'):
    """Returns list of (world_pos, world_nrm, uv, tris, material_index, part_name)."""
    prof = json.load(open(os.path.join(root, kit_id + '.json')))
    parts = read_meshbin(os.path.join(root, kit_id + '.meshbin'))
    byname = {}
    for p in parts: byname.setdefault(p['name'], []).append(p)
    xf = {}
    I = np.eye(3)
    xf['Jacket'] = (np.array([0, 1.20, 0]), I, np.array([1, .55, 1]))
    xf['ChestPlate'] = (np.array([0, 1.24, .17]), I, np.ones(3))
    xf['Belt'] = (np.array([0, .91, 0]), I, np.ones(3))
    for side, pre in ((-1, 'L'), (1, 'R')):
        for lab, a, b, d in (('Thigh', (side * .105, .91, 0), (side * .12, .51, .02), .14),
                             ('Shin', (side * .12, .51, .02), (side * .13, .12, -.015), .115)):
            a = np.array(a); b = np.array(b); along = (b - a) / np.linalg.norm(b - a)
            across = np.array([1., 0, 0]) - along * along[0]; across /= np.linalg.norm(across)
            R = look_rotation(np.cross(across, along), along)
            xf[pre + lab] = ((a + b) / 2, R, np.array([d, np.linalg.norm(b - a), d]))
        xf[pre + 'Boot'] = (np.array([side * .13, .08, .03]), I, np.ones(3))
        sh = np.array([side * .205, 1.47, 0.]); el = np.array([side * .25, 1.17, -.03]); wr = np.array([side * .27, .93, .07])
        if arms == 'spread':
            el = np.array([side * .45, 1.30, 0.]); wr = np.array([side * .68, 1.20, .05])
        for lab, a, b, d in (('UpperArm', sh, el, .105), ('Forearm', el, wr, .085)):
            ps = np.concatenate([p['pos'] for p in byname[pre + lab]])
            lf, lt = span(ps)
            xf[pre + lab] = fit_segment(lf, lt, a, b, d)
    xf['AvatarHead'] = (np.array([0, 0, -.025]), I, np.ones(3))
    out = []
    for p in parts:
        at, R, s = xf.get(p['name'], (np.zeros(3), I, np.ones(3)))
        if p['name'] == 'ChestPlate' and prof.get('chestplateFollowsJacket'):
            at, R, s = np.array([0, 1.24, .17]), I, np.ones(3)
        wp = (R @ (p['pos'] * s).T).T + at
        wn = (R @ (p['nrm'] / s).T).T; wn /= np.maximum(1e-9, np.linalg.norm(wn, axis=1, keepdims=True))
        out.append((wp, wn, p['uv'], p['idx'], p['mi'], p['name']))
    return prof, out


def load_maps(prof, root=APPEARANCE):
    mats = []
    for m in prof['materials']:
        d = {}
        for key in ('baseColor', 'emission', 'occlusion', 'metallicMap'):
            f = m.get(key)
            if f: d[key] = np.asarray(Image.open(os.path.join(root, f)).convert('RGBA')).astype(np.float32) / 255.
        d['emissionColor'] = np.array(m.get('emissionColor', [0, 0, 0]), np.float32) * m.get('emissionEnergy', 1)
        mats.append(d)
    return mats


def sample(tex, uv):
    h, w = tex.shape[:2]
    x = np.clip((uv[:, 0] % 1.0) * w, 0, w - 1).astype(int)
    y = np.clip((1 - uv[:, 1] % 1.0) * h, 0, h - 1).astype(int)  # PNG top row is v=1
    return tex[y, x]


def render(prof, posed, yaw_deg=0, size=(420, 640), mats=None, center=(0, 1.0, 0), height=2.25, bg=(18, 18, 24)):
    W, H = size
    yaw = np.radians(yaw_deg)
    # camera on +z looking at -z (the avatar's +z side), rotated about y by yaw
    cy, sy = np.cos(yaw), np.sin(yaw)
    Ry = np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]])
    light = Ry @ np.array([-.4, .7, .6]); light /= np.linalg.norm(light)
    zb = np.full((H, W), np.inf, np.float32)
    img = np.zeros((H, W, 3), np.float32); img[:] = np.array(bg) / 255.
    pxs = H / height
    if mats is None: mats = load_maps(prof)
    for wp, wn, uv, tris, mi, name in posed:
        v = (Ry.T @ (wp - np.array(center)).T).T  # view space: x right, y up, z toward camera
        n = (Ry.T @ wn.T).T
        sx = W / 2 - v[:, 0] * pxs;  # Unity is left-handed: +x is screen-left when looking down -z
        syy = H / 2 - v[:, 1] * pxs; depth = -v[:, 2]
        m = mats[mi]
        for t in tris:
            a, b, c = t
            x0, x1 = int(max(0, np.floor(min(sx[a], sx[b], sx[c])))), int(min(W - 1, np.ceil(max(sx[a], sx[b], sx[c]))))
            y0, y1 = int(max(0, np.floor(min(syy[a], syy[b], syy[c])))), int(min(H - 1, np.ceil(max(syy[a], syy[b], syy[c]))))
            if x1 < x0 or y1 < y0: continue
            den = (syy[b] - syy[c]) * (sx[a] - sx[c]) + (sx[c] - sx[b]) * (syy[a] - syy[c])
            if abs(den) < 1e-9: continue
            X, Y = np.meshgrid(np.arange(x0, x1 + 1) + .5, np.arange(y0, y1 + 1) + .5)
            w0 = ((syy[b] - syy[c]) * (X - sx[c]) + (sx[c] - sx[b]) * (Y - syy[c])) / den
            w1 = ((syy[c] - syy[a]) * (X - sx[c]) + (sx[a] - sx[c]) * (Y - syy[c])) / den
            w2 = 1 - w0 - w1
            ins = (w0 >= -1e-4) & (w1 >= -1e-4) & (w2 >= -1e-4)
            if not ins.any(): continue
            d = w0 * depth[a] + w1 * depth[b] + w2 * depth[c]
            yy, xx = np.nonzero(ins); yy += y0; xx += x0; dd = d[ins]
            closer = dd < zb[yy, xx]
            if not closer.any(): continue
            yy, xx, dd = yy[closer], xx[closer], dd[closer]
            W0, W1, W2 = w0[ins][closer, None], w1[ins][closer, None], w2[ins][closer, None]
            tuv = W0 * uv[a] + W1 * uv[b] + W2 * uv[c]
            tn = W0 * n[a] + W1 * n[b] + W2 * n[c]; tn /= np.maximum(1e-9, np.linalg.norm(tn, axis=1, keepdims=True))
            tn[tn[:, 2] < 0] *= -1  # double-sided preview shading
            base = sample(m['baseColor'], tuv)[:, :3] ** 2.2 if 'baseColor' in m else np.full((len(tuv), 3), .5)
            occ = sample(m['occlusion'], tuv)[:, 1:2] if 'occlusion' in m else 1
            met = sample(m['metallicMap'], tuv) if 'metallicMap' in m else np.zeros((len(tuv), 4))
            ndl = np.clip(tn @ light, 0, 1)[:, None]
            spec = (np.clip(tn @ ((light + [0, 0, 1]) / np.linalg.norm(light + [0, 0, 1])), 0, 1) ** (4 + 60 * met[:, 3]))[:, None] * (.08 + .5 * met[:, 0:1])
            rim = (1 - np.abs(tn[:, 2:3])) ** 3 * .12
            col = base * (.28 * occ + .95 * ndl * occ) + spec + rim * base
            if 'emission' in m:
                col = col + (sample(m['emission'], tuv)[:, :3] ** 2.2) * m['emissionColor'] * .9
            zb[yy, xx] = dd
            img[yy, xx] = np.clip(col, 0, 8) ** (1 / 2.2)
    return Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8))


if __name__ == '__main__':
    kit = sys.argv[1]; out = sys.argv[2]; root = sys.argv[3] if len(sys.argv) > 3 else APPEARANCE
    prof, posed = pose_kit(kit, root)
    mats = load_maps(prof, root)
    ims = [render(prof, posed, y, mats=mats) for y in (0, 90, 180)]
    sheet = Image.new('RGB', (sum(i.width for i in ims), ims[0].height))
    x = 0
    for i in ims: sheet.paste(i, (x, 0)); x += i.width
    sheet.save(out)

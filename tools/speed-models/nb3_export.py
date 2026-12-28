"""NB3 pilot: N-space surfaces -> PlayableR23 part-local meshes (+ atlas UVs).

Part-local conventions (punk_kitlib docstring, R23PlayerAppearance.Present):
  Jacket     local y = -.5 at the hip, +.5 at the shoulder line; x, z metres about the body centre line
  ChestPlate follows the jacket (chestplateFollowsJacket): y = .55 * jacket_y - .04, z - .17
  Belt       origin at the hip height on the body centre line, metres
  limbs      normalised segment units: x = lateral / diameter, y = fraction from proximal joint - .5, z = back / diameter
  Boot       origin .045 m in front of the ankle (the shin's lower end)
  AvatarHead eye height 1.68, origin on the helmet centre
"""
import numpy as np
import nb3_source as N
import nb3_geometry as GEO
import punk_kitlib as K

PART_ORDER = K.PART_ORDER
DIAMETER = {'UpperArm': .105, 'Forearm': .085, 'Thigh': .14, 'Shin': .115}
ZT = 0.0                     # torso centre line in N-space (z = 0 by calibration)
HIP_Y, SH_Y = GEO.HIP_Y, GEO.SHOULDER_Y
Y_MID, Y_SPAN = (HIP_Y + SH_Y) / 2, SH_Y - HIP_Y
EYE_TO_SHOULDER = 1.68 - SH_Y
BODY_REAR = .095 + (GEO.HEAD_Z - ZT)


def limb_frame(part):
    sd = -1 if part[0] == 'L' else 1
    kind = part[1:]
    a, b = {'UpperArm': (GEO.SHOULDER, GEO.ELBOW), 'Forearm': (GEO.ELBOW, GEO.WRIST),
            'Thigh': (GEO.HIP, GEO.KNEE), 'Shin': (GEO.KNEE, GEO.ANKLE)}[kind]
    a, b = GEO.side(a, sd), GEO.side(b, sd)
    along, lat, back = GEO.limb_axis(a, b)
    return a, np.linalg.norm(b - a), along, lat, back, DIAMETER[kind]


def to_local(part, P):
    P = np.asarray(P, float)
    if part == 'Jacket':
        return np.stack([P[..., 0], (P[..., 1] - Y_MID) / Y_SPAN, P[..., 2] - ZT], -1)
    if part == 'ChestPlate':
        jl = (P[..., 1] - Y_MID) / Y_SPAN
        return np.stack([P[..., 0], .55 * jl - .04, P[..., 2] - ZT - .17], -1)
    if part == 'Belt':
        return np.stack([P[..., 0], P[..., 1] - HIP_Y, P[..., 2] - ZT], -1)
    if part == 'AvatarHead':
        return np.stack([P[..., 0], P[..., 1], P[..., 2] - GEO.HEAD_Z], -1)
    if part.endswith('Boot'):
        ax = GEO.side(GEO.ANKLE, -1 if part[0] == 'L' else 1)
        return P - np.array([ax[0], ax[1], ax[2] + .045])
    a, L, along, lat, back, d = limb_frame(part)
    q = P - a
    return np.stack([(q @ lat) / d, (q @ along) / L - .5, (q @ back) / d], -1)


def surface_sign(s):
    """+1 when the (u, v) grid's natural winding faces outward in N-space (punk_kitlib convention)."""
    U, V, P = K.grid(s)
    P = P.reshape(-1, 3)
    nv1, nu1 = U.shape
    idx = np.arange(nv1 * nu1).reshape(nv1, nu1)
    a = idx[:-1, :-1].ravel(); b = idx[1:, :-1].ravel(); c = idx[:-1, 1:].ravel(); d = idx[1:, 1:].ravel()
    tris = np.concatenate([np.stack([a, b, c], 1), np.stack([c, b, d], 1)])
    C = P.mean(0)
    vol = np.einsum('ij,ij->i', P[tris[:, 0]] - C, np.cross(P[tris[:, 1]] - C, P[tris[:, 2]] - C)).sum()
    s.sign = 1 if vol >= 0 else -1
    return s.sign


def surface_local_mesh(s, tex):
    """part-local positions, normals, atlas uv, triangles for one surface."""
    U, V, P = K.grid(s)
    nv1, nu1 = U.shape
    Lp = to_local(s.part, P).reshape(-1, 3)
    idx = np.arange(nv1 * nu1).reshape(nv1, nu1)
    a = idx[:-1, :-1].ravel(); b = idx[1:, :-1].ravel(); c = idx[:-1, 1:].ravel(); d = idx[1:, 1:].ravel()
    tris = np.concatenate([np.stack([a, b, c], 1), np.stack([c, b, d], 1)])
    if s.sign < 0: tris = tris[:, [0, 2, 1]]
    fn = np.cross(Lp[tris[:, 1]] - Lp[tris[:, 0]], Lp[tris[:, 2]] - Lp[tris[:, 0]])
    area = np.linalg.norm(fn, axis=1)
    keep = area > 1e-14; tris = tris[keep]; fn = fn[keep]
    key = np.round(Lp / 1e-5).astype(np.int64)
    _, inv = np.unique(key, axis=0, return_inverse=True); inv = inv.ravel()
    acc = np.zeros((inv.max() + 1, 3))
    for k in range(3): np.add.at(acc, inv[tris[:, k]], fn)
    Nn = acc[inv]; Nn /= np.maximum(1e-20, np.linalg.norm(Nn, axis=1, keepdims=True))
    bad = np.linalg.norm(Nn, axis=1) < .5
    if bad.any(): Nn[bad] = (0, 1, 0)
    x0, y0, w, h = s.rect; pad = K.PAD
    uv = np.stack([(x0 + pad + U.ravel() * (w - 2 * pad)) / tex, 1 - (y0 + pad + V.ravel() * (h - 2 * pad)) / tex], 1)
    # drop vertices no triangle uses (collapsed cap rows keep their copies; harmless but wasteful)
    used = np.zeros(len(Lp), bool); used[tris.ravel()] = True
    remap = np.cumsum(used) - 1
    return Lp[used], Nn[used], uv[used], remap[tris]


def assemble(surfs, tex):
    meshes = {}
    for s in surfs:
        meshes.setdefault(s.part, []).append(surface_local_mesh(s, tex))
    out = []
    for label in PART_ORDER:
        if label not in meshes: raise RuntimeError('missing part ' + label)
        Ps, Ns, UVs, Is = [], [], [], []; base = 0
        for L, Nn, uv, tris in meshes[label]:
            Ps.append(L); Ns.append(Nn); UVs.append(uv); Is.append(tris.ravel() + base); base += len(L)
        out.append((label, np.concatenate(Ps), np.concatenate(Ns), np.concatenate(UVs), np.concatenate(Is), 0))
    return out

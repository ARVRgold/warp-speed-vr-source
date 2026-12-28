"""Warp Speed 0.3.0 hands: one sculpted paw on the game's finger skeleton, for you, your friends and every bot.

The hands are what a player sees most in VR, so they belong to the character: chunky fingers with claws, paw pads on the palm, a rolled
cuff that hides the sleeve, the character's printed face on the back and its pattern down the fingers. Left is right, mirrored.

  python hands_v030.py mesh  --out DIR                left/right.meshbin, *-articulation.json, preview-menu-*.meshbin
  python hands_v030.py paint --out DIR [--only a,b]   <kit>-glove-{baseColor,normal,metallic,occlusion}.png
  python hands_v030.py look  --out DIR [--only a,b]   contact sheet of the staged files in the game's poses
  python hands_v030.py install --out DIR              copies the staged files over the game's (the old ones are in git)

Space: the glove's rest pose in the game's axes (metres): +z to the fingertips, +y out of the back of the hand, thumb at -x (right hand)."""
import argparse, json, os, shutil, struct, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
HW = os.path.join(ROOT, 'Assets/StreamingAssets/PlayableR23/HandsWeapons'); AP = os.path.join(ROOT, 'Assets/StreamingAssets/PlayableR23/Appearance')
sys.path.insert(0, os.path.join(HERE, '..', 'speed-outfits'))
PI, S = np.pi, 1024
V = lambda *a: np.array(a, float)
unit = lambda v: v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)
def smooth(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)

# ------------------------------------------------------------------ the skeleton the game animates
def quat(q): x, y, z, w = np.array(q, float) / np.linalg.norm(q); return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])
def trs(p, q, s): m = np.eye(4); m[:3, :3] = quat(q) * np.array(s); m[:3, 3] = p; return m
class Rig:
    def __init__(s, side, folder=None):
        s.side = side; s.d = json.load(open(os.path.join(folder or HW, side + '-articulation.json'))); s.bake = np.array(s.d['bake']).reshape(4, 4); s.bind = [np.array(j['inverseBind']).reshape(4, 4) for j in s.d['joints']]; s.rest = s.world(None)
        s.at = {n['name'][:-2]: (s.bake @ m)[:3, 3] for n, m in zip(s.d['nodes'], s.rest)}; s.joint = {s.d['nodes'][j['node']]['name'][:-2]: i for i, j in enumerate(s.d['joints'])}
    def world(s, pose, close=1.):
        out = []
        for n in s.d['nodes']:
            q = np.array(n['rotation'], float)
            if pose and n['animated']:
                a, b = np.array(n['opened'], float), np.array(n[pose], float); b = b if a @ b > 0 else -b; q = a + (b - a) * close
            m = trs(n['position'], q, n['scale']); out.append(m if n['parent'] < 0 else out[n['parent']] @ m)
        return out
    def skin(s, P, N, J, W, pose, close=1.):
        w = s.world(pose, close); M = np.array([w[j['node']] @ b for j, b in zip(s.d['joints'], s.bind)]); B = np.einsum('vk,vkab->vab', W, M[J]); q = (np.einsum('vab,vb->va', B, np.c_[P, np.ones(len(P))]) @ s.bake.T)[:, :3]; return q, unit(np.einsum('vab,vb->va', B[:, :3, :3], N) @ s.bake[:3, :3].T)
def read_mesh(path):
    b = open(path, 'rb').read(); nv, ni, _ = struct.unpack_from('<iii', b, 8); v = np.frombuffer(b, '<f4', nv * 8, 20).reshape(nv, 8).astype(float); return v[:, :3], v[:, 3:6], v[:, 6:], np.frombuffer(b, '<i4', ni, 20 + nv * 32).reshape(-1, 3).astype(int)
def write_mesh(path, P, N, UV, T):
    with open(path, 'wb') as f: f.write(struct.pack('<iiiii', 0x5232334d, 1, len(P), T.size, 0)); f.write(np.c_[P, N, UV].astype('<f4').tobytes()); f.write(T.astype('<i4').tobytes())

# ------------------------------------------------------------------ the sculpture: every part is one sheet (u, v) -> point
RIG = Rig('right'); A = RIG.at
CHARTS = dict(backR=(4, 4, 330, 396), backL=(342, 4, 330, 396), palm=(680, 4, 340, 396), claw=(4, 410, 270, 132), wrist=(282, 466, 154, 72), cuff=(446, 410, 574, 132),
              Thumb=(4, 552, 200, 468), Index=(208, 552, 200, 468), Middle=(412, 552, 200, 468), Ring=(616, 552, 200, 468), Little=(820, 552, 200, 468))
SIZE = dict(Thumb=1.12, Index=1., Middle=1.04, Ring=.98, Little=.86); FINGERS = list(SIZE)

class Path:
    """a soft line through the joints, measured in metres"""
    def __init__(s, pts):
        pts = np.array(pts); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))]; t = np.linspace(0, d[-1], 400); q = np.stack([np.interp(t, d, pts[:, i]) for i in range(3)], 1)
        for _ in range(26): q[1:-1] = (q[:-2] + 2 * q[1:-1] + q[2:]) / 4
        s.t, s.q, s.L, s.marks = t, q, d[-1], d
    def at(s, t): t = np.asarray(t, float); return np.stack([np.interp(t, s.t, s.q[:, i]) for i in range(3)], -1)
    def dir(s, t): return unit(s.at(np.clip(np.asarray(t) + .002, 0, s.L)) - s.at(np.clip(np.asarray(t) - .002, 0, s.L)))
class Finger:
    def __init__(s, name):
        s.name, k = name, SIZE[name]; J = [A[name + '_' + p] for p in (('Metacarpal', 'Proximal', 'Distal', 'Tip') if name == 'Thumb' else ('Metacarpal', 'Proximal', 'Intermediate', 'Distal', 'Tip'))]; s.J = J
        first = J[0] + (J[1] - J[0]) * (.12 if name == 'Thumb' else .66); s.path = Path([first] + J[1:]); m = s.path.marks; s.joints = m[1:-1]; s.cap = .0115 * k; s.L = s.path.L; s.total = s.L + s.cap - .002
        if name == 'Thumb': knots = [(0, .0200), (m[1] - .010, .0172), (m[1], .0168), ((m[1] + m[2]) / 2, .0142), (m[2], .0150), (m[3] - .008, .0146), (m[3], .0136)]
        else: knots = [(0, .0128 * k), (m[1] - .006, .0150 * k), (m[1] + .003, .0152 * k), ((m[1] + m[2]) / 2, .0131 * k), (m[2], .0142 * k), ((m[2] + m[3]) / 2, .0127 * k), (m[3], .0134 * k), (m[4] - .008, .0136 * k), (m[4], .0126 * k)]
        s.rt, s.rr = np.array(knots).T; s.up = V(-.78, .62, .0) if name == 'Thumb' else V(0, 1, 0)
        s.rings = np.array([0, *(np.concatenate([[j - .0065, j + .0065] for j in s.joints])), s.L - .008, s.L, s.L + s.cap * .52, s.L + s.cap * .86]); s.rings = np.sort(np.r_[s.rings, [(s.joints[0] + s.joints[1]) / 2] if name != 'Thumb' else [(s.joints[0] + s.joints[1]) / 2, s.joints[0] * .5]])
    def frame(s, t): d = s.path.dir(np.minimum(t, s.L)); n = unit(s.up - d * (d @ s.up)[..., None]); return d, n, np.cross(n, d)       # along, out of the back, toward +x
    def surf(s, u, t):
        """u 0..1 from the middle of the finger pad round over the nail and back"""
        d, n, x = s.frame(t); over = np.clip((t - s.L) / s.cap, 0, .999); r = np.interp(np.minimum(t, s.L), s.rt, s.rr) * np.sqrt(1 - over ** 2.2); a = (u - .25) * 2 * PI; c, q = np.cos(a), np.sin(a)
        sc = lambda v: np.sign(v) * np.abs(v) ** .92; return s.path.at(np.minimum(t, s.L)) + d * np.maximum(t - s.L, 0)[..., None] + x * (sc(c) * r * .97)[..., None] + n * (sc(q) * r * np.where(q > 0, 1.03, .90))[..., None]
    def claw(s, u, t):
        """t 0..1 root to point: it grows out over the fingertip and hooks toward the palm"""
        k = SIZE[s.name]; d, n, x = s.frame(np.array(s.L)); d, n = unit(d + n * .42), unit(n - d * .42); a = (u - .25) * 2 * PI; r = .0086 * k * (1 - t) ** .72 + .0004; root = s.path.at(np.array(s.L)) - d * .0030 + n * .0052 * k
        return root + d * (t * .0275 * k)[..., None] + n * (.0050 * np.sin(t * PI * .62) - .0128 * t ** 2.1)[..., None] * k + x * (np.cos(a) * r)[..., None] + n * (np.sin(a) * r * .80)[..., None]
    def weights(s, t):
        names = [s.name + '_' + p for p in (('Metacarpal', 'Proximal', 'Distal') if s.name == 'Thumb' else ('Metacarpal', 'Proximal', 'Intermediate', 'Distal'))]; cut = [smooth(j - .0085, j + .0085, t) for j in s.joints]; out = np.zeros((len(t), 26)); left = np.ones(len(t))
        if s.name == 'Thumb': left = 1 - (1 - smooth(-.004, .014, t)) * .5; out[:, RIG.joint['Wrist']] = 1 - left; left0 = left.copy()
        for i, nm in enumerate(names): hi = cut[i] if i < len(cut) else 0.; w = left * (1 - hi); out[:, RIG.joint[nm]] += w; left = left - w
        return out
F = {n: Finger(n) for n in FINGERS}

BZ = np.array([0, .16, .36, .60, .80, .92, 1.0])
def body(a, t):
    """a 0..pi over the back from +x to -x, pi..2pi under the palm; t 0 wrist .. 1 knuckles .. 1.12 closed between the fingers"""
    q = np.minimum(t, 1); shut = np.clip((t - 1) / .12, 0, 1); I = lambda v: np.interp(q, BZ, v)
    hw, cx, top, bot = I([.0325, .0370, .0410, .0445, .0470, .0468, .0440]), I([-.001, -.001, .0005, .004, .007, .0085, .0088]), I([.0425, .0465, .0500, .0522, .0515, .0485, .0440]), I([.0055, .0000, -.0025, -.0010, .0055, .0125, .0185])
    mid = I([.0230, .0225, .0225, .0245, .0280, .0305, .0325]); c, s = np.cos(a), np.sin(a); e = 2 / 2.45; X = np.sign(c) * np.abs(c) ** e; Y = np.abs(s) ** e; h = np.where(s > 0, top - mid, mid - bot) * np.sqrt(np.maximum(1 - shut ** 2, 0)); hump = np.where(s < 0, .0045 * np.exp(-((c + .55) / .38) ** 2) * smooth(.05, .35, q) * (1 - smooth(.6, .95, q)), 0.)
    x = cx + X * hw * (1 - .10 * shut); y = mid + np.sign(s) * Y * (h + hump); front = np.interp(x, [-.045, -.0235, .001, .0224, .0408, .056], [.0470, .0510, .0510, .0445, .0360, .0290]); lip = np.where(shut > 0, .0010, .0010 - .0050 * np.sign(s) * Y)
    z = -.050 + q * (front + lip * smooth(.55, 1, q) + .050) + shut * .0040; return np.stack(np.broadcast_arrays(x, y, z), -1)
def body_weights(P, t):
    """the front edge goes along with the fingers, so a fist stays closed over it"""
    out = np.zeros((len(P), 26)); bend = .55 * smooth(.96, 1.12, t); near = np.stack([np.exp(-((P[:, 0] - A[n + '_Proximal'][0]) / .013) ** 2) for n in FINGERS[1:]], 1) + 1e-9; near /= near.sum(1, keepdims=True); hand = smooth(-.040, .010, P[:, 2]); out[:, RIG.joint['Wrist']] = 1 - hand
    for i, n in enumerate(FINGERS[1:]): out[:, RIG.joint[n + '_Metacarpal']] = near[:, i] * hand * (1 - bend); out[:, RIG.joint[n + '_Proximal']] = near[:, i] * hand * bend
    return out
# the rolled cuff: how far along the arm and how far out, from inside the sleeve to inside the hand
CUFF = np.array([[-.0590, -.0050], [-.0640, .0010], [-.0630, .0072], [-.0560, .0104], [-.0450, .0100], [-.0375, .0070], [-.0350, .0010], [-.0390, -.0040]]); CUFF_S = np.r_[0, np.cumsum(np.linalg.norm(np.diff(CUFF, axis=0), axis=1))]
def cuff(u, v): a = u * 2 * PI; s = v * CUFF_S[-1]; z, o = np.interp(s, CUFF_S, CUFF[:, 0]), np.interp(s, CUFF_S, CUFF[:, 1]); o = o + .0012 * np.sin(a * 9) * np.clip(o / .01, 0, 1); return np.stack([-.001 + np.cos(a) * (.0352 + o), .0228 + np.sin(a) * (.0268 + o), z], -1)

def build():
    """right hand: P, N, UV, T, joint index and weight of every vertex; UV of the left hand too"""
    out = []; add = lambda P, uv, w, chart, flip=False: out.append((P, uv, w, chart, flip))
    for back in (True, False):
        a = np.linspace(0, PI, 11) if back else np.linspace(PI, 2 * PI, 11); t = np.array([0, .16, .36, .58, .78, .92, 1.0, 1.07, 1.12]); aa, tt = np.meshgrid(a, t); P = body(aa, tt); add(P, back_uv(P, back), body_weights(P.reshape(-1, 3), tt.ravel()), 'back' if back else 'palm')
    for f in F.values():
        u, t = np.meshgrid(np.linspace(0, 1, 10), f.rings); add(f.surf(u, t), np.stack([u, t / f.total], -1), f.weights(t.ravel()), f.name)
        u, t = np.meshgrid(np.linspace(0, 1, 7), [0, .34, .70, 1.]); w = np.zeros((u.size, 26)); w[:, RIG.joint[f.name + '_Distal']] = 1; add(f.claw(u, t), np.stack([u, t], -1), w, 'claw')
    u, v = np.meshgrid(np.linspace(0, 1, 18), CUFF_S / CUFF_S[-1]); w = np.zeros((u.size, 26)); w[:, RIG.joint['Wrist']] = 1; add(cuff(u, v), np.stack([u, v], -1), w, 'cuff')
    PP, NN, UR, UL, TT, WW, n0 = [], [], [], [], [], [], 0
    for P, uv, w, chart, _ in out:
        h, k = P.shape[:2]; i = np.arange(h * k).reshape(h, k); q = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4); T = np.concatenate([q[:, [0, 1, 2]], q[:, [0, 2, 3]]]); P = P.reshape(-1, 3); uv = uv.reshape(-1, 2); mid = P.mean(0)
        n = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]); keep = np.linalg.norm(n, axis=1) > 1e-10; T, n = T[keep], n[keep]; c = P[T].mean(1)
        if chart == 'cuff': core = np.stack([0 * c[:, 0] - .001, 0 * c[:, 0] + .0228, 0 * c[:, 0] - .049], 1); r = c - core; r[:, 2] *= .6; ring = unit(r * [1, 1, 0]) * .036; out_ = np.sum(n * (c - core - ring), 1).sum()
        elif chart in F or chart == 'claw': line = P.reshape(h, k, 3)[:, :-1].mean(1); g = line[np.argmin(np.linalg.norm(c[:, None] - line[None], axis=2), 1)]; out_ = np.sum(n * (c - g), 1).sum()
        else: out_ = np.sum(n * (c - V(.004, .025, 0)), 1).sum()
        if out_ < 0: T = T[:, ::-1]
        PP.append(P); TT.append(T + n0); WW.append(w); n0 += len(P)
        for left, U in ((False, UR), (True, UL)): name = ('backL' if left else 'backR') if chart == 'back' else chart; q = uv.copy(); q[:, 0] = 1 - q[:, 0] if left and chart == 'back' else q[:, 0]; U.append(to_atlas(name, q))
    P, T, W = np.concatenate(PP), np.concatenate(TT), np.concatenate(WW); N = normals(P, T); J = np.argsort(-W, axis=1)[:, :4]; w = np.take_along_axis(W, J, 1); w /= w.sum(1, keepdims=True); return P, N, np.concatenate(UR), np.concatenate(UL), T, J, w
def normals(P, T):
    n = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]); _, same = np.unique(np.round(P * 2e5).astype(int), axis=0, return_inverse=True); same = same.ravel(); a = np.zeros((same.max() + 1, 3))
    for k in range(3): np.add.at(a, same[T[:, k]], n)
    return unit(a[same])
BX, BZ0, BZ1 = (-.050, .060), -.053, .075         # what the two flat charts of back and palm show, in metres
def back_uv(P, back): return np.stack([(P[..., 0] - BX[0]) / (BX[1] - BX[0]), (P[..., 2] - BZ0) / (BZ1 - BZ0)], -1)
def to_atlas(chart, uv, pad=3): x, y, w, h = CHARTS[chart]; return np.stack([(x + pad + uv[:, 0] * (w - 2 * pad)) / S, 1 - (y + h - pad - uv[:, 1] * (h - 2 * pad)) / S], 1)

def store(out):
    P, N, UR, UL, T, J, W = build(); os.makedirs(out, exist_ok=True); old = {}
    for side in ('right', 'left'):
        r = Rig(side); m = V(1, 1, 1) if side == 'right' else V(-1, 1, 1); p, n, uv, t = P * m, N * m, UR if side == 'right' else UL, T if side == 'right' else T[:, ::-1]
        fp, fn, fuv, ft = read_mesh(os.path.join(ORIGINAL, side + '.meshbin')); g = np.cross(fp[ft[:, 1]] - fp[ft[:, 0]], fp[ft[:, 2]] - fp[ft[:, 0]]); mine = np.cross(p[t[:, 1]] - p[t[:, 0]], p[t[:, 2]] - p[t[:, 0]])
        if np.sign(np.sum(g * fn[ft[:, 0]])) != np.sign(np.sum(mine * n[t[:, 0]])): t = t[:, ::-1]
        write_mesh(os.path.join(out, side + '.meshbin'), p, n, uv, t); back = np.linalg.inv(r.bake); q = (np.c_[p, np.ones(len(p))] @ back.T)[:, :3]; qn = unit(n @ np.linalg.inv(r.bake[:3, :3]).T)
        # float32 sums: the game checks every vertex's weights to 2e-6
        w = W.astype(np.float32); w[:, 0] = 1 - w[:, 1:].sum(1); d = dict(r.d); d['parts'] = [dict(vertexCount=len(p), positions=[float('%.7g' % x) for x in q.ravel()], normals=[float('%.6g' % x) for x in qn.ravel()], weights=[float('%.8g' % x) for x in w.ravel()], jointIndices=[int(x) for x in J.ravel()])]; d['sourceMeshSha256'] = 'hands_v030'
        json.dump(d, open(os.path.join(out, side + '-articulation.json'), 'w'), separators=(',', ':'))
        # the menu's still hands stand in a pose of their own: find each bone's place from the old pair, then put the new skin on it
        o = json.load(open(os.path.join(ORIGINAL, side + '-articulation.json')))['parts'][0]; ow, oj = np.array(o['weights']).reshape(-1, 4), np.array(o['jointIndices']).reshape(-1, 4); ov = read_mesh(os.path.join(ORIGINAL, 'preview-menu-' + side + '.meshbin'))[0]; M = {}
        for j in range(26):
            own = [(w_, i) for i in range(len(ov)) for w_, k in zip(ow[i], oj[i]) if k == j and w_ > .72]
            if len(own) >= 5: a, b = fp[[i for _, i in own]], ov[[i for _, i in own]]; ca, cb = a.mean(0), b.mean(0); U_, _, Vt = np.linalg.svd((a - ca).T @ (b - cb)); s_ = np.sign(np.linalg.det(Vt.T @ U_.T)); R = Vt.T @ np.diag([1, 1, s_]) @ U_.T; M[j] = (R, cb - R @ ca, np.abs((a - ca) @ R.T + cb - b).max())
        parent = {i: r.joint.get(r.d['nodes'][r.d['nodes'][j['node']]['parent']]['name'][:-2]) for i, j in enumerate(r.d['joints'])}
        def bone(j):
            while j not in M: j = parent[j] if parent.get(j) is not None else r.joint['Wrist'] if r.joint['Wrist'] in M else next(iter(M))
            return M[j]
        qp, qq = np.zeros_like(p), np.zeros_like(p)
        for k in range(4):
            R = np.array([bone(j)[0] for j in J[:, k]]); D = np.array([bone(j)[1] for j in J[:, k]]); qp += W[:, k:k + 1] * (np.einsum('vab,vb->va', R, p) + D); qq += W[:, k:k + 1] * np.einsum('vab,vb->va', R, n)
        write_mesh(os.path.join(out, 'preview-menu-' + side + '.meshbin'), qp, unit(qq), uv, t); print(side, len(p), 'vertices', len(t), 'triangles; menu bones', len(M), 'worst fit %.2f mm' % (1000 * max(m_[2] for m_ in M.values())))
ORIGINAL = '/home/you/ashfall/campaign/speed/v030/characters/hands/original'        # the two gloves of 0.1 to 0.2, kept to read their poses from

if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('what', choices=('mesh', 'paint', 'look', 'install')); ap.add_argument('--out', required=True); ap.add_argument('--only'); a = ap.parse_args(); only = a.only.split(',') if a.only else None
    if a.what == 'mesh': store(a.out)
    else:
        import hands_paint as HP
        if a.what == 'paint': HP.paint_all(a.out, only)
        elif a.what == 'look': HP.look(a.out, only)
        else: HP.install(a.out)

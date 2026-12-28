"""foekit_anim: bones, poses and clips.

A pose is a string:  "root y.05 q.8; head rx-20 ry10; arm* rz40"
    rx ry rz   degrees, about the model's axes: rx + = nose down, ry + = turn to its right (+x), rz + = its right side goes up
    x y z      meters      sx sy sz s   scale      q   squash: height q, width grows to keep the volume
    arm*       both sides: values are for armL (its left, x < 0), armR gets the mirror image
Values are changes from the bind pose plus the foe's stance."""
import re
import numpy as np
from foekit_sdf import rot

FPS = 20
TAU = 2 * np.pi
CH = {'rx': 0, 'ry': 1, 'rz': 2, 'x': 3, 'y': 4, 'z': 5, 'sx': 6, 'sy': 7, 'sz': 8}


# ------------------------------------------------------------------------------------------------ easings: 0..1 -> 0..1
def _back(t, s=1.9): t = t - 1; return t * t * ((s + 1) * t + s) + 1
def _elastic(t): return np.where(t <= 0, 0., np.where(t >= 1, 1., 2. ** (-9 * t) * np.sin((t * 9 - .75) * TAU / 3) + 1))


def _bounce(t):
    t = np.asarray(t, float); n, d = 7.5625, 2.75; return np.where(t < 1 / d, n * t * t, np.where(t < 2 / d, n * (t - 1.5 / d) ** 2 + .75, np.where(t < 2.5 / d, n * (t - 2.25 / d) ** 2 + .9375, n * (t - 2.625 / d) ** 2 + .984375)))


EASE = dict(lin=lambda t: t, ease=lambda t: t * t * (3 - 2 * t), out=lambda t: 1 - (1 - t) ** 3, **{'in': lambda t: t ** 3}, back=_back, snap=lambda t: 1 - (1 - t) ** 5, elastic=_elastic, bounce=_bounce, hold=lambda t: np.floor(t), anti=lambda t: 1 - _back(1 - t))


def key(t, *ks):
    """Number that follows keys (time, value[, ease into it]): key(u, (0, 0), (.3, 40, 'back'), (1, 0))."""
    if t <= ks[0][0]: return ks[0][1]
    for a, b in zip(ks[:-1], ks[1:]):
        if t <= b[0]: return a[1] + (b[1] - a[1]) * float(EASE[b[2] if len(b) > 2 else 'ease']((t - a[0]) / max(b[0] - a[0], 1e-9)))
    return ks[-1][1]


def wave(u, n=1, ph=0.): return float(np.sin(TAU * (u * n + ph)))                                                                   # n whole waves per clip loop cleanly
def bump(u, a, b): x = (u - a) / (b - a); return float(np.sin(np.pi * x)) if 0 < x < 1 else 0.                                      # one hill between a and b
def ramp(u, a, b): return float(EASE['ease'](np.clip((u - a) / (b - a), 0, 1)))


# ------------------------------------------------------------------------------------------------ bones
class Skeleton:
    def __init__(self): self.names, self.parent, self.head, self.R = [], [], [], []

    def add(self, name, parent, head, axis=None):
        from foekit_sdf import look
        assert name not in self.names, 'bone twice: ' + name; assert len(name) < 24
        self.names.append(name); self.parent.append(-1 if parent is None else self.names.index(parent)); self.head.append(np.asarray(head, float)); self.R.append(np.eye(3) if axis is None else look(axis)); return name

    def i(self, n): return self.names.index(n)

    def pos(self, n): return self.head[self.i(n)]

    @property
    def H(self): return np.array(self.head)

    def kids(self, i): return [j for j, p in enumerate(self.parent) if p == i]


def parse(text, sk):
    """Pose string -> {bone index: {channel: value}}."""
    out = {}
    if not text: return out
    for part in re.split(r'[;|\n]', text):
        w = part.split()
        if not w: continue
        b = w[0]; names = [(b, 1)] if b in sk.names else [(b[:-1] + 'L', 1), (b[:-1] + 'R', -1)] if b.endswith('*') and b[:-1] + 'L' in sk.names else None
        if names is None: raise KeyError('no bone "%s" (have %s)' % (b, ' '.join(sk.names)))
        for tok in w[1:]:
            m = re.fullmatch(r'(rx|ry|rz|sx|sy|sz|x|y|z|s|q)([-+]?[\d.]+)', tok)
            if not m: raise ValueError('pose token "%s" in "%s"' % (tok, part))
            c, v = m[1], float(m[2])
            for n, sg in names:
                d = out.setdefault(sk.i(n), {})
                if c == 's': d.update(sx=v, sy=v, sz=v)
                elif c == 'q': d.update(sx=v ** -.5, sy=v, sz=v ** -.5)
                else: d[c] = v * (sg if c in ('ry', 'rz', 'x') else 1)
    return out


class Frame:
    """One moment of the skeleton: what fn(p, t, u) of a clip changes. Angles add up, scales multiply."""
    def __init__(self, sk): n = len(sk.names); self.sk = sk; self.c = np.zeros((n, 9)); self.c[:, 6:] = 1; self.D = [None] * n; self._w = None

    def add(self, text, w=1.):
        """Adds a pose string, w times."""
        for i, d in (parse(text, self.sk) if isinstance(text, str) else text).items():
            for k, v in d.items():
                j = CH[k]
                if j < 6: self.c[i, j] += v * w
                else: self.c[i, j] *= 1 + (v - 1) * w
        self._w = None; return self

    def rot(self, b, x=0., y=0., z=0.): self.c[self.sk.i(b), :3] += (x, y, z); self._w = None; return self
    def move(self, b, x=0., y=0., z=0.): self.c[self.sk.i(b), 3:6] += (x, y, z); self._w = None; return self

    def size(self, b, x=1., y=None, z=None): self.c[self.sk.i(b), 6:] *= (x, x if y is None else y, x if z is None else z); self._w = None; return self

    def squash(self, b, q): return self.size(b, q ** -.5, q, q ** -.5)

    def turn(self, b, M): self.D[self.sk.i(b)] = np.asarray(M, float); self._w = None; return self                                  # full rotation given as a matrix

    def face(self, b, M=None, x=0., y=0., z=0.):
        """Holds a bone at a fixed attitude in the world whatever its parents do (a shield, a tray, a level foot): turned from the bind pose by degrees or a matrix."""
        i = self.sk.i(b); p = self.sk.parent[i]; A = self.world()[0]; self.D[i] = (_ortho(A[p]).T if p >= 0 else np.eye(3)) @ (rot((x, y, z)) if M is None else np.asarray(M, float)); self._w = None; return self

    def delta(self, i): return self.D[i] if self.D[i] is not None else rot(self.c[i, :3])

    def world(self):
        """Per bone: linear map from bind pose and position of its head."""
        if self._w is None:
            sk = self.sk; A, T = [], []
            for i, p in enumerate(sk.parent):
                S = sk.R[i] @ np.diag(self.c[i, 6:]) @ sk.R[i].T; L = self.delta(i) @ S; h = sk.head[i] - (sk.head[p] if p >= 0 else 0) + self.c[i, 3:6]
                A.append(L if p < 0 else A[p] @ L); T.append(h if p < 0 else T[p] + A[p] @ h)
            self._w = A, T
        return self._w

    def where(self, b, at=None):
        """Where a bone (or a bind-pose point carried by it) is now."""
        A, T = self.world(); i = self.sk.i(b); return T[i] if at is None else T[i] + A[i] @ (np.asarray(at, float) - self.sk.head[i])

    def ik(self, up, low, tip, target, pole=(0, 0, 1), flat=True):
        """Two-bone reach: bone `tip` (or a bind-pose point) goes to target, the knee bends toward pole. flat keeps the foot level."""
        sk = self.sk; iu, il = sk.i(up), sk.i(low); foot = tip if isinstance(tip, str) else None; tp = sk.pos(tip) if foot else np.asarray(tip, float); A, T = self.world(); p = sk.parent[iu]; Gp = _ortho(A[p]) if p >= 0 else np.eye(3); sc = np.cbrt(abs(np.linalg.det(A[p]))) if p >= 0 else 1.
        a0, b0 = sk.head[il] - sk.head[iu], tp - sk.head[il]; la, lb = np.linalg.norm(a0) * sc, np.linalg.norm(b0) * sc; H = T[iu]; v = np.asarray(target, float) - H; d = np.clip(np.linalg.norm(v), abs(la - lb) * 1.02 + 1e-6, (la + lb) * .999); v = v / max(np.linalg.norm(v), 1e-9)
        pl = np.asarray(pole, float); n = pl - v * (pl @ v); n /= max(np.linalg.norm(n), 1e-9); x = (la * la - lb * lb + d * d) / (2 * d); y = np.sqrt(max(la * la - x * x, 0)); K = v * x + n * y; E = v * d - K
        n0 = np.cross(a0, b0); ax = np.cross(v, n)
        if np.linalg.norm(n0) < 1e-3 * la * lb: r = np.asarray(pole, float); n0 = -np.cross(a0, r - a0 * (r @ a0) / (a0 @ a0))
        else: n0 = n0 * np.sign(n0 @ -np.cross(a0, np.asarray(pole, float)) or 1)
        Gu = _align(a0, n0, K, -ax); Gl = _align(b0, n0, E, -ax); self.D[iu] = Gp.T @ Gu; self.D[il] = Gu.T @ Gl
        if foot and flat: i = sk.i(foot); self.D[i] = Gl.T @ rot(self.c[i, :3])
        self._w = None; return self


def _ortho(M): u, _, v = np.linalg.svd(M); return u @ v


def _align(a, n, b, m):
    f = lambda u, w: (lambda x, z: np.stack([x, np.cross(z, x), z], 1))(u / np.linalg.norm(u), (lambda q: q / np.linalg.norm(q))(w - u * (w @ u) / (u @ u)))                                                      # noqa: E731
    return f(b, m) @ f(a, n).T


def stride(u, length, lift, duty=.6, ph=0.):
    """Foot path of a walk: (forward, up, planted?) at phase u. Planted feet slide back at exactly the walking speed: `length` meters per loop."""
    w = (u + ph) % 1.; reach = length * duty
    if w < duty: return reach / 2 - length * w, 0., True
    x = (w - duty) / (1 - duty); return -reach / 2 + reach * (x * x * (3 - 2 * x)) , lift * np.sin(np.pi * x) ** .8, False


def hopz(u, length, land, off):
    """Root z of a hop whose feet are planted from `land` to `off` (phases, may wrap): they slide back at the travel speed, the air brings them forward."""
    d = (off - land) % 1.; w = (u - land) % 1.; r = length * d
    if w <= d: return r / 2 - length * w
    x = (w - d) / (1 - d); m = -length * (1 - d); h = x * x * (3 - 2 * x); return -r / 2 + r * h + m * (x * (1 - x) ** 2 - x * x * (1 - x))


# ------------------------------------------------------------------------------------------------ clips
class Clip:
    def __init__(self, name, seconds, loop, events, after, before): self.name, self.T, self.loop, self.events, self.after, self.before = name, seconds, loop, dict(events or {}), after, before; self.rot = self.pos = self.scl = None


def sample(sk, stance, name, seconds, loop=False, keys=None, fn=None, events=None, lag=None, follow=(), after=None, before=None):
    """Builds a clip.
    keys    {seconds: 'pose' or ('pose', 'ease')}: pose to pose, each key is complete (what it does not name goes back to rest)
    fn      fn(p, t, u): changes on top, per frame (p = Frame, t seconds, u 0..1)
    lag     {bone: seconds}: this bone reads the keys later (follow-through)
    follow  [(bones, hertz, damping[, gain])]: chains that swing behind the motion like springs (ears, straps, tongues, antennas)
    events  {name: seconds} or [(seconds, name)]"""
    n = int(round(seconds * FPS)) + 1; ts = np.linspace(0, seconds, n); K = []; lag = {sk.i(b): v for q, v in (lag or {}).items() for b in ([q] if q in sk.names else [q[:-1] + 'L', q[:-1] + 'R'])}
    for t, v in sorted((keys or {0: ''}).items()): tx, e = v if isinstance(v, tuple) else (v, 'ease'); f = Frame(sk); f.add(tx); K.append((t, f.c, e))
    if loop and keys and K[-1][0] < seconds - 1e-6: K.append((seconds, K[0][1], 'ease'))

    def at(t):
        if loop: t = t % seconds if not np.isclose(t, seconds) else seconds
        if t <= K[0][0]: return K[0][1]
        for a, b in zip(K[:-1], K[1:]):
            if t <= b[0] + 1e-9: w = float(EASE[b[2]](np.clip((t - a[0]) / max(b[0] - a[0], 1e-9), 0, 1))); return a[1] + (b[1] - a[1]) * w
        return K[-1][1]
    frames = []; base = parse(stance, sk)
    for k, t in enumerate(ts):
        f = Frame(sk); f.add(base); c = at(t).copy()
        for i, dl in lag.items(): c[i] = at(t - dl if loop else max(0., t - dl))[i]
        f.c[:, :6] += c[:, :6]; f.c[:, 6:] *= np.maximum(c[:, 6:], 1e-3)
        if fn: tt = 0. if loop and k == n - 1 else t; fn(f, tt, tt / seconds)
        frames.append(f)
    for ch in follow: _swing(sk, frames, seconds, loop, *ch)
    ev = sorted((v, k) for k, v in events.items()) if isinstance(events, dict) else sorted(events or []); c = Clip(name, seconds, loop, None, after, before); c.events = ev; c.frames = frames; _bake(sk, c); return c


def _swing(sk, frames, seconds, loop, bones, hertz=3., damp=.35, gain=1.):
    F = len(frames); dt = 1. / FPS; sub = 6; h = dt / sub; k = (TAU * hertz) ** 2; c = 2 * damp * TAU * hertz
    for b in [bones] if isinstance(bones, str) else bones:
        i = sk.i(b); ch = sk.kids(i); tip = (sk.head[ch[0]] if ch else sk.head[i] + (sk.head[i] - sk.head[sk.parent[i]])) - sk.head[i]; L = np.linalg.norm(tip)
        if L < 1e-4: continue
        W = [f.world() for f in frames]; Hd = np.array([w[1][i] for w in W]); Tg = np.array([w[1][i] + _ortho(w[0][i]) @ tip for w in W]); x = Tg[0].copy(); v = np.zeros(3); out = np.zeros((F, 3)); out[0] = x
        for cyc in range(4 if loop else 1):
            for f in range(F - 1):
                for s in range(1, sub + 1):
                    w = s / sub; g = Tg[f] + (Tg[f + 1] - Tg[f]) * w; hd = Hd[f] + (Hd[f + 1] - Hd[f]) * w; v += ((g - x) * k - v * c) * h; x = x + v * h; d = x - hd; x = hd + d * (L / max(np.linalg.norm(d), 1e-9))
                out[f + 1] = x
            out[0] = out[-1] if loop else out[0]
        for f, fr in enumerate(frames):
            a, e = Tg[f] - Hd[f], out[f] - Hd[f]; a, e = a / np.linalg.norm(a), e / np.linalg.norm(e); ax = np.cross(a, e); s = np.linalg.norm(ax)
            if s < 1e-6: continue
            an = np.arctan2(s, a @ e) * gain; ax = ax / s; X = np.array([[0, -ax[2], ax[1]], [ax[2], 0, -ax[0]], [-ax[1], ax[0], 0]]); Q = np.eye(3) + np.sin(an) * X + (1 - np.cos(an)) * X @ X; p = sk.parent[i]; G = _ortho(W[f][0][p]) if p >= 0 else np.eye(3); fr.D[i] = G.T @ Q @ G @ fr.delta(i); fr._w = None


def quat(M):
    """Matrices (.., 3, 3) -> x, y, z, w."""
    from scipy.spatial.transform import Rotation as Ro
    return Ro.from_matrix(np.asarray(M).reshape(-1, 3, 3)).as_quat().reshape(np.shape(M)[:-2] + (4,))


def _bake(sk, c):
    B = len(sk.names); F = len(c.frames); q = np.zeros((F, B, 4)); p = np.zeros((F, B, 3)); s = np.zeros((F, B, 3))
    for i in range(B):
        a = sk.parent[i]; Rp = sk.R[a] if a >= 0 else np.eye(3); q[:, i] = quat(np.array([Rp.T @ f.delta(i) @ sk.R[i] for f in c.frames])); p[:, i] = [Rp.T @ (sk.head[i] - (sk.head[a] if a >= 0 else 0) + f.c[i, 3:6]) for f in c.frames]; s[:, i] = [f.c[i, 6:] for f in c.frames]
    if c.loop: q[-1], p[-1], s[-1] = q[0], p[0], s[0]
    for f in range(1, F): sg = np.sign((q[f] * q[f - 1]).sum(-1)); q[f] *= np.where(sg == 0, 1, sg)[:, None]
    if c.loop: q[-1] = q[0]
    c.rot, c.pos, c.scl = q.astype('f4'), p.astype('f4'), s.astype('f4'); return c


def globals_(rot_, pos, scl, parent):
    """Local clip data -> 4x4 per frame and bone, as Unity composes them."""
    from scipy.spatial.transform import Rotation as Ro
    F, B = rot_.shape[:2]; M = np.zeros((F, B, 4, 4)); M[..., 3, 3] = 1; M[..., :3, :3] = Ro.from_quat(rot_.reshape(-1, 4)).as_matrix().reshape(F, B, 3, 3) * scl[:, :, None, :]; M[..., :3, 3] = pos
    for b in range(B):
        if parent[b] >= 0: M[:, b] = M[:, parent[b]] @ M[:, b]
    return M


def skin(V, bones, weights, M, inv):
    """Vertices posed by bone matrices M (B, 4, 4); inv = inverse bind matrices."""
    X = M @ inv; P = np.c_[V, np.ones(len(V))]; out = np.zeros((len(V), 3))
    for k in range(4): out += np.einsum('nij,nj->ni', X[bones[:, k], :3], P) * weights[:, k:k + 1]
    return out

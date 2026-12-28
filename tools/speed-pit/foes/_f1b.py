"""Helpers of lane F1b (coatcheck, bside, sucker, baggage, mamahoard): chains laid along points, limbs put in places of the world. Not a foe."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))                                   # noqa: E401,E702
import numpy as np
from foekit_anim import _ortho
from foekit_sdf import spline

V3 = lambda *q: np.array(q, float)                                                                                                 # noqa: E731


def short(a, b):
    """The shortest turn that brings direction a to direction b."""
    a = np.asarray(a, float) / max(np.linalg.norm(a), 1e-12); b = np.asarray(b, float) / max(np.linalg.norm(b), 1e-12); v = np.cross(a, b); c = a @ b
    if c < -.9999: u = np.cross(a, [1, 0, 0] if abs(a[0]) < .9 else [0, 1, 0]); u /= np.linalg.norm(u); return 2 * np.outer(u, u) - np.eye(3)
    X = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]]); return np.eye(3) + X + X @ X / (1 + c)


def lay(p, bones, Q, end, W=None):
    """Lays a row of bones along the world points Q (one more than bones); end = bind-pose point after the last bone. Stretches by moving, never by scaling, so cuffs and tips keep their size.
    W = p.world() taken before, when several rows hang on the same parent."""
    sk = p.sk; A, T = W or p.world(); i = sk.i(bones[0]); k = sk.parent[i]; Ap, Tp, hp = A[k], T[k], sk.head[k]; H = [sk.pos(b) for b in bones] + [np.asarray(end, float)]; R = _ortho(Ap)
    for n, b in enumerate(bones):
        i = sk.i(b); R = short(R @ (H[n + 1] - H[n]), Q[n + 1] - Q[n]) @ R; p.c[i, 3:6] = np.linalg.solve(Ap, np.asarray(Q[n], float) - Tp) - (H[n] - hp); p.c[i, :3] = 0; p.D[i] = _ortho(Ap).T @ R; Ap = Ap @ p.D[i]; Tp = np.asarray(Q[n], float); hp = H[n]
    p._w = None; return p


def now(p, bones, end, W=None):
    """Where the points of a row of bones are at this moment (as they hang on their parent)."""
    sk = p.sk; A, T = W or p.world(); I = [sk.i(b) for b in bones]; return np.array([T[i] for i in I] + [T[I[-1]] + A[I[-1]] @ (np.asarray(end, float) - sk.head[I[-1]])])


def put(p, bone, at):
    """Moves a bone so that its head is at a place of the world."""
    i = p.sk.i(bone); k = p.sk.parent[i]; A, T = p.world(); p.c[i, 3:6] = np.linalg.solve(A[k], np.asarray(at, float) - T[k]) - (p.sk.head[i] - p.sk.head[k]); p._w = None; return p


def curve(pts, n): return spline(np.asarray(pts, float), n)


def tub(w, d, prof, n=28, p=5., zones=None, edge=28):
    """A box with round corners as a lathe: prof = (share of the half size, y) from the bottom to the top, w x d full size; may fold back in (a tray, a lid)."""
    from foekit_mesh import turned
    q = lambda a, y: (np.abs(np.cos(a)) ** p + np.abs(np.sin(a)) ** p) ** (-1. / p)                                              # noqa: E731
    return turned(prof, n, zones=zones, edge=edge, shape=q).at(scale=(w / 2, 1, d / 2))

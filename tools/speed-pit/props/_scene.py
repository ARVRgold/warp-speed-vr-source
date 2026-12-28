"""Shared by the scenery files: S() makes a piece of moving scenery, main(IT) builds the one named on the command line."""
import sys
from _prop import *                                                                                                               # noqa: F401,F403
import numpy as np
Z = dict(axis=(0, 0, 1)); X = dict(axis=(1, 0, 0)); to = lambda m: m.at(deg=(0, 90, 0)); IT = {}                                  # noqa: E731


def scene(fn): IT[fn.__name__] = fn; return fn


def S(id, size, floor, need='', height=None, light=(-.45, .70, .56), pen=.0045, tex=1024, **kw):
    kw.setdefault('outline', 1.1); f = Prop(id, id.upper().replace('_', ' '), kind='scene', floor=floor, size=size, height=height or size, need=need, light=light, pen=pen, tex=tex, **kw); f.bone('root', None, (0, 0, 0)); return f


def clean(f, *names, shine=.35):
    """Eyes without contact ink and without glare."""
    for n in names: f.get(n).contact = 0; f.coats_[n].shine = shine


def dab(t, p, r, color, on, k=1.):
    """A round spot of paint at p."""
    t.fill(t.at(on) * t.edge(np.linalg.norm(t.P - np.asarray(p, float), axis=1) - r), color)


def brace(a, b, r, n=5): return pipe([a, b], r, n, 2, cap='flat')                                                                 # a plain rod


def Comicpts(pts, n=5):
    """A smooth closed outline through points; (x, y, 1) marks a corner."""
    P = [np.asarray(p[:2], float) for p in pts]; C = [len(p) > 2 for p in pts]; N = len(P); out = []
    for i in range(N):
        a, b, c, d = P[i - 1], P[i], P[(i + 1) % N], P[(i + 2) % N]; m0 = np.zeros(2) if C[i] else (c - a) / 2; m1 = np.zeros(2) if C[(i + 1) % N] else (d - b) / 2
        if C[i]: m0 = (c - b) * .8
        if C[(i + 1) % N]: m1 = (c - b) * .8
        for t in np.arange(n) / n: out.append((2 * t ** 3 - 3 * t ** 2 + 1) * b + (t ** 3 - 2 * t ** 2 + t) * m0 + (-2 * t ** 3 + 3 * t ** 2) * c + (t ** 3 - t ** 2) * m1)
    A = np.array(out); s = np.sum(A[:, 0] * np.roll(A[:, 1], -1) - np.roll(A[:, 0], -1) * A[:, 1]); return [tuple(q) for q in (A if s > 0 else A[::-1])]


def main(): IT[sys.argv[1]]().main()

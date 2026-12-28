"""Small helpers of lane F2a (floor 2 foes), used beside foekit."""
import numpy as np
INK = '#0e0a14'


def clean_eyes(f, *names):
    """Small eyes leave contact ink on their own lids (the ball lies within two texels of the lid): no contact from the ball, sockets() draws the ring round it instead."""
    for n in names or [p.name for p in f.parts if p.name.startswith('eye')]: f.get(n).contact = 0


def sockets(t, on, k=1.0, names=None):
    """The ink ring where an eye sits in the face; also under its lid. on = zones to print on."""
    for name, at, R, r, flat, *_ in t.foe.eyes:
        if names and name not in names: continue
        L = (t.P - at) @ R / (1, 1, flat * 1.04); d = np.linalg.norm(L, axis=1) - r * 1.10; t.fill(t.at(*([on] if isinstance(on, str) else on)) * np.clip(.5 + (t.foe.pen * k - d) / t.texel, 0, 1), INK)


def scatter(rng, n, lo, hi): return rng.uniform(lo, hi, (n, len(lo)))


def fat_lids(f, k=1.04, *names):
    """Lids of flat eyes a little bigger, so that the ball does not poke through their facets."""
    for n in names or [p.name for p in f.parts if p.name.startswith(('lid', 'low'))]:
        p = f.get(n)
        if p.mesh is not None: c = f.sk.pos(n); p.mesh.V = c + (p.mesh.V - c) * k


def vanish(p, *bones):
    """Gone: tiny, and back at its root, so that no speck hangs in the air."""
    for b in bones: i = p.sk.i(b); p.c[i] = [0] * 6 + [.01] * 3; p.D[i] = None
    p._w = None; return p


def both(f, prefix, hide, show=(), live=None):
    """clip(...) that adds every clip twice: as it is (without `show`), and as prefix + name without `hide` (empty slots, half a dog). live(p, t, u) moves what only the second one has."""
    def add(name, seconds, fn=None, **kw):
        def plain(p, t, u):
            if fn: fn(p, t, u)
            return vanish(p, *show)

        def gone(p, t, u):
            if fn: fn(p, t, u)
            if live: live(p, t, u)
            return vanish(p, *hide)
        f.clip(name, seconds, fn=plain, **kw); f.clip(prefix + name, seconds, fn=gone, **kw)
    return add

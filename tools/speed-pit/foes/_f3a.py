"""Helpers of art lane F3a (floor 3, first half). Not a foe. Builds on foes/_f2b.py (hit, put, lerp, tremble, chrome, spin, walkfeet)."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))                                                    # noqa: E401,E702
from _f2b import *                                                                                                                # noqa: F401,F403
import numpy as np

ACID, VIOLET, INKD = '#b8f52a', '#7a4dff', '#0e0a14'


def gone(p, *bones):
    """Not there: tiny, sitting at its own root."""
    for b in bones: i = p.sk.i(b); p.c[i, 6:] = .01
    p._w = None; return p


def grow(p, b, k): return p.size(b, max(k, .01))


def spin_eyes(p, u, a=26, n=2, names=('eyeL', 'eyeR')):
    for j, e in enumerate(names): p.rot(e, a * wave(u, n, .5 * j), a * wave(u, n, .5 * j + .25))
    return p


def shine_lines(t, m, coord, at, w, color):
    """Slanted window glare: two bright bands across a coordinate in meters."""
    for a, b in zip(at, w): t.fill(m * t.edge(np.abs(coord - a) - b), color)


def pose3(t, up=.40, end=.7, early=.12, lift=-.12):
    """The usual shape of a warning: a small move the other way, the big pose, held. Returns 0..1."""
    return key(t, (0, 0), (early, lift), (up, 1, 'back'), (end, 1))


def blow(t, hit_, hold, end):
    """(what is left of the wind-up, how much of the blow, how much of rest)."""
    k = key(t, (0, 1), (hit_, 0, 'in')); c = key(t, (hit_ * .25, 0), (hit_, 1, 'in'), (hold, 1), (end, 0)); return k, c, max(1 - k - c, 0)


def recolor(f, zones, color, shade, hi=None):
    """Other colors for zones of a skin; everything else about the coat stays."""
    import copy
    for z in zones.split():
        c = copy.copy(f.coat_of(z)); c.color, c.shade = rgb(color), rgb(shade); c.hi = rgb(hi) if hi is not None else lighter(color); f.coats_[z] = c


def inbone(f, bone, at):
    """A bind-pose place in bone space, for hit shapes."""
    i = f.sk.i(bone); return tuple(f.sk.R[i].T @ (V3(*at) - f.sk.head[i]))


def inroom(id, shots, out, cell=480, cols=4, carpet=(.10, .42, .42), dist=3.2, yaw=35, fov=52, eye=1.65):
    """What a player sees: the foe on (or in) a carpet that hides what is under it. shots = [(clip, seconds[, (x, y, z)])]."""
    import foe_look as fl
    f = fl.FoeFile(os.path.join(fl.WORK, id)); r = -(-len(shots) // cols); L = fl.Look(cols * cell, r * cell, 4)
    for i, q in enumerate(shots):
        c, t = q[:2]; p = V3(*(q[2] if len(q) > 2 else (0, 0, 0))); a = np.radians(yaw); L.start((dist * np.sin(a), eye, dist * np.cos(a)), (0, .75, 0), fov, box=(i % cols * cell, i // cols * cell, cell, cell), back=(.62, .60, .72)); L.flat([([(-6, 0, -6), (-6, 0, 6), (6, 0, 6), (6, 0, -6)], carpet)]); L.foe(f, c, f.at(c, t), pos=p)
    im = L.read(); [fl.label(im, (i % cols * cell + 6, i // cols * cell + 6), '%s %.2f' % tuple(q[:2]), 16) for i, q in enumerate(shots)]; im.save(out); L.c.release()


if __name__ == '__main__' and len(sys.argv) > 3 and sys.argv[1] == 'room': inroom(sys.argv[2], [(lambda c, t, *o: (c, float(t)) + ((tuple(map(float, o)),) if o else ()))(*x.split(':')) for x in sys.argv[4:]], sys.argv[3])

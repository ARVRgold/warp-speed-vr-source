"""Helpers of art lane F2b (floor 2, second half). Not a foe."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))                                   # noqa: E401,E702
from foekit import *                                                                                                              # noqa: F401,F403
from foekit_anim import _align
import numpy as np


def V3(*q): return np.array(q, float)


def hit(u): return key(u, (0, 0), (.30, 1, 'out'), (1, 0, 'ease'))       # flinch: the game lays 'hurt' on top as the change since frame 0 (PitRig), so it must start and end at rest


def turnto(a, n, b, m):
    """Rotation that brings direction a to b and, as well as it can, n to m."""
    return _align(V3(*a), V3(*n), V3(*b), V3(*m))


def put(p, b, at=None, M=None):
    """Places a bone in the world: head at `at`, attitude M (matrix from the bind pose, or degrees)."""
    i = p.sk.i(b); q = p.sk.parent[i]
    if at is not None:
        A, T = p.world(); h = p.sk.head[i] - (p.sk.head[q] if q >= 0 else 0); p.c[i, 3:6] = np.linalg.solve(A[q], np.asarray(at, float) - T[q]) - h if q >= 0 else np.asarray(at, float) - h; p._w = None
    if M is not None: p.face(b, rot(M) if np.ndim(M) == 1 else M)
    return p


def spin(axis, deg):
    """Rotation by deg around any axis (left-handed like the kit: spin((1, 0, 0), a) = rot((a, 0, 0)))."""
    x, y, z = V3(*axis) / np.linalg.norm(V3(*axis)); a = np.radians(deg); K = np.array([[0, -z, y], [z, 0, -x], [-y, x, 0]]); R = np.eye(3) + np.sin(a) * K + (1 - np.cos(a)) * K @ K; return R if np.allclose(rot((30, 0, 0)), np.eye(3) + .5 * np.array([[0, 0, 0], [0, 0, -1], [0, 1, 0]]) + (1 - np.cos(np.radians(30))) * np.diag([0, -1, -1])) else R.T


def lerp(a, b, k): return np.asarray(a, float) + (np.asarray(b, float) - np.asarray(a, float)) * k


def tremble(t, a, b, end, hz=9.): return float(np.sin(t * TAU * hz)) * ramp(t, a, b) * (1 - ramp(t, end - .08, end))


def chrome(t, m, sky='#f4fbff', mid='#9fb8c6', horizon='#262a4c', ground='#c99a78', deep='#6a5468', wob=.05, freq=6., seed=3, tilt=(0, 0, 0), amount=1., v=None):
    """Print-shop chrome: the room as a cartoon draws it in a spoon (light sky, dark horizon, warm floor), read from the normals."""
    n = t.N @ rot(tilt).T; v = (n[:, 1] if v is None else np.asarray(v)) + wob * (t.noise(freq, 2, seed) - .5) * 2 + .05 * np.sin(np.arctan2(n[:, 0], n[:, 2]) * 3 + 1.); m = np.asarray(m) * amount; c = np.zeros((t.n, 3)) + rgb(mid)

    def lay(a, b, col): k = ss(a, b, v)[:, None]; c[:] = c + (rgb(col) - c) * k                                                  # noqa: E306
    c[:] = rgb(deep); lay(-.62, -.60, ground); lay(-.10, -.08, horizon); lay(.10, .115, mid); lay(.40, .42, sky); lay(.90, .91, mid)
    t.rgb += (c - t.rgb) * np.clip(m, 0, 1)[:, None]; t.dots(m, np.clip((v - .20) * 2.6, 0, .6) * (v < .41), sky); t.dots(m, np.clip((.03 - v) * 3.0, 0, .55) * (v > -.09), '#5a5f96'); t.dots(m, np.clip((-.36 - v) * 2.4, 0, .6) * (v > -.61), deep)


def spare(t, mask, fn):
    """Runs a drawing but keeps the masked texels as they were."""
    t.flush(); a = t.rgb.copy(); fn(); t.flush(); m = np.clip(np.asarray(mask, float), 0, 1)[:, None]; t.rgb += (a - t.rgb) * m


def splash(cv, color='#c8651e', hi='#ffa040', seed=1, r=26):
    """A blot with drops round it."""
    rng = np.random.default_rng(seed); a = np.arange(16) / 16 * TAU; q = r * (1 + .28 * rng.uniform(-1, 1, 16)); cv.put(cv.mask(path(np.c_[np.cos(a) * q, np.sin(a) * q * .8], True)), color)
    for i in range(6): b, d = rng.uniform(0, TAU), rng.uniform(1.25, 1.75) * r; cv.put(cv.mask(ellipse((np.cos(b) * d, np.sin(b) * d * .85), rng.uniform(2, 6))), color)
    cv.put(cv.mask(ellipse((-r * .3, r * .3), r * .32, r * .14, 25)), hi)


def walkfeet(p, u, length, lift, duty=.56, toe=18, a='footL', b='footR'):
    for n, ph in ((a, 0.), (b, .5)):
        z, y, on = stride(u, length, lift, duty, ph); p.move(n, z=z, y=y)
        if not on: p.rot(n, -toe * np.sin(np.pi * min(y / max(lift, 1e-6), 1) * .5))


def compare(ids, out, cell=520):
    """Front views of several foes side by side, same meters per pixel off: every one fills its cell."""
    from PIL import Image
    W = os.path.join('/home/you/ashfall/campaign/speed/pit/foes'); n = len(ids); c = min(n, 5); r = -(-n // c); im = Image.new('RGB', (c * cell, r * cell))
    for k, i in enumerate(ids): a = Image.open(os.path.join(W, i, 'look-sheet.png')); w = a.width // 4; im.paste(a.crop((w, 0, 2 * w, w)).resize((cell, cell)), (k % c * cell, k // c * cell))
    im.save(out)


if __name__ == '__main__': compare(sys.argv[2:], sys.argv[1])

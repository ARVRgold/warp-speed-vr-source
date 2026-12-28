"""Helpers of art lane F5 (floor 5, DEEP CUTS, under water). Not a foe. Names every clip, point and bone the brief asks for, so foekit_check refuses art without them.
python foes/_f5.py water <id> room=2 [clip:seconds ...]     what the diver sees at 3, 8, 15 and 25 m in the water of a room (look-water.png)"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))                                                    # noqa: E401,E702
from _f4 import *                                                                                                                 # noqa: F401,F403
import foekit_need
import numpy as np

FLOOR = 6                                                                                                                         # the number of DEEP CUTS in foe.json
foekit_need.NEED.update(pufferpunk=' | swim puff round spin flat | mouth |', moray=' | hidden hum strike out back | mouth |', bottombouncer=' | walk swing aim harpoon reel stagger whizz | mouth hose muzzle grille |',
                        hammerhead=' | swim tell charge stuck free | mouth head |', jellyroll=' | drift glow dark pop | mouth |', school=' | swim fist punch jaws bite carry scatter gather shades | mouth gold |',
                        pearl=' | closed open sing beams hot throw pulled lost | pearl mouth hand1 hand2 |', angler=' | swim lure snap turn inhale choke stun swallow roar burst | lure mouth eye1 eye2 throat |',
                        hungerpang=' | tell_gong do_gong | mouth boss mallet |', butterflies=' | tell_bite do_bite nibble | mouth |')
# room number: (deep color 0..1, haze per meter), from FLOOR5.md
WATER = {1: ('#0f4a48', .05), 2: ('#3a4a1c', .045), 3: ('#0c3440', .07), 4: ('#3c3a20', .07), 5: ('#16309a', .035), 6: ('#0f6a9a', .03), 7: ('#1a0c38', .06), 9: ('#0c2c78', .025), 10: ('#05060c', .05), 11: ('#5a1840', .02)}


def also(f, **kw):
    """The same movement under a second name: also(f, move='swim')."""
    for new, old in kw.items(): n, T, k = next(c for c in f.clips if c[0] == old); f.clips.append((new, T, dict(k)))


def sway(p, u, bones, amp, n=1, lag=.12, axis=1, ph=0.):
    """A wave that runs down a chain (tails, eels, hair): each bone a little later and a little more."""
    for i, b in enumerate(bones): q = [0., 0., 0.]; q[axis] = (amp[i] if np.ndim(amp) else amp) * wave(u, n, ph - lag * i); p.rot(b, *q)
    return p


def ghost(f, *names):
    """Parts that lie over others in the bind pose but are hidden most of the time: they throw no shade on what is below."""
    old = f._scene

    def scene(): ps = f.parts; f.parts = [p for p in ps if p.name.split('#')[0] not in names]; old(); f.parts = ps                # noqa: E702
    f._scene = scene


def sphere_points(n, seed=0):
    """n places evenly spread over a ball."""
    i = np.arange(n) + .5; a = np.pi * (1 + 5 ** .5) * i + seed; y = 1 - 2 * i / n; r = np.sqrt(1 - y * y); return np.stack([r * np.cos(a), y, r * np.sin(a)], 1)


def onskin(S, c, d, far=8.):
    """Where the skin of a Sculpt is, seen from a point inside in direction d: (point, normal). S.ray itself wants a start outside."""
    d = np.asarray(d, float) / np.linalg.norm(d); return S.ray(np.asarray(c, float) + d * far, -d)


def ragged(outline, k=.12, n=3, seed=0):
    """An outline with torn edges: every side cut into n with random dents (share of the side)."""
    g = np.random.default_rng(seed); P = np.asarray(outline, float); out = []
    for a, b in zip(P, np.roll(P, -1, 0)):
        e = b - a; m = np.array([e[1], -e[0]]); out.append(tuple(a))
        for i in range(1, n): out.append(tuple(a + e * (i + g.uniform(-.2, .2)) / n + m * k * (g.uniform(.3, 1) if i % 2 else -.2 * g.random())))
    return out


def water(id, room=2, shots=(), out='look-water.png', props=False):
    import foe_look as fl
    w = os.path.join(fl.WORK, id) if not props else os.path.join('/home/you/ashfall/campaign/speed/pit/props', id); f = fl.FoeFile(w); S = 560; ds = (3, 8, 15, 25); s = f.j['size']; ds = ds if s < 6 else (8, 15, 25, 40); shots = list(shots) or [('idle', 0.)]; L = fl.Look(S * 4, S * len(shots)); deep, haze = WATER[room]; D = V3(*rgb(deep)); D = D / 255. if D.max() > 1 else D
    for r, (c, t) in enumerate(shots):
        for i, d in enumerate(ds): L.start((d * np.sin(.5), .9, d * np.cos(.5)), (0, 0, 0), 46 if d == ds[0] else 30, back=tuple(D * 1.25), light=(.85, 1., 1.), box=(i * S, r * S, S, S)); L.foe(f, c, f.at(c, t))
    im = np.asarray(L.read(), float) / 255.
    for r in range(len(shots)):
        for i, d in enumerate(ds): q = im[r * S:(r + 1) * S, i * S:(i + 1) * S]; k = 1 - np.exp(-haze * d); hot = np.clip(q.max(-1, keepdims=True) - .75, 0, .25) * 1.6; q[:] = q * (1 - k * (1 - hot)) + D * 1.25 * k * (1 - hot)
    from PIL import Image
    im = Image.fromarray((np.clip(im, 0, 1) * 255).astype('u1')); [fl.label(im, (i * S + 6, r * S + 6), '%s %.2f  %d m, room %02d' % (*shots[r], ds[i], room), 16) for r in range(len(shots)) for i in range(4)]; im.save(os.path.join(w, out)); L.c.release()


def around(id, views, out='look-around.png', props=False, dark=False):
    """Any camera: views = (clip, seconds, (eye), (target), opening angle). Three to a row, 720 px each."""
    import foe_look as fl
    w = os.path.join(fl.WORK, id) if not props else os.path.join('/home/you/ashfall/campaign/speed/pit/props', id); f = fl.FoeFile(w); S = 720; n = len(views); W, H = min(3, n) * S, (n + 2) // 3 * S; L = fl.Look(W, H)
    for i, (c, t, e, g, a) in enumerate(views): L.start(e, g, a, back=(.03, .05, .16) if dark else (.10, .26, .46), light=(.85, 1., 1.), box=(i % 3 * S, i // 3 * S, S, S)); L.foe(f, c, f.at(c, t))
    from PIL import Image
    im = Image.fromarray(np.asarray(L.read())); [fl.label(im, (i % 3 * S + 6, i // 3 * S + 6), '%s %.2f' % v[:2], 16) for i, v in enumerate(views)]; im.save(os.path.join(w, out)); L.c.release()


if __name__ == '__main__' and len(sys.argv) > 2 and sys.argv[1] == 'around':
    around(sys.argv[2], [(v.split(':')[0], float(v.split(':')[1]), *[tuple(float(q) for q in k.split(',')) for k in v.split(':')[2:4]], float(v.split(':')[4])) for v in sys.argv[3:] if ':' in v], props='prop' in sys.argv, dark='dark' in sys.argv)
if __name__ == '__main__' and len(sys.argv) > 2 and sys.argv[1] == 'water':
    o = [x for x in sys.argv[3:]]; rm = [int(x[5:]) for x in o if x.startswith('room=')] or [2]; water(sys.argv[2], rm[0], [(x.split(':')[0], float(x.split(':')[1])) for x in o if ':' in x], props='prop' in o)

"""Helpers of art lane F10 (floor 10). Not a foe. Names every clip and point CLIPS.md promises, so foekit_check refuses art without them.
python foes/_f10.py dusk <id> [clip:seconds ...] [prop]                    what a player sees at 3, 8, 15 and 30 m, lamp light against blue night (look-dusk.png)
python foes/_f10.py around <id> clip:sec:ex,ey,ez:tx,ty,tz:fov ... [prop] [out=name.png]  any camera (look-around.png)"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))                                                    # noqa: E401,E702
from _f9 import *                                                                                                                 # noqa: F401,F403
from _f9 import also, sway, ghost, onskin, blink, manyhits, Puppet, vanish, arc, pink, yellow, lids, puffy, near, farsight, V3, tremble, hit, key, sample, lerp      # noqa: F401
from _f3b import lay, now, pinstripe, holes                                                                                          # noqa: F401
import foekit_need
from foekit_paint import hexc, ss, mix                                                                                            # noqa: F401
import numpy as np

FLOOR = 11                                                                                                                        # the number of this floor in foe.json
CL = dict(dustbunny='hop tell sneeze tellleap leap split roll unroll', termite='gnaw tell bite stuck free tellread read', sparkplug='tell zap tellground ground short shorted recharge', moth='fly tell ball bounce open tellpuff puff dazzled chew',
          remote=' '.join('tell%d press%d' % (i, i) for i in range(1, 7)) + ' tellstomp stomp back jam flip flipped unflip', clip='crab crabwalk tellpinch pinch crabsnake snake snakemove telllunge lunge snakecrane crane cranewalk tellpeck peck cranecrab tangle knot untangle',
          vacuumtube='tellcharge charge crash stuck free tellspin spin tellsuck suck tellspit spit tellbolt bolt over board ride buck tame purr',
          offswitch='talk happy think sorry look warn click tellform form tellbeam beam beamoff tellring ring dim unfold',
          offopen='talk think sorry happy tellpokeL tellpokeR pokeL pokeR tellsweep sweep tellclap clap tellform form tellbeam beam beamoff shield shieldoff open warn click mute sure ' + ' '.join('plugged%d' % i for i in range(1, 6)) + ' full chord hum fold',
          offlamp='shy peek nod hum jump sit wave bow')
R_ = lambda s, n: ' '.join(s + str(i) for i in range(1, n + 1))                                                                   # noqa: E731
PT = dict(dustbunny='mouth', termite='mouth paper seal', sparkplug='mouth hand handL handR cap', moth='mouth belly', remote='mouth battery ' + R_('button', 6), clip='mouth pin', vacuumtube='mouth crown gripL gripR brushL brushR ' + R_('valve', 5) + ' ' + R_('seat', 4),
          offswitch='mouth face lamp', offopen='mouth face lamp handL handR ring ' + R_('socket', 5), offlamp='lamp')
for i in CL: foekit_need.NEED[i] = ' | %s | %s |' % (CL[i], PT[i])
N0 = dict(grime=0, scuff=0)
DUSK = ((.10, .11, .24), (1.05, .86, .66))                                                                                        # the blue room behind, the warm bulb on it


def poly(P, n):
    """n points evenly along a polyline (kept corners rounded by the caller)."""
    P = np.asarray(P, float); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; w = np.linspace(0, s[-1], n); return np.stack([np.interp(w, s, P[:, i]) for i in range(3)], 1)


def env(t, *ks): return key(t, *ks)                                                                                               # noqa: F405


def tremor(t, a, b, hz=11., k=1.):
    """A shiver that grows from a and has died down at b."""
    return float(np.sin(TAU * hz * t) * np.clip((t - a) / max((b - a) * .4, 1e-6), 0, 1) * np.clip((b - t) / max((b - a) * .35, 1e-6), 0, 1)) * k          # noqa: F405


def halfskins(f, *letters):
    """Second and third paint jobs at half size: they are worn by smaller copies."""
    old = f.write

    def write(where):
        old(where); from PIL import Image
        for l in letters:
            q = os.path.join(where, 'skin_%s.png' % l)
            if os.path.exists(q):
                im = Image.open(q)
                if im.size[0] > 512: im.resize((512, 512), Image.BOX).save(q, optimize=True)
    f.write = write


def knit(t, m, u, v, size, dark, k=.55):
    """Knitted stitches on a mask: rows of little V, u across, v along (meters)."""
    a = np.mod(u / size, 1.) - .5; b = v / size * 1.25 + np.abs(a) * 1.1; w = np.abs(np.mod(b, 1.) - .5); t.rgb += (t.rgb * rgb(dark) - t.rgb) * (np.clip((w - .30) * 9, 0, 1) * k * m)[:, None]; t.rgb += (t.rgb * rgb(dark) - t.rgb) * (np.clip((np.abs(a) - .40) * 14, 0, 1) * k * .8 * m)[:, None]          # noqa: F405


def pdist(x, y, Q):
    """Signed distance (minus = inside) of points to a polygon: for painted signs, t.edge(pdist(...))."""
    Q = np.asarray(Q, float); d = np.full(len(x), 1e9); s = np.ones(len(x)); q = np.stack([x, y], 1)
    for a, b in zip(Q, np.roll(Q, -1, 0)):
        e = b - a; w = q - a; h = np.clip(w @ e / (e @ e), 0, 1); v = w - h[:, None] * e; d = np.minimum(d, (v * v).sum(1)); c = np.stack([y >= a[1], y < b[1], e[0] * w[:, 1] > e[1] * w[:, 0]]); s = np.where(c.all(0) | (~c).all(0), -s, s)
    return s * np.sqrt(d)


def closed(prof, *a, **k):
    """As in the kit, but always closed: a rim that starts and ends off the axis goes back to its start, one open end gets a lid."""
    p = [tuple(q) for q in prof]; p = p[:-1] if p[0] == p[-1] else p; o, e = p[0][0] > 1e-6, p[-1][0] > 1e-6
    if o and e and len(p) > 2:
        n = a[0] if a else k.get('n', 16); m = turned(p + [p[0]], *a, **k); N = len(m.V) - n; m.F = np.where(m.F >= N, m.F - N, m.F); m.V = m.V[:N]; m.st = m.st[:N]
        if m.N is not None: m.N = m.N[:N]
        q = m.V[:n]; m.lines.append(np.r_[q, q[:1]]); return m
    if o: p.insert(0, (0, p[0][1]))
    if e: p.append((0, p[-1][1]))
    return turned(p, *a, **k)


HIDE = [b for x in sys.argv if x.startswith('hide=') for b in x[5:].split(',')]


def _open(id, props):
    import foe_look as fl
    farsight(); w = os.path.join(fl.WORK, id) if not props else os.path.join('/home/you/ashfall/campaign/speed/pit/props', id); f = fl.FoeFile(w)
    for b in HIDE:                                                                                                                # what the game does with Rig.Hide
        for c in f.clips.values(): c['M'] = np.array(c['M']); c['M'][:, f.bones.index(b), :3, :3] *= .0001
    return fl, w, f


def dusk(id, shots=(), out='look-dusk.png', props=False, ds=None, yaw=.45):
    fl, w, f = _open(id, props); S = 560; s = max(f.j['height'], 1.45 * f.j['radius']); ds = ds or ((3, 8, 15, 30) if s < 4 else (8, 15, 30, 50) if s < 10 else (15, 30, 45, 70)); shots = list(shots) or [('idle', 0.)]; L = fl.Look(S * 4, S * len(shots)); y = min(s * .5, 1.) if s < 6 else s * .5
    for r, (c, t) in enumerate(shots):
        for i, d in enumerate(ds): L.start((d * np.sin(yaw), 1.5, d * np.cos(yaw)), (0, y, 0), max(np.degrees(2 * np.arctan(s * .80 / d)), 14) if i < 2 or s > 6 else 14, back=DUSK[0], light=DUSK[1], box=(i * S, r * S, S, S)); fl.floor(L, 0, max(s * 4, 6), (.42, .25, .16)) if f.pose(c, 0)[:, 1].min() > -.1 * s - .1 else None; L.foe(f, c, f.at(c, t))
    from PIL import Image
    im = Image.fromarray(np.asarray(L.read())); [fl.label(im, (i * S + 6, r * S + 6), '%s %.2f  %d m' % (*shots[r], ds[i]), 16) for r in range(len(shots)) for i in range(4)]; im.save(os.path.join(w, out)); L.c.release()


def around10(id, views, out='look-around.png', props=False, S=720, floor=True):
    fl, w, f = _open(id, props); n = len(views); L = fl.Look(min(3, n) * S, (n + 2) // 3 * S)
    for i, (c, t, e, g, a) in enumerate(views): L.start(e, g, a, back=DUSK[0], light=DUSK[1], box=(i % 3 * S, i // 3 * S, S, S)); fl.floor(L, 0, max(f.j['height'] * 4, 6), (.42, .25, .16)) if floor else None; L.foe(f, c, f.at(c, t))
    from PIL import Image
    im = Image.fromarray(np.asarray(L.read())); [fl.label(im, (i % 3 * S + 6, i // 3 * S + 6), '%s %.2f' % v[:2], 16) for i, v in enumerate(views)]; im.save(os.path.join(w, out)); L.c.release()


def strip(id, clips, out='look-strip.png', eye=(9, 1.6, 34), to=(0, 9, 2), fov=44, S=264, N=8, props=False):
    """The clip sheet of the kit, but from where a player stands (big bodies are cut off by the kit's camera)."""
    fl, w, f = _open(id, props); C = [c for c in f.clips if c in clips or not clips]; C = [c for c in C if not clips or c in clips]; L = fl.Look(N * S, len(C) * S)
    dur = lambda c: float(f.clips[c]['T'])                                                                                        # noqa: E731
    for r, c in enumerate(C):
        for i in range(N): L.start(eye, to, fov, back=DUSK[0], light=DUSK[1], box=(i * S, r * S, S, S)); fl.floor(L, 0, max(f.j['height'] * 4, 6), (.42, .25, .16)); L.foe(f, c, f.at(c, dur(c) * i / (N - 1)))
    from PIL import Image
    im = Image.fromarray(np.asarray(L.read())); [fl.label(im, (i * S + 4, r * S + 4), '%s %.2f' % (c, dur(c) * i / (N - 1)), 14) for r, c in enumerate(C) for i in range(N)]; im.save(os.path.join(w, out)); L.c.release()


if __name__ == '__main__' and len(sys.argv) > 2:
    o = sys.argv[3:]; pr = 'prop' in o; out = ([x[4:] for x in o if x.startswith('out=')] or [None])[0]; o = [x for x in o if ':' in x]
    if sys.argv[1] == 'around': around10(sys.argv[2], [(v.split(':')[0], float(v.split(':')[1]), *[tuple(float(q) for q in k.split(',')) for k in v.split(':')[2:4]], float(v.split(':')[4])) for v in o], out or 'look-around.png', pr, floor='nofloor' not in sys.argv)
    if sys.argv[1] == 'strip': q = [x for x in sys.argv[3:] if x != 'prop' and '=' not in x]; kw = dict(x.split('=') for x in sys.argv[3:] if '=' in x and not x.startswith('hide=')); strip(sys.argv[2], q, out or 'look-strip.png', **{k: (float(v) if k == 'fov' else tuple(float(z) for z in v.split(','))) for k, v in kw.items() if k != 'out'})
    if sys.argv[1] == 'dusk': dusk(sys.argv[2], [(x.split(':')[0], float(x.split(':')[1])) for x in o], out or 'look-dusk.png', pr)

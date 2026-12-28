"""Helpers of art lane F9 (floor 9, BLOCK PARTY: a city at night). Not a foe. Names every clip and point CLIPS.md promises, so foekit_check refuses art without them.
python foes/_f9.py night <id> [clip:seconds ...] [far] [prop] [near]     what a player sees in the street at 3, 8, 15 and 30 m, against violet night (look-night.png)
python foes/_f9.py around <id> clip:sec:ex,ey,ez:tx,ty,tz:fov ... [prop]  any camera (look-around.png)"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))                                                    # noqa: E401,E702
from _f5 import *                                                                                                                 # noqa: F401,F403
from _f5 import also, sway, ghost, onskin, blink, manyhits                                                                         # noqa: F401
from _f3b import farsight, Puppet, vanish, arc                                                                                    # noqa: F401
import foekit_need
from foekit_paint import hexc, ss                                                                                               # noqa: F401
import numpy as np

FLOOR = 10                                                                                                                        # the number of BLOCK PARTY in foe.json
PINK = '#ff2a86'                                                                                                                  # this floor's "hit me"
CL = dict(taxidermy='tell charge crash rear park parked getup hooked spun', jaywalker='strut tell kick bump tripped look', alleygator='hidden peek pop duck tell bite tellsweep sweep munch full burp', firehydra='tell jet after knot tied untie', watch='search tell light call rewind forget dash',
          skyscraper='hang crawl clean tell soap drop falling splat', trafficjam='tell spit tellpour pour honk rammed tip tipped unscrew lidoff open rise',
          kingconga='sit telll tellr tellb druml drumr drumb restl restr restb ouch jump climb cling shake reach bowhurt slide sad sadidle offer finger tapl tapr listen yes dance band peek palm')
PT = dict(taxidermy='doorL doorR meter mouth lampL lampR', jaywalker='mouth foot head', alleygator='mouth belly lid tail', firehydra='mouth1 mouth2 mouth3 head1 head2 head3 cap', watch='lamp mouth crown', skyscraper='rope mouth hand1 hand2 hand3 hand4 bucket', trafficjam='mouth lid grip1 grip2 heart car1 car2',
          kingconga='mouth eyeL eyeR bow finger palm handL handR hat ' + ' '.join('hook%d' % i for i in range(1, 15)) + ' ' + ' '.join('perch%d' % i for i in range(1, 6)) + ' ' + ' '.join('nail%d' % i for i in range(1, 7)))
for i in CL: foekit_need.NEED[i] = ' | %s | %s |' % (CL[i], PT[i])


def pink(f, zone, **kw):
    """The paint of a weak spot of this floor: hot pink that shines by itself."""
    return f.coat(zone, kw.pop('color', PINK), **{**dict(shade='#b8108a', hi='#ffe0f4', glow=1., ao=.05, crease=.15, line=.5, grime=0, scuff=0, shine=.3, dots=.5, solid=.15), **kw})


def yellow(f, zone, **kw):
    """Yellow: grab it, hook it."""
    return f.coat(zone, '#ffd61a', **{**dict(shade='#e0701a', hi='#fffbc8', shine=.45, glow=.55, ao=.3, grime=0, scuff=0), **kw})


def lids(t, f, eye='eyeL', color=None, ink='#1a1040', w=11., lines=(34.,), low=False):
    """Clean lids: one flat color, a dark lash line along the edge and thin folds above it. For @f.over. w = width of the lash line in degrees."""
    from foekit_paint import mix
    for n, at, R, r, flat, *_ in f.eyes:
        if n != eye: continue
        q = (t.P - at) @ R; q[:, 2] /= flat; a = np.degrees(np.arctan2(q[:, 1], q[:, 2])); a = np.where(a < -75, a + 360, a); z = 'lid' + n[3:]; m = t.at(z); c = color or hexc(f.coats_[z].color); t.fill(m, c); t.fill(m * ss(52, 84, a) * .55, mix(c, '#2a1a90', .5)); op = next((k for k in np.arange(-60, 80, 1.) if (m * (a < k)).sum() > .012 * max(m.sum(), 1)), 0.)
        [t.fill(m * (np.abs(a - op - L) < 1.6) * (np.abs(q[:, 0]) < r * .72), mix(c, '#2a1a90', .6)) for L in lines]; t.fill(m * (a < op + w), ink)
        if low: z = 'low' + n[3:]; t.fill(t.at(z), f.coats_[z].color)


def near(P, C, ax=(1, 2)):
    """Index of the nearest point of the line C for every texel, on the axes ax."""
    b = np.full(len(P), 1e9); k = np.zeros(len(P), int); Q = P[:, ax].astype(np.float32)
    for i, c in enumerate(np.asarray(C)[:, ax].astype(np.float32)): d = ((Q - c) ** 2).sum(1); m = d < b; b[m] = d[m]; k[m] = i
    return k


def puffy(f, eye='eyeL', k=1.075):
    """The kit's lids are a hair too shallow: the ball pokes through them in shards. This makes them deeper along the look."""
    n, at, R, *_ = next(e for e in f.eyes if e[0] == eye)
    for z in ('lid', 'low'):
        for p in f.parts:
            if p.name == z + eye[3:]: p.mesh = p.mesh.warp(lambda V: at + ((V - at) @ R * (1.01, 1.01, k)) @ R.T)


NIGHT = ((.16, .10, .30), (1.0, .86, .95))                                                                                        # the sky behind, the light on it


def night(id, shots=(), out='look-night.png', props=False, ds=None):
    import foe_look as fl
    farsight(); w = os.path.join(fl.WORK, id) if not props else os.path.join('/home/you/ashfall/campaign/speed/pit/props', id); f = fl.FoeFile(w); S = 560; s = f.j['height']; ds = ds or ((3, 8, 15, 30) if s < 6 else (10, 20, 40, 60) if s < 20 else (45, 60, 90, 130)); shots = list(shots) or [('idle', 0.)]; L = fl.Look(S * 4, S * len(shots)); y = min(s * .5, 1.) if s < 6 else s * .5
    for r, (c, t) in enumerate(shots):
        for i, d in enumerate(ds):
            L.start((d * np.sin(.45), 1.5 if s < 20 else 26., d * np.cos(.45)), (0, y, 0), max(np.degrees(2 * np.arctan(s * .75 / d)), 14) if i < 2 or s > 6 else 14, back=NIGHT[0], light=NIGHT[1], box=(i * S, r * S, S, S)); L.foe(f, c, f.at(c, t))
    from PIL import Image
    im = Image.fromarray(np.asarray(L.read())); [fl.label(im, (i * S + 6, r * S + 6), '%s %.2f  %d m' % (*shots[r], ds[i]), 16) for r in range(len(shots)) for i in range(4)]; im.save(os.path.join(w, out)); L.c.release()


def around9(id, views, out='look-around.png', props=False, S=720):
    """Any camera, at night: views = (clip, seconds, (eye), (target), opening angle). Three to a row."""
    import foe_look as fl
    farsight(); w = os.path.join(fl.WORK, id) if not props else os.path.join('/home/you/ashfall/campaign/speed/pit/props', id); f = fl.FoeFile(w); n = len(views); L = fl.Look(min(3, n) * S, (n + 2) // 3 * S)
    for i, (c, t, e, g, a) in enumerate(views): L.start(e, g, a, back=NIGHT[0], light=NIGHT[1], box=(i % 3 * S, i // 3 * S, S, S)); L.foe(f, c, f.at(c, t))
    from PIL import Image
    im = Image.fromarray(np.asarray(L.read())); [fl.label(im, (i % 3 * S + 6, i // 3 * S + 6), '%s %.2f' % v[:2], 16) for i, v in enumerate(views)]; im.save(os.path.join(w, out)); L.c.release()


if __name__ == '__main__' and len(sys.argv) > 2 and sys.argv[1] == 'around':
    around9(sys.argv[2], [(v.split(':')[0], float(v.split(':')[1]), *[tuple(float(q) for q in k.split(',')) for k in v.split(':')[2:4]], float(v.split(':')[4])) for v in sys.argv[3:] if ':' in v], props='prop' in sys.argv)
if __name__ == '__main__' and len(sys.argv) > 2 and sys.argv[1] == 'night':
    o = sys.argv[3:]; night(sys.argv[2], [(x.split(':')[0], float(x.split(':')[1])) for x in o if ':' in x], props='prop' in o)

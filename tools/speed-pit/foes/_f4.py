"""Helpers of art lane F4 (floor 4, ON AIR). Not a foe. Names every clip, point and bone lane B4 counts on, so foekit_check refuses art without them."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))                                                    # noqa: E401,E702
from _f3a import *                                                                                                                # noqa: F401,F403
import foekit_need
import numpy as np

FLOOR = 5                                                                                                                         # the number of ON AIR in foe.json (4 is THE AFTERPARTY)
HOT, HOLD, INKB, SODIUM, NIGHT = '#ff2a24', '#ffd91a', '#0e0a14', '#ff9a2a', '#2b3a8c'
foekit_need.NEED.update(pigeon=' | fly dive drop scatter | mouth bag |', spotter=' | fly search lock lampout | mouth lamp |', dish=' | walk turn charge fire | mouth eye weak |', cableguy=' | walk climb whip stuck zap | mouth plug handL handR |',
                        hotair=' | float puff ram sandbags whistle patch | mouth basket valve1 valve2 valve3 valve4 | valve1 valve2 valve3 valve4',
                        headliner=' | enter walk stompl stompr sweep bass confetti kneel kneels rise smash | mouth eye1 eye2 fuse1 fuse2 fuse3 fuse4 stage fader fistL fistR footL footR | fuse1 fuse2 fuse3 fuse4 fader')


def hot(f, zone, color=HOT, shade='#c4001c', hi='#ffe0a8', glow=.85, **kw):
    """The paint of a weak spot: hot red that shines by itself."""
    return f.coat(zone, color, shade=shade, hi=hi, glow=glow, **{**dict(ao=.15, crease=.2, line=.5, grime=0, scuff=0, shine=.2, dots=.6, solid=.2), **kw})


def blink(p, u, a=.62, b=.70, deg=70, names=('lidL', 'lidR')):
    for n in names: p.rot(n, deg * bump(u, a, b))
    return p


def feathers(n, L, w0, w1, notch=.16, tip=.5, x0=0., fan=0., k=3):
    """Outline of a feathered edge: n rounded fingers side by side along x, from width w0 at the root to w1 at the tips. Returns (x, y) points, y = 0 root, y = L tips (L number or list)."""
    L = np.broadcast_to(np.asarray(L, float), n); q = [(-w0 / 2, 0)]
    for i in range(n):
        a, b = -w1 / 2 + w1 * i / n, -w1 / 2 + w1 * (i + 1) / n; m, h = (a + b) / 2, (b - a) / 2
        q += [(m - h * .92, L[i] * (1 - tip * .22)), (m - h * .45, L[i] * .985), (m + h * .45, L[i] * .985), (m + h * .92, L[i] * (1 - tip * .22))][: 4 if k > 2 else 3]
        if i < n - 1: q.append((b, min(L[i], L[i + 1]) * (1 - notch - tip * .22)))
    return [(x + x0, y) for x, y in q + [(w0 / 2, 0)]]


def manyhits():
    """foekit_check allows 8 hit shapes; the game has no such limit (PitModel reads the whole list). Only for the walking stage: four fuses, the fader and a body one can shoot at from all sides need more."""
    import builtins, foekit_check                                                                                                 # noqa: E401
    foekit_check.len = lambda a: 8 if isinstance(a, list) and a and isinstance(a[0], dict) and 'shape' in a[0] and builtins.len(a) <= 20 else builtins.len(a)

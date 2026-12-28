"""Helpers of art lane F8 (floor 8, HEAVY MEDIEVAL). Not a foe. Names every clip and point of CLIPS.md, so foekit_check refuses art without them.
python foes/_f8.py around <id> [prop] [dark] clip:sec:ex,ey,ez:tx,ty,tz:fov ...     any camera (look-around.png)"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))                                                    # noqa: E401,E702
from _f5 import *                                                                                                                 # noqa: F401,F403
from _f5 import around
import foekit_need
import numpy as np

FLOOR = 9                                                                                                                         # the number of HEAVY MEDIEVAL in foe.json
RUNE = '#ff2a3c'                                                                                                                  # glowing rune red = shoot it
FOES = dict(tolltroll='toll tell_sweep do_sweep tell_grab do_grab ring open shut | mouth hand drawer boom', sirrender='giveup tell_lunge do_lunge clang dropflag panic | mouth flag hand',
            elfesteem='admire tell_shoot do_shoot shatter sulk getup vault | mouth arrow mirror', shortfuse='light run leap roll burst fizzle ride | mouth fuse',
            catapult='tell_lob do_lob tell_fling do_fling empty back snapped broken | spoon rope mouth', spellingbee='fly tell_spell do_spell backfire | mouth wand',
            treasurejest='closed tell_bite do_bite out laugh in | mouth jester lid', **{'knight_' + q: 'sit jump tell_trick do_trick stagger flung | mouth trick' for q in 'abcde'},
            roundtable='sleep wake fast scratch tell_tilt do_tilt needle stuck free sing | mouth hole handle needle seat1 seat2 seat3 seat4 seat5',
            hoardrock='lie sleep wake tell_fire do_fire tell_bite do_bite tell_tail do_tail slide count takeoff fly glide tell_breath do_breath tell_dive do_dive bare hurtair fall harp tug letgo cry listen again | mouth teeth nose eye1 eye2 scale tail')
foekit_need.NEED.update({k: ' | %s | %s |' % tuple(x.strip() for x in v.split('|')) for k, v in FOES.items()})
HOTC = dict(shade='#c4001c', hi='#ffe0a8', glow=.95, ao=.10, crease=.2, line=.5, grime=0, scuff=0, shine=.25, dots=.6, solid=.2)
N0 = dict(grime=0, scuff=0)
V3 = lambda *q: np.array(q, float)                                                                                                # noqa: E731


def hotrune(f, zone, color=RUNE, **kw): return f.coat(zone, color, **{**HOTC, **kw})


def mitt(S, at, deg, s, bone, zone='glove', curl=.6, k=.10, cuff=True):
    """A cartoon hand for the left side: wrist at `at`, fingers down (-Y), palm to +X, thumb to +Z; s = its length. A rod held by curl=1 runs along local Z through mitt_hole.
    With a bone ...R everything is mirrored at the end: give the numbers of the left side."""
    R = rot(deg); T = lambda *q: V3(*at) + R @ (V3(*q) * s); b = k * s; c = curl; add = lambda sh, k_: S.add(sh.flip() if bone.endswith('R') else sh, k_, zone, bone)      # noqa: E731
    add(cone(T(0, -.18, 0), T(0, -.52, 0), .24 * s, .30 * s), b)
    for j in (-1, 0, 1):
        z = .235 * j; a, m, e = T(-.02, -.66, z), T(-.02 + .20 * c, -.98 + .10 * c, z * 1.08), T(-.02 + .46 * c, -1.25 + .52 * c, z * 1.05); add(cone(a, m, .125 * s, .118 * s), b * .5); add(cone(m, e, .118 * s, .105 * s), b * .5)
    add(cone(T(.06, -.32, .22), T(.20, -.58, .42), .12 * s, .105 * s), b * .6)
    if cuff: add(torus(T(0, -.10, 0), .24 * s, .085 * s, tuple(deg)), .02 * s)
    return S


def mitt_hole(at, deg, s): return V3(*at) + rot(deg) @ (V3(.22, -.62, 0) * s)


def legs(p, l=(0, 0, 0, 0), r=(0, 0, 0, 0), pole=(0, 0, 1), out=.25):
    """Feet of a two-legged foe (bones legX shinX footX) where they belong: l, r = (outward, up, forward, toes down) from the bind pose, m and degrees."""
    for q, s, v in (('L', -1, l), ('R', 1, r)): p.rot('foot' + q, v[3]); p.ik('leg' + q, 'shin' + q, 'foot' + q, p.sk.pos('foot' + q) + (s * v[0], v[1], v[2]), V3(*pole) + (s * out, 0, 0))
    return p


def gait2(p, u, length, lift, duty=.56, toe=22, tip=0., high=0., side=0.):
    """Walk with ik legs; tip = degrees on tiptoe all the time, high = m the ankle is higher for that."""
    v = []
    for ph in (0., .5): z, y, on = stride(u, length, lift, duty, ph); v.append((side, y + high, z, tip + (0 if on else toe * np.sin(np.pi * min(y / max(lift, 1e-6), 1) * .5))))
    return legs(p, *v)


def arm2(p, q, x=0., z=0., e=0., y=0., ex=0.):
    """One arm: x + = back / - = forward, z + = lifts sideways, e = elbow bends forward, y = turns inward."""
    s = -1 if q == 'L' else 1; p.rot('arm' + q, x, -s * y, s * z); p.rot('fore' + q, -e, 0, s * ex); return p


def fatlids(f, at, k=1.06, names=('lidL', 'lowL')):
    """Lids a little larger round the middle of the eye, so that a big ball does not show through."""
    for n in names: q = f.get(n); q.mesh = q.mesh.warp(lambda P: V3(*at) + (P - V3(*at)) * k)


def key1(t, *k): return key(t, *k)


if __name__ == '__main__' and len(sys.argv) > 2 and sys.argv[1] == 'around':
    around(sys.argv[2], [(v.split(':')[0], float(v.split(':')[1]), *[tuple(float(q) for q in k.split(',')) for k in v.split(':')[2:4]], float(v.split(':')[4])) for v in sys.argv[3:] if ':' in v], props='prop' in sys.argv, dark='dark' in sys.argv)

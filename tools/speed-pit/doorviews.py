#!/usr/bin/env python3
"""What pops into view at a door (0.5.5). For every door A to B: from 1 to 6 m before it, everything in front, once with what the game draws while one stands in A (A, what A sees, the door open) and once with what it draws in B.
Things of B, or parts of it, that are missing before the step through the door are listed with how much of the view they fill.
  /home/you/miniconda3/envs/pit/bin/python tools/speed-pit/doorviews.py [slug ...]"""
import sys, os, json, math
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); src = open(HERE + '/airwalls.py').read().rsplit('\nmain()', 1)[0]; ns = {'__file__': HERE + '/airwalls.py'}; exec(compile(src, 'airwalls', 'exec'), ns); read, cast, F, ALL = (ns[k] for k in ('read', 'cast', 'F', 'ALL'))
from embreex import rtcore_scene as rtcs; from embreex.mesh_construction import TriangleMesh
HIDDEN = {'block-party': ['s04a', 's04b', 's04c', 's08d2'] + ['s07p%d' % i for i in range(1, 6)] + ['s11l%d' % i for i in range(1, 13)], 'home-sweet-home': ['s10g2', 's10g3', 's11g2']}


def build(ids, R, tris):
    T, C = [], []
    for q in ids:
        for c in R[q]['chunks']:
            if c in tris and len(tris[c]): T.append(tris[c]); C.append(np.full(len(tris[c]), list(R).index(q)))
    s = rtcs.EmbreeScene(); T = np.concatenate(T).astype(np.float32); TriangleMesh(s, T); return s, np.concatenate(C)


for slug in sys.argv[1:] or ALL:
    m, tris = read(slug); d = json.load(open(F + slug + '/pit.json')); R = {r['id']: r for r in d['rooms']}; names = list(R); off = set(HIDDEN.get(slug, ())); mid = {k: np.array([(b[0] + b[3]) / 2 for b in [r['boxes'][0]]] + [0] + [(r['boxes'][0][2] + r['boxes'][0][5]) / 2]) for k, r in R.items()}
    for g in d['doors']:
        for a, b in ((g['a'], g['b']), (g['b'], g['a'])):
            if a not in R or b not in R: continue
            at = np.array(g['at'], float); way = np.array([math.sin(math.radians(g['yaw'])), 0, math.cos(math.radians(g['yaw']))]); 
            if np.dot(mid[b] - mid[a], way) < 0: way = -way
            side = np.array([way[2], 0, -way[0]]); O = np.array([at - way * k + side * s + [0, 1.6, 0] for k in (1.0, 2.5, 6.0) for s in (-.5, 0, .5)]); u, v = np.meshgrid(np.linspace(-1.2, 1.2, 60), np.linspace(-.9, .9, 40)); D = (way[None] + side[None] * u.reshape(-1, 1) + np.array([[0, 1, 0]]) * v.reshape(-1, 1)); D /= np.linalg.norm(D, axis=1)[:, None]
            on = lambda x, y: [q for q in dict.fromkeys([x] + [s for s in R[x]['see'] if len(s) != 2 or not s.isdigit() or s == y] + [y]) if q not in off]
            A, B = on(a, b), on(b, a); sa, ca = build(A, R, tris); sb, cb = build(B, R, tris); o = np.repeat(O, len(D), 0); w = np.tile(D, (len(O), 1)); ta, ia = cast(sa, o, w, 400.); tb, ib = cast(sb, o, w, 400.); new = (tb < ta - .5) & (ib >= 0); lost = (ta < tb - .5) & (ia >= 0); out = []
            for tag, sel, own, idx in (('comes', new, cb, ib), ('goes', lost, ca, ia)):
                who = own[idx[sel]]
                for q in np.unique(who):
                    share = 100 * (who == q).sum() / len(o)
                    if share > 1.0: out.append('%s %s %.0f %% (%.0f m)' % (tag, names[q], share, np.median(np.minimum(ta, tb)[sel][who == q])))
            if out: print(slug, a, '>', b, ':', ', '.join(out))

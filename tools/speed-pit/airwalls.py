#!/usr/bin/env python3
"""Invisible walls (0.5.5): solids of a level that stop a shot where nothing is to be seen.
From everywhere somebody stands (marks of a room, 1.5 m up and 3.5 m up) rays go out in all directions, once against the solid boxes (source layer 1, the ones bullets hit) and once
against what is drawn while one stands in that room (its own pieces, its parts, its neighbors). A box that is hit more than GAP before the picture is listed.
  /home/you/miniconda3/envs/pit/bin/python tools/speed-pit/airwalls.py [slug ...] [--room 05] [--gap .4]"""
import sys, json, math, struct, argparse
import numpy as np
from embreex import rtcore_scene as rtcs; from embreex.mesh_construction import TriangleMesh
ROOT = __file__.rsplit('/tools/', 1)[0]; F = ROOT + '/Assets/StreamingAssets/PlayableR23/Pit/Floors/'
ALL = 'on-air lost-and-found death-by-catering dead-air deep-cuts space-bar dead-on-tour heavy-medieval block-party home-sweet-home'.split()


def read(slug):
    raw = open(F + slug + '/geometry.bytes', 'rb').read(); m = json.load(open(F + slug + '/map.json')); n = struct.unpack_from('<ii', raw, 0)[1]; at = 8; out = {}
    for c in range(n):
        mat, flags, visible, nv, ni = struct.unpack_from('<5i', raw, at); at += 20; wide = 18 if m['version'] == 2 else 12
        v = np.frombuffer(raw, '<f4', nv * wide, at).reshape(nv, wide); at += nv * wide * 4; i = np.frombuffer(raw, '<i4', ni, at).reshape(-1, 3); at += ni * 4
        if visible: out[c] = v[:, :3][i]
    return m, out


def box(b):
    c, h = np.array(b['center'], float), np.array(b['size'], float) / 2; P = np.array([[x, y, z] for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)], float) * h
    if 'rotation' in b: x, y, z, w = b['rotation']; q = np.array([x, y, z]); P = P + 2 * np.cross(q, np.cross(q, P) + w * P)
    P += c; I = [(0, 1, 3), (0, 3, 2), (4, 6, 7), (4, 7, 5), (0, 4, 5), (0, 5, 1), (2, 3, 7), (2, 7, 6), (0, 2, 6), (0, 6, 4), (1, 5, 7), (1, 7, 3)]; return P[np.array(I)]


def shots(slug):
    """the triangles a shot hits in place of a box (shotwalls.py), by the number of the box"""
    try: raw = open(F + slug + '/shots.bytes', 'rb').read()
    except OSError: return {}
    n = struct.unpack_from('<II', raw, 0)[1]; at = 8; out = {}
    for _ in range(n):
        k, V, I = struct.unpack_from('<III', raw, at); at += 12; v = np.frombuffer(raw, '<f4', V * 3, at).reshape(-1, 3); at += V * 12; i = np.frombuffer(raw, '<u2', I, at).reshape(-1, 3); at += I * 2; out[k] = v[i]
    return out


def beyond(slug):
    """what the game also draws from a room (PitFloorSolids.Beyond): room -> rooms"""
    import re; t = open(ROOT + '/Assets/Ashfall/Integration/Playable/Speed/Pit/PitFloorSolids.cs').read(); t = t[t.index('string[] Beyond'):]; out = {}
    for line in re.findall(r'"([^"]+)"', t[:t.index('};')]):
        w = line.split()
        if w[0] == slug: out.setdefault(w[1], []).extend(w[3:])
    return out


def scene(T): s = rtcs.EmbreeScene(); TriangleMesh(s, T.astype(np.float32)); return s
def cast(s, O, D, far): r = s.run(O.astype(np.float32), D.astype(np.float32), dists=np.full(len(O), far, np.float32), output=True); return np.where(r['primID'] >= 0, r['tfar'], far), r['primID']


def main():
    a = argparse.ArgumentParser(); a.add_argument('slugs', nargs='*'); a.add_argument('--room'); a.add_argument('--gap', type=float, default=.4); a.add_argument('--share', type=float, default=.0015); a.add_argument('--boxes', action='store_true', help='the plain boxes, as before 0.5.5'); o = a.parse_args()
    n = 900; k = np.arange(n) + .5; y = 1 - 2 * k / n; ph = k * math.pi * (3 - 5 ** .5); r = np.sqrt(1 - y * y); D = np.stack([r * np.cos(ph), y, r * np.sin(ph)], 1); D = D[(D[:, 1] > -.75)]
    for slug in o.slugs or ALL:
        m, tris = read(slug); d = json.load(open(F + slug + '/pit.json')); R = {r['id']: r for r in d['rooms']}; B = [b for b in m['boxes'] if b['sourceLayer'] == 1]; T = {} if o.boxes else shots(slug); T = [T.get(i, None) for i, b in enumerate(m['boxes']) if b['sourceLayer'] == 1]; T = [box(b) if t is None else t for b, t in zip(B, T)]; more = {} if o.boxes else beyond(slug)
        lo = np.array([box(b).min((0, 1)) for b in B]) - .25; hi = np.array([box(b).max((0, 1)) for b in B]) + .25; own = {q: np.any([((lo < np.array(x[3:])) & (hi > np.array(x[:3]))).all(1) for x in r_['boxes'] if x[4] - x[1] > .5] or [np.zeros(len(B), bool)], 0) for q, r_ in R.items()}; free = ~np.any(list(own.values()), 0)
        for id, room in R.items():
            marks = d['marks'].get(id) or {}
            if o.room and id != o.room or not marks: continue
            on = set([id] + room['see'] + more.get(id, [])) | {q for q in R if R[q]['see'] == [id]}; there = np.ones(len(B), bool) if o.boxes else free | np.any([own[q] for q in on if q in own], 0); at_ = np.nonzero(there)[0]
            if not len(at_): continue
            S = scene(np.concatenate([T[j] for j in at_])); OF = np.repeat(at_, [len(T[j]) for j in at_])
            ch = {c for q in [id] + room['see'] + more.get(id, []) for c in R[q]['chunks']} | {c for q in R if R[q]['see'] == [id] for c in R[q]['chunks']}; V = scene(np.concatenate([tris[c] for c in ch if c in tris]))
            P = []
            for nm, p in marks.items():
                if nm.rstrip('0123456789') in ('start', 'foe', 'item', 'cover', 'exit', 'high', 'trigger', 'deck'): P += [(p[0], p[1] + 1.5, p[2]), (p[0], p[1] + 3.2, p[2])]
            if not P: continue
            P = np.array(P); inside = np.zeros(len(P), bool)
            for q in room['boxes']: inside |= ((P > np.array(q[:3]) - .1) & (P < np.array(q[3:]) + .1)).all(1)
            P = P[inside]
            if not len(P): continue
            O = np.repeat(P, len(D), 0); W = np.tile(D, (len(P), 1)); ts, i = cast(S, O, W, 90.); tv, _ = cast(V, O, W, 90.); early = (tv - ts > o.gap) & (ts < 89) & (ts > .05); who = OF[i[early]]; rows = []
            for w in np.unique(who):
                g = (tv - ts)[early][who == w]; share = len(g) / len(O)
                if share >= o.share: b = B[w]; at = (O + W * ts[:, None])[early][who == w]; rows.append((share, b['name'], [round(v, 1) for v in b['center']], [round(v, 1) for v in b['size']], round(float(np.median(g)), 1), [round(v, 1) for v in np.median(at, 0)]))
            print('%s %s: %.1f %% of the rays stop in the air' % (slug, id, 100 * early.mean()))
            for q in sorted(rows, key=lambda q: -q[0])[:9]: print('    %5.2f %% %-16s at %s size %s, %.1f m before the picture, e.g. %s' % (100 * q[0], q[1], q[2], q[3], q[4], q[5]))


main()

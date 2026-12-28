#!/usr/bin/env python3
"""Structure checks for appearance kits: python boss_check.py [kit@SHIPPED|kit ...]   (no GPU, a few seconds)

Compares each kit with the shipped ones: sleeve and leg fit spans, neck base, first-person body setback (a port of
R23PlayerAppearance.WearerChestDepth), what stays visible above the owner's cut, triangles, map sizes, finite data."""
import json, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import avatar_render as AR
SHIPPED = os.path.abspath(os.path.join(HERE, '..', '..', 'Assets', 'StreamingAssets', 'PlayableR23', 'Appearance'))
STAGE = '/home/you/ashfall/campaign/speed/v030/characters/work/kit'
STEP, N = .005, 73


def chest_depth(parts, rear):
    top = np.zeros((3, N)); xs = np.array([-.032, 0, .032]); zs = np.arange(N) * STEP
    for p in parts:
        if p['name'] not in ('Jacket', 'ChestPlate'): continue
        j = p['name'] == 'Jacket'; P = p['pos'].astype(float).copy(); P[:, 1] = (1.2 if j else 1.24) + P[:, 1] * (.55 if j else 1); P[:, 2] += 0 if j else .17
        for a, b, c in P[p['idx']]:
            if min(a[0], b[0], c[0]) > .032 or max(a[0], b[0], c[0]) < -.032: continue
            b = b - a; c = c - a; ar = b[0] * c[2] - b[2] * c[0]
            if abs(ar) < 1e-8: continue
            X, Z = np.meshgrid(xs - a[0], zs - a[2], indexing='ij'); u = (X * c[2] - Z * c[0]) / ar; v = (b[0] * Z - b[2] * X) / ar
            ok = (u >= -1e-5) & (v >= -1e-5) & (u + v <= 1.00001); top = np.where(ok, np.maximum(top, a[1] + u * b[1] + v * c[1]), top)
    cost = 3 * abs(zs - (rear + .055)) + 8 * np.maximum(0, rear + .015 - zs)
    cost = cost + np.where(top == 0, 3, abs(top - 1.415) + 4 * np.maximum(0, top - 1.495) + 2 * np.maximum(0, 1.24 - top)).sum(0)
    s = cost[1:-1] + .22 * (cost[:-2] + cost[2:]); i = int(np.argmin(s)); return ((i + 1) * STEP if s[i] < 8 else rear), s[i], top


def check(spec):
    from PIL import Image
    k, _, w = spec.partition('@'); root = SHIPPED if w == 'SHIPPED' else STAGE
    prof = json.load(open(f'{root}/{k}.json')); parts = AR.read_meshbin(f'{root}/{k}.meshbin'); by = {}
    for p in parts: by.setdefault(p['name'], []).append(p)
    span = lambda n: (min(q['pos'][:, 1].min() for q in by[n]), max(q['pos'][:, 1].max() for q in by[n]))
    d, cost, top = chest_depth(parts, prof['bodyRear']); h = np.concatenate([q['pos'] for q in by['AvatarHead']]); near = h[np.hypot(h[:, 0], h[:, 2]) < .09]
    tris = sum(len(p['idx']) for p in parts); bad = [p['name'] for p in parts if not (np.isfinite(p['pos']).all() and np.isfinite(p['nrm']).all() and p['uv'].min() > -.001 and p['uv'].max() < 1.001)]
    maps = {m[key].split('-', 1)[1][:-4]: Image.open(f'{root}/{m[key]}').size[0] for m in prof['materials'] for key in ('baseColor', 'normal', 'metallicMap', 'occlusion', 'emission') if m.get(key)}
    miss = set(('Jacket', 'ChestPlate', 'Belt', 'AvatarHead', 'LUpperArm', 'RUpperArm', 'LForearm', 'RForearm', 'LThigh', 'RThigh', 'LShin', 'RShin', 'LBoot', 'RBoot')) - set(by)
    print(f"{k:12s} idx {prof['sourceIndex']} tris {tris} eye2sh {prof['eyeToShoulder']:.3f} rear {prof['bodyRear']:.3f} | setback {d:.3f} (cost {cost:.2f}) contour at it {np.round(top[:, int(round(d / STEP))], 3)}")
    print('             ' + ' '.join(f"{n} {span(n)[0]:+.3f}/{span(n)[1]:+.3f}" for n in ('LUpperArm', 'LForearm', 'LThigh', 'LShin', 'LBoot', 'Belt', 'Jacket') if n in by), f"neck {near[:, 1].min():.3f} head top {h[:, 1].max():.3f} width {np.ptp(h[:, 0]):.3f}")
    print('             maps', maps, 'missing', miss or 'none', 'bad', bad or 'none', flush=True)


if __name__ == '__main__':
    for s in sys.argv[1:] or ['oxblood_ace@SHIPPED', 'volt_mohawk@SHIPPED', 'riot', 'splitlip', 'vandal', 'headliner']: check(s)

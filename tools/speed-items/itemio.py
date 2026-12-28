"""Warp Speed item meshes: read/write the game's consumable/supply format and render previews.

Format (R23VRConsumables.Asset.Build): int32 magic 0x52323343, int32 part count; per part: int32 name length, utf8 name,
int32 nv, nt, material index, preparation (0 body, 1 Cap = hidden once opened, 2 PeeledFruit = shown once opened);
nv x (pos xyz, normal xyz) float32 in Unity model space (left-handed, metres); nt int32 indices (clockwise front faces).
Manifest json: materials [{color rgba, metallic, roughness}], anchor, heldOffset (+ supplies: glyph, glyphPosition, glyphSize).
Run with /home/you/miniconda3/envs/gunskins/bin/python.
"""
import json, os, struct, sys
import numpy as np

GUNSKINS = '/home/you/ashfall/tools/gunskins'
if GUNSKINS not in sys.path: sys.path.insert(0, GUNSKINS)
from fine import kit, view  # noqa: E402

SPEED = '/home/you/ashfall/speed'
STREAM = SPEED + '/Assets/StreamingAssets/PlayableR23/'
CONS = STREAM + 'Consumables/'
SUP = CONS + 'Supplies/'
MAGIC = 0x52323343


class Part:
    def __init__(self, name, P, N, T, mi, prep=0):
        self.name = name; self.P = np.asarray(P, float); self.N = np.asarray(N, float); self.T = np.asarray(T, np.int64).reshape(-1, 3)
        self.mi = int(mi); self.prep = int(prep)


def read_item(path_noext):
    man = json.load(open(path_noext + '.json')); b = open(path_noext + '.meshbin', 'rb').read()
    magic, count = struct.unpack_from('<iI', b, 0); assert magic == MAGIC, path_noext
    off = 8; parts = []
    for _ in range(count):
        ln, = struct.unpack_from('<i', b, off); off += 4; name = b[off:off + ln].decode(); off += ln
        nv, nt, mi, prep = struct.unpack_from('<iiii', b, off); off += 16
        d = np.frombuffer(b, '<f4', nv * 6, off).reshape(nv, 6); off += nv * 24
        T = np.frombuffer(b, '<i4', nt, off); off += nt * 4
        parts.append(Part(name, d[:, :3], d[:, 3:], T, mi, prep))
    assert off == len(b)
    return man, parts


def write_item(path_noext, man, parts):
    out = [struct.pack('<iI', MAGIC, len(parts))]
    for p in parts:
        nb = p.name.encode(); T = p.T.reshape(-1)
        assert len(p.P) >= 3 and len(T) >= 3 and T.min() >= 0 and T.max() < len(p.P) and 0 <= p.mi < len(man['materials']), p.name
        out.append(struct.pack('<i', len(nb)) + nb + struct.pack('<iiii', len(p.P), len(T), p.mi, p.prep))
        out.append(np.hstack([p.P, p.N]).astype('<f4').tobytes()); out.append(T.astype('<i4').tobytes())
    tmp = path_noext + '.meshbin.tmp'; open(tmp, 'wb').write(b''.join(out)); os.replace(tmp, path_noext + '.meshbin')
    tmp = path_noext + '.json.tmp'; open(tmp, 'w', newline='\n').write(json.dumps(man, indent=2) + '\n'); os.replace(tmp, path_noext + '.json')


def charts_of(man, parts, show_prep=(0, 1), offset=(0, 0, 0)):
    """Flat-colour charts (material name 'm<i>') + colour dict for view.render."""
    charts = []; colors = {}
    for i, m in enumerate(man['materials']):
        c = np.asarray(m['color'][:3], float); colors['m%d' % i] = tuple(c)
    for k, p in enumerate(parts):
        if p.prep not in show_prep: continue
        ch = kit.Chart(p.name, p.P + np.asarray(offset, float), p.N, np.zeros((len(p.P), 2)), p.T, 'p%d' % k, 'm%d' % p.mi, 'item')
        charts.append(ch)
    return charts, colors


def bounds(parts, preps=(0, 1)):
    P = np.vstack([p.P for p in parts if p.prep in preps]); return P.min(0), P.max(0)


def render(charts, colors, eye, target, size=(600, 600), fov=30, bg=(.36, .38, .42), cull=False, up=(0, 1, 0)):
    return view.render(charts, eye, target, size=size, fov=fov, background=bg, colors=colors, cull=cull, up=up)

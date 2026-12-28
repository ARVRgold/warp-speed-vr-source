#!/usr/bin/env python3
"""Do two builds of a map play the same? compare_play.py <old folder> <new folder>
Compares gameplay.json (all but plantMotion), environment.json, the invisible boxes and the collision triangles. Exit 1 when anything differs."""
import json, os, sys
import numpy as np
sys.path.insert(0, os.path.expanduser("~/ashfall/tools/mapforge"))
from mapforge.mapdata import MapData
old, new = sys.argv[1:3]; bad = 0
def say(name, same, more=""):
    global bad; bad += not same; print("%-28s %s %s" % (name, "same" if same else "DIFFERENT", more))
A, B = (json.load(open(os.path.join(f, "gameplay.json"))) for f in (old, new))
for k in sorted((set(A) | set(B)) - {"plantMotion"}): say("gameplay " + k, A.get(k) == B.get(k))
A, B = (json.load(open(os.path.join(f, "environment.json"))) for f in (old, new)); say("environment", A == B)
A, B = (json.load(open(os.path.join(f, "map.json"))) for f in (old, new)); say("boxes", A["boxes"] == B["boxes"], "%d / %d" % (len(A["boxes"]), len(B["boxes"])))
def solid(f):
    T = MapData(f).collision_bvh().tris.reshape(-1, 3, 3)
    k = np.round(np.asarray(T, float) * 1000).astype(np.int64); o = np.array([t[np.lexsort(t.T[::-1])] for t in k]).reshape(len(k), 9); return o[np.lexsort(o.T[::-1])]
A, B = solid(old), solid(new); same = A.shape == B.shape and (np.abs(A - B) <= 1).all(); say("collision triangles", same, "%d / %d" % (len(A), len(B)))
if not same:
    a, b = {tuple(q) for q in A}, {tuple(q) for q in B}; print("   only old %d, only new %d" % (len(a - b), len(b - a))); print("   e.g.", [np.round(np.array(q).reshape(3, 3).mean(0) / 1000, 2).tolist() for q in list(a - b)[:4]], [np.round(np.array(q).reshape(3, 3).mean(0) / 1000, 2).tolist() for q in list(b - a)[:4]])
sys.exit(1 if bad else 0)

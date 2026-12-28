#!/usr/bin/env python3
"""How often the computer rivals run into each moving hazard, averaged over many races, without Unity.

    python3 rival_sim.py underpass [static ...] [--races 300] [--policy 0|1] [--built]

policy 0 = the rivals of 0.3.0 b5, 1 = the finishing pass (policy_new.inc, the same rules as SkyjackRacers.Hazards.cs).
Reads the installed track.json (--built: the one in ../build). Single races scatter a lot: trust 200 races or more.
"""
import json
import os
import subprocess
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
import trackkit as tk  # noqa: E402

RECORD = {"tape-deck": 1, "ghost-train": 1, "underpass": 2, "scrapheap": 2, "static": 2, "sunken-cost": 3, "conga-line": 3, "knight-shift": 3}
HEAD = {"ghost-train": 0, "static": 1, "knight-shift": 2}             # third track of a record: its headliner starts too (SkyjackCourses.All)
ADAPT, CRAFT, KIND = {1: 0.85, 2: 0.60, 3: 0.35}, {1: 0.55, 2: 0.8, 3: 1.0}, {"capsule": 0, "box": 1, "disc": 2}


def write(slug, data, path):
    P, T, L, _ = tk.resample(np.array(data["line"]).reshape(-1, 3)); rec = RECORD[slug]; o = []
    f = lambda q: " ".join("%.6g" % float(x) for x in q)  # noqa: E731
    o.append("head " + f([L, data["bpm"], data["par"], ADAPT[rec], CRAFT[rec]]) + " %d %d" % (round(5.4 / (240 / data["bpm"])), HEAD.get(slug, -1)))
    o += ["p " + f([*a, *b]) for a, b in zip(P, T)] + ["radius " + f([r["from"], r["to"], r["r"]]) for r in data["radius"]] + ["warp " + f([r["from"], r["to"]]) for r in data["warps"]]
    o += ["wall " + f([w["from"], w["to"], w["r"], w["x0"], w["x1"], w["y0"], w["y1"]]) for w in data["walls"]] + ["gold " + f([g["s"], g["lat"], g["vert"], 0]) for g in data["golds"]]
    row, last = -1, -1e9
    for q in data["pedals"]:
        row += abs(q["s"] - last) > 12; last = q["s"]; o.append("pedal " + f([q["s"], q["lat"], q["vert"], row]))
    for h in data["hazards"]:
        o.append("site " + f([h["s"], h["reach"]]) + " " + h["name"])
        for p in h["parts"]:
            w = p.get("window") or [0, 0]; o.append("part %d " % tk.MOVES.index(p["move"]) + f([*p["pivot"], *p["axis"], *p["slide"], *p["rot"], p["phase"], max(0.25, p["period"]), p["a0"], p["a1"], p["d0"], p["d1"], w[0], max(w[1], 0.01) if p.get("window") else 0]))
            o += ["way " + f(q) for q in np.array(p.get("path") or []).reshape(-1, 3)]
            o += ["shape %d " % KIND[s["kind"]] + f([*(s.get("a") or [0, 0, 0]), *(s.get("b") or [0, 0, 0]), s.get("r", 1), s.get("h", 0.5), s.get("hub", 0), s.get("gap", 0)]) for s in p["shapes"]]
    open(path, "w").write("\n".join(o) + "\n")


def run(slug, races=300, policy=0, built=False, data=None, seed=7):
    tmp = os.path.join(tk.STAGE, "rivals"); os.makedirs(tmp, exist_ok=True); exe = os.path.join(tmp, "rival_sim"); src = [os.path.join(HERE, q) for q in ("rival_sim.cpp", "policy_new.inc")]
    if not os.path.exists(exe) or os.path.getmtime(exe) < max(map(os.path.getmtime, src)):
        subprocess.check_call(["g++", "-O3", "-march=native", "-o", exe, src[0]])
    if data is None:
        data = json.load(open(os.path.join(tk.STAGE, slug, "forge-track-" + slug, "track.json") if built else os.path.join(tk.TRACKS, slug, "track.json")))
    path = os.path.join(tmp, slug + ".txt"); write(slug, data, path)
    return subprocess.run([exe, path, str(races), str(policy), str(seed)], capture_output=True, text=True, check=True).stdout


if __name__ == "__main__":
    a = sys.argv[1:]; opt = lambda n, d: int(a[a.index(n) + 1]) if n in a else d  # noqa: E731
    skip = {a.index(n) + 1 for n in ("--races", "--policy", "--seed") if n in a}; slugs = [q for i, q in enumerate(a) if not q.startswith("--") and i not in skip] or list(RECORD)
    for s in slugs:
        print("%s, policy %d: " % (s, opt("--policy", 0)) + run(s, opt("--races", 300), opt("--policy", 0), "--built" in a, seed=opt("--seed", 7)))

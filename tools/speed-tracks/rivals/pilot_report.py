"""Reads track-smoke reports: hits per rival and race, hits at each hazard, and the pilots' laps with the medals that follow from them.
    python3 pilot_report.py <folder with report.txt> [more folders]        (folders given together are pooled)
Medal rule: gold = the strong pilot's best lap (mean over runs without a respawn) minus 1 %, silver = 1.12 x gold, bronze = 1.25 x gold; race gold = strong race plus 2 %."""
import collections
import os
import re
import sys

runs = collections.defaultdict(lambda: collections.defaultdict(list))
for d in sys.argv[1:]:
    for line in open(os.path.join(d, "report.txt"), errors="ignore"):
        m = re.match(r"(\S+) pilot (\d+) m/s: complete=(\w+) place=(\d+) seconds=([\d.]+) laps=([\d.,]+) respawns=(\d+)", line)
        if m:
            laps = [float(q) for q in m[6].split(",") if q]; sites = re.findall(r"([A-Z][A-Z' ]*?@\d+) you=(\d+) rivals=(\d+)", line); riv = [int(q) for q in re.findall(r"[A-Z]+ (?:unfinished|[\d.]+) bonks (\d+)", line)]
            runs[m[1]][int(m[2])].append(dict(sec=float(m[5]), laps=laps, sites=[(a.strip(), int(c)) for a, b, c in sites], rivals=riv, place=int(m[4]), respawns=int(m[7]), ok=m[3] == "True"))
mean = lambda q: sum(q) / max(len(q), 1)  # noqa: E731
for slug, by in runs.items():
    every = [r for k in by.values() for r in k]; hits = [h for r in every for h in r["rivals"]]; sites = collections.defaultdict(list)
    for r in every:
        for a, c in r["sites"]:
            sites[a].append(c)
    best = {v: [min(r["laps"]) for r in k if r["laps"] and not r["respawns"]] for v, k in by.items()}; gold = mean(best.get(50, [0])) * 0.99; race = mean([r["sec"] for r in by.get(50, []) if not r["respawns"]]) * 1.02
    print("== %s: %d races, all finished %s, respawns %d" % (slug, len(every), all(r["ok"] for r in every), sum(r["respawns"] for r in every)))
    print("   hits per rival and race: mean %.1f, worst single rival %d" % (mean(hits), max(hits or [0]))); print("   worst sites (hits a race, all rivals together):", ", ".join("%s %.1f (most %d)" % (a, mean(c), max(c)) for a, c in sorted(sites.items(), key=lambda q: -mean(q[1]))[:4]))
    print("   best laps:", "; ".join("%d m/s %s" % (v, " ".join("%.1f" % q for q in b)) for v, b in sorted(best.items())), "| medals %.1f / %.1f / %.1f, race gold %.1f" % (gold * 1.25, gold * 1.12, gold, race))

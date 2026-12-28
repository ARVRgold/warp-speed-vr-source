#!/usr/bin/env bash
# Offline bot test of an installed or staged forge map, with the game's own bot code (no Unity, no lock).
#   tools/speed-maps/bots.sh <map folder> <out folder> [bots 8] [minutes 4] [seed 1] [options jet|nojet]
# Solid boxes become triangles first (the simulator reads meshes only). A "closeQuarters" block in gameplay.json is honored.
set -euo pipefail
map="$(cd "$1" && pwd)"; mkdir -p "$2"; out="$(cd "$2" && pwd)"; bots="${3:-8}"; minutes="${4:-4}"; seed="${5:-1}"; opt="${6:-jet}"
sim=/home/you/ashfall/campaign/speed/fun/sim
rm -rf "$out/simmap"; /home/you/miniconda3/envs/gunskins/bin/python /home/you/ashfall/campaign/speed/maps/spillway/sim/make_simmap.py "$map" "$out/simmap" > "$out/simmap.txt"
grid=$(python3 - "$map/gameplay.json" <<'P'
import json,sys
c=json.load(open(sys.argv[1])).get("closeQuarters") or {}
s=""
if c.get("cell",0)>0:
    s=",cell=%g"%max(2.5,c["cell"])
    if c.get("origin"): s+=",origin="+"/".join("%g"%v for v in c["origin"])
print(s)
P
)
timeout 900 systemd-run --user --scope -q -p MemoryMax=4G -p MemorySwapMax=0 "$sim/run.sh" tour "$out/simmap" "$bots" "$minutes" "$seed" "$out" "$opt$grid" | tee "$out/tour-$seed.txt" | tail -25
rm -rf "$out/simmap"

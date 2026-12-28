#!/usr/bin/env bash
# THE PIT alone, whole floors in the built desktop game (tools/speed-pit/pit-mp.sh makes it with PIT_BUILD=1), faster than real time, several side by side. Silent.
#   tools/speed-pit/pit-solo.sh <name> "<slug:from:to:level[:brolly+gun:px4]>[ more args]" ["<another floor>" ...]
# Results: campaign/speed/pit/play/<name>/<n>/ (log, pictures) and rooms.txt: every room with its time, what it cost and who cost it. PIT_SIDE=2 runs at once, PIT_REAL=900 real seconds each at most.
set -euo pipefail
here=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../.." && pwd); name=${1:?name}; shift; out=/home/you/ashfall/campaign/speed/pit/play/$name; mkdir -p "$out"; cd "$here"
exe=${PIT_EXE:-${SPEED_TESTCOPY:-/home/you/ashfall/speed-testcopy}-desktop/SPEED.x86_64}; test -x "$exe"; n=0
for floor in "$@"; do
  n=$((n + 1)); while [ "$(jobs -rp | wc -l)" -ge "${PIT_SIDE:-2}" ]; do sleep 2; done; mkdir -p "$out/$n"
  ENCORE_MP_EXE=$exe tools/encore-mp.sh --no-build --mode solo --routine pit --timeout "${PIT_REAL:-900}" --width 960 --height 540 --fps 0 --extra-args "-ashfallNetBotPitFast 48 -ashfallNetBotPit $floor" "$out/$n" > "$out/$n/run.txt" 2>&1 &
  sleep 12
done
wait || true
python3 tools/speed-pit/pit-solo-report.py "$out" "$@"

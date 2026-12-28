#!/usr/bin/env bash
# Does every map, track and night load and play in a built game? The performance tour (Diagnostics/R30PerfTour.cs) on the desktop test player.
#   tools/desktop-perf.sh <output dir> [all|maps|tracks|<map id>,track:<id>,night:<map id>] [seconds per stop]
# Plays the newest release in deliverables/desktop, or SPEED_PERF_EXE=<a finished desktop build>, or the player tools/encore-mp.sh builds. Frame rates here are the PC's: the headset's come from tools/quest-perf.sh.
set -euo pipefail
[ "${ASHFALL_SILENT:-}" = 1 ] || exec "$(dirname -- "$(readlink -f -- "${BASH_SOURCE[0]}")")/silent.sh" "$(readlink -f -- "${BASH_SOURCE[0]}")" "$@"
project=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd); newest=$(ls -d "$project"/deliverables/desktop/*/SPEED.x86_64 2>/dev/null | sort -V | tail -1 || true); exe=${SPEED_PERF_EXE:-${newest:-$project/deliverables/desktop-encore-mp/SPEED.x86_64}}
size=${SPEED_PERF_SIZE:-960x540}; out=${1:?output dir}; list=${2:-all}; secs=${3:-8}; mkdir -p "$out"; log=$out/player.log; rm -f "$log"
[ "$(pactl list short sinks | awk '{print $2}')" = ashfall_test_null ] || { echo "desktop-perf: a real sound output is reachable; not launching" >&2; exit 97; }
[ -x "$exe" ] || { echo "desktop-perf: no player at $exe (tools/encore-mp.sh --build)" >&2; exit 1; }
# waits for room like tools/encore-mp.sh: on a full graphics card the driver moves the textures of a running game into main memory (1.7 GB each) and the memory guard stops somebody
exec 6>/home/you/ashfall/game-start.lock; flock -w 900 6 || true
for _ in $(seq 180); do card=$(nvidia-smi --query-gpu=memory.free --format=csv,noheader,nounits 2>/dev/null | head -1); ram=$(awk '/MemAvailable/{print int($2/1024)}' /proc/meminfo); [ "${card:-99999}" -ge 3600 ] && [ "$ram" -ge 4100 ] && break; sleep 5; done
( exec sleep 25 ) >/dev/null 2>&1 </dev/null &   # keeps the turn while the game takes its memory
exec 6>&-
XDG_CONFIG_HOME=$out/home "$exe" -screen-fullscreen 0 -screen-width "${size%x*}" -screen-height "${size#*x}" -logFile "$log" -ashfallPerfTour "$list" -ashfallPerfSeconds "$secs" ${SPEED_PERF_ARGS:-} > "$out/stdout.log" 2>&1 & pid=$!
trap 'kill "$pid" 2>/dev/null || true; wait "$pid" 2>/dev/null || true' EXIT
for _ in $(seq 2700); do
  sleep 1; kill -0 "$pid" 2>/dev/null || { echo "desktop-perf: the game stopped" >&2; break; }
  grep -aqE 'PERFTOUR (COMPLETE|FAILED)' "$log" 2>/dev/null && break
done
grep -a '^PERFTOUR' "$log" | tee "$out/tour.txt" | grep -v ' MORE '
{ grep -a "Exception" "$log" | grep -v "SearchDatabase\|UnityOpenXR\|ExtractStringFromExceptionInternal" || true; } | sort | uniq -c | head -8 | tee "$out/exceptions.txt"   # none is good news, not an error
python3 - "$out" <<'PY'
import sys
out = sys.argv[1]; rows = [l for l in open(out + '/tour.txt', errors='replace') if 'RESULT' in l]
bad = [l for l in rows if 'FAILED' in l]; done = any('COMPLETE' in l for l in open(out + '/tour.txt', errors='replace')); threw = open(out + '/exceptions.txt').read().strip()
print(f"{'PASS' if rows and done and not bad and not threw else 'FAIL'} {len(rows)} stops, {len(bad)} failed, {'finished' if done else 'NOT finished'}")
PY

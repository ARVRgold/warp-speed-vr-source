#!/usr/bin/env bash
# Films shots of the trailer in the test copy, silently, one Unity run for all the ids given.
#   tools/speed-trailer/render.sh <id> [<id> ...]      or: all, or a group prefix ending in *
# Clips land in deliverables/trailer/clips/<id>.mp4 (+ .log.txt), logs in deliverables/trailer/logs.
# First, once after every change of the game or of V030Trailer*.cs:  tools/testcopy.sh bless <check name>
set -euo pipefail
main=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../.." && pwd)
out=$main/deliverables/trailer; stamp=$(date +%m%d_%H%M%S); run=$out/logs/$stamp; mkdir -p "$run" "$out/clips"
python3 "$main/tools/speed-trailer/shots.py" "$run/shots.json" "$@"
[ "$(df --output=avail -BG "$out" | tail -1 | tr -dc 0-9)" -ge 5 ] || { echo "less than 5 GB free: stop"; exit 1; }
gcc -O2 -shared -fPIC -o "$out/logs/clock.so" "$main/tools/speed-trailer/clock.c" -ldl -lpthread
# A hung Unity would keep the shared lock: when nothing in the run's folder has changed for four minutes, end this run's Unity (and only it).
( while sleep 20; do
    [ -e "$run/unity.log" ] || continue
    last=$(find "$run" -maxdepth 1 -type f -printf '%T@\n' | sort -n | tail -1 | cut -d. -f1)
    [ $(( $(date +%s) - last )) -gt 240 ] && { echo "watchdog: nothing for four minutes, stopping" >> "$run/run.txt"; pkill -KILL -f -- "^/[^ ]*Editor/Unity .*-trailerOut $run " ; exit; }
  done ) & watch=$!
trap 'kill $watch 2>/dev/null || true' EXIT
set +e
LD_PRELOAD="$out/logs/clock.so" timeout 7000 "$main/tools/testcopy.sh" run timeout "${TRAILER_LIMIT:-1200}" tools/unity.sh -force-glcore -buildTarget Android \
  -executeMethod Ashfall.Editor.Playable.V030Trailer.Run -trailerShots "$run/shots.json" -trailerOut "$run" -logFile "$run/unity.log" > "$run/run.txt" 2>&1
status=$?
set -e
rm -rf "$run/progress-root"
for f in "$run"/*.mp4 "$run"/*.log.txt; do [ -e "$f" ] && mv -f "$f" "$out/clips/"; done
gzip -qf "$run/unity.log" 2>/dev/null || true
cat "$run/run.txt" | grep watchdog || true
cat "$run/result.txt" 2>/dev/null || echo "no result: see $run"
echo "exit $status  $run"
exit $status

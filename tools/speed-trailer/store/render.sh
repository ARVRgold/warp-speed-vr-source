#!/usr/bin/env bash
# Films shots of the trailer in the test copy, silently, one Unity run for all the ids given.
#   tools/speed-trailer/store/render.sh <id> [<id> ...]      or: all, or a group prefix ending in *      (copy of the 0.3.0 tool for THE PIT)
#   FILM=Run render.sh ... films races, arenas and the street with the 0.3.0 camera (ids of shots_old in shots.py); without it THE PIT (RunPit).
# Clips land in deliverables/trailer-055/clips/<id>.mp4 (+ .log.txt), logs in deliverables/trailer-055/logs.
# First, once after every change of the game or of V0*Trailer*.cs:  tools/testcopy.sh bless <check name> --mode editor
set -euo pipefail
main=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../../.." && pwd)
out=$main/deliverables/trailer-055; stamp=$(date +%m%d_%H%M%S); run=$out/logs/$stamp; mkdir -p "$run" "$out/clips"
python3 "$main/tools/speed-trailer/store/shots.py" "$run/shots.json" "$@"
[ "$(df --output=avail -BG "$out" | tail -1 | tr -dc 0-9)" -ge 5 ] || { echo "less than 5 GB free: stop"; exit 1; }
gcc -O2 -shared -fPIC -o "$out/logs/clock.so" "$main/tools/speed-trailer/store/clock.c" -ldl -lpthread
# A hung Unity would keep the shared lock: when nothing in the run's folder has changed for four minutes, end this run's Unity (and only it).
( while sleep 3; do
    [ -e "$run/unity.log" ] || continue
    # Other lanes' games grow while this one runs (Dec 24, 06:10: the kernel ended a Unity). Stop this run, and only it, before memory is gone.
    [ "$(awk '/MemAvailable/{print int($2/1024)}' /proc/meminfo)" -lt 1500 ] && { echo "watchdog: less than 1.5 GB of memory left, stopping this run" >> "$run/watchdog.txt"; pkill -TERM -f -- "^/[^ ]*Editor/Unity .*-trailerOut $run " ; exit; }
    last=$(find "$run" -maxdepth 1 -type f -printf '%T@\n' | sort -n | tail -1 | cut -d. -f1)
    [ $(( $(date +%s) - last )) -gt 240 ] && { echo "watchdog: nothing for four minutes, stopping" >> "$run/watchdog.txt"; pkill -KILL -f -- "^/[^ ]*Editor/Unity .*-trailerOut $run " ; exit; }
  done ) & watch=$!
trap 'kill $watch 2>/dev/null || true' EXIT
export SPEED_UNITY_MAX=${SPEED_UNITY_MAX:-13G} SPEED_UNITY_FREE=${SPEED_UNITY_FREE:-9}
set +e
# Memory: other lanes use the same machine. Into the queue at once; when it is our turn, wait for memory at most three minutes, else give the turn back and queue again.
need=${TRAILER_FREE:-12}
for try in $(seq 40); do
  LD_PRELOAD="$out/logs/clock.so" timeout 7000 "$main/tools/testcopy.sh" run bash -c 'for i in $(seq 60); do [ "$(awk "/MemAvailable/{print int(\$2/1048576)}" /proc/meminfo)" -ge "$0" ] && exec "$@"; sleep 3; done; exit 75' "$need" timeout "${TRAILER_LIMIT:-1200}" tools/unity.sh -force-glcore -buildTarget Android \
    -executeMethod Ashfall.Editor.Playable.V030Trailer.${FILM:-RunPit} -trailerShots "$run/shots.json" -trailerOut "$run" -logFile "$run/unity.log" > "$run/run.txt" 2>&1
  status=$?
  [ $status = 75 ] || break
  sleep 15
done
set -e
rm -rf "$run/progress-root"
grep -aE "error CS|Exception|Shader error" "$run/unity.log" 2>/dev/null | sort | uniq -c | sort -rn | head -12 || true
for f in "$run"/*.mp4; do  # a run that was stopped leaves its last film without an end: not a clip
  [ -e "$f" ] || continue; b=${f%.mp4}
  if ffprobe -v error "$f" 2>/dev/null; then mv -f "$f" "$b.log.txt" "$out/clips/"; else echo "broken: $(basename "$f")"; rm -f "$f" "$b.log.txt"; fi
done
gzip -qf "$run/unity.log" 2>/dev/null || true
cat "$run/watchdog.txt" 2>/dev/null || true
cat "$run/result.txt" 2>/dev/null || echo "no result: see $run"
echo "exit $status  $run"
exit $status

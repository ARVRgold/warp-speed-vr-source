#!/usr/bin/env bash
# Still pictures of the running game for the store, silently, in the test copy (V055StoreShots.cs).
#   tools/speed-store/shots.sh <run name> <every n-th frame> <width> <id>...     ids of shots.py; FILM=Run for races and arenas (their ids are in the same file)
# Pictures: /tmp/store/shots/<run name>/<id>.<frame>.png, with <id>.log.txt (where everything stood) and result.txt. Before: tools/testcopy.sh bless <new name> --mode editor
set -uo pipefail
main=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../.." && pwd); export SPEED_TESTCOPY=${SPEED_TESTCOPY:-/home/you/ashfall/speed-testcopy3}
run=/tmp/store/shots/$1; every=$2; wide=$3; shift 3; mkdir -p "$run"; export SKIP=$every
/home/you/miniconda3/envs/pit/bin/python "$main/tools/speed-store/shots.py" "$run/shots.json" "$@" || exit 1
gcc -O2 -shared -fPIC -o "$run/clock.so" "$main/tools/speed-trailer/pit/clock.c" -ldl -lpthread
( while sleep 4; do   # a hung editor would keep the queue closed: end this run's own Unity, and only it
    [ -e "$run/unity.log" ] || continue
    [ "$(awk '/MemAvailable/{print int($2/1024)}' /proc/meminfo)" -lt 1500 ] && { echo "watchdog: memory" >> "$run/watchdog.txt"; pkill -TERM -f -- "^/[^ ]*Editor/Unity .*-trailerOut $run " ; exit; }
    last=$(find "$run" -maxdepth 1 -type f -printf '%T@\n' | sort -n | tail -1 | cut -d. -f1)
    [ $(( $(date +%s) - last )) -gt 240 ] && { echo "watchdog: nothing for four minutes" >> "$run/watchdog.txt"; pkill -KILL -f -- "^/[^ ]*Editor/Unity .*-trailerOut $run " ; exit; }
  done ) & watch=$!
trap 'kill $watch 2>/dev/null || true' EXIT
export SPEED_UNITY_MAX=${SPEED_UNITY_MAX:-13G} SPEED_UNITY_FREE=${SPEED_UNITY_FREE:-9}
for try in $(seq 40); do
  LD_PRELOAD="$run/clock.so" timeout 7000 "$main/tools/testcopy.sh" run bash -c 'for i in $(seq 60); do [ "$(awk "/MemAvailable/{print int(\$2/1048576)}" /proc/meminfo)" -ge "$0" ] && exec "$@"; sleep 3; done; exit 75' "${TRAILER_FREE:-11}" timeout "${TRAILER_LIMIT:-1500}" tools/unity.sh -force-glcore -buildTarget Android \
    -executeMethod Ashfall.Editor.Playable.V030Trailer.RunStore -storeFilm "${FILM:-RunPit}" -storeEvery "$every" -storeWide "$wide" -trailerShots "$run/shots.json" -trailerOut "$run" -logFile "$run/unity.log" > "$run/run.txt" 2>&1
  status=$?; [ $status = 75 ] || break; sleep 15
done
rm -rf "$run/progress-root"; rm -f "$run"/*.mp4
grep -aE "error CS|Exception|Shader error" "$run/unity.log" 2>/dev/null | sort | uniq -c | sort -rn | head -8
cat "$run/watchdog.txt" "$run/result.txt" 2>/dev/null; echo "exit $status $run $(ls "$run"/*.png 2>/dev/null | wc -l) pictures"

#!/usr/bin/env bash
set -euo pipefail
ulimit -c 0
project=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)
editor=${SPEED_UNITY:-/home/you/Unity/Hub/Editor/6000.6.8f1/Editor/Unity}
lock=$project/build.lock          # one Unity per project copy (tools/testcopy.sh has its own)
# Network: none (ASHFALL_OFFLINE). Sound: Unity ignores PULSE_SINK and opens the default output by name, so it runs inside tools/silent.sh, which has no real outputs.
export LIBGL_ALWAYS_SOFTWARE=${LIBGL_ALWAYS_SOFTWARE:-true}
export GALLIUM_DRIVER=${GALLIUM_DRIVER:-llvmpipe}
export LP_NUM_THREADS=${LP_NUM_THREADS:-4}
cd "$project"
mkdir -p deliverables
# Memory: several agents start editors on this 30 GB machine without swap, and on Dec 22 it froze. So starts take turns, each waits
# until SPEED_UNITY_FREE GB are free and holds the turn while the editor grows, and no editor may use more than SPEED_UNITY_MAX.
gate=${SPEED_GATE:-/tmp/speed-unity-start.lock}
exec 3>"$lock"; flock 3
exec 5>"$gate"; flock 5
card=3200; case " $* " in *" -nographics "*) card=0 ;; esac    # an editor that draws needs 2 to 3 GB of the graphics card (a full card crashed one on Dec 25)
for i in $(seq 240); do [ "$(awk '/MemAvailable/{print int($2/1048576)}' /proc/meminfo)" -ge "${SPEED_UNITY_FREE:-9}" ] && [ "$(nvidia-smi --query-gpu=memory.free --format=csv,noheader,nounits 2>/dev/null | head -1 | grep . || echo 99999)" -ge "$card" ] && break; sleep 5; done
( exec 3>&-; exec sleep 50 ) >/dev/null 2>&1 </dev/null &      # keeps the turn (descriptor 5) while the new editor takes its memory
exec 5>&-
exec systemd-run --user --scope --quiet --collect -p MemoryMax="${SPEED_UNITY_MAX:-13G}" -p MemorySwapMax=0 \
  env ASHFALL_OFFLINE=1 "$project/tools/silent.sh" "$editor" -batchmode -job-worker-count 4 -projectPath "$project" "$@"

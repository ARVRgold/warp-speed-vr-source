#!/usr/bin/env bash
# THE PIT in the real game (Speed/Pit/PitSmoke.cs): a simulated headset plays the real loop, in a test copy of the project, silent.
#   tools/speed-pit/play.sh <name> "tour; floor slug=lost-and-found from=0 to=3"      results: campaign/speed/pit/play/<name>/report.txt and pictures
# Runs the last blessed code (tools/testcopy.sh bless pit) unless PIT_BLESS=1, which blesses the current code first.
set -euo pipefail
here=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../.." && pwd); name=${1:?name}; jobs=${2:?jobs}; out=/home/you/ashfall/campaign/speed/pit/play/$name; mkdir -p "$out"; cd "$here"
python3 tools/speed-pit/pit_index.py >/dev/null
if [ "${PIT_BLESS:-0}" = 1 ]; then # someone else may save a file during the check, or be in the middle of an edit: then try again
  for try in 1 2 3 4 5; do said=$(tools/testcopy.sh bless "pit-$(date +%d%H%M%S)-$$-$try" --mode editor 2>&1 || true); if ! grep -q "NOT blessed" <<< "$said"; then break; fi; if grep -q INCONCLUSIVE <<< "$said"; then sleep 3; else sleep 25; fi; done
  tail -5 <<< "$said"; if grep -q "NOT blessed" <<< "$said"; then grep -E "error CS" <<< "$said" | head -20 || true; exit 3; fi
fi
export SPEED_UNITY_MAX=${SPEED_UNITY_MAX:-13G} SPEED_UNITY_FREE=${SPEED_UNITY_FREE:-9}
code=0; tools/testcopy.sh run tools/unity.sh -force-glcore -buildTarget Android -executeMethod Ashfall.Editor.Playable.PitPlayRun.Run -pitPlay "$jobs" -pitOut "$out" -logFile "$out/unity.log" || code=$?
if [ -f "$out/report.txt" ]; then cat "$out/report.txt"; fi; grep -aE "error CS|Exception|Shader error" "$out/unity.log" | sort | uniq -c | head -12 || true; exit $code

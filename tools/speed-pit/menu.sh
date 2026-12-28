#!/usr/bin/env bash
# THE PIT's menu pages (Editor/Playable/V040PitMenuCapture.cs): pictures and checks, in the second test copy, silent.
#   tools/speed-pit/menu.sh <name> [empty,half,full,done,pause,room,party,old | game]      results: campaign/speed/pit/menu/<name>/
# Runs the last blessed code unless PIT_BLESS=1.
set -euo pipefail
here=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../.." && pwd); name=${1:?name}; parts=${2:-}; out=/home/you/ashfall/campaign/speed/pit/menu/$name; mkdir -p "$out"; cd "$here"; export SPEED_TESTCOPY=${SPEED_TESTCOPY:-/home/you/ashfall/speed-testcopy2}
if [ "${PIT_BLESS:-0}" = 1 ]; then
  for try in 1 2 3 4 5; do said=$(tools/testcopy.sh bless "menu-$(date +%d%H%M%S)-$$-$try" --mode editor 2>&1 || true); if ! grep -q "NOT blessed" <<< "$said"; then break; fi; if grep -q INCONCLUSIVE <<< "$said"; then sleep 3; else sleep 25; fi; done
  tail -3 <<< "$said"; if grep -q "NOT blessed" <<< "$said"; then grep -E "error CS" <<< "$said" | head -20 || true; exit 3; fi
fi
export SPEED_UNITY_MAX=${SPEED_UNITY_MAX:-9G} SPEED_UNITY_FREE=${SPEED_UNITY_FREE:-6}
more=(); if [ "$parts" = game ]; then more=(-force-glcore -buildTarget Android); export SPEED_UNITY_MAX=13G SPEED_UNITY_FREE=9; fi
code=0; tools/testcopy.sh run tools/unity.sh "${more[@]}" -executeMethod Ashfall.Editor.Playable.V040PitMenuCapture.Run -pitMenu "$out" -pitParts "$parts" -pitProfiles "$here/tools/speed-progression/tests/profiles" -logFile "$out/unity.log" || code=$?
[ -f "$out/report.txt" ] && { grep -c '^ok' "$out/report.txt" || true; grep -v '^ok' "$out/report.txt" || true; }; [ -f "$out/error.txt" ] && head -c 3000 "$out/error.txt"; grep -aE "error CS|Exception|Shader error" "$out/unity.log" | sort | uniq -c | head -12 || true; exit $code

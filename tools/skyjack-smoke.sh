#!/usr/bin/env bash
# ENCORE race smoke test: boots the game in the editor, flies 3 simulated pilots through the race with the real rig,
# and logs "ENCORE ..." lines (laps, places, rival feel, hazards). Takes the shared Unity lock.
#   tools/skyjack-smoke.sh <output dir>
set -euo pipefail
project=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)
out=$(realpath -m "${1:?output dir}")
mkdir -p "$out"
set +e
"$project/tools/unity.sh" -force-glcore -buildTarget Android -executeMethod Ashfall.Editor.Playable.SkyjackSmoke.Run \
  -skyjackOutput "$out" -logFile "$out/unity.log"
status=$?
set -e
grep -E "ENCORE (track|built|scene|result|feel|rivals finish|strong|pack|hazard|online)|SKYJACK SMOKE PASS|error CS|Exception" "$out/unity.log" | head -120 || true
exit $status

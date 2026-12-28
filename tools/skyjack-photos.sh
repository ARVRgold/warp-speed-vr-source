#!/usr/bin/env bash
# ENCORE photo tool. Builds the race course in an empty Unity scene and renders preset shots (1280x800 PNG)
# plus stats.txt (vertex counts per mesh group, build time). Takes the shared Unity lock, so runs queue.
#   tools/skyjack-photos.sh <preset> <output dir> [name:ex,ey,ez:tx,ty,tz ...]
# Presets: guitar drums horn keys piano organ harp arena gates rivals all. Extra shots use race-root-local metres.
# Magenta in a photo means no geometry and no sky there (a hole).
set -euo pipefail
project=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)
preset=${1:?preset}
out=$(realpath -m "${2:?output dir}")
shift 2
mkdir -p "$out"
extra=()
for shot in "$@"; do extra+=(-skyjackShot "$shot"); done
set +e
"$project/tools/unity.sh" -force-glcore -buildTarget Android -executeMethod Ashfall.Editor.Playable.SkyjackPhotos.Run \
  -skyjackOutput "$out" -skyjackPreset "$preset" "${extra[@]}" -logFile "$out/unity.log"
status=$?
set -e
grep -E "SKYJACK PHOTOS PASS|error CS|Exception" "$out/unity.log" | head -20 || true
[ -f "$out/stats.txt" ] && cat "$out/stats.txt"
exit $status

#!/usr/bin/env bash
# Spec section 7: the same simulated pilot laps a course on all six gliders; the middle race of each must stay within 2% of the average of all six (14 races or more).
#   tools/glider-laps.sh <output dir> [races per glider, 2] [course, soundhole]
set -euo pipefail
project=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd); out=$(realpath -m "${1:?output dir}"); mkdir -p "$out"
set +e
"$project/tools/unity.sh" -force-glcore -buildTarget Android -executeMethod Ashfall.Editor.Playable.SkyjackSmoke.RunGliders -skyjackOutput "$out" -gliderRaces "${2:-2}" -gliderCourse "${3:-soundhole}" -logFile "$out/unity.log"
status=$?
set -e
grep -E "^GLIDER|error CS|Exception" "$out/unity.log" | cut -c1-420 | head -60 || true
exit $status

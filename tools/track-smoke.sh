#!/usr/bin/env bash
# Flies race courses in the real game: 28 pictures along the line, then a weak, an average and a strong simulated pilot.
#   tools/track-smoke.sh <output dir> <course id> [<course id> ...] [--photos] [--pilots=45,60,75]
#   tools/track-smoke.sh <output dir> ceasefire --pilots=50 --shortcut=1967:2226:3     (the pilot flies that stretch straight in lap 3)
#   TRACK_NEAR=8 tools/track-smoke.sh ... --photos     (nothing nearer than 8 m, but exact depth far away: how it should look, where thin things lie on others)
#   (--photos: pictures only; --pilots: these speeds in m/s and no pictures, 0 in the list adds them)
set -euo pipefail
project=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)
out=$(realpath -m "${1:?output dir}"); shift
photos=0; ids=(); pilots=0,31,39,50; cut=""
for a in "$@"; do if [ "$a" = --photos ]; then photos=1; elif [[ "$a" == --pilots=* ]]; then pilots=${a#--pilots=}; elif [[ "$a" == --shortcut=* ]]; then cut=${a#--shortcut=}; else ids+=("$a"); fi; done
[ ${#ids[@]} -gt 0 ] || { echo "which course?"; exit 2; }
mkdir -p "$out"
set +e
"$project/tools/unity.sh" -force-glcore -buildTarget Android -executeMethod Ashfall.Editor.Playable.SkyjackSmoke.RunTracks \
  -skyjackOutput "$out" -trackIds "$(IFS=,; echo "${ids[*]}")" -trackPhotosOnly "$photos" -trackPilots "$pilots" -trackShortcut "$cut" -trackNear "${TRACK_NEAR:-0.04}" -logFile "$out/unity.log"
status=$?
set -e
grep -E "^TRACK|RACE STAGE|error CS|Exception" "$out/unity.log" | cut -c1-1900 | head -60 || true
exit $status

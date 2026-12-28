#!/usr/bin/env bash
# Report and block (0.3.2) in the editor. No sound, no network beyond this computer, never the real Unity service.
#   tools/safety-smoke.sh net DIR     the wire: block, refuse, kick, voice dropped, odd names, bad ids (R32SafetyNetSmoke)
#   tools/safety-smoke.sh game DIR    the real game with guests on 127.0.0.1: player card, report steps, PLAYERS page, every
#                                     button pressed, pictures, and delivery to a small web server on this computer (V032SafetySmoke)
# Run it in the test copy: tools/testcopy.sh bless NAME && tools/testcopy.sh run tools/safety-smoke.sh net DIR
set -euo pipefail
project=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)
what=${1:?net or game}
case "$what" in net) entry=R32SafetyNetSmoke.Run;; game) entry=V032SafetySmoke.Run;; *) echo "net or game" >&2; exit 2;; esac
out=$(realpath -m "${2:?output dir}"); mkdir -p "$out"; rm -f "${out:?}/${what:?}.txt"
status=0
"$project/tools/unity.sh" -buildTarget Android -executeMethod "Ashfall.Editor.Playable.$entry" -safetyOutput "$out" -logFile "$out/unity-$what.log" || status=$?
if [ -f "$out/$what.txt" ]; then cat "$out/$what.txt"; else grep -E "error CS|Exception" "$out/unity-$what.log" | head -40 || true; fi
exit $status

#!/usr/bin/env bash
# Pictures of the sights and of the held-A wheel (HandsWeapons/V041WeaponLook.cs), in the test copy, silent.
#   tools/speed-weapons/look.sh <name> <sights,wheel> [mk18+akm]      results: campaign/speed/v041/weapons/look/<name>/
set -euo pipefail
cd "$(dirname -- "${BASH_SOURCE[0]}")/../.."; out=/home/you/ashfall/campaign/speed/v041/weapons/look/${1:?name}; mkdir -p "$out"
for try in $(seq 14); do said=$(tools/testcopy.sh bless "look-$(date +%H%M%S)-$try" --mode editor 2>&1 || true); grep -q "NOT blessed" <<< "$said" || break; sleep 25; done
if grep -q "NOT blessed" <<< "$said"; then grep "error CS" <<< "$said" | head; exit 3; fi
export SPEED_UNITY_MAX=9G SPEED_UNITY_FREE=6; code=0
tools/testcopy.sh run tools/unity.sh -force-glcore -executeMethod Ashfall.Editor.Playable.V041WeaponLookRun.Run -look "$2" -lookOutput "$out" -lookOnly "${3:-}" -logFile "$out/unity.log" || code=$?
cat "$out"/report.txt "$out"/error.txt 2>/dev/null || true; grep -aE "error CS|Exception|Shader error" "$out/unity.log" | sort | uniq -c | head -12 || true; exit $code

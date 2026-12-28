#!/usr/bin/env bash
# Smoke tests of the stage weapons in a test copy, silent:  tools/speed-weapons/pitguns/smoke.sh <run name> <group,group>
# groups: V040Axe V040ShirtCannon V040RecordSlinger. Results: campaign/speed/v040/weapons/runs/<run name>/ (smoke.json, pictures, unity.log)
set -euo pipefail
here=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../../.." && pwd); name=${1:?run name}; groups=${2:?groups}; out=/home/you/ashfall/campaign/speed/v040/weapons/runs/$name; mkdir -p "$out"; cd "$here"
if [ "${BLESS:-1}" = 1 ]; then # someone else may be in the middle of an edit: then try again
  for try in 1 2 3 4 5 6; do said=$(tools/testcopy.sh bless "wpn-$(date +%d%H%M%S)-$try" --mode editor 2>&1 || true); if ! grep -q "NOT blessed" <<< "$said"; then break; fi; sleep 25; done
  tail -2 <<< "$said"; if grep -q "NOT blessed" <<< "$said"; then grep -E "error CS" <<< "$said" | head || true; exit 3; fi
fi
export SPEED_UNITY_MAX=${SPEED_UNITY_MAX:-12G} SPEED_UNITY_FREE=${SPEED_UNITY_FREE:-8}
code=0; tools/testcopy.sh run tools/unity.sh -force-glcore -buildTarget Android -executeMethod Ashfall.Editor.Playable.V020NewGunSmoke.Run -ashfallVRSmoke "$out/smoke.json" -ashfallArsenalOnly true -ashfallArsenalGroups "$groups" -logFile "$out/unity.log" || code=$?
grep -aE "R23 ARSENAL (PASS|FAIL)|error CS|Shader error" "$out/unity.log" | sort | uniq -c | cut -c1-900 | head -20 || true
if [ -f "$out/smoke.json" ]; then python3 - "$out/smoke.json" <<'P'
import json,sys
d=json.load(open(sys.argv[1]))
for g in d['groups']:print(('ok   ' if g['passed'] else 'FAIL ')+g['name'],g['error'][:900]);[print('     -',n[:700]) for n in (g.get('observations') or [])]
P
fi; exit $code

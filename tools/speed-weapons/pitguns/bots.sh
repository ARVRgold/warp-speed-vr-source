#!/usr/bin/env bash
# A match alone against bots with the SHIRT CANNON, then with the RECORD SLINGER, in a test copy, silent:  tools/speed-weapons/pitguns/bots.sh <run name>
# Uses the last blessed state (bless first). Results: campaign/speed/v040/weapons/runs/<run name>/ (result.txt, pictures, unity.log)
set -euo pipefail
here=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../../.." && pwd); out=/home/you/ashfall/campaign/speed/v040/weapons/runs/${1:?run name}; mkdir -p "$out"; cd "$here"
export SPEED_UNITY_MAX=${SPEED_UNITY_MAX:-12G} SPEED_UNITY_FREE=${SPEED_UNITY_FREE:-8}; code=0
tools/testcopy.sh run tools/unity.sh -force-glcore -buildTarget Android -executeMethod Ashfall.Editor.Playable.V040StageBotSmoke.Run -stageBots "$out" -stageBotSeconds "${SECONDS_EACH:-25}" -logFile "$out/unity.log" || code=$?
cat "$out/result.txt" 2>/dev/null || grep -aE "Exception|error CS" "$out/unity.log" | sort | uniq -c | head; echo "exit $code"; exit $code

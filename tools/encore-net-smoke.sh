#!/usr/bin/env bash
# ENCORE online room-protocol smoke (NET workstream, campaign/speed/encore-online/net/): real R24LanLobby host + guests
# over an in-memory transport (latency, unreliable drops, skewed local clocks) in the editor, no scene. Takes the
# shared Unity lock. Prints the "ENCORE NET ..." lines and ends with "ENCORE NET SMOKE PASS".
#   tools/encore-net-smoke.sh <output dir>
set -euo pipefail
project=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)
out=$(realpath -m "${1:?output dir}")
mkdir -p "$out"
set +e
"$project/tools/unity.sh" -buildTarget Android -executeMethod Ashfall.Editor.Playable.R28EncoreNetSmoke.Run \
  -encoreNetOutput "$out" -logFile "$out/unity.log"
status=$?
set -e
if [ -f "$out/encore-net-smoke.txt" ]; then cat "$out/encore-net-smoke.txt"; else grep -E "ENCORE NET|error CS|Exception" "$out/unity.log" | head -60 || true; fi
exit $status

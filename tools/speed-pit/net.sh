#!/usr/bin/env bash
# THE PIT, the room protocol (Editor/Playable/R33PitNetSmoke.cs): real lobbies over a lossy in-memory line. Test copy, silent.
#   tools/speed-pit/net.sh <name>      results: campaign/speed/pit/lab/<name>/report.txt      PIT_BLESS=1 checks the current code first
set -euo pipefail
here=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../.." && pwd); name=${1:?name}; out=/home/you/ashfall/campaign/speed/pit/lab/$name; mkdir -p "$out"; cd "$here"
if [ "${PIT_BLESS:-0}" = 1 ]; then said=$(tools/testcopy.sh bless "pit-$(date +%d%H%M%S)-$$" --mode editor 2>&1 || true); tail -3 <<< "$said"; if grep -q "NOT blessed" <<< "$said"; then exit 3; fi; fi
code=0; tools/testcopy.sh run tools/unity.sh -buildTarget Android -executeMethod Ashfall.Editor.Playable.R33PitNetSmoke.Run -pitOut "$out" -logFile "$out/unity.log" || code=$?
cat "$out/report.txt" 2>/dev/null || true; grep -aE "error CS|Exception" "$out/unity.log" | sort | uniq -c | head -8 || true; exit $code

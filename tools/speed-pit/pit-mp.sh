#!/usr/bin/env bash
# THE PIT with friends, for real: several copies of the desktop game on this machine, one room, scripted players (Speed/Pit/R30NetBot.Pit.cs). Silent.
#   tools/speed-pit/pit-mp.sh <name> [guests] [seconds] "-ashfallNetBotPit lost-and-found:2:5:1:brolly+gun:px4 -ashfallNetBotPitRush 20"
# Results: campaign/speed/pit/play/<name>/ (logs, pictures, check.txt). PIT_BLESS=1 checks the current code first, PIT_BUILD=1 makes a new desktop game from the blessed code.
set -euo pipefail
here=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../.." && pwd); name=${1:?name}; guests=${2:-1}; seconds=${3:-300}; args=${4:-}; out=/home/you/ashfall/campaign/speed/pit/play/$name; mkdir -p "$out"; cd "$here"
copy=${SPEED_TESTCOPY:-/home/you/ashfall/speed-testcopy}; exe=$copy-desktop/SPEED.x86_64
if [ "${PIT_BLESS:-0}" = 1 ]; then
  for try in 1 2 3 4 5; do said=$(tools/testcopy.sh bless "pit-$(date +%d%H%M%S)-$$-$try" --mode editor 2>&1 || true); if ! grep -q "NOT blessed" <<< "$said"; then break; fi; if grep -q INCONCLUSIVE <<< "$said"; then sleep 3; else sleep 25; fi; done
  tail -3 <<< "$said"; if grep -q "NOT blessed" <<< "$said"; then exit 3; fi
fi
if [ "${PIT_BUILD:-0}" = 1 ]; then
  python3 tools/speed-pit/pit_index.py >/dev/null; new=$copy-desktop-new; if [ -d "$new" ]; then rm -r -- "$new"; fi; code=0   # beside the old one, so tests go on meanwhile
  tools/testcopy.sh run tools/unity.sh -nographics -quit -buildTarget Linux64 -executeMethod Ashfall.Editor.Playable.R23PlayableBuild.BuildLinux -ashfallVRBuild "$new/SPEED.x86_64" -logFile "$out/build.log" || code=$?
  # Three older shaders complain about glcore although the build is good (see encore-mp.sh).
  if [ $code -ne 0 ] && ! grep -q "Build Finished, Result: Success" "$out/build.log"; then grep -aE "error CS|Exception|Error building" "$out/build.log" | sort | uniq -c | head; exit $code; fi
  test -x "$new/SPEED.x86_64"; while pgrep -f "^$exe" >/dev/null; do sleep 3; done; if [ -d "$copy-desktop" ]; then rm -r -- "$copy-desktop"; fi; mv "$new" "$copy-desktop"; du -sh "$copy-desktop"
  [ -n "$args" ] || exit 0   # only the build was wanted
fi
for i in $(seq 90); do ss -Hlun 'sport = :24760' | grep -q . || break; [ "$i" = 1 ] && echo "another room is open on this machine, waiting"; sleep 10; done   # another lane's co-op test
if ls "$out"/*.jsonl >/dev/null 2>&1; then old=$out/before-$(date +%d%H%M%S); mkdir -p "$old"; mv "$out"/*.jsonl "$out"/*.log "$out"/*.png "$old"/ 2>/dev/null || true; fi   # the players refuse to write over an old log
flock /tmp/ashfall-pit-room.lock env ENCORE_MP_EXE="$exe" tools/encore-mp.sh --no-build --routine pit --guests "$guests" --timeout "$seconds" --width 960 --height 540 --fps 60 --extra-args "$args" "$out" > "$out/run.txt" 2>&1 || true
tail -40 "$out/run.txt"

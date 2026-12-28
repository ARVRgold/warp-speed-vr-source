#!/usr/bin/env bash
# Matches with friends, for real: several copies of the desktop game on this machine, one room, scripted players
# (Assets/Ashfall/Integration/Playable/R41NetBot.Match*.cs; MATCH_ROUTINE=default|club|encore takes one of the older ones). Silent.
#   tools/match-mp.sh <name> [guests] [seconds] "-ashfallNetBotMatchPlan moon -ashfallNetBotMap forge:green-room ..."
# Results: campaign/speed/v040/online/<name>/ (logs, pictures, check.txt).
# MATCH_BLESS=1 checks the current code first, MATCH_BUILD=1 makes a new desktop game from the blessed code, MATCH_LATE=40 lets the last guest come 40 s after the match began (MATCH_LATE_WHEN=FreeRoam: after the warmup began),
# MATCH_ROLE_ARGS="host=...|guest1=..." adds arguments for one copy only.
set -euo pipefail
here=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd); name=${1:?name}; guests=${2:-2}; seconds=${3:-300}; args=${4:-}; out=/home/you/ashfall/campaign/speed/v040/online/$name; mkdir -p "$out"; cd "$here"; if ls "$out"/*.jsonl > /dev/null 2>&1; then echo "$out holds the logs of an earlier run: the test players write only to new files. Take another name or move it."; exit 5; fi
copy=${SPEED_TESTCOPY:-/home/you/ashfall/speed-testcopy}; exe=$copy-desktop/SPEED.x86_64
if [ "${MATCH_BLESS:-0}" = 1 ]; then
  for try in 1 2 3 4 5; do said=$(tools/testcopy.sh bless "match-$(date +%d%H%M%S)-$$-$try" --mode both 2>&1 || true); if ! grep -q "NOT blessed" <<< "$said"; then break; fi; if grep -q INCONCLUSIVE <<< "$said"; then sleep 3; else sleep 25; fi; done
  tail -3 <<< "$said"; if grep -q "NOT blessed" <<< "$said"; then exit 3; fi
fi
if [ "${MATCH_BUILD:-0}" = 1 ]; then
  # The usual check compiles the editor's and the headset's code; scripted players are only in the desktop game, so their code is checked here before a long build.
  t=$(mktemp -d /tmp/match-desktop-check.XXXXXX); sed -e "s#^BASE = .*#BASE = Path('$here')#" -e 's/ UNITY_ANDROID PLATFORM_ANDROID / UNITY_STANDALONE UNITY_STANDALONE_LINUX PLATFORM_STANDALONE PLATFORM_STANDALONE_LINUX /' -e "s/else 'Android'/else 'LinuxStandalone64'/" tools/compile_check.py > "$t/check.py"
  said=$(python3 -I "$t/check.py" "$copy.good" --mode player --output "$t/out" 2>&1 | grep -E "error CS|^PASS|^FAIL|Error" | sort -u | head -12 || true); rm -r -- "$t"; echo "desktop code: $said"; if ! grep -q "^PASS" <<< "$said"; then exit 4; fi
  new=$copy-desktop-new; if [ -d "$new" ]; then rm -r -- "$new"; fi; code=0
  tools/testcopy.sh run bash -c 'for i in $(seq 120); do [ "$(awk "/MemAvailable/{print int(\$2/1048576)}" /proc/meminfo)" -ge 10 ] && exec "$@"; sleep 15; done; echo "no memory for a build"; exit 9' build tools/unity.sh -nographics -quit -buildTarget Linux64 -executeMethod Ashfall.Editor.Playable.R23PlayableBuild.BuildLinux -ashfallVRBuild "$new/SPEED.x86_64" -logFile "$out/build.log" || code=$?
  # Three older shaders complain about glcore although the build is good (see encore-mp.sh).
  if [ $code -ne 0 ] && ! grep -q "Build Finished, Result: Success" "$out/build.log"; then grep -aE "error CS|Exception|Error building" "$out/build.log" | sort | uniq -c | head; exit $code; fi
  test -x "$new/SPEED.x86_64"; while pgrep -f "^$exe" >/dev/null; do sleep 3; done; if [ -d "$copy-desktop" ]; then rm -r -- "$copy-desktop"; fi; mv "$new" "$copy-desktop"; du -sh "$copy-desktop"
  [ -n "$args" ] || exit 0   # only the build was wanted
fi
flock /tmp/ashfall-pit-room.lock bash -c 'for i in $(seq 180); do ss -Hlun "sport = :24760" | grep -q . || exit 0; [ "$i" = 1 ] && echo "another room is open on this machine, waiting"; sleep 10; done; exit 1'
flock /tmp/ashfall-pit-room.lock env ENCORE_MP_EXE="$exe" ENCORE_MP_LATE="${MATCH_LATE:-}" ENCORE_MP_LATE_WHEN="${MATCH_LATE_WHEN:-m-match}" ENCORE_MP_ROLE_ARGS="${MATCH_ROLE_ARGS:-}" tools/encore-mp.sh --no-build --routine "${MATCH_ROUTINE:-match}" --guests "$guests" --timeout "$seconds" --width 960 --height 540 --fps "${MATCH_FPS:-60}" --extra-args "$args" "$out" > "$out/run.txt" 2>&1 || true
tail -${MATCH_TAIL:-45} "$out/run.txt"

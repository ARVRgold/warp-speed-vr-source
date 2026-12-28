#!/usr/bin/env bash
# Reads every file of the content packs on the connected Quest and compares the checksums (Content/ContentPackCheck.cs). The headset
# must let the game start: somebody wears it and has confirmed the boundary. The game is closed again afterwards.   tools/quest-pack-check.sh [output file]
set -euo pipefail
adb=${SPEED_ADB:-/home/you/opt/android-platform-tools/adb}; app=org.example.warpspeed.v030; out=${1:-/dev/null}
finish() { "$adb" shell am force-stop "$app" || true; "$adb" shell am broadcast -a com.oculus.vrpowermanager.automation_disable > /dev/null || true; }
trap finish EXIT
"$adb" shell am broadcast -a com.oculus.vrpowermanager.prox_close > /dev/null
"$adb" shell am force-stop "$app"; "$adb" logcat -c
activity=$("$adb" shell cmd package resolve-activity --brief "$app" | tail -n 1 | tr -d '\r')
"$adb" shell am start -n "$activity" --es ashfall_pack_check yes > /dev/null
for _ in $(seq 45); do
  sleep 1; if "$adb" logcat -d Unity:I '*:S' | grep -a "PACKCHECK DONE" > /dev/null; then break; fi
done
"$adb" logcat -d -v time Unity:I AndroidRuntime:E '*:S' | { grep -aE "PACKCHECK|CONTENT PACKS|AndroidRuntime" || true; } | cut -c1-300 | tee "$out"
"$adb" logcat -d Unity:I '*:S' | grep -a "PACKCHECK DONE .* 0 bad" > /dev/null || { echo "not finished: put the headset on, confirm the boundary, and run this again" >&2; exit 1; }

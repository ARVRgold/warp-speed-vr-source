#!/usr/bin/env bash
# fresh-photos.sh <out dir> <slug>...: photographs maps with the newest desktop player in the test copy (tools/encore-mp.sh --build), so the
# pictures show the game as it is now: its own net, lights and sky. Shots: maps/<slug>/shots.json of the campaign, or the automatic set.
# Run it through tools/testcopy.sh run, so that nobody rebuilds the player meanwhile. Silent: runs in tools/silent.sh.
set -uo pipefail
OUT="$(realpath -m "$1")"; shift; B=/home/you/ashfall/speed-testcopy/deliverables/desktop-encore-mp; C=/home/you/ashfall/builds/tmp-fresh-player; S=/home/you/ashfall/campaign/speed/v030/maps
[ -x "$B/SPEED.x86_64" ] || { echo "no player in $B"; exit 2; }
rm -rf -- /home/you/ashfall/builds/tmp-fresh-player; trap 'rm -rf -- /home/you/ashfall/builds/tmp-fresh-player' EXIT
cp -al "$B" "$C" && mv "$C/SPEED.x86_64" "$C/AshfallLinux.x86_64" && mv "$C/SPEED_Data" "$C/AshfallLinux_Data" || exit 2
bad=0
for m in "$@"; do
  shots="$S/$m/shots.json"; [ -f "$shots" ] || shots=auto; mkdir -p "$OUT/$m"
  a=("$m" "$OUT/$m"); [ "$shots" = auto ] || a+=("$shots")
  FORGE_CAPTURE_BUILD="$C" FORGE_SIZE="${FORGE_SIZE:-1600x900}" /home/you/ashfall/speed/tools/silent.sh /home/you/ashfall/tools/mapforge/capture.sh "${a[@]}" > "$OUT/$m/run.txt" 2>&1; e=$?
  echo "$m exit $e: $(ls "$OUT/$m" | grep -c '^[0-9].*png') pictures"; [ $e -eq 0 ] || bad=1
done
exit $bad

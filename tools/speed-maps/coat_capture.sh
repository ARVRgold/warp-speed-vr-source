#!/usr/bin/env bash
# coat_capture.sh <slug> <out dir> <shots.json>: in-game pictures of build/<slug>/forge-<slug> (installed or not) in a throwaway hard-link
# copy of the ranking player (builds/tmp-rank-player), so that before and after come from the same player. Silent: runs in tools/silent.sh.
set -euo pipefail
SLUG="$1"; OUT="$2"; SHOTS="$(realpath "$3")"; H=/home/you/ashfall/speed/tools/speed-maps; RIG=${SPEED_RIG:-/home/you/ashfall/builds/tmp-rank-player}; C="/home/you/ashfall/builds/tmp-coat-$SLUG"
[ -x "$RIG/AshfallLinux.x86_64" ] || { echo "no player at $RIG: build one with the desktop smoke build, or name one in SPEED_RIG"; exit 2; }
[ ! -e "$C" ] || { echo "$C exists already"; exit 2; }
[ "$(awk '/MemAvailable/{print int($2/1048576)}' /proc/meminfo)" -ge 9 ] || { echo "less than 9 GB available"; exit 3; }
trap 'rm -rf -- "$C"' EXIT
exec 8>/home/you/ashfall/campaign/speed/v030/track.lock; flock 8                             # one heavy job at a time
cp -al "$RIG" "$C"; M="$C/AshfallLinux_Data/StreamingAssets/PlayableR23/Maps"; rm -r "$M/forge-$SLUG"; cp -r "$H/build/$SLUG/forge-$SLUG" "$M/forge-$SLUG"
PYTHONPATH=/home/you/ashfall/tools/mapforge python3 - "$M" "$SLUG" "$H" <<'P'
import sys, json, os
M, S, H = sys.argv[1:4]; sys.path.insert(0, H); sys.argv = ['x']
import coatkit_b, forge_install
dg = forge_install.seal(M + '/forge-' + S); p = M + '/forge-index.json'; d = json.load(open(p)); r = [r for r in d['maps'] if r['id'] == 'forge:' + S][0]; r['manifestSha256'] = dg
json.dump(d, open(p + '.new', 'w'), indent=1); os.replace(p + '.new', p); print('sealed', dg)
P
mkdir -p "$OUT"; FORGE_CAPTURE_BUILD="$C" FORGE_SIZE="${FORGE_SIZE:-1600x900}" /home/you/ashfall/speed/tools/silent.sh /home/you/ashfall/tools/mapforge/capture.sh "$SLUG" "$OUT" "$SHOTS"

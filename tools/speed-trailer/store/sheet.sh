#!/usr/bin/env bash
# Labelled contact sheets of clips, one strip per clip.
#   tools/speed-trailer/store/sheet.sh out.jpg <a picture every N frames> <pictures per row> <picture width> <clip>...
# The number in each picture is the time in seconds inside the clip: the in-point to write in edit.py.
set -euo pipefail
out=$1 step=$2 cols=$3 w=$4; shift 4
t=$(mktemp -d); trap 'rm -r -- "$t"' EXIT
i=0
for f in "$@"; do
  n=$(basename "$f" .mp4); i=$((i+1))
  ffmpeg -v error -i "$f" -vf "drawtext=text='$n %{pts\:flt}':x=6:y=6:fontsize=$((h=60)):fontcolor=white:box=1:boxcolor=black@0.6,select='not(mod(n\,$step))',scale=$w:-2,tile=${cols}x${rows:-12}:padding=4" -fps_mode vfr -frames:v 1 -q:v 3 "$t/$(printf %03d $i).png" &
  [ $((i % 6)) = 0 ] && wait
done; wait
for p in "$t"/*.png; do convert "$p" -background black -trim +repage "$p.t.png"; done
mkdir -p "$(dirname "$out")"
convert "$t"/*.t.png -background black -append -quality 88 "$out"
identify "$out"

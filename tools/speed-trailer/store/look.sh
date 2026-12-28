#!/usr/bin/env bash
# Contact sheets of clips: a picture every STEP seconds (default .5) with its time.   look.sh [-s step] [-c columns] <id>...
set -euo pipefail
out=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../../../deliverables/trailer-055" && pwd); step=.5; cols=4; w=640
while getopts s:c:w: o; do case $o in s) step=$OPTARG;; c) cols=$OPTARG;; w) w=$OPTARG;; *) exit 2;; esac; done; shift $((OPTIND-1))
mkdir -p "$out/looks"; tmp=$(mktemp -d); trap 'rm -rf "$tmp"' EXIT; all=()
for id in "$@"; do
  n=$(ffprobe -v error -show_entries stream=nb_frames -of csv=p=0 "$out/clips/$id.mp4"); every=$(python3 -c "print(max(1,round($step*60)))")
  rows=$(python3 -c "import math;print(math.ceil(math.ceil($n/$every)/$cols))")
  ffmpeg -y -v error -i "$out/clips/$id.mp4" -vf "drawtext=text='$id %{pts\:flt}':x=20:y=20:fontsize=56:fontcolor=white:box=1:boxcolor=black@.7,select='not(mod(n\,$every))',scale=$w:-2:flags=area,tile=${cols}x$rows:padding=4" -frames:v 1 -fps_mode vfr -q:v 3 "$out/looks/$id.jpg"
done

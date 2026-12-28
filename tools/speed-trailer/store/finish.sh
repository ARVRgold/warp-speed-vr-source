#!/usr/bin/env bash
# After cut.py: poster and sheet beside the film, and the checks.            finish.sh <version> <second of the poster>    (FILMS=trailer-055 for v1 to v3)
set -euo pipefail
here=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd); v=$1; out=$(cd "$here/../../../deliverables/${FILMS:-trailer-056}/$v" && pwd); film=$out/warp-speed-vr-trailer-$v.mp4
ffmpeg -y -v error -ss "${2:-61}" -i "$film" -frames:v 1 -update 1 "$out/poster.png"
rows=22 "$here/sheet.sh" "$out/sheet.jpg" 30 8 480 "$film"
ffprobe -v error -show_entries stream=codec_name,profile,width,height,r_frame_rate,pix_fmt,nb_frames,bit_rate -show_entries format=duration,size -of default=nw=1 "$film" | tr '\n' ' '; echo
ffmpeg -hide_banner -nostats -i "$film" -af ebur128=peak=true -f null - 2>&1 | sed -n '/Summary/,$p' | tr -s '\n ' ' '; echo
/home/you/miniconda3/envs/speedaudio/bin/python "$here/flash.py" "$film"
sha256sum "$film" "$out/poster.png" "$out/sheet.jpg" | sed "s|$out/||"

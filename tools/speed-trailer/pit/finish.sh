#!/usr/bin/env bash
# (Discord: 540p30 looks cleaner than 720p60 at this size: SSIM .87 against .79)
# After cut.py: poster, sheet, a version under 10 MB for Discord, checks and sha256.   finish.sh <second of the poster>
set -euo pipefail
here=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd); out=$(cd "$here/../../../deliverables/trailer-040" && pwd); film=$out/warp-speed-0.4.0-the-pit.mp4; cd "$out"
ffmpeg -y -v error -ss "${1:-60}" -i "$film" -frames:v 1 -update 1 poster.png
"$here/sheet.sh" "$out/sheet.jpg" 45 8 400 "$film" >/dev/null
len=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$film"); rate=$(python3 -c "print(int((9.4*8*1024*1024/$len-112000)/1000))")
t=$(mktemp -d); trap 'rm -rf "$t"' EXIT
v=(-vf "scale=960:540:flags=lanczos,fps=30,format=yuv420p" -c:v libx264 -preset slower -b:v "${rate}k" -maxrate "$((rate*2))k" -bufsize "$((rate*3))k" -threads 6)
ffmpeg -y -v error -i "$film" "${v[@]}" -pass 1 -passlogfile "$t/p" -an -f null /dev/null
ffmpeg -y -v error -i "$film" "${v[@]}" -pass 2 -passlogfile "$t/p" -c:a aac -b:a 112k -movflags +faststart warp-speed-0.4.0-the-pit-discord.mp4
for f in "$film" warp-speed-0.4.0-the-pit-discord.mp4; do ffprobe -v error -show_entries stream=codec_name,width,height,r_frame_rate,pix_fmt,nb_frames -show_entries format=duration,size -of default=nw=1 "$f" | tr '\n' ' '; echo; ffmpeg -hide_banner -nostats -i "$f" -af ebur128=peak=true -f null - 2>&1 | grep -E "^ +(I|Peak):" | tr '\n' ' '; echo; done
sha256sum warp-speed-0.4.0-the-pit.mp4 warp-speed-0.4.0-the-pit-discord.mp4 poster.png sheet.jpg

#!/usr/bin/env bash
# Puts a finished track of RECORD 4 into the game: data, course row, switch, map of the sheet in the hand, proof.
#   tools/record4-install.sh windfall|ceasefire [ROOT]      ROOT: where its install/ folder is (default campaign/speed/record4/<id>)
# Needs install/Tracks/<id>, install/Soundscape/Encore/<song> (with .meta files) and install/course-line.txt. First give the track a view in
# Editor/Playable/V031RaceMapBake.cs (tools/map-prints/view.py finds it) and inks in tools/map-prints/looks.py. Its card is drawn already.
# Silent, in a test copy (SPEED_TESTCOPY). Logs and pictures: campaign/speed/v040/r0/install-<id>/. Nothing is deleted; to take the track out again, take its id out of SkyjackCourses.Pressed.
set -euo pipefail
here=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd); id=${1:?windfall or ceasefire}; from=${2:-/home/you/ashfall/campaign/speed/record4/$id}/install; out=/home/you/ashfall/campaign/speed/v040/r0/install-$id
data=$here/Assets/StreamingAssets/PlayableR23; courses=$here/Assets/Ashfall/Integration/Playable/Speed/Skyjack/SkyjackCourses.cs; py=/home/you/miniconda3/envs/warp_art/bin/python; song=${id//-/_}
for f in "$from/Tracks/$id/track.json" "$from/Tracks/$id.meta" "$from/Soundscape/Encore/$song/song.json" "$from/Soundscape/Encore/$song.meta" "$from/course-line.txt"; do [ -e "$f" ] || { echo "missing: $f"; exit 2; }; done
grep -q "\"$id\", new Vector2" "$here/Assets/Ashfall/Editor/Playable/V031RaceMapBake.cs" || { echo "no map view for $id in V031RaceMapBake.cs"; exit 2; }
grep -q "'$id':" "$here/tools/map-prints/looks.py" || { echo "no inks for $id in tools/map-prints/looks.py"; exit 2; }
mkdir -p "$out"; cd "$here"

echo "1 data"; rsync -a "$from/Tracks/$id" "$from/Tracks/$id.meta" "$data/Tracks/"; rsync -a "$from/Soundscape/Encore/$song" "$from/Soundscape/Encore/$song.meta" "$data/Soundscape/Encore/"
diff -rq "$from/Tracks/$id" "$data/Tracks/$id" || echo "  ^ files of an older version of the track: look at them, nothing was deleted"
clash=$(cat $(find "$data/Tracks/$id" "$data/Soundscape/Encore/$song" "$data/Tracks/$id.meta" "$data/Soundscape/Encore/$song.meta" -name '*.meta') | sed -n 's/^guid: //p' | sort > "$out/guids"; grep -rhoE '^guid: [0-9a-f]{32}' Assets --include='*.meta' | sed 's/guid: //' | sort | uniq -d | grep -Ff "$out/guids" || true); [ -z "$clash" ] || { echo "guid used twice: $clash"; exit 3; }

echo "2 course row and switch"; cp -n "$courses" "/home/you/ashfall/campaign/speed/v040/backup/SkyjackCourses.before-$id.cs"
python3 - "$from/course-line.txt" "$courses" "$id" <<'P'
import re, sys
line = open(sys.argv[1], encoding='utf-8').read().strip(); path, id = sys.argv[2:]; s = open(path, encoding='utf-8').read()
s, n = re.subn(r'New\("%s",.*' % re.escape(id), lambda m: line, s); assert n == 1, 'course row found %d times' % n
m = re.search(r'const string Pressed = "([^"]*)"', s); have = set(m[1].split()) | {id}; s = s[:m.start(1)] + ' '.join(t for t in ('star-jar', 'windfall', 'ceasefire') if t in have) + s[m.end(1):]
open(path, 'w', encoding='utf-8').write(s); print('  ' + line)
P
for t in 1 2 3 4; do tools/testcopy.sh bless "install-$id-$(date +%H%M%S)" 2>&1 | tee "$out/bless.log" | grep -E "error CS|blessed" | cut -c1-240 || true; grep -q '^blessed' "$out/bless.log" && break; [ $t = 4 ] && exit 4; sleep 10; done

echo "3 three pilots, pictures, bake (in the test copy)"
tools/testcopy.sh run bash -c 'tools/track-smoke.sh "$0/smoke" "$1" && tools/unity.sh -force-glcore -buildTarget Android -executeMethod Ashfall.Editor.Playable.V031RaceMapBake.Run -raceMapOutput "$0/bake" -raceMapOnly "$1" -logFile "$0/bake.log"' "$out" "$id" > "$out/unity.run.log" 2>&1 || { tail -5 "$out/unity.run.log"; exit 5; }
grep -E "TRACK SMOKE|TRACK RESULT" "$out/unity.run.log" | cut -c1-170

echo "4 map print"; $py tools/map-prints/print.py track "$out/bake/raw" "$out/print" "$id"; $py tools/map-prints/pack.py "$out/print"
echo "$(date +%F\ %H:%M) $id: INSTALLED by tools/record4-install.sh, smoke PASS, map print packed. Look at $out/smoke and $out/print." | tee -a /home/you/ashfall/campaign/speed/record4/READY.txt
echo "Now look: V031RaceMapCapture.Run -raceMapOutput DIR -raceMapOnly $id (sheet in the hand), V030ProgressionCapture.Run -progressionOutput DIR (menu)."

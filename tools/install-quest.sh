#!/usr/bin/env bash
# Puts a build on the connected Quest: the app and the content packs beside it. Progress on the headset is kept.
#   tools/install-quest.sh <SPEED-x.apk>        packs are read from the folder packs/ beside the APK
# Packs that are on the headset already are not copied again.
set -euo pipefail
adb=${SPEED_ADB:-/home/you/opt/android-platform-tools/adb}
apk=$1; packs=$(cd -- "$(dirname -- "$apk")" && pwd)/packs
aapt=$(printf '%s\n' /home/you/Unity/Hub/Editor/6000.6.8f1/Editor/Data/PlaybackEngines/AndroidPlayer/SDK/build-tools/*/aapt | sort -V | tail -n 1)
package=$("$aapt" dump badging "$apk" | sed -nE "s/^package: name='([^']+)'.*/\1/p")
test -n "$package"
"$adb" get-state > /dev/null
"$adb" install -r "$apk"
test -f "$packs/packs.json" || { echo "one-file build, no packs"; exit 0; }
cmp -s "$packs/packs.json" "${apk%.apk}.packs.json" || { echo "install-quest: the packs beside this APK are from another build" >&2; exit 1; }
folder=/sdcard/Android/obb/$package
"$adb" shell mkdir -p "$folder"
python3 -c "import json,sys
for p in json.load(open(sys.argv[1]))['packs']: print(p['file'], p['bytes'], p['id'])" "$packs/packs.json" | while read -r file bytes id; do
  there=$("$adb" shell "[ ! -f $folder/$file ] || { stat -c %s $folder/$file; tail -c 64 $folder/$file; }" < /dev/null | tr -d '\r\n')
  if [ "$there" = "$bytes$id" ]; then echo "$file: already there"; continue; fi
  "$adb" push "$packs/$file" "$folder/$file" < /dev/null
  there=$("$adb" shell "stat -c %s $folder/$file; tail -c 64 $folder/$file" < /dev/null | tr -d '\r\n')
  [ "$there" = "$bytes$id" ] || { echo "install-quest: $file did not arrive whole" >&2; exit 1; }
done
"$adb" shell ls -la "$folder"

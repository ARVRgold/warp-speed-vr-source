#!/usr/bin/env bash
set -euo pipefail
project=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)
cd "$project"
editor=${SPEED_UNITY:-/home/you/Unity/Hub/Editor/6000.6.8f1/Editor/Unity}
output=${SPEED_QUEST_OUTPUT:-$project/deliverables/quest/SPEED.apk}
sdk=${SPEED_ANDROID_SDK:-${editor%/*}/Data/PlaybackEngines/AndroidPlayer/SDK}
test ! -e "$output"
mkdir -p "$(dirname -- "$output")"
# 0.3.2: maps, painted guns and outfits ship beside the app, in packs/ next to the APK (tools/build-packs.py). The app gets
# their list, so build both in one go. SPEED_ONE_FILE=1 makes one APK with everything inside instead.
packs=()
if [ "${SPEED_ONE_FILE:-0}" != 1 ]; then
  pack_dir=$(cd -- "$(dirname -- "$output")" && pwd)/packs
  python3 tools/build-packs.py --out "$pack_dir"
  cp "$pack_dir/packs.json" "${output%.apk}.packs.json"
  packs=(-ashfallContentPacks "$pack_dir")
fi
# 0.5.5: SPEED_STORE=1 builds the package for the Meta store (its own package name and headset list; tools/store-build.sh signs it).
store=(); id_name=AndroidAppId; if [ "${SPEED_STORE:-0}" = 1 ]; then store=(-ashfallStore true); id_name=StoreAppId; fi
# 0.5.2: the pictures of hands and weapons stay in the app, but as the headset's graphics chip reads them.
app_pictures=$(cd -- "$(dirname -- "$output")" && pwd)/app-pictures
python3 tools/pack-pictures.py --app "$app_pictures"
tools/unity.sh -nographics -quit -buildTarget Android \
  -executeMethod Ashfall.Editor.Playable.R23PlayableBuild.BuildQuest \
  -ashfallQuestBuild "$output" -ashfallAndroidSdk "$sdk" -ashfallCompressGeometry true -ashfallAppPictures "$app_pictures" "${packs[@]}" "${store[@]}" \
  -logFile "${output%.apk}.build.log"
# With packs: the store's 1 GB limit. One file: the Gradle APK breaks at 4 GiB, stop at 3.8 GiB (campaign/speed/v020/guns/NEW-GUN-KIT.md 4.1).
apk_bytes=$(stat -c %s "$output")
apk_limit=$((38 * 1024 * 1024 * 1024 / 10)); [ ${#packs[@]} -eq 0 ] || apk_limit=1000000000
printf 'APK size: %s bytes (%s MiB), limit %s bytes\n' "$apk_bytes" "$((apk_bytes / 1048576))" "$apk_limit"
if [ "$apk_bytes" -gt "$apk_limit" ]; then
  echo "build-quest: $output is over the APK size guard" >&2
  exit 1
fi
aapt=$(printf '%s\n' "$sdk"/build-tools/*/aapt | sort -V | tail -n 1)
"$aapt" dump badging "$output" > "${output%.apk}.badging.txt"
# Expected package and label come from the constants the build itself uses.
build_cs=Assets/Ashfall/Editor/Playable/R23PlayableBuild.cs
const() { sed -nE "s/.*public const string $1=\"([^\"]+)\".*/\1/p" "$build_cs" | head -n 1; }
app_id=$(const "$id_name"); version=$(const Version); product=$(const ProductName)
test -n "$app_id" && test -n "$version" && test -n "$product"
version_code=$(sed -nE 's/.*public const int VersionCode=([0-9]+);.*/\1/p' "$build_cs" | head -n 1)
test -n "$version_code"
grep -Fq "package: name='$app_id' versionCode='$version_code' versionName='$version'" "${output%.apk}.badging.txt"
# the store wants the plain name under the icon
grep -Fxq "application-label:'$product'" "${output%.apk}.badging.txt"
"$aapt" dump xmltree "$output" AndroidManifest.xml > "${output%.apk}.AndroidManifest.txt"
grep -Eq 'com\.oculus\.intent\.category\.VR' "${output%.apk}.AndroidManifest.txt"
grep -Eq 'android\.hardware\.vr\.headtracking' "${output%.apk}.AndroidManifest.txt"
grep -Eq 'excludeFromRecents.*0xffffffff' "${output%.apk}.AndroidManifest.txt"

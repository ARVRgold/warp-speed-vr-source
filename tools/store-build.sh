#!/usr/bin/env bash
# The package for the Meta store: its own package name, Quest 2, 3 and 3S, signed with the store key. Uploads nothing.
#   tools/store-build.sh <new folder>      run it in a frozen copy (tools/testcopy.sh run ...), like every release build
# Result: <folder>/warp-speed-vr-<version>.apk, packs/ with the four content packs and store-asset-files.json, assets/ (the same packs, for the upload), upload.sh, SHA256SUMS.txt
set -euo pipefail
cd "$(dirname -- "${BASH_SOURCE[0]}")/.."; out=${1:?new folder}; keys=${WARP_KEY_DIR:-/home/you/ashfall/keys/warp-speed-vr}; key=$keys/warp-speed-vr.keystore; pass=$keys/password.txt
test ! -e "$out"; test -s "$key" && test -s "$pass" || { echo "No store key yet: run tools/store-key.sh first" >&2; exit 1; }
version=$(sed -nE 's/.*public const string Version="([^"]+)".*/\1/p' Assets/Ashfall/Editor/Playable/R23PlayableBuild.cs | head -n 1); apk=$out/warp-speed-vr-$version.apk; mkdir -p "$out"
SPEED_STORE=1 SPEED_QUEST_OUTPUT=$apk tools/build-quest.sh
tools=$(ls -d /home/you/Unity/Hub/Editor/6000.6.8f1/Editor/Data/PlaybackEngines/AndroidPlayer/SDK/build-tools/* | sort -V | tail -n 1)
"$tools/apksigner" sign --ks "$key" --ks-key-alias warpspeedvr --ks-pass "file:$pass" --v1-signing-enabled false --v2-signing-enabled true --v3-signing-enabled false --v4-signing-enabled false "$apk"
devices=$("$tools/aapt2" dump xmltree --file AndroidManifest.xml "$apk" | grep -A1 'com.oculus.supportedDevices'); [[ $devices == *'="quest2|quest3|quest3s"'* ]] || { echo "the headset list in the package is not Quest 2, 3 and 3S" >&2; exit 1; }
"$tools/aapt2" dump xmltree --file AndroidManifest.xml "$apk" | grep -E 'screenOrientation\(0x0101001e\)=(\(type 0x10\)0x0|0)$' > /dev/null || { echo "the package is not set to landscape: Meta's upload tool refuses it" >&2; exit 1; }
"$tools/zipalign" -c -p 4 "$apk"; "$tools/apksigner" verify --print-certs "$apk" 2>/dev/null | sed -n 1,2p
if "$tools/apksigner" verify --print-certs "$apk" 2>/dev/null | grep -q "Android Debug"; then echo "still the debug key" >&2; exit 1; fi
rm -rf -- "$out/app-pictures" # already inside the app
mkdir "$out/assets"; for f in "$out"/packs/*.pack; do ln "$f" "$out/assets/"; done; cp "$out/packs/store-asset-files.json" "$out/" # the upload folder holds the packs and nothing else
cat > "$out/upload.sh" <<'U'
#!/usr/bin/env bash
# Sends this build to a release channel of your app. Nothing goes public: it stays in that channel until you submit it for review.
#   ./upload.sh <app id> [channel]        app id and app secret: Developer Dashboard > your app > Development > API. Channel: ALPHA unless you name one.
# Needs ovr-platform-util in this folder: https://developers.meta.com/vr/resources/publish-reference-platform-command-line-utility/
set -euo pipefail; cd "$(dirname -- "${BASH_SOURCE[0]}")"; id=${1:?app id}; channel=${2:-ALPHA}; util=./ovr-platform-util
[ -f "$util" ] || { echo "Download ovr-platform-util for Linux into $(pwd) first" >&2; exit 1; }; chmod +x "$util"
sha256sum -c --quiet SHA256SUMS.txt; apk=$(ls warp-speed-vr-*.apk); read -rsp "App secret: " secret; echo
"$util" upload-quest-build --age-group TEENS_AND_ADULTS --app-id "$id" --app-secret "$secret" --apk "$apk" --assets-dir assets --asset-files-config store-asset-files.json --channel "$channel" --notes "$(basename "$apk" .apk)"
U
chmod +x "$out/upload.sh"; (cd "$out" && find . -type f ! -name SHA256SUMS.txt ! -name '*.log' ! -name '*.txt' | sort | xargs sha256sum > SHA256SUMS.txt); ls -la "$out" "$out/packs"

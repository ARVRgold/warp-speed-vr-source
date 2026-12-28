#!/usr/bin/env bash
# Makes the signing key for the Meta store, once. Every later update of the game must be signed with this same key.
#   tools/store-key.sh            the key and its password file go to /home/you/ashfall/keys/warp-speed-vr (outside git, readable by you only)
# Keep a copy of that whole folder somewhere safe, away from this computer.
set -euo pipefail
folder=${WARP_KEY_DIR:-/home/you/ashfall/keys/warp-speed-vr}; key=$folder/warp-speed-vr.keystore
[ ! -e "$key" ] || { echo "There is a key already: $key. Nothing changed." >&2; exit 1; }
umask 077; mkdir -p "$folder"; pass=$folder/password.txt
[ -s "$pass" ] || head -c 48 /dev/urandom | base64 | tr -dc 'A-Za-z0-9' | head -c 32 > "$pass"
tool=$(ls -d /home/you/Unity/Hub/Editor/6000.6.8f1/Editor/Data/PlaybackEngines/AndroidPlayer/OpenJDK/bin)/keytool
"$tool" -genkeypair -keystore "$key" -storetype PKCS12 -alias warpspeedvr -keyalg RSA -keysize 4096 -validity 12000 -dname "CN=Warp Speed VR" -storepass:file "$pass" -keypass:file "$pass"
"$tool" -list -keystore "$key" -alias warpspeedvr -storepass:file "$pass"
ls -la "$folder"

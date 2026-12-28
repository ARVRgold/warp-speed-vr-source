#!/usr/bin/env bash
# The rules of the M60's lid, checked without Unity: compiles SlapTest.cs against the newest compile check. A few seconds, no picture, no sound.
set -euo pipefail
cd "$(dirname -- "${BASH_SOURCE[0]}")/../../.."; mono=/home/you/Unity/Hub/Editor/6000.6.8f1/Editor/Data/MonoBleedingEdge/bin; managed=/home/you/Unity/Hub/Editor/6000.6.8f1/Editor/Data/Managed/UnityEngine
built=$(ls -dt deliverables/compile-checks/*/editor | while read -r d; do if [ -f "$d/Assembly-CSharp.dll" ]; then echo "$d"; break; fi; done); work=$(mktemp -d /tmp/m60test.XXXX); trap 'rm -rf "$work"' EXIT
refs=(); for f in "$built"/Assembly-CSharp.dll "$built"/Ashfall*.dll; do [ -f "$f" ] && refs+=("-r:$PWD/$f"); done
"$mono/mono" "$mono/../lib/mono/4.5/csc.exe" -nologo -nowarn:1701,1702 -out:"$work/t.exe" "${refs[@]}" -r:"$managed/UnityEngine.CoreModule.dll" tools/speed-weapons/m60/SlapTest.cs
MONO_PATH="$PWD/$built:$managed" "$mono/mono" "$work/t.exe"

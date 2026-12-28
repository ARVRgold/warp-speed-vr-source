#!/usr/bin/env bash
# Room check of AXE, SHIRT CANNON and RECORD SLINGER without Unity: host, two guests and a bot over an in-memory line (R33LanLobby.StageRoomTest.cs).
# usage: tools/speed-weapons/room.sh [report file]     Compiles the project first (about 10 s); builds only under /tmp.
set -euo pipefail
here=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd); project=$(cd -- "$here/../.." && pwd); editor=${SPEED_EDITOR:-/home/you/Unity/Hub/Editor/6000.6.8f1/Editor}
work=$(mktemp -d /tmp/stage-room.XXXXXX); trap 'rm -rf "$work"' EXIT
"$project/tools/compile_check.sh" --mode editor --output "$work/build" > "$work/compile.txt" 2>&1 || { grep -E "error CS" "$work/compile.txt" | head -20; tail -3 "$work/compile.txt"; exit 3; }
export DOTNET_CLI_TELEMETRY_OPTOUT=1 DOTNET_NOLOGO=1 DOTNET_SKIP_FIRST_TIME_EXPERIENCE=1; cp "$here/room/Room.csproj" "$here/room/Program.cs" "$work/"
"$editor/Data/DotNetSdk/dotnet" build "$work/Room.csproj" -c Release -o "$work/bin" -v q --nologo > "$work/build.txt" 2>&1 || { cat "$work/build.txt"; exit 4; }
code=0; "$editor/Data/DotNetSdk/dotnet" "$work/bin/Room.dll" "$work/build/editor" "$editor/Data/Managed/UnityEngine" "$editor/Data/Managed" > "$work/report.txt" 2>&1 || code=$?
cat "$work/report.txt"; if [ -n "${1:-}" ]; then mkdir -p "$(dirname "$1")"; cp "$work/report.txt" "$1"; fi; exit $code

#!/usr/bin/env bash
# Offline tests for the 0.3.0 progression core: store, catalog and award math (golden values from the spec).
# Uses the .NET SDK bundled with the Unity editor; no network, no Unity licence.
set -euo pipefail
here=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
dotnet=${SPEED_DOTNET:-/home/you/Unity/Hub/Editor/6000.6.8f1/Editor/Data/DotNetSdk/dotnet}
export DOTNET_CLI_TELEMETRY_OPTOUT=1 DOTNET_NOLOGO=1 DOTNET_SKIP_FIRST_TIME_EXPERIENCE=1
"$dotnet" run --project "$here/tests/ProgressionTests.csproj" -- "$here/../../Assets/Ashfall/Integration/Playable/Progression/Resources/WarpSpeedProgression.json" "$@"
python3 "$here/../speed-maps/check_seals.py"

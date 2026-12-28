#!/usr/bin/env bash
# Offline tests for report and block (0.3.2): ids, block list, people met, report record, outbox and its delivery, and the owner's
# reader (tools/player-reports.py) against a stand-in for Unity on this computer.
# Uses the .NET SDK bundled with the Unity editor; no network beyond 127.0.0.1, no Unity licence.
set -euo pipefail
here=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
dotnet=${SPEED_DOTNET:-/home/you/Unity/Hub/Editor/6000.6.8f1/Editor/Data/DotNetSdk/dotnet}
export DOTNET_CLI_TELEMETRY_OPTOUT=1 DOTNET_NOLOGO=1 DOTNET_SKIP_FIRST_TIME_EXPERIENCE=1
python3 -B "$here/tests/player_reports_test.py"
"$dotnet" run --project "$here/tests/SafetyTests.csproj" -- "$@"

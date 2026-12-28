#!/usr/bin/env bash
set -euo pipefail
project=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)
cd "$project"
output=${SPEED_DESKTOP_OUTPUT:-$project/deliverables/desktop/SPEED.x86_64}
test ! -e "$output"
mkdir -p "$(dirname -- "$output")"
tools/unity.sh -nographics -quit -buildTarget Linux64 \
  -executeMethod Ashfall.Editor.Playable.R23PlayableBuild.BuildLinux \
  -ashfallVRBuild "$output" ${SPEED_DEEP_PROFILE:+-ashfallDeepProfile true} \
  -logFile "${output%.x86_64}.build.log"
test -x "$output"

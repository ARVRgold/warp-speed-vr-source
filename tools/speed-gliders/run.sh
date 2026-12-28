#!/usr/bin/env bash
# run.sh <id> [--draft]: builds and draws one glider under the shared limits
cd "$(dirname -- "${BASH_SOURCE[0]}")"; exec timeout 280 ../speed-pit/foe.sh ../speed-gliders/build_pit_gliders.py --only "$1" --look "${@:2}"

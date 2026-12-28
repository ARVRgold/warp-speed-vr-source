#!/bin/bash
# Every heavy music job of THE PIT: silent (no sound device), 6 GB at most, one at a time in this lane.   ./music_run.sh <script.py> [args]
[ "${ASHFALL_SILENT:-}" = 1 ] || exec "$(git -C "$(dirname -- "$0")" rev-parse --show-toplevel)/tools/silent.sh" bash "$(readlink -f -- "$0")" "$@"
export PULSE_SINK=ashfall_test_null OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
cd "$(dirname -- "$(readlink -f -- "$0")")"
exec flock /home/you/ashfall/campaign/speed/pit/audio/music/music.lock systemd-run --user --scope -q -p MemoryMax=6G -p MemorySwapMax=0 /home/you/miniconda3/envs/speedaudio/bin/python "$@"

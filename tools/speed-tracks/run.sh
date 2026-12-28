#!/usr/bin/env bash
# Runs a track builder politely: one at a time, 6 GB at most, 10 threads.  run.sh build_x.py [--fast] [...]
cd "$(dirname "$0")" && export OMP_NUM_THREADS="${OMP_NUM_THREADS:-10}"
exec flock /home/you/ashfall/campaign/speed/v030/track.lock systemd-run --user --scope -q -p MemoryMax=6G -p MemorySwapMax=0 python3 "$@"

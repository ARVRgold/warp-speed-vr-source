#!/bin/bash
# Lane S jobs: no sound device, 6 GB at most, one at a time. sfx_run.sh <script.py> [args]
[ "${ASHFALL_SILENT:-}" = 1 ] || exec "$(git -C "$(dirname -- "$0")" rev-parse --show-toplevel)/tools/silent.sh" bash "$(readlink -f -- "$0")" "$@"
L=/home/you/ashfall/campaign/speed/pit/audio/sound; mkdir -p $L/cache/numba
export PULSE_SINK=ashfall_test_null NUMBA_CACHE_DIR=$L/cache/numba OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMBA_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 HF_HUB_OFFLINE=1
exec flock $L/cache/lock systemd-run --user --scope -q -p MemoryMax=6G -p MemorySwapMax=0 -p CPUQuota=400% "${PY:-/home/you/miniconda3/envs/speedaudio/bin/python}" "$@"

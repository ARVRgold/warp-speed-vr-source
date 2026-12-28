#!/bin/bash
[ "${ASHFALL_SILENT:-}" = 1 ] || exec "$(git -C "$(dirname -- "$0")" rev-parse --show-toplevel)/tools/silent.sh" bash "$(readlink -f -- "$0")" "$@"
export PULSE_SINK=ashfall_test_null HF_HUB_OFFLINE=1
# CUDA libraries borrowed read-only from another environment; without them the check runs on the CPU (about 4 minutes)
N=/home/you/miniconda3/envs/mambatm/lib/python3.11/site-packages/nvidia; export LD_LIBRARY_PATH=$N/cublas/lib:$N/cudnn/lib
exec flock /home/you/ashfall/campaign/speed/v030/bake.lock systemd-run --user --scope -q -p MemoryMax=6G -p MemorySwapMax=0 /home/you/miniconda3/envs/meeting-transcribe/bin/python "$(dirname "$0")/hearcheck.py" "$@"

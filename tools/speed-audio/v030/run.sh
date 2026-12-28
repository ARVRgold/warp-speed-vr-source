#!/bin/bash
# Every heavy job goes through here: one at a time on this computer, 6 GB at most, no sound device.
[ "${ASHFALL_SILENT:-}" = 1 ] || exec "$(git -C "$(dirname -- "$0")" rev-parse --show-toplevel)/tools/silent.sh" bash "$(readlink -f -- "$0")" "$@"
export PULSE_SINK=ashfall_test_null
exec flock /home/you/ashfall/campaign/speed/v030/bake.lock systemd-run --user --scope -q -p MemoryMax=6G -p MemorySwapMax=0 /home/you/miniconda3/envs/speedaudio/bin/python "$@"

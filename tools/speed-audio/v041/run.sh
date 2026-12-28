#!/bin/bash
# Every heavy job of the 0.4.1 music goes through here: two at a time at most, 6 GB each, four workers, no sound device.   ./run.sh script.py [args]
[ "${ASHFALL_SILENT:-}" = 1 ] || exec "$(git -C "$(dirname -- "$0")" rev-parse --show-toplevel)/tools/silent.sh" bash "$(readlink -f -- "$0")" "$@"
export PULSE_SINK=ashfall_test_null OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
cd "$(dirname -- "$(readlink -f -- "$0")")"; L=/home/you/ashfall/campaign/speed/v041/music/bake; exec 8>"$L.1.lock" 9>"$L.2.lock"
if flock -n 8; then exec 9>&-; elif flock -n 9; then exec 8>&-; else exec 9>&-; flock 8; fi
for i in $(seq 240); do [ "$(awk '/MemAvailable/{print int($2/1048576)}' /proc/meminfo)" -ge 10 ] && break; sleep 3; done   # 0.5.0: wait for memory instead of pushing others out
exec choom -n 700 -- systemd-run --user --scope -q -p MemoryMax=6G -p MemorySwapMax=0 nice -n 5 /home/you/miniconda3/envs/speedaudio/bin/python "$@"

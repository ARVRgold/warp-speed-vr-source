#!/usr/bin/env bash
# Runs a foe or prop builder (or foe_look.py, foekit_check.py) under the shared limits: at most three heavy builds at a time on this machine, 6 GB and 4 threads each.
#   tools/speed-pit/foe.sh foes/<id>.py --draft --look
set -euo pipefail
cd "$(dirname -- "${BASH_SOURCE[0]}")"
export OMP_NUM_THREADS=4 OPENBLAS_NUM_THREADS=4 NUMBA_NUM_THREADS=4
while true; do
  for slot in 1 2 3; do
    exec 9>"/tmp/ashfall-foe-slot-$slot"
    if flock -n 9; then
      for i in $(seq 120); do [ "$(awk '/MemAvailable/{print int($2/1048576)}' /proc/meminfo)" -ge 8 ] && break; sleep 2; done
      code=0; choom -n 700 -- systemd-run --user --scope -q -p MemoryMax=6G -p MemorySwapMax=0 nice -n 5 /home/you/miniconda3/envs/pit/bin/python "$@" 9>&- || code=$?
      exit $code
    fi
  done
  sleep 1
done

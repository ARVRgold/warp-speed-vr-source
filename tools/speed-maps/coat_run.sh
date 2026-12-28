#!/usr/bin/env bash
# coat_run.sh <command...>: one heavy map job. Waits for 9 GB of available memory first, then for the track lock, then runs with a 6 GB cap.
set -euo pipefail
free_gb() { awk '/MemAvailable/{print int($2/1048576)}' /proc/meminfo; }
exec 8>/home/you/ashfall/campaign/speed/v030/track.lock
for i in $(seq 1 360); do
  if [ "$(free_gb)" -ge 9 ]; then flock 8; [ "$(free_gb)" -ge 9 ] && break; flock -u 8; fi
  [ "$i" = 1 ] && echo "waiting for memory: $(free_gb) GB available" >&2; [ "$i" = 360 ] && { echo "gave up" >&2; exit 3; }; sleep 5
done
if [ "${COAT_NOCAP:-}" = 1 ]; then exec "$@"; fi
exec systemd-run --user --scope -q -p MemoryMax=6G -p MemorySwapMax=0 "$@"

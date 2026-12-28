#!/usr/bin/env bash
# coat_heavy.sh <command...>: one heavy map job. Waits for the track lock, then for 9 GB of available memory, then runs with a 6 GB cap.
set -euo pipefail
exec 8>/home/you/ashfall/campaign/speed/v030/track.lock; flock 8
for i in $(seq 1 100); do
  a=$(awk '/MemAvailable/{print int($2/1048576)}' /proc/meminfo); [ "$a" -ge 9 ] && break
  [ "$i" = 1 ] && echo "waiting: $a GB available" >&2; [ "$i" = 100 ] && { echo "gave up: $a GB available" >&2; exit 3; }; sleep 15
done
if [ "${COAT_NOCAP:-}" = 1 ]; then exec "$@"; fi
exec systemd-run --user --scope -q -p MemoryMax=6G -p MemorySwapMax=0 "$@"

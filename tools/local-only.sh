#!/usr/bin/env bash
# Keep Unity and its subprocesses on loopback plus local Unix sockets.
set -euo pipefail
caller_uid=$(id -u)
caller_gid=$(id -g)
exec unshare --user --map-root-user --net bash -c '
  set -euo pipefail
  ip link set lo up
  uid=$1
  gid=$2
  shift 2
  exec unshare --user --map-user="$uid" --map-group="$gid" "$@"
' fallkeeper-offline "$caller_uid" "$caller_gid" "$@"

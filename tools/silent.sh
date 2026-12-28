#!/usr/bin/env bash
# Runs a command that cannot reach the real speakers.   tools/silent.sh <command> [args...]
# PULSE_SINK is not enough: Unity (FMOD) opens the default output by name and ignores it. So the command gets a mount
# namespace without /dev/snd and without the desktop's PipeWire and Pulse sockets, and a private sound server whose only
# output is a fake one. If that server does not come up, the command does not start.
# ASHFALL_OFFLINE=1 also takes the network away (only 127.0.0.1 and local sockets are left). It used to be a second sandbox inside
# this one (local-only.sh); since the system update of Dec 23 AppArmor allows no sandbox within a sandbox, so this one does both.
set -euo pipefail
here=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
[ $# -gt 0 ] || { echo "silent.sh: which command?" >&2; exit 2; }
if [ "${ASHFALL_SILENT:-}" = 1 ]; then          # already inside
  if [ "${ASHFALL_OFFLINE:-}" = 1 ] && [ "${ASHFALL_SILENT_OFFLINE:-}" != 1 ]; then echo "silent.sh: already in a sandbox that has a network; start this command outside it" >&2; exit 96; fi
  exec "$@"
fi
run=/run/user/$(id -u)
priv=$(mktemp -d /tmp/ashfall-silent.XXXXXX); mkdir -p "$priv/pulse" "$priv/state"
args=(--dev-bind / / --tmpfs /dev/snd --bind "$priv/pulse" "$run/pulse")
[ "${ASHFALL_OFFLINE:-}" = 1 ] && args+=(--unshare-net --setenv ASHFALL_SILENT_OFFLINE 1)
for s in "$run"/pipewire-*; do [ -S "$s" ] && args+=(--ro-bind /dev/null "$s"); done
set +e
bwrap "${args[@]}" --setenv ASHFALL_SILENT 1 --setenv ASHFALL_SILENT_DIR "$priv" --setenv PIPEWIRE_RUNTIME_DIR "$priv" \
  --setenv PULSE_SERVER "unix:$run/pulse/native" --setenv PULSE_SINK ashfall_test_null --unsetenv PULSE_RUNTIME_PATH \
  bash "$here/silent/inside.sh" "$@"
status=$?
rm -rf "$priv"
exit $status

#!/usr/bin/env bash
# Second half of tools/silent.sh, inside the namespace: starts the private sound server, checks it, runs the command.
set -uo pipefail
here=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd); d=$ASHFALL_SILENT_DIR; pids=()
stop() { [ ${#pids[@]} -gt 0 ] && kill "${pids[@]}" 2>/dev/null; wait "${pids[@]}" 2>/dev/null; }
trap stop EXIT; trap 'exit 143' TERM INT HUP
bg() { setpriv --pdeathsig TERM env -u DBUS_SESSION_BUS_ADDRESS XDG_STATE_HOME="$d/state" "$@" >>"$d/log" 2>&1 & pids+=($!); }
bg pipewire -c "$here/pipewire.conf"
for i in $(seq 50); do [ -S "$d/pipewire-0" ] && break; sleep .1; done
bg wireplumber
bg pipewire-pulse
ok=0
for i in $(seq 80); do
  sinks=$(timeout 2 pactl list short sinks 2>/dev/null | awk '{print $2}')
  if [ "$sinks" = ashfall_test_null ]; then ok=1; break; fi; sleep .1
done
if [ $ok = 0 ] || [ -n "$(ls -A /dev/snd 2>/dev/null)" ]; then echo "silent.sh: no private sound server, nothing started. Sinks seen: ${sinks:-none}" >&2; tail -20 "$d/log" >&2; exit 97; fi
"$@" & child=$!
trap 'kill -TERM $child 2>/dev/null; wait $child; exit 143' TERM INT HUP
wait $child; exit $?

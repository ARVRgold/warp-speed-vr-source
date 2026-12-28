#!/usr/bin/env bash
# ENCORE online multiplayer test harness:
# Builds (only if missing or --build) the Linux desktop player into deliverables/desktop-encore-mp/
# via tools/build-desktop.sh, launches host + guests (default 2) on LAN localhost (127.0.0.1) or
# Unity Relay (--mode relay) or offline solo (--mode solo), collects logs to <output-dir>, and
# verifies agreement with tools/encore-mp-check.py. Default output: deliverables/encore-mp-runs/<time>-<mode>/.
# Stops only the PIDs it started (pids.txt in the output dir). Exit: checker status, 1 on timeout, 4 low memory.
# Examples:
#   tools/encore-mp.sh                                  # LAN 127.0.0.1, host + 2 guests
#   tools/encore-mp.sh --mode solo                      # one offline race (pilot check)
#   tools/encore-mp.sh --mode relay                     # host makes a Relay room, 2 guests join by its code
#   tools/encore-mp.sh --mode relay --room-code ABC123  # 2 bots join a room a person hosts (host starts ENCORE)
#
# Usage:
#   tools/encore-mp.sh [options] <output-dir>
# Options:
#   --mode lan|relay|solo   Run mode (default: lan)
#   --build                 Rebuild desktop player even if it already exists
#   --no-build              Refuse to build if desktop player is missing
#   --guests N              Number of guest bots (default: 2; total members = N + 1)
#   --timeout SEC           Per-player limit in seconds (default: 600; a 3-lap race is ~380 s plus boot and results)
#   --fps N                 Target FPS per bot (default: 72, the pilot's tuning rate)
#   --width W               Window width (default: 480)
#   --height H              Window height (default: 270)
#   --headless              Pass -batchmode -nographics (does NOT run the game: the world shader needs a GPU;
#                           the default 480x270 Vulkan window is the low-res mode)
#   --room-code CODE        (relay mode) Join existing room code with guests only
#   --routine NAME          What the scripted players do: encore (default) or club (MIXTAPE, BOOTLEG; R30NetBot.Club.cs)
#                           or room (somebody comes late and watches, AGAIN, NEXT TRACK, the host goes home; R40NetBot.Room.cs)
#   --extra-args "ARGS"     Extra Unity args appended to every player launch
# ENCORE_MP_LINE=45,10,1     LAN mode over a worse line: 45 ms each way, give or take 10, 1 percent of the packets lost (tools/bad-line.py)
set -euo pipefail
all_args=("$@")

project=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)
lock="$project/build.lock"
build_dir="$project/deliverables/desktop-encore-mp"
exe="${ENCORE_MP_EXE:-$build_dir/SPEED.x86_64}"

mode="lan"
force_build=0
no_build=0
guests=2
timeout_sec=600
fps=72
width=480
height=270
headless=0
room_code=""
extra_args=""
routine="encore"
join_at=127.0.0.1
out_dir=""

while [ $# -gt 0 ]; do
  case "$1" in
    --mode) mode="${2:?--mode requires lan|relay|solo}"; shift 2 ;;
    --build) force_build=1; shift ;;
    --no-build) no_build=1; shift ;;
    --guests) guests="${2:?--guests requires integer}"; shift 2 ;;
    --timeout) timeout_sec="${2:?--timeout requires seconds}"; shift 2 ;;
    --fps) fps="${2:?--fps requires integer}"; shift 2 ;;
    --width) width="${2:?--width requires pixels}"; shift 2 ;;
    --height) height="${2:?--height requires pixels}"; shift 2 ;;
    --headless) headless=1; shift ;;
    --room-code) room_code="${2:?--room-code requires code}"; shift 2 ;;
    --wait-lock) shift ;;  # accepted for compatibility: Unity jobs always queue on the shared lock
    --routine) routine="${2:?--routine requires a name}"; shift 2 ;;
    --extra-args) extra_args="${2:-}"; shift 2 ;;
    -h|--help) sed -n '2,24p' "$0"; exit 0 ;;
    -*) echo "encore-mp.sh: unknown option: $1" >&2; exit 2 ;;
    *)
      if [ -n "$out_dir" ]; then
        echo "encore-mp.sh: unexpected extra positional argument: $1" >&2; exit 2
      fi
      out_dir="$1"; shift ;;
  esac
done

case "$mode" in
  lan|relay|solo) ;;
  *) echo "encore-mp.sh: --mode must be lan, relay, or solo (got '$mode')" >&2; exit 2 ;;
esac

if [ -z "$out_dir" ]; then
  out_dir="$project/deliverables/encore-mp-runs/$(date +%Y%m%d-%H%M%S)-$mode"
fi
out_dir=$(realpath -m "$out_dir")

if [ "$mode" = "solo" ]; then
  members=1
else
  members=$((guests + 1))
fi

# ------------------------------------------------------------------ build check
need_build=0
if [ "${ENCORE_MP_BUILT:-}" != 1 ] && { [ "$force_build" -eq 1 ] || [ ! -x "$exe" ]; }; then
  need_build=1
fi

if [ "$need_build" -eq 1 ]; then
  if [ "$no_build" -eq 1 ]; then
    echo "encore-mp.sh: Linux desktop player missing at $exe (and --no-build set)" >&2
    exit 2
  fi
  echo "encore-mp.sh: checking memory before Unity Linux desktop build"
  free -g
  # tools/build-desktop.sh runs tools/unity.sh, which queues on the shared Unity lock ($lock).
  if ! flock -n "$lock" true 2>/dev/null; then
    echo "encore-mp.sh: another Unity job holds $lock; queueing behind it"
  fi
  if [ -e "$build_dir" ]; then
    echo "encore-mp.sh: removing previous build directory $build_dir for clean rebuild"
    rm -rf -- "$build_dir"
  fi
  echo "encore-mp.sh: building Linux desktop player -> $exe"
  set +e
  SPEED_DESKTOP_OUTPUT="$exe" "$project/tools/build-desktop.sh"
  build_status=$?
  set -e
  if [ "$build_status" -ne 0 ]; then
    # R23PlayableBuild throws on any build error; the glcore shader errors of three non-ENCORE shaders count as errors
    # although Unity reports "Build Finished, Result: Success" and the Vulkan player works. Accept only that case.
    if [ -x "$exe" ] && grep -q "Build Finished, Result: Success" "$build_dir/SPEED.build.log"; then
      echo "encore-mp.sh: WARNING build-desktop.sh exit $build_status with a successful player build; errors:" >&2
      grep -E "Shader error|error CS" "$build_dir/SPEED.build.log" | cut -c1-200 >&2 || true
    else
      echo "encore-mp.sh: desktop build failed (exit $build_status); see $build_dir/SPEED.build.log" >&2
      exit "$build_status"
    fi
  fi
  test -x "$exe"
fi

# The build above has its own sandbox. From here on everything runs where no real speaker exists (Unity ignores PULSE_SINK).
[ "${ASHFALL_SILENT:-}" = 1 ] || ENCORE_MP_BUILT=1 exec "$project/tools/silent.sh" "$project/tools/encore-mp.sh" ${all_args[@]+"${all_args[@]}"}

# Room: several agents test at once on this computer (30 GB without swap, a 16 GB card). Starts take turns, and each waits until its games
# fit: about 2.4 GB of the card and 2.6 GB of memory a game (Dec 25: a full card broke two Unitys). After 15 minutes it starts anyway.
wait_for_room() {
  local games="$1" card ram need room=0; need=$((games * 2400 + 1200)); [ "$headless" -eq 1 ] && need=0
  exec 6>/home/you/ashfall/game-start.lock; flock -w 900 6 || true
  for _ in $(seq 180); do
    card=$(nvidia-smi --query-gpu=memory.free --format=csv,noheader,nounits 2>/dev/null | head -1); ram=$(awk '/MemAvailable/{print int($2/1024)}' /proc/meminfo)
    [ "${card:-99999}" -ge "$need" ] && [ "$ram" -ge $((games * 3300 + 2500)) ] && { room=1; break; }; sleep 5
  done
  [ "$room" = 1 ] || { echo "encore-mp.sh: no room for $games games after 15 minutes (memory $ram MB, graphics card $card MB free); not starting" >&2; exit 4; }
  ( exec sleep 25 ) >/dev/null 2>&1 </dev/null &   # keeps the turn while the games take their memory
  exec 6>&-
}

# ------------------------------------------------------------------ audio sink & port check
[ "$(pactl list short sinks | awk '{print $2}')" = ashfall_test_null ] || { echo "encore-mp.sh: a real sound output is reachable; not launching" >&2; exit 97; }

if [ "$mode" = "lan" ]; then
  python3 -c '
import socket, sys
s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
try:
    s.bind(("0.0.0.0", 24760))
except OSError as e:
    print(f"encore-mp.sh: UDP 24760 is already in use ({e})", file=sys.stderr)
    sys.exit(2)
finally:
    s.close()
'
fi

# Each player takes ~1.4 GiB RSS: wait (up to 15 min) for members*2+2 GiB available, as other agents' Unity jobs come and go.
need_gib=$((members * 2 + 2))
for i in $(seq 1 60); do
  avail_gib=$(awk '/MemAvailable:/{printf "%d", $2/1048576}' /proc/meminfo)
  [ "$avail_gib" -ge "$need_gib" ] && break
  [ "$i" -eq 60 ] && { echo "encore-mp.sh: only ${avail_gib} GiB available after 15 min (need ${need_gib}); not launching" >&2; exit 4; }
  [ "$i" -eq 1 ] && echo "encore-mp.sh: ${avail_gib} GiB available, need ${need_gib}; waiting"
  sleep 15
done

mkdir -p "$out_dir"
echo "encore-mp.sh: mode=$mode members=$members timeout=${timeout_sec}s fps=$fps out=$out_dir"
free -g

# ------------------------------------------------------------------ PID-scoped cleanup
pids=()
roles=()
cleanup() {
  local alive=0
  for pid in "${pids[@]}"; do
    if kill -0 "$pid" 2>/dev/null; then
      kill -TERM "$pid" 2>/dev/null || true
      alive=1
    fi
  done
  if [ "$alive" -eq 1 ]; then
    local end=$((SECONDS + 5))
    while [ "$SECONDS" -lt "$end" ]; do
      local still=0
      for pid in "${pids[@]}"; do
        if kill -0 "$pid" 2>/dev/null; then still=1; break; fi
      done
      [ "$still" -eq 0 ] && break
      sleep 0.2
    done
    for pid in "${pids[@]}"; do
      if kill -0 "$pid" 2>/dev/null; then
        kill -KILL "$pid" 2>/dev/null || true
      fi
    done
  fi
  for pid in "${pids[@]}"; do
    wait "$pid" 2>/dev/null || true
  done
}
trap cleanup EXIT
trap 'exit 130' INT
trap 'exit 143' TERM

write_player_name_pref() {
  local home_dir="$1"
  local display_name="$2"
  local b64
  b64=$(printf '%s' "$display_name" | base64 -w 0)
  # Unity writes Linux PlayerPrefs under $XDG_CONFIG_HOME/unity3d/<Company>/<Product>/prefs; the built player's
  # app.info holds company and product (line 1 and 2). The bot also sets the name with -ashfallNetBotName.
  local company product
  company=$(sed -n 1p "${exe%.x86_64}_Data/app.info" 2>/dev/null || true)
  product=$(sed -n 2p "${exe%.x86_64}_Data/app.info" 2>/dev/null || true)
  for subdir in "${company:-unknown}/${product:-unknown}"; do
    local pdir="$home_dir/unity3d/$subdir"
    mkdir -p "$pdir"
    cat > "$pdir/prefs" <<EOF
<unity_prefs version_major="1" version_minor="1">
	<pref name="ashfall.r26.player-name.v1" type="string">${b64}</pref>
</unity_prefs>
EOF
  done
}

launch_peer() {
  local role="$1"
  local display_name="$2"
  shift 2
  local home_dir="$out_dir/${role}-home"
  write_player_name_pref "$home_dir" "$display_name"
  local cmd=(
    "$exe"
    -screen-fullscreen 0
    -screen-width "$width"
    -screen-height "$height"
    -logFile "$out_dir/${role}.player.log"
    -ashfallNetBotLog "$out_dir/${role}.jsonl"
    -ashfallNetBotRoutine "$routine"
    -ashfallNetBotName "$display_name"
    -ashfallNetBotSeconds "$timeout_sec"
    -ashfallNetBotFps "$fps"
    -ashfallNetBotPerf "${ENCORE_MP_PERF-off}"
  )
  if [ "$headless" -eq 1 ]; then
    cmd+=(-batchmode -nographics)
  fi
  cmd+=("$@")
  if [ -n "$extra_args" ]; then
    # shellcheck disable=SC2206
    cmd+=($extra_args)
  fi
  # ENCORE_MP_ROLE_ARGS="host=-a b|guest1=-c d": arguments for one copy only.
  local part parts; IFS='|' read -r -a parts <<< "${ENCORE_MP_ROLE_ARGS:-}"
  for part in ${parts[@]+"${parts[@]}"}; do
    # shellcheck disable=SC2206
    if [ "${part%%=*}" = "$role" ]; then cmd+=(${part#*=}); fi
  done
  local pre=(); if [ "$role" = host ] && [ "$mode" = lan ] && [ -n "${ENCORE_MP_LINE:-}" ]; then gcc -shared -fPIC -O1 -o "$out_dir/bad-line-host.so" "$project/tools/bad-line-host.c" -ldl; pre=(LD_PRELOAD="$out_dir/bad-line-host.so"); fi
  env XDG_CONFIG_HOME="$home_dir" ${pre[@]+"${pre[@]}"} "${cmd[@]}" >"$out_dir/${role}.stdout.log" 2>&1 &
  local pid=$!
  pids+=("$pid")
  roles+=("$role")
  printf '%s %s\n' "$role" "$pid" >> "$out_dir/pids.txt"
  echo "encore-mp.sh: started $role ($display_name) pid=$pid"
}

wait_for_host_ready() {
  local host_pid="$1"
  local host_log="$out_dir/host.jsonl"
  local host_player="$out_dir/host.player.log"
  local deadline=$((SECONDS + 180))
  while [ "$SECONDS" -lt "$deadline" ]; do
    if ! kill -0 "$host_pid" 2>/dev/null; then
      echo "encore-mp.sh: host exited early before opening room (see $host_player)" >&2
      return 1
    fi
    if [ "$mode" = "relay" ]; then
      local code
      code=$(grep -oE '(ENCORE-MP-ROOM|online=RoomCode) code=[A-Z0-9]+' "$host_log" "$host_player" 2>/dev/null | head -1 | sed 's/.*code=//' || true)
      if [ -n "$code" ]; then
        room_code="$code"
        echo "encore-mp.sh: host created Relay room code=$room_code"
        return 0
      fi
    else
      if grep -q '"kind":"lobby-state","detail":"Hosting' "$host_log" 2>/dev/null; then
        sleep 1
        echo "encore-mp.sh: host listening on LAN 127.0.0.1:24760"
        if [ -n "${ENCORE_MP_LINE:-}" ]; then python3 "$project/tools/bad-line.py" "$ENCORE_MP_LINE" > "$out_dir/line.txt" 2>&1 & line_pid=$!; pids+=("$line_pid"); roles+=(line); echo "line $line_pid" >> "$out_dir/pids.txt"; join_at=127.0.0.2; sleep .5; cat "$out_dir/line.txt"; fi   # a worse connection between the guests and the host
        return 0
      fi
    fi
    sleep 0.5
  done
  echo "encore-mp.sh: timed out waiting for host room readiness" >&2
  return 1
}

# ------------------------------------------------------------------ launch
: > "$out_dir/pids.txt"

wait_for_room "$members"
if [ "$mode" = "solo" ]; then
  launch_peer "solo" "SOLO" -ashfallNetBot solo
elif [ "$mode" = "lan" ]; then
  launch_peer "host" "HOST" -ashfallNetBot host -ashfallNetBotMembers "$members"
  host_pid="${pids[0]}"
  wait_for_host_ready "$host_pid"
  for i in $(seq 1 "$guests"); do
    late=()
    # match: with ENCORE_MP_LATE=40 the last guest comes 40 seconds after the match began.
    if [ "$routine" = match ] && [ -n "${ENCORE_MP_LATE:-}" ] && [ "$i" -eq "$guests" ]; then late=(-ashfallNetBotLate true); for k in $(seq 1 240); do grep -q "${ENCORE_MP_LATE_WHEN:-\"kind\":\"m-match\"}" "$out_dir/host.jsonl" 2>/dev/null && break; sleep 1; done; sleep "$ENCORE_MP_LATE"; fi
    launch_peer "guest${i}" "GUEST ${i}" -ashfallNetBot join "$join_at" ${late[@]+"${late[@]}"}
    sleep 2
    # room: the second guest comes when the race is already on.
    if [ "$routine" = room ] && [ "$i" -eq 1 ]; then for k in $(seq 1 120); do grep -q '"kind":"room-race"' "$out_dir/host.jsonl" 2>/dev/null && break; sleep 1; done; fi
  done
elif [ "$mode" = "relay" ]; then
  if [ -z "$room_code" ]; then
    launch_peer "host" "HOST" -ashfallNetBot host -ashfallNetBotOnline true -ashfallNetBotMembers "$members"
    host_pid="${pids[0]}"
    wait_for_host_ready "$host_pid"
  else
    room_code=$(printf '%s' "$room_code" | tr 'a-z' 'A-Z')
    echo "encore-mp.sh: joining existing Relay room code=$room_code with $guests guests"
  fi
  for i in $(seq 1 "$guests"); do
    launch_peer "guest${i}" "GUEST ${i}" -ashfallNetBot join-code "$room_code"
    sleep 3
  done
fi

# ------------------------------------------------------------------ wait for finish
deadline=$((SECONDS + timeout_sec + 60))
timed_out=0
while true; do
  any_alive=0
  for pid in "${pids[@]}"; do
    [ "$pid" = "${line_pid:-}" ] && continue
    if kill -0 "$pid" 2>/dev/null; then
      any_alive=1
      break
    fi
  done
  [ "$any_alive" -eq 0 ] && break
  # Somebody else on this computer may need the memory all at once: then these games go, not theirs.
  if [ "$(awk '/MemAvailable/{print int($2/1024)}' /proc/meminfo)" -lt 1800 ]; then low=$((${low:-0} + 1)); else low=0; fi
  if [ "$low" -ge 2 ]; then echo "encore-mp.sh: the computer is running out of memory; stopping my games" >&2; cleanup; exit 4; fi
  if [ "$SECONDS" -ge "$deadline" ]; then
    echo "encore-mp.sh: overall timeout reached (${timeout_sec}s + 60s grace); stopping launched peers" >&2
    timed_out=1
    break
  fi
  sleep 1
done

cleanup

# ------------------------------------------------------------------ run checker
checker_members="$members"
if [ "$mode" = "relay" ] && [ -n "$room_code" ] && [ ! -f "$out_dir/host.jsonl" ]; then
  checker_members="$guests"
fi

if [ "$routine" = pit ]; then python3 -I "$project/tools/speed-pit/pit-mp-check.py" "$out_dir"; exit; fi
if [ "$routine" = match ]; then python3 -I "$project/tools/match-mp-check.py" "$out_dir"; exit; fi
if [ "$routine" = room ]; then python3 -I "$project/tools/room-mp-check.py" "$out_dir"; exit; fi
if [ "$routine" = club ]; then python3 -I "$project/tools/club-mp-check.py" "$out_dir"; exit; fi
set +e
python3 -I "$project/tools/encore-mp-check.py" "$out_dir" --mode "$mode" --members "$checker_members"
check_status=$?
set -e

if [ "$timed_out" -ne 0 ]; then
  echo "encore-mp.sh: run timed out; logs at $out_dir" >&2
  exit 1
fi
exit "$check_status"

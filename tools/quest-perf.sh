#!/usr/bin/env bash
# Frame rates on a connected Quest: every map, every track and two nights in one launch (Diagnostics/R30PerfTour.cs).
#   tools/quest-perf.sh <output dir> [all|maps|tracks|<map id>,track:<id>,night:<map id>] [seconds per stop]
# The tour is silent and uses a throwaway profile. The headset may lie on a desk: the wear sensor is overridden meanwhile.
set -euo pipefail
out=${1:?output dir}; list=${2:-all}; secs=${3:-22}; app=org.example.warpspeed.v030
mkdir -p "$out"
[ "$(adb devices | grep -cw device)" -eq 1 ] || { echo "quest-perf: exactly one headset must be connected and trusted" >&2; exit 1; }
adb shell pm path "$app" | grep -q package: || { echo "quest-perf: $app is not installed" >&2; exit 1; }
log=
restore() { [ -z "$log" ] || kill "$log" 2>/dev/null || true; adb shell am force-stop "$app" || true; adb shell am broadcast -a com.oculus.vrpowermanager.automation_disable >/dev/null || true; }
trap restore EXIT
adb shell am broadcast -a com.oculus.vrpowermanager.prox_close >/dev/null
adb shell am force-stop "$app"; adb logcat -c
activity=$(adb shell cmd package resolve-activity --brief "$app" | tail -n 1 | tr -d '\r')
adb shell am start -n "$activity" --es ashfall_perf_tour "$list" --es ashfall_perf_seconds "$secs" >/dev/null
# Ends by itself when the tour reports, fails, or the game goes away.
timeout 3000 adb logcat -v time Unity:I AndroidRuntime:E VrApi:I '*:S' > "$out/logcat.txt" & log=$!
started=$SECONDS
while kill -0 "$log" 2>/dev/null; do
  sleep 5
  if grep -aqE 'PERFTOUR (COMPLETE|FAILED)' "$out/logcat.txt"; then break; fi
  if [ $((SECONDS - started)) -gt 45 ] && ! grep -aq PERFTOUR "$out/logcat.txt"; then
    echo "quest-perf: the game started but no stop has begun. The headset probably shows its boundary dialog: put it on, confirm the boundary, and run this again" >&2; break
  fi
  if [ $((SECONDS - started)) -gt 60 ] && ! adb shell pidof "$app" >/dev/null; then echo "quest-perf: the game stopped" >&2; break; fi
done
kill "$log" 2>/dev/null || true
grep -a PERFTOUR "$out/logcat.txt" | sed 's/^.*PERFTOUR /PERFTOUR /' | tee "$out/tour.txt"
adb shell "ls -t /sdcard/Android/data/$app/files/perftour-*.txt | head -n 1" | tr -d '\r' | xargs -r -I{} adb pull {} "$out/" >/dev/null || true
python3 - "$out/tour.txt" <<'PY'
import re, sys
bad = 0; rows = 0
for line in open(sys.argv[1], errors='replace'):
    m = re.search(r'RESULT (\S+) (.*)', line)
    if not m: continue
    rows += 1
    if 'FAILED' in m[2]: bad += 1; print('BAD ', m[1], m[2]); continue
    v = dict(kv.split('=', 1) for kv in m[2].split() if '=' in kv)
    f = lambda k: float(re.match(r'[-0-9.]+', v[k])[0])
    why = [w for w, no in (('average under 71 fps', f('fps') < 71), ('more than 1% late frames', f('late') > 1), ('start stall over 100 ms', f('start') > 100)) if no]
    if why: bad += 1; print('BAD ', m[1], ', '.join(why))
print(('PASS' if rows and not bad else 'FAIL'), rows, 'stops,', bad, 'below the bar')
PY

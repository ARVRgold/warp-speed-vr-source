#!/usr/bin/env bash
# A second copy of the project for test runs, so code can be edited while tests wait in line.
#   tools/testcopy.sh bless <check name> [--mode editor]   compile check; if it passes, this state is what test runs will use
#   tools/testcopy.sh run <command> [args...]              bring the test copy to the last blessed state, then run a command inside it
#   tools/testcopy.sh make                                 build the copy (first time only)
# Code and settings are real copies. StreamingAssets (2 GB of maps and tracks) are hard links, so they cost no space.
set -euo pipefail
here=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)
copy=${SPEED_TESTCOPY:-/home/you/ashfall/speed-testcopy}
good=$copy.good
snap() { # from to
  mkdir -p "$2/Assets"
  rsync -a --delete --exclude '/StreamingAssets/' "$1/Assets/" "$2/Assets/"
  for d in Packages ProjectSettings; do rsync -a --delete "$1/$d/" "$2/$d/"; done
  mkdir -p "$2/tools"; rsync -a --delete --include '/*.sh' --include '/*.py' --include '/silent/***' --include '/speed-maps/' --include '/speed-maps/*.sh' --include '/speed-maps/*.py' --exclude '*' "$1/tools/" "$2/tools/"
}
case "${1:?bless, run or make}" in
make)
  mkdir -p "$copy/Library"
  exec 9>"$here/build.lock"; flock 9
  rsync -a --exclude '/Bee/' --exclude '/PlayerDataCache/' --exclude '/BuildHistory/' --exclude '/SplashScreenCache/' --exclude '/*.pid' --exclude '/*-lock' "$here/Library/" "$copy/Library/"
  ;;
bless)
  name=${2:?check name}; mode=both; [ "${3:-}" = --mode ] && mode=$4
  out=$here/deliverables/compile-checks/$name
  "$here/tools/compile_check.sh" --mode "$mode" --output "$out" 2>&1 | grep -v '^\[' | sort -u | head -40 | tee /tmp/ashfall-bless.$$ || true
  if grep -q '^PASS' /tmp/ashfall-bless.$$; then
    exec 8>"$copy.good.lock"; flock 8
    snap "$here" "$good"; echo "blessed: $name" | tee "$good/STATE"
    for k in editor player; do if [ -d "$out/$k" ]; then rm -r -- "${out:?}/${k:?}"; fi; done
  else echo "NOT blessed"; rm -f /tmp/ashfall-bless.$$; exit 1; fi
  rm -f /tmp/ashfall-bless.$$
  ;;
run)
  shift
  exec 7>"$copy.run.lock"; flock 7
  ( exec 8>"$copy.good.lock"; flock 8; snap "$good" "$copy"; cp "$good/STATE" "$copy/STATE" )
  sed -i 's/^  productName: .*/  productName: Warp Speed Test/' "$copy/ProjectSettings/ProjectSettings.asset"      # its own saved data
  mkdir -p "$copy/Assets/StreamingAssets"
  rsync -a --delete --link-dest="$here/Assets/StreamingAssets/" "$here/Assets/StreamingAssets/" "$copy/Assets/StreamingAssets/"
  # Another agent's Unity and heavy bakes share this machine: wait for memory instead of pushing them out.
  for i in $(seq 90); do [ "$(awk '/MemAvailable/{print int($2/1048576)}' /proc/meminfo)" -ge 9 ] && break; sleep 20; done
  cd "$copy"; "$@"
  ;;
*) echo "bless, run or make" >&2; exit 2 ;;
esac

#!/usr/bin/env bash
# Pacing check (spec section 13): weak, average and strong players through the live catalog, using the game's own
# award code. Prints minutes to each level and the unlock timeline; exits 1 if the pacing rules fail.
set -euo pipefail
here=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
exec "$here/test.sh" pacing "$@"

#!/bin/bash
# prev.sh <res> <samples> scene:frames ... : previews, two scenes at a time
cd "$(dirname "$0")"; res=$1; smp=$2; shift 2
printf '%s\n' "$@" | xargs -P 3 -I{} bash -c 's="{}"; timeout 100 ${BPY:-python} render.py ${s%%:*} --frames ${s##*:} $PV --res '$res' --samples '$smp' 2>&1 | grep -vE "HIPEW|Saved" | tail -12'

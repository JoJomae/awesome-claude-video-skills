#!/bin/bash
# Film-level foot-lock check (Warden rule 38), run on the RENDERED mp4 after every encode.
# usage: footlock_check.sh <render.mp4> <work_dir> [cues.json]   (default cues: <work_dir>/../build/cues.json, written by render.sh)
# 1) lays out shot 22 in the browser (mtest film) and records the screen-pixel positions of the foot pivots,
#    world ground anchors and the walker's root; 2) footlock_film.py tracks the boots in the mp4 and compares.
set -e
HERE="$(cd "$(dirname "$0")" && pwd)"; MP4="$1"; W="$2"; mkdir -p "$W"; CUES="${3:-$W/../build/cues.json}"
BUILD="$W/build_fl" "$HERE/build.sh" >/dev/null
read T0 T1 < <(python3 -c "import json;c=json.load(open('$CUES'));import math;a=math.ceil(c['morning']*30)/30;print(a, c['write'])")
node "$HERE/mtest.js" "$W/build_fl" "$W/fl_joints" film $T0 $T1 30 >/dev/null
python3 "$HERE/footlock_film.py" "$MP4" "$W/fl_joints/joints.json" "$W/footlock" | tee "$W/footlock.txt" | head -1

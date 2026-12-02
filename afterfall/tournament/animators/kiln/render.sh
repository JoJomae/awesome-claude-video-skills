#!/bin/bash
# KILN: full rebuild of the AFTERFALL trailer.
#   ./render.sh [version]      -> ../../submissions/kiln_v<version>.mp4 (default 3)
# Needs: python3.13 venv at $WORK/venv with `bpy scipy numpy pillow` (see NOTES.md).
set -e
HERE=$(cd "$(dirname "$0")" && pwd)
WORK=${WORK:-/tmp/afterfall-kiln}; export WORK
V=${1:-3}
PY="$WORK/venv/bin/python"
if [ ! -x "$PY" ]; then
  python3.13 -m venv "$WORK/venv"
  "$PY" -m pip install --cache-dir "$WORK/pipcache" bpy scipy numpy pillow
fi
# STAGES: any of "compare shots audio assemble check" (default: all). e.g. STAGES="assemble check" ./render.sh 2
STAGES=${STAGES:-"compare shots audio assemble check"}
OUT="$HERE/../../submissions/kiln_v$V.mp4"
has() { [[ " $STAGES " == *" $1 "* ]]; }
has compare  && "$PY" "$HERE/compare.py"                               # rig-vs-sheet comparison sheets ($WORK/compare)
has shots    && "$PY" "$HERE/shots.py" all                             # build rigs/sets + Blender/Cycles 3D shots
has audio    && "$PY" "$HERE/audio.py"                                 # synthesised score
has assemble && "$PY" "$HERE/assemble.py" "$OUT"                       # edit, grade, grain, encode
if has check; then                                                     # Critic toolkit self-check
  python3 "$HERE/../../../critic/critique.py" "$OUT" --out "$WORK/selfcheck"
  python3 -c "import json,sys; d=json.load(open('$WORK/selfcheck/stats.json')); print('inspector_pass', d['inspector_pass']); sys.exit(0 if d['inspector_pass'] else 1)"
fi

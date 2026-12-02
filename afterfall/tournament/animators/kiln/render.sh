#!/bin/bash
# KILN: full rebuild of the AFTERFALL trailer.
#   ./render.sh [version]      -> ../../submissions/kiln_v<version>.mp4 (default 2)
# Needs: python3.13 venv at $WORK/venv with `bpy scipy numpy pillow` (see NOTES.md).
set -e
HERE=$(cd "$(dirname "$0")" && pwd)
WORK=${WORK:-/tmp/afterfall-kiln}; export WORK
V=${1:-2}
PY="$WORK/venv/bin/python"
if [ ! -x "$PY" ]; then
  python3.13 -m venv "$WORK/venv"
  "$PY" -m pip install --cache-dir "$WORK/pipcache" bpy scipy numpy pillow
fi
"$PY" "$HERE/shots.py" all                                             # Blender/Cycles 3D shots
"$PY" "$HERE/audio.py"                                                 # synthesised score
"$PY" "$HERE/assemble.py" "$HERE/../../submissions/kiln_v$V.mp4"       # edit, grade, grain, encode

#!/bin/bash
# KILN: full rebuild of the AFTERFALL trailer.
#   ./render.sh [version]      -> ../../submissions/kiln_v<version>.mp4 (default 1)
# Needs: python3.13 venv at $WORK/venv with `bpy rembg[cpu] scipy numpy pillow` (see NOTES.md).
set -e
HERE=$(cd "$(dirname "$0")" && pwd)
WORK=${WORK:-/tmp/afterfall-kiln}; export WORK
V=${1:-1}
PY="$WORK/venv/bin/python"
if [ ! -x "$PY" ]; then
  python3.13 -m venv "$WORK/venv"
  "$PY" -m pip install --cache-dir "$WORK/pipcache" bpy "rembg[cpu]" scipy numpy pillow
fi
export U2NET_HOME="$WORK/u2net"
[ -f "$WORK/cut/glassback.png" ] || "$PY" "$HERE/prep_cutouts.py"    # creature cut-outs from the sheets
"$PY" "$HERE/shots.py" all                                             # Blender/Cycles 3D shots
"$PY" "$HERE/audio.py"                                                 # synthesised score
"$PY" "$HERE/assemble.py" "$HERE/../../submissions/kiln_v$V.mp4"       # edit, grade, grain, encode

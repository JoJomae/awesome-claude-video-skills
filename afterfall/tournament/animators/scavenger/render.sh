#!/usr/bin/env bash
# Rebuild the scavenger AFTERFALL trailer. Tools are installed into a venv in /tmp (kept out of the repo).
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
export CACHE=${CACHE:-/tmp/afterfall-scavenger}
export U2NET_HOME=$CACHE/u2net PIP_CACHE_DIR=$CACHE/pipcache OMP_NUM_THREADS=2
mkdir -p "$CACHE/models"
if [ ! -x "$CACHE/venv/bin/python" ]; then
  python3 -m venv --system-site-packages "$CACHE/venv"
  "$CACHE/venv/bin/pip" install -q "opencv-contrib-python-headless<5" scikit-image opensimplex rembg moviepy
  "$CACHE/venv/bin/pip" uninstall -y -q opencv-python-headless || true
  "$CACHE/venv/bin/pip" install -q --force-reinstall --no-deps "opencv-contrib-python-headless<5"
fi
[ -f "$CACHE/models/EDSR_x4.pb" ] || curl -sSfL -o "$CACHE/models/EDSR_x4.pb" https://raw.githubusercontent.com/Saafke/EDSR_Tensorflow/master/models/EDSR_x4.pb
"$CACHE/venv/bin/python" "$HERE/prep_assets.py"          # crop + EDSR x4 + rembg cut-outs (cached)
cd "$HERE" && VER=${VER:-1} WORKERS=${WORKERS:-2} "$CACHE/venv/bin/python" -W ignore render.py

#!/usr/bin/env bash
# Rebuild the scavenger AFTERFALL trailer. Tools are installed into a venv in /tmp (kept out of the repo).
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
export CACHE=${CACHE:-/tmp/afterfall-scavenger}
export PIP_CACHE_DIR=$CACHE/pipcache OMP_NUM_THREADS=2
if [ ! -x "$CACHE/venv/bin/python" ]; then
  python3 -m venv --system-site-packages "$CACHE/venv"
  "$CACHE/venv/bin/pip" install -q "opencv-python-headless<5" opensimplex pymunk
fi
cd "$HERE" && VER=${VER:-2} WORKERS=${WORKERS:-2} "$CACHE/venv/bin/python" -W ignore render.py

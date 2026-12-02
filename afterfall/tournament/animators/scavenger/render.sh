#!/usr/bin/env bash
# One command, whole pipeline: ./render.sh <version>
# venv + tools -> compare sheets -> score -> frames -> encode -> mux -> critique.py self-check.
# Exits non-zero if the self-check reports inspector_pass: false.
set -euo pipefail
VER=${1:-3}
HERE="$(cd "$(dirname "$0")" && pwd)"
export CACHE=${CACHE:-/tmp/afterfall-scavenger}
export PIP_CACHE_DIR=$CACHE/pipcache OMP_NUM_THREADS=2
if [ ! -x "$CACHE/venv/bin/python" ]; then
  python3 -m venv --system-site-packages "$CACHE/venv"
  "$CACHE/venv/bin/pip" install -q "opencv-python-headless<5" opensimplex pymunk
fi
cd "$HERE" && WORKERS=${WORKERS:-2} "$CACHE/venv/bin/python" -W ignore render.py --version "$VER"

#!/usr/bin/env bash
# MARROW: one-command render. Usage: ./render.sh <version>   (exits non-zero if the Inspector fails)
set -euo pipefail
cd "$(dirname "$0")"
exec python3 render.py --version "${1:-3}"

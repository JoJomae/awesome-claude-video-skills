#!/bin/bash
# Assemble the scene into the build dir (grain textures + html/js). Creatures are authored rigs in scene/rigs.js.
set -e
HERE="$(cd "$(dirname "$0")" && pwd)"
B=${BUILD:-/tmp/afterfall-vellum/build}
mkdir -p "$B"
[ -f "$B/grain.png" ] || python3 "$HERE/grain.py" "$B"
cp "$HERE"/scene/*.html "$HERE"/scene/*.js "$B/"

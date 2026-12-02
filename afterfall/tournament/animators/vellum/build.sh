#!/bin/bash
# Assemble the scene into the build dir (traced creatures, grain, html/js).
set -e
HERE="$(cd "$(dirname "$0")" && pwd)"
B=${BUILD:-/tmp/afterfall-vellum/build}
mkdir -p "$B"
[ -f "$B/creatures.json" ] || OMP_NUM_THREADS=2 python3 "$HERE/trace.py" "$B/creatures.json"
[ -f "$B/grain.png" ] || python3 "$HERE/grain.py" "$B"
python3 -c "import sys;d=open(sys.argv[1]).read();open(sys.argv[2],'w').write('window.CREATURES='+d+';')" "$B/creatures.json" "$B/creatures.js"
cp "$HERE"/scene/*.html "$HERE"/scene/*.js "$B/"

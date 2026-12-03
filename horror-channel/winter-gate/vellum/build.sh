#!/bin/bash
# Assemble the scene into the build dir: grain textures, narration timing (vo/timing.json -> timing.js), html/js.
set -e
HERE="$(cd "$(dirname "$0")" && pwd)"
B=${BUILD:-$(cd "$HERE/.." && pwd)/work/build}
mkdir -p "$B"
[ -f "$B/grain.png" ] || python3 "$HERE/grain.py" "$B"
python3 -c "import json,sys; d=json.load(open(sys.argv[1])); [p.pop('wav') for p in d['paras']]; print('const VO = ' + json.dumps(d) + ';')" "$HERE/vo/timing.json" > "$B/timing.js"
cp "$HERE"/scene/*.html "$HERE"/scene/*.js "$B/"

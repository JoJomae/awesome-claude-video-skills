#!/bin/bash
# VELLUM / THE WINTER GATE: full rebuild + render of the 3-minute test.
#   ./render.sh [outdir]   (default: the session scratchpad test3min dir)
# Steps: narration (skipped if vo/timing.json exists; FORCE_TTS=1 to redo) -> build -> cues.json -> audio mix
#        -> frames (4 Chromium workers) -> encode -> inspector self-check -> contact sheet.
set -e
HERE="$(cd "$(dirname "$0")" && pwd)"
OUT=${1:-/tmp/claude-0/-home-user-awesome-claude-video-skills/481fd814-9625-59e6-bbbe-1b1b2a3b9f2d/scratchpad/test3min}
VER=${VER:-v1}
WORK=${WORK:-$(cd "$HERE/.." && pwd)/work}   # durable (survives container restarts); FRESH=1 re-renders all frames
export BUILD=$WORK/build
mkdir -p "$OUT" "$WORK"
if [ ! -f "$HERE/vo/timing.json" ] || [ -n "$FORCE_TTS" ]; then python3 "$HERE/tts.py" am_michael 0.92; fi
"$HERE/build.sh"
node -e "
const fs=require('fs'),vm=require('vm');const B=process.argv[1];const ctx={Math,console};vm.createContext(ctx);
for(const f of ['lib.js','timing.js','cues.js'])vm.runInContext(fs.readFileSync(B+'/'+f,'utf8'),ctx);
fs.writeFileSync(B+'/cues.json',vm.runInContext('JSON.stringify(CUES)',ctx));" "$BUILD"
python3 "$HERE/audio.py" "$WORK/mix.partial.wav" "$BUILD/cues.json" "$HERE/vo/timing.json" && mv "$WORK/mix.partial.wav" "$WORK/mix.wav"
# "$BUILD/cues.json" "$HERE/vo/timing.json"
DUR=$(python3 -c "import json;print(json.load(open('$HERE/vo/timing.json'))['total'])")
[ -n "$FRESH" ] && rm -rf "$WORK/frames"; mkdir -p "$WORK/frames"; rm -f "$WORK"/frames/*.tmp.jpg
node "$HERE/render.js" "$BUILD" frames "$WORK/frames" 30 $DUR ${WORKERS:-4}
ffmpeg -y -loglevel error -framerate 30 -i "$WORK/frames/f%05d.jpg" -i "$WORK/mix.wav" \
  -vf "curves=all=${CURVE:-0/0 0.25/0.28 0.5/0.55 1/1},format=yuv420p" -c:v libx264 -preset slow -crf ${CRF:-23} -threads 4 \
  -c:a aac -b:a 192k -ar 48000 -movflags +faststart -t $DUR "$WORK/encode.partial.mp4"
mv "$WORK/encode.partial.mp4" "$OUT/winter_gate_test_$VER.mp4"
ls -la "$OUT/winter_gate_test_$VER.mp4"
SHEET=contact_sheet.png; [ "$VER" != v1 ] && SHEET=contact_sheet_$VER.png
python3 "$HERE/inspect3min.py" "$OUT/winter_gate_test_$VER.mp4" --out "$WORK/selfcheck" --sheet "$OUT/$SHEET"
# v3: film-level foot-lock check on the rendered mp4 (never on the test rig alone). Non-fatal here; read footlock.txt.
"$HERE/footlock_check.sh" "$OUT/winter_gate_test_$VER.mp4" "$WORK/footlock_check" || echo "FOOT-LOCK CHECK FAILED: see $WORK/footlock_check/footlock.txt"

#!/bin/bash
# VELLUM: full rebuild + render of the AFTERFALL trailer.
#   ./render.sh [version]     -> ../../submissions/vellum_v<version>.mp4  (default 1)
set -e
HERE="$(cd "$(dirname "$0")" && pwd)"
V=${1:-1}
WORK=/tmp/afterfall-vellum
export BUILD=$WORK/build
DUR=67
"$HERE/build.sh"
OMP_NUM_THREADS=2 python3 "$HERE/audio.py" "$WORK/score.wav" $DUR
rm -rf "$WORK/frames"; mkdir -p "$WORK/frames"
node "$HERE/render.js" "$BUILD" frames "$WORK/frames" 30 $DUR 2
OUT="$HERE/../../submissions/vellum_v$V.mp4"
ffmpeg -y -loglevel error -framerate 30 -i "$WORK/frames/f%05d.jpg" -i "$WORK/score.wav" \
  -vf "curves=all=${CURVE:-0/0 0.25/0.32 0.5/0.63 1/1}" -c:v libx264 -preset slow -crf ${CRF:-26} -pix_fmt yuv420p -threads 2 \
  -c:a aac -b:a 160k -ar 48000 -movflags +faststart -t $DUR "$OUT"
ls -la "$OUT"
# rig-vs-sheet comparison sheets (review material; never composited into the film)
node "$HERE/compare.js" "$BUILD" "$WORK/compare" && python3 "$HERE/compare.py" "$WORK/compare"
# self-check with the Critic's toolkit; fail the run if the Inspector fails
python3 "$HERE/../../../critic/critique.py" "$OUT" --out "$WORK/selfcheck_v$V" | tail -3
python3 -c "import json,sys; d=json.load(open(sys.argv[1])); print('inspector_pass', d['inspector_pass']); sys.exit(0 if d['inspector_pass'] else 1)" "$WORK/selfcheck_v$V/stats.json"

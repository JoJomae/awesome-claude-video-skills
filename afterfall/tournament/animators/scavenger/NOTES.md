# scavenger: AFTERFALL trailer

## Approach

I built the trailer from open-source tools. The creatures are the channel's own sheet art, cut off the reference sheets and brought to life with mesh deformation rather than redrawn, so they stay on-model. Everything else (people, cities, the meteor, the cards) is drawn procedurally as flat angular polygons in Python, following the style guide: no outlines, base plus one hard shadow tone, one light cone per shot, and soft glows only on lights and eyes. Frames go through paper grain, a vignette and a lift, then pipe straight into ffmpeg. The score is synthesised in numpy.

## Open-source tools, and what each one does

| Tool | Repo | Job in this render |
|---|---|---|
| rembg (isnet-general-use model) | https://github.com/danielgatis/rembg | Cuts each creature off its reference-sheet background (glassback side view, weeping-mother 3/4, lantern-widow front, hollow-stag 3/4), plus the light-backed spider-abdomen detail panel. |
| OpenCV contrib `dnn_superres` + EDSR x4 weights | https://github.com/opencv/opencv_contrib, https://github.com/Saafke/EDSR_Tensorflow | Upscales the small sheet crops (about 200–480 px) by 4x before the cut-out, so creatures hold up at 600–1000 px on screen. |
| scikit-image `PiecewiseAffineTransform` | https://github.com/scikit-image/scikit-image | The creature rigs (`MeshRig` in `common.py`). Weighted "bones" move a control grid, skimage triangulates it into a dense warp, and that warp is cached as a displacement field and applied per frame with `cv2.remap`. This drives the Glassback head raise, the Weeping Mother jaw split (lower jaw rotates -17°, skull +6°), the Lantern Widow abdomen pulse, the Hollow Stag head turn, and the growth warps on the macro inserts. |
| opensimplex | https://github.com/lmas/opensimplex | Paper-grain fibre texture, camera drift, impact shake, and the ragged flame tongues on the meteor. |
| OpenCV (core) | https://github.com/opencv/opencv-python | Affine compositing, glow and bloom passes, remap. |
| Fonts from google/fonts | https://github.com/google/fonts | Permanent Marker (hand-lettered cards), Special Elite (lettering on objects such as the TV and the shop sign), Rubik Dirt (the AFTERFALL wordmark). All are OFL or Apache licensed and copied into `fonts/`. |
| ffmpeg | system | libx264 encode, two-pass `loudnorm` to -14 LUFS, AAC mux. |

MoviePy installed fine, but I didn't use it. Piping raw frames into ffmpeg was simpler and faster. OpenCV 5.x can no longer load the TensorFlow `.pb` EDSR model, so I pinned `opencv-contrib-python-headless<5`.

## Pipeline

- `prep_assets.py`: crops label-free boxes from the sheets, upscales them with EDSR x4 and cuts them out with rembg. The results are cached in `/tmp/afterfall-scavenger/assets` (about 3.5 min, run once).
- `common.py`: the supersampled (2x) polygon canvas, camera push-in, particles (evaluated analytically, so frames don't depend on each other), grain, glow and `MeshRig`.
- `people.py`: cut-out people (a running cycle, fear, love and scream faces, hands).
- `shots.py`: one function per shot, `fn(t, dur) -> frame`.
- `audio.py`: the synthesised score: drones, braams, sub hits, an accelerating heartbeat and tick, a riser, near-silence before the hit, the impact boom, hard silence on the black, creature sounds (hiss, wail, clicks, groan) and the title sting.
- `render.py`: the timeline, a 2-process pool, ffmpeg.

## Re-render

```
./render.sh                 # sets up /tmp/afterfall-scavenger venv + models if missing, then renders
VER=2 ./render.sh           # -> submissions/scavenger_v2.mp4
/tmp/afterfall-scavenger/venv/bin/python render.py --stills 19.5 52 61   # quick preview PNGs
```

The full render takes about 8–10 minutes with 2 workers.

## Timeline (68 s)

| Time | Shot |
|---|---|
| 0–5 | Black, then the card NOBODY SAW IT COMING |
| 5–12 | Space: the meteor drifts towards Earth (push-in) |
| 12–16 | CRT TV: "IMPACT IN 6 HOURS", countdown, family on the sofa |
| 16–18 | Card: NOBODY CAN STOP IT |
| 18–32 | Montage: red street with runners (3.5 s), rooftop couple (3 s), looter (2.5 s), tins (1.5 s), then the quick cluster of scream, hug and crowd (1.2/1.2/1.1 s) |
| 32–34 | Card: HOW WILL YOU SPEND THE END? |
| 34–39 | The meteor fills the sky over silhouettes, near-silence |
| 39–42 | Impact flash, shockwave and shake, then black and silence |
| 42–45 | Cards: THE WORLD DIDN'T END, then IT CHANGED |
| 45–50.4 | Crater with ash and spores, then 4 macro inserts from the sheets' detail panels |
| 50.4–62.4 | The cameos, one reveal-ladder step closer each time: Glassback (wide, head raise), Weeping Mother (medium, jaw split), Lantern Widow (closer, hanging from the ceiling, abdomen pulse), Hollow Stag (close-up, head turn, eyes flare) |
| 62.4–68 | AFTERFALL wordmark, red slash drawn on, tagline, ash |

## Known weaknesses (v1)

- The creatures are 2D cut-outs from single views, so the actions are mesh warps of one drawing, not true pose changes.
- rembg leaves dark sheet background between the Weeping Mother's legs. It is hidden by the dark set.
- The upscaled sheet crops are softer than the vector-drawn sets, and the macro inserts are the softest shots.
- The people are simple puppets: a basic running cycle and stiff standing silhouettes.
- The impact's shockwave is graphic rather than physical.

# CHIMERA: hybrid pipeline

Each shot uses whichever renderer suits it, and everything is composited in one numpy/OpenCV timeline.

| Element | Renderer | Where |
|---|---|---|
| Space, Earth, meteor, impact flash, shockwave, crater spores | procedural numpy (faceted globe with posterised light bands, faceted meteor with an additive glow and ember tail) | `lib/cosmos.py`, `lib/shots.py` |
| Creatures | 2D cut-outs from the channel's reference sheets: art regions only, keyed against the sheet background, holes filled, feathered and upscaled. Rigged as puppets (head layers split at a soft neck seam and rotated about a pivot), with amber eye and glow masks found automatically | `lib/cutouts.py` |
| People, cities, props | vector polygon puppets (full-body rig with a run cycle; close-up face rig with brows, almond eyes, lids and a mouth driven by expression presets) | `lib/people.py` |
| Cards and title | (v2) Permanent Marker hand-lettered caps in bone #e6dcc6, per-letter size/baseline/rotation jitter, noise-eroded edges, cut-paper drop shadow, on a textured charcoal-slate card | `lib/shots_v2.py`, `lib/common.py` |
| Grade, vignette, film grain, encode | ffmpeg filter graph (`eq`, `colorbalance`, `vignette`, `noise`) | `render.py` |
| Paper grain and specks | a static multiply layer on every frame | `lib/common.py:paper` |
| Score | numpy/scipy synthesis: drones, Braam horn hits (a saw stack through a sweeping filter and tanh), risers, an accelerating montage pulse, a sub boom, silence before impact, a hard cut to silence on black, creature stings, a mother's "cry" and a final sting. Two-pass loudnorm to -14 LUFS | `audio.py` |

`shots.json` is the shot list. It sets the renderer, duration, parameters and an optional dissolve for every shot. Start times are cumulative, and `audio.py` reads the same file, so every hit lands on a cut. To retime the edit, change `dur` in the JSON; picture and sound follow.

Creature reveal ladder: Glassback wide in a moonlight cone (the head rises); Weeping Mother medium close-up (the jaw splits, a dissolve between the sheet's side-view and jaw-split heads); Lantern Widow close, hanging upside down from the warehouse ceiling on web (the abdomen pulses and it slowly descends); Hollow Stag right beside an unaware victim (the head turns, the ribcage glows).

v2 renderers live in `lib/shots_v2.py` (overriding `lib/shots.py`). `render.py` calibrates exposure per shot: it renders 3 sample frames, then solves a midtone lift `f*(1+k)/(1+k*f)` so the shot's mean (measured like the Inspector) is about 54/255. Blacks stay deep and mids come up. The impact is excluded.

## Re-render
```
python3 render.py --version 2          # full render, about 3-10 min depending on CPU load (2 workers)
python3 render.py --stills             # 3 stills per shot -> /tmp/afterfall-chimera/stills
python3 render.py --only 26_stag --at 1.5   # one frame (or omit --at for the shot as mp4)
```
Intermediates (chunks, cache, score) live in `/tmp/afterfall-chimera/`. Fonts are in `assets/fonts` (OFL/Apache, from google/fonts).

## Known weaknesses (v2)
- The creature art is upscaled about 2-4x from the sheet panels, so it is softer than the vector shots. The macro inserts (about 7x) are the softest.
- The Mother's jaw rig cuts four segments out of a single sheet drawing, so the gaps it opens are filled with a flat dark throat, and the head still sits in a soft elliptical patch of the sheet's own background. The Glassback and Stag head moves are small rotations.
- The people are simple. Running figures are stiff stick puppets, and the watchers and crowd silhouettes are blocky.
- The impact shockwave ring is subtle; most of the impact is carried by the flash, dome, shake and boom.
- The cut-out keying leaves a little sheet background around dark fur edges (hidden by the dark grading).

## Versions
- v1: first cut (72.0, round 1).
- v2: every shot calibrated to a mean of about 53-55 (v1 was 24.8), with a lighter vignette and no darkening gamma. All cards re-lettered in hand-drawn caps in bone #e6dcc6; THE WORLD DIDN'T END held 2.0 s. The 0:28 tangle of legs is replaced by `cl_sweep` (a side-lit arm sweeps tins into a bag, with a clatter on the score). The Mother's jaw dissolve is replaced by a segmented jaw rig (upper, lower, left and right mandible segments rotating about skull hinges, a 2-frame anticipation close, a 1.0 s ease-out open, then a tremble; the cry is kept). Space has a big foreground meteor driving at a small Earth with a 1.00 to 1.12 push. The cameos have habitats and motivated rim light: Glassback on a rubble highway under a moon cone, Mother in a campfire-lit forest, Widow in a warehouse lit by her abdomen, Stag in an overgrown street under a flickering streetlight. Keying halos are eroded. The cold open is 0.4 s shorter.

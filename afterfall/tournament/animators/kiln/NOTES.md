# KILN: AFTERFALL trailer in headless Blender (pip `bpy`)

## Approach (v1)
- **Real 3D scenes** built in Python with the pip `bpy` module (Blender 5.3), rendered with **Cycles on CPU**
  (EEVEE/Workbench need an EGL/GPU context that this machine lacks).
- **Low-poly, flat-shaded look**: every mesh is faceted (flat normals), Diffuse BSDF plus a flat "sky fill"
  emission term so shadows are deterministic (no GI noise), `diffuse_bounces=0`, hard sun lights (angle 0),
  4 samples. One motivated light per shot, often with a translucent additive beam cone (style guide).
- **Creatures are 2.5D cut-out cards cut from the channel's own reference sheets** (`prep_cutouts.py`,
  rembg ISNet/U2Net masks, 2x Lanczos). Each card is a UV-mapped grid mesh in 3D space with real lights on it,
  fog planes and set dressing around it for parallax. The one slow action is a **shape-key mesh warp**
  (puppet-style): Glassback head raise, Weeping Mother head raise + jaw drop, Hollow Stag head raise.
  Amber glow masks (eyes, abdomen, ribcage) drive animated emission; the Lantern Widow's abdomen pulse also
  drives a real point light that lights the warehouse.
- People are low-poly primitive puppets (hierarchical limbs, keyed run cycle / poses); one close-up
  faceted face for the fear beat.
- Meteor: faceted rock with hot facets, corona shell, emissive trail cones and ~110 keyframed spark shards.
  Impact: emissive flash dome, expanding shockwave ring and dust wall, 3D camera shake (the only shake), flash
  in post, cut to black + silence.
- Cards and title: PIL, Bebas Neue (OFL) with per-glyph jitter and rough edges = hand-cut lettering.
- Post (`assemble.py`): 960x540 renders upscaled to 720p, per-shot grade, highlight bloom (glows are the only
  soft thing), vignette, static paper grain + sparse specks re-dealt every 6 frames, frame blending for
  shots rendered on twos/threes.
- Score (`audio.py`): numpy/scipy synthesis only (drone, sub hits, accelerating heartbeat + ticks, risers,
  glass smash, impact boom, hard silence, creature signature sounds, title sting); compressor + limiter +
  loudnorm to -14 LUFS in the ffmpeg encode.

## Re-render
```
./render.sh 1          # -> afterfall/tournament/submissions/kiln_v1.mp4
WORK=/tmp/afterfall-kiln /tmp/afterfall-kiln/venv/bin/python shots.py s11a_glass --preview --stills   # quick look
```
All intermediates live in `$WORK` (default `/tmp/afterfall-kiln`): venv, rembg models, cut-outs, frames.
Edit list is `timeline.py`; per-shot render step (twos/threes) is the `@shot(step=..)` decorator.

## Known weaknesses (v1)
- Creature cards are upscaled sheet art (soft), and they are flat: strong camera moves would reveal it, so
  moves stay gentle.
- Low-poly people are blocky; faces read only in the single close-up.
- 4-sample Cycles leaves a little speckle in some soft-light areas (mostly hidden by grain).
- Impact shockwave reads mostly as flash + dust whiteout; the ring itself is hard to see, and the flash dome
  pokes through gaps between buildings as flat white shapes.
- People are silhouette puppets with blocky heads; the rooftop embrace and the family read by pose only.
- Render cost: 3D shots took 18.6 min at 960x540, 4 samples, 2 threads on the shared machine (load ~5), plus
  ~2.5 min for edit/encode. Slow shots are rendered on threes and fast ones on twos, with blended in-betweens.

## Versions
- v1: first cut. 69.0 s, 8.3 MB, -13.2 LUFS integrated, mean brightness ~45.

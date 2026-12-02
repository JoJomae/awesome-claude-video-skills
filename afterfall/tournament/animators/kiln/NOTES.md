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
- v1: first cut. 69.0 s, 8.3 MB, -13.2 LUFS integrated, mean brightness ~45. Critic: 67.0 (REVISION REQUIRED).
- v2 (round-1 critique):
  - Faceted head rig for every person (`head_rig` / `expr` in kiln_lib.py): shadow-tone skull and jaw blocks,
    an angled light-tone face plane, almond eyes with irises, upper-lid wedges, brow wedges, nose wedge,
    mouth polygon, hair slabs. Expressions are keyed (eye openness, brow fear/anger, mouth, gaze).
  - 00:21 couple recut as a medium close-up: her eyes closed against him, his brows up in fear, his face
    lifting to the sky. 00:36 new close-up of a child's face lit by the meteor (eyes widen, mouth opens).
    00:29 scream close-up rebuilt on the same rig.
  - Impact rebuilt: 4 frames of full white, then a ring of dust puffs and flying debris sweeping toward
    camera, buildings tilting as the ring passes, 3D shake, hard cut to black.
  - Hollow Stag restaged in an overgrown street: low full-body angle (reverse-jointed legs), then an eased
    push to the skull past a survivor's face in the foreground (last rung of the reveal ladder). 4.2 s.
  - Cards: one cap height, ±4% size, ±2° rotation, ±2 px baseline. 'THE WORLD DIDN'T END' holds ~1.5 s
    at full opacity. Title card trimmed to 4.7 s to keep 69 s total.
  - Glassback head raise 15°, Weeping Mother jaw split ~35°.

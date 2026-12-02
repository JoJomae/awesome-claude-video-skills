# KILN: AFTERFALL trailer in headless Blender (pip `bpy`)

## Approach (v2)
- Real 3D scenes built in Python with the pip `bpy` module (Blender 5.3), rendered with Cycles on the CPU
  (960x540, 4 samples, 2 threads; slow shots on threes and the rest on twos, with blended in-betweens).
- Flat-shaded faceted look: flat normals, Diffuse plus a flat "sky fill" emission term, no GI bounces, hard
  suns, one motivated light per shot with a translucent beam cone where it helps.
- **Creatures (creatures.py) are hand-built low-poly rigs: no sheet pixels anywhere.** Each is an FK
  hierarchy of joint empties (pivots aligned to the body frame) with faceted prism bones parented to them:
  head, segmented jaw, neck, spine, 3-4-joint legs, tail, antlers, abdomen, crystal plates. The sheets were
  only looked at for proportions, features and palette.
  - Glassback: stalk gait, breathing, tail sway, a 15 deg head raise, the jaw opening and two tongue flicks.
  - Weeping Mother: breathing and weight shift, one forelimb steps in, the head lifts, and the jaw splits
    (two mandibles plus a chin plate, about 35 deg) as she cries; hide shards sway.
  - Lantern Widow: descends on silk with a pendulum sway, 8 legs flexing on their own phases, the abdomen
    pulsing (emission, scale and a real point light that lights the warehouse).
  - Hollow Stag: walks on reverse-jointed hind legs, stops and turns its skull to camera; hollow ribcage with
    an amber core light, swaying hide strips and back tendrils.
- People: low-poly puppets with a faceted head rig (`head_rig`/`expr` in kiln_lib.py): skull and jaw blocks,
  an angled face plane, almond eyes with irises, lid and brow wedges, a nose wedge and a mouth polygon, all
  with keyed expressions.
- Cards: PIL, Bebas Neue (OFL) with one cap height and small jitter. Post (assemble.py): upscale, per-shot
  grade, bloom, vignette, paper grain and specks, the impact white-out. Score (audio.py): numpy/scipy synthesis,
  loudnorm in the encode.

## Re-render (end to end, no manual steps)
```
./render.sh 2                                   # shots -> audio -> assemble -> critique.py self-check
STAGES="assemble check" ./render.sh 2           # re-edit only, reusing rendered frames
WORK=/tmp/afterfall-kiln /tmp/afterfall-kiln/venv/bin/python shots.py s11d_stag --preview --stills
```
render.sh creates the venv on first run. Intermediates live in `$WORK` (default /tmp/afterfall-kiln).
The edit list is in `timeline.py`, and the per-shot render step is the `@shot(step=..)` decorator.

## Known weaknesses (v2)
- Creatures are simple compared with the sheets: few facets, the Glassback's legs are partly hidden by rubble,
  the Stag's antler branches are thin, and the Mother's fungus barely reads.
- Gait feet slide a little (no IK foot locking).
- People are blocky. The faces read in close-ups only, and the child looks older than intended.
- 4-sample Cycles leaves some speckle in soft areas (mostly hidden by grain).
- Render cost on the shared machine (load 5-9): about 24 min of 3D plus about 3.5 min of edit, encode and
  self-check.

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
  - Round-2 rule: all creature cards and the sheet cut-out step (prep_cutouts.py, rembg) were removed. The four
    creatures and the abdomen macro are now rigged low-poly 3D builds (creatures.py) with gait, breathing,
    signature actions and secondary motion. The Stag was restaged side-on so its ribcage and legs read.
  - render.sh runs every stage end to end, including the critique.py self-check (STAGES=... to run a subset).
  - Result: 69.0 s, 8.7 MB, -13.2 LUFS, mean brightness 43, inspector_pass true.

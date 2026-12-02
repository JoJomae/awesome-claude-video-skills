# KILN: AFTERFALL trailer in headless Blender (pip `bpy`)

## Approach (v3)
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
./render.sh 3                                   # compare -> shots -> audio -> assemble -> critique.py self-check
STAGES="assemble check" ./render.sh 3           # re-edit only, reusing rendered frames
STAGES=compare ./render.sh 3                    # rig-vs-sheet sheets only ($WORK/compare/all.png)
WORK=/tmp/afterfall-kiln /tmp/afterfall-kiln/venv/bin/python shots.py s11d_stag --preview --stills
```
render.sh creates the venv on first run. Intermediates live in `$WORK` (default /tmp/afterfall-kiln).
The edit list is in `timeline.py`, and the per-shot render step is the `@shot(step=..)` decorator.

## Known weaknesses (v3)
- The rigs are still simpler than the sheets: the Glassback's plates are pyramids rather than fractured slabs,
  the Mother's hide strips are flat triangles, the Stag's chest is shallower than on the sheet.
- Foot planting is matched analytically (stance sweep = body speed); there is no IK, so feet can still drift a
  little during the settle at the end of the Stag's walk.
- People are blocky; the child still reads older than intended.
- 4-sample Cycles speckle in soft areas (mostly hidden by grain).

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
- v3 (round-2 critique + round-3 brief):
  - Glassback re-modelled and re-staged: thicker, taller, low-slung armoured body in charcoal/slate with a lighter
    belly band and flank scales, larger graded crystal plates (tallest over hips and shoulders), heavier clawed
    legs, a shorter, heavier tail. The shot is side-on with head and forelegs clear, rubble moved off the
    creature's band, a cold mercury lamp plus a rim sun, and the amber eyes lit.
  - Weeping Mother re-modelled: dark matted brown (#3b2e2a) with lighter jagged strips, the shoulder hump highest,
    thin waist with ribs showing, shelf fungus seated on the hump and chest, forelimbs ~1.5x hind length with
    hooked two-part claws, shaggy upper arms; 3/4 staging so the hump reads; fire dimmed, cold rim added.
  - Planted feet: new gait (creatures.gait) with a constant-rate stance sweep, and the body speed derived from leg
    length, swing amplitude and period (creatures.stride_speed). The Mother no longer slides: only her reaching
    forelimb moves.
  - Hollow Stag: bigger, spreading, branching antlers; hide strips turned to read in profile; deeper ribcage.
    Lantern Widow: abdomen raised and enlarged as on the sheet.
  - Cards: root cause of the "missing/faint card" note was fades landing on the Critic's sample times. The two
    post-impact cards now hard-cut into each other with no fade-out on 'THE WORLD DIDN'T END' (full opacity
    from 0.17 s) and a hard cut into 'IT CHANGED'. The title card no longer starts empty.
  - Midtones lifted about 10% (grade gamma 0.78 -> 0.70).
  - compare.py: scripted rig-vs-sheet comparison sheets (the sheet turnaround crop beside a render of the rig
    from the same angle; reference only, never in the film), run by render.sh as the first stage.
  - render.sh 3 runs everything end to end and exits non-zero if critique.py reports inspector_pass false.

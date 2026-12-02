# MARROW: Python cut-paper puppet rigs

## v3 summary
- **One command:** `./render.sh 3` (or `python3 render.py --version 3`) runs the whole pipeline:
  1. installs deps into /tmp/afterfall-marrow/pylib if they are missing;
  2. writes the rig-vs-sheet comparison sheets (`tools/compare.py` -> /tmp/afterfall-marrow/compare/*.png);
  3. renders all shots on 2 workers, synthesises the score and loudnorms it, then assembles and encodes;
  4. runs `critic/critique.py`, and exits non-zero if `inspector_pass` is false.
- **Planted-foot IK gaits** (`ik2`, `gait_foot`, `walk_distance` in `lib/puppets.py`):
  - 2-bone IK with feet, paws and cannons held at fixed world angles.
  - Lateral-sequence step cycles with duty 0.8: stance is locked in world space and swing is eased with a lift.
  - Walks ease to a stop on a frame where all four feet are planted.
  - Measured foot drift during stance is about 1 px.

## Approach (v2)
- **Creatures are authored polygon puppets** (`lib/puppets.py`). There are no sheet pixels in frame: no cut-outs, crops, warps or traces. The reference sheets were used only to measure proportions and pick colours.
- **Rigs:** each creature is a bone hierarchy. Every bone carries hand-placed flat facets (a base, one hard shadow and a lit sliver), and there are no outlines.
  - **Glassback:** pelvis > chest > neck > head > jaw > forked tongue, 6 tail segments, and 4 legs with 3 joints each. Translucent fractured crystal plates sit in irregular rows on the back and tail.
  - **Weeping Mother:** torso with a hump, neck, head, a segmented jaw (near jaw > front jaw segment, plus a far jaw), long forelimbs with claws, hind legs, swaying hide strips and shelf fungus.
  - **Lantern Widow:** cephalothorax with 8 amber eyes and chelicerae, a translucent faceted abdomen with glowing organisms and veins, and 8 legs with femur, tibia and metatarsus.
  - **Hollow Stag:** body with an exposed ribcage and amber core, neck with hide strips, skull, two recursive antlers, 4 reverse-jointed legs with 4 bones each, fibrous back tendrils and hanging strips.
- **Motion (per-creature pose functions):**
  - Glassback: stalk walk with diagonal gait, stops, raises its head and flicks its tongue. The tail sways.
  - Weeping Mother: breathing and weight shift, then her head lifts as the jaw splits about 35° in a "cry". Hide strips sway and the fungus breathes.
  - Lantern Widow: descends on silk with her legs flexing in and reaching out, her abdomen pulses with glow and her fangs open.
  - Hollow Stag: walks on reverse-jointed legs, stops and turns its skull to the survivor. Hide strips and tendrils sway, and the core glows and pulses.
- **Rim light:** each puppet gets a motivated rim light computed from its rendered silhouette mask: moon, lantern, abdomen glow or street lamp.
- **People and sets** are flat faceted polygon puppets (`lib/people.py`, `lib/env.py`). The engine (`lib/engine.py`) handles the camera push, drift and impact shake, anti-aliased polygons, glows, light cones, a one-hue grade, the gamma midtone lift and paper grain.
- **Score** (`lib/audio.py`) is synthesised with numpy and scipy. It is normalised to -14 LUFS with two-pass loudnorm, then goes through a true-peak limiter on a 4x oversampled signal.

## Re-render
```
pip install --target /tmp/afterfall-marrow/pylib opencv-python-headless scipy
./render.sh 3                                                              # full pipeline + self-check
PYTHONPATH=/tmp/afterfall-marrow/pylib PER=3 python3 render.py stills glassback mother   # stills + contact sheet
PYTHONPATH=/tmp/afterfall-marrow/pylib python3 render.py shot widow && ... render.py mux    # iterate on one shot
```

## Changelog
- **v3:**
  - **Gaits:** sine gaits replaced by IK planted-foot step cycles for the Glassback, Mother and Stag.
  - **Glassback, reshaped to its sheet:**
    - charcoal and slate palette (#3a3d42 / #55595f);
    - irregular scale tiles with dark seams over a thick, low-slung body;
    - a brown tiled belly;
    - longer, powerful limbs with hooked claws;
    - irregular, graded, fractured translucent plate clusters with gaps;
    - a heavy head with a brow ridge;
    - a thick tiled tail that curls up at the tip.
  - **Weeping Mother, reshaped to its sheet:**
    - tall and hunched, with the shoulder hump highest;
    - a tapering emaciated waist;
    - matted hide made of overlapping jagged shingles;
    - 20 hanging hide strips on sway bones;
    - shelf fungus along the hump line and on the chest;
    - forelimbs about 1.4 times the hind length, with a bent elbow, a paw and long hooked claws;
    - the segmented split jaw opening to 35°.
  - **Hollow Stag, reshaped to its sheet:**
    - a tapered barrel with a deep chest;
    - a hollow ribcage deepest at the front, with an amber core;
    - layered shingled hide on the mantle, back and rump;
    - 12 long hanging strips;
    - huge twisted branching antlers;
    - reverse-jointed legs with planted hooves.
  - **Lantern Widow:** unchanged.
  - **Space shot:** a large foreground meteor whose trail aims at a bigger Earth, a slate nebula, and brighter exposure.
  - **Mutation inserts:** trimmed to 3.0 s in total.
  - **Timing:** the Glassback shot is now 3.6 s and the Stag shot 3.8 s.
- **v2:**
  - **Round 2 rule:** I replaced all the sheet cut-out creatures with authored, rigged polygon puppets that have gaits, signature actions and secondary motion. I rebuilt the mutation macros as polygon inserts, each with a 1 s growth action: crystal plates pushing through scales, fungal shelves spreading on fur, abdomen organisms glowing on, and the ribcage core pulsing on. I deleted the cut-out code (`cutout.py`, `creatures.py`, `macros.py`).
  - **Exposure:** a gamma 0.8 midtone lift without raising the blacks, plus motivated rim lights on the creatures. The mean is now about 50.
  - **Audio:** two-pass loudnorm with TP -2, then a 4x oversampled limiter. The impact boom gain is lowered.
  - **Meteor shot (0:35–0:40):** the whole faceted meteor, with a molten leading rim, a trail and a halo, descends at scale 1.0 to 1.2 over the silhouettes. At about 0:37 a parent pulls a child in.
  - **Looter:** a 6-frame wind-up (arm back 25°), a 4-frame swing and a 6-frame follow-through.
  - **Captions:** I removed the lower-third creature name captions.
  - **Timing:** the aftermath is now 1.6 s, the macro inserts 4 x 1.0 s, and the title 4.3 s.
- **v1:** sheet cut-out creature rigs and procedural macros. Superseded.

## Known weaknesses
- The creature puppets are simpler than the painted sheets. The Glassback's legs are stubby and its plates are regular, and the Mother's forelimbs are straight.
- Full-body people are basic bone puppets.
- The macro inserts are stylised rather than detailed.

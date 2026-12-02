# CHIMERA: hybrid pipeline

Each shot uses whichever renderer suits it, and everything is composited in one numpy/OpenCV timeline.

| Element | Renderer | Where |
|---|---|---|
| Space, Earth, meteor, impact flash, shockwave, crater spores | procedural numpy (faceted globe with posterised light bands, faceted meteor with an additive glow and ember tail) | `lib/cosmos.py`, `lib/shots.py` |
| Creatures (v2) | **Authored, rigged polygon characters with no sheet pixels.** A small rig kit (`lib/rig.py`: layers, faceted 3-tone fills, FK chains, 2-bone IK, gait foot planting) drives `lib/creatures.py`. The sheets were only looked at for proportions, palette and features. v1 used cut-outs (`lib/cutouts.py`, now unused by the render) | `lib/rig.py`, `lib/creatures.py`, `lib/shots_v3.py` |
| People, cities, props | vector polygon puppets (full-body rig with a run cycle; close-up face rig with brows, almond eyes, lids and a mouth driven by expression presets) | `lib/people.py` |
| Cards and title | (v2) Permanent Marker hand-lettered caps in bone #e6dcc6, per-letter size/baseline/rotation jitter, noise-eroded edges, cut-paper drop shadow, on a textured charcoal-slate card | `lib/shots_v2.py`, `lib/common.py` |
| Grade, vignette, film grain, encode | ffmpeg filter graph (`eq`, `colorbalance`, `vignette`, `noise`) | `render.py` |
| Paper grain and specks | a static multiply layer on every frame | `lib/common.py:paper` |
| Score | numpy/scipy synthesis: drones, Braam horn hits (a saw stack through a sweeping filter and tanh), risers, an accelerating montage pulse, a sub boom, silence before impact, a hard cut to silence on black, creature stings, a mother's "cry" and a final sting. Two-pass loudnorm to -14 LUFS | `audio.py` |

`shots.json` is the shot list. It sets the renderer, duration, parameters and an optional dissolve for every shot. Start times are cumulative, and `audio.py` reads the same file, so every hit lands on a cut. To retime the edit, change `dur` in the JSON; picture and sound follow.

Creature rigs and motion (v2):
- **Glassback**: a heavy low-slung body (scaled flank, tan belly, translucent fractured crystal plates in irregular rows), a 10-segment tail with sway and crystal spikes, and 4 legs (3 joints each, IK with planted feet) in a diagonal stalking gait. It stops, raises its head on the neck joint, the jaw drops and the forked tongue flicks twice. It breathes throughout.
- **Weeping Mother** (v3 `mother3`): re-proportioned from the sheet's side view: shoulder hump highest, torso tilted about 30 deg up to the shoulders, IK forelimbs about 1.4x the hind legs with long hooked claws reaching the ground ahead, head hanging low on a thin neck, ribs bare under patchy jagged hide strips. (v2: a hunched hump with shelf fungus and a shaggy matted hide (shards that sway), and long forelimbs (IK) with curling claws. She breathes and shifts her weight forward, and her head lifts. The segmented jaw (upper snout, near and far mandibles, two cheek plates, all on the skull hinge) has a 2-frame anticipation close, then opens over 1.0 s with an ease-out and trembles while she cries.)
- **Lantern Widow** (v3 `widow3`): hangs on silk from the beam with the abdomen below the cephalothorax and descends over 1.5 s (ease-out, then a spring settle). While she falls the legs trail upward (follow-through). Huntsman legs: the front pairs reach up toward the beam, the back pairs cage the abdomen; every segment is tapered, with thorns and knuckle facets. (v2: 8 legs with 3 segments each (branch-like knuckles and spurs) that flex on staggered phases. A faceted cephalothorax with 8 amber eyes and fangs. The translucent abdomen has membrane cells, glowing organisms and veins, and pulses. She descends on silk and sways.)
- **Hollow Stag**: v3 skull is built from 6 facets (cranium, frontal, nasal bones, maxilla, zygomatic, mandible) with a nasal cavity, teeth and amber eye sockets; the far socket appears and the snout foreshortens as it turns toward camera. v3 antlers have thick twisted main beams with 4 tine levels, forked crowns and back tines. Deeper chest, a hollow ribcage with an amber glow, long reverse-jointed legs (IK) taking a stalking step, hide strips hanging and swaying, and fibrous back tendrils.
- Mutation macros are drawn too: a crystal splitting up through scales, fungus growing on fur, abdomen cells pulsing, and an antler splitting with an amber crack.

Creature reveal ladder: Glassback wide in a moonlight cone (the head rises); Weeping Mother medium close-up (the jaw splits, a dissolve between the sheet's side-view and jaw-split heads); Lantern Widow close, hanging upside down from the warehouse ceiling on web (the abdomen pulses and it slowly descends); Hollow Stag right beside an unaware victim (the head turns, the ribcage glows).

v2 renderers live in `lib/shots_v3.py` (creatures and macros) over `lib/shots_v2.py` (cards, space, sweep, habitats) over `lib/shots.py`. `render.py` calibrates exposure per shot: it renders 3 sample frames, then solves a midtone lift `f*(1+k)/(1+k*f)` so the shot's mean (measured like the Inspector) is about 64/255 before the post grade (about 51 after it). Blacks stay deep and mids come up. The impact is excluded.

## Re-render
```
python3 render.py --version 3          # whole pipeline, one command: calibration, frames, score, encode,
                                       # rig-vs-sheet compare sheets, critique.py self-check; exits 1 if the inspector fails
python3 compare.py                     # comparison sheets only -> /tmp/afterfall-chimera/compare
python3 render.py --stills             # 3 stills per shot -> /tmp/afterfall-chimera/stills
python3 render.py --only 26_stag --at 1.5   # one frame (or omit --at for the shot as mp4)
```
Intermediates (chunks, cache, score) live in `/tmp/afterfall-chimera/`. Fonts are in `assets/fonts` (OFL/Apache, from google/fonts).

## Known weaknesses (v2)
- The creature art is upscaled about 2-4x from the sheet panels, so it is softer than the vector shots. The macro inserts (about 7x) are the softest.
- The people are simple. Running figures are stiff stick puppets, and the watchers and crowd silhouettes are blocky.
- The impact shockwave ring is subtle; most of the impact is carried by the flash, dome, shake and boom.

## Versions
- v1: first cut (72.0, round 1).
- v3 (round 3 critique, 74.0): Weeping Mother re-proportioned (hunched, hump highest, 1.4x forelimbs with hooked claws, low head, bare ribs). Lantern Widow hangs on silk with the abdomen below and visibly descends, with thorned, bent huntsman legs. Stag has thick twisted antlers and a faceted skull. Glassback is thicker, with broader, warmer, graded plates and a bigger head. Card fade-in cut to 6 frames, so the post-impact cards sit at full bone contrast. Producer rule: `render.py --version N` now runs the whole pipeline (including `compare.py` rig-vs-sheet sheets and the critique.py self-check) and exits non-zero if `inspector_pass` is false.
- v2: every shot calibrated to a mean of about 53-55 (v1 was 24.8), with a lighter vignette and no darkening gamma. All cards re-lettered in hand-drawn caps in bone #e6dcc6; THE WORLD DIDN'T END held 2.0 s. The 0:28 tangle of legs is replaced by `cl_sweep` (a side-lit arm sweeps tins into a bag, with a clatter on the score). The Mother's jaw dissolve is replaced by a segmented jaw rig (upper, lower, left and right mandible segments rotating about skull hinges, a 2-frame anticipation close, a 1.0 s ease-out open, then a tremble; the cry is kept). Space has a big foreground meteor driving at a small Earth with a 1.00 to 1.12 push. The cameos have habitats and motivated rim light: Glassback on a rubble highway under a moon cone, Mother in a campfire-lit forest, Widow in a warehouse lit by her abdomen, Stag in an overgrown street under a flickering streetlight. The cold open is 0.4 s shorter. **Producer rule change:** every creature and mutation macro was rebuilt as an authored, rigged polygon character with real motion (gaits, breathing, signature actions, secondary sway); no sheet pixels appear in frame. Exposure target raised to land at about 51 per second after the post grade; true peak is limited to -2 dBTP.

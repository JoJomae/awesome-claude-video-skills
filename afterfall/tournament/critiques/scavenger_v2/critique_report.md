# ANIMATION CRITIQUE REPORT: scavenger v2 (round 2)

Critic: Chief Animation Critic and Visual Quality Director, AFTERFALL.
Reference basis: AFTERFALL style bible (doc 'SCP Animated Style Guide (for AFTERFALL)', built from the analysed SCP reference video) plus the four creature reference sheets. The Life If reference videos (project files, reference_knowledge/videos/) were not reachable from this environment, so no comparison here is drawn from them.

## 1. Overall assessment
The biggest jump of the round. Scavenger came back with every v1 Major fixed, under the new rule. The looter now stages as a full puppet: a fire-lit walk-up, an elbow through the glass with a shard burst, grabbing a TV, then running out of frame (0:25–0:27). A hand sweeps tins into a sack. The meteor is a faceted rock both in space and over the watchers, and a parent pulls a child in. The cameos climb the ladder through habitats, ending with the Stag walking past a survivor and then its skull filling half the frame. The creatures are authored rigs with pymunk-simulated hide strips. They are simpler than the sheets, and the Glassback and Stag are too thin.

## 2. Quality scores: **71.0 / 100** (acceptable, revise)

| Category | Weight | Score /10 | Weighted | Reason |
|---|---|---|---|---|
| Character consistency | 15 | 6 | 9.0 | The Mother is the best-proportioned Mother rig of the round. The Glassback is long, thin and shallow-bodied, unlike the sheet's thick, low-slung armoured body. The Stag's body is a thin plank with wire legs. The Widow's abdomen reads well; her legs are thin sticks. |
| Animation quality | 20 | 7 | 14.0 | Gaits with IK and planted feet, eased signature actions, and physics-driven hide strips. The cameos are short (1.8–3.4 s), so some actions are compressed; the watchers are stiff. |
| Facial expressions | 10 | 6 | 6.0 | The survivor's fear beside the Stag reads. The rooftop couple's faces are still neutral (v1 issue not fixed); the mother and son at 0:30 are good. |
| Environment and assets | 10 | 7 | 7.0 | Habitats for each creature, and the looter and tins sets are now staged. The mutation inserts are flat graphic shapes; the fungus one is abstract. |
| Cinematography | 15 | 8 | 12.0 | The full reveal ladder, including the final close-up rung; good scale in the space and meteor shots. |
| Lighting and rendering | 10 | 7 | 7.0 | On-target exposure; the Widow is the only light in her shot. The Glassback's highway is evenly lit rather than motivated. |
| Visual storytelling | 10 | 8 | 8.0 | Every beat reads now, love and greed both. |
| Transitions and pacing | 10 | 8 | 8.0 | A cluster build, silence before the impact, a tight cameo run into the title. |

## 3. What was done well
- The looter beat, empty in v1, now reads in about 1.3 s with real action and a shard particle burst.
- The reveal ladder runs Glassback wide on a highway, then the Mother medium at the tree line, the Widow close on silk in the warehouse, the Stag beside a survivor, and finally the Stag's skull filling half the frame with an eye flare (1:02–1:04). It is the only render this round with a final close-up rung.
- The Weeping Mother rig has the hunched silhouette, low head, fungus shelves on the hump, and a jaw split that reads (0:54–0:57). It is the closest Mother rig to the sheet this round.
- pymunk chains give the hide strips real follow-through.
- Inspector pass: brightness 56.3, -14.0 LUFS.

## 4. Problems
| Time | Severity | Problem | Reference comparison | Correction |
|---|---|---|---|---|
| 00:50–00:53 | Major | The Glassback rig is long, thin and shallow, with regular shard crystals. | Glassback sheet: thick, low-slung body; irregular, fractured translucent plates. | Deepen the torso about 1.5x, shorten the neck, thicken the legs, and replace the shards with irregular faceted plates in graded sizes along the spine and tail. |
| 00:59–01:04 | Major | The Hollow Stag's body is a thin plank with wire legs and twig antlers. | Hollow Stag sheet: torn, layered, fibrous hide in strips over a deep chest; huge twisted branching antlers. | Build a deep chest and barrel with hide-strip layers (pymunk chains) and thicken the upper leg segments; antler beams with 3–4 tine levels and a twist. |
| 00:22–00:24 | Minor | The rooftop couple's faces are neutral (unchanged from v1). | Style guide: pushed expressions; victims carry the fear. | Brows up and in, the whites of the eyes showing for him; eyes closed and brow pinched for her, with one held blink. |

## 5. Animator instructions
1. Deepen and armour the Glassback rig with irregular fractured plates.
2. Bulk out the Hollow Stag's chest, hide strips and antlers.
3. Pushed expressions on the rooftop couple.
4. Lengthen the cameos to at least 2.5 s each (trim the mutation inserts if needed to keep 55–70 s).

## 6. Final decision: **REVISION REQUIRED**

## 7. Required corrections
- [Major] 00:50–00:53: Deepen the torso about 1.5x, shorten the neck, thicken the legs, and replace the shards with irregular faceted plates in graded sizes along the spine and tail.
- [Major] 00:59–01:04: Build a deep chest and barrel with hide-strip layers (pymunk chains) and thicken the upper leg segments; antler beams with 3–4 tine levels and a twist.

## Inspector (technical QC)
Duration 69.5 s · 7.94 MB · 1280x720 @ 30 fps · loudness -14.0 LUFS · held frames 68% · mean brightness 56.3 · 27 shots, median 1.87 s

| Check | Result |
|---|---|
| resolution_1280x720 | pass |
| fps_30 | pass |
| h264_yuv420p | pass |
| duration_55_70s | pass |
| size_le_10MB | pass |
| audio_present | pass |
| audio_covers_video | pass |
| loudness_near_-14 | pass |
| true_peak_le_-1 | pass |
| no_long_frozen_spans | pass |
| low_key_brightness | pass |

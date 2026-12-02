# ANIMATION CRITIQUE REPORT: kiln v2 (round 2)

Critic: Chief Animation Critic and Visual Quality Director, AFTERFALL.
Reference basis: AFTERFALL style bible (doc 'SCP Animated Style Guide (for AFTERFALL)', built from the analysed SCP reference video) plus the four creature reference sheets. The Life If reference videos (project files, reference_knowledge/videos/) were not reachable from this environment, so no comparison here is drawn from them.

## 1. Overall assessment
Kiln rebuilt all four creatures as 3D rigs (parented pivot hierarchies) and kept its strengths: real sets, depth and motivated light. The Lantern Widow's abdomen is a real light source over the warehouse, and the Mother's jaw split in depth (0:55–0:57) is convincing. It also fixed its worst v1 problem: the people have faceted faces now, with the couple embracing and a meteor-lit close-up. But the Glassback is buried behind rubble with its head and legs barely visible, the Mother reads as a rust-red box-bear without her hump fungus, and the post-impact cards are still too faint.

## 2. Quality scores: **68.5 / 100** (poor)

| Category | Weight | Score /10 | Weighted | Reason |
|---|---|---|---|---|
| Character consistency | 15 | 6 | 9.0 | The Widow and Stag are on-model in silhouette. The Mother is front-on and upright, rust-red rather than dark brown, boxy, with no visible fungus or emaciation. The Glassback is mostly hidden: only the crystal row and a flat body read. The people's head rig fits the style guide. |
| Animation quality | 20 | 7 | 14.0 | Articulated 3D motion: gaits, the descent, the jaw, the head turn. Feet slide a little in the walks, and the Mother's forelimb step is small. |
| Facial expressions | 10 | 6 | 6.0 | Big improvement: real expressions in close-ups. The meteor-lit close-up reads as an adult man rather than a child, and the scream is gone. |
| Environment and assets | 10 | 8 | 8.0 | Still the best sets: the canyon street, the crater, the warehouse, the forest, with real depth. |
| Cinematography | 15 | 7 | 10.5 | Good low angles and depth. The Glassback is badly framed (buried in rubble, head lost against the dark). The Stag two-shot keeps the survivor small and distant until the push. |
| Lighting and rendering | 10 | 7 | 7.0 | Motivated sources and the abdomen light. Mean brightness 43 is under the band, and the Glassback shot is murky. |
| Visual storytelling | 10 | 7 | 7.0 | The beats read and the people now carry emotion. 'IT CHANGED' is missing and 'THE WORLD DIDN'T END' is faint. |
| Transitions and pacing | 10 | 7 | 7.0 | Solid build. The 0.2 s empty title card and the missing second card soften the ending. |

## 3. What was done well
- Faces fixed: the couple's medium close-up (her eyes closed, his brows up) and a meteor-lit close-up (0:36–0:39) take Facial from 4 to 6.
- The Lantern Widow drives a real light over the warehouse beams; her huntsman leg spread is right.
- The Weeping Mother's segmented jaw splits in 3D toward camera with the eyes glowing (0:54–0:57), which reads as the cry.
- Hollow Stag: reverse-jointed legs and a glowing hollow ribcage, with a push-in past a survivor.
- Mutation macros in 3D: crystal shards rising out of the ground and a glowing abdomen.

## 4. Problems
| Time | Severity | Problem | Reference comparison | Correction |
|---|---|---|---|---|
| 00:51–00:54 | Major | The Glassback is buried behind rubble; its head and legs are barely visible and its palette is muddy. | Glassback sheet: thick, low-slung body, powerful clawed limbs, head profile with jaw and tongue; reveal ladder: the first rung is a silhouette with only the eyes lit. | Lower the foreground rubble, frame it side-on with its head and forelegs clear, light the eyes amber and rim the crystals, palette charcoal and slate. |
| 00:54–00:57 | Major | The Weeping Mother is rust-red, boxy and upright, with no fungus or emaciation. | Weeping Mother sheet: dark matted brown, a pronounced hump with shelf fungus, emaciated ribs, elongated forelimbs. | Dark brown #3b2e2a with lighter shards; add a shoulder hump with 6–10 shelf-fungus discs; a tapering waist; forelimbs 1.4 times hind length with long claws. |
| 00:42–00:46 | Major | The post-impact cards: 'THE WORLD DIDN'T END' is faint and 'IT CHANGED' is missing. | Brief beat 9. | Hold both cards for at least 1.5 s at full bone opacity. |
| whole film | Minor | Mean brightness 43 (target 45–70); the walks slide. | Style guide brightness; round 2 rule (believable gait). | Raise the midtones about 10%; lock planted feet in world space during stance. |

## 5. Animator instructions
1. Reframe and unbury the Glassback; charcoal-slate palette.
2. Re-model the Weeping Mother to the sheet: dark matted brown, a fungus-shelved hump, emaciated, long forelimbs.
3. Fix both post-impact cards.
4. Lift the midtones about 10% and plant the feet in the walks.

## 6. Final decision: **REVISION REQUIRED**

## 7. Required corrections
- [Major] 00:51–00:54: Lower the foreground rubble, frame it side-on with its head and forelegs clear, light the eyes amber and rim the crystals, palette charcoal and slate.
- [Major] 00:54–00:57: Dark brown #3b2e2a with lighter shards; add a shoulder hump with 6–10 shelf-fungus discs; a tapering waist; forelimbs 1.4 times hind length with long claws.
- [Major] 00:42–00:46: Hold both cards for at least 1.5 s at full bone opacity.

## Recurring issues (root cause needed)
- `missing-card` repeated from an earlier version

## Inspector (technical QC)
Duration 69.0 s · 8.71 MB · 1280x720 @ 30 fps · loudness -13.2 LUFS · held frames 71% · mean brightness 43.0 · 24 shots, median 2.55 s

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

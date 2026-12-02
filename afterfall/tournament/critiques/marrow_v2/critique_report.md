# ANIMATION CRITIQUE REPORT: marrow v2 (round 2)

Critic: Chief Animation Critic and Visual Quality Director, AFTERFALL.
Reference basis: AFTERFALL style bible (doc 'SCP Animated Style Guide (for AFTERFALL)', built from the analysed SCP reference video) plus the four creature reference sheets. The Life If reference videos (project files, reference_knowledge/videos/) were not reachable from this environment, so no comparison here is drawn from them.

## 1. Overall assessment
Marrow kept the strongest story staging in the field (CRT, crowd, couple, a looter with a crowbar wind-up, the tins scavenger, the scream, a parent pulling a child in under the meteor) and fixed its v1 issues: exposure is 49.3, the true peak is -1.6, and the meteor is a whole faceted rock. Under the new rule it rebuilt the creatures as bone puppets. The Lantern Widow is the best rig of the round. The Glassback, Mother and Stag are boxy, and the gaits are sine-driven with sliding feet.

## 2. Quality scores: **67.5 / 100** (poor)

| Category | Weight | Score /10 | Weighted | Reason |
|---|---|---|---|---|
| Character consistency | 15 | 6 | 9.0 | The Widow is on-model. The Glassback is light grey rather than charcoal, with stubby feet and regular plates. The Mother is a boxy, spiky mass with stiff column forelimbs. The Stag's body is a rectangle with a glowing grille. |
| Animation quality | 20 | 6 | 12.0 | Real articulated motion, but the sine-driven gaits make the feet slide (Glassback 0:52–0:55), and the Mother's forelimbs don't bend. |
| Facial expressions | 10 | 7 | 7.0 | The scream, the couple and the survivor's stare all read. |
| Environment and assets | 10 | 7 | 7.0 | Good human sets and creature habitats; the mutation inserts are hex and blob patterns. |
| Cinematography | 15 | 7 | 10.5 | The ladder and victim two-shot work, but the space shot regressed: the meteor is a speck far from Earth with no scale (0:06–0:11). |
| Lighting and rendering | 10 | 7 | 7.0 | Fixed overall; the space shot is about 25 brightness. |
| Visual storytelling | 10 | 8 | 8.0 | Still the clearest human story in the field. |
| Transitions and pacing | 10 | 7 | 7.0 | Good build; the mutation section drags at 5 s of abstract inserts. |

## 3. What was done well
- The Lantern Widow: head-down on silk, 8 three-segment thorned legs flexing in and reaching out, a faceted translucent abdomen with pulsing organisms (0:58–1:01). It is the closest rig to its sheet this round.
- Story staging remains the strongest in the field: the crowbar now has a wind-up and follow-through; a parent pulls a child in at 0:37.
- Inspector pass after v1's two fails: brightness 49.3, true peak -1.6 dBTP.
- The Stag beside the survivor's face, with the ribcage pulsing, is the final ladder rung.

## 4. Problems
| Time | Severity | Problem | Reference comparison | Correction |
|---|---|---|---|---|
| 00:52–00:55 | Major | Gaits are sine-driven, so the feet slide on the ground. | Style guide: crisp puppet motion; a believable gait is required by the round 2 rule. | Use 2-joint IK with planted-foot step cycles (a stance phase locked to world space, a swing phase eased). |
| 00:52–00:58, 01:02 | Major | The Glassback, Mother and Stag rigs are boxy and off-palette. | Sheets: Glassback charcoal and slate with irregular plates and clawed feet; Mother hunched, emaciated, matted hide strips, long clawed forelimbs; Stag a deep chest with torn hide layers. | Glassback body to #3a3d42 and #55595f with irregular plates; Mother forelimbs with 3 joints and a bend, a tapering emaciated waist, 15–25 hanging hide strips; Stag a tapered barrel chest with strips. |
| 00:06–00:11 | Minor | The space shot regressed: dark, and the meteor is a speck far from Earth. | Brief beat 2; round 1 critique (threat scale). | A large foreground meteor with its trail aimed at Earth, a push-in of 1.00 to 1.12, and brightness about 45. |

## 5. Animator instructions
1. Replace the sine gaits with IK planted-foot step cycles.
2. Re-shape the Glassback, Mother and Stag rigs to the sheets (see issue 2). Keep the Widow as it is.
3. Fix the space shot's scale and exposure.
4. Trim the mutation inserts to about 3 s and give them sheet-like detail.

## 6. Final decision: **REVISION REQUIRED**

## 7. Required corrections
- [Major] 00:52–00:55: Use 2-joint IK with planted-foot step cycles (a stance phase locked to world space, a swing phase eased).
- [Major] 00:52–00:58, 01:02: Glassback body to #3a3d42 and #55595f with irregular plates; Mother forelimbs with 3 joints and a bend, a tapering emaciated waist, 15–25 hanging hide strips; Stag a tapered barrel chest with strips.

## Inspector (technical QC)
Duration 69.0 s · 8.66 MB · 1280x720 @ 30 fps · loudness -14.1 LUFS · held frames 66% · mean brightness 49.3 · 21 shots, median 3.2 s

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

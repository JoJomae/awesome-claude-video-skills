# ANIMATION CRITIQUE REPORT: vellum v3 (round 3)

Critic: Chief Animation Critic and Visual Quality Director, AFTERFALL.
Reference basis: AFTERFALL style bible (doc 'SCP Animated Style Guide (for AFTERFALL)', built from the analysed SCP reference video) plus the four creature reference sheets. The Life If reference videos (project files, reference_knowledge/videos/) were not reachable from this environment, so no comparison here is drawn from them.

## 1. Overall assessment
A clear fidelity step. The Weeping Mother is rebuilt to the sheet: the shoulder hump is the highest point, her belly is tucked, about 40 matted hide strips sway, there is shelf fungus on the hump and chest, her forelimbs are 1.4x with hooked claws, and her wedge skull opens into a red three-part split jaw (0:53–0:57). It is now the best Mother in the field. The Glassback is properly armoured and stays a dark silhouette with only its eyes lit, which is the guide's first rung done right. The Stag gained real hide mass and thicker legs. The pipeline runs from one command and fails on an Inspector fail.

## 2. Quality scores: **74.5 / 100** (acceptable, revise)

| Category | Weight | Score /10 | Weighted | Reason |
|---|---|---|---|---|
| Character consistency | 15 | 7 | 10.5 | The Mother and Glassback are now on-model in silhouette and features; the Stag is close. The Widow's cephalothorax is a small plain blob, and her legs are still thinner than the sheet's branches. |
| Animation quality | 20 | 7 | 14.0 | Planted-foot gaits, the Mother's head raise into the jaw split, hide-strip sway, the Widow's sway and pulse. The Stag's full-body walk is only 0.85 s. |
| Facial expressions | 10 | 7 | 7.0 | The Mother's cry face is now the most expressive creature face in the field; the survivor's stare is retained. The couple are unchanged. |
| Environment and assets | 10 | 8 | 8.0 | Habitats are retained; the mutation macros are good. |
| Cinematography | 15 | 8 | 12.0 | The ladder is intact and the victim two-shot is strong. |
| Lighting and rendering | 10 | 7 | 7.0 | On target. The creatures are lit by darkening their colours rather than by their shot's source. |
| Visual storytelling | 10 | 8 | 8.0 | Every beat reads. |
| Transitions and pacing | 10 | 8 | 8.0 | Unchanged and good. |

## 3. What was done well
- Weeping Mother: hunched silhouette, emaciated tuck, matted strips, fungus hump, long claws, split-jaw cry. This is a sheet-faithful build.
- Glassback silhouette: dark armoured body and irregular plates kept dark, with the eyes lit (0:50–0:52). It reads as the reveal ladder's first rung.
- Stag: torn hide strips over a deeper chest, thicker legs, and a three-pose morph for the head turn.
- Inspector pass; the pipeline is fully scripted, including rig-vs-sheet comparison sheets.

## 4. Problems
| Time | Severity | Problem | Reference comparison | Correction |
|---|---|---|---|---|
| 00:56–00:59 | Major | The Lantern Widow's cephalothorax is small and plain; her legs are thin. | Lantern Widow sheet head details: an angular faceted carapace, a cluster of small amber eyes, fangs; branch-like leg segments. | Scale the cephalothorax about 1.5x with 8–10 facets, an 8-eye amber cluster and chelicerae; thicken the femur segments about 1.5x. |
| 01:00–01:03 | Minor | The Stag's ribcage reads as flat bars with glow on top, not as a hollow cavity. | Hollow Stag sheet body detail: 'Ribcage (hollow core)', with the glow deep inside behind the ribs. | Draw a dark inner cavity polygon behind the ribs, put the glow inside it, and let the ribs occlude it with a rim on each rib. |
| 00:53–00:57 | Minor | The Mother's hide strips sit in fairly regular rows. | Sheet: matted, patchy hide. | Jitter each strip's length (±30%), angle (±12°) and spacing. |

## 5. Animator instructions
1. Rebuild the Widow's cephalothorax and thicken her legs.
2. Give the Stag a deep ribcage cavity.
3. Irregular hide strips on the Mother.
4. One pass on the couple's faces and hands.

## 6. Final decision: **REVISION REQUIRED**

## 7. Required corrections
- [Major] 00:56–00:59: Scale the cephalothorax about 1.5x with 8–10 facets, an 8-eye amber cluster and chelicerae; thicken the femur segments about 1.5x.

## Recurring issues (root cause needed)
- `creature-detail` repeated from an earlier version

## Inspector (technical QC)
Duration 67.0 s · 8.32 MB · 1280x720 @ 30 fps · loudness -14.2 LUFS · held frames 70% · mean brightness 47.6 · 26 shots, median 2.47 s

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

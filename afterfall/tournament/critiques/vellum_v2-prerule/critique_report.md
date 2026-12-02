# ANIMATION CRITIQUE REPORT: vellum v2 (round 2)

Critic: Chief Animation Critic and Visual Quality Director, AFTERFALL.
Reference basis: AFTERFALL style bible (doc 'SCP Animated Style Guide (for AFTERFALL)', built from the analysed SCP reference video) plus the four creature reference sheets. The Life If reference videos (project files, reference_knowledge/videos/) were not reachable from this environment, so no comparison here is drawn from them.

## 1. Overall assessment
A strong revision that fixes every Major issue from v1. The cameo block now climbs the reveal ladder through real habitats: the Glassback as a silhouette with only its eyes lit on a rubble highway, the Weeping Mother medium at the tree line, the Lantern Widow hanging from a beam and lighting the warehouse, and the Hollow Stag shown full body with its reverse-jointed legs, then right beside a survivor's frozen face. Exposure and audio now pass the Inspector. What holds it below 80 is the craft inside the shots: the Widow re-trace is ragged, the Weeping Mother's face is turned away so her jaw split barely reads in frame, and the mutation macros are still abstract.

## 2. Quality scores: **77.0 / 100** (acceptable, revise)

| Category | Weight | Score /10 | Weighted | Reason |
|---|---|---|---|---|
| Character consistency | 15 | 8 | 12.0 | Glassback, Mother and Stag keep their sheet silhouettes and features. The hanging Widow is traced from a small thumbnail, so its legs are ragged, chunky blobs (0:56–0:59) and less on-model than v1's Widow. |
| Animation quality | 20 | 7 | 14.0 | The Glassback head raise now reads (dip then rise), the Widow sway and pulse work, and the Stag turn plus eye flare is good. The Mother's jaw split happens with her head at the frame's left edge, turned three-quarters away, so it barely reads. |
| Facial expressions | 10 | 7 | 7.0 | The survivor's frozen stare beside the Stag is the best victim face so far. The couple's terror and grief are retained. The Mother's face, the most expressive creature face in the sheets, is hidden. |
| Environment and assets | 10 | 8 | 8.0 | Every cameo now has its sheet habitat, with foreground layers (a tree trunk, the beam). The mutation macros (0:46–0:49) are still abstract torn-paper shapes and a single amber line. |
| Cinematography | 15 | 8 | 12.0 | Clear escalation in framing (wide silhouette, medium, close, two-shot), off-centre subjects, depth stacking. |
| Lighting and rendering | 10 | 8 | 8.0 | One motivated source per cameo (fire glow, moon cone, abdomen, street), on-target exposure, and red kept to danger. |
| Visual storytelling | 10 | 8 | 8.0 | Every beat reads. The ending now builds rather than plateaus. The mutation section is still the weakest 4 s. |
| Transitions and pacing | 10 | 8 | 8.0 | The cameos tighten from 3 s to 2.9 s and 0.9 s to the two-shot, and the title lands on the sting. The ladder gives the end a real build. |

## 3. What was done well
- The reveal ladder is executed exactly as the style guide describes it, ending on the victim's face in the foreground with the Stag behind (1:00), which is the 2:54 composition from the reference.
- The Hollow Stag's full body with reverse-jointed legs (0:59) is fixed and on-model.
- Habitats from the sheets: a highway with a fire glow, a forest tree line, a warehouse I-beam, and an overgrown street with green spires.
- Inspector pass: mean brightness 48.8, true peak -2.6 dBTP, -14.2 LUFS.
- The title now lands immediately (1:02), with no empty build.

## 4. Problems
| Time | Severity | Problem | Reference comparison | Correction |
|---|---|---|---|---|
| 00:56–00:59 | Major | The hanging Widow's legs trace as ragged, chunky blobs (from a 190x140 px thumbnail). | Lantern Widow sheet: long, branch-like, jointed legs with clear segments. | Build the legs as explicit jointed polygon chains (3 segments per leg, tapering, with a lit edge) using the sheet's leg-segment detail panel for shape. Keep the traced body and abdomen. |
| 00:53–00:56 | Major | The Weeping Mother's head is at the frame edge and turned away, so the jaw split doesn't read. | Sheet head details: 'JAW SPLIT (CALL/CRY)' is a front or three-quarter view. | Reframe so her head is in the upper-left third facing camera three-quarters, then split the jaw over 1.2 s. Use the sheet's jaw-split head as the target pose. |
| 00:46–00:50 | Minor | The mutation macros are abstract (torn-paper blobs, a single amber line on a dark shape). | Sheets: crystalline plates, fungal growth, interior glow, antler and back growths. | Base each macro on a sheet detail panel traced into large facets, with one growth action: plates scaling out of scales, fungus shelves spreading, the abdomen glow switching on, the antler splitting. |

## 5. Animator instructions
1. Rebuild the Lantern Widow's legs as jointed polygon chains (3 tapered segments each, lit edge) and keep the traced body and abdomen.
2. Reframe the Weeping Mother so her face is three-quarters to camera in the upper-left third, and split the jaw over 1.2 s with an ease-out.
3. Redo the four mutation macros from the sheet detail panels, each with one growth action.
4. Keep everything else: the ladder, the habitats, the exposure, the audio and the title timing.

## 6. Final decision: **REVISION REQUIRED**

## 7. Required corrections
- [Major] 00:56–00:59: Build the legs as explicit jointed polygon chains (3 segments per leg, tapering, with a lit edge) using the sheet's leg-segment detail panel for shape. Keep the traced body and abdomen.
- [Major] 00:53–00:56: Reframe so her head is in the upper-left third facing camera three-quarters, then split the jaw over 1.2 s. Use the sheet's jaw-split head as the target pose.

## Inspector (technical QC)
Duration 67.0 s · 8.48 MB · 1280x720 @ 30 fps · loudness -14.2 LUFS · held frames 71% · mean brightness 48.8 · 26 shots, median 2.47 s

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

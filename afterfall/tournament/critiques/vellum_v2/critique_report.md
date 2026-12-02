# ANIMATION CRITIQUE REPORT: vellum v2 (round 2)

Critic: Chief Animation Critic and Visual Quality Director, AFTERFALL.
Reference basis: AFTERFALL style bible (doc 'SCP Animated Style Guide (for AFTERFALL)', built from the analysed SCP reference video) plus the four creature reference sheets. The Life If reference videos (project files, reference_knowledge/videos/) were not reachable from this environment, so no comparison here is drawn from them.

## 1. Overall assessment
The first render under the round 2 rule, and it complies fully: four authored, rigged polygon creatures with IK legs, step cycles, a crawl, a forelimb step, a silk descent and a walk. There are no sheet pixels and no tracing. The cost is fidelity. The rigs are much simpler than the sheet designs: the Weeping Mother reads as a boxy, striped cat-bear rather than the emaciated, shaggy, fungus-shelved mother, and the Widow and Stag are wiry and toy-like. The surrounding film (the ladder, the habitats, the exposure, the audio, the victim two-shot) is intact, and the mutation macros are much better.

## 2. Quality scores: **73.0 / 100** (acceptable, revise)

| Category | Weight | Score /10 | Weighted | Reason |
|---|---|---|---|---|
| Character consistency | 15 | 6 | 9.0 | Silhouettes are only partly on-model. Glassback: good low-slung build, but uniform pale crystal triangles instead of fractured translucent plates. Weeping Mother: off-model, with a square block head, horizontal stripes and stiff rod forelimbs; the sheet's hunched, matted, emaciated mass and long claws are missing. Widow: thin stick legs instead of branch-like, thorned segments; its abdomen is the best match. Stag: reverse-jointed legs and a hollow ribcage are right, but it's very thin and wiry, and the torn hide strips are minimal. |
| Animation quality | 20 | 7 | 14.0 | Real articulated motion with a planted-foot step cycle and eased actions. The forelimbs and Stag legs are stiff rods with no follow-through, and the Stag's head 'turn' is a pop between two flat poses. |
| Facial expressions | 10 | 7 | 7.0 | The Mother's open jaw and the Stag's eye flare read; the survivor's frozen face is retained. The Mother's face is a box with no brow acting. |
| Environment and assets | 10 | 8 | 8.0 | The habitats are retained; the mutation macros are now designed growth shots. |
| Cinematography | 15 | 8 | 12.0 | The reveal ladder and the victim-foreground two-shot are retained. |
| Lighting and rendering | 10 | 7 | 7.0 | Exposure is on target. The creatures are lit by darkening the colours rather than by the scene's source: the Glassback's pale crystals pop in a silhouette shot that should hide them. |
| Visual storytelling | 10 | 8 | 8.0 | Every beat reads, and the mutation section now explains the transformation. |
| Transitions and pacing | 10 | 8 | 8.0 | Unchanged and good. |

## 3. What was done well
- Rule compliance: every creature is a hierarchy of faceted parts with pivots and 2-joint IK legs. The step cycle keeps planted feet planted (the Glassback crawl at 0:50–0:52).
- The signature actions now play as animation: the Glassback's dip, head raise and tongue flick; the Mother's three-part lower jaw opening (0:55); the Widow descending, settling and pulsing; the Stag walking, then its skull turning with the eye flare.
- The mutation macros (0:46–0:50) are now readable growth beats: crystal plates pushing through scales, shelf fungus spreading, the glow switching on, the antler splitting with amber.
- The reveal ladder, habitats, survivor two-shot, exposure (47.8) and audio (-2.6 dBTP) are all retained, and the Inspector passes.

## 4. Problems
| Time | Severity | Problem | Reference comparison | Correction |
|---|---|---|---|---|
| 00:53–00:57 | Major | The Weeping Mother rig is off-model: square block head, horizontal stripes, stiff rod forelimbs, no shaggy hide or long claws. | Weeping Mother sheet: enormous emaciated bear, pronounced hunched back, matted patchy hide in jagged strips, shelf fungus on the chest and back, elongated forelimbs with long claws, multi-segmented split jaw. | Rebuild her silhouette from the sheet's 3/4 front view: a wedge skull with a long muzzle and jaw segments; a huge hump with fungus shelves; 15–25 jagged hide-strip polygons hanging from the back and belly, each swaying on its own pivot; forelimbs 1.4 times hind-limb length with 3 joints and 4–5 long hooked claws. |
| 00:56–00:59, 00:59–01:02 | Major | The Widow and Stag rigs are wiry and toy-like: thin stick legs, little mass or texture. | Lantern Widow sheet: branch-like segmented legs with thorns and a lit edge. Hollow Stag sheet: torn, layered fibrous hide hanging in strips, back tendrils. | Give each leg segment a tapered 4–6 sided polygon with a shadow facet and 1–2 thorns (Widow). Add 10–20 hanging hide-strip polygons with sway and back tendrils (Stag). Thicken the Stag's upper legs by about 2x. |
| 00:50–00:52 | Minor | The Glassback's crystals are uniform pale triangles, and they glow in a silhouette shot. | Glassback sheet: irregular, fractured, translucent plates in graded sizes; style guide reveal ladder: the first sighting is a silhouette with only the eyes lit. | Vary the plate sizes and angles (3–5 facets each, a few broken), tint them to slate-glass, and keep them dark in the silhouette shot with only a thin rim. |
| 01:00 | Minor | The Stag's head turn pops between two poses. | Style guide: one action eased in and out over 1–2 s. | Add an intermediate pose and tween the facet vertices between the poses (morph), easing over 1 s. |

## 5. Animator instructions
1. Rebuild the Weeping Mother rig to the sheet's silhouette (see issue 1). This is the biggest point loss.
2. Add mass and texture to the Widow's legs and the Stag's hide (see issue 2).
3. Irregular slate-glass crystal plates for the Glassback, dark in its silhouette shot.
4. Morph-tween the Stag's head turn.
5. Keep everything else.

## 6. Final decision: **REVISION REQUIRED**

## 7. Required corrections
- [Major] 00:53–00:57: Rebuild her silhouette from the sheet's 3/4 front view: a wedge skull with a long muzzle and jaw segments; a huge hump with fungus shelves; 15–25 jagged hide-strip polygons hanging from the back and belly, each swaying on its own pivot; forelimbs 1.4 times hind-limb length with 3 joints and 4–5 long hooked claws.
- [Major] 00:56–00:59, 00:59–01:02: Give each leg segment a tapered 4–6 sided polygon with a shadow facet and 1–2 thorns (Widow). Add 10–20 hanging hide-strip polygons with sway and back tendrils (Stag). Thicken the Stag's upper legs by about 2x.

## Inspector (technical QC)
Duration 67.0 s · 8.29 MB · 1280x720 @ 30 fps · loudness -14.2 LUFS · held frames 70% · mean brightness 47.8 · 26 shots, median 2.47 s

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

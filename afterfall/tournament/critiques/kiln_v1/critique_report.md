# ANIMATION CRITIQUE REPORT: kiln v1 (round 1)

Critic: Chief Animation Critic and Visual Quality Director, AFTERFALL.
Reference basis: AFTERFALL style bible (doc 'SCP Animated Style Guide (for AFTERFALL)', built from the analysed SCP reference video) plus the four creature reference sheets. The Life If reference videos (project files, reference_knowledge/videos/) were not reachable from this environment, so no comparison here is drawn from them.

## 1. Overall assessment
Real 3D gives Kiln the best environments and lighting of the round: a deep street canyon under a red sky with real perspective, a modelled crater with an ember glow, a warehouse lit by the Lantern Widow's own abdomen, and the only exposure on target (mean 44.3). The Widow descending on silk is the best match to her sheet's hanging pose. But the people are faceless block figures, so the fear and love beats, which the story rests on, carry no expression. The impact reads as white slivers between buildings, and the cards' jittered type mixes letter cases.

## 2. Quality scores: **67.0 / 100** (poor)

| Category | Weight | Score /10 | Weighted | Reason |
|---|---|---|---|---|
| Character consistency | 15 | 7 | 10.5 | Creatures are on-model sheet cut-outs placed in 3D. People are faceless block figures with hexagon heads, which are not the style guide's 7.5-head faceted people with a square jaw and face plane. |
| Animation quality | 20 | 6 | 12.0 | The Widow descent and pulse is good, and the run cycles exist. The Glassback head raise and the Weeping Mother jaw drop are subtle warps. The cut-outs are flat cards, so any camera orbit would expose them; the moves are kept timid. |
| Facial expressions | 10 | 4 | 4.0 | The love embrace (0:22), the watchers (0:34) and the looter are faceless silhouettes; no fear or love is readable on a face. Creature faces are static except the eye glows. |
| Environment and assets | 10 | 8 | 8.0 | The best sets of the round: street canyon, shopfront, tins shelf, crater, highway rubble, forest, warehouse beams. Small issue: the TV watcher at 0:12 is a crude hexagon at the frame edge. |
| Cinematography | 15 | 7 | 10.5 | Low-angle canyon shots and silhouettes against the meteor are strong. The cameo framings are similar medium-wides with no step closer each time; the Stag is cropped at the chest and is not beside a victim. |
| Lighting and rendering | 10 | 8 | 8.0 | One motivated key per shot, translucent cones, a real emissive abdomen light, and hue grading per sequence. Some Cycles speckle in soft areas, hidden by grain. |
| Visual storytelling | 10 | 7 | 7.0 | The beats are in order and the looter at 0:24 reads by pose. Without faces, 'some spend their last moments with loved ones' is weak, and the impact (0:40) reads as white slivers rather than a hit. |
| Transitions and pacing | 10 | 7 | 7.0 | A clean build into a cluster at 26–31 s, with a hard cut to black. The 'THE WORLD DIDN'T END' card is missing from the sampled frames (0:42 is black), and the mutation section has only two images. |

## 3. What was done well
- Depth and parallax: the street canyon (0:18, 0:30) and crater (0:46–0:49) are real 3D sets with atmospheric falloff.
- Motivated lighting: a moon cone on the Glassback, and the abdomen glow lighting the warehouse beams (0:58). Exposure is on target (44.3) with no crushed blacks.
- The Lantern Widow descends on silk while pulsing, the only render that stages her as the sheet's 'hanging / descending' poses.
- Diegetic CRT warning with the meteor graphic, and the space shot gives the meteor real scale against Earth.
- The Inspector passes on every check; the audio runs the full length with silence before the impact.

## 4. Problems
| Time | Severity | Problem | Reference comparison | Correction |
|---|---|---|---|---|
| 00:22–00:39 | Major | The people have no faces; the love and fear beats are unreadable. | Style guide: faces cut at chest or chin are the dominant shot size; victims carry the fear; pushed expressions. | Add a faceted head rig (skull plane plus a face plane at an angle, almond eyes, brow wedges, mouth polygon) and cut to a medium close-up of the couple (her eyes closed, his brows up in fear) at 00:22, and of a child's face lit by the meteor at 00:36. |
| 00:39–00:42 | Major | The impact reads as white slivers between flat buildings; the shockwave isn't visible. | Brief beat 8: white flash, shockwave, camera shake. | Make the flash a full-frame white-out for 4 frames, then a visible ring of dust and debris sweeping outward toward camera, with buildings tilting and silhouettes lifting before the cut to black. |
| 01:00 | Major | Hollow Stag cropped at the chest and not beside a victim. | Sheet: reverse-jointed legs; style guide reveal ladder ends beside a victim. | A full-body low angle in an overgrown street, then a push to the skull with a faceted survivor's head in the foreground. |
| 00:02, 00:16, 00:32 | Minor | Card lettering mixes upper- and lower-case glyph sizes ('NoBODY', 'coMING'), so it looks like a font bug. | Style guide: hand-drawn, slightly uneven ALL CAPS. | Use one cap height with only ±4% size jitter and ±2° rotation per letter. |
| 00:42 | Minor | 'THE WORLD DIDN'T END' card missing or unreadable. | Brief beat 9. | Hold the card for 1.5 s at full bone opacity before 'IT CHANGED'. |

## 5. Animator instructions
1. Build a faceted head rig for people and give the love beat (00:22) and the watchers (00:36) real faces with pushed expressions.
2. Rebuild the impact (00:39): 4 frames of full white, then a visible debris shockwave toward camera, the camera shake, and the cut to black.
3. Restage the Hollow Stag full-body, then beside a survivor's head (the final rung of the ladder).
4. Fix the card lettering to all caps with small jitter, and make sure 'THE WORLD DIDN'T END' holds for 1.5 s.
5. Make the Glassback head raise (15°) and the Weeping Mother jaw split (about 35°) bigger so they read; keep the Widow descent.

## 6. Final decision: **REVISION REQUIRED**

## 7. Required corrections
- [Major] 00:22–00:39: Add a faceted head rig (skull plane plus a face plane at an angle, almond eyes, brow wedges, mouth polygon) and cut to a medium close-up of the couple (her eyes closed, his brows up in fear) at 00:22, and of a child's face lit by the meteor at 00:36.
- [Major] 00:39–00:42: Make the flash a full-frame white-out for 4 frames, then a visible ring of dust and debris sweeping outward toward camera, with buildings tilting and silhouettes lifting before the cut to black.
- [Major] 01:00: A full-body low angle in an overgrown street, then a push to the skull with a faceted survivor's head in the foreground.

## Inspector (technical QC)
Duration 69.0 s · 8.34 MB · 1280x720 @ 30 fps · loudness -13.2 LUFS · held frames 79% · mean brightness 44.3 · 24 shots, median 2.5 s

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

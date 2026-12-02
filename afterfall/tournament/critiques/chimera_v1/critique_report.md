# ANIMATION CRITIQUE REPORT: chimera v1 (round 1)

Critic: Chief Animation Critic and Visual Quality Director, AFTERFALL.
Reference basis: AFTERFALL style bible (doc 'SCP Animated Style Guide (for AFTERFALL)', built from the analysed SCP reference video) plus the four creature reference sheets. The Life If reference videos (project files, reference_knowledge/videos/) were not reachable from this environment, so no comparison here is drawn from them.

## 1. Overall assessment
The best-edited trailer of round 1. The cuts land on horn hits, the montage tightens into a 1 s cluster, and there is silence before the impact. The meteor that fills the sky is finally a readable faceted rock, and the Weeping Mother's jaw split is the strongest creature moment in the field. Creature framing follows the reveal ladder and ends with the Stag behind a victim. It is held back by severe under-exposure: mean brightness 24.8, an Inspector fail, and the creatures sit near black. The cards also use a clean condensed sans instead of hand-lettered caps.

## 2. Quality scores: **72.0 / 100** (acceptable, revise)

| Category | Weight | Score /10 | Weighted | Reason |
|---|---|---|---|---|
| Character consistency | 15 | 8 | 12.0 | Creatures are on-model sheet cut-outs, and the Mother's split jaw matches her sheet exactly. The people keep their construction. Faint dark keying halos remain on the cut-out edges (the Glassback's back plates at 0:52). |
| Animation quality | 20 | 7 | 14.0 | The Mother's jaw split is effective, but it's a 0.7 s dissolve between two drawings rather than a rig. The Widow pulse and the Stag head turn are small but clean, and the run cycles are stiff. Held-frame ratio 70% suits the style. |
| Facial expressions | 10 | 7 | 7.0 | Love (cheek-to-cheek, eyes closed), terror (the scream at 0:30) and the Mother's cry all read. The couple's faces are slightly crude in their hand placement. |
| Environment and assets | 10 | 6 | 6.0 | The CRT room, the shop and the crater work. The 0:28 montage shot is an abstract tangle of dark legs that doesn't read as a place, and the cameo sets are near-black voids, so the habitats are lost. |
| Cinematography | 15 | 8 | 12.0 | Strong shot design: a silhouetted viewer in the foreground at the CRT, a low angle on the watchers, the victim and monster stacked in depth (as at 2:54 in the reference), and the Mother's medium close-up filling half the frame. |
| Lighting and rendering | 10 | 5 | 5.0 | Mean brightness is 24.8 (target 45–70, Inspector fail), and most shots sit at 10–30. The light cones exist, but the grade crushes them. Only the Widow's glow and the impact are properly exposed. |
| Visual storytelling | 10 | 8 | 8.0 | Every beat reads except the 0:28 montage shot and the 'THE WORLD DIDN'T END' card, which is too dark to see at 0:42 (the frame is black). |
| Transitions and pacing | 10 | 8 | 8.0 | The best build of the round: hits on the cuts, the cluster, silence before the impact, a hard cut to black, then the cameo sting rhythm into the title. The title fades out a little early (1:08 is already dim). |

## 3. What was done well
- The edit: 27 shots driven by one shot list that also drives the score, so cuts and hits line up, and the montage accelerates 2.4 s, 1.6 s, 1.2 s, 1.1 s, 1.0 s (24.4–32.6).
- The meteor over the watchers (0:36–0:39) is a faceted, lit rock, the only render this round where that beat reads.
- The Weeping Mother's jaw split (0:54–0:57) opens wide and holds, matching the sheet's 'jaw split / full extension' heads, with a cry on the audio.
- The reveal ladder: Glassback wide in a moon cone, then Mother medium close-up, then Widow close, then Stag behind a silhouetted victim.
- People act: the CRT viewer silhouette, the couple cheek-to-cheek, the looter running with a box through glass, and a full scream close-up.

## 4. Problems
| Time | Severity | Problem | Reference comparison | Correction |
|---|---|---|---|---|
| 00:00–01:08 | Critical | Severe under-exposure: mean brightness 24.8, most shots 10–30; creature detail lost in the cameos. | Style guide mean brightness 58 (median 48); brief 45–70. | Remove the extra darkening in the ffmpeg grade (or vignette). Target shot means of 45–60 by raising the midtones (gamma about 0.8) and lifting each creature with its motivated source: moon cone, campfire, abdomen glow, streetlight. |
| 00:02, 00:16, 00:34, 00:42 | Major | Title cards use a clean condensed sans. 'THE WORLD DIDN'T END' is near-invisible. | Style guide: a hand-drawn, slightly uneven all-caps font, white on a dark textured background. | Switch the cards to a hand-lettered caps face (for example Permanent Marker or Rock Salt, with per-letter jitter), in bone #e6dcc6 at full opacity, held at least 1.5 s. |
| 00:28 | Major | The montage shot is an unreadable tangle of dark legs. | Brief beat 5: people running, looting, scavenging; each shot must read in 1 s. | Replace it with one clear silhouette action that reads in 1 s, for example the scavenger's hand sweeping tins into a bag, side lit. |
| 00:54–00:56 | Minor | The jaw split is a cross-dissolve between two drawings, so both jaws are visible mid-blend. | Style guide: puppet rigs rotate parts at joints; no frame-by-frame redraw. | Rig the jaw as separate segments (upper, lower, left and right) pivoting from the skull, and open them over 1.0 s with an ease-out and a 2-frame anticipation close. |
| 00:06–00:11 | Minor | Space: the meteor is a tiny dot far from a small Earth, so there is no threat scale. | Brief beat 2: a burning meteor drifts towards a small Earth, slow push-in. | Put the meteor large in the foreground third with its trail pointing at Earth, and push in 1.00 to 1.12. |

## 5. Animator instructions
1. Fix the exposure first: every shot's mean brightness 45–60. Check per shot, not overall, and keep the deep blacks only in the vignette corners.
2. Re-letter all cards in a hand-drawn caps face in bone, and make sure 'THE WORLD DIDN'T END' is visible for 1.5 s.
3. At 00:28 swap the tangle-of-legs shot for one clear 1 s action (the scavenger's hand sweeping tins).
4. At 00:54 replace the jaw dissolve with a segmented jaw rig opening over 1.0 s with an ease-out; keep the cry on the audio.
5. At 00:06 make the meteor big and close with its trail aimed at Earth.
6. Let the cameo sets show habitat (rubble highway, forest, warehouse, overgrown street) once the exposure is lifted.

## 6. Final decision: **REVISION REQUIRED**
Blocked by 1 open Critical issue(s).

## 7. Required corrections
- [Critical] 00:00–01:08: Remove the extra darkening in the ffmpeg grade (or vignette). Target shot means of 45–60 by raising the midtones (gamma about 0.8) and lifting each creature with its motivated source: moon cone, campfire, abdomen glow, streetlight.
- [Major] 00:02, 00:16, 00:34, 00:42: Switch the cards to a hand-lettered caps face (for example Permanent Marker or Rock Salt, with per-letter jitter), in bone #e6dcc6 at full opacity, held at least 1.5 s.
- [Major] 00:28: Replace it with one clear silhouette action that reads in 1 s, for example the scavenger's hand sweeping tins into a bag, side lit.

## Inspector (technical QC)
Duration 68.6 s · 6.83 MB · 1280x720 @ 30 fps · loudness -14.3 LUFS · held frames 70% · mean brightness 24.8 · 12 shots, median 2.16 s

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
| low_key_brightness | FAIL |

# ANIMATION CRITIQUE REPORT: marrow v1 (round 1)

Critic: Chief Animation Critic and Visual Quality Director, AFTERFALL.
Reference basis: AFTERFALL style bible (doc 'SCP Animated Style Guide (for AFTERFALL)', built from the analysed SCP reference video) plus the four creature reference sheets. The Life If reference videos (project files, reference_knowledge/videos/) were not reachable from this environment, so no comparison here is drawn from them.

## 1. Overall assessment
The strongest storytelling so far. Every beat of the brief is staged with a person in it: the CRT, the running crowd, the couple, a looter with a crowbar mid-swing in a shower of glass, a scavenger stuffing tins into a bag, a screaming face, and the Hollow Stag's glowing skull right beside a survivor. The creatures are sheet art rigged into puppets, each in its own habitat and following the reveal ladder. It loses points on exposure (mean 32.8, far below target), crude procedural mutation macros, an unreadable meteor-filling-the-sky shot, and an audio true peak above 0 dBFS.

## 2. Quality scores: **69.5 / 100** (poor)

| Category | Weight | Score /10 | Weighted | Reason |
|---|---|---|---|---|
| Character consistency | 15 | 8 | 12.0 | Creatures are on-model (sheet art) and the people keep the same construction from shot to shot. Minor: the creatures are softer than the crisp polygon people, and the Weeping Mother's jaw at full split is small and muddy (burst 56–58 s). |
| Animation quality | 20 | 6 | 12.0 | The crowd runs, the crowbar swings and the shards burst, but the actions are stiff with no anticipation (the looter swing at 0:26 starts at full speed). The creature actions read but are small: the Glassback head raise is a few degrees, the Widow pulse is good, the Stag head turn is good. |
| Facial expressions | 10 | 7 | 7.0 | The best acting of the field: fear, love (her head on his shoulder), a scream, a sideways glance. Mouth shapes are clean polygons, as in the style guide. |
| Environment and assets | 10 | 7 | 7.0 | Distinct, readable sets: CRT living room, burning street, shopfront, grocery shelves, crater, highway, forest camp, warehouse. The mutation macros (0:48–0:51: hexagon tiles with white pyramids, octagon blobs, a stick antler) look like placeholders and don't match the sheets' textures. |
| Cinematography | 15 | 7 | 10.5 | Good framing: off-centre subjects and depth in the two-shots, with the Stag shot stacking a victim in front and the monster behind, as at 2:54 in the reference. The space shot repeats a small Earth with a distant meteor. The 'meteor fills the sky' shot (0:36) is an abstract orange ring cut off by the frame top, which does not read as a rock. |
| Lighting and rendering | 10 | 6 | 6.0 | One hue per sequence (slate, red street, amber warehouse) and good emissive glows. But mean brightness is 32.8 against the 45–70 target, and the creature shots sit around 25–30, so the creatures' detail is lost. |
| Visual storytelling | 10 | 8 | 8.0 | The whole story is told in pictures: warning, panic, love and greed, impact, aftermath, creatures, title. The only gap is the 'meteor fills the sky' beat, which is ambiguous. |
| Transitions and pacing | 10 | 7 | 7.0 | A clean build from long establishing shots to the 1.1 s cluster, silence before the impact, and a 2 s hold on black after it. The mutation montage (0:46–0:52) drags on weak images; the title holds well. |

## 3. What was done well
- Both halves of the panic beat read: the looter at 0:26 (crowbar, glass particle burst) and the scavenger at 0:28 (tins into a bag), plus the scream close-up at 0:30, which is the style guide's 'victims carry the fear'.
- The reveal ladder is followed: the Glassback on a night highway (0:52), the Weeping Mother at a forest campsite with a tent (0:56), the Lantern Widow under warehouse beams (0:58–1:01), then the Hollow Stag beside a survivor's head (1:02), exactly the guide's final rung.
- Creatures are on-model sheet cut-outs with habitats that match their sheets.
- Pushed, readable faces: fear on the man and woman (0:22–0:24), terror at 0:30, and the survivor's sideways glance at the Stag.
- Quick-cut cluster 27.8–32.7 s at about 1.1 s per shot, cut on the score's accelerating pulse.

## 4. Problems
| Time | Severity | Problem | Reference comparison | Correction |
|---|---|---|---|---|
| 00:00–01:09 | Major | Under-exposed throughout: mean brightness 32.8; creature cameos about 25–30. | Style guide mean brightness 58 (median 48); brief 45–70. | Lift the grade so shot means sit at 45–60: raise the midtones (gamma about 0.85) rather than the blacks, and add a rim light on each creature from its motivated source. |
| audio | Major | True peak +0.6 dBFS, so the audio clips (Inspector fail). | Delivery spec: true peak at or below -1 dBTP. | Run loudnorm with TP=-1.5, or add a true-peak limiter after the impact boom. |
| 00:36–00:39 | Major | The 'meteor fills the sky' shot is an orange ring and fan cropped by the frame top. It doesn't read as a meteor. | Brief beat 7: the meteor fills the sky over silhouettes watching. | Show the whole meteor as a faceted, lit rock with a trail, about 60% of frame height, descending slowly (scale 1.0 to 1.2) above the silhouettes. Keep the burning halo behind it, not instead of it. |
| 00:46–00:52 | Major | Mutation macros are crude procedural placeholders (hex tiles with white pyramids, octagon blobs, a stick antler). | Sheets: 'Crystalline plates (translucent/fractured)', 'Fungal growth (chest)', 'Interior detail (glowing organisms)', 'Back growths'. | Build each macro from the sheet detail panels (crystal plates, fungal shelf, abdomen interior, ribcage core) with one growth action: crystal scaling up through scales, fungus shelves spreading by scale 0 to 1, glow pulsing on. |
| 00:26.0 | Minor | The looter's crowbar swing has no anticipation or follow-through. | Style guide: one action eased in and out over 1–2 s. | Add a 6-frame wind-up (arm back 25°), a fast swing (4 frames), and a 6-frame follow-through that settles with the shards. |
| 00:52–01:04 | Minor | Creature name captions are lower-third text not on an object. | Style guide: text lives on objects; no subtitles. | Remove the captions, or move each name onto a prop (a road sign for the Glassback, a carved tree for the Mother, a warehouse stencil for the Widow). |

## 5. Animator instructions
1. Lift the global grade so every shot's mean brightness is 45–60, and add a motivated rim light to each creature (streetlight, campfire, abdomen glow, street lamp). Don't raise the black floor.
2. Put a true-peak limiter at -1.5 dBTP on the final mix; the impact boom is the culprit.
3. At 00:36–00:39 replace the ring with a full faceted meteor and trail descending above the silhouettes. One silhouette pulls a child in at 00:37.
4. At 00:46–00:52 rebuild the four mutation macros from the sheet detail panels, each with one growth action eased over 1 s.
5. At 00:26 give the crowbar swing anticipation and follow-through (see the issue table).
6. Push the Glassback head raise to about 12° and open the Weeping Mother's split jaw wider (about 35°) at a larger scale, so the cry reads.

## 6. Final decision: **REVISION REQUIRED**

## 7. Required corrections
- [Major] 00:00–01:09: Lift the grade so shot means sit at 45–60: raise the midtones (gamma about 0.85) rather than the blacks, and add a rim light on each creature from its motivated source.
- [Major] audio: Run loudnorm with TP=-1.5, or add a true-peak limiter after the impact boom.
- [Major] 00:36–00:39: Show the whole meteor as a faceted, lit rock with a trail, about 60% of frame height, descending slowly (scale 1.0 to 1.2) above the silhouettes. Keep the burning halo behind it, not instead of it.
- [Major] 00:46–00:52: Build each macro from the sheet detail panels (crystal plates, fungal shelf, abdomen interior, ribcage core) with one growth action: crystal scaling up through scales, fungus shelves spreading by scale 0 to 1, glow pulsing on.

## Inspector (technical QC)
Duration 69.0 s · 8.66 MB · 1280x720 @ 30 fps · loudness -14.0 LUFS · held frames 78% · mean brightness 32.8 · 15 shots, median 3.2 s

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
| true_peak_le_-1 | FAIL |
| no_long_frozen_spans | pass |
| low_key_brightness | pass |

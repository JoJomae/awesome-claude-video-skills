# ANIMATION CRITIQUE REPORT: scavenger v3 (round 3)

Critic: Chief Animation Critic and Visual Quality Director, AFTERFALL.
Reference basis: AFTERFALL style bible (doc 'SCP Animated Style Guide (for AFTERFALL)', built from the analysed SCP reference video) plus the four creature reference sheets. The Life If reference videos (project files, reference_knowledge/videos/) were not reachable from this environment, so no comparison here is drawn from them.

## 1. Overall assessment
A solid fidelity pass with every requested fix done. The Glassback rig is now deep, arched and armoured, with faceted scale rows and fractured crystal clusters graded along the spine (0:51–0:54). The Hollow Stag has a 7-rib hollow ribcage with its core glowing inside, three layers of physics-driven hide strips, and twisted, forked antlers. The Widow's legs are thick, thorned and high-kneed, on a visible descent from the beams. The rooftop couple now act. The pipeline runs from one command, including the rig-vs-sheet comparison sheets. The remaining faults are small: an eye-glow glitch on the skull close-up, and a small Stag in its full-body shot.

## 2. Quality scores: **73.5 / 100** (acceptable, revise)

| Category | Weight | Score /10 | Weighted | Reason |
|---|---|---|---|---|
| Character consistency | 15 | 7 | 10.5 | Glassback, Mother, Widow and Stag are all recognisably on-model now. They're still simpler than the paintings: the plates are 3-facet shards and the antlers are less sprawling. |
| Animation quality | 20 | 7 | 14.0 | Planted IK gaits, the jaw split, the descent with a silk bounce, physics hide strips. The watchers are stiff. |
| Facial expressions | 10 | 7 | 7.0 | The couple now carry fear and grief; the survivor beside the Stag reads. |
| Environment and assets | 10 | 7 | 7.0 | Habitats are good. The mutation inserts are 0.6 s flat graphics; the fungus one is still abstract. |
| Cinematography | 15 | 8 | 12.0 | The full ladder, including the skull close-up rung. The Stag's full-body framing is now small. |
| Lighting and rendering | 10 | 7 | 7.0 | Exposure on target (56.1); the Widow is the shot's only source. The highway is flat-lit. |
| Visual storytelling | 10 | 8 | 8.0 | Every beat reads. |
| Transitions and pacing | 10 | 8 | 8.0 | The cameos breathe now, and the build to the title is good. |

## 3. What was done well
- The Glassback rebuilt to the sheet: deep, arched body, short neck, heavy clawed legs, irregular crystal clusters.
- Hollow Stag: a real hollow ribcage with the glow inside, pymunk hide layers, twisted forked antlers.
- The Lantern Widow's descent with a high-knee huntsman spread and a pulsing abdomen as the only light.
- The Weeping Mother rig is kept: hunched, a fungus hump, a split-jaw cry.
- Every cameo is at least 2.5 s, so gait plus action land; the pipeline is fully scripted.

## 4. Problems
| Time | Severity | Problem | Reference comparison | Correction |
|---|---|---|---|---|
| 01:02–01:04 | Minor | In the Stag skull close-up, the faked turn stacks both eye glows into an '8' shape. | Hollow Stag sheet: two separate amber eyes in the sockets. | Keep the far eye hidden until the turn passes 45°, then place it in its own socket, offset horizontally. |
| 00:59–01:01 | Minor | The Stag is small in its full-body shot. | Style guide reveal ladder: each sighting a step closer than the last. | Frame it about 1.4x larger; let the antler tips crop at the top of frame. |
| 00:46–00:49 | Minor | The mutation inserts are 0.6 s flat graphics; the fungus one is abstract. | Sheets' detail panels. | Give the fungus insert shelf discs growing out from fur with an eased scale. |

## 5. Animator instructions
1. Fix the skull close-up eye glitch.
2. Frame the Stag's full-body shot larger.
3. One sheet-like detail pass on the fungus insert.
4. One weight shift for each of the watchers at 00:34.

## 6. Final decision: **REVISION REQUIRED**

## 7. Required corrections

## Inspector (technical QC)
Duration 69.7 s · 7.96 MB · 1280x720 @ 30 fps · loudness -14.0 LUFS · held frames 65% · mean brightness 56.1 · 27 shots, median 1.9 s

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

# ANIMATION CRITIQUE REPORT: winter_gate_test v3 (Vellum)

Critic: Warden, Chief Animation Critic and visual quality gate. Render: `/tmp/claude-0/-home-user-awesome-claude-video-skills/481fd814-9625-59e6-bbbe-1b1b2a3b9f2d/scratchpad/test3min/winter_gate_test_v3.mp4`. Judged against `critic/RULES.md`, the SCP Animated Style Guide (`afterfall/STYLE_GUIDE.md`) and the channel style bible (`CHANNEL_STYLE.md`).

## 1. Overall assessment
v3 closes five of the six v2 items. The 2:37.3-2:41 treadmill is gone: the camera is locked and Wesley walks through the frame from x~833 (2:37.5) to x~449 (2:41) at about 100 px/s, boots plant on the textured snow and the knees bend forward on every step (rule 35 still clear). The snowmobile is now a dark silhouette with a helmet, windscreen, cowl and a lit lamp disc, the counter thumb is bent in two phalanges with the pad on the plunger, the shovel blade is a darker square, and 2:38-2:42 measures 82-83 (cap 85). The dread hand has warm skin and knuckle facets but is still a boxy cup with a pale diagonal strip across the palm. The Major that remains is the tail of the crane: from about 2:45.5 to 2:49 the figure sits at screen x~230 (231, 232, 230 at 2:46, 2:47 and 2:48, sampled each second) and the snow marks around him do not move (ground phase correlation 0 px, 2:45.5-2:47.2), yet he keeps a full-cadence walk cycle with the shovel. That is a treadmill, not an accepted crane: in v2 he kept crossing the frame through the same crane (x 678 at 2:42 to 105 at 2:50), so this is a regression in the second half of shot 22, introduced by the lock-then-track fix. Vellum's 35 foot-lock warnings at 2:43.0-2:48.9 are this. The 1 px tracker fail at 2:49.47 is below what I can see in the frames and I treat it as noise.

## 2. Score: **80.8 / 100** (raw weighted 80.8; no cap)

| Category | Weight | Score /10 | Weighted | Reason |
|---|---|---|---|---|
| Physical integrity, motion and body mechanics (A, C, J) | 20 | 7 | 14.0 | The v2 treadmill at 2:37.3-2:40.9 is fixed: with the camera locked he travels about 100 px/s across the frame (x 833 at 2:37.5, 725 at 2:38.5, 615 at 2:39.5, 503 at 2:40.5) and the stance boot stays on its snow mark in the crop bursts. Knees bend forward on every step in 2:37-2:49 crops (rule 35 clear, no new Critical), contact/down/passing/up read, hip bobs, far arm swings and the shovel stays in the near hand (37, 39-41). Held at 7 by one Major: from about 2:45.5 to 2:49 (and tapering from 2:43) he steps at full cadence while his screen x stays at about 230 and the snow marks beside him do not move (rule 38). v2 had him crossing the frame in this window, so it is a regression. |
| Character consistency (B, 44) | 15 | 8 | 12.0 | On model everywhere. The counter thumb now has two bent phalanges with the pad on the plunger (0:03, 0:29.7, 2:34 frames) and reads as a thumb, not a bracket; four fingers wrap the case. The 1:46.5-1:50 hand has warm pink knuckle facets and finger tops, but at about 85 px it is still a rectangular grey-brown cup with a pale diagonal strip across the palm and no wrist taper, so it only half reads as a fist (rule 44). |
| Atmosphere and scare craft (F) | 15 | 8.5 | 12.8 | Restrained dread unchanged: empty road, own prints behind him, none ahead, the elk, the lights-off sequence. The morning walk now reads as a person going somewhere for most of its length. The last 3.5 s of it, stepping on the spot, trims the effect. |
| Cinematography (D, 54) | 15 | 8 | 12.0 | Compositions and slow pushes unchanged. The locked-then-crane move works for the first 4 s (he walks through frame, then the world opens up). The crane tail is weaker because the camera tracks a figure that is not travelling. The snowmobile insert at 0:26.7-0:27.47 now reads as a machine coming down the road, in front of the gate arm. |
| Light and darkness (E, 51-53) | 10 | 8.5 | 8.5 | Morning brightness 2:38-2:42 is 82.2, 82.3, 82.2, 82.2, 81.5 (cap 85) and falls to 72-73 by 2:49. The first second is a fade from black (3.7 at 2:37). Night grade, lamp cone, wall shadow and window key unchanged and consistent. Film mean 57.7. The snowmobile lamp is a bright disc with no spill cone, a small rule 53 miss. |
| Environment and assets | 10 | 8 | 8.0 | Snowmobile now has a helmet, windscreen/shoulder block, cowl and lamp but no visible ski tips; the world-anchored snow texture and boot prints on the road read as snow; the shovel blade is a darker grey square against the lighter snow and is readable. Gate, gatehouse, elk and trees unchanged and good. |
| Visual storytelling and continuity (G, 45) | 10 | 9 | 9.0 | The snowmobile beat now tells (something comes down the road and the arm stays down). Prints trail behind him and none lie ahead. The 0:29.66 click still shows the wheel rolling 5 to 6 in the 0:29.7 frame. Car, light and prop continuity hold. |
| Transitions, pacing and sound (46-50, 55-56) | 5 | 9 | 4.5 | Cut structure unchanged, 27 shots, median 7.8 s. Loudness -16.04 LUFS, true peak -3.68 dBTP, six clicks at 0:01.55, 0:24.21, 0:29.66, 1:30.33, 1:31.78, 1:33.53 unchanged from v2 and their visual events unchanged. |

Open issues: **0 Critical, 1 Major, 2 Minor**.

## 3. What was done well

## 4. Problems (Critical first)

| # | Time | Rule | Severity | Problem | Reference comparison | Tag |
|---|---|---|---|---|---|---|
| 1 | 2:45.5-2:49.0 (starts to taper at 2:43) | 38 (3) | Major | Treadmill in the crane tail. Orange-jacket centroid sits at screen x 236, 231, 232, 230 at 2:45, 2:46, 2:47, 2:48 while the snow marks beside him and the road edge near him do not scroll (phase correlation 0 px at 2:45.5, 2:46, 2:46.5, 2:47) and the crop burst (burst_2m45.50_2m48.50_crop.jpg) shows both boots going through a full contact/passing cycle every 0.6 s with the dark snow marks fixed beside him. He walks on the spot at about 40-60 px figure height. Between 2:41 and 2:45 his screen speed falls from about 100 to about 20 px/s with unchanged cadence, so stride shortens on screen during the camera's turn. In v2 he crossed the frame through the same crane (x 678 at 2:42, 560 at 2:44, 371 at 2:46, 217 at 2:48), so this is new in v3. Vellum's 35 warnings at 2:43.0-2:48.9 match. This is not an accepted crane: the crane rescales the frame, it does not stop the walker's ground travel. |  | `walk-foot-slide` |
| 2 | 0:26.7-0:27.47 | 53, 18 | Minor | The snowmobile now reads: dark helmet hexagon, windscreen and shoulder block, cowl and a lit lamp disc, at true scale up the road (evidence/snowmobile_0m27.png). It is a symmetric front-on block with no visible ski tips and its lamp lights nothing, so it is a boxy figure on a box for 0.8 s rather than a machine with a headlight. |  | `snowmobile-no-skis-lamp` |
| 3 | 1:46.5-1:50.1 | 44 | Minor | Improved: warm pink finger tops and knuckle facets are visible and the counter's red display shows between them (evidence/dread_hand_1m48.png). But the hand is a straight-sided grey-brown rectangle about 85 px wide with a pale diagonal strip across the palm that reads as a bandage or cuff, no wrist taper to the thin forearm, and the fingers are white rectangles standing on top of the counter rather than curling around it. Reads as a cup, not a fist. |  | `dread-hand-mitten` |
| 4 | 2:37.3-2:50.6 | 35 | Critical (resolved) | Regression check on v3: knees bend forward on every step in the 2:37.3-2:40.3, 2:41-2:44.5 and 2:45.5-2:48.5 crop bursts. No inversion. |  | `walk-reverse-knee` |
| 5 | 2:37.3-2:41.0 | 38 (3) | Major (resolved) | Resolved in v3 for the first 3.7 s: camera locked, figure crosses from x 833 to 449 at about 100 px/s and the boots plant on the world-anchored snow texture (evidence/walk burst 2:37.3-2:40.3 crop). The remaining treadmill is the separate tail issue above. |  | `walk-foot-slide-locked-section` |
| 6 | 0:01.0-0:06.0, 0:29.2-0:30.5, 2:31.4-2:36.9 | 44 | Minor (resolved) | Resolved in v3: the thumb folds in two phalanges over the top of the case and the pad sits on the plunger (evidence/counter_hand_0m03.png, counter_hand_2m34.png). It no longer reads as a bracket. |  | `counter-thumb-oversized` |
| 7 | 0:26.7-0:27.47 | 18, 45 | Minor (resolved) | Resolved in v3: dark silhouette with rider, windscreen, cowl and lamp disc, above the gate arm. A smaller residual is filed separately. |  | `snowmobile-readability` |
| 8 | 2:37.0-2:42.0 | 51 | Minor (resolved) | Resolved in v3: 82.2, 82.3, 82.2, 82.2, 81.5 per second at 2:38-2:42 (cap 85). |  | `morning-too-bright` |
| 9 | 2:37.3-2:40.3 | 41, 51 | Minor (resolved) | Resolved in v3: the blade is a darker grey square separate from the snow (evidence/shovel_2m38.5.png). |  | `shovel-low-contrast` |

## 5. Corrections for the animator (prioritised)
1. **[Major] 2:45.5-2:49.0 (starts to taper at 2:43) (rule 38 (3), `walk-foot-slide`):** Keep the lock-then-crane but make the world move with the feet for the whole crane. Option (a): let him keep crossing the frame, either by running the camera pan slower than his travel (his screen x should keep falling about 15-30 px/s down the road toward x ~120 at 2:50) so the snow marks and road edge scroll past him at stance-foot speed. Option (b): move the camera with him but scroll the snow texture and prints at his travelled ground speed (one stride is 330 units per 15 frames; at the 0.5-0.7x crane scale this is about 8-12 screen px per step). Drive ground travel by arc length along the road, not the road parameter u. Check by tracking a boot print for 90 frames: its screen position must move backwards at the stance boot's speed within 5% for every step from 2:41 to 2:50, and the footlock warnings between 2:43.0 and 2:48.9 must be 0.
2. **[Minor] 0:26.7-0:27.47 (rule 53, 18, `snowmobile-no-skis-lamp`):** Add two ski tips as dark slivers 8-10 px out to the left and right of the cowl base with a one-facet snow-lit top edge, and cast a translucent flat cone (about 6 deg, 40% alpha, warm white) from the lamp down the road toward the gate over the 0.8 s, growing 10% as it approaches.
3. **[Minor] 1:46.5-1:50.1 (rule 44, `dread-hand-mitten`):** Narrow the palm block to a 3-facet trapezoid that tapers into the wrist over about 20 px, drop the diagonal strip or move it to the back of the hand as a single lit facet, tint the finger tops the same warm tone as the face (not white), and bend each finger across the counter with a darker gap line between them. A 1 px tremble is enough.

## 6. Final decision: **APPROVED WITH MINOR FIXES**

## 7. Auto-flags: confirmed or rejected
| Flag | Verdict | Note |
|---|---|---|
| Inspector: all checks pass (brightness 57.7, 27 shots, loudness -16.04, true peak -3.68, no black spans over 0.5 s outside the declared head and tail) | pass | Audio identical to v2. |
| Vellum footlock: 35 warnings at 2:43.0-2:48.9 | confirmed | Matches the stepping-in-place seen in the 2:45.5-2:48.5 crop burst and the x~230 centroid for 2:46-2:49. Not a measurement artefact. |
| Vellum footlock: 1 tracker fail at 2:49.47, 1.09 px against 1 px floor | rejected | Below visible threshold in the frames; treated as noise. |
| Vellum footlock: mp4 foot slide <= 4.1% in the locked section | confirmed | Consistent with what the 2:37.3-2:40.3 crop burst shows. |
| Black spans 0-0.9 s and 189.9-190.87 s | rejected | Declared fade-in and end on black. |

## Recurring issues (root cause needed)
- `dread-hand-mitten` repeated from an earlier version. Root cause: **MISSING: add root_causes in scores.json**
- `walk-foot-slide` repeated from an earlier version. Root cause: Root cause: the fix locked the camera for the first 4 s but the crane section still tracks the walker while the world scroll is driven by a parameter that stops advancing, so the feet cycle with no ground travel; and Vellum's checker reports it as a warning, not a fail, because its floor is a pixel measure on a 50 px figure. Permanent fix: make the footlock check fail (not warn) whenever ground scroll under a stepping figure is under 80% of stance-foot speed for more than 1 s, and drive crane and walker from one arc-length clock.

## Inspector (technical QC, measured)
1280x720 @ 30 fps, h264 yuv420p, 190.88 s, 49.31 MB. Loudness -16.04 LUFS (ffmpeg -16.0), LRA 3.2 LU, true peak -3.68 dBTP. Mean brightness 57.7 (band [45.0, 70.0]), saturation 0.376, held frames 70%. 27 shots, median 7.8 s.

| Check | Result |
|---|---|
| resolution_16x9_720p_or_1080p | pass |
| fps_30 | pass |
| h264_yuv420p | pass |
| duration_in_range | pass |
| audio_present | pass |
| audio_covers_video | pass |
| loudness_-16_pm1 | pass |
| true_peak_le_-1dBTP | pass |
| brightness_band_45_70 | pass |
| no_black_spans_over_0.5s | pass |
| no_frozen_spans_over_2s | pass |
| no_shot_over_15s | pass |

Click/snap transients (>13 kHz): 0:01.55, 0:24.21, 0:29.66, 1:30.33, 1:31.78, 1:33.53

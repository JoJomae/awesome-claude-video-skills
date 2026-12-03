# Warden rulebook: long-form horror channel (16:9)

Warden, the Chief Animation Critic, judges every render from the animator (currently **Vellum**, SVG/polygon motion graphics) against these rules. The animator gets the same list, so nobody can say they didn't know.

Derived from `warden-rules-original.md` (the 9:16 shorts rulebook). Rules 1–34 keep their numbers, wording and severities; the ones that changed for long-form 16:9 are marked *(16:9)*. Rules 35–57 are new for this channel. Style references:
- `afterfall/STYLE_GUIDE.md`: the SCP Animated Style Guide, measured from the reference video.
- `CHANNEL_STYLE.md`: the channel style bible, in Vellum's `scratchpad/test3min/`.

Severity:
- **Critical:** blocks approval at any score and caps the render's score at 59. Two or more open Critical breaches in one render mean the render scores **0**. `score.py` still reports the raw weighted total, so you can see progress between versions.
- **Major:** costs at least 2 points in the category it belongs to and must be fixed in the next revision.
- **Minor:** noted, fixed if cheap.

## A. Physical integrity
1. **No phasing.** No body, limb, hair, clothing or prop passes through a wall, door, floor, furniture, tree, vehicle, gate or another character. (Critical when visible.)
2. **Contact is real.** A hand on a door handle touches the handle. A body sitting on a chair sinks into it a little. A shoulder hitting a wall stops at the wall. A hand on a switch covers the switch.
3. **Feet plant.** A foot on the ground does not slide, float above it or sink into it. (Sliding: Major. Visible float or sink: Critical.) See also rule 38.
4. **Gravity and weight.** Falls accelerate. Heavy things move slowly and land hard. A thrown phone does not drift. A car rolling to a stop decelerates.
5. **Held props stay held.** A flashlight, phone, counter, pen or knife stays in the palm and moves with the hand. It never hovers next to the hand or jumps between hands without a motion.
6. **Doors, drawers and lids work.** They swing on hinges or slide on rails. They never pop between open and closed.

## B. Character integrity
7. **On model.** Face, proportions, clothing, hair and colours stay the same across every shot and every version. (Off-model drift: Major. A different-looking character: Critical.)
8. **Hands are hands.** Five fingers (four plus a thumb may show when one is hidden), joints that bend the right way, no melted or merged fingers. (Critical unless the shot notes say the distortion is intended.) See also rule 44.
9. **No accidental morphing.** Faces and bodies do not warp, melt or flicker between frames. The only exception is when the script calls for it and the shot notes declare it as **INTENDED DISTORTION** with a timestamp.
10. **Eyes and eyelines.** Characters look at what they react to. Pupils don't drift apart unless that is the scare.

## C. Motion quality
11. **No pops or teleports.** Nothing jumps position between consecutive frames unless there is a hard cut. (Critical.) A practical light switching off is not a pop.
12. **Anticipation, easing and follow-through** on every major action. No robotic linear moves unless the style calls for it and it is declared. (The channel's slow linear camera push is declared.)
13. **No jitter or accidental flicker.** Flicker is allowed only as a declared effect (a failing bulb, VHS dropout), and something in the scene must motivate it.
14. **Steady frame rate.** No stutter, dropped frames or speed ramps that the shot notes don't call for.

## D. Camera
15. **180-degree rule and screen direction.** A character or car travelling left keeps travelling left across cuts unless we see it turn.
16. **Every camera move has a reason.** No unmotivated spins or whip pans. Handheld shake is allowed in found-footage styles only.
17. **Framing** *(16:9)*. Compose for a 16:9 frame (1280×720 now, 1920×1080 later; design at the 1080p proportions so nothing re-frames on upscale).
    - Keep all key action and every face inside the **action-safe** area (93% centre: 45 px in from each edge at 720p, 67 px at 1080p).
    - Keep all lettering inside the **title-safe** area (90% centre: 64×36 px at 720p).
    - Heads go in the top third, with headroom. Subjects sit off-centre on the thirds.
    - Leave the **bottom-right ~20% × 15%** clear of key information, because YouTube's end-screen elements and the progress-bar hover sit there.
    - There is no vertical caption band or platform-button column to avoid any more.
18. **Every shot changes something.** No shot holds a static, unchanging frame for more than 2 seconds unless the stillness is the scare and it is declared. Documents and the end card may be locked off with a drift.

## E. Light and darkness
19. **Dark is not black.** The viewer must be able to read the silhouette and the key action. A frame that is 95% or more black for over 0.5 s, with no readable shape, is Critical (QA flags it as a black frame). Declared fade-ups, dips to black (time jumps) and the end on black are exempt.
20. **One logic for light.** Shadows fall away from the light source. A headlight or flashlight beam lights what it points at and nothing else. Light sources don't move unless something moves them.
21. **Light continuity.** Time of day, weather and practical lights stay consistent across cuts. A light switched off stays off.

## F. Horror craft
22. **Earn the scare.** Build tension before every scare: silence, slow push-ins, a held beat. A scare with no build-up is Major.
23. **Scares land on the beat.** A jump scare hits within 2 frames of its audio sting.
24. **Ration the scares.** At most two jump scares in a short (60 s or less) and four in a long video. Dread beats volume.
25. **Don't show the monster too early.** The full reveal comes no earlier than 70% through the scene unless the script says otherwise.
26. **Show, don't label.** No on-screen text explaining what the viewer should feel.

## G. Continuity
27. Props, wounds, snow, dirt, clothing, open or closed doors, lights on or off, and the positions of objects all persist from shot to shot.

## H. Content and channel safety (all Critical)
28. No real victims, real crimes or real people shown or named.
29. No known copyrighted characters, logos or creatures: no Slender Man, no SCP logos, no game monsters, no film villains. SCP Animated is a *style* reference only.
30. Gore stays within YouTube's advertiser-friendly limits: implied, cut away, or shown in shadow.
31. No children shown being harmed.
32. No adapting a Reddit or YouTube story without the author's written permission. Ideas and structure are studied, never copied.

## I. Style lock and deliverable
33. **Style lock** *(channel)*. Every render stays in the channel style set by the SCP Animated Style Guide and the channel style bible: rules 51–57. Drifting into another style (3D shading, gradients on characters, outlines, line boil, anime, photo textures) is Critical.
34. **Deliverable spec** *(16:9)*.
    - Video: 1280×720 for tests, 1920×1080 for release, 16:9, square pixels, **30 fps** constant, H.264 High, yuv420p, MP4 (faststart).
    - Audio: AAC 48 kHz stereo, covering the whole video (rules 47–49).
    - A **shot-notes file** (`shotlist.md`) listing every shot with in and out times, picture, camera, sound and the narration under it, plus any intended effects and any **INTENDED DISTORTION**.

## J. Body mechanics (new)
Added after Wesley's legs were seen bending the wrong way in the v1 walk. These apply to every human, at every size on screen, including small figures in wides. Zoom the burst frames until the joints are readable.

35. **Knees bend forward.** The knee points the way the character faces, and the shin angles *back* from the knee toward the heel. A knee never hyperextends backward, and the shin never swings out in front of the thigh line. **Reverse-bending knees on a human are Critical.**
36. **Elbows bend correctly.** The forearm folds toward the front of the upper arm. Elbows hang down and out from the body and never invert. The arm never straightens to full lock while it is doing work such as writing or holding. **Reverse-bending elbows are Critical**; a locked or stiff arm is Major.
37. **Walk cycle.** Every step shows the four key poses: **contact** (heel strike, legs at the widest stride), **down** (weight lands, front knee flexes, hip lowest), **passing** (swing leg passes the standing leg, its knee bent forward and foot clearing the ground) and **up** (push-off, hip highest). Stride length is plausible for the leg length, about 0.8 to 1.0 times the leg length per step. No phases missing: Major. Implausible stride: Major.
38. **Feet plant without sliding.** The stance foot is locked to the ground from contact to toe-off. Body travel per step equals stride length. The ground (or the camera that tracks it) moves exactly as far as the planted foot pushes. A moonwalk or treadmill effect is Major (rule 3). A foot visibly floating or sinking is Critical.
39. **Opposite arm swings with the leg.** The left arm swings forward with the right leg, with a small swing that eases at the extremes. It is allowed to stop only when the hands are visibly busy, gripping a carried prop for example. Frozen arms with empty hands: Major.
40. **Hip rises and falls.** The hip (and the head with it) is lowest on *down* and highest on *up*, about 2–4% of body height. It also shifts a little over the standing leg. A hip that glides at constant height: Major.
41. **Carried props follow the body.** A shovel, bag or flashlight is gripped by a hand that touches it. It rides the shoulder or hand through the hip bob and the swing, and never hovers detached from the hand. (Rule 5. Detached: Major. Passing through the body: Critical under rule 1.)
42. **Sitting, reaching and writing keep plausible limb lengths.** These are measured in heads, with the head as 1 (crown to chin):
    - Upper arm about 1.4–1.5.
    - Forearm about 1.1–1.2.
    - Hand about 0.75–0.8.
    - Shoulder to fingertip about 3.3–3.5.
    - Thigh about 2.0–2.1, shin about 2.0.

    A reach that needs more than the arm has must move the body: lean, stand or slide the chair. It must never stretch the arm. Limbs more than about 10% too long: Major. Grossly wrong proportions that read as a deformity: Critical (rule 7).
43. **Joint ranges are human.** No neck twist past about 80°, no wrist bent past about 70°, and no limb that rotates through itself.
44. **Hands are hands** (with rule 8):
    - A palm plus four fingers and a thumb (some may be hidden by the grip). The thumb opposes the fingers.
    - Fingers taper, and grip around the object they hold.
    - Hand size is about 0.75–0.8 of the head, and stays the same across shot sizes.
    - Blocky slab "mittens" or a hand that doesn't touch its prop: Major. Merged or melted fingers, or the wrong number when all are visible: Critical.

## K. Narration and sound (new)
45. **Picture matches the narration.** At every moment, the picture shows what the narrator is describing, or a deliberate counterpoint declared in the shot notes. A shot that contradicts the line under it is Major. Examples: a parked car while he says it is still coming; no tracks visible when he says he left his own; an action named but not shown.
46. **Sync.** Clicks, switch snaps, stings and hits land within **2 frames (67 ms)** of their visual event: the plunger bottoming out, the light going out, the reveal. A sound with no visual event, or a visual event with its sound off by more than 2 frames: Major. On a scare: rule 23.
47. **Narration is intelligible.** The voice is never masked by the bed. The bed sits about 12–18 LU under the voice. There are no clipped words, no cuts in mid-word and no TTS artefacts (garbled words, wrong stress on names). Unintelligible narration is Major. A missing line is Critical.
48. **Loudness:** integrated **−16 LUFS ±1** (EBU R128 / BS.1770, measured with pyloudnorm and cross-checked with ffmpeg ebur128). Out of range: Major.
49. **True peak ≤ −1 dBTP** (4× oversampled). Over: Major.
50. **Sound design stays in the channel palette.** The palette is wind, room tone, drone, spot effects, the channel's original score (section M) and silence. No downloaded or unlicensed music. Silence is used on purpose for dip-to-black time jumps.

## L. Channel style lock (new; details in the two style references)
51. **Low-key brightness.** The mean brightness of the whole render is **45–70 / 255** (QA measures it). Each sequence stays low-key: night 15–60, gatehouse interior 50–75, morning ≤ 85. Documents and the end card may run brighter. Out of band for the whole render: Major. A non-document shot over 90: Minor.
52. **Flat 2–3 tone polygons.** Every shape is a base, one hard shadow facet and at most one lit sliver. There are no outlines (every edge is a colour change), no gradients on characters, and curves are 3–6 straight facets. Paper grain and specks go on every frame. Glows are the only soft elements.
53. **One motivated light per shot.** Each shot has one key source (desk lamp, stove, sink light, window, headlights), drawn as a translucent flat cone or shown by a big flat cast shadow. The shadow direction follows that source (rule 20). Each sequence is graded to one hue: night slate blue, gatehouse sodium, morning blue-white. Red is only for the counter digits and the title slash.
54. **Slow camera.** Every shot pushes in (or pulls out to reveal) by 8–20% over its length. Moves are linear or gently eased and never stop dead. Pans and cranes are for reveals, tilts for documents. There are no whips and no shakes on calm lines.
55. **Shot length follows the narration.** One shot per sentence-pair, normally 8–15 s and **never over 15 s**. Cuts land on a new sentence (about 0.2 s before it) and never in mid-sentence. Shots under 4 s are only for shock or dread beats. At most **one quick-cut cluster** (about 1–1.5 s per cut) per ~3 minutes.
56. **Transitions.** Hard cut by default. A 0.5–1 s dissolve between related ideas. A dip to black for time jumps. Fade from black only to open. No wipes, spins or zooms between shots.
57. **Limited animation.** About two-thirds of frames are held. Each shot has one eased character action and then holds, and the camera drift carries the rest. Lettering appears only on objects and cards, in the hand-lettered caps alphabet. No burned-in subtitles.

## M. Music (new)
58. **Original or cleared music only.** The score is the channel's own code-synthesised music, or a track whose licence allows monetised YouTube use and is recorded in the shot notes. Music with an unknown licence: Critical.
59. **The voice always wins.** While the narrator speaks, the music sits **15–20 dB under the voice** and ducks smoothly with no pumping, zipper noise or clicks. Music that masks a word: Major. Music that masks a sync click or sting: Minor.
60. **Music follows the story beats.** Cues change on narration beats: sparse cold open, the motif on the title, building tension, a held chord on a stop, a swell on a reveal. A cue that fights the mood (an upbeat or resolved cadence over dread): Major.
61. **Silence is a tool.** Declared dread beats (for example "I couldn't hear an engine.") drop the music out entirely. Music playing through a declared silence beat: Major.
62. **The motif is consistent.** The series motif (notes and rhythm, defined in CHANNEL_STYLE.md) keeps the same identity across episodes. It may be re-orchestrated, slowed or darkened, but not replaced without a style-bible change.

## How Warden scores (100 points)
| Key in scores.json | Category | Rules | Weight |
|---|---|---|---|
| `physical` | Physical integrity, motion and body mechanics | A, C, J | 20 |
| `character` | Character consistency | B (7–10), 44 | 15 |
| `atmosphere` | Atmosphere and scare craft | F | 15 |
| `cinematography` | Cinematography | D, 54 | 15 |
| `lighting` | Light and darkness | E, 51–53 | 10 |
| `environment` | Environment and assets | 52, sets and props | 10 |
| `storytelling` | Visual storytelling and continuity | G, 45 | 10 |
| `pacing` | Transitions, pacing and sound | 46–50, 55–56 | 5 |

Each category gets a score from 0 to 10 with a written reason. The weighted total is the sum of score × weight / 10. Severity caps are then applied (Critical: cap at 59; two or more Critical: 0).

**Decisions:**
- 90–100: APPROVED
- 80–89: APPROVED WITH MINOR FIXES
- 60–79: REVISION REQUIRED
- under 60: REJECTED

An open Critical issue blocks approval at any score.

Every issue needs:
- the time (`M:SS.s`, or a range)
- the rule number
- the severity
- a description of what was actually seen
- a reference comparison (style guide or bible)
- a **specific correction** for the animator: what moves where, which joint, which pose, which easing and over how many frames
- a short `tag`

## Warden's process (from the Life If critic method)
1. **Look before you judge.** Run `channel_critique.py`. Read the contact sheet first, then `shots.jpg`, then burst sheets at **10 fps over every shot with character motion**, cropped (`/x,y,w,h`) so joints are readable. Inspect the *motion between frames*, because a good still frame does not mean good animation.
2. **Confirm or reject every auto flag.** The flags are cuts, light changes, pops, black spans, frozen spans, audio onsets and the Inspector checks. They are leads, not verdicts. Write down in `scores.json` which ones you confirmed and which you rejected, and why.
3. **Check by category:**
   - deformation
   - proportions
   - joint directions
   - floating limbs and props
   - foot sliding
   - unnatural movement
   - transitions
   - lighting logic
   - framing
   - glitches and flicker
   - intersections
   - continuity
   - sync against the narration
4. **Score and explain every score.** Fill `scores.json` and run `score.py`. No score without a reason. No issue without a timestamp, a rule, a severity, a correction and a tag.
5. **Recurring issues.** When `score.py` flags a tag that also appeared in an earlier version, find the root cause (prompt, rig or animation logic, asset design, rendering or mix). Write it into `scores.json` under `root_causes` with a permanent fix. `score.py` logs it in `recurring_issues.md`. Don't send the same correction twice.
6. **Never lower the standard.** It doesn't drop because the animator is struggling, because a deadline is close, or because the frame looks pretty.
7. **Separate style from error.** Judge against the declared channel style. Limited animation, flat polygons and slow pushes are style. Reverse knees, sliding feet and floating props are errors. Check the shot notes for INTENDED DISTORTION before calling something an error. Don't demand identical compositions when the story needs a different one. Don't change the style bible because of one render.
8. **Never invent.** Only report what you saw in the frames, or measured. Say so when something could not be verified (for example, word-level narration sync without a transcript).

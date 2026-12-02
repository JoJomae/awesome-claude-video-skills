# AFTERFALL animation tournament: test scene brief

Five animators each render the same trailer, each with a different technical approach. After every round the Critic scores all of them with the 100-point rubric, the lowest score is eliminated, and the survivors revise from their critique. The last animator left wins.

## The scene: the AFTERFALL trailer (55–70 s)

A meteor is heading straight for Earth. Nobody saw it coming and nobody can stop it. People panic: some spend their last moments with the people they love, others steal and scavenge. The meteor hits. Things start to mutate, and the trailer ends with a cameo from each of the four AFTERFALL creatures and then the AFTERFALL title.

It has to feel like a movie trailer: title cards, a pacing build, the impact, creature reveals and the title at the end.

### Beat sheet (timings are a guide, the structure is required)

| # | Time | Beat | Notes |
|---|------|------|-------|
| 1 | 0:00–0:05 | Cold open. Black, a low drone, then card **NOBODY SAW IT COMING** | Hand-lettered caps, bone on charcoal |
| 2 | 0:05–0:12 | Space. A burning meteor drifts towards a small Earth | Slow push-in; the meteor carries the red/amber glow |
| 3 | 0:12–0:16 | A diegetic warning: a CRT, phone or newspaper showing the meteor or "IMPACT IN 6 HOURS" | Text lives on the object |
| 4 | 0:16–0:18 | Card **NOBODY CAN STOP IT** | |
| 5 | 0:18–0:32 | Panic montage, cuts getting quicker: a red sky over a city street, people running, a family or couple holding each other on a rooftop, a looter smashing a shop window and running with goods, someone scavenging tins | Cuts speed up into a 1–1.5 s cluster (the one quick-cut cluster) |
| 6 | 0:32–0:34 | Card **HOW WILL YOU SPEND THE END?** (or similar) | |
| 7 | 0:34–0:39 | The meteor fills the sky over silhouettes watching. Hold. Silence | Calm before the hit |
| 8 | 0:39–0:42 | **IMPACT**: white flash, shockwave, camera shake, then a cut to black and silence | The only big shake in the film |
| 9 | 0:42–0:45 | Card **THE WORLD DIDN'T END** then **IT CHANGED** | |
| 10 | 0:45–0:50 | Aftermath and mutation: ash falling, the crater, glowing spores, macro shots of crystal pushing through lizard scales, fungus on bear fur, a glowing spider abdomen, an antler splitting | Hints only, no full creature yet |
| 11 | 0:50–1:02 | Creature cameos, about 3 s each, one step closer on the reveal ladder each time: **The Glassback**, **The Weeping Mother**, **The Lantern Widow**, **The Hollow Stag** | Each one held mostly still, with one slow action (head raise, jaw split, abdomen pulse, head turn) |
| 12 | 1:02–1:10 | **AFTERFALL** title with the red slash, a tagline (e.g. "SURVIVAL WAS ONLY THE BEGINNING"), final sting | End on the title |

## The creatures must stay on-model

The reference sheets are in `afterfall/creature-refs/`. Study them before you design anything. The Critic checks every creature against its sheet.

- **The Glassback** (`glassback.png`): a mutated monitor lizard. Thick, low-slung body; translucent, fractured crystalline plates growing out of its back and tail in irregular rows; a long, spiked heavy tail; powerful clawed limbs; a forked tongue; small amber eyes. Charcoal, slate and grey stone tones with pale glassy highlights.
- **The Weeping Mother** (`weeping-mother.png`): a mutated female black bear, about 3.6 m. Emaciated and hunched, with a pronounced hump; shelf fungus growing on the chest and back; long, powerful forelimbs with long claws; a multi-segmented jaw that **splits** open when it "cries". Matted, patchy dark brown hide; pale fungus.
- **The Lantern Widow** (`lantern-widow.png`): a mutated huntsman spider with a 6.5 m leg span. Long, branch-like, jointed legs; a dark angular cephalothorax with several small amber eyes; a huge **translucent abdomen glowing warm yellow** with glowing organisms inside. It hangs from ceilings on web.
- **The Hollow Stag** (`hollow-stag.png`): a mutated red deer, 3.2 m. A **bare elongated skull** with amber eyes; huge twisted branching antlers; a **hollow, exposed ribcage with an amber glow inside**; long **reverse-jointed** legs; torn, layered, fibrous hide hanging in strips; fibrous tendrils along the back.

## Rule from round 2: animate the monsters, don't paste the concept art

The creature sheets are **reference only**. From round 2 on:

- **No sheet pixels in frame.** Cut-outs, crops, upscales, warps or mesh-deforms of the sheet art aren't allowed. Neither is auto-tracing the sheet images into polygons. The sheets may be used to measure proportions, pick colours, and as a drawing guide you build over by hand.
- **Each creature is a built, rigged character.** Use authored vector or polygon parts, procedural geometry, or 3D meshes. Use separate articulated parts (head, jaw, neck, spine or body segments, every leg with at least 2–3 joints, tail, antlers, abdomen) with pivots and a hierarchy.
- **It must really move, not just hold a pose.** Each cameo needs:
  - body motion: breathing, weight shifts, or a walk, crawl, stalk or descend cycle with legs that move in a believable gait;
  - one signature action: the Glassback raising its head and flicking its tongue; the Weeping Mother's segmented jaw splitting as she "cries"; the Lantern Widow descending on silk, legs flexing, abdomen pulsing; the Hollow Stag stepping on reverse-jointed legs and turning its skull;
  - secondary motion: tail sway, hanging hide strips, fungus, leg follow-through, glow pulses.
- Stay on-model: silhouette, proportions, signature features and palette must match the sheet. The Critic checks these against the sheets.
- The look stays the style guide's: flat faceted planes, 2–3 tones, no outlines.

The Critic treats any sheet pixels in frame, or a creature that is only a still image warped, as a **Critical** issue (it blocks approval) and scores it 4/10 or lower in Animation quality and Character consistency.

Render budget is raised to about 25 minutes.

## Look (the Afterfall style bible)

Read `afterfall/STYLE_GUIDE.md` (a mirror of the doc "SCP Animated Style Guide (for AFTERFALL)"). The main points:

- **Palette**: charcoal and blue-black backgrounds (#141821, #0a0708, #25303b, #2d2420), bone/parchment for labels and title cards (#d8ccb4 / #e6dcc6), accent red used only for danger and the title slash (#a23729 / #b3261e), amber glow for creature light (#e0a32a). Low-key: mean brightness about 45–70 out of 255.
- **Shapes**: flat angular polygons with no outlines, 2–3 tones per shape (a base plus one hard shadow polygon). Glows are the only soft elements.
- **Texture**: paper grain and sparse dark specks over every frame.
- **Light**: one motivated source per shot, drawn as a translucent cone, or a flat cast shadow.
- **Camera**: a slow push-in (about 1.00 to 1.12 scale over the shot) with a slight drift. No whips. The only shake is the impact.
- **Motion**: limited animation. One eased action per shot, then hold. No line boil.
- **Text**: hand-lettered all-caps title cards; other text lives on objects. No subtitles.
- **Horror**: presence, not gore. Creatures are still and close, with glowing eyes.

## Technical spec

- 1280×720, 30 fps, H.264 `yuv420p`, `+faststart`, CRF about 23, 10 MB or less.
- 55–70 s long.
- **Audio is required**: a trailer score made only from locally generated or synthesised sound (drones, sub hits, risers, an impact boom, silence before the hit, a final sting). No downloaded music. No voice-over needed. Audio must run the full length and end with the picture. Loudness about −14 LUFS.
- File: `afterfall/tournament/submissions/<animator-id>_v<N>.mp4`.
- Work only inside `afterfall/tournament/animators/<animator-id>/`, plus your submission file. Keep the source that rebuilds your render there (`render.sh` or `render.py` as the entry point) and a short `NOTES.md` on your approach and what changed in each version.
- Renders must finish in under about 20 minutes on 4 CPU cores. No GPU.
- Don't git commit or push. The tournament host does that.

## Scoring (the Critic's rubric)

Each category is scored 0–10 and weighted to 100: Character consistency 15 (creatures on-model against the sheets, people consistent), Animation quality 20, Facial expressions 10 (people's fear and love, creature "faces"), Environment and assets 10, Cinematography 15, Lighting and rendering 10, Visual storytelling 10, Transitions and pacing 10 (trailer build, cards, impact timing).

Decisions: 90–100 APPROVED, 80–89 APPROVED WITH MINOR FIXES, 70–79 REVISION REQUIRED, 60–69 poor, under 60 REJECTED. An open Critical issue blocks approval at any score. Each round, the lowest total is eliminated.

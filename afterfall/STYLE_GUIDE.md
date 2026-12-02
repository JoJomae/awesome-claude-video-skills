<!-- Mirror of the doc 'SCP Animated Style Guide (for AFTERFALL)' https://claude.ai/artifact/8YeggomzdJZ1Uer6976sVj, copied 2026-12-02. The doc is the source of truth. -->
# SCP Animated Style Guide (for AFTERFALL)
 · 

## Overview
The reference is a 14 min 21 s narrated deep-dive (1280×720, 30 fps). It plays as a slow illustrated slideshow: about 62 shots, a median shot of 10.5 s, and a slow push-in on almost every shot.
How it was analysed: the frames were decoded at 6 fps for colour, brightness and cut statistics, and at the full 30 fps for a two-minute window (1:00–3:00) to measure held frames and motion. A one-frame-per-second strip and five contact sheets (one frame every 6 s) were checked by eye. Full-resolution frames were cropped to study the linework and texture. Narration was transcribed with Whisper for 1:00–4:00, and loudness was measured over the whole file with EBU R128.
Measure
 | Value
 | 
Length
 | 861 s (14:21)
 | 
Shots
 | ~62 (hard cuts plus dissolves)
 | 
Shot length
 | median 10.5 s, mean 13.9 s, 10th–90th percentile 1.7–29 s
 | 
Frames that change from the previous one (30 fps)
 | 33%
 | 
Mean brightness (0–255)
 | 58, median 48
 | 
Mean saturation
 | 0.37
 | 
Narration pace
 | ~178 words/min, speech in 86% of the time
 | 
Integrated loudness
 | −21.5 LUFS, loudness range 5.4 LU
 | 
In short: pictures that are mostly still, a camera that is always drifting, and narration that never stops. The animation budget goes into a few strong key poses per shot, not into constant motion.

## Editing and pacing
Shots last about one narration sentence-pair: 8–15 s is normal, and under 3 s only for shock beats. In 1:00–3:00 there were 11 shots in 120 s.
- Shot length follows the narration, not the music. A cut lands on a new sentence or a new idea, and a picture stays up while the narrator explains it.
- Clusters of quick cuts mark a beat. For example, 13:20–13:26 has five cuts about 1.4 s apart, and 9:15–9:20 has three. Use a cluster at most once every 2–3 minutes.
- Cut types, in order of use:
- A hard cut to a new composition (the default).
- A dissolve of 0.5–1 s between related ideas. For example, 8:36 shows a laptop screen dissolving into the man's face.
- A dip through a dark vignette or to black for a time jump or a change of scene (2:09–2:21).
- A match cut on shape: the eye at 4:12, the circular hatch at 5:48.
- The same set comes back. The cell (1:02, 6:24, 8:24, 9:12) and the presenter-scientist at his desk (5:24, 10:42, 13:24, 14:00) work as "home" shots between the stories. Re-using them saves drawing time and orients the viewer.
- The chapter rhythm is: presenter or establishing shot, then a story vignette of 4–8 shots, then the monster close-up as the punch, then back to the presenter.
- The video opens on the monster. The first frame (0:00) is the creature's grin, before any title.
- The end card at 14:12 is a static document page held for about 10 s.

## Camera
Almost every shot is a slow push-in of about 8–20% over the whole shot, with a linear or very gentle ease and no stop at the end. Only 6% of frames (at 6 fps) change by more than a small amount. The camera drifts; it never whips.
Move
 | Typical use
 | Example
 | 
Slow push-in (scale up)
 | Default for every shot, strongest on faces and the monster
 | Cell 1:02–1:16, face 2:01–2:08
 | 
Pull-out or crane down
 | Revealing a space, or the first look at a room
 | Cell wide 1:17–1:30
 | 
Lateral slide (2–3 layers of parallax)
 | Over-the-shoulder shots and corridors
 | The woman with a flashlight 1:39–1:48, with her shadow layer sliding
 | 
Pan to reveal a second figure
 | Two-shots where the monster appears
 | 2:53–2:59, from the monster's face across to the victim
 | 
Locked off
 | Documents, the end card, graphic inserts
 | 0:30, 14:12
 | 
Shot sizes, roughly in order of how often they appear:
- Medium close-up and close-up of faces, cut at the chest or the chin. This is the dominant size; the monster gets the tightest crops.
- Medium shots of the presenter and of victims, usually in a three-quarter view.
- High-angle wides looking down on a room: the cell from a corner, and an overhead of a maze at 11:42.
- Low angle for menace (the monster crouched at 2:24).
- Inserts: hands, documents, a photo, a screen.
Framing rules:
- Subjects sit off-centre, with heads in the top third.
- The monster often enters from the frame edge or fills half the frame.
- Two-shots stack characters in depth, one close and one behind (2:54, 10:00).
- A heavy dark vignette is used for point-of-view and dream shots (2:09–2:21).

## Colour and lighting
The film is low-key and cool. Mean brightness is 58 out of 255. Per-minute averages stay between 35 and 89 until the paper-coloured end card (133). 55% of frames lean blue, and only 11% are red-dominant, so red reads as an alarm.
These are the twelve dominant colours, from k-means over sampled frames (share of all pixels):
Role
 | Hex
 | Share
 | 
Ink shadow, blue-black
 | #141821
 | 17.6%
 | 
Pure dark, warm black
 | #0a0708
 | 15.3%
 | 
Wall slate
 | #25303b
 | 13.8%
 | 
Monster or wood shadow, brown
 | #2d2420
 | 12.9%
 | 
Lit slate
 | #394b58
 | 9.2%
 | 
Mid brown
 | #4b3d3a
 | 8.4%
 | 
Concrete grey
 | #5d6164
 | 7.8%
 | 
Skin light
 | #bc9685
 | 3.4%
 | 
Skin mid or tan
 | #95735c
 | 3.3%
 | 
Steel blue highlight
 | #688794
 | 3.2%
 | 
Lab-coat off-white
 | #c1cbc4
 | 3.1%
 | 
Accent red
 | #a23729
 | 2.0%
 | 
Lighting rules seen in the frames:
- Each shape gets two or three flat tones: base, one hard shadow polygon, and sometimes one lit sliver. There are no gradients on characters.
- One motivated source per shot: a ceiling strip, a desk lamp, a CRT screen, a flashlight, a red alarm. The light is drawn as a translucent, lighter polygon cone laid over the scene (the desk lamp at 6:30, the flashlight at 8:12).
- Cast shadows are flat dark shapes on walls, often bigger than the character. They are used for dread (1:40–1:48, where the shadow is larger than the woman).
- Glows are the only soft elements: the CRT screen bloom (0:48), the monster's yellow eyes, the red alarm bloom (7:24), and a yellow outline glow on chosen figures (11:24, 12:36).
- Each sequence is graded to one hue: cell slate blue, flashback olive or sepia, alarm red, night street purple, archive warm orange, Halloween warm amber.
- Saturation is moderate, at 0.37 on average. The strongest saturation is saved for red blood, the red SCP book, and the blue globe.
- Paper texture covers every frame: a fine speckle and fibre texture laid over flat fills (zoom in at 6:30). This is the main thing that makes it look hand-made rather than vector-clean.

## Character design
Characters are built from flat angular polygons with no outlines. Every edge is a colour change, and curves are written as 3–6 straight facets.
- Proportions: tall and lean, about 7.5–8 heads. Torsos are long wedges and necks are thin. Men have very square jaws and long chins; women have narrower, pointed chins.
- Heads: the skull is one shape and the face plane is a second shape, set at a slight angle. Hair is 3–5 large jagged slabs in two tones, never strands.
- Eyes: almond shapes, white with a small coloured iris. Thick dark brows do most of the acting, and the upper lid is often a hard dark wedge. In fear the whites show all round.
- Noses: one long wedge with a single shadow side.
- Mouths: closed mouths are a thin dark line; open mouths are a dark polygon. Teeth show only in screams or grins.
- Hands: a palm slab plus 4 tapered quads for the fingers, with long knuckle-less fingers. They are posed big and expressive, often in the foreground (4:30, 6:30).
- Clothing: lab coats in off-white with one shadow facet, dark suits, and orange D-class jumpsuits. Folds are 1–3 hard shadow triangles. A small detail like a name badge or the "SCP" logo on a breast pocket is the only texture.
- Shading: a base tone plus one shadow polygon on the side away from the light. The shadow edge is straight and follows the form like a cut paper edge.
- Expressions are pushed: terror with a wide-open mouth and raised brows (4:30), suspicion with brows down and the head turned three-quarter (5:24), and a grin that reaches the ears.
- Glasses, moustaches and badges are reused to tell recurring characters apart. The presenter-scientist is always moustache, slick hair, lab coat and "SCP" pocket.

## Environments and props
Sets are simple geometric boxes drawn in perspective, dark, and dressed with only 2–4 readable props. Detail is spent on the character, not the room.
- Construction: walls, floor and ceiling are large flat planes with one tone step between them. There are panel seams, a few rectangles for doors and vents, and strong 1- or 2-point perspective (the corridor at 2:42, the cell corner at 1:02).
- Depth: 2–4 layers. The foreground is often a dark blurred shape (a doorframe, a shoulder, a hand), then the subject, then a dim background. Distant layers lose contrast and gain the scene's tint.
- Recurring sets:
- The containment cell: grey tiles and a black sludge puddle.
- Corridors: a vanishing point and dim strip lights.
- The presenter's office or lab: monitors, and the SCP logo on the wall.
- Plus a trench (6:42), a city street at night (10:12), the archive (11:30), a hospital bed (11:54), and a Halloween street (13:36).
- Props as storytelling: the red "SCP" book, case files, a Polaroid, a CRT monitor, a laptop, a desk lamp, a bell and a "SUBSCRIBED" button. Every prop is a flat shape with at most one shadow and one line of text.
- Texture: the same paper grain as the characters, plus occasional scratchy dark speckles on walls to suggest grime.
- Lights in the set (strip lights, lamp heads, screens) are the brightest flat shapes in frame and drive the shadow direction.

## Creature and horror language
Horror comes from presence and the grin, not gore. The monster is shown calmly and often, usually still, smiling, and close.
- Design: a gaunt humanoid with the same polygon build as the people, but in a different material colour (brown-red, against the people's pink or tan). Sunken eye sockets with tiny glowing yellow pupils (a hexagon with a dark ring), and a wide grin of many separate tooth slabs. Black ragged sludge drips at the hands and pools under it.
- Reveal ladder: each sighting gets closer.
- A silhouette or shadow (1:40).
- A shape in a dark vignette with only the eyes lit (2:15).
- A medium shot sitting still (1:17).
- A big close-up filling half the frame (1:48, 2:36).
- Right beside a victim's head (2:54, 10:00).
- Stillness is scarier than motion. The monster mostly holds a pose while the camera pushes in. When it does move, the move is one slow action, like rising or leaning in.
- Signature shapes: a jagged black portal or hole (3:36, 4:48, 10:36) with no interior detail, and black hands reaching from the frame edges (2:42).
- Gore is restrained. It is limited to a red splash shape on a shirt or face (11:12) and a dark pool under a body (10:12). There are no open wounds or anatomy.
- Victims carry the fear. Most scare shots are the victim's face (a scream, or wide eyes) with the monster behind them or reflected (1:36).
- Graphic devices: a red tint or red silhouette fill to mark the monster in a crowd (3:12), a yellow outline glow to single out a figure (11:24, 12:36), and the monster reflected in an eye (4:12).

## Animation and motion
This is limited animation: two-thirds of frames are near-identical to the frame before. Life comes from the camera drift plus one or two small character actions per shot.
- Measured (1:00–3:00, 30 fps):
- 67% of frames differ from the previous frame by less than 0.6 of a level, which is a hold.
- Only 4% differ by more than 2 levels.
- When something moves, the next frame also moves 77% of the time. That points to smooth tweening (the camera drift and puppet rotations), not drawn-on-twos boil.
- Puppet (cut-out) rigs. Body parts are separate polygons rotated at joints: an arm raises, a head turns 10–20°, a hand clutches (1:50–2:00, the monster scratches its chest). There is no frame-by-frame redraw and no line boil.
- One action per shot, eased in and out over 1–2 s, then held. Typical actions are a head turn, a blink, a hand gesture, a lean, a slow rise, or a walk across the frame (5:00–5:12).
- Talking: the presenter's mouth swaps between 2–3 shapes at a low rate, with a hand gesture on stressed words.
- Secondary motion is cheap and environmental: a flicker on a strip light, a blinking monitor icon (1:55), dust, drifting fog, a flashlight cone sweeping.
- Effects are particle bursts of black shards (7:30), a sludge spread done by scaling a shape, a glitch or shake on shock beats, and a soft bloom pulse on lights.
- No motion blur or squash-and-stretch. Edges stay crisp, and the style keeps its cut-paper feel.

## Text, graphics and transitions
On-screen text is rare and diegetic. It lives on objects (books, files, screens, signs, a chalkboard), not as subtitles.
- Typeface: a hand-drawn, slightly uneven all-caps font with mixed letter sizes. It is used on the book (0:36), the chalkboard (8:54), the quote card (13:12) and the end card.
- Quote cards: white hand-lettered text on a dark textured background, held for one sentence (13:12).
- Concept diagrams are drawn like chalk: words joined by hand-drawn arrows (8:54, "framework → modus operandi / signature").
- Abstract inserts explain ideas with symbols on a flat colour field: a broken bone on pink (6:12), the globe with the monster on top (12:48), a shattered-glass pattern (4:06).
- Subscribe call-to-action: a bell and a "SUBSCRIBED" pill on a grey background at about 6:18, mid-video and not at the start. A second one is blended into a shop sign at 9:42.
- The end card is a dossier page with the logo, the clearance level, the object class and the credits, on paper-yellow (14:12).
- Transitions: hard cuts, short dissolves, dips through a vignette, and the occasional graphic match (an eye or a circle). There are no wipes, spins or zooms between shots.
- No subtitles are burned in, and there is no persistent logo or watermark.

## Sound and narration
A single narrator talks almost without a break. Speech fills 86% of the time at about 178 words a minute. Across 3 minutes there were only 5 pauses longer than 0.6 s, and none longer than 1.5 s.
- Voice: one male narrator, conversational but dramatic, in the second person ("you can smell him before you see him"). He uses rhetorical questions that turn the topic back on the viewer and vivid sensory description.
- Script structure: a cold-open hook, a thesis line that restates the title as a promise, numbered sections ("First, at its most basic level…"), then a story vignette for each point.
- Loudness: −21.5 LUFS integrated, with a loudness range of 5.4 LU (the whole mix sits in a narrow band). YouTube turns quieter uploads up only partly, so for AFTERFALL we keep our −14 LUFS target and a similar narrow range.
- Under the voice: a quiet ambient or drone bed, plus sparse effects on the visual beats (stings on reveals, a room tone in the cell). These were not measured separately (there were no stems), so this is an open question to check by ear.
- Pace: at 178 wpm, a 12-minute AFTERFALL episode needs about 2,100 words of script.

## AFTERFALL rules
The biggest change for our engine: draw fewer, better-composed still frames and let a slow camera plus one puppet action carry each shot. Our trailer cut every 2–3 s and moved everything; the reference cuts every 10 s and moves almost nothing.
Rule
 | Reference
 | AFTERFALL engine setting
 | 
Shot length
 | median 10.5 s
 | 6–12 s per shot for long-form; quick-cut clusters of 1–1.5 s once per chapter
 | 
Camera
 | slow push-in on every shot
 | Cam zoom of 1.00→1.12 linear over the shot, plus a 0.5–1% drift; parallax across 3 layers
 | 
Motion
 | 67% held frames
 | 1–2 eased puppet actions per shot, then hold; no line boil (turn off boil)
 | 
Outlines
 | none
 | fills only; edges are colour changes
 | 
Shading
 | base plus one hard shadow polygon
 | keep facet 2-tone; the lit sliver only on the key subject
 | 
Light
 | one source, drawn as a translucent cone
 | one shafts cone per shot, plus a flat cast_shadow on the wall
 | 
Palette
 | blue-black, slate and brown; red under 2%
 | grade each sequence to one hue; keep red for danger only
 | 
Texture
 | paper grain on everything
 | keep the paper overlay; add sparse dark specks
 | 
Monster
 | still, grinning, glowing eyes
 | hold poses; reveal ladder silhouette → eyes → medium → close-up → beside victim
 | 
Text
 | diegetic, hand-lettered
 | text on objects only; a hand-drawn caps font
 | 
Voice
 | ~178 wpm, near continuous
 | ~2,100 words per 12 min; −14 LUFS
 | 
Checklist for every shot:
- Does it last long enough for its narration line, with no cut in mid-sentence?
- Is there a slow push or drift, and no static frame (except documents)?
- Is there exactly one motivated light source, with a visible cone or a cast shadow?
- Are there no outlines, and only 2–3 tones per shape?
- Is there at most one character action, eased and then held?
- Is the subject off-centre, with the head in the top third and a foreground layer for depth?
- Is the sequence graded to one hue, with red only for danger?
- Is the paper grain on?
- For monster shots: is it one step closer on the reveal ladder than last time?
Avoid:
- Fast camera shakes on calm lines.
- Several characters animating at once.
- Gradients on characters.
- Gore beyond a flat red splash.
- Burned-in subtitles.
- A subscribe prompt in the first minute.

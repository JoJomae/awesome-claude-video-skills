# The Last Frame: animator tournament

Five animators, ten rounds, one survivor. The other four are deleted: their agent entry, persona, lessons and code are removed from the command centre and the project. **Every animator is told this in its brief.**

## Contestants
| Agent | Style | Main tools |
|---|---|---|
| Static | VHS analog horror and found footage: camcorder framing, tracking errors, timestamps, handheld | Python, Pillow, numpy, ffmpeg filters |
| Inkwell | Black-and-white ink and charcoal, hatching, limited animation, motion-comic panels | skia-python or Pillow drawn frames, ffmpeg |
| Marionette | Paper cut-out and shadow puppet, stop-motion stepping (12 fps on twos), visible paper texture | Python cut-out rigs (2D bones), ffmpeg |
| Polygon | Retro low-poly 3D in the style of late-90s console horror: vertex wobble, low-res textures, fog | Blender (bpy), Eevee, ffmpeg |
| Gloam | Painterly 2.5D parallax: layered paintings, volumetric fog, moving light, slow camera | Remotion or HyperFrames, layered PNGs, ffmpeg |

## Rounds
Each round, every surviving animator gets the same brief and delivers an MP4 and shot notes. Warden scores each entry out of 100 using `critic-rules.md`.

| Round | Brief | What it tests |
|---|---|---|
| 1 | The empty hallway: slow push-in, a door at the end opens by itself | Atmosphere, light, camera motivation |
| 2 | Walk and look back: a character walks down a corridor and glances over their shoulder | Walk cycle, planted feet, on-model turn |
| 3 | Something at the window: a face appears for 6 frames on the audio sting | Scare timing, build-up, reveal |
| 4 | The phone: pick up a phone, read a text, drop it | Props in hand, contact, gravity |
| 5 | The chase: run through woods and trip over a root | Physics, collisions, no phasing through trees |
| 6 | The creature: something moves wrongly, on purpose | Intended distortion versus errors |
| 7 | Two in the dark: dialogue lit only by a flashlight | Lip-sync, 180-degree rule, light logic |
| 8 | A full 30-second short from a Quill script | Story beats and pacing |
| 9 | A 60 to 90-second scene with 4+ shots | Continuity across shots |
| 10 | Final: a 60-second episode opening with a hook and a twist | Everything |

## Eliminations
Scores add up across rounds. Tournament points per round = Warden's score minus 10 for each Critical breach.
- After round 3: lowest total is deleted (5 → 4)
- After round 5: lowest total is deleted (4 → 3)
- After round 7: lowest total is deleted (3 → 2)
- Rounds 8 to 10: final duel. After round 10 the higher total wins and the loser is deleted (2 → 1)

Tie-break: fewer Critical breaches, then the higher score in the latest round.

The owner confirms each deletion on the command centre's Tournament tab. The survivor becomes the channel's only Animator and inherits the lessons of all five.

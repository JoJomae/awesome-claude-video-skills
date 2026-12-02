# scavenger: AFTERFALL trailer

## Approach (v2)

From v2 every creature is a rigged character built from scratch in Python. No sheet pixels appear anywhere in the render: the sheets were only used by eye for proportions, colours and features. Each creature is a bone hierarchy:
- forward-kinematics chains for the spine, neck and tail;
- analytic two-bone IK legs driven by procedural gait cycles;
- hinged jaw segments.

The bones are skinned with flat polygons in 2–3 tones, each with a hard shadow polygon projected onto a straight terminator line, and no outlines. Pymunk chain physics drives the secondary motion: hanging hide strips and fur. The rest of the film (people, sets, meteor, cards, title) is drawn the same way. Frames go through paper grain, a vignette and a lift, then pipe into ffmpeg. The score is synthesised in numpy.

## Open-source tools, and what each one does

| Tool | Repo | Job in v2 |
|---|---|---|
| pymunk | https://github.com/viblo/pymunk | Secondary motion. `rig.ChainSim` builds pin-jointed chains whose anchors are driven kinematically by the creature rigs, then pre-simulates the whole shot with gravity, damping and wind, cached per frame. This drives the Weeping Mother's matted fur strips (11 chains) and the Hollow Stag's torn hide strips, on the body and on the neck in the close-up. |
| opensimplex | https://github.com/lmas/opensimplex | Paper grain, camera drift, impact shake, the flicker of the meteor trail. |
| OpenCV | https://github.com/opencv/opencv-python | Glow and bloom passes, compositing, and the heat-shimmer remap around the meteor. |
| Pillow | https://github.com/python-pillow/Pillow | 2x supersampled polygon rasterising. |
| Fonts from google/fonts | https://github.com/google/fonts | Permanent Marker (cards), Special Elite (text on objects), Rubik Dirt (wordmark). OFL/Apache licensed, copied into `fonts/`. |
| ffmpeg | system | x264 encode, two-pass `loudnorm` to -14 LUFS, AAC mux. |

The rig itself (`rig.py`: FK chains, 2-bone IK, gait cycles, faceted shading, strip skinning) is my own code. I didn't find a pip-installable 2D skeletal-animation library that was worth the integration cost for a 25-minute render budget.

v1 used rembg, OpenCV `dnn_superres` with EDSR and scikit-image mesh warps on the sheet art. The round-2 rule bans all of that, so it is gone, and `prep_assets.py` is deleted.

## Creatures and rigs (`creatures.py`)

| Creature | Rig | Motion in the cameo |
|---|---|---|
| **Glassback** | Neck (3 bones), head with a hinged lower jaw, 9-bone tail with a travelling sway and a curled spiked tip, 4 IK legs (elbows back, knees forward) on a diagonal-pair stalk gait. Irregular rows of translucent faceted crystal plates in near and far rows, clustered 1–3 per row slot. | Walks in, settles to a stop, dips 2° in anticipation, raises its head and neck 15°, opens its jaw and flicks its forked tongue. The tail sways and it breathes throughout. |
| **Weeping Mother** | Hunched torso with a big hump and breathing, IK forelimbs (long, with long claws) and hind legs, a 5-part head: skull, upper muzzle, two near mandible segments, far mandible, flaring cheek plates. Shelf fungus on the hump and chest. Pymunk fur strips. | Steps forward on one forelimb with a weight shift, then her head lifts and the segmented jaw splits about 35° with an ease-out, then holds. Fungus bobs and the fur swings. She emerges from darkness. |
| **Lantern Widow** | Cephalothorax with 8 amber eyes and chelicerae, 8 legs (2-bone IK plus a metatarsus, knobby joints and thorns), a translucent abdomen with glowing organisms and a cage of veins, hung on a silk line. | Drops on silk with legs tucked, the silk-spring bounces and settles, the legs splay out to grab, the abdomen pulses from 60% to 100% glow (the scene's only light), and the legs flex constantly. |
| **Hollow Stag** | Bare skull with a turn control (the snout foreshortens and the far eye appears), recursive twisted antlers 3 levels deep, a hollow ribcage with an amber core, back hide, fibrous tendrils, and 3-segment legs. The hind legs have the high, backward reverse-jointed hock. The walk is a 4-beat gait. Pymunk hide strips. | Full body walking past a terrified survivor, then a cut to a close-up where the skull fills half the frame, turns 20° toward the camera and the eyes flare. |

The reveal ladder, with each step closer than the last:
1. Glassback: a backlit silhouette, wide, on a rubble highway.
2. Weeping Mother: eyes in the dark, emerging into a medium shot at the forest tree line.
3. Lantern Widow: close, dropping from a warehouse ceiling.
4. Hollow Stag: beside a survivor in an overgrown street, then the skull close-up.

## Re-render: one command, no manual steps

```
./render.sh 3        # -> submissions/scavenger_v3.mp4
```

The command runs the whole pipeline:
1. sets up the venv (opencv-python-headless, opensimplex, pymunk) if it is missing;
2. synthesises the score and loudness-normalises it to -14 LUFS (two-pass);
3. renders the frames on 2 workers and encodes them, re-encoding at a higher CRF automatically if the file is over 9.8 MB;
4. muxes video and audio;
5. writes the rig-vs-sheet comparison sheets (`compare_sheets.py`, saved to `/tmp/afterfall-scavenger/compare/*.png` for review only, never in the film);
6. runs `critic/critique.py` as a self-check, writing to `/tmp/afterfall-scavenger/selfcheck_v3`.

It **exits non-zero if `inspector_pass` is false**.

`render.py --version N` does the same without the venv step. `render.py --stills 52 55 58` writes preview PNGs.

## Changelog

### v3 (round 3)
- **Glassback:** about 1.5x deeper, armoured body with an arched back and a shorter neck. The skin is rows of faceted scale plates in 2–3 tones and a tan belly band. The head is bigger and deeper, the legs are thicker and longer with bigger claws, and the tail is thicker with an upward-curled tip. The crystals are now irregular fractured plates: 3 facets each (lit, mid, dark), a fracture line and warm inner refraction, graded biggest over the mid-back and smaller toward the neck and tail, in uneven clusters.
- **Hollow Stag:** a deep chest and barrel with a 7-rib hollow ribcage around an amber core. The hide is in layers, with 18 pymunk hide strips: 9 on the back of random lengths and widths, 6 under the barrel drawn behind the ribs, and 3 on the neck. The upper legs are thicker, the neck is longer and more upright, and the skull is resized to the sheet. The antlers are new: twisted beams sweeping back over the body with 4 tines each, the upper two forked.
- **Lantern Widow:** thicker, tapered, thorned leg segments with high knees and a much longer reach down, closer to the sheet's huntsman spread.
- **Rooftop couple:** pushed expressions. He has brows up and in, the whites of his eyes showing and his mouth open as he looks up. She looks up at him with a pinched brow, then one slow blink that she holds closed.
- **Pacing:** every cameo is now at least 2.5 s (Glassback 3.2, Mother 3.3, Widow 3.4, Stag full body 2.6, Stag skull 2.5). The crater and mutation inserts are trimmed to fit, and the total is 69.7 s.
- **Scripted pipeline:** `render.sh <version>` runs everything, including the comparison sheets and the inspector gate. Score cues are now taken from the render timeline.


### v2 (round 2)
- **New rule:** I removed all sheet art, so there are no cut-outs, upscales or mesh warps. The four creatures are rebuilt as rigged, articulated polygon characters with gaits, signature actions, and pymunk secondary motion (above).
- **Reveal ladder:** each cameo now has its own habitat and a closer framing than the last. The Hollow Stag appears full body, with the reverse-jointed legs stepping, before the skull close-up.
- **Bigger actions:** the Glassback head raise is 15° with a 2° anticipation dip plus a tongue flick, the Weeping Mother's jaw splits about 35° with an ease-out, the Widow's abdomen pulses from 60% to 100%, and the Stag's head turns 20° with an eye flare.
- **Looter (00:24.5–00:27):** a big orange-lit foreground puppet drives an elbow through the glass with a shard burst, reaches in for a TV and runs out of frame carrying it.
- **Tins (00:27):** a hand sweeps three tins off the shelf into a sack.
- **Meteor:** it is now a faceted rock with a lit side and a molten leading rim, plus a long layered trail, ionised streaks and heat shimmer. In space it is large in the foreground with Earth mid-frame. Over the watchers it enters top-right at about 30° and grows from 1.00 to 1.25. One watcher pulls her child closer.
- **Mutation inserts:** these are now procedural instead of sheet crops: crystal pushing through scales, fungus growing on fur, a pulsing abdomen, an antler splitting.
- **Exposure:** lifted (gamma 0.8 and gain 1.1), about +15%.
- **Captions:** the creature-name captions are removed (they were text not on an object).
- **Timing:** the film is now 69.5 s, and the score is re-timed to the new cameo cuts.

### v1 (round 1)
Sheet-art cut-outs (rembg plus EDSR upscale) animated with scikit-image mesh warps. Scored 59.5 (rejected).

## Known weaknesses (v2)
- The creatures are 2D side and front puppets. There are no 3D turns except the Stag skull's faked turn.
- The Glassback's crystals are simpler than the sheet's fractured, glassy plates.
- The people are still simple cut-out puppets, and the run cycle is basic.
- The impact shockwave is graphic rather than physical.

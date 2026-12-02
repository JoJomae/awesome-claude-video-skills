# MARROW: Python cut-out rigs

## Approach (v1)
- **Creatures are cut from the reference sheets.** `lib/cutout.py` crops one view per creature and upscales it 2x. It keys the dark slate sheets with a "warmth" map ((R-B)+(R-G); the sheet background is blue, the creatures are warm or neutral) and GrabCut. The Lantern Widow's paper sheet is keyed on brightness and saturation, with the paper seen through the abdomen re-tinted. Cutouts are cached in `/tmp/afterfall-marrow/cache`.
  - Glassback: side profile. Weeping Mother: 3/4 front. Lantern Widow: front. Hollow Stag: 3/4 front.
- **Puppet rigs** (`lib/creatures.py`, class `Rig`). Each part is a polygon with a pivot. Vacated base pixels are either kept as a collar around the pivot or filled with a dark tone (throat/mouth), so no ghost copies show when a part moves.
  - Glassback: head raise.
  - Mother: head lift, jaw drop and a split front jaw segment.
  - Stag: skull and antler turn with a yaw squash.
  - Widow: separate abdomen layer behind the legs, scale pulse plus emissive glow.
- **People and sets** are flat faceted polygons (`lib/people.py`, `lib/env.py`): a face rig with pushed brows, eyes and mouth, a bone puppet body, and hands. Faces use base + one hard shadow polygon, no outlines.
- **Engine** (`lib/engine.py`): a camera with slow push-in, drift and impact-only shake. It draws anti-aliased flat polygons (cv2), sprites with warpAffine, additive glows (the only soft things), translucent light cones, stepped sky bands, a one-hue grade per sequence, a vignette and static paper grain with sparse specks (no boil). Hand-lettered cards use Permanent Marker with per-letter jitter and a rough ink edge. The title uses Bebas Neue. Fonts are OFL/Apache, taken from npm @fontsource and stored in `assets/fonts`.
- **Score** (`lib/audio.py`): synthesised with numpy/scipy. It has drones, sub hits on the cards, an accelerating pulse and a riser through the montage, glass and an alarm, near-silence before the hit, the impact boom, hard digital silence on the black, creature stings (growl, wail, throb, bellow) and a title sting. Loudness uses two-pass loudnorm to -14 LUFS.

## Re-render
```
PYTHONPATH=/tmp/afterfall-marrow/pylib python3 render.py          # full (~6 min on 2 workers)
PYTHONPATH=/tmp/afterfall-marrow/pylib python3 render.py stills   # one still per shot + contact sheet
PYTHONPATH=/tmp/afterfall-marrow/pylib python3 render.py shot mother widow && ... render.py mux   # iterate on shots
```
Needs: `pip install --target /tmp/afterfall-marrow/pylib opencv-python-headless scipy`. Set `MARROW_V=2` for the next version's file name.
Shot list and timings: `SHOTS` at the bottom of `lib/shots.py`.

## Known weaknesses (v1)
- The creature art is upscaled about 2.5-4.5x from the sheets, so it is softer than the vector work. The Mother's jaw split is small at medium size.
- The full-body people are simple bone puppets. The run cycles are basic, and the looter's crowbar arm and the scavenger's crouch are stiff.
- The macro mutation hints (crystal, fungus, abdomen, antler) are simple procedural polygons in 0.75 s dissolves.
- The creature name tags are lower-third text, not text on objects.

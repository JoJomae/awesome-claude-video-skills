# VELLUM: SVG motion graphics

## Approach
- The trailer is an SVG scene graph in `scene/` (index.html, lib.js, shots.js). `renderScene(t)` is a pure
  function of time: it picks the shot, builds that frame's SVG and sets the overlay state. No CSS animations,
  no requestAnimationFrame, no clocks. `render.js` (Playwright + headless Chromium) sets t for every frame and
  screenshots it; ffmpeg encodes.
- Creatures (v2 under the round-2 rule): `scene/rigs.js` builds each one as a hand-authored rigged polygon
  character. No sheet pixels and no tracing; the sheets were used only to judge proportions, palette and features.
  Parts are flat faceted polygons (base, hard-shadow facet, lit sliver) arranged in a transform hierarchy with
  pivots. Joint chains are nested `<g translate rotate>`. Legs use two-bone IK onto feet driven by a gait function
  (stance/swing with lift), so planted feet stay planted while the body travels.
  - Glassback: torso, 2-joint neck, head with hinged jaw and forked tongue, 7-segment spiked tail with wave sway,
    4 IK legs in a diagonal-pair crawl, crystal plates along the back.
  - Weeping Mother: hunched torso with hump, swaying hide strips and fur crest, quivering shelf fungus, 3-segment
    long forelimbs with claws, a 3-part segmented lower jaw that splays apart, mouth cavity.
  - Lantern Widow: angular cephalothorax with an eye cluster, eight 3-segment thorned legs (flex plus lagging
    follow-through), translucent faceted abdomen with drifting glowing organisms and dark veins.
  - Hollow Stag: legs with a reverse hock via IK (lateral-sequence walk), torso with a hollow ribcage and embers,
    layered swaying hide strips, fibrous back tendrils, procedural branching antlers. The skull is authored in two
    key poses (side and 3/4) and in-betweened for the head turn.
- Mutation macros are authored growth, one action each: crystal plates pushing out between lizard scales, shelf
  fungus spreading over matted fur, the abdomen's organisms lighting up, an antler beam splitting with amber in the crack.
- People, sets, the meteor, Earth and props are hand-built faceted polygons (lib.js/shots.js): puppet
  run cycles, two 3/4 heads and one frontal terror face, hands built from a palm slab and finger quads.
- Lettering: a custom stroke-built condensed caps alphabet (lib.js `GL`), with seeded per-letter jitter for
  rotation, size and baseline, so it reads as hand-lettered. No font files are used.
- Texture: a static paper-grain PNG (overlay blend) and dark specks (`grain.py`). The grain re-registers twice
  a second, so it doesn't boil. Glows, light bloom and the vignette are the only soft elements (SVG blur filters).
- Audio: `audio.py` synthesises everything in numpy: drones, sub hits, accelerating taiko pulses, a
  glass smash, risers, EAS-style alert tones, the impact boom, a hard cut to silence, creature growl, wail,
  clicks and bellow, and the final sting. It is normalised to -14 LUFS with a simple envelope limiter.

## Re-render
    ./render.sh 2        # -> ../../submissions/vellum_v2.mp4  (defaults: CRF 26, midtone curve; override with CRF=/CURVE=)
Intermediates go to /tmp/afterfall-vellum (grain, frames, wav). The full render takes about 5 min
(2 Chromium workers, about 2 min of frames plus encode).
Review stills: `node render.js /tmp/afterfall-vellum/build stills <outdir> 12.5 51 ...`

## Versions
- v1: first cut. 67.0 s, 1280x720, 30 fps, -14 LUFS. Critic: 70.5, REVISION REQUIRED.
- v2 (from the round-1 critique):
  - Cameo block restaged as a reveal ladder with habitats (scene/shots.js, section 11):
    - Glassback: near-black silhouette on a rubble highway, only the eyes lit, with a faint rim on its crystals.
    - Weeping Mother: medium shot at a forest tree line, with a foreground trunk for depth.
    - Lantern Widow: close, hanging from a warehouse I-beam on a web line.
    - Hollow Stag: full body (reverse-jointed legs) in an overgrown street for 0.85 s, then a cut to a close
      two-shot right beside a frozen survivor's head.
  - Lantern Widow re-traced from the sheet's HANGING / WAITING key pose (`widow_hang`). The light-sheet mask uses
    ink darkness and chroma with no hole filling, and the facets are clipped to the traced silhouette so the thin
    legs stay crisp. 3 degree sway about the web line, plus the abdomen pulse.
  - Facets merged into large planes. SLIC superpixels go through a region-adjacency merge on Lab colour, about
    100-340 planes per creature where v1 had 1000-2000. A second tone layer adds hard shadow and lit-sliver
    polygons only where pixels depart strongly from their plane, which keeps eyes, teeth, claws and crystal edges
    sharp.
  - Actions made readable:
    - Glassback head and neck: 2 degree anticipation dip, then 15 degrees up over 1.2 s, then hold.
    - Weeping Mother jaw: two segments open 35 and 20 degrees, with the mouth cavity behind them.
    - Hollow Stag: 20 degree turn toward camera (rotation plus foreshortening) as its eyes brighten.
    - Rotated parts are drawn with in-between copies so no seam opens at the joint.
  - Title builds faster: the slash lands in 0.3 s and the word is up by 0.45 s, so the empty slash-only build is gone.
  - Audio: an envelope limiter, then a 4x-oversampled true-peak guard at -2.2 dBTP; after AAC encoding it
    measures -2.6 dBTP. The final sting moves to 62.05 s, and the cut into the Stag close-up gets a sub hit.
  - Midtones lifted with an ffmpeg curves pass (mean brightness 48.8). Encoded at CRF 26 to stay under 10 MB.

- v2 (re-made under the round-2 rule "animate the monsters"; the pre-rule v2 is archived as vellum_v2-prerule):
  - trace.py removed; all four creatures are now rigged characters (scene/rigs.js) with body motion, a signature
    action and secondary motion:
    - Glassback: crawl cycle, stop, 2 degree dip, 15 degree head raise, tongue flick. Tail sway and breathing.
    - Weeping Mother: lumbering forelimb step and weight shift, then the jaw splits in three segments over 1.2 s,
      face to camera with the head in the upper-left third. Fur strips sway and fungus quivers.
    - Lantern Widow: descends on silk with legs flexing, then spreads and settles with a bounce. Abdomen pulse and
      3 degree sway.
    - Hollow Stag: full-body walk on reverse-jointed legs, then the close two-shot where the skull turns 20 degrees
      to camera. Hide and tendril sway.
  - The mutation macros are authored growth animations instead of traced panels.
  - Kept from the pre-rule v2: the ladder, the habitats, exposure (curves pass), audio limiter, title timing.

## Known weaknesses (v2)
- The rigs are simpler than the sheet paintings. The Mother's torso reads as a blocky mass and her arms as stiff
  rods. The Glassback's crystals are cleaner and more regular than the sheet's fractured plates.
- The Stag's skull turn is a 2-pose in-between, not a full 3D turn. The Stag's full-body walk is only 0.85 s
  (about one step per leg).
- Silhouette lighting is done by darkening the palette, not with a real rim-light pass.
- The people are still simple and stylised. The couple's hands are crude.

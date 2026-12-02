# VELLUM: SVG motion graphics

## Approach
- The trailer is an SVG scene graph in `scene/` (index.html, lib.js, shots.js). `renderScene(t)` is a pure
  function of time: it picks the shot, builds that frame's SVG and sets the overlay state. No CSS animations,
  no requestAnimationFrame, no clocks. `render.js` (Playwright + headless Chromium) sets t for every frame and
  screenshots it; ffmpeg encodes.
- Creatures: `trace.py` vector-traces the reference sheets. It crops each turnaround pose, masks the creature
  against the panel background, upsamples 3x, then cuts it into SLIC superpixels. Each superpixel becomes one
  straight-edged polygon with a flat median colour, so you get faceted, outline-free vector shapes that keep the
  sheet's silhouette and markings. Small amber/yellow areas (eyes, organisms) are kept as their own glow facets.
  Puppet parts are picked by polygon centroid (Glassback head, Weeping Mother's two jaw segments, Hollow Stag
  head and antlers) and rotated about pivots for each creature's single slow action.
  Sources: Glassback side profile, Weeping Mother 3/4 front, Lantern Widow front, Hollow Stag 3/4 front. The
  mutation macros use the sheets' detail panels (crystal plates, chest fungus, abdomen interior, skull and antler).
  No sheet labels or UI are traced.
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
Intermediates go to /tmp/afterfall-vellum (traced creatures, grain, frames, wav). Delete
/tmp/afterfall-vellum/build/creatures.json to force a re-trace (about 1.5 min). The full render takes about 5 min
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

## Known weaknesses (v2)
- The hanging Widow comes from a small sheet thumbnail (about 190x140 px), so its legs are ragged and chunky in close-up.
- The Weeping Mother's jaw split is clear in motion but still busy in a still frame: the traced mouth interior
  blends with the cavity.
- The Stag's "turn" is a 2D rotation with foreshortening, not a true redraw from a new angle.
- The people are still simple and stylised. The couple's hands are crude.
- The mutation macros (0:46-0:50) are still fairly abstract.

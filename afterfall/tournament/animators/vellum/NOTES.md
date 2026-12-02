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
    ./render.sh 1        # -> ../../submissions/vellum_v1.mp4  (CRF=24 ./render.sh N to override quality)
Intermediates go to /tmp/afterfall-vellum (traced creatures, grain, frames, wav). Delete
/tmp/afterfall-vellum/build/creatures.json to force a re-trace (about 1.5 min). The full render takes about 5 min
(2 Chromium workers, about 2 min of frames plus encode).
Review stills: `node render.js /tmp/afterfall-vellum/build stills <outdir> 12.5 51 ...`

## Versions
- v1: first cut. 67.0 s, 1280x720, 30 fps, -14 LUFS.

## Known weaknesses (v1)
- The traced creatures look like a mosaic of small facets (superpixels), not the sheets' large clean planes.
  Fine detail (claws, teeth, thin spider legs) gets soft when upscaled.
- Creature actions are rigid rotations of traced regions. The Weeping Mother's jaw split and the Stag's head turn
  are small, and the seam around the moved part can show.
- The people are simple. The couple's hands and arms are crude, and the faces are stylised. Runners are
  silhouettes only.
- The macro hints are fairly abstract at full-screen zoom. The antler "split" is an amber crack line drawn on.
- Mean brightness is about 41/255 (cards and black frames pull it down), a little under the 45-70 target.

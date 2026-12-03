# Channel animation style (from THE WINTER GATE test, v1, rig updated in v2)

Cut-paper SVG motion graphics in the SCP-Animated idiom: mostly-still, well-composed frames, a camera that always drifts, one puppet action per shot, and a narrator who never stops. Source of truth for the code: `/home/user/afterfall-src/winter-gate/test3min/vellum/`.

## Palette (hex)
| Role | Hex | Use |
|---|---|---|
| Ink shadow / night base | `#141821`, deep `#0d1118`, sky `#0e131c` | night skies, dark interiors |
| Slate | `#25303b`, lit slate `#394b58`, steel `#688794` | night grade |
| Night snow | ground `#2a3542` / `#222b37`, road `#3c4959`, tree snow `#3a4858` | exteriors |
| Pines | shadow side `#0d1317`, lit side `#17202a` | every forest |
| "Bluer, brighter" snow | toward `#3e5068` / `#5a7090` | headlight spill on the mountain |
| Sodium (gatehouse) | `#e0a32a`, walls `#563c27` / `#3f2b1c`, floor `#2f241b` | interior lit; use sparingly |
| Headlights | white `#f3efdc` -> yellow `#ecd27e` -> orange `#d27a2c` -> off | the key light; the dying fade |
| Accent red | `#a23729` (glow `#d0452f`) | ONLY the counter digits and the title slash |
| Bone lettering / charcoal | `#d8ccb4`, `#e6dcc6` on `#16181c` | title and cards |
| Morning | sky `#636e79`, snow `#8c97a0` / `#74808b`, shadow `#5d6975` | pale, desaturated, still low-key |
| Wesley | jacket `#6e4c30` / `#4e3522` / lit `#8d6643`, skin `#bc9685` / `#95735c`, hair `#1d1612`, jeans `#2b3242` | character |
| Props | brass `#b48a3c` / `#7a5a26` / `#dcbc6a`, logbook green `#2f4a39` / `#213428` | counter, log |

Grade each sequence to one hue: night = slate blue, gatehouse = sodium, morning = blue-white. Target mean brightness 45-70/255 for the piece (v1 measured about 60).

## Character construction (Wesley rig, `scene/wesley.js`)
- Flat polygons, no outlines; every edge is a colour change. Base + one hard shadow facet (away from the light) + one lit sliver on the key subject.
- Units: head = 100 (crown to chin). Torso 300 (hip to neck), upper arm 140, forearm 115, hand 1.65 x the `hand()` unit (~75 heel to fingertip, ~0.75 head), shoulder to fingertip ~3.3 heads; thigh 210, shin 200. About 8 heads tall, lean. (v1 arms were 150/140 + a 1.45 hand, ~3.9 heads: too long.)
- Joint directions (Warden RULES 35-36): the rig is always built facing +x and mirrored with `scale(-1 1)`. Two-bone IK with fixed bend signs: knee `kneeBend(f) = -f` (knee in front of the hip-ankle line), elbow `elbowBend(f) = +f` (below/behind the shoulder-wrist line), flex clamped (knee 0.04-2.3 rad, elbow 0.05-2.45 rad) so nothing locks or inverts. FK walk arms only fold the forearm forward.
- Walk (`wesWalk`, RULES 37-41): driven by distance walked, not time. Contact/down/passing/up per step at 15 frames per step, step 330 units (~0.8 leg), heel strike -> flat -> toe-off over locked pivots (zero foot slide), keyed hip (lowest at down, highest at up), pelvis/shoulder counter-shift, arm swings opposite its leg with lag. The walk is solved in his own plane on flat ground and the legs are projected into the shot (`x' = fx*x, y' = y + fy*x`) for 3/4 and receding-uphill paths. `bootPrints()` stamps a print at every contact.
- Hands: `hand()` open; `gripHand()` closed round a prop (palm, finger roots, prop in the palm, fingertips over its far edge, opposed thumb); `counterHand()` close-up has four tapered fingers (index through the ring) and a fixed-length two-bone thumb whose IP joint bends on the press. Contact targets (`tip:`) solve so the fingertip or pen tip lands exactly on the target.
- Walk staging (v3): never let the camera track a walker over a featureless surface. Lock the camera and let him walk through frame, or give the ground world-anchored texture. Verify on the RENDERED mp4 with `vellum/footlock_check.sh` (runs at the end of `render.sh`). It needs:
  - stance-foot slide of at most 5% of his ground travel, or at most 1 px, both geometrically and as tracked in the encoded frames;
  - his root crossing the screen at no less than 50% of his travel, unless the camera is visibly zooming (crane), which is a warning.
- Hands at small screen sizes: dark creases between fingers, a lit knuckle facet per finger, and skin kept warm against cold walls. The counter thumb is a short two-phalanx digit (about 0.8 of the index) rising from a thenar mound, with its pad on the plunger.
- Far vehicles: draw them as dark silhouettes at true scale, lit by their own lamp: small bright lamp disc, ski tips caught in the spill, moon rim on the top edges. Never draw a lamp slab. Layer them by depth among the trees.
- Acting helpers: `thumbPress(t, tc)` (5-frame anticipation lift, 2.5-frame press into a hard stop on the click, eased release), `lookUp(t, t0)` (eyes lead, head follows with a small overshoot), `reachSwitches()` (torso leads, anticipation, arcs, flicks), `writePath()` (wrist-driven writing, eased carriage returns).
- Hierarchy: hip -> torso (lean) -> neck -> head (nod/turn); shoulder -> elbow -> wrist by two-bone IK to a hand target; hip -> knee -> ankle (seated preset or walk cycle). Faceted joint caps at every joint so rotations never open a seam.
- Head: separate skull/hair slab and face plane, short crop hair in slabs, translucent stubble polygon, heavy brows do the acting, almond eyes with a hard upper-lid wedge. Expressions: `down` (reading), `fear`, `blink`, `open`.
- `wesPal({warm, day, dark, rim, rimK})` relights the whole character for any shot: lamp-lit, night, daylight, blackout silhouette, plus a rim light (window blue or headlight yellow) and a face light plane.
- Extra views: `wesBack` (over-the-shoulder), `counterHand` (close-up hand + counter with thumb on the plunger), `wesPalFlat` for cast shadows.
- `part: 'legs' | 'upper'` lets furniture sit between his legs and his arms (desk shots).

## Camera rules
- Every shot moves: slow push-in of 8-20% over the shot (`camAt(x, y, lerp(s0, s1, k))`), linear or gently eased, never stopping. Add a small drift or a slide for parallax.
- Reveal pans/cranes for reveals (the morning road), tilt-down for documents (the logbook).
- No whips, no shakes on calm lines. Subjects off-centre, heads in the top third.
- Exteriors get 3 snow depths in screen space over the camera layer (parallax).

## Shot-length rules
- One shot per narration sentence-pair: 8-15 s normal, never over 15 s. Cuts land ~0.18 s before a new sentence; all cut and sync times are derived from the narration timing (`scene/cues.js`), never typed by hand.
- Under 4 s only for shock/dread beats ("I couldn't hear an engine.", "the dark, and the snow").
- At most one quick-cut cluster per ~3 minutes (here: elk / snowmobile / skier / counter, about 1 s each).
- Hard cut by default; dip to black for time jumps (night -> morning); fade from black only to open.
- Recurring "home" shots: the gate (anchor), the desk under the window, the over-the-shoulder window.

## Light
- One motivated source per shot, drawn as a translucent flat polygon cone (desk lamp, sink light, stove light, window light, headlight beams). Glows (SVG blur) are the only soft elements.
- Big flat cast shadows (Wesley's shadow on the back wall from the desk lamp).
- Beams light the trees by redrawing the forest in a lit palette clipped to the beam polygon; snow in the beams is a clipped bright flake layer (hero image).

## Texture
- Static paper grain (overlay blend) plus sparse dark specks on every frame (`grain.py`); the grain re-registers twice a second (paper, not boil). Vignette on all shots, heavy on dark/POV shots.
- Lettering only on objects or cards, in the hand-lettered stroke alphabet `GL` (`lettering()` in lib.js): per-letter jitter of size, rotation and baseline. Different seeds/slant/ink = different handwriting (Wesley upright blue-black; Ostby slanted, older inks).

## Sound
- Narration on top, mix normalised to -16 LUFS integrated, true peak <= -2 dBTP (v1: -16.0 LUFS, about -3.7 dBTP), LRA about 3.
- Bed about 16 LU under the voice, all numpy-synthesised (`audio.py`): wind with gusts (automated louder on exteriors, through-the-walls indoors), room tone only while gatehouse lights are on, a low saw drone under the night.
- Spot effects on the visual beats: brass tally click (snap + metallic ping + wheel tick), wall-switch clicks, cold sub hit under the title, low swell as the headlights die cut off on "nothing", a minor sting on the final reveal, silence in the dip to black.
- The car makes no engine sound: only a subliminal 31 Hz pressure tone while it sits there. No downloaded music, ever.

## Narration voice
- Kokoro TTS (local ONNX): `am_michael`, speed 0.92, lang en-us, 24 kHz, one clip per paragraph, trimmed.
- Chosen over am_onyx (lower and flatter at 87 Hz, but runs short at this speed and is graded lowest of the four), am_adam and am_fenrir (brighter, more pitch movement). Measured: am_michael median F0 about 121 Hz, pitch SD 3.4 semitones.
- Pauses: 0.7 s between paragraphs, 0.9 s on rule beats, 2.2-2.3 s on dread beats, 4-5 s for the title and the final hold.

## Reusable assets (functions)
- `pass()` Calder Pass: peaks, snowy hillside, three switchbacks (`roadAt(u)` gives car position/heading), ~550 pines, car + headlight beams sweeping lit trees, gatehouse and gate far. Day/night/"bluer" parameters.
- `gateView()` ground-level road up from the gate: forest, the car front-on with beams and snow-in-beams, critters.
- `gate()` the anchor: steel swing arm, reflector plates, counterweight, fork post, chain, padlock, growing snow cap.
- `interior()` the gatehouse room (desk under the big window with the live pass view, lamp, woodstove + stove light, sink + light, three-gang switch plate, chair, logbook), lights individually switchable, night/day.
- `gatehouseExt()`, `windowOTS()`.
- `carFront()`, `car34()` boxy 1980s sedan with quad sealed-beam lamps; `hlColour(k)` dying-headlight colour ramp.
- `counter()` brass tally counter with rolling red digit wheels; `counterSmall()`; `logPage()` with ink/hand variants; `rulesCard()` laminated card; `titleCard()`; `elk()`, `snowmobile()`, `skier()`; `snow()`, `snowLayers()`, `pine()`.

## How to re-render
```
cd /home/user/afterfall-src/winter-gate/test3min/vellum
./render.sh                # -> scratchpad/test3min/winter_gate_test_v1.mp4 + contact_sheet.png + inspector stats
FORCE_TTS=1 ./render.sh    # also re-voice the narration (tts.py am_michael 0.92); cuts follow automatically
CRF=24 FRESH=1 ./render.sh # re-render all frames (otherwise existing frames are reused after a restart)
node shotlist.js ../work/build > ../work/shots.json && python3 make_shotlist.py ../work/shots.json <out>/shotlist.md
```
Intermediates live in `/home/user/afterfall-src/winter-gate/test3min/work/` (survive restarts; frames are written atomically and resumed). About 5 min of frames on 4 CPUs plus about 3 min encode. Review stills: `node render.js ../work/build stills <dir> 12.5 51 ...`.

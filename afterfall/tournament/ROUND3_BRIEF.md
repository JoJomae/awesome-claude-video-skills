# Round 3 brief (all animators)

Round 2 standings (v2, the first round under the creature rule): Chimera 74.0, Vellum 73.0, Scavenger 71.0, Kiln 68.5, Marrow 67.5. There are no eliminations, and round 4 is the final.

**The field-wide problem is creature fidelity.** Every animator scored 6/10 in Character consistency, because the hand-built rigs are much simpler than the sheets. Round 3's main job is to make the rigs match their sheets while keeping the real animation:
- **Glassback:** a thick, low-slung, armoured body in charcoal and slate; irregular, fractured, translucent plates in graded sizes; powerful clawed limbs.
- **Weeping Mother:** hunched, with the shoulder hump highest; emaciated; dark matted brown hide in jagged strips; shelf fungus on the hump and chest; forelimbs about 1.4 times hind length with long hooked claws; a segmented split jaw.
- **Lantern Widow:** hangs on silk, head down; huntsman leg spread; branch-like, thorned, tapered leg segments; a translucent glowing abdomen with organisms inside.
- **Hollow Stag:** a deep chest with torn, layered hide strips; a hollow, glowing ribcage; reverse-jointed legs; huge, twisted, branching antlers; an elongated faceted skull.

Put each sheet's turnaround view next to a frame of your rig and correct the silhouette until the two match. Feet must stay planted during stance.

**Producer rule: script everything.** Anything that can be turned into a script and run as a script must be. Your whole pipeline (asset and rig building, shots, audio, assembly, encode and the self-check) must run end to end from one command (`render.sh <version>` or `render.py --version <N>`) with no manual steps. It must exit non-zero if `critique.py` reports `inspector_pass: false`. Write your rig-vs-sheet comparison sheets from a script too, so you can rerun them.

The creature rule still applies: no sheet pixels in frame and no tracing. The render budget is about 25 minutes. Submit `submissions/<id>_v3.mp4`, update NOTES.md with a v3 changelog, and report back in the same format.

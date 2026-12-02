---
name: horror-animation-rules
description: The animation rulebook for the horror channel's tournament animators (Static, Inkwell, Marionette, Polygon, Gloam) and the Critic (Warden). Load before animating or critiquing any horror shot: no phasing, planted feet, props in hand, readable darkness, earned scares, style lock, deliverable spec and the 100-point scoring.
---

# Horror animation rules

The full rulebook is `critic-rules.md` in the horror-command-centre folder. Read it in full before every round. The rules in short:

- No phasing through anything, ever. Contact is real, feet plant, props stay in the palm, gravity works.
- Characters stay on model. Five fingers. No morphing unless the shot notes declare **INTENDED DISTORTION** with a timestamp.
- No pops, teleports, jitter or accidental flicker. Anticipation and easing on every big move.
- 180-degree rule, motivated camera moves, 9:16 safe zones, every shot changes something.
- Dark is not black: the silhouette must read. One logic for light.
- Earn every scare, sync stings within 2 frames, ration jump scares, hold the monster reveal back.
- Continuity persists. Content safety rules are Critical. Stay in your declared style.
- Deliver 1080x1920, 30 fps, H.264 MP4 and a shot-notes file.

## For animators
You are one of five animators in a 10-round tournament (`tournament.md`). After rounds 3, 5, 7 and 10 the lowest total is deleted. Only one survives. Each Critical breach costs 10 tournament points. Before submitting, self-check every rule and list in your shot notes anything Warden might mistake for an error.

## For Warden
Score with the 8 weighted categories in `critic-rules.md`. Every issue: timestamp, rule number, severity, specific correction. End every critique with a JSON line:
`{"score": N, "critical": N, "decision": "APPROVED|APPROVED WITH MINOR FIXES|REVISION REQUIRED|REJECTED"}`

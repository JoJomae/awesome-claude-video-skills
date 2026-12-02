# AFTERFALL Critic toolkit

Every step except the judgement itself is scripted:

1. `python3 round.py prep <version>` runs `critique.py` on every `<id>_v<version>.mp4` (frames, contact sheet, motion and colour stats, Inspector checks) and builds a burst sheet of the creature cameos.
2. The Critic looks at `contact.jpg` and `burst_sheet.jpg` and writes `critiques/<id>_v<N>/scores.json`. This is the only manual step.
3. `python3 round.py finalize <round> <version>` runs `score.py` (weighted total, decision, report, revision log), makes posters, regenerates the round table in `ROUNDS.md`, and writes the db docs and the artifact files map to `tournament/out/`.
4. `python3 round.py commit "<message>"` adds, commits with attribution, and pushes with retries.

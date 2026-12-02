# AFTERFALL animation tournament

Last one standing, with 5 animators and 1 Critic.

- `BRIEF.md`: the test scene (the AFTERFALL trailer) and the spec every animator follows.
- `animators/<id>/`: each animator's pipeline source and NOTES.md.
- `submissions/<id>_v<N>.mp4`: the renders.
- `critiques/<id>_v<N>/`: the Critic's contact sheet, stats.json (Inspector checks), scores.json, critique_report.md and result.json.
- `ROUNDS.md`: the round-by-round standings.

| Animator | Approach |
|---|---|
| Vellum | SVG motion graphics rendered frame by frame in headless Chromium |
| Marrow | Python cut-out rigs (PIL/numpy), creatures cut from the sheet art |
| Kiln | Blender headless (bpy): low-poly flat-shaded 3D and 2.5D image planes |
| Scavenger | Open-source GitHub tools (background removal, mesh warp, compositing) |
| Chimera | Hybrid: best tool per shot, composited and graded with ffmpeg, cut to the score |

The Critic's toolkit is in `afterfall/critic/`:
- `critique.py <video>` runs the frames, contact sheet, motion and colour stats, and the Inspector's technical checks.
- `score.py <scores.json>` produces the weighted 100-point total, the decision, the report and the revision log.

The Afterfall command centre (claude.ai artifact) shows the live standings on its Tournament tab.

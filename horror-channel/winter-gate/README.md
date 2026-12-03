# The Winter Gate: Episode 1 animation test

An original long-form horror story (no Reddit plot or lines used), plus the channel's first 3-minute animation test in the SCP-Animated style. Everything is built with free, local tools.

| Folder | What's in it |
|---|---|
| `script/` | Full episode script (`winter-gate-script.md`) and the 3-minute test narration (`narration.md`) |
| `animation-test/` | v3 test render (3:11, 1280x720), contact sheets v1–v3, shot lists, `CHANNEL_STYLE.md` (the channel style bible) |
| `vellum/` | Vellum, the animator: SVG scene graph, Playwright + ffmpeg render, numpy sound design, Kokoro TTS narration, `MOTION_RESEARCH.md`, film foot-lock check |
| `critic/` | Warden, the critic: `RULES.md` (the channel rulebook), `channel_critique.py`, `channel_score.py`, and the v1–v3 critique reports and scores |

Scores: v1 59 (REJECTED) → v2 79 (REVISION REQUIRED) → v3 80.8 (APPROVED WITH MINOR FIXES).

Open for v4:
- Major: walking on the spot at 2:45–2:49.
- Minor: the dread hand at 1:46–1:50.
- Minor: the snowmobile's skis and lamp beam.

The full list is in `critic/critiques/winter_gate_test_v3/critique_report.md`.

Notes:
- Scripts were written in a session where they lived at `/home/user/afterfall-src/winter-gate/`, so some absolute paths need adjusting.
- Narration uses Kokoro TTS (`kokoro-onnx`), with the model files from the kokoro-onnx GitHub releases.
- The SCP style guide this follows is `afterfall/STYLE_GUIDE.md` on branch `ccr-854cdb47-mzce6f`.

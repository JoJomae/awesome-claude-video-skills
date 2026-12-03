# Warden: the channel critic toolkit

Warden is the visual quality gate for the long-form 16:9 horror channel. The rules are in `RULES.md`, and every score and correction cites a rule number from it. Everything here is local and free: Python 3, ffmpeg/ffprobe, numpy, Pillow and pyloudnorm.

## Critique a render in 4 commands

```bash
cd /home/user/afterfall-src/winter-gate/critic
R=/path/to/winter_gate_test_v2.mp4; OUT=critiques/winter_gate_test_v2

# 1. Measure: contact sheets, shots.jpg, cuts and dips, motion and colour per shot, click transients,
#    loudness and true peak, black and frozen spans, and the Inspector checks.
python3 channel_critique.py $R --out $OUT --min-dur 170 --max-dur 200

# 2. Burst every shot with character motion at 10 fps. Add a crop (/x,y,w,h in source pixels)
#    to blow up small figures until knees, elbows and feet are readable.
python3 channel_critique.py $R --out $OUT --bursts-only \
    --burst 2:37-2:47@10 --burst 2:37.3-2:40.3@10/600,280,200,180 --burst 1:27.2-1:38.4@10

# 3. Look at the sheets and write $OUT/scores.json (copy the v1 one as a template). This is the only manual step.

# 4. Score: weighted total, caps, decision, critique_report.md, revision log, recurring issues.
python3 channel_score.py $OUT/scores.json
```

## What to look at, in order
1. `contact_01.jpg`, `contact_02.jpg`: one frame every 2 s.
2. `shots.jpg`: the middle frame of every detected shot, with its in-point, length and brightness.
3. `burst_*.jpg`: 10 fps over each motion shot. Inspect the motion between frames, especially:
   - knee and elbow direction
   - the gait poses (contact, down, passing, up)
   - planted feet
   - arm swing
   - prop grip
   - limb lengths in heads
   - sync of each click
4. `stats.json` holds the measurements:
   - `cuts`, `dips` and `light_changes`
   - per-shot `brightness` and `pops`
   - `audio_onsets` (clicks above 13 kHz)
   - `audio`, `black_spans` and `inspector_checks`

   Auto flags are leads, not verdicts. Confirm or reject each one under `auto_flags` in `scores.json`.

## scores.json essentials
- **Category keys and weights** (from RULES.md):

  | Key | Weight |
  |---|---|
  | `physical` | 20 |
  | `character` | 15 |
  | `atmosphere` | 15 |
  | `cinematography` | 15 |
  | `lighting` | 10 |
  | `environment` | 10 |
  | `storytelling` | 10 |
  | `pacing` | 5 |

  Each one is `[score 0-10, "reason"]`, and a score without a reason is refused.
- **Each issue** needs `time`, `rule`, `severity` (Critical, Major or Minor), `desc`, `reference`, `correction` and `tag`. The correction must be specific: which joint, which pose, which easing, over how many frames.
- **Severity caps:** one open Critical caps the score at 59 and blocks approval. Two or more open Criticals score 0. The raw weighted total is always reported too.
- **Decisions:**
  - 90 and up: APPROVED
  - 80 and up: APPROVED WITH MINOR FIXES
  - 60 and up: REVISION REQUIRED
  - under 60: REJECTED
- **Recurring tags:** a tag seen in an earlier version of the same series is flagged. Add `"root_causes": {"tag": "cause + permanent fix"}`, and it is logged in `recurring_issues.md`.

## Files
| File | What it is |
|---|---|
| `RULES.md` | The channel rulebook: rules 1-57, severities, weights, decisions and Warden's process |
| `channel_critique.py` | Generic measurement and Inspector tool (any mp4, any output dir) |
| `channel_score.py` | Scorer, report, revision log and recurring-issue log |
| `critiques/<render>/` | Per-render output: sheets, `stats.json`, `scores.json`, `critique_report.md`, `evidence/` |
| `critiques/revision_log.jsonl`, `critiques/REVISIONS.md` | Every scored version, one row each |
| `warden-rules-original.md`, `life-if-critic-skill.md` | Source material the rulebook and process were derived from |
| `critique.py`, `score.py`, `round.py` | The original AFTERFALL tournament tools, kept unchanged (Afterfall paths, creature checks, git commit). Not used for this channel |

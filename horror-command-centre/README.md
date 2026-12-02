# Horror command centre

The agent setup for the horror stories / creepypasta channel, modelled on the Life If command centre.

- Live page: https://claude.ai/artifact/K5PZMgbQBSvTDSgqeSyRq3 (private; source in `command-centre.html`)
- `critic-rules.md`: Warden's rulebook and 100-point scoring, also given to every animator
- `tournament.md`: The Last Frame, 5 animators, 10 rounds, 1 survivor
- `research/`: `reddit_scan.py` and `youtube_scan.py` for Lurker (need www.reddit.com and www.youtube.com)
- `skills/`: three drafted skills to install in your Claude account: horror-research, horror-script, horror-animation-rules

## Agents
| Agent | Stage | Job | Skills |
|---|---|---|---|
| Lurker | Research | Reddit horror subs + most-viewed YouTube horror and animated shorts -> idea cards | horror-research, deep-research, docs, reddit_scan, youtube_scan |
| Quill | Script | Hook in line one, 3 escalations, false safety, looping twist, beat table | horror-script, humanizer, docs |
| Polish | Humanize | Strips AI tells | humanizer |
| Whisper | Voice | Voice plan: slow pace, held silences, stings | voice-director, humanizer |
| Static | Animate (tournament) | VHS analog horror / found footage | horror-animation-rules, video-validator |
| Inkwell | Animate (tournament) | Ink and charcoal, motion-comic panels | horror-animation-rules, video-validator |
| Marionette | Animate (tournament) | Paper cut-out and shadow puppet stop-motion | horror-animation-rules, video-validator |
| Polygon | Animate (tournament) | Retro low-poly 3D in Blender | horror-animation-rules, video-validator |
| Gloam | Animate (tournament) | Painterly 2.5D parallax, fog, moving light | horror-animation-rules, video-validator |
| Warden | Critique | Scores every entry, runs the tournament | animation-critic, horror-animation-rules, video-validator |
| Inspector | Validate | Final QC before shipping | video-validator |
| Publisher | Publish | Titles, descriptions, Buffer queue | professor-upgrade-episode, humanizer |

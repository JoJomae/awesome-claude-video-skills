---
name: horror-research
description: Lurker's research routine for the horror stories channel. Scan popular Reddit horror posts and the most-viewed YouTube horror and animated horror shorts, then turn them into idea cards (hook, structure beats, why it works, originality angle) for the Quill scriptwriter.
---

# Horror research (Lurker)

## Sources
- Reddit: r/nosleep, r/shortscarystories, r/creepypasta, r/LetsNotMeet, r/Glitch_in_the_Matrix, r/TheTruthIsHere, r/Ruleshorror, r/libraryofshadows. Run `python3 research/reddit_scan.py --t month`.
- YouTube: most-viewed horror short films, animated horror, analog horror and creepypasta animation. Run `python3 research/youtube_scan.py`, then `--captions URL` on the 3 most relevant videos to study pacing.
- Web search for "best horror short films" lists when Reddit or YouTube can't be reached. Say which source each idea came from.

## What to extract (per idea card)
1. **Title** and source (platform, URL, author or channel, score or views as shown on the day).
2. **Hook:** the first line or first 3 seconds, and why it stops a scroll.
3. **Structure:** the beats with rough timestamps or word counts (normal world, first wrongness, escalation, false safety, reveal, twist or sting).
4. **Scare type:** dread, jump scare, body horror, uncanny, rules horror, cosmic, home invasion, folk horror.
5. **Why it worked:** use comments, score or views as evidence. No invented numbers.
6. **Our angle:** an original story that borrows the structure or mechanic, never the plot, characters or lines.

## Rules
- Studying structure is fine. Adapting someone's story needs the author's written permission. Mark any card we want to adapt as `needs permission` and draft the message to the author for the owner to send.
- No real crimes or real victims.
- Never invent a view count, score or quote. If a number can't be checked, leave it out.
- Hand Quill at most 5 cards per batch, ranked by how well they fit a 45 to 60-second short.

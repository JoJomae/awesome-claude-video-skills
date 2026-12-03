"""Winter Gate narration: one Kokoro clip per paragraph + timeline (vo/timing.json).
usage: python3 tts.py [voice] [speed]"""
import json, re, sys, os
import numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
HERE = os.path.dirname(os.path.abspath(__file__))
VOICE = sys.argv[1] if len(sys.argv) > 1 else 'am_onyx'
SPEED = float(sys.argv[2]) if len(sys.argv) > 2 else 0.92
OUT = os.path.join(HERE, 'vo')
src = open(os.path.join(HERE, '..', 'narration.md')).read()
body = src.split('picture notes, not narration.', 1)[1]
paras = [p.strip() for p in body.split('\n\n') if p.strip() and not p.strip().startswith('[SHOT]')]
# pause AFTER each paragraph (s). default 0.7; dread beats longer; picture beats ([SHOT]) get room.
pause = {i: 0.7 for i in range(len(paras))}
def idx(start): return next(i for i, p in enumerate(paras) if p.startswith(start))
pause[idx('Elk.')] = 1.6                 # click. still 36.
pause[idx('And the night it finally')] = 5.2  # headlights crest + title card
pause[idx('My first thought')] = 0.9
pause[idx('If headlights come down')] = 0.9
pause[idx("I couldn't hear")] = 2.2       # dread
pause[idx('The headlights dimmed')] = 2.3  # "to nothing."
pause[idx('Then there was just')] = 1.4
pause[idx("I didn't click")] = 1.3        # dip to morning
pause[idx('And under it')] = 4.5         # final logbook hold
LEAD = 2.4                                # black + counter click before first line
k = Kokoro('/tmp/claude-0/models/kokoro-v1.0.onnx', '/tmp/claude-0/models/voices-v1.0.bin')
t = LEAD; timeline = []
for i, p in enumerate(paras):
    s, sr = k.create(p, voice=VOICE, speed=SPEED, lang='en-us')
    s = np.asarray(s, np.float32)
    # trim leading/trailing near-silence
    a = np.abs(s); nz = np.where(a > 0.01)[0]
    s = s[max(0, nz[0] - 240): min(len(s), nz[-1] + 1200)]
    f = os.path.join(OUT, f'p{i:02d}.wav'); sf.write(f, s, sr)
    d = len(s) / sr
    timeline.append({'i': i, 'start': round(t, 3), 'end': round(t + d, 3), 'dur': round(d, 3), 'pause_after': pause[i], 'text': p, 'wav': f})
    t += d + pause[i]
json.dump({'voice': VOICE, 'speed': SPEED, 'sr': sr, 'lead': LEAD, 'total': round(t, 3), 'paras': timeline}, open(os.path.join(OUT, 'timing.json'), 'w'), indent=1)
words = sum(len(p['text'].split()) for p in timeline)
print(VOICE, SPEED, 'paras', len(paras), 'words', words, 'total', round(t, 1), 's')
for p in timeline: print(f"{p['start']:7.2f} {p['end']:7.2f}  {p['text'][:60]}")

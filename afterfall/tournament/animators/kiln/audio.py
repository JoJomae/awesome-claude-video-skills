"""Synthesised trailer score (numpy/scipy only). Writes $WORK/score_raw.wav (48 kHz stereo float->16 bit)."""
import os, sys, wave
import numpy as np
from scipy.signal import butter, sosfilt
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import timeline

SR = 48000
T = timeline.TOTAL
N = int(T * SR)
rng = np.random.default_rng(7)
t = np.arange(N) / SR
L = np.zeros(N); R = np.zeros(N)
S = {n: s for n, k, s, d in timeline.EDL}


def lp(x, f, o=2): return sosfilt(butter(o, f, 'low', fs=SR, output='sos'), x)
def hp(x, f, o=2): return sosfilt(butter(o, f, 'high', fs=SR, output='sos'), x)
def bp(x, f1, f2, o=2): return sosfilt(butter(o, [f1, f2], 'band', fs=SR, output='sos'), x)


def env(points):
    """Piecewise-linear envelope from (time, value) pairs."""
    xs, ys = zip(*points)
    return np.interp(t, xs, ys)


def add(sig, start, gain=1.0, pan=0.0):
    i = int(start * SR); j = min(N, i + len(sig))
    if j <= i: return
    s = sig[:j - i] * gain
    L[i:j] += s * (1 - max(0, pan)); R[i:j] += s * (1 + min(0, pan))


def sub_hit(dur=2.5, f0=70, f1=32, noise=0.25):
    tt = np.arange(int(dur * SR)) / SR
    f = f1 + (f0 - f1) * np.exp(-tt * 6)
    ph = 2 * np.pi * np.cumsum(f) / SR
    s = np.sin(ph) * np.exp(-tt * 2.2)
    n = lp(rng.normal(0, 1, len(tt)), 900) * np.exp(-tt * 14) * noise
    return s + n


def riser(dur, f0=200, f1=4000):
    tt = np.arange(int(dur * SR)) / SR
    x = rng.normal(0, 1, len(tt))
    out = np.zeros_like(x); seg = 2400
    for k in range(0, len(x), seg):
        fc = f0 * (f1 / f0) ** (k / len(x))
        out[k:k + seg] = bp(x[max(0, k - 2400):k + seg], fc * 0.7, min(fc * 1.4, 20000))[-len(x[k:k + seg]):]
    return out * (tt / dur) ** 2


# ---- drone bed: detuned low saws, slow beating, cut for the silence before impact
dr = np.zeros(N)
for f, a in ((55, 0.5), (55.4, 0.4), (82.5, 0.25), (110.3, 0.12)):
    dr += a * (2 * ((f * t + 0.3 * np.sin(2 * np.pi * 0.07 * t)) % 1) - 1)
dr = lp(dr, 260)
wind = lp(hp(rng.normal(0, 1, N), 200), 900) * (0.5 + 0.5 * np.sin(2 * np.pi * 0.11 * t))
dr_env = env([(0, 0), (0.4, 0.0), (1.5, 0.35), (5, 0.45), (17.5, 0.55), (31.3, 0.8), (33.6, 0.85), (34.4, 0.12),
              (37.6, 0.06), (38.9, 0.0), (42.6, 0.0), (43.0, 0.3), (45.9, 0.45), (51.1, 0.55), (63.3, 0.65), (67.5, 0.4), (69, 0.0)])
L += dr * dr_env * 0.5 + wind * dr_env * 0.08
R += dr * dr_env * 0.5 - wind * dr_env * 0.08

# ---- card hits
for nm in ('c1_saw', 'c2_stop', 'c3_spend', 'c4_didnt', 'c5_changed'):
    st = S[nm] + (1.3 if nm == 'c1_saw' else 0.1)
    add(sub_hit(2.2), st, 0.9)
    add(lp(rng.normal(0, 1, int(0.6 * SR)), 3000) * np.exp(-np.arange(int(0.6 * SR)) / SR * 9), st, 0.25)

# ---- space: low rumble of the meteor; CRT: buzz + broadcast beeps
tt = np.arange(int(6.5 * SR)) / SR
add(lp(rng.normal(0, 1, len(tt)), 120) * np.minimum(1, tt / 2) * 2.0, S['s02_space'], 0.6)
crt = np.arange(int(4 * SR)) / SR
buzz = (np.sign(np.sin(2 * np.pi * 60 * crt)) * 0.05 + np.sin(2 * np.pi * 15734 * crt) * 0.01)
beep = np.sin(2 * np.pi * 853 * crt) + np.sin(2 * np.pi * 960 * crt)
gate = ((crt % 1.0) < 0.45) & (crt > 0.3) & (crt < 3.6)
add(buzz + beep * gate * 0.12, S['s03_crt'], 0.6)

# ---- panic montage: accelerating heartbeat pulses + ticking, riser into the card
beat_t = S['s05a_street']; end = S['c3_spend']
bpm = 84
while beat_t < end - 0.2:
    add(sub_hit(0.5, 90, 45, 0.15), beat_t, 0.55)
    add(sub_hit(0.35, 80, 40, 0.1), beat_t + 60 / bpm * 0.28, 0.35)
    bpm = min(170, bpm * 1.06); beat_t += 60 / bpm
tk = S['s05a_street']
while tk < end:
    c = hp(rng.normal(0, 1, 600), 4000) * np.exp(-np.arange(600) / 60)
    add(c, tk, 0.12, pan=0.4 if int(tk * 4) % 2 else -0.4); tk += 0.25
add(riser(3.3, 150, 6000), end - 3.3, 0.35)
# glass smash
sm = np.arange(int(0.9 * SR)) / SR
add(hp(rng.normal(0, 1, len(sm)), 2500) * np.exp(-sm * 7) * (1 + 0.5 * np.sin(2 * np.pi * 37 * sm)), S['s05c_smash'] + 25 / 30, 0.5)
# crowd panic murmur (filtered noise swells)
mm = np.arange(int(9 * SR)) / SR
add(bp(rng.normal(0, 1, len(mm)), 300, 1400) * (0.5 + 0.5 * np.sin(2 * np.pi * 0.7 * mm)) * 0.25, S['s05a_street'], 0.6)

# ---- calm before the hit: near silence, one high thin tone that fades out
cb = np.arange(int(4.4 * SR)) / SR
add(np.sin(2 * np.pi * 1318 * cb) * 0.02 * np.minimum(1, cb) * np.maximum(0, 1 - cb / 4.4), S['s07a_watch'] + 0.6, 1.0)

# ---- IMPACT: boom + crackle + debris, hard cut to silence at the black
it = S['s08_impact'] + 10 / 30
blen = S['black'] - it
bt = np.arange(int(blen * SR)) / SR
boom = sub_hit(blen, 90, 24, 0.0) * 1.4 + lp(rng.normal(0, 1, len(bt)), 400) * np.exp(-bt * 1.2) * 1.2
crack = hp(rng.normal(0, 1, len(bt)), 1500) * np.exp(-bt * 3) * 0.6
add(boom + crack, it, 1.0)
add(np.clip(boom * 3, -1, 1) * 0.3, it, 1.0)
add(riser(0.33, 300, 3000), it - 0.33, 0.25)
# hard silence in the black: zero everything there
i0, i1 = int(S['black'] * SR), int((S['black'] + 0.6) * SR)

# ---- mutation: crystalline shimmer, wet organic creaks
mt = np.arange(int(5.2 * SR)) / SR
shim = sum(np.sin(2 * np.pi * f * mt + 3 * np.sin(2 * np.pi * 0.3 * mt)) for f in (1760, 1764, 2637)) * 0.012
add(shim * np.minimum(1, mt / 0.5), S['s10a_crater'], 1.0)
add(lp(rng.normal(0, 1, len(mt)), 180) * 0.5, S['s10a_crater'], 0.5)
for k in range(5):
    cr = np.arange(int(0.25 * SR)) / SR
    add(bp(rng.normal(0, 1, len(cr)), 300, 900) * np.exp(-cr * 18) * (1 + np.sin(2 * np.pi * 23 * cr)), S['s10b_crystal'] + k * 0.28, 0.4)
ab = np.arange(int(1.2 * SR)) / SR
add(np.sin(2 * np.pi * 48 * ab) * (0.5 + 0.5 * np.sin(2 * np.pi * 1.2 * ab)) * 0.5, S['s10c_abdomen'], 0.7)

# ---- creature cameos: low hit each, and one signature sound per creature
for nm in ('s11a_glass', 's11b_mother', 's11c_widow', 's11d_stag'):
    add(sub_hit(2.5, 60, 28, 0.1), S[nm], 0.8)
g = np.arange(int(1.4 * SR)) / SR  # Glassback: hiss + tongue rattle
add(bp(rng.normal(0, 1, len(g)), 2500, 7000) * np.sin(np.pi * g / 1.4) * (1 + 0.6 * np.sin(2 * np.pi * 28 * g)), S['s11a_glass'] + 1.7, 0.35)
w = np.arange(int(2.0 * SR)) / SR  # Weeping Mother: a child-like cry, slid down and detuned
f = 620 - 160 * (w / 2.0) + 18 * np.sin(2 * np.pi * 6 * w)
ph = 2 * np.pi * np.cumsum(f) / SR
cry = (np.sin(ph) + 0.5 * np.sin(2 * ph) + 0.3 * np.sin(3 * ph)) * np.sin(np.pi * w / 2.0) ** 0.6
cry = bp(cry, 400, 2600) + 0.3 * bp(cry * 0.7, 1200, 3200)
add(cry * 0.22, S['s11b_mother'] + 1.4, 1.0, pan=-0.2)
add(np.sin(2 * np.pi * np.cumsum(f * 0.497) / SR) * np.sin(np.pi * w / 2.0) * 0.08, S['s11b_mother'] + 1.4, 1.0, pan=0.25)
for k in range(26):  # Lantern Widow: dry leg clicks + glow throb
    c = bp(rng.normal(0, 1, 500), 1500, 6000) * np.exp(-np.arange(500) / 50)
    add(c, S['s11c_widow'] + 0.3 + k * 0.1 + rng.uniform(0, 0.05), 0.25, pan=rng.uniform(-.6, .6))
wt = np.arange(int(3 * SR)) / SR
add(np.sin(2 * np.pi * 41 * wt) * (0.5 + 0.5 * np.sin(2 * np.pi * (1 / 1.2) * wt - 1.5)) * 0.6, S['s11c_widow'], 0.6)
st = np.arange(int(2.4 * SR)) / SR  # Hollow Stag: distorted low bellow
sf = 72 + 20 * np.sin(np.pi * st / 2.4)
saw = 2 * ((np.cumsum(sf) / SR) % 1) - 1
add(lp(np.tanh(saw * 3), 900) * np.sin(np.pi * st / 2.4) * 0.3, S['s11d_stag'] + 2.2, 1.0)
for k in range(8):  # Hollow Stag hoof falls while it walks; Glassback claw scrapes
    add(sub_hit(0.25, 120, 60, 0.4) * 0.5, S['s11d_stag'] + 0.2 + k * 0.33, 0.4)
for k in range(5):
    sc_ = np.arange(int(0.18 * SR)) / SR
    add(bp(rng.normal(0, 1, len(sc_)), 800, 3000) * np.exp(-sc_ * 20), S['s11a_glass'] + 0.3 + k * 0.42, 0.2)

# ---- title: reversed riser into the sting, big hit, ringing tail
add(riser(1.6, 200, 5000), S['c6_title'] + 0.3 - 1.6, 0.4)
add(sub_hit(4.5, 80, 26, 0.4), S['c6_title'] + 0.3, 1.4)
rt = np.arange(int(5.2 * SR)) / SR
bell = sum(np.sin(2 * np.pi * f * rt) * np.exp(-rt * d) for f, d in ((220, 0.9), (329.6, 1.1), (440.4, 1.4), (523.7, 1.6))) * 0.08
add(bell, S['c6_title'] + 0.3, 1.0)

L[i0:i1] = 0; R[i0:i1] = 0
fade = np.clip((T - t) / 1.2, 0, 1)
L *= fade; R *= fade
st_ = np.stack([L, R], 1)
st_ = st_ / (np.abs(st_).max() + 1e-9) * 0.89
out = os.path.join(os.environ.get('WORK', '/tmp/afterfall-kiln'), 'score_raw.wav')
with wave.open(out, 'wb') as wf:
    wf.setnchannels(2); wf.setsampwidth(2); wf.setframerate(SR)
    wf.writeframes((st_ * 32767).astype('<i2').tobytes())
print('wrote', out)

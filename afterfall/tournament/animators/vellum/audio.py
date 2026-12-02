"""VELLUM: synthesised AFTERFALL trailer score (numpy -> WAV). Every sound is generated here;
cue times match scene/shots.js. Usage: python3 audio.py out.wav [duration]"""
import numpy as np, sys, wave
import pyloudnorm as pyln
SR = 48000
DUR = float(sys.argv[2]) if len(sys.argv) > 2 else 67.0
N = int(SR * DUR)
L = np.zeros(N); R = np.zeros(N)
rng = np.random.default_rng(5)
tt = np.arange(N) / SR

def env(n, a, d, shape=1.0):
    t = np.arange(n) / SR
    e = np.minimum(1, t / max(a, 1e-4)) * np.exp(-t / max(d, 1e-4) * shape)
    return e
def add(sig, t0, gain=1.0, pan=0.0):
    i = int(t0 * SR); j = min(N, i + len(sig))
    if j <= i: return
    s = sig[:j - i] * gain
    L[i:j] += s * np.sqrt(0.5 * (1 - pan)); R[i:j] += s * np.sqrt(0.5 * (1 + pan))
def lp(x, fc):  # one-pole lowpass
    a = np.exp(-2 * np.pi * fc / SR); y = np.empty_like(x); acc = 0.0
    b = 1 - a
    # vectorised via lfilter-like recursion using scipy if present
    from scipy.signal import lfilter
    return lfilter([b], [1, -a], x)
def hp(x, fc): return x - lp(x, fc)
def bp(x, lo, hi): return lp(hp(x, lo), hi)
def noise(n): return rng.standard_normal(n)
def sine(f, n, ph=0):
    f = np.broadcast_to(np.asarray(f, float), (n,))
    return np.sin(2 * np.pi * np.cumsum(f) / SR + ph)
def saw(f, n):
    f = np.broadcast_to(np.asarray(f, float), (n,))
    p = np.cumsum(f) / SR; return 2 * (p % 1) - 1

# ---- sound designs ----
def sub_hit(dur=2.5, f0=55, f1=30, g=1.0):
    n = int(dur * SR); t = np.arange(n) / SR
    f = f1 + (f0 - f1) * np.exp(-t * 6)
    s = sine(f, n) * env(n, 0.004, dur / 3.5)
    click = lp(noise(n), 2500) * env(n, 0.001, 0.03)
    return (s + 0.35 * click) * g
def boom(dur=4.0):
    n = int(dur * SR); t = np.arange(n) / SR
    body = lp(noise(n), 900) * env(n, 0.003, 0.5) * 1.4
    rumble = lp(noise(n), 140) * env(n, 0.05, 1.6) * 3.0
    sub = sine(22 + 50 * np.exp(-t * 3), n) * env(n, 0.005, 1.4) * 1.3
    crack = hp(noise(n), 2000) * env(n, 0.001, 0.08) * 0.8
    x = body + rumble + sub + crack
    return np.tanh(x * 1.6)
def riser(dur, f0=200, f1=2000, g=0.3):
    n = int(dur * SR); t = np.arange(n) / SR; k = t / dur
    nz = bp(noise(n), 300, 6000) * k ** 2
    tone = sine(f0 * (f1 / f0) ** (k ** 1.6), n) * k ** 2.2 * 0.5
    return (nz * 0.6 + tone) * g
def drone(t0, t1, f, g, lfo=0.1, bright=600):
    n = int((t1 - t0) * SR); t = np.arange(n) / SR
    x = saw(f, n) + saw(f * 1.006, n) + 0.6 * saw(f * 1.498, n) + 0.8 * sine(f / 2, n)
    x = lp(x, bright) * (0.75 + 0.25 * np.sin(2 * np.pi * lfo * t))
    fade = np.minimum(1, np.minimum(t / 1.0, (t[-1] - t) / 0.6 + 1e-9))
    add(x * fade * g, t0)
def beep(f1, f2, dur=0.45):
    n = int(dur * SR)
    return (np.sign(sine(f1, n)) * 0.5 + np.sign(sine(f2, n)) * 0.5) * env(n, 0.005, 10) * (np.arange(n) < n - 200)
def taiko(g=1.0):
    n = int(0.9 * SR); t = np.arange(n) / SR
    return (sine(80 + 60 * np.exp(-t * 30), n) * env(n, 0.002, 0.18) + lp(noise(n), 600) * env(n, 0.001, 0.05) * 0.6) * g
def glass():
    n = int(1.4 * SR); x = np.zeros(n)
    x += hp(noise(n), 3000) * env(n, 0.001, 0.12) * 1.0
    for i in range(24):
        f = rng.uniform(2500, 7500); s0 = int(rng.uniform(0, 0.6) * SR); m = n - s0
        x[s0:] += sine(f, m) * env(m, 0.001, rng.uniform(0.02, 0.12)) * 0.25
    return x
def growl(dur, f=55, g=0.5):
    n = int(dur * SR); t = np.arange(n) / SR
    am = 0.6 + 0.4 * np.abs(np.sin(2 * np.pi * 11 * t + np.sin(2 * np.pi * 3 * t)))
    x = lp(saw(f * (1 + 0.04 * np.sin(2 * np.pi * 0.7 * t)), n), 380) * am + lp(noise(n), 300) * 0.4 * am
    return x * env(n, 0.6, dur * 0.8, 1) * g
def wail(dur, f0=520, g=0.25):
    n = int(dur * SR); t = np.arange(n) / SR
    f = f0 * (1 + 0.25 * np.exp(-((t - dur * 0.3) / (dur * 0.25)) ** 2)) * (1 - 0.18 * t / dur) * (1 + 0.012 * np.sin(2 * np.pi * 6 * t))
    x = sine(f, n) + 0.4 * sine(f * 2, n) + 0.2 * sine(f * 3.01, n)
    x = x + 0.3 * bp(noise(n), 800, 3000) * (0.5 + 0.5 * np.sin(2 * np.pi * 5 * t))
    return x * np.sin(np.pi * np.clip(t / dur, 0, 1)) ** 1.5 * g
def clicks(dur, rate=14, g=0.4):
    n = int(dur * SR); x = np.zeros(n); t = 0.0
    while t < dur - 0.05:
        i = int(t * SR); m = int(0.012 * SR)
        x[i:i + m] += hp(noise(m), 1500) * env(m, 0.0005, 0.003)
        t += rng.uniform(0.4, 1.6) / rate
    return x * g
def bellow(dur, g=0.6):
    n = int(dur * SR); t = np.arange(n) / SR
    f = 70 + 40 * np.sin(np.pi * np.clip(t / dur, 0, 1)) ** 2
    x = lp(saw(f, n) + 0.7 * saw(f * 1.5, n), 700) + 0.3 * bp(noise(n), 200, 1200)
    return np.tanh(x * 1.5) * np.sin(np.pi * np.clip(t / dur, 0, 1)) * g
def shimmer(dur, g=0.12):
    n = int(dur * SR); x = np.zeros(n)
    for f in [1760, 2217, 2637, 3322]:
        x += sine(f * (1 + 0.003 * rng.standard_normal()), n) * (0.5 + 0.5 * np.sin(2 * np.pi * rng.uniform(.3, .9) * np.arange(n) / SR))
    return x * env(n, dur * 0.4, dur) * g
def sting(dur=5.0):
    n = int(dur * SR); t = np.arange(n) / SR
    x = np.zeros(n)
    for f, a in [(55, 1.0), (65.4, .6), (82.4, .5), (110, .5), (130.8, .35), (155.6, .3), (220, .2)]:
        x += (saw(f, n) * 0.5 + sine(f, n)) * a
    x = lp(x, 900) * env(n, 0.01, 1.8)
    return np.tanh(x * 0.8) * 0.8 + sub_hit(dur, 60, 28, 1.0)[:n]

# ---- arrangement ----
# 1 cold open
drone(0.2, 12.2, 41.2, 0.10, 0.07, 300)
add(sub_hit(3.0, 50, 28), 0.9, 0.7)
# 2 space: low rumble of the meteor
n = int(7 * SR); add(lp(noise(n), 120) * np.linspace(0.2, 1, n) * np.minimum(1, (n - np.arange(n)) / (0.3 * SR)), 5.0, 0.5)
add(shimmer(6.5, 0.04), 5.3)
# 3 CRT: alert tones + static
for k in range(4): add(beep(853, 960, 0.5), 12.15 + k * 0.95, 0.07)
n = int(3.85 * SR); add(hp(noise(n), 3000) * 0.04, 12.0)
drone(12.0, 18.2, 46.2, 0.08, 0.2, 500)
# 4 card
add(sub_hit(2.0, 60, 30), 16.0, 0.6)
# 5 montage: pulse that tightens, hits on cuts, glass, riser
drone(18.0, 32.0, 36.7, 0.12, 0.5, 700)
beat, t = 0.6, 18.0
while t < 31.9:
    add(taiko(0.55 if t > 27 else 0.4), t, 1.0, rng.uniform(-.3, .3))
    beat = max(0.22, beat * 0.955); t += beat
for c in [18.0, 21.4, 24.2, 27.0, 28.6, 29.9, 31.0]: add(sub_hit(1.2, 70, 35), c, 0.45)
add(glass(), 27.55, 0.55, 0.2)
n = int(1.5 * SR); add(bp(noise(n), 200, 2000) * env(n, 0.01, 0.4), 28.6, 0.2, -.4)  # running footsteps rush
add(riser(4.0, 150, 1800, 0.35), 28.0)
# 6 card hit, then everything stops
add(sub_hit(2.5, 55, 25), 32.0, 0.6)
add(boom()[:int(1.2 * SR)] * np.linspace(1, 0, int(1.2 * SR)), 32.0, 0.25)
# 7 the hold: near-silence, a thin high tone, then nothing
n = int(3.6 * SR); add(sine(3520, n) * np.linspace(0.0, 1, n) ** 2 * np.linspace(1, 0, n) ** 0.3 * 0.012, 34.0)
n = int(4 * SR); add(lp(noise(n), 200) * np.linspace(1, 0, n) * 0.05, 34.0)
# 8 impact
add(boom(), 39.0, 0.8)
add(sub_hit(1.7, 45, 20), 39.0, 0.7)
add(hp(noise(int(0.3 * SR)), 1000) * env(int(0.3 * SR), 0.001, 0.05), 39.0, 0.5)
# hard cut to silence at 40.75
cut0, cut1 = int(40.75 * SR), int(42.0 * SR)
# 9 cards
add(sub_hit(2.0, 50, 28), 42.0, 0.5)
add(riser(0.9, 80, 600, 0.2)[::-1][::-1] * np.linspace(0, 1, int(0.9 * SR)), 42.65)
add(sub_hit(2.5, 60, 26), 43.55, 0.7)
# 10 aftermath: wind, eerie detuned drone, crystalline shimmer, spore ticks
n = int(5 * SR); add(bp(noise(n), 200, 900) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.3 * np.arange(n) / SR)) * 0.15, 45.0)
drone(45.0, 62.3, 38.9, 0.10, 0.15, 450)
drone(45.0, 50.2, 58.3, 0.05, 0.4, 900)
add(shimmer(1.2, 0.08), 46.9)
for c in [46.9, 47.8, 48.7, 49.55]: add(sub_hit(0.8, 90, 50), c, 0.25)
add(clicks(0.8, 18, 0.2), 48.7)
# 11 creatures
for c in [50.0, 53.0, 56.0, 59.0]: add(sub_hit(2.0, 48, 26), c, 0.6)
add(growl(2.8, 48, 0.55), 50.2)
add(wail(2.3, 560, 0.18), 53.55)
add(growl(1.5, 70, 0.2), 54.2)
n = int(3 * SR); add(sine(110, n) * (0.5 + 0.5 * np.sin(2.4 * np.arange(n) / SR - 1.2)) * 0.12, 56.0)
add(clicks(2.8, 12, 0.35), 56.1, 1.0, 0.3)
add(sub_hit(1.2, 60, 30), 59.85, 0.45)
add(bellow(2.0, 0.35), 60.2)
add(riser(2.0, 120, 1500, 0.3), 60.4)
# 12 title: silence gap then sting
gap0, gap1 = int(62.0 * SR), int(62.05 * SR)
add(sting(4.9), 62.05, 0.6)
add(boom()[:int(2.5 * SR)], 62.05, 0.3)

# ---- master ----
mix = np.stack([L, R], 1)
mix[cut0:cut1] = 0.0
mix[gap0:gap1] *= 0.0
# hold 38.2-39.0: true silence before the hit
s0, s1 = int(38.2 * SR), int(39.0 * SR); mix[s0:s1] *= np.linspace(1, 0, s1 - s0)[:, None] ** 3
# 1 ms declicks at hard cuts
for c in (cut0, gap0):
    w = int(0.004 * SR); mix[c - w:c] *= np.linspace(1, 0, w)[:, None]
# fade the very end
fe = int(0.6 * SR); mix[-fe:] *= np.linspace(1, 0, fe)[:, None]
meter = pyln.Meter(SR)
lou = meter.integrated_loudness(mix)
mix *= 10 ** ((-14.0 - lou) / 20)
# look-ahead-free envelope limiter (gain follows peaks, 5 ms attack / 250 ms release), then re-normalise
from scipy.ndimage import maximum_filter1d
from scipy.signal import lfilter
for _ in range(3):
    pk = maximum_filter1d(np.abs(mix).max(1), int(0.01 * SR))
    gr = np.minimum(1, 0.62 / np.maximum(pk, 1e-9))
    a = np.exp(-1 / (0.25 * SR)); gs = lfilter([1 - a], [1, -a], gr)
    gr = np.minimum(gr, gs)
    mix *= gr[:, None]
    mix *= 10 ** ((-14.0 - meter.integrated_loudness(mix)) / 20)
# true-peak guard: 4x oversampled peak must sit at or below -2 dBTP (AAC adds some overshoot; target -1.5 after encode)
from scipy.signal import resample_poly
tp = max(np.abs(resample_poly(mix[:, c], 4, 1)).max() for c in range(2))
lim = 10 ** (-2.2 / 20)
if tp > lim:
    over = np.abs(resample_poly(mix, 4, 1, axis=0))[::4].max(1)
    g2 = np.minimum(1, lim / np.maximum(maximum_filter1d(over, int(0.004 * SR)), 1e-9))
    a = np.exp(-1 / (0.08 * SR)); g2 = np.minimum(g2, lfilter([1 - a], [1, -a], g2))
    mix *= g2[:, None]
tp = max(np.abs(resample_poly(mix[:, c], 4, 1)).max() for c in range(2))
mix *= min(1, lim / tp)
print('true peak dBTP', 20 * np.log10(max(np.abs(resample_poly(mix[:, c], 4, 1)).max() for c in range(2))))
print('loudness', lou, '->', meter.integrated_loudness(mix), 'peak', np.abs(mix).max())
out = (mix * 32767).astype(np.int16)
with wave.open(sys.argv[1], 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(out.tobytes())

"""VELLUM / THE WINTER GATE: narration + synthesised bed (numpy -> WAV).
Built from the AFTERFALL audio.py toolkit (sub hits, drones, sting, limiter). Every cue comes from cues.json
(dumped from scene/cues.js), so sound and picture share one cue sheet.
usage: python3 audio.py out.wav cues.json vo/timing.json"""
import json, sys, wave
import numpy as np, soundfile as sf
import pyloudnorm as pyln
from scipy.signal import lfilter, resample_poly
from scipy.ndimage import maximum_filter1d
SR = 48000
out, cues_f, vo_f = sys.argv[1:4]
CU = json.load(open(cues_f)); VO = json.load(open(vo_f))
DUR = VO['total']; N = int(SR * DUR)
rng = np.random.default_rng(5)
BED = np.zeros((N, 2)); VOX = np.zeros(N)

def env(n, a, d):
    t = np.arange(n) / SR
    return np.minimum(1, t / max(a, 1e-4)) * np.exp(-t / max(d, 1e-4))
def add(buf, sig, t0, gain=1.0, pan=0.0):
    i = int(t0 * SR); j = min(N, i + len(sig))
    if j <= i: return
    s = sig[:j - i] * gain
    if buf.ndim == 1: buf[i:j] += s
    else: buf[i:j, 0] += s * np.sqrt(0.5 * (1 - pan)); buf[i:j, 1] += s * np.sqrt(0.5 * (1 + pan))
def lp(x, fc): a = np.exp(-2 * np.pi * fc / SR); return lfilter([1 - a], [1, -a], x)
def hp(x, fc): return x - lp(x, fc)
def bp(x, lo, hi): return lp(hp(x, lo), hi)
def noise(n): return rng.standard_normal(n)
def sine(f, n): f = np.broadcast_to(np.asarray(f, float), (n,)); return np.sin(2 * np.pi * np.cumsum(f) / SR)
def saw(f, n): f = np.broadcast_to(np.asarray(f, float), (n,)); p = np.cumsum(f) / SR; return 2 * (p % 1) - 1
def sub_hit(dur=2.5, f0=55, f1=30):
    n = int(dur * SR); t = np.arange(n) / SR
    return sine(f1 + (f0 - f1) * np.exp(-t * 6), n) * env(n, 0.004, dur / 3.5) + 0.3 * lp(noise(n), 2500) * env(n, 0.001, 0.03)
def sting(dur=6.0):
    n = int(dur * SR); x = np.zeros(n)
    for f, a in [(55, 1.0), (65.4, .6), (82.4, .5), (110, .45), (116.5, .35), (155.6, .3), (233, .15)]:
        x += (saw(f, n) * 0.5 + sine(f, n)) * a
    x = lp(x, 800) * env(n, 0.02, 2.2)
    return np.tanh(x * 0.8) * 0.7 + sub_hit(dur, 60, 28)[:n] * 0.8
def tally_click():
    """brass hand counter: sharp plunger snap + tiny metallic ring + the wheel tick"""
    n = int(0.25 * SR); x = hp(noise(n), 2500) * env(n, 0.0003, 0.004) * 1.0
    x += sine(3150, n) * env(n, 0.0005, 0.03) * 0.25 + sine(4720, n) * env(n, 0.0005, 0.02) * 0.15
    m = int(0.045 * SR); x[m:] += hp(noise(n - m), 1800)[:n - m] * env(n - m, 0.0003, 0.003) * 0.6
    return x
def switch_click():
    n = int(0.2 * SR); x = bp(noise(n), 900, 5000) * env(n, 0.0003, 0.006) * 1.0 + sine(180, n) * env(n, 0.001, 0.03) * 0.4
    return x
def wind(dur, lvl, seed=1):
    n = int(dur * SR); r = np.random.default_rng(seed); t = np.arange(n) / SR
    base = lp(r.standard_normal(n), 400) - lp(r.standard_normal(n), 90) * 0.5
    gust = 0.6 + 0.4 * np.sin(2 * np.pi * 0.07 * t + 1.3) * np.sin(2 * np.pi * 0.031 * t)
    whistle = bp(r.standard_normal(n), 700, 1300) * (0.5 + 0.5 * np.sin(2 * np.pi * 0.05 * t)) ** 3 * 0.25
    return (base + whistle) * gust * lvl

# ---- narration (24 kHz clips -> 48 kHz) ----
for p in VO['paras']:
    s, sr = sf.read(p['wav'])
    s = resample_poly(s, SR, sr)
    fade = int(0.004 * SR); s[:fade] *= np.linspace(0, 1, fade); s[-fade:] *= np.linspace(1, 0, fade)
    add(VOX, s, p['start'])

# ---- bed: wind + room tone, automated by scene; low drone; spot effects ----
tt = np.arange(N) / SR
def ramp(t0, t1, v0, v1):
    return np.clip((tt - t0) / max(1e-3, t1 - t0), 0, 1) * (v1 - v0) + v0
W1 = wind(DUR, 1.0, 3); W2 = wind(DUR, 1.0, 4)
# wind level: exterior night ~1, interior ~0.35 (through the walls), dark beat 0.6, morning 0.45, logbook 0.25
lvl = np.full(N, 0.35)
def seg_lvl(a, b, v, fade=0.25):
    k = np.clip(np.minimum((tt - a) / fade, (b - tt) / fade), 0, 1); lvl[:] = lvl * (1 - k) + v * k
seg_lvl(0, CU['elk'] - 15, 0.15)  # cold open: almost nothing
for a, b in [(5.9, 15.8), (CU['elk'], CU['still36']), (CU['gateAnchor'], CU['cold']), (CU['crest'], CU['title']), (CU['ext'], CU['reading']),
             (CU['hairpin'], CU['engine']), (CU['car'], CU['dim']), (CU['dark'], CU['noclick'])]:
    seg_lvl(a, b, 1.0)
seg_lvl(CU['noclick'], CU['morning'], 0.25)
seg_lvl(CU['morning'], CU['write'], 0.5)
seg_lvl(CU['write'], CU['end'], 0.18)
lvl *= np.where(tt > CU['dip0'], np.clip(np.minimum((tt - CU['morning']) / 0.8, 1), 0, 1) * (tt > CU['morning']) + (tt < CU['dip0']), 1)
BED[:, 0] += W1 * lvl * 0.5; BED[:, 1] += W2 * lvl * 0.5
# room tone (stove tick/hum bed) only while the gatehouse lights are on
room = lp(noise(N), 160) * 0.12 + sine(np.full(N, 120.0), N) * 0.004
roomOn = np.zeros(N)
for a, b in [(15.86, CU['elk']), (CU['reading'], CU['pov']), (CU['card'], CU['sw3'])]:
    roomOn = np.maximum(roomOn, np.clip(np.minimum((tt - a) / 0.15, (b - tt) / 0.08), 0, 1))
BED[:, 0] += room * roomOn; BED[:, 1] += room * roomOn
# low drone under the night, swelling slightly toward the car
def drone(t0, t1, f, g, bright=300):
    n = int((t1 - t0) * SR); t = np.arange(n) / SR
    x = saw(f, n) + saw(f * 1.005, n) + 0.5 * saw(f * 1.498, n) + 0.8 * sine(f / 2, n)
    x = lp(x, bright) * (0.8 + 0.2 * np.sin(2 * np.pi * 0.09 * t))
    fade = np.minimum(1, np.minimum(t / 3.0, (t[-1] - t) / 3.0 + 1e-9))
    add(BED, x * fade * g, t0)
drone(CU['cold'], CU['dim'] + 2, 41.2, 0.035, 260)
drone(CU['hairpin'], CU['dead'] + 1.5, 49.0, 0.03, 340)
# clicks
for c in ('click0', 'click1', 'click2'): add(BED, tally_click(), CU[c], 0.5, 0.1)
for c in ('sw1', 'sw2', 'sw3'): add(BED, switch_click(), CU[c], 0.45, 0.3)
# title: a cold sub hit
add(BED, sub_hit(2.5, 52, 26), CU['title'], 0.35)
# the car makes no engine sound: only a subliminal low pressure tone while it sits there
n = int((CU['dim'] - CU['stop']) * SR); add(BED, sine(np.full(n, 31.0), n) * np.minimum(1, np.minimum(np.arange(n) / SR / 2, (n - np.arange(n)) / SR / 1)) * 0.03, CU['stop'])
# low swell as the headlights die, cut away at 'nothing'
a, b = CU['dim0'] + 2, CU['dead'] + 1.8
n = int((b - a) * SR); t = np.arange(n) / SR; k = t / (b - a)
sw = (sine(38 + 8 * k, n) + 0.6 * lp(noise(n), 120) + 0.25 * saw(57 + 6 * k, n) * 0.3) * np.clip(k * 1.3, 0, 1) ** 2.2 * np.clip((1 - k) / 0.18, 0, 1)
add(BED, lp(sw, 300) * 0.22, a)
# dark: silence-ish beat after "to nothing" (wind only, lowered)
# final logbook reveal sting
add(BED, sting(6.0), CU['sting'], 0.32)
# ---- master ----
meter = pyln.Meter(SR)
vl = meter.integrated_loudness(np.stack([VOX, VOX], 1))
VOX *= 10 ** ((-17.0 - vl) / 20)
bl = meter.integrated_loudness(BED)
print('vox LUFS', round(vl, 1), 'bed LUFS', round(bl, 1))
BED *= 10 ** ((-33.0 - bl) / 20)        # bed sits ~16 LU under the voice
mix = BED + VOX[:, None]
fe = int(0.8 * SR); mix[-fe:] *= np.linspace(1, 0, fe)[:, None] ** 2
for _ in range(3):
    mix *= 10 ** ((-16.0 - meter.integrated_loudness(mix)) / 20)
    pk = maximum_filter1d(np.abs(mix).max(1), int(0.01 * SR))
    gr = np.minimum(1, 0.6 / np.maximum(pk, 1e-9))
    a = np.exp(-1 / (0.2 * SR)); gs = lfilter([1 - a], [1, -a], gr); gr = np.minimum(gr, gs)
    mix *= gr[:, None]
mix *= 10 ** ((-16.0 - meter.integrated_loudness(mix)) / 20)
lim = 10 ** (-2.6 / 20)
over = np.abs(resample_poly(mix, 4, 1, axis=0)).reshape(-1, 4, 2).max(axis=(1, 2))[:N]
g2 = np.minimum(1, lim / np.maximum(maximum_filter1d(over, int(0.004 * SR)), 1e-9))
a = np.exp(-1 / (0.05 * SR)); g2 = np.minimum(g2, lfilter([1 - a], [1, -a], g2)[::-1][::-1])
g2 = -maximum_filter1d(-g2, int(0.003 * SR))
mix *= g2[:, None]
tp = max(np.abs(resample_poly(mix[:, c], 4, 1)).max() for c in range(2))
mix *= min(1, lim / tp)
print('true peak dBTP', round(20 * np.log10(max(np.abs(resample_poly(mix[:, c], 4, 1)).max() for c in range(2))), 2), 'LUFS', round(meter.integrated_loudness(mix), 2))
with wave.open(out, 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(mix, -1, 1) * 32767).astype(np.int16).tobytes())

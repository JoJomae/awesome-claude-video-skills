"""Trailer score synthesised locally with numpy (no samples, no downloads)."""
import numpy as np
import wave

SR = 48000


def tvec(d):
    return np.arange(int(d * SR)) / SR


def env(n, a, r, hold=0.0):
    t = np.arange(n) / SR
    e = np.minimum(1, t / max(a, 1e-4))
    rel_start = a + hold
    e = np.where(t > rel_start, np.exp(-(t - rel_start) / max(r, 1e-4)), e)
    return e


def lp(x, cutoff):
    """one-pole low-pass (vectorised via FFT filter for speed)."""
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(len(x), 1 / SR)
    return np.fft.irfft(X / np.sqrt(1 + (f / cutoff) ** 4), len(x))


def hp(x, cutoff):
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(len(x), 1 / SR)
    return np.fft.irfft(X * (f / cutoff) ** 2 / np.sqrt(1 + (f / cutoff) ** 4), len(x))


def saw(freq, t, phase=0.0):
    p = np.cumsum(np.broadcast_to(freq, t.shape)) / SR + phase
    return 2 * (p % 1) - 1


def drone(d, f0=55.0, bright=400, seed=0):
    t = tvec(d)
    rng = np.random.default_rng(seed)
    x = sum(saw(f0 * m * (1 + 0.003 * k), t, rng.random()) for k, m in enumerate([1, 1, 1.5, 2, 0.5]))
    x = lp(x, bright)
    return x * (0.85 + 0.15 * np.sin(2 * np.pi * 0.13 * t))


def sub_hit(d=3.0, f1=70, f0=28):
    t = tvec(d)
    f = f0 + (f1 - f0) * np.exp(-t * 6)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR)
    return x * np.exp(-t * 1.4)


def braam(d=3.5, f0=55.0, seed=1):
    t = tvec(d)
    rng = np.random.default_rng(seed)
    x = sum(saw(f0 * m * (1 + rng.uniform(-0.006, 0.006)), t, rng.random()) for m in [0.5, 1, 1, 1.5, 2, 2.002, 3])
    cutoff_env = 300 + 1800 * np.exp(-t * 1.2)
    # time-varying filter approx: blend of two filtered versions
    a = lp(x, 2000)
    b = lp(x, 300)
    k = (cutoff_env - 300) / 1800
    y = a * k + b * (1 - k)
    y = np.tanh(y * 0.8)
    return y * env(len(t), 0.02, d * 0.35, 0.2) + 0.9 * sub_hit(d)


def noise_burst(d, cutoff=3000, decay=3.0, seed=2):
    rng = np.random.default_rng(seed)
    n = rng.normal(0, 1, int(d * SR))
    return lp(n, cutoff) * np.exp(-tvec(d) * decay)


def riser(d, seed=3):
    t = tvec(d)
    rng = np.random.default_rng(seed)
    n = rng.normal(0, 1, len(t))
    a = hp(n, 800) * (t / d) ** 2
    f = 200 * (8 ** (t / d))
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * (t / d) ** 2.5
    return 0.5 * a + 0.4 * s


def tick(d=0.06, f=1800):
    t = tvec(d)
    return np.sin(2 * np.pi * f * t) * np.exp(-t * 90) + 0.3 * np.random.default_rng(4).normal(0, 1, len(t)) * np.exp(-t * 200)


def heartbeat():
    t = tvec(0.5)
    b = np.sin(2 * np.pi * np.cumsum(55 * np.exp(-t * 4)) / SR) * np.exp(-t * 14)
    out = np.zeros(int(0.5 * SR))
    out += b
    k = int(0.18 * SR)
    out[k:] += 0.7 * b[:len(out) - k]
    return out


def metallic(d, f0=180, seed=5):
    t = tvec(d)
    rng = np.random.default_rng(seed)
    x = sum(np.sin(2 * np.pi * f0 * r * t + rng.random() * 6) * np.exp(-t * (0.4 + 0.3 * i)) for i, r in enumerate([1, 2.76, 5.4, 8.93, 13.3]))
    return x * env(len(t), 1.0, d)


def wail(d, f0=520, seed=6):
    """mimicry cry: pitched, wavering, formant-filtered."""
    t = tvec(d)
    vib = 1 + 0.03 * np.sin(2 * np.pi * 5.5 * t) + 0.08 * np.sin(2 * np.pi * 0.7 * t)
    gl = 1 - 0.25 * (t / d)
    x = saw(f0 * vib * gl, t)
    x = lp(hp(x, 400), 2200)
    return x * env(len(t), 0.25, d * 0.4, d * 0.3)


def hiss(d, seed=7):
    rng = np.random.default_rng(seed)
    n = rng.normal(0, 1, int(d * SR))
    return hp(lp(n, 7000), 2500) * env(int(d * SR), 0.15, d * 0.3, d * 0.2)


def clicks(d, rate=14, seed=8):
    out = np.zeros(int(d * SR))
    rng = np.random.default_rng(seed)
    t = 0.0
    while t < d - 0.05:
        c = tick(0.03, rng.uniform(900, 2400)) * rng.uniform(0.4, 1)
        i = int(t * SR)
        out[i:i + len(c)] += c[:len(out) - i]
        t += rng.exponential(1 / rate)
    return out


def groan(d, f0=48, seed=9):
    t = tvec(d)
    f = f0 * (1 + 0.15 * np.sin(np.pi * t / d))
    x = saw(f, t) + 0.5 * saw(f * 1.01, t, 0.3)
    x = lp(x, 500) * (1 - np.sin(np.pi * t / d)) + lp(x, 900) * np.sin(np.pi * t / d)
    return np.tanh(x * 1.5) * env(len(t), 0.4, d * 0.4, d * 0.3)


def build(total, cues):
    out = np.zeros(int(total * SR) + SR)

    def put(x, at, g=1.0):
        i = int(at * SR)
        j = min(len(out), i + len(x))
        out[i:j] += g * x[:j - i]

    # 1 cold open: low drone swells, card hit
    put(drone(5.0, 41.2, 260) * np.linspace(0, 1, 5 * SR) ** 1.5, 0.0, 0.25)
    put(braam(4.0, 41.2), 1.1, 0.55)
    # 2-3 space + CRT: drone bed, CRT hum and alarm beeps
    put(drone(11.0, 55, 380, 1) * env(11 * SR, 1.0, 1.5, 9.0), 5.0, 0.22)
    put(metallic(7, 220), 5.0, 0.06)
    t = tvec(4.0)
    put(np.sin(2 * np.pi * 60 * t) * 0.3 + lp(np.random.default_rng(1).normal(0, 1, len(t)), 6000) * 0.08, 12.0, 0.3)
    for k in range(4):
        b = np.sin(2 * np.pi * 980 * tvec(0.22)) * env(int(0.22 * SR), 0.005, 0.05, 0.15)
        put(b, 12.3 + k * 0.9, 0.12)
    # 4 card hit
    put(braam(3.0, 49), 16.0, 0.55)
    # 5 montage: pulse that speeds up + rising drone
    put(drone(14.0, 49, 600, 2) * np.linspace(0.6, 1.2, 14 * SR), 18.0, 0.22)
    tt = 18.0
    gap = 0.75
    while tt < 31.9:
        put(heartbeat(), tt, 0.55)
        put(tick(), tt + gap / 2, 0.12)
        tt += gap
        gap = max(0.32, gap * 0.95)
    put(noise_burst(0.6, 6000, 6), 25.05, 0.25)  # glass smash
    put(riser(3.5), 28.5, 0.35)
    # 6 card hit
    put(braam(2.5, 41.2), 32.0, 0.6)
    # 7 near-silence: thin high tone only
    t = tvec(5.0)
    put(np.sin(2 * np.pi * 3520 * t) * 0.02 * np.minimum(1, t), 34.0, 1.0)
    put(lp(np.random.default_rng(9).normal(0, 1, len(t)), 300) * 0.04, 34.0, 1.0)
    # 8 IMPACT: boom + rumble, then hard silence at 41.0
    boom = sub_hit(2.0, 90, 24) * 1.2 + noise_burst(2.0, 1800, 1.6) * 0.9 + noise_burst(2.0, 9000, 5.0) * 0.5
    boom = np.tanh(boom * 1.4)
    boom[int(1.82 * SR):] *= np.linspace(1, 0, len(boom) - int(1.82 * SR))
    put(boom, 39.0, 0.95)
    # 9 cards: two hits
    put(braam(1.6, 36.7), 42.0, 0.55)
    put(sub_hit(2.0), 43.6, 0.8)
    put(metallic(1.4, 300, 3), 43.6, 0.12)
    # 10 aftermath: eerie bed + ringing
    put(drone(5.5, 36.7, 240, 4) * env(int(5.5 * SR), 0.6, 1.0, 4.0), 45.0, 0.3)
    put(metallic(5.5, 160, 7), 45.0, 0.1)
    put(hiss(5.0), 45.0, 0.05)
    # 11 creature stings
    c = cues
    put(drone(total - c['gb'], 32.7, 300, 5), c['gb'], 0.22)
    for i, k in enumerate(['gb', 'wm', 'lw', 'hsA', 'hsB']):
        put(sub_hit(2.4, 60, 26), c[k], 0.75)
        put(noise_burst(0.5, 2500, 9, seed=20 + i), c[k], 0.25)
    put(hiss(1.0, 11), c['gb'] + 1.6, 0.22)          # glassback hiss as the head rises
    put(clicks(0.5, 30, 3), c['gb'] + 2.4, 0.2)      # tongue flick
    put(wail(1.8, 560), c['wm'] + 1.2, 0.25)         # weeping mother "cry" on the jaw split
    put(wail(1.4, 690, 7), c['wm'] + 1.6, 0.12)
    put(clicks(2.8), c['lw'] + 0.1, 0.25)            # widow clicks while she drops
    put(noise_burst(0.3, 1200, 10, 44), c['lw'] + 1.5, 0.3)  # silk snaps taut
    put(groan(2.2), c['hsA'] + 0.3, 0.5)             # stag groan
    put(riser(c['title'] - c['hsB'], 5), c['hsB'], 0.3)
    put(braam(total - c['title'], 36.7, 4), c['title'], 0.75)
    put(metallic(5.0, 110, 9), c['title'], 0.12)
    put(sub_hit(2.0, 80, 30), c['title'] + 0.6, 0.5)  # slash sting
    put(noise_burst(0.4, 8000, 12, 33), c['title'] + 0.6, 0.2)
    out = out[:int(total * SR)]
    # hard silence exactly at the impact cut
    out[int(41.0 * SR):int(42.0 * SR)] = 0
    fade = int(0.4 * SR)
    out[-fade:] *= np.linspace(1, 0, fade)
    out /= max(1e-6, np.abs(out).max()) / 0.9
    return out


def write_wav(path, total, cues):
    x = build(total, cues)
    st = np.stack([x, x], 1)
    # tiny stereo width: delay right channel by 7 ms on the bed only
    pcm = (np.clip(st, -1, 1) * 32767).astype('<i2')
    with wave.open(path, 'wb') as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())

"""Synthesised trailer score (numpy/scipy only): drones, sub hits, risers, impact, creature stings, title sting."""
import json, os, subprocess
import numpy as np
from scipy import signal

SR = 48000
RNG = np.random.default_rng(11)


def tt(d):
    return np.arange(int(d * SR)) / SR


def env_ad(n, a, d, sr=SR):
    t = np.arange(n) / sr
    return np.minimum(1, t / max(a, 1e-4)) * np.exp(-np.maximum(0, t - a) / max(d, 1e-4))


def lp(x, f, o=2):
    b, a = signal.butter(o, min(f / (SR / 2), 0.99), 'low')
    return signal.lfilter(b, a, x)


def hp(x, f, o=2):
    b, a = signal.butter(o, f / (SR / 2), 'high')
    return signal.lfilter(b, a, x)


def bp(x, f0, f1, o=2):
    b, a = signal.butter(o, [f0 / (SR / 2), min(f1 / (SR / 2), 0.99)], 'band')
    return signal.lfilter(b, a, x)


def noise(d):
    return RNG.standard_normal(int(d * SR))


_IR = None


def verb(x, wet=0.3, length=2.5):
    global _IR
    if _IR is None:
        n = int(length * SR)
        ir = RNG.standard_normal(n) * np.exp(-np.arange(n) / SR / (length / 5))
        _IR = lp(ir, 5000) / np.sqrt(np.sum(ir ** 2))
    y = signal.fftconvolve(x, _IR)[:len(x) + len(_IR) - 1]
    out = np.zeros(len(y))
    out[:len(x)] += x * (1 - wet)
    out += y * wet
    return out


class Mix:
    def __init__(self, dur):
        self.n = int(dur * SR)
        self.L = np.zeros(self.n)
        self.R = np.zeros(self.n)

    def add(self, x, t, g=1.0, pan=0.0):
        i = int(t * SR)
        if i >= self.n:
            return
        x = x[:self.n - i]
        lg, rg = g * np.sqrt(0.5 * (1 - pan)), g * np.sqrt(0.5 * (1 + pan))
        self.L[i:i + len(x)] += x * lg
        self.R[i:i + len(x)] += x * rg


def sub_hit(d=2.5, f0=62, f1=32, g=1.0):
    t = tt(d)
    f = f1 + (f0 - f1) * np.exp(-t * 6)
    ph = 2 * np.pi * np.cumsum(f) / SR
    x = np.sin(ph) * env_ad(len(t), 0.005, d / 3.5)
    x += lp(noise(d), 200) * env_ad(len(t), 0.002, 0.12) * 0.6
    return np.tanh(x * 1.5 * g)


def boom(d=3.0):
    t = tt(d)
    n = noise(d)
    body = lp(n, 900, 4) * env_ad(len(t), 0.004, 0.5) * 2.0
    crack = hp(n, 2500) * env_ad(len(t), 0.001, 0.05) * 0.8
    f = 25 + 70 * np.exp(-t * 3)
    sub = np.sin(2 * np.pi * np.cumsum(f) / SR) * env_ad(len(t), 0.003, 1.1) * 1.6
    rumble = lp(n, 120, 4) * env_ad(len(t), 0.05, 1.2) * 4
    return np.tanh((body + crack + sub + rumble) * 1.2)


def riser(d, f0=80, f1=900):
    t = tt(d)
    u = t / d
    f = f0 * (f1 / f0) ** (u ** 2)
    ph = 2 * np.pi * np.cumsum(f) / SR
    tone = (np.sin(ph) + 0.5 * np.sin(ph * 1.007 * 2) + 0.3 * np.sign(np.sin(ph * 0.5))) * 0.25
    n = noise(d)
    sweep = np.zeros_like(n)
    # filtered noise swell, cutoff rising in chunks
    for k in range(16):
        a, b = int(k * len(n) / 16), int((k + 1) * len(n) / 16)
        fc = 300 + 6000 * (k / 15) ** 2
        sweep[a:b] = bp(n, fc * 0.6, fc * 1.4)[a:b]
    return (tone + sweep * 0.6) * u ** 2.2


def drone(d, f=41.2, bright=400, wob=0.07):
    t = tt(d)
    x = np.zeros_like(t)
    for k, det in enumerate((1.0, 1.003, 0.997, 1.5, 2.0)):
        ph = 2 * np.pi * f * det * t + RNG.uniform(0, 6)
        saw = 2 * ((f * det * t + ph / (2 * np.pi)) % 1) - 1
        x += saw * (0.5 if k < 3 else 0.25)
    x = lp(x, bright, 2)
    x *= 1 + wob * np.sin(2 * np.pi * 0.13 * t)
    air = lp(hp(noise(d), 200), 900) * 0.15
    return x * 0.5 + air


def growl(d, f=55):
    t = tt(d)
    n = noise(d)
    am = 0.6 + 0.4 * np.sin(2 * np.pi * 28 * t + 3 * np.sin(2 * np.pi * 3 * t))
    x = bp(n, f * 2, f * 9) * am * 3
    x += np.sin(2 * np.pi * f * t) * 0.4
    e = np.minimum(1, t / 0.6) * np.minimum(1, (d - t) / 0.8)
    return np.tanh(x * e * 1.5)


def wail(d, f=640):
    """eerie child-like cry: gliding tone with vibrato and a nasal harmonic"""
    t = tt(d)
    fm = f * (1 + 0.25 * np.sin(np.pi * np.minimum(1, t / d) * 1.0)) * (1 + 0.012 * np.sin(2 * np.pi * 5.5 * t))
    ph = 2 * np.pi * np.cumsum(fm) / SR
    x = np.sin(ph) + 0.35 * np.sin(2 * ph) + 0.2 * np.sin(3 * ph + 1)
    x = bp(x, 400, 3200)
    e = np.minimum(1, t / 0.35) * np.clip((d - t) / 0.9, 0, 1)
    return x * e * 0.5


def throb(d, rate=1.0, f=48):
    t = tt(d)
    e = np.sin(np.pi * np.clip(t / d, 0, 1)) ** 2
    return np.sin(2 * np.pi * f * t) * e * (0.6 + 0.4 * np.sin(2 * np.pi * rate * t)) + lp(noise(d), 300) * e * 0.2


def shimmer(d, base=1760):
    t = tt(d)
    x = np.zeros_like(t)
    for k, r in enumerate((1, 1.059, 1.5, 2.12)):
        x += np.sin(2 * np.pi * base * r * t + k) * (0.5 + 0.5 * np.sin(2 * np.pi * (0.7 + k * 0.3) * t))
    e = np.minimum(1, t / 0.5) * np.clip((d - t) / 0.5, 0, 1)
    return x * e * 0.08


def bellow(d, f=92):
    t = tt(d)
    fm = f * (1.15 - 0.3 * t / d)
    ph = 2 * np.pi * np.cumsum(fm) / SR
    x = np.sign(np.sin(ph)) * 0.4 + np.sin(2 * ph) * 0.3
    x = lp(x, 700) + bp(noise(d), 300, 1200) * 0.3
    e = np.minimum(1, t / 0.4) * np.clip((d - t) / 0.7, 0, 1)
    return np.tanh(x * e * 2) * 0.7


def glass(d=1.0):
    t = tt(d)
    x = hp(noise(d), 3000) * env_ad(len(t), 0.001, 0.08) * 1.2
    for _ in range(30):
        t0 = RNG.uniform(0, 0.6)
        f = RNG.uniform(2500, 7000)
        i = int(t0 * SR)
        m = len(t) - i
        x[i:] += np.sin(2 * np.pi * f * t[:m]) * env_ad(m, 0.001, RNG.uniform(0.03, 0.15)) * RNG.uniform(0.1, 0.35)
    return x


def crackle(d, density=40):
    x = np.zeros(int(d * SR))
    for _ in range(int(density * d)):
        i = RNG.integers(0, len(x) - 2000)
        n = RNG.integers(200, 1500)
        x[i:i + n] += hp(RNG.standard_normal(n), 1500) * env_ad(n, 0.0005, 0.006) * RNG.uniform(0.2, 0.8)
    return x


def heartbeat(t0, t1, mix, g=1.0):
    """pulses accelerating through the montage"""
    t = t0
    period = 0.75
    while t < t1:
        mix.add(sub_hit(0.5, 70, 40, 0.8), t, g * 0.6)
        mix.add(sub_hit(0.4, 60, 38, 0.6), t + period * 0.28, g * 0.35)
        t += period
        period = max(0.33, period * 0.93)


def tone_sting(d, freqs, g=0.3):
    t = tt(d)
    x = np.zeros_like(t)
    for f in freqs:
        x += np.sin(2 * np.pi * f * t) + 0.3 * np.sin(2 * np.pi * f * 2.01 * t)
    return x * env_ad(len(t), 0.01, d / 3) * g


def build(path, shots, total):
    starts = {}
    acc = 0.0
    for name, d, _ in shots:
        starts[name] = (acc, d)
        acc += round(d * 30) / 30
    S = lambda n: starts[n][0]
    D = lambda n: starts[n][1]
    m = Mix(total + 0.01)

    # cold open: low drone after a beat of black, swell into card
    m.add(drone(4.6, 41.2, 260), 0.4, 0.55)
    m.add(sub_hit(3.0), 1.0, 0.9)
    # space: drone + meteor rumble rising
    m.add(drone(D('space') + 0.3, 41.2, 420), S('space') - 0.3, 0.6)
    r = lp(noise(D('space')), 160, 3) * np.linspace(0.2, 1.0, int(D('space') * SR)) * 1.6
    m.add(r, S('space'), 0.7)
    m.add(shimmer(D('space'), 880), S('space'), 0.6)
    # CRT: mains hum + broadcast tone
    hum = np.sin(2 * np.pi * 60 * tt(D('crt'))) * 0.15 + hp(noise(D('crt')), 4000) * 0.03
    m.add(hum, S('crt'), 0.8)
    for k in range(3):
        m.add(tone_sting(0.5, [853, 960], 0.25) * (tt(0.5) < 0.4), S('crt') + 0.3 + k * 1.3, 0.35)
    m.add(drone(D('crt'), 43.65, 300), S('crt'), 0.45)
    # card 2 hit
    m.add(sub_hit(2.5, 70, 30), S('card2'), 1.0)
    m.add(verb(tone_sting(1.6, [110, 116.5], 0.3), 0.4), S('card2'), 0.6)
    # montage: driving pulse, accelerating, riser into card 3
    mont0, mont1 = S('street'), S('card3')
    m.add(drone(mont1 - mont0, 46.25, 700, 0.12), mont0, 0.55)
    heartbeat(mont0, mont1, m, 1.0)
    m.add(riser(mont1 - S('rooftop')), S('rooftop'), 0.55)
    m.add(glass(1.2), S('looter') + 0.55, 0.9, -0.3)
    m.add(sub_hit(0.8, 80, 40), S('looter') + 0.55, 0.6)
    alarm = np.sin(2 * np.pi * np.cumsum(900 + 300 * np.sign(np.sin(2 * np.pi * 2 * tt(D('lootrun') + 0.5)))) / SR) * 0.1
    m.add(alarm, S('looter') + 0.7, 0.5, 0.4)
    m.add(lp(noise(D('crowd') + D('scream')), 2500) * 0.25, S('scream'), 0.4)
    m.add(wail(1.1, 900) * 0.6, S('scream') + 0.1, 0.5)
    # card 3: hit, then everything drops away
    m.add(sub_hit(2.4, 75, 28), S('card3'), 1.0)
    m.add(verb(tone_sting(2.0, [98, 103.8, 146.8], 0.25), 0.5), S('card3'), 0.6)
    # watchers: near silence, only a thin cold wind
    w = bp(noise(D('watchers')), 300, 900) * 0.05 * np.minimum(1, tt(D('watchers')) / 1.0)
    m.add(w, S('watchers'), 0.6)
    # IMPACT
    hit_t = S('impact') + 0.12
    m.add(boom(D('impact') - 0.92), hit_t, 1.0)
    m.add(verb(boom(1.0), 0.6)[:int((D('impact') - 0.92) * SR)], hit_t, 0.5)
    # (hard silence for the cut to black is enforced below)
    # cards 4
    m.add(sub_hit(2.0, 60, 30), S('card4'), 0.8)
    m.add(sub_hit(3.0, 75, 26), S('card4') + D('card4') / 2, 1.1)
    m.add(verb(tone_sting(2.5, [73.4, 77.8, 110], 0.3), 0.5), S('card4') + D('card4') / 2, 0.7)
    # aftermath + macro: wind, glassy high drone, crackles
    aft0 = S('aftermath')
    d_aft = S('glassback') - aft0
    wind = bp(noise(d_aft), 250, 1400) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.3 * tt(d_aft))) * 0.25
    m.add(wind, aft0, 0.7)
    m.add(shimmer(d_aft, 1320), aft0, 1.0)
    m.add(drone(d_aft, 36.7, 250), aft0, 0.5)
    m.add(crackle(D('macro'), 60), S('macro'), 0.5)
    # creature cameos: low pulse bed + one sting each, synced with the action
    cre0 = S('glassback')
    d_cre = S('title') - cre0
    m.add(drone(d_cre, 36.7, 350, 0.1), cre0, 0.6)
    m.add(growl(2.2, 48), S('glassback') + 0.6, 0.7, -0.2)
    m.add(sub_hit(1.5, 65, 30), S('glassback'), 0.6)
    m.add(wail(2.0, 620), S('mother') + 0.7, 0.8, -0.1)
    m.add(growl(1.6, 70) * 0.5, S('mother') + 0.9, 0.5)
    m.add(sub_hit(1.5, 65, 30), S('mother'), 0.6)
    m.add(throb(D('widow'), 0.5, 44), S('widow'), 0.9)
    m.add(shimmer(D('widow'), 2093), S('widow'), 1.2)
    m.add(sub_hit(1.5, 65, 30), S('widow'), 0.6)
    m.add(bellow(2.0, 88), S('stag') + 0.8, 0.6, 0.2)
    m.add(crackle(1.5, 30), S('stag') + 0.8, 0.4)
    m.add(sub_hit(1.5, 65, 30), S('stag'), 0.6)
    m.add(riser(1.0, 60, 400) * 0.6, S('title') - 1.0, 0.6)
    # title: slash hit + dissonant sting ringing out to the end
    tt0 = S('title') + 0.35
    m.add(sub_hit(3.5, 80, 26), tt0, 1.2)
    m.add(boom(1.2) * 0.4, tt0, 0.6)
    m.add(verb(tone_sting(D('title'), [55, 58.3, 82.4, 110, 116.5], 0.22), 0.5), tt0, 0.9)
    m.add(shimmer(D('title') - 0.4, 1760), tt0, 0.8)

    L, R = m.L, m.R
    # silence: hard cut to black after the impact
    a, b = int((S('impact') + D('impact') - 0.8) * SR), int(S('card4') * SR)
    L[a:b] = 0; R[a:b] = 0
    fade = int(0.04 * SR)
    L[a - fade:a] *= np.linspace(1, 0, fade); R[a - fade:a] *= np.linspace(1, 0, fade)
    # end: short fade on the last 0.6 s so the audio ends with the picture
    e = int(0.6 * SR)
    L[-e:] *= np.linspace(1, 0, e) ** 2; R[-e:] *= np.linspace(1, 0, e) ** 2
    st = np.stack([L, R], 1)
    st /= max(1e-6, np.abs(st).max()) / 0.9
    raw = path.replace('.wav', '_raw.wav')
    from scipy.io import wavfile
    wavfile.write(raw, SR, (st * 32767).astype(np.int16))
    # two-pass loudnorm to -14 LUFS
    r = subprocess.run(['ffmpeg', '-hide_banner', '-i', raw, '-af', 'loudnorm=I=-14:TP=-2:LRA=11:print_format=json', '-f', 'null', '-'],
                       capture_output=True, text=True)
    js = r.stderr[r.stderr.rfind('{'):r.stderr.rfind('}') + 1]
    ms = json.loads(js)
    af = (f"loudnorm=I=-14:TP=-2:LRA=11:measured_I={ms['input_i']}:measured_TP={ms['input_tp']}:measured_LRA={ms['input_lra']}:"
          f"measured_thresh={ms['input_thresh']}:offset={ms['target_offset']}:linear=true,"
          # true-peak safety: limit at -2 dBFS on a 4x oversampled signal (the impact boom was the culprit in v1)
          f"aresample=192000,alimiter=limit=0.70:attack=1:release=60:level=disabled,aresample=48000")
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', raw, '-af', af, '-ar', '48000', path], check=True)
    print('audio ->', path, 'input I', ms['input_i'])

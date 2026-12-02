#!/usr/bin/env python3
"""Synthesised trailer score (numpy/scipy only, no samples):
drones, Braams-style horn hits, risers, montage pulse, sub boom, silence before
impact, creature stings and a final sting. Hits are keyed to shot starts in
shots.json. Output is 2-pass loudness-normalised to -14 LUFS.
usage: audio.py out.wav total_seconds"""
import sys, os, json, subprocess, re
import numpy as np
from scipy import signal
from scipy.io import wavfile

SR = 48000
HERE = os.path.dirname(os.path.abspath(__file__))
rng = np.random.default_rng(42)


def starts():
    d = json.load(open(os.path.join(HERE, 'shots.json')))['shots']
    t, out = 0.0, {}
    for s in d:
        out[s['id']] = t
        t += s['dur']
    return out, t


def tt(n):
    return np.arange(n) / SR


def lp(x, fc, order=2):
    return signal.sosfilt(signal.butter(order, fc, 'low', fs=SR, output='sos'), x)


def hp(x, fc, order=2):
    return signal.sosfilt(signal.butter(order, fc, 'high', fs=SR, output='sos'), x)


def bp(x, lo, hi, order=2):
    return signal.sosfilt(signal.butter(order, [lo, hi], 'band', fs=SR, output='sos'), x)


def saw(ph):
    return 2 * (ph % 1.0) - 1


def env_adsr(n, a, d_tau):
    t = tt(n)
    e = np.minimum(1, t / max(a, 1e-4)) * np.exp(-np.maximum(0, t - a) / d_tau)
    return e


class Mix:
    def __init__(self, dur):
        self.n = int(dur * SR) + SR
        self.L = np.zeros(self.n)
        self.R = np.zeros(self.n)
        self.send = np.zeros(self.n)

    def add(self, t0, x, g=1.0, pan=0.0, rev=0.3):
        i = int(t0 * SR)
        if i >= self.n:
            return
        x = x[:self.n - i]
        if x.ndim == 1:
            l, r = x * (1 - pan) ** 0.5, x * (1 + pan) ** 0.5
        else:
            l, r = x[0], x[1]
        self.L[i:i + len(l)] += l * g
        self.R[i:i + len(r)] += r * g
        self.send[i:i + len(l)] += (l + r) * 0.5 * g * rev


def braam(f=49.0, dur=3.5, bright=1.0):
    n = int(dur * SR)
    t = tt(n)
    x = np.zeros(n)
    for k, (m, det) in enumerate([(1, 0), (1, 0.3), (2, -0.2), (3, 0.15), (1.5, 0.1), (0.5, 0)]):
        x += saw((f * m + det) * t + rng.random()) * (1.0 / (1 + k * 0.4))
    # filter sweep: opens fast then closes (the horn "blat")
    fc_env = 120 + 2600 * bright * np.exp(-t / 0.5) + 300 * np.exp(-t / 2.0)
    y = np.zeros(n)
    blk = 1024
    zi = None
    for i in range(0, n, blk):
        fc = float(fc_env[i])
        sos = signal.butter(2, min(fc, 15000), 'low', fs=SR, output='sos')
        if zi is None:
            zi = np.zeros((sos.shape[0], 2))
        y[i:i + blk], zi = signal.sosfilt(sos, x[i:i + blk], zi=zi)
    y = np.tanh(y * 2.2)
    y *= env_adsr(n, 0.04, dur * 0.45)
    y += np.sin(2 * np.pi * f * t) * env_adsr(n, 0.02, dur * 0.5) * 0.8
    return y


def sub_boom(dur=4.0, f0=90, f1=28):
    n = int(dur * SR)
    t = tt(n)
    fr = f1 + (f0 - f1) * np.exp(-t / 0.35)
    ph = np.cumsum(fr) / SR
    x = np.sin(2 * np.pi * ph) * np.exp(-t / 1.4)
    noise = lp(rng.normal(0, 1, n), 900) * np.exp(-t / 0.5) * 0.8
    crack = hp(rng.normal(0, 1, n), 2000) * np.exp(-t / 0.08) * 0.6
    return np.tanh((x * 1.4 + noise + crack) * 1.2)


def thud(f0=110, f1=45, tau=0.35, dur=1.2):
    n = int(dur * SR)
    t = tt(n)
    fr = f1 + (f0 - f1) * np.exp(-t / 0.05)
    x = np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-t / tau)
    x += lp(rng.normal(0, 1, n), 1500) * np.exp(-t / 0.02) * 0.5
    return x


def drone(dur, f=41.2, bright=300, wob=0.07):
    n = int(dur * SR)
    t = tt(n)
    x = np.zeros(n)
    for m, det in [(1, 0), (1, 0.21), (2, -0.13), (1.5, 0.08), (3, 0.05)]:
        x += saw((f * m + det) * t + rng.random()) / m
    x = lp(x, bright, 2)
    x *= 1 + 0.35 * np.sin(2 * np.pi * wob * t)
    fade = np.minimum(1, np.minimum(t / 1.5, (dur - t) / 1.5))
    return x * np.clip(fade, 0, 1) * 0.5


def riser(dur, f0=200, f1=2400):
    n = int(dur * SR)
    t = tt(n)
    p = t / dur
    noise = rng.normal(0, 1, n)
    y = np.zeros(n)
    blk = 2048
    for i in range(0, n, blk):
        c = f0 + (f1 - f0) * p[i] ** 2
        y[i:i + blk] = bp(noise[i:i + blk], c * 0.7, c * 1.3, 1)
    tone = saw(np.cumsum(60 + 400 * p ** 2) / SR) * 0.3
    return (y * 1.8 + lp(tone, 1500)) * p ** 2.2


def shimmer(dur, f=880):
    n = int(dur * SR)
    t = tt(n)
    x = sum(np.sin(2 * np.pi * f * r * t + rng.random() * 6) / (i + 1) for i, r in enumerate([1, 2.76, 5.4, 8.93]))
    return x * env_adsr(n, 0.005, 0.9)


def static(dur):
    n = int(dur * SR)
    x = bp(rng.normal(0, 1, n), 1500, 6000) * 0.25
    t = tt(n)
    x *= 0.6 + 0.4 * (np.sin(2 * np.pi * 7 * t) > 0)
    return x


def beep(dur=0.18, f=1000):
    n = int(dur * SR)
    t = tt(n)
    return np.sign(np.sin(2 * np.pi * f * t)) * 0.15 * np.minimum(1, (dur - t) / 0.01)


def reverb(x, secs=2.2):
    n = int(secs * SR)
    t = tt(n)
    ir = rng.normal(0, 1, (2, n)) * np.exp(-t / (secs / 5))
    ir[:, :int(0.01 * SR)] *= np.linspace(0, 1, int(0.01 * SR))
    ir = lp(ir, 5000)
    return np.stack([signal.fftconvolve(x, ir[0])[:len(x)], signal.fftconvolve(x, ir[1])[:len(x)]]) * 0.08


def main(out, total):
    S, T = starts()
    total = float(total)
    M = Mix(total)
    s = lambda k: S[k]
    # 1. cold open: low drone, card braam
    M.add(0.0, drone(17.0, 36.7, 220), 0.35)
    M.add(s('01_cold_open') + 0.6, braam(43.65, 4.0, 0.8), 0.55)
    # 2. space: swell + shimmer as meteor drifts
    M.add(s('02_space'), drone(7.5, 55, 500, 0.15), 0.25, rev=0.5)
    M.add(s('02_space') + 0.2, shimmer(3.0, 660), 0.08, pan=-0.4, rev=0.8)
    # 3. CRT: static, beeps (diegetic)
    M.add(s('03_crt'), static(4.0), 0.5, pan=0.3)
    for k in range(4):
        M.add(s('03_crt') + 0.3 + k * 0.9, beep(), 0.6, pan=0.3)
    M.add(s('03_crt') + 2.5, riser(1.5, 150, 1200), 0.35)
    # 4. NOBODY CAN STOP IT
    M.add(s('04_card'), braam(41.2, 3.5), 0.8)
    M.add(s('04_card'), sub_boom(2.5, 70, 30), 0.5)
    # 5. panic montage: tension drone + accelerating pulse, hits on each cut
    m0, m1 = s('05_street'), s('13_card')
    md = drone(m1 - m0 + 0.2, 49, 700, 0.5)
    M.add(m0, md * np.linspace(0.3, 1.1, len(md)) ** 1.5, 0.4)
    t = m0
    gap = 0.75
    while t < m1 - 0.05:
        M.add(t, thud(120, 50, 0.18, 0.6), 0.3 + 0.35 * (t - m0) / (m1 - m0))
        M.add(t + gap / 2, thud(180, 90, 0.05, 0.2), 0.18)
        t += gap
        gap = max(0.2, gap * 0.93)
    for k in ['06_rooftop', '07_looter', '08_scavenger', '09_cl_sweep', '10_cl_scream', '11_cl_hug', '12_cl_crowd']:
        M.add(s(k), thud(90, 40, 0.3, 1.0), 0.45)
    M.add(s('07_looter') + 0.55, hp(rng.normal(0, 1, SR // 2), 3000) * env_adsr(SR // 2, 0.002, 0.12), 0.5, pan=0.2)  # glass
    for j in range(7):  # tins clattering into the bag
        nn = int(0.25 * SR)
        M.add(s('09_cl_sweep') + 0.25 + j * 0.07, bp(rng.normal(0, 1, nn), 1800, 6000) * env_adsr(nn, 0.001, 0.05), 0.35, pan=-0.3)
    M.add(s('09_cl_sweep') - 1.2, riser(m1 - s('09_cl_sweep') + 1.2, 150, 3500), 0.55)
    # 6. HOW WILL YOU SPEND THE END?
    M.add(m1, braam(36.7, 4.0), 0.9)
    M.add(m1, sub_boom(3.0, 80, 30), 0.6)
    # 7. watchers: high trembling tone that thins out into silence
    w0 = s('14_watchers')
    x = drone(3.0, 110, 900, 4.0)
    M.add(w0, x, 0.35, rev=0.6)
    M.add(w0 + 0.3, shimmer(2.0, 1320), 0.05, rev=0.9)
    # (silence from ~w0+3 until impact; only a faint wind)
    wind = lp(rng.normal(0, 1, int(2.2 * SR)), 300) * np.linspace(0, 1, int(2.2 * SR)) ** 2 * 0.25
    M.add(w0 + 2.8, wind, 0.4, rev=0.0)
    # 8. IMPACT
    i0 = s('15_impact')
    M.add(i0, sub_boom(4.0, 100, 24), 2.0, rev=0.6)
    M.add(i0, braam(32.7, 3.0, 1.3), 0.9)
    M.add(i0 + 0.05, lp(rng.normal(0, 1, 2 * SR), 2500) * np.exp(-tt(2 * SR) / 0.9), 0.7, rev=0.5)
    cut = i0 + 1.9  # cut to black -> hard silence
    # 9. cards
    M.add(s('16_card'), thud(70, 35, 0.6, 1.5), 0.7)
    M.add(s('17_card'), braam(41.2, 3.5, 1.1), 0.9)
    M.add(s('17_card'), sub_boom(2.5, 70, 28), 0.6)
    # 10. aftermath: eerie mutated drone, wet crackles on macros
    a0 = s('18_crater')
    M.add(a0, drone(s('27_title') - a0 + 0.5, 46.25, 400, 0.3), 0.3)
    M.add(a0, shimmer(2.5, 990), 0.05, rev=0.9)
    for k in ['19_macro_plate', '20_macro_fung', '21_macro_abd', '22_macro_ant']:
        n = int(0.5 * SR)
        cr = hp(rng.normal(0, 1, n), 1500) * (rng.random(n) > 0.985) * 3
        M.add(s(k), cr * np.exp(-tt(n) / 0.3), 0.35, pan=rng.uniform(-0.5, 0.5))
    # 11. creature cameos: low hit + dissonant cluster per reveal, growing
    for j, k in enumerate(['23_glassback', '24_mother', '25_widow', '26_stag']):
        M.add(s(k), thud(80, 32, 0.6, 2.0), 0.7 + 0.08 * j)
        M.add(s(k), braam([61.7, 58.3, 55.0, 51.9][j], 2.6, 0.5 + 0.15 * j), 0.45 + 0.08 * j)
    # mother's cry: a pitched, child-like wail when the jaw splits
    c0 = s('24_mother') + 1.0
    n = int(1.6 * SR)
    tq = tt(n)
    fr = 520 + 180 * np.sin(np.pi * tq / 1.6) - 120 * tq
    cry = np.sin(2 * np.pi * np.cumsum(fr * (1 + 0.01 * np.sin(2 * np.pi * 6 * tq))) / SR)
    cry = bp(np.tanh(cry * 2), 400, 2500) * np.sin(np.pi * tq / 1.6) ** 2
    M.add(c0, cry, 0.12, rev=0.9)
    M.add(s('26_stag') + 2.0, riser(1.0, 300, 4000), 0.5)
    # 12. title: biggest braam + sub, tagline hit, final sting
    t0 = s('27_title')
    M.add(t0 + 0.3, braam(32.7, 5.0, 1.4), 1.0)
    M.add(t0 + 0.3, braam(49.0, 4.5, 1.0), 0.5)
    M.add(t0 + 0.3, sub_boom(4.5, 90, 26), 1.0)
    M.add(t0 + 1.8, thud(70, 35, 0.5, 1.5), 0.6)
    M.add(t0 + 4.1, shimmer(1.6, 1760), 0.15, rev=1.0)
    M.add(t0 + 4.1, thud(140, 40, 0.4, 1.5), 0.7)
    # build
    send = M.send
    rv = reverb(send)
    L = M.L + rv[0]
    R = M.R + rv[1]
    st = np.stack([L, R])
    # hard silences: the gap before impact and the cut to black
    tline = tt(st.shape[1])
    gate = np.ones_like(tline)
    sil0 = w0 + 3.0
    gate *= np.where((tline > sil0) & (tline < i0), 0.25, 1.0)
    gate *= np.where((tline >= cut) & (tline < s('16_card')), 0.0, 1.0)
    gate = lp(gate, 40, 1)
    st *= gate
    st = st[:, :int(total * SR)]
    fade = np.ones(st.shape[1])
    nf = int(0.6 * SR)
    fade[-nf:] = np.linspace(1, 0, nf) ** 1.5
    st *= fade
    st = hp(st, 22)
    st /= np.abs(st).max() + 1e-9
    raw = out + '.raw.wav'
    wavfile.write(raw, SR, (st.T * 0.9).astype(np.float32))
    # 2-pass loudnorm to -14 LUFS
    r = subprocess.run(['ffmpeg', '-hide_banner', '-i', raw, '-af', 'loudnorm=I=-14:TP=-2.0:LRA=11:print_format=json',
                        '-f', 'null', '-'], capture_output=True, text=True)
    js = json.loads(re.search(r'\{[^{}]*\}', r.stderr[r.stderr.rfind('{') - 2:], re.S).group(0))
    af = ('loudnorm=I=-14:TP=-2.0:LRA=11:measured_I={input_i}:measured_TP={input_tp}:measured_LRA={input_lra}:'
          'measured_thresh={input_thresh}:offset={target_offset}:linear=true').format(**js)
    subprocess.check_call(['ffmpeg', '-loglevel', 'error', '-y', '-i', raw, '-af', af, '-ar', str(SR), out])
    print('score', out, js['input_i'], '->', -14)


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])

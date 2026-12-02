#!/usr/bin/env python3
"""CHIMERA render entry point.

  python3 render.py --version N     full pipeline: frames, score, encode -> submissions/chimera_vN.mp4,
                                    then compare sheets + critique.py self-check (exit 1 if inspector fails)
  python3 render.py --stills        one still per shot -> /tmp/afterfall-chimera/stills/ + contact sheet
  python3 render.py --only 23_glassback [--at 1.5]   preview a single shot (mp4 or still)

Shots are driven by shots.json (renderer per shot). Frames are composited in
numpy/OpenCV, encoded in 2 parallel chunks, then an ffmpeg filter-graph pass
does grade, vignette, film grain, faststart and muxes the synthesised score.
"""
import os, sys, json, time, argparse, subprocess
import numpy as np
import cv2

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from lib.common import W, H, FPS, paper, tu8
from lib import shots_v3 as S

TMP = '/tmp/afterfall-chimera'
SUB = os.path.abspath(os.path.join(HERE, '..', '..', 'submissions'))


def load():
    d = json.load(open(os.path.join(HERE, 'shots.json')))['shots']
    t = 0.0
    for s in d:
        s['start'] = round(t, 4)
        t += s['dur']
    return d, round(t, 4)


def render_shot(s, lt):
    return S.REGISTRY[s['r']](lt, s['dur'], **s.get('p', {}))


def lift(f, k):
    """Midtone lift with a finite slope at black: blacks stay deep, mids come up."""
    f = np.clip(f, 0, 1)
    return f * (1 + k) / (1 + k * f)


def calibrate(shots, default=64.0):
    """Per-shot exposure: solve the lift k so the shot's mean (as the Inspector measures it) hits its target."""
    pap = paper()
    for s in shots:
        s['k'] = 0.0
        if s.get('target') is None and s['r'] in ('impact', 'black'):
            continue
        T = s.get('target', default) / 255.0
        smp = []
        for fr in (0.3, 0.55, 0.8):
            f = np.clip(render_shot(s, s['dur'] * fr), 0, 1)
            smp.append(cv2.resize(f, (160, 90), interpolation=cv2.INTER_AREA) * cv2.resize(pap, (160, 90))[..., None])
        smp = np.stack(smp)
        lo, hi = -0.6, 14.0
        for _ in range(30):
            mid = (lo + hi) / 2
            if (lift(smp, mid)).mean() < T:
                lo = mid
            else:
                hi = mid
        s['k'] = round(lo, 3)
    return shots


def frame(shots, t):
    i = 0
    for j, s in enumerate(shots):
        if t >= s['start'] - 1e-6:
            i = j
    s = shots[i]
    lt = t - s['start']
    f = lift(render_shot(s, lt), s.get('k', 0))
    d = s.get('dissolve', 0)
    if d and lt < d and i > 0:
        p = shots[i - 1]
        g = lift(render_shot(p, p['dur'] + lt), p.get('k', 0))
        a = lt / d
        f = g * (1 - a) + f * a
    # paper grain + sparse dark specks on every frame
    f = f * paper()
    return tu8(f)


def chunk(args):
    shots, n0, n1, out = args
    cv2.setNumThreads(1)
    p = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}',
                          '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'ultrafast', '-crf', '10',
                          '-threads', '1', '-pix_fmt', 'yuv444p', out], stdin=subprocess.PIPE)
    for n in range(n0, n1):
        p.stdin.write(frame(shots, n / FPS).tobytes())
    p.stdin.close()
    p.wait()
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--stills', action='store_true')
    ap.add_argument('--only')
    ap.add_argument('--at', type=float)
    ap.add_argument('--version', default='1')
    ap.add_argument('--workers', type=int, default=2)
    a = ap.parse_args()
    shots, total = load()
    os.makedirs(TMP, exist_ok=True)
    calibrate(shots)
    print('exposure k:', {x['id']: x['k'] for x in shots})
    if a.stills:
        os.makedirs(TMP + '/stills', exist_ok=True)
        for s in shots:
            for frac in (0.15, 0.6, 0.95):
                t = s['start'] + s['dur'] * frac
                cv2.imwrite(f"{TMP}/stills/{s['id']}_{int(frac*100):02d}.jpg", cv2.cvtColor(frame(shots, t), cv2.COLOR_RGB2BGR))
        print('stills done')
        return
    if a.only:
        s = [x for x in shots if x['id'] == a.only][0]
        if a.at is not None:
            img = frame(shots, s['start'] + a.at)
            cv2.imwrite(f"{TMP}/only.jpg", cv2.cvtColor(img, cv2.COLOR_RGB2BGR))
        else:
            n0, n1 = int(round(s['start'] * FPS)), int(round((s['start'] + s['dur']) * FPS))
            chunk((shots, n0, n1, f"{TMP}/only.mp4"))
        return
    t0 = time.time()
    nf = int(round(total * FPS))
    k = a.workers
    from multiprocessing import Pool
    bounds = [int(nf * i / k) for i in range(k + 1)]
    jobs = [(shots, bounds[i], bounds[i + 1], f'{TMP}/chunk{i}.mp4') for i in range(k)]
    with Pool(k) as pool:
        outs = pool.map(chunk, jobs)
    print(f'frames done in {time.time() - t0:.0f}s')
    with open(f'{TMP}/chunks.txt', 'w') as fh:
        for o in outs:
            fh.write(f"file '{o}'\n")
    # score
    subprocess.check_call([sys.executable, os.path.join(HERE, 'audio.py'), f'{TMP}/score.wav', str(total)])
    os.makedirs(SUB, exist_ok=True)
    out = os.path.join(SUB, f'chimera_v{a.version}.mp4')
    # post: grade + vignette + temporal film grain (ffmpeg filter graph)
    vf = ('eq=contrast=1.04:saturation=0.95,'
          'colorbalance=bs=0.03:bm=0.015:rh=0.01,'
          'vignette=angle=PI/7,'
          'noise=c0s=5:c0f=t+u,'
          'format=yuv420p')
    subprocess.check_call(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', f'{TMP}/chunks.txt',
                           '-i', f'{TMP}/score.wav', '-vf', vf, '-c:v', 'libx264', '-preset', 'slow', '-crf', '23',
                           '-maxrate', '1050k', '-bufsize', '2100k', '-threads', '2',
                           '-r', str(FPS), '-c:a', 'aac', '-b:a', '128k', '-ar', '48000', '-movflags', '+faststart',
                           '-t', str(total), out])
    print('wrote', out, f'{time.time() - t0:.0f}s')
    # rig-vs-sheet comparison sheets (checking aid only)
    subprocess.call([sys.executable, os.path.join(HERE, 'compare.py'), f'{TMP}/compare'])
    # self-check with the Critic's own toolkit; fail the build if the Inspector fails
    critic = os.path.abspath(os.path.join(HERE, '..', '..', '..', 'critic', 'critique.py'))
    sc = f'{TMP}/selfcheck_v{a.version}'
    subprocess.call([sys.executable, critic, out, '--out', sc])
    st = json.load(open(os.path.join(sc, 'stats.json')))
    print('inspector_pass:', st['inspector_pass'], 'mean_brightness:', st['mean_brightness'],
          'true_peak:', st['true_peak_dbfs'], 'size_mb:', st['size_mb'])
    if not st['inspector_pass']:
        print('INSPECTOR FAILED:', {k: v for k, v in st['inspector_checks'].items() if not v})
        sys.exit(1)


if __name__ == '__main__':
    main()

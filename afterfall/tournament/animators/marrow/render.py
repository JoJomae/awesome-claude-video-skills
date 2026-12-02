#!/usr/bin/env python3
"""MARROW render entry point.

  python3 render.py            # full render -> submissions/marrow_v<N>.mp4
  python3 render.py stills     # one still per shot (+ contact sheet) in /tmp/afterfall-marrow/stills
  python3 render.py shot NAME  # re-render one shot segment only
"""
import os, sys, subprocess, time
from multiprocessing import Pool

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, 'lib'))
os.environ.setdefault('OMP_NUM_THREADS', '1')
import numpy as np
import cv2
cv2.setNumThreads(1)
from PIL import Image
from engine import FPS, W, H
import shots, audio

VERSION = os.environ.get('MARROW_V', '1')
TMP = '/tmp/afterfall-marrow'
SEG = os.path.join(TMP, 'seg')
OUT = os.path.abspath(os.path.join(HERE, '..', '..', 'submissions', f'marrow_v{VERSION}.mp4'))


def nframes(d):
    return int(round(d * FPS))


def render_shot(i):
    name, dur, fn = shots.SHOTS[i]
    n = nframes(dur)
    path = os.path.join(SEG, f'{i:02d}_{name}.mp4')
    p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS),
                          '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '12', '-pix_fmt', 'yuv420p', '-threads', '1', path],
                         stdin=subprocess.PIPE)
    t0 = time.time()
    for f in range(n):
        frame = fn(f / FPS, dur)
        p.stdin.write(np.ascontiguousarray(frame).tobytes())
    p.stdin.close()
    p.wait()
    print(f'  {name:10s} {n:4d} frames {time.time() - t0:5.1f}s', flush=True)
    return path


def stills(names=None, per=1):
    d = os.path.join(TMP, 'stills')
    os.makedirs(d, exist_ok=True)
    ims = []
    for i, (name, dur, fn) in enumerate(shots.SHOTS):
        if names and name not in names:
            continue
        for k in range(per):
            t = dur * (k + 0.5) / per if per > 1 else dur * 0.75
            im = Image.fromarray(fn(t, dur))
            im.save(os.path.join(d, f'{i:02d}_{name}_{k}.png'))
            ims.append(im.resize((640, 360)))
    cols = 4
    rows = (len(ims) + cols - 1) // cols
    sheet = Image.new('RGB', (640 * cols, 360 * rows))
    for j, im in enumerate(ims):
        sheet.paste(im, ((j % cols) * 640, (j // cols) * 360))
    sheet.save(os.path.join(d, 'contact.png'))
    print('stills ->', d)


def main():
    os.makedirs(SEG, exist_ok=True)
    total = sum(nframes(d) for _, d, _ in shots.SHOTS) / FPS
    print(f'total {total:.2f}s, {len(shots.SHOTS)} shots')
    t0 = time.time()
    idx = list(range(len(shots.SHOTS)))
    # biggest shots first for better packing on 2 workers
    idx.sort(key=lambda i: -shots.SHOTS[i][1])
    with Pool(2) as pool:
        pool.map(render_shot, idx, chunksize=1)
    segs = [os.path.join(SEG, f'{i:02d}_{n}.mp4') for i, (n, _, _) in enumerate(shots.SHOTS)]
    lst = os.path.join(TMP, 'concat.txt')
    with open(lst, 'w') as f:
        for s in segs:
            f.write(f"file '{s}'\n")
    wav = os.path.join(TMP, 'score.wav')
    audio.build(wav, shots.SHOTS, total)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    encode(lst, wav, OUT, total)
    print(f'done in {time.time() - t0:.0f}s -> {OUT}')


def encode(lst, wav, out, total, crf=23):
    cmd = ['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', lst, '-i', wav,
           '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'slow', '-crf', str(crf), '-pix_fmt', 'yuv420p',
           '-threads', '2', '-r', str(FPS), '-c:a', 'aac', '-b:a', '160k', '-movflags', '+faststart', '-t', f'{total:.3f}', out]
    subprocess.run(cmd, check=True)
    size = os.path.getsize(out) / 1e6
    print(f'encoded crf {crf}: {size:.2f} MB')
    if size > 9.8 and crf < 33:
        encode(lst, wav, out, total, crf + 2)


if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'stills':
        stills(sys.argv[2:] or None, per=int(os.environ.get('PER', '1')))
    elif len(sys.argv) > 1 and sys.argv[1] == 'shot':
        os.makedirs(SEG, exist_ok=True)
        for n in sys.argv[2:]:
            render_shot([s[0] for s in shots.SHOTS].index(n))
    elif len(sys.argv) > 1 and sys.argv[1] == 'mux':
        total = sum(nframes(d) for _, d, _ in shots.SHOTS) / FPS
        wav = os.path.join(TMP, 'score.wav')
        audio.build(wav, shots.SHOTS, total)
        encode(os.path.join(TMP, 'concat.txt'), wav, OUT, total)
    else:
        main()

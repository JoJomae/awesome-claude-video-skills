"""AFTERFALL trailer (scavenger). One command runs the whole pipeline:
  python render.py --version 3    # rig-vs-sheet compare sheets, score, frames, encode (auto CRF to stay <=10 MB),
                                  # mux, then critique.py self-check; exits non-zero if inspector_pass is false
  python render.py --stills 5 13 22 ...   # preview PNGs at those times to $CACHE/stills
"""
import os, sys, subprocess, time, json
import numpy as np
from multiprocessing import Pool

from common import W, H, FPS, CACHE, finish, font_at, FONT_HAND, P
import shots as S
import shots2 as S2
import audio

HERE = os.path.dirname(os.path.abspath(__file__))
VER = sys.argv[sys.argv.index('--version') + 1] if '--version' in sys.argv else os.environ.get('VER', '3')
OUT = os.path.abspath(os.path.join(HERE, '../../submissions', f'scavenger_v{VER}.mp4'))

TIMELINE = [  # (start, dur, fn, label-or-None)
    (0.0, 5.0, S.s_cold_open, None),
    (5.0, 7.0, S2.s_space, None),
    (12.0, 4.0, S.s_crt, None),
    (16.0, 2.0, S.s_card((('NOBODY CAN', 1.0), ('STOP IT', 1.0)), 96), None),
    (18.0, 3.5, S.s_street, None),
    (21.5, 3.0, S.s_rooftop, None),
    (24.5, 2.5, S2.s_looter, None),
    (27.0, 1.5, S2.s_tins, None),
    (28.5, 1.2, S.s_scream, None),
    (29.7, 1.2, S.s_hug, None),
    (30.9, 1.1, lambda t, d: S.s_street(t, d, 1), None),
    (32.0, 2.0, S.s_card((('HOW WILL YOU', 1.0), ('SPEND THE END?', 1.0)), 90), None),
    (34.0, 5.0, S2.s_meteor_sky, None),
    (39.0, 3.0, S.s_impact, None),
    (42.0, 1.6, S.s_card((("THE WORLD DIDN'T END", 1.0),), 80, fade_in=0.25, fade_out=0.2), None),
    (43.6, 1.4, S.s_card((('IT CHANGED', 1.25),), 90, fade_in=0.15, fade_out=0.3), None),
    (45.0, 1.9, S.s_crater, None),
    (46.9, 2.4, S2.s_macros, None),
    (49.3, 3.2, S2.s_glassback, None),
    (52.5, 3.3, S2.s_mother, None),
    (55.8, 3.4, S2.s_widow, None),
    (59.2, 2.6, S2.s_stag_full, None),
    (61.8, 2.5, S2.s_stag_skull, None),
    (64.3, 5.4, S.s_title, None),
]
TOTAL = 69.7
NFR = int(round(TOTAL * FPS))


def label_layer(text):
    import functools
    return _label(text)


import functools
from PIL import Image, ImageDraw
import cv2


@functools.lru_cache(maxsize=8)
def _label(text):
    img = Image.new('RGBA', (W * 2, H * 2), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.text((70 * 2, (H - 66) * 2), text, font=font_at(FONT_HAND, 34 * 2), fill=P['bone'] + (255,), anchor='ls')
    d.polygon([(70 * 2, (H - 56) * 2), (300 * 2, (H - 60) * 2), (300 * 2, (H - 56) * 2), (70 * 2, (H - 53) * 2)], fill=P['red'] + (255,))
    return cv2.resize(np.asarray(img, np.float32) / 255, (W, H), interpolation=cv2.INTER_AREA)


def frame_at(tg):
    for st, du, fn, lab in TIMELINE:
        if st <= tg < st + du or (st + du >= TOTAL and tg >= st):
            t = tg - st
            img = fn(t, du)
            if lab:
                L = _label(lab)
                a = L[..., 3:4] * S.ease((t - 0.5) / 0.4) * (1 - S.ease((t - (du - 0.35)) / 0.3))
                img = img * (1 - a) + L[..., :3] * a
            # no grain on the pure-black impact cut (keeps true black/silence beat)
            black = fn is S.s_impact and t >= 2.0
            return finish(img, vig=0.0 if black else 1.0, grain=0.0 if black else 1.0)
    return np.zeros((H, W, 3), np.float32)


def render_index(i):
    img = frame_at(i / FPS)
    return (np.clip(img, 0, 1) * 255 + 0.5).astype(np.uint8).tobytes()


def main():
    tmp = os.path.join(CACHE, 'build')
    os.makedirs(tmp, exist_ok=True)
    if '--stills' in sys.argv:
        os.makedirs(os.path.join(CACHE, 'stills'), exist_ok=True)
        for s in sys.argv[sys.argv.index('--stills') + 1:]:
            tg = float(s)
            img = frame_at(tg)
            Image.fromarray((img * 255).astype(np.uint8)).save(os.path.join(CACHE, 'stills', f'{tg:05.1f}.png'))
            print('still', tg, 'mean', round(float(img.mean() * 255), 1))
        return
    t0 = time.time()
    wav = os.path.join(tmp, 'score.wav')
    cues = {k: st for (st, du, fn, lab), k in zip(TIMELINE[-6:], ['gb', 'wm', 'lw', 'hsA', 'hsB', 'title'])}
    audio.write_wav(wav, TOTAL, cues)
    # two-pass loudness normalisation to -14 LUFS
    r = subprocess.run(['ffmpeg', '-hide_banner', '-i', wav, '-af', 'loudnorm=I=-14:TP=-1.5:LRA=7:print_format=json', '-f', 'null', '-'],
                       capture_output=True, text=True)
    js = json.loads(r.stderr[r.stderr.rindex('{'):r.stderr.rindex('}') + 1])
    wav2 = os.path.join(tmp, 'score_norm.wav')
    subprocess.run(['ffmpeg', '-y', '-hide_banner', '-loglevel', 'error', '-i', wav, '-af',
                    f"loudnorm=I=-14:TP=-1.5:LRA=7:measured_I={js['input_i']}:measured_TP={js['input_tp']}:measured_LRA={js['input_lra']}:measured_thresh={js['input_thresh']}:offset={js['target_offset']}:linear=true",
                    '-ar', '48000', wav2], check=True)
    print('audio done', round(time.time() - t0, 1), 's', flush=True)
    vid = os.path.join(tmp, 'video.mp4')
    ff = subprocess.Popen(['ffmpeg', '-y', '-hide_banner', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24',
                           '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', os.environ.get('CRF', '25'),
                           '-pix_fmt', 'yuv420p', '-threads', '2', vid], stdin=subprocess.PIPE)
    with Pool(int(os.environ.get('WORKERS', '2'))) as pool:
        for k, buf in enumerate(pool.imap(render_index, range(NFR), chunksize=6)):
            ff.stdin.write(buf)
            if k % 150 == 0:
                print(f'frame {k}/{NFR}  {time.time() - t0:.0f}s', flush=True)
    ff.stdin.close()
    ff.wait()
    crf = int(os.environ.get('CRF', '25'))
    while True:
        subprocess.run(['ffmpeg', '-y', '-hide_banner', '-loglevel', 'error', '-i', vid, '-i', wav2, '-map', '0:v', '-map', '1:a',
                        '-c:v', 'copy', '-c:a', 'aac', '-b:a', '160k', '-t', f'{TOTAL}', '-movflags', '+faststart', OUT], check=True)
        size = os.path.getsize(OUT) / 1e6
        print('wrote', OUT, f'{size:.2f} MB', round(time.time() - t0, 1), 's', flush=True)
        if size <= 9.8 or crf >= 32:
            break
        crf += 2  # too big: re-encode the lossless-enough intermediate at a higher CRF
        vid2 = os.path.join(tmp, f'video_crf{crf}.mp4')
        subprocess.run(['ffmpeg', '-y', '-hide_banner', '-loglevel', 'error', '-i', vid, '-c:v', 'libx264', '-preset', 'medium',
                        '-crf', str(crf), '-pix_fmt', 'yuv420p', '-threads', '2', vid2], check=True)
        vid = vid2
    # rig-vs-sheet comparison sheets (review only, written to $CACHE/compare)
    subprocess.run([sys.executable, os.path.join(HERE, 'compare_sheets.py')], check=True, cwd=HERE)
    # self-check with the Critic's inspector; fail the pipeline if it does not pass
    critic = os.path.abspath(os.path.join(HERE, '../../../critic/critique.py'))
    sc = os.path.join(CACHE, f'selfcheck_v{VER}')
    r = subprocess.run([sys.executable, critic, OUT, '--out', sc], capture_output=True, text=True)
    print(r.stdout[-1500:], r.stderr[-800:])
    ok = '"inspector_pass": true' in r.stdout
    print('INSPECTOR', 'PASS' if ok else 'FAIL')
    sys.exit(0 if ok else 1)


if __name__ == '__main__':
    main()

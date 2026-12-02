"""Edit + finish: reads Blender frames and card frames along timeline.EDL, applies grade, bloom, vignette,
paper grain and specks, impact flash, and pipes to ffmpeg with the score. Usage: python assemble.py out.mp4 [--sheet]"""
import os, subprocess, sys
import numpy as np
from PIL import Image, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import timeline, cards

WORK = os.environ.get('WORK', '/tmp/afterfall-kiln')
W, H, FPS = 1280, 720, 30
STEP = {'s02_space': 3, 's03_crt': 3, 's07a_watch': 3, 's05b_roof': 3, 's07b_child': 3, 's10a_crater': 3, 's11a_glass': 3, 's11b_mother': 3,
        's11c_widow': 3, 's11d_stag': 3}
# per-shot grade: (exposure gain, rgb tint multiplier, black lift)
GRADE = {
    's02_space': (1.0, (1.0, 0.97, 0.95), 4),
    's03_crt': (1.35, (0.92, 1.02, 1.08), 6),
    's05a_street': (1.15, (1.05, 0.95, 0.92), 5), 's05b_roof': (1.0, (1.03, 0.96, 0.94), 4),
    's05c_smash': (1.25, (1.04, 0.97, 0.95), 5), 's05d_run': (1.15, (1.05, 0.95, 0.92), 5),
    's05e_tins': (1.15, (1.0, 0.98, 0.96), 5), 's05f_face': (1.05, (1.04, 0.96, 0.94), 4),
    's05g_sky': (1.05, (1.05, 0.95, 0.92), 4),
    's07a_watch': (0.95, (1.03, 0.96, 0.94), 3), 's07b_child': (1.05, (1.04, 0.97, 0.93), 4), 's08_impact': (1.0, (1.02, 0.98, 0.95), 3),
    's10a_crater': (1.35, (0.98, 0.98, 1.02), 6), 's10b_crystal': (1.25, (0.95, 1.0, 1.05), 6),
    's10c_abdomen': (0.85, (1.0, 0.97, 0.9), 3),
    's11a_glass': (1.45, (0.95, 0.99, 1.06), 7), 's11b_mother': (1.5, (0.97, 0.99, 1.05), 7),
    's11c_widow': (1.4, (1.0, 0.98, 0.98), 7), 's11d_stag': (1.5, (0.94, 0.99, 1.07), 7),
}

rng = np.random.default_rng(3)


def make_grain():
    fine = rng.normal(0, 1, (H, W)).astype(np.float32)
    fib = np.asarray(Image.fromarray(((rng.normal(0, 1, (H // 2, W // 2)) * 40) + 128).clip(0, 255).astype(np.uint8))
                     .filter(ImageFilter.GaussianBlur(1.5)).resize((W, H), Image.BICUBIC), np.float32) - 128
    mott = np.asarray(Image.fromarray(((rng.normal(0, 1, (H // 24, W // 24)) * 40) + 128).clip(0, 255).astype(np.uint8))
                      .resize((W, H), Image.BICUBIC), np.float32) - 128
    g = 1 + fine * 0.018 + fib * 0.0022 + mott * 0.0012
    return g[..., None]


GRAIN = make_grain()
yy, xx = np.mgrid[0:H, 0:W]
VIG = (1 - 0.42 * (((xx - W / 2) / (W * 0.62)) ** 2 + ((yy - H / 2) / (H * 0.62)) ** 2) ** 1.3).clip(0.35, 1)[..., None].astype(np.float32)


def specks(k):
    """Sparse dark specks, re-dealt every 6 frames (paper dirt, not boil)."""
    r = np.random.default_rng(1000 + k // 6)
    m = np.ones((H, W), np.float32)
    for _ in range(14):
        x, y = r.integers(0, W - 4), r.integers(0, H - 4)
        s = r.integers(1, 3)
        m[y:y + s, x:x + s + r.integers(0, 3)] = r.uniform(0.35, 0.7)
    return m[..., None]


_fcache = {}


def load(shot, f):
    key = (shot, f)
    if key not in _fcache:
        if len(_fcache) > 8: _fcache.clear()
        p = os.path.join(WORK, 'frames', shot, f'f_{f:04d}.png')
        im = Image.open(p).convert('RGB')
        if im.size != (W, H): im = im.resize((W, H), Image.LANCZOS)
        _fcache[key] = np.asarray(im, np.float32)
    return _fcache[key]


def blender_frame(shot, i, n):
    st = STEP.get(shot, 2)
    f = i + 1
    a = (f - 1) // st * st + 1
    last = (n - 1) // st * st + 1
    if a >= last: return load(shot, last)
    b = a + st; w = (f - a) / st
    A = load(shot, a)
    return A if w == 0 else A * (1 - w) + load(shot, b) * w


def bloom(img):
    small = Image.fromarray(img.clip(0, 255).astype(np.uint8)).resize((W // 4, H // 4), Image.BILINEAR)
    s = np.asarray(small, np.float32)
    lum = s.mean(2, keepdims=True)
    s = s * np.clip((lum - 150) / 80, 0, 1)
    b = Image.fromarray(s.clip(0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(7)).resize((W, H), Image.BILINEAR)
    return img + np.asarray(b, np.float32) * 0.7


def frame(k):
    tsec = k / FPS
    for name, kind, s, d in timeline.EDL:
        if s - 1e-6 <= tsec < s + d - 1e-6:
            break
    i = k - int(round(s * FPS)); n = int(round(d * FPS))
    if kind == 'black':
        img = np.zeros((H, W, 3), np.float32)
    elif kind == 'card':
        img = cards.card_frame(name, i, n).astype(np.float32)
    else:
        img = blender_frame(name, i, n)
        g, tint, lift = GRADE.get(name, (1, (1, 1, 1), 4))
        img = img * g * np.array(tint, np.float32) + lift
        img = 255.0 * (np.clip(img, 0, 255) / 255.0) ** 0.7   # lift mids toward the 45-70 mean target
        img = bloom(img)
        if name == 's08_impact':
            fl = 0.0
            if i >= 9: fl = 1.0 if i <= 12 else max(0.0, 0.75 - (i - 13) / 14.0)
            img = img * (1 - fl) + 255 * fl
        if name in ('s05a_street', 's05b_roof', 's11c_widow', 's11a_glass'):
            pass
        # quick dip at the head of a shot following a card is handled by the cards' own fades
    img = img * VIG * GRAIN * specks(k)
    return img.clip(0, 255).astype(np.uint8)


def main():
    out = sys.argv[1]
    total = int(round(timeline.TOTAL * FPS))
    if '--sheet' in sys.argv:
        d = os.path.join(WORK, 'check'); os.makedirs(d, exist_ok=True)
        for k in range(0, total, 15):
            Image.fromarray(frame(k)).save(os.path.join(d, f'k{k:04d}.png'))
        return
    wav = os.path.join(WORK, 'score_raw.wav')
    cmd = ['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS),
           '-i', '-', '-i', wav,
           '-af', 'acompressor=threshold=-20dB:ratio=3:attack=5:release=250:makeup=2,alimiter=limit=0.7:level=false,'
                  'loudnorm=I=-14:TP=-1.5:LRA=9,aresample=48000',
           '-c:v', 'libx264', '-preset', 'medium', '-crf', '23', '-maxrate', '1000k', '-bufsize', '2000k',
           '-pix_fmt', 'yuv420p', '-threads', '2', '-c:a', 'aac', '-b:a', '128k', '-ar', '48000',
           '-movflags', '+faststart', '-t', f'{timeline.TOTAL:.3f}', out]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for k in range(total):
        p.stdin.write(frame(k).tobytes())
        if k % 300 == 0: print('frame', k, flush=True)
    p.stdin.close(); p.wait()
    print('done', out)


if __name__ == '__main__':
    main()

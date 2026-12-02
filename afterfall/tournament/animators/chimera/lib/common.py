"""Shared helpers for the CHIMERA hybrid pipeline: palette, AA polygons, glows,
camera moves, hand-lettered text, paper grain."""
import os, math
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1280, 720, 30
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONTS = os.path.join(ROOT, 'assets', 'fonts')
REFS = os.path.abspath(os.path.join(ROOT, '..', '..', '..', 'creature-refs'))
CACHE = '/tmp/afterfall-chimera/cache'
os.makedirs(CACHE, exist_ok=True)
cv2.setNumThreads(1)


def hexc(h):
    h = h.lstrip('#')
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


PAL = {k: hexc(v) for k, v in dict(
    ink='#141821', black='#0a0708', slate='#25303b', brown='#2d2420',
    litslate='#394b58', midbrown='#4b3d3a', concrete='#5d6164', skin='#bc9685',
    skinmid='#95735c', steel='#688794', offwhite='#c1cbc4', red='#a23729',
    red2='#b3261e', bone='#d8ccb4', parch='#e6dcc6', amber='#e0a32a').items()}


def clamp01(x):
    return max(0.0, min(1.0, x))


def ease(x):
    x = clamp01(x)
    return x * x * (3 - 2 * x)


def ramp(t, a, b):
    """0 before a, 1 after b, eased between."""
    if b <= a:
        return 1.0 if t >= b else 0.0
    return ease((t - a) / (b - a))


def lin(t, a, b):
    if b <= a:
        return 1.0 if t >= b else 0.0
    return clamp01((t - a) / (b - a))


def canvas(color=(0, 0, 0), w=W, h=H):
    c = np.empty((h, w, 3), np.uint8)
    c[:] = color
    return c


def poly(img, pts, color, shift=3):
    p = np.round(np.asarray(pts, np.float64) * (1 << shift)).astype(np.int32)
    cv2.fillPoly(img, [p], tuple(int(c) for c in color), cv2.LINE_AA, shift)


def polys(img, list_pts, color, shift=3):
    ps = [np.round(np.asarray(p, np.float64) * (1 << shift)).astype(np.int32) for p in list_pts]
    cv2.fillPoly(img, ps, tuple(int(c) for c in color), cv2.LINE_AA, shift)


def circle(img, c, r, color, shift=3):
    cv2.circle(img, (int(round(c[0] * 8)), int(round(c[1] * 8))), int(round(r * 8)),
               tuple(int(x) for x in color), -1, cv2.LINE_AA, shift)


def line(img, a, b, color, th=1):
    cv2.line(img, (int(round(a[0] * 8)), int(round(a[1] * 8))), (int(round(b[0] * 8)), int(round(b[1] * 8))),
             tuple(int(x) for x in color), max(1, int(round(th))), cv2.LINE_AA, 3)


def mix(c1, c2, a):
    return tuple(int(round(c1[i] * (1 - a) + c2[i] * a)) for i in range(3))


def tf(img):
    return img.astype(np.float32) / 255.0


def tu8(f):
    return np.clip(f * 255.0 + 0.5, 0, 255).astype(np.uint8)


def blur(f, sigma):
    if sigma <= 0:
        return f
    k = int(sigma * 3) * 2 + 1
    return cv2.GaussianBlur(f, (k, k), sigma)


def add_glow(base_f, glow_f, sigma, strength=1.0):
    """Additive soft glow (glows are the only soft elements)."""
    small = cv2.resize(glow_f, (glow_f.shape[1] // 4, glow_f.shape[0] // 4), interpolation=cv2.INTER_AREA)
    small = blur(small, sigma / 4)
    g = cv2.resize(small, (base_f.shape[1], base_f.shape[0]), interpolation=cv2.INTER_LINEAR)
    return base_f + g * strength


def radial(w, h, cx, cy, r, power=2.0):
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    d = np.sqrt((x - cx) ** 2 + (y - cy) ** 2) / r
    return np.clip(1 - d, 0, 1) ** power


def camera(img, t, dur, z0=1.0, z1=1.1, fx=0.5, fy=0.45, dx=0.0, dy=0.0, rot=0.0, shake=(0, 0)):
    """Slow push-in from z0 to z1 (linear) toward focus (fx,fy), plus drift in px."""
    p = clamp01(t / max(dur, 1e-6))
    z = z0 + (z1 - z0) * p
    h, w = img.shape[:2]
    cx, cy = fx * w, fy * h
    M = cv2.getRotationMatrix2D((cx, cy), rot * p, z)
    M[0, 2] += (w / 2 - cx) * 0 + dx * p + shake[0]
    M[1, 2] += dy * p + shake[1]
    # map focus to same place but output size W,H
    M[0, 2] += (W - w) / 2
    M[1, 2] += (H - h) / 2
    return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)


# ---------------------------------------------------------------- noise
def value_noise(w, h, scale, seed=0, octaves=4):
    rng = np.random.default_rng(seed)
    out = np.zeros((h, w), np.float32)
    amp, tot = 1.0, 0.0
    for o in range(octaves):
        s = max(2, int(scale / (2 ** o)))
        gw, gh = w // s + 2, h // s + 2
        g = rng.random((gh, gw)).astype(np.float32)
        up = cv2.resize(g, (gw * s, gh * s), interpolation=cv2.INTER_CUBIC)[:h, :w]
        out += up * amp
        tot += amp
        amp *= 0.5
    return out / tot


_paper = None


def paper():
    """Static paper grain multiplier HxWx1 (fibres + sparse dark specks)."""
    global _paper
    if _paper is None:
        fn = os.path.join(CACHE, 'paper.npy')
        if os.path.exists(fn):
            _paper = np.load(fn)
        else:
            rng = np.random.default_rng(7)
            n = value_noise(W, H, 6, 1, 3) - 0.5
            fib = rng.random((H, W)).astype(np.float32)
            fib = cv2.GaussianBlur(fib, (0, 0), sigmaX=6, sigmaY=0.6) - 0.5
            fine = rng.random((H, W)).astype(np.float32) - 0.5
            m = 1.0 + n * 0.10 + fib * 0.22 + fine * 0.05
            specks = np.ones((H, W), np.float32)
            for _ in range(260):
                x, y = rng.integers(0, W), rng.integers(0, H)
                r = rng.uniform(0.6, 2.2)
                cv2.circle(specks, (int(x), int(y)), int(max(1, r)), float(rng.uniform(0.45, 0.8)), -1, cv2.LINE_AA)
            for _ in range(60):
                x, y = rng.integers(0, W), rng.integers(0, H)
                a = rng.uniform(0, math.pi)
                L = rng.uniform(4, 14)
                cv2.line(specks, (int(x), int(y)), (int(x + L * math.cos(a)), int(y + L * math.sin(a))),
                         float(rng.uniform(0.6, 0.85)), 1, cv2.LINE_AA)
            _paper = (m * specks)[..., None].astype(np.float32)
            np.save(fn, _paper)
    return _paper


# ---------------------------------------------------------------- text
_fonts = {}


def font(name, size):
    k = (name, size)
    if k not in _fonts:
        _fonts[k] = ImageFont.truetype(os.path.join(FONTS, name), size)
    return _fonts[k]


def hand_text_mask(text, height, seed=1, fname='BebasNeue-Regular.ttf', track=0.06, jitter=1.0):
    """Hand-lettered caps: per-letter size, baseline and rotation jitter, rough edges.
    Returns float mask (h, w)."""
    rng = np.random.default_rng(seed)
    letters = []
    for ch in text:
        if ch == ' ':
            letters.append(None)
            continue
        sz = int(height * (1 + rng.uniform(-0.07, 0.09) * jitter))
        f = font(fname, sz)
        bb = f.getbbox(ch)
        lw, lh = bb[2] - bb[0] + 8, sz + 20
        im = Image.new('L', (lw, lh), 0)
        ImageDraw.Draw(im).text((4 - bb[0], 6), ch, font=f, fill=255)
        im = im.rotate(rng.uniform(-3.5, 3.5) * jitter, resample=Image.BICUBIC, expand=True)
        letters.append((im, rng.uniform(-0.04, 0.04) * height * jitter))
    total = 0
    sp = int(height * 0.28)
    gap = int(height * track)
    for L in letters:
        total += sp if L is None else L[0].width + gap
    hh = int(height * 1.6) + 20
    m = Image.new('L', (total + 20, hh), 0)
    x = 10
    for L in letters:
        if L is None:
            x += sp
            continue
        im, dy = L
        m.paste(im, (x, int(hh / 2 - im.height / 2 + dy)), im)
        x += im.width + gap
    a = np.asarray(m, np.float32) / 255.0
    # rough, cut-paper edge: erode by noise
    n = value_noise(a.shape[1], a.shape[0], 3, seed + 9, 2)
    a = np.clip((a - 0.5) * 3 + 0.5 + (n - 0.5) * 0.9, 0, 1)
    a = cv2.GaussianBlur(a, (3, 3), 0.6)
    ys, xs = np.where(a > 0.02)
    return a[max(0, ys.min() - 4):ys.max() + 5, max(0, xs.min() - 4):xs.max() + 5]


def stamp(f, mask, cx, cy, color, alpha=1.0):
    """Composite a float mask in colour onto float image centred at (cx,cy)."""
    h, w = mask.shape
    x0, y0 = int(round(cx - w / 2)), int(round(cy - h / 2))
    X0, Y0 = max(0, x0), max(0, y0)
    X1, Y1 = min(f.shape[1], x0 + w), min(f.shape[0], y0 + h)
    if X1 <= X0 or Y1 <= Y0:
        return f
    m = mask[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0][..., None] * alpha
    col = np.array(color, np.float32) / 255.0
    f[Y0:Y1, X0:X1] = f[Y0:Y1, X0:X1] * (1 - m) + col * m
    return f


def over(dst, src_rgb, src_a, x0, y0):
    """Alpha composite float src (h,w,3) with alpha (h,w) at integer pos onto dst."""
    h, w = src_a.shape
    X0, Y0 = max(0, x0), max(0, y0)
    X1, Y1 = min(dst.shape[1], x0 + w), min(dst.shape[0], y0 + h)
    if X1 <= X0 or Y1 <= Y0:
        return dst
    a = src_a[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0][..., None]
    dst[Y0:Y1, X0:X1] = dst[Y0:Y1, X0:X1] * (1 - a) + src_rgb[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0] * a
    return dst


def vgrad(h, w, top, bot, power=1.0):
    t = np.linspace(0, 1, h, dtype=np.float32)[:, None, None] ** power
    a = np.array(top, np.float32) / 255
    b = np.array(bot, np.float32) / 255
    return np.broadcast_to(a * (1 - t) + b * t, (h, w, 3)).copy()

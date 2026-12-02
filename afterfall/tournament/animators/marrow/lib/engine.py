"""MARROW cut-out engine: camera, anti-aliased flat polygons, sprites, glows, grade, paper grain."""
import math, os
import numpy as np, cv2
from PIL import Image, ImageFont, ImageDraw

W, H = 1280, 720
FPS = 30
HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = os.path.join(HERE, '..', 'assets', 'fonts')


def hexc(h):
    h = h.lstrip('#')
    return np.array([int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4)], np.float32)


def mix(a, b, t):
    return np.asarray(a, np.float32) * (1 - t) + np.asarray(b, np.float32) * t


def shade(c, k):
    return np.clip(np.asarray(c, np.float32) * k, 0, 1)


GAMMA = 0.8  # global midtone lift (v2)

# palette
INK = hexc('#141821'); BLACK = hexc('#0a0708'); SLATE = hexc('#25303b'); BROWN = hexc('#2d2420')
LSLATE = hexc('#394b58'); MBROWN = hexc('#4b3d3a'); CONC = hexc('#5d6164'); SKIN = hexc('#bc9685')
SKIN2 = hexc('#95735c'); STEEL = hexc('#688794'); OFFW = hexc('#c1cbc4'); RED = hexc('#a23729')
RED2 = hexc('#b3261e'); AMBER = hexc('#e0a32a'); BONE = hexc('#d8ccb4'); BONE2 = hexc('#e6dcc6')


# ---------------------------------------------------------------- easing
def clamp01(x):
    return max(0.0, min(1.0, x))


def ease(x):
    x = clamp01(x)
    return x * x * (3 - 2 * x)


def ease_io(x):
    x = clamp01(x)
    return 0.5 - 0.5 * math.cos(math.pi * x)


def ramp(t, t0, t1):
    return ease_io((t - t0) / max(1e-6, t1 - t0))


def lin(t, t0, t1):
    return clamp01((t - t0) / max(1e-6, t1 - t0))


# ---------------------------------------------------------------- 2d affine helpers
def aff(tx=0, ty=0, rot=0.0, sx=1.0, sy=None):
    """3x3 matrix: scale then rotate (deg) then translate"""
    sy = sx if sy is None else sy
    c, s = math.cos(math.radians(rot)), math.sin(math.radians(rot))
    return np.array([[c * sx, -s * sy, tx], [s * sx, c * sy, ty], [0, 0, 1]], np.float64)


def apply(M, pts):
    p = np.asarray(pts, np.float64).reshape(-1, 2)
    return p @ M[:2, :2].T + M[:2, 2]


def about(px, py, rot=0.0, sx=1.0, sy=None):
    """rotate/scale about a pivot"""
    return aff(px, py) @ aff(0, 0, rot, sx, sy) @ aff(-px, -py)


# ---------------------------------------------------------------- camera
class Camera:
    """slow push-in + drift + optional shake. world coords == screen coords at zoom 1."""

    def __init__(self, z0=1.0, z1=1.12, focus=(640, 360), drift=(0.0, 0.0), dur=5.0, shake=None):
        self.z0, self.z1, self.focus, self.drift, self.dur, self.shake = z0, z1, focus, drift, dur, shake
        self.t = 0.0

    def at(self, t):
        self.t = t
        return self

    def matrix(self, depth=1.0):
        u = clamp01(self.t / self.dur)
        z = self.z0 + (self.z1 - self.z0) * u
        z = 1 + (z - 1) * depth
        fx, fy = self.focus
        dx, dy = self.drift[0] * u * depth, self.drift[1] * u * depth
        M = aff(W / 2 + dx, H / 2 + dy) @ aff(0, 0, 0, z) @ aff(-fx, -fy)
        if self.shake:
            ox, oy, rot = self.shake(self.t)
            M = aff(W / 2 + ox, H / 2 + oy, rot) @ aff(-W / 2, -H / 2) @ M
        return M


# ---------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, cam=None, bg=INK):
        self.img = np.empty((H, W, 3), np.float32)
        self.img[:] = bg
        self.glowbuf = np.zeros((H, W, 3), np.float32)  # emissive light, added after the grade
        self.cam = cam or Camera(1, 1)
        self._mask = np.zeros((H, W), np.uint8)

    def M(self, depth=1.0, local=None):
        M = self.cam.matrix(depth)
        return M if local is None else M @ local

    # flat polygon with AA edge; target='img' or 'glow'
    def poly(self, pts, color, alpha=1.0, depth=1.0, local=None, target='img', blur=0):
        if alpha <= 0.003:
            return
        P = apply(self.M(depth, local), pts)
        x0, y0 = np.floor(P.min(0)).astype(int) - 2 - blur * 3
        x1, y1 = np.ceil(P.max(0)).astype(int) + 3 + blur * 3
        x0, y0 = max(x0, 0), max(y0, 0)
        x1, y1 = min(x1, W), min(y1, H)
        if x1 <= x0 or y1 <= y0:
            return
        m = np.zeros((y1 - y0, x1 - x0), np.uint8)
        q = np.round((P - [x0, y0]) * 16).astype(np.int32)
        cv2.fillPoly(m, [q], 255, cv2.LINE_AA, shift=4)
        mf = m.astype(np.float32) * (alpha / 255.0)
        if blur:
            mf = cv2.GaussianBlur(mf, (0, 0), blur)
        col = np.asarray(color, np.float32)
        if target == 'glow':
            self.glowbuf[y0:y1, x0:x1] += mf[..., None] * col
        else:
            sub = self.img[y0:y1, x0:x1]
            sub += (col - sub) * mf[..., None]

    def polys(self, items, depth=1.0, local=None):
        for it in items:
            pts, col = it[0], it[1]
            a = it[2] if len(it) > 2 else 1.0
            self.poly(pts, col, a, depth, local)

    def rect(self, x0, y0, x1, y1, color, alpha=1.0, depth=1.0, local=None):
        self.poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], color, alpha, depth, local)

    def fill(self, color):
        self.img[:] = color

    def bands(self, cols, y0=-200, y1=920, depth=0.2):
        """stepped flat sky bands (no gradients)"""
        n = len(cols)
        for i, c in enumerate(cols):
            a = y0 + (y1 - y0) * i / n
            b = y0 + (y1 - y0) * (i + 1) / n + 2
            self.poly([(-800, a), (2100, a), (2100, b), (-800, b)], c, 1, depth)

    def glow(self, x, y, r, color, k=1.0, depth=1.0, local=None, target='glow'):
        """soft additive glow (the only soft thing allowed)"""
        P = apply(self.M(depth, local), [(x, y), (x + r, y)])
        cx, cy = P[0]
        rr = max(1.0, float(np.hypot(*(P[1] - P[0]))))
        x0, x1 = int(max(0, cx - 3 * rr)), int(min(W, cx + 3 * rr + 1))
        y0, y1 = int(max(0, cy - 3 * rr)), int(min(H, cy + 3 * rr + 1))
        if x1 <= x0 or y1 <= y0:
            return
        yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
        g = np.exp(-((xx - cx) ** 2 + (yy - cy) ** 2) / (2 * rr * rr)) * k
        buf = self.glowbuf if target == 'glow' else self.img
        buf[y0:y1, x0:x1] += g[..., None] * np.asarray(color, np.float32)

    def cone(self, apex, a, b, color, alpha=0.18, depth=1.0, steps=5, local=None):
        """translucent light cone polygon, stepped alpha toward the far end (flat facets)"""
        apex, a, b = np.array(apex, float), np.array(a, float), np.array(b, float)
        for i in range(steps):
            t0, t1 = i / steps, (i + 1) / steps
            p = [apex + (a - apex) * t0, apex + (b - apex) * t0, apex + (b - apex) * t1, apex + (a - apex) * t1]
            self.poly(p, color, alpha * (1 - 0.55 * t0), depth, local)

    def sprite(self, rgba, local, depth=1.0, alpha=1.0, tint=None, tint_k=0.0, bright=1.0, target='img', rim=None):
        """rgba: float32 HxWx4 straight alpha. local: 3x3 matrix sprite px -> world"""
        M = self.M(depth, local)
        h, w = rgba.shape[:2]
        corners = apply(M, [(0, 0), (w, 0), (w, h), (0, h)])
        x0, y0 = np.floor(corners.min(0)).astype(int) - 1
        x1, y1 = np.ceil(corners.max(0)).astype(int) + 1
        x0, y0, x1, y1 = max(x0, 0), max(y0, 0), min(x1, W), min(y1, H)
        if x1 <= x0 or y1 <= y0:
            return
        Mo = (aff(-x0, -y0) @ M)[:2]
        # premultiply for clean edges
        pm = rgba.copy()
        pm[..., :3] *= pm[..., 3:4]
        out = cv2.warpAffine(pm, Mo, (x1 - x0, y1 - y0), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
        out = np.clip(out, 0, None)
        a = np.clip(out[..., 3:4], 0, 1) * alpha
        rgb = out[..., :3] * alpha * bright
        if tint is not None and tint_k > 0:
            lum = (rgb * [0.3, 0.55, 0.15]).sum(-1, keepdims=True)
            rgb = rgb * (1 - tint_k) + lum * np.asarray(tint, np.float32) * 2.0 * tint_k
        if target == 'glow':
            self.glowbuf[y0:y1, x0:x1] += rgb
        else:
            sub = self.img[y0:y1, x0:x1]
            sub[:] = sub * (1 - a) + rgb
        if rim is not None:
            # motivated rim light: lit where the silhouette edge faces the light (lx, ly in screen px)
            lx, ly, col, k = rim
            a2 = a[..., 0]
            sh = np.zeros_like(a2)
            ix, iy = int(round(lx)), int(round(ly))
            hh, ww = a2.shape
            ys0, ys1 = max(0, iy), min(hh, hh + iy)
            xs0, xs1 = max(0, ix), min(ww, ww + ix)
            sh[ys0 - iy:ys1 - iy, xs0 - ix:xs1 - ix] = a2[ys0:ys1, xs0:xs1]
            r = np.clip(a2 - sh, 0, 1)
            r = cv2.GaussianBlur(r, (0, 0), 1.2) * a2
            self.glowbuf[y0:y1, x0:x1] += r[..., None] * np.asarray(col, np.float32) * k

    def rim_from(self, alpha_full, mask, local, depth, rim):
        """rim light computed from a whole silhouette (alpha_full), applied only where mask is set.
        Used by puppet rigs so the cut seams between parts never catch light."""
        M = self.M(depth, local)
        h, w = alpha_full.shape[:2]
        corners = apply(M, [(0, 0), (w, 0), (w, h), (0, h)])
        x0, y0 = np.floor(corners.min(0)).astype(int) - 1
        x1, y1 = np.ceil(corners.max(0)).astype(int) + 1
        x0, y0, x1, y1 = max(x0, 0), max(y0, 0), min(x1, W), min(y1, H)
        if x1 <= x0 or y1 <= y0:
            return
        Mo = (aff(-x0, -y0) @ M)[:2]
        a2 = cv2.warpAffine(alpha_full, Mo, (x1 - x0, y1 - y0), flags=cv2.INTER_LINEAR)
        m2 = cv2.warpAffine(mask, Mo, (x1 - x0, y1 - y0), flags=cv2.INTER_LINEAR)
        lx, ly, col, k = rim
        ix, iy = int(round(lx)), int(round(ly))
        hh, ww = a2.shape
        sh = np.zeros_like(a2)
        ys0, ys1 = max(0, iy), min(hh, hh + iy)
        xs0, xs1 = max(0, ix), min(ww, ww + ix)
        sh[ys0 - iy:ys1 - iy, xs0 - ix:xs1 - ix] = a2[ys0:ys1, xs0:xs1]
        r = cv2.GaussianBlur(np.clip(a2 - sh, 0, 1), (0, 0), 1.2) * a2 * m2
        self.glowbuf[y0:y1, x0:x1] += r[..., None] * np.asarray(col, np.float32) * k

    def finish(self, grade=None, grade_k=0.45, vignette=0.55, grain=None, exposure=1.0, lift=0.0, gamma=GAMMA):
        img = self.img * exposure
        if grade is not None:
            lum = (img * [0.3, 0.55, 0.15]).sum(-1, keepdims=True)
            g = np.asarray(grade, np.float32)
            g = g / max(1e-3, float((g * [0.3, 0.55, 0.15]).sum()))
            img = img * (1 - grade_k) + np.clip(lum * g, 0, 1.2) * grade_k
        img = img + self.glowbuf
        if vignette:
            img = img * vign(vignette)
        if gamma != 1.0:
            # lift the midtones, keep the black floor
            img = np.power(np.clip(img, 0, None), gamma)
        if grain is not None:
            img = grain.apply(img)
        img = img + lift
        return np.clip(img * 255 + 0.5, 0, 255).astype(np.uint8)


_VIG = {}


def vign(k):
    if k not in _VIG:
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        d = np.sqrt(((xx - W / 2) / (W * 0.62)) ** 2 + ((yy - H / 2) / (H * 0.66)) ** 2)
        _VIG[k] = (1 - k * np.clip(d - 0.45, 0, 1) ** 1.6)[..., None].astype(np.float32)
    return _VIG[k]


class Grain:
    """static paper grain: fibre noise + sparse dark specks; fixed per shot (no boil)."""
    _base = None

    def __init__(self, seed=0, k=0.075, specks=1.0):
        if Grain._base is None:
            rng = np.random.default_rng(7)
            n = rng.standard_normal((H * 2, W * 2)).astype(np.float32)
            fine = cv2.GaussianBlur(n, (0, 0), 0.7)
            fib = cv2.GaussianBlur(rng.standard_normal((H * 2, W * 2)).astype(np.float32), (0, 0), sigmaX=6, sigmaY=1.2)
            mott = cv2.GaussianBlur(rng.standard_normal((H * 2, W * 2)).astype(np.float32), (0, 0), 40)
            base = fine / fine.std() * 0.55 + fib / fib.std() * 0.35 + mott / mott.std() * 0.5
            sp = np.zeros((H * 2, W * 2), np.float32)
            for _ in range(380):
                x, y = rng.integers(0, W * 2), rng.integers(0, H * 2)
                r = rng.uniform(0.5, 1.5)
                cv2.ellipse(sp, (int(x), int(y)), (max(1, int(r * rng.uniform(1, 2.5))), max(1, int(r))), float(rng.uniform(0, 180)), 0, 360, float(rng.uniform(0.18, 0.5)), -1, cv2.LINE_AA)
            Grain._base = (base, sp)
        base, sp = Grain._base
        rng = np.random.default_rng(seed)
        ox, oy = int(rng.integers(0, W)), int(rng.integers(0, H))
        self.mul = (1 + k * base[oy:oy + H, ox:ox + W])[..., None]
        self.sp = (1 - specks * sp[oy:oy + H, ox:ox + W])[..., None]

    def apply(self, img):
        return img * self.mul * self.sp


# ---------------------------------------------------------------- hand lettering
_FONT = {}


def font(name, size):
    key = (name, size)
    if key not in _FONT:
        files = {'marker': 'permanent-marker-latin-400-normal.woff', 'bebas': 'bebas-neue-latin-400-normal.woff',
                 'elite': 'special-elite-latin-400-normal.woff'}
        _FONT[key] = ImageFont.truetype(os.path.join(FONTS, files[name]), size)
    return _FONT[key]


def letter_sprite(text, fname='marker', size=64, color=BONE2, seed=1, jitter=1.0, spacing=0.06, rough=True):
    """hand-lettered caps: per-letter rotation/scale/baseline jitter, rough ink edge. returns float RGBA."""
    rng = np.random.default_rng(seed)
    f = font(fname, size)
    glyphs = []
    for ch in text:
        if ch == ' ':
            glyphs.append(None)
            continue
        sc = 1 + rng.uniform(-0.07, 0.09) * jitter
        fz = font(fname, int(size * sc))
        bb = fz.getbbox(ch)
        gw, gh = bb[2] - bb[0] + 8, bb[3] - bb[1] + 8
        g = Image.new('L', (gw + 20, gh + 20), 0)
        ImageDraw.Draw(g).text((10 - bb[0] + 4, 10 - bb[1] + 4), ch, font=fz, fill=255)
        g = g.rotate(rng.uniform(-3.5, 3.5) * jitter, resample=Image.BICUBIC, expand=False)
        glyphs.append((g, rng.uniform(-0.04, 0.04) * size * jitter, bb))
    space = int(size * 0.32)
    tw = sum((g[0].width - 20 + int(size * spacing)) if g else space for g in glyphs)
    th = int(size * 1.6)
    canvas = Image.new('L', (tw + 40, th + 40), 0)
    x = 20
    for g in glyphs:
        if g is None:
            x += space
            continue
        im, dy, bb = g
        canvas.paste(im, (x - 10, int(20 + size * 0.15 + bb[1] + dy - 10)), im)
        x += im.width - 20 + int(size * spacing)
    a = np.array(canvas).astype(np.float32) / 255
    if rough:
        n = cv2.GaussianBlur(rng.standard_normal(a.shape).astype(np.float32), (0, 0), 1.2)
        a = np.clip((a - 0.5 + 0.18 * n) * 3 + 0.5, 0, 1) * (a > 0.05)
        # dry-brush streaks
        st = cv2.GaussianBlur(rng.standard_normal(a.shape).astype(np.float32), (0, 0), sigmaX=8, sigmaY=0.8)
        a *= np.clip(1.25 + st * 1.6, 0.35, 1)
    ys, xs = np.nonzero(a > 0.02)
    a = a[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    rgba = np.zeros(a.shape + (4,), np.float32)
    rgba[..., :3] = np.asarray(color, np.float32)
    rgba[..., 3] = a
    return rgba


def load_rgba(path):
    return np.array(Image.open(path).convert('RGBA')).astype(np.float32) / 255.0

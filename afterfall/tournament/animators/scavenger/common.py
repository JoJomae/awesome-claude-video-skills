"""Shared drawing helpers: supersampled flat-polygon canvas, camera, particles,
paper grain (opensimplex), glows (OpenCV), creature mesh rigs (scikit-image)."""
import os, math, functools
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont
import opensimplex

cv2.setNumThreads(1)
W, H, FPS = 1280, 720, 30
SS = 2  # supersample factor for vector drawing
HERE = os.path.dirname(os.path.abspath(__file__))
REFS = os.path.abspath(os.path.join(HERE, '../../../creature-refs'))
CACHE = os.environ.get('CACHE', '/tmp/afterfall-scavenger')
ASSETS = os.path.join(CACHE, 'assets')
FONT_HAND = os.path.join(HERE, 'fonts', 'PermanentMarker-Regular.ttf')
FONT_TYPE = os.path.join(HERE, 'fonts', 'SpecialElite-Regular.ttf')


def hexc(h, a=None):
    h = h.lstrip('#')
    c = tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
    return c if a is None else c + (a,)


PAL = dict(ink='#141821', black='#0a0708', slate='#25303b', brown='#2d2420', litslate='#394b58',
           midbrown='#4b3d3a', concrete='#5d6164', skin='#bc9685', skinmid='#95735c', steel='#688794',
           offwhite='#c1cbc4', red='#a23729', red2='#b3261e', bone='#d8ccb4', parch='#e6dcc6', amber='#e0a32a')
P = {k: hexc(v) for k, v in PAL.items()}


def clamp01(x):
    return max(0.0, min(1.0, x))


def ease(x):
    x = clamp01(x)
    return x * x * (3 - 2 * x)


def ease_io(x):
    x = clamp01(x)
    return 0.5 - 0.5 * math.cos(math.pi * x)


def lerp(a, b, t):
    return a + (b - a) * t


def mix(c1, c2, t):
    return tuple(int(round(a + (b - a) * t)) for a, b in zip(c1, c2))


def shade(c, k):
    return tuple(int(max(0, min(255, v * k))) for v in c)


class Cam:
    """2D camera: zoom about a centre plus drift/shake offset (screen px)."""

    def __init__(self, zoom=1.0, cx=W / 2, cy=H / 2, dx=0.0, dy=0.0, rot=0.0):
        self.zoom, self.cx, self.cy, self.dx, self.dy, self.rot = zoom, cx, cy, dx, dy, rot

    def M(self, parallax=1.0):
        z = 1 + (self.zoom - 1) * parallax
        c, s = math.cos(self.rot) * z, math.sin(self.rot) * z
        tx = W / 2 - (c * self.cx - s * self.cy) + self.dx * parallax
        ty = H / 2 - (s * self.cx + c * self.cy) + self.dy * parallax
        return np.array([[c, -s, tx], [s, c, ty]], np.float64)


def push_cam(u, z0=1.0, z1=1.12, cx=W / 2, cy=H / 2, drift=(10, -4), seed=0, t=0.0):
    """slow linear push-in with tiny noise drift (style guide: 1.00 -> 1.12)."""
    nx = opensimplex.noise2(t * 0.25, seed * 7.1) * 3
    ny = opensimplex.noise2(seed * 3.3, t * 0.25) * 2
    return Cam(lerp(z0, z1, u), cx, cy, drift[0] * u + nx, drift[1] * u + ny)


class Canvas:
    """Supersampled PIL canvas with a camera; world coords are 1280x720 screen units."""

    def __init__(self, bg, cam=None):
        self.img = Image.new('RGB', (W * SS, H * SS), bg)
        self.d = ImageDraw.Draw(self.img, 'RGBA')
        self.cam = cam or Cam()
        self.setpar(1.0)

    def setpar(self, p):
        self.par = p
        self.Mx = self.cam.M(p)

    def tx(self, pts):
        a = np.asarray(pts, np.float64).reshape(-1, 2)
        o = a @ self.Mx[:, :2].T + self.Mx[:, 2]
        return [tuple(v) for v in (o * SS)]

    def poly(self, pts, col):
        if len(pts) >= 3:
            self.d.polygon(self.tx(pts), fill=col)

    def rect(self, x0, y0, x1, y1, col):
        self.poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], col)

    def line(self, pts, col, w=1.0):
        self.d.line(self.tx(pts), fill=col, width=max(1, int(w * SS * self.cam.zoom)))

    def circle(self, x, y, r, col, n=10, rot=0.0):
        self.poly([(x + r * math.cos(rot + 2 * math.pi * i / n), y + r * math.sin(rot + 2 * math.pi * i / n)) for i in range(n)], col)

    def ellipse(self, x, y, rx, ry, col):
        p = self.tx([(x - rx, y - ry), (x + rx, y + ry)])
        self.d.ellipse([p[0], p[1]], fill=col)

    def text(self, x, y, s, size, col, font=FONT_TYPE, anchor='mm'):
        f = font_at(font, int(size * SS * self.cam.zoom))
        (p,) = self.tx([(x, y)])
        self.d.text(p, s, font=f, fill=col, anchor=anchor)

    def array(self):
        a = np.asarray(self.img, np.float32) / 255.0
        return cv2.resize(a, (W, H), interpolation=cv2.INTER_AREA)


@functools.lru_cache(maxsize=64)
def font_at(path, size):
    return ImageFont.truetype(path, max(4, size))


# ---------------------------------------------------------------- post / fx
@functools.lru_cache(maxsize=1)
def grain_tex():
    """paper grain: opensimplex fibre noise + fine noise + sparse dark specks (static, no boil)."""
    rng = np.random.default_rng(7)
    gw, gh = 320, 180
    xs = np.arange(gw) / 18.0
    ys = np.arange(gh) / 18.0
    low = opensimplex.noise2array(xs, ys)  # (gh, gw)
    xs2 = np.arange(gw) / 3.0
    ys2 = np.arange(gh) / 9.0
    fib = opensimplex.noise2array(xs2, ys2)
    g = cv2.resize((0.6 * low + 0.4 * fib).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC)
    fine = rng.normal(0, 1, (H, W)).astype(np.float32)
    fine = cv2.GaussianBlur(fine, (0, 0), 0.7)
    tex = 0.035 * g + 0.03 * fine
    specks = np.zeros((H, W), np.float32)
    for _ in range(260):
        x, y = rng.integers(0, W), rng.integers(0, H)
        r = rng.uniform(0.6, 1.8)
        cv2.circle(specks, (int(x), int(y)), int(round(r)), float(rng.uniform(0.25, 0.6)), -1)
    specks = cv2.GaussianBlur(specks, (0, 0), 0.6)
    return tex, specks


@functools.lru_cache(maxsize=1)
def vignette_mask():
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    d = np.sqrt(((x - W / 2) / (W / 2)) ** 2 + ((y - H / 2) / (H / 2)) ** 2)
    return np.clip(1 - 0.42 * np.clip(d - 0.45, 0, None) ** 1.4, 0, 1)[..., None]


def finish(img, vig=1.0, grain=1.0, tint=None, lift=0.88):
    tex, specks = grain_tex()
    img = np.clip(img, 0, None) ** lift
    if tint is not None:
        img = img * np.array(tint, np.float32)[None, None]
    img = img * (1 + grain * tex[..., None] * 1.6) + grain * tex[..., None] * 0.12
    img = img * (1 - grain * specks[..., None] * 0.55)
    if vig:
        vm = vignette_mask()
        img = img * (1 - vig * (1 - vm))
    return np.clip(img, 0, 1)


def add_glow(img, pts, col, radius, strength=1.0):
    """soft additive glow blobs (the only soft elements). pts: list of (x,y,scale)."""
    if not pts:
        return img
    ds = 4
    m = np.zeros((H // ds, W // ds), np.float32)
    for (x, y, s) in pts:
        if -radius * 3 < x < W + radius * 3 and -radius * 3 < y < H + radius * 3:
            cv2.circle(m, (int(x / ds), int(y / ds)), max(1, int(radius * 0.35 / ds)), float(s), -1)
    m = cv2.GaussianBlur(m, (0, 0), max(0.8, radius / ds / 2))
    m = cv2.resize(m, (W, H), interpolation=cv2.INTER_LINEAR)
    c = np.array(col, np.float32) / 255.0
    return img + strength * m[..., None] * c[None, None]


def bloom(img, thresh=0.75, sigma=18, k=0.6):
    small = cv2.resize(img, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
    br = np.clip(small - thresh, 0, None)
    br = cv2.GaussianBlur(br, (0, 0), sigma / 4)
    return img + k * cv2.resize(br, (W, H), interpolation=cv2.INTER_LINEAR)


def emissive_glow(mask_rgb, sigma=14, k=1.0):
    small = cv2.resize(mask_rgb, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
    g = cv2.GaussianBlur(small, (0, 0), sigma / 4)
    return k * cv2.resize(g, (W, H), interpolation=cv2.INTER_LINEAR)


# ---------------------------------------------------------------- particles
class Particles:
    """Deterministic particle system evaluated analytically at time t (frame-independent)."""

    def __init__(self, n, seed, spawn, life, vel, acc=(0, 0), turb=0.0, size=(1, 3)):
        r = np.random.default_rng(seed)
        self.n = n
        self.p0 = np.stack([r.uniform(*spawn[0], n), r.uniform(*spawn[1], n)], 1)
        self.t0 = r.uniform(life[0], life[1], n)  # birth time offsets
        self.life = life[2]
        self.v = np.stack([r.uniform(*vel[0], n), r.uniform(*vel[1], n)], 1)
        self.acc = np.array(acc, np.float64)
        self.turb = turb
        self.size = r.uniform(size[0], size[1], n)
        self.seed = r.uniform(0, 100, n)
        self.rot = r.uniform(0, 6.28, n)
        self.spin = r.uniform(-3, 3, n)

    def state(self, t, loop=True):
        age = t - self.t0
        if loop:
            age = np.mod(age, self.life)
        alive = (age >= 0) & (age <= self.life)
        pos = self.p0 + self.v * age[:, None] + 0.5 * self.acc[None] * age[:, None] ** 2
        if self.turb:
            pos[:, 0] += self.turb * np.sin(age * 1.3 + self.seed)
            pos[:, 1] += self.turb * 0.6 * np.cos(age * 1.1 + self.seed * 1.7)
        return pos, age, alive


# ---------------------------------------------------------------- images / rigs
@functools.lru_cache(maxsize=32)
def load_asset(name, clean=True):
    im = np.asarray(Image.open(os.path.join(ASSETS, name + '.png')).convert('RGBA'), np.float32) / 255.0
    if clean:
        a = im[..., 3].copy()
        a[:14] = 0
        m = (a > 0.3).astype(np.uint8)
        n, lbl, st, _ = cv2.connectedComponentsWithStats(m)
        if n > 2:
            big = st[1:, 4].max()
            ok = np.zeros(n, bool)
            ok[1:] = st[1:, 4] > 0.04 * big
            keep = cv2.dilate(ok[lbl].astype(np.uint8), np.ones((7, 7), np.uint8))
            a = a * keep
        im = im.copy()
        im[..., 3] = a
    return im


@functools.lru_cache(maxsize=32)
def load_panel(sheet, box, up=4):
    """a detail panel cropped straight from a reference sheet (label-free box), EDSR-upscaled if cached."""
    key = f'{sheet}_{box[0]}_{box[1]}_{box[2]}_{box[3]}'
    p = os.path.join(ASSETS, 'panel_' + key + '.png')
    if os.path.exists(p):
        return np.asarray(Image.open(p).convert('RGB'), np.float32) / 255.0
    im = Image.open(os.path.join(REFS, sheet + '.png')).convert('RGB').crop(box)
    im = im.resize((im.width * up, im.height * up), Image.LANCZOS)
    return np.asarray(im, np.float32) / 255.0


class MeshRig:
    """Mesh deformation rig. Control grid points are moved by weighted 'bones'
    (rotation/scale about a pivot); scikit-image's PiecewiseAffineTransform
    triangulates the grid and gives the dense warp, which is cached as a
    displacement field. Per frame we apply identity + e(t) * displacement
    with cv2.remap (cheap)."""

    def __init__(self, shape, bones, grid=22, ds=4):
        from skimage.transform import PiecewiseAffineTransform
        h, w = shape[:2]
        gx = np.linspace(0, w - 1, grid)
        gy = np.linspace(0, h - 1, grid)
        src = np.array([(x, y) for y in gy for x in gx], np.float64)
        dst = src.copy()
        for b in bones:
            wgt = b['weight'](src)  # (N,) 0..1
            piv = np.array(b['pivot'], np.float64)
            rel = src - piv
            ang = math.radians(b.get('rot', 0.0))
            sx, sy = b.get('scale', (1.0, 1.0))
            c, s = math.cos(ang), math.sin(ang)
            r2 = np.stack([rel[:, 0] * sx, rel[:, 1] * sy], 1)
            r2 = np.stack([c * r2[:, 0] - s * r2[:, 1], s * r2[:, 0] + c * r2[:, 1]], 1)
            moved = piv + r2 + np.array(b.get('shift', (0, 0)))
            dst = dst + wgt[:, None] * (moved - src)
        t = PiecewiseAffineTransform()
        t.estimate(dst, src)  # maps output (deformed) coords -> source coords
        sh, sw = h // ds, w // ds
        yy, xx = np.mgrid[0:sh, 0:sw].astype(np.float64)
        q = np.stack([xx.ravel() * ds, yy.ravel() * ds], 1)
        m = t(q)
        bad = ~np.isfinite(m).all(1)
        m[bad] = q[bad]
        disp = (m - q).reshape(sh, sw, 2).astype(np.float32)
        self.disp = cv2.resize(disp, (w, h), interpolation=cv2.INTER_LINEAR)
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        self.ix, self.iy = xx, yy

    def apply(self, img, e):
        if e <= 1e-4:
            return img
        mx = self.ix + e * self.disp[..., 0]
        my = self.iy + e * self.disp[..., 1]
        return cv2.remap(img, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0)


def soft_weight(fn, soft):
    """weight from a signed distance-like function f(x,y) (>0 inside), softened."""
    def w(p):
        v = fn(p[:, 0], p[:, 1])
        return np.clip(v / soft, 0, 1) ** 1.0 * 1.0
    return w


def composite_rgba(base, rgba, M, tint=(1, 1, 1), add=None):
    """warp an RGBA float image into the frame with affine M (2x3) and alpha-over."""
    warped = cv2.warpAffine(rgba, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0))
    a = warped[..., 3:4]
    rgb = warped[..., :3] * np.array(tint, np.float32)[None, None]
    out = base * (1 - a) + rgb * a
    return out, a


def affine(scale, tx, ty, rot=0.0, M_cam=None):
    c, s = math.cos(rot) * scale, math.sin(rot) * scale
    A = np.array([[c, -s, tx], [s, c, ty], [0, 0, 1]], np.float64)
    if M_cam is not None:
        C = np.vstack([M_cam, [0, 0, 1]])
        A = C @ A
    return A[:2]


def apply_M(M, x, y):
    return (M[0, 0] * x + M[0, 1] * y + M[0, 2], M[1, 0] * x + M[1, 1] * y + M[1, 2])


FONT_DIRT = os.path.join(HERE, 'fonts', 'RubikDirt-Regular.ttf')


def poly_weight(poly, soft):
    """bone weight: 1 inside polygon, falling off linearly over `soft` px outside."""
    cnt = np.array(poly, np.float32).reshape(-1, 1, 2)

    def w(p):
        d = np.array([cv2.pointPolygonTest(cnt, (float(x), float(y)), True) for x, y in p])
        return np.clip(1 + d / soft, 0, 1)
    return w

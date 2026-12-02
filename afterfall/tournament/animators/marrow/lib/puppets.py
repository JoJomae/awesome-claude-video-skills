"""Authored polygon creature puppets (no sheet pixels): bone hierarchies with faceted parts.

Each creature is built by hand from flat polygons (base + hard shadow + lit sliver) on a bone tree,
then posed per frame by its own animation function (gait cycles, breathing, signature action,
secondary sway). The reference sheets were used only to measure proportions and pick colours."""
import math
import numpy as np
import cv2
from engine import aff, apply, about, hexc, shade, mix, clamp01, ease_io, ramp, lin, AMBER, W, H

TAU = 2 * math.pi


def S(x):
    return math.sin(x)


class Puppet:
    def __init__(self):
        self.bones = {}      # name -> (parent, x, y, a0)
        self.order = []
        self.shapes = []     # (z, bone, pts(np), color, alpha)
        self.glows = []      # (bone, x, y, r, color, k, key)

    def bone(self, name, parent, x, y, a0=0.0):
        self.bones[name] = (parent, x, y, a0)
        self.order.append(name)
        return name

    def shape(self, bone, pts, color, z=0.0, alpha=1.0):
        self.shapes.append((z, bone, np.asarray(pts, np.float64), np.asarray(color, np.float32), alpha))

    def glow(self, bone, x, y, r, color, k=1.0, key=None):
        self.glows.append((bone, x, y, r, np.asarray(color, np.float32), k, key))

    def finalize(self):
        self.shapes.sort(key=lambda s: s[0])
        return self

    def world(self, pose):
        T = {}
        for n in self.order:
            par, x, y, a0 = self.bones[n]
            p = pose.get(n, 0.0)
            sx = sy = 1.0
            dx = dy = 0.0
            if isinstance(p, tuple):
                a = p[0]
                sx = p[1] if len(p) > 1 else 1.0
                sy = p[2] if len(p) > 2 else 1.0
                dx = p[3] if len(p) > 3 else 0.0
                dy = p[4] if len(p) > 4 else 0.0
            else:
                a = p
            L = aff(x + dx, y + dy, a0 + a, sx, sy)
            T[n] = L if par is None else T[par] @ L
        return T

    def draw(self, cv, M, pose, depth=1.0, bright=1.0, glow_k=None, rim=None, hide=()):
        """glow_k: dict key->multiplier for keyed glows. rim: (lx, ly, colour, k) screen-space rim light."""
        T = self.world(pose)
        glow_k = glow_k or {}
        mask = np.zeros((H, W), np.uint8) if rim is not None else None
        Cm = cv.M(depth)
        for z, b, pts, col, a in self.shapes:
            if b in hide:
                continue
            L = M @ T[b]
            cv.poly(pts, np.clip(col * bright, 0, 1), a, depth, L)
            if mask is not None and a > 0.5:
                P = apply(Cm @ L, pts)
                cv2.fillPoly(mask, [np.round(P * 4).astype(np.int32)], 255, cv2.LINE_AA, shift=2)
        for b, x, y, r, col, k, key in self.glows:
            kk = k * glow_k.get(key, 1.0)
            if kk > 0.003:
                cv.glow(x, y, r, col, kk, depth, M @ T[b])
        if mask is not None:
            lx, ly, col, k = rim
            a2 = mask.astype(np.float32) / 255
            sh = np.zeros_like(a2)
            ix, iy = int(round(lx)), int(round(ly))
            ys0, ys1 = max(0, iy), min(H, H + iy)
            xs0, xs1 = max(0, ix), min(W, W + ix)
            sh[ys0 - iy:ys1 - iy, xs0 - ix:xs1 - ix] = a2[ys0:ys1, xs0:xs1]
            r = cv2.GaussianBlur(np.clip(a2 - sh, 0, 1), (0, 0), 1.0) * a2
            cv.glowbuf += r[..., None] * np.asarray(col, np.float32) * k
        return T


# ---------------------------------------------------------------- shape helpers
def seg(L, w0, w1, bend=0.0):
    """tapered limb quad along +x from 0 to L (bone points along +x)"""
    return [(0, -w0 / 2), (L * 0.5, -(w0 + w1) / 4 - bend), (L, -w1 / 2), (L, w1 / 2), (L * 0.5, (w0 + w1) / 4 - bend * 0.3), (0, w0 / 2)]


def seg_shadow(L, w0, w1, side=1):
    return [(0, side * w0 * 0.05), (L, side * w1 * 0.05), (L, side * w1 / 2), (L * 0.5, side * (w0 + w1) / 4), (0, side * w0 / 2)]


def limb_shapes(p, bone, L, w0, w1, base, dark, z, light=None, alpha=1.0, spikes=0, rng=None):
    p.shape(bone, seg(L, w0, w1), base, z, alpha)
    p.shape(bone, seg_shadow(L, w0, w1, 1), dark, z + 0.01, alpha)
    if light is not None:
        p.shape(bone, [(L * 0.1, -w0 * 0.42), (L * 0.85, -w1 * 0.4), (L * 0.6, -w1 * 0.15)], light, z + 0.02, alpha)
    p.shape(bone, [(L + w1 * 0.45 * math.cos(a), w1 * 0.45 * math.sin(a)) for a in np.linspace(0, TAU, 7)[:-1]], base, z + 0.005, alpha)
    for i in range(spikes):
        u = rng.uniform(0.15, 0.9)
        s = 1 if rng.random() > 0.5 else -1
        w = w0 + (w1 - w0) * u
        h = rng.uniform(0.5, 1.1) * w
        p.shape(bone, [(L * u - 3, s * w * 0.4), (L * u + 4, s * w * 0.4), (L * u + h * 0.6, s * (w * 0.4 + h))], dark, z + 0.003, alpha)


# ================================================================= IK + planted-foot gait
def ik2(p, pose, b1, b2, L1, L2, target, bend=1, ext=()):
    """2-bone IK in root space: b1,b2 rotate so the end of b2 reaches `target`.
    ext: [(bone, world_angle_deg)] bones after b2 held at a fixed world angle (feet, cannons, paws).
    Writes local angles into pose."""
    T = p.world(pose)
    par = p.bones[b1][0]
    Tp = T[par]
    pa = math.degrees(math.atan2(Tp[1, 0], Tp[0, 0]))
    hx, hy = T[b1][0, 2], T[b1][1, 2]
    dx, dy = target[0] - hx, target[1] - hy
    d = max(1e-3, min(math.hypot(dx, dy), (L1 + L2) * 0.999, ))
    d = max(d, abs(L1 - L2) + 1e-3)
    a = math.degrees(math.atan2(dy, dx))
    c1 = (L1 * L1 + d * d - L2 * L2) / (2 * L1 * d)
    th1 = a - bend * math.degrees(math.acos(max(-1, min(1, c1))))
    kx, ky = hx + L1 * math.cos(math.radians(th1)), hy + L1 * math.sin(math.radians(th1))
    th2 = math.degrees(math.atan2(target[1] - ky, target[0] - kx))
    pose[b1] = th1 - pa - p.bones[b1][3]
    pose[b2] = th2 - th1 - p.bones[b2][3]
    prev = th2
    for b, wa in ext:
        pose[b] = wa - prev - p.bones[b][3]
        prev = wa
    return pose


def gait_foot(s, stride, phase, duty=0.8, lift=20.0):
    """planted-foot step cycle. s = distance walked (body travels -x). Returns (dx, dy) of the foot
    relative to its neutral spot under the hip: constant in world space during stance, eased swing."""
    g = s / stride + phase
    c = math.floor(g)
    u = g - c
    plant = lambda k: stride * (k - phase + duty / 2)
    if u < duty:
        x, y = plant(c), 0.0
    else:
        k = ease_io((u - duty) / (1 - duty))
        x = plant(c) + stride * k
        y = -lift * math.sin(math.pi * k)
    return -(x - s), y


def walk_distance(t, speed, t_stop, stride, ease_t=0.5):
    """distance walked: constant speed, then eased to a stop on a value where every foot is planted
    (duty 0.8, phases 0/.25/.5/.75 -> all planted when s/stride = k + 0.02)."""
    raw = speed * t_stop
    k = math.floor(raw / stride)
    s_end = stride * (k + 0.02)
    if s_end < raw * 0.8:
        s_end += stride
    return _wd(t, speed, t_stop, ease_t, s_end)


def _wd(t, speed, t_stop, ease_t, s_end):
    # piecewise: linear up to t1, then quadratic ease-out reaching s_end at t_stop
    t1 = t_stop - ease_t
    v = s_end / (t1 + ease_t / 2)
    if t <= t1:
        return v * t
    if t >= t_stop:
        return s_end
    u = t - t1
    return v * t1 + v * u - v * u * u / (2 * ease_t)


# ================================================================= shingle hide helper
def inside(poly, x, y):
    c = cv2.pointPolygonTest(np.asarray(poly, np.float32).reshape(-1, 1, 2), (float(x), float(y)), False)
    return c >= 0


def shingles(p, bone, region, cols, z, rng, step=(30, 26), length=(34, 64), width=(22, 34), slant=8, alpha=1.0):
    """matted hide: overlapping jagged strips pointing down, laid in rows over a region polygon"""
    xs = [q[0] for q in region]; ys = [q[1] for q in region]
    y = min(ys)
    row = 0
    while y < max(ys):
        x = min(xs) + (row % 2) * step[0] * 0.5
        while x < max(xs):
            jx, jy = x + rng.uniform(-6, 6), y + rng.uniform(-5, 5)
            if inside(region, jx, jy):
                L = rng.uniform(*length)
                w = rng.uniform(*width)
                sl = rng.uniform(-slant, slant)
                col = cols[int(rng.integers(0, len(cols)))]
                p.shape(bone, [(jx - w / 2, jy), (jx + w / 2, jy - 3), (jx + w * 0.3 + sl * 0.5, jy + L * 0.6),
                               (jx + sl, jy + L), (jx - w * 0.2 + sl * 0.3, jy + L * 0.55), (jx - w * 0.45, jy + L * 0.7)],
                        col, z + row * 0.0005, alpha)
            x += step[0]
        y += step[1]
        row += 1


def tiles(p, bone, region, cols, seam, z, rng, size=24):
    """reptile scales: irregular polygon tiles with dark seams"""
    xs = [q[0] for q in region]; ys = [q[1] for q in region]
    p.shape(bone, region, seam, z)
    y = min(ys)
    row = 0
    while y < max(ys) + size:
        x = min(xs) + (row % 2) * size * 0.5
        while x < max(xs) + size:
            cx, cy = x + rng.uniform(-4, 4), y + rng.uniform(-4, 4)
            if inside(region, cx, cy):
                r = size * rng.uniform(0.42, 0.55)
                n = int(rng.integers(5, 7))
                a0 = rng.uniform(0, 1)
                pts = [(cx + r * rng.uniform(0.8, 1.15) * math.cos(a0 + TAU * i / n), cy + r * 0.85 * rng.uniform(0.8, 1.15) * math.sin(a0 + TAU * i / n)) for i in range(n)]
                p.shape(bone, pts, cols[int(rng.integers(0, len(cols)))], z + 0.001)
            x += size
        y += size * 0.8
        row += 1


# ================================================================= THE GLASSBACK
G_GROUND = 196.0


def build_glassback():
    p = Puppet()
    rng = np.random.default_rng(3)
    base, dark, lite = hexc('#3a3d42'), hexc('#26282c'), hexc('#55595f')
    seam = hexc('#1b1c1f')
    tones = [hexc('#3a3d42'), hexc('#44474c'), hexc('#4d5156'), hexc('#55595f'), hexc('#33363a')]
    belly = [hexc('#5e4a3c'), hexc('#6c5646'), hexc('#54423a')]
    glass, glass_l, glass_d = hexc('#7a8a92'), hexc('#bfcdd2'), hexc('#46545c')
    p.bone('pelvis', None, 0, 0)
    p.bone('chest', 'pelvis', -170, -6)
    p.bone('neck', 'chest', -150, -12)
    p.bone('head', 'neck', -92, 6)
    p.bone('jaw', 'head', -22, 18)
    p.bone('tongue', 'jaw', -120, -4)
    tails = []
    prev, x0 = 'pelvis', 70
    for i, L in enumerate((85, 80, 74, 66, 58, 50, 44)):
        n = f'tail{i}'
        p.bone(n, prev, x0, -2 if i == 0 else 0, 5 if i < 3 else -9)
        tails.append((n, L))
        prev, x0 = n, L
    # legs: upper/lower solved by IK, foot held flat (world angle 180 = claws forward)
    for side, z in (('far', -2.0), ('near', 3.0)):
        p.bone(f'fu_{side}', 'chest', -70, 44)
        p.bone(f'fl_{side}', f'fu_{side}', 84, 0)
        p.bone(f'ff_{side}', f'fl_{side}', 74, 0)
        p.bone(f'hu_{side}', 'pelvis', -30, 46)
        p.bone(f'hl_{side}', f'hu_{side}', 90, 0)
        p.bone(f'hf_{side}', f'hl_{side}', 78, 0)
        dim = 0.7 if side == 'far' else 1.0
        b, d, l = shade(base, dim), shade(dark, dim), shade(lite, dim)
        for up, lo, ft, L1, L2, w in ((f'fu_{side}', f'fl_{side}', f'ff_{side}', 84, 74, 1.0), (f'hu_{side}', f'hl_{side}', f'hf_{side}', 90, 78, 1.1)):
            limb_shapes(p, up, L1, 86 * w, 62 * w, b, d, z, None if side == 'far' else l)
            limb_shapes(p, lo, L2, 58 * w, 44 * w, b, d, z + 0.1, None if side == 'far' else l)
            for k in range(4):   # knuckle scales on the limbs
                p.shape(lo, [(L2 * 0.2 + k * 9, -14), (L2 * 0.2 + k * 9 + 8, -16), (L2 * 0.2 + k * 9 + 7, -2)], shade(d, 0.9), z + 0.11)
            # foot: thick pad + 4 long hooked pale claws pointing forward (+x of the foot bone)
            p.shape(ft, [(-14, -18), (30, -10), (40, 14), (-10, 16)], d, z + 0.2)
            for k in range(4):
                cy = -12 + k * 7
                cx = 30 - abs(k - 1.5) * 4
                cc = shade(hexc('#d2c8b4'), dim)
                p.shape(ft, [(cx, cy - 3), (cx + 16, cy - 2), (cx + 30, cy + 8), (cx + 14, cy + 4)], cc, z + 0.25)
    # body silhouette: thick, low-slung barrel; scale tiles over it, a brown belly band
    body_p = [(90, -46), (30, -92), (-80, -100), (-180, -98), (-300, -84), (-345, -46), (-340, 40), (-260, 74), (-100, 82), (40, 70), (95, 30)]
    p.shape('pelvis', body_p, base, 0)
    tiles(p, 'pelvis', [(85, -44), (30, -88), (-80, -96), (-180, -94), (-300, -80), (-340, -44), (-336, 10), (-200, 18), (-60, 22), (88, 8)], tones, seam, 0.01, rng, 26)
    tiles(p, 'pelvis', [(-336, 12), (-200, 20), (-60, 24), (88, 10), (92, 30), (40, 68), (-100, 80), (-260, 72), (-338, 40)], belly, hexc('#3a2e28'), 0.02, rng, 22)
    p.shape('pelvis', [(-180, -98), (-300, -84), (-320, -66), (-180, -84)], lite, 0.03)
    # neck + head
    neck_p = [(20, -84), (-60, -66), (-100, -44), (-104, 40), (-40, 56), (20, 70)]
    p.shape('neck', neck_p, base, 0.2)
    tiles(p, 'neck', [(15, -78), (-60, -62), (-98, -40), (-100, 8), (15, 14)], tones, seam, 0.21, rng, 22)
    tiles(p, 'neck', [(-100, 10), (15, 16), (18, 66), (-40, 52), (-102, 38)], belly, hexc('#3a2e28'), 0.215, rng, 20)
    p.shape('head', [(14, -52), (-30, -58), (-90, -44), (-140, -22), (-150, -4), (-144, 12), (-30, 20), (14, 34)], base, 0.3)
    tiles(p, 'head', [(10, -48), (-30, -54), (-90, -40), (-136, -20), (-140, 4), (10, 8)], tones, seam, 0.31, rng, 18)
    p.shape('head', [(-30, -58), (-90, -44), (-140, -22), (-80, -36), (-20, -44)], lite, 0.32)
    p.shape('head', [(-14, -42), (-54, -46), (-60, -36), (-18, -32)], dark, 0.33)        # heavy brow ridge
    p.shape('head', [(-40, -36), (-30, -40), (-24, -32), (-34, -28)], hexc('#111111'), 0.34)
    p.shape('head', [(-37, -35), (-31, -37), (-28, -32), (-34, -30)], AMBER, 0.35)
    p.shape('head', [(-148, -6), (-152, -2), (-146, 0)], hexc('#111111'), 0.34)
    for k in range(9):
        x = -140 + k * 14
        p.shape('head', [(x, 11), (x + 6, 11), (x + 3, 22)], hexc('#d8ccb4'), 0.36)
    p.shape('jaw', [(6, -6), (-112, -6), (-126, 2), (-104, 14), (6, 22)], dark, 0.28)
    p.shape('jaw', [(6, -6), (-112, -6), (-108, 0), (6, 4)], hexc('#3a1a18'), 0.285)
    for k in range(8):
        x = -112 + k * 14
        p.shape('jaw', [(x, -4), (x + 6, -4), (x + 3, -14)], hexc('#d8ccb4'), 0.29)
    p.shape('tongue', [(0, -2), (-62, -3), (-78, -13), (-66, -2), (-80, 7), (-62, 2), (0, 3)], hexc('#9a4a52'), 0.27)
    p.glow('head', -33, -33, 5, AMBER, 1.1, 'eye')
    p.glow('head', -33, -33, 16, AMBER, 0.35, 'eye')
    # tail: thick tapering, tiled, with large spikes toward the tip
    w = 120
    for i, (n, L) in enumerate(tails):
        w1 = max(14, w * 0.76)
        poly = [(0, -w / 2), (L + 6, -w1 / 2), (L + 6, w1 / 2), (0, w / 2)]
        p.shape(n, poly, base, -0.5 + i * 0.01)
        tiles(p, n, [(0, -w / 2), (L + 6, -w1 / 2), (L + 6, w1 * 0.1), (0, w * 0.1)], tones, seam, -0.495 + i * 0.01, rng, max(12, 22 - i * 2))
        p.shape(n, [(0, w * 0.1), (L + 6, w1 * 0.1), (L + 6, w1 / 2), (0, w / 2)], shade(dark, 0.95), -0.494 + i * 0.01)
        w = w1

    # crystal plates: irregular fractured translucent prisms, graded by size (largest mid-back)
    def plate(bn, x, y, h, wd, lean, z):
        j = rng.uniform(-0.18, 0.18)
        tip = (x + lean, y - h)
        sh = (x + wd * (0.3 + j), y - h * (0.55 - j))
        sl = (x - wd * (0.3 - j), y - h * (0.65 + j * 0.5))
        p.shape(bn, [(x - wd / 2, y + 8), sl, tip, sh, (x + wd / 2, y + 8)], glass, z, 0.6)
        p.shape(bn, [sl, tip, (x + lean * 0.4, y - h * 0.2), (x - wd * 0.25, y + 4)], glass_l, z + 0.001, 0.5)
        p.shape(bn, [tip, sh, (x + wd / 2, y + 8), (x + lean * 0.4, y - h * 0.2)], glass_d, z + 0.002, 0.62)
        for _ in range(2):   # fractures
            u0, u1 = rng.uniform(0.1, 0.5), rng.uniform(0.5, 0.9)
            ax, ay = x - wd * 0.3 + rng.uniform(0, wd * 0.6), y - h * u0
            bx, by = x + lean * u1 + rng.uniform(-6, 6), y - h * u1
            p.shape(bn, [(ax, ay), (bx, by), (bx + 1.6, by), (ax + 1.6, ay)], hexc('#2c3236'), z + 0.003, 0.55)
        p.shape(bn, [(x - wd * 0.1, y - h * 0.3), (x + wd * 0.1, y - h * 0.45), (x + wd * 0.12, y - h * 0.2)], AMBER, z + 0.004, 0.3)
    rows = [('pelvis', x, -88 - 6 * math.sin((x + 340) / 430 * math.pi), h) for x, h in
            [(-330, 40), (-300, 62), (-270, 86), (-240, 104), (-205, 120), (-170, 128), (-135, 118), (-100, 108), (-65, 98), (-30, 84), (5, 70), (40, 56), (70, 44)]]
    for i, (bn, x, y, h) in enumerate(rows):
        if i % 3 == 1 and rng.random() < 0.6:
            continue                                   # gaps between clusters
        hh = h * rng.uniform(0.7, 1.25)
        plate(bn, x + rng.uniform(-8, 8), y, hh, hh * rng.uniform(0.5, 0.75), hh * rng.uniform(0.35, 0.6), 0.4 + rng.uniform(0, 0.01))
        if h > 70 and rng.random() < 0.7:   # a smaller offset plate makes irregular clusters
            h2 = h * rng.uniform(0.4, 0.6)
            plate(bn, x + rng.uniform(12, 24), y + 8, h2, h2 * 0.6, h2 * 0.45, 0.405)
    for x, h in ((-10, 36), (-40, 26), (-70, 18)):
        plate('neck', x, -76 + (x + 10) * -0.1, h, h * 0.6, h * 0.2, 0.25)
    for i, (n, L) in enumerate(tails):
        hh = 34 + i * 5 if i < 5 else 52
        plate(n, L * 0.5, -(120 * 0.76 ** i) / 2 + 6, hh, 20 + i, 18 + i * 2, -0.3 + i * 0.01)
    return p.finalize()


def pose_glassback(p, t, walk_stop=1.6, raise_t0=1.6, raise_dur=1.0, flick_t=2.45, speed=70.0):
    """IK stalk walk (planted feet) -> stop -> head raise -> tongue flick; tail sway throughout.
    Returns (pose, s) where s = distance walked (local units) for moving the root."""
    stride = 95.0
    s = walk_distance(t, speed, walk_stop, stride)
    moving = 1.0 if t < walk_stop else 0.0
    r = ease_io((t - raise_t0) / raise_dur)
    ph = s / stride * TAU
    pose = {'pelvis': (0.8 * math.sin(ph * 2) * moving, 1, 1, 0, 2.5 * math.sin(ph * 2) * moving)}
    pose['chest'] = -1.5 * r + 1.2 * math.sin(ph) * moving
    pose['neck'] = 4 * r + 2 * math.sin(ph) * moving
    pose['head'] = (8 * r, 1.0, 1.0)
    pose['jaw'] = -(7 * ease_io((t - flick_t + 0.15) / 0.2) * (1 - ease_io((t - flick_t - 0.45) / 0.25)))
    fl = ease_io((t - flick_t) / 0.12) * (1 - ease_io((t - flick_t - 0.32) / 0.15))
    pose['tongue'] = (math.sin(t * 40) * 6 * fl, 0.12 + 0.88 * fl, 1)
    for i in range(7):
        pose[f'tail{i}'] = 4 * math.sin(t * 1.6 - i * 0.7 + s * 0.02) + (1.5 if i > 2 else 0)
    # lateral-sequence walk: near-hind 0, near-front .25, far-hind .5, far-front .75
    for side, oh, of, dxn in (('near', 0.0, 0.25, 0.0), ('far', 0.5, 0.75, 22.0)):
        for leg, ph0, hipb, L1, L2, Lf, b1, b2, b3 in (('f', of, 'chest', 84, 74, 56, f'fu_{side}', f'fl_{side}', f'ff_{side}'),
                                                       ('h', oh, 'pelvis', 90, 78, 58, f'hu_{side}', f'hl_{side}', f'hf_{side}')):
            T = p.world(pose)
            hx = T[b1][0, 2]
            fx, fy = gait_foot(s, stride, ph0, 0.8, 22)
            # neutral foot spot: slightly forward of / outside the hip, ankle at ground minus pad height
            ax = hx + (-46 if leg == 'f' else 22) + fx + dxn * 0.3
            ay = G_GROUND - 18 + fy
            ik2(p, pose, b1, b2, L1, L2, (ax, ay), bend=-1 if leg == 'f' else 1, ext=[(b3, 180.0 + (-10 * (fy < -1)))])
    return pose, s




# ================================================================= THE WEEPING MOTHER
M_GROUND = 440.0


def build_mother():
    p = Puppet()
    rng = np.random.default_rng(7)
    hide, hide_d, hide_l, hide_m = hexc('#4a3834'), hexc('#30241f'), hexc('#5e4842'), hexc('#3e2e2a')
    hides = [hide, hide_d, hide_l, hide_m, hide]
    fun, fun_d, fun_l = hexc('#cdbfa6'), hexc('#8c7b66'), hexc('#e8dcc6')
    bone_c = hexc('#d8ccb4')
    p.bone('torso', None, 0, 0)
    p.bone('neck', 'torso', -150, 10)
    p.bone('head', 'neck', -90, 40)
    p.bone('jaw_far', 'head', -40, 26)
    p.bone('jaw', 'head', -36, 30)
    p.bone('jaw2', 'jaw', -62, 4)
    # limbs: fore = upper/fore (IK) + paw; hind = thigh/shin (IK) + paw; fore ~1.4x hind
    for side, z, dim, dx in (('far', -2.0, 0.62, 24), ('near', 3.0, 1.0, 0)):
        p.bone(f'fa_{side}', 'torso', -120 + dx, 10)
        p.bone(f'fb_{side}', f'fa_{side}', 240, 0)
        p.bone(f'fp_{side}', f'fb_{side}', 225, 0)
        p.bone(f'ha_{side}', 'torso', 150 + dx, 70)
        p.bone(f'hb_{side}', f'ha_{side}', 170, 0)
        p.bone(f'hp_{side}', f'hb_{side}', 155, 0)
        b, d, l = shade(hide, dim), shade(hide_d, dim), shade(hide_l, dim)
        limb_shapes(p, f'fa_{side}', 240, 110, 74, b, d, z, None if side == 'far' else l)
        limb_shapes(p, f'fb_{side}', 225, 74, 48, b, d, z + 0.1, None if side == 'far' else l)
        limb_shapes(p, f'ha_{side}', 170, 130, 80, b, d, z - 0.5, None if side == 'far' else l)
        limb_shapes(p, f'hb_{side}', 155, 74, 50, b, d, z - 0.4)
        # matted fur on the limbs
        for bn, L, w in ((f'fa_{side}', 240, 110), (f'fb_{side}', 225, 74), (f'ha_{side}', 170, 130), (f'hb_{side}', 155, 74)):
            for u in np.linspace(0.08, 0.85, 5):
                for sg in (1, -1):
                    hl = rng.uniform(16, 38)
                    p.shape(bn, [(L * u - 12, sg * w * 0.36), (L * u + 14, sg * w * 0.36), (L * u + 18 + hl * 0.4, sg * (w * 0.36 + hl))],
                            shade(hides[int(rng.integers(0, 4))], dim), z + 0.05 + (0.06 if bn.startswith('fa') else 0))
        # paws: knuckled pad + 4 long hooked claws pointing along the paw bone (+x)
        for pb, sc in ((f'fp_{side}', 1.0), (f'hp_{side}', 0.8)):
            p.shape(pb, [(-14, -30 * sc), (44 * sc, -24 * sc), (54 * sc, 20 * sc), (-10, 30 * sc)], b, z + 0.2)
            p.shape(pb, [(-14, 0), (54 * sc, 0), (54 * sc, 20 * sc), (-10, 30 * sc)], d, z + 0.21)
            for k in range(4):
                y0 = (-20 + k * 13) * sc
                cc = shade(bone_c, 0.85 * dim)
                p.shape(pb, [(46 * sc, y0 - 5), (50 * sc, y0 + 5), (88 * sc, y0 + 10), (110 * sc, y0 + 34 * sc), (86 * sc, y0 + 18), (60 * sc, y0 + 6)], cc, z + 0.25)
    # torso: hump highest over the shoulders, emaciated tapering waist, narrow hip
    torso = [(-185, 40), (-205, -90), (-165, -215), (-105, -268), (-25, -250), (55, -196), (135, -126), (205, -56), (222, 30), (182, 96),
             (110, 70), (40, 44), (-40, 70), (-120, 110), (-170, 90)]
    p.shape('torso', torso, hide, 0)
    cx0, cy0 = np.mean([q[0] for q in torso]), np.mean([q[1] for q in torso])
    inset = [(cx0 + (x - cx0) * 0.95, cy0 + (y - cy0) * 0.95) for x, y in torso]
    shingles(p, 'torso', inset, [hide, hide_d, hide_l, hide_m, hide_m], 0.01, rng, step=(34, 30), length=(60, 110), width=(26, 36))
    top = sorted([q for q in torso if q[1] < -40], key=lambda q: q[0])

    def topline(x):
        for (x0, y0), (x1, y1) in zip(top, top[1:]):
            if x0 <= x <= x1:
                return y0 + (y1 - y0) * (x - x0) / (x1 - x0)
        return top[0][1] if x < top[0][0] else top[-1][1]
    # emaciated rib shadows on the flank
    for k in range(4):
        x = -40 + k * 34
        p.shape('torso', [(x, -40), (x + 9, -42), (x + 22, 36), (x + 12, 40)], hide_d, 0.3)
    # 20 hanging hide strips on sway bones along the chest, belly and rump
    strip_spots = [(-178, 30), (-168, 60), (-150, 90), (-125, 105), (-100, 95), (-70, 80), (-40, 66), (-10, 54), (20, 45), (50, 46),
                   (80, 60), (110, 72), (140, 90), (170, 100), (195, 80), (212, 40), (215, 0), (205, -40), (-160, 0), (-150, -40)]
    for i, (x, y) in enumerate(strip_spots):
        bn = p.bone(f'strip{i}', 'torso', x, y, 92 + rng.uniform(-10, 10))
        L = rng.uniform(40, 78)
        col = hides[i % 4]
        p.shape(bn, [(0, -12), (L * 0.6, -8), (L, -3), (L + 10, 2), (L * 0.7, 6), (L * 0.8, 10), (0, 12)], col, 0.4)
    # shelf fungus on the hump/back and chest
    def shelf(bn, s, z):
        p.shape(bn, [(-32 * s, 0), (-22 * s, -12 * s), (24 * s, -15 * s), (36 * s, -3 * s), (22 * s, 7 * s), (-22 * s, 7 * s)], fun, z)
        p.shape(bn, [(-32 * s, 0), (36 * s, -3 * s), (22 * s, 9 * s), (-22 * s, 9 * s)], fun_d, z + 0.001)
        p.shape(bn, [(-20 * s, -11 * s), (12 * s, -14 * s), (-4 * s, -6 * s)], fun_l, z + 0.002)
    for i, (x, dy, s) in enumerate([(-150, 18, 1.0), (-105, 14, 1.35), (-55, 12, 1.2), (0, 16, 1.0), (50, 18, 1.1), (100, 20, 0.85),
                                    (-80, 40, 0.8), (-20, 44, 0.75), (-130, 46, 0.7), (30, 46, 0.6)]):
        bn = p.bone(f'fung{i}', 'torso', x, topline(x) + dy)
        shelf(bn, s, 0.5 + i * 0.001)
    for i, (x, y, s) in enumerate([(-176, -20, 0.95), (-170, 10, 1.05), (-160, 40, 0.85), (-150, -50, 0.8), (-140, 66, 0.7)]):
        bn = p.bone(f'cfung{i}', 'torso', x, y)
        shelf(bn, s, 3.6 + i * 0.001)
    # neck (low, thrust forward) with shingled hide
    neck = [(30, -90), (-40, -60), (-100, -10), (-110, 70), (-40, 90), (30, 80)]
    p.shape('neck', neck, hide, 3.5)
    shingles(p, 'neck', [(25, -84), (-40, -54), (-96, -6), (-104, 60), (-40, 80), (25, 70)], [hide, hide_d, hide_m, hide_l], 3.51, rng,
             step=(26, 22), length=(30, 52), width=(20, 28))
    # mouth interior (visible as the jaw splits)
    p.shape('head', [(-24, 10), (-112, 22), (-104, 80), (-30, 64)], hexc('#140b0b'), 3.65)
    # segmented jaw: far mandible, near mandible, and the near front segment, fangs up
    for bn, sc, col, z in (('jaw_far', 0.9, shade(hide_d, 0.9), 3.66), ('jaw', 1.0, hide, 3.9)):
        p.shape(bn, [(6, -6), (-62 * sc, -2), (-62 * sc, 20), (6, 22)], col, z)
        p.shape(bn, [(6, 10), (-62 * sc, 12), (-62 * sc, 20), (6, 22)], hide_d, z + 0.001)
        for k in range(3):
            x = -14 - k * 17
            p.shape(bn, [(x, -2), (x - 8, -2), (x - 6, -28 - k * 4)], shade(bone_c, 0.9), z + 0.002)
    p.shape('jaw2', [(0, -8), (-54, -4), (-62, 6), (-52, 18), (0, 20)], hide_m, 3.91)
    p.shape('jaw2', [(0, 8), (-54, 10), (-52, 18), (0, 20)], hide_d, 3.911)
    for k in range(3):
        x = -8 - k * 15
        p.shape('jaw2', [(x, -6), (x - 7, -6), (x - 2, -36 - k * 3)], bone_c, 3.912)
    # skull: heavy brow, ragged ears, long snout, upper fangs hanging
    p.shape('head', [(30, -46), (10, -66), (-40, -60), (-90, -34), (-134, -8), (-136, 14), (-104, 24), (-20, 26), (34, 24)], hide, 4.0)
    p.shape('head', [(-90, -34), (-134, -8), (-136, 14), (-100, 2)], hide_l, 4.01)
    p.shape('head', [(-20, 26), (-104, 24), (-136, 14), (-100, 16), (-20, 14)], hide_d, 4.01)
    shingles(p, 'head', [(30, -40), (10, -60), (-20, -56), (-20, 10), (30, 18)], [hide, hide_d, hide_m], 4.015, rng,
             step=(18, 16), length=(18, 30), width=(14, 20))
    p.shape('head', [(-134, -10), (-144, 0), (-138, 12), (-126, 4)], hexc('#151010'), 4.02)
    p.shape('head', [(8, -64), (-4, -104), (-22, -60)], hide, 3.99)
    p.shape('head', [(26, -50), (34, -92), (12, -56)], hide_d, 3.98)
    p.shape('head', [(-34, -42), (-60, -32), (-44, -22), (-24, -30)], hexc('#1a1212'), 4.03)
    p.shape('head', [(-46, -36), (-40, -34), (-44, -28)], hexc('#f0e0c0'), 4.04)
    p.shape('head', [(-20, -56), (-68, -42), (-64, -34), (-22, -46)], hide_d, 4.05)
    for k in range(5):
        x = -118 + k * 20
        p.shape('head', [(x, 16), (x + 8, 16), (x + 2, 46 + (k % 2) * 14)], bone_c, 4.06)
    p.glow('head', -43, -32, 4, hexc('#f0e0c0'), 0.9, 'eye')
    p.glow('head', -43, -32, 12, hexc('#f0e0c0'), 0.25, 'eye')
    return p.finalize()


def pose_mother(p, t, cry_t0=1.3, cry_dur=1.2, walk_stop=1.2, speed=80.0):
    """slow planted-foot advance -> stops -> breathing, weight shift, head lifts as the jaw splits ~35 deg"""
    stride = 120.0
    s = walk_distance(t, speed, walk_stop, stride)
    moving = 1.0 if t < walk_stop else 0.0
    br = math.sin(t * TAU / 2.4)
    c = ease_io((t - cry_t0) / cry_dur)
    ph = s / stride * TAU
    pose = {'torso': (12 + 1.0 * br - 3 * c + 1.5 * math.sin(ph) * moving, 1.0, 1 + 0.015 * br, 0, -6 * c + 4 * math.sin(ph * 2) * moving)}
    pose['neck'] = 16 + 2 * br + 10 * c
    pose['head'] = -8 + 12 * c
    pose['jaw'] = -35 * c
    pose['jaw2'] = -18 * c
    pose['jaw_far'] = (-24 * c, 1, 1, 10 * c, 0)
    for i in range(20):
        pose[f'strip{i}'] = 7 * math.sin(t * 2.0 + i * 0.9) + 4 * c + 6 * math.sin(ph + i) * moving
    for i in range(10):
        k = 1 + 0.03 * math.sin(t * 3 + i)
        pose[f'fung{i}'] = (0, k, k)
    for side, oh, of in (('near', 0.0, 0.25), ('far', 0.5, 0.75)):
        for leg, ph0, L1, L2, b1, b2, b3, fwa in (('f', of, 240, 225, f'fa_{side}', f'fb_{side}', f'fp_{side}', 150.0),
                                                  ('h', oh, 170, 155, f'ha_{side}', f'hb_{side}', f'hp_{side}', 160.0)):
            T = p.world(pose)
            hx = T[b1][0, 2]
            fx, fy = gait_foot(s, stride, ph0, 0.8, 30)
            if leg == 'f':
                ax = hx - 200 + fx - 8 * c * (side == 'near')
                ay = M_GROUND - 52 + fy
                # 3-joint forelimb with a bend: elbow points back
                ik2(p, pose, b1, b2, L1, L2, (ax, ay), bend=-1, ext=[(b3, fwa - 6 * c)])
            else:
                ax = hx + 10 + fx
                ay = M_GROUND - 40 + fy
                ik2(p, pose, b1, b2, L1, L2, (ax, ay), bend=1, ext=[(b3, fwa)])
    return pose, s




# ================================================================= THE LANTERN WIDOW
def build_widow():
    p = Puppet()
    rng = np.random.default_rng(11)
    leg, leg_d, leg_l = hexc('#3a2c22'), hexc('#1e1612'), hexc('#56412f')
    shell, shell_d = hexc('#2e241c'), hexc('#1a140f')
    p.bone('ceph', None, 0, 0)
    p.bone('abd', 'ceph', 0, -70)
    # abdomen: translucent membrane (facets), glowing organisms, dark veins
    R = 165
    ring = [(R * 0.95 * math.cos(a), -R * 0.9 + R * 1.05 * math.sin(a)) for a in np.linspace(0, TAU, 15)[:-1]]
    p.shape('abd', ring, hexc('#5a3a16'), -3, 0.95)
    for i in range(len(ring)):
        a, b = ring[i], ring[(i + 1) % len(ring)]
        c = (a[0] * 0.55, -R * 0.9 + (a[1] + R * 0.9) * 0.55)
        d = (b[0] * 0.55, -R * 0.9 + (b[1] + R * 0.9) * 0.55)
        col = mix(hexc('#7a5020'), hexc('#a87430'), (math.sin(i * 1.7) + 1) / 2)
        p.shape('abd', [a, b, d, c], col, -2.9, 0.9)
    p.shape('abd', [(x * 0.55, -R * 0.9 + (y + R * 0.9) * 0.55) for x, y in ring], hexc('#c8922e'), -2.85, 0.95)
    orgs = [(-40, -170, 34), (30, -200, 30), (55, -130, 36), (-60, -100, 30), (0, -110, 26), (-10, -250, 24), (70, -240, 20), (-80, -200, 22)]
    for i, (x, y, r) in enumerate(orgs):
        bn = p.bone(f'org{i}', 'abd', x, y)
        p.shape(bn, [(r * math.cos(a), r * math.sin(a)) for a in np.linspace(0, TAU, 9)[:-1]], hexc('#ffd56a'), -2.8)
        p.shape(bn, [(r * 0.5 * math.cos(a) - r * 0.2, r * 0.5 * math.sin(a) - r * 0.2) for a in np.linspace(0, TAU, 7)[:-1]], hexc('#fff0b8'), -2.79)
        p.glow(bn, 0, 0, r * 1.2, AMBER, 0.22, 'abd')
    for k in range(5):   # veins / internal branches
        a0 = -math.pi / 2 + (k - 2) * 0.55
        x0, y0 = 0, -20
        x1, y1 = R * 0.85 * math.cos(a0), -R * 0.9 + R * 0.95 * math.sin(a0)
        p.shape('abd', [(x0 - 3, y0), (x1, y1), (x1 + 4, y1 + 3), (x0 + 3, y0)], hexc('#3a2410'), -2.7, 0.8)
        mx, my = (x0 + x1) * 0.55, (y0 + y1) * 0.55
        p.shape('abd', [(mx, my), (mx + 40 * math.cos(a0 + 0.8), my + 40 * math.sin(a0 + 0.8)), (mx + 3, my + 3)], hexc('#3a2410'), -2.7, 0.8)
    p.shape('abd', [(-R * 0.9, -R * 0.6), (-R * 0.6, -R * 1.65), (-R * 0.2, -R * 1.85), (-R * 0.5, -R * 1.4)], hexc('#f8e8c0'), -2.6, 0.35)
    p.glow('abd', 0, -R * 0.9, R * 0.9, AMBER, 0.2, 'abd')
    p.glow('abd', 0, -R * 0.9, R * 2.4, AMBER, 0.1, 'abd')
    # pedicel + cephalothorax: angular dark shield with a ring of amber eyes
    p.shape('ceph', [(-22, -80), (22, -80), (26, -40), (-26, -40)], shell_d, -1)
    p.shape('ceph', [(-70, -40), (-40, -78), (40, -78), (70, -40), (64, 20), (30, 56), (-30, 56), (-64, 20)], shell, 2)
    p.shape('ceph', [(0, -78), (40, -78), (70, -40), (64, 20), (30, 56), (0, 40)], shell_d, 2.01)
    p.shape('ceph', [(-40, -78), (0, -78), (-10, -30), (-50, -40)], hexc('#4a3a2c'), 2.02)
    eyes = [(-26, 12), (-10, 18), (10, 18), (26, 12), (-16, 0), (16, 0), (-34, -4), (34, -4)]
    for i, (x, y) in enumerate(eyes):
        r = 6 if i < 4 else 4
        p.shape('ceph', [(x + r * math.cos(a), y + r * math.sin(a)) for a in np.linspace(0, TAU, 7)[:-1]], AMBER, 2.1)
        p.glow('ceph', x, y, r * 0.9, AMBER, 0.9, 'eyes')
    # chelicerae / fangs
    for s in (-1, 1):
        bn = p.bone(f'chel{s}', 'ceph', 14 * s, 44)
        p.shape(bn, [(-12 * s, 0), (14 * s, 0), (10 * s, 40), (2 * s, 70), (-6 * s, 38)], shell, 2.2)
        p.shape(bn, [(2 * s, 0), (14 * s, 0), (10 * s, 40), (2 * s, 70)], shell_d, 2.21)
    # 8 legs: femur (up-out), tibia (down-out), metatarsus (down); branch-like with spikes and knobs
    for side in (-1, 1):
        for k in range(4):
            ax, ay = side * (40 + 6 * k), -40 + k * 26
            z = 1.0 if k in (1, 2) else 0.5
            f = p.bone(f'fem{side}{k}', 'ceph', ax, ay)
            Lf, Lt, Lm = 360 - k * 20, 390 - k * 22, 230 - k * 10
            tb = p.bone(f'tib{side}{k}', f, Lf, 0)
            mt = p.bone(f'met{side}{k}', tb, Lt, 0)
            limb_shapes(p, f, Lf, 30, 22, leg, leg_d, z, leg_l, spikes=5, rng=rng)
            limb_shapes(p, tb, Lt, 22, 15, leg, leg_d, z + 0.1, leg_l, spikes=5, rng=rng)
            limb_shapes(p, mt, Lm, 14, 5, leg_d, shade(leg_d, 0.7), z + 0.2, spikes=3, rng=rng)
    return p.finalize()


LEG_BASE = {0: (-66, 0, 0), 1: (-48, 0, 0), 2: (-30, 0, 0), 3: (-12, 0, 0)}


def pose_widow(t, desc_t0=0.0, desc_dur=1.8, drop=260):
    """descending on silk, legs flexing in then reaching out on arrival, abdomen pulse"""
    d = ease_io((t - desc_t0) / desc_dur)
    flex = math.sin(math.pi * clamp01((t - desc_t0) / (desc_dur + 0.4)))
    pulse = math.sin(math.pi * clamp01((t - 1.0) / 1.6)) ** 2
    pose = {'ceph': (1.5 * S(t * 1.7), 1, 1, 0, -drop * (1 - d)), 'abd': (0.8 * S(t * 1.3), 1 + 0.06 * pulse, 1 + 0.06 * pulse)}
    for side in (-1, 1):
        for k in range(4):
            f0, t0, m0 = LEG_BASE[k]
            # femur angle measured from +x; mirror for the left side
            fa = f0 - 16 * flex - 4 * S(t * 2 + k)          # femur up-out; flexes up (legs draw in) while descending
            ta = 100 + 4 * k + 22 * flex + 4 * S(t * 2.3 + k * 0.7)
            ma = 18 + 14 * flex
            if side < 0:
                pose[f'fem{side}{k}'] = 180 - fa
                pose[f'tib{side}{k}'] = -ta
                pose[f'met{side}{k}'] = -ma
            else:
                pose[f'fem{side}{k}'] = fa
                pose[f'tib{side}{k}'] = ta
                pose[f'met{side}{k}'] = ma
    for i in range(8):
        pose[f'org{i}'] = (0, 1 + 0.12 * pulse * (0.6 + 0.4 * S(i)), 1 + 0.12 * pulse * (0.6 + 0.4 * S(i)))
    pose['chel-1'] = -6 * pulse
    pose['chel1'] = 6 * pulse
    return pose, pulse, d


# ================================================================= THE HOLLOW STAG
S_GROUND = 372.0


def antler(p, bn, z, col, col_d, rng, scale=1.0, flip=1):
    """huge twisted branching antler: a main beam sweeping up and back with tines, recursive forks"""
    def branch(x, y, ang, L, w, depth, curl):
        if depth == 0 or L < 12:
            return
        segs = 4
        for s in range(segs):
            a = ang + curl * s + rng.uniform(-10, 10)
            ex, ey = x + L / segs * math.cos(math.radians(a)), y + L / segs * math.sin(math.radians(a))
            w2 = w * 0.86
            nx, ny = -math.sin(math.radians(a)), math.cos(math.radians(a))
            p.shape(bn, [(x + nx * w / 2, y + ny * w / 2), (ex + nx * w2 / 2, ey + ny * w2 / 2), (ex - nx * w2 / 2, ey - ny * w2 / 2), (x - nx * w / 2, y - ny * w / 2)], col, z)
            p.shape(bn, [(x + nx * w / 2, y + ny * w / 2), (ex + nx * w2 / 2, ey + ny * w2 / 2), (ex, ey), (x, y)], col_d, z + 0.001)
            p.shape(bn, [(ex + nx * w2 * 0.6, ey + ny * w2 * 0.6), (ex - nx * w2 * 0.6, ey - ny * w2 * 0.6), (ex + nx * w2 * 0.1, ey + ny * w2 * 0.1 + 2)], col, z + 0.0005)
            if s in (1, 2, 3) and depth > 1:
                side = -1 if (s % 2) else 1
                branch(ex, ey, a + side * rng.uniform(40, 62), L * rng.uniform(0.38, 0.55), w2 * 0.66, depth - 1, -side * rng.uniform(4, 9))
            x, y, w = ex, ey, w2
        p.shape(bn, [(x - w / 2, y), (x + w / 2, y), (x + 10 * math.cos(math.radians(ang + curl * 4)), y + 10 * math.sin(math.radians(ang + curl * 4)))], col, z)
    # main beam: up, sweeping back (+x) with a twist
    branch(0, 0, -62 - 20 * flip, 250 * scale, 28 * scale, 4, 8)


def build_stag():
    p = Puppet()
    rng = np.random.default_rng(5)
    hide, hide_d, hide_g, hide_l = hexc('#4a3a32'), hexc('#2e231e'), hexc('#6a5e56'), hexc('#5a4840')
    hides = [hide, hide_d, hide_g, hide_l]
    bone_c, bone_d, bone_l = hexc('#b3a998'), hexc('#7a7266'), hexc('#d2c8b6')
    ant, ant_d = hexc('#7e6a5a'), hexc('#4e4036')
    legc, legc_d = hexc('#3e302a'), hexc('#221a16')
    p.bone('body', None, 0, 0)
    p.bone('neck', 'body', -150, -40)
    p.bone('skull', 'neck', -95, -150)
    p.bone('ant_far', 'skull', 22, -40)
    p.bone('ant_near', 'skull', 8, -44)
    # long legs: upper + lower solved by IK, cannon + hoof held at fixed world angles (reverse joint)
    for side, z, dim, dx in (('far', -3.0, 0.62, 26), ('near', 3.0, 1.0, 0)):
        for leg, x0, y0 in (('f', -120 + dx, 60), ('h', 135 + dx, 30)):
            a = p.bone(f'{leg}1_{side}', 'body', x0, y0)
            b = p.bone(f'{leg}2_{side}', a, 110 if leg == 'h' else 100, 0)
            c = p.bone(f'{leg}3_{side}', b, 115 if leg == 'h' else 110, 0)
            d = p.bone(f'{leg}4_{side}', c, 110 if leg == 'h' else 100, 0)
            lc, ld = shade(legc, dim), shade(legc_d, dim)
            L1, L2, L3 = (110, 115, 110) if leg == 'h' else (100, 110, 100)
            limb_shapes(p, a, L1, 74 if leg == 'h' else 56, 34, lc, ld, z, None if side == 'far' else shade(hide_g, 0.75))
            limb_shapes(p, b, L2, 30, 20, lc, ld, z + 0.1)
            limb_shapes(p, c, L3, 20, 15, shade(hide_g, 0.55 * dim), ld, z + 0.2)
            p.shape(d, [(-6, -11), (22, -13), (28, 12), (-4, 11)], hexc('#151110'), z + 0.3)
            for u in (0.2, 0.5, 0.8):     # torn strips off the upper leg
                p.shape(a, [(L1 * u - 8, 14), (L1 * u + 10, 14), (L1 * u + 4, 14 + rng.uniform(26, 50))], hides[int(rng.integers(0, 4))] * dim, z + 0.05)
    # tapered barrel: deep chest in front, narrowing waist, haunch
    body = [(-200, -40), (-150, -100), (-40, -108), (90, -96), (190, -80), (225, -30), (205, 40), (140, 50), (60, 30), (-40, 70), (-140, 110), (-200, 60)]
    p.shape('body', body, hexc('#140e0c'), 0)
    # hollow ribcage (front half, open) with the amber core
    p.glow('body', -70, 0, 60, AMBER, 0.7, 'core')
    p.glow('body', -70, 0, 150, AMBER, 0.2, 'core')
    for i, (x, y, r) in enumerate([(-90, 10, 20), (-50, 20, 15), (-70, -20, 13), (-30, -5, 11), (-110, 40, 11), (-60, 50, 10)]):
        bn = p.bone(f'core{i}', 'body', x, y)
        p.shape(bn, [(r * math.cos(a), r * math.sin(a)) for a in np.linspace(0, TAU, 7)[:-1]], hexc('#f0b040'), 0.1)
        p.shape(bn, [(r * 0.5 * math.cos(a) - r * 0.2, r * 0.5 * math.sin(a) - r * 0.2) for a in np.linspace(0, TAU, 6)[:-1]], hexc('#ffe39a'), 0.11)
    for k in range(7):     # curved ribs, deepest at the front
        x = -170 + k * 24
        depth = 150 - k * 9
        top = -96
        pts_l = [(x, top), (x - 16, top + depth * 0.35), (x - 10, top + depth * 0.75), (x + 6, top + depth)]
        pts_r = [(x + 16, top + depth), (x + 4, top + depth * 0.75), (x - 2, top + depth * 0.35), (x + 12, top)]
        p.shape('body', pts_l + pts_r, bone_c, 1.0)
        p.shape('body', [(x + 5, top), (x - 6, top + depth * 0.35), (x, top + depth * 0.75), (x + 12, top + depth), (x + 16, top + depth),
                         (x + 4, top + depth * 0.75), (x - 2, top + depth * 0.35), (x + 12, top)], bone_d, 1.01)
    p.shape('body', [(-200, -110), (210, -92), (210, -74), (-200, -90)], bone_d, 1.02)    # spine
    # layered torn hide: shoulder mantle, back, rump (leaves the ribcage open)
    mantle = [(-210, -110), (-130, -118), (-150, -60), (-185, 40), (-215, 20)]
    back = [(-40, -116), (230, -94), (232, -20), (40, -40), (-20, -70)]
    rump = [(60, -50), (232, -30), (215, 46), (140, 56), (70, 30)]
    for poly in (mantle, back, rump):
        p.shape('body', poly, hide, 1.1)
    shingles(p, 'body', mantle, hides, 1.11, rng, step=(30, 30), length=(60, 110), width=(22, 32), slant=4)
    shingles(p, 'body', back, hides, 1.12, rng, step=(30, 28), length=(50, 95), width=(22, 32), slant=4)
    shingles(p, 'body', rump, hides, 1.13, rng, step=(30, 28), length=(55, 100), width=(22, 32), slant=4)
    strip_spots = [(-200, 20), (-185, 50), (-165, 70), (-20, -60), (10, -50), (40, -40), (80, 10), (110, 30), (150, 48), (185, 44), (215, 30), (225, 0)]
    for i, (x, y) in enumerate(strip_spots):
        bn = p.bone(f'strip{i}', 'body', x, y, 90 + rng.uniform(-8, 8))
        L = rng.uniform(80, 140)
        col = hides[i % 4]
        p.shape(bn, [(0, -11), (L * 0.5, -7), (L, -2), (L + 12, 1), (L * 0.75, 5), (L * 0.85, 9), (0, 11)], col, 1.2)
    # fibrous tendrils along the back
    for i, x in enumerate((-90, -40, 10, 60, 110, 160)):
        bn = p.bone(f'ten{i}', 'body', x, -104, -100 + i * 9)
        L = 80 + 30 * (i % 2)
        p.shape(bn, [(0, -3), (L * 0.3, -7), (L * 0.55, 3), (L * 0.8, -4), (L, 0), (L, 3), (L * 0.8, -1), (L * 0.55, 7), (L * 0.3, -3), (0, 3)], hexc('#6a6058'), 0.9)
    # neck: thick, layered strips
    neck = [(50, 30), (20, -60), (-60, -170), (-125, -165), (-120, -70), (-40, 60)]
    p.shape('neck', neck, hide, 2.0)
    shingles(p, 'neck', [(44, 24), (16, -60), (-58, -162), (-118, -158), (-114, -70), (-40, 50)], hides, 2.01, rng,
             step=(28, 28), length=(50, 90), width=(20, 28), slant=6)
    for i in range(6):
        bn = p.bone(f'nstrip{i}', 'neck', -118 + i * 26, -120 + i * 30, 96)
        p.shape(bn, [(0, -8), (54 + i * 6, -2), (62 + i * 6, 4), (0, 8)], hides[i % 4], 2.1)
    # skull: elongated, faceted, pointing forward-down; sockets with amber eyes
    p.shape('skull', [(44, -44), (22, -66), (-30, -62), (-76, -26), (-160, 64), (-172, 86), (-150, 94), (-64, 44), (10, 22), (44, 2)], bone_c, 4.0)
    p.shape('skull', [(-30, -62), (-76, -26), (-160, 64), (-64, 10), (0, -44)], bone_l, 4.01)
    p.shape('skull', [(10, 22), (-64, 44), (-150, 94), (-108, 54), (-22, 12)], bone_d, 4.01)
    p.shape('skull', [(22, -66), (44, -44), (10, -36)], bone_d, 4.01)
    p.shape('skull', [(-28, -32), (-58, -20), (-50, 4), (-20, -8)], hexc('#120c0a'), 4.02)
    p.shape('skull', [(-42, -20), (-33, -18), (-37, -9)], AMBER, 4.03)
    p.shape('skull', [(-118, 32), (-140, 54), (-126, 58), (-106, 40)], hexc('#120c0a'), 4.02)
    p.shape('skull', [(-90, 20), (-100, 30), (-80, 30)], bone_d, 4.02)
    for k in range(5):
        x = -150 + k * 15
        p.shape('skull', [(x, 78 - k * 7), (x + 8, 74 - k * 7), (x + 7, 90 - k * 7)], bone_l, 4.03)
    p.shape('skull', [(24, -54), (66, -86), (50, -42)], bone_d, 3.99)
    p.glow('skull', -37, -15, 6, AMBER, 1.2, 'eye')
    p.glow('skull', -37, -15, 18, AMBER, 0.4, 'eye')
    antler(p, 'ant_far', 3.5, shade(ant, 0.7), shade(ant_d, 0.7), np.random.default_rng(21), 1.0, 1)
    antler(p, 'ant_near', 4.5, ant, ant_d, np.random.default_rng(22), 1.06, -1)
    return p.finalize()


def pose_stag(p, t, walk_stop=2.0, turn_t0=1.9, turn_dur=1.2, speed=75.0):
    """IK walk on reverse-jointed legs with planted hooves, stops, then turns its skull; strips sway"""
    stride = 150.0
    s = walk_distance(t, speed, walk_stop, stride)
    moving = 1.0 if t < walk_stop else 0.0
    ph = s / stride * TAU
    tr = ease_io((t - turn_t0) / turn_dur)
    br = math.sin(t * TAU / 2.6)
    pose = {'body': (0.8 * math.sin(ph * 2) * moving, 1, 1 + 0.01 * br, 0, 4 * math.sin(ph * 2) * moving)}
    pose['neck'] = 2 * math.sin(ph * 2) * moving + 6 * tr
    pose['skull'] = (-4 + 16 * tr, 1.05 * (1 - 0.16 * tr), 1.05)
    pose['ant_far'] = 2 * math.sin(t * 1.3)
    pose['ant_near'] = -2 * math.sin(t * 1.3)
    for i in range(12):
        pose[f'strip{i}'] = 8 * math.sin(t * 2.2 + i * 0.8) + 8 * math.sin(ph + i) * moving
    for i in range(6):
        pose[f'nstrip{i}'] = 7 * math.sin(t * 2.0 + i)
        pose[f'ten{i}'] = 6 * math.sin(t * 1.4 + i * 1.1)
    for i in range(6):
        k = 1 + 0.15 * math.sin(t * 3 + i)
        pose[f'core{i}'] = (0, k, k)
    for side, oh, of in (('near', 0.0, 0.25), ('far', 0.5, 0.75)):
        for leg, ph0, L1, L2, L3 in (('f', of, 100, 110, 100), ('h', oh, 110, 115, 110)):
            b1, b2, b3, b4 = f'{leg}1_{side}', f'{leg}2_{side}', f'{leg}3_{side}', f'{leg}4_{side}'
            T = p.world(pose)
            hx = T[b1][0, 2]
            fx, fy = gait_foot(s, stride, ph0, 0.8, 34)
            lifting = fy < -1
            # cannon slants: hind cannon forward-down (reverse-jointed hock behind), front near vertical
            ca = (100.0 if leg == 'h' else 88.0) - (18 if lifting and leg == 'f' else 0) + (14 if lifting and leg == 'h' else 0)
            hoof_x = hx + (-20 if leg == 'h' else 0) + fx
            hoof_y = S_GROUND - 10 + fy
            jx = hoof_x - L3 * math.cos(math.radians(ca))
            jy = hoof_y - L3 * math.sin(math.radians(ca))
            ik2(p, pose, b1, b2, L1, L2, (jx, jy), bend=1 if leg == 'h' else -1, ext=[(b3, ca), (b4, 175.0)])
    return pose, s, 0.8 + 0.2 * br

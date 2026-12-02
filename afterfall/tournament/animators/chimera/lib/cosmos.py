"""Procedural (numpy) renderers: starfield, Earth, burning meteor, impact flash and shockwave."""
import math, os
import numpy as np
import cv2
from .common import W, H, CACHE, value_noise, poly, blur, add_glow, hexc

_cache = {}


def stars(seed=3, n=900, w=W + 200, h=H + 200):
    k = ('stars', seed)
    if k in _cache:
        return _cache[k]
    rng = np.random.default_rng(seed)
    img = np.zeros((h, w, 3), np.float32)
    neb = value_noise(w, h, 220, seed, 5)
    neb2 = value_noise(w, h, 90, seed + 1, 4)
    img += (np.clip(neb - 0.45, 0, 1) * 0.18)[..., None] * np.array([0.25, 0.35, 0.55], np.float32)
    img += (np.clip(neb2 - 0.55, 0, 1) * 0.12)[..., None] * np.array([0.45, 0.25, 0.25], np.float32)
    img += np.array([0.035, 0.04, 0.06], np.float32)
    for _ in range(n):
        x, y = rng.integers(0, w), rng.integers(0, h)
        b = rng.uniform(0.15, 0.9) ** 2
        c = np.array([0.85, 0.85, 1.0]) if rng.random() < 0.7 else np.array([1.0, 0.85, 0.7])
        r = 1 if rng.random() < 0.93 else 2
        cv2.circle(img, (int(x), int(y)), r - 1 if r > 1 else 0, tuple(float(v) for v in c * b), -1, cv2.LINE_AA)
    _cache[k] = img
    return img


def earth(r, light=(-0.6, -0.45, 0.65), seed=11):
    """Flat-shaded faceted globe (cut-paper bands) with atmosphere glow. Returns (rgb, alpha) size 2.6r."""
    k = ('earth', r)
    if k in _cache:
        return _cache[k]
    S = int(r * 2.6)
    c = S / 2
    y, x = np.mgrid[0:S, 0:S].astype(np.float32)
    nx, ny = (x - c) / r, (y - c) / r
    d2 = nx ** 2 + ny ** 2
    inside = d2 <= 1
    nz = np.sqrt(np.clip(1 - d2, 0, 1))
    lon = np.arctan2(nx, nz)
    lat = np.arcsin(np.clip(ny, -1, 1))
    # continents from noise sampled on lon/lat
    TW, TH = 512, 256
    tex = value_noise(TW, TH, 60, seed, 5)
    u = ((lon / (2 * np.pi) + 0.5 + 0.2) % 1 * (TW - 1)).astype(np.int32)
    v = ((lat / np.pi + 0.5) * (TH - 1)).astype(np.int32)
    land = tex[v, u] > 0.53
    cloud = value_noise(TW, TH, 25, seed + 4, 4)[v, u] > 0.62
    L = np.array(light, np.float32)
    L /= np.linalg.norm(L)
    lam = np.clip(nx * L[0] + ny * L[1] + nz * L[2], 0, 1)
    # posterize the light into 3 hard bands (2-3 tones per shape)
    band = np.where(lam > 0.55, 1.0, np.where(lam > 0.18, 0.62, 0.22)).astype(np.float32)
    ocean = np.array(hexc('#2b4f6e'), np.float32) / 255
    landc = np.array(hexc('#5b5a44'), np.float32) / 255
    col = np.where(land[..., None], landc, ocean)
    col = np.where(cloud[..., None], np.array([0.78, 0.8, 0.8], np.float32), col)
    rgb = col * band[..., None]
    a = np.clip((1 - np.sqrt(d2)) * r * 1.5, 0, 1) * inside
    # atmosphere rim glow (soft = glow element)
    rim = np.exp(-((np.sqrt(d2) - 1.0) * r / (r * 0.06)) ** 2) * 0.9
    rimc = np.array([0.35, 0.6, 0.95], np.float32)
    lit_side = np.clip(0.3 + (nx * L[0] + ny * L[1]) * 0.9, 0, 1)
    glow = rim[..., None] * rimc * lit_side[..., None]
    out = (rgb * a[..., None]).astype(np.float32)
    _cache[k] = (out, a.astype(np.float32), glow.astype(np.float32))
    return _cache[k]


def meteor_shape(seed=5, n=11):
    rng = np.random.default_rng(seed)
    angs = np.sort(rng.uniform(0, 2 * np.pi, n))
    rads = rng.uniform(0.86, 1.02, n)
    return angs, rads


def draw_meteor(f, cx, cy, r, t, tail_dir=(-1, -0.6), tail_len=6.0, heat=1.0, seed=5, glow_strength=1.0):
    """Burning faceted rock: dark core facets, hot rim facing travel direction, additive amber/red glow, ember tail."""
    h, w = f.shape[:2]
    td = np.array(tail_dir, np.float64)
    td /= np.linalg.norm(td)
    glow = np.zeros((h // 1, w // 1, 3), np.float32)
    # ember tail: streaks of particles behind
    rng = np.random.default_rng(seed + 100)
    N = 220
    base = rng.uniform(0, 1, N)
    spread = rng.normal(0, 1, N)
    speed = rng.uniform(0.6, 1.4, N)
    perp = np.array([-td[1], td[0]])
    for i in range(N):
        s = (base[i] + t * 0.35 * speed[i]) % 1.0
        d = s * tail_len * r
        wobble = spread[i] * r * (0.25 + 0.9 * s)
        px = cx + td[0] * d + perp[0] * wobble
        py = cy + td[1] * d + perp[1] * wobble
        if not (-50 < px < w + 50 and -50 < py < h + 50):
            continue
        fade = (1 - s) ** 1.5
        col = (1.0 * fade, (0.55 - 0.35 * s) * fade, 0.12 * fade * (1 - s))
        rad = max(1, int(r * (0.22 + 0.25 * (1 - s))))
        cv2.circle(glow, (int(px), int(py)), rad, col, -1, cv2.LINE_AA)
    # core glow
    cv2.circle(glow, (int(cx), int(cy)), int(r * 1.9), (1.0, 0.45, 0.12), -1, cv2.LINE_AA)
    cv2.circle(glow, (int(cx), int(cy)), int(r * 1.25), (1.0, 0.75, 0.35), -1, cv2.LINE_AA)
    f = add_glow(f, glow, max(4, r * 0.9), 0.9 * heat * glow_strength)
    f = add_glow(f, glow, max(10, r * 3.0), 0.55 * heat * glow_strength)
    # rock facets
    angs, rads = meteor_shape(seed, 18 if r > 60 else 11)
    rot = t * 0.15
    pts = [(cx + math.cos(a + rot) * r * rr, cy + math.sin(a + rot) * r * rr) for a, rr in zip(angs, rads)]
    u8 = np.zeros((h, w, 3), np.uint8)
    m8 = np.zeros((h, w), np.uint8)
    poly(u8, pts, (46, 34, 30))
    poly(m8, pts, (255,))
    # facets: fan triangles with alternating tones; hot side facing -tail
    fwd = -td
    for i in range(len(pts)):
        p0, p1 = pts[i], pts[(i + 1) % len(pts)]
        mid = ((p0[0] + p1[0]) / 2 - cx, (p0[1] + p1[1]) / 2 - cy)
        nrm = math.hypot(*mid) + 1e-6
        dot = (mid[0] * fwd[0] + mid[1] * fwd[1]) / nrm
        inner = (cx + fwd[0] * r * 0.15, cy + fwd[1] * r * 0.15)
        if dot > 0.3:
            col = (255, min(255, int(205 * heat)), int(130 * heat))
        elif dot > -0.3:
            col = (min(255, int(215 * heat)), int(100 * heat), 36)
        elif dot > -0.5:
            col = (70 + 8 * (i % 2), 44 + 4 * (i % 2), 34)
        else:
            col = (40 + 8 * (i % 2), 30 + 5 * (i % 2), 28)
        poly(u8, [p0, p1, inner], col)
    if r > 60:
        # break the fan into a faceted rock: inner ring + band triangles, tones by facing + jitter
        nI = len(pts)
        cc = (cx + fwd[0] * r * 0.12, cy + fwd[1] * r * 0.12)
        inner_pts = [(cc[0] + (p[0] - cx) * 0.55, cc[1] + (p[1] - cy) * 0.55) for p in pts]
        def tone(cen, alt):
            v = ((cen[0] - cx) * fwd[0] + (cen[1] - cy) * fwd[1]) / r
            k = 0.88 if alt else 1.0
            if v > 0.3:
                c = (255, min(255, int(205 * heat)), int(125 * heat))
            elif v > 0.0:
                c = (min(255, int(230 * heat)), int(125 * heat), 42)
            elif v > -0.3:
                c = (int(140 * heat), 60, 34)
            else:
                c = (58, 42, 35)
            return tuple(int(x * k) for x in c)
        for i in range(nI):
            p0, p1 = pts[i], pts[(i + 1) % nI]
            q0, q1 = inner_pts[i], inner_pts[(i + 1) % nI]
            for j, tri in enumerate([(p0, p1, q1), (p0, q1, q0), (q0, q1, cc)]):
                cen = (sum(p[0] for p in tri) / 3, sum(p[1] for p in tri) / 3)
                poly(u8, tri, tone(cen, (i + j) % 2 == 1))
        # glowing lava cracks
        for i in range(0, nI, 3):
            cv2.line(u8, (int(pts[i][0]), int(pts[i][1])), (int(inner_pts[i][0]), int(inner_pts[i][1])), (255, 170, 60), max(2, int(r * 0.015)), cv2.LINE_AA)
    a = (m8.astype(np.float32) / 255)[..., None]
    f = f * (1 - a) + u8.astype(np.float32) / 255 * a
    # plasma bow on the leading edge
    bow = np.zeros((h, w, 3), np.float32)
    cv2.ellipse(bow, (int(cx + fwd[0] * r * 0.55), int(cy + fwd[1] * r * 0.55)), (int(r * 0.9), int(r * 0.9)), 0, 0, 360,
                (1.0, 0.7, 0.35), max(2, int(r * 0.12)), cv2.LINE_AA)
    bow *= (1 - a) 
    f = add_glow(f, bow, max(3, r * 0.15), 0.9 * heat * glow_strength)
    return f

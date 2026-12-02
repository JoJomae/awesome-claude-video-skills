"""Tiny 2D rigging kit for authored polygon creatures: RGBA layers, faceted fills,
FK chains, 2-bone IK, tapered limb segments. No image assets."""
import math
import numpy as np
import cv2
from .common import W, H, poly

D2R = math.pi / 180


class Layer:
    """Premultiplied RGB + coverage mask, drawn with AA polygons."""

    def __init__(self, w=W, h=H):
        self.c = np.zeros((h, w, 3), np.uint8)
        self.m = np.zeros((h, w), np.uint8)

    def p(self, pts, col):
        poly(self.c, pts, col)
        poly(self.m, pts, (255,))

    def comp(self, f, k=1.0):
        a = (self.m.astype(np.float32) / 255.0)[..., None]
        return f * (1 - a) + self.c.astype(np.float32) / 255.0 * k

    def alpha(self):
        return self.m.astype(np.float32) / 255.0


def shade(c, k):
    return tuple(int(max(0, min(255, v * k))) for v in c)


def facet(L, pts, base, light=(-0.55, -0.83), lit=1.25, dark=0.62, seed=0, jitter=0.0):
    """Faceted fill: fan from centroid, each facet toned by its outward direction vs the light.
    Three tones per shape (lit / base / shadow)."""
    pts = [tuple(map(float, p)) for p in pts]
    cx = sum(p[0] for p in pts) / len(pts)
    cy = sum(p[1] for p in pts) / len(pts)
    L.p(pts, base)
    rng = np.random.default_rng(seed)
    n = len(pts)
    for i in range(n):
        a, b = pts[i], pts[(i + 1) % n]
        mx, my = (a[0] + b[0]) / 2 - cx, (a[1] + b[1]) / 2 - cy
        d = math.hypot(mx, my) + 1e-6
        dot = (mx * light[0] + my * light[1]) / d + (rng.uniform(-jitter, jitter) if jitter else 0)
        if dot > 0.35:
            col = shade(base, lit)
        elif dot < -0.3:
            col = shade(base, dark)
        else:
            continue
        inner = (cx + mx * 0.12, cy + my * 0.12)
        L.p([a, b, inner], col)


def seg(L, a, b, w0, w1, col, shk=0.6, side=1):
    """Tapered limb segment a->b with a hard shadow half on one side."""
    dx, dy = b[0] - a[0], b[1] - a[1]
    d = math.hypot(dx, dy) + 1e-6
    nx, ny = -dy / d, dx / d
    p = [(a[0] + nx * w0 / 2, a[1] + ny * w0 / 2), (b[0] + nx * w1 / 2, b[1] + ny * w1 / 2),
         (b[0] - nx * w1 / 2, b[1] - ny * w1 / 2), (a[0] - nx * w0 / 2, a[1] - ny * w0 / 2)]
    L.p(p, col)
    s = side
    q = [(a[0] + s * nx * w0 / 2, a[1] + s * ny * w0 / 2), (b[0] + s * nx * w1 / 2, b[1] + s * ny * w1 / 2), b, a]
    L.p(q, shade(col, shk))
    # joint cap (keeps chains solid)
    r = w1 / 2
    L.p([(b[0] + r * math.cos(k * 1.047), b[1] + r * math.sin(k * 1.047)) for k in range(6)], col)


def fk(origin, angles, lengths):
    """Forward kinematics; angles are cumulative (deg, 0 = +x, positive = clockwise on screen)."""
    pts = [origin]
    a = 0.0
    x, y = origin
    for ang, ln in zip(angles, lengths):
        a += ang
        x += math.cos(a * D2R) * ln
        y += math.sin(a * D2R) * ln
        pts.append((x, y))
    return pts


def ik2(a, t, l1, l2, bend=1):
    """2-bone IK: returns the middle joint for root a and target t; bend picks the side."""
    dx, dy = t[0] - a[0], t[1] - a[1]
    d = min(math.hypot(dx, dy), l1 + l2 - 1e-3)
    d = max(d, abs(l1 - l2) + 1e-3)
    base = math.atan2(dy, dx)
    cosA = (l1 * l1 + d * d - l2 * l2) / (2 * l1 * d)
    A = math.acos(max(-1, min(1, cosA)))
    ang = base + bend * A
    return (a[0] + math.cos(ang) * l1, a[1] + math.sin(ang) * l1)


def xf(pts, ox, oy, s=1.0, flip=1, rot=0.0, piv=(0, 0)):
    """Local -> screen: rotate about piv (local), scale, optional horizontal flip, translate."""
    c, sn = math.cos(rot * D2R), math.sin(rot * D2R)
    out = []
    for x, y in pts:
        x, y = x - piv[0], y - piv[1]
        x, y = x * c - y * sn + piv[0], x * sn + y * c + piv[1]
        out.append((ox + flip * x * s, oy + y * s))
    return out


def rot_pts(pts, piv, deg):
    c, s = math.cos(deg * D2R), math.sin(deg * D2R)
    return [(piv[0] + (x - piv[0]) * c - (y - piv[1]) * s, piv[1] + (x - piv[0]) * s + (y - piv[1]) * c) for x, y in pts]


def gait_foot(t, phase, period, duty, plant_x0, stride, lift, ground_y, speed_dir=-1):
    """Foot position for a walk cycle moving along x (speed_dir -1 = walking left).
    Stance: foot fixed on ground; swing: arcs forward to the next plant."""
    u = (t / period + phase)
    n = math.floor(u)
    f = u - n
    if f < duty:  # stance
        x = plant_x0 + speed_dir * stride * n
        return (x, ground_y), 0.0
    s = (f - duty) / (1 - duty)
    s2 = s * s * (3 - 2 * s)
    x = plant_x0 + speed_dir * stride * (n + s2)
    return (x, ground_y - lift * math.sin(math.pi * s)), s

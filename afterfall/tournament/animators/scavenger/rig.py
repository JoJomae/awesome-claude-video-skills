"""2D skeletal rig toolkit: forward kinematics chains, analytic two-bone IK, gait
cycles, flat-shaded polygon skinning, and pymunk-driven secondary motion
(hanging hide strips, fur, silk) that is pre-simulated per shot so that every
frame can be rendered independently in parallel workers."""
import math, functools
import numpy as np
import pymunk

from common import FPS, shade, mix, ease


def v(x, y):
    return np.array([x, y], np.float64)


def rot(p, a):
    c, s = math.cos(a), math.sin(a)
    return v(c * p[0] - s * p[1], s * p[0] + c * p[1])


def fk_chain(root, base_angle, lengths, angles):
    """forward kinematics: each angle is relative to the previous bone. Returns joint points."""
    pts = [v(*root)]
    a = base_angle
    for L, da in zip(lengths, angles):
        a += da
        pts.append(pts[-1] + L * v(math.cos(a), math.sin(a)))
    return pts


def ik2(root, target, L1, L2, bend=1.0):
    """analytic two-bone IK; bend=+1/-1 chooses which side the middle joint goes."""
    root, target = v(*root), v(*target)
    d = target - root
    D = max(1e-6, min(np.linalg.norm(d), L1 + L2 - 1e-4))
    a = math.atan2(d[1], d[0])
    cosb = (L1 * L1 + D * D - L2 * L2) / (2 * L1 * D)
    b = math.acos(max(-1, min(1, cosb)))
    mid = root + L1 * v(math.cos(a + bend * b), math.sin(a + bend * b))
    end = root + d / max(np.linalg.norm(d), 1e-6) * D
    return mid, end


def gait_foot(t, period, phase, stride, lift, duty=0.68, speed_sign=1):
    """foot offset (dx, dy) relative to its hip/shoulder rest point for a walking cycle.
    stance: foot slides back linearly (planted while body moves); swing: arcs forward."""
    p = (t / period + phase) % 1.0
    if p < duty:
        q = p / duty
        return v(speed_sign * stride * (q - 0.5), 0.0)
    q = (p - duty) / (1 - duty)
    qe = 0.5 - 0.5 * math.cos(math.pi * q)
    return v(speed_sign * stride * (0.5 - qe), -lift * math.sin(math.pi * q))


def limb(cv, p0, p1, w0, w1, col, shcol=None, light=(-0.4, -1.0)):
    """tapered quad between two joints; the half away from the light gets the hard shadow tone."""
    p0, p1 = v(*p0), v(*p1)
    d = p1 - p0
    L = np.linalg.norm(d) or 1
    n = v(-d[1], d[0]) / L
    q = [p0 + n * w0, p1 + n * w1, p1 - n * w1, p0 - n * w0]
    cv.poly([tuple(x) for x in q], col)
    if shcol is not None:
        side = 1 if np.dot(n, v(*light)) < 0 else -1
        cv.poly([tuple(x) for x in (p0, p1, p1 + side * n * w1, p0 + side * n * w0)], shcol)


def shaded(cv, pts, col, shcol=None, light=(-0.45, -1.0), cut=0.0):
    """flat polygon + one hard shadow polygon: the side away from the light is projected
    onto a straight terminator line through the centroid (cut-paper shadow edge)."""
    P = np.asarray(pts, np.float64)
    cv.poly([tuple(x) for x in P], col)
    if shcol is None:
        return
    c = P.mean(0)
    Ld = v(*light) / np.linalg.norm(light)
    d = (P - c) @ Ld - cut
    S = P.copy()
    m = d > 0
    S[m] = P[m] - np.outer(d[m], Ld)
    cv.poly([tuple(x) for x in S], shcol)


def ngon(c, rx, ry, n, rot0=0.0, jitter=None, seed=0):
    rng = np.random.default_rng(seed)
    out = []
    for i in range(n):
        a = rot0 + 2 * math.pi * i / n
        j = 1.0 if jitter is None else rng.uniform(1 - jitter, 1 + jitter)
        out.append((c[0] + rx * j * math.cos(a), c[1] + ry * j * math.sin(a)))
    return out


def claw(cv, base, ang, L, w, col, curl=0.5):
    """curved talon as 4-point polygon."""
    b = v(*base)
    d = v(math.cos(ang), math.sin(ang))
    n = v(-d[1], d[0])
    tip = b + d * L + n * L * 0.25 * curl
    mid = b + d * L * 0.55 + n * L * 0.12 * curl
    cv.poly([tuple(b + n * w), tuple(mid + n * w * 0.5), tuple(tip), tuple(mid - n * w * 0.4), tuple(b - n * w)], col)


# ---------------------------------------------------------------- pymunk secondary motion
class ChainSim:
    """A set of hanging chains (hide strips, fur, silk) simulated with pymunk.
    anchors_fn(t) -> list of (x, y) anchor points (one per chain), driven by the rig.
    The whole shot is pre-simulated at 4 substeps/frame; positions are cached per frame."""

    def __init__(self, anchors_fn, n_chains, seg_len, n_seg, dur, gravity=900.0, damping=0.55,
                 wind=None, mass=0.4, pre_roll=1.0):
        space = pymunk.Space()
        space.gravity = (0, gravity)
        space.damping = damping
        anchors0 = anchors_fn(0.0)
        self.kin = []
        self.bodies = []
        for c in range(n_chains):
            ax, ay = anchors0[c]
            kb = pymunk.Body(body_type=pymunk.Body.KINEMATIC)
            kb.position = (ax, ay)
            space.add(kb)
            self.kin.append(kb)
            prev = kb
            chain = []
            for k in range(n_seg):
                b = pymunk.Body(mass, pymunk.moment_for_circle(mass, 0, 2))
                b.position = (ax, ay + seg_len * (k + 1))
                sh = pymunk.Circle(b, 1.5)
                sh.filter = pymunk.ShapeFilter(group=1)
                space.add(b, sh)
                j = pymunk.PinJoint(prev, b, (0, 0), (0, 0))
                space.add(j)
                chain.append(b)
                prev = b
            self.bodies.append(chain)
        self.frames = []
        sub = 4
        dt = 1.0 / FPS / sub
        nfr = int(math.ceil((dur + pre_roll) * FPS)) + 2
        prev_anchor = [v(*a) for a in anchors0]
        for f in range(nfr):
            t = f / FPS - pre_roll
            tt = max(0.0, t)
            for s in range(sub):
                ts = max(0.0, tt + s * dt)
                an = anchors_fn(ts)
                for c, kb in enumerate(self.kin):
                    a = v(*an[c])
                    kb.velocity = tuple((a - prev_anchor[c]) / dt)
                    kb.position = tuple(a)
                    prev_anchor[c] = a
                if wind is not None:
                    wx = wind(ts)
                    for chain in self.bodies:
                        for b in chain:
                            b.apply_force_at_local_point((wx * mass, 0))
                space.step(dt)
            if t >= 0 or f == nfr - 1:
                self.frames.append([[tuple(kb.position)] + [tuple(b.position) for b in chain]
                                    for kb, chain in zip(self.kin, self.bodies)])

    def at(self, t):
        i = int(round(t * FPS))
        i = max(0, min(len(self.frames) - 1, i))
        return self.frames[i]


def strip(cv, pts, w0, col, shcol=None, jag=0.35, seed=0):
    """draw a hanging strip (hide / fur) along simulated chain points: tapered, jagged edge."""
    rng = np.random.default_rng(seed)
    P = [v(*p) for p in pts]
    n = len(P)
    left, right = [], []
    for i, p in enumerate(P):
        d = (P[min(i + 1, n - 1)] - P[max(i - 1, 0)])
        L = np.linalg.norm(d) or 1
        nn = v(-d[1], d[0]) / L
        w = w0 * (1 - i / (n - 1)) ** 0.8 + 0.5
        j = 1 + (rng.uniform(-jag, jag) if i % 2 else 0)
        left.append(p + nn * w * j)
        right.append(p - nn * w)
    poly = left + right[::-1]
    cv.poly([tuple(x) for x in poly], col)
    if shcol is not None:
        cv.poly([tuple(x) for x in (P + right[::-1])], shcol)

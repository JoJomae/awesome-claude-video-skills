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


# ================================================================= THE GLASSBACK
def build_glassback():
    p = Puppet()
    rng = np.random.default_rng(3)
    base, dark, lite = hexc('#4b4d50'), hexc('#303236'), hexc('#6a6e72')
    belly, belly_d = hexc('#6a5444'), hexc('#4a3a30')
    glass, glass_l, glass_d = hexc('#93a3aa'), hexc('#d6e2e6'), hexc('#55646c')
    p.bone('pelvis', None, 0, 0)
    p.bone('chest', 'pelvis', -170, -6)
    p.bone('neck', 'chest', -150, -18)
    p.bone('head', 'neck', -88, -4)
    p.bone('jaw', 'head', -18, 14)
    p.bone('tongue', 'jaw', -104, -6)
    tails = []
    prev, x0 = 'pelvis', 60
    for i, L in enumerate((80, 75, 70, 62, 55, 48)):
        n = f'tail{i}'
        p.bone(n, prev, x0, -4 if i == 0 else 0, 4)
        tails.append((n, L))
        prev, x0 = n, L
    # legs: (name, parent, x, y)
    for side, z in (('far', -2.0), ('near', 3.0)):
        p.bone(f'fu_{side}', 'chest', -80, 30, 0)
        p.bone(f'fl_{side}', f'fu_{side}', 58, 0, 0)
        p.bone(f'ff_{side}', f'fl_{side}', 50, 0, 0)
        p.bone(f'hu_{side}', 'pelvis', -20, 30, 0)
        p.bone(f'hl_{side}', f'hu_{side}', 64, 0, 0)
        p.bone(f'hf_{side}', f'hl_{side}', 54, 0, 0)
        b, d = (shade(base, 0.72), shade(dark, 0.7)) if side == 'far' else (base, dark)
        for up, lo, ft, L1, L2 in ((f'fu_{side}', f'fl_{side}', f'ff_{side}', 58, 50), (f'hu_{side}', f'hl_{side}', f'hf_{side}', 64, 54)):
            limb_shapes(p, up, L1, 70, 50, b, d, z, None if side == 'far' else lite)
            limb_shapes(p, lo, L2, 48, 36, b, d, z + 0.1)
            # foot: flat pad with 4 hooked pale claws pointing forward (-x in world, foot bone points down)
            p.shape(ft, [(-6, -22), (8, -26), (14, 18), (2, 22), (-8, 6)], d, z + 0.2)
            for k in range(4):
                cx = 6 + k * 0.5
                cy = -24 + k * 13
                p.shape(ft, [(cx, cy), (cx + 10, cy - 3), (cx + 22, cy + 10), (cx + 12, cy + 4)], hexc('#cfc6b4') if side == 'near' else hexc('#8a857a'), z + 0.25)
    # torso: pelvis + chest masses, belly band, scale facets
    p.shape('pelvis', [(80, -40), (20, -78), (-180, -86), (-180, 66), (-40, 70), (50, 40)], base, 0)
    p.shape('pelvis', [(-180, 26), (-40, 34), (60, 22), (50, 40), (-40, 70), (-180, 66)], belly, 0.05)
    p.shape('chest', [(10, -86), (-120, -80), (-170, -48), (-165, 34), (-100, 64), (10, 66)], base, 0)
    p.shape('chest', [(10, 26), (-100, 32), (-165, 22), (-165, 34), (-100, 64), (10, 66)], belly, 0.05)
    for bn, x0, x1 in (('pelvis', -175, 50), ('chest', -160, 5)):
        for row, (ya, yb) in enumerate(((-70, -40), (-40, -10), (-10, 20), (24, 56))):
            x = x0 + rng.uniform(0, 18)
            while x < x1:
                w = rng.uniform(18, 30)
                y = rng.uniform(ya, ya + 8)
                hgt = yb - ya - rng.uniform(2, 8)
                col = mix(dark, base, rng.uniform(0.35, 0.95)) if row < 3 else mix(belly_d, belly, rng.uniform(0, 0.7))
                p.shape(bn, [(x, y + 4), (x + w * 0.5, y), (x + w, y + 5), (x + w * 0.9, y + hgt), (x + w * 0.1, y + hgt - 2)], col, 0.06)
                x += w + rng.uniform(1, 4)
    p.shape('chest', [(-100, -66), (-60, -70), (-20, -72), (-60, -56)], lite, 0.07)
    for k in range(6):
        x = -88 + k * 16
        p.shape('neck', [(x, -40 + k * 2), (x + 14, -44 + k * 2), (x + 13, -16), (x + 1, -14)], mix(dark, base, rng.uniform(0.35, 0.9)), 0.215)
        p.shape('neck', [(x, -12), (x + 14, -14), (x + 13, 12), (x + 1, 12)], mix(dark, base, rng.uniform(0.35, 0.9)), 0.215)
    # neck + head + jaw
    p.shape('neck', [(10, -70), (-95, -40), (-96, 34), (10, 56)], base, 0.2)
    p.shape('neck', [(10, 24), (-96, 16), (-96, 34), (10, 56)], belly, 0.21)
    p.shape('neck', [(-30, -46), (-80, -34), (-60, -22)], lite, 0.22)
    p.shape('head', [(8, -42), (-40, -46), (-104, -24), (-128, -4), (-122, 10), (-20, 20), (8, 30)], base, 0.3)
    p.shape('head', [(-40, -40), (-104, -22), (-126, -4), (-70, -20)], lite, 0.31)
    p.shape('head', [(-20, 16), (-120, 8), (-110, 14), (-20, 22)], dark, 0.31)
    p.shape('head', [(-60, -26), (-50, -30), (-44, -22), (-54, -18)], hexc('#161616'), 0.32)
    p.shape('head', [(-56, -25), (-50, -27), (-47, -22), (-53, -20)], AMBER, 0.33)
    for k in range(7):   # upper teeth
        x = -112 + k * 13
        p.shape('head', [(x, 9), (x + 5, 9), (x + 2, 18)], hexc('#d8ccb4'), 0.34)
    p.shape('jaw', [(4, -4), (-100, -6), (-110, 2), (-90, 12), (4, 18)], dark, 0.28)
    p.shape('jaw', [(4, -4), (-100, -6), (-96, 0), (4, 4)], hexc('#3a1a18'), 0.285)
    for k in range(6):
        x = -94 + k * 14
        p.shape('jaw', [(x, -4), (x + 5, -4), (x + 2, -13)], hexc('#d8ccb4'), 0.29)
    # forked tongue (scaled along x to flick)
    p.shape('tongue', [(0, -2), (-60, -3), (-74, -12), (-64, -2), (-76, 6), (-60, 2), (0, 3)], hexc('#9a4a52'), 0.27)
    p.glow('head', -51, -23, 5, AMBER, 1.1, 'eye')
    p.glow('head', -51, -23, 16, AMBER, 0.35, 'eye')
    # tail: tapering segments with dark ring facets + spikes
    w = 92
    for i, (n, L) in enumerate(tails):
        w1 = max(10, w * 0.74)
        p.shape(n, [(0, -w / 2), (L + 4, -w1 / 2), (L + 4, w1 / 2), (0, w / 2)], base, -0.5 + i * 0.01)
        p.shape(n, [(0, w * 0.1), (L + 4, w1 * 0.1), (L + 4, w1 / 2), (0, w / 2)], dark, -0.49 + i * 0.01)
        p.shape(n, [(L * 0.45, -w * 0.48), (L * 0.55, -w * 0.48), (L * 0.55, w * 0.48), (L * 0.45, w * 0.48)], dark, -0.48 + i * 0.01)
        w = w1
    # crystal plates: translucent fractured facets in irregular rows (biggest over the shoulders)
    def plate(bn, x, y, h, wd, lean, z):
        tip = (x + lean, y - h)
        pts = [(x - wd / 2, y + 6), tip, (x + wd / 2, y + 6)]
        j = rng.uniform(-0.15, 0.15)
        p.shape(bn, [(x - wd / 2, y + 6), (x - wd * (0.25 + j), y - h * (0.6 + j)), tip, (x + wd * 0.38, y - h * (0.45 - j)), (x + wd / 2, y + 6)], glass, z, 0.62)
        p.shape(bn, [(x - wd * (0.25 + j), y - h * (0.6 + j)), tip, (x + wd * 0.02, y - h * 0.1)], glass_l, z + 0.001, 0.55)
        p.shape(bn, [tip, (x + wd * 0.38, y - h * (0.45 - j)), (x + wd / 2, y + 6), (x + wd * 0.1, y - h * 0.1)], glass_d, z + 0.002, 0.6)
        # fracture line
        p.shape(bn, [(x - wd * 0.1, y), (x + lean * 0.5, y - h * 0.55), (x + lean * 0.5 + 2, y - h * 0.55), (x - wd * 0.1 + 2, y)], hexc('#2a3034'), z + 0.0025, 0.5)
        p.shape(bn, [(x - wd * 0.05, y - h * 0.25), (x + wd * 0.12, y - h * 0.4), (x + wd * 0.1, y - h * 0.1)], AMBER, z + 0.003, 0.35)
    for bn, row in (('chest', [(-150, -56, 44, 40, 14), (-115, -76, 92, 62, 26), (-60, -84, 120, 76, 34), (-14, -84, 104, 66, 30), (-85, -78, 66, 48, 10), (-35, -80, 60, 40, -8)]),
                    ('pelvis', [(-150, -84, 112, 72, 30), (-100, -84, 92, 64, 34), (-50, -80, 76, 56, 26), (0, -72, 64, 50, 28), (40, -52, 50, 40, 22), (-125, -84, 60, 40, -10)]),
                    ('neck', [(-20, -50, 34, 30, 10), (-55, -40, 22, 22, 8)])):
        for x, y, h, wd, ln in row:
            plate(bn, x, y, h, wd, ln, 0.4 if bn != 'neck' else 0.35)
    for i, (n, L) in enumerate(tails):
        hh = 44 - i * 6
        plate(n, L * 0.5, -22 + i * 3, hh, 22 - i * 2, 14, -0.3 + i * 0.01)
    p.shape('tail5', [(40, -6), (78, -30), (60, 4)], glass, -0.2, 0.8)
    p.shape('tail5', [(44, 2), (80, 14), (58, 8)], glass, -0.2, 0.8)
    return p.finalize()


def pose_glassback(t, walk_until=1.5, raise_t0=1.6, raise_dur=1.0, flick_t=2.4):
    """stalk walk -> stop -> head raise -> tongue flick; tail sway throughout"""
    speed = 1.6
    wk = clamp01(1 - (t - walk_until) / 0.4) if t > walk_until else 1.0
    ph = t * speed * TAU * 0.5
    pose = {}
    for side, off in (('near', 0.0), ('far', math.pi)):
        a = ph + off
        b = ph + off + math.pi  # hind diagonal
        sw_f, sw_h = S(a) * wk, S(b) * wk
        lift_f, lift_h = max(0, math.cos(a)) * wk, max(0, math.cos(b)) * wk
        pose[f'fu_{side}'] = 125 + 24 * sw_f
        pose[f'fl_{side}'] = -70 - 25 * lift_f
        pose[f'ff_{side}'] = 180 - (pose[f'fu_{side}'] + pose[f'fl_{side}'])
        pose[f'hu_{side}'] = 50 - 22 * sw_h
        pose[f'hl_{side}'] = 55 - 28 * lift_h
        pose[f'hf_{side}'] = 180 - (pose[f'hu_{side}'] + pose[f'hl_{side}'])
    r = ease_io((t - raise_t0) / raise_dur)
    bob = 3 * S(ph * 2) * wk
    pose['pelvis'] = (0.8 * S(ph * 2) * wk, 1, 1, 0, bob)
    pose['chest'] = -1.5 * r
    pose['neck'] = 4 * r + 1.5 * S(ph) * wk
    pose['head'] = (8 * r, 1.3, 1.3)
    pose['jaw'] = -(6 * ease_io((t - flick_t + 0.15) / 0.2) * (1 - ease_io((t - flick_t - 0.45) / 0.25)))
    fl = ease_io((t - flick_t) / 0.12) * (1 - ease_io((t - flick_t - 0.3) / 0.15))
    pose['tongue'] = (S(t * 40) * 6 * fl, 0.15 + 0.85 * fl, 1)
    for i in range(6):
        pose[f'tail{i}'] = 5 * S(t * 1.6 - i * 0.7) + (2 if i > 2 else 0)
    return pose


# ================================================================= THE WEEPING MOTHER
def build_mother():
    p = Puppet()
    rng = np.random.default_rng(7)
    hide, hide_d, hide_l = hexc('#3e302c'), hexc('#211915'), hexc('#5a4842')
    fun, fun_d = hexc('#cfc0a8'), hexc('#8c7b66')
    bone_c = hexc('#d8ccb4')
    p.bone('torso', None, 0, 0)
    p.bone('neck', 'torso', -150, -40)
    p.bone('head', 'neck', -80, 30)
    p.bone('jaw_far', 'head', -40, 34)
    p.bone('jaw', 'head', -36, 38)
    p.bone('jaw2', 'jaw', -62, 4)
    for side, z, dim in (('far', -2.0, 0.65), ('near', 3.0, 1.0)):
        p.bone(f'fa_{side}', 'torso', -130, 40)
        p.bone(f'fb_{side}', f'fa_{side}', 170, 0)
        p.bone(f'fp_{side}', f'fb_{side}', 160, 0)
        p.bone(f'ha_{side}', 'torso', 150, 85)
        p.bone(f'hb_{side}', f'ha_{side}', 140, 0)
        p.bone(f'hp_{side}', f'hb_{side}', 130, 0)
        b, d = shade(hide, dim), shade(hide_d, dim)
        limb_shapes(p, f'fa_{side}', 170, 112, 78, b, d, z, hide_l if side == 'near' else None)
        limb_shapes(p, f'fb_{side}', 160, 76, 50, b, d, z + 0.1, hide_l if side == 'near' else None)
        limb_shapes(p, f'ha_{side}', 140, 100, 64, b, d, z - 0.5)
        limb_shapes(p, f'hb_{side}', 130, 60, 42, b, d, z - 0.4)
        # shaggy fringes hanging off the limbs
        for bn, L, w in ((f'fa_{side}', 170, 112), (f'fb_{side}', 160, 76), (f'ha_{side}', 140, 100)):
            for u in (0.15, 0.35, 0.55, 0.75):
                for sgn in (1, -1):
                    hl = rng.uniform(18, 42)
                    p.shape(bn, [(L * u - 12, sgn * w * 0.38), (L * u + 16, sgn * w * 0.38), (L * u + 10 + hl * 0.3, sgn * (w * 0.38 + hl))], d if sgn > 0 else b, z + 0.05)
        # paws with long claws (paw bone points down the limb)
        for pb, sc in ((f'fp_{side}', 1.0), (f'hp_{side}', 0.75)):
            p.shape(pb, [(-10, -26 * sc), (24 * sc, -30 * sc), (34 * sc, 20 * sc), (-4, 26 * sc)], b, z + 0.2)
            for k in range(4):
                y0 = (-22 + k * 14) * sc
                p.shape(pb, [(26 * sc, y0), (30 * sc, y0 + 6 * sc), (82 * sc, y0 - 22 * sc + k * 6 * sc), (70 * sc, y0 - 10 * sc + k * 5)],
                        shade(bone_c, 0.85 * dim), z + 0.25)
    # torso: emaciated with a huge hump, belly drawn in
    p.shape('torso', [(-170, -20), (-120, -150), (-30, -215), (60, -190), (150, -120), (210, -30), (200, 70), (120, 90), (20, 60), (-80, 80), (-160, 60)], hide, 0)
    p.shape('torso', [(-80, 80), (20, 60), (120, 90), (200, 70), (210, -30), (150, -20), (60, 20), (-60, 30)], hide_d, 0.01)
    p.shape('torso', [(-120, -150), (-30, -215), (20, -200), (-60, -140)], hide_l, 0.02)
    # visible ribs on the emaciated flank
    for k in range(4):
        x = -40 + k * 38
        p.shape('torso', [(x, -60), (x + 10, -62), (x + 22, 40), (x + 12, 42)], hide_d, 0.03)
    # torn hide strips hanging under the belly / chest (separate sway bones)
    for i, (x, y, L) in enumerate([(-150, 50, 60), (-110, 70, 70), (-60, 76, 55), (0, 60, 64), (60, 80, 50), (120, 86, 58), (170, 74, 48)]):
        bn = p.bone(f'strip{i}', 'torso', x, y, 90)
        p.shape(bn, [(0, -14), (L, -4), (L + 10, 2), (L * 0.6, 8), (0, 12)], hide_d if i % 2 else hide, 0.04)
    # jagged fur fringe along the hump
    for k in range(10):
        x = -150 + k * 34
        y = -150 - 60 * math.sin(clamp01((x + 150) / 360) * math.pi) - 10
        p.shape('torso', [(x - 14, y + 20), (x + 2, y - 26 - rng.uniform(0, 20)), (x + 18, y + 22)], hide if k % 2 else hide_l, 0.05)
    # shelf fungus on the hump/back and chest (each a flat shelf with an underside shadow)
    def shelf(bn, x, y, s, z):
        p.shape(bn, [(x - 30 * s, y), (x - 20 * s, y - 12 * s), (x + 22 * s, y - 14 * s), (x + 34 * s, y - 2 * s), (x + 20 * s, y + 6 * s), (x - 20 * s, y + 6 * s)], fun, z)
        p.shape(bn, [(x - 30 * s, y), (x + 34 * s, y - 2 * s), (x + 20 * s, y + 8 * s), (x - 20 * s, y + 8 * s)], fun_d, z + 0.001)
        p.shape(bn, [(x - 18 * s, y - 11 * s), (x + 10 * s, y - 13 * s), (x - 4 * s, y - 6 * s)], hexc('#e8dcc6'), z + 0.002)
    for i, (x, y, s) in enumerate([(-80, -190, 1.1), (-30, -212, 1.3), (30, -196, 1.0), (80, -170, 1.2), (130, -130, 0.9), (-10, -175, 0.8), (60, -150, 0.7)]):
        bn = p.bone(f'fung{i}', 'torso', x, y)
        shelf(bn, 0, 0, s, 0.3)
    for i, (x, y, s) in enumerate([(-150, -10, 0.9), (-140, 20, 1.0), (-120, 0, 0.7), (-130, 45, 0.8)]):
        bn = p.bone(f'cfung{i}', 'torso', x, y)
        shelf(bn, 0, 0, s, 3.5)
    # neck
    p.shape('neck', [(20, -70), (-90, -10), (-80, 60), (20, 60)], hide, 3.6)
    p.shape('neck', [(-80, 30), (-80, 60), (20, 60), (20, 30)], hide_d, 3.61)
    for k in range(4):
        p.shape('neck', [(-70 + k * 22, 50), (-56 + k * 22, 50), (-62 + k * 22, 88)], hide_d, 3.62)
    # mouth interior (visible as the jaw splits)
    p.shape('head', [(-30, 20), (-110, 30), (-100, 80), (-30, 70)], hexc('#140b0b'), 3.65)
    # jaw segments (far, then near + front segment), fangs pointing up
    for bn, sc, col, z in (('jaw_far', 0.9, shade(hide_d, 0.9), 3.66), ('jaw', 1.0, hide, 3.9)):
        p.shape(bn, [(6, -6), (-62 * sc, -2), (-62 * sc, 20), (6, 22)], col, z)
        p.shape(bn, [(6, 10), (-62 * sc, 12), (-62 * sc, 20), (6, 22)], hide_d, z + 0.001)
        for k in range(3):
            x = -14 - k * 17
            p.shape(bn, [(x, -2), (x - 8, -2), (x - 6, -26 - k * 4)], shade(bone_c, 0.9), z + 0.002)
    p.shape('jaw2', [(0, -8), (-52, -4), (-60, 6), (-50, 18), (0, 20)], hide, 3.91)
    p.shape('jaw2', [(0, 8), (-52, 10), (-50, 18), (0, 20)], hide_d, 3.911)
    for k in range(3):
        x = -8 - k * 15
        p.shape('jaw2', [(x, -6), (x - 7, -6), (x - 2, -34 - k * 3)], bone_c, 3.912)
    # skull: brow, ears, long snout; upper fangs hang down
    p.shape('head', [(30, -40), (10, -62), (-40, -56), (-90, -30), (-130, -6), (-132, 14), (-100, 26), (-20, 30), (30, 28)], hide, 4.0)
    p.shape('head', [(-90, -30), (-130, -6), (-132, 14), (-100, 4)], hide_l, 4.01)
    p.shape('head', [(-20, 30), (-100, 26), (-132, 14), (-100, 18), (-20, 18)], hide_d, 4.01)
    p.shape('head', [(-130, -8), (-140, 0), (-134, 12), (-124, 4)], hexc('#151010'), 4.02)
    p.shape('head', [(10, -62), (2, -96), (-18, -58)], hide, 3.99)
    p.shape('head', [(28, -46), (34, -86), (12, -52)], hide_d, 3.98)
    p.shape('head', [(-30, -40), (-56, -30), (-40, -22), (-22, -30)], hexc('#1a1212'), 4.03)
    p.shape('head', [(-42, -34), (-36, -32), (-40, -27)], hexc('#f0e0c0'), 4.04)
    p.shape('head', [(-20, -52), (-64, -40), (-60, -34), (-22, -44)], hide_d, 4.05)
    for k in range(5):
        x = -112 + k * 20
        p.shape('head', [(x, 18), (x + 8, 18), (x + 2, 46 + (k % 2) * 12)], bone_c, 4.06)
    p.glow('head', -39, -31, 4, hexc('#f0e0c0'), 0.9, 'eye')
    p.glow('head', -39, -31, 12, hexc('#f0e0c0'), 0.25, 'eye')
    return p.finalize()


def pose_mother(t, cry_t0=0.6, cry_dur=1.3):
    br = S(t * TAU / 2.4)
    c = ease_io((t - cry_t0) / cry_dur)
    pose = {'torso': (4 + 1.0 * br - 2 * c, 1.0, 1 + 0.015 * br, 0, -4 * c)}
    pose['neck'] = -6 + 2 * br + 10 * c
    pose['head'] = 6 + 12 * c
    pose['jaw'] = -35 * c
    pose['jaw2'] = -18 * c
    pose['jaw_far'] = (-24 * c, 1, 1, 10 * c, 0)
    for side, o, dx in (('near', 0, 0), ('far', 0.6, 30)):
        fa = 104 + (6 if side == 'far' else 0) + 2 * S(t + o) - 4 * c
        fb = -14 + 3 * c
        pose[f'fa_{side}'] = (fa, 1, 1, dx, 0)
        pose[f'fb_{side}'] = fb
        pose[f'fp_{side}'] = 160 - (fa + fb) - 12 * c * (1 if side == 'near' else 0.5)
        ha = 64 + (8 if side == 'far' else 0)
        pose[f'ha_{side}'] = (ha, 1, 1, dx, 0)
        pose[f'hb_{side}'] = 34
        pose[f'hp_{side}'] = 175 - (ha + 34)
    for i in range(7):
        pose[f'strip{i}'] = 6 * S(t * 2.0 + i * 0.9) + 4 * c
    for i in range(7):
        pose[f'fung{i}'] = (0, 1 + 0.03 * S(t * 3 + i), 1 + 0.03 * S(t * 3 + i))
    return pose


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
def antler(p, bn, z, col, col_d, rng, scale=1.0, flip=1):
    """recursive twisted branching antler from the bone origin, growing up/back"""
    def branch(x, y, ang, L, w, depth):
        if depth == 0 or L < 14:
            return
        segs = 3
        for s in range(segs):
            a = ang + rng.uniform(-14, 14)
            ex, ey = x + L / segs * math.cos(math.radians(a)), y + L / segs * math.sin(math.radians(a))
            w2 = w * 0.85
            nx, ny = -math.sin(math.radians(a)), math.cos(math.radians(a))
            p.shape(bn, [(x + nx * w / 2, y + ny * w / 2), (ex + nx * w2 / 2, ey + ny * w2 / 2), (ex - nx * w2 / 2, ey - ny * w2 / 2), (x - nx * w / 2, y - ny * w / 2)], col, z)
            p.shape(bn, [(x + nx * w / 2, y + ny * w / 2), (ex + nx * w2 / 2, ey + ny * w2 / 2), (ex, ey), (x, y)], col_d, z + 0.001)
            if s == 1 or (s == 2 and depth > 1):
                side = rng.choice([-1, 1])
                branch(ex, ey, a + side * rng.uniform(35, 55) * flip, L * rng.uniform(0.45, 0.6), w2 * 0.7, depth - 1)
            x, y, w = ex, ey, w2
        p.shape(bn, [(x - w / 2, y), (x + w / 2, y), (x + 8 * math.cos(math.radians(ang)), y + 14 * math.sin(math.radians(ang)) - 6)], col, z)
    branch(0, 0, -95 - 32 * flip, 215 * scale, 24 * scale, 4)


def build_stag():
    p = Puppet()
    rng = np.random.default_rng(5)
    hide, hide_d, hide_g = hexc('#4e3d34'), hexc('#2b211c'), hexc('#7c7268')
    bone_c, bone_d, bone_l = hexc('#b3a998'), hexc('#7a7266'), hexc('#d2c8b6')
    ant, ant_d = hexc('#8a7666'), hexc('#57483c')
    legc, legc_d = hexc('#3e302a'), hexc('#241b17')
    p.bone('body', None, 0, 0)
    p.bone('neck', 'body', -140, -60)
    p.bone('skull', 'neck', -105, -125)
    p.bone('ant_far', 'skull', 18, -36)
    p.bone('ant_near', 'skull', 6, -40)
    # legs: long and reverse-jointed (knee/hock bends backward), hooves
    for side, z, dim in (('far', -3.0, 0.62), ('near', 3.0, 1.0)):
        for leg, x0 in (('f', -110), ('h', 120)):
            a = p.bone(f'{leg}1_{side}', 'body', x0, 50)
            b = p.bone(f'{leg}2_{side}', a, 105, 0)
            c = p.bone(f'{leg}3_{side}', b, 110, 0)
            d = p.bone(f'{leg}4_{side}', c, 85, 0)
            lc, ld = shade(legc, dim), shade(legc_d, dim)
            limb_shapes(p, a, 105, 64 if leg == 'h' else 52, 32, lc, ld, z, None if side == 'far' else shade(hide_g, 0.8))
            limb_shapes(p, b, 110, 28, 20, lc, ld, z + 0.1)
            limb_shapes(p, c, 85, 20, 15, shade(hide_g, 0.6 * dim), ld, z + 0.2)
            p.shape(d, [(-6, -10), (24, -12), (28, 12), (-4, 10)], hexc('#1a1412'), z + 0.3)
            # torn strips hanging off the thigh
            for u in (0.3, 0.7):
                p.shape(a, [(120 * u - 8, 18), (120 * u + 10, 18), (120 * u + 2, 54)], hide_d if side == 'far' else hide, z + 0.05)
    # torso: hollow ribcage core with amber glow, spine ridge, hide over shoulders and rump
    p.shape('body', [(-170, -70), (-120, -100), (150, -92), (195, -50), (190, 40), (120, 70), (-100, 80), (-170, 40)], hexc('#1a1210'), 0)
    p.glow('body', 0, -5, 60, AMBER, 0.6, 'core')
    p.glow('body', 0, -5, 140, AMBER, 0.18, 'core')
    for i, (x, y, r) in enumerate([(-20, 0, 18), (20, 10, 14), (0, -25, 12), (40, -15, 10), (-40, 20, 10)]):
        bn = p.bone(f'core{i}', 'body', x, y)
        p.shape(bn, [(r * math.cos(a), r * math.sin(a)) for a in np.linspace(0, TAU, 7)[:-1]], hexc('#f0b040'), 0.1)
    # ribs: curved bone strips (near side) from spine down
    for k in range(7):
        x = -95 + k * 30
        pts_l = [(x, -72), (x - 10, -30), (x - 6, 20), (x + 8, 52)]
        pts_r = [(x + 12, 50), (x + 6, 20), (x + 2, -30), (x + 12, -72)]
        p.shape('body', pts_l + pts_r, bone_c, 1.0)
        p.shape('body', [(x + 4, -70), (x - 2, -30), (x + 2, 20), (x + 10, 50), (x + 12, 50), (x + 6, 20), (x + 2, -30), (x + 12, -72)], bone_d, 1.01)
    p.shape('body', [(-150, -90), (160, -80), (160, -60), (-150, -66)], bone_d, 1.02)
    # hide: shoulder mantle + rump cover with ragged hanging edges (strip bones sway)
    p.shape('body', [(-180, -90), (-90, -96), (-70, -30), (-110, 40), (-170, 30)], hide, 1.1)
    p.shape('body', [(-120, -96), (-90, -96), (-70, -30), (-100, -10)], hide_g, 1.11)
    p.shape('body', [(110, -86), (190, -70), (200, 20), (130, 40), (100, -20)], hide, 1.1)
    p.shape('body', [(150, -82), (190, -70), (200, 20), (170, 26)], hide_d, 1.11)
    for i, (x, y, L) in enumerate([(-170, 20, 70), (-140, 30, 90), (-110, 30, 70), (-80, -20, 60), (110, 20, 70), (140, 36, 90), (170, 30, 80), (195, 10, 60), (0, -80, 40), (60, -78, 50)]):
        bn = p.bone(f'strip{i}', 'body', x, y, 90)
        col = [hide, hide_d, hide_g][i % 3]
        p.shape(bn, [(0, -12), (L, -6), (L + 12, 0), (L * 0.7, 6), (L + 4, 10), (0, 12)], col, 1.2)
    # fibrous tendrils along the back
    for i, x in enumerate((-60, -10, 40, 90, 130)):
        bn = p.bone(f'ten{i}', 'body', x, -84, -100 + i * 12)
        L = 70 + 20 * (i % 2)
        p.shape(bn, [(0, -3), (L * 0.4, -6), (L * 0.6, 4), (L, 0), (L, 3), (L * 0.6, 8), (L * 0.4, -2), (0, 3)], hexc('#5e554e'), 0.9)
    # neck with layered hide strips
    p.shape('neck', [(40, 20), (20, -50), (-70, -150), (-125, -130), (-110, -60), (-40, 50)], hide, 2.0)
    p.shape('neck', [(-70, -150), (-125, -130), (-110, -60), (-80, -90)], hide_d, 2.01)
    p.shape('neck', [(20, -50), (-70, -150), (-40, -90)], hide_g, 2.01)
    for i in range(5):
        bn = p.bone(f'nstrip{i}', 'neck', -110 + i * 22, -100 + i * 30, 100)
        p.shape(bn, [(0, -8), (50 + i * 6, -2), (58 + i * 6, 4), (0, 8)], [hide_d, hide_g][i % 2], 2.1)
    # skull: long bare deer skull, pointing forward-down; sockets with amber eyes
    p.shape('skull', [(40, -40), (20, -60), (-30, -56), (-70, -20), (-150, 60), (-160, 80), (-140, 86), (-60, 40), (10, 20), (40, 0)], bone_c, 4.0)
    p.shape('skull', [(-30, -56), (-70, -20), (-150, 60), (-60, 10), (0, -40)], bone_l, 4.01)
    p.shape('skull', [(10, 20), (-60, 40), (-140, 86), (-100, 50), (-20, 10)], bone_d, 4.01)
    p.shape('skull', [(-26, -30), (-54, -18), (-46, 2), (-18, -8)], hexc('#120c0a'), 4.02)
    p.shape('skull', [(-38, -18), (-30, -16), (-34, -8)], AMBER, 4.03)
    p.shape('skull', [(-110, 30), (-130, 50), (-118, 54), (-100, 38)], hexc('#120c0a'), 4.02)
    for k in range(5):
        x = -140 + k * 14
        p.shape('skull', [(x, 72 - k * 7), (x + 7, 68 - k * 7), (x + 6, 82 - k * 7)], bone_l, 4.03)
    p.shape('skull', [(20, -50), (60, -80), (46, -40)], bone_d, 3.99)
    p.glow('skull', -34, -14, 6, AMBER, 1.2, 'eye')
    p.glow('skull', -34, -14, 18, AMBER, 0.4, 'eye')
    antler(p, 'ant_far', 3.5, shade(ant, 0.7), shade(ant_d, 0.7), np.random.default_rng(21), 1.0, 1)
    antler(p, 'ant_near', 4.5, ant, ant_d, np.random.default_rng(22), 1.08, -1)
    return p.finalize()


def pose_stag(t, step_until=2.0, turn_t0=1.7, turn_dur=1.2):
    sp = 0.55
    wk = clamp01(1 - (t - step_until) / 0.5) if t > step_until else 1.0
    ph = t * sp * TAU
    pose = {}
    for side, off in (('near', 0.0), ('far', math.pi)):
        for leg, o2 in (('f', 0.0), ('h', math.pi)):
            a = ph + off + o2
            sw, lift = S(a) * wk, max(0, math.cos(a)) * wk
            if leg == 'f':
                pose[f'f1_{side}'] = 92 + 14 * sw
                pose[f'f2_{side}'] = -18 - 20 * lift
                pose[f'f3_{side}'] = 10 + 22 * lift
                pose[f'f4_{side}'] = -(pose[f'f1_{side}'] + pose[f'f2_{side}'] + pose[f'f3_{side}']) + 90
            else:
                # reverse joint: thigh forward-down, shin sharply back, cannon down
                pose[f'h1_{side}'] = 70 + 12 * sw
                pose[f'h2_{side}'] = 50 + 14 * lift
                pose[f'h3_{side}'] = -40 - 22 * lift
                pose[f'h4_{side}'] = -(pose[f'h1_{side}'] + pose[f'h2_{side}'] + pose[f'h3_{side}']) + 90
    tr = ease_io((t - turn_t0) / turn_dur)
    br = S(t * TAU / 2.6)
    pose['body'] = (0.8 * S(ph * 2) * wk, 1, 1 + 0.01 * br, 0, 4 * S(ph * 2) * wk)
    pose['neck'] = 2 * S(ph * 2) * wk + 6 * tr
    pose['skull'] = (-4 + 16 * tr, 1.12 * (1 - 0.16 * tr), 1.12)
    pose['ant_far'] = 2 * S(t * 1.3)
    pose['ant_near'] = -2 * S(t * 1.3)
    for i in range(10):
        pose[f'strip{i}'] = 8 * S(t * 2.2 + i * 0.8) * (0.5 + 0.5 * wk)
    for i in range(5):
        pose[f'nstrip{i}'] = 7 * S(t * 2.0 + i)
        pose[f'ten{i}'] = 6 * S(t * 1.4 + i * 1.1)
    for i in range(5):
        k = 1 + 0.15 * S(t * 3 + i)
        pose[f'core{i}'] = (0, k, k)
    return pose, 0.8 + 0.2 * br

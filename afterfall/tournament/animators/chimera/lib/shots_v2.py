"""v2 shot renderers (override lib/shots.py REGISTRY entries).
- hand-lettered cards (Permanent Marker, bone #e6dcc6, per-letter jitter)
- space: big foreground meteor driving at a small Earth
- cl_sweep: one clear 1 s action replacing the tangle of legs
- creature cameos with habitats + motivated rim light
- Weeping Mother: segmented jaw rig (upper / lower / left / right mandible segments)"""
import math
import numpy as np
import cv2
from .common import (W, H, PAL, canvas, poly, circle, line, tf, tu8, blur, add_glow, radial, camera, value_noise,
                     hand_text_mask, stamp, over, vgrad, ramp, ease, hexc)
from . import people as P
from . import cosmos as C
from . import cutouts as CU
from . import shots as S
from .shots import cached, ash, light_cone, _eyes, city_layer

BONE = hexc('#e6dcc6')


def comp_u8(f, lay, k=1.0):
    m = (lay.max(-1) > 0).astype(np.float32)[..., None]
    return f * (1 - m) + tf(lay) * m * k


def rim_light(a, d, color, strength=1.0, width=1.0):
    """Edge light on the side of an alpha facing the light; d = (dx, dy) pointing TOWARD the light, in px."""
    M = np.float32([[1, 0, -d[0]], [0, 1, -d[1]]])
    sh = cv2.warpAffine(a, M, (a.shape[1], a.shape[0]))
    r = np.clip(a - sh, 0, 1)
    r = cv2.GaussianBlur(r, (0, 0), width)
    return r[..., None] * np.array(color, np.float32) * strength


def put(f, rgb, a, M):
    r_, a_ = CU.warp_layer(rgb, a, M, (W, H))
    return f * (1 - a_[..., None]) + r_ * a_[..., None], a_


# ------------------------------------------------------------------ cards
def _card_bg():
    base = vgrad(H, W, hexc('#25303b'), hexc('#1b1f26'), 1.0)
    n = value_noise(W, H, 140, 31, 4)[..., None]
    blot = value_noise(W, H, 40, 32, 3)[..., None]
    f = base * (0.8 + 0.45 * n) * (0.92 + 0.16 * blot)
    f = f + radial(W, H, W / 2, H / 2, 760, 1.4)[..., None] * np.array(hexc('#394b58'), np.float32) / 255 * 0.55
    return f.astype(np.float32)


def text_mask(text, size, seed):
    m = hand_text_mask(text, size, seed, fname='PermanentMarker-Regular.ttf', track=0.02, jitter=1.0)
    if m.shape[1] > 1120:
        s = 1120 / m.shape[1]
        m = cv2.resize(m, (int(m.shape[1] * s), int(m.shape[0] * s)), interpolation=cv2.INTER_AREA)
    return m


def card(t, dur, text='', text2=None, seed=1, size=84, tin=0.15, fin=0.25, sub=None):
    f = cached(('cardbg2',), _card_bg).copy()
    m = cached(('txt2', text, seed, size), lambda: text_mask(text, size, seed))
    a = ramp(t, tin, tin + 0.3) * (1 - ramp(t, dur - fin, dur))
    stamp(f, m, W / 2 + 2, H / 2 + 4, (10, 8, 8), a * 0.5)  # cut-paper drop shadow
    stamp(f, m, W / 2, H / 2, BONE, a)
    f = ash(f, t, seed=seed + 20, n=40, alpha=0.3, speed=18)
    return camera(f, t, dur, 1.0, 1.06, 0.5, 0.5)


def title(t, dur):
    f = cached(('cardbg2',), _card_bg).copy() * 0.85
    m = cached(('title2',), lambda: hand_text_mask('AFTERFALL', 138, 77, fname='PermanentMarker-Regular.ttf', track=0.04, jitter=0.5))
    a = ramp(t, 0.05, 0.4)
    sl = canvas((0, 0, 0))
    k = ramp(t, 0.3, 0.55)
    x0, x1 = 250, 250 + 800 * k
    poly(sl, [(x0, 452), (x1, 420 - 0.03 * (x1 - x0)), (x1 + 8, 434 - 0.03 * (x1 - x0)), (x0 + 4, 470)], hexc('#b3261e'))
    poly(sl, [(x0 + 70, 474), (x1 - 40, 446 - 0.03 * (x1 - x0)), (x1 - 38, 453 - 0.03 * (x1 - x0)), (x0 + 72, 481)], hexc('#a23729'))
    f = comp_u8(f, sl)
    stamp(f, m, W / 2 + 3, H / 2 - 37, (8, 6, 6), a * 0.5)
    stamp(f, m, W / 2, H / 2 - 40, BONE, a)
    m2 = cached(('tag2',), lambda: hand_text_mask('SURVIVAL WAS ONLY THE BEGINNING', 40, 5, fname='PermanentMarker-Regular.ttf', track=0.03, jitter=0.6))
    stamp(f, m2, W / 2, H / 2 + 135, BONE, ramp(t, 1.8, 2.4))
    f = ash(f, t, 101, 50, color=(1, 0.6, 0.3), speed=-14, alpha=0.5, glow=True)
    f = f * (1 - ramp(t, dur - 0.3, dur))
    return camera(f, t, dur, 1.0, 1.06, 0.5, 0.5)


# ------------------------------------------------------------------ space
def space(t, dur):
    st = C.stars()
    f = st[100:100 + H, 100:100 + W].copy() * 1.3
    e_rgb, e_a, e_glow = C.earth(70)
    Sz = e_rgb.shape[0]
    ex, ey = 1010, 520
    x0, y0 = int(ex - Sz / 2), int(ey - Sz / 2)
    f = over(f, e_rgb / np.maximum(e_a[..., None], 1e-3), e_a, x0, y0)
    gl = np.zeros_like(f)
    gl[y0:y0 + Sz, x0:x0 + Sz] = e_glow
    f = f + blur(gl, 3) * 0.9
    p = t / dur
    # big burning meteor in the foreground third, driving at Earth (tail streams back up-left)
    mx = 330 + 120 * p
    my = 250 + 55 * p
    d = np.array([ex - mx, ey - my])
    d /= np.linalg.norm(d)
    f = C.draw_meteor(f, mx, my, 78, t, tail_dir=(-d[0], -d[1]), tail_len=5.5, heat=1.05, glow_strength=0.8)
    return camera(f, t, dur, 1.0, 1.12, 0.55, 0.5, dx=-12, dy=-4)


# ------------------------------------------------------------------ montage replacement: one clear action
def cl_sweep(t, dur):
    """Side-lit close shot: an arm sweeps a row of tins off a shelf into an open bag."""
    def bg():
        u = canvas(hexc('#1d2229'))
        poly(u, [(0, 0), (W, 0), (W, 330), (0, 330)], hexc('#25303b'))
        poly(u, [(0, 330), (W, 330), (W, 352), (0, 352)], hexc('#5d6164'))  # shelf lip
        poly(u, [(0, 352), (W, 352), (W, 370), (0, 370)], hexc('#2a2e33'))
        poly(u, [(0, 560), (W, 560), (W, H), (0, H)], hexc('#2d2420'))  # counter below
        return tf(u)
    f = cached(('sweepbg',), bg).copy()
    # window light from the left: one cone
    f = light_cone(f, (-80, 80), (700, -100), (900, 720), (150, 150, 130), 0.18)
    lay = canvas((0, 0, 0))
    # open bag (lower left)
    poly(lay, [(80, 720), (110, 470), (420, 455), (470, 720)], (88, 74, 52))
    poly(lay, [(110, 470), (420, 455), (400, 500), (130, 510)], (40, 32, 26))
    poly(lay, [(300, 720), (330, 462), (420, 455), (470, 720)], (66, 54, 38))
    k = ease((t - 0.08) / 0.55)  # sweep 0.08 .. 0.63 s
    hx = 1300 - 900 * k
    hy = 300
    for i in range(7):
        x0 = 380 + i * 120
        y0 = 330
        if hx < x0 + 90 and k > 0:
            # caught by the arm: pushed left, then tumbles down into the bag
            push = max(0, (x0 + 90) - hx)
            fall = max(0.0, (t - 0.08 - 0.55 * (1300 - x0 - 90) / 900)) if True else 0
            fx = x0 - push
            fx = max(fx, 170 + i * 25)
            fy = y0 + 900 * fall * fall
            fy = min(fy, 560 - i * 8)
            ang = -(push * 0.25 + fall * 400)
        else:
            fx, fy, ang = x0, y0, 0
        c, s_ = math.cos(math.radians(ang)), math.sin(math.radians(ang))
        pts = [(-34, -110), (34, -110), (34, 0), (-34, 0)]
        R = lambda q: [(fx + x * c - y * s_, fy + x * s_ + y * c) for x, y in q]
        poly(lay, R(pts), (150, 155, 158))
        poly(lay, R([(-34, -82), (34, -82), (34, -30), (-34, -30)]), hexc('#a23729') if i % 3 == 0 else (190, 150, 110))
        poly(lay, R([(12, -110), (34, -110), (34, 0), (12, 0)]), (82, 86, 90))
    # the arm (dark sleeve, lit edge) and hand leading the sweep
    poly(lay, [(hx + 40, 250), (1400, 180), (1400, 330), (hx + 60, 340)], (52, 58, 52))
    poly(lay, [(hx + 40, 250), (1400, 180), (1400, 200), (hx + 45, 268)], (110, 118, 104))
    poly(lay, [(hx - 60, 240), (hx + 50, 245), (hx + 60, 345), (hx - 50, 335)], (186, 140, 118))
    for j in range(4):
        y = 250 + j * 24
        poly(lay, [(hx - 60, y), (hx - 60, y + 18), (hx - 125 + j * 6, y + 22), (hx - 125 + j * 6, y + 6)], (196, 150, 126))
    f = comp_u8(f, lay)
    return camera(f, t, dur, 1.0, 1.05, 0.5, 0.5)


# ------------------------------------------------------------------ creature cameos with habitats
def glassback(t, dur):
    """Rung 1: wide. Rubble highway at night, moonlight cone from top-left."""
    def bg():
        f = vgrad(H, W, hexc('#25303b'), hexc('#394b58'), 1.2)
        u = tu8(f)
        far, fm = city_layer(61, 360, 40, 180, hexc('#2a3440'), wmin=60, wmax=150)
        u = tu8(tf(u) * (1 - fm[:, :W, None]) + far[:, :W] * fm[:, :W, None])
        # collapsed overpass slab
        poly(u, [(560, 250), (1280, 215), (1280, 260), (900, 290), (700, 330), (560, 285)], hexc('#5d6164'))
        poly(u, [(560, 285), (700, 330), (900, 290), (900, 305), (700, 350), (560, 300)], hexc('#394b58'))
        for x in (760, 1000, 1180):
            poly(u, [(x, 290), (x + 40, 285), (x + 46, 470), (x - 4, 470)], hexc('#4b5258'))
            poly(u, [(x + 26, 286), (x + 40, 285), (x + 46, 470), (x + 30, 470)], hexc('#33383d'))
        # highway: road plane with lane dashes in perspective
        poly(u, [(0, 430), (W, 410), (W, H), (0, H)], hexc('#3a4149'))
        poly(u, [(0, 430), (W, 410), (W, 425), (0, 446)], hexc('#5d6164'))  # far kerb
        for k in range(9):
            x = -60 + k * 170
            poly(u, [(x, 575), (x + 90, 572), (x + 92, 582), (x + 2, 585)], hexc('#b8ad94'))
        # cracks + rubble chunks
        rng = np.random.default_rng(4)
        for i in range(26):
            x, y = rng.uniform(0, W), rng.uniform(450, 700)
            s = rng.uniform(6, 26)
            poly(u, [(x, y), (x + s, y - s * 0.5), (x + s * 1.6, y + s * 0.2), (x + s * 0.4, y + s * 0.5)], hexc('#5d6164') if i % 2 else hexc('#2a2e33'))
        # abandoned car (left, far)
        poly(u, [(40, 452), (60, 420), (150, 414), (185, 445), (190, 470), (35, 474)], hexc('#2d2420'))
        poly(u, [(70, 424), (145, 419), (165, 442), (62, 446)], hexc('#688794'))
        # guard rail
        poly(u, [(0, 470), (500, 455), (500, 462), (0, 478)], hexc('#7a7f82'))
        return tf(u)
    f = cached(('gbbg2',), bg).copy()
    sc = 1.9
    rgb, a = CU.scaled('gb_side', sc, 0.5)
    a = cv2.erode(a, np.ones((3, 3), np.uint8))  # kill the dark keying halo on the plates
    h, w = a.shape
    ox, oy = 250, 615 - int(185 * sc)
    k = ramp(t, 0.5, 1.9)
    piv = (128 * sc, 92 * sc)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    hm = np.clip((piv[0] + 18 - xx) / 36, 0, 1)
    # ground contact shadow
    sh = np.zeros((H, W), np.float32)
    cv2.ellipse(sh, (ox + w // 2, oy + h - 12), (w // 2, 22), 0, 0, 360, 1.0, -1, cv2.LINE_AA)
    f = f * (1 - blur(sh, 8)[..., None] * 0.55)
    M0 = np.float32([[1, 0, ox], [0, 1, oy]])
    f, ba = put(f, rgb, a * (1 - hm), M0)
    Mh = cv2.getRotationMatrix2D(piv, -9 * k, 1.0)
    Mh[0, 2] += ox
    Mh[1, 2] += oy
    f, ha = put(f, rgb, a * hm, Mh)
    # moonlight cone + cold rim on the crystal plates and head
    f = light_cone(f, (120, -60), (250, 720), (980, 720), (150, 180, 210), 0.16)
    f = f + rim_light(np.maximum(ba, ha), (-5, -7), (0.55, 0.7, 0.85), 0.9, 1.2)
    em = _eyes(rgb, a, (0, 0, int(140 * sc), int(130 * sc)))
    _, ea = CU.warp_layer(rgb, em, Mh, (W, H))
    f = add_glow(f, ea[..., None] * np.array([1, 0.6, 0.12], np.float32), 8, 2.5 * (0.6 + 0.4 * k))
    f = f + ea[..., None] * np.array([0.8, 0.45, 0.05], np.float32)
    fg = canvas((0, 0, 0))
    poly(fg, [(0, 640), (150, 600), (240, 650), (290, 720), (0, 720)], (26, 30, 35))
    poly(fg, [(150, 600), (240, 650), (200, 655)], (70, 78, 86))
    poly(fg, [(1060, 720), (1120, 640), (1210, 625), (1280, 650), (1280, 720)], (26, 30, 35))
    f = comp_u8(f, fg)
    f = ash(f, t, 71, 110, color=(0.75, 0.77, 0.8), speed=30, alpha=0.5)
    return camera(f, t, dur, 1.0, 1.1, 0.4, 0.55, dx=4)


# --- Weeping Mother segmented jaw rig ------------------------------------------------------
# polygons in wm_side crop pixels (138x138, head faces left); pivots at the skull hinge
JAW = {
    'upper': dict(poly=[(0, 40), (48, 36), (56, 70), (50, 92), (0, 92)], piv=(60, 60), ang=-10),
    'lower': dict(poly=[(8, 98), (48, 95), (52, 138), (10, 138)], piv=(56, 88), ang=28),
    'left':  dict(poly=[(0, 95), (9, 95), (11, 138), (0, 138)], piv=(50, 90), ang=38),
    'right': dict(poly=[(48, 92), (66, 88), (72, 138), (52, 138)], piv=(66, 84), ang=16),
}
THROAT = [(16, 88), (56, 82), (68, 110), (60, 138), (18, 138)]


def _jaw_masks(sc, shape):
    def mk(pts, blur_px=1.2):
        m = np.zeros((138, 138), np.float32)
        p = np.round(np.array(pts, np.float64) * 8).astype(np.int32)
        cv2.fillPoly(m, [p], 1.0, cv2.LINE_AA, 3)
        m = cv2.GaussianBlur(m, (0, 0), blur_px)
        return cv2.resize(m, (shape[1], shape[0]), interpolation=cv2.INTER_LINEAR)
    return {k: mk(v['poly'], 0.7) for k, v in JAW.items()}, mk(THROAT, 0.7)


def mother(t, dur):
    """Rung 2: medium close-up in a night forest lit by an off-screen campfire (warm, from below right).
    Segmented jaw rig: upper, lower, left and right mandible segments rotate about skull hinges."""
    rgbA, _ = CU.get('wm_side')
    bgc = np.median(np.concatenate([rgbA[:3].reshape(-1, 3), rgbA[:, -3:].reshape(-1, 3)]), 0).astype(np.float32)
    sc = 4.3
    base, _ = CU.scaled('wm_side', sc, 0.7)
    h, w = base.shape[:2]
    hx, hy = 640 - w / 2 + 90, 360 - h / 2 + 30
    def bg():
        f = vgrad(H, W, hexc('#1b2026'), hexc('#2d2420'), 1.0)
        u = tu8(f)
        rng = np.random.default_rng(3)
        for i in range(14):
            x = rng.uniform(-60, W)
            wdt = rng.uniform(18, 70)
            far = i < 8
            c = hexc('#2a3038') if far else hexc('#3b302b')
            lit = hexc('#4b3d3a') if far else hexc('#6a4a36')
            poly(u, [(x, 0), (x + wdt, 0), (x + wdt * 1.2, H), (x - wdt * 0.2, H)], c)
            poly(u, [(x + wdt * 0.7, 0), (x + wdt, 0), (x + wdt * 1.2, H), (x + wdt * 0.85, H)], lit)
        for i in range(30):
            x = rng.uniform(0, W)
            y = rng.uniform(560, 700)
            s_ = rng.uniform(30, 80)
            poly(u, [(x, y + s_), (x + s_ * 0.2, y), (x + s_ * 0.5, y + s_)], hexc('#2b3328') if i % 2 else hexc('#3d4632'))
        f = tf(u)
        # the trees fall into the darkness she stands in
        v = radial(W, H, hx + w / 2, hy + h / 2, 520, 1.2)[..., None]
        v = np.clip(v * 1.8, 0, 1)
        return f * (1 - v) + bgc * v
    f = cached(('wmbg3',), bg).copy()
    masks, throat = cached(('jawm', sc), lambda: _jaw_masks(sc, (h, w)))
    union = np.zeros((h, w), np.float32)
    for m in masks.values():
        union = np.maximum(union, m)
    # timing: 2-frame anticipation close, then open over 1.0 s with an ease-out, hold with a faint tremble
    ta = 0.9
    if t < ta:
        k = 0.0
    elif t < ta + 2 / 30:
        k = -0.12
    else:
        x = min(1.0, (t - ta - 2 / 30) / 1.0)
        k = 1 - (1 - x) ** 3
        k += 0.02 * math.sin(t * 23) * (x >= 1)
    tc = np.array([0.035, 0.02, 0.022], np.float32)
    thr = (throat * union)[..., None]
    loc = base * (1 - union[..., None]) + base * union[..., None] * 0.35  # what's left behind the jaw is shadowed
    loc = loc * (1 - thr) + tc * thr
    for name, seg in JAW.items():
        Mx = cv2.getRotationMatrix2D((seg['piv'][0] * sc, seg['piv'][1] * sc), seg['ang'] * k, 1.0)
        sa = cv2.warpAffine(masks[name], Mx, (w, h))[..., None]
        sr = cv2.warpAffine(base, Mx, (w, h), borderMode=cv2.BORDER_REPLICATE)
        loc = loc * (1 - sa) + sr * sa
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    ell = np.clip(1.25 - np.sqrt(((xx - w * 0.5) / (w * 0.55)) ** 2 + ((yy - h * 0.48) / (h * 0.56)) ** 2), 0, 1)
    ell = np.clip(ell * 1.6, 0, 1) ** 1.5
    s_ = 1 + 0.02 * max(0, k)
    M = cv2.getRotationMatrix2D((w / 2, h / 2), 0, s_)
    M[0, 2] += hx
    M[1, 2] += hy
    f, fa = put(f, loc, ell, M)
    # campfire from below right lights everything (one warm source), cool moon fill from above
    f = f * (0.85 + 0.7 * radial(W, H, 1250, 820, 900, 1.3)[..., None] * np.array([1.0, 0.75, 0.5], np.float32))
    em = _eyes(base, np.ones((h, w), np.float32), (0, 0, w, int(h * 0.5)))
    _, ea = CU.warp_layer(base, em, M, (W, H))
    f = add_glow(f, ea[..., None] * np.array([1, 0.7, 0.2], np.float32), 6, 3.0)
    f = ash(f, t, 81, 50, color=(1, 0.6, 0.25), speed=-25, alpha=0.6, glow=True)
    return camera(f, t, dur, 1.0, 1.08, 0.55, 0.5, dx=-5)


def widow(t, dur):
    """Rung 3: close. Warehouse: racks, crates, high windows; the abdomen is the light."""
    def bg():
        f = vgrad(H, W, hexc('#1b1f26'), hexc('#2d2420'))
        u = tu8(f)
        # back wall with tall grid windows (dim moon)
        poly(u, [(0, 120), (W, 110), (W, 520), (0, 530)], hexc('#25303b'))
        for x in range(40, W, 260):
            poly(u, [(x, 160), (x + 150, 158), (x + 150, 380), (x, 382)], hexc('#394b58'))
            for gx in range(1, 3):
                poly(u, [(x + gx * 50, 158), (x + gx * 50 + 4, 158), (x + gx * 50 + 4, 381), (x + gx * 50, 381)], hexc('#25303b'))
            poly(u, [(x, 268), (x + 150, 266), (x + 150, 271), (x, 273)], hexc('#25303b'))
        # pallet racks (left and right)
        for x0 in (0, 1010):
            for yb in (300, 430, 560):
                poly(u, [(x0, yb), (x0 + 270, yb), (x0 + 270, yb + 14), (x0, yb + 14)], hexc('#a23729') if yb == 300 else hexc('#7a3328'))
            for xs in (x0 + 10, x0 + 250):
                poly(u, [(xs, 200), (xs + 14, 200), (xs + 14, H), (xs, H)], hexc('#394b58'))
            for yb in (300, 430, 560):
                for c in range(3):
                    cx = x0 + 30 + c * 75
                    poly(u, [(cx, yb - 80), (cx + 66, yb - 80), (cx + 66, yb), (cx, yb)], hexc('#95735c'))
                    poly(u, [(cx + 44, yb - 80), (cx + 66, yb - 80), (cx + 66, yb), (cx + 44, yb)], hexc('#6a5240'))
        # floor
        poly(u, [(0, 600), (W, 600), (W, H), (0, H)], hexc('#3a3633'))
        # ceiling girders
        poly(u, [(0, 0), (W, 0), (W, 110), (0, 120)], hexc('#141821'))
        for x in range(-100, W + 200, 230):
            poly(u, [(x, 0), (x + 40, 0), (x + 200, 115), (x + 170, 118)], hexc('#25303b'))
        for k in range(3):
            y = 60 + k * 22
            poly(u, [(0, y), (W, y - 8), (W, y + 6), (0, y + 14)], hexc('#394b58'))
        return tf(u)
    f = cached(('lwbg2',), bg).copy()
    sc = 2.75
    rgb, a = CU.scaled('lw_front', sc, 0.6)
    rgb = rgb[::-1].copy()
    a = a[::-1].copy()
    h, w = a.shape
    pulse = 0.5 + 0.5 * math.sin(t * 2.4 - 1.2)
    desc = 25 * ramp(t, 0.2, 2.4)
    ox, oy = 640 - w // 2 + 120, -40 + int(desc)
    ym = np.clip((rgb[..., 0] - rgb[..., 2] - 0.2) * 3, 0, 1) * a
    lit = rgb * (1 + ym[..., None] * (0.25 + 0.6 * pulse))
    acx, acy = ox + w * 0.5, oy + h * 0.72
    # abdomen light falls on the crates/floor
    f = f * (0.75 + 0.9 * radial(W, H, acx, acy + 60, 700, 1.3)[..., None] * (0.7 + 0.3 * pulse))
    f = f + radial(W, H, acx, acy, 600, 2.0)[..., None] * np.array([0.45, 0.3, 0.07], np.float32) * (0.5 + 0.4 * pulse)
    # pool of light on the floor
    pl = np.zeros((H, W), np.float32)
    cv2.ellipse(pl, (int(acx), 660), (330, 45), 0, 0, 360, 1.0, -1, cv2.LINE_AA)
    f = f + blur(pl, 20)[..., None] * np.array([0.35, 0.24, 0.06], np.float32) * (0.6 + 0.4 * pulse)
    wl = canvas((0, 0, 0))
    for x in [ox + w * 0.2, ox + w * 0.5, ox + w * 0.8, ox + w * 0.35, ox + w * 0.65]:
        line(wl, (x, 0), (ox + w * 0.5, oy + h * 0.45), (190, 180, 160), 1)
    f = f + tf(wl) * 0.45
    f = over(f, lit, a, ox, oy)
    big_a = np.zeros((H, W), np.float32)
    big_a[max(0, oy):oy + h, ox:ox + w] = a[max(0, -oy):, :][:H - max(0, oy)]
    f = f + rim_light(big_a, (0, 6), (1.0, 0.7, 0.3), 0.9, 1.2)  # underlight from the abdomen
    gl = over(np.zeros((H, W, 3), np.float32), np.repeat(ym[..., None], 3, -1) * np.array([1, 0.7, 0.2], np.float32), ym, ox, oy)
    f = add_glow(f, gl, 30, 0.9 * (0.4 + 0.6 * pulse))
    em = _eyes(rgb, a, (0, 0, w, int(h * 0.45)))
    eg = over(np.zeros((H, W, 3), np.float32), np.repeat(em[..., None], 3, -1), em, ox, oy)
    f = add_glow(f, eg * np.array([1, 0.6, 0.1], np.float32), 4, 2.0)
    f = ash(f, t, 91, 60, color=(1, 0.8, 0.45), speed=12, alpha=0.4, glow=True)
    return camera(f, t, dur, 1.0, 1.1, 0.58, 0.55, dx=-6)


def stag(t, dur):
    """Rung 4: right beside the victim. Overgrown street under one failing streetlight."""
    def bg():
        f = vgrad(H, W, hexc('#25303b'), hexc('#2d3238'), 1.0)
        u = tu8(f)
        # house facades with dark windows, vines over them
        rng = np.random.default_rng(13)
        x = 380
        while x < W + 50:
            wd = rng.integers(160, 260)
            ht = rng.integers(220, 360)
            poly(u, [(x, 470), (x, 470 - ht), (x + wd / 2, 470 - ht - 60), (x + wd, 470 - ht), (x + wd, 470)], hexc('#394b58'))
            poly(u, [(x + wd / 2, 470 - ht - 60), (x + wd, 470 - ht), (x + wd, 470), (x + wd * 0.7, 470)], hexc('#2e3c47'))
            for wy in (470 - ht + 40, 470 - ht + 130):
                poly(u, [(x + 30, wy), (x + 70, wy), (x + 70, wy + 55), (x + 30, wy + 55)], hexc('#141821'))
            x += wd + 20
        # sidewalk + road
        poly(u, [(0, 470), (W, 470), (W, 500), (0, 500)], hexc('#5d6164'))
        poly(u, [(0, 500), (W, 500), (W, H), (0, H)], hexc('#3a4149'))
        # vines and grass slabs creeping over everything
        for i in range(70):
            x0 = rng.uniform(0, W)
            y0 = rng.uniform(250, 720) if i > 20 else rng.uniform(460, 520)
            s = rng.uniform(14, 50)
            poly(u, [(x0, y0), (x0 + s * 0.25, y0 - s), (x0 + s * 0.5, y0)], hexc('#3d4a34') if i % 2 else hexc('#2b3328'))
        # dead car
        poly(u, [(420, 560), (470, 500), (640, 494), (700, 540), (705, 590), (410, 596)], hexc('#4b3d3a'))
        poly(u, [(480, 506), (630, 500), (668, 538), (470, 542)], hexc('#25303b'))
        # streetlight pole (the one source)
        poly(u, [(1170, 60), (1182, 60), (1186, 500), (1166, 500)], hexc('#25303b'))
        poly(u, [(1080, 60), (1182, 52), (1182, 64), (1084, 72)], hexc('#25303b'))
        poly(u, [(1070, 66), (1110, 63), (1104, 80), (1076, 82)], hexc('#c8c09a'))
        return tf(u)
    f = cached(('hsbg2',), bg).copy()
    flick = 1.0 if (int(t * 30) % 37) not in (3, 4, 20) else 0.55
    f = light_cone(f, (1090, 78), (560, 720), (1280, 720), (190, 185, 150), 0.22 * flick)
    f = add_glow(f, radial(W, H, 1090, 74, 40, 1.0)[..., None] * np.array([1, 0.95, 0.75], np.float32), 12, 1.2 * flick)
    sc = 2.9
    rgb, a = CU.scaled('hs_body', sc, 0.6)
    a = cv2.erode(a, np.ones((3, 3), np.uint8))
    h, w = a.shape
    ox, oy = 600, -20
    k = ramp(t, 0.5, 2.0)
    piv = (70 * sc, 150 * sc)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    hm = np.clip((piv[1] + 10 - yy) / 30, 0, 1) * np.clip((105 * sc - xx) / 30, 0, 1)
    M0 = np.float32([[1, 0, ox], [0, 1, oy]])
    f, ba = put(f, rgb, a * (1 - hm), M0)
    Mh = cv2.getRotationMatrix2D(piv, 7 * k, 1.0)
    Mh[0, 2] += ox - 8 * k * sc
    Mh[1, 2] += oy + 3 * k * sc
    f, ha = put(f, rgb, a * hm, Mh)
    f = f + rim_light(np.maximum(ba, ha), (6, -5), (0.85, 0.82, 0.65), 0.9 * flick, 1.2)
    amb = _eyes(rgb, a * (1 - hm))
    _, ra = CU.warp_layer(rgb, amb, M0, (W, H))
    f = add_glow(f, ra[..., None] * np.array([1, 0.6, 0.15], np.float32), 20, 1.8 * (0.8 + 0.2 * math.sin(t * 3)))
    em = _eyes(rgb, a * hm)
    _, ea = CU.warp_layer(rgb, em, Mh, (W, H))
    f = add_glow(f, ea[..., None] * np.array([1, 0.65, 0.15], np.float32), 6, 3.0 * (0.4 + 0.6 * k))
    lay = canvas((0, 0, 0))
    rim = canvas((0, 0, 0))
    head = [(110, 380), (150, 300), (235, 270), (320, 300), (350, 380), (340, 470), (300, 540), (310, 580), (470, 630),
            (520, 720), (-20, 720), (-20, 620), (120, 580), (130, 530), (105, 460)]
    poly(rim, [(x + 8, y - 2) for x, y in head], (170, 110, 50))
    poly(lay, head, (14, 15, 18))
    poly(lay, [(150, 302), (235, 272), (300, 290), (230, 320), (160, 330)], (24, 24, 27))
    f = comp_u8(f, rim)
    f = comp_u8(f, lay)
    f = ash(f, t, 95, 50, color=(0.75, 0.75, 0.7), speed=15, alpha=0.35)
    return camera(f, t, dur, 1.0, 1.1, 0.6, 0.35, dx=-8)


REGISTRY = dict(S.REGISTRY)
REGISTRY.update(card=card, title=title, space=space, cl_sweep=cl_sweep, glassback=glassback, mother=mother,
                widow=widow, stag=stag)

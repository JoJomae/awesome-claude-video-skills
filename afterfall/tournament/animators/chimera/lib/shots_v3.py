"""Round-2 rule: creatures are authored, rigged polygon characters (lib/creatures.py).
No reference-sheet pixels are used anywhere. Overrides the cameo shots and the mutation macros."""
import math
import numpy as np
import cv2
from .common import (W, H, canvas, poly, tf, tu8, blur, add_glow, radial, camera, value_noise, vgrad, ramp, ease, hexc)
from .shots import cached, ash, light_cone
from . import shots_v2 as V
from .shots_v2 import rim_light, comp_u8
from . import creatures as K
from .rig import Layer, seg, shade

REG = dict(V.REGISTRY)


def comp_trans(f, L, op):
    """Translucent layer composite (the Glassback's crystal plates)."""
    a = L.alpha()
    col = L.c.astype(np.float32) / 255.0 / np.maximum(a, 1e-3)[..., None]
    a = (a * op)[..., None]
    return f * (1 - a) + col * a


def eye_glow(f, pts, col, r, strength):
    g = np.zeros((H, W, 3), np.float32)
    for p in pts:
        cv2.circle(g, (int(p[0]), int(p[1])), max(2, int(r)), col, -1, cv2.LINE_AA)
    f = f + g * 0.8
    return add_glow(f, g, max(4, r * 2.5), strength)


# ------------------------------------------------------------------ cameos
def glassback(t, dur):
    """Rung 1, wide: stalks along the rubble highway, stops, raises its head, flicks its tongue."""
    f = cached(('gbbg2',), V.gb_bg).copy()
    B, Cr, info = K.glassback(t, 560, 632, 1.2, walk=40.0, raise_t=(1.25, 2.05), flick=((1.95, 2.25), (2.4, 2.7)))
    # contact shadow under the body
    sh = np.zeros((H, W), np.float32)
    cv2.ellipse(sh, (int(info['body_x'] + 180), 636), (330, 20), 0, 0, 360, 1.0, -1, cv2.LINE_AA)
    f = f * (1 - blur(sh, 10)[..., None] * 0.5)
    f = B.comp(f)
    f = comp_trans(f, Cr, 0.8)
    a = np.maximum(B.alpha(), Cr.alpha())
    f = light_cone(f, (120, -60), (250, 720), (980, 720), (150, 180, 210), 0.16)
    f = f + rim_light(a, (-5, -7), (0.6, 0.72, 0.85), 0.3, 1.5)
    # cold glints on the plates
    f = f + rim_light(Cr.alpha(), (-3, -4), (0.9, 0.95, 1.0), 0.35, 1.0)
    f = eye_glow(f, info['eyes'], (1.0, 0.62, 0.12), 4, 2.4)
    fg = canvas((0, 0, 0))
    poly(fg, [(0, 650), (150, 610), (240, 660), (290, 720), (0, 720)], (26, 30, 35))
    poly(fg, [(150, 610), (240, 660), (200, 665)], (70, 78, 86))
    poly(fg, [(1060, 720), (1120, 650), (1210, 635), (1280, 660), (1280, 720)], (26, 30, 35))
    f = comp_u8(f, fg)
    f = ash(f, t, 71, 110, color=(0.75, 0.77, 0.8), speed=30, alpha=0.5)
    return camera(f, t, dur, 1.0, 1.1, 0.4, 0.55, dx=4)


def mother_bg():
    f = vgrad(H, W, hexc('#1b2026'), hexc('#2d2420'), 1.0)
    u = tu8(f)
    rng = np.random.default_rng(3)
    for i in range(16):
        x = rng.uniform(-60, W)
        wdt = rng.uniform(18, 70)
        far = i < 9
        c = hexc('#2a3038') if far else hexc('#3b302b')
        lit = hexc('#4b3d3a') if far else hexc('#6a4a36')
        poly(u, [(x, 0), (x + wdt, 0), (x + wdt * 1.2, H), (x - wdt * 0.2, H)], c)
        poly(u, [(x + wdt * 0.7, 0), (x + wdt, 0), (x + wdt * 1.2, H), (x + wdt * 0.85, H)], lit)
    poly(u, [(0, 600), (W, 590), (W, H), (0, H)], hexc('#2b2420'))
    for i in range(40):
        x = rng.uniform(0, W)
        y = rng.uniform(580, 700)
        s_ = rng.uniform(30, 80)
        poly(u, [(x, y + s_), (x + s_ * 0.2, y), (x + s_ * 0.5, y + s_)], hexc('#2b3328') if i % 2 else hexc('#3d4632'))
    return tf(u)


def mother(t, dur):
    """Rung 2, medium close: hunched over in the campfire light, head lifts, the jaw splits as she cries."""
    f = cached(('wmbg4',), mother_bg).copy()
    f = f + radial(W, H, 1150, 760, 700, 1.6)[..., None] * np.array([0.42, 0.22, 0.08], np.float32)
    B, info = K.mother(t, 640, 790, 1.08, open_t=0.9)
    f = B.comp(f)
    a = B.alpha()
    f = f + rim_light(a, (7, 5), (0.95, 0.55, 0.22), 1.0, 1.6)   # campfire, low right
    f = f + rim_light(a, (-2, -7), (0.35, 0.42, 0.5), 0.45, 1.2)  # moon fill
    f = eye_glow(f, info['eyes'], (1.0, 0.85, 0.5), 4, 2.6)
    f = ash(f, t, 81, 50, color=(1, 0.6, 0.25), speed=-25, alpha=0.6, glow=True)
    return camera(f, t, dur, 1.0, 1.08, 0.4, 0.5, dx=-5)


def widow(t, dur):
    """Rung 3, close: descends on silk from the warehouse roof, legs flexing, abdomen pulsing."""
    f = cached(('lwbg2',), V.lw_bg).copy()
    drop = 110 * ease(t / 2.4)
    B, G, info = K.widow(t, 700, 360 + drop, 1.0)
    acx, acy = info['abdomen']
    pulse = info['pulse']
    f = f * (0.75 + 0.9 * radial(W, H, acx, acy + 120, 700, 1.3)[..., None] * (0.7 + 0.3 * pulse))
    f = f + radial(W, H, acx, acy, 600, 2.0)[..., None] * np.array([0.45, 0.3, 0.07], np.float32) * (0.5 + 0.4 * pulse)
    pl = np.zeros((H, W), np.float32)
    cv2.ellipse(pl, (int(acx), 660), (330, 45), 0, 0, 360, 1.0, -1, cv2.LINE_AA)
    f = f + blur(pl, 20)[..., None] * np.array([0.35, 0.24, 0.06], np.float32) * (0.6 + 0.4 * pulse)
    f = B.comp(f)
    f = f + rim_light(B.alpha(), (0, -6), (1.0, 0.7, 0.3), 0.8, 1.2)
    f = add_glow(f, G, 40, 0.8)
    f = eye_glow(f, info['eyes'], (1.0, 0.6, 0.1), 2.5, 1.6)
    f = ash(f, t, 91, 60, color=(1, 0.8, 0.45), speed=12, alpha=0.4, glow=True)
    return camera(f, t, dur, 1.0, 1.1, 0.55, 0.5, dx=-6)


def stag(t, dur):
    """Rung 4, beside the victim: steps forward on reverse-jointed legs and turns its skull to us."""
    f = cached(('hsbg2',), V.hs_bg).copy()
    flick = 1.0 if (int(t * 30) % 37) not in (3, 4, 20) else 0.55
    f = light_cone(f, (1090, 78), (560, 720), (1280, 720), (190, 185, 150), 0.22 * flick)
    f = add_glow(f, radial(W, H, 1090, 74, 40, 1.0)[..., None] * np.array([1, 0.95, 0.75], np.float32), 12, 1.2 * flick)
    B, info = K.stag(t, 830, 705, 0.74, turn_t=(1.4, 2.3))
    f = B.comp(f)
    f = f + rim_light(B.alpha(), (6, -5), (0.85, 0.82, 0.65), 0.9 * flick, 1.2)
    g = np.zeros((H, W, 3), np.float32)
    rx, ry = info['rib']
    cv2.ellipse(g, (int(rx), int(ry)), (60, 50), 0, 0, 360, (1.0, 0.6, 0.15), -1, cv2.LINE_AA)
    f = add_glow(f, g, 22, 1.1 * (0.8 + 0.2 * math.sin(t * 3)))
    f = eye_glow(f, info['eyes'], (1.0, 0.65, 0.15), 3, 2.4 * (0.5 + 0.5 * info['turn']))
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
    return camera(f, t, dur, 1.0, 1.1, 0.6, 0.4, dx=-8)


# ------------------------------------------------------------------ mutation macros (drawn, hints only)
def macro(t, dur, which='plate'):
    u = t / dur
    L = Layer()
    G = np.zeros((H, W, 3), np.float32)
    rng = np.random.default_rng(7)
    if which == 'plate':
        # close on lizard scales; a crystal shard splits through them
        f = np.zeros((H, W, 3), np.float32) + np.array(hexc('#2b2c30'), np.float32) / 255
        for r in range(9):
            for c in range(12):
                x = c * 120 + (r % 2) * 60 - 40
                y = r * 86 - 20
                k = 0.75 + 0.35 * rng.random()
                base = shade(hexc('#55565a'), k)
                L.p([(x, y), (x + 60, y - 34), (x + 120, y), (x + 60, y + 44)], base)
                L.p([(x, y), (x + 60, y - 34), (x + 60, y + 4)], shade(base, 1.2))
        g = ease((u - 0.1) / 0.8)
        cx, cy = 640, 520
        hgt = 420 * g
        for k, (dx, w, hm) in enumerate([(-60, 70, 0.7), (0, 110, 1.0), (70, 60, 0.6)]):
            ap = (cx + dx + 30, cy - hgt * hm)
            L.p([(cx + dx - w / 2, cy + 30), ap, (cx + dx, cy + 40)], hexc('#b8c2c4'))
            L.p([(cx + dx, cy + 40), ap, (cx + dx + w / 2, cy + 30)], hexc('#7f8b90'))
        # scales lifted and cracked around the base
        for k in range(6):
            a = k * 1.05
            L.p([(cx + math.cos(a) * 90, cy + math.sin(a) * 40), (cx + math.cos(a) * (140 + 40 * g), cy + math.sin(a) * (60 + 20 * g) - 20 * g),
                 (cx + math.cos(a + 0.4) * 120, cy + math.sin(a + 0.4) * 55)], hexc('#2b2c30'))
        f = L.comp(f)
        gl = np.zeros((H, W), np.float32)
        cv2.line(gl, (int(cx + 30), int(cy - hgt * 0.95)), (int(cx), int(cy + 20)), 1.0, 6)
        f = add_glow(f, gl[..., None] * np.array([0.9, 0.95, 1.0], np.float32), 14, 0.6 * g)
    elif which == 'fungus':
        f = np.zeros((H, W, 3), np.float32) + np.array(hexc('#2c211d'), np.float32) / 255
        for i in range(140):
            x, y = rng.uniform(-40, W + 40), rng.uniform(-60, H)
            ln = rng.uniform(80, 200)
            w = rng.uniform(20, 40)
            L.p([(x - w, y), (x + w * 0.5, y - 10), (x + 14 + 6 * math.sin(t * 2 + i), y + ln)],
                [hexc('#4a3a33'), hexc('#6a5548'), hexc('#3b2c26')][i % 3])
        for i in range(9):
            fx, fy = 300 + (i % 3) * 230 + rng.uniform(-40, 40), 200 + (i // 3) * 150 + rng.uniform(-30, 30)
            g = ease((u - i * 0.06) / 0.5)
            r = 90 * g * rng.uniform(0.7, 1.1)
            if r < 2:
                continue
            L.p([(fx - r, fy), (fx - r * 0.7, fy - r * 0.45), (fx, fy - r * 0.6), (fx + r * 0.7, fy - r * 0.45), (fx + r, fy),
                 (fx + r * 0.5, fy + r * 0.18), (fx - r * 0.5, fy + r * 0.18)], hexc('#cbbda4'))
            L.p([(fx - r, fy), (fx + r, fy), (fx + r * 0.5, fy + r * 0.18), (fx - r * 0.5, fy + r * 0.18)], hexc('#8f826e'))
            L.p([(fx - r * 0.3, fy - r * 0.5), (fx + r * 0.1, fy - r * 0.56), (fx + r * 0.05, fy - r * 0.2)], shade(hexc('#cbbda4'), 1.12))
        f = L.comp(f)
    elif which == 'abdomen':
        pulse = 0.5 + 0.5 * math.sin(t * 6 - 1)
        f = np.zeros((H, W, 3), np.float32) + np.array(hexc('#5a3a1c'), np.float32) / 255
        for j in range(26):
            cx, cy = rng.uniform(-50, W + 50), rng.uniform(-50, H + 50)
            rr = rng.uniform(90, 170)
            cell = [(cx + rr * math.cos(a) * rng.uniform(0.8, 1.1), cy + rr * math.sin(a) * rng.uniform(0.8, 1.1)) for a in np.linspace(0, 2 * math.pi, 7)[:-1]]
            L.p(cell, shade(hexc('#d8a23a'), 0.7 + 0.4 * rng.random()))
        for j in range(7):
            cx, cy = rng.uniform(100, W - 100), rng.uniform(100, H - 100)
            rr = rng.uniform(50, 110) * (0.9 + 0.15 * pulse)
            L.p([(cx + rr * math.cos(a), cy + rr * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 10)[:-1]], hexc('#ffd768'))
            cv2.circle(G, (int(cx), int(cy)), int(rr * 1.2), (1.0, 0.75, 0.25), -1, cv2.LINE_AA)
        for j in range(6):  # branch-like veins
            p0 = (rng.uniform(0, W), -20)
            p1 = (p0[0] + rng.uniform(-300, 300), H + 20)
            seg(L, p0, p1, 26, 10, hexc('#4a3b31'), 0.6, 1)
        f = L.comp(f)
        f = add_glow(f, G, 40, 0.5 + 0.5 * pulse)
    else:  # antler splitting with an amber crack
        f = np.zeros((H, W, 3), np.float32) + np.array(hexc('#1b2026'), np.float32) / 255
        k = ease((u - 0.15) / 0.7)
        def branch(Lr, sgn, off):
            pts = [(640 + off, 760), (640 + off + sgn * 40, 420), (640 + off + sgn * 160, 120), (640 + off + sgn * 260, -40)]
            for i in range(3):
                seg(Lr, pts[i], pts[i + 1], 120 - i * 30, 90 - i * 30, hexc('#6e5a4a'), 0.65, sgn)
            seg(Lr, pts[1], (pts[1][0] + sgn * 260, pts[1][1] - 120), 50, 24, hexc('#6e5a4a'), 0.65, sgn)
        Lr = Layer()
        branch(L, -1, -55 * k)
        branch(Lr, 1, 55 * k)
        crack = np.zeros((H, W), np.float32)
        cv2.line(crack, (640, 760), (640, int(760 - 700 * k)), 1.0, int(4 + 50 * k))
        f = f + crack[..., None] * np.array([1.0, 0.7, 0.25], np.float32)
        f = add_glow(f, crack[..., None] * np.array([1, 0.6, 0.15], np.float32), 30, 1.4)
        f = L.comp(f)
        f = Lr.comp(f)
        f = add_glow(f, crack[..., None] * np.array([1, 0.6, 0.15], np.float32), 14, 0.6 * k)
    v = radial(W, H, W / 2, H / 2, 820, 0.9)[..., None]
    f = f * (0.35 + 0.65 * v)
    return camera(f, t, dur, 1.0, 1.08, 0.5, 0.5)


REG.update(glassback=glassback, mother=mother, widow=widow, stag=stag, macro=macro)
REGISTRY = REG

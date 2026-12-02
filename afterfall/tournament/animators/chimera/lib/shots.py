"""Shot renderers. Each takes (t, dur, **params) and returns a float32 HxWx3 frame
(pre-post: paper grain, vignette, grade and film grain are added later)."""
import math
import numpy as np
import cv2
from .common import (W, H, PAL, canvas, poly, polys, circle, line, mix, tf, tu8, blur, add_glow, radial,
                     camera, value_noise, hand_text_mask, stamp, over, vgrad, ramp, lin, ease, clamp01, font, hexc)
from . import people as P
from . import cosmos as C
from . import cutouts as CU

_cache = {}


def cached(key, fn):
    if key not in _cache:
        _cache[key] = fn()
    return _cache[key]


def ash(f, t, seed=1, n=120, color=(0.75, 0.72, 0.68), speed=40, size=(1, 3), alpha=0.5, drift=12, glow=False):
    rng = np.random.default_rng(seed)
    xs = rng.uniform(0, W, n)
    ys = rng.uniform(0, H, n)
    sp = rng.uniform(0.5, 1.5, n) * speed
    sz = rng.uniform(size[0], size[1], n)
    ph = rng.uniform(0, 6.28, n)
    layer = np.zeros((H, W), np.float32)
    for i in range(n):
        x = (xs[i] + math.sin(t * 0.8 + ph[i]) * drift + t * drift * 0.5) % W
        y = (ys[i] + t * sp[i]) % H if speed >= 0 else (ys[i] + t * sp[i]) % H
        cv2.circle(layer, (int(x * 4), int(y * 4)), int(sz[i] * 4), 1.0, -1, cv2.LINE_AA, 2)
    col = np.array(color, np.float32)
    if glow:
        return add_glow(f + layer[..., None] * col * alpha, layer[..., None] * col, 6, alpha)
    a = layer[..., None] * alpha
    return f * (1 - a) + col * a


def light_cone(f, apex, p1, p2, color, alpha):
    m = np.zeros((H, W), np.uint8)
    poly(m, [apex, p1, p2], (255,))
    m = cv2.GaussianBlur(m, (0, 0), 6).astype(np.float32) / 255 * alpha
    return f + m[..., None] * np.array(color, np.float32) / 255


# ------------------------------------------------------------------ title cards
def card(t, dur, text='', text2=None, seed=1, size=96, tin=0.25, fin=0.3, sub=None):
    bg = cached(('cardbg',), lambda: (vgrad(H, W, hexc('#141821'), hexc('#0a0708')) * 0.6 +
                                       radial(W, H, W / 2, H / 2, 800, 1.6)[..., None] * np.array(hexc('#25303b'), np.float32) / 255 * 0.9))
    f = bg.copy()
    m = cached(('txt', text, seed, size), lambda: hand_text_mask(text, size, seed))
    a = ramp(t, tin, tin + 0.45) * (1 - ramp(t, dur - fin, dur))
    stamp(f, m, W / 2, H / 2 - (30 if text2 else 0), PAL['bone'], a)
    if text2:
        m2 = cached(('txt', text2, seed + 3, size), lambda: hand_text_mask(text2, size, seed + 3))
        stamp(f, m2, W / 2, H / 2 + size * 0.75, PAL['bone'], ramp(t, tin + 0.6, tin + 1.0) * (1 - ramp(t, dur - fin, dur)))
    f = ash(f, t, seed=seed + 20, n=40, alpha=0.25, speed=18)
    return camera(f, t, dur, 1.0, 1.06, 0.5, 0.5)


# ------------------------------------------------------------------ space
def space(t, dur):
    st = C.stars()
    f = st[100:100 + H, 100:100 + W].copy()
    er = 92
    e_rgb, e_a, e_glow = C.earth(er)
    S = e_rgb.shape[0]
    ex, ey = 930, 470
    x0, y0 = int(ex - S / 2), int(ey - S / 2)
    f = over(f, e_rgb / np.maximum(e_a[..., None], 1e-3), e_a, x0, y0)
    gl = np.zeros_like(f)
    gl[y0:y0 + S, x0:x0 + S] = e_glow
    f = f + blur(gl, 3) * 0.8
    p = t / dur
    mx = 200 + (640 - 200) * p
    my = 150 + (330 - 150) * p
    # meteor tints the dark side of the earth faintly as it nears
    f = C.draw_meteor(f, mx, my, 15 + 5 * p, t, tail_dir=(-1, -0.42), tail_len=9, heat=1.0)
    return camera(f, t, dur, 1.0, 1.12, 0.6, 0.5, dx=-10, dy=-4)


# ------------------------------------------------------------------ CRT warning
def crt(t, dur):
    def bg():
        img = canvas(hexc('#0e1116'))
        # wall + floor planes
        poly(img, [(0, 0), (W, 0), (W, 520), (0, 560)], hexc('#151b22'))
        poly(img, [(0, 560), (W, 520), (W, H), (0, H)], hexc('#0d0f12'))
        # wallpaper seams
        for x in range(60, W, 170):
            poly(img, [(x, 0), (x + 3, 0), (x + 3, 540), (x, 542)], hexc('#121820'))
        # cabinet / table
        poly(img, [(560, 515), (1110, 495), (1130, 720), (540, 720)], hexc('#2d2420'))
        poly(img, [(560, 515), (1110, 495), (1112, 520), (558, 540)], hexc('#4b3d3a'))
        # TV body
        poly(img, [(620, 175), (1060, 160), (1075, 505), (605, 515)], hexc('#2a2e33'))
        poly(img, [(1060, 160), (1075, 505), (1040, 500), (1028, 172)], hexc('#1a1d21'))
        poly(img, [(605, 515), (1075, 505), (1072, 495), (610, 503)], hexc('#3a3f44'))
        # knobs
        circle(img, (1000, 440), 12, hexc('#141618'))
        circle(img, (1000, 400), 9, hexc('#141618'))
        # framed photo on wall (story prop)
        poly(img, [(250, 150), (370, 145), (372, 290), (252, 295)], hexc('#3b302b'))
        poly(img, [(262, 160), (360, 156), (362, 280), (264, 284)], hexc('#5d6164'))
        P.figure(img, 290, 278, 105, dict(al_u=20, ar_u=-20), sil=hexc('#394b58'))
        P.figure(img, 330, 278, 80, dict(), sil=hexc('#394b58'), hair='long')
        return tf(img)
    f = cached(('crtbg',), bg).copy()
    # screen content
    scr = np.zeros((H, W, 3), np.uint8)
    flick = 0.92 + 0.08 * math.sin(t * 37) * math.sin(t * 13)
    poly(scr, [(650, 200), (1010, 190), (1020, 455), (640, 465)], (22, 34, 30))
    # red BREAKING bar (danger)
    poly(scr, [(660, 215), (1000, 206), (1001, 245), (661, 254)], hexc('#a23729'))
    sm = np.zeros((H, W), np.uint8)
    poly(sm, [(650, 200), (1010, 190), (1020, 455), (640, 465)], (255,))
    from PIL import Image, ImageDraw
    pim = Image.fromarray(scr)
    d = ImageDraw.Draw(pim)
    d.text((672, 216), 'EMERGENCY BROADCAST', font=font('VT323-Regular.ttf', 34), fill=(235, 225, 205))
    d.text((676, 352), 'IMPACT IN 6 HOURS', font=font('VT323-Regular.ttf', 46), fill=(230, 222, 200))
    secs = 6 * 3600 - 1 - int(t)
    d.text((760, 405), '%02d:%02d:%02d' % (secs // 3600, secs // 60 % 60, secs % 60), font=font('VT323-Regular.ttf', 44),
           fill=(224, 163, 42) if int(t * 2) % 2 == 0 else (160, 110, 30))
    scr = np.asarray(pim).copy()
    # meteor graphic: dot + dashed trajectory to a small globe
    circle(scr, (950, 305), 34, (43, 79, 110))
    for i in range(8):
        x = 690 + i * 28
        line(scr, (x, 278 + i * 3), (x + 14, 278 + i * 3 + 1.5), (200, 190, 170), 2)
    p = 0.5 + 0.5 * math.sin(t * 6)
    circle(scr, (700 + 20 * ramp(t, 0, dur), 278), 8, (255, 150, 60))
    sf = tf(scr) * flick
    # scanlines
    sl = (np.arange(H) % 4 < 2).astype(np.float32)[:, None, None] * 0.25 + 0.75
    sf = sf * sl
    a = (sm.astype(np.float32) / 255)[..., None]
    f = f * (1 - a) + sf * a
    # CRT bloom + light cone onto the room (one motivated source)
    f = add_glow(f, sf * a, 30, 0.55 * flick)
    f = light_cone(f, (830, 330), (380, 720), (1280, 720), (120, 160, 150), 0.10 * flick)
    # viewer silhouette in the foreground (back of head + shoulders, CRT rim light)
    fg = canvas((0, 0, 0))
    rim = canvas((0, 0, 0))
    head = [(150, 330), (205, 260), (290, 245), (365, 290), (385, 380), (365, 470), (330, 520), (345, 560), (520, 610),
            (560, 720), (-20, 720), (-20, 600), (150, 560), (170, 520), (140, 440)]
    poly(rim, [(x + 7, y - 3) for x, y in head], (70, 110, 100))
    poly(fg, head, (8, 9, 11))
    poly(fg, [(205, 262), (290, 247), (330, 262), (250, 290), (190, 300)], (16, 16, 18))
    rm = (rim.max(-1) > 0).astype(np.float32)[..., None]
    fm_ = (fg.max(-1) > 0).astype(np.float32)[..., None]
    f = f * (1 - rm) + tf(rim) * rm
    f = f * (1 - fm_) + tf(fg) * fm_
    return camera(f, t, dur, 1.0, 1.1, 0.64, 0.45, dx=-6)


# ------------------------------------------------------------------ city / panic
def city_layer(seed, base_y, hmin, hmax, col, win=None, wmin=40, wmax=110):
    rng = np.random.default_rng(seed)
    img = np.zeros((H, W + 300, 3), np.uint8)
    m = np.zeros((H, W + 300), np.uint8)
    x = -20
    while x < W + 300:
        w = rng.integers(wmin, wmax)
        h = rng.integers(hmin, hmax)
        pts = [(x, base_y), (x, base_y - h), (x + w, base_y - h), (x + w, base_y)]
        if rng.random() < 0.3:
            pts = [(x, base_y), (x, base_y - h), (x + w * 0.5, base_y - h - rng.integers(10, 40)), (x + w, base_y - h), (x + w, base_y)]
        poly(img, pts + [(x + w, H), (x, H)], col)
        poly(m, pts + [(x + w, H), (x, H)], (255,))
        if win is not None:
            for wy in range(int(base_y - h + 12), int(base_y - 10), 18):
                for wx in range(int(x + 8), int(x + w - 8), 14):
                    if rng.random() < 0.05:
                        poly(img, [(wx, wy), (wx + 6, wy), (wx + 6, wy + 8), (wx, wy + 8)], win)
        x += w + rng.integers(-5, 10)
    return tf(img), m.astype(np.float32) / 255


def red_sky(top='#1a0d0e', bot='#8a2a1f'):
    return vgrad(H, W, hexc(top), hexc(bot), 1.4)


def street(t, dur):
    def bg():
        f = red_sky()
        far, fm = city_layer(2, 430, 120, 330, hexc('#3a1c1a'), win=None)
        near, nm = city_layer(5, 470, 180, 420, hexc('#160c0d'), win=(170, 120, 40), wmin=90, wmax=180)
        return f, far, fm, near, nm
    sky, far, fm, near, nm = cached(('streetbg',), bg)
    f = sky.copy()
    f = C.draw_meteor(f, 1010, 120, 14, t + 3, tail_dir=(1, -0.5), tail_len=7, heat=1.0)
    off = t * 12
    i0 = int(60 + off * 0.4)
    f = f * (1 - fm[:, i0:i0 + W, None]) + far[:, i0:i0 + W] * fm[:, i0:i0 + W, None]
    i1 = int(60 + off)
    f = f * (1 - nm[:, i1:i1 + W, None]) + near[:, i1:i1 + W] * nm[:, i1:i1 + W, None]
    # street plane
    road = canvas((0, 0, 0))
    poly(road, [(0, 520), (W, 520), (W, H), (0, H)], hexc('#1c1214'))
    poly(road, [(560, 520), (720, 520), (900, H), (380, H)], hexc('#2a1b1b'))
    for k in range(6):
        y0 = 540 + k * k * 9
        poly(road, [(636, y0), (644, y0), (646 + k * 3, y0 + 10 + k * 4), (634 - k * 3, y0 + 10 + k * 4)], hexc('#5d4a40'))
    rm = np.zeros((H, W), np.float32)
    rm[520:] = 1
    f = f * (1 - rm[..., None]) + tf(road) * rm[..., None]
    # runners: silhouettes with a red rim, running right->left at several depths
    lay = canvas((0, 0, 0))
    rim = canvas((0, 0, 0))
    rng = np.random.default_rng(9)
    for i in range(9):
        depth = rng.uniform(0.35, 1.0)
        hgt = 90 + 240 * depth
        yb = 520 + 190 * depth
        spd = 160 + 260 * depth
        x = (rng.uniform(0, W + 300) - t * spd) % (W + 300) - 150
        ph = t * (9 + 3 * depth) + rng.uniform(0, 6)
        pose = P.run_pose(ph)
        P.figure(rim, x + 3, yb, hgt, pose, facing=-1, sil=(150, 45, 30), hair='long' if i % 3 == 0 else 'short')
        P.figure(lay, x, yb, hgt, pose, facing=-1, sil=(14, 9, 10), hair='long' if i % 3 == 0 else 'short')
    rm2 = (rim.max(-1) > 0).astype(np.float32)[..., None]
    f = f * (1 - rm2) + tf(rim) * rm2
    lm = (lay.max(-1) > 0).astype(np.float32)[..., None]
    f = f * (1 - lm) + tf(lay) * lm
    f = ash(f, t, 4, 70, color=(1.0, 0.55, 0.25), speed=-30, size=(1, 2.5), alpha=0.7, glow=True)
    return camera(f, t, dur, 1.0, 1.08, 0.5, 0.55, dx=-14)


def rooftop(t, dur):
    def bg():
        f = red_sky('#24100f', '#9a3322')
        far, fm = city_layer(8, 560, 60, 260, hexc('#2b1312'), win=(224, 163, 42))
        f = f * (1 - fm[:, :W, None]) + far[:, :W] * fm[:, :W, None]
        return f
    f = cached(('roofbg',), bg).copy()
    f = C.draw_meteor(f, 1120, 110, 18, t + 1, tail_dir=(1, -0.6), tail_len=6)
    lay = canvas((0, 0, 0))
    k = ramp(t, 0.4, 2.0)
    # couple: her eyes close as they press together (one eased action)
    ex_w = P.lerp_expr('fear', 'love', k)
    rail = hexc('#1c1414')
    P.face(lay, 700 - 18 * k, 360, 330, P.EXPR['love'], skin=(178, 130, 112), hair=(26, 20, 20), f=-1, light=1,
           top=hexc('#2d3440'), lit=(235, 150, 110), tilt=-6)
    P.face(lay, 470 + 14 * k, 395, 300, ex_w, skin=(190, 142, 120), hair=(48, 30, 24), f=1, female=True, light=1,
           top=hexc('#4b3d3a'), lit=(240, 160, 120), tilt=8 * k)
    # his hand on the back of her head (palm slab + tapered fingers)
    hx, hy = 390 + 14 * k, 300
    poly(lay, [(hx - 40, hy + 140), (hx - 70, hy + 20), (hx - 20, hy - 10), (hx + 15, hy + 10), (hx + 5, hy + 150)], (150, 105, 90))
    for j in range(4):
        poly(lay, [(hx - 60 + j * 18, hy + 10 - j * 6), (hx - 45 + j * 18, hy - 5 - j * 6), (hx - 20 + j * 16, hy - 70 - j * 4), (hx - 32 + j * 16, hy - 68 - j * 4)], (165, 118, 100))
    m = (lay.max(-1) > 0).astype(np.float32)[..., None]
    f = f * (1 - m) + tf(lay) * m * 0.92
    poly_rail = np.zeros((H, W, 3), np.uint8)
    poly(poly_rail, [(0, 640), (W, 610), (W, H), (0, H)], rail)
    rm = (poly_rail.max(-1) > 0).astype(np.float32)[..., None]
    f = f * (1 - rm) + tf(poly_rail) * rm
    f = ash(f, t, 6, 50, color=(1.0, 0.55, 0.25), speed=-25, alpha=0.6, glow=True)
    return camera(f, t, dur, 1.0, 1.1, 0.48, 0.45, dx=6)


def looter(t, dur):
    def bg():
        img = canvas(hexc('#120c0d'))
        poly(img, [(0, 0), (W, 0), (W, 560), (0, 560)], hexc('#1d1517'))
        # shop front wall
        poly(img, [(120, 60), (1180, 60), (1180, 600), (120, 600)], hexc('#2d2420'))
        poly(img, [(120, 60), (1180, 60), (1180, 90), (120, 90)], hexc('#1a1314'))
        # sign
        poly(img, [(330, 100), (970, 100), (970, 175), (330, 175)], hexc('#141821'))
        from PIL import Image, ImageDraw
        pim = Image.fromarray(img)
        ImageDraw.Draw(pim).text((372, 103), 'ELECTRONICS  24H', font=font('BebasNeue-Regular.ttf', 66), fill=(200, 190, 168))
        img = np.asarray(pim).copy()
        # window interior: lit, goods on shelves
        poly(img, [(300, 220), (1000, 220), (1000, 560), (300, 560)], hexc('#394b58'))
        for row in range(3):
            yb = 320 + row * 105
            poly(img, [(300, yb), (1000, yb), (1000, yb + 10), (300, yb + 10)], hexc('#25303b'))
            for k in range(7):
                x = 320 + k * 96
                poly(img, [(x, yb - 62), (x + 70, yb - 62), (x + 70, yb), (x, yb)], hexc('#141821'))
                poly(img, [(x + 6, yb - 56), (x + 64, yb - 56), (x + 64, yb - 14), (x + 6, yb - 14)], hexc('#688794') if (k + row) % 3 else hexc('#5d6164'))
        poly(img, [(0, 600), (W, 600), (W, H), (0, H)], hexc('#151012'))
        return tf(img)
    f = cached(('lootbg',), bg).copy()
    tsm = 0.55  # smash moment
    broken = t >= tsm
    win = np.zeros((H, W), np.uint8)
    poly(win, [(300, 220), (1000, 220), (1000, 560), (300, 560)], (255,))
    wm = win.astype(np.float32)[..., None] / 255
    if not broken:
        # intact glass: reflective sheen
        f = f * (1 - wm * 0.35) + wm * 0.35 * np.array([0.3, 0.36, 0.42], np.float32)
        poly_s = canvas((0, 0, 0))
        poly(poly_s, [(380, 220), (470, 220), (330, 560), (300, 560), (300, 500)], (70, 80, 90))
        f = f + tf(poly_s) * 0.4
    # alarm red light pulsing once broken (danger)
    if broken:
        pulse = 0.5 + 0.5 * math.sin((t - tsm) * 12)
        f = add_glow(f, radial(W, H, 1150, 70, 120, 1.0)[..., None] * np.array([1, 0.15, 0.1], np.float32), 30, 0.6 * pulse)
        f = f * (1 + 0.12 * pulse * np.array([1, 0.1, 0.1], np.float32))
    # shards
    sh = canvas((0, 0, 0))
    if broken:
        rng = np.random.default_rng(3)
        dt = t - tsm
        for i in range(60):
            ox, oy = rng.uniform(420, 720), rng.uniform(260, 520)
            vx, vy = rng.uniform(-260, 120), rng.uniform(-200, 60)
            x = ox + vx * dt
            y = oy + vy * dt + 900 * dt * dt
            if y > 690:
                y = 690 - rng.uniform(0, 20)
            s = rng.uniform(5, 18)
            a0 = rng.uniform(0, 6) + dt * rng.uniform(-8, 8)
            pts = [(x + s * math.cos(a0 + k * 2.1), y + s * 0.7 * math.sin(a0 + k * 2.1)) for k in range(3)]
            poly(sh, pts, (190, 205, 215) if i % 3 else (120, 140, 150))
        # cracked remaining glass edges
        for k in range(9):
            a0 = k * 0.7
            poly(sh, [(300, 220 + k * 38), (300 + 40 + 30 * math.sin(a0), 228 + k * 38), (300, 250 + k * 38)], (110, 125, 135))
    m = (sh.max(-1) > 0).astype(np.float32)[..., None]
    f = f * (1 - m * 0.85) + tf(sh) * m * 0.85
    # looter: hoodie, bat swing then runs off with a box
    lay = canvas((0, 0, 0))
    pal = dict(skin=(150, 112, 95), top=(40, 42, 50), bot=(28, 26, 30), hair=(18, 16, 16))
    if t < 1.1:
        sw = ramp(t, 0.15, 0.55)
        pose = dict(lean=8, al_u=-150 + 230 * sw, al_l=-20, ar_u=-140 + 220 * sw, ar_l=-30, ll_u=-20, lr_u=25, lr_l=-10)
        info = P.figure(lay, 820, 690, 430, pose, pal, facing=-1)
        # bat follows the hands
        ang = (-150 + 230 * sw + 10) * math.pi / 180 * -1
        hx, hy = info['neck'][0] + 25 * math.sin(ang), info['neck'][1] + 120
        bx, by = hx + math.sin(ang) * 230, hy - math.cos(ang) * 230 * -1
        ang2 = math.radians(150 - 230 * sw)
        ex, ey = info['neck'][0] - math.sin(ang2) * 260, info['neck'][1] - math.cos(ang2) * 260 + 40
        poly(lay, [(info['neck'][0] + 5, info['neck'][1] + 60), (info['neck'][0] + 15, info['neck'][1] + 66), (ex + 8, ey), (ex - 8, ey - 4)], (95, 70, 52))
    else:
        rt = t - 1.1
        ph = rt * 11
        pose = P.run_pose(ph, 18)
        pose.update(al_u=-60, al_l=-80, ar_u=-55, ar_l=-85)
        x = 760 - rt * 520
        info = P.figure(lay, x, 690, 430, pose, pal, facing=-1)
        bx, by = info['neck'][0] - 70, info['neck'][1] + 40
        poly(lay, [(bx - 70, by - 20), (bx + 40, by - 30), (bx + 50, by + 70), (bx - 60, by + 80)], (150, 120, 88))
        poly(lay, [(bx - 70, by - 20), (bx + 40, by - 30), (bx + 42, by - 10), (bx - 68, by)], (110, 88, 64))
    m = (lay.max(-1) > 0).astype(np.float32)[..., None]
    f = f * (1 - m) + tf(lay) * m
    # flat cast shadow of the looter on the wall
    shad = cv2.warpAffine((lay.max(-1) > 0).astype(np.float32), np.float32([[1.1, -0.35, 160], [0, 1.0, -60]]), (W, H))
    f = f * (1 - shad[..., None] * 0.35 * (1 - m))
    return camera(f, t, dur, 1.0, 1.08, 0.55, 0.5, dx=8)


def scavenger(t, dur):
    def bg():
        img = canvas(hexc('#0a0b0e'))
        for row in range(4):
            yb = 150 + row * 150
            poly(img, [(0, yb), (W, yb - 30), (W, yb - 18), (0, yb + 12)], hexc('#25303b'))
            for k in range(14):
                x = 30 + k * 92 + (row % 2) * 30
                ytop = yb - 30 * x / W
                if (k * 7 + row * 3) % 5 == 0:
                    continue  # gaps where tins were taken
                poly(img, [(x, ytop - 95), (x + 62, ytop - 95), (x + 62, ytop - 2), (x, ytop - 2)], hexc('#5d6164'))
                poly(img, [(x + 40, ytop - 95), (x + 62, ytop - 95), (x + 62, ytop - 2), (x + 40, ytop - 2)], hexc('#3a3d40'))
                poly(img, [(x, ytop - 70), (x + 62, ytop - 70), (x + 62, ytop - 30), (x, ytop - 30)], hexc('#a23729') if k % 4 == 0 else hexc('#95735c'))
        return tf(img)
    f = cached(('scavbg',), bg).copy()
    # flashlight cone: the one source, sweeping a little
    sweep = 30 * math.sin(t * 1.3)
    dark = 0.22
    cone = np.zeros((H, W), np.uint8)
    poly(cone, [(1180, 780), (300 + sweep, 80), (900 + sweep, 0), (1300, 700)], (255,))
    cone = cv2.GaussianBlur(cone, (0, 0), 25).astype(np.float32)[..., None] / 255
    f = f * (dark + (1.1 - dark) * cone) + cone * np.array([0.06, 0.06, 0.04], np.float32)
    # hand reaches, grabs a tin and pulls it away (one action)
    lay = canvas((0, 0, 0))
    k = ramp(t, 0.1, 0.8)
    back = ramp(t, 0.85, 1.5)
    tx, ty = 690 - 0 * k, 410
    hx = 1100 - 420 * k + 300 * back
    hy = 560 - 110 * k + 150 * back
    # sleeve
    poly(lay, [(1400, 720), (1400, 560), (hx + 80, hy - 30), (hx + 95, hy + 60)], (48, 52, 46))
    poly(lay, [(1400, 720), (hx + 95, hy + 60), (hx + 70, hy + 20), (1400, 650)], (30, 33, 30))
    holding = t >= 0.8
    if holding:
        # the tin travels with the hand
        cx, cy = hx - 60, hy - 50
        poly(lay, [(cx - 32, cy - 48), (cx + 32, cy - 48), (cx + 32, cy + 48), (cx - 32, cy + 48)], (95, 98, 100))
        poly(lay, [(cx - 32, cy - 20), (cx + 32, cy - 20), (cx + 32, cy + 22), (cx - 32, cy + 22)], (149, 115, 92))
        poly(lay, [(cx + 12, cy - 48), (cx + 32, cy - 48), (cx + 32, cy + 48), (cx + 12, cy + 48)], (60, 62, 64))
    # palm + 4 tapered fingers (closing as it grabs)
    poly(lay, [(hx, hy - 50), (hx + 90, hy - 40), (hx + 100, hy + 40), (hx + 10, hy + 50)], (178, 135, 116))
    cl = ramp(t, 0.6, 0.85)
    for j in range(4):
        y0 = hy - 45 + j * 26
        L = 95 - j * 10
        poly(lay, [(hx + 5, y0), (hx + 5, y0 + 20), (hx - L + 50 * cl, y0 + 18 - 30 * cl * 0), (hx - L + 50 * cl, y0 + 4)], (190, 146, 126) if j % 2 else (170, 128, 110))
    poly(lay, [(hx + 40, hy + 40), (hx + 10, hy + 70), (hx - 40 + 30 * cl, hy + 40), (hx + 20, hy + 30)], (160, 120, 104))
    m = (lay.max(-1) > 0).astype(np.float32)[..., None]
    f = f * (1 - m) + tf(lay) * m * (0.5 + 0.6 * cone)
    return camera(f, t, dur, 1.0, 1.06, 0.55, 0.5, dx=-6)


def cl_feet(t, dur):
    f = red_sky('#2a0f0e', '#7a2219')
    road = np.zeros((H, W), np.float32)
    road[430:] = 1
    f = f * (1 - road[..., None]) + road[..., None] * np.array(hexc('#1e1314'), np.float32) / 255
    lay = canvas((0, 0, 0))
    for i in range(5):
        x = (i * 330 - t * 900) % (W + 500) - 200
        P.figure(lay, x, 760, 1150 - i * 60, P.run_pose(t * 13 + i * 1.7, 10), facing=-1,
                 pal=dict(top=(40, 30, 30), bot=(30 + i * 6, 24, 26), shoe=(16, 12, 12), skin=(120, 80, 70)))
    m = (lay.max(-1) > 0).astype(np.float32)[..., None]
    f = f * (1 - m) + tf(lay) * m
    f = ash(f, t, 12, 60, color=(1.0, 0.5, 0.2), speed=-60, alpha=0.7, glow=True)
    return camera(f, t, dur, 1.0, 1.05, 0.5, 0.5)


def cl_scream(t, dur):
    f = red_sky('#2a0f0e', '#a23729')
    f = f * (0.75 + 0.25 * radial(W, H, 900, 300, 700, 1.0)[..., None])
    lay = canvas((0, 0, 0))
    k = ramp(t, 0.05, 0.45)
    ex = P.lerp_expr('fear', 'scream', k)
    P.face(lay, 600, 330, 460, ex, skin=(176, 128, 108), hair=(26, 20, 18), f=1, light=1, top=hexc('#2d3440'), lit=(250, 170, 120))
    # hands to the face (pushed, expressive)
    for side in (-1, 1):
        hx = 600 + side * 210
        poly(lay, [(hx - 50, 720), (hx - 40, 520), (hx + 30, 470), (hx + 55, 520), (hx + 40, 720)], (160, 112, 95))
        for j in range(4):
            fx = hx - 35 + j * 22
            poly(lay, [(fx, 500), (fx + 16, 495), (fx + 12 + side * 6, 380 + j * 8), (fx + side * 6, 384 + j * 8)], (176, 126, 106))
    m = (lay.max(-1) > 0).astype(np.float32)[..., None]
    f = f * (1 - m) + tf(lay) * m
    return camera(f, t, dur, 1.0, 1.1, 0.47, 0.4)


def cl_hug(t, dur):
    f = vgrad(H, W, hexc('#1a1012'), hexc('#5a2018'))
    lay = canvas((0, 0, 0))
    # mother, eyes closed (love), child pressed to her, eyes open (fear)
    P.face(lay, 520, 330, 430, P.EXPR['sad'], skin=(186, 140, 120), hair=(40, 26, 22), f=1, female=True, top=hexc('#394b58'), lit=(240, 160, 120), tilt=10)
    k = ramp(t, 0.1, 0.6)
    P.face(lay, 800, 470, 250, P.lerp_expr('fear', 'awe', k), skin=(196, 150, 128), hair=(70, 46, 30), f=-1, top=hexc('#a23729'), tilt=-8)
    # her hand on the child's back
    poly(lay, [(860, 720), (900, 600), (990, 590), (1010, 720)], (176, 130, 112))
    m = (lay.max(-1) > 0).astype(np.float32)[..., None]
    f = f * (1 - m) + tf(lay) * m
    return camera(f, t, dur, 1.0, 1.08, 0.55, 0.45)


def cl_crowd(t, dur):
    f = red_sky('#3a1410', '#c0502a')
    f = C.draw_meteor(f, 640, 90, 60, t + 2, tail_dir=(0.6, -1), tail_len=4, heat=1.2)
    lay = canvas((0, 0, 0))
    rng = np.random.default_rng(21)
    for i in range(16):
        x = rng.uniform(-40, W + 40)
        d = rng.uniform(0.4, 1)
        P.figure(lay, x, 700 + 80 * d, 260 + 260 * d, dict(head=-25, al_u=[8, 165, 20, -10][i % 4], al_l=[-5, 10, -60, 0][i % 4], ar_u=rng.uniform(-15, 5)),
                 facing=1 if rng.random() < 0.5 else -1, sil=(14, 8, 9), hair='long' if i % 2 else 'short')
    m = (lay.max(-1) > 0).astype(np.float32)[..., None]
    f = f * (1 - m) + tf(lay) * m
    return camera(f, t, dur, 1.0, 1.06, 0.5, 0.3)


# ------------------------------------------------------------------ meteor fills the sky
def watchers(t, dur, impact=False):
    def bg():
        hill = canvas((0, 0, 0))
        poly(hill, [(0, 560), (300, 540), (700, 560), (1000, 530), (W, 545), (W, H), (0, H)], hexc('#0a0708'))
        far, fm = city_layer(31, 600, 30, 140, hexc('#1a0e0e'))
        return hill, far, fm
    hill, far, fm = cached(('watchbg',), bg)
    p = t / dur
    f = vgrad(H, W, hexc('#120a0c'), hexc('#7a3018'), 1.3)
    f = C.stars()[0:H, 0:W] * 0.8 + f * 0.85
    r = 170 + 110 * p
    f = C.draw_meteor(f, 760, 230 + 20 * p, r, t, tail_dir=(0.55, -1), tail_len=2.4, heat=1.0 + 0.2 * p, glow_strength=0.45)
    f = f * (1 - fm[:, 100:100 + W, None]) + far[:, 100:100 + W] * fm[:, 100:100 + W, None]
    hm = (hill.max(-1) > 0) | True
    lay = canvas((0, 0, 0))
    poly(lay, [(0, 590), (300, 570), (700, 590), (1000, 565), (W, 575), (W, H), (0, H)], (12, 8, 9))
    # silhouettes: two adults + child, man's arm around woman (still, hold)
    still = dict(head=-22, al_u=6, al_l=-4, ar_u=-6, ar_l=4, ll_u=4, lr_u=-4)
    P.figure(lay, 430, 600, 280, still, facing=1, sil=(10, 6, 7))
    P.figure(lay, 478, 602, 255, still, facing=1, sil=(10, 6, 7), hair='long', skirt=True)
    P.figure(lay, 515, 604, 150, dict(still, head=-30, al_u=-35), facing=1, sil=(10, 6, 7))
    P.figure(lay, 900, 590, 240, still, facing=-1, sil=(10, 6, 7))
    P.figure(lay, 960, 588, 230, still, facing=-1, sil=(10, 6, 7), hair='long')
    m = (lay.max(-1) > 0).astype(np.float32)[..., None]
    f = f * (1 - m) + tf(lay) * m
    # rim light on silhouettes from the meteor
    f = ash(f, t, 33, 40, color=(1, 0.6, 0.3), speed=-15, alpha=0.5, glow=True)
    return camera(f, t, dur, 1.0, 1.1, 0.5, 0.55, dy=-4)


def impact(t, dur, black_from=1.9):
    if t >= black_from:
        return np.zeros((H, W, 3), np.float32)
    def bg():
        sky = vgrad(H, W, hexc('#2a1612'), hexc('#c0703a'), 1.2)
        far, fm = city_layer(41, 600, 60, 240, hexc('#0c0808'), wmin=50, wmax=140)
        return sky, far, fm
    sky, far, fm = cached(('impbg',), bg)
    f = sky.copy()
    # fireball dome rising from the horizon
    dome_r = 120 + 700 * ease(min(1, t / 1.6))
    d = np.zeros((H, W), np.float32)
    cv2.ellipse(d, (640, 600), (int(dome_r * 1.4), int(dome_r)), 0, 180, 360, 1.0, -1, cv2.LINE_AA)
    f = f * (1 - d[..., None]) + d[..., None] * np.array([1.0, 0.9, 0.7], np.float32)
    f = add_glow(f, d[..., None] * np.array([1, 0.6, 0.25], np.float32), 60, 1.2)
    # shockwave ring racing outward across the ground plane
    ring = np.zeros((H, W), np.float32)
    rr = 80 + 1500 * ease(min(1, t / 1.8))
    cv2.ellipse(ring, (640, 610), (int(rr), int(rr * 0.22)), 0, 0, 360, 1.0, int(18 + rr * 0.05), cv2.LINE_AA)
    f = f + blur(ring, 6)[..., None] * np.array([1.0, 0.8, 0.6], np.float32) * 0.8
    f = f * (1 - fm[:, 50:50 + W, None]) + far[:, 50:50 + W] * fm[:, 50:50 + W, None]
    # debris shards flung across frame
    lay = canvas((0, 0, 0))
    rng = np.random.default_rng(44)
    for i in range(50):
        a0 = rng.uniform(math.pi * 1.05, math.pi * 1.95)
        sp = rng.uniform(300, 900)
        x = 640 + math.cos(a0) * sp * t * 1.4
        y = 600 + math.sin(a0) * sp * t * 0.5 + 200 * t * t
        s = rng.uniform(4, 14)
        poly(lay, [(x, y), (x + s, y + s * 0.4), (x + s * 0.2, y + s)], (20, 12, 10))
    m = (lay.max(-1) > 0).astype(np.float32)[..., None]
    f = f * (1 - m) + tf(lay) * m
    # white flash: full white for 4 frames, decays, then whiteout as the wave arrives
    wf = 1.0 if t < 0.13 else max(0.0, 1 - (t - 0.13) / 0.6) * 0.85
    wf = max(wf, ramp(t, 1.55, 1.85))
    f = f * (1 - wf) + wf
    # the only big shake in the film
    amp = 34 * math.exp(-t * 1.6) + 10 * ramp(t, 1.3, 1.85)
    sx = amp * (math.sin(t * 71) * 0.6 + math.sin(t * 43 + 1) * 0.4)
    sy = amp * (math.sin(t * 59 + 2) * 0.6 + math.sin(t * 31) * 0.4)
    return camera(f, t, dur, 1.04, 1.1, 0.5, 0.6, shake=(sx, sy), rot=0)


# ------------------------------------------------------------------ aftermath
def crater(t, dur):
    def bg():
        img = canvas(hexc('#1d1d20'))
        f = vgrad(H, W, hexc('#2a2a2e'), hexc('#4a3e36'))
        u = tu8(f)
        poly(u, [(0, 380), (W, 360), (W, H), (0, H)], hexc('#2d2420'))
        # crater bowl: concentric hard-edged tones
        for k, col in enumerate(['#3a302b', '#2d2420', '#1d1716', '#120d0d']):
            s = 1 - k * 0.2
            cv2.ellipse(u, (640, 470), (int(520 * s), int(120 * s)), 0, 0, 360, hexc(col), -1, cv2.LINE_AA)
        cv2.ellipse(u, (640, 480), (150, 32), 0, 0, 360, (90, 60, 25), -1, cv2.LINE_AA)
        # ruins: broken building stubs
        rng = np.random.default_rng(5)
        for x in list(range(0, 260, 70)) + list(range(1000, W, 80)):
            h = rng.integers(40, 160)
            poly(u, [(x, 390), (x, 390 - h), (x + 25, 390 - h + 20), (x + 50, 390 - h - 10), (x + 55, 390)], hexc('#141214'))
        return tf(u)
    f = cached(('craterbg',), bg).copy()
    f = add_glow(f, radial(W, H, 640, 480, 200, 2.0)[..., None] * np.array([1, 0.6, 0.15], np.float32), 30, 0.7 + 0.1 * math.sin(t * 3))
    # glowing spores rising from the crater
    lay = np.zeros((H, W, 3), np.float32)
    rng = np.random.default_rng(8)
    for i in range(90):
        x0 = 640 + rng.normal(0, 150)
        sp = rng.uniform(20, 70)
        ph = rng.uniform(0, 10)
        y = 480 - ((t + ph) * sp) % 420
        x = x0 + 18 * math.sin((t + ph) * 1.5)
        cv2.circle(lay, (int(x), int(y)), int(rng.uniform(1, 3)), (1.0, 0.75, 0.3), -1, cv2.LINE_AA)
    f = add_glow(f + lay * 0.8, lay, 8, 1.2)
    f = ash(f, t, 51, 160, color=(0.7, 0.68, 0.65), speed=35, alpha=0.6)
    return camera(f, t, dur, 1.0, 1.1, 0.5, 0.6)


def macro(t, dur, which='plate'):
    """Macro inserts cut from the sheets' detail panels: hints only."""
    name = dict(plate='gb_plate', fungus='wm_fung', abdomen='lw_int', antler='hs_ant')[which]
    rgb, a = CU.get(name)
    h0, w0 = a.shape
    sc = 1.15 * W / w0 if which != 'antler' else 1.0 * W / w0
    big, _ = CU.scaled(name, sc, 0.8)
    f = np.zeros((H, W, 3), np.float32) + np.array(hexc('#141821'), np.float32) / 255
    bh, bw = big.shape[:2]
    if which == 'plate':
        # crystal pushing up through the scales: rises into frame with a glint
        dy = int(80 * (1 - ease(t / dur)))
        y0 = (H - bh) // 2 + dy
        img = big
        f = over(f, img, np.ones(big.shape[:2], np.float32), (W - bw) // 2, y0)
        g = np.zeros((H, W), np.float32)
        gx = int(-200 + 1700 * t / dur)
        cv2.line(g, (gx, 0), (gx - 300, H), 1.0, 40)
        f = f + blur(g, 20)[..., None] * 0.25 * np.array([1, 0.95, 0.85], np.float32) * (f.mean(-1, keepdims=True) > 0.3)
    elif which == 'fungus':
        s = 1.0 + 0.12 * ease(t / dur)
        M = cv2.getRotationMatrix2D((bw / 2, bh / 2), 0, s)
        M[0, 2] += (W - bw) / 2
        M[1, 2] += (H - bh) / 2
        f = cv2.warpAffine(big, M, (W, H), borderMode=cv2.BORDER_REFLECT)
    elif which == 'abdomen':
        pulse = 0.5 + 0.5 * math.sin(t / dur * math.pi * 2 - 1.5)
        f = over(f, big, np.ones(big.shape[:2], np.float32), (W - bw) // 2, (H - bh) // 2)
        ym = np.clip((f[..., 0] - f[..., 2] - 0.25) * 2.5, 0, 1)[..., None]
        f = f * 0.8 * (1 + ym * 0.3 * pulse)
        f = add_glow(f, f * ym, 25, 0.35 * pulse)
    else:  # antler splitting with an amber crack
        k = ease(t / dur)
        big2, a2 = CU.scaled(name, sc, 0.8)
        cx = W // 2
        y0 = (H - bh) // 2 + 60
        L = np.zeros((H, W, 3), np.float32)
        La = np.zeros((H, W), np.float32)
        L, La = big2, a2
        for side in (-1, 1):
            M = cv2.getRotationMatrix2D((bw / 2, bh * 0.9), side * -6 * k, 1.0)
            M[0, 2] += (W - bw) / 2 + side * 30 * k
            M[1, 2] += y0
            r_, a_ = CU.warp_layer(big2, a2, M, (W, H))
            hm = np.zeros((H, W), np.float32)
            if side < 0:
                hm[:, :cx] = 1
            else:
                hm[:, cx:] = 1
            a_ = a_ * hm
            f = f * (1 - a_[..., None]) + r_ * a_[..., None]
        crack = np.zeros((H, W), np.float32)
        cv2.line(crack, (cx, y0 + int(bh * 0.95)), (cx, y0 + int(bh * 0.95) - int(bh * 0.9 * k)), 1.0, 6)
        f = add_glow(f + crack[..., None] * np.array([1, 0.65, 0.2], np.float32), crack[..., None] * np.array([1, 0.6, 0.15], np.float32), 20, 1.5)
    # heavy macro vignette (shallow-focus feel)
    v = radial(W, H, W / 2, H / 2, 820, 0.9)[..., None]
    f = f * (0.25 + 0.75 * v)
    return camera(f, t, dur, 1.0, 1.08, 0.5, 0.5)


# ------------------------------------------------------------------ creature cameos
def _eyes(rgb, a, region=None):
    """Find amber eye pixels in a cut-out (for glow)."""
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    m = ((r > 0.55) & (g > 0.3) & (g < 0.8) & (b < 0.35) & (r - b > 0.35)).astype(np.float32)
    if region is not None:
        x0, y0, x1, y1 = region
        mm = np.zeros_like(m)
        mm[y0:y1, x0:x1] = 1
        m *= mm
    return m


def glassback(t, dur):
    def bg():
        f = vgrad(H, W, hexc('#141821'), hexc('#25303b'), 1.0)
        u = tu8(f)
        far, fm = city_layer(61, 420, 40, 200, hexc('#1c232b'), wmin=60, wmax=150)
        uf = tf(u) * (1 - fm[:, :W, None]) + far[:, :W] * fm[:, :W, None]
        u = tu8(uf)
        poly(u, [(0, 470), (W, 450), (W, H), (0, H)], hexc('#1f262d'))
        poly(u, [(0, 560), (W, 540), (W, H), (0, H)], hexc('#181d22'))
        return tf(u)
    f = cached(('gbbg',), bg).copy()
    sc = 1.85
    rgb, a = CU.scaled('gb_side', sc, 0.5)
    h, w = a.shape
    # night grade on the cut-out: cooler, darker (reveal rung 1: mostly shape + eyes)
    rgb = rgb * np.array([0.62, 0.66, 0.74], np.float32)
    ox, oy = 210, 590 - int(185 * sc)
    k = ramp(t, 0.5, 2.0)
    # puppet: body layer + head layer (split soft at the neck), head raises
    piv = (128 * sc, 92 * sc)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    hm = np.clip((piv[0] + 18 - xx) / 36, 0, 1)
    body_a = a * (1 - hm)
    M0 = np.float32([[1, 0, ox], [0, 1, oy]])
    br, ba = CU.warp_layer(rgb, body_a, M0, (W, H))
    Mh = cv2.getRotationMatrix2D(piv, -9 * k, 1.0)
    Mh[0, 2] += ox
    Mh[1, 2] += oy
    hr, ha = CU.warp_layer(rgb, a * hm, Mh, (W, H))
    f = f * (1 - ba[..., None]) + br * ba[..., None]
    f = f * (1 - ha[..., None]) + hr * ha[..., None]
    # moonlight cone from top-left (the single source) and its glint on the crystal plates
    f = light_cone(f, (150, -40), (300, 720), (900, 720), (120, 150, 180), 0.12)
    em = _eyes(rgb, a, (0, 0, int(140 * sc), int(130 * sc)))
    er, ea = CU.warp_layer(np.repeat(em[..., None], 3, -1), em, Mh, (W, H))
    f = add_glow(f, ea[..., None] * np.array([1, 0.6, 0.12], np.float32), 8, 2.5 * (0.6 + 0.4 * k))
    f = f + ea[..., None] * np.array([0.8, 0.45, 0.05], np.float32)
    # foreground rubble (depth layer)
    fg = canvas((0, 0, 0))
    poly(fg, [(0, 600), (180, 560), (260, 610), (330, 720), (0, 720)], (12, 14, 17))
    poly(fg, [(1000, 720), (1080, 620), (1180, 600), (1280, 640), (1280, 720)], (12, 14, 17))
    poly(fg, [(180, 560), (260, 610), (230, 620)], (40, 46, 54))
    m = (fg.max(-1) > 0).astype(np.float32)[..., None]
    f = f * (1 - m) + tf(fg) * m
    f = ash(f, t, 71, 110, color=(0.6, 0.62, 0.66), speed=30, alpha=0.5)
    return camera(f, t, dur, 1.0, 1.1, 0.35, 0.5, dx=4)


def mother(t, dur):
    rgbA, _ = CU.get('wm_side')
    bgc = np.median(np.concatenate([rgbA[:3].reshape(-1, 3), rgbA[:, -3:].reshape(-1, 3)]), 0)
    def bg():
        f = np.zeros((H, W, 3), np.float32) + bgc
        u = tu8(f)
        rng = np.random.default_rng(3)
        for i in range(7):
            x = rng.uniform(-50, 380) if i < 4 else rng.uniform(1050, 1300)
            wdt = rng.uniform(30, 80)
            poly(u, [(x, 0), (x + wdt, 0), (x + wdt * 1.2, H), (x - wdt * 0.2, H)], (14, 15, 17))
        return tf(u)
    f = cached(('wmbg',), bg).copy()
    sc = 4.3
    A, _ = CU.scaled('wm_side', sc, 0.7)
    B, _ = CU.scaled('wm_split', sc, 0.7)
    h, w = A.shape[:2]
    k = ramp(t, 1.0, 1.7)  # the jaw splits as she "cries"
    img = A * (1 - k) + B * k
    s = 1 + 0.03 * k
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    ell = np.clip(1.25 - np.sqrt(((xx - w * 0.5) / (w * 0.55)) ** 2 + ((yy - h * 0.48) / (h * 0.56)) ** 2), 0, 1)
    ell = np.clip(ell * 1.6, 0, 1) ** 1.5
    M = cv2.getRotationMatrix2D((w / 2, h / 2), 0, s)
    M[0, 2] += 640 - w / 2 + 60
    M[1, 2] += 360 - h / 2 + 20
    r_, a_ = CU.warp_layer(img, ell, M, (W, H))
    f = f * (1 - a_[..., None]) + r_ * a_[..., None]
    em = _eyes(img, ell, (0, 0, w, int(h * 0.5)))
    _, ea = CU.warp_layer(img, em, M, (W, H))
    f = add_glow(f, ea[..., None] * np.array([1, 0.7, 0.2], np.float32), 6, 3.0)
    # cold top light cone
    f = light_cone(f, (760, -60), (420, 720), (1200, 720), (100, 110, 120), 0.08)
    f = ash(f, t, 81, 60, color=(0.65, 0.6, 0.55), speed=20, alpha=0.4)
    return camera(f, t, dur, 1.0, 1.08, 0.55, 0.45, dx=-5)


def widow(t, dur):
    def bg():
        f = vgrad(H, W, hexc('#0a0708'), hexc('#1c1a18'))
        u = tu8(f)
        # warehouse ceiling: girders in perspective
        for k in range(5):
            y = 30 + k * 22
            poly(u, [(0, y), (W, y - 10), (W, y + 8), (0, y + 16)], hexc('#25303b') if k % 2 == 0 else hexc('#141821'))
        for x in range(-100, W + 200, 230):
            poly(u, [(x, 0), (x + 40, 0), (x + 260, 160), (x + 230, 160)], hexc('#141821'))
        return tf(u)
    f = cached(('lwbg',), bg).copy()
    sc = 2.75
    rgb, a = CU.scaled('lw_front', sc, 0.6)
    rgb = rgb[::-1].copy()  # hanging upside down from the ceiling web
    a = a[::-1].copy()
    h, w = a.shape
    pulse = 0.5 + 0.5 * math.sin(t * 2.4 - 1.2)
    desc = 25 * ramp(t, 0.2, 2.4)
    ox, oy = 640 - w // 2 + 120, -40 + int(desc)
    ym = np.clip((rgb[..., 0] - rgb[..., 2] - 0.2) * 3, 0, 1) * a
    lit = rgb * (1 + ym[..., None] * (0.25 + 0.6 * pulse))
    # web threads up to the ceiling
    wl = canvas((0, 0, 0))
    for i, x in enumerate([ox + w * 0.2, ox + w * 0.5, ox + w * 0.8, ox + w * 0.35, ox + w * 0.65]):
        line(wl, (x, 0), (ox + w * 0.5, oy + h * 0.45), (150, 145, 130), 1)
    f = f + tf(wl) * 0.35
    # warm amber light from the abdomen fills the space (the single source)
    acx, acy = ox + w * 0.5, oy + h * 0.72
    f = f + radial(W, H, acx, acy, 650, 2.0)[..., None] * np.array([0.5, 0.33, 0.08], np.float32) * (0.5 + 0.4 * pulse)
    f = over(f, lit, a, ox, oy)
    gl = np.zeros((H, W, 3), np.float32)
    gl = over(gl, np.repeat(ym[..., None], 3, -1) * np.array([1, 0.7, 0.2], np.float32), ym, ox, oy)
    f = add_glow(f, gl, 30, 0.9 * (0.4 + 0.6 * pulse))
    em = _eyes(rgb, a, (0, int(h * 0.0), w, int(h * 0.45)))
    eg = over(np.zeros((H, W, 3), np.float32), np.repeat(em[..., None], 3, -1), em, ox, oy)
    f = add_glow(f, eg * np.array([1, 0.6, 0.1], np.float32), 4, 2.0)
    f = ash(f, t, 91, 60, color=(1, 0.8, 0.45), speed=12, alpha=0.4, glow=True)
    return camera(f, t, dur, 1.0, 1.1, 0.58, 0.55, dx=-6)


def stag(t, dur):
    def bg():
        f = vgrad(H, W, hexc('#0f1418'), hexc('#202a30'))
        u = tu8(f)
        rng = np.random.default_rng(13)
        for i in range(10):
            x = rng.uniform(0, W)
            wdt = rng.uniform(12, 40)
            c = hexc('#141a1f') if i % 2 else hexc('#1a2228')
            poly(u, [(x, 0), (x + wdt, 0), (x + wdt * 1.15, H), (x - wdt * 0.15, H)], c)
        return tf(u)
    f = cached(('hsbg',), bg).copy()
    # mist band
    f = f + (value_noise(W, H, 160, 4, 3)[..., None] * 0.06 * np.array([0.6, 0.7, 0.75], np.float32))
    sc = 2.9
    rgb, a = CU.scaled('hs_body', sc, 0.6)
    rgb = rgb * np.array([0.82, 0.82, 0.86], np.float32)
    h, w = a.shape
    ox, oy = 640, -20
    k = ramp(t, 0.5, 2.0)  # slow head turn toward the victim / camera
    piv = (70 * sc, 150 * sc)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    hm = np.clip((piv[1] + 10 - yy) / 30, 0, 1) * np.clip((105 * sc - xx) / 30, 0, 1)
    M0 = np.float32([[1, 0, ox], [0, 1, oy]])
    br, ba = CU.warp_layer(rgb, a * (1 - hm), M0, (W, H))
    Mh = cv2.getRotationMatrix2D(piv, 7 * k, 1.0)
    Mh[0, 2] += ox - 8 * k * sc
    Mh[1, 2] += oy + 3 * k * sc
    hr, ha = CU.warp_layer(rgb, a * hm, Mh, (W, H))
    f = f * (1 - ba[..., None]) + br * ba[..., None]
    f = f * (1 - ha[..., None]) + hr * ha[..., None]
    # ribcage glow + eyes
    amb = _eyes(rgb, a * (1 - hm))
    _, ra = CU.warp_layer(rgb, amb, M0, (W, H))
    f = add_glow(f, ra[..., None] * np.array([1, 0.6, 0.15], np.float32), 20, 1.8 * (0.8 + 0.2 * math.sin(t * 3)))
    em = _eyes(rgb, a * hm)
    _, ea = CU.warp_layer(rgb, em, Mh, (W, H))
    f = add_glow(f, ea[..., None] * np.array([1, 0.65, 0.15], np.float32), 6, 3.0 * (0.4 + 0.6 * k))
    # the victim: foreground, back of head and shoulder, amber rim from the stag (unaware)
    lay = canvas((0, 0, 0))
    rim = canvas((0, 0, 0))
    head = [(110, 380), (150, 300), (235, 270), (320, 300), (350, 380), (340, 470), (300, 540), (310, 580), (470, 630),
            (520, 720), (-20, 720), (-20, 620), (120, 580), (130, 530), (105, 460)]
    poly(rim, [(x + 8, y - 2) for x, y in head], (150, 95, 40))
    poly(lay, head, (9, 10, 12))
    poly(lay, [(150, 302), (235, 272), (300, 290), (230, 320), (160, 330)], (17, 17, 19))
    rm = (rim.max(-1) > 0).astype(np.float32)[..., None]
    m = (lay.max(-1) > 0).astype(np.float32)[..., None]
    f = f * (1 - rm) + tf(rim) * rm
    f = f * (1 - m) + tf(lay) * m
    f = ash(f, t, 95, 50, color=(0.6, 0.62, 0.65), speed=15, alpha=0.35)
    return camera(f, t, dur, 1.0, 1.1, 0.6, 0.35, dx=-8)


# ------------------------------------------------------------------ title
def title(t, dur):
    bg = cached(('cardbg',), lambda: None)
    if bg is None:
        _cache.pop(('cardbg',), None)
        card(0, 1, 'X')
        bg = _cache[('cardbg',)]
    f = bg.copy() * 0.8
    m = cached(('title',), lambda: hand_text_mask('AFTERFALL', 170, 77, track=0.09, jitter=0.6))
    a = ramp(t, 0.05, 0.4)
    # red slash drawn across on the hit
    sl = canvas((0, 0, 0))
    k = ramp(t, 0.3, 0.55)
    x0, x1 = 300, 300 + 700 * k
    poly(sl, [(x0, 420), (x1, 392 - 0.03 * (x1 - x0)), (x1 + 6, 404 - 0.03 * (x1 - x0)), (x0 + 4, 436)], hexc('#b3261e'))
    poly(sl, [(x0 + 60, 440), (x1 - 40, 414 - 0.03 * (x1 - x0)), (x1 - 38, 420 - 0.03 * (x1 - x0)), (x0 + 62, 446)], hexc('#a23729'))
    sm = (sl.max(-1) > 0).astype(np.float32)[..., None]
    f = f * (1 - sm) + tf(sl) * sm
    stamp(f, m, W / 2, H / 2 - 30, PAL['bone'], a)
    m2 = cached(('tag',), lambda: hand_text_mask('SURVIVAL WAS ONLY THE BEGINNING', 40, 5, jitter=0.6))
    stamp(f, m2, W / 2, H / 2 + 120, PAL['parch'], ramp(t, 1.8, 2.5) * 0.9)
    f = ash(f, t, 101, 50, color=(1, 0.6, 0.3), speed=-14, alpha=0.5, glow=True)
    f = f * (1 - ramp(t, dur - 0.5, dur))
    return camera(f, t, dur, 1.0, 1.06, 0.5, 0.5)


REGISTRY = dict(card=card, space=space, crt=crt, street=street, rooftop=rooftop, looter=looter, scavenger=scavenger,
                cl_feet=cl_feet, cl_scream=cl_scream, cl_hug=cl_hug, cl_crowd=cl_crowd, watchers=watchers, impact=impact,
                crater=crater, macro=macro, glassback=glassback, mother=mother, widow=widow, stag=stag, title=title,
                black=lambda t, dur: np.zeros((H, W, 3), np.float32))

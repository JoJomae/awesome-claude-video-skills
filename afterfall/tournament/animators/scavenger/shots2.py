"""v2 shots: rigged creature cameos (no sheet pixels), faceted meteor, looter, tins sweep,
procedural mutation macros."""
import math, functools
import numpy as np
import cv2
import opensimplex

from common import *
from people import figure, face, limb as plimb
from shots import red_sky, hand, Particles, STARS, CONT, jacket
from rig import v, ChainSim, ngon, shaded, limb
import creatures as CR


# ======================================================================= faceted meteor
def faceted_rock(cv, c, r, rot0, travel, light=(1.0, -0.3), seed=1, burn=1.0):
    rng = np.random.default_rng(seed)
    n = 13
    rad = rng.uniform(0.74, 1.0, n)
    pts = [v(c[0] + r * rad[i] * math.cos(rot0 + 2 * math.pi * i / n), c[1] + r * rad[i] * math.sin(rot0 + 2 * math.pi * i / n)) for i in range(n)]
    L = v(*light) / np.linalg.norm(light)
    tv = v(*travel) / np.linalg.norm(travel)
    ctr = v(*c) + L * r * 0.18
    tones = [(38, 30, 28), (62, 48, 42), (96, 76, 62), (128, 102, 82)]
    for i in range(n):
        a, b = pts[i], pts[(i + 1) % n]
        m = (a + b) / 2 - v(*c)
        nm = m / (np.linalg.norm(m) or 1)
        lit = float(np.dot(nm, L))
        col = tones[int(np.clip((lit + 1) / 2 * 3.99, 0, 3))]
        hot = float(np.dot(nm, tv))
        if hot > 0.45:
            col = mix(col, (240, 130, 40), min(1, (hot - 0.45) * 2.2) * burn)
        cv.poly([tuple(ctr), tuple(a), tuple(b)], col)
    # second ring of facets for a chunkier, carved look
    for i in range(0, n, 2):
        a, b = pts[i], pts[(i + 1) % n]
        q = (a + b) / 2 * 0.55 + ctr * 0.45
        cv.poly([tuple(a), tuple(b), tuple(q)], shade(tones[1], 0.9))
    for j in range(6):
        a = rot0 * 1.3 + j * 2.3
        q = v(*c) + r * (0.3 + 0.1 * j) * v(math.cos(a), math.sin(a))
        cv.poly([tuple(q), tuple(q + r * 0.16 * v(math.cos(a + 1), math.sin(a + 1))), tuple(q + r * 0.07 * v(math.cos(a + 2.5), math.sin(a + 2.5)))], (34, 27, 25))
    # molten leading rim
    rim = [p for p in pts if np.dot((p - v(*c)) / r, tv) > 0.55]
    if len(rim) >= 2:
        inner = [v(*c) + (p - v(*c)) * 0.82 for p in rim[::-1]]
        cv.poly([tuple(x) for x in rim + inner], (255, 200, 110))


def meteor_trail(cv, c, r, travel, t, length=7.0, seed=0):
    tv = v(*travel) / np.linalg.norm(travel)
    back = -tv
    nrm = v(-back[1], back[0])
    for li, (Lk, wk, col) in enumerate([(length, 1.05, (130, 34, 22, 140)), (length * 0.72, 0.8, (220, 90, 32, 180)),
                                        (length * 0.45, 0.55, (255, 170, 70, 215)), (length * 0.2, 0.32, (255, 236, 190, 240))]):
        left, right = [], []
        for k in range(11):
            u = k / 10
            w = r * wk * (1 - u) ** 0.9 * (1 + 0.18 * opensimplex.noise2(k * 0.8 + li * 5, t * 2.5 + seed))
            p = v(*c) + back * (r * Lk * u)
            left.append(p + nrm * w)
            right.append(p - nrm * w * (0.9 + 0.1 * opensimplex.noise2(k, t * 3 + li)))
        cv.poly([tuple(x) for x in left + right[::-1]], col)
    # ionised streaks + embers
    rng = np.random.default_rng(seed + 3)
    for k in range(14):
        off = rng.uniform(-0.9, 0.9) * r
        st = rng.uniform(0.3, 2.0) * r
        ln = rng.uniform(1.0, 3.5) * r
        ph = (t * 2.2 + rng.random()) % 1.0
        p0 = v(*c) + back * (st + ph * r * 2) + nrm * off
        cv.line([tuple(p0), tuple(p0 + back * ln)], (255, 210, 140, 150), max(1.0, r * 0.03))


def shimmer(img, cx, cy, rad, t, amp=3.0):
    """heat shimmer: sinusoidal remap inside a soft radial mask (OpenCV remap)."""
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    m = np.clip(1 - np.hypot(xx - cx, yy - cy) / rad, 0, 1) ** 1.5
    dx = amp * m * np.sin(yy / 7.0 + t * 14.0)
    dy = amp * 0.6 * m * np.cos(xx / 9.0 + t * 11.0)
    return cv2.remap(img, (xx + dx).astype(np.float32), (yy + dy).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)


def s_space(t, d):
    u = t / d
    cam = push_cam(u, 1.0, 1.12, cx=640, cy=360, drift=(-12, 4), seed=2, t=t)
    cv = Canvas((10, 11, 20), cam)
    cv.setpar(0.2)
    for x, y, b in STARS:
        c = int(100 + 150 * b)
        s = 0.8 + 1.7 * b
        cv.poly([(x - s, y), (x, y - s), (x + s, y), (x, y + s)], (c, c, min(255, c + 15)))
    cv.setpar(0.6)
    ex, ey, er = 840, 420, 165
    cv.circle(ex, ey, er, (46, 98, 140), n=48)
    for poly in CONT:
        cv.poly([(ex + px * er * 0.95, ey + py * er * 0.95) for px, py in poly], (66, 108, 76))
    for k in range(5):  # cloud bands
        a0 = -1.0 + k * 0.45
        cv.poly([(ex + er * 0.9 * math.cos(a0), ey + er * 0.9 * math.sin(a0)), (ex + er * 0.6 * math.cos(a0 + 0.35), ey + er * 0.6 * math.sin(a0 + 0.35)),
                 (ex + er * 0.4 * math.cos(a0 + 0.2), ey + er * 0.45 * math.sin(a0 + 0.2))], (170, 190, 200, 120))
    # night side (hard terminator), sun from the left
    cv.poly([(ex + er * 0.15, ey - er * 0.99)] + [(ex + er * math.cos(a), ey + er * math.sin(a)) for a in np.linspace(-1.42, 1.62, 18)] + [(ex - er * 0.02, ey + er)], (8, 12, 22, 225))
    cv.setpar(1.0)
    mx, my = lerp(330, 470, u), lerp(240, 300, u)
    travel = (ex - mx, ey - my)
    meteor_trail(cv, (mx, my), 78, travel, t, length=6.5)
    faceted_rock(cv, (mx, my), 78, t * 0.15, travel, light=(-1.0, -0.4), seed=4)
    img = cv.array()
    sx, sy = apply_M(cam.M(), mx, my)
    img = add_glow(img, [(sx, sy, 1.0)], (240, 120, 40), 200, 0.45)
    gx, gy = apply_M(cam.M(0.6), ex, ey)
    img = add_glow(img, [(gx - 30, gy - 10, 1.0)], (70, 130, 200), 380, 0.25)
    return img


def s_meteor_sky(t, d):
    u = t / d
    cam = push_cam(u, 1.0, 1.07, cx=640, cy=330, drift=(0, -3), seed=11, t=t)
    cv = Canvas((40, 12, 10), cam)
    cv.setpar(0.3)
    red_sky(cv, 560, top=(46, 14, 14), mid=(120, 42, 24), low=(196, 96, 46))
    cv.setpar(0.5)
    c0, c1 = v(1080, 40), v(700, 250)  # entering top-right at ~30 degrees
    c = c0 + (c1 - c0) * u
    r = 150 * lerp(1.0, 1.25, u)
    travel = tuple(c1 - c0)
    meteor_trail(cv, tuple(c), r, travel, t, length=5.0, seed=2)
    faceted_rock(cv, tuple(c), r, 0.4 + t * 0.05, travel, light=(-0.6, 0.8), seed=9)
    cv.setpar(1.0)
    # ridge + watchers in silhouette (one mother pulls her child closer at ~2 s)
    cv.poly([(-200, 760), (-200, 560), (300, 585), (700, 600), (1100, 580), (1500, 590), (1500, 760)], (12, 8, 9))
    e = ease_io((t - 1.8) / 1.0)
    sil = (12, 8, 9)
    figure(cv, 300, 592, 205, 1, None, col=sil, col2=sil, arms=(0.4, -0.2, 0.5, 0.3), legs=(0.18, -0.16, 0.05, 0.0))
    hc_m = figure(cv, 520, 592, 190, 1, None, col=sil, col2=sil, arms=(lerp(0.5, 1.1, e), -0.15, lerp(0.4, 1.5, e), 0.2), legs=(0.12, -0.14, 0.0, 0.0))
    figure(cv, lerp(600, 562, e), 592, 105, -1, None, col=sil, col2=sil, arms=(0.9, 0.3, 1.0, 0.4), legs=(0.1, -0.1, 0.0, 0.0), head_tilt=-0.3 * e)
    figure(cv, 840, 592, 215, 1, None, col=sil, col2=sil, arms=(0.15, -0.2, 0.1, 0.2), legs=(0.2, -0.18, 0.05, 0.0))
    for (hx, hy, h) in [(300, 592 - 205 * 6.9 / 7.5, 205), (520, 592 - 190 * 6.9 / 7.5, 190), (840, 592 - 215 * 6.9 / 7.5, 215)]:
        cv.poly([(hx + h * 0.02, hy - h * 0.07), (hx + h * 0.09, hy - h * 0.04), (hx + h * 0.06, hy - h * 0.02)], (240, 150, 70, 220))
    pts = Particles(60, 21, ((-50, 1330), (300, 760)), (0, 4, 4.0), ((-20, 20), (-50, -20)), turb=15, size=(1.5, 3.5))
    pos, age, alive = pts.state(t)
    for (x, y), s in zip(pos, pts.size):
        cv.poly([(x - s, y), (x, y - s), (x + s, y), (x, y + s)], (250, 160, 70, 220))
    img = cv.array()
    sx, sy = apply_M(cam.M(0.5), *c)
    img = add_glow(img, [(sx, sy, 1.0)], (240, 120, 40), 380, 0.4 + 0.15 * u)
    img = shimmer(img, sx, sy, r * 1.8, t, 2.5)
    return img


# ======================================================================= looter
def s_looter(t, d):
    u = t / d
    cam = push_cam(u, 1.0, 1.07, cx=700, cy=380, drift=(-8, 0), seed=7, t=t)
    cv = Canvas((18, 14, 16), cam)
    cv.rect(-200, -200, 1500, 600, (40, 30, 30))
    for x in range(-200, 1500, 110):
        cv.rect(x, -200, x + 4, 600, (32, 24, 25))
    cv.rect(-200, 600, 1500, 900, (26, 20, 20))
    cv.rect(-200, 592, 1500, 606, (60, 44, 38))
    cv.rect(540, 70, 1200, 140, (26, 36, 42))
    cv.text(870, 106, 'ELECTRONICS', 46, (160, 176, 172))
    wx0, wy0, wx1, wy1 = 560, 180, 1180, 540
    cv.rect(wx0 - 16, wy0 - 16, wx1 + 16, wy1 + 16, (20, 16, 18))
    cv.rect(wx0, wy0, wx1, wy1, (30, 42, 50))
    smash = 0.62
    grab = ease((t - 0.85) / 0.35)
    for i, x in enumerate(range(600, 1150, 140)):
        if i == 0 and t > 0.85:
            continue
        cv.rect(x, 400, x + 110, 520, (44, 46, 50))
        cv.rect(x + 10, 410, x + 100, 482, (70, 96, 108) if i % 2 else (58, 74, 84))
    if t < smash:
        cv.poly([(wx0, wy0), (wx0 + 170, wy0), (wx0 + 50, wy1)], (130, 160, 170, 45))
        cv.poly([(wx0 + 320, wy0), (wx0 + 400, wy0), (wx0 + 250, wy1), (wx0 + 190, wy1)], (130, 160, 170, 35))
    else:
        rng = np.random.default_rng(2)
        cv.poly([(wx0, wy0 + 60), (wx0 + 150, wy0 + 150), (wx0 + 120, wy0 + 330), (wx0, wy1 - 20)], (16, 14, 16))
        for k in range(14):
            q = rng.uniform(0.05, 0.9)
            L = rng.uniform(30, 120)
            bw = rng.uniform(30, 70)
            if k % 2:
                x = wx0 + 160 + q * (wx1 - wx0 - 160)
                cv.poly([(x, wy0), (x + bw, wy0), (x + bw * 0.4, wy0 + L)], (140, 170, 180, 90))
            else:
                y = wy0 + q * (wy1 - wy0)
                cv.poly([(wx0 + 150, y), (wx0 + 150, y + bw), (wx0 + 150 + L, y + bw * 0.5)], (140, 170, 180, 90))
    # street-fire light from the left (one source): warm cone across the looter
    cv.poly([(-300, 120), (-300, 520), (900, 900), (1200, 700)], (255, 140, 60, 26))
    jack, jack_d = (168, 92, 56), (92, 48, 34)
    if t < 1.15:
        # wind up, then drive the elbow through the glass, then reach in for the TV
        wind = ease(t / 0.4)
        strike = ease((t - 0.4) / 0.22)
        s1 = lerp(lerp(0.2, -0.9, wind), 1.75, strike)
        e1 = lerp(0.4, 2.6, max(wind, strike))
        if t > 0.85:
            s1 = lerp(1.75, 1.45, grab)
            e1 = lerp(2.6, 0.3, grab)
        lean = lerp(-0.15, 0.3, strike)
        hc = figure(cv, 470, 690, 470, 1, None, lean=lean, col=jack, col2=jack_d, arms=(s1, -0.3, e1, 0.5), hood=True, legs=(0.3, -0.35, 0.1, 0.35), legcol=(46, 44, 56))
        if t > 0.85:
            hx = 470 + 470 / 7.5 * (math.sin(s1) * 1.45 + math.sin(s1 - e1) * 1.35)
            hy = 690 - 470 / 7.5 * 6.1 + 470 / 7.5 * (math.cos(s1) * 1.45 + math.cos(s1 - e1) * 1.35)
            tvx, tvy = lerp(620, hx, grab), lerp(460, hy, grab)
            cv.rect(tvx - 40, tvy - 70, tvx + 80, tvy + 20, (44, 46, 50))
            cv.rect(tvx - 30, tvy - 60, tvx + 70, tvy + 2, (70, 96, 108))
    else:
        tr = t - 1.15
        x = 470 - 620 * tr
        figure(cv, x, 690, 470, -1, ph=tr * 12, lean=0.3, col=jack, col2=jack_d, hood=True, carry=True, arms=(1.3, 1.1, 2.0, 1.9), legcol=(46, 44, 56))
    if t >= smash:
        ts = t - smash
        rng = np.random.default_rng(8)
        n = 90
        ang = rng.uniform(math.pi * 0.55, math.pi * 1.6, n)
        spd = rng.uniform(200, 800, n)
        px = 620 + np.cos(ang) * spd * ts
        py = 380 + np.sin(ang) * spd * ts * 0.7 + 1100 * ts ** 2
        rot = rng.uniform(0, 6, n) + ts * rng.uniform(-9, 9, n)
        sz = rng.uniform(5, 16, n)
        for i in range(n):
            if py[i] < 700:
                s = sz[i]
                cv.poly([(px[i] + s * math.cos(rot[i]), py[i] + s * math.sin(rot[i])), (px[i] + s * 0.5 * math.cos(rot[i] + 2.3), py[i] + s * 0.5 * math.sin(rot[i] + 2.3)),
                         (px[i] + s * 0.8 * math.cos(rot[i] + 4), py[i] + s * 0.8 * math.sin(rot[i] + 4))], (190, 215, 220, 220))
    img = cv.array()
    if smash <= t < smash + 0.1:
        img = img + 0.2 * (1 - (t - smash) / 0.1)
    img = add_glow(img, [(-40, 380, 1.0)], (255, 120, 40), 420, 0.45 + 0.08 * math.sin(t * 13))
    return img


# ======================================================================= tins sweep
def s_tins(t, d):
    u = t / d
    cam = push_cam(u, 1.0, 1.07, cx=640, cy=380, drift=(6, -2), seed=8, t=t)
    cv = Canvas((18, 18, 22), cam)
    cv.rect(-200, -200, 1500, 900, (24, 24, 30))
    sy = 430
    cv.rect(380, sy, 1500, sy + 28, (70, 54, 42))
    cv.rect(380, sy + 28, 1500, sy + 44, (40, 30, 26))
    cv.rect(380, 150, 1500, 176, (70, 54, 42))
    for i in range(6):
        x = 420 + i * 150
        cv.rect(x, 176 - 0, x + 110, 176 - 0 + 0, (0, 0, 0))
    # back-row tins on the top shelf
    for i in range(7):
        x = 420 + i * 150
        cv.rect(x, 20, x + 100, 150, (92, 94, 96))
        cv.rect(x, 50, x + 100, 120, [(120, 50, 40), (60, 84, 96), (150, 126, 70)][i % 3])
    # the bag (open sack) below the shelf edge
    cv.poly([(110, 760), (130, 520), (230, 490), (380, 500), (440, 540), (430, 760)], (110, 92, 66))
    cv.poly([(130, 520), (230, 490), (380, 500), (440, 540), (300, 560), (180, 555)], (40, 32, 26))
    cv.poly([(330, 760), (360, 560), (440, 540), (430, 760)], (80, 66, 48))
    # hand: reaches in (0-0.45), sweeps three tins left into the bag (0.45-1.05), holds
    reach = ease(t / 0.45)
    sweep = ease_io((t - 0.45) / 0.6)
    hx = lerp(1450, 960, reach) - 640 * sweep
    hy = sy - 75
    tins = []
    for i, x0 in enumerate([580, 700, 820]):
        x = min(x0, hx - 70 - (2 - i) * 112)
        fall = 0.0
        if x < 400:
            ttip = (x0 - 400 + (2 - i) * 112 + 70)
            # time at which this tin crossed the shelf edge
            fall = max(0.0, (400 - x) / 640 * 0.6)
            x = max(x, 250 + i * 40)
        y = sy - 120 + min(260, 1800 * fall ** 2)
        tins.append((x, y, i))
    for x, y, i in tins:
        cv.rect(x, y, x + 100, y + 120, (100, 102, 104))
        cv.rect(x, y + 24, x + 100, y + 96, [(130, 52, 40), (150, 126, 70), (62, 88, 100)][i])
        cv.rect(x + 62, y, x + 100, y + 120, (60, 62, 66, 150))
        cv.poly([(x, y), (x + 100, y), (x + 94, y - 10), (x + 6, y - 10)], (150, 150, 148))
    for i in range(4):  # remaining tins on the right
        x = 980 + i * 120
        cv.rect(x, sy - 120, x + 100, sy, (100, 102, 104))
        cv.rect(x, sy - 96, x + 100, sy - 24, [(62, 88, 100), (130, 52, 40)][i % 2])
    # forearm + hand (palm edge leading the sweep)
    plimb(cv, (hx + 60, hy + 10), (hx + 760, hy - 60), 52, 66, (58, 52, 56))
    cv.poly([(hx - 10, hy - 60), (hx + 70, hy - 70), (hx + 80, hy + 60), (hx - 5, hy + 70)], P['skin'])
    cv.poly([(hx - 10, hy - 60), (hx + 10, hy - 62), (hx + 15, hy + 68), (hx - 5, hy + 70)], P['skinmid'])
    # flashlight cone from above-left (one source)
    cv.poly([(-120, -150), (60, -160), (1100, 760), (420, 820)], (220, 214, 180, 30))
    img = cv.array()
    return add_glow(img, [(*apply_M(cam.M(), -30, -150), 1.0)], (225, 220, 185), 300, 0.4)


# ======================================================================= mutation macros
def macro_crystal(t, d):
    u = t / d
    cam = push_cam(u, 1.0, 1.1, seed=31, t=t)
    cv = Canvas((40, 40, 46), cam)
    rng = np.random.default_rng(4)
    g = ease((t - 0.05) / (d * 0.8))
    crack_c = v(660, 420)
    for row in range(-1, 10):
        for col in range(-1, 12):
            cx = col * 120 + (60 if row % 2 else 0)
            cy = row * 90
            dvec = v(cx, cy) - crack_c
            dist = np.linalg.norm(dvec) + 1e-6
            push = 40 * g * max(0, 1 - dist / 380)
            q = v(cx, cy) + dvec / dist * push
            tilt = 0.25 * g * max(0, 1 - dist / 380)
            pts = ngon(q, 66, 50, 6, rot0=0.5 + tilt, jitter=0.06, seed=(row + 1) * 20 + col + 1)
            shaded(cv, pts, (82, 82, 88) if (row + col) % 3 else (70, 70, 76), (52, 52, 58), light=(-0.5, -1))
            cv.poly([pts[3], pts[4], (q[0], q[1] - 8)], (110, 110, 116))
    # crystal shards pushing through the scales
    for k, (dx, h, w, lean) in enumerate([(0, 520, 95, -0.15), (-150, 330, 70, -0.45), (140, 380, 75, 0.3), (60, 220, 50, 0.05)]):
        gg = ease((t - 0.08 * k) / (d * 0.75))
        hh = h * gg
        b = crack_c + v(dx, 60)
        tip = b + v(lean * hh, -hh)
        cv.poly([tuple(b + v(-w, 0)), tuple(tip), tuple(b + v(w, 0))], (196, 206, 214, 200))
        cv.poly([tuple(b + v(w * 0.1, 0)), tuple(tip), tuple(b + v(w, 0))], (120, 134, 146, 225))
        cv.poly([tuple(b + v(-w * 0.7, 0)), tuple(tip), tuple(b + v(-w * 0.45, -hh * 0.2))], (240, 242, 238, 230))
        cv.poly([tuple(b + v(-w * 0.2, -10)), tuple(b + v(lean * hh * 0.4, -hh * 0.45)), tuple(b + v(w * 0.2, -10))], (230, 170, 80, 120))
    img = cv.array()
    return add_glow(img, [(*apply_M(cam.M(), *crack_c - v(0, 120)), 1.0)], (220, 210, 190), 260, 0.25 * g)


def macro_fungus(t, d):
    u = t / d
    cam = push_cam(u, 1.0, 1.1, seed=32, t=t)
    cv = Canvas((40, 30, 28), cam)
    for k in range(26):
        x = -100 + k * 60
        sway = 6 * math.sin(t * 2 + k)
        cv.poly([(x, -100), (x + 90, -100), (x + 60 + sway, 820), (x + 20 + sway, 760)], [(86, 66, 58), (62, 48, 42), (104, 82, 70)][k % 3])
    rng = np.random.default_rng(6)
    for k in range(9):
        cx, cy = rng.uniform(250, 1050), rng.uniform(150, 620)
        g = ease((t - 0.06 * k) / (d * 0.7))
        r = rng.uniform(70, 130) * g
        if r < 2:
            continue
        pts = [(cx + r * math.cos(math.pi + math.pi * i / 8), cy + r * 0.45 * math.sin(math.pi + math.pi * i / 8)) for i in range(9)]
        cv.poly(pts + [(cx + r, cy + r * 0.1), (cx - r, cy + r * 0.1)], (210, 196, 172))
        cv.poly([(cx - r, cy), (cx + r, cy), (cx + r * 0.8, cy + r * 0.16), (cx - r * 0.85, cy + r * 0.14)], (150, 136, 118))
        for j in range(3):
            cv.poly([(cx - r * 0.6 + j * r * 0.5, cy - r * 0.08), (cx - r * 0.4 + j * r * 0.5, cy - r * 0.3), (cx - r * 0.35 + j * r * 0.5, cy - r * 0.08)], (230, 220, 200))
    return cv.array()


def macro_abdomen(t, d):
    u = t / d
    cam = push_cam(u, 1.0, 1.1, seed=33, t=t)
    cv = Canvas((24, 18, 12), cam)
    pulse = 0.6 + 0.4 * math.sin(math.pi * clamp01(t / d))
    cv.circle(640, 420, 520, mix((110, 72, 26), (170, 120, 44), pulse), n=40)
    rng = np.random.default_rng(7)
    for k in range(9):
        c = v(rng.uniform(300, 980), rng.uniform(150, 650))
        rr = rng.uniform(50, 110) * (0.9 + 0.15 * math.sin(t * 5 + k))
        cv.poly(ngon(c, rr, rr, 9), mix((214, 160, 60), (255, 222, 120), pulse) + (230,))
        cv.poly(ngon(c, rr * 0.45, rr * 0.45, 7), (255, 245, 200, int(220 * pulse)))
    for k in range(8):
        pts = [(rng.uniform(0, 1280), -50)]
        for j in range(6):
            pts.append((pts[-1][0] + rng.uniform(-90, 90), pts[-1][1] + 150))
        cv.line(pts, (70, 50, 30, 220), 9)
    # a thorny leg crossing the foreground
    plimb(cv, (-50, 700), (1330, 120), 40, 26, (60, 52, 46))
    for k in range(5):
        p = v(150 + k * 250, 700 - (150 + k * 250 + 50) * 0.42)
        cv.poly([tuple(p), tuple(p + v(30, -5)), tuple(p + v(10, -60))], (60, 52, 46))
    img = cv.array()
    return add_glow(img, [(640, 420, 1.0)], (255, 190, 80), 500, 0.15 * pulse)


def macro_antler(t, d):
    u = t / d
    cam = push_cam(u, 1.0, 1.1, seed=34, t=t)
    cv = Canvas((30, 36, 42), cam)
    cv.poly([(300, -100), (560, -100), (1300, 760), (700, 820)], (170, 190, 200, 22))
    sp = ease((t - 0.05) / (d * 0.6))
    base, tipp = v(60, 860), v(470, 470)
    plimb(cv, tuple(base), tuple(tipp), 110, 80, (150, 126, 106))
    plimb(cv, tuple(base + v(30, 0)), tuple(tipp + v(15, 0)), 40, 30, (84, 68, 58))
    # the tip splits into two tines that spread apart, a crack glowing amber between them
    a0 = math.atan2(tipp[1] - base[1], tipp[0] - base[0])
    for side in (-1, 1):
        a = a0 + side * 0.5 * sp
        L = 260 + 200 * sp
        e = tipp + L * v(math.cos(a), math.sin(a))
        plimb(cv, tuple(tipp), tuple(e), 78, 22, (166, 140, 118) if side < 0 else (122, 100, 84))
    cv.poly([tuple(tipp + v(-14, 14)), tuple(tipp + v(14, -14)), tuple(tipp + 300 * sp * v(math.cos(a0), math.sin(a0)))], (240, 150, 50))
    # new tine pushing out of the beam
    nb = base + (tipp - base) * 0.55
    plimb(cv, tuple(nb), tuple(nb + 260 * sp * v(0.9, 0.2)), 34, 8, (126, 104, 88))
    img = cv.array()
    return add_glow(img, [(*apply_M(cam.M(), *(tipp + v(80, -80))), 1.0)], (240, 150, 50), 200, 0.5 * sp)


def s_macros(t, d):
    fns = [macro_crystal, macro_fungus, macro_abdomen, macro_antler]
    seg = d / len(fns)
    i = min(len(fns) - 1, int(t / seg))
    return fns[i](t - i * seg, seg)


# ======================================================================= creature cameos (reveal ladder)
def s_glassback(t, d):
    """1st rung: a silhouette on the rubble highway, backlit by a distant fire, only its eye and crystals catching light."""
    u = t / d
    cam = push_cam(u, 1.0, 1.08, cx=560, cy=430, drift=(10, -4), seed=20, t=t)
    cv = Canvas((20, 22, 30), cam)
    cv.setpar(0.3)
    for i in range(5):
        cv.rect(-300, -300 + i * 160, 1600, -300 + (i + 1) * 160 + 1, mix((16, 18, 26), (96, 50, 32), (i / 4) ** 2))
    cv.setpar(0.5)
    # broken overpass and leaning lamp posts
    cv.poly([(-300, 190), (560, 230), (600, 270), (-300, 250)], (26, 26, 32))
    cv.poly([(560, 230), (680, 300), (650, 320), (600, 270)], (30, 30, 36))
    for x in (40, 380):
        cv.rect(x, 250, x + 46, 600, (22, 22, 28))
    cv.line([(1000, 600), (1060, 250), (1120, 240)], (24, 24, 30), 8)
    cv.setpar(1.0)
    # cracked highway + lane marks + tilted slabs
    cv.poly([(-300, 900), (-300, 560), (1600, 540), (1600, 900)], (34, 34, 38))
    for k in range(6):
        x = 100 + k * 230
        cv.poly([(x, 600), (x + 120, 598), (x + 115, 606), (x - 5, 608)], (90, 86, 70))
    cv.poly([(140, 640), (360, 600), (420, 700), (160, 730)], (44, 44, 50))
    cv.poly([(140, 640), (360, 600), (365, 612), (150, 650)], (70, 68, 70))
    # overturned car silhouette
    cv.poly([(1020, 600), (1040, 520), (1150, 500), (1260, 515), (1290, 600)], (20, 20, 24))
    # creature: stalks in, stops, anticipation dip, raises head 15 deg, flicks tongue
    P = CR.glassback_pose(t, walk=(0.0, 1.6), head=(1.65, 0.9), tongue_t=2.4)
    CR.draw_glassback(cv, P, (900, 600), 92, dark=0.6)
    # foreground rubble (parallax)
    cv.setpar(1.3)
    cv.poly([(-300, 900), (-300, 680), (60, 660), (240, 720), (300, 900)], (14, 14, 17))
    cv.poly([(1100, 900), (1160, 710), (1350, 690), (1600, 700), (1600, 900)], (14, 14, 17))
    cv.setpar(1.0)
    # moon cone from upper right
    cv.poly([(980, -120), (1120, -120), (760, 760), (300, 760)], (130, 150, 170, 18))
    dust = Particles(50, 77, ((-50, 1330), (200, 700)), (0, 5, 5.0), ((-15, 5), (-6, 6)), turb=12, size=(1, 2.5))
    pos, age, alive = dust.state(t)
    for (x, y), s in zip(pos, dust.size):
        cv.poly([(x - s, y), (x, y - s), (x + s, y), (x, y + s)], (150, 140, 130, 120))
    img = cv.array()
    img = add_glow(img, [(*apply_M(cam.M(0.3), 640, 600), 1.0)], (230, 110, 40), 500, 0.22)
    img = add_glow(img, [(*apply_M(cam.M(), *P['eye_px']), 1.0)], (255, 170, 50), 26, 1.0)
    return img


@functools.lru_cache(maxsize=2)
def mother_chains(d, o, s):
    return ChainSim(lambda tt: CR.mother_strip_anchors(tt, o, s), 11, 0.14 * s, 5, d, gravity=9.8 * s, damping=0.6,
                    wind=lambda tt: 60 * math.sin(tt * 1.3))


def s_mother(t, d):
    """2nd rung: eyes in the dark at the forest tree line, then a medium shot as she rises and her jaw splits."""
    u = t / d
    cam = push_cam(u, 1.0, 1.12, cx=520, cy=330, drift=(-8, -3), seed=21, t=t)
    cv = Canvas((20, 24, 28), cam)
    cv.setpar(0.3)
    for i in range(5):
        cv.rect(-300, -300 + i * 170, 1600, -300 + (i + 1) * 170 + 1, mix((16, 20, 26), (46, 56, 62), i / 4))
    # far pines
    rng = np.random.default_rng(3)
    for k in range(16):
        x = -200 + k * 110 + rng.uniform(-30, 30)
        h = rng.uniform(260, 420)
        cv.poly([(x, 560 - h), (x + 55, 560), (x - 55, 560)], (24, 32, 34))
    cv.setpar(0.65)
    for x, w2 in [(60, 60), (260, 40), (1080, 70), (1220, 50)]:
        cv.poly([(x, -300), (x + w2, -300), (x + w2 * 1.15, 760), (x - w2 * 0.15, 760)], (18, 20, 22))
    cv.setpar(1.0)
    cv.rect(-300, 650, 1600, 900, (26, 28, 26))
    # moonlight cone from upper left (one source)
    cv.poly([(80, -150), (260, -150), (1000, 760), (240, 760)], (170, 190, 200, 24))
    o, s = (760, 680), 150
    P = CR.mother_pose(t, step=(0.1, 0.8), cry=(1.2, 1.2))
    ch = mother_chains(d, o, s).at(t)
    darkness = lerp(0.55, 1.0, ease((t - 0.2) / 1.0))  # emerges from the dark
    CR.draw_mother(cv, P, o, s, chains=ch, dark=darkness)
    cv.setpar(1.3)
    cv.poly([(-300, 900), (-300, 700), (200, 690), (300, 760), (260, 900)], (14, 16, 14))
    for k in range(9):
        x = -100 + k * 40
        cv.poly([(x, 720), (x + 14, 600 + 10 * math.sin(t * 2 + k)), (x + 24, 720)], (20, 26, 20))
    cv.setpar(1.0)
    img = cv.array()
    img = add_glow(img, [(*apply_M(cam.M(), *P['eye_px']), 1.0)], (255, 210, 140), 22, 1.0)
    return img


def s_widow(t, d):
    """3rd rung: close; she drops on silk from the warehouse ceiling, legs flexing out to grab, abdomen pulsing."""
    u = t / d
    cam = push_cam(u, 1.0, 1.1, cx=640, cy=330, drift=(6, 4), seed=22, t=t)
    cv = Canvas((16, 17, 22), cam)
    cv.setpar(0.4)
    vp = (640, -420)
    for k in range(-6, 7):
        x = 640 + k * 260
        cv.poly([(vp[0] + k * 20, vp[1]), (vp[0] + k * 20 + 8, vp[1]), (x + 30, 820), (x - 30, 820)], (30, 32, 38))
    for y in (40, 180, 350):
        cv.rect(-300, y, 1600, y + 26 * (1 + y / 300), (36, 38, 44))
        cv.rect(-300, y + 26 * (1 + y / 300), 1600, y + 32 * (1 + y / 300), (20, 21, 26))
    # old web sheets in the rafters
    for k in range(6):
        x0 = 100 + k * 210
        cv.line([(x0, 70), (x0 + 120, 210), (x0 + 60, 380)], (200, 196, 186, 70), 1.5)
    cv.setpar(1.0)
    o, s = (640, 400), 118
    P = CR.widow_pose(t, desc=(0.0, 1.5), drop=2.6)
    CR.draw_widow(cv, P, o, s, t)
    img = cv.array()
    pulse = P['pulse']
    ax, ay = apply_M(cam.M(), *P['abd_px'])
    img = add_glow(img, [(ax, ay, 1.0)], (255, 190, 70), 260, 0.35 + 0.45 * pulse)
    img = add_glow(img, [(ax, ay + 60, 1.0)], (255, 160, 50), 620, 0.18 + 0.2 * pulse)
    img = add_glow(img, [(*apply_M(cam.M(), *e), 1.0) for e in P['eyes_px']], (255, 180, 60), 10, 0.6)
    return img


def stag_kw():
    return dict(walk_speed=0.9, turn=(9.0, 1.0))


@functools.lru_cache(maxsize=2)
def stag_chains(d, o, s):
    return ChainSim(lambda tt: CR.stag_strip_anchors(tt, o, s, **stag_kw()), 11, 0.15 * s, 5, d, gravity=9.8 * s, damping=0.6,
                    wind=lambda tt: 80 * math.sin(tt * 1.1))


def s_stag_full(t, d):
    """4th rung: beside a survivor. Full body in the overgrown street, reverse-jointed legs stepping."""
    u = t / d
    cam = push_cam(u, 1.0, 1.08, cx=640, cy=380, drift=(-6, -2), seed=23, t=t)
    cv = Canvas((26, 32, 36), cam)
    cv.setpar(0.3)
    for i in range(5):
        cv.rect(-300, -300 + i * 170, 1600, -300 + (i + 1) * 170 + 1, mix((22, 28, 34), (64, 74, 78), i / 4))
    cv.setpar(0.55)
    for x, w2, h in [(-100, 260, 420), (180, 200, 300), (900, 280, 460), (1180, 220, 340)]:
        cv.rect(x, 640 - h, x + w2, 640, (30, 34, 40))
        for k in range(4):
            cv.rect(x + 30 + k * 50, 640 - h + 40, x + 52 + k * 50, 640 - h + 80, (20, 24, 28))
        # vines hanging from the roofline
        for k in range(5):
            vx = x + 20 + k * w2 / 5
            cv.line([(vx, 640 - h), (vx + 6, 640 - h + 60 + 30 * (k % 3)), (vx - 4, 640 - h + 120 + 40 * (k % 2))], (40, 56, 40), 3)
    cv.setpar(1.0)
    cv.poly([(-300, 900), (-300, 640), (1600, 630), (1600, 900)], (40, 42, 44))
    for k in range(14):
        x = -200 + k * 120
        cv.poly([(x, 650), (x + 20, 600 + 15 * (k % 3)), (x + 40, 650)], (44, 64, 44))
    cv.poly([(-300, 690), (1600, 680), (1600, 700), (-300, 708)], (54, 54, 56))
    o, s = (860, 650), 98
    P = CR.stag_pose(t, **stag_kw())
    ch = stag_chains(d, o, s).at(t)
    CR.draw_stag(cv, P, o, s, chains=ch)
    # survivor hiding behind a wrecked car in the foreground, terrified, hand over her mouth
    cv.setpar(1.25)
    face(cv, 1110, 470, 190, turn=-0.45, brow=1.0, eye_open=1.45, mouth=0.25, female=True, light=-1, hair=(40, 26, 20), look=(-0.8, -0.2))
    hand(cv, 1080, 560, 64, 2.7, P_SKIN, P_SKINMID)
    cv.poly([(820, 900), (860, 610), (1000, 590), (1400, 600), (1500, 900)], (30, 30, 34))
    cv.poly([(860, 610), (1000, 590), (1400, 600), (1400, 625), (870, 632)], (60, 62, 66))
    cv.setpar(1.0)
    img = cv.array()
    img = add_glow(img, [(*apply_M(cam.M(), *P['glow_px']), 1.0)], (240, 150, 40), 120, 0.55)
    img = add_glow(img, [(*apply_M(cam.M(), *e), 1.0) for e in P['eyes_px']], (255, 180, 60), 18, 0.9)
    return img


P_SKIN, P_SKINMID = P['skin'], P['skinmid']


@functools.lru_cache(maxsize=2)
def stag_head_chains(d):
    def anchors(tt):
        return [(560 + 40 * k, 470 + 25 * k) for k in range(6)]
    return ChainSim(anchors, 6, 40, 5, d, gravity=1500, damping=0.6, wind=lambda tt: 120 * math.sin(tt * 1.4))


def s_stag_skull(t, d):
    """close-up: the skull fills half the frame, turns 20 deg to camera, eyes flare."""
    u = t / d
    cam = push_cam(u, 1.0, 1.12, cx=520, cy=300, drift=(-4, -6), seed=24, t=t)
    cv = Canvas((24, 30, 34), cam)
    cv.setpar(0.3)
    for i in range(5):
        cv.rect(-300, -300 + i * 170, 1600, -300 + (i + 1) * 170 + 1, mix((20, 26, 30), (56, 64, 68), i / 4))
    cv.setpar(0.5)
    for x in (120, 300, 1000, 1180):
        cv.poly([(x, -300), (x + 26, -300), (x + 32, 760), (x - 6, 760)], (28, 34, 38))
    cv.setpar(1.0)
    C = dict(CR.HS)
    turn = ease_io((t - 0.3) / 1.0)
    flare = ease((t - 1.1) / 0.4)
    s = 260
    o = (560.0, 230.0 + 6 * math.sin(t * 1.5))  # head base in px; creature units -> px via T(o, s, p)
    plimb(cv, (760, 780), (585, 260), 170, 90, C['hide'])
    plimb(cv, (820, 780), (640, 280), 70, 46, C['hide_d'])
    from rig import strip
    for k, chn in enumerate(stag_head_chains(d).at(t)):
        strip(cv, chn, 20, C['hide'] if k % 2 else C['hide_d'], seed=k)
    PP = {}
    CR.stag_head(cv, o, s, v(0, 0), math.radians(50) - math.radians(20) * turn, turn, C, PP, flare)
    img = cv.array()
    img = add_glow(img, [(*apply_M(cam.M(), *e), 1.0) for e in PP['eyes_px']], (255, 180, 60), 34 + 30 * flare, 0.7 + 1.3 * flare)
    img = add_glow(img, [(*apply_M(cam.M(), 760, 780), 1.0)], (240, 150, 40), 260, 0.3)
    return img

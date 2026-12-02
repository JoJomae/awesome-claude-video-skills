"""All shots of the AFTERFALL trailer. Each shot is fn(t, d) -> float RGB (H,W,3) in 0..1,
t = local time in seconds, d = shot duration."""
import math, functools
import numpy as np
import cv2
from PIL import Image, ImageDraw
import opensimplex

from common import *
from people import figure, face, limb

opensimplex.seed(11)


# ======================================================================= cards
@functools.lru_cache(maxsize=16)
def card_image(lines, size=86, col=P['bone'], font=FONT_HAND, spacing=1.25):
    """hand-lettered caps: per-letter size/baseline/rotation jitter (static, no boil)."""
    sc = 2
    img = Image.new('RGBA', (W * sc, H * sc), (0, 0, 0, 0))
    rng = np.random.default_rng(abs(hash(lines)) % 9999)
    n = len(lines)
    for li, (line, rel) in enumerate(lines):
        fs = int(size * rel * sc)
        letters = []
        for ch in line:
            f = font_at(font, int(fs * rng.uniform(0.9, 1.08)))
            bb = f.getbbox(ch)
            letters.append((ch, f, (bb[2] - bb[0]) if ch != ' ' else fs * 0.35))
        tw = sum(l[2] for l in letters) + 0.06 * fs * len(letters)
        x = W * sc / 2 - tw / 2
        y = H * sc / 2 + (li - (n - 1) / 2) * size * sc * spacing
        for ch, f, wch in letters:
            if ch != ' ':
                g = Image.new('RGBA', (int(fs * 2), int(fs * 2)), (0, 0, 0, 0))
                ImageDraw.Draw(g).text((fs * 0.5, fs * 0.25), ch, font=f, fill=col + (255,))
                g = g.rotate(rng.uniform(-3.5, 3.5), resample=Image.BICUBIC)
                img.alpha_composite(g, (int(x - fs * 0.5), int(y - fs * 0.85 + rng.uniform(-4, 4) * sc)))
            x += wch + 0.06 * fs
    a = np.asarray(img, np.float32) / 255.0
    return cv2.resize(a, (W, H), interpolation=cv2.INTER_AREA)


def card(t, d, lines, size=86, fade_in=0.35, fade_out=0.3, bg=P['ink']):
    base = np.empty((H, W, 3), np.float32)
    base[:] = np.array(bg, np.float32) / 255 * 0.85
    # faint dark-to-darker diagonal tone (flat bands)
    u = t / d
    z = 1.0 + 0.06 * u
    M = affine(z, W / 2 * (1 - z), H / 2 * (1 - z))
    txt = card_image(lines, size)
    warped = cv2.warpAffine(txt, M, (W, H), flags=cv2.INTER_LINEAR)
    a = warped[..., 3:4] * ease(t / fade_in) * (1 - ease((t - (d - fade_out)) / fade_out))
    return base * (1 - a) + warped[..., :3] * a


def s_card(lines, size=86, **kw):
    def fn(t, d):
        return card(t, d, lines, size, **kw)
    return fn


def s_cold_open(t, d):
    if t < 1.1:
        return np.zeros((H, W, 3), np.float32) + 0.012
    return card(t - 1.1, d - 1.1, (('NOBODY SAW', 1.0), ('IT COMING', 1.0)), 96, fade_in=0.8, fade_out=0.45)


# ======================================================================= space
STAR_RNG = np.random.default_rng(3)
STARS = np.column_stack([STAR_RNG.uniform(-100, W + 100, 260), STAR_RNG.uniform(-60, H + 60, 260),
                         STAR_RNG.uniform(0.2, 1.0, 260) ** 2])
CONT = [[(-0.5, -0.55), (-0.1, -0.7), (0.15, -0.45), (0.0, -0.15), (-0.3, 0.05), (-0.55, -0.2)],
        [(0.15, 0.0), (0.45, -0.15), (0.65, 0.1), (0.5, 0.45), (0.2, 0.6), (0.05, 0.3)],
        [(-0.6, 0.3), (-0.35, 0.25), (-0.25, 0.55), (-0.5, 0.7)]]


def meteor_rock(cv, x, y, r, rot, col=(52, 40, 36), lit=(224, 120, 40), seed=1):
    rng = np.random.default_rng(seed)
    n = 11
    rad = rng.uniform(0.78, 1.0, n)
    pts = [(x + r * rad[i] * math.cos(rot + 2 * math.pi * i / n), y + r * rad[i] * math.sin(rot + 2 * math.pi * i / n)) for i in range(n)]
    cv.poly(pts, col)
    # hard shadow half
    cv.poly(pts[n // 2 - 1:] + [pts[0]], shade(col, 0.6))
    # burning lit sliver on the leading (lower-right) side
    k = [i for i in range(n) if math.cos(rot + 2 * math.pi * i / n - 0.6) > 0.25]
    if len(k) >= 2:
        arc = [pts[i] for i in k]
        inner = [(x + (px - x) * 0.78, y + (py - y) * 0.78) for px, py in arc[::-1]]
        cv.poly(arc + inner, lit)
    # crater facets
    for j in range(4):
        a = rot * 1.3 + j * 1.7
        cx, cy = x + r * 0.45 * math.cos(a), y + r * 0.45 * math.sin(a)
        cv.circle(cx, cy, r * 0.13, shade(col, 0.75), n=6, rot=a)
    return pts


def s_space(t, d):
    u = t / d
    cam = push_cam(u, 1.0, 1.13, cx=700, cy=360, drift=(-14, 4), seed=2, t=t)
    cv = Canvas(P['black'], cam)
    cv.setpar(0.25)
    for x, y, b in STARS:
        c = int(90 + 150 * b)
        s = 0.7 + 1.6 * b
        cv.poly([(x - s, y), (x, y - s), (x + s, y), (x, y + s)], (c, c, min(255, c + 15)))
    cv.setpar(0.8)
    ex, ey, er = 960, 480, 100
    cv.circle(ex, ey, er, (40, 86, 122), n=40)
    for poly in CONT:
        cv.poly([(ex + px * er * 0.95, ey + py * er * 0.95) for px, py in poly], (58, 96, 70))
    cv.poly([(ex + er * 0.25, ey - er * 0.99)] + [(ex + er * math.cos(a), ey + er * math.sin(a)) for a in np.linspace(-1.3, 1.6, 14)] + [(ex - er * 0.05, ey + er)],
            (10, 14, 22, 235))
    cv.setpar(1.0)
    mx, my = lerp(250, 560, u), lerp(170, 300, u)
    rot = t * 0.18
    # ember trail (particles born along the meteor path)
    rng = np.random.default_rng(5)
    n = 160
    tb = t - rng.uniform(0, 1.6, n)
    age = t - tb
    bx, by = lerp(250, 560, tb / d), lerp(170, 300, tb / d)
    sp = rng.uniform(30, 90, n)
    ang = math.atan2(-(300 - 170), -(560 - 250)) + rng.normal(0, 0.18, n)
    px = bx + np.cos(ang) * sp * age + rng.normal(0, 3, n)
    py = by + np.sin(ang) * sp * age + rng.normal(0, 3, n)
    glow_pts = []
    for i in range(n):
        f = 1 - age[i] / 1.6
        c = mix((120, 30, 20), (240, 170, 60), f ** 1.5)
        s = 1.5 + 4 * f
        cv.poly([(px[i] - s, py[i]), (px[i], py[i] - s * 0.6), (px[i] + s, py[i]), (px[i], py[i] + s * 0.6)], c + (int(255 * min(1, f * 1.5)),))
    # flame tail polygons
    tail_a = math.atan2(170 - 300, 250 - 560)
    for k, (L, wd, c) in enumerate([(170, 30, (140, 40, 26, 170)), (110, 22, (210, 90, 34, 200)), (60, 14, (240, 180, 80, 230))]):
        fl = 1 + 0.06 * math.sin(t * 9 + k)
        p1 = (mx + math.cos(tail_a) * L * fl, my + math.sin(tail_a) * L * fl)
        nx, ny = -math.sin(tail_a), math.cos(tail_a)
        cv.poly([(mx + nx * wd, my + ny * wd), p1, (mx - nx * wd, my - ny * wd)], c)
    meteor_rock(cv, mx, my, 30, rot)
    img = cv.array()
    M = cam.M(1.0)
    sx, sy = apply_M(M, mx, my)
    img = add_glow(img, [(sx, sy, 1.0)], (230, 110, 40), 150, 0.55)
    img = add_glow(img, [(sx, sy, 1.0)], (200, 40, 25), 320, 0.25)
    gx, gy = apply_M(cam.M(0.8), ex, ey)
    img = add_glow(img, [(gx - 20, gy - 10, 1.0)], (60, 120, 190), 260, 0.22)
    return img


# ======================================================================= CRT warning
def s_crt(t, d):
    u = t / d
    cam = push_cam(u, 1.0, 1.14, cx=760, cy=330, drift=(-6, 2), seed=3, t=t)
    cv = Canvas((16, 18, 26), cam)
    # wall + floor planes
    cv.rect(-200, -200, 1500, 520, (22, 26, 36))
    cv.rect(-200, 520, 1500, 900, (14, 15, 20))
    cv.rect(-200, 505, 1500, 522, (30, 33, 42))
    # wallpaper seams + picture frame
    for x in (180, 420, 1100):
        cv.rect(x, -200, x + 4, 505, (18, 21, 30))
    cv.rect(220, 140, 360, 250, (34, 30, 30))
    cv.rect(232, 152, 348, 238, (48, 42, 40))
    # cabinet
    cv.poly([(560, 470), (960, 470), (980, 610), (540, 610)], (40, 30, 26))
    cv.poly([(540, 610), (980, 610), (980, 626), (540, 626)], (26, 20, 18))
    cv.poly([(560, 470), (960, 470), (960, 480), (560, 480)], (58, 46, 40))
    # TV body
    cv.poly([(590, 205), (930, 195), (945, 470), (575, 470)], (48, 46, 44))
    cv.poly([(575, 470), (945, 470), (930, 450), (590, 452)], (30, 29, 28))
    cv.poly([(870, 200), (930, 195), (945, 470), (880, 470)], (34, 33, 32))
    # antenna
    cv.line([(760, 198), (700, 120)], (60, 58, 56), 3)
    cv.line([(760, 198), (830, 110)], (60, 58, 56), 3)
    # screen
    sx0, sy0, sx1, sy1 = 612, 228, 860, 440
    flick = 0.92 + 0.08 * math.sin(t * 37) * math.sin(t * 13)
    scr = mix((24, 8, 8), (70, 20, 16), 0.6 * flick)
    cv.poly([(sx0 + 8, sy0), (sx1 - 8, sy0), (sx1, sy0 + 8), (sx1, sy1 - 8), (sx1 - 8, sy1), (sx0 + 8, sy1), (sx0, sy1 - 8), (sx0, sy0 + 8)], scr)
    cv.rect(sx0 + 4, sy0 + 10, sx1 - 4, sy0 + 34, mix(P['red'], (255, 255, 255), 0.05 * flick))
    cv.text((sx0 + sx1) / 2, sy0 + 22, 'BREAKING  NEWS', 17, P['parch'])
    # meteor icon on screen
    ix, iy = sx0 + 62, sy0 + 92
    cv.poly([(ix - 45, iy - 32), (ix + 8, iy - 6), (ix - 4, iy + 8)], (200, 110, 40))
    cv.circle(ix + 4, iy + 4, 13, (230, 170, 80), n=9)
    cv.text(sx0 + 172, sy0 + 82, 'IMPACT IN', 24, P['bone'])
    cv.text(sx0 + 172, sy0 + 122, '6 HOURS', 40, (240, 200, 120))
    secs = 6 * 3600 - 1 - int(t)
    cv.text((sx0 + sx1) / 2, sy0 + 178, '%02d:%02d:%02d' % (secs // 3600 - 0, (secs // 60) % 60, secs % 60), 30, P['bone'])
    # family silhouettes on a sofa, from behind (foreground layer)
    cv.setpar(1.25)
    cv.poly([(80, 600), (520, 590), (540, 760), (60, 760)], (12, 10, 12))
    cv.poly([(80, 600), (520, 590), (515, 615), (85, 625)], (20, 17, 19))
    for (hx, hy, s) in [(230, 520, 46), (370, 530, 40), (300, 575, 26)]:
        cv.poly([(hx - s * 1.3, hy + s * 2.4), (hx - s * 1.1, hy + s * 0.9), (hx + s * 1.1, hy + s * 0.9), (hx + s * 1.3, hy + s * 2.4)], (8, 7, 9))
        cv.circle(hx, hy, s * 0.72, (8, 7, 9), n=9)
        cv.poly([(hx + s * 0.3, hy - s * 0.65), (hx + s * 0.72, hy - s * 0.1), (hx + s * 0.6, hy + s * 0.3), (hx + s * 0.45, hy - s * 0.3)], (60, 26, 22))  # red rim
    cv.setpar(1.0)
    # light cone from the screen (one motivated source)
    cv.poly([(sx0, sy0 + 20), (sx1, sy0 + 20), (sx1 + 330, 760), (sx0 - 420, 760)], (180, 70, 50, int(28 * flick)))
    img = cv.array()
    M = cam.M(1.0)
    a0 = apply_M(M, sx0, sy0)
    a1 = apply_M(M, sx1, sy1)
    # scanlines on screen region
    y0, y1 = int(max(0, a0[1])), int(min(H, a1[1]))
    x0, x1 = int(max(0, a0[0])), int(min(W, a1[0]))
    if y1 > y0 and x1 > x0:
        sl = (np.arange(y0, y1) % 3 == 0).astype(np.float32)[:, None, None]
        img[y0:y1, x0:x1] *= 1 - 0.25 * sl
        roll = int((t * 90) % (y1 - y0))
        img[y0 + roll:min(y1, y0 + roll + 10), x0:x1] *= 1.18
    img = add_glow(img, [((a0[0] + a1[0]) / 2, (a0[1] + a1[1]) / 2, 1.0)], (200, 70, 50), 230, 0.35 * flick)
    return img


# ======================================================================= montage: street
def red_sky(cv, horizon=470, top=(26, 10, 12), mid=(70, 22, 18), low=(140, 48, 26)):
    n = 6
    for i in range(n):
        y0 = -300 + (horizon + 300) * i / n
        y1 = -300 + (horizon + 300) * (i + 1) / n
        cv.rect(-300, y0, 1600, y1 + 1, mix(top, mid, i / (n - 1)) if i < n - 2 else mix(mid, low, (i - n + 3) / 2))


VPX, VPY = 640, 430


def zx(X, z):
    return VPX + X / z


def zy(Y, z):
    return VPY + Y / z


def city_side(cv, side, seed=1, col=(24, 14, 16), col2=(14, 9, 11), win=(170, 96, 44)):
    """one side of a 1-point-perspective street: facades receding to the vanishing point."""
    rng = np.random.default_rng(seed)
    X = side * 720
    z = 0.8
    while z < 9:
        dz = rng.uniform(0.5, 1.4) * z * 0.45
        za, zb = z, z + dz
        hb = rng.uniform(450, 1100)
        c = col if rng.random() < 0.5 else shade(col, 1.25)
        cv.poly([(zx(X, za), zy(-hb, za)), (zx(X, zb), zy(-hb, zb)), (zx(X, zb), zy(330, zb)), (zx(X, za), zy(330, za))], c)
        # roof edge sliver lit by the red sky
        cv.poly([(zx(X, za), zy(-hb, za)), (zx(X, zb), zy(-hb, zb)), (zx(X, zb), zy(-hb + 14, zb)), (zx(X, za), zy(-hb + 14, za))], (90, 34, 24))
        # side wall of the next building (step) for depth
        cv.poly([(zx(X, zb), zy(-hb, zb)), (zx(X * 1.12, zb), zy(-hb, zb)), (zx(X * 1.12, zb), zy(330, zb)), (zx(X, zb), zy(330, zb))], col2)
        # windows in perspective
        nw = 3
        for r in range(int(hb / 120)):
            yv = -hb + 70 + r * 120
            if yv > 250:
                break
            for k in range(nw):
                if rng.random() < 0.3:
                    z1 = za + dz * (0.15 + k * 0.28)
                    z2 = z1 + dz * 0.14
                    cv.poly([(zx(X, z1), zy(yv, z1)), (zx(X, z2), zy(yv, z2)), (zx(X, z2), zy(yv + 55, z2)), (zx(X, z1), zy(yv + 55, z1))], win + (int(rng.uniform(80, 210)),))
        z = zb


def s_street(t, d, variant=0):
    u = t / d
    cam = push_cam(u, 1.02, 1.12, cx=640, cy=400, drift=(8, -3), seed=4 + variant, t=t)
    cv = Canvas((20, 8, 10), cam)
    cv.setpar(0.3)
    red_sky(cv, 440)
    # meteor in the sky
    mr = 26 if variant == 0 else 60
    mxy = (760, 120) if variant == 0 else (700, 130)
    cv.poly([(mxy[0], mxy[1]), (mxy[0] - 260, mxy[1] - 150), (mxy[0] - 14, mxy[1] + 20)], (240, 150, 70, 110))
    meteor_rock(cv, *mxy, mr, t * 0.2, col=(60, 36, 30), lit=(250, 160, 70))
    # smoke plumes on the horizon
    for i, (x, w2, hgt) in enumerate([(470, 50, 160), (820, 70, 210), (610, 30, 90)]):
        s = 1 + 0.03 * math.sin(t * 0.8 + i)
        cv.poly([(x - w2 / 2, 440), (x - w2 * s, 440 - hgt * 0.5), (x - w2 * 0.6, 440 - hgt), (x + w2 * 0.9, 440 - hgt * 1.08), (x + w2 * s, 440 - hgt * 0.4), (x + w2 / 2, 440)], (40, 14, 14, 210))
    cv.setpar(1.0)
    # road (reflects the red sky) + pavement + centre marks
    cv.poly([(zx(-720, 0.7), zy(330, 0.7)), (VPX - 4, VPY + 2), (VPX + 4, VPY + 2), (zx(720, 0.7), zy(330, 0.7))], (66, 28, 24))
    cv.poly([(zx(-720, 0.7), zy(330, 0.7)), (VPX - 4, VPY + 2), (zx(-560, 0.7), zy(330, 0.7))], (40, 20, 20))
    cv.poly([(zx(720, 0.7), zy(330, 0.7)), (VPX + 4, VPY + 2), (zx(560, 0.7), zy(330, 0.7))], (40, 20, 20))
    for k in range(12):
        z1 = 0.8 * 1.35 ** k
        z2 = z1 * 1.15
        cv.poly([(zx(-8, z1), zy(330, z1)), (zx(8, z1), zy(330, z1)), (zx(8, z2), zy(330, z2)), (zx(-8, z2), zy(330, z2))], (120, 60, 40))
    city_side(cv, -1, seed=2 + variant)
    city_side(cv, 1, seed=5 + variant)
    # abandoned car
    z = 2.2
    cx_ = zx(300, z)
    gy = zy(330, z)
    sc_ = 1 / z
    cv.poly([(cx_ - 200 * sc_, gy), (cx_ - 190 * sc_, gy - 60 * sc_), (cx_ - 100 * sc_, gy - 70 * sc_), (cx_ - 60 * sc_, gy - 125 * sc_), (cx_ + 90 * sc_, gy - 125 * sc_), (cx_ + 140 * sc_, gy - 70 * sc_), (cx_ + 210 * sc_, gy - 60 * sc_), (cx_ + 215 * sc_, gy)], (16, 10, 12))
    cv.poly([(cx_ - 50 * sc_, gy - 115 * sc_), (cx_ + 80 * sc_, gy - 115 * sc_), (cx_ + 120 * sc_, gy - 75 * sc_), (cx_ - 90 * sc_, gy - 75 * sc_)], (130, 52, 32))
    # runners (depth sorted, side-on, fleeing across and down the street)
    rng = np.random.default_rng(10 + variant)
    nrun = 8 if variant == 0 else 13
    runners = []
    for i in range(nrun):
        z = rng.uniform(1.0, 5.5) if variant == 0 else rng.uniform(0.9, 4.0)
        f = 1 if rng.random() < 0.5 else -1
        X0 = rng.uniform(-650, 650)
        runners.append((z, f, X0, rng.uniform(0, 6), rng.uniform(1.6, 2.1)))
    runners.sort(key=lambda r: -r[0])
    for z, f, X0, ph0, spdk in runners:
        h = 300 / z
        X = X0 + f * 300 * spdk * t
        x, yb = zx(X, z), zy(330, z)
        ph = ph0 + t * spdk * 300 / 300 * 4.0 * 1.6
        c = (14, 9, 11)
        cv.poly([(x - h * 0.12, yb), (x + h * 0.12, yb), (x + h * 0.25 - (x - 640) * 0.15, yb + h * 0.35), (x - h * 0.25 - (x - 640) * 0.15, yb + h * 0.35)], (10, 5, 6, 160))
        figure(cv, x, yb, h, f, ph=ph, lean=0.25, col=c, col2=(9, 6, 8))
    # foreground debris (paper) particles
    pts = Particles(40, 7 + variant, ((-50, 1330), (300, 720)), (0, 3, 3.0), ((-160, -60), (-30, 30)), turb=12, size=(3, 7))
    pos, age, alive = pts.state(t)
    for (x, y), s, r in zip(pos, pts.size, pts.rot + pts.spin * t):
        cv.poly([(x + s * math.cos(r), y + s * math.sin(r)), (x + s * math.cos(r + 2.2), y + s * 0.6 * math.sin(r + 2.2)), (x + s * math.cos(r + 3.9), y + s * math.sin(r + 3.9))], (70, 34, 28, 200))
    img = cv.array()
    M = cam.M(0.3)
    img = add_glow(img, [(*apply_M(M, *mxy), 1.0)], (240, 120, 50), 140 if variant == 0 else 240, 0.55)
    img = add_glow(img, [(*apply_M(cam.M(), VPX, VPY), 1.0)], (220, 80, 36), 380, 0.3)
    return img


# ======================================================================= montage: rooftop couple
def jacket(cv, pts, col, shadow_pts=None, col2=None):
    cv.poly(pts, col)
    if shadow_pts:
        cv.poly(shadow_pts, col2 or shade(col, 0.65))


def hand(cv, x, y, s, ang, col, col2):
    ca, sa = math.cos(ang), math.sin(ang)
    R = lambda px, py: (x + (px * ca - py * sa) * s, y + (px * sa + py * ca) * s)
    cv.poly([R(-0.35, -0.3), R(0.35, -0.32), R(0.38, 0.3), R(-0.3, 0.35)], col)
    for k, L in enumerate((0.75, 0.85, 0.8, 0.62)):
        fx = -0.27 + k * 0.18
        cv.poly([R(fx - 0.07, 0.28), R(fx + 0.07, 0.28), R(fx + 0.04, 0.28 + L), R(fx - 0.04, 0.28 + L)], col if k % 2 == 0 else col2)
    cv.poly([R(-0.35, -0.3), R(-0.6, 0.1), R(-0.62, 0.45), R(-0.48, 0.42), R(-0.3, 0.1)], col2)


def s_rooftop(t, d):
    u = t / d
    cam = push_cam(u, 1.0, 1.1, cx=700, cy=330, drift=(-8, -4), seed=6, t=t)
    cv = Canvas((24, 10, 12), cam)
    cv.setpar(0.25)
    red_sky(cv, 600, top=(30, 10, 12), mid=(80, 24, 18), low=(150, 52, 28))
    meteor_rock(cv, 230, 120, 34, t * 0.2, col=(60, 36, 30), lit=(250, 160, 70))
    cv.setpar(0.45)
    rng = np.random.default_rng(4)
    x = -100
    while x < 1400:
        w2 = rng.uniform(50, 120)
        top = rng.uniform(470, 580)
        cv.rect(x, top, x + w2, 800, (22, 10, 12))
        x += w2
    cv.setpar(1.0)
    # rooftop parapet
    cv.rect(-200, 640, 1500, 900, (16, 10, 12))
    cv.rect(-200, 630, 1500, 645, (60, 26, 22))
    # action: he turns his head from her (down) up to the sky, eased, then holds
    e = ease_io((t - 0.6) / 1.3)
    # woman (left, head on his chest, eyes closed: love)
    jacket(cv, [(170, 760), (230, 560), (330, 500), (460, 520), (540, 610), (560, 760)], (70, 52, 60),
           [(170, 760), (230, 560), (300, 520), (290, 760)], (44, 32, 40))
    face(cv, 450, 392, 190, turn=0.55, eyes_closed=True, female=True, tilt=0.32, light=-1, hair=(40, 24, 20), brow=0.6)
    # man (right, 3/4 to the left)
    jacket(cv, [(540, 760), (580, 520), (700, 455), (860, 470), (960, 560), (1000, 760)], (44, 48, 56),
           [(820, 470), (860, 470), (960, 560), (1000, 760), (840, 760)], (28, 30, 36))
    cv.poly([(660, 470), (730, 440), (760, 480), (690, 500)], (34, 36, 42))
    face(cv, 735, 300 - 18 * e, 225, turn=-0.45, brow=0.25 + 0.75 * e, eye_open=1.0 + 0.35 * e, mouth=0.25 * e,
         tilt=lerp(0.28, -0.12, e), light=-1, look=(lerp(-0.3, -0.6, e), lerp(0.6, -0.9, e)), hair=(28, 22, 20))
    # his hand on her back
    hand(cv, 330, 600, 60, lerp(1.9, 1.75, e), P['skin'], P['skinmid'])
    img = cv.array()
    M = cam.M(0.25)
    img = add_glow(img, [(*apply_M(M, 230, 120), 1.0)], (240, 120, 50), 220, 0.5)
    # red rim light from the sky (a lit sliver) is drawn by the left-light shading; extra warm bounce
    img = add_glow(img, [(100, 60, 1.0)], (190, 60, 30), 500, 0.18)
    return img


# ======================================================================= montage: looter
def s_looter(t, d):
    u = t / d
    cam = push_cam(u, 1.0, 1.08, cx=640, cy=380, drift=(-10, 0), seed=7, t=t)
    cv = Canvas((18, 14, 16), cam)
    cv.rect(-200, -200, 1500, 560, (34, 26, 26))
    for x in range(-200, 1500, 90):
        cv.rect(x, -200, x + 3, 560, (28, 21, 22))
    cv.rect(-200, 560, 1500, 900, (20, 16, 18))
    cv.rect(-200, 552, 1500, 566, (46, 36, 34))
    # shop sign (text on the object)
    cv.rect(380, 120, 980, 190, (24, 34, 40))
    cv.rect(380, 186, 980, 194, (14, 18, 22))
    cv.text(680, 156, 'ELECTRONICS', 44, (150, 170, 170))
    # window
    wx0, wy0, wx1, wy1 = 420, 230, 940, 540
    smash = 0.55
    cv.rect(wx0 - 14, wy0 - 14, wx1 + 14, wy1 + 14, (16, 14, 16))
    cv.rect(wx0, wy0, wx1, wy1, (28, 38, 46))
    # goods inside
    for i, x in enumerate(range(450, 930, 120)):
        cv.rect(x, 420, x + 90, 520, (40, 44, 48))
        cv.rect(x + 8, 428, x + 82, 486, (60, 80, 90) if i % 2 else (50, 62, 70))
    if t < smash:
        cv.poly([(wx0, wy0), (wx0 + 140, wy0), (wx0 + 40, wy1)], (120, 150, 160, 40))
        cv.poly([(wx0 + 260, wy0), (wx0 + 330, wy0), (wx0 + 200, wy1), (wx0 + 150, wy1)], (120, 150, 160, 30))
    else:
        # remaining glass teeth hanging from the frame, pointing inward
        rng = np.random.default_rng(2)
        for k in range(16):
            side = k % 4
            q = rng.uniform(0.05, 0.85)
            L = rng.uniform(25, 110)
            bw = rng.uniform(25, 60)
            if side == 0:
                x = wx0 + q * (wx1 - wx0); tri = [(x, wy0), (x + bw, wy0), (x + bw * 0.4 + rng.uniform(-20, 20), wy0 + L)]
            elif side == 1:
                x = wx0 + q * (wx1 - wx0); tri = [(x, wy1), (x + bw, wy1), (x + bw * 0.6, wy1 - L * 0.7)]
            elif side == 2:
                y = wy0 + q * (wy1 - wy0); tri = [(wx0, y), (wx0, y + bw), (wx0 + L, y + bw * 0.5)]
            else:
                y = wy0 + q * (wy1 - wy0); tri = [(wx1, y), (wx1, y + bw), (wx1 - L, y + bw * 0.5)]
            cv.poly(tri, (130, 160, 170, 90))
    # street lamp cone (single source)
    cv.poly([(250, -50), (300, -50), (900, 760), (-260, 760)], (190, 170, 120, 22))
    # looter
    if t < smash + 0.35:
        e = ease((t - 0.05) / (smash - 0.05))
        sw = lerp(-2.6, 0.9, e)  # swing
        hc = figure(cv, 640, 640, 330, 1, None, lean=lerp(-0.12, 0.25, e), col=(52, 44, 48), col2=(32, 27, 30),
                    arms=(sw + 3.14, sw + 3.0 + 0.3, 0.3, 0.6), hood=True, legs=(0.25, -0.3, 0.1, 0.25))
        # bat in the front hand
        ang = sw + 3.14
        hx, hy = 640 + 0.0, 640 - 330 / 7.5 * 6.1
        bx, by = hx + math.sin(ang) * 120, hy + math.cos(ang) * 120
        ex2, ey2 = hx + math.sin(ang) * 260, hy + math.cos(ang) * 260
        limb(cv, (bx, by), (ex2, ey2), 5, 9, (70, 56, 46))
    else:
        tr = t - smash - 0.35
        x = 640 - 520 * tr
        figure(cv, x, 640, 330, -1, ph=tr * 13, lean=0.3, col=(52, 44, 48), col2=(32, 27, 30), hood=True, carry=True)
    # flying shards
    if t >= smash:
        ts = t - smash
        rng = np.random.default_rng(8)
        n = 70
        ang = rng.uniform(0, 2 * math.pi, n)
        spd = rng.uniform(150, 650, n)
        px = 680 + np.cos(ang) * spd * ts + rng.uniform(-150, 150, n) * 0.4
        py = 390 + np.sin(ang) * spd * ts * 0.6 + 900 * ts ** 2 - 120 * ts
        rot = rng.uniform(0, 6, n) + ts * rng.uniform(-8, 8, n)
        sz = rng.uniform(4, 14, n)
        for i in range(n):
            if py[i] < 640:
                s = sz[i]
                cv.poly([(px[i] + s * math.cos(rot[i]), py[i] + s * math.sin(rot[i])), (px[i] + s * 0.5 * math.cos(rot[i] + 2.3), py[i] + s * 0.5 * math.sin(rot[i] + 2.3)),
                         (px[i] + s * 0.8 * math.cos(rot[i] + 4), py[i] + s * 0.8 * math.sin(rot[i] + 4))], (170, 200, 205, 200))
    img = cv.array()
    if smash <= t < smash + 0.12:
        img = img + 0.25 * (1 - (t - smash) / 0.12)
    img = add_glow(img, [(*apply_M(cam.M(), 275, -20), 1.0)], (220, 190, 130), 200, 0.25)
    return img


# ======================================================================= montage: scavenging tins
def s_tins(t, d):
    u = t / d
    cam = push_cam(u, 1.0, 1.08, cx=640, cy=360, drift=(6, -2), seed=8, t=t)
    cv = Canvas((14, 14, 18), cam)
    for sy in (300, 560):
        cv.rect(-200, sy, 1500, sy + 26, (60, 46, 36))
        cv.rect(-200, sy + 26, 1500, sy + 40, (34, 26, 22))
    rng = np.random.default_rng(3)
    grab_i = 5
    e = ease(t / 0.55)
    back = ease((t - 0.75) / 0.6)
    for row, sy in enumerate((300, 560)):
        for i in range(9):
            x = 60 + i * 135 + (row * 40)
            if row == 0 and i == grab_i and t > 0.6:
                continue
            if rng.random() < 0.25:
                continue
            cw, chh = 100, 170
            col = [(120, 46, 36), (60, 80, 90), (140, 120, 70), (80, 70, 60)][rng.integers(0, 4)]
            cv.rect(x, sy - chh, x + cw, sy, (96, 98, 100))
            cv.rect(x, sy - chh + 30, x + cw, sy - 30, col)
            cv.rect(x + cw * 0.62, sy - chh, x + cw, sy, (60, 62, 66, 150))
            cv.poly([(x, sy - chh), (x + cw, sy - chh), (x + cw - 6, sy - chh - 10), (x + 6, sy - chh - 10)], (140, 140, 138))
    # flashlight cone (one source)
    cv.poly([(-120, -100), (-20, -140), (1100, 500), (700, 820)], (210, 205, 170, 34))
    # the hand: reaches in from the right, grabs a tin, pulls back
    tx_ = 60 + grab_i * 135 + 50
    hx = lerp(1500, tx_ + 40, e) + lerp(0, 900, back)
    hy = 210
    limb(cv, (hx + 40, hy + 10), (hx + 700, hy + 140), 46, 60, (44, 40, 42))
    if t > 0.6:
        x = hx - 90
        cv.rect(x, 300 - 170 + (hy - 210), x + 100, 300 + (hy - 210), (96, 98, 100))
        cv.rect(x, 160, x + 100, 270, (140, 120, 70))
    hand(cv, hx, hy, 70, 1.57 + 0.15, P['skin'], P['skinmid'])
    img = cv.array()
    img = add_glow(img, [(*apply_M(cam.M(), -60, -110), 1.0)], (220, 215, 180), 260, 0.4)
    return img


# ======================================================================= quick cluster
def s_scream(t, d):
    u = t / d
    cam = push_cam(u, 1.0, 1.1, cx=520, cy=330, drift=(0, 0), seed=9, t=t)
    cv = Canvas((40, 10, 10), cam)
    cv.setpar(0.3)
    red_sky(cv, 760, top=(30, 8, 10), mid=(70, 18, 14), low=(130, 40, 22))
    cv.setpar(1.0)
    cv.poly([(250, 760), (300, 560), (430, 520), (640, 530), (760, 600), (800, 760)], (54, 40, 44))
    cv.poly([(250, 760), (300, 560), (380, 535), (390, 760)], (36, 26, 30))
    e = ease(t / 0.4)
    face(cv, 520, 300, 400, turn=0.2, brow=1.0, eye_open=1.45, mouth=lerp(0.4, 1.0, e), teeth=True, female=True,
         light=-1, hair=(34, 22, 18), look=(0.2, -0.1))
    # hands up at the cheeks
    hand(cv, 330, 420, 80, 3.3, P['skin'], P['skinmid'])
    hand(cv, 730, 420, 80, 2.9, P['skin'], P['skinmid'])
    img = cv.array()
    return add_glow(img, [(80, 80, 1.0)], (200, 60, 30), 400, 0.25)


def s_hug(t, d):
    u = t / d
    cam = push_cam(u, 1.0, 1.1, cx=640, cy=340, drift=(-6, 0), seed=10, t=t)
    cv = Canvas((30, 10, 12), cam)
    cv.setpar(0.3)
    red_sky(cv, 700, top=(30, 10, 12), mid=(80, 26, 18), low=(140, 50, 26))
    cv.setpar(1.0)
    # parent (kneeling, eyes closed, holding child's head)
    cv.poly([(500, 760), (560, 520), (700, 470), (860, 500), (920, 760)], (60, 46, 40))
    cv.poly([(800, 495), (860, 500), (920, 760), (820, 760)], (40, 30, 28))
    face(cv, 760, 330, 250, turn=-0.5, eyes_closed=True, brow=0.7, tilt=-0.25, light=-1, hair=(36, 26, 20), female=True)
    # child (left, wide eyes, looking out)
    cv.poly([(330, 760), (360, 560), (450, 520), (560, 540), (600, 760)], (70, 70, 80))
    face(cv, 470, 420, 190, turn=0.3, brow=0.9, eye_open=1.35, mouth=0.15, light=-1, hair=(46, 30, 20),
         look=(-0.5, -0.4), tilt=0.1)
    hand(cv, 560, 360, 64, 2.4, P['skin'], P['skinmid'])
    img = cv.array()
    return add_glow(img, [(80, 60, 1.0)], (220, 90, 40), 420, 0.3)


# ======================================================================= meteor fills sky
def big_meteor(cv, t, cx, cy, r):
    rng = np.random.default_rng(12)
    # flame corona: ragged flat tongues, length driven by opensimplex noise (no regular star)
    for layer, (col, kl, al) in enumerate([((150, 40, 24), 1.0, 170), ((225, 110, 36), 0.72, 210), ((250, 190, 90), 0.45, 230)]):
        for k in range(34):
            a = 2 * math.pi * (k + 0.37 * layer) / 34
            nz = opensimplex.noise2(k * 0.9 + layer * 10, t * 0.9)
            L = r * (1.0 + kl * (0.12 + 0.32 * max(0.0, nz + 0.35)) * (1.25 if math.sin(a + 0.6) > 0.3 else 0.8))
            w = 0.09 + 0.05 * rng.random()
            bend = 0.12 * nz
            cv.poly([(cx + r * 0.95 * math.cos(a - w), cy + r * 0.95 * math.sin(a - w)), (cx + L * 0.8 * math.cos(a + bend * 0.5 - w * 0.4), cy + L * 0.8 * math.sin(a + bend * 0.5 - w * 0.4)),
                     (cx + L * math.cos(a + bend), cy + L * math.sin(a + bend)), (cx + r * 0.95 * math.cos(a + w), cy + r * 0.95 * math.sin(a + w))], col + (al,))
    pts = [(cx + r * rng.uniform(0.94, 1.0) * math.cos(2 * math.pi * i / 22), cy + r * rng.uniform(0.94, 1.0) * math.sin(2 * math.pi * i / 22)) for i in range(22)]
    cv.poly(pts, (70, 44, 36))
    # hard shadow facets
    cv.poly([pts[i] for i in range(9, 20)] + [(cx - r * 0.1, cy + r * 0.2)], (44, 28, 26))
    for j in range(9):
        a = j * 2.1 + t * 0.03
        rr = r * (0.25 + 0.55 * rng.random())
        x, y = cx + rr * math.cos(a), cy + rr * math.sin(a)
        cv.circle(x, y, r * rng.uniform(0.07, 0.16), (52, 32, 28), n=7, rot=a)
        cv.poly([(x - r * 0.1, y - r * 0.02), (x + r * 0.1, y - r * 0.05), (x + r * 0.11, y - r * 0.02)], (250, 170, 70, 200))
    # glowing cracks
    for j in range(7):
        a = rng.uniform(0, 6.28)
        p = [(cx + r * 0.1 * math.cos(a), cy + r * 0.1 * math.sin(a))]
        for s in range(4):
            a += rng.uniform(-0.5, 0.5)
            p.append((p[-1][0] + r * 0.2 * math.cos(a), p[-1][1] + r * 0.2 * math.sin(a)))
        cv.line(p, (255, 170, 70, 220), 2.5)


def s_meteor_sky(t, d):
    u = t / d
    cam = push_cam(u, 1.0, 1.06, cx=640, cy=320, drift=(0, -3), seed=11, t=t)
    cv = Canvas((40, 12, 10), cam)
    cv.setpar(0.3)
    red_sky(cv, 560, top=(40, 12, 12), mid=(120, 40, 22), low=(200, 90, 40))
    cv.setpar(0.5)
    big_meteor(cv, t, 640, 250, lerp(250, 280, u))
    cv.setpar(1.0)
    # ridge + watchers in silhouette
    cv.poly([(-200, 760), (-200, 560), (300, 585), (700, 600), (1100, 580), (1500, 590), (1500, 760)], (10, 7, 8))
    for (x, h, f, ar) in [(330, 200, 1, (0.5, -0.25, 0.9, 0.2)), (420, 176, -1, (0.5, -0.2, 0.9, 0.3)), (760, 210, 1, (0.2, -0.3, 0.1, 0.2)), (900, 120, 1, (2.6, -0.3, 0.2, 0.1))]:
        hc = figure(cv, x, 592, h, f, None, col=(10, 7, 8), col2=(10, 7, 8), arms=ar, head_tilt=-0.1, legs=(0.18, -0.16, 0.05, 0.0))
        # amber rim sliver on the head facing the meteor
        cv.poly([(hc[0] - h * 0.06, hc[1] - h * 0.07), (hc[0] + h * 0.05, hc[1] - h * 0.075), (hc[0] + h * 0.02, hc[1] - h * 0.055)], (230, 140, 60, 200))
    # embers drifting
    pts = Particles(60, 21, ((-50, 1330), (300, 760)), (0, 4, 4.0), ((-20, 20), (-50, -20)), turb=15, size=(1.5, 3.5))
    pos, age, alive = pts.state(t)
    for (x, y), s in zip(pos, pts.size):
        cv.poly([(x - s, y), (x, y - s), (x + s, y), (x, y + s)], (250, 160, 70, 220))
    img = cv.array()
    M = cam.M(0.5)
    img = add_glow(img, [(*apply_M(M, 640, 250), 1.0)], (240, 120, 40), 500, 0.45 + 0.1 * u)
    return img


# ======================================================================= impact
def s_impact(t, d):
    if t >= 2.0:
        return np.zeros((H, W, 3), np.float32)
    if t < 0.16:
        return np.ones((H, W, 3), np.float32) * (0.4 + 0.6 * t / 0.16)
    ti = t - 0.16
    amp = 26 * math.exp(-ti * 2.2)
    cam = Cam(1.03, 640, 380, amp * opensimplex.noise2(ti * 14, 1.0), amp * opensimplex.noise2(3.0, ti * 14), rot=0.01 * amp / 26 * opensimplex.noise2(ti * 9, 5))
    cv = Canvas((230, 180, 120), cam)
    R = 120 + 1300 * (1 - math.exp(-ti * 1.7))
    hz = 500
    cv.setpar(0.5)
    for i in range(6):
        cv.rect(-300, -300 + i * 140, 1600, -300 + (i + 1) * 140 + 1, mix((255, 240, 200), (200, 80, 30), i / 5 * (0.5 + 0.5 * min(1, ti))))
    # shockwave dome + ring
    cv.ellipse(640, hz, R, R * 0.55, (255, 230, 170, 230))
    cv.ellipse(640, hz, R * 0.8, R * 0.42, (255, 250, 230, 255))
    cv.setpar(0.8)
    # skyline silhouettes blown sideways
    rng = np.random.default_rng(14)
    x = -200
    while x < 1500:
        w2 = rng.uniform(50, 110)
        hgt = rng.uniform(60, 200)
        dist = abs(x - 640)
        hit = clamp01((R - dist) / 120)
        lean = (1 if x > 640 else -1) * hit * 0.4
        cv.poly([(x, hz + 10), (x + w2, hz + 10), (x + w2 + lean * hgt, hz - hgt * (1 - 0.3 * hit)), (x + lean * hgt, hz - hgt * (1 - 0.3 * hit))], (40, 20, 16))
        x += w2 + rng.uniform(0, 30)
    cv.rect(-300, hz + 10, 1600, 900, (30, 14, 12))
    # debris
    n = 120
    ang = rng.uniform(math.pi, 2 * math.pi, n)
    spd = rng.uniform(200, 900, n)
    for i in range(n):
        px = 640 + math.cos(ang[i]) * spd[i] * ti * 1.4
        py = hz + math.sin(ang[i]) * spd[i] * ti * 0.8 + 300 * ti ** 2
        s = rng.uniform(5, 22)
        cv.poly([(px - s, py), (px - s * 0.2, py - s * 0.8), (px + s * 0.9, py - s * 0.2), (px + s * 0.4, py + s * 0.5)], (40, 18, 14))
    # dust wall rolling toward camera
    dw = 760 - 300 * ti
    cv.poly([(-300, 900), (-300, dw + 40), (200, dw), (640, dw - 30), (1100, dw), (1600, dw + 40), (1600, 900)], (90, 50, 34, int(200 * clamp01(ti / 0.5))))
    img = cv.array()
    img = bloom(img, 0.7, 30, 0.8)
    if ti < 0.4:
        img = img + (1 - ti / 0.4) * 0.6
    if t > 1.75:
        img = img * (1 - (t - 1.75) / 0.25)
    return img


# ======================================================================= aftermath
def s_crater(t, d):
    u = t / d
    cam = push_cam(u, 1.0, 1.1, cx=640, cy=420, drift=(-10, 2), seed=13, t=t)
    cv = Canvas((30, 36, 44), cam)
    cv.setpar(0.3)
    for i in range(5):
        cv.rect(-300, -300 + i * 160, 1600, -300 + (i + 1) * 160 + 1, mix((22, 26, 34), (58, 62, 66), i / 4))
    cv.setpar(0.6)
    # far rim + dead trees
    cv.poly([(-300, 520), (200, 470), (500, 455), (800, 460), (1100, 475), (1600, 520), (1600, 600), (-300, 600)], (36, 40, 46))
    for x, h in [(140, 120), (1060, 150), (1180, 90)]:
        cv.line([(x, 480), (x + 6, 480 - h), (x + 30, 480 - h - 30)], (20, 22, 26), 5)
        cv.line([(x + 4, 480 - h * 0.6), (x - 30, 480 - h * 0.9)], (20, 22, 26), 3)
    cv.setpar(1.0)
    # crater bowl
    cv.ellipse(640, 560, 520, 120, (26, 26, 30))
    cv.ellipse(640, 575, 380, 80, (40, 26, 20))
    cv.ellipse(640, 585, 160, 34, (220, 130, 40))
    cv.ellipse(640, 588, 90, 18, (255, 210, 120))
    # glowing fissures
    rng = np.random.default_rng(31)
    for k in range(12):
        a = rng.uniform(math.pi * 0.05, math.pi * 0.95) * (1 if k % 2 else -1)
        p = [(640, 585)]
        for s in range(4):
            a += rng.uniform(-0.3, 0.3)
            p.append((p[-1][0] + 70 * math.cos(a) * 1.8, p[-1][1] + 70 * math.sin(a) * 0.35))
        cv.line(p, (230, 140, 50, 200), 2.5)
    # amber light cone rising from the crater
    cv.poly([(540, 585), (740, 585), (1000, -100), (280, -100)], (230, 150, 60, 22))
    # foreground rim rocks (parallax)
    cv.setpar(1.3)
    cv.poly([(-300, 900), (-300, 640), (120, 610), (380, 680), (520, 760), (520, 900)], (16, 17, 20))
    cv.poly([(880, 900), (960, 700), (1180, 640), (1600, 620), (1600, 900)], (14, 15, 18))
    cv.poly([(120, 610), (380, 680), (300, 690), (110, 640)], (40, 40, 44))
    cv.setpar(1.0)
    # glowing spores rising + ash falling
    sp = Particles(50, 41, ((350, 930), (420, 600)), (0, 5, 5.0), ((-8, 8), (-60, -25)), turb=18, size=(2, 4.5))
    pos, age, alive = sp.state(t)
    glows = []
    M = cam.M()
    for (x, y), s in zip(pos, sp.size):
        cv.circle(x, y, s, (255, 200, 90), n=6)
        glows.append((*apply_M(M, x, y), 0.6))
    ash = Particles(140, 42, ((-100, 1380), (-200, 720)), (0, 6, 6.0), ((-25, 5), (35, 70)), turb=20, size=(1.5, 4))
    pos, age, alive = ash.state(t)
    for (x, y), s, r in zip(pos, ash.size, ash.rot + ash.spin * t * 0.3):
        y = (y + 200) % 940 - 200
        cv.poly([(x + s * math.cos(r), y + s * math.sin(r)), (x + s * math.cos(r + 2.4), y + s * math.sin(r + 2.4)), (x + s * math.cos(r + 4.0), y + s * math.sin(r + 4.0))], (150, 150, 150, 170))
    img = cv.array()
    img = add_glow(img, glows, (240, 170, 60), 30, 0.6)
    img = add_glow(img, [(*apply_M(M, 640, 585), 1.0)], (230, 130, 40), 260, 0.5)
    return img


PANELS = [('glassback', (936, 380, 1116, 520)), ('weeping-mother', (410, 614, 548, 762)),
          ('lantern-widow', (580, 392, 795, 545)), ('hollow-stag', (886, 460, 1010, 604))]


@functools.lru_cache(maxsize=8)
def panel_rig(i):
    img = load_panel(*PANELS[i])
    h, w = img.shape[:2]
    if i == 0:  # crystals pushing up out of the scales
        bones = [dict(pivot=(w / 2, h), scale=(1.0, 1.12), weight=lambda p: np.clip(1 - p[:, 1] / h, 0, 1) * 0 + np.clip((h * 0.7 - p[:, 1]) / (h * 0.5), 0, 1))]
    elif i == 1:  # fungus caps swelling
        bones = [dict(pivot=(w / 2, h / 2), scale=(1.07, 1.07), weight=lambda p: np.clip(1 - np.hypot(p[:, 0] - w / 2, p[:, 1] - h / 2) / (w * 0.6), 0, 1))]
    elif i == 2:  # abdomen pulse
        bones = [dict(pivot=(w * 0.6, h * 0.45), scale=(1.05, 1.05), weight=lambda p: np.clip(1 - np.hypot(p[:, 0] - w * 0.6, p[:, 1] - h * 0.45) / (w * 0.45), 0, 1))]
    else:  # growths splitting apart
        bones = [dict(pivot=(w * 0.5, h), rot=-5, weight=lambda p: np.clip((w * 0.5 - p[:, 0]) / (w * 0.3), 0, 1) * np.clip(1 - p[:, 1] / h, 0, 1)),
                 dict(pivot=(w * 0.5, h), rot=5, weight=lambda p: np.clip((p[:, 0] - w * 0.5) / (w * 0.3), 0, 1) * np.clip(1 - p[:, 1] / h, 0, 1))]
    return img, MeshRig(img.shape, bones, grid=16, ds=4)


def panel_frame(i, lt, dur):
    img, rig = panel_rig(i)
    e = ease(lt / dur) if i != 2 else 0.5 - 0.5 * math.cos(2 * math.pi * lt / dur)
    im = rig.apply(img, e)
    h, w = im.shape[:2]
    sc = max(W / w, H / h) * lerp(1.05, 1.16, lt / dur)
    M = affine(sc, W / 2 - w * sc / 2, H / 2 - h * sc / 2 + (h * sc - H) * 0.0)
    out = cv2.warpAffine(im, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
    bl = cv2.GaussianBlur(out, (0, 0), 2)
    out = np.clip(out * 1.5 - bl * 0.5, 0, 1)
    out = out * 0.82
    if i == 2:
        out = out + emissive_glow(np.clip(out - 0.45, 0, 1) * np.array([1.0, 0.75, 0.3], np.float32), 30, 0.6 * (0.6 + 0.4 * e))
    # macro vignette (shallow focus feel)
    vm = vignette_mask()
    return out * (0.55 + 0.45 * vm)


def s_macros(t, d):
    n = len(PANELS)
    seg = d / n
    i = min(n - 1, int(t / seg))
    lt = t - i * seg
    img = panel_frame(i, lt + 0.15, seg + 0.3)
    xf = 0.22
    if i < n - 1 and lt > seg - xf:
        k = (lt - (seg - xf)) / xf
        img = img * (1 - k) + panel_frame(i + 1, lt - seg + 0.15, seg + 0.3) * k
    return img


# ======================================================================= creature cameos
def eye_glow(img, M, eyes, col=(240, 165, 50), r=26, k=0.8):
    return add_glow(img, [(*apply_M(M, x, y), 1.0) for x, y in eyes], col, r, k)


@functools.lru_cache(maxsize=1)
def glassback_rig():
    a = load_asset('gb_side')
    head = poly_weight([(-50, 120), (430, 170), (470, 520), (-50, 520)], 120)
    rig = MeshRig(a.shape, [dict(pivot=(470, 360), rot=9, weight=head)], grid=26)
    return a, rig


def s_glassback(t, d):
    u = t / d
    cam = push_cam(u, 1.0, 1.1, cx=520, cy=430, drift=(10, -4), seed=20, t=t)
    cv = Canvas((14, 16, 22), cam)
    cv.setpar(0.3)
    for i in range(5):
        cv.rect(-300, -300 + i * 170, 1600, -300 + (i + 1) * 170 + 1, mix((12, 14, 20), (40, 44, 50), i / 4))
    cv.setpar(0.55)
    # broken overpass
    cv.poly([(-300, 230), (700, 260), (760, 300), (-300, 290)], (24, 26, 32))
    cv.poly([(700, 260), (820, 300), (800, 330), (760, 300)], (30, 32, 38))
    for x in (60, 420):
        cv.rect(x, 290, x + 50, 640, (20, 22, 28))
    cv.poly([(1000, 640), (1080, 360), (1160, 340), (1200, 640)], (22, 24, 30))
    cv.setpar(1.0)
    cv.rect(-300, 610, 1600, 900, (22, 22, 26))
    # cold light cone from the upper right (moon through the broken deck)
    cv.poly([(980, -100), (1140, -100), (760, 760), (200, 760)], (120, 140, 160, 22))
    base = cv.array()
    a, rig = glassback_rig()
    e = ease((t - 0.7) / 1.4)
    im = rig.apply(a, e)
    sc = 0.62
    M = affine(sc, 90, 640 - 700 * sc, M_cam=cam.M())
    # grade: low-key, crystal highlights kept (power curve keeps the glassy plates glinting)
    warped = cv2.warpAffine(im, M, (W, H), flags=cv2.INTER_LINEAR)
    al = warped[..., 3:4]
    rgb = warped[..., :3]
    rgb = (rgb * 0.62 + (rgb ** 2) * 0.55) * np.array([0.9, 0.95, 1.05], np.float32)
    img = base * (1 - al) + rgb * al
    # foreground rubble (parallax layer)
    fgc = Canvas((0, 0, 0), cam)
    fgc.setpar(1.35)
    fgc.poly([(-300, 900), (-300, 660), (90, 640), (260, 700), (330, 900)], (255, 255, 255))
    fgc.poly([(1050, 900), (1120, 690), (1300, 650), (1600, 660), (1600, 900)], (255, 255, 255))
    m = fgc.array()[..., :1]
    img = img * (1 - m) + m * np.array([12, 13, 16], np.float32) / 255
    # eye glow (eye follows the head bone)
    ex, ey = 128, 275
    dx, dy = rig.disp[int(ey), int(ex)] if False else (0, 0)
    ang = math.radians(9 * e)
    rx, ry = ex - 470, ey - 360
    ex2, ey2 = 470 + rx * math.cos(ang) - ry * math.sin(ang), 360 + rx * math.sin(ang) + ry * math.cos(ang)
    img = eye_glow(img, M, [(ex2, ey2)], r=22, k=0.9)
    # drifting dust
    return img


@functools.lru_cache(maxsize=1)
def mother_rig():
    a = load_asset('wm_34')
    jaw = poly_weight([(60, 250), (232, 236), (250, 300), (215, 420), (120, 430), (55, 330)], 30)
    head = poly_weight([(80, 90), (300, 80), (300, 240), (60, 250)], 40)
    rig = MeshRig(a.shape, [dict(pivot=(225, 238), rot=-17, weight=jaw), dict(pivot=(280, 230), rot=6, weight=head)], grid=30)
    return a, rig


def s_mother(t, d):
    u = t / d
    cam = push_cam(u, 1.0, 1.12, cx=760, cy=300, drift=(-8, -3), seed=21, t=t)
    cv = Canvas((16, 18, 22), cam)
    cv.setpar(0.35)
    for i in range(5):
        cv.rect(-300, -300 + i * 170, 1600, -300 + (i + 1) * 170 + 1, mix((14, 16, 20), (30, 34, 40), i / 4))
    for x, w2, c in [(80, 40, (22, 24, 30)), (300, 30, (24, 26, 32)), (1150, 46, (22, 24, 30)), (1000, 26, (26, 28, 34))]:
        cv.poly([(x, -300), (x + w2, -300), (x + w2 * 1.2, 760), (x - w2 * 0.2, 760)], c)
    cv.setpar(0.7)
    for x, w2 in [(180, 70), (1200, 90)]:
        cv.poly([(x, -300), (x + w2, -300), (x + w2 * 1.15, 760), (x - w2 * 0.15, 760)], (16, 17, 21))
    cv.setpar(1.0)
    cv.rect(-300, 640, 1600, 900, (22, 22, 24))
    # abandoned tent shape (campsite)
    cv.poly([(80, 650), (230, 520), (380, 650)], (40, 38, 36))
    cv.poly([(230, 520), (380, 650), (250, 650)], (28, 27, 26))
    # torch beam from lower left (one source) hitting her
    cv.poly([(-100, 700), (-60, 640), (1100, 80), (1280, 520)], (200, 195, 160, 24))
    base = cv.array()
    a, rig = mother_rig()
    e = ease((t - 0.8) / 1.3)
    im = rig.apply(a, e)
    sc = 0.63
    M = affine(sc, 560, 660 - 1000 * sc, M_cam=cam.M())
    warped = cv2.warpAffine(im, M, (W, H), flags=cv2.INTER_LINEAR)
    al = warped[..., 3:4]
    rgb = warped[..., :3] * np.array([0.95, 0.9, 0.9], np.float32) * 0.9
    img = base * (1 - al) + rgb * al
    # glowing eyes
    ang = math.radians(6 * e)
    ex, ey = 183, 172
    rx, ry = ex - 280, ey - 230
    img = eye_glow(img, M, [(280 + rx * math.cos(ang) - ry * math.sin(ang), 230 + rx * math.sin(ang) + ry * math.cos(ang))], r=18, k=0.9)
    # low mist
    mist = Particles(14, 51, ((-200, 1400), (600, 700)), (0, 8, 8.0), ((10, 30), (-2, 2)), turb=10)
    return img


@functools.lru_cache(maxsize=1)
def widow_rig():
    a = load_asset('lw_front')
    a = np.ascontiguousarray(a[::-1, ::-1])  # hang upside down from the ceiling
    h, w = a.shape[:2]
    acx, acy = w - 1 - 390, h - 1 - 230
    abd = lambda p: np.clip(1 - np.hypot(p[:, 0] - acx, p[:, 1] - acy) / 240, 0, 1) ** 0.7
    rig = MeshRig(a.shape, [dict(pivot=(acx, acy - 60), scale=(1.07, 1.09), weight=abd)], grid=26)
    glowmask = np.clip((a[..., 0] - a[..., 2]) * 2.2 - 0.25, 0, 1) * a[..., 3]
    return a, rig, (acx, acy), glowmask


def s_widow(t, d):
    u = t / d
    cam = push_cam(u, 1.0, 1.12, cx=660, cy=330, drift=(6, 4), seed=22, t=t)
    cv = Canvas((14, 15, 20), cam)
    cv.setpar(0.4)
    # warehouse ceiling seen from below: girders converging
    vp = (640, -380)
    for k in range(-6, 7):
        x = 640 + k * 260
        cv.poly([(vp[0] + k * 20, vp[1]), (vp[0] + k * 20 + 8, vp[1]), (x + 30, 800), (x - 30, 800)], (26, 28, 34))
    for y in (40, 170, 330):
        cv.rect(-300, y, 1600, y + 26 * (1 + y / 300), (30, 32, 38))
        cv.rect(-300, y + 26 * (1 + y / 300), 1600, y + 32 * (1 + y / 300), (18, 19, 24))
    cv.setpar(1.0)
    base = cv.array()
    a, rig, (acx, acy), gm = widow_rig()
    pulse = 0.5 - 0.5 * math.cos(2 * math.pi * clamp01((t - 0.5) / 2.0))
    im = rig.apply(a, pulse)
    gmw = rig.apply(gm[..., None].repeat(3, 2), pulse)[..., 0]
    sc = 0.62
    ox, oy = 640 - a.shape[1] * sc / 2 - 40, -40
    M = affine(sc, ox, oy, M_cam=cam.M())
    warped = cv2.warpAffine(im, M, (W, H), flags=cv2.INTER_LINEAR)
    gw = cv2.warpAffine(gmw, M, (W, H), flags=cv2.INTER_LINEAR)
    al = warped[..., 3:4]
    rgb = warped[..., :3]
    lum = rgb.mean(2, keepdims=True)
    dark = rgb * 0.55 * np.array([0.9, 0.9, 1.0], np.float32)
    rgb = dark * (1 - gw[..., None]) + rgb * (0.8 + 0.25 * pulse) * gw[..., None]
    img = base * (1 - al) + rgb * al
    # web strands from the leg tips up to the girders
    wc = Canvas((0, 0, 0), cam)
    for (lx, ly) in [(80, 40), (180, 20), (700, 30), (790, 60), (40, 300), (800, 260)]:
        p = (ox + lx * sc, oy + ly * sc)
        wc.line([p, (p[0] + (p[0] - 640) * 0.1, -60)], (255, 255, 255), 1.2)
    wm = wc.array()[..., :1]
    img = img + wm * 0.18 * np.array([0.9, 0.85, 0.7], np.float32)
    # abdomen light: the shot's one source
    glow_rgb = np.dstack([gw, gw * 0.72, gw * 0.25]) * (0.8 + 0.6 * pulse)
    img = img + emissive_glow(glow_rgb, 40, 0.45) + emissive_glow(glow_rgb, 120, 0.5)
    eyes = [(832 - 1 - x, 1000 - 1 - y) for x, y in [(335, 462), (350, 478), (365, 490), (420, 490), (435, 478), (450, 462)]]
    img = eye_glow(img, M, eyes, r=10, k=0.5)
    return img


@functools.lru_cache(maxsize=1)
def stag_rig():
    a = load_asset('hs_34')
    head = poly_weight([(-20, -20), (760, -20), (760, 330), (440, 420), (360, 520), (300, 640), (150, 640), (-20, 400)], 70)
    rig = MeshRig(a.shape, [dict(pivot=(360, 560), rot=-7, scale=(0.96, 1.0), weight=head)], grid=28)
    return a, rig


def s_stag(t, d):
    u = t / d
    cam = push_cam(u, 1.0, 1.15, cx=520, cy=310, drift=(-6, -6), seed=23, t=t)
    cv = Canvas((18, 22, 28), cam)
    cv.setpar(0.35)
    for i in range(5):
        cv.rect(-300, -300 + i * 170, 1600, -300 + (i + 1) * 170 + 1, mix((14, 18, 24), (44, 52, 60), i / 4))
    for x in (120, 260, 980, 1150):
        cv.poly([(x, -300), (x + 24, -300), (x + 30, 760), (x - 6, 760)], (22, 26, 32))
    cv.setpar(1.0)
    base = cv.array()
    a, rig = stag_rig()
    e = ease((t - 0.6) / 1.5)
    im = rig.apply(a, e)
    sc = 0.86
    M = affine(sc, 270, -30, M_cam=cam.M())
    warped = cv2.warpAffine(im, M, (W, H), flags=cv2.INTER_LINEAR)
    al = warped[..., 3:4]
    rgb = warped[..., :3] * 0.92
    img = base * (1 - al) + rgb * al
    # ribcage amber glow (pulsing slowly)
    img = add_glow(img, [apply_M(M, 380, 730) + (1.0,)], (230, 140, 40), 170, 0.45 + 0.1 * math.sin(t * 2.5))
    ang = math.radians(-7 * e)
    ex, ey = 266, 430
    rx, ry = (ex - 360) * lerp(1, 0.96, e), ey - 560
    ex2, ey2 = 360 + rx * math.cos(ang) - ry * math.sin(ang), 560 + rx * math.sin(ang) + ry * math.cos(ang)
    img = eye_glow(img, M, [(ex2, ey2)], r=26, k=0.7 + 0.6 * e)
    # fog low in frame
    return img


# ======================================================================= title
@functools.lru_cache(maxsize=2)
def title_layers():
    sc = 2
    img = Image.new('RGBA', (W * sc, H * sc), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    f = font_at(FONT_DIRT, 150 * sc)
    d.text((W * sc / 2, H * sc / 2 - 40 * sc), 'AFTERFALL', font=f, fill=P['bone'] + (255,), anchor='mm')
    t1 = np.asarray(img, np.float32) / 255
    img2 = Image.new('RGBA', (W * sc, H * sc), (0, 0, 0, 0))
    d2 = ImageDraw.Draw(img2)
    f2 = font_at(FONT_TYPE, 30 * sc)
    d2.text((W * sc / 2, H * sc / 2 + 95 * sc), 'SURVIVAL WAS ONLY THE BEGINNING', font=f2, fill=P['bone'] + (255,), anchor='mm')
    t2 = np.asarray(img2, np.float32) / 255
    rs = lambda a: cv2.resize(a, (W, H), interpolation=cv2.INTER_AREA)
    return rs(t1), rs(t2)


def s_title(t, d):
    u = t / d
    base = np.empty((H, W, 3), np.float32)
    base[:] = np.array(P['ink'], np.float32) / 255 * 0.9
    z = lerp(1.0, 1.07, u)
    M = affine(z, W / 2 * (1 - z), H / 2 * (1 - z))
    t1, t2 = title_layers()
    a1 = ease((t - 0.15) / 0.5)
    # red slash wiping across (hard edged polygon, drawn on)
    sl = Canvas((0, 0, 0), Cam(z, W / 2, H / 2))
    k = ease((t - 0.55) / 0.35)
    x0, y0, x1, y1 = 300, 408, 1010, 372
    xe, ye = lerp(x0, x1, k), lerp(y0, y1, k)
    if k > 0:
        sl.poly([(x0, y0 + 4), (x0 + 30, y0 - 6), (xe, ye - 9), (xe + 14, ye + 2), (xe - 10, ye + 12), (x0 + 6, y0 + 20)], (255, 255, 255))
    sm = sl.array()[..., :1]
    w1 = cv2.warpAffine(t1, M, (W, H))
    w2 = cv2.warpAffine(t2, M, (W, H))
    img = base * (1 - sm) + sm * np.array(P['red2'], np.float32) / 255
    img = img * (1 - w1[..., 3:4] * a1) + w1[..., :3] * w1[..., 3:4] * a1
    a2 = ease((t - 1.6) / 0.8)
    img = img * (1 - w2[..., 3:4] * a2) + w2[..., :3] * w2[..., 3:4] * a2
    # falling ash + a few embers
    cv = Canvas((0, 0, 0))
    ash = Particles(90, 61, ((-50, 1330), (-100, 720)), (0, 7, 7.0), ((-20, 5), (30, 60)), turb=14, size=(1.2, 3))
    pos, age, alive = ash.state(t + 3)
    for (x, y), s in zip(pos, ash.size):
        y = (y + 100) % 820 - 100
        cv.poly([(x - s, y), (x, y - s), (x + s, y), (x, y + s)], (255, 255, 255))
    am = cv.array()[..., :1]
    img = img * (1 - am * 0.5) + am * 0.5 * np.array([0.55, 0.55, 0.55], np.float32)
    img = add_glow(img, [(640, 330, 1.0)], (160, 40, 30), 500, 0.12 * a1)
    if t > d - 0.5:
        img = img * (1 - 0.6 * ease((t - (d - 0.5)) / 0.5))
    return img

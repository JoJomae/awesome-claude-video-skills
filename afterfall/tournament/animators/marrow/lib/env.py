"""Flat faceted environment pieces: stars, earth, meteor, city, rubble, trees, particles."""
import math
import numpy as np
from engine import *
from people import ngon

RNG = np.random.default_rng


def stars(cv, seed=1, n=260, depth=0.05, k=1.0):
    r = RNG(seed)
    for _ in range(n):
        x, y = r.uniform(-200, 1480), r.uniform(-150, 870)
        s = r.uniform(0.6, 1.6) if r.random() > 0.05 else r.uniform(2, 3)
        c = mix(BONE2, STEEL, r.random() * 0.6)
        cv.poly(ngon(x, y, s, s, 4, r.uniform(0, 1)), c, r.uniform(0.35, 0.95) * k, depth)
        if s > 2:
            cv.glow(x, y, 4, c, 0.25 * k, depth)


def earth(cv, x, y, R, depth=0.6, t=0.0):
    """faceted planet: ocean facets, land slabs, terminator shadow polygon, thin atmosphere glow"""
    cv.glow(x, y, R * 1.05, hexc('#2f5f8a'), 0.35, depth)
    pts = ngon(x, y, R, R, 18, 0.1)
    cv.poly(pts, hexc('#2c5277'), 1, depth)
    # facet bands
    for i in range(0, 18, 2):
        a0, a1 = 2 * math.pi * i / 18 + 0.1, 2 * math.pi * (i + 1) / 18 + 0.1
        cv.poly([(x, y), (x + R * math.cos(a0), y + R * math.sin(a0)), (x + R * math.cos(a1), y + R * math.sin(a1))], hexc('#335d86'), 1, depth)
    land = [[(-0.5, -0.5), (-0.1, -0.62), (0.15, -0.35), (-0.05, -0.1), (-0.35, -0.05), (-0.6, -0.2)],
            [(0.2, -0.1), (0.55, -0.25), (0.7, 0.1), (0.45, 0.45), (0.25, 0.3), (0.1, 0.1)],
            [(-0.55, 0.2), (-0.25, 0.25), (-0.15, 0.55), (-0.45, 0.6)]]
    for L in land:
        cv.poly([(x + R * a, y + R * b) for a, b in L], hexc('#3f5a3c'), 1, depth)
        cv.poly([(x + R * a * 0.96, y + R * b * 0.96) for a, b in L[:3]], hexc('#4c6646'), 1, depth)
    # night side (lower-left) hard shadow polygon
    sh = [(x + R * math.cos(a), y + R * math.sin(a)) for a in np.linspace(math.radians(40), math.radians(220), 10)]
    sh.append((x - R * 0.2, y - R * 0.1))
    cv.poly(sh, hexc('#0f1a26'), 0.82, depth)
    r = RNG(5)
    for _ in range(26):
        a, d = r.uniform(math.radians(60), math.radians(200)), r.uniform(0.2, 0.9)
        cv.glow(x + R * d * math.cos(a), y + R * d * math.sin(a), 1.4, AMBER, 0.5, depth)
    cv.poly([(x + R * math.cos(a), y + R * math.sin(a)) for a in np.linspace(math.radians(-150), math.radians(30), 10)] +
            [(x + R * 0.93 * math.cos(a), y + R * 0.93 * math.sin(a)) for a in np.linspace(math.radians(30), math.radians(-150), 10)],
            hexc('#7fb0d0'), 0.55, depth)


def rock(seed, n=11, jag=0.22):
    r = RNG(seed)
    return [(math.cos(2 * math.pi * i / n) * (1 + r.uniform(-jag, jag)), math.sin(2 * math.pi * i / n) * (1 + r.uniform(-jag, jag))) for i in range(n)]


def meteor(cv, x, y, R, ang=200, t=0.0, depth=1.0, heat=1.0, tail=1.0, seed=3, gtarget='glow', hotbias=0.0, jag=0.22, core=True):
    """burning rock: dark faceted body, glowing leading facets, flame tail of layered flat polygons.
    ang: direction of travel in degrees (screen space)."""
    a = math.radians(ang)
    dx, dy = math.cos(a), math.sin(a)
    nx, ny = -dy, dx
    # tail (behind the rock), flat layered tongues that flicker gently
    r = RNG(seed)
    cols = [(RED, 0.55), (hexc('#c4521f'), 0.6), (AMBER, 0.55), (hexc('#f3d58a'), 0.6)]
    for li, (c, al) in enumerate(cols):
        Lk = (4.6 - li * 0.95) * R * tail
        wk = (1.05 - li * 0.2) * R
        fl = 1 + 0.06 * math.sin(t * 9 + li * 1.7)
        pts = [(x + nx * wk, y + ny * wk)]
        for j in range(1, 7):
            u = j / 6
            ww = wk * (1 - u) ** 0.8 * (1 + 0.25 * math.sin(t * 6 + j * 2.1 + li))
            pts.append((x - dx * Lk * u * fl + nx * ww, y - dy * Lk * u * fl + ny * ww))
        for j in range(6, 0, -1):
            u = j / 6
            ww = wk * (1 - u) ** 0.8 * (1 + 0.25 * math.sin(t * 5 + j * 1.3 + li * 2))
            pts.append((x - dx * Lk * u * fl * 0.92 - nx * ww, y - dy * Lk * u * fl * 0.92 - ny * ww))
        pts.append((x - nx * wk, y - ny * wk))
        cv.poly(pts, c, al * heat, depth)
    cv.glow(x, y, R * 2.2, hexc('#c4521f'), 0.55 * heat, depth, target=gtarget)
    cv.glow(x, y, R * 5, RED, 0.25 * heat, depth, target=gtarget)
    shape = rock(seed, 11, jag)
    body = [(x + R * px, y + R * py) for px, py in shape]
    cv.poly(body, hexc('#2a1d18'), 1, depth)
    # two rings of facets: outer ring + inner ring, each shaded by how much it faces the direction of travel
    rr = RNG(seed + 1)
    inner = [(x + R * px * 0.55 + rr.uniform(-0.06, 0.06) * R, y + R * py * 0.55 + rr.uniform(-0.06, 0.06) * R) for px, py in shape]
    n = len(body)
    cold, warm, hot = hexc('#1e1411'), hexc('#4a2618'), hexc('#f0b04a')
    def tone(pts, extra=0.0):
        mx = sum(p[0] for p in pts) / len(pts) - x
        my = sum(p[1] for p in pts) / len(pts) - y
        f = (mx * dx + my * dy) / (R + 1e-6) + extra + hotbias
        if f > 0.25:
            return mix(hexc('#a23729'), hot, clamp01((f - 0.25) * 1.6))
        return mix(cold, warm, clamp01((f + 0.8) / 1.05)) * (0.85 + 0.3 * rr.random())
    for i in range(n):
        j = (i + 1) % n
        q1 = [body[i], body[j], inner[j]]
        q2 = [body[i], inner[j], inner[i]]
        cv.poly(q1, tone(q1, 0.05), 1, depth)
        cv.poly(q2, tone(q2), 1, depth)
        cv.poly([inner[i], inner[j], (x, y)], tone([inner[i], inner[j], (x, y)], -0.1), 1, depth)
    # pock-mark craters
    for k in range(5):
        cx, cy = x + rr.uniform(-0.45, 0.45) * R, y + rr.uniform(-0.45, 0.45) * R
        rs = rr.uniform(0.07, 0.14) * R
        cv.poly([(cx + rs * math.cos(a), cy + rs * 0.8 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 7)[:-1]], hexc('#1a110e'), 0.8, depth)
    # molten leading rim
    for i in range(n):
        j = (i + 1) % n
        mx, my = (body[i][0] + body[j][0]) / 2 - x, (body[i][1] + body[j][1]) / 2 - y
        f = (mx * dx + my * dy) / (R + 1e-6)
        if f > 0.35:
            ins = [(body[k][0] * 0.9 + x * 0.1, body[k][1] * 0.9 + y * 0.1) for k in (i, j)]
            cv.poly([body[i], body[j], ins[1], ins[0]], mix(hexc('#e06a2a'), hexc('#ffe0a0'), clamp01((f - 0.35) * 1.5)), 0.95, depth)
    if core:
        cv.glow(x + dx * R * 0.7, y + dy * R * 0.7, R * 0.6, hexc('#ffd27a'), 0.5 * heat, depth, target=gtarget)


def skyline(cv, y_base, seed, col, depth, h0=120, h1=360, x0=-300, x1=1600, win=None, win_k=0.0):
    r = RNG(seed)
    x = x0
    while x < x1:
        w = r.uniform(60, 150)
        h = r.uniform(h0, h1)
        top = y_base - h
        pts = [(x, y_base + 400), (x, top), (x + w, top), (x + w, y_base + 400)]
        if r.random() < 0.3:
            pts = [(x, y_base + 400), (x, top + 20), (x + w * 0.5, top - 15), (x + w, top + 20), (x + w, y_base + 400)]
        cv.poly(pts, col, 1, depth)
        if r.random() < 0.25:
            cv.poly([(x + w * 0.6, top), (x + w * 0.62, top - 40), (x + w * 0.64, top)], col, 1, depth)
        if win is not None and win_k > 0:
            for _ in range(int(r.integers(0, 4))):
                wx, wy = x + r.uniform(8, w - 16), top + r.uniform(15, h * 0.8)
                cv.rect(wx, wy, wx + 7, wy + 10, win, win_k * r.uniform(0.4, 1), depth)
        x += w + r.uniform(-5, 10)


def ash(cv, t, seed, n=90, col=BONE, depth=1.0, fall=40, k=0.7, size=(1.0, 2.6), area=(-100, -100, 1380, 820)):
    r = RNG(seed)
    x0, y0, x1, y1 = area
    for _ in range(n):
        x, y = r.uniform(x0, x1), r.uniform(y0, y1)
        s, sp, ph = r.uniform(*size), r.uniform(0.6, 1.4), r.uniform(0, 6.28)
        yy = y0 + ((y - y0 + t * fall * sp) % (y1 - y0))
        xx = x + 12 * math.sin(t * 0.7 * sp + ph)
        cv.poly(ngon(xx, yy, s, s * 0.7, 4, ph + t * sp), col, k * r.uniform(0.4, 1), depth)


def spores(cv, t, seed, cx, cy, spread, n=30, col=AMBER, depth=1.0, k=0.6, rise=25):
    r = RNG(seed)
    for _ in range(n):
        x, y = cx + r.normal(0, spread), cy + r.normal(0, spread * 0.4)
        ph = r.uniform(0, 6.28)
        sp = r.uniform(0.5, 1.5)
        yy = y - (t * rise * sp) % 200
        xx = x + 10 * math.sin(t * sp + ph)
        a = k * (0.5 + 0.5 * math.sin(t * 2 * sp + ph))
        cv.glow(xx, yy, r.uniform(2, 4.5), col, a, depth)
        cv.poly(ngon(xx, yy, 1.4, 1.4, 5), mix(col, BONE2, 0.5), a, depth)


def tree(cv, x, y, h, w, col, depth, seed, branches=4):
    r = RNG(seed)
    cv.poly([(x - w / 2, y), (x - w * 0.32, y - h), (x + w * 0.32, y - h), (x + w / 2, y)], col, 1, depth)
    for i in range(branches):
        by = y - h * r.uniform(0.35, 0.95)
        s = 1 if r.random() > 0.5 else -1
        L = r.uniform(60, 160)
        ang = r.uniform(20, 50)
        ex, ey = x + s * L * math.cos(math.radians(ang)), by - L * math.sin(math.radians(ang))
        cv.poly([(x - 4, by + 6), (x + 4, by - 6), (ex, ey), (ex + s * 2, ey + 3)], col, 1, depth)


def shards(cv, t, origin, seed, n=40, col=hexc('#9fb8c4'), depth=1.0, speed=520, grav=900, k=0.85):
    """glass shard burst: flat triangles flying with gravity"""
    if t < 0:
        return
    r = RNG(seed)
    ox, oy = origin
    for _ in range(n):
        a = r.uniform(-math.pi * 0.95, math.pi * 0.15)
        sp = r.uniform(0.3, 1) * speed
        vx, vy = math.cos(a) * sp, math.sin(a) * sp - 100
        x, y = ox + r.normal(0, 25) + vx * t, oy + r.normal(0, 35) + vy * t + 0.5 * grav * t * t
        s = r.uniform(4, 14)
        rot = r.uniform(0, 6) + t * r.uniform(-8, 8)
        pts = [(x + s * math.cos(rot), y + s * math.sin(rot)), (x + s * 0.6 * math.cos(rot + 2.3), y + s * 0.6 * math.sin(rot + 2.3)),
               (x + s * 0.8 * math.cos(rot + 4.0), y + s * 0.8 * math.sin(rot + 4.0))]
        cv.poly(pts, col, k * r.uniform(0.5, 1), depth)

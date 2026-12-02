"""Flat faceted polygon people: a face rig with pushed expressions, a bone puppet body, hands."""
import math
import numpy as np
from engine import (aff, apply, about, hexc, shade, mix, SKIN, SKIN2, BLACK, INK, BONE, OFFW, BROWN, MBROWN, SLATE)

MOUTH = hexc('#2a1212')
WHITE = hexc('#e8e2d6')


def ngon(cx, cy, rx, ry, n=8, rot=0.0):
    return [(cx + rx * math.cos(rot + 2 * math.pi * i / n), cy + ry * math.sin(rot + 2 * math.pi * i / n)) for i in range(n)]


def face(cv, M, p, depth=1.0):
    """Draw a head. M: local->world (unit = head height, origin head centre). p: dict of params."""
    sex = p.get('sex', 'm')
    yaw = p.get('yaw', 0.0)
    light = p.get('light', 1)          # +1 light from screen-right, -1 from left
    skin = p.get('skin', SKIN)
    skin_d = p.get('skin_d', SKIN2)
    hair = p.get('hair', hexc('#2a1f1b'))
    hair_d = shade(hair, 0.62)
    eo = p.get('eye_open', 1.0)
    brow = p.get('brow', 0.0)          # raise
    brow_in = p.get('brow_in', 0.0)    # inner ends up (fear/grief)
    mouth = p.get('mouth', 0.0)
    mw = p.get('mouth_w', 1.0)
    look = p.get('look', (0.0, 0.0))
    iris = p.get('iris', hexc('#3b2a22'))
    k = 1 - 0.18 * abs(yaw)
    fx = yaw * 0.11                     # feature shift
    poly = lambda pts, c, a=1.0: cv.poly(pts, c, a, depth, M)

    def X(x):
        # squash the far side when yawed
        if yaw * x < 0:
            return x * (1 - 0.35 * abs(yaw)) + fx * 0.4
        return x * k + fx * 0.4

    # back hair
    if sex == 'f':
        poly([(X(-0.30), -0.50), (X(0.30), -0.50), (X(0.47), 0.15), (X(0.44), 0.72), (X(0.18), 0.62), (X(-0.18), 0.64), (X(-0.46), 0.74), (X(-0.48), 0.12)], hair_d)
    else:
        poly([(X(-0.38), -0.42), (X(0.38), -0.42), (X(0.40), -0.05), (X(-0.40), -0.05)], hair_d)
    # ears
    for s in (-1, 1):
        if yaw * s < -0.5:
            continue
        poly([(X(0.36 * s), -0.06), (X(0.44 * s), -0.10), (X(0.45 * s), 0.07), (X(0.37 * s), 0.12)], skin_d)
    # face base
    if sex == 'f':
        out = [(-0.33, -0.42), (0.33, -0.42), (0.38, -0.15), (0.36, 0.06), (0.26, 0.30), (0.06, 0.46), (-0.06, 0.46), (-0.26, 0.30), (-0.36, 0.06), (-0.38, -0.15)]
    else:
        out = [(-0.34, -0.44), (0.34, -0.44), (0.39, -0.15), (0.38, 0.08), (0.33, 0.32), (0.13, 0.47), (-0.13, 0.47), (-0.33, 0.32), (-0.38, 0.08), (-0.39, -0.15)]
    out = [(X(x), y) for x, y in out]
    poly(out, skin)
    # hard shadow polygon on the side away from the light (straight cut-paper edge)
    s = -light
    sh = [(X(0.10 * s), -0.44), (X(0.40 * s), -0.44), (X(0.40 * s), 0.10), (X(0.34 * s), 0.33), (X(0.10 * s), 0.47), (X(0.02 * s + fx * 0.3), 0.30), (X(0.16 * s), 0.02)]
    poly(sh, skin_d)
    # cheekbone sliver
    poly([(X(0.30 * light), -0.02), (X(0.36 * light), 0.05), (X(0.24 * light), 0.20)], shade(skin, 0.9))
    # eyes
    for sd in (-1, 1):
        ex, ey = X(0.155 * sd) + fx * 0.6, -0.03
        ew, eh = 0.085 * (k if yaw * sd >= 0 else 1 - 0.3 * abs(yaw)), 0.034 * eo
        alm = [(ex - ew, ey), (ex - ew * 0.45, ey - eh), (ex + ew * 0.5, ey - eh * 1.05), (ex + ew, ey - eh * 0.1),
               (ex + ew * 0.45, ey + eh * 0.9), (ex - ew * 0.5, ey + eh * 0.85)]
        poly([(ex - ew * 1.2, ey + 0.005), (ex - ew * 0.6, ey - eh - 0.035), (ex + ew * 0.7, ey - eh - 0.04), (ex + ew * 1.25, ey - 0.005), (ex + ew * 0.5, ey + eh * 0.9 + 0.012), (ex - ew * 0.5, ey + eh * 0.9 + 0.012)], shade(skin_d, 0.92))
        poly(alm, WHITE)
        ir = 0.026 if eo > 1.2 else 0.031
        ix, iy = ex + look[0] * ew * 0.5, ey + look[1] * eh * 0.4
        if eo > 0.25:
            poly(ngon(ix, iy, ir, min(ir, eh * 0.95), 7), iris)
            poly(ngon(ix, iy, ir * 0.45, min(ir * 0.45, eh * 0.6), 6), BLACK)
            poly(ngon(ix + ir * 0.35, iy - ir * 0.35, ir * 0.18, ir * 0.18, 5), WHITE, 0.8)
        # hard dark upper lid wedge
        lid = 0.012 + max(0, 1 - eo) * 0.03
        poly([(ex - ew * 1.05, ey + 0.002), (ex - ew * 0.45, ey - eh - lid), (ex + ew * 0.5, ey - eh * 1.05 - lid), (ex + ew * 1.08, ey - eh * 0.1),
              (ex + ew * 0.5, ey - eh * 1.05 + 0.006), (ex - ew * 0.45, ey - eh + 0.006)], hexc('#2a1c18'))
        # brow: thick dark slab; inner end lifts for fear
        by = ey - eh - 0.07 - brow * 0.06
        inner, outer = ex - 0.07 * sd * -1, ex + 0.11 * sd
        inner = ex - 0.075 * sd
        bi = by - brow_in * 0.06 + (0.015 if brow_in < 0 else 0)
        bo = by + brow_in * 0.015
        th = 0.032
        poly([(inner, bi), (outer, bo - 0.004), (outer, bo + th * 0.6), (inner, bi + th)], hexc('#22160f'))
    # nose wedge: lit side + shadow side
    nx = fx * 1.0
    poly([(nx - 0.005, -0.02), (nx + 0.045 * light, 0.17), (nx, 0.19)], shade(skin, 1.04))
    poly([(nx - 0.005, -0.02), (nx, 0.19), (nx - 0.05 * light, 0.17)], skin_d)
    poly([(nx - 0.045, 0.18), (nx + 0.045, 0.18), (nx + 0.02, 0.2), (nx - 0.02, 0.2)], shade(skin_d, 0.8))
    # mouth
    mx, my = fx * 0.9, 0.29
    w = 0.10 * mw * (1 + 0.25 * mouth)
    if mouth < 0.08:
        poly([(mx - w, my), (mx + w, my - 0.006), (mx + w, my + 0.012), (mx - w, my + 0.016)], hexc('#5a2e26'))
    else:
        h = 0.16 * mouth
        mp = [(mx - w, my - 0.01), (mx - w * 0.4, my - 0.03), (mx + w * 0.4, my - 0.03), (mx + w, my - 0.01),
              (mx + w * 0.7, my + h * 0.8), (mx, my + h), (mx - w * 0.7, my + h * 0.8)]
        poly(mp, MOUTH)
        if mouth > 0.45:
            poly([(mx - w * 0.6, my - 0.024), (mx + w * 0.6, my - 0.024), (mx + w * 0.5, my + 0.008), (mx - w * 0.5, my + 0.008)], WHITE, 0.9)
        poly([(mx - w * 0.5, my + h * 0.75), (mx + w * 0.5, my + h * 0.75), (mx, my + h * 0.95)], hexc('#6a2a26'))
    # front hair slabs
    if sex == 'f':
        poly([(X(-0.40), -0.30), (X(-0.10), -0.50), (X(0.30), -0.46), (X(0.42), -0.22), (X(0.20), -0.30), (X(0.05), -0.20), (X(-0.18), -0.28), (X(-0.36), -0.05)], hair)
        poly([(X(0.38), -0.25), (X(0.46), 0.05), (X(0.44), 0.45), (X(0.36), 0.18)], hair)
        poly([(X(-0.38), -0.20), (X(-0.47), 0.10), (X(-0.45), 0.50), (X(-0.35), 0.15)], hair_d)
    else:
        poly([(X(-0.40), -0.20), (X(-0.36), -0.46), (X(-0.05), -0.56), (X(0.30), -0.52), (X(0.42), -0.30), (X(0.38), -0.18),
              (X(0.22), -0.34), (X(0.0), -0.30), (X(-0.2), -0.36), (X(-0.33), -0.12)], hair)
        poly([(X(0.05), -0.56), (X(0.30), -0.52), (X(0.42), -0.30), (X(0.2), -0.40)], hair_d)


# ---------------------------------------------------------------- bones
def limb(cv, M, x, y, ang, L, w0, w1, col, dcol=None, depth=1.0, light=1, alpha=1.0):
    """tapered quad from (x,y) at angle (deg, 0 = pointing down). returns end point."""
    a = math.radians(ang)
    dx, dy = -math.sin(a), math.cos(a)
    nx, ny = dy, -dx
    ex, ey = x + dx * L, y + dy * L
    q = [(x + nx * w0 / 2, y + ny * w0 / 2), (ex + nx * w1 / 2, ey + ny * w1 / 2), (ex - nx * w1 / 2, ey - ny * w1 / 2), (x - nx * w0 / 2, y - ny * w0 / 2)]
    cv.poly(q, col, alpha, depth, M)
    if dcol is not None:
        s = -light
        sq = [(x + s * nx * w0 / 2, y + s * ny * w0 / 2), (ex + s * nx * w1 / 2, ey + s * ny * w1 / 2), (ex + s * nx * w1 * 0.05, ey + s * ny * w1 * 0.05), (x + s * nx * w0 * 0.1, y + s * ny * w0 * 0.1)]
        cv.poly(sq, dcol, alpha, depth, M)
    # joint cap
    cv.poly(ngon(ex, ey, w1 / 2, w1 / 2, 6), col, alpha, depth, M)
    return ex, ey


def figure(cv, M, pose, h=300, cols=None, depth=1.0, light=1, sil=None, alpha=1.0, head=None, back=False, carry=None):
    """Full-body cut-out puppet; origin at hip centre (0,0). h = total height in local px (8 heads).
    pose: dict of angles (deg). sil: single silhouette colour."""
    u = h / 8.0
    c = cols or {}
    coat = c.get('coat', hexc('#3a3a40')); pants = c.get('pants', hexc('#262a33')); skin = c.get('skin', SKIN)
    hair = c.get('hair', hexc('#241a16')); shoe = c.get('shoe', hexc('#151515'))
    if sil is not None:
        coat = pants = skin = hair = shoe = sil
    dk = (lambda col: None) if sil is not None else (lambda col: shade(col, 0.65))
    g = lambda k, d=0: pose.get(k, d)
    lean = g('lean')
    T = M @ about(0, 0, lean)
    # far limbs first
    def leg(side, front):
        th, sh = g('thigh' + side), g('shin' + side)
        x0 = 0.25 * u * (1 if side == 'R' else -1) * 0.4
        kx, ky = limb(cv, T, x0, 0, th, 1.95 * u, 0.62 * u, 0.48 * u, pants if front else shade(pants, 0.8), dk(pants), depth, light, alpha)
        fx, fy = limb(cv, T, kx, ky, th + sh, 1.9 * u, 0.46 * u, 0.32 * u, pants if front else shade(pants, 0.8), dk(pants), depth, light, alpha)
        fa = math.radians(th + sh + g('foot' + side, 0))
        cv.poly([(fx - 0.15 * u, fy - 0.1 * u), (fx + 0.55 * u * math.cos(fa), fy + 0.55 * u * math.sin(fa) - 0.1 * u),
                 (fx + 0.6 * u * math.cos(fa), fy + 0.6 * u * math.sin(fa) + 0.15 * u), (fx - 0.15 * u, fy + 0.18 * u)], shoe, alpha, depth, T)

    def arm(side, front):
        sx, sy = (0.15 * u * (1 if side == 'R' else -1), -2.75 * u)
        ua, fa = g('arm' + side), g('fore' + side)
        col = coat if front else shade(coat, 0.8)
        ex, ey = limb(cv, T, sx, sy, ua, 1.45 * u, 0.5 * u, 0.4 * u, col, dk(coat), depth, light, alpha)
        hx, hy = limb(cv, T, ex, ey, ua + fa, 1.35 * u, 0.4 * u, 0.3 * u, col, dk(coat), depth, light, alpha)
        a = math.radians(ua + fa)
        dx, dy = -math.sin(a), math.cos(a)
        cv.poly([(hx - 0.16 * u * dy, hy + 0.16 * u * dx), (hx + 0.5 * u * dx - 0.1 * u * dy, hy + 0.5 * u * dy + 0.1 * u * dx),
                 (hx + 0.5 * u * dx + 0.1 * u * dy, hy + 0.5 * u * dy - 0.1 * u * dx), (hx + 0.16 * u * dy, hy - 0.16 * u * dx)], skin if sil is None else sil, alpha, depth, T)
        return hx + 0.3 * u * dx, hy + 0.3 * u * dy

    arm('L', False)
    leg('L', False)
    leg('R', True)
    # torso wedge (long, lean) with one fold shadow
    tor = [(-0.62 * u, -2.95 * u), (0.62 * u, -2.95 * u), (0.48 * u, 0.15 * u), (-0.48 * u, 0.15 * u)]
    cv.poly(tor, coat, alpha, depth, T)
    if sil is None:
        s = -light
        cv.poly([(0.1 * s * u, -2.95 * u), (0.62 * s * u, -2.95 * u), (0.48 * s * u, 0.15 * u), (0.15 * s * u, 0.15 * u)], shade(coat, 0.7), alpha, depth, T)
        cv.poly([(-0.2 * u, -1.3 * u), (0.2 * u, -0.9 * u), (-0.1 * u, -0.6 * u)], shade(coat, 0.78), alpha, depth, T)
    # neck + head
    Hm = T @ about(0, -3.0 * u, g('neck'))
    cv.poly([(-0.16 * u, -2.9 * u), (0.16 * u, -2.9 * u), (0.14 * u, -3.4 * u), (-0.14 * u, -3.4 * u)], shade(skin, 0.85) if sil is None else sil, alpha, depth, Hm)
    hc = Hm @ aff(0.05 * u * (1 if not back else 0), -3.85 * u, 0, u * 1.0)
    if head is not None and sil is None:
        face(cv, hc, head, depth)
    else:
        hd = [(-0.36, -0.5), (0.3, -0.52), (0.42, -0.2), (0.4, 0.15), (0.2, 0.45), (-0.1, 0.48), (-0.34, 0.25), (-0.42, -0.1)]
        cv.poly(hd, skin if not back else hair, alpha, depth, hc)
        cv.poly([(-0.42, -0.1), (-0.36, -0.55), (0.32, -0.56), (0.44, -0.2), (0.1, -0.3), (-0.2, -0.2), (-0.3, 0.2)], hair, alpha, depth, hc)
    if carry is not None:
        carry(T)
    hand = arm('R', True)
    return T, hand


def hand(cv, M, curl=0.0, skin=SKIN, skin_d=SKIN2, depth=1.0, spread=1.0, thumb=0.0):
    """palm slab + 4 tapered finger quads (2 segments each) + thumb; local unit = palm length, fingers point -y."""
    poly = lambda pts, c: cv.poly(pts, c, 1.0, depth, M)
    poly([(-0.42, 0.55), (0.45, 0.55), (0.5, -0.02), (-0.48, 0.0)], skin)
    poly([(0.05, 0.55), (0.45, 0.55), (0.5, -0.02), (0.15, 0.0)], skin_d)
    for i, fx in enumerate((-0.36, -0.12, 0.12, 0.36)):
        L1 = (0.52, 0.6, 0.56, 0.44)[i]
        a0 = (fx * 18) * spread
        x, y = fx, 0.0
        for seg in range(2):
            # curl folds the finger toward the viewer: foreshorten + darken the knuckle facet
            ang = 180 + a0 * (1 - curl * 0.6)
            Ls = L1 * (0.55 if seg == 0 else 0.45) * (1 - curl * (0.45 if seg == 0 else 0.75))
            col = skin if i % 2 == 0 else shade(skin, 0.95)
            if seg == 1 and curl > 0.4:
                col = shade(col, 0.85)
            x, y = limb(cv, M, x, y, ang, Ls, 0.2 - seg * 0.03, 0.17 - seg * 0.04, col, skin_d, depth, 1)
    limb(cv, M, -0.42, 0.35, 120 - thumb * 50, 0.45, 0.24, 0.16, skin, skin_d, depth, 1)

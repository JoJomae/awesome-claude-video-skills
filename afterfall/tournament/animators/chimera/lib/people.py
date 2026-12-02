"""Vector polygon puppets for people: flat angular facets, no outlines,
base tone + one hard shadow polygon. Full-body rig and close-up face rig."""
import math
import numpy as np
from .common import poly, polys, mix, circle

D2R = math.pi / 180


def shade(c, k=0.62):
    return tuple(int(v * k) for v in c)


def _seg(img, a, ang, length, w0, w1, col, shcol, side=1):
    """Tapered limb from point a at angle ang (deg, 0 = straight down). Returns end point."""
    dx, dy = math.sin(ang * D2R), math.cos(ang * D2R)
    b = (a[0] + dx * length, a[1] + dy * length)
    nx, ny = dy, -dx
    p = [(a[0] + nx * w0 / 2, a[1] + ny * w0 / 2), (b[0] + nx * w1 / 2, b[1] + ny * w1 / 2),
         (b[0] - nx * w1 / 2, b[1] - ny * w1 / 2), (a[0] - nx * w0 / 2, a[1] - ny * w0 / 2)]
    poly(img, p, col)
    # hard shadow on one side (a cut-paper facet)
    s = side
    q = [(a[0] + s * nx * w0 / 2, a[1] + s * ny * w0 / 2), (b[0] + s * nx * w1 / 2, b[1] + s * ny * w1 / 2),
         (b[0] + s * nx * w1 * 0.05, b[1] + s * ny * w1 * 0.05), (a[0] + s * nx * w0 * 0.05, a[1] + s * ny * w0 * 0.05)]
    poly(img, q, shcol)
    return b


DEFAULT_POSE = dict(lean=0, head=0, al_u=10, al_l=-10, ar_u=-10, ar_l=10, ll_u=5, ll_l=0, lr_u=-5, lr_l=0)


def figure(img, x, yf, h, pose=None, pal=None, facing=1, sil=None, hair='short', skirt=False):
    """Full-body puppet. (x, yf) = point between the feet. facing +1 right / -1 left.
    sil: if a colour is given, draw everything in that flat silhouette colour."""
    P = dict(DEFAULT_POSE)
    if pose:
        P.update(pose)
    pal = pal or {}
    skin = pal.get('skin', (188, 150, 133))
    top = pal.get('top', (75, 61, 58))
    bot = pal.get('bot', (45, 40, 44))
    hairc = pal.get('hair', (30, 24, 22))
    shoe = pal.get('shoe', (20, 16, 16))
    if sil is not None:
        skin = top = bot = hairc = shoe = sil
    k = 0.62 if sil is None else 1.0
    f = facing
    thigh, shin = 0.25 * h, 0.235 * h
    torso = 0.29 * h
    hip = (x, yf - (thigh + shin) * math.cos(0) - 0.02 * h)
    lean = P['lean'] * f
    neck = (hip[0] + math.sin(lean * D2R) * torso, hip[1] - math.cos(lean * D2R) * torso)
    sh = (neck[0] - f * 0.01 * h, neck[1] + 0.03 * h)
    lw = 0.075 * h
    aw = 0.05 * h

    def leg(u, l, col):
        knee = _seg(img, hip, u * f, thigh, lw, lw * 0.75, col, shade(col, k), side=-f)
        foot = _seg(img, knee, (u + l) * f, shin, lw * 0.75, lw * 0.5, col, shade(col, k), side=-f)
        ang = (u + l) * f
        poly(img, [(foot[0] - 0.02 * h * f, foot[1] - 0.01 * h), (foot[0] + 0.075 * h * f, foot[1] + 0.005 * h),
                   (foot[0] + 0.07 * h * f, foot[1] + 0.025 * h), (foot[0] - 0.025 * h * f, foot[1] + 0.025 * h)], shoe)

    def arm(u, l, col, skc):
        el = _seg(img, sh, u * f, 0.17 * h, aw, aw * 0.8, col, shade(col, k), side=-f)
        hd = _seg(img, el, (u + l) * f, 0.16 * h, aw * 0.8, aw * 0.55, col, shade(col, k), side=-f)
        # hand: palm slab + finger wedge
        ang = (u + l) * f * D2R
        dx, dy = math.sin(ang), math.cos(ang)
        poly(img, [(hd[0] - dy * aw * 0.35, hd[1] + dx * aw * 0.35), (hd[0] + dy * aw * 0.35, hd[1] - dx * aw * 0.35),
                   (hd[0] + dx * 0.07 * h + dy * aw * 0.2, hd[1] + dy * 0.07 * h - dx * aw * 0.2),
                   (hd[0] + dx * 0.08 * h, hd[1] + dy * 0.08 * h)], skc)
        return hd

    farc = shade(bot, 0.8) if sil is None else sil
    leg(P['lr_u'], P['lr_l'], farc)
    arm(P['ar_u'], P['ar_l'], shade(top, 0.8) if sil is None else sil, shade(skin, 0.8) if sil is None else sil)
    leg(P['ll_u'], P['ll_l'], bot)
    # torso wedge
    tw0, tw1 = 0.13 * h, 0.16 * h
    nx, ny = math.cos(lean * D2R), math.sin(lean * D2R)
    T = [(hip[0] - nx * tw0 / 2, hip[1] - ny * tw0 / 2), (hip[0] + nx * tw0 / 2, hip[1] + ny * tw0 / 2),
         (neck[0] + nx * tw1 / 2, neck[1] + ny * tw1 / 2), (neck[0] - nx * tw1 / 2, neck[1] - ny * tw1 / 2)]
    if skirt:
        poly(img, [(hip[0] - 0.09 * h, hip[1] + 0.17 * h), (hip[0] + 0.09 * h, hip[1] + 0.17 * h),
                   (hip[0] + nx * tw0 / 2, hip[1] - 0.02 * h), (hip[0] - nx * tw0 / 2, hip[1] - 0.02 * h)], bot)
    poly(img, T, top)
    poly(img, [T[0] if f > 0 else T[1], ((T[0][0] + T[1][0]) / 2, (T[0][1] + T[1][1]) / 2),
               ((T[2][0] + T[3][0]) / 2, (T[2][1] + T[3][1]) / 2), T[3] if f > 0 else T[2]], shade(top, k))
    # neck + head
    hd = 0.13 * h
    ha = (lean + P['head'] * f) * D2R
    hc = (neck[0] + math.sin(ha) * hd * 0.55, neck[1] - math.cos(ha) * hd * 0.55 - 0.02 * h)
    poly(img, [(neck[0] - 0.02 * h, neck[1] + 0.01 * h), (neck[0] + 0.02 * h, neck[1] + 0.01 * h),
               (hc[0] + 0.02 * h, hc[1]), (hc[0] - 0.02 * h, hc[1])], shade(skin, 0.85) if sil is None else sil)
    _head_small(img, hc, hd, ha, f, skin, hairc, hair, k)
    arm(P['al_u'], P['al_l'], top, skin)
    return dict(hip=hip, neck=neck, head=hc)


def _rot(pts, c, a):
    ca, sa = math.cos(a), math.sin(a)
    return [(c[0] + (p[0] - c[0]) * ca - (p[1] - c[1]) * sa, c[1] + (p[0] - c[0]) * sa + (p[1] - c[1]) * ca) for p in pts]


def _head_small(img, c, s, a, f, skin, hairc, hair, k):
    x, y = c
    skull = [(x - 0.42 * s * f, y - 0.1 * s), (x - 0.3 * s * f, y - 0.48 * s), (x + 0.15 * s * f, y - 0.52 * s),
             (x + 0.42 * s * f, y - 0.2 * s), (x + 0.45 * s * f, y + 0.12 * s), (x + 0.25 * s * f, y + 0.48 * s),
             (x - 0.05 * s * f, y + 0.5 * s), (x - 0.35 * s * f, y + 0.25 * s)]
    poly(img, _rot(skull, c, a), skin)
    poly(img, _rot([(x - 0.42 * s * f, y - 0.1 * s), (x - 0.05 * s * f, y - 0.2 * s), (x - 0.05 * s * f, y + 0.5 * s),
                    (x - 0.35 * s * f, y + 0.25 * s)], c, a), shade(skin, k))
    if hair == 'long':
        hp = [(x - 0.5 * s * f, y + 0.75 * s), (x - 0.48 * s * f, y - 0.35 * s), (x - 0.1 * s * f, y - 0.62 * s),
              (x + 0.35 * s * f, y - 0.45 * s), (x + 0.42 * s * f, y - 0.15 * s), (x + 0.05 * s * f, y - 0.25 * s),
              (x - 0.15 * s * f, y + 0.7 * s)]
    else:
        hp = [(x - 0.46 * s * f, y + 0.05 * s), (x - 0.4 * s * f, y - 0.45 * s), (x - 0.05 * s * f, y - 0.62 * s),
              (x + 0.35 * s * f, y - 0.5 * s), (x + 0.44 * s * f, y - 0.25 * s), (x + 0.1 * s * f, y - 0.3 * s),
              (x - 0.2 * s * f, y - 0.05 * s)]
    poly(img, _rot(hp, c, a), hairc)


def run_pose(phase, lean=14):
    s, c = math.sin(phase), math.cos(phase)
    return dict(lean=lean, head=-6, ll_u=38 * s, ll_l=-(45 * max(0, -c) + 10), lr_u=-38 * s, lr_l=-(45 * max(0, c) + 10),
                al_u=-40 * s, al_l=-70, ar_u=40 * s, ar_l=-70)


# ------------------------------------------------------------------ close-up face rig
EXPR = {
    'neutral': dict(brow=0.0, inner=0.0, eye=0.55, mouth=0.0, mw=0.45, closed=False),
    'fear': dict(brow=0.9, inner=0.9, eye=1.0, mouth=0.45, mw=0.42, closed=False),
    'scream': dict(brow=1.0, inner=1.0, eye=1.0, mouth=1.0, mw=0.5, closed=False),
    'sad': dict(brow=0.4, inner=1.0, eye=0.0, mouth=0.0, mw=0.4, closed=True),
    'love': dict(brow=0.2, inner=0.6, eye=0.0, mouth=0.05, mw=0.38, closed=True),
    'awe': dict(brow=0.7, inner=0.5, eye=0.85, mouth=0.25, mw=0.36, closed=False),
}


def lerp_expr(a, b, t):
    A, B = EXPR[a], EXPR[b]
    r = {k: A[k] * (1 - t) + B[k] * t for k in A if k != 'closed'}
    r['closed'] = B['closed'] if t > 0.5 else A['closed']
    return r


def face(img, cx, cy, s, ex, skin=(188, 150, 133), hair=(32, 25, 24), f=1, female=False, tilt=0.0,
         light=1, iris=(70, 90, 100), top=(60, 52, 50), lit=None, white=(225, 220, 205)):
    """Big 3/4 face (s = head height in px). ex = expression dict from EXPR/lerp_expr.
    f: facing (+1 looks screen-right). light: side the light comes from (+1 right)."""
    if isinstance(ex, str):
        ex = EXPR[ex]
    a = tilt * D2R
    c = (cx, cy)
    R = lambda pts: _rot([(cx + px * s * f, cy + py * s) for px, py in pts], c, a)
    sk_sh = shade(skin, 0.66)
    # neck + shoulders
    poly(img, R([(-0.2, 0.3), (0.16, 0.3), (0.18, 0.85), (-0.24, 0.85)]), shade(skin, 0.75))
    poly(img, R([(-0.95, 1.6), (-0.6, 0.75), (-0.15, 0.72), (0.25, 0.75), (0.75, 0.9), (0.95, 1.6)]), top)
    poly(img, R([(-0.95, 1.6), (-0.6, 0.75), (-0.15, 0.72), (-0.2, 1.6)]) if light > 0 else
         R([(0.95, 1.6), (0.75, 0.9), (0.25, 0.75), (0.2, 1.6)]), shade(top, 0.7))
    # back hair mass
    if female:
        poly(img, R([(-0.55, 0.75), (-0.62, -0.2), (-0.35, -0.62), (0.15, -0.66), (0.45, -0.4), (0.35, 0.1), (-0.05, 0.85)]), shade(hair, 0.8))
    # skull + face plane (two shapes, set at an angle)
    jaw = 0.42 if female else 0.48
    skull = [(-0.42, -0.15), (-0.3, -0.5), (0.1, -0.56), (0.38, -0.36), (0.42, 0.0), (0.36, 0.3),
             (0.18, jaw), (0.0, jaw + 0.06), (-0.22, 0.38), (-0.4, 0.1)]
    poly(img, R(skull), skin)
    # shadow facet on the side away from light
    if light * f > 0:
        poly(img, R([(-0.42, -0.15), (-0.12, -0.2), (-0.1, 0.25), (-0.05, jaw + 0.05), (-0.22, 0.38), (-0.4, 0.1)]), sk_sh)
    else:
        poly(img, R([(0.38, -0.36), (0.42, 0.0), (0.36, 0.3), (0.18, jaw), (0.12, 0.2), (0.25, -0.2)]), sk_sh)
    # ear
    poly(img, R([(-0.3, -0.08), (-0.2, -0.12), (-0.18, 0.1), (-0.28, 0.12)]), shade(skin, 0.8))
    if lit is not None:  # rim light sliver on the lit edge
        poly(img, R([(0.38, -0.36), (0.44, 0.0), (0.38, 0.3), (0.34, 0.0)]), lit)
    # eyes
    ey = -0.06
    eo = ex['eye']
    for i, exx in enumerate((0.03, 0.27)):
        wdt = 0.13 if i == 0 else 0.11
        if ex['closed'] or eo < 0.08:
            poly(img, R([(exx - wdt, ey), (exx, ey + 0.035), (exx + wdt, ey), (exx, ey + 0.012)]), shade(skin, 0.4))
        else:
            hgt = 0.025 + 0.055 * eo
            eye = [(exx - wdt, ey), (exx - wdt * 0.3, ey - hgt), (exx + wdt * 0.5, ey - hgt * 0.9), (exx + wdt, ey),
                   (exx + wdt * 0.3, ey + hgt * 0.8), (exx - wdt * 0.4, ey + hgt * 0.7)]
            poly(img, R(eye), white)
            ir = 0.035 if eo > 0.85 else 0.045
            ix = exx + 0.025
            poly(img, R([(ix - ir, ey - ir), (ix + ir, ey - ir), (ix + ir, ey + ir), (ix - ir, ey + ir)]), iris)
            poly(img, R([(ix - ir * 0.45, ey - ir * 0.45), (ix + ir * 0.45, ey - ir * 0.45), (ix + ir * 0.45, ey + ir * 0.45),
                         (ix - ir * 0.45, ey + ir * 0.45)]), (15, 12, 12))
            # upper lid wedge (hard dark) unless terrified
            if eo < 0.9:
                poly(img, R([(exx - wdt * 1.05, ey - 0.005), (exx - wdt * 0.3, ey - hgt - 0.012), (exx + wdt * 0.5, ey - hgt * 0.9 - 0.01),
                             (exx + wdt * 1.05, ey - 0.002), (exx + wdt * 0.4, ey - hgt * 0.55), (exx - wdt * 0.3, ey - hgt * 0.6)]), shade(skin, 0.35))
        # brows do the acting
        b = ex['brow']
        inn = ex['inner']
        by = ey - 0.11 - 0.06 * b
        inner_x = exx - wdt * 0.9 if i == 1 else exx + wdt * 0.9
        outer_x = exx + wdt * 1.1 if i == 1 else exx - wdt * 1.1
        if i == 0:
            inner_x, outer_x = exx + wdt * 0.9, exx - wdt * 1.1
        iy = by - 0.10 * inn
        oy = by + 0.04 * inn
        th = 0.035 if not female else 0.025
        poly(img, R([(outer_x, oy), (inner_x, iy), (inner_x, iy + th), (outer_x, oy + th * 0.8)]), shade(hair, 0.9))
    # nose wedge with one shadow side
    poly(img, R([(0.17, -0.06), (0.25, 0.14), (0.2, 0.17), (0.12, 0.15)]), skin)
    poly(img, R([(0.17, -0.06), (0.12, 0.15), (0.18, 0.17), (0.16, 0.0)]), sk_sh)
    # mouth
    mo, mw = ex['mouth'], ex['mw']
    my = 0.28
    mx0, mx1 = 0.15 - mw * 0.35, 0.15 + mw * 0.3
    if mo < 0.06:
        poly(img, R([(mx0, my), (mx1, my - 0.005), (mx1, my + 0.015), (mx0, my + 0.018)]), shade(skin, 0.35))
    else:
        oh = 0.03 + 0.17 * mo
        mp = [(mx0, my), ((mx0 + mx1) / 2, my - 0.02), (mx1, my), (mx1 - 0.02, my + oh * 0.8), ((mx0 + mx1) / 2, my + oh), (mx0 + 0.02, my + oh * 0.7)]
        poly(img, R(mp), (30, 12, 14))
        if mo > 0.6:  # teeth only in screams
            poly(img, R([(mx0 + 0.02, my + 0.005), (mx1 - 0.02, my + 0.0), (mx1 - 0.03, my + 0.03), (mx0 + 0.03, my + 0.035)]), (210, 200, 185))
    # front hair slabs (3-5 jagged slabs, two tones)
    if female:
        slabs = [[(-0.45, -0.1), (-0.35, -0.6), (0.05, -0.68), (0.4, -0.45), (0.3, -0.3), (0.05, -0.42), (-0.2, -0.3)],
                 [(-0.48, 0.6), (-0.52, -0.1), (-0.3, -0.35), (-0.25, 0.2), (-0.32, 0.65)],
                 [(0.36, -0.4), (0.46, -0.2), (0.44, 0.25), (0.36, 0.05)]]
    else:
        slabs = [[(-0.44, -0.05), (-0.38, -0.55), (0.0, -0.66), (0.38, -0.5), (0.42, -0.34), (0.15, -0.38), (-0.25, -0.25)],
                 [(-0.2, -0.45), (0.1, -0.62), (0.3, -0.58), (0.2, -0.42)]]
    for j, sl in enumerate(slabs):
        poly(img, R(sl), hair if j % 2 == 0 else shade(hair, 0.7))

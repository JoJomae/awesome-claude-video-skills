"""Flat-polygon cut-out people (no outlines, base + one hard shadow tone)."""
import math
import numpy as np
from common import P, shade, mix


def _rot(v, a):
    c, s = math.cos(a), math.sin(a)
    return (v[0] * c - v[1] * s, v[0] * s + v[1] * c)


def limb(cv, p0, p1, w0, w1, col):
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    L = math.hypot(dx, dy) or 1
    nx, ny = -dy / L, dx / L
    cv.poly([(p0[0] + nx * w0, p0[1] + ny * w0), (p1[0] + nx * w1, p1[1] + ny * w1),
             (p1[0] - nx * w1, p1[1] - ny * w1), (p0[0] - nx * w0, p0[1] - ny * w0)], col)


def figure(cv, x, y, h, f=1, ph=None, lean=0.0, col=(20, 16, 18), col2=None, arms=None, carry=False,
           hood=False, legs=None, head_tilt=0.0, legcol=None):
    """full figure, feet at (x,y), height h, facing f (+1 right). ph = run phase (radians) or None."""
    col2 = col2 or shade(col, 0.7)
    hu = h / 7.5
    T = lambda px, py: (x + f * px * hu, y + py * hu)
    lean_r = lean
    hip = (0.0, -3.8)
    sh = _rot((0, -2.35), lean_r * f if False else lean_r)
    sh = (hip[0] + sh[0], hip[1] + sh[1])
    if ph is not None:
        a1, a2 = 0.75 * math.sin(ph), -0.75 * math.sin(ph)
        k1 = 0.25 + 1.0 * max(0.0, math.sin(ph + 1.6))
        k2 = 0.25 + 1.0 * max(0.0, math.sin(ph + 1.6 + math.pi))
        s1, s2 = -0.8 * math.sin(ph), 0.8 * math.sin(ph)
        bob = -0.12 * abs(math.cos(ph))
    else:
        a1, a2, k1, k2, s1, s2, bob = 0.08, -0.08, 0.05, 0.05, 0.12, -0.12, 0.0
        if legs:
            a1, a2, k1, k2 = legs
    if arms:
        s1, s2, e1, e2 = arms
    else:
        e1 = e2 = -1.2 if ph is not None else -0.15
    hip = (hip[0], hip[1] + bob)
    sh = (sh[0], sh[1] + bob)

    def leg(a, k, c):
        if legcol is not None:
            c = legcol if c == col else shade(legcol, 0.7)
        knee = (hip[0] + 1.9 * math.sin(a), hip[1] + 1.9 * math.cos(a))
        b = a - k
        foot = (knee[0] + 1.9 * math.sin(b), knee[1] + 1.9 * math.cos(b))
        limb(cv, T(*hip), T(*knee), 0.42 * hu, 0.32 * hu, c)
        limb(cv, T(*knee), T(*foot), 0.32 * hu, 0.22 * hu, c)
        toe = (foot[0] + 0.55, foot[1])
        cv.poly([T(foot[0] - 0.15, foot[1] - 0.25), T(toe[0], toe[1] - 0.1), T(toe[0], toe[1] + 0.05), T(foot[0] - 0.15, foot[1] + 0.05)], c)

    def arm(s, e, c):
        elbow = (sh[0] + 1.45 * math.sin(s), sh[1] + 1.45 * math.cos(s))
        b = s - e
        hand = (elbow[0] + 1.35 * math.sin(b), elbow[1] + 1.35 * math.cos(b))
        limb(cv, T(*sh), T(*elbow), 0.3 * hu, 0.24 * hu, c)
        limb(cv, T(*elbow), T(*hand), 0.24 * hu, 0.18 * hu, c)
        return hand

    leg(a2, k2, col2)
    hb = arm(s2, e2, col2)
    # torso wedge
    sv = (sh[0] - hip[0], sh[1] - hip[1])
    L = math.hypot(*sv)
    nx, ny = -sv[1] / L, sv[0] / L
    cv.poly([T(sh[0] + nx * 0.85, sh[1] + ny * 0.85), T(sh[0] - nx * 0.85, sh[1] - ny * 0.85),
             T(hip[0] - nx * 0.55, hip[1] - ny * 0.55), T(hip[0] + nx * 0.55, hip[1] + ny * 0.55)], col)
    cv.poly([T(sh[0] - nx * 0.85, sh[1] - ny * 0.85), T(sh[0] - nx * 0.2, sh[1] - ny * 0.2),
             T(hip[0] - nx * 0.1, hip[1] - ny * 0.1), T(hip[0] - nx * 0.55, hip[1] - ny * 0.55)], col2)
    # neck + head
    ux, uy = sv[0] / L, sv[1] / L
    neck = (sh[0] + ux * 0.35, sh[1] + uy * 0.35)
    hc = (neck[0] + ux * 0.6 + 0.12, neck[1] + uy * 0.6)
    limb(cv, T(*sh), T(*neck), 0.22 * hu, 0.2 * hu, col)
    hp = []
    for i in range(7):
        a = 2 * math.pi * i / 7 + head_tilt
        r = 0.55 if i not in (1, 2) else 0.62
        hp.append(T(hc[0] + r * math.cos(a) * 0.85 + (0.12 if 0 < i < 3 else 0), hc[1] + r * math.sin(a)))
    cv.poly(hp, col)
    if hood:
        cv.poly([T(hc[0] - 0.7, hc[1] + 0.5), T(hc[0] - 0.65, hc[1] - 0.45), T(hc[0] - 0.1, hc[1] - 0.8),
                 T(hc[0] + 0.45, hc[1] - 0.6), T(hc[0] + 0.2, hc[1] + 0.1), T(hc[0] - 0.3, hc[1] + 0.6)], col2)
    leg(a1, k1, col)
    hf = arm(s1, e1, col)
    if carry:
        cx, cy = hf
        cv.poly([T(cx - 0.2, cy - 1.0), T(cx + 1.1, cy - 1.15), T(cx + 1.2, cy + 0.0), T(cx - 0.1, cy + 0.15)], mix(col, (90, 80, 70), 0.6))
        cv.poly([T(cx + 0.5, cy - 1.08), T(cx + 1.1, cy - 1.15), T(cx + 1.2, cy + 0.0), T(cx + 0.6, cy + 0.07)], mix(col, (60, 52, 46), 0.6))
        cv.poly([T(cx - 0.05, cy - 0.85), T(cx + 0.85, cy - 0.95), T(cx + 0.9, cy - 0.2), T(cx + 0.0, cy - 0.1)], (70, 96, 108))
    return T(*hc)


def face(cv, cx, cy, s, turn=0.0, brow=0.0, eye_open=1.0, mouth=0.0, eyes_closed=False, female=False,
         skin=None, hair=(26, 20, 20), tilt=0.0, light=1, look=(0.0, 0.0), teeth=False):
    """close-up head (s = head height in px). turn -1..1 (three-quarter), light: +1 lit from right."""
    skin = skin or P['skin']
    skin_d = P['skinmid']
    skin_dd = shade(P['skinmid'], 0.72)
    ca, sa = math.cos(tilt), math.sin(tilt)
    R = lambda px, py: (cx + (px * ca - py * sa) * s, cy + (px * sa + py * ca) * s)
    o = turn * 0.12  # face plane offset
    # hair back mass
    if female:
        cv.poly([R(-0.55, -0.45), R(-0.3, -0.72), R(0.25, -0.72), R(0.58, -0.4), R(0.62, 0.35), R(0.5, 0.75), R(-0.55, 0.78), R(-0.68, 0.2)], hair)
    # skull + jaw
    chin_w = 0.16 if female else 0.24
    skull = [R(-0.42, -0.42), R(-0.2, -0.6), R(0.22, -0.6), R(0.44, -0.38), R(0.46, 0.05), R(0.34, 0.32),
             R(o + chin_w, 0.5), R(o + 0.02, 0.56), R(o - chin_w, 0.5), R(-0.36, 0.3), R(-0.46, 0.02)]
    cv.poly(skull, skin)
    # hard shadow polygon on the side away from the light
    if light > 0:
        cv.poly([R(-0.42, -0.42), R(-0.28, -0.5), R(-0.24 + o, 0.0), R(o - 0.1, 0.52), R(o - chin_w, 0.5), R(-0.36, 0.3), R(-0.46, 0.02)], skin_d)
    else:
        cv.poly([R(0.44, -0.38), R(0.3, -0.48), R(0.26 + o, 0.0), R(o + 0.1, 0.52), R(o + chin_w, 0.5), R(0.34, 0.32), R(0.46, 0.05)], skin_d)
    # ear
    ex = -0.47 if turn >= 0 else 0.47
    cv.poly([R(ex, -0.08), R(ex - 0.06 * np.sign(ex or 1), -0.02), R(ex - 0.04 * np.sign(ex or 1), 0.12), R(ex, 0.14)], skin_d)
    # eyes
    ey = -0.08 - 0.02 * brow
    for side in (-1, 1):
        exc = o + side * 0.17 + (0.03 * turn * side if side * turn < 0 else 0)
        ew = 0.1 * (1 - 0.35 * max(0, -side * turn))
        eh = 0.045 * eye_open
        if eyes_closed:
            cv.poly([R(exc - ew, ey + 0.01), R(exc, ey + 0.035), R(exc + ew, ey + 0.01), R(exc, ey + 0.05)], skin_dd)
        else:
            cv.poly([R(exc - ew, ey), R(exc - ew * 0.4, ey - eh), R(exc + ew * 0.5, ey - eh), R(exc + ew, ey), R(exc + ew * 0.4, ey + eh * 0.9), R(exc - ew * 0.5, ey + eh * 0.9)], (222, 214, 200))
            ir = 0.028 * (0.8 if eye_open > 1.2 else 1.0)
            cv.circle(*R(exc + look[0] * ew * 0.5, ey + look[1] * eh * 0.5), ir * s, (40, 30, 26), n=8)
            # upper lid wedge
            cv.poly([R(exc - ew * 1.05, ey - 0.005), R(exc - ew * 0.4, ey - eh - 0.018), R(exc + ew * 0.5, ey - eh - 0.018), R(exc + ew * 1.05, ey - 0.005), R(exc + ew * 0.5, ey - eh), R(exc - ew * 0.4, ey - eh)], skin_dd)
        # brows: raised + slanted up in the middle for fear
        by = ey - 0.1 - 0.06 * brow
        inner = by - 0.07 * brow
        outer = by + 0.01 * brow
        bi, bo = exc - side * 0.02, exc + side * 0.13
        cv.poly([R(bi, inner), R(bo, outer), R(bo, outer + 0.035), R(bi, inner + 0.045)], shade(hair, 0.9))
    # nose wedge
    nx = o + 0.02 * turn
    cv.poly([R(nx - 0.02, -0.06), R(nx + 0.05, 0.16), R(nx - 0.07, 0.18)], skin)
    cv.poly([R(nx - 0.02, -0.06), R(nx - 0.07, 0.18), R(nx - 0.1, 0.15)] if light > 0 else [R(nx - 0.02, -0.06), R(nx + 0.05, 0.16), R(nx + 0.09, 0.14)], skin_d)
    # mouth
    my = 0.3
    if mouth < 0.08:
        cv.poly([R(o - 0.1, my), R(o + 0.1, my), R(o + 0.09, my + 0.018), R(o - 0.09, my + 0.018)], (70, 40, 36))
    else:
        mw = 0.1 + 0.05 * mouth
        mh = 0.17 * mouth
        mp = [R(o - mw, my), R(o - mw * 0.5, my - 0.03), R(o + mw * 0.5, my - 0.03), R(o + mw, my), R(o + mw * 0.6, my + mh), R(o - mw * 0.6, my + mh)]
        cv.poly(mp, (38, 16, 16))
        if teeth:
            cv.poly([R(o - mw * 0.75, my - 0.01), R(o + mw * 0.75, my - 0.01), R(o + mw * 0.65, my + 0.03), R(o - mw * 0.65, my + 0.03)], (205, 196, 180))
    # front hair slabs
    if female:
        cv.poly([R(-0.48, -0.42), R(-0.18, -0.66), R(0.3, -0.64), R(0.5, -0.34), R(0.2, -0.46), R(-0.05, -0.3), R(-0.3, -0.36)], hair)
        cv.poly([R(0.5, -0.34), R(0.58, 0.1), R(0.52, 0.5), R(0.42, 0.0)], shade(hair, 1.3))
    else:
        cv.poly([R(-0.46, -0.36), R(-0.3, -0.66), R(0.1, -0.7), R(0.42, -0.56), R(0.46, -0.36), R(0.25, -0.46), R(0.05, -0.4), R(-0.2, -0.44)], hair)
        cv.poly([R(0.1, -0.7), R(0.42, -0.56), R(0.46, -0.36), R(0.3, -0.5)], shade(hair, 1.4))

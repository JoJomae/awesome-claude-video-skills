"""The four AFTERFALL creatures as authored, rigged polygon characters (no sheet pixels).
Proportions, palette and features are measured by eye from the reference sheets.
Each draw_* function returns a Layer plus a dict of useful screen points (eyes, glow centres)."""
import math
import numpy as np
import cv2
from .common import W, H, hexc
from .rig import Layer, facet, seg, ik2, fk, shade, rot_pts, gait_foot, D2R


def place(pts, origin, ang, s=1.0, mirror=False):
    """Local frame (+x forward along the bone, +y down) -> parent frame at origin rotated by ang (deg).
    mirror=True keeps local +y pointing down on screen when the bone points left (ang ~ 180)."""
    if mirror:
        pts = [(x, -y) for x, y in pts]
    c, sn = math.cos(ang * D2R), math.sin(ang * D2R)
    return [(origin[0] + (x * c - y * sn) * s, origin[1] + (x * sn + y * c) * s) for x, y in pts]


def ease(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


# =====================================================================================
# THE GLASSBACK: mutated monitor lizard. Low-slung, crystalline plates, spiked tail.
# =====================================================================================
GB = dict(dorsal=hexc('#5d5853'), flank=hexc('#4a4744'), belly=hexc('#6e5c48'), dark=hexc('#2b2c30'),
          claw=hexc('#c9bfa8'), crystal=hexc('#b9b8ae'), crystal_d=hexc('#74766f'), tongue=hexc('#8c3a3c'))


def glassback(t, ox, oy, s=1.0, walk=38.0, raise_t=(1.2, 2.0), flick=((1.9, 2.2), (2.35, 2.6))):
    """Side view facing left. (ox, oy) = ground point under the shoulders at t=0. Returns (body, crystal, info)."""
    B = Layer()
    Cr = Layer()
    X = lambda pts: [(ox + x * s, oy + y * s) for x, y in pts]
    bx = -walk * min(t, raise_t[0] + 0.3)  # walks, then stops to raise its head
    br = 2.5 * math.sin(t * 2.4)  # breathing
    S = (bx, -138 + br * 0.6)  # shoulder
    P = (bx + 250, -126 + br * 0.3)  # pelvis
    period, duty, stride = 1.7, 0.68, walk * 1.7
    tw = min(t, raise_t[0] + 0.3)

    def foot(phase, x0):
        p, sw = gait_foot(tw, phase, period, duty, x0, stride, 16, 0.0)
        return p

    # ---- tail: 10 segments with sway (secondary motion)
    tail = [P[0] + 55, P[1] + 2]
    tail_pts = [tuple(tail)]
    ang = 8.0
    for i in range(10):
        ang += 2.0 + 3.0 * math.sin(t * 1.3 - i * 0.45) * (0.3 + i * 0.12)
        ln = 44 - i * 2
        tail = [tail[0] + math.cos(ang * D2R) * ln, tail[1] + math.sin(ang * D2R) * ln]
        tail_pts.append(tuple(tail))
    widths = [96 - i * 8.8 for i in range(11)]
    # far legs first (darker)
    def leg(root, ft, front, far):
        col = shade(GB['flank'], 0.72 if far else 1.0)
        l1, l2 = 92, 84
        knee = ik2(root, (ft[0] + (10 if front else -10), ft[1] - 14), l1, l2, bend=-1 if front else 1)
        seg(B_draw, X([root])[0], X([knee])[0], 52 * s, 36 * s, col, 0.6, 1)
        wrist = (ft[0] + (10 if front else -10), ft[1] - 14)
        seg(B_draw, X([knee])[0], X([wrist])[0], 36 * s, 26 * s, col, 0.6, 1)
        # splayed foot with 3 claws pointing forward
        fp = X([wrist, (ft[0] - 30, ft[1] - 4), (ft[0] - 26, ft[1] + 2), (ft[0] + 12, ft[1])])
        B_draw.p(fp, shade(col, 0.9))
        for k in range(3):
            cx0 = ft[0] - 22 + k * 9
            B_draw.p(X([(cx0, ft[1] - 2), (cx0 - 16, ft[1] + 1), (cx0 - 2, ft[1] + 3)]), GB['claw'] if not far else shade(GB['claw'], 0.7))

    B_draw = B
    fFF, fHF = foot(0.5, -8), foot(0.0, 236)
    fFN, fHN = foot(0.0, -26), foot(0.5, 222)
    leg((S[0] + 14, S[1] + 22), fFF, True, True)
    leg((P[0] - 6, P[1] + 20), fHF, False, True)
    # ---- tail body (faceted segments) + tail spikes
    for i in range(10):
        a, b = tail_pts[i], tail_pts[i + 1]
        dx, dy = b[0] - a[0], b[1] - a[1]
        d = math.hypot(dx, dy)
        nx, ny = -dy / d, dx / d
        w0, w1 = widths[i] / 2, widths[i + 1] / 2
        top = [(a[0] - nx * w0, a[1] - ny * w0), (b[0] - nx * w1, b[1] - ny * w1), b, a]
        bot = [a, b, (b[0] + nx * w1, b[1] + ny * w1), (a[0] + nx * w0, a[1] + ny * w0)]
        B.p(X(top), GB['dorsal'] if i % 2 else shade(GB['dorsal'], 0.92))
        B.p(X(bot), GB['flank'] if i % 2 else shade(GB['flank'], 0.9))
        # scale band seam (tone step, not an outline)
        B.p(X([(b[0] - nx * w1, b[1] - ny * w1), (b[0] + nx * w1, b[1] + ny * w1),
               (b[0] + nx * w1 - dx * 0.12, b[1] + ny * w1 - dy * 0.12), (b[0] - nx * w1 - dx * 0.12, b[1] - ny * w1 - dy * 0.12)]),
            shade(GB['flank'], 0.75))
        # crystal spikes along the tail top, bigger near the tip (the weapon)
        if i >= 1:
            hgt = 22 + i * 3.5
            mid = ((a[0] + b[0]) / 2 - nx * w0 * 0.9, (a[1] + b[1]) / 2 - ny * w0 * 0.9)
            tip = (mid[0] - nx * hgt + dx * 0.35, mid[1] - ny * hgt + dy * 0.35)
            base1 = (mid[0] - dx * 0.25, mid[1] - dy * 0.25)
            base2 = (mid[0] + dx * 0.25, mid[1] + dy * 0.25)
            Cr.p(X([base1, tip, mid]), GB['crystal'])
            Cr.p(X([mid, tip, base2]), GB['crystal_d'])
    # tail tip spikes
    a, b = tail_pts[-2], tail_pts[-1]
    dx, dy = b[0] - a[0], b[1] - a[1]
    for k, (L_, off) in enumerate([(46, -0.6), (36, 0.1), (28, 0.7)]):
        ang0 = math.atan2(dy, dx) - 1.2 + off * 0.5
        tip = (b[0] + math.cos(ang0) * L_, b[1] + math.sin(ang0) * L_)
        Cr.p(X([(b[0] - 6, b[1] + 3), tip, (b[0] + 8, b[1] + 2)]), GB['crystal'] if k % 2 == 0 else GB['crystal_d'])
    # ---- torso: thick, low-slung
    top = [(S[0] - 50, S[1] - 24), (S[0] + 10, S[1] - 78), (S[0] + 90, S[1] - 100 - br), (S[0] + 170, S[1] - 96 - br),
           (P[0] + 20, P[1] - 56), (P[0] + 70, P[1] - 26)]
    bot = [(P[0] + 70, P[1] + 34), (P[0] + 10, P[1] + 62), (S[0] + 150, S[1] + 86 + br * 0.5), (S[0] + 60, S[1] + 80),
           (S[0] - 10, S[1] + 60), (S[0] - 56, S[1] + 26)]
    B.p(X(top + bot), GB['flank'])
    # dorsal band (lit) and belly (tan) as separate flat planes
    B.p(X(top + [(P[0] + 60, P[1] + 2), (S[0] + 150, S[1] + 8), (S[0] + 40, S[1] + 4), (S[0] - 52, S[1] + 6)]), GB['dorsal'])
    B.p(X([(S[0] - 10, S[1] + 40), (S[0] + 60, S[1] + 54), (S[0] + 150, S[1] + 60 + br * 0.5), (P[0] + 10, P[1] + 40),
           (P[0] + 10, P[1] + 62), (S[0] + 150, S[1] + 86 + br * 0.5), (S[0] + 60, S[1] + 80), (S[0] - 10, S[1] + 60)]), GB['belly'])
    # scales: staggered faceted quads in two tones across the flank
    rng = np.random.default_rng(5)
    for row in range(6):
        for col in range(11):
            cx = S[0] - 20 + col * 26 + (row % 2) * 13
            cy = S[1] - 50 + row * 17 - (14 if 2 < col < 9 and row == 0 else 0)
            if cx > P[0] + 50:
                continue
            k = 0.86 + 0.18 * rng.random()
            B.p(X([(cx, cy), (cx + 12, cy - 6), (cx + 24, cy), (cx + 12, cy + 8)]), shade(GB['dorsal'] if row < 2 else GB['flank'], k))
    # crystal plates: irregular translucent rows growing from the back (two tones each, fractured)
    rng = np.random.default_rng(11)
    for i in range(10):
        u = i / 9 + rng.uniform(-0.03, 0.03)
        x = S[0] - 10 + u * (P[0] + 40 - S[0])
        ytop = S[1] - 76 - 22 * math.sin(math.pi * u) - br
        hgt = (36 + 58 * math.sin(math.pi * min(1, u * 1.1))) * rng.uniform(0.6, 1.2)
        w = rng.uniform(52, 84)
        lean = rng.uniform(18, 38)
        apex = (x + lean, ytop - hgt)
        b1, b2 = (x - w / 2, ytop + 6), (x + w / 2, ytop + 8)
        mid = (x + rng.uniform(-4, 6), ytop + 2)
        Cr.p(X([b1, apex, mid]), GB['crystal'])
        Cr.p(X([mid, apex, b2]), GB['crystal_d'])
        # fracture facet with a warm amber core (graded, fractured, glassy)
        Cr.p(X([((b1[0] + mid[0]) / 2, ytop), apex, (mid[0] + 4, ytop - 6)]), hexc('#9a8c6e'))
        # a second, smaller shard beside it (irregular rows)
        if rng.random() < 0.6:
            x2 = x + rng.uniform(8, 18)
            a2 = (x2 + lean * 0.8, ytop - hgt * 0.55)
            Cr.p(X([(x2 - 10, ytop + 6), a2, (x2 + 12, ytop + 8)]), shade(GB['crystal'], 0.9))
    # ---- neck + head (head raise is the signature action)
    k = ease((t - raise_t[0]) / (raise_t[1] - raise_t[0]))
    neck_base = (S[0] - 36, S[1] - 2)
    nang = 186 + 24 * k + 1.5 * math.sin(t * 2.4)
    neck_end = (neck_base[0] + math.cos(nang * D2R) * 70, neck_base[1] + math.sin(nang * D2R) * 70)
    B.p(X([(neck_base[0] + 10, neck_base[1] - 56), (neck_end[0] + 4, neck_end[1] - 34), (neck_end[0], neck_end[1] + 28),
           (neck_base[0] + 16, neck_base[1] + 58)]), GB['flank'])
    B.p(X([(neck_base[0] + 10, neck_base[1] - 36), (neck_end[0] + 4, neck_end[1] - 26), (neck_end[0] + 2, neck_end[1] - 4),
           (neck_base[0] + 12, neck_base[1] - 10)]), GB['dorsal'])
    hang = nang + 4 * k
    # head local frame: +x forward (the snout). Heavy wedge skull, separate lower jaw.
    jaw_open = 6 + 8 * k + (10 if any(a_ <= t <= b_ for a_, b_ in flick) else 0)
    lower = rot_pts([(8, 14), (118, 8), (110, 24), (14, 40)], (8, 14), jaw_open)
    B.p(X(place(lower, neck_end, hang, mirror=True)), shade(GB['belly'], 0.8))
    skull = [(-6, -36), (40, -40), (90, -26), (124, -10), (128, 2), (112, 10), (8, 18), (-8, 26)]
    B.p(X(place(skull, neck_end, hang, mirror=True)), GB['flank'])
    B.p(X(place([(-6, -26), (40, -30), (90, -20), (122, -8), (70, -6), (10, -6)], neck_end, hang, mirror=True)), GB['dorsal'])
    B.p(X(place([(10, 10), (112, 6), (126, 2), (118, 12), (12, 18)], neck_end, hang, mirror=True)), GB['dark'])
    # brow ridge facet + teeth
    B.p(X(place([(40, -30), (64, -26), (58, -16), (36, -18)], neck_end, hang, mirror=True)), shade(GB['dorsal'], 1.25))
    for j in range(6):
        tx = 30 + j * 14
        B.p(X(place([(tx, 9), (tx + 6, 9), (tx + 3, 16)], neck_end, hang, mirror=True)), GB['claw'])
    eye = place([(52, -14)], neck_end, hang, mirror=True)[0]
    # forked tongue flicks out
    tl = 0.0
    for a_, b_ in flick:
        if a_ <= t <= b_:
            tl = math.sin(math.pi * (t - a_) / (b_ - a_))
    if tl > 0.02:
        L_ = 70 * tl
        base = (118, 8)
        tip = (118 + L_, 14)
        B.p(X(place([(base[0], base[1] - 2), (tip[0], tip[1] - 1.5), (tip[0], tip[1] + 1.5), (base[0], base[1] + 2)], neck_end, hang + jaw_open * 0.4, mirror=True)), GB['tongue'])
        for sgn in (-1, 1):
            B.p(X(place([(tip[0] - 2, tip[1]), (tip[0] + 16, tip[1] + sgn * 8), (tip[0] + 14, tip[1] + sgn * 5 + 1), (tip[0] - 2, tip[1] + 2)], neck_end, hang + jaw_open * 0.4, mirror=True)), GB['tongue'])
    # near legs on top
    leg((S[0] + 6, S[1] + 26), fFN, True, False)
    leg((P[0] - 14, P[1] + 24), fHN, False, False)
    info = dict(eyes=[X([eye])[0]], head=X([neck_end])[0], body_x=X([S])[0][0])
    return B, Cr, info


# =====================================================================================
# THE WEEPING MOTHER: emaciated, hunched black bear; shelf fungus; long clawed forelimbs;
# multi-segmented jaw that SPLITS (upper snout, near/far mandibles, cheek plates).
# =====================================================================================
WM = dict(hide=hexc('#4a3a33'), hide_l=hexc('#6a5548'), hide_d=hexc('#2c211d'), bone=hexc('#8a7868'),
          fung=hexc('#cbbda4'), fung_d=hexc('#8f826e'), throat=hexc('#1c0c0e'), tooth=hexc('#d8ccb4'), claw=hexc('#b9ad98'))


def _fur(L, X, pts_line, length, t, seed, col, sway=1.0, dirv=(0, 1)):
    """Matted, patchy hide: hanging jagged slabs along a line (secondary motion: sway)."""
    rng = np.random.default_rng(seed)
    for i in range(len(pts_line) - 1):
        a, b = pts_line[i], pts_line[i + 1]
        for j in range(2):
            u = (j + rng.uniform(0.1, 0.9)) / 2
            x = a[0] + (b[0] - a[0]) * u
            y = a[1] + (b[1] - a[1]) * u
            ln = length * rng.uniform(0.6, 1.3)
            sw = sway * 6 * math.sin(t * 1.7 + i * 0.9 + j)
            w = rng.uniform(10, 18)
            tip = (x + dirv[0] * ln + sw, y + dirv[1] * ln)
            L.p(X([(x - w, y), (x + w, y), tip]), col if (i + j) % 3 else shade(col, 0.75))


def mother(t, ox, oy, s=1.0, open_t=0.9):
    """Medium close-up, side/three-quarter facing left. (ox, oy) is the ground under the chest."""
    B = Layer()
    X = lambda pts: [(ox + x * s, oy + y * s) for x, y in pts]
    br = math.sin(t * 2.0)  # slow heavy breathing
    lean = 4 * ease((t - 0.2) / 0.8)  # weight shifts forward onto the forelimbs
    # ---- jaw timing: hold, 2-frame anticipation close, open over 1.0 s with an ease-out, tremble
    if t < open_t:
        k = 0.0
    elif t < open_t + 2 / 30:
        k = -0.15
    else:
        x = min(1.0, (t - open_t - 2 / 30) / 1.0)
        k = 1 - (1 - x) ** 3
        if x >= 1:
            k += 0.03 * math.sin(t * 26)
    head_raise = 10 * ease((t - 0.3) / 1.2)  # head lifts into the "calling" pose
    hump = (60, -540 - 6 * br)
    chest = (-80 + lean, -330 - 4 * br)
    # far forelimb
    def forelimb(sh, foot, col, far):
        elbow = ik2(sh, foot, 190, 190, bend=-1)
        seg(B, X([sh])[0], X([elbow])[0], 70 * s, 48 * s, col, 0.62, 1)
        wrist = (foot[0] + 10, foot[1] - 30)
        seg(B, X([elbow])[0], X([wrist])[0], 48 * s, 36 * s, col, 0.62, 1)
        B.p(X([(wrist[0] - 30, wrist[1] - 6), (wrist[0] + 30, wrist[1] - 10), (wrist[0] + 26, foot[1]), (wrist[0] - 40, foot[1])]), shade(col, 0.85))
        curl = 6 * math.sin(t * 1.3 + (1 if far else 0))
        for c in range(4):
            cx0 = wrist[0] - 40 + c * 16
            B.p(X([(cx0, foot[1] - 8), (cx0 - 46 - curl, foot[1] + 6), (cx0 + 8, foot[1] - 1)]), WM['claw'] if not far else shade(WM['claw'], 0.7))
        _fur(B, X, [sh, elbow], 50, t, 30 + far, shade(WM['hide_d'], 0.9 if far else 1.0), dirv=(0.3, 1))
    forelimb((chest[0] + 70, chest[1] + 10), (-150 + lean, 0), shade(WM['hide'], 0.72), True)
    # ---- body: hump, emaciated ribs, chest; back continues off-frame right
    body = [(chest[0] - 30, chest[1] - 40), (hump[0] - 130, hump[1] + 60), (hump[0] - 60, hump[1] + 4), hump,
            (hump[0] + 120, hump[1] + 30), (hump[0] + 260, hump[1] + 120), (620, -330), (700, -300), (700, -150), (300, -180 - 3 * br), (120, -200 - 3 * br),
            (chest[0] + 40, chest[1] + 110), (chest[0] - 20, chest[1] + 60)]
    B.p(X(body), WM['hide'])
    # big planes: lit shoulder/hump plane, shadowed flank
    B.p(X([(hump[0] - 130, hump[1] + 60), (hump[0] - 60, hump[1] + 4), hump, (hump[0] + 120, hump[1] + 30),
           (hump[0] + 60, hump[1] + 120), (hump[0] - 60, hump[1] + 150)]), WM['hide_l'])
    B.p(X([(120, -200 - 3 * br), (300, -180 - 3 * br), (700, -150), (700, -260), (400, -300), (180, -290)]), WM['hide_d'])
    # matted shaggy hide: jagged shards over the whole body, pointing down and back (secondary sway)
    cnt = np.array(X(body), np.float32)
    rng2 = np.random.default_rng(12)
    tones = [WM['hide'], WM['hide_l'], WM['hide_d'], shade(WM['hide'], 0.85)]
    for i in range(90):
        x = rng2.uniform(chest[0] - 40, 700)
        y = rng2.uniform(hump[1], -150)
        sx, sy = X([(x, y)])[0]
        if cv2.pointPolygonTest(cnt, (float(sx), float(sy)), False) < 0:
            continue
        ln = rng2.uniform(40, 90)
        w = rng2.uniform(12, 24)
        sw = 4 * math.sin(t * 1.5 + i)
        B.p(X([(x - w, y), (x + w * 0.6, y - 8), (x + 10 + sw, y + ln)]), tones[i % 4])
    # emaciated: rib ridges showing through the hide
    for r in range(5):
        x0 = 140 + r * 44
        B.p(X([(x0, -320 - 3 * br), (x0 + 16, -322), (x0 + 6, -200), (x0 - 8, -205)]), shade(WM['hide'], 0.78))
    # matted, patchy hide hanging from the belly and the back line
    _fur(B, X, [(chest[0] + 40, chest[1] + 110), (120, -190), (300, -172), (520, -160)], 60, t, 3, WM['hide_d'])
    _fur(B, X, [(hump[0] - 120, hump[1] + 30), (hump[0], hump[1] + 2), (hump[0] + 140, hump[1] + 40), (520, -378)], 40, t, 4,
         WM['hide_l'], dirv=(0.4, 1))
    # shelf fungus on the hump/back and the chest (secondary: they tremble with the breath)
    rng = np.random.default_rng(8)
    spots = [(hump[0] - 80 + i * 34 + rng.uniform(-8, 8), hump[1] + 8 + abs(i - 3) * 9 + rng.uniform(-6, 6)) for i in range(8)]
    spots += [(chest[0] + 10 + rng.uniform(-14, 14), chest[1] + 20 + i * 26) for i in range(4)]
    for i, (fx, fy) in enumerate(spots):
        r = rng.uniform(16, 30)
        fy = fy - 2 * br
        shelf = [(fx - r, fy), (fx - r * 0.7, fy - r * 0.45), (fx, fy - r * 0.6), (fx + r * 0.7, fy - r * 0.45), (fx + r, fy),
                 (fx + r * 0.5, fy + r * 0.18), (fx - r * 0.5, fy + r * 0.18)]
        B.p(X(shelf), WM['fung'])
        B.p(X([(fx - r, fy), (fx + r, fy), (fx + r * 0.5, fy + r * 0.18), (fx - r * 0.5, fy + r * 0.18)]), WM['fung_d'])
        B.p(X([(fx - r * 0.2, fy - r * 0.55), (fx + r * 0.1, fy - r * 0.58), (fx + r * 0.05, fy - r * 0.2)]), shade(WM['fung'], 1.12))
    # ---- head (local frame: +x forward = screen-left after the 180 deg flip)
    neck = (chest[0] - 20, chest[1] - 30)
    hang = 180 + 12 - head_raise - 1.2 * br
    B.p(X([(chest[0] + 30, chest[1] - 70), (neck[0] - 60, neck[1] - 40), (neck[0] - 70, neck[1] + 50), (chest[0] + 20, chest[1] + 60)]), WM['hide'])
    _fur(B, X, [(chest[0] + 30, chest[1] - 70), (neck[0] - 60, neck[1] - 40)], 36, t, 9, WM['hide_l'], dirv=(0.2, 1))
    hb = (neck[0] - 50, neck[1] + 10)  # skull hinge
    P_ = lambda pts: X(place(pts, hb, hang, 1.45, mirror=True))
    hinge = (34, 18)
    # throat (visible as the segments split)
    B.p(P_([(30, 8), (120, 10), (150, 40), (120, 80), (40, 60)]), WM['throat'])
    # far mandible + far cheek plate (behind)
    fm = rot_pts([(28, 30), (150, 30), (146, 44), (34, 52)], hinge, 30 * k)
    fm = [(x + 6 * k, y + 8 * k) for x, y in fm]
    B.p(P_(fm), shade(WM['bone'], 0.7))
    for j in range(4):
        tx = 60 + j * 24
        B.p(P_(rot_pts([(tx, 30), (tx + 8, 30), (tx + 4, 6)], hinge, 30 * k)), shade(WM['tooth'], 0.75))
    # near mandible (splits down + forward)
    nm = rot_pts([(28, 26), (156, 22), (150, 40), (30, 50)], hinge, 46 * k)
    B.p(P_(nm), WM['bone'])
    B.p(P_(rot_pts([(28, 40), (150, 34), (150, 40), (30, 50)], hinge, 46 * k)), shade(WM['bone'], 0.65))
    for j in range(5):
        tx = 50 + j * 22
        B.p(P_(rot_pts([(tx, 24), (tx + 9, 23), (tx + 4, -6 - (8 if j == 4 else 0))], hinge, 46 * k)), WM['tooth'])
    # upper jaw / snout (rises slightly)
    up = rot_pts([(0, -40), (80, -46), (150, -26), (168, -6), (160, 12), (30, 16), (-6, 10)], hinge, -12 * k)
    B.p(P_(up), WM['bone'])
    B.p(P_(rot_pts([(0, -40), (80, -46), (150, -26), (168, -6), (90, -12), (10, -10)], hinge, -12 * k)), shade(WM['bone'], 1.25))
    B.p(P_(rot_pts([(150, -8), (172, -8), (170, 6), (152, 6)], hinge, -12 * k)), WM['hide_d'])  # nose
    for j in range(5):
        tx = 46 + j * 24
        ln = 34 if j in (1, 4) else 20
        B.p(P_(rot_pts([(tx, 12), (tx + 9, 12), (tx + 4, 12 + ln)], hinge, -12 * k)), WM['tooth'])
    # cheek plates (left/right segments of the split jaw) swing out
    for sgn, col in ((1, shade(WM['hide'], 1.1)), (-1, shade(WM['hide'], 0.85))):
        ck = rot_pts([(10, -6), (60, -4), (66, 30), (14, 40)], (14, 0), sgn * 14 * k + 10 * k)
        B.p(P_(ck), col)
    # skull cap, brow, ear
    B.p(P_([(-40, -60), (30, -66), (60, -44), (20, -30), (-40, -20)]), WM['hide'])
    B.p(P_([(-10, -64), (10, -96), (26, -62)]), WM['hide_d'])
    B.p(P_([(20, -40), (64, -46), (56, -32), (24, -28)]), shade(WM['hide'], 0.6))
    eye = P_([(44, -34)])[0]
    info = dict(eyes=[eye], mouth=P_([(110, 20)])[0], jaw=k)
    # near forelimb on top
    forelimb((chest[0] + 40, chest[1] + 30), (-60 + lean * 2, 0), WM['hide'], False)
    return B, info


# =====================================================================================
# THE LANTERN WIDOW: huntsman spider, branch-like jointed legs, dark angular cephalothorax
# with small amber eyes, huge translucent glowing abdomen. Descends on silk.
# =====================================================================================
LW = dict(leg=hexc('#4a3b31'), leg_l=hexc('#6b5646'), leg_d=hexc('#2a211c'), ceph=hexc('#3a322e'),
          memb=hexc('#d8a23a'), memb_d=hexc('#9a6a22'), org=hexc('#ffd768'), vein=hexc('#5a3a1c'), eye=hexc('#ffb02a'))


def widow(t, cx, cy, s=1.0, drop=0.0):
    """Front view, hanging head-down from silk. (cx, cy) = centre of the cephalothorax.
    Returns body layer, glow layer (float), info."""
    B = Layer()
    G = np.zeros((H, W, 3), np.float32)
    X = lambda pts: [(cx + x * s, cy + y * s) for x, y in pts]
    pulse = 0.5 + 0.5 * math.sin(t * 2.6 - 1.0)
    sway = 3 * math.sin(t * 0.9)
    # abdomen above the cephalothorax (it hangs abdomen-up from the thread)
    ab = (sway * 0.5, -230)
    rx, ry = 170, 200
    ring = [(ab[0] + rx * math.cos(a), ab[1] + ry * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 15)[:-1]]
    # silk thread to the ceiling
    B.p(X([(ab[0] - 1.5, -2000), (ab[0] + 1.5, -2000), (ab[0] + 1.5, ab[1] - ry + 10), (ab[0] - 1.5, ab[1] - ry + 10)]), hexc('#cfc8b8'))
    # legs: 4 per side; femur up-out, patella/tibia, metatarsus down. Flex animated with phase offsets.
    legs_far, legs_near = [], []
    for side in (-1, 1):
        for i in range(4):
            base_ang = [-62, -28, 8, 42][i]
            flex = 8 * math.sin(t * 1.6 + i * 0.8 + (0 if side > 0 else 1.3)) + 10 * pulse * (i % 2)
            root = (side * 34, -10 + i * 14)
            a1 = base_ang - 30 + flex * 0.4
            a2 = 95 - i * 4 + flex
            a3 = 28 + flex * 0.6
            lens = [150 + (20 if i in (1, 2) else 0), 170 + (20 if i in (1, 2) else 0), 190 - i * 10]
            # build in the right-side frame then mirror
            pts = fk((34, -10 + i * 14), [a1, a2, a3], lens)
            if side < 0:
                pts = [(-x, y) for x, y in pts]
            (legs_far if i in (0, 3) else legs_near).append((pts, side, i))
    def draw_leg(pts, side, i, far):
        col = shade(LW['leg'], 0.7 if far else 1.0)
        ws = [34, 26, 18, 7]
        for j in range(3):
            a, b = X([pts[j]])[0], X([pts[j + 1]])[0]
            seg(B, a, b, ws[j] * s, ws[j + 1] * s, col, 0.55, side)
            # branch-like knobs / spurs
            mx, my = (pts[j][0] + pts[j + 1][0]) / 2, (pts[j][1] + pts[j + 1][1]) / 2
            B.p(X([(mx - 4, my), (mx + side * 14, my - 10), (mx + 4, my + 2)]), shade(col, 0.8))
        # joint knuckle facets
        for j in (1, 2):
            jx, jy = pts[j]
            B.p(X([(jx - 10, jy), (jx, jy - 12), (jx + 10, jy), (jx, jy + 10)]), shade(col, 1.25 if not far else 0.9))
    for pts, side, i in legs_far:
        draw_leg(pts, side, i, True)
    # abdomen: translucent membrane panels + glowing organisms inside
    B.p(X(ring), shade(LW['memb_d'], 0.75 + 0.25 * pulse))
    rng = np.random.default_rng(4)
    inner = [(ab[0] - 14 + rx * 0.86 * math.cos(a), ab[1] - 10 + ry * 0.86 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 13)[:-1]]
    B.p(X(inner), shade(LW['memb'], 0.85 + 0.3 * pulse))
    # translucent membrane cells (irregular facets, lighter toward the top-left)
    for j in range(16):
        cxj = ab[0] + rng.uniform(-0.65, 0.65) * rx
        cyj = ab[1] + rng.uniform(-0.65, 0.65) * ry
        if ((cxj - ab[0]) / rx) ** 2 + ((cyj - ab[1]) / ry) ** 2 > 0.5:
            continue
        rr = rng.uniform(26, 50)
        cell = [(cxj + rr * math.cos(a + j) * rng.uniform(0.8, 1.1), cyj + rr * math.sin(a + j) * rng.uniform(0.8, 1.1)) for a in np.linspace(0, 2 * math.pi, 6)[:-1]]
        B.p(X(cell), shade(LW['memb'], 0.95 + 0.3 * pulse + 0.15 * (j % 2)))
    orgs = [(ab[0] + rng.uniform(-0.6, 0.6) * rx, ab[1] + rng.uniform(-0.6, 0.6) * ry, rng.uniform(16, 34)) for _ in range(9)]
    for ox_, oy_, r in orgs:
        rr = r * (0.9 + 0.15 * pulse)
        B.p(X([(ox_ + rr * math.cos(a), oy_ + rr * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 9)[:-1]]), shade(LW['org'], 0.9 + 0.2 * pulse))
        c = X([(ox_, oy_)])[0]
        cv2.circle(G, (int(c[0]), int(c[1])), int(rr * s * 1.3), (1.0, 0.75, 0.25), -1, cv2.LINE_AA)
    # veins / branch-like ribs across the membrane (dark flat strips)
    for j in (1, 3):
        a0 = -math.pi / 2 + (j - 2) * 0.5
        p0 = (ab[0], ab[1] - ry * 0.95)
        p1 = (ab[0] + rx * 0.95 * math.sin((j - 2) * 0.55), ab[1] + ry * 0.4)
        seg(B, X([p0])[0], X([p1])[0], 9 * s, 4 * s, LW['vein'], 0.8, 1)
    cv2.ellipse(G, (int(X([ab])[0][0]), int(X([ab])[0][1])), (int(rx * s), int(ry * s)), 0, 0, 360, (1.0, 0.66, 0.18), -1, cv2.LINE_AA)
    G *= (0.45 + 0.55 * pulse)
    # pedicel + cephalothorax (dark, angular) facing the camera, head down
    B.p(X([(-26, -40), (26, -40), (18, 0), (-18, 0)]), LW['leg_d'])
    ceph = [(0, -40), (52, -20), (60, 24), (34, 70), (0, 86), (-34, 70), (-60, 24), (-52, -20)]
    facet(B, X(ceph), LW['ceph'], light=(0.0, 1.0), lit=1.45, dark=0.6)
    for pts, side, i in legs_near:
        draw_leg(pts, side, i, False)
    # chelicerae / fangs
    for sgn in (-1, 1):
        B.p(X([(sgn * 8, 72), (sgn * 28, 76), (sgn * 22, 118), (sgn * 12, 124)]), shade(LW['ceph'], 0.8))
        B.p(X([(sgn * 12, 120), (sgn * 22, 116), (sgn * 14, 140)]), hexc('#b9ad98'))
    # 8 small amber eyes in two rows
    eyes = []
    for row, (yy, xs) in enumerate([(34, (-30, -12, 12, 30)), (50, (-20, -6, 6, 20))]):
        for ex in xs:
            r = 6 if abs(ex) < 15 and row == 0 else 4.5
            B.p(X([(ex - r, yy), (ex, yy - r), (ex + r, yy), (ex, yy + r)]), LW['eye'])
            eyes.append(X([(ex, yy)])[0])
    return B, G, dict(eyes=eyes, abdomen=X([ab])[0], pulse=pulse)


# =====================================================================================
# THE HOLLOW STAG: bare elongated skull, huge branching antlers, hollow ribcage with an
# amber glow, long reverse-jointed legs, torn hide hanging in strips, fibrous back tendrils.
# =====================================================================================
HS = dict(bone=hexc('#cbc2ae'), bone_d=hexc('#8c8476'), hide=hexc('#5a4a42'), hide_l=hexc('#7a6a60'),
          hide_d=hexc('#352a26'), antler=hexc('#6e5a4a'), antler_l=hexc('#8c7462'), cavity=hexc('#1a0f0c'),
          glow=hexc('#e0a32a'), hoof=hexc('#221a17'), tendril=hexc('#8a7e72'))


def _antler(B, X, base, ang, length, depth, seed, col, width):
    rng = np.random.default_rng(seed)
    def rec(p, a, ln, d, w):
        if d == 0 or ln < 12:
            return
        a2 = a + rng.uniform(-14, 14)
        q = (p[0] + math.cos(a2 * D2R) * ln, p[1] + math.sin(a2 * D2R) * ln)
        seg(B, X([p])[0], X([q])[0], w, w * 0.7, col, 0.7, 1)
        rec(q, a2 + rng.uniform(-10, 10), ln * 0.82, d - 1, w * 0.72)
        if d > 1:
            rec(q, a2 + (-1 if rng.random() < 0.5 else 1) * rng.uniform(28, 48), ln * 0.6, d - 2, w * 0.6)
    rec(base, ang, length, depth, width)


def stag(t, ox, oy, s=1.0, turn_t=(1.4, 2.4), step=True):
    """Side view facing left. (ox, oy) ground under the chest. Skull turns toward camera."""
    B = Layer()
    X = lambda pts: [(ox + x * s, oy + y * s) for x, y in pts]
    br = math.sin(t * 1.8)
    # a slow stalking step: body creeps forward, near foreleg then far hind leg step
    adv = 26 * ease(t / 2.6)
    chest = (-adv, -420 - 3 * br)
    hip = (230 - adv, -430 - 2 * br)
    def leg(root, foot_x, lift, front, col):
        foot = (foot_x, -lift)
        # reverse-jointed: thigh short, long shin bending backward, long cannon
        knee = ik2(root, (foot[0] + (30 if front else -30), foot[1] - 130), 150, 160, bend=1 if front else -1)
        hock = (foot[0] + (30 if front else -30), foot[1] - 130)
        seg(B, X([root])[0], X([knee])[0], 34 * s, 22 * s, col, 0.6, 1)
        seg(B, X([knee])[0], X([hock])[0], 22 * s, 14 * s, col, 0.6, 1)
        seg(B, X([hock])[0], X([foot])[0], 14 * s, 10 * s, col, 0.6, 1)
        B.p(X([(foot[0] - 12, foot[1] - 4), (foot[0] + 10, foot[1] - 4), (foot[0] + 8, foot[1] + 4), (foot[0] - 16, foot[1] + 4)]), HS['hoof'])
        # strips of hide hanging off the upper leg
        for j in range(2):
            m = (root[0] + (knee[0] - root[0]) * (0.3 + j * 0.3), root[1] + (knee[1] - root[1]) * (0.3 + j * 0.3))
            sw = 5 * math.sin(t * 1.5 + j + root[0] * 0.01)
            B.p(X([(m[0] - 8, m[1]), (m[0] + 8, m[1]), (m[0] + 4 + sw, m[1] + 60)]), shade(HS['hide'], 0.8))
    def stepx(x0, t0, t1, dist):
        u = ease((t - t0) / (t1 - t0))
        lift = 40 * math.sin(math.pi * max(0, min(1, (t - t0) / (t1 - t0))))
        return x0 - dist * u, lift
    fx_n, fl_n = stepx(-40, 0.4, 1.2, 60) if step else (-40, 0)
    hx_f, hl_f = stepx(250, 1.2, 2.0, 50) if step else (250, 0)
    farc = shade(HS['hide'], 0.62)
    leg((chest[0] + 10, chest[1] + 40), -10, 0, True, farc)
    leg((hip[0] - 10, hip[1] + 30), hx_f, hl_f, False, farc)
    # back tendrils (fibrous, behind body)
    for j in range(6):
        bx0 = chest[0] + 20 + j * 40
        pts = [(bx0, chest[1] - 40)]
        for k in range(5):
            pts.append((pts[-1][0] + 18 + 6 * math.sin(t + j), pts[-1][1] - 16 + 10 * math.sin(t * 1.3 + j + k)))
        for k in range(5):
            seg(B, X([pts[k]])[0], X([pts[k + 1]])[0], 5 * s, 3 * s, HS['tendril'], 0.7, 1)
    # torso
    torso = [(chest[0] - 60, chest[1] - 50), (chest[0] + 60, chest[1] - 80), (hip[0] - 20, hip[1] - 66), (hip[0] + 50, hip[1] - 34),
             (hip[0] + 50, hip[1] + 40), (hip[0] - 30, hip[1] + 70), (chest[0] + 80, chest[1] + 130), (chest[0] - 50, chest[1] + 110)]
    facet(B, X(torso), HS['hide'], light=(-0.5, -0.85), lit=1.3, dark=0.62)
    # hollow ribcage: dark cavity, amber glow, bone ribs over it
    cav = [(chest[0] + 40, chest[1] - 30), (hip[0] - 50, hip[1] - 26), (hip[0] - 40, hip[1] + 50), (chest[0] + 60, chest[1] + 80)]
    B.p(X(cav), HS['cavity'])
    glow_c = X([((chest[0] + hip[0]) / 2, (chest[1] + hip[1]) / 2 + 20)])[0]
    for r in range(6):
        x0 = chest[0] + 56 + r * 26
        bend = 10 * math.sin(r)
        B.p(X([(x0, chest[1] - 30), (x0 + 12, chest[1] - 32), (x0 + 16 + bend, chest[1] + 70), (x0 + 4 + bend, chest[1] + 74)]), HS['bone'])
        B.p(X([(x0 + 8, chest[1] - 31), (x0 + 12, chest[1] - 32), (x0 + 16 + bend, chest[1] + 70), (x0 + 10 + bend, chest[1] + 72)]), HS['bone_d'])
    # torn, layered hide hanging in strips (secondary sway)
    rng = np.random.default_rng(21)
    for j in range(16):
        u = j / 15
        x = chest[0] - 40 + u * (hip[0] + 40 - chest[0] + 40)
        y = chest[1] + 70 + 20 * math.sin(u * 3) if not (0.25 < u < 0.7) else chest[1] + 86
        ln = rng.uniform(50, 120)
        sw = 8 * math.sin(t * 1.4 + j * 0.7)
        col = HS['hide'] if j % 3 else HS['hide_l']
        B.p(X([(x - 12, y - 30), (x + 12, y - 30), (x + 6 + sw, y + ln), (x - 2 + sw, y + ln - 10)]), col)
    for j in range(10):  # strips over the back line
        x = chest[0] - 30 + j * 30
        sw = 6 * math.sin(t * 1.4 + j)
        B.p(X([(x - 10, chest[1] - 56), (x + 14, chest[1] - 60), (x + 8 + sw, chest[1] + 10 + (j % 3) * 14)]), HS['hide_l'] if j % 2 else HS['hide_d'])
    # neck up to the skull
    k = ease((t - turn_t[0]) / (turn_t[1] - turn_t[0]))
    nb = (chest[0] - 20, chest[1] - 40)
    head = (nb[0] - 175 - 10 * k, nb[1] - 105 + 2 * br)
    B.p(X([(nb[0] + 40, nb[1] + 10), (head[0] + 30, head[1] + 10), (head[0] + 10, head[1] + 50), (nb[0] - 40, nb[1] + 60)]), HS['hide'])
    for j in range(5):
        m = (nb[0] + (head[0] - nb[0]) * j / 5, nb[1] + (head[1] - nb[1]) * j / 5)
        sw = 5 * math.sin(t * 1.6 + j)
        B.p(X([(m[0] - 10, m[1] + 10), (m[0] + 12, m[1] + 6), (m[0] + 4 + sw, m[1] + 80)]), HS['hide_d'] if j % 2 else HS['hide_l'])
    # v3: thick twisted antlers behind, faceted skull in front (turns toward camera)
    for side in (-1, 1):
        base = (head[0] + 18 + side * 10 * k, head[1] - 34)
        antler3(B, X, base, side, t, s, spread=k, col=HS['antler'] if side > 0 else shade(HS['antler'], 0.72), scale=1.15)
    eyes = skull3(B, X, head, k, s)
    # near legs on top
    leg((chest[0] + 30, chest[1] + 50), fx_n, fl_n, True, HS['hide'])
    leg((hip[0] + 10, hip[1] + 40), 230, 0, False, HS['hide'])
    return B, dict(eyes=eyes, rib=glow_c, turn=k)


# =====================================================================================
# v3 WEEPING MOTHER: re-proportioned from the sheet's side view. Shoulder hump is the highest
# point, torso tilts ~30 deg up to the shoulders, forelimbs ~1.4x the hind legs with long
# hooked claws reaching the ground ahead, head hangs low and forward on a thin neck,
# emaciated ribs under patchy hide strips, shelf fungus on hump and chest, split jaw.
# =====================================================================================
def mother3(t, ox, oy, s=1.0, open_t=0.9):
    B = Layer()
    X = lambda pts: [(ox + x * s, oy + y * s) for x, y in pts]
    br = math.sin(t * 2.0)
    lean = 10 * ease((t - 0.2) / 0.9)  # weight shifts forward onto the forelimbs
    if t < open_t:
        k = 0.0
    elif t < open_t + 2 / 30:
        k = -0.15
    else:
        x = min(1.0, (t - open_t - 2 / 30) / 1.0)
        k = 1 - (1 - x) ** 3
        if x >= 1:
            k += 0.03 * math.sin(t * 26)
    head_raise = 22 * ease((t - 0.3) / 1.2)  # head lifts into the "calling" pose
    hip = (300, -330 - 2 * br)
    sh = (-80 - lean, -560 - 5 * br)  # shoulder (top of the hump above it)
    hump = (sh[0] + 40, sh[1] - 50)
    # ---- far legs (darker)
    def hind(root, foot, col, far):
        knee = ik2(root, (foot[0] + 26, foot[1] - 90), 150, 120, bend=-1)
        hock = (foot[0] + 26, foot[1] - 90)
        seg(B, X([root])[0], X([knee])[0], 90 * s, 56 * s, col, 0.62, 1)
        seg(B, X([knee])[0], X([hock])[0], 56 * s, 34 * s, col, 0.62, 1)
        seg(B, X([hock])[0], X([foot])[0], 34 * s, 30 * s, col, 0.62, 1)
        B.p(X([(foot[0] - 40, foot[1] - 14), (foot[0] + 16, foot[1] - 18), (foot[0] + 20, foot[1]), (foot[0] - 50, foot[1])]), shade(col, 0.85))
        for c in range(3):
            cx0 = foot[0] - 44 + c * 12
            B.p(X([(cx0, foot[1] - 6), (cx0 - 22, foot[1] + 2), (cx0 + 6, foot[1])]), shade(WM['claw'], 0.8 if not far else 0.6))
        _fur(B, X, [root, knee], 46, t, 50 + far, shade(WM['hide_d'], 0.9 if far else 1.0), dirv=(0.25, 1))

    def fore(root, foot, col, far):
        # long, powerful forelimb: upper arm, forearm, long hand with hooked claws reaching ahead
        wrist = (foot[0] + 40, foot[1] - 50)
        elbow = ik2(root, wrist, 250, 250, bend=-1)
        seg(B, X([root])[0], X([elbow])[0], 96 * s, 62 * s, col, 0.62, 1)
        seg(B, X([elbow])[0], X([wrist])[0], 62 * s, 40 * s, col, 0.62, 1)
        B.p(X([(wrist[0] - 20, wrist[1] - 18), (wrist[0] + 26, wrist[1] - 10), (foot[0] + 20, foot[1]), (foot[0] - 30, foot[1])]), shade(col, 0.9))
        curl = 10 * math.sin(t * 1.4 + (1 if far else 0))
        for c in range(4):
            cx0 = foot[0] - 30 + c * 16
            hook = [(cx0, foot[1] - 10), (cx0 - 40, foot[1] - 14 - curl * 0.3), (cx0 - 78 - curl, foot[1] + 2),
                    (cx0 - 50, foot[1] - 2), (cx0 + 6, foot[1] - 2)]
            B.p(X(hook), WM['claw'] if not far else shade(WM['claw'], 0.65))
        _fur(B, X, [root, elbow], 60, t, 60 + far, shade(WM['hide_d'], 0.9 if far else 1.0), dirv=(0.35, 1))

    farc = shade(WM['hide'], 0.66)
    hind((hip[0] + 20, hip[1] + 20), (390, 0), farc, True)
    fore((sh[0] + 40, sh[1] + 70), (-310 - lean, 0), farc, True)
    # ---- torso: hump highest, back slopes down ~30 deg to the hip; thin emaciated waist
    body = [(sh[0] - 70, sh[1] + 40), (sh[0] - 50, sh[1] - 30), (hump[0] - 30, hump[1] - 4), hump, (hump[0] + 80, hump[1] + 20),
            (hip[0] - 60, hip[1] - 50), (hip[0] + 40, hip[1] - 30), (hip[0] + 80, hip[1] + 20), (hip[0] + 50, hip[1] + 90),
            (hip[0] - 40, hip[1] + 100), (170, -250 - 2 * br), (40, -280 - 3 * br), (sh[0] + 20, sh[1] + 250), (sh[0] - 50, sh[1] + 200)]
    B.p(X(body), WM['hide'])
    # lit hump/shoulder plane, shadowed flank and haunch
    B.p(X([(sh[0] - 50, sh[1] - 30), (hump[0] - 30, hump[1] - 4), hump, (hump[0] + 80, hump[1] + 20), (sh[0] + 120, sh[1] + 80),
           (sh[0] - 20, sh[1] + 90)]), WM['hide_l'])
    B.p(X([(hip[0] - 40, hip[1] + 100), (hip[0] + 50, hip[1] + 90), (hip[0] + 80, hip[1] + 20), (hip[0] + 10, hip[1] + 20)]), WM['hide_d'])
    # emaciated: rib bars along the chest/flank, with dark gaps (visible under patchy hide)
    for r in range(6):
        x0 = sh[0] + 70 + r * 40
        y0 = sh[1] + 110 + r * 18
        B.p(X([(x0, y0), (x0 + 20, y0 - 4), (x0 + 6, y0 + 150 - r * 10), (x0 - 12, y0 + 146 - r * 10)]), shade(WM['hide'], 0.62))
        B.p(X([(x0 + 20, y0 - 4), (x0 + 34, y0 - 6), (x0 + 22, y0 + 146 - r * 10), (x0 + 8, y0 + 150 - r * 10)]), shade(WM['hide_l'], 0.95))
    # matted hide in jagged strips: along the back line, the belly and over the flank (patchy)
    _fur(B, X, [(sh[0] - 50, sh[1] - 30), (hump[0], hump[1]), (hump[0] + 80, hump[1] + 20), (hip[0] - 60, hip[1] - 50), (hip[0] + 40, hip[1] - 30)],
         70, t, 4, WM['hide_l'], dirv=(0.35, 1))
    _fur(B, X, [(sh[0] - 50, sh[1] + 200), (sh[0] + 20, sh[1] + 250), (40, -280), (170, -250), (hip[0] - 40, hip[1] + 100)], 80, t, 3, WM['hide_d'])
    rng2 = np.random.default_rng(12)
    for i in range(26):
        x = rng2.uniform(sh[0] - 20, hip[0] + 40)
        ytop = sh[1] + (x - sh[0]) / (hip[0] - sh[0]) * (hip[1] - sh[1]) - 20
        y = ytop + rng2.uniform(0, 120)
        if sh[0] + 60 < x < sh[0] + 300 and y > sh[1] + 100:
            continue  # leave the ribs bare (patchy hide)
        ln = rng2.uniform(50, 110)
        w = rng2.uniform(14, 26)
        sw = 5 * math.sin(t * 1.5 + i)
        B.p(X([(x - w, y), (x + w * 0.6, y - 8), (x + 14 + sw, y + ln)]), [WM['hide'], WM['hide_l'], WM['hide_d']][i % 3])
    # shelf fungus on the hump and the chest (pale, two tones, tremble with the breath)
    rng = np.random.default_rng(8)
    spots = [(hump[0] - 70 + i * 32 + rng.uniform(-8, 8), hump[1] + 14 + abs(i - 2.5) * 12 + rng.uniform(-6, 6)) for i in range(7)]
    spots += [(sh[0] - 40 + rng.uniform(-10, 10), sh[1] + 120 + i * 34) for i in range(4)]
    for i, (fx, fy) in enumerate(spots):
        r = rng.uniform(20, 34)
        fy = fy - 2 * br
        shelf = [(fx - r, fy), (fx - r * 0.7, fy - r * 0.45), (fx, fy - r * 0.6), (fx + r * 0.7, fy - r * 0.45), (fx + r, fy),
                 (fx + r * 0.5, fy + r * 0.18), (fx - r * 0.5, fy + r * 0.18)]
        B.p(X(shelf), WM['fung'])
        B.p(X([(fx - r, fy), (fx + r, fy), (fx + r * 0.5, fy + r * 0.18), (fx - r * 0.5, fy + r * 0.18)]), WM['fung_d'])
        B.p(X([(fx - r * 0.2, fy - r * 0.55), (fx + r * 0.1, fy - r * 0.58), (fx + r * 0.05, fy - r * 0.2)]), shade(WM['fung'], 1.12))
    # ---- thin neck hanging low and forward, then the head
    nb = (sh[0] - 50, sh[1] + 60)
    hang = 140 + head_raise + 1.2 * br  # pointing down-left; raises toward horizontal as she calls
    nlen = 130
    na = (hang + 8) * D2R
    hb = (nb[0] + math.cos(na) * nlen, nb[1] + math.sin(na) * nlen)
    B.p(X([(nb[0] + 30, nb[1] - 40), (hb[0] + 10, hb[1] - 30), (hb[0] + 20, hb[1] + 26), (nb[0] + 40, nb[1] + 50)]), WM['hide'])
    _fur(B, X, [(nb[0] + 30, nb[1] - 40), (hb[0] + 10, hb[1] - 30)], 40, t, 9, WM['hide_l'], dirv=(0.2, 1))
    P_ = lambda pts: X(place(pts, hb, hang, 1.25, mirror=True))
    hinge = (34, 18)
    B.p(P_([(30, 8), (120, 10), (150, 40), (120, 80), (40, 60)]), WM['throat'])
    fm = rot_pts([(28, 30), (140, 26), (136, 40), (34, 52)], hinge, 30 * k)
    fm = [(x + 6 * k, y + 8 * k) for x, y in fm]
    B.p(P_(fm), shade(WM['bone'], 0.7))
    for j in range(4):
        tx = 56 + j * 22
        B.p(P_(rot_pts([(tx, 28), (tx + 8, 28), (tx + 4, 6)], hinge, 30 * k)), shade(WM['tooth'], 0.75))
    nm = rot_pts([(28, 26), (146, 20), (140, 36), (30, 50)], hinge, 46 * k)
    B.p(P_(nm), WM['bone'])
    B.p(P_(rot_pts([(28, 40), (140, 32), (140, 36), (30, 50)], hinge, 46 * k)), shade(WM['bone'], 0.65))
    for j in range(5):
        tx = 46 + j * 21
        B.p(P_(rot_pts([(tx, 24), (tx + 9, 23), (tx + 4, -8 - (10 if j == 4 else 0))], hinge, 46 * k)), WM['tooth'])
    # tapered bear snout (not a box): brow, muzzle wedge, nose
    up = rot_pts([(-4, -42), (60, -44), (120, -26), (156, -10), (160, 4), (120, 14), (30, 16), (-6, 10)], hinge, -12 * k)
    B.p(P_(up), WM['bone'])
    B.p(P_(rot_pts([(-4, -42), (60, -44), (120, -26), (156, -10), (100, -14), (10, -12)], hinge, -12 * k)), shade(WM['bone'], 1.25))
    B.p(P_(rot_pts([(60, 2), (150, -2), (160, 4), (120, 14), (60, 14)], hinge, -12 * k)), shade(WM['bone'], 0.75))
    B.p(P_(rot_pts([(146, -10), (164, -8), (164, 4), (148, 4)], hinge, -12 * k)), WM['hide_d'])
    for j in range(5):
        tx = 40 + j * 22
        ln = 34 if j in (1, 4) else 20
        B.p(P_(rot_pts([(tx, 12), (tx + 9, 12), (tx + 4, 12 + ln)], hinge, -12 * k)), WM['tooth'])
    for sgn, col in ((1, shade(WM['hide'], 1.1)), (-1, shade(WM['hide'], 0.85))):
        ck = rot_pts([(10, -6), (60, -4), (66, 30), (14, 40)], (14, 0), sgn * 14 * k + 10 * k)
        B.p(P_(ck), col)
    # skull cap with jagged fur ruff, small rounded ears
    B.p(P_([(-60, -62), (30, -66), (60, -44), (20, -26), (-60, -10)]), WM['hide'])
    for j in range(5):
        B.p(P_([(-60 + j * 18, -60), (-48 + j * 18, -64), (-70 + j * 14, -80 - 6 * (j % 2))]), WM['hide_d'] if j % 2 else WM['hide_l'])
    B.p(P_([(-6, -64), (-2, -82), (10, -88), (24, -80), (24, -62)]), WM['hide_d'])
    B.p(P_([(20, -40), (64, -46), (56, -32), (24, -28)]), shade(WM['hide'], 0.55))
    eye = P_([(44, -36)])[0]
    info = dict(eyes=[eye], mouth=P_([(110, 20)])[0], jaw=k)
    # near legs on top
    hind((hip[0] - 10, hip[1] + 40), (330, 0), WM['hide'], False)
    fore((sh[0] + 10, sh[1] + 90), (-240 - lean * 1.5, 0), WM['hide'], False)
    return B, info


# =====================================================================================
# v3 LANTERN WIDOW: hangs on silk from the beam, abdomen below the cephalothorax; descends.
# Huntsman crab-spread legs: each bends up at the knee and down to the tip; thorned, tapered,
# branch-like segments. Translucent abdomen with glowing organisms, pulsing.
# =====================================================================================
def _thorn_seg(B, X, a, b, w0, w1, col, side, n=2, s=1.0):
    seg(B, X([a])[0], X([b])[0], w0 * s, w1 * s, col, 0.55, side)
    dx, dy = b[0] - a[0], b[1] - a[1]
    d = math.hypot(dx, dy) + 1e-6
    nx, ny = -dy / d, dx / d
    for j in range(n):
        u = (j + 0.6) / (n + 0.3)
        m = (a[0] + dx * u, a[1] + dy * u)
        w = (w0 + (w1 - w0) * u) / 2
        for sg in (-1, 1):
            base = (m[0] + sg * nx * w, m[1] + sg * ny * w)
            tip = (base[0] + sg * nx * (10 + w * 0.6) + dx / d * 8, base[1] + sg * ny * (10 + w * 0.6) + dy / d * 8)
            B.p(X([(base[0] - dx / d * 5, base[1] - dy / d * 5), tip, (base[0] + dx / d * 5, base[1] + dy / d * 5)]), shade(col, 0.8))


def widow3(t, cx, cy, s=1.0, drop_from=-230.0, drop_t=(0.15, 1.65)):
    """Front view, hanging on silk. (cx, cy) = rest centre of the cephalothorax. Returns (layer, glow, info)."""
    B = Layer()
    G = np.zeros((H, W, 3), np.float32)
    # descent: ease-out drop, small spring settle, then hang breathing on the thread
    u = (t - drop_t[0]) / (drop_t[1] - drop_t[0])
    if u < 0:
        dy = drop_from
    elif u < 1:
        dy = drop_from * (1 - u) ** 3
    else:
        q = t - drop_t[1]
        dy = 14 * math.sin(q * 7) * math.exp(-q * 3)
    vel = 0.0 if not (0 <= u < 1) else 3 * abs(drop_from) * (1 - u) ** 2 / (drop_t[1] - drop_t[0])
    X = lambda pts: [(cx + x * s, cy + (y + dy) * s) for x, y in pts]
    pulse = 0.5 + 0.5 * math.sin(t * 2.6 - 1.0)
    sway = 4 * math.sin(t * 1.1)
    B.p(X([(-1.5, -2000), (1.5, -2000), (1.5 + sway * 0.3, -40), (-1.5 + sway * 0.3, -40)]), hexc('#d8d0be'))
    # legs: (attach y, femur angle up-out, knee bend down, tip curl, lengths)
    legspec = [(-24, -78, 40, 30, (165, 175, 150)), (-8, -52, 62, 40, (185, 195, 160)),
               (10, 6, 70, 30, (190, 200, 160)), (26, 34, 52, 24, (160, 170, 140))]
    drag = min(1.0, vel / 400.0)  # legs trail upward while falling (follow-through)
    far, near = [], []
    for side in (-1, 1):
        for i, (ay, a1, a2, a3, lens) in enumerate(legspec):
            flex = 7 * math.sin(t * 1.7 + i * 0.9 + (0 if side > 0 else 1.4)) + 6 * pulse * (i % 2)
            a1_ = a1 - 26 * drag + flex * 0.5
            pts = fk((40, ay), [a1_, a2 - 20 * drag + flex, a3 + flex * 0.4], lens)
            if side < 0:
                pts = [(-x, y) for x, y in pts]
            (far if i in (0, 3) else near).append((pts, side))

    def leg(pts, side, is_far):
        col = shade(LW['leg'], 0.7 if is_far else 1.0)
        ws = [30, 22, 14, 5]
        for j in range(3):
            _thorn_seg(B, X, pts[j], pts[j + 1], ws[j], ws[j + 1], col, side, n=2 if j < 2 else 1, s=s)
        for j in (1, 2):
            jx, jy = pts[j]
            B.p(X([(jx - 11, jy), (jx, jy - 13), (jx + 11, jy), (jx, jy + 10)]), shade(col, 1.3 if not is_far else 0.95))
        # tarsus claw tip
        tx, ty = pts[3]
        B.p(X([(tx - 3, ty), (tx + side * 6, ty + 16), (tx + 3, ty)]), hexc('#b9ad98'))

    for pts, side in far:
        leg(pts, side, True)
    # abdomen below: translucent glowing membrane with organisms
    ab = (sway * 0.6, 200)
    rx, ry = 125, 155
    ring = [(ab[0] + rx * math.cos(a), ab[1] + ry * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 15)[:-1]]
    B.p(X([(-20, 40), (20, 40), (14, 70), (-14, 70)]), LW['leg_d'])  # pedicel
    B.p(X(ring), shade(LW['memb_d'], 0.75 + 0.25 * pulse))
    inner = [(ab[0] - 10 + rx * 0.86 * math.cos(a), ab[1] - 12 + ry * 0.86 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 13)[:-1]]
    B.p(X(inner), shade(LW['memb'], 0.85 + 0.3 * pulse))
    rng = np.random.default_rng(4)
    for j in range(16):
        cxj = ab[0] + rng.uniform(-0.6, 0.6) * rx
        cyj = ab[1] + rng.uniform(-0.6, 0.6) * ry
        if ((cxj - ab[0]) / rx) ** 2 + ((cyj - ab[1]) / ry) ** 2 > 0.5:
            continue
        rr = rng.uniform(22, 42)
        cell = [(cxj + rr * math.cos(a + j) * rng.uniform(0.8, 1.1), cyj + rr * math.sin(a + j) * rng.uniform(0.8, 1.1)) for a in np.linspace(0, 2 * math.pi, 6)[:-1]]
        B.p(X(cell), shade(LW['memb'], 0.95 + 0.3 * pulse + 0.15 * (j % 2)))
    for j in range(8):
        ox_, oy_ = ab[0] + rng.uniform(-0.55, 0.55) * rx, ab[1] + rng.uniform(-0.55, 0.55) * ry
        rr = rng.uniform(14, 28) * (0.9 + 0.15 * pulse)
        B.p(X([(ox_ + rr * math.cos(a), oy_ + rr * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 9)[:-1]]), shade(LW['org'], 0.9 + 0.2 * pulse))
        c = X([(ox_, oy_)])[0]
        cv2.circle(G, (int(c[0]), int(c[1])), int(rr * s * 1.3), (1.0, 0.75, 0.25), -1, cv2.LINE_AA)
    # branch-like veins over the membrane (two thin dark strips from the pedicel)
    for sg in (-1, 1):
        seg(B, X([(ab[0], ab[1] - ry * 0.9)])[0], X([(ab[0] + sg * rx * 0.55, ab[1] + ry * 0.55)])[0], 7 * s, 3 * s, LW['vein'], 0.8, 1)
    ac = X([ab])[0]
    cv2.ellipse(G, (int(ac[0]), int(ac[1])), (int(rx * s), int(ry * s)), 0, 0, 360, (1.0, 0.66, 0.18), -1, cv2.LINE_AA)
    G *= (0.45 + 0.55 * pulse)
    # cephalothorax: dark, angular, faceted; eyes on the front facing us
    ceph = [(0, -56), (46, -40), (58, 0), (44, 40), (0, 54), (-44, 40), (-58, 0), (-46, -40)]
    facet(B, X(ceph), LW['ceph'], light=(0.0, -1.0), lit=1.5, dark=0.6)
    for pts, side in near:
        leg(pts, side, False)
    for sgn in (-1, 1):  # chelicerae / fangs folded under
        B.p(X([(sgn * 8, 30), (sgn * 26, 34), (sgn * 20, 62), (sgn * 10, 66)]), shade(LW['ceph'], 0.8))
        B.p(X([(sgn * 10, 62), (sgn * 20, 60), (sgn * 13, 80)]), hexc('#b9ad98'))
    eyes = []
    for row, (yy, xs) in enumerate([(-14, (-28, -11, 11, 28)), (4, (-19, -6, 6, 19))]):
        for ex in xs:
            r = 6.5 if abs(ex) < 15 and row == 0 else 5
            B.p(X([(ex - r, yy), (ex, yy - r), (ex + r, yy), (ex, yy + r)]), LW['eye'])
            eyes.append(X([(ex, yy)])[0])
    return B, G, dict(eyes=eyes, abdomen=ac, pulse=pulse, dy=dy)


# =====================================================================================
# v3 HOLLOW STAG parts: thick twisted antler beams with 3-4 tine levels; faceted skull.
# =====================================================================================
def antler3(B, X, base, side, t, s=1.0, spread=0.0, col=None, scale=1.0):
    """Main beam rises up-back with a twist (lateral wobble), tines branch forward/up at 4 levels,
    the crown forks. side = -1 (far) / +1 (near). spread widens the rack as the skull turns."""
    col = col or HS['antler']
    L = 92 * scale
    ang = -62 - side * (8 + 18 * spread)
    p = base
    w = 40 * scale
    for lvl in range(5):
        twist = 16 * math.sin(lvl * 1.7 + side)
        a = ang + twist + lvl * 9
        q = (p[0] + math.cos(a * D2R) * L, p[1] + math.sin(a * D2R) * L)
        seg(B, X([p])[0], X([q])[0], w * s, w * 0.8 * s, col, 0.62, 1)
        # tine off the beam, curving forward/up; tines fork once near the crown
        if lvl >= 1:
            ta = a - 62 - 10 * math.sin(lvl + side)
            tl = L * (0.95 - 0.08 * lvl)
            tq = (q[0] + math.cos(ta * D2R) * tl, q[1] + math.sin(ta * D2R) * tl)
            seg(B, X([q])[0], X([tq])[0], w * 0.6 * s, w * 0.22 * s, col, 0.62, 1)
            if lvl >= 3:
                ta2 = ta + 35
                tq2 = (tq[0] + math.cos(ta2 * D2R) * tl * 0.5, tq[1] + math.sin(ta2 * D2R) * tl * 0.5)
                seg(B, X([tq])[0], X([tq2])[0], w * 0.25 * s, w * 0.1 * s, col, 0.62, 1)
        # back tine (twisted, pointing rearward) on alternate levels
        if lvl in (2, 4):
            ba = a + 45
            bq = (q[0] + math.cos(ba * D2R) * L * 0.55, q[1] + math.sin(ba * D2R) * L * 0.55)
            seg(B, X([q])[0], X([bq])[0], w * 0.45 * s, w * 0.15 * s, col, 0.62, 1)
        p = q
        w *= 0.78
        L *= 0.9


SKULL = [  # (polygon in skull-local coords facing left, tone)
    ([(0, -30), (30, -38), (48, -20), (40, 4), (10, 10), (-10, -10)], 'lit'),          # cranium
    ([(-10, -10), (10, 10), (-40, 8), (-52, -12), (-20, -28), (0, -30)], 'base'),      # frontal
    ([(-52, -12), (-150, 20), (-154, 28), (-60, 6)], 'lit'),                           # nasal bones
    ([(-60, 6), (-154, 28), (-142, 42), (-52, 30), (-20, 22), (-40, 8)], 'base'),      # maxilla
    ([(-40, 8), (10, 10), (24, 30), (-20, 30), (-52, 30)], 'mid'),                     # cheek / zygomatic
    ([(-20, 32), (-132, 46), (-124, 58), (-30, 48), (12, 36)], 'dark'),                # mandible
]


def skull3(B, X, head, k, s=1.0, scale=1.45):
    """Faceted elongated deer skull; k = turn toward camera (0 profile .. 1 three-quarter)."""
    tones = dict(lit=shade(HS['bone'], 1.08), base=HS['bone'], mid=shade(HS['bone'], 0.85), dark=HS['bone_d'])
    sx = scale * (1 - 0.42 * k)   # foreshortens as it turns to us
    tilt = 18 * k                 # snout dips toward the camera
    def T(pts):
        out = []
        c, sn = math.cos(tilt * D2R), math.sin(tilt * D2R)
        for x, y in pts:
            x, y = x * sx, y * scale
            x, y = x * c - y * sn, x * sn + y * c
            out.append((head[0] + x, head[1] + y))
        return X(out)
    for poly_, tn in SKULL:
        B.p(T(poly_), tones[tn])
    # nasal cavity + teeth
    B.p(T([(-128, 18), (-146, 22), (-136, 30)]), HS['cavity'])
    for j in range(6):
        tx = -60 - j * 13
        B.p(T([(tx, 31 + j * 1.6), (tx - 7, 32 + j * 1.6), (tx - 3, 41 + j * 1.6)]), HS['bone_d'])
    # eye sockets: one in profile, the far one appears as the skull turns
    eyes = []
    sockets = [(-30, -4)] + ([(8 - 40 * (1 - k), -6)] if k > 0.35 else [])
    for ex, ey in sockets:
        cpt = T([(ex, ey)])[0]
        r = 11 * scale * s
        B.p([(cpt[0] - r, cpt[1]), (cpt[0], cpt[1] - r * 0.9), (cpt[0] + r, cpt[1]), (cpt[0], cpt[1] + r)], HS['cavity'])
        r2 = r * 0.42
        B.p([(cpt[0] - r2, cpt[1]), (cpt[0], cpt[1] - r2), (cpt[0] + r2, cpt[1]), (cpt[0], cpt[1] + r2)], HS['glow'])
        eyes.append(cpt)
    return eyes

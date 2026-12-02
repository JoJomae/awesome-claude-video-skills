"""The four AFTERFALL creatures, built from scratch as rigged flat-polygon characters.
No sheet pixels: the sheets were only used to measure proportions and pick colours.
Every creature is a hierarchy of bones (FK spine/neck/tail, 2-bone IK legs with gait
cycles, hinged jaw segments) skinned with 2-3 tone faceted polygons. Secondary motion
(hide strips, fur, silk) comes from pymunk chains (rig.ChainSim)."""
import math, functools
import numpy as np

from common import shade, mix, ease, ease_io, lerp, clamp01
from rig import v, rot, fk_chain, ik2, gait_foot, limb, shaded, ngon, claw, ChainSim, strip


def T(o, s, p):
    """creature-local metres (x right, y down, origin on the ground) -> scene px."""
    return (o[0] + p[0] * s, o[1] + p[1] * s)


def Tp(o, s, pts):
    return [T(o, s, p) for p in pts]


# ============================================================ THE GLASSBACK
GB = dict(stone=(78, 78, 84), stone_d=(50, 50, 56), stone_l=(104, 104, 110), belly=(112, 92, 70), belly_d=(80, 64, 50),
          glass=(196, 206, 212), glass_d=(120, 134, 144), glass_l=(236, 240, 238), claw=(190, 180, 160), eye=(240, 160, 40),
          tongue=(150, 70, 80), mouth=(40, 20, 22))


def glassback_pose(t, walk=(0.0, 1.7), head=(2.0, 1.0), tongue_t=2.55):
    """returns joints in creature-local metres (facing left)."""
    # walking speed eases to a stop
    vel = 1.1 * (1 - ease((t - walk[1] + 0.4) / 0.5))
    x_off = -1.1 * (min(t, walk[1] - 0.15) - 0.0)
    if t > walk[1] - 0.15:
        x_off -= 1.1 * 0.25 * ease((t - walk[1] + 0.15) / 0.5)
    period = 1.25
    breath = 0.02 * math.sin(t * 2 * math.pi / 2.2)
    bob = 0.03 * math.sin(4 * math.pi * t / period) * (vel / 1.1)
    hip = v(0.9 + x_off, -1.0 + bob)
    sh = v(-1.4 + x_off, -1.05 + bob * 0.7 - breath)
    # head raise with a 2 deg anticipation dip, eased, then hold
    hs, hd = head
    dip = -math.radians(2) * math.sin(math.pi * clamp01((t - hs) / 0.35))
    raise_ = math.radians(15) * ease_io((t - hs - 0.25) / hd)
    neck_base_ang = math.pi + 0.05  # pointing left
    neck = fk_chain(sh, neck_base_ang, [0.45, 0.45, 0.35], [0.06 + (raise_ + dip) * 0.55, (raise_ + dip) * 0.45 + 0.04 * math.sin(t * 1.3), 0.0])
    head_ang = neck_base_ang + 0.10 + (raise_ + dip) * 1.0 + 0.03 * math.sin(t * 1.3)
    hb = neck[-1]
    jaw = math.radians(4) + math.radians(14) * math.sin(math.pi * clamp01((t - tongue_t + 0.15) / 0.75))
    tongue = math.sin(math.pi * clamp01((t - tongue_t) / 0.45)) ** 0.7
    # tail: FK with travelling sway
    tail_base = hip + v(0.35, 0.05)
    n = 9
    tl = [0.42, 0.42, 0.4, 0.38, 0.36, 0.34, 0.3, 0.28, 0.26]
    ta = [0.12] + [0.05 + 0.07 * math.sin(t * 2.2 - k * 0.6) for k in range(1, n)]
    ta[-1] -= 0.55  # tip curls up
    ta[-2] -= 0.25
    tail = fk_chain(tail_base, 0.08, tl, ta)
    # legs: IK to gait targets (diagonal pairs)
    stride = 0.55 * (vel / 1.1)
    legs = {}
    for name, anchor, ph, bend, near in [('fn', sh + v(0.1, 0.25), 0.0, -1, True), ('ff', sh + v(0.25, 0.2), 0.5, -1, False),
                                         ('hn', hip + v(-0.1, 0.25), 0.5, 1, True), ('hf', hip + v(0.05, 0.2), 0.0, 1, False)]:
        rest = v(anchor[0] - 0.15, 0.0)
        off = gait_foot(t, period, ph, stride, 0.18) if vel > 0.02 else v(0, 0)
        foot = rest + off
        knee, ft = ik2(anchor, foot, 0.58, 0.56, bend)
        legs[name] = (anchor, knee, ft, near)
    return dict(hip=hip, sh=sh, neck=neck, head_base=hb, head_ang=head_ang, jaw=jaw, tongue=tongue, tail=tail, legs=legs)


GB_PLATES = None


def _gb_plates():
    global GB_PLATES
    if GB_PLATES is None:
        rng = np.random.default_rng(5)
        pl = []
        u = 0.08
        while u < 0.93:
            h = (0.45 + 0.6 * math.sin(math.pi * min(1, u * 1.7))) * (1.0 if u < 0.55 else 1.45 - u * 0.95)
            for c in range(rng.integers(1, 4)):  # clusters of 1-3 shards, irregular rows
                pl.append((u + rng.uniform(-0.01, 0.015), max(0.14, h * rng.uniform(0.55, 1.15)), rng.uniform(-0.5, 0.25), rng.uniform(0.12, 0.26), rng.random() < 0.45))
            u += rng.uniform(0.04, 0.075)
        GB_PLATES = pl
    return GB_PLATES


def draw_glassback(cv, P, o, s, dark=1.0, light=(0.5, -1.0)):
    C = {k: shade(c, dark) for k, c in GB.items()}
    C['glass'] = shade(GB['glass'], min(1.0, dark * 1.15))
    C['glass_l'] = GB['glass_l']
    sh, hip, neck, tail = P['sh'], P['hip'], P['neck'], P['tail']
    # spine samples from head base -> shoulders -> hips -> tail tip with half-thickness (up, down)
    spine = [neck[-1], neck[-2], neck[-3], neck[0], sh + (hip - sh) * 0.33, sh + (hip - sh) * 0.66, hip] + tail[1:]
    up = [0.26, 0.34, 0.42, 0.56, 0.66, 0.68, 0.6] + [0.46, 0.38, 0.32, 0.26, 0.2, 0.15, 0.1, 0.06, 0.02]
    dn = [0.22, 0.3, 0.36, 0.46, 0.52, 0.52, 0.44] + [0.34, 0.28, 0.22, 0.17, 0.13, 0.1, 0.07, 0.04, 0.02]
    top, bot = [], []
    for i, p in enumerate(spine):
        d = spine[min(i + 1, len(spine) - 1)] - spine[max(i - 1, 0)]
        nrm = v(d[1], -d[0]) / (np.linalg.norm(d) or 1)  # points up for leftward-to-rightward spine
        if nrm[1] > 0:
            nrm = -nrm
        top.append(p + nrm * up[i])
        bot.append(p - nrm * dn[i])
    # far legs (behind body)
    for k in ('ff', 'hf'):
        a, kn, ft, near = P['legs'][k]
        _gb_leg(cv, o, s, a, kn, ft, shade(C['stone_d'], 0.8), shade(C['stone_d'], 0.6), shade(C['claw'], 0.6))
    # far row of crystal plates (behind)
    plates = _gb_plates()
    _gb_plate_row(cv, o, s, top, plates, far=True, C=C)
    # body: base, belly band, hard shadow along the belly edge
    body = top + bot[::-1]
    cv.poly(Tp(o, s, body), C['stone'])
    belly = [p * 0.45 + q * 0.55 for p, q in zip(top, bot)]
    cv.poly(Tp(o, s, belly[2:12] + bot[2:12][::-1]), C['belly'])
    cv.poly(Tp(o, s, [p * 0.15 + q * 0.85 for p, q in zip(top[2:12], bot[2:12])] + bot[2:12][::-1]), C['belly_d'])
    # scale facets: crosswise darker slivers + lit slivers
    for i in range(1, len(spine) - 2):
        a, b = top[i], bot[i]
        m = a * 0.5 + b * 0.5
        cv.poly(Tp(o, s, [a, a + (top[i + 1] - a) * 0.18, m + (spine[i + 1] - spine[i]) * 0.1, m]), C['stone_d'])
        if i % 2 == 0:
            cv.poly(Tp(o, s, [a, a + (top[i + 1] - a) * 0.6, a * 0.8 + m * 0.2 + (top[i + 1] - a) * 0.3]), C['stone_l'])
    # near row of plates
    _gb_plate_row(cv, o, s, top, plates, far=False, C=C)
    # tail tip spikes
    for k in range(4, len(tail) - 1):
        p = tail[k]
        d = tail[k + 1] - tail[k - 1]
        nrm = v(d[1], -d[0]) / (np.linalg.norm(d) or 1)
        if nrm[1] > 0:
            nrm = -nrm
        h = 0.18 + 0.06 * (k - 4)
        base0 = p + nrm * 0.05
        cv.poly(Tp(o, s, [base0 - d * 0.18, base0 + nrm * h + d * 0.25, base0 + d * 0.12]), C['glass'] + (220,))
    # head
    _gb_head(cv, o, s, P, C)
    # near legs
    for k in ('fn', 'hn'):
        a, kn, ft, near = P['legs'][k]
        _gb_leg(cv, o, s, a, kn, ft, C['stone'], C['stone_d'], C['claw'])


def _gb_leg(cv, o, s, a, kn, ft, col, shcol, clawc):
    limb(cv, T(o, s, a), T(o, s, kn), 0.34 * s, 0.22 * s, col, shcol)
    limb(cv, T(o, s, kn), T(o, s, ft + v(0, -0.06)), 0.22 * s, 0.15 * s, col, shcol)
    cv.circle(*T(o, s, kn), 0.22 * s, col, n=7)
    for k in range(4):
        claw(cv, T(o, s, ft + v(-0.05 + 0.03 * k, -0.04)), math.pi * (0.92 - 0.06 * k), 0.24 * s, 0.035 * s, clawc, curl=-0.6)
    cv.poly(Tp(o, s, [ft + v(-0.18, 0), ft + v(0.14, 0), ft + v(0.1, -0.1), ft + v(-0.12, -0.12)]), col)


def _gb_plate_row(cv, o, s, top, plates, far, C):
    n = len(top)
    for (u, h, lean, w, isfar) in plates:
        if isfar != far:
            continue
        f = u * (n - 1) * 0.8 + 1.5
        i = int(f)
        if i >= n - 2:
            continue
        fr = f - i
        base = top[i] * (1 - fr) + top[i + 1] * fr
        d = top[i + 1] - top[i]
        d = d / (np.linalg.norm(d) or 1)
        nrm = v(d[1], -d[0])
        if nrm[1] > 0:
            nrm = -nrm
        hh = h * (0.85 if far else 1.0)
        tip = base + nrm * hh + d * (lean * hh)
        b0 = base - d * w + nrm * 0.04
        b1 = base + d * w + nrm * 0.04
        mid = (b0 + tip) * 0.5 + d * 0.06
        g = shade(C['glass'], 0.75) if far else C['glass']
        gd = shade(C['glass_d'], 0.75) if far else C['glass_d']
        cv.poly(Tp(o, s, [b0, tip, b1]), g + (185,))
        cv.poly(Tp(o, s, [mid, tip, b1]), gd + (225,))
        if not far:
            cv.poly(Tp(o, s, [b0 + (tip - b0) * 0.1, tip, b0 + (tip - b0) * 0.4 + d * 0.03]), C['glass_l'] + (230,))
            cv.poly(Tp(o, s, [base + nrm * 0.1, base + nrm * hh * 0.45 + d * 0.02, base + nrm * 0.2 + d * 0.05]), (220, 170, 90, 120))


def _gb_head(cv, o, s, P, C):
    hb, a = P['head_base'], P['head_ang']
    R = lambda x, y: hb + rot(v(x, -y) * 1.3, a)  # head frame: x forward, y down
    # lower jaw (hinged), drawn first
    ja = P['jaw']
    J = lambda x, y: hb + rot(v(x, -y) * 1.3, a - ja)
    lower = [J(0.05, 0.05), J(0.95, 0.06), J(1.05, 0.1), J(0.9, 0.2), J(0.2, 0.28), J(-0.05, 0.2)]
    shaded(cv, Tp(o, s, lower), C['belly'], C['belly_d'], light=(0, -1))
    cv.poly(Tp(o, s, [R(0.15, 0.04), R(0.98, 0.06), J(0.95, 0.07), J(0.2, 0.08)]), C['mouth'])
    for k in range(7):
        x = 0.25 + k * 0.1
        cv.poly(Tp(o, s, [R(x, 0.04), R(x + 0.04, 0.04), R(x + 0.02, 0.11)]), C['claw'])
        cv.poly(Tp(o, s, [J(x + 0.03, 0.07), J(x + 0.07, 0.07), J(x + 0.05, 0.01)]), C['claw'])
    # forked tongue flick
    tg = P['tongue']
    if tg > 0.02:
        base = R(0.95, 0.07)
        dirv = rot(v(1, 0.12), a)
        tip = base + dirv * 0.75 * tg
        nrm = v(-dirv[1], dirv[0])
        cv.line([T(o, s, base), T(o, s, tip)], C['tongue'], 0.03 * s)
        cv.line([T(o, s, tip), T(o, s, tip + dirv * 0.16 * tg + nrm * 0.08)], C['tongue'], 0.022 * s)
        cv.line([T(o, s, tip), T(o, s, tip + dirv * 0.16 * tg - nrm * 0.08)], C['tongue'], 0.022 * s)
    # skull (upper head): long monitor-lizard wedge
    up = [R(-0.1, -0.24), R(0.3, -0.3), R(0.7, -0.2), R(1.02, -0.06), R(1.08, 0.03), R(0.98, 0.06), R(0.1, 0.05), R(-0.1, 0.18)]
    shaded(cv, Tp(o, s, up), C['stone'], C['stone_d'], light=(0.2, -1))
    # brow ridge facet + lit sliver + scale facets
    cv.poly(Tp(o, s, [R(0.15, -0.27), R(0.5, -0.24), R(0.42, -0.17), R(0.18, -0.18)]), C['stone_d'])
    cv.poly(Tp(o, s, [R(0.3, -0.3), R(0.7, -0.2), R(0.6, -0.19)]), C['stone_l'])
    # small amber eye
    ex, ey = T(o, s, R(0.3, -0.13))
    cv.poly([(ex - 0.06 * s, ey), (ex, ey - 0.035 * s), (ex + 0.06 * s, ey), (ex, ey + 0.035 * s)], C['eye'])
    P['eye_px'] = (ex, ey)


# ============================================================ THE WEEPING MOTHER
WM = dict(fur=(86, 66, 58), fur_d=(54, 40, 36), fur_l=(118, 94, 82), fung=(206, 192, 168), fung_d=(150, 136, 118),
          bone=(214, 200, 176), mouth=(34, 16, 16), claw=(196, 184, 160), eye=(250, 210, 140))


def mother_pose(t, step=(0.15, 0.8), cry=(1.25, 1.2)):
    breath = math.sin(t * 2 * math.pi / 2.6)
    sway = 0.06 * math.sin(t * 2 * math.pi / 3.2)
    # weight shift forward during the step, back after
    shift = 0.18 * ease_io((t - step[0]) / step[1])
    pelvis = v(1.05 + sway * 0.4 - shift * 0.3, -1.7)
    hump = v(0.05 + sway - shift * 0.5, -3.05 - 0.05 * breath)
    shoulder = v(-0.65 + sway - shift * 0.6, -2.35 - 0.03 * breath)
    cs, cd = cry
    lift = ease((t - cs + 0.2) / 0.6)
    split = 1 - (1 - clamp01((t - cs) / cd)) ** 3  # ease-out, then hold
    neck_end = shoulder + v(-0.7, 0.15 - 0.35 * lift)
    head_ang = math.radians(25) - math.radians(28) * lift  # down-forward -> raised
    # forelimbs (long, powerful): IK to planted paws; near paw steps forward
    pawN = v(-1.5, 0.0)
    st = clamp01((t - step[0]) / step[1])
    pawN = pawN + v(-0.45 * ease_io(st), -0.35 * math.sin(math.pi * st))
    pawF = v(-1.05, 0.0)
    arms = {}
    for name, sho, paw, near in [('an', shoulder + v(0.05, 0.25), pawN, True), ('af', shoulder + v(0.35, 0.15), pawF, False)]:
        wrist_t = paw + v(0.15, -0.35)
        el, wr = ik2(sho, wrist_t, 1.15, 1.05, -1)
        arms[name] = (sho, el, wr, paw, near)
    legs = {}
    for name, hp, ft, near in [('ln', pelvis + v(-0.05, 0.1), v(1.0, 0), True), ('lf', pelvis + v(0.25, 0.0), v(1.45, 0), False)]:
        hock_t = ft + v(0.25, -0.4)
        kn, hk = ik2(hp, hock_t, 0.75, 0.6, 1)
        legs[name] = (hp, kn, hk, ft, near)
    return dict(pelvis=pelvis, hump=hump, shoulder=shoulder, neck_end=neck_end, head_ang=head_ang, split=split,
                breath=breath, arms=arms, legs=legs, t=t)


def mother_strip_anchors(t, o, s):
    P = mother_pose(t)
    sh, pe, hu = P['shoulder'], P['pelvis'], P['hump']
    pts = []
    for k in range(7):  # belly fur
        u = k / 6
        p = sh * (1 - u) + pe * u + v(0.1, 0.55 - 0.1 * math.sin(math.pi * u))
        pts.append(T(o, s, p))
    for k, arm in enumerate(('an', 'af')):  # forearm fur
        _, el, wr, _, _ = P['arms'][arm]
        pts.append(T(o, s, el * 0.6 + wr * 0.4 + v(0.12, 0)))
        pts.append(T(o, s, el + v(0.12, 0.05)))
    return pts


def draw_mother(cv, P, o, s, chains=None, dark=1.0):
    C = {k: shade(c, dark) for k, c in WM.items()}
    C['eye'] = WM['eye']
    pe, hu, sh = P['pelvis'], P['hump'], P['shoulder']
    b = 1 + 0.03 * P['breath']
    # far limbs
    _wm_arm(cv, o, s, P['arms']['af'], shade(C['fur_d'], 0.85), shade(C['fur_d'], 0.65), shade(C['claw'], 0.65))
    _wm_leg(cv, o, s, P['legs']['lf'], shade(C['fur_d'], 0.85), shade(C['fur_d'], 0.65))
    # torso: hunched, emaciated, pronounced hump; jagged fur fringe along the underside
    body = [sh + v(-0.3, 0.2), sh + v(-0.15, -0.35), hu + v(-0.45, 0.05) * b, hu + v(0.0, -0.08) * b, hu + v(0.55, 0.05),
            pe + v(0.35, -0.35), pe + v(0.4, 0.15), pe + v(0.0, 0.5)]
    fringe = []
    for k in range(9):
        u = k / 8
        p = (pe + v(0.0, 0.5)) * (1 - u) + (sh + v(-0.05, 0.75)) * u
        fringe.append(p + v(0, 0.3 if k % 2 else -0.05))
    body = body + fringe + [sh + v(-0.35, 0.6)]
    shaded(cv, Tp(o, s, body), C['fur'], C['fur_d'], light=(-0.6, -1.0), cut=0.1)
    # emaciated ribs showing as hard facets
    for k in range(4):
        c = sh * (0.75 - k * 0.13) + pe * (0.25 + k * 0.13) + v(0, 0.2)
        cv.poly(Tp(o, s, [c + v(-0.05, -0.2), c + v(0.08, -0.2), c + v(0.04, 0.3), c + v(-0.06, 0.28)]), C['fur_d'])
    # fur slabs on the hump (jagged, 2 tones)
    for k in range(6):
        u = k / 5
        p = (sh + v(-0.1, -0.3)) * (1 - u) + (pe + v(0.3, -0.3)) * u + v(0, -0.25 * math.sin(math.pi * u))
        cv.poly(Tp(o, s, [p + v(-0.18, 0.05), p + v(0.05, -0.12), p + v(0.22, 0.35), p + v(0.05, 0.18)]), C['fur_l'] if k % 2 else C['fur_d'])
    # shelf fungus on back/hump and chest (bobbing slightly)
    t = P['t']
    for k, (u, sz) in enumerate([(0.15, 0.22), (0.3, 0.3), (0.45, 0.26), (0.6, 0.2), (0.75, 0.16)]):
        p = (sh + v(-0.1, -0.3)) * (1 - u) + (pe + v(0.3, -0.3)) * u + v(0, -0.32 * math.sin(math.pi * u) - 0.05)
        _fungus(cv, o, s, p + v(0, 0.01 * math.sin(t * 3 + k)), sz, C, ang=-0.25)
    for k, (dx, dy, sz) in enumerate([(-0.25, 0.25, 0.2), (-0.05, 0.4, 0.24), (-0.3, 0.5, 0.17), (0.05, 0.6, 0.16)]):
        _fungus(cv, o, s, sh + v(dx, dy + 0.01 * math.sin(t * 2.5 + k)), sz, C, ang=0.15)
    # hind leg near
    _wm_leg(cv, o, s, P['legs']['ln'], C['fur'], C['fur_d'])
    # fur strips (pymunk) hanging from belly and forearms
    if chains is not None:
        for k, ch in enumerate(chains):
            strip(cv, ch, 0.1 * s if k < 7 else 0.07 * s, C['fur_d'] if k % 2 else C['fur'], None, seed=k)
    # neck + head
    ne = P['neck_end']
    limb(cv, T(o, s, sh + v(-0.1, -0.05)), T(o, s, ne), 0.42 * s, 0.3 * s, C['fur'], C['fur_d'])
    _wm_head(cv, o, s, ne, P['head_ang'], P['split'], C, P)
    # near arm last (foreground)
    _wm_arm(cv, o, s, P['arms']['an'], C['fur'], C['fur_d'], C['claw'])


def _fungus(cv, o, s, p, sz, C, ang=0.0):
    pts = []
    for k in range(7):
        a = math.pi + math.pi * k / 6 + ang
        pts.append(p + v(math.cos(a) * sz, math.sin(a) * sz * 0.45))
    pts.append(p + v(sz * 0.2, sz * 0.1))
    cv.poly(Tp(o, s, pts), C['fung'])
    cv.poly(Tp(o, s, [p + v(-sz, 0.0), p + v(sz, 0.0), p + v(sz * 0.7, sz * 0.12), p + v(-sz * 0.8, sz * 0.1)]), C['fung_d'])


def _wm_arm(cv, o, s, A, col, shcol, clawc):
    sho, el, wr, paw, near = A
    limb(cv, T(o, s, sho), T(o, s, el), 0.32 * s, 0.22 * s, col, shcol)
    limb(cv, T(o, s, el), T(o, s, wr), 0.22 * s, 0.15 * s, col, shcol)
    cv.circle(*T(o, s, el), 0.22 * s, col, n=6)
    # hand + long claws reaching to the ground
    limb(cv, T(o, s, wr), T(o, s, paw + v(0.05, -0.1)), 0.16 * s, 0.14 * s, col, shcol)
    for k in range(4):
        claw(cv, T(o, s, paw + v(-0.02 * k, -0.08)), math.pi * (0.72 + 0.06 * k), 0.42 * s, 0.035 * s, clawc, curl=0.8)


def _wm_leg(cv, o, s, Lg, col, shcol):
    hp, kn, hk, ft, near = Lg
    limb(cv, T(o, s, hp), T(o, s, kn), 0.4 * s, 0.24 * s, col, shcol)
    limb(cv, T(o, s, kn), T(o, s, hk), 0.24 * s, 0.14 * s, col, shcol)
    limb(cv, T(o, s, hk), T(o, s, ft + v(-0.1, -0.05)), 0.14 * s, 0.12 * s, col, shcol)
    cv.poly(Tp(o, s, [ft + v(-0.4, 0), ft + v(0.05, 0), ft + v(0.0, -0.12), ft + v(-0.3, -0.12)]), col)


def _wm_head(cv, o, s, nb, a, split, C, P):
    """bear skull with a multi-segmented jaw: upper muzzle, two lower mandible segments that
    swing down/apart (~35 deg) and two cheek segments that flare out as she 'cries'."""
    R = lambda x, y: nb + rot(v(x, y), math.pi + a) * 1.0  # head frame: x forward (left), y down
    # mirror y because rotating by pi flips: define with explicit helper
    def H(x, y, ang=0.0, piv=(0.0, 0.0)):
        q = v(x - piv[0], y - piv[1])
        q = rot(q, ang)
        q = q + v(*piv)
        q = v(-q[0], q[1])  # face left
        return nb + rot(q, -a)
    sp = split
    a_low = math.radians(35) * sp
    a_far = math.radians(24) * sp
    a_cheek = math.radians(20) * sp
    piv = (0.25, 0.12)
    # far mandible (behind, darker)
    far = [H(0.2, 0.15, a_far, piv), H(0.95, 0.2, a_far, piv), H(1.0, 0.3, a_far, piv), H(0.3, 0.42, a_far, piv)]
    cv.poly(Tp(o, s, far), shade(C['fur_d'], 0.8))
    for k in range(3):
        x = 0.55 + k * 0.15
        cv.poly(Tp(o, s, [H(x, 0.2, a_far, piv), H(x + 0.05, 0.2, a_far, piv), H(x + 0.02, 0.2 - 0.22, a_far, piv)]), shade(C['bone'], 0.7))
    # mouth cavity
    cv.poly(Tp(o, s, [H(0.2, 0.08), H(1.0, 0.1), H(1.0, 0.16, a_low, piv), H(0.95, 0.3, a_low, piv), H(0.3, 0.3, a_low, piv)]), C['mouth'])
    # skull / cranium + ears
    skull = [H(-0.25, -0.32), H(0.25, -0.42), H(0.75, -0.25), H(1.12, -0.08), H(1.12, 0.1), H(0.6, 0.12), H(0.15, 0.14), H(-0.25, 0.2)]
    shaded(cv, Tp(o, s, skull), C['fur'], C['fur_d'], light=(-0.6, -1.0))
    cv.poly(Tp(o, s, [H(-0.12, -0.3), H(0.0, -0.58), H(0.1, -0.36)]), C['fur_d'])
    cv.poly(Tp(o, s, [H(0.08, -0.36), H(0.22, -0.6), H(0.3, -0.4)]), C['fur'])
    # bone-pale muzzle plate (skull showing through)
    cv.poly(Tp(o, s, [H(0.55, -0.2), H(1.12, -0.08), H(1.12, 0.06), H(0.6, 0.0)]), C['bone'])
    cv.poly(Tp(o, s, [H(0.6, 0.0), H(1.12, 0.06), H(1.12, 0.1), H(0.6, 0.12)]), shade(C['bone'], 0.75))
    # upper fangs
    for k in range(4):
        x = 0.5 + k * 0.17
        L = 0.3 if k in (0, 3) else 0.18
        cv.poly(Tp(o, s, [H(x, 0.08), H(x + 0.06, 0.09), H(x + 0.02, 0.09 + L)]), C['bone'])
    # near mandible segments: rear segment and front segment (multi-segmented), swing down
    seg1 = [H(0.2, 0.16, a_low * 0.8, piv), H(0.62, 0.18, a_low * 0.8, piv), H(0.6, 0.4, a_low * 0.8, piv), H(0.25, 0.42, a_low * 0.8, piv)]
    seg2 = [H(0.62, 0.18, a_low, piv), H(1.02, 0.22, a_low, piv), H(1.0, 0.34, a_low, piv), H(0.62, 0.4, a_low, piv)]
    shaded(cv, Tp(o, s, seg1), C['fur'], C['fur_d'], light=(0, -1))
    shaded(cv, Tp(o, s, seg2), C['bone'], shade(C['bone'], 0.72), light=(0, -1))
    for k in range(4):
        x = 0.4 + k * 0.17
        L = 0.32 if k == 3 else 0.17
        aa = a_low * (0.8 if x < 0.62 else 1.0)
        cv.poly(Tp(o, s, [H(x, 0.18, aa, piv), H(x + 0.06, 0.18, aa, piv), H(x + 0.03, 0.18 - L, aa, piv)]), C['bone'])
    # cheek segments flaring outward
    cheek = [H(0.05, -0.05, -a_cheek, (0.05, 0.1)), H(0.5, 0.0, -a_cheek, (0.05, 0.1)), H(0.42, 0.14, -a_cheek, (0.05, 0.1)), H(0.0, 0.2, -a_cheek, (0.05, 0.1))]
    cv.poly(Tp(o, s, cheek), C['fur_l'])
    # eye (small pale glow) + wet streak under it ('weeping')
    ep = H(0.42, -0.2)
    cv.poly(Tp(o, s, [H(0.36, -0.2), H(0.42, -0.24), H(0.5, -0.2), H(0.42, -0.17)]), C['eye'])
    cv.poly(Tp(o, s, [H(0.4, -0.17), H(0.45, -0.17), H(0.47, 0.0 + 0.1 * sp), H(0.42, 0.0 + 0.1 * sp)]), (120, 110, 100, int(150 * sp)))
    P['eye_px'] = T(o, s, ep)


# ============================================================ THE LANTERN WIDOW
LW = dict(chit=(64, 56, 52), chit_d=(38, 33, 31), chit_l=(96, 86, 78), leg=(84, 72, 62), leg_d=(52, 44, 38),
          abd=(214, 160, 60), abd_d=(150, 100, 34), abd_l=(255, 222, 120), vein=(70, 50, 30), eye=(255, 190, 60), fang=(40, 34, 32))


def widow_pose(t, desc=(0.0, 1.7), drop=2.4):
    d = ease((t - desc[0]) / desc[1])
    # silk-spring overshoot when the descent stops
    after = max(0.0, t - desc[0] - desc[1])
    bounce = 0.18 * math.exp(-after * 3.0) * math.sin(after * 9.0) if after > 0 else 0.0
    y = -drop * (1 - d) + bounce
    sway = 0.05 * math.sin(t * 1.4)
    body = v(sway, y)
    tuck = 1 - ease((t - desc[0] - desc[1] + 0.5) / 0.8)  # legs tucked while dropping, splay out to grab
    pulse = 0.6 + 0.4 * (0.5 - 0.5 * math.cos(2 * math.pi * clamp01((t - 1.2) / 1.6)))
    legs = []
    for side in (-1, 1):
        for k in range(4):
            root = body + v(side * (0.18 + 0.03 * k), 0.05 + k * 0.1 - 0.15)
            spread = [0.55, 0.3, 0.05, -0.25][k]  # angle from horizontal (front legs point up/out)
            reach = 2.7 - 0.2 * abs(k - 1.5)
            ang = spread - 0.25 * tuck + 0.06 * math.sin(t * 2.0 + k + side)
            tip = body + v(side * reach * math.cos(ang) * (1 - 0.45 * tuck), -reach * math.sin(ang) * (1 - 0.3 * tuck) + 1.0 + 0.4 * tuck)
            ankle_t = tip + v(-side * 0.15, -0.8)
            knee, ankle = ik2(root, ankle_t, 2.1, 1.9, -side)
            legs.append((root, knee, ankle, tip, side, k))
    return dict(body=body, legs=legs, pulse=pulse, tuck=tuck)


def draw_widow(cv, P, o, s, t=0.0):
    C = LW
    b = P['body']
    pulse = P['pulse']
    # silk from the ceiling to the spinnerets at the top of the abdomen
    abd_c = b + v(0, -0.95)
    cv.line([T(o, s, abd_c + v(0, -0.85)), T(o, s, abd_c + v(0.02, -9.0))], (220, 215, 200, 170), 0.018 * s)
    # far legs first (back half drawn darker)
    for (root, knee, ankle, tip, side, k) in sorted(P['legs'], key=lambda L: -L[5]):
        dark = 0.75 if k >= 2 else 1.0
        col, shc = shade(C['leg'], dark), shade(C['leg_d'], dark)
        limb(cv, T(o, s, root), T(o, s, knee), 0.085 * s, 0.07 * s, col, shc)
        limb(cv, T(o, s, knee), T(o, s, ankle), 0.07 * s, 0.05 * s, col, shc)
        limb(cv, T(o, s, ankle), T(o, s, tip), 0.05 * s, 0.015 * s, col, shc)
        for j, jp in enumerate((knee, ankle)):
            cv.circle(*T(o, s, jp), 0.09 * s, shade(C['chit_l'], dark), n=5, rot=k)
            # thorny spikes (branch-like legs)
            d = (ankle - knee) if j == 0 else (tip - ankle)
            d = d / (np.linalg.norm(d) or 1)
            nrm = v(-d[1], d[0])
            sp = jp + d * 0.3
            cv.poly(Tp(o, s, [sp, sp + d * 0.06, sp + nrm * 0.14 + d * 0.12]), col)
    # abdomen: huge translucent egg, warm yellow glow, organisms + veins inside
    rx, ry = 1.05, 1.2
    outline = ngon(abd_c, rx, ry, 18, jitter=0.03, seed=3)
    cv.poly(Tp(o, s, outline), mix(C['abd_d'], C['abd'], pulse) + (245,))
    rng = np.random.default_rng(7)
    for k in range(7):
        a = rng.uniform(0, 6.28)
        r = rng.uniform(0.15, 0.6)
        c = abd_c + v(math.cos(a) * r * rx, math.sin(a) * r * ry)
        rr = rng.uniform(0.16, 0.3) * (0.9 + 0.15 * math.sin(t * 3 + k))
        cv.poly(Tp(o, s, ngon(c, rr, rr, 8)), mix(C['abd'], C['abd_l'], pulse) + (230,))
        cv.poly(Tp(o, s, ngon(c, rr * 0.5, rr * 0.5, 6)), (255, 245, 200, int(200 * pulse)))
    # cage of dark veins / membrane facets
    for k in range(7):
        a0 = -math.pi / 2 + (k - 3) * 0.42
        pts = [abd_c + v(math.cos(a0) * rx * 0.15 * (k - 3) / 3, -ry)]
        for j in range(1, 6):
            yy = -ry + 2 * ry * j / 5
            xx = (k - 3) / 3 * rx * math.sqrt(max(0, 1 - (yy / ry) ** 2)) * 0.95
            pts.append(abd_c + v(xx + 0.05 * math.sin(j * 2 + k), yy))
        cv.line(Tp(o, s, pts), C['vein'] + (200,), 0.035 * s)
    # hard shadow facet on the abdomen's lower-right side
    shade_pts = [abd_c + v(rx * 0.95, 0), abd_c + v(rx * 0.6, ry * 0.8), abd_c + v(0, ry), abd_c + v(0.35, 0.5)]
    cv.poly(Tp(o, s, shade_pts), C['abd_d'] + (120,))
    # pedicel + cephalothorax: dark angular plates
    cv.poly(Tp(o, s, [b + v(-0.15, -0.35), b + v(0.15, -0.35), b + v(0.1, -0.15), b + v(-0.1, -0.15)]), C['chit_d'])
    ceph = [b + v(-0.42, -0.2), b + v(0, -0.32), b + v(0.42, -0.2), b + v(0.5, 0.15), b + v(0.25, 0.45), b + v(-0.25, 0.45), b + v(-0.5, 0.15)]
    shaded(cv, Tp(o, s, ceph), C['chit'], C['chit_d'], light=(-0.4, -1.0))
    cv.poly(Tp(o, s, [b + v(0, -0.32), b + v(0.12, 0.05), b + v(0, 0.3), b + v(-0.12, 0.05)]), C['chit_l'])
    # several small amber eyes (two rows)
    eyes = []
    for (ex, ey, r) in [(-0.22, 0.12, 0.05), (-0.1, 0.06, 0.06), (0.1, 0.06, 0.06), (0.22, 0.12, 0.05), (-0.17, 0.24, 0.04), (-0.06, 0.2, 0.05), (0.06, 0.2, 0.05), (0.17, 0.24, 0.04)]:
        p = b + v(ex, ey)
        cv.poly(Tp(o, s, ngon(p, r, r, 6)), C['eye'])
        eyes.append(T(o, s, p))
    # chelicerae fangs
    for side in (-1, 1):
        fb = b + v(side * 0.12, 0.42)
        cv.poly(Tp(o, s, [fb + v(-0.09, 0), fb + v(0.09, 0), fb + v(side * 0.05, 0.38), fb + v(side * 0.12, 0.42)]), C['fang'])
    P['eyes_px'] = eyes
    P['abd_px'] = T(o, s, abd_c)


# ============================================================ THE HOLLOW STAG
HS = dict(bone=(212, 204, 188), bone_d=(150, 142, 130), bone_l=(236, 230, 216), hide=(98, 78, 66), hide_d=(62, 48, 42),
          hide_l=(130, 108, 92), antler=(126, 104, 88), antler_d=(84, 68, 58), cavity=(28, 18, 16), glow=(240, 150, 40),
          eye=(255, 180, 60), tendril=(140, 136, 128))


def stag_pose(t, walk_speed=0.9, turn=(9.0, 1.0), period=1.6):
    x = -walk_speed * t
    bob = 0.04 * math.sin(4 * math.pi * t / period) * (walk_speed / 0.9 if walk_speed else 0)
    breath = math.sin(t * 2 * math.pi / 2.4)
    chest = v(-0.75 + x, -2.55 + bob)
    hip = v(0.85 + x, -2.65 + bob * 0.6)
    ts, td = turn
    tr = ease_io((t - ts) / td)
    neck = fk_chain(chest + v(-0.1, -0.2), math.radians(-120), [0.6, 0.55], [0.0 + 0.05 * math.sin(t * 2 * math.pi / period), 0.12])
    head_base = neck[-1]
    head_ang = math.radians(55) - math.radians(12) * tr + 0.04 * math.sin(t * 2 * math.pi / period)
    stride = 0.75 if walk_speed else 0.0
    legs = {}
    # 4-beat walk: LH 0, LF .25, RH .5, RF .75 ; hind legs reverse-jointed (hock points back)
    for name, anchor, ph, front, near in [('fn', chest + v(0.05, 0.25), 0.25, True, True), ('ff', chest + v(0.3, 0.2), 0.75, True, False),
                                          ('hn', hip + v(-0.05, 0.2), 0.0, False, True), ('hf', hip + v(0.2, 0.15), 0.5, False, False)]:
        rest = v(anchor[0] + (0.0 if front else 0.1), 0.0)
        off = gait_foot(t, period, ph, stride, 0.3, duty=0.62) if walk_speed else v(0, 0)
        hoof = rest + off
        if front:
            # carpal joint flexes back when the leg lifts
            lift = max(0.0, -off[1]) / 0.3
            knee_t = hoof + v(0.08 + 0.4 * lift, -0.95 + 0.25 * lift)
            el, kn = ik2(anchor, knee_t, 0.85, 0.85, -1)
            legs[name] = (anchor, el, kn, hoof, near, front)
        else:
            hock_t = hoof + v(0.38, -1.1)  # high backward hock: the reverse joint
            st, hk = ik2(anchor, hock_t, 0.85, 1.0, 1)
            legs[name] = (anchor, st, hk, hoof, near, front)
    return dict(chest=chest, hip=hip, neck=neck, head_base=head_base, head_ang=head_ang, turn=tr, legs=legs, breath=breath, t=t)


def stag_strip_anchors(t, o, s, **kw):
    P = stag_pose(t, **kw)
    ch, hp = P['chest'], P['hip']
    pts = []
    for k in range(8):
        u = k / 7
        p = (ch + v(-0.15, -0.45)) * (1 - u) + (hp + v(0.25, -0.35)) * u + v(0, -0.08 * math.sin(math.pi * u))
        pts.append(T(o, s, p))
    for k in range(3):
        pts.append(T(o, s, P['neck'][1] * (1 - k / 3) + P['neck'][0] * (k / 3) + v(0.1, 0)))
    return pts


def _antler(cv, o, s, base, ang, L, depth, w, col, shcol, seed):
    rng = np.random.default_rng(seed)
    end = base + L * v(math.cos(ang), math.sin(ang))
    # twist: slight kink in the middle
    mid = (base + end) / 2 + rng.uniform(-0.06, 0.06) * v(-math.sin(ang), math.cos(ang))
    limb(cv, T(o, s, base), T(o, s, mid), w * s, w * 0.85 * s, col, shcol)
    limb(cv, T(o, s, mid), T(o, s, end), w * 0.85 * s, w * 0.6 * s, col, shcol)
    if depth > 0:
        nb = 2 if depth > 1 else 1
        for k in range(nb):
            f = 0.45 + 0.35 * k
            p = base + (end - base) * f
            da = rng.uniform(0.45, 0.8) * (1 if (k + seed) % 2 else -1)
            _antler(cv, o, s, p, ang + da, L * rng.uniform(0.45, 0.6), depth - 1, w * 0.65, col, shcol, seed * 3 + k + 1)
        _antler(cv, o, s, end, ang + rng.uniform(-0.3, 0.3), L * 0.55, depth - 1, w * 0.6, col, shcol, seed * 7 + 5)


def stag_head(cv, o, s, hb, a, turn, C, P, flare=0.0, antlers=True):
    """bare elongated deer skull, antlers, amber eyes; turn 0..1 rotates it toward camera
    (snout foreshortens, the far eye socket appears)."""
    fs = 1 - 0.45 * turn  # foreshortening of the snout
    K = 1.55
    def H(x, y):
        return hb + rot(v(-x * K * (fs if x > 0.25 else 1.0), y * K), -a)
    if antlers:
        for side, dark in ((1, 0.7), (-1, 1.0)):
            base = H(0.05, -0.22 + 0.04 * side) + v(0.05 * turn * side, 0)
            ang = math.radians(-95 - 25 * side) + (a - math.radians(55)) * 0.6 + turn * 0.25 * side
            _antler(cv, o, s, base, ang, 1.35, 3, 0.12, shade(C['antler'], dark), shade(C['antler_d'], dark), seed=4 if side > 0 else 9)
    # ears (torn)
    cv.poly(Tp(o, s, [H(0.0, -0.15), H(-0.35, -0.4), H(-0.1, -0.08)]), C['hide_d'])
    skull = [H(-0.1, -0.2), H(0.2, -0.28), H(0.55, -0.15), H(1.05, 0.02), H(1.12, 0.12), H(1.0, 0.2), H(0.55, 0.2), H(0.1, 0.2), H(-0.12, 0.05)]
    w = 1 + 0.6 * turn
    if turn > 0:
        c = np.mean([np.array(p) for p in skull], 0)
        skull = [tuple(c + (np.array(p) - c) * v(1, w)) for p in skull]
    shaded(cv, Tp(o, s, skull), C['bone'], C['bone_d'], light=(-0.3, -1.0))
    # nasal ridge lit sliver + cheek facet
    cv.poly(Tp(o, s, [H(0.2, -0.26), H(0.55, -0.14), H(1.0, 0.02), H(0.55, -0.08)]), C['bone_l'])
    cv.poly(Tp(o, s, [H(0.35, 0.05), H(0.75, 0.08), H(0.6, 0.18), H(0.3, 0.18)]), C['bone_d'])
    # nasal cavity + teeth
    cv.poly(Tp(o, s, [H(0.85, 0.0), H(1.02, 0.05), H(0.92, 0.09)]), C['cavity'])
    for k in range(5):
        x = 0.55 + k * 0.1
        cv.poly(Tp(o, s, [H(x, 0.18), H(x + 0.05, 0.18), H(x + 0.025, 0.27)]), C['bone_l'])
    cv.poly(Tp(o, s, [H(0.5, 0.2), H(1.0, 0.2), H(0.95, 0.24), H(0.5, 0.26)]), C['cavity'])
    # eye sockets: dark hollow with an amber eye
    eyes = []
    for k, (ex, ey) in enumerate([(0.32, -0.06)] + ([(0.42, -0.02)] if turn > 0.25 else [])):
        q = H(ex, ey) + (v(0.12 * s / s, 0) * turn if k == 1 else v(0, 0))
        cv.poly(Tp(o, s, ngon(q, 0.15, 0.11, 6, rot0=a)), C['cavity'])
        cv.poly(Tp(o, s, ngon(q, 0.055 + 0.025 * flare, 0.055 + 0.025 * flare, 6)), C['eye'])
        eyes.append(T(o, s, q))
    P['eyes_px'] = eyes


def draw_stag(cv, P, o, s, chains=None, dark=1.0, flare=0.0):
    C = {k: shade(c, dark) for k, c in HS.items()}
    C['eye'], C['glow'] = HS['eye'], HS['glow']
    ch, hp = P['chest'], P['hip']
    t = P['t']
    # far legs
    for k in ('ff', 'hf'):
        _hs_leg(cv, o, s, P['legs'][k], shade(C['hide_d'], 0.8), shade(C['hide_d'], 0.6), shade(C['bone_d'], 0.7))
    # hollow ribcage: dark cavity with amber glow inside, pale rib bars
    b = 1 + 0.03 * P['breath']
    cav = [ch + v(-0.2, -0.4), hp + v(-0.1, -0.4), hp + v(0.0, 0.35) * b, ch + v(0.25, 0.6) * b, ch + v(-0.2, 0.4)]
    cv.poly(Tp(o, s, cav), C['cavity'])
    gl = 0.75 + 0.25 * math.sin(t * 2.4)
    inner = [ch + v(0.05, -0.15), hp + v(-0.3, -0.15), hp + v(-0.25, 0.15), ch + v(0.25, 0.3)]
    cv.poly(Tp(o, s, inner), mix(C['cavity'], C['glow'], 0.55 * gl))
    cv.poly(Tp(o, s, ngon((ch + hp) / 2 + v(-0.1, 0.05), 0.2, 0.14, 7)), mix(C['glow'], (255, 230, 150), 0.4 * gl))
    for k in range(6):
        u = 0.08 + k * 0.15
        top = ch * (1 - u) + hp * u + v(0, -0.38)
        cv.line(Tp(o, s, [top, top + v(-0.08, 0.3), top + v(0.0, 0.62), top + v(0.14, 0.8 - 0.06 * k)]), C['bone'], 0.07 * s)
    # spine + back hide (upper body mass)
    back = [ch + v(-0.45, -0.25), ch + v(-0.2, -0.55), hp + v(0.0, -0.5), hp + v(0.45, -0.3), hp + v(0.5, 0.05), hp + v(0.15, -0.15),
            ch + v(0.2, -0.25), ch + v(-0.35, 0.1)]
    shaded(cv, Tp(o, s, back), C['hide'], C['hide_d'], light=(-0.4, -1.0))
    # chest / shoulder hide slab
    cv.poly(Tp(o, s, [ch + v(-0.45, -0.25), ch + v(-0.1, -0.3), ch + v(0.05, 0.45), ch + v(-0.3, 0.5)]), C['hide_l'])
    # fibrous tendrils rising off the back (secondary wiggle)
    for k in range(5):
        u = 0.15 + k * 0.17
        p = ch * (1 - u) + hp * u + v(0, -0.55)
        pts = [p]
        for j in range(5):
            pts.append(pts[-1] + v(0.12 + 0.03 * math.sin(t * 2 + k + j), -0.16 + 0.05 * math.sin(t * 1.7 + j * 1.3 + k)))
        cv.line(Tp(o, s, pts), C['tendril'] + (220,), 0.025 * s)
    # torn hide strips (pymunk)
    if chains is not None:
        for k, chn in enumerate(chains):
            strip(cv, chn, 0.09 * s, C['hide'] if k % 2 else C['hide_d'], None, seed=k + 3)
    # near legs
    for k in ('fn', 'hn'):
        _hs_leg(cv, o, s, P['legs'][k], C['hide'], C['hide_d'], C['bone_d'])
    # neck (fibrous) + head
    nk = P['neck']
    limb(cv, T(o, s, ch + v(-0.25, -0.15)), T(o, s, nk[1]), 0.3 * s, 0.2 * s, C['hide'], C['hide_d'])
    limb(cv, T(o, s, nk[1]), T(o, s, nk[2]), 0.2 * s, 0.15 * s, C['hide_d'], None)
    stag_head(cv, o, s, nk[2], P['head_ang'], P['turn'], C, P, flare)
    P['glow_px'] = T(o, s, (ch + hp) / 2 + v(-0.1, 0.05))


def _hs_leg(cv, o, s, Lg, col, shcol, hoofc):
    anchor, j1, j2, hoof, near, front = Lg
    limb(cv, T(o, s, anchor), T(o, s, j1), 0.17 * s, 0.09 * s, col, shcol)
    limb(cv, T(o, s, j1), T(o, s, j2), 0.08 * s, 0.06 * s, col, shcol)
    limb(cv, T(o, s, j2), T(o, s, hoof + v(0, -0.08)), 0.06 * s, 0.045 * s, col, shcol)
    cv.circle(*T(o, s, j2), 0.075 * s, shade(col, 1.15), n=6)
    cv.poly(Tp(o, s, [hoof + v(-0.08, -0.1), hoof + v(0.05, -0.1), hoof + v(0.06, 0), hoof + v(-0.12, 0)]), hoofc)

"""Every shot of the AFTERFALL trailer. Each shot is fn(t, dur) -> uint8 HxWx3 frame."""
import math
import numpy as np
from engine import *
from people import face, figure, hand, limb, ngon
from env import *
import puppets as P
TAU = 2 * math.pi

_cache = {}


def cached(key, fn):
    if key not in _cache:
        _cache[key] = fn()
    return _cache[key]


def fade(t, dur, fi=0.25, fo=0.25):
    a = 1.0
    if fi > 0:
        a = min(a, clamp01(t / fi))
    if fo > 0:
        a = min(a, clamp01((dur - t) / fo))
    return a


def name_tag(cv, text, t, t0=0.5, x=70, y=640, seed=11):
    """small hand-lettered creature name, lower-left, with a red slash tick"""
    spr = cached(('tag', text), lambda: letter_sprite(text, 'marker', 34, BONE2, seed=seed, jitter=0.7))
    a = ramp(t, t0, t0 + 0.6)
    if a <= 0:
        return
    cam = cv.cam
    cv.cam = Camera(1, 1)
    cv.poly([(x - 6, y + 10), (x + 46, y - 4), (x + 50, y + 2), (x - 2, y + 16)], RED2, a)
    cv.sprite(spr, aff(x + 2, y - spr.shape[0] - 2, 0, 1.0), alpha=a)
    cv.cam = cam


# ------------------------------------------------------------------ cards
def card_frame(t, dur, lines, size=78, fi=0.45, fo=0.35, seed=1, slash=False, col=BONE2, z1=1.06, lead=1.25):
    cv = Canvas(Camera(1.0, z1, dur=dur), bg=INK)
    sprs = [cached(('card', l, size, seed + i), lambda l=l, i=i: letter_sprite(l, 'marker', size, col, seed=seed + i)) for i, l in enumerate(lines)]
    tot = sum(s.shape[0] for s in sprs) + (len(sprs) - 1) * size * (lead - 1)
    y = 360 - tot / 2
    for s in sprs:
        sc = min(1.0, 1100 / s.shape[1])
        cv.sprite(s, aff(640 - s.shape[1] * sc / 2, y, 0, sc))
        y += s.shape[0] * sc + size * (lead - 1)
    if slash:
        cv.poly([(470, y + 10), (820, y - 4), (826, y + 6), (474, y + 20)], RED2)
    a = fade(t, dur, fi, fo)
    return cv.finish(vignette=0.5, grain=GR(seed), exposure=a)


_GR = {}


def GR(seed):
    if seed not in _GR:
        _GR[seed] = Grain(seed)
    return _GR[seed]


def s_card1(t, dur):
    if t < 1.0:
        cv = Canvas(bg=BLACK)
        return cv.finish(vignette=0, grain=GR(1), exposure=1)
    return card_frame(t - 1.0, dur - 1.0, ['NOBODY SAW', 'IT COMING'], 84, fi=0.7, fo=0.45, seed=1)


def s_card2(t, dur):
    return card_frame(t, dur, ['NOBODY CAN STOP IT'], 80, fi=0.25, fo=0.25, seed=21)


def s_card3(t, dur):
    return card_frame(t, dur, ['HOW WILL YOU', 'SPEND THE END?'], 80, fi=0.3, fo=0.35, seed=31)


def s_card4(t, dur):
    h = dur / 2
    if t < h:
        return card_frame(t, h, ["THE WORLD DIDN'T END"], 76, fi=0.25, fo=0.15, seed=41)
    return card_frame(t - h, h, ['IT CHANGED'], 110, fi=0.12, fo=0.3, seed=43, slash=True)


# ------------------------------------------------------------------ space
def s_space(t, dur):
    """a large burning meteor in the foreground, its trail aimed at a small Earth; slow push-in"""
    cam = Camera(1.0, 1.12, focus=(600, 380), drift=(-12, 6), dur=dur)
    cv = Canvas(cam.at(t), bg=hexc('#0b1019'))
    cv.bands([hexc('#0b1019'), hexc('#0f1522'), hexc('#131b2b'), hexc('#172234'), hexc('#1a263a')], -200, 920, 0.03)
    # flat nebula slabs (2 tones) for depth
    for pts, col, al in (([(-200, 520), (500, 300), (1500, 120), (1500, 300), (600, 470), (-200, 700)], hexc('#2a3a58'), 0.35),
                         ([(-200, 600), (400, 420), (1500, 260), (1500, 330), (500, 500), (-200, 680)], hexc('#3a4a6a'), 0.25),
                         ([(700, -200), (1100, 100), (1500, 160), (1500, -200)], hexc('#3a2a3a'), 0.3)):
        cv.poly(pts, col, al, 0.04)
    stars(cv, 3, 420, 0.05, k=1.2)
    earth(cv, 300, 520, 105, depth=0.4)
    u = t / dur
    mx, my = 930 - 110 * u, 240 + 70 * u
    ang = math.degrees(math.atan2(520 - my, 300 - mx))
    cv.glow(mx, my, 220, hexc('#ff6a30'), 0.1, 0.85, target='img')
    meteor(cv, mx, my, 92, ang=ang, t=t, depth=0.85, seed=4, tail=1.25, jag=0.12, hotbias=0.05, heat=0.6)
    ash(cv, t, 4, 40, hexc('#ffb070'), 0.85, fall=-30, k=0.5, size=(1.0, 2.4), area=(mx - 50, my - 300, mx + 500, my + 60))
    return cv.finish(grade=hexc('#3a4a68'), grade_k=0.2, vignette=0.55, grain=GR(2), exposure=fade(t, dur, 0.5, 0))


# ------------------------------------------------------------------ CRT warning
def screen_sprite():
    w, h = 400, 300
    cv = Canvas(Camera(1, 1), bg=hexc('#10202c'))
    cv.img = np.zeros((h, w, 3), np.float32) + hexc('#14303f')
    return None


def s_crt(t, dur):
    cam = Camera(1.0, 1.10, focus=(700, 330), drift=(-6, 0), dur=dur)
    cv = Canvas(cam.at(t), bg=hexc('#0b0f16'))
    # room: back wall planes + floor
    cv.rect(-200, -200, 1500, 520, hexc('#18202b'), depth=0.85)
    cv.poly([(-200, 520), (1500, 520), (1500, 900), (-200, 900)], hexc('#11151c'), 1, 0.85)
    cv.poly([(-200, -200), (180, -200), (240, 520), (-200, 520)], hexc('#141b24'), 1, 0.85)   # side wall
    # framed picture + window with red glow outside
    cv.rect(260, 120, 420, 260, hexc('#0f141a'), depth=0.85)
    cv.rect(1080, 60, 1300, 330, hexc('#3a1515'), depth=0.85)
    cv.rect(1086, 66, 1186, 324, hexc('#5a1d17'), depth=0.85)
    cv.rect(1192, 66, 1294, 324, hexc('#4a1914'), depth=0.85)
    # cabinet + CRT
    cv.poly([(470, 470), (950, 470), (950, 640), (470, 640)], hexc('#241b17'), 1, 0.95)
    cv.poly([(470, 470), (950, 470), (930, 485), (490, 485)], hexc('#3a2c25'), 1, 0.95)
    cv.poly([(800, 485), (950, 470), (950, 640), (800, 640)], hexc('#1a1310'), 1, 0.95)
    cv.poly([(520, 170), (900, 170), (910, 470), (510, 470)], hexc('#2b2b2e'), 1, 0.95)
    cv.poly([(840, 170), (900, 170), (910, 470), (850, 470)], hexc('#1c1c1f'), 1, 0.95)
    sx0, sy0, sx1, sy1 = 550, 200, 830, 430
    flick = 1.0 - 0.08 * (math.sin(t * 37) > 0.7)
    cv.poly([(sx0, sy0), (sx1, sy0), (sx1 + 6, sy1), (sx0 - 6, sy1)], hexc('#1c4256') * flick, 1, 0.95)
    # screen content: meteor icon + diegetic text
    cv.poly([(sx0, sy0), (sx1, sy0), (sx1, sy0 + 34), (sx0, sy0 + 34)], RED2 * flick, 1, 0.95)
    s1 = cached('crt1', lambda: letter_sprite('EMERGENCY BROADCAST', 'bebas', 26, BONE2, jitter=0, rough=False))
    s2 = cached('crt2', lambda: letter_sprite('IMPACT IN', 'bebas', 40, BONE2, jitter=0, rough=False))
    s3 = cached('crt3', lambda: letter_sprite('6 HOURS', 'bebas', 74, hexc('#f3e6c8'), jitter=0, rough=False))
    s4 = cached('crt4', lambda: letter_sprite('05:59:58', 'elite', 24, AMBER, jitter=0, rough=False))
    s5 = cached('crt5', lambda: letter_sprite('05:59:57', 'elite', 24, AMBER, jitter=0, rough=False))
    s6 = cached('crt6', lambda: letter_sprite('05:59:56', 'elite', 24, AMBER, jitter=0, rough=False))
    cv.sprite(s1, aff(sx0 + 14, sy0 + 6), 0.95)
    cv.sprite(s2, aff(sx0 + 120, sy0 + 58), 0.95)
    cv.sprite(s3, aff(sx0 + 116, sy0 + 100), 0.95)
    tick = [s4, s5, s6][min(2, int(t / 1.4))]
    cv.sprite(tick, aff(sx0 + 122, sy0 + 186), 0.95)
    # meteor icon on screen
    meteor(cv, sx0 + 62, sy0 + 120, 16, ang=135, t=t, depth=0.95, tail=0.7, heat=0.9)
    # scanlines
    for yy in range(sy0, sy1, 6):
        cv.poly([(sx0, yy), (sx1, yy), (sx1, yy + 2), (sx0, yy + 2)], BLACK, 0.22, 0.95)
    # screen bloom + light cone into the room
    cv.glow(690, 315, 160, hexc('#3f7f9f'), 0.32 * flick, 0.95)
    cv.cone((690, 320), (60, 760), (1300, 760), hexc('#7fb6d0'), 0.07, 0.95)
    # foreground: silhouette of a watcher (back of head + shoulders), lit rim
    M = aff(300, 560, -3, 1.0)
    cv.poly([(-260, 400), (-230, 120), (-120, 60), (120, 60), (230, 120), (260, 400)], hexc('#07090c'), 1, 1.0, M)
    cv.poly(ngon(0, -40, 92, 112, 9, 0.2), hexc('#07090c'), 1, 1.0, M)
    cv.poly([(60, -130), (92, -40), (78, 40), (66, -40)], hexc('#2f5c70'), 0.6, 1.0, M)
    return cv.finish(grade=hexc('#3a5468'), grade_k=0.35, vignette=0.6, grain=GR(3))


# ------------------------------------------------------------------ panic montage (red grade)
RSKY = [hexc('#2a0d0f'), hexc('#3d1213'), hexc('#561a16'), hexc('#71251a'), hexc('#8a3620')]


def runner_pose(ph, amp=1.0):
    s = math.sin(ph)
    c = math.sin(ph + math.pi)
    return dict(lean=10 * amp, thighL=-38 * s * amp, shinL=35 + 30 * max(0, -s), thighR=-38 * c * amp, shinR=35 + 30 * max(0, -c),
                armL=40 * s * amp, foreL=-70, armR=40 * c * amp, foreR=-70, neck=-5)


def s_street(t, dur):
    cam = Camera(1.0, 1.1, focus=(640, 340), drift=(10, 0), dur=dur)
    cv = Canvas(cam.at(t), bg=RSKY[0])
    cv.bands(RSKY, -150, 420, 0.1)
    meteor(cv, 860, 120, 30, ang=150, t=t, depth=0.1, tail=1.4)
    skyline(cv, 430, 11, hexc('#1a0c0e'), 0.3, 140, 330, win=AMBER, win_k=0.5)
    # street in one-point perspective
    vx, vy = 640, 400
    cv.poly([(-300, 900), (vx - 40, vy), (vx + 40, vy), (1580, 900)], hexc('#1c1214'), 1, 0.7)
    cv.poly([(-300, 900), (vx - 40, vy), (vx - 90, vy), (-600, 900)], hexc('#151012'), 1, 0.7)
    for i in range(6):
        u0, u1 = 0.1 + i * 0.16, 0.16 + i * 0.16
        cv.poly([(vx + (640 - vx) * u0 - 4 * u0, vy + 500 * u0), (vx + 6 * u0, vy + 500 * u0), (vx + 10 * u1, vy + 500 * u1), (vx - 10 * u1, vy + 500 * u1)], hexc('#5a3a2a'), 0.5, 0.7)
    # buildings framing both sides
    cv.poly([(-200, -200), (380, 150), (380, 480), (-200, 900)], hexc('#120a0c'), 1, 0.75)
    cv.poly([(1480, -200), (900, 150), (900, 480), (1480, 900)], hexc('#150b0d'), 1, 0.75)
    for k in range(5):
        y = 180 + k * 70
        cv.poly([(250 - k * 2, y), (330, y + 18), (330, y + 48), (250 - k * 2, y + 36)], AMBER, 0.25 if k % 2 else 0.5, 0.75)
    cv.poly([(1010, 200), (950, 215), (950, 250), (1010, 240)], AMBER, 0.45, 0.75)
    # abandoned car
    cv.poly([(820, 520), (1000, 520), (1030, 560), (1030, 600), (790, 600), (790, 560)], hexc('#0c0809'), 1, 0.8)
    cv.poly([(850, 492), (960, 492), (990, 522), (830, 522)], hexc('#0c0809'), 1, 0.8)
    cv.poly([(990, 545), (1030, 548), (1030, 565)], RED2, 0.7, 0.8)
    # runners: silhouettes with flat cast shadows toward camera
    sil = hexc('#0a0607')
    for i, (x0, y0, h, sp, ph) in enumerate([(-120, 640, 230, 260, 0), (150, 560, 150, 210, 1.3), (430, 520, 110, 170, 2.2),
                                            (-260, 600, 190, 240, 0.7), (720, 500, 80, 120, 2.9), (980, 620, 210, -230, 1.8)]):
        x = x0 + sp * t
        flip = -1 if sp < 0 else 1
        pose = runner_pose(t * 11 + ph)
        cv.poly([(x - 30, y0 + 4), (x + 30, y0 + 4), (x + 120 * flip, y0 + 60), (x + 20 * flip, y0 + 70)], BLACK, 0.4, 1.0)
        figure(cv, aff(x, y0 - h * 0.47, 0, 1) @ aff(0, 0, 0, flip, 1), pose, h=h, sil=sil)
    cv.glow(860, 120, 300, RED, 0.15, 0.1)
    return cv.finish(grade=hexc('#8a2a1e'), grade_k=0.45, vignette=0.6, grain=GR(5))


def s_rooftop(t, dur):
    cam = Camera(1.0, 1.1, focus=(640, 300), drift=(-8, 0), dur=dur)
    cv = Canvas(cam.at(t), bg=RSKY[1])
    cv.bands(RSKY[1:], -150, 520, 0.1)
    meteor(cv, 1060, 110, 34, ang=150, t=t, depth=0.1, tail=1.5)
    skyline(cv, 560, 12, hexc('#1c0c0e'), 0.25, 80, 260, win=AMBER, win_k=0.6)
    cv.rect(-200, 560, 1500, 900, hexc('#120a0b'), depth=0.5)
    # rooftop parapet + water tank silhouette
    cv.poly([(-200, 600), (1500, 600), (1500, 900), (-200, 900)], hexc('#0d0809'), 1, 0.8)
    cv.poly([(80, 300), (230, 300), (240, 600), (70, 600)], hexc('#0c0708'), 1, 0.7)
    cv.poly([(60, 300), (155, 250), (250, 300)], hexc('#0c0708'), 1, 0.7)
    # couple: man left facing right, woman right facing left; she leans in (one action)
    lean = ramp(t, 0.5, 2.0)
    coatm, coatf = hexc('#2b3038'), hexc('#4a2f2b')
    # man body
    Mm = aff(470, 455)
    cv.poly([(-150, 400), (-135, 20), (-60, -40), (60, -45), (120, 0), (150, 400)], coatm, 1, 1.0, Mm)
    cv.poly([(40, -45), (120, 0), (150, 400), (70, 400)], shade(coatm, 1.25), 1, 1.0, Mm)
    cv.poly([(-30, -45), (30, -45), (24, -110), (-24, -110)], SKIN2, 1, 1.0, Mm)
    face(cv, Mm @ aff(10, -190, 4, 190), dict(sex='m', yaw=0.45, light=1, eye_open=1.25, brow_in=0.8, brow=0.3, look=(0.6, -0.7), mouth=0.12, hair=hexc('#1f1714')), 1.0)
    # woman body + head lean toward his chest
    Mw = aff(700 - 40 * lean, 485 + 10 * lean, -10 * lean)
    cv.poly([(-120, 400), (-110, 10), (-50, -40), (50, -40), (110, 10), (130, 400)], coatf, 1, 1.0, Mw)
    cv.poly([(-120, 400), (-110, 10), (-50, -40), (-30, 400)], shade(coatf, 1.2), 1, 1.0, Mw)
    cv.poly([(-24, -40), (24, -40), (20, -100), (-20, -100)], SKIN, 1, 1.0, Mw)
    face(cv, Mw @ aff(-8, -175, -6, 172), dict(sex='f', yaw=-0.55, light=1, eye_open=1.0 - 0.85 * lean, brow_in=0.6 + 0.3 * lean, mouth=0.05,
                                                hair=hexc('#3a2016')), 1.0)
    # his arm around her back (drawn over her)
    limb(cv, Mm, 100, -10, -95 + 10 * lean, 210, 58, 48, coatm, shade(coatm, 0.7), 1.0)
    hand(cv, Mm @ aff(318 - 40 * lean, 10 + 8 * lean, 110, 48), curl=0.5, depth=1.0)
    # rim light from the meteor + light cone
    cv.cone((1060, 110), (300, 700), (900, 700), hexc('#ff8a50'), 0.06, 0.6)
    return cv.finish(grade=hexc('#9a3020'), grade_k=0.4, vignette=0.6, grain=GR(6))


def s_looter(t, dur):
    cam = Camera(1.0, 1.08, focus=(600, 380), drift=(0, 0), dur=dur)
    cv = Canvas(cam.at(t), bg=hexc('#140b0c'))
    # shopfront wall, sign with text, display window
    cv.rect(-200, -200, 1500, 900, hexc('#1e1314'), depth=0.9)
    cv.rect(300, 120, 1180, 200, hexc('#2c1a18'), depth=0.9)
    sg = cached('sign', lambda: letter_sprite('ELECTRONICS', 'bebas', 64, hexc('#b89a6a'), jitter=0.2, rough=True))
    cv.sprite(sg, aff(740 - sg.shape[1] / 2, 128), 0.9)
    w0 = 0.30                     # wind-up start
    smash = w0 + 10 / 30          # 6 frames back, 4 frames swing
    broke = t > smash
    cv.rect(360, 230, 1120, 600, hexc('#0b0a0d'), depth=0.9)
    # goods inside: TVs boxes
    for i, x in enumerate((420, 600, 800, 960)):
        cv.rect(x, 430, x + 130, 560, hexc('#2a2a2e'), depth=0.9)
        cv.rect(x + 12, 442, x + 118, 520, hexc('#1a3442'), depth=0.9)
    if not broke:
        cv.poly([(360, 230), (1120, 230), (1120, 600), (360, 600)], hexc('#6b8fa0'), 0.16, 0.9)
        cv.poly([(500, 230), (620, 230), (420, 600), (360, 600)], hexc('#cfe0e8'), 0.08, 0.9)
    else:
        # jagged remains of the pane
        cv.poly([(360, 230), (520, 230), (430, 330), (360, 420)], hexc('#8fb0c0'), 0.2, 0.9)
        cv.poly([(1120, 600), (980, 600), (1060, 500), (1120, 380)], hexc('#8fb0c0'), 0.2, 0.9)
    cv.rect(340, 600, 1140, 640, hexc('#2a1b19'), depth=0.9)
    # alarm light (red danger)
    al = 0.5 + 0.5 * (math.sin(t * 12) > 0) if broke else 0.0
    cv.rect(1180, 90, 1220, 120, RED2 * (0.4 + 0.6 * al), depth=0.9)
    cv.glow(1200, 105, 70, RED2, 0.5 * al, 0.9)
    # looter: hooded figure swinging a crowbar into the glass
    wind = ramp(t, w0, w0 + 6 / 30)                         # arm back 25 deg
    sw = lin(t, w0 + 6 / 30, smash) ** 1.6                   # fast 4-frame swing
    fol = ramp(t, smash, smash + 6 / 30)                     # 6-frame follow-through
    settle = ramp(t, smash + 6 / 30, smash + 0.6)
    armR = -140 - 25 * wind + 135 * sw + 22 * fol - 10 * settle
    pose = dict(lean=-8 - 6 * wind + 20 * sw + 6 * fol - 4 * settle, thighL=-20, shinL=15, thighR=25, shinR=5, armL=30, foreL=-40,
                armR=armR, foreR=-20 - 15 * wind + 45 * sw, neck=-6)
    col = dict(coat=hexc('#22252b'), pants=hexc('#1a1c22'), hair=hexc('#111317'), skin=SKIN2)

    def bar(T):
        pass
    T, hnd = figure(cv, aff(250, 470, 0, 1), pose, h=420, cols=col, light=1)
    # crowbar from the hand
    a = math.radians(armR + pose['foreR'] + pose['lean'])
    hx, hy = apply(cam.matrix(1.0), [hnd])[0]
    # draw in world space: transform hand point back through figure transform
    hw = apply(aff(250, 470) @ about(0, 0, pose['lean']), [hnd])[0]
    bx, by = hw[0] - math.sin(a) * 150, hw[1] + math.cos(a) * 150
    cv.poly([(hw[0] - 4, hw[1]), (hw[0] + 4, hw[1]), (bx + 4, by), (bx - 4, by)], hexc('#5b5f66'), 1, 1.0)
    shards(cv, t - smash, (560, 360), 7, n=60, depth=0.95)
    cv.glow(560, 360, 80, hexc('#cfe8f0'), 0.6 * math.exp(-max(0, t - smash) * 6) * (t > smash), 0.95)
    # light: street lamp cone from upper-left
    cv.cone((120, -40), (100, 700), (700, 700), hexc('#ffb070'), 0.07, 0.9)
    return cv.finish(grade=hexc('#8a2a1e'), grade_k=0.4, vignette=0.6, grain=GR(7))


def s_loot_run(t, dur):
    """looter running at camera-left with a boxed TV under his arm, alarm red behind"""
    cam = Camera(1.0, 1.08, focus=(640, 360), drift=(-10, 0), dur=dur)
    cv = Canvas(cam.at(t), bg=RSKY[1])
    cv.bands(RSKY, -150, 460, 0.1)
    skyline(cv, 470, 21, hexc('#1a0c0e'), 0.3, 100, 300)
    cv.rect(-300, 470, 1600, 900, hexc('#170d0e'), depth=0.6)
    x = 1050 - 420 * (t / dur)
    pose = runner_pose(t * 12, 1.0)
    pose['armR'] = 25; pose['foreR'] = -95
    col = dict(coat=hexc('#22252b'), pants=hexc('#1a1c22'), hair=hexc('#111317'), skin=SKIN2)

    def box(T):
        cv.poly([(-40, -2.1 * 52), (75, -2.1 * 52), (85, -0.6 * 52), (-30, -0.4 * 52)], hexc('#6a5a44'), 1, 1.0, T)
        cv.poly([(30, -2.1 * 52), (75, -2.1 * 52), (85, -0.6 * 52), (40, -0.5 * 52)], hexc('#4f4232'), 1, 1.0, T)
        cv.poly([(-25, -1.8 * 52), (20, -1.8 * 52), (20, -1.45 * 52), (-25, -1.45 * 52)], BONE, 0.8, 1.0, T)
    cv.poly([(x - 40, 650), (x + 40, 650), (x + 150, 690), (x + 30, 700)], BLACK, 0.4, 1.0)
    figure(cv, aff(x, 650 - 420 * 0.47) @ aff(0, 0, 0, -1, 1), pose, h=420, cols=col, light=-1, carry=box)
    cv.glow(1250, 300, 220, RED2, 0.35 * (0.5 + 0.5 * (math.sin(t * 12) > 0)), 0.5)
    return cv.finish(grade=hexc('#8a2a1e'), grade_k=0.4, vignette=0.6, grain=GR(8))


def s_scavenger(t, dur):
    cam = Camera(1.0, 1.08, focus=(640, 400), drift=(6, 0), dur=dur)
    cv = Canvas(cam.at(t), bg=hexc('#0d0a0b'))
    # store aisle: shelves with tins in 1-point perspective
    cv.rect(-200, -200, 1500, 900, hexc('#141012'), depth=0.9)
    for row, y in enumerate((150, 290, 430)):
        cv.poly([(-100, y + 100), (1400, y + 100), (1400, y + 118), (-100, y + 118)], hexc('#2a2224'), 1, 0.9)
        r = np.random.default_rng(row)
        x = -80
        while x < 1380:
            w = r.uniform(30, 38)
            if r.random() > 0.35:
                hgt = r.uniform(40, 52)
                c = [hexc('#6a5a4a'), hexc('#5a3a32'), hexc('#4a5258'), hexc('#7a6a4a')][int(r.integers(0, 4))]
                yb = y + 100
                cv.rect(x, yb - hgt, x + w, yb, c, depth=0.9)
                cv.rect(x, yb - hgt * 0.75, x + w, yb - hgt * 0.3, shade(c, 1.45), depth=0.9)
                cv.rect(x + w * 0.68, yb - hgt, x + w, yb, shade(c, 0.6), depth=0.9)
                cv.poly(ngon(x + w / 2, yb - hgt, w / 2, 5, 8), hexc('#9a9a94'), 1, 0.9)
                cv.poly(ngon(x + w / 2, yb - hgt, w / 2.6, 3, 8), hexc('#6a6a66'), 1, 0.9)
            x += w + 4
    cv.rect(-200, 560, 1500, 900, hexc('#100c0d'), depth=0.95)
    # crouched scavenger, arm sweeps tins into a bag (one action)
    reach = ramp(t, 0.1, 0.8) - ramp(t, 0.9, 1.5) * 0.8
    col = dict(coat=hexc('#3b3328'), pants=hexc('#22242a'), hair=hexc('#2a1c14'), skin=SKIN)
    pose = dict(lean=30, thighL=-70, shinL=95, thighR=-95, shinR=100, armL=30, foreL=-60,
                armR=-110 - 30 * reach, foreR=-20 + 15 * reach, neck=-25)
    T, hnd = figure(cv, aff(560, 600), pose, h=380, cols=col, light=-1,
                    head=dict(sex='m', yaw=0.6, light=1, eye_open=1.3, brow_in=0.5, brow=-0.3, look=(1, 0), hair=hexc('#2a1c14')))
    # bag
    cv.poly([(380, 520), (500, 500), (520, 640), (370, 650)], hexc('#3a3f3a'), 1, 1.0)
    cv.poly([(450, 505), (500, 500), (520, 640), (470, 645)], hexc('#2b2f2b'), 1, 1.0)
    for i in range(3):
        cv.rect(400 + i * 28, 486 - i * 6, 426 + i * 28, 520 - i * 6, hexc('#7a6a4a'), depth=1.0)
    # flashlight cone from a torch on the floor lighting the shelf
    cv.cone((760, 610), (600, 160), (1200, 280), hexc('#fff0c8'), 0.11, 1.0, steps=6)
    cv.poly([(740, 600), (790, 595), (792, 618), (742, 624)], hexc('#2a2a2a'), 1, 1.0)
    cv.glow(790, 606, 14, hexc('#fff0c8'), 0.8, 1.0)
    return cv.finish(grade=hexc('#8a3a24'), grade_k=0.35, vignette=0.65, grain=GR(9))


def s_scream(t, dur):
    cam = Camera(1.04, 1.16, focus=(700, 360), dur=dur)
    cv = Canvas(cam.at(t), bg=RSKY[2])
    cv.bands(RSKY[1:], -150, 900, 0.1)
    cv.glow(1150, 80, 240, hexc('#ff7040'), 0.25, 0.1)
    sc = ramp(t, 0.1, 0.6)
    cv.poly([(380, 900), (430, 640), (560, 560), (860, 560), (980, 640), (1030, 900)], hexc('#2a2c33'), 1, 1.0)
    cv.poly([(620, 640), (780, 640), (770, 520), (630, 520)], SKIN2, 1, 1.0)
    face(cv, aff(700, 330, -4 + 4 * sc, 560), dict(sex='f', yaw=-0.15, light=1, eye_open=1.1 + 0.4 * sc, brow=0.6 * sc, brow_in=0.6 + 0.4 * sc,
                                                  mouth=0.1 + 0.95 * sc, mouth_w=0.9, look=(0.2, -0.3), hair=hexc('#2a1712')), 1.0)
    return cv.finish(grade=hexc('#9a3020'), grade_k=0.45, vignette=0.6, grain=GR(10))


def s_hands(t, dur):
    """a father pulls his child in; his eyes close (love against fear)"""
    cam = Camera(1.0, 1.1, focus=(600, 360), dur=dur)
    cv = Canvas(cam.at(t), bg=hexc('#2a0f10'))
    cv.bands([hexc('#220c0e'), hexc('#2e1012'), hexc('#3a1414'), hexc('#4a1a16')], -150, 900, 0.2)
    cv.glow(1100, 60, 260, hexc('#ff6040'), 0.18, 0.2)
    g = ramp(t, 0.05, 0.7)
    # father: shoulders + head, three-quarter, eyes closing
    cv.poly([(200, 900), (260, 600), (420, 540), (700, 560), (820, 650), (860, 900)], hexc('#2b3038'), 1, 1.0)
    cv.poly([(430, 560), (520, 560), (510, 470), (440, 470)], SKIN2, 1, 1.0)
    face(cv, aff(480, 330, -6 + 4 * g, 330), dict(sex='m', yaw=0.35, light=1, eye_open=1.1 - 1.0 * g, brow_in=0.7 + 0.3 * g, mouth=0.05,
                                                 hair=hexc('#1f1714')), 1.0)
    # child pressed against his cheek (back of head + small shoulder), slides in
    cx = 760 - 40 * g
    cv.poly([(cx - 120, 900), (cx - 90, 620), (cx + 60, 600), (cx + 140, 700), (cx + 150, 900)], hexc('#6a3a30'), 1, 1.0)
    cv.poly(ngon(cx, 470, 120, 135, 9, 0.3), hexc('#3a2418'), 1, 1.0)
    cv.poly([(cx - 110, 420), (cx - 20, 340), (cx + 90, 380), (cx + 30, 420), (cx - 40, 400)], hexc('#4a3020'), 1, 1.0)
    cv.poly([(cx - 125, 470), (cx - 100, 560), (cx - 60, 590), (cx - 90, 470)], SKIN, 1, 1.0)
    # his hand cradles the child's head
    # his forearm wraps over the child's back
    limb(cv, aff(0, 0), 330, 900, -150 + 10 * g, 420, 120, 95, hexc('#2b3038'), hexc('#1e2228'), 1.0)
    return cv.finish(grade=hexc('#9a3020'), grade_k=0.42, vignette=0.65, grain=GR(11))


def s_crowd(t, dur):
    cam = Camera(1.02, 1.12, focus=(640, 360), drift=(14, 0), dur=dur)
    cv = Canvas(cam.at(t), bg=RSKY[2])
    cv.bands(RSKY, -150, 600, 0.1)
    meteor(cv, 760, 160, 70, ang=140, t=t, depth=0.15, tail=1.3)
    skyline(cv, 520, 31, hexc('#1a0b0d'), 0.3, 120, 360)
    sil = hexc('#080506')
    r = np.random.default_rng(4)
    for i in range(14):
        h = r.uniform(240, 520)
        y = 560 + (h - 240) * 0.55
        x = r.uniform(-150, 1400) + r.choice([-1, 1]) * 300 * t
        flip = 1 if r.random() > 0.4 else -1
        figure(cv, aff(x, y - h * 0.47) @ aff(0, 0, 0, flip, 1), runner_pose(t * 11 + i * 1.3), h=h, sil=sil)
    return cv.finish(grade=hexc('#9a3020'), grade_k=0.45, vignette=0.6, grain=GR(12))


# ------------------------------------------------------------------ calm before
def s_watchers(t, dur):
    """the whole meteor hangs over silhouettes on a hill, descending (scale 1.0 -> 1.2); a parent pulls a child in"""
    cam = Camera(1.0, 1.06, focus=(640, 360), drift=(0, -6), dur=dur)
    cv = Canvas(cam.at(t), bg=hexc('#1a0d0c'))
    cv.bands([hexc('#160b0b'), hexc('#24100e'), hexc('#3a1812'), hexc('#552414'), hexc('#6e3018')], -200, 700, 0.1)
    u = ease_io(t / dur) * 0.5 + 0.5 * (t / dur)
    s = 1.0 + 0.2 * u
    R = 180 * s
    mx, my = 660, 270 + 40 * u
    # burning halo behind the rock
    cv.glow(mx, my, R * 1.25, hexc('#ff5a20'), 0.28, 0.15, target='img')
    cv.glow(mx, my, R * 2.6, RED, 0.12, 0.15, target='img')
    cv.glow(mx, my, R * 1.05, hexc('#ff7a30'), 0.35, 0.15, target='img')
    meteor(cv, mx, my, R, ang=118, t=t * 0.35, depth=0.15, tail=0.9, heat=0.8, seed=4, gtarget='img', hotbias=0.25, jag=0.1, core=False)
    ash(cv, t, 3, 50, hexc('#ffb070'), 0.3, fall=20, k=0.45, size=(0.8, 1.8))
    cv.poly([(-200, 600), (300, 545), (700, 528), (1100, 552), (1500, 600), (1500, 900), (-200, 900)], hexc('#0b0606'), 1, 0.8)
    sil = hexc('#050304')
    for x, h, nk in [(330, 240, -4), (850, 250, 0), (960, 228, -3)]:
        figure(cv, aff(x, 545 - h * 0.47) @ aff(0, 0, 0, 1.25, 1), dict(armL=6, armR=-6, thighL=-3, thighR=3, neck=nk), h=h, sil=sil, back=True)
    # parent + child: at ~1.9 s she pulls the child in against her side
    pull = ramp(t, 1.7, 2.8)
    figure(cv, aff(520, 545 - 255 * 0.47) @ aff(0, 0, 0, 1.25, 1), dict(armL=6, armR=-6 - 30 * pull, foreR=26 * pull, lean=5 * pull, neck=8 * pull),
           h=255, sil=sil, back=True)
    cx = 655 - 62 * pull
    figure(cv, aff(cx, 545 - 150 * 0.47) @ aff(0, 0, 0, 1.2, 1), dict(armL=10 + 20 * pull, armR=-4, lean=-8 * pull, neck=-12 * pull), h=150, sil=sil, back=True)
    return cv.finish(grade=hexc('#a0451e'), grade_k=0.3, vignette=0.6, grain=GR(13), exposure=fade(t, dur, 0.15, 0))


# ------------------------------------------------------------------ impact
def s_impact(t, dur):
    def shake(tt):
        k = max(0.0, 1 - tt / 1.6) ** 1.5 if tt > 0.12 else 0
        return (22 * k * math.sin(tt * 61), 16 * k * math.sin(tt * 47 + 1), 1.2 * k * math.sin(tt * 33))
    cam = Camera(1.05, 1.12, focus=(640, 420), dur=dur, shake=shake)
    cv = Canvas(cam.at(t), bg=hexc('#1a0d0c'))
    hit = 0.12
    te = t - hit
    cv.bands([hexc('#1a0c0c'), hexc('#2a1210'), hexc('#4a1d14'), hexc('#6a2a18')], -200, 540, 0.1)
    if te < 0:
        meteor(cv, 640, 330, 160, ang=95, t=t, depth=0.15, tail=0.6, seed=9)
    # dome of fire + shockwave ring on the horizon
    if te >= 0:
        rr = 120 + 900 * (1 - math.exp(-te * 2.2))
        cv.poly([(640 + rr * math.cos(a), 520 - rr * 0.55 * math.sin(a)) for a in np.linspace(0, math.pi, 16)], hexc('#ffb060'), 0.9 * math.exp(-te * 0.8), 0.2)
        cv.poly([(640 + rr * 0.7 * math.cos(a), 520 - rr * 0.42 * math.sin(a)) for a in np.linspace(0, math.pi, 14)], hexc('#fff0d0'), 0.85 * math.exp(-te * 1.2), 0.2)
        rw = 200 + 1400 * te
        for k, al in ((1.0, 0.5), (0.96, 0.8)):
            cv.poly([(640 + rw * k * math.cos(a), 525 + rw * k * 0.12 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 24)], hexc('#ffe0b0'), al * math.exp(-te * 1.5), 0.3)
        cv.glow(640, 500, 500, hexc('#ff9a50'), 1.2 * math.exp(-te * 1.3), 0.2)
    skyline(cv, 560, 41, hexc('#0a0506'), 0.4, 60, 220)
    # buildings tilt/topple as the wave passes
    cv.rect(-300, 560, 1600, 900, hexc('#080404'), depth=0.6)
    for x, h in ((80, 300), (1080, 340), (1200, 260)):
        tilt = ramp(te, 0.4, 1.4) * (8 if x > 640 else -8)
        cv.poly([(-50, 0), (50, 0), (50, -h), (-50, -h)], hexc('#060303'), 1, 0.8, about(x, 600, tilt) @ aff(x, 600))
    shards(cv, te - 0.3, (640, 520), 9, n=60, col=hexc('#2a1410'), depth=0.5, speed=900, grav=300, k=1)
    f = cv.finish(grade=hexc('#b05020'), grade_k=0.3, vignette=0.55, grain=GR(14))
    # white flash
    if te >= 0:
        w = math.exp(-te * 3.5)
        f = np.clip(f.astype(np.float32) + (255 - f.astype(np.float32)) * w, 0, 255).astype(np.uint8)
    elif te > -0.12:
        f = np.clip(f.astype(np.float32) * 1.3, 0, 255).astype(np.uint8)
    if t > dur - 0.8:     # hard cut to black + silence
        f[:] = 0
    return f


# ------------------------------------------------------------------ aftermath
def s_aftermath(t, dur):
    cam = Camera(1.0, 1.1, focus=(640, 420), drift=(-10, 0), dur=dur)
    cv = Canvas(cam.at(t), bg=hexc('#1b1f22'))
    cv.bands([hexc('#15191c'), hexc('#1d2226'), hexc('#262b2e'), hexc('#2e3132')], -200, 520, 0.1)
    skyline(cv, 430, 51, hexc('#121517'), 0.25, 40, 170)
    # cracked ground + crater bowl
    cv.poly([(-300, 440), (1600, 440), (1600, 900), (-300, 900)], hexc('#23211f'), 1, 0.7)
    r = np.random.default_rng(3)
    for i in range(18):
        x = r.uniform(-200, 1500)
        y = r.uniform(460, 760)
        cv.poly([(x, y), (x + r.uniform(60, 200), y + r.uniform(-10, 10)), (x + r.uniform(40, 120), y + r.uniform(20, 60))], hexc('#1a1816'), 1, 0.7)
    cv.poly([(640 + 420 * math.cos(a), 560 + 110 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 18)], hexc('#3a3632'), 1, 0.7)
    cv.poly([(640 + 360 * math.cos(a), 570 + 85 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 18)], hexc('#0d0c0c'), 1, 0.7)
    cv.poly([(640 + 360 * math.cos(a), 570 + 85 * math.sin(a)) for a in np.linspace(math.pi, 2 * math.pi, 10)], hexc('#2a2420'), 1, 0.7)
    cv.glow(640, 590, 120, AMBER, 0.35, 0.7)
    spores(cv, t, 2, 640, 560, 180, n=40, depth=0.7, k=0.7)
    # foreground rubble slabs + bent sign post
    cv.poly([(-100, 720), (260, 640), (420, 700), (380, 900), (-100, 900)], hexc('#121110'), 1, 1.0)
    cv.poly([(1000, 900), (1100, 660), (1380, 690), (1400, 900)], hexc('#121110'), 1, 1.0)
    cv.poly([(1150, 690), (1160, 690), (1120, 380), (1110, 380)], hexc('#2a2a2a'), 1, 1.0)
    cv.poly([(1040, 360), (1180, 372), (1176, 420), (1036, 408)], hexc('#3a4a3a'), 1, 1.0)
    ash(cv, t, 5, 130, hexc('#b0aca4'), 1.0, fall=55, k=0.55)
    return cv.finish(grade=hexc('#5a6a6e'), grade_k=0.4, vignette=0.6, grain=GR(15), exposure=fade(t, dur, 0.4, 0))


def macro_crystal(cv, t, dur):
    r = np.random.default_rng(2)
    # lizard scales: irregular grey facets
    for j in range(-1, 9):
        for i in range(-1, 14):
            x, y = i * 100 + (j % 2) * 50 + r.uniform(-8, 8), j * 90 + r.uniform(-8, 8)
            c = mix(hexc('#3a3c3e'), hexc('#5d6164'), r.random())
            cv.poly([(x, y - 46), (x + 48, y - 20), (x + 46, y + 30), (x, y + 48), (x - 48, y + 26), (x - 46, y - 22)], c)
            cv.poly([(x, y - 46), (x + 48, y - 20), (x + 46, y + 30), (x, y)], shade(c, 0.75))
    g = ramp(t, 0.0, dur)
    for k, (x, y, h, w) in enumerate([(520, 520, 330, 70), (700, 560, 420, 90), (860, 540, 260, 60), (380, 600, 200, 50)]):
        hh = h * (0.25 + 0.75 * g)
        cv.poly([(x - w, y), (x - w * 0.3, y - hh * 0.8), (x + w * 0.1, y - hh), (x + w, y - hh * 0.4), (x + w * 0.8, y)], hexc('#c8d4d8'), 0.55)
        cv.poly([(x - w * 0.3, y - hh * 0.8), (x + w * 0.1, y - hh), (x + w * 0.2, y)], hexc('#eef4f4'), 0.6)
        cv.poly([(x - w, y), (x - w * 0.3, y - hh * 0.8), (x - w * 0.1, y)], hexc('#8a989e'), 0.5)
        cv.glow(x, y - hh * 0.6, 40, hexc('#d8e8f0'), 0.15)


def macro_fungus(cv, t, dur):
    r = np.random.default_rng(3)
    cv.fill(hexc('#2a1f1c'))
    for i in range(70):
        x, y = r.uniform(-100, 1380), r.uniform(-100, 820)
        L, w = r.uniform(120, 260), r.uniform(25, 55)
        c = mix(hexc('#3a2b26'), hexc('#5a4540'), r.random())
        a = r.uniform(-20, 20)
        cv.poly([(x - w, y - L / 2), (x + w, y - L / 2 + 10), (x + w * 0.2, y + L / 2)], c, 1, 1.0, about(x, y, a))
    g = ramp(t, 0.0, dur)
    for k, (x, y, s) in enumerate([(560, 360, 1.3), (700, 300, 1.0), (640, 450, 1.1), (800, 420, 0.8), (480, 470, 0.7)]):
        ss = s * (0.3 + 0.7 * ramp(t, k * 0.1, dur))
        cv.poly([(x - 110 * ss, y), (x - 60 * ss, y - 40 * ss), (x + 60 * ss, y - 45 * ss), (x + 115 * ss, y - 5 * ss), (x + 60 * ss, y + 18 * ss), (x - 60 * ss, y + 18 * ss)], hexc('#cfc0a8'))
        cv.poly([(x - 110 * ss, y), (x + 115 * ss, y - 5 * ss), (x + 60 * ss, y + 18 * ss), (x - 60 * ss, y + 18 * ss)], hexc('#9c8a74'))


def macro_abdomen(cv, t, dur):
    """inside the Widow's abdomen: translucent membrane cells, organisms glowing on (eased 1 s)"""
    cv.fill(hexc('#140d07'))
    g = ramp(t, 0.0, dur)
    p = g * (0.85 + 0.15 * math.sin(t * 6))
    r = np.random.default_rng(4)
    # membrane cells: faceted plates with dark seams
    for j in range(-1, 6):
        for i in range(-1, 9):
            x, y = i * 165 + (j % 2) * 80 + r.uniform(-20, 20), j * 140 + r.uniform(-20, 20)
            pts = [(x + 78 * math.cos(a) + r.uniform(-8, 8), y + 66 * math.sin(a) + r.uniform(-8, 8)) for a in np.linspace(0, TAU, 7)[:-1]]
            cv.poly(pts, mix(hexc('#3a2410'), hexc('#6a4416'), r.random() * (0.4 + 0.6 * g)))
            cv.poly(pts[:3] + [(x, y)], hexc('#2a1a0c'), 0.6)
    for i, (x, y, s) in enumerate([(520, 330, 120), (760, 260, 90), (700, 470, 100), (380, 500, 70), (900, 420, 70), (600, 150, 60)]):
        gi = ramp(t, i * 0.08, dur)
        sc = s * (0.6 + 0.4 * gi)
        cv.poly(ngon(x, y, sc, sc, 9, 0.2), mix(hexc('#4a3010'), hexc('#e8a83a'), gi))
        cv.poly(ngon(x - sc * 0.15, y - sc * 0.15, sc * 0.55, sc * 0.55, 8, 0.4), mix(hexc('#5a3a14'), hexc('#ffd878'), gi))
        cv.glow(x, y, sc * 0.8, AMBER, 0.32 * p * gi)
    for k in range(7):   # dark branching veins over the glow
        x0, y0 = r.uniform(100, 1180), r.uniform(0, 720)
        a = r.uniform(0, TAU)
        for seg_i in range(4):
            x1, y1 = x0 + 120 * math.cos(a), y0 + 120 * math.sin(a)
            cv.poly([(x0, y0), (x1, y1), (x1 + 5, y1 + 5), (x0 + 7, y0 + 7)], hexc('#1a0f06'), 0.9)
            x0, y0, a = x1, y1, a + r.uniform(-0.6, 0.6)


def macro_ribs(cv, t, dur):
    """the Stag's hollow ribcage: bone arcs, the amber core pulsing on (eased 1 s)"""
    cv.fill(hexc('#120d0b'))
    g = ramp(t, 0.0, dur)
    cv.glow(660, 400, 220, AMBER, 0.55 * g * (0.85 + 0.15 * math.sin(t * 5)))
    r = np.random.default_rng(9)
    for i in range(9):
        x, y, s = r.uniform(420, 900), r.uniform(240, 560), r.uniform(18, 46)
        cv.poly(ngon(x, y, s * (0.5 + 0.5 * g), s * (0.5 + 0.5 * g), 7, r.uniform(0, 1)), mix(hexc('#3a2410'), hexc('#f0b040'), g))
    bone_c, bone_d = hexc('#b8ae9c'), hexc('#7a7266')
    for k in range(6):
        x = 180 + k * 190
        pts = [(x, -60), (x - 70, 160), (x - 60, 420), (x + 10, 800)]
        q = []
        for (ax, ay) in pts:
            q.append((ax - 30, ay))
        for (ax, ay) in reversed(pts):
            q.append((ax + 30, ay))
        cv.poly(q, bone_c)
        cv.poly([(px + 30 if j >= 4 else px, py) for j, (px, py) in enumerate(q)][:4] + [(px + 34, py) for px, py in reversed(pts)], bone_d)
    # torn hide strips hanging in front, swaying
    for k in range(5):
        x = 80 + k * 300
        a = 4 * math.sin(t * 2 + k)
        cv.poly([(x, -40), (x + 120, -40), (x + 90, 260), (x + 60, 200), (x + 30, 300)], hexc('#3a2e28'), 1, 1.0, about(x + 60, -40, a))


def s_macro(t, dur):
    parts = [macro_crystal, macro_fungus, macro_abdomen, macro_ribs]
    grades = [hexc('#7a8890'), hexc('#7a5a44'), hexc('#c0702a'), hexc('#8a6a40')]
    seg = dur / len(parts)
    xf = 0.18
    out = None
    for i, fn in enumerate(parts):
        t0 = i * seg
        if t0 - xf <= t <= t0 + seg + (xf if i < len(parts) - 1 else 0):
            lt = t - t0
            cam = Camera(1.0, 1.1, focus=(640, 360), dur=seg + xf)
            cv = Canvas(cam.at(lt + xf), bg=INK)
            fn(cv, max(0.0, lt), seg)
            f = cv.finish(grade=grades[i], grade_k=0.25, vignette=0.7, grain=GR(16 + i)).astype(np.float32)
            w = clamp01((lt + xf) / (2 * xf)) if i > 0 else 1.0
            out = f if out is None else out * (1 - w) + f * w
    return out.astype(np.uint8)


# ------------------------------------------------------------------ creature cameos (authored polygon puppets)
_PUP = {}


def pup(name):
    if name not in _PUP:
        _PUP[name] = {'g': P.build_glassback, 'm': P.build_mother, 'w': P.build_widow, 's': P.build_stag}[name]()
    return _PUP[name]


def s_glassback(t, dur):
    """ladder step 1: low wide; stalks in, stops, raises its head and flicks its tongue"""
    cam = Camera(1.0, 1.1, focus=(600, 420), drift=(-10, 0), dur=dur)
    cv = Canvas(cam.at(t), bg=hexc('#10161c'))
    cv.bands([hexc('#0e1318'), hexc('#121a21'), hexc('#18222a'), hexc('#1f2a32')], -200, 520, 0.1)
    cv.poly(ngon(1040, 110, 40, 40, 12), hexc('#a8b4b8'), 0.85, 0.1)
    cv.glow(1040, 110, 90, hexc('#8fb0c0'), 0.25, 0.1)
    skyline(cv, 470, 61, hexc('#0c1014'), 0.3, 60, 200)
    cv.poly([(-300, 520), (1600, 500), (1600, 900), (-300, 900)], hexc('#1a1f24'), 1, 0.8)
    cv.poly([(-300, 520), (1600, 500), (1600, 520), (-300, 545)], hexc('#2a323a'), 1, 0.8)
    cv.poly([(1150, 500), (1200, 380), (1215, 385), (1170, 505)], hexc('#2c3238'), 1, 0.8)
    cv.poly([(1150, 360), (1290, 340), (1300, 400), (1160, 420)], hexc('#2f4a3c'), 1, 0.8)
    cv.cone((1040, 110), (300, 640), (1100, 640), hexc('#9fc0d0'), 0.07, 0.3)
    x = 840
    sc = 0.95
    pose, sw = P.pose_glassback(pup('g'), t)
    xx = x - sw * sc
    cv.poly([(xx - 360 * sc, 622), (xx + 620 * sc, 616), (xx + 660 * sc, 640), (xx - 390 * sc, 646)], BLACK, 0.45, 0.9)
    pup('g').draw(cv, aff(x - sw * sc, 625 - P.G_GROUND * sc, 0, sc), pose, 0.9, bright=1.0, rim=(5, -5, hexc('#b8d4e4'), 0.55))
    cv.poly([(-100, 900), (-100, 660), (150, 620), (330, 700), (420, 900)], hexc('#0b0e11'), 1, 1.0)
    cv.poly([(1100, 900), (1180, 710), (1350, 670), (1450, 900)], hexc('#0b0e11'), 1, 1.0)
    return cv.finish(grade=hexc('#5a7488'), grade_k=0.3, vignette=0.65, grain=GR(20))


def s_mother(t, dur):
    """ladder step 2: medium shot; breathing, weight shift, then the segmented jaw splits as she cries"""
    cam = Camera(1.0, 1.1, focus=(560, 330), drift=(8, 0), dur=dur)
    cv = Canvas(cam.at(t), bg=hexc('#151110'))
    cv.bands([hexc('#110d0c'), hexc('#171211'), hexc('#1e1715'), hexc('#251d1a')], -200, 700, 0.1)
    for i, (x, w) in enumerate([(80, 60), (230, 40), (1000, 70), (1150, 50), (900, 30), (420, 30)]):
        tree(cv, x, 640, 900, w, hexc('#0f0b0a') if i < 4 else hexc('#16110f'), 0.4 if i < 4 else 0.25, seed=i + 2)
    cv.poly([(-300, 640), (1600, 620), (1600, 900), (-300, 900)], hexc('#14100e'), 1, 0.7)
    cv.poly([(980, 650), (1120, 480), (1300, 650)], hexc('#3a4038'), 1, 0.8)
    cv.poly([(1120, 480), (1300, 650), (1180, 650)], hexc('#2a2e28'), 1, 0.8)
    cv.poly([(1010, 650), (1120, 480), (1080, 650)], hexc('#151310'), 1, 0.8)
    cv.poly([(900, 640), (940, 630), (946, 652), (906, 658)], hexc('#3a3020'), 1, 0.9)
    cv.glow(925, 642, 26, AMBER, 0.9, 0.9)
    cv.cone((925, 640), (300, 100), (800, 60), hexc('#f0c070'), 0.06, 0.9)
    sc = 0.78
    pose, sw = P.pose_mother(pup('m'), t)
    xm = 640 - sw * sc
    cv.poly([(xm - 260, 650), (xm + 230, 642), (xm + 250, 664), (xm - 280, 676)], BLACK, 0.45, 0.95)
    pup('m').draw(cv, aff(640 - sw * sc, 655 - P.M_GROUND * sc, 0, sc), pose, 0.95, bright=1.0, rim=(6, 3, hexc('#ffc070'), 0.35))
    for x in (-60, 60, 1180, 1290):
        cv.poly([(x, 900), (x + 30, 650), (x + 70, 900)], hexc('#090706'), 1, 1.0)
        cv.poly([(x + 40, 900), (x + 110, 690), (x + 120, 900)], hexc('#090706'), 1, 1.0)
    return cv.finish(grade=hexc('#7a5a44'), grade_k=0.3, vignette=0.65, grain=GR(21))


def s_widow(t, dur):
    """ladder step 3: close-up; she descends on silk, legs flexing, abdomen pulsing"""
    cam = Camera(1.0, 1.1, focus=(640, 330), drift=(-6, 4), dur=dur)
    cv = Canvas(cam.at(t), bg=hexc('#0f0c09'))
    cv.rect(-200, -200, 1500, 900, hexc('#130f0b'), depth=0.3)
    for x in range(-200, 1500, 260):
        cv.poly([(x, -100), (x + 40, -100), (x + 160, 260), (x + 120, 260)], hexc('#231b12'), 1, 0.35)
    cv.poly([(-300, -40), (1600, -40), (1600, 10), (-300, 10)], hexc('#2c2216'), 1, 0.5)
    cv.poly([(-300, 100), (1600, 60), (1600, 90), (-300, 130)], hexc('#241c13'), 1, 0.4)
    pose, pulse, d = P.pose_widow(t, 0.0, 1.9, 300)
    M = aff(640, 430, 0, 0.8)
    w = pup('w')
    T = w.world(pose)
    top = apply(M @ T['abd'], [(0, -165 * 1.85)])[0]
    cv.poly([(top[0] - 1.5, top[1]), (top[0] + 1.5, top[1]), (top[0] + 1.5, -400), (top[0] - 1.5, -400)], hexc('#e6dcc6'), 0.55, 0.95)
    for (ex, ey) in ((-500, -300), (900, -260)):
        cv.poly([(top[0], top[1]), (ex, ey), (ex + 2, ey), (top[0] + 2, top[1])], hexc('#d8ccb4'), 0.18, 0.95)
    w.draw(cv, M, pose, 0.95, bright=1.05, glow_k={'abd': 0.55 + 0.75 * pulse, 'eyes': 1.0}, rim=(0, -4, hexc('#ffcf70'), 0.25))
    cv.cone((640, 200), (300, 720), (1000, 720), hexc('#ffc060'), 0.05 + 0.05 * pulse, 0.6)
    return cv.finish(grade=hexc('#9a7030'), grade_k=0.3, vignette=0.7, grain=GR(22))


def s_stag(t, dur):
    """ladder step 4: beside a survivor; it steps on reverse-jointed legs, then turns its skull to him"""
    cam = Camera(1.0, 1.1, focus=(760, 330), drift=(-10, 0), dur=dur)
    cv = Canvas(cam.at(t), bg=hexc('#0e1416'))
    cv.bands([hexc('#0c1113'), hexc('#10171a'), hexc('#151d20'), hexc('#1b2427')], -200, 700, 0.1)
    for i, (x, w) in enumerate([(120, 30), (300, 22), (1180, 26), (1240, 34), (520, 18)]):
        tree(cv, x, 690, 900, w, hexc('#0b1012'), 0.3, seed=20 + i, branches=5)
    cv.poly([(-300, 640), (1600, 620), (1600, 900), (-300, 900)], hexc('#121819'), 1, 0.6)
    cv.poly([(-300, 520), (1600, 480), (1600, 600), (-300, 640)], hexc('#3a4a50'), 0.12, 0.4)
    cv.poly([(640, 700), (652, 700), (600, 40), (588, 40)], hexc('#151b1e'), 1, 0.5)
    cv.poly([(560, 30), (640, 40), (636, 54), (566, 48)], hexc('#20282c'), 1, 0.5)
    cv.poly([(572, 48), (628, 52), (620, 60), (578, 58)], hexc('#dfe8d8'), 1, 0.5)
    cv.glow(600, 56, 40, hexc('#cfe0d0'), 0.5, 0.5)
    cv.cone((600, 58), (360, 720), (1050, 720), hexc('#cfe0d8'), 0.06, 0.5)
    pose, sw, core = P.pose_stag(pup('s'), t)
    sc = 0.7
    x = 980 - sw * sc
    cv.poly([(x - 200, 652), (x + 200, 646), (x + 260, 668), (x - 230, 674)], BLACK, 0.45, 0.95)
    pup('s').draw(cv, aff(x, 660 - P.S_GROUND * sc, 0, sc), pose, 0.95, bright=1.05, glow_k={'core': core, 'eye': 1.0}, rim=(-5, -6, hexc('#d8e8e0'), 0.6))
    Mv = aff(250, 340, 0, 1)
    cv.poly([(-260, 600), (-220, 230), (-60, 160), (120, 170), (220, 260), (250, 600)], hexc('#151a1c'), 1, 1.0, Mv)
    cv.poly([(120, 170), (220, 260), (250, 600), (200, 600), (170, 270)], hexc('#3a3020'), 0.7, 1.0, Mv)
    look = ramp(t, 2.0, 2.6)
    face(cv, Mv @ aff(30, 20, 6, 300), dict(sex='m', yaw=0.85, light=1, eye_open=1.2 + 0.3 * look, brow_in=0.7 + 0.3 * look, brow=0.3 + 0.3 * look,
                                            mouth=0.1 + 0.2 * look, look=(1, -0.2), skin=hexc('#7a6a5e'), skin_d=hexc('#3e3834'), hair=hexc('#141414')), 1.0)
    return cv.finish(grade=hexc('#4a6a6e'), grade_k=0.3, vignette=0.65, grain=GR(23))


# ------------------------------------------------------------------ title
def s_title(t, dur):
    cam = Camera(1.0, 1.05, focus=(640, 360), dur=dur)
    cv = Canvas(cam.at(t), bg=INK)
    ash(cv, t, 9, 70, hexc('#8a8478'), 0.6, fall=30, k=0.4, size=(0.8, 2.0))
    ttl = cached('title', lambda: letter_sprite('AFTERFALL', 'bebas', 210, BONE2, seed=5, jitter=0.35, spacing=0.03))
    tag = cached('tagline', lambda: letter_sprite('SURVIVAL WAS ONLY THE BEGINNING', 'marker', 34, BONE, seed=6, jitter=0.6))
    a = ramp(t, 0.0, 0.5)
    sc = min(1.0, 1000 / ttl.shape[1])
    tw, th = ttl.shape[1] * sc, ttl.shape[0] * sc
    cv.sprite(ttl, aff(640 - tw / 2, 330 - th / 2 - 20, 0, sc), alpha=a)
    # red slash wipes across on the sting
    s = ramp(t, 0.35, 0.65)
    x0, x1 = 300, 300 + 700 * s
    if s > 0:
        cv.poly([(x0, 395), (x1, 300 + 95 * (1 - s) + 0), (x1 + 6, 312 + 95 * (1 - s)), (x0 + 4, 414)], RED2, 1)
    b = ramp(t, 1.4, 2.4)
    cv.sprite(tag, aff(640 - tag.shape[1] / 2, 470, 0, 1), alpha=b)
    return cv.finish(vignette=0.55, grain=GR(30), exposure=1.0 - 0.0 * t)


SHOTS = [
    ('card1', 5.0, s_card1),
    ('space', 7.0, s_space),
    ('crt', 4.0, s_crt),
    ('card2', 2.0, s_card2),
    ('street', 3.6, s_street),
    ('rooftop', 3.2, s_rooftop),
    ('looter', 1.7, s_looter),
    ('lootrun', 1.3, s_loot_run),
    ('scav', 1.5, s_scavenger),
    ('scream', 1.2, s_scream),
    ('hands', 1.1, s_hands),
    ('crowd', 1.1, s_crowd),
    ('card3', 2.4, s_card3),
    ('watchers', 5.0, s_watchers),
    ('impact', 3.0, s_impact),
    ('card4', 3.0, s_card4),
    ('aftermath', 1.6, s_aftermath),
    ('macro', 3.0, s_macro),
    ('glassback', 3.6, s_glassback),
    ('mother', 3.2, s_mother),
    ('widow', 3.2, s_widow),
    ('stag', 3.8, s_stag),
    ('title', 4.3, s_title),
]

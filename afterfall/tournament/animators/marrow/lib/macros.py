"""Mutation macro inserts built from the sheets' detail panels, each with one growth action.

Each panel is split into a base (growth inpainted away) and a growth layer that is animated."""
import os
import numpy as np, cv2
from PIL import Image
from cutout import REFS
from engine import about, aff, AMBER, clamp01, hexc

UP = 4
PANELS = {
    # name: sheet, box (sheet px, labels excluded)
    'crystal': ('glassback.png', (533, 381, 752, 518)),
    'fungus':  ('weeping-mother.png', (862, 613, 1003, 755)),
    'abdomen': ('lantern-widow.png', (806, 394, 956, 543)),
    'ribs':    ('hollow-stag.png', (593, 461, 716, 603)),
}
_C = {}


def _load(name):
    sheet, box = PANELS[name]
    im = Image.open(os.path.join(REFS, sheet)).convert('RGB').crop(box)
    im = im.resize((im.width * UP, im.height * UP), Image.LANCZOS)
    a = np.array(im).astype(np.float32) / 255
    a = np.clip(a + 0.8 * (a - cv2.GaussianBlur(a, (0, 0), 2.5)), 0, 1)
    return a


def _rgba(rgb, m):
    return np.dstack([rgb, m]).astype(np.float32)


def get(name):
    if name in _C:
        return _C[name]
    rgb = _load(name)
    h, w = rgb.shape[:2]
    u8 = (rgb * 255).astype(np.uint8)
    hsv = cv2.cvtColor(u8, cv2.COLOR_RGB2HSV).astype(np.float32)
    lum = rgb.mean(-1)
    d = {'rgb': rgb, 'h': h, 'w': w}
    if name in ('crystal', 'fungus'):
        if name == 'crystal':
            m = ((lum > 0.42) & (hsv[..., 1] < 90)).astype(np.uint8)
            m[int(h * 0.8):] = 0
        else:
            m = ((lum > 0.50) & (hsv[..., 1] < 110)).astype(np.uint8)
        m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8))
        m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
        n, lab, st, cen = cv2.connectedComponentsWithStats(m, 8)
        comps = []
        for i in range(1, n):
            if st[i, cv2.CC_STAT_AREA] < 300:
                m[lab == i] = 0
                continue
            cm = (lab == i).astype(np.float32)
            cm = cv2.GaussianBlur(cv2.dilate(cm, np.ones((5, 5), np.uint8)), (0, 0), 1.5)
            # growth anchor: base of the shape (bottom centre for crystals, centroid for fungus)
            ys, xs = np.nonzero(lab == i)
            anchor = (float(xs.mean()), float(ys.max())) if name == 'crystal' else (float(cen[i][0]), float(cen[i][1]))
            comps.append((_rgba(rgb, cm), anchor, float(xs.mean())))
        mm = cv2.dilate(m, np.ones((11, 11), np.uint8))
        base = cv2.inpaint(u8, mm, 9, cv2.INPAINT_TELEA).astype(np.float32) / 255
        base = cv2.GaussianBlur(base, (0, 0), 1.0) * np.where(mm[..., None] > 0, 0.8, 1.0)
        comps.sort(key=lambda c: c[2])
        d.update(base=base, comps=comps)
    else:
        em = np.clip((hsv[..., 2] - 110) / 110, 0, 1) * np.clip((hsv[..., 1] - 80) / 100, 0, 1)
        em = cv2.GaussianBlur(em, (0, 0), 1.0)
        dim = rgb * (1 - 0.75 * em[..., None])
        d.update(base=dim, em=_rgba(rgb, em))
    _C[name] = d
    return d


def draw(cv, name, t, grow_t0=0.1, grow_dur=1.0):
    """fill the frame height with the panel (macro), growth eased over grow_dur"""
    d = get(name)
    h, w = d['h'], d['w']
    sc = 760 / h
    M = aff(640 - w * sc / 2, 360 - h * sc / 2, 0, sc)
    g = clamp01((t - grow_t0) / grow_dur)
    g = g * g * (3 - 2 * g)
    cv.sprite(_rgba(d['base'], np.ones((h, w), np.float32)), M)
    if name == 'crystal':
        k = len(d['comps'])
        for i, (lay, (ax, ay), _) in enumerate(d['comps']):
            gi = clamp01((g * 1.3 - i * 0.3 / max(1, k)) )
            s = 0.15 + 0.85 * gi
            cv.sprite(lay, M @ about(ax, ay, 0, 0.85 + 0.15 * gi, s), alpha=min(1, gi * 3))
        cv.glow(w / 2, h * 0.3, w * 0.25, hexc('#d8e8f0'), 0.12 * g, 1.0, M)
    elif name == 'fungus':
        k = len(d['comps'])
        for i, (lay, (ax, ay), _) in enumerate(d['comps']):
            gi = clamp01(g * 1.4 - i * 0.4 / max(1, k))
            s = 0.05 + 0.95 * gi
            cv.sprite(lay, M @ about(ax, ay, 0, s, s), alpha=min(1, gi * 4))
    else:
        pulse = g * (0.85 + 0.15 * np.sin(t * 6))
        cv.sprite(d['em'], M, alpha=pulse)
        cv.sprite(d['em'], M, alpha=0.6 * pulse, target='glow')
        cv.glow(w / 2, h / 2, w * 0.35, AMBER, 0.25 * pulse, 1.0, M)
    # feather the left/right panel edges into darkness
    for side in (-1, 1):
        x = 640 + side * w * sc / 2
        for j in range(6):
            cv.poly([(x - side * 12 * j, -50), (x + side * 900, -50), (x + side * 900, 800), (x - side * 12 * j, 800)], hexc('#0b0c0e'), 0.28)

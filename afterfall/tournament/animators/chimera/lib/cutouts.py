"""2D cut-out extraction from the channel's own creature reference sheets.
Only art regions are cropped (never labels/UI). Alpha is keyed against the
sheet's local background colour, then feathered at the crop border."""
import os
import numpy as np
import cv2
from .common import REFS, CACHE

# name: (sheet, box, key mode, border feather px)
CROPS = {
    'gb_side':  ('glassback', (757, 58, 1245, 252), 'dark', 6),
    'gb_plate': ('glassback', (936, 380, 1115, 518), 'none', 0),
    'wm_side':  ('weeping-mother', (278, 382, 416, 520), 'none', 0),
    'wm_sidek': ('weeping-mother', (278, 382, 416, 520), 'dark', 0),
    'wm_split': ('weeping-mother', (420, 382, 558, 520), 'none', 0),
    'wm_body':  ('weeping-mother', (522, 42, 778, 296), 'dark', 6),
    'wm_fung':  ('weeping-mother', (409, 616, 549, 752), 'none', 0),
    'lw_front': ('lantern-widow', (318, 50, 538, 290), 'light', 4),
    'lw_int':   ('lantern-widow', (807, 395, 955, 542), 'none', 0),
    'hs_34':    ('hollow-stag', (374, 452, 558, 628), 'none', 0),
    'hs_body':  ('hollow-stag', (548, 44, 768, 372), 'dark', 6),
    'hs_ant':   ('hollow-stag', (360, 52, 542, 152), 'dark', 4),
    'hs_rib':   ('hollow-stag', (592, 458, 720, 602), 'none', 0),
}


def _load(sheet):
    im = cv2.imread(os.path.join(REFS, sheet + '.png'), cv2.IMREAD_COLOR)
    return cv2.cvtColor(im, cv2.COLOR_BGR2RGB)


def _key(rgb, mode):
    f = rgb.astype(np.float32)
    h, w = f.shape[:2]
    if mode == 'none':
        return np.ones((h, w), np.float32)
    border = np.concatenate([f[:4].reshape(-1, 3), f[-4:].reshape(-1, 3), f[:, :4].reshape(-1, 3), f[:, -4:].reshape(-1, 3)])
    bg = np.median(border, 0)
    if mode == 'dark':
        # local bg (smooth) to follow vignetting of the sheet
        d = np.sqrt(((f - bg) ** 2).sum(-1))
        lum = f.mean(-1)
        a = np.clip((d - 10) / 22, 0, 1)
        a = np.maximum(a, np.clip((lum - bg.mean() - 8) / 20, 0, 1))
    else:  # light paper background, dark creature + yellow glow
        lum = f.mean(-1)
        sat = f.max(-1) - f.min(-1)
        a = np.clip((bg.mean() - lum - 28) / 40, 0, 1)
        a = np.maximum(a, np.clip((sat - 45) / 30, 0, 1))
    hard = (a > 0.5).astype(np.uint8)
    hard = cv2.morphologyEx(hard, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    k = 9 if mode == 'dark' else 3
    hard = cv2.morphologyEx(hard, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k)))
    # fill holes: flood from border
    ff = hard.copy()
    pad = np.zeros((h + 2, w + 2), np.uint8)
    inv = (1 - ff).astype(np.uint8)
    reach = np.zeros((h + 2, w + 2), np.uint8)
    reach[1:-1, 1:-1] = inv
    m2 = np.zeros((h + 4, w + 4), np.uint8)
    cv2.floodFill(reach, m2, (0, 0), 2)
    holes = (reach[1:-1, 1:-1] == 1)
    # only fill holes smaller than a fraction of the image (keep gaps between legs)
    n, lab, st, _ = cv2.connectedComponentsWithStats(holes.astype(np.uint8), 8)
    for i in range(1, n):
        if st[i, cv2.CC_STAT_AREA] < h * w * (0.02 if mode == 'dark' else 0.004):
            hard[lab == i] = 1
    # drop small islands (neighbouring sheet art)
    n, lab, st, _ = cv2.connectedComponentsWithStats(hard, 8)
    if n > 1:
        big = st[1:, cv2.CC_STAT_AREA].max()
        for i in range(1, n):
            if st[i, cv2.CC_STAT_AREA] < big * 0.02:
                hard[lab == i] = 0
    soft = np.where(hard > 0, np.maximum(a, 1.0 if mode == 'dark' else 0.0), a * 0).astype(np.float32)
    if mode == 'light':
        soft = np.where(hard > 0, np.clip(a * 1.3, 0, 1), 0).astype(np.float32)
    return cv2.GaussianBlur(soft, (3, 3), 0.8)


def _feather(a, px):
    if px <= 0:
        return a
    h, w = a.shape
    y = np.minimum(np.arange(h), np.arange(h)[::-1])[:, None]
    x = np.minimum(np.arange(w), np.arange(w)[::-1])[None, :]
    return a * np.clip(np.minimum(y, x) / px, 0, 1).astype(np.float32)


_mem = {}


def get(name):
    """Returns (rgb float32 0..1, alpha float32 0..1) at sheet resolution."""
    if name in _mem:
        return _mem[name]
    fn = os.path.join(CACHE, 'cut_' + name + '.npz')
    if os.path.exists(fn):
        d = np.load(fn)
        r = (d['rgb'], d['a'])
    else:
        sheet, (x0, y0, x1, y1), mode, fe = CROPS[name]
        rgb = _load(sheet)[y0:y1, x0:x1]
        a = _feather(_key(rgb, mode), fe)
        r = (rgb.astype(np.float32) / 255.0, a.astype(np.float32))
        np.savez(fn, rgb=r[0], a=r[1])
    _mem[name] = r
    return r


def scaled(name, scale, sharpen=0.6):
    """Upscaled cut-out (cubic + mild unsharp to keep facet edges crisp)."""
    k = (name, round(scale, 3))
    if k in _mem:
        return _mem[k]
    rgb, a = get(name)
    h, w = a.shape
    nw, nh = int(w * scale), int(h * scale)
    r2 = cv2.resize(rgb, (nw, nh), interpolation=cv2.INTER_CUBIC)
    if sharpen:
        bl = cv2.GaussianBlur(r2, (0, 0), 1.2 * scale / 2)
        r2 = np.clip(r2 + (r2 - bl) * sharpen, 0, 1)
    a2 = np.clip(cv2.resize(a, (nw, nh), interpolation=cv2.INTER_LINEAR), 0, 1)
    _mem[k] = (r2, a2)
    return r2, a2


def warp_layer(rgb, a, M, size):
    """Affine-warp an RGBA layer into a canvas of `size` (w,h)."""
    r = cv2.warpAffine(rgb, M, size, flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
    al = cv2.warpAffine(a, M, size, flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
    return r, al


def comp(dst, rgb, a):
    a3 = a[..., None]
    return dst * (1 - a3) + rgb * a3

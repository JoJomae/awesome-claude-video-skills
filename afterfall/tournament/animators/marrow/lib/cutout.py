"""Cut creatures out of the reference sheets (GrabCut + colour hints) and cache RGBA puppets."""
import os, numpy as np, cv2
from PIL import Image

REFS = os.path.join(os.path.dirname(__file__), '..', '..', '..', '..', 'creature-refs')
CACHE = '/tmp/afterfall-marrow/cache'
UP = 2  # upscale factor applied to every cut

# name: (sheet, crop box in sheet px, extra sure-background polys in sheet px)
SPECS = {
    'glassback': ('glassback.png', (752, 55, 1250, 240), []),
    'mother':    ('weeping-mother.png', (500, 35, 790, 292), [[(762, 35), (790, 35), (790, 160), (762, 160)]]),
    'widow':     ('lantern-widow.png', (305, 42, 548, 292), []),
    'stag':      ('hollow-stag.png', (545, 42, 740, 376), []),
}


def _bg_model(img):
    """estimate background colour from the crop border"""
    b = np.concatenate([img[:4].reshape(-1, 3), img[-4:].reshape(-1, 3), img[:, :4].reshape(-1, 3), img[:, -4:].reshape(-1, 3)])
    return np.median(b, axis=0)


def cut(name, force=False):
    out = os.path.join(CACHE, f'{name}_cut.png')
    if os.path.exists(out) and not force:
        return np.array(Image.open(out))
    sheet, box, bgpolys = SPECS[name]
    src = Image.open(os.path.join(REFS, sheet)).convert('RGB')
    crop = src.crop(box)
    crop = crop.resize((crop.width * UP, crop.height * UP), Image.LANCZOS)
    img = np.array(crop)
    h, w = img.shape[:2]
    f = img.astype(np.float32)
    warm = (f[..., 0] - f[..., 2]) + (f[..., 0] - f[..., 1])   # sheet bg is blue slate, creatures are warm/neutral
    warm = cv2.GaussianBlur(warm, (0, 0), 0.8)
    mask = np.full((h, w), cv2.GC_PR_BGD, np.uint8)
    if name != 'widow':
        mask[warm > -9] = cv2.GC_PR_FGD
        mask[warm > -2] = cv2.GC_FGD
        mask[warm < -15] = cv2.GC_BGD
    else:
        bgc = _bg_model(f)
        diff = np.linalg.norm(f - bgc, axis=2)
        mask[diff > 40] = cv2.GC_PR_FGD
        mask[diff > 85] = cv2.GC_FGD
        # light paper sheet: saturated yellow is sure fg, dark brown legs are sure fg
        hsv = cv2.cvtColor(img, cv2.COLOR_RGB2HSV)
        lum = img.mean(axis=2)
        mask[(hsv[..., 1] > 90) & (hsv[..., 2] > 120)] = cv2.GC_FGD
        mask[lum < 110] = cv2.GC_FGD
        # ground shadow strip is background
        mask[int(h * 0.93):] = cv2.GC_BGD
        # abdomen ellipse interior is fg (translucent shell looks like paper)
        yy, xx = np.mgrid[0:h, 0:w]
        cx, cy, rx, ry = (422 - 305) * UP, (97 - 42) * UP, 37 * UP, 37 * UP
        ell = ((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2 < 1
        mask[ell] = cv2.GC_FGD
    mask[:3] = cv2.GC_BGD; mask[-3:] = cv2.GC_BGD; mask[:, :3] = cv2.GC_BGD; mask[:, -3:] = cv2.GC_BGD
    for poly in bgpolys:
        p = np.array([((x - box[0]) * UP, (y - box[1]) * UP) for x, y in poly], np.int32)
        cv2.fillPoly(mask, [p], cv2.GC_BGD)
    bgd = np.zeros((1, 65), np.float64); fgd = np.zeros((1, 65), np.float64)
    cv2.grabCut(img[..., ::-1].copy(), mask, None, bgd, fgd, 6, cv2.GC_INIT_WITH_MASK)
    fg = ((mask == cv2.GC_FGD) | (mask == cv2.GC_PR_FGD)).astype(np.uint8)
    # keep the largest connected components (drop specks / neighbour fragments)
    n, lab, stats, _ = cv2.connectedComponentsWithStats(fg, 8)
    keep = np.zeros_like(fg)
    if n > 1:
        areas = stats[1:, cv2.CC_STAT_AREA]
        big = areas.max()
        for i, a in enumerate(areas, 1):
            if a > big * 0.02:
                keep[lab == i] = 1
    fg = keep
    # fill small holes
    inv = 1 - fg
    n, lab, stats, _ = cv2.connectedComponentsWithStats(inv, 4)
    for i in range(1, n):
        if stats[i, cv2.CC_STAT_AREA] < 60 and stats[i, cv2.CC_STAT_LEFT] > 0:
            fg[lab == i] = 1
    a = cv2.GaussianBlur(fg.astype(np.float32), (0, 0), 0.9)
    a = np.clip((a - 0.15) / 0.7, 0, 1)
    if name != 'widow':
        # soft matte from warmth on the edge band so dark fur fringes keep their shape
        soft = np.clip((warm + 15) / 10, 0, 1)
        edge = cv2.dilate(fg, np.ones((5, 5), np.uint8)) - cv2.erode(fg, np.ones((5, 5), np.uint8))
        a = np.where(edge > 0, np.minimum(np.maximum(a, soft * 0.0 + a), soft + 0.15), a)
        a = np.clip(a, 0, 1)
    if name == 'widow':
        yy, xx = np.mgrid[0:h, 0:w]
        cx, cy, rx, ry = (422 - 305) * UP, (97 - 42) * UP, 38 * UP, 38 * UP
        ell = ((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2 < 1
        hsv = cv2.cvtColor(img, cv2.COLOR_RGB2HSV)
        pale = (img.mean(axis=2) > 140) & (hsv[..., 1] < 50)
        a[pale & ~ell] = 0          # paper showing between leg spines
        # paper seen through the translucent shell -> dark glassy membrane tinted amber
        sh = pale & ell
        img = img.copy()
        img[sh] = (img[sh] * np.array([0.42, 0.36, 0.26])).astype(np.uint8)
    rgba = np.dstack([img, (a * 255).astype(np.uint8)])
    os.makedirs(CACHE, exist_ok=True)
    Image.fromarray(rgba).save(out)
    return rgba


def to_sheet_px(name, x, y):
    """sheet coordinate -> cutout pixel coordinate"""
    box = SPECS[name][1]
    return ((x - box[0]) * UP, (y - box[1]) * UP)


if __name__ == '__main__':
    import sys
    for n in (sys.argv[1:] or SPECS):
        r = cut(n, force=True)
        a = r[..., 3:4] / 255.0
        for nm, bg in (('mag', (255, 0, 255)), ('blk', (20, 24, 33))):
            comp = (r[..., :3] * a + np.array(bg) * (1 - a)).astype(np.uint8)
            Image.fromarray(comp).save(f'/tmp/afterfall-marrow/view/cut_{n}_{nm}.png')
        print(n, r.shape)

"""Vector-trace creature art from the AFTERFALL reference sheets into faceted,
outline-free polygons (SLIC superpixels -> straight-edged facets).
Output: JSON {name: {w,h,base:[d...], polys:[[d, fill, glow]...]}}"""
import cv2, numpy as np, json, sys, os
from scipy import ndimage as ndi
from skimage.segmentation import slic
from skimage import graph as skgraph
REF = os.path.join(os.path.dirname(__file__), '../../../creature-refs/')
OUT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/afterfall-vellum/build/creatures.json'

# name: (sheet, crop box, scale, facet size px (in scaled space), mask threshold, masked?)
JOBS = {
 'glassback':   ('glassback.png', (750, 55, 1250, 228), 3, 15, 10, True),
 'mother':      ('weeping-mother.png', (495, 35, 770, 292), 3, 13, 10, True),
 'widow':       ('lantern-widow.png', (310, 40, 545, 279), 3, 11, 22, True),
 'widow_hang':  ('lantern-widow.png', (470, 661, 660, 799), 5, 10, 40, True),
 'stag':        ('hollow-stag.png', (540, 45, 780, 362), 3, 11, 9, True),
 # macro detail panels (full rect, no mask)
 'm_crystal':   ('glassback.png', (533, 380, 755, 520), 4, 13, 0, False),
 'm_fungus':    ('weeping-mother.png', (407, 612, 553, 762), 5, 15, 0, False),
 'm_abdomen':   ('lantern-widow.png', (805, 393, 958, 545), 5, 15, 0, False),
 'm_antler':    ('hollow-stag.png', (378, 458, 556, 600), 4, 12, 0, False),
}

MERGES = {'glassback': 12, 'mother': 12, 'widow_hang': 7, 'stag': 7, 'm_crystal': 10, 'm_fungus': 10, 'm_abdomen': 10, 'm_antler': 9}

def mask_for(im, th):
    lab = cv2.cvtColor(cv2.GaussianBlur(im, (5, 5), 0), cv2.COLOR_BGR2LAB).astype(float)
    border = np.concatenate([lab[:3].reshape(-1, 3), lab[-3:].reshape(-1, 3),
                             lab[:, :3].reshape(-1, 3), lab[:, -3:].reshape(-1, 3)])
    bg = np.median(border, 0)
    mask_for.bg = bg
    d = np.sqrt(((lab - bg) ** 2).sum(-1))
    m = (d > th).astype(np.uint8)
    if th >= 30:  # light paper sheet: ink = darker than paper, or saturated (glow); no hole filling
        chroma = np.sqrt((lab[..., 1] - 128) ** 2 + (lab[..., 2] - 128) ** 2)
        m = ((lab[..., 0] < bg[0] - th) | (chroma > 22)).astype(np.uint8)
        lbl, n = ndi.label(m); sizes = ndi.sum(m, lbl, range(1, n + 1))
        return np.isin(lbl, 1 + np.where(sizes > 40)[0]).astype(np.uint8)
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((2, 2), np.uint8))
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8))
    # fill only small holes (keep gaps between legs open)
    holes = ndi.binary_fill_holes(m) & ~m.astype(bool)
    hl, hn = ndi.label(holes)
    if hn:
        hs = ndi.sum(holes, hl, range(1, hn + 1))
        m[np.isin(hl, 1 + np.where(hs < 250)[0])] = 1
    lbl, n = ndi.label(m)
    sizes = ndi.sum(m, lbl, range(1, n + 1))
    return np.isin(lbl, 1 + np.where(sizes > 120)[0]).astype(np.uint8)

def path(cnt):
    pts = cnt.reshape(-1, 2)
    return 'M' + 'L'.join(f'{x},{y}' for x, y in pts) + 'Z'

def hexc(c):
    b, g, r = [int(max(0, min(255, v))) for v in c]
    return f'#{r:02x}{g:02x}{b:02x}'

def trace(sheet, box, S, facet, th, masked):
    x0, y0, x1, y1 = box
    src = cv2.imread(REF + sheet)[y0:y1, x0:x1]
    m = mask_for(src, th) if masked else np.ones(src.shape[:2], np.uint8)
    big = cv2.resize(src, None, fx=S, fy=S, interpolation=cv2.INTER_CUBIC)
    big = cv2.bilateralFilter(big, 7, 30, 5)
    mb = cv2.resize(m * 255, None, fx=S, fy=S, interpolation=cv2.INTER_LINEAR)
    mb = (cv2.GaussianBlur(mb, (5, 5), 0) > 127).astype(np.uint8)
    H, W = mb.shape
    nseg = max(50, int(mb.sum() / facet ** 2))
    rgb = cv2.cvtColor(big, cv2.COLOR_BGR2RGB)
    seg = slic(rgb, n_segments=nseg, compactness=12, mask=mb.astype(bool), start_label=1, enforce_connectivity=True)
    hsv = cv2.cvtColor(big, cv2.COLOR_BGR2HSV)
    MERGE = MERGES.get(trace.cur, float(os.environ.get('MERGE', '0')))
    labf = cv2.cvtColor(big, cv2.COLOR_BGR2LAB).astype(float)
    if MERGE > 0:
        # merge superpixels into large planes (region adjacency graph on mean Lab colour);
        # glow regions never merge with non-glow ones
        g = skgraph.rag_mean_color(labf, seg, mode='distance')
        seg = skgraph.cut_threshold(seg, g, MERGE, in_place=False) + 1
        seg[mb == 0] = 0
    polys = []
    keep = np.zeros_like(mb)
    labbig = cv2.cvtColor(big, cv2.COLOR_BGR2LAB).astype(float)
    bg = getattr(mask_for, 'bg', None) if masked else None
    eps = (0.9 * S if facet > 12 else 0.7 * S) * (2.2 if MERGE > 0 else 1)
    for lab in range(1, seg.max() + 1):
        sm = (seg == lab).astype(np.uint8)
        if sm.sum() < 6: continue
        col = np.median(big[sm > 0], 0)
        cy_ = np.nonzero(sm)[0].mean()
        hv = np.median(hsv[sm > 0], 0)
        glow = 1 if (hv[1] > 110 and hv[2] > 140 and 8 < hv[0] < 35) else 0
        if bg is not None and not glow:
            dl = np.sqrt(((np.median(labbig[sm > 0], 0) - bg) ** 2).sum())
            if dl < th + 3: continue
            if th < 20 and np.median(labbig[sm > 0][:, 0]) < 22 * 2.55 / 2.55 and cy_ > 0.8 * H: continue  # cast ground shadow
            if th >= 20 and hv[2] > 120 and hv[1] < 70: continue  # light-paper sheet: drop paper rim
        keep[sm > 0] = 1
        cnts, _ = cv2.findContours(sm, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        for c in cnts:
            if cv2.contourArea(c) < 4: continue
            a = cv2.approxPolyDP(c, eps, True)
            if len(a) < 3: continue
            polys.append([path(a), hexc(col), glow])
    if MERGE > 0:
        # second tone per plane: hard shadow + lit sliver polygons where pixels depart from the plane colour,
        # which keeps teeth, claws, crystal edges and fungus shelves crisp
        Lc = labf[..., 0]
        meanL = np.zeros_like(Lc)
        for lab in np.unique(seg):
            if lab == 0: continue
            m_ = seg == lab; meanL[m_] = np.median(Lc[m_])
        for sign, thr, minA in ((1, 26, 10 * S * S), (-1, 22, 14 * S * S)):
            dm = (((Lc - meanL) * sign) > thr) & (keep > 0)
            dm = cv2.morphologyEx(dm.astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
            cnts, _ = cv2.findContours(dm, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            for c in cnts:
                if cv2.contourArea(c) < minA: continue
                cm = np.zeros_like(dm); cv2.drawContours(cm, [c], -1, 1, -1)
                col = np.median(big[cm > 0], 0)
                a = cv2.approxPolyDP(c, 0.8 * S, True)
                if len(a) >= 3: polys.append([path(a), hexc(col), 0])
    # accent layer: small bright glow bits (eyes, organisms) that superpixels would average away
    v = hsv[..., 2].astype(int); s = hsv[..., 1].astype(int); hh = hsv[..., 0].astype(int)
    acc = ((s > 105) & (v > 125) & (hh > 8) & (hh < 35) & (mb > 0)).astype(np.uint8)
    acc = cv2.morphologyEx(acc, cv2.MORPH_OPEN, np.ones((2, 2), np.uint8))
    cnts, _ = cv2.findContours(acc, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    for c in cnts:
        if cv2.contourArea(c) < 6: continue
        if cv2.contourArea(c) > 0.02 * H * W: continue  # big glow fields stay as planes
        cm = np.zeros_like(acc); cv2.drawContours(cm, [c], -1, 1, -1)
        col = np.percentile(big[cm > 0], 80, axis=0)
        a = cv2.approxPolyDP(c, 0.6 * S, True)
        if len(a) >= 3: polys.append([path(a), hexc(col), 2])
    base = []
    if masked:
        if th >= 30: keep = mb.copy()  # thin-limbed paper-sheet trace: silhouette straight from the ink mask
        else: keep = cv2.morphologyEx(keep, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
        holes = ndi.binary_fill_holes(keep) & ~keep.astype(bool)
        hl, hn = ndi.label(holes)
        if hn:
            hs = ndi.sum(holes, hl, range(1, hn + 1))
            if th < 30: keep[np.isin(hl, 1 + np.where(hs < 2500)[0])] = 1
        cnts, _ = cv2.findContours(keep, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_SIMPLE)
        dark = np.percentile(big[keep > 0], 20, axis=0)
        for c in cnts:
            if abs(cv2.contourArea(c)) < 20: continue
            base.append(path(cv2.approxPolyDP(c, 0.6 * S, True)))
        basecol = hexc(dark)
    else:
        basecol = hexc(np.median(big.reshape(-1, 3), 0))
        base.append(f'M0,0L{W},0L{W},{H}L0,{H}Z')
    return dict(w=W, h=H, base=base, basecol=basecol, polys=polys, n=len(polys), clip=th >= 30)

def preview(d, fn):
    img = np.full((d['h'], d['w'], 3), 40, np.uint8)
    def pts(p): return np.array([[float(v) for v in q.split(',')] for q in p[1:-1].split('L')], np.int32)
    bc = tuple(int(d['basecol'][i:i+2], 16) for i in (5, 3, 1))
    cv2.fillPoly(img, [pts(b) for b in d['base']], bc)
    for p, c, g in d['polys']:
        col = tuple(int(c[i:i+2], 16) for i in (5, 3, 1))
        cv2.fillPoly(img, [pts(p)], col); cv2.polylines(img, [pts(p)], True, col, 2)
    cv2.imwrite(fn, img)

if __name__ == '__main__':
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    only = sys.argv[2:] if len(sys.argv) > 2 else list(JOBS)
    res = json.load(open(OUT)) if os.path.exists(OUT) and len(sys.argv) > 2 else {}
    for k in only:
        trace.cur = k
        res[k] = trace(*JOBS[k])
        print(k, res[k]['w'], res[k]['h'], res[k]['n'])
        if os.environ.get('PREVIEW'): preview(res[k], f'/tmp/afterfall-vellum/prev_{k}.png')
    json.dump(res, open(OUT, 'w'))
    print('bytes', os.path.getsize(OUT))

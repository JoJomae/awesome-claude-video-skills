#!/usr/bin/env python3
"""Film-level foot-lock check (Warden rule 38): run on the RENDERED mp4, not the test rig.

usage: footlock_film.py <render.mp4> <joints.json> <out_dir> [--fps 30]

joints.json comes from `node mtest.js <build> <dir> film <t0> <t1> 30` over the walk shot (t0 frame-aligned).
It holds, per frame, the screen-pixel positions of invisible debug markers laid out by the browser:
  walk22:f<leg>:<lock>:<ankle|heel|toe>   foot pivots (lock = heel / flat / toe while in stance, swing otherwise)
  ground:<i>                              world-anchored points on the road
  root                                    the walker's root on the road
For every stance lock phase (>= 3 frames) it compares the pivot's screen motion with the motion of the nearest
ground anchor (the ground under the foot), and normalises the slide by how far he travelled over the ground:
  slide% = |d_pivot - d_ground| / |d_root - d_ground|   (0% = locked, 100% = treadmill). PASS <= 5% (or <= 1 px).
Through-frame test: his root must cross the screen by >= 50% of his travel over the ground in every phase. A camera
locked to the walker over a featureless road reads as walking on the spot even when the feet are geometrically locked
(Warden v2, 2:37.3-2:40.9). (Measuring the road pixels themselves does not work: the screen-space paper texture
jitters 1-2 px every frame and dominates phase correlation, and boot prints repeat every step, so they alias.)
Geometry gives d_pivot; the mp4 gives it independently by tracking the boot (normalised cross-correlation,
sub-pixel) through each 'flat' phase in the actual encoded frames. Both must pass.
Writes report.json and footlock_sheet.png (mp4 crops with the predicted and tracked pivot marked).
"""
import json, sys, os, subprocess, argparse
import numpy as np
from PIL import Image, ImageDraw

ap = argparse.ArgumentParser(); ap.add_argument('mp4'); ap.add_argument('joints'); ap.add_argument('out'); ap.add_argument('--fps', type=float, default=30)
ap.add_argument('--limit', type=float, default=5.0)
ap.add_argument('--through', type=float, default=50.0)
A = ap.parse_args(); os.makedirs(A.out, exist_ok=True)
J = json.load(open(A.joints))

def frame_at(n):
    # accurate seek: the first frame with pts >= (n - 0.25)/fps is frame n
    r = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{(n - 0.25) / A.fps:.6f}', '-i', A.mp4, '-frames:v', '1', '-f', 'rawvideo', '-pix_fmt', 'gray', '-'], capture_output=True)
    return np.frombuffer(r.stdout, np.uint8).reshape(720, 1280).astype(np.float32)

cache = {}
def F(n):
    if n not in cache: cache[n] = frame_at(n)
    return cache[n]

def track(n0, n1s, xy, preds, half=7, search=6):
    """Find the boot patch (taken from frame n0 at xy) in each frame of n1s by NCC, searching +-search px around where the
    geometry predicts it (preds). The pixel measurement is independent: if the encoded boot is not where the geometry says,
    the match lands elsewhere and the slide shows up. Returns list of (x, y, ncc)."""
    x, y = int(round(xy[0])), int(round(xy[1]))
    T = F(n0)[y - half:y + half + 1, x - half:x + half + 1]; T = (T - T.mean()) / (T.std() + 1e-6)
    out = []
    for n, pr in zip(n1s, preds):
        ox, oy = pr[0] - xy[0], pr[1] - xy[1]; cx, cy = x + int(round(ox)), y + int(round(oy)); x0, y0 = cx, cy
        I = F(n); best = None
        S = np.full((2 * search + 1, 2 * search + 1), -9.0)
        for dy in range(-search, search + 1):
            for dx in range(-search, search + 1):
                P = I[cy + dy - half:cy + dy + half + 1, cx + dx - half:cx + dx + half + 1]
                if P.shape != T.shape: continue
                P = (P - P.mean()) / (P.std() + 1e-6); S[dy + search, dx + search] = (P * T).mean()
        j, i = np.unravel_index(np.argmax(S), S.shape)
        def sub(a, b, c): d = a - 2 * b + c; return 0.0 if abs(d) < 1e-9 else 0.5 * (a - c) / d
        sx = sub(S[j, i - 1], S[j, i], S[j, i + 1]) if 0 < i < S.shape[1] - 1 else 0
        sy = sub(S[j - 1, i], S[j, i], S[j + 1, i]) if 0 < j < S.shape[0] - 1 else 0
        out.append((x0 + (i - search) + sx, y0 + (j - search) + sy, float(S[j, i])))
    return out

def blur(a, r=3, n=2):
    for _ in range(n):
        for ax in (0, 1):
            c = np.cumsum(np.pad(a, [(r + 1, r) if i == ax else (0, 0) for i in (0, 1)], mode='edge'), axis=ax)
            a = (np.take(c, range(2 * r + 1, c.shape[ax]), axis=ax) - np.take(c, range(0, c.shape[ax] - 2 * r - 1), axis=ax)) / (2 * r + 1)
    return a

def phase_shift(a, b):
    """Translation of b relative to a (px) by phase correlation (grain-suppressing blur, Hann window, sub-pixel peak)."""
    a, b = blur(a), blur(b)
    w = np.outer(np.hanning(a.shape[0]), np.hanning(a.shape[1]))
    A_, B_ = np.fft.fft2((a - a.mean()) * w), np.fft.fft2((b - b.mean()) * w)
    R = B_ * np.conj(A_); R /= np.abs(R) + 1e-9; r = np.fft.ifft2(R).real
    j, i = np.unravel_index(np.argmax(r), r.shape)
    def sub(m, c, p): d = m - 2 * c + p; return 0.0 if abs(d) < 1e-9 else 0.5 * (m - p) / d
    H, W_ = r.shape
    sx = sub(r[j, (i - 1) % W_], r[j, i], r[j, (i + 1) % W_]); sy = sub(r[(j - 1) % H, i], r[j, i], r[(j + 1) % H, i])
    dx = i + sx if i <= W_ // 2 else i + sx - W_; dy = j + sy if j <= H // 2 else j + sy - H
    return np.array([dx, dy])

# collect per-frame per-leg pivot positions
nframe = [int(round(fr['t'] * A.fps)) for fr in J]
segs = []
for leg in ('f0', 'f1'):
    cur = None
    for k, fr in enumerate(J):
        pts = fr['pts']; key = next((kk for kk in pts if kk.startswith(f'walk22:{leg}:') and kk.endswith(':ankle')), None)
        lock = key.split(':')[2] if key else None
        if lock in ('heel', 'flat', 'toe'):
            if cur and cur['lock'] == lock and cur['k1'] == k - 1: cur['k1'] = k
            else:
                cur = {'leg': leg, 'lock': lock, 'k0': k, 'k1': k}; segs.append(cur)
        else: cur = None
segs = [s for s in segs if s['k1'] - s['k0'] >= 2]
piv = {'heel': 'heel', 'flat': 'ankle', 'toe': 'toe'}
rows = []
for s in segs:
    k0, k1 = s['k0'], s['k1']; nm = f"walk22:{s['leg']}:{s['lock']}:{piv[s['lock']]}"
    p0, p1 = np.array(J[k0]['pts'][nm]), np.array(J[k1]['pts'][nm])
    g = min((kk for kk in J[k0]['pts'] if kk.startswith('ground:')), key=lambda kk: np.hypot(*(np.array(J[k0]['pts'][kk]) - p0)))
    g0, g1 = np.array(J[k0]['pts'][g]), np.array(J[k1]['pts'][g])
    r0, r1 = np.array(J[k0]['pts']['root']), np.array(J[k1]['pts']['root'])
    trav = np.hypot(*((r1 - r0) - (g1 - g0))); dg = g1 - g0
    geo = np.hypot(*((p1 - p0) - dg))
    # worst frame within the phase too
    worst = max(np.hypot(*((np.array(J[k]['pts'][nm]) - p0) - (np.array(J[k]['pts'][g]) - g0))) for k in range(k0, k1 + 1))
    thr = 100 * float(np.hypot(*(r1 - r0))) / max(trav, 1e-6)   # how much of his travel shows as screen motion of his root
    ga0, gb0 = np.array(J[k0]['pts']['ground:0']), np.array(J[k0]['pts']['ground:39']); ga1, gb1 = np.array(J[k1]['pts']['ground:0']), np.array(J[k1]['pts']['ground:39'])
    zoom = float(np.hypot(*(gb1 - ga1)) / max(1e-6, np.hypot(*(gb0 - ga0))) - 1)   # camera scale change over the phase (crane / push)
    zr = 100 * zoom / max(1e-6, J[k1]['t'] - J[k0]['t'])   # camera scale change, % per second
    row = {'through_frame_pct': round(thr, 1), 'zoom_pct': round(100 * zoom, 2), 'zoom_pct_s': round(zr, 2), 'k0': k0, 'leg': s['leg'], 'lock': s['lock'], 't0': round(J[k0]['t'], 3), 't1': round(J[k1]['t'], 3), 'frames': k1 - k0 + 1,
           'ground_px': round(float(np.hypot(*dg)), 2), 'pivot_px': round(float(np.hypot(*(p1 - p0))), 2), 'travel_px': round(float(trav), 2),
           'geo_slide_px': round(float(geo), 2), 'geo_worst_px': round(float(worst), 2), 'geo_slide_pct': round(100 * float(worst) / max(trav, 1e-6), 2)}
    if s['lock'] == 'flat':
        a0 = np.array(J[k0]['pts'][f"walk22:{s['leg']}:flat:ankle"]); bc = a0 + np.array([0, 2.0])   # boot centre, just under the ankle
        if F(nframe[k0]).std() < 8: rows.append(row); continue        # shot fade-in: nothing to track
        if not (40 < a0[0] < 1240 and 40 < a0[1] < 680): rows.append(row); continue   # foot leaving frame
        preds = [np.array(J[k]['pts'][f"walk22:{s['leg']}:flat:ankle"]) + np.array([0, 2.0]) for k in range(k0, k1 + 1)]
        tr = track(nframe[k0], [nframe[k] for k in range(k0, k1 + 1)], bc, preds)
        m = np.array([[t[0], t[1]] for t in tr]); d = m - m[0]
        gd = np.array([np.array(J[k]['pts'][g]) - g0 for k in range(k0, k1 + 1)])
        mw = float(np.max(np.hypot(*(d - gd).T)))
        row.update({'mp4_worst_px': round(mw, 2), 'mp4_slide_pct': round(100 * mw / max(trav, 1e-6), 2), 'ncc_min': round(min(t[2] for t in tr), 3),
                    'track': [[round(float(x), 2), round(float(y), 2)] for x, y in m]})
    rows.append(row)

def ok(r):
    if r['travel_px'] < 1.0: return True   # nothing to measure (no travel)
    good = r['geo_slide_pct'] <= A.limit or r['geo_worst_px'] <= 1.0
    if 'mp4_slide_pct' in r: good = good and (r['mp4_slide_pct'] <= A.limit or r['mp4_worst_px'] <= 1.0)
    # treadmill guard: a camera that tracks him WITHOUT zooming leaves him on the spot over an unchanging frame -> fail.
    # During a crane/push (>= 3% scale change per second) the whole world visibly rescales; reported as a warning instead.
    r['warn'] = ''
    if r['through_frame_pct'] < A.through:
        if abs(r['zoom_pct_s']) >= 3.0: r['warn'] = 'held on screen by a zooming camera'
        else: good = False
    return good
for r in rows: r['pass'] = bool(ok(r))
rep = {'mp4': A.mp4, 'limit_pct': A.limit, 'phases': len(rows), 'flat_phases_tracked': sum('mp4_slide_pct' in r for r in rows),
       'fail': [r for r in rows if not r['pass']], 'warnings': sum(1 for r in rows if r['warn']), 'max_geo_slide_pct': max(r['geo_slide_pct'] for r in rows),
       'max_mp4_slide_pct': max((r['mp4_slide_pct'] for r in rows if 'mp4_slide_pct' in r), default=None),
       'max_mp4_worst_px': max((r['mp4_worst_px'] for r in rows if 'mp4_worst_px' in r), default=None), 'rows': rows}
json.dump(rep, open(os.path.join(A.out, 'report.json'), 'w'), indent=1)
# sheet: first/last frame crops of each tracked flat phase, predicted pivot (red) and tracked boot (green)
tiles = []
for r in rows:
    if 'track' not in r: continue
    k0 = r['k0']; k1 = k0 + r['frames'] - 1
    for k, tr in ((k0, r['track'][0]), (k1, r['track'][-1])):
        im = Image.fromarray(F(nframe[k]).astype(np.uint8)).convert('RGB'); a = J[k]['pts'][f"walk22:{r['leg']}:flat:ankle"]
        x, y = int(a[0]), int(a[1]); c = im.crop((x - 40, y - 60, x + 40, y + 20)).resize((240, 240), Image.NEAREST); d = ImageDraw.Draw(c)
        def mark(px, py, col): u, v = (px - (x - 40)) * 3, (py - (y - 60)) * 3; d.ellipse([u - 4, v - 4, u + 4, v + 4], outline=col, width=2)
        mark(a[0], a[1], (255, 0, 0)); mark(tr[0], tr[1] - 2, (0, 255, 0))
        d.rectangle([0, 0, 239, 14], fill=(0, 0, 0)); d.text((3, 2), f"{J[k]['t']:.2f}s {r['leg']} {'PASS' if r['pass'] else 'FAIL'} {r['mp4_slide_pct']}%", fill=(255, 220, 120))
        tiles.append(c)
if tiles:
    cols = 8; rws = (len(tiles) + cols - 1) // cols; sh = Image.new('RGB', (cols * 240, rws * 240), (20, 20, 20))
    for i, c in enumerate(tiles): sh.paste(c, ((i % cols) * 240, (i // cols) * 240))
    sh.save(os.path.join(A.out, 'footlock_sheet.png'))
print(json.dumps({k: rep[k] for k in rep if k not in ('rows', 'fail')}), 'FAILS:', len(rep['fail']))
for r in rows: print(r['leg'], r['lock'], r['t0'], r['t1'], 'ground', r['ground_px'], 'pivot', r['pivot_px'], 'travel', r['travel_px'], 'geo%', r['geo_slide_pct'], 'mp4%', r.get('mp4_slide_pct'), 'ncc', r.get('ncc_min'), 'thru%', r['through_frame_pct'], 'zoom%/s', r['zoom_pct_s'], r['warn'] or '-', 'PASS' if r['pass'] else 'FAIL')
sys.exit(1 if rep['fail'] else 0)

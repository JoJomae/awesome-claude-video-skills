"""Creature cut-out rigs built from the reference-sheet art (cutout.py) with jointed parts.

Coordinates are cutout pixels (sheet crop x2)."""
import numpy as np, cv2
from engine import about, aff, apply, AMBER, hexc
from cutout import cut


def poly_mask(shape, pts, feather=1.5):
    m = np.zeros(shape[:2], np.uint8)
    cv2.fillPoly(m, [np.round(np.array(pts) * 8).astype(np.int32)], 255, cv2.LINE_AA, shift=3)
    m = m.astype(np.float32) / 255
    if feather:
        m = cv2.GaussianBlur(m, (0, 0), feather)
    return m


class Rig:
    """parts: list of dict(name, poly, pivot, parent=None, collar=0, fill=None)
    - collar: radius around pivot that stays in the base layer (hides the seam)
    - fill: colour the vacated base pixels take (e.g. dark mouth/throat) instead of going transparent"""

    def __init__(self, name, parts, prep=None):
        img = cut(name).astype(np.float32) / 255.0
        img[..., :3] = np.clip(img[..., :3] + 0.6 * (img[..., :3] - cv2.GaussianBlur(img[..., :3], (0, 0), 1.3)), 0, 1)
        if prep:
            img = prep(img)
        self.img = img
        h, w = img.shape[:2]
        self.parts = []
        base = img.copy()
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        claimed = np.zeros((h, w), np.float32)
        # children first so a parent's layer excludes its children
        for p in reversed(parts):
            m = poly_mask(img.shape, p['poly']) * (1 - claimed)
            layer = img.copy()
            layer[..., 3] *= m
            claimed = np.maximum(claimed, m)
            px, py = p['pivot']
            if p.get('fill') is not None:
                f = np.asarray(p['fill'], np.float32)
                base[..., :3] = base[..., :3] * (1 - m[..., None]) + f * m[..., None]
            else:
                keep = np.clip((p.get('collar', 0) - np.hypot(xx - px, yy - py)) / 6.0, 0, 1)
                base[..., 3] *= 1 - m * (1 - keep)
            self.parts.insert(0, dict(p, layer=layer))
        self.base = base
        self.h, self.w = h, w
        full = np.maximum(img[..., 3], 1e-4)
        self.full_a = img[..., 3].copy()
        self.base_m = np.clip(base[..., 3] / full, 0, 1).astype(np.float32)
        for p in self.parts:
            p['m'] = np.clip(p['layer'][..., 3] / full, 0, 1).astype(np.float32)

    def draw(self, cv, M, pose=None, depth=1.0, under=None, rim=None, **kw):
        """pose: {part: (rot_deg, sx, sy)}; under: callback(cv, M) drawn between parts-behind and base"""
        pose = pose or {}
        T = {}
        behind = [p for p in self.parts if p.get('behind')]
        front = [p for p in self.parts if not p.get('behind')]

        def tf(p):
            r = pose.get(p['name'], (0, 1, 1))
            if not isinstance(r, tuple):
                r = (r, 1, 1)
            L = about(p['pivot'][0], p['pivot'][1], r[0], r[1], r[2])
            par = p.get('parent')
            if par:
                L = T[par] @ L
            T[p['name']] = L
            return L

        for p in self.parts:
            tf(p)
        for p in behind:
            cv.sprite(p['layer'], M @ T[p['name']], depth, **kw)
        if under:
            under(cv, M)
        cv.sprite(self.base, M, depth, **kw)
        for p in front:
            cv.sprite(p['layer'], M @ T[p['name']], depth, **kw)
        if rim is not None:
            cv.rim_from(self.full_a, self.base_m, M, depth, rim)
            for p in self.parts:
                cv.rim_from(self.full_a, p['m'], M @ T[p['name']], depth, rim)
        return T


_R = {}


def glassback():
    if 'g' not in _R:
        _R['g'] = Rig('glassback', [
            dict(name='head', poly=[(0, 88), (178, 84), (205, 118), (206, 200), (190, 236), (0, 252)], pivot=(200, 168), collar=46),
        ])
    return _R['g']


GLASS_EYE = (87, 145)


def mother():
    if 'm' not in _R:
        dark = hexc('#120b0b')
        _R['m'] = Rig('mother', [
            dict(name='head', poly=[(66, 40), (186, 26), (204, 112), (176, 168), (162, 226), (92, 228), (64, 150)], pivot=(182, 140), fill=hexc('#2b211f')),
            dict(name='jaw', parent='head', poly=[(86, 168), (100, 160), (125, 163), (150, 158), (158, 176), (150, 206), (120, 219), (98, 212)], pivot=(153, 152), fill=dark),
            dict(name='jaw2', parent='jaw', poly=[(84, 166), (114, 162), (120, 185), (118, 220), (96, 216), (84, 188)], pivot=(116, 172)),
        ])
    return _R['m']


MOTHER_EYES = [(131, 92)]


def stag():
    if 's' not in _R:
        _R['s'] = Rig('stag', [
            dict(name="head", poly=[(0, 0), (390, 0), (390, 140), (262, 168), (214, 186), (196, 236), (160, 306), (88, 306), (88, 196), (0, 172)], pivot=(180, 232), collar=40),
        ])
    return _R['s']


STAG_EYE = (139, 215)
STAG_RIBS = (208, 352)


def widow():
    if 'w' not in _R:
        img = cut('widow').astype(np.float32) / 255.0
        img[..., :3] = np.clip(img[..., :3] + 0.6 * (img[..., :3] - cv2.GaussianBlur(img[..., :3], (0, 0), 1.3)), 0, 1)
        h, w = img.shape[:2]
        cx, cy, r = 234, 110, 76
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        ell = np.clip((r - np.hypot(xx - cx, (yy - cy) * 1.02)) / 3, 0, 1)
        lum = img[..., :3].mean(-1)
        sat = img[..., :3].max(-1) - img[..., :3].min(-1)
        leg = ((lum < 0.30) & (sat < 0.16)).astype(np.float32)
        leg = cv2.GaussianBlur(leg, (0, 0), 1.0)
        abd_m = ell * (1 - leg)
        abd = img.copy(); abd[..., 3] *= abd_m
        base = img.copy(); base[..., 3] *= 1 - abd_m
        # emissive mask: the warm glowing organisms
        hsv = cv2.cvtColor((img[..., :3] * 255).astype(np.uint8), cv2.COLOR_RGB2HSV).astype(np.float32)
        em = np.clip((hsv[..., 2] - 120) / 100, 0, 1) * np.clip((hsv[..., 1] - 70) / 90, 0, 1) * ell
        emi = np.zeros_like(img)
        emi[..., :3] = img[..., :3] * em[..., None]
        emi[..., 3] = em
        _R['w'] = dict(img=img, abd=abd, base=base, emi=emi, c=(cx, cy))
    return _R['w']


WIDOW_EYES = [(213, 234), (224, 240), (246, 240), (257, 234), (229, 228), (241, 228)]


def draw_widow(cv, M, pulse, depth=1.0, glow_k=1.0, bright=1.0, **kw):
    R = widow()
    cx, cy = R['c']
    s = 1 + 0.06 * pulse
    L = about(cx, cy, 0, s, s)
    cv.sprite(R['abd'], M @ L, depth, bright=bright * (1 + 0.35 * pulse), **kw)
    cv.sprite(R['base'], M, depth, bright=bright, **kw)
    # glow from inside the abdomen
    cv.sprite(R['emi'], M @ L, depth, alpha=(0.35 + 0.65 * pulse) * glow_k, target='glow')
    cv.glow(cx, cy + 5, 70, AMBER * np.array([1, 0.85, 0.5]), (0.22 + 0.4 * pulse) * glow_k, depth, M)
    cv.glow(cx, cy + 5, 190, AMBER, (0.08 + 0.12 * pulse) * glow_k, depth, M)
    for ex, ey in WIDOW_EYES:
        cv.glow(ex, ey, 3.2, AMBER, 0.9 * glow_k, depth, M)

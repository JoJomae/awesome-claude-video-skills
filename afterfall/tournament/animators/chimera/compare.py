#!/usr/bin/env python3
"""Rig-vs-sheet comparison sheets (for checking only; sheet pixels never enter the video).
Renders each rigged creature at a few times next to the matching turnaround/pose view of its sheet.
usage: compare.py [out_dir]   (default /tmp/afterfall-chimera/compare)"""
import os, sys
import numpy as np
import cv2

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from lib.common import REFS, tu8
from lib import creatures as K

OUT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/afterfall-chimera/compare'
os.makedirs(OUT, exist_ok=True)

# sheet view to compare against: (sheet, crop box of the turnaround/pose view)
VIEWS = {
    'glassback': ('glassback', (757, 58, 1245, 252)),
    'mother': ('weeping-mother', (770, 40, 1030, 300)),
    'widow': ('lantern-widow', (462, 630, 725, 810)),
    'stag': ('hollow-stag', (790, 40, 1080, 375)),
}


def rig_frame(name, t):
    f = np.zeros((720, 1280, 3), np.float32) + 0.32
    if name == 'glassback':
        B, Cr, _ = K.glassback(t, 560, 632, 1.2)
        f = Cr.comp(B.comp(f))
    elif name == 'mother':
        B, _ = K.mother3(t, 720, 690, 0.95)
        f = B.comp(f)
    elif name == 'widow':
        B, G, _ = K.widow3(t, 680, 215, 1.0)
        f = B.comp(f) + G * 0.3
    else:
        B, _ = K.stag(t, 830, 705, 0.66)
        f = B.comp(f)
    return cv2.cvtColor(tu8(np.clip(f, 0, 1)), cv2.COLOR_RGB2BGR)


def main():
    for name, (sheet, (x0, y0, x1, y1)) in VIEWS.items():
        ref = cv2.imread(os.path.join(REFS, sheet + '.png'))[y0:y1, x0:x1]
        ref = cv2.resize(ref, (int(ref.shape[1] * 360 / ref.shape[0]), 360))
        tiles = [ref] + [cv2.resize(rig_frame(name, t), (640, 360)) for t in (0.3, 2.6)]
        row = np.hstack(tiles)
        cv2.putText(row, 'SHEET', (8, 24), 0, 0.7, (0, 255, 0), 2)
        cv2.putText(row, 'RIG t=0.3 / t=2.6', (ref.shape[1] + 8, 24), 0, 0.7, (0, 255, 0), 2)
        cv2.imwrite(os.path.join(OUT, f'compare_{name}.jpg'), row)
    print('comparison sheets ->', OUT)


if __name__ == '__main__':
    main()

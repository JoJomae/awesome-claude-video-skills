#!/usr/bin/env python3
"""Rig-vs-sheet comparison sheets (for checking silhouettes; sheet pixels never go into the film).
Writes /tmp/afterfall-marrow/compare/<creature>.png: the sheet's matching turnaround view on the left,
our rig on the right, at roughly the same height."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'lib'))
import numpy as np
from PIL import Image, ImageDraw
from engine import Canvas, Camera, aff, hexc, SLATE
import puppets as P

REFS = os.path.join(HERE, '..', '..', '..', '..', 'creature-refs')
OUT = '/tmp/afterfall-marrow/compare'
# sheet view crops (sheet px) chosen to match each rig's view; the stag/mother side views face right -> mirrored
VIEWS = {
    'glassback': ('glassback.png', (755, 60, 1250, 240), False),
    'mother': ('weeping-mother.png', (760, 30, 1060, 300), True),
    'widow': ('lantern-widow.png', (305, 42, 548, 292), False),
    'stag': ('hollow-stag.png', (790, 30, 1090, 380), True),
}


def rig_frame(name, t=2.9):
    cv = Canvas(Camera(1, 1), bg=hexc('#1e2428'))
    if name == 'glassback':
        p = P.build_glassback(); pose, _ = P.pose_glassback(p, t); p.draw(cv, aff(830, 330, 0, 1.15), pose)
    elif name == 'mother':
        p = P.build_mother(); pose, _ = P.pose_mother(p, t); p.draw(cv, aff(640, 300, 0, 0.9), pose)
    elif name == 'widow':
        pose, _, _ = P.pose_widow(t); P.build_widow().draw(cv, aff(640, 520, 0, 0.5), pose)
    else:
        p = P.build_stag(); pose, _, _ = P.pose_stag(p, t); p.draw(cv, aff(700, 330, 0, 0.75), pose)
    return Image.fromarray(cv.finish(vignette=0, gamma=1.0))


def main():
    os.makedirs(OUT, exist_ok=True)
    for name, (sheet, box, mirror) in VIEWS.items():
        ref = Image.open(os.path.join(REFS, sheet)).convert('RGB').crop(box)
        if mirror:
            ref = ref.transpose(Image.FLIP_LEFT_RIGHT)
        ref = ref.resize((int(ref.width * 720 / ref.height), 720))
        rig = rig_frame(name)
        im = Image.new('RGB', (ref.width + rig.width, 760), (12, 12, 14))
        im.paste(ref, (0, 40)); im.paste(rig, (ref.width, 40))
        d = ImageDraw.Draw(im)
        d.text((10, 10), f'{name}: SHEET (reference only)', fill=(230, 220, 200))
        d.text((ref.width + 10, 10), f'{name}: MARROW RIG (t=2.9 s)', fill=(230, 220, 200))
        im.save(os.path.join(OUT, f'{name}.png'))
    print('compare sheets ->', OUT)


if __name__ == '__main__':
    main()

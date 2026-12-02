"""Rig-vs-sheet comparison sheets (review only: written to $CACHE/compare, never into the film).
For each creature, the sheet's turnaround view is shown next to the rig drawn at a matching
height, at a few poses. Run: python compare_sheets.py"""
import os, sys
import numpy as np
from PIL import Image, ImageDraw
from common import Canvas, CACHE, W, H
import creatures as CR

REFS = os.path.abspath(os.path.join(os.path.dirname(__file__), '../../../creature-refs'))
OUT = os.path.join(CACHE, 'compare')
VIEWS = {
    'glassback': ('glassback', (762, 58, 1242, 250)),
    'mother': ('weeping-mother', (770, 38, 1060, 296)),
    'widow': ('lantern-widow', (326, 42, 534, 292)),
    'stag': ('hollow-stag', (795, 40, 1065, 375)),
}


def rig_frame(name, t):
    cv = Canvas((30, 34, 40))
    if name == 'glassback':
        P = CR.glassback_pose(t, walk=(0.0, 1.6), head=(1.65, 0.9), tongue_t=2.4)
        CR.draw_glassback(cv, P, (900, 600), 125)
    elif name == 'mother':
        import shots2 as S2
        P = CR.mother_pose(t, step=(0.1, 0.8), cry=(1.2, 1.2))
        CR.draw_mother(cv, P, (760, 690), 160, chains=S2.mother_chains(3.3, (760, 690), 160).at(t))
    elif name == 'widow':
        P = CR.widow_pose(t, desc=(0.0, 1.5), drop=2.6)
        CR.draw_widow(cv, P, (640, 420), 110, t)
    else:
        import shots2 as S2
        o, s = (700 + int(0.9 * t * 95), 690), 95
        P = CR.stag_pose(t, walk_speed=0.9, turn=(9.0, 1.0))
        CR.draw_stag(cv, P, o, s, chains=S2.stag_chains(3.0, o, s).at(t))
    return Image.fromarray((np.clip(cv.array(), 0, 1) * 255).astype('uint8'))


def main():
    os.makedirs(OUT, exist_ok=True)
    for name, (sheet, box) in VIEWS.items():
        ref = Image.open(os.path.join(REFS, sheet + '.png')).convert('RGB').crop(box)
        ref = ref.resize((int(ref.width * 640 / ref.height * 0.56), int(640 * 0.56)))
        rows = []
        for t in (0.5, 2.8):
            fr = rig_frame(name, t).resize((640, 360))
            row = Image.new('RGB', (ref.width + 650, 370), (0, 0, 0))
            row.paste(ref, (0, 0))
            row.paste(fr, (ref.width + 10, 0))
            ImageDraw.Draw(row).text((5, 5), f'{name} sheet | rig t={t}', fill=(255, 255, 0))
            rows.append(row)
        sheet_img = Image.new('RGB', (rows[0].width, 740))
        for i, r in enumerate(rows):
            sheet_img.paste(r, (0, i * 370))
        sheet_img.save(os.path.join(OUT, f'{name}.png'))
        print('compare', os.path.join(OUT, f'{name}.png'))


if __name__ == '__main__':
    main()

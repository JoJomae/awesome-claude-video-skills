"""Cut the creatures off the AFTERFALL reference sheets.

1. crop a clean view from the sheet (boxes below avoid every label / UI element)
2. upscale x4 with OpenCV dnn_superres + EDSR (Saafke/EDSR_Tensorflow weights)
3. remove the sheet background with rembg (isnet-general-use)
Results are cached as RGBA PNGs in $CACHE/assets.
"""
import os, sys
import numpy as np
import cv2
from PIL import Image

cv2.setNumThreads(2)
HERE = os.path.dirname(os.path.abspath(__file__))
REFS = os.path.abspath(os.path.join(HERE, '../../../creature-refs'))
CACHE = os.environ.get('CACHE', '/tmp/afterfall-scavenger')
OUT = os.path.join(CACHE, 'assets')
os.makedirs(OUT, exist_ok=True)

CROPS = {
    'gb_side':   ('glassback',      (762, 58, 1242, 250)),
    'gb_34':     ('glassback',      (500, 58, 762, 250)),
    'wm_34':     ('weeping-mother', (520, 38, 760, 296)),
    'wm_jaw':    ('weeping-mother', (418, 386, 572, 524)),
    'lw_front':  ('lantern-widow',  (326, 42, 534, 292)),
    'hs_34':     ('hollow-stag',    (548, 42, 768, 370)),
    'hs_head34': ('hollow-stag',    (380, 460, 556, 628)),
}


def main(names=None):
    sr = cv2.dnn_superres.DnnSuperResImpl_create()
    sr.readModel(os.path.join(CACHE, 'models', 'EDSR_x4.pb'))
    sr.setModel('edsr', 4)
    from rembg import new_session, remove
    sess = new_session('isnet-general-use')
    for k, (sheet, box) in CROPS.items():
        if names and k not in names:
            continue
        dst = os.path.join(OUT, k + '.png')
        if os.path.exists(dst) and not names:
            continue
        im = Image.open(os.path.join(REFS, sheet + '.png')).convert('RGB').crop(box)
        bgr = cv2.cvtColor(np.array(im), cv2.COLOR_RGB2BGR)
        up = sr.upsample(bgr)
        up_rgb = Image.fromarray(cv2.cvtColor(up, cv2.COLOR_BGR2RGB))
        cut = remove(up_rgb, session=sess, post_process_mask=True)
        cut.save(dst)
        up_rgb.save(os.path.join(OUT, k + '_full.png'))
        print('asset', k, cut.size, flush=True)


if __name__ == '__main__':
    main(sys.argv[1:] or None)

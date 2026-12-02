"""Cut the creature art out of the channel's reference sheets (rembg, local ONNX models).
Output: RGBA PNGs in $WORK/cut/<name>.png (2x Lanczos upscale + light unsharp)."""
import os, sys
import numpy as np
from PIL import Image, ImageFilter
from rembg import remove, new_session

REF = os.path.join(os.path.dirname(__file__), '../../../creature-refs/')
WORK = os.environ.get('WORK', '/tmp/afterfall-kiln')
OUT = os.path.join(WORK, 'cut'); os.makedirs(OUT, exist_ok=True)

# name: (sheet, crop box in sheet px, model, alpha gamma)
CROPS = {
    'glassback':   ('glassback',      (755, 55, 1245, 246),  'isnet-general-use', 0.7),
    'mother':      ('weeping-mother', (497, 42, 762, 300),   'u2net', 0.8),
    'widow':       ('lantern-widow',  (318, 42, 538, 288),   'isnet-general-use', 0.7),
    'stag_side':   ('hollow-stag',    (190, 452, 372, 630),  'isnet-general-use', 0.7),
    'stag_34':     ('hollow-stag',    (375, 452, 557, 630),  'isnet-general-use', 0.7),
    'stag_body':   ('hollow-stag',    (548, 52, 780, 372),   'isnet-general-use', 0.7),
    'abdomen':     ('lantern-widow',  (805, 392, 958, 548),  None, 1.0),
    'crystal':     ('glassback',      (533, 378, 755, 520),  None, 1.0),
}

def main(only=None):
    sessions = {}
    for name, (sheet, box, model, g) in CROPS.items():
        if only and name not in only: continue
        im = Image.open(REF + sheet + '.png').convert('RGB').crop(box)
        im = im.resize((im.width * 2, im.height * 2), Image.LANCZOS)
        im = im.filter(ImageFilter.UnsharpMask(radius=2, percent=60, threshold=2))
        if model:
            s = sessions.setdefault(model, new_session(model))
            a = np.asarray(remove(im, session=s, only_mask=True), dtype=np.float32) / 255.0
            a = np.clip((a - 0.08) / 0.84, 0, 1) ** g
            rgba = np.dstack([np.asarray(im), (a * 255).astype(np.uint8)])
            Image.fromarray(rgba, 'RGBA').save(os.path.join(OUT, name + '.png'))
        else:
            im.convert('RGBA').save(os.path.join(OUT, name + '.png'))
        print('cut', name, im.size)

if __name__ == '__main__':
    main(sys.argv[1:] or None)

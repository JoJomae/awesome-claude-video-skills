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
            rgb = np.asarray(im).astype(np.float32)
            if name == 'widow':
                # the sheet's parchment shows through the translucent shell: push pale low-saturation pixels to dark slate
                mx, mn = rgb.max(2), rgb.min(2)
                pale = np.clip((mn - 120) / 60, 0, 1) * np.clip(1 - (mx - mn) / 50, 0, 1)
                rgb = rgb * (1 - pale[..., None] * 0.72)
                h = a.shape[0]; a[int(h * 0.965):] = 0
                a = np.clip((a - 0.3) / 0.4, 0, 1) * (1 - 0.8 * pale * (np.arange(a.shape[0])[:, None] > a.shape[0] * 0.42))
            rgba = np.dstack([rgb.clip(0, 255).astype(np.uint8), (a * 255).astype(np.uint8)])
            Image.fromarray(rgba, 'RGBA').save(os.path.join(OUT, name + '.png'))
        else:
            im.convert('RGBA').save(os.path.join(OUT, name + '.png'))
        # amber glow mask (eyes, abdomen, ribcage) for emission in Blender
        rgb = np.asarray(im).astype(np.float32)
        r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
        m = np.clip((r - b - 70) / 70, 0, 1) * np.clip((r - 120) / 60, 0, 1) * np.clip((g - 70) / 60, 0, 1)
        mi = Image.fromarray((m * 255).astype(np.uint8), 'L').filter(ImageFilter.GaussianBlur(1.5))
        mi.save(os.path.join(OUT, name + '_glow.png'))
        print('cut', name, im.size)

if __name__ == '__main__':
    main(sys.argv[1:] or None)

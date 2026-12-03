"""Burst sheet at 10 fps (every 3rd 30-fps frame), each tile cropped around the rig (from joints.json) or a fixed box.
usage: python3 burst.py <testdir> <out.png> <cols> <w> <h> [id | x,y]   (crop w x h centred on the rig's hip / fixed point)"""
import sys, json, os
from PIL import Image, ImageDraw
td, out, cols, w, h = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5])
key = sys.argv[6] if len(sys.argv) > 6 else None
J = json.load(open(os.path.join(td, 'joints.json')))
fr = [f for f in J if f['i'] % 3 == 0]
sc = min(1.0, 330 / h); tw, th = int(w * sc), int(h * sc)
rows = (len(fr) + cols - 1) // cols
S = Image.new('RGB', (cols * tw, rows * th), (16, 16, 16))
fixed = tuple(map(float, key.split(','))) if key and ',' in key else None
c0 = None
for n, f in enumerate(fr):
    im = Image.open(os.path.join(td, 'f%04d.png' % f['i'])).convert('RGB')
    if fixed: cx, cy = fixed
    else:
        e = next((e for e in f['dbg'] if e['id'] == key), f['dbg'][0])
        T = e.get('T'); x, y = e['x'], e['y'] + 10 * e['s']
        cx, cy = (T[0] + T[2] * x, T[1] + y) if T else (x, y)
    im = im.crop((int(cx - w / 2), int(cy - h / 2), int(cx + w / 2), int(cy + h / 2))).resize((tw, th))
    d = ImageDraw.Draw(im); d.rectangle([0, 0, 120, 13], fill=(0, 0, 0)); d.text((3, 1), 'f%02d t=%.2f' % (f['i'], f['t']), fill=(255, 220, 120))
    S.paste(im, ((n % cols) * tw, (n // cols) * th))
S.save(out); print(out, S.size)

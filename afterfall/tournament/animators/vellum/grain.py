"""Paper grain + sparse dark specks overlay (static, generated once)."""
import numpy as np, sys
from PIL import Image, ImageFilter
out = sys.argv[1]
rng = np.random.default_rng(7)
W, H = 1280, 720
n = rng.normal(0, 1, (H, W))
fine = np.array(Image.fromarray(((n * 30) + 128).clip(0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.6)), float)
# fibres: stretched noise
f = rng.normal(0, 1, (H // 4, W // 16))
fib = np.array(Image.fromarray(((f * 40) + 128).clip(0, 255).astype(np.uint8)).resize((W, H), Image.BICUBIC), float)
mott = rng.normal(0, 1, (H // 60, W // 60))
mott = np.array(Image.fromarray(((mott * 40) + 128).clip(0, 255).astype(np.uint8)).resize((W, H), Image.BICUBIC), float)
g = 128 + (fine - 128) * 0.8 + (fib - 128) * 0.35 + (mott - 128) * 0.5
a = np.full((H, W), 255.0)
img = np.dstack([g, g, g, a]).clip(0, 255).astype(np.uint8)
Image.fromarray(img, 'RGBA').save(out + '/grain.png')
# specks: sparse dark irregular dots, transparent elsewhere
sp = np.zeros((H, W, 4), np.uint8)
from PIL import ImageDraw
im = Image.fromarray(sp, 'RGBA'); d = ImageDraw.Draw(im)
for i in range(420):
    x, y = rng.uniform(0, W), rng.uniform(0, H)
    r = rng.choice([0.6, 0.9, 1.3, 1.8, 2.6], p=[.35, .3, .2, .1, .05])
    pts = [(x + r * np.cos(t) * rng.uniform(.6, 1.3), y + r * np.sin(t) * rng.uniform(.6, 1.3)) for t in np.linspace(0, 6.28, 6)[:-1]]
    d.polygon(pts, fill=(12, 9, 8, int(rng.uniform(90, 200))))
for i in range(40):  # tiny scratches
    x, y = rng.uniform(0, W), rng.uniform(0, H); l = rng.uniform(3, 12); a_ = rng.uniform(0, 3.14)
    d.line([(x, y), (x + l * np.cos(a_), y + l * np.sin(a_))], fill=(14, 10, 9, 110), width=1)
im.save(out + '/specks.png')

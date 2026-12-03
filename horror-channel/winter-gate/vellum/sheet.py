"""Tile PNG stills into a labelled sheet: python3 sheet.py out.png cols img1 img2 ..."""
import sys
from PIL import Image, ImageDraw
out, cols, files = sys.argv[1], int(sys.argv[2]), sys.argv[3:]
tw, th = 426, 240
rows = (len(files) + cols - 1) // cols
sh = Image.new('RGB', (cols * tw, rows * th), (20, 20, 20))
for i, f in enumerate(files):
    im = Image.open(f).convert('RGB').resize((tw, th))
    d = ImageDraw.Draw(im); lab = f.split('/')[-1].replace('.png', '')
    d.rectangle([0, 0, 64, 14], fill=(0, 0, 0)); d.text((3, 1), lab, fill=(255, 220, 120))
    sh.paste(im, ((i % cols) * tw, (i // cols) * th))
sh.save(out)

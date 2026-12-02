"""Rig-vs-sheet comparison sheets: sheet turnaround view (left) beside the rig's render (right).
These sheets are review material only; sheet pixels never enter the trailer. usage: python3 compare.py <outDir>"""
import sys, os
from PIL import Image, ImageDraw
REF = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../creature-refs/')
out = sys.argv[1]
VIEWS = {'glassback': ('glassback.png', (750, 55, 1250, 260)), 'mother': ('weeping-mother.png', (495, 35, 770, 300)),
         'widow': ('lantern-widow.png', (310, 40, 545, 295)), 'stag': ('hollow-stag.png', (540, 45, 780, 375))}
tiles = []
for k, (f, box) in VIEWS.items():
    ref = Image.open(REF + f).convert('RGB').crop(box)
    rig = Image.open(os.path.join(out, f'rig_{k}.png')).convert('RGB')
    h = 420
    ref = ref.resize((int(ref.width * h / ref.height), h)); rig = rig.resize((int(rig.width * h / rig.height), h))
    tile = Image.new('RGB', (ref.width + rig.width + 10, h + 24), (12, 12, 12)); tile.paste(ref, (0, 24)); tile.paste(rig, (ref.width + 10, 24))
    ImageDraw.Draw(tile).text((6, 6), f'{k}: sheet (left) vs rig (right)', fill=(230, 220, 200))
    tile.save(os.path.join(out, f'compare_{k}.png')); tiles.append(tile)
W = max(t.width for t in tiles); sheet = Image.new('RGB', (W, sum(t.height for t in tiles)), (0, 0, 0)); y = 0
for t in tiles: sheet.paste(t, (0, y)); y += t.height
sheet.save(os.path.join(out, 'compare_all.png')); print('wrote', os.path.join(out, 'compare_all.png'))

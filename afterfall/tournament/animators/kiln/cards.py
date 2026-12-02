"""Hand-lettered title cards (PIL). card_frame(name, i, n) -> uint8 HxWx3 array at 1280x720."""
import math, os, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
W, H = 1280, 720
BONE = (216, 204, 180)
BONE2 = (230, 220, 198)
RED = (179, 38, 30)
FONT = os.path.join(HERE, 'fonts/BebasNeue-Regular.ttf')
FONT2 = os.path.join(HERE, 'fonts/SpecialElite-Regular.ttf')
_cache = {}


def _bg(seed=1):
    """Charcoal card stock with soft mottling (paper grain is added later by the assembler)."""
    rnd = np.random.default_rng(seed)
    base = np.array([30, 34, 42], np.float32)
    n = rnd.normal(0, 1, (H // 16, W // 16)).astype(np.float32)
    m = np.asarray(Image.fromarray(((n * 20) + 128).clip(0, 255).astype(np.uint8)).resize((W, H), Image.BICUBIC), np.float32)
    img = base[None, None, :] + (m[..., None] - 128) * 0.06
    yy, xx = np.mgrid[0:H, 0:W]
    v = 1 - 0.45 * (((xx - W / 2) / (W / 1.6)) ** 2 + ((yy - H / 2) / (H / 1.3)) ** 2)
    return (img * v[..., None]).clip(0, 255)


def _letter_line(text, size, seed, color=BONE, spacing=0.06, font=FONT):
    """Render one line with per-glyph jitter (size, rotation, baseline) = hand-cut lettering. Returns RGBA 2x scale."""
    rnd = random.Random(seed)
    S = 2
    glyphs = []
    for ch in text:
        if ch == ' ':
            glyphs.append(None); continue
        sz = int(size * S * rnd.uniform(0.96, 1.04))
        f = ImageFont.truetype(font, sz)
        bb = f.getbbox(ch)
        gw, gh = bb[2] - bb[0] + 20, int(size * S * 1.4)
        g = Image.new('L', (gw, gh), 0)
        ImageDraw.Draw(g).text((10 - bb[0], int(size * S * 1.25)), ch, font=f, fill=255, anchor='ls')
        g = g.rotate(rnd.uniform(-2, 2), resample=Image.BICUBIC, expand=False)
        glyphs.append((g, rnd.randint(-2, 2) * S))
    total = sum((g.width if g else int(size * S * 0.32)) + int(size * S * spacing) for g in [x[0] if x else None for x in glyphs])
    hh = int(size * S * 1.6)
    canvas = Image.new('L', (total + 40, hh), 0)
    x = 20
    for item in glyphs:
        if item is None:
            x += int(size * S * 0.32) + int(size * S * spacing); continue
        g, dy = item
        canvas.paste(g, (x, dy + 10), g)
        x += g.width - 20 + int(size * S * spacing) + 20
    # rough, cut-paper edges: threshold a slightly noisy blur
    arr = np.asarray(canvas.filter(ImageFilter.GaussianBlur(1.2)), np.float32)
    noise = np.random.default_rng(seed).normal(0, 18, arr.shape)
    arr = np.clip((arr + noise - 110) * 4, 0, 255).astype(np.uint8)
    a = Image.fromarray(arr, 'L').filter(ImageFilter.GaussianBlur(0.6))
    col = Image.new('RGBA', a.size, color + (255,))
    col.putalpha(a)
    return col.resize((col.width // S, col.height // S), Image.LANCZOS)


def _compose(lines, seed=3, slash=False):
    bg = Image.fromarray(_bg(seed).astype(np.uint8)).convert('RGBA')
    rendered = [_letter_line(t, sz, seed + i * 7, c) for i, (t, sz, c) in enumerate(lines)]
    gap = 10
    th = sum(r.height for r in rendered) + gap * (len(rendered) - 1)
    y = (H - th) // 2 - 10
    for r in rendered:
        bg.alpha_composite(r, ((W - r.width) // 2, y)); y += r.height + gap
    return bg


def _slash_layer():
    """The AFTERFALL red slash: a jagged torn-paper diagonal."""
    L = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    rnd = random.Random(9)
    top = [(250 + i * 40, 418 - i * 3 + rnd.randint(-4, 4)) for i in range(20)]
    bot = [(250 + i * 40 + 10, 446 - i * 3 + rnd.randint(-5, 5)) for i in range(20)][::-1]
    d.polygon(top + bot, fill=RED + (255,))
    return L


def _title(i, n):
    key = 'title_parts'
    if key not in _cache:
        bg = Image.fromarray(_bg(11).astype(np.uint8)).convert('RGBA')
        t = _letter_line('AFTERFALL', 190, 21, BONE2, spacing=0.09)
        tag = _letter_line('SURVIVAL WAS ONLY THE BEGINNING', 40, 33, BONE, spacing=0.14)
        _cache[key] = (bg, t, tag, _slash_layer())
    bg, t, tag, sl = _cache[key]
    tt = i / 30.0
    img = bg.copy()
    # slash wipes in from the left over 0.25 s at the sting
    prog = min(1.0, max(0.0, (tt + 0.05) / 0.25))
    if prog > 0:
        m = Image.new('L', (W, H), 0); ImageDraw.Draw(m).rectangle([0, 0, int(250 + prog * 820), H], fill=255)
        s2 = sl.copy(); a = Image.composite(sl.getchannel('A'), Image.new('L', (W, H), 0), m); s2.putalpha(a)
        img.alpha_composite(s2)
    ta = min(1.0, max(0.0, (tt + 0.1) / 0.15))
    if ta > 0:
        tl = t.copy(); tl.putalpha(tl.getchannel('A').point(lambda v: int(v * ta)))
        img.alpha_composite(tl, ((W - t.width) // 2, 230))
    ga = min(1.0, max(0.0, (tt - 1.6) / 0.8))
    if ga > 0:
        tl = tag.copy(); tl.putalpha(tl.getchannel('A').point(lambda v: int(v * ga)))
        img.alpha_composite(tl, ((W - tag.width) // 2, 478))
    # drifting ash / embers
    rnd = random.Random(5)
    d = ImageDraw.Draw(img)
    for k in range(70):
        x0, y0, sp = rnd.uniform(0, W), rnd.uniform(0, H), rnd.uniform(10, 40)
        x = (x0 + tt * sp * 0.4) % W; y = (y0 + tt * sp) % H
        r = rnd.uniform(1, 2.6)
        c = (224, 163, 42, 200) if k % 9 == 0 else (150, 146, 140, 140)
        d.ellipse([x - r, y - r, x + r, y + r], fill=c)
    return img


CARDS = {
    'c1_saw': ([('NOBODY SAW IT COMING', 92, BONE)], 1.3),
    'c2_stop': ([('NOBODY CAN STOP IT', 92, BONE)], 0.1),
    'c3_spend': ([('HOW WILL YOU', 80, BONE), ('SPEND THE END?', 104, BONE)], 0.15),
    'c4_didnt': ([("THE WORLD DIDN'T END", 92, BONE2)], 0.05),
    'c5_changed': ([('IT CHANGED', 132, BONE2)], -1.0),
}


def card_frame(name, i, n):
    if name == 'c6_title':
        img = _title(i, n)
        z0, z1 = 1.0, 1.05
        fade_in, start = 0.0, 0.0
    else:
        if name not in _cache:
            lines, _ = CARDS[name]
            _cache[name] = _compose(lines, seed=sum(map(ord, name)) % 97)
        img = _cache[name]
        z0, z1 = 1.0, 1.07
        start = CARDS[name][1]
    t = i / 30.0
    dur = n / 30.0
    z = z0 + (z1 - z0) * (i / max(1, n - 1))
    cx, cy = W / 2 + 6 * (i / n), H / 2
    a = Image.Image.transform(img.convert('RGB'), (W, H), Image.AFFINE,
                              (1 / z, 0, cx - W / 2 / z, 0, 1 / z, cy - H / 2 / z), resample=Image.BICUBIC)
    arr = np.asarray(a, np.float32)
    if name != 'c6_title':
        # fade from black at start (after optional black lead-in), quick fade out at end
        # start < 0: hard cut in. The two post-impact cards cut straight into each other (no fade-out on c4),
        # so both sit at full opacity for their whole hold whatever frame a sampler picks.
        fi = 1.0 if start < 0 else min(1.0, max(0.0, (t - start) / 0.12))
        fo = 1.0 if name == 'c4_didnt' else min(1.0, max(0.0, (dur - t) / 0.1))
        arr = arr * min(fi, fo)
    else:
        arr = arr * min(1.0, max(0.0, (dur - t) / 0.5) + 0.0) if t > dur - 0.5 else arr
    return arr.clip(0, 255).astype(np.uint8)


if __name__ == '__main__':
    out = '/tmp/afterfall-kiln/cardtest'; os.makedirs(out, exist_ok=True)
    for nm, nn in (('c1_saw', 150), ('c3_spend', 72), ('c4_didnt', 51), ('c5_changed', 48), ('c6_title', 171)):
        Image.fromarray(card_frame(nm, nn - 20, nn)).save(f'{out}/{nm}.png')

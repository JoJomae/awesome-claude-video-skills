// VELLUM scene library: maths, faceted-shape helpers, hand-lettered stroke font,
// traced-creature puppets. Everything is a pure function of its inputs (no clocks).
'use strict';
const W = 1280, H = 720;
const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
const lerp = (a, b, k) => a + (b - a) * k;
const seg = (t, a, b) => clamp((t - a) / (b - a));
const ease = x => { x = clamp(x); return x * x * (3 - 2 * x); };
const easeOut = x => 1 - Math.pow(1 - clamp(x), 3);
const easeIn = x => Math.pow(clamp(x), 3);
const f1 = v => (Math.round(v * 10) / 10);
function rng(seed) { let s = seed >>> 0 || 1; return () => { s ^= s << 13; s >>>= 0; s ^= s >>> 17; s ^= s << 5; s >>>= 0; return s / 4294967296; }; }

// ---------- shapes ----------
function P(pts, fill, extra = '') {
  // pts: [[x,y],...] -> polygon (same-colour hairline stroke closes AA seams, not an outline)
  const s = pts.map(p => f1(p[0]) + ',' + f1(p[1])).join(' ');
  return `<polygon points="${s}" fill="${fill}" ${extra}/>`;
}
function PS(pts, fill, extra = '') { return P(pts, fill, `stroke="${fill}" stroke-width="0.8" stroke-linejoin="round" ${extra}`); }
function rect(x, y, w, h, fill, extra = '') { return `<rect x="${f1(x)}" y="${f1(y)}" width="${f1(w)}" height="${f1(h)}" fill="${fill}" ${extra}/>`; }
function g(inner, tr = '', extra = '') { return `<g ${tr ? `transform="${tr}"` : ''} ${extra}>${inner}</g>`; }
// faceted ellipse: n straight facets
function facetEll(cx, cy, rx, ry, n = 10, rot = 0, jit = 0, seed = 1) {
  const r = rng(seed), pts = [];
  for (let i = 0; i < n; i++) { const a = rot + i / n * Math.PI * 2; const j = 1 + (r() - .5) * jit; pts.push([cx + Math.cos(a) * rx * j, cy + Math.sin(a) * ry * j]); }
  return pts;
}
// rotate/translate a list of points
function xf(pts, ox, oy, ang = 0, sx = 1, sy = 1) {
  const c = Math.cos(ang), s = Math.sin(ang);
  return pts.map(([x, y]) => [ox + (x * sx) * c - (y * sy) * s, oy + (x * sx) * s + (y * sy) * c]);
}
// limb segment as a tapered quad from joint (x,y) at angle a (radians, 0 = down), length L, widths w0->w1
function limb(x, y, a, L, w0, w1) {
  const dx = -Math.sin(a), dy = Math.cos(a), nx = -dy, ny = dx;
  const ex = x + dx * L, ey = y + dy * L;
  return { pts: [[x + nx * w0 / 2, y + ny * w0 / 2], [ex + nx * w1 / 2, ey + ny * w1 / 2], [ex - nx * w1 / 2, ey - ny * w1 / 2], [x - nx * w0 / 2, y - ny * w0 / 2]], ex, ey };
}

// ---------- camera ----------
// slow push-in about focus (fx,fy) plus drift; k = shot progress 0..1
function cam(k, s0, s1, fx, fy, dx = 0, dy = 0, shakeX = 0, shakeY = 0) {
  const s = lerp(s0, s1, k);
  const tx = fx - fx * s + dx * k + shakeX, ty = fy - fy * s + dy * k + shakeY;
  return `translate(${f1(tx)} ${f1(ty)}) scale(${s.toFixed(4)})`;
}

// ---------- hand-lettered stroke font ----------
// glyphs on a 10-unit cap height; [width, [polyline,...]]
const GL = {
  A: [5, [[[0, 10], [2.5, 0], [5, 10]], [[1.1, 6.4], [3.9, 6.4]]]],
  B: [5, [[[0, 10], [0, 0], [3.6, 0], [4.6, 1], [4.6, 3.8], [3.6, 4.8], [0, 4.8]], [[3.6, 4.8], [5, 5.9], [5, 9], [4, 10], [0, 10]]]],
  C: [5, [[[5, 1.4], [4, 0], [1, 0], [0, 1.2], [0, 8.8], [1, 10], [4, 10], [5, 8.6]]]],
  D: [5, [[[0, 0], [0, 10], [3.4, 10], [5, 8.4], [5, 1.6], [3.4, 0], [0, 0]]]],
  E: [4.6, [[[4.6, 0], [0, 0], [0, 10], [4.6, 10]], [[0, 4.9], [3.6, 4.9]]]],
  F: [4.6, [[[4.6, 0], [0, 0], [0, 10]], [[0, 4.9], [3.6, 4.9]]]],
  G: [5, [[[5, 1.4], [4, 0], [1, 0], [0, 1.2], [0, 8.8], [1, 10], [4, 10], [5, 8.8], [5, 5.4], [2.8, 5.4]]]],
  H: [5, [[[0, 0], [0, 10]], [[5, 0], [5, 10]], [[0, 4.9], [5, 4.9]]]],
  I: [1.2, [[[0.6, 0], [0.6, 10]]]],
  J: [4.6, [[[4.6, 0], [4.6, 8.8], [3.6, 10], [1, 10], [0, 8.6]]]],
  K: [5, [[[0, 0], [0, 10]], [[5, 0], [0, 6.2]], [[1.7, 4.2], [5, 10]]]],
  L: [4.4, [[[0, 0], [0, 10], [4.4, 10]]]],
  M: [6.2, [[[0, 10], [0, 0], [3.1, 6.6], [6.2, 0], [6.2, 10]]]],
  N: [5, [[[0, 10], [0, 0], [5, 10], [5, 0]]]],
  O: [5, [[[1, 0], [4, 0], [5, 1.2], [5, 8.8], [4, 10], [1, 10], [0, 8.8], [0, 1.2], [1, 0]]]],
  P: [5, [[[0, 10], [0, 0], [3.8, 0], [5, 1.2], [5, 4.2], [3.8, 5.4], [0, 5.4]]]],
  Q: [5, [[[1, 0], [4, 0], [5, 1.2], [5, 8.8], [4, 10], [1, 10], [0, 8.8], [0, 1.2], [1, 0]], [[3, 7.6], [5.4, 11]]]],
  R: [5, [[[0, 10], [0, 0], [3.8, 0], [5, 1.2], [5, 4.2], [3.8, 5.4], [0, 5.4]], [[2.4, 5.4], [5, 10]]]],
  S: [5, [[[5, 1.3], [4, 0], [1, 0], [0, 1.2], [0, 3.8], [1, 4.9], [4, 5.1], [5, 6.2], [5, 8.8], [4, 10], [1, 10], [0, 8.7]]]],
  T: [5, [[[0, 0], [5, 0]], [[2.5, 0], [2.5, 10]]]],
  U: [5, [[[0, 0], [0, 8.8], [1, 10], [4, 10], [5, 8.8], [5, 0]]]],
  V: [5, [[[0, 0], [2.5, 10], [5, 0]]]],
  W: [6.6, [[[0, 0], [1.6, 10], [3.3, 3.4], [5, 10], [6.6, 0]]]],
  X: [5, [[[0, 0], [5, 10]], [[5, 0], [0, 10]]]],
  Y: [5, [[[0, 0], [2.5, 5], [5, 0]], [[2.5, 5], [2.5, 10]]]],
  Z: [5, [[[0, 0], [5, 0], [0, 10], [5, 10]]]],
  '0': [5, [[[1, 0], [4, 0], [5, 1.2], [5, 8.8], [4, 10], [1, 10], [0, 8.8], [0, 1.2], [1, 0]]]],
  '1': [3, [[[0.4, 1.8], [2.2, 0], [2.2, 10]]]],
  '2': [5, [[[0, 1.4], [1, 0], [4, 0], [5, 1.2], [5, 3.8], [0, 10], [5, 10]]]],
  '3': [5, [[[0, 1.2], [1, 0], [4, 0], [5, 1.2], [5, 3.8], [3.8, 4.9], [1.6, 4.9]], [[3.8, 4.9], [5, 6], [5, 8.8], [4, 10], [1, 10], [0, 8.8]]]],
  '4': [5, [[[3.8, 10], [3.8, 0], [0, 7], [5, 7]]]],
  '5': [5, [[[5, 0], [0.4, 0], [0, 4.6], [4, 4.4], [5, 5.6], [5, 8.8], [4, 10], [1, 10], [0, 8.8]]]],
  '6': [5, [[[4.8, 1], [3.8, 0], [1, 0], [0, 1.2], [0, 8.8], [1, 10], [4, 10], [5, 8.8], [5, 6], [4, 4.9], [1, 4.9], [0, 6]]]],
  '7': [5, [[[0, 0], [5, 0], [1.8, 10]]]],
  '8': [5, [[[1, 4.9], [0, 3.8], [0, 1.1], [1, 0], [4, 0], [5, 1.1], [5, 3.8], [4, 4.9], [1, 4.9], [0, 6], [0, 8.9], [1, 10], [4, 10], [5, 8.9], [5, 6], [4, 4.9]]]],
  '9': [5, [[[5, 4], [4, 5.1], [1, 5.1], [0, 4], [0, 1.2], [1, 0], [4, 0], [5, 1.2], [5, 8.8], [4, 10], [1, 10], [0.2, 9]]]],
  '?': [5, [[[0, 1.6], [1, 0], [4, 0], [5, 1.2], [5, 3.6], [2.5, 5.6], [2.5, 7.1]], [[2.5, 9.1], [2.5, 10]]]],
  '!': [1.2, [[[0.6, 0], [0.6, 7]], [[0.6, 9.1], [0.6, 10]]]],
  "'": [1.2, [[[0.9, 0], [0.4, 3]]]],
  '.': [1.2, [[[0.6, 9.1], [0.6, 10]]]],
  ':': [1.2, [[[0.6, 2.4], [0.6, 3.3]], [[0.6, 8.8], [0.6, 9.7]]]],
  '-': [3.4, [[[0, 5.2], [3.4, 5.2]]]],
  '/': [4, [[[4, 0], [0, 10]]]],
  ' ': [3.2, []],
};
// returns {svg, width} ; size = cap height px; opts: weight (stroke in units), jitter, seed, spacing
function lettering(str, x, y, size, fill, o = {}) {
  const wt = o.weight ?? 1.35, jit = o.jitter ?? 0.16, sp = o.spacing ?? 1.9, r = rng(o.seed ?? 11);
  const u = size / 10; let cx = 0, out = '';
  for (const ch of str) {
    const gdef = GL[ch] || GL[' ']; const [gw, lines] = gdef;
    const sc = 1 + (r() - .5) * (o.sizeJit ?? 0.08), rot = (r() - .5) * (o.rotJit ?? 3.0), by = (r() - .5) * (o.baseJit ?? 0.35);
    let d = '';
    for (const ln of lines) {
      d += ln.map((p, i) => (i ? 'L' : 'M') + f1(p[0] + (r() - .5) * jit) + ',' + f1(p[1] + (r() - .5) * jit)).join('');
    }
    if (d) out += `<path d="${d}" transform="translate(${f1(cx * u)} ${f1(by * u + (1 - sc) * 10 * u)}) scale(${(u * sc).toFixed(3)}) rotate(${rot.toFixed(2)} ${gw / 2} 5)" fill="none" stroke="${fill}" stroke-width="${wt}" stroke-linejoin="miter" stroke-miterlimit="3" stroke-linecap="square"/>`;
    cx += gw + sp;
  }
  const width = (cx - sp) * u;
  let ax = x; if (o.anchor === 'middle') ax = x - width / 2; else if (o.anchor === 'end') ax = x - width;
  return { svg: `<g transform="translate(${f1(ax)} ${f1(y)})" ${o.extra || ''}>${out}</g>`, width };
}
const text = (...a) => lettering(...a).svg;

// ---------- traced creatures ----------
// CREATURES[name] = {w,h,base:[d],basecol,polys:[[d,fill,glow]]}; build parts by centroid tests
const _cent = {};
function centroid(d) {
  const nums = d.slice(1, -1).split('L').map(q => q.split(',').map(Number));
  let x = 0, y = 0; for (const [a, b] of nums) { x += a; y += b; } return [x / nums.length, y / nums.length];
}
// partsFn(cx,cy,glow) -> part name ('body' default). returns {part: svgString}
function creatureParts(name, partsFn, opt = {}) {
  const key = name + '|' + (opt.key || '');
  if (_cent[key]) return _cent[key];
  const C = CREATURES[name], parts = {};
  const dark = opt.darken ?? 1, glowBoost = opt.glowBoost ?? 1;
  for (const [d, fill, glow] of C.polys) {
    const [cx, cy] = centroid(d); const pn = partsFn ? partsFn(cx, cy, glow, fill) : 'body';
    if (!pn) continue;
    const col = glow ? fill : shade(fill, dark);
    const cls = glow ? ` class="gl${glow}"` : '';
    (parts[pn] = parts[pn] || []).push(`<path d="${d}" fill="${col}" stroke="${col}" stroke-width="2.4" stroke-linejoin="round"${cls}/>`);
  }
  const out = {}; for (const k in parts) out[k] = parts[k].join('');
  out._base = `<path d="${C.base.join('')}" fill="${shade(C.basecol, dark)}" fill-rule="evenodd"/>`;
  if (C.clip) {  // facets clipped to the traced silhouette (keeps thin legs crisp)
    const id = 'clip_' + name;
    out._base = `<clipPath id="${id}"><path d="${C.base.join('')}" clip-rule="evenodd"/></clipPath>` + out._base;
    for (const k in out) if (k[0] !== '_') out[k] = `<g clip-path="url(#${id})">${out[k]}</g>`;
  }
  out._w = C.w; out._h = C.h;
  _cent[key] = out; return out;
}
function shade(hex, k) {
  if (k === 1) return hex;
  const n = parseInt(hex.slice(1), 16); let r = n >> 16, gg = (n >> 8) & 255, b = n & 255;
  r = Math.round(clamp(r * k, 0, 255)); gg = Math.round(clamp(gg * k, 0, 255)); b = Math.round(clamp(b * k, 0, 255));
  return '#' + ((1 << 24) | (r << 16) | (gg << 8) | b).toString(16).slice(1);
}

// VELLUM scene library (copied from the AFTERFALL pipeline for THE WINTER GATE; adds ',' glyph + colour mix)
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
  ',': [1.4, [[[0.9, 8.6], [0.9, 9.8], [0.2, 11.6]]]],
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

function shade(hex, k) {
  if (k === 1) return hex;
  const n = parseInt(hex.slice(1), 16); let r = n >> 16, gg = (n >> 8) & 255, b = n & 255;
  r = Math.round(clamp(r * k, 0, 255)); gg = Math.round(clamp(gg * k, 0, 255)); b = Math.round(clamp(b * k, 0, 255));
  return '#' + ((1 << 24) | (r << 16) | (gg << 8) | b).toString(16).slice(1);
}

// mix two hex colours (k=0 -> a, 1 -> b)
function mixc(a, b, k) {
  k = clamp(k);
  const A = parseInt(a.slice(1), 16), B = parseInt(b.slice(1), 16);
  const c = sh => Math.round(lerp((A >> sh) & 255, (B >> sh) & 255, k)).toString(16).padStart(2, '0');
  return '#' + c(16) + c(8) + c(0);
}

// ---- puppet helpers copied from the AFTERFALL shots.js (figure, hand) ----
// puppet figure in side view facing right. o: {x,y (hip), s, ph (run phase), col, col2 (far limbs), run(0..1), carry, lean}
function figure(o) {
  const s = o.s, col = o.col, col2 = o.col2 || shade(col, 0.7), run = o.run ?? 1, ph = o.ph ?? 0;
  const sw = Math.sin(ph) * run, sw2 = Math.sin(ph + Math.PI) * run;
  const lean = o.lean ?? 0.25 * run;
  let far = '', near = '', body = '';
  const leg = (sw, c) => {
    const th = limb(o.x, o.y, -sw * 0.75, 46 * s, 15 * s, 11 * s);
    const kneeB = Math.max(0, -Math.sin(ph + (c === col ? 0 : Math.PI) - 0.9)) * 1.3 * run + 0.1;
    const sh = limb(th.ex, th.ey, -sw * 0.75 + kneeB, 46 * s, 11 * s, 7 * s);
    const ft = [[sh.ex - 4 * s, sh.ey - 3 * s], [sh.ex + 13 * s, sh.ey + 1 * s], [sh.ex + 12 * s, sh.ey + 5 * s], [sh.ex - 5 * s, sh.ey + 4 * s]];
    return PS(th.pts, c) + PS(sh.pts, c) + PS(ft, c);
  };
  far += leg(sw2, col2); near += leg(sw, col);
  // torso
  const tl = 62 * s, nx = o.x + Math.sin(lean) * tl, ny = o.y - Math.cos(lean) * tl;
  body += PS([[o.x - 10 * s, o.y + 4 * s], [o.x + 11 * s, o.y + 3 * s], [nx + 13 * s, ny + 6 * s], [nx - 13 * s, ny + 2 * s]], col);
  // head
  const hx = nx + Math.sin(lean) * 16 * s + 3 * s, hy = ny - 16 * s;
  body += PS(facetEll(hx, hy, 11 * s, 13 * s, 7, lean, 0.1, 4), col);
  if (o.hood) body += PS([[hx - 13 * s, hy - 2 * s], [hx - 4 * s, hy - 15 * s], [hx + 9 * s, hy - 13 * s], [hx + 6 * s, hy - 4 * s], [hx - 6 * s, hy + 14 * s], [hx - 15 * s, hy + 9 * s]], col);
  if (o.hair) body += PS([[hx - 12 * s, hy - 8 * s], [hx + 6 * s, hy - 14 * s], [hx + 2 * s, hy - 4 * s], [hx - 10 * s, hy + 18 * s], [hx - 20 * s, hy + 20 * s]], col);
  // arms
  const arm = (a, c) => {
    const ua = limb(nx, ny + 4 * s, a, 36 * s, 10 * s, 8 * s);
    const fa = limb(ua.ex, ua.ey, a - 1.3 * run - (o.carry ? 0.6 : 0), 34 * s, 8 * s, 6 * s);
    return PS(ua.pts, c) + PS(fa.pts, c) + PS(facetEll(fa.ex, fa.ey, 5 * s, 5 * s, 5), c);
  };
  if (o.carry) {
    far += arm(-1.1, col2);
    near += PS([[nx + 4 * s, ny + 10 * s], [nx + 42 * s, ny + 6 * s], [nx + 46 * s, ny + 40 * s], [nx + 8 * s, ny + 44 * s]], o.carryCol || '#6d5640') + PS([[nx + 4 * s, ny + 10 * s], [nx + 42 * s, ny + 6 * s], [nx + 36 * s, ny + 15 * s], [nx + 9 * s, ny + 18 * s]], '#8a7052') + arm(-1.0, col);
  } else { far += arm(-sw * 0.9, col2); near += arm(-sw2 * 0.9, col); }
  return far + body + near;
}
function hand(x, y, a, sc, col, col2, curl = 0) {
  // palm slab + 4 tapered finger quads; a = rotation (rad), fingers point along +x
  let s = PS(xf([[-14, -10], [10, -12], [14, 10], [-12, 12]], x, y, a, sc, sc), col);
  for (let i = 0; i < 4; i++) {
    const fy = -9 + i * 6.2, L = [16, 19, 18, 14][i];
    const f = [[12, fy], [12 + L * (1 - curl * .5), fy - 1 + curl * 6], [12 + L * (1 - curl * .5), fy + 2.6 + curl * 6], [12, fy + 4.6]];
    s += PS(xf(f, x, y, a, sc, sc), i % 2 ? col2 : col);
  }
  s += PS(xf([[-4, 10], [8, 14], [16, 22], [12, 25], [-8, 14]], x, y, a, sc, sc), col2); // thumb
  return s;
}

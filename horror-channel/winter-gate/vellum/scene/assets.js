// THE WINTER GATE: reusable channel assets (VELLUM style). Pure functions of their inputs.
// Calder Pass, the switchback road, pines, snow, headlights + beams, the gate, the gatehouse,
// the car, the brass counter, the green logbook, the rules card, Wesley (rigged), critters, title.
'use strict';

// ================= palette =================
const K = {
  // night (slate blue)
  ink: '#141821', black: '#0a0708', slate: '#25303b', lslate: '#394b58', steel: '#688794', deep: '#0d1118',
  sky: '#0e131c', peak: '#1b2431', peakSnow: '#2e3a4a', hill: '#2a3542', hill2: '#222b37', road: '#3c4959', roadEdge: '#1b222c',
  treeD: '#0d1317', treeM: '#17202a', treeS: '#3a4858',
  // gatehouse (sodium)
  sodium: '#e0a32a', sodium2: '#b9781e', warmWall: '#4a3423', warmWall2: '#352519', warmFloor: '#2d2420', mbrown: '#4b3d3a',
  // headlights
  hlWhite: '#f3efdc', hlYellow: '#ecd27e', hlOrange: '#d27a2c',
  // the one accent
  red: '#a23729', redGlow: '#d0452f',
  bone: '#d8ccb4', bone2: '#e6dcc6', charcoal: '#16181c',
  // morning (pale, desaturated blue-white)
  mSky: '#636e79', mSnow: '#8c97a0', mSnow2: '#74808b', mShadow: '#5d6975', mTreeD: '#1d242b', mTreeM: '#29323a', mTreeS: '#7f8b96',
  // Wesley
  jacket: '#6e4c30', jacket2: '#4e3522', jacket3: '#8d6643', skin: '#bc9685', skin2: '#95735c', hair: '#1d1612',
  pants: '#2b3242', pants2: '#1f2531', shirt: '#4d5862', boot: '#2a2019',
  brass: '#b48a3c', brass2: '#7a5a26', brass3: '#dcbc6a',
  green: '#2f4a39', green2: '#213428',
};
let UID = 0; const uid = p => p + (UID++);

// ================= snow =================
// deterministic falling flakes. o: {n, seed, x0,y0,w,h, size, speed, wind, col, op}
function snow(t, o) {
  const r = rng(o.seed || 1); let s = '';
  const w = o.w ?? W + 80, h = o.h ?? H + 40, x0 = o.x0 ?? -40, y0 = o.y0 ?? -20;
  for (let i = 0; i < o.n; i++) {
    const bx = r() * w, by = r() * h, sp = o.speed * (0.75 + r() * 0.5), ph = r() * 6.28, sz = o.size * (0.6 + r() * 0.7);
    const x = x0 + ((bx + (o.wind ?? 8) * t + Math.sin(t * (0.6 + r() * 0.5) + ph) * o.size * 3) % w + w) % w;
    const y = y0 + ((by + sp * t) % h + h) % h;
    s += `<polygon points="${f1(x)},${f1(y - sz)} ${f1(x + sz * .8)},${f1(y)} ${f1(x)},${f1(y + sz)} ${f1(x - sz * .8)},${f1(y)}"/>`;
  }
  return `<g fill="${o.col}" opacity="${o.op ?? 1}">${s}</g>`;
}
// 3 parallax depths of snow in screen space (camera-independent near layers); k scales density
function snowLayers(t, o = {}) {
  const c = o.col || '#9fb0c2', kk = o.k ?? 1;
  return snow(t, { n: Math.round(150 * kk), seed: 11, size: 1.1, speed: 26, wind: 6, col: c, op: 0.45 * (o.op ?? 1) }) +
         snow(t, { n: Math.round(70 * kk), seed: 12, size: 2.0, speed: 48, wind: 12, col: c, op: 0.6 * (o.op ?? 1) }) +
         snow(t, { n: Math.round(18 * kk), seed: 13, size: 3.6, speed: 95, wind: 22, col: o.near || c, op: 0.55 * (o.op ?? 1) });
}

// ================= pine =================
// base (x,y), height h. cols: {d (shadow side), m (lit side), s (snow)}. Light from the right.
function pine(x, y, h, cols, seed = 1) {
  const r = rng(seed); let s = '';
  const wd = h * (0.44 + r() * 0.1);
  s += P([[x - h * .03, y], [x + h * .03, y], [x + h * .025, y - h * .2], [x - h * .025, y - h * .2]], cols.d);
  const tiers = 4;
  for (let i = 0; i < tiers; i++) {
    const k0 = i / tiers, top = y - h * (0.28 + k0 * 0.72) - h * 0.2 * (i === tiers - 1 ? 0.25 : 0);
    const base = y - h * (0.1 + k0 * 0.68), hw = wd * (1 - k0 * 0.72) * (0.92 + r() * 0.16);
    const jl = (r() - .5) * hw * .2, jr = (r() - .5) * hw * .2;
    // shadow half + lit half (2 tones), snow on the upper edge of the lit side
    s += P([[x, top], [x - hw + jl, base], [x - hw * .45, base - h * .035], [x, base + h * .01]], cols.d);
    s += P([[x, top], [x + hw + jr, base], [x + hw * .4, base - h * .03], [x, base + h * .01]], cols.m);
    s += P([[x, top], [x + hw * .62, base - (base - top) * .35], [x + hw * .2, base - (base - top) * .42]], cols.s);
    s += P([[x - hw * .1, top + (base - top) * .18], [x - hw * .55, base - (base - top) * .3], [x - hw * .25, base - (base - top) * .36]], cols.s, 'opacity="0.55"');
  }
  return s;
}

// ================= Calder Pass (window view / establishing) =================
// "pass space" is 1280x720 as seen from the gatehouse, looking up the road.
function chaikin(pts, it) {
  for (let n = 0; n < it; n++) {
    const o = [pts[0]];
    for (let i = 0; i < pts.length - 1; i++) { const a = pts[i], b = pts[i + 1]; o.push([lerp(a[0], b[0], .25), lerp(a[1], b[1], .25)], [lerp(a[0], b[0], .75), lerp(a[1], b[1], .75)]); }
    o.push(pts[pts.length - 1]); pts = o;
  }
  return pts;
}
const ROADW = y => Math.max(4, 5 + (y - 240) * 0.17);
const ROAD = (() => {
  const c = chaikin([[118, 246], [250, 258], [1030, 312], [1092, 328], [1070, 352], [205, 446], [150, 466], [182, 492], [620, 600], [745, 668], [790, 800]], 4);
  const L = [0]; for (let i = 1; i < c.length; i++) L.push(L[i - 1] + Math.hypot(c[i][0] - c[i - 1][0], c[i][1] - c[i - 1][1]));
  return { pts: c, L, total: L[L.length - 1] };
})();
function roadAt(u) { // u in [0,1] along the road from the top; returns {x,y,hx,hy}. u < 0 continues off the top-left.
  if (u < 0) { const p0 = ROAD.pts[0], d0 = -u * ROAD.total; return { x: p0[0] - d0 * 0.996, y: p0[1] - d0 * 0.09, hx: 0.996, hy: 0.09 }; }
  const d = clamp(u) * ROAD.total; let i = 1; while (i < ROAD.L.length - 1 && ROAD.L[i] < d) i++;
  const a = ROAD.pts[i - 1], b = ROAD.pts[i], k = (d - ROAD.L[i - 1]) / Math.max(1e-6, ROAD.L[i] - ROAD.L[i - 1]);
  const hx = b[0] - a[0], hy = b[1] - a[1], m = Math.hypot(hx, hy) || 1;
  return { x: lerp(a[0], b[0], k), y: lerp(a[1], b[1], k), hx: hx / m, hy: hy / m };
}
function roadDist(x, y) {
  let best = 1e9; const p = ROAD.pts;
  for (let i = 0; i < p.length - 1; i += 1) {
    const ax = p[i][0], ay = p[i][1], bx = p[i + 1][0], by = p[i + 1][1], dx = bx - ax, dy = by - ay;
    const k = clamp(((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy || 1)); best = Math.min(best, Math.hypot(x - ax - dx * k, y - ay - dy * k));
  }
  return best;
}
const ROADPOLY = (() => {
  const L = [], R = [], p = ROAD.pts;
  for (let i = 0; i < p.length; i++) {
    const a = p[Math.max(0, i - 1)], b = p[Math.min(p.length - 1, i + 1)], dx = b[0] - a[0], dy = b[1] - a[1], m = Math.hypot(dx, dy) || 1;
    const w = ROADW(p[i][1]) / 2; L.push([p[i][0] - dy / m * w, p[i][1] + dx / m * w]); R.push([p[i][0] + dy / m * w, p[i][1] - dx / m * w]);
  }
  return { L, R };
})();
// The road is drawn per leg so lower legs overlap upper ones correctly
function roadSvg(fill, edge) {
  const { L, R } = ROADPOLY; let s = '';
  const w0 = ROADW(246) / 2;
  s += P([[-400, 216 - w0 + 3], [ROAD.pts[0][0] + 2, ROAD.pts[0][1] - w0], [ROAD.pts[0][0] + 2, ROAD.pts[0][1] + w0 + 2], [-400, 216 + w0 + 3]], edge);
  s += P([[-400, 216 - w0], [ROAD.pts[0][0] + 2, ROAD.pts[0][1] - w0], [ROAD.pts[0][0] + 2, ROAD.pts[0][1] + w0], [-400, 216 + w0]], fill);
  // downhill bank shadow (a thin darker band under the road), then the road band
  const n = L.length, step = 24;
  for (let i = 0; i < n - 1; i += step) {
    const j = Math.min(n - 1, i + step + 1);
    const l = L.slice(i, j + 1), r = R.slice(i, j + 1);
    const yy = (l[0][1] + l[l.length - 1][1]) / 2, bank = ROADW(yy) * 0.28;
    s += P([...l.map(p => [p[0], p[1] + bank]), ...r.slice().reverse().map(p => [p[0], p[1] + bank])], edge);
    s += P([...l, ...r.slice().reverse()], fill);
  }
  return s;
}
const TREES = (() => {
  const r = rng(77), out = [];
  let tries = 0;
  while (out.length < 400 && tries++ < 9000) {
    const y = 212 + Math.pow(r(), 1.15) * 520, x = -40 + r() * 1360;
    const h = 12 + (y - 205) * 0.36 * (0.75 + r() * 0.5);
    if (roadDist(x, y) < ROADW(y) * 0.7 + h * 0.2) continue;
    if (x > 940 && y > 600) continue; // gatehouse clearing
    out.push({ x, y, h, seed: Math.floor(r() * 1e6) });
  }
  // ridge-line forest band (small, dense)
  for (let i = 0; i < 150; i++) { const x = -30 + i * 9 + r() * 8, y = 202 + Math.sin(i * 0.2) * 6 + r() * 12; out.push({ x, y, h: 12 + r() * 14, seed: i * 13 + 5 }); }
  return out.sort((a, b) => a.y - b.y);
})();
// o: {u (car position 0..1 or null), light (0..1), lcol, blue (0..1 'bluer, brighter' snow), day (0..1 morning), gate, house, tracks}
function pass(t, o = {}) {
  const day = o.day ?? 0, bl = o.blue ?? 0;
  const pc = (night, morn) => mixc(night, morn, day);
  const hill = mixc(pc(K.hill, K.mSnow2), '#3e5068', bl * (1 - day));
  const hill2 = mixc(pc(K.hill2, K.mShadow), '#33435a', bl * (1 - day));
  const tc = { d: pc(K.treeD, K.mTreeD), m: pc(K.treeM, K.mTreeM), s: mixc(pc(K.treeS, K.mTreeS), '#5a7090', bl * (1 - day)) };
  let s = rect(-60, -60, W + 120, 400, pc(K.sky, K.mSky));
  // far peaks with flat snow facets
  s += P([[-60, 210], [90, 120], [210, 150], [330, 70], [470, 140], [600, 95], [760, 30], [930, 120], [1060, 80], [1200, 150], [1340, 110], [1340, 240], [-60, 240]], pc(K.peak, '#7f8c98'));
  const cap = pc(K.peakSnow, '#c4ccd2');
  s += P([[300, 98], [330, 70], [372, 112], [352, 108], [340, 126], [322, 104]], cap) + P([[722, 70], [760, 30], [828, 98], [800, 92], [784, 118], [766, 86], [748, 98]], cap);
  s += P([[1032, 104], [1060, 80], [1098, 116], [1078, 112], [1066, 130]], cap) + P([[560, 122], [600, 95], [640, 120], [616, 116], [602, 132]], cap);
  // hillside
  s += P([[-60, 215], [400, 196], [900, 205], [1340, 190], [1340, 800], [-60, 800]], hill);
  s += P([[-60, 330], [300, 300], [700, 360], [1340, 330], [1340, 420], [800, 470], [-60, 420]], hill2, 'opacity="0.6"');
  s += P([[-60, 520], [500, 520], [1340, 560], [1340, 640], [-60, 600]], hill2, 'opacity="0.5"');
  s += roadSvg(mixc(pc(K.road, '#9da8b0'), '#5d7590', bl * (1 - day)), pc(K.roadEdge, K.mShadow));
  // car + beams
  let car = null, beam = '', beamPoly = null;
  if (o.u != null) {
    const p = roadAt(o.u), w = ROADW(p.y), L = w * 7.5 * (o.reach ?? 1), sp = 0.42;
    const lk = o.light ?? 1, lc = o.lcol || K.hlWhite;
    const ang = Math.atan2(p.hy, p.hx);
    const a1 = [p.x + Math.cos(ang - sp) * L, p.y + Math.sin(ang - sp) * L], a2 = [p.x + Math.cos(ang + sp) * L, p.y + Math.sin(ang + sp) * L];
    beamPoly = [[p.x, p.y], a1, [p.x + Math.cos(ang) * L * 1.08, p.y + Math.sin(ang) * L * 1.08], a2];
    if (lk > 0.01) {
      beam += P(beamPoly, lc, `opacity="${(0.16 * lk).toFixed(3)}"`);
      beam += P([[p.x, p.y], [p.x + Math.cos(ang - sp * .5) * L * .75, p.y + Math.sin(ang - sp * .5) * L * .75], [p.x + Math.cos(ang + sp * .5) * L * .75, p.y + Math.sin(ang + sp * .5) * L * .75]], lc, `opacity="${(0.16 * lk).toFixed(3)}"`);
    }
    // headlight pair: separation perpendicular to the (de-compressed) world heading
    const wx = p.hx, wy = p.hy / 0.4, m = Math.hypot(wx, wy) || 1, px = -wy / m, py = wx / m * 0.4;
    const sep = w * 0.32, rr = Math.max(2.0, w * 0.09);
    car = { p, w, lk, lc, l1: [p.x + px * sep, p.y + py * sep], l2: [p.x - px * sep, p.y - py * sep], rr };
  }
  const drawTrees = (pred, cols, extra = '') => { let q = ''; for (const tr of TREES) if (pred(tr) && !(o.skip && o.skip(tr))) q += pine(tr.x, tr.y, tr.h, cols, tr.seed); return q; };
  const carY = car ? car.p.y + 2 : 9999;
  s += drawTrees(tr => tr.y <= carY, tc);
  if (o.house) s += houseFar(day);
  if (car) {
    if (beamPoly && car.lk > 0.01) {
      // beam-lit trees: the same trees in a lit palette, clipped to the beam cone
      const id = uid('bm'), lit = { d: mixc(tc.d, car.lc, 0.18 * car.lk), m: mixc(tc.m, car.lc, 0.5 * car.lk), s: mixc(tc.s, car.lc, 0.8 * car.lk) };
      s += `<clipPath id="${id}">${P(beamPoly, '#fff')}</clipPath>`;
      s += `<g clip-path="url(#${id})">${roadSvg(mixc(K.road, car.lc, 0.55 * car.lk), K.roadEdge)}${drawTrees(tr => tr.y <= carY + 400 && Math.abs(tr.y - car.p.y) < 260, lit)}</g>`;
      s += beam;
    }
    // car body (dark, tiny at this distance) + lamps
    const cw = car.w * 0.75;
    s += P([[car.p.x - cw * .55, car.p.y - cw * .35], [car.p.x + cw * .55, car.p.y - cw * .35], [car.p.x + cw * .6, car.p.y + cw * .12], [car.p.x - cw * .6, car.p.y + cw * .12]], '#0b0d10');
  }
  s += drawTrees(tr => tr.y > carY, tc);
  if (car && car.lk > 0.01) {  // lamps bleed through the foreground pines
    s += `<circle cx="${f1(car.p.x)}" cy="${f1(car.p.y)}" r="${f1(Math.max(22, car.rr * 7))}" fill="${car.lc}" opacity="${(0.6 * car.lk).toFixed(3)}" filter="url(#blur8)"/>`;
    for (const l of [car.l1, car.l2]) s += glowDot(l[0], l[1], Math.max(5, car.rr * 2.5), '#ffffff', 0.7 * car.lk, 'blur3') + P(facetEll(l[0], l[1], car.rr, car.rr * .8, 6), mixc('#2a2620', '#fffaf0', car.lk));
  }
  if (o.gate) s += gateFar(day);
  return s;
}
// gatehouse roof + window glow seen from above/behind (establishing shot)
function houseFar(day) {
  let s = '';
  const glow = 1 - day;
  s += P([[1010, 640], [1170, 650], [1260, 700], [1050, 712]], K.sodium, `opacity="${(0.22 * glow).toFixed(3)}"`); // spill on snow
  s += P([[990, 655], [1150, 662], [1150, 760], [990, 760]], mixc('#2a1e16', '#4a4440', day));
  s += P([[1150, 662], [1250, 640], [1250, 740], [1150, 760]], mixc('#1c140f', '#3a3532', day));
  s += P([[975, 660], [1070, 610], [1160, 666]], mixc('#3f4c5c', '#d3dbe0', day)) + P([[1070, 610], [1235, 592], [1265, 642], [1160, 666]], mixc('#2c3746', '#b5bfc7', day));
  s += P([[1010, 690], [1120, 694], [1120, 740], [1010, 738]], mixc(K.sodium, '#59646e', day));
  s += P([[1186, 600], [1198, 600], [1198, 570], [1186, 570]], '#121212');
  return s;
}
function gateFar(day) {
  const st = mixc('#55626e', '#4a5560', day), st2 = mixc('#2e3640', '#3a444e', day);
  return P([[650, 650], [656, 650], [656, 690], [650, 690]], st2) + P([[650, 652], [880, 668], [880, 674], [650, 658]], st) + P([[874, 666], [880, 666], [880, 700], [874, 700]], st2);
}

// ================= helpers =================
function ringPath(cx, cy, rx, ry, th, n, fill, extra = '') { // flat faceted ring (evenodd)
  const o = facetEll(cx, cy, rx, ry, n), i = facetEll(cx, cy, rx - th, ry - th, n);
  const d = 'M' + o.map(p => f1(p[0]) + ',' + f1(p[1])).join('L') + 'Z M' + i.reverse().map(p => f1(p[0]) + ',' + f1(p[1])).join('L') + 'Z';
  return `<path d="${d}" fill="${fill}" fill-rule="evenodd" ${extra}/>`;
}
function glowDot(x, y, r, col, op, f = 'blur20') { return `<circle cx="${f1(x)}" cy="${f1(y)}" r="${f1(r)}" fill="${col}" opacity="${clamp(op).toFixed(3)}" filter="url(#${f})"/>`; }
// headlight colour over the dying fade (k: 1 fresh .. 0 dead): white -> yellow -> orange -> nothing
function hlColour(k) {
  if (k > 0.66) return mixc(K.hlYellow, K.hlWhite, (k - 0.66) / 0.34);
  if (k > 0.33) return mixc(K.hlOrange, K.hlYellow, (k - 0.33) / 0.33);
  return mixc('#5a2a12', K.hlOrange, k / 0.33);
}

// ================= the gate =================
// steel swing arm with a padlocked chain. Arm from pivot post (x0) to rest post (x1) at height y (screen space).
// o: {s (scale), cap (snow on the arm 0..1), day, lit (0..1 warm spill), col (light colour)}
function gate(x0, x1, y, o = {}) {
  const s = o.s ?? 1, day = o.day ?? 0, cap = o.cap ?? 0.3;
  const st = mixc('#56636f', '#76828c', day), st2 = mixc('#2b333c', '#4d5862', day), st3 = mixc('#8496a3', '#aab6bf', day);
  const sn = mixc('#5a6b7e', '#d5dde2', day);
  const th = 15 * s, post = 22 * s, ph = 120 * s;
  let g_ = '';
  // posts (pivot post + rest post with a fork), with a ground shadow
  g_ += P([[x0 - post * 2, y + ph], [x0 + post * 3, y + ph], [x0 + post * 4.6, y + ph + 10 * s], [x0 - post * 1.2, y + ph + 12 * s]], mixc('#121820', '#8e9aa5', day), 'opacity="0.7"');
  g_ += P([[x0 - post / 2, y - 18 * s], [x0 + post / 2, y - 18 * s], [x0 + post / 2, y + ph], [x0 - post / 2, y + ph]], st) + P([[x0 - post / 2, y - 18 * s], [x0 - post * .1, y - 18 * s], [x0 - post * .1, y + ph], [x0 - post / 2, y + ph]], st2);
  g_ += P([[x1 - post * .45, y - 4 * s], [x1 + post * .45, y - 4 * s], [x1 + post * .45, y + ph], [x1 - post * .45, y + ph]], st) + P([[x1 - post * .45, y - 4 * s], [x1 - post * .05, y - 4 * s], [x1 - post * .05, y + ph], [x1 - post * .45, y + ph]], st2);
  g_ += P([[x1 - post * .7, y - 14 * s], [x1 - post * .45, y - 14 * s], [x1 - post * .45, y + th * 1.2], [x1 - post * .7, y + th * 1.2]], st) + P([[x1 + post * .45, y - 14 * s], [x1 + post * .7, y - 14 * s], [x1 + post * .7, y + th * 1.2], [x1 + post * .45, y + th * 1.2]], st2);
  // counterweight behind the pivot
  g_ += P([[x0 - 70 * s, y - 14 * s], [x0 - 10 * s, y - 14 * s], [x0 - 10 * s, y + th + 18 * s], [x0 - 70 * s, y + th + 18 * s]], st2) + P([[x0 - 70 * s, y - 14 * s], [x0 - 10 * s, y - 14 * s], [x0 - 14 * s, y - 6 * s], [x0 - 66 * s, y - 6 * s]], st);
  // arm: square tube, top face lit, front face base, underside shadow
  g_ += P([[x0, y], [x1 + post * .3, y + 2 * s], [x1 + post * .3, y + th + 2 * s], [x0, y + th]], st);
  g_ += P([[x0, y + th * .62], [x1 + post * .3, y + th * .62 + 2 * s], [x1 + post * .3, y + th + 2 * s], [x0, y + th]], st2);
  g_ += P([[x0, y - 2 * s], [x1 + post * .3, y], [x1 + post * .3, y + 3 * s], [x0, y + 1 * s]], st3);
  // reflector plates (bone, not red: red is reserved for the counter + title)
  for (let i = 1; i < 5; i++) { const xx = lerp(x0, x1, i / 5); g_ += P([[xx - 14 * s, y + 4 * s], [xx + 14 * s, y + 4 * s], [xx + 14 * s, y + th - 4 * s], [xx - 14 * s, y + th - 4 * s]], mixc('#9a937e', '#c8c2ae', day)); }
  // snow cap along the top, growing with cap
  if (cap > 0) {
    const hgt = 3 * s + cap * 14 * s, r = rng(5), pts = [[x0 - 6 * s, y + 1 * s]];
    for (let i = 0; i <= 16; i++) { const xx = lerp(x0, x1 + post * .3, i / 16); pts.push([xx, y - hgt * (0.7 + r() * 0.5) + (i / 16) * 2 * s]); }
    pts.push([x1 + post * .5, y + 3 * s]);
    g_ += P(pts, sn) + P(pts.slice(0, 9).concat([[lerp(x0, x1, .5), y + 1 * s]]), mixc(sn, '#ffffff', 0.12));
  }
  // chain from the arm end around the rest post, padlock
  const cx = x1 + post * .1, cy = y + th + 2 * s;
  let ch = '';
  for (let i = 0; i < 9; i++) {
    const k = i / 8, xx = cx + Math.sin(k * Math.PI) * 26 * s - k * 4 * s, yy = cy + k * 70 * s, vert = i % 2 === 0;
    ch += vert ? `<rect x="${f1(xx - 3.2 * s)}" y="${f1(yy - 6 * s)}" width="${f1(6.4 * s)}" height="${f1(12 * s)}" rx="${f1(3 * s)}" fill="none" stroke="${st3}" stroke-width="${f1(1.8 * s)}"/>`
      : `<rect x="${f1(xx - 1.2 * s)}" y="${f1(yy - 6 * s)}" width="${f1(2.4 * s)}" height="${f1(12 * s)}" fill="${st2}"/>`;
  }
  const lx = cx + 6 * s, ly = cy + 76 * s;
  ch += `<path d="M${f1(lx - 9 * s)},${f1(ly)} L${f1(lx - 9 * s)},${f1(ly - 12 * s)} L${f1(lx - 5 * s)},${f1(ly - 18 * s)} L${f1(lx + 5 * s)},${f1(ly - 18 * s)} L${f1(lx + 9 * s)},${f1(ly - 12 * s)} L${f1(lx + 9 * s)},${f1(ly)}" fill="none" stroke="${st3}" stroke-width="${f1(3.2 * s)}"/>`;
  ch += P([[lx - 15 * s, ly], [lx + 15 * s, ly], [lx + 15 * s, ly + 20 * s], [lx + 9 * s, ly + 27 * s], [lx - 9 * s, ly + 27 * s], [lx - 15 * s, ly + 20 * s]], mixc('#8d7440', '#a68c58', day));
  ch += P([[lx - 15 * s, ly], [lx - 4 * s, ly], [lx - 4 * s, ly + 27 * s], [lx - 9 * s, ly + 27 * s], [lx - 15 * s, ly + 20 * s]], mixc('#5a4826', '#76603a', day));
  ch += P([[lx + 2 * s, ly + 9 * s], [lx + 6 * s, ly + 9 * s], [lx + 5 * s, ly + 17 * s], [lx + 3 * s, ly + 17 * s]], '#141414');
  return g_ + ch;
}

// ================= ground-level view up the road from the gate =================
// o: {day, cap, car: {d (0 near .. 1 far), light, lcol}, critter: svg-fn(roadAt), snowOp, beamsSnow}
const GROAD = d => ({ x: lerp(700, 655, d) + Math.sin(d * 3) * 18, y: lerp(720, 300, Math.pow(d, 0.55)), w: lerp(640, 24, Math.pow(d, 0.42)) });
const GTREES = (() => {
  const r = rng(91), out = [];
  for (let i = 0; i < 150; i++) {
    const d = Math.pow(r(), 0.8), side = r() < .5 ? -1 : 1, rp = GROAD(d * 0.95);
    const off = rp.w / 2 + 12 + r() * (60 + (1 - d) * 520);
    const x = rp.x + side * off, y = rp.y + 6 + r() * 8, h = 50 + (1 - d) * 420 * (0.7 + r() * 0.5);
    if (x < -200 || x > 1480) continue;
    out.push({ x, y, h: Math.min(h, 520), seed: i * 7 + 3 });
  }
  return out.sort((a, b) => a.y - b.y);
})();
function gateView(t, o = {}) {
  const day = o.day ?? 0, pc = (a, b) => mixc(a, b, day);
  let s = rect(-60, -60, W + 120, 420, pc(K.sky, K.mSky));
  s += P([[-60, 290], [200, 220], [420, 250], [640, 190], [900, 240], [1100, 210], [1340, 250], [1340, 330], [-60, 330]], pc(K.peak, '#7d8994'));
  s += rect(-60, 300, W + 120, 500, pc(K.hill, K.mSnow2));
  // far forest wall
  const ft = { d: pc(K.treeD, K.mTreeD), m: pc(K.treeM, K.mTreeM), s: pc(K.treeS, K.mTreeS) };
  for (let i = 0; i < 70; i++) { const x = -40 + i * 20 + (i * 37 % 11), y = 312 + (i * 53 % 9); s += pine(x, y, 60 + (i * 29 % 40), ft, i + 400); }
  // road
  const pts = []; for (let i = 0; i <= 24; i++) pts.push(GROAD(i / 24));
  const roadCol = pc('#3f4d5e', '#e2e7ea');
  s += P([...pts.map(p => [p.x - p.w / 2 - 14 * (p.w / 640), p.y]), ...pts.slice().reverse().map(p => [p.x + p.w / 2 + 14 * (p.w / 640), p.y])], pc(K.roadEdge, K.mShadow));
  s += P([...pts.map(p => [p.x - p.w / 2, p.y]), ...pts.slice().reverse().map(p => [p.x + p.w / 2, p.y])], roadCol);
  // car and beams (front view, coming toward us)
  let carSvg = '', beamSvg = '', beamClip = null;
  if (o.car) {
    const c = o.car, rp = GROAD(c.d), sc = rp.w / 640 * 1.4 * (c.scale ?? 1), lk = c.light ?? 1, lc = c.lcol || K.hlYellow;
    const cx = rp.x, cy = rp.y;
    if (lk > 0.01) {
      const L = 900 * Math.min(1, sc * 3 + 0.4);
      const b1 = [[cx - 58 * sc, cy - 40 * sc], [cx - 30 * sc, cy - 40 * sc], [cx - 30 * sc + L * 0.35, cy + L * 0.75], [cx - 58 * sc - L * 0.75, cy + L * 0.75]];
      const b2 = [[cx + 30 * sc, cy - 40 * sc], [cx + 58 * sc, cy - 40 * sc], [cx + 58 * sc + L * 0.75, cy + L * 0.75], [cx + 30 * sc - L * 0.35, cy + L * 0.75]];
      beamClip = [b1, b2];
      beamSvg += P(b1, lc, `opacity="${(0.085 * lk).toFixed(3)}"`) + P(b2, lc, `opacity="${(0.085 * lk).toFixed(3)}"`);
      // lit pool on the road in front of the car
      beamSvg += P([[cx - 70 * sc, cy + 2 * sc], [cx + 70 * sc, cy + 2 * sc], [cx + 260 * sc, cy + 160 * sc], [cx - 260 * sc, cy + 160 * sc]], lc, `opacity="${(0.22 * lk).toFixed(3)}"`);
    }
    carSvg = carFront(cx, cy, sc, { light: lk, lcol: lc, day });
  }
  const tc = ft;
  const cy0 = o.car ? GROAD(o.car.d).y : 9999;
  // depth order: a far critter with a road position (critterFarY) sits between the trees behind it and the trees in front of it
  const cz = o.critterFarY ?? cy0, z1 = Math.min(cy0, cz), z2 = Math.max(cy0, cz);
  const crit = o.critterFar || '', carL = beamSvg + carSvg;
  for (const tr of GTREES) if (tr.y <= z1) s += pine(tr.x, tr.y, tr.h, tc, tr.seed);
  s += cz <= cy0 ? crit : carL;
  for (const tr of GTREES) if (tr.y > z1 && tr.y <= z2) s += pine(tr.x, tr.y, tr.h, tc, tr.seed);
  s += cz <= cy0 ? carL : crit;
  for (const tr of GTREES) if (tr.y > z2) s += pine(tr.x, tr.y, tr.h, tc, tr.seed);
  if (o.critter) s += o.critter;
  // snow in the beams (the hero image): bright flakes clipped to the beam cones
  if (beamClip && (o.car.light ?? 1) > 0.02) {
    const id = uid('gb');
    s += `<clipPath id="${id}">${P(beamClip[0], '#fff')}${P(beamClip[1], '#fff')}</clipPath>`;
    s += `<g clip-path="url(#${id})">${snow(t, { n: 260, seed: 41, size: 1.6, speed: 40, wind: 10, col: o.car.lcol || K.hlYellow, op: 0.9 * o.car.light })}${snow(t, { n: 80, seed: 42, size: 2.8, speed: 70, wind: 16, col: o.car.lcol || K.hlYellow, op: 0.8 * o.car.light })}</g>`;
  }
  if (o.gate !== false) s += gate(o.gx0 ?? 250, o.gx1 ?? 1030, o.gy ?? 470, { s: o.gs ?? 1, cap: o.cap ?? 0.4, day });
  if (o.critterFront) s += o.critterFront;   // crosses IN FRONT of the gate (hooves below the post base)
  return s;
}

// ================= the car =================
// long, boxy 1980s sedan, square front end, dark paint, old yellowish sealed-beam headlights.
// front view: (x,y) = ground centre, sc = px per unit (car is 200 units wide)
function carFront(x, y, sc, o = {}) {
  const lk = o.light ?? 1, lc = o.lcol || K.hlYellow, day = o.day ?? 0;
  const body = mixc('#1b1f25', '#2a2f36', day), body2 = '#101317', lit = mixc('#3d4650', '#59636c', day), chrome = '#4f565d';
  const T = pts => pts.map(([a, b]) => [x + a * sc, y + b * sc]);
  let s = P(T([[-118, 2], [118, 2], [100, 8], [-100, 8]]), '#07090b', 'opacity="0.8"');
  s += P(T([[-96, -16], [-66, -16], [-66, 2], [-96, 2]]), '#08090b') + P(T([[66, -16], [96, -16], [96, 2], [66, 2]]), '#08090b');
  s += P(T([[-104, -64], [104, -64], [106, -22], [-106, -22]]), body);
  s += P(T([[-106, -36], [106, -36], [106, -22], [-106, -22]]), chrome) + P(T([[-106, -36], [106, -36], [106, -33], [-106, -33]]), '#7a828a');
  s += P(T([[-36, -60], [36, -60], [36, -40], [-36, -40]]), '#16191c');
  for (let i = 0; i < 4; i++) s += P(T([[-34, -57 + i * 5], [34, -57 + i * 5], [34, -55 + i * 5], [-34, -55 + i * 5]]), '#3a4047');
  s += P(T([[-96, -74], [96, -74], [104, -64], [-104, -64]]), lit);
  s += P(T([[-84, -74], [84, -74], [68, -110], [-68, -110]]), '#0b0e12') + P(T([[-60, -106], [-30, -106], [-62, -78], [-80, -78]]), '#232c36');
  s += P(T([[-68, -110], [68, -110], [64, -115], [-64, -115]]), body2);
  s += P(T([[-92, -74], [-84, -74], [-68, -110], [-72, -110]]), body2) + P(T([[92, -74], [84, -74], [68, -110], [72, -110]]), body2);
  // quad rectangular lamps
  const lamp = (a) => {
    let q = '';
    for (const dx of [0, 22]) {
      const xx = a < 0 ? -94 + dx : 52 + dx;
      q += P(T([[xx, -60], [xx + 20, -60], [xx + 20, -42], [xx, -42]]), lk > 0.01 ? mixc('#3a3426', lc, lk) : '#2a2a26');
    }
    return q;
  };
  s += lamp(-1) + lamp(1);
  if (lk > 0.01) {
    s += glowDot(x - 72 * sc, y - 51 * sc, 46 * sc, lc, 0.75 * lk) + glowDot(x + 72 * sc, y - 51 * sc, 46 * sc, lc, 0.75 * lk);
    s += glowDot(x - 72 * sc, y - 51 * sc, 16 * sc, '#ffffff', 0.5 * lk * lk, 'blur8') + glowDot(x + 72 * sc, y - 51 * sc, 16 * sc, '#ffffff', 0.5 * lk * lk, 'blur8');
  }
  return s;
}
// 3/4 front view, low angle. (x,y) = ground under the front-left corner, sc px per unit.
function car34(x, y, sc, o = {}) {
  const lk = o.light ?? 1, lc = o.lcol || K.hlYellow;
  const T = pts => pts.map(([a, b]) => [x + a * sc, y + b * sc]);
  const body = '#1a1e24', body2 = '#0f1216', lit = '#3a444f', rim = '#56677a', chrome = '#4c535a';
  let s = P(T([[-40, 6], [560, -6], [620, 10], [-10, 28]]), '#06080a', 'opacity="0.85"');
  // far side wheels hint, side panel, front face
  s += P(T([[150, -40], [600, -60], [604, -22], [150, -4]]), body);                      // side lower panel
  s += P(T([[150, -40], [600, -60], [600, -54], [150, -33]]), rim);                      // beltline rim (sky-lit)
  s += P(T([[150, -40], [600, -60], [596, -92], [160, -86]]), body2);                    // side upper (door tops)
  s += P(T([[0, -10], [150, -4], [150, -40], [160, -86], [4, -90]]), body);              // front face
  s += P(T([[4, -90], [160, -86], [380, -100], [210, -104]]), lit);                      // long flat hood
  s += P(T([[210, -104], [380, -100], [430, -150], [300, -156]]), '#0a0d11');            // windshield
  s += P(T([[232, -110], [262, -110], [330, -150], [312, -152]]), '#25303c');            // windshield glint
  s += P(T([[300, -156], [430, -150], [560, -144], [470, -150]]), body2);                // roof
  s += P(T([[380, -100], [596, -92], [566, -144], [430, -150]]), '#0c0f13');             // side glass
  s += P(T([[478, -96], [496, -96], [520, -146], [506, -147]]), body2);                  // B pillar
  s += P(T([[380, -100], [596, -92], [596, -95], [380, -103]]), rim);
  // wheel arches + wheels
  s += P(facetEll(x + 250 * sc, y - 18 * sc, 44 * sc, 40 * sc, 10), '#050607') + P(facetEll(x + 250 * sc, y - 14 * sc, 30 * sc, 30 * sc, 8, o.wheel ?? 0), '#2a2e33') + P(facetEll(x + 250 * sc + Math.cos(o.wheel ?? 0) * 16 * sc, y - 14 * sc + Math.sin(o.wheel ?? 0) * 16 * sc, 5 * sc, 5 * sc, 5), '#3d434a');
  s += P(facetEll(x + 540 * sc, y - 30 * sc, 38 * sc, 34 * sc, 10), '#050607') + P(facetEll(x + 540 * sc, y - 26 * sc, 25 * sc, 25 * sc, 8, o.wheel ?? 0), '#24282d') + P(facetEll(x + 540 * sc + Math.cos(o.wheel ?? 0) * 13 * sc, y - 26 * sc + Math.sin(o.wheel ?? 0) * 13 * sc, 4 * sc, 4 * sc, 5), '#383e45');
  // bumper + grille on the square front face
  s += P(T([[-6, -8], [154, -2], [154, -22], [-4, -30]]), chrome) + P(T([[-4, -30], [154, -22], [154, -25], [-4, -33]]), '#7a838b');
  s += P(T([[50, -44], [110, -42], [112, -76], [52, -80]]), '#14171a');
  for (let i = 0; i < 4; i++) s += P(T([[52, -48 - i * 8], [111, -46 - i * 8], [111, -48 - i * 8], [52, -50 - i * 8]]), '#3a4047');
  const lamps = [[8, 46], [118, 152]];
  for (const [a, b] of lamps) s += P(T([[a, -44], [b, -42], [b, -76], [a, -80]]), lk > 0.01 ? mixc('#3a3426', lc, lk) : '#2a2a26');
  if (lk > 0.01) for (const [a, b] of lamps) {
    const cx = x + (a + b) / 2 * sc, cy = y - 61 * sc;
    s += glowDot(cx, cy, 60 * sc, lc, 0.8 * lk) + glowDot(cx, cy, 20 * sc, '#ffffff', 0.55 * lk * lk, 'blur8');
  }
  return s;
}

// ================= props =================
// brass hand tally counter, front view (close-up). v = count (float; rolls the ones wheel), press 0..1 plunger.
// o.dark (0..1) darkens to the night palette; o.glow digit glow
function counter(cx, cy, R, v, press, o = {}) {
  const dk = o.dark ?? 0, br = mixc(K.brass, '#3e3424', dk), br2 = mixc(K.brass2, '#1d170f', dk), br3 = mixc(K.brass3, '#6a6a6a', dk * 0.8);
  let s = '';
  // finger ring under the body
  s += ringPath(cx - R * .1, cy + R * 1.05, R * .55, R * .5, R * .14, 12, br2);
  s += ringPath(cx - R * .1, cy + R * 1.02, R * .55, R * .5, R * .08, 12, br, `opacity="0.9"`);
  // plunger (top right), drops with press
  const pd = press * R * 0.16;
  s += P([[cx + R * .2, cy - R * .92 + pd], [cx + R * .46, cy - R * .86 + pd], [cx + R * .46, cy - R * .62], [cx + R * .2, cy - R * .66]], br2);
  s += P([[cx + R * .06, cy - R * 1.12 + pd], [cx + R * .6, cy - R * 1.02 + pd], [cx + R * .58, cy - R * .9 + pd], [cx + R * .08, cy - R * .98 + pd]], br);
  s += P([[cx + R * .06, cy - R * 1.12 + pd], [cx + R * .6, cy - R * 1.02 + pd], [cx + R * .52, cy - R * 1.08 + pd], [cx + R * .14, cy - R * 1.15 + pd]], br3);
  // reset knob (right side)
  s += P(facetEll(cx + R * 1.06, cy - R * .12, R * .16, R * .2, 8), br2) + P(facetEll(cx + R * 1.1, cy - R * .14, R * .1, R * .13, 6), br);
  // body: faceted disc, hard shadow facet lower-left, lit sliver upper-right
  const body = facetEll(cx, cy, R, R * .96, 16, 0.1);
  s += P(body, br);
  s += P([body[5], body[6], body[7], body[8], body[9], body[10], [cx - R * .2, cy + R * .3]], br2);
  s += P([body[13], body[14], body[15], [cx + R * .55, cy - R * .5]], br3);
  s += ringPath(cx, cy, R * .8, R * .77, R * .05, 16, br2, 'opacity="0.6"');
  // digit window: 4 wheels, red digits (leading zeros dim)
  const ww = R * 1.16, wh = R * .4, x0 = cx - ww / 2, y0 = cy - wh / 2 - R * .04;
  s += P([[x0 - R * .05, y0 - R * .05], [x0 + ww + R * .05, y0 - R * .05], [x0 + ww + R * .05, y0 + wh + R * .05], [x0 - R * .05, y0 + wh + R * .05]], br2);
  const cell = ww / 4, id = uid('cw');
  s += `<clipPath id="${id}"><rect x="${f1(x0)}" y="${f1(y0)}" width="${f1(ww)}" height="${f1(wh)}"/></clipPath>`;
  let d = '';
  const vi = Math.floor(v), fr = v - vi;
  const digitCol = mixc(K.red, '#7a2a20', dk * 0.3), dim = mixc('#3a1a16', '#1c0d0b', dk);
  const sz = wh * 0.62, lead = String(vi).padStart(4, '0');
  for (let i = 0; i < 4; i++) {
    const cxl = x0 + cell * i + cell / 2;
    d += rect(x0 + cell * i + cell * .06, y0, cell * .88, wh, '#0c0a09');
    const isLead = i < 4 - String(vi).length;
    const col = isLead ? dim : digitCol;
    if (i === 3) {
      const a = String(vi % 10), b = String((vi + 1) % 10), off = fr * wh;
      d += text(a, cxl, y0 + (wh - sz) / 2 - off, sz, col, { anchor: 'middle', seed: 70 + vi, weight: 1.9, jitter: 0.03, rotJit: 0.4, sizeJit: 0 });
      d += text(b, cxl, y0 + (wh - sz) / 2 - off + wh, sz, col, { anchor: 'middle', seed: 71 + vi, weight: 1.9, jitter: 0.03, rotJit: 0.4, sizeJit: 0 });
    } else d += text(lead[i], cxl, y0 + (wh - sz) / 2, sz, col, { anchor: 'middle', seed: 60 + i, weight: 1.9, jitter: 0.03, rotJit: 0.4, sizeJit: 0 });
  }
  s += `<g clip-path="url(#${id})">${d}${rect(x0, y0, ww, wh * .18, '#000', 'opacity="0.45"')}${rect(x0, y0 + wh * .82, ww, wh * .18, '#000', 'opacity="0.45"')}</g>`;
  if ((o.glow ?? 0.5) > 0) s += `<rect x="${f1(cx)}" y="${f1(y0)}" width="${f1(ww / 2)}" height="${f1(wh)}" fill="${K.redGlow}" opacity="${(0.25 * (o.glow ?? 0.5)).toFixed(3)}" filter="url(#blur8)"/>`;
  s += P([[x0 - R * .05, y0 - R * .05], [x0 + ww * .4, y0 - R * .05], [x0 + ww * .25, y0 + wh * .3], [x0 - R * .05, y0 + wh * .5]], '#ffffff', 'opacity="0.06"');
  return s;
}
// small counter (medium shots): brass disc with a red window speck, ring below
function counterSmall(cx, cy, R, dk = 0) {
  const br = mixc(K.brass, '#3e3424', dk), br2 = mixc(K.brass2, '#1d170f', dk);
  return ringPath(cx - R * .1, cy + R * 1.0, R * .55, R * .5, R * .16, 8, br2) + P(facetEll(cx, cy, R, R, 8), br) + P(facetEll(cx - R * .2, cy + R * .2, R * .8, R * .7, 6), br2, 'opacity="0.6"') +
    rect(cx - R * .55, cy - R * .2, R * 1.1, R * .38, '#120a08') + rect(cx + R * .02, cy - R * .14, R * .45, R * .26, K.red) + P([[cx + R * .2, cy - R], [cx + R * .45, cy - R * .95], [cx + R * .45, cy - R * 1.3], [cx + R * .2, cy - R * 1.32]], br);
}
// the laminated rules card (insert). x,y top-left, w; light (0..1)
function rulesCard(x, y, w, o = {}) {
  const h = w * 0.66, lt = o.light ?? 1;
  const paper = mixc('#6d6656', '#cfc5aa', lt), paper2 = mixc('#5a5446', '#b9ae92', lt), ink = '#1d2230';
  let s = P([[x + 18, y + 22], [x + w + 26, y + 30], [x + w + 22, y + h + 34], [x + 12, y + h + 26]], '#000', 'opacity="0.45"');
  s += P([[x - 10, y - 8], [x + w + 10, y - 4], [x + w + 8, y + h + 8], [x - 12, y + h + 4]], mixc('#77735f', '#d9d4c2', lt), 'opacity="0.55"'); // laminate border
  s += P([[x, y], [x + w, y + 4], [x + w - 2, y + h + 2], [x - 2, y + h]], paper);
  s += P([[x + w * .62, y + 3], [x + w, y + 4], [x + w - 2, y + h + 2], [x + w * .86, y + h + 1]], paper2);
  // ruled lines
  for (let i = 0; i < 6; i++) { const yy = y + h * (0.33 + i * 0.12); s += P([[x + w * .05, yy], [x + w * .95, yy + 2], [x + w * .95, yy + 3.2], [x + w * .05, yy + 1.2]], '#7d8a9a', 'opacity="0.35"'); }
  const u = w / 1000;
  s += text('RULE 3', x + w * .06, y + h * .07, 74 * u, ink, { seed: 303, weight: 1.6, jitter: 0.1, rotJit: 2.2 });
  s += rect(x + w * .06, y + h * .07 + 86 * u, 360 * u, 5 * u, ink, 'opacity="0.85"');
  const lines = ['IF HEADLIGHTS COME DOWN AFTER DARK,', 'TURN OFF EVERY LIGHT IN THE', 'GATEHOUSE AND LET THEM COME.'];
  lines.forEach((ln, i) => { s += text(ln, x + w * .06, y + h * (0.33 + i * 0.12) - 44 * u, 40 * u, ink, { seed: 320 + i * 9, weight: 1.45, jitter: 0.12, rotJit: 2.4 }); });
  // laminate gloss sliver
  s += P([[x + w * .1, y - 6], [x + w * .3, y - 5], [x + w * .05, y + h + 2], [x - 10, y + h * .7]], '#ffffff', `opacity="${(0.05 + 0.05 * lt).toFixed(3)}"`);
  return s;
}
// the green logbook page with repeated entries. entries: [{txt, col, seed, slant, k (0..1 visibility)}]
function logPage(x, y, w, h, entries, o = {}) {
  const lt = o.light ?? 1;
  const paper = mixc('#5f5a4c', '#b3aa8f', lt), paper2 = mixc('#4e4a3f', '#9d9479', lt);
  let s = P([[x - 60, y - 50], [x + w + 70, y - 40], [x + w + 80, y + h + 60], [x - 70, y + h + 50]], K.green2);
  s += P([[x - 44, y - 34], [x + w + 50, y - 26], [x + w + 56, y + h + 40], [x - 50, y + h + 34]], K.green);
  s += P([[x, y], [x + w, y + 6], [x + w + 4, y + h + 6], [x - 2, y + h]], paper);
  s += P([[x, y], [x + 40, y + 1], [x + 36, y + h + 1], [x - 2, y + h]], paper2); // gutter shadow
  const lh = o.lineH ?? 64;
  for (let yy = y + 90; yy < y + h - 10; yy += lh) s += P([[x + 30, yy], [x + w - 10, yy + 4], [x + w - 10, yy + 6], [x + 30, yy + 2]], '#6c7a88', 'opacity="0.32"');
  s += P([[x + 150, y], [x + 152, y], [x + 156, y + h], [x + 154, y + h]], '#8a4a40', 'opacity="0.25"'); // margin rule (faded, not accent red)
  entries.forEach((e, i) => {
    const yy = y + 90 + i * lh - (o.cap ?? 30) - 6;
    if ((e.k ?? 1) <= 0) return;
    s += `<g opacity="${clamp(e.k ?? 1).toFixed(3)}" transform="skewX(${e.slant || 0})" transform-origin="${x + 60} ${yy}">` +
      text(e.txt, x + 60, yy, o.cap ?? 30, e.col, { seed: e.seed, weight: e.wt ?? 1.3, jitter: e.jit ?? 0.2, rotJit: e.rot ?? 3, baseJit: 0.5, spacing: e.sp ?? 1.7 }) + '</g>';
  });
  return s;
}

// ================= critters (quick-cut cluster) =================
function elk(x, y, sc, strides, col = '#0c1014', col2 = '#1a222b') {
  // four legs, lateral-sequence walk (LH, LF, RH, RF a quarter cycle apart), driven by distance so the hooves plant.
  // Front legs fold at the carpus (joint points forward), hind legs at the hock (joint points back).
  const T = (pts, ox = 0, oy = 0) => pts.map(([a, b]) => [x + (a + ox) * sc, y + (b + oy) * sc]);
  const S = 175, ST = 0.62;
  const leg = (lx, off, front, c) => {
    const ph = strides + off, n = Math.floor(ph), u = ph - n;
    let fx, fy = 0;
    if (u < ST) fx = S * ST / 2 - u * S;                      // stance: hoof fixed on the ground while the body passes
    else { const k = ease((u - ST) / (1 - ST)); fx = lerp(-S * ST / 2, S * ST / 2, k); fy = -22 * Math.sin(Math.PI * k); }
    const hx = x + lx * sc, hy = y - 124 * sc, k = ik2(hx, hy, x + (lx + fx * 0.55) * sc, y + fy * sc - 4 * sc, 64 * sc, 64 * sc, front ? -1 : 1, 0.1, 1.6);
    return seg2(hx, hy, k.ex, k.ey, 15 * sc, 10 * sc, c) + seg2(k.ex, k.ey, k.wx, k.wy, 10 * sc, 6 * sc, c) + PS([[k.wx - 6 * sc, k.wy], [k.wx + 7 * sc, k.wy], [k.wx + 6 * sc, k.wy + 5 * sc], [k.wx - 6 * sc, k.wy + 5 * sc]], c);
  };
  let s = '';
  s += leg(-68, 0.5, false, col2) + leg(64, 0.75, true, col2);          // far side: RH, RF
  s += PS(T([[-95, -170], [-30, -186], [60, -184], [92, -172], [96, -128], [60, -110], [-60, -110], [-100, -128]]), col);
  s += PS(T([[60, -184], [92, -172], [125, -232], [110, -250], [86, -238]]), col);
  s += PS(T([[110, -250], [150, -236], [170, -226], [166, -214], [130, -220], [112, -228]]), col);
  for (const sgn of [0, 1]) { const ox = sgn * 10; s += `<path d="M${f1(x + (116 + ox) * sc)},${f1(y - 248 * sc)} L${f1(x + (100 + ox) * sc)},${f1(y - 300 * sc)} L${f1(x + (70 + ox) * sc)},${f1(y - 330 * sc)} M${f1(x + (102 + ox) * sc)},${f1(y - 292 * sc)} L${f1(x + (130 + ox) * sc)},${f1(y - 318 * sc)} M${f1(x + (88 + ox) * sc)},${f1(y - 312 * sc)} L${f1(x + (98 + ox) * sc)},${f1(y - 342 * sc)}" stroke="${sgn ? col2 : col}" stroke-width="${f1(5 * sc)}" fill="none" stroke-linecap="square"/>`; }
  s += leg(-60, 0, false, col) + leg(70, 0.25, true, col);              // near side: LH, LF
  return s;
}
function snowmobile(x, y, sc, lk = 1) {
  // v3: a dark night silhouette lit by its own headlight. Front 3/4: two ski tips caught in the lamp spill, a wedge cowl with the
  // lamp as a small bright disc, windscreen glint, a hunched helmeted rider gripping the bars; cool moon rim on the top edges.
  const T = pts => pts.map(([a, b]) => [x + a * sc, y + b * sc]), rim = '#93a7bb', sw = Math.max(1.2, 5 * sc);
  const line = (pts, col, w, op = 1) => `<path d="M${T(pts).map(p => f1(p[0]) + ',' + f1(p[1])).join(' L')}" fill="none" stroke="${col}" stroke-width="${f1(w)}" stroke-linejoin="round" stroke-linecap="round" opacity="${op}"/>`;
  let s = P(T([[-50, 8], [50, 8], [330, 150], [-330, 150]]), K.hlWhite, `opacity="${(0.12 * lk).toFixed(3)}"`);             // lamp pool on the snow ahead
  s += P(T([[-30, 8], [30, 8], [150, 70], [-150, 70]]), K.hlWhite, `opacity="${(0.14 * lk).toFixed(3)}"`);
  s += P(T([[-110, 8], [120, 8], [110, 16], [-100, 16]]), '#05070a', 'opacity="0.75"');                                     // contact shadow
  s += P(T([[-100, -2], [-62, -2], [-58, 8], [-108, 9]]), '#0c1015') + P(T([[62, -2], [100, -2], [108, 9], [58, 8]]), '#0c1015');          // skis
  s += P(T([[-108, 9], [-100, -2], [-94, -16], [-102, -15]]), mixc('#2a323a', '#d9e0e6', 0.8 * lk)) + P(T([[108, 9], [100, -2], [94, -16], [102, -15]]), mixc('#2a323a', '#d9e0e6', 0.8 * lk));   // ski tips in the lamp spill
  s += P(T([[-80, -6], [80, -6], [70, -50], [-70, -50]]), '#0b0f13');                                                       // track tunnel
  s += P(T([[-76, -40], [76, -40], [54, -88], [-54, -88]]), '#161d25') + P(T([[-76, -40], [-54, -88], [-32, -88], [-52, -40]]), '#0e1318');   // cowl wedge
  s += P(T([[-40, -88], [40, -88], [32, -124], [-30, -124]]), '#1c2630') + line([[-26, -120], [30, -120]], '#c8d4de', sw * 0.8, 0.7);   // windscreen + glint
  s += P(T([[-64, -98], [64, -98], [64, -91], [-64, -91]]), '#06080b');                                                      // bars
  s += P(T([[-56, -130], [56, -130], [62, -200], [30, -226], [-30, -226], [-62, -200]]), '#121820');                         // rider: hunched shoulders
  s += P(T([[-62, -200], [-56, -130], [-70, -100], [-82, -96], [-74, -140]]), '#0e1319') + P(T([[62, -200], [56, -130], [70, -100], [82, -96], [74, -140]]), '#0e1319');   // arms to the bars
  s += P(facetEll(x, y - 250 * sc, 31 * sc, 30 * sc, 8), '#141a21') + P(T([[-24, -256], [24, -256], [21, -240], [-21, -240]]), '#2a3a4a');   // helmet + visor
  s += line([[-62, -200], [-30, -226], [30, -226], [62, -200]], rim, sw, 0.8) + line([[-28, -268], [0, -280], [28, -268]], rim, sw, 0.8);   // moon rim: shoulders, helmet
  s += line([[-76, -40], [-54, -88], [54, -88], [76, -40]], rim, sw * 0.8, 0.55);                                            // cowl top edge
  s += P(facetEll(x, y - 64 * sc, 16 * sc, 11 * sc, 8), mixc('#3a3426', '#fffbe8', lk)) + glowDot(x, y - 64 * sc, 46 * sc, K.hlWhite, 0.5 * lk);   // headlamp: small bright disc
  return s;
}
function skier(x, y, sc, ph) {
  const T = pts => pts.map(([a, b]) => [x + a * sc, y + b * sc]);
  let s = P(T([[-90, 0], [100, -4], [100, 0], [-90, 4]]), '#0f1419');
  s += figure({ x, y: y - 92 * sc, s: sc, ph, run: 0.45, col: '#11161c', col2: '#1d252e', lean: 0.32 });
  s += `<path d="M${f1(x + 30 * sc)},${f1(y - 120 * sc)} L${f1(x - 40 * sc)},${f1(y)} M${f1(x + 50 * sc)},${f1(y - 118 * sc)} L${f1(x - 10 * sc)},${f1(y + 2 * sc)}" stroke="#2a333c" stroke-width="${f1(3 * sc)}"/>`;
  return s;
}

// ================= title =================
function titleCard(t, a, o = {}) {
  const lt = t - a;
  let s = rect(-60, -60, W + 120, H + 120, '#16181c') + rect(0, 0, W, H, '#1c1f24', 'opacity="0.6"');
  const sl = easeOut(seg(lt, 0, 0.35));
  const slash = [[300, 470], [300 + 700 * sl, 470 - 240 * sl], [312 + 700 * sl, 482 - 240 * sl], [316, 492]];
  s += P(slash, K.red) + P([[300, 470], [300 + 700 * sl, 470 - 240 * sl], [305 + 700 * sl, 474 - 240 * sl]], '#c24a35', 'opacity="0.6"');
  const op = ease(seg(lt, 0.15, 0.6));
  s += `<g opacity="${op.toFixed(3)}">` + text('THE WINTER', W / 2, 240, 92, K.bone, { anchor: 'middle', seed: 909, weight: 1.35 }) + text('GATE', W / 2, 368, 120, K.bone2, { anchor: 'middle', seed: 913, weight: 1.3 }) + '</g>';
  return s;
}

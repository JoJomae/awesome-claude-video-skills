// VELLUM rigs: hand-authored, articulated faceted-polygon creatures (no sheet pixels, no tracing).
// Every creature is a transform hierarchy of polygon parts with pivots, posed per frame by pure functions of time.
'use strict';

// ---------- rig helpers ----------
function T(x, y, a, inner, sx = 1, sy = 1) {
  const sc = (sx !== 1 || sy !== 1) ? ` scale(${sx.toFixed(3)} ${sy.toFixed(3)})` : '';
  return `<g transform="translate(${f1(x)} ${f1(y)}) rotate(${f1(a)})${sc}">${inner}</g>`;
}
function piv(px, py, a, inner) { return `<g transform="rotate(${f1(a)} ${f1(px)} ${f1(py)})">${inner}</g>`; }
const DEG = 180 / Math.PI;
// tapered limb segment along +x: base tone, hard shadow half, lit edge sliver
function seg3(L, w0, w1, c, cs, cl) {
  let s = PS([[0, -w0 / 2], [L, -w1 / 2], [L, w1 / 2], [0, w0 / 2]], c);
  s += PS([[0, w0 * 0.05], [L, w1 * 0.05], [L, w1 / 2], [0, w0 / 2]], cs);
  if (cl) s += P([[0, -w0 / 2], [L, -w1 / 2], [L, -w1 / 2 + Math.max(1.2, w1 * 0.22)], [0, -w0 / 2 + Math.max(1.6, w0 * 0.22)]], cl);
  return s;
}
// recursive joint chain: segs [{L,w0,w1,deco}], angs (deg, each relative to parent)
function chain(segs, angs, pal, tip = '', i = 0) {
  if (i >= segs.length) return tip;
  const sg = segs[i];
  const body = PS(facetEll(0, 0, sg.w0 * 0.52, sg.w0 * 0.52, 6, 0.3), pal.j || pal.c) + seg3(sg.L, sg.w0, sg.w1, pal.c, pal.cs, pal.cl) + (sg.deco || '');
  return T(0, 0, angs[i], body + T(sg.L, 0, 0, chain(segs, angs, pal, tip, i + 1)));
}
// two-bone IK: returns [a1 (abs, deg), a2 (relative, deg)]
function ik2(tx, ty, a, b, bend) {
  const d = Math.max(1e-3, Math.min(Math.hypot(tx, ty), a + b - 0.5));
  const base = Math.atan2(ty, tx);
  const c1 = Math.acos(clamp((a * a + d * d - b * b) / (2 * a * d), -1, 1));
  const c2 = Math.acos(clamp((a * a + b * b - d * d) / (2 * a * b), -1, 1));
  return [(base + bend * c1) * DEG, -bend * (Math.PI - c2) * DEG];
}
// gait: foot offset from its hip (x) and lift (y<0) for a stepping cycle.
// ph = travelled cycles (distance/stride), off = leg phase offset, duty = stance fraction, stride signed (negative = walking left)
function gaitFoot(ph, off, duty, stride, lift) {
  const q = ph + off, n = Math.floor(q), p = q - n;
  let sp = 0, ly = 0;
  if (p >= duty) { const s = (p - duty) / (1 - duty); sp = ease(s); ly = -lift * Math.sin(Math.PI * s); }
  return [stride * (sp - p + duty / 2), ly];
}
function palK(pal, k) { const o = {}; for (const key in pal) o[key] = (typeof pal[key] === 'string' && pal[key][0] === '#') ? shade(pal[key], k) : pal[key]; return o; }
function lerpPts(A, B, k) { return A.map((p, i) => [lerp(p[0], B[i][0], k), lerp(p[1], B[i][1], k)]); }

// =====================================================================
// THE GLASSBACK: low-slung monitor lizard, crystal plates, spiked tail. Facing left. Ground y=0.
// o: {t, ph (gait cycles), walk (0..1 lift factor), headUp (deg), tongue 0..1, jaw 0..1, breath, k (darkness), rim}
// =====================================================================
const GB = { top: '#36363b', side: '#4c4e56', stone: '#66676c', belly: '#6c5846', belly2: '#54453a', under: '#26262a',
  glass: '#8e9ba6', glass2: '#5e6b76', glassL: '#b9c4cc', crack: '#2a3038', glint: '#e0a32a', limb: '#46474e', limbS: '#2c2c31', limbL: '#6e7078', claw: '#cfc6b4', tongue: '#a8616a', eye: '#f0b030' };
function glassback(o) {
  const p = palK(GB, o.k ?? 1), t = o.t, br = Math.sin(t * 2.2) * (o.breath ?? 1);
  if (o.crystK) { for (const c of ['glass', 'glass2', 'glassL', 'crack', 'glint']) p[c] = shade(GB[c], o.crystK); }
  const rim = o.rim || null;
  let far = '', body = '', near = '';
  // ---- legs (IK, diagonal-pair crawl) ----
  const legs = [
    { hx: -225, hy: -140, off: 0.0, bend: -1, far: false }, { hx: -200, hy: -146, off: 0.5, bend: -1, far: true },
    { hx: -10, hy: -136, off: 0.55, bend: 1, far: false }, { hx: 14, hy: -142, off: 0.05, bend: 1, far: true }];
  for (const L of legs) {
    const [fx, fy] = gaitFoot(o.ph, L.off, 0.68, -70, 22 * (o.walk ?? 1));
    const tx = fx + (L.bend > 0 ? -8 : 10), ty = -L.hy - 8 + fy;
    const [a1, a2] = ik2(tx, ty, 84, 78, L.bend);
    const lp = L.far ? { c: shade(p.limb, 0.7), cs: shade(p.limbS, 0.7), cl: null } : { c: p.limb, cs: p.limbS, cl: p.limbL };
    const footAng = -a1 - a2;  // keep the foot flat on the ground
    let foot = PS([[0, -10], [-44, -3], [-52, 9], [6, 12]], lp.c) + PS([[0, 3], [-52, 9], [6, 12]], lp.cs);
    for (let c = 0; c < 4; c++) foot += PS([[-40 + c * 13, 6], [-62 + c * 13, 15], [-37 + c * 13, 13]], shade(p.claw, L.far ? 0.6 : 1));
    const leg = T(L.hx, L.hy, 0, chain([{ L: 84, w0: 84, w1: 58 }, { L: 78, w0: 58, w1: 38 }], [a1, a2], lp, T(0, 0, footAng, foot)));
    if (L.far) far += leg; else near += leg;
  }
  // ---- tail: 7 segments, wave sway, spikes ----
  const tsegs = [], tang = [];
  const wv = (o.tailSway ?? 1);
  for (let i = 0; i < 7; i++) {
    const w0 = 100 - i * 13, w1 = 100 - (i + 1) * 13 + 1, Ls = 60;
    const sh = 36 - i * 4;
    let deco = PS([[Ls * 0.25, -w0 / 2 + 2], [Ls * 0.62, -w0 / 2 - sh], [Ls * 0.75, -w1 / 2 + 2]], p.glass) + PS([[Ls * 0.62, -w0 / 2 - sh], [Ls * 0.75, -w1 / 2 + 2], [Ls * 0.5, -w0 / 2 + 3]], p.glass2);
    for (let s = 0; s < 2; s++) deco += P([[6 + s * 24, -w0 * .2], [20 + s * 24, -w0 * .25], [22 + s * 24, w0 * .05], [8 + s * 24, w0 * .1]], p.top, 'opacity="0.5"');
    tsegs.push({ L: Ls, w0, w1, deco });
    tang.push([10, 5, 3, -2, -8, -16, -24][i] + wv * 5 * Math.sin(t * 1.6 - i * 0.7) * (0.4 + i * 0.12));
  }
  const tipSpike = PS([[0, -6], [10, -40], [16, -46], [8, -6], [0, 4]], p.glass) + PS([[10, -40], [16, -46], [8, -6]], p.glass2);
  body += T(56, -142, 0, chain(tsegs, tang, { c: p.side, cs: p.under, cl: rim || p.stone }, tipSpike));
  // ---- torso (breathing belly) ----
  const B = (x, y) => { y *= 1.65; return [x, -124 + (y + 124) * (y > -124 ? 1 + 0.035 * br : 1 - 0.015 * br)]; };
  const torso = [B(-290, -82), B(-262, -118), B(-200, -152), B(-110, -164), B(-20, -146), B(45, -116), B(66, -86), B(40, -34), B(-60, -18), B(-160, -22), B(-252, -42)];
  body += PS(torso, p.side);
  body += PS([B(-262, -118), B(-200, -152), B(-110, -164), B(-20, -146), B(45, -116), B(-30, -122), B(-120, -136), B(-210, -124)], p.top);
  body += PS([B(40, -34), B(-60, -18), B(-160, -22), B(-252, -42), B(-200, -50), B(-100, -42), B(0, -48)], p.belly) + PS([B(40, -34), B(-60, -18), B(-160, -22), B(-100, -30), B(0, -36)], p.belly2);
  body += PS([B(66, -86), B(40, -34), B(0, -48), B(30, -80)], p.under);
  const sr = rng(17);
  for (let i = 0; i < 40; i++) { const x = -260 + sr() * 300, y = -215 + sr() * 120; body += P(xf([[0, -7], [12, -5], [11, 6], [-1, 5]], x, y, sr() * 0.6), sr() > .5 ? p.stone : p.top, 'opacity="0.55"'); }
  if (rim) body += PS([B(-262, -118), B(-200, -152), B(-110, -164), B(-20, -146), B(45, -116), B(44, -110), B(-20, -139), B(-110, -157), B(-200, -145), B(-262, -112)], rim);
  // ---- crystal plates growing out of the back in irregular rows ----
  const backY = x => { const pts = [[-262, -118], [-200, -152], [-110, -164], [-20, -146], [45, -116]]; for (let i = 0; i < pts.length - 1; i++) if (x <= pts[i + 1][0]) { const u = (x - pts[i][0]) / (pts[i + 1][0] - pts[i][0]); return B(x, lerp(pts[i][1], pts[i + 1][1], u))[1]; } return B(x, -116)[1]; };
  const cr = rng(23); let crys = '';
  const plate = (x, by, h, w, lean, broken, far) => {
    // 4-6 sided fractured plate: lit face, shadow face, inner fracture line, optional snapped tip
    const k = far ? 0.72 : 1, tipY = by - h * (broken ? 0.62 : 1);
    const tip = [x + lean * (broken ? 0.6 : 1), tipY], l1 = [x - w * 0.5, by], l2 = [x - w * (0.35 + cr() * 0.2), by - h * (0.35 + cr() * 0.2)];
    const r1 = [x + w * 0.5, by + 2], r2 = [x + w * (0.3 + cr() * 0.25), by - h * (0.4 + cr() * 0.2)], m = [x + w * 0.05 + lean * 0.3, by - h * 0.32];
    let o = PS([l1, l2, broken ? [tip[0] - 6, tip[1] + 4] : tip, m], shade(p.glass, k), 'opacity="0.86"');
    o += PS([m, broken ? [tip[0] + 6, tip[1] + 2] : tip, r2, r1], shade(p.glass2, k), 'opacity="0.86"');
    if (broken) o += PS([[tip[0] - 6, tip[1] + 4], [tip[0] + 2, tip[1] - 4], [tip[0] + 6, tip[1] + 2], m], shade(p.glassL, k), 'opacity="0.8"');
    o += P([l2, [l2[0] + 3, l2[1]], [m[0] + 1, m[1] + 6], [m[0] - 2, m[1] + 6]], shade(p.crack, k), 'opacity="0.7"');
    if (!broken) o += P([l2, tip, [l2[0] + (tip[0] - l2[0]) * 0.4 + 4, l2[1] + (tip[1] - l2[1]) * 0.4]], shade(p.glassL, k), 'opacity="0.7"');
    return o;
  };
  // back row (smaller, darker), then front row (graded: largest over the shoulders/mid-back)
  for (let x = -240; x < 40; x += 22 + cr() * 14) { const hump = Math.exp(-Math.pow((x + 120) / 130, 2)); const h = (28 + 64 * hump) * (0.6 + cr() * 0.7); crys += plate(x + 8, backY(x) + 6, h, h * (0.6 + cr() * 0.5), 6 + cr() * 18, cr() > 0.75, true); }
  for (let x = -250; x < 40; x += 30 + cr() * 22) {
    const hump = Math.exp(-Math.pow((x + 120) / 120, 2));
    const h = (32 + 112 * hump) * (0.55 + cr() * 0.8);
    crys += plate(x, backY(x) + 10, h, h * (0.55 + cr() * 0.55), 4 + cr() * 22, cr() > 0.7, false);
    if (cr() > 0.65) crys += P([[x, backY(x) + 4], [x + 6, backY(x) - h * 0.5], [x + 3, backY(x) - h * 0.1]], p.glint, 'opacity="0.55"');
  }
  body += crys;
  // ---- neck (2 joints) + head with hinged jaw and forked tongue ----
  const up = o.headUp || 0, jaw = o.jaw || 0, tg = o.tongue || 0;
  let head = '';
  head += PS([[4, -36], [-36, -44], [-70, -36], [-112, -18], [-130, -4], [-128, 4], [-70, 8], [8, 16], [22, -10]], p.side);
  head += PS([[4, -36], [-36, -44], [-70, -36], [-112, -18], [-130, -4], [-90, -14], [-40, -26], [8, -22]], p.top);
  head += PS([[-36, -44], [-70, -36], [-58, -26], [-40, -30]], shade(p.top, 0.75));
  if (rim) head += PS([[0, -26], [-40, -32], [-92, -20], [-126, -6], [-90, -16], [-40, -27], [0, -22]], rim);
  head += PS([[-60, -21], [-52, -26], [-44, -21], [-52, -16]], o.eyes ? '#ffd27a' : p.eye);
  if (o.eyes) head += `<circle cx="-52" cy="-21" r="${f1(16 * o.eyes)}" fill="#e0a32a" opacity="${(0.7 * o.eyes).toFixed(2)}" filter="url(#blur8)"/>`;
  let teeth = ''; for (let i = 0; i < 8; i++) teeth += PS([[-118 + i * 13, 3], [-112 + i * 13, 12], [-108 + i * 13, 4]], p.claw);
  if (tg > 0.01) { const L = 18 + tg * 70, b = -120; head += PS([[b + 8, 6], [b - L, 3], [b - L - 14, -4], [b - L + 2, 7], [b - L - 14, 14], [b - L, 10], [b + 8, 10]], p.tongue); }
  let lj = PS([[8, 10], [-116, 8], [-108, 22], [-60, 34], [12, 32]], p.limb) + PS([[8, 22], [-108, 22], [-60, 34], [12, 32]], p.under);
  for (let i = 0; i < 7; i++) lj += PS([[-110 + i * 14, 9], [-104 + i * 14, 1], [-100 + i * 14, 9]], p.claw);
  head = piv(6, 12, -jaw * 16, lj) + teeth + head;
  const neck = PS([[-250, -140], [-322, -138], [-332, -72], [-262, -50]], p.side) + PS([[-250, -136], [-322, -128], [-318, -114], [-252, -118]], p.top) + PS([[-330, -78], [-262, -56], [-262, -70], [-320, -88]], p.belly2);
  const neckGrp = '<g transform="translate(-262 -150) scale(1.5) translate(262 96)">' + piv(-262, -96, up * 0.55, neck + piv(-318, -100, up * 0.45, T(-318, -102, 0, head))) + '</g>';
  return far + body + neckGrp + near;
}

// =====================================================================
// THE WEEPING MOTHER (v3 rebuild, matched against the sheet's 3/4 front view): enormous emaciated black bear,
// shoulder hump highest, matted hide in jagged hanging strips, shelf fungus on hump and chest, forelimbs ~1.4x the
// hind legs with long hooked claws, wedge skull with long muzzle and a three-segment split jaw.
// Authored in "sheet space" (x 0..550, y 0..500, ground y=500) and mapped to local (ground y=0).
// o: {t, split 0..1, headUp (deg), step 0..1, sway, k}
// =====================================================================
const WM = { hide: '#5c4a44', hide2: '#3a2c2a', hide3: '#78645d', hideL: '#937e74', skull: '#8a766c', skull2: '#6a5852', muzzle: '#a8968a',
  fungus: '#cfc1a9', fungus2: '#978872', bone: '#ddd2bd', claw: '#c8bba6', mouth: '#1c0909', mouth2: '#4a1414', eye: '#f2ead0', nose: '#1a1110' };
function shelf(x, y, w, p, k = 1, rot = 0) {
  if (k <= 0.01) return '';
  const W = w * k, Hh = W * 0.42;
  const top = [[-W, 0], [-W * 0.8, -Hh * 0.7], [-W * 0.35, -Hh], [W * 0.35, -Hh], [W * 0.8, -Hh * 0.7], [W, 0]];
  return T(x, y, rot, PS(top, p.fungus) + PS([[-W, 0], [W, 0], [W * 0.7, Hh * 0.35], [-W * 0.7, Hh * 0.35]], p.fungus2) + P([[-W * 0.6, -Hh * 0.55], [W * 0.2, -Hh * 0.9], [-W * 0.1, -Hh * 0.5]], shade(p.fungus, 1.12)));
}
// jagged hanging hide strip with its own sway pivot at the root
function hideStrip(x, y, L, w, c, cs, t, ph, amp = 5, lean = 0) {
  const sw = amp * Math.sin(t * 1.6 + ph) + lean;
  const pts = [[-w / 2, 0], [w / 2, 0], [w * 0.22, L * 0.62], [sw * 0.25 + w * 0.05, L], [-w * 0.2, L * 0.66], [-w * 0.42, L * 0.3]];
  return piv(x, y, sw, PS(pts.map(([a, b]) => [x + a, y + b]), c) + PS([[x + w * 0.05, y], [x + w / 2, y], [x + w * 0.22, y + L * 0.62], [x + sw * 0.25 + w * 0.05, y + L]], cs));
}
// polygon horizontal extent at height y (for laying shingle rows inside a silhouette)
function spanAt(poly, y) {
  let lo = 1e9, hi = -1e9;
  for (let i = 0; i < poly.length; i++) { const [x0, y0] = poly[i], [x1, y1] = poly[(i + 1) % poly.length]; if ((y0 <= y && y1 >= y) || (y1 <= y && y0 >= y)) { if (y1 === y0) continue; const x = x0 + (y - y0) / (y1 - y0) * (x1 - x0); lo = Math.min(lo, x); hi = Math.max(hi, x); } }
  return [lo, hi];
}
// furred limb segment along +x: straight top edge, jagged shaggy underside, hard shadow facet
function furSeg(L, w0, w1, c, cs, cl, seed) {
  const r = rng(seed); const bot = [];
  const n = Math.max(2, Math.round(L / 22));
  for (let i = n; i >= 0; i--) { const u = i / n, w = lerp(w0, w1, u) / 2; bot.push([L * u, w]); if (i > 0) bot.push([L * (u - 0.5 / n) + 4, w + 8 + r() * 12]); }
  let s = PS([[0, -w0 / 2], [L, -w1 / 2]].concat(bot), c);
  s += PS([[0, w0 * 0.08], [L, w1 * 0.08]].concat(bot), cs);
  if (cl) s += P([[0, -w0 / 2], [L, -w1 / 2], [L, -w1 / 2 + 4], [0, -w0 / 2 + 5]], cl);
  return s;
}
function hookClaws(p, k = 1) {
  // palm slab + 5 long hooked claws (two-facet curved blades) pointing along +x
  let s = PS([[0, -20], [44, -16], [52, 16], [-4, 20]], shade(p.hide, k)) + PS([[0, 4], [52, 8], [52, 16], [-4, 20]], shade(p.hide2, k));
  for (let i = 0; i < 5; i++) {
    const y = -16 + i * 8, L = 58 - Math.abs(i - 2) * 9;
    s += PS([[44, y], [44 + L * 0.6, y + 2], [44 + L, y + 14], [44 + L * 0.55, y + 7], [46, y + 6]], shade(p.claw, k)) + P([[44 + L * 0.6, y + 2], [44 + L, y + 14], [44 + L * 0.7, y + 6]], shade(p.claw, k * 0.75));
  }
  return s;
}
function weepingMother(o) {
  const p = palK(WM, o.k ?? 1), t = o.t, br = Math.sin(t * 1.9), sway = (o.sway ?? 1) * Math.sin(t * 0.9) * 5;
  let s = '';
  const body = (x, y) => [x + sway * (1 - y / 500), 300 + (y - 300) * (1 + 0.018 * br * (y < 300 ? 1 : 0))];
  // --- far hind leg + far forelimb (darker) ---
  const legF = { c: p.hide2, cs: shade(p.hide2, 0.75), cl: null };
  s += T(400, 262, 0, T(0, 0, 95, furSeg(122, 70, 52, legF.c, legF.cs, null, 3) + T(122, 0, -8, furSeg(110, 50, 36, legF.c, legF.cs, null, 4) + T(110, 0, -85, PS([[0, -16], [30, -10], [34, 14], [-6, 16]], p.hide2)))));
  const farS = body(300, 205), farW = [218 + sway * 0.3, 440];
  const fa = ik2(farW[0] - farS[0], farW[1] - farS[1], 128, 122, -1);
  s += T(farS[0], farS[1], 0, T(0, 0, fa[0], furSeg(128, 80, 58, legF.c, legF.cs, null, 5) + T(128, 0, fa[1], furSeg(122, 56, 40, legF.c, legF.cs, null, 6) + T(122, 0, 92 - fa[0] - fa[1], hookClaws(p, 0.68)))));
  // --- torso silhouette: hump highest at the shoulders, emaciated tucked belly ---
  const torso = [[168, 122], [215, 52], [288, 10], [360, 36], [420, 86], [468, 148], [500, 228], [496, 300], [462, 332], [420, 312], [372, 298], [300, 292], [250, 272], [212, 232], [170, 200]].map(([x, y]) => body(x, y));
  // hanging strips under the belly / chest / rump (drawn behind the torso edge)
  const hr = rng(41);
  for (let i = 0; i < 12; i++) { const u = (i + 0.5) / 12, x = lerp(215, 470, u), y = (i < 3 ? lerp(232, 272, i / 3) : (i < 9 ? 292 + 6 * Math.sin(i) : 312)) - 4; const [X, Y] = body(x, y); s += hideStrip(X, Y, 50 + hr() * 50, 20 + hr() * 12, i % 2 ? p.hide2 : p.hide, shade(p.hide2, 0.8), t, i * 1.3, 4 + hr() * 3); }
  s += PS(torso, p.hide);
  [[400, 74], [440, 110], [470, 150], [488, 196], [498, 240], [494, 280]].forEach(([x, y], i) => { const [X, Y] = body(x - 14, y); s += hideStrip(X, Y, 60 + i * 6, 30, i % 2 ? p.hide3 : p.hide, p.hide2, t, i * 2.1, 4, -14); });
  s += PS([[215, 52], [288, 10], [360, 36], [420, 86], [380, 104], [300, 76], [238, 96]].map(([x, y]) => body(x, y)), p.hide3);
  s += PS([[288, 10], [360, 36], [330, 52], [280, 40]].map(([x, y]) => body(x, y)), p.hideL);
  s += PS([[468, 148], [500, 228], [496, 300], [462, 332], [440, 250]].map(([x, y]) => body(x, y)), p.hide2);
  // matted shingles: rows of jagged strips layered over the body, each on its own pivot
  for (let row = 0; row < 6; row++) {
    const y = 40 + row * 40; const [lo, hi] = spanAt(torso, body(0, y)[1]);
    if (!(hi > lo)) continue;
    for (let x = lo + 12 + (row % 2) * 15; x < hi - 10; x += 28 + hr() * 12) {
      const L = 54 + hr() * 40 + row * 4, c = [p.hide3, p.hide, p.hide2, p.hideL][(row + Math.floor(x / 26)) % 4 === 3 && hr() > 0.6 ? 3 : (row + Math.floor(x / 26)) % 3];
      s += hideStrip(x, body(0, y)[1] + (hr() - 0.5) * 16, L, 24 + hr() * 14, c, shade(c, 0.7), t, x * 0.05 + row, 3, -8 + hr() * 26);
    }
  }
  // fungus: hump crown and chest cluster (quiver)
  const q = i => 1 + 0.035 * Math.sin(t * 3 + i);
  [[250, 40, 22], [292, 14, 30], [330, 26, 26], [370, 46, 24], [404, 70, 20], [310, 42, 18], [270, 56, 16], [350, 64, 15]].forEach(([x, y, w], i) => { const [X, Y] = body(x, y); s += shelf(X, Y, w, p, q(i), (i % 3 - 1) * 10); });
  [[236, 196, 22], [258, 214, 26], [230, 226, 20], [262, 240, 22], [240, 256, 18], [266, 266, 16], [222, 246, 14], [284, 226, 15]].forEach(([x, y, w], i) => { const [X, Y] = body(x, y); s += shelf(X, Y, w, p, q(i + 8), -14 + (i % 4) * 9); });
  // --- near hind leg ---
  const legN = { c: p.hide, cs: p.hide2, cl: p.hide3 };
  s += T(452, 254, 0, T(0, 0, 78, furSeg(130, 86, 60, legN.c, legN.cs, legN.cl, 7) + T(130, 0, 22, furSeg(118, 58, 40, legN.c, legN.cs, legN.cl, 8) + T(118, 0, -100, PS([[0, -18], [38, -10], [42, 16], [-6, 18]], p.hide) + hookClaws(p, 0.85)))));
  // --- neck + head (wedge skull, long muzzle, three-segment jaw) ---
  s += PS([[160, 110], [215, 92], [236, 200], [178, 196]].map(([x, y]) => body(x, y)), p.hide);
  const [hx, hy] = body(172, 120);
  s += piv(hx, hy, -(o.headUp || 0), T(hx, hy, 0, T(-172, -120, 0, motherHead(o, p, t)), 1.3, 1.3));
  // --- near forelimb: ~1.4x hind length, three joints, lumbering step ---
  const st = o.step || 0;
  const nearS = body(206, 186);
  const wx = 92 - 34 * st + sway * 0.4, wy = 442 - 30 * Math.sin(Math.PI * clamp(st));
  const na = ik2(wx - nearS[0], wy - nearS[1], 140, 134, -1);
  s += T(nearS[0], nearS[1], 0, T(0, 0, na[0], furSeg(140, 92, 64, legN.c, legN.cs, legN.cl, 9) + T(140, 0, na[1], furSeg(134, 62, 44, legN.c, legN.cs, legN.cl, 10) + T(134, 0, 96 - na[0] - na[1] + 12 * Math.sin(Math.PI * clamp(st)), hookClaws(p, 1)))));
  return T(-300 * 1.1, -500 * 1.1, 0, s, 1.1, 1.1);
}
function motherHead(o, p, t) {
  const sp = o.split || 0; let s = '';
  // mane behind the skull
  s += PS([[146, 58], [204, 66], [226, 120], [206, 176], [156, 170], [124, 122]], p.hide2);
  const r = rng(61); for (let i = 0; i < 7; i++) { const a = -1.2 + i * 0.45, x = 175 + Math.cos(a) * 52, y = 115 + Math.sin(a) * 58; s += hideStrip(x, y, 20 + r() * 18, 16, p.hide, p.hide2, t, i, 2); }
  // ears
  s += PS([[116, 72], [108, 44], [132, 62]], p.hide) + PS([[166, 58], [182, 36], [190, 66]], p.hide) + PS([[114, 64], [110, 50], [124, 62]], p.hide3);
  // mouth cavity, grows with the split
  s += PS([[84, 120], [152, 118], [158, 150 + 40 * sp], [128, 168 + 64 * sp], [92, 160 + 56 * sp]], p.mouth) + PS([[98, 126], [146, 124], [128, 150 + 50 * sp], [104, 148 + 44 * sp]], p.mouth2, `opacity="${(0.5 + 0.5 * sp).toFixed(2)}"`);
  // lower jaw: three segments splaying apart (near, centre, far), each with upward fangs
  const fu = (x, y, L) => PS([[x - 3, y], [x + 3, y], [x + 1, y - L]], p.bone);
  const jA = PS([[86, 134], [112, 136], [110, 176], [92, 172]], p.skull2) + fu(92, 136, 22) + fu(104, 137, 14);
  const jB = PS([[112, 136], [138, 136], [136, 182], [116, 184]], p.skull2) + fu(118, 138, 12) + fu(130, 138, 16);
  const jC = PS([[138, 134], [158, 128], [160, 166], [140, 178]], p.skull2) + fu(146, 134, 18);
  s += piv(112, 130, 30 * sp, jA) + T(0, 34 * sp, 0, jB) + piv(150, 128, -24 * sp, jC);
  // skull: brow plane, wedge muzzle, shadow facet
  s += PS([[104, 70], [170, 58], [196, 86], [178, 110], [150, 120], [114, 104], [98, 90]], p.skull);
  s += PS([[170, 58], [196, 86], [178, 110], [158, 96]], p.skull2);
  s += PS([[98, 88], [150, 94], [152, 120], [106, 130], [76, 126], [68, 108]], p.muzzle) + PS([[84, 120], [110, 126], [152, 120], [150, 110], [100, 114]], p.skull2);
  s += PS([[66, 104], [80, 100], [84, 112], [70, 116]], p.nose);
  // heavy brow wedges, pale eyes with glow
  s += PS([[112, 80], [138, 76], [136, 82], [114, 86]], p.hide2) + PS([[150, 74], [170, 72], [168, 78], [152, 80]], p.hide2);
  s += PS([[118, 88], [126, 84], [134, 88], [126, 92]], p.eye) + PS([[152, 82], [160, 79], [166, 83], [159, 86]], p.eye);
  s += `<circle cx="126" cy="88" r="8" fill="#efe0a0" opacity="${(0.35 + 0.35 * sp).toFixed(2)}" filter="url(#blur8)"/><circle cx="159" cy="83" r="7" fill="#efe0a0" opacity="${(0.3 + 0.3 * sp).toFixed(2)}" filter="url(#blur8)"/>`;
  // upper fangs hanging from the muzzle
  const fd = (x, y, L) => PS([[x - 3.5, y], [x + 3.5, y], [x + 1, y + L]], p.bone);
  s += fd(88, 118, 36) + fd(100, 122, 20) + fd(114, 124, 16) + fd(132, 122, 22) + fd(148, 118, 38);
  s += P([[124, 92], [127, 92], [122, 116], [119, 116]], '#9fa8a8', `opacity="${(0.25 + 0.5 * sp).toFixed(2)}"`);
  return s;
}

// =====================================================================
// THE LANTERN WIDOW: huntsman spider, branch-like 3-segment legs, angular cephalothorax, glowing abdomen.
// Hangs on silk (body vertical: head up toward the line, abdomen down). o: {t, flex 0..1, pulse 0..1, k}
// =====================================================================
const LW = { leg: '#3e332c', legS: '#231c18', legL: '#7a6a5e', knob: '#4e4238', shell: '#2e2824', shell2: '#4c423a', shellL: '#6a5c52',
  abd: '#4a3214', abd2: '#8a5a1c', abdIn: '#d0902a', org: '#f8d870', vein: '#2a1c10', eye: '#f0b030' };
function widowLeg(side, i, flex, t, p) {
  // base angles for a hanging pose: front pairs reach up toward the line, rear pairs out and down
  const base = [-45, -15, 0, 28][i], k1 = [-50, -55, 50, 42][i], k2 = [15, -20, 30, 30][i];
  const lag = Math.sin(t * 2.0 - i * 0.6) * 3;  // follow-through
  const a0 = base + flex * [18, 16, -14, -18][i] + lag, a1 = k1 * (1 + 0.45 * flex), a2 = k2 * (1 + 0.5 * flex) + lag * 0.6;
  const thorn = (L, w) => PS([[L * 0.38, -w / 2], [L * 0.46, -w / 2 - 12], [L * 0.52, -w / 2]], p.leg) + PS([[L * 0.7, w / 2], [L * 0.78, w / 2 + 10], [L * 0.84, w / 2]], p.legS);
  // branch-like segment: 6-sided taper with a bulge, bark facets, lit top edge
  const branch = (L, w0, w1, seed) => { const r = rng(seed + i * 7); const bw = lerp(w0, w1, 0.35) * 1.15;
    let o = PS([[0, -w0 / 2], [L * 0.35, -bw / 2], [L, -w1 / 2], [L, w1 / 2], [L * 0.6, bw * 0.5], [0, w0 / 2]], p.leg);
    o += PS([[0, w0 * 0.1], [L * 0.6, bw * 0.1], [L, w1 * 0.1], [L, w1 / 2], [L * 0.6, bw * 0.5], [0, w0 / 2]], p.legS);
    o += P([[0, -w0 / 2], [L * 0.35, -bw / 2], [L, -w1 / 2], [L, -w1 / 2 + 3], [L * 0.35, -bw / 2 + 4], [0, -w0 / 2 + 4]], p.legL);
    for (let j = 0; j < 3; j++) { const u = 0.2 + r() * 0.6, x = L * u, w = lerp(w0, w1, u) / 2; o += P([[x, -w * 0.5], [x + 10, -w * 0.3], [x + 4, w * 0.1]], p.legS, 'opacity="0.6"'); }
    return o + thorn(L, (w0 + w1) / 2); };
  const segs = [{ L: 140, w0: 30, w1: 21 }, { L: 165, w0: 21, w1: 14 }, { L: 140, w0: 14, w1: 5 }];
  const tip = PS([[0, -3], [26, 4], [0, 3]], p.legS);
  const angs = [a0, a1, a2];
  const build = j => j >= 3 ? tip : T(0, 0, angs[j], PS(facetEll(0, 0, segs[j].w0 * 0.62, segs[j].w0 * 0.62, 6, 0.4), p.knob) + branch(segs[j].L, segs[j].w0, segs[j].w1, j) + T(segs[j].L, 0, 0, build(j + 1)));
  const ax = [0, 6, 8, 4][i], ay = [-24, -8, 8, 22][i];
  return T(side * (14 + ax), ay, 0, build(0), side, 1);
}
function lanternWidow(o) {
  const p = palK(LW, o.k ?? 1), t = o.t, fl = o.flex || 0, pu = o.pulse ?? 0.5;
  let s = '';
  // rear legs sit behind the abdomen
  for (let i = 3; i >= 2; i--) s += widowLeg(1, i, fl, t, p) + widowLeg(-1, i, fl, t + 0.4, p);
  // abdomen (below)
  const ay = 175, rx = 118, ry = 146;
  s += `<ellipse cx="0" cy="${ay}" rx="${rx * 1.25}" ry="${ry * 1.25}" fill="#e0a32a" opacity="${(0.22 + 0.25 * pu).toFixed(2)}" filter="url(#blur20)"/>`;
  s += PS(facetEll(0, ay, rx, ry, 16, 0.1, 0.03, 4), p.abd);
  s += PS(facetEll(0, ay + 4, rx * 0.86, ry * 0.86, 14, 0.2, 0.04, 5), p.abd2, `opacity="${(0.65 + 0.35 * pu).toFixed(2)}"`);
  s += PS(facetEll(-6, ay + 12, rx * 0.6, ry * 0.62, 12, 0.3, 0.06, 6), p.abdIn, `opacity="${(0.45 + 0.55 * pu).toFixed(2)}"`);
  // glowing organisms inside (drift)
  const r = rng(77); let org = '';
  for (let i = 0; i < 9; i++) { const a = r() * 6.28, d = r() * 0.62, x = Math.cos(a) * rx * d + Math.sin(t * 0.7 + i) * 4, y = ay + Math.sin(a) * ry * d + Math.cos(t * 0.6 + i) * 4, rr = 9 + r() * 14; org += PS(facetEll(x, y, rr, rr * 0.9, 7, r(), 0.15, i), p.org, `opacity="${(0.5 + 0.5 * pu * (0.6 + 0.4 * Math.sin(t * 3 + i))).toFixed(2)}"`); }
  s += `<g filter="url(#glow)">${org}</g>`;
  // dark branching veins over the membrane (sheet: rib-like lines over the abdomen)
  const vein = (pts, w) => { let v = ''; for (let i = 0; i < pts.length - 1; i++) { const [x0, y0] = pts[i], [x1, y1] = pts[i + 1], nx = -(y1 - y0), ny = x1 - x0, l = Math.hypot(nx, ny); v += PS([[x0 + nx / l * w, y0 + ny / l * w], [x1 + nx / l * w * .6, y1 + ny / l * w * .6], [x1 - nx / l * w * .6, y1 - ny / l * w * .6], [x0 - nx / l * w, y0 - ny / l * w]], p.vein); } return v; };
  s += vein([[0, 40], [-30, 110], [-70, 170], [-100, 230]], 4) + vein([[0, 40], [30, 110], [72, 170], [98, 236]], 4) + vein([[0, 40], [-4, 140], [6, 230], [0, 315]], 4.5);
  s += vein([[-30, 110], [-90, 120]], 3) + vein([[30, 110], [92, 128]], 3) + vein([[-4, 180], [-60, 270]], 3) + vein([[6, 200], [60, 280]], 3);
  s += PS(facetEll(0, ay, rx, ry, 16, 0.1, 0.03, 4).map(([x, y]) => [x, y]).slice(10, 16).concat([[0, ay - ry * 0.5]]), '#000', 'opacity="0.18"');
  // legs (far = right side drawn first, slightly darker via order)
  for (let i = 1; i >= 0; i--) s += widowLeg(1, i, fl, t, p) + widowLeg(-1, i, fl, t + 0.4, p);
  // cephalothorax: angular shield + eye cluster + fangs
  s += T(0, 0, 0, PS([[0, -64], [34, -40], [42, 6], [26, 42], [0, 52], [-26, 42], [-42, 6], [-34, -40]], p.shell), 1.25, 1.2);
  s += PS([[0, -64], [34, -40], [42, 6], [0, -8]], p.shell2) + PS([[0, -64], [-12, -40], [0, -8]], p.shellL);
  s += PS([[-26, 42], [0, 52], [26, 42], [0, 20]], shade(p.shell, 0.7));
  const eyes = [[-8, -50], [8, -50], [-18, -40], [18, -40], [-6, -38], [6, -38], [-24, -28], [24, -28]];
  for (const [x, y] of eyes) s += PS(facetEll(x, y, 3.6, 3.6, 5), p.eye);
  s += `<g opacity="${(0.5 + 0.4 * pu).toFixed(2)}" filter="url(#blur3)">${eyes.map(([x, y]) => `<circle cx="${x}" cy="${y}" r="6" fill="#e0a32a"/>`).join('')}</g>`;
  s += PS([[-12, -62], [-20, -88], [-8, -98], [-4, -66]], p.legS) + PS([[12, -62], [20, -88], [8, -98], [4, -66]], p.legS);
  return s;
}

// =====================================================================
// THE HOLLOW STAG: bare skull with amber eyes, twisted antlers, hollow glowing ribcage,
// long reverse-jointed legs, torn hide strips, fibrous back tendrils. Facing left. Ground y=0.
// o: {t, ph (gait cycles), walk 0..1, turn 0..1 (skull to camera), k}
// =====================================================================
const HS = { hide: '#5a4842', hide2: '#3a2c28', hideL: '#9a8c82', hideM: '#76665e', bone: '#d6ccbc', bone2: '#9c9284', bone3: '#6e665c',
  antler: '#86705e', antler2: '#5e4c40', antlerL: '#a8907c', cav: '#140c0a', ember: '#e0a32a', ember2: '#c86a20', leg: '#4a3a34', legS: '#2c221e', legL: '#7a6a62', hoof: '#1c1614' };
function antler(p, seed, sx, t) {
  // procedural branching antler: main beam (5 segs) with tines, each a tapered chain
  const r = rng(seed);
  const beamA = [-62, 16, 12, 14, 10, 8], tines = { 0: [-70, 18], 1: [-60, 30], 2: [-72, 28], 3: [-55, 30], 4: [-40, 24], 5: [-30, 18] };
  const pal = { c: p.antler, cs: p.antler2, cl: p.antlerL, j: p.antler };
  const build = (i) => {
    if (i >= 6) return PS([[0, -3], [18, 0], [0, 3]], p.antler);
    const L = 56 - i * 4, w0 = 17 - i * 2.2, w1 = 15 - i * 2.2;
    let tine = '';
    if (tines[i]) { const [ta, tl] = tines[i]; tine = chain([{ L: tl + 16, w0: w1, w1: w1 * .7 }, { L: tl, w0: w1 * .7, w1: 2 }], [ta + (r() - .5) * 20, (r() - .5) * 50], pal); }
    return T(0, 0, beamA[i] + (r() - .5) * 8, seg3(L, w0, w1, pal.c, pal.cs, pal.cl) + T(L * 0.6, 0, 0, tine) + T(L, 0, 0, build(i + 1)));
  };
  return T(0, 0, 0, build(0), sx, 1);
}
// skull authored in two key poses (side, 3/4 to camera); the turn in-betweens the vertices
const SK = {
  craniumA: [[16, -8], [-10, -26], [-48, -22], [-62, -2], [-30, 22], [14, 12]],
  craniumB: [[20, -10], [-12, -30], [-56, -24], [-70, 4], [-34, 28], [18, 14]],
  snoutA: [[-56, -10], [-118, 34], [-134, 52], [-124, 62], [-76, 44], [-40, 26]],
  snoutB: [[-60, -8], [-100, 42], [-108, 62], [-94, 70], [-62, 48], [-36, 30]],
  jawA: [[-24, 24], [-116, 62], [-118, 70], [-36, 40], [0, 28]],
  jawB: [[-28, 28], [-96, 68], [-98, 76], [-36, 44], [2, 30]],
};
// mid key pose (authored between side and 3/4: snout swings in and shortens, cranium widens)
SK.craniumM = [[18, -9], [-11, -28], [-53, -24], [-67, 1], [-32, 25], [16, 13]];
SK.snoutM = [[-58, -9], [-110, 38], [-122, 58], [-110, 67], [-70, 46], [-38, 28]];
SK.jawM = [[-26, 26], [-106, 66], [-108, 74], [-36, 42], [1, 29]];
function morph3(A, M, B, k) { return k < 0.5 ? lerpPts(A, M, ease(k * 2)) : lerpPts(M, B, ease(k * 2 - 1)); }
function stagSkull(p, turn, eye) {
  const k = turn; let s = '';
  const cr = morph3(SK.craniumA, SK.craniumM, SK.craniumB, k), sn = morph3(SK.snoutA, SK.snoutM, SK.snoutB, k), jw = morph3(SK.jawA, SK.jawM, SK.jawB, k);
  s += PS(jw, p.bone3);
  s += PS(cr, p.bone) + PS([cr[0], cr[5], cr[4], [lerp(-8, -14, k), 0]], p.bone2);
  s += PS(sn, p.bone) + PS([sn[0], sn[5], sn[4], sn[3], [lerp(-90, -76, k), lerp(40, 46, k)]], p.bone2);
  // teeth row
  for (let i = 0; i < 6; i++) { const u = i / 6, x = lerp(sn[3][0], sn[4][0], u), y = lerp(sn[3][1], sn[4][1], u); s += PS([[x, y], [x + 6, y], [x + 3, y + 7]], p.bone3); }
  // nasal cavity + eye sockets (second socket appears as the skull turns toward camera)
  s += PS([[lerp(-112, -96, k), lerp(42, 50, k)], [lerp(-122, -102, k), lerp(52, 60, k)], [lerp(-114, -94, k), lerp(54, 62, k)]], p.cav);
  const e1 = [lerp(-40, -46, k), lerp(-6, -4, k)];
  s += PS(facetEll(e1[0], e1[1], 11, 9, 6, 0.4), p.cav);
  if (k > 0.05) s += PS(facetEll(lerp(-10, -16, k), -6, 8 * k, 8, 6, 0.4), p.cav, `opacity="${clamp(k * 1.4).toFixed(2)}"`);
  s += `<circle cx="${f1(e1[0])}" cy="${f1(e1[1])}" r="${f1(10 + 10 * eye)}" fill="#e0a32a" opacity="${(0.5 + 0.45 * eye).toFixed(2)}" filter="url(#blur8)"/>`;
  s += PS(facetEll(e1[0], e1[1], 4.5, 4.5, 5), '#ffd27a');
  if (k > 0.3) s += `<circle cx="${f1(lerp(-10, -16, k))}" cy="-6" r="${f1(6 + 8 * eye)}" fill="#e0a32a" opacity="${(0.6 * eye * k).toFixed(2)}" filter="url(#blur8)"/>` + PS(facetEll(lerp(-10, -16, k), -6, 3.5 * k, 3.5, 5), '#ffd27a', `opacity="${clamp(k * 1.5).toFixed(2)}"`);
  // ears
  s += PS([[8, -14], [30, -32], [24, -8]], p.hide);
  return s;
}
function hollowStag(o) {
  const p = palK(HS, o.k ?? 1), t = o.t, br = Math.sin(t * 2.0), turn = o.turn || 0;
  let far = '', body = '', near = '';
  // ---- legs: front (shoulder, elbow, carpus, hoof), hind (hip, stifle, HOCK reversed, hoof) ----
  const legs = [
    { hx: -110, hy: -430, off: 0.25, front: true, far: true }, { hx: 108, hy: -418, off: 0.0, front: false, far: true },
    { hx: -126, hy: -424, off: 0.75, front: true, far: false }, { hx: 92, hy: -412, off: 0.5, front: false, far: false }];
  for (const L of legs) {
    const [fx, fy] = gaitFoot(o.ph || 0, L.off, 0.72, -120, 34 * (o.walk ?? 1));
    const lp = L.far ? { c: shade(p.leg, 0.72), cs: shade(p.legS, 0.72), cl: null, j: shade(p.leg, 0.72) } : { c: p.leg, cs: p.legS, cl: p.legL, j: p.leg };
    const hoofX = fx + (L.front ? -6 : 4), hoofY = -L.hy + fy - 6;
    const cannon = L.front ? 120 : 138;
    const lift = fy < -1 ? 1 : 0;
    const cx = hoofX + (L.front ? 6 + 30 * lift : 22 + 10 * lift), cy = hoofY - cannon * (L.front ? 0.99 : 0.96);   // carpus / hock point
    const [a1, a2] = ik2(cx, cy, L.front ? 150 : 158, L.front ? 150 : 170, L.front ? -1 : 1);
    const ca = Math.atan2(hoofY - cy, hoofX - cx) * DEG;
    const hoof = PS([[-4, -7], [16, -9], [20, 7], [-6, 7]], p.hoof);
    const leg = T(L.hx, L.hy, 0, chain([{ L: L.front ? 150 : 158, w0: L.front ? 66 : 96, w1: 30 }, { L: L.front ? 150 : 170, w0: 28, w1: 15 }], [a1, a2], lp,
      T(0, 0, ca - a1 - a2, seg3(cannon, 13, 10, lp.c, lp.cs, lp.cl) + PS(facetEll(0, 0, 9, 9, 6), lp.j) + T(cannon, 0, -ca + 0, hoof))));
    if (L.far) far += leg; else near += leg;
  }
  const hr = rng(93);
  // torn fibrous hide strip on its own root pivot: two tones plus a fibre line
  const strip = (x, y, L, w, c, ph) => { const sw = 5 * Math.sin(t * 1.5 + ph); return piv(x, y, sw * 0.8, PS([[x - w / 2, y], [x + w / 2, y - 2], [x + w * 0.3, y + L * 0.7], [x + w * 0.05, y + L], [x - w * 0.2, y + L * 0.6], [x - w * 0.35, y + L * 0.8]], c) + P([[x + w * 0.1, y], [x + w / 2, y - 2], [x + w * 0.3, y + L * 0.7], [x + w * 0.05, y + L]], shade(c, 0.72)) + P([[x - 1, y + 4], [x + 1, y + 4], [x - w * 0.1, y + L * 0.75]], shade(c, 1.2), 'opacity="0.6"')); };
  // ---- torso: dark under-hide, hollow ribcage with amber glow, torn hide strips ----
  const bb = 1 + 0.025 * br;
  const Bp = (x, y) => [x, -420 + (y + 420) * bb];
  body += PS([Bp(-180, -484), Bp(-60, -508), Bp(60, -494), Bp(160, -470), Bp(190, -396), Bp(150, -330), Bp(40, -300), Bp(-60, -286), Bp(-160, -300), Bp(-200, -400)], p.hide2);
  // ribcage cavity
  body += `<ellipse cx="-56" cy="-392" rx="${f1(70 + 6 * br)}" ry="52" fill="#e0a32a" opacity="${(0.45 + 0.15 * Math.sin(t * 3.1)).toFixed(2)}" filter="url(#blur20)"/>`;
  body += PS([Bp(-118, -440), Bp(10, -446), Bp(20, -350), Bp(-110, -350)], p.cav);
  const er = rng(91);
  for (let i = 0; i < 9; i++) { const x = -100 + er() * 110, y = -420 + er() * 64, rr = 6 + er() * 9; body += PS(facetEll(x, y, rr, rr * .8, 5, er(), 0.2, i), er() > .5 ? p.ember : p.ember2, `opacity="${(0.6 + 0.4 * Math.sin(t * 2.6 + i)).toFixed(2)}"`); }
  for (let i = 0; i < 4; i++) { const x = -104 + i * 32, c = 16 + i * 3; body += PS([Bp(x, -446), Bp(x + 6, -446), Bp(x + 6 + c, -402), Bp(x + 3 + c * 0.6, -356), Bp(x - 2 + c * 0.6, -358), Bp(x + c - 1, -402)], i % 2 ? p.bone3 : p.bone2); }
  for (let i = 0; i < 4; i++) body += strip(-112 + i * 30, -446, 26 + i * 6, 16, i % 2 ? p.hideM : p.hide, i + 20);
  // hide strips (layered, swaying) on back, rump and belly
  for (let i = 0; i < 14; i++) { const x = 16 + i * 12, y = -486 + i * 3; body += strip(x, y, 80 + hr() * 80, 18 + hr() * 10, hr() > .45 ? p.hideL : p.hideM, i); }
  for (let i = 0; i < 8; i++) { const x = 30 + i * 18, y = -440 + (i % 2) * 10; body += strip(x, y, 60 + hr() * 50, 16 + hr() * 8, i % 2 ? p.hideM : p.hide, i + 30); }
  for (let i = 0; i < 6; i++) { const x = -160 + i * 14; body += strip(x, -474, 40 + hr() * 30, 14, hr() > .5 ? p.hideL : p.hideM, i + 3); }
  for (let i = 0; i < 10; i++) { const x = -170 + i * 34; body += strip(x, -310 + Math.abs(i - 4) * 5, 50 + hr() * 50, 22, i % 2 ? p.hideM : p.hide, i + 7); }
  for (let i = 0; i < 6; i++) { const x = -200 + i * 14; body += strip(x, -420 + i * 14, 70 + hr() * 40, 22, i % 2 ? p.hideL : p.hideM, i + 40); }
  // fibrous tendrils along the back
  for (let i = 0; i < 5; i++) {
    const x = -40 + i * 38, rr = rng(200 + i), a0 = -120 + rr() * 50, sw = 6 * Math.sin(t * 1.2 + i);
    body += T(x, -486 + i * 3, 0, chain([{ L: 30 + rr() * 30, w0: 7, w1: 5 }, { L: 30 + rr() * 25, w0: 5, w1: 3 }, { L: 24 + rr() * 26, w0: 3, w1: 1.5 }, { L: 20, w0: 1.5, w1: 0.8 }], [a0 + sw, 20 + rr() * 50 + sw, -30 + rr() * 80 + sw, rr() * 60 - 30], { c: p.hideM, cs: p.hide, cl: p.hideL }));
  }
  // ---- neck + skull + antlers (head turn in-betweens two authored skull poses) ----
  const nod = Math.sin(t * 1.3) * 2;
  let neck = PS([[-130, -480], [-200, -500], [-240, -600], [-196, -628], [-150, -570], [-110, -420]], p.hide2);
  for (let i = 0; i < 9; i++) neck += strip(-140 - i * 10, -500 - i * 13, 50 + (i % 3) * 14, 20, i % 2 ? p.hideL : p.hideM, i + 11);
  const ant = antler(p, 5, 1 - 0.35 * turn, t) ;
  const ant2 = antler(p, 8, -(0.55 + 0.4 * turn), t);
  const head = T(0, 0, 0, T(-6, -22, 0, ant2) + stagSkull(p, turn, o.eye ?? turn) + T(-10, -24, 0, ant), 1.3, 1.3);
  const hrot = -8 + nod - 6 * turn;
  return far + body + neck + piv(-212, -600, hrot, T(-212, -612, 0, head)) + near;
}

// =====================================================================
// MUTATION MACROS (authored growth, one action each)
// =====================================================================
function macroCrystal(t, k) {   // crystal plates pushing out between lizard scales
  let s = bg('#1a1a1e'); const r = rng(5);
  for (let j = 0; j < 9; j++) for (let i = 0; i < 14; i++) {
    const x = i * 100 + (j % 2) * 50 - 60, y = j * 80 + 40;
    const sc = [[0, -38], [46, -18], [48, 26], [0, 42], [-46, 22], [-44, -20]].map(([a, b]) => [x + a, y + b]);
    s += PS(sc, r() > .5 ? '#46474d' : '#3c3d43') + PS([sc[0], sc[1], sc[2], [x, y]], '#55565d') + PS([sc[3], sc[4], [x, y]], '#2c2c31');
  }
  const cs = [[620, 400, 300, 0], [420, 470, 200, 0.15], [840, 470, 230, 0.3], [300, 330, 140, 0.45], [980, 330, 160, 0.5], [520, 250, 120, 0.6]];
  for (const [x, y, h, d] of cs) {
    const g = easeOut(seg(k, d * 0.6, d * 0.6 + 0.45)) * h; if (g < 2) continue;
    const w = g * 0.5;
    s += PS([[x - w, y], [x + 10, y - g], [x - w * 0.1, y - g * 0.3]], '#c3cad1', 'opacity="0.9"') + PS([[x - w * 0.1, y - g * 0.3], [x + 10, y - g], [x + w * 0.9, y + 6]], '#8a939c', 'opacity="0.9"');
    s += P([[x - w * 0.2, y - g * 0.1], [x + 4, y - g * 0.75], [x + w * 0.1, y - g * 0.2]], '#e0a32a', 'opacity="0.75"');
    s += PS([[x - w - 14, y + 2], [x + w + 14, y + 4], [x + w, y + 14], [x - w, y + 12]], '#26262b');
  }
  return s;
}
function macroFungus(t, k) {   // shelf fungus spreading over matted bear fur
  let s = bg('#21180f'); const r = rng(9);
  for (let i = 0; i < 46; i++) { const x = r() * 1400 - 60, y = r() * 600 - 80, L = 160 + r() * 200, w = 30 + r() * 40, sw = 8 * Math.sin(t * 1.4 + i); s += PS([[x - w / 2, y], [x + w / 2, y], [x + sw + 4, y + L]], ['#3a2a24', '#4a3934', '#2c201b', '#5a4640'][i % 4]); }
  const caps = [[640, 380, 170, 0], [450, 470, 130, 0.12], [830, 480, 140, 0.2], [620, 570, 110, 0.3], [380, 300, 100, 0.38], [900, 320, 110, 0.45], [680, 230, 90, 0.55], [500, 180, 80, 0.62]];
  const p = WM;
  for (const [x, y, w, d] of caps) s += shelf(x, y, w, p, easeOut(seg(k, d * 0.8, d * 0.8 + 0.35)), (r() - .5) * 16);
  return s;
}
function macroAbdomen(t, k) {   // the abdomen glow switching on
  let s = bg('#140d07'); const on = easeOut(seg(k, 0.15, 0.6)), pu = 0.5 + 0.5 * Math.sin(t * 5);
  s += `<circle cx="640" cy="360" r="420" fill="#e0a32a" opacity="${(0.3 * on * (0.7 + 0.3 * pu)).toFixed(2)}" filter="url(#blur45)"/>`;
  s += PS(facetEll(640, 380, 640, 520, 18, 0.2, 0.03, 3), '#3a2610') + PS(facetEll(640, 400, 520, 420, 16, 0.1, 0.05, 4), '#7a4e18', `opacity="${(0.3 + 0.7 * on).toFixed(2)}"`);
  const r = rng(13); let org = '';
  for (let i = 0; i < 12; i++) { const x = 300 + r() * 680, y = 150 + r() * 440, rr = 30 + r() * 50, oi = easeOut(seg(k, 0.1 + i * 0.04, 0.3 + i * 0.04)); org += PS(facetEll(x + Math.sin(t + i) * 6, y, rr, rr * .85, 8, r(), 0.15, i), i % 3 ? '#f2c050' : '#f8e08a', `opacity="${(oi * (0.7 + 0.3 * Math.sin(t * 3 + i))).toFixed(2)}"`); }
  s += `<g filter="url(#glow)">${org}</g>`;
  const v = (pts) => { let o = ''; for (let i = 0; i < pts.length - 1; i++) { const [a, b] = pts[i], [c, d] = pts[i + 1]; o += PS([[a - 7, b], [c - 4, d], [c + 4, d], [a + 7, b]], '#24160a'); } return o; };
  s += v([[640, -40], [600, 200], [520, 420], [430, 760]]) + v([[640, -40], [700, 220], [800, 420], [900, 760]]) + v([[600, 200], [380, 300]]) + v([[700, 220], [960, 280]]) + v([[520, 420], [640, 600], [660, 760]]);
  return s;
}
function macroAntler(t, k) {   // an antler beam splitting, amber in the crack, fibres tearing
  let s = bg('#0f1414');
  const sp = easeOut(seg(k, 0.15, 0.75));
  s += `<ellipse cx="700" cy="380" rx="${f1(40 + 160 * sp)}" ry="60" fill="#e0a32a" opacity="${(0.5 * sp).toFixed(2)}" filter="url(#blur20)"/>`;
  const pal = { c: HS.antler, cs: HS.antler2, cl: HS.antlerL };
  // lower beam
  s += PS([[-60, 520], [520, 410], [540, 470], [-60, 640]], HS.antler) + PS([[-60, 580], [540, 440], [540, 470], [-60, 640]], HS.antler2) + PS([[-60, 520], [520, 410], [522, 420], [-60, 534]], HS.antlerL);
  // the two halves splitting apart at the fork
  s += piv(530, 430, -14 * sp, T(530, 430, -12, seg3(560, 56, 22, pal.c, pal.cs, pal.cl) + T(300, -20, -40, seg3(160, 22, 6, pal.c, pal.cs, pal.cl))));
  s += piv(530, 450, 16 * sp, T(530, 450, 10, seg3(520, 52, 18, pal.c, pal.cs, pal.cl) + T(260, 16, 36, seg3(140, 20, 5, pal.c, pal.cs, pal.cl))));
  s += `<g filter="url(#glow)">` + P([[520, 436], [700 + 260 * sp, 428 - 30 * sp], [700 + 260 * sp, 444 + 26 * sp], [520, 444]], '#e0a32a', `opacity="${(0.9 * sp).toFixed(2)}"`) + `</g>`;
  for (let i = 0; i < 7; i++) { const x = 560 + i * 40, L = 20 + sp * 40; s += PS([[x, 436], [x + 4, 436], [x + 2 + Math.sin(t * 2 + i) * 6, 436 - L * (i % 2 ? 1 : -1)]], '#8a7c74'); }
  return s;
}

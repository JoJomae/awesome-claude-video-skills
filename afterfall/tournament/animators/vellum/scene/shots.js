// VELLUM: AFTERFALL trailer timeline. renderScene(t) -> {svg, ...overlay state}. Deterministic.
'use strict';
const C = {
  ink: '#141821', black: '#0a0708', slate: '#25303b', brown: '#2d2420', lslate: '#394b58', mbrown: '#4b3d3a',
  conc: '#5d6164', skin: '#bc9685', skin2: '#95735c', skin3: '#7a5a48', steel: '#688794', bone: '#d8ccb4', bone2: '#e6dcc6',
  red: '#a23729', red2: '#b3261e', amber: '#e0a32a', coat: '#c1cbc4'
};
const DUR = 67.0;

// ================= common pieces =================
function bg(fill) { return rect(-60, -60, W + 120, H + 120, fill); }
function card(t, a, b, lines, o = {}) {
  const k = seg(t, a, b), lt = t - a, d = b - a;
  const fin = o.fin ?? 0.45, fout = o.fout ?? 0.35;
  const op = Math.min(ease(lt / fin), 1 - ease((lt - (d - fout)) / fout));
  const size = o.size ?? 64, gap = o.gap ?? 1.55;
  let s = '', y0 = H / 2 - (lines.length * size * gap - (gap - 1) * size) / 2;
  lines.forEach((ln, i) => {
    const sz = (o.sizes && o.sizes[i]) || size;
    s += text(ln, W / 2, y0 + i * size * gap + (size - sz), sz, o.colors?.[i] || C.bone, { anchor: 'middle', seed: 31 + i * 7 + (o.seed || 0), weight: o.weight ?? 1.3 });
  });
  return bg('#12151c') + rect(0, 0, W, H, '#1b1f27', 'opacity="0.5"') + g(s, cam(k, 1.0, 1.06, W / 2, H / 2), `opacity="${op.toFixed(3)}"`);
}
function stars(n, seed, x0 = 0, y0 = 0, w = W, h = H) {
  const r = rng(seed); let s = '';
  for (let i = 0; i < n; i++) { const x = x0 + r() * w, y = y0 + r() * h, z = r(); const rr = 0.5 + z * z * 1.6; s += P(facetEll(x, y, rr, rr, 4, r() * 3), z > 0.85 ? C.bone2 : '#8d97a8', `opacity="${(0.35 + z * 0.65).toFixed(2)}"`); }
  return s;
}
// meteor: head at (x,y), radius R, tail direction angle (radians, pointing back along path)
function meteor(x, y, R, tailAng, k = 1, seed = 3, o = {}) {
  const r = rng(seed); let s = '';
  const ca = Math.cos(tailAng), sa = Math.sin(tailAng), nx = -sa, ny = ca;
  const L = R * (o.tail ?? 7);
  // halo
  s += `<circle cx="${f1(x)}" cy="${f1(y)}" r="${f1(R * 3.2)}" fill="${C.red2}" opacity="${0.35 * k}" filter="url(#blur45)"/>`;
  s += `<circle cx="${f1(x)}" cy="${f1(y)}" r="${f1(R * 1.7)}" fill="${C.amber}" opacity="${0.45 * k}" filter="url(#blur20)"/>`;
  // tail: three flat tones (red outer, amber, pale core)
  const tail = (len, wid, col, op) => P([[x + nx * R * wid, y + ny * R * wid], [x + ca * len + nx * R * wid * 2.4, y + sa * len + ny * R * wid * 2.4], [x + ca * len * 1.08, y + sa * len * 1.08], [x + ca * len - nx * R * wid * 2.0, y + sa * len - ny * R * wid * 2.0], [x - nx * R * wid, y - ny * R * wid]], col, `opacity="${op}"`);
  s += g(tail(L, 1.05, C.red, 0.55) + tail(L * 0.7, 0.8, '#d0602a', 0.6) + tail(L * 0.42, 0.55, C.amber, 0.75) + tail(L * 0.2, 0.35, '#f3d48a', 0.85), '', 'filter="url(#blur3)"');
  // rock: faceted body + lit leading facets + glowing cracks
  const body = facetEll(x, y, R, R * 0.9, 9, tailAng, 0.25, seed);
  s += PS(facetEll(x, y, R * 1.18, R * 1.08, 9, tailAng + .3, 0.2, seed + 1), '#d0602a', 'opacity="0.9"');
  if (o.rock) { s += rock(x, y, R, o.rock, seed); return s; }
  s += PS(body, '#3a2620');
  const lead = tailAng + Math.PI;
  for (let i = 0; i < 9; i++) {
    const a0 = tailAng + i / 9 * Math.PI * 2, mid = Math.cos(a0 + Math.PI / 9 - lead);
    if (mid > 0.2) { const p = [[x, y], body[i], body[(i + 1) % 9]]; s += PS([[lerp(x, p[1][0], .45), lerp(y, p[1][1], .45)], p[1], p[2]], mid > 0.75 ? '#f0b850' : '#b4532c'); }
    else if (mid > -0.5) { s += PS([[x, y], body[i], body[(i + 1) % 9]], '#3d2b24'); }
  }
  for (let i = 0; i < 3; i++) { const a = r() * 6.28; s += P([[x, y], [x + Math.cos(a) * R * .9, y + Math.sin(a) * R * .9], [x + Math.cos(a + .12) * R * .5, y + Math.sin(a + .12) * R * .5]], C.amber, `opacity="${0.8 * k}"`); }
  return s;
}
function earth(x, y, R, k = 1) {
  let s = `<circle cx="${x}" cy="${y}" r="${R * 1.18}" fill="#4f86a8" opacity="0.35" filter="url(#blur8)"/>`;
  const n = 16, pts = facetEll(x, y, R, R, n, 0.1);
  s += PS(pts, '#2f5f80');
  const r = rng(9);
  for (let i = 0; i < n; i++) { const a = pts[i], b = pts[(i + 1) % n]; s += PS([[x, y], a, b], i % 3 === 0 ? '#386f92' : (i % 3 === 1 ? '#2b5675' : '#336685')); }
  // land masses (muted)
  s += PS([[x - R * .5, y - R * .55], [x - R * .05, y - R * .7], [x + R * .15, y - R * .35], [x - R * .1, y - R * .05], [x - R * .45, y - R * .15]], '#3f5a46');
  s += PS([[x + R * .2, y + R * .05], [x + R * .55, y - R * .1], [x + R * .62, y + R * .3], [x + R * .3, y + R * .6], [x + R * .12, y + R * .35]], '#46604a');
  // cloud slivers
  s += PS([[x - R * .7, y + R * .25], [x - R * .2, y + R * .2], [x - R * .35, y + R * .32]], '#a9b7bf', 'opacity="0.7"');
  // night side: hard shadow polygon (light from the upper-left, the meteor side)
  const sh = []; for (let i = 0; i <= 8; i++) { const a = -0.55 + i / 8 * Math.PI; sh.push([x + Math.cos(a) * R * 1.01, y + Math.sin(a) * R * 1.01]); }
  sh.push([x + Math.cos(-0.55 + Math.PI) * R * 0.2 + R * .25, y + Math.sin(-0.55 + Math.PI) * R * 0.2 + R * .2]);
  s += P(sh, '#0b1420', 'opacity="0.82"');
  return s;
}
// faceted burning rock: jittered grid mapped square->disc, each facet one flat tone from a heat ramp
function rock(mx, my, R, N, seed, ang = 0) {
  const r = rng(seed), V = [];
  for (let j = 0; j <= N; j++) { V.push([]); for (let i = 0; i <= N; i++) {
    let x = -1 + 2 * i / N, y = -1 + 2 * j / N;
    if (i > 0 && i < N) x += (r() - .5) * 1.1 / N; if (j > 0 && j < N) y += (r() - .5) * 1.1 / N;
    const u = x * Math.sqrt(1 - y * y / 2), v = y * Math.sqrt(1 - x * x / 2), q = 1 + (r() - .5) * 0.12;
    V[j].push([u * q, v * q]); } }
  const ramp = ['#24120d', '#3a1c14', '#5a2416', '#8a3a1e', '#c8562a', '#e88a34', '#f3c060'];
  const ca = Math.cos(ang), sa = Math.sin(ang);
  let s = '';
  for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) {
    const a = V[j][i], b = V[j][i + 1], c = V[j + 1][i + 1], d = V[j + 1][i];
    for (const tri of (r() > .5 ? [[a, b, c], [a, c, d]] : [[a, b, d], [b, c, d]])) {
      const cx = (tri[0][0] + tri[1][0] + tri[2][0]) / 3, cy = (tri[0][1] + tri[1][1] + tri[2][1]) / 3, rr = Math.hypot(cx, cy);
      const lit = (-cx * 0.55 - cy * 0.45) * 0.5 + 0.5;  // upper-left facets catch the plasma glow
      let heat = 0.25 + rr * rr * 0.55 + lit * 0.35 + (r() - .5) * 0.45;
      if (r() < 0.12) heat = 0.95; // glowing fissure facets
      const col = ramp[Math.max(0, Math.min(6, Math.floor(heat * 6.2)))];
      s += PS(tri.map(([x, y]) => [mx + (x * ca - y * sa) * R, my + (x * sa + y * ca) * R]), col);
    }
  }
  return s;
}
// ---------- people ----------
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

// faceted 3/4 head facing right; local units: crown y=0, chin y=100. o: {fear, closed, sad, open, female, hair, skin, skin2, lit (lit sliver col), irisCol, tear}
function head(o) {
  const sk = o.skin || C.skin, sk2 = o.skin2 || C.skin2, hair = o.hair || '#2a1d18', hair2 = shade(hair, 0.7);
  let s = '';
  // neck
  s += PS([[-16, 78], [14, 86], [18, 135], [-24, 135]], sk2);
  // back hair / skull
  if (o.female) s += PS([[-44, 26], [-30, -2], [0, -8], [30, 0], [42, 22], [30, 30], [-6, 30], [-26, 60], [-30, 120], [-52, 128], [-56, 70]], hair2);
  s += PS([[-42, 34], [-38, 8], [-18, -5], [8, -8], [30, 0], [40, 18], [38, 32], [-8, 30], [-30, 50], [-40, 54]], hair);
  // face plane
  const face = o.female
    ? [[-10, 24], [34, 22], [40, 38], [42, 52], [38, 70], [28, 86], [14, 98], [2, 97], [-12, 84], [-20, 62], [-26, 46], [-16, 32]]
    : [[-10, 22], [36, 20], [42, 38], [45, 52], [41, 70], [33, 88], [16, 100], [0, 98], [-14, 86], [-22, 62], [-28, 46], [-16, 30]];
  s += PS(face, sk);
  // ear
  s += PS([[-30, 46], [-22, 44], [-18, 56], [-22, 68], [-30, 64]], sk2);
  // shadow polygon (light from the right): far-left cheek + jaw
  s += PS([[-10, 26], [-16, 32], [-26, 46], [-20, 62], [-12, 84], [2, 97], [8, 98], [2, 84], [-4, 64], [-2, 44], [4, 30]], sk2);
  // lit sliver on the light side
  if (o.lit) s += PS([[38, 34], [44, 50], [42, 64], [36, 56]], o.lit);
  // brows
  const br = o.fear ? -9 : (o.sad ? -6 : 0), inner = o.fear || o.sad ? -6 : 2;
  s += PS([[0, 40 + br * .4], [12, 36 + inner + br], [17, 37 + inner + br], [14, 41 + inner + br], [2, 44 + br * .4]], hair);
  s += PS([[24, 37 + inner + br], [30, 35 + br * .6], [38, 37 + br * .4], [37, 40 + br * .4], [28, 39 + br * .6]], hair);
  // eyes (near eye larger)
  const eye = (ex, ey, ew, eh) => {
    if (o.closed) return PS([[ex - ew, ey], [ex, ey + eh * .55], [ex + ew, ey - 0.5], [ex, ey + eh * .25]], hair2);
    const open = o.fear ? 1.45 : 1;
    let e = PS([[ex - ew, ey], [ex - ew * .3, ey - eh * open], [ex + ew * .6, ey - eh * open * .9], [ex + ew, ey], [ex + ew * .2, ey + eh * open * .75], [ex - ew * .5, ey + eh * open * .6]], '#e9e1d2');
    const ir = o.fear ? eh * 0.6 : eh * .85;
    e += PS(facetEll(ex + ew * .2, ey - eh * .05, ir, ir, 6), o.irisCol || '#3d2a1f');
    e += PS(facetEll(ex + ew * .2, ey - eh * .05, ir * .45, ir * .45, 5), '#0d0a09');
    if (o.reflect) e += PS(facetEll(ex + ew * .35, ey - eh * .25, ir * .28, ir * .28, 4), o.reflect);
    if (!o.fear) e += PS([[ex - ew, ey - .5], [ex - ew * .3, ey - eh * 1.15], [ex + ew * .6, ey - eh * 1.05], [ex + ew, ey - .5], [ex + ew * .6, ey - eh * .7], [ex - ew * .3, ey - eh * .8]], shade(sk2, .8));
    return e;
  };
  s += eye(9, 50, 8, 4.2) + eye(31, 49, 5.5, 3.8);
  if (o.tear) s += PS([[8, 56], [10, 56], [9, 72], [6, 80]], '#cfd8d8', 'opacity="0.85"');
  // nose wedge (shadow side faces left)
  s += PS([[24, 48], [39, 64], [32, 67], [26, 63]], sk2);
  s += PS([[24, 48], [29, 48], [40, 62], [39, 64]], sk);
  // mouth
  if (o.open) s += PS([[16, 80 - o.open * 2], [26, 78 - o.open * 3], [35, 80], [31, 82 + o.open * 6], [20, 83 + o.open * 6]], '#1c0f0d');
  else s += PS([[16, 82], [32, 81], [33, 83], [17, 84]], '#4a2a24');
  // front hair slabs
  if (o.female) s += PS([[-8, 30], [6, 4], [34, 2], [40, 20], [20, 16], [6, 30], [-2, 60], [-10, 50]], hair) + PS([[34, 2], [44, 18], [46, 46], [40, 30]], hair2);
  else s += PS([[-10, 28], [0, 6], [24, 2], [38, 14], [36, 22], [20, 16], [6, 22]], hair) + PS([[8, 4], [26, 0], [30, 10]], hair2);
  return s;
}
// frontal face (for the terror close-up). local: x -50..50, crown y=0, chin y=118. o.scream 0..1
function faceFront(o) {
  const sk = o.skin, sk2 = o.skin2, hair = o.hair, hair2 = shade(hair, 0.65), sc = o.scream ?? 1;
  let s = '';
  s += PS([[-58, 30], [-40, -6], [0, -14], [40, -6], [58, 30], [66, 120], [58, 190], [30, 200], [34, 120], [-34, 120], [-30, 200], [-60, 190], [-68, 120]], hair2);
  s += PS([[-20, 100], [20, 100], [24, 170], [-26, 170]], sk2); // neck
  const face = [[-40, 26], [40, 26], [46, 52], [44, 76], [34, 100], [14, 116], [-14, 116], [-34, 100], [-44, 76], [-46, 52]];
  s += PS(face, sk);
  s += PS([[-40, 26], [-46, 52], [-44, 76], [-34, 100], [-14, 116], [-4, 116], [-16, 96], [-24, 70], [-22, 40]], sk2); // shadow side
  s += PS([[40, 30], [46, 52], [44, 72], [38, 58]], o.lit); // lit sliver (red light, right)
  // brows raised high, inner ends up (fear)
  s += PS([[-34, 34], [-20, 24], [-6, 26], [-8, 30], [-20, 29], [-33, 38]], hair);
  s += PS([[34, 34], [20, 24], [6, 26], [8, 30], [20, 29], [33, 38]], hair);
  // eyes: whites all round, small irises
  const eye = (ex, f) => {
    let e = PS([[ex - 13, 48], [ex - 6, 38], [ex + 6, 38], [ex + 13, 48], [ex + 6, 56], [ex - 6, 56]], '#ece4d6');
    e += PS(facetEll(ex + f, 47, 4.6, 4.6, 6), o.iris || '#3d2a1f') + PS(facetEll(ex + f, 47, 2.2, 2.2, 5), '#0b0808');
    if (o.reflect) e += PS(facetEll(ex + f + 1.6, 45.4, 1.6, 1.6, 4), o.reflect);
    e += PS([[ex - 13, 48], [ex - 6, 38], [ex + 6, 38], [ex + 13, 48], [ex + 6, 40], [ex - 6, 40]], shade(sk2, .7));
    return e;
  };
  s += eye(-20, 1.5) + eye(20, 1.5);
  s += PS([[-14, 58], [-8, 60], [-8, 62], [-15, 62]], sk2, 'opacity="0.6"') + PS([[14, 58], [8, 60], [8, 62], [15, 62]], sk2, 'opacity="0.6"');
  // nose
  s += PS([[-3, 50], [-9, 76], [-2, 80], [0, 54]], sk2) + PS([[-9, 76], [9, 76], [6, 80], [-6, 80]], shade(sk2, .85));
  // screaming mouth
  const mo = sc;
  s += PS([[-14, 90], [0, 87 - mo * 2], [14, 90], [10, 98 + mo * 10], [0, 101 + mo * 12], [-10, 98 + mo * 10]], '#1c0c0b');
  s += PS([[-11, 90], [0, 88 - mo * 2], [11, 90], [9, 93], [-9, 93]], '#d9cfc0');
  // hair slabs over the forehead
  s += PS([[-46, 30], [-30, 0], [10, -8], [44, 6], [52, 34], [30, 18], [6, 22], [-18, 18], [-40, 44]], hair);
  s += PS([[-46, 30], [-40, 44], [-48, 110], [-62, 100], [-58, 50]], hair) + PS([[52, 34], [56, 70], [50, 120], [44, 90], [46, 52]], hair2);
  return s;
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

// ---------- creature puppets ----------
function creature(name, partsFn, partTr, o = {}) {
  const pr = creatureParts(name, partsFn, o);
  let s = pr._base;
  const order = o.order || Object.keys(pr).filter(k => k[0] !== '_');
  for (const k of order) if (pr[k]) s += partTr && partTr[k] ? `<g transform="${partTr[k]}">${pr[k]}</g>` : pr[k];
  return s;
}

// ================= SHOTS =================
const SHOTS = [];
const shot = (a, b, fn, o = {}) => SHOTS.push(Object.assign({ a, b, fn }, o));

// 1. cold open
shot(0, 5.0, t => {
  if (t < 0.9) return { svg: bg('#000'), grain: 0.25, specks: 0.3 };
  return { svg: card(t, 0.9, 5.0, ['NOBODY SAW', 'IT COMING'], { size: 70, fin: 0.9, fout: 0.5 }), bright: 1.1 };
});

// 2. space: meteor drifts toward a small Earth
shot(5.0, 12.0, t => {
  const k = seg(t, 5, 12);
  let s = bg('#06080d') + stars(170, 21) + stars(40, 22);
  const ex = 960, ey = 470;
  s += earth(ex, ey, 74);
  const mx = lerp(230, 560, ease(k * 0.9 + 0.05)), my = lerp(150, 300, ease(k * 0.9 + 0.05));
  s += meteor(mx, my, 34, Math.atan2(150 - 300, 230 - 560), 1, 3, { tail: 8, rock: 5 });
  // faint red cast from meteor on earth's lit limb
  s += `<circle cx="${ex - 40}" cy="${ey - 40}" r="40" fill="${C.red2}" opacity="${0.12 + 0.1 * k}" filter="url(#blur20)"/>`;
  return { svg: g(s, cam(k, 1.0, 1.12, 760, 400, -10, 4)) };
});

// 3. diegetic CRT warning
shot(12.0, 16.0, t => {
  const k = seg(t, 12, 16), lt = t - 12;
  let s = bg('#10141b');
  // room: wall planes + floor
  s += P([[0, 0], [1280, 0], [1280, 520], [0, 540]], '#1a2029') + P([[0, 540], [1280, 520], [1280, 720], [0, 720]], '#120f10');
  s += P([[880, 0], [1280, 0], [1280, 520], [880, 528]], '#161b23');
  // wallpaper seams
  for (let i = 0; i < 6; i++) s += rect(120 + i * 150, 0, 3, 535, '#141920');
  // sideboard
  s += PS([[330, 470], [900, 462], [915, 492], [318, 500]], '#3a2c25') + PS([[318, 500], [915, 492], [915, 640], [318, 650]], '#2d2420') + PS([[318, 500], [915, 492], [915, 505], [318, 513]], '#4b3d3a');
  s += rect(360, 530, 240, 6, '#1e1714') + rect(640, 528, 240, 6, '#1e1714');
  // light cone from the screen (translucent polygon)
  s += P([[470, 250], [760, 250], [1180, 720], [40, 720]], '#7fb0c8', 'opacity="0.07"');
  s += P([[500, 270], [730, 270], [980, 720], [240, 720]], '#9fd0e8', 'opacity="0.06"');
  // CRT body
  s += PS([[420, 150], [820, 142], [846, 160], [846, 470], [410, 474]], '#4a4740') + PS([[820, 142], [880, 170], [880, 452], [846, 470], [846, 160]], '#2e2c28');
  s += PS([[410, 474], [846, 470], [846, 460], [410, 463]], '#5d5a52');
  // screen glow
  const fl = 0.9 + 0.1 * Math.sin(lt * 37) * Math.sin(lt * 11);
  s += `<rect x="440" y="170" width="380" height="280" fill="#7fbfe0" opacity="${0.28 * fl}" filter="url(#blur45)"/>`;
  // screen
  const scr = [[452, 178], [800, 172], [810, 186], [812, 430], [800, 444], [454, 448], [444, 434], [442, 190]];
  let sc = PS(scr, '#13232f');
  sc += rect(450, 186, 360, 46, C.red2);
  sc += text('EMERGENCY ALERT', 630, 198, 22, C.bone2, { anchor: 'middle', seed: 3, weight: 1.6, jitter: 0.05, rotJit: 0.6, sizeJit: 0.02 });
  // meteor icon
  sc += meteor(530, 300, 15, Math.atan2(-50, -70), 0.8, 5, { tail: 4 });
  sc += `<circle cx="590" cy="352" r="24" fill="#3b7aa0"/>` + P([[566, 352], [614, 352], [604, 372], [576, 372]], '#0d1a24', 'opacity="0.6"');
  sc += text('IMPACT IN', 726, 262, 26, C.bone, { anchor: 'middle', seed: 8, weight: 1.6, jitter: 0.05, rotJit: 0.6 });
  sc += text('6 HOURS', 726, 304, 44, C.bone2, { anchor: 'middle', seed: 9, weight: 1.6, jitter: 0.05, rotJit: 0.6 });
  const secs = 59 - Math.floor(lt);
  const blink = (Math.floor(lt * 2) % 2) === 0;
  sc += text(`05:59:${String(secs).padStart(2, '0')}`, 726, 372, 26, blink ? C.amber : '#a07a2a', { anchor: 'middle', seed: 12, weight: 1.5, jitter: 0.04, rotJit: 0.3, sizeJit: 0 });
  sc += rect(452, 408, 352, 22, '#0b141c') + `<g clip-path="url(#tick)">` + text('SHELTER IN PLACE - SHELTER IN PLACE - SHELTER IN PLACE', 800 - lt * 70, 413, 12, C.bone, { seed: 2, weight: 1.6, jitter: 0, rotJit: 0, sizeJit: 0 }) + '</g>';
  s += `<clipPath id="tick"><rect x="456" y="404" width="344" height="30"/></clipPath><g>${sc}</g><rect x="442" y="172" width="370" height="276" fill="url(#scan)"/>`;
  s += P([[452, 178], [800, 172], [700, 230], [470, 260]], '#ffffff', 'opacity="0.05"');
  // antenna
  s += PS([[620, 144], [630, 144], [560, 40], [556, 42]], '#3a3a38') + PS([[640, 144], [650, 144], [740, 50], [736, 47]], '#3a3a38');
  // foreground watcher silhouette (back of head + shoulder) with screen rim light
  const fg = [[60, 720], [70, 600], [130, 560], [190, 548], [200, 500], [190, 440], [222, 392], [270, 378], [318, 398], [338, 446], [330, 502], [318, 540], [372, 560], [430, 610], [450, 720]];
  s += PS(fg, '#0b0a0c');
  s += PS([[318, 398], [338, 446], [330, 502], [324, 500], [330, 446], [312, 402]], '#5d7a8a') + PS([[372, 560], [430, 610], [424, 612], [368, 566]], '#4a6676');
  return { svg: g(s, cam(k, 1.0, 1.1, 640, 320, 6, -4)) };
});

// 4. card
shot(16.0, 18.0, t => ({ svg: card(t, 16, 18, ['NOBODY CAN', 'STOP IT'], { size: 70, fin: 0.3, fout: 0.25, seed: 5 }), bright: 1.1 }));

// 5a. red sky over a city street
function redSky(top = '#3a1210') {
  return rect(-60, -60, W + 120, 300, top) + rect(-60, 200, W + 120, 120, '#561a14') + rect(-60, 300, W + 120, 80, '#7a2618') + rect(-60, 360, W + 120, 120, '#963a1e');
}
shot(18.0, 21.4, t => {
  const k = seg(t, 18, 21.4), lt = t - 18;
  let s = redSky();
  s += meteor(1010, 120, 34 + k * 3, Math.atan2(-60, -120), 1 + 0.2 * k, 7, { tail: 6, rock: 5 });
  const vx = 640, vy = 430;
  // far skyline
  const r = rng(41); let x = -40;
  while (x < 1320) { const w = 40 + r() * 70, h = 60 + r() * 140; s += P([[x, vy], [x, vy - h], [x + w, vy - h], [x + w, vy]], '#2a1416'); x += w - 4; }
  // street + sidewalks
  s += P([[-60, 760], [vx - 30, vy], [vx + 30, vy], [1340, 760]], '#1d1415') + P([[-60, 720], [-60, 560], [vx - 34, vy], [vx - 30, vy], [180, 760]], '#2a1c1b') + P([[1340, 720], [1340, 560], [vx + 34, vy], [vx + 30, vy], [1100, 760]], '#2a1c1b');
  // red sheen on street
  s += P([[vx - 20, vy + 4], [vx + 20, vy + 4], [860, 760], [420, 760]], '#a23729', 'opacity="0.18"');
  // building blocks in 1-point perspective
  const bL = [[-60, -60], [520, 250], [520, vy + 2], [-60, 640]], bR = [[1340, -60], [760, 250], [760, vy + 2], [1340, 640]];
  s += PS(bL, '#1b1214') + PS(bR, '#171012');
  // window grid
  for (let i = 0; i < 9; i++) for (let j = 0; j < 4; j++) {
    const u = i / 9, u2 = (i + 0.55) / 9, lit = r() > 0.82;
    const yy = (u, v) => [lerp(-60, 520, u), lerp(lerp(-60, 250, u), lerp(640, vy, u), v)];
    const v0 = 0.12 + j * 0.2, v1 = v0 + 0.11;
    const col = lit ? '#c8862e' : '#2a1b1c';
    s += P([yy(u, v0), yy(u2, v0), yy(u2, v1), yy(u, v1)], col);
    const zz = (u, v) => [lerp(1340, 760, u), lerp(lerp(-60, 250, u), lerp(640, vy, u), v)];
    s += P([zz(u, v0), zz(u2, v0), zz(u2, v1), zz(u, v1)], r() > 0.85 ? '#c8862e' : '#24171a');
  }
  // abandoned car + street lamp
  s += PS([[700, 520], [880, 512], [900, 560], [690, 568]], '#120c0d') + PS([[730, 514], [760, 488], [840, 486], [862, 512]], '#170f10') + PS([[742, 512], [764, 492], [800, 491], [800, 512]], '#6b3020');
  s += PS([[350, 760], [358, 300], [366, 300], [362, 760]], '#0e0a0b') + PS([[358, 300], [420, 292], [420, 300], [362, 306]], '#0e0a0b');
  // tiny running figures far away
  for (let i = 0; i < 5; i++) { const ph = lt * 9 + i * 1.7; s += figure({ x: 560 + i * 34 + lt * (8 + i * 3), y: 470 + i * 6, s: 0.32 + i * 0.03, ph, col: '#0c0809' }); }
  // smoke drift
  s += P([[0, 360], [300, 330], [520, 370], [200, 400]], '#3a1a17', `opacity="0.5" transform="translate(${f1(lt * 12)} 0)"`);
  return { svg: g(s, cam(k, 1.0, 1.08, 760, 300, -8, 0)) };
});

// 5b. people running (side view, backlit by the red sky)
shot(21.4, 24.2, t => {
  const k = seg(t, 21.4, 24.2), lt = t - 21.4;
  let s = redSky('#43140f');
  s += meteor(260, 110, 22, Math.atan2(-40, -100), 1, 8, { tail: 6 });
  const r = rng(52); let x = -100 - lt * 30;
  while (x < 1400) { const w = 50 + r() * 90, h = 120 + r() * 200; s += P([[x, 470], [x, 470 - h], [x + w * .5, 470 - h - r() * 20], [x + w, 470 - h], [x + w, 470]], '#24100f'); x += w + 4; }
  s += rect(-60, 470, W + 120, 400, '#170e0f') + P([[-60, 470], [1340, 470], [1340, 490], [-60, 486]], '#5a2218', 'opacity="0.6"');
  // runners: hip y, scale, speed
  const R = [{ x0: 80, y: 520, s: 1.6, v: 250, ph: 0, col: '#100a0b', hair: 1 }, { x0: 320, y: 560, s: 2.0, v: 270, ph: 2.1, col: '#0d0809', hood: 0 }, { x0: -180, y: 540, s: 1.8, v: 300, ph: 4.0, col: '#0f090a', hair: 1 }];
  for (const p of R) s += figure({ x: p.x0 + lt * p.v, y: p.y, s: p.s, ph: lt * 11 + p.ph, col: p.col, col2: '#070505', hair: p.hair });
  // child pulled along by second runner
  s += figure({ x: 200 + lt * 270, y: 600, s: 1.1, ph: lt * 13 + 1, col: '#0b0708' });
  // rim light slivers implied by red sky; foreground rubble
  s += PS([[-60, 720], [-60, 640], [120, 610], [260, 660], [330, 720]], '#080506') + PS([[1000, 720], [1080, 650], [1250, 630], [1340, 680], [1340, 720]], '#080506');
  return { svg: g(s, cam(k, 1.0, 1.07, 640, 420, 10, 0)) };
});

// 5c. couple on a rooftop holding each other
shot(24.2, 27.0, t => {
  const k = seg(t, 24.2, 27.0), lt = t - 24.2;
  let s = redSky('#3d1311');
  s += meteor(1120, 90, 26, Math.atan2(-30, -100), 1, 9, { tail: 5 });
  // distant city below
  const r = rng(61); let x = -60;
  while (x < 1340) { const w = 30 + r() * 60, h = 30 + r() * 90; s += P([[x, 520], [x, 520 - h], [x + w, 520 - h], [x + w, 520]], '#2b1314'); if (r() > .6) s += rect(x + w * .3, 520 - h * .6, 4, 5, '#c8862e'); x += w; }
  s += rect(-60, 520, W + 120, 300, '#1c1012');
  // rooftop parapet
  s += PS([[-60, 610], [1340, 600], [1340, 760], [-60, 760]], '#241a1b');
  const hug = ease(seg(lt, 0.3, 1.8));
  // man (left), facing right, looking up at the sky
  let man = '';
  man += PS([[380, 760], [400, 520], [470, 470], [600, 470], [660, 520], [690, 760]], '#262c34') + PS([[380, 760], [400, 520], [470, 470], [500, 480], [470, 600], [470, 760]], '#1b2027');
  man += g(head({ fear: 1, open: 1.2, lit: '#e0a490', irisCol: '#33241b' }), `translate(500 236) rotate(${f1(-10 + hug * 4)} 0 60) scale(2.3)`);
  // woman (right), facing left into his chest, eyes closed, tear
  let wom = '';
  wom += PS([[600, 760], [610, 560], [660, 520], [760, 520], [820, 580], [830, 760]], '#5a3a3c') + PS([[760, 520], [820, 580], [830, 760], [780, 760], [790, 600]], '#46292d');
  wom += g(head({ female: 1, closed: 1, sad: 1, tear: 1, hair: '#3b2418', lit: '#e0a490' }), `translate(${f1(735 - hug * 10)} ${f1(316 + hug * 4)}) scale(-2.05 2.05) rotate(14 0 60)`);
  // his arm around her back + hand on her shoulder blade
  const arm = PS([[560, 560], [700, 600 - hug * 6], [800, 590 - hug * 6], [806, 620], [700, 640], [570, 610]], '#2d343d');
  const hnd = hand(805 - hug * 6, 598 - hug * 6, -0.3, 1.5, C.skin, C.skin2, 0.3);
  // her hand clutching his coat
  const hnd2 = hand(560, 600, 3.6, 1.4, '#c9a08e', C.skin2, 0.6);
  s += g(man + wom + arm + hnd + hnd2, `translate(${f1(-hug * 6)} 0)`);
  // red light cone from the sky (upper right)
  s += P([[1340, -60], [1340, 300], [520, 760], [300, 760]], '#d0602a', 'opacity="0.08"');
  return { svg: g(s, cam(k, 1.0, 1.08, 620, 320, -6, 0)) };
});

// 5d. looter smashes a shop window
function shards(cx, cy, lt, n, seed) {
  const r = rng(seed); let s = '';
  for (let i = 0; i < n; i++) {
    const a = r() * Math.PI * 2, v = 200 + r() * 700, sz = 6 + r() * 22, rot = (r() - .5) * 14;
    const x = cx + (r() - .5) * 260 + Math.cos(a) * v * lt + 300 * lt, y = cy + (r() - .5) * 300 + Math.sin(a) * v * lt * .6 + 900 * lt * lt;
    const p = xf([[0, -sz], [sz * .6, sz * .4], [-sz * .5, sz * .7]], x, y, rot * lt + a);
    s += P(p, r() > .5 ? '#c7dde2' : '#7fa4ae', `opacity="${(0.85 - lt * .3).toFixed(2)}"`);
  }
  return s;
}
shot(27.0, 28.6, t => {
  const k = seg(t, 27.0, 28.6), lt = t - 27.0, hit = 0.55;
  let s = bg('#0f0c0e');
  s += P([[-60, 560], [1340, 560], [1340, 780], [-60, 780]], '#171213');
  // shop front
  s += PS([[300, 60], [1220, 60], [1220, 600], [300, 600]], '#2d2420') + PS([[300, 60], [1220, 60], [1220, 150], [300, 150]], '#4b3d3a');
  s += text('MARKET', 760, 82, 46, C.bone, { anchor: 'middle', seed: 17, weight: 1.6 });
  // interior (warm, the motivated light)
  s += PS([[360, 180], [1160, 180], [1160, 560], [360, 560]], '#a8722e');
  for (let j = 0; j < 3; j++) { s += rect(370, 260 + j * 100, 780, 10, '#5a3a1e'); for (let i = 0; i < 13; i++) s += rect(380 + i * 60, 222 + j * 100, 34, 38, i % 3 ? '#6e4a22' : '#83592a'); }
  s += `<rect x="360" y="180" width="800" height="380" fill="#e0a32a" opacity="0.35" filter="url(#blur45)"/>`;
  // window glass (before) / jagged remains (after)
  if (lt < hit) s += P([[360, 180], [1160, 180], [1160, 560], [360, 560]], '#8fb0b8', 'opacity="0.28"') + P([[420, 180], [520, 180], [420, 400]], '#e6f0f0', 'opacity="0.18"') + P([[900, 560], [1050, 180], [1100, 180], [960, 560]], '#e6f0f0', 'opacity="0.12"');
  else {
    s += P([[360, 180], [1160, 180], [1160, 260], [1040, 230], [880, 270], [720, 220], [560, 250], [440, 210], [360, 240]], '#8fb0b8', 'opacity="0.3"');
    s += P([[360, 560], [1160, 560], [1160, 500], [1000, 530], [800, 490], [620, 540], [460, 500], [360, 520]], '#8fb0b8', 'opacity="0.3"');
    s += shards(760, 380, lt - hit, 46, 13);
  }
  // light spill on pavement (cone)
  s += P([[360, 560], [1160, 560], [1340, 760], [200, 760]], '#e0a32a', 'opacity="0.12"');
  // looter: hooded figure facing right, swinging a crowbar overhead
  const sw = lt < hit ? lerp(-2.4, -2.9, ease(lt / 0.3)) + (lt > 0.3 ? (ease((lt - 0.3) / (hit - 0.3)) * 2.5) : 0) : -0.4 + easeOut((lt - hit) / 0.4) * 0.3;
  const hx = 330, hy = 500, sc = 3.0;
  let L = '';
  L += figure({ x: hx, y: hy, s: sc, ph: 0.4, run: 0.35, col: '#0d0a0c', col2: '#080607', hood: 1, lean: 0.15 });
  // swinging arm + crowbar
  const ua = limb(hx + 30, hy - 190, sw, 110, 30, 24), fa = limb(ua.ex, ua.ey, sw - 0.3, 100, 24, 18);
  L += PS(ua.pts, '#100c0e') + PS(fa.pts, '#100c0e');
  const bar = limb(fa.ex, fa.ey, sw - 0.15, 230, 10, 8);
  L += PS(bar.pts, '#3a3f44') + PS(facetEll(fa.ex, fa.ey, 16, 16, 6), '#120d0f');
  // rim light on the looter from the shop
  L += PS([[hx + 34, hy - 230], [hx + 50, hy - 160], [hx + 44, hy - 40], [hx + 36, hy - 150]], '#c8862e', 'opacity="0.85"') + PS([[hx + 30, hy - 262], [hx + 44, hy - 250], [hx + 42, hy - 226], [hx + 32, hy - 240]], '#c8862e', 'opacity="0.85"');
  s += L;
  const flash = lt > hit ? Math.max(0, 1 - (lt - hit) / 0.12) * 0.5 : 0;
  s += rect(-60, -60, W + 120, H + 120, '#ffffff', `opacity="${flash.toFixed(2)}"`);
  return { svg: g(s, cam(k, 1.02, 1.08, 640, 360, 0, 0)) };
});

// 5e. looter running with goods
shot(28.6, 29.9, t => {
  const k = seg(t, 28.6, 29.9), lt = t - 28.6;
  let s = redSky('#3a1210');
  const r = rng(71); let x = -60 - lt * 60;
  while (x < 1400) { const w = 60 + r() * 120, h = 160 + r() * 220; s += P([[x, 520], [x, 520 - h], [x + w, 520 - h], [x + w, 520]], '#1e0f10'); x += w + 6; }
  s += rect(-60, 520, W + 120, 300, '#120c0d') + P([[-60, 520], [1340, 520], [1340, 540], [-60, 536]], '#6a2a1c', 'opacity="0.5"');
  s += `<circle cx="1000" cy="420" r="160" fill="#c8562a" opacity="0.35" filter="url(#blur45)"/>`;
  s += figure({ x: 380 + lt * 420, y: 560, s: 2.6, ph: lt * 12, col: '#0c090a', col2: '#060405', hood: 1, carry: 1, carryCol: '#5e4a36' });
  // fallen goods
  s += PS(xf([[-14, -10], [14, -10], [14, 10], [-14, 10]], 320 + lt * 300, 600 + lt * 40 + 300 * lt * lt, lt * 5), '#7a6240');
  s += PS([[-60, 720], [-60, 660], [200, 640], [340, 720]], '#070405');
  return { svg: g(s, cam(k, 1.0, 1.06, 640, 400, -12, 0)) };
});

// 5f. hands scavenging tins in a flashlight cone
function tin(x, y, w, h, body, label, txt, seed) {
  let s = PS([[x, y], [x + w, y], [x + w, y + h], [x, y + h]], body);
  s += PS([[x, y + h * .25], [x + w, y + h * .25], [x + w, y + h * .78], [x, y + h * .78]], label);
  s += PS([[x + w * .7, y], [x + w, y], [x + w, y + h], [x + w * .7, y + h]], shade(body, .6), 'opacity="0.7"');
  s += PS(facetEll(x + w / 2, y, w / 2, w * .12, 8), shade(body, 1.3));
  if (txt) s += text(txt, x + w * .42, y + h * .42, h * .16, '#2a1e18', { anchor: 'middle', seed, weight: 1.8, jitter: 0.05 });
  return s;
}
shot(29.9, 31.0, t => {
  const k = seg(t, 29.9, 31.0), lt = t - 29.9;
  let s = bg('#0b0a0d');
  s += PS([[-60, 470], [1340, 470], [1340, 500], [-60, 500]], '#2d2420') + PS([[-60, 500], [1340, 500], [1340, 520], [-60, 520]], '#1a1412');
  s += PS([[-60, 160], [1340, 160], [1340, 180], [-60, 180]], '#2d2420');
  const tins = [[180, 330, 'BEANS', '#8a8f8e', '#a23729'], [330, 330, 'SOUP', '#7e8584', '#c1a35a'], [480, 330, 'BEANS', '#8a8f8e', '#a23729'], [800, 330, 'PEAS', '#7e8584', '#5d7a4a'], [950, 330, 'SOUP', '#8a8f8e', '#c1a35a']];
  tins.forEach(([x, y, l, b, lab], i) => { s += tin(x, y, 110, 140, b, lab, l, 40 + i); });
  // grabbed tin + hand pulling it out
  const pull = ease(seg(lt, 0.1, 0.8));
  const gx = 640 - pull * 60, gy = 330 + pull * 120;
  s += tin(gx, gy, 110, 140, '#8a8f8e', '#a23729', 'BEANS', 50);
  s += hand(gx - 10, gy + 70, 0.15, 3.0, '#a98472', C.skin2, 0.7);
  s += PS([[gx - 50, gy + 50], [gx - 40, gy + 100], [-60, 760], [-60, 560]], '#20262e');
  // second hand already holding a bag
  s += PS([[860, 760], [900, 560], [1120, 540], [1180, 760]], '#3a3530') + hand(940, 590, -2.6, 2.4, '#a98472', C.skin2, 0.8);
  // flashlight cone (from upper left)
  s += P([[-60, -60], [120, -60], [1100, 760], [300, 760]], '#f3e2b0', 'opacity="0.13"');
  s += P([[-60, -60], [60, -60], [800, 760], [420, 760]], '#f3e2b0', 'opacity="0.08"');
  // dark falloff outside the cone
  s += P([[120, -60], [1340, -60], [1340, 760], [1100, 760]], '#000', 'opacity="0.45"');
  return { svg: g(s, cam(k, 1.0, 1.06, 600, 400, 0, 0)), vig: 'heavy' };
});

// 5g. terrified face close-up, red light, meteor reflected in the eye
shot(31.0, 32.0, t => {
  const k = seg(t, 31.0, 32.0);
  let s = bg('#1a0b0b') + rect(-60, -60, 700, 900, '#250d0c');
  s += `<circle cx="1100" cy="200" r="260" fill="#b3261e" opacity="0.35" filter="url(#blur45)"/>`;
  s += g(PS([[-60, 140], [20, 120], [60, 160], [70, 300], [-60, 320]], '#3a2a28') + faceFront({ hair: '#1e1512', skin: '#c79b8a', skin2: '#8a5f50', lit: '#f0a080', reflect: C.amber, scream: ease(seg(t, 31.0, 31.5)) }), 'translate(690 96) scale(4.5) rotate(-6 0 60)');
  // red rim cone
  s += P([[1340, -60], [1340, 760], [900, 760]], '#b3261e', 'opacity="0.10"');
  return { svg: g(s, cam(k, 1.0, 1.1, 760, 340, 0, 0)) };
});

// 6. card
shot(32.0, 34.0, t => ({ svg: card(t, 32, 34, ['HOW WILL YOU', 'SPEND THE END?'], { size: 66, fin: 0.3, fout: 0.3, seed: 9 }), bright: 1.1 }));

// 7. the meteor fills the sky over silhouettes. Hold. Silence.
shot(34.0, 39.0, t => {
  const k = seg(t, 34, 39);
  let s = bg('#1d0b0a') + rect(-60, 250, W + 120, 300, '#2c100d') + rect(-60, 430, W + 120, 200, '#4a1a12');
  const R = lerp(230, 300, k), mx = 700, my = lerp(170, 190, k);
  s += `<circle cx="${mx}" cy="${my}" r="${R * 2.1}" fill="#b3261e" opacity="0.45" filter="url(#blur45)"/>`;
  s += `<circle cx="${mx}" cy="${my}" r="${R * 1.35}" fill="#e0a32a" opacity="0.35" filter="url(#blur45)"/>`;
  // burning rim facets (flat tones), then the rock
  const n = 18, rim = facetEll(mx, my, R * 1.12, R * 1.1, n, 0.2, 0.12, 31), body = facetEll(mx, my, R, R * 0.97, n, 0.25, 0.1, 32);
  s += PS(rim, '#d0602a') + PS(facetEll(mx, my, R * 1.05, R * 1.03, n, 0.1, 0.08, 33), '#f0b850');
  s += rock(mx, my, R * 1.0, 9, 36, 0.2);

  // ridge / rooftop ground
  s += PS([[-60, 560], [300, 540], [700, 556], [1000, 546], [1340, 562], [1340, 780], [-60, 780]], '#0c0708');
  // long flat cast shadows toward camera
  const fam = [[560, 560, 1.35, 1], [650, 560, 1.25, 0], [610, 566, 0.75, 2]];
  for (const [x, y, sc] of fam) s += P([[x - 14 * sc, y], [x + 14 * sc, y], [x + 120 * sc, 780], [x - 80 * sc, 780]], '#000', 'opacity="0.55"');
  // family standing, backs to camera, holding hands
  const person = (x, y, sc, kind) => {
    let p = PS([[x - 15 * sc, y], [x - 4 * sc, y], [x - 3 * sc, y - 60 * sc], [x - 16 * sc, y - 60 * sc]], '#060405') + PS([[x + 4 * sc, y], [x + 15 * sc, y], [x + 16 * sc, y - 60 * sc], [x + 3 * sc, y - 60 * sc]], '#060405');
    p += PS([[x - 22 * sc, y - 58 * sc], [x + 22 * sc, y - 58 * sc], [x + 24 * sc, y - 120 * sc], [x + 14 * sc, y - 130 * sc], [x - 14 * sc, y - 130 * sc], [x - 24 * sc, y - 120 * sc]], '#080506');
    p += PS(facetEll(x, y - 146 * sc, 13 * sc, 15 * sc, 7, 0.3), '#080506');
    if (kind === 0) p += PS([[x - 14 * sc, y - 150 * sc], [x + 14 * sc, y - 150 * sc], [x + 18 * sc, y - 108 * sc], [x - 18 * sc, y - 108 * sc]], '#080506');
    // rim light from the meteor (top edge)
    p += PS([[x - 10 * sc, y - 160 * sc], [x + 10 * sc, y - 160 * sc], [x + 6 * sc, y - 156 * sc], [x - 6 * sc, y - 156 * sc]], '#c8562a');
    p += PS([[x - 22 * sc, y - 121 * sc], [x - 12 * sc, y - 130 * sc], [x + 12 * sc, y - 130 * sc], [x + 22 * sc, y - 121 * sc], [x + 12 * sc, y - 126 * sc], [x - 12 * sc, y - 126 * sc]], '#8a3a22');
    return p;
  };
  s += person(560, 560, 1.35, 1) + person(650, 560, 1.25, 0) + person(606, 566, 0.75, 2);
  // joined hands (arms)
  s += PS([[586, 430], [596, 432], [600, 495], [592, 495]], '#080506') + PS([[620, 460], [628, 458], [622, 498], [614, 498]], '#080506') + PS([[623, 455], [630, 452], [626, 488], [620, 488]], '#080506');
  // light cone from the meteor onto them
  s += P([[mx - 120, my + R], [mx + 120, my + R], [900, 760], [300, 760]], '#e0a32a', 'opacity="0.06"');
  return { svg: g(s, cam(k, 1.0, 1.1, 640, 380, 0, -6)) };
});

// 8. IMPACT: flash, shockwave, the only big shake; then cut to black and silence
shot(39.0, 42.0, t => {
  const lt = t - 39.0;
  if (lt >= 1.75) return { svg: bg('#000'), grain: 0.12, specks: 0.15, vigOp: 0 };
  const k = lt / 1.75;
  const amp = 26 * Math.exp(-lt * 2.2) * (lt > 0.05 ? 1 : 0);
  const shx = amp * Math.sin(lt * 71) * Math.cos(lt * 23), shy = amp * 0.7 * Math.sin(lt * 53 + 1);
  let s = rect(-80, -80, W + 160, H + 160, '#5a2414') + rect(-80, 200, W + 160, 300, '#8a3a1c');
  // blinding dome at the horizon
  const dome = easeOut(lt / 1.4);
  s += `<ellipse cx="660" cy="470" rx="${f1(120 + dome * 900)}" ry="${f1(80 + dome * 420)}" fill="#f3d48a" opacity="0.8" filter="url(#blur45)"/>`;
  s += P(facetEll(660, 470, 60 + dome * 600, 40 + dome * 330, 14, 0, 0.05, 2).filter(p => p[1] <= 471), '#fff2d0') ;
  s += P(facetEll(660, 470, 40 + dome * 380, 30 + dome * 220, 12, 0, 0.05, 3).filter(p => p[1] <= 471), '#ffffff');
  // shockwave ring sweeping toward camera (flat band)
  const sw = easeOut((lt - 0.1) / 1.4);
  if (sw > 0) { const rx = 100 + sw * 1300, ry = 20 + sw * 330; s += `<ellipse cx="660" cy="480" rx="${f1(rx)}" ry="${f1(ry)}" fill="none" stroke="#f6e6c0" stroke-width="${f1(10 + sw * 50)}" opacity="${(0.9 - sw * 0.6).toFixed(2)}"/>`; }
  // city silhouettes being blown back
  const r = rng(91); let x = -80;
  while (x < 1360) {
    const w = 40 + r() * 80, h = 80 + r() * 200, dist = Math.abs(x + w / 2 - 660) / 700;
    const hitT = 0.1 + dist * 1.0, tilt = lt > hitT ? easeOut((lt - hitT) / 0.6) * 0.25 * Math.sign(x + w / 2 - 660) : 0;
    s += g(P([[0, 0], [0, -h], [w, -h], [w, 0]], '#120808'), `translate(${f1(x)} 520) rotate(${f1(tilt * 57)} ${f1(w / 2)} 0)`);
    x += w + 2;
  }
  s += rect(-80, 518, W + 160, 300, '#0d0606');
  // debris
  const dr = rng(93);
  for (let i = 0; i < 60; i++) { const a = -Math.PI * dr(), v = 300 + dr() * 900, tt = Math.max(0, lt - 0.15 - dr() * .3); const px = 660 + Math.cos(a) * v * tt * 1.4, py = 470 + Math.sin(a) * v * tt * .6 + 200 * tt * tt; if (tt > 0) s += P(xf([[0, -6], [5, 4], [-5, 4]], px, py, tt * 9 + i, 1 + dr() * 1.5, 1 + dr() * 1.5), '#1a0d0a'); }
  const flash = lt < 0.12 ? 1 : Math.max(0, 1 - (lt - 0.12) / 0.6);
  s += rect(-80, -80, W + 160, H + 160, '#ffffff', `opacity="${flash.toFixed(3)}"`);
  return { svg: g(s, `translate(${f1(shx)} ${f1(shy)}) ` + cam(k, 1.04, 1.12, 660, 470)), grain: 0.4 };
});

// 9. THE WORLD DIDN'T END / IT CHANGED
shot(42.0, 45.0, t => {
  if (t < 43.55) return { svg: card(t, 42.0, 43.55, ["THE WORLD", "DIDN'T END"], { size: 64, fin: 0.35, fout: 0.25, seed: 13 }), bright: 1.1 };
  return { svg: card(t, 43.55, 45.0, ['IT CHANGED'], { size: 92, fin: 0.12, fout: 0.25, seed: 17, weight: 1.45 }), bright: 1.1 };
});

// 10. aftermath: crater, ash, spores; then macro hints (dissolves)
function ash(lt, n, seed, col = '#8f8a84', fall = 40) {
  const r = rng(seed); let s = '';
  for (let i = 0; i < n; i++) { const x0 = r() * 1400 - 60, y0 = r() * 800 - 60, v = fall * (0.5 + r()), sz = 1.2 + r() * 3; const x = x0 + Math.sin(lt * (0.6 + r()) + i) * 14, y = ((y0 + v * lt) % 820) - 50; s += P(xf([[0, -sz], [sz, 0], [0, sz * .8], [-sz * .8, 0]], x, y, i), col, `opacity="${(0.35 + r() * .5).toFixed(2)}"`); }
  return s;
}
function spores(lt, n, seed, cx, cy, spread) {
  const r = rng(seed); let s = '';
  for (let i = 0; i < n; i++) { const x = cx + (r() - .5) * spread + Math.sin(lt * 0.8 + i) * 10, y = cy - ((r() * 300 + lt * (20 + r() * 25)) % 340), rr = 2 + r() * 3.5; s += `<circle cx="${f1(x)}" cy="${f1(y)}" r="${f1(rr)}" fill="${C.amber}" opacity="${(0.5 + 0.5 * Math.sin(lt * 3 + i)).toFixed(2)}"/>`; }
  return `<g filter="url(#glow)">${s}</g>`;
}
shot(45.0, 46.9, t => {
  const k = seg(t, 45, 46.9), lt = t - 45;
  let s = bg('#2a2726') + rect(-60, 160, W + 120, 200, '#34302d') + rect(-60, 300, W + 120, 120, '#3d3732');
  // broken skyline remains
  const r = rng(101); let x = -60;
  while (x < 1340) { const w = 40 + r() * 80, h = 20 + r() * 80; s += P([[x, 400], [x, 400 - h], [x + w * .4, 400 - h * .7], [x + w, 400 - h * (r())], [x + w, 400]], '#25211f'); x += w + 30; }
  s += PS([[-60, 400], [1340, 392], [1340, 780], [-60, 780]], '#2a2522');
  // crater: rim, bowl, glowing fissures
  s += PS(facetEll(640, 520, 520, 120, 16, 0, 0.06, 5), '#3a332e') + PS(facetEll(640, 530, 430, 90, 14, 0, 0.06, 6), '#16110f');
  s += PS([[260, 520], [640, 470], [1020, 520], [640, 500]], '#221a17');
  s += `<ellipse cx="640" cy="540" rx="260" ry="50" fill="#e0a32a" opacity="${(0.25 + 0.08 * Math.sin(lt * 2)).toFixed(2)}" filter="url(#blur20)"/>`;
  s += `<g filter="url(#glow)">` + P([[420, 540], [560, 548], [640, 530], [700, 552], [860, 536], [700, 558], [620, 545], [520, 556]], C.amber) + P([[600, 560], [660, 540], [690, 575], [650, 562]], '#f0c060') + `</g>`;
  s += PS([[600, 545], [640, 505], [690, 520], [700, 550], [650, 560]], '#2b1d18') + PS([[640, 505], [690, 520], [670, 530]], '#5a3a2c');
  s += spores(lt, 24, 7, 640, 540, 700);
  s += ash(lt, 140, 8);
  // dim light shaft through the ash
  s += P([[200, -60], [420, -60], [800, 560], [520, 560]], '#c9c0b0', 'opacity="0.05"');
  return { svg: g(s, cam(k, 1.0, 1.08, 640, 480, 0, 0)) };
});
// macro: traced detail panels
function macro(name, t, a, b, frame, o = {}) {
  const k = seg(t, a, b), lt = t - a;
  const M = CREATURES[name];
  const [fx, fy, fw, fh] = frame; // region of the trace to fill the screen
  const sc = Math.max(W / fw, H / fh);
  let inner = creature(name, (cx, cy, gl) => gl ? 'glow' : 'body', o.glowTr ? { glow: o.glowTr(lt) } : null, { order: ['body', 'glow'], darken: o.darken ?? 0.85 });
  if (o.extra) inner += o.extra(lt);
  let s = bg('#0d0c0d') + g(inner, `translate(${f1(W / 2)} ${f1(H / 2)}) scale(${sc.toFixed(3)}) translate(${f1(-(fx + fw / 2))} ${f1(-(fy + fh / 2))})`);
  if (o.glowFx) s += o.glowFx(lt);
  s += ash(lt, 50, 200 + a * 10 | 0, '#9a948c', 30);
  return g(s, cam(k, 1.02, 1.12, 640, 360, o.dx || 0, o.dy || 0));
}
const MAC = [
  [46.9, 47.8, t => macro('m_crystal', t, 46.9, 47.8, [100, 40, 700, 440], { dx: -10 })],
  [47.8, 48.7, t => macro('m_fungus', t, 47.8, 48.7, [40, 60, 650, 460], { dx: 8 })],
  [48.7, 49.55, t => macro('m_abdomen', t, 48.7, 49.55, [60, 80, 640, 480], {
    darken: 0.9, glowFx: lt => `<circle cx="640" cy="330" r="300" fill="#e0a32a" opacity="${(0.12 + 0.12 * Math.sin(lt * 7)).toFixed(2)}" filter="url(#blur45)"/>`
  })],
  [49.55, 50.0, t => macro('m_antler', t, 49.55, 50.0, [330, 0, 380, 214], {
    extra: lt => { const L = easeOut(lt / 0.4); return `<g filter="url(#glow)"><polyline points="${[[700, 40], [640, 70], [590, 64], [540, 96], [470, 110]].slice(0, 2 + Math.floor(L * 3)).map(p => p.join(',')).join(' ')}" fill="none" stroke="#e0a32a" stroke-width="3"/></g>`; }
  })],
];
shot(46.9, 50.0, t => {
  // short dissolves (0.2 s) between macro hints
  let s = '';
  for (let i = 0; i < MAC.length; i++) {
    const [a, b, fn] = MAC[i];
    if (t >= a - 0.2 && t < b) {
      const op = i === 0 ? 1 : clamp((t - (a - 0.2)) / 0.2);
      s += `<g opacity="${op.toFixed(3)}">${fn(Math.max(t, a - 0.2))}</g>`;
    }
  }
  return { svg: s, vig: 'heavy' };
});

// 11. creature cameos: reveal ladder with habitats
//   silhouette + eyes (Glassback, highway) -> medium (Mother, forest edge) -> close (Widow, warehouse beams)
//   -> full body then beside a survivor (Stag, overgrown street)
function lum(hex) { const n = parseInt(hex.slice(1), 16); return 0.3 * (n >> 16) + 0.59 * ((n >> 8) & 255) + 0.11 * (n & 255); }
// draw a rotated puppet part plus in-between copies so the wedge opened at the joint stays filled
function swing(svg, angFn, steps = 3) { let s = ''; for (let i = 1; i <= steps; i++) s += `<g transform="${angFn(i / steps)}">${svg}</g>`; return s; }

// 11a. Glassback: silhouette on a rubble highway; only the eyes lit. Head/neck: 2deg dip, then 15deg up over 1.2 s
shot(50.0, 53.0, t => {
  const k = seg(t, 50, 53), lt = t - 50;
  let s = bg('#151a22') + rect(-60, 180, W + 120, 200, '#1b222c') + rect(-60, 300, W + 120, 120, '#222a33');
  // distant burning glow on the horizon (the motivated light, behind: rim + silhouette)
  s += `<ellipse cx="900" cy="380" rx="420" ry="120" fill="#a0401e" opacity="0.28" filter="url(#blur45)"/>`;
  // ruined skyline
  const r = rng(311); let x = -60;
  while (x < 1340) { const w = 50 + r() * 90, h = 40 + r() * 120; s += P([[x, 400], [x, 400 - h], [x + w * .5, 400 - h * (0.6 + r() * .5)], [x + w, 400 - h * .8], [x + w, 400]], '#161b22'); x += w + 10; }
  // highway deck in perspective, broken edge, lane marks
  s += PS([[-60, 470], [1340, 450], [1340, 780], [-60, 780]], '#1f2329');
  s += PS([[-60, 470], [1340, 450], [1340, 462], [-60, 484]], '#2c323a');
  for (let i = 0; i < 9; i++) { const u = i / 9; s += P([[lerp(-40, 1300, u), lerp(612, 596, u)], [lerp(-40, 1300, u) + 70, lerp(612, 596, u) - 1], [lerp(-40, 1300, u) + 70, lerp(612, 596, u) + 5], [lerp(-40, 1300, u), lerp(612, 596, u) + 6]], '#4a4d4f', 'opacity="0.6"'); }
  // cracked slabs + guard rail + overturned car
  s += PS([[820, 520], [1010, 500], [1060, 560], [860, 590]], '#262b31') + PS([[860, 590], [1060, 560], [1066, 572], [864, 600]], '#15181c');
  for (let i = 0; i < 14; i++) s += rect(-40 + i * 100, 420 + i * -1.4, 6, 50, '#191d23');
  s += PS([[-60, 418], [1340, 400], [1340, 410], [-60, 428]], '#2a3038');
  s += PS([[60, 560], [250, 548], [262, 600], [52, 610]], '#101215') + PS([[90, 548], [120, 520], [210, 516], [230, 546]], '#0c0e10');
  // creature: near-black silhouette with a faint warm rim on its crystal plates
  const dip = Math.sin(Math.PI * seg(lt, 0.35, 0.75)) * 2;
  const up = ease(seg(lt, 0.75, 1.95)) * 15;
  const ang = up - dip;  // +ve rotates the left-facing head upward
  const headFn = (cx, cy) => (cx < 430 && cy < 345) ? 'head' : 'body';
  const dark = creatureParts('glassback', headFn, { darken: 0.13, key: 'gbsil' });
  const rimFn = (cx, cy, gl, fill) => lum(fill) > 120 ? headFn(cx, cy) : null;
  const rim = creatureParts('glassback', rimFn, { darken: 0.42, key: 'gbrim' });
  const piv = '440 255';
  let cr = dark._base + dark.body + `<g opacity="0.55">${rim.body || ''}</g>`;
  cr += swing(dark.head, f => `rotate(${f1(ang * f)} ${piv})`);
  cr += `<g transform="rotate(${f1(ang)} ${piv})" opacity="0.55">${rim.head || ''}</g>`;
  const eyeOp = ease(seg(lt, 0.15, 0.6));
  cr += `<g transform="rotate(${f1(ang)} ${piv})"><circle cx="136" cy="216" r="24" fill="#e0a32a" opacity="${(0.75 * eyeOp).toFixed(2)}" filter="url(#blur8)"/><polygon points="126,214 136,208 147,214 136,220" fill="#ffd27a" opacity="${eyeOp.toFixed(2)}"/></g>`;
  s += g(cr, `translate(330 330) scale(0.56)`);
  // haze in front + foreground rubble
  s += rect(-60, 430, W + 120, 120, '#2a3038', 'opacity="0.15"');
  s += PS([[-60, 780], [-60, 660], [140, 630], [300, 676], [420, 780]], '#07080a') + PS([[980, 780], [1060, 680], [1200, 650], [1340, 670], [1340, 780]], '#07080a');
  s += ash(lt, 50, 301, '#6a6c70', 25);
  return { svg: g(s, cam(k, 1.0, 1.08, 520, 470, 4, 0)) };
});

// 11b. Weeping Mother: medium at a forest tree line; jaw splits ~35deg
shot(53.0, 56.0, t => {
  const k = seg(t, 53, 56), lt = t - 53;
  let s = bg('#14131a') + rect(-60, 250, W + 120, 400, '#1a1820');
  // forest interior (dark mass) and the tree line edge
  s += PS([[-60, 140], [160, 110], [330, 150], [520, 100], [760, 130], [980, 90], [1340, 130], [1340, 600], [-60, 600]], '#0e0d12');
  const r = rng(401);
  for (let i = 0; i < 16; i++) { const x = -40 + i * 88 + (r() - .5) * 50, w = 12 + r() * 26; s += PS([[x, 60], [x + w, 60], [x + w * 1.25, 610], [x - w * .25, 610]], i % 2 ? '#1d1a21' : '#17151b'); }
  // clearing / ground with long grass wedges
  s += PS([[-60, 600], [1340, 585], [1340, 780], [-60, 780]], '#1b1a17');
  for (let i = 0; i < 40; i++) { const x = r() * 1400 - 60, h = 18 + r() * 40; s += P([[x, 640 + r() * 120], [x + 4, 640 - h + r() * 120], [x + 9, 640 + r() * 120]], '#24221c'); }
  // moonlight cone from the upper left
  s += P([[60, -60], [380, -60], [980, 660], [440, 660]], '#c0bccc', 'opacity="0.075"');
  const split = ease(seg(lt, 0.55, 1.55));
  const jaw = (cx, cy) => (cx > 110 && cx < 268 && cy > 230 && cy < 330) ? (cx < 192 ? 'jawA' : 'jawB') : 'body';
  const pr = creatureParts('mother', jaw, { darken: 0.95, key: 'wm2' });
  const piv = '262 200';
  const cav = P([[150, 228], [240, 212], [262, 198], [258, 300], [200, 340], [150, 310]], '#0e0405', `opacity="${(0.3 + 0.7 * split).toFixed(2)}"`)
    + P([[170, 250], [235, 232], [248, 290], [205, 315]], '#1c0807', `opacity="${split.toFixed(2)}"`);
  let m = cav + pr._base + pr.body;
  m += `<g transform="rotate(${f1(-20 * split)} ${piv})">${pr.jawB || ''}</g>`;
  m += `<g transform="rotate(${f1(-35 * split)} ${piv}) translate(${f1(-6 * split)} ${f1(4 * split)})">${pr.jawA || ''}</g>`;
  m += `<circle cx="215" cy="140" r="8" fill="#e8d8a0" opacity="0.6" filter="url(#blur8)"/>`;
  s += P([[300, 650], [1020, 640], [1200, 700], [240, 708]], '#000', 'opacity="0.45"');
  s += g(m, `translate(340 0) scale(0.84)`);
  // foreground trunk overlapping frame right (depth)
  s += PS([[1130, -60], [1200, -60], [1230, 780], [1110, 780]], '#08080b') + PS([[-60, 700], [140, 660], [260, 780], [-60, 780]], '#0a090c');
  s += ash(lt, 40, 402, '#7a7470', 22);
  return { svg: g(s, cam(k, 1.0, 1.1, 560, 260, -6, 0)) };
});

// 11c. Lantern Widow: close, hanging from warehouse beams on a web line; 3deg sway + abdomen pulse
shot(56.0, 59.0, t => {
  const k = seg(t, 56, 59), lt = t - 56;
  const pulse = 0.5 + 0.5 * Math.sin(lt * 2.6 - 1.4);
  const sway = 3 * Math.sin(lt * 2.0 - 0.6);
  let s = bg('#100d0b') + rect(-60, 200, W + 120, 600, '#16120f');
  // far roof trusses
  for (let i = 0; i < 6; i++) { const x = i * 260 - 100; s += PS([[x, 60], [x + 260, 60], [x + 130, 200]], '#1b1713', 'opacity="0.8"') + PS([[x + 126, 60], [x + 134, 60], [x + 134, 200], [x + 126, 200]], '#1e1915'); }
  // abdomen light filling the space
  s += `<circle cx="640" cy="470" r="${f1(430 + 40 * pulse)}" fill="#e0a32a" opacity="${(0.15 + 0.12 * pulse).toFixed(2)}" filter="url(#blur45)"/>`;
  // the spider (trace origin 950x690; web attaches at trace x~560,y0)
  const pr = creatureParts('widow_hang', (cx, cy, gl) => gl ? 'glow' : 'body', { key: 'lwh', darken: 1.05 });
  const sc = 0.92, ax = 560;
  const halo = `<ellipse cx="560" cy="460" rx="190" ry="220" fill="#f0c050" opacity="${(0.25 + 0.3 * pulse).toFixed(2)}" filter="url(#blur20)"/>`;
  const glow = `<g opacity="${(0.6 + 0.4 * pulse).toFixed(2)}" filter="url(#glow)">${pr.glow || ''}</g>`;
  const core = `<ellipse cx="560" cy="430" rx="70" ry="80" fill="#ffe08a" opacity="${(0.2 + 0.35 * pulse).toFixed(2)}" filter="url(#blur20)"/>`;
  const web = PS([[557, -400], [563, -400], [563, 40], [557, 40]], '#d8d0bc', 'opacity="0.7"');
  const spider = web + halo + pr._base + pr.body + glow + core;
  s += g(spider, `translate(${f1(640 - ax * sc)} 70) scale(${sc}) rotate(${f1(sway)} ${ax} -120)`);
  // steel I-beam the legs grip, across the top of the frame + web sheets
  s += PS([[-60, 40], [1340, 30], [1340, 84], [-60, 94]], '#2a2420') + PS([[-60, 84], [1340, 74], [1340, 92], [-60, 102]], '#151110') + PS([[-60, 30], [1340, 20], [1340, 36], [-60, 46]], '#3a3029');
  s += P([[330, 96], [520, 96], [440, 170]], '#d8d0bc', 'opacity="0.10"') + P([[760, 92], [960, 92], [840, 180]], '#d8d0bc', 'opacity="0.10"');
  // amber cone down onto the floor
  s += P([[560, 640], [720, 640], [1080, 780], [200, 780]], '#e0a32a', `opacity="${(0.06 + 0.05 * pulse).toFixed(2)}"`);
  s += ash(lt, 40, 501, '#a08a60', 15);
  return { svg: g(s, cam(k, 1.0, 1.08, 640, 300, 0, 0)), vig: 'heavy' };
});

// 11d. Hollow Stag: full body (reverse-jointed legs) in an overgrown street, then right beside a survivor's head; head turns 20deg
function stagPuppet(turn, dark = 0.95) {
  const hp = (cx, cy) => (cy < 225 || (cx < 330 && cy < 470 && cx > 120)) ? 'head' : 'body';
  const pr = creatureParts('stag', hp, { darken: dark, key: 'hs2' + dark });
  // 20deg turn toward camera: rotation + foreshortening of the snout about the neck
  const tr = f => `translate(300 420) rotate(${f1(-12 * turn * f)}) scale(${(1 - 0.16 * turn * f).toFixed(3)} 1) translate(-300 -420)`;
  const rib = `<ellipse cx="300" cy="590" rx="80" ry="70" fill="#e0a32a" opacity="0.4" filter="url(#blur20)"/>`;
  const eye = `<g transform="${tr(1)}"><circle cx="223" cy="312" r="${f1(12 + 8 * turn)}" fill="#e0a32a" opacity="${(0.55 + 0.4 * turn).toFixed(2)}" filter="url(#blur8)"/><circle cx="223" cy="312" r="4" fill="#ffd27a"/></g>`;
  return rib + pr._base + pr.body + swing(pr.head, tr, 1) + eye;
}
function overgrownStreet(r) {
  let s = bg('#0f1414') + rect(-60, 250, W + 120, 400, '#141a19');
  let x = -60;
  while (x < 1340) { const w = 90 + r() * 140, h = 220 + r() * 220; s += P([[x, 560], [x, 560 - h], [x + w, 560 - h], [x + w, 560]], '#151b1a'); for (let j = 0; j < 4; j++) s += rect(x + 14 + j * (w - 30) / 4, 560 - h + 30, 12, 18, '#0e1212'); s += P([[x, 560 - h], [x + w * .4, 560 - h], [x + w * .2, 560 - h + 120 + r() * 100]], '#1f2a1e'); x += w + 8; }
  s += PS([[-60, 560], [1340, 552], [1340, 780], [-60, 780]], '#1a1e18');
  for (let i = 0; i < 70; i++) { const gx = r() * 1400 - 60, gy = 560 + r() * 220, h = 14 + r() * 36; s += P([[gx, gy], [gx + 3, gy - h], [gx + 8, gy]], r() > .5 ? '#253021' : '#1e271b'); }
  return s;
}
shot(59.0, 62.0, t => {
  const lt = t - 59;
  if (lt < 0.85) { // full body
    const k = lt / 0.85, r = rng(611);
    let s = overgrownStreet(r);
    s += P([[880, -60], [1080, -60], [760, 700], [420, 700]], '#a0b0b8', 'opacity="0.05"');
    s += PS([[820, 610], [1040, 600], [1060, 650], [800, 660]], '#0d1010') + P([[840, 600], [880, 570], [990, 566], [1020, 598]], '#101414') + P([[850, 600], [860, 560], [900, 640]], '#24301f');
    s += P([[420, 700], [700, 696], [760, 712], [400, 716]], '#000', 'opacity="0.4"');
    s += g(stagPuppet(0), `translate(370 60) scale(0.68)`);
    // survivor, small, crouched behind the car (foreground)
    s += PS([[930, 600], [960, 560], [990, 556], [1000, 600]], '#070909') + PS(facetEll(978, 545, 12, 14, 6), '#070909');
    return { svg: g(s, cam(k, 1.0, 1.03, 560, 400)) };
  }
  // close: survivor's head in the foreground, the stag's skull right behind it
  const k = seg(t, 59.85, 62.0), lt2 = t - 59.85, r = rng(612);
  let s = overgrownStreet(r);
  s += P([[900, -60], [1100, -60], [700, 760], [300, 760]], '#a0b0b8', 'opacity="0.06"');
  const turn = ease(seg(lt2, 0.35, 1.45));
  s += g(stagPuppet(turn), `translate(560 -210) scale(1.55)`);
  // survivor (left foreground), facing away from the stag, eyes wide, frozen
  const sv = head({ fear: 1, open: 0.4, hair: '#1d1612', skin: '#a88272', skin2: '#6e5244', lit: '#c9a898', irisCol: '#2a1e18' });
  s += g(PS([[-40, 120], [60, 110], [80, 200], [-60, 220]], '#1d2226') + sv, `translate(330 300) scale(-3.4 3.4)`);
  s += PS([[-60, 780], [-60, 640], [80, 600], [300, 610], [420, 700], [460, 780]], '#121618');
  return { svg: g(s, cam(k, 1.0, 1.1, 560, 330, -8, 0)) };
});

// 12. title
shot(62.0, DUR, t => {
  const lt = t - 62, k = seg(t, 62, DUR);
  let s = bg('#0e1015') + rect(0, 0, W, H, '#161a21', 'opacity="0.6"');
  const sl = easeOut(seg(lt, 0.05, 0.3));
  // red slash: parallelogram wiping in from the left
  const x0 = 180, x1 = lerp(180, 1110, sl);
  s += P([[x0, 418], [x1, 384 - (x1 - x0) * 0.0], [x1 + 18, 362], [x0 + 18, 396]].map(([x, y], i) => [x, y - (x - x0) * 0.06]), C.red2);
  const op = ease(seg(lt, 0.15, 0.45));
  const settle = 1 + 0.04 * (1 - easeOut(seg(lt, 0.15, 1.0)));
  s += g(text('AFTERFALL', 640, 250, 130, C.bone2, { anchor: 'middle', seed: 77, weight: 1.55, jitter: 0.1, rotJit: 1.6 }), `translate(640 315) scale(${settle.toFixed(4)}) translate(-640 -315)`, `opacity="${op.toFixed(3)}"`);
  // little slash marks (the channel's logo accents)
  s += g(P([[1110, 270], [1126, 270], [1106, 320], [1090, 320]], C.red2) + P([[1136, 270], [1152, 270], [1132, 320], [1116, 320]], C.red2), '', `opacity="${op.toFixed(3)}"`);
  const op2 = ease(seg(lt, 1.3, 2.0));
  s += text('SURVIVAL WAS ONLY THE BEGINNING', 640, 470, 30, C.bone, { anchor: 'middle', seed: 88, weight: 1.5, spacing: 3.0, rotJit: 1.2 }).replace('<g ', `<g opacity="${op2.toFixed(3)}" `);
  return { svg: g(s, cam(k, 1.0, 1.05, 640, 360)), bright: 1.12, fade: lt > 4.75 ? clamp((lt - 4.75) / 0.25) * 0.0 : 0 };
});

function renderScene(t) {
  for (const sh of SHOTS) if (t >= sh.a && t < sh.b) { const r = sh.fn(t); return typeof r === 'string' ? { svg: r } : r; }
  return { svg: bg('#000') };
}

// WESLEY: the narrator. ~31, short dark hair, stubble, worn brown canvas work jacket.
// Rigged flat-polygon puppet in the VELLUM style: a transform hierarchy (hip -> torso -> neck -> head,
// shoulder -> elbow -> wrist via two-bone IK, hip -> knee -> ankle), base + hard-shadow facet + lit sliver.
// Units: head = 100 tall. Local origin = hip; +x = the way he faces (right); +y = down.
'use strict';

// palette for a lighting state. warm: lit by sodium lamp (0..1); day: pale daylight; dark: blackout silhouette;
// rim: colour of a rim light from the front (window / headlights), rimK its strength
function wesPal(o = {}) {
  const warm = o.warm ?? 1, day = o.day ?? 0, dark = o.dark ?? 0;
  const base = (c) => {
    let x = mixc(shade(c, 0.42), c, warm);
    x = mixc(x, mixc(c, '#8a98a6', 0.25), day);
    return mixc(x, '#0b0e13', dark);
  };
  const nightTint = (c) => mixc(base(c), '#1a2432', (1 - warm) * (1 - day) * 0.55);
  return {
    jacket: nightTint(K.jacket), jacket2: nightTint(K.jacket2), jacket3: nightTint(K.jacket3),
    skin: nightTint(K.skin), skin2: nightTint(K.skin2), hair: nightTint(K.hair), hair2: nightTint('#120d0a'),
    pants: nightTint(K.pants), pants2: nightTint(K.pants2), shirt: nightTint(K.shirt), boot: nightTint(K.boot),
    eye: nightTint('#e3dbcc'), iris: '#2e2219', lip: nightTint('#6a4234'),
    rim: o.rim || null, rimK: o.rimK ?? 0,
  };
}

function wesPalFlat(c) { return { jacket: c, jacket2: c, jacket3: c, skin: c, skin2: c, hair: c, hair2: c, pants: c, pants2: c, shirt: c, boot: c, eye: c, iris: c, lip: c, rim: null, rimK: 0 }; }

// --- 3/4 head facing right. local: crown y=0, chin y=100, neck to y=138 ---
// f: {down (0..1 eyes/lids lowered), fear (0..1), open (mouth 0..1), blink}
function wesHead(p, f = {}) {
  const down = f.down ?? 0, fear = f.fear ?? 0, blink = f.blink ?? 0;
  let s = '';
  s += PS([[-18, 78], [14, 88], [20, 138], [-26, 138]], p.skin2);
  s += PS([[-40, 44], [-44, 16], [-28, -3], [0, -9], [26, -5], [40, 8], [43, 24], [-4, 26], [-24, 40], [-30, 58], [-40, 60]], p.hair);
  const face = [[-10, 22], [36, 20], [42, 38], [45, 52], [42, 70], [36, 88], [18, 101], [0, 99], [-14, 88], [-22, 62], [-28, 46], [-16, 30]];
  s += PS(face, p.skin);
  s += PS([[-31, 46], [-22, 44], [-17, 57], [-21, 69], [-30, 65]], p.skin2);
  s += PS([[-10, 26], [-16, 32], [-26, 46], [-20, 62], [-14, 86], [0, 99], [7, 99], [2, 84], [-4, 64], [-2, 44], [4, 30]], p.skin2);
  s += P([[-17, 70], [-6, 66], [12, 70], [28, 76], [40, 70], [37, 87], [19, 101], [0, 99], [-13, 88]], p.hair, 'opacity="0.42"');
  s += P([[20, 73], [36, 71], [38, 76], [22, 77]], p.hair, 'opacity="0.5"');
  const br = -9 * fear + 3 * down, inner = fear > 0.3 ? -5 * fear : 2 + down * 2;
  s += PS([[0, 40 + br * .4], [12, 35 + inner + br], [18, 36 + inner + br], [15, 41 + inner + br], [2, 44 + br * .4]], p.hair);
  s += PS([[24, 36 + inner + br], [31, 34 + br * .6], [39, 37 + br * .4], [38, 40 + br * .4], [28, 39 + br * .6]], p.hair);
  const eye = (ex, ey, ew, eh) => {
    const op = 1 + fear * 0.5, lid = clamp(down * 0.6 + blink);
    let e = PS([[ex - ew, ey], [ex - ew * .3, ey - eh * op], [ex + ew * .6, ey - eh * op * .9], [ex + ew, ey], [ex + ew * .2, ey + eh * op * .75], [ex - ew * .5, ey + eh * op * .6]], p.eye);
    const ir = eh * (0.85 - fear * 0.25), iy = ey - eh * .05 + down * eh * .45;
    e += PS(facetEll(ex + ew * .25, iy, ir, ir, 6), p.iris) + PS(facetEll(ex + ew * .25, iy, ir * .45, ir * .45, 5), '#0b0908');
    const ly = ey - eh * op * (1 - lid * 1.7);
    e += PS([[ex - ew - .5, ey - .5], [ex - ew * .3, ey - eh * op * 1.2], [ex + ew * .6, ey - eh * op * 1.1], [ex + ew + .5, ey - .5], [ex + ew * .6, ly], [ex - ew * .3, ly + eh * .1]], shade(p.skin2, .8));
    return e;
  };
  s += eye(9, 50, 8, 4.2) + eye(31, 49, 5.5, 3.8);
  s += PS([[24, 47], [39, 64], [32, 67], [26, 63]], p.skin2) + PS([[24, 47], [29, 47], [40, 62], [39, 64]], p.skin);
  const mo = f.open ?? 0;
  if (mo > 0.05) s += PS([[16, 81 - mo * 2], [27, 79 - mo * 2], [34, 81], [30, 83 + mo * 5], [19, 84 + mo * 5]], '#1c0f0d');
  else s += PS([[16, 82], [33, 81], [34, 83], [17, 84]], p.lip);
  s += PS([[-12, 28], [-2, 6], [22, 0], [38, 10], [42, 22], [30, 16], [16, 14], [4, 22]], p.hair) + PS([[6, 4], [24, 0], [28, 8], [14, 8]], p.hair2);
  if (p.rim && p.rimK > 0.01) s += P([[22, 22], [36, 20], [42, 38], [45, 52], [42, 70], [36, 88], [22, 98], [30, 72], [30, 44]], p.rim, `opacity="${(p.rimK * .32).toFixed(3)}"`) + P([[36, 21], [42, 38], [45, 52], [42, 70], [36, 88], [33, 86], [38, 70], [40, 52], [37, 38], [32, 22]], p.rim, `opacity="${p.rimK.toFixed(3)}"`) + P([[26, -4], [40, 8], [43, 24], [38, 22], [34, 10], [22, -2]], p.rim, `opacity="${(p.rimK * .8).toFixed(3)}"`);
  return s;
}

// ================= RIG v2 (motion rebuild) =================
// Facing convention: the rig is always BUILT facing +x (+y down). A shot that needs him facing left mirrors the whole
// group (scale(-1 1)), so knees and elbows mirror with the body and can never disagree with the facing.
// Bend signs for the analytic 2-bone IK, for facing f (+1 right / -1 left):
//   knee  -> in front of the hip->ankle line        : bend = -f
//   elbow -> below / behind the shoulder->wrist line : bend = +f
// ik2 also clamps the joint's flex into an anatomical range, so a knee can't lock straight or hyper-extend.
const kneeBend = (f = 1) => -f, elbowBend = (f = 1) => f;
// proportions (head = 100 crown-to-chin; figure ~8.2 heads), per Warden RULES 42/44: upper arm 1.4, forearm 1.15, hand ~0.75
// (heel to fingertip 45 units x 1.65), shoulder->fingertip ~3.3 heads (v1 was ~3.9). Thigh 2.1, shin 2.0.
const WES = { UA: 140, FA: 115, HAND: 1.65, CUFF: 10, PALM: 20, TH: 210, SH: 200, AH: 18, HEEL: 24, TOE: 58, G: 420 };
var WESDBG = null;   // motion tests set this to [] and read back joint data per frame
function ik2(sx, sy, tx, ty, L1, L2, bend = 1, fmin = 0.05, fmax = 2.45) {
  let dx = tx - sx, dy = ty - sy, d = Math.hypot(dx, dy) || 1e-6;
  const dmax = Math.sqrt(L1 * L1 + L2 * L2 + 2 * L1 * L2 * Math.cos(fmin)), dmin = Math.sqrt(L1 * L1 + L2 * L2 + 2 * L1 * L2 * Math.cos(fmax));
  const dc = clamp(d, dmin, dmax), clamped = Math.abs(dc - d) > 0.75;
  dx *= dc / d; dy *= dc / d; d = dc;
  const a = Math.acos(clamp((L1 * L1 + d * d - L2 * L2) / (2 * L1 * d), -1, 1)), base = Math.atan2(dy, dx), ang = base + a * (bend < 0 ? -1 : 1);
  return { ex: sx + Math.cos(ang) * L1, ey: sy + Math.sin(ang) * L1, wx: sx + dx, wy: sy + dy, clamped };
}
const angDown = (dx, dy) => Math.atan2(-dx, dy);
const dirA = a => [-Math.sin(a), Math.cos(a)];          // limb() convention: 0 = straight down, + rotates toward -x
const cross2 = (a, b, c) => (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]);
function seg2(ax, ay, bx, by, w0, w1, col, cap = true) {
  const L = Math.hypot(bx - ax, by - ay), a = angDown(bx - ax, by - ay), q = limb(ax, ay, a, L, w0, w1);
  return (cap ? PS(facetEll(ax, ay, w0 * .52, w0 * .52, 8), col) : '') + PS(q.pts, col);
}
function segShadow(ax, ay, bx, by, w0, w1, col) {
  const dx = bx - ax, dy = by - ay, L = Math.hypot(dx, dy) || 1, nx = -dy / L, ny = dx / L;
  return P([[ax - nx * w0 * .05, ay - ny * w0 * .05], [bx - nx * w1 * .05, by - ny * w1 * .05], [bx + nx * w1 / 2, by + ny * w1 / 2], [ax + nx * w0 / 2, ay + ny * w0 / 2]], col);
}
// boot: ankle (ax,ay), pitch th (+ = toe down / heel up), fx = x foreshortening
function wesBoot(ax, ay, th, fx, col, col2) {
  const c = Math.cos(th), s = Math.sin(th), T = pts => pts.map(([x, y]) => [ax + x * fx * c - y * s, ay + x * fx * s + y * c]);
  return PS(T([[-WES.HEEL - 2, -10], [12, -12], [WES.TOE - 8, 0], [WES.TOE, WES.AH - 6], [WES.TOE - 2, WES.AH], [-WES.HEEL, WES.AH], [-WES.HEEL - 4, 4]]), col) +
    P(T([[-WES.HEEL, WES.AH - 5], [WES.TOE - 1, WES.AH - 5], [WES.TOE - 2, WES.AH], [-WES.HEEL, WES.AH]]), col2);
}
// ---- walk solver: foot-locked, distance-driven. Pure function of the distance walked.
// w: {d (path distance, rig units), step (one step length), lift (swing foot clearance), crouch (hip lowered), bob,
//     fx (x foreshortening for 3/4), fy (ground rise per unit ahead in local y; - = uphill), armAmp, lag (cycles)}
// Cycle: foot phase s in [0,1): contact at 0; heel roll 0-.084, flat, toe roll .42-.6; swing .6-1. Foot 1 is offset half a cycle.
function wesWalk(w) {
  const step = w.step ?? 200, S = 2 * step, ST = 0.6, fx = w.fx ?? 1, fy = w.fy ?? 0, A0 = w.plant ?? step * 0.62;
  const d = w.d, phi = d / S, G = WES.G, AHv = WES.AH;
  const gl = r => [r * fx, G - AHv + r * fy];                  // flat-ankle local point for path coord r relative to the hip
  const heelV = [-WES.HEEL * fx, AHv], toeV = [WES.TOE * fx, AHv];
  const rot = (v, th) => [v[0] * Math.cos(th) - v[1] * Math.sin(th), v[0] * Math.sin(th) + v[1] * Math.cos(th)];
  const TH_HEEL = -(w.heel ?? 0.3), TH_OFF = w.toeOff ?? 0.6, gA = Math.atan2(fy, fx);   // gA: ground pitch (uphill < 0), soles follow it
  const heelG = rot(heelV, gA), toeG = rot(toeV, gA);
  const stanceAnkle = (n, off, u) => {         // u = stance progress 0..1 for plant n
    const A = gl((n - off) * S + A0 - d);
    if (u < 0.14) { const th = gA + lerp(TH_HEEL, 0, easeOut(u / 0.14)), hp = [A[0] + heelG[0], A[1] + heelG[1]], r = rot(heelV, th); return { a: [hp[0] - r[0], hp[1] - r[1]], th, pivot: hp, lock: 'heel' }; }
    if (u < 0.5) return { a: A, th: gA, pivot: [A[0], A[1] + AHv], lock: 'flat' };
    const th = gA + TH_OFF * Math.pow((u - 0.5) / 0.5, 1.5), tp = [A[0] + toeG[0], A[1] + toeG[1]], r = rot(toeV, th);
    return { a: [tp[0] - r[0], tp[1] - r[1]], th, pivot: tp, lock: 'toe' };
  };
  // (heel rise starts mid-stance, at push-off, rolling over the locked toe)
  const foot = off => {
    const ph = phi + off, n = Math.floor(ph), s = ph - n;
    if (s < ST) return Object.assign({ s, stance: true }, stanceAnkle(n, off, s / ST));
    const u = (s - ST) / (1 - ST);
    const p0 = stanceAnkle(n, off, 1), p1 = stanceAnkle(n + 1, off, 0);
    const D = [0, 0];  // endpoints are world-fixed, so interpolating them directly is a world-space ease (zero velocity at lift-off and strike)
    const k = ease(u), lift = (w.lift ?? 40) * Math.sin(Math.PI * Math.pow(u, 0.8));
    const th = gA + lerp(TH_OFF, TH_HEEL, ease(clamp(u * 1.35)));
    return { s, stance: false, a: [lerp(p0.a[0], p1.a[0], k) + D[0], lerp(p0.a[1], p1.a[1], k) - lift], th, lock: null };
  };
  const f0 = foot(0), f1 = foot(0.5);
  // hip: lowest at "down" (just after each contact), highest at "up"
  // hip height keyed per step (h = 0 contact): contact = mid, DOWN (h .15) lowest (+dn), passing rising, UP (h .72) highest (-up)
  const hipKey = h => {
    const K = [[0, 0], [0.15, w.dn ?? 25], [0.45, -(w.up ?? 16) * 0.35], [0.72, -(w.up ?? 16)], [1, 0]];
    let i = 0; while (h > K[i + 1][0]) i++;
    const P0 = K[(i + K.length - 2) % (K.length - 1)], P1 = K[i], P2 = K[i + 1], P3 = K[(i + 2) % (K.length - 1)];
    const u = (h - P1[0]) / (P2[0] - P1[0]), m1 = (P2[1] - P0[1]) * 0.5, m2 = (P3[1] - P1[1]) * 0.5;  // Catmull-Rom, periodic
    return (2 * u ** 3 - 3 * u ** 2 + 1) * P1[1] + (u ** 3 - 2 * u ** 2 + u) * m1 + (-2 * u ** 3 + 3 * u ** 2) * P2[1] + (u ** 3 - u ** 2) * m2;
  };
  const hStep = (2 * phi) - Math.floor(2 * phi);
  let hipY = (w.crouch ?? 10) + hipKey(hStep);
  const hipX = s => 7 * fx * Math.cos(2 * Math.PI * s);       // pelvis rotation: the forward leg's hip joint comes forward
  // reach constraint: a stance leg may not be over-stretched; lower the hip instead (counted for the tests)
  const L = WES.TH, Lsh = WES.SH, dmax = Math.sqrt(L * L + Lsh * Lsh + 2 * L * Lsh * Math.cos(0.06));
  let hipDrop = 0;
  for (const f of [f0, f1]) {         // stance feet, and the swing foot reaching for contact
    const dx = f.a[0] - (hipX(f.s) + (f === f0 ? 4 : -6) * fx); if (Math.abs(dx) >= dmax) continue;
    const need = f.a[1] - Math.sqrt(dmax * dmax - dx * dx);
    if (need > hipY) { hipDrop = Math.max(hipDrop, need - hipY); }
  }
  hipY += hipDrop;
  const lag = w.lag ?? 0.07, amp = w.armAmp ?? 0.35;
  const armA = (legPhase) => {   // arm swings with the OPPOSITE leg: forward (-) when its own-side leg is back; cosine = eased extremes
    const c = Math.cos(2 * Math.PI * (legPhase - lag)), up = amp * c - 0.03, fwd = clamp(-c);
    return [up, up - (0.17 + 0.22 * fwd)];          // elbow ~10 deg, more on the forward swing; forearm only folds forward
  };
  return { f0, f1, hipY, hipDrop, hipX0: hipX(f0.s), hipX1: hipX(f1.s), fx,
    shN: -6 * fx * Math.cos(2 * Math.PI * f0.s), shF: 6 * fx * Math.cos(2 * Math.PI * f0.s),
    armN: armA(f0.s), armF: armA(f1.s), bobLag: -hipKey(((2 * (phi - 0.04)) % 1 + 1) % 1) / (w.dn ?? 25), stepH: hStep, phi };
}

// o: {x, y, s, lean, head (rad), face {}, pal, part, dbg (id for tests),
//     near/far: {tx,ty (wrist target) | tip:[x,y] (fingertip / pen-tip contact), curl, prop, press, hrot},
//     legs: 'seat' | walk: {...wesWalk opts}, shovel: true (carried on the far shoulder, gripped by the far hand)}
function wesley(o) {
  // A walk is solved in his own plane of motion on FLAT ground (so the IK sees true leg geometry), then the legs are projected
  // into the shot with a linear map  x' = LA*x,  y' = y + LC*x : LA foreshortens the stride for a 3/4 view and LC lifts the ground
  // ahead (a path receding uphill on screen). Planted feet stay locked because the root travels along the same map.
  const LA = o.walk ? (o.walk.fx ?? 1) : 1, LC = o.walk ? (o.walk.fy ?? 0) : 0, PJ = q => [LA * q[0], q[1] + LC * q[0]];
  const p = o.pal || wesPal(), wk = o.walk ? wesWalk(Object.assign({}, o.walk, { fx: 1, fy: 0 })) : null, fx = LA;
  const hipY = wk ? wk.hipY : 0;
  const lean = (o.lean ?? 0.05) + (wk ? 0.015 * Math.cos(4 * Math.PI * (wk.phi - 0.2)) : 0);
  const R = (x, y) => [x * Math.cos(lean) - y * Math.sin(lean), x * Math.sin(lean) + y * Math.cos(lean) + hipY];
  const dbg = (WESDBG && o.dbg && o.part !== 'legs') ? { id: o.dbg, T: o.dbgT || null, part: o.part || 'all', x: o.x, y: o.y, s: o.s, legs: [], arms: [], feet: [], hipDrop: wk ? wk.hipDrop : 0 } : null;
  let far = '', farLeg = '', body = '', near = '', legs = '';
  if (!wk) {
    // seated: thigh forward to the knee, shin hangs down and slightly forward to the boot (knee in front: correct side)
    const leg = (kx, ky, ax, ay, c, c2) => {
      if (dbg) dbg.legs.push({ h: [0, 0], k: [kx, ky], a: [ax, ay], cross: cross2([0, 0], [kx, ky], [ax, ay]) });
      return seg2(0, 0, kx, ky, 66, 52, c) + segShadow(0, 0, kx, ky, 66, 52, c2) + seg2(kx, ky, ax, ay, 50, 40, c) + segShadow(kx, ky, ax, ay, 50, 40, c2) + wesBoot(ax, ay - WES.AH + 8, 0, 1, p.boot, shade(p.boot, 0.7));
    };
    farLeg = leg(178, -6, 196, 196, p.pants2, p.pants2);
    legs = leg(196, 4, 214, 206, p.pants, p.pants2);
  } else {
    const leg = (f, hx, c, c2) => {
      const h = [hx, hipY], k = ik2(h[0], h[1], f.a[0], f.a[1], WES.TH, WES.SH, kneeBend(1), 0.04, 2.3);
      if (dbg) { dbg.legs.push({ h: PJ(h), k: PJ([k.ex, k.ey]), a: PJ([k.wx, k.wy]), cross: cross2(h, [k.ex, k.ey], [k.wx, k.wy]), clamped: k.clamped, s: f.s, stance: f.stance,
          flex: Math.acos(clamp(((k.ex - h[0]) * (k.wx - k.ex) + (k.ey - h[1]) * (k.wy - k.ey)) / (WES.TH * WES.SH), -1, 1)) * 57.3 });
        dbg.stepH = wk.stepH;
        const c_ = Math.cos(f.th), s_ = Math.sin(f.th), pt = v => PJ([k.wx + v[0] * c_ - v[1] * s_, k.wy + v[0] * s_ + v[1] * c_]);
        dbg.feet.push({ stance: f.stance, lock: f.lock, s: f.s, heel: pt([-WES.HEEL, WES.AH]), toe: pt([WES.TOE, WES.AH]), ankle: PJ([k.wx, k.wy]) }); }
      let mk = '';   // debug only: invisible markers at the foot pivots, read back in screen pixels by mtest (MT_PTS) for the film foot-lock check
      if (dbg) { const c_ = Math.cos(f.th), s_ = Math.sin(f.th), q = v => [k.wx + v[0] * c_ - v[1] * s_, k.wy + v[0] * s_ + v[1] * c_], id = `${o.dbg}:f${dbg.legs.length - 1}:${f.stance ? f.lock : 'swing'}`;
        for (const [nm, v] of [['ankle', [0, 0]], ['heel', [-WES.HEEL, WES.AH]], ['toe', [WES.TOE, WES.AH]]]) { const z = q(v); mk += `<circle class="dbgpt" data-k="${id}:${nm}" cx="${z[0].toFixed(3)}" cy="${z[1].toFixed(3)}" r="0.01" fill="none"/>`; } }
      return seg2(h[0], h[1], k.ex, k.ey, 62, 50, c) + segShadow(h[0], h[1], k.ex, k.ey, 62, 50, c2) + seg2(k.ex, k.ey, k.wx, k.wy, 50, 40, c) + segShadow(k.ex, k.ey, k.wx, k.wy, 50, 40, c2) +
        wesBoot(k.wx, k.wy, f.th, 1, p.boot, shade(p.boot, 0.7)) + mk;
    };
    const M = `<g transform="matrix(${LA.toFixed(4)} ${LC.toFixed(4)} 0 1 0 0)">`;
    farLeg = M + leg(wk.f1, wk.hipX1 - 6, p.pants2, shade(p.pants2, 0.85)) + '</g>'; legs = M + leg(wk.f0, wk.hipX0 + 4, p.pants, p.pants2) + '</g>';
  }
  const TP = pts => pts.map(([x, y]) => R(x, y));
  const jacket = TP([[-62, 22], [-66, -110], [-68, -220], [-52, -278], [-22, -294], [28, -290], [58, -262], [66, -196], [62, -96], [70, 24]]);
  body += PS(jacket, p.jacket);
  body += PS(TP([[-62, 22], [-66, -110], [-68, -220], [-52, -278], [-36, -270], [-30, -150], [-18, 26]]), p.jacket2);
  body += PS(TP([[58, -262], [66, -196], [62, -96], [54, -104], [58, -200]]), p.jacket3);
  body += PS(TP([[-6, 24], [10, -20], [26, -16], [22, 26]]), p.jacket2);
  body += PS(TP([[14, -206], [48, -210], [48, -190], [14, -186]]), p.jacket2);
  body += PS(TP([[8, -292], [30, -288], [24, -262]]), p.shirt);
  body += PS(TP([[-30, -292], [6, -306], [30, -288], [8, -276], [-14, -270]]), p.jacket2);
  const nk = R(12, -282), hr = lean + (o.head ?? 0);
  body += `<g transform="translate(${f1(nk[0])} ${f1(nk[1])}) rotate(${(hr * 57.3).toFixed(2)}) translate(-2 -122)">${wesHead(p, o.face || {})}</g>`;
  if (p.rim && p.rimK > 0.01) body += P(TP([[28, -290], [58, -262], [66, -210], [60, -210], [52, -258], [26, -284]]), p.rim, `opacity="${(p.rimK * .85).toFixed(3)}"`);
  const arm = (side, a, c, c2, skin, skin2) => {
    if (!a) return '';
    const sh = R((side > 0 ? 10 : -6) + (wk ? (side > 0 ? wk.shN : wk.shF) : 0), -246), curl = a.curl ?? 0.3;
    let e, wr;
    if (a.fk) {          // forward kinematics (walk swing): [upper angle, forearm angle], limb() convention
      // 3/4: the swing arc is narrowed by scaling the angles (fx), never by squashing the bones, so limb lengths stay constant
      const u = dirA(a.fk[0] * fx), v = dirA(a.fk[1] * fx);
      e = [sh[0] + u[0] * WES.UA, sh[1] + u[1] * WES.UA]; wr = [e[0] + v[0] * WES.FA, e[1] + v[1] * WES.FA];
    } else {
      let tx = a.tx, ty = a.ty;
      if (a.tip) {        // contact target: solve so the fingertip (or pen tip) lands on it; iterate on the hand direction
        tx = a.tip[0]; ty = a.tip[1];
        const fl = (12 + 19 * (1 - curl * .5)) * WES.HAND;
        for (let it = 0; it < 4; it++) {
          const k = ik2(sh[0], sh[1], tx, ty, WES.UA, WES.FA, elbowBend(1));
          const fa = Math.atan2(k.wy - k.ey, k.wx - k.ex), ha = fa + (a.hrot ?? 0);
          let ox = Math.cos(fa) * WES.PALM, oy = Math.sin(fa) * WES.PALM;
          if (a.prop === 'pen') { ox += Math.cos(ha) * 34 + 8; oy += Math.sin(ha) * 34 + 23; } else { ox += Math.cos(ha) * fl; oy += Math.sin(ha) * fl; }
          tx = a.tip[0] - ox; ty = a.tip[1] - oy;
        }
      }
      const k = ik2(sh[0], sh[1], tx, ty, WES.UA, WES.FA, elbowBend(1));
      e = [k.ex, k.ey]; wr = [k.wx, k.wy];
      if (dbg && k.clamped) { dbg.armClamp = (dbg.armClamp || 0) + 1; dbg.clampSide = side; }
    }
    let q = seg2(sh[0], sh[1], e[0], e[1], 50, 42, c) + segShadow(sh[0], sh[1], e[0], e[1], 50, 42, c2);
    q += seg2(e[0], e[1], wr[0], wr[1], 42, 34, c) + segShadow(e[0], e[1], wr[0], wr[1], 42, 34, c2);
    const fa = Math.atan2(wr[1] - e[1], wr[0] - e[0]), ha = fa + (a.hrot ?? 0);
    q += PS(limb(wr[0] - Math.cos(fa) * 4, wr[1] - Math.sin(fa) * 4, angDown(Math.cos(fa), Math.sin(fa)), WES.CUFF, 37, 35).pts, c2);
    const hx = wr[0] + Math.cos(fa) * WES.PALM, hy = wr[1] + Math.sin(fa) * WES.PALM;
    if (a.prop === 'counter') q += gripHand(hx, hy, ha, WES.HAND, skin, skin2, (cx, cy) => counterSmall(cx, cy + (a.press ?? 0) * 3, 15, a.propDark ?? 0), a.press ?? 0, { warm: a.warmSkin ?? 0, lit: a.lit });
    else if (a.grip) q += gripHand(hx, hy, ha, WES.HAND, skin, skin2, null, 0);
    else q += hand(hx, hy, ha, WES.HAND, skin, skin2, curl);
    let tip = [hx + Math.cos(ha) * (12 + 19 * (1 - curl * .5)) * WES.HAND, hy + Math.sin(ha) * (12 + 19 * (1 - curl * .5)) * WES.HAND];
    if (a.prop === 'pen') { const px = hx + Math.cos(ha) * 34, py = hy + Math.sin(ha) * 34; q += P([[px - 3, py - 30], [px + 3, py - 30], [px + 10, py + 22], [px + 6, py + 24]], '#1a1d22'); tip = [px + 8, py + 23]; }
    if (dbg) dbg.arms.push({ side, s: sh, e, w: wr, cross: cross2(sh, e, wr), tip, L1: Math.hypot(e[0] - sh[0], e[1] - sh[1]), L2: Math.hypot(wr[0] - e[0], wr[1] - e[1]) });
    return q;
  };
  let nearA = o.near, farA = o.far;
  if (wk) { nearA = Object.assign({ curl: 0.55 }, o.near || {}, { fk: wk.armN }); farA = Object.assign({ curl: 0.55 }, o.far || {}, { fk: wk.armF }); }
  let shovel = '';
  if (o.shovel) {
    // carried on the NEAR shoulder: the shaft rests on the shoulder, the near hand grips it in front of the chest (fingers round it).
    // It rides the shoulder through the hip bob, and its pitch rocks +-3 deg with the step, lagging the bob slightly (drag).
    const sn = R(10 + (wk ? wk.shN : 0), -246), dd = o.day ?? 0;
    const beta = 0.55 + (wk ? 0.05 * wk.bobLag : 0) + lean * 0.3;
    const u = [Math.cos(beta) * fx, Math.sin(beta)], m = Math.hypot(u[0], u[1]); u[0] /= m; u[1] /= m;
    const O = [sn[0] + 2, sn[1] - 24], grip = [O[0] + u[0] * 150, O[1] + u[1] * 150], hEnd = [O[0] + u[0] * 200, O[1] + u[1] * 200], bEnd = [O[0] - u[0] * 215, O[1] - u[1] * 215];
    const n = [-u[1], u[0]];
    shovel = `<path d="M${f1(bEnd[0])},${f1(bEnd[1])} L${f1(hEnd[0])},${f1(hEnd[1])}" stroke="${mixc('#5a4630', '#6d6256', dd)}" stroke-width="11" stroke-linecap="round"/>`;
    const bl = (k, j) => [bEnd[0] - u[0] * k + n[0] * j, bEnd[1] - u[1] * k + n[1] * j];
    shovel += PS([bl(-6, -30), bl(-6, 30), bl(70, 34), bl(78, 0), bl(70, -34)], mixc('#3c444c', '#3a434b', dd)) + P([bl(-6, 30), bl(70, 34), bl(70, 22), bl(-6, 20)], mixc('#2a3036', '#272d33', dd));
    // v3: in daylight the steel blade is one value darker than the snow and carries a thin sky rim on its outer edge, so it separates from the grey road
    if (dd > 0) shovel += `<path d="M${f1(bl(70, -34)[0])},${f1(bl(70, -34)[1])} L${f1(bl(78, 0)[0])},${f1(bl(78, 0)[1])} L${f1(bl(70, 34)[0])},${f1(bl(70, 34)[1])}" fill="none" stroke="#e4eaee" stroke-width="5" stroke-linejoin="round" opacity="${(0.85 * dd).toFixed(2)}"/>`;
    shovel += PS([[hEnd[0] - n[0] * 14, hEnd[1] - n[1] * 14], [hEnd[0] + n[0] * 14, hEnd[1] + n[1] * 14], [hEnd[0] + n[0] * 14 + u[0] * 8, hEnd[1] + n[1] * 14 + u[1] * 8], [hEnd[0] - n[0] * 14 + u[0] * 8, hEnd[1] - n[1] * 14 + u[1] * 8]], mixc('#3a2c1e', '#544a40', dd));
    // wrist target: palm centre on the shaft, hand turned across it
    const gd = Math.hypot(grip[0] - sn[0], grip[1] - sn[1]);
    nearA = Object.assign({}, o.near || {}, { fk: null, tip: null, grip: true, hrot: 1.25, tx: grip[0] - (grip[0] - sn[0]) / gd * WES.PALM, ty: grip[1] - (grip[1] - sn[1]) / gd * WES.PALM });
    if (dbg) dbg.grip = grip;
  }
  far = arm(-1, farA, p.jacket2, shade(p.jacket2, 0.8), p.skin2, shade(p.skin2, 0.85));
  body += shovel;     // shaft over the near shoulder, in front of the jacket, under the gripping hand
  near += arm(1, nearA, p.jacket, p.jacket2, p.skin, p.skin2);
  if (dbg) WESDBG.push(dbg);
  const inner = o.part === 'legs' ? farLeg + legs : o.part === 'upper' ? far + body + near : o.part === 'arm' ? near : far + farLeg + body + legs + near;
  return `<g transform="translate(${f1(o.x)} ${f1(o.y)}) scale(${(o.s).toFixed(4)})">${inner}</g>`;
}

// ---- timing helpers for the acting beats (pure functions of t) ----
// tally-counter thumb press at tc: anticipation lift (5f), fast press (2.5f) into a hard stop, 2f hold, eased release (6f)
function thumbPress(t, tc) {
  const lift = easeOut(seg(t, tc - 0.27, tc - 0.1)) * (1 - easeIn(seg(t, tc - 0.1, tc - 0.03)));
  const down = easeIn(seg(t, tc - 0.085, tc)) * (1 - easeOut(seg(t, tc + 0.07, tc + 0.27)));
  return { press: down, hover: 0.22 * lift, roll: easeOut(seg(t, tc, tc + 0.18)) };
}
// look up: eyes/lids lead (3f), head follows on an ease with a small overshoot; eyes counter-rotate while the head settles
function lookUp(t, t0, dur = 0.75) {
  const hk = seg(t, t0 + 0.06, t0 + 0.06 + dur), ov = hk > 0.6 ? 0.06 * Math.sin(Math.PI * (hk - 0.6) / 0.4) : 0;
  return { eyes: clamp(easeOut(seg(t, t0, t0 + 0.1)) - 0.6 * ov / 0.06 * 0.12), head: ease(hk) + ov };
}

// back / over-the-shoulder view (head and shoulders from behind). local: head centre (0,0), head ~120 tall.
function wesBack(x, y, s, p, o = {}) {
  const T = pts => pts.map(([a, b]) => [x + a * s, y + b * s]);
  const turn = o.turn ?? 0;
  let q = '';
  q += PS(T([[-260, 420], [-250, 220], [-200, 150], [-90, 112], [-40, 70], [40, 70], [96, 114], [210, 150], [262, 220], [270, 420]]), p.jacket);
  q += PS(T([[-260, 420], [-250, 220], [-200, 150], [-150, 136], [-120, 250], [-110, 420]]), p.jacket2);
  q += PS(T([[-80, 118], [-40, 74], [40, 74], [84, 118], [40, 132], [-40, 132]]), p.jacket2);
  q += PS(T([[-30, 40], [30, 40], [36, 96], [-34, 96]]), p.skin2);
  q += PS(T([[-54, -10], [-50, -48], [-28, -66], [8, -70], [40, -56], [56, -22], [54, 22], [40, 50], [8, 62], [-30, 56], [-50, 30]]), p.hair);
  q += PS(T([[56 + turn * 10, -4], [66 + turn * 14, 4], [64 + turn * 14, 30], [52 + turn * 8, 30]]), p.skin2);
  q += PS(T([[-56, 2], [-66, 8], [-64, 30], [-52, 28]]), p.skin2);
  if (turn > 0.05) q += P(T([[54, -30], [64 + 22 * turn, -10], [70 + 26 * turn, 30], [56, 52]]), p.skin2);
  if (p.rim && p.rimK > 0.01) {
    q += P(T([[-28, -66], [8, -70], [40, -56], [56, -22], [48, -22], [34, -50], [6, -62]]), p.rim, `opacity="${p.rimK.toFixed(3)}"`);
    q += P(T([[96, 114], [210, 150], [262, 220], [250, 222], [200, 160], [92, 124]]), p.rim, `opacity="${(p.rimK * .8).toFixed(3)}"`);
    q += P(T([[-90, 112], [-200, 150], [-250, 220], [-238, 222], [-194, 160], [-86, 122]]), p.rim, `opacity="${(p.rimK * .6).toFixed(3)}"`);
  }
  return q;
}


// close-up hand holding the counter (thumb over the plunger). counter centre (cx,cy), radius R.
// o: {pal, hover (0..1 thumb lifted), dark, glow}. The thumb is a fixed-length 2-bone chain (IK), so pressing bends the
// thumb's joint instead of stretching it; the joint can only flex toward the palm (bend sign fixed from the rest pose).
function counterHand(cx, cy, R, v, press, o = {}) {
  const p = o.pal || wesPal({ warm: 1 });
  let s = '';
  s += seg2(cx + R * 2.3, cy + R * 3.6, cx + R * .9, cy + R * 1.9, R * 1.5, R * 1.25, p.jacket) + segShadow(cx + R * 2.3, cy + R * 3.6, cx + R * .9, cy + R * 1.9, R * 1.5, R * 1.25, p.jacket2);
  s += PS([[cx + R * .35, cy + R * 1.55], [cx + R * 1.5, cy + R * 2.0], [cx + R * 1.35, cy + R * 2.35], [cx + R * .2, cy + R * 1.9]], p.jacket2);
  s += PS([[cx - R * 1.0, cy + R * .7], [cx + R * .7, cy + R * .55], [cx + R * 1.35, cy + R * 1.2], [cx + R * 1.1, cy + R * 1.9], [cx - R * .1, cy + R * 2.0], [cx - R * 1.05, cy + R * 1.4]], p.skin2);
  // v3 thenar mound: the thumb's root is palm mass running up behind the right edge of the case to the MCP knuckle (no long bar)
  s += PS([[cx + R * .95, cy + R * 1.45], [cx + R * 1.42, cy + R * .95], [cx + R * 1.46, cy - R * .2], [cx + R * 1.2, cy - R * .78], [cx + R * .9, cy - R * .7], [cx + R * .95, cy + R * .4]], p.skin2);
  s += P([[cx + R * 1.42, cy + R * .95], [cx + R * 1.46, cy - R * .2], [cx + R * 1.3, cy - R * .5], [cx + R * 1.28, cy + R * .7]], shade(p.skin2, 0.85));
  s += counter(cx, cy, R, v, press, o);
  // palm shadow facet (side away from the light)
  s += P([[cx - R * 1.05, cy + R * 1.4], [cx - R * .1, cy + R * 2.0], [cx + R * .5, cy + R * 1.95], [cx - R * .2, cy + R * 1.5]], shade(p.skin2, 0.82));
  // four fingers wrap the left edge, tapering 0.34R -> 0.24R, stepping 0.38R; index lowest, through the ring; little finger a short tip on top
  const FING = [{ y: 1.05, len: 1.0, w: .34 }, { y: .67, len: .52, w: .32 }, { y: .29, len: .48, w: .3 }, { y: -.09, len: .34, w: .27 }];
  FING.forEach((F, i) => {
    const by = cy + R * F.y, bx = cx - R * 1.14, tx = cx - R * (1.14 - F.len), ty = by - R * .12, w0 = R * F.w, w1 = w0 * 0.72;
    s += seg2(bx, by, tx, ty, w0, w1, p.skin) + segShadow(bx, by, tx, ty, w0, w1, p.skin2);
    s += PS([[tx, ty - w1 * .5], [tx + R * .1, ty - w1 * .3], [tx + R * .1, ty + w1 * .3], [tx, ty + w1 * .5]], shade(p.skin, 1.06));   // nail/tip facet
    s += P([[bx + (tx - bx) * .45, by + (ty - by) * .45 - w0 * .45], [bx + (tx - bx) * .52, by + (ty - by) * .52 - w0 * .45], [bx + (tx - bx) * .52, by + (ty - by) * .52 + w0 * .1], [bx + (tx - bx) * .45, by + (ty - by) * .45 + w0 * .1]], shade(p.skin2, 0.9));  // knuckle crease
  });
  // the index passes THROUGH the finger ring: redraw the ring's near arc over it
  { const dk = o.dark ?? 0, br = mixc(K.brass, '#3e3424', dk), rx = cx - R * .1, ry = cy + R * 1.05;
    s += P([[rx - R * .2, ry + R * .36], [rx + R * .2, ry + R * .36], [rx + R * .14, ry + R * .5], [rx - R * .14, ry + R * .5]], br); s += P([[rx - R * .56, ry - R * .06], [rx - R * .44, ry - R * .06], [rx - R * .4, ry + R * .2], [rx - R * .52, ry + R * .2]], br); }
  // v3: free thumb from the MCP knuckle (b) = two phalanges totalling ~0.82R (index finger 1.0R); the joint bulges up and out,
  // the pad rests on the plunger cap. Lengths are fixed from this rest pose; press/hover move only the tip target.
  const b = [cx + R * 1.02, cy - R * .8], k0 = [cx + R * .765, cy - R * 1.12], t0 = [cx + R * .36, cy - R * 1.2];
  const L1 = Math.hypot(k0[0] - b[0], k0[1] - b[1]), L2 = Math.hypot(t0[0] - k0[0], t0[1] - k0[1]);
  const bend = cross2(b, k0, t0) > 0 ? -1 : 1;   // ik2 puts the joint at +a*bend from the base->tip line; match the rest pose
  const tip = [t0[0], t0[1] + press * R * 0.16 - (o.hover ?? 0) * R * .3];
  const k = ik2(b[0], b[1], tip[0], tip[1], L1, L2, bend, 0.02, 2.0);
  const kk = [k.ex, k.ey], tt = [k.wx, k.wy];
  if (WESDBG) WESDBG.push({ id: 'thumb', b, k: kk, tip: tt, L1: Math.hypot(kk[0] - b[0], kk[1] - b[1]), L2: Math.hypot(tt[0] - kk[0], tt[1] - kk[1]), L1r: L1, L2r: L2, cross: cross2(b, kk, tt), crossRest: cross2(b, k0, t0) });
  s += P(facetEll(b[0], b[1], R * .22, R * .2, 6, 0.2), p.skin);                                                            // MCP knuckle
  s += seg2(b[0], b[1], kk[0], kk[1], R * .4, R * .34, p.skin) + segShadow(b[0], b[1], kk[0], kk[1], R * .4, R * .34, p.skin2);
  s += seg2(kk[0], kk[1], tt[0], tt[1], R * .34, R * .26, p.skin) + segShadow(kk[0], kk[1], tt[0], tt[1], R * .34, R * .26, p.skin2);
  s += P(facetEll(kk[0], kk[1], R * .18, R * .16, 6, 0.3), shade(p.skin, 1.1)) + P([[kk[0] - R * .1, kk[1] + R * .06], [kk[0] + R * .08, kk[1] - R * .1], [kk[0] + R * .11, kk[1] - R * .05], [kk[0] - R * .07, kk[1] + R * .1]], shade(p.skin2, 0.85));  // IP-joint facet + crease
  s += PS(facetEll(tt[0], tt[1], R * .15, R * .13, 7), p.skin);                                                              // tapered pad
  s += PS([[tt[0] - R * .02, tt[1] - R * .14], [tt[0] + R * .12, tt[1] - R * .1], [tt[0] + R * .09, tt[1] - R * .02], [tt[0] - R * .04, tt[1] - R * .05]], shade(p.skin, 1.14));   // nail
  return s;
}

// hand closed round a prop (side view, fingers along +x of angle a): palm, then the prop sitting IN the palm, then four tapered
// fingers wrapped over its front (index to little, the little finger shortest), thumb opposed on top. propFn(cx, cy) draws the prop.
function gripHand(x, y, a, sc, col, col2, propFn, press = 0, opt = {}) {
  if (opt.warm) { col = mixc(col, K.skin, opt.warm); col2 = mixc(col2, K.skin2, opt.warm); }   // v3: keep the skin warm against a cold wall
  // order: palm, finger roots, the prop IN the palm (its face toward camera), then the four fingertips wrapped round its far edge
  let s = PS(xf([[-14, -10], [10, -12], [16, 8], [-12, 12]], x, y, a, sc, sc), col2), tips = '';
  const pc = xf([[17, -2]], x, y, a, sc, sc)[0];
  for (let i = 0; i < 4; i++) {
    const fy = -8 + i * 5.4, L = [1, 1.08, 1, 0.78][i], w0 = 4.6 - i * 0.35, w1 = w0 * 0.72;
    const k0 = [8, fy], k1 = [8 + 15 * L, fy + 1.5], k2 = [8 + 15 * L - 4 * L, fy + 5.5 * L];
    s += PS(xf([[k0[0], k0[1] - w0 / 2], [k1[0], k1[1] - w0 / 2], [k1[0] + 1, k1[1] + w0 / 2], [k0[0], k0[1] + w0 / 2]], x, y, a, sc, sc), i % 2 ? col2 : col);
    tips += PS(xf([[k1[0] - 2, k1[1] - w0 / 2], [k1[0] + 1.5, k1[1]], [k2[0] + w1 / 2, k2[1]], [k2[0] - w1 / 2, k2[1] - 1]], x, y, a, sc, sc), shade(i % 2 ? col2 : col, 0.92));
  }
  if (propFn) s += propFn(pc[0], pc[1]);
  s += tips;
  // v3: read as fingers at small screen sizes: a dark crease between neighbouring fingers and a lit knuckle facet on each
  const ln = (pts, c, wd, op) => { const q = xf(pts, x, y, a, sc, sc); return `<path d="M${q.map(p => f1(p[0]) + ',' + f1(p[1])).join(' L')}" fill="none" stroke="${c}" stroke-width="${f1(wd * sc)}" stroke-linecap="round" opacity="${op}"/>`; };
  for (let i = 0; i < 4; i++) {
    const fy = -8 + i * 5.4, L = [1, 1.08, 1, 0.78][i], w0 = 4.6 - i * 0.35, kx = 8 + 15 * L;
    if (i < 3) s += ln([[9, fy + 2.7], [kx - 1, fy + 4.2], [kx - 3.2 * L, fy + 7.6 * L]], shade(col2, 0.45), 0.9, 0.9);
    s += PS(xf([[kx - 4, fy - w0 / 2], [kx + 0.6, fy - w0 / 2 + 0.6], [kx + 1, fy + 0.6], [kx - 3, fy + 0.2]], x, y, a, sc, sc), shade(col, opt.lit ?? 1.22));
  }
  // thumb: base at the heel of the palm, joint facet, pad on top of the prop (presses down with press)
  const tp = [17, -15 + press * 3];
  s += PS(xf([[-6, 6], [2, -4], [8, -11], [tp[0], tp[1] - 3], [tp[0] + 2, tp[1] + 2], [9, -5], [3, 3], [-3, 11]], x, y, a, sc, sc), col);
  s += P(xf([[6, -8], [9, -11], [10, -7], [7, -5]], x, y, a, sc, sc), shade(col, 1.12));
  return s;
}

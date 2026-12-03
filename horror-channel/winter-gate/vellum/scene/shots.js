// THE WINTER GATE, Episode 1, 3-minute test: the timeline. renderScene(t) -> {svg, ...overlay state}.
// Every cut comes from CUES (narration-derived, scene/cues.js). One action per shot; slow push-in on nearly every shot.
'use strict';
const SHOTS = [];
const shot = (a, b, fn, o = {}) => SHOTS.push(Object.assign({ a, b, fn }, o));
// camera: centre point (px,py) at scale s (pushes are a lerp of s over the shot), plus drift
const camAt = (px, py, s, dx = 0, dy = 0) => `translate(${f1(W / 2 - px * s + dx)} ${f1(H / 2 - py * s + dy)}) scale(${s.toFixed(4)})`;
const push = (t, a, b, s0, s1) => lerp(s0, s1, seg(t, a, b));
const bgc = c => rect(-200, -200, W + 400, H + 400, c);
const C_ = CUES;
// Wesley seated at the desk (interior coordinates)
const WS = o => Object.assign({ dbg: 'desk', x: 670, y: 418, s: 0.62, lean: 0.16, head: 0.3, face: { down: 1 }, legs: 'seat', near: { tip: [262, -112], curl: .2, hrot: -0.15 }, far: { tip: [246, -126], curl: .3, hrot: -0.1 } }, o);
// ---- motion v2: acting paths (pure functions of t) ----
// snow walk (RULES 37-40): 15 frames per step at 30 fps (0.5 s), step 330 units (~0.8 leg length), hip -3% on down / +2% on up,
// swing foot clears the snow, far arm swings +-20 deg opposite its leg, near hand grips the shovel.
const SNOW_WALK = { step: 330, plant: 150, lift: 34, crouch: 14, dn: 12, up: 10, armAmp: 0.35, lag: 0.07, heel: 0.3, toeOff: 0.65 };
const WALK_SPEED = SNOW_WALK.step / (15 / 30);
// boot prints from the step solver: every plant whose contact has happened leaves a print where the boot landed
function bootPrints(d, u0, wsz, uMax, col) {
  let s = ''; const S = 2 * SNOW_WALK.step;
  for (const [off, side] of [[0, 1], [0.5, -1]]) {
    for (let n = Math.floor(d / S + off); n > -400; n--) {
      const c = (n - off) * S; if (c > d) continue;
      const u = u0 - (c + SNOW_WALK.plant + 17) * wsz / ROAD.total; if (u > uMax) break;
      const q = roadAt(u), L = 46 * wsz, Wd = 24 * wsz, ox = q.hy * side * 12 * wsz, oy = -q.hx * side * 12 * wsz * 0.6;
      const a = [q.hx, q.hy], nn = [-q.hy, q.hx * 0.75], cx = q.x + ox, cy = q.y + oy;
      const pt = (i, j) => [cx + a[0] * i * L + nn[0] * j * Wd, cy + a[1] * i * L + nn[1] * j * Wd];
      if (WESDBG) s += `<circle class="dbgpt" data-k="print:${side}:${n}" cx="${cx.toFixed(3)}" cy="${cy.toFixed(3)}" r="0.01" fill="none"/>`;   // debug: print centre
      s += P([pt(-1, -.8), pt(.8, -1), pt(1, 0), pt(.8, 1), pt(-1, .8)], col, 'opacity="0.8"') + P([pt(.6, -1), pt(.8, -1), pt(1, 0), pt(.8, 1), pt(.6, 1)], shade(col, 0.8), 'opacity="0.8"');
    }
  }
  return s;
}
// switch reach (shot 13): anticipation, arc out, flick each toggle, return on an arc. Fingertip targets in rig units.
function reachSwitches(t, wx, wy, ws) {
  const T = i => { const x = 873.5 + i * 6; return [(x - wx) / ws, (rwAt(x, .52) + 4 - wy) / ws]; };
  const rest = [250, -140], c = [C_.sw1, C_.sw2, C_.sw3];
  const ant = easeOut(seg(t, c[0] - 1.25, c[0] - 1.0)) * (1 - ease(seg(t, c[0] - 1.0, c[0] - 0.7)));
  const out = ease(seg(t, c[0] - 1.0, c[0] - 0.14)), back = ease(seg(t, c[2] + 0.45, C_.sat + 0.7));
  let tip;
  if (back > 0) { const a = T(2); tip = [lerp(a[0], rest[0], back), lerp(a[1], rest[1], back) - 22 * Math.sin(Math.PI * back)]; }
  else if (t < c[0]) { tip = [lerp(rest[0], T(0)[0], out) - 16 * ant, lerp(rest[1], T(0)[1], out) + 8 * ant - 40 * Math.sin(Math.PI * out)]; }
  else {
    const i = t < c[1] - 0.1 ? 0 : t < c[2] - 0.1 ? 1 : 2, nx = i < 2 ? c[i + 1] : 1e9;
    const mv = i < 2 ? ease(seg(t, c[i] + 0.3, nx - 0.12)) : 0, a = T(i), b = T(Math.min(2, i + 1));
    tip = [lerp(a[0], b[0], mv), lerp(a[1], b[1], mv) - 6 * Math.sin(Math.PI * mv)];
  }
  // flick: fast push down through the toggle (3 frames), slower settle (6 frames)
  const fl = c.reduce((acc, tc) => acc + easeIn(seg(t, tc - 0.1, tc)) * (1 - easeOut(seg(t, tc + 0.03, tc + 0.25))), 0);
  tip = [tip[0] + 2 * fl, tip[1] + 9 * fl];
  const lk = ease(seg(t, c[0] - 1.1, c[0] - 0.35)) * (1 - ease(seg(t, c[2] + 0.55, C_.sat + 0.6)));   // torso leads the hand out; settles back with it
  return { tip, lean: lerp(0.1, 0.33, lk) - 0.03 * ant, head: lerp(0.0, -0.08, lk), curl: lerp(0.7, 0.25, Math.max(out, 0) * (1 - back)), hrot: lerp(-0.4, -0.05, out * (1 - back)) };
}
// writing (shot 23), per RULES 36: forearm low on the desk, elbow ~80-100 deg, the line is written from the wrist: +-6 units side to
// side at 2.5 Hz with small letter loops, the hand advancing 30 units along the line, then an eased carriage return every 1.5 s.
function writePath(lt) {
  const CYC = 1.5, RET = 0.24, line = Math.floor(lt / CYC), u = lt - line * CYC, base = [246, -122 + 7 * line];
  let x, lift = 0, wig = 1;
  if (u < CYC - RET) x = 30 * (u / (CYC - RET));
  else { const h = ease((u - (CYC - RET)) / RET); x = lerp(30, 0, h); lift = 7 * Math.sin(Math.PI * h); wig = 1 - Math.sin(Math.PI * h); }
  const ph = lt * 2 * Math.PI * 2.5;
  return { tip: [base[0] + x + wig * 6 * Math.sin(ph) * 0.5, base[1] + wig * (2.2 * Math.sin(ph * 2 + 0.6)) - lift + 7 * (u >= CYC - RET ? ease((u - (CYC - RET)) / RET) : 0)], head: 0.02 * Math.sin(lt * 0.9) };
}
// car position along the switchbacks (story time)
function carU(t) {
  if (t < C_.crest + 3) return lerp(-0.012, 0.03, seg(t, C_.crest, C_.title));
  if (t < C_.card) return lerp(-0.012, 0.07, seg(t, C_.lights - 0.6, C_.card));
  if (t < C_.hairpin) return lerp(0.085, 0.16, seg(t, C_.off, C_.hairpin));
  return lerp(0.315, 0.425, seg(t, C_.hairpin, C_.engine));
}

// 1. Black. One click of the brass counter: 35 -> 36.
shot(0, CUT(1), t => {
  const up = ease(seg(t, 0.7, 1.5)), tp = thumbPress(t, C_.click0), pr = tp.press;
  const v = 35 + tp.roll;
  let s = bgc('#0b0c0f');
  s += glowDot(700, 250, 260, K.sodium, 0.18 * up, 'blur45');
  s += P([[560, -40], [860, -40], [1060, 760], [300, 760]], K.sodium, `opacity="${(0.05 * up).toFixed(3)}"`);
  s += counterHand(650, 330, 120, v, clamp(pr), { pal: wesPal({ warm: 0.85 }), glow: 0.8, hover: tp.hover });
  return { svg: g(s, camAt(650, 360, push(t, 0.7, CUT(1), 1.0, 1.14))), fade: 1 - up, vig: 'heavy' };
});
// 2. Calder Pass at night: the gatehouse at the bottom of three switchbacks.
shot(CUT(1), A(1) + 9.8, t => {
  const k = seg(t, CUT(1), A(1) + 9.8);
  const s = g(pass(t, { house: true, gate: true }), camAt(lerp(700, 860, k), lerp(430, 520, k), lerp(1.04, 1.18, k)));
  return { svg: s + snowLayers(t, { col: '#9fb0c2' }) };
});
// 3. Inside: the desk, the logbook, the little brass counter. "...I click it."
shot(A(1) + 9.8, C_.elk, t => {
  const pr = thumbPress(t, C_.click1).press;
  const lk = lookUp(t, A(1) + 12.5, 0.9);
  const w = WS({ pal: wesPal({ warm: 1 }), head: lerp(0.18, 0.02, lk.head), face: { down: lerp(0.6, 0.1, lk.eyes) }, lean: 0.12, near: { tip: [252, -150], curl: .7, prop: 'counter', press: clamp(pr), hrot: -0.5 } });
  const s = interior(t, { outside: pass(t, {}), wes: w });
  return { svg: g(s, camAt(800, 300, push(t, A(1) + 9.8, C_.elk, 1.85, 2.08))) };
});
// 4. Quick-cut cluster (the one cluster): elk, a snowmobile, a lost skier, then the counter, still 36.
shot(C_.elk, C_.snowmo, t => {
  const k = seg(t, C_.elk, C_.snowmo);
  return { svg: g(gateView(t, { critterFront: elk(lerp(380, 640, k), 640, 0.95, lerp(380, 640, k) / (0.95 * 175)), cap: 0.2 }), camAt(640, 380, 1.05 + 0.03 * k)) + snowLayers(t) };
});
shot(C_.snowmo, C_.skier, t => {
  // v3: true scale (rider ~1.6 m against the ~6 m road) and parked up the road above the gate arm so the arm never cuts it
  const k = seg(t, C_.snowmo, C_.skier), rp = GROAD(lerp(0.45, 0.415, k));
  const sm = snowmobile(rp.x, rp.y, rp.w / 640 * 0.85, 1);
  return { svg: g(gateView(t, { critterFar: sm, critterFarY: rp.y, cap: 0.25 }), camAt(680, 380, 1.3 + 0.04 * k)) + snowLayers(t) };
});
shot(C_.skier, C_.still36, t => {
  const k = seg(t, C_.skier, C_.still36), rp = GROAD(lerp(0.3, 0.24, k));
  return { svg: g(gateView(t, { critterFar: skier(rp.x - 30, rp.y, 0.85, t * 2.4), cap: 0.3 }), camAt(700, 400, 1.2 + 0.04 * k)) + snowLayers(t) };
});
shot(C_.still36, C_.gateAnchor, t => {
  const tp = thumbPress(t, C_.click2), pr = tp.press;
  const jig = 0.14 * easeOut(seg(t, C_.click2 - 0.02, C_.click2 + 0.05)) * (1 - easeOut(seg(t, C_.click2 + 0.05, C_.click2 + 0.25)));   // units wheel kicks ~8 deg toward 37, springs back to 36
  let s = bgc('#0c0d10') + glowDot(640, 260, 260, K.sodium, 0.16, 'blur45');
  s += counterHand(640, 330, 125, 36 + jig, clamp(pr), { pal: wesPal({ warm: 0.8 }), glow: 0.8, hover: tp.hover });
  return { svg: g(s, camAt(640, 350, push(t, C_.still36, C_.gateAnchor, 1.12, 1.2))), vig: 'heavy' };
});
// 5. The gate (series anchor): steel swing arm, padlocked chain; snow builds on the arm over the winter.
shot(C_.gateAnchor, C_.cold, t => {
  const k = seg(t, C_.gateAnchor, C_.cold);
  const s = g(gateView(t, { cap: lerp(0.2, 1.0, ease(k)), gate: true }), camAt(lerp(900, 930, k), lerp(520, 540, k), lerp(2.0, 2.3, k)));
  return { svg: s + snowLayers(t, { k: 1.2 }) };
});
// 6. Cold open, flash-forward: in the dark with the lights off, watching headlights come down.
shot(C_.cold, C_.crest, t => {
  const k = seg(t, C_.cold, C_.crest), u = lerp(0.13, 0.18, k);
  const out = `<g transform="translate(-260 -230) scale(1.7)">${pass(t, { u, light: 1, blue: 0.5 })}</g>` + snowLayers(t, { k: 0.6, op: 0.7 });
  let s = windowOTS(t, { outside: out });
  const pal = wesPal({ warm: 0, rim: '#a9bfd6', rimK: 0.45 });
  s += wesBack(360, 430, 1.25, pal, { turn: 0.15 });
  s += `<g opacity="0.9">${counterHand(1010, 600, 40, 36, 0, { pal: wesPal({ warm: 0 }), dark: 0.75, glow: 0.7 })}</g>`;
  return { svg: g(s, camAt(lerp(640, 660, k), 360, lerp(1.0, 1.1, k))), vig: 'heavy' };
});
// 7. Headlights crest the switchback.
shot(C_.crest, C_.title, t => {
  const k = seg(t, C_.crest, C_.title), u = carU(t), lk = ease(seg(t, C_.crest, C_.crest + 0.6));
  const s = g(pass(t, { u, light: lk, blue: 0.4 * lk, reach: 1.4 }), camAt(lerp(250, 290, k), 300, lerp(2.4, 2.6, k)));
  return { svg: s + snowLayers(t, { k: 0.8 }) };
});
// 8. Title card.
shot(C_.title, C_.ext, t => ({ svg: g(titleCard(t, C_.title), camAt(640, 360, push(t, C_.title, C_.ext, 1.0, 1.05))), fade: 0.6 * ease(seg(t, C_.ext - 0.3, C_.ext)), bright: 1.15 }));
// 9. The gatehouse from the road above the gate: January ninth, after one in the morning.
shot(C_.ext, C_.reading, t => {
  const k = seg(t, C_.ext, C_.reading);
  const wes = wesley({ x: 780, y: 530, s: 0.3, lean: 0.2, head: 0.3, face: { down: 1 }, pal: wesPal({ warm: 1 }), legs: 'seat', near: { tip: [262, -112], curl: .2, hrot: -0.15 }, far: { tip: [246, -126], curl: .3, hrot: -0.1 } }) + P([[700, 500], [1000, 490], [1000, 520], [700, 520]], '#3a2616');
  const s = gatehouseExt(t, { lit: 1, wes }) + gate(20, 430, 470, { s: 0.75, cap: 0.6 });
  return { svg: g(s, camAt(lerp(760, 820, k), lerp(400, 420, k), lerp(1.0, 1.16, k))) + snowLayers(t), fade: 0.6 * (1 - ease(seg(t, C_.ext, C_.ext + 0.5))) };
});
// 10. Reading. He looks up: the snow outside has changed colour.
shot(C_.reading, C_.pov, t => {
  const lk = lookUp(t, C_.lookUp, 0.8), lu = lk.head;
  const blue = ease(seg(t, C_.lookUp + 0.6, C_.pov + 0.5));
  const w = WS({ pal: wesPal({ warm: 1, rim: '#9fb6d6', rimK: 0.35 * blue }), head: lerp(0.32, -0.08, lu), face: { down: 1 - lk.eyes, fear: 0.1 * clamp(lu) }, lean: lerp(0.18, 0.1, ease(seg(t, C_.lookUp + 0.1, C_.lookUp + 1.0))) });
  const s = interior(t, { outside: pass(t, { blue }), wes: w, head: 0.2 * blue, hcol: '#9fb6d6' });
  return { svg: g(s, camAt(lerp(790, 820, seg(t, C_.reading, C_.pov)), 290, push(t, C_.reading, C_.pov, 2.1, 2.35))) };
});
// 11. Through the window: bluer, brighter; two lights come around the bend on the third switchback.
shot(C_.pov, C_.card, t => {
  const k = seg(t, C_.pov, C_.card), blue = 0.55 + 0.45 * ease(seg(t, C_.pov, C_.lights));
  const lk = ease(seg(t, C_.lights - 0.6, C_.lights + 0.8));
  const out = pass(t, { u: carU(t), light: lk, blue, reach: 1.3 });
  let s = g(out, camAt(lerp(560, 380, ease(k)), lerp(330, 290, ease(k)), lerp(1.35, 1.9, k)));
  s += snowLayers(t, { k: 0.7, op: 0.8 });
  s += rect(-20, -20, W + 40, 34, '#0f1218') + rect(-20, 690, W + 40, 50, '#0f1218') + rect(-20, -20, 40, H + 40, '#0f1218') + P([[930, -20], [956, -20], [956, 740], [930, 740]], '#0f1218');
  s += P([[60, 40], [300, 40], [80, 690], [30, 690]], '#ffffff', 'opacity="0.03"');
  return { svg: s, vig: 'heavy', vigOp: 0.8 };
});
// 12. Insert: the laminated rules card, RULE 3.
shot(C_.card, C_.off, t => {
  let s = bgc('#1f150e') + P([[-60, 520], [1340, 470], [1340, 800], [-60, 800]], '#160f0a');
  s += P([[200, -40], [900, -40], [1240, 760], [40, 760]], K.sodium, 'opacity="0.1"') + glowDot(620, 330, 330, K.sodium, 0.22, 'blur45');
  s += g(rulesCard(250, 150, 780, { light: 0.62 }), 'rotate(-2 640 360)');
  return { svg: g(s, camAt(640, 350, push(t, C_.card, C_.off, 1.02, 1.1))) };
});
// 13. He turns off the lamp, the stove light, the little light over the sink; sits in the dark with the counter.
shot(C_.off, C_.hairpin, t => {
  const on = c => 1 - ease(seg(t, c, c + 0.12));
  const lamp = on(C_.sw1), stove = on(C_.sw2), sink = on(C_.sw3);
  const warm = clamp(lamp * 0.6 + stove * 0.2 + sink * 0.2);
  const rc = reachSwitches(t, 670, 418, 0.62);
  const w = WS({ pal: wesPal({ warm, rim: '#9fb6d6', rimK: 0.4 * (1 - warm) }), head: rc.head, face: { fear: 0.15 }, lean: rc.lean, near: { tip: rc.tip, curl: rc.curl, hrot: rc.hrot, prop: null }, far: { tip: [214, -134], curl: .75, prop: 'counter', propDark: 1 - warm, hrot: -0.6 } });
  const u = carU(t);
  const s = interior(t, { lamp, stove, sink, sw: [lamp, stove, sink], outside: pass(t, { u, light: 1, blue: 1, reach: 1.3 }), wes: w, head: 0.35 * (1 - warm), hcol: K.hlWhite });
  return { svg: g(s, camAt(lerp(620, 700, seg(t, C_.off, C_.hairpin)), 320, push(t, C_.off, C_.hairpin, 1.12, 1.3))), vig: warm < 0.5 ? 'heavy' : null };
});
// 14. Around the second switchback, slowly, like it's being lowered on a rope. Beams sweep the trees.
shot(C_.hairpin, C_.engine, t => {
  const k = seg(t, C_.hairpin, C_.engine), u = carU(t);
  const s = g(pass(t, { u, light: 1, blue: 0.7, reach: 1.6 }), camAt(lerp(960, 900, k), lerp(330, 345, k), lerp(2.2, 2.45, k)));
  return { svg: s + snowLayers(t, { k: 0.9 }) };
});
// 15. "I couldn't hear an engine." Close on him in the dark, gripping the counter, headlight on his face.
shot(C_.engine, C_.car, t => {
  const k = seg(t, C_.engine, C_.car);
  const w = WS({ pal: wesPal({ warm: 0.3, rim: K.hlYellow, rimK: 0.8 }), head: -0.06, lean: 0.06, face: { fear: 0.55 + 0.2 * ease(seg(t, C_.engine + 1.0, C_.engine + 2.0)) }, near: { tx: 170 + 2 * Math.sin(t * 2 * Math.PI * 6), ty: -205 + 1.5 * Math.sin(t * 2 * Math.PI * 6 + 1.1), curl: .8, prop: 'counter', propDark: 0.7, hrot: -0.7, warmSkin: 0.9, lit: 1.16 }, far: { tip: [226, -132], curl: .6, hrot: -0.2 } });   // counter in the palm, 6 Hz tremble; far hand on the desk edge
  const s = interior(t, { lamp: 0, stove: 0, sink: 0, outside: pass(t, { u: 0.43, light: 1, blue: 1 }), wes: w, head: 0.5, hcol: K.hlYellow, noShadow: true, backGlow: [690, 200] });
  return { svg: g(s, camAt(lerp(724, 730, k), lerp(236, 240, k), lerp(3.3, 3.6, k))), vig: 'heavy' };
});
// 16. The car: long and boxy, square front end, old yellowish headlights. Snow in the beams.
shot(C_.car, C_.stopShot, t => {
  const k = seg(t, C_.car, C_.stopShot);
  let s = bgc(K.sky) + P([[-80, 300], [300, 240], [700, 280], [1100, 230], [1360, 270], [1360, 420], [-80, 420]], K.peak) + rect(-80, 400, W + 160, 420, K.hill);
  const tc = { d: K.treeD, m: K.treeM, s: K.treeS };
  for (let i = 0; i < 26; i++) { const x = -60 + i * 58 + (i * 37 % 23), y = 420 + (i * 53 % 17); s += pine(x, y, 180 + (i * 29 % 90), tc, i + 900); }
  s += P([[-80, 470], [1360, 450], [1360, 800], [-80, 800]], K.road);
  const cx = lerp(700, 520, k), cy = 560 + Math.sin(t * 2 * Math.PI * 0.9) * 1.0, sc = 1.05, lc = K.hlYellow;   // keeps creeping ('lowered on a rope'), stops only in the next shot
  const b1 = [[cx + 30 * sc, cy - 62 * sc], [cx + 120 * sc, cy - 60 * sc], [cx - 300, 820], [cx - 900, 820], [cx - 900, cy - 40]];
  s += P(b1, lc, 'opacity="0.1"') + P([[cx + 20, cy - 60], [cx + 140, cy - 58], [cx - 200, 820], [cx - 600, 820]], lc, 'opacity="0.08"');
  s += P([[cx - 30, cy + 10], [cx + 160, cy + 6], [cx - 140, 820], [cx - 760, 820]], lc, 'opacity="0.12"');
  s += car34(cx, cy, sc, { light: 1, lcol: lc, wheel: -(cx - 700) / (34 * sc) });
  const id = uid('cb');
  s += `<clipPath id="${id}">${P(b1, '#fff')}</clipPath><g clip-path="url(#${id})">${snow(t, { n: 220, seed: 61, size: 1.8, speed: 44, wind: -10, col: lc, op: 0.85 })}${snow(t, { n: 60, seed: 62, size: 3, speed: 80, wind: -18, col: '#fff3cc', op: 0.8 })}</g>`;
  return { svg: g(s, camAt(lerp(600, 560, k), 430, lerp(1.0, 1.12, k))) + snowLayers(t, { k: 0.7 }), vig: 'heavy', vigOp: 0.8 };
});
// 17. About a hundred yards above the gate, it stopped. It sat there. Lights on.
shot(C_.stopShot, C_.beams, t => {
  const k = seg(t, C_.stopShot, C_.beams), d = lerp(0.74, 0.62, easeOut(seg(t, C_.stopShot, C_.stop)));
  const s = g(gateView(t, { car: { d, light: 1, lcol: K.hlYellow }, cap: 0.7 }), camAt(lerp(660, 680, k), lerp(400, 405, k), lerp(1.08, 1.2, k)));
  return { svg: s + snowLayers(t) };
});
// 18. Hero: the snow kept falling through the beams. (dedicated close composition, front view)
shot(C_.beams, C_.dim, t => {
  const k = seg(t, C_.beams, C_.dim), lc = K.hlYellow;
  let s = bgc(K.sky) + P([[-80, 260], [260, 200], [640, 240], [1000, 190], [1360, 230], [1360, 360], [-80, 360]], K.peak) + rect(-80, 340, W + 160, 500, K.hill);
  const tc = { d: K.treeD, m: K.treeM, s: K.treeS };
  for (let i = 0; i < 34; i++) { const x = -60 + i * 42 + (i * 37 % 19), y = 352 + (i * 53 % 13); if (x > 470 && x < 820) continue; s += pine(x, y, 150 + (i * 29 % 80), tc, i + 1200); }
  for (let i = 0; i < 9; i++) { const x = 480 + i * 40, y = 345; s += pine(x, y, 70 + (i * 17 % 30), tc, i + 1300); }
  s += P([[560, 350], [720, 350], [1240, 800], [40, 800]], K.road);
  const cx = 640, cy = 430, sc = 1.05;
  const b1 = [[cx - 98 * sc, cy - 58 * sc], [cx - 46 * sc, cy - 58 * sc], [cx + 120, 820], [cx - 900, 820]];
  const b2 = [[cx + 46 * sc, cy - 58 * sc], [cx + 98 * sc, cy - 58 * sc], [cx + 900, 820], [cx - 120, 820]];
  s += P(b1, lc, 'opacity="0.11"') + P(b2, lc, 'opacity="0.11"');
  s += P([[cx - 110, cy + 4], [cx + 110, cy + 4], [cx + 420, 800], [cx - 420, 800]], lc, 'opacity="0.16"');
  s += carFront(cx, cy, sc, { light: 1, lcol: lc });
  const id = uid('hb');
  s += `<clipPath id="${id}">${P(b1, '#fff')}${P(b2, '#fff')}</clipPath><g clip-path="url(#${id})">` +
    snow(t, { n: 380, seed: 71, size: 1.5, speed: 38, wind: 8, col: lc, op: 0.9 }) + snow(t, { n: 120, seed: 72, size: 2.6, speed: 66, wind: 14, col: '#fff1c4', op: 0.9 }) + snow(t, { n: 30, seed: 73, size: 4.2, speed: 120, wind: 20, col: '#fff6dc', op: 0.8 }) + '</g>';
  return { svg: g(s, camAt(640, lerp(420, 410, k), lerp(1.0, 1.16, k))) + snowLayers(t, { k: 0.8 }), vig: 'heavy', vigOp: 0.85 };
});
// 19. The headlights die: white, to yellow, to orange, to nothing. (from inside, over his shoulder)
shot(C_.dim, C_.dark, t => {
  const k = seg(t, C_.dim, C_.dark), lk = hlLevel(t), lc = hlColour(lk);
  const out = `<g transform="translate(-150 -120) scale(1.25)">${gateView(t, { car: { d: 0.62, light: lk, lcol: lc }, cap: 0.7 })}</g>` + snowLayers(t, { k: 0.6, op: 0.6 + 0.4 * lk });
  const dimOut = `<g>${out}${rect(-100, -100, W + 200, H + 200, '#05070a', `opacity="${(0.55 * (1 - lk)).toFixed(3)}"`)}</g>`;
  let s = windowOTS(t, { outside: dimOut });
  s += wesBack(330, 440, 1.25, wesPal({ warm: 0, rim: lc, rimK: 0.6 * lk }), { turn: 0.1 });
  s += `<g opacity="0.9">${counterHand(1010, 600, 40, 36, 0, { pal: wesPal({ warm: 0 }), dark: 0.75, glow: 0.7 })}</g>`;
  return { svg: g(s, camAt(lerp(640, 700, k), lerp(360, 340, k), lerp(1.05, 1.2, k))), vig: 'heavy' };
});
// 20. Then there was just the dark, and the snow.
shot(C_.dark, C_.noclick, t => {
  const k = seg(t, C_.dark, C_.noclick);
  const s = g(gateView(t, { cap: 0.75 }), camAt(700, 420, lerp(1.3, 1.4, k))) + rect(-100, -100, W + 200, H + 200, '#04060a', 'opacity="0.62"');
  return { svg: s + snowLayers(t, { k: 1.3, col: '#7d8fa3' }), vig: 'heavy' };
});
// 21. He didn't click the counter. (thumb over the plunger, held) -> dip to black (time jump)
shot(C_.noclick, C_.morning, t => {
  const k = seg(t, C_.noclick, C_.dip0);
  const hv = 1 - 0.55 * ease(seg(t, C_.noclick + 0.8, C_.noclick + 2.2));
  let s = bgc('#07090c') + P([[700, -40], [1340, -40], [1340, 300], [800, 760], [300, 760]], '#6f8fb0', 'opacity="0.06"');
  s += counterHand(640, 340, 125, 36, 0, { pal: wesPal({ warm: 0 }), dark: 0.55, hover: hv, glow: 1 });
  return { svg: g(s, camAt(640, 330, lerp(1.1, 1.24, k))), vig: 'heavy', fade: ease(seg(t, C_.dip0, C_.morning)) };
});
// v3: start 0.015 further down the leg so the 13.75 s walk ends before the hairpin (heading stays within 26->14 deg, no turn mid-stance)
const WALK22_U0 = 0.92;
// Shot 22 staging: drop the pines standing in front of (below) the stretch of road he walks whose canopy would cover his
// body, feet or the fresh boot prints, so the walk and the foot contacts read against the pale road (Warden J: readable walk).
const WALK22_SKIP = (() => {
  const U0 = WALK22_U0, wsz = 0.055, uEnd = U0 - WALK_SPEED * 14.5 * wsz / ROAD.total, pts = [];
  for (let u = Math.min(0.995, U0 + 0.02); u >= uEnd - 0.01; u -= 0.0015) pts.push(roadAt(u));
  const fig = 900 * wsz + 6;   // head-to-boot height on screen plus a margin
  return tr => pts.some(p => {
    if (tr.y <= p.y + 1) return false;                  // behind the road: drawn under him anyway
    const y0 = p.y - fig, y1 = p.y + 6, top = tr.y - tr.h;
    if (top > y1) return false;
    if (tr.y < y0) return false;
    const hw = 0.6 * (Math.min(y1, tr.y) - top);   // canopy half-width at the lowest overlapping row
    return Math.abs(tr.x - p.x) < hw + 16;
  });
})();
// World-anchored snow on the walked stretch of road: wind ripples (light) and packed patches (dark), laid along the road
// direction. They give the eye a ground to read his planted feet against whenever the camera moves (Warden rule 38).
const WALK22_SNOW = (() => {
  const r = rng(2209); let q = '';
  for (let u = 0.70; u < 0.995; u += 0.0011) {
    const p = roadAt(u), w = ROADW(p.y), nx = -p.hy, ny = p.hx, off = (r() - 0.5) * 0.8 * w, L = 3 + r() * 6, T = 0.5 + r() * 0.9;
    const cx = p.x + nx * off, cy = p.y + ny * off * 0.9, dk = r() < 0.5;
    q += P([[cx - p.hx * L, cy - p.hy * L], [cx + nx * T, cy + ny * T], [cx + p.hx * L, cy + p.hy * L], [cx - nx * T * 0.6, cy - ny * T * 0.6]], dk ? '#7f8b95' : '#c9d1d6', `opacity="${(dk ? 0.45 : 0.55).toFixed(2)}"`);
  }
  return q;
})();
// 22. Morning. He walks up the road with a shovel. No car. No tracks. Reveal pan up the smooth road.
shot(C_.morning, C_.write, t => {
  // distance walked (rig units) drives the cycle, so planted feet stay locked to the road. He walks the long, shallow
  // switchback leg (side-on to camera), so the side-view rig reads true; the knees bend toward the way he faces (left, mirrored).
  const wsz = 0.055, W22 = SNOW_WALK, d = WALK_SPEED * (t - C_.morning), U0 = WALK22_U0;
  const u = U0 - d * wsz / ROAD.total, p = roadAt(u);
  let s = pass(t, { day: 1, skip: WALK22_SKIP }) + WALK22_SNOW;
  s += bootPrints(d, U0, wsz, 0.995, '#5d6874');
  if (WESDBG) s += `<circle class="dbgpt" data-k="root" cx="${p.x.toFixed(3)}" cy="${(p.y - 1).toFixed(3)}" r="0.01" fill="none"/>`;
  if (WESDBG) for (let i = 0; i < 40; i++) { const g0 = roadAt(U0 - i * 0.004); s += `<circle class="dbgpt" data-k="ground:${i}" cx="${g0.x.toFixed(3)}" cy="${(g0.y + 1).toFixed(3)}" r="0.01" fill="none"/>`; }   // world anchors on the road (debug only)
  s += P(facetEll(p.x + 6, p.y + 2, 18, 3.5, 8), '#8996a2', 'opacity="0.8"');
  s += `<g transform="translate(${f1(p.x)} ${f1(p.y - 1)}) scale(-1 1)">` + wesley({ x: 0, y: -WES.G * wsz, s: wsz, lean: 0.2, head: 0.12, face: { down: 0.4 }, pal: wesPal({ warm: 0, day: 1 }), walk: Object.assign({ d, fx: p.hx, fy: -p.hy }, W22), shovel: true, day: 1, dbg: 'walk22', dbgT: [p.x, p.y - 1, -1] }) + '</g>';
  // v3 (Warden v2 walk-foot-slide): the camera no longer tracks him. It is locked on the middle of his first ~4 s of road, so he
  // walks through frame over a static, textured road (feet locked to it), then the crane pull takes over from that locked framing.
  const r = ease(seg(t, C_.noTracks - 0.3, C_.write - 1.0)), c0 = roadAt(U0 - WALK_SPEED * 1.9 * wsz / ROAD.total);
  const cx = lerp(c0.x - 20, 520, r), cy = lerp(c0.y - 30, 470, r), sc = lerp(3.2, 1.55, r);
  const bright = lerp(0.70, 0.74, ease(seg(t, C_.morning + 4.5, C_.morning + 6.5)));   // first 5 s of the morning under the 85 cap
  return { svg: g(s, camAt(cx, cy, sc)) + snowLayers(t, { k: 0.25, col: '#e6ecf0', op: 0.7 }), fade: 1 - ease(seg(t, C_.morning, C_.morning + 0.9)), bright, vig: 'heavy', vigOp: 0.35 };
});
// 23. He writes in the log: January ninth. Headlights. Did not reach gate.
shot(C_.write, C_.log, t => {
  const k = seg(t, C_.write, C_.log), wp = writePath(t - C_.write);
  const w = WS({ pal: wesPal({ warm: 0, day: 1, rim: '#e6eef3', rimK: 0.45 }), head: 0.3 + wp.head, face: { down: 1 }, lean: 0.24, near: { tip: wp.tip, curl: .5, prop: 'pen', hrot: -0.3 }, far: { tip: [262, -138], curl: .2, hrot: -0.3 } });   // off hand holds the page above the line
  const s = interior(t, { lamp: 0, stove: 0, sink: 0, day: 1, outside: pass(t, { day: 1 }), wes: w, noShadow: true, dayKey: true });
  return { svg: g(s, camAt(lerp(790, 805, k), 300, lerp(2.0, 2.25, k))), bright: 0.92 };
});
// 24. The logbook: the same entry, down the page, in older inks. Hold. Cut to black.
const ENTRY = 'JAN 9 - HEADLIGHTS. DID NOT REACH GATE.';
const INKS = [
  { col: '#1b2232', seed: 101, slant: 0, wt: 1.35 },
  { col: '#22305a', seed: 211, slant: -9, wt: 1.25, jit: 0.24, rot: 2 },
  { col: '#36476d', seed: 223, slant: -9, wt: 1.2, jit: 0.26, rot: 2 },
  { col: '#4a3a2a', seed: 239, slant: -10, wt: 1.2, jit: 0.26, rot: 2 },
  { col: '#5a4632', seed: 251, slant: -8, wt: 1.15, jit: 0.28, rot: 2.4 },
  { col: '#5e5444', seed: 263, slant: -9, wt: 1.1, jit: 0.28, rot: 2.4 },
  { col: '#66604f', seed: 277, slant: -10, wt: 1.05, jit: 0.3, rot: 2.6 },
  { col: '#6e695c', seed: 281, slant: -9, wt: 1.0, jit: 0.3, rot: 2.6 },
];
shot(C_.log, C_.end + 1, t => {
  const ent = INKS.map(e => Object.assign({ txt: ENTRY, k: 1 }, e));
  let s = bgc('#16110c') + glowDot(560, 300, 420, '#c9d3da', 0.14, 'blur45');
  s += P([[100, -60], [1100, -60], [1300, 800], [-60, 800]], '#dfe8ee', 'opacity="0.04"');
  s += logPage(130, 40, 1020, 640, ent, { light: 0.36, lineH: 66, cap: 30 });
  const d1 = ease(seg(t, C_.yb1 - 0.4, C_.same)), pull = ease(seg(t, C_.same - 0.2, C_.same + 1.6));
  const cy = lerp(lerp(210, 470, d1), 370, pull), sc = lerp(lerp(1.3, 1.24, d1), 1.02, pull) + 0.04 * seg(t, C_.same + 1.6, C_.end);
  const cx = lerp(650, 640, pull);
  return { svg: g(s, camAt(cx, cy, sc)), fade: t >= C_.black ? 1 : 0, bright: 1.1 };
});

function renderScene(t) {
  for (const sh of SHOTS) if (t >= sh.a && t < sh.b) { const r = sh.fn(t); return typeof r === 'string' ? { svg: r } : r; }
  return { svg: bgc('#000') };
}

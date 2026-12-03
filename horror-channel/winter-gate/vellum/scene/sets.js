// THE WINTER GATE: the gatehouse (interior + exterior) and the over-the-shoulder window set.
'use strict';

// ---------- interior: one room, one-point perspective, VP (520,250); the big front window is on the right wall ----------
const VPX = 520, VPY = 250;
const RW = { top: x => 110 - (x - 860) * 0.4118, bot: x => 470 + (x - 860) * 0.647 };
const rwAt = (x, f) => RW.top(x) + (RW.bot(x) - RW.top(x)) * f;           // point on the right wall at height fraction f (0 top .. 1 floor)
const LW = { top: x => 110 + (170 - x) * -0.4, bot: x => 470 + (170 - x) * 0.6286 };
const deskIn = (x, d = 0.35) => VPX + (x - VPX) * (1 - d);                // pull a right-wall point into the room by desk depth
const WIN = [[900, rwAt(900, .15)], [1232, rwAt(1232, .15)], [1232, rwAt(1232, .52)], [900, rwAt(900, .52)]];

// st: {lamp, stove, sink (0..1 each), day (0..1), outside: svg (pass space), wes: wesley opts (hip etc.) or null,
//      head (0..1 headlight light through the window), hcol, log (bool), cnt (bool)}
function interior(t, st) {
  const lamp = st.lamp ?? 1, stove = st.stove ?? 1, sink = st.sink ?? 1, day = st.day ?? 0, hk = st.head ?? 0;
  const warm = clamp(lamp * 0.6 + stove * 0.2 + sink * 0.2);
  const col = (lit, dark, dayc) => mixc(mixc(dark, lit, warm), dayc, day);
  const wall = col('#563c27', '#121821', '#434b53'), wall2 = col('#3f2b1c', '#0e131a', '#363e46'), seam = col('#2d1f15', '#0b0f15', '#30373e');
  const floor = col('#2f241b', '#0c0f14', '#2c3237'), ceil = col('#2a1d14', '#090c11', '#2b3137');
  const rwall = col('#4a3322', '#10151d', '#3c444b'), lwall = col('#3e2a1b', '#0d1218', '#353d44');
  const wood = col('#5a3e26', '#151a20', '#5a6067'), wood2 = col('#3a2818', '#0d1116', '#40474e'), wood3 = col('#7a5634', '#1c232b', '#6d747a');
  const iron = col('#1f1b19', '#08090b', '#2c3034');
  let s = rect(-80, -260, W + 160, H + 400, wall);
  // back wall planks
  for (let i = 0; i < 9; i++) { const x = 170 + i * 77; s += P([[x, 110], [x + 3, 110], [x + 3, 470], [x, 470]], seam); }
  s += P([[170, 110], [860, 110], [1340, -88], [-60, -88]], ceil);
  s += P([[170, 110], [170, 470], [-60, 615], [-60, 18]], lwall);
  s += P([[860, 110], [1340, -88], [1340, 781], [860, 470]], rwall);
  s += P([[170, 470], [860, 470], [1340, 781], [1340, 900], [-60, 900], [-60, 615]], floor);
  for (let i = 0; i < 7; i++) { const x0 = 170 + i * 115; s += P([[x0, 470], [x0 + 2, 470], [VPX + (x0 + 2 - VPX) * 3.6, 900], [VPX + (x0 - VPX) * 3.6, 900]], seam, 'opacity="0.6"'); }
  // door on the back wall
  s += P([[590, 205], [700, 205], [700, 470], [590, 470]], wall2) + P([[600, 215], [690, 215], [690, 470], [600, 470]], wood2) + P(facetEll(680, 345, 4, 4, 6), wood3);
  // kitchenette on the back wall (left): cabinet, counter, sink; small light over the sink
  s += P([[190, 360], [420, 360], [420, 470], [190, 470]], wood2) + P([[184, 350], [426, 350], [426, 362], [184, 362]], wood3);
  s += P([[250, 352], [340, 352], [334, 360], [256, 360]], iron) + P([[300, 330], [306, 330], [306, 352], [300, 352]], '#5a5e62') + P([[300, 330], [318, 330], [318, 334], [300, 334]], '#5a5e62');
  s += P([[200, 180], [410, 180], [410, 250], [200, 250]], wood2) + P([[200, 250], [410, 250], [410, 254], [200, 254]], wood3);
  s += P([[260, 254], [350, 254], [348, 262], [262, 262]], mixc('#3a3a36', '#ffd98a', sink));
  if (sink > 0.01) { s += P([[262, 262], [348, 262], [400, 350], [210, 350]], K.sodium, `opacity="${(0.16 * sink).toFixed(3)}"`); s += glowDot(305, 266, 30, K.sodium, 0.5 * sink, 'blur8'); }
  // woodstove against the left wall + stovepipe; the stove light is the hooded lamp above it
  s += P([[40, 450], [150, 440], [150, 560], [40, 585]], iron) + P([[150, 440], [200, 450], [200, 545], [150, 560]], shade(iron, 0.7)) + P([[40, 450], [150, 440], [200, 450], [92, 462]], shade(iron, 1.4));
  s += P([[60, 480], [120, 474], [120, 530], [60, 540]], shade(iron, 0.6)) + P([[66, 515], [114, 510], [114, 516], [66, 521]], mixc('#2a1810', '#7a3a1a', warm * 0.6));
  s += P([[110, 140], [126, 136], [126, 446], [110, 448]], iron);
  s += P([[64, 200], [100, 192], [104, 214], [58, 224]], iron) + P([[66, 222], [100, 214], [98, 218], [68, 226]], mixc('#3a3a36', '#ffd98a', stove));
  if (stove > 0.01) { s += P([[66, 224], [100, 216], [170, 440], [20, 470]], K.sodium, `opacity="${(0.14 * stove).toFixed(3)}"`); s += glowDot(84, 222, 28, K.sodium, 0.5 * stove, 'blur8'); }
  // window: outside view clipped into the frame
  const wid = uid('win');
  s += `<clipPath id="${wid}">${P(WIN, '#fff')}</clipPath>`;
  const out = st.outside || '';
  s += `<g clip-path="url(#${wid})">${rect(880, -60, 400, 460, '#0e131c')}<g transform="translate(${1066 - 640 * 0.44} ${208 - 400 * 0.44}) scale(0.44)">${out}</g>`;
  s += snow(t, { n: 60, seed: 5, x0: 880, y0: 40, w: 380, h: 330, size: 1.4, speed: 30, wind: 8, col: '#a5b6c8', op: 0.7 }) + '</g>';
  // glass: warm reflection of the lamp when lit
  if (lamp > 0.01) s += P([[1000, rwAt(1000, .2)], [1040, rwAt(1040, .18)], [1010, rwAt(1010, .45)], [975, rwAt(975, .46)]], K.sodium, `opacity="${(0.08 * lamp).toFixed(3)}"`);
  // frame + mullion
  const fr = wood2, mx = 1066;
  s += P([[892, rwAt(892, .13)], [1240, rwAt(1240, .13)], [1240, rwAt(1240, .15)], [892, rwAt(892, .15)]], fr);
  s += P([[892, rwAt(892, .52)], [1240, rwAt(1240, .52)], [1240, rwAt(1240, .56)], [892, rwAt(892, .56)]], fr);
  s += P([[892, rwAt(892, .13)], [904, rwAt(904, .13)], [904, rwAt(904, .56)], [892, rwAt(892, .56)]], fr);
  s += P([[mx - 6, rwAt(mx - 6, .15)], [mx + 8, rwAt(mx + 8, .15)], [mx + 8, rwAt(mx + 8, .52)], [mx - 6, rwAt(mx - 6, .52)]], fr);
  // switch plate (three switches: lamp, stove light, sink light) on the wall beside the window
  const sw = st.sw ?? [lamp, stove, sink];
  s += P([[868, rwAt(868, .5)], [890, rwAt(890, .5)], [890, rwAt(890, .6)], [868, rwAt(868, .6)]], col('#7a6c56', '#1f242b', '#6d757c'));
  sw.forEach((v, i) => { const y = rwAt(872 + i * 6, .52); s += P([[872 + i * 6, y + (v > 0.5 ? 0 : 6)], [875 + i * 6, y + (v > 0.5 ? 0 : 6)], [875 + i * 6, y + (v > 0.5 ? 6 : 12)], [872 + i * 6, y + (v > 0.5 ? 6 : 12)]], '#1a1a1a'); });
  // window light falling into the room (cool when the room is dark; headlight-coloured when the car's lights hit)
  const cool = (1 - warm) * (1 - day);
  if (cool > 0.02) s += P([[900, rwAt(900, .52)], [1232, rwAt(1232, .52)], [760, 760], [430, 560]], '#6f8fb0', `opacity="${(0.07 * cool).toFixed(3)}"`);
  if (hk > 0.01) s += P([[900, rwAt(900, .15)], [1232, rwAt(1232, .15)], [1232, rwAt(1232, .52)], [520, 640], [300, 470]], st.hcol || K.hlWhite, `opacity="${(0.09 * hk).toFixed(3)}"`);
  if (day > 0.01) s += P([[900, rwAt(900, .52)], [1232, rwAt(1232, .52)], [760, 760], [430, 560]], '#dfe8ee', `opacity="${((st.dayKey ? 0.12 : 0.08) * day).toFixed(3)}"`);
  if (st.backGlow) s += glowDot(st.backGlow[0], st.backGlow[1], 90, '#5f7d9e', 0.55, 'blur45');
  // desk under the window: front face, then Wesley's legs, then top, then his upper body
  const dA = [880, rwAt(880, .6)], dB = [1340, rwAt(1340, .6)], dC = [deskIn(1340), dB[1]], dD = [deskIn(880), dA[1]];
  s += P([dD, dC, [dC[0], RW.bot(1340) + 30], [dD[0], RW.bot(880) + 12]], wood2);
  s += P([[dD[0] + 30, dD[1] + 30], [dC[0] - 40, dC[1] + 40], [dC[0] - 40, RW.bot(1340)], [dD[0] + 30, RW.bot(880)]], col('#1d140d', '#07090c', '#2b3136'));
  // chair (behind him)
  const w = st.wes;
  if (w) {
    const cx = w.x, cy = w.y, cs = w.s;
    s += P([[cx - 80 * cs, cy - 300 * cs], [cx - 60 * cs, cy - 300 * cs], [cx - 50 * cs, cy + 230 * cs], [cx - 70 * cs, cy + 230 * cs]], wood2);
    // big flat cast shadow on the back wall from the desk lamp (in front of him)
    // cast shadow projected from the lamp bulb onto the back wall: a central projection (scale about the bulb), so parts above
    // the bulb (head) land higher and larger, and the hands, near the bulb's height, land level with or below themselves
    const LBx = 976, LBy = rwAt(1010, .6) + 18 - 62, PK = 1.45;
    if (lamp > 0.01 && !st.noShadow) s += `<g opacity="${(0.32 * lamp).toFixed(3)}" transform="translate(${LBx} ${f1(LBy)}) scale(${PK}) translate(${-LBx} ${f1(-LBy)})">${wesley(Object.assign({}, w, { dbg: null, pal: wesPalFlat('#1d130c'), part: 'upper', near: Object.assign({}, w.near, { prop: w.near && w.near.prop === 'pen' ? 'pen' : null }) }))}</g>`;
    s += wesley(Object.assign({}, w, { part: 'legs' }));
    s += P([[cx - 50 * cs, cy - 10 * cs], [cx + 70 * cs, cy - 10 * cs], [cx + 70 * cs, cy + 12 * cs], [cx - 50 * cs, cy + 12 * cs]], wood3);
    s += P([[cx + 40 * cs, cy + 10 * cs], [cx + 56 * cs, cy + 10 * cs], [cx + 56 * cs, cy + 230 * cs], [cx + 40 * cs, cy + 230 * cs]], wood2);
  }
  s += P([dA, dB, dC, dD], wood) + P([dD, dC, [dC[0], dC[1] + 14], [dD[0], dD[1] + 8]], wood3);
  // desk props: green logbook, the lamp
  if (st.log !== false) {
    const lx = 830, ly = dA[1] + 8;
    s += P([[lx - 70, ly + 2], [lx + 60, ly + 4], [lx + 90, ly + 34], [lx - 60, ly + 32]], K.green2) + P([[lx - 64, ly], [lx + 56, ly + 2], [lx + 84, ly + 28], [lx - 56, ly + 27]], mixc(mixc('#5a5446', '#c2b694', warm), '#a4a8a8', day));
    s += P([[lx - 4, ly + 1], [lx + 2, ly + 1], [lx + 16, ly + 28], [lx + 10, ly + 28]], '#8a8070', 'opacity="0.6"');
    for (let i = 0; i < 4; i++) s += P([[lx - 50 + i * 3, ly + 6 + i * 5], [lx - 12 + i * 3, ly + 6 + i * 5], [lx - 11 + i * 3, ly + 8 + i * 5], [lx - 49 + i * 3, ly + 8 + i * 5]], '#2a2c36', 'opacity="0.55"');
  }
  const Lx = 1010, Ly = rwAt(1010, .6) + 18;
  s += P([[Lx - 30, Ly + 8], [Lx + 30, Ly + 8], [Lx + 24, Ly - 2], [Lx - 24, Ly - 2]], iron) + P([[Lx - 3, Ly - 2], [Lx + 3, Ly - 2], [Lx - 20, Ly - 90], [Lx - 26, Ly - 88]], iron);
  s += P([[Lx - 60, Ly - 98], [Lx - 18, Ly - 112], [Lx + 2, Ly - 76], [Lx - 72, Ly - 60]], col('#2e3a30', '#0c1012', '#3a4446'));
  s += P([[Lx - 72, Ly - 60], [Lx + 2, Ly - 76], [Lx - 4, Ly - 70], [Lx - 66, Ly - 56]], mixc('#3a3a36', '#ffd98a', lamp));
  if (lamp > 0.01) {
    s += P([[Lx - 70, Ly - 58], [Lx, Ly - 74], [Lx + 150, Ly + 70], [Lx - 230, Ly + 60]], K.sodium, `opacity="${(0.2 * lamp).toFixed(3)}"`);
    s += glowDot(Lx - 34, Ly - 62, 60, K.sodium, 0.55 * lamp);
  }
  if (st.dayKey) s += P([[1000, rwAt(1000, .6)], [1180, rwAt(1180, .6)], [880, 470], [700, 420]], '#eef4f8', `opacity="${(0.12 * day).toFixed(3)}"`);
  if (w) s += wesley(Object.assign({}, w, { part: 'upper' }));
  if (w && st.dayKey) s += `<g opacity="0.16" transform="translate(-14 10)">${wesley(Object.assign({}, w, { dbg: null, pal: wesPalFlat('#2a323a'), part: 'arm' }))}</g>`;   // soft arm shadow on the page, away from the window
  return s;
}

// ---------- over-the-shoulder: Wesley in the dark, facing the big window ----------
// st: {outside: svg in screen space (drawn behind the window), pal, cnt (counter in hand), fr (frame colour), turn}
function windowOTS(t, st) {
  let s = rect(-80, -80, W + 160, H + 160, '#0b0e13');
  const wx0 = 120, wy0 = 70, wx1 = 1200, wy1 = 560;
  const id = uid('ots');
  s += `<clipPath id="${id}"><rect x="${wx0}" y="${wy0}" width="${wx1 - wx0}" height="${wy1 - wy0}"/></clipPath>`;
  s += `<g clip-path="url(#${id})">${st.outside}</g>`;
  const fr = st.fr || '#10141a', fr2 = '#191f27';
  s += rect(-80, -80, W + 160, wy0 + 80, fr) + rect(-80, wy1, W + 160, 300, fr) + rect(-80, -80, wx0 + 80, H + 160, fr) + rect(wx1, -80, 300, H + 160, fr);
  s += rect(wx0 - 14, wy0 - 14, wx1 - wx0 + 28, 14, fr2) + rect(wx0 - 14, wy1, wx1 - wx0 + 28, 18, fr2) + rect(652, wy0, 18, wy1 - wy0, fr2);
  // desk edge + logbook silhouette
  s += P([[-80, 600], [1360, 590], [1360, 800], [-80, 800]], '#0e1116') + P([[-80, 596], [1360, 586], [1360, 600], [-80, 610]], '#1a2029');
  s += P([[820, 604], [1010, 600], [1030, 640], [800, 646]], '#141c18');
  if (st.glass) s += P([[wx0, wy0], [wx0 + 300, wy0], [wx0 + 80, wy1], [wx0, wy1]], '#ffffff', `opacity="${st.glass}"`);
  return s;
}

// ---------- exterior: the gatehouse seen from the road above the gate (the car's point of view) ----------
// o: {lit (0..1 window), wes (svg of him inside, in window coords), day, snowCap}
function gatehouseExt(t, o = {}) {
  const lit = o.lit ?? 1, day = o.day ?? 0, pc = (a, b) => mixc(a, b, day);
  let s = rect(-80, -80, W + 160, H + 160, pc(K.sky, K.mSky));
  s += P([[-80, 250], [200, 170], [520, 210], [800, 150], [1100, 200], [1360, 170], [1360, 340], [-80, 340]], pc(K.peak, '#7d8994'));
  s += rect(-80, 300, W + 160, 500, pc(K.hill, K.mSnow2));
  const tc = { d: pc(K.treeD, K.mTreeD), m: pc(K.treeM, K.mTreeM), s: pc(K.treeS, K.mTreeS) };
  for (let i = 0; i < 46; i++) { const x = -40 + i * 30 + (i * 37 % 17), y = 330 + (i * 53 % 23); s += pine(x, y, 120 + (i * 29 % 60), tc, i + 600); }
  // road down past the house on the left, snowbanks
  s += P([[60, 330], [300, 330], [520, 800], [-200, 800]], pc('#3a4757', '#dde3e7'));
  // light spill from the window onto the snow
  if (lit > 0.01) s += P([[700, 560], [1010, 560], [1180, 800], [560, 800]], K.sodium, `opacity="${(0.2 * lit).toFixed(3)}"`);
  // house: front wall facing us (the big window), side wall, roof with snow, stovepipe
  const wallc = pc('#231f1c', '#4b4743'), wall2 = pc('#171412', '#3a3632');
  s += P([[1060, 300], [1150, 280], [1150, 540], [1060, 560]], wall2);
  s += P([[640, 300], [1060, 300], [1060, 560], [640, 560]], wallc);
  for (let i = 0; i < 6; i++) s += rect(640, 318 + i * 42, 420, 2, pc('#1a1715', '#3e3a37'));
  s += P([[612, 310], [850, 196], [1088, 310], [1062, 318], [850, 214], [638, 318]], pc('#141110', '#3a3532'));
  s += P([[600, 312], [850, 186], [870, 190], [626, 318]], pc('#4d5d70', '#e3e8eb')) + P([[850, 186], [1100, 306], [1160, 286], [920, 168]], pc('#3a4858', '#c9d1d6')) + P([[870, 190], [1100, 306], [1080, 312], [858, 204]], pc('#56687c', '#eef1f3'));
  s += P([[960, 150], [980, 150], [980, 230], [960, 232]], '#0f0f10');
  // big window: warm interior (desk lamp, him at the desk), mullion, frame
  const wx = 700, wy = 360, ww = 300, wh = 150;
  const id = uid('ghw');
  s += `<clipPath id="${id}"><rect x="${wx}" y="${wy}" width="${ww}" height="${wh}"/></clipPath>`;
  let inside = rect(wx, wy, ww, wh, mixc('#141922', '#7a5228', lit)) + rect(wx, wy + wh * .72, ww, wh * .28, mixc('#0e1218', '#4a3018', lit));
  if (lit > 0.01) inside += glowDot(wx + ww * .7, wy + wh * .55, 80, K.sodium, 0.6 * lit);
  inside += o.wes || '';
  s += `<g clip-path="url(#${id})">${inside}</g>`;
  s += rect(wx - 10, wy - 10, ww + 20, 10, pc('#2c2118', '#5a524a')) + rect(wx - 10, wy + wh, ww + 20, 12, pc('#2c2118', '#5a524a')) + rect(wx + ww / 2 - 5, wy, 10, wh, pc('#2c2118', '#5a524a')) + rect(wx - 10, wy, 10, wh, pc('#2c2118', '#5a524a')) + rect(wx + ww, wy, 10, wh, pc('#2c2118', '#5a524a'));
  s += P([[wx + ww + 10, wy + wh + 12], [wx + ww + 20, wy + wh + 2], [wx + ww + 20, wy - 2], [wx + ww + 10, wy - 10]], pc('#1a1410', '#4a423a'));
  if (lit > 0.01) s += glowDot(wx + ww / 2, wy + wh / 2, 160, K.sodium, 0.22 * lit, 'blur45');
  // door at the right of the front wall
  s += P([[1018, 380], [1052, 380], [1052, 560], [1018, 560]], pc('#120f0d', '#36322e'));
  // ground shadow under the house
  s += P([[620, 560], [1160, 540], [1220, 580], [600, 590]], pc('#1a2029', '#8d99a4'), 'opacity="0.8"');
  return s;
}

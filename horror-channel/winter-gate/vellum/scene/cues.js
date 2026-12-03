// Cue sheet: every cut and sync point is derived from the narration timing (VO, from vo/timing.json),
// so picture and sound (audio.py reads cues.json, dumped from this file) can't drift apart.
// Local offsets inside a paragraph were measured from the clips' internal pauses (gaps.py).
'use strict';
const A = i => VO.paras[i].start, E = i => VO.paras[i].end;
const CUT = i => A(i) - 0.18;           // cuts land just before a new sentence
const CUES = {
  end: VO.total,
  click0: 1.55,                          // cold open: 35 -> 36
  click1: A(1) + 18.15,                  // "...I click it."
  elk: A(2) - 0.18, snowmo: A(2) + 1.22, skier: A(2) + 1.98, still36: E(2) + 0.12, click2: E(2) + 0.55,
  gateAnchor: CUT(3), cold: CUT(4), crest: E(4) + 0.2, title: E(4) + 2.7, ext: CUT(5),
  reading: CUT(6), lookUp: A(6) + 1.37, pov: A(6) + 5.5, bluer: A(6) + 5.65, lights: A(6) + 8.3,
  card: CUT(8), off: CUT(9), sw1: A(9) + 2.95, sw2: A(9) + 4.4, sw3: A(9) + 6.15, sat: A(9) + 7.04,
  hairpin: CUT(10), engine: CUT(11), car: CUT(12), stopShot: CUT(13), stop: A(13) + 2.45,
  beams: A(14) + 4.0, dim: CUT(15), dim0: A(15) + 0.25, white: A(15) + 6.74, yellow: A(15) + 7.31, orange: A(15) + 8.14, nothing: A(15) + 8.65, dead: A(15) + 9.25,
  dark: CUT(16), noclick: CUT(17), dip0: E(17) + 0.35, morning: A(18) - 0.55, noTracks: A(19), write: CUT(20),
  log: CUT(21), yb1: A(21) + 2.59, yb2: A(21) + 5.0, yb3: A(21) + 6.43, same: A(21) + 7.9, sting: A(21) + 8.0, black: VO.total - 1.0,
};
// headlight level over the dying fade: 1 fresh .. 0 dead (white -> yellow -> orange -> nothing)
function hlLevel(t) {
  const c = CUES;
  if (t < c.dim0) return 1;
  if (t < c.white) return lerp(1, 0.9, ease(seg(t, c.dim0, c.dim0 + 1.2)));
  if (t < c.yellow) return lerp(0.9, 0.62, seg(t, c.white, c.yellow));
  if (t < c.orange) return lerp(0.62, 0.36, seg(t, c.yellow, c.orange));
  if (t < c.nothing) return lerp(0.36, 0.14, seg(t, c.orange, c.nothing));
  return lerp(0.14, 0, ease(seg(t, c.nothing, c.dead)));
}
if (typeof module !== 'undefined') module.exports = { CUES };

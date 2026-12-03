"""Frame-by-frame motion checks on mtest.js joints.json: joint bend side, limb lengths, foot lock (slide), pops."""
import json, sys, math
d = json.load(open(sys.argv[1])); label = sys.argv[2] if len(sys.argv) > 2 else ''
def scr(e, pt):
    T = e.get('T')
    x, y = e['x'] + pt[0] * e['s'], e['y'] + pt[1] * e['s']
    return (T[0] + T[2] * x, T[1] + y) if T else (x, y)
bad, Lerr, Aerr, plants, track, clampA, hipdrops, thumb = [], 0, 0, {}, {}, 0, 0, []
for fr in d:
    for e in fr['dbg']:
        if e['id'] == 'thumb':
            thumb.append((fr['i'], e)); 
            if e['cross'] * e['crossRest'] <= 0: bad.append((fr['i'], 'thumb joint flipped'))
            Lerr = max(Lerr, abs(e['L1'] - e['L1r']), abs(e['L2'] - e['L2r']))
            track.setdefault(('thumbtip',), []).append((fr['i'], e['tip']))
            continue
        if e.get('part') == 'upper' or e.get('part') == 'all':
            pass
        for j, L in enumerate(e['legs']):
            if L['cross'] <= 0: bad.append((fr['i'], f"{e['id']} knee{j} wrong side cross={L['cross']:.0f}"))
            if L.get('clamped'): bad.append((fr['i'], f"{e['id']} knee{j} reach clamped"))
            if 'a' in L and e['feet']:
                l1 = math.dist(L['h'], L['k']); l2 = math.dist(L['k'], L['a'])
                Lerr = max(Lerr, abs(l1 - 210), abs(l2 - 200))
            for nm in ('k', 'a'): track.setdefault((e['id'], 'leg', j, nm), []).append((fr['i'], scr(e, L[nm])))
        for j, A in enumerate(e['arms']):
            if A['cross'] >= 0: bad.append((fr['i'], f"{e['id']} elbow{j} wrong side cross={A['cross']:.0f}"))
            Aerr = max(Aerr, abs(A['L1'] - 140), abs(A['L2'] - 115))
            for nm in ('e', 'w', 'tip'): track.setdefault((e['id'], 'arm', A['side'], nm), []).append((fr['i'], scr(e, A[nm])))
        clampA += e.get('armClamp', 0); hipdrops += 1 if e.get('hipDrop', 0) > 0.5 else 0
        for j, f in enumerate(e['feet']):
            if f['stance']:
                key = (e['id'], j, round(fr['t'] * 30 - f['s'] * 0), f['lock'])
                piv = {'heel': f['heel'], 'flat': f['ankle'], 'toe': f['toe']}[f['lock']]
                # group consecutive frames with the same lock on the same foot
                plants.setdefault((e['id'], j), []).append((fr['i'], f['lock'], scr(e, piv), scr(e, f['heel']), scr(e, f['toe'])))
# foot slide: within a run of consecutive frames with the same lock, the pivot must not move
slide = 0; worst = None
for k, seq in plants.items():
    run = [seq[0]]
    for a in seq[1:]:
        if a[1] == run[-1][1] and a[0] == run[-1][0] + 1: run.append(a)
        else: run = [a]
        if len(run) > 1:
            m = math.dist(run[0][2], run[-1][2])
            if m > slide: slide, worst = m, (k, run[0][0], run[-1][0], run[-1][1])
# across a whole stance: the heel stays put through heel-roll + flat, the toe through flat + toe-roll
stance = 0; sw = None
for k, seq in plants.items():
    runs = [[seq[0]]]
    for a in seq[1:]:
        if a[0] == runs[-1][-1][0] + 1 and not (runs[-1][-1][1] == 'toe' and a[1] == 'heel'): runs[-1].append(a)
        else: runs.append([a])
    for r in runs:
        hs = [a[3] for a in r if a[1] in ('heel', 'flat')]; ts = [a[4] for a in r if a[1] in ('flat', 'toe')]
        for pts, nm in ((hs, 'heel'), (ts, 'toe')):
            if len(pts) > 1:
                m = max(math.dist(pts[0], q) for q in pts)
                if m > stance: stance, sw = m, (k, r[0][0], r[-1][0], nm)
# sole contact: during flat stance both heel and toe at same y; check heel/toe never sink below the pivot line
# pops: per-frame displacement and its jump (second difference) for every tracked joint
pop = (0, None); vmax = (0, None)
for k, seq in track.items():
    for (i0, p0), (i1, p1), (i2, p2) in zip(seq, seq[1:], seq[2:]):
        if i2 - i0 != 2: continue
        v1, v2 = math.dist(p0, p1), math.dist(p1, p2)
        acc = math.hypot(p2[0] - 2 * p1[0] + p0[0], p2[1] - 2 * p1[1] + p0[1])
        if acc > pop[0]: pop = (acc, (k, i1))
        if v2 > vmax[0]: vmax = (v2, (k, i2))
print(f"== {label}: {len(d)} frames")
print(f"  bend-side violations: {len(bad)}", bad[:6])
print(f"  limb length max error: legs/thumb {Lerr:.2f} u, arms {Aerr:.2f} u (rig units)")
print(f"  arm IK reach clamps: {clampA}; hip-drop reach corrections: {hipdrops}")
print(f"  foot slide (max pivot drift within one lock): {slide:.2f}px  {worst}")
print(f"  stance pivot drift (heel through heel+flat, toe through flat+toe): {stance:.2f}px  {sw}")
kf = {}
for fr in d:
    for e in fr['dbg']:
        if 'stepH' in e:
            for L in e['legs']:
                if 'flex' in L and L.get('stance') is not None:
                    s_ = L['s']; ph = 'contact' if s_ < 0.03 or s_ > 0.97 else 'down' if 0.07 < s_ < 0.13 else 'passing' if 0.75 < s_ < 0.83 else 'up(rear)' if 0.33 < s_ < 0.42 else None
                    if ph: kf.setdefault(ph, []).append(L['flex'])
if kf: print("  knee flex by phase (deg, min-max):", {k: (round(min(v)), round(max(v))) for k, v in kf.items()})
print(f"  max joint speed {vmax[0]:.1f}px/frame at {vmax[1]}; max accel (pop) {pop[0]:.1f}px/f^2 at {pop[1]}")

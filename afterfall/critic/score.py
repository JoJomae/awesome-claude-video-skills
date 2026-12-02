#!/usr/bin/env python3
"""Weighted 100-point score, decision and ANIMATION CRITIQUE REPORT for one submission.

Usage: python3 score.py <critiques/<name>/scores.json>

scores.json:
{
 "animator": "marrow", "version": 1, "round": 1,
 "overall": "...", "done_well": ["..."],
 "scores": {"character": [7, "reason"], "animation": [6, "reason"], ...},
 "issues": [{"time": "00:12.0", "desc": "...", "reference": "...", "severity": "Major",
             "correction": "...", "tag": "creature-off-model", "resolved": false}],
 "instructions": ["At 00:04.2 ..."]
}
Writes critique_report.md and result.json next to scores.json, and appends to critic/revision_log.jsonl.
"""
import json, os, sys, collections

W = collections.OrderedDict([
    ("character", ("Character consistency", 15)), ("animation", ("Animation quality", 20)),
    ("facial", ("Facial expressions", 10)), ("environment", ("Environment and assets", 10)),
    ("cinematography", ("Cinematography", 15)), ("lighting", ("Lighting and rendering", 10)),
    ("storytelling", ("Visual storytelling", 10)), ("pacing", ("Transitions and pacing", 10)),
])

def decide(total, critical_open):
    if total >= 90: d = "APPROVED"
    elif total >= 80: d = "APPROVED WITH MINOR FIXES"
    elif total >= 60: d = "REVISION REQUIRED"
    else: d = "REJECTED"
    if critical_open and d.startswith("APPROVED"): d = "REVISION REQUIRED"
    return d

def rating(total):
    return ("excellent" if total >= 90 else "good, minor fixes" if total >= 80 else "acceptable, revise"
            if total >= 70 else "poor" if total >= 60 else "reject")

def main(p):
    s = json.load(open(p)); d = os.path.dirname(p)
    total = round(sum(s["scores"][k][0] * w / 10 for k, (_, w) in W.items()), 1)
    crit = [i for i in s.get("issues", []) if i["severity"] == "Critical" and not i.get("resolved")]
    dec = decide(total, bool(crit))
    here = os.path.dirname(os.path.abspath(__file__))
    log = os.path.join(here, "revision_log.jsonl")
    past = [json.loads(l) for l in open(log)] if os.path.exists(log) else []
    prev_tags = collections.Counter(t for r in past if r["animator"] == s["animator"] and r["version"] < s["version"] for t in r["tags"])
    tags = sorted({i["tag"] for i in s.get("issues", [])})
    recurring = [t for t in tags if prev_tags[t] >= 1]
    stats_p = os.path.join(d, "stats.json"); st = json.load(open(stats_p)) if os.path.exists(stats_p) else {}

    L = [f"# ANIMATION CRITIQUE REPORT: {s['animator']} v{s['version']} (round {s['round']})", "",
         "Critic: Chief Animation Critic and Visual Quality Director, AFTERFALL.",
         "Reference basis: AFTERFALL style bible (doc 'SCP Animated Style Guide (for AFTERFALL)', built from the analysed SCP reference video) "
         "plus the four creature reference sheets. The Life If reference videos (project files, reference_knowledge/videos/) "
         "were not reachable from this environment, so no comparison here is drawn from them.", "",
         "## 1. Overall assessment", s["overall"], "",
         f"## 2. Quality scores: **{total} / 100** ({rating(total)})", "",
         "| Category | Weight | Score /10 | Weighted | Reason |", "|---|---|---|---|---|"]
    for k, (nm, w) in W.items():
        sc, why = s["scores"][k]
        L.append(f"| {nm} | {w} | {sc} | {sc*w/10:.1f} | {why} |")
    L += ["", "## 3. What was done well"] + [f"- {x}" for x in s.get("done_well", [])]
    L += ["", "## 4. Problems", "| Time | Severity | Problem | Reference comparison | Correction |", "|---|---|---|---|---|"]
    for i in s.get("issues", []):
        L.append(f"| {i['time']} | {i['severity']} | {i['desc']} | {i['reference']} | {i['correction']} |")
    L += ["", "## 5. Animator instructions"] + [f"{n+1}. {x}" for n, x in enumerate(s.get("instructions", []))]
    L += ["", f"## 6. Final decision: **{dec}**"]
    if crit: L.append(f"Blocked by {len(crit)} open Critical issue(s).")
    L += ["", "## 7. Required corrections"] + [f"- [{i['severity']}] {i['time']}: {i['correction']}" for i in s.get("issues", []) if i["severity"] in ("Critical", "Major")]
    if recurring:
        L += ["", "## Recurring issues (root cause needed)"] + [f"- `{t}` repeated from an earlier version" for t in recurring]
    if st:
        ck = st.get("inspector_checks", {})
        L += ["", "## Inspector (technical QC)",
              f"Duration {st['duration']} s · {st['size_mb']} MB · {st['width']}x{st['height']} @ {st['fps']:.0f} fps · "
              f"loudness {st['loudness_lufs']} LUFS · held frames {st['held_frame_ratio']:.0%} · mean brightness {st['mean_brightness']} · "
              f"{st['shot_count']} shots, median {st['median_shot_s']} s",
              "", "| Check | Result |", "|---|---|"] + [f"| {k} | {'pass' if v else 'FAIL'} |" for k, v in ck.items()]
    open(os.path.join(d, "critique_report.md"), "w").write("\n".join(L) + "\n")
    res = {"animator": s["animator"], "version": s["version"], "round": s["round"], "total": total, "decision": dec,
           "critical_open": len(crit), "tags": tags, "recurring": recurring,
           "category": {k: s["scores"][k][0] for k in W}, "inspector_pass": st.get("inspector_pass")}
    json.dump(res, open(os.path.join(d, "result.json"), "w"), indent=1)
    past = [r for r in past if not (r["animator"] == s["animator"] and r["version"] == s["version"])] + [res]
    open(log, "w").write("".join(json.dumps(r) + "\n" for r in past))
    print(json.dumps(res))

if __name__ == "__main__":
    main(sys.argv[1])

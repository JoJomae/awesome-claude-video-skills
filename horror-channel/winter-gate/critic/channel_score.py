#!/usr/bin/env python3
"""Warden scorer for the long-form horror channel: weighted 100-point score, decision, critique report,
revision log and recurring-issue log. Categories and weights follow RULES.md.
(The AFTERFALL tournament version is score.py; this file does not touch it.)

Usage: python3 channel_score.py <critiques/<render>/scores.json>

scores.json:
{
 "series": "winter_gate_test", "version": 1, "animator": "Vellum",
 "render": "/abs/path/winter_gate_test_v1.mp4",
 "overall": "...", "done_well": ["..."],
 "scores": {"physical": [4, "reason"], "character": [..], "atmosphere": [..], "cinematography": [..],
            "lighting": [..], "environment": [..], "storytelling": [..], "pacing": [..]},
 "issues": [{"time": "2:37.6-2:50.6", "rule": "35", "severity": "Critical", "desc": "...",
             "reference": "...", "correction": "...", "tag": "walk-reverse-knee", "resolved": false}],
 "auto_flags": [{"flag": "black span 0:00-0:00.87", "verdict": "rejected", "note": "declared fade-up"}],
 "root_causes": {"tag": "root cause + permanent fix"}
}
Writes next to scores.json: critique_report.md, result.json.
Appends/replaces this version in <critiques>/revision_log.jsonl and regenerates <critiques>/REVISIONS.md.
Logs recurring tags (seen in an earlier version of the same series) in critic/recurring_issues.md.
"""
import collections, json, os, re, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
W = collections.OrderedDict([
    ("physical", ("Physical integrity, motion and body mechanics (A, C, J)", 20)),
    ("character", ("Character consistency (B, 44)", 15)),
    ("atmosphere", ("Atmosphere and scare craft (F)", 15)),
    ("cinematography", ("Cinematography (D, 54)", 15)),
    ("lighting", ("Light and darkness (E, 51-53)", 10)),
    ("environment", ("Environment and assets", 10)),
    ("storytelling", ("Visual storytelling and continuity (G, 45)", 10)),
    ("pacing", ("Transitions, pacing and sound (46-50, 55-56)", 5)),
])
SEV = {"Critical": 0, "Major": 1, "Minor": 2}
REQ = ["time", "rule", "severity", "desc", "correction", "tag"]


def tkey(t):
    m = re.match(r"\s*(\d+):(\d+(?:\.\d+)?)", str(t))
    return int(m.group(1)) * 60 + float(m.group(2)) if m else 1e9


def decide(total, n_crit):
    d = ("APPROVED" if total >= 90 else "APPROVED WITH MINOR FIXES" if total >= 80
         else "REVISION REQUIRED" if total >= 60 else "REJECTED")
    if n_crit and d.startswith("APPROVED"):
        d = "REVISION REQUIRED"
    return d


def esc(x):
    return str(x).replace("|", "\\|").replace("\n", " ")


def main(p):
    s = json.load(open(p)); d = os.path.dirname(os.path.abspath(p)); crit_root = os.path.dirname(d)
    errs = [k for k in W if k not in s.get("scores", {})]
    for i, it in enumerate(s.get("issues", [])):
        miss = [k for k in REQ if not str(it.get(k, "")).strip()]
        if miss: errs.append(f"issue {i} ({it.get('tag')}) missing {miss}")
        if it.get("severity") not in SEV: errs.append(f"issue {i} bad severity {it.get('severity')}")
    for k in W:
        if k in s.get("scores", {}) and not str(s["scores"][k][1]).strip():
            errs.append(f"score '{k}' has no reason (every score must be explained)")
    if errs:
        sys.exit("scores.json invalid:\n  " + "\n  ".join(errs))

    raw = round(sum(s["scores"][k][0] * w / 10 for k, (_, w) in W.items()), 1)
    issues = sorted(s.get("issues", []), key=lambda i: (i.get("resolved", False), SEV[i["severity"]], tkey(i["time"])))
    crit = [i for i in issues if i["severity"] == "Critical" and not i.get("resolved")]
    major = [i for i in issues if i["severity"] == "Major" and not i.get("resolved")]
    minor = [i for i in issues if i["severity"] == "Minor" and not i.get("resolved")]
    final = 0.0 if len(crit) >= 2 else min(raw, 59.0) if crit else raw
    dec = decide(final, len(crit))
    cap_note = ("two or more open Critical issues: the render scores 0 (RULES.md severity)" if len(crit) >= 2
                else "one open Critical issue: the score is capped at 59" if crit and raw > 59 else
                "one open Critical issue: blocks approval" if crit else "no cap")

    # revision log + recurring tags (same series, earlier versions)
    series = s.get("series") or re.sub(r"_v\d+$", "", os.path.basename(d))
    log = os.path.join(crit_root, "revision_log.jsonl")
    past = [json.loads(l) for l in open(log)] if os.path.exists(log) else []
    prev = collections.Counter(t for r in past if r["series"] == series and r["version"] < s["version"] for t in r["tags"])
    tags = sorted({i["tag"] for i in issues if not i.get("resolved")})
    recurring = [t for t in tags if prev[t] >= 1]
    st_p = os.path.join(d, "stats.json"); st = json.load(open(st_p)) if os.path.exists(st_p) else {}

    L = [f"# ANIMATION CRITIQUE REPORT: {series} v{s['version']} ({s.get('animator', 'animator')})", "",
         f"Critic: Warden, Chief Animation Critic and visual quality gate. Render: `{s.get('render', '')}`. "
         f"Judged against `critic/RULES.md`, the SCP Animated Style Guide (`afterfall/STYLE_GUIDE.md`) "
         f"and the channel style bible (`CHANNEL_STYLE.md`).", "",
         "## 1. Overall assessment", s["overall"], "",
         f"## 2. Score: **{final} / 100** (raw weighted {raw}; {cap_note})", "",
         "| Category | Weight | Score /10 | Weighted | Reason |", "|---|---|---|---|---|"]
    for k, (nm, w) in W.items():
        sc, why = s["scores"][k]
        L.append(f"| {nm} | {w} | {sc} | {sc * w / 10:.1f} | {esc(why)} |")
    L += ["", f"Open issues: **{len(crit)} Critical, {len(major)} Major, {len(minor)} Minor**.", "",
          "## 3. What was done well"] + [f"- {x}" for x in s.get("done_well", [])]
    L += ["", "## 4. Problems (Critical first)", "",
          "| # | Time | Rule | Severity | Problem | Reference comparison | Tag |", "|---|---|---|---|---|---|---|"]
    for n, i in enumerate(issues, 1):
        sev = i["severity"] + (" (resolved)" if i.get("resolved") else "")
        L.append(f"| {n} | {i['time']} | {i['rule']} | {sev} | {esc(i['desc'])} | {esc(i.get('reference', ''))} | `{i['tag']}` |")
    L += ["", "## 5. Corrections for the animator (prioritised)"]
    for n, i in enumerate([i for i in issues if not i.get("resolved")], 1):
        corr = i['correction'].replace("\n", "\n   ")
        L.append(f"{n}. **[{i['severity']}] {i['time']} (rule {i['rule']}, `{i['tag']}`):** {corr}")
    L += ["", f"## 6. Final decision: **{dec}**"]
    if crit:
        L.append(f"Blocked by {len(crit)} open Critical issue(s): " + ", ".join(f"`{i['tag']}` at {i['time']}" for i in crit) + ".")
    if s.get("auto_flags"):
        L += ["", "## 7. Auto-flags: confirmed or rejected", "| Flag | Verdict | Note |", "|---|---|---|"]
        L += [f"| {esc(f['flag'])} | {f['verdict']} | {esc(f.get('note', ''))} |" for f in s["auto_flags"]]
    if recurring:
        L += ["", "## Recurring issues (root cause needed)"]
        for t in recurring:
            L.append(f"- `{t}` repeated from an earlier version. Root cause: {s.get('root_causes', {}).get(t, '**MISSING: add root_causes in scores.json**')}")
    if st:
        ck = st.get("inspector_checks", {}); au = st.get("audio", {})
        L += ["", "## Inspector (technical QC, measured)",
              f"{st['width']}x{st['height']} @ {st['fps']:.0f} fps, {st['codec']} {st['pix_fmt']}, {st['duration']} s, {st['size_mb']} MB. "
              f"Loudness {au.get('lufs')} LUFS (ffmpeg {au.get('lufs_ffmpeg')}), LRA {au.get('lra')} LU, true peak {au.get('true_peak_dbtp')} dBTP. "
              f"Mean brightness {st['mean_brightness']} (band {st.get('brightness_band')}), saturation {st['mean_saturation']}, "
              f"held frames {st['held_frame_ratio']:.0%}. {st['shot_count']} shots, median {st['median_shot_s']} s.",
              "", "| Check | Result |", "|---|---|"] + [f"| {k} | {'pass' if v else 'FAIL'} |" for k, v in ck.items()]
        if st.get("audio_onsets"):
            L += ["", "Click/snap transients (>13 kHz): " + ", ".join(f"{int(t // 60)}:{t % 60:05.2f}" for t, _ in st["audio_onsets"])]
    open(os.path.join(d, "critique_report.md"), "w").write("\n".join(L) + "\n")

    res = {"series": series, "version": s["version"], "animator": s.get("animator"), "render": s.get("render"),
           "raw": raw, "score": final, "decision": dec, "critical": len(crit), "major": len(major), "minor": len(minor),
           "tags": tags, "recurring": recurring, "category": {k: s["scores"][k][0] for k in W},
           "inspector_pass": st.get("inspector_pass"), "at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
    json.dump(res, open(os.path.join(d, "result.json"), "w"), indent=1)
    past = [r for r in past if not (r["series"] == series and r["version"] == s["version"])] + [res]
    past.sort(key=lambda r: (r["series"], r["version"]))
    open(log, "w").write("".join(json.dumps(r) + "\n" for r in past))
    R = ["# Revision log", "", "Generated by `channel_score.py` from `revision_log.jsonl`.", "",
         "| Series | v | Score | Raw | Decision | Crit | Major | Minor | " + " | ".join(k[:5] for k in W) + " | Recurring |",
         "|---|---|---|---|---|---|---|---|" + "---|" * len(W) + "---|"]
    for r in past:
        R.append(f"| {r['series']} | {r['version']} | **{r['score']}** | {r['raw']} | {r['decision']} | {r['critical']} | {r['major']} | {r['minor']} | "
                 + " | ".join(str(r['category'][k]) for k in W) + f" | {', '.join(r['recurring']) or '-'} |")
    open(os.path.join(crit_root, "REVISIONS.md"), "w").write("\n".join(R) + "\n")
    if recurring:
        rp = os.path.join(HERE, "recurring_issues.md")
        head = "" if os.path.exists(rp) else "# Recurring issues (root cause and permanent fix)\n\n"
        with open(rp, "a") as f:
            f.write(head + "".join(f"- {series} v{s['version']}: `{t}`. {s.get('root_causes', {}).get(t, 'root cause MISSING')}\n" for t in recurring))
    print(json.dumps({k: res[k] for k in ["series", "version", "raw", "score", "decision", "critical", "major", "minor", "recurring"]}))
    print("report:", os.path.join(d, "critique_report.md"))


if __name__ == "__main__":
    if len(sys.argv) != 2: sys.exit(__doc__)
    main(sys.argv[1])

#!/usr/bin/env python3
"""Lurker's YouTube scan: most-viewed horror short films and animated horror, for structure study.

Needs yt-dlp (pip install yt-dlp) and network access to www.youtube.com.
Metadata only: nothing is downloaded.

    python3 youtube_scan.py                         # default queries, 25 results each
    python3 youtube_scan.py --per 40 --queries "animated horror short" "analog horror"
    python3 youtube_scan.py --captions URL           # also save auto-captions of one video to study pacing

Writes research/out/youtube_<date>.json and .csv, sorted by views.
"""
import argparse, csv, datetime, json, os, subprocess

DEFAULT_QUERIES = [
    "horror short film", "animated horror short film", "analog horror",
    "creepypasta animated", "horror story animation", "scary stories animated",
    "horror shorts 60 seconds", "ALTER horror short", "found footage horror short",
]


def search(q, n):
    cmd = ["yt-dlp", f"ytsearch{n}:{q}", "--flat-playlist", "--dump-json", "--no-warnings"]
    out = subprocess.run(cmd, capture_output=True, text=True, timeout=300).stdout
    return [json.loads(l) for l in out.splitlines() if l.strip()]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--queries", nargs="*", default=DEFAULT_QUERIES)
    ap.add_argument("--per", type=int, default=25)
    ap.add_argument("--captions", help="video URL: save its English auto-captions")
    a = ap.parse_args()
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")
    os.makedirs(out, exist_ok=True)
    if a.captions:
        subprocess.run(["yt-dlp", "--skip-download", "--write-auto-subs", "--sub-langs", "en",
                        "--sub-format", "vtt", "-o", os.path.join(out, "%(id)s"), a.captions])
        return
    seen, rows = set(), []
    for q in a.queries:
        for v in search(q, a.per):
            vid = v.get("id")
            if not vid or vid in seen:
                continue
            seen.add(vid)
            rows.append({
                "query": q, "title": v.get("title"), "channel": v.get("channel") or v.get("uploader"),
                "views": v.get("view_count") or 0, "seconds": v.get("duration") or 0,
                "url": f"https://www.youtube.com/watch?v={vid}",
            })
        print(f"{q}: done")
    rows.sort(key=lambda r: r["views"], reverse=True)
    stem = os.path.join(out, f"youtube_{datetime.date.today()}")
    with open(stem + ".json", "w") as f:
        json.dump(rows, f, indent=1)
    with open(stem + ".csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]) if rows else ["title"])
        w.writeheader(); w.writerows(rows)
    print(f"{len(rows)} videos -> {stem}.json / .csv")


if __name__ == "__main__":
    main()

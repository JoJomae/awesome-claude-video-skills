#!/usr/bin/env python3
"""Lurker's Reddit scan: top horror posts from story subreddits, for idea and structure study.

Uses Reddit's public JSON listings (no login). Needs network access to www.reddit.com.
Run it on your PC, or in a cloud session whose environment allows www.reddit.com.

    python3 reddit_scan.py                      # top of the month, default subreddits
    python3 reddit_scan.py --t week --limit 25
    python3 reddit_scan.py --subs nosleep shortscarystories

Writes research/out/reddit_<date>.json and .csv. Studying structure is fine;
adapting a story needs the author's written permission (critic rule 32).
"""
import argparse, csv, datetime, json, os, time, urllib.request

DEFAULT_SUBS = ["nosleep", "shortscarystories", "creepypasta", "LetsNotMeet",
                "Glitch_in_the_Matrix", "TheTruthIsHere", "Ruleshorror", "libraryofshadows"]
UA = "horror-research-script/1.0 (personal research)"


def fetch(sub, t, limit):
    url = f"https://www.reddit.com/r/{sub}/top.json?t={t}&limit={limit}"
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)["data"]["children"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--subs", nargs="*", default=DEFAULT_SUBS)
    ap.add_argument("--t", default="month", choices=["day", "week", "month", "year", "all"])
    ap.add_argument("--limit", type=int, default=15)
    a = ap.parse_args()
    rows = []
    for sub in a.subs:
        try:
            posts = fetch(sub, a.t, a.limit)
        except Exception as e:
            print(f"r/{sub}: failed ({e})")
            continue
        for p in posts:
            d = p["data"]
            if d.get("stickied") or d.get("over_18") and sub not in ("nosleep",):
                continue
            body = d.get("selftext", "")
            rows.append({
                "subreddit": sub, "title": d["title"], "author": d.get("author"),
                "score": d.get("score", 0), "comments": d.get("num_comments", 0),
                "words": len(body.split()), "opening": " ".join(body.split()[:60]),
                "url": "https://www.reddit.com" + d["permalink"],
            })
        print(f"r/{sub}: {len(posts)} posts")
        time.sleep(2)  # be polite
    rows.sort(key=lambda r: r["score"], reverse=True)
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")
    os.makedirs(out, exist_ok=True)
    stem = os.path.join(out, f"reddit_{datetime.date.today()}")
    with open(stem + ".json", "w") as f:
        json.dump(rows, f, indent=1)
    with open(stem + ".csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]) if rows else ["title"])
        w.writeheader(); w.writerows(rows)
    print(f"{len(rows)} posts -> {stem}.json / .csv")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Winter Gate 3-minute test: the AFTERFALL Critic/Inspector (critique.py) adapted to a narrated ~3 min piece.
Changes: duration 2:45-3:15, size <= 60 MB, loudness -16 LUFS +-1, true peak <= -2 dBTP, brightness band 45-70,
contact sheet one frame every 6 s (--sheet), per-6s brightness list.

Original doc: AFTERFALL Critic + Inspector toolkit: frame extraction, motion/colour stats and technical QC.

Usage: python3 critique.py <submission.mp4> [--out DIR] [--burst START-END@FPS]

Writes into DIR (default afterfall/tournament/critiques/<name>/):
  contact.jpg      one frame every 2 s, tiled, timestamped
  frames/          one frame per second (480 px wide)
  burst/           optional burst frames
  stats.json       measured numbers + Inspector checks (pass/fail per item)
"""
import argparse, json, os, re, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw

def sh(cmd):
    return subprocess.run(cmd, capture_output=True, text=True)

def probe(path):
    r = sh(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", path])
    return json.loads(r.stdout)

def decode(path, fps, w, h):
    """Decode at fps into an (N, h, w, 3) uint8 array."""
    p = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-vf", f"fps={fps},scale={w}:{h}",
                        "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True)
    a = np.frombuffer(p.stdout, np.uint8)
    return a.reshape(-1, h, w, 3)

def loudness(path):
    r = sh(["ffmpeg", "-hide_banner", "-i", path, "-af", "ebur128=peak=true", "-f", "null", "-"])
    s = r.stderr
    I = re.findall(r"I:\s+(-?[\d.]+) LUFS", s)
    LRA = re.findall(r"LRA:\s+(-?[\d.]+) LU", s)
    pk = re.findall(r"Peak:\s+(-?[\d.]+) dBFS", s)
    return (float(I[-1]) if I else None, float(LRA[-1]) if LRA else None, float(pk[-1]) if pk else None)

def audio_tail(path, dur):
    """Seconds of silence (< -60 dB) at the end and total silent spans."""
    r = sh(["ffmpeg", "-hide_banner", "-i", path, "-af", "silencedetect=n=-60dB:d=0.5", "-f", "null", "-"])
    starts = [float(x) for x in re.findall(r"silence_start: (-?[\d.]+)", r.stderr)]
    ends = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", r.stderr)]
    spans = list(zip(starts, ends + [dur] * (len(starts) - len(ends))))
    return spans

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video"); ap.add_argument("--out"); ap.add_argument("--burst"); ap.add_argument("--sheet")
    a = ap.parse_args()
    name = os.path.splitext(os.path.basename(a.video))[0]
    root = os.path.dirname(os.path.dirname(os.path.abspath(a.video)))
    out = a.out or os.path.join(root, "critiques", name)
    os.makedirs(os.path.join(out, "frames"), exist_ok=True)

    info = probe(a.video)
    v = next((s for s in info["streams"] if s["codec_type"] == "video"), None)
    au = next((s for s in info["streams"] if s["codec_type"] == "audio"), None)
    dur = float(info["format"]["duration"])
    size_mb = os.path.getsize(a.video) / 1e6
    fr = v.get("r_frame_rate", "0/1").split("/"); fps = float(fr[0]) / float(fr[1] or 1)

    # 1 fps frames + contact sheet (every 2 s)
    sh(["ffmpeg", "-v", "error", "-y", "-i", a.video, "-vf", "fps=1,scale=480:-2", "-q:v", "4",
        os.path.join(out, "frames", "t%03d.jpg")])
    frames = sorted(os.listdir(os.path.join(out, "frames")))
    tiles = []
    for i, f in enumerate(frames):
        if i % 6: continue
        im = Image.open(os.path.join(out, "frames", f)).convert("RGB").resize((320, 180))
        d = ImageDraw.Draw(im); d.rectangle([0, 0, 46, 16], fill=(0, 0, 0)); d.text((3, 2), f"{i//60}:{i%60:02d}", fill=(255, 220, 120))
        tiles.append(im)
    cols = 6; rows = (len(tiles) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * 320, max(1, rows) * 180), (20, 20, 20))
    for i, t in enumerate(tiles): sheet.paste(t, ((i % cols) * 320, (i // cols) * 180))
    sheet.save(os.path.join(out, "contact.jpg"), quality=80)
    if a.sheet: sheet.save(a.sheet)

    if a.burst:
        rng, bf = a.burst.split("@"); s0, s1 = rng.split("-")
        os.makedirs(os.path.join(out, "burst"), exist_ok=True)
        sh(["ffmpeg", "-v", "error", "-y", "-ss", s0, "-to", s1, "-i", a.video, "-vf", f"fps={bf},scale=480:-2",
            os.path.join(out, "burst", "b%03d.jpg")])

    # Motion + colour stats at full fps, low res
    A = decode(a.video, round(fps) or 30, 160, 90).astype(np.float32)
    n = len(A)
    diff = np.abs(np.diff(A, axis=0)).mean(axis=(1, 2, 3)) if n > 1 else np.zeros(0)
    held = float((diff < 0.6).mean()) if len(diff) else 0
    big = float((diff > 2).mean()) if len(diff) else 0
    lum = A.mean(axis=(1, 2, 3))
    mx = A.max(axis=3); mn = A.min(axis=3)
    sat = np.where(mx > 0, (mx - mn) / np.maximum(mx, 1), 0).mean(axis=(1, 2))
    # cut detection: frame diff spikes
    thr = max(18.0, float(np.median(diff) * 8)) if len(diff) else 99
    cuts = [round((i + 1) / fps, 2) for i, d in enumerate(diff) if d > thr]
    merged = []
    for c in cuts:
        if not merged or c - merged[-1] > 0.25: merged.append(c)
    shots = np.diff([0] + merged + [dur]) if True else []
    black = float((lum < 6).mean())
    # frozen spans: >= 2 s with diff < 0.05 (fully static, no camera drift)
    frozen, run = [], 0
    for i, d in enumerate(diff):
        run = run + 1 if d < 0.05 else 0
        if run == int(2 * fps): frozen.append(round((i - run + 2) / fps, 1))
    I, LRA, peak = loudness(a.video) if au else (None, None, None)
    sil = audio_tail(a.video, dur) if au else []
    tail_silence = next((round(dur - s, 2) for s, e in sil if e >= dur - 0.05), 0.0)
    adur = float(au.get("duration", dur)) if au else 0

    checks = {
        "resolution_1280x720": (v["width"], v["height"]) == (1280, 720),
        "fps_30": abs(fps - 30) < 0.01,
        "h264_yuv420p": v["codec_name"] == "h264" and v.get("pix_fmt") == "yuv420p",
        "duration_2m45_3m15": 165 <= dur <= 195,
        "size_le_60MB": size_mb <= 60.0,
        "audio_present": au is not None,
        "audio_covers_video": au is not None and abs(adur - dur) < 0.5,
        "loudness_-16_pm1": I is not None and -17 <= I <= -15,
        "true_peak_le_-2dBTP": peak is not None and peak <= -2.0,
        "no_long_frozen_spans": len(frozen) <= 2,
        "brightness_45_70": 45 <= float(lum.mean()) <= 70,
    }
    stats = {
        "file": os.path.basename(a.video), "duration": round(dur, 2), "size_mb": round(size_mb, 2),
        "width": v["width"], "height": v["height"], "fps": fps, "codec": v["codec_name"], "pix_fmt": v.get("pix_fmt"),
        "audio_codec": au["codec_name"] if au else None, "audio_duration": round(adur, 2),
        "loudness_lufs": I, "lra": LRA, "true_peak_dbfs": peak, "tail_silence_s": tail_silence,
        "silent_spans": [[round(s, 2), round(e, 2)] for s, e in sil],
        "held_frame_ratio": round(held, 3), "big_change_ratio": round(big, 3),
        "mean_brightness": round(float(lum.mean()), 1), "mean_saturation": round(float(sat.mean()), 3),
        "black_frame_ratio": round(black, 3), "cuts": merged, "shot_count": len(merged) + 1,
        "median_shot_s": round(float(np.median(shots)), 2) if len(shots) else None,
        "frozen_span_starts": frozen[:20],
        "per_6s_brightness": [round(float(lum[int(i * fps):int((i + 6) * fps)].mean()), 1) for i in range(0, int(dur), 6)],
        "per_second_brightness": [round(float(lum[int(i * fps):int((i + 1) * fps)].mean()), 1) for i in range(int(dur))],
        "inspector_checks": checks, "inspector_pass": all(checks.values()),
    }
    json.dump(stats, open(os.path.join(out, "stats.json"), "w"), indent=1)
    print(json.dumps({k: stats[k] for k in ["file", "duration", "size_mb", "loudness_lufs", "held_frame_ratio",
                                            "mean_brightness", "shot_count", "median_shot_s", "inspector_pass"]}))
    print("checks:", {k: v for k, v in checks.items() if not v} or "all pass")
    print("cuts:", merged)
    print("out:", out)

if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Warden critic + Inspector toolkit for the long-form 16:9 horror channel.

Generic: takes any mp4 and an output dir. Python + ffmpeg/ffprobe + numpy (+ Pillow, pyloudnorm). Free and local.
(The original AFTERFALL tournament version is critique.py; this file does not touch it.)

Usage:
  python3 channel_critique.py <render.mp4> --out <dir>
        [--burst 2:37-2:47@10] [--burst 1:30-1:40@10/400,200,600,400] ...
        [--every 2] [--min-dur 0] [--max-dur 0] [--no-motion]

Burst spec: START-END@FPS[/x,y,w,h]   times as S, M:SS or M:SS.ss; optional crop in source pixels
            (use the crop to blow up a small walking figure so knees and feet are readable).

Writes into <dir>:
  contact_NN.jpg      contact sheet pages, one frame every --every s, timestamped (48 tiles a page)
  shots.jpg           one frame from the middle of every detected shot, numbered, with in-point and length
  frames/             one frame per second (640 px wide), t000.jpg = 0 s
  burst_<a>_<b>.jpg   burst sheets (each tile timestamped M:SS.ff, frame number)
  burst/<a>_<b>/      the burst frames themselves at full burst resolution
  stats.json          probe, cuts, shot table (length, brightness, saturation, hue, motion), audio
                      loudness/true peak, audio onsets, black spans, frozen spans, Inspector checks
"""
import argparse, json, os, re, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw

BAND = (45.0, 70.0)          # channel low-key brightness band (mean of RGB, 0-255)
LUFS_T, LUFS_TOL = -16.0, 1.0
TP_MAX = -1.0                # dBTP
MAX_SHOT = 15.0              # s, long-form rule (documents/end card may be declared longer)


def sh(cmd, **kw):
    return subprocess.run(cmd, capture_output=True, text=True, **kw)


def tsec(s):
    s = s.strip()
    if ":" in s:
        m, x = s.split(":", 1)
        return int(m) * 60 + float(x)
    return float(s)


def fmt(t):
    m = int(t // 60); s = t - 60 * m
    return f"{m}:{s:05.2f}"


def probe(path):
    r = sh(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", path])
    if r.returncode:
        sys.exit(r.stderr)
    return json.loads(r.stdout)


def font_draw(im, xy, text, fill=(255, 220, 120)):
    d = ImageDraw.Draw(im)
    w = 7 * len(text) + 6
    d.rectangle([xy[0], xy[1], xy[0] + w, xy[1] + 15], fill=(0, 0, 0))
    d.text((xy[0] + 3, xy[1] + 2), text, fill=fill)


def tile(images, labels, out, w, h, cols):
    rows = (len(images) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * w, max(1, rows) * h), (20, 20, 20))
    for i, (im, lb) in enumerate(zip(images, labels)):
        im = im.convert("RGB").resize((w, h))
        font_draw(im, (0, 0), lb)
        sheet.paste(im, ((i % cols) * w, (i // cols) * h))
    sheet.save(out, quality=85)


def grab(path, t, w=640):
    """One frame at time t as a PIL image."""
    p = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.3f}", "-i", path, "-frames:v", "1",
                        "-vf", f"scale={w}:-2", "-f", "image2pipe", "-vcodec", "png", "-"], capture_output=True)
    from io import BytesIO
    return Image.open(BytesIO(p.stdout))


# ---------------------------------------------------------------- audio
def audio_pcm(path, sr):
    p = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-vn", "-ac", "2", "-ar", str(sr),
                        "-f", "f32le", "-"], capture_output=True)
    a = np.frombuffer(p.stdout, np.float32)
    return a.reshape(-1, 2) if a.size else a.reshape(0, 2)


def loudness(path):
    """Integrated LUFS (pyloudnorm, BS.1770), LRA and true peak (ffmpeg ebur128 cross-check + 4x oversampled numpy)."""
    out = {"lufs": None, "lufs_ffmpeg": None, "lra": None, "true_peak_dbtp": None, "true_peak_ffmpeg": None,
           "sample_peak_dbfs": None}
    x = audio_pcm(path, 48000)
    if len(x):
        try:
            import pyloudnorm as pyln
            out["lufs"] = round(float(pyln.Meter(48000).integrated_loudness(x.astype(np.float64))), 2)
        except Exception as e:  # pragma: no cover
            out["lufs_error"] = str(e)
        out["sample_peak_dbfs"] = round(float(20 * np.log10(max(np.abs(x).max(), 1e-9))), 2)
        x4 = audio_pcm(path, 192000)            # ffmpeg (soxr/swr) band-limited 4x oversampling
        out["true_peak_dbtp"] = round(float(20 * np.log10(max(np.abs(x4).max(), 1e-9))), 2)
    r = sh(["ffmpeg", "-hide_banner", "-nostats", "-i", path, "-af", "ebur128=peak=true", "-f", "null", "-"])
    s = r.stderr
    I = re.findall(r"I:\s+(-?[\d.]+) LUFS", s); L = re.findall(r"LRA:\s+(-?[\d.]+) LU", s)
    P = re.findall(r"Peak:\s+(-?[\d.]+) dBFS", s)
    out["lufs_ffmpeg"] = float(I[-1]) if I else None
    out["lra"] = float(L[-1]) if L else None
    out["true_peak_ffmpeg"] = float(P[-1]) if P else None
    return out, x


def onsets(x, sr=48000, hop=240, band=13000.0, rise_db=25.0):
    """Click / switch / snap transients: energy above `band` Hz jumping rise_db over the file median.
    Voice (incl. 24 kHz TTS) and wind beds carry almost nothing up there, so what is left is the spot effects.
    Returns [[time_s, dB over median], ...]. Compare each with the frame where its visual event happens (rule 46)."""
    if not len(x):
        return []
    m = x.mean(axis=1); n = len(m) // hop
    X = m[:n * hop].reshape(n, hop) * np.hanning(hop)
    F = np.abs(np.fft.rfft(X, axis=1)); fr = np.fft.rfftfreq(hop, 1 / sr)
    hb = 20 * np.log10(F[:, fr > band].sum(axis=1) + 1e-9)
    base = float(np.median(hb)); hits = []; i = 0
    while i < n:
        if hb[i] > base + rise_db:
            j = i + int(np.argmax(hb[i:i + 10]))
            hits.append([round(j * hop / sr, 3), round(float(hb[j] - base), 1)]); i = j + int(0.2 * sr / hop)
        else:
            i += 1
    return hits


def speech_gaps(x, sr=48000, thr_db=-38, min_gap=0.6):
    """Spans where the whole mix stays under thr_db (RMS, 50 ms) for >= min_gap s."""
    if not len(x):
        return []
    m = x.mean(axis=1); n = int(sr * 0.05); k = len(m) // n
    db = 20 * np.log10(np.sqrt((m[:k * n].reshape(k, n) ** 2).mean(axis=1)) + 1e-9)
    gaps, s = [], None
    for i, v in enumerate(db):
        if v < thr_db and s is None: s = i
        if v >= thr_db and s is not None:
            if (i - s) * 0.05 >= min_gap: gaps.append([round(s * 0.05, 2), round(i * 0.05, 2)])
            s = None
    if s is not None and (k - s) * 0.05 >= min_gap: gaps.append([round(s * 0.05, 2), round(k * 0.05, 2)])
    return gaps


# ---------------------------------------------------------------- video
def hue_name(rgb):
    r, g, b = rgb
    if max(rgb) - min(rgb) < 6: return "neutral"
    if b >= r and b >= g: return "blue"
    if r >= g and r >= b: return "warm" if g > 0.6 * r else "red"
    return "green"


def bursts(video, out, specs, src_w, src_h):
    made = []
    for spec in specs:
        m = re.match(r"^([\d:.]+)-([\d:.]+)@(\d+(?:\.\d+)?)(?:/(\d+),(\d+),(\d+),(\d+))?$", spec)
        if not m:
            print("bad --burst spec:", spec); continue
        t0, t1, bf = tsec(m.group(1)), tsec(m.group(2)), float(m.group(3))
        crop = [int(m.group(i)) for i in range(4, 8)] if m.group(4) else None
        tag = f"{fmt(t0).replace(':', 'm')}_{fmt(t1).replace(':', 'm')}" + ("_crop" if crop else "")
        d = os.path.join(out, "burst", tag); os.makedirs(d, exist_ok=True)
        for f in os.listdir(d): os.remove(os.path.join(d, f))
        vf = f"fps={bf}"
        if crop: vf = f"crop={crop[2]}:{crop[3]}:{crop[0]}:{crop[1]}," + vf
        vf += ",scale=640:-2"
        sh(["ffmpeg", "-v", "error", "-y", "-ss", f"{t0:.3f}", "-i", video, "-t", f"{t1 - t0:.3f}", "-vf", vf,
            "-q:v", "3", os.path.join(d, "b%04d.jpg")])
        fs = sorted(os.listdir(d))
        ims = [Image.open(os.path.join(d, f)) for f in fs]
        labels = []
        for i in range(len(fs)):
            t = t0 + i / bf
            labels.append(f"{fmt(t)} f{int(round(t * 30))}")
        if ims:
            aw, ah = ims[0].size
            w = 480; h = int(round(w * ah / aw))
            cols = 5
            p = os.path.join(out, f"burst_{tag}.jpg")
            tile(ims, labels, p, w, h, cols)
            made.append({"spec": spec, "sheet": p, "frames": len(fs)})
    return made


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("video"); ap.add_argument("--out", required=True)
    ap.add_argument("--burst", action="append", default=[])
    ap.add_argument("--every", type=float, default=2.0, help="contact sheet interval (s)")
    ap.add_argument("--min-dur", type=float, default=0, help="expected minimum duration (s), 0 = no check")
    ap.add_argument("--max-dur", type=float, default=0, help="expected maximum duration (s), 0 = no check")
    ap.add_argument("--bursts-only", action="store_true", help="only (re)make burst sheets")
    a = ap.parse_args()
    out = os.path.abspath(a.out); os.makedirs(os.path.join(out, "frames"), exist_ok=True)

    info = probe(a.video)
    v = next((s for s in info["streams"] if s["codec_type"] == "video"), None)
    au = next((s for s in info["streams"] if s["codec_type"] == "audio"), None)
    dur = float(info["format"]["duration"])
    fr = v.get("r_frame_rate", "0/1").split("/"); fps = float(fr[0]) / float(fr[1] or 1)
    W, H = v["width"], v["height"]

    made = bursts(a.video, out, a.burst, W, H)
    for b in made: print("burst:", b["sheet"], b["frames"], "frames")
    if a.bursts_only:
        return

    # 1 fps frames
    for f in os.listdir(os.path.join(out, "frames")): os.remove(os.path.join(out, "frames", f))
    sh(["ffmpeg", "-v", "error", "-y", "-i", a.video, "-vf", "fps=1,scale=640:-2", "-q:v", "3",
        "-start_number", "0", os.path.join(out, "frames", "t%03d.jpg")])

    # contact sheet pages (frame at t = k*every, sampled from the 1 fps strip when every is integral)
    times = list(np.arange(0, dur, a.every))
    ims, labels = [], []
    for t in times:
        p = os.path.join(out, "frames", f"t{int(t):03d}.jpg")
        im = Image.open(p) if (float(t).is_integer() and os.path.exists(p)) else grab(a.video, t)
        ims.append(im); labels.append(fmt(t)[:-3])
    pages = []
    for pg in range(0, len(ims), 48):
        p = os.path.join(out, f"contact_{pg // 48 + 1:02d}.jpg")
        tile(ims[pg:pg + 48], labels[pg:pg + 48], p, 320, 180, 6); pages.append(p)

    # motion + colour at full fps, low res -- streamed frame by frame (per-frame scalars only, low memory)
    lum, sat, diff, corr, dark_frac, mean_rgb = [], [], [], [], [], []
    pipe = subprocess.Popen(["ffmpeg", "-v", "error", "-i", a.video, "-vf", f"fps={round(fps) or 30},scale=160:90",
                             "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    prev = None; fsz = 160 * 90 * 3
    while True:
        buf = pipe.stdout.read(fsz)
        if len(buf) < fsz: break
        f = np.frombuffer(buf, np.uint8).reshape(90, 160, 3).astype(np.float32)
        g = f.mean(axis=2); mx = f.max(axis=2); mn = f.min(axis=2)
        lum.append(float(f.mean())); mean_rgb.append(f.mean(axis=(0, 1)))
        sat.append(float(np.where(mx > 0, (mx - mn) / np.maximum(mx, 1), 0).mean()))
        dark_frac.append(float((g < 16).mean()))
        e = np.abs(np.diff(g, axis=1)); e = e - e.mean()          # horizontal edge map, mean-free
        if prev is not None:
            diff.append(float(np.abs(f - prev[0]).mean()))
            den = float(np.sqrt((e * e).sum() * (prev[1] * prev[1]).sum()))
            corr.append(float((e * prev[1]).sum() / den) if den > 1e-6 else 0.0)
        prev = (f, e)
    pipe.wait()
    lum, sat, diff, corr, dark_frac = map(np.array, (lum, sat, diff, corr, dark_frac))
    mean_rgb = np.array(mean_rgb); n = len(lum)
    # cut detection: a frame-diff spike that also breaks the edge structure (edge-map correlation < 0.6).
    # A light switching off keeps the edges (correlation > 0.9) and is reported as a light change instead.
    cuts, light_changes = [], []
    for i, d in enumerate(diff):
        lo = max(0, i - 15); hi = min(len(diff), i + 16)
        loc = np.median(np.r_[diff[lo:i], diff[i + 1:hi]]) if hi - lo > 1 else 0
        if d > max(5.0, 6 * loc):
            t = round((i + 1) / fps, 3)
            if corr[i] < 0.6:
                if not cuts or t - cuts[-1] > 0.3: cuts.append(t)
            elif not light_changes or t - light_changes[-1] > 0.3:
                light_changes.append(t)
    # dips through black / dissolves (gradual, so no diff spike): a run of frames darker than 12 inside the file
    dips, s0 = [], None
    for i, lv in enumerate(np.r_[lum, 99]):
        if lv < 12 and s0 is None: s0 = i
        if lv >= 12 and s0 is not None:
            if s0 > 0 and i < n: dips.append(round((s0 + i) / 2 / fps, 2))
            s0 = None
    dips = [d for d in dips if all(abs(d - c) > 0.5 for c in cuts)]
    bounds = [0.0] + sorted(cuts + dips) + [round(dur, 3)]
    shots = []
    for k in range(len(bounds) - 1):
        s0, s1 = bounds[k], bounds[k + 1]
        i0, i1 = int(round(s0 * fps)), max(int(round(s0 * fps)) + 1, min(n, int(round(s1 * fps))))
        dseg = diff[i0:max(i0, i1 - 1)]
        mrgb = mean_rgb[i0:i1].mean(axis=0)
        shots.append({
            "n": k + 1, "in": round(s0, 2), "out": round(s1, 2), "len": round(s1 - s0, 2),
            "brightness": round(float(lum[i0:i1].mean()), 1), "saturation": round(float(sat[i0:i1].mean()), 3),
            "hue": hue_name(mrgb), "mean_rgb": [int(c) for c in mrgb],
            "held_ratio": round(float((dseg < 0.6).mean()), 2) if len(dseg) else 1.0,
            "max_frame_diff": round(float(dseg.max()), 2) if len(dseg) else 0.0,
            "pops": [round((i0 + j + 1) / fps, 2) for j, dd in enumerate(dseg) if dd > 4 * max(0.5, np.median(dseg)) and dd > 3],
        })
    # shots sheet
    sims, slabels = [], []
    for s in shots:
        sims.append(grab(a.video, (s["in"] + s["out"]) / 2, 480))
        slabels.append(f"#{s['n']} {fmt(s['in'])[:-1]} {s['len']:.1f}s L{s['brightness']:.0f}")
    tile(sims, slabels, os.path.join(out, "shots.jpg"), 320, 180, 6)

    # black frames (rule 19): >= 95% of pixels below 16 for > 0.5 s
    black_spans, s0 = [], None
    for i, f in enumerate(np.r_[dark_frac, 0]):
        if f >= 0.95 and s0 is None: s0 = i
        if f < 0.95 and s0 is not None:
            if (i - s0) / fps > 0.5: black_spans.append([round(s0 / fps, 2), round(i / fps, 2)])
            s0 = None
    # frozen spans (rule 18): >= 2 s with no change at all
    frozen, run = [], 0
    for i, d in enumerate(diff):
        run = run + 1 if d < 0.05 else 0
        if run == int(2 * fps): frozen.append(round((i - run + 2) / fps, 1))

    aud, pcm = loudness(a.video) if au else ({}, np.zeros((0, 2)))
    ons = onsets(pcm) if au else []
    gaps = speech_gaps(pcm) if au else []
    adur = float(au.get("duration", dur)) if au else 0
    mean_b = float(lum.mean())
    interior_black = [b for b in black_spans if b[0] > 0.05 and b[1] < dur - 0.1]
    long_shots = [s["n"] for s in shots if s["len"] > MAX_SHOT + 0.05]
    checks = {
        "resolution_16x9_720p_or_1080p": (W, H) in ((1280, 720), (1920, 1080)),
        "fps_30": abs(fps - 30) < 0.01,
        "h264_yuv420p": v["codec_name"] == "h264" and v.get("pix_fmt") == "yuv420p",
        "duration_in_range": (a.min_dur <= dur) and (a.max_dur <= 0 or dur <= a.max_dur),
        "audio_present": au is not None,
        "audio_covers_video": au is not None and abs(adur - dur) < 0.5,
        "loudness_-16_pm1": aud.get("lufs") is not None and abs(aud["lufs"] - LUFS_T) <= LUFS_TOL,
        "true_peak_le_-1dBTP": aud.get("true_peak_dbtp") is not None and aud["true_peak_dbtp"] <= TP_MAX,
        "brightness_band_45_70": BAND[0] <= mean_b <= BAND[1],
        "no_black_spans_over_0.5s": not interior_black,  # head fade-in / tail cut-to-black are listed but exempt
        "no_frozen_spans_over_2s": not frozen,
        "no_shot_over_15s": not long_shots,
    }
    stats = {
        "file": os.path.abspath(a.video), "duration": round(dur, 2), "size_mb": round(os.path.getsize(a.video) / 1e6, 2),
        "width": W, "height": H, "fps": fps, "codec": v["codec_name"], "pix_fmt": v.get("pix_fmt"),
        "audio_codec": au["codec_name"] if au else None, "audio_duration": round(adur, 2), "audio": aud,
        "mean_brightness": round(mean_b, 1), "brightness_band": list(BAND),
        "per_second_brightness": [round(float(lum[int(i * fps):int((i + 1) * fps)].mean()), 1) for i in range(int(dur))],
        "mean_saturation": round(float(sat.mean()), 3),
        "held_frame_ratio": round(float((diff < 0.6).mean()), 3) if len(diff) else 0,
        "big_change_ratio": round(float((diff > 2).mean()), 3) if len(diff) else 0,
        "cuts": cuts, "dips": dips, "light_changes": light_changes, "shot_count": len(shots),
        "median_shot_s": round(float(np.median([s["len"] for s in shots])), 2),
        "shots": shots, "long_shots_over_15s": long_shots,
        "black_spans": black_spans, "interior_black_spans": interior_black, "frozen_span_starts": frozen,
        "audio_onsets": ons, "audio_gaps_over_0.6s": gaps,
        "contact_pages": pages, "bursts": made,
        "inspector_checks": checks, "inspector_pass": all(checks.values()),
        "note": "Auto flags are leads, not verdicts. Warden confirms or rejects each one by looking at the frames.",
    }
    json.dump(stats, open(os.path.join(out, "stats.json"), "w"), indent=1)
    print(json.dumps({k: stats[k] for k in ["duration", "width", "height", "fps", "mean_brightness",
                                            "shot_count", "median_shot_s", "held_frame_ratio", "inspector_pass"]}))
    print("audio:", aud)
    print("failed checks:", [k for k, ok in checks.items() if not ok] or "none")
    print("cuts:", [fmt(c) for c in cuts], " dips:", [fmt(c) for c in dips])
    print("light changes / in-shot jumps:", [fmt(c) for c in light_changes])
    print("black spans:", black_spans, " frozen:", frozen)
    print("onsets:", [(fmt(t), r) for t, r in ons][:80])
    print("out:", out)


if __name__ == "__main__":
    main()

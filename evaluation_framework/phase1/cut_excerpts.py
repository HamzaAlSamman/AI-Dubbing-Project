#!/usr/bin/env python3
"""Deterministic excerpt rule for test_v1 (short-clip protocol, fixed 2026-12-21).

Rule (frozen before any lecture is seen, so the excerpt cannot be cherry-picked):
  * start = end of the first silence >= MIN_SIL s that begins at or after
    START_FRAC * duration (default 0.30);
  * end   = start of the first silence >= MIN_SIL s that begins at or after
    start + TARGET s (default 300 s);
  * if no silence is found, fall back to the exact time and record fallback=1;
  * silence = ffmpeg silencedetect noise=-35dB d=MIN_SIL on the full lecture.
The output is a stream copy re-encoded only for audio-video alignment
(libx264 crf 18 / aac 192k, 48 kHz) so cuts are frame-exact.

Usage:
  python cut_excerpts.py MANIFEST.json OUT_DIR [--target 300] [--start-frac 0.30]
Writes OUT_DIR/<id>.mp4 and OUT_DIR/excerpts.csv (id, start_s, end_s,
fallback_start, fallback_end, sha256). Never overwrites an existing file.
"""
import argparse, csv, hashlib, json, os, re, subprocess, sys

SIL_RE = re.compile(r"silence_(start|end): ([0-9.]+)")


def silences(path, noise="-35dB", d=0.25):
    out = subprocess.run(
        ["ffmpeg", "-hide_banner", "-nostats", "-i", path, "-vn",
         "-af", f"silencedetect=noise={noise}:d={d}", "-f", "null", "-"],
        capture_output=True, text=True).stderr
    ev, cur = [], None
    for kind, t in SIL_RE.findall(out):
        t = float(t)
        if kind == "start":
            cur = t
        elif cur is not None:
            ev.append((cur, t)); cur = None
    return ev


def duration(path):
    return float(subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "default=nw=1:nk=1", path], text=True).strip())


def pick(sil, dur, target=300.0, start_frac=0.30):
    t0 = start_frac * dur
    s = next((e for (b, e) in sil if b >= t0), None)
    fb_s = s is None
    start = t0 if fb_s else s
    t1 = start + target
    e = next((b for (b, _) in sil if b >= t1), None)
    fb_e = e is None or e > dur
    end = min(t1, dur) if fb_e else e
    return round(start, 3), round(end, 3), int(fb_s), int(fb_e)


def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("manifest"); ap.add_argument("out_dir")
    ap.add_argument("--target", type=float, default=300.0)
    ap.add_argument("--start-frac", type=float, default=0.30)
    a = ap.parse_args(argv)
    man = json.load(open(a.manifest, encoding="utf-8"))
    items = man["items"] if isinstance(man, dict) else man
    base = os.path.dirname(os.path.abspath(a.manifest))
    os.makedirs(a.out_dir, exist_ok=True)
    rows = []
    for it in items:
        if it.get("valid") is False:
            continue
        src = it.get("path") or it.get("file")
        src = src if os.path.isabs(src) else os.path.join(base, src)
        dst = os.path.join(a.out_dir, f"{it['id']}.mp4")
        if os.path.exists(dst):
            sys.exit(f"refusing to overwrite {dst}")
        dur = duration(src)
        st, en, fs, fe = pick(silences(src), dur, a.target, a.start_frac)
        subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error",
                        "-ss", f"{st}", "-i", src, "-t", f"{en - st:.3f}",
                        "-c:v", "libx264", "-crf", "18", "-preset", "medium",
                        "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
                        "-movflags", "+faststart", dst], check=True)
        rows.append(dict(id=it["id"], src_duration_s=round(dur, 3), start_s=st,
                         end_s=en, fallback_start=fs, fallback_end=fe,
                         sha256=sha256(dst)))
        print(it["id"], st, en, fs, fe)
    with open(os.path.join(a.out_dir, "excerpts.csv"), "w", newline="",
              encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader(); w.writerows(rows)


if __name__ == "__main__":
    main()

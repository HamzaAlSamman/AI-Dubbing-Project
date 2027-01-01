"""E0.4 (phase 0): why does S01 `identity_srr` fail on EDU002/EDU004?

Read-only analysis of one source video. Nothing is written next to the source.
Steps:
  1. Packet timestamps of the audio stream: deviation of each packet's pts from the
     contiguous timeline (cumulative sum of decoded sample counts), and step errors.
  2. Re-create the S01 v2 16 kHz mono output with the exact filter graph recorded in
     the S01 manifest (aresample async=1:min_hard_comp=0.02:first_pts=0).
  3. Build the evaluator reference exactly as `evaluate_s01_v2.timeline_windows` does
     (frames placed on their decoded pts, 2 ms jitter tolerance), and two alternative
     references: (a) contiguous decoding that ignores pts, (b) pts placement without the
     jitter tolerance.
  4. SRR of the output against each reference with the evaluator's own `lag_measure`.

Usage:  python phase0/e04_s01_identity_srr.py SRC.mp4 EVALUATOR.py WORKDIR
"""
from __future__ import annotations

import importlib.util, json, math, subprocess, sys, wave
from pathlib import Path

import av
import numpy as np
from scipy.signal import resample_poly

SR = 16000


def load_evaluator(path):
    spec = importlib.util.spec_from_file_location("ev", path)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m


def packet_timing(src, aidx):
    """Per decoded frame: pts (s), n samples. Deviation from contiguous timeline."""
    rows = []
    with av.open(src) as c:
        st = next(s for s in c.streams if s.index == aidx)
        for fr in c.decode(st):
            rows.append((float(fr.pts * fr.time_base) if fr.pts is not None else None, fr.samples, fr.sample_rate))
    sr = rows[0][2]
    t0 = rows[0][0]
    cum = 0; dev = []; steps = []
    prev = None
    for pts, n, _ in rows:
        dev.append(pts - (t0 + cum / sr))
        if prev is not None:
            steps.append(pts - prev[0] - prev[1] / sr)
        prev = (pts, n); cum += n
    dev = np.array(dev); steps = np.array(steps)
    return {
        "frames": len(rows), "sample_rate": sr, "frame_samples": sorted({r[1] for r in rows}),
        "final_deviation_ms": round(float(dev[-1]) * 1000, 3),
        "min_deviation_ms": round(float(dev.min()) * 1000, 3), "max_deviation_ms": round(float(dev.max()) * 1000, 3),
        "step_errors_nonzero": int(np.sum(np.abs(steps) > 1e-6)),
        "step_errors_gt_2ms": int(np.sum(np.abs(steps) > 0.002)),
        "step_errors_gt_20ms": int(np.sum(np.abs(steps) > 0.020)),
        "step_abs_ms_max": round(float(np.abs(steps).max()) * 1000, 3),
        "step_ms_values_top": [round(float(x) * 1000, 3) for x in np.unique(np.round(steps[np.abs(steps) > 1e-6], 6))[:12]],
    }, dev


def contiguous_windows(src, aidx, windows, sr_out=SR):
    """Reference (a): decode and concatenate samples, ignore pts entirely."""
    with av.open(src) as c:
        st = next(s for s in c.streams if s.index == aidx)
        chunks, sr = [], None
        for fr in c.decode(st):
            x = fr.to_ndarray().astype(np.float64)
            if not fr.format.is_planar: x = x.reshape(-1, len(fr.layout.channels)).T
            chunks.append(x.mean(0)); sr = fr.sample_rate
    y = np.concatenate(chunks)
    out = []
    for w0, w1 in windows:
        b = y[int(round(w0 * sr)):int(round(w1 * sr))]
        g = math.gcd(sr_out, sr); out.append(resample_poly(b, sr_out // g, sr // g))
    return out


def main(src, evaluator, work):
    ev = load_evaluator(evaluator); work = Path(work); work.mkdir(parents=True, exist_ok=True)
    pj = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", src],
                                   capture_output=True, text=True, check=True).stdout)
    aidx = next(s["index"] for s in pj["streams"] if s["codec_type"] == "audio")
    dur = float(pj["format"]["duration"])
    timing, dev = packet_timing(src, aidx)
    np.save(work / "pts_deviation_s.npy", dev)

    out16 = work / "s01v2_16k_mono.wav"
    if not out16.exists():
        fg = (f"[0:{aidx}]asetpts=PTS-0.000000/TB,aresample=async=1:min_hard_comp=0.02:first_pts=0,"
              f"apad=whole_dur={dur:.6f},aresample=16000,pan=mono|c0=0.5*c0+0.5*c1,"
              "aformat=sample_fmts=s16:channel_layouts=mono[asr]")
        subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-copyts", "-i", src, "-filter_complex", fg,
                        "-map", "[asr]", "-c:a", "pcm_s16le", "-bitexact", str(out16)], check=True)
    vdur = dur
    windows = ev.make_windows(vdur)
    out_w = ev.wav_windows(out16, windows)
    ref_eval, sr_native, _ = ev.timeline_windows(src, aidx, 0.0, windows)
    ref_contig = contiguous_windows(src, aidx, windows)
    ev.TS_JITTER_S = 0.0
    ref_nojit, _, _ = ev.timeline_windows(src, aidx, 0.0, windows)
    ev.TS_JITTER_S = 0.002
    res = {"source": Path(src).name, "audio_index": aidx, "duration_s": dur, "windows_s": windows, "timing": timing,
           "srr": []}
    for i, w in enumerate(windows):
        i0, i1 = int(w[0] * 1000), int(w[1] * 1000)
        row = {"window": w,
               "pts_deviation_ms_in_window": [round(float(np.interp(w[0], np.arange(len(dev)) * 1024 / sr_native, dev)) * 1000, 3),
                                              round(float(np.interp(w[1], np.arange(len(dev)) * 1024 / sr_native, dev)) * 1000, 3)],
               "output_vs_evaluator_ref": ev.lag_measure(out_w[i], ref_eval[i], 0.5),
               "output_vs_contiguous_ref": ev.lag_measure(out_w[i], ref_contig[i], 0.5),
               "output_vs_pts_ref_no_jitter_tol": ev.lag_measure(out_w[i], ref_nojit[i], 0.5),
               "evaluator_ref_vs_contiguous_ref": ev.lag_measure(ref_eval[i], ref_contig[i], 0.5)}
        res["srr"].append(row)
    print(json.dumps(res, indent=1))
    (work / "result.json").write_text(json.dumps(res, indent=1))


if __name__ == "__main__":
    main(*sys.argv[1:4])

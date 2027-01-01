"""Temporal synchronisation metrics (stage 5) and the no-cut timeline policy.

Definitions follow the project's validated rules (S06 v2 protocol §5, translation gate):
* window_i  = start_{i+1} - start_i - 0.10 s (last unit: its own duration), early start up
  to 0.50 s allowed by the translation gate;
* speed-up allowed only up to 1.25x (atempo), never slow-down to fill, never cut speech;
* anything still longer is an *overflow*: the next unit is delayed (end + 0.05 s) and logged.
Isochrony is additionally measured with the speech-overlap fraction used for human dubs by
Brannon et al. (TACL 2023): |A ∩ B| / |A ∪ B| of source vs. dub speech activity.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Sequence

import numpy as np

GAP_S = 0.10
MAX_SPEEDUP = 1.25
FIT_TOL = 1.05
MIN_RATIO = 0.60
DELAY_PAD_S = 0.05


@dataclass
class Unit:
    uid: str
    start: float           # source segment start (s)
    end: float             # source segment end (s)
    dur_tts: float         # generated Arabic speech duration (s), silence-trimmed
    meta: dict = field(default_factory=dict)


def windows(units: Sequence[Unit], gap: float = GAP_S) -> list[float]:
    w = []
    for i, u in enumerate(units):
        w.append((units[i + 1].start - u.start - gap) if i + 1 < len(units) else (u.end - u.start))
    return w


def zone(pred_s: float, slot_s: float, window_s: float, max_speedup=MAX_SPEEDUP, min_ratio=MIN_RATIO) -> str:
    """Translation-gate zones: fits | speedup | too_long | too_short (configs/translation_v1.toml)."""
    if pred_s <= window_s:
        return "too_short" if pred_s < min_ratio * slot_s else "fits"
    if pred_s <= window_s * max_speedup:
        return "speedup"
    return "too_long"


def simulate_timeline(units: Sequence[Unit], gap=GAP_S, max_speedup=MAX_SPEEDUP, fit_tol=FIT_TOL,
                      delay_pad=DELAY_PAD_S) -> dict:
    """Place every unit with the no-cut policy and report the sync KPIs.

    Returns per-unit placement and aggregate: share natural fit, share sped-up, share overflow,
    speed factors, delays (median / max), cumulative drift at the end, truncation (always 0 by
    construction; reported so that other policies can be compared on the same schema)."""
    w = windows(units, gap)
    t_free = -1e9; rows = []
    for u, win in zip(units, w):
        need = u.dur_tts / max(win, 1e-6)
        if need <= fit_tol:
            speed, state = 1.0, "fit"
        elif need <= max_speedup:
            speed, state = need, "speedup"
        else:
            speed, state = max_speedup, "overflow"
        out_dur = u.dur_tts / speed
        start = max(u.start, t_free)
        delay = start - u.start
        end = start + out_dur
        t_free = end + (delay_pad if end > u.start + win else 0.0)
        rows.append({"uid": u.uid, "window": win, "need": need, "speed": speed, "state": state,
                     "placed_start": start, "placed_end": end, "delay": delay,
                     "overrun_into_next": max(0.0, end - (u.start + win))})
    n = len(rows) or 1
    speeds = np.array([r["speed"] for r in rows]); delays = np.array([r["delay"] for r in rows])
    return {
        "units": rows,
        "n": len(rows),
        "share_fit": sum(r["state"] == "fit" for r in rows) / n,
        "share_speedup": sum(r["state"] == "speedup" for r in rows) / n,
        "share_overflow": sum(r["state"] == "overflow" for r in rows) / n,
        "share_truncated": 0.0,
        "speed_median": float(np.median(speeds)) if rows else None,
        "speed_p95": float(np.quantile(speeds, 0.95)) if rows else None,
        "delay_median_s": float(np.median(delays)) if rows else None,
        "delay_max_s": float(delays.max()) if rows else None,
        "end_drift_s": float(rows[-1]["placed_end"] - units[-1].end) if rows else None,
    }


def simulate_notebook_policy(units: Sequence[Unit], max_tempo: float = 1.8) -> dict:
    """The legacy notebook policy (graduation-1 cell 5.x): speed up to 1.8x then silently cut
    the rest to the slot. Implemented only to *measure* it as a baseline (S07 report)."""
    rows = []
    for u in units:
        slot = u.end - u.start
        need = u.dur_tts / max(slot, 1e-6)
        speed = min(max(need, 1.0), max_tempo)
        out = u.dur_tts / speed
        cut = max(0.0, out - slot)
        rows.append({"uid": u.uid, "speed": speed, "cut_s": cut, "cut_share": cut / out if out else 0})
    n = len(rows) or 1
    return {"n": len(rows), "share_truncated": sum(r["cut_s"] > 1e-3 for r in rows) / n,
            "share_tempo_gt_1_25": sum(r["speed"] > 1.25 for r in rows) / n,
            "speech_lost_share": sum(r["cut_s"] for r in rows) / max(1e-9, sum(u.dur_tts for u in units)),
            "units": rows}


# ------------------------------------------------------------------ isochrony on activity
def intervals_overlap_fraction(src: Sequence[tuple[float, float]], dub: Sequence[tuple[float, float]]) -> float:
    """|A∩B| / |A∪B| over speech-activity intervals (1.0 = perfect isochrony)."""
    def merge(iv):
        iv = sorted((a, b) for a, b in iv if b > a); out = []
        for a, b in iv:
            if out and a <= out[-1][1]:
                out[-1][1] = max(out[-1][1], b)
            else:
                out.append([a, b])
        return out
    A, B = merge(src), merge(dub)
    inter = 0.0; i = j = 0
    while i < len(A) and j < len(B):
        lo = max(A[i][0], B[j][0]); hi = min(A[i][1], B[j][1])
        inter += max(0.0, hi - lo)
        if A[i][1] < B[j][1]:
            i += 1
        else:
            j += 1
    union = sum(b - a for a, b in A) + sum(b - a for a, b in B) - inter
    return inter / union if union > 0 else float("nan")


def boundary_offsets(src: Sequence[tuple[float, float]], dub: Sequence[tuple[float, float]]) -> dict:
    """Per-unit start and end offsets dub - source (s); positive = dub later."""
    so = np.array([d[0] - s[0] for s, d in zip(src, dub)]); eo = np.array([d[1] - s[1] for s, d in zip(src, dub)])
    return {"start_abs_median": float(np.median(np.abs(so))), "end_abs_median": float(np.median(np.abs(eo))),
            "start_p95": float(np.quantile(np.abs(so), .95)), "end_p95": float(np.quantile(np.abs(eo), .95))}


# ------------------------------------------------------------------ duration prediction
def duration_prediction_error(pred: Sequence[float], real: Sequence[float]) -> dict:
    """|pred - real| / real: median and mean (the project reports median 10.9%)."""
    p = np.asarray(pred, float); r = np.asarray(real, float)
    e = np.abs(p - r) / np.maximum(r, 1e-9)
    return {"n": int(e.size), "median_ape": float(np.median(e)), "mean_ape": float(e.mean()),
            "p90_ape": float(np.quantile(e, .9))}


def speaking_rate(n_letters: int, speech_s: float) -> float:
    """Arabic letters per second of speech (silence at both ends excluded)."""
    return n_letters / speech_s if speech_s > 0 else float("nan")


# ------------------------------------------------------------------ A/V offset
def av_offset_ms(ref_env: np.ndarray, test_env: np.ndarray, rate_hz: float, max_lag_ms: float = 500) -> float:
    """Lag (ms) maximising the cross-correlation of two energy envelopes; positive = test later.
    Used by the S01/S10 evaluators to verify the timeline contract (t=0 = first video frame)."""
    a = (ref_env - ref_env.mean()) / (ref_env.std() + 1e-12); b = (test_env - test_env.mean()) / (test_env.std() + 1e-12)
    L = int(max_lag_ms / 1000 * rate_hz)
    lags = range(-L, L + 1)
    def cc(k):
        if k >= 0:
            x, y = a[:len(a) - k], b[k:]
        else:
            x, y = a[-k:], b[:len(b) + k]
        n = min(len(x), len(y)); return float(np.dot(x[:n], y[:n]) / max(n, 1))
    best = max(lags, key=cc)
    return 1000.0 * best / rate_hz

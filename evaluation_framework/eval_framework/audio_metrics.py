"""Signal-level metrics: separation (SI-SDR / SI-SDRi / leakage), loudness (ITU-R BS.1770)
and delivery checks for the remix and final render. PESQ / STOI / DNSMOS are wrapped from
their reference implementations when installed (see METRICS_IMPLEMENTATION.md)."""
from __future__ import annotations

import numpy as np


def si_sdr(est, ref, eps=1e-12) -> float:
    """Scale-invariant SDR (Le Roux et al. 2019), identical to evaluation/common/eval_common.py."""
    est = np.asarray(est, np.float64).ravel(); ref = np.asarray(ref, np.float64).ravel()
    n = min(len(est), len(ref)); est = est[:n] - est[:n].mean(); ref = ref[:n] - ref[:n].mean()
    a = np.dot(est, ref) / (np.dot(ref, ref) + eps)
    t = a * ref; e = est - t
    return float(10 * np.log10((np.dot(t, t) + eps) / (np.dot(e, e) + eps)))


def si_sdr_improvement(est, mix, ref) -> float:
    return si_sdr(est, ref) - si_sdr(mix, ref)


def leakage_db(background_est, mixture, speech_ref) -> float:
    """Energy of the speech reference that leaks into the separated background, relative to the
    speech energy (dB). Computed by projecting the background onto the speech reference."""
    b = np.asarray(background_est, float).ravel(); s = np.asarray(speech_ref, float).ravel()
    n = min(len(b), len(s)); b, s = b[:n], s[:n]
    a = np.dot(b, s) / (np.dot(s, s) + 1e-20)
    return float(10 * np.log10((np.dot(a * s, a * s) + 1e-20) / (np.dot(s, s) + 1e-20)))


def loudness_lufs(x, sr) -> float:
    """Integrated loudness, ITU-R BS.1770-4 K-weighting + gating (pyloudnorm)."""
    import pyloudnorm as pyln
    return float(pyln.Meter(sr).integrated_loudness(np.asarray(x, float)))


def true_peak_dbtp(x, sr, oversample: int = 4) -> float:
    """True peak via 4x polyphase oversampling (BS.1770 Annex 2 approach)."""
    from scipy.signal import resample_poly
    y = resample_poly(np.asarray(x, float), oversample, 1, axis=0)
    pk = np.max(np.abs(y))
    return float(20 * np.log10(pk + 1e-20))


def clipping_share(x, thr: float = 0.999) -> float:
    x = np.asarray(x, float); return float((np.abs(x) >= thr).mean())


def ducking_depth_db(bg_in_gaps_db: float, bg_under_speech_db: float) -> float:
    """How much the background is lowered under dubbed speech (S09 metric, dB)."""
    return bg_in_gaps_db - bg_under_speech_db


def pesq_wb(ref, deg, sr=16000):
    from pesq import pesq   # ITU-T P.862.2 reference wrapper (pip: pesq)
    return float(pesq(sr, np.asarray(ref, float), np.asarray(deg, float), "wb"))


def stoi(ref, deg, sr=16000, extended=False):
    from pystoi import stoi as _stoi   # Taal 2011 / Jensen 2016 (pip: pystoi)
    return float(_stoi(np.asarray(ref, float), np.asarray(deg, float), sr, extended=extended))

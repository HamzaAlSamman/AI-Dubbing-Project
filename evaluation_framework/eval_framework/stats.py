"""Statistics used by every stage: confidence intervals, paired tests, multiple-comparison
correction, equivalence (non-inferiority) tests and inter-rater agreement.

Design rules (EXPERIMENT_PLAN.md §2):
* The resampling unit is the *lecture/video* (cluster bootstrap) whenever segments from the
  same lecture are not independent; segment-level bootstrap is reported only as secondary.
* Every comparison between two systems is paired (same items) and reports the mean
  difference, its 95% CI and a p-value; "better" is claimed only if the CI excludes 0.
"""
from __future__ import annotations

import math
from collections import defaultdict
from typing import Callable, Iterable, Sequence

import numpy as np

DEFAULT_B = 10_000
DEFAULT_SEED = 20261220


def _rng(seed):
    return np.random.default_rng(DEFAULT_SEED if seed is None else seed)


# ------------------------------------------------------------------ one-sample intervals
def bootstrap_ci(values: Sequence[float], stat: Callable = np.mean, b: int = DEFAULT_B,
                 alpha: float = 0.05, seed: int | None = None) -> dict:
    """Percentile bootstrap CI of ``stat`` over i.i.d. items (Efron 1979)."""
    x = np.asarray([v for v in values if v is not None and not _isnan(v)], dtype=float)
    if x.size == 0:
        return {"n": 0, "estimate": None, "lo": None, "hi": None}
    r = _rng(seed)
    idx = r.integers(0, x.size, size=(b, x.size))
    boots = np.apply_along_axis(stat, 1, x[idx]) if stat is not np.mean else x[idx].mean(axis=1)
    lo, hi = np.quantile(boots, [alpha / 2, 1 - alpha / 2])
    return {"n": int(x.size), "estimate": float(stat(x)), "lo": float(lo), "hi": float(hi),
            "method": "percentile bootstrap", "B": b}


def cluster_bootstrap_ci(values: Sequence[float], clusters: Sequence, stat: str = "mean",
                         b: int = DEFAULT_B, alpha: float = 0.05, seed: int | None = None) -> dict:
    """Two-level-aware CI: resample whole clusters (lectures) with replacement, then pool
    their items. ``stat`` is 'mean' (item-weighted) or 'proportion' (same thing for 0/1)."""
    groups = defaultdict(list)
    for v, c in zip(values, clusters):
        if v is not None and not _isnan(v):
            groups[c].append(float(v))
    keys = list(groups)
    if not keys:
        return {"n": 0, "clusters": 0, "estimate": None, "lo": None, "hi": None}
    sums = np.array([sum(groups[k]) for k in keys])
    cnts = np.array([len(groups[k]) for k in keys])
    r = _rng(seed)
    idx = r.integers(0, len(keys), size=(b, len(keys)))
    boots = sums[idx].sum(axis=1) / cnts[idx].sum(axis=1)
    lo, hi = np.quantile(boots, [alpha / 2, 1 - alpha / 2])
    return {"n": int(cnts.sum()), "clusters": len(keys), "estimate": float(sums.sum() / cnts.sum()),
            "lo": float(lo), "hi": float(hi), "method": "cluster (lecture) bootstrap", "B": b,
            "warning": "fewer than 5 clusters: interval unreliable" if len(keys) < 5 else None}


def wilson_ci(successes: int, n: int, alpha: float = 0.05) -> dict:
    """Wilson score interval for a proportion (better than normal approx. for small n)."""
    if n == 0:
        return {"n": 0, "estimate": None, "lo": None, "hi": None}
    z = _z(1 - alpha / 2)
    p = successes / n
    den = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / den
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return {"n": n, "estimate": p, "lo": max(0.0, centre - half), "hi": min(1.0, centre + half),
            "method": "Wilson score"}


# ------------------------------------------------------------------ paired comparisons
def paired_bootstrap(a: Sequence[float], b_: Sequence[float], clusters: Sequence | None = None,
                     higher_is_better: bool = True, b: int = DEFAULT_B, alpha: float = 0.05,
                     seed: int | None = None) -> dict:
    """Paired bootstrap of mean(a - b) (Koehn 2004), optionally resampling clusters.

    Returns the mean difference oriented so that positive = system *a* better, its CI, the
    one-sided bootstrap p-value P(diff <= 0), and win/tie/loss counts."""
    a = np.asarray(a, float); b_ = np.asarray(b_, float)
    keep = ~(np.isnan(a) | np.isnan(b_))
    a, b_ = a[keep], b_[keep]
    d = (a - b_) if higher_is_better else (b_ - a)
    if d.size == 0:
        return {"n": 0}
    r = _rng(seed)
    if clusters is None:
        idx = r.integers(0, d.size, size=(b, d.size))
        boots = d[idx].mean(axis=1)
    else:
        cl = np.asarray(clusters)[keep]
        keys = list(dict.fromkeys(cl.tolist()))
        sums = np.array([d[cl == k].sum() for k in keys]); cnts = np.array([(cl == k).sum() for k in keys])
        idx = r.integers(0, len(keys), size=(b, len(keys)))
        boots = sums[idx].sum(axis=1) / cnts[idx].sum(axis=1)
    lo, hi = np.quantile(boots, [alpha / 2, 1 - alpha / 2])
    return {"n": int(d.size), "mean_diff": float(d.mean()), "lo": float(lo), "hi": float(hi),
            "p_one_sided": float((boots <= 0).mean()),
            "wins": int((d > 0).sum()), "ties": int((d == 0).sum()), "losses": int((d < 0).sum()),
            "significant": bool(lo > 0 or hi < 0), "orientation": "positive = first system better"}


def wilcoxon_signed_rank(a: Sequence[float], b_: Sequence[float]) -> dict:
    """Two-sided Wilcoxon signed-rank test (Wilcoxon 1945) on paired items (zeros dropped)."""
    from scipy.stats import wilcoxon
    a = np.asarray(a, float); b_ = np.asarray(b_, float)
    d = a - b_
    d = d[~np.isnan(d)]
    if np.count_nonzero(d) < 1:
        return {"n": int(d.size), "statistic": None, "p": 1.0}
    res = wilcoxon(d, zero_method="wilcox", alternative="two-sided")
    return {"n": int(d.size), "n_nonzero": int(np.count_nonzero(d)), "statistic": float(res.statistic),
            "p": float(res.pvalue)}


def sign_test(wins: int, losses: int) -> float:
    """Exact two-sided sign test p-value on non-tied pairs."""
    from scipy.stats import binomtest
    n = wins + losses
    return 1.0 if n == 0 else float(binomtest(wins, n, 0.5).pvalue)


def mcnemar_exact(b01: int, b10: int) -> float:
    """Exact McNemar test for paired binary outcomes (discordant counts)."""
    return sign_test(b01, b10)


def holm(pvalues: dict) -> dict:
    """Holm (1979) step-down adjusted p-values; keys preserved."""
    items = sorted(pvalues.items(), key=lambda kv: kv[1])
    m = len(items); out = {}; running = 0.0
    for i, (k, p) in enumerate(items):
        running = max(running, min(1.0, (m - i) * p))
        out[k] = running
    return out


def benjamini_hochberg(pvalues: dict) -> dict:
    items = sorted(pvalues.items(), key=lambda kv: kv[1]); m = len(items); out = {}; prev = 1.0
    for rank in range(m, 0, -1):
        k, p = items[rank - 1]
        prev = min(prev, p * m / rank); out[k] = prev
    return out


def tost_paired(a: Sequence[float], b_: Sequence[float], margin: float, alpha: float = 0.05,
                higher_is_better: bool = True) -> dict:
    """Non-inferiority / equivalence of system a vs b on paired items (Schuirmann 1987).

    Non-inferiority holds when the lower (1-2*alpha) CI bound of (a-b) is > -margin
    (oriented so that positive = a better)."""
    from scipy.stats import t as tdist
    a = np.asarray(a, float); b_ = np.asarray(b_, float)
    d = (a - b_) if higher_is_better else (b_ - a)
    d = d[~np.isnan(d)]
    n = d.size
    if n < 2:
        return {"n": n}
    se = d.std(ddof=1) / math.sqrt(n)
    tcrit = tdist.ppf(1 - alpha, n - 1)
    lo, hi = d.mean() - tcrit * se, d.mean() + tcrit * se
    p_noninf = 1 - tdist.cdf((d.mean() + margin) / se, n - 1) if se > 0 else 0.0
    return {"n": n, "mean_diff": float(d.mean()), "ci90_lo": float(lo), "ci90_hi": float(hi),
            "margin": margin, "non_inferior": bool(lo > -margin), "equivalent": bool(lo > -margin and hi < margin),
            "p_non_inferiority": float(p_noninf)}


def cohens_dz(a: Sequence[float], b_: Sequence[float]) -> float:
    d = np.asarray(a, float) - np.asarray(b_, float); d = d[~np.isnan(d)]
    return float(d.mean() / d.std(ddof=1)) if d.size > 1 and d.std(ddof=1) > 0 else float("nan")


def n_for_paired_mean(sd_diff: float, delta: float, alpha: float = 0.05, power: float = 0.8) -> int:
    """Items needed to detect mean paired difference ``delta`` (normal approximation)."""
    z = _z(1 - alpha / 2) + _z(power)
    return int(math.ceil((z * sd_diff / delta) ** 2))


def n_for_proportion(p: float, half_width: float, alpha: float = 0.05) -> int:
    """Items needed so a proportion near ``p`` has a 95% CI of +-half_width."""
    z = _z(1 - alpha / 2)
    return int(math.ceil(z * z * p * (1 - p) / half_width ** 2))


# ------------------------------------------------------------------ agreement
def krippendorff_alpha(ratings: Sequence[Sequence[float | None]], level: str = "interval") -> float:
    """Krippendorff's alpha (Hayes & Krippendorff 2007). ``ratings[r][u]`` = rater r on unit u,
    None = missing. level: 'nominal' | 'ordinal' | 'interval'."""
    units = defaultdict(list)
    for row in ratings:
        for u, v in enumerate(row):
            if v is not None and not _isnan(v):
                units[u].append(v)
    pairable = {u: vs for u, vs in units.items() if len(vs) >= 2}
    values = sorted({v for vs in pairable.values() for v in vs})
    if len(values) < 2:
        return float("nan")
    n_c = defaultdict(float)
    for vs in pairable.values():
        for v in vs:
            n_c[v] += 1
    n = sum(n_c.values())

    def delta(c, k):
        if level == "nominal":
            return 0.0 if c == k else 1.0
        if level == "interval":
            return (c - k) ** 2
        if level == "ordinal":
            lo, hi = sorted((c, k))
            s = sum(n_c[g] for g in values if lo <= g <= hi) - (n_c[lo] + n_c[hi]) / 2
            return s ** 2
        raise ValueError(level)

    do = 0.0
    for vs in pairable.values():
        m = len(vs)
        do += sum(delta(vs[i], vs[j]) for i in range(m) for j in range(m) if i != j) / (m - 1)
    do /= n
    de = sum(n_c[c] * n_c[k] * delta(c, k) for c in values for k in values) / (n * (n - 1))
    return float(1 - do / de) if de > 0 else float("nan")


def icc2(matrix: Sequence[Sequence[float]]) -> dict:
    """ICC(2,1) and ICC(2,k) (Shrout & Fleiss 1979) for a complete items x raters matrix."""
    x = np.asarray(matrix, float)
    n, k = x.shape
    gm = x.mean()
    ssr = k * ((x.mean(axis=1) - gm) ** 2).sum(); ssc = n * ((x.mean(axis=0) - gm) ** 2).sum()
    sse = ((x - gm) ** 2).sum() - ssr - ssc
    msr, msc, mse = ssr / (n - 1), ssc / (k - 1), sse / ((n - 1) * (k - 1))
    icc21 = (msr - mse) / (msr + (k - 1) * mse + k * (msc - mse) / n)
    icc2k = (msr - mse) / (msr + (msc - mse) / n)
    return {"ICC(2,1)": float(icc21), "ICC(2,k)": float(icc2k), "n_items": n, "n_raters": k}


def mos_summary(scores: Sequence[float], items: Sequence | None = None, raters: Sequence | None = None,
                b: int = DEFAULT_B, seed: int | None = None) -> dict:
    """MOS with a 95% CI. If item and rater ids are given, a two-way (items x raters) bootstrap
    is used, which is wider and more honest than treating ratings as independent."""
    s = np.asarray(scores, float)
    if items is None or raters is None:
        ci = bootstrap_ci(s, b=b, seed=seed)
        ci["method"] = "percentile bootstrap over ratings (assumes independence)"
        return ci
    items = np.asarray(items); raters = np.asarray(raters)
    ik = {k: i for i, k in enumerate(dict.fromkeys(items.tolist()))}
    rk = {k: i for i, k in enumerate(dict.fromkeys(raters.tolist()))}
    ii = np.array([ik[i] for i in items.tolist()]); rr = np.array([rk[j] for j in raters.tolist()])
    r = _rng(seed); boots = np.empty(b)
    for t in range(b):
        wi = np.bincount(r.integers(0, len(ik), len(ik)), minlength=len(ik))
        wr = np.bincount(r.integers(0, len(rk), len(rk)), minlength=len(rk))
        w = wi[ii] * wr[rr]
        boots[t] = (w * s).sum() / w.sum() if w.sum() else np.nan
    lo, hi = np.nanquantile(boots, [0.025, 0.975])
    return {"n": int(s.size), "items": len(ik), "raters": len(rk), "estimate": float(s.mean()),
            "lo": float(lo), "hi": float(hi), "method": "two-way (item x rater) bootstrap"}


# ------------------------------------------------------------------ helpers
def _isnan(v) -> bool:
    try:
        return math.isnan(v)
    except TypeError:
        return False


def _z(q: float) -> float:
    from statistics import NormalDist
    return NormalDist().inv_cdf(q)

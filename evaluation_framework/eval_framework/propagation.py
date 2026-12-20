"""Error-propagation analysis across pipeline stages.

Two complementary designs (EXPERIMENT_PLAN.md, section on propagation):

1. Oracle substitution: run the pipeline with stage k's output replaced by its oracle
   (human transcript, reference translation, natural speech...). The effect of stage k
   on a downstream metric M is  Delta_k = M(system) - M(oracle_k), compared *paired*
   per unit with a (cluster) bootstrap.
2. Conditional failure: on the system run, P(downstream fail | upstream fail) versus
   P(downstream fail | upstream ok), summarised as risk ratio and odds ratio with a
   Haldane-Anscombe 0.5 correction and a Woolf log-OR 95% CI.
"""
from __future__ import annotations

import math
from typing import Sequence

from .stats import paired_bootstrap


def oracle_delta(system: Sequence[float], oracle: Sequence[float], clusters=None,
                 higher_is_better: bool = True, seed: int | None = None) -> dict:
    """Paired effect of replacing a stage by its oracle; positive = oracle better,
    i.e. that stage costs this much of the downstream metric."""
    r = paired_bootstrap(oracle, system, clusters=clusters, higher_is_better=higher_is_better, seed=seed)
    r["interpretation"] = "positive = the oracle stage is better: the real stage loses this much downstream"
    return r


def conditional_failure(upstream_fail: Sequence[bool], downstream_fail: Sequence[bool]) -> dict:
    a = sum(1 for u, d in zip(upstream_fail, downstream_fail) if u and d)
    b = sum(1 for u, d in zip(upstream_fail, downstream_fail) if u and not d)
    c = sum(1 for u, d in zip(upstream_fail, downstream_fail) if not u and d)
    d_ = sum(1 for u, d in zip(upstream_fail, downstream_fail) if not u and not d)
    p1 = a / (a + b) if a + b else None
    p0 = c / (c + d_) if c + d_ else None
    aa, bb, cc, dd = (x + 0.5 for x in (a, b, c, d_))
    or_ = (aa * dd) / (bb * cc)
    se = math.sqrt(1 / aa + 1 / bb + 1 / cc + 1 / dd)
    return {"table": {"up_fail_down_fail": a, "up_fail_down_ok": b, "up_ok_down_fail": c, "up_ok_down_ok": d_},
            "p_down_fail_given_up_fail": p1, "p_down_fail_given_up_ok": p0,
            "risk_ratio": (p1 / p0) if (p1 is not None and p0) else None,
            "odds_ratio": or_, "or_lo": math.exp(math.log(or_) - 1.96 * se),
            "or_hi": math.exp(math.log(or_) + 1.96 * se),
            "note": "0.5 continuity correction (Haldane-Anscombe); Woolf CI"}


def attribution_table(deltas: dict[str, dict]) -> list[dict]:
    """Rank stages by their oracle delta (largest downstream loss first)."""
    rows = [{"stage": k, "delta": v.get("mean_diff"), "lo": v.get("lo"), "hi": v.get("hi"),
             "significant": v.get("significant")} for k, v in deltas.items()]
    return sorted(rows, key=lambda r: -(r["delta"] or 0))

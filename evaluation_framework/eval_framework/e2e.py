"""End-to-end joint gate: does one dubbed unit preserve meaning, intelligibility,
naturalness and synchronisation *at the same time*?

Each unit is a dict of already-measured per-unit values (from the stage evaluators).
A unit passes the joint gate only if every *gating* dimension passes. Missing values
are never treated as a pass: the unit is reported as ``incomplete`` instead, so that an
unmeasured dimension can never inflate the joint pass rate.

Default thresholds are the project's *existing* validated criteria (see
ACCEPTANCE_CRITERIA.md); each carries its provenance. Naturalness (UTMOS) is
recorded but not gating, because UTMOS is not validated for Arabic (auxiliary only).
"""
from __future__ import annotations

from collections import Counter, defaultdict
from typing import Iterable

from .stats import cluster_bootstrap_ci, wilson_ci

# name -> (field, comparator, threshold, provenance)
DEFAULT_GATES: dict[str, tuple[str, str, object, str]] = {
    "meaning_qe": ("metricx_qe", "<=", 5.0, "translation/configs/translation_v1.toml gate (MetricX-24 QE <= 5)"),
    "meaning_critical": ("critical_errors", "==", 0, "RESEARCH_EVALUATION_PLAN v1 S05: 0 new critical errors"),
    "facts_numbers": ("numbers_ok", "is", True, "translation gate: numbers preserved"),
    "facts_negation": ("negation_ok", "is", True, "translation gate: negation preserved"),
    "intelligibility": ("cer_backtrans", "<=", 0.10, "audio gate: Whisper large-v3 CER <= 10% per unit"),
    "sync_speed": ("speed", "<=", 1.25, "translation gate / S07: speed-up <= 1.25x"),
    "sync_no_overlap": ("overlap_next", "is", False, "audio gate: ends >= 0.10 s before next unit"),
    "sync_no_cut": ("truncated", "is", False, "project rule: never cut speech"),
}
NON_GATING = {"naturalness_utmos": "utmos", "terminology": "terms_ok"}


def _check(value, op, thr) -> bool:
    if op == "<=":
        return value <= thr
    if op == ">=":
        return value >= thr
    if op == "==":
        return value == thr
    if op == "is":
        return bool(value) is thr
    raise ValueError(op)


def evaluate_unit(u: dict, gates: dict | None = None) -> dict:
    gates = gates or DEFAULT_GATES
    failed, missing = [], []
    for name, (field, op, thr, _src) in gates.items():
        v = u.get(field)
        if v is None:
            missing.append(name)
        elif not _check(v, op, thr):
            failed.append(name)
    status = "fail" if failed else ("incomplete" if missing else "pass")
    return {"uid": u.get("uid"), "lecture": u.get("lecture"), "status": status,
            "failed": failed, "missing": missing,
            "aux": {k: u.get(f) for k, f in NON_GATING.items()}}


def joint_report(units: Iterable[dict], gates: dict | None = None, seed: int | None = None) -> dict:
    """Joint pass rate (over complete units) with Wilson and lecture-cluster CIs, plus
    failure attribution: how often each dimension fails (any) and fails alone (sole)."""
    res = [evaluate_unit(u, gates) for u in units]
    complete = [r for r in res if r["status"] != "incomplete"]
    n_pass = sum(r["status"] == "pass" for r in complete)
    any_fail, sole_fail = Counter(), Counter()
    for r in complete:
        for f in r["failed"]:
            any_fail[f] += 1
        if len(r["failed"]) == 1:
            sole_fail[r["failed"][0]] += 1
    per_lecture = defaultdict(lambda: [0, 0])
    for r in complete:
        per_lecture[r["lecture"]][0] += r["status"] == "pass"
        per_lecture[r["lecture"]][1] += 1
    out = {
        "n_units": len(res), "n_complete": len(complete),
        "n_incomplete": len(res) - len(complete),
        "joint_pass": wilson_ci(n_pass, len(complete)) if complete else None,
        "fail_any": dict(any_fail), "fail_sole": dict(sole_fail),
        "per_lecture": {k: {"pass": v[0], "n": v[1]} for k, v in per_lecture.items()},
        "units": res,
    }
    if complete and all(r["lecture"] is not None for r in complete):
        out["joint_pass_cluster"] = cluster_bootstrap_ci(
            [1.0 if r["status"] == "pass" else 0.0 for r in complete],
            [r["lecture"] for r in complete], seed=seed)
    return out

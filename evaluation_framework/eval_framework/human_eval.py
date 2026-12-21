"""Design generators and post-screening for the human evaluations (EXPERIMENT_PLAN.md §5, §6).

Human evaluation is for research validation only; nothing here runs in production.
Every generator is deterministic given its seed, so the design can be pre-registered
(published before any rating is collected) and re-created exactly.

Contents
* mqm_sample        stratified MQM sample (accepted/rejected x domain) + separate training units
* mqm_unit_score    MQM penalty per unit, weights of Freitag et al. 2021 (verified from the paper)
* mos_design        balanced (Latin-square) MOS design: each listener hears every system,
                    never the same sentence twice, every system x sentence equally often
* mushra_design     MUSHRA trials with hidden reference + 3.5 kHz and 7 kHz anchors (BS.1534-3)
* mushra_postscreen BS.1534-3 Annex 1 §4.1.2 exclusion rules
* mos_postscreen    project rule (EXPERIMENT_PLAN §5.1): exclude a listener who rates the low
                    anchor above the high anchor in > 20% of attempts
* comprehension_design  counterbalanced assignment of lectures to conditions (dubbed / subtitles)
"""
from __future__ import annotations

import math
from collections import Counter, defaultdict
from typing import Sequence

import numpy as np

# Freitag et al. 2021 (TACL 9:1460-1474), checked against the paper: Major 5, Minor 1,
# Minor/Fluency-Punctuation 0.1, Non-translation 25.
MQM_WEIGHTS = {"major": 5.0, "minor": 1.0, "minor_punctuation": 0.1, "non_translation": 25.0,
               # Project extension (proposed, EXPERIMENT_PLAN §5.2): "critical" = changes the
               # scientific meaning. Scored like non-translation so it can never be averaged away.
               "critical": 25.0}

# ITU-R BS.1534-3 (10/2015), Annex 1 §4.1.2 and §5.1/§5.3 (read 2026-12-21).
BS1534_HIDDEN_REF_MIN = 90
BS1534_MID_ANCHOR_MAX = 90
BS1534_ITEM_SHARE = 0.15
BS1534_ANCHOR_ITEM_DISABLE_SHARE = 0.25
BS1534_MAX_SIGNALS_PER_TRIAL = 12
BS1534_ANCHORS = {"anchor_low_3k5": 3500, "anchor_mid_7k": 7000}

PROJECT_ANCHOR_INVERSION_SHARE = 0.20  # EXPERIMENT_PLAN §5.1, pre-registered project rule


def _rng(seed):
    return np.random.default_rng(seed)


# ------------------------------------------------------------------ MQM
def mqm_sample(units: Sequence[dict], n: int, n_train: int = 20, strata=("accepted", "domain"),
               seed: int = 20261221) -> dict:
    """Stratified random sample. ``units``: dicts with 'id' and the strata keys.
    Allocation is proportional to stratum size with the largest-remainder method, except that
    every non-empty stratum gets at least one unit. Training units are drawn first from the
    remaining pool and never enter the analysis sample."""
    r = _rng(seed)
    groups = defaultdict(list)
    for u in units:
        groups[tuple(u[k] for k in strata)].append(u["id"])
    keys = sorted(groups, key=str)
    total = sum(len(groups[k]) for k in keys)
    if n + n_train > total:
        raise ValueError(f"need {n + n_train} units, have {total}")
    for k in keys:
        groups[k] = list(r.permutation(groups[k]))
    quota = {k: n * len(groups[k]) / total for k in keys}
    alloc = {k: max(1, int(math.floor(quota[k]))) for k in keys}
    rest = n - sum(alloc.values())
    for k in sorted(keys, key=lambda k: quota[k] - math.floor(quota[k]), reverse=True):
        if rest <= 0:
            break
        if alloc[k] < len(groups[k]):
            alloc[k] += 1; rest -= 1
    while rest < 0:  # minimum-one rule overshot: trim the largest strata
        k = max(keys, key=lambda k: alloc[k]); alloc[k] -= 1; rest += 1
    sample = [(uid, k) for k in keys for uid in groups[k][:alloc[k]]]
    pool = [uid for k in keys for uid in groups[k][alloc[k]:]]
    train = list(r.permutation(pool)[:n_train])
    order = r.permutation(len(sample))
    return {"sample": [sample[i][0] for i in order], "train": train,
            "allocation": {"|".join(map(str, k)): alloc[k] for k in keys}, "seed": seed}


def mqm_unit_score(errors: Sequence[dict]) -> float:
    """Sum of weights; ``errors``: dicts with 'severity' in MQM_WEIGHTS keys (or 'major'/'minor'
    plus 'category'=='fluency/punctuation' for the 0.1 case)."""
    s = 0.0
    for e in errors:
        sev = e["severity"]
        if sev == "minor" and str(e.get("category", "")).lower() in ("fluency/punctuation", "punctuation"):
            sev = "minor_punctuation"
        s += MQM_WEIGHTS[sev]
    return s


# ------------------------------------------------------------------ MOS
def mos_design(systems: Sequence[str], sentences: Sequence[str], n_listeners: int,
               seed: int = 20261221, anchors: Sequence[str] = ("anchor_natural", "anchor_degraded"),
               attention_every: int = 10) -> list[dict]:
    """Latin-square design. Sentences are split into blocks of len(systems); within a block,
    listener l hears sentence j with system (j + l) mod S. So every listener rates every system
    equally often, never hears a sentence twice, and over S listeners every (system, sentence)
    cell is covered once. Requires len(sentences) % len(systems) == 0 and n_listeners % S == 0
    for exact balance (checked). Anchors are added once per listener; an attention check every
    ``attention_every`` trials. Presentation order is shuffled per listener."""
    S, J = len(systems), len(sentences)
    if J % S:
        raise ValueError(f"len(sentences)={J} must be a multiple of len(systems)={S}")
    if n_listeners % S:
        raise ValueError(f"n_listeners={n_listeners} must be a multiple of len(systems)={S}")
    r = _rng(seed)
    sent = list(r.permutation(list(sentences)))
    rows = []
    for l in range(n_listeners):
        trials = [{"listener": f"L{l + 1:02d}", "sentence": sent[j], "system": systems[(j + l) % S],
                   "kind": "test"} for j in range(J)]
        for a in anchors:
            trials.append({"listener": f"L{l + 1:02d}", "sentence": sent[(l) % J], "system": a, "kind": "anchor"})
        trials = [trials[i] for i in r.permutation(len(trials))]
        out = []
        for t in trials:
            out.append(t)
            if attention_every and len([x for x in out if x["kind"] != "attention"]) % attention_every == 0:
                out.append({"listener": t["listener"], "sentence": "ATTENTION", "system": "attention_check",
                            "kind": "attention"})
        for i, t in enumerate(out):
            t["position"] = i + 1
        rows.extend(out)
    return rows


def mos_postscreen(ratings: Sequence[dict], high="anchor_natural", low="anchor_degraded",
                   share: float = PROJECT_ANCHOR_INVERSION_SHARE) -> dict:
    """ratings: dicts listener, system, score, attempt (an attempt groups one high and one low
    anchor rating). Exclude a listener whose low anchor > high anchor in > share of attempts."""
    by = defaultdict(lambda: defaultdict(dict))
    for x in ratings:
        if x["system"] in (high, low):
            by[x["listener"]][x.get("attempt", 0)][x["system"]] = x["score"]
    out = {}
    for lis, att in by.items():
        pairs = [(a[high], a[low]) for a in att.values() if high in a and low in a]
        inv = sum(1 for h, lo in pairs if lo > h)
        out[lis] = {"attempts": len(pairs), "inversions": inv,
                    "exclude": bool(pairs) and inv / len(pairs) > share}
    return out


# ------------------------------------------------------------------ MUSHRA
def mushra_design(items: Sequence[str], conditions: Sequence[str], n_listeners: int,
                  seed: int = 20261221) -> list[dict]:
    """One trial per item; each trial holds the open reference plus, in random order, the hidden
    reference, the two BS.1534-3 anchors and the conditions under test. Item order is randomised
    per listener."""
    signals = ["hidden_reference", *BS1534_ANCHORS, *conditions]
    if len(signals) > BS1534_MAX_SIGNALS_PER_TRIAL:
        raise ValueError(f"{len(signals)} signals per trial > {BS1534_MAX_SIGNALS_PER_TRIAL} (BS.1534-3 §5.3)")
    r = _rng(seed)
    rows = []
    for l in range(n_listeners):
        for pos, i in enumerate(r.permutation(len(items))):
            order = [signals[k] for k in r.permutation(len(signals))]
            for slot, s in enumerate(order):
                rows.append({"listener": f"L{l + 1:02d}", "trial": pos + 1, "item": items[i],
                             "slot": chr(ord("A") + slot), "signal": s})
    return rows


def mushra_postscreen(ratings: Sequence[dict]) -> dict:
    """BS.1534-3 Annex 1 §4.1.2. ratings: dicts listener, item, signal, score (0-100).
    Exclude a listener who rates the hidden reference < 90 for > 15% of items, or the mid anchor
    > 90 for > 15% of items. Items where > 25% of listeners rate the mid anchor > 90 are not used
    for the mid-anchor rule."""
    ref = defaultdict(dict); mid = defaultdict(dict)
    for x in ratings:
        if x["signal"] == "hidden_reference":
            ref[x["listener"]][x["item"]] = x["score"]
        elif x["signal"] == "anchor_mid_7k":
            mid[x["listener"]][x["item"]] = x["score"]
    items_mid = defaultdict(list)
    for lis, d in mid.items():
        for it, s in d.items():
            items_mid[it].append(s)
    disabled = {it for it, v in items_mid.items()
                if sum(s > BS1534_MID_ANCHOR_MAX for s in v) / len(v) > BS1534_ANCHOR_ITEM_DISABLE_SHARE}
    out = {}
    for lis in set(ref) | set(mid):
        r_ = ref.get(lis, {}); m_ = {k: v for k, v in mid.get(lis, {}).items() if k not in disabled}
        r_bad = sum(s < BS1534_HIDDEN_REF_MIN for s in r_.values())
        m_bad = sum(s > BS1534_MID_ANCHOR_MAX for s in m_.values())
        ex_r = bool(r_) and r_bad / len(r_) > BS1534_ITEM_SHARE
        ex_m = bool(m_) and m_bad / len(m_) > BS1534_ITEM_SHARE
        out[lis] = {"ref_below_90": r_bad, "ref_items": len(r_), "mid_above_90": m_bad, "mid_items": len(m_),
                    "exclude": ex_r or ex_m, "reason": [k for k, v in (("hidden_reference", ex_r), ("mid_anchor", ex_m)) if v]}
    return {"listeners": out, "mid_anchor_items_disabled": sorted(disabled)}


# ------------------------------------------------------------------ comprehension study
def comprehension_design(lectures: Sequence[str], conditions: Sequence[str], n_participants: int,
                         seed: int = 20261221) -> list[dict]:
    """Within-subject, counterbalanced: each participant sees every lecture once and every condition
    equally often; lecture->condition mapping rotates (Latin square) and lecture order is
    balanced by rotation as well. Requires len(lectures) % len(conditions) == 0 and
    n_participants % (len(conditions) * len(lectures)) == 0 for full balance of order (checked
    only for the condition mapping; order balance is reported)."""
    C, K = len(conditions), len(lectures)
    if K % C:
        raise ValueError(f"len(lectures)={K} must be a multiple of len(conditions)={C}")
    if n_participants % C:
        raise ValueError(f"n_participants={n_participants} must be a multiple of len(conditions)={C}")
    r = _rng(seed)
    lec = list(r.permutation(list(lectures)))
    rows = []
    for p in range(n_participants):
        seq = [lec[(k + p) % K] for k in range(K)]  # order rotation
        for pos, L in enumerate(seq):
            c = conditions[(lec.index(L) + p) % C]
            rows.append({"participant": f"P{p + 1:02d}", "position": pos + 1, "lecture": L, "condition": c})
    return rows


def balance_report(rows: Sequence[dict], a: str, b: str) -> dict:
    """Counts of (a, b) pairs, to check a design is balanced."""
    c = Counter((x[a], x[b]) for x in rows)
    v = list(c.values())
    return {"cells": len(c), "min": min(v), "max": max(v), "balanced": min(v) == max(v)}

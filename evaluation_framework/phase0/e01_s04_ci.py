"""E0.1 (S04) — WER with 95% CIs from the existing Whisper run (no re-decoding).

Input : evaluation/S04/runs/baseline_whisper_v1/results.json (owner's PC)
Resampling unit: the 5-minute window (6 windows from 2 lectures). With only 2 lectures a
lecture-level CI is impossible; the window-level CI is reported with that caveat.
Pooled WER per resample = sum(errors)/sum(ref_words), as in the original run.
"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np

d = json.load(open(sys.argv[1], encoding="utf-8"))
B, SEED = 10000, 20261220
out = {"source": sys.argv[1], "reference": d["settings"]["reference"], "decode": d["settings"]["decode"],
       "unit": "5-min window (6 windows, 2 lectures)", "models": {}, "paired": {}}
wins = sorted(d["models"]["small"]["windows"])
rng = np.random.default_rng(SEED)
idx = rng.integers(0, len(wins), size=(B, len(wins)))

def arr(m, key):
    return np.array([d["models"][m]["windows"][w][key] for w in wins], float)

for m in d["models"]:
    e, n = arr(m, "errors"), arr(m, "ref_words")
    boots = e[idx].sum(1) / n[idx].sum(1)
    lo, hi = np.quantile(boots, [0.025, 0.975])
    per_lecture = {}
    for lec in sorted({w.split("_")[0] for w in wins}):
        sel = [i for i, w in enumerate(wins) if w.startswith(lec)]
        per_lecture[lec] = float(e[sel].sum() / n[sel].sum())
    out["models"][m] = {"pooled_wer": float(e.sum() / n.sum()), "ci95_window_bootstrap": [float(lo), float(hi)],
                        "per_lecture": per_lecture, "per_window": dict(zip(wins, (e / n).round(4).tolist())),
                        "criterion": "WER <= 10% and upper CI95 <= 12%",
                        "verdict_window_ci": "met" if (e.sum() / n.sum() <= 0.10 and hi <= 0.12) else "not_met"}

for a, b in [("large-v3", "medium"), ("large-v3", "small"), ("medium", "small")]:
    ea, eb, n = arr(a, "errors"), arr(b, "errors"), arr(a, "ref_words")
    diff = (ea[idx].sum(1) - eb[idx].sum(1)) / n[idx].sum(1)
    lo, hi = np.quantile(diff, [0.025, 0.975])
    out["paired"][f"{a} - {b}"] = {"diff": float((ea.sum() - eb.sum()) / n.sum()), "ci95": [float(lo), float(hi)],
                                   "significant": bool(lo > 0 or hi < 0)}
print(json.dumps(out, ensure_ascii=False, indent=1))

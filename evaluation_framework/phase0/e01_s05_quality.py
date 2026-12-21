"""E0.1 (S05 track B) — lecture-cluster 95% CIs for the existing quality.json counts.
Input: S05_work/repo/evaluation/quality.json (13 videos x 8 units). Counts only; nothing re-rated.
Resampling unit: video. Differences are paired within video (same units judged for each system)."""
import json, sys
import numpy as np
d = json.load(open(sys.argv[1], encoding="utf-8"))
pv = d["per_video"]; vids = sorted(pv); n_per = d["units"] / d["video_count"]
rng = np.random.default_rng(20261220); idx = rng.integers(0, len(vids), size=(10000, len(vids)))
out = {"source": sys.argv[1], "videos": len(vids), "units": d["units"], "rates": {}, "diffs": {}}
def ci(num, den):
    b = num[idx].sum(1) / den[idx].sum(1); lo, hi = np.quantile(b, [0.025, 0.975])
    return {"estimate": float(num.sum() / den.sum()), "lo": float(lo), "hi": float(hi)}
den = np.full(len(vids), n_per)
for sysn in ("direct", "bank", "original"):
    for m in ("meaning", "fluency", "both"):
        out["rates"][f"{sysn}.{m}"] = ci(np.array([pv[v][sysn][m] for v in vids], float), den)
for a, b in (("direct", "original"), ("bank", "original"), ("direct", "bank")):
    for m in ("meaning", "both"):
        out["diffs"][f"{a}-{b}.{m}"] = ci(np.array([pv[v][a][m] - pv[v][b][m] for v in vids], float), den)
print(json.dumps(out, ensure_ascii=False, indent=1))

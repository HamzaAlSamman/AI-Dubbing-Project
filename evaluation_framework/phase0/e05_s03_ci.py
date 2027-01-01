"""E0.5 — S03 (HT-Demucs) re-analysis with 95% CIs, from the existing run file only.

Input : evaluation/S03/runs/baseline_htdemucs_v1/results.json  (on the owner's PC)
Output: JSON to stdout. No audio is re-processed.

Unit of resampling = source video (EDUxxx), because the clips c1..c3 of one video
share speaker and recording conditions.
"""
import json, sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from eval_framework.stats import cluster_bootstrap_ci, wilson_ci

d = json.load(open(sys.argv[1], encoding="utf-8"))
cases = d["cases"]
video = lambda c: c["clip"].split("_")[0]
out = {"source": sys.argv[1], "settings": d.get("settings"), "conditions": {}}

def median_cluster_ci(vals, clus, b=10000, seed=20261220):
    keys = sorted(set(clus)); g = {k: [v for v, c in zip(vals, clus) if c == k] for k in keys}
    r = np.random.default_rng(seed); est = float(np.median(vals)); boots = []
    for _ in range(b):
        pick = r.integers(0, len(keys), len(keys))
        boots.append(np.median(np.concatenate([g[keys[i]] for i in pick])))
    lo, hi = np.quantile(boots, [0.025, 0.975])
    return {"estimate": est, "lo": float(lo), "hi": float(hi)}

for cond in [("music", 0), ("music", 10), ("pink", 0), ("pink", 10)]:
    cs = [c for c in cases if c["bg"] == cond[0] and c["snr_db"] == cond[1]]
    v = [c["si_sdri"] for c in cs]; cl = [video(c) for c in cs]
    out["conditions"][f"{cond[0]}_{cond[1]}dB"] = {
        "n_clips": len(cs), "n_videos": len(set(cl)),
        "si_sdri_mean": cluster_bootstrap_ci(v, cl),
        "si_sdri_median": median_cluster_ci(v, cl),
        "negative_clips": [c["id"] for c in cs if c["si_sdri"] <= 0],
        "criterion_si_sdri_gt_0": None}
    m = out["conditions"][f"{cond[0]}_{cond[1]}dB"]
    m["criterion_si_sdri_gt_0"] = "met" if m["si_sdri_mean"]["lo"] > 0 else "not_met"

# leakage on clean speech (condition 'none'): energy of speech found in no_vocals stem
cs = [c for c in cases if c["bg"] == "none"]
leak = [c["speech_energy_in_no_vocals_db"] for c in cs]
ok = sum(x <= -20 for x in leak)
out["leakage_clean_speech"] = {
    "n_clips": len(cs), "median_db": float(np.median(leak)), "max_db": float(max(leak)),
    "share_le_-20dB": wilson_ci(ok, len(cs)),
    "clips_above_-20dB": {c["id"]: round(c["speech_energy_in_no_vocals_db"], 1) for c in cs if c["speech_energy_in_no_vocals_db"] > -20},
    "criterion": ">= 95% of clips <= -20 dB",
    "verdict": "met" if ok / len(cs) >= 0.95 else "not_met"}

# real clips: words Whisper still recognises in the no_vocals stem (audible English proxy)
cs = [c for c in cases if c["kind"] == "real"]
w = [c["words_recognised_in_no_vocals"] for c in cs]
out["real_words_in_no_vocals"] = {"n_clips": len(cs), "clips_with_words": sum(x > 0 for x in w),
                                  "share_clips_with_words": wilson_ci(sum(x > 0 for x in w), len(cs)),
                                  "max_words": max(w),
                                  "by_clip": {c["id"]: c["words_recognised_in_no_vocals"] for c in cs if c["words_recognised_in_no_vocals"] > 0}}
print(json.dumps(out, ensure_ascii=False, indent=1))

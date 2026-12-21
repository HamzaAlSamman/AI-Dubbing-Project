"""E0.3 — Simulated isochrony (speech-overlap IoU, Brannon et al. 2023) for L9_dub_spoken.

Inputs : the L9 *.dub_spoken.ar.srt files (S05_work/repo/evaluation/s05/llm_runs/L9_{dev,test}/).
Model  : source speech = the cue span [start, end] (subtitle timing, NOT voice activity);
         Arabic duration = Arabic letters / rate (same assumption as S07 baseline_timing_sim_v1);
         placement = no-cut policy (eval_framework.sync_metrics.simulate_timeline),
         no slow-down of short units (so IoU is a lower bound for policies that stretch).
This is a SIMULATION: no audio is generated. It reports per-lecture IoU and a lecture-level CI.
"""
import json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from eval_framework.sync_metrics import Unit, simulate_timeline, intervals_overlap_fraction
from eval_framework.text_metrics import arabic_letters_only
from eval_framework.stats import cluster_bootstrap_ci

TS = re.compile(r"(\d+):(\d+):(\d+)[,.](\d+)\s*-->\s*(\d+):(\d+):(\d+)[,.](\d+)")

def read_srt(p):
    cues = []
    for block in re.split(r"\n\s*\n", open(p, encoding="utf-8-sig").read().strip()):
        lines = block.strip().splitlines()
        for i, l in enumerate(lines):
            m = TS.search(l)
            if m:
                g = list(map(int, m.groups()))
                s = g[0]*3600 + g[1]*60 + g[2] + g[3]/1000; e = g[4]*3600 + g[5]*60 + g[6] + g[7]/1000
                cues.append((s, e, " ".join(lines[i+1:])))
                break
    return cues

def main(paths, rate, gap=0.10):
    per_unit, clusters, lectures = [], [], {}
    for p in paths:
        name = os.path.basename(p).split(".")[0]
        cues = read_srt(p)
        units = [Unit(f"{name}#{i}", s, e, len(arabic_letters_only(t)) / rate) for i, (s, e, t) in enumerate(cues)]
        sim = simulate_timeline(units, gap=gap)
        ious = [intervals_overlap_fraction([(u.start, u.end)], [(r["placed_start"], r["placed_end"])])
                for u, r in zip(units, sim["units"])]
        lec_iou = intervals_overlap_fraction([(u.start, u.end) for u in units],
                                             [(r["placed_start"], r["placed_end"]) for r in sim["units"]])
        lectures[name] = {"cues": len(units), "unit_iou_mean": float(np.mean(ious)),
                          "unit_iou_median": float(np.median(ious)), "share_iou_zero": float(np.mean(np.array(ious) == 0)),
                          "lecture_iou": lec_iou, "share_fit": sim["share_fit"], "share_speedup": sim["share_speedup"],
                          "share_overflow": sim["share_overflow"], "delay_max_s": sim["delay_max_s"]}
        per_unit += ious; clusters += [name] * len(ious)
    split = lambda pref: [i for i, c in enumerate(clusters) if c.startswith(pref)]
    res = {"rate_letters_per_s": rate, "gap_guard_s": gap, "lectures": lectures, "note": __doc__.strip().splitlines()[0]}
    for pref in ("dev", "test"):
        idx = split(pref)
        if idx:
            res[f"{pref}_unit_iou_mean"] = cluster_bootstrap_ci([per_unit[i] for i in idx], [clusters[i] for i in idx])
            res[f"{pref}_unit_iou_median"] = float(np.median([per_unit[i] for i in idx]))
            res[f"{pref}_share_fit"] = float(np.average([lectures[c]["share_fit"] for c in lectures if c.startswith(pref)],
                                                        weights=[lectures[c]["cues"] for c in lectures if c.startswith(pref)]))
    res["reference_human_dubs_brannon2023"] = {"mean": 0.658, "median": 0.731, "share_zero": 0.043}
    return res

if __name__ == "__main__":
    rate, gap = float(sys.argv[1]), float(sys.argv[2]); print(json.dumps(main(sys.argv[3:], rate, gap), ensure_ascii=False, indent=1))

"""analyze.py items.json khaled.csv scores_silma.json scores_habibi.json > summary.json
Paired comparison, lecture-cluster bootstrap (5 clusters, so intervals are rough). Lost words use score.lost for all arms."""
import csv, json, sys, re, ast, os, numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from eval_framework.text_metrics import norm_ar
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "score.py")).read()
exec(src[src.index("def lost("):src.index("for x in items:")])
items = {f"{x['lecture']}_{x['id']}": x for x in json.load(open(sys.argv[1], encoding="utf-8"))}
K = {}
for r in csv.DictReader(open(sys.argv[2], encoding="utf-8-sig"), delimiter=";"):
    k = f"{r['lecture']}_{r['cue']}"; x = items[k]; d = float(r["duration_s"]); a, b = float(r["lead_silence_s"]), float(r["trail_silence_s"])
    K[k] = dict(cer=float(r["cer"]), dur=d, speech=d - a - b, lead=a, silent=float(r["rms_dbfs"]) < -60, lost=lost(x["text"], r["whisper_text"]))
arms = {"khaled_habibi_gpu": K, "asc_silma_cpu": json.load(open(sys.argv[3])), "asc_habibi_cpu": json.load(open(sys.argv[4]))}
rng = np.random.default_rng(0)
def ci(v):
    L = list(v); B = [np.mean(np.concatenate([v[l] for l in rng.choice(L, len(L))])) for _ in range(5000)]
    return [round(float(np.mean(np.concatenate(list(v.values()))) * 100), 1)] + [round(float(q) * 100, 1) for q in np.percentile(B, [2.5, 97.5])]
def by(keys, f):
    d = {}
    for k in keys: d.setdefault(items[k]["lecture"], []).append(f(k))
    return {l: np.array(v, float) for l, v in d.items()}
out = {}
for g in ("main", "short"):
    ks = [k for k in items if items[k]["group"] == g]
    for a, S in arms.items():
        n = sum(items[k]["letters"] for k in ks)
        # fits: speech/1.25 inside the subtitle slot minus the 0.10 s guard. Slot only, not the gap to the next cue: comparable across arms, not the S07 number.
        fit = lambda f: round(100 * np.mean([S[k][f] / 1.25 > items[k]["slot_ms"] / 1000 - .10 for k in ks]), 1)
        out[f"{g}/{a}"] = dict(n=len(ks), cer=ci(by(ks, lambda k: S[k]["cer"])), clips_lost=sum(bool(S[k]["lost"]) for k in ks), words_lost=sum(len(S[k]["lost"]) for k in ks),
            silent=sum(bool(S[k]["silent"]) for k in ks), letters_per_s_speech=round(n / sum(S[k]["speech"] for k in ks), 2), letters_per_s_file=round(n / sum(S[k]["dur"] for k in ks), 2),
            lead_median=round(float(np.median([S[k]["lead"] or 0 for k in ks])), 2), over_slot_x125_file=fit("dur"), over_slot_x125_speech=fit("speech"))
    for a, b in (("asc_silma_cpu", "asc_habibi_cpu"), ("asc_silma_cpu", "khaled_habibi_gpu"), ("asc_habibi_cpu", "khaled_habibi_gpu")):
        out[f"{g}/diff {a} - {b}"] = ci(by(ks, lambda k: arms[a][k]["cer"] - arms[b][k]["cer"]))
json.dump(out, sys.stdout, ensure_ascii=False, indent=1)

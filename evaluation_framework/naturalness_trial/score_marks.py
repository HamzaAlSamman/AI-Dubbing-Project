"""score_marks.py mk_all.json clips_dir whisper_scores.json out.json : adds wav2vec2, then the paired target-word comparison.
Target word is right when it is written exactly (after norm_ar) at its place in the word alignment of the transcript."""
import sys, json, os, re, math, collections, random
import numpy as np, soundfile as sf
sys.path.insert(0, "/home/user/AI-Dubbing-Project/evaluation_framework")
from eval_framework.text_metrics import norm_ar, item_error_rates
items, d, wh, out = sys.argv[1:5]; items = json.load(open(items)); W = json.load(open(wh)); V = json.load(open(out + ".w2v")) if os.path.exists(out + ".w2v") else {}
key = lambda x: f"{x['lecture']}_{x['id']}"
if any(key(x) not in V for x in items):
    import torch, torchaudio
    from transformers import Wav2Vec2ForCTC, Wav2Vec2Processor
    M = "jonatasgrosman/wav2vec2-large-xlsr-53-arabic"; P = Wav2Vec2Processor.from_pretrained(M); m = Wav2Vec2ForCTC.from_pretrained(M).eval()
    for x in items:
        if key(x) in V: continue
        a, sr = sf.read(f"{d}/{key(x)}.wav", dtype="float32"); a = torchaudio.functional.resample(torch.tensor(a), sr, 16000).numpy()
        with torch.no_grad(): l = m(**P(a, sampling_rate=16000, return_tensors="pt")).logits
        V[key(x)] = P.batch_decode(l.argmax(-1))[0]; json.dump(V, open(out + ".w2v", "w"), ensure_ascii=False)
def right(ref, hyp):
    """Per reference token: aligned hypothesis word is identical (minimum word edits)."""
    r = [norm_ar(w) for w in ref.split()]; h = norm_ar(hyp).split(); n, k = len(r), len(h)
    D = [[i + j if not i * j else 0 for j in range(k + 1)] for i in range(n + 1)]
    for i in range(1, n + 1):
        for j in range(1, k + 1): D[i][j] = min(D[i-1][j-1] + (r[i-1] != h[j-1]), D[i-1][j] + 1, D[i][j-1] + 1)
    ok = [False] * n; i, j = n, k
    while i and j:
        if D[i][j] == D[i-1][j-1] + (r[i-1] != h[j-1]): ok[i-1] = r[i-1] == h[j-1]; i, j = i-1, j-1
        elif D[i][j] == D[i-1][j] + 1: i -= 1
        else: j -= 1
    return ok
T = collections.defaultdict(dict)
for x in items:
    for n, h in (("whisper", W[key(x)]["hyp"]), ("wav2vec2", V[key(x)])):
        ok = right(x["text"], h); t = x["target_idx"]
        T[(n, x["lecture"], x["id"].split("_", 1)[1])][x["arm"]] = (sum(ok[i] for i in t), len(t), sum(ok) - sum(ok[i] for i in t), len(ok) - len(t), item_error_rates([x["text"]], [h])[0])
R = {}; random.seed(0)
for n in ("whisper", "wav2vec2"):
    rows = {k[1:]: v for k, v in T.items() if k[0] == n}
    for a in ("marks", "plain", "marksdur"):
        s = [v[a] for v in rows.values()]
        R[f"{n}/{a}"] = dict(target=f"{sum(q[0] for q in s)}/{sum(q[1] for q in s)}", other=f"{sum(q[2] for q in s)}/{sum(q[3] for q in s)}", cer=round(100 * float(np.mean([q[4] for q in s])), 2))
    cues = sorted({(l, i.split("_")[0]) for l, i in rows})   # resample cues; both seeds of a cue stay together
    for a in ("plain", "marksdur"):
        for lab, f in (("target_pts", lambda v: (v[a][0] - v["marks"][0], v["marks"][1])), ("cer_pts", lambda v: (v[a][4] - v["marks"][4], 1))):
            g = {c: [f(v) for k, v in rows.items() if (k[0], k[1].split("_")[0]) == c] for c in cues}
            st = lambda S: 100 * sum(p for c in S for p, _ in g[c]) / sum(q for c in S for _, q in g[c])
            b = sorted(st(random.choices(cues, k=len(cues))) for _ in range(5000))
            R[f"{n}/{a}-marks/{lab}"] = [round(st(cues), 2), round(b[125], 2), round(b[4874], 2)]
json.dump(R, open(out, "w"), indent=1); print(json.dumps(R, indent=1))

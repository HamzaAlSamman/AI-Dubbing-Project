"""score.py items.json out_dir scores.json threads : ASR CER, lost words, edge silence, pace. Resumable."""
import json, sys, os, re, math, numpy as np, soundfile as sf
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from eval_framework.text_metrics import norm_ar, item_error_rates
from faster_whisper import WhisperModel
items, d, out, th = sys.argv[1:5]
items = json.load(open(items, encoding="utf-8")); res = json.load(open(out)) if os.path.exists(out) else {}
m = WhisperModel("large-v3", device="cpu", compute_type="int8", cpu_threads=int(th))
def lost(ref, hyp):
    """Same definition as Part A for khaled v2: a word is missing when >= 75% of its letters are deleted with no substitute
    in the letter alignment (minimum edits, spaces removed)."""
    ws = norm_ar(ref).split(); r = "".join(ws); h = norm_ar(hyp, keep_spaces=False); n, k = len(r), len(h)
    D = [[i + j if not i * j else 0 for j in range(k + 1)] for i in range(n + 1)]
    for i in range(1, n + 1):
        for j in range(1, k + 1): D[i][j] = min(D[i-1][j-1] + (r[i-1] != h[j-1]), D[i-1][j] + 1, D[i][j-1] + 1)
    dele = [False] * n; i, j = n, k
    while i or j:
        if i and j and D[i][j] == D[i-1][j-1] + (r[i-1] != h[j-1]): i, j = i-1, j-1
        elif i and D[i][j] == D[i-1][j] + 1: i -= 1; dele[i] = True
        else: j -= 1
    out, q = [], 0
    for w in ws:
        if sum(dele[q:q+len(w)]) >= .75 * len(w): out.append(w)
        q += len(w)
    return out
for x in items:
    k = f"{x['lecture']}_{x['id']}"
    if k in res or not os.path.exists(f"{d}/{k}.wav"): continue
    a, sr = sf.read(f"{d}/{k}.wav"); a = np.nan_to_num(a); f = sr // 100
    db = np.array([20 * math.log10(math.sqrt((a[i:i+f] ** 2).mean()) + 1e-9) for i in range(0, len(a) - f, f)])
    v = np.where(db > -50)[0]; rms = 20 * math.log10(math.sqrt((a ** 2).mean()) + 1e-9)
    s, _ = m.transcribe(f"{d}/{k}.wav", language="ar", beam_size=5, vad_filter=True, condition_on_previous_text=False)
    h = " ".join(q.text.strip() for q in s); sp = (v[-1] - v[0] + 1) / 100 if len(v) else 0
    res[k] = dict(group=x["group"], letters=x["letters"], slot=x["slot_ms"] / 1000, dur=len(a) / sr, speech=sp, lead=v[0] / 100 if len(v) else None,
                  rms=rms, silent=rms < -60, cer=item_error_rates([x["text"]], [h])[0], hyp=h, lost=lost(x["text"], h))
    json.dump(res, open(out, "w"), ensure_ascii=False, indent=1)
print("ALLDONE", len(res))

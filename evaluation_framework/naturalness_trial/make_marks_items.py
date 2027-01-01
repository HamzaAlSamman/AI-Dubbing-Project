"""make_marks_items.py <test_v1 spoken srt dir> <out dir>: calibration cues holding a fatha/damma/kasra/sukun.
Arm "marks" = text as is; arm "plain" = those four marks removed. Both prepared like khaled's driver (tanween, shadda removed; Latin comma)."""
import sys, re, glob, json, os
src, out = sys.argv[1:3]; H = re.compile("[\u064e\u064f\u0650\u0652]"); CAL = ("PHY02", "MAT06", "CS03", "CHE02", "ENG01")
prep = lambda t: re.sub("[\u064b\u064c\u064d\u0651]", "", t).replace("\u060c", ",")
A, B = [], []
for f in sorted(glob.glob(src + "/*.dub_spoken.ar.srt")):
    k = os.path.basename(f).split(".")[0]
    if k not in CAL: continue
    for b in re.split(r"\n\s*\n", open(f, encoding="utf-8-sig").read().strip()):
        L = b.split("\n"); t = " ".join(L[2:])
        if not H.search(t): continue
        for s in (0, 1):
            x = {"lecture": k, "id": f"{L[0]}_s{s}", "seed": s, "group": "main", "letters": len(re.findall("[\u0621-\u064a]", t)),
                 "slot_ms": 0, "target_idx": [i for i, w in enumerate(t.split()) if H.search(w)]}
            A.append({**x, "text": prep(t)}); B.append({**x, "text": H.sub("", prep(t))})
order = lambda v: sorted(v, key=lambda x: x["seed"])
json.dump(order(A), open(out + "/marks.json", "w"), ensure_ascii=False); json.dump(order(B), open(out + "/plain.json", "w"), ensure_ascii=False)
print(len(A), len(B), sum(len(x["target_idx"]) for x in A) // 2, "target words")

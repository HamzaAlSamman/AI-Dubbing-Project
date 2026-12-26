"""text_checks.py loops|numbers rows.csv out.csv   (UTF-8 CSV with columns id,ref,hyp)
loops  : S04 hallucination loops. Loop = a 1-10 word pattern repeated back to back >= 4 times and covering >= 8 words in hyp,
         when the longest such run of the same pattern in ref is < 4. Also reports the longest run of inserted words (>= 10 = flagged).
numbers: S06 number reading. Numbers (words or digits) are parsed to values on both sides and compared as multisets.
         A mismatch is a CANDIDATE for listening, not a confirmed mispronunciation: Whisper can be the one that is wrong."""
import csv, re, sys, os
from collections import Counter
from difflib import SequenceMatcher
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from eval_framework.text_metrics import norm_ar, norm_en

def runs(w):
    best = {}
    for n in range(1, 11):
        i = 0
        while i + n <= len(w):
            k = 1
            while w[i+k*n:i+(k+1)*n] == w[i:i+n]: k += 1
            if k > 1: best[tuple(w[i:i+n])] = max(k, best.get(tuple(w[i:i+n]), 1))
            i += (k - 1) * n + 1
    return best

def loops(ref, hyp):
    r, h = norm_en(ref).split(), norm_en(hyp).split(); R = runs(r)
    L = [(" ".join(p), k) for p, k in runs(h).items() if k >= 4 and k * len(p) >= 8 and R.get(p, 1) < 4]
    ins = max([j2 - j1 - (i2 - i1) for t, i1, i2, j1, j2 in SequenceMatcher(None, r, h, False).get_opcodes() if t in ("insert", "replace")] + [0])
    return dict(loops=len(L), pattern=max(L, key=lambda x: x[1] * len(x[0].split()))[0] if L else "", longest_insertion=ins, flagged=int(bool(L) or ins >= 10))

U = {"صفر":0,"واحد":1,"واحده":1,"احد":1,"احدي":1,"اثنان":2,"اثنين":2,"اثنتان":2,"اثنتين":2,"اثنا":2,"اثني":2,"اثنتا":2,"اثنتي":2}
for i, s in enumerate("ثلاث اربع خمس ست سبع ثمان تسع عشر".split(), 3): U[s] = i; U[s + "ه"] = i
U.update({"ثماني":8, "ثمانيه":8})
for i, s in enumerate("عشر ثلاث اربع خمس ست سبع ثمان تسع".split(), 2): U[s + "ون"] = U[s + "ين"] = i * 10
H = {"مئه":100,"مايه":100,"ميه":100,"مئتان":200,"مئتين":200,"ميتان":200,"ميتين":200}
for i, s in enumerate("ثلاث اربع خمس ست سبع ثمان تسع".split(), 3):
    for t in ("ميه", "مايه", "مئه"): H[s + t] = i * 100
M = {"الف":1000,"الاف":1000,"الفا":1000,"الفان":2000,"الفين":2000,"مليون":10**6,"ملايين":10**6,"مليار":10**9}
def values(text):
    out, tot, cur, on = [], 0, 0, False
    def flush():
        nonlocal tot, cur, on
        if on: out.append(tot + cur)
        tot, cur, on = 0, 0, False
    prev = None
    for w in norm_ar(re.sub(r"(?<=\d)[,٬](?=\d{3})", "", text)).split():
        if w.isdigit(): flush(); out.append(int(w)); prev = None; continue
        joined = w.startswith("و") and w not in U and len(w) > 2; b = w[1:] if joined else w
        if b in U:
            v = U[b]; teen = v == 10 and on and 0 < cur % 100 < 10 and not joined
            if on and not joined and not teen: flush()
            cur += v; on = True
        elif b in H:
            v = H[b]; cur = cur * 100 if v == 100 and 2 < cur < 10 and not joined else cur + v; on = True
        elif b in M:
            v = M[b]
            if not joined and on: tot += (cur or 1) * v; cur = 0
            else: tot += v
            on = True
        else: flush()
    flush(); return out

def numbers(ref, hyp):
    a, b = Counter(values(ref)), Counter(values(hyp))
    return dict(ref_values=sum(a.values()), missing=" ".join(map(str, (a - b).elements())), extra=" ".join(map(str, (b - a).elements())), flagged=int(bool(a - b)))

if __name__ == "__main__":
    fn = {"loops": loops, "numbers": numbers}[sys.argv[1]]
    rows = [dict(id=x["id"], **fn(x["ref"], x["hyp"])) for x in csv.DictReader(open(sys.argv[2], encoding="utf-8-sig"))]
    with open(sys.argv[3], "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, rows[0]); w.writeheader(); w.writerows(rows)
    print("rows", len(rows), "flagged", sum(r["flagged"] for r in rows), "with numbers", sum(bool(r.get("ref_values")) for r in rows))

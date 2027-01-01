"""needed_marks.py in.json out.json : keep a written vowel mark only where a reader without it would read the word differently.
Rule (automatic, no hand editing): remove fatha/damma/kasra/sukun from the whole sentence, let a context-free-trained MLE
disambiguator (CAMeL Tools, calima-msa-r13) choose the most likely reading of every bare word, and compare that reading with the
written marks letter by letter. Agreement or a bare case ending -> the marks are redundant and dropped. Disagreement -> kept.
Input/output: list of {"text": str, ...}; adds "text_needed", "text_plain", "decisions"."""
import sys, json, re
from camel_tools.disambig.mle import MLEDisambiguator
from camel_tools.tokenizers.word import simple_word_tokenize
H = "\u064e\u064f\u0650\u0652"; ALL = H + "\u064b\u064c\u064d\u0651\u0670"
D = MLEDisambiguator.pretrained("calima-msa-r13")
bare = lambda w: re.sub(f"[{ALL}]", "", w)
fold = lambda s: re.sub("[\u0671\u0623\u0625\u0622]", "\u0627", s)
def marks(w):
    """[(letter, vowel mark or '')] ; shadda and tanween ignored."""
    o = []
    for c in w:
        if c in H and o: o[-1][1] = c
        elif c not in ALL and c != "\u0640": o.append([c, ""])
    return o
def decide(tok, a):
    """tok: marked token, a: analysis dict or None -> (keep, reason)"""
    if a is None: return True, "no analysis"
    m, p = marks(tok), marks(a["diac"])
    if fold("".join(x[0] for x in m)) != fold("".join(x[0] for x in p)): return True, "letters differ"
    diff = [i for i, (x, y) in enumerate(zip(m, p)) if x[1] and y[1] != x[1]]
    if diff == [len(m) - 1] and a.get("cas", "na") not in ("na", None): return False, "case ending only"
    return bool(diff), "differs from default reading" if diff else "same as default reading"
def run(t):
    toks = t.split(); out, dec = list(toks), []
    flat, own = [], []
    for i, w in enumerate(toks):
        for q in simple_word_tokenize(bare(w)): flat.append(q); own.append(i)
    dis = D.disambiguate(flat)
    for i, w in enumerate(toks):
        if not re.search(f"[{H}]", w): continue
        ar = [k for k, o in enumerate(own) if o == i and re.search("[\u0621-\u064a]", flat[k])]
        a = dis[ar[0]].analyses[0].analysis if len(ar) == 1 and dis[ar[0]].analyses else None
        core = re.sub(f"[^\u0621-\u0652]", "", w)
        k, why = decide(core, a)
        if not k: out[i] = re.sub(f"[{H}]", "", w)
        dec.append(dict(i=i, word=w, default=a and a["diac"], keep=k, why=why))
    return " ".join(out), dec
if __name__ == "__main__":
    J = json.load(open(sys.argv[1], encoding="utf-8"))
    for x in J:
        x["text_plain"] = re.sub(f"[{H}]", "", x["text"]); x["text_needed"], x["decisions"] = run(x["text"])
    json.dump(J, open(sys.argv[2], "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    T = [d for x in J for d in x["decisions"]]; print(len(J), "texts", len(T), "marked words", sum(d["keep"] for d in T), "kept")

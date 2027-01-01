"""Inner (non-final) short vowels heard by wav2vec2-large-xlsr-53-arabic vs a vocalised reference.
Same rule as voice_candidates/scripts/marks.py: last letter left out, a word counts only if recognised with the same letters and at least one mark."""
import re,difflib
MK="\u064b-\u0652"
def sp(w):
    w=re.sub("[^\u0621-\u0652]","",w);w=re.sub("^(و|ف|ب|)([َِ]?)الْ",r"\1\2ال",w);o=[]
    for c in w:
        if re.match(f"[{MK}]",c):
            if o:o[-1][1]+=c
        else:o.append([c,""])
    n=str.maketrans("أإآىةظس","ااايهضص")
    return [(c.translate(n),"".join(m for m in ms if m in "\u064e\u064f\u0650")) for c,ms in o]
def judge(ref,hyp):
    rw=[sp(w) for w in ref.split() if sp(w)];hw=[sp(w) for w in hyp.split() if sp(w)]
    L=lambda w:"".join(c for c,_ in w);ok=[];bad=[]
    for a,i,j,k,l in difflib.SequenceMatcher(None,[L(w) for w in rw],[L(w) for w in hw],False).get_opcodes():
        if a!="equal":continue
        for p,q in zip(rw[i:j],hw[k:l]):
            if not any(m for _,m in q[:-1]):continue
            d=any((h or m) and h and h!=m for (c,m),(_,h) in zip(p[:-1],q[:-1]) if not(c in "اويى" or c=="ل"))
            (bad if d else ok).append("".join(c+m for c,m in q))
    return ok,bad

"""Text-side metrics: ASR error rates, Arabic normalisation, scientific-fact preservation
(numbers, signs/negation, units, terminology), length compliance and TTS-readiness.

The Arabic normalisation is the one already used by the project's S06 evaluator
(`norm_ar`: alef/yaa/taa-marbuta folding, diacritics and tatweel removed) so numbers stay
comparable with the measured results reported in EVALUATION_MATRIX.md.
"""
from __future__ import annotations

import re
import unicodedata
from typing import Iterable, Sequence

_DIAC = re.compile("[\u0610-\u061a\u064b-\u065f\u0670\u06d6-\u06ed\u0640]")
_AR_LETTERS = re.compile("[\u0621-\u064a]")
_PUNCT = re.compile(r"[^\w\s]", re.UNICODE)
_AR_INDIC = str.maketrans("٠١٢٣٤٥٦٧٨٩۰۱۲۳۴۵۶۷۸۹", "01234567890123456789")


def norm_ar(text: str, keep_spaces: bool = True) -> str:
    """Normalise Arabic for CER/WER: NFKC, drop diacritics/tatweel, fold أإآٱ->ا, ى->ي,
    ة->ه, ؤ->و, ئ->ي, Arabic-Indic digits -> ASCII, strip punctuation."""
    t = unicodedata.normalize("NFKC", text or "")
    t = _DIAC.sub("", t)
    t = re.sub("[أإآٱ]", "ا", t).replace("ى", "ي").replace("ة", "ه").replace("ؤ", "و").replace("ئ", "ي")
    t = t.translate(_AR_INDIC)
    t = _PUNCT.sub(" ", t)
    t = re.sub(r"\s+", " ", t).strip()
    return t if keep_spaces else t.replace(" ", "")


def norm_en(text: str) -> str:
    t = unicodedata.normalize("NFKC", text or "").lower()
    t = _PUNCT.sub(" ", t.replace("'", ""))
    return re.sub(r"\s+", " ", t).strip()


def arabic_letters_only(text: str) -> str:
    return "".join(_AR_LETTERS.findall(norm_ar(text, keep_spaces=False)))


# ------------------------------------------------------------------ edit-distance rates
def _edit_ops(ref: Sequence, hyp: Sequence) -> tuple[int, int, int, int]:
    """Levenshtein alignment counts (S, D, I, N_ref)."""
    n, m = len(ref), len(hyp)
    d = [[0] * (m + 1) for _ in range(n + 1)]
    for i in range(n + 1):
        d[i][0] = i
    for j in range(m + 1):
        d[0][j] = j
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            d[i][j] = min(d[i - 1][j] + 1, d[i][j - 1] + 1, d[i - 1][j - 1] + (ref[i - 1] != hyp[j - 1]))
    i, j, s, de, ins = n, m, 0, 0, 0
    while i > 0 or j > 0:
        if i > 0 and j > 0 and d[i][j] == d[i - 1][j - 1] + (ref[i - 1] != hyp[j - 1]):
            s += ref[i - 1] != hyp[j - 1]; i -= 1; j -= 1
        elif i > 0 and d[i][j] == d[i - 1][j] + 1:
            de += 1; i -= 1
        else:
            ins += 1; j -= 1
    return s, de, ins, n


def error_rate(refs: Iterable[str], hyps: Iterable[str], unit: str = "word", lang: str = "en") -> dict:
    """Corpus-level (pooled) WER or CER = (S + D + I) / N  (Morris et al. 2004 for WER/MER/WIL).

    unit='word' -> WER, unit='char' -> CER on Arabic letters only (spaces removed) for lang='ar'.
    Pooled over items (sum of edits / sum of reference units), which is what the project's
    S04/S06 evaluators report."""
    S = D = I = N = 0
    for r, h in zip(refs, hyps):
        if lang == "ar":
            r, h = norm_ar(r), norm_ar(h)
        else:
            r, h = norm_en(r), norm_en(h)
        if unit == "char":
            rr, hh = list(r.replace(" ", "")), list(h.replace(" ", ""))
        else:
            rr, hh = r.split(), h.split()
        s, d, i, n = _edit_ops(rr, hh)
        S += s; D += d; I += i; N += n
    rate = (S + D + I) / N if N else float("nan")
    return {"rate": rate, "S": S, "D": D, "I": I, "N": N, "unit": unit, "lang": lang}


def item_error_rates(refs: Sequence[str], hyps: Sequence[str], unit="char", lang="ar") -> list[float]:
    """Per-item rates, for bootstrap CIs and paired tests."""
    return [error_rate([r], [h], unit, lang)["rate"] for r, h in zip(refs, hyps)]


# ------------------------------------------------------------------ fact preservation
_NUM = re.compile(r"(?<![\w.])[-−]?\d+(?:[.,]\d+)?(?:\s*[×x]\s*10\s*\^?\s*[-−⁻]?\s*[\d⁰¹²³⁴⁵⁶⁷⁸⁹]+)?")
_SUP = str.maketrans("⁰¹²³⁴⁵⁶⁷⁸⁹⁻", "0123456789-")
EN_NEG = re.compile(r"\b(not|no|never|none|cannot|can't|don't|doesn't|isn't|aren't|won't|without|neither|nor|minus|negative)\b", re.I)
AR_NEG = re.compile(r"(?:^|\s)(لا|لم|لن|ليس|ليست|ليسوا|غير|بدون|دون|ما|سالب|سالبة|ناقص|لست|ولا|فلا|ولم|ولن)(?=\s|$)")


def numbers_in(text: str) -> list[str]:
    """Canonical numeric tokens (Arabic-Indic digits folded, decimal comma->dot, superscripts)."""
    t = (text or "").translate(_AR_INDIC).translate(_SUP).replace("٫", ".").replace("−", "-")
    out = []
    for m in _NUM.finditer(t):
        tok = re.sub(r"\s+", "", m.group(0)).replace(",", ".").replace("x", "×")
        out.append(tok)
    return out


def number_preservation(src: str, hyp: str) -> dict:
    """Multiset recall of the source's numerals in the target (digits form).

    For spoken-form targets (numbers written as Arabic words) pass ``hyp`` through the
    project's `spoken_math` reverse step first, or score on the written (`natural_ar`) text."""
    from collections import Counter
    s, h = Counter(numbers_in(src)), Counter(numbers_in(hyp))
    total = sum(s.values())
    kept = sum(min(c, h[k]) for k, c in s.items())
    return {"source_numbers": total, "preserved": kept,
            "recall": (kept / total) if total else None, "missing": sorted((s - h).elements()),
            "extra": sorted((h - s).elements())}


def negation_consistency(src_en: str, hyp_ar: str) -> dict:
    """Flags a polarity mismatch: negation/sign cue present on one side only.

    This is a *screening* check (high recall, imperfect precision: the project's S05 audit found
    false alarms such as 'nothing' and equation minus signs); flagged items go to MQM review."""
    e = bool(EN_NEG.search(src_en or "")); a = bool(AR_NEG.search(" " + (hyp_ar or "") + " "))
    return {"en_negation": e, "ar_negation": a, "mismatch": e != a}


def terminology_accuracy(records: Iterable[dict]) -> dict:
    """Term accuracy against a glossary of acceptable MSA variants (S05 `term_quality.json`).

    record = {'term': 'conjugate base', 'acceptable': ['القاعدة المرافقة', ...], 'hyp': '...'}.
    A hit = any acceptable variant appears (after norm_ar) in the hypothesis."""
    n = hit = 0; misses = []
    for r in records:
        n += 1
        h = norm_ar(r["hyp"])
        ok = any(norm_ar(v) and norm_ar(v) in h for v in r["acceptable"])
        hit += ok
        if not ok:
            misses.append(r.get("term"))
    return {"n": n, "correct": hit, "accuracy": hit / n if n else None, "misses": misses}


# ------------------------------------------------------------------ length & TTS readiness
def length_ratio(src: str, hyp: str, unit: str = "char") -> float:
    if unit == "char":
        a = len(re.sub(r"\s", "", src or "")); b = len(re.sub(r"\s", "", hyp or ""))
    else:
        a = len((src or "").split()); b = len((hyp or "").split())
    return b / a if a else float("nan")


def length_compliance(pairs: Iterable[tuple[str, str]], tol: float = 0.10, unit: str = "char") -> dict:
    """LC@tol: share of outputs whose length is within +-tol of the reference length
    (IWSLT 2022 isometric SLT task definition, ±10% characters). Used on WMT24++ with the
    human translation as length reference (project result LC10)."""
    r = [length_ratio(s, h, unit) for s, h in pairs]
    ok = [abs(x - 1) <= tol for x in r if x == x]
    return {"n": len(ok), "lc": sum(ok) / len(ok) if ok else None, "tol": tol}


def tts_readiness(text_ar: str) -> dict:
    """The spoken script must contain no Latin letters and no digits (S05 recheck rule)."""
    latin = re.findall(r"[A-Za-z]", text_ar or ""); digits = re.findall(r"[0-9٠-٩]", text_ar or "")
    return {"latin": len(latin), "digits": len(digits), "ready": not latin and not digits}


# ------------------------------------------------------------------ reference-based MT metrics
def sacrebleu_scores(hyps: Sequence[str], refs: Sequence[str]) -> dict:
    """BLEU and chrF++ with sacreBLEU signatures (Post 2018). Arabic: default 13a tokenizer
    (same as the project's WMT24++ run, sacrebleu 2.6.0)."""
    import sacrebleu
    from sacrebleu.metrics import BLEU, CHRF
    b, c = BLEU(), CHRF(word_order=2)
    bs = b.corpus_score(list(hyps), [list(refs)]); cs = c.corpus_score(list(hyps), [list(refs)])
    return {"bleu": bs.score, "chrf_pp": cs.score, "bleu_signature": str(b.get_signature()),
            "chrf_signature": str(c.get_signature()), "sacrebleu": sacrebleu.__version__}

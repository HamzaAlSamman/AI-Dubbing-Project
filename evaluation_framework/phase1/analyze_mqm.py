"""Analysis of the blind MQM study, exactly as pre-registered in
human_eval/PREREGISTRATION_MQM_UNSEEN_v1.md §5. Written and tested on synthetic ratings
(--simulate) BEFORE any real rating file is opened.

Usage
  python phase1/analyze_mqm.py --key PACK/ANSWER_KEY_do_not_send.csv --ratings R1.xlsx R2.xlsx [--margin 0.5]
  python phase1/analyze_mqm.py --key ... --simulate PACK/MQM_pack.xlsx --out SIM_DIR   # make fake raters
"""
from __future__ import annotations

import argparse, csv, json, sys
from collections import defaultdict
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from eval_framework import stats  # noqa: E402
from eval_framework.human_eval import MQM_WEIGHTS  # noqa: E402

SEV = {"حرج": "critical", "كبير": "major", "صغير": "minor"}
SEV_RANK = {None: 0, "minor": 1, "major": 2, "critical": 3}
PUNCT = "طلاقة: إملاء/ترقيم"
SHEET = "التقييم"


def read_key(p):
    with open(p, encoding="utf-8") as f:
        return {r["item"]: r for r in csv.DictReader(f) if r["sheet"] == SHEET}


def read_rater(p):
    """-> {(item, label): {'penalty', 'maxsev', 'critical'}}, {item: preference label or None}, n_blank"""
    import openpyxl
    ws = openpyxl.load_workbook(p, read_only=True)[SHEET]
    rows = list(ws.iter_rows(values_only=True)); hdr = rows[0]
    out, pref = {}, {}
    for r in rows[1:]:
        if not r or not r[0]:
            continue
        item, lab = r[0], str(r[5])
        labels = ["1", "2"] if "متطابقتان" in lab else [lab]
        pen, mx = 0.0, None
        for k in range(3):
            cat, sev = r[8 + 3 * k], r[9 + 3 * k]
            if not sev:
                continue
            s = SEV.get(str(sev).strip())
            if s is None:
                continue
            w = MQM_WEIGHTS["minor_punctuation"] if (s == "minor" and cat == PUNCT) else MQM_WEIGHTS[s]
            pen += w
            if SEV_RANK[s] > SEV_RANK[mx]:
                mx = s
        for L in labels:
            out[(item, L)] = {"penalty": pen, "maxsev": SEV_RANK[mx], "critical": mx == "critical"}
        p_ = r[len(hdr) - 1]
        if p_ not in (None, ""):
            pref[item] = {"1": "1", "2": "2"}.get(str(p_).strip(), "tie")
    return out, pref


def analyze(key, raters, margin=0.5):
    systems = sorted({key[i]["label_1"] for i in key} | {key[i]["label_2"] for i in key})
    a_name, b_name = "L9", "L"  # pre-registered orientation: L9 - L
    per = defaultdict(lambda: defaultdict(list))   # item -> system -> [penalty per rater]
    crit = defaultdict(lambda: defaultdict(list))
    sev_matrix = []  # raters x translation units (ordinal)
    units = [(i, s) for i in sorted(key) for s in (a_name, b_name)]
    prefs = defaultdict(list)
    for ratings, pref in raters:
        row = []
        for i, s in units:
            lab = "1" if key[i]["label_1"] == s else "2"
            x = ratings.get((i, lab))
            row.append(None if x is None else x["maxsev"])
            if x is not None:
                per[i][s].append(x["penalty"]); crit[i][s].append(x["critical"])
        sev_matrix.append(row)
        for i, p in pref.items():
            if i in key and key[i]["identical"] == "False":
                prefs[i].append("tie" if p == "tie" else key[i][f"label_{p}"])
    items = [i for i in sorted(key) if per[i][a_name] and per[i][b_name]]
    A = [float(np.mean(per[i][a_name])) for i in items]; B = [float(np.mean(per[i][b_name])) for i in items]
    res = {"n_items_complete": len(items), "n_items_key": len(key), "systems": systems,
           "mean_penalty": {a_name: float(np.mean(A)) if A else None, b_name: float(np.mean(B)) if B else None}}
    res["P1_tost"] = {f"margin_{m}": stats.tost_paired(A, B, m, higher_is_better=False) for m in (0.25, margin, 1.0)}
    res["P1_bootstrap"] = stats.paired_bootstrap(A, B, higher_is_better=False, seed=20261220)
    res["P1_note"] = "positive = L9 better (lower penalty); non-inferior if ci90_lo > -margin"
    for agg in ("any", "majority"):
        f = (lambda v: any(v)) if agg == "any" else (lambda v: sum(v) > len(v) / 2)
        b01 = sum(1 for i in items if f(crit[i][a_name]) and not f(crit[i][b_name]))
        b10 = sum(1 for i in items if f(crit[i][b_name]) and not f(crit[i][a_name]))
        res[f"P2_critical_{agg}"] = {"L9_only": b01, "L_only": b10, "p_mcnemar": stats.mcnemar_exact(b01, b10),
                                     "L9_total": sum(f(crit[i][a_name]) for i in items),
                                     "L_total": sum(f(crit[i][b_name]) for i in items)}
    maj = {}
    for i, v in prefs.items():
        c = {s: v.count(s) for s in set(v)}
        top = max(c.values()); w = [s for s, n in c.items() if n == top]
        maj[i] = w[0] if len(w) == 1 else "tie"
    wins = sum(1 for v in maj.values() if v == a_name); losses = sum(1 for v in maj.values() if v == b_name)
    res["P3_preference_majority"] = {"L9": wins, "L": losses, "tie": sum(1 for v in maj.values() if v == "tie"),
                                     "p_sign": stats.sign_test(wins, losses)}
    res["P4_krippendorff_alpha_ordinal"] = (stats.krippendorff_alpha(sev_matrix, level="ordinal")
                                            if len(raters) >= 2 else None)
    res["missing_cells_per_rater"] = [sum(v is None for v in row) for row in sev_matrix]
    return res


def simulate(pack, out, n_raters=2, seed=7, l9_extra=0.0, key=None):
    """Fill the pack with random ratings (synthetic, for testing the analysis only)."""
    import openpyxl
    rng = np.random.default_rng(seed); out = Path(out); out.mkdir(parents=True, exist_ok=True)
    paths = []
    for k in range(n_raters):
        wb = openpyxl.load_workbook(pack); ws = wb[SHEET]
        for r in range(2, ws.max_row + 1):
            item, lab = ws.cell(r, 1).value, str(ws.cell(r, 6).value)
            sysname = None
            if key and item in key and "متطابقتان" not in lab:
                sysname = key[item][f"label_{lab}"]
            p_err = 0.3 + (l9_extra if sysname == "L9" else 0)
            if rng.random() < p_err:
                ws.cell(r, 9, "دقة: ترجمة خاطئة")
                ws.cell(r, 10, rng.choice(["صغير", "صغير", "كبير", "حرج"], p=[0.5, 0.2, 0.25, 0.05]))
            if ws.cell(r, 6).value == 2 or "متطابقتان" in lab:
                ws.cell(r, 19, rng.choice(["1", "2", "متساويتان"]))
        p = out / f"R{k + 1}.xlsx"; wb.save(p); paths.append(p)
    return paths


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--key", required=True); ap.add_argument("--ratings", nargs="*", default=[])
    ap.add_argument("--margin", type=float, default=0.5); ap.add_argument("--simulate"); ap.add_argument("--out")
    a = ap.parse_args(argv)
    key = read_key(a.key)
    paths = simulate(a.simulate, a.out, key=key) if a.simulate else [Path(p) for p in a.ratings]
    res = analyze(key, [read_rater(p) for p in paths], a.margin)
    res["synthetic"] = bool(a.simulate)
    print(json.dumps(res, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()

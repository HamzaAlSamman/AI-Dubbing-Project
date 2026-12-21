"""Build a blind MQM annotation pack for human raters from existing translations (no generation).

Two systems translated the same timed English track. Every sampled item shows: the English
sentence with one sentence of context before and after, and the two Arabic translations in a
random order, labelled only "1" and "2". Raters mark each error (category, severity, span) per
translation, then give a preference. Item pairs whose two translations are identical are still
sampled (they count for each system's error rate) but are shown once and marked as such.

Outputs (in --out):
  MQM_pack.xlsx              what raters receive: sheets "اقرأني", "تدريب" (n_train items),
                             "التقييم" (n items), dropdowns for category and severity, RTL
  ANSWER_KEY_do_not_send.csv item -> which label is which system (keep away from raters)
  pack_build.json            seed, inputs with sha256, allocation, counts
The rater guide is EVALUATION framework file human_eval/MQM_RATER_GUIDE.md.

Usage:
  python phase1/make_mqm_pack.py --en DIR --en-glob "{clip}_x1.en.vtt" \
      --a NAME=DIR=GLOB --b NAME=DIR=GLOB --clips PHY01,BIO01,MAT01,CHE01 --n 200 --n-train 20 --out OUT
"""
from __future__ import annotations

import argparse, csv, hashlib, json, os, re, sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from eval_framework.human_eval import mqm_sample  # noqa: E402

CATEGORIES = ["دقة: إضافة", "دقة: حذف", "دقة: ترجمة خاطئة", "دقة: عدم ترجمة", "مصطلح علمي",
              "رقم/رمز/وحدة/معادلة", "طلاقة: نحو", "طلاقة: إملاء/ترقيم", "طلاقة: أسلوب غير طبيعي",
              "قابلية النطق في الدبلجة", "أخرى"]
SEVERITIES = ["حرج", "كبير", "صغير"]
DOMAIN = {"PHY01": "فيزياء", "BIO01": "أحياء", "MAT01": "رياضيات", "CHE01": "كيمياء"}
TS = re.compile(r"(\d\d):(\d\d):(\d\d)[.,](\d{3})\s*-->\s*(\d\d):(\d\d):(\d\d)[.,](\d{3})")


def read_cues(p):
    """Text of each cue in order (SRT or VTT)."""
    cues, cur = [], None
    for line in Path(p).read_text(encoding="utf-8-sig").splitlines():
        if TS.search(line):
            cur = []; cues.append(cur); continue
        if cur is not None:
            if line.strip() == "":
                cur = None
            else:
                cur.append(line.strip())
    return [" ".join(c) for c in cues]


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--en", required=True); ap.add_argument("--en-glob", required=True)
    ap.add_argument("--a", required=True); ap.add_argument("--b", required=True)
    ap.add_argument("--clips", required=True); ap.add_argument("--n", type=int, default=200)
    ap.add_argument("--n-train", type=int, default=20); ap.add_argument("--seed", type=int, default=20261221)
    ap.add_argument("--out", required=True)
    a = ap.parse_args(argv)
    systems = []
    for spec in (a.a, a.b):
        name, d, g = spec.split("=", 2); systems.append((name, d, g))
    clips = a.clips.split(",")
    units, inputs = [], {}
    for c in clips:
        enp = Path(a.en) / a.en_glob.format(clip=c); en = read_cues(enp); inputs["/".join(enp.parts[-4:])] = sha(enp)
        tr = []
        for name, d, g in systems:
            p = Path(d) / g.format(clip=c); t = read_cues(p); inputs["/".join(p.parts[-5:])] = sha(p)
            if len(t) != len(en):
                sys.exit(f"{p}: {len(t)} cues != {len(en)} English cues")
            tr.append(t)
        for i, s in enumerate(en):
            units.append({"id": f"{c}-{i + 1:03d}", "clip": c, "domain": DOMAIN.get(c, c),
                          "identical": tr[0][i] == tr[1][i], "en": s,
                          "prev": en[i - 1] if i else "", "next": en[i + 1] if i + 1 < len(en) else "",
                          "t": [tr[0][i], tr[1][i]]})
    smp = mqm_sample([{"id": u["id"], "domain": u["clip"], "identical": u["identical"]} for u in units],
                     a.n, a.n_train, strata=("domain", "identical"), seed=a.seed)
    by = {u["id"]: u for u in units}
    rng = np.random.default_rng(a.seed + 1)
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    key = []

    import openpyxl
    from openpyxl.styles import Alignment, Font, PatternFill
    from openpyxl.worksheet.datavalidation import DataValidation
    wb = openpyxl.Workbook()
    ws0 = wb.active; ws0.title = "اقرأني"; ws0.sheet_view.rightToLeft = True
    for row in [
        ["تقييم ترجمة علمية (MQM)، أعمى"],
        ["لكل جملة إنجليزية ترجمتان عربيتان (1 و2). لا تعرف أي نظام أنتج أياً منهما، وترتيبهما عشوائي."],
        ["سجّل كل خطأ في سطر الترجمة نفسها: الفئة، الشدة، والكلمات المخطئة. حتى 3 أخطاء لكل ترجمة؛ إن زادت فاكتب الباقي في الملاحظات."],
        ["الشدة: حرج = يغيّر المعنى العلمي (رقم، علاقة، نفي، مصطلح بمعنى آخر). كبير = يضلّل أو يصعّب الفهم ولا يغيّر الحقيقة العلمية. صغير = لا يمس الفهم."],
        ["ثم في عمود «الأفضل» اختر 1 أو 2 أو «متساويتان»."],
        ["ابدأ بورقة «تدريب» (لا تدخل في التحليل)، ثم «التقييم». الدليل الكامل: MQM_RATER_GUIDE.md"],
        ["السياق (الجملة السابقة واللاحقة) للمساعدة فقط؛ قيّم الجملة الوسطى وحدها."],
    ]:
        ws0.append(row)
    ws0.column_dimensions["A"].width = 140
    hdr = ["المعرّف", "المجال", "الجملة السابقة", "الجملة الإنجليزية", "الجملة اللاحقة", "رقم الترجمة",
           "الترجمة العربية", "متطابقتان؟"]
    for k in range(1, 4):
        hdr += [f"خطأ {k}: الفئة", f"خطأ {k}: الشدة", f"خطأ {k}: الكلمات"]
    hdr += ["ملاحظات", "الأفضل (1/2/متساويتان)"]
    lists = wb.create_sheet("قوائم"); lists.sheet_state = "hidden"
    for i, c in enumerate(CATEGORIES, 1):
        lists.cell(i, 1, c)
    for i, s in enumerate(SEVERITIES, 1):
        lists.cell(i, 2, s)
    for i, s in enumerate(["1", "2", "متساويتان"], 1):
        lists.cell(i, 3, s)

    def sheet(title, ids):
        ws = wb.create_sheet(title); ws.sheet_view.rightToLeft = True; ws.append(hdr)
        for c in ws[1]:
            c.font = Font(bold=True); c.fill = PatternFill("solid", fgColor="DDEBF7")
        dv_c = DataValidation(type="list", formula1=f"=قوائم!$A$1:$A${len(CATEGORIES)}", allow_blank=True)
        dv_s = DataValidation(type="list", formula1="=قوائم!$B$1:$B$3", allow_blank=True)
        dv_p = DataValidation(type="list", formula1="=قوائم!$C$1:$C$3", allow_blank=True)
        for dv in (dv_c, dv_s, dv_p):
            ws.add_data_validation(dv)
        r = 2
        for uid in ids:
            u = by[uid]; order = [0, 1] if rng.random() < 0.5 else [1, 0]
            key.append({"item": uid, "sheet": title, "label_1": systems[order[0]][0], "label_2": systems[order[1]][0],
                        "identical": u["identical"]})
            labels = [1] if u["identical"] else [1, 2]
            for lab in labels:
                ws.append([uid, u["domain"], u["prev"], u["en"], u["next"],
                           "1 و 2 (متطابقتان)" if u["identical"] else lab, u["t"][order[lab - 1]],
                           "نعم" if u["identical"] else "لا"] + [""] * 11)
                for k in range(3):
                    dv_c.add(ws.cell(r, 9 + 3 * k)); dv_s.add(ws.cell(r, 10 + 3 * k))
                if lab == labels[-1]:
                    dv_p.add(ws.cell(r, len(hdr)))
                for col in (3, 4, 5, 7):
                    ws.cell(r, col).alignment = Alignment(wrap_text=True, vertical="top")
                r += 1
        for col, w in zip("ABCDEFGH", [11, 9, 30, 45, 30, 9, 55, 9]):
            ws.column_dimensions[col].width = w
        ws.freeze_panes = "D2"

    sheet("تدريب", smp["train"]); sheet("التقييم", smp["sample"])
    wb.save(out / "MQM_pack.xlsx")
    with open(out / "ANSWER_KEY_do_not_send.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(key[0])); w.writeheader(); w.writerows(key)
    ev = [by[i] for i in smp["sample"]]
    (out / "pack_build.json").write_text(json.dumps({
        "seed": a.seed, "systems": [s[0] for s in systems], "inputs_sha256": inputs,
        "units_total": len(units), "identical_total": sum(u["identical"] for u in units),
        "sample": len(smp["sample"]), "train": len(smp["train"]), "allocation": smp["allocation"],
        "sample_identical": sum(u["identical"] for u in ev),
        "rows_to_rate_eval": sum(1 if u["identical"] else 2 for u in ev),
        "pack_sha256": sha(out / "MQM_pack.xlsx")}, ensure_ascii=False, indent=1), encoding="utf-8")
    print((out / "pack_build.json").read_text(encoding="utf-8"))


if __name__ == "__main__":
    main()

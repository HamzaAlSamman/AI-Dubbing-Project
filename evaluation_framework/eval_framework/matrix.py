"""Evaluation matrix: one row per (stage, metric, dataset, system) with its documented
value and *where it came from*. The validator enforces the "no fabricated results" rule:
a numeric value without a source is an error, and a row marked not_measured must not
carry a value."""
from __future__ import annotations

import csv
from pathlib import Path

COLUMNS = ["stage", "metric", "dataset", "system", "value", "ci95", "n", "status",
           "criterion", "criterion_type", "verdict", "source", "notes"]
STATUSES = {"measured", "pilot", "not_measured", "conflict", "invalid"}
CRIT_TYPES = {"preserved", "published", "proposed", "none"}
VERDICTS = {"met", "not_met", "undetermined", "n/a"}


def load(path: str | Path) -> list[dict]:
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def validate(rows: list[dict]) -> list[str]:
    errs = []
    for i, r in enumerate(rows, start=2):
        missing = [c for c in COLUMNS if c not in r]
        if missing:
            errs.append(f"line {i}: missing columns {missing}")
            continue
        if r["status"] not in STATUSES:
            errs.append(f"line {i}: bad status {r['status']!r}")
        if r["criterion_type"] not in CRIT_TYPES:
            errs.append(f"line {i}: bad criterion_type {r['criterion_type']!r}")
        if r["verdict"] not in VERDICTS:
            errs.append(f"line {i}: bad verdict {r['verdict']!r}")
        if r["status"] == "not_measured" and r["value"].strip():
            errs.append(f"line {i}: not_measured row carries a value")
        if r["status"] != "not_measured" and r["value"].strip() and not r["source"].strip():
            errs.append(f"line {i}: value without source")
        if r["status"] == "pilot" and r["verdict"] in {"met", "not_met"}:
            errs.append(f"line {i}: a pilot cannot settle a criterion")
    return errs


def to_markdown(rows: list[dict]) -> str:
    out, stage = [], None
    head = "| المقياس | البيانات | النظام | القيمة | CI95 | n | الحالة | المعيار | نوعه | الحكم | المصدر | ملاحظات |"
    sep = "|" + "---|" * 12
    for r in rows:
        if r["stage"] != stage:
            stage = r["stage"]
            out += ["", f"### {stage}", "", head, sep]
        cells = [r[c].replace("|", "\\|") for c in COLUMNS[1:]]
        out.append("| " + " | ".join(cells) + " |")
    return "\n".join(out).strip() + "\n"


def summary(rows: list[dict]) -> dict:
    from collections import Counter
    return {"rows": len(rows), "status": dict(Counter(r["status"] for r in rows)),
            "verdict": dict(Counter(r["verdict"] for r in rows))}

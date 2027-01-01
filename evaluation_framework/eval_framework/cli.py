"""Command line entry:  python -m eval_framework.cli <command> ...

  selftest                      run built-in sanity checks (no data needed)
  matrix CSV [--md OUT.md]      validate the evaluation matrix and render it
  ci FILE.json                  CI of a list of values, optional "clusters"
  compare FILE.json             paired comparison {"a":[...],"b":[...],"clusters":[...],"higher_is_better":true}
  e2e FILE.json                 joint gate on a list of per-unit dicts (see e2e.py)
  propagation FILE.json         {"upstream_fail":[...],"downstream_fail":[...]}
"""
from __future__ import annotations

import argparse
import json
import sys

import numpy as np

from . import __version__, e2e, matrix, propagation, stats


def _selftest() -> int:
    from .audio_metrics import si_sdr
    from .text_metrics import error_rate, norm_ar, number_preservation
    from .sync_metrics import Unit, simulate_timeline
    r = np.random.default_rng(0)
    ref = r.standard_normal(16000)
    noise = 0.1 * r.standard_normal(16000)
    checks = {
        "si_sdr_identity>60dB": si_sdr(ref, ref) > 60,
        "si_sdr_scale_invariant": abs(si_sdr(3 * (ref + noise), ref) - si_sdr(ref + noise, ref)) < 1e-6,
        "si_sdr_20dB_noise": abs(si_sdr(ref + noise, ref) - 20.0) < 0.2,
        "wer_one_sub": abs(error_rate(["a b c d"], ["a x c d"])["rate"] - 0.25) < 1e-12,
        "norm_ar_alef": norm_ar("إِنَّ") == norm_ar("ان"),
        "numbers_kept": number_preservation("3.5 and 10", "٣٫٥ و 10")["recall"] in (0.5, 1.0),
        "no_cut_policy": simulate_timeline([Unit("a", 0, 1, 1.0), Unit("b", 2, 3, 1.0)])["share_truncated"] == 0,
        "wilson_bounds": 0 <= stats.wilson_ci(5, 10)["lo"] <= 0.5 <= stats.wilson_ci(5, 10)["hi"] <= 1,
    }
    for k, v in checks.items():
        print(("PASS " if v else "FAIL ") + k)
    return 0 if all(checks.values()) else 1


def main(argv=None) -> int:
    p = argparse.ArgumentParser(prog="eval_framework", description=f"evaluation framework v{__version__}")
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("selftest")
    m = sub.add_parser("matrix"); m.add_argument("csv"); m.add_argument("--md")
    for name in ("ci", "compare", "e2e", "propagation"):
        sub.add_parser(name).add_argument("json")
    a = p.parse_args(argv)
    if a.cmd == "selftest":
        return _selftest()
    if a.cmd == "matrix":
        rows = matrix.load(a.csv)
        errs = matrix.validate(rows)
        for e in errs:
            print("ERROR", e, file=sys.stderr)
        if a.md:
            with open(a.md, "w", encoding="utf-8") as f:
                f.write(matrix.to_markdown(rows))
        print(json.dumps(matrix.summary(rows), ensure_ascii=False))
        return 1 if errs else 0
    with open(a.json, encoding="utf-8") as f:
        d = json.load(f)
    if a.cmd == "ci":
        res = (stats.cluster_bootstrap_ci(d["values"], d["clusters"]) if d.get("clusters")
               else stats.bootstrap_ci(d["values"]))
    elif a.cmd == "compare":
        res = stats.paired_bootstrap(d["a"], d["b"], clusters=d.get("clusters"),
                                     higher_is_better=d.get("higher_is_better", True))
        res["wilcoxon"] = stats.wilcoxon_signed_rank(d["a"], d["b"])
    elif a.cmd == "e2e":
        res = e2e.joint_report(d)
        res.pop("units")
    else:
        res = propagation.conditional_failure(d["upstream_fail"], d["downstream_fail"])
    print(json.dumps(res, ensure_ascii=False, indent=2, default=str))
    return 0


if __name__ == "__main__":
    sys.exit(main())

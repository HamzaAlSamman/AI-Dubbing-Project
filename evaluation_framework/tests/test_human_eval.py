"""Tests for eval_framework.human_eval (synthetic inputs, known answers)."""
import os
import sys
import unittest
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from eval_framework import human_eval as he  # noqa: E402


class TestHumanEval(unittest.TestCase):
    def test_mqm_sample_stratified_and_disjoint(self):
        units = [{"id": f"u{i}", "accepted": i % 2 == 0, "domain": ["phy", "bio", "mat", "che"][i % 4]}
                 for i in range(400)]
        r = he.mqm_sample(units, 200, n_train=20)
        self.assertEqual(len(r["sample"]), 200)
        self.assertEqual(len(set(r["sample"])), 200)
        self.assertFalse(set(r["sample"]) & set(r["train"]))
        self.assertEqual(sum(r["allocation"].values()), 200)
        self.assertEqual(r, he.mqm_sample(units, 200, n_train=20))  # deterministic

    def test_mqm_weights(self):
        e = [{"severity": "major"}, {"severity": "minor"},
             {"severity": "minor", "category": "fluency/punctuation"}]
        self.assertAlmostEqual(he.mqm_unit_score(e), 6.1)

    def test_mos_latin_square(self):
        sys_ = ["A", "B", "C", "D"]
        sents = [f"s{i}" for i in range(16)]
        rows = he.mos_design(sys_, sents, 8)
        test = [r for r in rows if r["kind"] == "test"]
        for lis in {r["listener"] for r in test}:
            mine = [r for r in test if r["listener"] == lis]
            self.assertEqual(len({r["sentence"] for r in mine}), 16)  # no sentence twice
            self.assertEqual(set(Counter(r["system"] for r in mine).values()), {4})
        self.assertTrue(he.balance_report(test, "system", "sentence")["balanced"])
        self.assertTrue(any(r["kind"] == "attention" for r in rows))
        with self.assertRaises(ValueError):
            he.mos_design(sys_, sents[:15], 8)

    def test_mushra_limits_and_screen(self):
        rows = he.mushra_design(["i1", "i2"], ["c1", "c2", "c3"], 2)
        self.assertEqual(len(rows), 2 * 2 * 6)
        with self.assertRaises(ValueError):
            he.mushra_design(["i"], [f"c{k}" for k in range(10)], 1)
        ratings = []
        for it in range(10):
            ratings += [{"listener": "good", "item": it, "signal": "hidden_reference", "score": 100},
                        {"listener": "good", "item": it, "signal": "anchor_mid_7k", "score": 50},
                        {"listener": "bad", "item": it, "signal": "hidden_reference", "score": 80 if it < 2 else 100},
                        {"listener": "bad", "item": it, "signal": "anchor_mid_7k", "score": 50}]
        s = he.mushra_postscreen(ratings)["listeners"]
        self.assertFalse(s["good"]["exclude"])
        self.assertTrue(s["bad"]["exclude"])  # 2/10 = 20% > 15%

    def test_mos_postscreen(self):
        r = []
        for a in range(5):
            r += [{"listener": "x", "attempt": a, "system": "anchor_natural", "score": 5},
                  {"listener": "x", "attempt": a, "system": "anchor_degraded", "score": 4 if a < 2 else 1}]
        self.assertTrue(he.mos_postscreen(r)["x"]["exclude"] is False)  # no inversion
        r[1]["score"] = 5.5; r[3]["score"] = 5.5
        self.assertTrue(he.mos_postscreen(r)["x"]["exclude"])  # 2/5 = 40% > 20%

    def test_comprehension_balanced(self):
        rows = he.comprehension_design(["L1", "L2", "L3", "L4"], ["dub", "sub"], 8)
        self.assertTrue(he.balance_report(rows, "lecture", "condition")["balanced"])
        for p in {r["participant"] for r in rows}:
            mine = [r for r in rows if r["participant"] == p]
            self.assertEqual(Counter(r["condition"] for r in mine), Counter({"dub": 2, "sub": 2}))


    def test_analyze_mqm_detects_worse_system(self):
        sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "phase1"))
        import analyze_mqm as am
        key = {f"i{k}": {"item": f"i{k}", "sheet": am.SHEET, "label_1": "L" if k % 2 else "L9",
                         "label_2": "L9" if k % 2 else "L", "identical": "False"} for k in range(60)}
        def rater(l9_pen):
            r = {}
            for i, row in key.items():
                for lab in ("1", "2"):
                    pen = l9_pen if row[f"label_{lab}"] == "L9" else 0.0
                    r[(i, lab)] = {"penalty": pen, "maxsev": 2 if pen else 0, "critical": False}
            return r, {i: ("2" if key[i]["label_2"] == "L" else "1") for i in key}
        res = am.analyze(key, [rater(5.0), rater(5.0)])
        self.assertFalse(res["P1_tost"]["margin_0.5"]["non_inferior"])
        self.assertEqual(res["P3_preference_majority"]["L"], 60)
        res = am.analyze(key, [rater(0.0), rater(0.0)])
        self.assertTrue(res["P1_tost"]["margin_0.5"]["n"] == 60)


if __name__ == "__main__":
    unittest.main()

"""Unit tests for eval_framework. Run:  python -m unittest discover -s tests -v
Every test uses synthetic inputs with a known answer; none reads project data."""
import math
import os
import sys
import tempfile
import unittest

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from eval_framework import audio_metrics as am  # noqa: E402
from eval_framework import cost, e2e, matrix, propagation, stats  # noqa: E402
from eval_framework import sync_metrics as sm  # noqa: E402
from eval_framework import text_metrics as tm  # noqa: E402


class TestStats(unittest.TestCase):
    def test_wilson_known_value(self):
        r = stats.wilson_ci(5, 10)  # textbook value 0.2366 - 0.7634
        self.assertAlmostEqual(r["lo"], 0.2366, places=3)
        self.assertAlmostEqual(r["hi"], 0.7634, places=3)

    def test_bootstrap_contains_mean(self):
        x = np.random.default_rng(1).normal(3, 1, 200)
        r = stats.bootstrap_ci(x, b=2000)
        self.assertTrue(r["lo"] < 3 < r["hi"])

    def test_cluster_warns_few_clusters(self):
        r = stats.cluster_bootstrap_ci([1, 0, 1, 1], ["a", "a", "b", "b"], b=500)
        self.assertIsNotNone(r["warning"])
        self.assertAlmostEqual(r["estimate"], 0.75)

    def test_paired_bootstrap_direction(self):
        a = np.arange(50, dtype=float) + 1.0
        b = np.arange(50, dtype=float)
        r = stats.paired_bootstrap(a, b, b=1000)
        self.assertTrue(r["significant"]); self.assertEqual(r["wins"], 50)
        r2 = stats.paired_bootstrap(a, b, higher_is_better=False, b=1000)
        self.assertLess(r2["mean_diff"], 0)

    def test_holm(self):
        adj = stats.holm({"a": 0.01, "b": 0.04, "c": 0.03})
        self.assertAlmostEqual(adj["a"], 0.03)
        self.assertAlmostEqual(adj["c"], 0.06)
        self.assertAlmostEqual(adj["b"], 0.06)

    def test_sign_test(self):
        self.assertAlmostEqual(stats.sign_test(10, 0), 2 * 0.5 ** 10, places=8)

    def test_krippendorff_perfect(self):
        self.assertAlmostEqual(stats.krippendorff_alpha([[1, 2, 3, 4], [1, 2, 3, 4]]), 1.0)

    def test_icc_perfect(self):
        r = stats.icc2([[1, 1], [2, 2], [3, 3], [4, 4]])
        self.assertAlmostEqual(r["ICC(2,1)"], 1.0, places=6)

    def test_icc_shrout_fleiss_table(self):
        # Shrout & Fleiss (1979) worked example: ICC(2,1)=.29, ICC(2,4)=.62
        x = [[9, 2, 5, 8], [6, 1, 3, 2], [8, 4, 6, 8], [7, 1, 2, 6], [10, 5, 6, 9], [6, 2, 4, 7]]
        r = stats.icc2(x)
        self.assertAlmostEqual(r["ICC(2,1)"], 0.29, places=2)
        self.assertAlmostEqual(r["ICC(2,k)"], 0.62, places=2)

    def test_tost_equivalent(self):
        rng = np.random.default_rng(2)
        a = rng.normal(0, 1, 300); b = a + rng.normal(0, 0.05, 300)
        self.assertTrue(stats.tost_paired(a, b, margin=0.2)["equivalent"])

    def test_sample_size(self):
        self.assertGreater(stats.n_for_paired_mean(1.0, 0.5), 30)
        self.assertEqual(stats.n_for_proportion(0.5, 0.05), 385)


class TestText(unittest.TestCase):
    def test_wer_matches_jiwer(self):
        import jiwer
        refs = ["the cat sat on the mat", "a b c"]
        hyps = ["the cat sit on mat", "a b c d"]
        ours = tm.error_rate(refs, hyps)["rate"]
        self.assertAlmostEqual(ours, jiwer.wer(refs, hyps), places=10)

    def test_cer_arabic_normalised(self):
        r = tm.error_rate(["إِنَّ العِلْمَ"], ["ان العلم"], unit="char", lang="ar")
        self.assertEqual(r["rate"], 0.0)

    def test_numbers(self):
        r = tm.number_preservation("speed is 3.5 m/s at 10 s", "السرعة 3.5 م/ث عند ١٠ ث")
        self.assertEqual(r["recall"], 1.0)
        r = tm.number_preservation("x = 42", "س = 24")
        self.assertEqual(r["recall"], 0.0)

    def test_negation_flag(self):
        self.assertTrue(tm.negation_consistency("this is not linear", "هذا خطي")["mismatch"])
        self.assertFalse(tm.negation_consistency("this is not linear", "هذا ليس خطيا")["mismatch"])

    def test_length_compliance(self):
        r = tm.length_compliance([("abcdefghij", "abcdefghij"), ("abcdefghij", "abc")])
        self.assertAlmostEqual(r["lc"], 0.5)

    def test_tts_readiness(self):
        self.assertFalse(tm.tts_readiness("قيمة x تساوي 5")["ready"])
        self.assertTrue(tm.tts_readiness("قيمة س تساوي خمسة")["ready"])

    def test_sacrebleu_signature(self):
        r = tm.sacrebleu_scores(["the cat sat on the red mat today"], ["the cat sat on the red mat today"])
        self.assertAlmostEqual(r["bleu"], 100.0, places=4)
        self.assertIn("nrefs:1", r["chrf_signature"])


class TestSync(unittest.TestCase):
    def test_no_cut_and_zones(self):
        units = [sm.Unit("a", 0.0, 2.0, 2.0), sm.Unit("b", 3.0, 5.0, 2.4),
                 sm.Unit("c", 5.2, 6.0, 3.0)]
        r = sm.simulate_timeline(units)
        self.assertEqual(r["share_truncated"], 0)
        self.assertEqual(sm.zone(1.0, 1.0, 1.0), "fits")
        self.assertEqual(sm.zone(1.2, 1.0, 1.0), "speedup")
        self.assertEqual(sm.zone(1.5, 1.0, 1.0), "too_long")
        self.assertEqual(sm.zone(0.5, 1.0, 1.0), "too_short")

    def test_overlap_fraction(self):
        self.assertAlmostEqual(sm.intervals_overlap_fraction([(0, 2)], [(0, 2)]), 1.0)
        self.assertAlmostEqual(sm.intervals_overlap_fraction([(0, 2)], [(1, 3)]), 1 / 3)
        self.assertAlmostEqual(sm.intervals_overlap_fraction([(0, 1)], [(2, 3)]), 0.0)

    def test_duration_error(self):
        r = sm.duration_prediction_error([1.1, 0.9], [1.0, 1.0])
        self.assertAlmostEqual(r["median_ape"], 0.1)

    def test_av_offset(self):
        rate = 1000.0
        x = np.zeros(4000); x[1000:1100] = 1
        y = np.roll(x, 40)  # 40 ms later
        self.assertAlmostEqual(abs(sm.av_offset_ms(x, y, rate)), 40.0, delta=1.0)


class TestAudio(unittest.TestCase):
    def test_si_sdr_20db(self):
        r = np.random.default_rng(0); s = r.standard_normal(16000); n = 0.1 * r.standard_normal(16000)
        self.assertAlmostEqual(am.si_sdr(s + n, s), 20.0, delta=0.2)
        self.assertAlmostEqual(am.si_sdr(5 * (s + n), s), am.si_sdr(s + n, s), places=6)

    def test_loudness_sine(self):
        # BS.1770: a 997 Hz full-scale sine reads -3.01 LUFS; amplitude 0.1 -> -23.01 LUFS.
        sr = 48000; t = np.arange(sr * 5) / sr
        x = 0.1 * np.sin(2 * math.pi * 997 * t)
        self.assertAlmostEqual(am.loudness_lufs(x, sr), -23.01, delta=0.1)

    def test_true_peak(self):
        sr = 48000; t = np.arange(sr) / sr
        x = 0.5 * np.sin(2 * math.pi * 1000 * t)
        self.assertAlmostEqual(am.true_peak_dbtp(x, sr), 20 * math.log10(0.5), delta=0.1)


class TestE2E(unittest.TestCase):
    base = dict(metricx_qe=3.0, critical_errors=0, numbers_ok=True, negation_ok=True,
                cer_backtrans=0.03, speed=1.1, overlap_next=False, truncated=False)

    def test_pass_fail_incomplete(self):
        ok = dict(self.base, uid="1", lecture="L1")
        bad = dict(self.base, uid="2", lecture="L1", cer_backtrans=0.2)
        inc = dict(self.base, uid="3", lecture="L2"); inc.pop("metricx_qe")
        r = e2e.joint_report([ok, bad, inc])
        self.assertEqual(r["n_complete"], 2); self.assertEqual(r["n_incomplete"], 1)
        self.assertAlmostEqual(r["joint_pass"]["estimate"], 0.5)
        self.assertEqual(r["fail_sole"], {"intelligibility": 1})


class TestPropagationCost(unittest.TestCase):
    def test_conditional(self):
        up = [True] * 10 + [False] * 30
        down = [True] * 8 + [False] * 2 + [True] * 3 + [False] * 27
        r = propagation.conditional_failure(up, down)
        self.assertAlmostEqual(r["p_down_fail_given_up_fail"], 0.8)
        self.assertAlmostEqual(r["p_down_fail_given_up_ok"], 0.1)
        self.assertGreater(r["or_lo"], 1)

    def test_oracle_delta(self):
        r = propagation.oracle_delta([0.8] * 20, [0.9] * 20)
        self.assertAlmostEqual(r["mean_diff"], 0.1)

    def test_cost_requires_source(self):
        with self.assertRaises(ValueError):
            cost.stage_costs([{"stage": "mt", "item": "x", "quantity": 1, "unit": "1M tok"}],
                             {"x": {"usd_per_unit": 1.0, "unit": "1M tok"}})
        self.assertAlmostEqual(cost.rtf(30, 60), 0.5)


class TestMatrix(unittest.TestCase):
    def test_validator(self):
        rows = [dict(zip(matrix.COLUMNS, ["S05", "m", "d", "s", "1", "", "3", "measured", "", "none", "n/a", "", ""])),
                dict(zip(matrix.COLUMNS, ["S05", "m", "d", "s", "1", "", "", "not_measured", "", "none", "n/a", "x", ""])),
                dict(zip(matrix.COLUMNS, ["S06", "m", "d", "s", "1", "", "", "pilot", "", "preserved", "met", "x", ""]))]
        errs = matrix.validate(rows)
        self.assertEqual(len(errs), 3)

    def test_project_matrix_is_valid(self):
        here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        path = os.path.join(here, "evaluation_matrix.csv")
        if not os.path.exists(path):
            self.skipTest("matrix not built yet")
        self.assertEqual(matrix.validate(matrix.load(path)), [])


if __name__ == "__main__":
    unittest.main()

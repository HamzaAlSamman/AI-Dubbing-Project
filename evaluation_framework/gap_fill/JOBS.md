# Gap-filling jobs (PC, after the demo video and the current queue)

All free and local. No new translation, no voice generation, no upload. Keep originals; write beside them. Definitions are frozen here before any result.
Order = value for the thesis. Test (15 lectures) and calibration (5) are reported separately; 95% CI by lecture-cluster bootstrap.

1. **Number reading, S06 (minutes, no GPU).** CSV id,ref,hyp from khaled v2 for all 1,493 cues (ref = spoken text of v2, hyp = saved Whisper text); `python text_checks.py numbers rows.csv out.csv`. Report: cues with numbers, flagged cues, and the flagged list. Run the same on MMS: a value missing in khaled but present in MMS points to the voice. Verdict stays "undetermined" while flagged cues are unheard, unless flagged = 0.
2. **Hallucination loops, S04 (minutes, no GPU).** CSV id,ref,hyp per lecture from `runs/asr_baseline_v1`; `python text_checks.py loops`. Criterion: 0. Read each flagged case before counting it.
3. **Edge-silence trim and x1.0-x1.25 timing, S07.** Part C of `jobs/khaled_missing_words_and_66.md`. Report natural fit, fit within x1.25, and overflow at guard 0.10 s.
4. **S02 effect on WER (about 4 h CPU, overnight).** Weights: `models/checkpoints/best_model.pth` in the arabic-video-dubbing repo (sha256 fde4e8e7...0561bc01). `python s02_denoise.py best_model.pth out <20 excerpt wavs>`, then the SAME Whisper large-v3 settings and scorer as `asr_baseline_v1`. Report paired WER difference (denoised - original) with CI, test and calibration separately. Test_v1 is mostly clean speech, so this answers "does it harm clean lectures"; it does not answer "does it help noisy ones". If time allows, add pink noise at 10 dB to the 5 calibration excerpts (seed 0) and compare noisy with noisy+S02.
5. **Demo clip only:** S09 integrated loudness and true peak (ffmpeg ebur128), S10 A/V offset, duration and lost frames, and the joint gate (`eval_framework/e2e.py`). Label: ONE favourable clip chosen for the demo, not an average, and never merged with test_v1.

Not measurable now, stays "not measured": DER and speaker gender (no reference labels), MOS, MUSHRA, human MQM, comprehension.

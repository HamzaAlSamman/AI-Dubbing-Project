# Arm C, connected speech, Khaled (2026-12-28, ~10:30 local)
24 groups from 3 calibration lectures, 288 words, seed list as planned, scored on the GPU (don't mix with the official CPU numbers). A = each line alone (v3 clips); C = the whole sentence in one generation. Paired 95% intervals. Automatic only; not opened for Hamza, because the written rule failed.

| | A | C | C minus A |
|---|---|---|---|
| Whisper, words right | 89.9% | 95.5% | +5.6 points [1.1, 11.5] |
| Whisper CER | 2.08% | 0.91% | -1.16 [-2.45, -0.08] |
| counted missing | 3 | 2 | -1 |
| wav2vec2, words right | 84.7% | 84.0% | -0.7 [-3.8, 2.4] |
| wav2vec2 CER | 4.31% | 3.25% | -1.05 [-1.96, -0.14] |
| missing | 0 | 0 | 0 |
| **median pitch step at joins, semitones (primary)** | 1.83 | -0.37 | -2.85 [-6.6, 1.24] |
| absolute step (exploratory) | 3.00 | 2.83 | +0.68 [-1.92, 2.43] |
| duration / group time | 0.87 | 0.92 | +0.05 [0.04, 0.07] |
| groups that don't fit at x1.25 | 3 | 3 | 0 |

**Verdict by the written rule: not accepted.** The word, missing and fit conditions were met; the primary one, a smaller pitch step with an interval excluding zero, was not (the step was measurable at only 18 of 26 joins).
- The "missing" words are numbers Whisper wrote as digits (32, 64, 2); group 1 was retried three times for that reason. Group 23 had a real one («تحت»), fixed by seed 1.
- 11 of 50 single lines in A don't fit alone at x1.25, but only 3 groups don't, in both arms: pooling the time helps, not connected generation itself.
- Both arms' text has some vowel marks (designed before F2), and this model never learned marks. Three lectures, long sentences excluded: no generalisation.
- PC: `naturalness_trial_v1\armC\listen\` (before_after.wav, 79 s; TABLE.md).

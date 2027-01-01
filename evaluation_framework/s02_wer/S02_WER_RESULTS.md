# Does our denoiser (S02) help speech recognition? (2026-12-28)
Whisper large-v3, CPU, saved baseline settings and references in both arms. Paired 95% intervals. Reported by the PC session.

## Calibration, 5 lectures (10:48 local)
| | without S02 | with S02 | difference (points) |
|---|---|---|---|
| mean WER | 9.58% | 12.73% | +3.15 [-0.09, 6.39] |
| pooled WER | 9.27% | 12.44% | +3.17 [0.17, 6.29] |
| CER | | | +2.46 [0.62, 4.31] |

PHY02 14.9 to 13.0; CHE02 6.7 to 6.1; CS03 9.1 to 13.8; MAT06 8.3 to 15.7; ENG01 8.7 to 15.0.
- Machine check: PHY02's original transcribed again today gave the same text, 478 of 478 words; the original arm equals the official 9.6%.
- Exploratory, written after calibration and before any test result: insertions 90 to 163 (+2.5 points [0.1, 4.8]); substitutions and deletions together 179 to 198 (+0.65 [-0.3, 2.0]). Many insertions are "uh", "okay", "you know" and repeats, which the edited references leave out, so some may be words the lecturer really said; not checked by ear. Some are real errors ("I throw this thing in" to "I'm twisting").
- S02 also lowered the level of quiet passages by 8 to 19 dB.
- Wording allowed: S02 did not help recognition on these lectures and raised the measured error. Not allowed: that it damaged intelligibility by this much. The lectures are clean already; this says nothing about strong noise.

## Test, 15 lectures (12:30 local)
| | without S02 | with S02 | difference (points) |
|---|---|---|---|
| mean WER per lecture (primary) | 7.40% | 8.25% | +0.85 [-0.01, 1.64] |
| pooled WER (10,141 reference words) | 7.31% | 8.31% | +1.01 [0.15, 1.74] |
| mean CER | | | +0.45 [-0.04, 0.92] |
| insertions | 252 | 310 | +0.57 [0.07, 1.09] |
| substitutions + deletions | 489 | 533 | +0.43 [-0.14, 0.96] |

Lecture WER, without to with: PHY03 3.4 to 4.2; PHY04 9.4 to 10.8; MAT05 6.1 to 7.9; CS01 6.3 to 7.9; CHE03 9.2 to 12.2; CHE04 6.1 to 9.3; BIO02 5.6 to 7.0; BIO03 5.0 to 6.6; ENG02 9.2 to 10.8; ECO01 7.5 to 9.7; MAT02 11.5 to 8.8; MAT03 13.4 to 12.4; MAT04 9.5 to 8.2; BIO04 3.1 to 2.2; CS02 5.7 to 5.7. (10 worse, 4 better, 1 same.)
- Reading: no evidence of a benefit. A small increase in error is likely but not established on the primary measure, whose interval just touches zero; the pooled interval is above zero.
- The insertion split was added after the calibration result and before any test result.
- Limits: S02 was applied to the ORIGINAL audio. In our real stage order it comes after Demucs (S03), which was not run here, so this doesn't judge S02 after separation. Clean lectures, no added noise; recognition only, not how it sounds.
- Recomputed in the project thread from the per-lecture values (rounded): means 7.40 and 8.25, difference 0.85, interval [-0.01, 1.62].
- Calibration and test stay separate in any report.

## Exploratory: 10 dB pink noise, the 5 calibration lectures (transcripts finished 13:45, computed 15:35 local)
| | noise, without S02 | noise, with S02 | difference (points) |
|---|---|---|---|
| mean WER (primary) | 11.05% | 15.10% | +4.05 [1.42, 6.69] |
| pooled WER (2,901 words) | 10.72% | 14.51% | +3.79 [1.44, 6.47] |
| mean CER | | | +1.90 [0.53, 3.15] |
| insertions | 108 | 178 | +2.41 [0.86, 4.02] |
| substitutions + deletions | 203 | 243 | +1.38 [0.33, 2.75] |

| WER % | clean | clean + S02 | noise | noise + S02 |
|---|---|---|---|---|
| PHY02 | 14.9 | 13.0 | 13.2 | 21.4 |
| MAT06 | 8.3 | 15.7 | 13.6 | 14.7 |
| CS03 | 9.1 | 13.8 | 11.1 | 14.1 |
| CHE02 | 6.7 | 6.1 | 5.7 | 6.6 |
| ENG01 | 8.7 | 15.0 | 11.7 | 18.7 |

- Verdict by the rule fixed before the run (NOISE_RULE.md): S02 harms recognition in this condition; all five lectures got worse.
- The noise itself was mild: without S02 it changed WER by +1.48 [-0.71, 3.67], so it is not shown to be a hard condition.
- Synthetic stationary pink noise, 10 dB over the whole excerpt including pauses (checked: 10.0 in all five).
- Limits: 5 lectures (an interval from 5 units can be too narrow), one noise type and level, S02 applied directly and not after Demucs, recognition only.

## Summary
Clean calibration +3.15 [-0.09, 6.39]; clean test +0.85 [-0.01, 1.64]; 10 dB noise +4.05 [1.42, 6.69]. No evidence of a benefit for recognition in any of the three.

## S02 after Demucs (its real place): calibration only, 5 lectures (18:20 local)
Rule: AFTER_DEMUCS_RULE.md, decided on the 15 test lectures, NOT on this.
| | mean WER |
|---|---|
| (a) original | 9.58% |
| (b) Demucs | 9.94% |
| (c) Demucs, then S02 | 12.24% |

- (c)-(b), primary: +2.29 [0.39, 4.20]; pooled +2.21 [0.37, 4.16]; CER +1.59 [0.25, 2.94]; insertions +1.45 [-0.28, 3.45]; substitutions + deletions +0.76 [0.28, 1.57].
- (b)-(a): WER +0.37 [-0.64, 1.42]; CER +0.77 [0.18, 1.48]. (c)-(a): +2.66 [0.37, 4.95].
- a / b / c: PHY02 14.9 / 13.9 / 14.3; MAT06 8.3 / 9.7 / 14.1; CS03 9.1 / 11.2 / 13.2; CHE02 6.7 / 6.7 / 6.3; ENG01 8.7 / 8.2 / 13.3.
- Machine check: one lecture transcribed again, 478 of 478 words the same. Demucs input = the source videos' own audio, not the re-compressed excerpts (written before any result).
- The scoring step stopped once because the frozen scorer wants a run-time field; it was added from the saved times before any number was seen.

## S02 after Demucs: TEST, 15 lectures, 10,141 words (finished 2026-12-31, 20:45 local)
| | mean WER per lecture | pooled |
|---|---|---|
| (a) original | 7.40% [6.03, 8.84] | 7.31% |
| (b) Demucs | 7.21% [5.88, 8.56] | 7.13% |
| (c) Demucs, then S02 | 7.90% [6.47, 9.24] | 7.93% |

| difference, points | (c)-(b), primary | (b)-(a) | (c)-(a) |
|---|---|---|---|
| WER | **+0.69 [0.07, 1.39]** | -0.19 [-0.69, 0.16] | +0.50 [-0.19, 1.24] |
| pooled WER | +0.80 [0.09, 1.53] | -0.18 [-0.66, 0.17] | +0.62 [-0.13, 1.38] |
| CER | +0.37 [0.01, 0.71] | -0.12 [-0.30, 0.03] | +0.25 [-0.11, 0.61] |
| insertions | +0.46 [-0.07, 1.03] | -0.23 [-0.46, -0.02] | +0.24 [-0.34, 0.86] |
| substitutions + deletions | +0.34 [-0.23, 0.99] | +0.05 [-0.31, 0.33] | +0.38 [-0.13, 0.99] |

Errors, substitutions / deletions / insertions: (a) 241 / 248 / 252; (b) 232 / 262 / 229; (c) 263 / 265 / 276.
WER % a / b / c: PHY03 3.4 / 2.7 / 3.4; PHY04 9.4 / 9.6 / 11.5; MAT02 11.5 / 8.4 / 9.8; MAT03 13.4 / 12.8 / 11.8; MAT04 9.5 / 9.5 / 9.1; MAT05 6.1 / 6.9 / 5.6; CS01 6.3 / 6.2 / 6.3; CS02 5.7 / 5.6 / 5.6; CHE03 9.2 / 9.6 / 9.8; CHE04 6.1 / 6.1 / 9.2; BIO02 5.6 / 5.6 / 6.8; BIO03 5.0 / 5.1 / 6.6; BIO04 3.1 / 3.1 / 2.6; ENG02 9.2 / 9.8 / 10.0; ECO01 7.5 / 7.3 / 10.3. With S02: 10 worse, 4 better, 1 same.

- **Verdict by the rule written before the run:** the primary interval is above zero, so S02 harms recognition in its real place, and bypassing it before recognition is proposed. No setting changed; the decision is Hamza's.
- The harm is small and the interval's lower end is near zero (0.07). No WER benefit of Demucs alone is established either.
- Recognition on clean lectures only; nothing about how S02 sounds or about strong noise.
- The run stopped on 12-29 at 24 of 30 transcripts (the PC session ended) and was resumed on 12-31 with the same code and settings. Machine check: PHY03 (c) transcribed again, 610 of 610 words the same.
- Recomputed in the project thread from the rounded per-lecture values: means 7.40 / 7.22 / 7.89; (c)-(b) +0.67 [0.05, 1.34].

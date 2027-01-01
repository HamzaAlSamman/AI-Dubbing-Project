# Khaled, removing written vowel marks: F2 and F3 against v3 (2026-12-28, ~09:35 local)
22 calibration cues, seed 0, automatic checks on the GPU (don't mix with the official CPU CER). Reported by the PC session; nobody has listened. v3 = current clips with marks; F2 = none of the four marks; F3 = marks kept on 14 words only. Intervals: paired, 95%.

| | v3 | F2 | F3 | F2 minus v3 |
|---|---|---|---|---|
| **Whisper** marked words right, of 24 | 6 | 21 | 13 | +62.5 points [39.1, 83.3] |
| other words right, of 133 | 124 | 127 | 125 | +2.3 [0.0, 4.7] |
| missing words | 0 | 1 | 1 | +1 |
| CER | 4.98% | 2.81% | 4.47% | -2.2 [-4.0, 0.3] |
| **wav2vec2** marked words right, of 24 | 5 | 20 | 11 | +62.5 [39.1, 83.3] |
| other words right, of 133 | 118 | 116 | 116 | -1.5 [-5.7, 2.6] |
| missing words | 0 | 0 | 0 | 0 |
| CER | 5.61% | 3.74% | 5.48% | -1.9 [-4.9, 2.4] |

**Verdict by the rule written before the run: NOT accepted**, because of one extra missing word («إلامَ», CS03 SRT 45, heard «إلى من»; it is broken in v3 too, «إلى مقيار», but the 75% rule did not count it as missing there). The planned retry with other seeds was stopped, so this rests on one seed. The other two conditions were met; the "other words" interval for wav2vec2 reaches -5.7. Both CER intervals include zero.

- By mark, right in Whisper / wav2vec2: words with a damma (20): v3 4/3, F2 18/18. Words without (4): v3 2/2, F2 3/2, too few to judge; the partial-marks minute of lecture 002 suggests the other marks break words as well.
- Cause: see coursera_comparison/rhythm_trial_002/MARKS_KHALED_002.md (this model never learned the marks).
- Limit: the recognisers compare letters only. "Right" does not show that the intended vowel was spoken. Words whose reading may change without the mark: يُحدث، يُنقل، يُفعَّل، تُهمَل، تُملأ، تُضاف، سيُمدَّد، المُخرَج، المُخرَجات، محدِّدة، مصمَّمة، حضّرتُ، إلامَ.
- Clips before/after: PC, `naturalness_trial_v1\armF2\listen\`.

## After the retry written in the plan (~09:45 local)
Plan: only for a cue with a missing word in Whisper, seeds 1, 2, 3 in turn, same settings and text, no extra time, first seed without a missing word. CS03 SRT 45 passed at seed 1 (that clip already existed; nothing new was generated).

| F2 | before | after | after, minus v3 |
|---|---|---|---|
| Whisper: marked right, of 24 | 21 | 21 | +62.5 [39.1, 83.3] |
| other words, of 133 | 127 | 128 | +3.0 [0.0, 7.0] |
| missing | 1 | 0 | 0 |
| CER | 2.81% | 0.67% | -4.3 [-7.2, -2.3] |
| wav2vec2: marked right, of 24 | 20 | 20 | +62.5 [39.1, 83.3] |
| other words, of 133 | 116 | 117 | -0.75 [-4.5, 3.3] |
| missing | 0 | 0 | 0 |
| CER | 3.74% | 2.41% | -3.2 [-5.0, -1.3] |

F3 after (it takes F2's clip for this cue by the plan): marked 13 / 11, other 126 / 117, missing 0 / 0, CER 2.33% / 4.15%.
**Verdict: before the retry not accepted (one word); after it, accepted.** Report both.
- The whole CER change between before and after comes from one cue, so the mean over 22 cues is sensitive to single clips.
- Whisper triggers the retry, so its own numbers may gain slightly; v3's repairs used the same trigger. The independent wav2vec2 points the same way.
- «إلامَ» itself is still not exact («الام» / «إيلام»).
- Calibration only. Before using F2 on all lectures, words whose reading may change («يُحدث», «المُخرَج»…) need listening.

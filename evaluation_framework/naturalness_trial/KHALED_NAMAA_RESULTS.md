# Khaled's word endings with the accepted measure (2026-12-28)
Plan: WAQF_PROTOCOL.md, last section, written before generation. 18 calibration sentences, 33 target words, bare text, seeds 0, 1, 2, current reference, v2 settings. Generated on the PC; scored in the project container with NAMAA Tashkeel-3-Nano locked to our letters. Automatic; nobody listened.
Difference from overlap_nm.py: the word limits come from our own CTC Viterbi, because torchaudio is not installed there (same wav2vec2 model). Clips were peak-normalised to 0.9.

## 1. Stability on Khaled: passed
Seed 0, 100 words: the any-ending verdict changed between cuts for 5 (5.0%, limit 10%), tanween for 4. Seeds 1 and 2: 8 and 5 of 100. One cut of seed 0 was skipped (word count differed).

## 2. Arms (target words, 33)
| Arm | tanween | any ending | missing or uncertain words | exact, Whisper / wav2vec2, of 118 |
|---|---|---|---|---|
| (a) seed 0 | 20 | 24 | 2 | 113 / 106 |
| seed 1 | 23 | 29 | 1 | 109 / 103 |
| seed 2 | 18 | 23 | 3 | 110 / 99 |
| (c) automatic choice of three | 18 | 22 | 1 | 115 / 105 |

(c) minus (a), judged by the other cuts and not by the reading that chose: any ending 22 vs 24, -6.1 points [-15.6, 0.0]; tanween 18 vs 20, -6.1 [-18.8, 0.0].
**Verdict by the written rule: (c) NOT accepted**, the interval doesn't exclude zero. Its other two conditions hold (no extra missing word; exact words +1.7 and -0.8 points).

20 of the 33 target words carry an ending in all three seeds, so choosing between seeds can't remove them.
Arm (b), another cut of Khaled's recording as reference: NOT run. Rating the cuts needs the original recording to leave the PC, or the model (0.9 GB) on the PC; neither is approved.

## Reading
- Many of these endings are correct connected MSA in mid-sentence («نوعٍ آخر», «بشكلٍ مذهلٍ»), so the count is "endings pronounced", not "errors". Hamza prefers a natural reading with fewer of them.
- The measure slightly over-counts endings (91.2% specificity on natural speech).
- Small sample: 18 sentences.

# مصفوفة التقييم الحالية للمشروع (2026-12-20، حُدّثت 2026-12-21 بنتائج الطور 0، و2026-12-22 بنتائج AED_Bench_test_v1، و2026-12-26 و2026-12-27 بنتائج صوت خالد، و2026-12-31 بنتيجة S02 بعد Demucs، و2027-01-01 باختيار الصوت)

> مولَّدة آلياً من `evaluation_matrix.csv` بالأمر:
> `python -m eval_framework.cli matrix evaluation_matrix.csv --md body.md`
> المصفوفة **لا تحتوي أي رقم جديد**: كل قيمة منقولة من ملف موثّق. ما لم يُقَس مكتوب «not_measured» بلا قيمة. التحقق الآلي يرفض أي قيمة بلا مصدر.

## مفتاح المصادر
- `repo:` مستودع AI-Dubbing-Project (فرع main عند 336141d).
- `repo2:` مستودع arabic-video-dubbing.
- `pc:` مجلد المشروع على جهاز صاحب المشروع `F:\مشروع تخرج 2\` (قُرئ في 2026-12-20؛ المسارات بعد إعادة تنظيم المجلد في اليوم نفسه، والمجلدات المذكورة `evaluation/` و`S05_work/` و`docs/project_management/` لم تُنقل).

## مفتاح الحالة والحكم
- **measured**: رقم من تشغيل موثّق. **pilot**: تجربة أولية، ليست نتيجة، ولا تحسم معياراً. **invalid**: رقم موجود لكنه غير صالح للاستعمال (السبب في الملاحظات). **not_measured**: لم يُقَس.
- **criterion_type**: preserved (معيار محفوظ من المشروع)، published (منشور)، proposed (مقترح، غير معتمد)، none.
- **verdict**: met، not_met، undetermined، n/a.

## الملخص
| الحالة | العدد |
|---|---|
| measured | 132 |
| pilot | 57 |
| invalid | 3 |
| not_measured | 20 |
| **المجموع** | **212** |

| الحكم على المعايير | العدد |
|---|---|
| متحقق (met) | 21 |
| غير متحقق (not_met) | 24 |
| غير محسوم (undetermined) | 36 |

الأسطر التي حُسبت أو حُدّثت في الطور 0 تذكر في مصدرها سكربتاً من `phase0/`؛ التفاصيل في `PHASE0_RESULTS.md`.

## الجدول

### S01 استخراج الصوت

| المقياس | البيانات | النظام | القيمة | CI95 | n | الحالة | المعيار | نوعه | الحكم | المصدر | ملاحظات |
|---|---|---|---|---|---|---|---|---|---|---|---|
| حالات ناجحة | AED_Bench (حقيقي) | v2 | 7/12 | [0.32, 0.81] Wilson | 12 | measured | كل فشل مفسَّر | preserved | not_met | pc:evaluation/S01/reports/S01_REPORT.md | الأصل 2/12؛ فشل identity_srr في EDU002/EDU004 مفسَّر في الطور 0 (E0.4) كأثر قياس، والحالة تبقى FAIL |
| حالات ناجحة | AETS_holdout_v1 (اصطناعي) | v2 | 19/20 | [0.76, 0.99] Wilson | 20 | measured | — | none | n/a | pc:evaluation/S01/reports/S01_REPORT.md | الأصل 5/20 |
| حالات ناجحة | AETS_v1 (اصطناعي) | v2 | 26/26 | [0.87, 1.00] Wilson | 26 | measured | — | none | n/a | pc:evaluation/S01/reports/S01_REPORT.md | الأصل 10/26 |
| أقصى إزاحة A/V (ms) | AED_Bench (حقيقي) | v2 | 0.04 |  |  | measured | ≤ 1 ms | preserved | met | pc:evaluation/S01/reports/S01_REPORT.md | الأصل حتى 66 ms |
| SRR مرجع المقيّم مقابل الصوت المفكوك المتصل (dB) | EDU002 (حقيقي) | مرجع evaluate_s01_v2 | 14.4–18.3 |  | 3 | measured | — | none | n/a | evaluation_framework/phase0/e04_s01_identity_srr.py | 3 نوافذ؛ يفسّر فشل identity_srr (عتبة 20 dB) كأثر قياس |
| SRR مرجع المقيّم مقابل الصوت المفكوك المتصل (dB) | EDU004 (حقيقي) | مرجع evaluate_s01_v2 | 9.5–15.2 |  | 3 | measured | — | none | n/a | evaluation_framework/phase0/e04_s01_identity_srr.py | 3 نوافذ؛ ffmpeg 6.1.1 (الجهاز 9.0.1) |
| SRR مخرج v2 مقابل الصوت المفكوك المتصل (dB) | EDU002+EDU004 (حقيقي) | v2 (أُعيد توليده) | 19.5–53.5 |  | 6 | measured | — | none | n/a | evaluation_framework/phase0/e04_s01_identity_srr.py | إزاحة ثابتة 21.33 ms؛ 4/6 نوافذ ≥ 50 dB؛ الباقي أثر aresample async على الأرجح |

### S02 تنظيف الكلام

| المقياس | البيانات | النظام | القيمة | CI95 | n | الحالة | المعيار | نوعه | الحكم | المصدر | ملاحظات |
|---|---|---|---|---|---|---|---|---|---|---|---|
| SI-SDR أفضل validation (dB) | VoiceBank-DEMAND validation | DualStreamResUNet | 15.96 |  |  | measured |  | none | n/a | repo2:notebooks/experiments/speech_noise_separation_Model.ipynb | الحقبة 49 من 50 |
| PESQ-WB | VoiceBank-DEMAND test (أول 100 من 824) | best_model_new.pth | 2.6918 |  | 100 | pilot |  | none | undetermined | repo2:notebooks/experiments/speech_noise_separation_Model.ipynb (خلية 38) | أول 100 فقط |
| STOI | VoiceBank-DEMAND test (أول 100 من 824) | best_model_new.pth | 0.9385 |  | 100 | pilot |  | none | undetermined | repo2:notebooks/experiments/speech_noise_separation_Model.ipynb (خلية 38) |  |
| SI-SDR (dB) | VoiceBank-DEMAND test (أول 100 من 824) | best_model_new.pth | 20.27 |  | 100 | pilot |  | none | undetermined | repo2:notebooks/experiments/speech_noise_separation_Model.ipynb (خلية 38) |  |
| DNSMOS OVRL | VoiceBank-DEMAND test (أول 100) | best_model_new.pth | 3.0857 |  | 100 | invalid |  | none | n/a | repo2:notebooks/experiments/speech_noise_separation_Model.ipynb (خلية 38) | معالجة مسبقة غير رسمية: غير صالح للمقارنة |
| WER (مرجع Whisper-base) | VoiceBank-DEMAND test (أول 100) | best_model_new.pth | 0.0219 |  | 100 | invalid |  | none | n/a | repo2:notebooks/experiments/speech_noise_separation_Model.ipynb (خلية 38) | المرجع آلي لا بشري؛ المشوَّش 0.0241 |
| ΔWER بمرجع بشري (نقطة) | AED_Bench_test_v1 test (15 محاضرة) | مع S02 ناقص بدونه، Whisper large-v3 CPU | +0.85 | [-0.01, 1.64] | 15 | measured | انخفاض دالّ وعدم ارتفاع على النظيف | preserved | not_met | evaluation_framework/s02_wer/S02_WER_RESULTS.md | 7.40% ← 8.25%؛ S02 على الصوت الأصلي لا بعد Demucs؛ محاضرات نظيفة |
| ΔWER، عدم دونية (نقطة) | AED_Bench_test_v1 test (15 محاضرة) | مع S02 ناقص بدونه، Whisper large-v3 CPU | +0.85 | [-0.01, 1.64] | 15 | measured | ≤ 0 والحد الأعلى ≤ +0.5 | proposed | not_met | evaluation_framework/s02_wer/S02_WER_RESULTS.md | بتجميع الكلمات +1.01 [0.15, 1.74]؛ S02 على الصوت الأصلي لا بعد Demucs؛ محاضرات نظيفة |
| ΔWER بمرجع بشري (نقطة) | AED_Bench_test_v1 calibration (5 محاضرات) | مع S02 ناقص بدونه، Whisper large-v3 CPU | +3.15 | [-0.09, 6.39] | 5 | measured |  | none | n/a | evaluation_framework/s02_wer/S02_WER_RESULTS.md | 9.58% ← 12.73%؛ S02 على الصوت الأصلي لا بعد Demucs؛ محاضرات نظيفة |
| ΔWER بمرجع بشري (نقطة) | AED_Bench_test_v1 calibration + ضجيج وردي 10 dB (5 محاضرات) | مع S02 ناقص بدونه، Whisper large-v3 CPU | +4.05 | [1.42, 6.69] | 5 | pilot |  | none | n/a | evaluation_framework/s02_wer/S02_WER_RESULTS.md | 11.05% ← 15.10%؛ استكشافي؛ الضجيج وحده رفع WER ‏+1.48 [-0.71, 3.67]؛ ليس بعد Demucs |
| ΔWER بعد Demucs، موضعه الحقيقي (نقطة) | AED_Bench_test_v1 test (15 محاضرة) | Demucs ثم S02 ناقص Demucs، Whisper large-v3 CPU | +0.69 | [0.07, 1.39] | 15 | measured | انخفاض دالّ وعدم ارتفاع على النظيف | preserved | not_met | evaluation_framework/s02_wer/S02_WER_RESULTS.md | 7.21% ← 7.90%؛ القاعدة مكتوبة قبل التشغيل: يضر في موضعه؛ الأثر صغير؛ محاضرات نظيفة |
| ΔWER بعد Demucs، عدم دونية (نقطة) | AED_Bench_test_v1 test (15 محاضرة) | Demucs ثم S02 ناقص Demucs، Whisper large-v3 CPU | +0.69 | [0.07, 1.39] | 15 | measured | ≤ 0 والحد الأعلى ≤ +0.5 | proposed | not_met | evaluation_framework/s02_wer/S02_WER_RESULTS.md | بتجميع الكلمات +0.80 [0.09, 1.53] |
| ΔWER بعد Demucs (نقطة) | AED_Bench_test_v1 calibration (5 محاضرات) | Demucs ثم S02 ناقص Demucs، Whisper large-v3 CPU | +2.29 | [0.39, 4.20] | 5 | measured |  | none | n/a | evaluation_framework/s02_wer/S02_WER_RESULTS.md | 9.94% ← 12.24%؛ للعلم فقط |
| ΔWER بمرجع بشري على محاضرات | محاضرات فيها ضجيج حقيقي | S02 |  |  |  | not_measured | انخفاض دالّ وعدم ارتفاع على النظيف | preserved | undetermined |  | لم يُقس؛ الضجيج المضاف 10 dB في الصف السابق |

### S03 فصل الكلام

| المقياس | البيانات | النظام | القيمة | CI95 | n | الحالة | المعيار | نوعه | الحكم | المصدر | ملاحظات |
|---|---|---|---|---|---|---|---|---|---|---|---|
| SI-SDRi متوسط (dB) | EVAL_clips_v1 موسيقى 0 dB | Demucs | 16.61 | [15.31, 17.54] cluster(6 videos) | 18 | measured | > 0 بفاصل ثقة لكل شرط | preserved | met | pc:evaluation/S03/reports/S03_REPORT_v1.md; phase0/e05_s03_ci.py on S03/runs/baseline_htdemucs_v1/results.json | الوسيط 17.26 [16.87, 17.60]؛ الحالة السالبة الوحيدة EDU002_c3 (عدا موسيقى 0 dB) |
| SI-SDRi متوسط (dB) | EVAL_clips_v1 موسيقى 10 dB | Demucs | 11.28 | [9.23, 12.82] cluster(6 videos) | 18 | measured | > 0 بفاصل ثقة لكل شرط | preserved | met | pc:evaluation/S03/reports/S03_REPORT_v1.md; phase0/e05_s03_ci.py on S03/runs/baseline_htdemucs_v1/results.json | الوسيط 12.49 [11.61, 13.08]؛ الحالة السالبة الوحيدة EDU002_c3 (عدا موسيقى 0 dB) |
| SI-SDRi متوسط (dB) | EVAL_clips_v1 pink 0 dB | Demucs | 10.46 | [9.58, 11.25] cluster(6 videos) | 18 | measured | > 0 بفاصل ثقة لكل شرط | preserved | met | pc:evaluation/S03/reports/S03_REPORT_v1.md; phase0/e05_s03_ci.py on S03/runs/baseline_htdemucs_v1/results.json | الوسيط 11.30 [10.20, 11.81]؛ الحالة السالبة الوحيدة EDU002_c3 (عدا موسيقى 0 dB) |
| SI-SDRi متوسط (dB) | EVAL_clips_v1 pink 10 dB | Demucs | 6.30 | [4.61, 7.91] cluster(6 videos) | 18 | measured | > 0 بفاصل ثقة لكل شرط | preserved | met | pc:evaluation/S03/reports/S03_REPORT_v1.md; phase0/e05_s03_ci.py on S03/runs/baseline_htdemucs_v1/results.json | الوسيط 7.92 [4.41, 8.67]؛ الحالة السالبة الوحيدة EDU002_c3 (عدا موسيقى 0 dB) |
| تسرّب الكلام إلى no_vocals (وسيط dB) | EVAL_clips_v1 كلام نظيف (none) | Demucs | -38.0 |  | 18 | measured | ≤ −20 dB في ≥ 95% من المقاطع | preserved | not_met | pc:evaluation/S03/reports/S03_REPORT_v1.md; phase0/e05_s03_ci.py | 17/18 = 94.4% ≤ −20 dB (Wilson [0.74, 0.99])؛ الاستثناء EDU002_c3 = −7.0 dB. التقرير الأصلي حكم PASS؛ بنص المعيار (≥ 95%) لا يتحقق بفارق مقطع واحد |
| تسرّب (dB) | Wikimedia no_vocals | Demucs | -16.7 |  |  | measured |  | none | n/a | pc:evaluation/S03/reports/S03_REPORT_v1.md | مستوى no_vocals نسبةً للأصل على مقاطع حقيقية: يشمل الخلفية الحقيقية، فليس تسرّباً صافياً |
| تسرّب مسموع (3 مستمعين) | EVAL_clips_v1 | Demucs |  |  |  | not_measured | 0 مقاطع | preserved | undetermined |  |  |
| RTF (CPU) | EVAL_clips_v1 | Demucs | 2–3.6 |  |  | invalid | جهاز غير مشغول | preserved | not_met | pc:evaluation/S03/reports/S03_REPORT_v1.md | ملوّث بتشغيلات متوازية |
| مقاطع حقيقية يتعرّف فيها Whisper على كلمات في no_vocals | EVAL_clips_v1 حقيقي | Demucs | 18/36 | [0.34, 0.66] Wilson | 36 | measured | 0 مقاطع بكلام مفهوم (استماع) | preserved | undetermined | pc:evaluation/S03/runs/baseline_htdemucs_v1/results.json; phase0/e05_s03_ci.py | مقياس ملوّث بهلوسة Whisper (تقرير S03)؛ الأعلى: EDU006_c1 75، EDU005_c1 63، EDU003 43–56، EDU010_c3 42 كلمة متماسكة؛ يحتاج استماعاً |
| ΔWER، عدم دونية (نقطة) | AED_Bench_test_v1 test (15 محاضرة) | Demucs ناقص الأصلي، Whisper large-v3 CPU | -0.19 | [-0.69, 0.16] | 15 | measured | ≤ 0 والحد الأعلى ≤ +0.5 | proposed | met | evaluation_framework/s02_wer/S02_WER_RESULTS.md | 7.40% ← 7.21%؛ لا تحسّن مثبت، ولا ضرر يتجاوز الهامش المقترح |

### S04 التفريغ

| المقياس | البيانات | النظام | القيمة | CI95 | n | الحالة | المعيار | نوعه | الحكم | المصدر | ملاحظات |
|---|---|---|---|---|---|---|---|---|---|---|---|
| WER | EDU001+EDU003 (4,013 كلمة) | Whisper large-v3 | 7.0% | [5.3%, 9.3%] bootstrap(6 windows) | 4013 | measured | ≤ 10% والحد الأعلى لـ CI95 ≤ 12% | preserved | undetermined | pc:evaluation/S04/reports/S04_REPORT_v1.md; phase0/e01_s04_ci.py on S04/runs/baseline_whisper_v1/results.json | الحد الأعلى ≤ 12% على مستوى النافذة؛ مستوى المحاضرة مستحيل بمحاضرتين؛ المرجع ترجمات بشرية مضمّنة |
| WER | EDU001+EDU003 (4,013 كلمة) | Whisper medium | 6.4% | [4.4%, 8.7%] bootstrap(6 windows) | 4013 | measured | ≤ 10% والحد الأعلى لـ CI95 ≤ 12% | preserved | undetermined | pc:evaluation/S04/reports/S04_REPORT_v1.md; phase0/e01_s04_ci.py on S04/runs/baseline_whisper_v1/results.json | الحد الأعلى ≤ 12% على مستوى النافذة؛ مستوى المحاضرة مستحيل بمحاضرتين؛ المرجع ترجمات بشرية مضمّنة |
| WER | EDU001+EDU003 (4,013 كلمة) | Whisper small | 8.6% | [6.5%, 11.1%] bootstrap(6 windows) | 4013 | measured | ≤ 10% والحد الأعلى لـ CI95 ≤ 12% | preserved | undetermined | pc:evaluation/S04/reports/S04_REPORT_v1.md; phase0/e01_s04_ci.py on S04/runs/baseline_whisper_v1/results.json | الحد الأعلى ≤ 12% على مستوى النافذة؛ مستوى المحاضرة مستحيل بمحاضرتين؛ المرجع ترجمات بشرية مضمّنة |
| RTF (CPU) | EDU001+EDU003 | Whisper large-v3 | 2.50 |  |  | measured |  | none | n/a | pc:evaluation/S04/reports/S04_REPORT_v1.md | small 1.21، medium 1.51 |
| DER | — | — |  |  |  | not_measured | ≤ 15% (مبدئي) | preserved | undetermined |  |  |
| دقة الجنس | — | — |  |  |  | not_measured | ≥ 95% | preserved | undetermined |  |  |
| حلقات الهلوسة | AED_Bench_test_v1 test (15 محاضرة) | Whisper large-v3 | 0 |  | 15 محاضرة | measured | 0 | preserved | met | pc:datasets/AED_Bench_test_v1/runs/dub_v1/gap_fill_v1 | كشف آلي بقاعدة مجمّدة؛ والمعايرة 0 من 5 أيضاً |
| خطأ حدود الكلمات | — | — |  |  |  | not_measured | وسيط ≤ 50 ms، p95 ≤ 200 ms | proposed | n/a |  |  |
| ΔWER large-v3 − medium | EDU001+EDU003 | Whisper | +0.6 نقطة | [-0.5, +1.5] bootstrap(6 windows) | 4013 | measured |  | none | n/a | phase0/e01_s04_ci.py | غير دالّ؛ medium − small = −2.2 [−2.9، −1.5] دالّ |
| WER | AED_Bench_test_v1 test (15 محاضرة) | Whisper large-v3 | 7.4% | [6.0%, 8.8%] cluster(15 lectures) | 15 محاضرة | measured | ≤ 10% والحد الأعلى لـ CI95 ≤ 12% | preserved | met | pc:datasets/AED_Bench_test_v1/runs/asr_baseline_v1/RESULTS.md | متوسط المقاطع؛ المجمّع 7.3% [6.1، 8.7]؛ لا يُدمج مع EDU ولا يُقارن به مباشرة |
| WER | AED_Bench_test_v1 calibration (5 محاضرات) | Whisper large-v3 | 9.6% | [7.6%, 12.5%] cluster(5 lectures) | 5 محاضرات | measured | ≤ 10% والحد الأعلى لـ CI95 ≤ 12% | preserved | undetermined | pc:datasets/AED_Bench_test_v1/runs/asr_baseline_v1/RESULTS.md | مجموعة معايرة لا تحسم المعيار؛ الحد الأعلى 12.5% يتجاوز 12% |
| CER | AED_Bench_test_v1 test (15 محاضرة) | Whisper large-v3 | 5.8% | [4.4%, 7.4%] cluster(15 lectures) | 15 محاضرة | measured |  | none | n/a | pc:datasets/AED_Bench_test_v1/runs/asr_baseline_v1/RESULTS.md |  |

### S05 الترجمة (المسار أ)

| المقياس | البيانات | النظام | القيمة | CI95 | n | الحالة | المعيار | نوعه | الحكم | المصدر | ملاحظات |
|---|---|---|---|---|---|---|---|---|---|---|---|
| قبول البوابة | محاضرة واحدة، 41 وحدة | final_v1 | 90.2% |  | 41 | measured |  | none | n/a | repo:translation/docs/FINAL_REPORT.md; repo:translation/docs/EVALUATION.md | التقييم ev_20261124T091231Z_baseline_same_gate |
| MetricX-24 QE متوسط | محاضرة واحدة، 41 وحدة | final_v1 | 3.22 |  | 41 | measured | ≤ 5 لكل وحدة | preserved | n/a | repo:translation/docs/FINAL_REPORT.md | التقييم ev_20261124T091231Z_baseline_same_gate |
| قبول البوابة | محاضرة واحدة، 41 وحدة | S7 | 87.8% |  | 41 | measured |  | none | n/a | repo:translation/docs/FINAL_REPORT.md; repo:translation/docs/EVALUATION.md | التقييم ev_20261124T091231Z_baseline_same_gate |
| MetricX-24 QE متوسط | محاضرة واحدة، 41 وحدة | S7 | 2.43 |  | 41 | measured | ≤ 5 لكل وحدة | preserved | n/a | repo:translation/docs/FINAL_REPORT.md | التقييم ev_20261124T091231Z_baseline_same_gate |
| قبول البوابة | محاضرة واحدة، 41 وحدة | HY-MT1.5-7B | 73.2% |  | 41 | measured |  | none | n/a | repo:translation/docs/FINAL_REPORT.md; repo:translation/docs/EVALUATION.md | التقييم ev_20261124T091231Z_baseline_same_gate |
| MetricX-24 QE متوسط | محاضرة واحدة، 41 وحدة | HY-MT1.5-7B | 2.70 |  | 41 | measured | ≤ 5 لكل وحدة | preserved | n/a | repo:translation/docs/FINAL_REPORT.md | التقييم ev_20261124T091231Z_baseline_same_gate |
| قبول البوابة | محاضرة واحدة، 41 وحدة | Gemini 3.5 Flash Lite | 61.0% |  | 41 | measured |  | none | n/a | repo:translation/docs/FINAL_REPORT.md; repo:translation/docs/EVALUATION.md | التقييم ev_20261124T091231Z_baseline_same_gate |
| MetricX-24 QE متوسط | محاضرة واحدة، 41 وحدة | Gemini 3.5 Flash Lite | 4.08 |  | 41 | measured | ≤ 5 لكل وحدة | preserved | n/a | repo:translation/docs/FINAL_REPORT.md | التقييم ev_20261124T091231Z_baseline_same_gate |
| قبول البوابة | محاضرة واحدة، 41 وحدة | NLLB-3.3B | 51.2% |  | 41 | measured |  | none | n/a | repo:translation/docs/FINAL_REPORT.md; repo:translation/docs/EVALUATION.md | التقييم ev_20261124T091231Z_baseline_same_gate |
| MetricX-24 QE متوسط | محاضرة واحدة، 41 وحدة | NLLB-3.3B | 4.94 |  | 41 | measured | ≤ 5 لكل وحدة | preserved | n/a | repo:translation/docs/FINAL_REPORT.md | التقييم ev_20261124T091231Z_baseline_same_gate |
| قبول البوابة | محاضرة واحدة، 41 وحدة | Qwen3-8B | 46.3% |  | 41 | measured |  | none | n/a | repo:translation/docs/FINAL_REPORT.md; repo:translation/docs/EVALUATION.md | التقييم ev_20261124T091231Z_baseline_same_gate |
| MetricX-24 QE متوسط | محاضرة واحدة، 41 وحدة | Qwen3-8B | 4.21 |  | 41 | measured | ≤ 5 لكل وحدة | preserved | n/a | repo:translation/docs/FINAL_REPORT.md | التقييم ev_20261124T091231Z_baseline_same_gate |
| قبول البوابة | محاضرة واحدة، 41 وحدة | Qwen3-4B (خط الأساس) | 34.1% |  | 41 | measured |  | none | n/a | repo:translation/docs/FINAL_REPORT.md; repo:translation/docs/EVALUATION.md | التقييم ev_20261124T091231Z_baseline_same_gate |
| MetricX-24 QE متوسط | محاضرة واحدة، 41 وحدة | Qwen3-4B (خط الأساس) | 6.00 |  | 41 | measured | ≤ 5 لكل وحدة | preserved | n/a | repo:translation/docs/FINAL_REPORT.md | التقييم ev_20261124T091231Z_baseline_same_gate |
| قبول البوابة | محاضرة واحدة (تقييم 11-20) | Hy-MT2-7B | 70.7% |  | 41 | measured |  | none | n/a | repo:translation/docs/EVALUATION.md | QE 3.45؛ تقييم مختلف |
| المناطق الزمنية fits/speedup/too_long/too_short | محاضرة واحدة، 41 وحدة | final_v1 | 80.5/14.6/2.4/2.4% |  | 41 | measured | تسريع ≤ 1.25 | preserved | n/a | repo:translation/docs/FINAL_REPORT.md |  |
| فواصل ثقة بمستوى المحاضرة | محاضرة واحدة | final_v1 |  |  |  | not_measured | إلزامية | preserved | not_met |  | محاضرة واحدة لا تسمح بذلك |
| محكّم لغوي: ترتيب مقابل بلا ترتيب (فوز/خسارة/تعادل) | محاضرة واحدة | final_v1 rank | 14/2/2 |  |  | measured |  | none | n/a | repo:translation/docs/EVALUATION.md (سطر 67) | nemotron-3-ultra أعمى؛ دليل مساعد؛ المعنى 97.6 مقابل 88.8 |

### S05 الترجمة (WMT24++)

| المقياس | البيانات | النظام | القيمة | CI95 | n | الحالة | المعيار | نوعه | الحكم | المصدر | ملاحظات |
|---|---|---|---|---|---|---|---|---|---|---|---|
| chrF++ | WMT24++ speech، 111 مقطعاً | HY-MT1.5-7B | 45.37 |  | 111 | measured |  | none | n/a | repo:translation/docs/EVALUATION.md; repo:translation/docs/FINAL_REPORT.md | sacreBLEU 2.6.0 |
| BLEU | WMT24++ speech، 111 مقطعاً | HY-MT1.5-7B | 15.86 |  | 111 | measured |  | none | n/a | repo:translation/docs/EVALUATION.md |  |
| MetricX-24 ref | WMT24++ speech، 111 مقطعاً | HY-MT1.5-7B | 3.594 |  | 111 | measured |  | none | n/a | repo:translation/docs/FINAL_REPORT.md |  |
| LC@±10% | WMT24++ speech، 111 مقطعاً | HY-MT1.5-7B | 71.2% |  | 111 | measured | تعريف IWSLT 2022 | published | n/a | repo:translation/docs/EVALUATION.md | مؤشر ضعيف للتزامن (Brannon 2023) |
| chrF++ | WMT24++ speech، 111 مقطعاً | Hy-MT2-7B | 49.95 |  | 111 | measured |  | none | n/a | repo:translation/docs/EVALUATION.md; repo:translation/docs/FINAL_REPORT.md | sacreBLEU 2.6.0 |
| BLEU | WMT24++ speech، 111 مقطعاً | Hy-MT2-7B | 22.01 |  | 111 | measured |  | none | n/a | repo:translation/docs/EVALUATION.md |  |
| MetricX-24 ref | WMT24++ speech، 111 مقطعاً | Hy-MT2-7B | 3.658 |  | 111 | measured |  | none | n/a | repo:translation/docs/FINAL_REPORT.md |  |
| LC@±10% | WMT24++ speech، 111 مقطعاً | Hy-MT2-7B | 67.6% |  | 111 | measured | تعريف IWSLT 2022 | published | n/a | repo:translation/docs/EVALUATION.md | مؤشر ضعيف للتزامن (Brannon 2023) |
| chrF++ | WMT24++ speech، 111 مقطعاً | Qwen3-4B | 38.60 |  | 111 | measured |  | none | n/a | repo:translation/docs/EVALUATION.md; repo:translation/docs/FINAL_REPORT.md | sacreBLEU 2.6.0 |
| BLEU | WMT24++ speech، 111 مقطعاً | Qwen3-4B | 11.85 |  | 111 | measured |  | none | n/a | repo:translation/docs/EVALUATION.md |  |
| MetricX-24 ref | WMT24++ speech، 111 مقطعاً | Qwen3-4B | 8.56 |  | 111 | measured |  | none | n/a | repo:translation/docs/FINAL_REPORT.md |  |
| LC@±10% | WMT24++ speech، 111 مقطعاً | Qwen3-4B | 43.2% |  | 111 | measured | تعريف IWSLT 2022 | published | n/a | repo:translation/docs/EVALUATION.md | مؤشر ضعيف للتزامن (Brannon 2023) |
| ΔMetricX مقابل الأساس | WMT24++ speech | HY-MT1.5-7B − Qwen3-4B | 4.97 | [4.46, 5.47] | 111 | measured | CI لا يحتوي 0 | preserved | met | repo:translation/docs/FINAL_REPORT.md | أفضل في 107/111؛ paired bootstrap 2000 |
| ΔMetricX مقابل الأساس | WMT24++ speech | Hy-MT2-7B − Qwen3-4B | 4.90 | [4.40, 5.41] | 111 | measured | CI لا يحتوي 0 | preserved | met | repo:translation/docs/FINAL_REPORT.md | أفضل في 108/111 |
| ΔMetricX | WMT24++ speech | HY-MT1.5 − Hy-MT2 | 0.06 | [-0.14, 0.27] | 111 | measured | CI لا يحتوي 0 | preserved | not_met | repo:translation/docs/FINAL_REPORT.md | لا فرق دالّ |

### S05 الترجمة (المسار ب)

| المقياس | البيانات | النظام | القيمة | CI95 | n | الحالة | المعيار | نوعه | الحكم | المصدر | ملاحظات |
|---|---|---|---|---|---|---|---|---|---|---|---|
| أخطاء حرجة/كبيرة/صغيرة | 34 جملة test | A0 | 9/3/3 |  | 34 | measured | 0 أخطاء حرجة جديدة | preserved | undetermined | pc:S05_work/repo/evaluation/s05/REPORT_S05_ar.md | مراجعة نموذج لغوي لا بشر |
| أخطاء حرجة/كبيرة/صغيرة | 34 جملة test | L | 0/0/0 |  | 34 | measured | 0 أخطاء حرجة جديدة | preserved | undetermined | pc:S05_work/repo/evaluation/s05/REPORT_S05_ar.md | مراجعة نموذج لغوي لا بشر |
| سجل الأخطاء: حرجة/كبيرة | 18 حالة | A0 مقابل L9 | 9/4 مقابل 0/1 |  | 18 | measured | 0 أخطاء حرجة جديدة | preserved | undetermined | pc:S05_work/repo/evaluation/s05/REPORT_S05_ar.md | sign test p = 6.1e-5؛ مراجعة نموذج لغوي |
| مراجعة ChatGPT عمياء: الأفضل L/L9/متساوٍ | 109 وحدة | L مقابل L9 | 22/8/79 |  | 109 | measured |  | none | n/a | pc:S05_work/repo/evaluation/s05/chatgpt_review/chatgpt_review_result.json | sign test p = 0.016؛ L9 فيه خطأ كبير واحد |
| chrF++ | QED 200 | B0 / L | 37.36 / 37.17 |  | 200 | measured |  | none | n/a | pc:S05_work/repo/evaluation/s05/REPORT_S05_ar.md | Δ 0.19 أقل من عتبة Kocmi |
| COMET-22 | QED 200 | B0 / L | 0.8057 / 0.8040 |  | 200 | measured |  | none | n/a | pc:S05_work/repo/evaluation/s05/REPORT_S05_ar.md | L متقدم في 33% فقط من إعادات السحب |
| المعنى صحيح (مباشر/بنك/أصلي) | 13 فيديو، 104 وحدة | direct/bank/original | 89/88/55 | direct [0.79, 0.92]; bank [0.77, 0.91]; original [0.40, 0.65] cluster(13 videos) | 104 | measured |  | none | n/a | pc:S05_work/repo/evaluation/quality.json; phase0/e01_s05_quality.py | كلاهما 82/79/43؛ مباشر − أصلي في المعنى +32.7 نقطة [20.2، 46.2]؛ المقيّم غير مسجّل في الملف |
| دقة المصطلحات (بنك/مباشر/أصلي) | 31 مرساة | bank/direct/original | 25/25/17 |  | 31 | measured | ≥ 90% | proposed | n/a | pc:S05_work/repo/evaluation/term_quality.json |  |
| تغطية زمنية | test | L/L9 | 1450/1450 |  | 1450 | measured | 100% | preserved | met | pc:S05_work/repo/evaluation/s05/REPORT_S05_ar.md |  |
| حروف لاتينية + أرقام في نص النطق | test | L9_dub_spoken | 0 / 0 |  |  | measured | 0 و0 | preserved | met | pc:S05_work/repo/evaluation/s05/REPORT_S05_ar.md | L: 25–29% لاتيني |
| التكلفة الكلية للتجربة ($) | S05 | L + L9 | ≈12.7 |  |  | measured | من صفحة الأسعار بتاريخها | preserved | undetermined | pc:S05_work/repo/evaluation/s05/REPORT_S05_ar.md | L ≈ 1.80، L9 ≈ 10.5؛ لا تكلفة لكل دقيقة |
| كلفة الترجمة (فعلية) | AED_Bench_test_v1 (20 مقطعاً، ~300 ث لكل مقطع) | L9 (Claude Opus 5.5) | $10.34 |  | 20 مقطعاً | measured |  | none | n/a | pc:datasets/AED_Bench_test_v1/runs/dub_v1/RESULTS.md | 808k رمز إدخال و355k إخراج؛ 269 استدعاء منها 21 إعادة؛ السعر الرسمي 4$/20$ لكل مليون رمز في 2026-12-21 |
| ملاءمة النص ≤ ×1.20 عند 11.5 حرف/ث | AED_Bench_test_v1 test (15 محاضرة) | L9 | 98.9% | [98.3%, 99.6%] cluster(15 lectures) | 15 محاضرة | measured |  | none | n/a | pc:datasets/AED_Bench_test_v1/runs/dub_v1/RESULTS.md | تقدير من طول النص لا من صوت |

### S05 الترجمة

| المقياس | البيانات | النظام | القيمة | CI95 | n | الحالة | المعيار | نوعه | الحكم | المصدر | ملاحظات |
|---|---|---|---|---|---|---|---|---|---|---|---|
| MQM بشري | — | — |  |  |  | not_measured | 0 أخطاء حرجة | preserved | undetermined |  |  |

### S06 توليد الصوت

| المقياس | البيانات | النظام | القيمة | CI95 | n | الحالة | المعيار | نوعه | الحكم | المصدر | ملاحظات |
|---|---|---|---|---|---|---|---|---|---|---|---|
| قبول بوابة الصوت | محاضرة المسار أ، 41 وحدة | Habibi على نص S7 | 37/41 (90.2%) | [0.78, 0.96] Wilson | 41 | measured | CER ≤ 10% لكل وحدة | preserved | n/a | repo:translation/docs/EVALUATION.md | 40/41 تتسع؛ تداخل واحد tu_0014 |
| CER متوسط/وسيط | محاضرة المسار أ | Habibi على نص S7 | 3.2% / 2.2% |  | 41 | measured | ≤ 5% متوسط | preserved | undetermined | repo:translation/docs/EVALUATION.md (سطر 77) | E0.2: لا تعارض. الرقم 3.2% في ROADMAP هو وسيط تشغيل أكتوبر (HY-MT، سياسة 3 مناطق، متوسط 4.3%)؛ هذا تشغيل لاحق على نص S7 |
| CER متوسط | محاضرة واحدة | أفضل سياسة × HY-MT × Habibi | 4.3% |  |  | measured | ≤ 5% متوسط | preserved | undetermined | pc:evaluation/S06/reports/S06_REPORT_v1.md; pc:docs/academic/التقرير_الأكاديمي_النهائي.md (§6.4) | الوسيط 3.2%؛ 73.2% قبول |
| CER معايرة Whisper على كلام بشري | مقطع بشري | Whisper large-v3 | 1.9% |  |  | measured |  | none | n/a | repo:translation/docs/EVALUATION.md (سطر 45) |  |
| CER أرضية FLEURS | FLEURS ar | Whisper large-v3 | 7.6% |  |  | measured |  | none | n/a | pc:evaluation/S06/protocol/PROTOCOL_S06_v2.md | لا تُطرح (S06 v2) |
| CER / تشابه / UTMOS | أول 100 جملة، محاضرة واحدة | habibi_khaled | 4.1% / 0.66 / 3.29 |  | 100 | pilot | CER ≤ 5% متوسط | preserved | undetermined | pc:evaluation/S06/protocol/PROTOCOL_S06_v2.md (سطر 113) | تجريبي، ليس نتيجة |
| CER / تشابه / UTMOS | أول 100 جملة، محاضرة واحدة | xtts_asma | 4.6% / 0.56 / 3.37 |  | 100 | pilot | CER ≤ 5% متوسط | preserved | undetermined | pc:evaluation/S06/protocol/PROTOCOL_S06_v2.md (سطر 113) | تجريبي، ليس نتيجة |
| CER / تشابه / UTMOS | أول 100 جملة، محاضرة واحدة | xtts_khaled | 4.9% / 0.60 / 3.40 |  | 100 | pilot | CER ≤ 5% متوسط | preserved | undetermined | pc:evaluation/S06/protocol/PROTOCOL_S06_v2.md (سطر 113) | تجريبي، ليس نتيجة |
| CER / تشابه / UTMOS | أول 100 جملة، محاضرة واحدة | habibi_asma | 6.8% / 0.46 / 2.53 |  | 100 | pilot | CER ≤ 5% متوسط | preserved | undetermined | pc:evaluation/S06/protocol/PROTOCOL_S06_v2.md (سطر 113) | تجريبي، ليس نتيجة |
| CER / تشابه / UTMOS | أول 100 جملة، محاضرة واحدة | mms | 9.8% / — / 3.50 |  | 100 | pilot | CER ≤ 5% متوسط | preserved | undetermined | pc:evaluation/S06/protocol/PROTOCOL_S06_v2.md (سطر 113) | تجريبي، ليس نتيجة |
| MOS الطبيعية | — | — |  |  |  | not_measured | ≥ 3.5 والحد الأدنى لـ CI95 ≥ 3.0 | preserved | undetermined |  |  |
| أخطاء نطق الأرقام | AED_Bench_test_v1 test (15 محاضرة) | L9 + Habibi/khaled v2 | 11/122 مرشّحة (9.0%) | [3.4%, 18.1%] cluster(15 lectures) | 122 | measured | 0 | preserved | undetermined | pc:datasets/AED_Bench_test_v1/runs/dub_v1/gap_fill_v1 | مرشّحات من نص Whisper لم تُسمع؛ منها 3 فقط لا تظهر في MMS |
| فشل كارثي | AED_Bench_test_v1 test (15 محاضرة) | L9 + Habibi/khaled v1 | 3.5% (40 صامتة) |  | 1138 | measured | ≤ 1% | preserved | not_met | pc:datasets/AED_Bench_test_v1/runs/dub_v1/habibi_khaled/RESULTS.md | المقاطع الصامتة وحدها؛ أُصلحت في v2، ولم تُحسب أنواع الفشل الأخرى |
| التشغيل الكامل S06 v2 | — | 5 أنظمة |  |  |  | not_measured |  | none | n/a |  | معلّق على Colab، يشغّله صاحب المشروع |
| CER (رحلة ASR، متوسط) | AED_Bench_test_v1 test (15 محاضرة) | L9 + MMS-TTS | 12.1% | [10.3%, 13.9%] cluster(15 lectures) | 1138 | measured | ≤ 5% | preserved | not_met | pc:datasets/AED_Bench_test_v1/runs/dub_v1/RESULTS.md | MMS ليس صوت الإنتاج؛ raw CER بلا طرح أرضية ASR (الأرضية لم تُقَس هنا)؛ الوسيط 7.4% |
| CER (رحلة ASR، متوسط) | AED_Bench_test_v1 calibration (5 محاضرات) | L9 + MMS-TTS | 11.6% | [9.6%, 13.2%] cluster(5 lectures) | 355 | measured | ≤ 5% | preserved | not_met | pc:datasets/AED_Bench_test_v1/runs/dub_v1/RESULTS.md | MMS ليس صوت الإنتاج؛ raw CER بلا طرح أرضية ASR (الأرضية لم تُقَس هنا)؛ الوسيط 6.8% |
| CER (رحلة ASR، متوسط) | AED_Bench_test_v1 test (15 محاضرة) | L9 + Habibi/khaled (سرعة 1.0) | 11.2% | [8.3%, 14.0%] cluster(15 lectures) | 1138 | measured | ≤ 5% | preserved | not_met | pc:datasets/AED_Bench_test_v1/runs/dub_v1/habibi_khaled/RESULTS.md | بلا طرح أرضية؛ المدى بين المحاضرات 3.1% إلى 20.5% |
| CER (رحلة ASR، متوسط) | AED_Bench_test_v1 calibration (5 محاضرات) | L9 + Habibi/khaled (سرعة 1.0) | 10.5% | [8.0%, 13.2%] cluster(5 lectures) | 355 | measured | ≤ 5% | preserved | not_met | pc:datasets/AED_Bench_test_v1/runs/dub_v1/habibi_khaled/RESULTS.md | بلا طرح أرضية |
| CER (رحلة ASR، متوسط) | AED_Bench_test_v1 calibration (40 مقطعاً، 5 محاضرات) | L9 + Habibi/khaled speed=1.0 | 7.5% | [0.9%, 19.4%] cluster(5 lectures) | 40 | pilot |  | none | n/a | pc:datasets/AED_Bench_test_v1/runs/dub_v1/habibi_khaled_speed_pilot/RESULTS.md | تجربة اختيار سرعة؛ المقاطع الصامتة محسوبة؛ لم تُعتمد |
| CER (رحلة ASR، متوسط) | AED_Bench_test_v1 calibration (40 مقطعاً، 5 محاضرات) | L9 + Habibi/khaled speed=1.25 | 24.5% | [15.8%, 36.1%] cluster(5 lectures) | 40 | pilot |  | none | n/a | pc:datasets/AED_Bench_test_v1/runs/dub_v1/habibi_khaled_speed_pilot/RESULTS.md | تجربة اختيار سرعة؛ المقاطع الصامتة محسوبة؛ لم تُعتمد |
| CER (رحلة ASR، متوسط) | AED_Bench_test_v1 calibration (40 مقطعاً، 5 محاضرات) | L9 + Habibi/khaled speed=1.5 | 46.5% | [35.9%, 59.4%] cluster(5 lectures) | 40 | pilot |  | none | n/a | pc:datasets/AED_Bench_test_v1/runs/dub_v1/habibi_khaled_speed_pilot/RESULTS.md | تجربة اختيار سرعة؛ المقاطع الصامتة محسوبة؛ لم تُعتمد |
| CER (رحلة ASR، متوسط) | AED_Bench_test_v1 calibration (40 مقطعاً، 5 محاضرات) | L9 + Habibi/khaled speed=1.7 | 60.1% | [53.7%, 69.7%] cluster(5 lectures) | 40 | pilot |  | none | n/a | pc:datasets/AED_Bench_test_v1/runs/dub_v1/habibi_khaled_speed_pilot/RESULTS.md | تجربة اختيار سرعة؛ المقاطع الصامتة محسوبة؛ لم تُعتمد |
| CER (رحلة ASR، متوسط) | AED_Bench_test_v1 test (15 محاضرة) | L9 + Habibi/khaled v2 (إصلاح الصمت) | 5.1% | [3.9%, 6.5%] cluster(15 lectures) | 1138 | measured | ≤ 5% | preserved | not_met | pc:datasets/AED_Bench_test_v1/runs/dub_v1/habibi_khaled_v2_silence/RESULTS.md | بعدي؛ القيمة فوق الحد بعُشر نقطة والمجال يشمله |
| CER (رحلة ASR، متوسط) | AED_Bench_test_v1 calibration (5 محاضرات) | L9 + Habibi/khaled v2 (إصلاح الصمت) | 3.9% | [3.2%, 4.6%] cluster(5 lectures) | 355 | measured |  | none | n/a | pc:datasets/AED_Bench_test_v1/runs/dub_v1/habibi_khaled_v2_silence/RESULTS.md | بعدي؛ اختير العلاج على هذه المجموعة فلا حكم |
| CER (رحلة ASR، متوسط) | AED_Bench_test_v1 test (15 محاضرة) | L9 مصحّح v3 + Habibi/khaled v3 (إصلاح الكلمات) | 3.3% | [2.4%, 4.2%] cluster(15 lectures) | 1138 | measured | ≤ 5% | preserved | undetermined | project-files:evaluation_framework/khaled_v3_repair/BEFORE_AFTER.md | بعدي، والاختيار بمفرّغ آلي ثم القياس بـ Whisper؛ الفرق عن v2: −1.88 نقطة [−2.40، −1.39]؛ الاختيار بـ Whisper وحده (انحراف معلن) |
| CER (رحلة ASR، متوسط) | AED_Bench_test_v1 calibration (5 محاضرات) | L9 مصحّح v3 + Habibi/khaled v3 (إصلاح الكلمات) | 2.1% | [1.2%, 2.9%] cluster(5 lectures) | 355 | measured |  | none | n/a | project-files:evaluation_framework/khaled_v3_repair/BEFORE_AFTER.md | بعدي؛ الفرق عن v2: −1.86 نقطة [−2.54، −1.42]؛ الاختيار بـ Whisper وحده (انحراف معلن) |
| CER (رحلة ASR، متوسط) | AED_Bench_test_v1 calibration (40 مقطعاً، 5 محاضرات) | L9 + Habibi/khaled (نافذة ≥ 1.5 ث) | 1.5% | [0.7%, 2.6%] cluster(5 lectures) | 40 | pilot |  | none | n/a | pc:datasets/AED_Bench_test_v1/runs/dub_v1/habibi_refpace_pilot/RESULTS.md | تجربة سرعة المرجع؛ ليست اختياراً لصوت النشر |
| CER (رحلة ASR، متوسط) | AED_Bench_test_v1 calibration (40 مقطعاً، 5 محاضرات) | L9 + Habibi/fleurs54 | 2.9% | [2.2%, 3.6%] cluster(5 lectures) | 40 | pilot |  | none | n/a | pc:datasets/AED_Bench_test_v1/runs/dub_v1/habibi_refpace_pilot/RESULTS.md | تجربة سرعة المرجع؛ ليست اختياراً لصوت النشر |
| CER (رحلة ASR، متوسط) | AED_Bench_test_v1 calibration (40 نصاً رئيسياً، تجربة الاستنساخ، 5 محاضرات) | L9 + Habibi/khaled v2 | 4.5% | [2.6%, 6.5%] cluster(5 lectures) | 40 | pilot |  | none | n/a | repo:evaluation_framework/TEST_V1_RESULTS.md §2.8 | GPU؛ النصوص ليست نصوص تجارب السرعة |
| CER (رحلة ASR، متوسط) | AED_Bench_test_v1 calibration (40 نصاً رئيسياً، تجربة الاستنساخ، 5 محاضرات) | L9 + SILMA/ASC | 5.0% | [3.3%, 6.7%] cluster(5 lectures) | 40 | pilot |  | none | n/a | repo:evaluation_framework/TEST_V1_RESULTS.md §2.8 | CPU؛ ليس اختياراً لصوت النشر |
| CER (رحلة ASR، متوسط) | AED_Bench_test_v1 calibration (40 نصاً رئيسياً، تجربة الاستنساخ، 5 محاضرات) | L9 + Habibi/ASC | 7.4% | [2.4%, 14.0%] cluster(5 lectures) | 40 | pilot |  | none | n/a | repo:evaluation_framework/TEST_V1_RESULTS.md §2.8 | مصحّح 2026-12-27 (تجهيز النص، float، دون VAD)؛ القيمة الأولى 5.4% |
| CER (رحلة ASR، متوسط) | AED_Bench_test_v1 calibration (10 نصوص قصيرة، تجربة الاستنساخ، 5 محاضرات) | L9 + Habibi/khaled v2 | 12.6% | [2.5%, 23.8%] cluster(5 lectures) | 10 | pilot |  | none | n/a | repo:evaluation_framework/TEST_V1_RESULTS.md §2.8 | مع إصلاح النافذة 1.5 ث |
| CER (رحلة ASR، متوسط) | AED_Bench_test_v1 calibration (10 نصوص قصيرة، تجربة الاستنساخ، 5 محاضرات) | L9 + SILMA/ASC | 3.3% | [0.0%, 10.0%] cluster(5 lectures) | 10 | pilot |  | none | n/a | repo:evaluation_framework/TEST_V1_RESULTS.md §2.8 | صفر صامت |
| CER (رحلة ASR، متوسط) | AED_Bench_test_v1 calibration (10 نصوص قصيرة، تجربة الاستنساخ، 5 محاضرات) | L9 + Habibi/ASC | 39.1% | [4.6%, 90.5%] cluster(5 lectures) | 10 | pilot |  | none | n/a | repo:evaluation_framework/TEST_V1_RESULTS.md §2.8 | مصحّح؛ مقطع صامت من 10؛ دون إصلاح النافذة؛ القيمة الأولى 57.1% |
| CER (رحلة ASR، متوسط) | AED_Bench_test_v1 calibration (40 مقطعاً، 5 محاضرات) | L9 + Habibi/fleurs134 | 7.4% | [5.6%, 9.3%] cluster(5 lectures) | 40 | pilot |  | none | n/a | pc:datasets/AED_Bench_test_v1/runs/dub_v1/habibi_refpace_pilot/RESULTS.md | تجربة سرعة المرجع؛ ليست اختياراً لصوت النشر |
| CER (رحلة ASR، متوسط) | AED_Bench_test_v1 calibration (40 مقطعاً، 5 محاضرات) | L9 + Habibi/khaled مرجع ×1.2 | 3.6% | [2.0%, 5.0%] cluster(5 lectures) | 40 | pilot |  | none | n/a | pc:datasets/AED_Bench_test_v1/runs/dub_v1/habibi_khaled_fastref_pilot/RESULTS.md | مرجع مضغوط زمنياً؛ لم يُعتمد |
| CER (رحلة ASR، متوسط) | AED_Bench_test_v1 calibration (40 مقطعاً، 5 محاضرات) | L9 + Habibi/khaled مرجع ×1.35 | 3.2% | [2.0%, 4.5%] cluster(5 lectures) | 40 | pilot |  | none | n/a | pc:datasets/AED_Bench_test_v1/runs/dub_v1/habibi_khaled_fastref_pilot/RESULTS.md | مرجع مضغوط زمنياً؛ لم يُعتمد |
| CER (رحلة ASR، متوسط) | AED_Bench_test_v1 calibration (40 مقطعاً، 5 محاضرات) | L9 + Habibi/khaled مرجع ×1.5 | 3.5% | [3.2%, 3.8%] cluster(5 lectures) | 40 | pilot |  | none | n/a | pc:datasets/AED_Bench_test_v1/runs/dub_v1/habibi_khaled_fastref_pilot/RESULTS.md | مرجع مضغوط زمنياً؛ لم يُعتمد |
| CER (رحلة ASR، متوسط) | مقطع العرض ENG01 (مقطع واحد مواتٍ، 5:05) | L9 مقصّرة + khaled طبيعي، final_natural_v3 | 0.65% |  | 61 | pilot |  | none | n/a | pc:datasets/AED_Bench_test_v1/runs/demo_v1/final_natural_v3; project-files:demo_video/DEMO_FACTS.md | مقطع واحد مختار للعرض، ليس معدلاً ولا يُدمج مع test_v1؛ إعادات اختيرت بمفرّغ آلي فالرقم متفائل |
| كلمات ضائعة (مفرّغان) | مقطع العرض ENG01 (مقطع واحد مواتٍ، 5:05) | L9 مقصّرة + khaled طبيعي، final_natural_v3 | 0 من 353 |  | 61 | pilot |  | none | n/a | pc:datasets/AED_Bench_test_v1/runs/demo_v1/final_natural_v3; project-files:demo_video/DEMO_FACTS.md | مقطع واحد مختار للعرض، ليس معدلاً ولا يُدمج مع test_v1 |
| كلمات ذات حركات كُتبت كما هي (Whisper) | AED_Bench_test_v1 calibration (22 جملة فيها حركات) | L9 مصحّح v3 + Habibi/ASC، كما هي | 10/48 |  | 48 | pilot |  | none | n/a | evaluation_framework/naturalness_trial/PROTOCOL.md | بذرتان؛ متحدث غير خالد؛ تطابق الكتابة لا يثبت اللفظ |
| كلمات ذات حركات كُتبت كما هي (Whisper) | AED_Bench_test_v1 calibration (22 جملة فيها حركات) | L9 مصحّح v3 + Habibi/ASC، دون الحركات | 42/48 |  | 48 | pilot |  | none | n/a | evaluation_framework/naturalness_trial/PROTOCOL.md | بذرتان؛ متحدث غير خالد؛ تطابق الكتابة لا يثبت اللفظ |
| كلمات ذات حركات كُتبت كما هي (Whisper) | AED_Bench_test_v1 calibration (22 جملة فيها حركات) | L9 مصحّح v3 + Habibi/ASC، مدة مصحّحة | 16/48 |  | 48 | pilot |  | none | n/a | evaluation_framework/naturalness_trial/PROTOCOL.md | بذرتان؛ متحدث غير خالد؛ تطابق الكتابة لا يثبت اللفظ |
| كلمات ذات حركات كُتبت كما هي (wav2vec2) | AED_Bench_test_v1 calibration (22 جملة فيها حركات) | L9 مصحّح v3 + Habibi/ASC، كما هي | 9/48 |  | 48 | pilot |  | none | n/a | evaluation_framework/naturalness_trial/PROTOCOL.md | بذرتان؛ متحدث غير خالد؛ تطابق الكتابة لا يثبت اللفظ |
| كلمات ذات حركات كُتبت كما هي (wav2vec2) | AED_Bench_test_v1 calibration (22 جملة فيها حركات) | L9 مصحّح v3 + Habibi/ASC، دون الحركات | 35/48 |  | 48 | pilot |  | none | n/a | evaluation_framework/naturalness_trial/PROTOCOL.md | بذرتان؛ متحدث غير خالد؛ تطابق الكتابة لا يثبت اللفظ |
| كلمات ذات حركات كُتبت كما هي (wav2vec2) | AED_Bench_test_v1 calibration (22 جملة فيها حركات) | L9 مصحّح v3 + Habibi/ASC، مدة مصحّحة | 8/48 |  | 48 | pilot |  | none | n/a | evaluation_framework/naturalness_trial/PROTOCOL.md | بذرتان؛ متحدث غير خالد؛ تطابق الكتابة لا يثبت اللفظ |
| كلمات ذات حركات كُتبت كما هي (Whisper) | AED_Bench_test_v1 calibration (22 جملة فيها حركات) | L9 مصحّح v3 + Habibi/خالد، الحركات كما هي (v3) | 6/24 |  | 24 | pilot |  | none | n/a | evaluation_framework/naturalness_trial/F2_F3_RESULTS.md | بذرة واحدة، GPU؛ F2 غير مقبول قبل إعادة المحاولة المخططة (كلمة ضائعة واحدة) ومقبول بعدها |
| كلمات ذات حركات كُتبت كما هي (Whisper) | AED_Bench_test_v1 calibration (22 جملة فيها حركات) | L9 مصحّح v3 + Habibi/خالد، دون الحركات (F2) | 21/24 |  | 24 | pilot |  | none | n/a | evaluation_framework/naturalness_trial/F2_F3_RESULTS.md | بذرة واحدة، GPU؛ F2 غير مقبول قبل إعادة المحاولة المخططة (كلمة ضائعة واحدة) ومقبول بعدها |
| كلمات ذات حركات كُتبت كما هي (Whisper) | AED_Bench_test_v1 calibration (22 جملة فيها حركات) | L9 مصحّح v3 + Habibi/خالد، الحركات عند الحاجة (F3) | 13/24 |  | 24 | pilot |  | none | n/a | evaluation_framework/naturalness_trial/F2_F3_RESULTS.md | بذرة واحدة، GPU؛ F2 غير مقبول قبل إعادة المحاولة المخططة (كلمة ضائعة واحدة) ومقبول بعدها |
| كلمات ذات حركات كُتبت كما هي (wav2vec2) | AED_Bench_test_v1 calibration (22 جملة فيها حركات) | L9 مصحّح v3 + Habibi/خالد، الحركات كما هي (v3) | 5/24 |  | 24 | pilot |  | none | n/a | evaluation_framework/naturalness_trial/F2_F3_RESULTS.md | بذرة واحدة، GPU؛ F2 غير مقبول قبل إعادة المحاولة المخططة (كلمة ضائعة واحدة) ومقبول بعدها |
| كلمات ذات حركات كُتبت كما هي (wav2vec2) | AED_Bench_test_v1 calibration (22 جملة فيها حركات) | L9 مصحّح v3 + Habibi/خالد، دون الحركات (F2) | 20/24 |  | 24 | pilot |  | none | n/a | evaluation_framework/naturalness_trial/F2_F3_RESULTS.md | بذرة واحدة، GPU؛ F2 غير مقبول قبل إعادة المحاولة المخططة (كلمة ضائعة واحدة) ومقبول بعدها |
| كلمات ذات حركات كُتبت كما هي (wav2vec2) | AED_Bench_test_v1 calibration (22 جملة فيها حركات) | L9 مصحّح v3 + Habibi/خالد، الحركات عند الحاجة (F3) | 11/24 |  | 24 | pilot |  | none | n/a | evaluation_framework/naturalness_trial/F2_F3_RESULTS.md | بذرة واحدة، GPU؛ F2 غير مقبول قبل إعادة المحاولة المخططة (كلمة ضائعة واحدة) ومقبول بعدها |
| كلمات ذات حركات كُتبت كما هي (Whisper) | AED_Bench_test_v1 calibration (22 جملة فيها حركات) | L9 مصحّح v3 + Habibi Unified/ASC، كما هي | 12/24 |  | 24 | pilot |  | none | n/a | evaluation_framework/naturalness_trial/WAQF_PROTOCOL.md | بذرة واحدة؛ متحدث غير خالد |
| كلمات ذات حركات كُتبت كما هي (Whisper) | AED_Bench_test_v1 calibration (22 جملة فيها حركات) | L9 مصحّح v3 + Habibi Unified/ASC، دون الحركات | 23/24 |  | 24 | pilot |  | none | n/a | evaluation_framework/naturalness_trial/WAQF_PROTOCOL.md | بذرة واحدة؛ متحدث غير خالد |
| كلمات ذات حركات كُتبت كما هي (wav2vec2) | AED_Bench_test_v1 calibration (22 جملة فيها حركات) | L9 مصحّح v3 + Habibi Unified/ASC، كما هي | 6/24 |  | 24 | pilot |  | none | n/a | evaluation_framework/naturalness_trial/WAQF_PROTOCOL.md | بذرة واحدة؛ متحدث غير خالد |
| كلمات ذات حركات كُتبت كما هي (wav2vec2) | AED_Bench_test_v1 calibration (22 جملة فيها حركات) | L9 مصحّح v3 + Habibi Unified/ASC، دون الحركات | 18/24 |  | 24 | pilot |  | none | n/a | evaluation_framework/naturalness_trial/WAQF_PROTOCOL.md | بذرة واحدة؛ متحدث غير خالد |
| فرق الكلمات ذات النهاية المنطوقة (نقطة) | AED_Bench_test_v1 calibration (18 جملة، 33 كلمة) | Habibi/خالد، اختيار آلي بين 3 بذور ناقص البذرة 0 | -6.1 | [-15.6, 0.0] | 33 | pilot |  | none | n/a | evaluation_framework/naturalness_trial/KHALED_NAMAA_RESULTS.md | 22 مقابل 24؛ غير مقبول بقاعدة التجربة؛ كثير من النهايات فصحى صحيحة |
| فرق وسيط قفزة النغمة عند الوصل (نصف نغمة) | AED_Bench_test_v1 calibration (24 مجموعة، 3 محاضرات) | L9 مصحّح v3 + Habibi/خالد، جملة كاملة ناقص كل سطر وحده | -2.85 | [-6.6, 1.24] | 18 | pilot | المجال لا يشمل الصفر | proposed | n/a | evaluation_framework/naturalness_trial/ARM_C_RESULTS.md | المقياس الأساسي للذراع «ج»؛ غير مقبول بقاعدة التجربة؛ قيس عند 18 من 26 وصلة |
| فرق الكلمات الصحيحة (Whisper، نقطة) | AED_Bench_test_v1 calibration (24 مجموعة، 3 محاضرات) | L9 مصحّح v3 + Habibi/خالد، جملة كاملة ناقص كل سطر وحده | +5.6 | [1.1, 11.5] | 288 | pilot |  | none | n/a | evaluation_framework/naturalness_trial/ARM_C_RESULTS.md | GPU؛ wav2vec2: ‎-0.7 [-3.8, 2.4] |
| فرق CER (Whisper، نقطة) | AED_Bench_test_v1 calibration (24 مجموعة، 3 محاضرات) | L9 مصحّح v3 + Habibi/خالد، جملة كاملة ناقص كل سطر وحده | -1.16 | [-2.45, -0.08] | 24 | pilot |  | none | n/a | evaluation_framework/naturalness_trial/ARM_C_RESULTS.md | GPU؛ wav2vec2: ‎-1.05 [-1.96, -0.14] |
| مقاطع فيها كلمة ضائعة | AED_Bench_test_v1 test | L9 + Habibi/khaled v2 | 113/1138 (9.9%) |  | 1138 | measured |  | none | n/a | evaluation_framework/TEST_V1_RESULTS.md §2.6 و§2.10 | عدد مقاطع لا كلمات؛ آلي (Whisper) |
| مقاطع فيها كلمة ضائعة | AED_Bench_test_v1 calibration | L9 + Habibi/khaled v2 | 22/355 (6.2%) |  | 355 | measured |  | none | n/a | evaluation_framework/TEST_V1_RESULTS.md §2.6 و§2.10 | عدد مقاطع لا كلمات؛ آلي (Whisper) |
| مقاطع فيها كلمة ضائعة | AED_Bench_test_v1 test | L9 + Habibi/khaled v3 | 9/1138 (0.8%) |  | 1138 | measured |  | none | n/a | evaluation_framework/TEST_V1_RESULTS.md §2.6 و§2.10 | عدد مقاطع لا كلمات؛ آلي (Whisper)؛ بعدي |
| مقاطع فيها كلمة ضائعة | AED_Bench_test_v1 calibration | L9 + Habibi/khaled v3 | 4/355 (1.1%) |  | 355 | measured |  | none | n/a | evaluation_framework/TEST_V1_RESULTS.md §2.6 و§2.10 | عدد مقاطع لا كلمات؛ آلي (Whisper)؛ بعدي |
| فرق CER بعد قص صمت الأطراف (نقطة) | AED_Bench_test_v1 test (15 محاضرة) | L9 + Habibi/khaled v2 | -0.11 | [-0.50, 0.28] cluster(15 lectures) | 1138 | measured |  | none | n/a | pc:datasets/AED_Bench_test_v1/runs/dub_v1/edge_trim_v1/PART_C_TIMING.md | GPU int8_float16 على الطرفين؛ حد القبول المسبق للقص +0.5 محقق |
| CER (رحلة ASR، متوسط، GPU) | AED_Bench_test_v1 test (15 محاضرة) | L9 مصحّح v3 + Habibi/khaled v3 + قص صمت الأطراف | 3.14% | [2.24%, 4.32%] cluster(15 lectures) | 1138 | measured | ≤ 5% | preserved | undetermined | pc:datasets/AED_Bench_test_v1/runs/dub_v1/khaled_v3_repair/BEFORE_AFTER.md | بعدي؛ GPU int8_float16 فلا يقارن بأرقام CPU؛ الاختيار والقياس بـ Whisper نفسه |
| CER (رحلة ASR، متوسط، GPU) | AED_Bench_test_v1 calibration (5 محاضرات) | L9 مصحّح v3 + Habibi/khaled v3 + قص صمت الأطراف | 1.91% | [1.21%, 2.64%] cluster(5 lectures) | 355 | measured | ≤ 5% | preserved | undetermined | pc:datasets/AED_Bench_test_v1/runs/dub_v1/khaled_v3_repair/BEFORE_AFTER.md | بعدي؛ GPU int8_float16 فلا يقارن بأرقام CPU؛ الاختيار والقياس بـ Whisper نفسه |
| علامة اختيار الصوت (من 100) | VoiceSelect_v1، القسم A (50 جملة معايرة) | خالد على XTTS | 66.2 | [54.6, 76.2] | 50 | pilot |  | none | n/a | evaluation_framework/voice_selection/RESULTS.md | CER ‏2.35%؛ متوسط الرتبة 3.67 من 6 (مستمع واحد: صاحب المشروع)؛ بلا الاستماع 71.8؛ الأوزان اقتراحنا |
| علامة اختيار الصوت (من 100) | VoiceSelect_v1، القسم A (50 جملة معايرة) | الصوت المصمم DL (IndexTTS-2.5) | 62.2 | [50.3, 75.2] | 50 | pilot |  | none | n/a | evaluation_framework/voice_selection/RESULTS.md | CER ‏3.94%؛ متوسط الرتبة 1.00 من 6 (مستمع واحد: صاحب المشروع)؛ بلا الاستماع 51.3؛ الأوزان اقتراحنا |
| علامة اختيار الصوت (من 100) | VoiceSelect_v1، القسم A (50 جملة معايرة) | Royston Min على XTTS | 59.2 | [47.2, 70.0] | 50 | pilot |  | none | n/a | evaluation_framework/voice_selection/RESULTS.md | CER ‏2.74%؛ متوسط الرتبة 3.67 من 6 (مستمع واحد: صاحب المشروع)؛ بلا الاستماع 62.7؛ الأوزان اقتراحنا |
| علامة اختيار الصوت (من 100) | VoiceSelect_v1، القسم A (50 جملة معايرة) | Viktor Eka على XTTS | 58.8 | [48.3, 68.8] | 50 | pilot |  | none | n/a | evaluation_framework/voice_selection/RESULTS.md | CER ‏2.63%؛ متوسط الرتبة 4.17 من 6 (مستمع واحد: صاحب المشروع)؛ بلا الاستماع 65.1؛ الأوزان اقتراحنا |
| علامة اختيار الصوت (من 100) | VoiceSelect_v1، القسم A (50 جملة معايرة) | Supertonic 3 M4 | 54.4 | [43.5, 67.9] | 50 | pilot |  | none | n/a | evaluation_framework/voice_selection/RESULTS.md | CER ‏3.11%؛ متوسط الرتبة 3.50 من 6 (مستمع واحد: صاحب المشروع)؛ بلا الاستماع 55.7؛ الأوزان اقتراحنا |
| علامة اختيار الصوت (من 100) | VoiceSelect_v1، القسم A (50 جملة معايرة) | خالد على Habibi | 47.8 | [29.5, 65.8] | 50 | pilot |  | none | n/a | evaluation_framework/voice_selection/RESULTS.md | CER ‏2.99%؛ متوسط الرتبة 5.00 من 6 (مستمع واحد: صاحب المشروع)؛ بلا الاستماع 55.7؛ الأوزان اقتراحنا |
| فرق العلامة (خالد XTTS ناقص DL) | VoiceSelect_v1، القسم A (50 جملة معايرة) | تعادل | 4.0 | [-4.7, 12.5] | 50 | pilot | المجال كله فوق الصفر | proposed | n/a | evaluation_framework/voice_selection/RESULTS.md | تعادل بالقاعدة المثبتة؛ رُجّح DL بالاستماع، واعتمده صاحب المشروع 2027-01-01 |

### S07 التوقيت

| المقياس | البيانات | النظام | القيمة | CI95 | n | الحالة | المعيار | نوعه | الحكم | المصدر | ملاحظات |
|---|---|---|---|---|---|---|---|---|---|---|---|
| خطأ متنبئ المدة (وسيط) | 123 مقطعاً | 10.584 حرف/ث | 10.9% |  | 123 | measured |  | none | n/a | repo:translation/docs/METHODOLOGY.md (سطر 24) | الحكم نفسه في 84.6% |
| تتسع طبيعياً | test، 1450 توقيتاً (محاكاة) | L9_dub_spoken @11.5 حرف/ث | 85.3% |  | 1450 | measured |  | none | n/a | pc:evaluation/S07/reports/S07_REPORT_v1.md | محاكاة لا صوت حقيقي |
| تسريع > 1.25 | test، 1450 توقيتاً (محاكاة) | L9_dub_spoken | 1.0% |  | 1450 | measured | ≤ 5% | preserved | met | pc:evaluation/S07/reports/S07_REPORT_v1.md | محاكاة |
| تسريع > 1.25 | test (محاكاة) | L | 9.1% |  |  | measured | ≤ 5% | preserved | not_met | pc:evaluation/S07/reports/S07_REPORT_v1.md | محاكاة |
| تجاوز (سياسة S06) | test (محاكاة) | L9_dub_spoken | 0.3–0.7% |  |  | measured | ≤ 5% | preserved | met | pc:evaluation/S07/reports/S07_REPORT_v1.md | محاكاة |
| قصّ (سياسة الدفتر) | test (محاكاة) | MMS @6.4 حرف/ث | 24.7% |  |  | measured | 0 | preserved | not_met | pc:evaluation/S07/reports/S07_REPORT_v1.md | تسريع > 1.25 في 69.4% |
| قصّ (سياسة S06) | test (محاكاة) | أي نظام | 0 |  |  | measured | 0 | preserved | met | pc:evaluation/S07/reports/S07_REPORT_v1.md | بالتصميم |
| Overlap IoU | test، 811 توقيتاً (محاكاة) | L9_dub_spoken @11.5 حرف/ث | 0.777 (وسيط 0.821) | [0.748, 0.799] cluster(4 lectures، غير موثوق) | 811 | measured | مرجع بشري: متوسط 0.658، وسيط 0.731 | published | n/a | phase0/e03_s07_iou.py on S05_work/.../L9_test/*.dub_spoken.ar.srt | محاكاة: الكلام المصدر = مدة التوقيت لا VAD؛ بلا إبطاء للوحدات القصيرة. dev: 0.655 (وسيط 0.661). مرجع Brannon البشري (مسلسلات): 0.658/0.731 |
| MOS التزامن | — | — |  |  |  | not_measured | ≥ 3.5 | preserved | undetermined |  |  |
| تتسع طبيعياً مع هامش 0.10 ث (نافذة البوابة) | test، 811 توقيتاً (محاكاة) | L9_dub_spoken @11.5 حرف/ث | 76.3% |  | 811 | measured |  | none | n/a | phase0/e03_s07_iou.py | بلا هامش: 86.2% (يطابق رقم L9 نفسه 86.2% وحسبة S07 85.3%)؛ التجاوز 1.6% مع الهامش و0.4% بدونه، والاثنان ≤ 5% |
| نسبة المدة عربي/إنجليزي | AED_Bench_test_v1 test (15 محاضرة) | L9 + MMS-TTS (ليس صوت الإنتاج) | 2.01 | [1.81, 2.20] cluster(15 lectures) | 15 محاضرة | measured |  | none | n/a | pc:datasets/AED_Bench_test_v1/runs/dub_v1/RESULTS.md | صوت حقيقي من MMS (5.7 حرف/ث) وحاجز فجوة 0.10 ث وتسريع أقصى 1.25؛ يقيس MMS لا تزامن الإنتاج |
| ضمن ×1.20 | AED_Bench_test_v1 test (15 محاضرة) | L9 + MMS-TTS (ليس صوت الإنتاج) | 16.1% | [10.3%, 22.4%] cluster(15 lectures) | 15 محاضرة | measured |  | none | n/a | pc:datasets/AED_Bench_test_v1/runs/dub_v1/RESULTS.md | صوت حقيقي من MMS (5.7 حرف/ث) وحاجز فجوة 0.10 ث وتسريع أقصى 1.25؛ يقيس MMS لا تزامن الإنتاج |
| تتسع طبيعياً مع هامش 0.10 ث | AED_Bench_test_v1 test (15 محاضرة) | L9 + MMS-TTS (ليس صوت الإنتاج) | 2.7% | [1.1%, 5.1%] cluster(15 lectures) | 15 محاضرة | measured |  | none | n/a | pc:datasets/AED_Bench_test_v1/runs/dub_v1/RESULTS.md | صوت حقيقي من MMS (5.7 حرف/ث) وحاجز فجوة 0.10 ث وتسريع أقصى 1.25؛ يقيس MMS لا تزامن الإنتاج |
| تجاوز (سياسة S06) | AED_Bench_test_v1 test (15 محاضرة) | L9 + MMS-TTS (ليس صوت الإنتاج) | 67.4% |  | 15 محاضرة | measured | ≤ 5% | preserved | not_met | pc:datasets/AED_Bench_test_v1/runs/dub_v1/RESULTS.md | صوت حقيقي من MMS (5.7 حرف/ث) وحاجز فجوة 0.10 ث وتسريع أقصى 1.25؛ يقيس MMS لا تزامن الإنتاج |
| قصّ (سياسة S06) | AED_Bench_test_v1 test (15 محاضرة) | L9 + MMS-TTS (ليس صوت الإنتاج) | 0 |  | 15 محاضرة | measured | 0 | preserved | met | pc:datasets/AED_Bench_test_v1/runs/dub_v1/RESULTS.md | بالتصميم |
| نسبة المدة عربي/إنجليزي | AED_Bench_test_v1 test (15 محاضرة) | L9 + Habibi/khaled (سرعة 1.0) | 1.74 | [1.52, 1.95] cluster(15 lectures) | 1138 | measured |  | none | n/a | pc:datasets/AED_Bench_test_v1/runs/dub_v1/habibi_khaled/RESULTS.md | fp32؛ حاجز فجوة 0.10 ث وتسريع أقصى 1.25 |
| ضمن ×1.20 | AED_Bench_test_v1 test (15 محاضرة) | L9 + Habibi/khaled (سرعة 1.0) | 25.3% | [17.7%, 33.4%] cluster(15 lectures) | 1138 | measured |  | none | n/a | pc:datasets/AED_Bench_test_v1/runs/dub_v1/habibi_khaled/RESULTS.md | fp32؛ حاجز فجوة 0.10 ث وتسريع أقصى 1.25 |
| تتسع طبيعياً مع هامش 0.10 ث | AED_Bench_test_v1 test (15 محاضرة) | L9 + Habibi/khaled (سرعة 1.0) | 8.3% | [4.5%, 13.2%] cluster(15 lectures) | 1138 | measured |  | none | n/a | pc:datasets/AED_Bench_test_v1/runs/dub_v1/habibi_khaled/RESULTS.md | fp32؛ حاجز فجوة 0.10 ث وتسريع أقصى 1.25؛ طبيعية وغير متأخرة |
| تجاوز (سياسة S06) | AED_Bench_test_v1 test (15 محاضرة) | L9 + Habibi/khaled (سرعة 1.0) | 53.6% | [44.4%, 63.0%] cluster(15 lectures) | 1138 | measured | ≤ 5% | preserved | not_met | pc:datasets/AED_Bench_test_v1/runs/dub_v1/habibi_khaled/RESULTS.md | fp32؛ حاجز فجوة 0.10 ث وتسريع أقصى 1.25 |
| تجاوز (سياسة S06) | AED_Bench_test_v1 test (15 محاضرة) | L9 + Habibi/khaled v2 (إصلاح الصمت) | 54.4% |  | 1138 | measured | ≤ 5% | preserved | not_met | pc:datasets/AED_Bench_test_v1/runs/dub_v1/habibi_khaled_v2_silence/RESULTS.md | بعدي؛ مجال الثقة لم يُنقل |
| تجاوز (سياسة S06) | AED_Bench_test_v1 test (15 محاضرة) | L9 مصحّح v3 + Habibi/khaled v3 (إصلاح الكلمات) دون قص | 55.3% | [45.8%, 64.8%] cluster(15 lectures) | 1138 | measured | ≤ 5% | preserved | not_met | project-files:evaluation_framework/khaled_v3_repair/BEFORE_AFTER.md | بعدي؛ قبل قص صمت الأطراف؛ الفرق عن v2: +0.88 نقطة [+0.36، +1.42] |
| تجاوز (سياسة S06) | AED_Bench_test_v1 test (15 محاضرة) | L9 مصحّح v3 + Habibi/khaled v3 (إصلاح الكلمات) + قص صمت الأطراف | 35.9% | [27.1%, 45.1%] cluster(15 lectures) | 1138 | measured | ≤ 5% | preserved | not_met | project-files:evaluation_framework/khaled_v3_repair/BEFORE_AFTER.md | بعدي؛ الفرق عن v2 بعد القص: +2.46 نقطة [+1.17، +3.78] |
| تجاوز (سياسة S06) | AED_Bench_test_v1 test (15 محاضرة) | L9 + Habibi/khaled v2 + قص صمت الأطراف | 33.5% | [25.0%, 42.4%] cluster(15 lectures) | 1138 | measured | ≤ 5% | preserved | not_met | pc:datasets/AED_Bench_test_v1/runs/dub_v1/edge_trim_v1; project-files:evaluation_framework/edge_trim_v1/PART_C_TIMING.md | بعدي؛ حاجز 0.10 ث، تسريع ≤ 1.25، عتبة −50 dBFS وهامش 50 ms؛ الفرق المقترن عن v2: −20.9 نقطة [−23.7، −17.9] |
| تجاوز (سياسة S06) | AED_Bench_test_v1 calibration (5 محاضرات) | L9 + Habibi/khaled v2 + قص صمت الأطراف | 25.9% | [16.0%, 35.6%] cluster(5 lectures) | 355 | measured |  | none | n/a | pc:datasets/AED_Bench_test_v1/runs/dub_v1/edge_trim_v1; project-files:evaluation_framework/edge_trim_v1/PART_C_TIMING.md | بعدي؛ حاجز 0.10 ث، تسريع ≤ 1.25، عتبة −50 dBFS وهامش 50 ms؛ الفرق المقترن عن v2: −17.5 نقطة [−18.8، −15.6] |
| جمل لا تتسع عند ×1.25 | مقطع العرض ENG01 (مقطع واحد مواتٍ، 5:05) | L9 مقصّرة + khaled طبيعي، final_natural_v3 | 1 |  | 61 | pilot |  | none | n/a | pc:datasets/AED_Bench_test_v1/runs/demo_v1/final_natural_v3; project-files:demo_video/DEMO_FACTS.md | مقطع واحد مختار للعرض، ليس معدلاً ولا يُدمج مع test_v1 |

### S08 مزامنة الشفاه

| المقياس | البيانات | النظام | القيمة | CI95 | n | الحالة | المعيار | نوعه | الحكم | المصدر | ملاحظات |
|---|---|---|---|---|---|---|---|---|---|---|---|
| فيديوهات بلا متحدث ظاهر | AED_Bench | — | 4/12 |  | 12 | measured |  | none | n/a | pc:evaluation/S08/reports/S08_REPORT_v1.md |  |
| نسبة زمن الوجه الصالح | MIT | Haar | 2–37% |  |  | measured |  | none | n/a | pc:evaluation/S08/reports/S08_REPORT_v1.md | استدعاء الكاشف نحو 60% |
| LSE-C / LSE-D | — | — |  |  |  | not_measured | LSE-C أعلى من بلا مزامنة بفرق دالّ | preserved | undetermined |  | القرار الافتراضي: بلا مزامنة |
| MOS بصري | — | — |  |  |  | not_measured | لا ينخفض | preserved | undetermined |  |  |

### S09 المزج

| المقياس | البيانات | النظام | القيمة | CI95 | n | الحالة | المعيار | نوعه | الحكم | المصدر | ملاحظات |
|---|---|---|---|---|---|---|---|---|---|---|---|
| الجهارة (LUFS) | 3 ملفات | v2 | -15.9 / -16.2 / -15.3 |  | 3 | measured | −16 ± 1 LUFS | preserved | met | pc:evaluation/S09/reports/S09_REPORT_v2.md; runs/v2_remix_v1/results.json | انظر ACCEPTANCE §3.1 |
| الذروة الحقيقية (dBTP) | 3 ملفات | v2 | -7.6 / -7.6 / -5.9 |  | 3 | measured | ≤ −1.5 dBTP | preserved | met | pc:evaluation/S09/reports/S09_REPORT_v2.md |  |
| عمق ducking (dB) | 3 ملفات | v2 | 2.2–3.2 |  |  | measured |  | none | n/a | pc:evaluation/S09/reports/S09_REPORT_v2.md | ارتباط الاستريو 0.93–0.94 |
| MUSHRA التوازن | — | — |  |  |  | not_measured | ≥ الأصل | preserved | undetermined |  |  |
| الجهارة (LUFS) / الذروة الحقيقية (dBTP) | مقطع العرض ENG01 (مقطع واحد مواتٍ، 5:05) | L9 مقصّرة + khaled طبيعي، final_natural_v3 | -16.6 / -1.7 |  | 1 | pilot |  | none | n/a | pc:datasets/AED_Bench_test_v1/runs/demo_v1/final_natural_v3; project-files:demo_video/DEMO_FACTS.md | مقطع واحد مختار للعرض، ليس معدلاً ولا يُدمج مع test_v1؛ ضمن الحدين −16 ± 1 و≤ −1.5؛ بلا صوت خلفية |

### S10 الفيديو

| المقياس | البيانات | النظام | القيمة | CI95 | n | الحالة | المعيار | نوعه | الحكم | المصدر | ملاحظات |
|---|---|---|---|---|---|---|---|---|---|---|---|
| الإنتاج | حقيقي | v2 | 6/6 | [0.61, 1.00] Wilson | 6 | measured | 100% | preserved | met | pc:evaluation/S10/reports/S10_REPORT_v2.md |  |
| الإنتاج | اصطناعي | v2 | 9/9 | [0.70, 1.00] Wilson | 9 | measured | 100% | preserved | met | pc:evaluation/S10/reports/S10_REPORT_v2.md |  |
| إزاحة A/V (ms) | حقيقي | v2 | 0 |  |  | measured | ≤ 5 ms | preserved | met | pc:evaluation/S10/reports/S10_REPORT_v2.md |  |
| إزاحة A/V (ms) | اصطناعي VP9 | v2 | -21.3 |  |  | measured | ≤ 5 ms | preserved | not_met | pc:evaluation/S10/reports/S10_REPORT_v2.md | مفتوح؛ يساوي 1024 عينة عند 48 kHz (إطار AAC تمهيدي)، لم يُعَد إنتاجه (PHASE0_RESULTS §6ب) |
| SSIM إعادة الترميز VP8 | حقيقي | v2 | 0.9978–0.9989 |  |  | measured | ≥ 0.99 | proposed | n/a | pc:evaluation/S10/runs/v2_mux_v1/reencode_quality.json | PSNR ≈ 49–51 dB |
| المشغّلات | — | — |  |  |  | not_measured | 5/5 | preserved | undetermined |  |  |
| إزاحة A/V (ms) / إطارات مفقودة | مقطع العرض ENG01 (مقطع واحد مواتٍ، 5:05) | L9 مقصّرة + khaled طبيعي، final_natural_v3 | 0 / 0 من 9,145 |  | 1 | pilot |  | none | n/a | pc:datasets/AED_Bench_test_v1/runs/demo_v1/final_natural_v3; project-files:demo_video/DEMO_FACTS.md | مقطع واحد مختار للعرض، ليس معدلاً ولا يُدمج مع test_v1 |

### الحوسبة

| المقياس | البيانات | النظام | القيمة | CI95 | n | الحالة | المعيار | نوعه | الحكم | المصدر | ملاحظات |
|---|---|---|---|---|---|---|---|---|---|---|---|
| RTF الأنبوب كاملاً | — | — |  |  |  | not_measured | ≤ 3 على T4 | proposed | n/a |  |  |
| سرعة MMS مقابل Habibi | محاضرة المسار أ | MMS | ≈1.8× أبطأ |  |  | measured |  | none | n/a | repo:translation/docs/EVALUATION.md (سطر 81) |  |

### من طرف لطرف

| المقياس | البيانات | النظام | القيمة | CI95 | n | الحالة | المعيار | نوعه | الحكم | المصدر | ملاحظات |
|---|---|---|---|---|---|---|---|---|---|---|---|
| نسبة النجاح المشترك | — | — |  |  |  | not_measured | ≥ 80% والحد الأدنى لـ CI95 ≥ 70% | proposed | n/a |  | بوابتا الترجمة والصوت قيستا على نصين مختلفين |
| MOS العام (v2 مقابل الأصل) | — | — |  |  |  | not_measured | CI95 للفرق > 0 | preserved | undetermined |  |  |
| أخطاء حرجة متراكمة لكل 10 دقائق | — | — |  |  |  | not_measured | 0 | proposed | n/a |  |  |

### الفهم التعليمي

| المقياس | البيانات | النظام | القيمة | CI95 | n | الحالة | المعيار | نوعه | الحكم | المصدر | ملاحظات |
|---|---|---|---|---|---|---|---|---|---|---|---|
| درجة الفهم: دبلجة − مكتوبة | — | — |  |  |  | not_measured | عدم دونية، δ = 10 نقاط | preserved | undetermined |  | δ مقترح |
| NASA-TLX الخام | — | — |  |  |  | not_measured |  | none | n/a |  | استكشافي |

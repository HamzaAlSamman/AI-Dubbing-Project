# تنفيذ المقاييس (الإصدار 1.0، 2026-12-20)

> يصف هذا الملف كيف تُحسب كل المقاييس في `PROJECT_EVALUATION_FRAMEWORK.md` بشكل قابل لإعادة الإنتاج: المكتبات وإصداراتها، والتوحيد، والدوال، وطريقة التشغيل، وما اختُبر.

---

## 1. البيئة

| المكوّن | الإصدار المختبَر | الاستعمال |
|---|---|---|
| Python | 3.13.18 | — |
| numpy | 2.5.3 | كل الحسابات |
| scipy | 1.18.1 | Wilcoxon، اختبار ذي الحدين، رفع معدل العيّنة |
| sacrebleu | 2.6.0 | BLEU، chrF++ (الإصدار نفسه المستعمل في تقييم WMT24++ في المستودع) |
| jiwer | 4.0.0 | للتحقق فقط: اختبار أن WER المحسوب هنا يطابق jiwer |
| pyloudnorm | 0.2.0 | الجهارة وفق BS.1770 |
| pesq، pystoi | اختيارية | PESQ-WB، STOI/ESTOI (تُستدعى إن ثُبّتت) |

مقاييس تعتمد على نماذج كبيرة **لا تُشغَّل من هذه الحزمة** (لأنها تحتاج GPU أو أوزاناً كبيرة، ولأن قاعدة المشروع تمنع إعادة التشغيل دون موافقة). تُشغَّل بأدواتها الرسمية ويُسجَّل الإصدار:

| المقياس | الأداة الرسمية | ما يُسجَّل |
|---|---|---|
| MetricX-24 | `google-research/metricx`، نموذج `metricx-24-hybrid-large-v2p6` | اسم النموذج، QE أو ref |
| COMET-22 / xCOMET | `unbabel-comet`، نموذج `Unbabel/wmt22-comet-da` أو `Unbabel/XCOMET-XL` | الإصدار، النموذج، حجم الدفعة |
| Whisper (CER/WER) | `openai-whisper` أو `faster-whisper`، `large-v3` | اللغة، درجة الحرارة 0، beam |
| DNSMOS P.835 | مستودع Microsoft DNS-Challenge، `DNSMOS/sig_bak_ovr.onnx` | **المعالجة المسبقة الرسمية فقط** |
| UTMOS | `UTMOS22 strong` | — |
| ECAPA | SpeechBrain `spkrec-ecapa-voxceleb` | — |
| DER | `pyannote.metrics` | collar 0.25، skip_overlap |
| LSE-C/D | `joonson/syncnet_python` | — |
| FID | `pytorch-fid` | عدد الإطارات |

---

## 2. هيكل الحزمة

```
evaluation_framework/
├── eval_framework/
│   ├── __init__.py          الإصدار 1.0.0
│   ├── stats.py             فواصل الثقة والاختبارات والاتفاق وحجم العيّنة
│   ├── text_metrics.py      التوحيد، WER/CER، الأرقام، النفي، المصطلحات، الطول، الجاهزية، sacreBLEU
│   ├── sync_metrics.py      المناطق الزمنية، محاكاة التوقيت، IoU، الحدود، خطأ المدة، إزاحة A/V
│   ├── audio_metrics.py     SI-SDR، التسرّب، الجهارة، الذروة الحقيقية، القصّ، ducking، PESQ/STOI
│   ├── e2e.py               البوابة المشتركة لكل وحدة وإسناد الفشل
│   ├── propagation.py       الاستبدال بالمرجع والفشل الشرطي
│   ├── cost.py              RTF والتكلفة (ترفض الأسعار بلا مصدر وتاريخ)
│   ├── matrix.py            قراءة مصفوفة التقييم والتحقق منها وعرضها
│   └── cli.py               واجهة سطر الأوامر
├── tests/test_eval_framework.py   31 اختباراً بقيم معروفة
└── evaluation_matrix.csv
```

---

## 3. التوحيد النصي

### 3.1 العربية (`norm_ar`)
بالترتيب:
1. NFKC.
2. تحويل الأرقام الهندية (٠–٩، ۰–۹) إلى 0–9.
3. حذف التشكيل (U+0610–U+061A، U+064B–U+065F، U+0670، U+06D6–U+06ED) والتطويل (U+0640).
4. توحيد الألف: أ إ آ ٱ → ا.
5. ى → ي، ة → ه، ؤ → و، ئ → ي.
6. حذف علامات الترقيم، وضغط المسافات.

**المبرر:** هذه الفروق لا تُسمع أو لا يكتبها Whisper باتساق؛ إبقاؤها يضخّم CER بأخطاء إملائية لا علاقة لها بالوضوح. **القيد:** توحيد ة→ه وى→ي يخفي أخطاء إملائية حقيقية؛ لذلك يُستعمل للتقييم الصوتي فقط، لا لتقييم الترجمة المكتوبة (الإملاء هناك يقيسه hunspell في البوابة).

### 3.2 الإنجليزية (`norm_en`)
حروف صغيرة، حذف الترقيم عدا الفاصلة العليا داخل الكلمة، ضغط المسافات. أي توحيد إضافي (الأرقام كلمات، الاختصارات) يُعلن في البروتوكول ويُطبَّق على المرجع والفرضية معاً.

### 3.3 WER و CER
- تُحسب **مجمّعة**: $\sum(S+D+I) / \sum N$ على كل الجمل، لا متوسط نسب الجمل (`error_rate`). نسب الجمل (`item_error_rates`) تُستعمل فقط لـ bootstrap ولعتبات كل وحدة.
- CER العربي يُحسب على الحروف بعد `norm_ar` مع حذف المسافات.
- **التحقق:** اختبار `test_wer_matches_jiwer` يطابق jiwer 4.0.0 حتى 10 خانات عشرية.

---

## 4. الإحصاء (`stats.py`)

| الدالة | الطريقة | الاستعمال | المرجع |
|---|---|---|---|
| `bootstrap_ci` | bootstrap مئيني، B = 10,000 | CI لمقياس على عيّنات مستقلة | `efron1979` |
| `cluster_bootstrap_ci` | إعادة سحب المحاضرات كاملة ثم تجميع العناصر؛ تحذير عند < 5 محاضرات | **الافتراضي** لكل مقياس لكل جملة | — |
| `wilson_ci` | فاصل Wilson | النسب (نسبة القبول، النجاح المشترك) | — |
| `paired_bootstrap` | bootstrap مزدوج للفرق، اختياري بالمحاضرات؛ يعطي p أحادي الجانب والفوز/التعادل/الخسارة | مقارنة نظامين | `koehn2004` |
| `wilcoxon_signed_rank` | Wilcoxon ثنائي الجانب | تأكيد غير معلمي | `wilcoxon1945` |
| `sign_test` | ذو الحدين الدقيق | مقارنات التفضيل | — |
| `mcnemar_exact` | McNemar الدقيق | نجاح/فشل مزدوج | — |
| `holm`، `benjamini_hochberg` | تصحيح التعدد | مقاييس كثيرة على البيانات نفسها | `holm1979` |
| `tost_paired` | اختبارا t أحاديان (CI 90%) | عدم الدونية/التكافؤ | `schuirmann1987` |
| `cohens_dz` | حجم الأثر المزدوج | التقرير | — |
| `n_for_paired_mean`، `n_for_proportion` | تقريب طبيعي | حجم العيّنة المسبق | — |
| `krippendorff_alpha` | اسمي/ترتيبي/فتري، مع قيم ناقصة | اتفاق المقيّمين | `hayes2007alpha` |
| `icc2` | ICC(2,1) و ICC(2,k) | اتفاق MOS | `shrout1979icc` |
| `mos_summary` | متوسط + bootstrap ثنائي الاتجاه (العيّنات والمستمعون معاً) | MOS | P.800 |

**البذرة الافتراضية:** 20261220؛ تُسجَّل مع كل نتيجة.

**التحقق بقيم منشورة:** `test_icc_shrout_fleiss_table` يعيد حساب المثال العددي في Shrout & Fleiss (1979): ICC(2,1) = 0.29 وICC(2,4) = 0.62. `test_wilson_known_value`: 5/10 → [0.2366، 0.7634].

**قاعدة القرار:** «النظام أ أفضل» فقط إذا كان CI95 للفرق المزدوج لا يحتوي الصفر، وبعد تصحيح Holm إن تعددت المقاييس.

---

## 5. المزامنة (`sync_metrics.py`)

الثوابت مطابقة لـ `translation/configs/translation_v1.toml` وبروتوكول S06 v2:

| الثابت | القيمة | المصدر |
|---|---|---|
| `GAP_S` | 0.10 ث | النافذة = الفجوة إلى التالية − 0.10 |
| `MAX_SPEEDUP` | 1.25 | البوابة وS07 |
| `FIT_TOL` | 1.05 | S06 v2 §: «إذا كانت المدة ≤ المتاح × 1.05» |
| `MIN_RATIO` | 0.60 | البوابة |
| `DELAY_PAD_S` | 0.05 ث | محاكاة S07 |

- `simulate_timeline`: سياسة **بلا قصّ** (S06): التسريع حتى 1.25، والباقي يُرحَّل كتأخير ويُعلَّم «تجاوز». `share_truncated` = 0 دائماً بالتصميم، وهذا مختبَر.
- `simulate_notebook_policy`: خط أساس الدفتر الأصلي (تسريع حتى 1.8 ثم قصّ)، لحساب نسبة الكلام المقطوع.
- `intervals_overlap_fraction`: تقاطع/اتحاد زمن الكلام وفق تعريف Brannon et al. 2023 §4.1.
- `av_offset_ms`: ترابط متقاطع بين غلافين بمعدل معلوم؛ مختبَر بإزاحة معروفة 40 ms.

---

## 6. الصوت (`audio_metrics.py`)

- `si_sdr`: مطابق حرفياً لـ `evaluation/common/eval_common.py` على جهاز صاحب المشروع (طرح المتوسط، إسقاط، eps = 1e-12). مختبَر: ضجيج بنسبة 20 dB → 20.0 ± 0.2، ولا يتغير بالتضخيم.
- `loudness_lufs`: pyloudnorm (BS.1770-4). مختبَر: موجة 997 Hz بسعة 0.1 → −23.01 LUFS (الموجة كاملة السعة = −3.01 LUFS حسب تعريف المعيار).
- `true_peak_dbtp`: رفع المعدل 4× بـ `resample_poly` ثم أقصى قيمة مطلقة.
- `leakage_db`: إسقاط الخلفية المفصولة على الكلام المرجعي.

---

## 7. البوابة المشتركة (`e2e.py`)

كل وحدة قاموس فيه الحقول:

```json
{"uid": "tu_0001", "lecture": "EDU001",
 "metricx_qe": 3.1, "critical_errors": 0, "numbers_ok": true, "negation_ok": true,
 "cer_backtrans": 0.03, "speed": 1.08, "overlap_next": false, "truncated": false,
 "utmos": 3.2, "terms_ok": true}
```

- كل بوابة في `DEFAULT_GATES` تحمل مصدرها نصاً.
- قيمة ناقصة ⇒ الوحدة «ناقصة»، **لا** ناجحة.
- `utmos` و`terms_ok` تُسجَّل ولا تقرر.
- لتغيير عتبة: يُمرَّر قاموس `gates` جديد، ويُوثَّق التغيير في `EVALUATION_WORKLOG.md`؛ القيم الافتراضية لا تُعدَّل.

---

## 8. التكلفة (`cost.py`)

لا أسعار مخزّنة. جدول الأسعار يُمرَّر هكذا، وأي سطر بلا `source` و`accessed` يُرفض:

```json
{"gemini-flash-lite-input": {"usd_per_unit": 0.0, "unit": "1M tokens",
  "source": "https://<official pricing page>", "accessed": "YYYY-MM-DD"}}
```

(القيمة 0.0 أعلاه مثال للشكل، لا سعر.)

---

## 9. مصفوفة التقييم (`matrix.py`)

الأعمدة: `stage, metric, dataset, system, value, ci95, n, status, criterion, criterion_type, verdict, source, notes`.

قواعد التحقق الآلي (`python -m eval_framework.cli matrix evaluation_matrix.csv`):
1. `status` ∈ {measured, pilot, not_measured, conflict, invalid}.
2. سطر `not_measured` لا يحمل قيمة.
3. أي قيمة بلا `source` خطأ.
4. سطر `pilot` لا يجوز أن يحكم بـ met أو not_met.

---

## 10. التشغيل

```bash
cd evaluation_framework
python -m unittest discover -s tests -v          # 31 اختباراً
python -m eval_framework.cli selftest            # فحوص سريعة
python -m eval_framework.cli matrix evaluation_matrix.csv --md EVALUATION_MATRIX.md
python -m eval_framework.cli compare pair.json   # {"a":[...],"b":[...],"clusters":[...],"higher_is_better":false}
python -m eval_framework.cli e2e units.json      # قائمة وحدات بالشكل في §7
python -m eval_framework.cli propagation p.json  # {"upstream_fail":[...],"downstream_fail":[...]}
```

---

## 11. ما لم يُنفَّذ بعد في الحزمة
- تحويل الأرقام العربية المكتوبة بالكلمات إلى أرقام (لفحص نطق الأرقام في S06).
- معدل الهلوسة في ASR (يحتاج محاذاة المرجع).
- غلاف موحد لاستدعاء الأدوات الرسمية للمقاييس المتعلَّمة (MetricX، COMET، UTMOS، SyncNet) وكتابة نتائجها بالشكل في §7.

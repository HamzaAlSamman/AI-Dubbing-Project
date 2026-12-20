# سجل عمل إطار التقييم (2026-12-20)

> طلب صاحب المشروع توثيق كل ما يُعمل كي يُكتب منه التقرير النهائي. هذا السجل يذكر ما قُرئ، وكيف تُحقق من كل مرجع، وما وُجد من أخطاء أو تعارضات، والقرارات وأسبابها، وما لم يُنفَّذ.

---

## 1. الطلب
إطار تقييم بحثي من طرف لطرف لكل المشروع (عشر محاور)، لكل مقياس أحد عشر حقلاً، مع فصل العتبات المنشورة عن أهداف المشروع، والحفاظ على المعايير المعتمدة، وتصميم خطوط الأساس والاستئصال والتعميم والدلالة الإحصائية وفواصل الثقة 95%، وتحليل انتشار الخطأ، وبروتوكول E2E يقيس المعنى والوضوح والطبيعية والتزامن معاً. التقييم البشري للتحقق البحثي فقط، والإنتاج آلي. لا اختلاق لنتائج أو مراجع أو عتبات. التوثيق بالعربية الأكاديمية. طلب لاحق: مراجعة الملفات على الجهاز، وتوثيق كل شيء.

## 2. ما قُرئ

### 2.1 المستودع AI-Dubbing-Project (main @ 336141d، 24 نوفمبر 2026)
- `translation/configs/translation_v1.toml`: عتبات البوابة.
- `translation/docs/EVALUATION.md`، `FINAL_REPORT.md`، `METHODOLOGY.md`، `FINETUNE_DECISION.md`، `REFERENCES.md`، `references.bib`.
- `docs/AUDIO_DURATION_MATCHING_V2_13.md`: rubberband ≤ ~20%، مختبر على ملفات اصطناعية فقط.

### 2.2 المستودع arabic-video-dubbing
- `notebooks/experiments/speech_noise_separation_Model.ipynb`: نموذج S02 (DualStreamResUNet، VoiceBank-DEMAND 16k، 50 حقبة)؛ الخليتان 31 و38 فيهما المقاييس.
- `docs/RESEARCH_METHOD.md`، `PROJECT_STATUS.md` (خطط فقط).
- دفتر مشروع التخرج 1: أنتج MP4 من بودكاست 35 ث؛ خلايا MuseTalk بلا مخرجات.

### 2.3 جهاز صاحب المشروع `F:\مشروع تخرج 2` (قراءة فقط)
`device_bash` فشل («Workspace unavailable»)، فقُرئت الملفات بنسخها إلى الحاوية (`device_stage_files`). المقروء:
- `CLAUDE.md` (قواعد المشروع).
- `docs/project_management/RESEARCH_EVALUATION_PLAN.md` (v1، 2026-12-09)، `PROJECT_LOG.md`، `ROADMAP.md`.
- `evaluation/ALL_STAGES_EVALUATION_REPORT.md`.
- لكل مرحلة S01–S10: البروتوكول والتقرير، وملفات النتائج: `S01/runs/*/summary.json`، `S07/runs/baseline_timing_sim_v1/summary_table.md`، `S09/runs/v2_remix_v1/results.json`، `S10/runs/v2_mux_v1/reencode_quality.json`، `S06/evaluator/evaluate_s06_v2.py`.
- `evaluation/common/eval_common.py` (دالة si_sdr أعيد استعمالها حرفياً).
- `S05_work/repo/evaluation/s05/REPORT_S05_ar.md`، `PROTOCOL.md`، `chatgpt_review/chatgpt_review_result.json`، `S05_work/repo/evaluation/quality.json`، `term_quality.json`.

**ملاحظة:** أُعيد تنظيم المجلد في اليوم نفسه بموافقة صاحب المشروع (ملفات متفرقة إلى `docs/`، دفاتر مبكرة إلى `research/`، تاريخ الترجمة ونسخ S06 Colab إلى `archive/`). المجلدات `evaluation/` و`S05_work/` و`datasets/` و`pipeline/` لم تُنقل، و`docs/project_management/` باقٍ؛ لذلك المسارات المذكورة في هذا الإطار صالحة. جدول التحويل في `PATH_MAP.md` على الجهاز.

## 3. الاكتشاف الرئيسي
جزء كبير من عمل التقييم (بروتوكولات S01–S10، تقاريرها، والخطة البحثية v1) موجود **على الجهاز فقط** ولا يوجد في أي مستودع. لذلك بُني الإطار امتداداً للخطة v1: حُفظت كل معاييرها، وأُضيف ما ينقصها (الصيغ، المراجع المتحقق منها، الفصل بين أنواع العتبات، الإحصاء المنفَّذ، انتشار الخطأ، البوابة المشتركة، التقييم التعليمي). ويوجد للترجمة **مساران** منفصلان (المستودع: final_v1؛ الجهاز: L/L9)، ووُثّقا منفصلين ولم يُدمجا.

## 4. التحقق من المراجع

### 4.1 الطريقة
1. **الشبكة:** خوادم Crossref وarXiv وACL Anthology كانت محجوبة. أُضيفت `api.crossref.org` و`export.arxiv.org` و`aclanthology.org` إلى إعدادات البيئة بعد موافقة صاحب المشروع على بطاقة الطلب.
2. **بحث ببليوغرافي** في Crossref بالعنوان والمؤلف والسنة لكل مرجع مرشح؛ والمطابقات الخاطئة (Papineni، chrF، Holm، Kocmi 2021، GEMBA، Koehn، Pratap، Radford، Chronopoulou، Hart) حُلّت بالبحث المباشر بالـ DOI، أو بملفات .bib من ACL Anthology، أو بواجهة arXiv.
3. **توليد الملف:** كل مدخل ذي DOI (71 مدخلاً) جُلب BibTeX الخاص به آلياً من `https://api.crossref.org/works/{doi}/transform/application/x-bibtex`؛ مداخل ACL بلا DOI (5) من `aclanthology.org/{id}.bib`؛ مداخل arXiv (12) من `export.arxiv.org`. لم يُكتب أي مدخل من الذاكرة، إلا: Holm 1979 (لا DOI في Crossref، يُستشهد بـ JSTOR 4615733) و13 معياراً (@misc برابط الصفحة).
4. **قراءة النص الكامل** لأوراق تُستخرج منها أرقام: Kocmi et al. 2024 (الجدول 2)، IWSLT 2022 Findings (تعريف LC ±10%)، Federico et al. 2020 (t1 = 0.95، t2 = 1.05، MUSHRA بتأثيرات عشوائية)، Brannon et al. 2023 (§4.1–4.2)، Freitag et al. 2021 (أوزان MQM: كبير 5، صغير 1، ترقيم صغير 0.1، عدم ترجمة 25).
5. **المعايير:** صفحات ITU-R BT.1359-1، EBU R128 v4.0، EBU R128 s2 v2.0، AES TD1004، Netflix Arabic Timed Text Style Guide قُرئت مباشرة. EBU R37 وATSC IS-191 من Wikipedia، وAES TD1008 من ملخص في Production Expert: **مصادر ثانوية**، موسومة في الـ bib وفي النص، وتحتاج قراءة الأصل قبل النشر.

### 4.2 أخطاء وُجدت في `translation/docs/references.bib` (المستودع) — لم تُعدَّل هناك، تُذكر للتصحيح
| المدخل | الخطأ | الصحيح (متحقق) |
|---|---|---|
| LABS، arXiv:2506.00740 | المؤلف الأول «Subramanian» | Harveen Singh Chadha؛ العنوان «Length Aware Speech Translation for Video Dubbing» |
| TranslateGemma، arXiv:2601.09012 | العنوان | «TranslateGemma Technical Report» (Finkelstein et al.) |
| Hy-MT2، arXiv:2605.22064 | العنوان | «Hy-MT2: A Family of Fast, Efficient and Powerful Multilingual Translation Models in the Wild» (Mao Zheng et al.) |
| arXiv:2606.30943 | المؤلف الأول | Mullosharaf K. Arabov (والموضوع عربي–روسي، لذا لم يُدرج في هذا الإطار) |
| arXiv:2506.04855 | المؤلف الأول | Dávid Javorský |
| IWSLT 2023.iwslt-1.9 | المؤلف الأول | Zhiqiang Rao |
| Won 2025 | DOI | 10.18653/v1/2025.emnlp-demos.37 |
| Cui 2025 | DOI | 10.18653/v1/2025.acl-long.227 |

### 4.3 مراجع استُبدلت
- «Chronopoulou» (isochrony-aware MT) لم يُعثر عليه بالبيانات المعطاة؛ استُعمل بدلاً منه Tam et al. 2022 «Isochrony-Aware Neural Machine Translation for Automatic Dubbing» (10.21437/Interspeech.2022-11136).
- ورقة Ruiz 2014 عن تحمل الترجمة لأخطاء ASR استُبدلت بـ Ruiz et al. 2017 (10.21437/Interspeech.2017-1690) لأن لها DOI متحققاً.

### 4.4 ملاحظات ببليوغرافية
- Papineni et al.: Crossref يعطي السنة 2001، والمؤتمر ACL 2002.
- Chung & Zisserman (SyncNet): ورشة ACCV 2016، والفصل منشور 2017.
- Wester et al.: Interspeech 2015.
- Mayer: الطبعة الثالثة 2020 (كتاب).
- الخطة v1 نبّهت إلى أن مراجعها «مكتوبة من المعرفة العامة وتحتاج تحققاً». هذا الملف يحل ذلك لكل مرجع مستعمل في الإطار.

## 5. تعارضات وملاحظات على النتائج الموجودة
1. **CER 3.2%:** في المستودع متوسط (Habibi على نص S7، الوسيط 2.2%)؛ وفي تقرير S06 على الجهاز الرقم نفسه وسيط لتشغيل آخر (أفضل سياسة × HY-MT × Habibi، المتوسط 4.3%). يبدو أنهما تشغيلان مختلفان؛ يُدقَّق من الملف الخام (E0.2).
2. **قبول S7:** 87.8% في التقرير النهائي و85.4% في تقييم 11-20؛ تقييمان مختلفان، يُذكر كلٌّ مع معرّف تقييمه.
3. **S02 (الدفتر):** الأرقام إما على validation أو على أول 100 من 824، وWER بمرجع Whisper-base لا بشري، وDNSMOS بمعالجة غير رسمية؛ عُلّم DNSMOS وWER «invalid» والباقي «pilot».
4. **S03 RTF:** ملوّث بتشغيلات متوازية؛ «invalid».
5. **أرضية Whisper:** 1.9% (كلام بشري، المستودع) و7.6% (FLEURS، الجهاز)؛ بيانات مختلفة، تُذكر الاثنتان.
6. **UTMOS:** أعلى درجة لـ MMS (3.50) مع أسوأ CER (9.8%) في التجربة الأولية؛ دليل إضافي على عدم صلاحيته للعربية دون معايرة.
7. **بوابة الترجمة (final_v1) وبوابة الصوت (نص S7):** على نصين مختلفين، فلا يجوز دمجهما في نسبة نجاح مشترك.

## 6. القرارات
| القرار | السبب |
|---|---|
| لا تعديل لأي معيار محفوظ | قاعدة المشروع وطلب صاحبه؛ الملاحظات وُضعت في ACCEPTANCE §3 للقرار |
| تبنّي S06 v2 (CER ≤ 5% بلا طرح الأرضية) بدل نص الخطة v1 | التعديل موثّق في البروتوكول المسجل مسبقاً وهو أشد من الأصل |
| UTMOS وDNSMOS وLLM judge مساعدة فقط | غير مُعايَرة للعربية/انحياز موثّق |
| LC@±10% للتقرير لا للقبول | Brannon 2023: مؤشر ضعيف للتزامن |
| إضافة البوابة المشتركة لكل وحدة | الطلب نصّ على قياس الأبعاد «في آن واحد» |
| الوحدة الناقصة لا تُعدّ ناجحة | منع تضخيم النسب بقياسات غائبة |
| cluster bootstrap بالمحاضرة افتراضياً | الجمل داخل المحاضرة غير مستقلة؛ وهو أيضاً شرط الخطة v1 |
| لا أسعار مخزّنة في `cost.py` | قاعدة «الأسعار من الصفحة الرسمية بتاريخ القياس» |
| لا إعادة تشغيل لأي نموذج | قاعدة المشروع؛ كل الأرقام منقولة |

## 7. ما بُني
- `eval_framework/`: 9 وحدات (stats، text_metrics، sync_metrics، audio_metrics، e2e، propagation، cost، matrix، cli).
- `tests/test_eval_framework.py`: 31 اختباراً، كلها ناجحة. تشمل تحققاً بقيم منشورة أو معروفة: مطابقة jiwer لـ WER؛ ICC من مثال Shrout & Fleiss 1979 (0.29 و0.62)؛ Wilson 5/10؛ جهارة موجة 997 Hz؛ SI-SDR بضجيج 20 dB؛ إزاحة A/V 40 ms؛ صحة مصفوفة التقييم.
- أخطاء صُححت أثناء البناء: استدعاء توقيع sacreBLEU (استُعملت كائنات BLEU وCHRF)؛ إعادة كتابة `mos_summary`؛ حالة اختبار SI-SDR منحلّة (الإشارة مع نفسها تحدها eps) استُبدلت بإشارة بضجيج معلوم؛ BLEU = 0 لجملة من 3 كلمات (لا 4-grams) فاستُعملت جملة أطول في الاختبار.
- الوثائق: الإطار (48 بطاقة)، معايير القبول، التنفيذ، خطة التجارب، المراجع (102)، المصفوفة (116 سطراً: 81 مقيس، 8 تجريبي، 3 غير صالح، 24 لم يُقَس).

## 8. ما لم يُنفَّذ (ويحتاج موافقة أو بيانات)
- كل التجارب في EXPERIMENT_PLAN (الطور 0 يمكن البدء به دون موافقة).
- لم يُعدَّل `translation/docs/references.bib` في المستودع؛ الأخطاء موثقة في §4.2.
- لم يُدفع شيء إلى GitHub ولم يُفتح طلب دمج؛ العمل مُلتزَم محلياً على الفرع `claude/project-thread-1jddc7` بانتظار موافقة صاحب المشروع.

## 9. للتقرير النهائي
الأقسام التي يمكن نقلها مباشرة: §1 و§5 و§6 و§7 من الإطار (منهجية التقييم)، وجدول ACCEPTANCE §4 (ملخص الحالة)، والمصفوفة (النتائج)، وهذا السجل (الإجراءات والتحقق). الحدود المعلنة في الإطار §8 تصلح لقسم «القيود».

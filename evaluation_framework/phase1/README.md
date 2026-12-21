# الطور 1: مجموعة الاختبار المحجوزة ومواد التقييم البشري

| الملف | ما يفعل | يحتاج |
|---|---|---|
| `build_test_set.py` | يفحص قائمة المرشحين (ترخيص، تداخل مع بيانات التطوير، شروط التغطية)، ثم ينزّل بالاستئناف ويتحقق من md5، ويحسب sha256 وffprobe، ويقسم معايرة/اختبار بشكل حتمي، ويجمّد الـ manifest | جهاز صاحب المشروع (شبكة + ffprobe)؛ موافقة على التنزيل |
| `test_set_candidates_TEMPLATE.csv` | أعمدة قائمة المرشحين | يملؤها إنسان من صفحات المصدر |
| `exclude_development_data.csv` | المقررات والمتحدثون المستعملون في التطوير (AED_Bench، UNSEEN، S05)، مع مصدر كل سطر | — |
| `make_mqm_pack.py` | حزمة MQM عمياء (xlsx) من ترجمتين موجودتين، مع مفتاح منفصل | لا شيء (لا توليد) |

تصاميم MOS وMUSHRA ودراسة الفهم: `eval_framework/human_eval.py` (مربّع لاتيني، مراسي BS.1534-3، قواعد الاستبعاد). أدلة المقيّمين والتسجيل المسبق ونموذج الموافقة: `human_eval/`.

```bash
python phase1/build_test_set.py check candidates.csv --exclude phase1/exclude_development_data.csv
```

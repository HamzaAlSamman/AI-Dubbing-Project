# evaluation_framework — إطار التقييم البحثي لمشروع الدبلجة EN→AR

ابدأ من `PROJECT_EVALUATION_FRAMEWORK.md`.

| الملف | المحتوى |
|---|---|
| `PROJECT_EVALUATION_FRAMEWORK.md` | الإطار: المراحل العشر، 48 بطاقة مقياس بأحد عشر حقلاً، انتشار الخطأ، بروتوكول E2E، التقييم التعليمي |
| `ACCEPTANCE_CRITERIA.md` | كل معيار قبول: محفوظ / منشور / مقترح، مع دليله وحالته |
| `METRICS_IMPLEMENTATION.md` | المكتبات والإصدارات والتوحيد وطريقة التشغيل |
| `EXPERIMENT_PLAN.md` | الفرضيات، خطوط الأساس، الاستئصال، التعميم، التقييم البشري، دراسة الفهم، الإحصاء |
| `RESEARCH_REFERENCES.bib` | 102 مرجع، مجلوبة آلياً من Crossref وACL Anthology وarXiv |
| `evaluation_matrix.csv` / `EVALUATION_MATRIX.md` | مصفوفة النتائج الحالية مع مصدر كل رقم |
| `PHASE0_RESULTS.md` / `phase0/` | نتائج الطور 0 (فواصل ثقة للنتائج الموجودة، حل تعارض 3.2%، IoU بالمحاكاة) وسكربتاتها |
| `TEST_V1_RESULTS.md` | نتائج AED_Bench_test_v1 مجمّعة للتقرير: التفريغ، L9، التوقيت، مصدر أخطاء الترجمة، دقة فاحص الحقائق، القيود |
| `phase1/` / `human_eval/` | الطور 1: تجميد مجموعة الاختبار، حزمة MQM العمياء وتحليلها، التسجيل المسبق، دليل المقيّم، نموذج الموافقة |
| `EVALUATION_WORKLOG.md` | سجل العمل: ما قُرئ، وكيف تُحقق منه، وما صُحّح، والقرارات |
| `eval_framework/` | سكربتات التقييم الآلي |
| `tests/` | 38 اختباراً بقيم معروفة |

```bash
python -m unittest discover -s tests -v
python -m eval_framework.cli selftest
python -m eval_framework.cli matrix evaluation_matrix.csv
```

لا شيء في هذا المجلد يعيد تشغيل الترجمة أو توليد الصوت أو يستدعي خدمة مدفوعة.

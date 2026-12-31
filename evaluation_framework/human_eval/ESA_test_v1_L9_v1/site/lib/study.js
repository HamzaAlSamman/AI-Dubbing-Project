// The instrument: scale, training examples and sentence order. Fixed in PROTOCOL.md; do not edit once ratings exist.
export const SCALE = [
  [85, '85–100', 'جيد جداً', 'المعنى كامل، والعربية طبيعية تماماً، ولا تحتاج إلى تدقيق أو تكاد.'],
  [65, '65–80', 'جيد', 'المعنى شبه كامل مع هفوات بسيطة، وتحتاج إلى تدقيق خفيف.'],
  [45, '45–60', 'مقبول', 'الأفكار الرئيسية وصلت مع أخطاء أو حذف ملحوظ، وتحتاج إلى مراجعة جدية.'],
  [25, '25–40', 'ضعيف', 'وصل جزء من المعنى فقط، والرسالة مشوشة، وتحتاج إلى إعادة كتابة واسعة.'],
  [0, '0–20', 'غير مقبول', 'المعنى مخالف للأصل أو مفقود، ويجب أن تُترجم من جديد.'],
];
export const bandOf = (score) => SCALE.findIndex(([min]) => score >= min);
// The 21 scores 0, 5 … 100, highest first, split over the five bands.
export const SCORES = SCALE.map((_, i) => Array.from({ length: 21 }, (_, k) => 100 - 5 * k).filter((s) => bandOf(s) === i));

export const TRAIN = [
  { id: 'P1', en: 'The cell membrane controls what enters and leaves the cell.', ar: 'يتحكم غشاء الخلية في ما يدخل إلى الخلية وما يخرج منها.', why: 'الترجمة صحيحة وطبيعية. لا يوجد ما يُعلَّم، والدرجة المتوقعة بين 85 و100.', ok: (r) => !r.errors.length && r.score >= 85 },
  { id: 'P2', en: 'If we double the mass, the force is also doubled.', ar: 'إذا ضاعفنا الكتلة، فإن القوة تنقص إلى النصف.', why: 'عبارة «تنقص إلى النصف» تعكس العلاقة العلمية، فهي خطأ جسيم. الدرجة المتوقعة 40 أو أقل.', ok: (r) => r.errors.some((e) => e.sev === 'major') && r.score <= 40 },
  { id: 'P3', en: 'Acceleration is measured in meters per second squared, so always check your units at the end.', ar: 'يُقاس التسارع بالمتر على مربع الثانية.', why: 'سقطت النصيحة «تحقق دائماً من وحداتك في النهاية». تُسجَّل بزر «نص محذوف»، والدرجة المتوقعة أقل من 85.', ok: (r) => r.errors.some((e) => e.missing) && r.score < 85 },
];

function rng(a) { return () => { a = (a + 0x6d2b79f5) | 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
// Each rater sees the lectures in their own order, always the same for the same link. Sentences keep their order inside a lecture.
export function orderFor(code, data) {
  let h = 0;
  for (const c of code) h = (h * 31 + c.charCodeAt(0)) | 0;
  const R = rng(h), L = Object.keys(data.lectures);
  for (let i = L.length - 1; i > 0; i--) { const j = Math.floor(R() * (i + 1)); [L[i], L[j]] = [L[j], L[i]]; }
  return L.flatMap((l) => data.items.filter((x) => x.lec === l));
}

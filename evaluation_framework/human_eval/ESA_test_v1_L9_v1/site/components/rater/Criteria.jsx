import { SCALE } from '@/lib/study';

export const Bands = () => (
  <ul className="bands-list">
    {SCALE.map(([, range, name, text]) => (
      <li key={name}><bdi className="range" dir="ltr">{range}</bdi><div><b>{name}</b><span>{text}</span></div></li>
    ))}
  </ul>
);

const Ref = ({ href, children }) => <a href={href} target="_blank" rel="noopener"><bdi>{children}</bdi></a>;

export function Criteria() {
  return (
    <section className="card crit" id="criteria" aria-labelledby="crit-h">
      <h2 id="crit-h">معايير التقييم</h2>
      <p>نستعمل معيار <b><bdi>ESA</bdi></b> (<bdi>Error Span Annotation</bdi>)، وهو المعيار الأساسي للتقييم البشري في مسابقة الترجمة الآلية <bdi>WMT 2025</bdi>. لكل جملة خطوتان:</p>
      <h3><span className="num">1</span>علّم الأخطاء وحدّد شدتها</h3>
      <dl className="sev">
        <div><dt><span className="tag minor">طفيف</span></dt><dd>خلل في الأسلوب أو الصياغة لا يمس المعنى الأساسي.</dd></div>
        <div><dt><span className="tag major">جسيم</span></dt><dd>خطأ يربك المعنى أو يخالف الأصل، أو معلومة مضافة ليست فيه.</dd></div>
      </dl>
      <h3><span className="num">2</span>أعطِ الجملة درجة من 0 إلى 100</h3>
      <Bands />
      <p className="refs">المراجع: <Ref href="https://aclanthology.org/2024.wmt-1.131">Kocmi et al., 2024</Ref> (المعيار)، و<Ref href="https://aclanthology.org/2025.wmt-1.22">WMT 2025</Ref>، و<Ref href="https://aclanthology.org/2026.wmt-main.48">WMT 2026</Ref> (فئات الدرجات وتعريف الشدة).</p>
    </section>
  );
}

// The instructions. The wording is part of the protocol: the layout may change, the text may not.
export function Guide() {
  return (
    <div className="guide">
      <section className="wide"><h2>المطلوب</h2>
        <p>أمامك جملة إنجليزية قالها محاضر، وترجمتها العربية المكتوبة للدبلجة. حدّد كل خطأ في الترجمة أولاً، ثم أعطِ الجملة درجة من 0 إلى 100.</p></section>
      <section><h2>تحديد الأخطاء</h2>
        <ul>
          <li>اضغط على أول كلمة في الخطأ ثم على آخر كلمة فيه. إذا كان الخطأ كلمة واحدة فاضغط عليها مرتين.</li>
          <li><span className="tag minor">طفيف</span> خلل في الأسلوب أو الصياغة لا يمس المعنى الأساسي، مثل عبارة ركيكة.</li>
          <li><span className="tag major">جسيم</span> خطأ يربك المعنى أو يخالف الأصل، مثل معلومة خاطئة أو رقم خاطئ أو صياغة لا تُفهم.</li>
          <li>إذا غاب عن الترجمة شيء مهم من الأصل فاستعمل زر «نص محذوف».</li>
          <li>إذا أضافت الترجمة معلومة ليست في الأصل فهي خطأ جسيم.</li>
          <li>علّم كل خطأ وحده. لا يلزم أن يكون التحديد دقيقاً بالحرف.</li>
        </ul></section>
      <section><h2>الدرجات</h2><Bands /></section>
      <section><h2>ما لا يُعدّ خطأً هنا</h2>
        <ul>
          <li>حذف الحشو الشفهي مثل <bdi>so</bdi> و<bdi>you know</bdi> أو التكرار الناتج عن الكلام العفوي.</li>
          <li>تقصير الجملة إذا بقيت المعلومة كاملة، لأن النص مكتوب ليُنطق في زمن محدد.</li>
          <li>أخطاء الجملة الإنجليزية نفسها، فهي تفريغ لكلام عفوي. قيّم نقل المعنى المقصود.</li>
        </ul></section>
      <section><h2>المحتوى التعليمي</h2>
        <p>يجب أن تكون الترجمة دقيقة وأن تحافظ على طابع الشرح، وأن تكون المصطلحات العلمية صحيحة وثابتة.</p>
        <h2>قواعد</h2>
        <ul>
          <li>لا تستعمل ترجمة آلية ولا أدوات ذكاء اصطناعي أثناء التقييم. القاموس مسموح.</li>
          <li>لا تناقش الجمل مع أي مقيّم آخر قبل انتهاء الدراسة.</li>
        </ul></section>
    </div>
  );
}

'use client';
import { useEffect, useMemo, useState } from 'react';
import { Cover, Foot, Icon, Loading, Message, Top } from '../Shell';
import { DOM, hashParams, raterName } from '@/lib/common';
import { download } from '@/lib/export';
import { analyse, band } from '@/lib/stats';

const f = (x, d = 1) => (x == null ? '—' : x.toFixed(d));
const ltr = (t) => `\u2066${t}\u2069`; // keeps signs and % on the right side of the number inside Arabic
const pc = (x) => (x == null ? '—' : ltr((100 * x).toFixed(1) + '%'));
const P95 = ltr('95%');
const range = (c, g) => (c ? `${g(c[0])} إلى ${g(c[1])}` : null);
const ids = (a) => a.join(' و');
const isMajor = (r) => r.errors.some((e) => e.sev === 'major');
const PAGE = 12;
const sentences = (n) => (n === 1 ? 'جملة واحدة' : n === 2 ? 'جملتان' : n < 11 ? `${n} جمل` : `${n} جملة`);

export default function ResultsApp() {
  const [view, setView] = useState('loading');
  const [X, setX] = useState(null);
  useEffect(() => {
    const h = hashParams(), test = h.get('test') === '1', again = () => location.reload();
    addEventListener('hashchange', again);
    (async () => {
      try {
        const [a, b] = await Promise.all([fetch('/data.json').then((r) => { if (!r.ok) throw 0; return r.json(); }), fetch('/api/results' + (test ? '?test=1' : ''), { cache: 'no-store', headers: { Authorization: 'Bearer ' + (h.get('k') || '') } })]);
        if (b.status === 401) return setView('key');
        if (!b.ok) throw 0;
        const res = await b.json();
        setX({ data: a, res, test, A: analyse(a, res.raters) }); setView('ready');
      } catch { setView('net'); }
    })();
    return () => removeEventListener('hashchange', again);
  }, []);

  if (view === 'loading') return <><Top /><Loading /><Foot /></>;
  if (view === 'key') return <><Top /><Message icon="lock" title="هذه الصفحة لصاحب الدراسة">افتحها من رابط النتائج الكامل.</Message><Foot /></>;
  if (view === 'net') return <><Top /><Message title="تعذّر التحميل">أعد تحميل الصفحة بعد قليل.</Message><Foot /></>;

  const { data, res, test, A } = X, N = data.items.length;
  return (
    <>
      <Top />
      <Cover title="نتائج التقييم البشري لترجمة L9" />
      <main className="wrap page results">
        {test && <p className="notice gold"><Icon name="alert" />هذه بيانات تجربة للموقع، وليست تقييماً حقيقياً.</p>}
        {!A ? (
          <div className="message card solo"><span className="badge-icon"><Icon name="clock" size={28} /></span><h2>لم يصل أي تقييم بعد</h2><p>ستظهر النتائج هنا عندما يبدأ المقيّمون، والمطلوب {N} جملة من كل منهم.</p></div>
        ) : <Report A={A} data={data} res={res} N={N} />}
      </main>
      <Foot />
    </>
  );
}

function Report({ A, data, res, N }) {
  const weak = A.alpha != null && A.alpha < 0.667;
  const top = Math.max(...A.bands.map(([, n]) => n));
  return (
    <>
      <div className={'notice ' + (A.complete ? 'teal' : 'gold')} id="state"><Icon name={A.complete ? 'check' : 'clock'} />
        <div><p><b>{A.complete ? 'نتيجة نهائية. ' : 'نتيجة مؤقتة، لا تُنقل إلى التقرير قبل الاكتمال. '}</b>
          {A.complete ? `أنهى الجمل الـ${N} كل من ${ids(A.finished)}.` : A.waiting.length ? `لم ينهِ بعد: ${ids(A.waiting)}.` : 'يلزم مقيّمان على الأقل.'}</p>
          {A.left.length > 0 && <p>توقف قبل الإكمال ولم يُحسب: {ids(A.left)}.</p>}</div></div>

      <section className="card hero" aria-labelledby="mean-h">
        <div><h2 id="mean-h">متوسط الدرجة (<bdi>ESA</bdi>، من 100)</h2>
          <p className="big">{f(A.mean)}</p><p className="big-band">{band(A.mean)}</p></div>
        <div className="gauge-box"><Gauge mean={A.mean} ci={A.ci} />
          <p className="when">{A.ci ? `مجال الثقة ${P95}: ${range(A.ci, f)}، بإعادة سحب المحاضرات.` : 'لا يُحسب مجال الثقة من محاضرة واحدة.'}</p></div>
        <div className="actions"><span className="when">تنزيل البيانات:</span>{[['xlsx', 'Excel'], ['csv', 'CSV'], ['json', 'JSON']].map(([k, t]) => <button key={k} className="btn small" onClick={() => download(k, data, res)}><Icon name="download" size={18} />{t}</button>)}</div>
      </section>

      <section className="tiles five" aria-label="المقاييس">
        <Tile name="أحكام بلا خطأ جسيم" value={pc(A.noMajor)} ci={range(A.noMajorCI, pc)} why="متوسط المقيّمين" />
        <Tile name="جمل لم يعلّم فيها أي مقيّم خطأ جسيماً" value={pc(A.clean)} ci={range(A.cleanCI, pc)} why="المقياس المتشدد" />
        <Tile name="اتفاق المقيّمين على الدرجة" value={ltr(f(A.alpha, 3))} why={<><bdi>Krippendorff α</bdi>{weak && <b className="weak"> اتفاق ضعيف (أقل من 0.667)</b>}</>} />
        <Tile name="متوسط الفرق بين درجتي كل مقيّمَين" value={f(A.mad)} why="درجة من 100" />
        <Tile name="اتفاق كل مقيّمَين على وجود خطأ جسيم" value={pc(A.majorAgree)} />
      </section>

      <div className="cols">
        <section className="card" aria-labelledby="lec-h"><h2 id="lec-h">متوسط الدرجة في كل محاضرة</h2>
          <ul className="bars">{A.lect.map((l) => (
            <li key={l.lec} tabIndex={0} data-tip={`${sentences(l.n)}، أحكام بلا خطأ جسيم: ${pc(l.noMajor)}`}><span className="b-name"><b>{l.lec}</b> {DOM[data.lectures[l.lec].domain]}</span><span className="b-track"><i style={{ width: `${l.mean}%` }} /></span><span className="b-val">{f(l.mean)}</span></li>
          ))}</ul>
          <details><summary><Icon name="down" size={18} />عرض كجدول</summary><Table head={['المحاضرة', 'المجال', 'الجمل', 'المتوسط', 'بلا خطأ جسيم']} rows={A.lect.map((l) => [l.lec, DOM[data.lectures[l.lec].domain] || '', l.n, f(l.mean), pc(l.noMajor)])} /></details>
        </section>
        <div className="stack">
          <section className="card" aria-labelledby="dist-h"><h2 id="dist-h">توزيع الجمل على الفئات</h2>
            <ul className="bars">{A.bands.map(([name, n]) => (
              <li key={name} tabIndex={0} data-tip={`${pc(n / A.n)} من ${A.n} جملة`}><span className="b-name">{name}</span><span className="b-track"><i style={{ width: `${top ? (100 * n) / top : 0}%` }} /></span><span className="b-val">{n}</span></li>
            ))}</ul></section>
          <section className="card" aria-labelledby="who-h"><h2 id="who-h">المقيّمون</h2>
            <ul className="who">{A.raters.map((r) => (
              <li key={r.id}><div className="who-h"><span className="num">{r.id.slice(1)}</span><b>{raterName(r.id)}</b><span className="when">{r.id}</span><span className="who-m">المتوسط <b>{f(r.mean)}</b></span></div>
                <p>{sentences(r.n)}، أخطاء طفيفة: {r.minor}، جسيمة: {r.major}، بأوزان <bdi>MQM</bdi>: {ltr(f(r.mqm, 2))} للجملة، الوسيط {f(r.sec, 0)} ثانية للجملة.</p>
                {r.profile && <p className="when">العربية لغة أم: {r.profile.arabic}، الإنجليزية: {r.profile.english}، {r.profile.field}، {r.profile.translation}، شارك في المشروع: {r.profile.involved}</p>}</li>
            ))}</ul></section>
        </div>
      </div>
      <Sentences A={A} data={data} />
    </>
  );
}

const Tile = ({ name, value, ci, why }) => <div className="tile"><span>{name}</span><b>{value}</b>{ci && <small className="ci">مجال الثقة {P95}: {ci}</small>}{why && <small className="ci">{why}</small>}</div>;
const Table = ({ head, rows }) => <div className="scroll"><table><thead><tr>{head.map((h) => <th key={h} scope="col">{h}</th>)}</tr></thead><tbody>{rows.map((r) => <tr key={r[0]}>{r.map((c, i) => <td key={i}>{c}</td>)}</tr>)}</tbody></table></div>;

// 0 on the right, 100 on the left, like the bars below it.
function Gauge({ mean, ci }) {
  const BANDS = [[0, 25, 'غير مقبول'], [25, 45, 'ضعيف'], [45, 65, 'مقبول'], [65, 85, 'جيد'], [85, 100, 'جيد جداً']];
  return (
    <div className="gauge" role="img" aria-label={`المتوسط ${f(mean)} من 100${ci ? `، ومجال الثقة من ${f(ci[0])} إلى ${f(ci[1])}` : ''}`}>
      <div className="g-track">
        {BANDS.map(([a, b, n]) => <span key={n} className={mean >= a && (mean < b || b === 100) ? 'on' : ''} style={{ width: `${b - a}%` }}><em>{n}</em></span>)}
        {ci && <i className="g-ci" style={{ insetInlineStart: `${ci[0]}%`, width: `${ci[1] - ci[0]}%` }} />}
        <i className="g-dot" style={{ insetInlineStart: `${mean}%` }} />
      </div>
      <div className="g-ticks">{[0, 25, 45, 65, 85, 100].map((t) => <span key={t} style={{ insetInlineStart: `${t}%` }}>{t}</span>)}</div>
    </div>
  );
}

function Sentences({ A, data }) {
  const [kind, setKind] = useState('all');
  const [lec, setLec] = useState('');
  const [shown, setShown] = useState(PAGE);
  const rows = useMemo(() => A.rows.map((x) => { const s = x.r.map((r) => r.score); return { ...x, mean: s.reduce((a, b) => a + b, 0) / s.length, gap: Math.max(...s) - Math.min(...s), major: x.r.some(isMajor) }; }).sort((a, b) => a.mean - b.mean), [A]);
  const FILTERS = [['all', 'الكل', () => true], ['major', 'فيها خطأ جسيم', (x) => x.major], ['gap', 'فرق الدرجات 20 أو أكثر', (x) => x.gap >= 20]];
  const inLec = rows.filter((x) => !lec || x.lec === lec), list = inLec.filter(FILTERS.find(([k]) => k === kind)[2]);
  const pick = (fn) => { fn(); setShown(PAGE); };
  return (
    <section className="sents" aria-labelledby="sent-h">
      <div className="sec-h"><h2 id="sent-h">الجمل، من الأدنى درجة</h2></div>
      <div className="filters">
        <div className="pills" role="group" aria-label="تصفية الجمل">{FILTERS.map(([k, t, fn]) => <button key={k} aria-pressed={kind === k} onClick={() => pick(() => setKind(k))}>{t} <b>{inLec.filter(fn).length}</b></button>)}</div>
        <select aria-label="المحاضرة" value={lec} onChange={(e) => pick(() => setLec(e.target.value))}><option value="">كل المحاضرات</option>{A.lect.map((l) => <option key={l.lec} value={l.lec}>{l.lec}، {DOM[data.lectures[l.lec].domain]}</option>)}</select>
      </div>
      {!list.length && <p className="card none-yet">لا توجد جمل بهذه الصفة.</p>}
      <ul className="s-list">{list.slice(0, shown).map((x) => (
        <li key={x.it.id} className="card s-item">
          <div className="s-h"><b className="s-mean">{f(x.mean)}</b><span dir="ltr">{x.it.id}</span></div>
          <p lang="en" dir="ltr" className="s-en">{x.it.en}</p>
          {x.r.map((r, i) => <div key={i} className="s-ar"><span className="s-who">{x.by[i]}<b>{r.score}</b></span><Marked it={x.it} r={r} /></div>)}
        </li>
      ))}</ul>
      {list.length > shown && <button className="btn more" onClick={() => setShown(shown + PAGE)}>عرض المزيد (بقي {list.length - shown})</button>}
    </section>
  );
}

function Marked({ it, r }) {
  const w = it.ar.trim().split(/\s+/), out = [];
  for (let i = 0; i < w.length; i++) {
    const e = r.errors.find((x) => !x.missing && x.a === i);
    if (e) { out.push(<mark key={i} className={e.sev} title={e.sev === 'major' ? 'جسيم' : 'طفيف'}>{w.slice(e.a, e.b + 1).join(' ')}</mark>, ' '); i = e.b; } else out.push(w[i] + ' ');
  }
  return (
    <div><p>{out}{r.errors.filter((e) => e.missing).map((e, i) => <mark key={'m' + i} className={e.sev}>[محذوف{e.text ? ': ' + e.text : ''}]</mark>)}</p>
      {r.note && <p className="when">ملاحظة: {r.note}</p>}</div>
  );
}

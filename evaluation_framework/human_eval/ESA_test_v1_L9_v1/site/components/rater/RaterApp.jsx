'use client';
import { useEffect, useRef, useState } from 'react';
import { Done, Foot, Icon, Loading, Logos, Message, Top } from '../Shell';
import { Guide } from './Criteria';
import RateCard from './RateCard';
import Steps from './Steps';
import Welcome from './Welcome';
import { hashParams, save } from '@/lib/common';
import { openSession } from '@/lib/session';
import { TRAIN, orderFor } from '@/lib/study';

const FAIL = {
  none: ['link', 'تحتاج إلى رابطك الشخصي', 'افتح الصفحة من الرابط الكامل الذي أُرسل إليك.'],
  code: ['link', 'الرابط غير صحيح', 'تأكد من نسخ الرابط كاملاً، أو اطلبه من جديد ممن أرسله إليك.'],
  stopped: ['pause', 'أُوقف هذا الرابط', 'إجاباتك السابقة محفوظة. إذا أردت المتابعة فراسل من أرسل إليك الرابط.'],
  net: ['alert', 'تعذّر التحميل', 'تحقق من الاتصال بالإنترنت ثم أعد تحميل الصفحة. إجاباتك السابقة محفوظة.'],
};
const SYNC = { saving: 'جارٍ الحفظ…', saved: 'محفوظ', demo: 'معاينة لا تُحتسب' };
const STRIP = { offline: 'محفوظ على هذا الجهاز، وسنعيد الإرسال', stopped: 'أُوقف هذا الرابط، راسل من أرسله إليك' };

export default function RaterApp() {
  const [view, setView] = useState({ name: 'loading' });
  const [sync, setSync] = useState('');
  const S = useRef(null), order = useRef([]), drafts = useRef({}), dlg = useRef(null);
  const go = (name, i) => setView({ name, i, n: Math.random() });

  useEffect(() => {
    const reload = () => location.reload();
    addEventListener('hashchange', reload);
    const code = hashParams().get('k') || '';
    let gone = false;
    if (!code) go('fail', 'none');
    else openSession(code, (s) => { if (!gone) setSync(s); }).then((s) => {
      if (gone) return s.close();
      S.current = s; order.current = orderFor(code, s.data);
      if (!s.state.profile) go('welcome'); else if (!s.state.profile.trained) go('guide'); else resume();
    }).catch((e) => { if (!gone) go('fail', FAIL[e.message] ? e.message : 'net'); });
    return () => { gone = true; removeEventListener('hashchange', reload); S.current?.close(); };
  }, []); // eslint-disable-line react-hooks/exhaustive-deps
  useEffect(() => { if (!['item', 'train'].includes(view.name)) scrollTo(0, 0); }, [view]);

  const s = S.current, all = order.current, open = () => all.findIndex((x) => !s.state.ratings[x.id]);
  function resume() { const i = order.current.findIndex((x) => !S.current.state.ratings[x.id]); if (i < 0) go('finish'); else go('item', i); }
  function rated(i, x) {
    const it = all[i], n = all[i + 1];
    delete drafts.current[it.id];
    s.rate(it.id, x);
    if (!n) return resume();
    if (n.lec !== it.lec && !s.state.ratings[n.id]) { s.sync(); return go('rest', i + 1); }
    go('item', i + 1);
  }
  // Left without pressing save: a complete change to a saved answer is saved; anything else waits on this page.
  function left(id, old, d) {
    if (s.state.ratings[id] !== old) return;
    const { ms, ...now } = d, same = old && JSON.stringify([now.score, now.errors, now.note.trim()]) === JSON.stringify([old.score, old.errors, old.note || '']);
    if (same) return;
    if (old && d.score !== null && d.errors.every((e) => e.sev)) { delete drafts.current[id]; s.rate(id, { score: d.score, errors: d.errors, note: d.note.trim(), ms, t: Date.now() }); } else drafts.current[id] = d;
  }
  function trained() { s.setProfile({ ...s.state.profile, trained: true }); go('trained'); }

  const help = (
    <dialog ref={dlg} className="sheet" aria-label="التعليمات" onClick={(e) => e.target === dlg.current && dlg.current.close()}>
      <div className="sheet-in">
        <div className="sheet-h"><strong>التعليمات</strong><button className="icon-btn" aria-label="إغلاق" onClick={() => dlg.current.close()}><Icon name="close" /></button></div>
        <Guide />
      </div>
    </dialog>
  );
  const helpBtn = <button className="help" onClick={() => dlg.current.showModal()}><Icon name="book" /><span>التعليمات</span></button>;

  if (view.name === 'loading') return <><Top /><Loading /><Foot /></>;
  if (view.name === 'fail') { const [icon, h, t] = FAIL[view.i]; return <><Top /><Message icon={icon} title={h}>{t}</Message><Foot /></>; }
  if (view.name === 'welcome') return <><Top /><Welcome session={s} onDone={(p) => { s.setProfile(p); go('guide'); }} /><Foot /></>;
  if (view.name === 'guide') return (
    <><Top /><main className="wrap page"><Steps at={1} /><h1 className="title">طريقة التقييم</h1>
      <Guide />
      <div className="next-row"><button className="btn go big-go" data-next onClick={() => go('train', 0)}>ابدأ بثلاثة أمثلة تدريبية<Icon name="next" /></button></div></main><Foot /></>
  );
  if (view.name === 'train') { const t = TRAIN[view.i]; return (
    <div className="app">
      <Head count={<>مثال تدريبي <b>{view.i + 1}</b> من {TRAIN.length}</>} segs={TRAIN.map((x, i) => ({ n: 1, done: i < view.i ? 1 : 0, now: i === view.i }))} label={`المثال ${view.i + 1} من ${TRAIN.length}`} side={<span className="sync demo">لا يدخل في النتائج</span>} tools={helpBtn} />
      <RateCard key={view.n} item={t} check={t} saved={drafts.current[t.id]}
        onLeave={(d) => { drafts.current[t.id] = d; }} onBack={view.i ? () => go('train', view.i - 1) : null} onDone={() => (TRAIN[view.i + 1] ? go('train', view.i + 1) : trained())} />
      {help}</div>
  ); }
  if (view.name === 'trained') return (
    <><Top /><main className="wrap page center"><Steps at={3} /><Done title="انتهى التدريب">
      <p>الأمثلة الثلاثة لا تدخل في النتائج. من الآن تُحتسب إجاباتك. النص الرمادي حول الجملة للسياق فقط، فقيّم الجملة الواضحة وحدها.</p>
      <button className="btn go big-go" data-next onClick={resume}>ابدأ التقييم<Icon name="next" /></button></Done></main><Foot /></>
  );

  const done = s.done(), N = all.length, i = view.i, it = view.name === 'item' ? all[i] : null;
  // One part of the bar for each lecture, in this rater's order.
  const segs = [];
  for (const x of all) { const last = segs[segs.length - 1], d = s.state.ratings[x.id] ? 1 : 0; if (last?.lec === x.lec) { last.n++; last.done += d; } else segs.push({ lec: x.lec, n: 1, done: d, now: it?.lec === x.lec }); }
  const next = it && open(), old = it && s.state.ratings[it.id];
  const head = (
    <Head count={it ? <><span className="sr">الجملة </span><b>{i + 1}</b> من {N}</> : <>أنجزت <b>{done}</b> من {N}</>} h1={!!it} segs={segs} label={`أنجزت ${done} من ${N}`}
      back={old && next !== i && <button type="button" className="return" onClick={resume}>{next < 0 ? 'إنهاء المراجعة' : `العودة إلى الجملة ${next + 1}`}<Icon name="next" size={16} /></button>}
      side={<span className={'sync ' + sync} role="status">{SYNC[sync] && <><Icon name={sync === 'saved' ? 'cloud' : sync === 'saving' ? 'refresh' : 'eye'} size={20} /><span>{SYNC[sync]}</span></>}</span>}
      tools={helpBtn} strip={STRIP[sync]} />
  );
  if (it) {
    const L = s.data.lectures[it.lec];
    return (
      <div className="app">{head}
        <RateCard key={view.n} item={it} saved={drafts.current[it.id] || old}
          meta={<a href={L.page} target="_blank" rel="noopener noreferrer">MIT {L.course}, {L.speaker}</a>}
          onLeave={(d) => left(it.id, old, d)} onBack={i ? () => go('item', i - 1) : null} onDone={(x) => rated(i, x)} />
        {help}</div>
    );
  }
  if (view.name === 'rest') return (
    <div className="app">{head}<main className="wrap page center"><Done title="انتهت جمل هذه المحاضرة">
      <p>أنجزت {done} من {N} جملة. يمكنك إغلاق الصفحة والعودة لاحقاً من الرابط نفسه، أو المتابعة الآن.</p>
      <button className="btn go big-go" data-next onClick={() => go('item', view.i)}>متابعة<Icon name="next" /></button></Done></main>{help}</div>
  );
  return <div className="app">{head}<Finish key={view.n} session={s} review={() => go('item', 0)} />{help}</div>;
}

function Head({ count, h1 = true, segs, label, back, side, tools, strip }) {
  const T = h1 ? 'h1' : 'p', sum = segs.reduce((a, x) => a + x.n, 0), done = segs.reduce((a, x) => a + x.done, 0);
  return (
    <header className="head">
      <div className="head-in">
        <Logos />
        <div className="mid"><T id="at" tabIndex={-1} className="count">{count}</T>{back}</div>
        <div className="tools">{side}{tools}</div>
        <div className="segs" role="progressbar" aria-label="التقدّم" aria-valuetext={label} aria-valuemin={0} aria-valuemax={sum} aria-valuenow={done}>
          {segs.map((x, k) => <i key={k} className={x.now ? 'now' : ''} style={{ flexGrow: x.n }}><u style={{ width: `${(100 * x.done) / x.n}%` }} /></i>)}
        </div>
      </div>
      {strip && <p className="strip" role="alert"><Icon name="alert" size={18} />{strip}</p>}
    </header>
  );
}

function Finish({ session, review }) {
  const [arrived, setArrived] = useState(null);
  const send = () => { setArrived(null); session.sync().then(setArrived); };
  useEffect(send, []); // eslint-disable-line react-hooks/exhaustive-deps
  return (
    <main className="wrap page center"><Done title="اكتمل التقييم، شكراً لك" icon={arrived ? 'check' : arrived === false ? 'alert' : 'refresh'}>
      <p role="status">{session.demo ? 'هذه معاينة، ولم تُرسل أي إجابة.' : arrived === null ? 'جارٍ حفظ آخر الإجابات…' : arrived ? 'وصلت إجاباتك كلها. يمكنك إغلاق الصفحة.' : 'لم تصل آخر الإجابات بعد، وهي محفوظة على هذا الجهاز. تحقق من الاتصال ثم أعد الإرسال.'}</p>
      <div className="actions">
        {arrived === false && <button className="btn go" onClick={send}><Icon name="refresh" />إعادة الإرسال</button>}
        <button className="btn" onClick={review}>مراجعة إجاباتي</button>
        <button className="btn" onClick={() => save('ratings.json', JSON.stringify(session.state), 'application/json')}><Icon name="download" />تنزيل نسخة من إجاباتي</button>
      </div>
    </Done></main>
  );
}

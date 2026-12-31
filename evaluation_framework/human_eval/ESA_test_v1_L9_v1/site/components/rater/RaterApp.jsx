'use client';
import { useEffect, useRef, useState } from 'react';
import { Foot, Icon, Loading, Logos, Message, Top } from '../Shell';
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
  const helpBtn = <button className="btn small" onClick={() => dlg.current.showModal()}><Icon name="book" size={18} />التعليمات</button>;

  if (view.name === 'loading') return <><Top /><Loading /><Foot /></>;
  if (view.name === 'fail') { const [icon, h, t] = FAIL[view.i]; return <><Top /><Message icon={icon} title={h}>{t}</Message><Foot /></>; }
  if (view.name === 'welcome') return <><Top /><Welcome session={s} onDone={(p) => { s.setProfile(p); go('guide'); }} /><Foot /></>;
  if (view.name === 'guide') return (
    <><Top /><main className="wrap page"><Steps at={1} /><h1 className="title">طريقة التقييم</h1>
      <div className="card"><Guide /></div>
      <div className="actions end"><button className="btn go" data-next onClick={() => go('train', 0)}>ابدأ بثلاثة أمثلة تدريبية<Icon name="next" /></button></div></main><Foot /></>
  );
  if (view.name === 'train') { const t = TRAIN[view.i]; return (
    <><header className="bar"><div className="wrap"><Logos /><span className="grow" />{helpBtn}</div></header>
      <main className="wrap page work"><Steps at={2} />
        <RateCard key={view.n} item={t} check={t} saved={drafts.current[t.id]} title={`مثال تدريبي ${view.i + 1} من ${TRAIN.length}`} meta="لا يدخل في النتائج"
          onLeave={(d) => { drafts.current[t.id] = d; }} onBack={view.i ? () => go('train', view.i - 1) : null} onDone={() => (TRAIN[view.i + 1] ? go('train', view.i + 1) : trained())} />
      </main>{help}</>
  ); }
  if (view.name === 'trained') return (
    <><Top /><main className="wrap page center"><Steps at={3} /><div className="message card"><span className="badge-icon ok"><Icon name="check" size={28} /></span><h1>انتهى التدريب</h1>
      <p>الأمثلة الثلاثة لا تدخل في النتائج. من الآن تُحتسب إجاباتك. النص الرمادي حول الجملة للسياق فقط، فقيّم الجملة الواضحة وحدها.</p>
      <button className="btn go" data-next onClick={resume}>ابدأ التقييم<Icon name="next" /></button></div></main><Foot /></>
  );

  const done = s.done(), N = all.length;
  const bar = (
    <header className="bar"><div className="wrap">
      <Logos />
      <div className="progress"><span className="count" id="count">أنجزت <b>{done}</b> من {N}</span><div className="meter" role="progressbar" aria-labelledby="count" aria-valuemin={0} aria-valuemax={N} aria-valuenow={done}><i style={{ width: `${(100 * done) / N}%` }} /></div></div>
      <span className={'sync ' + sync} role="status">{SYNC[sync] && <>{sync === 'saved' && <Icon name="check" size={16} />}{SYNC[sync]}</>}</span>
      {helpBtn}
    </div>{STRIP[sync] && <p className="strip" role="alert"><Icon name="alert" size={18} />{STRIP[sync]}</p>}</header>
  );
  if (view.name === 'item') {
    const i = view.i, it = all[i], L = s.data.lectures[it.lec], next = open(), old = s.state.ratings[it.id];
    return (
      <>{bar}<main className="wrap page work">
        <RateCard key={view.n} item={it} saved={drafts.current[it.id] || old} title={`الجملة ${i + 1} من ${N}`}
          meta={<a href={L.page} target="_blank" rel="noopener noreferrer" dir="ltr">MIT {L.course}, {L.speaker}</a>}
          extra={old && next !== i && <button type="button" className="link" onClick={resume}>{next < 0 ? 'إنهاء المراجعة' : `العودة إلى الجملة ${next + 1}`}</button>}
          onLeave={(d) => left(it.id, old, d)} onBack={i ? () => go('item', i - 1) : null} onDone={(x) => rated(i, x)} />
      </main>{help}</>
    );
  }
  if (view.name === 'rest') return (
    <>{bar}<main className="wrap page center"><div className="message card"><span className="badge-icon ok"><Icon name="check" size={28} /></span><h1>انتهت جمل هذه المحاضرة</h1>
      <p>أنجزت {done} من {N} جملة. يمكنك إغلاق الصفحة والعودة لاحقاً من الرابط نفسه، أو المتابعة الآن.</p>
      <button className="btn go" data-next onClick={() => go('item', view.i)}>متابعة<Icon name="next" /></button></div></main>{help}<Foot /></>
  );
  return <>{bar}<Finish key={view.n} session={s} review={() => go('item', 0)} />{help}<Foot /></>;
}

function Finish({ session, review }) {
  const [arrived, setArrived] = useState(null);
  const send = () => { setArrived(null); session.sync().then(setArrived); };
  useEffect(send, []); // eslint-disable-line react-hooks/exhaustive-deps
  return (
    <main className="wrap page center"><div className="message card">
      <span className={'badge-icon' + (arrived ? ' ok' : '')}><Icon name={arrived ? 'check' : arrived === false ? 'alert' : 'refresh'} size={28} /></span>
      <h1>اكتمل التقييم، شكراً لك</h1>
      <p role="status">{session.demo ? 'هذه معاينة، ولم تُرسل أي إجابة.' : arrived === null ? 'جارٍ حفظ آخر الإجابات…' : arrived ? 'وصلت إجاباتك كلها. يمكنك إغلاق الصفحة.' : 'لم تصل آخر الإجابات بعد، وهي محفوظة على هذا الجهاز. تحقق من الاتصال ثم أعد الإرسال.'}</p>
      <div className="actions">
        {arrived === false && <button className="btn go" onClick={send}><Icon name="refresh" />إعادة الإرسال</button>}
        <button className="btn" onClick={review}>مراجعة إجاباتي</button>
        <button className="btn" onClick={() => save('ratings.json', JSON.stringify(session.state), 'application/json')}><Icon name="download" />تنزيل نسخة من إجاباتي</button>
      </div>
    </div></main>
  );
}

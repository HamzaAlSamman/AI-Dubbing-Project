'use client';
import { useCallback, useEffect, useRef, useState } from 'react';
import { Foot, Icon, Loading, Logos, Message, Top } from '../Shell';
import { hashParams, raterName, status, when } from '@/lib/common';
import { download } from '@/lib/export';

const MAX = 20;
const people = (n) => (n === 1 ? 'مقيّم واحد' : n === 2 ? 'مقيّمان' : n < 11 ? `${n} مقيّمين` : `${n} مقيّماً`);
const link = (r) => `${location.origin}/#k=${r.code}`;
const letter = (r, N) => `مرحباً${r.label ? ' ' + r.label : ''}، بحاجة إلى مساعدتك في تقييم ترجمة لمشروع تخرجي. ستقرأ ${N} جملة علمية بالإنجليزية مع ترجمتها، وتعلّم الأخطاء، وتعطي كل جملة درجة. التعليمات داخل الصفحة.
يستغرق ذلك ساعتين إلى ثلاث، ويمكنك التوقف والعودة من الرابط نفسه.
الرابط خاص بك، فلا تشاركه، ولا تناقش الجمل مع أي مقيّم آخر، ولا تستعمل ترجمة آلية أو ذكاء اصطناعي.
${link(r)}`;
const CHIP = { 'أنهى': 'ok', 'يعمل': 'go', 'موقوف': 'stop' };

export default function AdminApp() {
  const [view, setView] = useState('loading');
  const [S, setS] = useState(null);
  const [fresh, setFresh] = useState([]);
  const [toast, setToast] = useState('');
  const ctx = useRef({}), at = useRef(0), tt = useRef(null);

  const say = useCallback((t) => { setToast(t); clearTimeout(tt.current); tt.current = setTimeout(() => setToast(''), 3500); }, []);
  const api = useCallback(async (method, body, path = '/api/raters') => {
    const { key, test } = ctx.current;
    const r = await fetch(path + (test ? '?test=1' : ''), { method, cache: 'no-store', headers: { Authorization: 'Bearer ' + key, 'Content-Type': 'application/json' }, body: body && JSON.stringify(body) });
    if (!r.ok) throw r.status;
    return r.json();
  }, []);
  const load = useCallback(async (made = []) => { const x = await api('GET'); at.current = Date.now(); setFresh(made); setS(x); }, [api]);

  useEffect(() => {
    const h = hashParams();
    if (h.get('k')) localStorage.setItem('esa-admin', h.get('k'));
    ctx.current = { key: h.get('k') || localStorage.getItem('esa-admin') || '', test: h.get('test') === '1' };
    const again = () => location.reload();
    const back = () => { if (!document.hidden && at.current && Date.now() - at.current > 60000 && document.activeElement?.type !== 'text') load().catch(() => {}); };
    addEventListener('hashchange', again);
    document.addEventListener('visibilitychange', back);
    (async () => {
      try { ctx.current.data = await fetch('/data.json').then((r) => { if (!r.ok) throw 0; return r.json(); }); await load(); setView('ready'); } catch (e) { setView(e === 401 ? 'key' : 'net'); }
    })();
    return () => { removeEventListener('hashchange', again); document.removeEventListener('visibilitychange', back); };
  }, [load]);

  if (view === 'loading') return <><Top /><Loading /><Foot /></>;
  if (view === 'key') return <><Top /><Message icon="lock" title="هذه الصفحة لصاحب الدراسة">افتحها من رابط لوحة التحكم الكامل.</Message><Foot /></>;
  if (view === 'net') return <><Top /><Message title="تعذّر التحميل">تحقق من الاتصال ثم أعد تحميل الصفحة.</Message><Foot /></>;

  const { data, test } = ctx.current, N = data.items.length;
  const on = S.raters.filter((r) => r.active || r.done >= N), off = S.raters.filter((r) => !on.includes(r));
  const fin = on.filter((r) => r.done >= N).length, sum = on.reduce((s, r) => s + r.done, 0), any = S.raters.some((r) => r.done);
  const final = fin >= 2 && fin === on.length;
  // Runs one action: the button waits, and a failure is said, never hidden.
  const tools = {
    N, say, api, load,
    copy: async (t, said) => {
      try { await navigator.clipboard.writeText(t); } catch {
        const a = document.createElement('textarea');
        a.value = t; a.style.cssText = 'position:fixed;opacity:0'; document.body.append(a); a.select();
        const ok = document.execCommand('copy'); a.remove();
        if (!ok) return say('تعذّر النسخ. انسخ النص من «المزيد».');
      }
      say(said);
    },
    get: async (kind, id) => download(kind, data, await api('GET', null, '/api/results'), id),
  };

  return (
    <>
      <header className="bar"><div className="wrap"><Logos /><strong className="bar-t">لوحة تحكم التقييم</strong><span className="grow" />
        <Act tools={tools} className="btn small" run={async () => { await load(); say('حُدّثت الأرقام'); }}><Icon name="refresh" size={18} />تحديث</Act></div></header>
      <main className="wrap page admin">
        <h1 className="sr">لوحة تحكم التقييم</h1>
        {test && <p className="notice gold"><Icon name="alert" />وضع التجربة: هذه الحسابات لا تدخل في النتائج.</p>}
        <section className="tiles" aria-label="ملخص">
          <div className="tile"><span>المقيّمون</span><b>{on.length}</b></div>
          <div className="tile"><span>أنهوا التقييم</span><b>{fin}<small> من {on.length}</small></b></div>
          <div className="tile"><span>الإجابات</span><b>{sum}<small> من {on.length * N}</small></b><Meter value={sum} max={on.length * N} label="مجموع الإجابات" /></div>
          <div className="tile"><span>النتيجة</span><b className="word">{!any ? 'لم تبدأ' : final ? 'نهائية' : 'مؤقتة'}</b></div>
        </section>

        <AddForm tools={tools} />

        <section aria-labelledby="raters-h">
          <div className="sec-h"><h2 id="raters-h">المقيّمون</h2>
            <p>{on.length ? `${people(on.length)}.${fin < on.length ? ' لكل واحد رسالة فيها رابطه الخاص: انسخها وأرسلها إليه.' : ' أنهى الجميع.'}` : 'لا يوجد مقيّمون بعد. أضف أول واحد من الأعلى.'}</p></div>
          <div className="raters">{on.map((r) => <Rater key={r.id} r={r} tools={tools} fresh={fresh.includes(r.id)} first={fresh[0] === r.id} />)}</div>
          {off.length > 0 && <details className="offs"><summary><Icon name="down" size={18} />الموقوفون ({off.length})</summary><div className="raters">{off.map((r) => <Rater key={r.id} r={r} tools={tools} />)}</div></details>}
        </section>

        <section className="card data" aria-labelledby="data-h">
          <div><h2 id="data-h">النتائج والبيانات</h2>
            <p>{any ? 'ملف Excel للقراءة، وملفا CSV وJSON للتحليل. تضم الملفات إجابات الجميع، ولا تضم الأسماء ولا الروابط.' : 'تعمل أزرار التنزيل عند وصول أول إجابة.'}</p>
            <p>تصبح النتيجة نهائية عندما ينهي مقيّمان على الأقل {N} جملة ولا يبقى مقيّم لم ينهِ. أوقف من لن يكمل.</p></div>
          <div className="actions">
            <a className="btn go" href={`/results#k=${S.resultsKey}${test ? '&test=1' : ''}`} target="_blank" rel="noopener"><Icon name="chart" />عرض النتائج</a>
            {[['xlsx', 'تنزيل Excel'], ['csv', 'CSV'], ['json', 'JSON']].map(([k, t]) => <Act key={k} tools={tools} disabled={!any} run={() => tools.get(k)}><Icon name="download" size={18} />{t}</Act>)}
          </div>
        </section>
      </main>
      <div id="toast" className={toast ? 'show' : ''} role="status">{toast}</div>
      <Foot />
    </>
  );
}

const Meter = ({ value, max, label }) => (
  <div className="meter" role="progressbar" aria-label={label} aria-valuemin={0} aria-valuemax={max} aria-valuenow={value}><i style={{ width: `${max ? (100 * value) / max : 0}%` }} /></div>
);

function Act({ tools, run, disabled, className = 'btn', type = 'button', children }) {
  const [busy, setBusy] = useState(false);
  const click = async () => {
    setBusy(true);
    try { await run(); } catch (e) { tools.say(e === 400 ? 'تعذّر ذلك. الحد الأقصى 50 مقيّماً.' : 'لم يتم. تحقق من الاتصال ثم أعد المحاولة.'); } finally { setBusy(false); }
  };
  return <button type={type} className={className} disabled={disabled || busy} aria-busy={busy || undefined} onClick={click}>{children}</button>;
}

function AddForm({ tools }) {
  const [n, setN] = useState('1');
  const [busy, setBusy] = useState(false);
  const step = (d) => setN(String(Math.min(MAX, Math.max(1, (Number(n) || 1) + d))));
  const count = Number(n), ok = Number.isInteger(count) && count >= 1 && count <= MAX;
  const add = async (e) => {
    e.preventDefault();
    if (!ok) return;
    setBusy(true);
    try {
      const { made } = await tools.api('POST', { count });
      await tools.load(made);
      setN('1');
      tools.say(made.length === 1 ? 'تمت الإضافة. انسخ رسالته وأرسلها إليه.' : 'تمت الإضافة. انسخ رسالة كل واحد وأرسلها إليه.');
    } catch (x) { tools.say(x === 400 ? 'تعذّر ذلك. الحد الأقصى 50 مقيّماً.' : 'لم يتم. تحقق من الاتصال ثم أعد المحاولة.'); } finally { setBusy(false); }
  };
  return (
    <form className="card add" onSubmit={add} noValidate>
      <label htmlFor="num">كم شخصاً تريد إضافته؟</label>
      <div className="step">
        <button type="button" aria-label="زيادة" onClick={() => step(1)} disabled={count >= MAX}><Icon name="plus" /></button>
        <input id="num" type="number" inputMode="numeric" min={1} max={MAX} value={n} aria-invalid={!ok} onChange={(e) => setN(e.target.value)} />
        <button type="button" aria-label="إنقاص" onClick={() => step(-1)} disabled={count <= 1}><Icon name="minus" /></button>
      </div>
      <button className="btn go" disabled={busy || !ok}>إضافة</button>
      <ol><li><b>1.</b> أضف</li><li><b>2.</b> انسخ الرسالة وأرسلها</li><li><b>3.</b> تابع التقدّم ثم اعرض النتائج</li></ol>
      <p className="field-e" role="alert">{ok ? '' : `اكتب عدداً من 1 إلى ${MAX}.`}</p>
    </form>
  );
}

function Rater({ r, tools, fresh, first }) {
  const { N, say, api, load, copy, get } = tools;
  const [name, setName] = useState(r.label);
  const [canShare, setCanShare] = useState(false);
  const box = useRef(null), saved = useRef(r.label);
  const st = status(r, r.done, N), off = !r.active, who = raterName(r.id), mine = { ...r, label: name.trim() };
  useEffect(() => { setCanShare(!!navigator.share && matchMedia('(pointer:coarse)').matches); }, []);
  useEffect(() => { setName(r.label); saved.current = r.label; }, [r.label]);
  useEffect(() => { if (first) box.current?.scrollIntoView({ behavior: 'smooth', block: 'center' }); }, [first]);
  const keep = async () => {
    const v = name.trim();
    if (v === saved.current) return;
    try { await api('PATCH', { id: r.id, label: v }); saved.current = v; say('حُفظ الاسم'); } catch { say('لم يُحفظ الاسم. أعد المحاولة.'); }
  };
  return (
    <article ref={box} id={'r-' + r.id} className={'rater card' + (off ? ' off' : '') + (fresh ? ' fresh' : '')} aria-label={who}>
      <div className="rater-h"><span className="num">{r.id.slice(1)}</span><h3>{who}</h3><span className={'chip ' + (CHIP[st] || '')}>{st}</span></div>
      <input type="text" className="name" value={name} maxLength={60} placeholder="اسمه (اختياري)" aria-label={'اسم ' + who} autoComplete="off" onChange={(e) => setName(e.target.value)} onBlur={keep} onKeyDown={(e) => { if (e.key === 'Enter') e.currentTarget.blur(); }} />
      <div className="rater-p"><Meter value={r.done} max={N} label="التقدّم" /><span><b>{r.done}</b> من {N}</span></div>
      <p className="when">{r.updated ? 'آخر حفظ: ' + when(r.updated) : 'لم تصل منه إجابات بعد.'}</p>
      <div className="actions">
        {r.done >= N ? <Act tools={tools} className="btn go" run={() => get('xlsx', r.id)}><Icon name="download" size={18} />تنزيل إجاباته</Act>
          : !off && <Act tools={tools} className="btn go" run={() => copy(letter(mine, N), `نُسخت رسالة ${who}. الصقها في واتساب أو البريد.`)}><Icon name="copy" size={18} />نسخ الرسالة</Act>}
        {!off && r.done < N && canShare && <Act tools={tools} run={() => navigator.share({ text: letter(mine, N) }).catch(() => {})}><Icon name="share" size={18} />مشاركة</Act>}
      </div>
      <details><summary><Icon name="down" size={18} />المزيد</summary>
        <p className="letter">{letter(mine, N)}</p>
        <div className="actions">
          <Act tools={tools} className="btn small" run={() => copy(link(r), 'نُسخ الرابط')}><Icon name="link" size={18} />نسخ الرابط فقط</Act>
          <Act tools={tools} className="btn small" run={async () => { await api('PATCH', { id: r.id, active: off }); await load(); say(off ? `عاد رابط ${who} إلى العمل` : `أُوقف رابط ${who}. إجاباته محفوظة.`); }}><Icon name={off ? 'play' : 'pause'} size={18} />{off ? 'إعادة التشغيل' : 'إيقاف هذا المقيّم'}</Act>
        </div>
        {!off && <p className="when">الإيقاف يمنعه من فتح الرابط، ولا يحذف إجاباته. يمكنك إعادة تشغيله متى شئت.</p>}
        {r.done > 0 && <div className="actions files"><span>تنزيل إجاباته:</span>{[['xlsx', 'Excel'], ['csv', 'CSV'], ['json', 'JSON']].map(([k, t]) => <Act key={k} tools={tools} className="btn small" run={() => get(k, r.id)}>{t}</Act>)}</div>}
      </details>
    </article>
  );
}

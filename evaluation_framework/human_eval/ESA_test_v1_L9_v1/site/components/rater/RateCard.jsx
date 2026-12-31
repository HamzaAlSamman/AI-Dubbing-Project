'use client';
import { Fragment, useEffect, useRef, useState } from 'react';
import { Icon } from '../Shell';
import { SCALE, SCORES, bandOf } from '@/lib/study';

const SEV = [['minor', 'طفيف', 'لا يمس المعنى الأساسي'], ['major', 'جسيم', 'يربك المعنى أو يخالف الأصل']];
const HELP = 'esa-hide-help';

// Time on the sentence counts only while the page is visible.
function useTimer(from) {
  const t = useRef(null);
  t.current ??= { ms: from, since: null };
  useEffect(() => {
    const c = t.current, tick = () => { if (c.since) c.ms += Date.now() - c.since; c.since = document.hidden ? null : Date.now(); };
    tick();
    document.addEventListener('visibilitychange', tick);
    return () => { document.removeEventListener('visibilitychange', tick); if (c.since) c.ms += Date.now() - c.since; c.since = null; };
  }, []);
  return () => t.current.ms + (t.current.since ? Date.now() - t.current.since : 0);
}

const Ctx = ({ children }) => (children ? <p className="ctx">{children}</p> : null);

export default function RateCard({ item, saved, title, meta, extra, check, onBack, onLeave, onDone }) {
  const [errs, setErrs] = useState(() => (saved?.errors || []).map((e) => ({ ...e })));
  const [score, setScore] = useState(saved?.score ?? null);
  const [note, setNote] = useState(saved?.note || '');
  const [noteOpen, setNoteOpen] = useState(!!saved?.note);
  const [start, setStart] = useState(null);
  const [over, setOver] = useState(null);
  const [msg, setMsg] = useState('');
  const [verdict, setVerdict] = useState(null);
  const [help, setHelp] = useState(true);
  const elapsed = useTimer(saved?.ms || 0);
  const head = useRef(null), rows = useRef([]), after = useRef(null);

  useEffect(() => { setHelp(localStorage.getItem(HELP) !== '1'); scrollTo(0, 0); head.current?.focus({ preventScroll: true }); }, []);
  useEffect(() => { if (verdict) after.current?.scrollIntoView({ block: 'center', behavior: 'smooth' }); }, [verdict]);
  // Going back or forward without saving must not lose the work on screen.
  const live = useRef(null);
  live.current = () => ({ score, errors: errs, note, ms: elapsed() });
  useEffect(() => () => onLeave?.(live.current()), []); // eslint-disable-line react-hooks/exhaustive-deps

  const words = item.ar.trim().split(/\s+/);
  const at = (i) => errs.findIndex((e) => !e.missing && i >= e.a && i <= e.b);
  const set = (list) => { setErrs(list); setMsg(''); };

  function tap(i) {
    setMsg('');
    if (start === null) {
      const k = at(i);
      if (k >= 0) { rows.current[k]?.scrollIntoView({ block: 'nearest', behavior: 'smooth' }); rows.current[k]?.querySelector('button')?.focus({ preventScroll: true }); return; }
      setStart(i); setOver(i);
      return;
    }
    const a = Math.min(start, i), b = Math.max(start, i);
    setStart(null); setOver(null);
    if (errs.some((e) => !e.missing && e.a <= b && e.b >= a)) { setMsg('هذا التحديد يتداخل مع خطأ معلَّم. احذف القديم أولاً.'); return; }
    setErrs([...errs, { a, b, text: words.slice(a, b + 1).join(' '), sev: null }]);
  }
  function submit(e) {
    e.preventDefault();
    if (start !== null) return setMsg('أكمل تحديد الخطأ أولاً: اضغط على آخر كلمة فيه.');
    if (errs.some((x) => !x.sev)) return setMsg('اختر شدة كل خطأ: طفيف أو جسيم.');
    if (score === null) return setMsg('اختر الدرجة أولاً.');
    setMsg('');
    const x = { score, errors: errs, note: note.trim(), ms: elapsed(), t: Date.now() };
    if (check && !verdict) return setVerdict(check.ok(x) ? 'near' : 'far');
    onDone(x);
  }
  const kind = (i) => {
    if (start !== null && i >= Math.min(start, over ?? start) && i <= Math.max(start, over ?? start)) return 'start';
    const k = at(i);
    return k < 0 ? '' : errs[k].sev || 'none';
  };
  const band = score === null ? null : bandOf(score);
  const toggleHelp = () => { localStorage.setItem(HELP, help ? '1' : '0'); setHelp(!help); };

  return (
    <form className="rate" onSubmit={submit} noValidate>
      <div className="rate-head">
        <h1 ref={head} tabIndex={-1}>{title}</h1>
        {meta && <span className="meta">{meta}</span>}
        {extra}
      </div>

      <div className="pair">
        <section className="card src" lang="en" dir="ltr" aria-label="الأصل بالإنجليزية">
          <div className="stay">
            <p className="label" lang="ar" dir="rtl">الأصل</p>
            <Ctx>{item.pre_en && '…\u00a0' + item.pre_en}</Ctx>
            <p className="text">{item.en}</p>
            <Ctx>{item.post_en && item.post_en + '\u00a0…'}</Ctx>
          </div>
        </section>
        <section className="card tgt" aria-label="الترجمة العربية">
          <p className="label"><span className="num">1</span>علّم الأخطاء في الترجمة</p>
          <Ctx>{item.pre_ar && '…\u00a0' + item.pre_ar}</Ctx>
          <p className="text" onMouseLeave={() => start !== null && setOver(start)}>
            {words.map((w, i) => {
              const k = kind(i), joined = k && i + 1 < words.length && kind(i + 1) === k && (k === 'start' || at(i) === at(i + 1));
              return (
                <Fragment key={i}>
                  <span className={'w ' + k} role="button" tabIndex={0} onClick={() => tap(i)} onMouseEnter={() => start !== null && setOver(i)}
                    onKeyDown={(e) => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); tap(i); } }}>{w}</span>
                  {joined ? <span className={'gap ' + k}> </span> : ' '}
                </Fragment>
              );
            })}
          </p>
          <Ctx>{item.post_ar && item.post_ar + '\u00a0…'}</Ctx>
          <p className={'hint' + (start !== null ? ' live' : '')} role="status">
            {start !== null ? 'اضغط على آخر كلمة في الخطأ، أو على الكلمة نفسها مرة أخرى.' : errs.length ? '' : 'اضغط على الكلمات الخاطئة لتعليمها. إذا لم تجد خطأً فانتقل إلى الدرجة.'}
          </p>
          {errs.length > 0 && (
            <ul className="errs">
              {errs.map((e, k) => (
                <li key={k} className={'err ' + (e.sev || 'none')} ref={(n) => { rows.current[k] = n; }}>
                  {e.missing
                    ? <input type="text" value={e.text || ''} maxLength={200} placeholder="ما الذي حُذف؟ (اختياري)" aria-label="ما الذي حُذف؟" onChange={(x) => set(errs.map((y, j) => (j === k ? { ...y, text: x.target.value } : y)))} onKeyDown={(x) => x.key === 'Enter' && x.preventDefault()} />
                    : <span className="txt">«{e.text}»</span>}
                  <button type="button" className="icon-btn" aria-label="إزالة الخطأ" title="إزالة" onClick={() => set(errs.filter((_, j) => j !== k))}><Icon name="close" size={18} /></button>
                  <span className="seg" role="group" aria-label="شدة الخطأ">
                    {SEV.map(([v, t, why]) => (
                      <button key={v} type="button" className={v} aria-pressed={e.sev === v} onClick={() => set(errs.map((y, j) => (j === k ? { ...y, sev: v } : y)))}><b>{t}</b><small>{why}</small></button>
                    ))}
                  </span>
                </li>
              ))}
            </ul>
          )}
          <button type="button" className="btn quiet missing" onClick={() => set([...errs, { missing: true, text: '', sev: null }])}><Icon name="plus" size={18} />نص محذوف</button>
        </section>
      </div>

      <fieldset className={'card score' + (help ? '' : ' brief')}>
        <legend className="sr">الدرجة من 0 إلى 100</legend>
        <div className="label"><span className="num">2</span>أعطِ الجملة درجة من 0 إلى 100
          <button type="button" className="link" aria-pressed={help} onClick={toggleHelp}>{help ? 'إخفاء الشرح' : 'إظهار الشرح'}</button>
        </div>
        <div className="bands">
          {SCALE.map(([, range, name, text], i) => (
            <div key={name} className={'band' + (band === i ? ' on' : '')}>
              <div className="band-h"><b>{name}</b><bdi dir="ltr">{range}</bdi></div>
              <p>{text}</p>
              <div className="nums">
                {SCORES[i].map((s) => (
                  <label key={s}><input type="radio" name="score" value={s} data-score={s} checked={score === s} aria-label={`${s}، ${name}`} onChange={() => { setScore(s); setMsg(''); }} /><span>{s}</span></label>
                ))}
              </div>
            </div>
          ))}
        </div>
        {noteOpen
          ? <div className="field note-f"><label htmlFor="note">ملاحظة (اختياري)</label><input type="text" id="note" maxLength={300} value={note} onChange={(e) => setNote(e.target.value)} /></div>
          : <button type="button" className="btn quiet" onClick={() => { setNoteOpen(true); setTimeout(() => document.getElementById('note')?.focus(), 0); }}><Icon name="note" size={18} />ملاحظة (اختياري)</button>}
      </fieldset>

      {verdict && (
        <div className={'notice ' + (verdict === 'near' ? 'teal' : 'gold')} ref={after} role="status"><Icon name={verdict === 'near' ? 'check' : 'alert'} />
          <p><b>{verdict === 'near' ? 'تقييمك قريب من المتوقع. ' : 'تقييمك مختلف عن المتوقع. '}</b>{check.why}</p></div>
      )}

      <div className="dock"><div className="wrap">
        <p className={'dock-msg' + (msg ? ' bad' : '')} role="alert">{msg}</p>
        <p className="dock-sum">{score === null ? 'لم تختر الدرجة بعد' : <>الدرجة <b>{score}</b>، {SCALE[band][2]}</>}{errs.length > 0 && <> · الأخطاء <b>{errs.length}</b></>}</p>
        {onBack && <button type="button" className="btn" onClick={onBack}><Icon name="prev" />السابق</button>}
        <button className="btn go" data-next>{check ? (verdict ? 'التالي' : 'تحقق') : 'حفظ والتالي'}<Icon name={check && !verdict ? 'check' : 'next'} /></button>
      </div></div>
    </form>
  );
}

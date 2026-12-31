'use client';
import { useEffect, useLayoutEffect, useRef, useState } from 'react';
import { Icon } from '../Shell';
import { SCALE, SCORES, bandOf } from '@/lib/study';

const SEV = [['minor', 'طفيف', 'لا يمس المعنى الأساسي'], ['major', 'جسيم', 'يربك المعنى أو يخالف الأصل']];
const SIZES = 5; // text sizes in globals.css, largest first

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

// Phones and narrow tablets: the severity question and the scores take turns at the bottom of the screen.
function useCompact() {
  const [on, setOn] = useState(() => matchMedia('(max-width: 900px)').matches);
  useEffect(() => {
    const m = matchMedia('(max-width: 900px)'), f = () => setOn(m.matches);
    m.addEventListener('change', f);
    return () => m.removeEventListener('change', f);
  }, []);
  return on;
}

// The largest text size at which the whole sentence fits above the scores. It depends on length and screen only.
function useFit(stage, dock) {
  useLayoutEffect(() => {
    let w = 0, h = 0;
    const fit = () => {
      const el = stage.current, css = getComputedStyle(el);
      const room = innerHeight - el.offsetTop - dock.current.offsetHeight - parseFloat(css.paddingTop) - parseFloat(css.paddingBottom);
      w = innerWidth; h = innerHeight;
      for (let i = 0; i < SIZES; i++) { el.dataset.size = i; if (el.firstElementChild.offsetHeight <= room) break; }
    };
    const resized = () => { if (innerWidth !== w || Math.abs(innerHeight - h) > 120) fit(); }; // not for a phone's address bar
    fit();
    document.fonts.ready.then(() => stage.current && fit());
    addEventListener('resize', resized);
    return () => removeEventListener('resize', resized);
  }, []); // eslint-disable-line react-hooks/exhaustive-deps
}

const mouse = (e) => e.pointerType === 'mouse'; // a finger has no hover
const Ctx = ({ children }) => (children ? <p className="ctx">{children}</p> : null);

export default function RateCard({ item, saved, meta, check, onBack, onLeave, onDone }) {
  const [errs, setErrs] = useState(() => (saved?.errors || []).map((e) => ({ ...e })));
  const [score, setScore] = useState(saved?.score ?? null);
  const [note, setNote] = useState(saved?.note || '');
  const [noteOpen, setNoteOpen] = useState(!!saved?.note);
  const [start, setStart] = useState(null);
  const [over, setOver] = useState(null);
  const [active, setActive] = useState(null); // the error whose severity is being asked
  const [tab, setTab] = useState(saved?.score != null ? bandOf(saved.score) : null);
  const [peek, setPeek] = useState(null);
  const [msg, setMsg] = useState('');
  const [verdict, setVerdict] = useState(null);
  const compact = useCompact();
  const elapsed = useTimer(saved?.ms || 0);
  const stage = useRef(null), dock = useRef(null), tgt = useRef(null), box = useRef(null);
  useFit(stage, dock);

  useEffect(() => { scrollTo(0, 0); document.getElementById('at')?.focus({ preventScroll: true }); }, []);
  // Going back or forward without saving must not lose the work on screen.
  const live = useRef(null);
  live.current = () => ({ score, errors: errs, note, ms: elapsed() });
  useEffect(() => () => onLeave?.(live.current()), []); // eslint-disable-line react-hooks/exhaustive-deps

  const words = item.ar.trim().split(/\s+/);
  const at = (i) => errs.findIndex((e) => !e.missing && i >= e.a && i <= e.b);
  const anchor = (k) => tgt.current?.querySelector(`[data-err="${k}"]`);
  // Marking rebuilds the words, so the keyboard's place is put back right after the page is redrawn.
  const place = useRef(null);
  const focusWord = (i) => { place.current = `[data-i="${i}"]`; };
  useLayoutEffect(() => { if (place.current) { tgt.current.querySelector(place.current)?.focus({ preventScroll: true }); place.current = null; } });
  const patch = (k, x) => { setErrs(errs.map((e, j) => (j === k ? { ...e, ...x } : e))); setMsg(''); };

  // A new selection starts, ends, or (on a marked word) its question opens again.
  function tap(i) {
    setMsg('');
    if (start === null) {
      const k = at(i);
      setActive(k < 0 ? null : k);
      if (k < 0) { setStart(i); setOver(i); focusWord(i); }
      return;
    }
    const a = Math.min(start, i), b = Math.max(start, i);
    setStart(null); setOver(null);
    if (errs.some((e) => !e.missing && e.a <= b && e.b >= a)) { setMsg('هذا التحديد يتداخل مع خطأ معلَّم. احذف القديم أولاً.'); focusWord(i); return; }
    setErrs([...errs, { a, b, text: words.slice(a, b + 1).join(' '), sev: null }]);
    setActive(errs.length);
  }
  function close() {
    const e = errs[active];
    setActive(null);
    if (e.missing) place.current = `[data-err="${active}"]`; else focusWord(e.a);
  }
  const pick = (v) => { patch(active, { sev: v }); close(); };
  const remove = () => { const e = errs[active]; setErrs(errs.filter((_, j) => j !== active)); setActive(null); setMsg(''); if (!e.missing) focusWord(e.a); };

  useEffect(() => {
    if (active === null) return;
    box.current?.focus({ preventScroll: true });
    const away = (e) => { if (!e.target.closest('.w, .pop, .ask-sev, [data-err], .add-missing, .go')) setActive(null); };
    document.addEventListener('click', away);
    return () => document.removeEventListener('click', away);
  }, [active, compact]);

  // Desktop: the question sits at the marked words, below them, or above when there is no room. For missing text it may cover the scores, never the sentence.
  useLayoutEffect(() => {
    if (active === null || compact) return;
    const put = () => {
      const el = box.current, a = anchor(active);
      if (!el || !a) return;
      const T = tgt.current.getBoundingClientRect(), R = [...a.getClientRects()].filter((r) => r.width > 4);
      const low = R.reduce((x, r) => (r.bottom > x.bottom ? r : x)), high = R.reduce((x, r) => (r.top < x.top ? r : x));
      const W = el.offsetWidth, H = el.offsetHeight, floor = errs[active].missing ? innerHeight : dock.current.getBoundingClientRect().top, up = low.bottom + H + 18 > floor && high.top - H - 14 > 0;
      const r = up ? high : low, mid = r.left + r.width / 2 - T.left, x = Math.max(0, Math.min(T.width - W, mid - W / 2));
      el.style.left = x + 'px';
      el.style.top = (up ? high.top - H - 12 : low.bottom + 12) - T.top + 'px';
      el.style.setProperty('--tip', Math.max(22, Math.min(W - 22, mid - x)) + 'px');
      el.classList.toggle('up', up);
    };
    put();
    addEventListener('resize', put);
    return () => removeEventListener('resize', put);
  }, [active, compact, errs, noteOpen]); // eslint-disable-line react-hooks/exhaustive-deps

  function submit(e) {
    e.preventDefault();
    if (start !== null) return setMsg('أكمل تحديد الخطأ أولاً: اضغط على آخر كلمة فيه.');
    const k = errs.findIndex((x) => !x.sev);
    if (k >= 0) { setActive(k); return setMsg('اختر شدة كل خطأ: طفيف أو جسيم.'); }
    if (score === null) return setMsg('اختر الدرجة أولاً.');
    setMsg(''); setActive(null);
    const x = { score, errors: errs, note: note.trim(), ms: elapsed(), t: Date.now() };
    if (check && !verdict) return setVerdict(check.ok(x) ? 'near' : 'far');
    onDone(x);
  }
  function keys(e) {
    if (e.key !== 'Escape') return;
    if (active !== null) close(); else if (start !== null) { const i = start; setStart(null); setOver(null); focusWord(i); }
  }
  const choose = (s) => { setScore(s); setMsg(''); setPeek(null); };

  // The sentence as runs of plain words, marked errors and the selection in progress.
  const runs = [];
  const lo = start === null ? -1 : Math.min(start, over ?? start), hi = start === null ? -1 : Math.max(start, over ?? start);
  words.forEach((w, i) => {
    const k = i >= lo && i <= hi ? 'start' : at(i), last = runs[runs.length - 1];
    if (last && last.k === k) last.w.push(i); else runs.push({ k, w: [i] });
  });
  const word = (i) => (
    <span key={i} data-i={i} className="w" role="button" tabIndex={0} onClick={() => tap(i)} onPointerEnter={(e) => mouse(e) && start !== null && setOver(i)}
      onKeyDown={(e) => { if ((e.key === 'Enter' || e.key === ' ') && !e.repeat) { e.preventDefault(); tap(i); } }}>{words[i]}</span>
  );
  const spaced = (list) => list.flatMap((i, n) => (n ? [' ', word(i)] : [word(i)]));

  const band = score === null ? null : bandOf(score), shown = peek ?? (compact ? tab : band), missing = errs.map((e, k) => [e, k]).filter(([e]) => e.missing);
  const key = (s, i) => (
    <label key={s} className="k"><input type="radio" name="score" value={s} data-score={s} checked={score === s} aria-label={`${s}، ${SCALE[i][2]}`} onChange={() => choose(s)} /><span>{s}</span></label>
  );
  const question = active !== null && errs[active] && (
    <div className={compact ? 'ask-sev' : 'pop'} ref={box} tabIndex={-1} role="group" aria-label={errs[active].missing ? 'نص محذوف' : `ما شدة هذا الخطأ؟ ${errs[active].text}`}>
      {errs[active].missing
        ? <input type="text" className="what" value={errs[active].text || ''} maxLength={200} placeholder="ما الذي حُذف؟ (اختياري)" aria-label="ما الذي حُذف؟" onChange={(x) => patch(active, { text: x.target.value })} onKeyDown={(x) => x.key === 'Enter' && x.preventDefault()} />
        : compact && <p className="what-q">ما شدة هذا الخطأ؟ <b>«{errs[active].text}»</b></p>}
      <div className="seg" role="group" aria-label="شدة الخطأ">
        {SEV.map(([v, t, why]) => <button key={v} type="button" className={'o ' + v} aria-pressed={errs[active].sev === v} onClick={() => pick(v)}><b>{t}</b><small>{why}</small></button>)}
        <button type="button" className="rm" aria-label="إزالة الخطأ" title="إزالة" onClick={remove}><Icon name="close" size={20} />{compact && 'إزالة التعليم'}</button>
      </div>
    </div>
  );

  return (
    <form className="rate" onSubmit={submit} onKeyDown={keys} noValidate>
      <main className="stage" ref={stage}><div className="stage-in">
        <section className="src" lang="en" dir="ltr" aria-label="الأصل بالإنجليزية">
          <p className="cap"><b>English</b>{meta}</p>
          <Ctx>{item.pre_en && '…\u00a0' + item.pre_en}</Ctx>
          <p className="text">{item.en}</p>
          <Ctx>{item.post_en && item.post_en + '\u00a0…'}</Ctx>
        </section>
        <section className="tgt" ref={tgt} aria-label="الترجمة العربية">
          <p className="cap"><b>الترجمة</b></p>
          <Ctx>{item.pre_ar && '…\u00a0' + item.pre_ar}</Ctx>
          <p className="text" onPointerLeave={(e) => mouse(e) && start !== null && setOver(start)}>
            {runs.map(({ k, w }, n) => [n ? ' ' : '', k === -1 ? spaced(w)
              : k === 'start' ? <mark key="start" className="start">{spaced(w)}</mark>
                : <mark key={'e' + errs[k].a} data-err={k} className={errs[k].sev || 'none'}>{spaced(w)}<span className="sr">{` (${errs[k].sev ? 'خطأ ' + SEV.find(([v]) => v === errs[k].sev)[1] : 'خطأ بلا شدة'})`}</span></mark>])}
          </p>
          <Ctx>{item.post_ar && item.post_ar + '\u00a0…'}</Ctx>
          <div className="acts">
            {!errs.length && (!compact || check) && <span className="tip">اضغط على الكلمات الخاطئة لتعليمها. إذا لم تجد خطأً فانتقل إلى الدرجة.</span>}
            {missing.map(([e, k]) => <button key={k} type="button" data-err={k} className={'gone ' + (e.sev || 'none')} onClick={() => setActive(k)}>محذوف{e.text ? `: ${e.text}` : ''}</button>)}
            <button type="button" className="act add-missing" onClick={() => { setStart(null); setMsg(''); setErrs([...errs, { missing: true, text: '', sev: null }]); setActive(errs.length); }}><Icon name="plus" size={18} />نص محذوف</button>
            {!noteOpen && <button type="button" className="act" onClick={() => { setNoteOpen(true); setTimeout(() => document.getElementById('note')?.focus(), 0); }}><Icon name="note" size={18} />ملاحظة<span className="opt"> (اختياري)</span></button>}
          </div>
          {noteOpen && <div className="note-f"><label htmlFor="note">ملاحظة (اختياري)</label><input type="text" id="note" maxLength={300} value={note} onChange={(e) => setNote(e.target.value)} onKeyDown={(e) => e.key === 'Enter' && e.preventDefault()} /></div>}
          {!compact && question}
        </section>
      </div></main>

      <footer className="dock" ref={dock}>
        <p className="live" role="status">{start !== null && <span>اضغط على آخر كلمة في الخطأ، أو على الكلمة نفسها مرة أخرى.<button type="button" onClick={() => { setStart(null); setOver(null); }}>إلغاء</button></span>}</p>
        <p className="dock-msg" role="alert">{msg && <><Icon name="alert" />{msg}</>}</p>
        {compact && question ? question : (
          <div className="in">
            <div className={'say' + (msg ? ' off' : '')}>
              {verdict ? (
                <p className={'verdict ' + verdict} role="status"><Icon name={verdict === 'near' ? 'check' : 'alert'} size={24} /><span><b>{verdict === 'near' ? 'تقييمك قريب من المتوقع. ' : 'تقييمك مختلف عن المتوقع. '}</b>{check.why}</span></p>
              ) : shown === null ? <p className="ask">ما درجة هذه الترجمة من 0 إلى 100؟</p> : (
                <><b className={'val' + (shown === band ? '' : ' range')} dir="ltr">{shown === band ? score : SCALE[shown][1]}</b><p key={shown}><strong>{SCALE[shown][2]}</strong> {SCALE[shown][3]}</p></>
              )}
            </div>
            <fieldset className="scale">
              <legend className="sr">الدرجة من 0 إلى 100</legend>
              {compact ? (
                <>
                  <div className="tabs">{SCALE.map(([, , name], i) => <button key={name} type="button" className={tab === i ? 'on' : ''} aria-expanded={tab === i} data-band={i} onClick={() => { setTab(i); setMsg(''); }}>{name}{band === i && <i aria-hidden="true" />}</button>)}</div>
                  {tab !== null && <div className="keys" key={tab}>{SCORES[tab].map((s) => key(s, tab))}</div>}
                </>
              ) : SCALE.map(([, , name], i) => (
                <div key={name} className={'band' + (band === i ? ' on' : '')} onPointerEnter={(e) => mouse(e) && setPeek(i)} onPointerLeave={() => setPeek(null)}>
                  <span className="bn">{name}</span><div className="keys">{SCORES[i].map((s) => key(s, i))}</div>
                </div>
              ))}
            </fieldset>
            <div className="end">
              {onBack && <button type="button" className="prev" aria-label="السابق" title="السابق" onClick={onBack}><Icon name="prev" size={22} /></button>}
              <button className="go" data-next>{check && !verdict ? 'تحقق' : 'التالي'}<Icon name={check && !verdict ? 'check' : 'next'} size={22} /></button>
            </div>
          </div>
        )}
      </footer>
    </form>
  );
}

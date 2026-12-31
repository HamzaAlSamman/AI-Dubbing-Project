'use client';
import { useRef, useState } from 'react';
import { Cover, Icon } from '../Shell';
import { Criteria } from './Criteria';
import Steps from './Steps';

// The option texts are stored as they are and reported in the results. Do not reword them.
const CHOICES = [
  ['arabic', 'هل العربية لغتك الأم؟', ['نعم', 'لا']],
  ['english', 'مستواك في الإنجليزية', ['متوسط (B1)', 'فوق المتوسط (B2)', 'متقدم (C1)', 'متقن (C2) أو لغة أم']],
  ['field', 'تخصصك أو مجال عملك'],
  ['translation', 'خبرتك في الترجمة', ['لا خبرة عملية', 'ترجمت أحياناً', 'ترجمة أو تدقيق مهني']],
  ['involved', 'هل شاركت في تطوير هذا المشروع؟', ['لا', 'نعم']],
];
const CONSENT = [
  ['c1', 'عمري 18 سنة أو أكثر، وأوافق على استعمال إجاباتي في بحث جامعي دون ذكر اسمي.'],
  ['c2', 'سأقيّم بنفسي، دون ترجمة آلية أو أدوات ذكاء اصطناعي.'],
];

export default function Welcome({ session, onDone }) {
  const form = useRef(null);
  const [missing, setMissing] = useState([]);
  const N = session.data.items.length, L = Object.keys(session.data.lectures).length;
  const values = () => Object.fromEntries(new FormData(form.current));
  const lacking = () => { const v = values(); return [...CHOICES, ...CONSENT].map(([n]) => n).filter((n) => !String(v[n] ?? '').trim()); };
  const submit = (e) => {
    e.preventDefault();
    const m = lacking();
    setMissing(m);
    if (m.length) { form.current.querySelector(`[name=${m[0]}]`).focus(); return; }
    onDone({ ...values(), consent: true, at: new Date().toISOString() });
  };
  const err = (n) => missing.includes(n);

  return (
    <>
      <Cover title="تقييم ترجمة المحاضرات العلمية">
        <ul className="facts">
          <li><Icon name="list" /><b>{N}</b> جملة</li>
          <li><Icon name="school" /><b>{L}</b> محاضرة جامعية</li>
          <li><Icon name="clock" />ساعتان إلى ثلاث، على عدة جلسات</li>
        </ul>
      </Cover>
      <main className="wrap page">
        <Steps at={0} />
        {session.demo && <p className="notice gold"><Icon name="alert" />هذه معاينة للصفحة. لا تُرسل إجاباتها ولا تدخل في النتائج.</p>}
        <div className="welcome">
          <div>
            <Criteria />
            <ul className="about" aria-label="عن المشاركة">
              <li><Icon name="refresh" /><span>تُحفظ إجاباتك تلقائياً. للعودة افتح الرابط نفسه من أي جهاز.</span></li>
              <li><Icon name="lock" /><span>الرابط خاص بك فلا تشاركه. لا نسألك عن اسمك.</span></li>
              <li><Icon name="heart" /><span>المشاركة طوعية، ويمكنك التوقف متى شئت وطلب حذف إجاباتك. شكراً لمساعدتك.</span></li>
            </ul>
          </div>
          <div>
            <form className="card" ref={form} onSubmit={submit} onChange={() => missing.length && setMissing(lacking())} noValidate>
              <h2>قبل البدء</h2>
              {CHOICES.map(([name, q, opts]) => (opts ? (
                <fieldset key={name} className={err(name) ? 'bad' : ''} aria-describedby={err(name) ? name + '-e' : undefined}>
                  <legend>{q}</legend>
                  <div className="pills">{opts.map((o) => <label key={o}><input type="radio" name={name} value={o} /><span>{o}</span></label>)}</div>
                  {err(name) && <p className="field-e" id={name + '-e'}>اختر إجابة.</p>}
                </fieldset>
              ) : (
                <div key={name} className={'field' + (err(name) ? ' bad' : '')}>
                  <label htmlFor={name}>{q}</label>
                  <input id={name} name={name} type="text" maxLength={80} autoComplete="off" aria-invalid={err(name)} aria-describedby={err(name) ? name + '-e' : undefined} />
                  {err(name) && <p className="field-e" id={name + '-e'}>اكتب تخصصك أو مجال عملك.</p>}
                </div>
              )))}
              <div className="consent">
                {CONSENT.map(([n, t]) => <label key={n} className={err(n) ? 'bad' : ''}><input type="checkbox" name={n} aria-invalid={err(n)} /><span>{t}</span></label>)}
                {(err('c1') || err('c2')) && <p className="field-e">يلزم الموافقة على البندين للمتابعة.</p>}
              </div>
              {missing.length > 0 && <p className="sr" role="alert">لم تكتمل الإجابات.</p>}
              <button className="btn go block">متابعة إلى التعليمات<Icon name="next" /></button>
            </form>
          </div>
        </div>
      </main>
    </>
  );
}

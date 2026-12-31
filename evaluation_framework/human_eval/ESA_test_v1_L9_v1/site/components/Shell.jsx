// Shared pieces: icons, header, cover, notices.
const PATHS = {
  check: 'M5 12.5l4.5 4.5L19 7.5',
  copy: 'M9 9h10v11H9zM5 15V4h10',
  share: 'M12 15V4M8 7.5L12 4l4 3.5M5 13v6h14v-6',
  download: 'M12 4v11M7.5 11L12 15.5 16.5 11M5 20h14',
  plus: 'M12 5v14M5 12h14',
  minus: 'M5 12h14',
  refresh: 'M19 12a7 7 0 11-2.2-5.1M19 4v4h-4',
  down: 'M6 9.5l6 6 6-6',
  next: 'M14.5 6l-6 6 6 6',
  prev: 'M9.5 6l6 6-6 6',
  book: 'M12 7c-2-1.6-4.6-2-8-2v13c3.4 0 6 .4 8 2 2-1.6 4.6-2 8-2V5c-3.4 0-6 .4-8 2zM12 7v13',
  clock: 'M12 3.5a8.5 8.5 0 100 17 8.5 8.5 0 000-17zM12 7.5V12l3 2',
  lock: 'M6 11h12v9H6zM8.5 11V8a3.5 3.5 0 017 0v3',
  heart: 'M12 20s-7.5-4.6-7.5-10A4.2 4.2 0 0112 7.5 4.2 4.2 0 0119.5 10c0 5.4-7.5 10-7.5 10z',
  close: 'M6 6l12 12M18 6L6 18',
  note: 'M5 19l1-4L16 5l3 3L9 18zM14 7l3 3',
  alert: 'M12 4l9 16H3zM12 10v4.5M12 17.2v.1',
  chart: 'M5 20V11M12 20V4M19 20v-6',
  link: 'M10 14a4 4 0 005.7 0l3-3a4 4 0 00-5.7-5.7l-1 1M14 10a4 4 0 00-5.7 0l-3 3a4 4 0 005.7 5.7l1-1',
  pause: 'M9 6v12M15 6v12',
  play: 'M16 6l-9 6 9 6z',
  list: 'M4 7h16M4 12h16M4 17h10',
  cloud: 'M7 18h10a4 4 0 00.6-7.95A6 6 0 006.2 9.6 4.2 4.2 0 007 18zM9.5 13.5l2 2 3.5-3.5',
  eye: 'M2.5 12S6 5.5 12 5.5 21.5 12 21.5 12 18 18.5 12 18.5 2.5 12 2.5 12zM12 9.2a2.8 2.8 0 100 5.6 2.8 2.8 0 000-5.6z',
  school: 'M12 5l10 4.5-10 4.5L2 9.5zM6 11.5V16c3.5 2.7 8.5 2.7 12 0v-4.5',
};
export const Icon = ({ name, size = 20 }) => (
  <svg className="icon" width={size} height={size} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.9" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true"><path d={PATHS[name]} /></svg>
);

export const Logos = () => (
  <div className="logos">
    {/* eslint-disable-next-line @next/next/no-img-element */}
    <img className="uni" src="/logo-spu.webp" width="230" height="52" alt="الجامعة السورية الخاصة" />
    {/* eslint-disable-next-line @next/next/no-img-element */}
    <img className="fac" src="/logo-faculty.webp" width="388" height="120" alt="كلية هندسة الذكاء الاصطناعي" />
  </div>
);

export const Top = ({ children }) => <header className="top"><div className="wrap"><Logos />{children}</div></header>;

export const Cover = ({ title, children }) => (
  <section className="cover" aria-label={title}>
    <div className="wrap">
      <p className="cover-dep">الجامعة السورية الخاصة · كلية هندسة الذكاء الاصطناعي</p>
      <h1>{title}</h1>
      <p className="cover-sub">الدبلجة الآلية للمحاضرات التعليمية من الإنجليزية إلى العربية الفصحى</p>
      {children}
    </div>
  </section>
);

export const Foot = () => <footer className="foot"><div className="wrap">التقييم البشري للترجمة · هندسة الذكاء الصنعي وعلوم البيانات · <bdi>SPU</bdi></div></footer>;

export const Loading = () => (
  <main className="wrap page" aria-busy="true">
    <p className="sr" role="status">جارٍ التحميل…</p>
    <div className="bone w40" /><div className="bone tall" /><div className="bone" /><div className="bone w70" />
  </main>
);

export const Message = ({ icon = 'alert', title, children }) => (
  <main className="wrap page center">
    <div className="message"><span className="badge-icon"><Icon name={icon} size={34} /></span><h1>{title}</h1><p>{children}</p></div>
  </main>
);

export const Done = ({ icon = 'check', title, children }) => (
  <div className="message"><span className={'badge-icon' + (icon === 'check' ? ' ok' : '')} key={icon}><Icon name={icon} size={40} /></span><h1>{title}</h1>{children}</div>
);

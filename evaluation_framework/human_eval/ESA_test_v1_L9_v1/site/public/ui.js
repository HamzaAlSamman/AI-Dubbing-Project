// Shared by the control panel and the results page.
export const el = (t, p = {}, ...k) => { const e = document.createElement(t); for (const [a, v] of Object.entries(p)) { if (a.startsWith('on')) e.addEventListener(a.slice(2), v); else if (a in e) e[a] = v; else e.setAttribute(a, v); } e.append(...k.filter((x) => x != null)); return e; };
export const DOM = { math: 'رياضيات', physics: 'فيزياء', chemistry: 'كيمياء', biology_neuro: 'أحياء وأعصاب', computer_science: 'حاسوب', engineering: 'هندسة', economics: 'اقتصاد' };
export const raterName = (id) => (id[0] === 'T' ? 'حساب التجربة ' : 'المقيّم ') + (id.slice(1) || '');
export const when = (t) => (t ? new Intl.DateTimeFormat('ar-SY-u-nu-latn', { dateStyle: 'medium', timeStyle: 'short' }).format(new Date(t)) : '');
export const status = (r, n, N) => (r.active === false && n < N ? 'موقوف' : n >= N ? 'أنهى' : n ? 'يعمل' : 'لم يبدأ');
export function save(name, data, type) { const a = el('a', { href: URL.createObjectURL(new Blob([data], { type })), download: name }); document.body.append(a); a.click(); a.remove(); setTimeout(() => URL.revokeObjectURL(a.href), 30000); }

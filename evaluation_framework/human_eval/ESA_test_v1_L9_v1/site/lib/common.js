// Shared by the control panel, the results page and the downloads.
export const DOM = { math: 'رياضيات', physics: 'فيزياء', chemistry: 'كيمياء', biology_neuro: 'أحياء وأعصاب', computer_science: 'حاسوب', engineering: 'هندسة', economics: 'اقتصاد' };
export const raterName = (id) => (id[0] === 'T' ? 'حساب التجربة ' : 'المقيّم ') + (id.slice(1) || '');
export const when = (t) => (t ? new Intl.DateTimeFormat('ar-SY-u-nu-latn', { dateStyle: 'medium', timeStyle: 'short' }).format(new Date(t)) : '');
export const status = (r, n, N) => (r.active === false && n < N ? 'موقوف' : n >= N ? 'أنهى' : n ? 'يعمل' : 'لم يبدأ');
export const hashParams = () => new URLSearchParams(location.hash.slice(1));
export function save(name, data, type) {
  const a = document.createElement('a');
  a.href = URL.createObjectURL(new Blob([data], { type }));
  a.download = name;
  document.body.append(a);
  a.click();
  a.remove();
  setTimeout(() => URL.revokeObjectURL(a.href), 30000);
}

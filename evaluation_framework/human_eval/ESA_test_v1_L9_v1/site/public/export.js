// Downloads: an Excel workbook to read, CSV and JSON to analyse. No codes and no private labels.
import { DOM, save, status } from './ui.js';
import { band, split } from './stats.js';

const count = (x, s) => x.errors.filter((e) => e.sev === s).length;
const errors = (x, minor, major, gone) => x.errors.map((e) => `${e.sev === 'major' ? major : minor}: ${e.missing ? gone + ' ' : ''}${e.text || ''}`.trim()).join(' | ');
const secs = (x) => Math.round((x.ms || 0) / 1000);
const time = (x) => new Date(x.t).toISOString().slice(0, 19) + 'Z';
const each = (data, raters, f) => raters.flatMap((r) => data.items.filter((i) => r.ratings[i.id]).map((i) => f(r, i, r.ratings[i.id])));
const prof = (r) => ['arabic', 'english', 'field', 'translation', 'involved'].map((k) => r.profile?.[k] ?? '');
const nDone = (data, r) => data.items.filter((i) => r.ratings[i.id]).length;

export function csv(data, raters) {
  const q = (s) => { const v = String(s ?? ''); return '"' + (typeof s === 'string' ? v.replace(/^[=+\-@]/, "'$&") : v).replace(/"/g, '""') + '"'; };
  const head = ['rater', 'id', 'lecture', 'domain', 'score', 'minor', 'major', 'errors', 'note', 'seconds', 'time_utc', 'en', 'ar', 'rater_rated', 'rater_finished', 'rater_active', 'arabic_native', 'english_level', 'field', 'translation_experience', 'involved_in_project'];
  const rows = each(data, raters, (r, i, x) => [r.rater, i.id, i.lec, data.lectures[i.lec].domain, x.score, count(x, 'minor'), count(x, 'major'), errors(x, 'minor', 'major', '[MISSING]'), x.note || '', secs(x), time(x), i.en, i.ar, nDone(data, r), nDone(data, r) === data.items.length ? 1 : 0, r.active === false ? 0 : 1, ...prof(r)]);
  return '\ufeff' + [head, ...rows].map((r) => r.map(q).join(',')).join('\r\n') + '\r\n';
}

export function sheets(data, raters) {
  const N = data.items.length, used = split(data.items, raters).used /* the same raters as the analysis */, avg = (a) => (a.length ? Math.round((10 * a.reduce((s, x) => s + x, 0)) / a.length) / 10 : '');
  return [
    { name: 'التقييمات', widths: [9, 12, 11, 13, 60, 60, 9, 12, 9, 9, 45, 30, 9, 21], rows: [['المقيّم', 'الجملة', 'المحاضرة', 'المجال', 'الأصل', 'الترجمة', 'الدرجة', 'الفئة', 'طفيف', 'جسيم', 'الأخطاء', 'ملاحظة', 'الثواني', 'الوقت (UTC)'],
      ...each(data, raters, (r, i, x) => [r.rater, i.id, i.lec, DOM[data.lectures[i.lec].domain] || '', i.en, i.ar, x.score, band(x.score), count(x, 'minor'), count(x, 'major'), errors(x, 'طفيف', 'جسيم', '[محذوف]'), x.note || '', secs(x), time(x).replace('T', ' ').replace('Z', '')])] },
    { name: 'مقارنة الدرجات', widths: [12, 11, 60, 60, ...used.map(() => 9), 10], rows: [['الجملة', 'المحاضرة', 'الأصل', 'الترجمة', ...used.map((r) => r.rater), 'المتوسط'],
      ...data.items.filter((i) => used.some((r) => r.ratings[i.id])).map((i) => [i.id, i.lec, i.en, i.ar, ...used.map((r) => r.ratings[i.id]?.score ?? ''), avg(used.map((r) => r.ratings[i.id]?.score).filter((s) => s != null))])] },
    { name: 'المقيّمون', widths: [9, 10, 12, 12, 12, 16, 24, 24, 18], rows: [['المقيّم', 'الحالة', 'عدد الجمل', 'المتوسط', 'العربية لغة أم', 'الإنجليزية', 'التخصص', 'الخبرة في الترجمة', 'شارك في المشروع'],
      ...raters.map((r) => [r.rater, status(r, nDone(data, r), N), nDone(data, r), avg(Object.values(r.ratings).map((x) => x.score)), ...prof(r)])] },
  ];
}

const CRC = Array.from({ length: 256 }, (_, n) => { for (let k = 0; k < 8; k++) n = n & 1 ? 0xedb88320 ^ (n >>> 1) : n >>> 1; return n >>> 0; });
const crc = (b) => { let c = 0xffffffff; for (const x of b) c = CRC[(c ^ x) & 255] ^ (c >>> 8); return (c ^ 0xffffffff) >>> 0; };
function zip(files) { // stored, not compressed
  const enc = new TextEncoder(), out = [], dir = []; let at = 0;
  const head = (sig, n, more) => { const v = new DataView(new ArrayBuffer(n)); v.setUint32(0, sig, true); more(v); return new Uint8Array(v.buffer); };
  for (const [name, text] of files) {
    const n = enc.encode(name), b = enc.encode(text), c = crc(b), common = (v, o) => { v.setUint16(o, 20, true); v.setUint16(o + 2, 0x800, true); v.setUint16(o + 8, 0x5c21, true); v.setUint32(o + 10, c, true); v.setUint32(o + 14, b.length, true); v.setUint32(o + 18, b.length, true); v.setUint16(o + 22, n.length, true); };
    out.push(head(0x04034b50, 30, (v) => common(v, 4)), n, b);
    dir.push(head(0x02014b50, 46, (v) => { v.setUint16(4, 20, true); common(v, 6); v.setUint32(42, at, true); }), n);
    at += 30 + n.length + b.length;
  }
  const size = dir.reduce((s, x) => s + x.length, 0);
  return new Blob([...out, ...dir, head(0x06054b50, 22, (v) => { v.setUint16(8, files.length, true); v.setUint16(10, files.length, true); v.setUint32(12, size, true); v.setUint32(16, at, true); })]);
}
export function xlsx(list) {
  const x = (s) => String(s).replace(/[\u0000-\u0008\u000b\u000c\u000e-\u001f\ufffe\uffff]/g, '').replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
  const col = (i) => (i > 25 ? String.fromCharCode(64 + Math.floor(i / 26)) : '') + String.fromCharCode(65 + (i % 26));
  const H = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n', M = 'http://schemas.openxmlformats.org/spreadsheetml/2006/main', R = 'http://schemas.openxmlformats.org/officeDocument/2006/relationships', T = 'application/vnd.openxmlformats-officedocument.spreadsheetml';
  const cell = (v, r, c) => (v === '' || v == null ? '' : typeof v === 'number' ? `<c r="${col(c)}${r + 1}" s="1"><v>${v}</v></c>` : `<c r="${col(c)}${r + 1}" s="${r ? (/^[\x00-\x7f\u2010-\u2027]+$/.test(v) ? 3 : 1) : 2}" t="inlineStr"><is><t xml:space="preserve">${x(v)}</t></is></c>`);
  const sheet = (s) => `${H}<worksheet xmlns="${M}"><sheetViews><sheetView rightToLeft="1" workbookViewId="0"><pane ySplit="1" topLeftCell="A2" activePane="bottomLeft" state="frozen"/></sheetView></sheetViews><cols>${s.widths.map((w, i) => `<col min="${i + 1}" max="${i + 1}" width="${w}" customWidth="1"/>`).join('')}</cols><sheetData>${s.rows.map((r, i) => `<row r="${i + 1}">${r.map((v, c) => cell(v, i, c)).join('')}</row>`).join('')}</sheetData><autoFilter ref="A1:${col(s.rows[0].length - 1)}${s.rows.length}"/></worksheet>`;
  const align = (o) => `<alignment vertical="top" wrapText="1" ${o}/>`;
  return zip([
    ['[Content_Types].xml', `${H}<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/><Override PartName="/xl/workbook.xml" ContentType="${T}.sheet.main+xml"/><Override PartName="/xl/styles.xml" ContentType="${T}.styles+xml"/>${list.map((_, i) => `<Override PartName="/xl/worksheets/sheet${i + 1}.xml" ContentType="${T}.worksheet+xml"/>`).join('')}</Types>`],
    ['_rels/.rels', `${H}<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="${R}/officeDocument" Target="xl/workbook.xml"/></Relationships>`],
    ['xl/workbook.xml', `${H}<workbook xmlns="${M}" xmlns:r="${R}"><bookViews><workbookView/></bookViews><sheets>${list.map((s, i) => `<sheet name="${x(s.name)}" sheetId="${i + 1}" r:id="rId${i + 1}"/>`).join('')}</sheets></workbook>`],
    ['xl/_rels/workbook.xml.rels', `${H}<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">${list.map((_, i) => `<Relationship Id="rId${i + 1}" Type="${R}/worksheet" Target="worksheets/sheet${i + 1}.xml"/>`).join('')}<Relationship Id="rId${list.length + 1}" Type="${R}/styles" Target="styles.xml"/></Relationships>`],
    ['xl/styles.xml', `${H}<styleSheet xmlns="${M}"><fonts count="2"><font><sz val="11"/><name val="Calibri"/></font><font><b/><sz val="11"/><color rgb="FFFFFFFF"/><name val="Calibri"/></font></fonts><fills count="3"><fill><patternFill patternType="none"/></fill><fill><patternFill patternType="gray125"/></fill><fill><patternFill patternType="solid"><fgColor rgb="FF1F3864"/></patternFill></fill></fills><borders count="1"><border><left/><right/><top/><bottom/><diagonal/></border></borders><cellStyleXfs count="1"><xf numFmtId="0" fontId="0" fillId="0" borderId="0"/></cellStyleXfs><cellXfs count="4"><xf numFmtId="0" fontId="0" fillId="0" borderId="0" xfId="0"/><xf numFmtId="0" fontId="0" fillId="0" borderId="0" xfId="0" applyAlignment="1">${align('horizontal="right" readingOrder="2"')}</xf><xf numFmtId="0" fontId="1" fillId="2" borderId="0" xfId="0" applyFont="1" applyFill="1" applyAlignment="1">${align('horizontal="right" readingOrder="2"')}</xf><xf numFmtId="0" fontId="0" fillId="0" borderId="0" xfId="0" applyAlignment="1">${align('horizontal="left" readingOrder="1"')}</xf></cellXfs><cellStyles count="1"><cellStyle name="Normal" xfId="0" builtinId="0"/></cellStyles></styleSheet>`],
    ...list.map((s, i) => [`xl/worksheets/sheet${i + 1}.xml`, sheet(s)]),
  ]);
}

// kind: xlsx, csv or json. res: the answer of /api/results. only: one rater's id, or nothing for all.
export function download(kind, data, res, only) {
  const raters = res.raters.filter((r) => !only || r.rater === only), day = new Date().toISOString().slice(0, 10), name = `L9_ESA_${only || 'all'}${res.test ? '_TEST' : ''}_${day}.${kind}`;
  if (kind === 'xlsx') save(name, xlsx(sheets(data, raters)), 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet');
  else if (kind === 'csv') save(name, csv(data, raters), 'text/csv;charset=utf-8');
  else save(name, JSON.stringify({ ...res, raters }, null, 1), 'application/json');
}

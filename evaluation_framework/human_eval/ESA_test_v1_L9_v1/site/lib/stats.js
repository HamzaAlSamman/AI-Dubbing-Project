// Analysis fixed in PROTOCOL.md before any rating existed. Mirrored by analysis/analyze_esa.py.
export const BANDS = [[85, 'جيد جداً'], [65, 'جيد'], [45, 'مقبول'], [25, 'ضعيف'], [0, 'غير مقبول']];
export const band = (s) => BANDS.find(([m]) => s >= m)[1];
const mean = (a) => a.reduce((x, y) => x + y, 0) / a.length;
function rng(a) { return () => { a |= 0; a = (a + 0x6d2b79f5) | 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }

// 95% interval: resample whole lectures, because sentences of one lecture resemble each other.
export function clusterCI(rows, B = 10000, seed = 20261229) {
  const g = {}; rows.forEach((r) => { (g[r.lec] ??= [0, 0]); g[r.lec][0] += r.v; g[r.lec][1]++; });
  const c = Object.keys(g).sort().map((k) => g[k]); if (c.length < 2) return null;
  const R = rng(seed), out = new Float64Array(B);
  for (let b = 0; b < B; b++) { let s = 0, n = 0; for (let i = 0; i < c.length; i++) { const x = c[Math.floor(R() * c.length)]; s += x[0]; n += x[1]; } out[b] = s / n; }
  out.sort(); return [out[Math.floor(0.025 * B)], out[Math.ceil(0.975 * B) - 1]];
}
// Krippendorff's alpha, interval data. units: the scores of each sentence, any number of raters, gaps allowed.
export function alpha(units) {
  const u = units.filter((x) => x.length > 1), v = u.flat(), n = v.length; if (n < 4) return null;
  let Do = 0; for (const x of u) { let s = 0; for (const a of x) for (const b of x) s += (a - b) ** 2; Do += s / (x.length - 1); } Do /= n;
  const m = mean(v), De = (2 * v.reduce((s, x) => s + (x - m) ** 2, 0)) / (n - 1);
  return De === 0 ? null : 1 - Do / De;
}
const pairs = (x) => x.flatMap((a, i) => x.slice(i + 1).map((b) => [a, b]));
const major = (r) => r.errors.some((e) => e.sev === 'major');
const count = (r, s) => r.errors.filter((e) => e.sev === s).length;

// A rater counts if they finished every sentence, even when stopped afterwards, or if they are still active.
// Final: at least two finished and no active rater is unfinished. Until then every number is provisional.
export function split(items, raters) {
  const done = (r) => items.every((i) => r.ratings[i.id]), started = (r) => Object.keys(r.ratings).length > 0, active = (r) => r.active !== false;
  const finished = raters.filter(done), waiting = raters.filter((r) => active(r) && !done(r));
  return { finished, waiting, left: raters.filter((r) => !active(r) && !done(r) && started(r)), used: raters.filter((r) => done(r) || (active(r) && started(r))), complete: finished.length >= 2 && !waiting.length };
}

export function analyse(data, raters) {
  const { finished, waiting, left, used: rs, complete } = split(data.items, raters);
  const rows = data.items.map((it) => ({ it, lec: it.lec, r: rs.map((x) => x.ratings[it.id]).filter(Boolean), by: rs.filter((x) => x.ratings[it.id]).map((x) => x.rater) })).filter((x) => x.r.length);
  if (!rows.length) return null;
  const P = rows.flatMap((x) => pairs(x.r));
  const S = rows.map((x) => ({ lec: x.lec, v: mean(x.r.map((r) => r.score)) }));
  const M = rows.map((x) => ({ lec: x.lec, v: mean(x.r.map((r) => (major(r) ? 0 : 1))) })); // does not drift with the number of raters
  const C = rows.map((x) => ({ lec: x.lec, v: x.r.some(major) ? 0 : 1 })); // strict: nobody marked a major error
  const lect = Object.keys(data.lectures).map((l) => { const a = S.filter((x) => x.lec === l), m = M.filter((x) => x.lec === l); return a.length ? { lec: l, n: a.length, mean: mean(a.map((x) => x.v)), noMajor: mean(m.map((x) => x.v)) } : null; }).filter(Boolean);
  return {
    complete, finished: finished.map((r) => r.rater), waiting: waiting.map((r) => r.rater), left: left.map((r) => r.rater),
    n: rows.length, shared: rows.filter((x) => x.r.length > 1).length, mean: mean(S.map((x) => x.v)), ci: clusterCI(S),
    noMajor: mean(M.map((x) => x.v)), noMajorCI: clusterCI(M), clean: mean(C.map((x) => x.v)), cleanCI: clusterCI(C),
    alpha: alpha(rows.map((x) => x.r.map((r) => r.score))), mad: P.length ? mean(P.map(([a, b]) => Math.abs(a.score - b.score))) : null,
    majorAgree: P.length ? mean(P.map(([a, b]) => (major(a) === major(b) ? 1 : 0))) : null,
    bands: BANDS.map(([, name]) => [name, S.filter((x) => band(x.v) === name).length]), lect,
    raters: rs.map((r) => { const v = Object.values(r.ratings); const ms = v.map((x) => x.ms || 0).sort((a, b) => a - b); return { id: r.rater, profile: r.profile, n: v.length, mean: mean(v.map((x) => x.score)), minor: v.reduce((s, x) => s + count(x, 'minor'), 0), major: v.reduce((s, x) => s + count(x, 'major'), 0), mqm: -mean(v.map((x) => 5 * count(x, 'major') + count(x, 'minor'))), sec: ms[Math.floor(ms.length / 2)] / 1000 }; }),
    rows,
  };
}

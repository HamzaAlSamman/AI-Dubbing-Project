// A rater's own progress. The personal code travels in the Authorization header.
import { bearer, findByCode, json, read, write } from '../lib/roster.js';

const path = (id) => `ratings/${id}.json`;
const load = async (id) => (await read(path(id)))?.data || { rater: id, profile: null, ratings: {} };
const refuse = (r) => (!r ? json({ error: 'code' }, 401) : r.active ? null : json({ error: 'stopped' }, 403));

export async function GET(req) {
  const r = await findByCode(bearer(req));
  return refuse(r) || json(await load(r.id));
}

export async function POST(req) {
  const r = await findByCode(bearer(req)), no = refuse(r);
  if (no) return no;
  const text = await req.text();
  if (text.length > 600000) return json({ error: 'size' }, 413);
  let b;
  try { b = JSON.parse(text); } catch { return json({ error: 'json' }, 400); }
  const cur = await load(r.id);
  if (b.profile && typeof b.profile === 'object') cur.profile = b.profile;
  for (const [k, x] of Object.entries(b.ratings || {})) {
    const ok = /^[A-Z]{2,3}\d\d_c\d{3}$/.test(k) && x && Number.isInteger(x.score) && x.score >= 0 && x.score <= 100
      && Array.isArray(x.errors) && x.errors.every((e) => e.sev === 'minor' || e.sev === 'major') && Number.isFinite(x.t);
    if (!ok) return json({ error: 'rating', id: k }, 400);
    if (!cur.ratings[k] || x.t >= cur.ratings[k].t) cur.ratings[k] = x; // the newest edit wins across devices
  }
  cur.updated = new Date().toISOString();
  await write(path(r.id), cur);
  return json({ ok: true, saved: Object.keys(cur.ratings).length });
}

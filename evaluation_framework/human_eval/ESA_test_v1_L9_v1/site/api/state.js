// A rater's own progress. The personal code travels in the Authorization header.
import { get, put } from '@vercel/blob';

const json = (o, s = 200) => Response.json(o, { status: s, headers: { 'Cache-Control': 'no-store' } });
const who = (req) => {
  const code = (req.headers.get('authorization') || '').replace(/^Bearer /, '');
  if (code.length < 12) return null;
  const hit = Object.entries(JSON.parse(process.env.RATER_CODES || '{}')).find(([, c]) => c === code);
  return hit ? hit[0] : null;
};
const path = (id) => `ratings/${id}.json`;
async function load(id) {
  const r = await get(path(id), { access: 'private', useCache: false });
  return r && r.statusCode === 200 ? JSON.parse(await new Response(r.stream).text()) : { rater: id, profile: null, ratings: {} };
}

export async function GET(req) {
  const id = who(req);
  return id ? json(await load(id)) : json({ error: 'code' }, 401);
}

export async function POST(req) {
  const id = who(req);
  if (!id) return json({ error: 'code' }, 401);
  const text = await req.text();
  if (text.length > 600000) return json({ error: 'size' }, 413);
  let b;
  try { b = JSON.parse(text); } catch { return json({ error: 'json' }, 400); }
  const cur = await load(id);
  if (b.profile && typeof b.profile === 'object') cur.profile = b.profile;
  for (const [k, r] of Object.entries(b.ratings || {})) {
    const ok = /^[A-Z]{2,3}\d\d_c\d{3}$/.test(k) && r && Number.isInteger(r.score) && r.score >= 0 && r.score <= 100
      && Array.isArray(r.errors) && r.errors.every((e) => e.sev === 'minor' || e.sev === 'major') && Number.isFinite(r.t);
    if (!ok) return json({ error: 'rating', id: k }, 400);
    if (!cur.ratings[k] || r.t >= cur.ratings[k].t) cur.ratings[k] = r; // the newest edit wins across devices
  }
  cur.updated = new Date().toISOString();
  await put(path(id), JSON.stringify(cur), { access: 'private', allowOverwrite: true, contentType: 'application/json', cacheControlMaxAge: 60 });
  return json({ ok: true, saved: Object.keys(cur.ratings).length });
}

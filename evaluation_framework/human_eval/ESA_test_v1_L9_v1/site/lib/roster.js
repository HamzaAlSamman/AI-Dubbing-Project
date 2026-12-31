// Who may rate. The first raters come from RATER_CODES; the rest, and any change made in the control panel, live in one private blob.
import { get, put } from '@vercel/blob';

const FILE = 'raters.json';
export const json = (o, s = 200) => Response.json(o, { status: s, headers: { 'Cache-Control': 'no-store' } });
export const bearer = (req) => (req.headers.get('authorization') || '').replace(/^Bearer /, '');
export const isAdmin = (req) => !!process.env.ADMIN_KEY && bearer(req) === process.env.ADMIN_KEY;
export const isTest = (id) => id[0] === 'T'; // test accounts never enter the results

export async function read(path) {
  const r = await get(path, { access: 'private', useCache: false });
  return r && r.statusCode === 200 ? { data: JSON.parse(await new Response(r.stream).text()), etag: r.blob.etag } : null;
}
export const write = (path, data, opt = { allowOverwrite: true }) =>
  put(path, JSON.stringify(data), { access: 'private', contentType: 'application/json', cacheControlMaxAge: 60, ...opt });

const order = (a, b) => Number(a.id.slice(1)) - Number(b.id.slice(1));
function merge(saved) {
  const all = {};
  for (const [id, code] of Object.entries(JSON.parse(process.env.RATER_CODES || '{}'))) all[id] = { id, code, label: '', active: true, created: null };
  for (const [id, r] of Object.entries(saved)) all[id] = { ...all[id], ...r, id };
  return Object.values(all).sort(order);
}
let cache = null; // saves a storage read on every answer sent; a stopped rater is refused after 15 s at most
export async function roster(maxAge = 0) {
  if (!cache || Date.now() - cache.at > maxAge) cache = { at: Date.now(), list: merge((await read(FILE))?.data || {}) };
  return cache.list;
}
export async function findByCode(code) {
  if (code.length < 12) return null;
  const hit = (l) => l.find((r) => r.code === code);
  return hit(await roster(15000)) || hit(await roster(2000)) || null; // a link made a moment ago is found on the second look
}
// change(saved, list) edits `saved` in place. If someone else wrote in between, read again and repeat.
export async function edit(change) {
  for (let i = 0; ; i++) {
    const cur = await read(FILE), saved = cur?.data || {};
    const out = change(saved, merge(saved));
    try { await write(FILE, saved, cur ? { allowOverwrite: true, ifMatch: cur.etag } : { allowOverwrite: false }); cache = null; return out; } catch (e) { if (i >= 3) throw e; }
  }
}
